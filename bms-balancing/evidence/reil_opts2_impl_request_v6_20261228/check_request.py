"""요청서 `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md` 의 인용 확인 — 표준 라이브러리만 · 읽기만 · 실행기와 시험 코드 import 0 · venv 0.

보는 것
  1. 요청서가 적은 sha256 · 크기 = 지금 파일의 바이트. 요청서에 나오는 모든 sha256 (64 자리와 앞 8 자리) 을 이 도구가 아는가
  2. 요청서가 적은 줄 번호에 그 내용이 실제로 있는가. 요청서에 나오는 모든 줄 번호가 확인 목록에 들어 있는가. 파일 이름을 붙인 줄 번호는 그 파일의 것으로 확인했는가.
     §4-11 의 관계 서른이 드는 줄은 따로 하나씩 본다. §4-12 의 줄은 `CHECKS_v6.json` 의 토막이 그 파일의 그 줄에 있는지로 본다
  3. 요청서의 숫자와 표 = 계산의 출력 (v1 의 design_calc · v2 의 design_calc_v2 · 이 폴더의 *.out.txt 와 JSON 넷). 읽는 일은 `numbers_v6.py` 가 하고,
     수가 든 글 조각 (`TEMPLATES_v6.json` — 요청서를 지을 때 함께 적은 것) 을 지금의 출력으로 다시 채워 요청서에 그대로 있는지 본다
  4. 판정기 규칙의 번호와 이름 = 모형 (judge_model_v6.py 가 정상 기록과 받지 말아야 할 기록에서 실제로 부르는 확인). 기록마다의 답 (받음 · 보류 · 거부) = 등록한 답.
     보류인 확인의 이름이 §4-7 · §4-12 · §9 의 6 나 에 적힌 것과 같은가
  5. 시험 표의 이름 수 · 매개변수 수 · 경우 이름의 수 · COBYQA 호출의 합 · 실행 목록의 합. 영역의 상자 시험에 글자로 적은 값 = 모형의 계산
  6. 닫힘 대조표 (원장 §231 의 20 줄 · 두 창의 지적 ID · 거기 적은 기록의 답과 걸리는 자리) · '차단' 의 뜻 = 원장 §232 의 글 · 1저자가 확정할 것 · 단계 표가 빠짐없는가
  7. REQUEST_v5_to_v6.diff = 두 판의 차이. v5 의 §4-7 에 있던 확인의 이름이 이 판에 남아 있는가
  8. (선택) COBYQA 원문의 sha256 과 줄 — `--cobyqa <scipy/_lib/cobyqa 폴더>` 를 줄 때만
  9. 모형에 글자로 옮겨 적은 것 (중지의 글 · 규칙의 설명 · 입력과 소스의 목록과 고정값) = 실행기 · 감시 모듈 · launcher 의 원문. 원문은 글로만 읽는다

부르는 법: python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v6_20261228/check_request.py [--cobyqa DIR] [--req 요청서 사본] [--write-diff]
--write-diff 는 REQUEST_v5_to_v6.diff 를 적는다. 없으면 커밋된 것과 같은지 본다."""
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
REQ = BMS / "docs" / "REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md"
REQ_V5 = BMS / "docs" / "REIL_COBYQA_OPTS_IMPL_REQUEST_v5_20261224.md"
V1 = BMS / "evidence" / "reil_opts2_impl_request_20261223"
V2 = BMS / "evidence" / "reil_opts2_impl_request_v2_20261223"
EV5 = BMS / "evidence" / "reil_opts2_impl_request_v5_20261224"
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


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


N = load("numbers_v6")                                   # 계산의 출력을 읽는 도구 — 모형 (J) · 칸 표의 도구 (FT) · 사본 표의 도구 (C) 도 여기서 읽는다
C, J, FT = N.C, N.J, N.FT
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
    ("docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v5_20261224.md", None, "e4dac2af9c7d8cc7b24ab462d0e3968060f20adb7a1fb382d0496cf3b02ba917"),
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
told_tools = [N.md5ish(x) for x in N.TOOLS]                # 이 판의 도구와 표 열 — 요청서 §2 에 적은 크기와 sha256 이 지금의 바이트와 같은가
for name, x in zip(N.TOOLS, told_tools):
    ok(f"`{name}` {x}" in req, f"요청서 §2 의 {name} 이 지금의 바이트와 다르다 — {x}")
