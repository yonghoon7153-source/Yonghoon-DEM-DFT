#!/usr/bin/env python3
"""test_gb_second_rerun_read.py — 판독기 (gb_rigid_separation.read_relax) 의 '두 번째 다시 돌리기' 길 (010r2 · 카드 개정 7) 시험

  python3 tools/wad/test_gb_second_rerun_read.py          # 끝줄 '두 번째 N/N'
  python3 tools/wad/test_gb_second_rerun_read.py -x       # 첫 실패에서 멈춤 (변이 시험용)

진짜: 저장소의 r1 · 402147 회수본 · 결정 원장 · 입력과 이어받기 자리를 만드는 함수 (gb_relax_rerun2.prepare — ibb 에서 쓴 그 함수) · 판독기
가짜: r1 의 임시 폴더 (구조 XML · BFGS 이력 · 전하밀도 — r1 출력의 구조로 만든다) · r2 의 출력 (QE 7.4 가 이어받을 때 찍는 꼴 — 2026-12-23 에 작은 모형을
      실제로 돌려 본 줄) · 영수증 · r1 출력의 원본 지문 (저장소 것은 가린 회수본이라 사후 검사 기록의 값을 준다)
못 하는 것: 진짜 r2 출력 · 실행기가 만든 폴더 (test_submit_gbrlx010r2.sh c21) · 회수 블록 (test_stage2_fetch_block_v2.sh)
에너지 · W 는 찍지 않는다 — 통과 · 실패만."""
import copy
import json
import math
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gb_relax_rerun2 as r2                  # noqa: E402
import gb_rigid_separation as g               # noqa: E402

NEW, OLD = r2.TAG_NEW, r2.TAG_OLD
FS, PROV = f"first_scf_from_{NEW}", "rerun_provenance"
ok, bad = 0, []


class First(Exception):
    """-x — 첫 실패에서 멈춘다."""


def chk(name, cond):
    global ok
    if cond:
        ok += 1
    else:
        bad.append(name)
        print("  ✗ " + name)
        if "-x" in sys.argv[1:]:
            raise First


def rd(*a):
    with open(os.path.join(*a), encoding="utf-8", newline="") as fh:
        return fh.read()


def wr(path, txt):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(txt)


def scratch(d, src):
    """r1 출력에서 읽은 구조로 r1 의 임시 폴더를 만든다 (이력 11 기록 · XML · 전하밀도 크기 — gb_relax_rerun2._fake_r1 과 같은 꼴)."""
    nat, inv, N = src["nat"], r2._inv3(src["cell"]), 3 * src["nat"] + r2.NADD
    prev = ([src["start_rows"]] + src["blocks"])[src["n_scf"] - 1]
    pos = [sum(p[k] * inv[k][j] for k in range(3)) for _, p in prev for j in range(3)] + [0.0] * r2.NADD

    def rec(v):
        return " " + " ".join(f"{x:.17E}" for x in v)
    sv = os.path.join(d, f"tmp_{OLD}", f"{OLD}.save")
    os.makedirs(sv)
    hess = [1.0 if i % (N + 1) == 0 else 0.0 for i in range(N * N)]
    wr(os.path.join(d, f"tmp_{OLD}", f"{OLD}.bfgs"), "\n".join(
        [rec(pos), rec([0.0] * N), f"{src['file_scf_iter']:12d}", f"{src['file_bfgs_iter']:12d}", f"{0:12d}", f"  {src['last_energy']:.17E}",
         rec(pos), rec([0.0] * N), rec(hess), f"{0:12d}", "  0.31"]) + "\n")
    wr(os.path.join(sv, "data-file-schema.xml"),
       '<?xml version="1.0"?>\n<q:espresso xmlns:q="u"><output><convergence_info><scf_conv><convergence_achieved>false</convergence_achieved></scf_conv></convergence_info>'
       f'<atomic_structure nat="{nat}"><atomic_positions>'
       + "".join(f'<atom name="{e}" index="{i}">{" ".join(f"{x / r2.BOHR_A:.15E}" for x in p)}</atom>' for i, (e, p) in enumerate(src["rows"], 1))
       + "</atomic_positions></atomic_structure></output></q:espresso>\n")
    with open(os.path.join(sv, "charge-density.dat"), "wb") as fh:
        fh.truncate(28 * src["ngm"] + 116)


