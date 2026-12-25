"""요청서 `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v5_20261224.md` 의 인용 확인 — 표준 라이브러리만 · 읽기만 · 실행기와 시험 코드 import 0 · venv 0.

보는 것
  1. 요청서가 적은 sha256 · 크기 = 지금 파일의 바이트. 요청서에 나오는 모든 sha256 (64 자리와 앞 8 자리) 을 이 도구가 아는가
  2. 요청서가 적은 줄 번호에 그 내용이 실제로 있는가. 요청서에 나오는 모든 줄 번호가 확인 목록에 들어 있는가. 파일 이름을 붙인 줄 번호는 그 파일의 것으로 확인했는가.
     §4-11 의 관계 스물아홉이 드는 줄은 따로 하나씩 본다
  3. 요청서의 숫자와 표 = 계산의 출력 (v1 의 design_calc · v2 의 design_calc_v2 · 이 폴더의 *.out.txt 와 JSON 셋)
  4. 판정기 규칙의 번호와 이름 = 모형 (judge_model_v5.py 가 정상 기록과 거부 경우에서 실제로 부르는 확인). 정상 기록과 거부 경우의 이름 = 모형의 것
  5. 시험 표의 이름 수 · 매개변수 수 · 경우 이름의 수 · COBYQA 호출의 합 · 실행 목록의 합. 영역의 상자 시험에 글자로 적은 값 = 모형의 계산
  6. 닫힘 대조표 (원장 §225 의 17 줄 · §220 의 남은 줄 · 두 창의 지적 ID · 적은 이름이 본문에 있는가) · '차단' 의 뜻 = 원장 §227 의 글 · 1저자가 확정할 것 · 단계 표가 빠짐없는가
  7. REQUEST_v4_to_v5.diff = 두 판의 차이. v4 의 §4-7 에 있던 확인의 이름이 이 판에 남아 있는가
  8. (선택) COBYQA 원문의 sha256 과 줄 — `--cobyqa <scipy/_lib/cobyqa 폴더>` 를 줄 때만
  9. 모형에 글자로 옮겨 적은 것 (중지의 글 · 규칙의 설명 · 입력과 소스의 목록과 고정값) = 실행기 · 감시 모듈 · launcher 의 원문. 원문은 글로만 읽는다

부르는 법: python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v5_20261224/check_request.py [--cobyqa DIR] [--req 요청서 사본] [--write-diff]
--write-diff 는 REQUEST_v4_to_v5.diff 를 적는다. 없으면 커밋된 것과 같은지 본다."""
import ast
import difflib
import hashlib
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BMS = HERE.parents[1]
REQ = BMS / "docs" / "REIL_COBYQA_OPTS_IMPL_REQUEST_v5_20261224.md"
REQ_V4 = BMS / "docs" / "REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md"
V1 = BMS / "evidence" / "reil_opts2_impl_request_20261223"
V2 = BMS / "evidence" / "reil_opts2_impl_request_v2_20261223"
EV5 = "evidence/reil_opts2_impl_request_v5_20261224/"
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
    ("docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md", None, "4815f21e17f08d69ecf95db267bc6f35599c05b4329e61088186d4f4061345b9"),
    (EV5 + "judge_model_v5.py", 340549, "0170e02d890fe8c63eb0a52821e00edd0923892c09deaf4a72783961df0d126a"),
    (EV5 + "loop_v5.py", 73575, "4a43a670365690f91142351eb4521d6417907732cd775306368a81a6e325e44a"),
    (EV5 + "field_table_v5.py", 30206, "117c685931a95e936eecbd384cac883c3ee268702c61a0297e53fc1b52ad6bcb"),
    (EV5 + "FIELD_TABLE_v5.json", 398367, "3d5134e459d29c67a60e3fef7248ab5250bc8ffad1c1818142203668d6fb04ec"),
    (EV5 + "copies_v5.py", 16489, "8eaf50f0c73417c132cf66052406b015122d74d64fc043af067a8cef0f487c86"),
    (EV5 + "COPIES_v5.json", 457066, "8ad5d9bc81fde4cc1565db3881a6bea2ffb2baec4e2072ccd3241ff6c909a621"),
    (EV5 + "facts_v5.py", 84647, "026ffdf237ff2c58ccd5b30ef58fc83661d76708bf654f07badec91dd9ab78c0"),
    (EV5 + "FACTS_v5.json", 266754, "36e87854717992a54643ac1e2fb3f050a65112963c8adb57e9ddad438daed97c"),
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
counted = []
known = [w for _, _, w in PINS + OPTIONAL + [UTIL]] + NEW_BYTES + [w for _, w in COBYQA]
sizes = {f"{n:,}" for _, n, _ in PINS + OPTIONAL + [UTIL] if n} | {"50,694", "55,095", "198", "204"}    # 뒤의 넷 = models.py (선택 8) · AE3 의 셋 (아래 3)
for n in re.findall(r"(?<![\d,])(\d[\d,]*) B(?![A-Za-z0-9_])", req):
    if n not in sizes: counted.append(n)                 # 파일의 크기가 아닌 바이트 수 — 아래 3 에서 계산 출력과 모형의 값에 맞춘다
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
MON, CNT, P0 = "scripts/reil_c4_monitor.py", "tests/c4a_callcount.py", "scripts/reil_p0.py"
OUTER = "evidence/reil_c4a_20261208/00_outer.py"                # 2026-12-08 실행의 바깥 감시 — 글로만 읽는다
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
    (RUN, 1765, 1774, r"options = dict\(h\.OPTIONS\)"), (RUN, 1765, 1771, r"c5\.check_options\("),
    (RUN, 1788, 1788, r"\"implementation_basis\": \{\"path\": IMPL_REQUEST"), (RUN, 1795, 1795, r"\"options\": \{\"sealed_sha256\""),
    (RUN, 1802, 1803, r"^    return \{\"out\": out(?s:.*)\"rehash\": lambda"), (RUN, 1813, None, r"^def _finish_a\("),
    (RUN, 1891, 1891, r"\{SUPERVISOR_NAME\} if rec\[\"calls\"\] else set\(\)"),
    (RUN, 66, 66, r"^TIMES_S = "), (RUN, 71, 71, r"^LIMITS_A = "), (RUN, 973, 973, r"^def _first_fail\("), (RUN, 978, 978, r"^def _describe\("),
    (RUN, 1130, 1145, r"^    def _p5\((?s:.*)행의 시각 근거(?s:.*)초과로 본다(?s:.*)900 s 안으로 본다"),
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
    (T0B2, 201, 231, r"^def test_b0_1_(?s:.*)assert part == "), (TA, 75, 75, r"^def _done\("), (TA, 184, 184, r"^def _prep\("), (TA, 909, 909, r"publish_store_a\("),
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
    # 아래는 이 판에서 새로 든 줄이다
    (P0, 48, 51, r"^SHA_XLSX = .*\n^SHA_UTIL = .*\n^SHA_NOTEBOOK = .*\n^SIZE_XLSX = 10_841_377$"), (LA, 57, 59, r"^EXTRA_EXECUTED = (?s:.*)ENV_PROFILE: \{\"bytes\": 22_333"),
    (LA, 81, 81, r"^LEAVES = \(\"reil_c4_h\""), (LA, 417, 449, r"^def _identity_link\((?s:.*)IDENTITY\.json 대조 예외"), (LA, 712, 750, r"^def _cleanup_group\((?s:.*)rec\.update\(status=status"),
    (LA, 784, 784, r"^def build_argv\("), (RUN, 59, 59, r"^COST_MIN_SAMPLES = 8 "), (RUN, 75, 75, r"^SOURCES_A_RELPATHS = "), (RUN, 81, 81, r"^P0_RESULT = "), (RUN, 82, 82, r"^P0_RESULT_SHA256 = \"3875e650"),
    (RUN, 87, 87, r"^E3A_RUN = "), (RUN, 90, 98, r"^UTIL_BYTES = 33_754\n^E3A_RUN_FILES = \{(?s:.*)\"RULE\.json\": "), (RUN, 105, 107, r"^APPROVAL_KIND = .*\n^APPROVAL_DECISION = .*\n^APPROVAL_SCOPE = "),
    (RUN, 150, 158, r"^_TICK_FIELDS = (?s:.*)^_RULE_TEXT = \{(?s:.*)\"errors\": "), (RUN, 567, 567, r"^def _binding_table\("),
    (RUN, 1142, 1145, r"루프 안 규칙이 닫은 unit 을 t_end 가 초과로 본다(?s:.*)완료 하한 초과를 t_end 가 900 s 안으로 본다"), (RUN, 1178, 1261, r"^        def fail\((?s:.*)# P1 정리(?s:.*)fail\(\"P6\", \"disk_free\""),
    (RUN, 1598, 1605, r"^def _expected_inputs\((?s:.*)return exp$"), (RUN, 1921, 1932, r"^    final_state = (?s:.*)validity = validity_a\((?s:.*)\"store_publish\": pub_rec"),
    (MON, 67, 67, r"kind = \"표본 없음\""), (MON, 75, 81, r"^    def stale\((?s:.*)공백 \(확인 · 표본 아님\)"), (MON, 182, 190, r"except Structural as s:(?s:.*)\"worker_end\"(?s:.*)\"origin\": \"worker\""),
    (MON, 224, 234, r"^def apply_rule\((?s:.*)구조 오류: \{type\(e\)\.__name__\} \(ours · stop_rule\)"), (MON, 232, 233, r"\"task_id\": None, \"kind\": \"structural\", \"origin\": \"ours\", \"stage\": \"stop_rule\""),
    (MON, 238, 238, r"tick=1\.0, disk_every=5\.0, stop_rule=None"), (MON, 290, 290, r"if clock\(\) >= deadline_abs:"), (MON, 311, 311, r"if reason is None and clock\(\) >= deadline_abs:"),
    (MON, 315, 318, r"stop_rule is not None(?s:.*)apply_rule\((?s:.*)break"), (MON, 339, 339, r"작업자가 마감 \("),
    (MON, 255, 255, r"return rss_w\.stale\(now\) or disk_w\.stale\(now\)"), (MON, 314, 314, r"reason = fresh\(clock\(\) - t0\)"), (MON, 330, 330, r"if reason is None and clock\(\) >= deadline_abs:"),
    (MON, 333, 333, r"reason = fresh\(clock\(\) - t0\)"), (MON, 341, 341, r"reason = fresh\(clock\(\) - t0\)"),
    (H, 655, 655, r"^def classify\("), (H, 655, 676, r"^def classify\((?s:.*)\"traceback\": \["),
    (H, 823, 846, r"^    def fun\(x\):$|^    def fun\(x\):\n(?s:.*)err = info"), (H, 837, 873, r"res = minimize\(fun(?s:.*)notify\(\"returned\""), (H, 856, 873, r"if box\.unknown_option:(?s:.*)notify\(\"returned\""),
    (H, 1026, 1083, r"^class _WarnBox:(?s:.*)warnings_n_truncated"),
    (H, 467, 480, r"^def jv_jd\((?s:.*)np\.sqrt(?s:.*)^def rho\((?s:.*)return max\("), (H, 474, 480, r"^def rho\((?s:.*)return float\(\"nan\"\)(?s:.*)return max\("), (H, 807, 878, r"^def _run_local\((?s:.*)^    return row$"),
    (H, 836, 848, r"with warnings\.catch_warnings\(\)(?s:.*)res = minimize\(fun(?s:.*)row\.update\(n_eval="), (H, 856, 859, r"if box\.unknown_option:(?s:.*)raise mon\.Structural"), (H, 875, 875, r"row\.update\(_assess\("),
    (H, 998, 1008, r"comp = r\[\"row\"\], r\[\"region\"\], r\[\"components\"\](?s:.*)comp\[o\] < m(?s:.*)hat\[\"final\"\]"), (H, 1018, 1018, r"^WARN_UNKNOWN_OPTION = \"Unknown solver options\""),
    (HB, 941, 972, r"^def _read_cell_region\((?s:.*)rho_list = "), (LA, 764, 775, r"p\.wait\(timeout=timeout\)(?s:.*)rec\[\"timed_out\"\] = True(?s:.*)rec\[\"wait_s\"\]"),
    (LA, 754, 771, r"^def _run_child\((?s:.*)^    t = clock\(\)$(?s:.*)p = popen\((?s:.*)t_c0 = clock\(\)\n    rec\[\"wait_s\"\] = round\(t_c0 - t, 3\)$"),
    (LA, 1104, 1104, r"timeout = max\(0\.0, t_l0 \+ child_wait_s - clock\(\)\)"), (LA, 1143, 1143, r"child_maxrss_kib=resource\.getrusage\("), (RUN, 306, 306, r"^def _stderr_bytes\(\)"),
    (RUN, 703, 703, r"same_request = \(Path\(bms\) / rel\)\.resolve\(\) == Path\(request\)\.resolve\(\)"), (RUN, 832, 845, r"^    def __call__\(self, snap\)(?s:.*)except Exception(?s:.*)return reason"),
    (RUN, 1520, 1545, r"^def validity_a\((?s:.*)if not \(v or \{\}\)\.get\(\"integrity_ok\"\)\](?s:.*)return \{\"valid\": not reasons"),
    # 아래는 보내기 전 정정 (원장 §229) 에서 새로 든 줄이다
    (RUN, 1785, 1803, r"^    ctx = \{\"util\": util(?s:.*)^    header = \{(?s:.*)\"implementation_basis\": \{\"path\": IMPL_REQUEST(?s:.*)\"header\": header"), (RUN, 1798, 1798, r"\"prepare_elapsed_s\": clock\(\) - t_a0\}"),
    (RUN, 1952, 1952, r"^    t_run0 = clock\(\)$"), (RUN, 2031, 2031, r"for k in h\.c5\.BLAS_VARS:"), (LA, 377, 378, r"\"OMP_NUM_THREADS\": \"1\"(?s:.*)\"OPENBLAS_NUM_THREADS\": \"1\", \"MKL_NUM_THREADS\": \"1\""),
    (H, 814, 814, r"^    t0, c0 = time\.monotonic\(\), time\.process_time\(\)$"), (H, 877, 877, r"cpu=time\.process_time\(\) - c0, state=\"COMPLETED\"\)$"),
    (OUTER, 47, 47, r"^SLICE_S_A = 6600\.0 "), (OUTER, 423, 423, r"\"slice_end_epoch\": slice_end\}$"), (OUTER, 488, 488, r"publish\(watch_part\(ev, name, k, \"begin\"\), begin_bytes\)"), (OUTER, 501, 501, r"publish\(target, dump\(doc\)\)"),
    (MON, 292, 301, r"dead = \[w for w, p in procs\.items\(\)(?s:.*)drain\(\)(?s:.*)비정상 종료 (?s:.*)continue$"), (MON, 336, 337, r"== n_workers:(?s:.*)drain\(\)$"),
    (RUN, 60, 63, r"^PREP_S = 900\.0 (?s:.*)^MEASURE_A = 25_800\.0 (?s:.*)^CLEAN_S = 600\.0 (?s:.*)^RECORD_S = 900\.0 "), (RUN, 736, 740, r"D_clean \+ RECORD_S\}(?s:.*)d_meas = t_run0 \+ MEASURE_A(?s:.*)\"D_rec\": d_clean \+ RECORD_S\}"),
    (RUN, 1905, 1905, r"\"stderr_bytes_at_end\": _stderr_bytes\(\)"), (C5, 73, 73, r"^STRUCTURAL = \(MemoryError, OSError, KeyboardInterrupt, SystemExit, RecursionError\)$"),
    (C5, 187, 194, r"^def termination_of\(res\)(?s:.*)return \"converged\"(?s:.*)MAX_EVAL_WARNING(?s:.*)return \"budget\"(?s:.*)return \"unclassified\"$"),
    (H, 547, 594, r"^def j_vs\((?s:.*)np\.linspace\((?s:.*)^    return rec$"), (H, 712, 723, r"^def _evaluate\((?s:.*)jv, jd = jv_jd\((?s:.*)return rho\(jv, jd, den\[0\], den\[1\]\)"),
    (H, 88, 88, r"^_OURS = frozenset\(.*__file__, e3a\.__file__, mon\.__file__, c5\.__file__, str\(HERE\.with_name\(\"reil_c4_hb\.py\"\)\)"), (H, 860, 863, r"^    if err is not None:\n        row\.update\(termination=\"solver_error\", witness=\"invalid:SOLVER_ERROR\"(?s:.*)n_out_NE=None\)$"),
    (H, 860, 875, r"^    if err is not None:\n        row\.update\(termination=\"solver_error\"(?s:.*)^    else:\n        x = row\[\"x\"\](?s:.*)^        row\.update\(_assess\(task, ctx, x, prob, acc\)\)$"),
    (H, 824, 828, r"^    def fun\(x\):\n        count\[\"n\"\] \+= 1\n(?s:.*)progress\(count\[\"n\"\]\)\n        v = _evaluate\("),
    (OUTER, 132, 133, r"^    os\.link\(tmp, path\)\n    os\.unlink\(tmp\)$"),
    (H, 773, 792, r"^def _assess\((?s:.*)value, comp = _evaluate\((?s:.*)w = witness\((?s:.*)\"witness\": w"), (H, 828, 828, r"v = _evaluate\(task, ctx, prob\[\"full\"\]\(x\), model_run\)\[0\]"),
] + [(TC, n, n, r"-I(?!.*-B)") for n in (38, 44, 179, 197, 256, 275, 541, 599, 643, 729)]
REL_LINES = [                                            # §4-11 의 관계 스물아홉이 드는 줄 (관계의 차례)
    (MON, 281, 343, r"while reason is None:(?s:.*)rss_w\.observe(?s:.*)apply_rule\((?s:.*)disk_w\.observe(?s:.*)t_stop = clock\(\)"), (MON, 319, 335, r"if ta - last_disk_try >= disk_every:(?s:.*)disk_w\.observe(?s:.*)break"),
    (MON, 302, 341, r"tb = clock\(\)(?s:.*)rss_w\.observe(?s:.*)apply_rule\((?s:.*)disk_w\.observe(?s:.*)정상 종료 직전"), (MON, 290, 290, r"if clock\(\) >= deadline_abs:"), (MON, 311, 311, r"clock\(\) >= deadline_abs:"), (MON, 330, 330, r"clock\(\) >= deadline_abs:"),
    (RUN, 853, 871, r"done = snap\.get(?s:.*)excluded_solver_error(?s:.*)n_rem = sum\(1 for t in planned if t not in done\)"), (RUN, 59, 59, r"^COST_MIN_SAMPLES = 8 "),
    (RUN, 872, 876, r"len\(eligible\) >= COST_MIN_SAMPLES(?s:.*)proj = now \+ \(n_rem \* self\.maxfev \* c_med\) / self\.n_workers"),
    (RUN, 864, 888, r"\"format\"(?s:.*)\"cost\"(?s:.*)\"unit\"(?s:.*)return reason"), (MON, 315, 318, r"apply_rule\((?s:.*)break"), (MON, 257, 262, r"def handle\(msg\):(?s:.*)\"done\""),
    (RUN, 853, 863, r"done = snap\.get(?s:.*)fmt\.append"), (MON, 200, 201, r"if tid in ev\[\"done\"\]:(?s:.*)COMPLETED"), (RUN, 855, 875, r"eligible\.append(?s:.*)c_med = cs\[len\(cs\) // 2\]"),
    (RUN, 794, 829, r"def _unit_tick\((?s:.*)self\._closed\[u\] = now(?s:.*)first_reason = text"), (MON, 273, 274, r"for w in range\(n_workers\)"), (MON, 165, 173, r"\"worker_start\"(?s:.*)\"start\", tid"),
    (MON, 166, 186, r"for task in tasks:(?s:.*)\"done\", tid"), (MON, 166, 187, r"for task in tasks:(?s:.*)\"worker_end\""), (MON, 169, 171, r"if clock\(\) >= deadline_abs:(?s:.*)\"next_task\": task\[\"task_id\"\](?s:.*)break"),
    (MON, 182, 190, r"\"structural\", tid(?s:.*)\"worker_end\"(?s:.*)\"origin\": \"worker\""), (MON, 224, 234, r"\"origin\": \"ours\", \"stage\": \"stop_rule\""), (MON, 264, 272, r"def drain\((?s:.*)except queue\.Empty:(?s:.*)return False"),
    (MON, 353, 367, r"p\.kill\(\)(?s:.*)alive_after = sum\((?s:.*)\"exitcodes\""), (MON, 204, 204, r"n_eval_observed"), (MON, 336, 342, r"== n_workers:(?s:.*)drain\(\)(?s:.*)break"),
    (MON, 275, 281, r"전에 시작하지 못했다(?s:.*)while reason is None:"), (MON, 162, 190, r"^def worker_loop\((?s:.*)for task in tasks:(?s:.*)\"origin\": \"worker\""), (MON, 281, 300, r"handle\(q\.get\(timeout=tick\)\)(?s:.*)drain\(\)(?s:.*)비정상 종료 "),
    (H, 873, 873, r"^        notify\(\"returned\", \{"),
    (MON, 344, 364, r"if reason is not None:(?s:.*)limits\[\"grace\"\](?s:.*)p\.kill\(\)(?s:.*)p\.join\(5\)(?s:.*)p\.join\(limits\[\"grace\"\]\)(?s:.*)drain\(0\.1\)(?s:.*)alive_after = "),
    (MON, 360, 360, r"^    drained_ok = drain\(0\.1\)$"), (MON, 367, 367, r"\"exitcodes\": \{w: p\.exitcode"),
    (MON, 357, 367, r"^    else:(?s:.*)p\.join\(limits\[\"grace\"\]\)(?s:.*)\"exitcodes\": \{w: p\.exitcode"), (MON, 281, 285, r"while reason is None:(?s:.*)handle\(q\.get\(timeout=tick\)\)(?s:.*)except queue\.Empty"),
    (MON, 314, 316, r"reason = fresh\((?s:.*)rule_snapshot\(tasks, ev, shared_prog, clock\(\) - t0, t0\)"), (RUN, 794, 825, r"def _unit_tick\((?s:.*)in_progress(?s:.*)미완 (?s:.*)unobserved"),
    (MON, 281, 289, r"handle\(q\.get\(timeout=tick\)\)(?s:.*)if ev\[\"structural\"\]:(?s:.*)구조 오류: (?s:.*)break"), (MON, 264, 301, r"def drain\((?s:.*)while reason is None:(?s:.*)비정상 종료 (?s:.*)continue"), (MON, 343, 343, r"^    t_stop = clock\(\)$"),
]
CQ_LINES = [("main.py", 1441, 1449, r"^def _build_result\((?s:.*)penalty\)(?s:.*)success and maxcv <= options\[Options\.FEASIBILITY_TOL\]"), ("main.py", 1467, 1467, r"LINALG_ERROR: \"A linear algebra error occurred\""),
            ("main.py", 1471, 1471, r"result\.x = pb\.build_x\(x\)$"), ("main.py", 515, 524, r"if verbose:(?s:.*)Initial trust-region radius(?s:.*)Final trust-region radius(?s:.*)print\(\)$"),
            ("main.py", 567, 576, r"except np\.linalg\.LinAlgError:(?s:.*)_build_result\((?s:.*)ExitStatus\.LINALG_ERROR"), ("main.py", 650, 650, r"fun_val, cub_val, ceq_val = _eval\($"),
            ("main.py", 683, 683, r"pb\.type == \"nonlinearly constrained\"$"), ("main.py", 840, 840, r"fun_val, cub_val, ceq_val = _eval\(pb, framework, step, options\)$"), ("settings.py", 79, 79, r"Options\.NPT\.value: lambda n: 2 \* n \+ 1"),
            ("framework.py", 1081, 1112, r"def enhance_resolution\(self, options\)(?s:.*)DECREASE_RADIUS_FACTOR\] \* self\._radius(?s:.*)self\.resolution"),
            ("models.py", 33, 91, r"max_radius = 0\.5 \* np\.min\((?s:.*)for k in range\(1, options\[Options\.NPT\]\)(?s:.*)self\._lhs_cache = None$"), ("models.py", 655, 677, r"self\._interpolation = Interpolation\((?s:.*)for k in range\(options\[Options\.NPT\]\):(?s:.*)raise MaxEvalError(?s:.*)= pb\(\n"),
            ("problem.py", 806, 806, r"x_full = self\.build_x\(x\)$"), ("problem.py", 1130, 1148, r"def build_x\(self, x\)(?s:.*)return self\._orig_bounds\.project\(x_full\)$"), ("problem.py", 1146, 1148, r"x \* self\._scaling_factor(?s:.*)self\._orig_bounds\.project\(x_full\)$"),
            ("main.py", 1426, 1427, r"if pb\.n_eval >= options\[Options\.MAX_EVAL\]:\n        raise MaxEvalError"),
            ("main.py", 1451, 1468, r"RADIUS_SUCCESS: \"The lower bound for the trust-region \"(?s:.*)MAX_EVAL_WARNING(?s:.*)MAX_ITER_WARNING(?s:.*)linear algebra"),
            ("main.py", 983, 988, r"options\[Options\.RHOBEG\] < options\[Options\.RHOEND\]"),
            ("problem.py", 689, 701, r"tol = get_arrays_tol\(bounds\.xl, bounds\.xu\)"),
            ("utils/math.py", 28, 33, r"return 10\.0 \* EPS \* max\(size, 1\.0\) \* weight"),
            ("problem.py", 703, 710, r"self\._x0 = self\._bounds\.project\("),
            ("problem.py", 728, 760, r"self\._x0 = \(self\._x0 - self\._scaling_shift\) / self\._scaling_factor"),
            ("models.py", 33, 43, r"max_radius = 0\.5 \* np\.min\("), ("models.py", 45, 67, r"self\._x_base = np\.copy\(pb\.x0\)"),
            ("models.py", 45, 67, r"close_xu_idx"), ("problem.py", 1144, 1150, r"\(x \* self\._scaling_factor")]
