"""Repository-root check. Requires the pinned blobs locally. No remote lookup."""
import hashlib, os, re, subprocess
from pathlib import Path
import sys
sys.stdout.reconfigure(encoding="utf-8",newline="\n")

os.environ['GIT_NO_LAZY_FETCH'] = '1'
base = 'a360abd40d009f1641c008b53633dc2d60e81ecd'
reg = 'docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md'
req = 'docs/reviews/rebuttal_coat3b0r3_prereg_request_20261216.md'
geom = 'docs/reviews/coating_stage3b0_c0_diag_20261215/'
plan = 'docs/reviews/coating_3b0r2_hold_disposition_plan_20261215.md'
raw = 'docs/data/coating_stage3b0_c0_diag_20261215/'
a = 'scripts/coating_mpm_stage3a.py'


def git(*args):
    return subprocess.check_output(['git', '-c', 'safe.directory='+Path.cwd().as_posix(), *args])


def changes(rev, path):
    return git('diff', '-U0', rev+'^', rev, '--', path).decode().splitlines()


print('review', git('rev-parse', base).decode().strip())
print('v0.1 to pin', git('diff','--numstat','f3c89cc97',base,'--',reg).decode().strip())
diff = git('diff','-U0','f3c89cc97',base,'--',reg)
print('registration diff sha256', hashlib.sha256(diff).hexdigest())
for token in ['s404','35.75','TECH_HOLD','1.677','BLAS','S9','L-A']:
    print(token, 'lines removed/added', *[sum(l.startswith(op) and token in l for l in diff.decode().splitlines()) for op in '-+'])
print('pin vs parent',git('diff','--numstat',base+'^',base).decode().strip())
for start in (base+'^','f3c89cc97'):
    assert git('diff','--name-only',start,base,'--','scripts','docs/data') == b''
    print('changed scripts and data paths', start, 0)
for rev in ['3fde4e512','ddaec68f0','658818e74','4d88d1f3b','bbb1e2723','c519ab7f0','f3c89cc97','6fc4be09',base]:
    print(git('show','-s','--format=%H %aI',rev).decode().strip())
    if rev in ['3fde4e512','ddaec68f0']:
        for l in changes(rev,a):
            if l.startswith(('+','-')) and ('ord_ok =' in l or 'upper cap removed' in l):
                print(l)
    if rev not in ['3fde4e512','ddaec68f0']:
        print(git('diff','--name-status',rev+'^',rev,'--',plan,raw+'README.md',geom+'README.md',reg,req,geom+'geom_s404_20261216.json').decode().strip())
for rev in ('658818e74',base):
    t = git('show',rev+':'+plan).decode().splitlines()
    for phrase in ('격자마다 시간쌍','시간 검사는 36c 쌍으로','P_dwell 은 C-1 그대로'):
        pos=[i for i,l in enumerate(t,1) if phrase in l]
        assert pos
        print(rev[:9],phrase,pos)
# File-name hits only. Exclude review outputs, unrelated tracks and restricted material BEFORE reading.
paths = git('ls-tree','-r','--name-only',base,'--','scripts','docs/reviews','docs/data','docs/collab').decode().splitlines()
def allowed(x):
    if re.search(r'(?i)verdict_results|preattack|altA|_evidence_|rint|req0[34]|w_ad|wave1h|review_|(?:2b_20261203/)(?!preregistration\.md$)',x):
        return False
    return (x.startswith('scripts/') and x.endswith('.py') and 'coat' in x
            or x.startswith(('docs/data/coating_','docs/reviews/coating_'))
            or x.startswith('docs/collab/claude_to_') and '_coating-' in x or x == req)
rx = re.compile(rb"""_S404\b|seed["']?[ =:]+404\b|\bs404\b""")
hits=[]; count=0
for name in filter(allowed,paths):
    b=git('show',base+':'+name)
    count+=1
    if rx.search(b):
        hits.append(name)
print('s404 scoped paths',count,'matches',hits)
print('matches outside v0.2 trio',len(set(hits)-{reg,req,geom+'geom_s404_20261216.json'}))
