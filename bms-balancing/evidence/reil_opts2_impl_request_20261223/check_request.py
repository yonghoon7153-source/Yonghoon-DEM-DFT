"""요청서 `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v1_20261223.md` 의 인용 확인 — 표준 라이브러리만 · 읽기만 · 저장소 코드 import 0 · venv 0.

보는 것
  1. 요청서가 적은 sha256 · 크기 = 지금 파일의 바이트
  2. 요청서가 적은 줄 번호에 그 내용이 실제로 있는가 (줄 범위 안에서 정규식으로 찾는다)
  3. 요청서의 숫자 = `design_calc.out.txt` 의 숫자
  4. 시험 표의 이름 수 · 매개변수 수 · COBYQA 호출의 합
  5. (선택) COBYQA 원문의 sha256 과 줄 — `--cobyqa <scipy/_lib/cobyqa 폴더>` 를 줄 때만

쓰기: python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_20261223/check_request.py [--cobyqa DIR] [--req 요청서 사본]
"""
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BMS = HERE.parents[1]
REQ = BMS / "docs" / "REIL_COBYQA_OPTS_IMPL_REQUEST_v1_20261223.md"
OUT = HERE / "design_calc.out.txt"
if "--req" in sys.argv:                                  # 이 도구가 틀린 요청서를 잡는지 볼 때만
    REQ = Path(sys.argv[sys.argv.index("--req") + 1])
bad, n_ok = [], 0


def ok(cond, what):
    global n_ok
    if cond:
        n_ok += 1
    else:
        bad.append(what)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def flat(s):
    return re.sub(r"[`*]", "", s)


req = REQ.read_text(encoding="utf-8")

# 1 -------------------------------------------------------------------- 고정 식별 (파일 · 크기 · sha256)
PINS = [
    ("scripts/reil_c6_profile.py", 15915, "408afc4bb5eb1069583b955e0eb6215bf48dd9259ad474c230549d1b3642df5d"),
    ("scripts/reil_c5_pilot.py", 47164, "73bee8dc412b39863afb64b70bc128cbecee2075a3a17914fc7288f353ef11a6"),
    ("scripts/reil_c4_e3a.py", 32311, "33b855378fb76634eb314f8cfb0428151ce1ec8b9045bc8447d8e17354a41ac3"),
    ("scripts/reil_c4_h.py", 72864, "7c614cd1a5d2e8e1720339385b63f235c4fa328a7b25a53e094c689a82e9209a"),
    ("scripts/reil_c4_hb.py", 85307, "8b8477238290cb35491c060b231031b79b277098bae1c0e7e48621d720a5aa9d"),
    ("scripts/reil_c4a_run.py", 137867, "90319a15ad36d1ea90f884d23b6d06a6e4cc024f3a1cf0e9e35039e9a0851d4d"),
    ("scripts/reil_c4a_launch.py", 74614, "69f996ae81fb1f469e1f7e1739e7a5f6f298f7c3f3ec62bb6cdd46a95c5c442d"),
    ("scripts/reil_c4a_env_gate.py", 21268, "ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9"),
    ("docs/REIL_C4_ENV_REBUILD_RESULT_CORRECTION_20261223.md", 13926, "a5bc81b6aed584eb154eb78a603ba24b0a3ebb90945e2d6946702fb96951ce36"),
    ("reil_c6_rebuild_20261124/MANIFEST.json", 954, "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e"),
    ("reil_c6_rebuild_20261124/COBYQA_OPTIONS.json", 2823, "0317d11b240a948f86b75f049a75cef59a6673a7585fb32f8257901d99b9ee14"),
    ("reil_c4_arrays_20261013/MANIFEST.json", None, "861c33aceb40befd3f707f2aa0b53fe159031f75766e91fff765666254d8b06c"),
    ("evidence/reil_opts2_impl_request_20261223/expected_v2_COBYQA_OPTIONS.json", 2924, "c678341e71db1818379304dbc0fde9e517643f9e4dddf97ebd48f3188478acff"),
    ("evidence/reil_opts2_impl_request_20261223/expected_v2_MANIFEST.json", 954, "dc4a6d04b23ea839d8a11080299811cdc0920ceacd67f72b1155c5128138d473"),
    ("docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v2_20261215.md", None, "4c87812c1e69af6b9e6a27c0db954ac4f451793f0b658854fa3485bd5fbff5f8"),
    ("tests/c4a_callcount.py", None, "d89160914b03fd4db6f875cba38253cc60495ab75c1d6669dc8dd5efa290c90a"),
    ("docs/REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt", None, "bfe8c3f3448c029bd02293a8f01388a5861c13b8145d432b3de8793ef1dfc2cd"),
    ("evidence/reil_c4a_impl_20261208/b0/ALLOW_A_TABLE.json", None, "dd58887f"),
]
# 오프라인 묶음에는 util 사본이 없다 — 있을 때만 본다
UTIL = ("reviews/prereview_pybamm_reil_20261003/external/util_LFP.py.txt", 32909, "bdf78273")
for rel, size, want in PINS + ([UTIL] if (BMS / UTIL[0]).is_file() else []):
    b = (BMS / rel).read_bytes()
    ok(sha(b).startswith(want), f"sha256 {rel}: {sha(b)}")
    ok(size is None or len(b) == size, f"크기 {rel}: {len(b)}")
    ok(want[:8] in req, f"요청서에 {rel} 의 sha256 머리 {want[:8]} 가 없다")
    ok(size is None or f"{size:,}" in req, f"요청서에 {rel} 의 크기 {size} 가 없다")
