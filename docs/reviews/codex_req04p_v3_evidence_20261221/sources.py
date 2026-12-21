"""[직접 재현] 지정 문서와 출처의 바이트 및 행 대조. 시뮬레이션 모듈은 불러오지 않는다."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", newline="\n")
os.environ["GIT_NO_LAZY_FETCH"] = "1"
os.environ["GIT_ALLOW_PROTOCOL"] = "file"
base = "c56802b8e24f7470d256a01879f57329bfc89094"
lit = "92407ad1139f8db8b3ba4298140891b9bb139eba"
old = "c97008b49036458196b5bf092e01f4923f4402cb"
v2_base = "cd5c5171cd0bea60f8ee80ab6907c66f24346016"
runner_old = "d94c5586194a9b103125c43b1d5544eb7201457a"
src = {
    "v1": "docs/reviews/w_ad_req04_pellet_prereg_draft_20261208.md",
    "v2": "docs/reviews/w_ad_req04_pellet_prereg_draft_v2_20261215.md",
    "v3": "docs/reviews/w_ad_req04_pellet_prereg_draft_v3_20261221.md",
    "req": "docs/reviews/rebuttal_req04p_v3_request_20261221.md",
    "old": "docs/reviews/codex_review_req04p_prereg_20261214.md",
    "plan": "docs/reviews/fixplan_req04p_v2_20261215.md",
    "purpose": "docs/reviews/w_ad_purpose_20261215.md",
    "map": "scripts/req03_trackb_bpm_mapping.py",
    "run": "scripts/req03_trackb_pellet_runner.py",
    "two": "scripts/req03_trackb_twosphere.py",
    "area": "docs/reviews/w_ad_req04_area_ratio_method_20261208.md",
    "sent": "docs/data/wad_req4_send_20261209/wad_req04_order_reply_send.md",
    "r2": "docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md",
    "up": "docs/reviews/agy_req03_trackB_r1_recheck_evidence_20261207/lammps_098ffdefa525_bpm_excerpt.json",
    "cand": "docs/reviews/agy_req04_pellet_prereg_evidence_20261214/verify_req04p_prereg_output.txt",
    "agyold": "docs/reviews/agy_review_req04_pellet_prereg_20261214.md"
}
cards = [
    "litdb/papers/zunker2025_dem_large_deformation_compaction.md",
    "litdb/papers/var2026_sulfide_se_mechanical_properties_local_indentation_pellet.md",
    "litdb/papers/miss2026_insitu_conductivity_porosity_pressure_compaction.md"
]
card_ids = ["083dc910b67f8e54ab43d70c10263e85d8faf02d",
            "7c0f95a7d223f02fc96fa3b28f6c22359352b342",
            "64cfcc00fa02aec7039ecbc35831aae7ebbe82b0"]
p = argparse.ArgumentParser()
p.add_argument("--cache", type=Path, help="허용된 파일의 로컬 사본. 바이트 지문이 일치할 때만 사용")
cache = p.parse_args().cache
def git(*args, data=None):
    return subprocess.check_output(["git", *args], input=data)

def oid(ref, path):
    return git("rev-parse", "--verify", ref + ":" + path).decode().strip()

raw = {}
lines = {}
def check_blob(key, path, expected, alias=None):
    file = cache / (alias or Path(path).name) if cache else None
    b = file.read_bytes() if file and file.is_file() else git("cat-file", "blob", expected)
    assert git("hash-object", "--stdin", data=b).decode().strip() == expected, key
    raw[key] = b
    lines[key] = b.decode("utf-8-sig").splitlines()
    print(key, expected, hashlib.sha256(b).hexdigest(), len(b), path)

print("[직접 재현] pin", base, "local litdb", lit)
print("key blob sha256 bytes repo-path")
for k, f in src.items():
    check_blob(k, f, oid(base, f))
check_blob("before", src["run"], oid(runner_old, src["run"]), "runner_d94.py")
for i, (f, expected) in enumerate(zip(cards, card_ids)):
    if not cache:
        assert oid(lit, f) == expected
    check_blob("card"+str(i), f, expected)
for key, ref in [("v1", old), ("v2", v2_base), ("run", old), ("map", old), ("two", old)]:
    assert oid(ref, src[key]) == oid(base, src[key])
    print("same blob", key, ref, base)
for k in ("v1","v2","v3"):
    assert Path(src[k]).read_bytes() == raw[k]
for a,b in [("v1","v2"),("v2","v3")]:
    r = subprocess.run(["git","diff","--no-index","--no-ext-diff","-U0",src[a],src[b]],
                       stdout=subprocess.PIPE, check=False)
    assert r.returncode == 1
    d = r.stdout.splitlines()
    print(a,b,"added removed",sum(s.startswith(b"+") for s in d[4:]),
          sum(s.startswith(b"-") for s in d[4:]))
    print("hunks", " ".join(x.split(b"@@")[1].strip().decode() for x in d if x.startswith(b"@@")))
for k in ("v3","req"):
    prev = git("show", base+"^:"+src[k]).splitlines()
    now = raw[k].splitlines()
    assert len(prev)==len(now)
    print("parent to pin changed lines", k, [i for i,(a,b) in enumerate(zip(prev,now),1) if a!=b])

def same(a,b,lo,hi,start):
    x = raw[a].splitlines(True)[lo-1:hi]
    y = raw[b].splitlines(True)[start-1:start+hi-lo]
    assert x == y and len(x) == hi-lo+1, (a,lo,hi,b,start)
    print("same bytes", a, lo, hi, b, start, start+hi-lo)
for group in [(45,46,53),(90,91,135),(160,164,284)]:
    same("v1","v2",*group)
for n in (47,48):
    def nums(s):
        import re
        return re.findall(r"\d+(?:\.\d+)?", s.split("⚠")[0].split("→")[0])
    x,y = nums(lines["v1"][n-1]),nums(lines["v2"][n+7])
    assert x==y
    print("same input numbers before qualification", n,n+8,x)
for group in [(30,31,48),(33,43,51),(45,89,63),(99,113,117),(114,135,133),
              (138,142,158),(150,154,172),(157,174,181),(176,179,204),
              (184,203,254),(205,209,276),(211,213,287),(215,289,307),
              (308,318,419),(320,353,431),(342,353,453)]:
    same("v2","v3",*group)
for group in [(811,811,1138),(723,723,1050),(590,590,890),(632,632,955),(442,446,446),(842,845,1169)]:
    same("before","run",*group)
for k,n in [("before",592),("run",893)]:
    assert "TemporaryDirectory" in lines[k][n-1]
print("runner 592 -> 893: temp directory now conditional")
print("[원자료 대조] source line anchors")
def anchor(k, entries):
    for n,token in entries:
        assert token in lines[k][n-1], (k,n,token)
    print(k, " ".join(str(n)+"="+s for n,s in entries))
anchor("map",[(163,"E_star_si * a_si"),(170,"G_shear_si"),(174,"1 - B^4"),
              (177,"W * A_b_si"),(180,"f_rc_si / A_b_si"),(185,"rs * f_rc_si"),
              (189,"k_t_si"),(190,"k_b_si"),(191,"f_rc_si * a_si"),(198,"m_red_si / k_r_si")])
anchor("run",[(384,"1e-3"),(396,"a_bin"),(404,"smooth=False"),(438,"m_red_pg"),
              (443,"I_red"),(552,"2.0"),(554,"min_lat_steps"),(558,"H_free"),(726,"len({"),(727,"< min_steps"),(955,"smooth no"),
              (960,"pressure NULL virial"),(1435,"pbc_corrupt"),(1937,"upstream_single_pbc_bug")])
anchor("two",[(115,"frame average")])
anchor("up",[(280,"Fr_elastic_mag"),(313,"fabs(Fr_elastic_mag)")])
anchor("r2",[(216,"ρ_cl"),(217,"f_rc,med"),(223,"pure_bond_network")])
anchor("area",[(46,"경계"),(107,"1.42"),(110,"2.83"),(115,"3,775")])
anchor("sent",[(65,"1.73–1.79"),(67,"30 %"),(125,"3.5–8.5"),(127,"189.8")])
anchor("card0",[(103,"0.08"),(103,"0.125"),(104,"1e4"),(105,"2/7"),(106,"1.0"),
                (108,"0.08√"),(109,"0.95"),(110,"50"),(124,"4.4"),(125,"1.1"),(348,"δ"),(354,"0.95")])
anchor("card1",[(21,"1.87"),(29,"530"),(38,"0.775"),(148,"38 %"),(157,"600 MPa")])
anchor("card2",[(30,"Fig. 4a"),(73,"1.87"),(96,"1.62"),(136,"0.30"),(136,"0.04")])
anchor("agyold",[(65,"0.322"),(67,"2.1969"),(93,"0.20 GPa"),(94,"22.5"),(134,"0.5 MPa"),(135,"2,112")])
anchor("cand",[(99,"4.667"),(102,"2.457"),(103,"6.224")])
print("v3 listed blanks", [i for i,s in enumerate(lines["v3"],1) if "⬜" in s])
print("v3 summary contains literal fields", {key: key in lines["v3"][291] for key in
      ("n_cross_B05","n_cross_B1","n_enter","n_preexisting","n_new","unbonded_face_frac","T_n_max_MPa","F_sc","t_f_MPa")})
print("OK (document identity, line anchors only)")
