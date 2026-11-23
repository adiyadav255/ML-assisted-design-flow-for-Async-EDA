with open("async_converter.py", "r") as f:
    code = f.read()

old_block = """        # 1. Extract primary I/O ports
        for item in top_module.items:
            if isinstance(item, vast.Decl):
                for decl_item in item.list:
                    if isinstance(decl_item, vast.Input):
                        if decl_item.name not in [self.clk_name, self.rst_name]:
                            self.inports.add(decl_item.name)
                    elif isinstance(decl_item, vast.Output):
                        self.outports.add(decl_item.name)"""

new_block = """        # 1. Extract primary I/O ports (supports both ANSI portlist and body Decl)
        port_nodes = []
        if top_module.portlist:
            for p in top_module.portlist.ports:
                if hasattr(p, 'first'):
                    port_nodes.append(p.first)
                else:
                    port_nodes.append(p)
        for item in top_module.items:
            if isinstance(item, vast.Decl):
                port_nodes.extend(item.list)

        for decl_item in port_nodes:
            if isinstance(decl_item, vast.Input):
                if decl_item.name not in [self.clk_name, self.rst_name]:
                    self.inports.add(decl_item.name)
            elif isinstance(decl_item, vast.Output):
                self.outports.add(decl_item.name)"""

assert old_block in code, "Could not find target block in async_converter.py"
code = code.replace(old_block, new_block)
with open("async_converter.py", "w") as f:
    f.write(code)
print("Patched async_converter.py successfully!")
