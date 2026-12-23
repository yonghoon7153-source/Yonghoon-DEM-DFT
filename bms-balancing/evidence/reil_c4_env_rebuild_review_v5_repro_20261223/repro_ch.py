"""주 세션 확인 (2026-12-23 · Codex v5 회신 [C] 의 CH-IF1 · CH-IF2 · CH-N1 · CH-N2 와 agy 회신 [A] 의 CH-N1 — 우리 글이 코드 · 기록과 맞는지) — v5 실행기 · 하네스 (고치지 않은 사본) 와
v5 근거 폴더의 시험 틀 (sandbox_lib.py) 로 임시 샌드박스에서만 돌린다. 진짜 저장소는 읽기만 · 옛 경로 SP₀ 를 만들지 않음 · 재구축 실행 아님 (단계는 모두 가짜 명령).
검토자가 준 코드는 없다 (정적 반례를 우리가 샌드박스로 옮긴 것). 하네스를 프로세스로 부르는 칸도 샌드박스 cfg 로만 부른다 (운영 cfg 는 부르지 않는다).
usage: python3.11 -I -B repro_ch.py REPO WORKDIR   (WORKDIR = 있는 빈 폴더 · 저장소 밖)"""
import importlib.util, json, os, subprocess, sys, tempfile
from pathlib import Path

REPO, WORK = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
EV = REPO / "bms-balancing/evidence/reil_c4_env_rebuild_selftest_v5_20261222"


def load(p, n):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


L = load(EV / "sandbox_lib.py", "sandbox_lib")
REQ = "bms-balancing/docs/REQ.md"                                  # 샌드박스의 요청서 (계획의 request_rel)


def show(tag, **k):
    print("  " + tag + " · " + " · ".join(f"{a}={v}" for a, v in k.items()), flush=True)


def state(sb):
    """실행기가 남긴 상태 칸 (없는 칸은 '키 없음')."""
    p = sb["R"] / "11_after_commit.json"
    a = L.jload(p)
    if a is None:
        return {"기록": "없음" if not p.exists() else f"읽히지 않음 ({p.stat().st_size} B)"}
    c = a["commit"]
    get = lambda k: c[k] if k in c else "키 없음"
    st = get("real_index_staged_after")
    return {"기록": "온전", "ok": a["ok"], "publish_state": get("publish_state"), "reset": get("real_index_reset"), "e2_left": get("real_index_e2_left"),
            "staged_after": f"목록 {len(st)}" if isinstance(st, list) else st}


def stop_of(sb):
    s = L.jload(sb["E"] / "STOP.json") or {}
    return f"{s.get('step')}: {str(s.get('reason'))[:130]!r}" if s else None


DRIVER = '''import importlib.util, json, sys
from pathlib import Path
d = json.loads(Path(__file__).with_name("driver.json").read_text(encoding="utf-8"))
cfg = d["cfg"]
for k in ("repo", "outer", "sp"):
    cfg[k] = Path(cfg[k])
root = str(Path(__file__).resolve().parent)
assert all(str(cfg[k].resolve()).startswith(root + "/") for k in ("outer", "sp")) and root.startswith(d["work"] + "/"), "샌드박스 밖 — 부르지 않는다"
s = importlib.util.spec_from_file_location("harness_copy", d["har"]); H = importlib.util.module_from_spec(s); s.loader.exec_module(H)
if d["fail_write"]:
    real = H.write_new
    def boom(dir_fd, name, data):
        if name == "outer_return.json":
            raise OSError(28, "No space left on device")
        return real(dir_fd, name, data)
    H.write_new = boom
sys.exit(H.main([d["mode"]], cfg=cfg))
'''


