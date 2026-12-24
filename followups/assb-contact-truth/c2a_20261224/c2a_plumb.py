"""C2a 배관 점검 (적합 · 판정 쪽) — 장난감 마디 파일로 전 단계를 실현 2 개로 한 번 돈다. 결과는 버리고 숫자를 찍지 않는다 (경과 시간만).
사용: python -B c2a_plumb.py <임시 폴더>   ·   진짜 마디 파일은 열지 않는다. 진단 전용."""
import contextlib
import io
import shutil
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import test_c2a as T  # noqa: E402  (장난감 식 하나만 쓴다)

import c2a_crosscheck as X  # noqa: E402

F, J, K, N = T.F, T.J, T.K, T.N


def write_toy(out: Path):
    par = {(sh, wa): (0.03 * (2.0 if sh == "G2" else 1.0), 2e-3 * (1.5 if wa < 1 else 1.0)) for sh, wa in K.GROUPS}

    def V(sh, wa, u, w, tw=1.0):
        t0, kd = par[(sh, wa)]
        a = {r: T.toy(u, w, r, tau0=t0 * tw, kd=kd) for r in (0.2, 5.0)}
        return np.array([4.0 + (1 if p[2] == "+" else -1) * (a[5.0 if p[1] == "taf" else 0.2] - 4.0) * (1.0 + 0.1 * k) for k, p in enumerate(K.PULSES)])
    for d in ("nodes", "check", "fine", "mis"):
        (out / d).mkdir(parents=True)
    sv = lambda p, v: np.savez(p, V=v, li=np.full(12, 1e-9), n_pulse=F.NT_PULSE)                 # noqa: E731
    for sh, wa in K.GROUPS:
        for d, pts in (("nodes", N.node_list("std")), ("check", N.checkpoints("std"))):
            for u, w in pts:
                sv(out / d / f"{N.node_name(sh, wa, u, w)}.npz", V(sh, wa, u, w))
        for k, u, tw in (("M2", -1.0, 1.05), ("M1", -0.5, 1.0)):
            sv(out / "mis" / f"{k}_{sh}_Wa{wa:g}.npz", V(sh, wa, u, -1.0, tw))
    for v, tw in (("a", 1.0001), ("b", 1.0002)):
        for t in N.FINE_TRUTHS:
            sv(out / "fine" / f"{v}_{t}.npz", V(*N.FINE_GROUP, *K.truth_uw(t), tw))


def main() -> int:
    tmp = Path(sys.argv[1])
    shutil.rmtree(tmp, ignore_errors=True)
    K.M = 2
    t0 = time.time()
    write_toy(tmp)
    com = ["--nodes", str(tmp), "--fit", str(tmp / "fit"), "--tables", str(tmp / "tables")]
    fit = ["--nodes", str(tmp), "--out", str(tmp / "fit")]
    steps = [("s10", lambda: J.main(["s10", *com])), ("s11", lambda: J.main(["s11", *com])), ("rule2a", lambda: J.main(["rule2a", *com])),
             ("prof", lambda: F.main(["prof", *fit])), ("ms", lambda: F.main(["ms", *fit])), ("final", lambda: J.main(["final", *com])),
             ("mis", lambda: F.main(["mis", *fit])), ("mis 표", lambda: J.main(["mis", *com])), ("글자대로 대조", lambda: X.main([*com, "--n", "10"]))]
    print(f"장난감 파일 쓰기 {time.time() - t0:.0f} s", flush=True)
    for name, fn in steps:
        t0 = time.time()
        with contextlib.redirect_stdout(io.StringIO()):
            rc = fn()
        assert rc in (0, 3, 10), (name, rc)                  # 중단 규칙이 장난감에서 걸리는 것은 정상 (값은 보지 않는다)
        print(f"{name}: 예외 없음 · {time.time() - t0:.0f} s", flush=True)
    K.M = 20                                                 # S3′: 본 적합의 과제 하나 (truth 4 × σ 2 × 실현 20 × 판 3 = 프로파일 480) 와 다중 시작 (160 × 8)
    g = F.load_group(tmp, "G05", 0.1, "std")
    t0 = time.time()
    r = F.fit_task(g, 0, 1)
    t1 = time.time()
    F.ms_task(g, 0, 1, r, two_way=True)
    t2 = time.time()
    print(f"S3′ (한 프로세스 · 마디 풀이와 코어를 나눠 씀): 프로파일 480 개 {t1 - t0:.1f} s → 115,200 개를 4 병렬로 {(t1 - t0) * 240 / 4 / 60:.1f} 분 · "
          f"다중 시작 160 × 8 {t2 - t1:.1f} s → 38,400 × 8 을 4 병렬로 {(t2 - t1) * 240 / 4 / 60:.1f} 분", flush=True)
    shutil.rmtree(tmp)
    print("배관 점검 (적합 · 판정): 예외 없음 (결과 버림)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
