"""요청서 `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v3_20261223.md` 의 인용 확인 — 표준 라이브러리만 · 읽기만 · 실행기와 시험 코드 import 0 · venv 0.

보는 것
  1. 요청서가 적은 sha256 · 크기 = 지금 파일의 바이트. 요청서에 나오는 모든 sha256 (64 자리와 앞 8 자리) 을 이 도구가 아는가
  2. 요청서가 적은 줄 번호에 그 내용이 실제로 있는가. 요청서에 나오는 모든 줄 번호가 확인 목록에 들어 있는가
  3. 요청서의 숫자 = 계산의 출력 (v1 의 design_calc · v2 의 design_calc_v2 · 이 폴더의 judge_model_v3 · field_table_v3)
  4. 판정기 규칙의 번호 · 이름 · 차례 = 모형 (judge_model_v3.py). 거부 경우의 표 (걸리는 확인 · 함께 바꾸는 것) · 정상 기록의 이름 = 모형
  5. 시험 표의 이름 수 · 매개변수 수 · 경우 이름의 수 · COBYQA 호출의 합 · 실행 목록의 합
  6. 닫힘 대조표 (원장 §215 의 18 줄 · §211 의 28 줄 · 두 창의 지적 ID · 적은 이름이 본문에 있는가) · 1저자가 확정할 것 · 단계 표가 빠짐없는가
  7. REQUEST_v2_to_v3.diff = 두 판의 차이
  8. (선택) COBYQA 원문의 sha256 과 줄 — `--cobyqa <scipy/_lib/cobyqa 폴더>` 를 줄 때만

쓰기: python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v3_20261223/check_request.py [--cobyqa DIR] [--req 요청서 사본] [--write-diff]
--write-diff 는 REQUEST_v2_to_v3.diff 를 적는다. 없으면 커밋된 것과 같은지 본다."""
import ast
import difflib
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BMS = HERE.parents[1]
REQ = BMS / "docs" / "REIL_COBYQA_OPTS_IMPL_REQUEST_v3_20261223.md"
REQ_V2 = BMS / "docs" / "REIL_COBYQA_OPTS_IMPL_REQUEST_v2_20261223.md"
V1 = BMS / "evidence" / "reil_opts2_impl_request_20261223"
V2 = BMS / "evidence" / "reil_opts2_impl_request_v2_20261223"
EV3 = "evidence/reil_opts2_impl_request_v3_20261223/"
if "--req" in sys.argv:                                  # 이 도구가 틀린 요청서를 잡는지 볼 때만
    REQ = Path(sys.argv[sys.argv.index("--req") + 1])
bad, n_ok, skipped = [], 0, []


def ok(cond, what):
    global n_ok
    if cond:
        n_ok += 1
    else:
        bad.append(what)


def sha(b):
    return hashlib.sha256(b).hexdigest()


req = REQ.read_text(encoding="utf-8")
print("요청서", len(req.encode("utf-8")), "B sha256", sha(REQ.read_bytes()))

# 1 -------------------------------------------------------------------- 고정 식별 (파일 · 크기 · sha256)
PINS = [
    ("scripts/reil_c6_profile.py", 15915, "408afc4bb5eb1069583b955e0eb6215bf48dd9259ad474c230549d1b3642df5d"),
    ("scripts/reil_c5_pilot.py", 47164, "73bee8dc412b39863afb64b70bc128cbecee2075a3a17914fc7288f353ef11a6"),
    ("scripts/reil_c4_e3a.py", 32311, "33b855378fb76634eb314f8cfb0428151ce1ec8b9045bc8447d8e17354a41ac3"),
    ("scripts/reil_c4_h.py", 72864, "7c614cd1a5d2e8e1720339385b63f235c4fa328a7b25a53e094c689a82e9209a"),
    ("scripts/reil_c4_hb.py", 85307, "8b8477238290cb35491c060b231031b79b277098bae1c0e7e48621d720a5aa9d"),
    ("scripts/reil_c4a_run.py", 137867, "90319a15ad36d1ea90f884d23b6d06a6e4cc024f3a1cf0e9e35039e9a0851d4d"),
    ("scripts/reil_c4a_launch.py", 74614, "69f996ae81fb1f469e1f7e1739e7a5f6f298f7c3f3ec62bb6cdd46a95c5c442d"),
    ("tests/test_c4a_callcount.py", 55035, "22dc3fd9cde56c5fb29b153b39f449c6251cbe0f3c1a2af834f8a3a59e262433"),
    ("tests/test_reil_c4a.py", 99114, "1612e0bd81895a1dd1bfca0560d2c6df3125ecb9a31fa79fb6fee0d91db9079d"),
    ("tests/test_reil_c4_0b2.py", 55375, "5bee843fb5925608f2e943ae2d9b4228d05884f746af11f66f317e03b2d6c984"),
    ("tests/test_reil_c5_pilot.py", 24574, "2375c41d82e910ed50702f4a03a27c6f9152ff8a2d1b5f2cec0203ac5a734bac"),
    ("tests/test_reil_c6_profile.py", 8776, "628dc45581c5f3ca9c970ff4d26969fa73189fa78a8d0eb018987a6bd5549be1"),
    ("scripts/reil_c4a_env_gate.py", 21268, "ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9"),
    ("scripts/reil_c4_env_reseal_check.py", 35438, "b7458055261fe0f67df9a95957dc30c85264abe73465f7bb027f57e59735e787"),
    ("../degradation-degeneracy/tools/env_profile.py", 22333, "83b0d8365d039d75050d087fe980ad7b64818686b699e5d06da1c0ad63148563"),
    ("docs/REIL_C4_ENV_REBUILD_RESULT_CORRECTION_20261223.md", 13926, "a5bc81b6aed584eb154eb78a603ba24b0a3ebb90945e2d6946702fb96951ce36"),
    ("reil_c6_rebuild_20261124/MANIFEST.json", 954, "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e"),
    ("reil_c6_rebuild_20261124/COBYQA_OPTIONS.json", 2823, "0317d11b240a948f86b75f049a75cef59a6673a7585fb32f8257901d99b9ee14"),
    ("reil_c6_rebuild_20261124/SOBOL_PHASE_A.json", 2641, "887654728fc3d58c4a7c596e3254560a2d48a07dca0e1a50d7d4da007e18cc52"),
    ("reil_c4_arrays_20261013/MANIFEST.json", None, "861c33aceb40befd3f707f2aa0b53fe159031f75766e91fff765666254d8b06c"),
    ("evidence/reil_opts2_impl_request_20261223/expected_v2_COBYQA_OPTIONS.json", 2924, "c678341e71db1818379304dbc0fde9e517643f9e4dddf97ebd48f3188478acff"),
    ("evidence/reil_opts2_impl_request_20261223/expected_v2_MANIFEST.json", 954, "dc4a6d04b23ea839d8a11080299811cdc0920ceacd67f72b1155c5128138d473"),
    ("docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v2_20261215.md", None, "4c87812c1e69af6b9e6a27c0db954ac4f451793f0b658854fa3485bd5fbff5f8"),
    ("docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v1_20261223.md", None, "c0e9031790d0f8829bbae6b6bc9510494cb1c7b345838bb8050c5a45886fbdbc"),
    ("docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v2_20261223.md", None, "de3c74f3fe02e5f602c5d95323eb04a82e2f7699e0588e47f915c6d6104e79ad"),
    (EV3 + "judge_model_v3.py", 62319, "c73841d92f39ce7404e894e1af52d177157bb4771400982b8fb28adf0c2d7657"),
    (EV3 + "field_table_v3.py", 24482, "195b755c5bec59fa4784959ea97f7e580d287424b41e8391187381fda8d0cff8"),
    (EV3 + "FIELD_TABLE_v3.json", 98486, "fa67a98e52cf7689caca0d8ebeb14b55211939975feb07cc7905de05ad7b637a"),
    ("tests/c4a_callcount.py", None, "d89160914b03fd4db6f875cba38253cc60495ab75c1d6669dc8dd5efa290c90a"),
    ("docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt", 46813, "7ba6551e58ca0e8a29a8388bf939fe9e1972b1ef2733fad7f0d9ea4f57841564"),
    ("docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt", 42583, "609dbc4683e05dcdaae1fa48dc34443a492e16d44c558699d4cfe8f5f6405b4c"),
    ("docs/REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt", 11793, "bfe8c3f3448c029bd02293a8f01388a5861c13b8145d432b3de8793ef1dfc2cd"),
    ("evidence/reil_c4a_impl_20261208/b0/ALLOW_A_TABLE.json", None, "dd58887ffcf2b434398a9edcc58ee54629e75027b3f53db20b9dd8ccadbf6e76"),
    ("evidence/reil_c4a_impl_20261208/b1/calls/NODEIDS_A.txt", None, "fe85bd735f209a9ab4c4c645e0f9258c8941aee4d58f5488ca88c7df64097378"),
    ("reil_c6_rebuild_20261013/MANIFEST.json", None, "4f12094897b53463097e78dafc0bfe5f37c1d76bb1a6266c0a907d755fb2ebdc"),
]
# 보존된 util 사본은 **열지 않는다** — sha256 은 그 값을 고정해 둔 C5 모듈의 글자에서, 크기는 파일 정보 (stat) 에서 본다
UTIL = ("reviews/prereview_pybamm_reil_20261003/external/util_LFP.py.txt", 32909, "bdf78273d50f40ce3154d01a3ef8d36f0f5ea5ec1b04539584809d7b19b46f9c")
# 오프라인 묶음에는 없을 수 있는 것 — 있을 때만 보고, 없으면 끝에 적는다
OPTIONAL = [
    ("evidence/reil_c4a_20261208/run/STORE_A.json", None, "9d05499ea3c5bf807ded09703c8bf058dae3c28e89d06db14fd987783e231b4d"),
]
NEW_BYTES = ["60b3e4aa60b7ae1f3a07d6ef6ea7588d56b5fa60a841f5661089e1ca820643da",    # 고친 뒤의 tests/test_c4a_callcount.py (AE3)
             "9937e96f14c16f182833e4cb9878030347754f7566e66b4d499f20f5436ca99c"]    # 고친 뒤의 SCRIPT_D
