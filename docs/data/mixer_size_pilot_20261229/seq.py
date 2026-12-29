"""투입 순서 덱 — 생성기가 낸 기준 덱의 삽입 · 회전 부분만 바꾼다.  회전은 모두 합쳐 2 바퀴."""
import re, math
def split(t):
    a=t.index('# ★ §24 층상 삽입 ① — AM 을'); b=t.index('# ⚠⚠ **적분기는 둘 다'); c=t.index('run 1\n',b); d=t.index('# ① 채우고 정착'); 
    return t[:a], t[b:d], t[d:]
def num(t,pat): return re.search(pat,t).group(1)
def build(t, order, p):
    """order: 'S0' 기준 / 'S1' SE 두 번 / 'S2' (AM_S + SE) 먼저, AM_P 나중 / 'S3' (AM_P + SE) 먼저, AM_S 나중"""
    head,mid,tail=split(t)
    fill=int(re.findall(r'^run (\d+)$',tail,re.M)[0]); turn=int(re.findall(r'^run (\d+)$',tail,re.M)[-1])
    per=num(tail,r'mvD .*period ([0-9.]+)'); reg=re.search(r'^region ins_reg .*$',t,re.M).group(0); hi=re.search(r'^region ins_hi .*$',t,re.M).group(0)
    nP,nS,nB=p['n_tpl']['AM_P'],p['n_tpl']['AM_S'],p['n_tpl']['SE']; R=p['R']
    pdd='''fix pddP all particledistribution/discrete 32452919 1 &
    pt1 1.000000
fix pddS all particledistribution/discrete 32452909 1 &
    pt2 1.000000
fix pddA all particledistribution/discrete 32452867 2 &
    pt1 0.700000 pt2 0.300000
fix pddB all particledistribution/discrete 32452883 1 &
    pt3 1.000000
'''
    def ins(name,dist,n,region,seed): return f'''fix {name} all insert/pack seed {seed} distributiontemplate {dist} &
    maxattempt 2000 insert_every once overlapcheck yes all_in yes vel constant 0. 0. -0.2 &
    region {region} particles_in_region {n} ntry_mc 20000
'''
    def ins2(name,dist,n,region,seed):      # 이미 들어 있는 입자를 세어 더한다 (particles_in_region = 영역 안의 총 개수)
        return f"variable nin equal count(all,{region})\nvariable ntg equal ${{nin}}+{n}\nprint \"IN_REGION ${{nin}} TARGET ${{ntg}}\"\n"+ins(name,dist,'${ntg}',region,seed)
    def rot(tag): return ''.join(f'fix mv{tag}{k} all move/mesh mesh {n} rotate origin 0 0 0 axis 1. 0. 0. period {per}\n' for k,n in (('D','Drum'),('F','Front'),('B','Back')))
    def stop(tag): return ''.join(f'unfix mv{tag}{k}\n' for k in 'DFB')
    half=turn//2; rest=turn-half
    first={'S1':('pddA',nP+nS),'S2':('pddS',nS),'S3':('pddP',nP)}[order]
    b1=nB//2 if order=='S1' else nB
    s=head+f'# ★ 투입 순서 {order} (작은 모델 시험 · 12-29) — 회전은 합쳐 2 바퀴\n'+pdd+'\n'+reg+'\n'+hi+'\n'+ins('insA',first[0],first[1],'ins_reg',32452843)+'\n'+mid
    s+=f'run {fill}\nunfix insA\n'+ins('insB','pddB',b1,'ins_hi',32452867)+f'run {fill}\nunfix insB\n'
    s+=rot('a')+f'run {half}\n'+stop('a')
    if order=='S1': s+=ins2('insC','pddB',nB-b1,'ins_hi',32452921)
    if order=='S2': s+=ins2('insC','pddP',nP,'ins_reg',32452921)
    if order=='S3': s+=ins2('insC','pddS',nS,'ins_reg',32452921)
    s+=f'run {fill}\nunfix insC\nwrite_restart restart/second_in.bin\n'+rot('b')+f'run {rest}\nwrite_restart restart/end.bin\n'
    return s
