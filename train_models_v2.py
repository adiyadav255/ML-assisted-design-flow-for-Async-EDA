#!/usr/bin/env python3
"""
v2 ML Training & Evaluation Suite:
Fixes cross-topology extrapolation (e.g., wide parallel AES S-Boxes vs deep Multipliers) by:
  1. Using Stage-Normalized & Path-Dominant Tabular Features (eliminating parallel-width bias)
  2. Replacing isotropic graph pooling with Topological PERT-Style Arrival-Time Propagation
     in the Uncertainty-Aware DAG-GNN (mirroring real STA physics!).
"""

import os
import math
import pickle
import numpy as np
import pandas as pd
import networkx as nx

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import RobustScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
import xgboost as xgb

import torch
import torch.nn as nn
import torch.nn.functional as F


def compute_dmb_count(tcl_ns, t_setup_ns=0.16, t_click_ns=0.35, t_buf_ns=0.085):
    req = max(0.0, float(tcl_ns) + t_setup_ns - t_click_ns)
    return math.ceil(req / t_buf_ns)


def evaluate_predictions(name, y_true, y_pred, sigma_pred=None):
    r2 = r2_score(y_true, y_pred) if len(y_true) >= 2 and np.var(y_true) > 1e-4 else float("nan")
    rmse = math.sqrt(mean_squared_error(y_true, y_pred))
    mae = mean_absolute_error(y_true, y_pred)

    if sigma_pred is not None:
        safe_tcl = y_pred + 1.5 * sigma_pred
    else:
        safe_tcl = y_pred * 1.05

    pred_dmbs = np.array([compute_dmb_count(t) for t in safe_tcl])
    true_dmbs = np.array([compute_dmb_count(t) for t in y_true])
    violation_rate = np.mean(pred_dmbs < true_dmbs) * 100.0
    avg_overpad = np.mean(np.maximum(0, pred_dmbs - true_dmbs))

    r2_str = f"{r2:7.4f}" if not math.isnan(r2) else "   N/A "
    print(
        f"  {name:<28} | R2: {r2_str} | RMSE: {rmse:6.4f} ns | "
        f"MAE: {mae:6.4f} ns | RTC Violation: {violation_rate:5.1f}% | Avg Overpad: +{avg_overpad:.1f} bufs"
    )


# ---------------------------------------------------------------------------
# 1. Physics-Informed Graph Feature & Topological Level Extraction
# ---------------------------------------------------------------------------
CELL_VOCAB = ["nand", "nor", "and", "or", "xor", "xnor", "inv", "buf", "mux", "maj", "fa", "ha", "df", "click", "other"]

# Approximate intrinsic Sky130 cell delay priors (ns) for physics-guided node initialization
CELL_DELAY_PRIOR = {
    "nand": 0.06, "nor": 0.07, "and": 0.08, "or": 0.09, "xor": 0.14, "xnor": 0.14,
    "inv": 0.04, "buf": 0.06, "mux": 0.16, "maj": 0.18, "fa": 0.24, "ha": 0.15,
    "df": 0.25, "click": 0.20, "other": 0.10
}


def encode_cell_and_prior(cell_type):
    ct = cell_type.lower()
    vec = np.zeros(len(CELL_VOCAB), dtype=np.float32)
    prior = 0.10
    matched = False
    for idx, key in enumerate(CELL_VOCAB[:-1]):
        if key in ct:
            vec[idx] = 1.0
            prior = CELL_DELAY_PRIOR[key]
            matched = True
            break
    if not matched:
        vec[-1] = 1.0
    return vec, prior


