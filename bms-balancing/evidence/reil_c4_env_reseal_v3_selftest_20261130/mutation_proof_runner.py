"""실행기 · 하네스 변이 증명 v3 (2026-11-30 · 원장 §142 · v2 = ../reil_c4_env_reseal_v2_selftest_20261124/mutation_proof_runner.py 의 RM1–RM9 그대로
+ RM10–RM26 · RMv2) — selftest_runner.py 의 사례가 겨냥한 자리를 하나씩 끈 사본에서 실제로 FAIL 하는지 본다.

- RM1–RM9: v2 그대로 (하네스 argv 줄은 v3 에서 들여쓰기만 바뀌어 같은 원문이 그대로 맞는다).
- RM10–RM26: 검토 §141 (Codex · agy 두 창) 의 v3 정정 자리를 하나씩 끈다. RM27: 최종 기록 1 차 뒤 자체 검토로 고친 자리 (KILL 뒤 유한 대기).
- RMv2: 고치기 전 코드 **전체** (커밋 ca81e0e 의 v2 실행기 · 하네스 · 대조기 — `git show` 로 읽고 sha 를 대조) 로 이 시험 파일을 돌린다.
  GREEN 단계에서 더한 시험 (T18b · T26 · T27 · T25b 강화) 까지 포함해, 최종 시험 파일의 RED 를 같은 파일로 다시 보인다.
- 변이로 끌 수 없는 자리 (밝힘 · 시험 없음): 블록 커밋 = 요청 커밋 거부 (커밋은 자기 sha 를 품을 수 없어 도달 불가 · 1저자 승인 "덤") ·
  add 뒤 스테이지 집합 대조 (add 전 검사와 add 사이의 경쟁 대비 · 순차 시험으로는 도달 불가) · ok 판정의 changed_files_match 항 (앞의 raise 가
  먼저 막는다) · pidfd 시작 시각 재대조 (PID 재사용을 시험으로 만들 수 없음) · precheck 단계 배정과 호출별 timeout = 남은 몫 (git 이 멈추는
  상황을 샌드박스에서 만들지 않음 · 하네스 상한이 뒤를 받침).
실행: 저장소 뿌리에서 `/usr/bin/python3.11 -I -B bms-balancing/evidence/reil_c4_env_reseal_v3_selftest_20261130/mutation_proof_runner.py`.
TMPDIR 아래 임시 거울 트리 (실행기 · 하네스 · 대조기 사본 + 10월 기록으로 가는 읽기용 링크) 에서만 돈다. 저장소는 읽기만 한다.
변이는 하나씩 차례로 돈다 (병렬 0 — 시험이 pgrep · pkill 로 표지 프로세스를 보기 때문). 변이마다 앞뒤로 표지 프로세스를 정리하고 찾은 것을 적는다 —
개발 실행 1 차 (`dev1_mutation_proof_runner.*` · 저장소 밖에서 돈 원문 보존) 에서 RM10 의 T11 이 남긴 sleep (41 s) 이 다음 변이 RM11 의 T11 까지 번졌다.
"""
from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
RUN_REL = "bms-balancing/scripts/reil_c4_env_reseal_run.py"
HAR_REL = "bms-balancing/scripts/reil_c4_env_reseal_harness.py"
CHK_REL = "bms-balancing/scripts/reil_c4_env_reseal_check.py"
TEST_REL = "bms-balancing/evidence/reil_c4_env_reseal_v3_selftest_20261130/selftest_runner.py"
OCT_REL = "bms-balancing/evidence/reil_c4_env_20261013"
V2_COMMIT = "ca81e0e57320d19d9457bd0fe6c9272fcf4f69ce"
V2_SHA = {RUN_REL: "bf47d9f7a883d87740be0db8649c3b140f9d9efb554986ccc3b6e0a18df0bb92",
          HAR_REL: "f4afd4b61cf5d798ced37770a8673d7fa32f30352334fd61b1dfced4fa252642",
          CHK_REL: "0049e7e9a153ec3a0fe8b38f5f106ecc4264c75d8c819c7b14886ba6f7e079c0"}
MARKERS = ("31.4159", "27.1828", "41.4142", "51.6180", "61.8034", "71.0678")    # 시험의 표지 프로세스 (sleep 길이 · T11B_ 표지)
V3_TESTS = ["T1f", "T9b", "T11b", "T11c", "T16", "T18", "T18b", "T19", "T20", "T21", "T23", "T24", "T25", "T25b", "T26", "T27", "T28"]

