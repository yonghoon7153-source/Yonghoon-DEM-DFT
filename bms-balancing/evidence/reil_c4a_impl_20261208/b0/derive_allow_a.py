"""REIL C4-A b0 ⑤ ⑦ ⑥(자체 검증 반) — 허용표 원문 셋을 정적 읽기 (AST · 바이트) 로만 만든다 (요청서 v4 §6-2 · §7 b0 · I7 265–268).

    python3 -I -B derive_allow_a.py <bms-balancing 경로> <출력 폴더>

대상 · 실행 모듈을 import · 실행하지 않는다 — 파일을 바이트로 읽고 ast 로 파싱만 한다. 출력 (x 모드 · 덮어쓰지 않는다):
  ALLOW_A_TABLE.json      kind C4A_ALLOW_TABLE — §6-2 의 행 (v4 표 옮김) · launcher 회귀 파일의 함수별 수치 (R4 · R5 · 규칙 S · 호출 자리 목록) ·
                          자체 검증 파일의 행 (SELF_EXPECT) · 규칙 R1–R7 · 프로그램 신원 · 정적 대조 0 기록
  ALLOW_COLLECT_A.json    kind C4A_ALLOW_COLLECT — collect · session 버킷 K1–K7 = 0 · nodeid 행 없음
  EXPECT_A_selfcheck.json 자체 검증 nodeid 패턴 → 통과 · 기대 계수 (기대표 EXPECT_A 의 자체 검증 반)
정적 대조 (I7 265–268) 가 0 이 아니면 (이름 범위 밖 경로 · 보존 util 이름 · fork 아닌 문맥 · 빠진 새 파일) 기록을 쓴 뒤 반환 ≠ 0 으로 멈춘다.
다시 만들 때는 위 셋을 먼저 지운다 (x 모드). 대상 · 골격 · 계수기 · 자체 검증 파일이 바뀌면 sources · static_crosscheck 가 낡으므로 BOOTSTRAP_A 봉인 전에 다시 만든다.
줄 번호는 pin fa502acb 의 바이트다 (작성 때 scripts · tests 가 pin 과 같음 — 요청서 v4 머리 17–20). test_reil_c4_0b2.py 는 §6-3 정정으로 205 행
아래가 밀리므로 그 파일의 근거 줄은 pin 기준이다.
"""
import ast
import glob
import hashlib
import json
import re
import sys
from pathlib import Path

KINDS = ("K1", "K2", "K3", "K4", "K5", "K6", "K7")
SCHEMA = "c4a-allow-v1"
V4 = "docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md"
PIN = "fa502acb68f6d103a880d9431bb2e3f1c4013588"
LAUNCH_TEST = "tests/test_reil_c4e1_launch.py"
LAUNCHER = "scripts/reil_c4e1_launch.py"
SELFCHECK = "tests/test_c4a_callcount.py"
PLUGIN = "tests/c4a_callcount.py"
UTIL_COPY = "reviews/prereview_pybamm_reil_20261003/external/util_LFP.py.txt"
REGRESSION = ("tests/test_reil_c4_0a.py", "tests/test_reil_c4_0a_fix.py", "tests/test_reil_c4_0b1.py", "tests/test_reil_c4_0b1_fix.py",
              "tests/test_reil_c4_0b1_fix2.py", "tests/test_reil_c4_0b2.py", "tests/test_reil_c4_0b2_fix.py", "tests/test_reil_c4e.py",
              "tests/test_reil_c4e_fix.py", "tests/test_reil_c4e1_launch.py", "tests/test_reil_c4e1_runner.py")

BMS = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
_SELF = Path(__file__).resolve().read_bytes()
#: 이 도구 자신의 바이트 신원 — 산출 표가 어느 도구로 만들어졌는지 (b0 폴더의 사본과 같은 바이트여야 한다)
GENERATOR = {"file": "derive_allow_a.py", "bytes": len(_SELF), "sha256": hashlib.sha256(_SELF).hexdigest(),
             "run": "python3 -I -B derive_allow_a.py <bms-balancing 경로> <출력 폴더> (import 0 · AST · 바이트 읽기만 · x 모드)"}


def lim(**kw):
    d = {k: 0 for k in KINDS}
    d.update(kw)
    return d


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def file_id(rel):
    b = (BMS / rel).read_bytes()
    return {"path": rel, "bytes": len(b), "sha256": sha(b)}


def tree_of(rel):
    return ast.parse((BMS / rel).read_text(encoding="utf-8"))


def top_const(tree, name):
    for n in tree.body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id == name:
            return ast.literal_eval(n.value), n.lineno, n.end_lineno
    raise SystemExit(f"상수 {name} 없음")


def functions(tree):
    return {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}


