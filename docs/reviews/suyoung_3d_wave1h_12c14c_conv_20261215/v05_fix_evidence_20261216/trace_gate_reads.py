#!/usr/bin/env python3
"""Wave 1H v0.5 evidence (FIX-1 inventory, ledger W1HHC-P101 / W1HHA-P201): which numbers of the evaluation inputs do
the verdict functions read?  Traced from the code, not listed by hand.

Run from the repository root:
    python3 -B docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v05_fix_evidence_20261216/trace_gate_reads.py

The assembled records (sealed 12c receipt + sealed 12c t16 of Wave 1G Stage 1; a 14c receipt + t16 from the test
fixture), the sealed 12c t16 and a 12c recompute are wrapped in dict / list subclasses that log every number handed
out (and every container compared whole with == / !=) with the function that asked; then evaluate_w1h_refine_12c_14c
and check_reuse_binding_w1h run on a GO case, a machine-HOLD case and a non-percolating case.  The v0.5 entry walk
(raw_number_errors_w1h) reads every number by design and is left out of the log.  Output: per input role, every number
path ([] = any list index) and its readers, sorted - deterministic, no number values.  No 14c result, no server."""
from __future__ import annotations

import collections
import copy
import json
from pathlib import Path
import sys
from unittest import mock

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "scripts"))
import suyoung_3d_wave1g as w1g  # noqa: E402
import suyoung_3d_wave1h as w1h  # noqa: E402
import test_suyoung_3d_wave1h as tw  # noqa: E402

READS: dict = collections.defaultdict(set)
_HERE = Path(__file__).resolve()


def _norm(path) -> str:
    return ".".join("[]" if isinstance(p, int) else str(p) for p in path)


def _reader() -> str:
    f = sys._getframe(2)
    while f is not None and (Path(f.f_code.co_filename).resolve() == _HERE or f.f_code.co_name.startswith("<")):
        f = f.f_back
    return f"{Path(f.f_code.co_filename).stem}.{f.f_code.co_name}" if f is not None else "?"


def _leaves(x, path, out) -> None:
    if isinstance(x, dict):
        for k, v in dict.items(x):
            _leaves(v, path + (k,), out)
    elif isinstance(x, list):
        for i, v in enumerate(list.__iter__(x)):
            _leaves(v, path + (i,), out)
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        out.append(path)


def _log(role, path, v, how="") -> None:
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        READS[(role, _norm(path))].add(_reader() + how)


class TD(dict):
    _role, _path = "?", ()

    def __getitem__(self, k):
        v = dict.__getitem__(self, k)
        _log(self._role, self._path + (k,), v)
        return v

    def get(self, k, d=None):
        if k not in self:
            return d
        return self[k]

    def values(self):
        return [self[k] for k in dict.keys(self)]

    def items(self):
        return [(k, self[k]) for k in dict.keys(self)]

    def __eq__(self, other):
        _whole(self)
        if isinstance(other, (TD, TL)):
            _whole(other)
        return dict.__eq__(self, other)

    def __ne__(self, other):
        return not self.__eq__(other)

    __hash__ = None


class TL(list):
    _role, _path = "?", ()

    def __getitem__(self, i):
        v = list.__getitem__(self, i)
        if not isinstance(i, slice):
            _log(self._role, self._path + (i if i >= 0 else len(self) + i,), v)
        return v

    def __iter__(self):
        for i, v in enumerate(list.__iter__(self)):
            _log(self._role, self._path + (i,), v)
            yield v

    def __eq__(self, other):
        _whole(self)
        if isinstance(other, (TD, TL)):
            _whole(other)
        return list.__eq__(self, other)

    def __ne__(self, other):
        return not self.__eq__(other)

    __hash__ = None


def _whole(x) -> None:
    lv: list = []
    _leaves(x, x._path, lv)
    for p in lv:
        READS[(x._role, _norm(p))].add(_reader() + " (==)")


def wrap(x, role, path=()):
    if isinstance(x, dict):
        d = TD({k: wrap(v, role, path + (k,)) for k, v in x.items()})
        d._role, d._path = role, path
        return d
    if isinstance(x, list):
        lst = TL([wrap(v, role, path + (i,)) for i, v in enumerate(x)])
        lst._role, lst._path = role, path
        return lst
    return x


