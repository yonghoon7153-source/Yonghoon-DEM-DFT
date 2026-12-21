"""[직접 재현] 기존 산술의 재나눗셈과 [추론] 손 반례. 입력 파일, 동력학, 실측 데이터 없음."""
import sys
from fractions import Fraction as F
from math import pi

sys.stdout.reconfigure(encoding="utf-8", newline="\n")
print("[직접 재현] 문면의 수로 다시 나눈 값. 실행 결과 없음.")
print("X2 beds, main, extra", 3*3, 9*3, 9+9+3+1)
print("k_r/k_s", (2-.356)/(2*(1-.356)))
print("density", [round(x*1.87/1.64, 3) for x in (.68,.73,.78)])
print("E1 nominal/contact", (.25/.07)**2, (.25/.05)**2)
print("travel at reference speed", 12*(1-.55/.90), 300000*20.748/1e6)
print("m span traction", 2.5*1.42, 3*2.83)
print("margin division", [round(t/(p*m),5) for t,p,m in
      [(84.1,3,2.83),(189.8,2.5,1.42),(84.1,3,1.79),(189.8,2.5,1.73)]])
tf = -3*.045/(1-.045)
old_k = .1/(tf*.322)
print("signed legacy example", round(tf,4), round(old_k,4),
      round(84.1/(old_k*(.322/(pi*.25**2))),3), "new k positive", .1/(3*.322))
print("legacy sigma* from displayed tf", round(84.1 * (pi*.25**2) * round(tf,4)/.1,2))
print("[추론] 아래는 문면을 다르게 읽었을 때의 구별 사례. 실측값이 아님.")

# 101. Magnitudes at first, interior and last. Others equal the target.
p = (F(1), F(201,200), F(199,200), F(1))
span = max(p)-min(p)
assert all(abs(x-1) <= F(1,100) for x in p)
tol = F(1,1000)
print("101 endpoints, signed span, positive span", abs(p[0]-p[-1]), -span, span)
assert abs(p[0]-p[-1]) < tol and -span < tol and span >= tol

# 102. Two conventions at zero extension cannot be distinguished by energy.
def row(fn):
    return ("tens", 1/fn) if fn > 0 else ("comp", None)
print("102 equal zero energy, opposite force conventions", row(F(1,2)),row(-F(1,2)))
assert row(F(1,2))[1] == 2 and row(-F(1,2))[1] is None

# 103. IDs in entry B05, later samples B05, and break events B1.
entry, sampled, broken = set(), set(), {1}
observed = entry | sampled | broken
print("103 sampled, break, observed union", len(sampled),len(broken),len(observed))
assert len(sampled)<len(broken) and broken <= observed
assert len({1} | {1} | broken) == 1

# 104. Two valid surviving normal-tension margins. A second test changes membership.
lo,hi = 2,102
print("104 p01 empirical, linear",lo, lo+F(1,100)*(hi-lo))
assert lo+F(1,100)*(hi-lo) == 3
print("104 equal S3 map, GB strengths in arbitrary units, weak face broke",
      "all min",min(1,2),"survivor min",min([2]))
print("104 compressed shear-dominated pair", "comp signed test", (-1<0 and -1<0),
      "shear test", F(1,2)>F(1,4))

# 105. Overlay diagnostic with a broken bond but a loaded compressive contact.
bpm, contact = 0,1
print("105 D3 bond, total load magnitudes",bpm,bpm+contact)
assert bpm != bpm+contact

# 106. F_rc of weaker run is unit, r = stronger threshold / unit > 1.
# Compare B_weak and r*B_strong, so no numerical choice of r is needed.
fn1=fn2=F(1,4)
fs1,fs2=0,F(1,2)
b1=fn1+fs1
rb2=fn2+fs2
assert fn1==fn2 and b1<1 and rb2<1
print("106 max delta normal, inverse-B ratio divided by r, shear flags",
      abs(fn1-fn2), b1/rb2, fs1>fn1, fs2>fn2)
assert b1/rb2 == F(1,3)
print("106 median candidate all zero",sorted([0,0,1])[1])
print("106 signed switch at common scale 1",abs(F(1,1000)-F(-1,1000)),"<",F(5,1000))

# 107. A single load path at the breaking step, with an earlier positive peak.
def ratio(peak,first):
    return F(peak,first) if first>0 else None
print("107 same step pre, post peak/first",ratio(1,1),ratio(1,0))
assert ratio(1,1) == 1 and ratio(1,0) is None

# Nonblocking, documentary checks of conditional interpretations.
print("201 symmetric total overlap R, share before cap", F(1,2),"vs total",1)
check = [(10,"pre"),(10,"post"),(20,"pre"),(20,"post")]
print("108 minimum 3: runner distinct steps, draft rows",len({st for st,_ in check}), len(check))
assert len({st for st,_ in check}) < 3 <= len(check)
print("202 S6 same graph after different breaks does not imply equal state")
print("202 absolute ledger example: Wext=1, other terms=1, omitted rotational dK=.03",
      abs(1-1)<.02,abs(1-1-F(3,100))<F(2,100))
print("203 equal axial stress, same normal with x and z squared components 1/2")
print("203 tf when xz=0, xx=0 vs xx=zz=-1",F(-1,2),-1)
print("301 upper margin: printed m vs rounded traction",189.8/(2.5*1.42),189.8/3.5)