def harness_process(sb, har, mode, *, out, fail_write=False):
    """하네스를 진짜 프로세스로 (종료 상태를 보려고) — 샌드박스 cfg 만. out = 'ok' (받음) · 'full' (/dev/full — 늘 ENOSPC) · 'pipe' (읽는 쪽이 닫힌 파이프)."""
    L.assert_sp0_absent("harness_process 앞")
    drv = sb["root"] / "driver.py"
    drv.write_text(DRIVER, encoding="utf-8")
    cfg = {k: (str(v) if isinstance(v, Path) else v) for k, v in sb["cfg"].items()}
    (sb["root"] / "driver.json").write_text(json.dumps({"cfg": cfg, "har": str(har), "mode": mode, "fail_write": fail_write, "work": str(WORK)}), encoding="utf-8")
    if out == "full":
        fo = open("/dev/full", "wb")
    elif out == "pipe":
        r, w = os.pipe(); os.close(r); fo = os.fdopen(w, "wb")
    else:
        fo = subprocess.PIPE
    p = subprocess.run([L.PY, "-I", "-B", str(drv)], stdout=fo, stderr=subprocess.PIPE, text=True, timeout=120)
    if out != "ok":
        fo.close()
    L.assert_sp0_absent("harness_process 뒤")
    return p


