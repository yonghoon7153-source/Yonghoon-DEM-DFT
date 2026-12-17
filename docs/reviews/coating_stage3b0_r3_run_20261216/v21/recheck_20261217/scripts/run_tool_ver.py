"""Run the r3 tool at a chosen version (v2 source text or the v2.1 checkout file) with
REPO = the checkout.  The checkout is not modified: v2 source is exec'd with __file__ set to
the checkout path so REPO resolves to the checkout (the frozen files are byte-identical
between 7cc7d0a05 and 179fc7297).  Usage: run_tool_ver.py {v2|v21} <tool args...>"""
import sys, types
sys.dont_write_bytecode = True
CK = "/tmp/claude-0/s/185331330936/scratchpad/wt_coat_v21_recheck"
OUT = "/tmp/claude-0/s/185331330936/scratchpad/coat_v21_recheck_out"
ver = sys.argv[1]
args = sys.argv[2:]
tool_path = CK + "/scripts/coating_mpm_stage3b0_r3.py"
src_path = OUT + "/v2_tool/coating_mpm_stage3b0_r3_v2.py" if ver == "v2" else tool_path
src = open(src_path, encoding="utf-8").read()
sys.path.insert(0, CK + "/scripts")
mod = types.ModuleType("coating_mpm_stage3b0_r3")
mod.__file__ = tool_path
sys.modules["coating_mpm_stage3b0_r3"] = mod
exec(compile(src, tool_path, "exec"), mod.__dict__)
sys.exit(mod.main(args))
