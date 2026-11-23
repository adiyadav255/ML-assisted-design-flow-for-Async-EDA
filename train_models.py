#!/usr/bin/env python3
"""
ML Training & Evaluation Suite for Bundled-Data Asynchronous Timing Closure
Compares:
  1. Random Forest Regressor (Tabular Baseline)
  2. XGBoost Regressor (Tabular Gradient-Boosted Baseline)
  3. Uncertainty-Aware Netlist GNN (Graph Surrogate predicting mean T_CL,max + variance sigma^2)

Evaluates both:
  - Split A: Stratified 80/20 In-Distribution Split (Multipliers, MACs, Shifters)
  - Split B: Out-of-Distribution (OOD) Holdout Evaluation (Unseen AES Rounds)
"""

import os
import math
import pickle
import numpy as np
import pandas as pd
import networkx as nx

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
import xgboost as xgb

import torch
import torch.nn as nn
import torch.nn.functional as F


# ---------------------------------------------------------------------------
# 1. Analytical RTC Buffer Sizing Helper
# ---------------------------------------------------------------------------
def compute_dmb_count(tcl_ns, t_setup_ns=0.16, t_click_ns=0.35, t_buf_ns=0.085):
    req = max(0.0, float(tcl_ns) + t_setup_ns - t_click_ns)
    return math.ceil(req / t_buf_ns)


def evaluate_predictions(name, y_true, y_pred, sigma_pred=None):
    r2 = r2_score(y_true, y_pred) if len(y_true) >= 2 else float("nan")
    rmse = math.sqrt(mean_squared_error(y_true, y_pred))
    mae = mean_absolute_error(y_true, y_pred)

    # Check RTC closure rate if we pad by +1.5 * sigma (or small 5% margin for deterministic models)
    if sigma_pred is not None:
        safe_tcl = y_pred + 1.5 * sigma_pred
    else:
        safe_tcl = y_pred * 1.05

    pred_dmbs = np.array([compute_dmb_count(t) for t in safe_tcl])
    true_dmbs = np.array([compute_dmb_count(t) for t in y_true])
    # Setup violation occurs if predicted DMB count < true required DMB count
    violation_rate = np.mean(pred_dmbs < true_dmbs) * 100.0
    avg_overpad = np.mean(np.maximum(0, pred_dmbs - true_dmbs))

    print(
        f"  {name:<26} | R2: {r2:7.4f} | RMSE: {rmse:6.4f} ns | "
        f"MAE: {mae:6.4f} ns | RTC Violation: {violation_rate:5.1f}% | Avg Overpad: +{avg_overpad:.1f} bufs"
    )
    return {"model": name, "r2": r2, "rmse": rmse, "mae": mae}


# ---------------------------------------------------------------------------
# 2. Graph Data Loader for PyTorch GNN
# ---------------------------------------------------------------------------
CELL_VOCAB = ["nand", "nor", "and", "or", "xor", "xnor", "inv", "buf", "mux", "maj", "fa", "ha", "df", "click", "other"]


def encode_cell_type(cell_type):
    ct = cell_type.lower()
    vec = np.zeros(len(CELL_VOCAB), dtype=np.float32)
    matched = False
    for idx, key in enumerate(CELL_VOCAB[:-1]):
        if key in ct:
            vec[idx] = 1.0
            matched = True
            break
    if not matched:
        vec[-1] = 1.0
    return vec


def load_graph_sample(pkl_path, global_feats):
    with open(pkl_path, "rb") as f:
        G = pickle.load(f)

    nodes = list(G.nodes())
    node_idx = {n: i for i, n in enumerate(nodes)}
    N = len(nodes)

    xs = np.array([G.nodes[n].get("x", 0.0) for n in nodes], dtype=np.float32)
    ys = np.array([G.nodes[n].get("y", 0.0) for n in nodes], dtype=np.float32)
    max_x = max(float(xs.max()), 1.0)
    max_y = max(float(ys.max()), 1.0)

    # Topological depth approximation
    try:
        topo_order = list(nx.topological_sort(G))
        depth_map = {}
        for u in topo_order:
            preds = list(G.predecessors(u))
            depth_map[u] = 0 if not preds else max(depth_map[p] for p in preds) + 1
    except nx.NetworkXUnfeasible:
        depth_map = {n: 0 for n in nodes}
    max_d = max(max(depth_map.values()), 1)

    node_feats = []
    for n in nodes:
        data = G.nodes[n]
        ct_vec = encode_cell_type(data.get("cell_type", "other"))
        drv = float(data.get("drive_strength", 1)) / 8.0
        nx_coord = float(data.get("x", 0.0)) / max_x
        ny_coord = float(data.get("y", 0.0)) / max_y
        is_seq = float(data.get("is_seq", 0))
        in_deg = float(G.in_degree(n)) / 8.0
        out_deg = float(G.out_degree(n)) / 16.0
        ndepth = float(depth_map[n]) / max_d
        feat = np.concatenate([ct_vec, [drv, nx_coord, ny_coord, is_seq, in_deg, out_deg, ndepth]])
        node_feats.append(feat)

    X_nodes = torch.tensor(np.array(node_feats), dtype=torch.float32)

    # Build row-normalized directed adjacency + self-loops (weighted by wire distance)
    adj = np.eye(N, dtype=np.float32)
    for u, v, edata in G.edges(data=True):
        i, j = node_idx[u], node_idx[v]
        dist_weight = 1.0 + (float(edata.get("manhattan_um", 0.0)) / 100.0)
        adj[j, i] += dist_weight  # Forward signal propagation u -> v

    row_sum = adj.sum(axis=1, keepdims=True)
    adj = adj / np.maximum(row_sum, 1e-6)
    A_hat = torch.tensor(adj, dtype=torch.float32)

    G_global = torch.tensor(global_feats, dtype=torch.float32)
    y_target = float(G.graph["tcl_max_ns"])
    return {"X": X_nodes, "A": A_hat, "G": G_global, "y": y_target}


