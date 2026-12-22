#!/usr/bin/env python3
"""Every number of the outgoing files from the raw input, own code, exact fractions (sections 5, 6-3-6, 7-3, 7-4, 7-5).  Returns a list of disagreements.

phi, sigma, G: relative 1e-12 (the tolerance the text gives the receiver) and, separately, whether the letters are the correctly rounded ones.
quantiles: from the letters in the copy, by the definition (smallest x with 100 x area(values <= x) >= k x total / the ceil(n k / 100)-th), must be the same letters.
"""
import hashlib
import math
import re
from decimal import Decimal, ROUND_HALF_EVEN, Context
from fractions import Fraction as F

import oracle

HOLDS = ("hold_2p5", "hold_3p0")
PI = F("3.14159265358979323846264338327950288419716939937510582097494459")
BINS = ("all", "nz_ge_0.866", "nz_0.5_0.866", "nz_lt_0.5")
LIMIT = "전 접촉 결합과 결정 입계 W 를 가정한 상한 쪽 시나리오다.  냉간 성형체 실측 보정과 펠릿 강도의 엄밀한 상한은 확인하지 않았다."


def csv_rows(blob):
    lines = blob.decode("utf-8").split("\n")
    assert lines[-1] == ""
    cols = lines[0].split(",")
    rows = [dict(zip(cols, x.split(","))) for x in lines[1:-1]]
    assert all(len(x.split(",")) == len(cols) for x in lines[1:-1])
    return cols, rows


def near(text, exact, tol=F(1, 10 ** 12)):
    v = F(Decimal(text))
    return v == exact if exact == 0 else abs(v - exact) <= tol * abs(exact)


def sig3(text):
    """three significant digits, half to even, once, plain notation"""
    if text == "N/A":
        return text
    d = Context(prec=3, rounding=ROUND_HALF_EVEN).create_decimal(text)
    s = format(d, "f")
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if d == 0 else s


def pct(part, whole):
    x = 100 * F(part) / F(whole)
    if x == 0:
        return "0 %"
    if x == 100:
        return "100 %"
    p = 3
    while True:
        e = 0                                                  # 10^e <= x < 10^(e+1)
        while F(10) ** (e + 1) <= x:
            e += 1
        while F(10) ** e > x:
            e -= 1
        unit = F(10) ** (e - p + 1)
        q = x / unit
        n = q.numerator // q.denominator
        rest = q - n
        n += rest > F(1, 2) or rest == F(1, 2) and n % 2
        if n == 10 ** p:
            n, unit = n // 10, unit * 10
        if n * unit != 100:
            places = max(0, -round(math.log10(unit)))
            whole_, frac = divmod(n * unit, 1)
            return (f"{int(whole_)}." + str(int(frac * 10 ** places)).zfill(places) if places else str(int(n * unit))) + " %"
        p += 1


def count_q(vals, k):
    n = len(vals)
    pos = (n * k + 99) // 100
    s = sorted(vals, key=lambda x: F(Decimal(x)))
    return s[pos - 1], pos


def area_q(vals, areas, k):
    total = sum(areas)
    best = None
    for x in sorted(set(vals), key=lambda y: F(Decimal(y))):
        if 100 * sum(a for y, a in zip(vals, areas) if F(Decimal(y)) <= F(Decimal(x))) >= k * total:
            best = x
            break
    return best