known = [w for _, _, w in PINS + OPTIONAL + [UTIL]] + NEW_BYTES + [w for _, w in COBYQA] + [x.split("`")[1] for x in told_tools]
sizes = {f"{n:,}" for _, n, _ in PINS + OPTIONAL + [UTIL] if n} | {x.split(" B ")[0] for x in told_tools} | {"50,694", "55,095", "198", "204"}    # 뒤의 넷 = models.py (선택 8) · AE3 의 셋 (아래 3)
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
    (C5, 470, 473, r"^        if ev\[\"structural\"\]:(?s:.*)구조 오류: (?s:.*)^            break$"), (C5, 522, 526, r"^    if reason is not None:\n        stop\.set\(\)(?s:.*)p\.terminate\(\)$"),
    (C6, 243, 246, r"봉인 쪽에만 있는 파일도 대조 대상(?s:.*)^        names = sorted\((?s:.*)filecmp\.cmp"),
    (C5, 478, 481, r"p\.exitcode is not None and w not in ev\[\"worker_end\"\](?s:.*)비정상 종료 \(exitcode \{p\.exitcode\}\) — 종료 메시지 없음"),
    (E3A, 427, 443, r"^def identity\("), (E3A, 431, 431, r"c5\.env_identity\)\(venv=venv, sealed=seal\)"),
    (H, 74, 74, r"^OPTIONS = dict\(c5\.OPTIONS\)"), (H, 74, 75, r"^DRY_OPTIONS = dict\(c5\.DRY_OPTIONS\)"), (H, 751, 751, r"^_ROW_KEYS = "),
    (H, 807, 807, r"^def _run_local\("), (H, 820, 833, r"acc\[\"row\"\] = row\n(?s:.*)def fun\(x\):\n\s+count\[\"n\"\] \+= 1(?s:.*)row\[\"options_received\"\] = "),
    (H, 881, 881, r"^def run_local\("), (H, 886, 893, r"^    try:\n        prob = make_problem\(task, ctx\)(?s:.*)    except BaseException as e:(?s:.*)raise mon\.Structural\(info, partial=_partial\(acc, info\)\) from None$"), (H, 1144, 1144, r"e3a\.identity\("), (HB, 1422, 1422, r"e3a\.identity\("),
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
    (MON, 193, 193, r"^def _states\("), (MON, 205, 205, r"\"interrupt_reason\": reason\}$"), (MON, 210, 211, r"\"state\": \"NOT_STARTED\"(?s:.*)reason or \"작업자가 끝난 뒤 남은 작업\"\}"), (MON, 288, 288, r"구조 오류: \{s\.get\('type'\)\}(?s:.*)\[:400\]"),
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
    (H, 823, 846, r"^    def fun\(x\):$|^    def fun\(x\):\n(?s:.*)err = info"), (H, 823, 831, r"^    def fun\(x\):\n +count\[\"n\"\] \+= 1\n(?s:.*)v = _evaluate\((?s:.*)if not math\.isfinite\(v\):\n +count\[\"nonfinite\"\] \+= 1\n +return v$"), (H, 837, 873, r"res = minimize\(fun(?s:.*)notify\(\"returned\""), (H, 856, 873, r"if box\.unknown_option:(?s:.*)notify\(\"returned\""),
    (H, 1026, 1083, r"^class _WarnBox:(?s:.*)warnings_n_truncated"),
    (H, 467, 480, r"^def jv_jd\((?s:.*)np\.sqrt(?s:.*)^def rho\((?s:.*)return max\("), (H, 474, 480, r"^def rho\((?s:.*)return float\(\"nan\"\)(?s:.*)return max\("), (H, 807, 878, r"^def _run_local\((?s:.*)^    return row$"),
    (H, 836, 848, r"with warnings\.catch_warnings\(\)(?s:.*)res = minimize\(fun(?s:.*)row\.update\(n_eval="), (H, 856, 859, r"if box\.unknown_option:(?s:.*)raise mon\.Structural"), (H, 875, 875, r"row\.update\(_assess\("),
    (H, 998, 1008, r"comp = r\[\"row\"\], r\[\"region\"\], r\[\"components\"\](?s:.*)comp\[o\] < m(?s:.*)hat\[\"final\"\]"), (H, 1018, 1018, r"^WARN_UNKNOWN_OPTION = \"Unknown solver options\""),
    (HB, 941, 972, r"^def _read_cell_region\((?s:.*)rho_list = "), (LA, 764, 775, r"p\.wait\(timeout=timeout\)(?s:.*)rec\[\"timed_out\"\] = True(?s:.*)rec\[\"wait_s\"\]"),
    (LA, 1104, 1104, r"timeout = max\(0\.0, t_l0 \+ child_wait_s - clock\(\)\)"), (LA, 1143, 1143, r"child_maxrss_kib=resource\.getrusage\("), (RUN, 306, 306, r"^def _stderr_bytes\(\)"),
    (RUN, 703, 703, r"same_request = \(Path\(bms\) / rel\)\.resolve\(\) == Path\(request\)\.resolve\(\)"), (RUN, 833, 833, r"^        self\._n_calls \+= 1$"),
    (RUN, 834, 845, r"^        try:\n            return self\._tick\(snap\)\n        except Exception as e:(?s:.*)\n            return reason$"), (RUN, 836, 845, r"^        except Exception as e:(?s:.*)self\._errors\.append\(reason\)(?s:.*)self\._ticks\.append(?s:.*)\n            return reason$"),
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
    # v6 에서 더 적은 줄
    (RUN, 1316, 1318, r"^        rule_errs = \[e for r in self\._rules(?s:.*)problems\.append\(f\"StopRule_A 내부 예외 "), (RUN, 1538, 1538, r"records\.get\(\"file_set_ok\"\) is True and records\.get\(\"record_state\"\) == \"COMPLETE\""),
    (RUN, 1660, 1688, r"^def _binding_problems_a\((?s:.*)float 비트 동일(?s:.*)^    return probs$"), (RUN, 1760, 1760, r"probs = _binding_problems_a\(loaded, p0_doc\)$"),
    (RUN, 1548, 1581, r"^def handoff_a\((?s:.*)^    for u in run_units:(?s:.*)why\.append\(\"P4 (?s:.*)\"WITHIN_900\"(?s:.*)^    return \{\"units\": sorted\(units\), \"excluded\": excluded\}$"),
    (MON, 385, 394, r"write_bytes\(data\)\n            back = (?s:.*)쓰기 실패: (?s:.*)다시 읽은 바이트가 다르다"), (C5, 264, 264, r"\"미확인\" if seg\.size == 0 else "),
    (MON, 113, 144, r"^def output_bytes\(roots\) -> int:(?s:.*)^def disk_sample\(roots, free_path\)(?s:.*)return output_bytes\(roots\), (?s:.*)^def rss_bytes\(pids\) -> int:(?s:.*)except FileNotFoundError:\n            continue(?s:.*)^    return tot$"),
    (RUN, 172, 181, r"^def _finite\(v\) -> bool:(?s:.*)return math\.isfinite\(v\)\n    except Exception:(?s:.*)return False$"), (RUN, 942, 951, r"^def _resources\(samples, p6\)(?s:.*)nv = \[d\[0\] for d in pairs if _finite\(d\[0\]\)\](?s:.*)max\(nv\) if nv else None"),
    (H, 672, 676, r"^    local = not isinstance\(exc, c5\.STRUCTURAL\) and \(\n(?s:.*)\"kind\": \"local\" if local else \"structural\"(?s:.*)\"type\": type\(exc\)\.__name__(?s:.*)\"traceback\": \["),
    (H, 468, 471, r"^    f = util\.objective_fun\((?s:.*)return float\(np\.sqrt\(f\[1\]\)\), float\(np\.sqrt\(f\[3\]\)\)$"),
    (RUN, 699, 701, r"rel = er\[\"path\"\](?s:.*)is_absolute\(\) or \"\.\.\" in PurePosixPath\(rel\)\.parts:(?s:.*)raise C4AStop"),
    (LA, 579, 582, r"else:\n        rel = er\.get\(\"path\"\)(?s:.*)is_absolute\(\) or \"\.\.\" in PurePosixPath\(rel\)\.parts:(?s:.*)probs\.append\("), (LA, 585, 585, r"same = \(Path\(bms\) / rel\)\.resolve\(\) == Path\(request\)\.resolve\(\)$"),
    (H, 824, 825, r"^    def fun\(x\):\n        count\[\"n\"\] \+= 1$"),
    (LA, 94, 113, r"\"meta_path\": \[name\(f\) for f in sys\.meta_path\](?s:.*)for f in sys\.meta_path:(?s:.*)return name\(f\), s(?s:.*)desc\(\*find\("), (JU, 716, 723, r"^    failed = \[i\[(?s:.*)res\[\"verdict\"\] = \"MATCH\" if not failed else \"STOP\"(?s:.*)return 0 if res\[\"verdict\"\] == \"MATCH\" else 1$"),
    (MON, 270, 271, r"^            except Exception:(?s:.*)return False$"), (MON, 296, 296, r"^            drain\(\)$"), (MON, 345, 345, r"^        stop\.set\(\)$"),
    (RUN, 199, 203, r"^def _n3\(v\)(?s:.*)except Exception:(?s:.*)return f\"<\{type\(v\)\.__name__\}>\"$"), (RUN, 318, 321, r"j = h\.cost_sample_judgment\(row\)(?s:.*)except Exception as e:(?s:.*)판정 함수 예외 "),
    (RUN, 1251, 1251, r"^        except Exception as e:.*재측정 실패도 용량 확인 실패$"), (RUN, 1500, 1500, r"^    except Exception as e:.*예외를 올리지 않는다"), (RUN, 1835, 1835, r"^    except Exception as e:.*끝 식별 실패도 기록한다"),
    (RUN, 833, 845, r"^        self\._n_calls \+= 1\n        try:(?s:.*)_RULE_ERROR_PREFIX(?s:.*)except Exception:(?s:.*)self\._ticks\.append(?s:.*)return reason$"),
    (RUN, 1563, 1568, r"chk = hb\.phase_a_complete\(phase_a\[u\], u, arrays\)(?s:.*)완료 대조 예외 (?s:.*)미완 — phase_a_complete false: "), (RUN, 1895, 1895, r"^    ho_pre = handoff_a\("), (RUN, 1925, 1925, r"^    ho = handoff_a\("),
    (LA, 1146, 1149, r"^    except Exception as e:(?s:.*)meta_write_failed(?s:.*)return 4$"),
] + [(TC, n, n, r"-I(?!.*-B)") for n in (38, 44, 179, 197, 256, 275, 541, 599, 643, 729)]
REL_LINES = [                                            # §4-11 의 관계 서른이 드는 줄 (관계의 차례)
    (MON, 281, 343, r"while reason is None:(?s:.*)rss_w\.observe(?s:.*)apply_rule\((?s:.*)disk_w\.observe(?s:.*)t_stop = clock\(\)"), (MON, 319, 335, r"if ta - last_disk_try >= disk_every:(?s:.*)disk_w\.observe(?s:.*)break"),
    (MON, 302, 341, r"tb = clock\(\)(?s:.*)rss_w\.observe(?s:.*)apply_rule\((?s:.*)disk_w\.observe(?s:.*)정상 종료 직전"), (MON, 290, 290, r"if clock\(\) >= deadline_abs:"), (MON, 311, 311, r"clock\(\) >= deadline_abs:"), (MON, 330, 330, r"clock\(\) >= deadline_abs:"),
    (RUN, 853, 871, r"done = snap\.get(?s:.*)excluded_solver_error(?s:.*)n_rem = sum\(1 for t in planned if t not in done\)"), (RUN, 59, 59, r"^COST_MIN_SAMPLES = 8 "),
    (RUN, 872, 876, r"len\(eligible\) >= COST_MIN_SAMPLES(?s:.*)proj = now \+ \(n_rem \* self\.maxfev \* c_med\) / self\.n_workers"),
    (RUN, 864, 888, r"\"format\"(?s:.*)\"cost\"(?s:.*)\"unit\"(?s:.*)return reason"), (MON, 315, 318, r"apply_rule\((?s:.*)break"), (MON, 257, 262, r"def handle\(msg\):(?s:.*)\"done\""),
    (RUN, 853, 863, r"done = snap\.get(?s:.*)fmt\.append"), (RUN, 329, 333, r"^def _same_raw\(a, b\)(?s:.*)except Exception:(?s:.*)return False$"), (RUN, 784, 792, r"def _judge\((?s:.*)_same_raw\(hit\[0\], raw\)(?s:.*)_judgment\("), (MON, 200, 201, r"if tid in ev\[\"done\"\]:(?s:.*)COMPLETED"), (RUN, 855, 875, r"eligible\.append(?s:.*)c_med = cs\[len\(cs\) // 2\]"),
    (RUN, 794, 829, r"def _unit_tick\((?s:.*)self\._closed\[u\] = now(?s:.*)first_reason = text"), (MON, 273, 274, r"for w in range\(n_workers\)"), (MON, 165, 173, r"\"worker_start\"(?s:.*)\"start\", tid"),
    (MON, 166, 186, r"for task in tasks:(?s:.*)\"done\", tid"), (MON, 166, 187, r"for task in tasks:(?s:.*)\"worker_end\""), (MON, 169, 171, r"if clock\(\) >= deadline_abs:(?s:.*)\"next_task\": task\[\"task_id\"\](?s:.*)break"),
    (MON, 182, 190, r"\"structural\", tid(?s:.*)\"worker_end\"(?s:.*)\"origin\": \"worker\""), (MON, 224, 234, r"\"origin\": \"ours\", \"stage\": \"stop_rule\""), (MON, 264, 272, r"def drain\((?s:.*)except queue\.Empty:(?s:.*)return False"),
    (MON, 353, 367, r"p\.kill\(\)(?s:.*)alive_after = sum\((?s:.*)\"exitcodes\""), (MON, 204, 204, r"n_eval_observed"), (MON, 336, 342, r"== n_workers:(?s:.*)drain\(\)(?s:.*)break"),
    (MON, 275, 281, r"전에 시작하지 못했다(?s:.*)while reason is None:"), (MON, 162, 190, r"^def worker_loop\((?s:.*)for task in tasks:(?s:.*)\"origin\": \"worker\""), (MON, 281, 300, r"handle\(q\.get\(timeout=tick\)\)(?s:.*)drain\(\)(?s:.*)비정상 종료 "),
    (H, 873, 873, r"^        notify\(\"returned\", \{"),
    (MON, 344, 364, r"if reason is not None:(?s:.*)limits\[\"grace\"\](?s:.*)p\.kill\(\)(?s:.*)p\.join\(5\)(?s:.*)p\.join\(limits\[\"grace\"\]\)(?s:.*)drain\(0\.1\)(?s:.*)alive_after = "),
    (MON, 187, 187, r"^        q\.put\(\(\"worker_end\", wid, "), (MON, 360, 360, r"^    drained_ok = drain\(0\.1\)$"), (MON, 367, 367, r"\"exitcodes\": \{w: p\.exitcode"),
    (MON, 357, 367, r"^    else:(?s:.*)p\.join\(limits\[\"grace\"\]\)(?s:.*)\"exitcodes\": \{w: p\.exitcode"), (MON, 281, 285, r"while reason is None:(?s:.*)handle\(q\.get\(timeout=tick\)\)(?s:.*)except queue\.Empty"),
    (MON, 314, 316, r"reason = fresh\((?s:.*)rule_snapshot\(tasks, ev, shared_prog, clock\(\) - t0, t0\)"), (RUN, 794, 825, r"def _unit_tick\((?s:.*)in_progress(?s:.*)미완 (?s:.*)unobserved"),
    (MON, 281, 289, r"handle\(q\.get\(timeout=tick\)\)(?s:.*)if ev\[\"structural\"\]:(?s:.*)구조 오류: (?s:.*)break"), (MON, 264, 301, r"def drain\((?s:.*)while reason is None:(?s:.*)비정상 종료 (?s:.*)continue"), (MON, 343, 343, r"^    t_stop = clock\(\)$"),
    (MON, 166, 167, r"^        for task in tasks:\n            if stop\.is_set\(\):$"), (MON, 336, 345, r"== n_workers:(?s:.*)drain\(\)(?s:.*)t_stop = clock\(\)(?s:.*)stop\.set\(\)$"),
    (MON, 257, 285, r"def handle\(msg\):(?s:.*)def drain\((?s:.*)while reason is None:(?s:.*)handle\(q\.get\(timeout=tick\)\)(?s:.*)except queue\.Empty"),
]
CQ_LINES = [("main.py", 1441, 1475, r"^def _build_result\((?s:.*)x, fun, maxcv = pb\.best_eval\(penalty\)(?s:.*)result\.x = pb\.build_x\(x\)(?s:.*)result\.nfev = pb\.n_eval(?s:.*)result\.nit = n_iter$"),
            ("problem.py", 819, 873, r"# Add the point to the filter if it is not dominated by any point\.(?s:.*)fun_val < fun_filter or maxcv_val < maxcv_filter(?s:.*)self\._x_filter\.pop\(k\)"),
            ("problem.py", 1213, 1215, r"# functions at the initial guess\.\n        if len\(self\._fun_filter\) == 0:\n            self\(self\.x0\)$"),
            ("../../optimize/_minimize.py", 1113, 1117, r"np\.broadcast_to(?s:.*)except Exception as e:(?s:.*)raise ValueError\(msg\) from e$"),
            ("problem.py", 1192, 1296, r"^    def best_eval\(self, penalty\):(?s:.*)self\.bounds\.project\(x_filter\["), ("settings.py", 75, 75, r"Options\.FILTER_SIZE\.value: sys\.maxsize,$"),
            ("problem.py", 736, 751, r"self\._scaling_factor = 0\.5 \* (?s:.*)self\._linear\.a_ub @ np\.diag\(self\._scaling_factor\)"),
            ("main.py", 1441, 1449, r"^def _build_result\((?s:.*)penalty\)(?s:.*)success and maxcv <= options\[Options\.FEASIBILITY_TOL\]"), ("main.py", 1467, 1467, r"LINALG_ERROR: \"A linear algebra error occurred\""),
            ("main.py", 1471, 1471, r"result\.x = pb\.build_x\(x\)$"), ("main.py", 515, 524, r"if verbose:(?s:.*)Initial trust-region radius(?s:.*)Final trust-region radius(?s:.*)print\(\)$"),
            ("main.py", 567, 576, r"except np\.linalg\.LinAlgError:(?s:.*)_build_result\((?s:.*)ExitStatus\.LINALG_ERROR"), ("main.py", 650, 650, r"fun_val, cub_val, ceq_val = _eval\($"),
            ("main.py", 683, 683, r"pb\.type == \"nonlinearly constrained\"$"), ("main.py", 840, 840, r"fun_val, cub_val, ceq_val = _eval\(pb, framework, step, options\)$"), ("settings.py", 79, 79, r"Options\.NPT\.value: lambda n: 2 \* n \+ 1"),
            ("framework.py", 1081, 1112, r"def enhance_resolution\(self, options\)(?s:.*)DECREASE_RADIUS_FACTOR\] \* self\._radius(?s:.*)self\.resolution"),
            ("models.py", 33, 91, r"max_radius = 0\.5 \* np\.min\((?s:.*)for k in range\(1, options\[Options\.NPT\]\)(?s:.*)self\._lhs_cache = None$"), ("models.py", 655, 677, r"self\._interpolation = Interpolation\((?s:.*)for k in range\(options\[Options\.NPT\]\):(?s:.*)raise MaxEvalError(?s:.*)= pb\(\n"),
            ("problem.py", 806, 806, r"x_full = self\.build_x\(x\)$"), ("problem.py", 1130, 1148, r"def build_x\(self, x\)(?s:.*)return self\._orig_bounds\.project\(x_full\)$"), ("problem.py", 1146, 1148, r"x \* self\._scaling_factor(?s:.*)self\._orig_bounds\.project\(x_full\)$"),
            ("main.py", 1426, 1427, r"if pb\.n_eval >= options\[Options\.MAX_EVAL\]:\n        raise MaxEvalError"),
            ("main.py", 1451, 1468, r"RADIUS_SUCCESS: \"The lower bound for the trust-region \"(?s:.*)MAX_EVAL_WARNING(?s:.*)MAX_ITER_WARNING(?s:.*)linear algebra"),
            ("main.py", 525, 576, r"^    try:\n        framework = TrustRegion\(pb, options, constants\)(?s:.*)except np\.linalg\.LinAlgError:(?s:.*)ExitStatus\.LINALG_ERROR(?s:.*)\)$"), ("problem.py", 736, 737, r"self\._scaling_factor = 0\.5 \* (?s:.*)self\._scaling_shift = 0\.5 \* "),
            ("main.py", 983, 988, r"options\[Options\.RHOBEG\] < options\[Options\.RHOEND\]"),
            ("problem.py", 689, 701, r"tol = get_arrays_tol\(bounds\.xl, bounds\.xu\)"),
            ("utils/math.py", 28, 33, r"return 10\.0 \* EPS \* max\(size, 1\.0\) \* weight"),
            ("problem.py", 703, 710, r"self\._x0 = self\._bounds\.project\("),
            ("problem.py", 728, 760, r"self\._x0 = \(self\._x0 - self\._scaling_shift\) / self\._scaling_factor"),
            ("models.py", 33, 43, r"max_radius = 0\.5 \* np\.min\("), ("models.py", 45, 67, r"self\._x_base = np\.copy\(pb\.x0\)"),
            ("models.py", 45, 67, r"close_xu_idx"), ("problem.py", 1144, 1150, r"\(x \* self\._scaling_factor")]