for full in re.findall(r"`([0-9a-f]{64})`", req):
    known = [w for _, _, w in PINS] + ["2c63e4d2d7a8541b1edb96e421e3e494580e507a3add59db28b5e1e20c598520"]
    ok(full in known, f"요청서의 sha256 {full} 를 이 도구가 모른다")

# 2 -------------------------------------------------------------------- 줄 인용 (파일 · 첫 줄 · 끝 줄 · 그 안에 있어야 할 것)
C6, C5, E3A, H = "scripts/reil_c6_profile.py", "scripts/reil_c5_pilot.py", "scripts/reil_c4_e3a.py", "scripts/reil_c4_h.py"
HB, RUN, LA = "scripts/reil_c4_hb.py", "scripts/reil_c4a_run.py", "scripts/reil_c4a_launch.py"
T0B2, TA, T5, T6 = "tests/test_reil_c4_0b2.py", "tests/test_reil_c4a.py", "tests/test_reil_c5_pilot.py", "tests/test_reil_c6_profile.py"
LINES = [
    (C6, 32, 33, r"^COBYQA_OPTIONS = \{.*\n.*\"initial_tr_radius\": 1\.0"), (C6, 149, 149, r"^def cobyqa_options\(\)"),
    (C6, 156, 156, r"for name, value in COBYQA_OPTIONS\.items\(\)"), (C6, 167, 167, r"\"main\.py\", \"problem\.py\", \"framework\.py\", \"settings\.py\""),
    (C6, 171, 171, r"options=dict\(COBYQA_OPTIONS\)"), (C6, 222, 228, r"^def emit\(out: Path\)"), (C6, 237, 242, r"^def check\(sealed: Path\)"),
    (C6, 254, 260, r"sys\.argv\[1\] not in \(\"emit\", \"check\"\)"),
    (C5, 54, 54, r"^OPTIONS = dict\(prof\.COBYQA_OPTIONS\)"), (C5, 658, 658, r"^def env_identity\(\*, venv, sealed=SEALED, options=OPTIONS"),
    (C5, 688, 697, r"implementation_files_sha256"), (C5, 845, 845, r"env_identity\(venv=venv\)"),
    (E3A, 427, 443, r"^def identity\("), (E3A, 431, 433, r"c5\.env_identity\)\(venv=venv, sealed=seal\)"),
    (H, 74, 75, r"^OPTIONS = dict\(c5\.OPTIONS\).*\n^DRY_OPTIONS = dict\(c5\.DRY_OPTIONS\)"), (H, 751, 751, r"^_ROW_KEYS = "),
    (H, 807, 807, r"^def _run_local\("), (H, 820, 820, r"acc\[\"row\"\] = row"), (H, 824, 825, r"def fun\(x\):\n\s+count\[\"n\"\] \+= 1"),
    (H, 1144, 1144, r"e3a\.identity\("), (HB, 1422, 1422, r"e3a\.identity\("),
    (RUN, 12, 13, r"REIL_C4A_V4_ENV_BINDING_CORRECTION"), (RUN, 83, 84, r"^SEAL = .*\n^SEAL_MANIFEST_SHA256 = \"44e7900e"),
    (RUN, 104, 104, r"^IMPL_REQUEST\b"), (RUN, 113, 113, r"^STORE_A_KEYS = "), (RUN, 114, 114, r"reil-c4a-store-a-v1"), (RUN, 123, 123, r"reil-c4a-end-record-v1"),
    (RUN, 1327, 1364, r"^def _completed_errors\("), (RUN, 1367, 1367, r"^def row_integrity_a\("), (RUN, 1480, 1490, r"^def publish_store_a\("),
    (RUN, 1511, 1511, r"^def load_store_a\("), (RUN, 1730, 1730, r"e3a\.identity\("), (RUN, 1764, 1774, r"options = dict\(h\.OPTIONS\)"),
    (RUN, 1765, 1771, r"c5\.check_options\("), (RUN, 1788, 1788, r"\"implementation_basis\": \{\"path\": IMPL_REQUEST"), (RUN, 1795, 1795, r"\"options\": \{\"sealed_sha256\""),
    (RUN, 1803, 1803, r"\"header\": header, .*\"rehash\": lambda"), (RUN, 1849, 1849, r"pub = publish_store_a\("), (RUN, 1901, 1901, r"END_SCHEMA"),
    (LA, 9, 9, r"reil_c6_rebuild_20261124"), (LA, 51, 52, r"^SEAL = .*\n^SEAL_MANIFEST_SHA256 = "), (LA, 54, 54, r"d550457a|LOCK"),
    (LA, 57, 58, r"reil_c6_profile\.py.*15_915"), (LA, 66, 66, r"^IMPL_REQUEST = "), (LA, 77, 78, r"^FRAME_RELPATHS = "), (LA, 963, 964, r"IMPL_REQUEST"),
    (LA, 46, 46, r"scratchpad"), ("scripts/reil_c4a_env_gate.py", 31, 31, r"scratchpad"), ("docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt", 35, 35, r"scratchpad"),
    ("docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt", 50, 50, r"^EVIDENCE_NAME_A = "), ("scripts/reil_c4e1_launch.py", 93, 94, r"408afc4b"),
    (T0B2, 201, 236, r"^def test_b0_1_"), (TA, 75, 75, r"^def _done\("), (TA, 184, 184, r"^def _prep\("), (TA, 909, 909, r"publish_store_a\("),
    (TA, 918, 918, r"publish_store_a\("), (TA, 926, 926, r"publish_store_a\("), (T5, 342, 342, r"pl\.env_identity\(venv=sys\.prefix, sealed=sealed, impl_root=impl\)"),
    (T6, 108, 108, r"^def _fake_emit\(out\)"), (T6, 151, 151, r"\"cobyqa_options\", lambda: "),
]
cache = {}
for rel, a, b, rx in LINES:
    ls = cache.setdefault(rel, (BMS / rel).read_text(encoding="utf-8").split("\n"))
    ok(re.search(rx, "\n".join(ls[a - 1:b]), re.M) is not None, f"줄 인용 {rel}:{a}–{b} 에 /{rx}/ 가 없다: {ls[a - 1][:90]!r}")
    cite = f":{a}" if a == b else f":{a}–{b}"
    ok(cite in req or f":{a}" in req, f"요청서에 인용 {rel}{cite} 가 없다")

