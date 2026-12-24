"""요청서 `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md` 의 인용 확인 — 표준 라이브러리만 · 읽기만 · 실행기와 시험 코드 import 0 · venv 0.

보는 것
  1. 요청서가 적은 sha256 · 크기 = 지금 파일의 바이트. 요청서에 나오는 모든 sha256 (64 자리와 앞 8 자리) 을 이 도구가 아는가
  2. 요청서가 적은 줄 번호에 그 내용이 실제로 있는가. 요청서에 나오는 모든 줄 번호가 확인 목록에 들어 있는가
  3. 요청서의 숫자 = 계산의 출력 (v1 의 design_calc · v2 의 design_calc_v2 · 이 폴더의 *.out.txt 와 JSON 둘)
  4. 판정기 규칙의 번호와 이름 = 모형 (judge_model_v4.py 가 정상 기록에서 실제로 부르는 확인). 거부 경우의 표 셋 · 정상 기록의 이름 = 출력. §4-10 의 두 표 = FACTS_v4.json
  5. 시험 표의 이름 수 · 매개변수 수 · 경우 이름의 수 · COBYQA 호출의 합 · 실행 목록의 합. 영역의 상자 시험에 글자로 적은 값 = 모형의 계산
  6. 닫힘 대조표 (원장 §220 의 17 줄 · §215 의 남은 셋 · 두 창의 지적 ID · 적은 이름이 본문에 있는가) · 1저자가 확정할 것 · 단계 표가 빠짐없는가
  7. REQUEST_v3_to_v4.diff = 두 판의 차이. v3 의 §4-7 에 있던 확인의 이름이 이 판에 남아 있는가
  8. (선택) COBYQA 원문의 sha256 과 줄 — `--cobyqa <scipy/_lib/cobyqa 폴더>` 를 줄 때만

부르는 법: python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v4_20261224/check_request.py [--cobyqa DIR] [--req 요청서 사본] [--write-diff]
--write-diff 는 REQUEST_v3_to_v4.diff 를 적는다. 없으면 커밋된 것과 같은지 본다."""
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
REQ = BMS / "docs" / "REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md"
REQ_V3 = BMS / "docs" / "REIL_COBYQA_OPTS_IMPL_REQUEST_v3_20261223.md"
V1 = BMS / "evidence" / "reil_opts2_impl_request_20261223"
V2 = BMS / "evidence" / "reil_opts2_impl_request_v2_20261223"
EV4 = "evidence/reil_opts2_impl_request_v4_20261224/"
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
    ("docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v3_20261223.md", None, "498a9e4f6d8ffe8abada24c164dbbbee9a997dce4494069d5b8a73d717ccf699"),
    (EV4 + "judge_model_v4.py", 155673, "644fdb4bb85c948377e4beff4a2bddfae0bbbdfa0a95af40dc4d513bfb80e63e"),
    (EV4 + "field_table_v4.py", 26932, "94fcef1fc2455f0d0518cb4702ce0464343b06222ac5e8c78727708b4114c9e0"),
    (EV4 + "FIELD_TABLE_v4.json", 274435, "5cf6bad42896f4b26131fb194b9f837299fb3677ca75837e3507c87ec6c19be2"),
    (EV4 + "facts_v4.py", 42748, "54ad5e0e6b35114bbb67871dfb0faa25fb53a9d9154c46e76f492604b9802c8e"),
    (EV4 + "FACTS_v4.json", 183949, "b225ffceb0e388d2e9e7e15bff5168a376e7553236d4d0f21971fe9d66d67d8a"),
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
    (RUN, 66, 66, r"^TIMES_S = "), (RUN, 71, 71, r"^LIMITS_A = "), (RUN, 973, 973, r"^def _first_fail\("), (RUN, 978, 978, r"^def _describe\("),
    (RUN, 1128, 1145, r"^    def _p5\((?s:.*)행의 시각 근거(?s:.*)초과로 본다(?s:.*)900 s 안으로 본다"),
    (H, 598, 622, r"^def exact_residuals\((?s:.*)^def feasibility_class\((?s:.*)numerically_accepted"), (H, 642, 642, r"^def active_set\("),
    (H, 798, 802, r"^        except BaseException as e:(?s:.*)\"label_error\": info"), (H, 868, 872, r"row\[\"termination\"\] == \"unclassified\"(?s:.*)raise mon\.Structural"),
    (C5, 487, 491, r"rss_fn\((?s:.*)감시 실패 \(메모리 표본\)"), (C5, 503, 507, r"disk_fn\((?s:.*)감시 실패 \(디스크 표본\)"),
    ("tests/test_reil_c4_0a_fix.py", 150, 219, r"^class _FakeQueue:(?s:.*)^def _scripted_supervise\("),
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
    (RUN, 248, 248, r"^def _canon\("), (RUN, 1197, None, r"# P3 반환 행 신원"), (MON, 184, 184, r"\"partial\": _jsonable\(s\.partial\)"), (MON, 189, 189, r"\"structural\", None, \{\"kind\": \"structural\", \"origin\": \"worker\""),
    (MON, 193, 193, r"^def _states\("), (MON, 288, 288, r"구조 오류: \{s\.get\('type'\)\}(?s:.*)\[:400\]"),
    (MON, 397, 410, r"^    snap = clock\(\) - t0(?s:.*)RECORD_INCOMPLETE(?s:.*)OUTPUT_LIMIT_EXCEEDED(?s:.*)return \{\"record_state\": state"),
    (MON, 232, 232, r"\"task_id\": None, \"kind\": \"structural\""),
    (HB, 959, 959, r"rho_denominators"), (HB, 1217, 1217, r"rho_denominators"), (CNT, 959, 959, r"len\(st\) != 1"),
    (T6, 108, 108, r"^def _fake_emit\(out\)"), (T6, 151, 151, r"\"cobyqa_options\", lambda: "),
] + [(TC, n, n, r"-I(?!.*-B)") for n in (38, 44, 179, 197, 256, 275, 541, 599, 643, 729)]
CQ_LINES = [("main.py", 1451, 1468, r"RADIUS_SUCCESS: \"The lower bound for the trust-region \"(?s:.*)MAX_EVAL_WARNING(?s:.*)MAX_ITER_WARNING(?s:.*)linear algebra"),
            ("main.py", 983, 988, r"options\[Options\.RHOBEG\] < options\[Options\.RHOEND\]"),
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
def numbers():
    """요청서에 넣은 수와 표 — 모두 이 폴더의 출력과 JSON 에서 읽는다 → {이름: 값}. 요청서를 지을 때 쓴 것과 같은 함수다."""
    txt = {p.name.split(".")[0]: p.read_text(encoding="utf-8") for p in HERE.glob("*.out.txt")}
    jm, ft, fc, fs, fa, rr = (txt[k] for k in ("judge_model_v4", "field_table_v4", "field_table_v4_checks", "field_table_v4_shape", "facts_v4", "random_runs_v4"))
    T = json.loads((HERE / "FIELD_TABLE_v4.json").read_text(encoding="utf-8"))
    F = json.loads((HERE / "FACTS_v4.json").read_text(encoding="utf-8"))
    G, P = F["갈리는 사실"], F["고정한 사실"]

    def c(v):
        return f"{int(str(v).replace(',', '')):,}"

    def one(pat, text):
        m = re.findall(pat, text)
        assert len(m) == 1, (pat, m[:5])
        return m[0]

    def file(name):
        b = (HERE / name).read_bytes()
        return f"{len(b):,} B `{hashlib.sha256(b).hexdigest()}`"

    NUM = {
        "모형": file("judge_model_v4.py"), "칸도구": file("field_table_v4.py"), "칸표": file("FIELD_TABLE_v4.json"), "사실도구": file("facts_v4.py"), "사실표": file("FACTS_v4.json"),
        "무작위도구": file("random_runs_v4.py"), "경우도구": file("cases_v4.py"),
        "봉인자리": len(P["봉인 MANIFEST 의 sha256"]["자리"]), "배열자리": len(P["배열 MANIFEST 의 sha256"]["자리"]),
        "입력자리": sum(v[0] for v in G["입력 하나의 sha256 (봉인 · 배열 · 자료가 아닌 것)"]["자리"].values()),
        "자료자리": sum(v[0] for v in G["입력 하나의 sha256 (자료 파일)"]["자리"].values()),
        "본칸": f"{len(T['본다']) + len(T['일부만 본다']):,}", "사실밖": len(F["사실에 들지 않은 칸"]),
    }
    NUM["정상"] = one(r"A\. 정상 기록 (\d+) — 모두", jm)
    NUM["폴더경우"], NUM["바로경우"], NUM["더한경우"] = one(r"폴더의 사본으로도 보는 것 (\d+)", jm), one(r"확인 함수를 바로 불러서만 보는 것 (\d+)", jm), one(r"v4 에서 더한 것 (\d+)", jm)
    NUM["거부"] = str(sum(int(NUM[k]) for k in ("폴더경우", "바로경우", "더한경우")))
    NUM["깨짐"] = one(r"읽지 못하거나 꼴이 다른 파일 15 × 5 = (\d+)", jm)
    a, b, d, e = one(r"C\. 확인을 하나씩 뺀 판정기 — 모형이 나눈 확인 (\d+) \(시작점 (\d+) · 옵션 (\d+)\) 가운데 위의 거부 " + NUM["거부"] + r" 만으로는 (\d+) 을", jm)
    NUM["확인"], NUM["확인시작점"], NUM["확인옵션"] = a, b, d
    x = one(r"확인을 하나씩 뺀 판정기 (\d+) — 거부 경우 " + NUM["거부"] + r" 가 알아챔 (\d+) · 칸 표가 더 알아챔 (\d+) · 사본 표가 더 알아챔 (\d+) · 알아채지 못함 (\d+)", fc)
    assert x[0] == a and int(x[1]) == int(a) - int(e) and sum(map(int, x[1:])) == int(a)
    NUM["뺌거부"], NUM["뺌칸표"], NUM["뺌사실"], NUM["뺌겹침"] = x[1:]
    NUM["뺌앎"] = str(int(a) - int(x[4]))
    for k, name in (("전체완주", "full_complete"), ("전체중단", "full_stopped_at_row_9"), ("전체건너뜀", "full_without_the_rho_of_row_10")):
        NUM[k] = one(rf"  {name}: start_match 참 · options_binding 참 · 대조 ([\d,]+) ", jm)
    NUM["전체중단완료"] = one(r"full_stopped_at_row_9: start_match 참 · options_binding 참 · 대조 [\d,]+ \(관측 일치 ([\d,]+) ", jm)
    w = re.findall(r"줄인 표의 시험 (\d+) 가운데 깨진 것 (\d+) · 전체 크기에서 거부한 정상 기록 (.+)", jm)
    assert len(w) == 4 and {v[1] for v in w} == {"0"} and int(w[0][0]) == int(NUM["정상"]) + int(NUM["거부"])
    NUM["줄인시험"] = w[0][0]
    NUM["실제같음"] = one(r"같은 기록 15 / (15)", jm)
    NUM["실제행"] = one(r"  2026-12-08: start_match 참 · options_binding 참 · 대조 ([\d,]+) \(관측 일치 7,040 ", jm)
    NUM["칸"], per = one(r"1\. 칸 (\d+) \((파일별 [^)]*)\)", ft)
    NUM["칸"], NUM["칸파일별"] = c(NUM["칸"]), per.replace("파일별 ", "")
    NUM["칸기록"], NUM["칸거부"], NUM["칸받음"] = map(c, one(r"바꾼 기록 (\d+) = 거부 (\d+) \+ 받아들임 (\d+)", ft))
    NUM["칸셋다"], NUM["칸일부"], NUM["칸안봄"], NUM["까닭"] = map(c, one(r"셋 다 거부 (\d+) · 일부만 거부 (\d+) · 보지 않음 (\d+) — 까닭 (\d+) 가지 · 까닭 없는 칸 0", ft))
    two = re.findall(r"^   (.+?) \((\d+) \+ (\d+)\): ", ft[ft.index("3. 받아들이는 칸의 까닭"):], flags=re.M)
    assert len(two) == int(NUM["까닭"]) and sum(int(v[1]) for v in two) == int(NUM["칸안봄"]) and sum(int(v[2]) for v in two) == int(NUM["칸일부"])
    NUM["까닭안봄"], NUM["까닭일부"], NUM["까닭둘다"] = (sum(int(v[1]) > 0 for v in two), sum(int(v[2]) > 0 for v in two), sum(int(v[1]) > 0 and int(v[2]) > 0 for v in two))
    NUM["자료식별"] = re.search(r"\n   자료와 환경의 식별 \((\d+) \+ \d+\): ", ft)[1]
    NUM["꼴칸"], NUM["꼴합성만"], NUM["꼴실제만"] = one(r"전체 크기 합성 기록의 칸 (\d+) .*?합성에만 있는 칸 (\d+) \(2b 가 더하는 칸\) · 실제에만 있는 칸 (\d+) ", fs)
    NUM["꼴칸"] = c(NUM["꼴칸"])
    NUM["무작위"] = one(r"A\. 무작위 정상 실행 (\d+) — 두 항목 모두 참 600 · 잘못 거부 0", rr)
    NUM["무작위행"], NUM["무작위첫멈춤"], NUM["무작위건너뜀"], NUM["무작위무평가"], NUM["무작위부분"] = one(
        r"섞인 것: 행 ([\d,]+) · 첫 wave 에서 멈춘 실행 (\d+) · ρ 를 하나라도 건너뛴 실행 (\d+) · 평가가 없는 행이 든 실행 (\d+) · 돌려받은 부분 기록 (\d+) ", rr)
    NUM["변조"], NUM["변조종류"] = one(r"B\. 같은 실행에 변조 하나씩 (\d+) \(변조의 종류 (\d+)\) — 적힌 항목이 거짓 600 · 놓침 0", rr)
    NUM["섞은"] = one(r"C\. 사실 하나만 다른 두 실행을 섞은 기록 (\d+) — 거부 \d+ · 받아들임 0", rr)
    kinds = one(r"   멈춘 꼴: (.+)", rr).split(" · ")
    NUM["멈춘꼴"] = str(len(kinds) - 1)
    assert kinds[0].startswith("멈추지 않음")
    total = re.findall(r"^일부만 바꾼 기록 (\d+) · 등록한 값을 모두 바꾼 기록 (\d+) — 받아들인 것 0$", fa, flags=re.M)
    assert len(total) == 1 and int(total[0][1]) == len(P) and int(total[0][0]) == sum(d["하나씩"] + d["여럿씩"] for d in [*G.values(), *P.values()])
    assert re.search(r"^다\. 한 칸만 바꿔도 거부되는 칸 가운데 어느 사실에도 들지 않은 것 0$", fa, flags=re.M) and NUM["사실밖"] == 0
    assert all(d["모두 함께"] != "받아들임" for d in P.values()) and "받아들임" not in {w for d in [*G.values(), *P.values()] for v in d["자리"].values() for w in v[1:]}
    NUM["갈리는"], NUM["고정"] = len(G), len(P)
    NUM["갈리는한칸"], NUM["갈리는섞음"] = c(sum(d["하나씩"] for d in G.values())), c(sum(d["여럿씩"] for d in G.values()))
    NUM["고정한칸"], NUM["고정섞음"] = c(sum(d["하나씩"] for d in P.values())), c(sum(d["여럿씩"] for d in P.values()))
    NUM["사실기록"] = c(int(total[0][0]) + int(total[0][1]))
    NUM["시험갈리는"], NUM["시험고정"] = map(c, one(r"등록 시험이 쓰는 것 갈리는 사실 (\d+) · 고정한 사실 (\d+) ", fa))
    FIFTEEN = ("STORE_A", "ROWS_A", "SUPERVISOR_A", "HEADER", "IDENTITY", "COUNTS", "ROW_INTEGRITY_A", "WARNINGS", "RULE_A", "RESOURCES", "OPERATION", "END_RECORD", "RUN_A", "META", "PRECHECK")
    FAMILY = (("중지의 까닭 — ", "중지의 까닭 — ", "중지의 까닭 (이것인가, 마감인가)"), ("승인 블록의 ", "승인 블록의 ", "승인 블록의 칸"), ("비용 규칙의 tick — ", "비용 규칙의 tick — ", "비용 규칙의 tick 에 적힌 수"),
              ("부르지 않은 wave 의 ", "부르지 않은 wave 의 ", "부르지 않은 wave 의 계획"), *((h, "wave 의 ", "wave 의 계획") for h in ("wave 의 번호", "wave 의 작업", "wave 의 첫 unit")))

    def files_of(places):
        got = {n.split(".")[0].split("[")[0] for n in places}
        assert got <= set(FIFTEEN) | {"mat"}, got
        return [f for f in FIFTEEN if f in got]

    def rows_of(facts):
        """→ [(줄의 이름, 든 사실들, 자리의 수들, 칸의 수들, 기록들, 하나씩, 여럿씩, 모두 함께)] — 같은 갈래의 사실은 한 줄에 모은다."""
        out = {}
        for name, d in facts.items():
            head, title = next(((cut, w) for h, cut, w in FAMILY if name.startswith(h)), ("", name))
            r = out.setdefault(title, [[], [], [], [], 0, 0, []])
            r[0].append(name.removeprefix(head).removesuffix("인가, 마감인가"))
            r[1].append(len(d["자리"])), r[2].append(sum(v[0] for v in d["자리"].values()))
            r[3] += [f for f in files_of(d["자리"]) if f not in r[3]]
            r[4] += d["하나씩"]
            r[5] += d["여럿씩"]
            r[6].append(d.get("모두 함께"))
        return out

    def span(v):
        return c(v[0]) if min(v) == max(v) else f"{c(min(v))} – {c(max(v))}"

    def short(files):
        left = [f for f in FIFTEEN if f not in files]
        return "열다섯 모두" if not left else f"{len(files)} — {' · '.join(left)} 를 뺀 모두" if len(files) > 9 else " · ".join(f for f in FIFTEEN if f in files)

    def say(v):
        return " + ".join(("옵션 " if w.split()[0] == "options_binding" else "시작점 ") + w.split()[1] + " `" + w.split()[2] + "`" for w in v.split(" + "))

    def md(kind):
        more = kind == "고정"
        out = ["| 사실 | 자리 (칸) | 적힌 기록 |" + (" 모두 함께 바꾸면 걸리는 곳 |" if more else ""), "|---|---|---|" + ("---|" if more else "")]
        for title, (names, places, cells_, files, few, many, whole) in rows_of(P if more else G).items():
            label = title if len(names) == 1 else f"{title} {len(names)} — " + " · ".join(names)
            out.append(f"| {label} | {span(places)} ({span(cells_)}) | {short(files)} |" + (f" {' / '.join(dict.fromkeys(map(say, whole)))} |" if more else ""))
        return "\n".join(out).replace("|0|", "\\|0\\|")

    NUM["표갈리는"], NUM["표고정"] = md("갈리는"), md("고정")

    # ---------------------------------------------------------------- 거부 경우의 표 (cases_v4.out.txt 에서)
    CASES = txt["cases_v4"]
    KOR = {"시작점": "시작점", "옵션": "옵션"}
    SAY = {                                                                 # 이름만으로 뜻이 안 보이는 경우에만 붙이는 설명
        "box_file": "MANIFEST 는 그대로 두고 상자 파일만", "npy_file": "파일 하나", "options_file": "MANIFEST 는 그대로",
        "unit_hidden_wrong_reason": "`J_V\\|A1\\|0` 을 끝점 관문의 까닭으로 숨김", "unit_hidden_data_gate": "같은 행의 J_D 와 ρ 를 함께 자료 관문으로 숨김",
        "rho_hidden": "앞 조건이 맞는 ρ 를 미실행으로", "rho_hidden_before_the_stop": "둘째 ρ 에서 중지된 실행에서, 이미 끝난 첫 ρ 를 미실행으로",
        "pair_swap": "두 작업의 번호와 시작점을 맞바꿈", "unit_swap": "`J_V\\|A0\\|0` 과 `J_V\\|A1\\|0` 의 행을 맞바꿈", "row_order_in_unit": "이웃한 두 행의 자리를 바꿈",
        "duplicate_row": "앞 행을 한 번 더 넣음", "missing_row": "`J_V\\|A1\\|0` 의 행 하나를 뺌", "rows_a_only": "한쪽 사본만",
        "no_call_with_value": "평가 수 0 의 오류 행으로 바꾼 뒤 `x_first` 에 예측을 적음", "no_call_without_note": "평가 수 0 의 오류 행으로 바꾼 뒤 까닭을 지움",
        "evaluated_without_value": "평가 수는 그대로 두고 `null` 로", "partial_no_call_with_value": "평가 수 0 의 부분 기록에 값",
        "unit_never_observed": "`J_V\\|A1\\|0` 의 128 행이 모두 미관측인데 인계 목록에 있음", "partial_missing_in_row": "행의 사본만 지움", "partial_missing_in_line": "감시 줄의 항목만 지움",
        "one_value_everywhere": "`final_tr_radius` 를 세 파일과 모든 행에서", "supervisor_x0": "한 작업의 시작점",
    }
    SEALED = {"planned_value", "documented_false", "accepted_false", "implementation_names"}

    def cases():
        """→ [(묶음, 이름, [(항목, 번호, 확인)], 바탕, 고정값도, [(기록 이름들, 칸의 글)])]"""
        out, group = [], None
        for ln in CASES.splitlines():
            if ln.startswith("== "):
                group = ln[3:]
                if group.startswith("같은 기록에서"):
                    break
            elif ln.startswith("   "):
                files, _, what = ln.strip().partition(": ")
                out[-1][5].append((files.split(" · "), what))
            elif " — " in ln:
                name, what, base, *rest = ln.split(" — ")
                out.append((group, name, [tuple(w.split()) for w in what.split(" · ")], base.replace("바탕 ", ""), bool(rest), []))
        return out

    def cells(what):
        """칸의 글을 표에 넣을 꼴로 — 자리마다 칸 이름 (여섯을 넘으면 앞의 셋과 수)."""
        out = []
        for part in what.split(" / "):
            at = re.match(r"\[([^\]]+)\] (.*)", part) if not part.startswith("[]") else None
            where, names = (at[1], at[2]) if at else ("", part)
            names = [n.removeprefix("행의 ").removeprefix("[].") for n in names.split(" · ")]
            names = [re.sub(r"^(\S+)( ×\d+)?$", r"`\1`\2", n) for n in names]
            some = " · ".join(names) if len(names) <= 6 else " · ".join(names[:3]) + f" 등 {len(names)} 칸"
            where = re.sub(r"^작업 \d+ … 작업 \d+ 의 (\d+) 곳$", r"작업 \1 곳", where)
            out.append((where.replace("|", "\\|") + ": " if where else "") + some)
        return " / ".join(out)

    def folder_table(kind):
        """폴더로도 보는 경우 하나에 줄 하나 — kind '시작점' 은 시작점 항목이 걸리는 것 (seal_manifest 는 옵션 쪽에 둔다)."""
        rows = [x for x in cases() if x[0].startswith("폴더의 사본")]
        mine = [x for x in rows if (x[2][0][0] == "시작점" and len(x[2]) == 1) == (kind == "시작점")]
        out = ["| 걸리는 확인 | 경우 | 바탕 | 바꾸는 칸 |", "|---|---|---|---|"]
        for _, name, what, base, pins, changed in mine:
            check = f"{what[-1][1]} `{what[-1][2]}`" + (" (두 항목 모두)" if len(what) > 1 else "")
            if base == "다시 지음":
                text = "기록 전체를 그 꼴로 다시 지음"
            elif name in SEALED:
                own = [n for n in changed[0][1].split(" · ") if n.startswith("opt.")]
                assert changed[0][0] == ["재료"] and len(own) == 1 and pins, name
                assert sum(len(fs) * len(w.split(" · ")) for fs, w in changed[1:]) == 24, name      # 봉인 MANIFEST 가 적힌 21 과 옵션 표가 적힌 3
                text = f"재료의 `{own[0].removeprefix('opt.')}` · 봉인 MANIFEST 와 옵션 표의 sha256 이 적힌 자리 전부 (24) · 판정기의 고정값 둘"
            else:
                assert not pins, name
                text = " / ".join(f"{'재료' if fs == ['재료'] else ' · '.join(f'`{f}`' for f in fs)} — {cells(w)}" for fs, w in changed)
            out.append(f"| {check} | `{name}`" + (f" ({SAY[name]})" if name in SAY else "") + f" | {'—' if base == '다시 지음' else f'`{base}`'} | {text} |")
        return "\n".join(out), len(mine)

    def direct_table():
        """함수를 바로 불러서만 보는 경우 — 걸리는 확인마다 한 줄."""
        rows = [x for x in cases() if x[0].startswith("함수를 바로")]
        by = {}
        for g, name, what, base, _, _ in rows:
            by.setdefault(tuple(what), []).append(f"`{name}`" + ("" if "v4 에서 더함" not in g else " ＋"))
        out = ["| 걸리는 확인 | 경우 |", "|---|---|"]
        order = sorted(by, key=lambda k: (k[0][0] != "시작점", int(k[0][1])))
        out += [f"| {' · '.join(f'{a} {b} `{c_}`' for a, b, c_ in k)} | {' · '.join(by[k])} |" for k in order]
        return "\n".join(out), len(rows)

    NUM["표폴더시작점"], NUM["폴더시작점"] = folder_table("시작점")
    NUM["표폴더옵션"], NUM["폴더옵션"] = folder_table("옵션")
    NUM["표바로"], NUM["바로모두"] = direct_table()
    assert NUM["폴더시작점"] + NUM["폴더옵션"] == int(NUM["폴더경우"]) and NUM["바로모두"] == int(NUM["바로경우"]) + int(NUM["더한경우"])
    NUM["현행항목"] = one(r"기록만으로 정해지는 항목 (\d+) — 폴더로 보는 정상 7 과 거부 " + NUM["폴더경우"] + " 에서 모두 참", CASES)
    NUM["칸바탕"] = str(len(re.findall(r'"\w+"', re.search(r"^BASES = \((.*?)\)$", (HERE / "field_table_v4.py").read_text(encoding="utf-8"), re.M | re.S)[1])))
    assert txt["cost_v4"].startswith("파이썬 3.11.")
    for k, name in (("초바로", "직접 부르기"), ("초칸", "칸 하나씩"), ("초사실", "사실의 자리를 일부만")):
        NUM[k] = one(rf"^{name}.*?: (?:기록 [\d,]+ · )?(\d+) s · ", "\n".join(x for x in txt["cost_v4"].splitlines() if x.startswith(name)))
    NUM["억사실"] = one(r"(?m)^사실의 자리를 일부만: 기록 [\d,]+ · \d+ s · 가장 많이 쓴 기억 장치 ([\d,]+) MiB$", txt["cost_v4"])
    assert one(r"(?m)^사실의 자리를 일부만: 기록 ([\d,]+) · ", txt["cost_v4"]) == f'{int(NUM["시험갈리는"].replace(",", "")) + int(NUM["시험고정"].replace(",", "")):,}'
    return NUM


TEMPLATES = [
    '파일의 칸 | 기록에 적힌 모든 자리 (봉인 ⟦봉인자리⟧ · 배열 ⟦배열자리⟧) | §4-7 의 12 · 옵션',
    '`evidence/reil_opts2_impl_request_v4_20261224/` 의 `judge_model_v4.py` ⟦모형⟧ · `field_table_v4.py` ⟦칸도구⟧ · `FIELD_TABLE_v4.json` ⟦칸표⟧ · `facts_v4.py` ⟦사실도구⟧ · `FACTS_v4.json` ⟦사실표⟧ |',
    '기록 (오류로 끝난 행도 있는 것) 의 칸 ⟦꼴칸⟧ 과 실제 기록의 칸 | 합성에만 있는 것 ⟦꼴합성만⟧ 은 모두 2b 가 더하는 칸이고, 실제에만 있는 것 ⟦꼴실제만⟧ 는 그 실행에서 난 경고의 글이다',
    '| 정상 기록 ⟦정상⟧ (드물지만 있을 수 있는 중지와,',
    '건너뜀) | 두 항목 모두 참 · 대조한 시작점 ⟦전체완주⟧ · ⟦전체중단⟧ · ⟦전체건너뜀⟧ | 〃 D |',
    '지은 기록 | 두 항목 모두 참 · 관측 일치 ⟦실제행⟧ | 〃 F |',
    '| 무작위로 만든 정상 실행 ⟦무작위⟧ (멈추지 않은 것과 멈춘 꼴 ⟦멈춘꼴⟧ · 작업자마다 다른 진도 ·',
    '없거나 오류로 끝난 행 · 건너뛴 ρ — 행 ⟦무작위행⟧) | 두 항목 모두 참 · 잘못',
    '| **갈리는 사실 ⟦갈리는⟧** — 그 사실 하나만 다르고',
    '자리다. 자리를 하나씩 다른 쪽 값으로 바꾼 기록 ⟦갈리는한칸⟧ 과, 여럿을 묶어 바꾼 기록 ⟦갈리는섞음⟧ (같은 기록은 한 번만 셈)',
    '| **고정한 사실 ⟦고정⟧** — 맞는 값이 하나뿐인 것.',
    '값이 하나뿐인 것. 자리를 하나씩 바꾼 기록 ⟦고정한칸⟧, 여럿을 묶어 바꾼 기록 ⟦고정섞음⟧, 모두 함께 바꾼 기록 ⟦고정⟧ | 모두 거부 — 적힌 자리를',
    '빠짐없는가** — 한 칸만 바꿔도 거부되는 칸 ⟦본칸⟧ 가지 (아래 칸 표) 를 위의',
    '사실들과 맞춰 봄 | 어느 사실에도 들지 않은 칸 ⟦사실밖⟧ | 〃 다 |',
    '| 거부 경우 ⟦거부⟧ (폴더로도 보는 ⟦폴더경우⟧ · 함수를 바로 부르는 ⟦바로경우⟧ · 이 판에서 더한 ⟦더한경우⟧) | 모두 적힌 항목 · 번호',
    '`{}` · `[]` · 글자 · 0) 로 바꾼 ⟦깨짐⟧ | 그 파일을 읽는 항목만 거짓',
    '| 열다섯 기록의 칸 ⟦칸⟧ 가지를 하나씩 바꿈 (값 ·',
    '빠짐 · 처음과 마지막 자리 · 바꾼 기록 ⟦칸기록⟧) | 거부 ⟦칸거부⟧. 칸으로 세면 셋 다 거부 ⟦칸셋다⟧ · 일부만 거부 ⟦칸일부⟧ · 보지 않음 ⟦칸안봄⟧. 뒤의 둘은 까닭 ⟦까닭⟧ 가지로 모두 설명된다 (보지 않는 칸에 쓰는 것 ⟦까닭안봄⟧ · 일부만 보는 칸에 쓰는 것 ⟦까닭일부⟧ · 겹침 ⟦까닭둘다⟧) | `field_table_v4.py`',
    '정상 실행마다 변조 하나 (사본끼리 맞춰 바꾼 ⟦변조종류⟧ 종류 · 기록 ⟦변조⟧) | 적힌 항목이 모두 거짓',
    '다른 무작위 실행 두 개의 칸을 섞은 기록 ⟦섞은⟧ | 모두 거부 | 〃 C |',
    '| 확인 ⟦확인⟧ 을 하나씩 뺀 모형 | 거부 경우 ⟦거부⟧ 이 알아채는 것 ⟦뺌거부⟧ · 칸 표가 더 알아채는 것 ⟦뺌칸표⟧ · 사실 표가 더 알아채는 것 ⟦뺌사실⟧. 남은 ⟦뺌겹침⟧ 는 다른 확인과 겹친다 (§9',
    '글자 차례로) | 줄인 unit 표의 시험 ⟦줄인시험⟧ 은 넷 모두 통과시키고, 전체',
    '배열 MANIFEST 의 sha256 이 적힌 ⟦배열자리⟧ 자리가 모두 적어 둔 값이다.',
    '않는 칸도 적어 둔다.** 열다섯 기록의 칸 ⟦칸⟧ 가지 가운데 ⟦칸안봄⟧ 은 두 항목이 보지 않고, ⟦칸일부⟧ 은 셋 (값 · 형 · 빠짐)',
    '일부만 본다 (§3-4). 보지 않는 칸 가운데 ⟦자료식별⟧ 은 실험 자료 · 패키지 ·',
    '(§3-4) 에서 한 칸만 바꿔도 거부되는 칸 ⟦본칸⟧ 가지를 모두 이 목록과 맞춰',
    '맞춰 보았다. 어느 사실에도 들지 않은 칸은 ⟦사실밖⟧ 이다.',
    '**(가) 갈리는 사실 ⟦갈리는⟧** — 일부만 바꾼 기록 (하나씩 ⟦갈리는한칸⟧ · 여럿씩 ⟦갈리는섞음⟧) 을 모두 거부했다. 모든 자리를',
    '⟦표갈리는⟧',
    '**(나) 고정한 사실 ⟦고정⟧** — 맞는 값이 하나뿐이다. 하나씩 ⟦고정한칸⟧ · 여럿씩 ⟦고정섞음⟧ · 모두 함께 ⟦고정⟧ 을 모두 거부했다.',
    '⟦표고정⟧',
    '봉인과 배열이 아닌 입력의 sha256 을 ⟦입력자리⟧ 자리 (자료 파일이면 ⟦자료자리⟧) 에서 함께 바꾼 것.',
    '`test_t05_judge_start_match_refuses` | 경우 ⟦폴더시작점⟧ | 그 폴더의 사본에서 아래',
    '않는다). `accepts` — 정상 기록 ⟦정상⟧ 를 모두 받아들임 / `refuses`',
    '받아들임 / `refuses` — 거부 경우 ⟦거부⟧ 에서 두 항목의 참 · 거짓',
    '`{}` · `[]` · 글자 · 0) 으로 바꾼 ⟦깨짐⟧ 에서 그 파일을 읽는 항목만',
    '칸을 파일마다 모두 바꿔 넣어 본다 (모두 ⟦칸기록⟧ — 거부 ⟦칸거부⟧ · 받아들임 ⟦칸받음⟧). 항목 · 번호 · 이름이',
    '것까지). `diverging` — 갈리는 사실 ⟦갈리는⟧ · 기록 ⟦시험갈리는⟧ / `pinned` — 고정한 사실 ⟦고정⟧ · 기록 ⟦시험고정⟧. 모두 거부이고, 한 칸만 바꾼',
    '`full_complete` — 두 항목 참 · `checked` ⟦전체완주⟧ / `full_stopped_at_row_9`',
    '`full_stopped_at_row_9` — 참 · ⟦전체중단⟧ (완료 ⟦전체중단완료⟧ · 부분 기록 1) / `full_without_the_rho_of_row_10`',
    '`full_without_the_rho_of_row_10` — 참 · ⟦전체건너뜀⟧. 인계 목록도 모두 견준다 (표',
    '`test_t05_judge_direct_cases` 와 전체 크기 셋이 ⟦초바로⟧ s, `test_t05_judge_one_field_changes`',
    '`test_t05_judge_one_field_changes` 가 ⟦초칸⟧ s, `test_t05_judge_partial_changes`',
    '`test_t05_judge_partial_changes` 가 ⟦초사실⟧ s 였다 (이 컨테이너 · 파이썬',
    '사실의 기록만 들고 있는다 — 많이 쓴 때가 ⟦억사실⟧ MiB 였고, 모두 들고 있으면',
    '`test_t05_judge_direct_cases` — `accepts` (정상 기록 ⟦정상⟧) · `refuses` (거부 경우 ⟦거부⟧) · `unreadable` (⟦깨짐⟧).',
    '**판정기의 거부 경우 — 폴더로도 보는 ⟦폴더경우⟧.** 표는 `cases_v4.py`',
    '현행 판정기의 항목 가운데 기록만으로 정해지는 ⟦현행항목⟧ 이 폴더로 보는 정상 7 과 거부 ⟦폴더경우⟧ 에서 모두 참이다 (`cases_v4.out.txt`',
    '`test_t05_judge_start_match_refuses` (⟦폴더시작점⟧)',
    '⟦표폴더시작점⟧',
    '`test_t06_judge_options_binding_refuses` (⟦폴더옵션⟧)',
    '⟦표폴더옵션⟧',
    '**함수를 바로 불러서만 보는 ⟦바로모두⟧** (`test_t05_judge_direct_cases`',
    '(`test_t05_judge_direct_cases` 의 `refuses` 는 위의 ⟦폴더경우⟧ 과 이 ⟦바로모두⟧ 을 함께 본다). ＋ 는 이 판에서 더한 것이다 (⟦더한경우⟧). 경우마다의 바탕 · 작업',
    '⟦표바로⟧',
    '**정상 기록 ⟦정상⟧** (`accepts`)',
    '일부러 틀리게 쓴 모형 넷은 줄인 표의 시험 ⟦줄인시험⟧ 를 모두 통과했고, 전체 크기의',
    '않는 파일 · 모형이 틀린 것. 보지 않는 칸 ⟦칸안봄⟧ 과 그 까닭은 §3-4 의 칸',
    '계산은 모형에서만 했다** (§3-4). 확인 ⟦확인⟧ 가운데 ⟦뺌앎⟧ 는 빼면 등록한 기대값과 달라진다. 나머지 ⟦뺌겹침⟧ 는 다른 확인이 같은 것을 본다:',
    '표가 다루지 않는 것.** 칸 표는 정상 기록 ⟦칸바탕⟧ 에 나오는 칸을 다룬다. 거기',
    '바꿨다. 여러 칸을 함께 바꾼 기록은 거부 경우 ⟦거부⟧ · 무작위 변조 ⟦변조종류⟧ 종류 · 사실 표 (§4-10)',
    '커졌다.** 모형이 나눈 확인은 v3 의 141 에서 ⟦확인⟧ 로 늘었다 (시작점 ⟦확인시작점⟧ · 옵션 ⟦확인옵션⟧). 사실마다 적힌 자리를 모두',
    '거부할 위험도 는다. 그 위험은 정상 기록 ⟦정상⟧ · 전체 크기 셋 · 2026-12-08 의 행 ⟦실제행⟧ · 무작위 정상 실행 ⟦무작위⟧ 으로 보았고 잘못 거부한 것은',
    '`test_t05_judge_direct_cases` 의 `unreadable` (⟦깨짐⟧) |',
    '것은 §9 의 6). §6-1 의 정상 기록 ⟦정상⟧ 에 없는 꼴을 실행기가 낼 수',
]
PAIR = {"은": "은는", "는": "은는", "이": "이가", "가": "이가", "을": "을를", "를": "을를", "과": "과와", "와": "과와"}


def fill(m):
    """값을 넣고 바로 뒤의 조사를 그 끝소리에 맞춘다 (2 · 4 · 5 · 9 는 받침이 없다)."""
    v, gap, word = str(NUM[m[1]]), m[2] or "", m[3]
    return v + gap + PAIR[word][v[-1] in "2459"] if word else v


NUM = numbers()
told = set()
for x in TEMPLATES:
    told |= set(re.findall(r"⟦([^⟧]+)⟧", x))
    y = re.sub(r"⟦([^⟧]+)⟧(?:( ?)(은|는|이|가|을|를|과|와)(?![가-힣]))?", fill, x)
    ok(y in req, f"계산에서 온 수가 요청서에 없다 — {y[:160]}")
print("계산에서 온 글 조각", len(TEMPLATES), "· 그 안의 값", len(told), "가지")
ok("⟦" not in req, "요청서에 채우지 못한 자리가 있다")
rows_a = json.loads((BMS / "evidence/reil_c4a_20261208/run/ROWS_A.json").read_text(encoding="utf-8"))["rows"]
back = [r for r in rows_a if r["termination"] != "solver_error"]
ok(len(back) == 5141 and all(r["fun"] == r["value"] and r["nfev"] == r["n_eval"] and (r["status"], r["termination"]) == (0, "converged") for r in back)
   and len({r["message"] for r in back}) == 1 and "2026-12-08 의 돌려준 행 5,141 이 모두 그렇다" in req, "§9 의 6 — 돌려준 행 5,141")
ok(len({tuple(sorted(r)) for r in rows_a}) == 1 and len(rows_a[0]) == 41 and "정확히 48 이다 (지금의 41 에 §4-4 의 일곱을 더한 것)" in req, "완료 행의 칸 41")
rho = [r for r in rows_a if r["objective"] == "rho"]
ok(len(rho) == 1408 and "2026-12-08 의 1,408 행이 모두 그렇다" in req, "ρ 의 1,408 행")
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
       and "지금 읽은 기록 열 (`run/` 의 열둘에서 `SUPERVISOR_A` 와 `END_RECORD` 를 뺀 것)" in req and "`SUPERVISOR_A.jsonl` 의 sha256 은 어디에도 적히지 않는다" in req, "끝 기록이 해시를 적는 열 파일")