cache = {}
for rel, a, b, rx in LINES + REL_LINES:
    ls = cache.setdefault(rel, (BMS / rel).read_text(encoding="utf-8").split("\n"))
    ok(re.search(rx, "\n".join(ls[a - 1:b or a]), re.M) is not None, f"줄 인용 {rel}:{a}–{b} 에 /{rx}/ 가 없다: {ls[a - 1][:90]!r}")
have = {(a, b) for _, a, b, _ in LINES + REL_LINES} | {(a, b) for _, a, b, _ in CQ_LINES}
cites = [(int(a), None if dash and not b else int(b or a))
         for a, dash, b in re.findall(r"(?<=[ `(·yt]):(\d{1,4})(?:(–):?(\d{2,4})?)?", req)]
for c in sorted(set(cites), key=str):
    ok(c in have, f"요청서의 줄 번호 :{c[0]}–{c[1]} 를 확인하지 않았다")
for c in sorted({(a, b) for _, a, b, _ in LINES} | {(a, b) for _, a, b, _ in CQ_LINES}, key=str):          # 관계의 줄 (REL_LINES) 은 3 에서 §4-11 의 표와 따로 맞춘다
    ok(c in cites, f"확인 목록의 :{c[0]}–{c[1]} 이 요청서에 없다")
of_file = {(rel.split("/")[-1], a, b) for rel, a, b, _ in LINES + REL_LINES + CQ_LINES}
named = {(f, int(a), int(b or a)) for f, a, b in re.findall(r"\b([a-z0-9_]+\.py):(\d{1,4})(?:–:?(\d{1,4}))?", req)}
for c in sorted(named):
    ok(c in of_file, f"요청서의 {c[0]}:{c[1]}–{c[2]} 를 그 파일의 줄로 확인하지 않았다")
print("파일 이름을 붙인 줄 번호", len(named), "가지")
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
def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C = load("copies_v5")
J, FT = C.J, C.FT


C = load("copies_v5")                                    # 사본 표의 도구 — 모형 (J) 과 칸 표의 도구 (FT) 를 함께 읽는다
J, FT = C.J, C.FT


