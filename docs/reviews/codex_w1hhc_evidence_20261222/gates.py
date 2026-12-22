"""Q4. Only scratch roots with entirely synthetic receipts. No data tree is needed."""
from pathlib import Path
import ast, contextlib, hashlib, io, json, re, sys, tempfile
from unittest.mock import patch
sys.stdout.reconfigure(newline="\n")
sys.path.insert(0, str(Path("scripts").resolve()))
import suyoung_3d_w1h_hold_check as m

print('python',sys.version.split()[0],'synthetic-only main(argv), 12c s101 digest substituted for synthetic input')
# Check the two reuse constants from source text, without importing the producer.
text=Path('scripts/suyoung_3d_wave1h.py').read_text(encoding='utf8')
p=next(x for x in ast.parse(text).body if isinstance(x,ast.AnnAssign) and
       isinstance(x.target,ast.Name) and x.target.id=='WAVE1H_REUSE_12C')
pins={}
for val in p.value.values:
    fields={k.value:v.value for k,v in zip(val.keys,val.values) if isinstance(v,ast.Constant)}
    pins[fields['seed']]=fields['repo_masked_receipt_sha256']
assert pins=={101:m.ARMS[12,101][1],202:m._pin_202(Path('.'))}
print("12c both complete source digests agree")
E={(12,101):8098,(12,202):5300,(14,101):8078,(14,202):5881}
assert E=={k:v[-1] for k,v in m.ARMS.items()}
def sha(data):
    return hashlib.sha256(data).hexdigest()
def dump(o):
    return json.dumps(o,separators=(',',':')).encode('ascii')
def source(c,s,mid):
    hold=990 if c==12 else 1155
    steps=[20,300,600,900,hold]
    vals=list(mid)+[E[c,s]]
    return dict(seed=s,cells_per_d_se=c,steps_load=5000,steps_hold=hold,
                trace=[dict(phase='hold_servo',step=5000+t,f_am_top=v/10000) for t,v in zip(steps,vals)],
                f_am_top_hold_end=vals[-1]/10000)
def edit(data,old,new):
    assert old in data
    return data.replace(old,new)
def run(name,mode='',v=5800,first=5300):
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        reg=root/m.REGISTRATION
        reg.parent.mkdir(parents=True)
        # The actual public registration text is constant in every trial.
        reg.write_bytes(Path(m.REGISTRATION).read_bytes())
        digest=sha(reg.read_bytes())
        out=root/'new'
        arms=m.ARMS.copy()
        sums=[]
        for (c,s),(rel,pin,end) in arms.items():
            mid=[end]*4
            if (c,s)==(14,202): mid=[v]*4
            if (c,s)==(12,202): mid[0]=first
            obj=source(c,s,mid)
            data=dump(obj)
            if (c,s)==(14,202):
                if mode=='steps':
                    obj['trace'][1]['step']+=1
                    data=dump(obj)
                if mode=='seed': data=edit(data,b'"seed":202',b'"seed":101')
                if mode=='hold': data=edit(data,b'"steps_hold":1155',b'"steps_hold":990')
                if mode=='end': data=edit(data,b'"f_am_top_hold_end":0.5881',b'"f_am_top_hold_end":0.5882')
                if mode=='last': data=edit(data,b'0.5881}',b'0.5882}')
                if mode=='duplicate': data=b'{"seed":202,'+data[1:]
                if mode=='NaN': data=b'{"extra":NaN,'+data[1:]
                if mode=='Inf_unused': data=b'{"extra":1e400,'+data[1:]
                if mode=='seed_eps': data=edit(data,b'"seed":202',b'"seed":202.000000000000001')
                if mode=='step_eps': data=edit(data,b'"step":5300',b'"step":5300.00000000000001')
                if mode=='end_eps': data=edit(data,b'0.5881}',b'0.58810000000000001}')
                if mode.startswith('num:'):
                    data=edit(data,b'"f_am_top":0.58}',b'"f_am_top":'+mode[4:].encode()+b'}')
            path=root/rel
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(data)
            if c==14:
                file=path.relative_to(root/m.W1H).as_posix()
                if s==202 and mode=='alias': file='../'+file
                line=sha(data)+'  '+file+'\n'
                sums.append(line)
                if s==202 and mode=='duplicate_index': sums.append(line)
                if s==202 and mode=='bad_sha': path.write_bytes(data+b' ')
            elif s==101:
                arms[c,s]=(rel,sha(data),end)
            else:
                q=root/'scripts'/'suyoung_3d_wave1h.py'
                q.parent.mkdir()
                q.write_text('WAVE1H_REUSE_12C = {"a": {"seed": 202, "repo_masked_receipt_sha256": "'+sha(data)+'"}}',encoding='utf8')
        (root/m.W1H/'SHA256SUMS.txt').write_text(''.join(sums),encoding='utf8')
        if mode=='reg': digest='0'*64
        if mode=='exists': out.mkdir()
        if mode=='io':
            out.write_text('blocked',encoding='utf8')
            out=out/'subfolder'
        stdout,stderr=io.StringIO(),io.StringIO()
        try:
            with patch.object(m,'ARMS',arms),contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr):
                rc=m.main(['--root',str(root),'--registration-sha256',digest,'--out',str(out)])
        except Exception as exc:
            print(name,'raised',type(exc).__name__,'stdout empty',not stdout.getvalue(),'stderr empty before handler',not stderr.getvalue())
            return
        line=stdout.getvalue().splitlines()[0]
        result=out/'hold_check.json'
        if rc==2:
            assert re.fullmatch(r'TECH_ERROR [A-Za-z_0-9]+\n',stdout.getvalue())
            assert not result.exists() and not stderr.getvalue()
            print(name,rc,line,'no result')
        else:
            doc=json.loads(result.read_bytes())
            assert not stderr.getvalue() and rc==0 and doc['w1h_verdict_changed'] is False
            assert doc['registration_sha256']==digest and doc['tool_sha256']==sha(Path(m.__file__).read_bytes())
            print(name,rc,line,'first d',doc['d_s202'][0],'14c row2',doc['rows_e4']['14c_s202'][1])
print('same registration and tool for all successful trials')
run('flat')
run('start1',v=5820,first=8100)
run('start2',v=5391,first=8100)
run('replacement with matching list',v=5300)
for mode in ('reg','exists','seed','steps','hold','end','last','duplicate','duplicate_index','bad_sha','NaN',
             'num:0.57999','num:1e400','num:0.57999999999999999','num:1e-400',
             'end_eps','seed_eps','step_eps','Inf_unused','alias','io'):
    run(mode,mode)
