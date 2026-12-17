"""GL B supplemental CPU probes, NumPy fixtures. No external checkpoint or inference.
Usage: python -B gl_b_probes.py path/to/relax_uma_d3.py
Runs against original target file. Replaces torch/fairchem only in-memory.
"""
import collections, dataclasses, hashlib, importlib.util, json, sys, tempfile, types
from unittest.mock import patch
from pathlib import Path
import numpy as np

target = Path(sys.argv[1]).resolve()
assert hashlib.sha256(target.read_bytes()).hexdigest().startswith("cad9235689432372")
spec = importlib.util.spec_from_file_location("gl_target",target)
m = importlib.util.module_from_spec(spec)
with patch.dict(sys.modules,{"se_sym_slab":types.SimpleNamespace(SlabError=RuntimeError,SE_ELEMENTS=())}):
    spec.loader.exec_module(m)
J = 'module.backbone.Jd_0'
def one(mode):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        ck = root/'synthetic.pt'
        ck.write_bytes(b'checkpoint')
        other = root/'late.pt'
        other.write_bytes(b'side')
        pkg = root/'pkg'
        pins = {}
        for rel in m._UMA_AUX_PKG_RELPATHS:
            f = pkg/rel
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_bytes(rel.encode())
            pins[rel] = hashlib.sha256(f.read_bytes()).hexdigest()
        f = pkg/m._MLIP_CKPT_MODULE_RELPATH
        f.parent.mkdir(parents=True,exist_ok=True)
        f.write_text('# mock')
        mods = {}
        for name in ['fairchem.core.pretrained_mlip','fairchem.core.calculate.ase_calculator',m._MLIP_CKPT_MODULE,'torch']:
            p = ''
            for part in name.split('.'):
                n = (p+'.'+part).lstrip('.')
                if n not in mods: mods[n] = types.ModuleType(n)
                if p: setattr(mods[p],part,mods[n])
                p = n
        fc, tor, inf=mods['fairchem.core'],mods['torch'], mods[m._MLIP_CKPT_MODULE]
        fc.__file__ = str(pkg/'__init__.py')
        inf.__file__ = str(f)
        fc.__version__='2.21.0'
        tor.__version__='mock'
        tor.version=types.SimpleNamespace(cuda=None)
        cls=dataclasses.make_dataclass(m._MLIP_CKPT_QUALNAME,m._MLIP_CKPT_FIELDS)
        cls.__module__=m._MLIP_CKPT_MODULE
        inf.MLIPInferenceCheckpoint=cls
        ema = {J : np.array([[1.25]], np.float64), 'module.layer.weight':np.ones(3,np.float32),'n_averaged': np.array(4,dtype=np.int64)}
        mod = {k[7:]:v.copy() for k,v in ema.items() if k.startswith('module.')}
        if mode == 'read_both': mod['layer.weight']*=2
        if mode.startswith('nan_'): ema[J] = np.array([[0x7ff8000000000001]],np.uint64).view(np.float64)
        if mode == 'negzero': ema[J] = np.array([[0]],np.float64)
        def tload(p,*a,**k):
            data = Path(p).read_bytes()
            if data!=b'checkpoint': return data
            typ = cls
            if mode == 'subclass': typ=type('Sub',(cls,),{})
            return typ({},mod,ema,[])
        tor.load=tload
        class Active:
            def __init__(self,s): self.s=s
            def state_dict(self): return dict(self.s)
            def named_parameters(self,remove_duplicate=True):
                yield 'module.layer.weight', self.s['module.layer.weight']
        def predictor(*a,**k):
            c=tor.load(ck)
            if mode=='extra_during': tor.load(other)
            if mode in ('raw_only','raw_link','raw_and_torch'):
                rp = pkg/next(iter(m._UMA_AUX_PKG_RELPATHS))
                if mode=='raw_link':
                    q=rp.parent/'link.pt'; q.symlink_to(rp); rp=q
                with open(rp,'rb') as rf: rf.read()
                if mode=='raw_and_torch':
                    for r in m._UMA_AUX_PKG_RELPATHS: tor.load(pkg/r)
            elif mode!='no_aux':
                for r in m._UMA_AUX_PKG_RELPATHS: tor.load(pkg/r)
            if mode=='read_both': _=c.model_state_dict['layer.weight']
            if mode=='view_only':
                _=c.ema_state_dict.items()  # no iteration, no tensor value read
                sd={k:v.copy() for k,v in ema.items()}  # independently from fixture, no access to returned mapping entries
            else:
                sd={k:v.copy() for k,v in c.ema_state_dict.items()}
            if mode == 'raw_bind': sd[J[7:]]=sd.pop(J).astype(np.float32)
            if mode == 'shape_bind': sd[J]=sd[J].astype(np.float32).reshape(-1)
            return types.SimpleNamespace(model=Active(sd),checkpoint_path=str(ck))
        fc.pretrained_mlip.get_predict_unit=predictor
        class Calculator:
            def __init__(self,p,*a,**k):
                self.predictor=p
                if mode=='extra_in_constructor': self.extra=tor.load(other)
        fc.calculate.ase_calculator.FAIRChemCalculator=Calculator
        with patch.dict(sys.modules,mods), patch.dict(m._UMA_AUX_PKG_SHA256,pins), patch.object(m.glob,'glob',return_value=[]):
            calc,info=m.make_calc('uma','cpu','none')
            ev=info['loaded_checkpoint_evidence']
            out={'bind':bool(ev['weights_match']), 'aux_loaded':len(ev['aux_package_loads'])}
            if not out['bind']: return out
            out['pre_eval']=bool(m.verify_calc_active_weights(calc,ev)[0])
            sd=calc.predictor.model.s
            if mode=='extra_after': tor.load(other)
            if mode=='same_dtype_ulp': sd[J]=np.nextafter(sd[J],np.inf)
            else: sd[J]=sd[J].astype(np.float32)
            if mode=='jd16': sd[J]=sd[J].astype(np.float16)
            if mode=='raw_seal': sd[J[7:]]=sd.pop(J)
            if mode=='shape_seal': sd[J]=sd[J].reshape(-1)
            if mode=='nonjd_cast': sd['module.layer.weight']=sd['module.layer.weight'].astype(np.float64)
            if mode=='jd32_ulp': sd[J]=np.nextafter(sd[J],np.float32(np.inf))
            if mode=='negzero': sd[J]*=-1
            if mode=='nan_f32_payload_changed': sd[J].view(np.uint32)[0,0]^=1
            if mode=='nan_low_payload_lost': sd[J]=np.array([[0x7ff8000000000002]],np.uint64).view(np.float64).astype(np.float32)
            out['pre_seal']=bool(m.verify_calc_active_weights(calc,ev)[0])
            return out

modes='ok raw_only raw_link raw_and_torch read_both view_only no_aux extra_during extra_in_constructor extra_after subclass raw_bind raw_seal shape_bind shape_seal jd16 nonjd_cast same_dtype_ulp jd32_ulp negzero nan_f32_payload_changed nan_low_payload_lost'.split()
result={s:one(s) for s in modes}
print(json.dumps(result, indent=1))

