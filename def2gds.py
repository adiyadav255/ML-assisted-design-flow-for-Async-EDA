import os
import pya

pdk_base = os.path.expanduser("~/miniforge3/envs/eda/share/pdk/sky130A")
tlef = os.path.join(pdk_base, "libs.ref/sky130_fd_sc_hd/techlef/sky130_fd_sc_hd__min.tlef")
clef = os.path.join(pdk_base, "libs.ref/sky130_fd_sc_hd/lef/sky130_fd_sc_hd.lef")
stdcell_gds = os.path.join(pdk_base, "libs.ref/sky130_fd_sc_hd/gds/sky130_fd_sc_hd.gds")

layout = pya.Layout()
opts = pya.LoadLayoutOptions()
lefdef_cfg = opts.lefdef_config
lefdef_cfg.lef_files = [tlef, clef]
lefdef_cfg.read_lef_with_def = True
lefdef_cfg.macro_resolution_mode = 1

layout.read(def_in, opts)

if os.path.exists(stdcell_gds):
    gds_lib = pya.Layout()
    gds_lib.read(stdcell_gds)
    for cell in layout.each_cell():
        src_cell = gds_lib.cell(cell.name)
        if src_cell is not None:
            cell.copy_tree(src_cell)

layout.write(gds_out)
print(f"Successfully wrote {gds_out}!")
