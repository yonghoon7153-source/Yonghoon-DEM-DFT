#!/usr/bin/env python3
"""k1_vram_dryrun.py — K1 (D-2026-12-01 · 개정 5 'VRAM_드라이런') : comp1 V0 n×n×n (n 2 → 416 원자 · n 3 → 1,404 원자) 를
K1 동역학 그대로 (등방 MTK NPT · dt 2 fs · tdamp 100 · pdamp 1,000 스텝 · 사슬 3 · 0 GPa · 333.15 K) 10 스텝 돌리고 GPU 메모리 최대를 적는다.

  python3 k1_vram_dryrun.py run --n 2 --mode default --steps 10 --out <폴더>    # → <폴더>/vram_416_default.json · rc 0 끝 · 3 OOM · 1 오류
  python3 k1_vram_dryrun.py judge --dir <폴더> [--gpumem gpumem.csv] [--machine kgy]   # 판정 줄 (결과 전에 정한 규칙 · 기계 이름 기본 ibb)
  python3 k1_vram_dryrun.py --selftest                                         # CPU 조화 계산기 · 음성 (OOM · 오류 · 원자 수 · 판정)

판정 (결과 전 · 2026-12-06 · 개정 5 의 문장 그대로 + 여유 표지):
  416 이 OOM 이면 ⛔ K1 을 그 기계 (--machine · 개정 5 ibb · 개정 6 kgy) 에서 못 돌린다 (주 창이 416 이다) — 멈추고 사용자에게.
  1,404 가 OOM 이면 G7 (3×3×3 크기 검사) 은 gabia (A6000 48 GB) — 개정 5 가 미리 선언했다 (드라이런 전 사용자가 바꿀 수 있다).
  끝까지 돈 크기는 'fits'. 카드 메모리 최대 (nvidia-smi 표본 · 없으면 torch 예약) 가 24,576 MiB 의 90 % (22,118 MiB) 를
  넘으면 ⚠ 여유 10 % 미만 (기준 넘음 ≠ 실패 · 긴 런의 조각화 · 셀 변화가 더 먹을 수 있다).
  공유 GPU (kgy) 의 nvidia-smi 표본은 다른 사람 몫 (화면 앱) 을 포함한다 — 개정 6: 그대로 판정 (돌릴 때의 실제 여유) · 잡이 시작 때 표를 남긴다.
  모드는 default · turbo 둘 다 잰다 — K1 의 추론 모드는 G-mode 판독이 정한다 (아직 안 정했다).

왜 새 파일인가: 드라이버 (tools/modelc_v3/disorder_ensemble_diffusion.py) 와 tools/space/k1_alpha.py 는 지문이 봉인돼 있다
  (③ 사면체 자리 개정 3 의 드라이버 지문 · K1 봉인 계획). 여기서는 그 함수 (k1_make_calc · k1_dynamics · K1_V0_XYZ) 와
  상수 (DT_FS · TDAMP_STEPS · PDAMP_STEPS · TCHAIN · PCHAIN) 를 그대로 불러 쓴다 — 복사하지 않는다.
못 하는 것: 긴 런의 메모리 (조각화 · 부피가 줄어 이웃 수가 느는 것) 는 10 스텝으로 못 본다. K1 결과 (α) 가 아니다 — 기계 크기 검사다.
  turbo 의 첫 호출 컴파일이 걸음 시간에 섞인다 (걸음 시간은 참고만). torch 숫자는 할당기 값이라 CUDA 문맥 (수백 MiB) 이 빠진다 —
  카드 값은 잡의 nvidia-smi 표본 (gpumem.csv) 으로 본다. 그게 비면 (2026-12-07 kgy: `nvidia-smi -l` 출력이 버퍼에 남은 채 잡 끝에 끊겨
  0 바이트 — 잡 파일은 그 뒤 한 번씩 부르는 고리로 고침) 런마다 끝에 찍은 nvidia-smi 값 (smi_used_total_MiB_end) → 그것도 없으면
  torch 예약 (CUDA 문맥 · 다른 사람 몫이 빠져 과소) 순서로 보고 어느 것을 썼는지 줄에 적는다. 셋 다 없어도 '표본 없음' 줄을 낸다 —
  예전 판은 gpumem.csv 가 없으면 이 검사를 조용히 건너뛰었다 (규칙의 '없으면 torch 예약' 을 안 했다).
"""
import argparse
import csv
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(REPO / "tools/modelc_v3"))
sys.path.insert(0, str(HERE))
import disorder_ensemble_diffusion as drv  # noqa: E402  봉인 드라이버 — 함수만 부른다
import k1_alpha as k1  # noqa: E402

