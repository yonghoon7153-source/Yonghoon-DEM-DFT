"""Mutation run for Wave 1H v0.8 (scratch, outside the repo): each mutation = exact text replacements in a fresh
mirror of scripts/ (docs/ linked read-only), then the quick test suite; prints which tests fail."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

WT = Path(sys.argv[1])            # worktree
OUT = Path(sys.argv[2])           # result file (json lines)
ONLY = set(sys.argv[3].split(",")) if len(sys.argv) > 3 and sys.argv[3] else None
TOOL = "scripts/suyoung_3d_wave1h.py"

M = {
    "M00": [],
    "M01": [("    r101, h1, r202, h2 = (_normalized_record_w1h(x) for x in (r101, h1, r202, h2))\n", "")],
    "M02": [("    sealed_t16, recomputed_t16 = _normalized_record_w1h(sealed_t16), _normalized_record_w1h(recomputed_t16)\n", "")],
    "M03": [("    sealed_t16, recomputed_t16 = _normalized_record_w1h(sealed_t16), _normalized_record_w1h(recomputed_t16)\n",
             "    recomputed_t16 = _normalized_record_w1h(recomputed_t16)\n")],
    "M04": [("    sealed_t16, recomputed_t16 = _normalized_record_w1h(sealed_t16), _normalized_record_w1h(recomputed_t16)\n",
             "    sealed_t16 = _normalized_record_w1h(sealed_t16)\n")],
    "M05": [("        if t is not str and issubclass(t, str):\n            return str.__str__(x), False\n", "")],
    "M06": [("            return str.__str__(x), False\n", "            return str(x), False\n")],
    "M07": [("        if all(a is b for a, b in zip(new, kids)):\n            val = x\n", "        if False:\n            val = x\n")],
    "M08": [("        if not loop:\n            memo[id(x)] = val\n", "")],
    "M09": [("                return _LOOP_MARK_W1H, True\n", "                return x, True\n")],
    "M10": [("                if not all(type(k) is str for k, _v in items):\n                    return x, False\n", "")],
    "M11": [("                if not all(type(k) is str for k, _v in items):", "                if not all(isinstance(k, str) for k, _v in items):")],
    "M12": [("        if not loop:\n            memo[id(x)] = val\n", "        memo[id(x)] = val\n")],
    "M13": [("            if loop:\n                frames[-1][6] = True\n", "")],
    "M14": [("    if not (issubclass(type(a12), dict) and issubclass(type(a14), dict)):",
             "    if not (isinstance(a12, dict) and isinstance(a14, dict)):")],
    "M15": [("    if not issubclass(type(sealed_t16), dict):\n        reasons.append(\"sealed_t16_invalid\")\n    if not issubclass(type(recomputed_t16), dict):",
             "    if not isinstance(sealed_t16, dict):\n        reasons.append(\"sealed_t16_invalid\")\n    if not isinstance(recomputed_t16, dict):")],
    "M16": [("    if _plain_dict_w1h(vu):\n        return w1g.classify_unload_fv_status(vu)\n    if type(vu) is dict or _value_kind_w1h(vu) == \"refused\":\n        return w1g.classify_unload_fv_status({})\n    return w1g.classify_unload_fv_status(None)\n",
             "    if _plain_dict_w1h(vu) or (type(vu) is not dict and _value_kind_w1h(vu) != \"refused\"):\n        return w1g.classify_unload_fv_status(vu)\n    return w1g.classify_unload_fv_status({})\n")],
    "M17": [("    if type(vu) is dict or _value_kind_w1h(vu) == \"refused\":", "    if _value_kind_w1h(vu) == \"refused\":")],
    "M18": [("    if type(vu) is dict or _value_kind_w1h(vu) == \"refused\":", "    if type(vu) is dict:")],
    "M19": [("            except Exception as exc:  # noqa: BLE001 - a frozen check raised on a record value\n",
             "            except ZeroDivisionError as exc:  # noqa: BLE001 - a frozen check raised on a record value\n")],
    "M20": [("                if seed_tag not in failed:\n                    seeds[seed_tag] = _pair_failure_record_w1h(seed_tag, n12, n14, type(exc).__name__, rb.get(n12))\n                    failed.add(seed_tag)\n",
             "                pass\n")],
    "M21": [("                if seed_tag not in failed:\n                    seeds[seed_tag] = _pair_failure_record_w1h(",
             "                if True:\n                    seeds[seed_tag] = _pair_failure_record_w1h(")],
    "M22": [("    unload: dict[str, str] = {}\n",
             "    for seed_tag in seeds:\n        tech_all += seeds[seed_tag][\"tech_reasons\"]\n    unload: dict[str, str] = {}\n"),
            ("    for seed_tag in seeds:\n        tech_all += seeds[seed_tag][\"tech_reasons\"]\n    tech_all += _seed_cross_checks_w1h",
             "    tech_all += _seed_cross_checks_w1h")],
    "M23": [("    if not (issubclass(type(a12), dict) and issubclass(type(a14), dict)):", "    if not issubclass(type(a14), dict):")],
    "M24": [("    r101, h1, r202, h2 = (_normalized_record_w1h(x) for x in (r101, h1, r202, h2))\n",
             "    h1, h2 = _normalized_record_w1h(h1), _normalized_record_w1h(h2)\n")],
    "M25": [("    r101, h1, r202, h2 = (_normalized_record_w1h(x) for x in (r101, h1, r202, h2))\n",
             "    r101, r202 = _normalized_record_w1h(r101), _normalized_record_w1h(r202)\n")],
    "M26": [("        \"tool_version\": WAVE1H_PLAN_TOOL_VERSION,\n", "        \"tool_version\": WAVE1H_TOOL_VERSION,\n")],
    "M27": [("        if t is dict or t is list or t is tuple:\n            xid = id(x)", "        if t is dict or t is list:\n            xid = id(x)")],
    "M28": [("        if t is dict or t is list or t is tuple:\n            xid = id(x)", "        if t is dict or t is tuple:\n            xid = id(x)")],
    "M29": [("            if xid in memo:\n                return memo[xid], False\n", "")],
    "M30": [("    r101, h1, r202, h2 = (_normalized_record_w1h(x) for x in (r101, h1, r202, h2))\n", "    h1, r202, h2 = (_normalized_record_w1h(x) for x in (h1, r202, h2))\n")],
    "M31": [("    r101, h1, r202, h2 = (_normalized_record_w1h(x) for x in (r101, h1, r202, h2))\n", "    r101, r202, h2 = (_normalized_record_w1h(x) for x in (r101, r202, h2))\n")],
    "M32": [("    r101, h1, r202, h2 = (_normalized_record_w1h(x) for x in (r101, h1, r202, h2))\n", "    r101, h1, h2 = (_normalized_record_w1h(x) for x in (r101, h1, h2))\n")],
    "M33": [("    r101, h1, r202, h2 = (_normalized_record_w1h(x) for x in (r101, h1, r202, h2))\n", "    r101, h1, r202 = (_normalized_record_w1h(x) for x in (r101, h1, r202))\n")],
}


def run(mid, reps):
    base = OUT.parent / f"mirror_{mid}"
    if base.exists():
        shutil.rmtree(base)
    base.mkdir(parents=True)
    shutil.copytree(WT / "scripts", base / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    (base / "docs").symlink_to(WT / "docs")
    tool = base / TOOL
    src = tool.read_text(encoding="utf-8")
    for old, new in reps:
        n = src.count(old)
        if n != 1:
            shutil.rmtree(base)
            return {"id": mid, "error": f"pattern count {n}: {old[:60]!r}"}
        src = src.replace(old, new)
    tool.write_text(src, encoding="utf-8")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
               MKL_NUM_THREADS="1")
    env.pop("W1H_HEAVY", None)
    env.pop("PYTHONUNBUFFERED", None)
    try:
        p = subprocess.run([sys.executable, "-B", "-W", "default", "scripts/test_suyoung_3d_wave1h.py"], cwd=base,
                           env=env, capture_output=True, text=True, timeout=900)
        txt, rc = p.stdout + p.stderr, p.returncode
    except subprocess.TimeoutExpired as e:
        txt, rc = (e.stdout or "") + (e.stderr or "") if isinstance(e.stdout, str) else "", "TIMEOUT"
    bad = sorted(set(re.findall(r"^(?:FAIL|ERROR): (test_\w+)", txt, re.M)))
    ran = re.findall(r"^Ran (\d+) tests", txt, re.M)
    summ = re.findall(r"^(OK.*|FAILED.*)$", txt, re.M)
    shutil.rmtree(base)
    return {"id": mid, "rc": rc, "failed": bad, "ran": ran[-1] if ran else None, "summary": summ[-1] if summ else None}


with OUT.open("a", encoding="utf-8") as f:
    for mid, reps in M.items():
        if ONLY and mid not in ONLY:
            continue
        r = run(mid, reps)
        f.write(json.dumps(r) + "\n")
        f.flush()
        print(json.dumps(r), flush=True)
