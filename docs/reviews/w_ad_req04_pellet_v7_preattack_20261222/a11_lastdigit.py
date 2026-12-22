# Written for the module as it was at commit 83ff3aa95: V7_TREE = a checkout of that commit (the paths of the reviewer's machine are taken out).
TREE=__import__('os').environ['V7_TREE']
import sys,random,math
sys.path.insert(0,TREE+'/scripts')
import req04_weak_boundary as wb
rng=random.Random(9); n=20000; d=[0]*5; ex=None
for t in range(n):
    A=rng.uniform(0.01,0.6); a=float('%.11e'%math.exp(rng.uniform(math.log(.005),math.log(.35)))); W=rng.choice(("0.11","0.28","0.56"))
    f=wb.Face(1,1,2,wb.canon(A),("0","0","1"),("0","0","0"),"inner","bonded"); b=[wb.Bond(1,1,wb.canon(a),wb.canon(a),wb.critical_force_nN(a,W))]
    r=wb.face_record(f,b,"S3",W)
    if math.pi*a*a/A!=r.phi: d[0]+=1
    if math.pi*a**2/A!=r.phi: d[1]+=1
    if float(W)*r.phi!=r.G: d[2]+=1; ex=ex or (W,r.phi,float(W)*r.phi,r.G)
    if float(b[0].F_rc_nN)/1000/A!=r.sigma: d[3]+=1
    if float(b[0].F_rc_nN)/A/1000!=r.sigma: d[4]+=1
print('share of faces whose last digit differs from a plain float evaluation')
for k,l in enumerate(("phi = pi*a*a/A","phi = pi*a**2/A","G = W*phi_f (the written phi)","sigma = F/1000/A","sigma = F/A/1000")): print(f"  {l:<32} {d[k]/n:.3f}")
print('example W, phi_f, W*phi_f, G_face written:',ex)
