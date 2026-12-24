"""C2a 변이 감사 — 모듈을 임시 폴더에 복사해 한 곳씩 일부러 틀리게 바꾸고, 지정한 시험이 실패하는지 본다 (원본은 고치지 않는다).
사용: python -B mutate_c2a.py <임시 폴더> <결과 json> [--jobs N] [번호 …] · 종료 코드 0 = 모두 잡힘."""
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = ("c2_knobs.py", "c2a_nodes.py", "c2a_fit.py", "c2a_judge.py", "test_c2a.py")
M = [  # (이름, 파일, 원문, 바꾼 글, 잡아야 할 시험)
    ("면적 몫의 c_dl 배수를 빠뜨림", "c2_knobs.py", 'd["c_dl"] = base["c_dl"] * 2.0 ** (beta * u)', 'd["c_dl"] = base["c_dl"]', "test_ta1"),
    ("k0 배수에 곱 P 가 아니라 j0 몫만 씀", "c2_knobs.py", 'd["k0"] = base["k0"] * 2.0 ** w', 'd["k0"] = base["k0"] * 2.0 ** (w - u)', "test_ta1"),
    ("M1 의 β 를 1 로", "c2_knobs.py", "M1_BETA = 0.5", "M1_BETA = 1.0", "test_ta1_truths_and_misfit_truths"),
    ("잡음 열쇠에서 실현 번호를 빠뜨림", "c2_knobs.py", '|sv{sigma:g}|m{m}"', '|sv{sigma:g}"', "test_ta7_noise_key_and_seed_rule"),
    ("스플라인 u 쪽 끝 조건을 natural 로", "c2a_nodes.py", 'CubicSpline(self.u, np.eye(self.u.size), bc_type="not-a-knot")', 'CubicSpline(self.u, np.eye(self.u.size), bc_type="natural")', "test_ta2_cubic_polynomials_are_exact_and_derivatives_match"),
    ("스플라인 w 쪽 끝 조건을 natural 로", "c2a_nodes.py", 'CubicSpline(self.w, np.eye(self.w.size), bc_type="not-a-knot")', 'CubicSpline(self.w, np.eye(self.w.size), bc_type="natural")', "test_ta2_cubic_polynomials_are_exact_and_derivatives_match"),
    ("가중치의 w 미분 차수에 u 차수를 씀", "c2a_nodes.py", "np.atleast_2d(self.bw(np.atleast_1d(w), dw))", "np.atleast_2d(self.bw(np.atleast_1d(w), du))", "test_ta2"),
    ("기준 마디의 자리를 한 줄 앞으로", "c2a_nodes.py", "+ int(np.flatnonzero(self.w == -1.0)[0])", "+ 0", "test_ta2_weights_reproduce_nodes_and_sum_to_one"),
    ("Li 수지 문턱을 열 배로", "c2a_nodes.py", "np.all(np.asarray(li) <= LI_LIMIT)", "np.all(np.asarray(li) <= 10 * LI_LIMIT)", "test_li_rule_stops_at_the_first_bad_bundle"),
    ("해법 실패 비율의 부등호 (초과 → 이상)", "c2a_nodes.py", "n_fail > FAIL_FRAC * planned", "n_fail >= FAIL_FRAC * planned", "test_failure_fraction_rule_and_failures_are_recorded"),
    ("이미 푼 묶음을 다시 풂", "c2a_nodes.py", "if dst.exists():", "if False:", "test_solve_list_writes_each_bundle_and_skips_done"),
    ("대체 뒤 확인점을 옮기지 않음", "c2a_nodes.py", '"u": NEW_U, "w": NEW_W', '"u": CHECK_U, "w": NEW_W', "test_checkpoints_are_never_nodes"),
    ("벽시계 상한을 보지 않음", "c2a_nodes.py", "if budget_left() < TIME_MIN or disk_free(out) < DISK_MIN:", "if disk_free(out) < DISK_MIN:", "test_wallclock_and_disk_stop_before_the_next_bundle"),
    # ---- 적합 (c2a_fit.py)
    ("ΔR0 회귀자의 부호", "c2a_fit.py", "cols = [-i_t, np.ones_like(i_t)]", "cols = [i_t, np.ones_like(i_t)]", "test_ta3_nuisance_estimates_have_the_right_sign_and_size"),
    ("전류 회귀자가 휴지에도 켜짐", "c2a_fit.py", "np.zeros(ir.size)])", "np.full(ir.size, float(I))])", "test_sampling_matches_c1_and_current_regressor"),
    ("군더더기 사영을 Gram 을 만든 뒤에", "c2a_fit.py", "        self.Q, self.R = np.linalg.qr(self.D)\n",
     "        G, H = self._raw.T @ self._raw, self._raw.T @ self.Qx\n        lam, vec = np.linalg.eigh(G - H @ H.T)\n        s = np.sqrt(np.maximum(lam, 1e-300))\n        self.Q, self.R = self.D @ (vec / s), (vec * s).T\n",
     "test_projection_comes_before_the_gram"),
    ("군더더기 사영을 마디에서 빠뜨림", "c2a_fit.py", "self.D = self._project(self._raw)", "self.D = self._raw", "test_ta3_reduced_chi2_equals_direct"),
    ("구간 끝을 한 칸 밖 격자점으로", "c2a_fit.py", "            r[2][r[3]] = float(v)\n", "            r[2][r[3]] = float(r[6])\n", "test_ta4 or test_batched"),
    ("다듬은 최소를 구간 계산에 넣지 않음 (한 칸보다 좁은 구간)", "c2a_fit.py", "    xs, fs = _augment(S_GRID, vS, kS, xS, fS)\n", "    xs, fs = [S_GRID] * n, list(vS)\n", "test_interval_lying_between"),
    ("한 칸 안에서 골이 바뀔 때 한 점에서만 출발 (규칙 고정 2c 의 고침을 되돌림)", "c2a_fit.py", "        for b0 in ends if m.size else ():\n", "        for b0 in ():\n", "test_minimum_is_found_when_the_inner_valley"),
    ("골이 바뀔 때 한쪽 이웃에서만 출발", "c2a_fit.py", "        ends = np.clip(bs[k, i], lo, hi), np.clip(bs[k, i + 1], lo, hi)\n", "        ends = (np.clip(bs[k, i], lo, hi),)\n", "test_minimum_is_found_when_the_inner_valley"),
    ("Λ_K ↔ Λ_A 뒤바뀜", "c2a_fit.py", '"lam_K": vS[:, 200] - f0, "lam_A": vS[:, 400] - f0', '"lam_K": vS[:, 400] - f0, "lam_A": vS[:, 200] - f0', "test_batched"),
    ("s 축에서 w 범위 자르기를 빠뜨림 (s > 0)", "c2a_fit.py", "        lo[p] = np.maximum(W_LO, U_LO / s[p])\n", "        lo[p] = W_LO\n", "test_batched"),
    ("s 축에서 w 범위 자르기를 빠뜨림 (s < 0)", "c2a_fit.py", "        lo[n] = np.maximum(W_LO, U_HI / s[n])\n", "        lo[n] = W_LO\n", "test_batched"),
    ("w 끝 닿음의 문턱을 3.84 로", "c2a_fit.py", "<= chi2_min + CHI2", "<= chi2_min + CHI1", "test_touch_uses_the_two_dimensional_threshold"),
    ("구간의 문턱 3.84 ↔ 5.99", "c2a_fit.py", "thr = np.column_stack([f0 + CHI1, f0 + CHI2,", "thr = np.column_stack([f0 + CHI2, f0 + CHI1,", "test_batched"),
    ("덮음률의 부등호", "c2a_fit.py", '"cover": ct - f0 <= CHI1', '"cover": ct - f0 > CHI1', "test_one_percent_set_and_coverage_flag"),
    ("χ²_min 을 격자점에서만 찾음", "c2a_fit.py", "    for _ in range(44):\n        left = fb < fc", "    for _ in range(0):\n        left = fb < fc", "test_batched"),
    ("안 변수의 다듬기를 뺌 (격자 최소 그대로)", "c2a_fit.py", "    for _ in range(90):\n        x = b[act]", "    for _ in range(1):\n        x = b[act]", "test_batched"),
    ("안 변수의 2 차 도함수에서 섞인 항을 빠뜨림 (수렴이 느려질 뿐 — n_bad 로 드러나야)", "c2a_fit.py", "        b0, b1, b2 = B(u), B(u, 1) * du[:, None], B(u, 2) * (du * du)[:, None]\n",
     "        b0, b1, b2 = B(u), B(u, 1) * 0.5 * du[:, None], B(u, 2) * (du * du)[:, None]\n", "test_batched"),
    ("J 의 1 % 를 χ² 의 1 % 로", "c2a_fit.py", "(1.0 + J_TOL) ** 2 - off", "(1.0 + 0.2 * J_TOL) ** 2 - off", "test_one_percent_set_and_coverage_flag"),
    ("잡음 seed 에 σ_V 를 넣지 않음", "c2a_fit.py", "Y.append(ob.noisy(v_obs, s, K.noise_seed(truth, cell, dt, s, m)))", "Y.append(ob.noisy(v_obs, s, K.noise_seed(truth, cell, dt, K.SIGS[0], m)))", "test_ta7_data_block"),
    ("다중 시작의 좌표를 s 대신 u 로", "c2a_fit.py", '"coord": [float(r.x[0] / r.x[1])]', '"coord": [float(r.x[0])]', "test_multistart_records"),
    ("다중 시작을 상자 가운데에서 시작", "c2a_fit.py", "r = minimize(f, x0, method=", "r = minimize(f, 0.5 * (BOX_LO + BOX_HI), method=", "test_multistart_records"),
    ("도달 판정에서 χ² 조건을 빠뜨림", "c2a_fit.py", "return bool(abs(s_nm - s_prof) <= REACH + 1e-9 and chi_nm - chi_prof <= REACH + 1e-9)", "return bool(abs(s_nm - s_prof) <= REACH + 1e-9)", "test_ta6_classes_use_spread_in_s"),
    ("CRB 의 델타법에서 w 몫을 빠뜨림", "c2a_fit.py", "g = np.array([1.0 / w, -u / w ** 2])", "g = np.array([1.0 / w, 0.0])", "test_crb"),
    ("S10 의 오차를 1 mV 기준으로", "c2a_fit.py", '"err": float(e @ e) / 1e-8', '"err": float(e @ e) / 1e-6', "test_s10"),
    ("②(b)′ 의 z 에서 K 선을 u = −1 로", "c2a_fit.py", "np.array([at(0.0, w) for w in ws])", "np.array([at(-1.0, w) for w in ws])", "test_z_from_five_nodes"),
    ("마디를 기저의 차례와 다르게 읽음", "c2a_fit.py", "    for u in B.u:\n        for w in B.w:\n", "    for u in B.u:\n        for w in B.w[::-1]:\n", "test_group_loader or test_task_shapes"),
    ("두 갈래 폭을 섞인 실현과 맞댐", "c2a_fit.py", '"lo": prof["lo"][i, s, jp, m], "hi": prof["hi"][i, s, jp, m]}', '"lo": prof["lo"][i, 0, jp, m], "hi": prof["hi"][i, 0, jp, m]}', "test_multistart_task_and_two_way_rows"),
    ("오적합 truth 의 잡음 열쇠에 본 truth 이름을 씀", "c2a_fit.py", 'truths=("M2", "M1"))', 'truths=("M1", "M2"))', "test_misfit_task"),
    # ---- 판정 (c2a_judge.py)
    ("분리 18 → 17", "c2a_judge.py", "NEED = 18 ", "NEED = 17 ", "test_ta5_separation_needs_eighteen_of_twenty"),
    ("표지 칸을 '분리' 로 셈", "c2a_judge.py", "    if sep and not label:\n", "    if sep:\n", "test_product_not_visible_label"),
    ("'곱도 안 보임' 을 셋부터", "c2a_judge.py", "TOUCH_FRAC, TOUCH_N = 0.05, 2 ", "TOUCH_FRAC, TOUCH_N = 0.05, 3 ", "test_product_not_visible_label"),
    ("'곱도 안 보임' 을 하나부터", "c2a_judge.py", "TOUCH_FRAC, TOUCH_N = 0.05, 2 ", "TOUCH_FRAC, TOUCH_N = 0.05, 1 ", "test_product_not_visible_label"),
    ("N0 에도 표지를 닮", "c2a_judge.py", 'label = panel != "N0" and int', "label = int", "test_product_not_visible_label"),
    ("섞인 truth 를 한쪽만 배제해도 분리로", "c2a_judge.py", '"s0.5": xk & xa,', '"s0.5": xk | xa,', "test_ta5_separation_needs_eighteen_of_twenty"),
    ("비분리에 평균을 씀", "c2a_judge.py", "float(np.median(w_s))", "float(np.mean(w_s))", "test_ta5_non_separation_uses_the_median_width"),
    ("N0 의 5 % 부등호 (초과 → 이상)", "c2a_judge.py", "t.sum() > TOUCH_FRAC * t.size", "t.sum() >= TOUCH_FRAC * t.size", "test_rule5_n0_pools_all_realizations"),
    ("44 → 43 칸", "c2a_judge.py", "CELLS_NEED = 44 ", "CELLS_NEED = 43 ", "test_general_sentence_boundary_and_pure_needs_both"),
    ("순수 문장에 한쪽 truth 만 요구", "c2a_judge.py", 'enough(n_sep["s0"]) and enough(n_sep["s1"])', 'enough(n_sep["s0"]) or enough(n_sep["s1"])', "test_general_sentence_boundary_and_pure_needs_both"),
    ("덮음률 표지의 부등호", "c2a_judge.py", "return not c >= COV_MIN", "return not c > COV_MIN", "test_coverage_flag_boundary_and_which_truths_count"),
    ("②(a) 에서 자리를 묻지 않음", "c2a_judge.py", "    if (dt, sigma) == FINEST:\n        ok = ok and", "    if False:\n        ok = ok and", "test_rule2a"),
    ("②(a) 에서 자리를 모든 Δt 에서 물음", "c2a_judge.py", "    if (dt, sigma) == FINEST:\n        ok = ok and", "    if True:\n        ok = ok and", "test_rule2a"),
    ("②(b)′ 15 → 14", "c2a_judge.py", "Z_MIN, OPP_NEED = 5.0, 15 ", "Z_MIN, OPP_NEED = 5.0, 14 ", "test_rule2b_counts"),
    ("②(b)′ 를 한쪽 truth 로만 봄", "c2a_judge.py", "(n1 >= OPP_NEED and n0 >= OPP_NEED)", "(n1 >= OPP_NEED)", "test_rule2b_counts"),
    ("S11 에서 Λ_K 뒤집힘을 보지 않음", "c2a_judge.py", "and not (fk or fa)}", "and not fa}", "test_s11_comparison_function"),
    ("S11 의 치우침을 부호 있는 값으로", "c2a_judge.py", "bool(abs(bias) <= S11_BIAS * (1 + 1e-9))", "bool(bias <= S11_BIAS * (1 + 1e-9))", "test_s11_comparison_function"),
    ("격자 몫을 제 Δt 에만 닮", "c2a_judge.py", '((r["dt"], r["sigma"]) == FINEST and r["grid_share"])', '((r["dt"], r["sigma"]) == FINEST == (dt, sigma) and r["grid_share"])', "test_conditions_attach"),
    ("S10′ 의 방향을 뒤바꿈", "c2a_judge.py", '("u" if any(r["w"] == -1.0 for r in bad) else "") + ("w" if any(r["w"] != -1.0 for r in bad) else "")', '("u" if any(r["w"] != -1.0 for r in bad) else "") + ("w" if any(r["w"] == -1.0 for r in bad) else "")', "test_s10"),
    ("표에서 판의 축을 고정", "c2a_judge.py", "x = {f: A[f][i, p, d, t, s, j] for f in F.FIELDS}", "x = {f: A[f][i, p, d, t, s, 0] for f in F.FIELDS}", "test_final_tables_keep_the_axis_order"),
    ("표에서 truth 와 σ 의 차례를 바꿈", "c2a_judge.py", "x = {f: A[f][i, p, d, t, s, j] for f in F.FIELDS}", "x = {f: A[f][i, p, d, (t + 1) % 4, s, j] for f in F.FIELDS}", "test_final_tables_keep_the_axis_order"),
    ("중단이 걸려도 문장을 냄", "c2a_judge.py", 'out["sentences"] = [] if out["stops"] else sents', 'out["sentences"] = sents', "test_final_stop_withholds_sentences"),
    ("구간 보정 이상을 문장에 달지 않음", "c2a_judge.py", "                        if calibration_flag(kind, cov):\n", "                        if False:\n", "test_final_sentences_labels_and_conditions"),
    ("두 갈래 폭이 좁게 나와도 통과", "c2a_judge.py", "return bool(0.9 * w_profile - 1e-9 <= w_two_way <= w_profile + 1e-3 + 1e-9)", "return bool(w_two_way <= w_profile + 1e-3 + 1e-9)", "test_cross_table_counts_pairs_and_width_comparison"),
    ("S10′ 뒤의 실패를 또 대체로 보냄", "c2a_judge.py", 'return 0 if ok else (10 if a.grid == "std" else 3)', "return 0 if ok else 10", "test_s10_step"),
    ("S11 의 판정을 두께판 (b) 으로", "c2a_judge.py", 'judged = [r for r in rows if r["variant"] == "a" and', 'judged = [r for r in rows if r["variant"] == "b" and', "test_s11_step"),
    ("S11 에서 표준 자료 대신 정밀 자료끼리 비교", "c2a_judge.py", 's11_compare(K.s_true(t), R[(f"std/{t}", pn, sg)]', 's11_compare(K.s_true(t), R[(f"{v}/{t}", pn, sg)]', "test_s11_step"),
    ("②(a) 가 어긋나도 통과 코드", "c2a_judge.py", '가운데 어긋남 {len(bad)}", flush=True)\n    return 0 if not bad else 3\n\n\ndef gather', '가운데 어긋남 {len(bad)}", flush=True)\n    return 0\n\n\ndef gather', "test_rule2a_step"),
]


