"""주 세션 — 결과 검토 두 창 (REIL-C4ENV-REBUILD-RESULT) 이 든 수와 자리를 저장소의 기록에서 다시 세고, 정정 기록 초안의 인용이 원문과 같은지 본다.
usage: python3 -I check_review_points.py <저장소 폴더>
읽기만: 저장소의 파일과 git 객체. 재구축 환경 (SP0) · 네트워크 · 검토자 파일의 실행 0. 어긋나면 BAD 를 찍고 rc 1."""
import csv, hashlib, io, json, re, subprocess, sys
from pathlib import Path
ROOT = Path(sys.argv[1]); B = ROOT / "bms-balancing"
E2, E2A, NE, NS = (B / x for x in ("evidence/reil_c4_env_rebuild_20261215", "evidence/reil_c4_env_rebuild_20261215_after", "evidence/reil_c4_env_20261124", "reil_c6_rebuild_20261124"))
PRE = B / "evidence/reil_c4_env_rebuild_preapproval_20261223"; REP = B / "docs/REIL_C4_ENV_REBUILD_RESULT_20261223.md"; COR = B / "docs/REIL_C4_ENV_REBUILD_RESULT_CORRECTION_20261223.md"
LED = B / "docs/REIL_PREREQUISITES_STATUS_20261004.md"; BIND = B / "docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md"; V1 = B / "docs/REIL_C4_ENV_REBUILD_REQUEST_v1_20261215.md"
TARGET = "a2acdba5f128d922ad7031bdced1eeeec151c316"; bad = []
sha = lambda b: hashlib.sha256(b).hexdigest()
js = lambda p: json.loads(p.read_text(encoding="utf-8"))
rd = lambda p: p.read_text(encoding="utf-8")
def git(*a): return subprocess.run(["git", "--no-replace-objects", "-C", str(ROOT), "--no-optional-locks", *a], capture_output=True, check=True).stdout
def ck(name, ok, info=""):
    print(("OK  " if ok else "BAD ") + name + (f" — {info}" if info != "" else "")); bad.extend([] if ok else [name])

print("== 1. 설치 파일의 행 ([C] CI-IF1)")
rows, per = {}, {}
for d, area in (("09_records", "과학"), ("09_test_tool_records", "시험")):
    files = sorted((E2 / d).iterdir()); ck(f"{area} RECORD 원문 = 11 월 원문", [f.read_bytes() for f in files] == [(NE / d / f.name).read_bytes() for f in files] and len(files) == len(list((NE / d).iterdir())), len(files))
    for f in files:
        for r in csv.reader(io.StringIO(rd(f))):
            k = "해시" if r[1] else ("pyc" if r[0].endswith(".pyc") else "그 밖"); per[(area, k)] = per.get((area, k), 0) + 1
            if r[1]: rows.setdefault((area, r[0]), []).append((f.name, r[1], int(r[2])))
dup = {k: v for k, v in rows.items() if len(v) > 1}; n = sum(map(len, rows.values())); size = sum(x[2] for v in rows.values() for x in v)
ck("해시 있는 행 7,657 (과학 7,188 · 시험 469)", (n, per[("과학", "해시")], per[("시험", "해시")]) == (7657, 7188, 469)); ck("해시 없는 .pyc 5,707 · 자기 RECORD 34", (sum(v for k, v in per.items() if k[1] == "pyc"), sum(v for k, v in per.items() if k[1] == "그 밖")) == (5707, 34))
ck("고유 경로 7,656 · 두 번 나오는 경로는 하나", len(rows) == 7656 and list(dup) == [("과학", "../../../LICENSE")], dup)
own, col = js(E2 / "09a_records.json"), None
for d in own["dists"].values():
    for c in d.get("explained_collisions", []): ck("설명된 겹침은 하나뿐", col is None); col = c