SCHEMA = "k1_vram_dryrun/v1"
CARD_MIB = 24576
WARN_FRAC = 0.90
T_DRY = 333.15


def dry_spec():
    """주 창 MD 와 같은 동역학 설정 (k1_alpha._md · run_spec 의 tdamp · pdamp 규칙 그대로)."""
    return {"ensemble": "npt_mtk_iso", "T_K": T_DRY, "P_ext_GPa": 0.0, "dt_fs": k1.DT_FS,
            "tdamp_fs": k1.TDAMP_STEPS * k1.DT_FS, "pdamp_fs": k1.PDAMP_STEPS * k1.DT_FS,
            "tchain": k1.TCHAIN, "pchain": k1.PCHAIN}


def build_atoms(n, v0=None):
    from ase.io import read
    p = Path(v0) if v0 else drv.K1_V0_XYZ
    a = read(str(p)).repeat((n, n, n))
    want = 52 * n ** 3
    if len(a) != want:
        raise ValueError(f"원자 {len(a)} ≠ comp1 52 × {n}³ = {want} — V0 가 다르다")
    return a, p


def is_oom(e):
    return type(e).__name__ == "OutOfMemoryError" or "out of memory" in str(e).lower()


def smi_used():
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True, timeout=20)
        if r.returncode:
            return None
        return [[int(x) for x in ln.split(",")] for ln in r.stdout.strip().splitlines() if ln.strip()]
    except Exception:                                                     # noqa: BLE001
        return None


def run(n, mode, steps, out, kind="uma", device="cuda", seed=1, calc=None, v0=None):
    atoms, p = build_atoms(n, v0)
    rec = {"schema": SCHEMA, "natoms": len(atoms), "supercell": [n] * 3, "mode": mode, "steps": steps, "calc": kind,
           "device": device, "spec": dry_spec(), "v0": str(p), "v0_sha256": k1._sha256_file(p),
           "tool_sha256": k1._sha256_file(Path(__file__)), "driver_sha256": k1._sha256_file(Path(drv.__file__)),
           "host": os.uname().nodename, "slurm_job": os.environ.get("SLURM_JOB_ID")}
    torch = None
    try:
        import torch as _t
        torch = _t if (_t.cuda.is_available() and device.startswith("cuda")) else None
    except Exception:                                                     # noqa: BLE001
        torch = None
    t0 = time.time()
    try:
        from ase.md.velocitydistribution import MaxwellBoltzmannDistribution
        atoms.calc = calc if calc is not None else drv.k1_make_calc(kind, atoms, device=device, mode=mode)
        MaxwellBoltzmannDistribution(atoms, temperature_K=T_DRY, rng=np.random.default_rng(seed))
        dyn, info = drv.k1_dynamics(atoms, dry_spec(), seed)
        t1 = time.time()
        dyn.run(int(steps))
        t2 = time.time()
        rec.update(status="ok", load_s=round(t1 - t0, 1), steps_s=round(t2 - t1, 2),
                   s_per_step=round((t2 - t1) / max(1, int(steps)), 3), dyn=info.get("class"))
    except Exception as e:                                                # noqa: BLE001
        rec.update(status="oom" if is_oom(e) else "error", error=f"{type(e).__name__}: {str(e)[:300]}")
    if torch is not None:
        rec["torch_max_allocated_MiB"] = int(round(torch.cuda.max_memory_allocated() / 2 ** 20))
        rec["torch_max_reserved_MiB"] = int(round(torch.cuda.max_memory_reserved() / 2 ** 20))
    rec["smi_used_total_MiB_end"] = smi_used()
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    f = out / f"vram_{len(atoms)}_{mode}.json"
    f.write_text(json.dumps(rec, ensure_ascii=False, indent=1, allow_nan=False))
    mem = rec.get("torch_max_reserved_MiB")
    print(f"VRAM {len(atoms)} {mode}: {rec['status']}"
          + (f" · torch 예약 최대 {mem} MiB · 할당 최대 {rec.get('torch_max_allocated_MiB')} MiB" if mem is not None else "")
          + (f" · {rec['steps']} 스텝 {rec['steps_s']} s (올리기 {rec['load_s']} s)" if rec["status"] == "ok" else f" · {rec.get('error', '')[:160]}")
          + f" → {f.name}", flush=True)
    return {"ok": 0, "oom": 3}.get(rec["status"], 1), rec