COBYQA = [("main.py", "c33d0cda"), ("problem.py", "4a23e09a"), ("framework.py", "94878a0a"), ("settings.py", "a207e24a"),
          ("models.py", "2c63e4d2d7a8541b1edb96e421e3e494580e507a3add59db28b5e1e20c598520"), ("utils/math.py", "6de4fe4e"),
          ("../../optimize/_cobyqa_py.py", "ff37a382"), ("../../optimize/_minimize.py", "5afd3ecb")]
for rel, size, want in PINS + OPTIONAL:
    ok(want[:8] in req, f"요청서에 {rel} 의 sha256 머리 {want[:8]} 가 없다")
    ok(size is None or f"{size:,}" in req, f"요청서에 {rel} 의 크기 {size} 가 없다")
    if (rel, size, want) in OPTIONAL and not (BMS / rel).is_file():
        skipped.append(rel)
        continue
    b = (BMS / rel).read_bytes()
    ok(sha(b) == want, f"sha256 {rel}: {sha(b)}")
    ok(size is None or len(b) == size, f"크기 {rel}: {len(b)}")
ok(UTIL[2][:8] in req and f"{UTIL[1]:,}" in req and UTIL[0] in req, "요청서의 util 사본")
ok(f'UTIL_COPY_SHA = "{UTIL[2]}"' in (BMS / "scripts/reil_c5_pilot.py").read_text(encoding="utf-8"), "C5 모듈이 고정한 util 사본의 sha256")
if (BMS / UTIL[0]).is_file():
    ok((BMS / UTIL[0]).stat().st_size == UTIL[1], "util 사본의 크기")
else:
    skipped.append(UTIL[0])
known = [w for _, _, w in PINS + OPTIONAL + [UTIL]] + NEW_BYTES + [w for _, w in COBYQA]
sizes = {f"{n:,}" for _, n, _ in PINS + OPTIONAL + [UTIL] if n} | {"50,694", "55,095", "198", "204"}    # 뒤의 넷 = models.py (선택 8) · AE3 의 셋 (아래 3)
for n in re.findall(r"(?<![\d,])(\d[\d,]*) B(?![A-Za-z0-9_])", req):
    ok(n in sizes, f"요청서의 크기 {n} B 를 이 도구가 모른다")
for full in re.findall(r"(?<![0-9a-f])([0-9a-f]{64})(?![0-9a-f])", req):
    ok(full in known, f"요청서의 sha256 {full} 를 이 도구가 모른다")
for head in re.findall(r"`([0-9a-f]{8})…`", req):
    ok(any(w.startswith(head) for w in known), f"요청서의 sha256 머리 {head} 를 이 도구가 모른다")
for seal in ("reil_c6_20261005", "reil_c6_rebuild_20261006", "reil_c6_rebuild_20261013", "reil_c6_rebuild_20261124"):
    f = BMS / seal / "COBYQA_OPTIONS.json"
    if not f.is_file():
        skipped.append(f"{seal}/COBYQA_OPTIONS.json")
        continue
    ok(json.loads(f.read_bytes())["accepted"] is True, f"{seal} 의 accepted 가 True 가 아니다")
ok("커밋된 C6 봉인 넷은 모두 True 다" in req, "§4-6 의 봉인 넷")