# 4 -------------------------------------------------------------------- 판정기 규칙의 번호와 이름 · 정상 기록 · 글자로 적은 값 = 모형
spec = importlib.util.spec_from_file_location("judge_model_v4", HERE / "judge_model_v4.py")
J = sys.modules["judge_model_v4"] = importlib.util.module_from_spec(spec)
spec.loader.exec_module(J)
used = set()
for x, make in J.NORMAL.items():
    ok(all(v[0] for v in J.judge(make(), used=used).values()), f"모형이 정상 기록 {x} 를 거부한다")
for x in J.FOLDER_REFUSE + J.DIRECT_REFUSE + J.MORE_REFUSE:
    ok(J.holds(x[1], J.judge(*J.build(x), used=used)), f"모형의 거부 경우 {x[0]}")
ok(len(used) == int(NUM["확인"]), f"모형이 나눈 확인 {len(used)}")
model = {}
for item, n, name, _ in used:
    model.setdefault((item, n), set()).add(name)
every = {x for v in model.values() for x in v}
part = req.split("### 4-7.")[1].split("### 4-8.")[0]
one_, two_ = part.split("**`phase_a.start_match`**")[1].split("**`phase_a.options_binding`**")
items = {int(n): b for n, b in re.findall(r"^(\d+)\. (\*\*(?:.|\n)*?)(?=^\d+\. \*\*|\Z)", one_, re.M)}
ok(sorted(items) == sorted(n for i, n in model if i == "start_match") == list(range(1, 13)), f"시작점 항목의 번호 {sorted(items)}")
for n, b in items.items():
    lead = set()
    b = re.sub(r"(?<=[ (])\d+ `[a-z0-9_]+`", "", b)       # '5 `row_form`' 처럼 다른 번호를 가리키는 말
    for run_ in re.findall(r"((?:`[a-z0-9_]+`(?: · )?)+) (?:—|는 여기서)", b):
        lead |= set(re.findall(r"`([a-z0-9_]+)`", run_)) & every
    if n == 7:                                           # 부분 기록에 쓰는 6 의 확인 — 앞에 partial_ 을 붙인다고 적었다
        extra = {"partial_" + x for x in model["start_match", 6] if x.startswith(("start_", "first_", "no_call_", "eval_")) and x != "no_call_termination"}
        ok("이름은 앞에 `partial_` 을 붙인다" in b and extra <= model["start_match", 7], "7 의 partial_ 이름")
        lead |= extra
    ok(lead == model["start_match", n], f"§4-7 의 {n}: 요청서에만 {sorted(lead - model['start_match', n])} · 모형에만 {sorted(model['start_match', n] - lead)}")
