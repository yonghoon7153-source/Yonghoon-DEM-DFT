"""재구축 실행기 · 하네스 변이 증명 (2026-12-16 · 원장 §188 · §189 — CE 정정 세대 · 앞 세대 evidence/reil_c4_env_rebuild_selftest_20261215/
mutation_proof_runner.py 의 틀) — selftest_runner.py 의 사례가 겨냥한 자리를 하나씩 끈 사본 (임시 거울) 에서 실제로 잡히는지 본다. 저장소는 읽기만 한다
(거울을 만들 때 · 고정값 대조).

  /usr/bin/python3.11 -I -B mutation_proof_runner.py --repo /home/user/Yonghoon-DEM-DFT [--jobs 2] [--only M01,X05,...] [--summary-out F]
  (--quick: 변이마다 selftest 를 기대 사례만으로 돌리는 개발 점검 — 기록 실행은 늘 전체 사례 · --summary-out 은 x 모드 — 있으면 시작하지 않는다)

- RM0 = 변이 없음 (대조군 · 모든 사례 PASS · 예외 0 이어야 한다 · 실행마다 맨 앞에 혼자 돈다).
- M01–M27 · N01–N38: 앞 세대 변이를 새 코드의 같은 자리 (원문이 그대로면 그대로) 또는 고친 자리 (README '자리 옮긴 변이') 에 — 물려받은 장치가 이
  세대에서도 시험에 잡히는지. N35 는 없는 경로 (10 월 실행기 · 샌드박스 저장소에 없음 → 거울 밖 예외로 잡힘) 대신 **있는** 다른 파일로 다시 겨눈다
  (Codex CE-N1: 없는 경로를 겨눈 변이는 그 장치가 아니라 예외로 잡힌다).
- X01–X58: 이 세대 (CE-B1–B5 · CE-IF1–IF2 · CE-N1) 의 고친 조각마다 하나 이상 · X59–X61: 자체 검토로 고친 것 (게시 몫 10 s · 게시 뒤 두 단계는 시간으로
  건너뛰지 않음 — T75a · T75b). X62–X78 (2 차 · 본 세션 검토): S10-P2 (게시 뒤 git 의 고정 timeout · 관측 · 가지 읽기 · 고정값 15 s) · S10-P2b (가지 값
  판정 · '알 수 없음' · 맞춤 뒤 첫 원인 · publish_check) · S10-P3 (게시 뒤 소유 대조 0 · rc 3 의 stderr · Run.published · Run.index_aligned) · S10-P4
  (안내 · stderr · 끊김도) · PC-1 (precheck 예외 · run 의 원인) 의 조각마다 하나. 2 차에서 자리를 옮긴 변이: M19 · X42 · X60 · X61 (README '2 차').
  X79–X81 (3 차 · 주 세션 결정 D-a · D-c): 길 B 의 관측 생략 끔 (X79) · 가지 읽기의 OSError 잡기 끔 (X80) · '알 수 없음' 길의 Run.published 끔 (X81).
  3 차에서 기대를 고친 변이: X63 (길 B 는 관측을 부르지 않아 T77a · T77b 가 더는 이 자리를 지나지 않음 → T76a 만) · 새 사례가 더 잡는 자리:
  X64 · X65 · X69 (+ T77d — 가지 읽기의 timeout · publish_check 를 T77d 도 봄) · X66 · X67 (+ T77d · T77e — 못 읽은 가지를 게시 0 · 게시됨으로) ·
  X71 (+ T77e — 앞 판 꼴의 rc 3 줄에는 '게시 여부를 알 수 없다' 가 없음 · 개발 점검 dev29 의 덤을 기대로).
- v4 판 (2026-12-21 · 원장 §193 · §194 Z1–Z5): 자리 옮김 23 (M15 · M19 · N19 · N29 · N38 · X37 · X38 · X39 · X41 · X42 · X48 · X59 · X60 · X61 ·
  X63 · X64 · X66 · X67 · X68 · X69 · X74 · X80 · X81 — 원문이 바뀐 자리를 같은 장치의 새 자리로 · README 'v4 자리 옮김') · 은퇴 1 (X79 — 길 B 의 관측
  생략 (OBS_SKIPPED_PATH_B) 이 v4 에서 없어졌다 · 게시됨이면 늘 관측 · 그 반대 '관측 끔' 은 F13) · 새 F01–F71 (CF-B1 · B2 · IF2 · IF3 · IF4 · N2 의 장치마다
  하나 이상 · 운영 고정값 · TRAILER (2026-12-21 커밋 귀속 규칙 — 검토 발견 아님) · 하네스 기록). 기대 사례에 새 사례 (T81–T106 · R4-…) 를 더한 앞 변이는
  README 의 표.
- v4 판 2 차 (2026-12-21 · 주 세션 검토 MS-1 · MS-2 · MS-3 · 시험 빈틈 둘 — 검토 발견 아님 · Codex 지적 아님): 2 차 자리 옮김 9 (X39 · X63 · X66 · X67 ·
  F10 · F11 · F13 · F45 · F48 — 기대 사례는 그대로) · 새 G01–G09 (MS-1 관측 --no-renames · MS-2 게시 직전 작업트리 · 게시 뒤 작업트리 · 다른 저장소 ·
  경로 줄 utf-8 · publish_check 의 작업트리 · MS-3 게시 상태 줄 · 빈틈 둘: 게시 뒤 HEAD 의 가지 · 관측 끊김). 변이 225 · 기대 사례는 README §6-2.
- v4 판 3 차 (2026-12-21 · 주 세션 검토 MS-4 — 검토 발견 아님 · Codex 지적 아님): 새 G10–G16 (승인된 대상 대조 끔 · 운영 가지 글자 · 운영 작업트리
  글자 · 못 읽은 값을 건너뛰고 견줌 · info 에 적지 않음 · 가지만 견줌 · 작업트리만 견줌 — G13–G16 은 하위 작업이 더함). 앞 변이 225 의 원문은 모두 그대로 한 번씩 (자리 옮김 0).
  기대를 고친 변이: F02 (MS-4 가 R4-B1d 를 가림 — 가지 전환은 이제 S0 의 MS-4 가 먼저 거부 → 새 시험 빈틈 사례 T118 (precheck 기록의 identity.branch 만
  다름) 로 옮김). 변이 232 · 사례 ID 228.
- v5 판 (2026-12-22 · 원장 §197 · §198 — Codex CG-B1 · B2 · IF1 + 주 세션이 더한 것): 자리 옮김 17 (M20 · N28 · N29 · X38 · X41 · X73 · F12 · F17 · F18 · F19 · F20 · F23 ·
  F35 · F37 · F38 · F39 · F63 — 같은 장치의 새 자리 · 열은 새 사례를 기대에 더함) · 은퇴 2 (F21 · F22 — 막는 목록 REDIRECT_VARS 가 없어졌다 · 허용
  목록 쪽은 H01–H18) · 새 H01–H93 (v5 의 장치마다 하나 이상). 나머지 213 은 원문 · 기대 그대로. 변이 323.
- `--only` 로 조각을 나눈다 (기록 실행 = 조각마다 RM0 대조군 + 고른 변이 · 조각의 합 = 전체 목록 — README 의 조각 인자).
- 판정 (Codex CE-N1): selftest_runner 를 `--status-out` 으로 돌려 사례 ID 마다 PASS · FAIL (판정을 돌렸고 거짓 = 실행된 FAIL) · UNREACHED (판정 전 예외)
  를 받는다. 변이는 **rc 1 이고 기대 사례가 모두 PASS 아님** 일 때만 잡힘. 기대 사례마다 실행된 FAIL 인지 UNREACHED 인지 따로 적고, 기대 밖에서
  PASS 아닌 사례 (덤으로 잡힘) 도 적는다. 대조군 = rc 0 · 모두 PASS · 예외 0.
- 변이마다 표지 프로세스 이름에 세 자리 salt (변이 번호) 를 붙이고, 앞뒤로 자기 표지를 찾아 끝내고 적는다 (앞 세대 그대로).
- 변이 사본은 대상 두 파일만 바뀐다 (거울의 다른 파일 = 저장소 바이트 · 고정값 대조). 바꾼 사본이 문법상 틀리면 그 변이는 '설정 실패' (잡힘 아님).
"""
from __future__ import annotations

