"""Inputs actually used. Run from root with the review pin available locally.
DEVELOPMENT_DATA_ONLY / physics_result=false.
"""
from hashlib import sha256
from importlib.metadata import version
import platform
from pathlib import Path
import subprocess
import sys
PIN="0d557074fdfb0825aeabaeef8694cc3eb8f64392"
BEFORE="2bfe70bfa6aa9f7851a74669c474c99f0e84e189"
files=[
"scripts/suyoung_3d_shear_dev.py","scripts/test_suyoung_3d_shear_dev.py","scripts/suyoung_3d_engine_v2.py",
"docs/data/suyoung_3d_shear_dev_20261230/README.md","docs/reviews/rebuttal_mpm3d_shear_request_20261230.md"]
def git(*args):
    return subprocess.check_output(["git",*args])
if __name__=="__main__":
    print("DEVELOPMENT_DATA_ONLY physics_result=false")
    print("review pin",PIN)
    print(platform.system(),platform.machine(),"Python",platform.python_version(),git("--version").decode().strip())
    print(" ".join(k+" "+version(k) for k in ("numpy","scipy","taichi")))
    for f in files:
        b=git("show",PIN+":"+f)
        assert Path(f).read_bytes()==b
        print("equal",sha256(b).hexdigest(),len(b),f)
    old=sha256(git("show",BEFORE+":"+files[0])).hexdigest()
    assert old=="2a12ae9ad8ba86bb2d2cbeaeafd19593c642e36535330c2d7f9074db77e6455d"
    print("previous tool",BEFORE,old)
    print("changes in tool, tests, engine")
    print(git("diff","--numstat",BEFORE,PIN,"--",*files[:3]).decode().strip())
    assert not git("diff","--numstat",BEFORE,PIN,"--",files[2])