# 2 -------------------------------------------------------------------- 줄 인용 (파일 · 첫 줄 · 끝 줄 · 그 안에 있어야 할 것)
C6, C5, E3A, H = "scripts/reil_c6_profile.py", "scripts/reil_c5_pilot.py", "scripts/reil_c4_e3a.py", "scripts/reil_c4_h.py"
HB, RUN, LA = "scripts/reil_c4_hb.py", "scripts/reil_c4a_run.py", "scripts/reil_c4a_launch.py"
JU, OU = "docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt", "docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt"
T0B2, TA, TC = "tests/test_reil_c4_0b2.py", "tests/test_reil_c4a.py", "tests/test_c4a_callcount.py"
T5, T6 = "tests/test_reil_c5_pilot.py", "tests/test_reil_c6_profile.py"
MON, CNT = "scripts/reil_c4_monitor.py", "tests/c4a_callcount.py"
LINES = [
    (C6, 32, 33, r"^COBYQA_OPTIONS = \{.*\n.*\"initial_tr_radius\": 1\.0"), (C6, 32, 32, r"^COBYQA_OPTIONS = \{"),
    (C6, 149, 149, r"^def cobyqa_options\(\)"), (C6, 156, 156, r"for name, value in COBYQA_OPTIONS\.items\(\)"),
    (C6, 167, 167, r"\"main\.py\", \"problem\.py\", \"framework\.py\", \"settings\.py\""), (C6, 171, 171, r"options=dict\(COBYQA_OPTIONS\)"),
    (C6, 222, 228, r"^def emit\(out: Path\)"), (C6, 237, 242, r"^def check\(sealed: Path\)"),
    (C6, 254, 260, r"sys\.argv\[1\] not in \(\"emit\", \"check\"\)"),
    (C5, 54, 54, r"^OPTIONS = dict\(prof\.COBYQA_OPTIONS\)"), (C5, 658, 658, r"^def env_identity\(\*, venv, sealed=SEALED, options=OPTIONS"),
    (C5, 688, 697, r"implementation_files_sha256"), (C5, 845, 845, r"env_identity\(venv=venv\)"),
    (C5, 478, 481, r"p\.exitcode is not None and w not in ev\[\"worker_end\"\](?s:.*)비정상 종료 \(exitcode \{p\.exitcode\}\) — 종료 메시지 없음"),
    (E3A, 427, 443, r"^def identity\("), (E3A, 431, 431, r"c5\.env_identity\)\(venv=venv, sealed=seal\)"),
    (H, 74, 74, r"^OPTIONS = dict\(c5\.OPTIONS\)"), (H, 74, 75, r"^DRY_OPTIONS = dict\(c5\.DRY_OPTIONS\)"), (H, 751, 751, r"^_ROW_KEYS = "),
    (H, 807, 807, r"^def _run_local\("), (H, 820, 833, r"acc\[\"row\"\] = row\n(?s:.*)def fun\(x\):\n\s+count\[\"n\"\] \+= 1(?s:.*)row\[\"options_received\"\] = "),
    (H, 881, 881, r"^def run_local\("), (H, 1144, 1144, r"e3a\.identity\("), (HB, 1422, 1422, r"e3a\.identity\("),
    (RUN, 12, 13, r"REIL_C4A_V4_ENV_BINDING_CORRECTION"), (RUN, 83, 84, r"^SEAL = .*\n^SEAL_MANIFEST_SHA256 = \"44e7900e"),
    (RUN, 104, 104, r"^IMPL_REQUEST\b"), (RUN, 113, 113, r"^STORE_A_KEYS = "), (RUN, 114, 114, r"reil-c4a-store-a-v1"),
    (RUN, 123, 123, r"reil-c4a-end-record-v1"), (RUN, 1197, None, r"# P3 반환 행 신원"),
    (RUN, 1327, 1364, r"^def _completed_errors\((?s:.*)return errs$"), (RUN, 1327, 1327, r"^def _completed_errors\("),
    (RUN, 1367, 1367, r"^def row_integrity_a\("), (RUN, 1367, 1427, r"^def row_integrity_a\((?s:.*)return \{\"ok\": all\("),
    (RUN, 1480, 1490, r"^def publish_store_a\("), (RUN, 1511, 1511, r"^def load_store_a\("), (RUN, 1730, 1730, r"e3a\.identity\("),
    (RUN, 1764, 1774, r"options = dict\(h\.OPTIONS\)"), (RUN, 1765, 1771, r"c5\.check_options\("),
    (RUN, 1788, 1788, r"\"implementation_basis\": \{\"path\": IMPL_REQUEST"), (RUN, 1795, 1795, r"\"options\": \{\"sealed_sha256\""),
    (RUN, 1802, 1803, r"^    return \{\"out\": out(?s:.*)\"rehash\": lambda"), (RUN, 1813, None, r"^def _finish_a\("),
    (RUN, 1891, 1891, r"\{SUPERVISOR_NAME\} if rec\[\"calls\"\] else set\(\)"),
    (JU, 477, 488, r"wave 0 이면 파일이 없을 수 있다(?s:.*)elif wave0:\n\s+lines = \[\]"),
    (RUN, 1834, 1837, r"prep\[\"rehash\"\]\(\)(?s:.*)except Exception"), (RUN, 1834, 1844, r"pre_v = "), (RUN, 1844, 1844, r"pre_v = \{\"ok\": "),
    (RUN, 1849, 1849, r"pub = publish_store_a\("), (RUN, 1901, None, r"END_SCHEMA"),
    (LA, 9, 9, r"reil_c6_rebuild_20261124"), (LA, 51, 52, r"^SEAL = .*\n^SEAL_MANIFEST_SHA256 = "), (LA, 54, 54, r"^C6_LOCK_SHA256 = "),
    (LA, 57, 58, r"reil_c6_profile\.py.*15_915"), (LA, 66, 66, r"^IMPL_REQUEST = "), (LA, 77, 78, r"^FRAME_RELPATHS = "),
    (LA, 963, 963, r"IMPL_REQUEST"), (LA, 963, 964, r"구현 요청서"), (LA, 46, 46, r"scratchpad"),
    ("scripts/reil_c4a_env_gate.py", 31, 31, r"scratchpad"), (OU, 35, 35, r"scratchpad"), (OU, 50, 50, r"^EVIDENCE_NAME_A = "),
    (OU, 82, 86, r"^FRAME_RELPATHS = (?s:.*)^FRAME_COPIES = "), (JU, 55, 55, r"^PHASE_A_ITEMS = "),
    (JU, 94, 98, r"^FRAME_RELPATHS = (?s:.*)^FRAME_COPIES = "), (JU, 250, None, r"^def judge\("), (JU, 323, 323, r"item\(\"phase_a\.frame\", fr_ok"),
    ("scripts/reil_c4e1_launch.py", 93, 94, r"408afc4b"), ("tests/c4a_callcount.py", 84, 84, r"^_TARGET = re\.compile\("),
    (T0B2, 201, 236, r"^def test_b0_1_"), (TA, 75, 75, r"^def _done\("), (TA, 184, 184, r"^def _prep\("), (TA, 909, 909, r"publish_store_a\("),
    (TA, 918, 918, r"publish_store_a\("), (TA, 926, 926, r"publish_store_a\("), (TA, 1462, 1462, r"termination=\"solver_error\", n_eval=0"),
    (T5, 46, 46, r"os\._exit\(7\)"), (T5, 301, 305, r"o\[\"global_stop\"\] and want in o\[\"global_stop\"\]"), (T5, 312, 312, r"^def _sealed\("),
    (T5, 342, 342, r"pl\.env_identity\(venv=sys\.prefix, sealed=sealed, impl_root=impl\)"), (T5, 478, 478, r"^def test_10_the_preserved_util_copy"),
    (T5, 24, None, r"^FAKE_UTIL = "), (T5, 277, None, r"^def test_05_global_stops_end_only_owned_workers\("),
    (RUN, 248, 248, r"^def _canon\("), (RUN, 1197, None, r"# P3 반환 행 신원"), (MON, 188, 188, r"작업자 자체의 예외"), (MON, 232, 232, r"\"task_id\": None, \"kind\": \"structural\""),
    (HB, 959, 959, r"rho_denominators"), (HB, 1217, 1217, r"rho_denominators"), (CNT, 959, 959, r"len\(st\) != 1"),
    (T6, 108, 108, r"^def _fake_emit\(out\)"), (T6, 151, 151, r"\"cobyqa_options\", lambda: "),
] + [(TC, n, n, r"-I(?!.*-B)") for n in (38, 44, 179, 197, 256, 275, 541, 599, 643, 729)]
CQ_LINES = [("main.py", 983, 988, r"options\[Options\.RHOBEG\] < options\[Options\.RHOEND\]"),
            ("problem.py", 689, 701, r"tol = get_arrays_tol\(bounds\.xl, bounds\.xu\)"),
            ("utils/math.py", 28, 33, r"return 10\.0 \* EPS \* max\(size, 1\.0\) \* weight"),
            ("problem.py", 703, 710, r"self\._x0 = self\._bounds\.project\("),
            ("problem.py", 728, 760, r"self\._x0 = \(self\._x0 - self\._scaling_shift\) / self\._scaling_factor"),
            ("models.py", 33, 43, r"max_radius = 0\.5 \* np\.min\("), ("models.py", 45, 67, r"self\._x_base = np\.copy\(pb\.x0\)"),
            ("models.py", 45, 67, r"close_xu_idx"), ("problem.py", 1144, 1150, r"\(x \* self\._scaling_factor")]