lines = {int(n): set(re.findall(r"`([a-z0-9_]+)`", b)) for n, b in re.findall(r"^\| (\d) \| ([^|]+) \|", two_, re.M)}
ok(lines == {n: v for (i, n), v in model.items() if i == "options_binding"}, f"옵션 항목 {lines}")
ok("정확히 28 이름" in part and "정확히 15 이름 (부른 줄에만 있는 13 을 뺀 것)" in part and [len(J.LINE_KEYS | J.CALLED_KEYS), len(J.LINE_KEYS), len(J.CALLED_KEYS)] == [28, 15, 13],
   "감시 줄의 칸 이름 28 · 15")
ok(len(J.FINISHED) == 48, "완료 행의 칸 이름 48")
ok(int(NUM["봉인자리"]) - 5 == 16 and "적힌 나머지 16 자리" in part, "봉인 sha256 이 적힌 나머지 자리")


def names_in(cell):
    return re.findall(r"`([a-z0-9_]+)`", re.sub(r"\([^()]*\)", "", cell))


normal = list(J.NORMAL)
bullets = re.findall(r"^- (.*?): (.*)$", req.split(f"**정상 기록 {len(normal)}** (`accepts`)\n\n")[1].split("\n\n")[0], re.M)
listed_ = [names_in(b) for _, b in bullets]
ok([len(x) for x in listed_] == [7, 10, 14, 6, 2] and [w in h for (h, _), w in zip(bullets, ("일곱", "나머지 열", "열넷", "여섯", "둘"))] == [True] * 5, f"정상 기록의 묶음 {[len(x) for x in listed_]}")
ok(listed_[0] == normal[:7] and sorted(sum(listed_, [])) == sorted(normal), f"정상 기록의 이름 {set(normal) ^ set(sum(listed_, []))}")
ok(set(listed_[0] + listed_[1]) == set(re.findall(r"^  ([a-z0-9_]+): start_match 참", (BMS / "evidence/reil_opts2_impl_request_v3_20261223/judge_model_v3.out.txt").read_text(encoding="utf-8").split("\nB. ")[0], re.M)), "v3 에 있던 정상 열일곱")
for x in listed_[3]:
    ok(x.startswith("invalid_") and J.NORMAL[x]()["END_RECORD"]["validity"]["valid"] is False, f"유효하지 않은 정상 기록 {x}")
