"""Compare group/search-specific vs pooled widths for the actual day-05 wording.
No linkage to the project's code. By default reads the raw-independent replay result.
"""
from read_five import *
def width_report(r):
    rows = []
    for t in r['per_set']:
        if t['n']!='zn_paa3rr_m':continue
        labels={z['tag']:z['G'] for z in t['choices']}
        groups=t['per_group']
        modes=sorted(set(groups['A'])&set(groups['B']))
        W={m:abs(labels[groups['A'][m]]-labels[groups['B'][m]])*EV for m in modes}
        current=abs(min(labels[v] for v in groups['A'].values())-min(labels[v] for v in groups['B'].values()))*EV
        assert abs(t['width']-current)<1e-10
        rows.append(dict(set=t['run'],tags=groups,within_method_eV=W,pooled_eV=current,max_of_methods_eV=max(W.values())))
    assert len(rows)==2
    rows.sort(key=lambda d:d['set'])
    return dict(widths=rows,pooled_initial_and_repeat_both_round_to_007=all(round(y['pooled_eV'],2)==.07 for y in rows),
        wording='Day 05 line 200 and chain_page.py:237-238. Check the definition of the historical number separately.',
        used_by_current_reading=r['chain']['width_set']['zn_paa3rr_m'])
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--input',type=Path,default=Path(__file__).resolve().parents[1]/'out'/'recomputed.json')
    ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args();report=width_report(load(a.input));print(json.dumps(report));save(a.out,report)