PY_QUEUE = ("/usr/lib/python3.11/multiprocessing/queues.py", "c6a5e3d6918de807074142eb4257746093ca78ffd897d828d559b7ea711c71a8", 95, 96, r"^            self\._buffer\.append\(obj\)\n            self\._notempty\.notify\(\)$")      # 2026-12-08 실행에 쓴 파이썬 3.11 의 표준 라이브러리 — 저장소 밖이라 그 파일이 같은 바이트로 있을 때만 본다
cache = {}
if Path(PY_QUEUE[0]).is_file() and sha(Path(PY_QUEUE[0]).read_bytes()) == PY_QUEUE[1]:
    ok(re.search(PY_QUEUE[4], "\n".join(Path(PY_QUEUE[0]).read_text(encoding="utf-8").split("\n")[PY_QUEUE[2] - 1:PY_QUEUE[3]]), re.M) is not None, "파이썬의 큐의 두 줄")
else:
    skipped.append("파이썬 3.11 의 " + PY_QUEUE[0].split("python3.11/")[1])
for rel, a, b, rx in LINES + REL_LINES:
    ls = cache.setdefault(rel, (BMS / rel).read_text(encoding="utf-8").split("\n"))
    ok(re.search(rx, "\n".join(ls[a - 1:b or a]), re.M) is not None, f"줄 인용 {rel}:{a}–{b} 에 /{rx}/ 가 없다: {ls[a - 1][:90]!r}")
have = {(a, b) for _, a, b, _ in LINES + REL_LINES} | {(a, b) for _, a, b, _ in CQ_LINES} | {PY_QUEUE[2:4]}
by_check = req[req.index("\n### 4-12. "):req.index("\n## §5 ")]      # 확인마다의 근거 줄 — 아래에서 CHECKS_v6.json 의 토막으로 본다
rest = req.replace(by_check, "\n")
cites = [(int(a), None if dash and not b else int(b or a))
         for a, dash, b in re.findall(r"(?<=[ `(·yt]):(\d{1,4})(?:(–):?(\d{2,4})?)?", rest)]
for c in sorted(set(cites), key=str):
    ok(c in have, f"요청서의 줄 번호 :{c[0]}–{c[1]} 를 확인하지 않았다")
for c in sorted({(a, b) for _, a, b, _ in LINES} | {(a, b) for _, a, b, _ in CQ_LINES}, key=str):          # 관계의 줄 (REL_LINES) 은 3 에서 §4-11 의 표와 따로 맞춘다
    ok(c in cites, f"확인 목록의 :{c[0]}–{c[1]} 이 요청서에 없다")
of_file = {(rel.split("/")[-1], a, b) for rel, a, b, _ in LINES + REL_LINES + CQ_LINES} | {("queues.py", *PY_QUEUE[2:4])}
ok(PY_QUEUE[2:4] in cites, "파이썬의 큐의 줄이 요청서에 없다")
named = {(f, int(a), int(b or a)) for f, a, b in re.findall(r"\b([a-z0-9_]+\.py):(\d{1,4})(?:–:?(\d{1,4}))?", rest)}
for c in sorted(named):
    ok(c in of_file, f"요청서의 {c[0]}:{c[1]}–{c[2]} 를 그 파일의 줄로 확인하지 않았다")
