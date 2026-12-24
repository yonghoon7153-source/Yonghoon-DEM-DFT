"""C2b 변이 감사 — 모듈을 임시 폴더에 복사해 한 곳씩 일부러 틀리게 바꾸고, 지정한 시험이 실패하는지 본다 (원본은 고치지 않는다).
사용: python -B mutate_c2b.py <임시 폴더> <결과 json> [번호 …]"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = [  # (이름, 파일, 원문, 바꾼 글, 잡아야 할 시험)
    ("고립 Li 를 장부에서 빠뜨림", "c2b_ocv.py", '"isolated": u * x_iso,', '"isolated": 0.0,', "test_tb1_li_is_conserved_for_every_case"),
    ("de 관습의 재고 증가를 빠뜨림", "c2b_ocv.py", "x_dead = X0 if md == \"l_li\" else 0.0", "x_dead = X0", "test_tb1_buckets_by_hand"),
    ("유한 Li 판을 양극 한정으로만 자름", "c2b_ocv.py", 'lim = "li" if c["board"] == "F" and li < room * (1.0 - 1e-12) else "cathode"', 'lim = "cathode"', "test_tb4_li_limited_and_cathode_limited_ends"),
    ("모형이 일찍 끝나도 3.0 V 로 채우지 않음", "c2b_ocv.py", "s = qg <= qe * (1.0 + 1e-12)\n    v[s] = tab(np.minimum(XT + qg[s] * DX / p, X0))[0]", "s = qg <= 9.0\n    v[s] = tab(np.minimum(XT + qg[s] * DX / p, X0))[0]", "test_tb4_sampling_and_early_end_fill"),
    ("seed 열쇠에서 실현 번호를 빠뜨림", "c2b_ocv.py", 'return f"C2b|{case_key}|sV{sigma_V:g}|r{r}"', 'return f"C2b|{case_key}|sV{sigma_V:g}"', "test_ta7_seed_rule_matches_c1_and_keys_differ"),
    ("θ 노브를 두 번 곱함", "c2b_ocv.py", "p = (1.0 - q[0]) * (1.0 - q[1])\n    lam = q[2] if board", "p = (1.0 - q[0]) ** 2 * (1.0 - q[1])\n    lam = q[2] if board", "test_tb2_model_map"),
    ("기울기의 p 미분 부호", "c2b_ocv.py", "- 2.0 * e / self.qs)\n", "+ 2.0 * e / self.qs)\n", "test_chi2_gradient_matches_numeric"),
    ("OCP 표의 끝 구간을 성기게", "c2b_ocv.py", "def __init__(self, n: int = 20001, n_end: int = 1001):", "def __init__(self, n: int = 20001, n_end: int = 21):", "test_tb3_table_matches_ocp_function"),
    ("구간 끝을 한 칸 안쪽으로", "c2_width.py", "pieces = [(float(g[a]), float(g[b])) for a, b in zip(lo_i, hi_i)]", "pieces = [(float(g[a]), float(g[max(b - 1, a)])) for a, b in zip(lo_i, hi_i)]", "test_grid_interval_analytic_single_piece_and_point"),
    ("구간이 조각을 잇지 않고 겉끝만 봄", "c2_width.py", "\"width\": float(sum(b - a for a, b in pieces))", "\"width\": float(pieces[-1][1] - pieces[0][0])", "test_grid_interval_two_pieces_and_walls"),
    ("규칙 ① 을 구간의 아래 끝 0 으로만 봄", "c2b_ocv.py", 'W.overlap(iv[k]["pieces"], 0.0, m) >= 0.9 * m - eps', 'iv[k]["lo"] <= eps', "test_tb6_rule_boundaries"),
    ("규칙 ② 에서 폭 조건을 빠뜨림", "c2b_ocv.py", 'and iv[k]["width"] <= 0.1 * m + eps for k in chk', 'for k in chk', "test_tb6_rule_boundaries"),
    ("폭 측정기: 해 찾기를 빼고 시작점 (표집) 의 범위만", "c2_width.py", "        for q0 in feas:\n            r = minimize(lambda q: -sign * mode(q)", "        for q0 in []:\n            r = minimize(lambda q: -sign * mode(q)", "test_ta8_union_of_branches_and_refusals or test_ta8_branch_a"),
    ("폭 측정기: 격자 프로파일 갈래를 뺌", "c2_width.py", 'lo, hi = min(a["min"], b["min"]), max(a["max"], b["max"])', 'lo, hi = a["min"], a["max"]', "test_ta8_union_takes_the_wider_end"),
    ("다중 시작: warm 표지를 무시", "c2_width.py", 'if any(r["warm"] for r in rows):', "if False:", "test_ta6_warm_start_is_refused"),
    ("다중 시작: 퍼짐 문턱을 0.05 로 고정", "c2_width.py", "if n_near >= 2 and s_near > spread_tol:", "if n_near >= 2 and s_near > 0.05:", "test_ta6_near_window_is_one_chi2_unit_and_tol_scales_with_m"),
    ("판정: 묶음이 미완이어도 규칙을 통과로 적음", "c2b_judge.py", '"pass": (not bad and bool(ids)) if v["complete"] else None}', '"pass": not bad and bool(ids)}', "test_tb7_missing_or_duplicate_rows_give_no_verdict"),
    ("판정: 잡음 0 줄을 실현으로 셈", "c2b_judge.py", 'real = [r for r in rows if r["r"] is not None]', "real = list(rows)", "test_tb7_noise_free_row_does_not_count"),
    ("판정: 규칙 ③ 을 문장 조건에서 뺌", "c2b_judge.py", 'for i in (1, 2, 3)) and v["identity"]["pass"]', 'for i in (1, 2)) and v["identity"]["pass"]', "test_tb7_one_failing_realization"),
    ("O-pOCV: Li 소진점에서 자르지 않음", "c2b_pocv.py", "end = min(end, float(cut))", "end = end", "test_tb8_pocv_data_from_run_and_truncation"),
]


def main():
    tmp, out = Path(sys.argv[1]), Path(sys.argv[2])
    pick = [int(x) for x in sys.argv[3:]] or list(range(len(M)))
    res = []
    for i in pick:
        name, f, a, b, test = M[i]
        d = tmp / f"m{i:02d}" / "c2_20261224"
        shutil.rmtree(d.parent, ignore_errors=True)
        d.mkdir(parents=True)
        os.symlink(HERE.parent / "c1_20261124", d.parent / "c1_20261124")
        for n in ("c2_width.py", "c2b_ocv.py", "c2b_judge.py", "c2b_pocv.py", "test_c2.py"):
            shutil.copy(HERE / n, d / n)
        s = (d / f).read_text(encoding="utf-8")
        if s.count(a) != 1:
            res.append({"i": i, "name": name, "status": f"원문이 {s.count(a)} 번 나온다 — 변이 안 됨"})
            continue
        (d / f).write_text(s.replace(a, b), encoding="utf-8")
        r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "-k", test, str(d / "test_c2.py")],
                           capture_output=True, text=True, cwd=d)
        last = [x for x in r.stdout.strip().splitlines() if x][-1:]
        st = "잡힘" if r.returncode == 1 and "failed" in last[0] else f"못 잡음 (rc {r.returncode})"
        res.append({"i": i, "name": name, "file": f, "test": test, "status": st, "tail": last[0] if last else ""})
        print(i, st, name, last, flush=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    sys.exit(0 if all(x["status"] == "잡힘" for x in res) else 1)


if __name__ == "__main__":
    main()
