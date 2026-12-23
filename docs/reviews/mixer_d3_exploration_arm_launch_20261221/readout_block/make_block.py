#!/usr/bin/env python3
"""Build the md5-gated block that reads the finished pair R1_B3 on the cluster (block.txt in this folder).

  python3 -B docs/reviews/mixer_d3_exploration_arm_launch_20261221/readout_block/make_block.py            # write block.txt
  python3 -B docs/reviews/mixer_d3_exploration_arm_launch_20261221/readout_block/make_block.py --check    # rc 1 when block.txt is stale
  python3 -B .../make_block.py --test-bundle SPEC.json --out FILE                                         # tests only

The block (first line `set +H`; no exclamation mark, tab or carriage return; every heredoc delimiter quoted) writes four
files into ~/mixer_d3_r1b3_readout_20261223/: d3read.py and d3read.sh as text, payload.tgz as base64 and bundle.md5 (one
line per payload file).  Only when the md5 of all four is right does it unpack the payload into bundle/ (left alone when it
is already right), check every unpacked file and run `d3read.sh check`, which reads only.

The payload is made of committed bytes: the reading tool scripts/mixer_precal_map_readout.py, the nine observer modules it
approves (eight from scripts/, make_mixer_resume.py from commit 974181de3), the N0 receipt, the cell table, the two dump
lists of docs/data/mixer_d3_r1b3_return_20261223/ and pins.json, which this file writes from the committed records.  The
records are compared with each other first; a disagreement stops the build.

--test-bundle replaces payload files and pins by synthetic ones and names the bundle TEST; the tool, the wrapper and the
gate stay the same bytes.
"""
import argparse
import base64
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import zlib

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
DEST = "~/mixer_d3_r1b3_readout_20261223"
RET = REPO / "docs/data/mixer_d3_r1b3_return_20261223"
LAUNCH = REPO / "docs/reviews/mixer_d3_exploration_arm_launch_20261221/launch_manifest.json"
PLAN = REPO / "docs/reviews/mixer_d3_exploration_arm_prereg_draft_v3_20261221.md"
E0_RECORD = REPO / "docs/data/mixer_e0_pilot_20261116_return"
READ_TOOL = "scripts/mixer_precal_map_readout.py"
RESUME_COMMIT = "974181de3"
CASES = {"U": "PRECAL_R1_B3_U", "C": "PRECAL_R1_B3_C"}
CHECKED = ("in.mixer", "deck_meta.json", "log.liggghts", "job_start.json", "job_end.json", "submission.receipt.json")
DUMP_EVERY, N_DUMPS = 32976, 234
READ_TIMEOUT_S = 2 * 3600 + 30 * 60
BAD = (b"\x21", b"\t", b"\r")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def md5(data):
    return hashlib.md5(data).hexdigest()


def need(ok, text):
    if not ok:
        raise SystemExit("make_block: " + text)


def read_tool_module():
    spec = importlib.util.spec_from_file_location("mixer_precal_map_readout_for_block", str(REPO / READ_TOOL))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def module_bytes(name, want):
    if name == "make_mixer_resume":
        data = subprocess.run(["git", "-C", str(REPO), "show", RESUME_COMMIT + ":scripts/make_mixer_resume.py"],
                              stdout=subprocess.PIPE, check=True).stdout
    else:
        data = (REPO / "scripts" / (name + ".py")).read_bytes()
    need(sha(data) == want, name + ".py is not the approved observer module")
    return data


def launch_manifest():
    return json.loads(LAUNCH.read_bytes().decode("utf-8"))


def plan_pin():
    """The plan as it was registered before the first submission (path, sha256, commit and label of the launch pack)."""
    r = launch_manifest()["registration"]
    need(r["repo_path"] == PLAN.relative_to(REPO).as_posix() and sha(PLAN.read_bytes()) == r["sha256"], "the plan is not the registered text")
    return dict(path=r["repo_path"], sha256=r["sha256"], commit=r["commit"], label=r["label"])


