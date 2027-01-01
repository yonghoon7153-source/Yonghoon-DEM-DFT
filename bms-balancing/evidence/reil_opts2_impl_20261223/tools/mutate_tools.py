"""단계 도구의 변이 증명 (M0) — 도구의 확인을 하나씩 망가뜨린 사본에서, 그것을 보는 시나리오가 '다름' 이 되는지 본다. 원본은 고치지 않는다.
usage: /usr/bin/python3.11 -I -B mutate_tools.py    rc 0 = 바꾸지 않은 사본은 모두 같음이고, 망가뜨린 것은 모두 알아챔
"""
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REAL = HERE.parents[2]
RUN, CHECK, LONG = "run_stage.py", "check_records.py", "run_m8.py"
MUTATIONS = [  # 파일 · 지금 글 · 망가뜨린 글 · 알아채야 하는 시나리오의 앞머리
    (RUN, "if timed_out or rc is None or rc < 0:", "if timed_out:", None),                          # 신호로 끝난 것은 종료 값이 0 이 아니라 뒤에서도 보류다
    (RUN, "if timed_out or rc is None or rc < 0:", "if False:", "게이트 late"),
    (RUN, "    if rc == 2:\n", "    if rc == 22:\n", "게이트 rc2"),
    (RUN, "    if real:  ", "    if False:  ", "게이트 rc1"),
    (RUN, "    if real:  ", "    if real and rc != 3:  ", "게이트 rc3_mixed"),
    (RUN, '''for code in found if code != "TOOL_ERROR"''', '''for code in found''', "게이트 rc3"),
    (RUN, '''    if rep.get("tool_sha256") not in (tool_sha, None):''', '''    if False:''', "게이트 other_tool"),
    (RUN, '''    if "tool_error" in rep:''', '''    if False:''', None),                                     # 같은 답이 다음 줄에서도 나온다 — 알아챌 수 없는 것으로 적어 둔다
    (RUN, '''rep.get("kind") == "C4A_ENV_GATE" and''', "", "게이트 other_kind"),
    (RUN, '''rep.get("tool_sha256") == tool_sha and''', "", "게이트 no_tool"),
    (RUN, '''set(checks) == set(CHECKS)''', '''set(checks) >= set(CHECKS)''', "게이트 nine_checks"),
    (RUN, '''set(checks) == set(CHECKS)''', '''set(checks) <= set(CHECKS)''', "게이트 seven_checks"),
    (RUN, '''if found or not shape:''', '''if not shape:''', "게이트 rc0_with_a_tool_error"),
    (RUN, '''rc == 0 and rep.get("ok") is True''', '''rep.get("ok") is True''', "게이트 rc1_nothing_wrong"),
    (RUN, '''rc == 0 and rep.get("ok") is True''', '''rc == 0''', "게이트 rc0_not_ok"),
    (RUN, '''c["ok"] is True and c["n_problems"] == 0''', '''c["ok"] is True''', "게이트 rc0_count_only"),
    (RUN, '''    for rel, want in p["identities"].items():''', '''    for rel, want in list(p["identities"].items())[:3]:''', "네 식별 가운데 하나가 다름"),
    (RUN, '''    bad = identity_problems(p)\n    if bad:''', '''    bad = identity_problems(p)\n    if False:''', "네 식별"),
    (RUN, '''    if os.path.lexists(p["ev"] / "STOP.json"):''', '''    if False:''', "멈춤 표지가 있음"),
    (RUN, '''    if os.path.lexists(out) or any(''', '''    if any(''', "같은 이름의 기록이 있음"),
    (RUN, '''    if os.path.lexists(out) or any((p["ev"] / "gates").glob(f"{name}.*")):''', '''    if os.path.lexists(out):''', "같은 이름의 기록이 있음"),
    (RUN, '''        if before.get("ok") is not True:''', '''        if False:''', "앞 단계의 기록이 없음"),
    (RUN, '''        if not (p["ev"] / spec["after"] / "end.json").is_file():''', '''        if False:''', "앞 단계의 기록이 없음"),
    (RUN, '''    if state["changed"]:''', '''    if False:''', "깨끗한 커밋이 아님"),
    (RUN, '''.splitlines() + hidden''', '''.splitlines()''', "깨끗한 커밋이 아님"),
    (RUN, '''        if pinned_problems(p):''', '''        if False:''', "M1 에서 고정한 바이트와 다름"),
    (RUN, '''    if (p["ev"] / "m1/M1.json").is_file() and pinned_problems(p):''', '''    if False:''', "M1 에서 고정한 바이트와 다름"),
    (RUN, '''    return None if got == p["callcount_sha"] else''', '''    return None if True else''', "`-B` 를 더하기 전"),
    (RUN, '''    if not whole and any(w.endswith(".py") for w in paths)''', '''    if any(w.endswith(".py") for w in paths)''', None),       # 폴더만 준 것은 파일이 없는 것과 같은 길로 걸린다
    (RUN, '''any(w.endswith(".py") for w in paths) and not any(''', '''not any(''', "`-B` 를 더하기 전"),
    (RUN, '''("시간 상한을 넘김", end["timed_out"])''', '''("시간 상한을 넘김", False)''', "시간을 넘긴 개발 실행"),
    (RUN, '''("남은 자손 프로세스", end["descendants"])''', '''("남은 자손 프로세스", False)''', "남은 자손 프로세스"),
    (RUN, '''.prctl(36, 1, 0, 0, 0) != 0''', '''.prctl(36, 0, 0, 0, 0) != 0''', "남은 자손 프로세스"),
    (RUN, '''end["rc"] != start["expect_rc"])''', '''False)''', "종료 값이 기대와 다른"),
    (RUN, '''("글꼴 캐시가 바뀜", start["mpl_before"] is not None''', '''("글꼴 캐시가 바뀜", False''', "글꼴 캐시가 실행 앞에"),
    (RUN, '''    if n > DEV_MAX:''', '''    if n > DEV_MAX + 1:''', "개발 실행 21 번째"),
    (RUN, '''    if limit <= 0:''', '''    if limit < -1e9:''', "누적 60 분 초과"),
    (RUN, '''else start.get("limit_s", DEV_ONE_S)''', '''else 0.0''', "끝 기록이 없는 개발 폴더"),
    (RUN, '''else start.get("limit_s", DEV_ONE_S)''', '''else start.get("limit_s", 0.0)''', "시작 기록조차 없는"),
    (RUN, '''index != list(range(1, len(index) + 1)) or folders != want or gates''', '''index != list(range(1, len(index) + 1)) or gates''', "지우거나 건너뛴"),
    (RUN, '''index != list(range(1, len(index) + 1)) or folders != want or gates''', '''folders != want or gates''', "지우거나 건너뛴"),
    (RUN, ''' or gates != [f"dev_{w}" for w in want]:''', ''':''', "`gates/` 에만 남은"),
    (RUN, '''    elif left <= 0:''', '''    elif False:''', "게이트가 남은 시간을 다 쓴"),
    (RUN, '''not math.isfinite(spent) or spent < 0''', '''spent < 0''', "음수나 유한하지 않은"),
    (RUN, '''not math.isfinite(spent) or spent < 0''', '''not math.isfinite(spent)''', "음수나 유한하지 않은"),
    (RUN, '''type(spent) not in (int, float) or''', '''isinstance(spent, str) or''', "음수나 유한하지 않은"),
    (RUN, '''    if kind == "venv" and any(w.startswith("emit")''', '''    if False and any(w.startswith("emit")''', "개발 실행의 emit"),
    (RUN, '''    if gate["verdict"] != "pass":\n        stop(p, name, gate["verdict"], gate["why"])\n        rc = 3''', '''    if gate["verdict"] == "void":\n        stop(p, name, gate["verdict"], gate["why"])\n        rc = 3''', "게이트 rc3"),
    (RUN, '''json.dumps({"n": n, "utc": utc()''', '''json.dumps({"n": n + 1, "utc": utc()''', "처음부터 끝까지"),
    (CHECK, '''    if verdict != "pass":\n''', '''    if False:\n''', "기록: 게이트의 원문이 통과가 아닌데"),
    (CHECK, '''(len(raw), S.sha(raw)) == (told["bytes"], told["sha256"])''', '''True''', "기록: 게이트의 원문을 통과로"),
    (CHECK, '''start.get("argv") != spec["argv"]() or''', '''''', "기록: 시작 기록의 명령이 다름"),
    (CHECK, '''        if start.get("env") != env:''', '''        if False:''', "기록: 시작 기록의 환경이 다름"),
    (CHECK, '''    if start["tree"]["staged"] != [] or end.get("staged_after") != []:''', '''    if start["tree"]["staged"] != []:''', "기록: 인덱스에"),
    (CHECK, '''or times != sorted(times)''', '''''', "기록: 띄운 것이"),
    (CHECK, '''or end["elapsed_s"] > start["limit_s"] + 1''', '''''', "기록: 시간 상한을 넘긴"),
    (CHECK, '''end.get("killed_by") != [] or end.get("descendants") != []''', '''end.get("killed_by") != []''', "기록: 자손이 남은"),
    (CHECK, '''(calls / "NODEIDS_A.txt").read_bytes() != want or''', '''''', "기록: 수집한 이름 하나가"),
    (CHECK, '''            if have != want:''', '''            if have and have[0] != want[0]:''', "기록: RED 의 난 줄이"),
    (CHECK, '''            if have != want:''', '''            if have and have[1:] != want[1:]:''', None),       # 결과만 보지 않는 것 — 예외형이 함께 다르므로 알아챌 수 없다
    (CHECK, '''        if row.get("key") is not None and''', '''        if False and''', "기록: RED 의 칸의 이름이"),
    (CHECK, '''    if rc != 0 or head.get("exitstatus") != 0''', '''    if rc != 0''', "GREEN: 적힌 종료 값이 1"),
    (CHECK, '''calls.get("items") != ids or''', '''set(calls.get("items")) != set(ids) or''', "GREEN: 이름 중복"),
    (CHECK, '''    if set(results) != set(ids):''', '''    if False:''', None),                                    # 결과가 없는 이름은 '셋이 모두' 에서도 걸린다
    (CHECK, '''set(results.get(n, {})) != {"setup", "call", "teardown"} or''', '''''', "GREEN: 정리 단계가"),
    (CHECK, '''v.get("outcome") != "passed" or''', '''''', None),                                               # 떨어진 것에는 예외형이 함께 있다
    (CHECK, '''calls.get("stopped", "") is not None or''', '''''', "GREEN: 중단 까닭이"),
    (CHECK, '''calls.get("not_run") != [] or calls.get("stopped", "")''', '''calls.get("stopped", "")''', "GREEN: 돌지 않은"),
    (CHECK, '''    if wrong:''', '''    if False:''', "GREEN: 다른 폴더에"),
    (CHECK, '''        if not told or told != have:''', '''        if not told:''', "GREEN: 호출 원장"),
    (CHECK, '''or any(v != four[0] for v in four)''', '''''', "GREEN: 첫 인자가"),
    (CHECK, '''    if n != N_POINTS or Counter(''', '''    if False and Counter(''', None),                          # 점 하나가 빠지면 호출 수와도 다르다
    (CHECK, '''calls["collect"]["skips"] != p.get("skipped", SKIPPED)''', '''False''', "GREEN: 건너뛴"),
    (CHECK, '''    if (start.get("kind"), start.get("run"), end.get("kind"), end.get("run")) != ''', '''    if False and () != ''', None),      # 바꿔친 개발 기록은 명령과 게이트의 이름에서도 걸린다
    (CHECK, '''if sorted(k for k in b if a.get(k) != b[k]) != sorted(SEAL):''', '''if False:''', None),        # 설명 안 된 차이로도 걸린다
    (CHECK, '''    if read(p["ev"] / "m5/W1_DIFF.json") != seal_difference(old, new):''', '''    if False:''', "기록: 차이표에"),
    (CHECK, '''if last_line(p, name) == "check OK"''', '''if True''', "기록: check 가"),
    (CHECK, '''    out = [f"고치면 안 되는 자리가''', '''    out = [] and [f"고치면 안 되는 자리가''', "기록: 바꾸면 안 되는"),
    (CHECK, '''if x.startswith("??")]''', '''if False]''', "기록: 바꾸면 안 되는 새"),
    (CHECK, '''        out += [f"M1 에서 고정한 바이트와''', '''        out += [] and [f"M1 에서 고정한 바이트와''', "기록: M1 뒤에"),
    (CHECK, '''["started_utc"] >= done else''', '''["started_utc"] else''', "기록: 끝 게이트가 GREEN"),
    (CHECK, '''        out = gate_problems(p, "end", None)''', '''        out = []''', "기록: 끝 게이트의 원문이"),
    (CHECK, '''    if len(index) > S.DEV_MAX or used > S.DEV_TOTAL_S:''', '''    if len(index) > S.DEV_MAX:''', "기록: 개발 실행의 합이"),
    (CHECK, '''        if start.get("argv") != line["argv"]:''', '''        if False:''', "기록: 개발 실행의 명령이"),
    (CHECK, '''        out += [f"dev/{k}: {x}" for x in''', '''        out += [] and [f"dev/{k}: {x}" for x in''', "기록: 개발 실행의 게이트가"),
    (LONG, "LIMIT_S = 28800", "LIMIT_S = 15000", "M8 을 승인한"),
    (LONG, '''if k == "m8" else v''', '''if k in ("m7", "m8") else v''', "M8 을 승인한"),
    (LONG, "dict(v, limit_s=LIMIT_S)", "dict(v, limit_s=LIMIT_S, expect_rc=1)", "M8 을 승인한"),
    (LONG, '''if argv not in ([], ["--detach"]):''', "if False:", None),                                # 다른 인자는 뒤의 단계 실행기도 같은 값으로 거부한다
    (CHECK, "return M8.approved(S.production_plan())", "return S.production_plan()", "M8 의 상한"),
]


