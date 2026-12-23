"""주 세션 — 11 월 기록 (NE · NS) → 이번 재구축 기록 (E2) 차이표 (요청서 v1 §4-2 의 17 행) 를 기록 파일에서 계산한다 (읽기만 · 재구축 venv 를 부르지 않음).
usage: python3 -I compare_nov_new.py [REPO]   — 저장소에 있는 파일만 본다 (행 16 의 CPU 한 줄만 지금 기계의 /proc/cpuinfo)."""
import hashlib, json, re, sys
from pathlib import Path
R = Path(sys.argv[1] if len(sys.argv) > 1 else "/home/user/Yonghoon-DEM-DFT") / "bms-balancing"
N, E, NS, OE = R / "evidence/reil_c4_env_20261124", R / "evidence/reil_c4_env_rebuild_20261215", R / "reil_c6_rebuild_20261124", R / "evidence/reil_c4_env_20261013"
NA, EA = Path(str(N) + "_after"), Path(str(E) + "_after")
j = lambda p: json.loads(p.read_text(encoding="utf-8")); sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest(); bad = []
def row(n, name, ok, old, new, kind="같음"):
    if ok is False: bad.append(n)
    print(f"{n:>2} {'OK ' if ok else ('BAD' if ok is False else '기록')} {name} | 11월: {old} | 이번: {new} | {kind}")
o, s = j(N / "00_s0_precheck.json"), j(E / "00_s0_precheck.json")
row(1, "interpreter 11 칸", o["interpreter"] == s["interpreter"], f"{o['interpreter']['version']} {o['interpreter']['sha256'][:8]}", f"{s['interpreter']['version']} {s['interpreter']['sha256'][:8]}")
deb = {k: v["stdout"] for k, v in s["deb"].items()}
row(2, "deb 3 · dpkg -V · 원본 sha 2", deb == o["deb"] and all(v["rc"] == 0 for v in s["deb"].values()) and s["dpkg_verify"]["stdout"] == o["dpkg_verify"]["stdout"] and s["dpkg_verify"]["rc"] == o["dpkg_verify"]["rc"] == 0 and s["source_sha"] == o["source_sha"], sorted(set(o["deb"].values())), sorted(set(deb.values())))
b0, b1 = N / "00_bundled_check.json", E / "00_bundled_check.json"
row(3, "ensurepip 묶음 2 (보고 바이트)", j(b1)["allowed_only"] is True and j(b1)["problems"] == [] and sha(b0) == sha(b1), sha(b0)[:8], sha(b1)[:8])
f = lambda p: sorted((x["name"], x["size"], x["sha256"]) for x in j(p)["files"])
ws = [(f(E / a), f(N / a), f(OE / b)) for a, b in (("04a_wheels_science.json", "04_artifacts_science.json"), ("04b_wheels_test.json", "04_artifacts_test.json"))]
row(4, "wheel 과학 28 · 시험 4 (이름 · 크기 · sha)", all(a == b == c for a, b, c in ws) and [len(a) for a, *_ in ws] == [28, 4], [len(b) for _, b, _ in ws], [len(a) for a, *_ in ws])
same = tot = lines = 0
for d in ("09_records", "09_test_tool_records"):
    a, b = {p.name: p.read_bytes() for p in (N / d).iterdir()}, {p.name: p.read_bytes() for p in (E / d).iterdir()}
    tot += len(set(a) | set(b)); same += sum(a.get(k) == b.get(k) for k in set(a) | set(b)); lines += sum(x.count(b"\n") for x in b.values())