def numbers():
    """요청서에 넣은 수와 표 — 모두 이 폴더의 출력 · JSON · 모형에서 읽는다 → {이름: 값}. 요청서를 지을 때 쓴 것과 같은 함수다."""
    txt = {p.name.split(".")[0]: p.read_text(encoding="utf-8") for p in HERE.glob("*.out.txt")}
    jm, ft, fc, fs, fa, fp, rr, cp, rp, cs, co, a4 = (txt[k] for k in ("judge_model_v5", "field_table_v5", "field_table_v5_checks", "field_table_v5_shape", "facts_v5", "facts_v5_pieces", "random_runs_v5", "copies_v5",
                                                                      "replay_v5", "cases_v5", "cost_v5", "against_v4"))
    T = json.loads((HERE / "FIELD_TABLE_v5.json").read_text(encoding="utf-8"))
    F = json.loads((HERE / "FACTS_v5.json").read_text(encoding="utf-8"))
    G, P = F["갈리는 사실"], F["고정한 사실"]

    def c(v):
        return f"{int(str(v).replace(',', '')):,}"

    def n(v):
        return int(str(v).replace(",", ""))

    def one(pat, text):
        m = re.findall(pat, text)
        assert len(m) == 1, (pat, m[:5])
        return m[0]

    def file(name):
        b = (HERE / name).read_bytes()
        return f"{len(b):,} B `{hashlib.sha256(b).hexdigest()}`"

    NUM = {"모형": file("judge_model_v5.py"), "모사": file("loop_v5.py"), "칸도구": file("field_table_v5.py"), "칸표": file("FIELD_TABLE_v5.json"), "사본도구": file("copies_v5.py"),
           "사본표": file("COPIES_v5.json"), "사실도구": file("facts_v5.py"), "사실표": file("FACTS_v5.json"), "본칸": f"{len(T['본다']) + len(T['일부만 본다']):,}", "못나는글": "18"}
    for tool, out, table in (("field_table_v5", ft, "FIELD_TABLE_v5.json"), ("copies_v5", cp, "COPIES_v5.json")):      # 출력이 지금의 표를 만든 그 출력인가
        assert one(rf"표는 {table} · sha256 ([0-9a-f]{{64}})", out) == hashlib.sha256((HERE / table).read_bytes()).hexdigest(), tool

    # ---------------------------------------------------------------- 모형 자체 점검
    NUM["정상"] = one(r"A\. 정상 기록 (\d+) — 모두", jm)
    names = list(J.NORMAL)
    assert len(names) == n(NUM["정상"])
    NUM["무효기록"] = str(sum(k.startswith("invalid_") for k in names))
    NUM["유효기록"] = str(len(names) - n(NUM["무효기록"]))
    groups = [len(v) for v in (J.FOLDER_REFUSE, J.DIRECT_REFUSE, J.MORE_REFUSE, J.V5_REFUSE)]
    NUM["폴더경우"], NUM["새경우"], NUM["바로모두"], NUM["거부"] = str(groups[0]), str(groups[3]), str(sum(groups[1:])), str(sum(groups))
    assert one(r"폴더의 사본으로도 보는 것 (\d+)", jm) == NUM["폴더경우"] and one(r"v5 에서 더한 것 (\d+)", jm) == NUM["새경우"]
    NUM["깨짐"] = one(r"읽지 못하거나 꼴이 다른 파일 15 × 5 = (\d+)", jm)
    NUM["확인"], NUM["확인시작"], NUM["확인옵션"], few = one(r"C\. 확인을 하나씩 뺀 판정기 — 모형이 나눈 확인 (\d+) \(시작점 (\d+) · 옵션 (\d+)\) 가운데 위의 거부 " + NUM["거부"] + r" 만으로는 (\d+) 을", jm)
    x = one(r"확인을 하나씩 뺀 판정기 (\d+) — 거부 경우 " + NUM["거부"] + r" 가 알아챔 (\d+) · 칸 표가 더 알아챔 (\d+) · 사실 표가 더 알아챔 (\d+) · 알아채지 못함 (\d+)", fc)
    assert x[0] == NUM["확인"] and n(x[1]) == n(NUM["확인"]) - n(few) and sum(map(n, x[1:])) == n(NUM["확인"])
    NUM["뺌거부"], NUM["뺌칸표"], NUM["뺌사실"], NUM["뺌겹침"] = x[1:]
    NUM["뺌알아챔"] = str(n(NUM["확인"]) - n(x[4]))
    assert len(FT.OVERLAP) <= n(NUM["뺌겹침"])
    NUM["겹침글"] = " / ".join(f"{'옵션' if k[0] == 'options_binding' else '시작점'} {k[1]} `{k[2]}` — {v}" for k, v in FT.OVERLAP.items())
    for k, name in (("전체완주", "full_complete"), ("전체중단", "full_stopped_at_row_9"), ("전체건너뜀", "full_without_the_rho_of_row_10"), ("전체긴", "full_with_a_long_first_wave"), ("전체실제", "full_20261208")):
        NUM[k] = one(rf"  {name}: start_match 참 · options_binding 참 · 대조 ([\d,]+) ", jm)
    NUM["전체수"] = str(len(J.FULL))
    assert list(J.FULL) == ["full_complete", "full_stopped_at_row_9", "full_without_the_rho_of_row_10", "full_with_a_long_first_wave", "full_20261208"]
    w = re.findall(r"줄인 표의 시험 (\d+) 가운데 깨진 것 (\d+) · 전체 크기에서 거부한 정상 기록 (.+)", jm)
    assert len(w) == len(J.WRONG) == 6 and {v[1] for v in w} == {"0"} and n(w[0][0]) == n(NUM["정상"]) + n(NUM["거부"]) and all(v[2].strip() for v in w)
    NUM["줄인시험"] = w[0][0]
    assert one(r"같은 기록 (15) / 15", jm)
    NUM["실제행"] = one(r"  full_20261208: start_match 참 · options_binding 참 · 대조 [\d,]+ \(관측 일치 ([\d,]+) ", jm)

    NUM["이름조건"] = str(len(J.SHOWS))
    assert set(J.SHOWS) == set(J.NORMAL) | set(J.FULL)                     # 정상 기록마다 이름이 말하는 일이 정말 있는지 본다
    a, b, more, d = one(r"slow_unit_in_a_stopped_wave — [^:]+: 참 ([\d.]+) · ([\d.]+) 으로 적으면 받아들임 \(인계 \+(\d+)\) · ([\d.]+) 으로 적으면 start_match 거짓 13 loop_relation \(쉬지 않는 작업자\)", jm)
    assert more == "1" and float(b) <= 900 < float(a)
    NUM["늦은끝"], NUM["당긴끝"], NUM["많이당긴끝"] = a, f"{float(b):g}", f"{float(d):g}"
    gap, NUM["늦은반환"], told = one(r"invalid_returned_too_late — 마지막 wave 가 돌아온 뒤 ([\d.]+) s 에, 정리 마감을 ([\d.]+) s 넘겨 기록을 시작한 실행: 마감의 몇 초 앞에 시작했다고 적고 나머지를 맞춰 고쳐도 거부한다 — (.+)", jm)
    told = re.findall(r"([\d.]+) s 앞 12 (deadline_copy|launcher_copy) \((마지막 반환 뒤|기다린 시간)\)", told)
    assert float(told[0][0]) == 0.5 and abs(float(gap) - float(NUM["늦은반환"]) - 0.5 - float(told[-1][0])) < 0.11 and len(told) == 7 and {v[1] for v in told} == {"deadline_copy", "launcher_copy"}
    NUM["늦은반환"], NUM["당긴자리"] = f"{float(NUM['늦은반환']):g}", {7: "일곱"}[len(told)]
    NUM["남은산출"], NUM["남은산출거부"] = one(r"waves_zero — 돌아온 행이 있었는데 wave 를 부른 적이 없다고 적고 산출은 그대로 둔 것: 행 (\d+) 개 몫까지 받아들임 \(인계 \+0\) · (\d+) 개부터 start_match 거짓 13 output_size \(돌아온 행의 수\) · options_binding 참", jm)
    assert n(NUM["남은산출거부"]) == n(NUM["남은산출"]) + 1

    # ---------------------------------------------------------------- 이 판에서 더한 경우를 v4 의 모형에
    two = [tuple(map(n, v)) for v in re.findall(r"(?m)^== .+? (\d+) — v4 의 규칙이 받아들임 (\d+) · 거부 (\d+) · 넣을 수 없음 (\d+)$", a4)]
    assert len(two) == 2 and sum(v[0] for v in two) == n(NUM["새경우"]) and all(v[0] == sum(v[1:]) for v in two)
    NUM["옛받음"], NUM["옛거부"], NUM["옛없음"], NUM["옛받음우리"], NUM["우리경우"] = (str(v) for v in (*(sum(v[i] for v in two) for i in (1, 2, 3)), two[1][1], two[1][0]))

    # ---------------------------------------------------------------- 칸 표
    NUM["바탕"], covered = one(r"0\. 바탕 (\d+) — 정상 기록 " + NUM["정상"] + r" 의 칸 (\d+) 을 모두 덮는다", ft)
    NUM["칸"], a, b, d = map(c, one(r"1\. 칸 (\d+) \(파일별 [^)]*\) · 바꾼 기록 (\d+) = 거부 (\d+) \+ 받아들임 (\d+)", ft))
    NUM["칸기록"], NUM["칸거부"], NUM["칸받음"] = a, b, d
    assert c(covered) == NUM["칸"] and n(a) == n(b) + n(d)
    NUM["칸셋다"], NUM["칸일부"], NUM["칸안봄"], NUM["까닭"] = map(c, one(r"모두 거부 (\d+) · 일부만 거부 (\d+) · 보지 않음 (\d+) — 까닭 (\d+) 가지 · 까닭 없는 칸 0", ft))
    assert n(NUM["칸셋다"]) + n(NUM["칸일부"]) + n(NUM["칸안봄"]) == n(NUM["칸"])
    two = re.findall(r"(?m)^   (.+?) \((\d+) \+ (\d+)\): (.+)$", ft[ft.index("3. 받아들이는 칸의 까닭"):])
    assert len(two) == n(NUM["까닭"]) == len(FT.REASONS) == 7 and sum(n(v[1]) for v in two) == n(NUM["칸안봄"]) and sum(n(v[2]) for v in two) == n(NUM["칸일부"])
    NUM["표까닭"] = "\n".join(["| 까닭 | 보지 않는 칸 + 일부만 보는 칸 | 왜 이 기록만으로는 알 수 없는가 |", "|---|---|---|"]
                           + [f"| {k} | {i} + {j} | {why.replace('|', chr(92) + '|')} |" for k, i, j, why in two])
    NUM["꼴칸"], NUM["꼴합성만"], NUM["꼴실제만"] = map(c, one(r"전체 크기 합성 기록의 칸 (\d+) .*?합성에만 있는 칸 (\d+) \(2b 가 더하는 칸\) · 실제에만 있는 칸 (\d+) ", fs))

    # ---------------------------------------------------------------- 무작위 · 재생
    NUM["무작위"] = one(r"A\. 무작위 정상 실행 (\d+) — 두 항목 모두 참 (?:\1) · 잘못 거부 0", rr)
    stops = one(r"   멈춘 꼴: (.+)", rr).split(" · ")
    assert any(k.startswith("멈추지 않음") for k in stops)
    NUM["멈춘꼴"] = str(len(stops) - 1)
    NUM["무작위행"] = one(r"섞인 것: 행 ([\d,]+) · ", rr)
    NUM["쌓인실행"] = one(r"통지를 5 s 넘게 뒤에 읽었거나 잃은 실행 ([\d,]+)", rr)
    NUM["변조"], NUM["변조종류"] = one(r"B\. 같은 실행에 변조 하나씩 (\d+) \(변조의 종류 (\d+)\) — 적힌 항목이 거짓 (?:\1) · 놓침 0", rr)
    NUM["섞은"] = c(one(r"C\. .*? 두 실행을 섞은 기록 (\d+) — 거부 (?:\1) · 받아들임 0", rr))
    NUM["재생틱"], same = one(r"(?m)^tick ([\d,]+) / ([\d,]+)$", rp)
    NUM["띄움"], NUM["쉰시간"], NUM["첫작업"], NUM["끝알림"], NUM["오래된행"], _ = one(r"폭 5\.0 s 에 견준 2026-12-08 의 실제 \(최대\) — wave 의 시작에서 작업자가 시작을 알리기까지 ([\d.]+) s · 작업 사이에 쉰 시간 ([\d.]+) s \([\d,]+ 곳\) · 시작을 알리고 첫 작업까지 ([\d.]+) s · 마지막 작업에서 끝을 알리기까지 ([\d.]+) s · "
                                                        r"그때까지 끝났는데 세지 않은 행의 나이 ([\d.]+) s · 한 바퀴 ([\d.]+) s", rp)
    NUM["뒤처리"], NUM["기록시간"], NUM["반환기록"], NUM["마감앞"], NUM["메모리비"], _, NUM["틈"] = one(r"launcher 의 폭 60 s 와 64 MiB — 실행기가 산 시간보다 더 기다린 것 ([\d.]+) s · 마지막 wave 가 돌아온 때에서 마지막 쓰기까지 ([\d.]+) s \(기록을 시작하기까지 ([\d.]+) s\) · 기록을 시작한 때에서 launcher 가 본 끝까지 ([\d.]+) s · 메모리 표본의 최대 ÷ \(가장 컸던 프로세스 × 5\) = ([\d.]+) · 사전 대조까지 쓴 시간 ([\d.]+) s \(한도는 300 s\) · "
                                              r"폭을 두지 않은 wave 사이의 틈 ([\d.]+) s", rp)
    at, whole, low, high, turns = one(r"통지를 1 s 다 기다린 바퀴 ([\d,]+) / ([\d,]+) — ([\d.]+) – ([\d.]+) s \(빈 큐로 세는 것은 1\.0 이상 1\.2 s 미만\) · 나머지 바퀴와 통지의 수 (.+?) · 한 tick 에 새로 센 완료는 많아야 2", rp)
    turns = [v.split("/") for v in turns.split(" · ")]
    assert whole == same and len(turns) == 12 and all(a == b for a, b in turns[1:]) and n(turns[0][0]) < n(turns[0][1])
    NUM["기다린바퀴"], NUM["기다린길이"], NUM["기다린최대"], NUM["바퀴통지"] = f"{at} / {whole}", f"{low} – {high}", f"{float(high):.2f}", " / ".join(turns[0])
    NUM["끝표본"] = one(r"마지막 표본에서 멈출 때까지 길어야 ([\d.]+) s \(봐주는 것 7\.0 s\)", rp)
    NUM["끝의크기"], NUM["덩어리"], NUM["돌아온행"], NUM["평가수"], NUM["평가경고"] = one(r"산출의 크기 — 끝의 stderr ([\d,]+) B = ([\d,]+) × \(돌아온 행 ([\d,]+) \+ 셀 11\) True · .*? 그 wave 의 돌아온 행 12 / 12 · 평가 ([\d,]+) 번 · 평가마다의 경고 \[(\d+)\]", rp)
    _, NUM["돌아옴"] = one(r"멈춘 때에서 돌아온 때까지 ([\d.]+) – ([\d.]+) s \(12 wave 모두 중지 없이 끝났고 남은 작업자가 없다 — 위쪽 끝은 20\.1 s\)", rp)
    NUM["돌아옴"] = f"{float(NUM['돌아옴']):.3f}"
    NUM["사슬"], chain, NUM["끝더함"] = one(r"크기의 사슬 — .*? 첫 디스크 표본과 같은 곳 (\d+) / (\d+) · .*? 끝 기록을 쓴 뒤의 [\d,]+ B 와 같음 True · launcher 가 잰 [\d,]+ B 는 .*? 저장소 상태 글 ([\d,]+) B 를 더한 것 True", rp)
    assert NUM["사슬"] == chain and NUM["끝더함"] == c(J.AFTER_BYTES)
    a, NUM["줄인자리"], NUM["줄인거부"], b, d = one(r"줄인 표의 온전한 기록 complete .*? 모두에 맞는 덩어리의 크기 \(([\d, ]+)\) · 돌아온 행 하나를 숨기면 (\d+) 자리 가운데 (\d+) · 지어내면 (\d+) 자리 가운데 (\d+) 를 크기만으로 거부", rp)
    assert (b, d) == (NUM["줄인자리"], NUM["줄인거부"])
    hid, made_up = one(r"돌아온 행 하나를 숨기면 — ([\d,]+) 자리 가운데 끝의 수까지 보면 (?:\1) ", rp), one(r"돌아온 행 하나를 지어내면 — ([\d,]+) 자리 가운데 끝의 수까지 보면 (?:\1) ", rp)
    NUM["덩어리줄"], NUM["덩어리경로"], NUM["덩어리나머지"], most, NUM["덩어리한도"] = one(r"한 덩어리의 글 — 경로로 시작하는 줄 (\d+) \(경로 (\d+) 자\) 과 나머지 (\d+) B\. 판정기가 두는 위쪽 끝 ([\d,]+) B 는 경로가 ([\d,]+) 자일 때까지다", rp)
    assert n(most) == J.LOOP.BLOCK_MOST == 8 << 10 and n(NUM["덩어리줄"]) * n(NUM["덩어리경로"]) + n(NUM["덩어리나머지"]) == n(NUM["덩어리"]) == J.LOOP.BLOCK
    NUM["긴덩어리"] = c(J.LOOP.BLOCK + J.LONGER_PATH)
    assert J.LONGER_PATH == n(NUM["덩어리줄"]) * 132
    NUM["적은경고"] = one(r"평가 한 번이 경고를 (열다섯) 내는 환경", J.another_environment.__doc__) and "15"
    assert hid == made_up and n(NUM["끝의크기"]) == n(NUM["덩어리"]) * (n(NUM["돌아온행"]) + 11) and n(NUM["돌아온행"]) < n(NUM["실제행"])      # 나머지는 오류로 끝난 행이다 (경고가 없다)
    NUM["크기자리"] = hid
    NUM["멈춘표본"], NUM["숨긴앞"], NUM["숨긴뒤"] = one(r"첫 wave 를 디스크 표본 (\d+) 곳에서 멈춘 것으로 보면 — 오류로 적어도 크기가 맞는 행: 먼저 끝난 것부터 (\d+ – \d+) · 멈추기 10 s 앞까지 끝난 것 가운데 늦게 끝난 것부터 (\d+ – \d+) ", rp)
    assert NUM["재생틱"] == same and len(re.findall(r"어긋난 관계 0 .*? 규칙 기록 전체가 같음 True", rp)) == 12
    NUM["격자"], NUM["격자옛"] = map(c, one(r"([\d,]+) 쌍 — 받음 (?:\1) · 요청서 v4 의 식이 거부했을 것 ([\d,]+) · 첫 표본이 0\.0 초에 끝난 줄도 받음 True", rp))

    # 두 번째 정정에서 더한 규칙 — 그 실행의 돌아온 행 (재생 7) 과, 반경을 속인 기록 (모형의 D)
    NUM["평가수범위"], NUM["반복수범위"], NUM["어긴최대"] = one(r"돌아온 행 " + NUM["돌아온행"] + r" — 평가 수 ([\d,]+ – [\d,]+) · 반복 수 ([\d,]+ – [\d,]+) · 평가 수가 9 – 9 \+ 2 × 반복 수의 밖 0 · 반복 6 미만 0 · 상자 밖의 점 0 · "
                                                                r"간격 제약을 어긴 만큼의 최대 ([\d.e-]+) \(봐주는 것 2e-12\) · `fun` 과 `value` 가 다른 행 0 · 재평가의 오류 0", rp)
    assert 0 < float(NUM["어긴최대"]) < 1e-14
    NUM["같은묶음"], NUM["일찍묶음"], NUM["같은점묶음"], NUM["같은점행"] = one(r"자료 행 · 상자 · run 이 같은 묶음 ([\d,]+) 가운데 처음 9 평가 안에서 오류가 난 묶음 ([\d,]+) · 어긋남 0 · 한 번도 불리지 않은 행 0 · "
                                                                            r"돌려준 점이 비트까지 같은 묶음 ([\d,]+) \(행 ([\d,]+)\) · 거기서 값이나 라벨이 다른 것 0", rp)
    NUM["같은시작묶음"], NUM["같은시작행"], NUM["꼭짓점행"], NUM["꼭짓점시작"] = one(r"반경 1\.0 에서 시작점이 같아지는 묶음 ([\d,]+) \(행 ([\d,]+)\) — 결과가 다른 묶음 0\. 그 시작점이 다른데 돌려준 점이 비트까지 같은 행 0 · 꼭짓점에서 끝난 행 (\d+) \(그 실행의 시작점은 (\d+) 가지\)\. "
                                                                                           r".*? 마지막 자리가 받아들이는가 False", rp)
    NUM["섞인적"], NUM["섞인많"], NUM["남은합"] = one(r"다른 반경의 결과를 섞은 기록 — 그 실행의 unit 마다 돌려준 점 가운데 서로 다른 것 (\d+) – (\d+) · 되살린 정상 기록 \(한 점에 모인 행은 떼어 놓은 것\) 에 반경 1\.0 의 결과 그대로 남은 행 unit 마다 \d+ – \d+ · 모두 ([\d,]+)", rp)
    NUM["섞임받음"] = one(r"작은 정상 기록의 J_V\|A0\|1 128 행 가운데 (\d+) 행을 그 결과로 적음 \(겹친 점의 행은 많아야 7\) → 받아들임", rp)
    NUM["섞임거부"] = one(r"작은 정상 기록의 J_V\|A0\|1 128 행 가운데 (\d+) 행을 그 결과로 적음 \(겹친 점의 행은 많아야 8\) → start_match 거짓 7 twin_rows \(다른 시작점의 같은 점\) · options_binding 참", rp)
    one(r"(네 unit \(J_V\|A0\|1 · J_D\|A0\|1 · J_V\|A0\|2 · J_D\|A0\|2\) 에 점마다 한 행씩 \d+ 행 → 받아들임 · 그 기록의 ρ 의 분모 넷 가운데 반경 1\.0 의 최솟값인 것 4)", rp)
    NUM["분모unit"], NUM["분모끝"] = one(r"ρ 의 분모를 정하는 unit (\d+) — 가장 작은 값의 행이 끝자리가 갈리는 좌표에 놓인 것 (\d+) \(", rp)
    NUM["한점unit"], NUM["한점적은"], NUM["한점많은"], NUM["한점비"] = one(r"적은 기록: start_match 거짓 7 twin_rows \(다른 시작점의 같은 점\) · options_binding 참 — .*? 비트까지 같은 행이 unit (\d+) 모두에 있다: 적은 곳 (\d+) · 많은 곳 (\d+), 돌아온 행의 (\d+ – \d+) %", jm)
    assert (J.POINTS, J.ROUNDS, J.SAME_POINT, J.SAME_ENDS, J.PRINTED) == (9, 6, 1e-9, 8, "trust-region radius") and (J.KEPT, J.GAP) == (J.Fraction(1, 10 ** 12), J.Fraction(1, 10 ** 4))

    # ---------------------------------------------------------------- 사본 표
    hard = one(r"1\. 정상 기록 " + NUM["정상"] + r" — 두 곳 이상에 적힌 값 [\d,]+ · 자리 [\d,]+ · 적힌 자리의 이름이 다른 묶음 ([\d,]+) · 자리의 이름 ([\d,]+)", cp)
    easy = one(r"5\. 우연히 같기 쉬운 값 — 칸의 이름까지 같은 묶음 ([\d,]+) · 자리의 이름 ([\d,]+)", cp)
    NUM["어려운묶음"], NUM["어려운이름"], NUM["쉬운묶음"], NUM["쉬운이름"], NUM["묶음"] = *hard, *easy, c(n(hard[0]) + n(easy[0]))
    alone = [tuple(map(n, v)) for v in re.findall(r"한 자리씩 바꾼 기록 ([\d,]+) \(묶음과 이름마다 처음과 마지막 자리\) — 묶음과 이름의 짝 ([\d,]+) = 견줌 ([\d,]+) \+ 밝힘 ([\d,]+)", cp)]
    both = [tuple(map(n, v)) for v in re.findall(r"모두 함께 바꾸면 받아들임 ([\d,]+) \(이 기록만으로는 알 수 없는 것\) · 모두 함께 바꿔도 거부 ([\d,]+) · 일부만 함께 바꿔도 받아들임 ([\d,]+) · 바꾼 기록 ([\d,]+)", cp)]
    assert len(alone) == len(both) == 2 and both[0][2] == 0 and both[1][2] == len(C.APART) == 2
    NUM["사본한자리"], pairs, NUM["사본견줌"], NUM["사본밝힘"] = (c(sum(v[i] for v in alone)) for i in range(4))
    NUM["사본모두"], _, NUM["사본일부"], NUM["사본여럿"] = (c(sum(v[i] for v in both)) for i in range(4))
    NUM["사본일부글"] = "완료 행의 `n_nonfinite` 와 `nit` 이고, 그대로 둔 것은 멈춘 작업의 부분 기록의 수다. 다른 작업의 수가 우연히 같을 뿐이다"
    assert list(C.APART) == [(f"ROWS_A.rows[].{k}", f"STORE_A.phase_a.<unit>[].{k}") for k in ("n_nonfinite", "nit")]
    kinds = {}
    for name, k, rest in re.findall(r"(?m)^   모두 함께 · (.+?) (\d+): (.+)$", cp):
        kinds.setdefault(name, [0, []])
        kinds[name][0] += int(k)
        kinds[name][1] += [re.sub(r" \(\d+\)$", "", v) for v in rest.split(" · ")]
    assert set(kinds) == {t[0] for t in C.TOGETHER} and sum(v[0] for v in kinds.values()) == n(NUM["사본모두"])

    def sample(places, k=4):
        places = list(dict.fromkeys(places))
        return " · ".join(f"`{p}`" for p in places[:k]) + (f" 등 {len(places)} 이름" if len(places) > k else "")

    NUM["표모두"] = "\n".join(["| 갈래 | 묶음 | 왜 이 기록만으로는 알 수 없는가 | 묶음의 자리 하나씩 |", "|---|---|---|---|"]
                           + [f"| {name} | {kinds[name][0]} | {why} | {sample(kinds[name][1])} |" for name, why, _ in C.TOGETHER])
    NUM["옛견줌"], NUM["옛밝힘"] = one(r"4\. v4 의 모형이 받아들인 자리 322 — 지금 견줌 (\d+) · 밝힘 (\d+) ", cp)
    assert n(NUM["옛견줌"]) + n(NUM["옛밝힘"]) == 322

    # ---------------------------------------------------------------- 사실 표
    total = re.findall(r"(?m)^일부만 바꾼 기록 (\d+) · 등록한 값을 모두 바꾼 기록 (\d+) — 받아들인 것 0$", fa)
    assert len(total) == 1 and n(total[0][1]) == len(P) and n(total[0][0]) == sum(v["하나씩"] + v["여럿씩"] for v in [*G.values(), *P.values()])
    assert re.search(r"(?m)^다\. 한 칸만 바꿔도 거부되는 칸 가운데 어느 사실에도 들지 않은 것 0$", fa) and F["사실에 들지 않은 칸"] == []
    assert all(v["모두 함께"] != "받아들임" for v in P.values()) and "받아들임" not in {w for v in [*G.values(), *P.values()] for q in v["자리"].values() for w in q[1:]}
    NUM["갈리는"], NUM["고정"] = len(G), len(P)
    x = one(r"(?m)^라\. .*? 받아들이는 조각 — 갈리는 사실 (\d+) 에서 0 \(판정한 기록 (\d+)\) · 고정한 사실 (\d+) 에서 0 \(판정한 기록 (\d+)\) · 일부러 두 사실을 묶은 짝에서는 찾는다$", fp)
    assert (n(x[0]), n(x[2])) == (len(G), len(P)) and fp.count("따로 바뀔 수 있음") >= 1 and fp.index("따로 바뀔 수 있음") > fp.index("(시험) 두 사실을 한 줄로 묶은 것")
    NUM["모든사실"], NUM["조각기록"] = str(len(G) + len(P)), c(n(x[1]) + n(x[3]))
    x = one(r"(?m)^   산출의 크기를 적은 칸만 \(같은 때에 잰 것끼리 묶은 넷의 모든 조합 — 판정한 기록 (\d+)\) 바꿔도 받아들이는 사실 (\d+) — 위에 세지 않았다\.", fp)
    only = [m[1] for m in re.finditer(r"(?m)^   ([^\n]+): 자리 \d+ · 판정한 기록 \d+ · 조각 0\n      산출의 크기를 적은 칸만: ", fp)]
    assert n(x[1]) == len(only) <= 9 and len(set(only)) == len(only)
    NUM["크기만기록"], NUM["크기만사실"], NUM["크기만이름"] = c(n(x[0])), x[1], " · ".join(f"'{v}'" for v in only)
    NUM["갈리는한칸"], NUM["갈리는섞음"] = c(sum(v["하나씩"] for v in G.values())), c(sum(v["여럿씩"] for v in G.values()))
    NUM["고정한칸"], NUM["고정섞음"] = c(sum(v["하나씩"] for v in P.values())), c(sum(v["여럿씩"] for v in P.values()))
    NUM["시험갈리는"], NUM["시험고정"] = map(c, one(r"등록 시험이 쓰는 것 갈리는 사실 (\d+) · 고정한 사실 (\d+) ", fa))
    NUM["맞춘기록"], NUM["맞춘사실"], NUM["맞춘거부"] = map(c, one(r"(?m)^마\. 맞춘 칸에 다른 쪽의 값을 남긴 기록 (\d+) \(사실 (\d+)\) — 거부 (\d+)\. 받아들인 것은 이름마다 까닭이 있다$", fa))
    two = re.findall(r"(?m)^   (.+?) 를 다른 쪽의 것으로 남겨도 두 방향 모두 받아들이는 사실 (\d+) — 그 칸들은 그 사실을 말하지 않는다: (.+)$", fa)
    assert len(two) == 2 and "그 짝에서만" in two[0][0] and [v[1] for v in two] == ["1", "1"]
    TOLD_BY = {"다른 시계": {"utc", "t0_utc", "start_utc", "end_utc"}, "폭": {"t_return", "t_rec0", "final_snapshot", "wait_s", "child_maxrss_kib", "prepare_elapsed_s", "t_stop", "worker_end", "cpu", "stderr_bytes"},
               "따로": {"rss", "disk", "exitcodes", "structural", "run_files"}, "한쪽": {"message", "traceback"}}      # §4-10 의 (마) 가 네 갈래로 적은 이름 — 받아들인 이름이 달라지면 글을 다시 본다
    assert {k for k, v in F["맞춘 칸"].items() if v["받아들임"] and not k.startswith("(")} == set().union(*TOLD_BY.values())
    NUM["맞춘짝둘"], NUM["맞춘짝글"], NUM["맞춘모두둘"], NUM["맞춘모두글"] = *two[0][1:], *two[1][1:]
    FIFTEEN = ("STORE_A", "ROWS_A", "SUPERVISOR_A", "HEADER", "IDENTITY", "COUNTS", "ROW_INTEGRITY_A", "WARNINGS", "RULE_A", "RESOURCES", "OPERATION", "END_RECORD", "RUN_A", "META", "PRECHECK")
    FAMILY = (("중지의 까닭 — ", "중지의 까닭 — ", "중지의 까닭 (이것인가, 뒤의 것인가)"), ("비용 규칙의 tick — ", "비용 규칙의 tick — ", "비용 규칙의 tick 의 수"), ("비용 규칙의 설명 글 — ", "비용 규칙의 설명 글 — ", "비용 규칙의 설명 글"),
              ("입력의 기대 sha256 — ", "입력의 기대 sha256 — ", "입력의 기대 sha256"), ("자료 파일의 크기 — ", "자료 파일의 크기 — ", "자료 파일의 크기"),
              ("소스 목록 밖 파일의 ", "소스 목록 밖 파일의 ", "소스 목록 밖에서 실행되는 파일의 기대값"), ("파일의 자리 — ", "파일의 자리 — ", "파일의 자리"),
              ("산출 용량이 상한 안인가 — ", "산출 용량이 상한 안인가 — ", "산출 용량이 상한 안인가 (P6)"), ("부르지 않은 wave 의 ", "부르지 않은 wave 의 ", "부르지 않은 wave 의 계획"), *((h, "wave 의 ", "wave 의 계획") for h in ("wave 의 번호", "wave 의 작업", "wave 의 첫 unit")))

    def files_of(places):
        got = {p.split(".")[0].split("[")[0] for p in places}
        assert got <= set(FIFTEEN) | {"mat"}, got
        return [f for f in FIFTEEN if f in got]

    def rows_of(facts):
        """→ {줄의 이름: [든 사실들, 자리의 수들, 칸의 수들, 기록들, 하나씩, 여럿씩, 모두 함께]} — 같은 갈래의 사실은 한 줄에 모은다."""
        out = {}
        for name, v in facts.items():
            head, title = next(((cut, t) for h, cut, t in FAMILY if name.startswith(h)), ("", name))
            r = out.setdefault(title, [[], [], [], [], 0, 0, []])
            r[0].append(name.removeprefix(head))
            r[1].append(len(v["자리"])), r[2].append(sum(q[0] for q in v["자리"].values()))
            r[3] += [f for f in files_of(v["자리"]) if f not in r[3]]
            r[4] += v["하나씩"]
            r[5] += v["여럿씩"]
            r[6].append(v.get("모두 함께"))
        return out

    def span(v):
        return c(v[0]) if min(v) == max(v) else f"{c(min(v))} – {c(max(v))}"

    def short(files):
        left = [f for f in FIFTEEN if f not in files]
        return "열다섯 모두" if not left else f"{len(files)} — {' · '.join(left)} 를 뺀 모두" if len(files) > 9 else " · ".join(f for f in FIFTEEN if f in files)

    def say(v):
        return " + ".join(("옵션 " if w.split()[0] == "options_binding" else "시작점 ") + w.split()[1] + " `" + w.split()[2] + "`" for w in v.split(" + "))

    def md(facts):
        more = facts is P
        out = ["| 사실 | 자리 (칸) | 적힌 기록 |" + (" 모두 함께 바꾸면 걸리는 곳 |" if more else ""), "|---|---|---|" + ("---|" if more else "")]
        for title, (some, places, cells, files, _, _, whole) in rows_of(facts).items():
            label = title if len(some) == 1 else f"{title} {len(some)} — " + " · ".join(some)
            out.append(f"| {label} | {span(places)} ({span(cells)}) | {short(files)} |" + (f" {' / '.join(dict.fromkeys(map(say, whole)))} |" if more else ""))
        return "\n".join(out).replace("|0|", "\\|0\\|")

    NUM["표갈리는"], NUM["표고정"] = md(G), md(P)
    # ㉠ — 시작점 · 옵션 · 인계 목록 · 다음 단계가 읽는 값과, 그것을 정하는 값
    RESULT = (
        ("시작점", ("완료 작업의 x0", "완료 작업의 run 번호", "완료 작업의 unit", "완료 작업의 나머지 신원 (목적 · 영역 · 셀 · seed)", "완료 작업의 예측 시작점과 첫 평가점", "부분 기록 작업의 x0", "부분 기록 작업의 예측 시작점과 첫 평가점",
                 "완료 행이 첫 평가를 했는가", "부분 기록이 첫 평가를 했는가", "배열 MANIFEST 의 sha256", "배열 네 파일이 봉인과 같은가")),
        ("옵션", ("봉인 MANIFEST 의 sha256", "옵션 표의 sha256", "옵션의 세대", "initial_tr_radius 의 값", "나머지 옵션 여섯의 값", "maxfev", "최적화기가 모른다고 한 옵션이 있는가", "부분 기록에서 최적화기가 모른다고 한 옵션이 있는가", "봉인의 대조가 통과했는가", "끝에서 옵션을 다시 읽었는가")),
        ("인계 목록", ("unit 이 다 끝났는가 (마지막 작업 하나)", "작업이 끝났는가 (멈춘 바로 뒤)", "작업 넷이 마감 바로 뒤에 끝났는가", "부분 기록을 돌려받았는가", "unit 이 900 s 를 넘겼는가 (마지막 작업이 마감 앞에 끝났는가)", "마지막 wave 를 불렀는가", "wave 를 하나라도 불렀는가",
                  "ρ 를 돌렸는가 (J_D 의 증인이 하나라도 있는가)", "J_Vs 의 미실행 분류", "ρ 의 미실행 분류", "계획한 unit 의 목록", "첫 셀의 끝점 관문의 판정", "행의 시각이 맞는가 (P4)", "작업자가 남았는가 (P1)", "멈추면서 큐를 끝까지 비웠는가",
                  "wave 뒤에 다시 잰 여유가 하한 위인가 (P6)", "산출 용량이 상한 안인가 — wave 뒤에 다시 잰 것 (P6)", "정리 마감 안에 돌아왔는가 (D_clean)", "끝에서 입력이 달라졌는가", "산출 용량이 상한 안인가 — 끝 기록을 쓰기 전", "산출 용량이 상한 안인가 — 끝 기록을 쓴 뒤", "끝 기록을 기록 한도 안에 다 썼는가",
                  "산출 용량이 상한 안인가 — launcher 의 확인", "launcher 의 사후 대조가 통과했는가", "launcher 자신의 오류가 없는가", "사전 대조가 통과했는가", "STORE_A 의 게시가 성공했는가")),
        ("다음 단계가 읽는 값", ("완료 행의 다시 계산한 값 (분모가 아닌 행)", "ρ 의 분모의 값", "ρ 행의 값", "ρ 행의 두 성분 가운데 값을 정하지 않은 쪽", "완료 행의 점이 허용 안인가 (증인인가)", "완료 행이 오류로 끝났는가", "완료 행이 수렴했는가, 평가 수를 다 썼는가", "완료 행의 평가 수",
                  "완료 행을 다시 계산했는가 (재평가의 오류)", "완료 행의 점이 유한한가", "완료 행의 점이 상자 안인가", "같은 점을 돌려준 두 행의 값", "처음 아홉 평가 안에서 오류가 났는가 (자료 행 · 상자 · run 이 같은 행 셋)", "최적화기가 목적함수를 불렀는가 (상자 · run 이 같은 모든 행)")),
    )

    def result_table():
        out = ["| 무엇 | 사실 | 자리 (칸) | 그 자리 하나만 바꾸면 걸리는 확인 |", "|---|---|---|---|"]
        for what, some in RESULT:
            for name in some:
                v = {**G, **P}[name]
                by = {}
                for q in v["자리"].values():
                    for text in q[1:]:
                        for part in text.split(" + "):
                            item, no, check = part.split()
                            by.setdefault((item == "options_binding", int(no)), dict())[check] = 1
                told = " · ".join(("옵션 " if opt else "") + f"{no} " + " ".join(f"`{k}`" for k in ks) for (opt, no), ks in sorted(by.items()))
                out.append(f"| {what} | {name} | {len(v['자리'])} ({sum(q[0] for q in v['자리'].values()):,}) | {told} |")
        return "\n".join(out)

    NUM["표결과"] = result_table()
    NUM["표관계"] = "\n".join(["| 번호 | 관계 | 언제나 성립하는 것 | 소스 |", "|---|---|---|---|"]
                           + [f"| {i} | {r[0]} | {r[1]} | {r[2].replace('reil_c4_monitor.py', 'MON').replace('reil_c4a_run.py', 'RUN').replace('reil_c4_h.py', 'ROW')} |" for i, r in enumerate(J.LOOP.RELATIONS, 1)])
    assert len(J.LOOP.RELATIONS) == 29 and [r[0] for r in J.LOOP.RELATIONS[23:]] == list(J.LOOP.WITH_A_WIDTH) and J.LOOP.WIDTH == 5.0 and (J.LEFT_OVER_S, J.LEFT_OVER_B) == (60.0, 64 << 20)

    # ---------------------------------------------------------------- 거부 경우의 표 (cases_v5.out.txt 에서)

    def cases():
        """→ [(묶음, 이름, [(항목, 번호, 확인)], 바탕, 고정값도, [(기록 이름들, 칸의 글)])]"""
        out, group = [], None
        for ln in cs.splitlines():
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

    def direct_table():
        """함수를 바로 불러서만 보는 경우 — 걸리는 확인마다 한 줄."""
        rows = [r for r in cases() if r[0].startswith("함수를 바로")]
        by = {}
        for g, name, what, *_ in rows:
            by.setdefault(tuple(what), []).append(f"`{name}`" + (" ＋" if "v5 에서 더함" in g else ""))
        out = ["| 걸리는 확인 | 경우 |", "|---|---|"]
        out += [f"| {' · '.join(f'{a} {b} `{k}`' for a, b, k in key)} | {' · '.join(by[key])} |" for key in sorted(by, key=lambda k: (k[0][0] != "시작점", int(k[0][1])))]
        return "\n".join(out), len(rows), sum(" ＋" in v for some in by.values() for v in some)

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

    def cells(what):
        """칸의 글을 표에 넣을 꼴로 — 자리마다 칸 이름 (여섯을 넘으면 앞의 셋과 수)."""
        out = []
        for p in what.split(" / "):
            at = re.match(r"\[([^\]]+)\] (.*)", p) if not p.startswith("[]") else None
            where, some = (at[1], at[2]) if at else ("", p)
            some = [x.removeprefix("행의 ").removeprefix("[].") for x in some.split(" · ")]
            some = [re.sub(r"^(\S+)( ×\d+)?$", r"`\1`\2", x) for x in some]
            some = " · ".join(some) if len(some) <= 6 else " · ".join(some[:3]) + f" 등 {len(some)} 칸"
            where = re.sub(r"^작업 \d+ … 작업 \d+ 의 (\d+) 곳$", r"작업 \1 곳", where)
            out.append((where.replace("|", "\\|") + ": " if where else "") + some)
        return " / ".join(out)

    def folder_table(kind):
        """폴더로도 보는 경우 하나에 줄 하나 — kind '시작점' 은 시작점 항목이 걸리는 것 (seal_manifest 는 옵션 쪽에 둔다)."""
        mine = [r[1:] for r in cases() if r[0].startswith("폴더의 사본") and (r[2][0][0] == "시작점" and len(r[2]) == 1) == (kind == "시작점")]
        out = ["| 걸리는 확인 | 경우 | 바탕 | 바꾸는 칸 |", "|---|---|---|---|"]
        for name, what, base, pins, changed in mine:
            check = f"{what[-1][1]} `{what[-1][2]}`" + (" (두 항목 모두)" if len(what) > 1 else "")
            if base == "다시 지음":
                text = "기록 전체를 그 꼴로 다시 지음"
            elif name in SEALED:
                own = [x for x in changed[0][1].split(" · ") if x.startswith("opt.")]
                assert changed[0][0] == ["재료"] and len(own) == 1 and pins and sum(len(fs) * len(w.split(" · ")) for fs, w in changed[1:]) == 24, name      # 봉인 MANIFEST 가 적힌 21 과 옵션 표가 적힌 3
                text = f"재료의 `{own[0].removeprefix('opt.')}` · 봉인 MANIFEST 와 옵션 표의 sha256 이 적힌 자리 전부 (24) · 판정기의 고정값 둘"
            else:
                assert not pins, name
                text = " / ".join(f"{'재료' if fs == ['재료'] else ' · '.join(f'`{f}`' for f in fs)} — {cells(w)}" for fs, w in changed)
            out.append(f"| {check} | `{name}`" + (f" ({SAY[name]})" if name in SAY else "") + f" | {'—' if base == '다시 지음' else f'`{base}`'} | {text} |")
        return "\n".join(out), len(mine)

    NUM["표폴더시작점"], NUM["폴더시작점"] = folder_table("시작점")
    NUM["표폴더옵션"], NUM["폴더옵션"] = folder_table("옵션")
    assert n(NUM["폴더시작점"]) + n(NUM["폴더옵션"]) == n(NUM["폴더경우"])
    NUM["표바로"], rows, new = direct_table()
    assert rows == n(NUM["바로모두"]) and new == n(NUM["새경우"])

    # ---------------------------------------------------------------- 시간
    NUM["시간판"] = one(r"(?m)^파이썬 (3\.11\.\d+) · 묶음마다 한 프로세스 · 지름길 없이$", co)
    times = re.findall(r"(?m)^(.+?): 기록 ([\d,]+) · (\d+) s · 가장 많이 쓴 기억 장치 ([\d,]+) MiB$", co)
    assert len(times) == 4
    TEST_OF = {"직접 부르기 (정상 · 거부 · 깨짐 · 전체 크기)": "`test_t05_judge_direct_cases` · `test_f8_the_judge_accepts_full_size_records`", "칸 하나씩": "`test_t05_judge_one_field_changes`",
               "사실의 자리를 일부만": "`test_t05_judge_partial_changes`", "사본의 자리를 하나씩": "`test_t05_judge_copied_values`"}
    NUM["표시간"] = "\n".join(["  | 묶음 | 시험 | 판정한 기록 | 시간 | 가장 많이 쓴 기억 장치 |", "  |---|---|---|---|---|"] + [f"  | {a} | {TEST_OF[a]} | {b} | {s} s | {m} MiB |" for a, b, s, m in times])
    by_name = {a: b for a, b, *_ in times}
    assert by_name["칸 하나씩"] == NUM["칸기록"] and by_name["사본의 자리를 하나씩"] == NUM["사본한자리"]
    assert n(by_name["사실의 자리를 일부만"]) == n(NUM["시험갈리는"]) + n(NUM["시험고정"])
    assert n(by_name["직접 부르기 (정상 · 거부 · 깨짐 · 전체 크기)"]) == n(NUM["정상"]) + n(NUM["거부"]) + n(NUM["깨짐"]) + n(NUM["전체수"])
    whole = sum(n(t[2]) for t in times)
    guess = 2 * whole + 5 * 120.6
    NUM["시간합"], NUM["시간이름"], NUM["시간어림"], NUM["시간상한"] = c(whole), str(3 + 15 + 2 + 1 + n(NUM["전체수"])), c(math.ceil(guess)), c(math.ceil(guess / 600) * 600)

    # ---------------------------------------------------------------- 시험 이름의 수 — 요청서 §6-1 의 표에서 센다
    return NUM