def fake_out(src, n=3, conv=True, scf_ok=True):
    """이어받은 이완의 출력 — BFGS 머리 없음 · 스텝 번호 1 부터 · '구조 · 전하밀도를 읽었다' 두 줄 (경로는 다음 줄)."""
    els, p0 = src["elements"], [list(p) for _, p in src["rows"]]
    p1 = [[x + (0.003 if i == 0 and k == 2 else 0.0) for k, x in enumerate(p)] for i, p in enumerate(p0)]
    e = src["last_energy"]
    o = g._fake_relax_out(els, [(e, 0.12, 0.0), (e - 0.0002, 0.03, 0.0), (e - 0.0003, 0.008, 0.0)][3 - n:], final_pos=p1, mid_pos=p1, stress=False, cell=src["cell"],
                          init_pos=p0, input_name=f"{NEW}.in", efield=[-0.0011, -0.0012, -0.0012][3 - n:], dipole=[0.0421, 0.0425, 0.0426][3 - n:], bfgs=conv, last_conv=scf_ok)
    o = o.replace("     BFGS Geometry Optimization\n", "")
    o = re.sub(r"(number of bfgs steps +=\s*)(\d+)", lambda m: m.group(1) + f"{int(m.group(2)) + 1:3d}", o)
    o = re.sub(r"(bfgs converged in +\d+ scf cycles and +)(\d+)", lambda m: m.group(1) + str(int(m.group(2)) + 1), o)
    sv = f"../{r2.STATE_NAME}/{NEW}.save/"
    i = o.index("     Estimated max dynamical RAM")
    i = o.index("\n", i) + 1
    return (o[:i] + f"\n     Atomic positions and unit cell read from directory:\n     {sv}\n\n\n     The initial density is read from file :\n     {sv}charge-density\n\n" + o[i:])


