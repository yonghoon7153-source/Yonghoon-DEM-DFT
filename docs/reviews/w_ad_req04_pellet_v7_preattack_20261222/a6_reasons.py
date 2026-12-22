# Written for the module as it was at commit 83ff3aa95: V7_TREE = a checkout of that commit (the paths of the reviewer's machine are taken out).
TREE=__import__('os').environ['V7_TREE']
import re,ast
B=TREE+'/'
src=open(B+'scripts/req04_weak_boundary.py',encoding='utf-8').read(); txt=open(B+'docs/reviews/w_ad_req04_pellet_prereg_draft_v7_20261222.md',encoding='utf-8').read()
tst=open(B+'scripts/test_req04_weak_boundary.py',encoding='utf-8').read()
t=ast.parse(src)
raised=set()
for n in ast.walk(t):
    if isinstance(n,ast.Call) and getattr(n.func,'id','')=='WeakBoundaryError' and n.args and isinstance(n.args[0],ast.Constant): raised.add(n.args[0].value)
strs={n.value for n in ast.walk(t) if isinstance(n,ast.Constant) and isinstance(n.value,str) and re.fullmatch(r'[A-Za-z0-9_.:]+',n.value)}
print('--- raised by the module but not named in the text')
for r in sorted(raised): print('  ', r, '' if r in txt else '   <- not in the text')
others=['ac_missing','ac_nonfinite','ac_not_a_number','ac_nonpositive','ac_ge_R','not_GO','internal_only','S4_not_settled','force_source_unqualified','wcheck','exclusion_source','exclusion_unreported','geom_increment_defect','no_bonded_face_in_bin','no_face_in_bin','bonded_only_row','boundary_row','no_face','zero_area','na','ok']
print('--- other reason words of the module'); 
for r in others: print('  ', r, r in strs, 'in text' if ('`'+r+'`') in txt else '<- not in the text')
names=re.search(r'def test_every_named_reason_is_in_the_text.*?for name in \((.*?)\):',tst,re.S).group(1)
print('--- names the test checks, and whether the module knows them')
for n in re.findall(r'"([^"]+)"',names): print('  ', n, 'module' if n in src else '<- NOT in the module')
print('--- reasons named in the text for this output and unknown to the module')
for n in ['ac_source_invalid','area_source_invalid','prior_hold_unsettled','no_hold_end_dump','no_S3_reference_dump','force_source_unqualified','S4_not_settled','wcheck_normal_na','exclusion_source','exclusion_unreported','bond_list_sha256','log_rel2pct','fixed_0.25']:
    print('  ', n, 'text' if n in txt else '-', 'module' if n in src else '<- NOT in the module')