def test_names(text):
    part = text[text.index("### 6-1. 새 시험"):text.index("- 함수는 ⟦함수⟧, 시험 이름")]
    got = re.findall(r"(?m)^\| `(test_\w+)` \| (.+?) \|", part)
    assert len(got) == len(set(k for k, _ in got))
    return len(got), sum(1 if how == "—" else math.prod(map(int, re.findall(r"(\d+)(?= ×|$)", how))) for _, how in got), got


TEMPLATES = [
    '더 있었다.** 이 판에서 더한 거부 경우 ⟦새경우⟧ 를 v4 의 모형에 넣어 보면 ⟦옛받음⟧ 을 받아들인다. 그 가운데 ⟦옛받음우리⟧ 은 두 창의 회신에 없던 것으로,',
    '(2026-12-08 에는 끝난 행이 길어야 ⟦오래된행⟧ s 안에 세어졌다). 그래서',
    "보지 않고 있었다 (2026-12-08 에는 ⟦반환기록⟧ s 다). 그래서 정리 마감을 ⟦늦은반환⟧ s 넘겨 무효가 된 실행을 '마감",
    '산출의 크기를 적은 칸만 다른 기록은 사실 ⟦크기만사실⟧ 에서 받아들인다 — 이 기록만으로는',
    '비용 규칙은 2026-12-08 의 tick ⟦재생틱⟧ 을 그대로 되살린다 | §3-4',
    '이상에 적힌 값을 기계가 모두 뽑음 (묶음 ⟦묶음⟧). 한 곳만 바꿔도 받는 자리에는',
    "항목이 본다' 가 있었고 틀린 것이 있었다 | ⟦칸안봄⟧ (⟦칸일부⟧) · 남은 까닭 ⟦까닭⟧ 가지 — 다섯은 '이 기록만으로는",
    '625) · 정상 39 · 거부 146 | 이름 ⟦새이름⟧ (전체 ⟦전체이름⟧) · 정상 ⟦정상⟧ · 거부 ⟦거부⟧ | §6-1 · §6-3 |',
    '`evidence/reil_opts2_impl_request_v5_20261224/` 의 `judge_model_v5.py` ⟦모형⟧ · `loop_v5.py` ⟦모사⟧ · `field_table_v5.py` ⟦칸도구⟧ · `FIELD_TABLE_v5.json` ⟦칸표⟧ · `copies_v5.py` ⟦사본도구⟧ · `COPIES_v5.json` ⟦사본표⟧ · `facts_v5.py` ⟦사실도구⟧ · `FACTS_v5.json` ⟦사실표⟧ |',
    '모두 맞는 차례를 찾아 넣음 | 적힌 tick ⟦재생틱⟧ 이 글자까지 같고, 규칙의 기록',
    '그 실행의 산출의 크기 | 끝의 stderr ⟦끝의크기⟧ B = ⟦덩어리⟧ × (돌려준 행 ⟦돌아온행⟧ + 셀 11). wave 마다의 늘어남도 열둘 모두 ⟦덩어리⟧ × 돌려준 행. 돌려준 행 하나를',
    '돌려준 행 하나를 숨기거나 지어낸 것은 본 ⟦크기자리⟧ 자리에서 모두 거부 (§4-7',
    '것과 **바이트까지** 같다 — wave 사이 ⟦사슬⟧ 곳, 마지막 wave 에서 끝',
    '뒤까지, 거기서 launcher 가 잰 것까지 (⟦끝더함⟧ B — 실행기의 마지막 출력',
    '| 그 실행의 돌아온 행 ⟦돌아온행⟧ 에서 본 행 하나와 여러 행의',
    "규칙 (§4-7 의 6 · 7) | 평가 수 ⟦평가수범위⟧ · 반복 수 ⟦반복수범위⟧. 평가 수가 '9 이상, 9",
    '0 이고, 간격 제약을 어긴 만큼은 많아야 ⟦어긴최대⟧ 다. 자료 행 · 상자 · run 이 같은 묶음 ⟦같은묶음⟧ (처음 아홉 평가에서 오류가 난 것 ⟦일찍묶음⟧) 에서 오류가 어긋난 것 0.',
    '어긋난 것 0. 돌려준 점이 비트까지 같은 묶음 ⟦같은점묶음⟧ (행 ⟦같은점행⟧) 에서 값이나 라벨이 다른 것',
    '0. 반경 1.0 에서 시작점이 같아지는 묶음 ⟦같은시작묶음⟧ (행 ⟦같은시작행⟧) 의 결과는 모두 같다 | 〃',
    '기록 (오류로 끝난 행도 있는 것) 의 칸 ⟦꼴칸⟧ 와 실제 기록의 칸 | 합성에만 있는 것 ⟦꼴합성만⟧ 은 모두 2b 가 더하는 칸이고, 실제에만 있는 것 ⟦꼴실제만⟧ 는 그 실행에서 난 경고의 글이다',
    '멈춘 때보다 뒤에 끝난 행이 있다) | 기록 ⟦이름조건⟧ (정상 ⟦정상⟧ · 전체 크기 ⟦전체수⟧) 에 조건을 하나씩 적어 두고',
    '| 정상 기록 ⟦정상⟧ (드물지만 있을 수 있는 중지와,',
    '것) | 두 항목 모두 참 · 대조한 시작점 ⟦전체완주⟧ · ⟦전체중단⟧ · ⟦전체건너뜀⟧ · ⟦전체긴⟧ | 〃 D |',
    '아래 줄) | 두 항목 모두 참 · 관측 일치 ⟦실제행⟧ | 〃 D 의 `full_20261208`',
    '| 무작위로 만든 정상 실행 ⟦무작위⟧ (멈추지 않은 것과 멈춘 꼴 ⟦멈춘꼴⟧ · 작업자마다 다른 진도 ·',
    '넘게 뒤에 읽었거나 잃은 통지가 있는 실행 ⟦쌓인실행⟧ · 평가가 없거나 오류로 끝난',
    '없거나 오류로 끝난 행 · 건너뛴 ρ — 행 ⟦무작위행⟧) | 두 항목 모두 참 · 잘못',
    '| **갈리는 사실 ⟦갈리는⟧** — 그 사실 하나만 다르고',
    '자리다. 자리를 하나씩 다른 쪽 값으로 바꾼 기록 ⟦갈리는한칸⟧ 과, 여럿을 묶어 바꾼 기록 ⟦갈리는섞음⟧ (같은 기록은 한 번만 셈)',
    '| **고정한 사실 ⟦고정⟧** — 맞는 값이 하나뿐인 것.',
    '값이 하나뿐인 것. 자리를 하나씩 바꾼 기록 ⟦고정한칸⟧, 여럿을 묶어 바꾼 기록 ⟦고정섞음⟧, 모두 함께 바꾼 기록 ⟦고정⟧ | 모두 거부 — 적힌 자리를',
    '| **여러 곳에 적힌 값** — 정상 기록 ⟦정상⟧ 에서 두 곳 이상에 적힌 값을',
    '글 · 유효 숫자 넷 이상의 수) 의 묶음 ⟦어려운묶음⟧ · 나머지 (작은 수 · 참',
    '짧은 글 — 칸의 이름까지 같은 것끼리만) ⟦쉬운묶음⟧ | 자리마다 그 자리만 있을',
    '그 자리만 있을 법한 다른 값으로 바꾼 기록 ⟦사본한자리⟧: 견줌 ⟦사본견줌⟧ · 밝힘 ⟦사본밝힘⟧ (묶음과 이름의 짝으로). 견주는',
    '견주는 자리의 일부만 함께 바꿔 받아들인 것 ⟦사본일부⟧ — ⟦사본일부글⟧. 모두 함께 바꿔야 받아들이는 것 ⟦사본모두⟧ 은 이 기록만으로는 알 수 없는',
    'v4 의 모형이 받던 322 자리는 지금 견줌 ⟦옛견줌⟧ · 밝힘 ⟦옛밝힘⟧ | `copies_v5.py`',
    '빠짐없는가** — 한 칸만 바꿔도 거부되는 칸 ⟦본칸⟧ 가지 (아래 칸 표) 를 위의',
    '**한 줄이 정말 한 사실인가** — 사실 ⟦모든사실⟧ 마다, 자리 하나에서 시작해',
    '자리와 겹치는 것만도 바꿔 봄 (판정한 기록 ⟦조각기록⟧ · §4-10) | 모두를 바꾸기',
    '빼고 센다 — 따로 모두 보았고 (판정한 기록 ⟦크기만기록⟧), 사실 ⟦크기만사실⟧ 에서 받아들인다 (§4-10',
    '한꺼번에, 다른 쪽에서 본 값을 남긴 기록 ⟦맞춘기록⟧ (사실 ⟦맞춘사실⟧) | 거부 ⟦맞춘거부⟧. 받아들인 것은 이름마다 까닭이',
    '두 기록에서 정말 갈리는가 — 갈리는 사실 ⟦갈리는⟧ 마다 그 사실을 적는 칸을 하나씩',
    '| 거부 경우 ⟦거부⟧ (폴더로도 보는 ⟦폴더경우⟧ · 함수를 바로 부르는 ⟦바로모두⟧ — 이 판에서 더한 것 ⟦새경우⟧) | 모두 적힌 항목 · 번호',
    '| 이 판에서 더한 거부 경우 ⟦새경우⟧ 를 **v4 의 모형** 이',
    '정상 기록에 넣어 봄 | v4 가 받아들임 ⟦옛받음⟧ · 이미 거부 ⟦옛거부⟧ · 넣을 수 없음 ⟦옛없음⟧ (v4 에 그런 정상 기록이나',
    '적혔는데 돌려준 점이 비트까지 같은 행이 unit ⟦한점unit⟧ 모두에 있다 — unit 마다 ⟦한점적은⟧ – ⟦한점많은⟧ 행, 돌아온 행의 ⟦한점비⟧ % | `judge_model_v5.py`',
    '`{}` · `[]` · 글자 · 0) 로 바꾼 ⟦깨짐⟧ | 그 파일을 읽는 항목만 거짓',
    '| 열다섯 기록의 칸 ⟦칸⟧ 가지를 하나씩 바꿈 — 값 (수는',
    '· 빠짐, 처음과 마지막 자리 (바꾼 기록 ⟦칸기록⟧) | 거부 ⟦칸거부⟧. 칸으로 세면 모두 거부 ⟦칸셋다⟧ · 일부만 거부 ⟦칸일부⟧ · 보지 않음 ⟦칸안봄⟧. 뒤의 둘은 까닭 ⟦까닭⟧ 가지로 모두 설명된다 — 다섯은',
    '정상 실행마다 변조 하나 (사본끼리 맞춰 바꾼 ⟦변조종류⟧ 종류 · 기록 ⟦변조⟧) | 적힌 항목이 모두 거짓',
    '다른 무작위 실행 두 개의 칸을 섞은 기록 ⟦섞은⟧ | 모두 거부 | 〃 C |',
    '| 확인 ⟦확인⟧ 를 하나씩 뺀 모형 | 거부 경우 ⟦거부⟧ 이 알아채는 것 ⟦뺌거부⟧ · 칸 표가 더 알아채는 것 ⟦뺌칸표⟧ · 사실 표가 더 알아채는 것 ⟦뺌사실⟧. 남은 ⟦뺌겹침⟧ 는 다른 확인과 겹친다 (§9',
    '판정과, 매번 다시 계산하는 판정 | 정상 ⟦정상⟧ 과 거부 ⟦거부⟧ 에서 결과 · 까닭 · 쓴 확인의',
    '봐주지 않음) | 줄인 unit 표의 시험 ⟦줄인시험⟧ 은 여섯 모두 통과시키고, 전체',
    '나므로 (2026-12-08 에는 평가마다 ⟦평가경고⟧ 개씩이었다 — `reil_c4_h.py:836–848`),',
    '목적함수를 평가할 때 난다. 2026-12-08 의 ⟦실제행⟧ 행 (평가 ⟦평가수⟧ 번) 에서 글은 §4-7 의',
    '그 글이 붙은 꼴이다) 수는 평가마다 정확히 ⟦평가경고⟧ 이다. 그 수는 적어 두지 않고,',
    '지금의 규칙은 그것을 내지 않는다 (§9 의 ⟦못나는글⟧). `entry_form` —',
    '— 2026-12-08 에 꼭짓점에서 끝난 ⟦꼭짓점행⟧ 행은 실제 시작점이 ⟦꼭짓점시작⟧ 가지였다. 반경 1.0 에서는',
    '적으면 그런 행이 unit 마다 돌아온 행의 ⟦한점비⟧ % 다. 반경 0.1 에서는',
    '에는 마지막 반환에서 `t_rec0` 까지 ⟦반환기록⟧ s, 마지막 쓰기까지 ⟦기록시간⟧ s 다). 또 준비에 걸린 시간',
    '폭이다 (2026-12-08 의 실행에서는 ⟦뒤처리⟧ s 이고, 표본의 최대가 그 다섯 배의 ⟦메모리비⟧ 다). 끝내지 못한 작업자가',
    '는다. 2026-12-08 에는 한 덩어리가 ⟦덩어리⟧ B 이고, 끝의 stderr ⟦끝의크기⟧ B 는 ⟦덩어리⟧ × (돌려준 행 ⟦돌아온행⟧ + 준비에서 관문을 계산한 셀',
    '둘. 2026-12-08 에는 wave 사이 ⟦사슬⟧ 곳과 끝의 둘이 **바이트까지**',
    '2026-12-08 의 한 덩어리는 경로로 시작하는 줄 ⟦덩어리줄⟧ (경로 ⟦덩어리경로⟧ 자) 과 나머지 ⟦덩어리나머지⟧ B 이므로 (`replay_v5.py`',
    '(`replay_v5.py` 의 6), 경로가 ⟦덩어리한도⟧ 자를 넘어야 이 끝을 넘는다.',
    '오류로 끝났다고 적거나 하나를 지어내면, 본 ⟦크기자리⟧ 자리에서 모두 거부된다. 멈춘',
    '— 그 실행의 첫 wave 를 디스크 표본 ⟦멈춘표본⟧ 곳에서 멈춘 것으로 보면, 먼저 끝난 행부터 ⟦숨긴앞⟧ 개, 멈추기 10 s 앞까지',
    '10 s 앞까지 끝난 것 가운데 늦은 쪽부터는 ⟦숨긴뒤⟧ 개까지는 오류로 적어도 크기가',
    "적이 없다' 고 고쳐 적으면, 남은 산출이 행 ⟦남은산출⟧ 개 몫까지면 맞고 ⟦남은산출거부⟧ 개 몫부터 거부한다 (`judge_model_v5.py`",
    '않는 칸도 적어 둔다.** 열다섯 기록의 칸 ⟦칸⟧ 가지 가운데 ⟦칸안봄⟧ 은 두 항목이 보지 않고, ⟦칸일부⟧ 은 바꿔 본 것 (값 · 형',
    '판에서는 그런 까닭을 쓰지 않는다. 남은 까닭 ⟦까닭⟧ 가지 가운데 다섯은 **이 기록만으로는',
    '(§3-4) 에서 한 칸만 바꿔도 거부되는 칸 ⟦본칸⟧ 가지를 모두 이 목록과 맞춰',
    '**(가) 갈리는 사실 ⟦갈리는⟧** — 일부만 바꾼 기록 (하나씩 ⟦갈리는한칸⟧ · 여럿씩 ⟦갈리는섞음⟧) 을 모두 거부했다. 모든 자리를',
    '⟦표갈리는⟧',
    '**(나) 고정한 사실 ⟦고정⟧** — 맞는 값이 하나뿐이다. 하나씩 ⟦고정한칸⟧ · 여럿씩 ⟦고정섞음⟧ · 모두 함께 ⟦고정⟧ 을 모두 거부했다. v4 에',
    '⟦표고정⟧',
    '**(다) 여러 곳에 적힌 값** — 정상 기록 ⟦정상⟧ 을 기계로 훑었다 (`copies_v5.py`).',
    '이름들이 같은 것은 한 묶음이다. 묶음은 앞의 것 ⟦어려운묶음⟧ (자리의 이름 ⟦어려운이름⟧) · 뒤의 것 ⟦쉬운묶음⟧ (⟦쉬운이름⟧) 이다.',
    '그 자리만 있을 법한 다른 값으로 바꾼 기록 ⟦사본한자리⟧ 가운데 견줌은 ⟦사본견줌⟧, 밝힘은 ⟦사본밝힘⟧ (묶음과 이름의 짝으로) 이다.',
    '거부를 넘기는 자리를 더해 가며 함께 바꾼 기록 ⟦사본여럿⟧ 을 보았다. 일부만 함께 바꾸어 받아들인 것은 ⟦사본일부⟧ — ⟦사본일부글⟧.',
    '- **모두 함께 바꿔야 받아들이는 묶음 ⟦사본모두⟧.** 실행기나 launcher',
    '⟦표모두⟧',
    '322 (원장 §225 표 17) 는 지금 견줌 ⟦옛견줌⟧ · 밝힘 ⟦옛밝힘⟧ 이다.',
    '⟦표결과⟧',
    '칸을 모두, 저마다 두 방향으로. 그런 기록이 ⟦맞춘기록⟧ (사실 ⟦맞춘사실⟧) 이고 ⟦맞춘거부⟧ 을 거부한다. 받아들인 것에는',
    "남겼을 때 두 방향 모두 받아들이는 사실은 ⟦맞춘짝둘⟧ 이고, 그것은 '⟦맞춘짝글⟧' 이다 — 거기서 맞춘 칸은",
    "시간뿐이다. 늘 맞추는 시계까지 모두 남기면 ⟦맞춘모두둘⟧ 이고, 그것은 '⟦맞춘모두글⟧' 이다 — 거기서 맞춘 칸은",
    '바뀌어도 모른다. 칸 표가 받아들인 칸 전부이고 (⟦칸안봄⟧ + 일부 ⟦칸일부⟧), 까닭은 ⟦까닭⟧ 가지다.',
    '⟦표까닭⟧',
    '들어 있다. 예: 마지막 작업이 첫 시작에서 ⟦늦은끝⟧ s 에 끝난 unit 을 ⟦당긴끝⟧ s 에 끝났다고 적고 그 행의',
    '받아들인다 (unit 하나가 더 인계된다). ⟦많이당긴끝⟧ s 로 적으면 그 작업자가 끝을',
    '마감 앞이어야 하기 때문이다. 정리 마감을 ⟦늦은반환⟧ s 넘긴 실행을 그 마감의 0.5',
    '마지막 wave 가 돌아온 0.5 s 뒤까지 ⟦당긴자리⟧ 자리에 돌아왔다고 적고 실행기의',
    '이다 (2026-12-08 의 기록에서 본 ⟦크기자리⟧ 자리 모두). 행이 많은 wave',
    'unit 표의 온전한 기록에서는 크기만으로는 ⟦줄인자리⟧ 자리 가운데 ⟦줄인거부⟧ 이고, 멈춘 실행에서는 §4-7',
    '실행에서는 §4-7 에 적은 만큼 (먼저 끝난 행 ⟦숨긴앞⟧ · 늦게 끝난 행 ⟦숨긴뒤⟧) 까지는 가리지 못한다. wave',
    '이미 남겼는지도 적히지 않는다. 그래서 사실 ⟦크기만사실⟧ (⟦크기만이름⟧) 에서는 다른 것을 모두 그대로',
    '1.0) 에서 서로 다른 점은 unit 마다 ⟦섞인적⟧ – ⟦섞인많⟧ 개다. 작은 정상 기록의 unit',
    'unit 하나 (128 행) 에 그렇게 섞어 보면 ⟦섞임받음⟧ 행까지 받아들이고 ⟦섞임거부⟧ 행부터 거부한다. ρ 의 분모를',
    '거기에는 반경 1.0 의 결과 그대로인 행이 ⟦남은합⟧ 들어 있다. 그 실행의 결과를',
    '(2026-12-08 에는 분모를 정하는 unit ⟦분모unit⟧ 가운데 ⟦분모끝⟧ 의 가장 좋은 행이 그 자리였다',
    '넣어 비용 규칙을 다시 돌리면 적힌 tick ⟦재생틱⟧ 과 규칙의 기록 전체가 그대로',
    '전체가 그대로 나온다 (§3-4). 정상 기록 ⟦정상⟧ · 전체 크기 ⟦전체수⟧ · 무작위 정상 실행 ⟦무작위⟧ 에서도 어긋난 것이 없다. 구현한',
    '첫 wave 에서는 그런 바퀴와 통지의 수가 ⟦바퀴통지⟧ 이고 뒤의 열하나에서는 같다).',
    '수 | 끝났는데 아직 세지 않은 행의 나이 ⟦오래된행⟧ s · 띄운 때부터 시작을 알리기까지 ⟦띄움⟧ s (모두 최대) |',
    '실제의 90 배쯤이다 | 작업 사이에 쉰 시간 ⟦쉰시간⟧ s · 시작을 알리고 첫 작업까지 ⟦첫작업⟧ s · 마지막 작업에서 끝을 알리기까지 ⟦끝알림⟧ s (모두 최대) |',
    '기다린다) | 마지막 표본에서 멈출 때까지 ⟦끝표본⟧ s (최대) |',
    '기다린 바퀴로 세지 않는다 | 다 기다린 바퀴 ⟦기다린바퀴⟧ — ⟦기다린길이⟧ s |',
    '받지 않는다 | 멈춘 때에서 돌아온 때까지 ⟦돌아옴⟧ s (최대) |',
    '⟦표관계⟧',
    '않는다). `accepts` — 정상 기록 ⟦정상⟧ 을 모두 받아들임 / `refuses`',
    '받아들임 / `refuses` — 거부 경우 ⟦거부⟧ 에서 두 항목의 참 · 거짓',
    '`{}` · `[]` · 글자 · 0) 으로 바꾼 ⟦깨짐⟧ 에서 그 파일을 읽는 항목만',
    '칸을 파일마다 모두 바꿔 넣어 본다 (모두 ⟦칸기록⟧ — 거부 ⟦칸거부⟧ · 받아들임 ⟦칸받음⟧). 항목 · 번호 · 이름이',
    '것까지). `diverging` — 갈리는 사실 ⟦갈리는⟧ · 기록 ⟦시험갈리는⟧ / `pinned` — 고정한 사실 ⟦고정⟧ · 기록 ⟦시험고정⟧. 모두 거부이고, 한 칸만 바꾼',
    '`copies_v5.py` 로 하나씩 바꿔 넣는다 (기록 ⟦사본한자리⟧). 이름마다 처음 칸과 마지막',
    '크기 · 시각. `valid` — 유효한 실행 ⟦유효기록⟧ / `invalid` — 유효하지 않은 실행 ⟦무효기록⟧. 비용 규칙 안의 예외 (`invalid_rule_error`)',
    '`full_with_a_long_first_wave` — 참 · ⟦전체긴⟧ (첫 wave 가 바깥 단계',
    '/ `full_20261208` — 참 · ⟦전체실제⟧ (2026-12-08 의 실제',
    '- 함수는 ⟦함수⟧, 시험 이름 (매개변수마다) 은 모두 ⟦새이름⟧ 이다. 실제 COBYQA 호출의',
    '프로세스로 재었다 (이 컨테이너 · 파이썬 ⟦시간판⟧ · 네 묶음을 나란히):',
    '⟦표시간⟧',
    '넷의 합은 ⟦시간합⟧ s 다. **이 수가 덮는 것은 시험 이름 ⟦새이름⟧ 가운데 ⟦시간이름⟧ 의 판정뿐이다** (`test_t05_judge_direct_cases`',
    '전체 (120.6 s) 의 다섯 배라고 보아도 ⟦시간어림⟧ s 다. 그래서 M8 의 상한을 1,800 s 에서 ⟦시간상한⟧ s 로 올린다 (§6-3 ·',
    '`test_t05_judge_direct_cases` — `accepts` (정상 기록 ⟦정상⟧) · `refuses` (거부 경우 ⟦거부⟧) · `unreadable` (⟦깨짐⟧).',
    '`test_t05_judge_start_match_refuses` (⟦폴더시작점⟧)',
    '⟦표폴더시작점⟧',
    '`test_t06_judge_options_binding_refuses` (⟦폴더옵션⟧)',
    '⟦표폴더옵션⟧',
    '**함수를 바로 불러서만 보는 ⟦바로모두⟧** (`test_t05_judge_direct_cases`',
    '의 `refuses` 는 위의 40 과 이 ⟦바로모두⟧ 을 함께 본다). ＋ 는 이 판에서 더한 것이다 (⟦새경우⟧). 경우마다의 바탕 · 작업',
    '⟦표바로⟧',
    '**정상 기록 ⟦정상⟧** (`accepts`). 모두',
    '비용 규칙으로는 나오지 않는다 · §9 의 ⟦못나는글⟧) · `two_partials`.',
    '보았다는 까닭의 글은 나올 수 없다 (§9 의 ⟦못나는글⟧). 작업자도 마감을 본 기록은',
    '경고가 하나 적은 환경에서 돌림 — 한 덩어리가 ⟦긴덩어리⟧ B 이고 경고는 평가마다 ⟦적은경고⟧. 두 수를 2026-12-08',
    '일부러 틀리게 쓴 모형 여섯은 줄인 표의 시험 ⟦줄인시험⟧ 을 모두 통과했고, 전체 크기의',
    '수집되는 이름은 352 + ⟦새이름⟧ + 44 + 20 = **⟦전체이름⟧** 이고 (C5 의 44 는',
    '`test_reil_c6_profile.py` — 이름 240 + ⟦새이름⟧ = **⟦RED이름⟧**.',
    '· 고친 시험 · 허용표 · 기대 이름 목록 ⟦전체이름⟧ · RED 기대 목록을 커밋한다.',
    "돌린다 (**7**) | 고친 코드의 시험 | ⟦시간상한⟧ s (§6-1 의 '오래 걸리는",
    '만든다 (2026-12-08 의 352 + 새 ⟦새이름⟧ + C5 44 + C6 20).',
    '2. M2 에서 수집한 이름 ⟦전체이름⟧ 이 M1 의 기대 목록과 순서까지',
    '기록에서 칸으로 본다: `items` = M2 의 ⟦전체이름⟧ (순서까지 · 중복 0) ·',
    '60 s 넘게 걸림 (2026-12-08 에는 ⟦기록시간⟧ s) · 정리 마감의 바로 앞에',
    '실행이다. 2026-12-08 에는 그 사이가 ⟦마감앞⟧ s 였다). 산출의 크기 (§4-7',
    '행마다 다름 (2026-12-08 에는 평가 ⟦평가수⟧ 번이 모두 같은 경고 ⟦평가경고⟧ 이었다) · 행과 무관한 글이',
    '단계 실행기의 감시 파일은 봐준다) · 경로가 ⟦덩어리한도⟧ 자를 넘는 곳에서 돌림 (다시',
    "만 그렇지 않다 — 그런 바퀴의 실제 최대는 ⟦기다린최대⟧ s 다. ⑪ 최적화기가 '모르는",
    '(2026-12-08 에는 7,040 행 모두 정확히 ⟦평가경고⟧ 이었다. 새 반경에서도 그런지는',
    '않는 파일 · 모형이 틀린 것. 보지 않는 칸 ⟦칸안봄⟧ 과 일부만 보는 칸 ⟦칸일부⟧ 의 까닭도 거기 있다.',
    '계산은 모형에서만 했다** (§3-4). 확인 ⟦확인⟧ 가운데 ⟦뺌알아챔⟧ 은 빼면 등록한 기대값과 달라진다. 나머지 ⟦뺌겹침⟧ 은 다른 확인이 같은 것을 본다: ⟦겹침글⟧. 만든 판정기의 코드를 일부러',
    '다루지 않는 것.** 칸 표의 바탕은 정상 기록 ⟦바탕⟧ 이고, 등록한 정상 기록 ⟦정상⟧ 에 나오는 칸을 모두 덮는다.',
    '바꿨다. 여러 칸을 함께 바꾼 기록은 거부 경우 ⟦거부⟧ · 무작위 변조 ⟦변조종류⟧ 종류 · 사본 표 · 사실 표',
    'v3 의 141 · v4 의 334 개에서 ⟦확인⟧ 개로 늘었다 (시작점 ⟦확인시작⟧ · 옵션 ⟦확인옵션⟧). 적힌 자리를 모두 맞춰 보고,',
    '거부할 위험도 는다. 그 위험은 정상 기록 ⟦정상⟧ · 전체 크기 ⟦전체수⟧ (2026-12-08 의 행',
    '7,040 으로 지은 것까지) · 무작위 정상 실행 ⟦무작위⟧ 으로 보았고 잘못 거부한 것은',
    '묶는다 (2026-12-08 에는 가장 긴 틈이 ⟦틈⟧ s 다). 벽시계의 글 (UTC)',
    '과 0.0 초를 가른다. 0.1 초 격자의 ⟦격자⟧ 쌍을 모두 받는다 (v4 의 식은 ⟦격자옛⟧ 을 거부했다 · `replay_v5.py`',
    "§6-1 의 '오래 걸리는 것' — 새 시험 ⟦새이름⟧ 가운데 무엇을 재고 무엇을 재지",
    '`test_t05_judge_copied_values`. 322 자리는 견줌 ⟦옛견줌⟧ · 밝힘 ⟦옛밝힘⟧ |',
    '넓으면 거짓을 받는다. §6-1 의 정상 기록 ⟦정상⟧ 에 없는 꼴을 실행기가 낼 수',
    "기록만으로는 알 수 없는 것' 과 칸 표의 까닭 ⟦까닭⟧ 가지, 같게 맞춘 칸의 까닭",
]
PAIR = {"은": "은는", "는": "은는", "이": "이가", "가": "이가", "을": "을를", "를": "을를", "과": "과와", "와": "과와"}