#: (이름, 원본 ("v3" = 작업트리 · "v2" = 커밋 ca81e0e), [(파일, 바꿀 원문, 바꿀 내용)], 반드시 FAIL 해야 할 사례 머리)
MUTANTS = [
    ("RM1 -B 를 뺌 (하네스 argv · 실행기 확인) — v2 1 차 결함의 재현", "v3",
     [(HAR_REL, '    cmd = [cfg["py"], "-I", "-B", str(runner), mode]', '    cmd = [cfg["py"], "-I", str(runner), mode]'),
      (RUN_REL, " or not sys.flags.isolated or not sys.flags.dont_write_bytecode:", " or not sys.flags.isolated:")], ["T1a"]),
    ("RM2 자식 env 에서 CA 변수를 빼지 않음 (ENV18-N1)", "v3",
     [(RUN_REL, '        r_ca = sorted(k for k in base if k in CA_NAMES)\n', '        r_ca = []\n')], ["T1f"]),
    ("RM3 그룹이 아니라 본 자식만 끊음", "v3",
     [(RUN_REL, "                os.killpg(p.pid, sig)\n            except ProcessLookupError:\n                break\n            end = time.monotonic() + wait\n            gone = False",
       "                os.kill(p.pid, sig)\n            except ProcessLookupError:\n                break\n            end = time.monotonic() + wait\n            gone = False")], ["T7"]),
    ("RM4 S10 의 뒤 오류가 첫 원인 자리를 차지함 (followups 로 안 감)", "v3",
     [(RUN_REL, "        rec = {\"step\": \"S10\", \"reason\": f\"{type(exc).__name__}: {str(exc)[:300]}\", \"utc\": utc(), \"t_rel\": run.rel()}\n        if run.stopped is None:",
       "        rec = {\"step\": \"S10\", \"reason\": f\"{type(exc).__name__}: {str(exc)[:300]}\", \"utc\": utc(), \"t_rel\": run.rel()}\n        if True:")], ["T9"]),
    ("RM5 S10 의 5 s 미만 보호 끔 (index.lock 위험)", "v3",
     [(RUN_REL, "        if min(run.group_left(), run.total_left()) < 5.0:     # git", "        if False:     # git")], ["T12"]),
    ("RM6 precheck 선행 확인 중 존재 검사만 뺌", "v3",
     [(RUN_REL, "    if not pre_ret.is_file():\n        P.append(", "    if False:\n        P.append(")], ["T2"]),
    ("RM6b precheck 선행 요구 전부 끔", "v3",
     [(RUN_REL, "    if not pre_ret.is_file():\n        P.append(\"precheck 의 바깥 반환이 없다 — precheck 1 회 뒤에만 실행한다\")\n    else:\n",
       "    if False:\n        P.append(\"precheck 의 바깥 반환이 없다 — precheck 1 회 뒤에만 실행한다\")\n    elif False:\n")], ["T2"]),
    ("RM7 승인 블록의 실행기 · 하네스 · 대조기 sha 대조 끔", "v3",
     [(RUN_REL, "            if at_head(rel) != blk[key] or sha_file(plan[\"repo\"] / rel) != blk[key]:", "            if False:")], ["T4"]),
    ("RM9 승인 블록의 요청서 경로 대조 끔", "v3",
     [(RUN_REL, "        if blk[\"request\"][\"path\"] != plan[\"request_rel\"]:", "        if False:")], ["T15"]),
    ("RM8 남은 자식 검사 끔", "v3",
     [(RUN_REL, "            if not timed_out:\n                survivors = self._kill_group(p, only_if_alive=True)",
       "            if False:\n                survivors = self._kill_group(p, only_if_alive=True)")], ["T8"]),
    # ── v3 (검토 §141) ──
    ("RM10 하네스 정리가 실행기 하나만 침 (별도 세션의 단계 · 고아를 못 봄 · Codex V2-N2 · agy B4)", "v3",
     [(HAR_REL, "            cur = live_descendants(me)\n            for p, e in cur.items():",
       "            cur = {k: v for k, v in live_descendants(me).items() if k == runner.pid}\n            for p, e in cur.items():")], ["T11", "T11b", "T11c"]),
    ("RM11 child subreaper 를 두지 않음 (고아가 하네스 밑으로 오지 않음)", "v3",
     [(HAR_REL, "    if not set_subreaper(True):", "    if not set_subreaper(False):")], ["T11c"]),
    ("RM12 실행기가 끝난 뒤 남은 자손을 실행기 rc 로 덮음", "v3",
     [(HAR_REL, "        elif leftover:\n            rc = 126", "        elif False:\n            rc = 126")], ["T11c"]),
    ("RM13 도입 커밋 블록 ↔ HEAD 블록 본문 대조 끔 (Codex V2-N3 · agy B3 (1))", "v3",
     [(RUN_REL, "            if bp_at or raw_at != raw:", "            if False:")], ["T16"]),
    ("RM14 요청 커밋의 요청서 sha 대조 끔", "v3",
     [(RUN_REL, '        if g_rc.returncode != 0 or sha_bytes(g_rc.stdout) != blk["request"]["sha256"]:', "        if False:")], ["T19"]),
    ("RM15 request 가 객체인지 확인을 v2 로 되돌림 (agy B3 (3))", "v3",
     [(RUN_REL, '    if not isinstance(blk.get("request"), dict) or not {"path", "sha256"} <= set(blk["request"]):',
       '    if isinstance(blk.get("request"), dict) and not {"path", "sha256"} <= set(blk["request"]):')], ["T18"]),
    ("RM15b 블록 JSON 이 객체인지 확인 끔", "v3",
     [(RUN_REL, "    if not isinstance(blk, dict):\n        return None, [\"승인 블록이 JSON 객체가 아님\"], raw",
       "    if False:\n        return None, [\"승인 블록이 JSON 객체가 아님\"], raw")], ["T18b"]),
    ("RM16 S10 의 보호 경로 작업트리 재대조 끔 (agy B2)", "v3",
     [(RUN_REL, '        problems += [f"작업트리: {ln}" for ln in dirty_end]', "        problems += []")], ["T20"]),
    ("RM17 커밋 제목 판정에서 run.stopped 를 뺌 (agy B6)", "v3",
     [(RUN_REL, "        ok_so_far = not stopped and not run.stopped and not problems and not run.followups",
       "        ok_so_far = not stopped and not problems and not run.followups")], ["T21"]),
    ("RM18 11_after_commit 의 stopped · followups 갱신 끔 (agy B6)", "v3",
     [(RUN_REL, '    after["stopped"], after["followups"] = run.stopped, run.followups        # v3', "    pass        # v3")], ["T21"]),
    ("RM19 git commit 실패를 첫 원인으로 올리지 않음 (Codex V2-C2)", "v3",
     [(RUN_REL, '        if after["commit"]["rc"] != 0 or after["commit"]["timed_out"] or not after["commit"]["new_commit"]:', "        if False:")], ["T9b"]),
    ("RM20 자식 env 에서 PYTHON* 을 빼지 않음 (agy V2-N2)", "v3",
     [(RUN_REL, "        r_py = sorted(k for k in base if k in PY_NAMES)\n", "        r_py = []\n")], ["T1f"]),
    ("RM21 비밀값 검사에서 PIP_CERT · 프록시 값을 뺌 (agy V2-N3)", "v3",
     [(RUN_REL, '    vals.update({k: v for k, v in run.environ.items() if (k == "PIP_CERT" or k in PROXY_NAMES) and len(v) >= 8})', "    pass")], ["T23"]),
    ("RM22 precheck 의 스테이지 검사 끔 (Codex V2-N1 · agy B5)", "v3",
     [(RUN_REL, "    if staged:", "    if False:")], ["T25"]),
    ("RM23 S10 의 git add 전 스테이지 검사 끔", "v3",
     [(RUN_REL, "        if pre_staged:", "        if False:")], ["T25b"]),
    ("RM24 깨진 precheck 기록을 통제된 거부로 바꾸지 않음 (agy V2-N5)", "v3",
     [(RUN_REL, "        except (json.JSONDecodeError, UnicodeDecodeError) as exc:\n            r, out = {}, {}",
       "        except ZeroDivisionError as exc:\n            r, out = {}, {}")], ["T24"]),
    ("RM25 새 커밋의 변경 집합 대조 끔", "v3",
     [(RUN_REL, "        if changed != files:\n", "        if False:\n")], ["T26"]),
    ("RM26 요청서 경로 고정을 v2 로 되돌림 (운영 계획)", "v3",
     [(RUN_REL, '"request_rel": "bms-balancing/docs/REIL_C4_ENV_RESEAL_REQUEST_v3_20261130.md",',
       '"request_rel": "bms-balancing/docs/REIL_C4_ENV_RESEAL_REQUEST_v2_20261124.md",')], ["T27"]),
    ("RM27 자식 정리의 KILL 뒤 대기를 timeout 없이 되돌림 (최종 기록 1 차 뒤 자체 검토 · run1_README.txt)", "v3",
     [(RUN_REL, "            try:\n                p.wait(timeout=5.0)", "            try:\n                p.wait()")], ["T28"]),
    ("RMv2 고치기 전 코드 전체 (커밋 ca81e0e 의 v2 실행기 · 하네스 · 대조기 · sha 대조) — 최종 시험 파일의 v3 재현 시험 RED", "v2", [], V3_TESTS),
]


