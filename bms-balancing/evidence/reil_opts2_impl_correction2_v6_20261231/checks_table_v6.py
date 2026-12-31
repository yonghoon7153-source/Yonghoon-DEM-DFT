"""2b 구현 요청서 v6 §4-12 의 표 — 판정기의 확인마다 답 (거부 · 보류) 과, 그렇게 답하는 근거 줄 (1저자 결정 AI3 · 원장 §231 · §232).

`거부` 로 둔 확인마다 '유효한 실행은 어긋난 기록을 낼 수 없다' 고 말하는 소스의 줄을 적고, `보류` 로 둔 확인마다 그렇게 말할 수 없는 까닭을 적는다. 이 스크립트가 보는 것:
  1. 판정 모형 (judge_model_v6.py) 을 실제로 돌려 모은 확인이 모두 표의 행 하나에 꼭 한 번씩 들어 있다 — 표에만 있는 확인도 없다
  2. 표의 답이 모형의 답과 같다 (보류인 확인의 까닭은 모형에 적힌 글을 그대로 쓴다)
  3. 근거 줄마다 적은 토막이 저장소의 그 파일 그 줄에 있다 — 최적화기의 줄은 --cobyqa 로 준 폴더에서 (sha256 이 요청서 §2 의 것일 때만), 아직 없는 코드는 --request 로 준 요청서의 그 절에서 본다
근거 줄이 정말 그 뜻인지는 사람이 읽어야 한다. 이 스크립트는 줄이 거기 있는지까지만 본다.

표준 라이브러리만 쓰고 커밋된 파일만 읽는다. venv · numpy · COBYQA · 시험 · 게이트를 부르지 않는다 (COBYQA 는 글자로만 읽는다).
usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_correction_v6_20261230/checks_table_v6.py [--cobyqa 폴더] [--request 파일] [--write]
    --cobyqa 폴더   scipy/_lib/cobyqa 폴더 — scipy/optimize/_minimize.py 도 거기서 찾는다 (없으면 그 줄은 보지 않았다고 적는다)
    --request 파일  §4-4 · §4-5 · §4-6 의 토막을 볼 요청서 (없으면 docs/ 의 v6)
    --write        CHECKS_v6.json 을 쓴다 (없으면 있는 것과 같은지 본다)"""
import hashlib
import importlib.util
import json
import multiprocessing
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
BMS = HERE.parents[1]
FILES = {"run": "reil_c4a_run.py", "mon": "reil_c4_monitor.py", "h": "reil_c4_h.py", "hb": "reil_c4_hb.py", "c5": "reil_c5_pilot.py", "launch": "reil_c4a_launch.py"}
OPTIMIZER = {"main": "c33d0cda", "problem": "4a23e09a", "models": "2c63e4d2", "framework": "94878a0a", "settings": "a207e24a", "minimize": "5afd3ecb"}      # sha256 의 앞 여덟 글자 (요청서 §2)
REQUEST = BMS / "docs" / "REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md"
S, O = "start_match", "options_binding"
REST = None                                                            # 그 이름의 자리 가운데 다른 행이 따로 적지 않은 것 모두

# 근거 줄이 기대는 전제 넷 — 줄만으로는 말할 수 없는 것이다
PREMISES = {"가": "단조 시계는 뒤로 가지 않고, 한 기기의 프로세스는 모두 같은 시계를 읽는다",
            "나": "같은 점을 같은 코드로 계산하면, 앞에서 무엇을 계산했든 같은 비트가 나온다. 메모리가 모자랄 때 `util_LFP.py` 나 라이브러리의 C 코드가 그것을 다른 오류나 값으로 바꾸지 않는 것까지다 (둘 다 열지 않았다 — 2026-12-08 의 재평가 5,141 번이 모두 비트까지 같았다)",
            "다": "한 작업자가 큐에 넣은 글은 넣은 차례로 도착한다",
            "라": "launcher 는 자식 하나만 띄우고, `run/` 에는 그 자식만 쓴다"}