def arm_pins(T, ret):
    """The two arms from the returned receipts, compared with the launch pack and with the reading tool's own pins."""
    sums = dict(reversed(line.split("  ", 1)) for line in (ret / "SHA256SUMS").read_text(encoding="ascii").splitlines())
    masked = {}
    for line in (ret / "MASKED.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        name, original, here, _ = line.split("\t")
        masked[name] = (original, here)
    launch = launch_manifest()["pack"]["files"]
    done, ends = json.loads((ret / "return.json").read_bytes().decode("utf-8")), json.loads((ret / "endcheck.json").read_bytes().decode("utf-8"))
    for name, d in (("return.json", done), ("endcheck.json", ends)):
        need(sha((ret / name).read_bytes()) == sums[name] and d["pair"] == "TECH_COMPLETE", name + " is not the receipt of a complete pair")
    arms, lists = {}, {}
    for arm, case in CASES.items():
        raw = (ret / arm / "post_manifest.tsv").read_bytes()
        need(sha(raw) == sums[case + "/post_manifest.tsv"], case + ": dump list differs from SHA256SUMS")
        rows = [r.split("\t") for r in raw.decode("ascii").splitlines()]
        need(rows[0] == ["name", "bytes", "sha256"] and len(rows) == N_DUMPS + 1
             and {r[0] for r in rows[1:]} == {"mix_%d.liggghts" % (DUMP_EVERY * i) for i in range(1, N_DUMPS + 1)}
             and all(r[1].isdigit() and len(r[2]) == 64 for r in rows[1:]), case + ": dump list is not the 234 planned dumps")
        files = {f: launch["cases/%s/%s" % (case, f)] for f in ("in.mixer", "deck_meta.json")}
        need(files == T.RUN_ASSETS[case], case + ": launch pack and reading tool name different decks")
        for f in CHECKED[2:]:
            original, here = masked["%s/%s" % (case, f)]
            need(original == sums["%s/%s" % (case, f)] and here == sha((ret / arm / f).read_bytes()), "%s/%s: receipts disagree" % (case, f))
            files[f] = original
        job = done["arms"][case]["job_id"]
        need(ends["arms"][case]["job_id"] == job and ends["arms"][case]["verdict"] == done["arms"][case]["verdict"] == "TECH_COMPLETE"
             and json.loads((ret / arm / "job_end.json").read_bytes())["job_id"] == job, case + ": job number or end state disagrees")
        arms[arm] = dict(case=case, job=job, files=files)
        lists[arm] = raw
    return arms, lists


def e0_pins(T):
    """The E0 reference from its intake records; name, folder prefix and size of the full archive as the mixing block uses them."""
    inv_raw, rec_raw = (E0_RECORD / "case_inventory.json").read_bytes(), (E0_RECORD / "receipt.json").read_bytes()
    need(sha(inv_raw) == T.E0_REFERENCE["source"]["sha256"] and sha(rec_raw) == T.OBSERVER_PIN_SOURCE["sha256"], "E0 intake records changed")
    inv, rec = {f["path"]: f for f in json.loads(inv_raw)["files"]}, json.loads(rec_raw)
    files = dict(T.E0_REFERENCE["files"])
    need(all(inv[k]["sha256"] == v for k, v in files.items()) and rec["job_id"] == T.E0_REFERENCE["job_id"], "E0 inventory and reading tool disagree")
    need(rec["observer_modules_sha256"] == T.APPROVED_OBSERVER_SHA256, "observer modules of the E0 receipt and the reading tool disagree")
    return dict(case=T.E0_REFERENCE["case_id"], job=T.E0_REFERENCE["job_id"], t0_step=T.E0_REFERENCE["t0_step"], files=files,
                sizes={k: inv[k]["bytes"] for k in files}, archive_name="e0_full_result.tar.gz", archive_prefix="run/",
                archive_bytes=rec["archive"]["full_compressed_bytes"], archive_sha256=rec["archive"]["full_sha256"])


def merge(base, over):
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            merge(base[k], v)
        else:
            base[k] = v


def payload(ret, spec):
    T = read_tool_module()
    arms, lists = arm_pins(T, ret)
    files = {"scripts/%s.py" % n: module_bytes(n, h) for n, h in T.APPROVED_OBSERVER_SHA256.items()}
    files[READ_TOOL] = (REPO / READ_TOOL).read_bytes()
    for pin in (T.N0_RECEIPT, T.CELLS_PIN):
        data = (REPO / pin["path"]).read_bytes()
        need(sha(data) == pin["sha256"], pin["path"] + " differs from the reading tool's pin")
        files[pin["path"]] = data
    for arm in CASES:
        files["receipts/%s/post_manifest.tsv" % arm] = lists[arm]
    bin1, records = T.N0_RECEIPT["bin1_steps"], {}
    for p in (LAUNCH, ret / "SHA256SUMS", E0_RECORD / "receipt.json", E0_RECORD / "case_inventory.json"):
        records[p.relative_to(REPO).as_posix() if REPO in p.parents else p.name] = sha(p.read_bytes())
    pins = dict(header=list(T.HEADER), name="보정 전 탐색 — 미보정 · 개발 자료 · 판정 아님", map_id="precal-map-1104", bundle="production",
                pair="R1_B3", plan=plan_pin(), root="mixer_d3_r1b3", arms=arms,
                frames=dict(count=N_DUMPS, every=DUMP_EVERY, t0_step=T.N0_RECEIPT["n0_t0_step"], bin1=dict(bin1)),
                e0=e0_pins(T), n0=dict(case=T.N0_RECEIPT["case_id"], job=T.N0_RECEIPT["job_id"], path=T.N0_RECEIPT["path"]),
                cells=dict(path=T.CELLS_PIN["path"]), limits=dict(read_timeout_s=READ_TIMEOUT_S), records=records)
    if spec is not None:
        need(spec["label"].startswith("TEST"), "a test bundle is named TEST")
        for rel, path in spec["files"].items():
            need(rel in files, "not a payload file: " + rel)
            files[rel] = Path(path).read_bytes()
        merge(pins, dict(spec["pins"], bundle=spec["label"]))
    pins["payload"] = {rel: sha(data) for rel, data in sorted(files.items())}
    files["pins.json"] = (json.dumps(pins, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    return files



def packed_in(block):
    """payload.tgz of a block text (b"" when there is none)."""
    m = re.search(r"/payload\.tgz <<'(\w+)'\n(.*?)\n\1\n", block, re.S)
    return base64.b64decode(m.group(2)) if m else b""


def pack(files, like=b""):
    """payload.tgz.  Another Python or zlib writes other bytes for the same files, so `like` is kept when it holds them."""
    try:
        with tarfile.open(fileobj=io.BytesIO(like), mode="r:gz") as t:
            if {m.name: t.extractfile(m).read() for m in t.getmembers()} == files:
                return like
    except (OSError, EOFError, zlib.error, tarfile.TarError):
        pass
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", compresslevel=9, mtime=0, filename="") as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as t:
            for rel, data in sorted(files.items()):
                ti = tarfile.TarInfo(rel)
                ti.size, ti.mode, ti.mtime = len(data), 0o600, 0
                t.addfile(ti, io.BytesIO(data))
    return buf.getvalue()


def heredoc(command, name, body, end):
    text = body.decode("utf-8")
    need(text.endswith("\n") and not text.endswith("\n\n"), name + " must end with exactly one newline")
    need(end not in text.split("\n"), name + " holds the delimiter line " + end)
    return ["%s %s/%s <<'%s'" % (command, DEST, name, end), text[:-1], end]


def build(ret=RET, spec=None, like=""):
    """The block text.  `like` = an earlier block: its payload.tgz is kept when the content is the same."""
    files = payload(Path(ret), spec)
    packed = pack(files, packed_in(like))
    parts = (("cat >", "d3read.py", (HERE / "d3read.py").read_bytes(), "D3READ_PY_EOF"),
             ("cat >", "d3read.sh", (HERE / "d3read.sh").read_bytes(), "D3READ_SH_EOF"),
             ("cat >", "bundle.md5", "".join("%s  %s\n" % (md5(d), rel) for rel, d in sorted(files.items())).encode("ascii"), "D3READ_MD5_EOF"),
             ("base64 -d >", "payload.tgz", base64.encodebytes(packed), "D3READ_TGZ_EOF"))
    lines = ["set +H", "mkdir -p %s/bundle" % DEST]
    for part in parts:
        lines += heredoc(*part)
    written = {n: packed if n == "payload.tgz" else body for _, n, body, _ in parts}
    gate = ['[ "$(md5sum < %s/%s | cut -c1-32)" = %s ]' % (DEST, n, md5(body)) for n, body in written.items()]
    good = "( cd %s/bundle && md5sum --status -c ../bundle.md5 )" % DEST
    gate += ["{ %s 2>/dev/null || tar -xzf %s/payload.tgz -C %s/bundle; }" % (good, DEST, DEST), good]
    lines.append('if %s; then bash %s/d3read.sh check; else echo "⛔ 붙여넣기가 깨짐 (md5 다름) — 아무것도 돌리지 않았다.  블록 파일을 다시 옮긴다"; fi'
                 % (" && ".join(gate), DEST))
    block = "\n".join(lines) + "\n"
    for b in BAD:
        need(b not in block.encode("utf-8"), "the block holds a forbidden byte %r" % b)
    return block


def main():
    ap = argparse.ArgumentParser(description="build the md5-gated readout block of the pair R1_B3")
    ap.add_argument("--check", action="store_true", help="compare with the committed block.txt")
    ap.add_argument("--out", help="write the block here instead of block.txt")
    ap.add_argument("--test-bundle", help="synthetic payload files and pins (tests only · needs --out)")
    a = ap.parse_args()
    need(a.out or not a.test_bundle, "--test-bundle needs --out")
    cur = (HERE / "block.txt").read_text(encoding="utf-8") if (HERE / "block.txt").is_file() else ""
    block = build(spec=json.loads(Path(a.test_bundle).read_bytes().decode("utf-8")) if a.test_bundle else None, like=cur)
    facts = "%d lines · %d bytes · md5 %s" % (block.count("\n"), len(block.encode("utf-8")), md5(block.encode("utf-8")))
    if a.check:
        print(("block.txt is fresh (%s)" % facts) if cur == block else "block.txt is stale — run make_block.py")
        return 0 if cur == block else 1
    out = Path(a.out) if a.out else HERE / "block.txt"
    out.write_text(block, encoding="utf-8")
    print("wrote %s · %s" % (out.name, facts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