with tempfile.TemporaryDirectory(prefix="ch_", dir=WORK) as td:
    td = Path(td); code = td / "code"; (td / "sb").mkdir()
    shas = L.make_mirror(REPO, code, target="new")
    print("runner", shas[L.NEW_RUN][:16], "harness", shas[L.NEW_HAR][:16], subprocess.run(["git", "--version"], capture_output=True, text=True).stdout.strip())
    H = load(code / L.NEW_HAR, "harness_new")
    mk = lambda n, **k: L.sandbox("new", td / "sb", code, n, **k)
    pre_info = lambda sb: (L.jload(sb["cfg"]["outer"] / "precheck/stdout.log") or {})

    print("\n== CH-IF1 (1) 요청서의 작업트리 사본만 바뀜 (스테이지 · 커밋 안 함) — 대조: 바뀐 것 없음 · 같은 변경을 스테이지 · 실행기 파일 · 보호 파일")
    for tag, rel, stage in (("바뀐 것 없음", None, False), ("요청서만", REQ, False), ("요청서 + 스테이지", REQ, True), ("하네스 파일", L.NEW_HAR, False), ("보호 파일", "bms-balancing/protB.txt", False)):
        sb = mk("if1_1")
        if rel:
            with open(sb["repo"] / rel, "a", encoding="utf-8") as f:
                f.write("\n# 한 줄 더 (시험)\n")
            if stage:
                L.git(sb["repo"], "add", rel)
        rp = L.harness(H, sb, "precheck"); o = pre_info(sb)
        extra = {}
        if rp == 0:
            rc = L.harness(H, sb, "run")
            extra = {"run_rc": rc, "ok": state(sb).get("ok"), "커밋이 바꾼 파일": "E2 뿐" if all(x.startswith(L.E_NEW + "/") for x in L.committed(sb)) else "E2 밖 있음"}
        show(tag, precheck_rc=rp, 문제=len(o.get("problems") or []), status_줄=(o.get("info") or {}).get("porcelain_lines"), **extra)

    print("\n== CH-IF1 (2) 같은 커밋의 다른 가지 (sideX) 로 HEAD 를 옮김 — 언제 옮기면 무엇이 막나")
    sw = lambda repo, br: f"env -u GIT_INDEX_FILE /usr/bin/git -C '{repo}' symbolic-ref HEAD {br}"
    mkbr = lambda repo, at: f"env -u GIT_INDEX_FILE /usr/bin/git -C '{repo}' branch sideX {at}"          # sideX = 승인 커밋 (묶은 HEAD) 자리
    # 단계 (S9 의 마지막 자식) 는 저장소 밖 명령이라, 전환은 가짜 git 의 정해진 하위 명령 앞 · 뒤에 넣는다 — S10 의 첫 git = rev-parse HEAD
    cases = {
        "S10 의 첫 git 앞에서 옮기고 그대로 둠": ("*' rev-parse HEAD'", "before", None),
        "S10 의 첫 git 앞에서 옮기고 commit-tree 앞에서 되돌림": ("*' rev-parse HEAD'", "before", "*' commit-tree '*"),
        "update-ref 바로 앞에서 옮김 (T105 꼴)": ("*' update-ref '*", "before", None),
        "맞춤 (reset) 바로 앞에서 옮김 — 게시 뒤 읽기 다음": ("*' reset -q '*", "before", None),
        "관측 (diff --cached) 바로 뒤에서 옮김 — 마지막 git 다음": ("*' diff --cached --name-only --no-renames -z'", "after", None),
    }
    for tag, (when, side, back) in cases.items():
        sb = mk("if1_2"); repo = sb["repo"]; br = L.git(repo, "symbolic-ref", "HEAD"); flag = sb["root"] / "on"; done = sb["root"] / "done"
        go = f"if [ -e '{flag}' ] && [ ! -e '{done}' ]; then : > '{done}'; {mkbr(repo, sb['head0'])}; {sw(repo, 'refs/heads/sideX')}; fi"
        body = "case \"$*\" in\n"
        if side == "before":
            body += f"  {when}) {go} ;;\n"
        else:
            body += f"  {when}) if [ -z \"$GIT_INDEX_FILE\" ]; then /usr/bin/git \"$@\"; r=$?; {go}; exit $r; fi ;;\n"
        if back:
            body += f"  {back}) if [ -e '{done}' ]; then {sw(repo, br)}; fi ;;\n"
        body += "esac\n"
        L.fake_bin(sb, git_body=body)
        rp = L.harness(H, sb, "precheck")
        # S0 는 정상으로 지나고 S10 에서만 옮긴다 — 마지막 단계 (09d) 가 끝난 자리에서 표지를 켠다 (S0 에도 rev-parse HEAD 가 있다)
        L.edit_plan(sb, lambda plan: plan["groups"][-1][2][-1].__setitem__(1, plan["groups"][-1][2][-1][1][:2] + ["-c", f"open({str(flag)!r}, 'w').close()\n" + plan["groups"][-1][2][-1][1][3]] + plan["groups"][-1][2][-1][1][4:]))
        rc = L.harness(H, sb, "run")
        a = L.jload(sb["R"] / "11_after_commit.json") or {}
        c = a.get("commit") or {}
        head0, now = sb["head0"], L.git(repo, "rev-parse", br)
        human = bool(c.get("new_sha")) and c.get("new_sha") == now == L.git(repo, "rev-parse", "HEAD")            # §E-3 6 의 'new_sha = 가지 값 = HEAD'
        show(tag, precheck_rc=rp, run_rc=rc, 묶은_가지="새 커밋" if now != head0 else "그대로", HEAD_의_가지=L.git(repo, "symbolic-ref", "HEAD").split("/")[-1], 사람_확인_sha_일치=human, **{k: v for k, v in state(sb).items() if k != "기록"})
        print("      첫 원인: " + str(stop_of(sb)) + (f" · S10 시작 HEAD = 묶은 HEAD: {c.get('head_at_s10_start') == c.get('expected_head')}"), flush=True)

    print("\n== CH-IF1 (3) 저장소 설정의 칸 하나씩 — 무엇이 시작을 막나 (precheck)")
    for key in ("filter.zz.smudge", "filter.zz.clean", "filter.zz.process", "diff.zz.textconv", "diff.zz.command", "filter.zz.required"):
        sb = mk("if1_3"); L.git(sb["repo"], "config", key, "cat" if key != "filter.zz.required" else "false")
        rp = L.harness(H, sb, "precheck"); o = pre_info(sb)
        show(key, precheck_rc=rp, 이름이_거부문에=key in str(o.get("problems")))

    print("\n== CH-IF2 (a) 11_after_commit.json 은 다 썼는데 그 뒤 마지막 로그 한 줄 ('S10 done') 만 쓰지 못함")
    pre = ("import sys as _s\nclass _O:\n    def __init__(self, r): self._r = r\n"
           "    def write(self, t):\n        if 'S10 done' in t:\n            raise OSError(28, 'No space left on device')\n        return self._r.write(t)\n"
           "    def __getattr__(self, n): return getattr(self._r, n)\n_s.stdout = _O(_s.stdout)\n")
    for tag, p in (("대조 (다 씀)", ""), ("마지막 로그만 실패", pre)):
        sb = mk("if2_a"); (sb["root"] / "run_wrapper.py").write_text(L.wrapper(p) if p else L.WRAPPER, encoding="utf-8")
        rp = L.harness(H, sb, "precheck"); rc = L.harness(H, sb, "run")
        o = L.jload(sb["cfg"]["outer"] / "run/outer_return.json") or {}
        err = L.read_text(sb["cfg"]["outer"] / "run/stderr.log")
        line = [x for x in err.splitlines() if x.startswith("S10 의 기록 쓰기가 예외로")]
        show(tag, precheck_rc=rp, 하네스_rc=rc, 바깥_기록_rc=o.get("rc"), rc_runner=o.get("rc_runner"), 손_확인_안내=bool(o.get("manual_check")), **state(sb))
        if line:
            print("      stderr 끝 줄: " + repr(line[-1][:330]), flush=True)

    print("\n== CH-IF2 (b) (c) 하네스 프로세스의 종료 상태 — 바깥 기록 · 마지막 요약 줄이 따로 · 함께 실패 (가짜 실행기 rc 0)")
    for fail_write in (False, True):
        for out in ("ok", "full", "pipe"):
            sb = mk("if2_b", fake_runner="print('fake ok')\n"); L.pre_outer(sb)
            p = harness_process(sb, code / L.NEW_HAR, "run", out=out, fail_write=fail_write)
            f = sb["cfg"]["outer"] / "run/outer_return.json"; o = L.jload(f)
            show(f"바깥 기록 {'실패' if fail_write else '씀'} · 요약 줄 {'씀' if out == 'ok' else '실패 (' + out + ')'}", 종료_상태=p.returncode,
                 바깥_기록="없음" if not f.exists() else f"있음 (rc {o.get('rc')} · manual_check {'null' if o.get('manual_check') is None else '있음'})",
                 stderr_안내="push 하지 않는다" in p.stderr, traceback="Traceback" in p.stderr)

    print("\n== CH-IF2 (d) real_index_staged_after 의 세 꼴 — 정상 · 관측 실패 · 관측까지 가지 않음 (맞춤 실패)")
    ur = "/usr/bin/git \"$@\"; r=$?; : > '{f}'; exit $r"
    for tag, body in (("정상", ""), ("관측 실패", "  *\" update-ref \"*) " + ur + " ;;\n  *\" diff --cached --name-only --no-renames -z\") if [ -e '{f}' ]; then echo boom >&2; exit 1; fi ;;\n"),
                      ("맞춤 실패 (관측 미도달)", "  *\" reset -q \"*) echo boom >&2; exit 1 ;;\n")):
        sb = mk("if2_d"); f = sb["root"] / "ur.done"
        L.fake_bin(sb, git_body=("case \"$*\" in\n" + body.replace("{f}", str(f)) + "esac\n") if body else "")
        rp = L.harness(H, sb, "precheck"); rc = L.harness(H, sb, "run")
        show(tag, run_rc=rc, **state(sb))

    print("\n== CH-N2 (1) 실행기의 git 호출마다 '시스템 · 사용자 설정을 닫는 env' 가 있었나 (정상 precheck + run 한 번)")
    sb = mk("n2"); envlog = sb["root"] / "env.log"
    L.fake_bin(sb, git_body=f"printf '%s|%s|%s\\n' \"${{GIT_CONFIG_NOSYSTEM-없음}}\" \"${{GIT_CONFIG_GLOBAL-없음}}\" \"$*\" >> '{envlog}'\n")
    rp = L.harness(H, sb, "precheck"); rc = L.harness(H, sb, "run")
    rows = [r.split("|", 2) for r in L.read_text(envlog).splitlines()]
    opened = [r[2].split("log.showSignature=false ", 1)[-1][:60] for r in rows if (r[0], r[1]) != ("1", "/dev/null")]
    show("호출", precheck_rc=rp, run_rc=rc, 전체=len(rows), 닫힘=len(rows) - len(opened), 열림=len(opened))
    for x in opened:
        print("      열림: " + x.replace(str(sb["root"]), "<샌드박스>"), flush=True)

    print("\n== CH-N2 (2) 운영 계획의 단계 argv — '-B' 가 있나 (계획을 읽기만 · 실행 0)")
    plan = load(code / L.NEW_RUN, "runner_new").production_plan()
    for g in plan["groups"]:
        for k in g[2]:
            show(g[0], 단계=k[0], 시작=Path(k[1][0]).name if k[1][0].startswith("/usr") else "venv python", I="-I" in k[1][:4], B="-B" in k[1][:4], DONTWRITE=k[2].get("PYTHONDONTWRITEBYTECODE"))
    show("S0", 단계="bundled", 시작="python3.11", I="-I" in plan["s0"]["bundled"][:4], B="-B" in plan["s0"]["bundled"][:4])