# (항목, 번호, 이름, 자리, 까닭, 전제, 근거 줄 "파일:줄 :: 토막" …). 보류인 확인은 까닭을 비워 두고 모형의 글을 쓴다
ROWS = [
    # ---------------------------------------------------------------- 시작점 1 — 재료의 바이트
    (S, 1, "seal_manifest", REST, "읽은 봉인 MANIFEST 의 sha256 이 코드의 상수와 다르면 실행기가 시작하지 않는다 (상수는 이 구현이 새 봉인의 것으로 바꾼다)", "",
     "run:1700–1701 :: if seal_manifest_sha256 != SEAL_MANIFEST_SHA256:", "run:538–539 :: if _sha(c6_b) != seal_manifest_sha256:"),
    (S, 1, "arrays_manifest", REST, "읽은 배열 MANIFEST 의 sha256 이 코드의 상수와 다르면 시작하지 않는다", "",
     "run:549–550 :: if _sha(mb) != arrays_manifest_sha256:", "run:1739 :: arrays_manifest_sha256=ARRAYS_MANIFEST_SHA256"),
    (S, 1, "box_file", REST, "봉인 폴더의 파일이 봉인 MANIFEST 와 다르면 앞단 식별이 거부하고 시작하지 않는다", "",
     "c5:669–671 :: _sha((sealed / n).read_bytes()) != h:", 'run:1733–1734 :: not ident.get("ok")'),
    (S, 1, "npy_files", ("봉인 MANIFEST",), "배열 넷을 하나씩 봉인 MANIFEST 와 견주고, 다르면 시작하지 않는다", "", "run:543–546 :: got != c6[n]"),
    (S, 1, "npy_files", ("배열 MANIFEST",), "배열 넷을 하나씩 배열 MANIFEST 와 견주고, 다르면 시작하지 않는다", "", "run:555–557 :: != man[n]]"),
    (S, 1, "npy_files", ("상자 파일",), "봉인 폴더의 상자 파일과 배열 넷이 같은 봉인 MANIFEST 하나에 묶인다 — 어느 하나라도 다르면 시작하지 않는다", "",
     "c5:669–671 :: _sha((sealed / n).read_bytes()) != h:", "run:543–546 :: got != c6[n]"),
    (S, 1, "record_files", ("END_RECORD.json",), "끝 기록을 쓰고 다시 읽은 바이트의 sha256 을 run-a 의 마지막 줄에 적는다", "",
     'run:1915–1917 :: files.update(fr2["files"])', 'run:1928 :: "record": {"state": final_state, "files": files', "mon:385–395 :: if back != data:"),
    (S, 1, "record_files", REST, "파일마다 쓰고 다시 읽은 바이트의 sha256 을 끝 기록에 적는다 — 다시 읽은 것이 다르면 스스로 무효로 적는다 (STORE_A 는 다시 읽어 같을 때에만 그 이름을 붙인다)", "",
     "mon:385–395 :: if back != data:", "run:1490–1508 :: if tmp.read_bytes() != data:", 'run:1856 :: files[STORE_A_NAME] = pub["sha256"]', 'run:1886 :: files.update(fr1["files"])', 'run:1906 :: "records_before_end": {"files": dict(files)'),
    # ---------------------------------------------------------------- 시작점 2 — 미실행 규칙 · 중지 · ρ
    (S, 2, "waves_zero", REST, "wave 를 하나도 부르지 않는 길은 준비가 마감을 넘긴 것 하나이고, 그때는 빈 저장소가 그대로 적힌다. 준비가 마감 안이면 첫 wave 를 반드시 부른다", "",
     'run:1958 :: prep_exceeded = t_run0 > dl["D_prep"]', "run:1963 :: if not prep_exceeded:", "run:1955 :: store = hb.new_store()",
     'hb:997 :: "planned_units": [], "next_task_id": 0, "seq": 0}', "hb:1103–1105 :: out = runner(tasks, ctx, h.run_phase_a)", 'run:1905 :: "waves": rec["calls"]'),
    (S, 2, "planned_units", REST, "계획은 unit 표를 만드는 함수 하나에서 나오고, 단계 A 가 그 차례대로 적는다", "",
     'run:1802 :: "units": [u["unit"] for u in h.units()]', 'run:1966 :: stage["result"] = hb.stage_a(list(prep["units"])', 'hb:1092 :: store["planned_units"].append(u["unit"])'),
    (S, 2, "stop", ("마지막 줄에만",), "중지가 나면 남은 ρ 를 돌리지 않고 미실행으로 적는다 — wave 를 더 부르지 않으므로 뒤의 줄이 없다", "",
     "hb:1120 :: stopped=stop", "hb:1143 :: problems = [] if not stopped else [", "hb:1174 :: raise WaveStop("),
    (S, 2, "stop", ("끝 기록과 같음",), "줄에 적는 중지와 끝 기록에 적는 중지가 같은 변수에서 나온다", "", "run:1275–1276 :: self._persistent = first", 'run:1319 :: "persistent_stop": self._persistent,'),
    (S, 2, "stop", ("감시의 중지와 같음",), "감시가 중지를 돌려주면 그 글을 그대로 쓴다", "", "run:1263 :: first = sup_stop"),
    (S, 2, "stop", ("까닭이 있음",), "감시의 중지가 없으면, 사후 검사가 하나라도 실패한 때에만 그리고 그때는 반드시 중지를 만든다", "",
     "run:1264–1265 :: if first is None and fails:"),
    (S, 2, "not_run_reason", ("표 밖의 이름",), "미실행은 계획의 unit 을 차례로 보며 그 이름으로만 적는다", "", 'hb:1005–1007 :: store["not_run"][unit] = {"category": category, "reason": reason}',
     "hb:1097–1099 :: _set_not_run(store, u[\"unit\"], *nr)"),
    (S, 2, "not_run_reason", ("J_Vs",), "끝점 관문은 sha256 으로 묶인 P0 의 값만 보고, 그 값으로는 어느 행도 지나지 못한다 (2026-12-08 의 HEADER 에 열한 행 모두 거짓)", "",
     'hb:1011–1012 :: return "NOT_RUN:ENDPOINT_GATE"', 'h:514 :: "accepted": dev_a <= NU and dev_b <= NU', "run:1776 :: gates = gates_a(p0_doc)"),
    (S, 2, "not_run_reason", ("J_V · J_D",), "J_V 를 미실행으로 적는 길은 없고, J_D 는 자료의 마스크가 빌 때뿐이다 — sha256 이 다른 자료로는 시작하지 않고, 같은 자료로는 열한 행이 모두 돌았다", "나",
     'hb:1013–1016 :: return "NOT_RUN:JD_EMPTY_MASK"', "h:483–487 :: np.any(m)", 'run:600–601 :: raise _stop("입력 결속 불일치 (시작 전 거부) — "'),
    (S, 2, "not_run_reason", ("ρ",), "ρ 를 미실행으로 적는 자리는 셋이다. 둘은 앞 조건의 이름으로 적고, 나머지 하나는 그 행의 마스크가 빌 때인데 이 자료에는 그런 행이 없다 (J_D 와 같은 까닭)", "나",
     "hb:1139–1142 :: nr = _not_run_a(_unit_of(unit), ctx)",      'hb:1153 :: _set_not_run(store, unit, "NOT_RUN:RHO_PRECONDITION", reason)', 'hb:1160 :: _set_not_run(store, unit, "NOT_RUN:RHO_PRECONDITION", reason)'),
    (S, 2, "valid_value", REST, "값이 유한하지 않은 행은 증인이 `valid` 가 되지 못하고, ρ 의 값은 두 성분이 다 유한해야 유한하다", "",
     "h:631–633 :: if value is None or not math.isfinite(value) or residuals is None:", 'h:478–479 :: return float("nan")'),
    (S, 2, "rho_not_run_without_cause", REST, "앞 wave 의 중지 · 선행 미완 · 분모가 유한한 양수가 아님 — 이 셋 밖에는 ρ 를 미실행으로 적지 않는다 (넷째 자리인 빈 마스크에서는 J_D 도 돌지 않았으므로 선행 미완이다)", "",
     "hb:1139–1142 :: nr = _not_run_a(_unit_of(unit), ctx)",      "hb:1143–1161 :: if problems:", "hb:1143–1161 :: if den is None:"),
    (S, 2, "rho_run_without_precondition", REST, "그 셋 가운데 하나라도 있으면 그 ρ 의 wave 를 부르기 앞에 미실행으로 적고 돌아간다", "",
     "hb:1143–1161 :: if problems:", "hb:1143–1161 :: if den is None:"),
    (S, 2, "rho_denominators", ("값",), "분모는 앞 wave 두 unit 의, 증인이 `valid` 인 행 가운데 가장 작은 값이다", "",
     "hb:1157 :: den = h.rho_denominators(sums, row)", 'h:914 :: "J0": best["value"] if best else None', 'h:927 :: return float(sv["J0"]), float(sd["J0"])'),
    (S, 2, "rho_denominators", ("이름",), "분모는 ρ 의 wave 를 부른 바로 뒤에, 부른 것마다 적는다", "", 'hb:1167 :: store["rho_denominators"][unit] = list(den)'),
    (S, 2, "rho_value", REST, "ρ 의 값은 두 성분을 분모로 나눈 것 가운데 큰 것이고, 성분 하나라도 유한하지 않으면 NaN 이다", "",
     'h:723 :: return rho(jv, jd, den[0], den[1]), {"J_V": jv, "J_D": jd}', "h:478–480 :: return max(float(jv) / float(jhat_v), float(jd) / float(jhat_d))"),
    # ---------------------------------------------------------------- 시작점 3 — 계획
    (S, 3, "next_task_id", REST, "작업 번호는 부른 wave 의 작업 수만큼만 늘어난다", "", 'hb:420–423 :: store["next_task_id"] += n', "hb:1104 :: start_id=_tids(store", "hb:1164 :: start_id=_tids(store"),
    # ---------------------------------------------------------------- 시작점 4 — 감시 기록
    (S, 4, "line_count", REST, "wave 를 부를 때마다 줄 하나를 쓴다 — 수가 다르면 스스로 무효로 적는다", "",
     "run:1055 :: self._calls += 1", "run:1269 :: ok, err = self._write_line(line)", 'run:1119 :: ok, err = self._write_line({"wave": wave', "run:1308–1309 :: if lines != self._calls:"),
    (S, 4, "line_plan", REST, "여섯 칸은 그 wave 의 계획에서 그대로 베끼고 (작업자는 작업 번호를 4 로 나눈 나머지다), wave 의 번호는 부를 때마다 하나씩 센다", "",
     "run:1055–1056 :: wave = self._calls", "run:1061 :: ident = _wave_identity(tasks, now, remaining)", 'run:901–906 :: "n_tasks": len(tasks)', 'h:698–709 :: "worker": tid % n_workers'),
    (S, 4, "called_line", ("구조 목록이 있음",), "감시가 돌려준 것에 그 목록이 없으면 사후 검사가 실패로 적고 실행이 무효가 된다", "",
     'run:1190–1192 :: fail("P2", "missing_key", key=k)', "run:1303–1305 :: bad = Counter(", 'mon:363–367 :: "structural": ev["structural"]'),
    (S, 4, "called_line", REST, "부른 wave 의 줄은 이 한 자리에서 이 칸들로만 짓고, 까닭 칸은 늘 비운다", "",
     'run:1266–1268 :: line = {"wave": wave, "supervise_called": True, "reason": None, **ident, "limits": limits,'),
    (S, 4, "uncalled_line", ("까닭 = 중지",), "부르지 않는 까닭은 남은 시간이 모자란 것 하나이고, 그 글이 곧 중지다 (중지가 이미 난 뒤에는 wave 를 넘기지 않는다)", "",
     "run:1110–1114 :: self._persistent = why", "hb:1143 :: problems = [] if not stopped else ["),
    (S, 4, "uncalled_line", ("행이 모두 시작 안 함",), "부르지 않은 wave 의 작업은 모두 `NOT_STARTED` 로 적는다", "", 'run:1115 :: "state": "NOT_STARTED"'),
    (S, 4, "uncalled_line", REST, "부르지 않은 wave 의 줄은 이 한 자리에서 이 칸들로만 짓는다", "", 'run:1119–1120 :: "global_stop_returned": stop})', 'run:1119 :: "supervise_called": False'),
    (S, 4, "line_time", ("남은 시간",), "남은 시간은 측정 마감에서 그 줄의 시작을 뺀 것이다", "", "run:1060 :: remaining = self.d_meas - now", "run:1061 :: ident = _wave_identity(tasks, now, remaining)"),
    (S, 4, "line_time", ("부르는 조건",), "부를지는 남은 시간 하나로 정한다 (중지가 이미 난 뒤에는 wave 를 넘기지 않는다)", "", "run:1063 :: remaining <= self.min_remaining_s:"),
    (S, 4, "line_time", ("차례",), "시각은 모두 같은 시계로, 이 차례로 잰다", "가", "run:1059 :: now = self.clock()", "run:1174 :: t_ret = self.clock()", "run:1969 :: t_rec0 = t_run0 if prep_exceeded else clock()"),
    (S, 4, "missing_stop", ("구조 사건",), "감시는 구조 사건을 읽은 바퀴에서 멈추고, 넷이 모두 끝을 알렸을 때에만 중지 없이 돌아온다 — 작업의 구조 사건을 보낸 작업자는 끝을 알리지 않는다 (끝을 알리는 바로 그 줄에서 난 메모리 오류는 7 의 `entry_task` 에서 보류로 뺀다)", "",
     'mon:286–289 :: if ev["structural"]:', 'mon:336–342 :: == n_workers:', "mon:182–185 :: return", 'mon:187–190 :: q.put(("structural", None,'),
    (S, 4, "missing_stop", ("끝나지 않은 작업",), None, "", 'mon:336–342 :: == n_workers:', 'mon:186 :: q.put(("done", tid, _jsonable(row)))', 'mon:211 :: "작업자가 끝난 뒤 남은 작업"'),
    (S, 4, "unit_verdict", ("이름",), "그 wave 의 unit 을 차례로 돌며 하나씩 적는다", "", "run:1236 :: for u in order:"),
    (S, 4, "unit_verdict", ("미완 표시",), "끝나지 않은 행이 있을 때에만 그렇게 적는다", "", 'run:1132–1133 :: return "INCOMPLETE", {}'),
    (S, 4, "unit_verdict", ("행의 시각",), "다 끝난 unit 의 판정은 행에 적힌 시작과 끝에서 계산한다", "", 'run:1137–1141 :: verdict = "EXCEEDED_900" if span > self.unit_limit_s else "WITHIN_900"'),
    (S, 4, "unit_verdict", ("P4",), "그 unit 의 행에 P4 실패가 없을 때에만 참이다", "", 'run:1240 :: p4_ok = not any(f["check"] == "P4" and f["unit"] == u for f in fails)'),
    (S, 4, "unit_verdict", ("900 s 바로 아래",), None, "", 'run:1137–1141 :: verdict = "EXCEEDED_900" if span > self.unit_limit_s else "WITHIN_900"'),
    (S, 4, "post_checks", ("목록",), "사후 검사의 결과는 늘 목록으로 적는다", "", "run:1176 :: fails = []", "run:1266–1268 :: \"post_checks\": fails"),
    (S, 4, "post_checks", ("P4",), "끝난 행마다 다시 보고, 걸린 것을 모두 적는다", "", 'run:1227–1228 :: fail("P4", item, task_id=tid, unit=u, **val)'),
    (S, 4, "post_checks", ("P5",), "900 s 를 넘은 unit 과 말할 수 없는 unit 을 모두 적고 나머지는 적지 않는다", "", 'run:1238–1239 :: fail("P5", verdict, unit=u, **info)'),
    (S, 4, "row_reason", REST, "끝나지 않은 행의 까닭은 그 wave 를 멈춘 글이다. 중지 없이 끝난 wave 의 시작 안 한 행에는 정해진 글 (\"작업자가 끝난 뒤 남은 작업\") 이 적힌다 (그런 기록은 앞의 `missing_stop` 에서 이미 보류다)", "",
     'mon:205 :: "interrupt_reason": reason}', 'mon:211 :: "interrupt_reason": reason or', 'run:1115 :: "interrupt_reason": why}'),
    (S, 4, "call_counts", REST, "부를 때마다 하나씩 센 것이고, 줄의 수는 파일을 다시 읽어 센다", "",
     "run:1055 :: self._calls += 1", "run:1153 :: self._supervise_calls += 1", 'run:1319 :: return {"calls": self._calls, "supervise_calls": self._supervise_calls, "supervisor_lines": lines', 'run:1905 :: "waves": rec["calls"]'),
    # ---------------------------------------------------------------- 시작점 5 — 행의 신원과 순서
    (S, 5, "unit_set", REST, "부른 wave 의 unit 만, 그리고 모두 저장한다", "", 'hb:1108 :: store["phase_a"][u["unit"]] = by.get(u["unit"], [])', 'hb:1166 :: store["phase_a"][unit] = out["states"]'),
    (S, 5, "task_order", REST, "감시는 계획의 차례대로 작업마다 상태 하나를 돌려준다 — 빠지거나 겹치면 사후 검사가 실패다", "",
     "mon:196 :: for task in tasks:", 'hb:1052 :: out.setdefault(by[s["task_id"]], []).append(s)', 'run:1214–1218 :: fail("P3", "missing", task_id=tid'),
    (S, 5, "row_state", REST, "행의 상태를 적는 자리는 넷이고 이름은 셋이다", "", 'run:1115 :: "state": "NOT_STARTED"', 'mon:200–211 :: "state": "COMPLETED"', 'mon:200–211 :: "state": "STARTED_INTERRUPTED"', 'mon:200–211 :: "state": "NOT_STARTED"'),
    (S, 5, "row_form", REST, "끝나지 않은 두 상태의 칸은 그 자리에서 정해지고, 부분 기록은 시작한 행에만 붙는다", "",
     'mon:203–207 :: row["structural_partial"] = partial[tid]', 'mon:210–211 :: "t_start_rel": None,'),
    (S, 5, "row_identity", REST, "행의 신원 여덟 칸은 계획에서 베낀다. 그 가운데 셋 (`run_id` · `x0` · `unit`) 은 실행기가 저장하기 앞에 계획과 다시 견줘 다르면 무효로 적는다", "",
     "h:751 :: _ROW_KEYS",      "h:815–817 :: row = {k: task[k] for k in _ROW_KEYS}", 'run:1353–1363 :: errs.append(("run_id_mismatch"', 'run:1410–1411 :: row_errs.append(("unit_mismatch"'),
    (S, 5, "rows_copy", REST, "ROWS_A 의 행은 저장소의 행을 그대로 이어 붙인 것이다", "", 'run:1830 :: rows = [r for u in store["phase_a"]', 'run:1869 :: "ROWS_A.json": {"rows": rows, "n_rows": len(rows)'),
    # ---------------------------------------------------------------- 시작점 6 — 완료 행의 시작점과 결과 칸
    (S, 6, "start_type", REST, "다섯 칸은 행을 만들 때 한 함수가 적고, 실행기가 저장하기 앞에 같은 식으로 다시 구해 다르면 실행 전체를 무효로 적는다", "",
     "§4-4 :: row.update(predict_start(", "§4-5 :: start_mismatch"),
    (S, 6, "start_value", REST, "위와 같다", "", "§4-4 :: row.update(predict_start(", "§4-5 :: start_mismatch"),
    (S, 6, "eval_count", REST, "평가는 부를 때마다 하나씩 세고, 최적화기는 maxfev 번을 넘겨 부르지 않는다", "",
     'h:822–825 :: count["n"] += 1', 'h:848 :: row.update(n_eval=count["n"]', "main:1426–1427 :: raise MaxEvalError"),
    (S, 6, "first_call", REST, "첫 평가의 점을 그 자리에서 적고, 실행기가 예측과 견줘 다르면 무효로 적는다", "", '§4-4 :: row["x_first"] = [float(v) for v in x]', "§4-5 :: start_mismatch"),
    (S, 6, "first_call_note", REST, "첫 평가의 점을 적을 때 까닭 칸을 비운다", "", '§4-4 :: row["x_first_note"] = None', "§4-5 :: start_unobserved"),
    (S, 6, "no_call_termination", REST, "평가 없이 돌아온 행은 오류로 끝난 것뿐이다 — 아니면 실행기가 무효로 적는다", "", "run:1340–1341 :: elif not (_is_int(n) and n > 0):"),
    (S, 6, "no_call_value", REST, "행을 만들 때 비워 두고, 첫 평가에서만 채운다", "", '§4-4 :: row.update(x_first=None, x_first_note="fun 이 한 번도 불리지 않았다")'),
    (S, 6, "no_call_note", REST, "행을 만들 때 그 글을 넣고, 첫 평가에서만 비운다", "", '§4-4 :: row.update(x_first=None, x_first_note="fun 이 한 번도 불리지 않았다")'),
    (S, 6, "no_call_error", REST, "`fun` 안이나 그 뒤에서만 날 수 있는 오류다. 세기 앞의 `fun` 안에서 날 수 있는 것은 메모리 오류뿐이고, 그것은 행으로 남지 않고 전체를 멈춘다", "",
     "h:824–828 :: v = _evaluate(", "h:672 :: local = not isinstance(exc, c5.STRUCTURAL) and (", "c5:73 :: STRUCTURAL = (MemoryError, OSError, KeyboardInterrupt, SystemExit, RecursionError)"),
    (S, 6, "no_call_warnings", REST, "첫 평가 앞에 날 수 있는 경고는 모르는 옵션의 것뿐이다", "",
     'h:836–841 :: warnings.simplefilter("always")', "main:1076 :: Unknown option:", "main:1418 :: Unknown constant:"),
    (S, 6, "row_result", ("",), "오류를 받은 행은 그 열넷을 한꺼번에 비우고, 돌아온 행은 한꺼번에 채운다", "",
     'h:849–863 :: row.update(termination="solver_error", witness="invalid:SOLVER_ERROR", x=None', "h:853–855 :: status=int(res.status), message=str(res.message)"),
    (S, 6, "row_result", ("목적함수의 조각",), "성분을 돌려주는 목적함수는 둘이고, 그 가운데 J_Vs 는 이 자료에서 돌지 않는다 (시작점 2 의 `not_run_reason`)", "", "h:714–716 :: rec = j_vs(util, x, model, hc", "h:712–723 :: return jv, None", 'h:723 :: {"J_V": jv, "J_D": jd}'),
    (S, 6, "row_result", ("끝난 까닭",), "상태 번호 · 글 · 종류를 한 함수가 짝지어 적고, 짝지을 수 없는 끝은 전체를 멈춘다. '수렴' 은 반경이 마지막 값까지 준 뒤에만 나오고, 한 번에 줄이는 정도가 정해져 있다. 최적화기가 제약을 재는 좌표는 옮기고 늘린 것뿐이라, 다시 잰 것과는 반올림만큼만 다르다", "",
     'c5:187–194 :: return "unclassified"', "main:1441–1470 :: result.success = success", "main:1447–1449 :: success = success and maxcv <= options[Options.FEASIBILITY_TOL]", 'h:868–872 :: if row["termination"] == "unclassified":',
     "main:807–812 :: if framework.resolution <= options[Options.RHOEND]:", "framework:1090–1106 :: self.resolution = options[Options.RHOEND]", "problem:736–751 :: self._linear.a_ub @ np.diag(self._scaling_factor)"),
    (S, 6, "row_result", ("돌려준 점",), "처음 아홉 점은 시작점 · 상자 · 반경으로만 정해지고, 최적화기는 평가한 점을 하나씩 목록에 걸러 넣어 어떤 까닭으로 끝나든 거기서 고른 점을 돌려준다 — 그 아홉 점의 값이 무엇이었든 이 행이 나올 수 없는 것만 어긋난 것으로 본다. 제약은 축척한 d_P · d_N 으로만 재고 그 셈은 수의 차례를 지키므로, 뒤에 평가한 점의 두 수가 아홉의 어느 점의 것보다 덜 어긴 쪽이 아니면 그 점보다 덜 어겼을 수 없다. NaN 뿐이던 목록에 처음 드는 값의 점은 그 앞의 모든 점보다 덜 어긴 것이라, 그 값이 돌려준 값보다 나쁘지 않으면 돌려준 점은 그 앞의 모든 점보다도 덜 어겨야 한다", "",
     "problem:819–873 :: fun_val < fun_filter or maxcv_val < maxcv_filter", "problem:1192–1296 :: def best_eval(", "main:1441–1475 :: x, fun, maxcv = pb.best_eval(penalty)", "models:33–91 :: self.xpt[k - 1, k] = options[Options.RHOBEG]", "settings:75 :: Options.FILTER_SIZE.value: sys.maxsize", "problem:1130–1148 :: return self._orig_bounds.project(x_full)",
     "problem:742–749 :: self._linear.a_ub @ np.diag(self._scaling_factor)", "problem:809 :: maxcv_val = self.maxcv(x, cub_val, ceq_val)"),
    (S, 6, "row_result", ("칸의 이름",), "행의 칸은 이 함수 하나가 넣는 것이 전부이고 (라벨만 실패한 행에 하나 더), 상태와 시작한 때는 감시가 붙인다. 재평가가 실패한 행에서는 라벨을 세지 않는다", "",
     'mon:199–201 :: "t_start_rel": rel',      "h:815–877 :: row = {k: task[k] for k in _ROW_KEYS}", "h:795 :: if rerr is None and resid is not None:", 'h:791–803 :: out.update(lab)', "§4-4 :: row.update(predict_start("),
    (S, 6, "row_result", ("두 번 적힌 수",), "평가 수는 최적화기와 우리가 따로 센 같은 수이고, 두 값은 같은 점을 같은 코드로 계산한 것이다 (끝자리가 갈리는 네 좌표는 아래의 보류로 뺀다)", "나",
     "h:853–855 :: nfev=int(getattr(res, \"nfev\", -1))", "h:781 :: value, comp = _evaluate(task, ctx, np.asarray(x, dtype=float)", "problem:806 :: x_full = self.build_x(x)", "main:1471 :: result.x = pb.build_x(x)"),
    (S, 6, "row_result", ("재평가의 오류",), "최적화기가 이미 값을 얻은 점을 같은 코드로 다시 계산하므로 오류가 나지 않는다 (끝자리가 갈리는 네 좌표는 아래의 보류로 뺀다)", "나",
     "h:781 :: value, comp = _evaluate(task, ctx, np.asarray(x, dtype=float)", "problem:806 :: x_full = self.build_x(x)", "main:1471 :: result.x = pb.build_x(x)"),
    (S, 6, "row_result", ("끝자리 좌표의 두 수",), None, "", "problem:736–737 :: self._scaling_factor = 0.5 * (self._bounds.xu - self._bounds.xl)", "problem:1146–1148 :: return self._orig_bounds.project(x_full)"),
    (S, 6, "row_result", ("값이 없던 행",), None, "", "problem:901–905 :: fun_val = max(min(fun_val, BARRIER), -BARRIER)", "framework:1061–1062 :: self.radius *= self._constants[Constants.DECREASE_RADIUS_FACTOR]",
     "main:785–799 :: ill_conditioned", "models:568–571 :: ill_conditioned = ~np.all(large_eig_values, 0)", "main:1447 :: success = success and np.isfinite(fun) and np.isfinite(maxcv)", 'c5:187–194 :: return "unclassified"', 'h:868–872 :: if row["termination"] == "unclassified":'),
    (S, 6, "row_result", ("끝자리 좌표의 재평가 오류",), None, "", "problem:1146–1148 :: return self._orig_bounds.project(x_full)", "h:781 :: value, comp = _evaluate(task, ctx, np.asarray(x, dtype=float)"),
    (S, 6, "row_type", ("수와 점",), "형을 바꿔 적는 자리가 한 곳씩이다. 점은 [−1, 1] 에 넣은 축척한 좌표에 0 이 아닌 수를 더해 상자로 되돌린 것이라, 좌표마다 그것을 내는 축척한 좌표가 있고 상자 안이며 −0.0 이 없다. 처음 아홉 점 뒤로는 반복마다 많아야 두 번 평가한다 (셋째 자리는 비선형 제약이 있을 때에만 온다)", "",
     "problem:736–737 :: self._scaling_shift = 0.5 * (self._bounds.xu + self._bounds.xl)", 'main:683 :: pb.type == "nonlinearly constrained"',
     "h:853–855 :: nfev=int(getattr(res, \"nfev\", -1))", 'h:829–830 :: count["nonfinite"] += 1', "h:877 :: cpu=time.process_time() - c0", "problem:1130–1148 :: return self._orig_bounds.project(x_full)",
     "problem:1292–1296 :: self.bounds.project(x_filter[i, :])", "main:1446 :: x, fun, maxcv = pb.best_eval(penalty)", "main:1471 :: result.x = pb.build_x(x)",
     "models:655–677 :: for k in range(options[Options.NPT]):", "main:650 :: = _eval(", "main:840 :: = _eval("),
    (S, 6, "row_type", ("오류의 꼴",), "오류를 적는 함수가 하나이고, 추적 줄도 거기서 `파일:줄:함수` 로 만든다. 행에 남는 것은 그들 코드에서 난 오류뿐이다", "",
     "h:672–674 :: local = not isinstance(exc, c5.STRUCTURAL) and (", 'h:655–675 :: "traceback": [f"{Path(fr.filename).name}'),
    (S, 6, "row_type", ("오류의 이름",), None, "", "c5:73 :: STRUCTURAL = (MemoryError, OSError, KeyboardInterrupt, SystemExit, RecursionError)", "h:672–676 :: \"type\": type(exc).__name__",
     "main:525–576 :: except np.linalg.LinAlgError:", "problem:1213–1215 :: self.x0"),
    (S, 6, "row_type", ("경고의 수",), "여섯 칸은 경고를 하나씩 세는 상자 하나에서 나온다", "", "h:1053–1083 :: self.n_total += 1"),
    (S, 6, "row_type", ("제곱근의 크기",), None, "", "h:468–471 :: return float(np.sqrt(f[1])), float(np.sqrt(f[3]))", "h:590 :: val = float(np.sqrt(np.mean((v_sim - v_exp) ** 2)))"),
    (S, 6, "row_type", ("프로세서 시간",), None, "", "h:877 :: cpu=time.process_time() - c0", "h:814 :: t0, c0 = time.monotonic(), time.process_time()"),
    (S, 6, "row_type", ("경고와 평가 수",), None, "", "h:1053–1083 :: self.n_total += 1"),
    (S, 6, "row_witness", ("잔차 · 등급 · 활성 경계",), "셋은 적힌 점과 상자만으로 정확한 유리수 계산이 정한다", "", "h:598–652 :: by = [max(F(a) - v, v - F(b), F(0))"),
    (S, 6, "row_witness", ("증인",), "증인은 종료 · 값 · 등급에서 한 함수가 정한다", "", 'h:624–633 :: return "invalid:SOLVER_ERROR"'),
    # ---------------------------------------------------------------- 시작점 7 — 부분 기록과 구조 사건
    (S, 7, "entry_task", ("그 wave 의 작업",), "사건의 번호는 하던 작업의 번호다", "", 'mon:172 :: tid = task["task_id"]', 'mon:183 :: q.put(("structural", tid, {'),
    (S, 7, "entry_task", ("번호의 형",), "번호가 없는 사건은 null 이고 나머지는 계획의 정수다", "", 'mon:172 :: tid = task["task_id"]', 'mon:189 :: q.put(("structural", None,'),
    (S, 7, "entry_task", ("번호 없는 항목의 꼴",), "번호 없는 사건을 적는 자리는 둘이다 — 규칙의 예외와 작업자 자신의 예외. 어느 쪽도 부분 기록이 없다", "",
     'mon:232 :: ev["structural"].append({"task_id": None', 'mon:189 :: q.put(("structural", None, {"kind": "structural", "origin": "worker"'),
    (S, 7, "entry_task", ("규칙의 사건은 맨 앞에 하나",), "구조 사건이 있으면 규칙을 부르기 앞에 멈추고, 규칙의 사건이 나면 그 자리에서 멈춘다", "",
     'mon:286–289 :: if ev["structural"]:', "mon:315–318 :: reason = apply_rule(stop_rule"),
    (S, 7, "entry_task", ("마지막 말 뒤의 메모리 오류",), None, "", 'mon:182–190 :: q.put(("structural", None,'),
    (S, 7, "entry_form", ("번호 없는 사건",), "두 자리가 넣는 칸이 정해져 있다", "", 'mon:189–190 :: "origin": "worker"', 'mon:232–233 :: "stage": "stop_rule",'),
    (S, 7, "entry_form", ("작업의 사건",), "오류를 적는 함수 하나의 여섯 칸에 부분 기록과 시각을 더한 것이다 (우리 코드가 스스로 세우는 두 중지도 같은 여섯 칸이다)", "",
     'h:857–858 :: "type": "OptimizeWarning"', 'h:869–871 :: "type": "UnclassifiedTermination"',
     'mon:183–184 :: "partial": _jsonable(s.partial), "t": clock()}))', 'h:674–675 :: return {"kind": "local" if local else "structural"'),
    (S, 7, "entry_form", ("오류의 이름",), None, "", "h:672–676 :: \"type\": type(exc).__name__", "c5:73 :: STRUCTURAL = (MemoryError, OSError, KeyboardInterrupt, SystemExit, RecursionError)"),
    (S, 7, "entry_partial", REST, "작업의 사건에는 부분 기록을 늘 싣는다 — 없으면 실행기가 무효로 적는다", "", 'mon:184 :: "partial": _jsonable(s.partial)', "§4-5 :: partial_entry"),
    (S, 7, "pair", ("두 사본이 같음",), "행의 사본은 사건의 것을 그대로 붙인 것이다", "", 'mon:194 :: partial = {s.get("task_id"): s["partial"]', 'mon:206–207 :: row["structural_partial"] = partial[tid]'),
    (S, 7, "pair", ("중지 오류",), "부분 기록의 중지 오류와 사건의 여섯 칸은 같은 것을 두 번 적은 것이다", "", 'h:747 :: part["stop_error"] = info'),
    (S, 7, "pair", ("행마다 항목 하나",), "작업자는 구조 사건을 보내면 바로 끝난다 — 한 작업의 사건은 하나다", "", "mon:182–185 :: return", "§4-5 :: partial_pair"),
    (S, 7, "partial_identity", REST, "부분 기록은 만들던 행의 사본이고, 행의 신원은 계획에서 베낀다", "", 'h:740 :: part = dict(acc.get("row") or {})', "h:815–817 :: row = {k: task[k] for k in _ROW_KEYS}", "§4-5 :: partial_identity"),
    (S, 7, "partial_start_type", REST, "완료 행과 같은 함수가 같은 자리에서 적는다", "", "§4-4 :: row.update(predict_start(", "§4-5 :: start_mismatch"),
    (S, 7, "partial_start_value", REST, "위와 같다", "", "§4-4 :: row.update(predict_start(", "§4-5 :: start_mismatch"),
    (S, 7, "partial_eval_count", REST, "완료 행과 같은 세기이고, 부분 기록에 그 수를 그대로 싣는다", "", 'h:742–743 :: part.update(n_eval=count["n"], n_nonfinite=count["nonfinite"])', "main:1426–1427 :: raise MaxEvalError"),
    (S, 7, "partial_eval_bound", REST, "세자마자 알리므로, 알리다가 실패한 그 하나 말고는 두 수가 같다", "",
     'h:825–827 :: progress(count["n"])', "mon:176 :: prog[tid] = n", 'mon:204 :: "n_eval_observed": f"≥ '),
    (S, 7, "partial_first_call", REST, "완료 행과 같다", "", '§4-4 :: row["x_first"] = [float(v) for v in x]', "§4-5 :: start_mismatch"),
    (S, 7, "partial_first_call_note", REST, "완료 행과 같다", "", '§4-4 :: row["x_first_note"] = None', "§4-5 :: start_unobserved"),
    (S, 7, "partial_no_call_value", REST, "완료 행과 같다", "", '§4-4 :: row.update(x_first=None, x_first_note="fun 이 한 번도 불리지 않았다")'),
    (S, 7, "partial_no_call_note", REST, "완료 행과 같다", "", '§4-4 :: row.update(x_first=None, x_first_note="fun 이 한 번도 불리지 않았다")'),
    (S, 7, "partial_no_call_error", ("",), "`fun` 안이나 그 뒤에서만 날 수 있는 오류다 (메모리 오류는 아래의 보류로 뺀다)", "", "h:824–828 :: v = _evaluate("),
    (S, 7, "partial_no_call_error", ("세기 앞의 메모리 오류",), None, "", 'h:822–825 :: count["n"] += 1', "c5:73 :: STRUCTURAL = (MemoryError"),
    (S, 7, "partial_no_call_warnings", REST, "완료 행과 같다", "", 'h:836–841 :: warnings.simplefilter("always")', "main:1076 :: Unknown option:", "main:1418 :: Unknown constant:"),
    (S, 7, "partial_type", ("수와 경고",), "평가 수의 두 칸은 함께, 경고의 여섯 칸도 함께 있거나 없다 (최적화기를 부르기 앞에 멈춘 것만 없다 · 메모리 오류로 끊긴 것은 아래의 보류로 뺀다)", "", "h:742–746 :: part.update(box.fields())", "h:1053–1083 :: self.n_total += 1"),
    (S, 7, "partial_type", ("돌려받은 칸",), "최적화기가 돌아온 뒤에만 여덟 칸을 한꺼번에 채운다 — 어디서 멈췄는지로 있을지 없을지가 정해지고, 채운 것은 완료 행의 `row_result` · `row_type` 과 같은 까닭으로 서로 맞는다 (메모리 오류로 끊긴 것은 아래의 보류로 뺀다)", "",
     "h:849–863 :: row.update(termination=\"solver_error\"", "h:837–873 :: status=int(res.status), message=str(res.message)", "main:1441–1475 :: x, fun, maxcv = pb.best_eval(penalty)"),
    (S, 7, "partial_type", ("시작한 때",), "시작을 알린 뒤에 행의 시계를 재고, 사건은 그 뒤에 적는다", "가",
     'mon:173 :: q.put(("start", tid, {"worker": wid, "t": clock()}))', "h:814 :: t0, c0 = time.monotonic(), time.process_time()"),
    (S, 7, "partial_type", ("메모리 오류로 끊긴 칸",), None, "", "h:1053–1083 :: self.n_total += 1", "h:742–746 :: part.update(box.fields())", "h:853–855 :: status=int(res.status), message=str(res.message)"),
    (S, 7, "partial_type", ("오류의 이름",), None, "", "h:672–676 :: \"type\": type(exc).__name__", "c5:73 :: STRUCTURAL = (MemoryError, OSError, KeyboardInterrupt, SystemExit, RecursionError)",
     "main:525–576 :: except np.linalg.LinAlgError:"),
    (S, 7, "partial_type", ("경고와 평가 수",), None, "", "h:1053–1083 :: self.n_total += 1"),
    (S, 7, "structural_missing", REST, "그 머리의 까닭은 구조 사건이 있을 때에만 적는다", "", 'mon:286–288 :: reason = f"구조 오류: ', 'mon:232–234 :: return f"구조 오류: '),
    (S, 7, "structural_reason", REST, "그 글은 첫 사건의 칸으로 짓는다", "", 'mon:286–288 :: s = ev["structural"][0]', 'mon:232–234 :: return f"구조 오류: '),
    (S, 7, "twin_rows", ("처음 아홉 평가",), "처음 아홉 점은 시작점 · 상자 · 반경으로만 정해지고 평가는 그 점과 자료 행만 본다 (거기서 난 선형대수 오류는 최적화기가 스스로 끝내고, 나머지 오류는 그대로 올라온다)", "나",
     "main:567–573 :: ExitStatus.LINALG_ERROR,", "models:33–91 :: options[Options.RHOBEG", "models:655–677 :: for k in range(options[Options.NPT]):", "h:717 :: jv, jd = jv_jd(util, x, model, hc)"),
    (S, 7, "twin_rows", ("처음 아홉 점",), "처음 아홉 점의 값은 같은 점 · 같은 자료 행이면 어느 행에서나 같고, ρ 는 두 성분 가운데 하나라도 유한하지 않으면 NaN 이다 — 그 아홉 점의 값이 무엇이었든 이 행들이 함께 나올 수 없는 것만 어긋난 것으로 본다. 오류로 끝난 행은 마친 점까지만 말한다 — 아홉을 마치기 앞에 돌아온 부분 기록도 그렇고 (하나만 마친 것은 보지 않는다. 반복을 시작하기 앞에 돌아올 때는 벌점이 0 이라, 간격을 어긴 점끼리는 더 어겼어도 값이 작은 쪽이 돌아온다), util 안에서 멈춘 평가는 마치지 못한 것이다. 뒤에 평가한 점이 덜 어겼는지와 목록에 처음 드는 값은 6 의 '돌려준 점' 과 같다 (두 성분이 유한한데 비가 넘친 것은 아래의 보류로 뺀다). 그 점의 값을 같은 자료 행의 다른 칸이 말하면 그 값으로 놓는다 — 돌려받은 뒤에 멈춘 작업의 부분 기록이 적은 것도 그런 칸이고, 비만 알면 비가 유한할 때 두 성분도 유한하고 저마다 비에 분모를 곱한 것보다 크지 않다 (나눗셈과 곱셈의 반올림만큼 넉넉히 본다)", "나",
     "problem:742–749 :: self._linear.a_ub @ np.diag(self._scaling_factor)", "problem:809 :: maxcv_val = self.maxcv(x, cub_val, ceq_val)", 'h:854–855 :: fun=float(res.fun)', "h:474–480 :: return max(float(jv) / float(jhat_v), float(jd) / float(jhat_d))", "main:565–576 :: except np.linalg.LinAlgError:", "problem:1250–1252 :: fun_filter[finite_idx] + penalty * maxcv_filter[finite_idx]", "models:655–677 :: for k in range(options[Options.NPT]):", "problem:819–873 :: fun_val < fun_filter or maxcv_val < maxcv_filter", "problem:1192–1296 :: def best_eval(", "main:1441–1475 :: x, fun, maxcv = pb.best_eval(penalty)",
     "h:468–471 :: return float(np.sqrt(f[1])), float(np.sqrt(f[3]))", 'h:474–480 :: return float("nan")', "h:823–831 :: if not math.isfinite(v):"),
    (S, 7, "twin_rows", ("넘친 비",), None, "", "h:468–471 :: return float(np.sqrt(f[1])), float(np.sqrt(f[3]))", "h:474–480 :: return max(float(jv) / float(jhat_v), float(jd) / float(jhat_d))"),
    (S, 7, "twin_rows", ("불리지 않음",), None, "", "minimize:1113–1117 :: raise ValueError(msg) from e", 'h:840–841 :: res = minimize(fun, np.asarray(prob["x0"], dtype=float)'),
    (S, 7, "twin_rows", ("같은 점의 값",), "점이 비트까지 같으면 다시 계산한 값과 라벨도 같다. ρ 의 두 성분은 J_V · J_D 의 값과 같은 함수가 함께 계산한다. 재평가가 실패했으면 같은 목적함수의 같은 점에서도 실패한다. 돌려받은 뒤에 멈춘 작업의 부분 기록은 최적화기가 적은 값을 남긴다 — 끝자리가 갈리는 좌표에 놓인 점이 아니면 (평가가 아홉을 넘지 않았으면 거기서도) 바로 그 점의 값이고, ρ 면 두 성분을 저마다의 분모로 나눈 것 가운데 큰 쪽이다 (하나라도 유한하지 않으면 NaN). 재평가의 칸까지 적은 뒤에 멈췄으면 다시 계산한 값과 두 성분도 남고, 그것은 늘 바로 그 점의 것이다", "나",
     'h:737–748 :: part = dict(acc.get("row") or {})', 'h:854–855 :: fun=float(res.fun)', "h:780–791 :: value, comp = _evaluate(task, ctx, np.asarray(x, dtype=float)", "h:875–877 :: row.update(_assess(task, ctx, x, prob, acc))", "h:474–480 :: return max(float(jv) / float(jhat_v), float(jd) / float(jhat_d))", "h:717 :: jv, jd = jv_jd(util, x, model, hc)", 'h:723 :: {"J_V": jv, "J_D": jd}', "h:781 :: value, comp = _evaluate(task, ctx, np.asarray(x, dtype=float)"),
    (S, 7, "twin_rows", ("오류가 난 점의 값",), "평가가 보는 것은 점과 자료 행뿐이고 J_V · J_D · ρ 가 같은 계산을 부르므로, 거기서 오류가 난 점은 같은 자료 행의 어느 행에도 값을 주지 못한다 — 끝까지 간 행에도, 돌려받은 뒤에 멈춘 작업의 부분 기록에도 (끝자리가 갈리는 좌표에 놓인 점이면 최적화기가 적은 값은 바로 그 점의 것인지 모르므로 보지 않는다 — 평가가 아홉을 넘지 않았으면 안다). 다시 계산하다 오류가 난 점도 그렇고, 거기서는 처음 아홉에서 그 점을 오류 없이 지나간 행도 있을 수 없다. 처음 아홉 점은 차례가 정해져 있어 몇째 평가에서 났는지가 그 점을 말한다 (둘째 평가의 것은 아래의 보류로 뺀다)", "나",
     "h:712–724 :: jv, jd = jv_jd(util, x, model, hc)", "h:468–471 :: return float(np.sqrt(f[1])), float(np.sqrt(f[3]))", "h:780–791 :: rerr = info", "models:655–677 :: x_eval = self.interpolation.point(k)"),
    (S, 7, "twin_rows", ("둘째 평가의 오류가 난 점의 값",), None, "", "main:565–576 :: except np.linalg.LinAlgError:", "problem:1213–1215 :: self(self.x0)"),
    (S, 7, "twin_rows", ("다른 시작점의 같은 점",), None, "", "main:1471 :: result.x = pb.build_x(x)"),
    # ---------------------------------------------------------------- 시작점 8 — 인계
    (S, 8, "handoff_list", ("인계",), "인계는 실행이 유효하고 · 128 행이 끝났고 · P4 를 지났고 · 900 s 안인 unit 의 이름을 차례로 적은 것이다 (128 행을 견주다가 난 메모리 오류는 아래의 보류로 뺀다)", "",
     'run:1579–1581 :: return {"units": sorted(units), "excluded": excluded}', 'run:1555 :: "실행 유효성 false — 인계 0"', 'hb:1020–1045 :: return {"complete": not reasons, "reasons": reasons}'),
    (S, 8, "handoff_list", ("뺀 것",), "돌린 unit 은 인계하거나 빼거나 둘 가운데 하나다", "", "run:1553 :: run_units = [u for u in phase_a if u not in not_run]", "run:1577–1578 :: excluded[u] = why"),
    (S, 8, "handoff_list", ("완료 대조의 메모리 오류",), None, "", "run:1563–1568 :: 완료 대조 예외", 'run:1895 :: ho_pre = handoff_a(', 'run:1925 :: ho = handoff_a('),
    (S, 8, "handoff_unobserved", REST, None, "", "run:1577–1578 :: excluded[u] = why", 'hb:1020–1045 :: return {"complete": not reasons, "reasons": reasons}'),
    (S, 8, "nothing_checked", REST, None, "", 'mon:286–289 :: if ev["structural"]:', 'mon:210–211 :: "t_start_rel": None,'),
    # ---------------------------------------------------------------- 시작점 9 — 감시 줄과 규칙 · 운영 · 자원 기록
    (S, 9, "line_limits", ("HEADER",), "코드의 상수를 그대로 적는다", "", 'run:1863 :: "limits_a": LIMITS_A, "times_s": TIMES_S'),
    (S, 9, "line_limits", ("RESOURCES",), "코드의 상수를 그대로 적는다", "", 'run:1876 :: "limits_a": LIMITS_A,'),
    (S, 9, "line_limits", ("감시 줄",), "상수에 그 wave 의 남은 시간을 더해 감시에 넘기고, 마감은 감시가 그것으로 계산한다", "",
     "run:1149 :: limits = dict(self.limits, measure=remaining)", 'mon:245 :: deadline_abs = t0 + float(limits["measure"])', 'mon:366 :: "deadline_rel": deadline_abs - t0,'),
    (S, 9, "operation_copy", ("waves.line_ok",), "줄 쓰기가 실패하면 스스로 무효로 적는다", "", "run:1310–1311 :: if self._line_errors:", 'run:1286 :: "line_ok": ok, "line_error": err,'),
    (S, 9, "operation_copy", REST, "같은 자리에서 같은 변수로 감시 줄과 나란히 적는다", "", 'run:1283–1287 :: "resources": _resources(res_d.get("samples"), p6)})', 'run:1123–1125 :: "remaining": remaining, "global_stop_returned": stop', 'run:1878 :: "waves": rec["waves"],'),
    (S, 9, "post_items", ("세지 않은 용량 표본",), None, "", "run:172–179 :: except Exception:", "run:954–970 :: _finite(d[0]) and _finite(d[1])", 'run:1244–1246 :: if c1["by_reason"] or c1["samples_over"]:'),
    (S, 9, "post_items", REST, "사후 검사의 항목과 값은 같은 줄의 칸 · 행 · 다시 잰 용량에서 차례로 만든다 (세지 못한 디스크 표본은 위의 보류로 뺀다)", "", 'run:1182–1261 :: fail("P6", "disk_free"', "run:1303–1305 :: bad = Counter("),
    (S, 9, "resources_copy", ("",), "운영 기록의 것을 그대로 옮긴다", "", 'run:1876 :: "resources": w.get("resources")}'),
    (S, 9, "resources_copy", ("표본의 요약",), None, "", "run:172–181 :: except Exception:", 'run:942–951 :: "rss_max": max(rv) if rv else None'),
    (S, 9, "resources_copy", ("표본의 형",), "두 표본은 정수의 합이고 (디스크에는 남은 용량이 붙는다), 실패한 표본은 null 이다", "", "mon:130 :: shutil.disk_usage(str(free_path)).free", 'mon:325 :: d, err = None, f"{type(e).__name__}: {e}"', "mon:125 :: total += f.stat().st_size", "mon:143 :: tot += int(ln.split()[1]) * 1024", 'mon:306 :: v, err = None, f"{type(e).__name__}: {e}"'),
    (S, 9, "rule_copy", REST, "감시 줄에 적은 것과 같은 변수를 규칙 기록에도 적는다", "",
     'run:1873 :: "RULE_A.json": {"rules": rec["rules"]', 'run:1277–1282 :: "p5_units": p5_basis})', 'run:1126–1127 :: "stop_rule": None, "p4_failures": [],'),
    (S, 9, "rule_record", ("params",), "규칙을 만들 때 넘긴 값을 그대로 적는다", "", "run:1151 :: rule = StopRule_A(wave, task_unit, self.maxfev", 'run:890–897 :: "deadline_rel": self.deadline_rel,'),
    (S, 9, "rule_record", ("설명 글",), "코드에 적힌 글을 그대로 옮긴다", "", 'run:890–897 :: "rules": dict(_RULE_TEXT), "tick_fields": list(_TICK_FIELDS)}'),
    (S, 9, "rule_record", ("ticks",), "부를 때마다 세고 tick 하나를 적으며, 까닭을 돌려주면 감시가 멈추므로 까닭은 마지막에만 있다 (tick 이 남지 않은 부름은 아래의 보류로 뺀다)", "",
     "run:833 :: self._n_calls += 1", "run:885 :: self._ticks.append([now, len(done), len(eligible)", 'run:842 :: self._ticks.append([None]', "mon:315–318 :: reason = apply_rule(stop_rule"),
    (S, 9, "rule_record", ("tick 이 없는 부름",), None, "", "run:833–845 :: except Exception as e:"),
    (S, 9, "rule_record", ("판정 함수의 메모리 오류",), None, "", "run:316–326 :: 판정 함수 예외"),
    (S, 9, "rule_record", ("closed_units",), "unit 은 모두 끝난 것을 첫 시작 + 900 s 안에 본 때에만 닫힌다", "가", "run:805–807 :: self._closed[u] = now"),
    (S, 9, "rule_record", ("멈춘 wave 의 unit",), None, "", "run:1548–1581 :: def handoff_a(", "mon:281–285 :: handle(q.get(timeout=tick))", "mon:360 :: drained_ok = drain(0.1)"),
    (S, 9, "rule_record", ("errors",), "규칙 안의 예외마다 그 글을 하나 적는다", "", "run:841 :: self._errors.append(reason)"),
    (S, 9, "rule_record", ("stop",), "규칙이 처음 돌려준 까닭이 감시의 중지다", "", "run:886–887 :: self._stop = reason", "mon:315–318 :: reason = apply_rule(stop_rule"),
    (S, 9, "rule_record", ("unit_reasons",), "unit 의 까닭은 그 tick 에서 멈출 때에만 적힌다 (tick 이 남지 않은 부름에서는 까닭만 적혀 있을 수 있다)", "", "run:827 :: self._unit_reasons.setdefault(u, text)", 'run:882–883 :: reasons.append(("unit", unit_reason))'),
    (S, 9, "rule_record", ("까닭의 글",), "글은 마지막 tick 과 행의 수로 짓는다 (늦게 온 통지 때문에 될 수 있는 글이 여럿이면 그 가운데 하나다 · 메모리 오류로 달라진 글 둘은 다른 자리의 보류로 뺀다)", "가",
     'run:812–824 :: text = (f"unit {u} {lim:g} s 초과 (진행 중)', 'run:870 :: reasons.append(("format", f"{COST_FORMAT_PREFIX}{tid}: ', 'run:878–880 :: reasons.append(("cost"'),
    (S, 9, "stop_text", ("감시",), "멈춘 글은 같은 줄에 적히는 표본 · 시각 · 종료 코드로 짓는다. 재는 함수는 값을 내거나 예외를 내고, 예외가 나면 그 글을 적고 거기서 멈춘다 (큐를 비우다가 난 예외로 끝난 작업자를 말없이 끝났다고 적은 것은 아래의 보류로 뺀다)", "가",
     'mon:302–307 :: v, err = None, f"{type(e).__name__}: {e}"', 'mon:320–326 :: d, err = None, f"{type(e).__name__}: {e}"', "mon:57–81 :: gap = t_after - self.last_valid", "mon:308–341 :: reason = fresh(clock() - t0)"),
    (S, 9, "stop_text", ("다 읽지 못한 큐",), None, "", "mon:264–271 :: return False", "mon:293–300 :: drain()"),
    (S, 9, "stop_text", ("수 대신 적힌 이름",), None, "", "run:199–203 :: return f\"<{type(v).__name__}>\"", 'run:812–824 :: text = (f"unit {u} {lim:g} s 초과 (진행 중)', "run:1111–1112 :: {REMAINING_REASON} {_n3(remaining)} s ≤"),
    (S, 9, "stop_text", ("남은 시간",), "그 글은 같은 줄의 남은 시간으로 짓는다", "", "run:1111–1112 :: {REMAINING_REASON} {_n3(remaining)} s ≤"),
    (S, 9, "stop_text", ("멈춘 뒤에 돌아옴",), "멈춘 때를 재고 나서 돌려준다", "가", "mon:343 :: t_stop = clock()", "run:1174 :: t_ret = self.clock()"),
    (S, 9, "stop_text", ("사후 검사",), "번호가 가장 앞선 실패로 짓는다", "", "run:1264–1265 :: first = (POST_PREFIX + _describe(_first_fail(fails))", "run:973–987 :: def _describe(f) -> str:"),
    (S, 9, "stop_text", ("중단 행의 지난 시간",), "같은 두 시각의 차이를 두 번 적는다 (1e-6 은 실수 계산의 끝자리다)", "",
     'mon:199 :: rel = (st["t"] - t0) if st else None', 'mon:205 :: "elapsed_s": t_stop - st["t"]', 'mon:366 :: "t_stop": t_stop - t0'),
    # ---------------------------------------------------------------- 시작점 10 — 저장소의 나머지와 단계의 결과
    (S, 10, "not_run_text", ("J_Vs",), "글이 코드에 적혀 있다", "", 'hb:1012 :: "P0 끝점 수용 아님 → 그 셀 H4 UNFIT'),
    (S, 10, "not_run_text", ("ρ",), "앞 조건의 까닭들로 짓는다", "", 'hb:1143–1160 :: reason = "선행 미완 — "', 'hb:1143–1160 :: reason = f"분모 Ĵ⁽⁰⁾'),
    (S, 10, "store_copy", ("events",), "사건을 적는 자리와 차례가 코드에 정해져 있다", "",
     'hb:1005–1007 :: _event(store, "not_run", unit, category=category)',      'hb:1000–1002 :: store["events"].append({"seq": store["seq"]', 'hb:1111–1114 :: _event(store, "phase_a_complete"', 'hb:1162 :: _event(store, "rho_start"', 'hb:1170–1172 :: _event(store, "global_stop", unit, reason=stop)'),
    (S, 10, "store_copy", ("seq",), "사건마다 하나씩 센다", "", 'hb:1001 :: store["seq"] += 1'),
    (S, 10, "store_copy", ("summaries",), "ρ 의 분모를 구할 때에만, 그 두 unit 의 행으로 적는다", "", 'hb:1155–1156 :: store["summaries"].update(sums)', 'h:903–917 :: "ranked_run_ids": [r["run_id"] for r in valid]}'),
    (S, 10, "stage_copy", ("END_RECORD",), "단계의 결과 하나를 두 파일에 적는다", "", 'run:1896 :: experiment = {"stage_a": stage_rec', 'hb:1125–1126 :: return {"planned": want, "wave1": [u["unit"] for u in wave1], "rho": rho}'),
    (S, 10, "stage_copy", ("OPERATION",), "단계의 결과 하나를 두 파일에 적는다", "", 'run:1878 :: "OPERATION.json": {"stage_a": stage_rec'),
    # ---------------------------------------------------------------- 시작점 11 — 셈
    (S, 11, "counts_copy", ("END_RECORD",), "저장소와 unit 표에서 다시 센 것을 적는다", "", 'run:1908–1909 :: "counts_for_validity": {'),
    (S, 11, "counts_copy", REST, "저장소에서 한 함수가 센다", "", 'run:1870 :: "COUNTS.json": counts,', "run:1435–1442 :: pc = hb.plan_counts(store)", 'hb:1380 :: pa = {"planned_units": len(planned)'),
    (S, 11, "experiment_copy", REST, "감시 기록과 셈에서 옮긴다", "", 'run:1896–1899 :: "unit_verdicts": {u: v.get("p5") for u, v in rec["units"].items()}'),
    (S, 11, "integrity_copy", ("STORE_A",), "행 무결성의 결과 하나를 두 파일에 적는다", "", "run:1849 :: pub = publish_store_a(out, store, integrity=integrity)", 'run:1871 :: "ROW_INTEGRITY_A.json": integrity,'),
    (S, 11, "integrity_copy", ("END_RECORD",), "행 무결성의 결과를 그대로 옮긴다", "", 'run:1912 :: "row_integrity_ok": integrity["ok"]'),
    (S, 11, "integrity_copy", REST, "저장소의 행을 계획과 견줘 한 함수가 적는다 (시작점의 셈은 이 구현이 더한다)", "", 'run:1426–1427 :: units[u] = {"integrity_ok": not errs', "§4-5 :: ROW_INTEGRITY_A.units[<unit>].start"),
    (S, 11, "rows_copy", REST, "적은 행의 수를 그 자리에서 센다", "", 'run:1869 :: "n_rows": len(rows)'),
    (S, 11, "warnings_copy", REST, "완료 행의 경고를 한 함수가 모은다", "", "run:1872 :: warnings_summary_a(rows)", "run:1445–1476 :: def warnings_summary_a("),
    # ---------------------------------------------------------------- 시작점 12 — 승인 · 시각 · 유효성 · 실행기 밖의 두 사본
    (S, 12, "header_copy", ("units",), "unit 표를 만드는 함수의 결과를 적는다", "", 'run:1802 :: "units": [u["unit"] for u in h.units()]', 'run:1864 :: "units": list(prep.get("units") or [])'),
    (S, 12, "header_copy", ("P0 와 견준 수",), "실행기 자신이 sha256 으로 묶인 P0 의 결과와 정확히 견주고, 다르면 시작하지 않는다", "",
     'run:1763–1764 :: raise C4AStop("P0 적재 대조 불일치', 'run:1794 :: "p0_binding": {"equal": True', "run:1660–1688 :: def _binding_problems_a(loaded, res)"),
    (S, 12, "header_copy", ("gates",), "관문의 답은 바로 그 P0 의 값에서 한 식으로 나온다", "",
     'run:418 :: return {r: h.endpoint_gate(ext[r]["V_first"], ext[r]["V_last"]) for r in h.ROWS}', 'run:1796 :: "gates": {str(r): g for r, g in gates.items()}'),
    (S, 12, "header_copy", ("읽은 자료의 지문",), None, "", "c5:127–149 :: hashlib.sha256("),
    (S, 12, "approval_copy", ("승인의 뜻",), "승인의 종류 · 결정 · 범위가 이것이 아니거나 사용자 원문이 비었으면 시작하지 않는다", "", 'run:690–694 :: if approval["decision"] != APPROVAL_DECISION:', 'run:710 :: approval["user_text"].strip()'),
    (S, 12, "approval_copy", ("원장의 sha256",), "원장을 읽은 바이트의 sha256 을 적는다 (두 프로그램이 따로 읽으므로 둘이 같을 까닭은 없다 — 꼴만 본다)", "",
     'run:731 :: "ledger_sha256"', 'launch:886 :: rec["ledger_sha256"] = _sha256(lb)'),
    (S, 12, "approval_copy", ("한도",), "코드의 상수와 다른 승인은 받지 않는다", "", 'run:1721 :: "limits_a": dict(LIMITS_A), "times_s": dict(TIMES_S)', "run:727 :: elif _canon(binding[k]) != _canon(consumed[k]):"),
    (S, 12, "approval_copy", ("입력의 sha256 · 크기",), "읽은 입력의 표와 다른 승인은 받지 않고, 시작의 표는 코드의 기대값과 같아야 한다", "", 'run:1720 :: "inputs":', "run:727 :: elif _canon(binding[k]) != _canon(consumed[k]):", "run:1738 :: id_start = input_binding_a(files_all, expected_all)"),
    (S, 12, "approval_copy", ("IDENTITY 의 세 해시",), "승인을 읽은 결과에서 옮긴다", "", 'run:1867–1868 :: "ledger_sha256": apv.get("ledger_sha256")'),
    (S, 12, "approval_copy", REST, "launcher 와 실행기가 같은 승인 절을 읽고, 저마다 실제로 쓰는 것과 견줘 다르면 시작하지 않는다", "",
     "run:1724 :: approval = check_approval_a(", "run:727 :: elif _canon(binding[k]) != _canon(consumed[k]):", 'run:1790 :: "consumed_binding": consumed,', 'launch:954–958 :: consumed = {"sources_a":', "launch:599–616 :: elif _canon(doc[k]) != _canon(have[k]):"),
    (S, 12, "arrays_copy", ("npy 넷",), "넷이 모두 같을 때에만 시작하고, 그때 참을 적는다", "", "run:547 :: direct[n] = True"),
    (S, 12, "arrays_copy", REST, "배열 MANIFEST 의 sha256 은 코드의 상수이고, 다른 것을 읽으면 시작하지 않는다. 끝에서 달라졌으면 스스로 무효로 적으므로 그때는 보지 않는다", "",
     'run:562 :: "manifest_sha256": _sha(mb)', 'run:1603 :: "ARRAYS_MANIFEST.json": {"sha256": ARRAYS_MANIFEST_SHA256}}', "run:1738 :: id_start = input_binding_a(files_all, expected_all)", 'launch:818 :: take(INPUT_ARRAYS, Path(arrays) / "MANIFEST.json")'),
    (S, 12, "deadline_copy", ("식",), "네 마감은 두 시각에 상수를 더한 것이다", "", "run:738–740 :: d_meas = t_run0 + MEASURE_A"),
    (S, 12, "deadline_copy", ("HEADER", "OPERATION"), "한 표를 두 파일에 적는다", "", 'run:1819 :: deadlines = {"t_a0": t_a0, "t_run0": t_run0, **dl, "t_rec0": t_rec0}'),
    (S, 12, "deadline_copy", ("HEADER 의 시작 시각",), "같은 변수를 두 번 적는다", "", 'run:1787 :: "t_a0": t_a0,'),
    (S, 12, "deadline_copy", ("wave 0 의 t_rec0",), "준비가 마감을 넘겼으면 시작한 때를 그대로 쓴다", "", "run:1969 :: t_rec0 = t_run0 if prep_exceeded else clock()"),
    (S, 12, "deadline_copy", ("준비의 끝",), "HEADER 의 재료를 다 만든 뒤에 실행을 시작한 때를 잰다", "가", 'run:1798 :: "prepare_elapsed_s": clock() - t_a0}', "run:1952 :: t_run0 = clock()"),
    (S, 12, "deadline_copy", ("차례",), "네 시각은 같은 시계로 이 차례로 잰다", "가", "run:1952 :: t_run0 = clock()", "run:1969 :: t_rec0 = t_run0 if prep_exceeded else clock()", "mon:397 :: snap = clock() - t0"),
    (S, 12, "deadline_copy", ("준비의 끝의 위쪽",), None, "", 'run:1798 :: "prepare_elapsed_s": clock() - t_a0}', "run:1952 :: t_run0 = clock()"),
    (S, 12, "deadline_copy", ("마지막 반환 뒤",), None, "", "run:1174 :: t_ret = self.clock()", "mon:397 :: snap = clock() - t0"),
    (S, 12, "prep_time", REST, "한 비교의 답을 두 파일에 적는다", "", 'run:1958 :: prep_exceeded = t_run0 > dl["D_prep"]', 'run:1878 :: "prep_exceeded": bool(prep_exceeded)', 'run:1904 :: "prep_exceeded": bool(prep_exceeded),'),
    (S, 12, "runner_copy", ("supervise_errors", "line_errors"), "하나라도 있으면 스스로 무효로 적는다", "", "run:1310–1313 :: if self._errors:"),
    (S, 12, "runner_copy", REST, "감시 기록 하나를 두 파일에 적는다", "", 'run:1879 :: "runner": {k: rec[k] for k in (', 'run:1910 :: "runner": {k: rec[k] for k in (', 'run:1319–1323 :: "ok": not problems, "problems": problems,'),
    (S, 12, "identity_copy", ("HEADER",), "시작의 표 하나를 두 파일에 적는다", "", 'run:1791 :: "inputs_start": id_start,', 'run:1866 :: "start": id_start'),
    (S, 12, "identity_copy", ("changed",), "시작과 끝의 두 표를 한 함수가 견준다", "", "run:1837 :: changed = _identity_changed(id_start, id_end)", "run:1806–1810 :: def _identity_changed("),
    (S, 12, "identity_copy", ("launcher 가 읽은 자료 파일",), "launcher 는 기대값과 다른 자료로는 자식을 띄우지 않고, 끝에서 다르면 사후 대조가 실패다", "",
     'launch:950 :: data_rows, p = _check_files(data, data_files, label="자료")', "launch:60 :: DATA_FILES = {", "launch:255 :: row[\"ok\"]"),
    (S, 12, "identity_copy", ("기대값과의 비교",), "읽은 것과 기대값을 견준 답을 그 자리에서 적는다", "", 'run:578–580 :: "ok": bool(ok)}'),
    (S, 12, "identity_copy", ("시작의 입력",), "하나라도 다르면 시작하지 않는다", "", 'run:600–601 :: raise _stop("입력 결속 불일치 (시작 전 거부) — "', "run:1738 :: id_start = input_binding_a(files_all, expected_all)"),
    (S, 12, "identity_copy", ("입력의 기대값",), "기대값은 코드의 상수다", "", 'run:1598–1605 :: "ARRAYS_MANIFEST.json": {"sha256": ARRAYS_MANIFEST_SHA256}}'),
    (S, 12, "identity_copy", REST, "끝에서는 같은 파일들을 같은 기대값으로 다시 읽는다 — 달라진 것은 `changed` 에 있고, 다시 읽지 못했으면 표를 비운다", "",
     'run:1803 :: "rehash": lambda: _binding_table(files_all, expected_all)[0]}', 'run:1832–1836 :: rehash_error = f"{type(e).__name__}: {e}"[:300]'),
    (S, 12, "valid_pieces", ("사전 대조",), "까닭은 끝 식별과 옵션의 비교에서만 나온다", "", 'run:1838–1844 :: pre_v = {"ok":'),
    (S, 12, "valid_pieces", ("runner_a",), "까닭은 사후 검사의 실패 수와 규칙의 예외에서 나온다", "", 'run:1303–1323 :: "ok": not problems, "problems": problems,'),
    (S, 12, "valid_pieces", ("파일 이름",), "있어야 할 이름은 wave 를 불렀는지로 정해지고, 답은 읽은 이름과 견준 것이다", "", "run:1891–1893 :: expected = {STORE_A_NAME, *RECORD_FILES_A}", 'run:1891–1893 :: before = {"file_set_ok":', 'run:1907 :: "expected":'),
    (S, 12, "valid_pieces", ("STORE_A 게시",), "읽을 수 있는 STORE_A 는 게시가 성공한 것이다 — 다시 읽은 바이트의 sha256 과 크기를 적는다", "", 'run:1855–1857 :: files[STORE_A_NAME] = pub["sha256"]', "run:1508 :: \"bytes\": len("),
    (S, 12, "valid_pieces", ("유효성",), "일곱 조각에서 한 함수가 정하고, 까닭의 글도 거기서 짓는다", "", 'run:1520–1545 :: return {"valid": not reasons, "reasons": reasons}'),
    (S, 12, "handoff_reason", REST, "빼는 자리마다 까닭의 글이 정해져 있다 (128 행을 견주다가 난 메모리 오류의 글은 8 의 `handoff_list` 에서 보류로 뺀다)", "", 'run:1555–1576 :: "실행 유효성 false — 인계 0"', 'hb:1020–1045 :: return {"complete": not reasons, "reasons": reasons}'),
    (S, 12, "run_a_copy", ("record",), "끝 기록을 쓴 뒤에 이름을 다시 읽는다 — 그사이에 느는 것은 끝 기록 하나다", "라", 'run:1921–1932 :: "names": sorted(names_end)', 'run:1922–1923 :: names_end == expected'),
    (S, 12, "run_a_copy", REST, "끝 기록에 적은 것을 run-a 의 마지막 줄에 옮기고, 끝 기록을 쓴 뒤의 시각과 용량으로 유효성과 인계를 한 번 더 정한다 (그때에만 난 메모리 오류의 글은 8 의 `handoff_list` 에서 보류로 뺀다)", "",
     'run:1921–1932 :: "record": {"state": final_state, "files": files', 'run:2037 :: summary = {"ok": res["validity"]["valid"]', "mon:397–410 :: violations"),
    (S, 12, "launcher_copy", ("child_result",), "run-a 의 마지막 줄에서 여섯 칸을 옮긴다", "", 'launch:451–464 :: return doc.get("ok") is True, {"ok": doc.get("ok")'),
    (S, 12, "launcher_copy", ("rc",), "실행기는 유효하면 0, 아니면 2 로 끝난다 (한도를 넘겨 launcher 가 끝낸 자식만 다르다)", "", 'run:2043 :: return 0 if summary.get("ok") else 2', "launch:765 :: p.wait(timeout=timeout), False"),
    (S, 12, "launcher_copy", ("stage 의 여섯",), "여섯 답은 같은 기록의 다른 칸에서 나온다", "", 'launch:1028–1033 :: "complete": all(terms.values())}'),
    (S, 12, "launcher_copy", ("인계 허용",), "여섯이 모두 참일 때에만 참이다", "", 'launch:1137 :: handoff_allowed = stage["complete"] is True and check4_ok'),
    (S, 12, "launcher_copy", ("사전 대조",), "하나라도 걸리면 자식을 띄우지 않는다", "", 'launch:969 :: return {"ok": not probs, "problems": probs', "launch:1095 :: if pre.get(\"ok\") is True and not errors:"),
    (S, 12, "launcher_copy", ("사후 대조",), "까닭이 없을 때에만 참이고, 처음 난 오류를 따로 적는다", "", "launch:1024 :: \"ok\": not probs", "launch:1139 :: first_error=errors[0] if errors else None"),
    (S, 12, "launcher_copy", ("자식의 끝",), "사후 대조는 자식을 띄웠고 · 남은 프로세스가 없고 · 정리가 제때 끝났고 · 오류가 없을 때에만 참이다", "", 'launch:1012–1019 :: if group.get("status") != "empty":', 'launch:1012–1019 :: if child.get("deadline_hit") is not False:', "launch:748–750 :: deadline_hit=clock() >= deadline"),
    (S, 12, "launcher_copy", ("자식의 정리",), "처음부터 비어 있던 그룹에는 신호를 보내지 않는다 — 한도를 넘긴 자식에만 하나를 보낸다", "", "launch:712–751 :: rec[\"kill\"].append(_kill_group(p.pid, killpg))", "launch:689–690 :: \"status\": \"empty\", \"alive\": []"),
    (S, 12, "launcher_copy", ("기다리는 한도",), "코드의 상수를 그대로 적는다", "", "launch:130 :: CHILD_WAIT_S = 28_500.0", "launch:1060 :: \"child_wait_s\": child_wait_s, \"kill_wait_s\": kill_wait"),
    (S, 12, "launcher_copy", ("기다린 시간",), "자식을 띄우기 앞에서부터 끝날 때까지 잰 것이라, 자식이 스스로 잰 시간보다 짧을 수 없다 (0.001 은 반올림의 몫이다)", "가",
     'launch:757–771 :: rec["wait_s"] = round(t_c0 - t, 3)', "launch:1104 :: timeout = max(0.0, t_l0 + child_wait_s - clock())"),
    (S, 12, "launcher_copy", ("메모리의 형",), "운영체제가 주는 정수를 그대로 적는다", "", "launch:1143 :: child_maxrss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss"),
    (S, 12, "launcher_copy", ("용량 확인",), "잰 크기와 상한을 견준 답을 그 자리에서 적는다", "", "launch:976–981 :: \"ok\": within and not errors, \"bytes\": total", "launch:1126 :: c4 = check4([ev], limits[\"disk_new\"])"),
    (S, 12, "launcher_copy", ("기다린 시간의 위쪽",), None, "", 'launch:757–771 :: rec["wait_s"] = round(t_c0 - t, 3)'),
    (S, 12, "launcher_copy", ("기다리는 한도의 아래쪽",), None, "", "launch:1104 :: timeout = max(0.0, t_l0 + child_wait_s - clock())"),
    (S, 12, "launcher_copy", ("메모리",), None, "", "launch:1143 :: resource.RUSAGE_CHILDREN", "mon:143 :: tot += int(ln.split()[1]) * 1024"),
    (S, 12, "launcher_copy", ("정리 마감",), None, "", 'launch:757–771 :: rec["wait_s"] = round(t_c0 - t, 3)', "run:738–740 :: d_meas = t_run0 + MEASURE_A", "run:1174 :: t_ret = self.clock()"),
    # ---------------------------------------------------------------- 시작점 13 — 감시 루프의 관계 · 산출의 크기
    (S, 13, "loop_relation", ("표본의 차례",), "한 바퀴 안의 차례가 코드에 그대로 있고, 시각은 모두 같은 시계로 잰다", "가", "mon:302–333 :: ta = clock()", "mon:343 :: t_stop = clock()"),
    (S, 13, "loop_relation", ("디스크 표본의 때",), "디스크를 잴지는 이 비교 하나로 정한다", "가", "mon:319–320 :: if ta - last_disk_try >= disk_every:"),
    (S, 13, "loop_relation", ("규칙을 부른 수",), "규칙을 부르는 자리는 하나이고, 부를 때마다 tick 하나를 적는다 (tick 이 남지 않은 부름은 9 의 `rule_record` 에서 보류로 뺀다)", "가", "mon:315–318 :: reason = apply_rule(stop_rule", "run:833 :: self._n_calls += 1", "run:885 :: self._ticks.append([now, len(done), len(eligible)"),
    (S, 13, "loop_relation", ("마감과 표본",), "표본을 잰 바로 뒤에 마감을 다시 본다", "가", "mon:311–312 :: if reason is None and clock() >= deadline_abs:", "mon:330–331 :: if reason is None and clock() >= deadline_abs:"),
    (S, 13, "loop_relation", ("tick 의 셈",), "끝난 행마다 셋 가운데 하나로 세고, 남은 것은 계획에서 끝난 것을 뺀 것이다", "", 'run:856–863 :: elif j["class"] == "excluded_solver_error":', "run:871 :: n_rem = sum(1 for t in planned if t not in done)"),
    (S, 13, "loop_relation", ("비용의 투영",), "식이 하나이고 적격 여덟부터 계산한다", "", "run:873–876 :: proj = now + (n_rem * self.maxfev * c_med) / self.n_workers"),
    (S, 13, "loop_relation", ("멈춘 종류의 차례",), "형식 · 비용 · unit 의 차례로 모으고 맨 앞의 것을 적는다 (tick 이 남지 않은 부름이 있으면 그 자리까지만 본다)", "", "run:884–885 :: reasons[0][0] if reasons else None", "run:877 :: if proj > self.deadline_rel:"),
    (S, 13, "loop_relation", ("tick 은 줄지 않음",), "끝난 행의 표에는 더해지기만 하고, 같은 행의 판정은 예외가 없으면 늘 같다 (메모리가 모자라 이미 센 행을 다시 판정했을 수 있는 마지막 tick 은 관계가 봐준다)", "가", "run:784–792 :: _same_raw(hit[0], raw):", 'mon:257–262 :: ev["started" if kind == "start" else kind][key] = payload', "run:856–863 :: j = self._judge(tid, d)"),
    (S, 13, "loop_relation", ("tick 과 행",), "규칙은 통지로 받은 행만 보고, 저장된 행이 바로 그 통지다 (행을 판정하다가 메모리가 모자라 형식 오류로 센 하나는 9 의 `rule_record` 에서 보류로 뺀다)", "가", 'mon:200–201 :: out.append({**ev["done"][tid]', "mon:215–221 :: for tid, d in ev[\"done\"].items()}", "run:874–875 :: c_med = cs[len(cs) // 2]"),
    (S, 13, "loop_relation", ("unit 이 닫힌 때",), "unit 마다 tick 마다 이 한 자리에서 닫거나 까닭을 적는다 (tick 이 남지 않은 부름은 9 의 `rule_record` 에서 보류로 뺀다)", "가", "run:805–807 :: self._closed[u] = now", "run:808–809 :: if not now - first > lim:"),
    (S, 13, "loop_relation", ("작업자의 번호",), "작업자 넷을 0 부터 번호를 매겨 띄운다", "", "mon:273–274 :: for w in range(n_workers)}", 'mon:367 :: "exitcodes": {w: p.exitcode for w, p in procs.items()}}'),
    (S, 13, "loop_relation", ("작업자의 시작",), "작업자는 맨 먼저 시작을 알린다", "가", 'mon:165 :: q.put(("worker_start", wid,', 'mon:173 :: q.put(("start", tid,'),
    (S, 13, "loop_relation", ("한 번에 한 작업",), "작업자는 자기 작업을 차례로 하나씩 하고, 시작하기 바로 앞마다 측정 마감을 본다", "가", "mon:166 :: for task in tasks:", "mon:168–171 :: if clock() >= deadline_abs:", 'mon:186 :: q.put(("done", tid, _jsonable(row)))'),
    (S, 13, "loop_relation", ("끝을 알린 작업자",), "끝은 작업의 되풀이가 끝난 뒤에만 알린다", "가", "mon:166–187 :: q.put((\"worker_end\", wid, {\"t\": clock()}))", "mon:167–168 :: if stop.is_set():"),
    (S, 13, "loop_relation", ("마감을 본 작업자",), "마감을 본 작업자는 다음 작업의 번호를 적고 되풀이를 끝낸 뒤 끝을 알린다", "가", "mon:187 :: q.put((\"worker_end\", wid, {\"t\": clock()}))", 'mon:169–171 :: "next_task": task["task_id"]}))'),
    (S, 13, "loop_relation", ("마지막 말은 하나",), "작업의 구조 사건을 보낸 작업자는 끝을 알리지 않고 돌아가고, 번호 없는 사건은 작업자의 마지막 줄에서만 보낸다 (마지막 말을 넣은 바로 그 줄에서 난 메모리 오류는 7 의 `entry_task` 에서 보류로 뺀다)", "가", "mon:182–185 :: return", 'mon:188–190 :: q.put(("structural", None,'),
    (S, 13, "loop_relation", ("종료 코드",), "코드가 없는 작업자는 살아 있는 것뿐이고, 감시는 살아 있는 수를 세고 나서 코드를 읽는다. 시작하지 못한 wave 에서는 작업자를 띄우지 않는다", "", "mon:362 :: alive_after = sum(1 for p in procs.values() if p.is_alive())", 'mon:367 :: "exitcodes": {w: p.exitcode'),
    (S, 13, "loop_relation", ("하던 작업의 평가 수",), "알린 수를 그 글로 적고, 최적화기는 maxfev 번을 넘겨 부르지 않는다", "", "models:655–677 :: if k >= options[Options.MAX_EVAL]:", 'mon:204 :: "n_eval_observed": f"≥ ', "main:1426–1427 :: raise MaxEvalError"),
    (S, 13, "loop_relation", ("중지 없이 끝난 wave",), "중지 없이 되풀이를 나가는 자리는 하나이고, 거기서는 넷이 모두 끝을 알렸다. 끝을 알린 작업자의 앞의 통지는 그 앞에 다 왔다 (그 뒤에 온 번호 없는 메모리 오류는 7 의 `entry_task` 에서 보류로 뺀다)", "가 · 다", "mon:336–342 :: == n_workers:", "mon:314–318 :: reason = apply_rule(stop_rule"),
    (S, 13, "loop_relation", ("시작하지 못한 wave",), "마감이 이미 지났으면 작업자를 띄우지 않고 되풀이에도 들어가지 않는다", "", "mon:275–276 :: 전에 시작하지 못했다", "mon:281 :: while reason is None:"),
    (S, 13, "loop_relation", ("바퀴와 통지",), "한 바퀴는 통지를 하나 읽거나 1 s 를 다 기다린다. 큐를 한꺼번에 비우는 것은 말없이 끝난 작업자를 보았거나 넷의 마지막 말을 다 읽은 뒤뿐이다", "가 · 다",
     "mon:281–285 :: handle(q.get(timeout=tick))", "mon:293–300 :: drain()", "mon:336–342 :: drain()"),
    (S, 13, "loop_relation", ("돌아오기까지 걸린 시간",), "작업자가 끝나기를 정해진 만큼 기다리고, 큐가 비었다고 말하려면 0.1 s 를 기다린다", "가", 'mon:349–359 :: p.join(limits["grace"])', "mon:353–356 :: p.join(5)", "mon:360 :: drained_ok = drain(0.1)"),
    (S, 13, "loop_relation", ("깨진 큐",), None, "", "mon:264–271 :: except Exception:"),
    (S, 13, "loop_relation", ("완료 통지가 늦은 정도",), None, "", "mon:281–285 :: handle(q.get(timeout=tick))"),
    (S, 13, "loop_relation", ("쉬지 않는 작업자",), None, "", "mon:166–187 :: if stop.is_set():"),
    (S, 13, "loop_relation", ("멈출 일이 난 뒤",), None, "", 'mon:286–289 :: if ev["structural"]:', "mon:336–342 :: == n_workers:"),
    (S, 13, "loop_relation", ("마지막 표본 뒤",), None, "", "mon:343 :: t_stop = clock()"),
    (S, 13, "loop_relation", ("돌아온 때의 위쪽 끝",), None, "", "mon:344–359 :: p.join(limits[\"grace\"])"),
    (S, 13, "loop_relation", ("스스로 끝난 작업자의 코드",), None, "", "mon:293–300 :: 비정상 종료", "mon:336–342 :: == n_workers:"),
    (S, 13, "loop_relation", ("빠진 통지",), None, "", 'mon:162–190 :: q.put(("worker_start", wid,', "mon:264–272 :: handle(q.get(timeout=timeout))", 'mon:273–300 :: 종료 메시지 없음', "mon:281–285 :: handle(q.get(timeout=tick))"),
    (S, 13, "output_size", ("stderr 의 형",), "launcher 가 만든 보통 파일의 크기를 적는다", "", "run:306–313 :: reg = stat.S_ISREG(st.st_mode)", 'launch:1105 :: open(files["stderr.log"], "xb") as fe:'),
    (S, 13, "output_size", ("stderr 보다 작지 않음",), "산출의 크기는 그 파일을 품은 폴더를 재는 것이고, 끝 기록을 쓰기 앞에 잰 stderr 는 그 뒤로 줄지 않는다", "라",
     'run:1905 :: "stderr_bytes_at_end": _stderr_bytes(),', "mon:396 :: after = output_bytes(roots)", "mon:113–126 :: total += f.stat().st_size"),
    (S, 13, "output_size", ("줄지 않음",), None, "", "mon:113–126 :: total += f.stat().st_size"),
    (S, 13, "output_size", ("끝 기록을 쓰기 전",), None, "", "mon:404–408 :: if after > limit_bytes:"),
    (S, 13, "output_size", ("돌아온 행의 수",), None, "", "mon:113–126 :: total += f.stat().st_size"),
    # ---------------------------------------------------------------- 시작점 14 — 파일과 명령의 사본
    (S, 14, "file_copy", ("소스 목록 밖 파일의 기대값",), "launcher 에 적힌 상수다 (이 구현이 고친 뒤의 값으로 바꾼다)", "", "launch:57 :: EXTRA_EXECUTED = {", "launch:935 :: extra_rows, p = _check_files(repo, extra"),
    (S, 14, "file_copy", ("이름",), "세 표의 이름은 승인한 소스 목록에서 나오고, 목록이 다르면 시작하지 않는다", "", "launch:929–950 :: modules, p = _check_files(bms, entries", "launch:998–1005 :: modules, p = _check_files(bms, entries"),
    (S, 14, "file_copy", ("찾은 도구",), "모듈을 찾은 것은 그 목록을 차례로 돌며 처음 답한 것이다", "", 'launch:94 :: "meta_path": [name(f) for f in sys.meta_path]', "launch:95–113 :: return name(f), s"),
    (S, 14, "file_copy", ("launcher 가 다시 견준 IDENTITY",), "launcher 가 끝에서 같은 견줌을 하고 그 답을 적는다", "", "launch:1006 :: link = _identity_link(", "launch:417–448 :: def _identity_link("),
    (S, 14, "file_copy", ("두 대조의 판정",), "앞의 대조는 하나라도 다르면 띄우지 않고, 뒤의 대조는 하나라도 다르면 거짓이다", "", 'launch:969 :: return {"ok": not probs, "problems": probs', "launch:1024 :: \"ok\": not probs"),
    (S, 14, "file_copy", ("자리",), "파일의 자리는 저장소의 뿌리에 그 이름을 붙인 것이다", "", "launch:247 :: p = Path(base) / rel"),
    (S, 14, "file_copy", ("META.launcher",), "launcher 자신도 묶인 표의 파일이고, 띄우기 앞에 견줬다", "", "launch:933 :: frame_rows, p = frame_problems(", "launch:1080–1081 :: meta[\"launcher\"] = {"),
    (S, 14, "file_copy", ("SOURCES_A_FRAME",), "승인한 묶음 표와 다른 표로는 시작하지 않는다", "", 'launch:954–958 :: "sources_a_frame":', "launch:599–616 :: elif _canon(doc[k]) != _canon(have[k]):"),
    (S, 14, "file_copy", ("봉인의 환경 표",), "지금 환경에서 다시 만든 두 글이 봉인의 것과 다르면 앞단 식별이 거부한다", "", "c5:675–685 :: if pb != (sealed / \"PROFILE.json\").read_bytes():", "c5:675–685 :: if lock != (sealed / \"REIL_C6.lock.txt\").read_bytes():"),
    (S, 14, "file_copy", ("봉인의 lock",), "lock 이 봉인 MANIFEST 의 항목과 다르거나 첫 줄이 환경 도구의 sha256 과 다르면 띄우지 않는다", "", "launch:262–287 :: rec[\"lock_first_line\"]"),
    (S, 14, "file_copy", ("모듈을 찾은 자리",), "다섯 모듈이 묶인 파일이 아닌 곳에서 적재되면 띄우지 않는다", "", "launch:323–336 :: s.get(\"origin\") != want"),
    (S, 14, "file_copy", REST, "표마다 파일을 읽은 자리에서 해시 · 크기 · 자리를 적고 기대값과 견준다 — 이름이 같으면 같은 파일이다", "",
     'launch:243–259 :: row["ok"] = row["sha256"] == want.get("sha256") and row["bytes"] == want.get("bytes")', 'run:578–580 :: "ok": bool(ok)}', 'run:1791 :: "sources":'),
    (S, 14, "argv_copy", ("승인한 요청서의 자리",), "뿌리에서 센 자리나 `..` 을 지나는 자리, 다른 파일을 가리키는 자리면 두 프로그램 모두 시작하지 않는다", "",
     'run:699–701 :: ".." in PurePosixPath(rel).parts', 'launch:579–582 :: ".." in PurePosixPath(rel).parts', "run:703 :: same_request = (Path(bms) / rel).resolve() == Path(request).resolve()", "launch:585 :: same = (Path(bms) / rel).resolve() == Path(request).resolve()"),
    (S, 14, "argv_copy", ("해석기",), "명령의 앞 다섯이 고정값과 다르면 띄우지 않고, 탐침도 그 해석기로 부른다", "", "launch:339–341 :: \"-I\", \"-B\", \"-X\"", "launch:940–941 :: if list(argv[:5]) != _interp(py, prefix):"),
    (S, 14, "argv_copy", ("해석기의 표지",), "다섯 표지가 이 값이 아니면 띄우지 않는다", "", "launch:344–347 :: \"safe_path\": True", "launch:949 :: probs += _flag_problems(doc, prefix, py)"),
    (S, 14, "argv_copy", ("환경 변수",), "launcher 가 이 값으로 환경을 짓고, 실행기도 가닥 수 셋을 스스로 1 로 놓는다", "", "launch:377–378 :: \"OMP_NUM_THREADS\": \"1\"", "launch:1075 :: env_set={k: env[k] for k in ENV_SET_KEYS}", 'run:1797 :: "blas_env"', "run:2031–2032 :: os.environ[k] = \"1\""),
    (S, 14, "argv_copy", ("단계의 이름",), "코드의 상수다", "", 'launch:68 :: STEP = "phase_a"', "launch:69 :: STEP_NAME = \"07_phase_a\"", "launch:1059 :: \"step\": STEP, \"name\": name"),
    (S, 14, "argv_copy", ("저장소의 기록",), "앞과 뒤에 같은 두 명령을 부르고, HEAD 가 움직였으면 사후 대조가 실패다", "", "launch:398–414 :: 단계 중 HEAD 가 바뀌었다:"),
    (S, 14, "argv_copy", ("원장과 구현 기준",), "코드의 상수다 (옵션의 구현 기준은 이 구현이 더한다)", "", 'run:1788 :: "implementation_basis"', 'run:1790 :: "ledger": str(LEDGER)', "§4-5 :: opts_path"),
    (S, 14, "argv_copy", ("실행 파일과 폴더",), "launcher 가 저장소의 그 파일을 그 폴더에서 띄운다", "", "launch:942–944 :: if script != str(bms / RUN_SCRIPT)", "launch:759 :: cwd=str(cwd)", 'run:1787 :: "cwd": os.getcwd()'),
    (S, 14, "argv_copy", REST, "인자를 받은 그대로 적고, 그 값으로 읽은 자리마다 같은 값을 적는다", "",
     "launch:792–797 :: \"--seal\", str(seal)", 'run:1787 :: "argv": list(sys.argv)', 'run:1788–1797 :: "evidence": str(evidence), "out": str(out)', "run:1718–1722 :: consumed = {"),
    (S, 14, "list_copy", ("HEADER.record_files",), "코드의 상수다", "", 'run:1865 :: "record_files": [STORE_A_NAME, SUPERVISOR_NAME, *RECORD_FILES_A]},'),
    (S, 14, "list_copy", ("META.postcheck.run_files",), "그 폴더를 launcher 가 다시 읽는다 — 그사이에 쓰는 것이 없다", "라", "launch:1022 :: run_files = sorted(", 'run:1929 :: "names": sorted(names_end)'),
    # ---------------------------------------------------------------- 옵션 1 – 6
    (O, 1, "seal_manifest", REST, "읽은 봉인 MANIFEST 의 sha256 이 코드의 상수와 다르면 시작하지 않는다", "", "run:1700–1701 :: if seal_manifest_sha256 != SEAL_MANIFEST_SHA256:", "run:537–539 :: if _sha(c6_b) != seal_manifest_sha256:"),
    (O, 1, "options_file", REST, "옵션 표가 봉인 MANIFEST 의 항목과 다르면 앞단 식별이 거부한다. 그 항목은 이미 등록한 봉인에 적혀 있다", "", "c5:669–671 :: _sha((sealed / n).read_bytes()) != h:"),
    (O, 1, "record_files", REST, "시작점 1 의 `record_files` 와 같다", "", "mon:385–395 :: if back != data:", 'run:1906 :: "records_before_end": {"files": dict(files)'),
    (O, 2, "planned", REST, "봉인의 표가 코드의 옵션과 다르면 앞단 식별이 거부한다", "", 'c5:646–655 :: t.get("planned") != repr(v) or t.get("documented") is not True:'),
    (O, 2, "documented", REST, "위와 같다", "", 'c5:646–655 :: t.get("documented") is not True:'),
    (O, 2, "all_documented", REST, "봉인 표의 이 표지가 참이 아니면 시작하지 않는다 (이 구현이 더한다)", "", "§4-5 :: 봉인 표의 `accepted` 와 `all_documented` 가 True"),
    (O, 2, "accepted", REST, "위와 같다", "", "§4-5 :: 봉인 표의 `accepted` 와 `all_documented` 가 True"),
    (O, 2, "implementation", REST, "봉인에 적힌 구현 파일의 이름이 그 세대의 것과 다르면 시작하지 않는다 (이 구현이 더한다)", "", "§4-6 :: 구현 파일 이름 집합이 그것과 같은지도 본다", "§4-5 :: 구현 파일 이름 집합이 그 세대의 것과 같다"),
    (O, 3, "meta", REST, "세 파일의 옵션 칸을 한 함수가 만든다", "", "§4-5 :: options_meta_a("),
    (O, 3, "options_error", REST, "끝에서 다시 만들다 예외가 나면 실행이 무효다", "", "§4-5 :: END_RECORD.options_error"),
    (O, 3, "maxfev", ("부르지 않은 wave",), "감시를 부르지 않은 wave 에는 규칙이 없다", "", 'run:1126 :: "stop_rule": None'),
    (O, 3, "maxfev", REST, "봉인의 옵션에서 한 번 읽은 수를 모든 자리에 넘긴다", "",
     "run:1772–1774 :: if not _is_int(maxfev) or maxfev < 1:", 'run:1795 :: "maxfev": maxfev},', "run:1864 :: \"maxfev\"", "run:1151 :: rule = StopRule_A(wave, task_unit, self.maxfev", 'run:893 :: "maxfev": self.maxfev'),
    (O, 3, "rule_wave", REST, "wave 마다 번호를 하나씩 매기고 규칙을 하나씩 만든다. 부르지 않은 wave 뒤에는 wave 가 없다", "",
     "run:1056 :: wave = self._calls", "run:1279–1281 :: self._rules.append(rule_rec)", "run:1106–1114 :: self._persistent = why"),
    (O, 4, "identity", ("세대",), "앞단 식별의 결과에 이 구현이 더하는 칸이다", "", "§4-6 :: options_generation"),
    (O, 4, "identity", ("전체 대조",), "앞단 식별은 전체 대조를 하지 않았다고 적는다. 옛 봉인에서 한 대조의 인정은 새 세대의 결과로 옮기지 않는다 (이 구현이 그렇게 정한다)", "", 'c5:700 :: "full_c6_check": "NOT_RUN"', "§4-6 :: NOT_RUN"),
    (O, 4, "identity", REST, "앞단 식별이 문제를 하나라도 적으면 시작하지 않는다", "", 'run:1733–1734 :: not ident.get("ok")', "run:1730–1732 :: ident = e3a.identity(venv=venv, seal=seal, manifest_sha256=seal_manifest_sha256)"),
    (O, 4, "seal_copy", REST, "봉인 MANIFEST 의 sha256 은 코드의 상수이고 다른 것을 읽으면 시작하지 않는다. 끝에서 달라진 봉인은 실행기가 무효로 적는다", "",
     'run:562 :: "c6_manifest_sha256"', "run:1602 :: \"C6_MANIFEST.json\"", "run:1791–1792 :: \"inputs_start\": id_start,", 'launch:817 :: take(INPUT_C6, Path(seal) / "MANIFEST.json")', "launch:269–270 :: if rec[\"manifest_sha256\"] != manifest_sha256:"),
    (O, 4, "argv_form", REST, "launcher 가 이 차례로 명령을 짓고, 그것을 띄우고, 띄운 것을 적는다", "", "launch:784–797 :: \"--seal-manifest-sha256\", str(seal_manifest_sha256)", 'launch:1079 :: meta["argv"] = argv', 'run:1787 :: "argv": list(sys.argv)', 'run:2017 :: "--seal-manifest-sha256"'),
    (O, 5, "schema", ("STORE_A",), "이 구현이 바꾸는 상수다", "", "§4-5 :: reil-c4a-store-a-v2"),
    (O, 5, "schema", ("END_RECORD",), "이 구현이 바꾸는 상수다", "", "§4-5 :: reil-c4a-end-record-v2"),
    (O, 6, "row_options", REST, "행을 만들 때 받은 옵션을 적고, 실행기가 견줘 다르면 무효로 적는다", "", '§4-4 :: row["options_received"] = {k: repr(v)', "§4-5 :: options_mismatch"),
    (O, 6, "partial_options", REST, "위와 같다", "", '§4-4 :: row["options_received"] = {k: repr(v)', "§4-5 :: options_mismatch"),
    (O, 6, "unknown_option", REST, "최적화기가 모르는 옵션을 하나라도 알리면 전체를 멈춘다 — 봉인한 구현은 이 여덟을 다 안다", "", "h:856–859 :: if box.unknown_option:", "c5:694–697 :: _sha(p.read_bytes()) != h:"),
    (O, 6, "printed_option", REST, "그 글은 `disp` 가 참일 때에만 찍히고, 봉인한 값은 거짓이다", "", "main:515–524 :: Initial trust-region radius"),
]