v = {x[0]: x[1:] for x in dup[("과학", "../../../LICENSE")]}
ck("디스크 = 주인 (alive-progress) 행 ≠ about-time 행", col["disk"] == col["owner_row"] == [v["alive-progress-3.3.0.RECORD"][0], "1084"] and col["own_row"] == [v["about-time-4.2.1.RECORD"][0], "1084"] != col["disk"])
ck("09a 보고 = 11 월 보고 (바이트)", (E2 / "09a_records.json").read_bytes() == (NE / "09a_records.json").read_bytes()); g = js(E2 / "09d_env_gate.json")["checks"]["installed"]["info"]
ck("게이트: 행 7,657 · 겹침 하나 · 334,320,440 B = 행 크기의 합", (g["hashed_rows_checked"], g["explained_collisions_used"], g["bytes_read"]) == (7657, ["about-time-4.2.1.RECORD ../../../LICENSE"], size) and size == 334320440)
lock = rd(NS / "REIL_C6.lock.txt"); ck("lock 머리: verified 7187 · 겹침 1", '#@ files {"verified": 7187, "unhashed": 5301, "mismatches": 1, "explained_collisions": 1}' in lock); print("    → 자기 행 기준", 7187 + 469, "+ 주인 기준 1 =", 7187 + 469 + 1)

print("== 2. 승인 전 조회 · 승인 뒤 실행 ([C] CI-IF2)")
out = rd(PRE / "pypi_listing_check.out.txt").splitlines(); ck("승인 전 목록 조회 32 줄 · HEAD 1 · 시각", sum(x.startswith("OK  ") for x in out) == 32 and sum(x.startswith("파일 호스트 HEAD") for x in out) == 1 and out[0].startswith("2026-12-23T01:40:33Z"))
led = rd(LED).split("\n"); ck("원장 §203 의 시각 01:48:05Z", any(x.startswith("## §203 ") and "2026-12-23T01:48:05Z" in x for x in led)); m = {p.name[:-10]: js(p) for p in sorted(E2.glob("*.meta.json"))}
ck("네트워크 표시가 있는 단계 = S2 · S3", [k for k, x in m.items() if x["network"] != "0"] == ["02_download_science", "03_download_test"])
for k in ("02_download_science", "03_download_test"):
    s = rd(E2 / f"{k}.stdout.log"); ck(f"{k}: --no-cache-dir · 'Using cached' 0", "--no-cache-dir" in m[k]["argv"] and "using cached" not in s.lower(), f"Downloading {s.count('Downloading')}")
ck("D8 의 글 (v1 :398)", rd(V1).split("\n")[397].startswith("| D8 | 네트워크 사전 탐침 | 없음 · precheck 에 도달 탐침 | **없음**")); s202 = "\n".join(led[next(i for i, x in enumerate(led) if x.startswith("## §202 ")):next(i for i, x in enumerate(led) if x.startswith("## §203 "))])
ck("§202 는 D8 을 말하지 않았다", "D8" not in s202 and "32 건 조회와 파일 호스트 HEAD 1 건" in s202)

print("== 3. 단계 기록 · 시각 · 확인 도구가 본 것 ([C] CI-N1 · [A] CI-N1)")
steps = [x["step"] for x in js(E2 / "10_end.json")["steps"]]; ck("단계 17 · meta 13 · meta 없는 넷", (len(steps), len(m)) == (17, 13) and [x for x in steps if x not in m] == ["S0-checks", "09a_records_vs_nov", "09c_probe_vs_seal", "09e_hashless_rows"])
for h, el in (("harness_precheck", 0.729), ("harness_run", 37.099)):
    o = js(E2A / h / "outer_return.json"); logs = all(o[k] == {"bytes": len(b), "sha256": sha(b)} for k in ("stdout", "stderr") for b in [(E2A / h / f"{k}.log").read_bytes()])
    ck(f"{h}: 로그 둘의 크기 · sha = 기록 · 남은 자손 0 · {el} s", logs and o["sweep"]["complete"] is True and o["sweep"]["remaining"] == [] and o["elapsed_s"] == el and "이 파일을 쓰기 바로 전" in o["t_rel_note"])
ck("커밋 뒤 기본 index 의 스테이지 = 빈 목록", js(E2A / "11_after_commit.json")["commit"]["real_index_staged_after"] == []); ar, ap = rd(E2A / "main_session/after_run.py"), rd(E2A / "main_session/after_precheck.py")
ck("after_run.py 는 sweep 을 보지 않고 크기를 글자 포함으로 · 스테이지를 목록인지로만 본다", "sweep" not in ar and "str(len(b)) in js" in ar and 'isinstance(c.get("real_index_staged_after"), list)' in ar)
ck("after_precheck.py 의 '로그 크기 · sha' 칸은 sha 만 본다", '("로그 크기 · sha = 기록", all(v in json.dumps(o) for v in (sha(so), sha(se))))' in ap)