import argparse
import concurrent.futures
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("sandbox_lib", HERE / "sandbox_lib.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
RUN, HAR = L.NEW_RUN, L.NEW_HAR
MARKERS = ("31.4159", "27.1828", "41.4142", "51.6180", "61.8034", "71.0678")
B4_ALL = ["R-B4a", "R-B4b", "R-B4c", "R-B4d", "R-B4e", "R-B4f", "R-B4g", "R-B4h", "R-B4i"]

#: (이름, [(파일, 바꿀 원문, 바꿀 내용)], 반드시 PASS 아니어야 할 사례)
MUTANTS = [
    # ── 앞 세대 변이 (RM1–RM27 을 옮긴 M) — 원문 그대로 또는 자리 옮김 ──
    ("M01 -B 를 뺌 (하네스 argv · 실행기 확인) — v3 RM1", [(HAR, '        cmd = [cfg["py"], "-I", "-B", str(runner), mode]', '        cmd = [cfg["py"], "-I", str(runner), mode]'),
      (RUN, " or not sys.flags.isolated or not sys.flags.dont_write_bytecode:", " or not sys.flags.isolated:")], ["T1a"]),
    ("M02 자식 env 에서 CA 변수를 빼지 않음 — RM2", [(RUN, "        r_ca = sorted(k for k in base if k in CA_NAMES)\n", "        r_ca = []\n")], ["T1f"]),
    ("M03 그룹이 아니라 본 자식만 끊음 — RM3", [(RUN, "                os.killpg(p.pid, sig)\n            except ProcessLookupError:\n                break\n            end = time.monotonic() + wait\n            gone = False",
                                         "                os.kill(p.pid, sig)\n            except ProcessLookupError:\n                break\n            end = time.monotonic() + wait\n            gone = False")], ["T7"]),
    ("M04 S10 의 뒤 오류가 첫 원인 자리를 차지함 — RM4", [(RUN, "        rec = {\"step\": \"S10\", \"reason\": f\"{type(exc).__name__}: {str(exc)[:300]}\", \"utc\": utc(), \"t_rel\": run.rel()}\n        if run.stopped is None:",
                                                "        rec = {\"step\": \"S10\", \"reason\": f\"{type(exc).__name__}: {str(exc)[:300]}\", \"utc\": utc(), \"t_rel\": run.rel()}\n        if True:")], ["T9"]),
    ("M05 S10 의 5 s 미만 보호 끔 — RM5 (자리 옮김: commit_e2 의 guard · 게시 몫 10 s 도 함께 꺼짐)", [(RUN, "        if need is not None and left < need:\n            c[\"skipped_reason\"]",
                                                                    "        if False:\n            c[\"skipped_reason\"]")], ["T12", "R-B5a", "T75a"]),
    ("M06 precheck 선행 확인 중 존재 검사만 뺌 — RM6 (자리 옮김: read_precheck 의 폴더 없음 가지)",
     [(RUN, '    except FileNotFoundError:\n        return None, "precheck 의 바깥 반환이 없다', '    except ZeroDivisionError:\n        return None, "precheck 의 바깥 반환이 없다')], ["T2"]),
    ("M07 승인 블록의 실행기 · 하네스 · 도구 sha 대조 끔 — RM7", [(RUN, "            if at_head(rel) != blk[key] or on_disk != blk[key]:", "            if False:")], ["T4", "T34"]),
    ("M08 남은 자식 검사 끔 — RM8 (자리 옮김: 들여쓰기)", [(RUN, "        if not timed_out:\n            survivors = self._kill_group(p, only_if_alive=True)",
                                                 "        if False:\n            survivors = self._kill_group(p, only_if_alive=True)")], ["T8"]),
    ("M09 승인 블록의 요청서 경로 대조 끔 — RM9", [(RUN, "        if blk[\"request\"][\"path\"] != plan[\"request_rel\"]:", "        if False:")], ["T15"]),
    ("M10 하네스 정리가 실행기 하나만 침 — RM10 (자리 옮김: sweep 의 look)", [(HAR, "    def look() -> dict:\n        cur = live_descendants(me)",
                                                                   "    def look() -> dict:\n        cur = {k: v for k, v in live_descendants(me).items() if k == runner.pid}")],
     ["T11", "T11b", "T11c"]),
    ("M11 child subreaper 를 두지 않음 — RM11", [(HAR, "    if not set_subreaper(True):", "    if not set_subreaper(False):")], ["T11c"]),
    ("M12 실행기가 끝난 뒤 남은 자손을 실행기 rc 로 덮음 — RM12", [(HAR, "        elif leftover:\n            rc = 126", "        elif False:\n            rc = 126")], ["T11c"]),
    ("M13 도입 커밋 블록 ↔ HEAD 블록 본문 대조 끔 — RM13", [(RUN, "            if bp_at or raw_at != raw:", "            if False:")], ["T16"]),
    ("M14 요청 커밋의 요청서 sha 대조 끔 — RM14", [(RUN, '        if g_rc.returncode != 0 or sha_bytes(g_rc.stdout) != blk["request"]["sha256"]:', "        if False:")], ["T19"]),
    ("M15 request 가 객체인지 확인을 v2 로 되돌림 — RM15 (v4 자리 옮김: find_approval 의 칸별 대조 · request = 정확히 두 칸 · T96d 도)",
     [(RUN, '            if not isinstance(v, dict) or set(v) != {"path", "sha256"}:', '            if isinstance(v, dict) and set(v) != {"path", "sha256"}:')], ["T18", "T96d"]),
    ("M15b 블록 JSON 이 객체인지 확인 끔 — RM15b", [(RUN, "    if not isinstance(blk, dict):\n        return None, [\"승인 블록이 JSON 객체가 아님\"], raw",
                                            "    if False:\n        return None, [\"승인 블록이 JSON 객체가 아님\"], raw")], ["T18b"]),
    ("M16 S10 의 보호 경로 작업트리 재대조 끔 — RM16", [(RUN, '        problems += [f"작업트리: {ln}" for ln in dirty_end]', "        problems += []")], ["T20"]),
    ("M17 커밋 제목 판정에서 run.stopped 를 뺌 — RM17 (자리 옮김: commit_e2)", [(RUN, "    ok_so_far = not stopped and not run.stopped and not problems and not run.followups",
                                                                     "    ok_so_far = not stopped and not problems and not run.followups")], ["T21"]),
    ("M18 11_after_commit 의 stopped · followups 갱신 끔 — RM18", [(RUN, '    after["stopped"], after["followups"] = run.stopped, run.followups        # v3', "    pass        # v3")], ["T21"]),
    ("M19 커밋 게시 (update-ref) 실패 (가지 = 기대 HEAD) 를 첫 원인으로 올리지 않음 — RM19 (v4 자리 옮김: 세 갈래 판정의 게시 0 가지)",
     [(RUN, '        raise RuntimeError(f"git commit 게시 실패 (update-ref {ur_txt} · 가지 {branch} = 기대 HEAD {bhead[:12]} · 잠김 또는 기대 HEAD 대조 거부) — 새 커밋 "\n'
            '                           f"{new} 은 가지에 없다 (게시 0 · reset 0): {ur_detail}")', "        return")], ["T9b"]),
    ("M20 자식 env 에서 PYTHON* 을 빼지 않음 — RM20", [(RUN, '        r_py = sorted(k for k in base if k.lstrip("_").startswith("PYTHON") and k not in PY_KEEP)\n', "        r_py = []\n")], ["T1f", "R5-X9"]),
    ("M21 비밀값 검사에서 PIP_CERT · 프록시 값을 뺌 — RM21", [(RUN, '    vals.update({k: v for k, v in run.environ.items() if (k == "PIP_CERT" or k in PROXY_NAMES) and len(v) >= 8})', "    pass")], ["T23"]),
    ("M22 precheck 의 스테이지 검사 끔 — RM22", [(RUN, "    if staged:", "    if False:")], ["T25"]),
    ("M23 S10 의 git add 전 스테이지 검사 끔 — RM23 (자리 옮김: commit_e2)", [(RUN, "    if pre_staged:", "    if False:")], ["T25b"]),
    ("M24 깨진 precheck 기록을 통제된 거부로 바꾸지 않음 — RM24 (자리 옮김: precheck_record_problems)",
     [(RUN, "    except (json.JSONDecodeError, UnicodeDecodeError) as exc:\n        return [f\"precheck 기록을 읽지 못함",
       "    except ZeroDivisionError as exc:\n        return [f\"precheck 기록을 읽지 못함")], ["T24"]),
    ("M25 새 커밋의 변경 집합 대조 끔 — RM25 (자리 옮김: commit_e2 · 게시 전)", [(RUN, "    if changed != files:\n", "    if False:\n")], ["T26"]),
    ("M27 자식 정리의 KILL 뒤 대기를 timeout 없이 되돌림 — RM27", [(RUN, "            try:\n                p.wait(timeout=5.0)", "            try:\n                p.wait()")], ["T28"]),
    # ── 앞 세대에서 더하거나 바꾼 장치 (N) ──
    ("N01 승인 울타리를 11 월 것으로 되돌림 (§3-5 의 2)", [(RUN, 'APPROVAL_FENCE = "```c4env-rebuild-approval"', 'APPROVAL_FENCE = "```c4env-reseal-approval"')], ["T30", "T1a"]),
    ("N02 kind 대조 끔 (§3-5 의 2)", [(RUN, '    if blk.get("kind") != APPROVAL_KIND or blk.get("decision") != "APPROVED":', '    if blk.get("decision") != "APPROVED":')], ["T32"]),
    ("N03 승인 블록의 고정 도구 칸을 필수에서 뺌 (§3-5 의 2)", [(RUN, 'BLOCK_SHA_KEYS = ("runner_sha256", "harness_sha256", "checker_sha256", "profile_sha256", "gate_sha256", "env_profile_sha256")',
                                                    'BLOCK_SHA_KEYS = ("runner_sha256", "harness_sha256", "checker_sha256")')], ["T33"]),
    ("N04 승인 블록 ↔ 고정 도구 넷 sha 대조를 뺌 (실행기 · 하네스만 · §3-5 의 2)",
     [(RUN, '        for key, rel in (("runner_sha256", plan["runner_rel"]), ("harness_sha256", plan["harness_rel"]), *plan["tools"].items()):',
       '        for key, rel in (("runner_sha256", plan["runner_rel"]), ("harness_sha256", plan["harness_rel"])):')], ["T34"]),
    ("N05 하네스: SP₀ 부모 확인을 끄고 부모까지 만듦 (§4-3 16) — 자리 옮김: ancestor_problem 의 없음 가지 · make_out",
     [(HAR, '        except FileNotFoundError:\n            return f"SP₀ 의 부모가 없다', '        except FileNotFoundError:\n            break\n            return f"SP₀ 의 부모가 없다'),
      (HAR, '    fds = [open_dir(cfg["sp"].parent)]', '    cfg["sp"].parent.mkdir(parents=True, exist_ok=True)\n    fds = [open_dir(cfg["sp"].parent)]')], ["T40"]),
    ("N06 하네스: SP₀ 있음 확인을 끄고 있던 것을 씀 (§4-3 16) — 자리 옮김: refusal · make_out",
     [(HAR, "        if os.path.lexists(sp):", "        if False:"),
      (HAR, "                os.mkdir(name, 0o777, dir_fd=fds[-1])           # 한 단계만",
       "                try:\n                    os.mkdir(name, 0o777, dir_fd=fds[-1])\n                except FileExistsError:\n                    pass           # 한 단계만")],
     ["T41", "T42"]),
    ("N07 하네스: run 의 출력 폴더 확인을 v3 로 되돌림 (없으면 만듦) — 자리 옮김: refusal · make_out",
     [(HAR, "    if os.path.islink(sp) or not sp.is_dir() or os.path.islink(outer) or not outer.is_dir():\n        return", "    if False:\n        return"),
      (HAR, '        for name, make in ((cfg["sp"].name, mode == "precheck"), (cfg["outer"].name, mode == "precheck"), (mode, True)):',
       '        for name, make in ((cfg["sp"].name, not os.path.lexists(cfg["sp"])), (cfg["outer"].name, not os.path.lexists(cfg["outer"])), (mode, True)):')],
     ["T2a"]),
    ("N08 실행기: SP₀ 안이 하네스 출력 하나뿐인지 확인 끔", [(RUN, '    elif info["sp"]["entries"] != [plan["outer"].name]:', "    elif False:")], ["T44"]),
    ("N09 실행기: SP₀ 부모 확인 끔 — 자리 옮김: sp_parent_problem 전체", [(RUN, '    anc = sp_parent_problem(sp.parent, plan["repo"])', "    anc = None")],
     ["T45", "R-B2c", "R-B2f", "R-B2h"]),
    ("N10 옵션 장치: S7 · S8 시작 전 Pf sha 대조 끔 (§4-4)", [(RUN, '    if got != o["profile_sha256"]:', "    if False:")], ["T50"]),
    ("N11 옵션 장치: initial_tr_radius planned 대조 끔 (§4-4)", [(RUN, '    if planned != o["planned"]:', "    if False:")], ["T52"]),
    ("N12 옵션 장치: 구현 파일 목록 대조 끔 (§4-4)", [(RUN, '    if names != sorted(o["impl_files"]):', "    if False:")], ["T53"]),
    ("N13 옵션 장치: 비교용 COBYQA_OPTIONS.json 바이트 sha 대조 끔 (§4-4)",
     [(RUN, "    P = [] if sha_bytes(b) == o[\"sha256\"] else [f\"{o['file']} sha {sha_bytes(b)[:12]}… ≠ 고정 {o['sha256'][:12]}…\"]", "    P = []")], ["T54"]),
    ("N14 S9c: 비교용 ↔ 옛 봉인 11 파일 대조 끔", [(RUN, '    if differ or not cmp["n_seal"]:', "    if False:")], ["T65", "T66"]),
    ("N15 S9a: RECORD 34 ↔ 11 월 원문 바이트 대조 끔", [(RUN, "        if differ or not b:", "        if False:")], ["T62"]),
    ("N16 D5: RECORD 밖 파일 0 · 0 확인 끔 (11 월처럼 표지만) — 자리 옮김: 정수 0 판정 줄", [(RUN, "        if not (type(k) is int and k == 0):", "        if False:")],
     ["T63", "T64", "R-N1c"]),
    ("N17 S8 실패 때 07_probe_diff 를 쓰지 않음 (§4-3 17)", [(RUN, "                    probe_diff(run)                              # §4-3 17", "                    pass                              # §4-3 17")], ["T60", "T61"]),
    ("N18 S9d: 게이트 보고 (ok · 대상 8) 대조 끔 (rc 만)", [(RUN, '    if not isinstance(rep, dict) or rep.get("ok") is not True or names != sorted(plan["gate_checks"]) or differ:', "    if False:")], ["T68", "T69"]),
    ("N19 S10 add 대상을 v3 처럼 넓힘 (E2 + 보호 tree · §3-5 의 4) — 자리 옮김: 격리 index 의 add (v4: index=)",
     [(RUN, '    step("add", "add", "-f", "--", E_rel, index=index)', '    step("add", "add", "-f", "--", E_rel, *plan["protected_trees"], index=index)')], ["T20"]),
    ("N20 V3-N2: protected_changed 를 v3 처럼 커밋 뒤에 대입 — 자리 옮김", [(RUN, '        after["protected_changed"] = problems                        # V3-N2', '        pass                        # V3-N2'),
                                                              (RUN, '        commit_e2(run, after, head_before, problems, stopped, end)\n',
                                                               '        commit_e2(run, after, head_before, problems, stopped, end)\n        after["protected_changed"] = problems\n')],
     ["R-N2a", "R-N2d"]),
    ("N21 V3-N2: precheck · S0 의 git diff --cached rc 확인 끔", [(RUN, "    if cached.returncode != 0:                                                       # V3-N2 — 못 읽은",
                                                       "    if False:                                                       # V3-N2 — 못 읽은")], ["R-N2b"]),
    ("N22 V3-N2 (같은 꼴): precheck · S0 의 보호 경로 git status rc 확인 끔", [(RUN, "    if dirty.returncode != 0:", "    if False:")], ["R-N2b"]),
    ("N23 V3-N2: S10 의 git add 전 git diff --cached rc 확인 끔 — 자리 옮김: commit_e2 의 step (ok = 모든 rc)",
     [(RUN, '    pre_staged = [x for x in step("diff --cached", "diff", "--cached", "--name-only", "-z").stdout.split("\\0") if x]',
       '    pre_staged = [x for x in step("diff --cached", "diff", "--cached", "--name-only", "-z", ok=tuple(range(256))).stdout.split("\\0") if x]')], ["T74"]),
    ("N24 V3-N2 (같은 꼴): S10 의 보호 경로 git status rc 확인 끔", [(RUN, "        if st.returncode != 0:", "        if False:")], ["R-N2d"]),
    ("N25 V3-N3: 정리의 '이미 보냄' 키를 pid 로 되돌림", [(HAR, '                if (p, e["start"]) not in sent and signal_exact(p, e["start"], sig):\n                    sent.add((p, e["start"]))',
                                                 '                if p not in sent and signal_exact(p, e["start"], sig):\n                    sent.add(p)')], ["R-N3a"]),
    ("N26 V3-N3: prctl argtypes 를 밝히지 않음", [(HAR, "        libc.prctl.argtypes = [ctypes.c_int, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong]", "        pass")], ["R-N3b"]),
    ("N27 V3-N1: 10_porcelain_end 를 v3 처럼 일반 쓰기 (덮어씀) — 자리 옮김: run.write", [(RUN, '        run.write("E", "10_porcelain_end.txt", porcelain_end)',
                                                                         '        (run.E / "10_porcelain_end.txt").write_text(porcelain_end, encoding="utf-8")')], ["R-N1"]),
    ("N28 W1: git 의 --no-optional-locks 를 뺌 (v3 처럼) — v5 자리 옮김: GIT_FLAGS 의 첫 인자", [(RUN, 'GIT_FLAGS = ("--no-optional-locks", "--no-replace-objects",', 'GIT_FLAGS = ("--no-replace-objects",')],
     ["R-W1", "T45", "R-IF1g", "T27d", "T120a"]),
    ("N29 고정값: 요청서 경로를 v4 로 (이 세대 = v5 경로 · v5 자리 옮김)", [(RUN, '"request_rel": "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v5_20261222.md",',
                                                '"request_rel": "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v4_20261221.md",')], ["T27"]),
    ("N30 고정값: 기록 폴더 E2 를 11 월 NE 로", [(RUN, '    E = "bms-balancing/evidence/reil_c4_env_rebuild_20261215"   # E2', '    E = "bms-balancing/evidence/reil_c4_env_20261124"   # E2')], ["T27"]),
    ("N31 고정값: 옛 봉인 NS 의 보호 tree 값", [(RUN, '            NS: "26ddf79ad449eb0906cb38fd42e157d812d578df",', '            NS: "0000000000000000000000000000000000000000",')], ["T27"]),
    ("N32 고정값: 옵션 장치의 planned 를 0.1 로 (옵션 v2 값)", [(RUN, '                    "option": "initial_tr_radius", "planned": "1.0",', '                    "option": "initial_tr_radius", "planned": "0.1",')], ["T27"]),
    ("N33 고정값: S7 emit 대상을 v3 처럼 봉인 폴더로", [(RUN, '            ("S7", 180.0, [("07_emit", [V, Pf, "emit", str(PR)], py_env, "0")]),',
                                              '            ("S7", 180.0, [("07_emit", [V, Pf, "emit", NS], py_env, "0")]),')], ["T27"]),
    ("N34 하네스 고정값: 출력 폴더를 11 월 이름 (c4env18_outer) 으로", [(HAR, '"outer": sp / "c4env18r_outer",', '"outer": sp / "c4env18_outer",')], ["T27b"]),
    ("N35 S0 의 diff 바탕을 다른 (있는) 파일로 — 다시 겨눔: 앞 세대는 샌드박스에 없는 10 월 실행기 경로 (예외로 잡힘) · 이번은 있는 대조기 K",
     [(RUN, '        "base_runner_rel": "bms-balancing/scripts/reil_c4_env_reseal_run.py",', '        "base_runner_rel": "bms-balancing/scripts/reil_c4_env_reseal_check.py",')],
     ["T27", "T1g"]),
    ("N36 비밀값 검사 대상에서 E2 를 뺌", [(RUN, "    for root in (run.E,):", "    for root in ():")], ["T9", "T23"]),
    ("N37 고정값: 보호 파일에서 환경 게이트 G 를 뺌 (§3-5 의 3)", [(RUN, '            G: "ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9",', "")], ["T27"]),
    ("N38 고정값: guarded 에서 v3 근거 폴더 (_20261216) 를 뺌 — v4 자리 옮김: 끝 항목이 아니라 가운데 줄 (새 끝 항목 _v4 는 F63)",
     [(RUN, '                    "bms-balancing/evidence/reil_c4_env_rebuild_selftest_20261216",    # v3 판 근거 (§189 — 같은 까닭 · _20261215 도 그대로)\n', "")], ["T27"]),
    # ── 이 세대 (CE) 의 고친 조각 ──
    # CE-B1 소유
    ("X01 CE-B1 own(): 이미 있는 폴더를 받아들임 (생성 충돌을 소유로)", [(RUN, '            raise NotOwned(f"{path} 가 이미 있다 (남의 것 · 생성 충돌) — 소유하지 않는다") from exc', "            pass")], ["R-B1b"]),
    ("X02 CE-B1 main: E2 를 소유하지 못해도 S10 으로 감 (rc 2 대신)", [(RUN, '        if "E" not in run.owned:                     # CE-B1', '        if False:                     # CE-B1')], ["R-B1a", "R-B1b"]),
    ("X03 CE-B1 require_owned 가 정체를 보지 않음", [(RUN, "        for key, ident in self.owned.items():\n            p = self.paths[key]",
                                               "        return\n        for key, ident in self.owned.items():\n            p = self.paths[key]")], ["R-B1c", "R-B1d", "R-B2j"]),
    ("X04 CE-B1 · B2 own(): R · E2 를 경로로 만듦 (확인한 부모 fd 아님 · 링크를 따라감)", [(RUN, "            os.mkdir(path.name, 0o777, dir_fd=parent_fd)", "            os.mkdir(path, 0o777)")], ["R-B2j"]),
    # CE-B2 조상 (하네스)
    ("X05 CE-B2 하네스: 조상 확인 (ancestor_problem) 전체 끔", [(HAR, '    why = ancestor_problem(sp.parent, cfg["repo"])', "    why = None")],
     ["R-B2a", "R-B2b", "R-B2d", "R-B2e", "R-B2g", "T40"]),
    ("X06 CE-B2 하네스: 조상 링크 판정 (S_ISLNK) 만 끔", [(HAR, '        if stat.S_ISLNK(st.st_mode):\n            return f"SP₀ 의 조상이 링크다', '        if False:\n            return f"SP₀ 의 조상이 링크다')],
     ["R-B2a", "R-B2b", "R-B2d"]),
    ("X07 CE-B2 하네스: 부모 실제 경로 = 고정 문자열 확인 끔", [(HAR, '    if real != str(parent):\n        return f"SP₀ 의 부모의 실제 경로', '    if False:\n        return f"SP₀ 의 부모의 실제 경로')], ["R-B2g"]),
    ("X08 CE-B2 하네스: 부모가 저장소 밖인지 확인 끔", [(HAR, '    if os.path.commonpath([repo_real, real]) == repo_real:\n        return f"SP₀ 의 부모가 저장소 안이다',
                                              '    if False:\n        return f"SP₀ 의 부모가 저장소 안이다')], ["R-B2e"]),
    ("X09 CE-B2 하네스: 출력 폴더 열기 · 만들기가 링크를 따라감 (DIR_FLAGS 에서 O_NOFOLLOW 뺌)",
     [(HAR, "DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC", "DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC")], ["R-B2i"]),
    # CE-B2 조상 (실행기) — 전체 끔은 N09
    ("X10 CE-B2 실행기: 조상 링크 판정만 끔", [(RUN, '        if stat.S_ISLNK(st.st_mode):\n            return {"sp_ancestor_link": str(cur)}',
                                         '        if False:\n            return {"sp_ancestor_link": str(cur)}')], ["R-B2c"]),
    ("X11 CE-B2 실행기: 부모 실제 경로 확인 끔", [(RUN, '    if real != str(parent):\n        return {"sp_parent_realpath"', '    if False:\n        return {"sp_parent_realpath"')], ["R-B2h"]),
    ("X12 CE-B2 실행기: 부모가 저장소 밖인지 확인 끔", [(RUN, '    if os.path.commonpath([repo_real, real]) == repo_real:\n        return {"sp_parent_in_repo"',
                                               '    if False:\n        return {"sp_parent_in_repo"')], ["R-B2f"]),
    # CE-B3 precheck 기록
    ("X13 CE-B3 precheck 기록 폴더 = 정확히 셋 확인 끔", [(RUN, "        if names != sorted(PRECHECK_FILES):", "        if False:")], ["R-B3a", "R-B3b"]),
    ("X14 CE-B3 precheck 기록의 lstat (링크 아닌 일반 파일 · 링크 수 1) 확인 끔", [(RUN, "            if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:", "            if False:")],
     ["R-B3c", "R-B3g", "R-B3j"]),
    ("X15 CE-B3 링크 수 1 확인만 끔 (하드링크 통과)", [(RUN, "            if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:", "            if not stat.S_ISREG(st.st_mode):")], ["R-B3g"]),
    ("X16 CE-B3 연 파일의 fstat = lstat 대조 끔", [(RUN, "                if (fst.st_dev, fst.st_ino, fst.st_mode, fst.st_nlink, fst.st_size) != (st.st_dev, st.st_ino, st.st_mode, st.st_nlink, st.st_size):",
                                              "                if False:")], ["T72"]),
    ("X17 CE-B3 바깥 반환의 stdout · stderr 크기 · sha 대조 끔", [(RUN, '            "stdout": {"bytes": len(data["stdout.log"]), "sha256": sha_bytes(data["stdout.log"])},\n'
                                                       '            "stderr": {"bytes": len(data["stderr.log"]), "sha256": sha_bytes(data["stderr.log"])}}', "            }")],
     ["R-B3d", "T73f"]),
    ("X18 CE-B3 바깥 반환 kind 대조 끔", [(RUN, '    want = {"kind": "C4ENV_REBUILD_OUTER_RETURN", "mode": "precheck",', '    want = {"mode": "precheck",')], ["T73a"]),
    ("X19 CE-B3 바깥 반환 mode 대조 끔", [(RUN, '"mode": "precheck", "rc": 0, "argv"', '"rc": 0, "argv"')], ["T73b"]),
    ("X20 CE-B3 바깥 반환 칸 대조가 형을 보지 않음 (strict_same → ==)", [(RUN, "        if w is None or not strict_same(got, w):", "        if w is None or got != w:")], ["T73c"]),
    ("X21 CE-B3 바깥 반환 cwd 대조 끔", [(RUN, '"argv": me[:-1] + ["precheck"], "cwd": str(plan["repo"]),', '"argv": me[:-1] + ["precheck"],')], ["T73d"]),
    ("X22 CE-B3 바깥 반환의 시작 스크립트 sha 대조 끔", [(RUN, '            "runner_sha256_at_launch": sha_file(launched) if os.path.isfile(launched) else None,\n', "")], ["T73e"]),
    ("X23 CE-B3 바깥 반환의 하네스 sha 대조 끔", [(RUN, '            "harness_sha256": info["identity"]["harness_sha256"],\n', "")], ["R-B3e"]),
    ("X24 CE-B3 바깥 반환 argv 대조 끔", [(RUN, '"rc": 0, "argv": me[:-1] + ["precheck"], ', '"rc": 0, ')], ["R-B3h"]),
    ("X25 CE-B3 precheck 의 요청 · 승인 identity 대조 끔", [(RUN, '    if not strict_same(out.get("identity"), info["identity"]):', "    if False:")], ["R-B3f"]),
    ("X26 CE-B3 사본이 대조한 바이트가 아니라 경로를 다시 읽음", [(RUN, '        run.write("E", f"00_precheck_before_t0/{n}", data[n])',
                                                   '        run.write("E", f"00_precheck_before_t0/{n}", (plan["outer"] / "precheck" / n).read_bytes())')], ["R-B3i"]),
    # CE-B4 해시 없는 등록 줄
    ("X27 CE-B4 S9e 를 부르지 않음", [(RUN, "                hashless_rows(run)                               # S9e", "                pass                               # S9e")], ["T71", *B4_ALL]),
    ("X28 CE-B4 과학 영역 (site-packages) 을 건너뜀", [(RUN, '    for label, rel in plan["install_areas"].items():',
                                               '    for label, rel in [x for x in plan["install_areas"].items() if x[0] != "science"]:')],
     ["T71", "R-B4a", "R-B4b", "R-B4c", "R-B4d", "R-B4f", "R-B4g", "R-B4h", "R-B4i"]),
    ("X29 CE-B4 시험 도구 영역 (pytest_t) 을 건너뜀", [(RUN, '    for label, rel in plan["install_areas"].items():',
                                                '    for label, rel in [x for x in plan["install_areas"].items() if x[0] != "test_tools"]:')], ["T71", "R-B4e"]),
    ("X30 CE-B4 운영 고정값: install_areas 에서 시험 도구 영역을 뺌", [(RUN, '"install_areas": {"science": "venv/lib/python3.11/site-packages", "test_tools": "pytest_t"},',
                                                       '"install_areas": {"science": "venv/lib/python3.11/site-packages"},')], ["T27", "T71", "R-B4e"]),
    ("X31 CE-B4 RECORD 자기 줄 (….dist-info/RECORD) 을 건너뜀", [(RUN, "                    if row[1]:\n                        continue",
                                                       "                    if row[1] or row[0].endswith(\".dist-info/RECORD\"):\n                        continue")], ["T71", "R-B4i"]),
    ("X32 CE-B4 링크 아닌 일반 파일 대신 '있기만 하면' (lexists)", [(RUN, '        if stat.S_ISLNK(st.st_mode):\n            return "이 링크 (링크 아닌 일반 파일이어야 한다 · 같은 바이트여도)"\n'
                                                          '        if stat.S_ISDIR(st.st_mode):\n            return "이 폴더 (일반 파일 아님)"\n'
                                                          '        if not stat.S_ISREG(st.st_mode):\n            return f"이 일반 파일 아님 (mode {oct(st.st_mode)})"\n        return None',
                                                          "        return None")], ["R-B4a", "R-B4b", "R-B4c", "R-B4e"]),
    ("X33 CE-B4 RECORD 를 링크 따라 읽음 (O_NOFOLLOW 뺌)", [(RUN, '                    fd = os.open("RECORD", READ_FLAGS, dir_fd=dfd)', '                    fd = os.open("RECORD", os.O_RDONLY, dir_fd=dfd)')], ["R-B4f"]),
    ("X34 CE-B4 '..' · 절대 경로 줄 확인 끔", [(RUN, '    if rel.startswith("/") or any(x in ("", ".", "..") for x in parts):\n        return "이 영역 밖', '    if False:\n        return "이 영역 밖')], ["R-B4g"]),
    ("X35 CE-B4 중간 경로를 링크 따라 엶", [(RUN, "            try:\n                fd = os.open(comp, DIR_FLAGS, dir_fd=fd)\n            except FileNotFoundError:",
                                        "            try:\n                fd = os.open(comp, os.O_RDONLY | os.O_DIRECTORY, dir_fd=fd)\n            except FileNotFoundError:")], ["R-B4h"]),
    # CE-B5 S10 시각 · 커밋 범위
    ("X36 CE-B5 남은 시간을 commit_e2 시작에 한 번만 잼 (git 단계마다 다시 재지 않음)", [(RUN, "    def guard(name: str, need: float | None) -> None:\n        left = min(run.group_left(), run.total_left())",
                                                                     "    left0 = min(run.group_left(), run.total_left())\n\n    def guard(name: str, need: float | None) -> None:\n        left = left0")], ["R-B5a", "T75a"]),
    ("X37 CE-B5 격리 index 끔 (실제 index 에 read-tree · add · write-tree) — v4 자리 옮김: Run.git 의 index= (GIT_INDEX_FILE 을 더하지 않음 · T91b 도)",
     [(RUN, '            env["GIT_INDEX_FILE"] = str(index)', "            pass")], ["R-B5b", "T91b"]),
    ("X38 CE-B5 update-ref 의 기대 HEAD 대조 (CAS) 뺌 — v4 자리 옮김: 날 update-ref 호출 (바이트 · 고정 timeout) · v5 자리 옮김: 뒤에 user=True 가 붙은 줄",
     [(RUN, "branch, new, bhead, text=False, timeout=t_ur,", "branch, new, text=False, timeout=t_ur,")], ["R-B5c"]),
    ("X39 CE-B5 게시 뒤 HEAD = 새 커밋 확인 끔 — v4 자리 옮김: 같은 읽기의 HEAD · HEAD 의 가지 판정 (게시됨인데 HEAD 가 움직였거나 가지가 바뀜 → reset 0) · "
     "2 차 자리 옮김: 조건에 작업트리 (wt_moved) 가 붙은 줄",
     [(RUN, "    if hv != new or hs != branch or wt_moved:", "    if False:")], ["R4-B1c", "T105"]),
    ("X40 CE-B5 서명 설정 짝 끔 (commit.gpgsign true 여도 -S 없음)", [(RUN, '    sign = ["-S"] if gs.returncode == 0 and gs.stdout.strip() == "true" else []', "    sign = []")], ["T9c"]),
    ("X41 CE-B5 commit-tree 대신 git commit (훅이 돈다 · v2 꼴) — v4 자리 옮김: 묶은 HEAD · index= · v5 자리 옮김: user=True (훅 경로 고정도 함께 끔 — 고정 인자가 "
     "먼저 막아서 이 변이만으로는 훅이 돌지 않는다)",
     [(RUN, '    new = step("commit-tree", "commit-tree", tree, "-p", bhead, *sign, "-F", "-", input=body, user=True).stdout.strip()',
       '    step("commit-tree", "commit", "-q", *sign, "-F", "-", input=body, index=index, user=True)\n    new = run.git("rev-parse", "HEAD").stdout.strip()'),
      (RUN, '"-c", "core.hooksPath=/dev/null", ', "")], ["T26c", "T120b"]),
    ("X42 CE-B5 게시 뒤 실제 index 의 E2 경로를 맞추지 않음 (reset 뺌) — v4 자리 옮김: text=False (관측이 E2 차이로 잡는다 · T81b 도)",
     [(RUN, '        step("reset", "reset", "-q", new, "--", E_rel, post=True, text=False)', "        pass")],
     ["R-B5b", "T75b", "T76a", "T76b", "T77a", "T77b", "T78", "T79a", "T79b", "T81b"]),
    ("X43 CE-IF1 보호 경로 git diff --name-only 의 rc 확인 끔", [(RUN, '        changed = need("diff", "--name-only", rc, "HEAD", "--", *plan["guarded"], *plan["protected_trees"],\n'
                                                       '                       what="diff --name-only (요청 커밋 → HEAD · 보호 경로)")',
                                                       '        changed = run.git("diff", "--name-only", rc, "HEAD", "--", *plan["guarded"], *plan["protected_trees"]).stdout')], ["R-IF1a"]),
    ("X44 CE-IF1 전체 git status rc 확인 끔 (precheck · S0)", [(RUN, '    porcelain = need("status", "--porcelain=v1", "--untracked-files=all", what="status (전체 작업트리)")',
                                                    '    porcelain = run.git("status", "--porcelain=v1", "--untracked-files=all").stdout')], ["R-IF1b"]),
    ("X45 CE-IF1 전체 git status rc 확인 끔 (S10)", [(RUN, '        porcelain_end = run.git_ok("status", "--porcelain=v1", "--untracked-files=all", what="status (전체 작업트리)")',
                                               '        porcelain_end = run.git("status", "--porcelain=v1", "--untracked-files=all").stdout')], ["R-IF1c", "R-N2d"]),
    ("X46 CE-IF1 dpkg-query rc 확인 끔 (출력만)", [(RUN, 'if deb[k]["rc"] != 0 or deb[k]["stdout"] != w]', 'if deb[k]["stdout"] != w]')], ["R-IF1d"]),
    ("X47 CE-IF1 dpkg -V rc 확인 끔 (출력만)", [(RUN, '    if dv.returncode != 0 or dv.stdout != plan["dpkg_verify"]["stdout"]:', '    if dv.stdout != plan["dpkg_verify"]["stdout"]:')], ["R-IF1e"]),
    ("X48 CE-IF1 du rc 확인 끔 (출력 꼴만) — v4 자리 옮김: 들여쓰기 (필수 경로 확인 뒤의 고리)", [(RUN, "            if out.returncode != 0 or not m:", "            if not m:")], ["R-IF1f"]),
    ("X49 CE-IF1 승인 sha 대조의 git show 를 날 subprocess 로 (Run.git 밖 · --no-optional-locks 없음)",
     [(RUN, '            g = run.git("show", f"HEAD:{rel}", text=False)', '            g = subprocess.run(["git", "-C", str(plan["repo"]), "show", f"HEAD:{rel}"], capture_output=True)')], ["R-IF1g"]),
    # CE-IF2 시각 · 남은 자손
    ("X50 CE-IF2 하네스: 시각 원점을 실행기 시작 직전으로 다시 잡음 (준비 시간이 상한에서 안 빠짐)",
     [(HAR, "        share = limit - (time.monotonic() - t_start)          # CE-IF2", "        t_start = time.monotonic()\n        share = limit - (time.monotonic() - t_start)          # CE-IF2")], ["R-IF2a"]),
    ("X51 CE-IF2 하네스: 실행기 대기를 상한 전체로 (남은 몫을 다시 재지 않음)", [(HAR, "                p.wait(timeout=max(0.0, limit - (time.monotonic() - t_start)))", "                p.wait(timeout=limit)")],
     ["R-IF2a"]),
    ("X52 CE-IF2 하네스: 남은 자손을 첫 표본 (found) 으로만 판정 (모든 표본 모음 끔)", [(HAR, '        leftover = exited_alone and bool(sw and sw["seen"])', '        leftover = exited_alone and bool(sw and sw["found"])')],
     ["R-IF2b"]),
    ("X53 CE-IF2 실행기: 자식 대기 몫을 Popen 전에 잼", [(RUN, '        t = time.monotonic()\n        fo = self.open_new("E", f"{sid}.stdout.log")',
                                                '        t = time.monotonic()\n        _pre = min(self.group_left(), self.total_left())\n        fo = self.open_new("E", f"{sid}.stdout.log")'),
                                               (RUN, "        timeout = min(self.group_left(), self.total_left())   # CE-IF2", "        timeout = _pre   # CE-IF2")], ["R-IF2c"]),
    # CE-N1 ② ③
    ("X54 agy CE-N1 ② 하네스: 폴더 만들기 OSError 를 잡지 않음 (traceback)", [(HAR, "        except OSError as exc:                                # agy CE-N1 ②",
                                                                  "        except ZeroDivisionError as exc:                                # agy CE-N1 ②")], ["R-N1b", "R-B2i"]),
    ("X55 agy CE-N1 ③ RECORD 밖 수를 != 0 으로 (False · 0.0 통과)", [(RUN, "        if not (type(k) is int and k == 0):", "        if k != 0:")], ["R-N1c"]),
    # 운영 고정값 (이 세대에서 더한 것)
    ("X56 고정값: guarded 에서 앞 세대 근거 폴더 (_20261215) 를 뺌", [(RUN, '"bms-balancing/evidence/reil_c4_env_rebuild_selftest_20261215",', "")], ["T27"]),
    ("X57 고정값: 보호 파일에서 재구축 요청서 v2 를 뺌", [(RUN, '            "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v2_20261215.md": "5ac9a109141053bfcaa6fc480edce322328d6f030cfba6592a58e0119d894640",', "")],
     ["T27"]),
    ("X58 고정값: 보호 파일에서 재구축 요청서 v1 을 뺌", [(RUN, '            "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v1_20261215.md": "eff01804d9f069e62e3e5e476f47e45bceb1e0439efb8b39ade548cd3a477de7",', "")],
     ["T27"]),
    # 자체 검토 (2026-12-16 · 고친 판 개발 중) — 게시 뒤 index 맞춤
    ("X59 자체 검토: 게시 (update-ref) 앞 몫을 10 s 에서 5 s 로 (게시 뒤 두 단계 몫 예약 끔) — v4 자리 옮김: guard(\"update-ref\", 10.0)",
     [(RUN, '    guard("update-ref", 10.0)', '    guard("update-ref", 5.0)')], ["T75a"]),
    ("X60 자체 검토: 게시 뒤 실제 index 맞춤 (reset) 을 게시 전 단계처럼 (5 s 규칙 · 소유 대조 · timeout = Run.left()) — v4 자리 옮김: text=False",
     [(RUN, '        step("reset", "reset", "-q", new, "--", E_rel, post=True, text=False)', '        step("reset", "reset", "-q", new, "--", E_rel, text=False)')],
     ["T75b", "T76a", "T76b", "T77a", "T77b", "T78"]),
    ("X61 자체 검토: 게시 뒤 HEAD 확인을 게시 전 단계처럼 (5 s 규칙 · 소유 대조) — v4 자리 옮김: HEAD 확인이 게시 뒤 읽기 하나에 들어감 → 그 읽기 앞에 guard",
     [(RUN, "    post = read_refs(run, branch, t_post)", '    guard("게시 뒤 읽기 (변이)", 5.0)\n    post = read_refs(run, branch, t_post)')], ["T75b", "T76a", "T76b", "T78"]),
    ("X62 S10-P2 게시 뒤 git (reset · rev-parse HEAD) 의 timeout 을 Run.left() 로 되돌림 (앞 판 · 최소 1 s)",
     [(RUN, '            kw["timeout"] = t_post', '            kw["timeout"] = run.left()')], ["T76a", "T76b", "T77a", "T77b"]),
    ("X63 S10-P2 관측 diff --cached 의 timeout 을 Run.left() 로 — v4 자리 옮김: 바이트 관측 (늘 관측 · 기대 T76a) · 2 차 자리 옮김: --no-renames 가 붙은 관측",
     [(RUN, '        obs = run.git("diff", "--cached", "--name-only", "--no-renames", "-z", text=False, timeout=t_post)',
       '        obs = run.git("diff", "--cached", "--name-only", "--no-renames", "-z", text=False)')],
     ["T76a"]),
    ("X64 S10-P2 게시 뒤 가지 읽기의 timeout 을 Run.left() 로 — v4 자리 옮김: 게시 뒤 읽기 하나 (read_refs · 가지 · HEAD · HEAD 의 가지)",
     [(RUN, "    post = read_refs(run, branch, t_post)", "    post = read_refs(run, branch)")], ["T76a", "T77a", "T77b", "T77d"]),
    ("X65 S10-P2 고정값: post_publish_timeout_s 15 → 30 (하네스 여유 60 s 의 3 × T + 10 · 2 × T + 10 을 넘음)",
     [(RUN, '        "post_publish_timeout_s": 15.0,   # S10-P2', '        "post_publish_timeout_s": 30.0,   # S10-P2')], ["T27c", "T76a", "T77a", "T77b", "T77d"]),
    ("X66 S10-P2b 게시 여부를 가지 값으로 정하지 않음 (update-ref 가 성공을 알리지 않으면 늘 '게시 0' — 앞 판) — v4 자리 옮김: 세 갈래 판정 줄 · 2 차 자리 "
     "옮김: 다른 저장소 (store_moved → 미상) 뒤의 세 갈래 토막",
     [(RUN, '("게시됨" if bv == new else ("게시 0" if bv == bhead and not ur_ok else "미상"))', '("게시됨" if ur_ok else "게시 0")')],
     ["T77a", "T77b", "T77c", "T77d", "T77e", "T83"]),
    ("X67 S10-P2b 가지 값이 기대 HEAD 도 새 커밋도 아니어도 게시됨으로 (reset 함) — v4 자리 옮김: 세 갈래 판정 줄 (미상 → 게시됨) · 2 차 자리 옮김: 세 갈래 토막",
     [(RUN, '("게시됨" if bv == new else ("게시 0" if bv == bhead and not ur_ok else "미상"))', '("게시 0" if bv == bhead and not ur_ok else "게시됨")')],
     ["R-B5c", "T77c", "T77d", "T77e", "T104"]),
    ("X68 S10-P2b 게시됐지만 update-ref 가 성공을 알리지 않은 길의 첫 원인 (맞춤 · 관측 뒤 · fail-closed) 끔 — v4 자리 옮김",
     [(RUN, "    if not ur_ok:                                                      # 게시됨 · 맞춤 끝 · 관측 끝",
       "    if False:                                                      # 게시됨 · 맞춤 끝 · 관측 끝")], ["T77a", "T77b", "T101"]),
    ("X69 S10-P2b 게시 판정 근거 (publish_check) 를 11_after_commit 에 남기지 않음 — v4 자리 옮김", [(RUN, '    c["publish_check"] = {"update_ref": ur_txt,', '    _pc = {"update_ref": ur_txt,')],
     ["T77a", "T77b", "T77c", "T77d", "T81b", "T83"]),
    ("X70 S10-P3 게시 뒤 git 앞에서도 소유 정체를 봄 (정체를 잃으면 실제 index 맞춤 0)",
     [(RUN, '            kw["timeout"] = t_post', '            run.require_owned(f"S10 git {name} 앞 (게시 뒤 · 변이)")\n            kw["timeout"] = t_post')], ["T78"]),
    ("X71 S10-P3 rc 3 의 stderr 를 앞 판 꼴로 (게시 여부 · sha · 맞춤 여부 없음 · '커밋 없이')",
     [(RUN, "        print(rc3_message(run, exc), file=sys.stderr)", '        print(f"소유한 폴더의 정체가 바뀌었다 — 더 쓰지 않고 S10 · 커밋 없이 멈춘다 (rc 3): {exc}", file=sys.stderr)')], ["T78", "T77e"]),
    ("X72 S10-P3 게시한 sha 를 Run.published 에 두지 않음", [(RUN, '    run.published = {"state": "게시됨", "sha": new, "branch": branch}', "    pass")], ["T78"]),
    ("X73 S10-P3 · P4 실제 index 맞춤 명령의 성공을 Run · 기록에 두지 않음 — v5 자리 옮김: Run.index_reset · commit.real_index_reset",
     [(RUN, '    run.index_reset = c["real_index_reset"] = True ', "    pass ")], ["T78", "T81b", "R5-IF1c"]),
    ("X74 S10-P4 게시 뒤 맞춤 실패의 첫 원인에서 손 맞춤 안내를 뺌 — v4 자리 옮김: 안내 문구 ('HEAD = 그 커밋 · 가지를 확인한 뒤')",
     [(RUN, ' 에 게시됐다 · 손으로 (HEAD = 그 커밋 · 가지를 확인한 뒤): git reset -q HEAD -- "\n               f"{E_rel} (실제 index', ' 에 게시됐다 "\n               f"(실제 index')],
     ["T79a", "T79b", "T79c"]),
    ("X75 S10-P4 게시 뒤 맞춤 실패를 stderr 에 적지 않음 (첫 원인에만)", [(RUN, "        print(msg, file=sys.stderr, flush=True)\n", "")], ["T79a", "T79b"]),
    ("X76 S10-P4 게시 뒤 맞춤의 끊김 (timeout) 을 안내 없이 올림 (CmdFailed 만 잡음)",
     [(RUN, "    except Exception as exc:                                           # S10-P4", "    except CmdFailed as exc:                                           # S10-P4")], ["T79b"]),
    ("X77 PC-1 precheck 의 대조 중 예외를 통제된 거부로 바꾸지 않음 (traceback · rc 1 — 앞 판)",
     [(RUN, "        except Exception as exc:                     # PC-1", "        except ZeroDivisionError as exc:                     # PC-1")], ["T80a"]),
    ("X78 PC-1 run 의 rc 2 줄에서 원인을 뺌", [(RUN, " · 원인: {why}\",", "\",")], ["T80b"]),
    # 3 차 (주 세션 결정 · 2026-12-16) — D-a · D-c
    ("X80 3 차 D-c 게시 뒤 읽기의 OSError (예외) 를 잡지 않음 (빠져나감 · publish_check 없음) — v4 자리 옮김: read_refs 의 except",
     [(RUN, "    except Exception as exc:                                           # OSError 등 — 못 읽음", "    except ZeroDivisionError as exc:                                           # OSError 등 — 못 읽음")],
     ["T77d", "T94"]),
    ("X81 3 차 D-c 미상 길에서 Run.published 를 두지 않음 — v4 자리 옮김: update-ref 를 부르기 바로 앞의 미상 (그 뒤 미상 줄의 branch_value 는 F48)",
     [(RUN, '    run.published = {"state": "미상", "sha": new, "branch": branch}       # v4 · CF-IF3', "    pass       # v4 · CF-IF3")], ["T88"]),
    # ── v4 판 (2026-12-21 · 원장 §193 · §194 Z1–Z5) — 새 장치마다 하나 이상 (F) ──
    # CF-B1 묶음 (identity · S0 · S10 시작 · 게시 직전 · 묶은 가지 · 게시 뒤 · 관측)
    ("F01 CF-B1 identity 에서 작업트리 넷을 뺌 (precheck ↔ S0 대조 · 기록에 없음)",
     [(RUN, '"worktree": worktree, "branch": branch, "head": head if head_ok else None}', '"branch": branch, "head": head if head_ok else None}')], ["T81a"]),
    ("F02 CF-B1 S0 의 identity 대조가 가지를 보지 않음 (precheck 뒤 가지 전환을 S0 가 못 봄 · S0 의 지금 가지로 묶음)",
     [(RUN, '    if not strict_same(out.get("identity"), info["identity"]):',
       '    if not strict_same({k: v for k, v in (out.get("identity") or {}).items() if k != "branch"}, {k: v for k, v in info["identity"].items() if k != "branch"}):')],
     ["T118"]),                                     # v4 판 3 차: R4-B1d 는 MS-4 에 가려짐 (S0 의 MS-4 가 먼저 거부) → 시험 빈틈 T118
    ("F03 CF-B1 S0 의 identity 대조가 HEAD 를 보지 않음 (precheck 뒤 HEAD 이동을 S0 가 못 봄 · S0 의 지금 HEAD 로 묶음)",
     [(RUN, '    if not strict_same(out.get("identity"), info["identity"]):',
       '    if not strict_same({k: v for k, v in (out.get("identity") or {}).items() if k != "head"}, {k: v for k, v in info["identity"].items() if k != "head"}):')],
     ["R4-B1e"]),
    ("F04 CF-B1 HEAD 가 40 자 sha 인지 확인 끔 (묶을 HEAD 의 꼴)", [(RUN, "    if not head_ok:", "    if False:")], ["T90"]),
    ("F05 CF-B1 · B2 git 실제 대상 대조의 문제를 올리지 않음", [(RUN, "    if wtp:\n        P.append(wtp)", "    if False:\n        P.append(wtp)")], ["R4-B2d", "R4-B2e"]),
    ("F06 CF-B1 · B2 git 실제 대상 대조가 toplevel 만 봄 (git 폴더 · 공통 폴더 · index 를 보지 않음)",
     [(RUN, "    if got != want or real != str(repo):", '    if got["toplevel"] != want["toplevel"] or real != str(repo):')], ["R4-B2e", "T92"]),
    ("F07 CF-B1 묶을 가지 (refs/heads/) 문제를 올리지 않음 (떨어진 HEAD 통과)", [(RUN, "    if brp:\n        P.append(brp)", "    if False:\n        P.append(brp)")], ["T89"]),
    ("F08 CF-B1 묶을 가지가 refs/heads/ 아니어도 받음 (refs/… 아무것)",
     [(RUN, 're.fullmatch(r"refs/heads/[^\\x00-\\x20\\x7f]+\\n", out)', 're.fullmatch(r"refs/[^\\x00-\\x20\\x7f]+\\n", out)')], ["T93"]),
    ("F09 CF-B1 S10 시작 HEAD = 묶은 HEAD 대조 끔 (게시 직전 확인만 남음)", [(RUN, "    if head_before != bhead:", "    if False:")], ["R4-B1b"]),
    ("F10 CF-B1 게시 직전 확인 끔 (update-ref 바로 앞 읽기의 판정) — 2 차 자리 옮김: 다른 칸 목록 (differs) 의 판정 줄",
     [(RUN, "    if differs:\n", "    if False:\n")],
     ["R4-B1a", "T82"]),
    ("F11 CF-B1 게시 직전 확인이 HEAD 의 가지 (symbolic) 를 보지 않음 — 2 차 자리 옮김: 다른 칸 목록에서 'HEAD 의 가지' 칸을 뺌",
     [(RUN, '("HEAD 의 가지", pre["head_symbolic"], branch)) if got != want]', ") if got != want]")], ["R4-B1a"]),
    ("F12 CF-B1 update-ref 를 묶은 가지가 아니라 HEAD 에 (HEAD 가 가리키는 가지가 움직임)",
     [(RUN, "branch, new, bhead, text=False, timeout=t_ur,", '"HEAD", new, bhead, text=False, timeout=t_ur,')], ["T105"]),
    ("F13 CF-B1 관측 끔 (게시 뒤 기본 index 를 읽지 않고 빈 결과로) — 2 차 자리 옮김: --no-renames 가 붙은 관측",
     [(RUN, '        obs = run.git("diff", "--cached", "--name-only", "--no-renames", "-z", text=False, timeout=t_post)', '        obs = subprocess.CompletedProcess([], 0, b"", b"")')],
     ["T84", "T85", "T86"]),
    ("F14 CF-B1 관측: 맞춤 뒤 E2 아래 스테이지를 정상으로", [(RUN, "    if e2_left:", "    if False:")], ["T85"]),
    ("F15 CF-B1 관측 실패를 정상으로", [(RUN, '    if why is not None:\n        c["real_index_staged_after"] = None', '    if False:\n        c["real_index_staged_after"] = None')], ["T84"]),
    ("F16 CF-B1 관측: 남의 스테이지도 실패로 (E2 밖도 E2 차이로 셈)",
     [(RUN, '    e2_left = sorted(x.decode("utf-8", "replace") for x in paths if x == E_b or x.startswith(E_b + b"/"))',
       '    e2_left = sorted(x.decode("utf-8", "replace") for x in paths)')], ["T86"]),
    # CF-B2 git 재지정 env
    ("F17 CF-B2 · CG-B1 하네스: 모르는 git env 거부 끔 — v5 자리 옮김", [(HAR, "    if bad:                                                   # v4 CF-B2",
                                            "    if False:                                                   # v4 CF-B2")], ["R4-B2a", "R4-B2b", "R5-B1a", "T103b"]),
    ("F18 CF-B2 · CG-B1 실행기: 모르는 git env 거부 끔 — v5 자리 옮김", [(RUN, "    if bad:                                          # v4 CF-B2",
                                             "    if False:                                          # v4 CF-B2")], ["R4-B2c", "T103a", "R5-B1b"]),
    ("F19 CF-B2 · CG-B1 실행기: 계획의 자식 env (plan environ) 를 보지 않음 — v5 자리 옮김",
     [(RUN, '    bad = sorted(set(foreign_git_env(os.environ)) | set(foreign_git_env(plan.get("environ") or {})))', "    bad = foreign_git_env(os.environ)")],
     ["T103a"]),
    ("F20 CF-B2 · CG-B1 Run.git 이 물려받은 GIT_* 를 빼지 않음 (프로세스 env 그대로) — v5 자리 옮김",
     [(RUN, '        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}', "        env = dict(os.environ)")], ["T91a", "T120b"]),
    # CF-IF2 하네스 종료 시각 · 손 확인 안내
    ("F23 CF-IF2 하네스가 종료 시각 env 를 넘기지 않음 (실행기는 하네스 밖으로 보고 거부)", [(HAR, "        env = {**os.environ, DEADLINE_ENV: repr(deadline)} ", "        env = dict(os.environ) ")], ["T81a", "T81b", "T29b"]),
    ("F24 CF-IF2 하네스 종료 시각을 실행기 시작 때 다시 잼 (t_start 아님 · 준비 시간이 빠지지 않음)",
     [(HAR, "        deadline = t_start + limit ", "        deadline = time.monotonic() + limit ")], ["T29b"]),
    ("F25 CF-IF2 실행기: 하네스 종료 시각 문제를 올리지 않음", [(RUN, "    if dlp:\n        P.append(dlp)", "    if False:\n        P.append(dlp)")], ["R4-IF2b"]),
    ("F26 CF-IF2 종료 시각의 유한 수 확인 끔 (nan 통과)", [(RUN, "    if not math.isfinite(v):", "    if False:")], ["R4-IF2b"]),
    ("F27 CF-IF2 종료 시각이 이미 지났는지 확인 끔", [(RUN, '    if left <= 0:\n        return None, f"하네스 종료 시각 env', '    if False:\n        return None, f"하네스 종료 시각 env')], ["R4-IF2b"]),
    ("F28 CF-IF2 종료 시각이 하네스 상한보다 먼지 확인 끔", [(RUN, "    if left > lim:", "    if False:")], ["R4-IF2b"]),
    ("F29 CF-IF2 게시 앞 하네스 몫 대조 끔 (기대 + T81b — deadline_check 기록이 없다 · dev10 의 덤 · 결정적)", [(RUN, "    deadline_guard()\n", "    pass\n")],
     ["R4-IF2a", "T100", "T81b"]),
    ("F30 CF-IF2 게시 앞 하네스 몫에서 du · 쓰기 몫을 뺌 (update-ref + 3 × 게시 뒤만)",
     [(RUN, '        need = t_ur + 3 * t_post + plan["du_reserve_s"] + plan["write_reserve_s"]', "        need = t_ur + 3 * t_post")], ["T100", "T81b"]),
    ("F31 CF-IF2 du 의 timeout 을 하네스 종료 시각으로 묶지 않음 (자기 남은 몫만 · v3 꼴)",
     [(RUN, '            t = min(max(1.0, min(60.0, self.left())), self.deadline - self.plan["write_reserve_s"] - time.monotonic())',
       "            t = max(1.0, min(60.0, self.left()))")], ["R4-IF2d", "T95c", "T95b"]),       # + T95b (t > 0 이라 du 를 부름 · dev10 의 덤 · 결정적)
    ("F32 CF-IF2 du: 남은 시간이 없어도 부름 (t ≤ 0 확인 끔)", [(RUN, "            if t <= 0:\n", "            if False:\n")], ["T95b"]),
    ("F33 CF-IF2 du: 하네스 종료 시각을 몰라도 부름", [(RUN, "        if self.deadline is None:\n", "        if False:\n")], ["T95a"]),
    ("F34 CF-IF2 하네스: 손 확인 안내 (manual_check) 를 남기지 않음",
     [(HAR, '        rec["manual_check"] = MANUAL_CHECK if abnormal else None', '        rec["manual_check"] = None')], ["R4-IF2c", "T97a", "T97b", "T97c"]),
    ("F35 CF-IF2 하네스: 손 확인 안내를 stderr 에 적지 않음", [(HAR, "        if abnormal:                                          # v5 · CG-IF1", "        if False:                                          # v5 · CG-IF1")],
     ["R4-IF2c", "T97a", "T97b", "T97c", "T122a", "T122e"]),
    ("F36 CF-IF2 하네스: precheck 에도 손 확인 안내", [(HAR, '        abnormal = mode == "run" and p is not None and', "        abnormal = p is not None and")], ["T97d"]),
    ("F37 CF-IF2 · CG-IF1 하네스: 상한 · 정리 실패 · 남은 자손만 비정상으로 봄 (신호로 죽은 실행기 · 실행기 rc 1 · 3 에 안내 없음 — v5 자리 옮김: rc 0 · 2 밖의 모든 끝)",
     [(HAR, "(rc not in (0, 2) or bool(missing))", "(rc in (124, 125, 126) or bool(missing))")], ["T97b", "T122e"]),
    # CF-IF3 게시 결과 미상 · 바이트 · rc 3 줄
    ("F38 CF-IF3 update-ref 의 timeout 을 Run.left() 로 (고정 10 s 아님 · 기대 T76a 만 — T76b 는 update-ref 가 바로 끝나 같은 결과 · dev08)",
     [(RUN, "branch, new, bhead, text=False, timeout=t_ur,", "branch, new, bhead, text=False,")], ["T76a"]),
    ("F39 CF-IF3 update-ref 를 text 로 받음 (바이트 아님 · 해석 못 하는 stderr 에 예외 → 단계 rc 를 잃음 · 기대 T101 만 — R4-IF3a 는 예외도 잡는 가지 (F40 의 자리) 가 같은 게시됨으로 · dev08)",
     [(RUN, "branch, new, bhead, text=False, timeout=t_ur,", "branch, new, bhead, timeout=t_ur,")], ["T101"]),
    ("F40 CF-IF3 update-ref 를 부르지 못한 예외를 잡지 않음 (빠져나감 · 게시 뒤 읽기 없음)",
     [(RUN, "    except Exception as exc:                                           # 부르지 못함 등",
       "    except ZeroDivisionError as exc:                                           # 부르지 못함 등")], ["T106"]),
    ("F41 CF-IF3 update-ref 의 끊김 (TimeoutExpired) 을 따로 적지 않음 (일반 예외 가지로)",
     [(RUN, '    except subprocess.TimeoutExpired:\n        ur_detail = f"timeout ({t_ur:g} s 고정) — 끊음"', '    except ZeroDivisionError:\n        ur_detail = f"timeout ({t_ur:g} s 고정) — 끊음"')],
     ["T77b"]),
    ("F42 CF-IF3 update-ref 앞 commit 기록의 new_commit 을 null 이 아니라 거짓으로 (정해지기 전에 게시 0 처럼)",
     [(RUN, '    c.update({"publish_state": "미상", "new_commit": None})', '    c.update({"publish_state": "미상", "new_commit": False})')], ["T83", "T88"]),
    ("F43 CF-IF3 update-ref 가 성공 (rc 0) 인데 가지 = 기대 HEAD 를 게시 0 으로 (미상 아님)",
     [(RUN, '("게시 0" if bv == bhead and not ur_ok else "미상")', '("게시 0" if bv == bhead else "미상")')], ["T83"]),
    ("F44 CF-IF3 SHA40 이 대문자 hex 도 받음", [(RUN, 'SHA40 = re.compile(rb"[0-9a-f]{40}")', 'SHA40 = re.compile(rb"[0-9a-fA-F]{40}")')], ["T94", "T27d"]),
    ("F45 CF-IF3 읽기의 셋째 줄 (HEAD 의 가지) 꼴 확인 끔 — 2 차 자리 옮김: 일곱 줄 읽기의 일곱째 줄",
     [(RUN, ' and re.fullmatch(r"refs/[^\\x00-\\x20\\x7f]+|HEAD", parts[6].decode("utf-8")) is not None)', ")")], ["T94"]),
    ("F46 CF-IF3 rc 3 줄: 게시 0 을 '게시 전' 으로 적음", [(RUN, "    if pub is None:\n", '    if pub is None or pub["state"] == "게시 0":\n')], ["T87"]),
    ("F47 CF-IF3 rc 3 줄: 미상을 '게시 전' 으로 적음", [(RUN, "    if pub is None:\n", '    if pub is None or pub["state"] == "미상":\n')], ["T77e", "T104"]),
    ("F48 CF-IF3 미상 길의 Run.published 에 읽은 가지 값을 두지 않음 (rc 3 줄에 가지 값 없음) — 2 차 자리 옮김: 다른 저장소면 None 인 꼴",
     [(RUN, '        run.published = {"state": "미상", "sha": new, "branch": branch, "branch_value": None if store_moved else bv}', "        pass")], ["T104"]),
    ("F49 CF-IF3 게시 뒤 reset 을 text 로 받음 (해석 못 하는 stderr 에 예외 · 단계 rc 없음)",
     [(RUN, '        step("reset", "reset", "-q", new, "--", E_rel, post=True, text=False)', '        step("reset", "reset", "-q", new, "--", E_rel, post=True)')], ["T79c"]),
    # CF-IF4 du 필수 경로
    ("F50 CF-IF4 du 의 필수 세 경로 확인 끔 (lstat 없이 du)",
     [(RUN, "        for p in need:\n            try:\n                st = os.lstat(p)", "        for p in ():\n            try:\n                st = os.lstat(p)")],
     ["R4-IF4a", "R4-IF4b", "T95d"]),
    ("F51 CF-IF4 du 필수 경로가 링크여도 받음 (S_ISDIR 확인 끔)",
     [(RUN, '            if not stat.S_ISDIR(st.st_mode):\n                raise CmdFailed(f"du 필수 경로', '            if False:\n                raise CmdFailed(f"du 필수 경로')], ["R4-IF4b", "T95d"]),
    ("F52 CF-IF4 R · E2 소유 전에도 du 표본", [(RUN, '        if not {"R", "E"} <= set(self.owned):', "        if False:")], ["T95a"]),
    ("F53 CF-IF4 마지막 du 를 못 재도 한도 안으로 (within 참)",
     [(RUN, '        after["disk"]["error"] = f"{type(exc).__name__}: {exc}"', '        after["disk"].update({"error": f"{type(exc).__name__}: {exc}", "within": True})')],
     ["R4-IF2d", "R4-IF4a", "R4-IF4b"]),       # + R4-IF4b (같은 within 참 · dev10 의 덤 · 결정적)
    # CF-N2 승인 블록 꼴
    ("F54 CF-N2 겹친 키를 받음 (마지막 값)", [(RUN, "    if dups:\n", "    if False:\n")], ["R4-N2a", "T96d"]),
    ("F55 CF-N2 모르는 최상위 칸을 받음", [(RUN, "    if extra:\n", "    if False:\n")], ["R4-N2b", "T96d"]),
    ("F56 CF-N2 request 의 path · sha256 밖 칸을 받음 (두 칸을 포함하기만 하면 됨)",
     [(RUN, '            if not isinstance(v, dict) or set(v) != {"path", "sha256"}:', '            if not isinstance(v, dict) or not {"path", "sha256"} <= set(v):')], ["R4-N2c"]),
    ("F57 CF-N2 공백뿐 user_text 를 받음", [(RUN, '        elif k == "user_text" and not v.strip():', "        elif False:")], ["R4-N2d", "T96c"]),
    ("F58 CF-N2 문자열 아닌 값을 받음 (형 확인 끔)", [(RUN, "        elif not isinstance(v, str):\n", "        elif False:\n")], ["R4-N2e", "T96c"]),
    ("F59 CF-N2 sha 칸이 대문자 hex 여도 받음", [(RUN, '        elif k in BLOCK_SHA_KEYS and not re.fullmatch(r"[0-9a-f]{64}", v):',
                                           '        elif k in BLOCK_SHA_KEYS and not re.fullmatch(r"[0-9a-fA-F]{64}", v):')], ["T96b"]),
    ("F60 CF-N2 request.sha256 의 hex 확인 끔", [(RUN, '            if isinstance(v["sha256"], str) and not re.fullmatch(r"[0-9a-f]{64}", v["sha256"]):', "            if False:")],
     ["T96b"]),
    ("F61 CF-N2 request_commit 이 대문자 hex 여도 받음", [(RUN, '        elif k == "request_commit" and not re.fullmatch(r"[0-9a-f]{40}", v):',
                                                  '        elif k == "request_commit" and not re.fullmatch(r"[0-9a-fA-F]{40}", v):')], ["T96b"]),
    ("F62 CF-N2 최상위 칸 목록에서 user_text 를 뺌 (모르는 칸 · 필수 칸 대조가 user_text 를 놓침)",
     [(RUN, 'BLOCK_KEYS = ("kind", "decision", "request", "request_commit", *BLOCK_SHA_KEYS, "user_text")',
       'BLOCK_KEYS = ("kind", "decision", "request", "request_commit", *BLOCK_SHA_KEYS)')], ["T27d"]),
    # 운영 고정값 (v4 에서 더하거나 바꾼 것) · TRAILER (2026-12-21 세션의 커밋 귀속 규칙 — 검토 발견 아님) · 하네스 기록
    ("F63 고정값: guarded 에서 v4 근거 폴더 (_v4_20261221) 를 뺌 — v5 자리 옮김 (이제 끝 항목이 아니다)",
     [(RUN, '                    "bms-balancing/evidence/reil_c4_env_rebuild_selftest_v4_20261221",    # v4 판 근거', "                    # v4 판 근거")], ["T27"]),
    ("F64 고정값: 보호 파일에서 재구축 요청서 v3 을 뺌",
     [(RUN, '            "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v3_20261216.md": "c4581723faca5cce6a5a3ff8df74126867c29d95f784e885966dae51d5f9b6c2",', "")], ["T27"]),
    ("F65 고정값: update_ref_timeout_s 10 → 20", [(RUN, '        "update_ref_timeout_s": 10.0,', '        "update_ref_timeout_s": 20.0,')], ["T27", "T27c"]),
    ("F66 고정값: du_reserve_s 3 → 0 (게시 앞 몫 ≠ 하네스 여유 60 s)", [(RUN, '        "du_reserve_s": 3.0,', '        "du_reserve_s": 0.0,')], ["T27", "T27c"]),
    ("F67 고정값: 실행기가 아는 하네스 run 상한 1860 → 1900 (하네스 production 과 다름)",
     [(RUN, '"harness_limits": {"precheck": 90.0, "run": 1860.0},', '"harness_limits": {"precheck": 90.0, "run": 1900.0},')], ["T27", "T27c"]),
    ("F68 TRAILER 첫 줄을 v3 의 것 (모델 이름) 으로 되돌림 — 2026-12-21 커밋 귀속 규칙 (검토 발견 아님)",
     [(RUN, 'TRAILER = ("Co-Authored-By: Claude Code <noreply@anthropic.com>\\n"', 'TRAILER = ("Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\\n"')],
     ["T27", "T81e"]),
    ("F69 S10 커밋 메시지에서 TRAILER 를 뺌", [(RUN, ' · 비밀값 검사 0 건\\n\\n{TRAILER}")', ' · 비밀값 검사 0 건\\n")')], ["T81e"]),
    ("F70 하네스 기록: env_names 를 넘긴 env 가 아니라 하네스 프로세스 env 로", [(HAR, '"env_names": sorted(env),', '"env_names": sorted(os.environ),')], ["T81c"]),
    ("F71 하네스 기록: 종료 시각 (deadline) 칸을 뺌",
     [(HAR, '                   "deadline": {"env": DEADLINE_ENV, "monotonic": deadline, "meaning": "하네스 시작 (t_start) + 상한 — 실행기가 게시 앞 몫 · du 를 이것으로 잰다"},\n', "")],
     ["T81c"]),
    # ── v4 판 2 차 (2026-12-21 · 주 세션 검토 MS-1 · MS-2 · MS-3 · 시험 빈틈 둘 — 검토 발견 아님 · Codex 지적 아님) (G) ──
    ("G01 MS-1 관측에서 --no-renames 를 뺌 (이름 바꿈 찾기 켜짐 · E2 삭제가 남의 같은 바이트 스테이지 뒤에 숨음)",
     [(RUN, '        obs = run.git("diff", "--cached", "--name-only", "--no-renames", "-z", text=False, timeout=t_post)',
       '        obs = run.git("diff", "--cached", "--name-only", "-z", text=False, timeout=t_post)')], ["T107"]),
    ("G02 MS-2 게시 직전 확인이 작업트리 (넷) 를 보지 않음 (가지 · HEAD · HEAD 의 가지만)",
     [(RUN, "        differs = ([f\"작업트리 ({' · '.join(wt_diff(pre['worktree'], bwt))})\"] if pre[\"worktree\"] != bwt else [])", "        differs = []")], ["T108"]),
    ("G03 MS-2 게시 뒤 작업트리 (toplevel · index 경로) 비교 끔 (게시됨 · HEAD · 가지 같으면 reset)",
     [(RUN, "    if hv != new or hs != branch or wt_moved:", "    if hv != new or hs != branch:")], ["T109"]),
    ("G04 MS-2 게시 뒤 읽기가 다른 git 저장소 (git 폴더 · 공통 폴더 ≠ 묶은 것) 여도 그 가지 값으로 판정 (미상 아님)",
     [(RUN, '    store_moved = post["read"] == "ok" and (wt["git_dir"], wt["common_dir"]) != (bwt.get("git_dir"), bwt.get("common_dir"))',
       "    store_moved = False")], ["T110"]),
    ("G05 MS-3 S10 이 예외로 끝날 때 게시 상태 줄을 내지 않음 (traceback 만 · 앞 판)",
     [(RUN, "        except Exception as exc:                     # v4 판 2 차 MS-3", "        except ZeroDivisionError as exc:                     # v4 판 2 차 MS-3")],
     ["T111", "T112"]),
    ("G06 시험 빈틈: 게시됨 · HEAD = 새 커밋인데 HEAD 의 가지 비교 끔 (다른 가지로 옮겨도 reset)",
     [(RUN, "    if hv != new or hs != branch or wt_moved:", "    if hv != new or wt_moved:")], ["T113"]),
    ("G07 시험 빈틈: 관측의 끊김 (TimeoutExpired) 을 빈 관측 (정상) 으로",
     [(RUN, '        why = f"timeout ({t_post:g} s 고정)"', '        obs = subprocess.CompletedProcess([], 0, b"", b"")')], ["T114"]),
    ("G08 MS-2 읽기의 경로 줄 (작업트리 넷) 을 utf-8 엄격히 읽지 않음 (errors=replace — 못 읽은 꼴을 ok 로)",
     [(RUN, '        wt = dict(zip(TARGET_KEYS, (x.decode("utf-8") for x in parts[:4]))) if ok else None',
       '        wt = dict(zip(TARGET_KEYS, (x.decode("utf-8", "replace") for x in parts[:4]))) if ok else None')], ["T94"]),
    ("G09 MS-2 게시 뒤 읽은 작업트리를 publish_check 에 남기지 않음",
     [(RUN, '"head_symbolic": hs, "worktree": wt, "read": post["read"],', '"head_symbolic": hs, "read": post["read"],')], ["T81b", "T109", "T110"]),
    # ── v4 판 3 차 (2026-12-21 · 주 세션 검토 MS-4 — 검토 발견 아님 · Codex 지적 아님) (G10–G16 · G13–G16 은 하위 작업이 더함) ──
    ("G10 MS-4 승인된 대상 대조 끔 (읽은 작업트리 · 가지를 계획의 approved_target 과 견주지 않음 — 앞 판)",
     [(RUN, "    if None in seen.values() or seen != approved:", "    if False:")], ["T115", "T116", "T117"]),
    ("G11 MS-4 운영 계획의 승인된 가지 글자를 바꿈 (refs/heads/main)",
     [(RUN, '"branch": "refs/heads/claude/14-gate-code-review-9qkx05"}', '"branch": "refs/heads/main"}')], ["T27"]),
    ("G12 MS-4 운영 계획의 승인된 작업트리 글자를 바꿈 (다른 클론 경로)",
     [(RUN, '"approved_target": {"toplevel": "/home/user/Yonghoon-DEM-DFT",', '"approved_target": {"toplevel": "/home/user/Yonghoon-DEM-DFT-copy",')], ["T27"]),
    ("G13 MS-4 못 읽은 값 (None) 을 건너뛰고 견줌 (못 읽음 = 같음 · fail-open)",
     [(RUN, "    if None in seen.values() or seen != approved:",
       "    if any(v is not None and v != (approved or {}).get(k) for k, v in seen.items()):")], ["T117"]),
    ("G14 MS-4 승인된 대상을 info 에 적지 않음",
     [(RUN, "    info[\"approved_target\"] = approved\n", "")], ["T115", "T116"]),
    ("G15 MS-4 가지만 견줌 (읽은 작업트리를 승인된 작업트리와 견주지 않음)",
     [(RUN, "    if None in seen.values() or seen != approved:",
       '    if seen["branch"] is None or seen["branch"] != (approved or {}).get("branch"):')], ["T116"]),
    ("G16 MS-4 작업트리만 견줌 (읽은 가지를 승인된 가지와 견주지 않음)",
     [(RUN, "    if None in seen.values() or seen != approved:",
       '    if seen["toplevel"] is None or seen["toplevel"] != (approved or {}).get("toplevel"):')], ["T115", "T117"]),
    # ── v5 판 (2026-12-22 · 원장 §197 · §198 · CG-B1 · B2 · IF1 + 주 세션이 더한 것) (H01–) ──
    # 허용 목록 (CG-B1 · AA2)
    ("H01 CG-B1 실행기: 알려진 이름에 GIT_PAGER 를 더함", [(RUN, 'GIT_ENV_KNOWN = ("GIT_ASKPASS",', 'GIT_ENV_KNOWN = ("GIT_PAGER", "GIT_ASKPASS",')], ["T119a", "T27d"]),
    ("H02 CG-B1 하네스: 알려진 이름에 GIT_PAGER 를 더함", [(HAR, 'GIT_ENV_KNOWN = ("GIT_ASKPASS",', 'GIT_ENV_KNOWN = ("GIT_PAGER", "GIT_ASKPASS",')], ["T119b", "T103b", "T27d"]),
    ("H03 CG-B1 실행기: 추적 이름 (GIT_TRACE…) 을 지나침",
     [(RUN, '        if not name.startswith("GIT_") or name in GIT_ENV_KNOWN:', '        if not name.startswith("GIT_") or name.startswith("GIT_TRACE") or name in GIT_ENV_KNOWN:')],
     ["R5-B1b", "T119a", "T27d"]),
    ("H04 CG-B1 하네스: 추적 이름 (GIT_TRACE…) 을 지나침",
     [(HAR, '        if not name.startswith("GIT_") or name in GIT_ENV_KNOWN:', '        if not name.startswith("GIT_") or name.startswith("GIT_TRACE") or name in GIT_ENV_KNOWN:')],
     ["R5-B1a", "T119b", "T27d"]),
    ("H05 CG-B1 실행기: v4 의 막는 목록 (재지정 일곱) 으로 되돌림",
     [(RUN, '        if not name.startswith("GIT_") or name in GIT_ENV_KNOWN:',
       '        if name not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE"):')],
     ["R5-B1b", "T119a", "T27d"]),
    ("H06 CG-B1 하네스: v4 의 막는 목록 (재지정 일곱) 으로 되돌림",
     [(HAR, '        if not name.startswith("GIT_") or name in GIT_ENV_KNOWN:',
       '        if name not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE"):')],
     ["R5-B1a", "T103b", "T119b", "T27d"]),
    ("H07 CG-B1 실행기: 주입된 설정 키의 내용을 보지 않음", [(RUN, ' or (m.group(1) == "KEY" and GIT_KEY_KNOWN.fullmatch(value) is None):', ":")], ["R5-B1d", "T119a", "T27d"]),
    ("H08 CG-B1 하네스: 주입된 설정 키의 내용을 보지 않음", [(HAR, ' or (m.group(1) == "KEY" and GIT_KEY_KNOWN.fullmatch(value) is None):', ":")], ["R5-B1d", "T119b", "T27d"]),
    ("H09 CG-B1 실행기: 설정 칸 이름의 꼴을 끝까지 보지 않음 (fullmatch → match)", [(RUN, "        m = GIT_ENV_PAIR.fullmatch(name)", "        m = GIT_ENV_PAIR.match(name)")], ["T119a", "T27d"]),
    ("H10 CG-B1 실행기: 설정 칸 번호를 숫자로 한정하지 않음", [(RUN, 'GIT_ENV_PAIR = re.compile(r"GIT_CONFIG_(KEY|VALUE)_[0-9]+")', 'GIT_ENV_PAIR = re.compile(r"GIT_CONFIG_(KEY|VALUE)_.*")')], ["T119a", "T27d"]),
    ("H11 CG-B1 실행기: 설정 키의 꼴을 끝까지 보지 않음 (fullmatch → match)", [(RUN, "GIT_KEY_KNOWN.fullmatch(value) is None", "GIT_KEY_KNOWN.match(value) is None")], ["T119a", "T27d"]),
    ("H12 CG-B1 실행기: 설정 키를 ASCII 로만 견주지 않음 (터키어 ı · 긴 s 가 같은 글자로)",
     [(RUN, r'\.insteadof", re.I | re.A)', r'\.insteadof", re.I)')], ["T119a"]),
    ("H13 CG-B1 하네스: 설정 키를 ASCII 로만 견주지 않음", [(HAR, r'\.insteadof", re.I | re.A)', r'\.insteadof", re.I)')], ["T119b"]),
    ("H14 CG-B1 실행기: 막은 이름과 함께 값도 적음", [(RUN, "            bad.append(ascii(name)[1:-1])", '            bad.append(f"{ascii(name)[1:-1]}={value}")')], ["R5-B1b", "T119a", "T27d"]),
    ("H15 CG-B1 하네스: 막은 이름과 함께 값도 적음", [(HAR, "            bad.append(ascii(name)[1:-1])", '            bad.append(f"{ascii(name)[1:-1]}={value}")')], ["R5-B1a", "T119b", "T27d"]),
    ("H16 CG-B1 실행기: 프로세스 env 를 보지 않음 (계획의 자식 env 만)",
     [(RUN, "    bad = sorted(set(foreign_git_env(os.environ)) | set(foreign_git_env(plan.get(\"environ\") or {})))", "    bad = foreign_git_env(plan.get(\"environ\") or {})")],
     ["R4-B2c", "R5-B1b"]),
    ("H17 CG-B1 하네스: 거부가 첫 쓰기 (출력 폴더 만들기) 뒤", [(HAR, "    bad = foreign_git_env(os.environ)\n", "    bad = []\n"),
      (HAR, '        runner = cfg["repo"] / cfg["runner_rel"]\n', '        if foreign_git_env(os.environ):\n            print("모르는 git env · 시작하지 않는다 " + " ".join(foreign_git_env(os.environ)), file=sys.stderr)\n'
       '            return 2\n        runner = cfg["repo"] / cfg["runner_rel"]\n')], ["R5-B1a", "R4-B2a"]),
    ("H18 CG-B1 실행기: 거부가 첫 git 호출 뒤", [(RUN, "    if bad:                                          # v4 CF-B2",
      '    subprocess.run(["git", "-C", str(plan["repo"]), "rev-parse", "HEAD"], capture_output=True)\n    if bad:                                          # v4 CF-B2')], ["R5-B1b"]),
    # 실행기 git 의 env (CG-B1)
    ("H19 CG-B1 실행기 git 의 고정 env (추적 끔 · 내려받기 끔 · 시스템 속성 끔) 를 주지 않음", [(RUN, "        env.update(GIT_ENV)\n", "")], ["T120b", "R5-B1i"]),
    ("H20 CG-B1 고정 env: 없는 객체의 자동 내려받기를 끄지 않음", [(RUN, 'GIT_ENV = {"GIT_NO_LAZY_FETCH": "1", ', "GIT_ENV = {")], ["T27d", "T120b"]),
    ("H21 CG-B1 고정 env: 시스템 속성 파일을 끄지 않음", [(RUN, '"GIT_ATTR_NOSYSTEM": "1", ', "")], ["T27d", "T120b"]),
    ("H22 CG-B1 고정 env: 추적 (trace2 보통) 을 끄지 않음", [(RUN, '"GIT_TRACE2": "0", ', "")], ["R5-B1i", "T27d", "T120b"]),
    ("H23 CG-B1 고정 env: 추적 (trace2 성능) 을 끄지 않음", [(RUN, '"GIT_TRACE2_PERF": "0", ', "")], ["R5-B1i", "T27d", "T120b"]),
    ("H24 CG-B1 고정 env: 추적 (trace2 사건) 을 끄지 않음", [(RUN, ', "GIT_TRACE2_EVENT": "0"}', "}")], ["R5-B1i", "T27d", "T120b"]),
    ("H25 CG-B1 사용자 설정을 닫지 않음", [(RUN, 'GIT_ENV_CLOSED = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"}', 'GIT_ENV_CLOSED = {"GIT_CONFIG_NOSYSTEM": "1"}')], ["T27d", "T120b"]),
    ("H26 CG-B1 시스템 설정을 닫지 않음", [(RUN, 'GIT_ENV_CLOSED = {"GIT_CONFIG_NOSYSTEM": "1", ', "GIT_ENV_CLOSED = {")], ["T27d", "T120b"]),
    ("H27 CG-B1 모든 git 이 사용자 설정을 읽음 (user=True 가 기본)", [(RUN, "index=None, user=False, **kw):", "index=None, user=True, **kw):")], ["T120b"]),
    ("H28 CG-B1 서명 설정 읽기가 사용자 설정을 읽지 않음 (서명 설정을 놓침)", [(RUN, '"commit.gpgsign", ok=(0, 1), user=True)', '"commit.gpgsign", ok=(0, 1))')], ["T125", "T120b"]),
    ("H29 CG-B1 commit-tree 가 사용자 설정을 읽지 않음", [(RUN, '"-F", "-", input=body, user=True)', '"-F", "-", input=body)')], ["T125", "T120b"]),
    ("H30 CG-B1 update-ref 가 사용자 설정을 읽지 않음 (ref 기록의 이름)", [(RUN, "text=False, timeout=t_ur,\n                    user=True)", "text=False, timeout=t_ur)")], ["T125", "T120b"]),
    ("H31 더한 것: 서명 임시 파일의 자리 (TMPDIR = R/tmp) 를 주지 않음", [(RUN, '            env["TMPDIR"] = str(self.plan["R"] / "tmp")\n', "            pass\n")], ["R5-X2", "T120b"]),
    # 실행기 git 의 고정 인자 (CG-B1 · B2)
    ("H32 CG-B2 모든 git: 대체 객체 끄기 (--no-replace-objects) 를 뺌", [(RUN, 'GIT_FLAGS = ("--no-optional-locks", "--no-replace-objects",', 'GIT_FLAGS = ("--no-optional-locks",')],
     ["R5-B2c", "R5-B2d", "T27d", "T120a"]),
    ("H33 CG-B1 모든 git: 훅 끄기를 뺌", [(RUN, '"-c", "core.hooksPath=/dev/null", ', "")], ["R5-B1f", "T27d", "T120a"]),
    ("H34 CG-B1 모든 git: fsmonitor 끄기를 뺌", [(RUN, ', "-c", "core.fsmonitor=false",', ",")], ["R5-B1g", "T27d", "T120a"]),
    ("H35 CG-B1 모든 git: 사용자 속성 파일 끄기를 뺌", [(RUN, '"-c", "core.attributesFile=/dev/null", ', "")], ["T27d", "T120a"]),
    ("H36 CG-B1 모든 git: 사용자 무시 목록 끄기를 뺌", [(RUN, ', "-c", "core.excludesFile=/dev/null",', ",")], ["R5-B1h", "T27d", "T120a"]),
    ("H37 모든 git: 상태 비교 꼴 (core.checkStat) 고정을 뺌", [(RUN, '"-c", "core.checkStat=minimal", ', "")], ["T27d", "T120a"]),
    ("H38 모든 git: core.trustctime 고정을 뺌", [(RUN, ', "-c", "core.trustctime=false",', ",")], ["T27d", "T120a"]),
    ("H39 CG-B1 모든 git: 서명 확인 (log.showSignature) 끄기를 뺌", [(RUN, '             "-c", "log.showSignature=false")', "             )")], ["T27d", "T120a"]),
    # 시작 전 확인 (CG-B2 + 주 세션이 더한 것)
    ("H40 더한 것: 저장소 자신의 필터 · textconv 설정 거부 끔", [(RUN, "sorted({n for n in names if RUNS_PROGRAM.fullmatch(n)}),", "[],")], ["R5-X3", "R5-X6", "T123a"]),
    ("H41 더한 것: textconv 를 거르는 프로그램으로 보지 않음", [(RUN, r"filter\..+\.(clean|process)|diff\..+\.textconv", r"filter\..+\.(clean|process)")], ["R5-X3", "T27d"]),
    ("H42 더한 것: filter.….process 를 거르는 프로그램으로 보지 않음", [(RUN, r"filter\..+\.(clean|process)|", r"filter\..+\.clean|")], ["R5-X3", "T27d"]),
    ("H43 더한 것: 거부를 모아 두기만 하고 다음 git 을 이어 부름 (필터가 돈다)", [(RUN, "    require_plain_repo(run)                                                          # v5",
      "    try:\n        require_plain_repo(run)\n    except RuntimeError as exc:\n        P.append(str(exc))\n    # v5")], ["R5-X3", "R5-X4", "T123a"]),
    ("H44 CG-B2 대체 ref 거부 끔", [(RUN, "    if repl:\n", "    if False:\n")], ["R5-B2a", "R5-B2b", "R5-B2f"]),
    ("H45 CG-B2 접붙임 파일 거부 끔", [(RUN, '    if os.path.lexists(plan["repo"] / ".git" / "info" / "grafts"):', "    if False:")], ["R5-B2g"]),
    ("H46 CG-B2 대체 ref 목록을 읽지 못한 것을 없음으로 봄",
     [(RUN, '    repl = need("for-each-ref", "--format=%(refname)", "refs/replace/", what="for-each-ref refs/replace/")', '    repl = run.git("for-each-ref", "--format=%(refname)", "refs/replace/").stdout')],
     ["T124b"]),
    ("H47 더한 것: 저장소 설정을 읽지 못한 것을 없음으로 봄",
     [(RUN, '    names = run.git_ok("config", "--name-only", "--list", "-z", what="config --list (이름만)").split("\\0")', '    names = run.git("config", "--name-only", "--list", "-z").stdout.split("\\0")')],
     ["T124a"]),
    # 게시 뒤의 상태 (CG-IF1)
    ("H48 CG-IF1 '맞춤 끝남' 을 명령의 rc 0 만으로 (v4)", [(RUN, "    elif run.index_e2_left == 0:\n", "    elif True:\n")], ["R5-IF1a", "R5-IF1b", "T121"]),
    ("H49 CG-IF1 관측 못 함을 E2 차이 0 으로 봄", [(RUN, '        c["real_index_staged_after"] = None\n        raise', '        c["real_index_staged_after"], run.index_e2_left = None, 0\n        raise')], ["R5-IF1a"]),
    ("H50 CG-IF1 관측한 E2 차이 수를 Run 에 두지 않음 (줄은 늘 '관측하지 못함')", [(RUN, '    run.index_e2_left = c["real_index_e2_left"] = len(e2_left)', '    c["real_index_e2_left"] = len(e2_left)')],
     ["T111", "R5-IF1b"]),
    ("H51 CG-IF1 관측한 E2 차이 수를 기록에 두지 않음", [(RUN, '    run.index_e2_left = c["real_index_e2_left"] = len(e2_left)', "    run.index_e2_left = len(e2_left)")],
     ["R5-IF1c", "T81b", "T85", "T107"]),
    ("H52 CG-IF1 맞춤 명령의 실패를 기록에 두지 않음", [(RUN, '        run.index_reset = c["real_index_reset"] = False', "        run.index_reset = False")], ["T79a", "T79b"]),
    ("H53 CG-IF1 맞춤 명령의 실패를 Run 에 두지 않음 (줄은 '하지 않음')", [(RUN, '        run.index_reset = c["real_index_reset"] = False', '        c["real_index_reset"] = False')], ["T127"]),
    ("H54 CG-IF1 기록에 두 칸의 처음 값 (null) 을 두지 않음", [(RUN, '                        "real_index_reset": None, "real_index_e2_left": None}, ', "                        }, ")], ["R5-IF1c", "T77c", "T84", "T105"]),
    ("H55 CG-IF1 push 보류 — 미상 (다른 git 저장소) 의 문장에서 뺌", [(RUN, "(미상 · {PUSH_HOLD}) — 게시 뒤 읽기가", "(미상) — 게시 뒤 읽기가")], ["T110"]),
    ("H56 CG-IF1 push 보류 — 미상 (가지를 못 읽음 · 다른 값) 의 문장에서 뺌", [(RUN, "(미상 · {PUSH_HOLD}) — update-ref", "(미상) — update-ref")], ["T77c", "T77d"]),
    ("H57 CG-IF1 push 보류 — 게시됐지만 움직임의 문장에서 뺌", [(RUN, " — {PUSH_HOLD} · 커밋 {new} 은 가지 {branch} 에 게시됐고 실제 index 는", " — 커밋 {new} 은 가지 {branch} 에 게시됐고 실제 index 는")], ["T105", "T109", "T113"]),
    ("H58 CG-IF1 push 보류 — 맞춤 실패의 문장에서 뺌", [(RUN, "실제 index 맞춤 실패 ({PUSH_HOLD}) —", "실제 index 맞춤 실패 —")], ["T79a", "T79b"]),
    ("H59 CG-IF1 push 보류 — 관측하지 못함의 문장에서 뺌", [(RUN, "정상으로 보지 않는다 ({PUSH_HOLD}) ·", "정상으로 보지 않는다 ·")], ["T84", "T114"]),
    ("H60 CG-IF1 push 보류 — E2 차이의 문장에서 뺌", [(RUN, "· {e2_left[:3]}) — {PUSH_HOLD} · 커밋", "· {e2_left[:3]}) — 커밋")], ["T85", "T107"]),
    ("H61 CG-IF1 push 보류 — update-ref 가 성공을 알리지 않음의 문장에서 뺌", [(RUN, "· 관측 끝 · 검토 · {PUSH_HOLD})", "· 관측 끝 · 검토)")], ["T77a", "T77b"]),
    ("H62 CG-IF1 push 보류 — rc 3 의 줄에서 뺌", [(RUN, "을 쓰지 않음 · {PUSH_HOLD})", "을 쓰지 않음)")], ["T78", "T104", "T121"]),
    ("H63 CG-IF1 push 보류 — 기록 쓰기 실패의 줄에서 뺌", [(RUN, "다시 쓰지 않는다 · rc 1 · {PUSH_HOLD}) · ", "다시 쓰지 않는다 · rc 1) · ")], ["T111", "T112", "T121"]),
    # 자식 env (주 세션이 더한 것)
    ("H64 더한 것: SSLKEYLOGFILE 을 자식 env 에서 빼지 않음", [(RUN, " | set(r_py) | set(r_log)", " | set(r_py)")], ["R5-X1"]),
    ("H65 더한 것: 뺀 로그 이름을 기록하지 않음", [(RUN, '"removed_log_names": r_log, ', "")], ["R5-X1"]),
    # 하네스의 안내 · 기록 (CG-IF1)
    ("H66 CG-IF1 하네스: 손 확인 안내를 바깥 기록 쓰기 뒤에", [(HAR, '            say(f"{MANUAL_CHECK} (rc {rc} · 로그 해시 누락 {missing} · {out})")\n', "            pass\n"),
      (HAR, '        print(f"harness {mode}: rc={rc} ', '        if abnormal:\n            say(f"{MANUAL_CHECK} (rc {rc} · 로그 해시 누락 {missing} · {out})")\n        print(f"harness {mode}: rc={rc} ')], ["T122a"]),
    ("H67 CG-IF1 하네스: 바깥 기록 쓰기 실패가 예외로 빠져나감", [(HAR, "        except OSError as exc:                                # v5 · CG-IF1", "        except ZeroDivisionError as exc:                                # v5 · CG-IF1")],
     ["R5-IF1d", "R5-IF1e", "T122b"]),
    ("H68 CG-IF1 하네스: 바깥 기록 쓰기 실패인데 rc 0", [(HAR, "            rc = rc or 1\n", "")], ["R5-IF1e", "T122b"]),
    ("H69 CG-IF1 하네스: 정상 끝 + 바깥 기록 쓰기 실패에 손 확인 안내 없음", [(HAR, '            if mode == "run" and p is not None and not abnormal:', "            if False:")], ["R5-IF1e"]),
    ("H70 CG-IF1 하네스: precheck 의 기록 쓰기 실패에도 게시 확인 안내", [(HAR, '            if mode == "run" and p is not None and not abnormal:', "            if p is not None and not abnormal:")], ["T122b"]),
    ("H71 CG-IF1 하네스: 로그 해시를 못 얻어도 rc 0", [(HAR, "        rc = rc or int(bool(missing))\n", "")], ["R5-IF1f", "R5-IF1g"]),
    ("H72 CG-IF1 하네스: 로그 해시 누락이 실행기의 rc 를 덮음", [(HAR, "        rc = rc or int(bool(missing))\n", "        rc = 1 if missing else rc\n")], ["T122c"]),
    ("H73 CG-IF1 하네스: 로그 해시 누락을 비정상으로 보지 않음 (rc 2 와 겹치면 안내 없음)", [(HAR, "(rc not in (0, 2) or bool(missing))", "(rc not in (0, 2))")], ["T122c"]),
    ("H74 CG-IF1 하네스: 시작 전 거부 (rc 2) 에도 손 확인 안내", [(HAR, "(rc not in (0, 2) or bool(missing))", "(rc != 0 or bool(missing))")], ["T122e"]),
    ("H75 CG-IF1 하네스: 해시를 못 얻은 로그 이름을 기록하지 않음", [(HAR, '        rec["rc"], rec["log_hash_missing"] = rc, missing', '        rec["rc"] = rc')], ["T122c"]),
    ("H76 CG-IF1 하네스: 안내를 못 쓰면 예외 (바깥 기록이 사라짐)", [(HAR, "    except (OSError, ValueError):\n        pass", "    except ZeroDivisionError:\n        pass")], ["T122d"]),
    ("H77 CG-IF1 하네스: 안내에서 push 보류를 뺌", [(HAR, "확인이 끝날 때까지 push 하지 않는다 · ", "")], ["T27d", "T122a", "R5-IF1d"]),
    # 운영 고정값 (§198)
    ("H78 고정값: guarded 에서 v5 근거 폴더를 뺌", [(RUN, '                    "bms-balancing/evidence/reil_c4_env_rebuild_selftest_v5_20261222"],   # v5 판 근거', "                    ],   # v5 판 근거")], ["T27"]),
    ("H79 고정값: 보호 파일에서 재구축 요청서 v4 를 뺌",
     [(RUN, '            "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v4_20261221.md": "b1e7cf18ae4493dda88d78ef24119508f5d9ce6c407bfbdf3038f423f0543634",', "")], ["T27"]),
    # status 앞의 문 — 서브모듈 · 숨김 표시 (주 세션이 더한 것 · 보내기 전 검토)
    ("H80 더한 것: 서브모듈 (gitlink) 을 보지 않음", [(RUN, 'if meta.split()[1] == "160000"]', "if False]")], ["R5-X4", "R5-X6"]),
    ("H81 더한 것: index 의 숨김 표시를 보지 않음", [(RUN, 'if meta[0] != "H"]', "if False]")], ["R5-X5", "R5-X6"]),
    ("H82 더한 것: assume-unchanged (작은 글자) 표시를 놓침", [(RUN, 'if meta[0] != "H"]', 'if meta[0] not in "Hh"]')], ["R5-X5", "R5-X6"]),
    ("H83 더한 것: skip-worktree (S) 표시를 놓침", [(RUN, 'if meta[0] != "H"]', 'if meta[0] not in "HS"]')], ["R5-X5"]),
    ("H84 더한 것: S10 의 status 앞에서 다시 보지 않음 (실행 중 생긴 것을 놓침)", [(RUN, "        require_plain_repo(run)                                      # v5", "        pass                                      # v5")], ["R5-X6"]),
    ("H85 더한 것: index 목록을 읽지 못한 것을 없음으로 봄",
     [(RUN, 'run.git_ok("ls-files", "-s", "-v", "-z", what="ls-files -s -v").split("\\0")', 'run.git("ls-files", "-s", "-v", "-z").stdout.split("\\0")')], ["T124c"]),
    ("H86 더한 것: status 의 비교 고정 (core.ignoreCase=false) 을 뺌", [(RUN, '"-c", "core.ignoreCase=false", ', "")], ["R5-X7", "T27d", "T120a"]),
    ("H87 더한 것: status 의 비교 고정 (core.fileMode=true) 을 뺌", [(RUN, '"-c", "core.fileMode=true", ', "")], ["R5-X7", "T27d", "T120a"]),
    ("H88 더한 것: status 의 비교 고정 (core.symlinks=true) 을 뺌", [(RUN, '"-c", "core.fileMode=true", "-c", "core.symlinks=true",', '"-c", "core.fileMode=true",')], ["R5-X7", "T27d", "T120a"]),
    ("H89 더한 것: precheck 의 JSON 을 그 자리에서 내보내지 않음 (쓰지 못해도 rc 0)", [(RUN, "default=str),\n              flush=True)", "default=str))")], ["R5-X8"]),
    # 물려받은 PYTHON* (넷째 고정)
    ("H90 더한 것: PYTHON* 을 v4 처럼 이름 넷만 뺌", [(RUN, 'if k.lstrip("_").startswith("PYTHON") and k not in PY_KEEP)', 'if k in ("PYTHONPATH", "PYTHONSTARTUP", "PYTHONUSERBASE", "PYTHONHOME"))')], ["R5-X9"]),
    ("H91 더한 것: 남기는 이름에 PYTHONPYCACHEPREFIX 를 더함", [(RUN, 'PY_KEEP = ("PYTHONUNBUFFERED",)', 'PY_KEEP = ("PYTHONUNBUFFERED", "PYTHONPYCACHEPREFIX")')], ["R5-X9", "T27d"]),
    ("H92 더한 것: 밑줄로 시작하는 _PYTHON* 은 넘김", [(RUN, 'if k.lstrip("_").startswith("PYTHON")', 'if k.startswith("PYTHON")')], ["R5-X9"]),
    ("H93 더한 것: PYTHONUNBUFFERED 도 뺌 (11 월과 다른 env)", [(RUN, 'PY_KEEP = ("PYTHONUNBUFFERED",)', "PY_KEEP = ()")], ["R5-X9", "T27d"]),
]


def sweep_markers(salt: str) -> list:
    found = []
    for base in MARKERS:
        mk = base + salt
        if subprocess.run(["pgrep", "-f", mk], capture_output=True).returncode == 0:
            found.append(mk)
            subprocess.run(["pkill", "-9", "-f", mk], capture_output=True)
    return found


def mutant_id(name: str) -> str:
    return name.split()[0]


def check_syntax(code: Path) -> str | None:
    for rel in (RUN, HAR):
        try:
            compile((code / rel).read_bytes(), str(code / rel), "exec")
        except SyntaxError as exc:
            return f"{rel}: {exc}"
    return None


def one(tmp: Path, i: int, name: str, edits, must, repo: Path, control: bool, quick: bool) -> dict:
    """변이 하나 (또는 대조군) — 거울 → selftest_runner (--status-out) → 사례 ID 별 판정."""
    salt = f"{i:03d}"
    work = tmp / f"m{i}"
    work.mkdir()
    res = {"i": i, "name": name, "must": must, "control": control}
    try:
        L.make_mirror(repo, work / "code", edits)
    except (ValueError, OSError) as exc:
        res.update({"ok": False, "setup_error": f"거울을 만들지 못함: {exc}"})
        return res
    bad = check_syntax(work / "code")
    if bad:
        res.update({"ok": False, "setup_error": f"변이 사본이 문법상 틀림: {bad}"})
        return res
    before = sweep_markers(salt)
    env = dict(os.environ)
    env["TMPDIR"] = str(work)
    status_f = work / "status.json"
    cmd = [sys.executable, "-I", "-B", str(HERE / "selftest_runner.py"), "--code-root", str(work / "code"), "--salt", salt, "--status-out", str(status_f)]
    if quick and not control:
        cmd += ["--only", ",".join(must)]
    t = time.monotonic()
    try:
        r = subprocess.run(cmd, cwd=str(HERE), capture_output=True, text=True, timeout=1800, env=env)
        rc, out, err = r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired as exc:
        rc, out, err = None, (exc.stdout or b"").decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or ""), "timeout 1800 s"
    elapsed = round(time.monotonic() - t, 1)
    after = sweep_markers(salt)
    L.assert_sp0_absent(name)
    try:
        st = json.loads(status_f.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        st = {"ids": {}, "errors": ["status.json 없음 · 깨짐"], "counts": {}}
    ids = st.get("ids", {})
    non_pass = sorted(k for k, v in ids.items() if v != "PASS")
    last = out.strip().splitlines()[-1] if out.strip() else ""
    res.update({"rc": rc, "elapsed_s": elapsed, "last": last, "counts": st.get("counts"), "errors": st.get("errors"),
                "markers_before": before, "markers_after": after, "stderr_bytes": len(err.encode("utf-8")),
                "stderr_tail": err.strip()[-300:] if err.strip() else ""})
    if control:
        res["ok"] = rc == 0 and bool(ids) and not non_pass and not st.get("errors")
        res["non_pass"] = non_pass
        return res
    exp = {m: ids.get(m, "MISSING") for m in must}
    res.update({"expected": exp, "expected_fail_executed": sorted(m for m, v in exp.items() if v == "FAIL"),
                "expected_unreached": sorted(m for m, v in exp.items() if v == "UNREACHED"),
                "expected_still_pass": sorted(m for m, v in exp.items() if v == "PASS"),
                "expected_missing": sorted(m for m, v in exp.items() if v == "MISSING"),
                "extra": [k for k in non_pass if k not in must]})
    res["ok"] = rc == 1 and all(v in ("FAIL", "UNREACHED") for v in exp.values())
    return res


def line_of(res: dict) -> str:
    head = f"{'PASS' if res['ok'] else 'FAIL'} {res['name']}"
    if res.get("setup_error"):
        return f"{head} — 설정 실패: {res['setup_error']}"
    if res["control"]:
        return (f"{head} — selftest_runner rc {res['rc']} · {res['last']} · PASS 아닌 사례 {res['non_pass']} · 예외 {res['errors']} · "
                f"{res['elapsed_s']} s · 표지 (앞 {res['markers_before']} · 뒤 {res['markers_after']})")
    s = (f"{head} — selftest_runner rc {res['rc']} · {res['last']} · 기대 {res['must']} → 실행된 FAIL {res['expected_fail_executed']} · "
         f"UNREACHED {res['expected_unreached']}")
    if res["expected_still_pass"] or res["expected_missing"]:
        s += f" · 여전히 PASS {res['expected_still_pass']} · 없음 {res['expected_missing']}"
    s += f" · 덤으로 잡힘 {len(res['extra'])} {res['extra'][:12]}{' …' if len(res['extra']) > 12 else ''}"
    s += f" · {res['elapsed_s']} s · 표지 (앞 {res['markers_before']} · 뒤 {res['markers_after']})"
    if not res["ok"] and res.get("stderr_tail"):
        s += f" · stderr 끝 {res['stderr_tail']!r}"
    return s


def main() -> int:
    ap = argparse.ArgumentParser(description="재구축 실행기 · 하네스 변이 증명")
    ap.add_argument("--repo", type=Path, required=True)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--only", default="", help="쉼표로 고른 변이 ID (M01 · N09 · X05 …) — 기록 실행은 조각으로 나눌 때 쓴다")
    ap.add_argument("--quick", action="store_true", help="개발 점검: 변이마다 기대 사례만 돈다 (덤으로 잡힘 · 전체 판정 없음 — 기록 실행에 쓰지 않는다)")
    ap.add_argument("--summary-out", type=Path, help="변이별 결과 JSON")
    a = ap.parse_args()
    L.assert_sp0_absent("시작")
    ids = [mutant_id(m[0]) for m in MUTANTS]
    dup = sorted({x for x in ids if ids.count(x) > 1})
    want = [x for x in a.only.split(",") if x]
    unknown = sorted(set(want) - set(ids))
    st_mod_spec = importlib.util.spec_from_file_location("selftest_for_ids", HERE / "selftest_runner.py")
    S = importlib.util.module_from_spec(st_mod_spec)
    st_mod_spec.loader.exec_module(S)
    case_ids = set(S.all_ids())
    bad_must = sorted({(mutant_id(n), m) for n, _, must in MUTANTS for m in must if m not in case_ids})
    if dup or unknown or bad_must:
        print(f"변이 목록 오류 — 겹친 ID {dup} · --only 에 없는 ID {unknown} · 없는 기대 사례 {bad_must}", file=sys.stderr)
        return 2
    if a.summary_out and os.path.lexists(a.summary_out):
        print(f"요약 파일이 이미 있다 — 덮지 않는다 · 시작하지 않는다: {a.summary_out}", file=sys.stderr)
        return 2
    for name in ("selftest_runner", "sandbox_lib", "repro_v3_findings", "repro_ce_findings", "repro_v4_findings", "repro_v5_findings", "mutation_proof_runner"):
        print(f"{name}.py sha256 {L.sha(HERE / (name + '.py'))}", flush=True)
    print(f"runner {RUN} sha256 {L.sha(a.repo / RUN)} · harness {HAR} sha256 {L.sha(a.repo / HAR)} · jobs {a.jobs} · 변이 {len(MUTANTS)} "
          f"(이번 {len(want) if want else len(MUTANTS)}){' · QUICK (개발 점검)' if a.quick else ''} · 사례 ID {len(case_ids)}", flush=True)
    todo = [(i + 1, m) for i, m in enumerate(MUTANTS) if not want or mutant_id(m[0]) in want]
    results = {}
    lock = threading.Lock()
    t0 = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="rebuild_mut_") as tmp:
        tmp = Path(tmp)
        r0 = one(tmp, 0, "RM0 변이 없음 (대조군)", [], [], a.repo, True, a.quick)
        print(line_of(r0), flush=True)
        results[0] = r0

        def job(item):
            i, (name, edits, must) = item
            r = one(tmp, i, name, edits, must, a.repo, False, a.quick)
            with lock:
                print(line_of(r), flush=True)
            return r

        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, a.jobs)) as ex:
            for r in ex.map(job, todo):
                results[r["i"]] = r
    L.assert_sp0_absent("끝")
    muts = [results[i] for i in sorted(results) if i]
    caught = [r for r in muts if r["ok"]]
    print("── 정리 (변이 번호 순) ──")
    for i in sorted(results):
        r = results[i]
        print(("✔ " if r["ok"] else "✘ ") + r["name"].split(" — ")[0])
    n_exp = sum(len(r.get("must", [])) for r in muts)
    n_fail_exec = sum(len(r.get("expected_fail_executed", [])) for r in muts)
    n_unr = sum(len(r.get("expected_unreached", [])) for r in muts)
    n_extra = sum(1 for r in muts if r.get("extra"))
    print(f"기대 사례 (변이 × 사례) {n_exp} — 실행된 FAIL {n_fail_exec} · UNREACHED {n_unr} · 그 밖 (PASS · 없음) {n_exp - n_fail_exec - n_unr}")
    print(f"덤으로 잡힌 변이 (기대 밖 PASS 아닌 사례가 있는 변이) {n_extra} / {len(muts)}")
    print(f"재구축 실행기 · 하네스 변이 증명{' (QUICK · 개발 점검)' if a.quick else ''}: 대조군 {'PASS' if results[0]['ok'] else 'FAIL'} · 변이 잡힘 "
          f"{len(caught)} / {len(muts)} · 놓침 {[mutant_id(r['name']) for r in muts if not r['ok']]} · {round(time.monotonic() - t0, 1)} s")
    if a.summary_out:
        with open(a.summary_out, "x", encoding="utf-8") as f:                   # 기록 — x 모드 (있으면 덮지 않는다)
            f.write(json.dumps({"quick": a.quick, "only": want, "results": [results[i] for i in sorted(results)]}, ensure_ascii=False, indent=1) + "\n")
    return 0 if results[0]["ok"] and len(caught) == len(muts) else 1


if __name__ == "__main__":
    sys.exit(main())
