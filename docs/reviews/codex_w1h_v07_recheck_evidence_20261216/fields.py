"""Local synthetic receipts. No scheduler or production outputs."""
import sys, tempfile, io, json
from pathlib import Path
from decimal import Decimal
from unittest.mock import patch
from copy import deepcopy
from contextlib import redirect_stdout, redirect_stderr
sys.path.insert(0,"scripts")
import suyoung_3d_wave1h as h
import suyoung_3d_wave1g as g
import test_suyoung_3d_wave1h as t
import numpy as np

calls=[]
class TextCount(str):
    __class__=int
class ReadCount(TextCount):
    def __int__(self):
        calls.append("int")
        return int(Decimal(str(self)))
class TextMap(str):
    __class__=dict
class Record(TextMap):
    def get(self,k,*a):return self.body.get(k,*a)
    def __getitem__(self,k):return self.body[k]
    def __contains__(self,k):return k in self.body
    def items(self):return self.body.items()
    def keys(self):return self.body.keys()
    def __iter__(self):return iter(self.body)
class Root:
    @property
    def __class__(self):
        calls.append("class")
        return dict
class Tagged(tuple):
    def __float__(self):
        calls.append("float")
        return 0.0
def log(n,**kw):print(json.dumps(dict(test=n,**kw),sort_keys=True))
def check(n,b,params):
    calls.clear()
    try:
        d={}
        y=h.evaluate_w1h_refine_12c_14c(*b,**dict(params,detail_sink=d))
        assert y["physics_result"] is y["stage3_go"] is y["three_dimensional_go"] is False
        assert not y["z_alignment_tested"] and not y["contact_area_gated"] and y["contact_area_role"]=="diagnostic_only"
        assert "CANARY" not in json.dumps(y)
        log(n,scope=y["check_scope"],m=y["mechanical_verdict"],t=y["transport_verdict"],both=y["both_go"],
            code=y["tech_reasons"][:4],next=y["next_step"],completion=y["completion_class"]["h1"],calls=list(calls),withheld=y["numbers_withheld"],
            published_delta=y["seeds"]["s101"]["d_phi_deformed_j_load"] is not None,
            file_count=sum(d["npz_checked"].values()))
    except (TypeError,ValueError,RuntimeError,AttributeError,OverflowError) as ex:
        import traceback
        log(n,exception=type(ex).__name__,calls=calls,frames=[(Path(f.filename).name,f.lineno) for f in traceback.extract_tb(ex.__traceback__) if 'suyoung' in f.filename])

def probe(root):
    av,pins,_=t._cli_full_setup(h,root)
    with patch.object(h,"WAVE1H_REUSE_12C",pins),patch.object(g,"probe_live_ram_budget",return_value=t.RAM):
        with patch.object(h,"evaluate_w1h_refine_12c_14c",wraps=h.evaluate_w1h_refine_12c_14c) as cm, redirect_stdout(io.StringIO()),redirect_stderr(io.StringIO()):
            assert h.main(av)==0
            args,kw=cm.call_args
        log("vocabulary",scopes=len(h.WAVE1H_REASON_SCOPES),codes=len(h.WAVE1H_REASON_CODES))
        check("ok",args,kw)
        for n,x in [("count-one",1),("count-string","0"),("count-np-str",np.str_("0")),("text-as-int",TextCount("0")),
                    ("count-fraction",ReadCount("0.9")),("count-tiny",ReadCount("-1e-400"))]:
            a=deepcopy(args)
            a[1]["nonfinite_count"]=x
            check(n,a,kw)
        for n,k,x in [("ratio","ds",ReadCount("1.9")),("unload-text","voxel_unload",""),
                      ("unload-map","voxel_unload",TextMap("u")),("unload-np","voxel_unload",np.array([1,2])),
                      ("negative","ke_am_over_wext_target",Decimal("-1e-400")),
                      ("tuple","ke_am_over_wext_target",Tagged(("-1e-400",))),
                      ("tuple-extra","CANARY",Tagged((1,))),("bad-root","root",Root())]:
            a=list(deepcopy(args))
            if k=="root": a[1]=x
            elif k=="ds": a[1]["voxel_load"]["downsample_used"]=x
            else:a[1][k]=x
            check(n,a,kw)
        a=list(deepcopy(args))
        r=Record("carrier")
        r.body=a[1]
        r.body["ke_am_over_wext_target"]=Decimal("-1e-400")
        a[1]=r
        check("record-tiny",a,kw)
        for n,k,x in [("cli-count-text","nonfinite_count","0"),("cli-count-frac","nonfinite_count","0.9"),
                      ("cli-count-real","nonfinite_count",0.9),("cli-count-int","nonfinite_count",1),
                      ("cli-map","voxel_unload","u"),("cli-ratio","ds","1.9"),("cli-ok","nonfinite_count",0)]:
            f=Path(av[av.index("--h1-receipt")+1])
            raw=f.read_bytes()
            a=json.loads(raw)
            if k=="ds":a["voxel_load"]["downsample_used"]=x
            else:a[k]=x
            f.write_text(json.dumps(a))
            with redirect_stdout(io.StringIO()) as out,redirect_stderr(io.StringIO()) as err:rc=h.main(av)
            y=json.loads((root/"eval.json").read_bytes())
            log(n,rc=rc,err=bool(err.getvalue()),both=y["both_go"],code=y["tech_reasons"][:4])
            f.write_bytes(raw)
        for arg,token in [("--h1-receipt","-1e-400"),("--r101-recomputed-t16","1e-400")]:
            f=Path(av[av.index(arg)+1])
            saved=f.read_bytes()
            data=json.loads(saved)
            if arg=="--h1-receipt":
                data["ke_am_over_wext_target"]="TOKEN"
            else:
                data["c1r_roll"].update(status="EXACT_FULL_F64",rel_tau2_raw="TOKEN",abs_phi_raw=0)
            f.write_text(json.dumps(data).replace('"TOKEN"',token))
            with redirect_stdout(io.StringIO()) as out,redirect_stderr(io.StringIO()) as err:rc=h.main(av)
            y=json.loads((root/"eval.json").read_bytes())
            assert rc==2 and y["numbers_withheld"] and not y["both_go"]
            assert all(v.get(k) is None for v in y["seeds"].values() for k in h._SEED_NUMBER_KEYS)
            log("source-"+arg,token=token,rc=rc,withheld=y["numbers_withheld"],code=y["tech_reasons"][:4])
            f.write_bytes(saved)
if __name__=="__main__":
    print(h.WAVE1H_TOOL_VERSION)
    with tempfile.TemporaryDirectory() as work:probe(Path(work))
