"""끊긴 런을 마지막 체크포인트에서 이어 가는 덱 (in.resume) 을 만든다.
걸음 수는 체크포인트를 프로그램으로 읽어 안다 · 드럼은 그때까지 돈 각도만큼 돌려 놓는다 · 계획은 원 덱 (in.mixer) 의 절대 걸음 그대로."""
import os,re,shutil,subprocess,sys,glob
def step_of(f):
    t=f"atom_style granular\natom_modify map array sort 0 0\nboundary f f f\nnewton off\ncommunicate single vel yes\nunits si\nread_restart {os.path.abspath(f)}\nprint \"STEP $(step) ATOMS $(atoms)\"\n"
    w='/tmp/mixer_resume_check'; os.makedirs(w,exist_ok=True); p=f'{w}/in.{os.getpid()}'; open(p,'w').write(t)
    try: o=subprocess.run(['mpirun','--allow-run-as-root','-np','1','liggghts','-in',p,'-log','none'],capture_output=True,text=True,timeout=60,cwd=w).stdout
    except subprocess.TimeoutExpired: o=''
    os.remove(p); m=re.search(r'^STEP (\d+) ATOMS (\d+)',o,re.M); return (int(m.group(1)),int(m.group(2))) if m else None
def deck6(x,src,step,dt,r):
    """먼저 넣은 것으로 한 바퀴 → 나머지를 넣고 다지기 → 한 바퀴.  한 바퀴 도는 동안과 마지막 바퀴의 체크포인트만 받는다."""
    assert r[0]==1; E=[1]
    for v in r[1:]: E.append(E[-1]+v)                      # E = 단계마다 끝나는 걸음 [1, 채움, 다짐, 첫 바퀴, 둘째 채움, 둘째 바퀴]
    a=x.index('region          reg block'); b=x.index('neighbor '); c=x.index('# --- 입자 ---'); i=x.index('fix insA all insert/pack'); e=x.index('# ⚠⚠ **적분기는 둘 다'); f=re.search(rf'^run {r[1]}$',x,re.M).start()
    head=x[:a]+f'read_restart    {src}\n'+x[b:c]+x[c:i]; mid=re.sub(r'^run 1$','',x[e:f],flags=re.M); per=float(re.search(r'^fix mvaD .*period ([\d.]+)',x,re.M).group(1))
    if E[2]<=step<E[3]: turned=step-E[2]; tail=x[re.search(r'^fix mvaD ',x,re.M).start():]; old,new=r[3],E[3]-step
    elif E[4]<=step<E[5]: turned=(E[3]-E[2])+(step-E[4]); tail=x[re.search(r'^fix mvbD ',x,re.M).start():]; old,new=r[5],E[5]-step
    else: return None
    head,n=re.subn(r'^(fix (?:Drum|Front|Back) +all mesh/surface file \S+ +type 4 scale \S+)$',rf'\1 rotate axis 1. 0. 0. angle {(turned*dt/per%1)*360:.9f}',head,flags=re.M); assert n==3
    tail,m=re.subn(rf'^run {old}$',f'run {new}',tail,count=1,flags=re.M); assert m==1
    return head+mid+tail
def deck(x,src,step):
    dt=float(re.search(r'^timestep +(\S+)',x,re.M).group(1)); r=[int(v) for v in re.findall(r'^run (\d+)$',x,re.M)]
    if len(r)==6: return deck6(x,src,step,dt,r)          # 두 번에 나눠 넣는 덱 (S1 · S2 · S3)
    assert len(r)==4 and r[0]==1,r
    S1=1+r[1]; S2=S1+r[2]; S3=S2+r[3]
    a=x.index('region          reg block'); b=x.index('neighbor '); c=x.index('# --- 입자 ---'); e=x.index('# ⚠⚠ **적분기는 둘 다'); f=x.index('# ① 채우고 정착')
    head=x[:a]+f'read_restart    {src}\n'+x[b:c]; mid=re.sub(r'^run 1$','',x[e:f],flags=re.M); tail=x[x.index('write_restart restart/settled.bin'):]
    assert re.findall(r'^run (\d+)$',tail,re.M)==[str(r[3])]
    if step>=S3: return None
    if step>=S2:
        per=float(re.search(r'^fix mvD .*period ([\d.]+)',x,re.M).group(1)); ang=((step-S2)*dt/per%1)*360
        head,n=re.subn(r'^(fix (?:Drum|Front|Back) +all mesh/surface file \S+ +type 4 scale \S+)$',rf'\1 rotate axis 1. 0. 0. angle {ang:.9f}',head,flags=re.M); assert n==3
        tail=re.sub(r'^write_restart restart/settled.bin$','',tail,count=1,flags=re.M); tail=re.sub(rf'^run {r[3]}$',f'run {S3-step}',tail,flags=re.M); return head+mid+tail
    if step>S1: return head+mid+f'run {S2-step}\n'+tail
    return None
def prepare(d):
    """돌려줌: 이어 가면 체크포인트 걸음 · 처음부터면 0"""
    x=open(d+'/in.mixer',encoding='utf-8').read(); best=None
    if 'read_restart' not in x:
        for f in ('a.bin','b.bin','from.bin'):
            p=f'{d}/restart/{f}'
            if os.path.exists(p):
                s=step_of(p)
                if s and (best is None or s[0]>best[0]): best=(s[0],p)
    y=deck(x,'restart/from.bin',best[0]) if best else None
    k=1
    while os.path.exists(f'{d}/out_{k}.txt'): k+=1
    if os.path.exists(d+'/out.txt'): os.rename(d+'/out.txt',f'{d}/out_{k}.txt')
    s0=best[0] if y else -1
    if y:
        if not best[1].endswith('from.bin'): shutil.copy(best[1],d+'/restart/from.tmp'); os.replace(d+'/restart/from.tmp',d+'/restart/from.bin')
        open(d+'/in.resume','w',encoding='utf-8').write(y)
    elif os.path.exists(d+'/in.resume'): os.remove(d+'/in.resume')
    for p in glob.glob(d+'/npz/*.npz')+glob.glob(d+'/post/mix_*'):
        if int(re.search(r'(\d+)\.(npz|liggghts)$',p).group(1))>s0: os.remove(p)
    for k in ('START','END'):
        if os.path.exists(f'{d}/{k}'): os.remove(f'{d}/{k}')
    return max(s0,0)
if __name__=='__main__': print(sys.argv[1],prepare(sys.argv[1]))