print("파일 이름을 붙인 줄 번호", len(named), "가지")
print("줄 번호", len(set(cites)), "가지 · 확인 목록", len(have), "가지")
table = json.loads((HERE / "CHECKS_v6.json").read_text(encoding="utf-8"))      # §4-12 — 근거로 적은 토막이 그 파일의 그 줄에 있는가 (COBYQA 의 것은 원문이 있을 때만)
REPO, CQ_DIR = BMS.parent, Path(sys.argv[sys.argv.index("--cobyqa") + 1]) if "--cobyqa" in sys.argv else None
n_lines, away = 0, 0
for row in table["rows"]:
    for one_line in row["lines"]:
        if "at" not in one_line or not re.fullmatch(r"[a-z0-9]+:\d+(?:–\d+)?", one_line["at"]):
            ok(re.search(r"§\d", one_line.get("at", "")) is not None, f"§4-12 의 근거 {row['check']} {row['where']} — 줄도 절도 아니다 {one_line}")
            continue
        f, a, b = re.fullmatch(r"([a-z0-9]+):(\d+)(?:–(\d+))?", one_line["at"]).groups()
        path = table["files"][f]
        if path.startswith("scipy/"):
            if CQ_DIR is None:
                away += 1
                continue
            where = CQ_DIR.parents[1] / path.removeprefix("scipy/")
        else:
            where = REPO / path
        ls = cache.setdefault(str(where), where.read_text(encoding="utf-8").split("\n"))
        ok(one_line["text"] in "\n".join(ls[int(a) - 1:int(b or a)]), f"§4-12 의 근거 {row['check']} {row['where']} — {one_line['at']} 에 {one_line['text'][:80]!r} 가 없다")
        ok(f"`{one_line['at']}`" in by_check, f"§4-12 의 근거 줄 {one_line['at']} 이 요청서의 표에 없다")
        n_lines += 1
print("§4-12 의 근거 토막", n_lines, "· 원문이 없어 못 본 것 (--cobyqa)", away)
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
NUM = N.numbers()
# 파일의 크기가 아닌 바이트 수 — 끝의 크기 · 한 덩어리와 그 안의 경로가 아닌 몫 · 경로가 더 긴 환경의 덩어리 · 행과 무관한 글 · 스스로 비정상으로 끝난 작업자의 글 · 한 덩어리의 위쪽 끝 · 감시 파일 둘 (그보다 1 B 긴 글을 넣은 정상 기록이 하나 있다) · launcher 가 쟀을 때 더 있던 것 · 경고의 글을 자르는 자리 · 폴더 시험에서 일부러 늘리는 파일 둘 (봐주는 것보다 커야 한다)
later = re.findall(r"저장소 상태 글 ([\d,]+) B 를 더한 것 True", (HERE / "replay_v6.out.txt").read_text(encoding="utf-8"))
key_at = re.findall(r"(?m)^WARN_KEY_BYTES = (\d+)$", (BMS / H).read_text(encoding="utf-8"))
longer = re.findall(r"`(?:stderr|state_text)_longer` — [^/]*? 뒤에 ([\d,]+) B →", req)
ok(len(later) == len(key_at) == 1 and len(longer) == 2 and all(int(x.replace(",", "")) > J.LOOP.OTHER_WORDS for x in longer), f"바이트 수의 근거 {later} · {key_at} · {longer}")
ok(set(counted) == {NUM["끝의크기"], NUM["덩어리"], NUM["덩어리나머지"], NUM["긴덩어리"], f"{J.LOOP.OTHER_WORDS:,}", f"{J.LOOP.OTHER_WORDS + 1:,}", f"{J.LOOP.WATCH_BYTES:,}", f"{J.LOOP.LOST_WORDS:,}", f"{J.LOOP.LAST_WORDS:,}", f"{J.LOOP.BLOCK_MOST:,}", *later, *key_at, *longer}, f"근거를 모르는 바이트 수 — 적힌 것 {sorted(set(counted))}")
funcs, all_names, _ = N.new_tests(req)
NUM.update(함수=str(funcs), 새이름=str(all_names), 전체이름=str(352 + all_names + 44 + 20), RED이름=str(240 + all_names))
rel_rows = re.findall(r"(?m)^\| (\d+) \| ([^|]+) \| [^|]+ \| (거부|\*\*보류\*\* — [^|]+) \| ((?:MON|RUN):[^|]+) \|$", req.split("### 4-11.")[1].split("\n### 4-12.")[0])
rel_table = {n: src for n, _, _, src in rel_rows}
ok([int(n) for n, *_ in rel_rows] == list(range(1, 31)) and len(J.LOOP.RELATIONS) == 30, f"§4-11 의 관계 {len(rel_rows)}")
ok([name for _, name, _, _ in rel_rows] == [r[0] for r in J.LOOP.RELATIONS], "§4-11 의 관계의 이름과 차례")
ok([(a == "거부") for _, _, a, _ in rel_rows] == [r[0] not in J.LOOP.HELD for r in J.LOOP.RELATIONS] == [True] * 22 + [False] * 8, "§4-11 의 관계의 답 — 거부 22 · 보류 8")
ok(all(a.removeprefix("**보류** — ") == J.LOOP.HELD[name] for _, name, a, _ in rel_rows if a != "거부"), "§4-11 의 보류의 까닭 = 모형의 글")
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
TEMPLATES = json.loads((HERE / "TEMPLATES_v6.json").read_text(encoding="utf-8"))
told = set()
for x in TEMPLATES:
    told |= set(re.findall(r"⟦([^⟧]+)⟧", x))
    ok(N.fill(x, NUM) in req, f"계산에서 온 수가 요청서에 없다 — {N.fill(x, NUM)[:160]}")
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
used, refuse = set(), J.EVERY
verdict, valid = {}, {}


def judged(job):
    """기록 하나를 지어 판정한다 (네 프로세스로 나눠 한다) → 답 · 쓴 확인 · 유효한 실행인가 (정상 기록만)."""
    seen = set()
    if type(job) is str:
        rec = J.NORMAL[job]()
        return J.judge(rec, used=seen), seen, rec["END_RECORD"]["validity"]["valid"] is True and rec["RUN_A"]["validity"]["valid"] is True
    return J.judge(*J.build(J.EVERY[job]), used=seen), seen, None


for x, (got, seen, good) in zip(J.NORMAL, J.pooled(judged, list(J.NORMAL))):
    ok(J.holds(J.wanted_of(x), got), f"모형이 정상 기록 {x} 에 등록한 답을 내지 않는다")
    used |= seen
    valid[x] = good
for x, (got, seen, _) in zip(refuse, J.pooled(judged, list(range(len(refuse))))):
    verdict[x[0]] = got
    ok(J.holds(x[1], got), f"모형의 받지 말아야 할 기록 {x[0]}")
    used |= seen
answer = {name: "거부" if any(v[5] == "거부" for v in got.values()) else "보류" if any(v[5] == "보류" for v in got.values()) else "받음" for name, got in verdict.items()}
ok(set(answer.values()) == {"거부", "보류"} and [sum(a == w for a in answer.values()) for w in ("거부", "보류")] == [int(NUM["경우거부"]), int(NUM["경우보류"])], "받지 말아야 할 기록의 답의 수")
met = {v[3] for got in verdict.values() for v in got.values() if v[5] == "거부" and v[2] == "loop_relation"} | {w for got in verdict.values() for v in got.values() for _, name, w in v[6] if name == "loop_relation"}
ok(met == {r[0] for r in J.LOOP.RELATIONS}, f"어긋난 기록이 하나도 없는 관계 {sorted({r[0] for r in J.LOOP.RELATIONS} - met)}")
ok(len(used) == int(NUM["확인"].replace(",", "")) and len(refuse) == int(NUM["경우"].replace(",", "")), f"모형이 나눈 확인 {len(used)} · 받지 말아야 할 기록 {len(refuse)}")
model = {}
for item, n, name, _ in used:
    model.setdefault((item, n), set()).add(name)
every = {x for v in model.values() for x in v}
part = req.split("### 4-7.")[1].split("### 4-8.")[0]
one_, two_ = part.split("**`phase_a.start_match`**")[1].split("**`phase_a.options_binding`**")
items = {int(n): b for n, b in re.findall(r"^(\d+)\. (\*\*(?:.|\n)*?)(?=^\d+\. \*\*|\Z)", one_, re.M)}
ok(sorted(items) == sorted(n for i, n in model if i == "start_match") == list(range(1, 15)) and "아래 열넷을 본다" in one_ and "'(보류)' 라고 적지 않은 것은 어긋나면 모두 거부다" in one_, f"시작점 항목의 번호 {sorted(items)}")
for n, b in items.items():
    lead = set()
    b = re.sub(r"(?<=[ (])\d+ `[a-z0-9_]+`", "", b)       # '5 `row_form`' 처럼 다른 번호를 가리키는 말
    for run_ in re.findall(r"((?:`[a-z0-9_]+`(?: · )?)+) (?:\(보류\) )?(?:—|는 여기서)", b):
        lead |= set(re.findall(r"`([a-z0-9_]+)`", run_)) & every
    if n == 7:                                           # 부분 기록에 쓰는 6 의 확인 — 앞에 partial_ 을 붙인다고 적었다
        extra = {"partial_" + x for x in model["start_match", 6] if x.startswith(("start_", "first_", "no_call_", "eval_")) and x != "no_call_termination"}
        ok("이름은 앞에 `partial_` 을 붙인다" in b and extra <= model["start_match", 7], "7 의 partial_ 이름")
        lead |= extra
    ok(lead == model["start_match", n], f"§4-7 의 {n}: 요청서에만 {sorted(lead - model['start_match', n])} · 모형에만 {sorted(model['start_match', n] - lead)}")
