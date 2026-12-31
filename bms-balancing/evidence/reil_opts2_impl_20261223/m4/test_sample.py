"""M4 의 개발 실행에서만 쓴다 — 오래 걸리는 시험의 본문을 판정기 v4 로 앞부분만 돌려 본다 (차례를 섞어 고른 것). 판정에 쓰지 않는다.
시험의 함수를 그대로 부르고, 두 확인 함수를 부른 수가 정해 둔 것에 이르면 그친 뒤, 그때까지 모인 어긋난 것 (`wrong`) 이 비었는지 본다."""
import random
import shutil
import sys
import traceback
from pathlib import Path

import pytest

BMS = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(BMS / "tests"))
import test_reil_c4a_opts2 as T  # noqa: E402

fixed = T.fixed
SEED = 20261231


class Enough(BaseException):
    pass


def shuffled(seq):
    seq = list(seq)
    random.Random(SEED).shuffle(seq)
    return seq


def probe(monkeypatch, n, test, *args):
    """시험을 판정 n 번까지 돌린다 → 어긋난 것이 있으면 떨어진다."""
    V, left = T._judge_v4(), [n]

    def counted(real):
        def look(rec):
            if not left[0]:
                raise Enough
            left[0] -= 1
            return real(rec)
        return look
    with pytest.MonkeyPatch.context() as mp:
        for name in ("check_start_match", "check_options_binding"):
            mp.setattr(V, name, counted(getattr(V, name)))
        try:
            test(monkeypatch, *args)
        except Enough as e:
            wrong = next(f.f_locals["wrong"] for f, _ in traceback.walk_tb(e.__traceback__) if f.f_code is test.__code__)
            assert not wrong, wrong[:3]
            return "앞부분"
    return "끝까지"


def test_s_accepts(monkeypatch, fixed):
    J = T._model()
    kept = dict(J.NORMAL)
    J.NORMAL.clear()
    J.NORMAL.update((k, kept[k]) for k in shuffled(kept))
    try:
        probe(monkeypatch, 100, T.test_t05_judge_direct_cases, fixed, "accepts")
        probe(monkeypatch, 40, T.test_t05_judge_on_a_longer_table, fixed, "accepts")
    finally:
        J.NORMAL.clear()
        J.NORMAL.update(kept)


def test_s_refuses(monkeypatch, fixed):
    J = T._model()
    kept = list(J.EVERY)
    J.EVERY[:] = shuffled(kept)
    try:
        probe(monkeypatch, 240, T.test_t05_judge_direct_cases, fixed, "refuses")
        probe(monkeypatch, 80, T.test_t05_judge_on_a_longer_table, fixed, "refuses")
    finally:
        J.EVERY[:] = kept


def test_s_unreadable(monkeypatch, fixed):
    T.test_t05_judge_direct_cases(monkeypatch, fixed, "unreadable")


@pytest.mark.parametrize("name", list(T.RECORDS))
def test_s_fields(monkeypatch, fixed, name):
    by, _ = T._cells()
    if name in by:
        by[name][:] = shuffled(by[name])
    probe(monkeypatch, 70, T.test_t05_judge_one_field_changes, fixed, name)


def test_s_longer_fields(monkeypatch, fixed):
    probe(monkeypatch, 60, T.test_t05_judge_on_a_longer_table, fixed, "fields")


@pytest.mark.parametrize("part", ["diverging", "pinned"])
def test_s_facts(monkeypatch, fixed, part):
    F = T._tool("facts_v6")
    real = F.facts_of
    monkeypatch.setattr(F, "facts_of", lambda kind: shuffled(real(kind)))
    probe(monkeypatch, 200, T.test_t05_judge_partial_changes, fixed, part)


def test_s_copies(monkeypatch, fixed):
    probe(monkeypatch, 200, T.test_t05_judge_copied_values, fixed)


@pytest.mark.parametrize("part, n, held", [("a2", 50, 5), ("later", 50, 8), ("a1", 5, 0)])
def test_s_full_refused(monkeypatch, fixed, part, n, held):
    probe(monkeypatch, 12, T.test_f8_the_judge_refuses_full_size_records, fixed, part, n, held)


@pytest.mark.parametrize("part", range(4))
def test_r_replay(tmp_path, part):
    """`test_t05_synthetic_records_match_the_runner` 의 고리를 넷으로 나눈 것 — 고친 실행기로 정상 기록을 모두 다시 돌린다 (빼는 칸 없음)."""
    J, wrong = T._model(), []
    names = list(J.NORMAL)[part::4]
    for i, name in enumerate(names):
        rec, heard = T._normal(J, name)
        out = tmp_path / str(i) / "run"
        out.mkdir(parents=True)
        res = T._replay(J, rec, heard, out)
        made = {**{n: T._record(out, n) for n in T.WRITTEN}, "RUN_A": T._summary(res)}
        wrong += [(name, n, d) for n in (*T.WRITTEN, "RUN_A") for d in [T._differs(T._comparable(n, rec[n]), T._comparable(n, made[n]))] if d]
        shutil.rmtree(out.parent)
    J.CALM.clear()
    print("이름", len(names), "· 어긋난 것", len(wrong))
    assert wrong == [], "\n".join(map(str, wrong[:12]))