def fill(m):
    """값을 넣고 바로 뒤의 조사를 그 끝소리에 맞춘다 (2 · 4 · 5 · 9 는 받침이 없다)."""
    v, gap, word = str(NUM[m[1]]), m[2] or "", m[3]
    return v + gap + PAIR[word][v[-1] in "2459"] if word else v


NUM = numbers()
# 파일의 크기가 아닌 바이트 수 — 끝의 크기 · 한 덩어리와 그 안의 경로가 아닌 몫 · 경로가 더 긴 환경의 덩어리 · 행과 무관한 글 · 감시 파일 둘 · launcher 가 쟀을 때 더 있던 것 · 경고의 글을 자르는 자리 · 폴더 시험에서 일부러 늘리는 파일 둘 (봐주는 것보다 커야 한다)
later = re.findall(r"저장소 상태 글 ([\d,]+) B 를 더한 것 True", (HERE / "replay_v5.out.txt").read_text(encoding="utf-8"))
key_at = re.findall(r"(?m)^WARN_KEY_BYTES = (\d+)$", (BMS / H).read_text(encoding="utf-8"))
longer = re.findall(r"`(?:stderr|state_text)_longer` — [^/]*? 뒤에 ([\d,]+) B →", req)
ok(len(later) == len(key_at) == 1 and len(longer) == 2 and all(int(x.replace(",", "")) > J.LOOP.OTHER_WORDS for x in longer), f"바이트 수의 근거 {later} · {key_at} · {longer}")
ok(set(counted) == {NUM["끝의크기"], NUM["덩어리"], NUM["덩어리나머지"], NUM["긴덩어리"], f"{J.LOOP.OTHER_WORDS:,}", f"{J.LOOP.WATCH_BYTES:,}", *later, *key_at, *longer}, f"근거를 모르는 바이트 수 — 적힌 것 {sorted(set(counted))}")
funcs, all_names, _ = test_names(req.replace(re.search(r"- 함수는 \d+, 시험 이름", req)[0], "- 함수는 ⟦함수⟧, 시험 이름"))
NUM.update(함수=str(funcs), 새이름=str(all_names), 전체이름=str(352 + all_names + 44 + 20), RED이름=str(240 + all_names))
rel_table = dict(re.findall(r"(?m)^\| (\d+) \| [^|]+ \| [^|]+ \| ((?:MON|RUN):[^|]+) \|$", req.split("### 4-11.")[1].split("\n## §5")[0]))
ok(len(rel_table) == len(J.LOOP.RELATIONS) == 29, f"§4-11 의 관계 {len(rel_table)}")
SHORT_NAME = {"MON": MON, "RUN": RUN, "ROW": H, "cobyqa/main.py": "main.py"}
ok(f"- MON = `{MON}` · RUN = `{RUN}` · ROW = `{H}`" in req, "§4-11 의 줄임말")
told_lines = set()
for cell in rel_table.values():
    where = None
    for f, a, b in re.findall(r"(MON|RUN|ROW|cobyqa/main\.py)?:(\d+)(?:–(\d+))?", cell):
        where = SHORT_NAME.get(f, where)
        told_lines.add((where, int(a), int(b or a)))