# ======================================================================== v4 §6-2 표 (426–448 행) — 그대로 옮긴다 (근거 칸 원문)
V4_ROWS = [
    ("tests/test_reil_c4_0a.py", "test_02_a_slow_sample_past_the_deadline_stops_before_new_tasks_start", lim(K4=4, K5=2), [], 426,
     "78 (작업자 2 · 마감 중지) · R3 · R4", ["R3", "R4"]),
    ("tests/test_reil_c4_0a.py", "test_02_a_late_rss_sample_inside_supervise_is_a_global_stop", lim(K4=4, K5=2), [], 427,
     "119 (늦은 표본 중지) · R3 · R4", ["R3", "R4"]),
    ("tests/test_reil_c4_0a.py", "test_02_all_tasks_complete_without_a_stop", lim(K4=4, K5=2), [], 428,
     "126 (정상 경로 — kill 0 이 기대 · 상한은 R4)", ["R3", "R4"]),
    ("tests/test_reil_c4_0a.py", "test_07_the_preserved_util_copy_runs_one_nsga2_case_on_synthetic_curves", lim(K2=1), [], 429,
     "351–354 · util 691 (NSGA2 1) · R2", ["R2"]),
    ("tests/test_reil_c4_0a_fix.py", "test_n4_b_the_partial_crosses_the_worker_boundary_and_the_task_stays_interrupted", lim(K4=2, K5=1), [],
     430, "364 (작업자 1 · 구조 중지 · 가짜 util 324 — pymoo 없음)", ["R3", "R4"]),
    ("tests/test_reil_c4_0a_fix.py", "test_out_the_synthetic_nsga2_outcome_is_kept_as_evidence", lim(K2=1), [], 431,
     "393–396 · 환경 390–391 (아래) · R2", ["R2"]),
    ("tests/test_reil_c4_0b1.py", "test_08_a_run_records_reeval_residuals_class_termination_and_constraints", lim(K1=2), [], 432,
     "407 · 414 (spy 399–404 가 실제를 부른다) · R1", ["R1"]),
    ("tests/test_reil_c4_0b1.py", "test_08_a_util_error_is_solver_error_and_our_error_is_structural", lim(K1=2), [], 433, "422 · 428 · R1",
     ["R1"]),
    ("tests/test_reil_c4_0b1.py", "test_08_rho_runs_use_the_phase_a_denominators_and_record_both_components", lim(K1=2), [], 434,
     "434 · 438 (438 은 _check_task 730 에서 먼저 멈출 수 있다 — 상한은 진입 수) · R1", ["R1"]),
    ("tests/test_reil_c4_0b1_fix.py", "test_n1_a_counts_and_the_stop_error_cross_the_worker_boundary", lim(K1=1, K4=2, K5=1), [], 435,
     "≤ 1 (fork 자식) · 80–83 · 103 (실제 COBYQA 1 · 구조 중지) · R1 · R3 · R4", ["R1", "R3", "R4"]),
    ("tests/test_reil_c4_0b1_fix.py", "test_n1_b_an_unknown_option_stop_keeps_counts_and_warnings", lim(K1=1), [], 436, "116–118 · R1", ["R1"]),
    ("tests/test_reil_c4_0b1_fix.py", "test_n1_d_the_same_path_without_an_error_completes", lim(K1=1, K4=2, K5=1), [], 437,
     "≤ 1 (fork 자식) · 144 (정상 경로 — kill 0 이 기대) · R1 · R3 · R4", ["R1", "R3", "R4"]),
    ("tests/test_reil_c4_0b1_fix.py", "test_n2_d_an_unclassified_return_is_a_global_stop_across_the_worker_boundary", lim(K4=2, K5=1), [], 438,
     "K1 0 (가짜 186 — fork 전) · 187 · R3 · R4", ["R3", "R4"]),
    ("tests/test_reil_c4_0b1_fix2.py", "test_r1_b_the_return_fields_cross_the_worker_boundary", lim(K4=2, K5=1), [], 439,
     "K1 0 (가짜 100) · 101–102 (구조 중지) · R3 · R4", ["R3", "R4"]),
    ("tests/test_reil_c4_0b1_fix2.py", "test_r1_e_the_real_scipy_warning_path_keeps_the_returned_point", lim(K1=1), [], 440, "136–138 · R1",
     ["R1"]),
    ("tests/test_reil_c4_0b2.py", "test_p_2_elimination_rebuilds_the_full_point_and_moves_g_and_the_d_n_box", lim(K1=1), [], 441,
     "(매개 3 — nodeid 마다) · 307 · 320 · R1", ["R1"]),
    ("tests/test_reil_c4_0b2.py", "test_s_3_the_simultaneous_problem_has_the_box_g_and_both_lii_faces", lim(K1=1), [], 442, "455 · R1", ["R1"]),
    ("tests/test_reil_c4_0b2.py", "test_n_2_the_lowest_grid_point_is_refined_once_and_the_smaller_valid_value_wins", lim(K1=1), [], 443,
     "497 (refine 1 — 490) · R1", ["R1"]),
    ("tests/test_reil_c4_0b2.py", "test_c_8_end_to_end_one_cell_a0_through_supervise_and_phase_b", lim(K4=4, K5=2), [], 444,
     "K1 0 (가짜 772) · 774–776 (wave 1 + ρ wave · 작업자 1 · 정상 경로 — kill 0 이 기대) · R3 · R4", ["R3", "R4"]),
    ("tests/test_reil_c4e.py", "test_m_1_a_rule_reason_is_a_global_stop_with_three_states", lim(K4=4, K5=2), [], 445,
     "334–335 (작업자 2 · 규칙 중지) · R3 · R4", ["R3", "R4"]),
    ("tests/test_reil_c4e.py", "test_r_6_call_cap_three_paths_fork_fork_and_pure_final_drain", lim(K4=4, K5=2), [], 446,
     "519 · 531 (두 호출 × 작업자 1 · 둘 다 중지) · R3 · R4", ["R3", "R4"]),
    ("tests/test_reil_c4e.py", "test_s_4_end_to_end_synthetic_run_complete_and_one_local_error_incomplete", lim(K4=16, K5=8), [], 447,
     "960–969 (run 두 번 × N_WORKERS 4 — c4e_run 73 · 641 · 가짜 util 269) · R3 · R4", ["R3", "R4"]),
    ("tests/test_reil_c4e.py", "test_d_5_fetch_takes_only_two_paths_from_the_fixed_commit_of_a_local_repo", lim(K3=16, K6=16), ["git"], 448,
     "_git 762 · 768–772 (6) + fetch 776 (3 + 2) + 787 (0 — 680–682) + 792 (≤ 3 + 2) · R5", ["R5"]),
]

