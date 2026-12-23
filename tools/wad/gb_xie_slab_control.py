#!/usr/bin/env python3
"""gb_xie_slab_control.py — 설정 점검이 걸렸을 때의 대조 계산: Xie 2024 의 '떼어 낸 판' 을 저자 구조 그대로 우리 QE 설정으로 SCF 한 번.

왜: 카드 개정 3 의 설정 점검 |W^relax − Xie W_ad| ≤ 0.10 J/m² 이 걸리면 '멈추고 설정을 본다'. 우리 W^relax 는 이완 상태가 달라도 어긋나므로,
    같은 구조끼리 견줘야 설정 (코드 · 유사퍼텐셜 · 컷오프 · k) 만의 차이가 보인다.
보고량: W_ctrl = [2·E(판) − E(입계)] / (2A) — 저자 정의 W_ad = 2γ − σ 를 저자 구조 그대로 우리 설정으로 낸 것.
    판 = Xie slab JSON (111 은 면내 a/2 로 반을 줄여 78 원자) · 입계 = 같은 Xie 입계 구조의 우리 SCF (이미 있다: 111 = 412183 03_gb_relax 의 첫 SCF · 010 = 398866 01_d00p00).
읽는 규칙 (결과 전 · 결정 D-2026-12-23-dem-req03-xie-slab-control): |W_ctrl − W_ad(저자 총에너지)| ≤ 0.05 J/m² → 그 면의 설정은 맞다 (설정 점검이 걸린 까닭은 이완 상태) ·
    넘으면 설정 문제 → 2 단계 셋 다 멈추고 묻는다. 경계 (0.05) 는 통과.

사용:
  python3 tools/wad/gb_xie_slab_control.py prepare --src <판 JSON 폴더> --out <새 입력 폴더>       # 01_xie_slab_111 · 02_xie_slab_010 · manifest · SHA256SUMS · PSEUDO_SHA256
  python3 tools/wad/gb_xie_slab_control.py read --dir <회수 폴더> --input <봉인 입력 폴더> --json <새 파일>   # 화면에는 통과 여부만 · 값은 JSON 에만
  python3 tools/wad/gb_xie_slab_control.py --selftest
실행기 = tools/wad/run_gb_sep_ibb.sbatch (1 단계 것 그대로 · 한 장).

못 하는 것: 힘을 재지 않는다 (tprnfor 없음 — 한 장에서 힘 할당이 넘칠 수 있고 이 규칙에는 에너지만 쓴다) · 판을 이완하지 않는다 ·
  차이가 났을 때 그 까닭 (유사퍼텐셜인지 컷오프인지) 을 가르지 못한다 · 110 은 다루지 않는다 (104 원자 · 한 장에 안 든다) · W^relax 를 읽지도 판정하지도 않는다.
"""
import argparse
import hashlib
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gb_rigid_separation as g  # noqa: E402  (구조 읽기 · 반 줄이기 · 입력 쓰기 · 출력 판독을 그대로 쓴다)

REPO = os.path.dirname(os.path.dirname(HERE))
TOL = 0.05
DECISION = "D-2026-12-23-dem-req03-xie-slab-control"
CARD = "db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json"
SOURCE = "caneparesearch/project_grainboundary @ 1497dd208fdd (MIT)"
FACES = {
    "111_0.45": {"tag": "01_xie_slab_111", "slab": "111_0.45_slab.json", "slab_sha": "f0386cd27e3854b26b7091b0e663ae35f26fc4f82a24ab0ed9067d413366360b", "reduce": True,
                 "gb_src": "db/inputs/dem_req03_gb_sep_2026_12_07/source/111_0.45.json", "gb_sha": "c18da5e40b53ec70fef10b310aec74d2484b851c940f0be595d43e53dae8a145",
                 "gb_dir": "db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx111_412183", "gb_tag": "03_gb_relax"},
    "010_0.25": {"tag": "02_xie_slab_010", "slab": "010_0.25_slab.json", "slab_sha": "72e24850961dea1412d97e04b9e63d70d8ff142491d05f9b3b00349efbb2a7cf", "reduce": False,
                 "gb_src": "db/inputs/dem_req03_gb_sep_2026_12_07/source/010_0.25.json", "gb_sha": "0b89dcf422fd273eb44330208a372baded24279d7f2886bff1bc61537782068c",
                 "gb_dir": "db/raw/dem_req03_gb_sep_010_398866", "gb_tag": "01_d00p00"},
}
SKIP = re.compile(r"^\s*(calculation|prefix|outdir|tprnfor|nat|forc_conv_thr|etot_conv_thr|nstep|ion_dynamics)\s*=")


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def settings_of(txt):
    """입력에서 계산 설정 줄만 (구조 · 이름 · 이완 줄은 뺀다) — 판과 입계 입력이 같은 설정인지 글자로 견준다"""
    out, block = [], None
    for ln in txt.split("\n"):
        s = ln.strip()
        if s.startswith(("CELL_PARAMETERS", "ATOMIC_POSITIONS")):
            block = "skip"; continue
        if s.startswith(("ATOMIC_SPECIES", "K_POINTS")) or s.startswith("&"):
            block = "&IONS" if s == "&IONS" else None
        if block or not s or SKIP.match(ln):
            if s == "/":
                block = None
            continue
        out.append(re.sub(r"\s+", " ", s))
    return [x for x in out if x != "/"]


