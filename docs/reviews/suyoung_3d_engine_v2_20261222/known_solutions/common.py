"""Shared by the known problems: path to the engine, labels, small output files.  DEVELOPMENT_DATA_ONLY, physics_result false."""
import hashlib
import json
import os
from pathlib import Path
import sys

os.environ.setdefault("TI_SKIP_VERSION_CHECK", "ON")
HERE = Path(__file__).resolve().parent
SCRIPTS = next(p / "scripts" for p in HERE.parents if (p / "scripts" / "suyoung_3d_engine_v2.py").is_file())
sys.path.insert(0, str(SCRIPTS))

ENGINE_SHA256 = hashlib.sha256((SCRIPTS / "suyoung_3d_engine_v2.py").read_bytes()).hexdigest()       # taken at the start of a run
LABEL = "DEVELOPMENT_DATA_ONLY / SUYOUNG3D_ENGINE_V2 / KNOWN_PROBLEM"


def engine():
    import suyoung_3d_engine_v2 as eng
    return eng


def write(name, out_dir, inputs, line, result, passed, **more):
    """One small JSON: inputs, pass line (as written in the script), result."""
    p = Path(out_dir)
    p.mkdir(parents=True, exist_ok=True)
    doc = dict(label=LABEL, physics_result=False, problem=name, engine_sha256=ENGINE_SHA256, inputs=inputs, pass_line=line, passed=passed, result=result, **more)
    (p / f"{name}.json").write_text(json.dumps(doc, indent=1, default=float) + "\n")
    print(json.dumps(dict(problem=name, passed=passed, result=result), default=float))
