"""Does the bed shear at 300 MPa when thin plates of active material (elastic, a few cells thick) lie between the walls and the bed?  The second reader's case: solid SE block, lid 0.45 cell below a grid plane.
Told: shear stress the lid hands over against the yield in shear, and the shear of the SE itself (slope of the sideways way of its own points over height) against what the lid was moved."""
import sys,math,numpy as np
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[3]/'scripts')); import suyoung_3d_shear_dev as sh; eng=sh.E
eng.start('cpu',threads=1); SE=eng.material_se(sigma_y_gpa=.426); PL=eng.material_am(); PL=eng.Material('PLATE',PL.e_gpa,PL.nu,PL.sigma_y_gpa,PL.rho); ty=.426/math.sqrt(3); cp=eng.wave_speeds(SE)[0]
def go(cells,off,plate,mu_pair=1.0,mu_wall=1.0,gamma=.08,tall=6,strain=.0108):
    dx=1/cells; w=6*dx if cells>6 else 1.; hp=plate*dx; H=(2*plate+tall+off)*dx; h=H-2*hp; h0=h*(1+strain)+0.0*dx; H0=h0+2*hp+(2*hp*.3/168 if plate else 0)
    if plate: bodies=[eng.Box((0,0,0),(w,w,hp),material=1),eng.Box((0,0,hp),(w,w,hp+h0),material=0),eng.Box((0,0,hp+h0),(w,w,2*hp+h0),material=1)]; mats=(SE,PL); fr=np.array([[.5,mu_pair],[mu_pair,mu_pair]])
    else: bodies=[eng.Box((0,0,0),(w,w,h0),material=0)]; mats=(SE,); fr=np.array([[.5]])
    bed=eng.bed_from_bodies(bodies,materials=mats,friction=fr,box_um=(w,w,H0+.4),cells_per_um=cells,lid_um=2*hp+h0)
    s=sh.ShearEngine(bed,contact_rule='simultaneous',touch_rule='local_gap',wall_touch_rule='local_gap',mu_floor=mu_wall,mu_lid=mu_wall,transfer='double',damping=.05,**(dict(n_colours=(2,2)) if False else {}))
    v=.005*cp; 
    for _ in range(400):                                                                # down until 300 MPa inside, then rest
        s.run(10,-v); f=s.frame()
        if .5*(f['p_lid_gpa']+f['p_floor_gpa'])>.300 and f['p_floor_gpa']>.28: break
    s.run(250,0.); f0=s.frame(); se=np.asarray(bed.body_material)[bed.body]==0; x0=s.x.to_numpy()[se]; z=(x0[:,2]-bed.z_floor)*bed.lx_um; s.side_v=(.004*cp,0.); hh=(s.z_lid-bed.z_floor)*bed.lx_um; n=int(round(gamma*(h/bed.lx_um)/(.004*cp*s.dt))); s.run(n,0.); f=s.frame(); s.side_v=(0.,0.); s.run(60,0.)
    x1=s.x.to_numpy()[se]; u=((x1[:,0]-x0[:,0]+.5)%1-.5)*bed.lx_um; q=np.polyfit(z,u,1)[0]; mid=(z>z.min()+.2*np.ptp(z))&(z<z.max()-.2*np.ptp(z)); qm=np.polyfit(z[mid],u[mid],1)[0]; off_=((s.z_lid-bed.z_floor)*s.inv_dx+.5)%1-.5
    print(f"{cells:2d} 칸 · 판 {plate} 칸 · 뚜껑 자리 {off_:+.2f} 칸 | 누름 {1e3*f0['p_lid_gpa']:.0f} → 미는 끝 {1e3*f['p_lid_gpa']:.0f} MPa | 건네준 전단 {1e3*f['shear_lid_gpa'][0]:.0f} MPa = 전단 항복의 {f['shear_lid_gpa'][0]/ty:.2f} 배 | 뚜껑이 민 만큼이면 {gamma:.3f} · 전해질이 실제로 받은 전단 {q:.4f} (가운데 {qm:.4f}) | 벽에서 미끄러진 몫 {f['slipping_lid']:.2f}",flush=True)
for a in sys.argv[1:]:
    c,o,p=a.split(','); go(int(c),float(o),int(p))
