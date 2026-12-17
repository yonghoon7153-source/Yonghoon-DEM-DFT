"""CLI-path cases (JSON files -> main(argv)), one case per process.  Usage: python3 -B attack_cli.py <case> <outdir>
Run with cwd = a copy tree root.  Synthetic fixtures only (test helpers); the same patches as the Codex / fixer scripts
(12c pins pointed at the synthetic 12c state files, RAM probe stubbed)."""
import io, json, os, shutil, sys
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, "scripts")
import suyoung_3d_wave1h as h
import suyoung_3d_wave1g as g
import test_suyoung_3d_wave1h as t

V07_SHA = "fcfa559f"   # prefix only for checks; the full value is read from the v0.7 copy tree below
V07_TOOL = Path("/tmp/claude-0/s/185331330936/scratchpad/w1h_v08_preattack_out/trees/v07/scripts/suyoung_3d_wave1h.py")


def jedit(fn):
    def _e(text):
        obj = json.loads(text)
        got = fn(obj)
        return json.dumps(obj if got is None else got)
    return _e


def raw(new):
    return lambda _text: new


def deep(n):
    def _f(o):
        x = 0
        for _ in range(n):
            x = [x]
        o["CANARY_deep"] = x
    return _f


def setk(path, val):
    def _f(o):
        cur = o
        for k in path[:-1]:
            cur = cur[k]
        cur[path[-1]] = val
    return _f


CASES = {
    "base": [],
    "unload-list": [("--h1-receipt", jedit(setk(["voxel_unload"], [])))],
    "unload-text": [("--h1-receipt", jedit(setk(["voxel_unload"], "u")))],
    "unload-zero": [("--h1-receipt", jedit(setk(["voxel_unload"], 0)))],
    "unload-true": [("--h1-receipt", jedit(setk(["voxel_unload"], True)))],
    "unload-null": [("--h1-receipt", jedit(setk(["voxel_unload"], None)))],
    "unload-empty": [("--h1-receipt", jedit(setk(["voxel_unload"], {})))],
    "unload-conv-text": [("--h1-receipt", jedit(setk(["voxel_unload"], {"fv_converged": "true", "se_percolating": True})))],
    "unload-missing": [("--h1-receipt", jedit(lambda o: o.pop("voxel_unload") and None))],
    "voxel_load-text": [("--h1-receipt", jedit(setk(["voxel_load"], "u")))],
    "voxel_load-list": [("--h1-receipt", jedit(setk(["voxel_load"], [])))],
    "receipt-top-array": [("--h1-receipt", raw("[]"))],
    "receipt-top-text": [("--h1-receipt", raw('"x"'))],
    "receipt-top-number": [("--h1-receipt", raw("1"))],
    "receipt-top-null": [("--h1-receipt", raw("null"))],
    "t16-14c-top-array": [("--h1-t16", raw("[]"))],
    "t16-14c-c1r-text": [("--h1-t16", jedit(setk(["c1r_roll"], "x")))],
    "t16-14c-offset-text": [("--h1-t16", jedit(lambda o: o["offsets"].__setitem__(3, "x")))],
    "t16-14c-prov-text": [("--h1-t16", jedit(setk(["w1h_provenance"], "x")))],
    "t16-14c-run-text": [("--h1-t16", jedit(setk(["w1h_run"], "x")))],
    "recomp-top-array": [("--r101-recomputed-t16", raw("[]"))],
    "recomp-top-text": [("--r101-recomputed-t16", raw('"x"'))],
    "recomp-c1r-text": [("--r101-recomputed-t16", jedit(setk(["c1r_roll"], "x")))],
    "recomp-offset-text": [("--r101-recomputed-t16", jedit(lambda o: o["offsets"].__setitem__(3, "x")))],
    "recomp-prov-text": [("--r101-recomputed-t16", jedit(setk(["w1h_provenance"], "x")))],
    "recomp-window-text": [("--r101-recomputed-t16", jedit(setk(["w1h_window"], "x")))],
    "recomp-rc-text": [("--r101-recomputed-t16", jedit(setk(["rc"], "0")))],
    "sealed-top-text": [("--r101-t16", raw('"x"'))],
    "sealed-top-null": [("--r101-t16", raw("null"))],
    "receipt-r101-top-array": [("--r101-receipt", raw("[]"))],
    "keys-odd": [("--h1-receipt", jedit(lambda o: o.update({"": 1, "a.b": {"c.d": [1]}, "\u00e9\u4e2d": "x",
                                                              "CANARY_esc": "\u2028\"\\"})))],
    "deep-900": [("--h1-receipt", jedit(deep(900)))],
    "deep-5000": [("--h1-receipt", jedit(deep(5000)))],
    "big-array": [("--h1-receipt", jedit(setk(["CANARY_big"], list(range(200000)))))],
    "count-text": [("--h1-receipt", jedit(setk(["nonfinite_count"], "0")))],
    "ds-text": [("--h1-receipt", jedit(setk(["voxel_load", "downsample_used"], "1")))],
    "name-int": [("--h1-receipt", jedit(setk(["name"], 1)))],
    "both-ds-text": [("--h1-receipt", jedit(setk(["voxel_load", "downsample_used"], "1"))),
                     ("--h2-receipt", jedit(setk(["voxel_load", "downsample_used"], "1")))],
    "both-voxel_load-text": [("--h1-receipt", jedit(setk(["voxel_load"], "u"))),
                             ("--h2-receipt", jedit(setk(["voxel_load"], "u")))],
    "both-c1r-text": [("--h1-t16", jedit(setk(["c1r_roll"], "x"))),
                      ("--h2-t16", jedit(setk(["c1r_roll"], "x")))],
    "s202-only-ds-s101-c1r": [("--h2-receipt", jedit(setk(["voxel_load", "downsample_used"], "1"))),
                              ("--h1-t16", jedit(setk(["c1r_roll"], "x")))],
    "name-surrogate": [("--h1-receipt", jedit(setk(["name"], "\ud800")))],
    "unload-both-arms-text-h2": [("--h2-receipt", jedit(setk(["voxel_unload"], "u"))),
                                 ("--r202-receipt", jedit(setk(["voxel_unload"], {"fv_converged": False})))],
    "both-unload-text": [("--h1-receipt", jedit(setk(["voxel_unload"], "u"))),
                         ("--h2-receipt", jedit(setk(["voxel_unload"], "u"))),
                         ("--r101-receipt", jedit(setk(["voxel_unload"], "u")))],
}


