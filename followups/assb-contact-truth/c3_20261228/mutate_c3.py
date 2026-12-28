"""변이 감사 — 구현을 한 곳씩 틀리게 바꾸고 시험이 실패하는지 본다 (원본은 고치지 않는다). 사용: mutate_c3.py <a|b> <임시 폴더> <결과 json>
a = 장부 · 판정기 (test_c3.py) · b = 모형 · 절차 (test_c3_model.py · 목록은 mutants_b.py)"""
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
LG, JD = "c3_ledger.py", "c3_judge.py"
A = [  # (파일, 이름, 원문, 바꾼 글)  — * 는 설계서 §5 가 적은 변이
    (LG, "* D 부호 뒤집기", "float(U(x_mix(qb, xc, ret)) - U(xc)) if ret", "float(U(xc) - U(x_mix(qb, xc, ret))) if ret"),
    (LG, "* x_top 과 x0 바꾸기 (거꾸로 풀기)", "r * (xm - XT)) / W", "r * (xm - X0)) / W"),
    (LG, "* x_top 과 x0 바꾸기 (등록점)", 'XT, X0 = float(REG["x_top"]), float(REG["x0_assembled"])', 'X0, XT = float(REG["x_top"]), float(REG["x0_assembled"])'),
    (LG, "* 신품 증가분을 안 빼기", 'rp = d["r"] - d["r0"][:, None] if sub else d["r"]', 'rp = d["r"]'),
    (LG, "* L4 에서 '줄지 않는다' 빼기", "for i in range(k):", "for i in range(0):"),
    (LG, "* rho_lo 의 1 상한 빼기", "rho > 1 + 1e-9", "rho > np.inf"),
    (LG, "* 남은 용량의 접근 바꾸기", "return sum(r * (s - XT) for r, s in ret) / W", "return sum(r * (X0 - s) for r, s in ret) / W"),
    (LG, "* 유한 Li 의 min 빼기", "return min(q, q + uc - lam) if finite else q", "return q"),
    (LG, "* 여유판에서 셀 사이 흩어짐 빼기 (r')", "4 * s_Q ** 2 + 2 * s_cell ** 2", "4 * s_Q ** 2"),
    (LG, "* 여유판에서 셀 사이 흩어짐 빼기 (두 셀의 차)", "np.sqrt(s_Q ** 2 + s_cell ** 2)", "np.sqrt(s_Q ** 2)"),
    (LG, "여유판을 쓰지 않음", 'sm, sr, sd = (2 * s["m"], 2 * s["r"], 2 * s["d"]) if s else (0.0, 0.0, 0.0)', "sm, sr, sd = (0.0, 0.0, 0.0)"),
    (LG, "0 인 몫도 흩어지게", 'np.where(v > 0, np.maximum(v + c["s_cell"] * zz, 0.0), 0.0)', 'np.maximum(v + c["s_cell"] * zz, 0.0)'),
    (LG, "음수를 자르지 않음", 'np.where(v > 0, np.maximum(v + c["s_cell"] * zz, 0.0), 0.0)', 'np.where(v > 0, v + c["s_cell"] * zz, 0.0)'),
    (LG, "누르기 전 오차를 함께 쓰지 않음", '* ua + post - pre, "r0"', '* ua + post - new, "r0"'),
    (LG, "손실 차가 작은 짝도 씀", "ok = dm > TINY", "ok = dm > 0"),
    (LG, "손실이 0 인 셀의 비율도 씀", "ok = m[..., k] > TINY", "ok = m[..., k] > 0"),
    (LG, "늦은 계단을 첫 계단으로", "(N >= 0.5).astype(float)", "(N >= 0.0).astype(float)"),
    (LG, "떨어지는 rho_a 를 일정하게", "0.5 - 0.1 * N", "0.5 - 0.0 * N"),
    (LG, "한 묶음을 평균으로 판정", "max(r[k] for r in rows)", "sum(r[k] for r in rows) / len(rows)"),
    (LG, "거짓 안심을 보지 않음", 'v["false_death"] <= LIMIT and v["false_comfort"] <= LIMIT', 'v["false_death"] <= LIMIT'),
    (LG, "거짓 죽음을 보지 않음", 'v["false_death"] <= LIMIT and v["false_comfort"] <= LIMIT', 'v["false_comfort"] <= LIMIT'),
    (LG, "'모순' 문장에 H2 를 안 봄", 'max(v["H1"]["contradiction"], v["H2"]["contradiction"])', 'v["H1"]["contradiction"]'),
    (LG, "다시 붙어도 본체 조성을 안 바꿈", 'out["x"] = x_mix(s["q"], s["x"], [(ra, s["sa"]), (rc, s["sc"])])', 'out["x"] = s["x"]'),
    (LG, "H3 에서도 신품 몫을 뺌", 'rule_l4(d["m"], d["r"], raw)', 'rule_l4(d["m"], rp, raw)'),
    (LG, "모순인 뽑기도 구간으로 셈", "ok = ~contra", "ok = np.ones_like(contra)"),
    (LG, "비의 음수 처리를 뺌", "pos = rho > 0", "pos = rho > -np.inf"),
    (JD, "* 두 접근의 규칙 바꾸기", 'SIGN = {"chg": 1, "dis": -1}', 'SIGN = {"chg": -1, "dis": 1}'),
    (JD, "* 이름 붙이기의 방향 뒤집기", "SIGN[app] * (xc - x_hold) >= 0", "SIGN[app] * (xc - x_hold) <= 0"),
    (JD, "* 어긋남 δ 빠뜨리기 (문턱)", 'return 5 * sigma(nz, t2) + NOISE[nz]["delta"]', "return 5 * sigma(nz, t2)"),
    (JD, "* 어긋남 δ 빠뜨리기 (관측)", 'return D + push * NOISE[nz]["delta"] + sigma(nz, t2) * z[0]', "return D + sigma(nz, t2) * z[0]"),
    (JD, "* '보류' 빼기", "hold = over & (need > np.maximum(G + q_crit(nz), HOLD * G))", "hold = over & False"),
    (JD, "* '보류' 의 1.3 배 빼기", "np.maximum(G + q_crit(nz), HOLD * G)", "G + q_crit(nz)"),
    (JD, "'보류' 의 용량 문턱 빼기", "np.maximum(G + q_crit(nz), HOLD * G)", "HOLD * G"),
    (JD, "* 표류에 t2 안 곱하기", 'NOISE[nz]["drift"] * t2', 'NOISE[nz]["drift"]'),
    (JD, "* r_D 에서 x_top 과 x0 바꾸기", "np.where(dv > 0, xm - L.XT, L.X0 - xm)", "np.where(dv > 0, L.X0 - xm, xm - L.XT)"),
    (JD, "* 이어져 있던 truth 를 이름으로 봐주기 (판정)", 'slow = [r for r in sel if r["group"] in ("N2", "N3")]', 'slow = [r for r in sel if r["group"] in ("N2", "N3") and not (r["xhold"] is not None and lagged(app, r["xhold"], r["xc"]))]'),
    (JD, "* 이어져 있던 truth 를 이름으로 봐주기 (참 · 거짓)", 'return any(s * (row["xc"] - comp) > 0 for r, comp in row["ret"] if r > 0)', 'return any(s * (row["xc"] - comp) > 0 for r, comp in row["ret"] if r > 0) or (row["xhold"] is not None and lagged(row["app"], row["xhold"], row["xc"]))'),
    (JD, "* r_P 대신 걸린 첫 값", "            break\n", "            return v\n"),
    (JD, "사이에 걸린 값을 지나침", "            break\n", "            continue\n"),
    (JD, "* 빠진 truth 를 통과로 치기", 'if out["missing"]:', "if False:"),
    (JD, "어긋남을 늘 주장 반대쪽으로", "(-1 if claim_is_true(row) else 1)", "-1"),
    (JD, "실제 x_c 대신 이름표", 's * (row["xc"] - comp) > 0', 's * (L.XC[row["soc"]] - comp) > 0'),
    (JD, "2 단에서 한 부호만 봄", "for p in (1, -1))", "for p in (1,))"),
    (JD, "2 h 표가 10 h 의 D 를 읽음", 'return row["D2"] if t2 == 2 else row["D10"]', 'return row["D10"]'),
    (JD, "f_r 0.1 을 검출 한계에 넣음", 'r["group"] == "G1" and r["fr"] == 1.0 and claim_is_true(r)', 'r["group"] == "G1" and claim_is_true(r)'),
    (JD, "t1 을 섞음", '(r["app"], r["soc"], r["t1"]) == (app, soc, t1)', '(r["app"], r["soc"]) == (app, soc)'),
    (JD, "검출 확률을 큰 몫에서 안 봄", "last_pass({r: p >= DETECT for r, p in det.items()}, sorted(det, reverse=True))", "min((r for r, p in det.items() if p >= DETECT), default=None)"),
    (JD, "σ_s 에서 δ 빼기", 'sv = math.hypot(sigma(nz, t2), NOISE[nz]["delta"])', "sv = sigma(nz, t2)"),
    (JD, "읽은 몫 0.04 조건 빼기", ' & (g >= R4)', ""),
    (JD, "'읽힌다' 에서 r_P 를 안 봄", 'and last["rw"] >= R_MAX ', ""),
    (JD, "3 단이 (ㄱ) 만 봄", 'rung3 = not fail and last["rw"] is not None and last["fw"] is not None', "rung3 = not fail"),
    (JD, "N3 를 빼고 r_P 를 정함", 'if r["group"] in ("N2", "N3")]', 'if r["group"] in ("N2",)]'),
    (JD, "반대쪽 조성을 (ㄱ) 에서 뺌", ' or (r["group"][0] == "G" and not claim_is_true(r))', ""),
    (JD, "보류를 문턱 아래에도 붙임", "hold = over & (need", "hold = (need"),
    # 아래 여섯은 첫 판정 뒤에 더했다 (run/82–85). 첫째가 첫 판정의 결함 그대로다 — 그때의 목록에는 4 단이 어긋남을 넣는 쪽에 손대는 변이가 없었다.
    (JD, "담는 비율을 검출에 불리한 쪽만 봄 (첫 판정의 결함)", 'for side in ("반대쪽", "주장 쪽")) if c]', 'for side in ("반대쪽",)) if c]'),
    (JD, "담는 비율을 주장 쪽만 봄", 'for side in ("반대쪽", "주장 쪽")) if c]', 'for side in ("주장 쪽",)) if c]'),
    (JD, "담는 비율을 두 쪽 가운데 높은 쪽으로", "return min(both, key", "return max(both, key"),
    (JD, "4 단에서 어긋남의 부호를 거꾸로", '(1 if side == "주장 쪽" else -1)', '(-1 if side == "주장 쪽" else 1)'),
    (JD, "4 단을 평균으로 판정", "min(seen) >= COVER", "sum(seen) / len(seen) >= COVER"),
    (JD, "뽑기 5 % 조건 빼기", "if use.sum() < 0.05 * n:", "if use.sum() < 1:"),
]


