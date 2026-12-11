"""Tiny arithmetic probe of the frozen producer's rounding and the frozen C1R rule."""
import inspect
import json
import sys
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path("scripts").resolve()))
import suyoung_3d_wave1f as frozen

code = Path("scripts/suyoung_3d_am_benchmark.py").read_text(encoding="utf8")
assert 'round(phi_se_c / fv_res["sigma_rel"], 4)' in code
assert 'phi_se_voxel=round(phi_se_vox, 5)' in code
arg = (D("5.588100"), D("5.588130"), D("0.312580"), D("0.312584"))
raw = frozen.evaluate_c1r_roll(*map(float,arg))
serialized = (round(float(arg[0]),4),round(float(arg[1]),4),round(float(arg[2]),5),round(float(arg[3]),5))
observed = frozen.evaluate_c1r_roll(*serialized)
assert raw["status"] == "TECH_ERROR" and observed["status"] == "EXACT"
print(json.dumps({"interpretation":"Synthetic values distinguish archived-field equality from full-precision invariance.", "raw_inputs":list(map(str,arg)),"pre_rounding_result":raw,"reported_inputs":serialized,"on_reported_fields":observed},indent=2))
