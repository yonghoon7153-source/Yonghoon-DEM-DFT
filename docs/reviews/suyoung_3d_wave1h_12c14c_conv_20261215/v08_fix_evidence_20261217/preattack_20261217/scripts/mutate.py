"""Mutation runs on copies of the v0.8 copy tree (outside the repository).  Usage: python3 -B mutate.py [ids..]"""
import json, os, re, shutil, subprocess, sys
from pathlib import Path
BASE = Path("/tmp/claude-0/s/185331330936/scratchpad/w1h_v08_preattack_out")
SRC = BASE / "trees" / "v08"
TOOL = "scripts/suyoung_3d_wave1h.py"
TESTS = ["test_suyoung_3d_wave1h.TestV07NumbersAndRecords.test_67_a_refused_value_is_read_no_further",
         "test_suyoung_3d_wave1h.TestV08ApiEntryCopy"]

MUT = {
    "M01-no-norm-evaluate": [("    r101, h1, r202, h2 = (_normalized_record_w1h(x) for x in (r101, h1, r202, h2))\n", "")],
    "M02-no-norm-binding": [("    sealed_t16, recomputed_t16 = _normalized_record_w1h(sealed_t16), _normalized_record_w1h(recomputed_t16)\n", "")],
    "M02b-norm-binding-sealed-only": [("    sealed_t16, recomputed_t16 = _normalized_record_w1h(sealed_t16), _normalized_record_w1h(recomputed_t16)\n",
                                       "    sealed_t16 = _normalized_record_w1h(sealed_t16)\n")],
    "M03-pair-top-isinstance": [("    if not (issubclass(type(a12), dict) and issubclass(type(a14), dict)):\n",
                                 "    if not (isinstance(a12, dict) and isinstance(a14, dict)):\n")],
    "M04-binding-top-isinstance": [("    if not issubclass(type(sealed_t16), dict):\n", "    if not isinstance(sealed_t16, dict):\n"),
                                   ("    if not issubclass(type(recomputed_t16), dict):\n", "    if not isinstance(recomputed_t16, dict):\n")],
    "M05-unload-v07-body": [("""    vu = arm.get("voxel_unload")
    if _plain_dict_w1h(vu):
        return w1g.classify_unload_fv_status(vu)
    if type(vu) is dict or _value_kind_w1h(vu) == "refused":
        return w1g.classify_unload_fv_status({})
    return w1g.classify_unload_fv_status(None)
""", """    vu = arm.get("voxel_unload")
    if _plain_dict_w1h(vu) or (type(vu) is not dict and _value_kind_w1h(vu) != "refused"):
        return w1g.classify_unload_fv_status(vu)
    return w1g.classify_unload_fv_status({})
""")],
    "M06-unload-no-net": [("""            try:
                unload[k] = _unload_fv_status_w1h(arms[k])
            except Exception as exc:  # noqa: BLE001 - a frozen check raised on a record value
                unload[k] = _UNLOAD_FV_UNKNOWN_W1H
                if seed_tag not in failed:
                    seeds[seed_tag] = _pair_failure_record_w1h(seed_tag, n12, n14, type(exc).__name__, rb.get(n12))
                    failed.add(seed_tag)
""", """            unload[k] = _unload_fv_status_w1h(arms[k])
""")],
    "M07-unload-net-ignores-failed": [("                if seed_tag not in failed:\n                    seeds[seed_tag] = _pair_failure_record_w1h(seed_tag, n12, n14, type(exc).__name__, rb.get(n12))\n",
                                       "                if True:\n                    seeds[seed_tag] = _pair_failure_record_w1h(seed_tag, n12, n14, type(exc).__name__, rb.get(n12))\n")],
    "M07b-unload-net-no-pair-record": [("                if seed_tag not in failed:\n                    seeds[seed_tag] = _pair_failure_record_w1h(seed_tag, n12, n14, type(exc).__name__, rb.get(n12))\n                    failed.add(seed_tag)\n",
                                        "                pass\n")],
    "M08-norm-keeps-str-subclass": [("        if t is not str and issubclass(t, str):\n            return str.__str__(x), False\n", "")],
    "M09-norm-uses-str()": [("            return str.__str__(x), False\n", "            return str(x), False\n")],
    "M10-norm-no-key-check": [("                if not all(type(k) is str for k, _v in items):\n                    return x, False\n", "")],
    "M11-norm-no-memo": [("            if xid in memo:\n                return memo[xid], False\n", "")],
    "M12-loop-returns-original": [("            if xid in open_ids:\n                return _LOOP_MARK_W1H, True\n", "            if xid in open_ids:\n                return x, True\n")],
    "M13-always-rebuild": [("        if all(a is b for a, b in zip(new, kids)):\n            val = x\n", "        if False:\n            val = x\n")],
    "M14-loop-mark-none": [("_LOOP_MARK_W1H = object()\n", "_LOOP_MARK_W1H = None\n")],
    "M15-plan-tool-version-live": [('        "tool_version": WAVE1H_PLAN_TOOL_VERSION,\n', '        "tool_version": WAVE1H_TOOL_VERSION,\n')],
    "M16-unload-refused-missing": [("    if type(vu) is dict or _value_kind_w1h(vu) == \"refused\":\n", "    if type(vu) is dict:\n")],
    "M17-tuple-rebuilt-as-list": [("        elif t is list:\n            val = new\n        else:\n            val = tuple(new)\n",
                                   "        else:\n            val = new\n")],
    "M18-memo-loop-parts-too": [("        if not loop:\n            memo[id(x)] = val\n", "        memo[id(x)] = val\n")],
    "M19-loop-flag-not-propagated": [("        if frames:\n            frames[-1][5].append(val)\n            if loop:\n                frames[-1][6] = True\n",
                                      "        if frames:\n            frames[-1][5].append(val)\n")],
    "M20-dict-keys-rebuilt-unordered": [("        elif t is dict:\n            val = dict(zip(keys, new))\n", "        elif t is dict:\n            val = dict(sorted(zip(keys, new)))\n")],
    "M21-tool-version-v07": [('WAVE1H_TOOL_VERSION = "v0.8"\n', 'WAVE1H_TOOL_VERSION = "v0.7"\n')],
}


