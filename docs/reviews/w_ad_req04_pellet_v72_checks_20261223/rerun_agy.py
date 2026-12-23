"""The Antigravity program of the review of v7.1, unchanged, on the module of the tree it lies in:  python3 -B rerun_agy.py

Its last lines read a copy with one pair twice and count the faces that were let through; v7.2 refuses that copy (what the finding asked for), so the program would stop before its last print.
Here a refusal of exactly that copy (face 99998) counts as 0 faces let through and is said in a line of its own; nothing else is changed."""
import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True
PROGRAM = Path(__file__).resolve().parents[1] / "agy_req04p_v71_evidence_20261223/verify_req04p_v71.py"
spec = importlib.util.spec_from_file_location("agy_v71", PROGRAM)
agy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agy)
wb = sys.modules["req04_weak_boundary"]
real = wb.read_face_copy


def read(blob, *rest, **more):
    try:
        return real(blob, *rest, **more)
    except wb.WeakBoundaryError as exc:
        if b",99998," in blob and exc.reason == "face_list_duplicate":
            print(f"  (the copy with one pair twice is refused: {exc.reason})")
            return []
        raise


wb.read_face_copy = read
raise SystemExit(agy.main())