want_lines = {(rel, a, b) for rel, a, b, _ in REL_LINES} | {("main.py", 1426, 1427)}
ok(told_lines == want_lines, f"§4-11 의 줄 가운데 맞지 않는 것 {sorted(told_lines ^ want_lines)}")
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

# 4 -------------------------------------------------------------------- 판정기 규칙의 번호와 이름 · 정상 기록 · 폴더 경우의 표 · 글자로 적은 값 = 모형
used, refuse = set(), J.FOLDER_REFUSE + J.DIRECT_REFUSE + J.MORE_REFUSE + J.V5_REFUSE
verdict = {}
for x, make in J.NORMAL.items():
    ok(all(v[0] for v in J.judge(make(), used=used).values()), f"모형이 정상 기록 {x} 를 거부한다")
for x in refuse:
    verdict[x[0]] = J.judge(*J.build(x), used=used)
    ok(J.holds(x[1], verdict[x[0]]), f"모형의 거부 경우 {x[0]}")
met = {v[3] for got in verdict.values() for v in got.values() if v[0] is False and v[2] == "loop_relation"}
ok(met == {r[0] for r in J.LOOP.RELATIONS}, f"거부 경우가 하나도 없는 관계 {sorted({r[0] for r in J.LOOP.RELATIONS} - met)}")
ok(len(used) == int(NUM["확인"]) and len(refuse) == int(NUM["거부"]), f"모형이 나눈 확인 {len(used)} · 거부 경우 {len(refuse)}")
model = {}
for item, n, name, _ in used:
    model.setdefault((item, n), set()).add(name)
every = {x for v in model.values() for x in v}
part = req.split("### 4-7.")[1].split("### 4-8.")[0]
one_, two_ = part.split("**`phase_a.start_match`**")[1].split("**`phase_a.options_binding`**")
items = {int(n): b for n, b in re.findall(r"^(\d+)\. (\*\*(?:.|\n)*?)(?=^\d+\. \*\*|\Z)", one_, re.M)}
ok(sorted(items) == sorted(n for i, n in model if i == "start_match") == list(range(1, 15)) and "아래 열넷이 모두 맞아야 참이다" in one_, f"시작점 항목의 번호 {sorted(items)}")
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
called = re.search(r"^- 이름과 차례의 정본은 근거 폴더의 `judge_model_v5\.py` 의 (.*)$", part, re.M) or re.search(r"^  - 이름과 차례의 정본은 근거 폴더의 `judge_model_v5\.py` 의 (.*)$", part, re.M)
for x in re.findall(r"`([a-z0-9_]+)`", called[1]):
    ok(callable(getattr(J, x, None)), f"모형에 함수 {x} 가 없다")
