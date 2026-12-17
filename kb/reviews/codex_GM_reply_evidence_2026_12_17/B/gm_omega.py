"""Inspect OmegaConf metadata and the installed fairchem loader sources. No model calls."""
import sys,importlib.util,importlib.metadata,json,types,hashlib
from pathlib import Path
from enum import Enum
from unittest.mock import patch
import numpy as np
from omegaconf import OmegaConf as OC
target=Path(sys.argv[1]).resolve()
assert hashlib.sha256(target.read_bytes()).hexdigest().startswith("cad9235689432372")
spec = importlib.util.spec_from_file_location("gl_target",target)
m = importlib.util.module_from_spec(spec)
with patch.dict(sys.modules,{"se_sym_slab":types.SimpleNamespace(SlabError=RuntimeError,SE_ELEMENTS=())}):
    spec.loader.exec_module(m)
api=m._omegaconf_api()
assert api
out={'omegaconf':importlib.metadata.version('omegaconf')}
def flat(x): return m._flatten_config_value(x,api,[0])
calls=[]
OC.register_new_resolver("glcheck",lambda: calls.append(1) or 99)
c=OC.create({"a":[1,2],"b":"${glcheck:}","c":"${a.0}","d":"???"})
pure1=flat(c)
out['resolver_calls']=len(calls)
out['unresolved_literal']=(pure1['b']=='${glcheck:}' and pure1['c']=='${a.0}' and pure1['d']=='???')
out['stable_standard_config']=m._canonical_pure_metadata_digest(pure1)==m._canonical_pure_metadata_digest(flat(c))
out['array_refused']=not m._is_pure_metadata_value(flat(OC.create({'a':np.array([1])},flags={'allow_objects':True})))
class Tag(Enum):
    regular = 1
try:
    a=OC.create({Tag.regular:np.array([2]),'regular':True},flags={'allow_objects':True})
    b=flat(a)
    out['enum_collision']={'input_keys':len(a),'output_keys':len(b),'passes':m._is_pure_metadata_value(b)}
except Exception as e: out['enum_collision']=type(e).__name__
names_called=[]
class Changing(Enum):
    regular = 1
    @property
    def name(self):
        names_called.append(1)
        return 'value'+str(len(names_called))
try:
    c=OC.create({'a':Changing.regular},flags={'allow_objects':True})
    names_called.clear()
    r1,r2=flat(c),flat(c)
    out['enum_name_property_calls']=len(names_called)
    out['stable_dynamic_enum']=m._canonical_pure_metadata_digest(r1)==m._canonical_pure_metadata_digest(r2)
except Exception as e: out['dynamic_enum']=type(e).__name__
print(json.dumps(out,indent=2))
