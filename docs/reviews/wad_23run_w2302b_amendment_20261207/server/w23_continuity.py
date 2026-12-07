"""agy W23B-1207 조건 1 (b) · W23B-P202 운영 가드 — 395821 반환 tar (sha256 앞자리로 찾음) 와 원 출력 폴더의 연속 확인.  읽기만 (쓰기 0).
사용: python3 -I w23_continuity.py <원 번들 폴더> <원 출력 폴더> <tar sha256 앞자리>  → 끝 줄 CONTINUITY_OK | CONTINUITY_FAIL | CONTINUITY_NO_TAR"""
import glob, hashlib, os, sys, tarfile
B, SRC, PREFIX = sys.argv[1], sys.argv[2], sys.argv[3]
def h_file(p):
    x = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): x.update(b)
    return x.hexdigest()
cands = sorted(set(glob.glob(os.path.join(B, '*.tar.gz')) + glob.glob(os.path.join(B, '*.tgz')) + glob.glob(os.path.expanduser('~/*.tar.gz')) + glob.glob(os.path.expanduser('~/*.tgz'))))
hit = None
for c in cands:
    hv = h_file(c)
    print(f"cand {hv[:16]} {os.path.basename(c)}")
    if hv.startswith(PREFIX) and hit is None: hit = c
if hit is None: print("CONTINUITY_NO_TAR (sha256 이 " + PREFIX + " 로 시작하는 tar 없음)"); sys.exit(0)
print("tar =", os.path.basename(hit))
top = os.path.basename(SRC.rstrip('/'))
with tarfile.open(hit, 'r:*') as t0:
    allnames = [(n[2:] if n.startswith('./') else n) for n in t0.getnames()]
base = B if any(n == top or n.startswith(top + '/') for n in allnames) else SRC
print('기준 폴더 =', 'B (tar 안 이름이 out 폴더로 시작)' if base == B else 'out 폴더 (tar 안 이름이 out 폴더 안쪽)')
same = diff = miss = 0; names = set(); bad = []
with tarfile.open(hit, 'r:*') as t:
    for m in t:
        if not m.isfile(): continue
        rel = m.name[2:] if m.name.startswith('./') else m.name
        names.add(rel)
        p = os.path.join(base, rel)
        if not os.path.isfile(p): miss += 1; bad.append('missing ' + rel); continue
        x = hashlib.sha256(); f = t.extractfile(m)
        for b in iter(lambda: f.read(1 << 20), b''): x.update(b)
        if x.hexdigest() == h_file(p): same += 1
        else: diff += 1; bad.append('diff ' + rel)
extra = []
for root, _, files in os.walk(SRC):
    for fn in files:
        rel = os.path.relpath(os.path.join(root, fn), base)
        if rel not in names: extra.append(rel)
print(f"members_same={same} diff={diff} missing_on_disk={miss} extra_on_disk={len(extra)} (out 폴더 = {top})")
for s in (bad + ['extra ' + e for e in extra])[:10]: print('  ', s)
print("CONTINUITY_OK" if same > 0 and diff == 0 and miss == 0 and not extra else "CONTINUITY_FAIL")