ok("정확히 28 이름" in part and "정확히 15 이름 (부른 줄에만 있는 13 을 뺀 것)" in part and [len(J.LINE_KEYS | J.CALLED_KEYS), len(J.LINE_KEYS), len(J.CALLED_KEYS)] == [28, 15, 13],
   "감시 줄의 칸 이름 28 · 15")
ok(len(J.FINISHED) == 48, "완료 행의 칸 이름 48")
NUMBER = {6: "여섯", 7: "일곱", 8: "여덟", 16: "열여섯"}                                   # 글자로 적은 판정기의 수
ok(f"**{NUMBER[J.SAME_ENDS]} 이상이면 거짓이다**" in items[7] and f"한 unit 에 {NUMBER[J.SAME_ENDS]} 이상이면 거짓" in req and f"한 점에 모인 행을 {NUMBER[J.SAME_ENDS - 1]}이 될 때까지 더해도 받아들인다" in req and f"뿐이고, {NUMBER[J.SAME_ENDS]}부터 거부한다" in req
   and f"같은 점에서 끝난 행을 세는 {NUMBER[J.SAME_ENDS]} ·" in part, "시작점이 다른데 같은 점에서 끝난 행을 세는 수")
ok(f"한꺼번에 적히는 {NUMBER[len(J.FAILED)]} 칸" in part and f"실행기는 {NUMBER[len(J.FAILED)]} 칸을 한꺼번에 채우므로" in items[7], "오류를 받은 뒤 한꺼번에 적는 칸의 수")
ours = re.search(r"우리 파일 다섯 \(((?:`[a-z0-9_]+\.py`(?: · )?)+) —", items[6])
ok(ours is not None and tuple(re.findall(r"`([a-z0-9_]+\.py)`", ours[1])) == J.OUR_FILES and f"파일 이름 {NUMBER[len(J.OUR_FILES) + 1]} (우리 파일 다섯" in part, "난 곳을 가르는 파일의 이름")
ok(len(J.PARTS) == 15 and len(J.READS["options_binding"][1]) == 9 and "시작점 항목은 열다섯과 `mat` 을 모두 읽는다. 옵션 항목은 `mat` 과 여덟" in part, "두 항목이 읽는 기록")
eight = re.search(r"옵션 항목은 `mat` 과 여덟 \(([^()]*)\)", part)[1]
ok(set(re.findall(r"`(\w+)`", eight)) == set(J.READS["options_binding"][1]) - {"mat"}, f"옵션 항목이 읽는 여덟 {eight}")
places = {k: len(v["자리"]) for k, v in json.loads((HERE / "FACTS_v5.json").read_text(encoding="utf-8"))["고정한 사실"].items()}
ok(places["봉인 MANIFEST 의 sha256"] - 5 == 16 and "적힌 나머지 16 자리" in part, f"봉인 sha256 이 적힌 자리 {places['봉인 MANIFEST 의 sha256']}")
ok(places["배열 MANIFEST 의 sha256"] == 12 and "배열 MANIFEST 의 sha256 이 적힌 12 자리" in part, f"배열 sha256 이 적힌 자리 {places['배열 MANIFEST 의 sha256']}")


def names_in(cell):
    return re.findall(r"`([a-z0-9_]+)`", re.sub(r"\([^()]*\)", "", cell))


normal = list(J.NORMAL)
bullets = re.findall(r"^- (.*?): (.*)$", req.split(f"**정상 기록 {len(normal)}** (`accepts`)")[1].split("\n\n")[1], re.M)
listed_ = [names_in(re.split(r"`\. ", b)[0] + "`") for _, b in bullets]                  # 목록이 끝난 뒤의 설명에 나오는 이름은 세지 않는다
heads = ("일곱", "나머지 열", "열셋", "스물일곱", "열여덟", "둘")
ok(J.LOOP.BLOCK_MOST == 8 << 10 and f"{J.LOOP.BLOCK_MOST:,} (8 KiB)" in req and len(re.findall(r"(?<!\d)8 KiB", req)) == 5, "한 덩어리의 위쪽 끝")
ok([len(x) for x in listed_] == [7, 10, 13, 27, 18, 2] and [w in h for (h, _), w in zip(bullets, heads)] == [True] * 6, f"정상 기록의 묶음 {[len(x) for x in listed_]}")
ok(listed_[0] == normal[:7] == list(J.FOLDER_ACCEPT) and sorted(sum(listed_, [])) == sorted(normal), f"정상 기록의 이름 {sorted(set(normal) ^ set(sum(listed_, [])))}")
ok(set(listed_[0] + listed_[1]) == set(re.findall(r"^  ([a-z0-9_]+): start_match 참", (BMS / "evidence/reil_opts2_impl_request_v3_20261223/judge_model_v3.out.txt").read_text(encoding="utf-8").split("\nB. ")[0], re.M)), "v3 에 있던 정상 열일곱")
v4_normal = set(re.findall(r"^  ([a-z0-9_]+): start_match 참", (BMS / "evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.out.txt").read_text(encoding="utf-8").split("\nB. ")[0], re.M))
ok(len(v4_normal) == 39 and "42 가운데 41" in req, f"v4 의 정상 기록 {len(v4_normal)}")      # 줄인 표의 39 와 전체 크기의 셋 = 42
ok(v4_normal - set(normal) == {"deadline_seen_by_the_workers"}, f"v4 에 있던 정상 기록 가운데 없는 것 {sorted(v4_normal - set(normal))}")
ok(set(listed_[2]) <= v4_normal and not set(listed_[3]) & v4_normal and set(listed_[5]) <= v4_normal, f"v4 에서 더한 것 {sorted(set(listed_[2]) - v4_normal)} · 이 판에서 더한 것 {sorted(set(listed_[3]) & v4_normal)}")
new_bad = names_in(bullets[4][1].split("그리고 이 판에서 더한")[1])
ok(set(listed_[4]) - set(new_bad) <= v4_normal and not set(new_bad) & v4_normal, "유효하지 않은 정상 기록 가운데 이 판에서 더한 것")
for x in listed_[4]:
    end = J.NORMAL[x]()
    ok(x.startswith("invalid_") and (end["END_RECORD"]["validity"]["valid"] is False or end["RUN_A"]["validity"]["valid"] is False), f"유효하지 않은 정상 기록 {x}")
for x in sum((listed_[i] for i in (2, 3, 5)), []):
    end = J.NORMAL[x]()
    ok(not x.startswith("invalid_") and end["END_RECORD"]["validity"]["valid"] is True and end["RUN_A"]["validity"]["valid"] is True, f"유효한 정상 기록 {x}")
full = {r["task_id"]: r for r in J.FULL["full_complete"]()["ROWS_A"]["rows"] if r["task_id"] in (256, 5632)}
wrong = J.predict(full[256]["x0"], *J.box_of("A0"))
text = next(ln for ln in req.split("\n") if ln.startswith("| `test_f8_the_judge_uses_each_regions_own_box` |"))
ok([full[k]["unit"] for k in (256, 5632)] == ["J_V|A2|0", "rho|A0|0"] and [full[k]["run_id"] for k in (256, 5632)] == [0, 0]
   and f"`x_base` = {full[256]['x_base']} · `start_projected` = {full[256]['start_projected']} 인 행을 받아들이고" in text
   and f"({wrong['x_base']} · {wrong['start_projected']}) 은 6 `start_value` 로 거부한다" in text
   and f"`x_base` = {full[5632]['x_base']} · {full[5632]['start_projected']} 를 받아들인다" in text, "test_f8 에 글자로 적은 값")

ok([int(NUM["폴더시작점"]), int(NUM["폴더옵션"])] == [25, 15], "폴더 경우의 두 표의 줄 수")
CASES = (HERE / "cases_v5.out.txt").read_text(encoding="utf-8")
ok(re.findall(r"기록만으로 정해지는 항목 (\d+) — 폴더로 보는 정상 7 과 거부 40 에서 모두 참", CASES) == ["23"] and "기록만으로 정해지는 23 이 폴더로 보는 정상 7 과 거부 40 에서 모두 참이다" in req, "현행 판정기의 항목 23")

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
ok(f"함수는 {len(names)}, 시험 이름 (매개변수마다) 은 모두 {ids} 이다" in req and [str(len(names)), str(ids)] == [NUM["함수"], NUM["새이름"]], "시험 함수와 이름의 수")
ok(f"**{k1}**" in req and f"K1 의 합 {k1} 을" in req, "COBYQA 호출의 합")
ok(f"T2 의 {t2} 점" in req and f"점 기록의 수가 {t2} 이다" in req, "T2 의 점 수")
total, red = 352 + ids + 44 + 20, 240 + ids
print("실행 목록의 이름", total, "· RED 여섯", red)
ok(f"352 + {ids} + 44 + 20 = **{total}**" in req and f"240 + {ids} = **{red}**" in req, "실행 목록의 합")
ok(f"기대 이름 목록 {total} ·" in req and f"2026-12-08 의 352 + 새 {ids} + C5 44 + C6 20" in req and f"수집한 이름 {total} " in req and f"M2 의 {total} (" in req, "§7 · §8 의 합")
for t in range(1, 9):
    ok(any(x.startswith(f"test_t0{t}_") for x in names), f"T{t} 의 시험이 없다")


class RowOf(dict):
    def __missing__(self, name):
        ok(False, f"시험 표에 {name} 이 없다")
        return (name, "—", "", "0", "")


row_of = RowOf({r[0]: r for r in rows})
cases = {"test_t05_judge_start_match_refuses": 25, "test_t06_judge_options_binding_refuses": 15}      # 두 표의 줄 수는 4 에서 출력과 견주었다
three = re.search(r"^- `test_t05_judge_direct_cases` — `accepts` \(정상 기록 (\d+)\) · `refuses` \(거부 경우 (\d+)\) · `unreadable` \((\d+)\)\.$", req, re.M)
ok(three is not None and list(three.groups()) == [NUM["정상"], NUM["거부"], NUM["깨짐"]], "바로 부르는 시험의 세 경우")
cases["test_t05_judge_direct_cases"] = 3
ok(f"`valid` — 유효한 실행 {NUM['유효기록']} / `invalid` — 유효하지 않은 실행 {NUM['무효기록']}." in row_of["test_t05_synthetic_records_match_the_runner"][2], "정상 기록을 실행기와 견주는 시험의 두 경우")
cases["test_t05_synthetic_records_match_the_runner"] = 2
for name, body in re.findall(r"^- `(test_[a-z0-9_]+)` — ((?:받아들임|거부) \d+: .*)$", req, re.M):
    for word, n, lst in re.findall(r"(받아들임|거부) (\d+): (.*?)(?= / 거부 \d+: |\. `|\.$)", re.sub(r"\([^()]*\)", "", body)):
        got = re.findall(r"`([a-z0-9_]+)`", lst)
        ok(len(got) == int(n) == len(set(got)), f"{name} {word}: 적은 수 {n} · 이름 {len(got)} (서로 다른 {len(set(got))})")
        cases[name] = cases.get(name, 0) + len(got)
for r in rows:
    if "경우" in r[1]:
        ok(cases.get(r[0]) == n_params(r[1]), f"{r[0]}: 표의 경우 {r[1]} · 이름을 적은 경우 {cases.get(r[0])}")
ok(all(x in row_of and "경우" in row_of[x][1] for x in cases), "표에 없는 시험의 경우 이름")
timed = [n_params(row_of[x][1]) for x in ("test_t05_judge_direct_cases", "test_t05_judge_one_field_changes", "test_t05_judge_partial_changes", "test_t05_judge_copied_values", "test_f8_the_judge_accepts_full_size_records")]
ok(sum(timed) == int(NUM["시간이름"]) and "(`test_t05_judge_direct_cases` {} · `_one_field_changes` {} · `_partial_changes` {} · `_copied_values` {} · `test_f8_the_judge_accepts_full_size_records` {})".format(*timed) in req, f"시간을 잰 시험 이름 {timed}")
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
ok("test_05_the_start_record_is_checked" not in c5src and "| 새 시험 하나 `test_05_the_start_record_is_checked` |" in req and "C5 의 44 는 지금의 43 에 §6-2 의 새 시험 하나를 더한 것" in req, "C5 의 새 시험")

# 6 -------------------------------------------------------------------- 닫힘 대조표 · '차단' 의 뜻 · 확정할 것 · 단계 표
def finding_ids(text):
    seen = {"C": set(), "A": set()}
    for ln in text.split("\n"):
        who = None
        for tag, cid in re.findall(r"\[([AC])\]|`(C[JKLM]-[A-Z]+\d)`", ln):
            who = tag or who
            if cid and who:
                seen[who].add(cid)
    return seen


def section(text, no):
    return text.split(f"\n## §{no} ")[1].split(f"\n## §{no + 1} ")[0]


ledger = (BMS / "docs/REIL_PREREQUISITES_STATUS_20261004.md").read_text(encoding="utf-8")
closing = req.split("## §11 ")[1].split("## §12 ")[0]
new, old = closing.split("**(가) v4 회신의 지적**")[1].split("**(다)")[0].split("**(나) §220 의 17 줄 가운데")
ok([int(x) for x in re.findall(r"^\| (\d+) \|", new, re.M)] == list(range(1, 18)), "닫힘 대조표 (가) 의 줄 1–17")
CM = {"CM-B1", "CM-B2", "CM-B3", "CM-B4", "CM-B5", "CM-B6", "CM-IF1", "CM-N1"}
new, extra = new.split("**이 표 밖에서 우리가 찾아 더한 것**")
relation = {r[0]: i for i, r in enumerate(J.LOOP.RELATIONS, 1)}
extra_rows = re.findall(r"(?m)^\| ([^|]+) \| ((?:`[a-z0-9_]+`(?: · )?)+) \| §4-(7|11) 의 ([^|]+) \|$", extra)
for what, cell, sec, where in extra_rows:                 # 적은 경우가 실제로 걸린 자리와, 표에 적은 자리가 같은가
    hit = {(k == "options_binding", v[1], v[2], v[3]) for x in re.findall(r"`([a-z0-9_]+)`", cell) for k, v in verdict[x].items() if not v[0]}
    if sec == "11":
        told, want = {relation.get(h[3]) for h in hit}, {int(x) for x in where.split(" · ")}
    else:
        told, want, at = {h[:3] for h in hit}, set(), None
        for one_place in where.split(" · "):
            m = re.fullmatch(r"(?:(옵션 )?(\d+) )?`([a-z_]+)`", one_place)
            at = (m[1] is not None, int(m[2])) if m[2] else at
            want.add((*at, m[3]))
    ok(told == want, f"우리가 찾아 더한 것 — {what}: 걸린 자리 {sorted(map(str, told))} · 적은 자리 {sorted(map(str, want))}")
ok(len(extra_rows) == 9 + 9 + 8 + 4 + 5 and [extra.count(x) for x in ("**한 번 커밋한 뒤, 보내기 전에 더 찾아 막은 것**", "**그 정정판을 새 검토자 셋이 다시 보고 더 찾아 막은 것**",
                                                                      "**거기서 더한 규칙만 새 검토자 둘이 좁게 한 번 더 보고, 우리도 다시 보며 막은 것**",
                                                                      "**그 고침만 새 검토자 하나가 마지막으로 보고, 우리도 다시 보며 막은 것**")] == [1, 1, 1, 1], f"우리가 찾아 더한 것의 줄 {len(extra_rows)}")
back = re.findall(r"(?m)^\| 거꾸로 — [^|]+ \| ([^|]+) \|", extra)
ok(len(back) == 6 and all(set(re.findall(r"`([a-z0-9_]+)`", x)) <= set(J.NORMAL) | set(J.FULL) for x in back), "거꾸로의 줄에 적은 정상 기록")
for no, cell in re.findall(r"(?m)^\| (\d+) \| [^|]+ \| (.+) \|$", new):       # '반례 = ' 와 '거부 = ' 에 적은 경우는 그 칸에 적힌 확인이나 관계에 걸린다 · '받는 꼴' 은 정상 기록이다
    for word, some in re.findall(r"(반례|거부|받는 꼴(?: 셋)?) = ((?:`[a-z0-9_]+`(?: · )?)+)", cell):
        for x in re.findall(r"`([a-z0-9_]+)`", some):
            if word.startswith("받는"):
                ok(x in J.NORMAL, f"(가) 의 {no} — 받는 꼴 {x}")
            else:
                ok(any(v[0] is False and (f"`{v[2]}`" in cell or v[3] and f"'{v[3]}'" in cell) for v in verdict[x].values()), f"(가) 의 {no} — {x} 가 걸리는 확인이 그 칸에 없다 {[v[1:4] for v in verdict[x].values() if not v[0]]}")
got = finding_ids(new)
ok(got == {"C": CM | {"CJ-B2"}, "A": {"CM-IF1", "CM-IF2", "CM-IF3", "CM-IF4", "CM-N1"}}, f"(가) 의 지적 {got}")
ok([int(x) for x in re.findall(r"^\| (\d+) \|", old, re.M)] == [3, 10, 15, 16, 17] and finding_ids(old) == {"C": {"CJ-B2"}, "A": {"CL-IF1"}}, f"(나) 의 다섯 줄 {finding_ids(old)}")
for no in (220, 225):
    ok([int(x) for x in re.findall(r"^\| (\d+) \|", section(ledger, no), re.M)] == list(range(1, 18)), f"원장 §{no} 의 표")
told_ids = {(who, x) for ln in section(ledger, 225).split("\n") if re.match(r"\| \d+ \|", ln) for who, cell in zip("CA", re.split(r"(?<!\\)\|", ln)[3:5]) for x in re.findall(r"C[JKLM]-[A-Z]+\d", cell)}
ok({(who, x) for who, v in got.items() for x in v} <= told_ids, f"원장 §225 에 없는 지적 {sorted({(who, x) for who, v in got.items() for x in v} - told_ids)}")
bar = re.search(r"^> (차단 = ㉠ .*)$", req, re.M)[1]
ok(bar in section(ledger, 227), "'차단' 의 뜻이 원장 §227 의 글과 다르다")
again = re.findall(r"(?m)^\| v\d \(§\d+\) (\d+) \| (\d+) — [^|]* \| (\d+)[^|]* \| (\d+|—)", section(ledger, 226))
ok(len(again) == 4 and [sum(int(r[i]) for r in again if r[i] != "—") for i in range(4)] == [28, 18, 9, 1]
   and "차단 28 을 이 뜻에 대 보면 18 은 그대로 차단이고, 9 는 조건으로 내려가며, 1 은 경계다 (원장 §226" in req, f"좁힌 뜻으로 다시 가른 수 {again}")
