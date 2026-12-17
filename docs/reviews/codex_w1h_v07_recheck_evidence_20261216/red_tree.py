"""Read approved pinned sources only. Write a disposable, separate comparison tree."""
import os, sys, subprocess as sp
from pathlib import Path
target=Path(sys.argv[1]).resolve()
assert not target.exists() and Path.cwd().resolve() not in target.parents
g="docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783"
f="docs/data/suyoung_3d_wave1f_20261211"
paths=["scripts/"+s+".py" for s in ("suyoung_3d_wave1h","test_suyoung_3d_wave1h","suyoung_3d_wave1g","suyoung_3d_am_benchmark","suyoung_3d_stage4_dev","additives")]
paths+=["docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md",f+"/tau2_geom16_all8.json",f+"/return_402802/out/w1f_m3_mu25_v0025_10c_s101.json"]
for name in ("10c_s202","12c_s101","12c_s202"):
    for pref in ("out_wave1g/","post_stage1/t16_"):
        paths.append(f"{g}/{pref}w1g_m3_mu25_v0025_{name}.json")
os.environ.update(GIT_NO_LAZY_FETCH="1",GIT_ALLOW_PROTOCOL="file")
for src in paths:
    data=sp.check_output(["git","-c","safe.directory="+Path.cwd().as_posix(),"show","2bb61c9b1ade1c938cd13e71e926c382d3a5530b:"+src])
    dst=target/src
    dst.parent.mkdir(exist_ok=True, parents=True)
    dst.write_bytes(data)
print("red files",len(paths))
