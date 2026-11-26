"""Read-only receipt for the supplied ZIP and optional matching Markdown file."""
import hashlib
import json
import sys
import zipfile
from pathlib import Path

expected_zip='41c49842c738258229b3925476779fd33f33f5d7c674a86f3fdcf8c212f5fd0f'
expected_md='5218367fd1e932e4d559352bd4a8f07850d095241e3f75b205c1c4cd405bb1e5'
digest=lambda b: hashlib.sha256(b).hexdigest()
data=Path(sys.argv[1]).read_bytes()
assert digest(data)==expected_zip
with zipfile.ZipFile(sys.argv[1]) as z:
    names=z.namelist()
    assert len(set(names))==len(names) and z.testzip() is None
    sums={name:h for h,name in (line.split(maxsplit=1) for line in z.read('SHA256SUMS').decode('utf-8-sig').splitlines())}
    assert set(sums)==set(names)-{'SHA256SUMS'}
    assert all(digest(z.read(n))==h for n,h in sums.items())
    doc=z.read('files/docs/reviews/coating_dem_s0_prereg_draft_20261126.md')
    assert digest(doc)==expected_md
    chain=json.loads(z.read('CHAIN.json').decode('utf-8-sig'))
    assert chain['base_commit']=='75f2f7099c9e5a325bf694ce20e00e857e00246e'
    assert chain['tip_commit']=='af109ec5bb8b7b698af2353f6d33cc9996bce6ae'
    print('ZIP SHA256',digest(data),'CRC/members',len(names),'manifest',len(sums))
    print('document SHA256',digest(doc),'Git blob',hashlib.sha1(b'blob '+str(len(doc)).encode()+bytes([0])+doc).hexdigest())
    print('declared base',chain['base_commit'],'tip',chain['tip_commit'])
if len(sys.argv)>2:
    assert Path(sys.argv[2]).read_bytes()==doc
    print('standalone document byte-equal YES')
