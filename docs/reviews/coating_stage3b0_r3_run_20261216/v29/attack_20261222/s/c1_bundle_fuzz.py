"""Random folder states -> partial bundle -> restored -> does it answer every question like the source?  A second bundle of the restored
folder, a run into it, and the formal bundle's answer.  argv: seed, cases"""
import h29, os, sys, tempfile, random, json, shutil, io, contextlib, tarfile
from pathlib import Path
from h29 import T, drv, ids
seed, cases = int(sys.argv[1]), int(sys.argv[2])
rnd = random.Random(seed)
cur = drv.env_record()
J = T._V28_LAUNCH
TAGS = list(T.TAGS)
def base(tag, kind):
    if kind == "done": return T._v28_done(drv, [tag], env=cur, vals=T.s202_values())
    if kind == "cut": return T._v28_cut(drv, [tag], env=cur)
    if kind == "oldenv": return T._v28_cut(drv, [tag], env=T._V2_OLD_ENV)
    if kind == "limit": return {tag: [T._v2_att(drv, tag, 1, env=cur, cause="TIME_LIMIT", core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))]}
    return {}
def act(out, tag, what, k):
    a = out / ids[tag]; a.mkdir(parents=True, exist_ok=True)
    ns = drv.attempt_numbers(a); nxt = (max(ns) + 1) if ns else 1
    at = a / f"attempt_{nxt}"
    if what == "empty attempt": at.mkdir()
    elif what == "temp only": at.mkdir(); (at / ".run_record.json.77.tmp").write_text("{")
    elif what == "stray file in attempt": at.mkdir(); (at / "note_of_operator.txt").write_text("x")
    elif what == "stray folder in attempt": at.mkdir(); (at / "sub").mkdir()
    elif what == "note only": drv._atomic_write_json(drv.record_hashes_path(at), {**drv.RECORD_HASHES_HEAD, "closed": False, "writes": [{"file": drv.RUN_RECORD_NAME, "sha256": "0" * 64}]})
    elif what == "note not readable": at.mkdir(); drv.record_hashes_path(at).write_text("{")
    elif what == "empty note": at.mkdir(); drv.record_hashes_path(at).write_text("")
    elif what == "empty records": at.mkdir(); (at / drv.RUN_RECORD_NAME).write_text(""); (at / drv.RECEIPT_NAME).write_text("")
    elif what == "reserve left": (a / f".attempt_{nxt}.reserve.{k:016x}").write_bytes(os.urandom(64))
    elif what == "stray file in arm": (a / "attempt_1.bak").write_text("x"); (a / "attempt_01").mkdir(exist_ok=True)
    elif what == "attempt is a file": (a / f"attempt_{nxt}").write_text("x")
    elif what == "note is a folder": (a / f"attempt_{nxt}.record_hashes.json").mkdir()
    elif what == "gap": (a / f"attempt_{nxt + 1}").mkdir()
    elif what == "record is a folder": (at / drv.RUN_RECORD_NAME).mkdir(parents=True)
    elif what == "edited" and ns and (a / f"attempt_{ns[0]}" / drv.RUN_RECORD_NAME).is_file():
        p = a / f"attempt_{ns[0]}" / drv.RUN_RECORD_NAME; p.write_bytes(p.read_bytes() + b" ")
    elif what == "receipt removed" and ns and (a / f"attempt_{ns[0]}" / drv.RECEIPT_NAME).is_file(): (a / f"attempt_{ns[0]}" / drv.RECEIPT_NAME).unlink()
    elif what == "note removed" and ns: (a / f"attempt_{ns[0]}.record_hashes.json").unlink(missing_ok=True)
ACTS = ["empty attempt", "temp only", "stray file in attempt", "stray folder in attempt", "note only", "note not readable", "empty note", "empty records",
        "reserve left", "stray file in arm", "attempt is a file", "note is a folder", "gap", "record is a folder", "edited", "receipt removed", "note removed"]
def ask(d):
    inp, acc = drv.load_out(d), drv.load_accounting(d)
    s = T._v29_state(drv, d)
    s["env"] = {k: v for k, v in drv.env_change_allowed_now(inp, accounting=acc).items() if k != "guide"}
    s["summary"] = drv._jdump({k: v for k, v in drv.evaluate_r3(inp, accounting=acc).items()})
    s["run"] = {t: drv.run_attempt_problems(inp, [drv.spec_by_tag()[t]], (max([a["attempt"] for a in inp.get(ids[t]) or []] or [0]) + 1), None, accounting=acc) for t in TAGS}
    return s
bad = 0; n_ok = 0; refusals = {}; seen = {}
for c in range(cases):
    with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
        root = Path(td); out = root / "out"; out.mkdir()
        suite, did = {}, []
        for t in TAGS:
            suite.update(base(t, rnd.choice(["done", "done", "done", "cut", "limit", "absent", "oldenv"])))
        T._v2_write(drv, out, suite)
        for i in range(rnd.randint(1, 4)):
            t, w = rnd.choice(TAGS), rnd.choice(ACTS); did.append((t, w))
            try: act(out, t, w, i)
            except FileExistsError: pass   # this script's own clash: the name was taken by an earlier act
        if rnd.random() < .3: (out / ids[rnd.choice(TAGS)]).mkdir(exist_ok=True); did.append("empty arm folder maybe")
        if rnd.random() < .3: (out / ".hidden" / "x").mkdir(parents=True); did.append("hidden folder")
        if rnd.random() < .3: (out / "slurm_1.out").write_text("log")
        (out / drv.ACCOUNTING_NAME).write_text(f"{J} {rnd.choice(['TIMEOUT', 'COMPLETED', 'NODE_FAIL', 'RUNNING'])}\n")
        for w in did: seen[w[1] if isinstance(w, tuple) else w] = seen.get(w[1] if isinstance(w, tuple) else w, 0) + 1
        kw = {"out_dir": out, "run_dir": root, "extra_paths": [], "deny_tokens": []}
        rc, line = drv.make_bundle(dest=root / "p.tgz", partial=True, **kw)
        if rc != 0:
            key = line[:90]; refusals.setdefault(key, []).append(did); continue
        back = root / "back"
        with tarfile.open(root / "p.tgz", "r:gz") as tf: tf.extractall(back, filter="data")
        a, b = ask(out), ask(back)
        if a != b:
            bad += 1
            if bad <= 3:
                print("DIFFERENT", did, {k: (a[k], b[k]) for k in a if a[k] != b[k]})
            continue
        rc2, line2 = drv.make_bundle(dest=root / "p2.tgz", partial=True, out_dir=back, run_dir=root, extra_paths=[], deny_tokens=[])
        def members(p):
            with tarfile.open(p, "r:gz") as tf: return {m.name: (tf.extractfile(m).read() if m.isfile() else None) for m in tf.getmembers()}
        m1, m2 = members(root / "p.tgz"), members(root / "p2.tgz") if rc2 == 0 else {}
        if m1 != m2:
            bad += 1; print("SECOND BUNDLE DIFFERS", did, sorted(k for k in set(m1) | set(m2) if m1.get(k) != m2.get(k)))
        n_ok += 1
print(f"seed {seed}: {cases} random folders | restored = source and second bundle = first: {n_ok} | different: {bad} | partial bundle refused: {sum(map(len, refusals.values()))}")
for k, v in refusals.items(): print("  refused:", k, "|", len(v), "x | e.g.", v[0])
print("  states used:", seen)
