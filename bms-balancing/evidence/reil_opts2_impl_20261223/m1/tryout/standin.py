"""M1 의 개발 실행에서만 쓰는 대역 — 새 시험의 본문이 뒤쪽까지 도는지를, 구현이 없는 옛 코드에서 미리 본다. 판정에 쓰지 않는다.

새 시험은 거의 모두 빠진 기능을 부르는 첫머리에서 떨어진다 (요청서 §7-3 의 끝). 거기서 멈추면 본문의 잘못은 M4 에서야 드러난다. 그래서 여기서는
- 판정기 v4 의 자리에 **정정 기록의 모형** (`judge_model_v6.py` — 등록한 판정 함수) 과 커밋된 판정기 v3 (옛 항목) 을 세우고,
- 예측 함수의 자리에 **요청서의 계산** (`design_calc.py` 의 `predict_start` · `shift_one`) 을 세우고,
- 옛 실행기가 적지 않는 칸은 모형의 기록에서 옮겨 적는다.
2b 의 구현 (고친 스크립트 · 판정기 v4) 은 부르지 않는다. 부르는 것은 옛 코드 · 시험 · 커밋된 근거 파일뿐이다."""
import copy
import functools
import hashlib
import importlib.util
import json
import shutil
import sys
import traceback
import types
from pathlib import Path

BMS = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(BMS / "tests"))

import test_reil_c4a_opts2 as T  # noqa: E402

base, J = T.base, T._model()
MODEL_JUDGE = J.judge
_spec = importlib.util.spec_from_file_location("opts2_design_calc", T.REGISTERED / "design_calc.py")
DESIGN = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(DESIGN)


class Enough(BaseException):
    """정해 둔 수만큼 판정했다 — 시험의 앞부분만 본다."""


LEFT = [None]


def answer(item, rec) -> dict:
    """모형의 판정을 판정기 v4 의 꼴로."""
    if LEFT[0] is not None:
        if not LEFT[0]:
            raise Enough
        LEFT[0] -= 1
    pin = {"units": V.UNITS_A, "seal": V.SEAL_MANIFEST_SHA256, "options": V.SEAL_OPTIONS_SHA256, "arrays": V.ARRAYS_MANIFEST_SHA256}
    ok, n, name, where, counts, said, held = MODEL_JUDGE(rec, pin, items=(item,))[item]
    return {"ok": ok, "answer": said, "failed_rule": n, "failed_check": name, "failed_where": where, "reason": None if ok else "모형", "counts": counts,
            "held": [{"rule": k, "check": c, "where": w, "reason": J.HOLD.get((c, w), "모형")} for k, c, w in held]}


def _read_folder(ev) -> dict:
    """폴더 하나 → 모형이 읽는 기록 열다섯과 재료 (판정기가 스스로 재는 것)."""
    sha = lambda b: hashlib.sha256(b).hexdigest()

    def raw(p):
        return p.read_bytes() if p.is_file() else None

    def doc(b):
        try:
            return None if b is None else json.loads(b)
        except ValueError:
            return None
    run, name = ev / "run", T.STEP_NAME
    files = {n: raw(run / f"{n}.json") for n in T.RECORDS[:12] if n != "SUPERVISOR_A"}
    rec, book = {n: doc(b) for n, b in files.items()}, raw(run / "SUPERVISOR_A.jsonl")
    lines = [] if book is None else book.splitlines(keepends=True)
    rec["SUPERVISOR_A"] = [doc(x) for x in lines] if book is not None or (rec["END_RECORD"] or {}).get("waves") == 0 else None
    said = raw(ev / f"{name}.stdout.log")
    cut = said.rstrip(b"\n").rfind(b"\n") + 1
    rec.update(RUN_A=doc(said[cut:]), META=doc(raw(ev / f"{name}.meta.json")), PRECHECK=doc(raw(ev / f"{name}.precheck.json")))
    seal, opt, box, arr = raw(V.SEAL / "MANIFEST.json"), raw(V.SEAL / "COBYQA_OPTIONS.json"), raw(V.SEAL / "SOBOL_PHASE_A.json"), raw(V.ARRAYS / "MANIFEST.json")
    npys = {n: raw(V.ARRAYS / n) for n in J.MAT["npy"]}
    err = ev / f"{name}.stderr.log"
    rec["mat"] = {"seal_sha": sha(seal), "seal": doc(seal), "opt_sha": sha(opt), "opt": doc(opt), "box_sha": sha(box), "box": doc(box), "arr_sha": sha(arr), "arr": doc(arr),
                  "npy_sha": {n: sha(b) for n, b in npys.items()}, "npy": {n: _npy(b) for n, b in npys.items()}, "rec_sha": {f"{n}.json": sha(b) for n, b in files.items()},
                  "sizes": {f"{n}.json": len(b) for n, b in files.items()}, "line_bytes": [len(x) for x in lines], "after_bytes": len(said) - cut + len(raw(ev / f"{name}.porcelain_end.txt")),
                  "stderr_bytes": err.stat().st_size if err.is_file() else None, "printed": said[:cut].decode("utf-8")}
    return rec


