"""Export two fix1 inputs plus the test's old environment fixture. No checkout or remote."""
from pathlib import Path
from hashlib import sha256
import os, subprocess as sp,sys
sys.stdout.reconfigure(encoding='utf-8',newline='\n')
os.environ.update(GIT_NO_LAZY_FETCH="1",GIT_ALLOW_PROTOCOL="file")
base="5b0a0ba95f16fbc6e195ff664945f4baeacb3f74"
backup="d4c18ecea5d0686a98f5a69624c55d27a3ae3bbc"
side="990c2d9832f52515973afd3517a28c40312f9ea3"
c="cfbe44e6c1665e8b36b177337a8e1a061d7ecdd1"
folder="docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v07_fix_evidence_20261216/server_block"
target=Path(sys.argv[1]).resolve()
assert Path.cwd().resolve() not in (target,*target.parents)
def git(*args):
    return sp.check_output(["git","-c","safe.directory="+Path.cwd().as_posix(),*args])
git("merge-base","--is-ancestor",base,backup)
print("main pin in backup fetch",base,backup)
marker=folder+"/W1H-V07-RECHECK-1216_addendum_fix1.md"
assert git("log","-1","--format=%H","--diff-filter=A",side,"--",marker).decode().strip()==c
print("fix1 addendum",c,"in",side)
for f,expected in [
    ("w1h_v07_block_1_prepare_fix1.txt","5e5f5fd1bc9b7642884342a00c2b49460a25ab392d75cba6b707ddc3a9e73ae3"),
    ("fix1_tests/test_fix1.sh","f176535ce49e84e3e87aaa3e814c8089fde0234669a29edc2de915fc0ecb861e"),
    ("w1h_v07_block_1_prepare.txt","dc55f2dcec22db9a1b2da1c7293bf361948f4b1240e9940a4fa6f9a37d9428f7")]:
    b=git("show",c+":"+folder+"/"+f)
    assert sha256(b).hexdigest()==expected
    dest=target/f
    dest.parent.mkdir(exist_ok=True,parents=True)
    if dest.exists():
        assert dest.read_bytes()==b
    else:
        dest.write_bytes(b)
    print(f,len(b),expected)
print("INPUTS_OK")
