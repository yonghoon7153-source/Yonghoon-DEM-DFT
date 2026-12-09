import sys, json, numpy as np
sys.path.insert(0, sys.argv[1] + "/tools/wad")
import gb_csl_bicrystal as g
key = sys.argv[2]
bulk = g.read_bulk()[0]
bc = g.bulk_cells(bulk); p = g.PLANES[key]
pc = g.plane_cell(bc["prim"], bc["conv"], p["hkl"]); ob = g.oriented_bulk(bc["basis"], pc)
n = g.n_layers_for(pc["d"]); nd = n * pc["d"]; h, _ = g.assign_heights(ob)
terms = g.terminations(ob, pc["d"], h=h); n1, n2, grid = g.t_grid(pc["u1"], pc["u2"])
res = {"none_within_0p5": 0, "best": [], "overlap": 0, "ok": 0}
for tm in terms:
    syms, pos = g.make_grain(ob, pc, n, tm["z0"], h=h)
    for i, j, t in grid:
        at, lab = g.assemble(syms, pos, pc["u1"], pc["u2"], nd, "ref", t, 0.0)
        if g.overlap_min(at, lab) < g.OVERLAP_MIN:
            res["overlap"] += 1; continue
        eq = g.equal_gb(at)
        if eq["ok"]: res["ok"] += 1; continue
        b = eq.get("best")
        if b is None: res["none_within_0p5"] += 1
        else: res["best"].append(b["dev_A"])
bd = np.array(res["best"]) if res["best"] else np.array([np.nan])
print(json.dumps({"plane": key, "overlap": res["overlap"], "ok": res["ok"], "unequal_none_within_0.5A": res["none_within_0p5"],
                  "unequal_with_best": len(res["best"]), "best_dev_min": float(np.nanmin(bd)), "best_dev_p10": float(np.nanpercentile(bd, 10)),
                  "n_best_le_0.2": int((bd <= 0.2).sum()), "n_best_le_0.1": int((bd <= 0.1).sum())}, ensure_ascii=False))
