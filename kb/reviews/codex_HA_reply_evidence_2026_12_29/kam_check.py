"""Reproduce the HA gauge comparison, using the geometry of three published charts.
Default: offline, no third-party libraries. Optional: python kam_check.py <s001.zip> <s002.pdf> <arXiv.pdf>
The optional paths verify vector coordinates with pdfplumber 0.11.9. No new material calculation.
"""
import sys,json,hashlib,zipfile,io,math
from pathlib import Path
HASH=['a9045981d91bbac135a32bf613402bd4935cb7283836059ff0d5c97b2f3c0608',
      '34639b49ff148a8ee32726f5e2b66816c8e12dfe2ae0ef18fe6e61ab2284d70c',
      '36a97adcabdb2d78caf46990c2dab6c7cc88d0c6d23ca20e5feec5d5b96c8eb0']
# Kam et al. ACS SI p10 Figs S7/S8, PDF points top-down. Dashed = excludes configurational free energy.
# S7: beta full/dashed 11/22, alpha full 23, HT-Li7PS6 full/dashed 46/57. T=0,700,800,900.
# S8: beta 97, HT 100, Li2S 103. T=0,720,730,820,830.
Y={11:[209.252178,237.03508,242.698458,248.708932],
22:[209.252178,234.78127,239.054926,243.340676],
23:[205.037694,243.552806,252.460713,260.339224],
46:[124.66865,165.608498,174.328087,184.793403],
57:[124.755033,143.639652,146.898457,150.167083],
97:[403.062444,488.893263,490.940448,510.008298,512.195276],
100:[402.800229,483.53673,485.508718,503.900195,506.012059],
103:[401.094607,471.292721,473.095917,489.967505,491.910421]}
# Data for the three published undoped cells (eV per entry, A^3). Entries contain 4/8/1 f.u.
E=[-366.05251631,-455.63612601,-17.38833471]
V=[962.0115305108891,1293.5569212612488,45.672030201416604]
# Kam preprint Fig.15 green HT curve, y axis meV/K/Li. Used ONLY as an alternate diagnostic.
s7_y=[241.78754,241.78754,240.04815,233.77550,217.93870,209.04496,185.79085,158.71272,137.64718,126.30287,114.54027,107.27326,98.45122,93.76697]
if len(sys.argv)>1:
    import pdfplumber
    raw,doc,pre=[Path(fn).read_bytes() for fn in sys.argv[1:]]
    assert [hashlib.sha256(b).hexdigest() for b in [raw,doc,pre]]==HASH
    z=zipfile.ZipFile(io.BytesIO(raw))
    entries=[json.loads(z.read('230609_final_gs_entries/'+n+'_entry.json')) for n in ('HT-Li7PS6','b-Li3PS4','Li2S')]
    assert [e['energy'] for e in entries]==E
    assert [len(e['structure']['sites']) for e in entries]==[56,64,3]
    assert [e['structure']['lattice']['volume'] for e in entries]==V
    with pdfplumber.open(io.BytesIO(doc)) as pdf:
        p=pdf.pages[9]
        for j in Y:
            J=(0,6,7,8) if j<97 else (0,72,73,82,83)
            assert [round(p.curves[j]['pts'][k][1],6) for k in J]==Y[j]
            assert bool(p.curves[j].get('dash'))==(j in (22,57))
        tick=[x['top'] for x in p.lines if abs(x['y0']-x['y1'])<.001]
        for val in (123.34592,135.28461,424.5129,446.00187):
            assert min(abs(y-val) for y in tick)<.00002
    with pdfplumber.open(io.BytesIO(pre)) as pdf:
        assert [round(y,5) for x,y in pdf.pages[26].curves[27]['pts']]==s7_y

Xel=E[0]/4-E[1]/8-2*E[2]
out={'source_sha256':HASH,'X_electronic_eV_per_reaction':Xel,'geometry_volume_change_percent_U_to_host':100*(10.055095635733188**3/V[0]-1),'rows':[]}
grid=[0,50,100,150,200,250,300,400,500,600,700,800,900,1000]
S=[.1*(241.78754-y)/(241.78754-90.0673) for y in s7_y]
for i,T in enumerate((0,723,823)):
    def y(j):
        if i==0:return Y[j][0]
        k,a=(i,.23) if j<97 else (2*i-1,.3)
        return Y[j][k]*(1-a)+Y[j][k+1]*a
    f=lambda j:(-60-(y(j)-123.34592)*10/11.93869)/1000
    v=lambda j:(424.5129-y(j))*.05/21.488974
    X=14*f(57)-8*f(22)
    vib=14*v(100)-8*v(97)-6*v(103)
    assert abs(X-Xel-vib)<.000005
    row=dict(T=T,X_S7=X,vib_S8=vib,X_entries_plus_S8=Xel+vib)
    if i:
        C7=14*(f(46)-f(57))
        g=8*f(23)-14*f(46)
        h=8*(f(23)-f(22))
        assert abs(g+X+C7-h)<1e-10
        Cint=0.
        for t0,t1,a,b in zip(grid,grid[1:],S,S[1:]):
            d=max(0,min(T,t1)-t0)
            Cint-=7*d*(a+.5*(b-a)*d/(t1-t0))/1000
        cardX=[0,.09,.07][i];cardh=[0,-.04,-.07][i]
        row.update(C7_S7=C7,g_S7=g,h_S7=h,Cbeta_S7=8*(f(11)-f(22)),
                   C7_Fig15_minus_integral_from_zero=Cint,
                   X_inferred_using_Fig15=-g-Cint+h,
                   g_combining_card_X_h_with_Fig15=-cardX-Cint+cardh,
                   shift_Dstar_if_only_X_changed=2*(X-cardX),
                   shift_Dstar_if_X_and_h_changed_only=2*(X-cardX)+h-cardh,
                   vib_change_since_zero=vib-out['rows'][0]['vib_S8'])
    out['rows'].append(row)
out['warning']='Curve interpolation, NOT the authors numerical tables. Fig.15 integral assumes F_config(0)=0 and is not a second independent measurement.'
print(json.dumps(out,indent=2,allow_nan=False))
