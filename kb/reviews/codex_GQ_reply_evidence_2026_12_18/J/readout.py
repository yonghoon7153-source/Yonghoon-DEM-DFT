"""Additional independent tests using GQ synthetic fixtures and exact release files.
Run python3 -IB J/readout.py source (from packet root, with C/gq_c.py)."""
from pathlib import Path
import json,sys,hashlib,re
root=Path(sys.argv[1]).resolve()
base=(Path(__file__).resolve().parents[1]/'C/gq_c.py').read_text(encoding='utf-8')
exec(compile(base.split("report['collection']=")[0],"fixture","exec"))
raw=root/'db/raw/dem_req03_gb_sep_010_398866'
rows={n:h for h,n in re.findall(r'^([0-9a-f]{64})  ([^/\n]+)$',re.search(r"^PIN_IN='(.*?)'$",submit,re.M|re.S).group(1),re.M)}
q={n:sha((raw/n).read_bytes())==h and sha((root/inputs/n).read_bytes())==h for n,h in rows.items()}
assert len(q)==19 and all(q.values())
assert len(list(raw.glob('*.in')))==17
print(json.dumps({'judge_input_pairs':q, 'collection_test':{k:collection(k,v) for k,v in dict(
  open_osc='partial line \x1b]8;;example.invalid',
  open_csi='partial line \x1b[31',
  bare_escape='partial line \x1b',
  closed_csi='normal \x1b[31mred\x1b[0m',
  cap='<'*512+'b>'*512,
  ip4_suffix='peer=_192.0._2.8', 
  simple_underscore='peer 192.0._2.8_',
  visible_name='peer syn_theti_cnode',
  fullwidth='peer=１９２．０．２．８',
  json_ansi='peer 192.0._2.8_',
).items()}},indent=2))