def load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


J = load("judge_model_v6")


def seen_in(job):
    """기록 하나를 판정하며 지나간 확인의 이름들."""
    kind, name = job
    used = set()
    rec, pin = (J.NORMAL[name](), J.PIN_SMALL) if kind == "정상" else J.build(next(c for c in (*J.PARTIAL_REFUSE, *J.V6_REFUSE, *J.FIXED_REFUSE) if c[0] == name))
    J.judge(rec, pin, used=used)
    return used


def all_checks():
    """모형이 보는 확인 모두 — 정상 기록과, 구조 중지로 부분 기록을 남긴 거부 경우를 돌려 모은다."""
    jobs = [("정상", n) for n in J.NORMAL] + [("거부", c[0]) for c in (*J.PARTIAL_REFUSE, *J.V6_REFUSE, *J.FIXED_REFUSE)]
    with multiprocessing.get_context("fork").Pool(J.WORKERS) as pool:
        return set().union(*pool.imap_unordered(seen_in, jobs, chunksize=4))


def spread(keys):
    """표의 행 → 그 행이 말하는 확인들. 자리를 적지 않은 행 (REST) 은 같은 이름의 다른 행이 적지 않은 자리를 모두 맡는다."""
    places, named, out = {}, {}, []
    for item, n, name, where in keys:
        places.setdefault((item, n, name), set()).add(where)
    for item, n, name, where, *_ in ROWS:
        if where is not REST:
            named.setdefault((item, n, name), []).extend(where)
    for item, n, name, where, *_ in ROWS:
        left = sorted(places.get((item, n, name), set()) - set(named.get((item, n, name), ())))
        out.append([(item, n, name, w) for w in (left if where is REST else where)])
    return out