# ---------------------------------------------------------------------------
# 3. Uncertainty-Aware Netlist DAG-GNN Model (Patil et al., 2026)
# ---------------------------------------------------------------------------
class UncertaintyNetlistGNN(nn.Module):
    def __init__(self, node_in_dim, global_in_dim, hidden_dim=64):
        super().__init__()
        self.node_enc = nn.Linear(node_in_dim, hidden_dim)
        self.mp1 = nn.Linear(hidden_dim * 2, hidden_dim)
        self.mp2 = nn.Linear(hidden_dim * 2, hidden_dim)
        self.mp3 = nn.Linear(hidden_dim * 2, hidden_dim)

        # Fuse pooled graph representation (mean + max) with global placement features
        self.head = nn.Sequential(
            nn.Linear(hidden_dim * 2 + global_in_dim, 64),
            nn.ReLU(),
            nn.Linear(64, 32),
            nn.ReLU(),
        )
        self.mean_out = nn.Linear(32, 1)
        self.logvar_out = nn.Linear(32, 1)

    def forward(self, X, A, G_feat):
        h = F.relu(self.node_enc(X))
        for mp in (self.mp1, self.mp2, self.mp3):
            agg = torch.matmul(A, h)
            h = F.relu(mp(torch.cat([h, agg], dim=-1))) + h

        # Max pooling captures critical path bottleneck; mean pooling captures overall congestion
        h_max = torch.max(h, dim=0).values
        h_mean = torch.mean(h, dim=0)
        z = torch.cat([h_max, h_mean, G_feat], dim=-1)
        out = self.head(z)

        mean = self.mean_out(out).squeeze(-1)
        # Clamp log-variance for numerical stability
        logvar = torch.clamp(self.logvar_out(out).squeeze(-1), min=-6.0, max=2.0)
        return mean, logvar


def gaussian_nll_loss(y_true, y_pred, logvar):
    inv_var = torch.exp(-logvar)
    return torch.mean(0.5 * inv_var * (y_true - y_pred) ** 2 + 0.5 * logvar)


def train_and_eval_gnn(train_graphs, test_graphs, epochs=220, lr=3e-3, seed=42):
    torch.manual_seed(seed)
    node_dim = train_graphs[0]["X"].shape[1]
    glob_dim = train_graphs[0]["G"].shape[0]

    model = UncertaintyNetlistGNN(node_dim, glob_dim, hidden_dim=64)
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-3)

    # Full-batch gradient updates prevent small-batch oscillation (Patil et al., 2026)
    for epoch in range(epochs):
        model.train()
        optimizer.zero_grad()
        preds, logvars, targets = [], [], []
        for g in train_graphs:
            m, lv = model(g["X"], g["A"], g["G"])
            preds.append(m)
            logvars.append(lv)
            targets.append(g["y"])

        y_p = torch.stack(preds)
        y_lv = torch.stack(logvars)
        y_t = torch.tensor(targets, dtype=torch.float32)

        # Warm up with MSE for first 60 epochs, then transition to Gaussian NLL
        if epoch < 60:
            loss = F.mse_loss(y_p, y_t)
        else:
            loss = gaussian_nll_loss(y_t, y_p, y_lv)

        loss.backward()
        optimizer.step()

    model.eval()
    test_means, test_sigmas = [], []
    with torch.no_grad():
        for g in test_graphs:
            m, lv = model(g["X"], g["A"], g["G"])
            test_means.append(float(m.item()))
            test_sigmas.append(float(torch.exp(0.5 * lv).item()))

    return np.array(test_means), np.array(test_sigmas)


