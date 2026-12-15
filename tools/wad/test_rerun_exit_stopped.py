#!/usr/bin/env python3
"""EXIT 로 세운 relax 출력을 카드 R1 다시 돌리기 (gb_rigid_separation.prepare_rerun) 의 출력 검사들이 받는지 본다 (12-15 · 402147 대비).

prepare_rerun 이 출력에서 보는 것 = parse_relax_out (상태 · SCF 주기 카운터 · 첫 SCF) · r1_check (못 넘어야 다시 돌린다) ·
_validate_raw_step_io (신원 · 초기 좌표) · verified_carry (마지막 다 쓰인 ATOMIC_POSITIONS). 봉인 · done.txt · STOPPED.txt · 영수증 ·
사후 검사는 멈춘 꼴과 상관없이 실행기가 같은 꼴로 쓴다 (rc > 0 이면 4 든 255 든 _verify_parent_stopped 가 받는다).
가짜 출력 = 실제 봉인 입력 db/inputs/dem_req03_gb_relax_2026_12_08/010_0.25/02_open_relax.in 의 셀 · 원자 + _fake_relax_out
+ QE 7.4.1 원천 꼴의 EXIT 꼬리 (electrons.f90 607: 'Program stopped by user request' 뒤 GO TO 10 → 'convergence NOT achieved' 없음 ·
run_pwscf.f90 197–213: punch('config') · environment_end: JOB DONE).

못 하는 것: 실제 402147 출력을 읽지 않는다 (회수 뒤 prepare --rerun 이 실물로 다시 본다) · 폴더 단위 (봉인 · 영수증 · 장부) 는
gb_rigid_separation.py --selftest 의 몫이다 · QE 를 돌리지 않는다.
"""
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gb_rigid_separation as g  # noqa: E402

IN = os.path.join(HERE, "..", "..", "db", "inputs", "dem_req03_gb_relax_2026_12_08", "010_0.25", "02_open_relax.in")
ok = bad = 0


def chk(name, cond):
    global ok, bad
    if cond:
        ok += 1
    else:
        bad += 1
        print("FAIL", name)


def build(in_txt):
    cell, rows = g._input_cell(in_txt), g._input_rows(in_txt)
    els, p0 = [e for e, _ in rows], [list(p) for _, p in rows]

    def shift(d):
        return [[x + (d if i == 0 and k == 2 else 0.0) for k, x in enumerate(p)] for i, p in enumerate(p0)]

    p1, p2, p3 = shift(0.010), shift(0.020), shift(0.030)
    fmt = lambda ps: "\n".join(f"{e:3s}   {p[0]:20.10f}{p[1]:20.10f}{p[2]:20.10f}" for e, p in zip(els, ps))  # noqa: E731
    t = g._fake_relax_out(els, [(-3068.80, 0.10, 0.0), (-3068.82, 0.08, 0.0), (-3068.84, 0.06, 0.0)], mid_pos=p1, bfgs=False,
                          done=False, stress=False, cell=cell, init_pos=p0, input_name="02_open_relax.in")
    blocks = [m.start() for m in re.finditer(r"^ATOMIC_POSITIONS", t, re.M)]
    assert len(blocks) == 2, blocks
    b1 = "ATOMIC_POSITIONS (angstrom)\n" + fmt(p1)
    i2 = t.index(b1, blocks[1])
    t = t[:i2] + "ATOMIC_POSITIONS (angstrom)\n" + fmt(p2) + t[i2 + len(b1):]
    t = t.replace("     Writing all to output data dir ./tmp/\n", "")
    t += ("\n     BFGS Geometry Optimization\n\n     number of scf cycles    =   3\n     number of bfgs steps    =   2\n\n"
          "ATOMIC_POSITIONS (angstrom)\n" + fmt(p3) + "\n\n"
          "     Writing config-only to output data dir ./tmp_02_open_relax/02_open_relax.save/\n\n"
          "     NEW-OLD atomic charge density approx. for the potential\n\n     total cpu time spent up to now is     1000.0 secs\n\n"
          "     Self-consistent Calculation\n\n     iteration #  1     ecut=    70.00 Ry     beta= 0.20\n"
          "     Davidson diagonalization with overlap\n\n     total cpu time spent up to now is     1050.0 secs\n\n"
          "     total energy              =   -3068.85000000 Ry\n     estimated scf accuracy    <       0.00100000 Ry\n\n"
          "     iteration #  2     ecut=    70.00 Ry     beta= 0.20\n     Davidson diagonalization with overlap\n\n"
          "     total cpu time spent up to now is     1100.0 secs\n\n     total energy              =   -3068.85100000 Ry\n"
          "     estimated scf accuracy    <       0.00010000 Ry\n")
    tail = ("\n     Program stopped by user request\n\n     Writing config to output data dir ./tmp_02_open_relax/02_open_relax.save/\n\n"
            "     init_run     :     10.00s CPU     12.00s WALL (       1 calls)\n     PWSCF        :   1100.00s CPU   1200.00s WALL\n\n"
            "   This run was terminated on:  19:16: 0  15Dec2026            \n\n"
            "=------------------------------------------------------------------------------=\n   JOB DONE.\n"
            "=------------------------------------------------------------------------------=\n")
    return rows, (p2, p3), t, t + tail