def one(job):
    k, (name, old, new, scene) = job
    with tempfile.TemporaryDirectory(prefix="opts2_mutate_") as tmp:
        tools = Path(tmp) / "bms-balancing/evidence/reil_opts2_impl_20261223/tools"
        tools.mkdir(parents=True)
        (Path(tmp) / "bms-balancing/reil_c6_rebuild_20261124").symlink_to(REAL / "reil_c6_rebuild_20261124")
        (tools.parents[1] / "reil_opts2_impl_request_20261223").symlink_to(REAL / "evidence/reil_opts2_impl_request_20261223")
        for n in (RUN, CHECK, LONG, "selftest.py"):
            shutil.copyfile(HERE / n, tools / n)
        if old is not None:
            text = (tools / name).read_text(encoding="utf-8")
            assert text.count(old) == 1, (k, text.count(old), old)
            (tools / name).write_text(text.replace(old, new), encoding="utf-8")
        words = [scene] if scene else ["게이트", "GREEN", "기록"]
        r = subprocess.run(["/usr/bin/python3.11", "-I", "-B", str(tools / "selftest.py"), *words], capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", "HOME": "/root", "LANG": "C.UTF-8", "TMPDIR": tmp})
        hit = [x for x in r.stdout.splitlines() if x.startswith("다름")]
        return k, name, old, scene, r.returncode, hit, r.stderr[-300:]


def main():
    jobs = [(0, (RUN, None, None, "처음부터"))] + list(enumerate(MUTATIONS, 1))
    with ThreadPoolExecutor(4) as pool:
        rows = list(pool.map(one, jobs))
    fine = True
    for k, name, old, scene, rc, hit, err in rows:
        want = 0 if old is None or scene is None else 1
        good = rc == want and (bool(hit) == bool(want)) and not err
        fine &= good
        print(f"{'같음' if good else '다름'} {k:02d} {name if old else '바꾸지 않은 사본'} · {'' if old is None else ' '.join(old.split())[:110]} — "
              + ("rc 0" if old is None else f"알아챌 수 없는 것 (까닭은 이 파일에 적음) · 떨어진 것 {len(hit)}" if scene is None else f"{hit[0][:150] if hit else '알아채지 못함'}") + (f" · {err}" if err else ""))
    print(f"망가뜨린 것 {len(MUTATIONS)} — 알아챈 것 {sum(1 for r in rows[1:] if r[3] and r[5])} · 알아챌 수 없다고 적어 둔 것 {sum(1 for r in rows[1:] if r[3] is None)} · {'모두 기대대로' if fine else '기대와 다른 것이 있다'}")
    return 0 if fine else 1


if __name__ == "__main__":
    sys.exit(main())