lines = {int(n): set(re.findall(r"`([a-z0-9_]+)`", b)) for n, b in re.findall(r"^\| (\d) \| ([^|]+) \|", two_, re.M)}
ok(lines == {n: v for (i, n), v in model.items() if i == "options_binding"}, f"옵션 항목 {lines}")
called = re.search(r"^  - 이름과 차례의 정본은 근거 폴더의 `judge_model_v6\.py` 의 (.*)$", part, re.M)
for x in re.findall(r"`([a-z0-9_]+)`", called[1]):
    ok(callable(getattr(J, x, None)), f"모형에 함수 {x} 가 없다")
ok("정확히 28 이름" in part and "정확히 15 이름 (부른 줄에만 있는 13 을 뺀 것)" in part and [len(J.LINE_KEYS | J.CALLED_KEYS), len(J.LINE_KEYS), len(J.CALLED_KEYS)] == [28, 15, 13],
   "감시 줄의 칸 이름 28 · 15")
ok(len(J.FINISHED) == 48, "완료 행의 칸 이름 48")
# 보류인 확인 — §4-7 에서 그 이름을 적은 글에 '(보류)' 가 있고, 거꾸로도 그런가
ok(len(J.HOLD) == int(NUM["확인보류"]) == 42 and part.count("보류인 확인 42 의 이름 · 자리 · 까닭") == 2, f"보류인 확인 {len(J.HOLD)}")
where_held = {n: {name for i, m, name, w in used if i == "start_match" and m == n and (name, w) in J.HOLD} for n in items}
for n, b in items.items():
    ok(bool(where_held[n]) == ("보류" in b), f"§4-7 의 {n} — 보류인 확인 {sorted(where_held[n])} 과 글이 맞지 않는다")
    ok(all(f"`{x.removeprefix('partial_') if x == 'partial_no_call_error' else x}`" in b for x in where_held[n]), f"§4-7 의 {n} — 보류인 확인의 이름 {sorted(where_held[n])}")
ok(not any((name, w) in J.HOLD for i, _, name, w in used if i == "options_binding"), "옵션 항목의 보류")
told_held = {tuple(x) for x in re.findall(r"(?m)^\| 시작점 (\d+) \| `([a-z_]+)` \| [^|]+ \| \*\*보류\*\* \|", by_check)}
ok(told_held == {(str(n), name) for n, v in where_held.items() for name in v}, f"§4-12 의 보류 {sorted(told_held ^ {(str(n), name) for n, v in where_held.items() for name in v})}")
rare = re.findall(r"(?m)^   - ([①-⑳]) (.*)$", req.split("\n## §9 ")[1].split("\n## §10 ")[0].split("   **나. ")[1])      # 보류가 되는 자리 열넷 — 저마다 번호를 적었고 (23 – 30 은 관계의 번호라 13 이다), 다 모으면 보류인 확인이 있는 번호와 같다
told_no = {13 if int(x) > 14 else int(x) for _, b in rare[:13] for x in re.findall(r"(?<![\d`])\d+", re.search(r"\((?:§4-11 의 )?(\d+(?: `[a-z_]+`)?(?: [·–] \d+(?: `[a-z_]+`)?)*)\)", b)[1])} if len(rare) == 14 else set()
hush = re.sub(r"\([^()]*\)", "", rare[11][1].split("우리가 찾은 것은 아홉이다 — ")[-1].split(". 어느 것이든 ")[0]).split(" · ") if len(rare) == 14 else []
ok(len(hush) == 9 and all(w.strip() for w in hush) and "우리가 찾은 것은 아홉이다 — " in rare[11][1] and req.count("그럴 수 있는 자리를 아홉 찾았다.") == req.count("이어 간 실행 (자리 아홉) |") == req.count("⑫ 에 적은 아홉 자리 밖에서") == 1,
   f"메모리 부족 예외가 삼켜지거나 바뀌는 자리 — §9 의 6 나 ⑫ 에 하나씩 적은 것 {len(hush)}")
ok(told_no == {n for n, v in where_held.items() if v} and "`unreadable`" in rare[-1][1], f"§9 의 6 나 에 적은 번호 {sorted(told_no)} · 보류인 확인이 있는 번호 {sorted(n for n, v in where_held.items() if v)}")
NUMBER = {6: "여섯", 7: "일곱", 8: "여덟", 16: "열여섯"}                                   # 글자로 적은 판정기의 수
ok(f"**{NUMBER[J.SAME_ENDS]} 이상이면 (보류) 다**" in items[7] and f"한 점에 모인 행을 {NUMBER[J.SAME_ENDS - 1]}이 될 때까지 더해도 받는다" in req and f"뿐이고, {NUMBER[J.SAME_ENDS]}부터 보류한다" in req
   and f"같은 점에서 끝난 행을 세는 {NUMBER[J.SAME_ENDS]})" in part, "시작점이 다른데 같은 점에서 끝난 행을 세는 수")
ok(f"한꺼번에 적히는 {NUMBER[len(J.FAILED)]} 칸" in part and f"실행기는 {NUMBER[len(J.FAILED)]} 칸을 한꺼번에 채우므로" in items[7], "오류를 받은 뒤 한꺼번에 적는 칸의 수")
ours = re.search(r"우리 파일 다섯 \(((?:`[a-z0-9_]+\.py`(?: · )?)+) —", items[6])
ok(ours is not None and tuple(re.findall(r"`([a-z0-9_]+\.py)`", ours[1])) == J.OUR_FILES and f"파일 이름 {NUMBER[len(J.OUR_FILES) + 1]} (우리 파일 다섯" in part, "난 곳을 가르는 파일의 이름")
ok(len(J.PARTS) == 15 and len(J.READS["options_binding"][1]) == 9 and "시작점 항목은 열다섯과 `mat` 을 모두 읽는다. 옵션 항목은 `mat` 과 여덟" in part, "두 항목이 읽는 기록")
eight = re.search(r"옵션 항목은 `mat` 과 여덟 \(([^()]*)\)", part)[1]
ok(set(re.findall(r"`(\w+)`", eight)) == set(J.READS["options_binding"][1]) - {"mat"}, f"옵션 항목이 읽는 여덟 {eight}")
places = {k: len(v["자리"]) for k, v in json.loads((HERE / "FACTS_v6.json").read_text(encoding="utf-8"))["고정한 사실"].items()}
ok(places["봉인 MANIFEST 의 sha256"] - 5 == 16 and "적힌 나머지 16 자리" in part, f"봉인 sha256 이 적힌 자리 {places['봉인 MANIFEST 의 sha256']}")
ok(places["배열 MANIFEST 의 sha256"] == 12 and "배열 MANIFEST 의 sha256 이 적힌 12 자리" in part, f"배열 sha256 이 적힌 자리 {places['배열 MANIFEST 의 sha256']}")


def names_in(cell):
    return re.findall(r"`([a-z0-9_]+)`", re.sub(r"\([^()]*\)", "", cell))


normal = list(J.NORMAL)
bullets = re.findall(r"^- (.*?):(?: |(?=\n))(.*(?:\n  - .*)*)$", req.split(f"**정상 기록 {len(normal)}** (`accepts`)")[1].split("**판정기 시험의 바탕 폴더.**")[0], re.M)
heads = ("일곱", "나머지 열", "열셋", "스물일곱", "열여덟", "둘", f"**받음 {NUM['더한받음']}**", f"**보류 {NUM['더한보류']}**")
bullets = [(h, b) for h, b in bullets if any(w in h for w in heads)]
listed_ = [[y for x in b.split("\n") for y in names_in(re.sub(r"^  - [^:]+: ", "", re.split(r"`\. |\)\. (?=v4 의 `)", x)[0] + "`"))] for _, b in bullets]      # 목록이 끝난 뒤의 설명에 나오는 이름은 세지 않는다
ok(J.LOOP.BLOCK_MOST == 8 << 10 and f"{J.LOOP.BLOCK_MOST:,} (8 KiB)" in req and len(re.findall(r"(?<!\d)8 KiB", req)) == 2, "한 덩어리의 위쪽 끝")
ok([len(x) for x in listed_] == [7, 10, 13, 27, 18, 2, int(NUM["더한받음"]), int(NUM["더한보류"])] and len(bullets) == 8 and all(w in h for (h, _), w in zip(bullets, heads)), f"정상 기록의 묶음 {[len(x) for x in listed_]}")
ok(listed_[0] == normal[:7] == list(J.FOLDER_ACCEPT) and sorted(sum(listed_, [])) == sorted(normal), f"정상 기록의 이름 {sorted(set(normal) ^ set(sum(listed_, [])))}")
marked = {x for _, b in bullets for x in re.findall(r"`([a-z0-9_]+)` \(보류\)", b)} | set(listed_[7])
ok(marked == set(J.WAITS), f"정상인데 보류인 것 — 글에만 {sorted(marked - set(J.WAITS))} · 모형에만 {sorted(set(J.WAITS) - marked)}")
in_a_stop = {x for x, want in J.WAITS.items() if (9, "rule_record", J.IN_A_STOP) in want}
told_stop = [set(names_in(re.sub(r"^  - [^:]+: ", "", x))) for x in bullets[7][1].split("\n") if x.startswith(("  - 멈춘 wave 의 unit: ", "  - 멈춘 까닭마다, "))]
ok(len(told_stop) == 2 and all(told_stop) and set().union(*told_stop) <= in_a_stop, f"멈춘 wave 의 unit 때문에 보류라고 적은 정상 기록 {sorted(set().union(*told_stop) - in_a_stop)}")
row = [x for x in req.split("\n") if x.startswith("| 도중에 멈춘 wave 의 unit |")]      # §11 의 표 — 정상인데 이것에 걸리는 것 전부 (거기 적은 것과 §6-1 의 두 줄)
in_row = set(names_in(row[0].partition("정상인데 보류 =")[2])) if len(row) == 1 else set()
ok(in_row and in_row.isdisjoint(set().union(*told_stop) - {"worker_held_by_one_task_until_a_stop", "notice_held_back_after_a_rest"}) and in_row | set().union(*told_stop) == in_a_stop,
   f"멈춘 wave 의 unit 에 걸리는 정상 기록 — 표에 없는 것 {sorted(in_a_stop - set().union(*told_stop) - in_row)}")
