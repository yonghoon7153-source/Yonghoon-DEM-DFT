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
- `--only` 로 조각을 나눈다 (기록 실행 = 조각마다 RM0 대조군 + 고른 변이 · 조각의 합 = 전체 목록 — README 의 세 조각 인자).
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
    ("M15 request 가 객체인지 확인을 v2 로 되돌림 — RM15", [(RUN, '    if not isinstance(blk.get("request"), dict) or not {"path", "sha256"} <= set(blk["request"]):',
                                                  '    if isinstance(blk.get("request"), dict) and not {"path", "sha256"} <= set(blk["request"]):')], ["T18"]),
    ("M15b 블록 JSON 이 객체인지 확인 끔 — RM15b", [(RUN, "    if not isinstance(blk, dict):\n        return None, [\"승인 블록이 JSON 객체가 아님\"], raw",
                                            "    if False:\n        return None, [\"승인 블록이 JSON 객체가 아님\"], raw")], ["T18b"]),
    ("M16 S10 의 보호 경로 작업트리 재대조 끔 — RM16", [(RUN, '        problems += [f"작업트리: {ln}" for ln in dirty_end]', "        problems += []")], ["T20"]),
    ("M17 커밋 제목 판정에서 run.stopped 를 뺌 — RM17 (자리 옮김: commit_e2)", [(RUN, "    ok_so_far = not stopped and not run.stopped and not problems and not run.followups",
                                                                     "    ok_so_far = not stopped and not problems and not run.followups")], ["T21"]),
    ("M18 11_after_commit 의 stopped · followups 갱신 끔 — RM18", [(RUN, '    after["stopped"], after["followups"] = run.stopped, run.followups        # v3', "    pass        # v3")], ["T21"]),
    ("M19 커밋 게시 (update-ref) 실패 (가지 = 기대 HEAD) 를 첫 원인으로 올리지 않음 — RM19 (자리 옮김: commit_e2 의 가지 값 판정 · S10-P2b — R-B5c 는 이제 "
     "'알 수 없음' 길이라 X67 로)",
     [(RUN, '            raise RuntimeError(f"git commit 게시 실패 (update-ref {ur_fail} · 가지 = 기대 HEAD {head_before[:12]} · 잠김 또는 기대 HEAD 대조 거부) — 새 커밋은 "\n'
            '                               f"가지에 없다: {ur_detail}")', "            return")], ["T9b"]),
    ("M20 자식 env 에서 PYTHON* 을 빼지 않음 — RM20", [(RUN, "        r_py = sorted(k for k in base if k in PY_NAMES)\n", "        r_py = []\n")], ["T1f"]),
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
    ("N19 S10 add 대상을 v3 처럼 넓힘 (E2 + 보호 tree · §3-5 의 4) — 자리 옮김: 격리 index 의 add",
     [(RUN, '    step("add", "add", "-f", "--", E_rel, env=iso)', '    step("add", "add", "-f", "--", E_rel, *plan["protected_trees"], env=iso)')], ["T20"]),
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
    ("N28 W1: git 의 --no-optional-locks 를 뺌 (v3 처럼)", [(RUN, '["git", "-C", str(self.plan["repo"]), "--no-optional-locks", *args]', '["git", "-C", str(self.plan["repo"]), *args]')],
     ["R-W1", "T45", "R-IF1g"]),
    ("N29 고정값: 요청서 경로를 v2 로 (이 세대 = v3 경로)", [(RUN, '"request_rel": "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v3_20261216.md",',
                                                '"request_rel": "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v2_20261215.md",')], ["T27"]),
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
    ("N38 고정값: guarded 에서 이 세대 근거 폴더 (_20261216) 를 뺌 — 자리 옮김: 새 끝 항목", [(RUN, '"bms-balancing/evidence/reil_c4_env_rebuild_selftest_20261216"],', "],")], ["T27"]),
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
    ("X37 CE-B5 격리 index 끔 (실제 index 에 read-tree · add · write-tree)", [(RUN, "    iso = dict(os.environ, GIT_INDEX_FILE=str(index))", "    iso = dict(os.environ)")], ["R-B5b"]),
    ("X38 CE-B5 update-ref 의 기대 HEAD 대조 (CAS) 뺌", [(RUN, '"REIL C4-ENV 재구축 S10 (E2 만 · 기대 HEAD 대조)", branch, new, head_before, need=10.0)',
                                                    '"REIL C4-ENV 재구축 S10 (E2 만 · 기대 HEAD 대조)", branch, new, need=10.0)')],
     ["R-B5c"]),
    ("X39 CE-B5 게시 뒤 HEAD = 새 커밋 확인 끔", [(RUN, '    if head_after != new:\n        raise RuntimeError(f"게시 뒤 HEAD', '    if False:\n        raise RuntimeError(f"게시 뒤 HEAD')], ["R-B5d"]),
    ("X40 CE-B5 서명 설정 짝 끔 (commit.gpgsign true 여도 -S 없음)", [(RUN, '    sign = ["-S"] if gs.returncode == 0 and gs.stdout.strip() == "true" else []', "    sign = []")], ["T9c"]),
    ("X41 CE-B5 commit-tree 대신 git commit (훅이 돈다 · v2 꼴)", [(RUN, '    new = step("commit-tree", "commit-tree", tree, "-p", head_before, *sign, "-F", "-", input=body).stdout.strip()',
                                                          '    step("commit-tree", "commit", "-q", *sign, "-F", "-", input=body, env=iso)\n    new = run.git("rev-parse", "HEAD").stdout.strip()')],
     ["T26c"]),
    ("X42 CE-B5 게시 뒤 실제 index 의 E2 경로를 맞추지 않음 (reset 뺌 · 2 차: 자리 옮김 post=True)", [(RUN, '        step("reset", "reset", "-q", new, "--", E_rel, post=True)', "        pass")],
     ["R-B5b", "T75b", "T76a", "T76b", "T77a", "T77b", "T78", "T79a", "T79b"]),
    # CE-IF1 rc · 부분 출력
    ("X43 CE-IF1 보호 경로 git diff --name-only 의 rc 확인 끔", [(RUN, '        changed = need("diff", "--name-only", rc, "HEAD", "--", *plan["guarded"], *plan["protected_trees"],\n'
                                                       '                       what="diff --name-only (요청 커밋 → HEAD · 보호 경로)")',
                                                       '        changed = run.git("diff", "--name-only", rc, "HEAD", "--", *plan["guarded"], *plan["protected_trees"]).stdout')], ["R-IF1a"]),
    ("X44 CE-IF1 전체 git status rc 확인 끔 (precheck · S0)", [(RUN, '    porcelain = need("status", "--porcelain=v1", "--untracked-files=all", what="status (전체 작업트리)")',
                                                    '    porcelain = run.git("status", "--porcelain=v1", "--untracked-files=all").stdout')], ["R-IF1b"]),
    ("X45 CE-IF1 전체 git status rc 확인 끔 (S10)", [(RUN, '        porcelain_end = run.git_ok("status", "--porcelain=v1", "--untracked-files=all", what="status (전체 작업트리)")',
                                               '        porcelain_end = run.git("status", "--porcelain=v1", "--untracked-files=all").stdout')], ["R-IF1c", "R-N2d"]),
    ("X46 CE-IF1 dpkg-query rc 확인 끔 (출력만)", [(RUN, 'if deb[k]["rc"] != 0 or deb[k]["stdout"] != w]', 'if deb[k]["stdout"] != w]')], ["R-IF1d"]),
    ("X47 CE-IF1 dpkg -V rc 확인 끔 (출력만)", [(RUN, '    if dv.returncode != 0 or dv.stdout != plan["dpkg_verify"]["stdout"]:', '    if dv.stdout != plan["dpkg_verify"]["stdout"]:')], ["R-IF1e"]),
    ("X48 CE-IF1 du rc 확인 끔 (출력 꼴만)", [(RUN, "                if out.returncode != 0 or not m:", "                if not m:")], ["R-IF1f"]),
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
    ("X59 자체 검토: 게시 (update-ref) 앞 몫을 10 s 에서 5 s 로 (게시 뒤 두 단계 몫 예약 끔)", [(RUN, '"REIL C4-ENV 재구축 S10 (E2 만 · 기대 HEAD 대조)", branch, new, head_before, need=10.0)',
                                                                         '"REIL C4-ENV 재구축 S10 (E2 만 · 기대 HEAD 대조)", branch, new, head_before, need=5.0)')], ["T75a"]),
    ("X60 자체 검토: 게시 뒤 실제 index 맞춤 (reset) 을 게시 전 단계처럼 (5 s 규칙 · 소유 대조 · timeout = Run.left()) — 2 차: 자리 옮김 post=True",
     [(RUN, '        step("reset", "reset", "-q", new, "--", E_rel, post=True)', '        step("reset", "reset", "-q", new, "--", E_rel)')],
     ["T75b", "T76a", "T76b", "T77a", "T77b", "T78"]),
    ("X61 자체 검토: 게시 뒤 HEAD 확인을 게시 전 단계처럼 (5 s 규칙 · 소유 대조 · timeout = Run.left()) — 2 차: 자리 옮김 post=True",
     [(RUN, '        head_after = step("rev-parse HEAD", "rev-parse", "HEAD", post=True).stdout.strip()',
       '        head_after = step("rev-parse HEAD", "rev-parse", "HEAD").stdout.strip()')], ["T75b", "T76a", "T76b", "T77a", "T77b"]),
    # 2 차 (본 세션 검토 · 2026-12-16) — S10-P2 · P2b · P3 · P4 · PC-1 의 조각마다 하나
    ("X62 S10-P2 게시 뒤 git (reset · rev-parse HEAD) 의 timeout 을 Run.left() 로 되돌림 (앞 판 · 최소 1 s)",
     [(RUN, '            kw["timeout"] = t_post', '            kw["timeout"] = run.left()')], ["T76a", "T76b", "T77a", "T77b"]),
    ("X63 S10-P2 관측 diff --cached 의 timeout 을 Run.left() 로 (3 차: 관측은 길 A 에서만 — 기대 T76a)",
     [(RUN, '        rest = run.git("diff", "--cached", "--name-only", "-z", timeout=t_post)',
       '        rest = run.git("diff", "--cached", "--name-only", "-z")')], ["T76a"]),
    ("X64 S10-P2 가지 읽기 (rev-parse --verify) 의 timeout 을 Run.left() 로", [(RUN, '            g = run.git("rev-parse", "--verify", "-q", branch, timeout=t_post)',
                                                                       '            g = run.git("rev-parse", "--verify", "-q", branch)')], ["T77a", "T77b", "T77d"]),
    ("X65 S10-P2 고정값: post_publish_timeout_s 15 → 30 (하네스 여유 60 s 의 3 × T + 10 · 2 × T + 10 을 넘음)",
     [(RUN, '        "post_publish_timeout_s": 15.0,   # S10-P2', '        "post_publish_timeout_s": 30.0,   # S10-P2')], ["T27c", "T76a", "T77a", "T77b", "T77d"]),
    ("X66 S10-P2b 게시 여부를 가지 값으로 정하지 않음 (update-ref 가 성공을 알리지 않으면 늘 '게시 0' — 앞 판)",
     [(RUN, "        val, read = branch_value(branch)", '        val, read = head_before, "변이 · 읽지 않음"')], ["T77a", "T77b", "T77c", "T77d", "T77e"]),
    ("X67 S10-P2b 가지 값이 기대 HEAD 도 새 커밋도 아니어도 게시됨으로 (reset 함)", [(RUN, '        if val != new:\n            run.published = {"state": "알 수 없음"',
                                                                     '        if False:\n            run.published = {"state": "알 수 없음"')], ["R-B5c", "T77c", "T77d", "T77e"]),
    ("X68 S10-P2b 게시됐지만 update-ref 가 성공을 알리지 않은 길의 첫 원인 (맞춤 뒤 · fail-closed) 끔",
     [(RUN, "    if ur_fail is not None:                       # S10-P2b — 게시됨 · 맞춤 끝", "    if False:                       # S10-P2b — 게시됨 · 맞춤 끝")], ["T77a", "T77b"]),
    ("X69 S10-P2b 게시 판정 근거 (publish_check) 를 11_after_commit 에 남기지 않음", [(RUN, '        pc = c["publish_check"] = {"update_ref": ur_fail,', '        pc = {"update_ref": ur_fail,')],
     ["T77a", "T77b", "T77c", "T77d"]),
    ("X70 S10-P3 게시 뒤 git 앞에서도 소유 정체를 봄 (정체를 잃으면 실제 index 맞춤 0)",
     [(RUN, '            kw["timeout"] = t_post', '            run.require_owned(f"S10 git {name} 앞 (게시 뒤 · 변이)")\n            kw["timeout"] = t_post')], ["T78"]),
    ("X71 S10-P3 rc 3 의 stderr 를 앞 판 꼴로 (게시 여부 · sha · 맞춤 여부 없음 · '커밋 없이')",
     [(RUN, "        print(rc3_message(run, exc), file=sys.stderr)", '        print(f"소유한 폴더의 정체가 바뀌었다 — 더 쓰지 않고 S10 · 커밋 없이 멈춘다 (rc 3): {exc}", file=sys.stderr)')], ["T78", "T77e"]),
    ("X72 S10-P3 게시한 sha 를 Run.published 에 두지 않음", [(RUN, '    run.published = {"state": "게시됨", "sha": new, "branch": branch}', "    pass")], ["T78"]),
    ("X73 S10-P3 · P4 실제 index 맞춤 끝을 Run.index_aligned 에 두지 않음", [(RUN, "    run.index_aligned = True\n", "    pass\n")], ["T78"]),
    ("X74 S10-P4 게시 뒤 맞춤 실패의 첫 원인에서 손 맞춤 안내를 뺌", [(RUN, ' 에 게시됐다 · 손으로: git reset -q HEAD -- {E_rel} "', ' 에 게시됐다 "')], ["T79a", "T79b"]),
    ("X75 S10-P4 게시 뒤 맞춤 실패를 stderr 에 적지 않음 (첫 원인에만)", [(RUN, "        print(msg, file=sys.stderr, flush=True)\n", "")], ["T79a", "T79b"]),
    ("X76 S10-P4 게시 뒤 맞춤의 끊김 (timeout) 을 안내 없이 올림 (CmdFailed 만 잡음)",
     [(RUN, "    except Exception as exc:                                           # S10-P4", "    except CmdFailed as exc:                                           # S10-P4")], ["T79b"]),
    ("X77 PC-1 precheck 의 대조 중 예외를 통제된 거부로 바꾸지 않음 (traceback · rc 1 — 앞 판)",
     [(RUN, "        except Exception as exc:                     # PC-1", "        except ZeroDivisionError as exc:                     # PC-1")], ["T80a"]),
    ("X78 PC-1 run 의 rc 2 줄에서 원인을 뺌", [(RUN, " · 원인: {why}\",", "\",")], ["T80b"]),
    # 3 차 (주 세션 결정 · 2026-12-16) — D-a · D-c
    ("X79 3 차 D-a 길 B 의 관측 생략 끔 (게시 뒤 git 넷 · 표지 없음)",
     [(RUN, '        c["real_index_staged_after"] = OBS_SKIPPED_PATH_B',
       '        c["real_index_staged_after"] = run.git("diff", "--cached", "--name-only", "-z", timeout=t_post).stdout')], ["T77a", "T77b"]),
    ("X80 3 차 D-c 가지 읽기의 OSError 를 잡지 않음 (예외로 올라감 · Run.published None)",
     [(RUN, "        except OSError as exc:                                         # 3 차 D-c",
       "        except ZeroDivisionError as exc:                                         # 3 차 D-c")], ["T77d", "T77e"]),
    ("X81 3 차 D-c '알 수 없음' 길에서 Run.published 를 두지 않음 (rc 3 의 stderr 가 '게시 전')",
     [(RUN, '            run.published = {"state": "알 수 없음", "sha": new, "branch": branch, "branch_value": val}', "            pass")], ["T77e"]),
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
    for name in ("selftest_runner", "sandbox_lib", "repro_v3_findings", "repro_ce_findings", "mutation_proof_runner"):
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
