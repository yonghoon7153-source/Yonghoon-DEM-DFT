"""HF P0-5 의 확인 — 기준 계산에서 Na 에 속껍질의 함수만 준 것이 [전자가 분자에 앉은 꼴 − 받기 전] 을 속껍질 상관용 기저 (cc-pCVTZ) 에서 얼마나 어긋나게 하나. ORCA 처럼 Na 의 1s 만 얼린다. '1s2s2p' 는 2s · 2p 까지 얼린 값이다 (FEC 에서는 그 궤도가 F 의 2s 와 섞여 있어 쓰지 않는다). python core_basis.py <저장소의 세트 폴더> <분자 ec|fec>   (pyscf 가 있어야 한다 · 분자 하나에 4 분쯤)
세트의 시작 구조 (이완 전) 를 그대로 쓴다. 우리 결과가 아니라 어긋남의 크기만 본다. 기체 · HF + MP2 · aug-cc-pVTZ (Na 만 바꾼다)."""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.abspath(sys.argv[1]), "..", "..", "..", "tools", "sib")); sys.dont_write_bytecode = True
import numpy as np
from pyscf import df, gto, scf, mp, lib
import red_orca as R
lib.num_threads(int(os.environ.get("OMP_NUM_THREADS", "2"))); SET, nm = sys.argv[1:3]; H = 27.211386


def core(): return [[{"S": 0, "P": 1, "D": 2}[sh]] + [[e, c] for e, c in pr] for sh, pr in R.CORE["Na"]]


def mol(a, q, spin, na):
    b = {e: "aug-cc-pvtz" for e in {x for x, _ in a} if e != "Na"}; b["Na"] = core() if na == "core" else gto.basis.load(na, "Na")
    return gto.M(atom=[(e, p) for e, p in a], basis=b, charge=q, spin=spin, verbose=0, max_memory=6500)


def fit(m, kind):                                              # Na 의 맞춤 기저: 가장 넓은 cc-pCVTZ 에서 고르게 만든 것 하나를 두 기저에 똑같이 쓴다
    big = gto.M(atom="Na 0 0 0", basis={"Na": "cc-pcvtz"}, spin=1, verbose=0); aux = df.aug_etb(big, beta=1.8)["Na"]; return {"default": "aug-cc-pvtz-" + kind, "Na": aux}


def one(a, q, spin, na, dm0=None, m0=None):
    m = mol(a, q, spin, na); f = (scf.UHF(m) if spin else scf.RHF(m)).density_fit(auxbasis=fit(m, "jkfit")); f.conv_tol = 1e-8; f.max_cycle = 150
    f.kernel(scf.addons.project_dm_nr2nr(m0, dm0, m) if dm0 is not None else None)
    ao = m.aoslice_by_atom(); i = [e for e, _ in a].index("Na"); sl = slice(ao[i, 2], ao[i, 3]); S = f.get_ovlp(); dm = f.make_rdm1(); nas = float(np.trace(((dm[0] - dm[1]) @ S)[sl, sl])) if spin else 0.
    heavy = sum(e in "COF" for e, _ in a); o = {"HF": float(f.e_tot), "ok": bool(f.converged), "Na 스핀": round(nas, 2)}

    def cold(C, occ, deep):
        n = heavy + 1; w = np.einsum("pi,pi->i", C[sl], (S @ C)[sl]); no = int((occ > 0).sum()); return list(range(n)) + (sorted(sorted(range(n, no), key=lambda k: -w[k])[:4]) if deep else [])
    for lab, deep in (("1s", False), ("1s2s2p", True)):
        fz = [cold(f.mo_coeff[s], f.mo_occ[s], deep) for s in (0, 1)] if spin else cold(f.mo_coeff, f.mo_occ, deep); pt = mp.dfump2.DFUMP2(f, frozen=fz) if spin else mp.dfmp2.DFMP2(f, frozen=fz)
        pt.with_df = df.DF(m, auxbasis=fit(m, "ri")); pt.kernel(); o[lab] = float(pt.e_corr)
    return o, dm, m


E = {}
for st, spin, q in (("p1", 0, 1), ("b1", 1, 0)):
    a = R.read_xyz(f"{SET}/starts/na_{nm}__{st}.xyz"); t = time.time(); r, dm, m = one(a, q, spin, "core"); E["core", st] = r; print(nm, st, "core", r, f"{time.time() - t:.0f} s", flush=True)
    t = time.time(); r, *_ = one(a, q, spin, "cc-pcvtz", dm, m); E["pcv", st] = r; print(nm, st, "cc-pCVTZ", r, f"{time.time() - t:.0f} s", flush=True)
T = lambda k: (E[k, "b1"]["HF"] + E[k, "b1"]["1s"] - E[k, "p1"]["HF"] - E[k, "p1"]["1s"]) * H
print(f"{nm}: [b − p] (HF + MP2 · Na 의 1s 만 얼림) 우리 기저 {T('core'):+.4f} · cc-pCVTZ {T('pcv'):+.4f} · 어긋남 {T('core') - T('pcv'):+.4f} eV")