RULES = {
    "R1": "K1 ≤ 시험 경로의 run_local → _run_local (h.py 881 · 807) 진입 수 — minimize 를 가짜로 바꾼 진입은 빼고, minimize 전에 멈출 수 있는 진입 "
          "(예: 812 의 _check_task) 은 셈에 넣는다. 진입마다 840 의 호출 1 회 · fork 자식 안이면 자식에서 센다.",
    "R2": "K2 ≤ util run_optimization (util 사본 682–697) 진입 수 × 그 분기의 minimize 수 (NSGA2 · NSGA3 = 1).",
    "R3": "K5 ≤ Σ 실제 mon.supervise 호출의 n_workers (monitor 273–279 — 마감 전이면 작업자 전부 시작 · 지나면 0) · fork 문맥만.",
    "R4": "K4 ≤ Σ 실제 supervise 호출의 2 × n_workers (중지 경로 344–356 — 작업자마다 terminate 1 · kill 1 · 정상 경로 357–359 는 0 이지만 상한은 "
          "경로 중 최대) + Σ 실제 killpg 로 가는 launch 마다 3 (cleanup_group 746 · 758 · 767) + 시험 본문의 os.kill / os.killpg 호출 수.",
    "R5": "K3 · K6 = 시험 경로의 Popen 생성 자리 셈 (반복문은 반복 수를 곱한다): 본문의 subprocess.run / Popen · _git 1 (git) · launch 시험의 "
          "_tree(git=True) 2 (git 2 — 158–188 의 185–186) · launcher probe 1 (python -c — 556 · 361) · git_run / git_out 1 (git) · run_child 1 "
          "(python — 786) · _launch 한 번 = run / identity 단계 6 (git 4) · fetch 단계 11 (git 9) (probe 1 + 사전 fetch 2 (568 · 466–467) + 시작 기록 "
          "2 (867–868) + 자식 1 + 끝 기록 2 (882 · 884) + 사후 fetch 3 (616 · 483–485)) · _pre 한 번 = run / identity 1 · fetch 3 (git 2) · c4e fetch "
          "한 번 = 3 + 받은 파일 수 (668–669 · 705–710 · git 전 거부는 0 — 680–687). K6 ⊂ K3 — git 하나가 둘 다 쓴다.",
    "R6": "K7 = 모든 nodeid · 모든 단계 0 (차단).",
    "R7": "수집 단계 · 세션 단계 (어느 nodeid 에도 속하지 않는 호출) = 모든 K 0.",
}

RULE_S = ("b0 의 launcher 회귀 수치 규칙 (R4 · R5 를 함수에 적용하는 방식): helper 호출마다 R5 의 helper 값 (그 helper 안 경로 중 최대) 을 그대로 "
          "쓰고, 줄이는 것은 정적으로 확정되는 둘뿐이다 — (가) 주입한 가짜가 Popen / killpg 자리를 대신함 (launch(popen=…) → 자식 자리 786 은 Popen 이 "
          "아니라 K3 −1 · 그 뒤 정리에 닿지 않아 K4 0 (789) · launch(killpg=…) → launcher K4 0 · monkeypatch 로 바꾼 L.precheck 가 탐침 전에 예외) "
          "(나) helper 의 첫 Popen 자리 (탐침 556) 전에 끝나는 인자 · 상태 거부 (launch 준비 단계의 SystemExit 836–841 · 준비 예외 840 · 855 · "
          "main 의 인자 검사 924–928). precheck 의 통과 여부 · Git 기록 성공 여부처럼 Popen 자리 뒤에 갈리는 분기는 줄이지 않는다 (경로 중 최대 — "
          "기대 횟수가 아니다). K4 는 실제 killpg 로 가는 launch 마다 3 (746 · 758 · 767) 을 위와 같은 기준으로 센다.")

HELPERS = {
    "_git": {"K3": 1, "K6": 1, "why": "R5 _git 1 (git) — 시험 파일 125–128 (126 subprocess.run)"},
    "_tree": {"K3": 2, "K6": 2, "why": "R5 _tree(git=True) 2 (git 2) — 158–188 의 185–186 · git=False 면 0"},
    "_pre/run": {"K3": 1, "K6": 0, "why": "R5 _pre run / identity 1 — precheck 556 → probe 361 (python -c)"},
    "_pre/fetch": {"K3": 3, "K6": 2, "why": "R5 _pre fetch 3 (git 2) — probe 556/361 + fetch_source_precheck 568 → 466–467"},
    "_launch/run": {"K3": 6, "K6": 4, "K4": 3,
                    "why": "R5 _launch run / identity 6 (git 4) — probe 556/361 · 시작 기록 867–868 · 자식 876→786 · 끝 기록 882 · 884 / R4 정리 746 · 758 · 767"},
    "_launch/fetch": {"K3": 11, "K6": 9, "K4": 3,
                      "why": "R5 _launch fetch 11 (git 9) — 위 6 + 사전 fetch 568 → 466–467 (2) + 사후 fetch 616 → 483–485 (3) / R4 정리 746 · 758 · 767"},
    "git_body": {"K3": 1, "K6": 1, "why": "R5 본문의 subprocess.run — argv[0] git"},
    "L.git_run": {"K3": 1, "K6": 1, "why": "R5 git_run 1 (git) — launcher 410–419 (415)"},
    "L.fetch_source_postcheck": {"K3": 3, "K6": 3, "why": "R5 사후 fetch 3 (git 3) — launcher 478–504 (483–485)"},
    "L.postcheck/identity": {"K3": 0, "K6": 0, "why": "postcheck identity 단계 — fetch git 없음 (601–635 · 615 는 fetch 만)"},
    "os.killpg": {"K4": 1, "why": "R4 시험 본문의 os.killpg 1"},
}

