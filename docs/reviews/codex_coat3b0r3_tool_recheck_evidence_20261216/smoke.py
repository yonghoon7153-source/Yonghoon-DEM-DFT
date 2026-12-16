"""Inspect the original tiny test_11 exception with unchanged inputs."""
from pathlib import Path
import sys
from unittest.mock import patch
sys.path.insert(0,str(Path.cwd()))
from scripts import test_coating_mpm_stage3b0_r3 as t
d=t._drv()
original=d.run_smoke
def tap(*args,**kw):
    rec=original(*args,**kw)
    ex=rec['exception']
    print(kw['seed'],kw['cells'],kw['attempt'],rec['status'],ex['first_repo_module'],ex['timing'],ex['phase'])
    return rec

with patch.object(d,'run_smoke',tap):
    case=t.TestR3ObserverSmoke('test_11_one_step_nan_is_tech_arm_and_repeat_is_fail')
    case.setUpClass()
    case.debug()
    case.tearDownClass()
print("test_11 OK")
