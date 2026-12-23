"""주 세션 — REIL C4-ENV 재구축 (2a) 결과 보고서를 기록 파일에서 계산해 쓴다 (읽기 · 계산만 · 기록끼리 어긋나면 쓰지 않는다).
usage: python3 -I make_result_report.py REPO OUT.md   — 같은 저장소면 같은 바이트. 저장소 안의 기록과 git 객체 (읽기) 만 본다. 재구축한 venv 는 보지 않는다."""
import ast, hashlib, json, re, subprocess, sys
from pathlib import Path
ROOT = Path(sys.argv[1]); R = ROOT / "bms-balancing"; OUT = Path(sys.argv[2])
E, EA, N, NS, OE = R / "evidence/reil_c4_env_rebuild_20261215", R / "evidence/reil_c4_env_rebuild_20261215_after", R / "evidence/reil_c4_env_20261124", R / "reil_c6_rebuild_20261124", R / "evidence/reil_c4_env_20261013"
APPROVAL, RESULT, AFTER = "1b9d75b420c923a01559f36da5caa3ef4eeb7928", "1f8921ff58a78c23675d80686fa9bcf582996ae7", "2b6cd0e0de97acd82bcdbcf0b9cde8b7364ed514"
j = lambda p: json.loads(p.read_text(encoding="utf-8")); H = lambda b: hashlib.sha256(b).hexdigest(); sha = lambda p: H(p.read_bytes())
def git(*a): return subprocess.run(["git", "--no-replace-objects", "--no-optional-locks", "-C", str(ROOT), *a], check=True, capture_output=True, text=True).stdout.strip()
n_ok = 0
def need(ok, what):
    global n_ok
    if not ok: sys.exit(f"어긋남 — 쓰지 않는다: {what}")
    n_ok += 1