cache = {}
for rel, a, b, rx in LINES:
    ls = cache.setdefault(rel, (BMS / rel).read_text(encoding="utf-8").split("\n"))
    ok(re.search(rx, "\n".join(ls[a - 1:b or a]), re.M) is not None, f"줄 인용 {rel}:{a}–{b} 에 /{rx}/ 가 없다: {ls[a - 1][:90]!r}")
have = {(a, b) for _, a, b, _ in LINES} | {(a, b) for _, a, b, _ in CQ_LINES}
cites = [(int(a), None if dash and not b else int(b or a))
         for a, dash, b in re.findall(r"(?<=[ `(·yt]):(\d{1,4})(?:(–):?(\d{2,4})?)?", req)]
for c in sorted(set(cites), key=str):
    ok(c in have, f"요청서의 줄 번호 :{c[0]}–{c[1]} 를 확인하지 않았다")
for c in sorted(have, key=str):
    ok(c in cites, f"확인 목록의 :{c[0]}–{c[1]} 이 요청서에 없다")
print("줄 번호", len(set(cites)), "가지 · 확인 목록", len(have), "가지")
judge = "\n".join(cache[JU])
listed = next(ast.literal_eval(n.value) for n in ast.parse(judge).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "PHASE_A_ITEMS")
emitted = set(re.findall(r"item\(\"(phase_a\.\w+)\"", judge))
ok(len(listed) == 14 and emitted == set(listed) | {"phase_a.frame"} and "의 목록은 14 → 16 이다" in req and "을 더해 15 → 17 이다" in req
   and "항목 17 (목록의 16 과 `phase_a.frame`)" in req, f"판정기 v3 의 phase_a 항목 — 목록 {len(listed)} · 내는 것 {len(emitted)}")
wi = "\n".join(cache[RUN][900:910])
ok(all(f'"{k}"' in wi for k in ("first_unit", "task_ids", "n_tasks", "task_unit", "task_run_x0", "worker_assignment")), "감시 줄의 칸 이름")
ok("일곱 칸 (`wave` · `n_tasks` · `first_unit` · `task_ids` · `task_unit` · `task_run_x0` · `worker_assignment`)" in req, "§4-7 의 일곱 칸")