def load_graph_sample(pkl_path, global_feats):
    with open(pkl_path, "rb") as f:
        G = pickle.load(f)

    nodes = list(G.nodes())
    node_idx = {n: i for i, n in enumerate(nodes)}
    N = len(nodes)

    xs = np.array([G.nodes[n].get("x", 0.0) for n in nodes], dtype=np.float32)
    ys = np.array([G.nodes[n].get("y", 0.0) for n in nodes], dtype=np.float32)
    span_x = max(float(xs.max() - xs.min()), 1.0)
    span_y = max(float(ys.max() - ys.min()), 1.0)

    # Compute exact longest-path topological level & analytical PERT delay arrival
    try:
        topo_order = list(nx.topological_sort(G))
    except nx.NetworkXUnfeasible:
        topo_order = nodes

    depth_map = {}
    pert_arrival = {}
    node_priors = {}

    for n in nodes:
        _, prior = encode_cell_and_prior(G.nodes[n].get("cell_type", "other"))
        drv = max(float(G.nodes[n].get("drive_strength", 1)), 1.0)
        out_deg = float(G.out_degree(n))
        # Load-adjusted cell delay prior
        node_priors[n] = prior * (1.0 + 0.12 * (out_deg / drv))

    for u in topo_order:
        if G.nodes[u].get("is_seq", 0) == 1:
            depth_map[u] = 0
            pert_arrival[u] = node_priors[u]
            continue
        preds = list(G.predecessors(u))
        if not preds:
            depth_map[u] = 0
            pert_arrival[u] = node_priors[u]
        else:
            depth_map[u] = max(depth_map.get(p, 0) for p in preds) + 1
            max_pred_arr = 0.0
            for p in preds:
                w_um = float(G.edges[p, u].get("manhattan_um", 0.0))
                wire_ns = 0.0012 * w_um  # ~1.2 ps/um Sky130 RC estimate
                max_pred_arr = max(max_pred_arr, pert_arrival.get(p, 0.0) + wire_ns)
            pert_arrival[u] = max_pred_arr + node_priors[u]

    max_pert_ns = max(pert_arrival.values()) if pert_arrival else 1.0
    max_d = max(max(depth_map.values()), 1)

    node_feats = []
    for n in nodes:
        data = G.nodes[n]
        ct_vec, _ = encode_cell_and_prior(data.get("cell_type", "other"))
        drv = float(data.get("drive_strength", 1)) / 8.0
        nx_coord = float(data.get("x", 0.0) - xs.min()) / span_x
        ny_coord = float(data.get("y", 0.0) - ys.min()) / span_y
        is_seq = float(data.get("is_seq", 0))
        in_deg = float(G.in_degree(n)) / 8.0
        out_deg = float(G.out_degree(n)) / 16.0
        ndepth = float(depth_map[n]) / 50.0  # Fixed physical scale (not per-graph normalized!)
        npert = float(pert_arrival[n]) / 10.0  # Fixed physical time scale (ns / 10)
        feat = np.concatenate([ct_vec, [drv, nx_coord, ny_coord, is_seq, in_deg, out_deg, ndepth, npert]])
        node_feats.append(feat)

    X_nodes = torch.tensor(np.array(node_feats), dtype=torch.float32)

    # Directed adjacency weighted by wire length (no self-loop dilution, mask sequential reset)
    adj = np.zeros((N, N), dtype=np.float32)
    for u, v, edata in G.edges(data=True):
        if G.nodes[v].get("is_seq", 0) == 1:
            continue  # Stop combinational propagation at stage flip-flops!
        i, j = node_idx[u], node_idx[v]
        dist_weight = 1.0 + (float(edata.get("manhattan_um", 0.0)) / 50.0)
        adj[j, i] = dist_weight

    row_sum = adj.sum(axis=1, keepdims=True)
    adj = np.divide(adj, row_sum, out=np.zeros_like(adj), where=row_sum > 1e-6)
    A_hat = torch.tensor(adj, dtype=torch.float32)

    G_global = torch.tensor(global_feats, dtype=torch.float32)
    y_target = float(G.graph["tcl_max_ns"])
    return {"X": X_nodes, "A": A_hat, "G": G_global, "pert_ns": max_pert_ns, "y": y_target}