def section(text, no):
    """요청서의 한 절 — `### §4-4` 부터 다음 절의 머리까지."""
    got = re.search(rf"^### {re.escape(no)}[ .].*?(?=^#{{2,3}} |\Z)", text, re.M | re.S) or re.search(rf"^### {re.escape(no.lstrip('§'))}[ .].*?(?=^#{{2,3}} |\Z)", text, re.M | re.S)
    return got[0] if got else None


def look_up(rows, cobyqa, request):
    """근거 줄마다 토막이 그 자리에 있는가 → (어긋난 것, 본 수, 보지 않은 수)."""
    wrong, seen, skipped, texts = [], 0, 0, {}
    words = request.read_text(encoding="utf-8") if request.exists() else None
    for row in rows:
        for basis in row[6:]:
            place, _, token = basis.partition(" :: ")
            if place.startswith("§"):
                part = section(words, place) if words else None
                if words is None:
                    skipped += 1
                    continue
                seen += 1
                if part is None or token not in part:
                    wrong.append((row[:4], place, token, "그 절에 없다"))
                continue
            name, _, lines = place.partition(":")
            first, _, last = lines.partition("–")
            if name in OPTIMIZER:
                if cobyqa is None:
                    skipped += 1
                    continue
                path = cobyqa / ("../../optimize/_minimize.py" if name == "minimize" else f"{name}.py")
                assert hashlib.sha256(path.read_bytes()).hexdigest().startswith(OPTIMIZER[name]), f"{name}.py 의 sha256 이 요청서 §2 의 것이 아니다"
            else:
                path = BMS / "scripts" / FILES[name]
            at = texts.setdefault(path, path.read_text(encoding="utf-8").splitlines())
            part = at[int(first) - 1:int(last or first)]
            seen += 1
            if not any(token in ln for ln in part):
                wrong.append((row[:4], place, token, "\n".join(f"        {i}: {ln}" for i, ln in enumerate(part[:14], int(first)))))
    return wrong, seen, skipped