for x in listed_[2] + listed_[4]:
    ok(J.NORMAL[x]()["END_RECORD"]["validity"]["valid"] is True, f"유효한 정상 기록 {x}")
full = {r["task_id"]: r for r in J.FULL["full_complete"]()["ROWS_A"]["rows"] if r["task_id"] in (256, 5632)}
wrong = J.predict(full[256]["x0"], *J.box_of("A0"))
text = next(ln for ln in req.split("\n") if ln.startswith("| `test_f8_the_judge_uses_each_regions_own_box` |"))
ok([full[k]["unit"] for k in (256, 5632)] == ["J_V|A2|0", "rho|A0|0"] and [full[k]["run_id"] for k in (256, 5632)] == [0, 0]
   and f"`x_base` = {full[256]['x_base']} · `start_projected` = {full[256]['start_projected']} 인 행을 받아들이고" in text
   and f"({wrong['x_base']} · {wrong['start_projected']}) 은 6 `start_value` 로 거부한다" in text
   and f"`x_base` = {full[5632]['x_base']} · {full[5632]['start_projected']} 를 받아들인다" in text, "test_f8 에 글자로 적은 값")

# 5 -------------------------------------------------------------------- 시험 표 · 경우 이름 · 실행 목록
CELL = r" ((?:[^|\\]|\\.)+) \|"                            # 칸 안의 \\| 는 그대로
rows = re.findall(rf"^\| `(test_[a-z0-9_]+)` \|{CELL}{CELL} (\d+) \|{CELL}$", req, re.M)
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
cases["test_t05_judge_start_match_refuses"], cases["test_t06_judge_options_binding_refuses"] = NUM["폴더시작점"], NUM["폴더옵션"]
three = re.search(r"^- `test_t05_judge_direct_cases` — `accepts` \(정상 기록 (\d+)\) · `refuses` \(거부 경우 (\d+)\) · `unreadable` \((\d+)\)\.$", req, re.M)
ok(three is not None and list(three.groups()) == [NUM["정상"], NUM["거부"], NUM["깨짐"]], "바로 부르는 시험의 세 경우")
cases["test_t05_judge_direct_cases"] = 3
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
ok(len(ast.literal_eval(stops)) == 7 and "일곱 경우 모두 자식마다 가짜 목적함수가 처음 불릴 때" in req, "C5 전역 중지의 일곱 경우")

