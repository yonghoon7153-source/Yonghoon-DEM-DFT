"""고비의 '늘어나는 몫' 문턱 0.2 가 진짜 떨림에 맞나 (12-31) — 봉인한 고비 시작 구조에서 싼 방법 (g-xTB) 의 헤시안을 내어 가장 낮은 떨림의 몫을 본다. 모양만 본다 (우리 결과가 아니다).
돌리기 (저장소의 맨 위에서): python3 kb/reviews/claude_HF_checks_2026_12_31/share.py <g-xTB 가 든 xtb>"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, "tools/sib"); import red_orca as R, red_read as M  # noqa: E401,E402
SETS = (("db/inputs/sib_reduction_2026_12_30", ["na_ec__t1_c1", "na_ec__t1_e1", "na_fec__t1_c2", "na_fec__t1_f", "na_emc__t1_e2", "na_emc__t1_c2", "na_vc__t1_c1", "na_vc__t1_e1", "na2_pf6__t1_f6"]), ("db/inputs/sib_reduction_more_2026_12_31", ["na_fec__nt1_f", "li_ec__nt1_e1", "na_emc__nt2_e2"]))
for root, ids in SETS:
    sp = {s["name"]: s for s in json.load(open(root + "/SET.json", encoding="utf-8"))["species"]}
    for i in ids:
        s, a = sp[i.split("__")[0]], R.read_xyz(f"{root}/starts/{i}.xyz")
        with tempfile.TemporaryDirectory() as w:
            open(w + "/in.xyz", "w").write(R.xyz_text(a)); subprocess.run([sys.argv[1], "in.xyz", "--gxtb", "--chrg", "0", "--uhf", "1", "--hess"], cwd=w, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=dict(os.environ, OMP_NUM_THREADS="1", OMP_STACKSIZE="1G"))
            L = open(w + "/g98.out").read().split("\n")
        k = next(j for j, x in enumerate(L) if "Frequencies --" in x); f = float(L[k].split("--")[1].split()[0]); j = next(q for q in range(k, len(L)) if L[q].split()[:2] == ["Atom", "AN"]); V = [[float(v) for v in L[j + 1 + n].split()[2:5]] for n in range(len(a))]
        W = sorted(((round(M.share(a, V, x, y), 2), q) for q, (x, y, _) in s["bonds"].items()), reverse=True)[:3]; print(f"{i:18s} 가장 낮은 떨림 {f:6.0f} cm⁻¹ · 끊으려던 결합 {i.rsplit('_', 1)[1]:3s} · 몫 " + " · ".join(f"{q} {v:.2f}" for v, q in W))