def gpumem_max(path):
    """잡의 nvidia-smi 표본 (index, MiB) 에서 장마다 최대 — 없거나 못 읽으면 None."""
    try:
        best = {}
        with open(path) as fh:
            for row in csv.reader(fh):
                if len(row) >= 2 and row[0].strip().isdigit() and row[1].strip().isdigit():
                    i, m = int(row[0]), int(row[1])
                    best[i] = max(best.get(i, 0), m)
        return max(best.values()) if best else None
    except OSError:
        return None


def judge(recs, card_max=None, machine="ibb"):
    """판정 줄 (결과 전 규칙). recs = vram_*.json 기록들. card_max = 잡 전체의 카드 메모리 최대 (MiB · 없으면 None).
    machine = 판정 줄에 적는 기계 이름 (개정 5 ibb · 개정 6 kgy) — 규칙은 같다."""
    lines, by = [], {}
    for r in recs:
        by.setdefault(r["natoms"], []).append(r)
    for nat in (416, 1404):
        rs = by.get(nat, [])
        if not rs:
            lines.append(f"판정   {nat} 원자 — 기록 없음 (돌지 않았다)")
            continue
        parts = []
        for r in sorted(rs, key=lambda x: x["mode"]):
            m = r.get("torch_max_reserved_MiB")
            parts.append(f"{r['mode']} {r['status']}" + (f" (torch 예약 {m} MiB)" if m is not None else ""))
        st = {r["status"] for r in rs}
        if "oom" in st and nat == 416:
            verdict = f"⛔ 416 에서 OOM — K1 주 창을 {machine} 에서 못 돌린다 · 멈추고 사용자에게"
        elif "oom" in st and nat == 1404:
            verdict = "1,404 OOM → G7 (3×3×3 크기 검사) 은 gabia (개정 5 미리 선언 · 판정문에 기계 · 판을 적는다)"
        elif st == {"ok"}:
            verdict = "fits (10 스텝 OOM 없음)"
        else:
            verdict = "⚠ 오류 (OOM 아님) — 로그를 본다 · 판정 안 함"
        lines.append(f"판정   {nat} 원자 · {' · '.join(parts)} → {verdict}")
    src = "잡의 nvidia-smi 표본 (gpumem.csv)"
    if card_max is None:                                                   # 표본이 비면 조용히 건너뛰지 않는다 (12-07)
        ends = [m[0] for r in recs for m in (r.get("smi_used_total_MiB_end") or []) if isinstance(m, (list, tuple)) and m]
        tor = [r["torch_max_reserved_MiB"] for r in recs if r.get("torch_max_reserved_MiB") is not None]
        if ends:
            card_max, src = max(ends), "gpumem.csv 없음 → 런마다 끝에 찍은 nvidia-smi 값"
        elif tor:
            card_max, src = max(tor), "카드 표본 없음 → torch 예약 (CUDA 문맥 · 다른 사람 몫 빠짐 — 과소)"
    if card_max is None:
        lines.append("판정   카드 메모리 — 표본 없음 (nvidia-smi · torch 둘 다) · 여유 판정 못 함")
        return lines
    frac = card_max / CARD_MIB
    tail = " · ⚠ 여유 10 % 미만 (기준 넘음 ≠ 실패)" if frac > WARN_FRAC else ""
    lines.append(f"판정   잡 전체 카드 메모리 최대 {card_max} MiB / {CARD_MIB} ({100 * frac:.0f} %) · {src}{tail}")
    return lines


def load_recs(d):
    return [json.loads(p.read_text()) for p in sorted(Path(d).glob("vram_*.json"))]


