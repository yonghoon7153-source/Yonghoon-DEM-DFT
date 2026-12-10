"""Extra two-disk snapshot. A positive gap exceeds the whole approach in a step."""
from pathlib import Path
import runpy,io,contextlib,json
with contextlib.redirect_stdout(io.StringIO()):
    m=runpy.run_path(str(Path(__file__).with_name("normal.py")))
step=m["dt"]*m["cm"].V_B/m["h"]
r=m["pair"](19,[.5,0.],-.01)
assert step<.01 and r["net_angle"]>5
print(json.dumps({"gap_h":.01,"approach_in_one_step_h":step,"remaining_geometric_gap_h":.01-step,"projector":r},sort_keys=True,indent=2))