def check_cell(r, s, files, n_go, wword, comps):
    """One GO cell: returns list of disagreements + number of characters-exact values."""
    bad, exact_n, all_n = [], 0, 0
    name = f"P{int(r.P_fab_MPa):03d}_s{r.seed}_W{r.W_Jm2}_{r.arm}__{s}"
    end = r.holds[s].dump_step
    edge = {p.pid: p.boundary for p in r.particles}
    R = {p.pid: F(Decimal(p.R_um)) for p in r.particles}
    req = [oracle.num(b.a_req_um) for b in r.bonds]
    used = dict(zip([b.bond_id for b in r.bonds], oracle.bins(req)))
    gone = {b for b, st in r.breaks if st <= end}
    W = F(Decimal(r.W_Jm2))
    fcols, frows = csv_rows(files[name + "__faces.csv"])
    have = {f["face_id"]: f for f in frows}
    raw = [f for f in r.faces if F(Decimal(f.A_GB_um2)) > 0]
    if len(have) != len(frows) or set(have) != {str(f.face_id) for f in raw}:
        bad.append("face ids")
    truth = []
    for f in raw:
        row = have[str(f.face_id)]
        A = F(Decimal(f.A_GB_um2))
        here = sorted((b for b in r.bonds if (b.i, b.j) == (f.i, f.j)), key=lambda b: b.bond_id)
        live = [b for b in here if b.bond_id not in gone]
        z = abs(F(Decimal(f.n[2])))
        ob = "nz_ge_0.866" if z >= F(866, 1000) else "nz_0.5_0.866" if z >= F(1, 2) else "nz_lt_0.5"
        pop = "boundary" if edge[f.i] or edge[f.j] else "inner"
        cls = "bonded" if live else "broken" if here else "geo_only" if F(Decimal(f.d_um)) < R[f.i] + R[f.j] else "pore_nbr"
        phi = PI * sum((used[b.bond_id] ** 2 for b in live), F(0)) / A
        cap = sum((F(Decimal(b.F_rc_nN)) for b in live), F(0)) / 1000 / A
        for col, want in (("i", str(f.i)), ("j", str(f.j)), ("population", pop), ("orient_bin", ob), ("n_bond_S3", str(len(here))), ("n_alive", str(len(live))), ("n_broken_cum", str(len(here) - len(live))),
                          ("face_class", cls), ("bond_ids", ";".join(str(b.bond_id) for b in live))):
            if row[col] != want:
                bad.append(f"{name} face {f.face_id} {col}: {row[col]} != {want}")
        for col, want in (("A_GB_um2", A), ("n_x", F(Decimal(f.n[0]))), ("n_y", F(Decimal(f.n[1]))), ("n_z", F(Decimal(f.n[2]))), ("c_x_um", F(Decimal(f.c[0]))), ("c_y_um", F(Decimal(f.c[1]))), ("c_z_um", F(Decimal(f.c[2])))):
            if F(Decimal(row[col])) != want:
                bad.append(f"{name} face {f.face_id} {col}")
        for col, want in (("a_req_um", [oracle.num(b.a_req_um) for b in live]), ("a_used_um", [used[b.bond_id] for b in live]), ("F_rc_nN", [F(Decimal(b.F_rc_nN)) for b in live])):
            if [F(Decimal(x)) for x in row[col].split(";") if x] != want:
                bad.append(f"{name} face {f.face_id} {col}")
        for b in live:                                         # the coefficient itself, from the formula of section 3 (energy equivalence)
            if abs(oracle.F_rc_nN(used[b.bond_id], r.W_Jm2) / float(b.F_rc_nN) - 1) > 1e-11:
                bad.append(f"{name} F_rc of bond {b.bond_id}")
        for col, want in (("phi_f", phi), ("sigma_face_MPa", cap), ("G_face_Jm2", W * phi)):
            all_n += 1
            if not near(row[col], want):
                bad.append(f"{name} face {f.face_id} {col}: {row[col]} != {float(want)!r}")
            exact_n += row[col] == (repr(float(want)) if want else "0.0")
        truth.append(dict(A=A, pop=pop, ob=ob, cls=cls, n0=len(here), n1=len(live), phi=row["phi_f"], sigma=row["sigma_face_MPa"], G=row["G_face_Jm2"], a2=sum((used[b.bond_id] ** 2 for b in live), F(0))))
    # labels
    why = {}
    pairs = {(f.i, f.j): F(Decimal(f.A_GB_um2)) for f in r.faces}
    for b in r.bonds:
        w = (["boundary_bond"] if edge[b.i] or edge[b.j] else []) + ([] if pairs.get((b.i, b.j)) else ["zero_area"] if (b.i, b.j) in pairs else ["no_face"])
        for x in w:
            why.setdefault(x, set()).add(b.bond_id)
    n_gone, wide, multi, zero = len(gone), sum(F(Decimal(x["phi"])) > 1 for x in truth), sum(x["n1"] > 1 for x in truth), sum(v == 0 for v in pairs.values())
    rho = r.holds[s].rho_class
    lab = ["출력 (예비)"] + ["반경 규칙을 바꾼 짝 비교"] * (r.arm != "main") + ["압력 · 제하 이력 없음 · 요청 ③ 미충족"] * (r.pressure_history != "MDR") + [f"n = {n_go}"] * (n_go < 3)
    lab += ["점검 없음 (그 런이 든 W 짝이 없다)"] * (wword in ("wcheck_na_breaks", "wcheck_no_pair")) + ["normal_only (법선만 확인 · 전단 쪽은 확인 안 됨 · 결합 생존은 네 성분에 다 기댄다)"] * (comps == "normal_only")
    lab += [f"반발력을 뺀 결합망 값 (ρ 등급 {rho})"] * (rho != "none") + [f"생존 결합 한정 (런 전체 S3 뒤 파단 {n_gone} 건)"] * bool(n_gone)
    lab += [f"φ > 1 인 면 {wide} 개 (런 전체 · 결합 넓이의 합이 면보다 크다 · G_face > W · 자르지 않은 값)"] * bool(wide)
    lab += [f"결합이 둘 이상인 면 {multi} 개 (σ_face = 용량의 합 · 함께 내는 피크의 위쪽)"] * bool(multi) + [f"넓이 0 인 면 {zero} 개를 뺐다"] * bool(zero)
    run_const = dict(run_id=name.split("__")[0], arm=r.arm, P_fab_MPa=r.P_fab_MPa, seed=r.seed, W_Jm2=r.W_Jm2, a_b_rule="a_c" if r.arm == "main" else "fixed_0.25", state=s, P_op_MPa={"hold_2p5": "2.5", "hold_3p0": "3.0"}[s],
                     pressure_history=r.pressure_history, omitted_repulsion_class=rho, area_basis="GB_face_S3_Laguerre", n_bed_GO=str(n_go), labels=";".join(lab), W_basis="crystalline_GB_upper_bound_Xie2024",
                     bonding_fraction_basis="all_contacts_bonded_upper_bound", limit_statement=LIMIT)
    for c, v in run_const.items():
        if {f[c] for f in frows} - {v}:
            bad.append(f"{name} faces column {c}: {sorted({f[c] for f in frows})[:2]} != {v}")
    # table
    tcols, trows = csv_rows(files[name + "__table.csv"])
    seen = set()
    err = max(abs(u - q) / q for u, q in zip(oracle.bins(req), req))
    cols_more = dict(run_const, a_bin_rule="log_rel2pct", s4_settled="yes", s4_wcheck=wword, s4_wcheck_components=comps, force_source=r.force_source, force_sign_test="pass", n_excluded_source="0",
                     n_excluded_geom=str(len(set().union(*why.values()))), frac_excluded_geom_S4_increment="0.0", exclusion_reasons=";".join(f"{k}:{len(v)}" for k, v in sorted(why.items())), handover="GO", na_reason="",
                     face_list_ref=f"{name}__faces.csv:sha256={hashlib.sha256(files[name + '__faces.csv']).hexdigest()}")
    text = files[name + "__sentences.txt"].decode("utf-8")
    lines = text.split("\n")
    if len(lines) != 9 or lines[-1]:
        bad.append(f"{name}: not 8 sentences")
    for row in trows:
        key = (row["orient_bin"], row["population"], row["rows"])
        seen.add(key)
        for c, v in cols_more.items():
            if row[c] != v:
                bad.append(f"{name} table {key} {c}: {row[c]} != {v}")
        if not near(row["a_rel_err_max"], err) or not near(row["frac_excluded_geom_S3"], F(len(set().union(*why.values())), len(r.bonds))):
            bad.append(f"{name} table {key} a_rel_err_max / frac")
        sel = [x for x in truth if x["pop"] == key[1] and key[0] in ("all", x["ob"])]
        use = [x for x in sel if key[2] == "all_faces" or x["n1"]]
        A = sum((x["A"] for x in use), F(0))
        ints = dict(n_face=len(use), n_face_bonded=sum(x["n1"] > 0 for x in sel), n_face_phi_gt1=sum(F(Decimal(x["phi"])) > 1 for x in use), n_face_multi_bond=sum(x["n1"] > 1 for x in use),
                    n_break_cum_since_S3=sum(x["n0"] - x["n1"] for x in sel), n_bond_S3=sum(x["n0"] for x in sel))
        for c, v in ints.items():
            if row[c] != str(v):
                bad.append(f"{name} table {key} {c}: {row[c]} != {v}")
        if not near(row["A_face_um2"], A):
            bad.append(f"{name} table {key} A_face")
        qf, qaf = [], []
        for q, col, unit in (("phi", "phi", ""), ("sigma_face", "sigma", "_MPa"), ("G_face", "G", "_Jm2")):
            vals, areas = [x[col] for x in use], [x["A"] for x in use]
            order = sorted(set(F(Decimal(v)) for v in vals))
            for k in (10, 50, 90):
                if not use:
                    if row[f"{q}_p{k}{unit}"] != "N/A" or row[f"{q}_aw_p{k}{unit}"] != "N/A":
                        bad.append(f"{name} table {key} {q}_p{k} not N/A")
                    continue
                v, pos = count_q(vals, k)
                w = area_q(vals, areas, k)
                if row[f"{q}_p{k}{unit}"] != v or row[f"{q}_aw_p{k}{unit}"] != w:
                    bad.append(f"{name} table {key} {q} p{k}: {row[f'{q}_p{k}{unit}']} {row[f'{q}_aw_p{k}{unit}']} != {v} {w}")
                qf += [f"{q}_p{k}=q_eq_min"] * (pos == 1) + [f"{q}_p{k}=q_eq_max"] * (pos == len(vals))
                qaf += [f"{q}_aw_p{k}=qa_eq_min"] * (F(Decimal(w)) == order[0]) + [f"{q}_aw_p{k}=qa_eq_max"] * (F(Decimal(w)) == order[-1])
        if row["q_flags"] != ";".join(qf) or row["qa_flags"] != ";".join(qaf):
            # the text fixes the names, not their order inside the cell: same set?
            if sorted(row["q_flags"].split(";")) != sorted(";".join(qf).split(";")) or sorted(row["qa_flags"].split(";")) != sorted(";".join(qaf).split(";")):
                bad.append(f"{name} table {key} flags")
        if use:
            tot = PI * sum((x["a2"] for x in use), F(0)) / A
            cap = sum((min(PI * x["a2"], x["A"]) for x in use), F(0)) / A
            if not near(row["phi_area_total"], tot) or not near(row["phi_area_total_cap1"], cap) or F(Decimal(row["phi_area_total_cap1"])) > 1 or F(Decimal(row["phi_area_total_cap1"])) > F(Decimal(row["phi_area_total"])):
                bad.append(f"{name} table {key} phi_area_total {row['phi_area_total']} cap {row['phi_area_total_cap1']} != {float(tot)} {float(cap)}")
            if not any(F(Decimal(x["phi"])) > 1 for x in use) and row["phi_area_total"] != row["phi_area_total_cap1"]:
                bad.append(f"{name} table {key} capped column differs though nothing is cut")
        elif row["phi_area_total"] != "N/A" or row["phi_area_total_cap1"] != "N/A":
            bad.append(f"{name} table {key} totals not N/A")
        for c in ("pore_nbr", "geo_only", "broken"):
            shown = use and key[1] == "inner" and key[2] == "all_faces"
            n = sum(x["cls"] == c for x in use)
            a = sum((x["A"] for x in use if x["cls"] == c), F(0))
            if not shown:
                if row[f"ub_{c}_count_frac"] != "N/A" or row[f"ub_{c}_area_frac"] != "N/A":
                    bad.append(f"{name} table {key} ub_{c} not N/A")
            elif not near(row[f"ub_{c}_count_frac"], F(n, len(use))) or not near(row[f"ub_{c}_area_frac"], a / A):
                bad.append(f"{name} table {key} ub_{c}")
        na = (["no_bonded_face_in_bin" if sel else "no_face_in_bin"] if not use else []) + (["bonded_only_row"] if key[2] == "bonded_faces" else ["boundary_row"] if key[1] == "boundary" else [])
        if row["dist_na_reason"] != ";".join(na):
            bad.append(f"{name} table {key} dist_na_reason {row['dist_na_reason']}")
    if len(trows) != 16 or seen != {(b, p, q) for b in BINS for p in ("inner", "boundary") for q in ("all_faces", "bonded_faces")}:
        bad.append(f"{name}: rows of the table")
    # sentences
    words = {"inner": "안쪽 면", "boundary": "경계 낀 면", "all": "모든 방위", "nz_ge_0.866": "|n_z| ≥ 0.866", "nz_0.5_0.866": "0.5 ≤ |n_z| < 0.866", "nz_lt_0.5": "|n_z| < 0.5"}
    at = {(x["orient_bin"], x["population"], x["rows"]): x for x in trows}
    for m, (pop, ob) in enumerate([(p, b) for p in ("inner", "boundary") for b in BINS]):
        a, b = at[ob, pop, "all_faces"], at[ob, pop, "bonded_faces"]
        sel = [x for x in truth if x["pop"] == pop and ob in ("all", x["ob"])]
        three = lambda x, q, aw="", u="": " · ".join(sig3(x[f"{q}{aw}_p{k}{u}"]) for k in (10, 50, 90))      # noqa: E731
        if sel and pop == "inner":
            nn, aa = pct(sum(not x["n1"] for x in sel), len(sel)), pct(sum((x["A"] for x in sel if not x["n1"]), F(0)), sum(x["A"] for x in sel))
        else:
            nn = aa = "N/A"
        want = (f"보이드 연속체가 방전 중 어느 입계부터 손상되나를 판단할 입력으로, 제작압 {r.P_fab_MPa} MPa 침대의 구동압 {run_const['P_op_MPa']} MPa 유지 끝 (지지 상태 · 보이드 없음) 결합망의 입계 면 ({words[pop]} · {words[ob]}) 에서 "
                f"결합 몫 φ 의 p10 · 중앙 · p90 = 전 면 {a['n_face']} 개 (결합 없는 면의 φ = 0) {three(a, 'phi')} (수 기준) · {three(a, 'phi', '_aw')} (넓이 가중) / 결합 있는 면 {b['n_face']} 개 {three(b, 'phi')} (수 기준) · {three(b, 'phi', '_aw')} (넓이 가중) "
                f"· 결합 없는 면 = 수 {nn} · 넓이 {aa} · 면 기준 결합 용량 σ_face 중앙 = 전 면 {sig3(a['sigma_face_p50_MPa'])} (수 기준) · {sig3(a['sigma_face_aw_p50_MPa'])} (넓이 가중) / 결합 있는 면 {sig3(b['sigma_face_p50_MPa'])} (수 기준) · "
                f"{sig3(b['sigma_face_aw_p50_MPa'])} (넓이 가중) MPa (W {r.W_Jm2} J/m² · 입력 × 기하 × 생존 · 상한 쪽) · S3 뒤 누적 파단 {a['n_break_cum_since_S3']} / S3 결합 {a['n_bond_S3']} (시드 {r.seed} · 반경 규칙 "
                f"{'a_c' if r.arm == 'main' else '0.25 µm 고정'} · 계수 구간 = 로그 2 % · {' · '.join(lab)}).  {LIMIT}")
        if m < len(lines) and lines[m] != want:
            k = next((q for q in range(min(len(want), len(lines[m]))) if want[q] != lines[m][q]), 0)
            bad.append(f"{name} sentence {m}: ...{lines[m][max(0, k - 30):k + 40]!r} != ...{want[max(0, k - 30):k + 40]!r}")
    return bad, exact_n, all_n