def plain(x):
    if isinstance(x, dict):
        return {k: plain(v) for k, v in dict.items(x)}
    if isinstance(x, list):
        return [plain(v) for v in list.__iter__(x)]
    return x


def run_case(label: str, mutate=None) -> str:
    pins = w1h.WAVE1H_REUSE_12C
    load = lambda p: json.loads(p.read_text(encoding="utf-8"))  # noqa: E731
    r101 = load(tw.STAGE1_DIR / "out_wave1g" / f"{tw.G1}.json")
    r202 = load(tw.STAGE1_DIR / "out_wave1g" / f"{tw.G3}.json")
    t101 = load(tw.STAGE1_DIR / "post_stage1" / f"t16_{tw.G1}.json")
    t202 = load(tw.STAGE1_DIR / "post_stage1" / f"t16_{tw.G3}.json")
    _r, h1, _r2, h2 = tw._four_receipts(w1h, run_id=tw.TEST_RUN_ID)
    if mutate is not None:
        mutate(h1)
    recs = [wrap(w1h.assemble_eval_input_w1h(r101, t101), "receipt_12c+t16_12c_sealed"), wrap(h1, "receipt_14c+t16_14c"),
            wrap(w1h.assemble_eval_input_w1h(r202, t202), "receipt_12c+t16_12c_sealed"), wrap(h2, "receipt_14c+t16_14c")]
    b = {tw.G1: {"status": "OK", "run_id": tw.TEST_RUN_ID}, tw.G3: {"status": "OK", "run_id": tw.TEST_RUN_ID}}
    res = w1h.evaluate_w1h_refine_12c_14c(*recs, reuse_binding=b, reuse_inputs={tw.G1: [], tw.G3: []},
                                          run_id=tw.TEST_RUN_ID)
    recomp = copy.deepcopy(t101)
    recomp["w1h_provenance"] = tw._full_provenance(f"{tw.G1}.npz", pins[tw.G1]["npz_sha256"], pins[tw.G1]["npz_bytes"])
    recomp["w1h_test_only"] = False
    recomp["w1h_run"] = {"run_id": tw.TEST_RUN_ID, "wave1h_tool_sha256": tw._tool_fingerprints()["wave1h_tool_sha256"]}
    recomp["w1h_window"] = tw._window_record_test(t101["window_box"][0], t101["window_box"][1], t101["vox_nx"])
    bnd = w1h.check_reuse_binding_w1h(wrap(t101, "t16_12c_sealed (binding)"), wrap(recomp, "t16_12c_recompute (binding)"),
                                      arm_name=tw.G1, run_id=tw.TEST_RUN_ID)
    return f"case {label}: {res['mechanical_verdict']} / {res['transport_verdict']} tech={len(res['tech_reasons'])} binding={bnd['status']}"


def _hold(h1) -> None:
    h1["phi_deformed_j_load"] = 0.81


def _nonperc(h1) -> None:
    rows = h1["tau2_geom16"]["offsets"]
    rows[3].update(se_percolating=False, tau2_bulk_fv=None)
    h1["tau2_geom16"].update(w1g.aggregate_tau2_geom16_w1g(rows))


def main() -> int:
    orig = w1h.raw_number_errors_w1h
    with mock.patch.object(w1g, "probe_live_ram_budget", return_value=tw.RAM), \
            mock.patch.object(w1h, "raw_number_errors_w1h", lambda obj, *, kind: orig(plain(obj), kind=kind)):
        print("tool", w1h.WAVE1H_TOOL_VERSION)
        for label, m in (("GO", None), ("HOLD", _hold), ("NONPERC", _nonperc)):
            print(run_case(label, m))
    by_role: dict = collections.defaultdict(dict)
    for (role, path), readers in READS.items():
        by_role[role][path] = sorted(readers)
    for role in sorted(by_role):
        print(f"\n## {role}  ({len(by_role[role])} number paths)")
        for path in sorted(by_role[role]):
            print(f"{path}\t{', '.join(by_role[role][path])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