# 3 -------------------------------------------------------------------- 숫자 = 두 계산의 출력
o1 = (V1 / "design_calc.out.txt").read_text(encoding="utf-8")
r10 = [ln for ln in o1.split("\n") if ln.startswith("    r 1.0:")]
r01 = [ln for ln in o1.split("\n") if ln.startswith("    r 0.1:")]
ok(len(r10) == 2 and all("고유 x_base 59 / 128" in x and "무이동 행 0 / 128" in x and "두 seed 에 같이 있는 점 23" in x for x in r10), "r 1.0 의 59 · 0 · 23")
ok(len(r01) == 2 and all("고유 x_base 128 / 128" in x and "무이동 행 88 / 128" in x and "두 seed 에 같이 있는 점 0" in x for x in r01), "r 0.1 의 128 · 88 · 0")
ok("r 1.0 → 서로 다른 시작점 59 · 안 옮긴 행 0 · 두 seed 에 같이 있는 점 23" in req and "r 0.1 → 128 · 88 · 0" in req, "§3-2 첫 행")
ok(all("옮긴 좌표 49 (정규화 거리 0.00110318 – 0.0498897)" in x for x in r01) and "512 가운데 49" in req and "0.0011 – 0.0499" in req, "옮긴 좌표 49")
un = [re.search(r"무이동 좌표 (\d+) 가운데 원 단위 값이 다른 것 (\d+) \(최대 ([0-9.]+e-\d+)\)", x) for x in r01]
ok(all(un) and [m.groups() for m in un] == [("463", "16", "1.39e-17"), ("463", "5", "5.55e-17")], "원 단위 비교의 오탐 16 + 5")
ok("926 (463 + 463) 가운데 21 (16 + 5)" in req and "5.55e-17" in req, "§3-2 의 오탐 문구")
ok("r 1/10: 서로 다른 상 183" in o1 and "r 1: 서로 다른 상 3 " in o1 and "서로 다른 상 183 (r 1.0 이면 3)" in req, "격자의 상 183 · 3")
ok(o1.count("점 48 (좌표 4 × 갈림값 4 × 셋)") == 2 and "(좌표 4 × 4 × 3 = 48)" in req, "갈림값 점 48")
ok("약 2.94 MB" in o1 and "약 2.79 MB" in o1 and "약 2.94 MB" in req and "약 2.79 MB" in req, "행이 커지는 양")
ok("expected_v2_COBYQA_OPTIONS.json 의 바이트와 같음: True" in o1 and "expected_v2_MANIFEST.json 의 바이트와 같음: True" in o1, "사전 등록 바이트")
o2 = (V2 / "design_calc_v2.out.txt").read_text(encoding="utf-8")
tam = [ln for ln in o2.split("\n") if ln.startswith("  변조 — ")]
reb = [ln for ln in o2.split("\n") if ln.startswith("  앞뒤가 맞게 다시 만든 기록 — ")]
PAIRS = [  # (출력에 있어야 할 글자들, 요청서에 있어야 할 글자들, 무엇)
    (["unit 표 77 = 기록의 planned_units True · 미실행 22 · 감시 줄 12 · 행 7040", "  정상 기록 → 어긋남 없음"], ["unit 77 · wave 12 · 행 7,040 → 어긋남 0"], "정상 기록"),
    (["다른 행 6656 / 7040", "실행 순서와 자리가 다른 unit 52 / 55"], ["7,040 행 가운데 6,656 이 다름"], "적힌 순서로 견주면"),
    (["미실행 22 = J_Vs 전부 True · 까닭의 종류 ['NOT_RUN:ENDPOINT_GATE'] · HEADER.gates 에서 끝점을 받아들인 행 0 / 11 · 돈 J_D 11 · 돈 ρ 11",
      "행에서 다시 구한 J0 = summaries 의 J0: 22 / 22", "미실행 규칙 — 정상 기록의 어긋남 없음"],
     ["그 실행에서 돌지 않은 unit 22", "J_D 와 ρ 는 11 씩 모두 돎", "적힌 값과 22 모두 같음"], "미실행 22"),
    (["폭 같음 4.440892098500626e-15: start_fixed []", "폭 바로 아래 4.440892098500625e-15: start_fixed [1]", "폭 바로 위 4.440892098500627e-15: start_fixed []"],
     ["폭이 `tol` 과 같으면 고정이 아님"], "고정 폭"),
    (["x_base [0.9, 0.8, 0.3, 0.09999999999999998]", "x_first [0.9, 0.8, 0.3, 0.1]"], ["`x_base` 의 넷째 값 0.09999999999999998", "`x_first` 의 넷째 값은 0.1"], "test_b0_1"),
    ([f"고친 뒤 55095 B {NEW_BYTES[0]}", f"고친 뒤 204 B {NEW_BYTES[1]}", "고친 뒤에도 -B 없이 '-I' 로 띄우는 줄 []",
      "고칠 줄 [38, 44, 179, 197, 256, 275, 541, 599, 643, 729] (10 줄"],
     [f"55,095 B `{NEW_BYTES[0]}`", f"204 B `{NEW_BYTES[1]}`", "198 B", ":38 · :44 · :179 · :197 · :256 · :275 · :541 · :599 · :643 · :729"], "AE3 의 바이트"),
    (["'옮김' 으로 적히는 점 0 · 정규화 값이 바뀌는 점 4: ['A0 좌표 0 하한 0.6', 'A0 좌표 0 상한 1.1', 'A1·A2 좌표 0 하한 0.3', 'A1·A2 좌표 1 하한 0.3']",
      "원 단위 값이 달라지는 점 4: A0 좌표 0 하한 0.6 → 0.6000000000000001 (1 ULP) · A0 좌표 2 하한 0.005 → 0.0050000000000000044 (5 ULP)",
      "0.3 → 0.30000000000000004 (1 ULP) · A1·A2 좌표 1 하한 0.3 → 0.30000000000000004 (1 ULP)"],
     ["(A0 첫 좌표의 0.6 과 1.1 · 넓은 상자 첫째와 둘째 좌표의 0.3)", "1 ULP 셋 (0.6 → 0.6000000000000001 · 0.3 → 0.30000000000000004 둘)",
      "5 ULP 하나 (A0 셋째 좌표의 0.005 → 0.0050000000000000044)", "'옮김' 0 · 정규화 값이 바뀌는 넷과 원 단위 값이 달라지는 넷은 서로 다른 집합"], "경계점 16"),
    (["0.6000000000000001: 정규화 -0.9999999999999998 → -1.0 · 옮김 True · x_base 0.6000000000000001", "5e-324: 정규화 -1.0 → -1.0 · 옮김 False · x_base 0.0"],
     ["A0 의 첫 좌표 0.6000000000000001 은 정규화 값이 −0.9999999999999998 이라 '옮김'", "넷째 좌표 5e-324 는 정규화 값이 이미 −1.0 이라 '옮김' 이 아니고 되돌린 값은 0.0"], "경계 바로 옆"),
    (["시험용 작은 unit 표 11 (미실행 1): 파 4 · 도는 unit 10 · 행 1280 · 실행 순서 = 이름순 False · 미실행 규칙의 어긋남 없음",
      "둘째 ρ (rho|A0|1) 가 구조 중지로 끊긴 실행: 파 3 · 도는 unit 9 · 행 1152 · 미실행 규칙의 어긋남 없음",
      "끝난 첫 ρ (rho|A0|0) 를 숨김: 미실행 규칙의 어긋남 ['rho|A0|0: 선행 조건이 어긋난 자리가 없음']",
      "그 ρ 만 건너뜀: 파 3 · 도는 unit 9 · 행 1152 · 미실행 규칙의 어긋남 없음",
      "파를 시작하지 않음: 파 4 · 표의 unit 10 · 행 1280 (시작 안 함 128) · 미실행 규칙의 어긋남 없음"],
     ["시험용 작은 unit 표 11 | 정상 실행 wave 4 · 행 1,280 (실행 순서 ≠ 이름순) · 둘째 ρ 에서 끊긴 실행 wave 3 · 행 1,152",
      "`complete` (wave 4 · unit 10 인계)", "끝난 unit 8 만 인계", "그 ρ 만 건너뜀 · wave 3 · unit 9 인계", "시작하지 않음 · wave 4 · unit 9 인계"], "작은 unit 표"),
    (["2026-12-08 수집 목록 352 이름 · C5 · C6 파일을 더해 415 · M3 의 옛 파일 다섯 239", "test_reil_c5_pilot.py 43 · test_reil_c6_profile.py 20"],
     ["2026-12-08 의 목록 352 · C5 · C6 파일을 더해 415 · M3 에 쓰는 옛 파일 다섯 239"], "시험 이름 수"),
]
for outs, reqs, what in PAIRS:
    for x in outs:
        ok(x in o2, f"{what}: 출력에 없다 — {x}")
    for x in reqs:
        ok(x in req, f"{what}: 요청서에 없다 — {x}")
ok(len(tam) == 7 and sum("받아들임 True" in x for x in tam) == 5 and all("새 규칙의 어긋남 {" in x for x in tam)
   and "일곱 가지로 바꿔 봄" in req and "새 규칙은 일곱 모두 거부 · v1 의 행 규칙은 다섯을 받아들임" in req, "변조 일곱")
ok(len(reb) == 6 and all("계획 규칙의 어긋남 없음" in x for x in reb) and [x for x in reb if x.endswith("미실행 규칙의 어긋남 없음")] == [x for x in reb if "없던 전역 중지" in x]
   and "기록 여섯 | 계획 규칙만으로는 여섯 모두 통과 · 미실행 규칙을 더하면 다섯을 거부" in req, "다시 만든 기록 여섯")