def check_package(runs, files, seeds):
    """All GO cells + the verdict list.  runs = list of RunInput."""
    bad, ex, al = [], 0, 0
    cols, ver = csv_rows(files["verdicts.csv"])
    by = {(r.arm, r.P_fab_MPa, r.seed, r.W_Jm2): r for r in runs}
    go = [v for v in ver if v["verdict"] == "GO"]
    names = {"verdicts.csv"}
    for v in go:
        r = by[v["arm"], v["P_fab_MPa"], v["seed"], v["W_Jm2"]]
        s = v["state"]
        n_go = sum(w["verdict"] == "GO" and (w["arm"], w["P_fab_MPa"], w["W_Jm2"], w["state"]) == (v["arm"], v["P_fab_MPa"], v["W_Jm2"], s) for w in ver)
        if v["n_bed_GO"] != str(n_go):
            bad.append("n_bed_GO")
        for f in ("faces", "table", "sentences"):
            names.add(v[f + "_file"])
            if hashlib.sha256(files[v[f + "_file"]]).hexdigest() != v[f + "_sha256"]:
                bad.append("hash")
        clean = [w for w in ("0.11", "0.28", "0.56") if ("main",) + (r.P_fab_MPa, r.seed, w) in by and not any(st <= by["main", r.P_fab_MPa, r.seed, w].holds[s].dump_step for _b, st in by["main", r.P_fab_MPa, r.seed, w].breaks)]
        word = "wcheck_no_pair" if r.arm != "main" else "pass" if r.W_Jm2 in clean and len(clean) > 1 else "wcheck_na_breaks"
        lost = word == "pass" and any(x is None for w in clean for f in by["main", r.P_fab_MPa, r.seed, w].holds[s].forces.values() for x in f[1:])
        b, e, a = check_cell(r, s, files, n_go, word, "normal_only" if lost else "four" if word == "pass" else "na")
        bad += b
        ex += e
        al += a
    if set(files) != names:
        bad.append(f"files {set(files) ^ names}")
    return bad, len(go), ex, al