def source_texts(origin: str) -> dict:
    if origin == "v3":
        return {rel: (REPO / rel).read_text(encoding="utf-8") for rel in (RUN_REL, HAR_REL, CHK_REL)}
    out = {}
    for rel in (RUN_REL, HAR_REL, CHK_REL):
        b = subprocess.run(["git", "-C", str(REPO), "show", f"{V2_COMMIT}:{rel}"], capture_output=True, check=True, timeout=60).stdout
        got = hashlib.sha256(b).hexdigest()
        if got != V2_SHA[rel]:
            raise ValueError(f"{rel}: 커밋 {V2_COMMIT[:7]} 의 sha {got[:12]}… ≠ 고정값 {V2_SHA[rel][:12]}…")
        out[rel] = b.decode("utf-8")
    return out


def sweep_markers() -> list:
    """남은 표지 프로세스를 찾아 끝낸다 (pkill -9 -f) — 찾은 표지를 돌려준다."""
    found = []
    for mk in MARKERS:
        if subprocess.run(["pgrep", "-f", mk], capture_output=True).returncode == 0:
            found.append(mk)
            subprocess.run(["pkill", "-9", "-f", mk], capture_output=True)
    return found


def mirror(root: Path, origin: str, edits) -> Path:
    m = root / "repo"
    texts = source_texts(origin)
    for rel, old, new in edits:
        n = texts[rel].count(old)
        if n != 1:
            raise ValueError(f"{rel}: 바꿀 원문이 {n} 번 나온다 — {old[:60]!r}")
        texts[rel] = texts[rel].replace(old, new)
    for rel, t in texts.items():
        (m / rel).parent.mkdir(parents=True, exist_ok=True)
        (m / rel).write_text(t, encoding="utf-8")
    (m / TEST_REL).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(REPO / TEST_REL, m / TEST_REL)
    (m / OCT_REL).parent.mkdir(parents=True, exist_ok=True)
    os.symlink(REPO / OCT_REL, m / OCT_REL)
    return m


