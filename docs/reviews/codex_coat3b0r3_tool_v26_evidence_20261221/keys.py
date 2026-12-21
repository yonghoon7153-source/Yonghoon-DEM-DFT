"""Check native Unicode, module name sets, and before/after key decisions, locally."""
import sys
import unicodedata as u
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from scripts import test_coating_mpm_stage3b0_r3 as t
d = t._drv()
print('versions',sys.version.split()[0],np.__version__, u.unidata_version)
print('local actual key, missing fields',d.env_key_problems(d.env_key(d.env_record())))
locked = sorted({name for m in d.LOCKED_CORE_FILES for name in d.module_code_names(m)})
print('compiled names',len(locked),'non-ASCII',sum(not name.isascii() for name in locked))
for name in ('ValueError','V\u200cal','V\u200dal','\uff36al','\U00011f04Error'):
    try:
        ns = {}
        exec('class '+name+'(Exception): pass',ns)
        comp = ('same' if name in ns else 'normalized')
    except SyntaxError:
        comp = 'syntax'
    ex = t._v25_kx(python_cause_type=name)
    a = t._v26_exc_att(d,ex,1,calls=t._R7_R5)
    result = d.classify_attempt(a['receipt'],a['run_record'],d.spec_by_tag()['R7'])
    print(ascii(name),comp,d._name_form(name),result['class'])
A = t._V2_OLD_ENV
print('actual writer passes 4 field form',d.software_key_change_problems(
    d.software_key(d.env_key(A)),d.software_key(d.env_key(d.env_record()))))
for label,kw in [('whitespace', dict(python_version=' '+A['python_version']+' ')),
                 ('case',dict(name=d.env_key(A)['blas_name'].swapcase())),
                 ('blank',dict(python_version=' ')), ('valid',dict(python_version='3.10.1')),
                 ('fullwidth',dict(python_version='３.10.20')),
                 ('format',dict(python_version='3.10\u200d.2')),
                 ('parts',dict(parts=['1.2'])),('empty digits',dict(python_version='.'))]:
    r=t._v26_env_case(d,t.s202_values(),A,t._v26_env(A,**kw))
    print(label,r['pre']['allowed'],r['pre']['errors'][:2],r['verdict'],r['verified'])
for pin in ('x', [], {}):
    s=t._v26_first_runs(d,t.s202_values(),A)
    for tag in t.TAGS:
        s[tag].append(t._v24_new(d,tag))
    s['R1'][1]['receipt']['input_pin']=pin
    with TemporaryDirectory() as td:
        t._v2_write(d,Path(td),s)
        try:
            print('pin',type(pin).__name__,d.make_summary(Path(td),wall_s=0)['verdict'])
        except Exception as e:
            print('pin',type(pin).__name__,type(e).__name__,str(e))