# 3 -------------------------------------------------------------------- 숫자 = design_calc.out.txt
out = OUT.read_text(encoding="utf-8")
print("design_calc.out.txt sha256", sha(OUT.read_bytes()))
r10 = [ln for ln in out.split("\n") if ln.startswith("    r 1.0:")]
r01 = [ln for ln in out.split("\n") if ln.startswith("    r 0.1:")]
ok(len(r10) == 2 and all("고유 x_base 59 / 128" in x and "무이동 행 0 / 128" in x and "두 seed 에 같이 있는 점 23" in x for x in r10), "r 1.0 의 59 · 0 · 23")
ok(len(r01) == 2 and all("고유 x_base 128 / 128" in x and "무이동 행 88 / 128" in x and "두 seed 에 같이 있는 점 0" in x for x in r01), "r 0.1 의 128 · 88 · 0")
ok("r 1.0 → 서로 다른 시작점 59 · 안 옮긴 행 0 · 두 seed 에 같이 있는 점 23" in req and "r 0.1 → 128 · 88 · 0" in req, "§3-2 첫 행")
ok(all("옮긴 좌표 49 (정규화 거리 0.00110318 – 0.0498897)" in x for x in r01) and "512 가운데 49" in req and "0.0011 – 0.0499" in req, "옮긴 좌표 49")
un = [re.search(r"무이동 좌표 (\d+) 가운데 원 단위 값이 다른 것 (\d+) \(최대 ([0-9.]+e-\d+)\)", x) for x in r01]
ok(all(un) and [(m.group(1), m.group(2), m.group(3)) for m in un] == [("463", "16", "1.39e-17"), ("463", "5", "5.55e-17")], "원 단위 비교의 오탐 16 + 5")
ok("926 (463 + 463) 가운데 21 (16 + 5)" in req and "5.55e-17" in req, "§3-2 의 오탐 문구")
ok("글자 그대로 비교면 '옮김' 4 · 요청서 §4-3 의 규칙이면 '옮김' 0 · x_base 가 경계값과 같은 것 12" in out, "경계점 16 의 4 · 0 · 12")
ok("16 가운데 4 — 예: 0.6 → 0.6000000000000001" in req and "하한 0.6: 정규화" in out and "x_base 0.6000000000000001" in out, "§9 의 1 ULP 예")
ok("r 1/10: 서로 다른 상 183" in out and "r 1: 서로 다른 상 3 " in out and "서로 다른 상 183 (r 1.0 이면 3)" in req, "격자의 상 183 · 3")
ok(out.count("점 48 (좌표 4 × 갈림값 4 × 셋)") == 2 and "(좌표 4 × 4 × 3 = 48)" in req, "갈림값 점 48")
ok("STORE_A (phase_a → unit → 행)" in out and "약 2.94 MB" in out and "약 2.79 MB" in out and "약 2.94 MB" in req and "약 2.79 MB" in req, "행이 커지는 양")
ok("expected_v2_COBYQA_OPTIONS.json 의 바이트와 같음: True" in out and "expected_v2_MANIFEST.json 의 바이트와 같음: True" in out, "사전 등록 바이트")