def cell_of(txt):
    L = txt.split("\n"); i = next(k for k, ln in enumerate(L) if ln.startswith("CELL_PARAMETERS"))
    return [[float(x) for x in L[i + j].split()[:3]] for j in (1, 2, 3)]


def composition(rows):
    c = {}
    for el, _ in rows:
        c[el] = c.get(el, 0) + 1
    return c


def input_rows(txt):
    L = txt.split("\n"); i = next(k for k, ln in enumerate(L) if ln.startswith("ATOMIC_POSITIONS")); o = []
    for ln in L[i + 1:]:
        q = ln.split()
        if len(q) < 4 or q[0] not in g.SPECIES:
            break
        o.append((q[0], [float(x) for x in q[1:4]]))
    return o


def centre(m, sites):
    """빈 자리 (진공) 의 가운데가 셀 경계에 오도록 z 로 통째로 옮긴다 — 판이 경계에 걸쳐 있어도 이어 붙는다. (자리 · 두께 Å · 진공 Å)"""
    c = g._norm(m[2]); z = sorted(f[2] % 1.0 for _, f in sites); gaps = [((z[(i + 1) % len(z)] - z[i]) % 1.0, i) for i in range(len(z))]
    vac, i = max(gaps); top = z[i]; sh = 1.0 - (top + vac / 2)
    return [(el, [f[0], f[1], (f[2] + sh) % 1.0]) for el, f in sites], (1.0 - vac) * c, vac * c