sec_b = o2.split("\nB. ")[1].split("  2 차원 상자")[0]
ok(sec_b.count(" → ") == 12 and "기대값 12 개" in req, "문턱의 기대값 12")
small = re.search(r"^SMALL = \[(.*?)\]", (V2 / "design_calc_v2.py").read_text(encoding="utf-8"), re.M).group(1)
ok(" · ".join(f"`{u}`" for u in re.findall(r"\"([^\"]+)\"", small)) in req, "작은 unit 표의 이름 열하나")
jm, ft, rr = ((HERE / f"{n}_v3.out.txt").read_text(encoding="utf-8") for n in ("judge_model", "field_table", "random_runs"))
rc = (BMS / "evidence/reil_opts2_impl_v2_review_check_20261223/rule_model.out.txt").read_text(encoding="utf-8")
PAIRS3 = [
    (jm, ["A. 정상 기록 17 — 모두 받아들여야 한다 (앞의 7 은 폴더 시험에도 쓴다)"], ["정상 기록 17 (드물지만 정상인 중지까지) | 두 항목 모두 참"], "정상 기록 17"),
    (jm, ["  폴더의 사본으로도 보는 것 41", "  확인 함수를 바로 불러서만 보는 것 48"],
     ["거부 경우 89 (폴더로도 보는 41 · 함수를 바로 부르는 48)", "폴더로도 보는 41.**", "**함수를 바로 불러서만 보는 48**", "위의 41 과 이 48 을 함께"], "거부 경우 89"),
    (jm, ["모형이 나눈 확인 141 (시작점 112 · 옵션 29) 가운데 위의 거부 89 만으로는 70 을 알아채지 못한다"], ["확인 141 을 하나씩 뺀 모형 | 거부 89 가 알아채는 것 71"], "확인 141"),
    (jm, ['start_match 참 · options_binding 참 · {"checked": 7040, "observed": 7040,'], ["행 7,040 을 모두 대조 · 관측 7,040 → 두 항목 모두 참"], "실제 기록 전체"),
    (ft, ["1. 칸 981 (", "· 바꾼 기록 4100 · 거부 1281", "셋 다 거부 297 · 일부만 거부 22 · 보지 않음 662 (까닭 33 가지 · 까닭 없는 칸 0)", "커밋된 표와 같음 True", "(까닭 33 가지"],
     ["칸 981 가지를 하나씩 바꿈", "바꾼 기록 4,100", "거부 1,281. 칸으로 세면 셋 다 거부 297 · 일부만 거부 22 · 보지 않음 662", "까닭 33 가지로 모두 설명된다",
      "칸 981 가지 가운데 662 는 두 항목이 보지 않는다", "보지 않는 칸 662 의 변경"], "칸 표"),
    (ft, ["시험이 판정기 v4 와 견주는 것 1320 (거부 1281 · 받아들임 39)"], ["모두 1,320 — 거부 1,281 · 받아들임 39"], "등록한 기대값"),
    (ft, ["4. 확인을 하나씩 뺀 판정기 141 — 거부 경우가 알아챔 71 · 칸 표가 더 알아챔 65 · 알아채지 못함 5"],
     ["칸 표까지 더하면 136. 남은 5 는", "확인 141 가운데 136 은 빼면", "나머지 5 (`options_file` 둘 · `npy_files` 셋)"], "하나씩 빼기"),
    (rr, ["A. 무작위 정상 실행 1000 — 두 항목 모두 참 1000 · 잘못 거부 0\n", "섞인 것: 행 1,098,880 ·"], ["무작위로 만든 정상 실행 1,000 (", "— 행 1,098,880) | 두 항목 모두 참 · 잘못 거부 0 |"], "무작위 정상 실행"),
    (rr, ["B. 같은 실행에 변조 하나씩 1000 (변조의 종류 35) — 적힌 항목이 거짓 1000 · 놓침 0\n"],
     ["그 실행마다 변조 하나 (기록의 사본끼리 맞춰 바꾼 35 종류) | 적힌 항목이 모두 거짓 · 놓침 0 |", "거부 경우 89 와 무작위 변조 35 종류 (§3-4)"], "무작위 변조"),
    (rc, ["A2 에 A0 의 배열을 씀: 다른 작업 — 작은 표 0 / 1280 · 전체 표 1408 / 7040", "마지막 한 글자로 읽음: 다른 작업 — 작은 표 0 / 1280 · 전체 표 640 / 7040"],
     ["작은 표에서는 어긋난 작업 0, 전체에서는 1,408 과 640"], "줄이지 않은 계획"),
]
for out, outs, reqs, what in PAIRS3:
    for x in outs:
        ok(x in out, f"{what}: 출력에 없다 — {x}")
    for x in reqs:
        ok(x in req, f"{what}: 요청서에 없다 — {x}")
left = [ln.split(" — ")[0].strip() for ln in ft.split("\n4. ")[1].split("\n")[1:] if ln.strip()]
ok([sum(n in x for x in left) for n in ("options_file", "npy_files")] == [2, 3] and len(left) == 5, f"남은 다섯 {left}")
ok(sha((HERE / "FIELD_TABLE_v3.json").read_bytes()) in ft, "칸 표의 sha256 이 출력에 없다")
gate = json.loads((BMS / "evidence/reil_c4_env_rebinding_20261223/01_gate.json").read_text(encoding="utf-8"))
ok(gate["kind"] == "C4A_ENV_GATE" and all(set(c) >= {"ok", "n_problems", "problems"} for c in gate["checks"].values()), "게이트 보고서의 꼴")
eight = re.findall(r"`([a-z]+)`", re.search(r"검사가 정확히 여덟 \(([^()]*)\)", req).group(1))
ok(len(eight) == 8 and set(eight) == set(gate["checks"]), f"게이트의 검사 여덟 {eight}")
green = json.loads((BMS / "evidence/reil_c4a_impl_20261208/c/calls/CALLS_GREEN_A.json").read_text(encoding="utf-8"))
ok({"items", "results", "not_run", "problems", "stopped", "ok"} <= set(green) and {"stage", "exitstatus"} <= set(green["head"]), "계수기 기록의 칸 이름")
ok(set(green["items"]) == set(green["results"]) and len(green["items"]) == len(set(green["items"])) == 352 and all(set(r) == {"setup", "call", "teardown"} and all(p["outcome"] == "passed" for p in r.values())
   for r in green["results"].values()) and green["head"]["stage"] == "GREEN" and green["head"]["exitstatus"] == 0 and green["stopped"] is None
   and green["not_run"] == green["problems"] == [], "§8 의 6 이 2026-12-08 의 GREEN 에 성립하는가")
run = BMS / "evidence/reil_c4a_20261208/run"
files = json.loads((run / "END_RECORD.json").read_text(encoding="utf-8"))["records_before_end"]["files"] if (run / "END_RECORD.json").is_file() else None
if files is None or not all((run / n).is_file() for n in files):
    skipped.append("evidence/reil_c4a_20261208/run/ 의 기록 파일")
else:
    ok(len(files) == 10 and all(sha((run / n).read_bytes()) == h for n, h in files.items()) and not {"SUPERVISOR_A.jsonl", "END_RECORD.json"} & set(files)
       and "거기 적힌 열 파일이 모두 같다" in req and "`SUPERVISOR_A.jsonl` 과 `END_RECORD.json` 은 거기 없다" in req, "끝 기록이 해시를 적는 열 파일")

# 4 -------------------------------------------------------------------- 판정기 규칙의 이름 · 차례 · 거부 경우 = 모형
src = (HERE / "judge_model_v3.py").read_text(encoding="utf-8")


def body_of(name):
    return re.search(rf"^def {name}\((?:.|\n)*?(?=^def |^READS)", src, re.M).group(0)


def by_number(text):
    out, n = {}, 0
    for at, name in re.findall(r"need\.at\((\d)\)|need\((?:tag \+ )?\"([a-z0-9_]+)\"", text):
        n = int(at) if at else n
        if name and name not in out.setdefault(n, []):
            out[n].append(name)
    return out


start, option = by_number(body_of("start_match")), by_number(body_of("options_binding"))
start[6] = by_number(body_of("start_fields"))[0]
every = {n for d in (start, option) for v in d.values() for n in v}
part = req.split("### 4-7.")[1].split("### 4-8.")[0]
one, two = part.split("**`phase_a.start_match`**")[1].split("**`phase_a.options_binding`**")
items = dict((int(n), b) for n, b in re.findall(r"^(\d)\. (\*\*(?:.|\n)*?)(?=^\d\. \*\*|\Z)", one, re.M))
ok(sorted(items) == sorted(start) == list(range(1, 9)), f"시작점 항목의 번호 {sorted(items)}")
for n in range(1, 9):
    got = [x for x in dict.fromkeys(re.findall(r"`([a-z0-9_]+)`", items.get(n, ""))) if x in every and (n, x) != (2, "next_task_id")]   # 2 의 next_task_id 는 칸의 이름
    ok(got == start.get(n), f"§4-7 의 {n}: 요청서 {got} · 모형 {start.get(n)}")