for no, want in ((221, ("AG1", "AG2", "AG3")), (227, ("AH1", "AH2", "AH3"))):
    ok(all(w in section(ledger, no) and w in req for w in want), f"결정 {want}")
SETS = {"W": (5, 177), "Y": (3, 181), "AE": (4, 212), "AF": (4, 216), "AG": (3, 221), "AH": (3, 227)}          # 결정의 묶음 — 마지막 번호와 원장의 절
for a, (last, no) in SETS.items():
    ok(re.search(rf"(?<![A-Z]){a}{last}(?!\d)", section(ledger, no)) is not None and re.search(rf"(?<![A-Z]){a}{last + 1}(?!\d)", section(ledger, no)) is None, f"원장 §{no} 의 {a} 는 {last} 까지가 아니다")
for a, lo, b, hi, no in re.findall(r"(?<![A-Z\d])([A-Z]{1,2})(\d+)–([A-Z]{1,2})(\d+)(?!\d)(?: \(§(\d+))?", req):
    if a in SETS:
        ok((lo, b, int(hi)) == ("1", a, SETS[a][0]) and no in ("", str(SETS[a][1])), f"결정의 묶음 {a}{lo}–{b}{hi}" + (f" (§{no})" if no else ""))
PY_HERE = {p.name for d in (HERE, V1, V2, BMS / "scripts", BMS / "tests", BMS / "evidence/reil_c4a_20261208", BMS.parent / "degradation-degeneracy" / "tools") for p in d.glob("*.py")}
PY_NEW = {"run_stage.py", "check_records.py", "test_reil_c4a_opts2.py"}                                        # 구현 단계에서 새로 지을 것
PY_OUT = {"framework.py", "main.py", "math.py", "models.py", "problem.py", "settings.py", "_cobyqa_py.py", "_minimize.py", "util_LFP.py"}          # COBYQA · SciPy 의 원문과, 열지 않는 util
told = set(re.findall(r"(?<![A-Za-z0-9_])([A-Za-z0-9_]+\.py)(?!\.txt)(?![A-Za-z0-9_])", req))
for name in sorted(told):
    ok(name in PY_HERE | PY_NEW | PY_OUT, f"요청서에 적힌 파일 {name} 이 근거 폴더에도 저장소에도 없다")
ok(PY_NEW | PY_OUT <= told and not PY_NEW & PY_HERE, f"새로 지을 파일과 밖의 파일 {sorted((PY_NEW | PY_OUT) - told)} · {sorted(PY_NEW & PY_HERE)}")
# 앞 회차의 지적은 v4 와 v3 의 표가 가리키는 자리로 닫혀 있다 — 거기 적힌 확인의 이름이 같은 번호에, 다른 이름과 절이 이 판의 어딘가에 있어야 한다
v4_one = REQ_V4.read_text(encoding="utf-8").split("**`phase_a.start_match`**")[1].split("**`phase_a.options_binding`**")[0]
for n, b in re.findall(r"^(\d+)\. (\*\*(?:.|\n)*?)(?=^\d+\. \*\*|\Z)", v4_one, re.M):
    lead = set()
    for run_ in re.findall(r"((?:`[a-z0-9_]+`(?: · )?)+) (?:—|는 여기서)", re.sub(r"(?<=[ (])\d+ `[a-z0-9_]+`", "", b)):
        lead |= set(re.findall(r"`([a-z0-9_]+)`", run_))
    lead -= {"checked"}                                  # 확인이 아니라 세는 칸의 이름
    ok(lead <= model["start_match", int(n)], f"v4 의 {n} 에 있던 확인이 그 번호에 없다 {sorted(lead - model['start_match', int(n)])}")
GONE = {"deadline_seen_by_the_workers"}                  # 이 판에서 뺀 정상 기록 — §6-1 에 까닭을 적었다
for older in (REQ_V4, BMS / "docs" / "REIL_COBYQA_OPTS_IMPL_REQUEST_v3_20261223.md"):
    old_closing = older.read_text(encoding="utf-8").split("## §11 ")[1].split("## §12 ")[0]
    for name in sorted(set(re.findall(r"`([a-z][a-z0-9_]{3,})`", old_closing)) - GONE):
        ok(f"`{name}`" in req or any(x.startswith(name + "_") for x in names) or name in {r[0] for r in refuse}, f"{older.name} 의 닫힘 대조표에 있던 이름 {name} 이 이 판에 없다")
    for sec in sorted(set(re.findall(r"§(\d+-\d+)", old_closing))):
        ok(f"\n### {sec}. " in req, f"{older.name} 의 닫힘 대조표에 있던 절 {sec} 이 이 판에 없다")
for name in sorted(set(re.findall(r"`([a-z][a-z0-9_]{3,})`", closing))):
    ok(re.search(rf"`{name}`", req.replace(closing, "")) is not None or any(x.startswith(name + "_") for x in names), f"닫힘 대조표의 이름 {name} 이 본문에 없다")
for name in set(re.findall(r"`([a-z][a-z0-9]*(?:_[a-z0-9]+){2,})`", closing)) - set(names) - set(J.NORMAL) - every:
    ok(name in {r[0] for r in refuse} or f"`{name}`" in req.replace(closing, ""), f"닫힘 대조표의 이름 {name} 이 모형에 없다")
for ad, n in (("AD1", 1), ("AD2", 1), ("AD3", 1), ("AD4", 0), ("AD5", 1)):
    ok(len(re.findall(rf"^\| `{ad}` \|", req, re.M)) == n, f"{ad} 의 행")
ok(re.findall(r"^\| (M\d) ", req, re.M) == [f"M{i}" for i in range(10)], "단계 M0–M9")
ok(re.findall(r"\(\*\*(?:기록 실행 )?(\d)\*\*\)", req) == [str(i) for i in range(1, 8)], "기록 실행 1–7")
q = req.split("## §13 ")[1]
ok(re.findall(r"^(\d+)\. ", q, re.M) == [str(i) for i in range(1, 9)], "§13 의 질문 여덟")

# 7 -------------------------------------------------------------------- 두 판의 차이
diff = "".join(difflib.unified_diff(REQ_V4.read_text(encoding="utf-8").splitlines(keepends=True), req.splitlines(keepends=True), REQ_V4.name, REQ.name, n=0))
if "--req" not in sys.argv:
    if "--write-diff" in sys.argv:
        (HERE / "REQUEST_v4_to_v5.diff").write_text(diff, encoding="utf-8")
    ok((HERE / "REQUEST_v4_to_v5.diff").read_text(encoding="utf-8") == diff, "REQUEST_v4_to_v5.diff 가 두 판의 차이와 다르다")
    print("v4 → v5: 빠진 줄", sum(x.startswith("-") and not x.startswith("---") for x in diff.split("\n")), "· 더한 줄", sum(x.startswith("+") and not x.startswith("+++") for x in diff.split("\n")))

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

# 9 -------------------------------------------------------------------- 모형에 글자로 옮겨 적은 것 = 원문 (원문은 글로만 읽는다)
HOLE = "\0"                                              # 값이 들어가는 자리


def constant(node, env):
    """모듈의 상수 하나의 값 — 글자 · 수 · 모음 · 앞에 나온 이름 · 곱셈과 거듭제곱 · 경로 잇기 · float() 만 안다."""
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Name):
        return env[node.id]
    if isinstance(node, (ast.Tuple, ast.List)):
        return tuple(constant(x, env) for x in node.elts)
    if isinstance(node, ast.Dict):
        return {constant(k, env): constant(v, env) for k, v in zip(node.keys, node.values)}
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "float":
        return float(constant(node.args[0], env))
    a, b = constant(node.left, env), constant(node.right, env)
    if isinstance(node.op, ast.Div):
        return (a + "/" + b).lstrip("/")
    return {ast.Mult: lambda: a * b, ast.Pow: lambda: a ** b, ast.Add: lambda: a + b}[type(node.op)]()


def constants(tree):
    env = {"BMS": "", "REPO": ""}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            to, v = node.targets[0], node.value
            pairs = zip(to.elts, v.elts) if isinstance(to, ast.Tuple) and isinstance(v, ast.Tuple) and len(to.elts) == len(v.elts) else [(to, v)]
            for name, x in pairs:
                if isinstance(name, ast.Name) and name.id not in ("BMS", "REPO"):
                    try:
                        env[name.id] = constant(x, env)
                    except (KeyError, AttributeError, TypeError):
                        pass                             # 상수가 아닌 것 (다른 모듈의 값 · 부른 결과)
    return env


def told_as(node, env):
    """글을 짓는 식 → 글 (값이 들어가는 자리는 HOLE). 이름이 모듈의 상수이면 그 값을 넣는다."""
    if isinstance(node, ast.Constant):
        return node.value if isinstance(node.value, str) else None
    if isinstance(node, ast.JoinedStr):
        out = ""
        for p in node.values:
            if isinstance(p, ast.Constant):
                out += p.value
            else:
                spec = "".join(q.value for q in p.format_spec.values if isinstance(q, ast.Constant)) if p.format_spec else ""
                known = isinstance(p.value, ast.Name) and isinstance(env.get(p.value.id), (str, int, float)) and p.conversion == -1
                out += format(env[p.value.id], spec) if known else HOLE
        return out
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        a, b = (told_as(x, env) if not (isinstance(x, ast.Name) and isinstance(env.get(x.id), str)) else env[x.id] for x in (node.left, node.right))
        return None if a is None and b is None else (HOLE if a is None else a) + (HOLE if b is None else b)
    return None


def texts_of(text, last=10 ** 9):
    """한 파일의 글 — [(줄, 글)]. 설명 글 (docstring) 과, 확인의 이름을 받는 need · Bad 의 앞 두 인자와, assert 의 말은 뺀다."""
    tree = ast.parse(text)
    env, out = constants(tree), []
    skip = {id(x.body[0].value) for x in ast.walk(tree) if isinstance(x, (ast.Module, ast.FunctionDef, ast.ClassDef)) and x.body and isinstance(x.body[0], ast.Expr)}
    for node in ast.walk(tree):
        away = node.args[:2] if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ("need", "Bad") else [node.msg] if isinstance(node, ast.Assert) and node.msg else []
        skip |= {id(q) for x in away for q in ast.walk(x)}
    for node in ast.walk(tree):
        got = told_as(node, env) if id(node) not in skip and isinstance(node, (ast.Constant, ast.JoinedStr, ast.BinOp)) else None
        if got is not None:
            skip |= {id(q) for q in ast.walk(node)}
            if re.search("[가-힣]", got) and node.lineno <= last:
                out.append((node.lineno, got))
    return out


SRC = {rel: (BMS / rel).read_text(encoding="utf-8") for rel in (MON, RUN, H, HB, LA, C5, P0)}
env = {rel: constants(ast.parse(text)) for rel, text in SRC.items()}
source = [t for text in SRC.values() for _, t in texts_of(text)]
loop_text, judge_text = ((HERE / f"{x}.py").read_text(encoding="utf-8") for x in ("loop_v5", "judge_model_v5"))
relations = {t for name, says, *_ in J.LOOP.RELATIONS for t in (name, says)}
OWN = relations | {J.LOOP.AS_IT_IS, "한 바퀴의 처음", "메모리 표본 뒤", "작업자가 봄", "뺌", "차례", "메모리 공백 ", "디스크 공백 ", "상자 파일", "볼 행 없음", HOLE + " 의 기대값", "fun 이 한 번도 불리지 않았다"}      # 우리가 붙인 이름 — 마지막 것은 2b 가 더하는 글이다
JOINED = {                                               # 원문이 여러 조각을 이어 만드는 글 → 그 조각들
    "단계 경계 — " + HOLE: ["단계 경계 — 측정 마감 ("], "StopRule_A 내부 예외 — " + HOLE + " (wave " + HOLE + ")": [env[RUN]["_RULE_ERROR_PREFIX"], " (wave " + HOLE + ")"],
    "비용 표본 형식 오류 — " + HOLE: [env[RUN]["_COST_FORMAT_HEAD"]],
    "단계 경계 — 남은 측정 시간 " + HOLE + " s ≤ 60 s — wave " + HOLE + " 를 시작하지 않는다 (D_meas " + HOLE + ")": [env[RUN]["REMAINING_REASON"], " s — wave " + HOLE + " 를 시작하지 않는다 (D_meas " + HOLE + ")"],
    "runner_a 사후 검사 — " + HOLE + " " + HOLE + " — " + HOLE + HOLE + " " + HOLE + " · wave " + HOLE + " 실패 " + HOLE + " 건": [env[RUN]["POST_PREFIX"], " · wave " + HOLE + " 실패 " + HOLE + " 건"]}
n_texts, seen_own = 0, set()
last = next(i for i, ln in enumerate(judge_text.split("\n"), 1) if ln.startswith("RUN_FILES = "))      # 그 아래는 기록을 짓는 쪽이고, 실행기의 글은 위의 함수와 loop_v5 로 짓는다
for name, text, end_ in (("loop_v5.py", loop_text, 10 ** 9), ("judge_model_v5.py", judge_text, last)):
    for ln, t in texts_of(text, end_):
        t = re.sub(r"\((?:\[0-9\.?\]\+|메모리\|디스크)\)", HOLE, t).replace("\\(", "(").replace("\\)", ")")      # 글을 읽는 쪽의 꼴 (정규식) 은 값의 자리를 HOLE 로
        n_texts += 1
        if t in OWN or t in JOINED:
            seen_own.add(t)
            ok(t in OWN or all(any(p in q for q in source) for p in JOINED[t]), f"{name}:{ln} 의 이어 붙인 글의 조각이 원문에 없다 — {t[:80]!r}")
        else:
            ok(any(re.search(".*".join(map(re.escape, t.split(".*"))), q, re.S) for q in source), f"{name}:{ln} 의 글이 원문에 없다 — {t[:120]!r}")
ok(seen_own == OWN | set(JOINED), f"모형에 없는 글을 예외로 두었다 {sorted(OWN | set(JOINED) - seen_own)[:3]}")
r, a_, e3 = env[RUN], env[LA], "evidence/reil_c4e1_20261106/run/"
for what, mine, theirs in (
        ("tick 의 칸 이름", tuple(J.LOOP.TICK_FIELDS), r["_TICK_FIELDS"]), ("규칙의 설명 글", J.LOOP.RULE_TEXT, r["_RULE_TEXT"]), ("소스 일곱의 차례", J.SOURCES, r["SOURCES_A_RELPATHS"]),
        ("launcher 의 소스 일곱", J.SOURCES, a_["SOURCES_A_RELPATHS"]), ("이름으로 적재되는 모듈", sorted(J.LEAVES), sorted(a_["LEAVES"])), ("목록 밖의 두 파일", J.EXTRA, a_["EXTRA_EXECUTED"]),
        ("승인", J.APPROVED, {"kind": r["APPROVAL_KIND"], "decision": r["APPROVAL_DECISION"], "scope": r["APPROVAL_SCOPE"]}), ("구현 기준", J.BASIS["path"], r["IMPL_REQUEST"]), ("원장", J.LEDGER, r["LEDGER"]),
        ("시간", J.TIMES, r["TIMES_S"]), ("한도", J.LIMITS, r["LIMITS_A"]), ("확인의 이름", J.CHECKS, r["_CHECK_NAMES"]), ("unit 의 한도", J.LIMIT_S, r["UNIT_LIMIT_S"]), ("남은 시간", J.REMAIN_S, r["MIN_REMAINING_S"]),
        ("기록의 차례", J.RECORD_ORDER, (r["STORE_A_NAME"], r["SUPERVISOR_NAME"], *r["RECORD_FILES_A"])), ("배열의 MANIFEST", J.PIN["arrays"], r["ARRAYS_MANIFEST_SHA256"]),
        ("점의 네 좌표", J.VARS, env[H]["VARS"]), ("경고의 여섯 칸", tuple(J.WARN), env[H]["WARN_FIELDS"]), ("P0 결과의 자리", J.INPUT_AT["P0_RESULT.json"], r["P0_RESULT"]),
        ("P0 결과의 sha256", J.INPUTS["P0_RESULT.json"], {"sha256": r["P0_RESULT_SHA256"]}), ("원자료", J.INPUTS["LFP_Data.xlsx"], {"sha256": env[P0]["SHA_XLSX"], "bytes": env[P0]["SIZE_XLSX"]}),
        ("util", J.INPUTS["util_LFP.py"], {"sha256": env[P0]["SHA_UTIL"], "bytes": r["UTIL_BYTES"]}), ("launcher 의 자료 둘", {k: J.INPUTS[k] for k in ("LFP_Data.xlsx", "util_LFP.py")}, a_["DATA_FILES"]),
        ("E3a 의 여덟", {k.removeprefix("E3A_"): v["sha256"] for k, v in J.INPUTS.items() if k.startswith("E3A_")}, r["E3A_RUN_FILES"]),
        ("E3a 의 자리", {k: v for k, v in J.INPUT_AT.items() if k.startswith("E3A_")}, {"E3A_" + k: r["E3A_RUN"] + "/" + k for k in r["E3A_RUN_FILES"]}),
        ("입력의 이름", set(J.INPUTS) | {"C6_MANIFEST.json", "ARRAYS_MANIFEST.json"}, set(r["INPUT_NAMES"]) | {r["E3A_PREFIX"] + k for k in r["E3A_RUN_FILES"]})):
    ok(mine == theirs, f"모형의 {what} 이 원문의 값과 다르다")
    n_texts += 1
argv = SRC[LA].split("def build_argv(")[1].split("\ndef ")[0].split('"""')[2]
ok(tuple(re.findall(r'"(--[a-z0-9-]+)"', argv)) == J.FLAGS, "launcher 가 자식에게 주는 인자 열넷의 차례")
ok(json.loads((BMS / "evidence/reil_c4a_20261208/run/HEADER.json").read_text(encoding="utf-8"))["record_files"] == list(J.RECORD_ORDER), "2026-12-08 의 HEADER 에 적힌 기록의 차례")
print("모형에 옮겨 적은 글과 값", n_texts, "가지를 원문과 견줌")

print("이 자리에 없어 바이트를 보지 못한 것", skipped or "없음")
print("확인", n_ok, "· 문제", len(bad))
for x in bad:
    print("문제:", x)
sys.exit(1 if bad else 0)
