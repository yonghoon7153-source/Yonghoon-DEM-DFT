#!/usr/bin/env python3
"""coating r3 v2.6 evidence: compare the 14 probe outputs of the v2.5 tool and the v2.6 tool row by row.

Inputs = <evidence>/probes/<probe>_v25.txt and <probe>_v26.txt (the same probe script run at the root of two extracted
copies: git archive 44bd559f3 = v2.5 tool, git archive ee12d6b08 = v2.6 tool; probe scripts =
docs/reviews/coating_stage3b0_r3_run_20261216/v25/recheck_20261221/scripts/<script>.py, run with its run_in.sh).
Both outputs have the same rows in the same order, so rows are compared by position.  A row is 'tag {json}'; other
lines ('# ...' comments with the place codes, info lines) are compared as text.  For a changed JSON row the class view
(attempt classes · final class · deterministic FAIL · verdict · verify rc · the pre-check / post verdict of the key
probe · cls / action) tells 'class' from 'reasons only'.  Labels: rows named by brief §1 (R3RC5-P101..P103), the P3 note
rows, and the other changed rows with their reading.

    python3 -B cmp_probes_v25_v26.py [<evidence folder>]     (default: the folder above this script)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

EV = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]

# (probe, recheck script, what)
PROBES = [
    ("counter_attacks", "counter_attacks_v25", "RC5-01 counter probe (recheck 12-21)"),
    ("place_attacks", "place_attacks_v25", "RC5-02 place probe (recheck 12-21; L06-L08 = the P3 note)"),
    ("key_attacks", "key_attacks_v25", "RC5-03 key probe (recheck 12-21)"),
    ("exc_place_probe", "v24rc_exc_place_probe", "v2.4 recheck exception-place rows"),
    ("exc_place_probe2", "v24rc_exc_place_probe2", "v2.4 recheck place forms"),
    ("exc_place_probe3", "v24rc_exc_place_probe3", "v2.4 recheck PRE_STEP signal receipts"),
    ("exc_place_probe4", "v24rc_exc_place_probe4", "v2.4 recheck phase preparation lines (5 lines)"),
    ("env_key_probe", "v24rc_env_key_probe", "v2.4 recheck environment-change keys (7)"),
    ("honest_runs", "v24rc_honest_runs", "honest in-process runs, real 12-cell smoke (10)"),
    ("honest_inf2", "v24rc_honest_inf2", "honest in-process runs, inf without log (7)"),
    ("cuts_any", "v24rc_cuts_any", "honest in-process cuts, real 12-cell smoke (22)"),
    ("cuts_pos", "v24rc_cuts_pos", "honest in-process cuts with positive rows (22)"),
    ("probes_items", "v24rc_probes_items", "v2.4 recheck record-item probes (46)"),
    ("mem_honest", "mem_honest_v25", "honest MemoryError forms M01-M06 (recheck 12-21)"),
]

S1_P101 = "brief §1 R3RC5-P101 (observer counters)"
S1_P102 = "brief §1 R3RC5-P102 (exception frame / cause)"
S1_P103 = "brief §1 R3RC5-P103 (software key characters)"
P3 = "brief §1 P3 note (function None / 'other' · locked_core)"


def label(probe: str, tag: str) -> str:
    t = tag.lstrip("# ").strip()
    if probe == "counter_attacks":
        if t[:3] in ("Q02", "Q03", "Q04", "Q05", "Q06", "Q07"):
            return S1_P101
        if t[:3] in ("Q01", "Q08"):
            return "honest control"
    if probe == "place_attacks":
        if t[:3] == "O07":
            return S1_P101
        if t[:3] == "O05":
            return "RC5-01 form: PRE_STEP calls -1 (the same input as Q02; not named in brief §1)"
        if t[:3] in ("O02", "O03", "O04"):
            return "already TECH_TOOL on v2.5; v2.6 adds the reason code PRE_STEP_OBSERVER_CALLS"
        if t[:3] in ("L01", "C01", "C02"):
            return S1_P102
        if t[:3] == "C04":
            return "already TECH_TOOL on v2.5 (int cause); v2.6 adds the reason code PYTHON_CAUSE_TYPE"
        if t[:3] in ("L06", "L07", "L08"):
            return P3
    if probe == "key_attacks":
        if t.startswith(("B ", "F old python +ZWSP")) or t.startswith(("C new python fullwidth", "C new python arabic",
                                                                        "C new blas name case", "C new blas parts ['1.0']")):
            return S1_P103
    if probe == "probes_items" and t.startswith("P102 real_projection_calls -1"):
        return "RC5-01 input (calls -1): already TECH_TOOL on v2.5; v2.6 names OBSERVER_COUNTERS_INVALID first"
    if probe == "exc_place_probe3":
        if t.startswith("PRE_STEP signal, honest"):
            return ("receipt with NO observer counters (test helper calls=None): a form the writer cannot give "
                    "(R3Observer.report L1259-L1263 always writes the three counters; run_r3_arm L1924) - the v2.4 "
                    "recheck called the signal place honest, not the observer")
        if t.startswith("PRE_STEP signal + phase"):
            return "already TECH_TOOL on v2.5 (PLACE_OUTSIDE_STEP); v2.6 adds PRE_STEP_OBSERVER_CALLS (same calls=None form)"
    return ""


def rows(p: Path) -> list[tuple[str, object]]:
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line.startswith("# ") and ' {"' in line:
            i = line.index(' {"')
            try:
                out.append((line[:i], json.loads(line[i + 1:])))
                continue
            except ValueError:
                pass
        out.append((line, None))
    return out


def views(o: dict) -> tuple[tuple, tuple]:
    cls, rsn = [], []
    for k in sorted(o):
        v = o[k]
        if k == "pre_check" and isinstance(v, list) and len(v) == 2:
            cls.append(("pre_check.ok", v[0]))
            rsn.append(("pre_check.reasons", json.dumps(v[1])))
        elif k == "post" and isinstance(v, list) and len(v) == 3:
            cls.append(("post.verdict", v[0]))
            cls.append(("post.verified", v[2]))
            rsn.append(("post.reasons", json.dumps(v[1])))
        elif k in ("a1", "a2", "final", "det", "verdict", "verify_rc", "cls", "action", "first_run", "verified", "status",
                   "timing", "att", "gate", "same_id"):
            cls.append((k, json.dumps(v)))
        else:
            rsn.append((k, json.dumps(v, sort_keys=True)))
    return tuple(cls), tuple(rsn)


def short(o: dict) -> str:
    if "a1" in o:
        s = f"{o.get('a1')}/{o.get('a2')}/{o.get('final')} det={o.get('det')} {o.get('verdict')} rc={o.get('verify_rc')}"
        tool = o.get("a1_tool") or []
        return s + (f"  {tool}" if tool else "")
    if "pre_check" in o:
        post = o.get("post")
        return f"pre={o.get('pre_check')} post={post} guard={o.get('run_guard', o.get('reasons'))}"
    if "action" in o:
        return f"{o.get('cls')} {o.get('action')} {o.get('tool')}"
    return json.dumps(o, sort_keys=True)[:160]


def main() -> int:
    total = {"probes": 0, "byte_same": 0, "class": 0, "reasons": 0, "text": 0}
    body: list[str] = []
    summary: list[str] = []
    for probe, script, what in PROBES:
        pa, pb = EV / "probes" / f"{probe}_v25.txt", EV / "probes" / f"{probe}_v26.txt"
        ra, rb = rows(pa), rows(pb)
        total["probes"] += 1
        same_bytes = pa.read_bytes() == pb.read_bytes()
        if same_bytes:
            total["byte_same"] += 1
            summary.append(f"{probe:17s} {len(ra):4d} / {len(rb):4d} lines  byte-identical")
            body.append(f"\n== {probe}  ({len(ra)} / {len(rb)} lines; byte-identical) - {what}; script {script}.py")
            continue
        if len(ra) != len(rb):
            body.append(f"\n== {probe}  LINE COUNT DIFFERS {len(ra)} / {len(rb)}")
            summary.append(f"{probe:17s} LINE COUNT DIFFERS")
            continue
        n_cls = n_rsn = n_txt = 0
        lines: list[str] = []
        for (ta, oa), (tb, ob) in zip(ra, rb):
            lab = label(probe, tb)
            if oa is None or ob is None:
                if ta != tb:
                    n_txt += 1
                    lines.append(f"   TEXT    {ta}")
                    lines.append(f"       ->  {tb}")
                continue
            if ta != tb:
                n_txt += 1
                lines.append(f"   TAG     {ta!r} -> {tb!r}")
                continue
            if oa == ob:
                lines.append(f"   SAME    {tb}  | {short(ob)}")
                continue
            ca, xa = views(oa)
            cb, xb = views(ob)
            kind = "class" if ca != cb else "reasons only"
            if kind == "class":
                n_cls += 1
            else:
                n_rsn += 1
            lines.append(f"   CHANGED ({kind}) {tb}" + (f"   [{lab}]" if lab else ""))
            lines.append(f"          v25: {short(oa)}")
            lines.append(f"          v26: {short(ob)}")
        total["class"] += n_cls
        total["reasons"] += n_rsn
        total["text"] += n_txt
        summary.append(f"{probe:17s} {len(ra):4d} / {len(rb):4d} lines  changed rows: class {n_cls} · reasons only {n_rsn}"
                       f" · '#' comment / text lines {n_txt}")
        body.append(f"\n== {probe}  ({len(ra)} / {len(rb)} lines; class changed {n_cls} · reasons only {n_rsn} · "
                    f"comment / text lines changed {n_txt}) - {what}; script {script}.py")
        body.extend(lines)
    print("# coating r3 v2.6 evidence - probe rows, v2.5 tool (git archive 44bd559f3, tool 4002af75c3b0c448) vs v2.6 tool "
          "(git archive ee12d6b08, tool cd40cfbb2a60b910)")
    print("# probes = docs/reviews/coating_stage3b0_r3_run_20261216/v25/recheck_20261221/scripts/<script>.py run with its "
          "run_in.sh at each copy root; raw outputs = probes/<probe>_v2{5,6}.txt (v2.5 outputs = the recheck's out/ files, "
          "byte for byte)")
    print("# columns: attempt-1 / attempt-2 / final class · deterministic FAIL · verdict · verify rc  [attempt-1 tool reasons]; "
          "key probe: pre-check [allowed, reasons] · post [verdict, reasons, verified] · run guard")
    print("# a row 'class' = a class / verdict / verify rc changed; 'reasons only' = the same classes and verdict, other "
          "reason codes")
    print("\n## summary")
    for s in summary:
        print("  " + s)
    print(f"  total: probes {total['probes']} · byte-identical {total['byte_same']} · rows class changed {total['class']} · "
          f"rows reasons only {total['reasons']} · comment / text lines changed {total['text']}")
    print("\n".join(body))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