#: 규칙 S 의 (가) · (나) — 정적으로 확정되는 줄임 (시험 함수 · 줄 → 값 · 이유). 여기 없는 _launch 는 R5 의 helper 값 그대로다.
REFINE = {
    ("test_l12_refuses_to_overwrite_records_or_reuse_a_pycache_folder", 433):
        (lim(), "규칙 S (나) — 기존 기록 파일 (429 끊어진 링크 · 431 파일) → launch 준비 단계의 SystemExit (837–839) · 첫 Popen 자리 (탐침 556) 전"),
    ("test_l12_refuses_to_overwrite_records_or_reuse_a_pycache_folder", 439):
        (lim(), "규칙 S (나) — 기존 pycache 폴더 (437) → SystemExit (840–841) · 탐침 전"),
    ("test_l14_independence_fixed_commands_constants_and_main_rules", 509):
        (lim(), "규칙 S (나) — main 의 승인 절 형식 검사 SystemExit (924–925) · launch 전"),
    ("test_l14_independence_fixed_commands_constants_and_main_rules", 512):
        (lim(), "규칙 S (나) — main 의 증거 폴더 검사 SystemExit (926–928) · launch 전"),
    ("test_l20_exceptions_in_precheck_start_and_postcheck_are_recorded_with_phase_and_launched_state", 637):
        (lim(), "규칙 S (가) — L.precheck = boom (633–636 monkeypatch) 이 탐침 전에 예외 → pre ok false (863) → 시작 기록 · 자식 없음 (866) · 정리 없음"),
    ("test_l26_preparation_failures_are_recorded_as_phase_prepare_and_never_start_the_child", 767):
        (lim(), "규칙 S (나) — work 가 파일 (766) → entry_exists(prefix) 의 NotADirectoryError (840) → phase prepare (890) · 탐침 전"),
    ("test_l26_preparation_failures_are_recorded_as_phase_prepare_and_never_start_the_child", 778):
        (lim(), "규칙 S (가) — shutil.disk_usage 주입 OSError (772–777) → 855 에서 phase prepare (890) · 탐침 전"),
    ("test_l26_preparation_failures_are_recorded_as_phase_prepare_and_never_start_the_child", 794):
        (lim(), "규칙 S (나) — work 가 파일 (790) → entry_exists(prefix) 의 NotADirectoryError (840) → phase prepare · 탐침 전 (write_new 주입은 meta 만)"),
}


def callee(n: ast.Call) -> str:
    f = n.func
    parts = []
    while isinstance(f, ast.Attribute):
        parts.append(f.attr)
        f = f.value
    if isinstance(f, ast.Name):
        parts.append(f.id)
        return ".".join(reversed(parts))
    return "?"


def kwarg(n: ast.Call, name):
    for k in n.keywords:
        if k.arg == name:
            return k.value
    return None


def const_str(v):
    return v.value if isinstance(v, ast.Constant) and isinstance(v.value, str) else None


def git_argv(node, loop_bindings) -> bool:
    """argv 식이 git 으로 시작하는가 — 리스트 상수 첫 원소 'git' · 또는 모든 원소가 그런 리스트인 반복의 변수."""
    if isinstance(node, ast.List) and node.elts and const_str(node.elts[0]) == "git":
        return True
    if isinstance(node, ast.Name) and node.id in loop_bindings:
        it = loop_bindings[node.id]
        return isinstance(it, (ast.Tuple, ast.List)) and bool(it.elts) and all(git_argv(e, {}) for e in it.elts)
    return False


def static_len(it, local_assigns):
    if isinstance(it, (ast.Tuple, ast.List, ast.Set)):
        return len(it.elts)
    if isinstance(it, ast.Dict):
        return len(it.keys)
    if (isinstance(it, ast.Call) and isinstance(it.func, ast.Attribute) and it.func.attr == "items" and isinstance(it.func.value, ast.Name)
            and isinstance(local_assigns.get(it.func.value.id), ast.Dict)):
        return len(local_assigns[it.func.value.id].keys)
    raise SystemExit(f"정적 반복 수를 모른다: {ast.unparse(it)}")


def contribution(fn_name, call: ast.Call, loop_bindings):
    """호출 자리 하나 → (K 값, 규칙 문구, 프로그램 집합) 또는 None (K 0 · 관심 밖)."""
    c = callee(call)
    key = (fn_name, call.lineno)
    progs = set()
    if key in REFINE and c in ("_launch", "L.main"):
        v, why = REFINE[key]
        return v, why, progs
    if c == "_git":
        return lim(K3=1, K6=1), HELPERS["_git"]["why"], {"git"}
    if c == "_tree":
        g = kwarg(call, "git")
        if isinstance(g, ast.Constant) and g.value is False:
            return lim(), "R5 _tree(git=False) 0", progs
        return lim(K3=2, K6=2), HELPERS["_tree"]["why"], {"git"}
    if c == "_pre":
        step = const_str(call.args[1]) if len(call.args) > 1 else const_str(kwarg(call, "step")) or "run"
        if step == "fetch":
            return lim(K3=3, K6=2), HELPERS["_pre/fetch"]["why"], {"git", "launcher_probe"}
        return lim(K3=1), HELPERS["_pre/run"]["why"] + f" (단계 {step})", {"launcher_probe"}
    if c == "_launch":
        step = const_str(kwarg(call, "step")) or (const_str(call.args[1]) if len(call.args) > 1 else None) or "run"
        h = HELPERS["_launch/fetch" if step == "fetch" else "_launch/run"]
        v = lim(K3=h["K3"], K6=h["K6"], K4=h["K4"])
        why = h["why"] + f" (단계 {step})"
        progs = {"git", "launcher_probe", "launcher_fake_run"}
        if kwarg(call, "popen") is not None:
            v["K3"] -= 1
            v["K4"] = 0
            progs.discard("launcher_fake_run")
            why += " · 규칙 S (가) — popen 주입 (자식 자리 786 은 Popen 아님 · K3 −1 · run_child 789 에서 돌아가 정리 없음 → K4 0)"
        if kwarg(call, "killpg") is not None:
            v["K4"] = 0
            why += " · 규칙 S (가) — killpg 주입 → launcher K4 0 (R4 · v4 454 행의 l19)"
        return v, why, progs
    if c in ("subprocess.run", "subprocess.Popen"):
        if call.args and git_argv(call.args[0], loop_bindings):
            return lim(K3=1, K6=1), HELPERS["git_body"]["why"], {"git"}
        raise SystemExit(f"{fn_name}:{call.lineno} 본문 Popen 의 프로그램을 정적으로 모른다: {ast.unparse(call)[:120]}")
    if c == "L.git_run":
        return lim(K3=1, K6=1), HELPERS["L.git_run"]["why"], {"git"}
    if c == "L.fetch_source_postcheck":
        return lim(K3=3, K6=3), HELPERS["L.fetch_source_postcheck"]["why"], {"git"}
    if c == "L.postcheck":
        step = const_str(call.args[0]) if call.args else None
        if step != "identity":
            raise SystemExit(f"{fn_name}:{call.lineno} postcheck 단계 {step!r} — 규칙이 없다")
        return lim(), HELPERS["L.postcheck/identity"]["why"], progs
    if c in ("os.kill", "os.killpg"):
        return lim(K4=1), HELPERS["os.killpg"]["why"] if c == "os.killpg" else "R4 시험 본문의 os.kill 1", progs
    if c in ("cleanup_group", "L.cleanup_group", "L.kill_group", "L.run_child"):
        if kwarg(call, "killpg") is None:
            raise SystemExit(f"{fn_name}:{call.lineno} {c} 의 killpg 가 실제다 — 규칙이 없다")
        return lim(), f"{c} 에 killpg 주입 (가짜 /proc · 시계) → K4 0 · Popen 0", progs
    if c in ("L.launch", "L.precheck", "L.probe", "L.git_out", "L.fetch_source_precheck", "L.main"):
        raise SystemExit(f"{fn_name}:{call.lineno} {c} — 이 도구에 규칙이 없다 (손으로 정한다)")
    return None


