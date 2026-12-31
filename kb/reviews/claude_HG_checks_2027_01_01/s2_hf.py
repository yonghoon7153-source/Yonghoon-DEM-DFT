"""s2_hf.py — 하트리–폭 라디칼의 <S²> 가 고비 근처에서 얼마나 되나 (문턱 0.10 이 정상인 기준 계산을 막지 않나 보려고). 시작 구조 (싼 방법으로 낸 꼴) 에서만 냈다. 에너지는 찍지 않는다.
  <pyscf 가 있는 python> s2_hf.py na_ec__b1 na_ec__t2_c1 …      (저장소의 맨 위에서 · 기저 def2-SVPD · 하나에 15 – 50 초)
⚠ 여기서는 이온에도 온전한 기저를 줘서, EMC 의 고비 둘은 전자가 Na 로 갔다. 우리 기준 계산은 이온에 속껍질의 기저만 준다.
"""
import sys, time, glob, os, numpy as np
from pyscf import gto, scf, dft, lib
lib.num_threads(1)
D="db/inputs/sib_reduction_2026_12_30/starts/"
for n in sys.argv[1:]:
    t0=time.time(); L=open(D+n+".xyz").read().split("\n"); a=[(l.split()[0],tuple(map(float,l.split()[1:4]))) for l in L[2:] if len(l.split())>=4]
    m=gto.M(atom=a,basis="def2-svpd",charge=0,spin=1,verbose=0)
    out=[]
    for k,mf in (("HF",scf.UHF(m)),):
        if k!="HF": mf.xc="pbe0"; mf.grids.level=2
        mf=mf.density_fit(); mf.max_cycle=150; mf.kernel()
        if not mf.converged: mf=mf.newton(); mf.kernel()
        s=mf.spin_square()[0]; dm=mf.make_rdm1(); ov=m.intor("int1e_ovlp"); w,v=np.linalg.eigh(ov); X=v@np.diag(w**.5)@v.T; sp=np.einsum("ij,jk,ki->i",X,dm[0]-dm[1],X); at=[lab[0] for lab in m.ao_labels(fmt=False)]; q=[sum(sp[i] for i in range(len(sp)) if at[i]==j) for j in range(m.natm)]
        out.append(f"{k}: 수렴 {mf.converged} <S²> {s:.3f} · Na 스핀 {q[0]:+.2f}")
    print(n,"|"," | ".join(out),f"| {time.time()-t0:.0f} s",flush=True)
