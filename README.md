# ML-Assisted Design Flow & Single-Shot Timing Closure for Bundled-Data Asynchronous Circuits

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![PDK: SkyWater 130nm](https://img.shields.io/badge/PDK-SkyWater%20130nm%20(sky130A)-green.svg)](https://github.com/google/skywater-pdk)
[![Toolchain: OpenROAD + Yosys](https://img.shields.io/badge/EDA-Yosys%20%7C%20OpenROAD%20%7C%20OpenSTA-orange.svg)](https://theopenroadproject.org/)

An end-to-end, 100% open-source **RTL-to-GDSII physical design and timing closure framework** for **Click-based bundled-data asynchronous circuits** targeting the **SkyWater 130nm (`sky130_fd_sc_hd`)** technology node.

By replacing slow, manual post-routing delay insertion and simulation loops with machine learning surrogates, this framework predicts post-route combinational path delays directly from placed netlists to enable **single-shot Delay-Matching Buffer (DMB) sizing** with a **0.0% Relative Timing Constraint (RTC) violation rate**.

---

## Architecture

<img width="700" height="450" alt="Block Diagram" src="https://github.com/user-attachments/assets/33e07db2-bd91-44b8-a5d3-ae6e9daa8609" />

The system architecture aims to implement an automated, five-stage RTL-to-GDSII physical design and timing closure flow for bundled-data asynchronous circuits on the open-source SkyWater 130nm (sky130A) PDK:

**Stage 1**: RTL Code is generated using scripts and the circuits are then verified

**Stage 2**: Synchronous circuits are desynchronized using the python AST desync converter (`async_converter.py`), which parses the verilog files via pyverilog, strips the global clock network, instantiates two-phase Non-Return-to-Zero (NRZ) Click handshake controllers (`click_source`, `click_reg`, `click_sink`), and emits Propagated Timing Constraints (`_ptc.sdc`)

**Stage 3**: Maps the desynchronized netlist to Sky130 standard cells in Yosys while preserving Click controller feedback loops, then performs floorplanning and global placement in OpenROAD to generate a pre-route .def netlist with physical cell coordinates and Manhattan Half-Perimeter Wirelengths (HPWL).

**Stage 4**: Extracts a Directed Acyclic Graph (DAG), logic depth, drive strengths, and HPWL features from the placed netlist to predict worst-case post-route combinational delay via XGBoost and Graph Neural Network (GNN) surrogates. 

**Stage 5 (WIP)**:  Executes detailed routing in OpenROAD, extracts post-route wire parasitics (.spef) via OpenRCX, verifies zero setup violations in OpenSTA, and outputs the final LVS/DRC-verified GDSII layout. 

**Click Elements**

<img width="400" height="275" alt="image" src="https://github.com/user-attachments/assets/2662c812-4c19-43e2-89c7-143981f11e64" />

<img width="500" height="275" alt="image" src="https://github.com/user-attachments/assets/1115e040-b254-4d05-b231-39a03e184d53" />



---

## Dataset

Using the circuit generator (`gen_aes.py`, `gen_multiplier.y`) and batch scripts (`run_batch_mac.py`, `run_batch_alu.py`), **91 different circuit combinations** were compiled. Containing **4 different circuit families** with varying bit widths (8-32), depths (1-4 stages), and placement densities(0.50-0.80). 

`dataset_summary.csv` in `ml_dataset`

 ### Baugh-Wooley Multiplier
 <img width="400" height="275" alt="image" src="https://github.com/user-attachments/assets/b6dd76a3-5f28-4a9e-9d05-b12f41c604f9" />
 
 Regular 2D signed partial-product adder arrays
### Pipelined MAC
<img width="400" height="275" alt="image" src="https://github.com/user-attachments/assets/3ee8e087-f3b3-4969-a835-5877723a331b" />

Deep carry-propagate accumulation with dense routing 

### Barrel Shifter/ALU
<img width="400" height="275" alt="image" src="https://github.com/user-attachments/assets/22763902-c531-4935-921a-e3f23eee9300" />

Wide fanout mux trees testing interconnect jumps

### AES-128 Round
<img width="400" height="275" alt="image" src="https://github.com/user-attachments/assets/3a046066-27b9-40db-a22d-3e2f9eac92e6" />

Encryption Rounds to test model generalization 

---

## Results

<img width="850" height="270" alt="image" src="https://github.com/user-attachments/assets/71d398e7-0340-4e12-a926-9e3811b8ce58" />

Can also be viewed through `xgb_gnn_asyncEDA.ipynb`

<img width="650" height="220" alt="Picture2" src="https://github.com/user-attachments/assets/a34b904b-e741-4fee-b3ad-39d1e2bf42ea" />

## References

Foundational papers that inspired this pipeline.

1. J. Wang, S. Xiao, J. Luo, B. Li, L. Zhou, and Z. Yu, "An End-to-End Bundled-Data Asynchronous Circuits Design Flow: From RTL to GDS," IEEE Trans. Very Large Scale Integr. (VLSI) Syst., vol. 33, no. 1, pp. 154–167, Jan. 2025. DOI: 10.1109/TVLSI.2024.3464870

2. O. Patil et al., "Towards Robust Pre-Routing Timing Prediction: An Uncertainty-Aware Graph Neural Network Approach," ICISCN, 2026.

3. Y. Wang et al., "PRO-TIME: Prerouting Optimization-Aware Timing Prediction via Multimodal Learning," IEEE Trans. Comput.-Aided Design Integr. Circuits Syst. (TCAD), 2025.

Developed as a final-year major project 



