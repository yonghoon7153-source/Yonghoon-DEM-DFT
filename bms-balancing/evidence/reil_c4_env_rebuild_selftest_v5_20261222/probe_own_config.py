"""탐침 (2026-12-22 · 원장 §198 · 요청서 v5 의 재료 · 등록 사례 아님) — 저장소 **자신의** 설정 (.git/config · .git/info/attributes) 으로 켤 수 있는 바깥 프로그램을
모두 켠 샌드박스에서 v5 의 precheck + run 을 돌려, 실제로 돈 것이 무엇인지 본다. 시작을 거부하는 셋 (filter.*.clean · filter.*.process · diff.*.textconv — R5-X3) 은
빼고, 서명도 저장소 자신의 설정 (commit.gpgsign · gpg.program) 으로 켠다 → 기대: 서명 도구 한 번만.

  /usr/bin/python3.11 -I -B probe_own_config.py /home/user/Yonghoon-DEM-DFT      (저장소는 읽기만 · 임시 거울 · 임시 샌드박스)

'살아 있음' = 같은 설정의 사본 저장소에서 보통 git 명령을 불렀을 때 표지가 생긴 이름 (표지가 없으면 그 이름은 이 탐침이 보지 못한 것이다).
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import repro_v5_findings as V  # noqa: E402
import sandbox_lib as L  # noqa: E402


def own_config(sb) -> Path:
    root, repo, marks = sb["root"], sb["repo"], sb["root"] / "marks"
    marks.mkdir()

    def m(name, body="exit 0\n"):
        return str(V.script(root / f"mark_{name}.sh", f"echo ran >> '{marks / name}'\n{body}"))
    cat1 = 'cat ${1:+"$1"}\n'
    signer = m("signer", "cat > /dev/null\nprintf -- '-----BEGIN PGP SIGNATURE-----\\n\\nZmFrZQ==\\n-----END PGP SIGNATURE-----\\n'\necho '[GNUPG:] SIG_CREATED x' >&2\n")
    V._hook_dir(root / "hk", marks / "hooks")
    cfg = [("core.hooksPath", str(root / "hk")), ("core.fsmonitor", m("fsmonitor", "exit 1\n")), ("core.pager", m("pager", "cat\n")), ("core.editor", m("editor")),
           ("core.sshCommand", m("ssh")), ("core.askPass", m("askpass")), ("core.alternateRefsCommand", m("altrefs")), ("core.gitProxy", m("gitproxy")),
           ("sequence.editor", m("seqeditor")), ("interactive.diffFilter", m("diff_filter", cat1)), ("diff.external", m("extdiff")), ("diff.zz.command", m("extdiff_zz")),
           ("merge.zz.driver", m("merge_driver")), ("filter.zz.smudge", m("filter_smudge", "cat\n")), ("credential.helper", m("credential")),
           ("log.showSignature", "true"), ("commit.gpgsign", "true"), ("gpg.format", "openpgp"), ("gpg.program", signer), ("user.signingkey", "x"),
           ("trailer.zz.command", m("trailer")), ("gc.recentObjectsHook", m("recent_objects")), ("uploadpack.packObjectsHook", m("pack_objects")),
           ("remote.origin.uploadpack", m("uploadpack")), ("include.path", str(root / "more.cfg")), ("core.untrackedCache", "true"),
           *((f"alias.{c}", f"!{m('alias')}") for c in ("status", "log", "reset", "diff")), *((f"pager.{c}", str(root / "mark_pager.sh")) for c in ("status", "log", "diff", "show"))]
    (root / "more.cfg").write_text(f"[diff \"yy\"]\n\tcommand = {m('extdiff_yy')}\n", encoding="utf-8")
    for k, v in cfg:
        L.git(repo, "config", k, v)
    (repo / ".git/info").mkdir(exist_ok=True)
    (repo / ".git/info/attributes").write_text("*.md filter=zz diff=zz merge=zz\n*.py diff=yy\n", encoding="utf-8")
    L.git(repo, "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false", "commit", "-q", "--amend", "--no-edit", "-S")   # 서명된 커밋 (log.showSignature 의 길)
    sb["head0"] = V.head(sb)
    for p in marks.iterdir():
        p.unlink()
    return marks


def live(sb, marks) -> list:
    cp = sb["root"] / "live_copy"
    shutil.copytree(sb["repo"], cp, symlinks=True)
    e = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    e.update({"HOME": str(sb["root"] / "empty_home"), "GIT_CONFIG_NOSYSTEM": "1"})

    def g(*a):
        subprocess.run(["git", "-C", str(cp), *a], capture_output=True, env=e, stdin=subprocess.DEVNULL, timeout=60)
    names = subprocess.run(["git", "-C", str(cp), "-c", "core.fsmonitor=false", "ls-files", "-z"], capture_output=True, text=True, env=e, check=True).stdout.split("\0")[:-1]
    names = [x for x in names if (cp / x).is_file() and not (cp / x).is_symlink()]
    for f in (V.LED, next(x for x in names if x.endswith(".py")), next(x for x in names if not x.endswith((".md", ".py")))):     # zz · yy · 속성 없음 (diff.external)
        (cp / f).write_bytes((cp / f).read_bytes() + b"x\n")
    for a in (("status", "--porcelain=v1"), ("diff",), ("log", "-1", "--format=%H"), ("update-ref", "refs/heads/live", "HEAD"), ("commit-tree", "HEAD^{tree}", "-S", "-m", "x"),
              ("checkout", "--", V.LED), ("rm", "-q", "--cached", V.LED), ("checkout", "HEAD", "--", V.LED), ("commit", "--allow-empty")):
        g(*a)
    got = sorted(p.name for p in marks.iterdir())
    for p in marks.iterdir():
        p.unlink()
    shutil.rmtree(cp)
    return got


def main() -> int:
    print(f"probe_own_config.py sha256 {hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}")
    L.assert_sp0_absent("시작")
    with tempfile.TemporaryDirectory(prefix="probe_own_config_") as tmp:
        tmp = Path(tmp)
        code = tmp / "code"
        shas = L.make_mirror(Path(sys.argv[1]), code, target="new")
        print(f"runner sha256 {shas[L.NEW_RUN]} · harness sha256 {shas[L.NEW_HAR]}")
        (tmp / "sb").mkdir()
        ctx = {"T": "new", "ROOT": tmp / "sb", "code": code, "H": L.load(code / L.NEW_HAR, "harness_probe"), "case": None, "salt": ""}
        sb = V.SB(ctx, "own")
        marks = own_config(sb)
        alive = live(sb, marks)
        s0 = L.tree_state(sb["root"])
        rc_p = V.HR(ctx, sb, "precheck")
        s1 = L.tree_state(sb["root"])
        ran_p = {p.name: len(p.read_text().splitlines()) for p in sorted(marks.iterdir())}
        rc = V.HR(ctx, sb, "run")
        ran = {p.name: len(p.read_text().splitlines()) for p in sorted(marks.iterdir())}
        after = L.jload(sb["R"] / "11_after_commit.json") or {}
        d = L.tree_changes(s0, s1)
        extra = [x for x in d["added"] if not x.startswith("sp")] + d["changed"] + d["removed"]
        new = V.head(sb)
        same = V.true_diff(sb, sb["head0"], new) == V.e2_files(sb)
        print(f"살아 있음 (보통 git 으로 돈 것): {alive}")
        print(f"precheck: rc {rc_p} · 돈 것 {ran_p} · SP₀ 밖의 바뀐 파일 {extra} · 문제 {L.precheck_problems(sb)}")
        print(f"run: rc {rc} · ok {after.get('ok')} · 돈 것 {ran} · 서명 {after.get('commit', {}).get('signed')} · 커밋 = 원래 부모 대비 정확히 E2 {same}")
        want_live = {"editor", "extdiff", "extdiff_yy", "extdiff_zz", "filter_smudge", "fsmonitor", "hooks", "signer"}
        ok = want_live <= set(alive) and rc_p == 0 and ran_p == {} and extra == [] and rc == 0 and after.get("ok") is True and ran == {"signer": 1} and same
    L.assert_sp0_absent("끝")
    print("기대대로 (서명 도구 한 번만)" if ok else "기대와 다름")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