def main() -> int:
    bad = 0
    print(f"selftest_runner sha256 {hashlib.sha256((REPO / TEST_REL).read_bytes()).hexdigest()}", flush=True)
    with tempfile.TemporaryDirectory(prefix="runner_mut_") as tmp:
        for i, (name, origin, edits, must) in enumerate([("RM0 변이 없음 (대조군)", "v3", [], [])] + MUTANTS):
            try:
                m = mirror(Path(tmp) / f"m{i}", origin, edits)
            except (ValueError, subprocess.CalledProcessError) as exc:
                print(f"FAIL {name} — {exc}", flush=True)
                bad += 1
                continue
            before = sweep_markers()
            env = dict(os.environ)
            env["TMPDIR"] = str(Path(tmp) / f"m{i}")
            r = subprocess.run([sys.executable, "-I", "-B", str(m / TEST_REL)], cwd=str(m), capture_output=True, text=True, timeout=900, env=env)
            failed = [ln.split()[1] for ln in r.stdout.splitlines() if ln.startswith("FAIL ")]
            last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
            control = origin == "v3" and not edits
            ok = (r.returncode == 0 and not failed) if control else (r.returncode == 1 and all(x in failed for x in must))
            after = sweep_markers()
            bad += not ok
            print(f"{'PASS' if ok else 'FAIL'} {name} — selftest_runner rc {r.returncode} · {last} · FAIL 사례 {failed} · 기대 {must}"
                  f" · 정리한 표지 (앞 {before} · 뒤 {after})", flush=True)
    print(f"실행기 변이 증명: {len(MUTANTS) + 1 - bad} / {len(MUTANTS) + 1} 기대대로")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