def one(job):
    i, (fn, name, a, b), tmp, test, files, sel = job
    src = (HERE / fn).read_text(encoding="utf-8")
    if src.count(a) != 1:
        return {"i": i, "file": fn, "name": name, "status": f"원문이 {src.count(a)} 번 나온다 — 변이 안 됨", "tail": ""}
    root = tmp / f"m{i:02d}"
    shutil.rmtree(root, ignore_errors=True)
    d = root / HERE.name
    d.mkdir(parents=True)
    for x in ("c1_20261124", "c2_20261224"):
        os.symlink(HERE.parent / x, root / x)
    for f in files:
        shutil.copy(HERE / f, d)
    (d / fn).write_text(src.replace(a, b), encoding="utf-8")
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", *(["-k", sel[fn]] if fn in sel else []), str(d / test)], capture_output=True, text=True, cwd=d)
    tail = ([x for x in r.stdout.strip().splitlines() if x] or [""])[-1]
    first = next((x.split("::")[-1][:90] for x in r.stdout.splitlines() if x.startswith("FAILED")), "")
    ok = r.returncode == 1 and "failed" in tail and "error" not in tail
    shutil.rmtree(root, ignore_errors=True)
    return {"i": i, "file": fn, "name": name, "status": "잡힘" if ok else f"못 잡음 (rc {r.returncode})", "tail": tail, "first": first}


def main() -> int:
    which, tmp, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    if which == "a":
        M, test, files, sel = A, "test_c3.py", ["test_c3.py", LG, JD], {}
    elif which == "b":
        import mutants_b
        M, test, files, sel = mutants_b.B, "test_c3_model.py", mutants_b.FILES, {}
    else:
        import mutants_c
        M, test, files, sel = mutants_c.C, "test_c3_runs.py", mutants_c.FILES, mutants_c.K
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(one, [(i, m, tmp, test, files, sel) for i, m in enumerate(M)]))
    for r in res:
        print(r["i"], r["status"], r["file"], r["name"], "|", r["tail"], "|", r.get("first", ""), flush=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    n = sum(r["status"] == "잡힘" for r in res)
    print(f"변이 {len(res)} 개 가운데 {n} 개 잡힘")
    return 0 if n == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