# 6 -------------------------------------------------------------------- 닫힘 대조표 · 확정할 것 · 단계 표
def finding_ids(text):
    seen = {"C": set(), "A": set()}
    for ln in text.split("\n"):
        who = None
        for tag, cid in re.findall(r"\[([AC])\]|`(C[JKL]-[A-Z]+\d)`", ln):
            who = tag or who
            if cid and who:
                seen[who].add(cid)
    return seen


closing = req.split("## §11 ")[1].split("## §12 ")[0]
new, old = closing.split("**(가) v3 회신의 지적**")[1].split("**(다)")[0].split("**(나) v2 회신의 지적 가운데")
ok([int(x) for x in re.findall(r"^\| (\d+) \|", new, re.M)] == list(range(1, 18)), "닫힘 대조표 (가) 의 줄 1–17")
got = finding_ids(new)
ok(got == {"C": {"CJ-B2", "CK-B5", "CL-B1", "CL-B2", "CL-B3", "CL-IF1", "CL-IF2", "CL-N1", "CL-N2"}, "A": {"CL-IF1", "CL-N1", "CL-N2"}}, f"(가) 의 지적 {got}")
ok([int(x) for x in re.findall(r"^\| (\d+) \|", old, re.M)] == [3, 10, 17] and finding_ids(old) == {"C": {"CJ-B2", "CK-B5"}, "A": set()}, f"(나) 의 세 줄 {finding_ids(old)}")
ledger = (BMS / "docs/REIL_PREREQUISITES_STATUS_20261004.md").read_text(encoding="utf-8")
rows220 = re.findall(r"^\| (\d+) \|", ledger.split("\n## §220 ")[1].split("\n## §221 ")[0], re.M)
ok([int(x) for x in rows220] == list(range(1, 18)), f"원장 §220 의 표 {rows220}")
v3 = REQ_V3.read_text(encoding="utf-8")
v3_every = set(re.findall(r"`([a-z0-9_]+)`", v3.split("### 4-7.")[1].split("### 4-8.")[0])) & every
v3_one = v3.split("**`phase_a.start_match`**")[1].split("**`phase_a.options_binding`**")[0]
for n, b in re.findall(r"^(\d)\. (\*\*(?:.|\n)*?)(?=^\d\. \*\*|\Z)", v3_one, re.M):
    lead = {x for x in re.findall(r"`([a-z0-9_]+)` — ", b)} & v3_every
    ok(lead <= model["start_match", int(n)], f"v3 의 {n} 에 있던 확인이 그 번호에 없다 {sorted(lead - model['start_match', int(n)])}")