# ---------------------------------------------------------------------------
# 2. Physics-Guided Residual DAG-GNN (Learns Post-Route Correction over PERT)
# ---------------------------------------------------------------------------
class PhysicsResidualDAG_GNN(nn.Module):
    def __init__(self, node_in_dim, global_in_dim, hidden_dim=48):
        super().__init__()
        self.node_enc = nn.Linear(node_in_dim, hidden_dim)
        self.mp1 = nn.Linear(hidden_dim * 2, hidden_dim)
        self.mp2 = nn.Linear(hidden_dim * 2, hidden_dim)

        self.head = nn.Sequential(
            nn.Linear(hidden_dim * 2 + global_in_dim + 1, 48),
            nn.SiLU(),
            nn.Linear(48, 24),
            nn.SiLU(),
        )
        # Predict multiplicative/additive correction over analytical PERT path delay
        self.scale_out = nn.Linear(24, 1)
        self.shift_out = nn.Linear(24, 1)
        self.logvar_out = nn.Linear(24, 1)

    def forward(self, X, A, G_feat, pert_ns):
        h = F.silu(self.node_enc(X))
        for mp in (self.mp1, self.mp2):
            agg = torch.matmul(A, h)
            h = F.silu(mp(torch.cat([h, agg], dim=-1))) + h

        # LogSumExp (smooth max) captures critical path bottleneck without single-node noise
        h_smax = torch.logsumexp(h, dim=0) - math.log(h.shape[0])
        h_mean = torch.mean(h, dim=0)

        pert_t = torch.tensor([pert_ns / 10.0], dtype=torch.float32)
        z = torch.cat([h_smax, h_mean, G_feat, pert_t], dim=-1)
        out = self.head(z)

        # Bounded scale factor around 1.0 prevents wild OOD extrapolation
        scale = 0.5 + 1.5 * torch.sigmoid(self.scale_out(out).squeeze(-1))
        shift = torch.tanh(self.shift_out(out).squeeze(-1)) * 2.0
        mean = pert_ns * scale + shift

        logvar = torch.clamp(self.logvar_out(out).squeeze(-1), min=-5.0, max=1.5)
        return mean, logvar


def gaussian_nll_loss(y_true, y_pred, logvar):
    inv_var = torch.exp(-logvar)
    return torch.mean(0.5 * inv_var * (y_true - y_pred) ** 2 + 0.5 * logvar)


def train_and_eval_gnn(train_graphs, test_graphs, epochs=260, lr=4e-3, seed=42):
    torch.manual_seed(seed)
    node_dim = train_graphs[0]["X"].shape[1]
    glob_dim = train_graphs[0]["G"].shape[0]

    model = PhysicsResidualDAG_GNN(node_dim, glob_dim, hidden_dim=48)
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=5e-3)

    for epoch in range(epochs):
        model.train()
        optimizer.zero_grad()
        preds, logvars, targets = [], [], []
        for g in train_graphs:
            m, lv = model(g["X"], g["A"], g["G"], g["pert_ns"])
            preds.append(m)
            logvars.append(lv)
            targets.append(g["y"])

        y_p = torch.stack(preds)
        y_lv = torch.stack(logvars)
        y_t = torch.tensor(targets, dtype=torch.float32)

        if epoch < 80:
            loss = F.huber_loss(y_p, y_t, delta=0.5)
        else:
            loss = gaussian_nll_loss(y_t, y_p, y_lv)

        loss.backward()
        optimizer.step()

    model.eval()
    test_means, test_sigmas = [], []
    with torch.no_grad():
        for g in test_graphs:
            m, lv = model(g["X"], g["A"], g["G"], g["pert_ns"])
            test_means.append(float(m.item()))
            test_sigmas.append(float(torch.exp(0.5 * lv).item()))

    return np.array(test_means), np.array(test_sigmas)


# ---------------------------------------------------------------------------
# 3. Main Pipeline with Topology-Invariant Features
# ---------------------------------------------------------------------------
def infer_family(design_id):
    did = design_id.lower()
    if "aes" in did:
        return "aes"
    if "mac" in did:
        return "mac"
    if "shift" in did or "alu" in did:
        return "shifter"
    return "multiplier"