# 4 -------------------------------------------------------------------- 시험 표
rows = re.findall(r"^\| `(test_[a-z0-9_]+)` \| ([^|]+) \| ([^|]+) \| (\d+) \| ([^|]+) \|$", req, re.M)
names = [r[0] for r in rows]


def n_params(cell):
    cell = cell.strip()
    if cell == "—":
        return 1
    n = 1
    for x in re.findall(r"\d+", cell):
        n *= int(x)
    return n


ids = sum(n_params(r[1]) for r in rows)
k1 = sum(n_params(r[1]) * int(r[3]) for r in rows)
print("새 시험 함수", len(names), "· 시험 이름", ids, "· COBYQA 호출의 합", k1)
ok(len(names) == len(set(names)), "시험 이름이 겹친다")
ok(f"모두 {ids} 이다" in req, f"시험 이름 수 {ids} 가 본문과 다르다")
ok(f"**{k1}**" in req, f"COBYQA 호출의 합 {k1} 이 본문과 다르다")
t2 = sum(n_params(r[1]) * int(r[3]) for r in rows if r[0].startswith("test_t02_"))
ok(f"T2 의 {t2} 점" in req, f"T2 의 점 수 {t2} 가 본문과 다르다")
for t in ("T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8"):
    ok(any(n.startswith(f"test_t0{t[1]}_") for n in names), f"{t} 의 시험이 없다")
for ad in ("AD1", "AD2", "AD3", "AD4", "AD5"):
    ok(len(re.findall(rf"^\| `{ad}` \|", req, re.M)) == 1, f"{ad} 의 행이 하나가 아니다")

# 5 -------------------------------------------------------------------- COBYQA 원문 (선택)
if "--cobyqa" in sys.argv:
    d = Path(sys.argv[sys.argv.index("--cobyqa") + 1])
    for n, w in (("main.py", "c33d0cda"), ("problem.py", "4a23e09a"), ("framework.py", "94878a0a"), ("settings.py", "a207e24a"),
                 ("models.py", "2c63e4d2d7a8541b1edb96e421e3e494580e507a3add59db28b5e1e20c598520"), ("utils/math.py", "6de4fe4e"),
                 ("../../optimize/_cobyqa_py.py", "ff37a382"), ("../../optimize/_minimize.py", "5afd3ecb")):
        b = (d / n).read_bytes()
        ok(sha(b).startswith(w), f"COBYQA {n} sha256 {sha(b)}")
        ok(w[:8] in req, f"요청서에 COBYQA {n} 의 {w[:8]} 가 없다")
    pr = (d / "problem.py").read_text(encoding="utf-8").split("\n")
    mo = (d / "models.py").read_text(encoding="utf-8").split("\n")
    ma = (d / "utils" / "math.py").read_text(encoding="utf-8").split("\n")
    for ls, a, b, rx in ((pr, 689, 701, r"tol = get_arrays_tol\(bounds\.xl, bounds\.xu\)"), (ma, 28, 33, r"return 10\.0 \* EPS \* max\(size, 1\.0\) \* weight"),
                         (pr, 703, 710, r"self\._x0 = self\._bounds\.project\("), (pr, 728, 760, r"self\._x0 = \(self\._x0 - self\._scaling_shift\) / self\._scaling_factor"),
                         (mo, 33, 43, r"max_radius = 0\.5 \* np\.min\("), (mo, 45, 67, r"self\._x_base = np\.copy\(pb\.x0\)"), (mo, 45, 67, r"close_xu_idx"),
                         (pr, 1144, 1150, r"\(x \* self\._scaling_factor")):
        ok(re.search(rx, "\n".join(ls[a - 1:b])) is not None, f"COBYQA 원문 :{a}–{b} 에 /{rx}/ 가 없다")
    print("COBYQA 원문 확인함")

print("확인", n_ok, "· 문제", len(bad))
for x in bad:
    print("문제:", x)
sys.exit(1 if bad else 0)