print("== 4. 합성 COBYQA · CPU · 두 커밋 ([C] CI-N2 · [A] CI-N2)")
syn = js(NS / "COBYQA_OPTIONS.json")["synthetic_call"]; ck("봉인의 합성 호출 칸 다섯 — 풀이 벡터 · 목적함수 값 없음", sorted(syn) == ["function", "success", "unknown_option_warnings", "warnings", "x_within_1e-6_of_0.3"], syn)
cmp16 = rd(E2A / "main_session/compare_nov_new.out.txt").split("\n")[15]; ck("비교 출력 16 행에 CPU 이름은 있고 '× 4' 는 없다", "CPU Intel(R) Xeon(R) Processor @ 2.10GHz ·" in cmp16 and "× 4" not in cmp16)
hit = sorted(str(p.relative_to(B)) for d in (E2, E2A) for p in d.rglob("*") if p.is_file() and re.search("GHz × 4".encode(), p.read_bytes())); ck("실행 기록에서 'GHz × 4' 는 보고서 도구에만 있다", hit == ["evidence/reil_c4_env_rebuild_20261215_after/main_session/make_result_report.py"])
ls = lambda c: set(git("ls-tree", "-r", "--name-only", c, "--", "bms-balancing/evidence/reil_c4_env_rebuild_20261215_after").decode().split()); a, b = ls("2b6cd0e0de97acd82bcdbcf0b9cde8b7364ed514"), ls(TARGET)
ck("E2_after 30 → 32 (둘을 더함)", (len(a), len(b)) == (30, 32) and sorted(x.rsplit("/", 1)[1] for x in b - a) == ["make_result_report.py", "probe_vs_seal_diff.out.txt"])

print("== 5. 고정 식별 ([A] CI-IF1 · CI-IF2)")
ids = {"게이트": (B / "scripts/reil_c4a_env_gate.py", "ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9"), "대조기": (B / "scripts/reil_c4_env_reseal_check.py", "b7458055"), "env_profile": (ROOT / "degradation-degeneracy/tools/env_profile.py", "83b0d836"),
       "프로필 스크립트": (B / "scripts/reil_c6_profile.py", "408afc4b"), "봉인 MANIFEST": (NS / "MANIFEST.json", "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e"), "12-01 정정 기록 (그대로)": (BIND, "ecd18aeddb108f38aac22246bc7361f0c245a947e2640c54b28ebc12b8661f99"),
       "결과 보고서 (그대로)": (REP, "ee049a4985a7bd1b970a352d1f99cb0777c65e7dd2505fb99e2775af86012d14")}
for k, (p, h) in ids.items(): ck(f"{k} {h[:8]}", sha(p.read_bytes()).startswith(h))
ck("봉인 tree 26ddf79a", git("rev-parse", "HEAD:bms-balancing/reil_c6_rebuild_20261124").decode().strip() == "26ddf79ad449eb0906cb38fd42e157d812d578df"); s0 = js(E2 / "00_s0_precheck.json")
ck("interpreter 기록", (s0["interpreter"]["path"], s0["interpreter"]["size"], s0["interpreter"]["sha256"]) == ("/usr/bin/python3.11", 6644312, "ca969be9adfbddc0a593745da84da0348a4c2baf849daae18806a344708934c4")); ck("t0", js(E2 / "10_end.json").get("t0_utc", "") == "2026-12-23T01:48:49.502Z" or "2026-12-23T01:48:49.502Z" in rd(E2 / "10_end.json"))
gate = rd(ids["게이트"][0]); ck("게이트: 도구 오류가 섞이면 다른 것이 있어도 rc 3", 'rc = 0 if rep["ok"] else (3 if tool_err else 1)' in gate); ck("12-01 기록 :30 · :52–54 의 무효 규칙", "이 결속은 무효이고, 새 C4-ENV 승인이 필요하다" in rd(BIND).split("\n")[29] and "check 1 회 인정은 무효이고, 새 C4-ENV 승인이 필요하다" in rd(BIND).split("\n")[52])