def _npy(b):
    try:
        return J.npy(b)
    except Exception:  # noqa: BLE001 — 꼴이 다른 npy
        return None


OLD_JUDGE = None


def folder_judge(ev, step, section) -> dict:
    """옛 항목은 커밋된 판정기 v3 이, 새 두 항목은 모형이 본다."""
    out = OLD_JUDGE(ev, step, section)
    rec, answers, held = _read_folder(ev), {}, []
    for item in T.ITEMS:
        a = answer(item, rec)
        answers[f"phase_a.{item}"] = a["answer"]
        held += [dict(x, item=f"phase_a.{item}") for x in a["held"]]
        at = [i for i, x in enumerate(out["items"]) if x["id"].startswith("phase_a.")][-1] + 1
        out["items"].insert(at, {"id": f"phase_a.{item}", "ok": a["ok"], "observed": a})
    valid = out["execution_validity"] and all(a == "받음" for a in answers.values())
    return dict(out, execution_validity=valid, handoff=out["handoff"] if valid else [], answers=answers, held=held)


def verdict_of(failed, answers):
    return "MATCH" if not failed else "HOLD" if all(answers.get(i) == "보류" for i in failed) else "STOP"


def _row_options(need, r):
    need("row_options", "", J.same(r, "options_received", J.OPT))


def build() -> types.ModuleType:
    global OLD_JUDGE
    m = base._draft("judge_v3")
    OLD_JUDGE = m.judge
    m.UNITS_A, m.SEAL_MANIFEST_SHA256, m.SEAL_OPTIONS_SHA256, m.ARRAYS_MANIFEST_SHA256, m.EXTRA = tuple(J.PIN["units"]), J.PIN["seal"], J.PIN["options"], J.PIN["arrays"], J.EXTRA
    m.SEAL, m.ARRAYS, m.HOLD = T.NEW_SEAL, T.ARRAYS, J.HOLD
    m.check_start_match, m.check_options_binding = functools.partial(answer, "start_match"), functools.partial(answer, "options_binding")
    m.judge, m.verdict_of, m.row_options = folder_judge, verdict_of, _row_options
    m.region_boxes = lambda box: {r: box["boxes"][k] for k, rs in T.BOXES.items() for r in rs}
    m.Need, m.Bad = lambda: J.Need("start_match", frozenset(), set()), J.Bad
    m.make_plan, m.npy, m.start_fields, m.line_copies, m.View, m.RELATIONS = J.make_plan, J.npy, J.start_fields, J.line_copies, J.LOOP.View, J.LOOP.RELATIONS
    return m


V = build()


# ---------------------------------------------------------------- 옛 실행기가 적지 않는 칸
def without_the_new_cells(name, doc):
    """견줄 때 새 칸을 뺀다 — 옛 실행기와 모형을 견주려고."""
    for k in {"STORE_A": ("schema", "options"), "END_RECORD": ("schema", "options", "options_error")}.get(name, ()):
        doc.pop(k, None)
    for r in {"STORE_A": lambda: [doc["row_integrity"]], "ROW_INTEGRITY_A": lambda: [doc]}.get(name, list)():
        for u in r["units"].values():
            u.pop("start", None)
    return doc