def face_input(face, src):
    """판 하나 → (입력 글 · 기록). 어긋나면 ValueError"""
    F = FACES[face]; p = os.path.join(src, F["slab"])
    if sha(p) != F["slab_sha"]:
        raise ValueError(f"{face}: 판 JSON 의 sha256 이 기록과 다르다")
    gsrc = os.path.join(REPO, F["gb_src"])
    if sha(gsrc) != F["gb_sha"]:
        raise ValueError(f"{face}: 입계 JSON 의 sha256 이 기록과 다르다")
    m, sites = g.load_structure(p); raw_s, raw_g = json.load(open(p, encoding="utf-8")), json.load(open(gsrc, encoding="utf-8"))
    S = g._norm(g._cross(m[0], m[1])); n_slab = len(sites); info = None
    w_ref = (2 * raw_s["final_energy"] - raw_g["final_energy"]) / (2 * S) * g.EV_A2_TO_J_M2
    if F["reduce"]:
        m, sites, info = g.reduce_by_translation(m, sites)
    sites, thick, vac = centre(m, sites)
    if vac < 15.0:
        raise ValueError(f"{face}: 진공 {vac:.1f} Å < 15 Å — 떼어 낸 판이 아니다")
    area, c0, cart = g.geometry(m, sites); g.ps_bonds_check(m, cart); k = g.kmesh(m, g.KXL_MAIN)
    txt = g.write_input(F["tag"], m, cart, 0.0, k).replace("    tprnfor     = .true.\n", "", 1)
    gb = open(os.path.join(REPO, F["gb_dir"], F["gb_tag"] + ".in"), encoding="utf-8").read(); Cg = cell_of(gb)
    if max(abs(cell_of(txt)[i][j] - Cg[i][j]) for i in (0, 1) for j in range(3)) > 1e-4:
        raise ValueError(f"{face}: 면내 셀이 입계 입력과 다르다")
    if settings_of(txt) != settings_of(gb):
        raise ValueError(f"{face}: 계산 설정 줄이 입계 입력과 다르다: {sorted(set(settings_of(txt)) ^ set(settings_of(gb)))}")
    mg, sg = g.load_structure(gsrc)
    if F["reduce"]:
        mg, sg, _ = g.reduce_by_translation(mg, sg)
    want, have = g.geometry(mg, sg)[2], input_rows(gb)
    if [e for e, _ in want] != [e for e, _ in have] or max(abs(p_[i] - q_[i]) for (_, p_), (_, q_) in zip(want, have) for i in range(3)) > 1e-6:
        raise ValueError(f"{face}: 입계 입력이 저자의 입계 구조 그대로가 아니다")
    cs, cg = composition(cart), composition(have)
    if {e: 2 * n for e, n in cs.items()} != cg:
        raise ValueError(f"{face}: 판 둘의 조성이 입계와 다르다 ({cs} · {cg})")
    return txt, {"face": face, "tag": F["tag"], "nat": len(cart), "nat_source": n_slab, "composition": cs, "area_A2": round(area, 6), "c_A": round(c0, 6), "thickness_A": round(thick, 4),
                 "vacuum_A": round(vac, 4), "k": k, "source": F["slab"], "source_sha256": F["slab_sha"], "reduction": info and {q: info[q] for q in ("translation_frac", "worst_A", "max_move_A", "basis")},
                 "gb_dir": F["gb_dir"], "gb_tag": F["gb_tag"], "gb_source_sha256": F["gb_sha"], "w_ad_authors_J_m2": round(w_ref, 6)}


def prepare(src, out):
    if os.path.exists(out) and os.listdir(out):
        raise ValueError("비어 있지 않은 폴더 — 새 폴더에만 쓴다")
    texts, pts = [], []
    for face in FACES:
        t, r = face_input(face, src); texts.append((r["tag"], t)); pts.append(r)
    man = {"tool": "tools/wad/gb_xie_slab_control.py", "mode": "xie_slab_control", "card": CARD, "decision": DECISION, "source_repo": SOURCE,
           "what": "Xie 2024 의 떼어 낸 판 (저자 이완 구조 그대로) 을 우리 설정으로 SCF 한 번씩 — 설정 점검이 걸렸을 때의 대조", "settings": g.SETTINGS,
           "rule": f"|[2 E(판) − E(입계)] / 2A − W_ad(저자 총에너지)| ≤ {TOL} J/m² → 그 면의 설정은 맞다 · 넘으면 셋 다 멈추고 묻는다", "tol_J_m2": TOL, "points": pts}
    os.makedirs(out, exist_ok=True); sums = []
    for tag, t in texts:
        open(os.path.join(out, tag + ".in"), "w", encoding="utf-8").write(t); sums.append(f"{g.sha256_text(t)}  {tag}.in")
    mt = json.dumps(man, ensure_ascii=False, indent=1) + "\n"; open(os.path.join(out, "manifest.json"), "w", encoding="utf-8").write(mt); sums.append(f"{g.sha256_text(mt)}  manifest.json")
    open(os.path.join(out, "SHA256SUMS"), "w", encoding="utf-8").write("\n".join(sums) + "\n"); open(os.path.join(out, "PSEUDO_SHA256"), "w", encoding="utf-8").write(g._pseudo_text())
    return man


def gb_energy(F):
    """이미 있는 입계 SCF 의 에너지 (Ry · 저자 구조) — 이완 출력이면 첫 SCF"""
    d = os.path.join(REPO, F["gb_dir"]); t = open(os.path.join(d, F["gb_tag"] + ".out"), encoding="utf-8", errors="replace").read()
    seal = {ln.split(None, 1)[1].strip(): ln.split()[0] for ln in open(os.path.join(d, "RAW_SHA256SUMS" if os.path.exists(os.path.join(d, "RAW_SHA256SUMS")) else "SHA256SUMS"), encoding="utf-8") if ln.strip()}
    want = {k.lstrip("./"): v for k, v in seal.items()}.get(F["gb_tag"] + ".out")
    if want and want != sha(os.path.join(d, F["gb_tag"] + ".out")):
        raise ValueError(f"{F['gb_tag']}.out 이 회수 때 지문과 다르다")
    first = re.search(r"^!\s+total energy\s+=\s+(-?\d+\.\d+) Ry", t, re.M); conv = t.find("convergence has been achieved"); bad = t.find("convergence NOT achieved")
    if not first or conv < 0 or (0 <= bad < conv):
        raise ValueError(f"{F['gb_tag']}.out 의 첫 SCF 가 수렴하지 않았다")
    return float(first.group(1))


