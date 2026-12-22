# Written for the module as it was at commit 83ff3aa95: V7_TREE = a checkout of that commit (the paths of the reviewer's machine are taken out).
TREE=__import__('os').environ['V7_TREE']
import sys,hashlib,math,io,csv
sys.path.insert(0,TREE+'/scripts')
import req04_weak_boundary as wb, test_req04_weak_boundary as T
from fractions import Fraction as F
H=lambda b:hashlib.sha256(b).hexdigest()
def t(label,fn):
    try: r=fn(); print(f"{label:<60} accepted {('-> '+str(r)[:150]) if r is not None else ''}")
    except wb.WeakBoundaryError as e: print(f"{label:<60} REFUSED {str(e)[:100]}")
    except Exception as e: print(f"{label:<60} CRASH {type(e).__name__} {str(e)[:100]}")
c=T.wb.handover_copies(T.make_run())["hold_2p5"]; raw=c.faces_csv
rd=lambda b,h=None:(lambda:len(wb.read_face_copy(b,h or H(b))))
t("CRLF, old hash",rd(raw.replace(b'\n',b'\r\n'),c.faces_sha256)); t("CRLF, new hash",rd(raw.replace(b'\n',b'\r\n')))
t("BOM, new hash",rd(b'\xef\xbb\xbf'+raw)); t("no last newline, new hash",rd(raw[:-1]))
rows=raw.decode().split('\n'); rev='\n'.join([rows[0]]+rows[1:-1][::-1]+['']).encode()
t("rows reversed, new hash",rd(rev)); t("row dropped, new hash",rd('\n'.join(rows[:2]+rows[3:]).encode())); t("row doubled, new hash",rd('\n'.join(rows[:3]+rows[2:]).encode()))
# spreadsheet re-save: 15 significant digits
def resave(b,fmt):
    out=[]
    for k,r in enumerate(csv.reader(io.StringIO(b.decode()))):
        if k: r=[(fmt%float(x) if (';' not in x and i in range(13,34) and x.replace('.','').replace('-','').replace('e','').isdigit() and '.' in x) else x) for i,x in enumerate(r)]
        out.append(','.join(r))
    return ('\n'.join(out)+'\n').encode()
t("re-saved with 15 digits, new hash",rd(resave(raw,'%.15g'))); t("re-saved with 6 digits, new hash",rd(resave(raw,'%g')))
print()
print("--- one verdict per input? order of the bad bonds decides the reason")
nan=float('nan')
for a in ([nan,0.0,0.1],[0.0,nan,0.1],[0.6,0.0,0.1],[0.0,0.6,0.1],[None,nan,0.1]):
    t(f"a_c,req = {a}",lambda:wb.log_radius_bins(a,"0.5"))
print("--- unit normal is not checked")
for n in (("0.4","0","0.8"),("0.3","0.2","0.7")):
    u=math.sqrt(sum(float(x)**2 for x in n)); print(n,'|n|=%.3f'%u,'bin as given',wb.orient_bin(n[2]),'| bin of the unit normal',wb.orient_bin(repr(float(n[2])/u)))
r=T.make_run(); r=r._replace(faces=(r.faces[0],r.faces[1]._replace(n=("0.4","0","0.8")))+r.faces[2:])
t("run with that raw centre-to-centre vector as normal",lambda:list(wb.handover_copies(r)))
print("--- the same radius written in two ways")
d=wb.bond_list_digest
a=T.make_run(a_req=("0.05","0.1","0.25","0.07","0.12")); b=T.make_run(a_req=("0.050","0.1","0.25","0.07","0.12"))
print("0.05 vs 0.050: same digest?", d(a)==d(b), '| same a_used?', [x.a_used_um for x in a.bonds]==[x.a_used_um for x in b.bonds])
u=wb.log_radius_bins(["0.000005","0.35"],"0.5").a_used[0]; print("module a_used text",u,"| shortest round-trip text",repr(float(u)))
print("--- the 3.0 table gives the 2.5 cell's break columns although 2.5 is HOLD")
run=T.make_run(qual={"hold_2p5":dict(T.HOLD),"hold_3p0":dict(T.GO)})
c3=wb.handover_copies(run)["hold_3p0"]; inside=wb.table_rows(run,"hold_2p5")
ok=0
for x,y in zip(csv.DictReader(io.StringIO(c3.table_csv.decode())),inside):
    cum25=int(x["n_bond_S3"])-int(x["n_entry_alive"]); ok+= (str(cum25)==y["n_break_cum_since_S3"]==y["n_break_S4_interval"])
print("rows of 16 where the HOLD cell's two break counts follow from the shipped 3.0 table:",ok)
print("--- 'change the other hold's history -> same bytes'")
f=lambda br:wb.handover_copies(T.make_run(qual={"hold_2p5":dict(T.HOLD),"hold_3p0":dict(T.GO)},broken=br))["hold_3p0"]
A=f(("hold_2p5","","","","")); B=f(("","","","","")); C=f(("hold_3p0","","","",""))
print("bond 1 breaks in 2.5 vs never: 3.0 copy same bytes?",A.faces_csv==B.faces_csv,"| breaks in 2.5 vs in 3.0:",A.faces_csv==C.faces_csv,'(table:',A.table_csv==C.table_csv,')')
print("--- labels the text wants next to the numbers")
run=T.make_run(qual={"hold_2p5":dict(T.GO,s4_wcheck_components="normal_only"),"hold_3p0":{}})
k=wb.handover_copies(run)["hold_2p5"]; txt=(k.faces_csv+k.table_csv).decode()
print("normal_only run: 'normal_only' in face copy",'normal_only' in k.faces_csv.decode(),'| in table','normal_only' in k.table_csv.decode(),'| any sentence on survival using four components',('네 성분' in txt))
print("n_face_multi_bond>0:",[x['n_face_multi_bond'] for x in csv.DictReader(io.StringIO(k.table_csv.decode()))][:1],"| sentence about capacity sum in the files",('피크' in txt or '용량' in txt))
print("columns about seeds left (n=2)",[c for c in wb.TABLE_COLUMNS if 'seed' in c or 'n_bed' in c],"| '생존 결합 한정' in files",'생존 결합 한정' in txt, "| pressure_history / omitted class / area basis in the face copy",[x in wb.COPY_COLUMNS for x in ('pressure_history','omitted_repulsion_class','area_basis')], '| area_basis in table','area_basis' in wb.TABLE_COLUMNS)