print("\n== CH-N1 (1) v5 근거 폴더의 실행 기록 (meta) 에 무엇이 몇 번 적혀 있나 (읽기만)")
rows = {}
for f in sorted(EV.glob("*.meta.txt")):
    lines = f.read_text(encoding="utf-8").splitlines()
    if any(x.startswith("start_utc") for x in lines):              # 실행 기록 (diff 를 만든 기록 둘은 저장소 상태를 적지 않는다)
        rows[f.name] = tuple(sum(x.startswith(k) for x in lines) for k in ("repo_head", "repo_head_end", "repo_start", "repo_end", "repo_code_same"))
        heads = {x.split()[1] for x in lines if x.startswith("repo_head:")}
show("실행 기록", 개수=len(rows), 칸_수_꼴=sorted(set(rows.values())), 칸="(repo_head · repo_head_end · repo_start · repo_end · repo_code_same)", 시작_HEAD=sorted(h[:12] for h in heads))
sec9 = (EV / "README.txt").read_text(encoding="utf-8").split("\n9. ", 1)[1].split("\n\n", 1)[0].splitlines()[1:]
show("README §9", 줄=len(sec9), sha_글자_수=sorted({len(x.split()[0]) for x in sec9 if x.strip()}), 폴더_파일=sum(1 for x in EV.iterdir() if x.is_file()))
print("\n== CH-N1 (2) 그 사이 HEAD 가 움직였나 — 이 저장소의 reflog (읽기만 · 이 컨테이너에만 있는 기록)")
g = subprocess.run(["git", "-C", str(REPO), "--no-optional-locks", "reflog", "show", "HEAD", "--date=iso-strict", "--format=%H %gd"], capture_output=True, text=True)
mv = [(x.split()[0], x.split("@{", 1)[1].rstrip("}")) for x in g.stdout.splitlines()]
for h, when in mv:
    if h.startswith(("d867abdd", "8857ebcd", "71f05f8f")):
        print(f"  {h[:12]} · {when}")
between = [h[:12] for h, when in mv if "2026-12-22T10:04:33" <= when[:19] <= "2026-12-22T16:59:00"]
show("기록 시각 (10:04:33Z → 16:59:00Z) 안의 HEAD 이동", 수=len(between))
print("\nSP0 absent:", L.sp0_absent())