def filled(docs, want):
    """옛 실행기가 쓴 기록에 새 칸을 모형의 기록에서 옮겨 적는다."""
    docs["STORE_A"].update(schema=want["STORE_A"]["schema"], options=want["STORE_A"]["options"], row_integrity=want["STORE_A"]["row_integrity"])
    docs["END_RECORD"].update({k: want["END_RECORD"][k] for k in ("schema", "options", "options_error")})
    docs["ROW_INTEGRITY_A"] = want["ROW_INTEGRITY_A"]
    return docs


REAL_MAKE = T.Shelf.make


def make(self, name, build, change=None):
    """`Shelf.make` 의 바깥 — 옛 실행기가 쓴 폴더에 새 칸을 채우고 `Shelf.write` 로 해시와 크기를 다시 적는다."""
    kept, box = self.root / "kept" / name, {}
    if kept.exists():
        return

    def built():
        box["rec"], heard = build()
        return box["rec"], heard
    REAL_MAKE(self, name, built, change)
    self.write(filled(self.read(), {k: self._moved(v) for k, v in box["rec"].items() if k != "mat"}))
    shutil.rmtree(kept)
    shutil.copytree(self.repo, kept)


def install(monkeypatch):
    """대역을 세운다."""
    LEFT[0] = None
    monkeypatch.setattr(T, "_judge_v4", lambda: V)
    monkeypatch.setattr(T.Shelf, "make", make)
    monkeypatch.setattr(T.h, "predict_start", _predict, raising=False)
    monkeypatch.setattr(T.h, "shift_one", DESIGN.shift_one, raising=False)


def _predict(x0, lo, hi, *, radius, scale):
    try:
        got = DESIGN.predict_start(x0, lo, hi, radius=radius, scale=scale)
    except DESIGN.Unsupported as e:
        raise ValueError(str(e)) from None
    got.pop("_z")
    return got


def probe(n, test, *args, names=("wrong",)) -> dict:
    """시험의 본문을 판정 n 번까지만 돌리고 그때의 지역 변수를 돌려준다 — 어긋난 것 (`wrong`) 이 없어야 한다."""
    LEFT[0] = n
    try:
        test(*args)
    except Enough as e:
        for frame, _ in traceback.walk_tb(e.__traceback__):
            if frame.f_code is test.__code__:
                got = {k: copy.copy(frame.f_locals.get(k)) for k in names}
                assert not got["wrong"], got["wrong"][:3]
                return got
        raise AssertionError("시험의 프레임을 찾지 못했다") from None
    finally:
        LEFT[0] = None
    return {}


def install_cells(monkeypatch):
    """옛 지역 실행기의 행에 시작점 일곱 칸을 바깥에서 더한다 — 첫 인자는 `minimize` 의 바깥에서 들은 것, 예측은 요청서의 계산. 옵션은 새 세대의 것을 준다."""
    import scipy.optimize as so
    h = T.h
    monkeypatch.setattr(h, "OPTIONS", dict(T.NEW_OPTIONS))
    real = h.run_local

    def run_local(task, ctx, problem, *a, **k):
        heard, inner, opts = [], so.minimize, dict(ctx["options"])

        def outer(fun, x0, **kw):
            def first(x):
                heard.append([float(v) for v in x])
                return fun(x)
            return inner(first, x0, **kw)
        cells = {"x_first": None, "x_first_note": T.NOT_CALLED}
        prob = problem(task, ctx)
        received = {n: repr(v) for n, v in sorted(opts.items())}
        try:
            cells.update(_predict(prob["x0"], prob["lo"], prob["hi"], radius=opts["initial_tr_radius"], scale=opts["scale"]))
        except ValueError as e:
            raise T.mon.Structural({"kind": "structural", "origin": "ours", "stage": "ours", "type": "ValueError", "message": str(e), "traceback": []},
                                   partial={"x0": list(task["x0"]), "options_received": received}) from None

        def add(row):
            row.update(cells)
            if heard:
                row.update(x_first=heard[0], x_first_note=None)
            return row
        so.minimize = outer
        try:
            return add(real(task, ctx, problem, *a, **k))
        except T.mon.Structural as e:
            add(e.partial)
            raise
        finally:
            so.minimize = inner
    monkeypatch.setattr(h, "run_local", run_local)