v3_closing = v3.split("## §11 ")[1].split("## §12 ")[0]            # 앞 회차의 지적은 v3 의 표가 가리키는 자리로 닫혀 있다 — 그 이름과 절이 이 판에도 있어야 한다
for name in sorted(set(re.findall(r"`([a-z][a-z0-9_]{3,})`", v3_closing))):
    ok(f"`{name}`" in req or any(n.startswith(name + "_") for n in names), f"v3 의 닫힘 대조표에 있던 이름 {name} 이 이 판에 없다")
for sec in sorted(set(re.findall(r"§(\d+-\d+)", v3_closing))):
    ok(f"\n### {sec}. " in req, f"v3 의 닫힘 대조표에 있던 절 {sec} 이 이 판에 없다")
for name in sorted(set(re.findall(r"`([a-z][a-z0-9_]{3,})`", closing))):
    ok(re.search(rf"`{name}`", req.replace(closing, "")) is not None or any(n.startswith(name + "_") for n in names), f"닫힘 대조표의 이름 {name} 이 본문에 없다")
for ad, n in (("AD1", 1), ("AD2", 1), ("AD3", 1), ("AD4", 0), ("AD5", 1)):
    ok(len(re.findall(rf"^\| `{ad}` \|", req, re.M)) == n, f"{ad} 의 행")