row(5, "RECORD 원문 34 (바이트)", same == tot == 34, "34 파일", f"{same} / {tot} 같음 · {lines:,} 행")
r0, r1, g, h = j(N / "09a_records.json"), j(E / "09a_records.json"), j(E / "09d_env_gate.json"), j(E / "09e_hashless_rows.json")
hr = lambda r: sum(d["hashed_rows_checked"] for d in r["dists"].values()); hl = sum(a["rows_hashless"] for a in h["areas"].values())
row(6, "해시 있는 행 = 설치 바이트", hr(r0) == hr(r1) == g["checks"]["installed"]["info"]["hashed_rows_checked"] == 7657 and r1["problems"] == [] and sha(N / "09a_records.json") == sha(E / "09a_records.json"), f"{hr(r0):,}", f"{hr(r1):,} (게이트도 {g['checks']['installed']['info']['hashed_rows_checked']:,}) · 해시 없는 행 {hl:,} · 합 {hr(r1) + hl:,}")
u = lambda r: [r["observations"][k]["files_not_in_any_record"] for k in ("science", "test_tools")]
row(7, "RECORD 밖 파일 (과학 · 시험)", u(r1) == u(r0) == [0, 0] == [g["checks"]["unlisted"]["info"][k]["count"] for k in ("science", "test_tools")], u(r0), u(r1))
c = {x["name"]: x for x in j(E / "09c_probe_vs_seal.json")["compare"]["rows"]}; ns = {p.name: sha(p) for p in NS.iterdir() if p.is_file()}
eq = lambda *names: all(c[k]["same"] is True and c[k]["probe"]["sha256"] == c[k]["seal"]["sha256"] == ns[k] for k in names)
npy = sorted(k for k in ns if k.endswith(".npy"))
row(8, "REIL_C6.lock.txt", eq("REIL_C6.lock.txt"), ns["REIL_C6.lock.txt"][:8], c["REIL_C6.lock.txt"]["probe"]["sha256"][:8])
row(9, "PROFILE.json", eq("PROFILE.json"), ns["PROFILE.json"][:8], c["PROFILE.json"]["probe"]["sha256"][:8])
opt = j(NS / "COBYQA_OPTIONS.json"); og = j(E / "09c_probe_vs_seal.json")["options_guard"]
row(10, "COBYQA_OPTIONS.json (옵션 변경 0)", eq("COBYQA_OPTIONS.json") and og["problems"] == [] and og["expect"]["planned"] == "1.0", ns["COBYQA_OPTIONS.json"][:8], f"{c['COBYQA_OPTIONS.json']['probe']['sha256'][:8]} · initial_tr_radius {og['expect']['planned']}")
row(11, "SOBOL_PHASE_A.json · npy 6", eq("SOBOL_PHASE_A.json", *npy) and len(npy) == 6, ns["SOBOL_PHASE_A.json"][:8] + " · " + " ".join(ns[k][:8] for k in npy), f"{1 + len(npy)} / 7 같음")
row(12, "MANIFEST.json · 봉인 11 파일", eq(*ns) and set(ns) == set(c) and len(c) == 11, ns["MANIFEST.json"][:8], f"{c['MANIFEST.json']['probe']['sha256'][:8]} · {sum(x['same'] for x in c.values())} / 11 같음")
t0, t1 = (N / "08_check.stdout.log").read_text(), (E / "08_check.stdout.log").read_text()
row(13, "프로필 스크립트 check (옛 봉인 대상)", t1.strip() == "check OK" and j(E / "08_check.meta.json")["rc"] == 0, t0.strip(), t1.strip())
row(14, "환경 게이트 8", g["ok"] is True and len(g["checks"]) == 8 and all(v["ok"] and v["n_problems"] == 0 for v in g["checks"].values()) and j(E / "09d_env_gate.meta.json")["rc"] == 0, "0 회차 rc 0 (원장 §150)", f"rc 0 · {sum(v['ok'] for v in g['checks'].values())} / 8 (" + " · ".join(sorted(g["checks"])) + ")")
v0, v1 = j(N / "01_venv.meta.json")["argv"], j(E / "01_venv.meta.json")["argv"]
row(15, "경로 문자열 SP0/reil_env18", v0 == v1, v0[-1][-40:], v1[-1][-40:], "같음 (다시 만든 문자열)")
cpu = next((x.split(":", 1)[1].strip() for x in Path("/proc/cpuinfo").read_text().split("\n") if x.startswith("model name")), "?")
nm = {k: (sorted(set(o["env_names"][k]) - set(s["env_names"][k])), sorted(set(s["env_names"][k]) - set(o["env_names"][k]))) for k in o["env_names"]}
row(16, "호스트 (판정 밖)", None, f"PIP_CERT {o['pip_cert']['size']:,} B {o['pip_cert']['sha256'][:8]} · 여유 {o['free_bytes']:,} B · 커널 · CPU 기록 없음", f"PIP_CERT {s['pip_cert']['size']:,} B {s['pip_cert']['sha256'][:8]} · 여유 {s['free_bytes']:,} B · 커널 {g['observed']['uname_release']} · 부팅 {g['observed']['boot_utc'][:19]}Z · CPU {cpu} · 이름 집합 차이 {({k: v for k, v in nm.items() if v != ([], [])})}", "기록만")
a0, a1, o1 = j(NA / "11_after_commit.json"), j(EA / "11_after_commit.json"), j(EA / "harness_run/outer_return.json"); st = lambda d: {x["step"]: (x["rc"], x["elapsed_s"]) for x in j(d / "10_end.json")["steps"]}
row(17, "시간 · 디스크 · 단계 rc · 바깥 반환", a1["ok"] is True and a1["total"]["within"] and a1["disk"]["within"] and a1["s10"]["within"] and all(r == 0 for r, _ in st(E).values()) and o1["rc"] == o1["rc_runner"] == 0, f"{a0['total']['end_rel']} s · {a0['disk']['after_commit']:,} B", f"{a1['total']['end_rel']} s / 1,800 · {a1['disk']['after_commit']:,} B / 2,000,000,000 · 단계 {len(st(E))} 모두 rc 0 · 하네스 rc 0 ({o1['elapsed_s']} s)", "한도 안")
print("\n단계별 걸린 시간 (s) | 11월 | 이번"); [print(f"  {k} | {st(N).get(k, ('', '—'))[1]} | {v[1]}") for k, v in st(E).items()]
print("\n디스크 표본 (B):", " · ".join(f"{d['label']} {d['du_sb_total']:,}" for d in j(E / "10_end.json")["disk"]), f"· 커밋 뒤 {a1['disk']['after_commit']:,}")
dl = {n: re.findall(r"(?m)^\s*Downloading (\S+)", (E / f"{n}.stdout.log").read_text()) for n in ("02_download_science", "03_download_test")}
print("파일 호스트 관측 (간접):", {k: (len(v), "URL 꼴", sum("://" in x for x in v)) for k, v in dl.items()}); print("\n다른 것 (판정 행)", bad); sys.exit(bool(bad))