def v07_manifest_case(root, av):
    """The pending-run shape: manifest, run stamps and t16 tool records name the v0.7 tool."""
    import hashlib
    v07 = hashlib.sha256(V07_TOOL.read_bytes()).hexdigest()
    live = h.live_tool_fingerprints_w1h()["wave1h_tool_sha256"]
    mp = Path(av[av.index("--manifest") + 1])
    mp.write_text(mp.read_text().replace(live, v07))
    n = 0
    for p in root.glob("*.json"):
        s = p.read_text()
        if live in s:
            p.write_text(s.replace(live, v07))
            n += 1
    return {"v07_sha": v07, "files_restamped": n}


def main_case(case, outdir):
    outdir = Path(outdir)
    if outdir.exists():
        shutil.rmtree(outdir)
    root = outdir / "root"
    root.mkdir(parents=True)
    av, pins, paths = t._cli_full_setup(h, root)
    info = {}
    if case == "v07-manifest":
        info = v07_manifest_case(root, av)
    elif case == "v07-manifest-only":
        import hashlib
        v07 = hashlib.sha256(V07_TOOL.read_bytes()).hexdigest()
        live = h.live_tool_fingerprints_w1h()["wave1h_tool_sha256"]
        mp = Path(av[av.index("--manifest") + 1])
        mp.write_text(mp.read_text().replace(live, v07))
    else:
        for flag, edit in CASES[case]:
            f = Path(av[av.index(flag) + 1])
            f.write_text(edit(f.read_text()))
    argv = av
    if case.startswith("run-tau2-v07-manifest"):
        pass
    with patch.object(h, "WAVE1H_REUSE_12C", pins), patch.object(g, "probe_live_ram_budget", return_value=t.RAM):
        with redirect_stdout(io.StringIO()) as so, redirect_stderr(io.StringIO()) as se:
            try:
                rc = h.main(argv)
            except SystemExit as e:
                rc = ("SystemExit", e.code)
    (outdir / "rc.txt").write_text(repr(rc) + "\n")
    (outdir / "stdout.txt").write_text(so.getvalue())
    (outdir / "stderr.txt").write_text(se.getvalue())
    outp = Path(av[av.index("--out") + 1])
    for src, dst in ((outp, "out.json"), (h._detail_path(outp), "detail.json")):
        if Path(src).exists():
            shutil.copyfile(src, outdir / dst)
    (outdir / "info.json").write_text(json.dumps(dict(info, root=str(root), tool=h.WAVE1H_TOOL_VERSION,
                                                      w1h_sha=h.live_tool_fingerprints_w1h()["wave1h_tool_sha256"])))


if __name__ == "__main__":
    main_case(sys.argv[1], sys.argv[2])