lines = dict((int(n), re.findall(r"`([a-z0-9_]+)`", b)) for n, b in re.findall(r"^\| (\d) \| ([^|]+) \|", two, re.M))
ok(lines == option, f"옵션 항목: 요청서 {lines} · 모형 {option}")
CASE = re.compile(r"^    ([a-z0-9_]+): start_match (?:참|거짓 (\d) ([a-z0-9_]+)(?: \(.*?\))?) · options_binding (?:참|거짓 (\d) ([a-z0-9_]+)(?: \([^\[]*\))?) \[(.*)\]$", re.M)
folder, direct = jm.split("  폴더의 사본으로도 보는 것 41\n")[1].split("  확인 함수를 바로 불러서만 보는 것 48\n")


def hits(m):
    return tuple(x for x in ((("시작점", int(m[1]), m[2])) if m[1] else None, (("옵션", int(m[3]), m[4])) if m[3] else None) if x)


folder = {m[0]: (hits(m), m[5]) for m in CASE.findall(folder)}
direct = {m[0]: hits(m) for m in CASE.findall(direct.split("\nC. ")[0])}
ok(len(folder) == 41 and len(direct) == 48 and not set(folder) & set(direct), f"모형의 거부 경우 {len(folder)} · {len(direct)}")


def table(head):
    """머리 글 다음의 표 → [칸 …] (칸 안의 \\| 는 그대로)"""
    ok(req.count(head) == 1, f"표의 머리 글 {head}")
    rows_ = [re.split(r"(?<!\\)\|", ln)[1:-1] for ln in re.search(r"(?:^\|.*\n)+", req.split(head)[1], re.M).group(0).split("\n") if ln]
    return [[c.strip() for c in r] for r in rows_[2:]]


def names_in(cell):
    return re.findall(r"`([a-z0-9_]+)`", re.sub(r"\([^()]*\)", "", cell))


for head, item, want_n in (("\n`test_t05_judge_start_match_refuses` (26)\n", "시작점", 26), ("\n`test_t06_judge_options_binding_refuses` (15)\n", "옵션", 15)):
    got = {}
    for check, who, files_ in table(head):
        n, c = re.fullmatch(r"(\d) `([a-z0-9_]+)`", check).groups()
        for x in names_in(who):
            got[x] = ((item, int(n), c), files_.replace("`", ""))
    want = {k: (next((h for h in v[0] if h[0] == item), None), v[1]) for k, v in folder.items() if (any(h[0] == "시작점" for h in v[0]) and len(v[0]) == 1) == (item == "시작점")}
    ok(len(got) == want_n and got == want, f"{item} 거부 표 {len(got)}: 다른 것 {[k for k in set(got) | set(want) if got.get(k) != want.get(k)]}")
got = {}
for check, who in table("**함수를 바로 불러서만 보는 48**"):
    hit = tuple((i, int(n), c) for i, n, c in re.findall(r"(시작점|옵션) (\d) `([a-z0-9_]+)`", check))
    for x in names_in(who):
        got[x] = hit
ok(got == direct, f"바로 부르는 거부 표 {len(got)}: 다른 것 {[k for k in set(got) | set(direct) if got.get(k) != direct.get(k)]}")
normal = re.findall(r"^  ([a-z0-9_]+): start_match 참 · options_binding 참", jm.split("\nB. ")[0], re.M)
in_req = re.search(r"^\*\*정상 기록 17\*\* \(`accepts`\) = 폴더로도 보는 일곱 · (.*)$", req, re.M).group(1)
ok(len(normal) == 17 and names_in(in_req) == normal[7:], f"정상 기록의 이름 {names_in(in_req)}")

# 5 -------------------------------------------------------------------- 시험 표 · 경우 이름 · 실행 목록
rows = re.findall(r"^\| `(test_[a-z0-9_]+)` \| ([^|]+) \| ([^|]+) \| (\d+) \| ([^|]+) \|$", req, re.M)
names = [r[0] for r in rows]


def n_params(cell):
    n = 1
    for x in re.findall(r"\d+", cell):
        n *= int(x)
    return n                                             # "—" 는 1


ids = sum(n_params(r[1]) for r in rows)
k1 = sum(n_params(r[1]) * int(r[3]) for r in rows)
t2 = sum(n_params(r[1]) * int(r[3]) for r in rows if r[0].startswith("test_t02_"))
print("새 시험 함수", len(names), "· 시험 이름", ids, "· COBYQA 호출의 합", k1, "· 그 가운데 T2", t2)
ok(len(names) == len(set(names)), "시험 이름이 겹친다")
ok(f"함수는 {len(names)}, 시험 이름 (매개변수마다) 은 모두 {ids} 이다" in req, "시험 함수와 이름의 수")
ok(f"**{k1}**" in req and f"K1 의 합 {k1} 을" in req, "COBYQA 호출의 합")
ok(f"T2 의 {t2} 점" in req and f"점 기록의 수가 {t2} 이다" in req, "T2 의 점 수")
total, red = 352 + ids + 43 + 20, 239 + ids
print("실행 목록의 이름", total, "· RED 여섯", red)
ok(f"352 + {ids} + 43 + 20 = **{total}**" in req and f"239 + {ids} = **{red}**" in req, "실행 목록의 합")
ok(f"기대 이름 목록 {total} ·" in req and f"2026-12-08 의 352 + 새 {ids} + C5 43 + C6 20" in req and f"수집한 이름 {total} " in req and f"M2 의 {total} (" in req, "§7 · §8 의 합")
for t in range(1, 9):
    ok(any(n.startswith(f"test_t0{t}_") for n in names), f"T{t} 의 시험이 없다")
cases = {}
cases["test_t05_judge_start_match_refuses"], cases["test_t06_judge_options_binding_refuses"] = (sum(any(h[0] == i for h in v[0]) for v in folder.values()) for i in ("시작점", "옵션"))
cases["test_t05_judge_start_match_refuses"] -= 1                      # `seal_manifest` 는 두 항목 모두 거짓 — 옵션 표에 한 번만 적는다
for name, body in re.findall(r"^- `(test_[a-z0-9_]+)` — ((?:받아들임|거부) \d+: .*)$", req, re.M):
    for word, n, lst in re.findall(r"(받아들임|거부) (\d+): (.*?)(?= / 거부 \d+: |\. `|\.$)", re.sub(r"\([^()]*\)", "", body)):
        got = re.findall(r"`([a-z0-9_]+)`", lst)
        ok(len(got) == int(n) == len(set(got)), f"{name} {word}: 적은 수 {n} · 이름 {len(got)} (서로 다른 {len(set(got))})")
        cases[name] = cases.get(name, 0) + len(got)
for r in rows:
    if "경우" in r[1]:
        ok(cases.get(r[0]) == n_params(r[1]), f"{r[0]}: 표의 경우 {r[1]} · 이름을 적은 경우 {cases.get(r[0])}")
