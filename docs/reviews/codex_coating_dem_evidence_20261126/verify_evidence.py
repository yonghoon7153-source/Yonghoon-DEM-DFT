"""Run from an extracted evidence directory. No network, third-party packages or simulator."""
import csv
import hashlib
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

here=Path(__file__).resolve().parent
def table(file):
    with (here/file).open(encoding='utf-8') as f:
        return list(csv.reader(f,delimiter='\t'))[1:]
def check(condition,message):
    if not condition:
        raise ValueError(message)
    print('PASS '+message)
with tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp)
    shutil.copyfile(here/'recalculate.py',folder/'recalculate.py')
    subprocess.run([sys.executable,'-I','-B',str(folder/'recalculate.py')],check=True)
    for name in ['numbers.tsv','assumptions.tsv']:
        check((folder/name).read_bytes()==(here/name).read_bytes(),'exact replay '+name)
cells={r[0]:float(r[3]) for r in table('numbers.tsv')}
extras={r[0]:float(r[1]) for r in table('assumptions.tsv')}
check(len(cells)==148,'148 unique arithmetic comparisons')
for p in ('SE–SE','SE–벽','AM_P–벽'):
    ratio=cells[p+' 1% 지름']/cells[p+' 1% 반지름']
    check(math.isclose(ratio,2**1.25,rel_tol=1e-10),'Hertz normalization '+p)
check(math.isclose(cells['B 동일 MF 채움에서 N']*extras['B 기준N 유지 때 순공간 채움']/18,100000,rel_tol=1e-10),'MF volume and count inverse')
check(cells['B1-U 반환 실개수 AM_P']+cells['B1-U 반환 실개수 AM_S']+cells['B1-U 반환 실개수 SE']==100000,'B1 observed total')
check(14 < cells['D1 0.5초 B2-U'] < cells['D1 0.5초 B2-C'] < 16,'S1-A nominal 0.5 s interval')
check(extras['S1-A 0.5초 비용 2배 B2-C'] < 48 < extras['S1-A 1초 비용 2배 B2-C'],'48 h split under doubled cost')
check(extras['SE–벽 반지름 E_SE 무한대 속도한계'] < 2.62,'fixed wall modulus ceiling')
literature=table('bibliography.tsv')
sources={r[1]:r for r in table('sources.tsv')}
check(len(literature)==23 and len({r[5] for r in literature})==23,'23 distinct canonical cards')
check(sum(r[4].startswith('10.') for r in literature)==22,'22 DOI and one PII-only record')
check(all(r[5] in sources for r in literature),'card paths in pinned source manifest')
if len(sys.argv)==2:
    # Two pins must already exist in this optional local repository.
    repo=Path(sys.argv[1]).resolve()
    for path,(ref,_,blob,sha,size) in sources.items():
        data=subprocess.check_output(['git','-C',str(repo),'show',ref+':'+path])
        check(len(data)==int(size) and hashlib.sha256(data).hexdigest()==sha and hashlib.sha1(b'blob '+str(len(data)).encode()+bytes([0])+data).hexdigest()==blob,'pinned source '+path)