def look(d, nm, txt, in_txt, nat):
    po = os.path.join(d, nm + ".out")
    open(po, "w").write(txt)
    r = g.parse_relax_out(po, nat, in_path=IN)
    ok1, why1 = g.r1_check(r, "relax")
    okio, whyio = g._validate_raw_step_io(in_txt, txt, "02_open_relax")
    try:
        rr, info = g.verified_carry(txt, in_txt)
    except ValueError as e:
        rr, info = None, {"err": str(e)}
    return r, (ok1, why1), (okio, whyio), rr, info


def dmax(rr, ps):   # 출력 좌표는 소수 10 자리로 쓰인다 → 1e-9 Å 안이면 같은 좌표
    return None if rr is None else max(abs(a - b) for (_, pa), pb in zip(rr, ps) for a, b in zip(pa, pb))


def main():
    in_txt = open(IN).read()
    rows, (p2, p3), cut, ex = build(in_txt)
    nat = len(rows)
    d = tempfile.mkdtemp()
    r, (r1, why), (io, _), rr, info = look(d, "exit_stop", ex, in_txt, nat)
    chk("EXIT 출력 — JOB DONE 있음 · R1 못 넘음 (까닭 = bfgs converged 없음 · 마지막 SCF 미수렴 · 'JOB DONE 없음' 아님)",
        r["status"] == "있음" and r["job_done"] is True and r1 is False and why == ["bfgs converged 없음", "마지막 SCF 미수렴"])
    chk("EXIT 출력 — 신원 · 초기 좌표 (단일 실행 · 원자 수 · 셀 · 입력명) 통과", io is True)
    chk("EXIT 출력 — SCF 주기 카운터 연속 · 첫 SCF 수렴 · 첫 에너지 · 첫 힘 블록 (승계 검사)",
        r["scf_counter_seq_ok"] and r["first_scf_converged"] and "E_first_Ry" in r and r["first_scf_force_ok"])
    chk("EXIT 출력 — verified-carry = 마지막 다 쓰인 좌표 블록 (3 번째 · 건너뜀 0 · 좌표 그대로)",
        info.get("carried_block") == 3 and info.get("skipped_incomplete_after") == 0 and dmax(rr, p3) < 1e-9)
    rc_, (r1c, whyc), (ioc, _), rrc, infoc = look(d, "slurm_cut", cut, in_txt, nat)
    chk("대조 — 한도에 잘린 출력과 같은 판정 (다른 것은 JOB DONE 하나) · 같은 블록을 이어 붙임",
        rc_["job_done"] is False and r1c is False and whyc == why + ["JOB DONE 없음"] and ioc is True
        and rc_["cyc_nums"] == r["cyc_nums"] and infoc.get("carried_block") == 3 and dmax(rrc, p3) < 1e-9)
    # 음성 — 이 시험이 빨개질 수 있는지
    two = ex.replace("     Program PWSCF v.7.4.1 starts", "     Program PWSCF v.7.4.1 starts", 1) + "\n     Program PWSCF v.7.4.1 starts on 15Dec2026\n"
    _, _, (io2, why2), _, _ = look(d, "two_runs", two, in_txt, nat)
    chk("음성 — 한 파일에 실행 둘 (Program PWSCF 두 번) → 신원 검사 거부", io2 is False and "2 번" in (why2 or ""))
    last_line = ex.rstrip("\n").split("ATOMIC_POSITIONS (angstrom)\n")[-1].split("\n\n")[0].split("\n")[-1]
    broken = ex.replace(last_line + "\n\n     Writing config-only", last_line.rsplit(" ", 1)[0] + "\n\n     Writing config-only", 1)
    _, _, _, rrb, infob = look(d, "broken_last_block", broken, in_txt, nat)
    chk("음성 — 마지막 좌표 블록 끝 줄이 잘림 → 그 블록을 건너뛰고 앞 블록 (2 번째 · 건너뜀 1) 을 이어 붙임 (개정 6 ② 규칙)",
        broken != ex and infob.get("carried_block") == 2 and infob.get("skipped_incomplete_after") == 1 and dmax(rrb, p2) < 1e-9)
    print(f"test_rerun_exit_stopped: {ok}/{ok + bad} 통과")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
