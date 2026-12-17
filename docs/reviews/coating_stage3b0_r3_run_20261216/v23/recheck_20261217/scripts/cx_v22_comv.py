"""honest per-disk separation_com_v NaN component (SEPARATED disk): record path form and class, v21 vs v22."""
from _common import T, drv, short, emit, VER

rec_paths = [r["path"] for r in drv.nonfinite_walk({"per_disk_separation": [{"separation_com_v": [float("nan"), 0.0]}]},
                                                  site="core_return")]
emit("walk_paths_for_NaN_component", rec_paths)
emit("regex_refuses_component_path", [any(rx.fullmatch(p) for rx in drv._NON_FLOAT_RETURN_LEAF_RE)
                                      for p in rec_paths] if hasattr(drv, "_NON_FLOAT_RETURN_LEAF_RE") else "n/a (v21)")