some = re.search(rf"\n\*\*이 판에서 더한 정상 기록은 {NUM['더한정상']} 이다\.\*\* {NUM['더한받음']} [은는] 받음이다 — ((?:[^.()]|\([^()]*\))+)\.", req)
ok(some is not None and len(re.split(r" · |, 그리고 ", re.sub(r"\([^()]*\)", "", some[1]))) == int(NUM["더한받음"]), "더한 정상 가운데 받음의 목록")
itself = json.loads((HERE / "FACTS_v6.json").read_text(encoding="utf-8"))["그대로 두어도 걸리는 보류"]
some = re.search(r" 사실 (\S+)은 바탕 기록이 그대로 두어도 보류다\. (.+?) 거기서는 그 보류만 걸린 기록을 '받은 것' 으로 세어", req)
ok(some is not None and some[1] == {3: "셋", 4: "넷", 5: "다섯"}.get(len(itself)) and set(re.findall(r"'([^']+)' (?:와|는|도) ", some[2])) == set(itself), "그대로 두어도 보류인 사실의 목록")
ok(some is not None and req.count("그대로 두어도 보류인 사실 ") == req.count(f"그대로 두어도 보류인 사실 {some[1]} (§4-10 의 (가))") == 1, "그대로 두어도 보류인 사실의 수 (§6-1)")
v5_normal = set(re.findall(r"^  ([a-z0-9_]+): start_match 참", (EV5 / "judge_model_v5.out.txt").read_text(encoding="utf-8").split("\nB. ")[0], re.M))
ok(len(v5_normal) == int(NUM["옛정상"]) and v5_normal == set(sum(listed_[:6], [])), f"v5 의 정상 기록 {len(v5_normal)} — 이 판에 없는 것 {sorted(v5_normal - set(normal))}")
ok(len(set(listed_[6] + listed_[7]) - v5_normal) == int(NUM["더한정상"]), "이 판에서 더한 정상 기록")
for x in normal:
    ok(valid[x] is not (x.startswith("invalid_") or x == "waves_zero"), f"정상 기록 {x} 의 유효 여부와 이름")
ok(all(x.startswith("invalid_") for x in listed_[4]) and not any(x.startswith("invalid_") for i in (0, 1, 2, 3, 5, 6) for x in listed_[i]), "유효하지 않은 정상 기록의 묶음")
full = {r["task_id"]: r for r in J.FULL["full_complete"]()["ROWS_A"]["rows"] if r["task_id"] in (256, 5632)}
wrong = J.predict(full[256]["x0"], *J.box_of("A0"))
text = next(ln for ln in req.split("\n") if ln.startswith("| `test_f8_the_judge_uses_each_regions_own_box` |"))
ok([full[k]["unit"] for k in (256, 5632)] == ["J_V|A2|0", "rho|A0|0"] and [full[k]["run_id"] for k in (256, 5632)] == [0, 0]
   and f"`x_base` = {full[256]['x_base']} · `start_projected` = {full[256]['start_projected']} 인 행을 받고" in text
   and f"({wrong['x_base']} · {wrong['start_projected']}) 은 6 `start_value` 로 거부한다" in text
   and f"`x_base` = {full[5632]['x_base']} · {full[5632]['start_projected']} 를 받는다" in text, "test_f8 에 글자로 적은 값")

ok([int(NUM["폴더시작점"]), int(NUM["폴더옵션"])] == [25, 15], "폴더 경우의 두 표의 줄 수")
CASES = (HERE / "cases_v6.out.txt").read_text(encoding="utf-8")
ok(re.findall(r"기록만으로 정해지는 항목 (\d+) — 폴더로 보는 정상 7 과 받지 않는 것 40 에서 모두 참", CASES) == ["23"] and "기록만으로 정해지는 23 이 폴더로 보는 정상 7 과 받지 않아야 하는 것 40 에서 모두 참이다" in req, "현행 판정기의 항목 23")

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
ok(re.search(rf"함수는 {len(names)}, 시험 이름 \(매개변수마다\) 은 모두 {ids} (?:이)?다", req) is not None and [str(len(names)), str(ids)] == [NUM["함수"], NUM["새이름"]], "시험 함수와 이름의 수")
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
three = re.search(r"^- `test_t05_judge_direct_cases` — `accepts` \(정상 기록 (\d+)\) · `refuses` \(받지 않아야 하는 경우 (\d+)\) · `unreadable` \((\d+)\)\.$", req, re.M)
ok(three is not None and list(three.groups()) == [NUM["정상"], NUM["작은경우"], NUM["깨짐"]], "바로 부르는 시험의 세 경우")
some = re.search(r"^- `test_f8_the_judge_refuses_full_size_records` — `a2` \((\d+)\) · `later` \((\d+)\) · `a1` \((\d+)\)\.$", req, re.M)
ok(some is not None and list(some.groups()) == [NUM["밖행에이"], NUM["밖행마다"], "4"] and int(NUM["밖행에이"]) + int(NUM["밖행마다"]) + 4 == int(NUM["밖행"]) == len(J.WIDE_REFUSE), "전체 크기의 완료 행의 세 묶음")
ok(f"`rows_that_came_back_in_rare_ways` (처음 아홉 점에서 드물지만 나올 수 있는 결과를 돌려받은 행 {N.WORDS[sum(len(change) for *_, change in J.RARE_RETURNS)]} — " in req, "드물게 돌아온 행의 수")
some = re.search(r"^- `test_t05_judge_on_a_longer_table` — `accepts` \((\d+)\) · `refuses` \((\d+)\) · `fields` \(([\d,]+)\)\.$", req, re.M)
ok(some is not None and list(some.groups()) == [NUM["이은정상"], NUM["이은경우"], NUM["이은칸기록"]], "이은 표의 세 묶음")
cases["test_t05_judge_direct_cases"] = 3
ok(f"`valid` — 유효한 실행 {NUM['유효기록']} / `invalid` — 유효하지 않은 실행 {NUM['무효기록']} (`waves_zero` 와 이름이 `invalid_` 로 시작하는 것)." in row_of["test_t05_synthetic_records_match_the_runner"][2], "정상 기록을 실행기와 견주는 시험의 두 경우")
cases["test_t05_synthetic_records_match_the_runner"] = 2
for name, body in re.findall(r"^- `(test_[a-z0-9_]+)` — ((?:받아들임|거부|보류) \d+: .*)$", req, re.M):
    for word, n, lst in re.findall(r"(받아들임|거부|보류) (\d+): (.*?)(?= / (?:거부|보류) \d+: |\. `|\.$)", re.sub(r"\([^()]*\)", "", body)):
        got = re.findall(r"`([a-z0-9_]+)`", lst)
        ok(len(got) == int(n) == len(set(got)), f"{name} {word}: 적은 수 {n} · 이름 {len(got)} (서로 다른 {len(set(got))})")
        cases[name] = cases.get(name, 0) + len(got)
for r in rows:
    if "경우" in r[1]:
        ok(cases.get(r[0]) == n_params(r[1]), f"{r[0]}: 표의 경우 {r[1]} · 이름을 적은 경우 {cases.get(r[0])}")
ok(all(x in row_of and "경우" in row_of[x][1] for x in cases), "표에 없는 시험의 경우 이름")
timed = {x: n_params(row_of[x][1]) for x in ("test_t05_judge_direct_cases", "test_t05_judge_on_a_longer_table", "test_t05_judge_one_field_changes", "test_t05_judge_partial_changes", "test_t05_judge_copied_values",
                                             "test_f8_the_judge_accepts_full_size_records", "test_f8_the_judge_refuses_full_size_records")}
ok(sum(timed.values()) == int(NUM["시간이름"]) == 32, f"시간을 잰 시험 이름 {timed}")
# 폴더로 보는 두 시험의 표 — 줄마다의 경우 · 답 = 모형
for name, item in (("test_t05_judge_start_match_refuses", "start_match"), ("test_t06_judge_options_binding_refuses", "options_binding")):
    body = req.split(f"\n`{name}` (")[1].split("\n\n")[1]
    got = [(a, b) for a, b in re.findall(r"(?m)^\| ([^|]*(?:\\\|[^|]*)*) \| `([a-z0-9_]+)`", body)]
    ok(len(got) == cases[name], f"{name} 의 표의 줄 {len(got)}")
    for cell, x in got:
        v = verdict[x][item]
        hits = [v[1:4]] if v[5] == "거부" else list(v[6])
        ok(all(f"{n} `{c}`" in cell for n, c, _ in hits) and ("보류" in cell) is (v[5] == "보류"), f"{name} 의 표 — {x}: 적은 것 {cell!r} · 모형 {v[5]} {hits}")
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
        for tag, cid in re.findall(r"\[([AC])\]|`(C[JKLMN]-[A-Z]+\d)`", ln):
            who = tag or who
            if cid and who:
                seen[who].add(cid)
    return seen


def section(text, no):
    return text.split(f"\n## §{no} ")[1].split(f"\n## §{no + 1} ")[0]