def selftest():
    ok = bad = 0

    def chk(c, what):
        nonlocal ok, bad
        if c:
            ok += 1
        else:
            bad += 1
            print(f"  ✗ {what}")

    s = dry_spec()
    chk(s["tdamp_fs"] == 200.0 and s["pdamp_fs"] == 2000.0 and s["tchain"] == 3 and s["pchain"] == 3 and s["dt_fs"] == 2.0
        and s["ensemble"] == "npt_mtk_iso" and s["P_ext_GPa"] == 0.0, "설정 = K1 주 창 (dt 2 · tdamp 100 · pdamp 1,000 스텝 · 사슬 3 · 0 GPa)")
    a, _ = build_atoms(1)
    chk(len(a) == 52, "n 1 → 52 원자")
    chk(len(build_atoms(2)[0]) == 416 and len(build_atoms(3)[0]) == 1404, "n 2 → 416 · n 3 → 1,404")
    with tempfile.TemporaryDirectory() as td:
        bad_v0 = Path(td) / "v0.xyz"
        from ase import Atoms
        from ase.io import write
        write(str(bad_v0), Atoms("Li2", positions=[[0, 0, 0], [1, 1, 1]], cell=[5, 5, 5], pbc=True))
        try:
            build_atoms(2, v0=bad_v0)
            chk(False, "[음성] 원자 수가 다른 V0 를 거부")
        except ValueError:
            chk(True, "")
        # 양성: 조화 계산기 (CPU) 로 3 스텝
        a1, _ = build_atoms(1)
        rc, r = run(1, "default", 3, td, kind="harmonic", device="cpu", calc=drv.k1_make_calc("harmonic", a1))
        chk(rc == 0 and r["status"] == "ok" and r["natoms"] == 52 and r["dyn"] == "IsotropicMTKNPT", f"양성: 조화 3 스텝 끝 ({r})")
        chk((Path(td) / "vram_52_default.json").is_file(), "기록 파일 vram_52_default.json")

        class Boom:  # 계산기를 부르면 터지는 가짜 — OOM · 일반 오류
            def __init__(self, msg):
                self.msg = msg

            def get_potential_energy(self, *a, **k):
                raise RuntimeError(self.msg)

            def get_forces(self, *a, **k):
                raise RuntimeError(self.msg)

            def get_stress(self, *a, **k):
                raise RuntimeError(self.msg)

            def get_property(self, *a, **k):
                raise RuntimeError(self.msg)

            def calculation_required(self, *a, **k):
                return True

        rc, r = run(1, "turbo", 2, td, kind="harmonic", device="cpu", calc=Boom("CUDA out of memory. Tried to allocate 2.00 GiB"))
        chk(rc == 3 and r["status"] == "oom", f"[음성] OOM → rc 3 · status oom ({r.get('status')} · {r.get('error', '')[:60]})")
        rc, r = run(1, "turbo", 2, td, kind="harmonic", device="cpu", calc=Boom("some other failure"))
        chk(rc == 1 and r["status"] == "error", "[음성] 다른 오류 → rc 1 · status error (OOM 으로 읽지 않는다)")
        g = Path(td) / "gpumem.csv"
        g.write_text("0, 1200\n0, 21000\n0, 23000\n0, 900\nx, y\n")
        chk(gpumem_max(g) == 23000 and gpumem_max(Path(td) / "없음.csv") is None, "gpumem.csv 최대 · 없는 파일은 None")
    R = lambda nat, mode, st, m=None: {"natoms": nat, "mode": mode, "status": st, "torch_max_reserved_MiB": m}  # noqa: E731
    j = judge([R(416, "default", "ok", 3000), R(416, "turbo", "ok", 2800), R(1404, "default", "ok", 9000), R(1404, "turbo", "ok", 8500)], 9600)
    chk(any("416 원자" in x and "fits" in x for x in j) and any("1404 원자" in x and "fits" in x for x in j)
        and not any("⚠ 여유" in x for x in j), "양성: 둘 다 fits · 여유 경고 없음")
    j = judge([R(416, "default", "ok", 3000), R(1404, "default", "oom"), R(1404, "turbo", "oom")], 24000)
    chk(any("G7 (3×3×3 크기 검사) 은 gabia" in x for x in j), "[음성] 1,404 OOM → G7 은 gabia (미리 선언)")
    chk(any("⚠ 여유 10 % 미만" in x for x in j), "[음성] 카드 최대 24,000 MiB → 여유 경고")
    j = judge([R(416, "default", "oom"), R(1404, "default", "oom")])
    chk(any("⛔ 416 에서 OOM" in x and "ibb 에서" in x for x in j), "[음성] 416 OOM → 멈춤 (기계 이름 기본 ibb)")
    j = judge([R(416, "default", "oom"), R(1404, "default", "ok", 9000)], machine="kgy")
    chk(any("⛔ 416 에서 OOM" in x and "kgy 에서 못 돌린다" in x for x in j) and not any("ibb" in x for x in j),
        "[음성] 개정 6: --machine kgy 면 416 OOM 줄이 kgy 를 말한다 (ibb 가 안 남는다)")
    j = judge([R(416, "default", "error"), R(1404, "default", "ok", 9000)])
    chk(any("416 원자" in x and "오류 (OOM 아님)" in x for x in j), "[음성] 오류는 fits 로 읽지 않는다")
    j = judge([R(416, "default", "ok", 3000)])
    chk(any("1404 원자 — 기록 없음" in x for x in j), "[음성] 1,404 기록이 없으면 '기록 없음'")
    # 12-07 kgy 실측 꼴: gpumem.csv 0 바이트 · 런마다 끝 nvidia-smi 값만 — 조용히 건너뛰면 안 된다
    RS = lambda nat, mode, m, e: {**R(nat, mode, "ok", m), "smi_used_total_MiB_end": [[e, 24576]]}  # noqa: E731
    kg = [RS(416, "default", 2864, 7066), RS(416, "turbo", 5758, 9958), RS(1404, "default", 10640, 14836), RS(1404, "turbo", 19826, 23984)]
    j = judge(kg, None, machine="kgy")
    chk(any("23984 MiB" in x and "끝에 찍은 nvidia-smi" in x and "⚠ 여유 10 % 미만" in x for x in j),
        "[음성] gpumem.csv 가 없으면 런마다 끝 nvidia-smi 값으로 (kgy 12-07 꼴 → 23,984 MiB · ⚠)")
    chk(sum("fits" in x for x in j) == 2, "같은 기록의 OOM 판정 줄 (416 · 1,404 fits) 은 그대로")
    j = judge([R(416, "default", "ok", 23000)], None)
    chk(any("torch 예약" in x and "과소" in x and "⚠ 여유" in x for x in j), "[음성] 끝 값도 없으면 torch 예약 (과소 표지) 으로")
    j = judge([R(416, "default", "error")], None)
    chk(any("표본 없음" in x for x in j), "[음성] 아무 값도 없으면 '표본 없음' 줄 (건너뛰지 않는다)")
    j = judge(kg, 9000)
    chk(any("9000 MiB" in x and "gpumem.csv)" in x for x in j) and not any("⚠ 여유" in x for x in j),
        "gpumem.csv 표본이 있으면 그것이 먼저 (끝 값으로 덮지 않는다)")
    print(f"selftest {ok}/{ok + bad}")
    return 0 if bad == 0 else 1


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if "--selftest" in argv:
        return selftest()
    ap = argparse.ArgumentParser(prog="k1_vram_dryrun.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--n", type=int, required=True, choices=(2, 3))
    r.add_argument("--mode", required=True, choices=("default", "turbo"))
    r.add_argument("--steps", type=int, default=10)
    r.add_argument("--out", required=True)
    r.add_argument("--device", default="cuda")
    j = sub.add_parser("judge")
    j.add_argument("--dir", required=True)
    j.add_argument("--gpumem", default=None)
    j.add_argument("--machine", default="ibb")
    a = ap.parse_args(argv)
    if a.cmd == "run":
        rc, _ = run(a.n, a.mode, a.steps, a.out, device=a.device)
        return rc
    gm = gpumem_max(Path(a.dir) / a.gpumem) if a.gpumem else None
    for ln in judge(load_recs(a.dir), gm, a.machine):
        print(ln)
    return 0


if __name__ == "__main__":
    sys.exit(main())
