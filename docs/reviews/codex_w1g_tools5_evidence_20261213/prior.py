"""Run the archived mock probes. Change only the e2 runner pin, in a temporary copy."""
from pathlib import Path
import hashlib, json, tempfile, sys, os, subprocess
root=Path(sys.argv[1]).resolve()
pins={"e1":(4,"0f70c1e225e1ccb07465974454565327acba6cb814ee146d21b5388fb6659e20"),
      "e2":(4,"0e088f9d8e5540ea25ae1406386b851455429e233ea5c3cc3576d2e56c912e7e"),
      "runner_replay":(3,"8ecc02dbd80f0cf10db0472dc847752c3709dc80f477cddb3580d3caf2350c2c")}
new=b"54b82c8aee24511381253768b7e73ef93e64cf10ee3d5a491d55e41de7158b82"
old=b"aa0141b59b9652400c21f9aa6baf38bd1005177dfa5f2731afa6714fbc1794dd"
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha((root/"docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_run.sh").read_bytes())==new.decode()
for name in sys.argv[2:]:
    no,expected=pins[name]
    p=root/f"docs/reviews/codex_w1g_tools{no}_evidence_20261213"/(name+".py")
    raw=p.read_bytes()
    assert sha(raw)==expected
    with tempfile.TemporaryDirectory() as tmp:
        if name=="e2":
            assert raw.count(old)==1
            p=Path(tmp)/"e2.py"
            p.write_bytes(raw.replace(old,new))
        data=subprocess.check_output([sys.executable,"-B","-X","utf8",str(p),str(root)],env={**os.environ,
                                     "PYTHONDONTWRITEBYTECODE":"1","OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1"})
        assert json.loads(data)
        Path("prior_"+name+".json").write_bytes(data)
        print(name,sha(p.read_bytes()),sha(data),flush=True)