def scan_function(fn: ast.FunctionDef):
    """시험 함수의 호출 자리 — 반복 곱 · 안쪽 함수는 불릴 때마다 펼친다 (lambda 본문은 호출 자리가 없음을 확인)."""
    local_assigns = {}
    for n in ast.walk(fn):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            local_assigns[n.targets[0].id] = n.value
    nested = {n.name: n for n in ast.walk(fn) if isinstance(n, ast.FunctionDef) and n is not fn}
    sites = []

    def visit(node, mult, loops, bindings, owner, dynamic=False):
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, ast.FunctionDef):
                continue
            if isinstance(ch, ast.While):
                visit(ch, mult, loops, bindings, owner, dynamic=True)   # 반복 수를 정적으로 모른다 — 관심 호출이 있으면 멈춘다
                continue
            if isinstance(ch, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
                # 맨 바깥 반복 대상은 둘러싼 자리에서 한 번 평가된다 (정적) · 원소 · 조건 · 안쪽 반복 대상은 반복 수를 모른다
                first, rest = ch.generators[0], ch.generators[1:]
                visit(ast.Expression(body=first.iter), mult, loops, bindings, owner, dynamic)
                dyn = [first.target, *first.ifs, *[x for g in rest for x in (g.target, g.iter, *g.ifs)]]
                dyn += [ch.key, ch.value] if isinstance(ch, ast.DictComp) else [ch.elt]
                for x in dyn:
                    visit(ast.Expression(body=x), mult, loops, bindings, owner, dynamic=True)
                continue
            if isinstance(ch, ast.Lambda):
                bad = [x for x in ast.walk(ch) if isinstance(x, ast.Call) and contribution(fn.name, x, {}) is not None]
                if bad:
                    raise SystemExit(f"{fn.name}: lambda 안 호출 자리 {[ast.unparse(b)[:60] for b in bad]}")
                continue
            if isinstance(ch, ast.For):
                if dynamic:
                    raise SystemExit(f"{fn.name}:{ch.lineno} 동적 반복 안의 for")
                k = static_len(ch.iter, local_assigns)
                visit(ast.Expression(body=ch.iter), mult, loops, bindings, owner)
                b2 = dict(bindings)
                if isinstance(ch.target, ast.Name):
                    b2[ch.target.id] = ch.iter
                for st in ch.body + ch.orelse:
                    visit(ast.Module(body=[st], type_ignores=[]), mult * k, loops + [f"for@{ch.lineno}×{k}"], b2, owner)
                continue
            if isinstance(ch, ast.Call):
                c = callee(ch)
                if c in nested:
                    if dynamic:
                        raise SystemExit(f"{fn.name}:{ch.lineno} 동적 반복 안의 안쪽 함수 호출 {c}")
                    visit(nested[c], mult, loops + [f"{c}()@{ch.lineno}"], bindings, c)
                r = contribution(fn.name, ch, bindings)
                if r is not None:
                    v, why, progs = r
                    if dynamic and any(v[k] for k in KINDS):
                        raise SystemExit(f"{fn.name}:{ch.lineno} 반복 수를 정적으로 모르는 자리의 호출 {ast.unparse(ch)[:80]}")
                    sites.append({"line": ch.lineno, "call": ast.unparse(ch)[:110], "in": owner, "loops": loops, "times": mult,
                                  "per_call": {k: v[k] for k in ("K3", "K6", "K4") if v[k]}, "rule": why, "programs": sorted(progs),
                                  "_v": v})
            visit(ch, mult, loops, bindings, owner, dynamic)

    for st in fn.body:
        visit(ast.Module(body=[st], type_ignores=[]), 1, [], {}, fn.name)
    total = lim()
    progs = set()
    for s in sites:
        for k in KINDS:
            total[k] += s["_v"][k] * s["times"]
        if any(s["_v"][k] for k in KINDS):
            progs |= set(s["programs"])
        del s["_v"]
    return total, sorted(progs), sites


def main():
    if OUT.exists() and any(OUT.iterdir()) and any((OUT / n).exists() for n in ("ALLOW_A_TABLE.json", "ALLOW_COLLECT_A.json",
                                                                                 "EXPECT_A_selfcheck.json")):
        raise SystemExit(f"{OUT} 에 이미 결과가 있다 — 덮어쓰지 않는다")
    OUT.mkdir(parents=True, exist_ok=True)
    # ---- 프로그램 신원 (AST 상수)
    lt, lr = tree_of(LAUNCH_TEST), tree_of(LAUNCHER)
    probe, p_a, p_b = top_const(lr, "PROBE")
    leaves, _, _ = top_const(lr, "LEAVES")
    fake, f_a, f_b = top_const(lt, "FAKE_RUN")
    st = tree_of(SELFCHECK)
    script_d, d_a, d_b = top_const(st, "SCRIPT_D")
    self_expect, e_a, e_b = top_const(st, "SELF_EXPECT")
    j_cases, j_a, j_b = top_const(st, "J_CASES")
    leaves_json = json.dumps(list(leaves))
    head_re = r'BMS = "(?:[^"\\\n]|\\.)*"\nLEAVES = ' + leaves_json.replace("[", r"\[").replace("]", r"\]") + r"\n"
    for sample in ("/tmp/x/repo/bms-balancing", 'odd "quoted" \\ path'):
        assert re.fullmatch(head_re, f"BMS = {json.dumps(sample)}\nLEAVES = {leaves_json}\n"), sample
    assert not re.fullmatch(head_re, f"BMS = {json.dumps('/x')}\nLEAVES = []\n")
    pb = probe.encode("utf-8")
    programs = {
        "git": {"class": "git", "source": "argv[0] 밑이름 git (K6 ⊂ K3)"},
        "launcher_probe": {"class": "python_c_suffix", "suffix_sha256": sha(pb), "suffix_bytes": len(pb), "head_fullmatch": head_re,
                           "source": f"{LAUNCHER}:{p_a}-{p_b} PROBE 상수 · 359 (code = BMS · LEAVES 두 줄 + PROBE) · 361 (interp + ['-c', code])",
                           "note": "봉인 venv python (= pytest 를 돌리는 sys.executable 문자열) 의 -c · 앞 두 줄의 BMS 는 시험의 tmp 경로라 코드 전체 sha 는 "
                                   "고정되지 않는다 — 뒤 PROBE 바이트 sha · 길이 + 앞 두 줄의 꼴로 신원을 정한다"},
        "launcher_fake_run": {"class": "python_script", "sha256": sha(fake.encode("utf-8")), "bytes": len(fake.encode("utf-8")),
                              "source": f"{LAUNCH_TEST}:{f_a}-{f_b} FAKE_RUN 상수 (_tree 166 · 168 이 그 바이트를 tmp 의 scripts/reil_c4e_run.py 로 쓴다)"},
        "selfcheck_python_c_pass": {"class": "python_c", "code_sha256": sha(b"pass"), "source": f"{SELFCHECK} — python -I -c pass"},
        "selfcheck_script_d": {"class": "python_script", "sha256": sha(script_d.encode("utf-8")), "bytes": len(script_d.encode("utf-8")),
                               "source": f"{SELFCHECK}:{d_a}-{d_b} SCRIPT_D 상수 (T16d 양성 · write_bytes)"},
        "subpytest": {"class": "python_m", "module": "pytest", "require_args": ["-p", "tests.c4a_callcount"],
                      "source": f"{SELFCHECK} _sub — sys.executable -B -m pytest -p tests.c4a_callcount … (계수기를 켠 하위 pytest)"},
    }
    # ---- 회귀 파일 함수 이름 대조 (표 행 = 실제 함수)
    trees = {f: tree_of(f) for f in REGRESSION}
    rows = []
    for f, fn, limits, progs, v4line, basis, rules in V4_ROWS:
        node = functions(trees[f]).get(fn)
        if node is None:
            raise SystemExit(f"v4 표의 함수가 없다: {f}::{fn}")
        rows.append({"file": f, "function": fn, "limits": limits, "programs": progs, "lines": [node.lineno, node.end_lineno],
                     "source": f"요청서 v4 §6-2 표 ({V4}:{v4line})", "basis": basis, "rules": rules})
    # ---- launcher 회귀 (함수마다 정적 읽기)
    launch_rows = []
    for name, node in functions(lt).items():
        if not name.startswith("test_"):
            continue
        total, progs, sites = scan_function(node)
        launch_rows.append({"file": LAUNCH_TEST, "function": name, "limits": total, "programs": progs, "lines": [node.lineno, node.end_lineno],
                            "source": "b0 정적 읽기 (AST · import 0) — R4 · R5 · 규칙 S (rule_s)", "rules": ["R4", "R5", "R6"],
                            "call_sites": sites, "basis": "K1 · K2 · K5 · K7 = 0 (docstring 17 — optimizer · 네트워크 · 실행 모듈 없음 · v4 453 행)"})
    used_refine = {(r["function"], s["line"]) for r in launch_rows for s in r["call_sites"] if s["rule"].startswith("규칙 S (")}
    missing_refine = sorted(set(REFINE) - used_refine)
    if missing_refine:
        raise SystemExit(f"쓰이지 않은 줄임 {missing_refine}")
    rows += launch_rows
    # ---- 자체 검증 (SELF_EXPECT)
    sfun = functions(st)
    if set(self_expect) != {n for n in sfun if n.startswith("test_")}:
        raise SystemExit("SELF_EXPECT 키 ≠ 자체 검증 시험 함수")
    for name, e in self_expect.items():
        node = sfun[name]
        rows.append({"file": SELFCHECK, "function": name, "limits": lim(**e["K"]), "programs": list(e["programs"]),
                     "lines": [node.lineno, node.end_lineno], "id": e["id"], "unfinished": e.get("unfinished", {}),
                     "source": f"SELF_EXPECT ({SELFCHECK}:{e_a}-{e_b}) — 그 시험이 일부러 내는 호출 수 그대로 (v4 §6-2 451 행 · b0)",
                     "params": list(j_cases) if e.get("params") == "J_CASES" else None})
    for r in rows:
        lm = r["limits"]
        assert lm["K6"] <= lm["K3"] and lm["K7"] == 0 and all(p in programs for p in r["programs"]), r["function"]
        assert (lm["K3"] > 0) == bool(r["programs"]) or lm["K3"] == 0, r["function"]
    # ---- 정적 대조 (I7 265–268)
    xcheck = static_crosscheck()
    zero = {"collect": lim(), "session": lim()}
    table = {
        "kind": "C4A_ALLOW_TABLE", "schema": SCHEMA, "kinds": list(KINDS), "buckets": zero, "programs": programs, "rows": rows,
        "allowed_collect_skips": ["tests/test_reil_c4e1_runner.py"], "selfcheck_file": SELFCHECK,
        "title": "REIL C4-A 함수 단위 합성 실제 호출 허용표 (요청서 v4 §6-2 · §7 b0 ⑤) — b1 의 수집 모드가 수집 끝에 nodeid 로 펼친다",
        "basis": {"request": file_id(V4), "pin": PIN, "line_basis": "basis · rules · launcher_helpers 의 인용 줄은 pin 의 바이트 (v4 본문 그대로) — "
                  "행의 lines 와 call_sites 의 line 은 만든 때 디스크 파일 (sources 의 sha) 의 줄이다. test_reil_c4_0b2.py 는 §6-3 정정으로 "
                  "205 행 아래가 밀리므로 그 파일 행의 basis 줄 (pin) 과 lines (디스크) 가 다르다"},
        "kind_meaning": {"K1": "scipy.optimize.minimize (COBYQA 포함)", "K2": "pymoo.optimize.minimize (util NSGA2)",
                         "K3": "subprocess.Popen 생성 (subprocess.run · git_run 도 Popen 을 지난다)",
                         "K4": "os.kill · os.killpg (multiprocessing 의 terminate / kill 도 os.kill)",
                         "K5": "multiprocessing Process.start — fork 문맥만 (spawn / forkserver 는 허용표와 무관하게 차단)",
                         "K6": "argv[0] 밑이름이 git 인 K3 — K6 ⊂ K3 (git 하나가 둘 다 쓴다)",
                         "K7": "xlsx 해석 (openpyxl.load_workbook · pandas.read_excel) — 모든 곳 0"},
        "rules": RULES, "rule_s": RULE_S, "launcher_helpers": HELPERS,
        "zero_default": {"rule": "표에 없는 함수 = 모든 K 0 · 매개변수 nodeid 는 함수 행을 물려받는다 · 대응 없는 표 행 = b1 멈춤",
                         "files_all_zero_v4_450": ["tests/test_reil_c4a.py", "tests/test_reil_c4_0b2_fix.py", "tests/test_reil_c4e_fix.py"],
                         "skipped_module": "tests/test_reil_c4e1_runner.py (REIL_C4E1_RUNNER_UNDER_TEST 없음 — 36–38 · 허용된 건너뜀은 이것뿐)"},
        "environment": {"v4_458": "봉인 venv (C4-ENV identity — 정정 기록 ecd18aed… · SP/reil_env18/venv · pytest_t) · cwd bms-balancing · tmp_path · "
                                  "네트워크 불요 (Git 은 로컬만) · 실자료 경로 없음",
                        "green_only_env": {"nodeid": "tests/test_reil_c4_0a_fix.py::test_out_the_synthetic_nsga2_outcome_is_kept_as_evidence",
                                           "REIL_C4_FIX_EVIDENCE": "evidence/reil_c4a_impl_20261208/fix_outcome/", "REIL_C4_FIX_STEP": "c4a_green"}},
        "static_crosscheck": xcheck,
        "sources": {rel: file_id(rel) for rel in sorted(set(REGRESSION) | {LAUNCHER, SELFCHECK, PLUGIN, V4})},
        "generator": GENERATOR,
    }
    collect = {"kind": "C4A_ALLOW_COLLECT", "schema": SCHEMA, "kinds": list(KINDS), "buckets": zero, "rows": [],
               "note": "b1 수집 모드의 수집 중 계수 상한 — collect · session 버킷의 K1–K7 = 0 · nodeid 행 없음 (요청서 v4 §7 b0 ⑦ · R7). "
                       "함수표 (ALLOW_A_TABLE.json · kind C4A_ALLOW_TABLE) 는 따로 봉인하고 수집 끝 매핑에만 쓴다"}
    patterns = []
    for name, e in self_expect.items():
        base = f"{SELFCHECK}::{name}"
        counts = {"reserved": lim(**e["K"]), "blocked": lim(), "unfinished": lim(**e.get("unfinished", {}))}
        if e.get("params") == "J_CASES":
            patterns.append({"pattern": f"{base}[*]", "match": "param", "params": list(j_cases),
                             "nodeids": [f"{base}[{c}]" for c in j_cases], "id": e["id"], "expect": "passed", "counts_each": counts,
                             "programs": e["programs"]})
        else:
            patterns.append({"pattern": base, "match": "exact", "id": e["id"], "expect": "passed", "counts": counts, "programs": e["programs"]})
    n_nodeids = sum(len(p["params"]) if p["match"] == "param" else 1 for p in patterns)
    expect = {
        "kind": "C4A_EXPECT_SELFCHECK", "schema": "c4a-expect-v1", "half": "selfcheck (자체 검증 T16a–j) — 대상 반 EXPECT_A_targets.json 과 합쳐 EXPECT_A.json",
        "file": file_id(SELFCHECK), "plugin": file_id(PLUGIN), "n_nodeids": n_nodeids,
        "rules": {"b2 (RED)": "자체 검증 nodeid 를 먼저 (b1 인자에 이 파일을 먼저 둔다) · 전부 passed · 계수 = counts (예약 · 차단 0 · 미종료) · 하나라도 "
                              "실패하면 계수기가 대상 nodeid 전에 세션을 멈춘다",
                  "c (GREEN)": "같음 (NODEIDS_A 전체 · 같은 순서)",
                  "counts": "CALLS_<단계>_A.json 의 buckets[nodeid].kinds[K] — reserved · blocked · unfinished (호출이 없던 nodeid 는 버킷이 없고 모두 0)"},
        "patterns": patterns,
        "generator": GENERATOR,
    }
    for name, obj in (("ALLOW_A_TABLE.json", table), ("ALLOW_COLLECT_A.json", collect), ("EXPECT_A_selfcheck.json", expect)):
        b = (json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8")
        with open(OUT / name, "xb") as fh:
            fh.write(b)
        print(name, len(b), sha(b))
    for r in launch_rows:
        lm = r["limits"]
        print(f"{r['function'][:60]:60s} K3 {lm['K3']:3d} K6 {lm['K6']:3d} K4 {lm['K4']:3d} {r['programs']}")
    print("정적 대조:", xcheck["verdict"])
    if not xcheck["zero"]:   # v4 268 — 기록은 남기고 멈춘다 (반환 ≠ 0)
        raise SystemExit("정적 대조 0 아님 — b0 를 멈춘다 (ALLOW_A_TABLE.json 의 static_crosscheck 참조)")


OUT_OS = {"fork", "forkpty", "system", "popen", "spawnl", "spawnle", "spawnlp", "spawnlpe", "spawnv", "spawnve", "spawnvp", "spawnvpe",
          "posix_spawn", "posix_spawnp", "execl", "execle", "execlp", "execlpe", "execv", "execve", "execvp", "execvpe"}
OUT_ATTR = {"create_subprocess_exec", "create_subprocess_shell", "Pool", "Manager", "ProcessPoolExecutor", "resource_tracker"}


def xcheck_file(rel):
    tree = tree_of(rel)
    hits, ctx = [], []
    for n in ast.walk(tree):
        if isinstance(n, ast.Attribute):
            base = n.value.id if isinstance(n.value, ast.Name) else None
            if (base == "os" and n.attr in OUT_OS) or (base == "pty" and n.attr in ("spawn", "fork")) or n.attr in OUT_ATTR:
                hits.append([n.lineno, f"{base}.{n.attr}"])
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            mod = getattr(n, "module", None) or ""
            for a in n.names:
                full = f"{mod}.{a.name}" if mod else a.name
                if full.split(".")[0] in ("pty", "asyncio", "concurrent") or (mod in ("os", "posix") and a.name in OUT_OS) or a.name in OUT_ATTR:
                    hits.append([n.lineno, f"import {full}"])
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get_context":
            ctx.append([n.lineno, ast.unparse(n)])
    return dict(file_id(rel), out_of_k_hits=sorted(hits), get_context=sorted(ctx))


def static_crosscheck():
    scope = sorted(set(str(Path(p).relative_to(BMS)) for p in glob.glob(str(BMS / "scripts" / "reil_c4*.py")))
                   | {"scripts/reil_c5_pilot.py", "scripts/reil_p0.py", "tests/conftest.py"}
                   | set(str(Path(p).relative_to(BMS)) for p in glob.glob(str(BMS / "tests" / "test_reil_c4*.py"))))
    files = [xcheck_file(rel) for rel in scope]
    total = sum(len(f["out_of_k_hits"]) for f in files)
    ctx = [[f["path"], c[0], c[1]] for f in files for c in f["get_context"]]
    util_text = (BMS / UTIL_COPY).read_text(encoding="utf-8")
    names = {k: util_text.count(k) for k in ("multiprocessing", "subprocess", "Pool")}
    expected_new = ["tests/test_reil_c4a.py", "scripts/reil_c4a_run.py", "scripts/reil_c4a_launch.py"]
    counter = [xcheck_file(rel) for rel in (PLUGIN, SELFCHECK) if (BMS / rel).exists()]
    missing = [p for p in expected_new if not (BMS / p).exists()]
    ok = total == 0 and sum(names.values()) == 0 and all(c[2].endswith("('fork')") for c in ctx) and not missing
    return {"rule": "요청서 v4 §3 I7 265–268 — K1–K7 밖의 프로세스 생성 경로 (os.fork 직접 · os.system · os.popen · os.spawn* · os.posix_spawn* · "
                    "os.exec* · pty.spawn · asyncio 하위 프로세스 · multiprocessing Pool / Manager / resource_tracker) 를 이름 범위에서 AST 로 찾는다 · "
                    "multiprocessing 문맥 (get_context) 목록 · 보존 util 사본의 이름 대조. 0 이 아니면 b0 를 멈춘다",
            "scope": "이름으로 scripts/reil_c4*.py · scripts/reil_c5_pilot.py · scripts/reil_p0.py · tests/test_reil_c4*.py · tests/conftest.py (만든 때의 glob)",
            "files": files, "out_of_k_total": total, "get_context_calls": ctx,
            "util_copy": dict(file_id(UTIL_COPY), names=names),
            "missing_expected_new_files": missing,
            "counter_files_outside_scope": {"note": "계수기 · 자체 검증 파일은 이름 범위 밖 — spawn / forkserver 문맥 · os.kill · subprocess 를 일부러 쓴다 "
                                                    "(T16h 등) · 참고로만 남긴다", "files": counter},
            "verdict": "0 — 멈추지 않는다" if ok else "0 아님 — b0 를 멈춘다",
            "zero": ok}


if __name__ == "__main__":
    main()
