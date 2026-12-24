"""Additional CSV round trips for the review. All data are synthetic."""
import csv
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
from recheck import F, J, P, R, T, close, intersecting, lattice, pi, strength


def export(st, population="inner", orient="all", which="all"):
    text = T.csv_text(T.REQUESTER_COLUMNS, T.requester_rows([st]))
    row = next(r for r in csv.DictReader(text.splitlines())
               if (r["population"],r["orient"],r["rows"],r["W_Jm2"]) ==
               (population,orient,which,"0.28"))
    return row


def state(s, contacts, L, H, pressure):
    with TemporaryDirectory() as tmp:
        P.write_state(Path(tmp),pressure,s,contacts,dict(L_um=L,H_um=H,
                      n_push=sum(f > 0 for _,_,_,f,_ in contacts)))
        got = P.faces_of(Path(tmp),pressure,save=False)
    count,cap,n = J.wide_pairs(s,contacts)
    use,reason = T.use_of("registered",True,count,n)
    assert not got["check"]["failed"] and not got["info"]["n_contact_without_face"]
    return dict(P_MPa=pressure,kind="registered",bed="synthetic",settled=True,n_pairs=n,
                n_pairs_a95=count,n_pairs_over_cap=cap,use=use,use_reason=reason,
                lines=T.lines_of(got["rows"]))