ok(re.findall(r"^\| (M\d) ", req, re.M) == [f"M{i}" for i in range(10)], "단계 M0–M9")
ok(re.findall(r"\(\*\*(?:기록 실행 )?(\d)\*\*\)", req) == [str(i) for i in range(1, 8)], "기록 실행 1–7")
q = req.split("## §13 ")[1]
ok(re.findall(r"^(\d+)\. ", q, re.M) == [str(i) for i in range(1, 9)], "§13 의 질문 여덟")

# 7 -------------------------------------------------------------------- 두 판의 차이
diff = "".join(difflib.unified_diff(REQ_V3.read_text(encoding="utf-8").splitlines(keepends=True), req.splitlines(keepends=True), REQ_V3.name, REQ.name, n=0))
if "--req" not in sys.argv:
    if "--write-diff" in sys.argv:
        (HERE / "REQUEST_v3_to_v4.diff").write_text(diff, encoding="utf-8")
    ok((HERE / "REQUEST_v3_to_v4.diff").read_text(encoding="utf-8") == diff, "REQUEST_v3_to_v4.diff 가 두 판의 차이와 다르다")
    print("v3 → v4: 빠진 줄", sum(x.startswith("-") and not x.startswith("---") for x in diff.split("\n")), "· 더한 줄", sum(x.startswith("+") and not x.startswith("+++") for x in diff.split("\n")))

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
