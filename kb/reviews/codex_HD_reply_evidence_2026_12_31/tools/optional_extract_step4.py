"""Optional recapture from a pinned tree with Step 4 ONLY. Exports a slim audit. No executable calculations."""
import hashlib,lzma,json,sys,re,math
from pathlib import Path
D=Path(__file__).resolve().parents[1]
base=Path('db/raw/zn_step4_2026_12_28/gabia_1230_092706')
W=Path(sys.argv[1])/base
sha=lambda b:hashlib.sha256(b).hexdigest()
def ls(n):
    return {x[66:]:x[:64] for x in (W/n).read_text(encoding='utf-8').splitlines() if len(x)>=67}
a,b,c=(ls(n) for n in ('RAW_SHA256SUMS','SHA256SUMS','TEXT_SHA256SUMS'))
V={}
for stem in ('w6__A3','w5__B1','coo_w4__B8','w5_out1__A9','coo_w4_out1__B14','coo_w5__R1'):
    for suf in (('hy','rz') if stem=='coo_w5__R1' else ('fq','hy','rz')):
        tag=stem+'_'+suf
        pp=tag+'/'+tag+'.out'
        r=tag+'/receipt.json'
        blob=(W/(pp+'.xz')).read_bytes()
        rec=(W/r).read_bytes()
        raw=lzma.decompress(blob)
        receipt=json.loads(rec)
        assert sha(blob)==b[pp+'.xz'] and sha(raw)==c[pp] and receipt['out_sha256']==a[pp] and sha(rec)==b[r],tag
        assert receipt['state']=='done' and receipt['rc']==0
        lines=raw.decode('utf-8',errors='replace').splitlines()
        def last(pat):
            vals=[(i+1,float(m[1])) for i,l in enumerate(lines) if (m:=re.search(pat,l))]
            return vals[-1]
        rad=last(r'Radius for Zn used is.*?=\s+([0-9.]+)')
        assert rad[1]==(1.39 if suf=='rz' else 2.1)
        E=last(r'FINAL SINGLE POINT ENERGY\s+([\-+.0-9]+)')
        G=last(r'Final Gibbs free energy\s+\.\.\.\s+([\-+.0-9]+)') if suf=='fq' else None
        assert abs(E[1]-receipt['summary']['E'])<1e-9 and (not G or abs(G[1]-receipt['summary']['G'])<1e-8)
        V[tag]={'xz':sha(blob),'uploaded_text':sha(raw),'receipt':sha(rec),'original_sha_as_recorded':a[pp],'radius_line_A':rad,'E_line_Eh':E,'G_line_Eh':G}
payload={'source':base.as_posix(),'note':'Step 4 only. Matched compressed and decompressed uploaded files and the receipt. Pre-redaction digest compared with its record, not rehashed from private originals. coo_w5 main E and G are taken only from the released Step 4 reading.','verified':V}
(D/'data/step4_trace.json').write_bytes((json.dumps(payload,indent=1)+'\n').encode())
print('Step 4 traced',len(V))