def independent():
    s = lattice(1., lambda i: (.51, .53)[((i-1)//16) % 2])
    c = F.tessellate(s, 4., 4.)
    cuts = [0, 1+(.51**2-.53**2)/2, 2+(.53**2-.51**2)/2, 3+(.51**2-.53**2)/2, 4]
    assert len(c.faces) == 176
    for face in c.faces:
        z = (face.i-1)//16
        close(face.area, 1 if abs(face.n[2]) > .9 else cuts[z+1]-cuts[z])
    close(math.fsum(c.volume.values()), 64)
    print("unequal: faces",len(c.faces),"cuts",cuts,"volume",math.fsum(c.volume.values()))
    square = [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]
    r = .56
    caps = 4*(r*r*math.acos(.5/r)-.5*math.sqrt(r*r-.25))
    for a, expected in [(0,0),(.2,pi*.04),(r,pi*r*r-caps),(.8,1)]:
        actual = F.circle_inside(square, a)
        close(actual, expected)
        print("circle", a, "expected", expected, "actual", actual)
    data = [(6.,0.),(1.,.1),(1.,.2),(2.,.3)]
    rows = [dict(n=(0.,0.,1.), area=A, population="inner", share=f, a_um=math.sqrt(A*f/pi),
                 wide=False,covered=False,gap_um=.1 if not f else -.1) for A,f in data]
    st = dict(P_MPa=10,kind="registered",use="main",bed="synthetic",lines=T.lines_of(rows))
    for w in T.W_ALL:
        for item in rows[1:]:
            en, sig = T.energy_and_strength(item,w)
            a, f = item["a_um"], item["share"]
            close(en,w*f)
            close(sig,strength(a,w,f))
            ref = float(T.wb.critical_force_nN(str(a),str(w)))*f/(pi*a*a*1000)
            assert math.isclose(sig,ref,rel_tol=1e-9)
        x = next(y for y in st["lines"] if y["W_Jm2"]==w and y["population"]=="inner"
                 and y["orient"]=="all" and y["rows"]=="all")
        for k, value, aw in [(10,0.,0.),(50,.1,0.),(90,.3,.3)]:
            close(x[f"share_p{k}"],value)
            close(x[f"share_aw_p{k}"],aw)
            close(x[f"energy_aw_p{k}_Jm2"],w*aw)
        print("W, energy_aw_p90, strength_aw_p90",w,x["energy_aw_p90_Jm2"],x["strength_aw_p90_MPa"])
    out = export(st)
    print("count/area p50",out["share_p50"],out["share_aw_p50"],"all/bonded",out["n_face"],
          export(st,which="bonded")["n_face"],"count energy fields",
          [k for k in out if k.startswith("energy_p")])
    close(R.derive(R.registered_numbers(),400)["V0_um3"],pi/6)
    # A separate exact density control. The 64 fixed spheres touch but do not overlap.
    choices = P.v8_choices()
    vol = R.union_fraction(list(lattice(1.,lambda i:.5).values()),4.,4.,4.,
                           choices["mc_points"],choices["mc_seed"])
    print("unit grid, expected mass and union",pi/6,"MC",choices["mc_points"],vol["phi"])


def advice():
    s = lattice(1., lambda i: .51 if i%2 else .53)
    for mode in ("zero_force","zero_area"):
        cs = [(i,j,d,0. if mode=="zero_force" else f,0. if mode=="zero_area" else A)
              if (i,j)==(22,23) else (i,j,d,f,A) for i,j,d,f,A in intersecting(s,4.)]
        st = state(s,cs,4.,4.,100)
        row = export(st)
        print(mode,"22/23 distance 1, radii .53 and .51, all nearest gaps < 0",
              {k:row[k] for k in ("use","n_face","open_count_frac","open_area_frac","open_gap_median_um")})
    # Spacings 1.15, .95, .95, .95. Four large square faces have the widest discs.
    x = (.45,1.60,2.55,3.50)
    s = {1+i+4*j+16*k:(x[i],x[j],.5+.60*k,.5)
         for i in range(4) for j in range(4) for k in range(4)}
    cs = []
    for i,j,d,f,A in intersecting(s,4.):
        if j-i == 16:
            a = .405 if (i-1)%4 < 2 and (i-1)%16 < 8 else .395
            A = pi*a*a
        cs.append((i,j,d,f,A))
    st = state(s,cs,4.,2.8,100)
    row = export(st,orient="nz_ge_0.866",which="bonded")
    print("vertical CSV",{k:row[k] for k in ("use","n_face","n_wide","n_covered","A_face_um2",
          "strength_aw_p10_MPa","strength_aw_p90_MPa")})
    print("wide area fraction",4*1.05**2/16,"MPa",strength(.405,.28,pi*.405**2/1.05**2),
          "unflagged MPa range",strength(.395,.28,pi*.395**2/(1.05*.95)),strength(.395,.28,pi*.395**2/.95**2))
    print("a95 reference threshold 1/100, 2/100",*[T.use_of("registered",True,n,100)[0] for n in (1,2)])
    # Aggregation control only, not nine simulated beds.
    items = []
    for i in range(1,10):
        high = 2 if i<=5 else 0
        use,why = T.use_of("registered",True,high,100)
        example = dict(n=(0.,0.,1.), area=1., population="inner", share=.05*i,
                       a_um=math.sqrt(.05*i/pi),wide=False,covered=False,gap_um=-.1)
        items.append(dict(P_MPa=100,kind="registered",bed=f"syn{i}",use=use,use_reason=why,
                          settled=True,n_pairs=100,n_pairs_a95=high,lines=T.lines_of([example],(.28,))))
    for name, values in (("all",items),("unflagged",items[5:])):
        row = next(x for x in T.summary_rows(values) if x["population"]=="inner" and x["rows"]=="all")
        print("aggregate only",name,{k:row[k] for k in ("n_bed","n_reference_only","share_aw_p50_mid")})

class Trace:
    A, dt = 1., .00002

    def __init__(self,peak):
        self.peak = peak
        self.state = self.make(0,9.8)

    def make(self,step,p):
        return R.BedState(step,4*1.002,p,p,(p,p,p),0.,0.)

    def advance(self,v,n):
        step = self.state.step+n
        self.state = self.make(step,9.95 if step == 100 else self.peak if step == 200
                               else 10. if step > 100 else 9.8)
        return self.state


def publication():
    # Stand-in pressure trace plus the shadow geometry, one synthetic stop.
    # The first receipt and file hashes are written once. No edits after sealing.
    u, seed = 1.002,777
    case = P.Case("rehearsal",65,4*u,(("synthetic",seed),),(10,),())
    num = P.small_numbers(case.N,case.L_um)
    radius = num["R0_um"]*1.01
    h0 = R.derive(num,400)["H0_um"]
    s = lattice(u,lambda i: .51 if i in (22,23) else .50)
    s[65] = (2*u+.02,1.5*u+.47,1.5*u+.08,.60)
    con = list(intersecting(s,4*u))
    choices = P.v8_choices()
    union = R.union_fraction(list(s.values()),4*u,4*u,4*u,choices["mc_points"],choices["mc_seed"])
    for peak in (10.1,math.nextafter(10.1,math.inf),10.10000000000002,10.10001):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root/"beds"/"synthetic"/"try1"
            (folder/"S0").mkdir(parents=True)
            start = dict(enumerate(R.s0_positions(seed,case.N,case.L_um,h0,radius),1))
            R.write_text(folder/"S0/start.data",R.atoms_data(f"f0 S0 start seed {seed}",start,radius,num["rho"],case.L_um,h0))
            book = R.RecordFile(folder/"records.tsv",R.RECORD_COLUMNS)
            try:
                stream = P.press_through(Trace(peak),P.plan((10,)),num,P.Z_PLATE,50000,
                                          lambda p,h:None,lambda st,row:book.add(row))
            finally:
                book.close()
            h = stream["holds"][0]
            state = dict(P_MPa=10,seed=seed,L_um=4*u,H_um=4*u,hold=h,density_union=union,n_push=len(con))
            P.write_state(folder,10,s,con,state)
            R.write_json(folder/"press.json",dict(holds=[h],states=[state]))
            R.write_json(folder/"receipt.json",dict(state="finished",case=case.name,label=J.LABEL,
                         physics_result=False,bed="synthetic",seed=seed,seconds=0,tools=J.tool_sums(),
                         numbers=P.numbers_of(case),choices=choices,
                         lammps=dict(version=R.PIN_VERSION,packages=["GRANULAR"],sha256="0"*64)))
            R.write_sums(folder)
            v = J.judge_set(root/"beds",case)
            dest = root/"out"
            dest.mkdir()
            J.write_result(v,dest)
            actual = json.loads((folder/"P010_state.json").read_text())["hold"]
            rows = (folder/"records.tsv").read_text().splitlines()
            print("start,n,JSON max,TSV max,in_band,ending,CSV",h["start_step"],h["n_records"],
                  actual["P_max_MPa"],max(float(r.split()[3]) for r in rows[1:]),actual["in_band"],
                  v["ending"],(dest/"table.csv").is_file())
            if (dest/"table.csv").is_file():
                table = list(csv.DictReader((dest/"table.csv").read_text().splitlines()))
                row = next(q for q in table if (q["population"],q["rows"],q["orient"],q["W_Jm2"]) ==
                           ("inner","bonded","all","0.28"))
                print("CSV",{k:row[k] for k in ("use","settled","n_face","strength_aw_p10_MPa","density_mass","density_union")})
                f = 65*pi/6/(4*u)**3
                assert abs(float(row["density_mass"])-f)<1e-6
                assert abs(float(row["density_union"])-union["phi"])<1e-6
    for n,k in [(201,.0001),(201,.000101),(200,0.)]:
        text = "step\tphase\tP_top_MPa\tW_top_fJ\tKE_fJ\n"+"".join(
            f"{100*j}\thold_10\t10\t1\t{k}\n" for j in range(1,n+1))
        reason = J.holds_from_records(text,case,P.numbers_of(case))[10]
        print("hold count, KE/work, judge_accept",n,k,not reason)
        assert bool(reason) == (n != 201 or k > 1e-4)


if __name__ == "__main__":
    independent()
    advice()
    publication()