ledger = (BMS / "docs/REIL_PREREQUISITES_STATUS_20261004.md").read_text(encoding="utf-8")
closing = req.split("## §11 ")[1].split("## §12 ")[0]
new, old = closing.split("**(가) v5 회신의 지적**")[1].split("**(다)")[0].split("**(나) 그 앞 회차의 지적**")
new, extra = new.split("**이 판을 쓰며 §231 의 글과 달라진 것 열하나**")
rows_ = re.findall(r"(?m)^\| (\d+) \| ([^|]+) \| ([^|]+) \| (.+) \|$", new)
ok([int(r[0]) for r in rows_] == list(range(1, 21)), f"닫힘 대조표 (가) 의 줄 {len(rows_)}")
got = finding_ids("\n".join(r[1] for r in rows_))
source = [ln for ln in section(ledger, 231).split("\n") if re.match(r"\| \d+ \|", ln)]
ok([int(re.match(r"\| (\d+) \|", ln)[1]) for ln in source] == list(range(1, 21)), f"원장 §231 의 표 {len(source)}")
CN = {"C": {f"CN-B{i}" for i in range(1, 7)} | {"CN-IF1", "CN-IF2", "CN-N1"}, "A": {f"CN-B{i}" for i in range(1, 4)} | {f"CN-IF{i}" for i in range(1, 5)} | {"CN-N1", "CN-N2"}}
ok(got == CN, f"(가) 의 지적 {got}")
for (no, what, _, _), ln in zip(rows_, source):          # 줄마다의 지적 ID 가 원장의 같은 줄에 있는가
    ids = set(re.findall(r"CN-[A-Z]+\d", what))
    ok(ids <= set(re.findall(r"CN-[A-Z]+\d", ln)), f"(가) 의 {no} — 원장의 그 줄에 없는 지적 {sorted(ids - set(re.findall(r'CN-[A-Z]+[0-9]', ln)))}")
held_of = {x: J.WAITS[x] for x in J.WAITS}
for no, _, _, cell in rows_:                             # '보류 = ' · '거부 = ' 에 적은 기록은 그 답이고 그 칸에 적힌 확인이나 관계에 걸린다 · '받음 = ' 과 '정상인데 보류 = ' 는 정상 기록이다
    for word, some in re.findall(r"(정상인데 보류|보류|거부|받음) = ((?:`[a-z0-9_]+`(?: · )?)+)", cell):
        for x in re.findall(r"`([a-z0-9_]+)`", some):
            if word in ("정상인데 보류", "받음"):
                ok(x in J.NORMAL and (x in J.WAITS) is (word != "받음"), f"(가) 의 {no} — {word} {x}")
                hits = J.WAITS.get(x, ())
            else:
                ok(x in verdict and answer[x] == word, f"(가) 의 {no} — {word} {x} 의 답은 {answer.get(x)}")
                hits = [h for v in verdict[x].values() for h in ([v[1:4]] if v[5] == "거부" else v[6])]
            named_ = [h for h in hits if f"`{h[1]}`" in cell or h[2] and f"'{h[2]}'" in cell or h[1] == "loop_relation" and f"의 {[r[0] for r in J.LOOP.RELATIONS].index(h[2]) + 1}" in cell
                      or h[1].startswith("partial_") or h[1] == "row_type"]
            ok(word == "받음" or named_, f"(가) 의 {no} — {x} 가 걸리는 확인이 그 칸에 없다 {hits}")
ok(len(re.findall(r"(?m)^\| (?!무엇|---)[^|]+ \| [^|]+ \| [^|]+ \|$", extra)) == 11, "§231 의 글과 달라진 것 열하나")
ok(f"**{int(NUM['옛경우보류'])}**" in extra and int(NUM["옛경우보류"]) == 43 + 13 == 43 + NUM["늘어난보류글"].count(" · `") + 1, "보류로 바뀌는 등록 경우의 수")
ok(f"경우 {NUM['옛경우']} 가운데 {NUM['옛경우보류']} 은 이제 보류다" in old, "(나) 의 답")
bar = re.search(r"^> (차단 = ㉠ .*)$", req, re.M)[1]
ok(bar in section(ledger, 232) and bar in section(ledger, 231), "'차단' 의 뜻이 원장 §232 의 글과 다르다")
said = re.search(r"이 글로 다시 가르면 (v5 의 차단 아홉 가운데 차단으로 남는 것은 .+? 은 한계.+?\) 은 조건이 된다)", req)          # 한 줄 안의 문장 (§13)
WORD = {2: "둘", 5: "다섯"}
SORTED = [{"C": {"CN-B2", "CN-B6"}, "A": set()}, {"C": {"CN-B1", "CN-B3"}, "A": set()}, {"C": {"CN-B4", "CN-B5"}, "A": {"CN-B1", "CN-B2", "CN-B3"}}]
sorts = [finding_ids(some) for some in re.findall(r"\((\[[CA]\][^()]*)\)", said[1])] if said else []
theirs = section(ledger, 232)
ok(sorts == SORTED, f"다시 가른 지적 {sorts}")
for some in SORTED:                                      # 원장의 같은 문장에도 같은 묶음이 있다
    told_ = " · ".join(f"[{who}] " + " · ".join(f"`{x}`" for x in sorted(ids)) for who, ids in some.items() if ids)
    ok(told_ in theirs, f"원장 §232 에 없는 묶음 {told_}")
ok(sum(len(v) for g in SORTED for v in g.values()) == 9 and said is not None
   and re.findall(r"(\S+) \(\[C\]", said[1]) == [WORD[sum(map(len, g.values()))] for g in SORTED], "다시 가른 수의 글자")
ok(re.findall(r"차단으로 남는 것은 (\S+?)(?: |이)", req) == ["둘", "둘"], f"차단으로 남는 수 {re.findall(r'차단으로 남는 것은 (.{1,4})', req)}")
# 확인의 이름은 제 번호 뒤에만 온다 — '7 `twin_rows`' 처럼 번호와 이름을 붙여 적은 모든 자리
place_of = {(n, name) for (_, n), some in model.items() for name in some}
for no, some in re.findall(r"(?<![\d–.-])(\d{1,2}) ((?:`[a-z0-9_]+`(?: · | |))+)", req):
    for x in re.findall(r"`([a-z0-9_]+)`", some):
        if x in every:
            ok((int(no), x) in place_of, f"{no} `{x}` — 그 번호의 확인이 아니다")
# 우리가 고른 폭의 전부 (§4-10 의 끝 4 · §4-11 의 표) = 모형의 상수
L = J.LOOP
rare = "열여섯" if L.PIPE_NOTICES == 16 else L.PIPE_NOTICES
reap = [f"{L.GRACE + L.LAST_DRAIN:g} s", f"{L.GRACE + L.KILL_WAIT + L.LAST_DRAIN:g} s"]
for said_ in (f"통지가 갇히는 {L.WIDTH:g} s · 작업 사이에 쉬는 {L.SOON:g} s · 작업자를 띄우는 {L.WIDTH:g} s (시작을 알린 적이 없으면 갇힌 {L.WIDTH:g} s 를 더해 {2 * L.WIDTH:g} s) · 마지막 표본에서 멈출 때까지 {L.AFTER_LAST:g} s · 1 s 를 다 기다린 바퀴로 세는 {L.LONGEST_WAIT:g} s · "
              f"관이 찼을 수 있는 통지 {rare} · 작업자들을 거두는 {reap[0]} 와 {reap[1]} (",
              f"900 s 의 바로 아래 {J.NEAR_S:g} s · launcher 가 더 기다리는 {J.LEFT_OVER_S:g} s · 마지막 반환에서 마지막 쓰기까지 {J.LEFT_OVER_S:g} s · ",
              f"launcher 가 잰 메모리의 {J.LEFT_OVER_B >> 20} MiB. 산출의 크기: 행과 무관한 글 {L.OTHER_WORDS:,} B (스스로 비정상으로 끝난 작업자가 있으면 {L.LAST_WORDS:,} B) · 글 한 덩어리의 위쪽 끝 {L.BLOCK_MOST:,} B · "
              f"바깥 단계 실행기의 감시 파일 ({L.WATCH_EVERY:,.0f} s 마다 {L.WATCH_BYTES} B). 행끼리: 같은 점에서 끝난 행 {N.WORDS[J.SAME_ENDS - 1]}까지."):
    ok(said_ in req, f"고른 폭의 목록 — {said_[:40]}")
chosen = re.findall(r"(?m)^  \| ((?:[\d.]+ s|열여섯)(?: · [\d.]+ s)?) \|", req.split("  | 고른 수 | 어디에 |")[1].split("\n\n")[0])
ok(chosen == [f"{L.WIDTH:g} s", f"{L.SOON:g} s", f"{L.AFTER_LAST:g} s", f"{L.LONGEST_WAIT:g} s", rare, f"{reap[1]} · {reap[0]}"], f"고른 폭의 표 {chosen}")
# '달라진 것' 의 표에 적은 기록도 그 답이다
for word, some in re.findall(r"(정상인데 보류|보류|거부|받음) = ((?:`[a-z0-9_]+`(?: · )?)+)", extra):
    for x in re.findall(r"`([a-z0-9_]+)`", some):
        ok(x in J.NORMAL and (x in J.WAITS) is (word != "받음") if word in ("정상인데 보류", "받음") else answer.get(x) == word, f"달라진 것의 표 — {word} {x}")
for no, want in ((221, ("AG1", "AG2", "AG3")), (227, ("AH1", "AH2", "AH3")), (232, ("AI1", "AI2", "AI3")), (233, ("AJ1", "AJ2"))):
    ok(all(w in section(ledger, no) and w in req for w in want), f"결정 {want}")
SETS = {"W": (5, 177), "Y": (3, 181), "AE": (4, 212), "AF": (4, 216), "AG": (3, 221), "AH": (3, 227), "AI": (3, 232), "AJ": (2, 233)}          # 결정의 묶음 — 마지막 번호와 원장의 절
for a, (last, no) in SETS.items():
    ok(re.search(rf"(?<![A-Z]){a}{last}(?!\d)", section(ledger, no)) is not None and re.search(rf"(?<![A-Z]){a}{last + 1}(?!\d)", section(ledger, no)) is None, f"원장 §{no} 의 {a} 는 {last} 까지가 아니다")
