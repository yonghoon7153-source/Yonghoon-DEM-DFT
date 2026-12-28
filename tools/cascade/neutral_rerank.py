#!/usr/bin/env python3
"""neutral_rerank.py — 11 월의 순위 (묶음 2) 를 그때 도구 · 그때 판독기 그대로 다시 낸다. 바뀌는 것은 조성표뿐이다.

카드 db/properties/cascade_neutral_recalc_estimand_2026_12_28.json 의 '기록' 부분이다 (판정이 아니다 · 묶음 2 의 마감은 그대로 둔다).
  run   --set old|new --mp DIR --out OUT [--jobs 4]   옛 도구 셋 (interface_reactivity_v2 · esw_grand_potential · sei_product_gaps) 을 받아 둔 자료로 돌린다 (접속 없음)
  read  --set old|new --out OUT --json FILE           그때 판독기 (analyze_cathode_reactivity.py) 의 함수로 축 다섯 · 위험 표시 · 약점 순위를 낸다
  --selftest
--set old = 11 월의 옛 91 조성 그대로 (대조 — 봉인한 판독과 같아야 한다 · 승인 전에도 돌린다) · --set new = 전하를 맞춘 91 조성 (카드가 비준된 뒤에만).
pymatgen 이 있는 파이썬 (3.11 · 2026.3.23) 으로 돌린다. NCM811 과 만난 호스트 두 줄만 11 월 원자료에서 옮긴다 (표지 하나를 정할 뿐 순위에 안 쓴다).

⛔ 못 하는 것: 순위 규칙 · 문턱 · 축을 바꾸지 않는다 (옵션이 없다) · 순위는 DFT 로 확인할 후보 목록이지 '좋은 도펀트' 가 아니다.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import mp_snapshot  # noqa: E402
import neutral_recalc as nr  # noqa: E402

IR, ESW, GAP, READER = "tools/oxidation/interface_reactivity_v2.py", "tools/oxidation/esw_grand_potential.py", "tools/oxidation/sei_product_gaps.py", "tools/cascade/analyze_cathode_reactivity.py"
HOST = ["HOST:Li6PS5Cl"]
LNO, LCO = ["LiNiO2:LNO_full", "Li0.5NiO2:LNO_half"], ["LiCoO2:LCO_full", "Li0.5CoO2:LCO_half"]
VOL = ["Li0.5NiO2:LNO_half", "LiNiO2:LNO_full", "Li:Li"]
OLD = {"ncm": "db/raw/cascade_axis_ncm_v2_2026_11_04", "hyd": "db/raw/cascade_axis_hyd_2026_11_04", "li": "db/raw/cascade_axis_li_2026_11_04", "b2": "db/raw/cascade_axes_bundle2_2026_11_11"}
SEALED = "db/properties/cascade_axes_bundle2_readout_2026_11_11.json"
#  갈래: (폴더/파일, 도구, 옵션, 상대, 한 조성마다 나올 줄 수)
LANES = [("ncm/designs_lno", IR, ["--closed"], LNO), ("ncm/designs_lco", IR, ["--closed"], LCO), ("ncm/host", IR, ["--closed"], LNO + LCO),
         ("hyd/designs_hyd", IR, ["--closed"], ["H2O:H2O"]), ("hyd/host_hyd", IR, ["--closed"], ["H2O:H2O"]),
         ("li/designs_li", IR, ["--closed", "--record_kinks"], ["Li:Li"]), ("li/host_li", IR, ["--closed", "--record_kinks"], ["Li:Li"]),
         ("b2/designs_vol", IR, ["--closed", "--record_kinks", "--record_volumes"], VOL), ("b2/host_vol", IR, ["--closed", "--record_kinks", "--record_volumes"], VOL),
         ("b2/designs_win", ESW, [], None), ("b2/host_win", ESW, [], None)]


def table(which):
    """{종: 화학식} — old = 11 월의 옛 조성 (그때 표의 글자 그대로) · new = 조성표의 새 식."""
    if which == "new":
        return {r["species"]: r["formula"] for r in json.load(open(os.path.join(ROOT, nr.ROSTER), encoding="utf-8"))["rows"] if r["kind"] == "design"}
    out = {}
    for ln in open(os.path.join(ROOT, nr.SRC), encoding="utf-8"):
        r = json.loads(ln)
        if r.get("cathode") == "LNO":
            out[r["species"]] = r["formula"]
    return out


def command(tool, opts, part, names, out):
    if tool == ESW:
        return [tool, "--batch_from", *names, "--at_voltages", *(f"{v:.2f}" for v in nr.VOLTS), "--out", out]
    return [tool, "--only", *names, *opts, "--cathodes", *part, "--out", out]


def jobs_of(tab, tmp, shards):
    """→ [(갈래, 조각 번호, 명령, 출력)] · 설계 갈래는 조각으로 나눈다."""
    des, out = [f"{s}:{f}" for s, f in sorted(tab.items())], []
    for lane, tool, opts, part in LANES:
        names = HOST if "/host" in lane else des
        k = 1 if names is HOST else min(shards, len(des))
        for i in range(k):
            o = os.path.join(tmp, lane.replace("/", "_") + f"_{i}.jsonl")
            out.append((lane, i, command(tool, opts, part, names[i::k], o), o))
    return out


def rows_in(path):
    return [json.loads(x) for x in open(path, encoding="utf-8") if x.strip()]


def merge(lane, part, files, names):
    """조각을 합친다 — 종 이름 순 · 상대 순. 빠지거나 겹치거나 실패한 줄이 있으면 멈춘다."""
    rows = [r for f in files for r in rows_in(f)]
    lab = [p.split(":")[1] for p in part] if part else ["WIN"]
    want = [(n.split(":", 1)[0], c) for n in sorted(names) for c in lab]
    key = lambda r: (r["species"], r.get("cathode") or "WIN")             # noqa: E731
    got = {}
    for r in rows:
        if key(r) in got or "error" in r:
            raise ValueError(f"{lane}: {key(r)} 가 겹치거나 실패했다 ({r.get('error')})")
        got[key(r)] = r
    if set(got) != set(want):
        raise ValueError(f"{lane}: 줄이 모자라거나 남는다 {sorted(set(want) ^ set(got))[:4]}")
    return [got[k] for k in want]


def sha16(p):
    return hashlib.sha256(open(os.path.join(ROOT, p), "rb").read()).hexdigest()[:16]


def manifest(mp, axes, lanes):
    from importlib.metadata import version
    v = mp_snapshot.Snapshot(mp).man["database_version"].replace("-", ".")
    inv = {"tools_sha16": {t: sha16(t) for t in (IR, GAP, ESW, READER)}, "mp_db_version_before": v, "mp_db_version_after": v}
    return {"decision": nr.DECISION, "card": nr.CARD, "note": "받아 둔 MP 자료로 접속 없이 돌렸다 (tools/cascade/neutral_rerank.py)", "mp_snapshot": os.path.basename(os.path.normpath(mp)),
            "mp_snapshot_sha256": hashlib.sha256(open(os.path.join(mp, "SHA256SUMS"), "rb").read()).hexdigest(), "pymatgen": version("pymatgen"), "mp_api": "대역 (mp_snapshot.Rester)",
            "thermo_types": ["GGA_GGA+U"], "correction_names_sample_Li-Ni-O": ["표의 energy_per_atom — MP2020 보정 포함"], "repo_head": "커밋은 결과 기록에",
            **inv, "same_mp_version": True, "invocations": [{**inv, "axis": a} for a in axes], "lanes": {k: {"rc": 0, "rows": n} for k, n in lanes.items()}}


def run(a):
    if os.path.exists(a.out):
        print(f"⛔ {a.out} 가 이미 있다 — 덮지 않는다")
        return 1
    practice = os.path.basename(os.path.normpath(a.mp)).startswith("practice")
    if a.set == "new" and not practice and not (nr.ratified() and nr.sealed_data(a.mp)):
        return 1
    tab = table(a.set)
    with tempfile.TemporaryDirectory() as t:
        env = {**mp_snapshot.offline_env(a.mp, t), "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1"}

        def pool(todo):
            """[(이름, 명령)] 을 a.jobs 개씩 돌린다. 하나라도 실패하면 멈춘다."""
            wait, live = list(todo), {}
            while wait or live:
                while wait and len(live) < a.jobs:
                    n, c = wait.pop(0); log = open(os.path.join(t, n.replace("/", "_") + ".log"), "w")
                    live[n] = (subprocess.Popen([sys.executable, "-B", *c], cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT), log.name)
                n = next((n for n, (p, _) in live.items() if p.poll() is not None), None)
                if n is None:
                    next(iter(live.values()))[0].wait() if len(live) == 1 else __import__("time").sleep(0.2)
                    continue
                p, log = live.pop(n)
                if p.returncode:
                    for q, _ in live.values():
                        q.kill()
                    raise SystemExit(f"⛔ {n} 실패 (rc {p.returncode})\n" + open(log, encoding="utf-8", errors="replace").read()[-1500:])
                print(f"  {n} ✓", flush=True)
        J = jobs_of(tab, t, a.jobs)
        pool([(f"{l}#{i}", c) for l, i, c, _ in J])
        os.makedirs(a.out); put = {}
        for lane, tool, _, part in LANES:
            R = merge(lane, part, [o for l, _, _, o in J if l == lane], HOST if "/host" in lane else [f"{s}:{f}" for s, f in tab.items()])
            if lane == "ncm/host":                                        # NCM811 과 만난 호스트 두 줄은 11 월 것 (Mn 화학계는 안 받았다)
                R += [r for r in rows_in(os.path.join(ROOT, OLD["ncm"], "host.jsonl")) if r["cathode"].startswith("NCM_")]
            os.makedirs(os.path.join(a.out, lane.split("/")[0]), exist_ok=True)
            open(os.path.join(a.out, lane + ".jsonl"), "w", encoding="utf-8").write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in R)); put[lane] = len(R)
        kink = [{"species": r["species"], "cathode": "Li|kink_products", "reaction": "kink_products -> " + " + ".join(sorted(r["volumes"]["products"]))}
                for n in ("designs_vol", "host_vol") for r in rows_in(os.path.join(a.out, "b2", n + ".jsonl")) if r["cathode"] == "Li" and (r.get("volumes") or {}).get("products")]
        open(os.path.join(a.out, "b2/kink_products_vol.jsonl"), "w", encoding="utf-8").write("".join(json.dumps(r) + "\n" for r in kink))
        o = lambda n: os.path.abspath(os.path.join(a.out, n))             # noqa: E731
        pool([(k, [GAP, "--from_reactions", *map(o, src), "--out", o(dst)]) for k, src, dst in (
            ("띠틈 ncm", ("ncm/designs_lno.jsonl", "ncm/designs_lco.jsonl", "ncm/host.jsonl"), "ncm/product_gaps.json"), ("띠틈 li", ("li/designs_li.jsonl", "li/host_li.jsonl"), "li/product_gaps.json"),
            ("띠틈 vol", ("b2/kink_products_vol.jsonl",), "b2/product_gaps_vol.json"), ("띠틈 win", ("b2/designs_win.jsonl", "b2/host_win.jsonl"), "b2/product_gaps_win.json"))])
        for d in ("ncm", "hyd", "li", "b2"):
            m = manifest(a.mp, ("vol", "win") if d == "b2" else (d,), {k.split("/")[1]: n for k, n in put.items() if k.startswith(d + "/")})
            open(os.path.join(a.out, d, "manifest.json"), "w", encoding="utf-8").write(json.dumps(m, ensure_ascii=False, indent=1) + "\n")
    print("✅ 돌렸다 (값은 화면에 안 찍는다) —", a.out)
    return 0


def readout(out, tab):
    """그때 판독기의 함수 그대로 — 축 ① ② ③ → 합치기 → 묶음 2 (약점 순위 · Pareto 층)."""
    import analyze_cathode_reactivity as ac
    d = {k: os.path.join(out, k) for k in ("ncm", "hyd", "li", "b2")}
    n = ac.ax_readout(d["ncm"], expected=tab); h = ac.hy_readout(d["hyd"], expected=tab, ncm=n) if not n["blocking"] else None
    l_ = ac.li_readout(d["li"], expected=tab, ncm=n, hyd=h) if h and not h["blocking"] else None
    for k, v in (("①", n), ("②", h), ("③", l_)):
        if v is None or v["blocking"]:
            raise ValueError(f"축 {k} 판독이 막혔다: {json.dumps({g: (v or {}).get('gates', {}).get(g) for g in (v or {}).get('blocking', [])}, ensure_ascii=False)[:900]}")
    l_["combination"] = ac.ax_combine(n, h, l_)
    ac.AX_SENS["plusU_by_gap"] = True
    try:
        nU = ac.ax_readout(d["ncm"], expected=tab); lU = ac.li_readout(d["li"], expected=tab, ncm=nU, hyd=h)
    finally:
        ac.AX_SENS["plusU_by_gap"] = False
    ref = {"rows": [r for f in ("ncm/designs_lno", "ncm/host", "li/designs_li", "li/host_li") for r in rows_in(os.path.join(out, f + ".jsonl"))],
           "versions": sorted({json.load(open(os.path.join(d[k], "manifest.json"), encoding="utf-8"))["mp_db_version_before"] for k in ("ncm", "li")}), "has_none": False, "problems": []}
    R = ac.b2_readout(d["b2"], expected=tab, sealed={"ncm": n, "hyd": h, "li": l_}, b1_ref=ref, b1_repro={"problems": [], "selection": l_["combination"].get("selection")}, plus_u_b1=(nU, lU))
    if R["blocking"]:
        raise ValueError("묶음 2 판독이 막혔다: " + json.dumps({g: R["gates"][g] for g in R["blocking"]}, ensure_ascii=False)[:1500])
    return n, h, l_, R


def short(R):
    """순위표 — 종마다 무리 · 자리 · 층 · 약점 축 · 축 값."""
    return {r["species"]: {"formula": r["formula"], "group": r["group"], "flags": r["flags"], "flags_unknown": r["flags_unknown"], "position": r.get("position"), "in_line": r.get("in_line"), "pareto_layer": r.get("pareto_layer"),
                           "weakest_axes": r.get("weakest_axes"), "values": {a: r["values"].get(a) for a in ("d_ncm", "d_li", "sv_ncm", "sv_li", "dphi_li", "f_ins")}} for r in R["rows"]}


def differ(a, b, tol):
    """두 순위표의 다른 곳 — 글자는 같아야 하고 수는 tol 안."""
    bad = []

    def go(x, y, p):
        if isinstance(x, dict) and isinstance(y, dict):
            for k in sorted(set(x) | set(y)):
                go(x.get(k), y.get(k), f"{p}/{k}")
        elif isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool) and not isinstance(y, bool):
            if abs(x - y) > tol:
                bad.append(f"{p}: {x} ≠ {y}")
        elif x != y:
            bad.append(f"{p}: {x} ≠ {y}")
    go(a, b, "")
    return bad


def read(a):
    n, h, l_, R = readout(a.out, table(a.set))
    S = json.load(open(os.path.join(ROOT, SEALED), encoding="utf-8")); new, old = short(R), short(S)
    top = lambda q: [r["species"] for r in sorted((r for r in q["rows"] if r["species"] in q["ranking"]["top"]), key=lambda r: (r["position"], r["species"]))]      # noqa: E731
    out = {"schema": "cascade_neutral_rerank/v1", "set": a.set, "card": nr.CARD, "rules": "묶음 2 카드 그대로 (cascade_axes_bundle2_estimand_2026_11_10.json) · 바뀐 것은 조성표뿐",
           "axes_ranking": R["axes_ranking"], "axes_gates": {k: R["gates"][k] for k in ("G4", "G7", "G8")}, "line_A": R["ranking"]["line_A_length"], "line_B": R["ranking"]["line_B_length"], "selection": R["ranking"]["selection"], "top": top(R), "R12": R["R12"],
           "november": {"axes_ranking": S["axes_ranking"], "selection": S["ranking"]["selection"], "top": top(S)}, "rows": new}
    if a.set == "old":
        bad = differ(new, old, 1e-3) + differ({k: R["ranking"][k] for k in ("selection", "top", "line_A_length", "line_B_length")}, {k: S["ranking"][k] for k in ("selection", "top", "line_A_length", "line_B_length")}, 0)
        out["same_as_sealed"] = {"ok": not bad, "different": bad[:40], "n_rows": len(new), "tolerance": 1e-3}
        print(f"{'✅' if not bad else '⛔'} 옛 조성 91 을 접속 없이 다시 돌려 11 월 판독과 견줬다 · 다른 곳 {len(bad)}", *bad[:12], sep="\n  ")
    else:
        moved = {s: [old[s]["position"], new[s]["position"], old[s]["group"], new[s]["group"]] for s in new if (old[s]["position"], old[s]["group"]) != (new[s]["position"], new[s]["group"])}
        out["moved"] = moved
        print("상위", len(out["top"]), ":", " · ".join(out["top"])); print("11 월:", " · ".join(out["november"]["top"]))
        print("들어온 것", sorted(set(out["top"]) - set(out["november"]["top"])), "· 나간 것", sorted(set(out["november"]["top"]) - set(out["top"])), "· 자리나 무리가 바뀐 설계", len(moved))
    open(a.json, "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    return 0 if a.set == "new" or out["same_as_sealed"]["ok"] else 1


def selftest():
    bad = []

    def ck(ok, why):
        print(("  ✅ " if ok else "  ⛔ ") + why)
        bad.extend([] if ok else [why])

    def raises(f):
        try:
            f()
        except ValueError:
            return True
        return False
    o, n = table("old"), table("new")
    ck(len(o) == len(n) == 91 and set(o) == set(n) and sum(nr.parse(o[s]) != nr.parse(n[s]) for s in o) == 26, "91 종 · 조성이 바뀌는 것 26")
    J = jobs_of(n, "/t", 4)
    ck(len(J) == 6 * 4 + 5 and all(len({x for l, _, c, _ in J if l == lane for x in c if ":" in x and x.split(":")[1].startswith("Li") and x.split(":")[0] in n}) == 91 for lane, *_ in LANES if "/host" not in lane), "조각을 다 모으면 갈래마다 91 종이 한 번씩")
    c = next(c for l, _, c, _ in J if l == "b2/designs_win")
    ck(c[0] == ESW and c[c.index("--at_voltages") + 1:c.index("--out")] == ["2.50", "2.75", "3.00", "3.25", "3.50", "3.75", "4.00", "4.25"] and "--record_volumes" in next(c for l, _, c, _ in J if l == "b2/host_vol"), "창은 여덟 전압 · 부피 갈래는 부피를 적는다")
    with tempfile.TemporaryDirectory() as t:
        def put(name, rows):
            p = os.path.join(t, name); open(p, "w").write("".join(json.dumps(r) + "\n" for r in rows))
            return p
        r = lambda s, c, **k: {"species": s, "cathode": c, **k}           # noqa: E731
        a, b = put("a", [r("B", "x"), r("B", "y")]), put("b", [r("A", "y"), r("A", "x")])
        N, P = ["B:Li", "A:Li"], ["Q:x", "Q:y"]
        ck([(q["species"], q["cathode"]) for q in merge("k", P, [a, b], N)] == [("A", "x"), ("A", "y"), ("B", "x"), ("B", "y")], "조각을 이름 순으로 합친다")
        ck(raises(lambda: merge("k", P, [a], N)) and raises(lambda: merge("k", P, [a, b, a], N)) and raises(lambda: merge("k", P, [a, put("c", [r("A", "x"), r("A", "y", error="멈춤")])], N)), "빠지거나 · 겹치거나 · 실패한 줄이 있으면 멈춘다")
        ck(run(argparse.Namespace(out=t, mp="x", set="old", jobs=1)) == 1, "있는 폴더는 덮지 않는다")
        real, nr.ratified = nr.ratified, lambda *_: False
        try:
            ck(run(argparse.Namespace(out=os.path.join(t, "새것"), mp="db/raw/mp_snapshot_2026_09_28", set="new", jobs=1)) == 1 and not os.path.exists(os.path.join(t, "새것")), "카드가 비준되기 전에는 새 조성을 돌리지 않는다")
        finally:
            nr.ratified = real
    x = {"A": {"group": "A", "position": 1, "values": {"d": 1.0, "e": None}, "flags": []}}
    y = json.loads(json.dumps(x)); y["A"]["values"]["d"] = 1.0005
    ck(differ(x, y, 1e-3) == [] and len(differ(x, y, 1e-4)) == 1, "수는 문턱 안이면 같다")
    for k, v in (("group", "B"), ("position", 2), ("flags", ["금속성"])):
        z = json.loads(json.dumps(x)); z["A"][k] = v
        bad_ = len(differ(x, z, 1e-3)) == 1
        ck(bad_, f"{k} 이 다르면 드러난다")
    z = json.loads(json.dumps(x)); z["A"]["values"]["e"] = 0.0
    ck(len(differ(x, z, 1e-3)) == 1 and len(differ(x, {}, 1e-3)) == 1, "모름이 값으로 바뀌거나 종이 빠져도 드러난다")
    print(f"neutral_rerank 셀프테스트: {'✅ PASS' if not bad else '⛔ ' + str(len(bad)) + ' 건 실패'}")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); ap.add_argument("--selftest", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("run"); p.add_argument("--set", choices=("old", "new"), required=True); p.add_argument("--mp", required=True); p.add_argument("--out", required=True); p.add_argument("--jobs", type=int, default=4)
    p = sub.add_parser("read"); p.add_argument("--set", choices=("old", "new"), required=True); p.add_argument("--out", required=True); p.add_argument("--json", required=True)
    a = ap.parse_args()
    return selftest() if a.selftest else run(a) if a.cmd == "run" else read(a) if a.cmd == "read" else ap.print_help() or 2


if __name__ == "__main__":
    sys.exit(main())