def one(i: int, tmp: Path) -> dict:
    name, f, a, b, test = M[i]
    d = tmp / f"m{i:02d}" / "c2a_20261224"
    shutil.rmtree(d.parent, ignore_errors=True)
    d.mkdir(parents=True)
    for x in ("c1_20261124", "c2_20261224"):
        os.symlink(HERE.parent / x, d.parent / x)
    for n in FILES:
        if (HERE / n).exists():
            shutil.copy(HERE / n, d / n)
    s = (d / f).read_text(encoding="utf-8")
    if s.count(a) != 1:
        return {"i": i, "name": name, "file": f, "test": test, "status": f"원문이 {s.count(a)} 번 나온다 — 변이 안 됨", "tail": ""}
    (d / f).write_text(s.replace(a, b), encoding="utf-8")
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "-k", test, str(d / "test_c2a.py")],
                       capture_output=True, text=True, cwd=d)
    last = ([x for x in r.stdout.strip().splitlines() if x] or [""])[-1]
    ok = r.returncode == 1 and "failed" in last and "error" not in last
    shutil.rmtree(d.parent, ignore_errors=True)
    return {"i": i, "name": name, "file": f, "test": test, "status": "잡힘" if ok else f"못 잡음 (rc {r.returncode})", "tail": last}


def main() -> int:
    args = sys.argv[1:]
    jobs = 1
    if "--jobs" in args:
        k = args.index("--jobs")
        jobs = int(args[k + 1])
        del args[k:k + 2]
    tmp, out = Path(args[0]), Path(args[1])
    pick = [int(x) for x in args[2:]] or list(range(len(M)))
    with ThreadPoolExecutor(jobs) as ex:
        res = list(ex.map(lambda i: one(i, tmp), pick))
    for r in res:
        print(r["i"], r["status"], r["name"], "|", r["tail"], flush=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    n = sum(r["status"] == "잡힘" for r in res)
    print(f"변이 {len(res)} 개 가운데 {n} 개 잡힘")
    return 0 if n == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