for a, lo, b, hi, no in re.findall(r"(?<![A-Z\d])([A-Z]{1,2})(\d+)–([A-Z]{1,2})(\d+)(?!\d)(?: \(§(\d+))?", req):
    if a in SETS:
        ok((lo, b, int(hi)) == ("1", a, SETS[a][0]) and no in ("", str(SETS[a][1])), f"결정의 묶음 {a}{lo}–{b}{hi}" + (f" (§{no})" if no else ""))
PY_HERE = {p.name for d in (HERE, V1, V2, EV5, BMS / "scripts", BMS / "tests", BMS / "evidence/reil_c4a_20261208", BMS / "evidence/reil_opts2_impl_v5_review_check_20261224", BMS.parent / "degradation-degeneracy" / "tools") for p in d.glob("*.py")}
PY_NEW = {"run_stage.py", "check_records.py", "test_reil_c4a_opts2.py"}                                        # 구현 단계에서 새로 지을 것
PY_OUT = {"framework.py", "main.py", "math.py", "models.py", "problem.py", "settings.py", "_cobyqa_py.py", "_minimize.py", "queues.py", "util_LFP.py"}          # COBYQA · SciPy · 파이썬의 원문과, 열지 않는 util
told = set(re.findall(r"(?<![A-Za-z0-9_])([A-Za-z0-9_]+\.py)(?!\.txt)(?![A-Za-z0-9_])", req))
tools = {p.name for p in HERE.glob("*.py")} - {"check_request.py", "numbers_v6.py"}
ok("의 계산 도구 열둘이다" in req and len(tools) == 12 and tools <= told, f"계산 도구 {len(tools)} — 요청서에 없는 이름 {sorted(tools - told)}")
for name in sorted(told):
    ok(name in PY_HERE | PY_NEW | PY_OUT, f"요청서에 적힌 파일 {name} 이 근거 폴더에도 저장소에도 없다")
ok(PY_NEW | PY_OUT <= told and not PY_NEW & PY_HERE, f"새로 지을 파일과 밖의 파일 {sorted((PY_NEW | PY_OUT) - told)} · {sorted(PY_NEW & PY_HERE)}")
# 앞 회차의 지적은 v5 의 표가 가리키는 자리로 닫혀 있다 — v5 의 §4-7 에 적힌 확인의 이름이 이 판의 같은 번호에, v5 의 표에 있던 이름과 절이 이 판이나 모형에 있어야 한다
v5_text = REQ_V5.read_text(encoding="utf-8")
v5_one = v5_text.split("**`phase_a.start_match`**")[1].split("**`phase_a.options_binding`**")[0]
for n, b in re.findall(r"^(\d+)\. (\*\*(?:.|\n)*?)(?=^\d+\. \*\*|\Z)", v5_one, re.M):
    lead = set()
    for run_ in re.findall(r"((?:`[a-z0-9_]+`(?: · )?)+) (?:—|는 여기서)", re.sub(r"(?<=[ (])\d+ `[a-z0-9_]+`", "", b)):
        lead |= set(re.findall(r"`([a-z0-9_]+)`", run_))
    lead -= {"checked", "p0_binding"}                    # 확인이 아니라 칸의 이름
    ok(lead <= model["start_match", int(n)], f"v5 의 {n} 에 있던 확인이 그 번호에 없다 {sorted(lead - model['start_match', int(n)])}")
old_closing = v5_text.split("## §11 ")[1].split("## §12 ")[0]
for name in sorted(set(re.findall(r"`([a-z][a-z0-9_]{3,})`", old_closing))):
    ok(f"`{name}`" in req or any(x.startswith(name + "_") for x in names) or name in verdict or name in J.NORMAL, f"v5 의 닫힘 대조표에 있던 이름 {name} 이 이 판에 없다")
for sec in sorted(set(re.findall(r"§(\d+-\d+)", old_closing))):
    ok(f"\n### {sec}. " in req, f"v5 의 닫힘 대조표에 있던 절 {sec} 이 이 판에 없다")
for name in sorted(set(re.findall(r"`([a-z][a-z0-9_]{3,})`", closing))):
    ok(re.search(rf"`{name}`", req.replace(closing, "")) is not None or any(x.startswith(name + "_") for x in names) or name in verdict or name in J.NORMAL
       or f"`hold_v5.py` 의 `{name}`" in closing and f"def {name}(" in (BMS / "evidence/reil_opts2_impl_v5_review_check_20261224/hold_v5.py").read_text(encoding="utf-8"), f"닫힘 대조표의 이름 {name} 이 본문에도 모형에도 없다")
for ad, n in (("AD1", 1), ("AD2", 1), ("AD3", 1), ("AD4", 0), ("AD5", 1)):
    ok(len(re.findall(rf"^\| `{ad}` \|", req, re.M)) == n, f"{ad} 의 행")
ok(re.findall(r"^\| (M\d) ", req, re.M) == [f"M{i}" for i in range(10)], "단계 M0–M9")
ok(re.findall(r"\(\*\*(?:기록 실행 )?(\d)\*\*\)", req) == [str(i) for i in range(1, 8)], "기록 실행 1–7")
q = req.split("## §13 ")[1]
ok(re.findall(r"^(\d+)\. ", q, re.M) == [str(i) for i in range(1, 8)], "§13 의 질문 일곱")
limits = req.split("### 4-10.")[1].split("### 4-11.")[0]
told_limits = re.search(r"남은 한계 (\d+) 줄에 빠진 것", q)
left = re.findall(r"(?m)^(\d+)\. \*\*", limits.split("\n**남은 한계** — ")[1])
ok(told_limits is not None and [int(x) for x in left] == list(range(1, int(told_limits[1]) + 1)), f"§4-10 의 끝의 목록 {left}")

# 7 -------------------------------------------------------------------- 두 판의 차이
diff = "".join(difflib.unified_diff(REQ_V5.read_text(encoding="utf-8").splitlines(keepends=True), req.splitlines(keepends=True), REQ_V5.name, REQ.name, n=0))
if "--req" not in sys.argv:
    if "--write-diff" in sys.argv:
        (HERE / "REQUEST_v5_to_v6.diff").write_text(diff, encoding="utf-8")
    ok((HERE / "REQUEST_v5_to_v6.diff").read_text(encoding="utf-8") == diff, "REQUEST_v5_to_v6.diff 가 두 판의 차이와 다르다")
    print("v5 → v6: 빠진 줄", sum(x.startswith("-") and not x.startswith("---") for x in diff.split("\n")), "· 더한 줄", sum(x.startswith("+") and not x.startswith("+++") for x in diff.split("\n")))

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
loop_text, judge_text = ((HERE / f"{x}.py").read_text(encoding="utf-8") for x in ("loop_v6", "judge_model_v6"))
relations = {t for name, says, *_ in J.LOOP.RELATIONS for t in (name, says)}
HELD = {x for (_, place), why in J.HOLD.items() for x in (place, why) if re.search("[가-힣]", x)}      # 보류의 자리와 까닭 — 우리가 쓴 글이다
OWN = relations | HELD | {J.LOOP.AS_IT_IS, "한 바퀴의 처음", "메모리 표본 뒤", "작업자가 봄", "뺌", "차례", "메모리 공백 ", "디스크 공백 ", "상자 파일", "볼 행 없음", HOLE + " 의 기대값", HOLE + " 의 재평가", "선형 계산 오류", "fun 이 한 번도 불리지 않았다"}      # 우리가 붙인 이름 — 마지막 것은 2b 가 더하는 글이다
JOINED = {                                               # 원문이 여러 조각을 이어 만드는 글 → 그 조각들
    "단계 경계 — " + HOLE: ["단계 경계 — 측정 마감 ("], "StopRule_A 내부 예외 — " + HOLE + " (wave " + HOLE + ")": [env[RUN]["_RULE_ERROR_PREFIX"], " (wave " + HOLE + ")"],
    "비용 표본 형식 오류 — " + HOLE: [env[RUN]["_COST_FORMAT_HEAD"]],
    "판정 함수 예외 MemoryError: ": ["판정 함수 예외 " + HOLE + ": " + HOLE],
    "비용 표본 형식 오류 — task [0-9]+: " + HOLE + " · 형식 오류 [0-9]+ 행 .*": [env[RUN]["COST_FORMAT_PREFIX"] + HOLE + ": " + HOLE + " · 형식 오류 " + HOLE + " 행 (wave " + HOLE + ")"],
    "미완 — phase_a_complete false: 완료 대조 예외 MemoryError: ": ["미완 — phase_a_complete false: ", "완료 대조 예외 " + HOLE + ": " + HOLE],
    "단계 경계 — 남은 측정 시간 " + HOLE + " s ≤ 60 s — wave " + HOLE + " 를 시작하지 않는다 (D_meas " + HOLE + ")": [env[RUN]["REMAINING_REASON"], " s — wave " + HOLE + " 를 시작하지 않는다 (D_meas " + HOLE + ")"],
    "runner_a 사후 검사 — " + HOLE + " " + HOLE + " — " + HOLE + HOLE + " " + HOLE + " · wave " + HOLE + " 실패 " + HOLE + " 건": [env[RUN]["POST_PREFIX"], " · wave " + HOLE + " 실패 " + HOLE + " 건"]}
n_texts, seen_own = 0, set()
last = next(i for i, ln in enumerate(judge_text.split("\n"), 1) if ln.startswith("RUN_FILES = "))      # 그 아래는 기록을 짓는 쪽이고, 실행기의 글은 위의 함수와 loop_v5 로 짓는다
for name, text, end_ in (("loop_v6.py", loop_text, 10 ** 9), ("judge_model_v6.py", judge_text, last)):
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