def main():
    df = pd.read_csv("ml_dataset/dataset_summary.csv").drop_duplicates(subset=["design_id"]).reset_index(drop=True)
    df["family"] = df["design_id"].apply(infer_family)

    # Topology-invariant & stage-normalized physical features
    df["cell_density_um2"] = df["num_cells"] / df["die_area_um2"].clip(lower=1.0)
    df["avg_wire_per_edge"] = df["total_hpwl_um"] / df["num_edges"].clip(lower=1)
    df["seq_ratio"] = df["num_seq_cells"] / df["num_cells"].clip(lower=1)
    df["avg_fanout"] = df["num_edges"] / df["num_cells"].clip(lower=1)
    df["depth_x_wire"] = df["max_logic_depth"] * df["avg_wire_per_edge"]

    # Extract analytical PERT delay from each graph as a physics prior feature
    pert_list = []
    raw_graphs = []
    for _, row in df.iterrows():
        pkl_file = os.path.join("ml_dataset", "graphs", f"{row['design_id']}.pkl")
        g_tmp = load_graph_sample(pkl_file, np.zeros(1, dtype=np.float32))
        pert_list.append(g_tmp["pert_ns"])
        raw_graphs.append(g_tmp)

    df["pert_analytical_ns"] = pert_list

    # Notice: we use path/density/rate features instead of raw parallel gate counts!
    feature_cols = [
        "pipeline_stages",
        "placement_density",
        "max_logic_depth",
        "cell_density_um2",
        "avg_wire_per_edge",
        "seq_ratio",
        "avg_fanout",
        "depth_x_wire",
        "pert_analytical_ns",
    ]
    target_col = "post_route_tcl_max_ns"

    scaler = RobustScaler()
    X_all_scaled = scaler.fit_transform(df[feature_cols].values)
    for i, g in enumerate(raw_graphs):
        g["G"] = torch.tensor(X_all_scaled[i], dtype=torch.float32)

    id_indices = np.where(df["family"] != "aes")[0]
    train_idx, test_idx = train_test_split(
        id_indices, test_size=0.20, random_state=42, stratify=df.loc[id_indices, "family"]
    )

    X_train, y_train = df.loc[train_idx, feature_cols].values, df.loc[train_idx, target_col].values
    X_test, y_test = df.loc[test_idx, feature_cols].values, df.loc[test_idx, target_col].values

    print("=" * 100)
    print(f"EVALUATION A (v2): In-Distribution Stratified Split (Train={len(train_idx)}, Test={len(test_idx)})")
    print("=" * 100)

    rf = RandomForestRegressor(n_estimators=300, max_depth=10, random_state=42)
    rf.fit(X_train, y_train)
    evaluate_predictions("Random Forest (Physics)", y_test, rf.predict(X_test))

    xgb_model = xgb.XGBRegressor(
        n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.85, colsample_bytree=0.85, random_state=42
    )
    xgb_model.fit(X_train, y_train)
    evaluate_predictions("XGBoost (Physics)", y_test, xgb_model.predict(X_test))

    gnn_pred, gnn_sigma = train_and_eval_gnn([raw_graphs[i] for i in train_idx], [raw_graphs[i] for i in test_idx])
    evaluate_predictions("Physics-Residual DAG-GNN", y_test, gnn_pred, gnn_sigma)

    ood_idx = np.where(df["family"] == "aes")[0]
    if len(ood_idx) > 0:
        print("\n" + "=" * 100)
        print(f"EVALUATION B (v2): Out-of-Distribution Unseen Crypto Topology (Train={len(id_indices)} Arith, Test={len(ood_idx)} AES)")
        print("=" * 100)

        X_tr_all, y_tr_all = df.loc[id_indices, feature_cols].values, df.loc[id_indices, target_col].values
        X_ood, y_ood = df.loc[ood_idx, feature_cols].values, df.loc[ood_idx, target_col].values

        rf.fit(X_tr_all, y_tr_all)
        rf_ood = rf.predict(X_ood)
        evaluate_predictions("Random Forest (OOD AES)", y_ood, rf_ood)

        xgb_model.fit(X_tr_all, y_tr_all)
        xgb_ood = xgb_model.predict(X_ood)
        evaluate_predictions("XGBoost (OOD AES)", y_ood, xgb_ood)

        gnn_ood_pred, gnn_ood_sigma = train_and_eval_gnn([raw_graphs[i] for i in id_indices], [raw_graphs[i] for i in ood_idx])
        evaluate_predictions("Physics-Residual GNN (OOD)", y_ood, gnn_ood_pred, gnn_ood_sigma)

        print("\nDetailed AES-32bit OOD Predictions:")
        for k, idx in enumerate(ood_idx):
            did = df.loc[idx, "design_id"]
            actual_t = y_ood[k]
            print(
                f"  {did}: Actual={actual_t:.4f} ns (DMB={compute_dmb_count(actual_t)}) | "
                f"XGB={xgb_ood[k]:.4f} ns (DMB={compute_dmb_count(xgb_ood[k]*1.05)}) | "
                f"GNN={gnn_ood_pred[k]:.4f} ± {gnn_ood_sigma[k]:.4f} ns (Padded DMB={compute_dmb_count(gnn_ood_pred[k] + 1.5*gnn_ood_sigma[k])})"
            )


if __name__ == "__main__":
    main()
