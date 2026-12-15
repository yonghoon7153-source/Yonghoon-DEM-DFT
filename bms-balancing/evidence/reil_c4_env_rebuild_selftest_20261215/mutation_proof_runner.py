"""재구축 실행기 · 하네스 변이 증명 (2026-12-15 · 원장 §184 D3 · v3 근거 폴더 mutation_proof_runner.py 의 틀) — selftest_runner.py 의 사례가 겨냥한
자리를 하나씩 끈 사본 (임시 거울) 에서 실제로 FAIL 하는지 본다. 저장소는 읽기만 한다 (거울을 만들 때 · 고정값 대조).

  /usr/bin/python3.11 -I -B mutation_proof_runner.py --repo /home/user/Yonghoon-DEM-DFT [--jobs 2]

- RM0 = 변이 없음 (대조군 · 모든 사례 PASS 여야 한다 · 맨 앞에 혼자 돈다).
- M01–M27: v3 변이 (RM1–RM27) 를 새 실행기 · 하네스의 같은 자리에 — 물려받은 장치가 새 세대에서도 시험에 잡히는지.
- N01–N38: 재구축에서 더하거나 바꾼 장치 (요청서 §3-5 의 1–6 · V3-N1–N3 · W1 · 운영 고정값) 마다 하나 이상.
- 판정: 변이 = selftest_runner rc 1 이고 기대 사례가 모두 FAIL (그 사례를 가진 함수의 예외 줄 포함). 대조군 = rc 0 · FAIL 0.
- 변이마다 표지 프로세스 이름에 세 자리 salt (변이 번호) 를 붙인다 — 두 변이가 겹쳐 돌아도 서로의 표지를 치지 않는다 (v3 는 겹침 0 · 차례로).
  변이마다 앞뒤로 자기 표지를 찾아 끝내고 적는다 (v3 의 dev1 교훈 — 남은 sleep 이 다음 변이로 번짐).
- 변이로 끌 수 없는 자리 (밝힘 · 시험 없음): README.txt 의 표.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import importlib.util
import os
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("sandbox_lib", HERE / "sandbox_lib.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
RUN, HAR = L.NEW_RUN, L.NEW_HAR
MARKERS = ("31.4159", "27.1828", "41.4142", "51.6180", "61.8034", "71.0678")

#: (이름, [(파일, 바꿀 원문, 바꿀 내용)], 반드시 FAIL 해야 할 사례)
MUTANTS = [
    # ── v3 변이를 새 세대의 같은 자리에 (RM1–RM27) ──
    ("M01 -B 를 뺌 (하네스 argv · 실행기 확인) — v3 RM1", [(HAR, '        cmd = [cfg["py"], "-I", "-B", str(runner), mode]', '        cmd = [cfg["py"], "-I", str(runner), mode]'),
      (RUN, " or not sys.flags.isolated or not sys.flags.dont_write_bytecode:", " or not sys.flags.isolated:")], ["T1a"]),
    ("M02 자식 env 에서 CA 변수를 빼지 않음 — RM2", [(RUN, "        r_ca = sorted(k for k in base if k in CA_NAMES)\n", "        r_ca = []\n")], ["T1f"]),
    ("M03 그룹이 아니라 본 자식만 끊음 — RM3", [(RUN, "                os.killpg(p.pid, sig)\n            except ProcessLookupError:\n                break\n            end = time.monotonic() + wait\n            gone = False",
                                         "                os.kill(p.pid, sig)\n            except ProcessLookupError:\n                break\n            end = time.monotonic() + wait\n            gone = False")], ["T7"]),
    ("M04 S10 의 뒤 오류가 첫 원인 자리를 차지함 — RM4", [(RUN, "        rec = {\"step\": \"S10\", \"reason\": f\"{type(exc).__name__}: {str(exc)[:300]}\", \"utc\": utc(), \"t_rel\": run.rel()}\n        if run.stopped is None:",
                                                "        rec = {\"step\": \"S10\", \"reason\": f\"{type(exc).__name__}: {str(exc)[:300]}\", \"utc\": utc(), \"t_rel\": run.rel()}\n        if True:")], ["T9"]),
    ("M05 S10 의 5 s 미만 보호 끔 — RM5", [(RUN, "        if min(run.group_left(), run.total_left()) < 5.0:     # git", "        if False:     # git")], ["T12"]),
    ("M06 precheck 선행 확인 중 존재 검사만 뺌 — RM6", [(RUN, "    if not pre_ret.is_file():\n        P.append(", "    if False:\n        P.append(")], ["T2"]),
    ("M07 승인 블록의 실행기 · 하네스 · 도구 sha 대조 끔 — RM7", [(RUN, "            if at_head(rel) != blk[key] or on_disk != blk[key]:", "            if False:")], ["T4", "T34"]),
    ("M08 남은 자식 검사 끔 — RM8", [(RUN, "            if not timed_out:\n                survivors = self._kill_group(p, only_if_alive=True)",
                                  "            if False:\n                survivors = self._kill_group(p, only_if_alive=True)")], ["T8"]),
    ("M09 승인 블록의 요청서 경로 대조 끔 — RM9", [(RUN, "        if blk[\"request\"][\"path\"] != plan[\"request_rel\"]:", "        if False:")], ["T15"]),
    ("M10 하네스 정리가 실행기 하나만 침 — RM10", [(HAR, "            cur = live_descendants(me)\n            for p, e in cur.items():",
                                            "            cur = {k: v for k, v in live_descendants(me).items() if k == runner.pid}\n            for p, e in cur.items():")], ["T11", "T11b", "T11c"]),
    ("M11 child subreaper 를 두지 않음 — RM11", [(HAR, "    if not set_subreaper(True):", "    if not set_subreaper(False):")], ["T11c"]),
    ("M12 실행기가 끝난 뒤 남은 자손을 실행기 rc 로 덮음 — RM12", [(HAR, "        elif leftover:\n            rc = 126", "        elif False:\n            rc = 126")], ["T11c"]),
    ("M13 도입 커밋 블록 ↔ HEAD 블록 본문 대조 끔 — RM13", [(RUN, "            if bp_at or raw_at != raw:", "            if False:")], ["T16"]),
    ("M14 요청 커밋의 요청서 sha 대조 끔 — RM14", [(RUN, '        if g_rc.returncode != 0 or sha_bytes(g_rc.stdout) != blk["request"]["sha256"]:', "        if False:")], ["T19"]),
    ("M15 request 가 객체인지 확인을 v2 로 되돌림 — RM15", [(RUN, '    if not isinstance(blk.get("request"), dict) or not {"path", "sha256"} <= set(blk["request"]):',
                                                  '    if isinstance(blk.get("request"), dict) and not {"path", "sha256"} <= set(blk["request"]):')], ["T18"]),
    ("M15b 블록 JSON 이 객체인지 확인 끔 — RM15b", [(RUN, "    if not isinstance(blk, dict):\n        return None, [\"승인 블록이 JSON 객체가 아님\"], raw",
                                            "    if False:\n        return None, [\"승인 블록이 JSON 객체가 아님\"], raw")], ["T18b"]),
    ("M16 S10 의 보호 경로 작업트리 재대조 끔 — RM16", [(RUN, '        problems += [f"작업트리: {ln}" for ln in dirty_end]', "        problems += []")], ["T20"]),
    ("M17 커밋 제목 판정에서 run.stopped 를 뺌 — RM17", [(RUN, "        ok_so_far = not stopped and not run.stopped and not problems and not run.followups",
                                                "        ok_so_far = not stopped and not problems and not run.followups")], ["T21"]),
    ("M18 11_after_commit 의 stopped · followups 갱신 끔 — RM18", [(RUN, '    after["stopped"], after["followups"] = run.stopped, run.followups        # v3', "    pass        # v3")], ["T21"]),
    ("M19 git commit 실패를 첫 원인으로 올리지 않음 — RM19", [(RUN, '        if after["commit"]["rc"] != 0 or after["commit"]["timed_out"] or not after["commit"]["new_commit"]:', "        if False:")], ["T9b"]),
    ("M20 자식 env 에서 PYTHON* 을 빼지 않음 — RM20", [(RUN, "        r_py = sorted(k for k in base if k in PY_NAMES)\n", "        r_py = []\n")], ["T1f"]),
    ("M21 비밀값 검사에서 PIP_CERT · 프록시 값을 뺌 — RM21", [(RUN, '    vals.update({k: v for k, v in run.environ.items() if (k == "PIP_CERT" or k in PROXY_NAMES) and len(v) >= 8})', "    pass")], ["T23"]),
    ("M22 precheck 의 스테이지 검사 끔 — RM22", [(RUN, "    if staged:", "    if False:")], ["T25"]),
    ("M23 S10 의 git add 전 스테이지 검사 끔 — RM23", [(RUN, "        if pre_staged:", "        if False:")], ["T25b"]),
    ("M24 깨진 precheck 기록을 통제된 거부로 바꾸지 않음 — RM24", [(RUN, "        except (json.JSONDecodeError, UnicodeDecodeError) as exc:\n            r, out = {}, {}",
                                                      "        except ZeroDivisionError as exc:\n            r, out = {}, {}")], ["T24"]),
    ("M25 새 커밋의 변경 집합 대조 끔 — RM25", [(RUN, "        if changed != files:\n", "        if False:\n")], ["T26"]),
    ("M27 자식 정리의 KILL 뒤 대기를 timeout 없이 되돌림 — RM27", [(RUN, "            try:\n                p.wait(timeout=5.0)", "            try:\n                p.wait()")], ["T28"]),
    # ── 재구축에서 더하거나 바꾼 장치 ──
    ("N01 승인 울타리를 11 월 것으로 되돌림 (§3-5 의 2)", [(RUN, 'APPROVAL_FENCE = "```c4env-rebuild-approval"', 'APPROVAL_FENCE = "```c4env-reseal-approval"')], ["T30", "T1a"]),
    ("N02 kind 대조 끔 (§3-5 의 2)", [(RUN, '    if blk.get("kind") != APPROVAL_KIND or blk.get("decision") != "APPROVED":', '    if blk.get("decision") != "APPROVED":')], ["T32"]),
    ("N03 승인 블록의 고정 도구 칸을 필수에서 뺌 (§3-5 의 2)", [(RUN, 'BLOCK_SHA_KEYS = ("runner_sha256", "harness_sha256", "checker_sha256", "profile_sha256", "gate_sha256", "env_profile_sha256")',
                                                    'BLOCK_SHA_KEYS = ("runner_sha256", "harness_sha256", "checker_sha256")')], ["T33"]),
    ("N04 승인 블록 ↔ 고정 도구 넷 sha 대조를 뺌 (실행기 · 하네스만 · §3-5 의 2)",
     [(RUN, '        for key, rel in (("runner_sha256", plan["runner_rel"]), ("harness_sha256", plan["harness_rel"]), *plan["tools"].items()):',
       '        for key, rel in (("runner_sha256", plan["runner_rel"]), ("harness_sha256", plan["harness_rel"])):')], ["T34"]),
    ("N05 하네스: SP₀ 부모 확인을 끄고 부모까지 만듦 (§4-3 16)", [(HAR, "    if not sp.parent.is_dir():\n        return f\"SP₀ 의 부모가 없다", "    if False:\n        return f\"SP₀ 의 부모가 없다"),
                                                     (HAR, '            cfg["sp"].mkdir()                                 # 한 단계만', '            cfg["sp"].mkdir(parents=True)                                 # 한 단계만')], ["T40"]),
    ("N06 하네스: SP₀ 있음 확인을 끄고 있던 것을 씀 (§4-3 16)", [(HAR, "        if os.path.lexists(sp):", "        if False:"),
                                                   (HAR, '            cfg["sp"].mkdir()                                 # 한 단계만', '            cfg["sp"].mkdir(exist_ok=True)                                 # 한 단계만')], ["T41", "T42"]),
    ("N07 하네스: run 의 출력 폴더 확인을 v3 로 되돌림 (없으면 만듦)", [(HAR, "    if os.path.islink(sp) or not sp.is_dir() or os.path.islink(outer) or not outer.is_dir():\n        return",
                                                         "    if False:\n        return"), (HAR, "        out.mkdir()\n", "        out.mkdir(parents=True)\n")], ["T2a"]),
    ("N08 실행기: SP₀ 안이 하네스 출력 하나뿐인지 확인 끔", [(RUN, '    elif info["sp"]["entries"] != [plan["outer"].name]:', "    elif False:")], ["T44"]),
    ("N09 실행기: SP₀ 부모 확인 끔", [(RUN, '    if not info["sp"]["parent_is_dir"]:\n        P.append({"sp_parent_missing"', '    if False:\n        P.append({"sp_parent_missing"')], ["T45"]),
    ("N10 옵션 장치: S7 · S8 시작 전 Pf sha 대조 끔 (§4-4)", [(RUN, '    if got != o["profile_sha256"]:', "    if False:")], ["T50"]),
    ("N11 옵션 장치: initial_tr_radius planned 대조 끔 (§4-4)", [(RUN, '    if planned != o["planned"]:', "    if False:")], ["T52"]),
    ("N12 옵션 장치: 구현 파일 목록 대조 끔 (§4-4)", [(RUN, '    if names != sorted(o["impl_files"]):', "    if False:")], ["T53"]),
    ("N13 옵션 장치: 비교용 COBYQA_OPTIONS.json 바이트 sha 대조 끔 (§4-4)",
     [(RUN, "    P = [] if sha_bytes(b) == o[\"sha256\"] else [f\"{o['file']} sha {sha_bytes(b)[:12]}… ≠ 고정 {o['sha256'][:12]}…\"]", "    P = []")], ["T54"]),
    ("N14 S9c: 비교용 ↔ 옛 봉인 11 파일 대조 끔", [(RUN, '    if differ or not cmp["n_seal"]:', "    if False:")], ["T65", "T66"]),
    ("N15 S9a: RECORD 34 ↔ 11 월 원문 바이트 대조 끔", [(RUN, "        if differ or not b:", "        if False:")], ["T62"]),
    ("N16 D5: RECORD 밖 파일 0 · 0 확인 끔 (11 월처럼 표지만)", [(RUN, "        if k != 0:", "        if False:")], ["T63", "T64"]),
    ("N17 S8 실패 때 07_probe_diff 를 쓰지 않음 (§4-3 17)", [(RUN, "                    probe_diff(run)                              # §4-3 17", "                    pass                              # §4-3 17")], ["T60", "T61"]),
    ("N18 S9d: 게이트 보고 (ok · 대상 8) 대조 끔 (rc 만)", [(RUN, '    if not isinstance(rep, dict) or rep.get("ok") is not True or names != sorted(plan["gate_checks"]) or differ:', "    if False:")], ["T68", "T69"]),
    ("N19 S10 add 대상을 v3 처럼 봉인 폴더 + 기록으로 (§3-5 의 4)", [(RUN, '        paths = [x for x in (plan["E_rel"],) if (plan["repo"] / x).exists()]',
                                                        '        paths = [x for x in (plan["NS_rel"], plan["E_rel"]) if (plan["repo"] / x).exists()]')], ["T1b"]),
    ("N20 V3-N2: protected_changed 를 v3 처럼 커밋 뒤에 대입", [(RUN, '        after["protected_changed"] = problems                        # V3-N2', '        pass                        # V3-N2'),
                                                    (RUN, '        after["commit"]["new_commit"] = bool(head_after and head_after != head_before)\n',
                                                     '        after["commit"]["new_commit"] = bool(head_after and head_after != head_before)\n        after["protected_changed"] = problems\n')], ["R-N2a"]),
    ("N21 V3-N2: precheck · S0 의 git diff --cached rc 확인 끔", [(RUN, "    if cached.returncode != 0:                                                       # V3-N2 — 못 읽은",
                                                       "    if False:                                                       # V3-N2 — 못 읽은")], ["R-N2b"]),
    ("N22 V3-N2 (같은 꼴): precheck · S0 의 보호 경로 git status rc 확인 끔", [(RUN, "    if dirty.returncode != 0:", "    if False:")], ["R-N2b"]),
    ("N23 V3-N2: S10 의 git add 전 git diff --cached rc 확인 끔", [(RUN, "        if cached.returncode != 0:                                         # V3-N2 — index 를 못 읽으면 add",
                                                        "        if False:                                         # V3-N2 — index 를 못 읽으면 add")], ["R-N2d"]),
    ("N24 V3-N2 (같은 꼴): S10 의 보호 경로 git status rc 확인 끔", [(RUN, "        if st.returncode != 0:", "        if False:")], ["R-N2d"]),
    ("N25 V3-N3: 정리의 '이미 보냄' 키를 pid 로 되돌림", [(HAR, '                if (p, e["start"]) not in sent and signal_exact(p, e["start"], sig):\n                    sent.add((p, e["start"]))',
                                                 '                if p not in sent and signal_exact(p, e["start"], sig):\n                    sent.add(p)')], ["R-N3a"]),
    ("N26 V3-N3: prctl argtypes 를 밝히지 않음", [(HAR, "        libc.prctl.argtypes = [ctypes.c_int, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong]", "        pass")], ["R-N3b"]),
    ("N27 V3-N1: 10_porcelain_end 를 v3 처럼 일반 쓰기 (덮어씀)", [(RUN, '        write_new(run.E / "10_porcelain_end.txt", porcelain_end)',
                                                      '        (run.E / "10_porcelain_end.txt").write_text(porcelain_end, encoding="utf-8")')], ["R-N1"]),
    ("N28 W1: git 의 --no-optional-locks 를 뺌 (v3 처럼)", [(RUN, '["git", "-C", str(self.plan["repo"]), "--no-optional-locks", *args]', '["git", "-C", str(self.plan["repo"]), *args]')], ["R-W1", "T45"]),
    ("N29 고정값: 요청서 경로를 v1 로", [(RUN, '"request_rel": "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v2_20261215.md",',
                                 '"request_rel": "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v1_20261215.md",')], ["T27"]),
    ("N30 고정값: 기록 폴더 E2 를 11 월 NE 로", [(RUN, '    E = "bms-balancing/evidence/reil_c4_env_rebuild_20261215"   # E2', '    E = "bms-balancing/evidence/reil_c4_env_20261124"   # E2')], ["T27"]),
    ("N31 고정값: 옛 봉인 NS 의 보호 tree 값", [(RUN, '            NS: "26ddf79ad449eb0906cb38fd42e157d812d578df",', '            NS: "0000000000000000000000000000000000000000",')], ["T27"]),
    ("N32 고정값: 옵션 장치의 planned 를 0.1 로 (옵션 v2 값)", [(RUN, '                    "option": "initial_tr_radius", "planned": "1.0",', '                    "option": "initial_tr_radius", "planned": "0.1",')], ["T27"]),
    ("N33 고정값: S7 emit 대상을 v3 처럼 봉인 폴더로", [(RUN, '            ("S7", 180.0, [("07_emit", [V, Pf, "emit", str(PR)], py_env, "0")]),',
                                              '            ("S7", 180.0, [("07_emit", [V, Pf, "emit", NS], py_env, "0")]),')], ["T27"]),
    ("N34 하네스 고정값: 출력 폴더를 11 월 이름 (c4env18_outer) 으로", [(HAR, '"outer": sp / "c4env18r_outer",', '"outer": sp / "c4env18_outer",')], ["T27b"]),
    ("N35 S0 의 diff 바탕을 10 월 실행기로 되돌림", [(RUN, '        "base_runner_rel": "bms-balancing/scripts/reil_c4_env_reseal_run.py",',
                                           '        "base_runner_rel": "bms-balancing/evidence/reil_c4_env_20261013/00_runner.py",')], ["T27", "T1g"]),
    ("N36 비밀값 검사 대상에서 E2 를 뺌", [(RUN, "    for root in (run.E,):", "    for root in ():")], ["T9", "T23"]),
    ("N37 고정값: 보호 파일에서 환경 게이트 G 를 뺌 (§3-5 의 3)", [(RUN, '            G: "ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9",', "")], ["T27"]),
    ("N38 고정값: guarded 에서 이 세대 근거 폴더를 뺌", [(RUN, '"bms-balancing/evidence/reil_c4_env_rebuild_selftest_20261215"],', "],")], ["T27"]),
]


def sweep_markers(salt: str) -> list:
    found = []
    for base in MARKERS:
        mk = base + salt
        if subprocess.run(["pgrep", "-f", mk], capture_output=True).returncode == 0:
            found.append(mk)
            subprocess.run(["pkill", "-9", "-f", mk], capture_output=True)
    return found


def failed_ids(stdout: str) -> list:
    out = []
    for ln in stdout.splitlines():
        if ln.startswith("FAIL "):
            out += ln.split()[1].split(",")
    return out


def one(tmp: Path, i: int, name: str, edits, must, repo: Path, control: bool) -> tuple[bool, str]:
    salt = f"{i:03d}"
    work = tmp / f"m{i}"
    work.mkdir()
    try:
        L.make_mirror(repo, work / "code", edits)
    except (ValueError, OSError) as exc:
        return False, f"FAIL {name} — 거울을 만들지 못함: {exc}"
    before = sweep_markers(salt)
    env = dict(os.environ)
    env["TMPDIR"] = str(work)
    r = subprocess.run([sys.executable, "-I", "-B", str(HERE / "selftest_runner.py"), "--code-root", str(work / "code"), "--salt", salt],
                       cwd=str(HERE), capture_output=True, text=True, timeout=1500, env=env)
    failed = failed_ids(r.stdout)
    last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
    ok = (r.returncode == 0 and not failed) if control else (r.returncode == 1 and all(x in failed for x in must))
    after = sweep_markers(salt)
    L.assert_sp0_absent(name)
    return ok, (f"{'PASS' if ok else 'FAIL'} {name} — selftest_runner rc {r.returncode} · {last} · FAIL 사례 {failed} · 기대 {must}"
                f" · 정리한 표지 (앞 {before} · 뒤 {after})" + ("" if ok or not r.stderr.strip() else f" · stderr 끝 {r.stderr.strip()[-300:]!r}"))


def main() -> int:
    ap = argparse.ArgumentParser(description="재구축 실행기 · 하네스 변이 증명")
    ap.add_argument("--repo", type=Path, required=True)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--only", default="", help="쉼표로 고른 변이 이름 머리 (개발용)")
    a = ap.parse_args()
    L.assert_sp0_absent("시작")
    print(f"selftest_runner sha256 {L.sha(HERE / 'selftest_runner.py')} · sandbox_lib sha256 {L.sha(HERE / 'sandbox_lib.py')} · "
          f"repro_v3_findings sha256 {L.sha(HERE / 'repro_v3_findings.py')}", flush=True)
    print(f"runner {RUN} sha256 {L.sha(a.repo / RUN)} · harness {HAR} sha256 {L.sha(a.repo / HAR)} · jobs {a.jobs}", flush=True)
    todo = [(i + 1, m) for i, m in enumerate(MUTANTS) if not a.only or m[0].split()[0] in a.only.split(",")]
    results = {}
    lock = threading.Lock()
    with tempfile.TemporaryDirectory(prefix="rebuild_mut_") as tmp:
        tmp = Path(tmp)
        ok0, line0 = one(tmp, 0, "RM0 변이 없음 (대조군)", [], [], a.repo, True)
        print(line0, flush=True)
        results[0] = (ok0, line0)

        def job(item):
            i, (name, edits, must) = item
            ok, line = one(tmp, i, name, edits, must, a.repo, False)
            with lock:
                print(line, flush=True)
            return i, ok, line

        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, a.jobs)) as ex:
            for i, ok, line in ex.map(job, todo):
                results[i] = (ok, line)
    bad = [results[i][1].split(" — ")[0] for i in sorted(results) if not results[i][0]]
    n = len(results)
    print("── 정리 (변이 번호 순) ──")
    for i in sorted(results):
        print(("✔ " if results[i][0] else "✘ ") + results[i][1].split(" — ")[0])
    print(f"재구축 실행기 · 하네스 변이 증명: {n - len(bad)} / {n} 기대대로 (대조군 1 + 변이 {n - 1} · 변이 잡힘 {sum(results[i][0] for i in results if i)} / {n - 1})")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