print("== 6. 정정 기록 초안의 인용 (자리의 글이 원문 그대로인가)")
rep, cor = rd(REP).split("\n"), rd(COR); table = cor.split("## §2 ")[1].split("## §3 ")[0]
quotes = [(44, "7,657 모두 같음"), (58, "해시 있는 7,657"), (107, "해시 있는 행 7,657 개 모두 같음 (334,320,440 B 를 읽음)"), (176, "해시 있는 행 = 설치 바이트"), (196, "네트워크 단계 둘"), (31, "**단계마다** `E2/<단계>.meta.json`"), (16, "0.729 s"), (17, "37.099 s"), (139, "37.099 s"), (146, "15 / 15"), (147, "14 / 14"), (148, "26 / 26"),
          (146, "before_precheck.out.txt"), (147, "after_precheck.out.txt"), (65, "합성 호출 결과"), (183, "Sobol 과 합성 COBYQA 의 결과가 바이트로 같으므로"), (5, "(`2b6cd0e0` · `E2_after`)"), (54, "CPU Intel Xeon @ 2.10GHz × 4"), (183, "@ 2.10GHz × 4")]
for ln, q in quotes: ck(f"보고서 :{ln} {q}", q in rep[ln - 1] and q in table and f":{ln}" in table)
for ln, q in ((5456, "해시 있는 행 7,657 = 설치 바이트"), (5464, "합성 계산 결과가 바이트로 같아")): ck(f"원장 :{ln} {q}", q in led[ln - 1] and q in table and f"원장 :{ln}" in table)
for ln, q in ((6, "make_result_report.py"), (94, "probe_vs_seal_diff.out.txt")): ck(f"보고서 :{ln} {q}", q in rep[ln - 1] and f":{ln} 의 `{q}`" in table)
one = cor.split("## §1 ")[1].split("## §2 ")[0]
need = {"[A]CI-IF1": ["/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad/reil_env18", "다시 만든 경로 문자열", "이전 컨테이너의 11 월 파일이 아니다", "1f8921ff58a78c23675d80686fa9bcf582996ae7", "2026-12-23T01:48:49.502Z", "원장 §204", "ee049a4985a7bd1b970a352d1f99cb0777c65e7dd2505fb99e2775af86012d14", "6,644,312 B",
                      "ca969be9adfbddc0a593745da84da0348a4c2baf849daae18806a344708934c4", "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e", "26ddf79ad449eb0906cb38fd42e157d812d578df", "2b 에만 쓰고", "되살리지 않는다", "별도 실행 요청으로 새로 결속한다"],
        "[A]CI-IF2": ["함께 무효", "새 C4-ENV 승인이 필요하다", "다시 설치 · 고치기 · 경로 바꾸기를 하지 않는다", "/usr/bin/python3.11 -I -B bms-balancing/scripts/reil_c4a_env_gate.py --out <새 파일>", "ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9", "3 단계 최종 봉인 전까지 이 파일을 고치거나 덮어쓰지 않는다", "보고서 JSON 원문",
                      "`-B` 또는 `PYTHONDONTWRITEBYTECODE=1`", "안에는 아무것도 쓰지 않는다", "게이트 `ad0e38d5…` · 대조기 `b7458055…` · `env_profile.py` `83b0d836…` · 봉인 `NS`", "3 단계의 새 `check`"]}
for k, xs in need.items():
    for x in xs: ck(f"{k} 문안에 있음: {x[:70]}", x in one)
three = cor.split("## §3 ")[1].split("## §4 ")[0]
for x in ("GET 32 건", "HEAD 1 건", "네트워크 0", "S2 · S3 의 PyPI 뿐", "거슬러 미치지 않는다", "**1저자가 정한다**", "네트워크 사전 탐침 없음", "저장소 밖 사본에 가짜 승인"): ck(f"[C]CI-IF2 문안에 있음: {x}", x in three)
first = next(x for x in table.split("\n") if x.startswith("| 1 |")); ck("[C]CI-IF1 문안: 통과 · 7,656 · 주인 한 행 · 고유 경로 · 두 번 셈", all(x in first for x in ("기존 규칙을 모두 통과", "7,656 행은 그 행에 적힌 해시", "alive-progress", "고유 경로는 7,656 개", "두 번 센 읽기량")))
known = {sha(p.read_bytes()) for p, _ in ids.values()} | {s0["interpreter"]["sha256"]}; ck("정정 기록의 64 자리 해시는 모두 위에서 확인한 것", set(re.findall(r"\b[0-9a-f]{64}\b", cor)) <= known, len(set(re.findall(r"\b[0-9a-f]{64}\b", cor))))
print(f"\n정정 기록 초안: {len(COR.read_bytes()):,} B · sha256 {sha(COR.read_bytes())}"); print("BAD", bad); sys.exit(bool(bad))