# ---------------------------------------------------------------------------
# 4. Main Experiment Pipeline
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
    csv_path = "ml_dataset/dataset_summary.csv"
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Could not find {csv_path}")

    df = pd.read_csv(csv_path).drop_duplicates(subset=["design_id"]).reset_index(drop=True)
    df["family"] = df["design_id"].apply(infer_family)

    # Derived physical density & topology ratios (pre-route features only)
    df["cell_density_um2"] = df["num_cells"] / df["die_area_um2"].clip(lower=1.0)
    df["avg_wire_per_edge"] = df["total_hpwl_um"] / df["num_edges"].clip(lower=1)
    df["seq_ratio"] = df["num_seq_cells"] / df["num_cells"].clip(lower=1)

    feature_cols = [
        "bit_width",
        "pipeline_stages",
        "placement_density",
        "num_cells",
        "num_edges",
        "num_seq_cells",
        "die_area_um2",
        "total_hpwl_um",
        "max_logic_depth",
        "cell_density_um2",
        "avg_wire_per_edge",
        "seq_ratio",
    ]
    target_col = "post_route_tcl_max_ns"

    print(f"Loaded {len(df)} unique designs across families:\n{df['family'].value_counts().to_string()}\n")

    # Standardize global tabular features for GNN fusion
    scaler = StandardScaler()
    X_all_scaled = scaler.fit_transform(df[feature_cols].values)

    # Pre-load all NetworkX graphs
    graphs = []
    for idx, row in df.iterrows():
        pkl_file = os.path.join("ml_dataset", "graphs", f"{row['design_id']}.pkl")
        graphs.append(load_graph_sample(pkl_file, X_all_scaled[idx]))

    # =======================================================================
    # EXPERIMENT A: Stratified In-Distribution Split (Multipliers, MACs, Shifters)
    # =======================================================================
    id_mask = df["family"] != "aes"
    id_indices = np.where(id_mask)[0]
    train_idx, test_idx = train_test_split(
        id_indices, test_size=0.20, random_state=42, stratify=df.loc[id_indices, "family"]
    )

    X_train, y_train = df.loc[train_idx, feature_cols].values, df.loc[train_idx, target_col].values
    X_test, y_test = df.loc[test_idx, feature_cols].values, df.loc[test_idx, target_col].values

    print("=" * 95)
    print(f"EVALUATION A: In-Distribution Stratified Split (Train={len(train_idx)}, Test={len(test_idx)})")
    print("=" * 95)

    rf = RandomForestRegressor(n_estimators=300, max_depth=10, random_state=42)
    rf.fit(X_train, y_train)
    evaluate_predictions("Random Forest (Tabular)", y_test, rf.predict(X_test))

    xgb_model = xgb.XGBRegressor(
        n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.85, colsample_bytree=0.85, random_state=42
    )
    xgb_model.fit(X_train, y_train)
    evaluate_predictions("XGBoost (Tabular)", y_test, xgb_model.predict(X_test))

    gnn_pred, gnn_sigma = train_and_eval_gnn([graphs[i] for i in train_idx], [graphs[i] for i in test_idx])
    evaluate_predictions("Uncertainty DAG-GNN", y_test, gnn_pred, gnn_sigma)

    # =======================================================================
    # EXPERIMENT B: Out-of-Distribution (OOD) Holdout (Unseen AES Rounds)
    # =======================================================================
    ood_idx = np.where(df["family"] == "aes")[0]
    if len(ood_idx) > 0:
        print("\n" + "=" * 95)
        print(f"EVALUATION B: Out-of-Distribution Unseen Crypto Topology (Train={len(id_indices)} Arith, Test={len(ood_idx)} AES)")
        print("=" * 95)

        X_tr_all, y_tr_all = df.loc[id_indices, feature_cols].values, df.loc[id_indices, target_col].values
        X_ood, y_ood = df.loc[ood_idx, feature_cols].values, df.loc[ood_idx, target_col].values

        rf.fit(X_tr_all, y_tr_all)
        evaluate_predictions("Random Forest (OOD AES)", y_ood, rf.predict(X_ood))

        xgb_model.fit(X_tr_all, y_tr_all)
        evaluate_predictions("XGBoost (OOD AES)", y_ood, xgb_model.predict(X_ood))

        gnn_ood_pred, gnn_ood_sigma = train_and_eval_gnn([graphs[i] for i in id_indices], [graphs[i] for i in ood_idx])
        evaluate_predictions("Uncertainty DAG-GNN (OOD)", y_ood, gnn_ood_pred, gnn_ood_sigma)

        print("\nDetailed AES-32bit OOD Predictions:")
        for k, idx in enumerate(ood_idx):
            did = df.loc[idx, "design_id"]
            actual_t = y_ood[k]
            pred_t = gnn_ood_pred[k]
            sig_t = gnn_ood_sigma[k]
            dmb_actual = compute_dmb_count(actual_t)
            dmb_pred = compute_dmb_count(pred_t + 1.5 * sig_t)
            print(
                f"  {did}: Actual T_CL={actual_t:.4f} ns (DMB={dmb_actual}) | "
                f"GNN Pred={pred_t:.4f} ± {sig_t:.4f} ns -> Padded DMB={dmb_pred}"
            )


if __name__ == "__main__":
    main()