def read(dirpath, inp):
    man = json.load(open(os.path.join(inp, "manifest.json"), encoding="utf-8")); rep = {"tool": "gb_xie_slab_control.read v1", "decision": DECISION, "tol_J_m2": TOL, "faces": {}, "why_not": []}
    a, b = (open(os.path.join(d, "SHA256SUMS"), encoding="utf-8").read() for d in (dirpath, inp))
    if a != b:
        raise ValueError("돌린 입력의 봉인이 저장소의 봉인 입력과 다르다")
    for ln in a.strip().split("\n"):
        h, f = ln.split(None, 1)
        for d in (dirpath, inp):
            if sha(os.path.join(d, f.strip())) != h:
                raise ValueError(f"{f.strip()} 의 sha256 이 봉인과 다르다")
    if man.get("mode") != "xie_slab_control" or man.get("tol_J_m2") != TOL:
        raise ValueError("이 도구가 만든 입력이 아니다 (mode · 문턱)")
    dn = os.path.join(dirpath, "done.txt"); ended = os.path.exists(dn) and re.match(r"RC=0(\s|$)", open(dn).read()) and not os.path.exists(os.path.join(dirpath, "STOPPED.txt"))
    if not ended:
        rep["why_not"].append("잡이 정상으로 끝나지 않았다 (done.txt RC=0 아님 · 또는 STOPPED.txt)")
    for p in man["points"]:
        F = FACES[p["face"]]; o = os.path.join(dirpath, p["tag"] + ".out"); r = g.parse_out(o); q = {"status": r["status"], "pass": None}
        if r["status"] == "끝":
            t = open(o, encoding="utf-8", errors="replace").read(); n = re.search(r"number of atoms/cell\s+=\s+(\d+)", t); k = re.search(r"number of k points=\s+(\d+)", t)
            nk = p["k"][0] * p["k"][1] * p["k"][2]
            if not n or int(n.group(1)) != p["nat"] or not k or not 1 <= int(k.group(1)) <= nk or len(re.findall(r"^!\s+total energy", t, re.M)) != 1:
                q["status"] = "출력 머리가 입력과 다르다"
            else:
                e = gb_energy(F); w = (2 * r["E_Ry"] - e) * g.RY_EV / (2 * p["area_A2"]) * g.EV_A2_TO_J_M2; d = w - p["w_ad_authors_J_m2"]
                q.update(E_slab_Ry=r["E_Ry"], E_gb_Ry=e, W_ctrl_J_m2=w, W_ad_authors_J_m2=p["w_ad_authors_J_m2"], diff_J_m2=d)
                if ended:
                    q["pass"] = abs(d) <= TOL + 1e-6
        rep["faces"][p["face"]] = q
    v = [q["pass"] for q in rep["faces"].values()]
    rep["verdict"] = ("설정 문제 — 셋 다 멈추고 묻는다" if False in v else "설정은 맞다 (걸린 까닭은 이완 상태)" if v and all(x is True for x in v) else "아직 판정 없음")
    return rep


def show(rep):
    for f, q in rep["faces"].items():
        print(f"  {f}: {'✅ 문턱 안' if q['pass'] is True else '⛔ 문턱 밖' if q['pass'] is False else '— 판정 없음 (' + q['status'] + ')'}")
    for w in rep["why_not"]:
        print("  ⚠", w)
    print("판정:", rep["verdict"], "· 값은 JSON 에만")