s, end, a, op, orr, r9, seal, gate, hl = j(E / "00_s0_precheck.json"), j(E / "10_end.json"), j(EA / "11_after_commit.json"), j(EA / "harness_precheck/outer_return.json"), j(EA / "harness_run/outer_return.json"), j(E / "09a_records.json"), j(E / "09c_probe_vs_seal.json"), j(E / "09d_env_gate.json"), j(E / "09e_hashless_rows.json")
c, idn, ap = a["commit"], s["identity"], j(E / "00_approval.json")
# --- 결속
need(git("rev-list", "--parents", "-n", "1", RESULT).split() == [RESULT, APPROVAL], "결과 커밋의 부모")
changed = git("diff-tree", "-r", "--no-renames", "--name-only", "--no-commit-id", RESULT).split("\n"); e2rel = "bms-balancing/evidence/reil_c4_env_rebuild_20261215/"
need(len(changed) == 93 == a["files"]["staged"] and all(x.startswith(e2rel) for x in changed), "바뀐 파일 = E2")
tree = {l.split("\t")[1]: l.split()[2] for l in git("ls-tree", "-r", RESULT, e2rel).split("\n")}
need(set(tree) == set(changed) and all(H(b"blob %d\0" % len(b) + b) and hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest() == tree[k] for k in changed for b in [(ROOT / k).read_bytes()]), "E2 디스크 = 커밋")
need(ap["approval_commit"] == s["head"] == end["head_before_commit"] == c["expected_head"] == idn["head"] == APPROVAL and c["head_after"] == c["new_sha"] == RESULT, "HEAD 이음")
need(c["publish_state"] == "게시됨" and c["real_index_reset"] is True and c["real_index_e2_left"] == 0 and c["signed"] is True and c["changed_files_match"] is True and a["ok"] is True, "상태 칸")
L = "bms-balancing/docs/REIL_PREREQUISITES_STATUS_20261004.md"; PRE = git("rev-parse", APPROVAL + "^"); show = lambda r: subprocess.run(["git", "--no-replace-objects", "-C", str(ROOT), "show", f"{r}:{L}"], check=True, capture_output=True).stdout; fence = b"\n```c4env-rebuild-approval\n"
need(git("diff-tree", "-r", "--no-commit-id", "--name-only", APPROVAL) == L and show(APPROVAL).startswith(show(PRE)) and show(PRE).count(fence) == 0 and show(APPROVAL).count(fence) == 1, "승인 커밋 = 원장 덧붙임 · 울타리 0 → 1")
need(s["netrc_present"] is False and s["staged_before"] == [] and s["porcelain_lines"] == 0 and sorted(s["env_names"]["pip_present"]) == ["PIP_CERT", "PIP_CONFIG_FILE"], "S0 의 빈 칸")
p0 = j(EA / "harness_precheck/stdout.log"); need(p0["problems"] == [] and p0["identity"] == idn and p0["identity"]["head"] == APPROVAL, "⑥ precheck 의 identity")
need(ap["approval_block"] == s["approval"] and ap["approval_block"]["user_text"] == "v5 실행 승인", "승인 블록")
req, cor = "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v5_20261222.md", "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v5_CORRECTION_20261223.md"
run_, har_ = R / "scripts/reil_c4_env_rebuild_run.py", R / "scripts/reil_c4_env_rebuild_harness.py"
need(sha(ROOT / req) == idn["request_sha256"] == ap["approval_block"]["request"]["sha256"], "요청서 sha")
need(sha(run_) == sha(E / "00_runner.py") == idn["runner_sha256"] == orr["runner_sha256_at_launch"] == op["runner_sha256_at_launch"], "실행기 sha")
need(sha(har_) == sha(E / "00_harness.py") == idn["harness_sha256"] == orr["harness_sha256"] == op["harness_sha256"], "하네스 sha")
tools = {"대조기 v3": ("checker_sha256", R / "scripts/reil_c4_env_reseal_check.py"), "프로필 스크립트": ("profile_sha256", R / "scripts/reil_c6_profile.py"), "환경 게이트": ("gate_sha256", R / "scripts/reil_c4a_env_gate.py"), "`env_profile.py`": ("env_profile_sha256", ROOT / "degradation-degeneracy/tools/env_profile.py")}
need(all(sha(p) == ap["approval_block"][k] for k, p in tools.values()), "도구 넷 sha")
need(gate["tool_sha256"] == ap["approval_block"]["gate_sha256"] and r9["tool_sha256"] == ap["approval_block"]["checker_sha256"], "도구가 적은 자기 sha")
need(all((EA / "harness_precheck" / f).read_bytes() == (E / "00_precheck_before_t0" / f).read_bytes() for f in ("outer_return.json", "stdout.log", "stderr.log")), "precheck 원문 = E2 의 사본")
for o, d in ((op, "harness_precheck"), (orr, "harness_run")): need(all(o[k] == {"bytes": len(b), "sha256": H(b)} for k in ("stdout", "stderr") for b in [(EA / d / f"{k}.log").read_bytes()]) and o["rc"] == o["rc_runner"] == 0 and o["log_hash_missing"] == [] and o["manual_check"] is None, d)
need(s["trees"] == end["protected_trees_end"] and all(git("rev-parse", f"HEAD:{k}") == v for k, v in s["trees"].items()), "보호 tree"); need(all(sha(ROOT / k) == v for k, v in s["files"].items()), "보호 파일")
need(end["protected_changed"] == [] == end["protected_worktree_dirty_end"] == a["protected_changed"] == a["followups"] and end["stopped"] is a["stopped"] is None and a["adoption_hold"] == {"hold": False, "reasons": []}, "보호 · 정지 · 보류")
need(not (E / "STOP.json").exists() and not (E / "07_probe_diff").exists(), "정지 기록 없음")
st = end["steps"]; need(len(st) == 17 and all(x["rc"] == 0 and not x["timed_out"] for x in st), "단계 rc")
metas = [j(p) for p in sorted(E.glob("*.meta.json"))]; need(len(metas) == 13 and all(m["rc"] == 0 and not m["group_survivors_killed"] and not m["kill_unconfirmed"] for m in metas), "단계 meta"); need(sorted({m["network"] for m in metas}) == ["0", "PyPI"] and [m["step"] for m in metas if m["network"] == "PyPI"] == ["02_download_science", "03_download_test"], "네트워크 단계")
names = [m["step"] for m in metas]; need(names.count("07_emit") == names.count("08_check") == 1, "emit · check 1 회")
pe = {l[3:] for l in (E / "10_porcelain_end.txt").read_text().splitlines()}; logs = [x for x in changed if x.endswith(".log")]
need(pe == set(changed) - set(logs) - {e2rel + "10_porcelain_end.txt", e2rel + "10_end.json"} and (E / "00_porcelain_start.txt").read_bytes() == b"", "작업트리 목록")
# --- 표 1: 17 행 (따로 만든 계산의 출력을 그대로 읽는다)
cmp_ = subprocess.run([sys.executable, "-I", str(EA / "main_session/compare_nov_new.py"), str(ROOT)], capture_output=True, text=True); saved = (EA / "main_session/compare_nov_new.out.txt").read_text(encoding="utf-8")
strip = lambda t: re.sub(r"CPU .*? · 이름", "CPU · 이름", t); need(cmp_.returncode == 0 and strip(cmp_.stdout) == strip(saved), "차이표 다시 계산 = 보존 출력")
rows = [re.match(r"^\s*(\d+) (OK |BAD|기록) (.*?) \| 11월: (.*) \| 이번: (.*) \| (.*)$", l).groups() for l in saved.split("\n")[:17]]; need(len(rows) == 17 and [r[1].strip() for r in rows].count("OK") == 16 and [r[1].strip() for r in rows].count("기록") == 1, "17 행")
cat = {1: "precheck · S0", 2: "S0", 3: "S0", 4: "S4 (설치 전)", 5: "S9a", 6: "S9a · S9d", 7: "S9a · S9d", 8: "S8 · S9c", 9: "S8 · S9c", 10: "S8 · S9c", 11: "S8 · S9c", 12: "S8 · S9c", 13: "S8", 14: "S9d", 15: "기록", 16: "기록만", 17: "끝"}
nm4 = {k: (sorted(set(j(N / "00_s0_precheck.json")["env_names"][k]) - set(s["env_names"][k])), sorted(set(s["env_names"][k]) - set(j(N / "00_s0_precheck.json")["env_names"][k]))) for k in s["env_names"]}
need(sorted(nm4) == ["ca_present", "pip_present", "proxy_present", "secret_shaped_present"] and {k: v for k, v in nm4.items() if v != ([], [])} == {"secret_shaped_present": (["MAX_THINKING_TOKENS"], [])}, "이름 네 갈래"); f8 = lambda q: f"`{sha(q)[:8]}…`"
short = {1: (f"{s['interpreter']['version']} · `ca969be9…` · 6,644,312 B", "11 칸 모두 같음"), 2: ("`3.11.18-1+noble1` 셋 · `dpkg -V` 한 줄 · 원본 sha 둘", "모두 같음"), 3: (f8(N / "00_bundled_check.json"), f8(E / "00_bundled_check.json") + " · 허용한 차이만"), 4: ("28 · 4", "28 · 4 — 이름 · 크기 · sha256 정확 집합 (10 월 목록과도 같음)"),
         5: ("34 파일", "34 / 34 바이트 같음"), 6: ("7,657", "7,657 모두 같음 (S9a · 게이트 둘 다 — 게이트는 대조기의 해석 함수를 같이 쓴다)"), 7: ("0 · 0", "0 · 0"), 8: (f8(NS / "REIL_C6.lock.txt"), "같은 바이트"), 9: (f8(NS / "PROFILE.json"), "같은 바이트"), 10: (f8(NS / "COBYQA_OPTIONS.json"), "같은 바이트 · `initial_tr_radius` 1.0"), 11: (f8(NS / "SOBOL_PHASE_A.json") + " · `.npy` 여섯", "7 / 7 같은 바이트"),
         12: (f8(NS / "MANIFEST.json"), "같은 바이트 · 봉인 11 / 11"), 13: ("`check OK`", "`check OK` · rc 0"), 14: ("rc 0 (0 회차 · 2026-12-08 · 원장 §150)", "rc 0 · 8 / 8 (§5)"), 15: ("`SP₀/reil_env18/venv`", "같은 문자열 (다시 만든 폴더)"),
         16: ("`PIP_CERT` 186,636 B · 여유 25,768,771,584 B · 커널 · CPU 는 적지 않음", f"`PIP_CERT` {s['pip_cert']['size']:,} B · 여유 {s['free_bytes']:,} B · 커널 `{gate['observed']['uname_release']}` · 부팅 {gate['observed']['boot_utc'][:19]}Z · CPU Intel Xeon @ 2.10GHz × 4 · 이름을 적은 네 갈래 (CA · pip · 프록시 · 비밀 꼴) 가운데 `MAX_THINKING_TOKENS` 하나가 없어짐"),
         17: ("38.668 s · 556,220,297 B", f"{a['total']['end_rel']} s · {a['disk']['after_commit']:,} B · 단계 {len(st)} 모두 rc 0 · 하네스 rc 0")}
