import re
import matplotlib.pyplot as plt
import matplotlib.patches as patches

def_file = "bw_mult_8bit_1stage_d50_placed.def"
with open(def_file) as f:
    text = f.read()

# Parse DIEAREA
m_die = re.search(r"DIEAREA\s*\(\s*(\d+)\s+(\d+)\s*\)\s*\(\s*(\d+)\s+(\d+)\s*\)", text)
x0, y0, x1, y1 = [int(v) / 1000.0 for v in m_die.groups()] if m_die else (0, 0, 100, 100)

# Parse COMPONENTS
comp_block = re.search(r"COMPONENTS\s+\d+\s*;(.*?)END COMPONENTS", text, re.S).group(1)
cells = re.findall(r"-\s+(\S+)\s+(\S+).*?PLACED\s*\(\s*(\d+)\s+(\d+)\s*\)", comp_block, re.S)

fig, ax = plt.subplots(figsize=(8, 8), dpi=200)
ax.add_patch(patches.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor="black", lw=1.5))

for inst, macro, x_dbu, y_dbu in cells:
    x, y = int(x_dbu) / 1000.0, int(y_dbu) / 1000.0
    is_click = "click" in inst.lower()
    is_ff = "df" in macro.lower()
    color = "#e63946" if is_click else ("#457b9d" if is_ff else "#a8dadc")
    w = 3.5 if is_click else (4.0 if is_ff else 2.2)
    ax.add_patch(patches.Rectangle((x, y), w, 2.72, facecolor=color, edgecolor="none", alpha=0.85))

ax.set_xlim(x0 - 2, x1 + 2)
ax.set_ylim(y0 - 2, y1 + 2)
ax.set_aspect("equal")
ax.set_xlabel("X (µm)")
ax.set_ylabel("Y (µm)")
ax.set_title(f"Placed Layout: {def_file} (Red = Click Controllers, Blue = Flip-Flops, Cyan = Logic)")
plt.tight_layout()
plt.savefig("placed_layout.png")
print("Saved placed_layout.png")
