#!/usr/bin/env python3
"""라벨 논문의 회절 그림에서 '둘째 상 자리' 의 작은 봉우리를 같은 방법으로 잰다 (저자가 기호를 안 단 줄까지).
곡선 색 → 열마다 곡선 윗선 → 주봉 여섯으로 각도 맞춤 → 옆 창 두 개의 중앙값을 이은 배경 → 봉우리 높이 (px) 와 같은 줄 (422) 봉우리에 대한 비.
못 하는 것: 그림 해상도 (1 px) 아래의 봉우리 · 겹친 곡선 · 상 동정 (자리만 본다) · 양 (wt%). 그림마다 해상도와 세기 눈금이 달라 논문끼리 견주지 않는다.
쓰기: python3 -I xrd_small_peaks.py <저장소 뿌리>"""
import collections, statistics as st, sys
from PIL import Image
PEAKS=(25.5,30.0,31.4,45.0,47.9,52.5)
def curve(im,box,col,tol,y0,y1):
    px=im.load(); out={}
    for x in range(box[0]+3,box[2]-3):
        ys=[y for y in range(y0,y1) if all(abs(a-b)<=tol for a,b in zip(px[x,y],col))]
        if ys: out[x]=min(ys)
    return out
def auto(im,box,y0,y1):
    px=im.load(); c=collections.Counter()
    for y in range(y0,y1):
        for x in range(box[0]+3,box[2]-3):
            v=px[x,y]
            if max(v)-min(v)>=36 and min(v)<215: c[tuple(a//12*12+6 for a in v)]+=1
    return c.most_common(1)[0][0]
def fit(cur,box,lo,hi):
    k=(hi-lo)/(box[2]-box[0]); pts=[]
    for p in PEAKS:
        c=(p-lo)/k+box[0]; cand=[(cur[x],x) for x in cur if abs(x-c)<=0.9/k]
        if cand:
            m=min(cand)[0]; xs=[x for y,x in cand if y<=m+1]; pts.append((sum(xs)/len(xs),p))
    n=len(pts); sx=sum(a for a,_ in pts); sy=sum(b for _,b in pts); sxx=sum(a*a for a,_ in pts); sxy=sum(a*b for a,b in pts)
    s=(n*sxy-sx*sy)/(n*sxx-sx*sx); i=(sy-s*sx)/n
    return s,i,max(abs(s*a+i-b) for a,b in pts)
def bump(cur,s,i,p,half=0.35,gap=0.55,width=1.0):
    T={x:s*x+i for x in cur}
    L=[(x,cur[x]) for x in cur if p-gap-width<=T[x]<=p-gap]; R=[(x,cur[x]) for x in cur if p+gap<=T[x]<=p+gap+width]
    C=[(x,cur[x]) for x in cur if abs(T[x]-p)<=half]
    if len(L)<4 or len(R)<4 or not C: return None
    xl,yl,xr,yr=(st.median(v) for v in ([a for a,_ in L],[b for _,b in L],[a for a,_ in R],[b for _,b in R]))
    f=lambda x: yl+(yr-yl)*(x-xl)/(xr-xl)
    return max(f(x)-y for x,y in C),max(f(x)-y for x,y in L+R)
JOBS=[
 ('Si · LiCl 34.9°','jung2026_sio2_cosubstitution_mechanical_argyrodite','fig_1.png',(835,62,1366,490),10,60,34.9,(0.55,1.0),
  [('0',None,45,355,432),('0.1',None,45,280,352),('0.2',None,45,195,268),('0.3 *',None,45,118,188)]),
 ('Ta · LiCl 34.6°','wu2026_ta_argyrodite_selfpassivating','fig_2.png',(197,632,708,1140),10,60,34.6,(0.55,1.0),
  [('0',(254,222,141),14,960,1010),('0.02',(247,171,95),14,905,955),('0.04',(236,126,100),14,850,901),('0.06',(172,153,212),14,800,850),('0.08 (본문 *)',(141,182,223),14,762,803),('0.10 *',(148,184,184),14,700,752)]),
 ('La · 모르는 상 34.8°','yang2025_lao_dualdoping_argyrodite_lacl3','fig_1.png',(130,90,702,575),10,80,34.8,(0.55,1.0),
  [('0',None,40,400,540),('0.02',None,40,350,410),('0.04',None,40,290,355),('0.05 (본문 *)',None,45,208,290),('0.10 *',None,40,145,210)]),
 ('In · LiCl 34.9°','li2024_inf3_argyrodite_ultrathin_film','fig_1.png',(102,38,721,1100),10,70,34.9,(0.55,1.0),
  [('0',(20,18,18),62,640,840),('0.02',(230,85,85),25,520,665),('0.04',None,40,400,545),('0.06',None,40,285,430),('0.08',None,40,165,310),('0.10 *',None,40,50,200)]),
 ('Zn (ZnO) · LiCl 34.9°','jang2023_zno_cosubstitution_argyrodite','fig_1.png',(117,32,871,598),10,80,34.9,(0.55,1.0),
  [('0.025',None,45,360,466),('0.05',None,45,283,356),('0.075 *',None,45,162,273),('0.1 *',None,45,72,156)]),
 ('Ga (GaF₃) · LiCl 34.9°','liyaru_gaf3_codoping_argyrodite','fig_1.png',(98,193,722,1041),10,70,34.9,(0.55,1.0),
  [('0.02',None,45,697,798),('0.04',None,45,573,683),('0.06',None,45,445,558),('0.08 *',None,45,335,430),('0.10 *',(200,155,220),25,232,320)]),
 ('Al (Cl 고정) · 모르는 상 33.6°','choi2022_cl_al_codoping_li6ps5cl_argyrodite','fig_2.png',(231,88,765,622),10,70,33.6,(0.55,1.0),
  [('0.05',None,45,385,497),('0.10',None,45,315,428),('0.15',None,45,246,358),('0.20 *',None,45,168,290)]),
 ('Y · Li₂S 26.9°','wang2025_electronic_localization_yo_argyrodite','fig_1.png',(140,600,654,1550),10,70,26.9,(0.45,0.7),
  [('0.02',None,45,1100,1255),('0.05',None,45,945,1095),('0.08 *',None,45,790,940)]),
]
def main():
    root=sys.argv[1]
    for name,slug,f,box,lo,hi,p,(gap,width),rows in JOBS:
        im=Image.open(f'{root}/litdb/figures/{slug}/{f}').convert('RGB'); out=[]
        for lab,col,tol,y0,y1 in rows:
            cur=curve(im,box,col or auto(im,box,y0,y1),tol,y0,y1)
            if len(cur)<200: out.append(f'{lab}: 못 잼 (곡선)'); continue
            s,i,err=fit(cur,box,lo,hi); top=bump(cur,s,i,45.0,0.6,0.9,1.0); b=bump(cur,s,i,p,0.35,gap,width)
            if err>0.2 or not top or top[0]<5 or not b: out.append(f'{lab}: 못 잼 (맞춤 {err:.2f}°)'); continue
            if b[1]>max(3.5,0.5*b[0]): out.append(f'{lab}: 못 잼 (다른 선이 섞임)'); continue
            out.append(f'{lab}: {max(b[0],0):.1f} px = (422) 의 {100*max(b[0],0)/top[0]:.0f} %')
        print(f'{name} — {slug} {f}\n    '+' · '.join(out))
if __name__=='__main__': main()