ok(all(any(n == r[0] and "경우" in r[1] for r in rows) for n in cases), "표에 없는 시험의 경우 이름")
accepts = re.search(r"^- `test_t05_judge_accepts_normal_folders` — 받아들임 7: (.*)$", req, re.M).group(1)
ok(names_in(accepts) == normal[:7], f"폴더로 보는 정상 {names_in(accepts)}")
p3 = re.search(r"^- `test_t05_structural_partials_are_mapped` — .*\n  걸리는 항목은 (.*)$", req, re.M).group(1)
ok(set(re.findall(r"`(partial_[a-z_]+)`", p3)) >= {"partial_entry", "partial_pair", "partial_identity", "partial_eval_bound"}
   and re.findall(r"^  \| `(partial_[a-z_]+)` \|", req, re.M) == ["partial_entry", "partial_pair", "partial_identity", "partial_eval_bound"], "P3 의 항목 넷")
each = " · ".join(r[3] for r in rows if r[0].startswith("test_t02_") and int(r[3]) for _ in range(n_params(r[1])))
ok(f"이름마다 {each} 이다" in req, f"T2 의 이름마다의 실제 호출 수 {each}")
run_list = ["test_c4a_callcount.py", "test_reil_c4_0a.py", "test_reil_c4_0a_fix.py", "test_reil_c4_0b1.py", "test_reil_c4_0b1_fix.py", "test_reil_c4_0b1_fix2.py",
            "test_reil_c4_0b2.py", "test_reil_c4_0b2_fix.py", "test_reil_c4e.py", "test_reil_c4e1_launch.py", "test_reil_c4e1_runner.py", "test_reil_c4e_fix.py",
            "test_reil_c4a.py", "test_reil_c5_pilot.py", "test_reil_c6_profile.py"]
for f in run_list:
    src = (BMS / "tests" / f).read_text(encoding="utf-8")
    left = [i for i, ln in enumerate(src.split("\n"), 1) if '"-I"' in ln and '"-B"' not in ln]
    ok((left != []) == (f == "test_c4a_callcount.py"), f"{f}: -B 없이 격리 자식을 띄우는 줄 {left}")
c5src = (BMS / T5).read_text(encoding="utf-8")
for stem in ("02_util_error", "02_an_error_inside_scipy", "02_structural_errors", "02_an_error_in_our_own_wrapper", "02_a_reeval_error", "02_unknown_option_warning",
             "03_nonfinite", "04_all_runs_complete", "04_a_stop_before_start", "04_the_measurement_boundary", "05_global_stops", "07_git_state", "08_runs_and_reeval"):
    ok(len(re.findall(rf"^def test_{stem}", c5src, re.M)) == 1 and (stem[3:] in req), f"C5 상한 표의 {stem}")
stops = re.search(r"@pytest\.mark\.parametrize\(\"case\", (\[.*\])\)\ndef test_05_global_stops", c5src).group(1)
ok(len(ast.literal_eval(stops)) == 7 and "일곱 경우 모두, 멈춤을 일으키는 쪽" in req, "C5 전역 중지의 일곱 경우")

# 6 -------------------------------------------------------------------- 닫힘 대조표 · 확정할 것 · 단계 표
def finding_ids(text):
    seen = {"C": set(), "A": set()}
    for ln in text.split("\n"):
        who = None
        for tag, cid in re.findall(r"\[([AC])\]|`(C[JK]-[A-Z]+\d)`", ln):
            who = tag or who
            if cid and who:
                seen[who].add(cid)
    return seen


closing = req.split("## §11 ")[1].split("## §12 ")[0]
new, old = closing.split("**(가) v2 회신의 지적**")[1].split("**(다)")[0].split("**(나) v1 회신의 지적**")
for text, n, c_ids, a_ids in ((new, 18, {f"CK-B{i}" for i in range(1, 7)} | {"CJ-B2", "CJ-B3", "CJ-B8", "CJ-IF2", "CK-IF1", "CK-IF2"}, {"CK-IF1", "CK-IF2", "CK-N1", "CK-N2", "CK-N3"}),
                              (old, 28, {f"CJ-B{i}" for i in range(1, 9)} | {"CJ-IF1", "CJ-IF2", "CJ-N1"}, {f"CJ-IF{i}" for i in range(1, 5)} | {f"CJ-N{i}" for i in range(1, 5)})):
    ok([int(x) for x in re.findall(r"^\| (\d+) \|", text, re.M)] == list(range(1, n + 1)), f"닫힘 대조표의 줄 1–{n}")
    got = finding_ids(text)
    ok(got == {"C": c_ids, "A": a_ids}, f"닫힘 대조표 {n} 줄의 지적 {got}")
for name in sorted(set(re.findall(r"`([a-z][a-z0-9_]{3,})`", closing))):
    ok(re.search(rf"`{name}`", req.replace(closing, "")) is not None or any(n.startswith(name + "_") for n in names), f"닫힘 대조표의 이름 {name} 이 본문에 없다")
for ad, n in (("AD1", 1), ("AD2", 1), ("AD3", 1), ("AD4", 0), ("AD5", 1)):
    ok(len(re.findall(rf"^\| `{ad}` \|", req, re.M)) == n, f"{ad} 의 행")
ok(re.findall(r"^\| (M\d) ", req, re.M) == [f"M{i}" for i in range(10)], "단계 M0–M9")
ok(re.findall(r"\(\*\*(?:기록 실행 )?(\d)\*\*\)", req) == [str(i) for i in range(1, 8)], "기록 실행 1–7")
q = req.split("## §13 ")[1]
ok(re.findall(r"^(\d+)\. ", q, re.M) == [str(i) for i in range(1, 8)], "§13 의 질문 일곱")

# 7 -------------------------------------------------------------------- 두 판의 차이
diff = "".join(difflib.unified_diff(REQ_V2.read_text(encoding="utf-8").splitlines(keepends=True), req.splitlines(keepends=True), REQ_V2.name, REQ.name, n=0))
if "--req" not in sys.argv:
    if "--write-diff" in sys.argv:
        (HERE / "REQUEST_v2_to_v3.diff").write_text(diff, encoding="utf-8")
    ok((HERE / "REQUEST_v2_to_v3.diff").read_text(encoding="utf-8") == diff, "REQUEST_v2_to_v3.diff 가 두 판의 차이와 다르다")
    print("v2 → v3: 빠진 줄", sum(x.startswith("-") and not x.startswith("---") for x in diff.split("\n")), "· 더한 줄", sum(x.startswith("+") and not x.startswith("+++") for x in diff.split("\n")))

# 8 -------------------------------------------------------------------- COBYQA 원문 (선택)
if "--cobyqa" in sys.argv:
    d = Path(sys.argv[sys.argv.index("--cobyqa") + 1])
    for n, w in COBYQA:
        b = (d / n).read_bytes()
        ok(sha(b).startswith(w), f"COBYQA {n} sha256 {sha(b)}")
        ok(w[:8] in req, f"요청서에 COBYQA {n} 의 {w[:8]} 가 없다")
    for n, a, b, rx in CQ_LINES:
        ls = (d / n).read_text(encoding="utf-8").split("\n")
        ok(re.search(rx, "\n".join(ls[a - 1:b])) is not None, f"COBYQA {n} :{a}–{b} 에 /{rx}/ 가 없다")
    print("COBYQA 원문 확인함")

print("이 자리에 없어 바이트를 보지 못한 것", skipped or "없음")
print("확인", n_ok, "· 문제", len(bad))
for x in bad:
    print("문제:", x)
sys.exit(1 if bad else 0)