def main():
    T = tempfile.mkdtemp(prefix="gb_second_")
    real, read_r1 = {k: getattr(g, k) for k in ("_repo_root", "read_relax", "parse_relax_out")}, r2.read_r1
    root = real["_repo_root"]()
    memo = {}

    def parse(path, *a, **k):          # 저장소의 큰 출력 (402147 · r1) 은 한 번만 읽는다
        key = (os.path.realpath(path), a, tuple(sorted(k.items())))
        if "/db/raw/" not in key[0]:
            return real["parse_relax_out"](path, *a, **k)
        if key not in memo:
            memo[key] = real["parse_relax_out"](path, *a, **k)
        return copy.deepcopy(memo[key])

    def read(d, **k):                  # r1 회수본의 판독도 한 번만 (경우마다 바꿔 끼울 수 있게 memo 에 둔다)
        if not d.endswith(r2.R1_REPO_DIR):
            return real["read_relax"](d, **k)
        if "r1" not in memo:
            memo["r1"] = real["read_relax"](d, **k)
        return copy.deepcopy(memo["r1"])

    def r1_src(d, *a, **k):            # r1 출력에서 구조를 읽는 것도 저장소 것은 한 번만
        if os.path.realpath(d) != os.path.realpath(os.path.join(root, r2.R1_REPO_DIR)):
            return read_r1(d, *a, **k)
        if "src" not in memo:
            memo["src"] = read_r1(d, *a, **k)
        return dict(memo["src"])
    g.parse_relax_out, g.read_relax, r2.read_r1 = parse, read, r1_src
    r2.MIN_FREE_GB = 0.0
    try:
        R1 = os.path.join(root, r2.R1_REPO_DIR)
        # ── ibb 에서 만든 것과 같은 길: r1 + 임시 폴더 → prepare → 입력 다섯 · STATE.txt ──
        j1 = os.path.join(T, "jobs", os.path.basename(R1))
        shutil.copytree(R1, j1)
        src = r2.read_r1(j1)
        scratch(j1, src)
        raw = re.search(r"(?m)^OUT_SHA256=([0-9a-f]{64})$", rd(R1, OLD + ".postcheck")).group(1)
        sha = r2.sha_file
        r2.sha_file = lambda p: raw if p.endswith(f"{OLD}.out") else sha(p)
        inp, state = os.path.join(T, "jobs", "input_gbrlx010r2"), os.path.join(T, "jobs", r2.STATE_NAME)
        try:
            r2.prepare(j1, inp, state, say=lambda *_: None)
        finally:
            r2.sha_file = sha
        L = os.path.join(T, "gbrlx010r2_1")
        shutil.copytree(inp, L)
        shutil.copy(os.path.join(state, "STATE.txt"), L)
        shutil.rmtree(os.path.join(T, "jobs"))
        for fn in ("r0_gate.txt",):
            shutil.copy(os.path.join(R1, fn), L)
        wr(os.path.join(L, NEW + ".out"), fake_out(src))
        g._stamp_test_receipt(L, NEW)
        wr(os.path.join(L, "done.txt"), "RC=0 WALL_S=100\n")
        wr(os.path.join(L, "gpumem.csv"), "0, 20100\n1, 19900\n2, 20000\n")
        wr(os.path.join(L, "chain.log"), f"[t] 시작 {NEW} (gpumem 줄 0)\n[t] 끝 {NEW}\n")
        rep1 = read(R1, with_first=True)[0]
        G1 = rep1["gates"]

        def folder(edit=None, reseal=False, out=None):
            """L 을 베껴 하나를 바꾼 폴더 (봉인 · 영수증은 원하면 새로 맞춘다)."""
            c = os.path.join(T, "case")
            shutil.rmtree(c, ignore_errors=True)
            shutil.copytree(L, c)
            if edit:
                edit(c)
            if out is not None:
                wr(os.path.join(c, NEW + ".out"), out)
            if out is not None or reseal:
                g._stamp_test_receipt(c, NEW)
            if reseal:
                wr(os.path.join(c, "SHA256SUMS"), "".join(f"{r2.sha_file(os.path.join(c, k))}  {k}\n" for k in (f"{NEW}.in", "manifest.json", "R0.txt")))
            return c

        def second(rt=None, **k):
            """그 폴더의 출처 대조만 (_second_rerun)."""
            c = folder(**k)
            g._repo_root = lambda: rt or root
            try:
                return g._second_rerun(c, json.loads(rd(c, "manifest.json")))
            finally:
                g._repo_root = real["_repo_root"]

        def refused(name, word, **k):
            q = second(**k)
            chk(f"거부: {name}", q["pass"] is False and word in q["note"] and q["first"] is None)

        def sub(fn, a, b, count=1):
            def f(c):
                t = rd(c, fn)
                assert a in t, (fn, a)
                wr(os.path.join(c, fn), t.replace(a, b, count))
            return f

        def man_edit(f):
            def h(c):
                m = json.loads(rd(c, "manifest.json"))
                f(m)
                wr(os.path.join(c, "manifest.json"), json.dumps(m, ensure_ascii=False, indent=1) + "\n")
            return h

        g_read = real["read_relax"]
        # ── 양성 ──
        chk("받아 주는 r1 의 꼴 (걸려도 되는 게이트 넷 · 통과해야 하는 전제 일곱)", g.SECOND_R1_STOPS == {"runner_status", "R1_converged_open", "R2_force_open", "R5_dipole"}
            and g.SECOND_R1_PASS == ("inputs_sha256", "carried_sha256", "R0_mem", "R1_converged_gb", "E_final_line_gb", "R2_force_gb", "output_geom_gb"))
        chk("r1 회수본이 '열린 이완 SCF 미수렴' 하나로 멈춘 꼴 (이 시험의 전제)", {k for k, v in G1.items() if v.get("pass") is False} <= g.SECOND_R1_STOPS
            and G1["R1_converged_open"]["pass"] is False)
        r = g_read(folder())
        x = r["gates"]
        want = ["inputs_sha256", "carried_sha256", "runner_status", "R0_mem", PROV, FS, "R1_converged_gb", "R1_converged_open", "E_final_line_gb", "E_final_line_open",
                "R2_force_gb", "R2_force_open", "output_geom_gb", "output_geom_open", "control_job"]
        off = [k for k in want if (x.get(k) or {}).get("pass") is not True]
        chk(f"양성: ibb 에서 만든 입력으로 이어 돌린 폴더 — 도구 · 출처 · 수렴 게이트가 다 통과 {off}", not off)
        def dE(q):
            return [(p["ref_tag"], p["dE_meV"], p["R5_efield_corr_first_meV"]) for p in q["control_job"]["pairs"]]
        chk("양성: 대조 잡이 보는 첫 SCF = r1 판독이 본 것 (값이 다 같다) · 이완 W 유한 · 강체 W 있음", dE(x) == dE(G1) and len(dE(x)) == 2 and all(v is not None for p in dE(x) for v in p[:2])
            and r["W_sep_rigid_J_m2"] == rep1["W_sep_rigid_J_m2"] is not None and r["W_sep_relax_J_m2"] is not None and math.isfinite(r["W_sep_relax_J_m2"]))
        chk("양성: 첫 SCF 의 출처 표지 = r1 의 원 출력 단계 · 비고에 결정 번호", x[FS]["tag"] == G1[f"first_scf_from_{OLD}"]["tag"] == "02_open_relax" and r2.DECISION in x[PROV]["note"])
        chk("양성: 보고의 열린 상태 = r2 단계", r["state_tags"] == {"gb": "01_gb_relax", "open": NEW})
        # ── R4 stress SCF 는 입계 이완이 끝난 402147 회수본에서 만든다 — r2 판독이 그 폴더를 받고, 다른 입계 것은 안 받는가 ──
        def stress(frm, d):
            g.prepare_stress(os.path.join(root, frm), d)
            it = rd(d, "01_stress_scf.in")
            rows = g._input_rows(it)
            wr(os.path.join(d, "01_stress_scf.out"), g._fake_relax_out([e for e, _ in rows], [(-1000.0, 0.01, -1.0)], bfgs=False, cell=g._input_cell(it),
                                                                       init_pos=[q for _, q in rows], input_name="01_stress_scf.in"))
            g._stamp_test_receipt(d, "01_stress_scf")
            wr(os.path.join(d, "done.txt"), "RC=0 WALL_S=10\n")
            return d
        P0 = os.path.dirname(json.loads(rd(L, "manifest.json"))["states"][0]["carried"]["out"])
        r = g_read(folder(), stress_dir=stress(P0, os.path.join(T, "sx")))
        chk(f"양성: {os.path.basename(P0)} 에서 만든 stress 폴더를 같이 주면 R4 통과 · 못 본 게이트 없음 · DEM 입력 자격", r["gates"]["R4_pressure"]["pass"] is True
            and r["verdict"] == "게이트 통과" and r["dem_input"]["eligible"] is True)
        r = g_read(folder(), stress_dir=stress(os.path.join(os.path.dirname(P0), "gbrlx111_412183"), os.path.join(T, "sy")))
        chk("음성: 다른 입계 (111) 의 stress 폴더 → R4 걸림 · 까닭 · 자격 없음", r["gates"]["R4_pressure"]["pass"] is False
            and "입계 이완 출력에서 만든 폴더가 아니다" in r["gates"]["R4_pressure"]["note"] and r["dem_input"]["eligible"] is False)
        r = g_read(folder(out=fake_out(src, n=1)))
        chk("양성: 첫 SCF 에서 바로 수렴 (스텝 번호 줄이 없는 출력) 도 받는다", r["gates"][PROV]["pass"] is True and r["gates"]["R1_converged_open"]["pass"] is True)
        # ── r2 자체가 또 멈춤 — 출처는 맞고 수렴 · 끝 상태만 걸린다 ──
        r = g_read(folder(edit=lambda c: (wr(os.path.join(c, "done.txt"), "RC=4 WALL_S=9\n"), wr(os.path.join(c, "STOPPED.txt"), f"STOP {NEW} rc=4 (x)\n")),
                          out=fake_out(src, conv=False, scf_ok=False)))
        x = r["gates"]
        chk("음성: r2 도 SCF 미수렴으로 멈춤 → 출처는 통과 · 수렴 · 끝 상태 걸림 · 이완 W 없음", x[PROV]["pass"] is True and x["runner_status"]["pass"] is False
            and x["R1_converged_open"]["pass"] is False and r["W_sep_relax_J_m2"] is None)
        r = g_read(folder(edit=lambda c: os.remove(os.path.join(c, NEW + ".out"))))
        chk("음성: r2 출력이 없음 → 멈추지 않고 수렴 게이트가 걸린다", r["gates"][PROV]["pass"] is True and r["gates"]["R1_converged_open"]["pass"] is False)
        # ── 출처가 틀리면 전체 판독이 그것을 걸린 게이트로 싣고, 첫 SCF 를 r1 에서 빌려 오지 않는다 ──
        r = g_read(folder(edit=lambda c: os.remove(os.path.join(c, "STATE.txt"))))
        x = r["gates"]
        chk("음성: 출처 대조 실패 → 게이트 둘 (출처 · 첫 SCF) 이 걸리고 까닭이 같다 · 대조 잡은 못 본다 · 입력 자격 없음", x[PROV]["pass"] is False and x[FS]["pass"] is False
            and x[FS]["note"] == x[PROV]["note"] and "STATE.txt" in x[PROV]["note"] and x[FS]["tag"] is None and x["control_job"]["pass"] is not True
            and PROV in r["verdict"] and FS in r["verdict"] and r["dem_input"]["eligible"] is False)
        # ── r2 폴더의 글이 r1 에서 다시 만든 것과 다름 (봉인 · 영수증은 새로 맞춰 준다 — 이 게이트만 잡아야 한다) ──
        t = rd(L, NEW + ".in").split("ATOMIC_POSITIONS angstrom\n")[1].split("\n")[0]
        refused("입력 좌표 끝자리 하나", f"{NEW}.in", edit=sub(NEW + ".in", t, t[:-1] + ("1" if t[-1] != "1" else "2")), reseal=True)
        refused("입력 conv_thr 를 느슨하게", f"{NEW}.in", edit=sub(NEW + ".in", "1.0d-8", "1.0d-7"), reseal=True)
        refused("manifest 설정 기록 (β 0.2 → 0.1)", "manifest.json", edit=man_edit(lambda m: m["states"][1]["restart"]["settings"].update(mixing_beta=0.1)), reseal=True)
        refused("manifest 만 다른 구조 파일 지문", "STATE.txt", edit=man_edit(lambda m: m["states"][1]["restart"]["files"][0].update(sha256="0" * 64)), reseal=True)
        refused("manifest 의 이어받은 구조 번호", "manifest.json", edit=man_edit(lambda m: m["states"][1]["restart"].update(bfgs_previous_structure=m["states"][1]["restart"]["bfgs_previous_structure"] - 1)), reseal=True)
        refused("세 번째 다시 돌리기 (count 3)", "manifest.json", edit=man_edit(lambda m: m["rerun"].update(count=3, max=3)), reseal=True)
        refused("다른 입계 이름", "manifest.json", edit=man_edit(lambda m: m.update(name="111_0.45")), reseal=True)
        refused("이어받기 기록 (restart) 이 없음", "출처 대조 실패", edit=man_edit(lambda m: m["states"][1].pop("restart")), reseal=True)
        refused("전하밀도 파일 이름이 다른 꼴", "꼴이 아니다", edit=man_edit(lambda m: m["states"][1]["restart"]["files"][1].update(name=f"{NEW}.save/charge-density.xml")), reseal=True)
        refused("지문 자리에 지문이 아닌 글", "꼴이 아니다", edit=man_edit(lambda m: m["states"][1]["restart"]["files"][2].update(from_sha256="x" * 64)), reseal=True)
        refused("이어받은 파일이 넷", "꼴이 아니다", edit=man_edit(lambda m: m["states"][1]["restart"]["files"].append({"name": "a", "sha256": "0" * 64})), reseal=True)
        refused("R0.txt 어림 줄", "R0.txt", edit=sub("R0.txt", "NGPU=3 PER_CARD_GB=", "NGPU=3 PER_CARD_GB=1"), reseal=True)
        refused("PP 목록 줄 차례", "PP_SHA256 불일치", edit=lambda c: wr(os.path.join(c, "PSEUDO_SHA256"), "".join(reversed(rd(c, "PSEUDO_SHA256").splitlines(True)))), reseal=True)
        refused("봉인표 끝 빈 줄", "SHA256SUMS", edit=lambda c: wr(os.path.join(c, "SHA256SUMS"), rd(c, "SHA256SUMS") + "\n"))
        refused("STATE.txt 없음", "STATE.txt", edit=lambda c: os.remove(os.path.join(c, "STATE.txt")))
        refused("STATE.txt — 물린 스텝으로 적힘", "STATE.txt", edit=sub("STATE.txt", "LAST_STEP=accepted", "LAST_STEP=rejected"))
        refused("STATE.txt 줄 끝이 CRLF", "STATE.txt", edit=lambda c: wr(os.path.join(c, "STATE.txt"), rd(c, "STATE.txt").replace("\n", "\r\n")))
        # ── 출력이 이어받은 계산의 꼴이 아님 ──
        o, sv = rd(L, NEW + ".out"), f"../{r2.STATE_NAME}/{NEW}.save/"
        pos, rho = f"     Atomic positions and unit cell read from directory:\n     {sv}\n", f"     The initial density is read from file :\n     {sv}charge-density\n"
        assert o.count(pos) == 1 and o.count(rho) == 1
        refused("구조를 읽었다는 줄이 없음 (처음부터 새로 돈 출력)", "이어받은 계산이 아니다", out=o.replace(pos, ""))
        refused("다른 자리의 구조를 읽음", "이어받은 계산이 아니다", out=o.replace(sv + "\n", "../state_gbrlx010r1/x.save/\n"))
        refused("구조를 두 번 읽음", "이어받은 계산이 아니다", out=o.replace(pos, pos + pos))
        refused("전하밀도를 읽었다는 줄이 없음 (원자 전하로 시작)", "이어받은 계산이 아니다", out=o.replace(rho, "     Initial potential from superposition of free atoms\n"))
        refused("다른 전하밀도를 읽음", "이어받은 계산이 아니다", out=o.replace(sv + "charge-density", f"./tmp_{OLD}/{OLD}.save/charge-density"))
        refused("BFGS 머리가 있음 (이력을 버리고 새로 시작)", "BFGS 이력", out=o.replace("     number of scf cycles    =   1\n", "     BFGS Geometry Optimization\n\n     number of scf cycles    =   1\n"))
        k = re.search(r"number of bfgs steps +=\s*1\n", o).group(0)
        refused("첫 BFGS 스텝 번호가 0", "BFGS 이력", out=o.replace(k, k.replace("1\n", "0\n"), 1))
        # ── r1 쪽이 그 꼴이 아님 (r1 판독 결과를 바꿔 끼운다) ──
        keep = memo["r1"]
        for nm, f in (("r1 의 다른 게이트 (입계 끝 구조) 도 걸림", lambda q: q["output_geom_gb"].update({"pass": False})),
                      ("r1 의 열린 이완이 수렴한 꼴", lambda q: q["R1_converged_open"].update({"pass": True})),
                      ("r1 의 전제 게이트를 못 봄 (첫 SCF 출처)", lambda q: q[f"first_scf_from_{OLD}"].update({"pass": None})),
                      ("r1 의 전제 게이트가 아예 없음 (봉인)", lambda q: q.pop("inputs_sha256"))):
            memo["r1"] = copy.deepcopy(keep)
            f(memo["r1"][0]["gates"])
            refused(nm, "하나로 걸린 꼴이 아니다")
        for k in g.SECOND_R1_PASS:
            memo["r1"] = copy.deepcopy(keep)
            memo["r1"][0]["gates"][k]["pass"] = None
            refused(f"r1 의 {k} 를 못 봄", k)
        memo["r1"] = keep
        # ── 저장소의 r1 폴더 · 원장이 바뀜 (저장소 흉내 폴더 — 다른 것은 링크) ──
        def fake_root(r1_edit=None, led_edit=None):
            rt = os.path.join(T, "root")
            shutil.rmtree(rt, ignore_errors=True)
            d1 = os.path.join(rt, r2.R1_REPO_DIR)
            os.makedirs(os.path.dirname(d1))
            os.makedirs(os.path.join(rt, "db", "governance"))
            for base in ("db", "db/raw", os.path.dirname(r2.R1_REPO_DIR)):
                for fn in os.listdir(os.path.join(root, base)):
                    p = os.path.join(rt, base, fn)
                    if not os.path.lexists(p) and not d1.startswith(p + os.sep) and p != d1:
                        os.symlink(os.path.realpath(os.path.join(root, base, fn)), p)
            shutil.copytree(R1, d1)
            led = json.loads(rd(root, "db", "governance", "decisions.json"))
            if led_edit:
                led_edit(led["decisions"])
            wr(os.path.join(rt, "db", "governance", "decisions.json"), json.dumps(led, ensure_ascii=False))
            if r1_edit:
                r1_edit(d1)
            return rt
        dec = [i for i, d in enumerate(json.loads(rd(root, "db", "governance", "decisions.json"))["decisions"]) if d.get("id") == r2.DECISION]
        chk("결정 원장에 이 결정이 하나 (이 시험의 전제)", len(dec) == 1)
        chk("양성: 흉내 저장소에서도 통과 (아래 음성들의 기준)", second(rt=fake_root())["pass"] is True)
        i = dec[0] if dec else 0
        for nm, f in (("결정이 아직 proposed", lambda ds: ds[i].update(decision_state="proposed")), ("원장에 그 결정이 없음", lambda ds: ds.pop(i)),
                      ("같은 결정이 둘", lambda ds: ds.append(dict(ds[i])))):
            refused(nm, "active 하나가 아니다", rt=fake_root(led_edit=f))
        def rc3(d):
            for fn, x, y in (("STOPPED.txt", "rc=4", "rc=3"), ("done.txt", "RC=4", "RC=3"), (OLD + ".postcheck", "RC=4", "RC=3")):
                was = r2.sha_file(os.path.join(d, fn))
                sub(fn, x, y)(d)
                sub("RAW_SHA256SUMS", was, r2.sha_file(os.path.join(d, fn)))(d)
        for nm, f, word in (
                ("r1 멈춤 기록이 다른 단계", sub("STOPPED.txt", OLD, "01_gb_relax"), "실패 단계 기록 불일치"),
                ("r1 끝 코드가 6", sub("done.txt", "RC=4", "RC=6"), "실패 단계 기록 불일치"),
                ("r1 이 다른 까닭 (rc 3) 으로 멈춤 — 기록 셋 · 회수 원시 지문표는 서로 맞다", rc3, "postcheck RC=3 ≠ done.txt RC=4"),
                ("r1 사후 검사가 ok 아님", sub(OLD + ".postcheck", "POSTCHECK=ok", "POSTCHECK=bad"), "실패 단계 기록 불일치"),
                ("r1 출력이 사후 검사 뒤 바뀜", lambda d: wr(os.path.join(d, OLD + ".out"), rd(d, OLD + ".out") + "\n"), "실패 단계 기록 불일치"),
                ("r1 의 PP 목록이 r2 와 다름", lambda d: (wr(os.path.join(d, "PSEUDO_SHA256"), "".join(reversed(rd(d, "PSEUDO_SHA256").splitlines(True)))),
                                                 wr(os.path.join(d, OLD + ".postcheck"), re.sub(r"(?m)^PP_SHA256=.*$", "PP_SHA256=" + r2.sha_file(os.path.join(d, "PSEUDO_SHA256")), rd(d, OLD + ".postcheck")))),
                 "실패 단계 기록 불일치"),
                ("r1 manifest 가 바뀜 (봉인과 다름)", sub("manifest.json", '"name": "010_0.25"', '"name": "010_0.25 "'), "실패"),
                ("r1 폴더에 성공 영수증이 같이 있음", lambda d: wr(os.path.join(d, OLD + ".receipt"), "x\n"), "실패")):
            refused(nm, word, rt=fake_root(r1_edit=f))
    except First:
        pass
    finally:
        r2.read_r1 = read_r1
        for k, v in real.items():
            setattr(g, k, v)
        shutil.rmtree(T, ignore_errors=True)
    print(f"두 번째 {ok}/{ok + len(bad)}")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