def selftest():
    import shutil
    import tempfile
    n = [0, 0]

    def chk(t, ok):
        n[1] += 1; n[0] += bool(ok)
        if not ok:
            print("FAIL", t)

    def refused(fn, word):
        try:
            fn()
        except ValueError as e:
            return word in str(e)
        return False
    T = tempfile.mkdtemp(prefix="xslab_"); src = os.path.join(REPO, "db/inputs/dem_req03_gb_xslab_2026_12_23/source")
    try:
        I = os.path.join(T, "in"); man = prepare(src, I); P = {p["face"]: p for p in man["points"]}
        chk("판 둘 · 78 원자 · 같은 k", [p["nat"] for p in man["points"]] == [78, 78] and P["111_0.45"]["k"] == [3, 2, 1] and P["010_0.25"]["k"] == [2, 3, 1])
        chk("저자 총에너지로 다시 낸 W_ad = 표 값", abs(P["111_0.45"]["w_ad_authors_J_m2"] - 0.1131) < 2e-4 and abs(P["010_0.25"]["w_ad_authors_J_m2"] - 0.2817) < 2e-4)
        chk("111 은 반으로 줄임 (0.05 Å 안) · 010 은 그대로", P["111_0.45"]["reduction"]["worst_A"] < 0.05 and P["010_0.25"]["reduction"] is None)
        t1 = open(os.path.join(I, "01_xie_slab_111.in"), encoding="utf-8").read()
        chk("입력에 이완 · 힘 · 쌍극자 줄이 없다", not re.search(r"relax|tprnfor|tefield|dipfield|&IONS", t1) and "calculation = 'scf'" in t1)
        z = [x[2] for _, x in input_rows(t1)]; chk("판이 셀 가운데 (경계에 안 걸침)", min(z) > 7 and cell_of(t1)[2][2] - max(z) > 7)
        chk("다시 만들어도 같은 글자", (prepare(src, os.path.join(T, "in2")), open(os.path.join(T, "in2", "SHA256SUMS")).read() == open(os.path.join(I, "SHA256SUMS")).read())[1])
        chk("음성 — 비어 있지 않은 폴더", refused(lambda: prepare(src, I), "비어 있지 않은"))
        s2 = os.path.join(T, "src2"); shutil.copytree(src, s2); j = json.load(open(os.path.join(s2, "111_0.45_slab.json"), encoding="utf-8")); j["final_energy"] += 0.1
        json.dump(j, open(os.path.join(s2, "111_0.45_slab.json"), "w")); chk("음성 — 판 JSON 이 바뀜", refused(lambda: prepare(s2, os.path.join(T, "x1")), "sha256"))
        gbtxt = open(os.path.join(REPO, FACES["111_0.45"]["gb_dir"], "03_gb_relax.in"), encoding="utf-8").read()
        F1 = FACES["111_0.45"]

        def swapped(word, call=None, **kw):
            """FACES 한 칸을 잠깐 바꿔 거부하는지 (끝나면 되돌린다)"""
            keep = dict(F1); F1.update(kw)
            try:
                return refused(call or (lambda: face_input("111_0.45", src)), word)
            finally:
                F1.clear(); F1.update(keep)

        def gb_in(name, edit):
            d = os.path.join(T, name); os.mkdir(d); open(os.path.join(d, "03_gb_relax.in"), "w", encoding="utf-8").write(edit(gbtxt)); return d

        def nudge(s):
            L = s.split("\n"); i = next(k for k, ln in enumerate(L) if ln.startswith("ATOMIC_POSITIONS")) + 5; q = L[i].split(); L[i] = "  " + "  ".join(q[:3] + [f"{float(q[3]) + 0.01:.10f}"]); return "\n".join(L)

        def cell1(s):
            L = s.split("\n"); i = next(k for k, ln in enumerate(L) if ln.startswith("CELL_PARAMETERS")) + 1; q = L[i].split(); L[i] = "  " + "  ".join([f"{float(q[0]) + 0.001:.10f}"] + q[1:]); return "\n".join(L)

        def slab(name, edit):
            """판 JSON 을 고친 폴더와 새 sha256 (지문 문턱을 지나 그 다음 문턱을 보려고)"""
            d = os.path.join(T, name); shutil.copytree(src, d); q = os.path.join(d, F1["slab"]); j = json.load(open(q, encoding="utf-8")); edit(j); json.dump(j, open(q, "w")); return d, sha(q)
        chk("음성 — 짝이 되는 입계 입력이 저자 구조에서 0.01 Å 벗어남", swapped("그대로가 아니다", gb_dir=gb_in("gb1", nudge)))
        chk("음성 — 면내 셀이 0.001 Å 다름", swapped("면내 셀", gb_dir=gb_in("gb2", cell1)))
        chk("음성 — 짝의 컷오프가 다름", swapped("설정 줄", gb_dir=gb_in("gb3", lambda s: s.replace("= 52", "= 50"))))
        chk("음성 — 입계 JSON 이 바뀜", swapped("입계 JSON", gb_sha="0" * 64))

        def thin(j):
            s = j["relaxed_structures"]; f = 0.75; s["lattice"]["matrix"][2] = [v * f for v in s["lattice"]["matrix"][2]]; z = [x["abc"][2] for x in s["sites"]]; mid = (min(z) + max(z)) / 2
            for x in s["sites"]:
                x["abc"][2] = (x["abc"][2] - mid) / f + 0.5
        d, h = slab("thin", thin); chk("음성 — 진공이 15 Å 보다 얇음", swapped("진공", lambda: face_input("111_0.45", d), slab_sha=h))

        def drop(j):
            s = j["relaxed_structures"]["sites"]; cl = [i for i, x in enumerate(s) if x["species"][0]["element"] == "Cl"]; a = s[cl[0]]["abc"]
            far = lambda i: sum(abs((s[i]["abc"][q] - a[q] - (0.5 if q == 0 else 0.0) + 0.5) % 1.0 - 0.5) for q in range(3))   # a/2 이동한 짝
            for i in sorted((cl[0], min(cl[1:], key=far)), reverse=True):
                del s[i]
        d2, h2 = slab("drop", drop); chk("음성 — 판에서 Cl 하나가 빠짐 (조성)", swapped("조성", lambda: face_input("111_0.45", d2), slab_sha=h2))
        out = open(os.path.join(REPO, F1["gb_dir"], "03_gb_relax.out"), encoding="utf-8", errors="replace").read(); E = [float(ln.split("=")[1].split()[0]) for ln in out.split("\n") if ln.startswith("!")]
        chk("입계 쪽 에너지 = 이완의 첫 SCF (마지막이 아니다)", gb_energy(F1) == E[0] != E[-1])

        def gb_out(name, edit, seal):
            d = os.path.join(T, name); os.mkdir(d); s = edit(out); open(os.path.join(d, "03_gb_relax.out"), "w", encoding="utf-8").write(s); open(os.path.join(d, "SHA256SUMS"), "w").write(seal or f"{g.sha256_text(s)}  03_gb_relax.out\n"); return d
        chk("음성 — 입계 출력이 회수 때와 다름", swapped("지문과 다르다", lambda: gb_energy(F1), gb_dir=gb_out("go1", lambda s: s + "\n", f"{'0' * 64}  03_gb_relax.out\n")))
        chk("음성 — 입계의 첫 SCF 가 미수렴", swapped("수렴하지", lambda: gb_energy(F1), gb_dir=gb_out("go2", lambda s: s.replace("convergence has been achieved", "convergence NOT achieved", 1), None)))

        def fake(name, d111, d010, **kw):
            D = os.path.join(T, name); shutil.copytree(I, D)
            for face, dd in (("111_0.45", d111), ("010_0.25", d010)):
                p = P[face]; w = p["w_ad_authors_J_m2"] + dd; e = (w * 2 * p["area_A2"] / g.EV_A2_TO_J_M2 / g.RY_EV + gb_energy(FACES[face])) / 2
                open(os.path.join(D, p["tag"] + ".out"), "w").write(f"     number of atoms/cell      =  {kw.get('nat', 78):11d}\n     number of k points={kw.get('nk', 4):6d}  Gaussian smearing\n"
                                                                    + ("" if kw.get("noconv") == face else "     convergence has been achieved in  12 iterations\n") + f"!    total energy              =   {e:.8f} Ry\n" * kw.get("twice", 1)
                                                                    + ("" if kw.get("nodone") == face else "   JOB DONE.\n"))
            open(os.path.join(D, "done.txt"), "w").write(kw.get("done", "RC=0 WALL_S=9\n"))
            if kw.get("stopped"):
                open(os.path.join(D, "STOPPED.txt"), "w").write("STOP\n")
            return D
        v = lambda D: (lambda r: (r["faces"]["111_0.45"]["pass"], r["faces"]["010_0.25"]["pass"], r["verdict"][:5]))(read(D, I))
        chk("양성 — 둘 다 문턱 안", v(fake("a", 0.03, -0.049)) == (True, True, "설정은 맞"))
        chk("경계 0.05 는 통과", v(fake("b", 0.05, -0.05)) == (True, True, "설정은 맞"))
        chk("음성 — 하나가 문턱 밖 (위 · 아래)", v(fake("c", 0.0511, 0.0)) == (False, True, "설정 문제") and v(fake("d", 0.0, -0.0511)) == (True, False, "설정 문제"))
        chk("음성 — 미수렴 · 덜 끝난 출력은 판정 없음", v(fake("e", 0, 0, noconv="111_0.45")) == (None, True, "아직 판정") and v(fake("f", 0, 0, nodone="010_0.25")) == (True, None, "아직 판정"))
        chk("음성 — 잡이 멈춤 (RC 4 · STOPPED) 이면 판정 없음", v(fake("h", 0, 0, done="RC=4 WALL_S=9\n")) == (None, None, "아직 판정") and v(fake("i", 0, 0, stopped=True)) == (None, None, "아직 판정"))
        chk("음성 — 원자 수가 다른 출력", v(fake("j", 0, 0, nat=156)) == (None, None, "아직 판정"))
        chk("음성 — k 점 수가 격자보다 많음 · 에너지 줄이 둘", v(fake("n", 0, 0, nk=7)) == (None, None, "아직 판정") and v(fake("o", 0, 0, twice=2)) == (None, None, "아직 판정"))
        I3 = os.path.join(T, "in3"); shutil.copytree(I, I3); m3 = open(os.path.join(I3, "manifest.json"), encoding="utf-8").read(); m4 = m3.replace('"xie_slab_control"', '"다른 꼴"'); open(os.path.join(I3, "manifest.json"), "w", encoding="utf-8").write(m4)
        s3 = open(os.path.join(I3, "SHA256SUMS")).read().replace(g.sha256_text(m3), g.sha256_text(m4)); open(os.path.join(I3, "SHA256SUMS"), "w").write(s3); chk("음성 — 다른 도구가 만든 입력", refused(lambda: read(I3, I3), "이 도구가 만든"))
        D = fake("k", 0, 0); open(os.path.join(D, "01_xie_slab_111.in"), "a").write("\n"); chk("음성 — 돌린 입력이 바뀜", refused(lambda: read(D, I), "봉인과 다르다"))
        D = fake("l", 0, 0); open(os.path.join(D, "SHA256SUMS"), "a").write("\n"); chk("음성 — 봉인 목록이 바뀜", refused(lambda: read(D, I), "봉인 입력과 다르다"))
        import contextlib
        import io
        b = io.StringIO()
        with contextlib.redirect_stdout(b):
            show(read(fake("m", 0.0123, 0.0), I))
        chk("화면에 숫자 값이 안 나온다", "문턱 안" in b.getvalue() and not re.search(r"\d\.\d{3,}|J/m", b.getvalue()))
    finally:
        shutil.rmtree(T, ignore_errors=True)
    print(f"selftest {n[0]}/{n[1]}"); return 0 if n[0] == n[1] else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("cmd", nargs="?", choices=("prepare", "read")); ap.add_argument("--selftest", action="store_true")
    for x in ("--src", "--out", "--dir", "--input", "--json"):
        ap.add_argument(x)
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if a.cmd == "prepare" and a.src and a.out:
        for p in prepare(a.src, a.out)["points"]:
            print(f"{p['tag']} · {p['nat']} 원자 · k {p['k']} · c {p['c_A']} Å (두께 {p['thickness_A']} · 진공 {p['vacuum_A']})")
        return 0
    if a.cmd == "read" and a.dir and a.input and a.json:
        if os.path.exists(a.json):
            raise SystemExit("⛔ --json 파일이 이미 있다 — 덮지 않는다")
        rep = read(a.dir, a.input); open(a.json, "w", encoding="utf-8").write(json.dumps(rep, ensure_ascii=False, indent=1) + "\n"); show(rep); return 0
    ap.print_usage(); return 2


if __name__ == "__main__":
    sys.exit(main())