def cell(text):
    return text.replace("|", "\\|")


def table(rows, covers):
    """요청서 §4-12 에 그대로 넣는 표."""
    out = ["| 번호 | 확인 | 자리 | 답 | 까닭 | 근거 줄 | 전제 |", "|---|---|---|---|---|---|---|"]
    same = Counter(r[:3] for r in rows)
    for row, keys in zip(rows, covers):
        item, n, name, where, why, premise, *lines = row
        spots = [w for *_, w in keys]
        if spots == [""]:
            said = "—" if same[row[:3]] == 1 else "(이름만)"
        elif where is REST:
            said = f"{'나머지 ' if same[row[:3]] > 1 else ''}{len(spots)} 자리" if len(spots) > 3 else " / ".join(w or "(이름만)" for w in spots)
        else:
            said = " / ".join(w or "(이름만)" for w in spots)
        held = why is None
        out.append("| {} | `{}` | {} | {} | {} | {} | {} |".format(
            ("시작점 " if item == S else "옵션 ") + str(n), name, cell(said), "**보류**" if held else "거부", cell(J.HOLD[(name, spots[0])] if held else why),
            " · ".join(dict.fromkeys(f"`{b.partition(' :: ')[0]}`" for b in lines)), premise or "—"))
    return out


def main(argv):
    def option(name):
        return Path(argv[argv.index(name) + 1]) if name in argv else None
    cobyqa, request = option("--cobyqa"), option("--request") or REQUEST
    keys = all_checks()
    covers = spread(keys)
    told = Counter(k for ks in covers for k in ks)
    missing, twice, unknown = sorted(keys - set(told)), sorted(k for k, v in told.items() if v > 1), sorted(set(told) - keys)
    empty = [r[:4] for r, ks in zip(ROWS, covers) if not ks]
    held = {k for k in keys if k[2:] in J.HOLD}
    other = sorted(k for r, ks in zip(ROWS, covers) for k in ks if (r[4] is None) != (k in held))
    mixed = [r[:4] for r, ks in zip(ROWS, covers) if r[4] is None and len(ks) != 1]
    for name, v in (("표에 없는 확인", missing), ("두 번 적은 확인", twice), ("모형에 없는 확인", unknown), ("맡은 확인이 없는 행", empty), ("답이 모형과 다른 확인", other), ("보류 여럿을 한 행에 적음", mixed)):
        for x in v:
            print(f"어긋남 — {name}: {x}")
    wrong, seen, skipped = look_up(ROWS, cobyqa, request)
    for what, place, token, text in wrong:
        print(f"어긋남 — 근거 줄 {place} 에 {token!r} 이 없다 ({' · '.join(map(str, what))})\n{text}")
    bad = missing or twice or unknown or empty or other or mixed or wrong
    lines = table(ROWS, covers) if not (missing or twice or unknown or empty or other or mixed) else []
    count = Counter("보류" if k in held else "거부" for k in keys)
    print(f"확인 {len(keys)} (시작점 {sum(k[0] == S for k in keys)} · 옵션 {sum(k[0] == O for k in keys)}) = 거부 {count['거부']} · 보류 {count['보류']} · 표의 행 {len(ROWS)}")
    print(f"근거 줄 {seen} 개의 토막이 그 자리에 있다" + (f" · 보지 않은 것 {skipped} 개 (폴더나 요청서를 주지 않았다)" if skipped else "") if not wrong else f"근거 줄 {len(wrong)} 개가 어긋난다 (본 것 {seen})")
    print("전제에 기대는 행: " + " · ".join(f"{p} {sum(p in r[5].split(' · ') for r in ROWS)}" for p in PREMISES))
    if bad:
        return 1
    print()
    print("\n".join(lines))
    doc = {"premises": PREMISES, "files": {**{k: "bms-balancing/scripts/" + v for k, v in FILES.items()}, **{k: "scipy/optimize/_minimize.py" if k == "minimize" else f"scipy/_lib/cobyqa/{k}.py" for k in OPTIMIZER}},
           "rows": [{"item": r[0], "no": r[1], "check": r[2], "where": [w for *_, w in ks], "answer": "보류" if r[4] is None else "거부", "why": r[4] or J.HOLD[ks[0][2:]], "premise": r[5].split(" · ") if r[5] else [],
                     "lines": [dict(zip(("at", "text"), b.split(" :: ", 1))) for b in r[6:]]} for r, ks in zip(ROWS, covers)],
           "checks": [[*k, "보류" if k in held else "거부"] for k in sorted(keys)]}
    text, path = json.dumps(doc, ensure_ascii=False, indent=1) + "\n", HERE / "CHECKS_v6.json"
    if "--write" in argv:
        path.write_text(text, encoding="utf-8")
    assert path.exists() and path.read_text(encoding="utf-8") == text, "CHECKS_v6.json 이 이 스크립트의 결과와 다르다 (--write 로 다시 쓴다)"
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