def run(mid):
    dst = BASE / "trees" / ("mut_" + re.sub(r"[^A-Za-z0-9_-]", "_", mid))
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(SRC / "scripts", dst / "scripts")
    os.symlink(os.readlink(SRC / "docs"), dst / "docs")
    p = dst / TOOL
    s = p.read_text()
    for old, new in MUT[mid]:
        n = s.count(old)
        if n != 1:
            return {"id": mid, "error": f"pattern count {n}", "pattern": old[:80]}
        s = s.replace(old, new)
    p.write_text(s)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    env.pop("W1H_HEAVY", None)
    try:
        r = subprocess.run([sys.executable, "-B", "-m", "unittest", "-v", *TESTS], cwd=dst / "scripts", env=env,
                           capture_output=True, text=True, timeout=600)
        out = r.stderr
        rc = r.returncode
    except subprocess.TimeoutExpired as e:
        out = (e.stderr or b"").decode() if isinstance(e.stderr, bytes) else (e.stderr or "")
        rc = "TIMEOUT"
    res = {}
    for m in re.finditer(r"^(test_\d+)\S* \([^)]*\)[^\n]*? \.\.\. (ok|FAIL|ERROR|skipped[^\n]*)$", out, re.M):
        res[m.group(1)] = m.group(2)
    fails = re.findall(r"^(?:FAIL|ERROR): (test_\d+)\S*.*?\n-{10,}\n(.*?)(?=\n={10,}|\n-{10,}\nRan )", out, re.S | re.M)
    why = {k: [ln for ln in v.strip().splitlines() if ln.strip()][-1][:300] for k, v in fails}
    shutil.rmtree(dst)
    return {"id": mid, "rc": rc, "results": res, "why": why}


if __name__ == "__main__":
    ids = sys.argv[1:] or list(MUT)
    for mid in ids:
        print(json.dumps(run(mid), sort_keys=True), flush=True)