need(j(N / "00_s0_precheck.json")["pip_cert"]["size"] == 186636 and j(N / "00_s0_precheck.json")["free_bytes"] == 25768771584 and j(Path(str(N) + "_after") / "11_after_commit.json")["total"]["end_rel"] == 38.668 and j(Path(str(N) + "_after") / "11_after_commit.json")["disk"]["after_commit"] == 556220297, "11 월 값")
kind = {15: "같음 (기록)", 16: "판정 밖", 17: "한도 안"}; need(set(short) == set(range(1, 18)), "17 행 글")
T1 = "\n".join(f"| {n} | {nm} | {short[int(n)][0]} | {short[int(n)][1]} | {cat[int(n)]} | {kind.get(int(n), '**같음**')} |" for n, ok, nm, o_, w, k in rows)
# --- 표 2: Sobol
sob = j(NS / "SOBOL_PHASE_A.json")["arrays"]; prow = {x["name"]: x for x in seal["compare"]["rows"]}; T2 = []
for k, v in sorted(sob.items()):
    b = (NS / f"sobol_{k}.npy").read_bytes(); hlen = int.from_bytes(b[8:10], "little"); h = ast.literal_eval(b[10:10 + hlen].decode("latin1")); need(b[:6] == b"\x93NUMPY" and b[6] == 1 and h == {"descr": "<f8", "fortran_order": False, "shape": (64, 4)} and v["shape"] == [64, 4], f"npy 머리 {k}")
    need(H(b) == v["npy_sha256"] == prow[f"sobol_{k}.npy"]["probe"]["sha256"] and H(b[10 + hlen:]) == v["raw_float64_le_sha256"] and len(b) - 10 - hlen == 2048, f"Sobol {k}"); T2.append(f"| `{k}` | 64 × 4 | `{v['npy_sha256'][:16]}…` | `{v['raw_float64_le_sha256'][:16]}…` | 같음 · 같음 |")
# --- 표 3: 봉인
need(seal["ok"] is True and seal["compare"]["n_same"] == seal["compare"]["n_seal"] == seal["compare"]["n_probe"] == 11 and sorted(prow) == sorted(p.name for p in NS.iterdir()), "봉인 11")
T3 = []
for k in sorted(prow): v = prow[k]; need(v["same"] is True and v["probe"] == v["seal"] and v["seal"]["sha256"] == sha(NS / k) and v["seal"]["size"] == (NS / k).stat().st_size, k); T3.append(f"| `{k}` | {v['seal']['size']:,} · `{v['seal']['sha256'][:16]}…` | {v['probe']['size']:,} · `{v['probe']['sha256'][:16]}…` | 바이트 같음 |")
man = j(NS / "MANIFEST.json"); opt = j(NS / "COBYQA_OPTIONS.json"); og = seal["options_guard"]; need(og["problems"] == [] and og["expect"]["planned"] == "1.0" and len(og["expect"]["impl_files"]) == 4, "옵션 장치")
need((E / "08_check.stdout.log").read_text() == "check OK\n" and (E / "08_check.stderr.log").read_bytes() == b"", "check OK")
# --- 표 4: 게이트
gk = {"pins": "고정 sha (기대값을 담은 기록 파일 · 대조기)", "interpreter": "interpreter", "deb": "deb 3", "libc": "libc", "records": "RECORD 원문", "installed": "설치 바이트", "unlisted": "RECORD 밖 파일", "seal": "옛 봉인"}; gc = gate["checks"]; need(gate["ok"] is True and set(gc) == set(gk) and all(v["ok"] and v["n_problems"] == 0 and v["problems"] == [] for v in gc.values()), "게이트")
gi = {"pins": "모두 같음", "interpreter": f"`{gc['interpreter']['info']['path']}` {gc['interpreter']['info']['size']:,} B · `{gc['interpreter']['info']['sha256'][:12]}…` · venv `python` 의 실제 경로도 이 파일", "deb": "셋 모두 `3.11.18-1+noble1`", "libc": gc["libc"]["info"]["observed"], "records": "디스크 = 보존 원문 (과학 30 · 시험 4)", "installed": f"해시 있는 행 {gc['installed']['info']['hashed_rows_checked']:,} 개 모두 같음 ({gc['installed']['info']['bytes_read']:,} B 를 읽음) · 해시 없는 행 {gc['installed']['info']['hashless_rows']:,} 개는 있는지 확인 · 설명된 겹침 1", "unlisted": "과학 0 · 시험 0", "seal": f"11 파일 · MANIFEST `{gc['seal']['info']['manifest_sha256'][:12]}…`"}
T4 = "\n".join(f"| {i} | {gk[k]} | {gi[k]} | 0 | 같음 |" for i, k in enumerate(gk, 1)); hr = sum(d["hashed_rows_checked"] for d in r9["dists"].values()); nrow = sum(d["rows"] for d in r9["dists"].values()); nh = sum(x["rows_hashless"] for x in hl["areas"].values()); need((hr, nh, nrow) == (7657, 5741, 13398) and hl["ok"] is True, "행 수")
self_ = nh - gc["installed"]["info"]["hashless_rows"]; need(self_ == 34, "자기 RECORD 행")
# --- 표 5: 시간
num = lambda x: "—" if x is None else f"{x:g}"; T5 = "\n".join(f"| {x['step']} | {x['group']} | {x['start_rel']:.3f} | {x['end_rel']:.3f} | {num(x['elapsed_s'])} | {num(x['timeout_s'])} | {x['rc']} |" for x in st)
disk = " · ".join(f"{d['label']} {d['du_sb_total']:,}" for d in end["disk"]); s1 = next(x for x in st if x["step"] == "05_install_science")
chk = {n: [l for l in (EA / "main_session" / f"{n}.out.txt").read_text(encoding="utf-8").split("\n") if l.startswith(("OK ", "BAD "))] for n in ("before_precheck", "after_precheck", "after_run")}; need({k: (len(v), sum(x.startswith("OK ") for x in v)) for k, v in chk.items()} == {"before_precheck": (16, 15), "after_precheck": (15, 14), "after_run": (27, 26)} and all(v[-1] == "BAD []" for v in chk.values()), "주 세션 확인 출력")
ex = {m: (EA / f"main_session/{m}.exit.txt").read_text().strip() for m in ("precheck", "run")}; need(ex == {"precheck": "0", "run": "0"}, "종료 상태")
ch = {k.split("/")[1].replace(".dist-info", "").replace(".RECORD", ""): len(v["changed_rows"]) for k, v in r9["dists"].items() if v["changed_rows"]}; need(r9["wrapper_rows_changed"] == 13 and sum(ch.values()) == 14 and sum(d["raw_identical"] for d in r9["dists"].values()) == 28, "10 월 대비 행"); need(sha(E / "09a_records.json") == sha(N / "09a_records.json"), "S9a 보고 = 11 월")
lock = (NS / "REIL_C6.lock.txt").read_text().split("\n"); heads = [l for l in lock if l.startswith("#@")]; need(len(heads) == 9, "lock 머리")
dl = {k: re.findall(r"(?m)^\s*Downloading (\S+)", (E / f"{k}.stdout.log").read_text()) for k in ("02_download_science", "03_download_test")}; need([len(v) for v in dl.values()] == [56, 8] and not any("://" in x for v in dl.values() for x in v), "Downloading 줄")
argv = {m["step"]: m["argv"] for m in metas}; need(all("--index-url" in argv[k] and argv[k][argv[k].index("--index-url") + 1] == "https://pypi.org/simple" and not {"--extra-index-url", "--find-links"} & set(argv[k]) for k in dl) and all("--no-index" in argv[k] and "--find-links" in argv[k] for k in ("05_install_science", "06_install_test")), "pip 인자"); rm = metas[1]["env"]; need(len({json.dumps({k: v for k, v in m["env"].items() if k.startswith("removed")}, sort_keys=True) for m in metas}) == 1 and rm["removed_pip_names"] == ["PIP_CONFIG_FILE"] and metas[2]["env"]["runner_set"]["PIP_CONFIG_FILE"] == "/dev/null", "자식 env 의 뺀 이름 (모든 단계 같음)"); need("11 파일 바이트 같음" in (EA / "main_session/probe_vs_seal_diff.out.txt").read_text(encoding="utf-8"), "diff 출력")
doc = f"""# REIL C4-ENV 재구축 (2a) — 결과 보고서 (11 월 기록 → 이번 기록 차이표 · 게이트 보고) · 2026-12-23

> 승인 문안 (요청서 v5 의 정정 기록 §1) 의 "old (11 월 기록) → new 차이표와 게이트 보고를 제출하고 멈춥니다" 에 따른 제출물이다. 꼴은 요청서 v1 §4-5 를 따른다.
> 승인 = 원장 §203 (1저자 원문 "v5 실행 승인" · 승인 커밋 `{APPROVAL[:8]}`) · 실행 결과 = 원장 §204.
> 이 문서의 수는 사본이다. 정본은 실행기가 스스로 커밋한 기록 (`{RESULT[:8]}` · `E2`) 과 그 커밋 밖에 남은 것의 사본 (`{AFTER[:8]}` · `E2_after`) 이다.
> 수는 `E2_after/main_session/make_result_report.py` 가 기록에서 계산해 넣었다 — 기록끼리 어긋나면 쓰지 않고, 같은 저장소에서 다시 돌리면 같은 바이트가 나온다 (통과한 확인 @@NOK@@ 건).
> **재구축한 환경은 아직 C4 · 2b 환경이 아니다.** 이 결과 검토가 수용되고 1저자가 확인한 뒤에만 원장에 재결속을 적는다 (§8).
> 약칭 (경로는 `bms-balancing/` 기준): `E2` = `evidence/reil_c4_env_rebuild_20261215/` · `E2_after` = `evidence/reil_c4_env_rebuild_20261215_after/` · `NE` = 11 월 실행 기록 `evidence/reil_c4_env_20261124/` · `NS` = 옛 봉인 `reil_c6_rebuild_20261124/` ·
> `SP₀` = 승인한 옛 경로 문자열 (정정 기록 §1) · `R` = `SP₀/reil_env18`.

## §0 한눈에

| 항목 | 결과 | 기록 |
|---|---|---|
| 승인 · 결속 | 원장의 승인 블록 하나 · 요청서 v5 · 실행기 · 하네스 · 도구 넷의 sha 가 승인 블록 = 저장소 파일 = `E2` 의 사본 = 하네스가 띄운 실행기 | `E2/00_approval.json` · `E2/00_s0_precheck.json` · `E2_after/harness_run/outer_return.json` |
| precheck (1 회) | 하네스 프로세스 종료 상태 0 · 문제 0 · {op['elapsed_s']} s · stderr 0 B | `E2_after/harness_precheck/` · `E2/00_precheck_before_t0/` (같은 바이트) |
| run (1 회 · 재시도 0) | 하네스 프로세스 종료 상태 0 (실행기 rc 0) · {orr['elapsed_s']} s · 단계 {len(st)} 개 모두 rc 0 · 상한 정지 0 · 남은 자손 0 · stderr 0 B | `E2_after/harness_run/` · `E2/*.meta.json` · `E2/10_end.json` |
| 11 월 → 이번 (17 행) | 같아야 하는 14 행 모두 같음 · 경로 문자열 같음 · 한도 안 · 호스트 1 행은 기록만 — 설명 안 된 차이 0 | §2 · `E2_after/main_session/compare_nov_new.out.txt` |
| 옛 봉인 | `check OK` · 비교용으로 새로 만든 11 파일 = 옛 봉인 11 파일 (바이트) · **새 봉인 0** · 옵션 변경 0 | §3 · §4 · `E2/08_check.stdout.log` · `E2/09c_probe_vs_seal.json` |
| 환경 게이트 | 8 / 8 같음 · rc 0 | §5 · `E2/09d_env_gate.json` |
| 한도 | 전체 {a['total']['end_rel']} s / 1,800 s · S10 {a['s10']['elapsed_s']} s / 90 s · 디스크 {a['disk']['after_commit']:,} B / 2,000,000,000 B | `E2_after/11_after_commit.json` |
| 커밋 | `{RESULT[:8]}` · 부모 = 승인 커밋 · 바뀐 파일 {len(changed)} = `E2` 뿐 · 서명 있음 (유효성은 보지 않음) · 비밀값 검사 0 건 (커밋 본문) | 커밋 · `E2_after/11_after_commit.json` |
| 보호 대상 | 보호 tree {len(s['trees'])} · 보호 파일 {len(s['files'])} 이 S0 = S10 = 지금 저장소 | `E2/00_s0_precheck.json` · `E2/10_end.json` |

## §1 조건 1 — 승인 · 고정 표 · 명령 · cwd · 원점 · 시작 / 끝 HEAD · 작업트리

- **승인 블록** — 사본 `E2/00_approval.json`. 요청서 v5 `{idn['request_sha256'][:12]}…` · 요청 커밋 `{idn['request_commit'][:8]}` · 실행기 `{idn['runner_sha256'][:12]}…` · 하네스 `{idn['harness_sha256'][:12]}…` · {" · ".join(f"{k} `{ap['approval_block'][v[0]][:12]}…`" for k, v in tools.items())}.
  함께 효력이 있는 정정 기록 (`{sha(ROOT / cor)[:12]}…`) 은 승인 블록에 칸이 없어 원장 §203 본문에 sha 를 적었고, precheck 직전에 HEAD 의 바이트와 견주었다.
- **실행기 · 하네스 사본** — `E2/00_runner.py` · `E2/00_harness.py`. 11 월 실행기 (재봉인 v3) 와의 차이는 `E2/00_runner_vs_v3.diff`.
- **S0 이 잰 것** (`E2/00_s0_precheck.json`) — interpreter 11 칸 · deb 3 · `dpkg -V` · ensurepip / venv 원본 sha · `PIP_CERT` 파일의 크기와 sha (경로는 적지 않음) · `~/.netrc` 없음 · 여유 디스크 {s['free_bytes']:,} B · 보호 tree {len(s['trees'])} · 보호 파일 {len(s['files'])} · 스테이지 0 · 작업트리 변경 0 줄.
- **단계마다** `E2/<단계>.meta.json` — argv · cwd · 넘긴 / 뺀 환경 변수 이름 · 실행기가 넣은 값 · 시각 · rc · timeout · 정리 표지. 출력 원문은 같은 이름의 `.log`.
- **HEAD** — 시작 = S10 의 커밋 전 = 승인 커밋 `{APPROVAL[:8]}` · 끝 = `{RESULT[:8]}`. 대체 ref · 접붙임 0 인 상태에서 원래 부모를 보았다.
- **작업트리** — 시작 0 줄 · 끝 (커밋 전) {len(pe)} 줄, 모두 새 `E2` 파일이다. 커밋 {len(changed)} 파일에서 `.gitignore` 에 걸리는 `*.log` {len(logs)} 개와 그 뒤에 쓴 `10_porcelain_end.txt` · `10_end.json` 을 뺀 집합과 정확히 같다.

## §2 조건 2 — 11 월 → 이번 차이표 (요청서 v1 §4-2 의 17 행)

| # | 항목 | 11 월 | 이번 | 본 단계 | 판정 |
|---|---|---|---|---|---|
{T1}

- **같아야 하는 14 행 (1–14 · 요청서 v1 §4-1 의 (가)-0) 이 모두 같다.** 이 행들은 하나라도 다르면 실행이 멈추게 되어 있었다 (행 3 의 기준은 묶음 대조의 판정이고, 보고 파일의 바이트까지 같은 것은 관측이다). 15 는 다시 만든 경로 문자열의 기록, 16 은 판정 밖의 호스트 값, 17 은 한도 대조다. 설명 안 된 차이는 없다.
- **RECORD** — 34 원문이 11 월 보존본과 바이트로 같다. 행은 해시 있는 {hr:,} + 해시 없는 {nh:,} = {nrow:,}. S9a 가 견주는 기준은 10 월 세대라서 거기서 나온 "바뀐 행" (wrapper 13 + 선언 1) 은 11 월과 같은 행이고, 보고 파일도 11 월 것과 바이트가 같다 (`{sha(E / '09a_records.json')[:12]}…`).
  - 10 월 대비 바뀐 행: {" · ".join(f"{k} {v}" for k, v in ch.items())} (pip 의 넷 가운데 하나가 선언된 `cacert.pem`).
- **과학 배포판 30 · 판 · 빌드 · 플랫폼 · BLAS / LAPACK** — `PROFILE.json` 과 `REIL_C6.lock.txt` 의 바이트가 같으므로 lock 의 머리 {len(heads)} 줄 (판 · libc · 파일 집계 · 겹침) 과 배포판 줄도 모두 같다.
- 이것은 "전체 환경의 모든 바이트가 같다" 는 뜻이 아니다. 해시 없는 행의 `.pyc` 내용, venv 의 `python` 링크 · `pyvenv.cfg` 같은 RECORD 밖 뼈대는 이 표의 대조 대상이 아니다.

## §3 조건 3 — COBYQA 옵션 · 구현 · Sobol 6

- `COBYQA_OPTIONS.json` 은 옛 봉인과 바이트가 같다 — 옵션 {len(opt['options'])} 개 · `initial_tr_radius` {og['expect']['planned']} · 구현 파일 {len(og['expect']['impl_files'])} 의 sha · 합성 호출 결과. 옵션 장치 (`E2/09c_probe_vs_seal.json` 의 `options_guard`) 문제 0. 이번 실행은 옛 1.0 옵션의 재현이고, 옵션을 0.1 로 바꾸는 일 (2b · 3 단계 · 옵션 요청서 v2 §6) 은 여기에 없다.

| 배열 | 모양 | `.npy` sha256 | raw float64 LE sha256 | 11 월 · 이번 |
|---|---|---|---|---|
{chr(10).join(T2)}

- `.npy` sha 는 이번 비교용 파일의 값 (`09c`) 과 견주었다. raw sha 는 옛 봉인의 `.npy` 에서 머리 뒤 바이트를 표준 라이브러리로 따로 해시해 `SOBOL_PHASE_A.json` 의 값과 같음을 보았다 (`.npy` 가 바이트로 같으므로 이번 것도 같다).

## §4 조건 4 — 봉인 (새 봉인 없음)

| 파일 | 옛 봉인 `NS` (크기 · sha256) | 이번 비교용 emit (`R/probe_emit` · 봉인 아님) | 판정 |
|---|---|---|---|
{chr(10).join(T3)}

- 위 표의 대조는 실행기의 S9c 가 했고, 주 세션도 run 뒤에 디스크의 두 폴더를 시스템 `diff` 로 따로 견주어 같음을 보았다 (`E2_after/main_session/probe_vs_seal_diff.out.txt`).
- 옛 봉인 MANIFEST `{sha(NS / 'MANIFEST.json')}` (항목 {len(man) if 'files' not in man else len(man['files'])}) · tree `{s['trees']['bms-balancing/reil_c6_rebuild_20261124'][:12]}…` 는 읽기만 했고 그대로다. 비교용 파일은 저장소에 넣지 않았다.
- 10 월 봉인과 그보다 앞의 봉인 · 기록도 보호 tree 로 그대로임을 보았다. 새 lock 을 만들지 않았으므로 과거 실행에 소급할 것도 없다.

## §5 게이트 보고 (`scripts/reil_c4a_env_gate.py` · S9d · {gate['started_utc'][:19]}Z)

| # | 대상 | 관측 | 문제 | 판정 |
|---|---|---|---|---|
{T4}

- rc 0 · {gate['elapsed_s']} s. 게이트는 시스템 파이썬과 표준 라이브러리로 읽기만 한다 — 재구축한 venv 의 `python` · pip 을 부르지 않는다.
- 게이트가 센 해시 없는 행 {gc['installed']['info']['hashless_rows']:,} 은 §2 의 {nh:,} 에서 RECORD 자기 자신의 행 {self_} 개를 뺀 수다.
- **게이트 통과는 근거이고 재결속이 아니다** (요청서 v1 §4-5). 재결속은 §8.

## §6 조건 5 — 시간 · 디스크 · 기록의 관측 경계

| 단계 | 그룹 | 시작 s | 끝 s | 걸린 s | timeout s | rc |
|---|---|---|---|---|---|---|
{T5}

- **원점** t0 = {end['t0_utc']} (S0 첫 명령 직전). `S0-checks` 의 걸린 s 는 점검 자체의 값이고 끝 s 는 기록을 쓴 뒤다.
- **커밋 전 기록** `10_end.json` = +{end['written_rel']} s · **커밋 밖** `11_after_commit.json` = S10 {a['s10']['start_rel']}–{a['s10']['end_rel']} s, 전체 끝 {a['total']['end_rel']} s (마지막 du 뒤의 값 — 그 파일 쓰기와 반환은 담지 않는다).
- **하네스 바깥 반환** = {orr['elapsed_s']} s ({orr['start_utc']} → {orr['end_utc']}). 바깥 상한 {orr['limit_s']:g} s. 안쪽 값과 더하지 않는다.
- **디스크 표본** (B · 표본 최대 · 연속 최댓값 아님): {disk} · 커밋 뒤 {a['disk']['after_commit']:,}.

## §7 정상으로 끝났는지 (요청서 v5 §E-3 6 + 정정 기록 §2) · 사람 확인 ①–⑥

| 확인 | 언제 | 결과 | 출력 |
|---|---|---|---|
| precheck 직전의 상태 (작업트리 · HEAD = origin · 잠금 · git 판 · 허용 밖 `GIT_*` · `LD_*` · 저장소 설정의 필터 · 서브모듈 · 숨김 표시 · 대체 ref · 정정 기록 sha · `SP₀` · `E2` 없음) | {(EA / 'main_session/before_precheck.out.txt').read_text(encoding='utf-8')[11:20]} | 15 / 15 | `before_precheck.out.txt` |
| precheck 뒤 · run 전 (종료 상태 · 문제 0 · ⑥ · sha · 가지 · 로그) | {(EA / "main_session/precheck.end.txt").read_text()[11:20]}–{(EA / "main_session/run.start.txt").read_text()[11:20]} 사이 | 14 / 14 | `after_precheck.out.txt` |
| run 뒤 · push 전 ('정상' 의 모든 칸 + 종료 상태 · `E2` 디스크 = 커밋 · 기본 index · 잠금 파일 · 정지 기록) | {(EA / 'main_session/after_run.out.txt').read_text(encoding='utf-8')[11:19]}Z | 26 / 26 | `after_run.out.txt` |

(출력은 모두 `E2_after/main_session/`. 마지막 확인의 첫 판은 `commit` 아래의 칸 다섯을 맨 위에서 찾아 다섯을 어긋남으로 냈다 — 확인 도구의 잘못이고 기록은 맞았다. 자리를 고쳐 다시 읽었고, 실행은 다시 부르지 않았다. 첫 판의 출력도 그대로 두었다.)

| # | 사람 확인 | 결과 |
|---|---|---|
| ① | `user_text` = 1저자 메시지 원문 | "v5 실행 승인" — 글자 그대로 |
| ② | 승인 커밋이 바꾼 파일 | 원장 하나 · 덧붙임만 (지운 줄 0) · push 전에 봄 |
| ③ | push 뒤 HEAD = origin | 같음 (승인 커밋 · 결과 커밋 둘 다) |
| ④ | 원장의 승인 울타리 수 | 직전 0 → 직후 1 · 도입 커밋 하나 |
| ⑤ | 승인 메시지가 가리키는 문안 | 요청서 v5 + 정정 기록 §1 (원장 §203 에 근거) |
| ⑥ | precheck 의 `identity.head` = 승인 커밋 | 같음 · run 전에 봄 |

## §8 조건 6 · 7 — 재결속 제안 (이 검토가 수용되고 1저자가 확인한 뒤에만)

1. **적을 문장 (원장 §):** "2b 의 환경 = 재구축 venv (`R/venv` · `R/pytest_t`) + 옛 봉인 `NS`" (요청서 v1 §4-5 · 결정 D6).
2. **check 1 회의 인정:** 같은 코드 · 환경 · 봉인 식별이 유지될 때만 (재봉인 요청서 v3 §4 의 조건 7 과 같은 조건) 이번 S8 의 `check` 1 회를 이 환경의 자기점검 1 회분으로 인정한다. 효력은 옵션 v2 를 새로 봉인하는 3 단계 전까지다 (D6 — 3 단계에서 새 check).
3. **환경 결속 정정 기록** (`docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md` · `{s['files']['bms-balancing/docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md'][:8]}…`) 은 고치지 않는다. 그 기록의 "통과시키려고 다시 설치 · 고치기 · 다른 경로로 바꾸는 일은 하지 않는다" 는 승인 없는 재설치를 막는 규칙이고, 2a 는 그 기록이 같은 자리에서 요구하는 "새 C4-ENV 승인" 을 따로 받아 한 재구축이다.
4. **쓰기 직전마다 게이트를 다시 부른다 (제안):** 그 정정 기록의 확인 범위는 C4-A 의 `b1` · `b2` · `c` 로 적혀 있으므로, 2b 요청서가 2b 의 각 실행 직전에도 같은 확인을 쓴다고 범위를 넓혀 적는다. 하나라도 다르면 그 단계에 들어가지 않고 이 결속은 무효다.
5. **환경은 이 컨테이너 안에만 있다.** 컨테이너가 바뀌어 `SP₀` 가 없어지면 (11 월 환경이 그렇게 없어졌다 — 요청서 v1 §1) 결속은 무효이고 새 승인이 필요하다. 이 실행기는 `E2` 가 이미 있으면 시작을 거부하므로, 그때는 폴더 이름을 바꾼 새 요청이 필요하다.
6. 재결속은 2b 의 구현 · 시험, 옵션 v2, C4-A, C4-B, 실자료의 승인이 아니다.

## §9 복원 규칙 6 항 (원장 §38) ↔ 이번 증거

| 규칙 | 이번 증거 |
|---|---|
| 1 interpreter · 절대 경로 · OS / libc / 수치 라이브러리 · 도구 sha · argv / cwd · 유효 환경 고정 | §2 행 1 · 2 · 9 · 15 (11 월과 같은 interpreter · 같은 경로 문자열) · 도구 넷 sha · 단계 meta |
| 2 설치 전 wheel 32 + ensurepip 2 대조 · 출처 설정 제한 | S0 `bundled` · S4a / S4b 정확 집합 (설치 전) · S2 · S3 argv `--index-url https://pypi.org/simple` · extra index · find-links 0 · 설치는 `--no-index` · 자식 env 에서 `PIP_*` 는 `PIP_CERT` 와 실행기가 넣은 `PIP_CONFIG_FILE=/dev/null` 만 |
| 3 RECORD 30 + 4 원문 · 해시 있는 행 = 설치 바이트 · `pytest_t` 따로 | §2 행 5 · 6 · 7 · §5 의 5 · 6 · 7. 전체 환경의 바이트 동일이라고 부르지 않는다 |
| 4 emit 1 + check 1 · 봉인 11 파일 정확히 같음 · 수용 봉인 그대로 · 따로 승인한 출력 위치 | S7 1 회 (`R/probe_emit` · 저장소 밖) · S8 1 회 · §4 의 11 / 11 · 옛 봉인 tree 그대로 |
| 5 경로 · 1 회 · 1,800 s · 2,000,000,000 B · S10 포함 단일 원점 · 실패하면 중지 | precheck 1 · run 1 · 재시도 0 · {a['total']['end_rel']} s · {a['disk']['after_commit']:,} B · 원점 하나 · 정지 없음 |
| 6 별도 사용자 승인 뒤에만 | 원장 §203 |

## §10 관측 (판정 밖) · 남는 위험

- **CPU** — 요청서 v1 을 쓸 때는 Intel Xeon @ 2.30GHz × 4, 실행한 날은 @ 2.10GHz × 4 로 보인다 (컨테이너가 {gate['observed']['boot_utc'][:19]}Z 에 다시 켜짐). 11 월 CPU 는 기록이 없다. Sobol 과 합성 COBYQA 의 결과가 바이트로 같으므로 (행 10 · 11) 이 표에서 CPU 의 영향은 보이지 않는다.
- **파일 호스트 (간접)** — `Downloading` 줄 S2 {len(dl['02_download_science'])} · S3 {len(dl['03_download_test'])} 이 모두 파일 이름 꼴이다 (URL 꼴 0). pip 이 처리한 링크의 호스트가 `files.pythonhosted.org` 라는 뜻이고, redirect 뒤의 최종 호스트나 프록시의 실제 접속은 아니다.
- **자식 env** — 뺀 이름은 단계마다 meta 에 있고 모든 단계에서 같다 (비밀 꼴 {len(rm['removed_secret_names'])} · CA {len(rm['removed_ca_names'])} · `PIP_CONFIG_FILE` · `PYTHON*` {len(rm['removed_py_names'])} · `SSLKEYLOGFILE` {len(rm['removed_log_names'])}). 값은 적지 않는다.
- **남는 위험 (그대로)** — ensurepip 의 pip wheel 을 바꾼 주체와 원래 출처는 확인하지 못했다 (원장 §138 에서 수용). 이번에도 11 월과 같은 바이트라는 것만 말할 수 있다.
- **남는 위험 (경로)** — `SP₀` 는 이 세션의 하네스 폴더 아래에 있고, 그 폴더를 언제 정리하는지는 확인하지 못했다. 경로 문자열이 같으므로 경로만 보고는 11 월 환경과 이번 환경을 가를 수 없다 — 이번 것은 `E2` 의 기록과 시각으로 가른다 (요청서 v1 §3-2).
- **하지 않은 것** — 재시도 · 정리 · 새 봉인 · 옵션 변경 · pytest · 변이 시험 · C5 재측정 · REIL 원자료 · `util_LFP.py` · C4-A · C4-B · COMSOL. 실행 뒤 재구축 venv 를 부르지 않았다.

## §11 질문 (결과 검토 · 요청 ID `REIL-C4ENV-REBUILD-RESULT` · 새 지적 ID `CI-`)

| # | 질문 | 우리 안 |
|---|---|---|
| R1 | §0–§7 의 표와 수가 기록 (`E2` · `E2_after` · `NE` · `NS`) 과 맞는가 | 맞다고 본다 |
| R2 | 같아야 하는 14 행이 모두 같고 설명 안 된 차이가 0 이라는 결론이 맞는가 — 재구축한 환경을 11 월 봉인 환경의 복원으로 수용해도 되는가 | 된다고 본다 (§2 끝의 한계를 붙여서) |
| R3 | 실행이 승인 범위를 지켰는가 (precheck 1 · run 1 · 재시도 0 · 새 봉인 0 · 옵션 변경 0 · 쓰는 자리 · 네트워크 단계 둘 · 한도 · 커밋 = `E2` 뿐) | 지켰다고 본다 |
| R4 | §8 의 재결속 문장 · check 1 회 인정 · 정정 기록을 그대로 두는 것이 맞는가 (요청서 v1 Q7) | 맞다고 본다 |
| R5 | "2b 의 각 실행 직전 게이트 rc 0" 과 "컨테이너가 바뀌면 무효 · 새 승인" 이면 결속의 유효 조건으로 충분한가 | 충분하다고 본다 |
| R6 | 남는 지적이 문구뿐이면 조건부 수용 (`ACCEPT_IF`) 으로 답해 줄 수 있는가 | 조건은 재결속 전에 문서 정정 1 회로 반영한다 |
"""
doc = doc.replace("@@NOK@@", str(n_ok)); OUT.write_text(doc, encoding="utf-8"); print(f"확인 {n_ok} 건 통과 · {len(doc.encode()):,} B · {doc.count(chr(10))} 줄 · {H(doc.encode())}")
