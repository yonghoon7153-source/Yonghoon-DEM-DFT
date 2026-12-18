"""GR additional synthetic probes. Run under Linux via python3 -IB C/focus.py PATH_TO_SOURCE.
No real checkout, network or production commands. Fixture source is gr_c.py. 
Synthetic SHA substitution (only in cases including 'sha_pair', 'match_pair', 'wrong_pair',
'link_pair') exercises the real guard without access to the actual seal. Cases containing
'fixed' are controls rewriting only while read to while IFS=' ' read, in RAM.
"""
from pathlib import Path
import json
base=Path(__file__).with_name('gr_c.py').read_text()
head=base.split("report['collection']=")[0]
tail="def cloudy"+base.split("def cloudy")[1].split("report['cloud_shell_only']=")[0]
setup=(head+tail).replace('        x=sh("""trap',"""
        test=collect
        if mode.startswith('sha_pair'):
            test=collect.replace(voidsha,h)
        if mode.startswith(('match_pair','wrong_pair','link_pair')):
            extra_seal=j.parent/('gbthv1_'+voidid)/'out/v1_uma_energies.json'
            put(extra_seal,nxt if mode!='wrong_pair' else data)
            if mode=='link_pair':
                extra_seal.unlink();extra_seal.symlink_to(p/'newseal')
            test=collect.replace(voidsha,sha(nxt.encode()))
        if 'fixed' in mode:
            test=test.replace('while read -r a b;', "while IFS=' ' read -r a b;")
        if mode.endswith('strictifs'):
            test='IFS=$' + chr(39) + chr(10) + chr(9) + chr(39)+chr(10)+test
        x=sh(\"\"\"trap""").replace('+collect)', '+test)').replace('        return res',"""
        res['void_rejection']='무효 런의 봉인이다' in x.stdout or '무효 봉인이 아니다' in x.stdout
        res['count_stopped']='폴더가 하나가 아니다' in x.stdout
        res['void_skipped']='빼고 센다' in x.stdout and '회수하지 않는다 · 빼고 센다' in x.stdout
        return res""").replace('        env.update(ID=gid,SHA=h)',"""
        env.update(ID=gid,SHA=voidsha if mode.startswith('void_sha') else h)
        test=judge
        if mode.startswith('sha_pair'): test=judge.replace(voidsha,h)
        if 'fixed' in mode:
            test=test.replace('while read -r a b;', "while IFS=' ' read -r a b;")
        pre='IFS=$'+chr(39)+chr(10)+chr(9)+chr(39)+chr(10) if mode.endswith('strictifs') else ''
""").replace('+judge)', '+pre+test)').replace('return dict(copy=',"return dict(path_split_stopped='의 PIN_CODE 여섯 줄을 못 읽었거나' in a.stdout,void_rejection='무효 런이다' in a.stdout,copy=")
vid='20261218_091154'
vsha='a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e'
def built(testid):
    s={'voidsha':vsha,'voidid':vid}
    exec(compile(setup.replace('20260101_000000',testid),'harness','exec'),s)
    assert all(("VOID='gbthv1_"+vid+' '+vsha+"'") in s[k] for k in ('submit','collect','judge'))
    return s
res={'collection':{},'judge':{}}
c=built('20260101_000000')
v=built(vid)
for test in ('void_id','sha_pair','match_pair','wrong_pair','link_pair','clean_strictifs','void_id_strictifs','sha_pair_strictifs','match_pair_strictifs','void_id_fixed_strictifs','sha_pair_fixed_strictifs','match_pair_fixed_strictifs'):
    res['collection'][test]=(v if test.startswith('void_id') else c)['collection'](test)
for test in ('void_id','void_sha','clean_strictifs','void_id_strictifs','void_sha_strictifs','sha_pair_strictifs','void_id_fixed_strictifs','void_sha_fixed_strictifs','sha_pair_fixed_strictifs'):
    res['judge'][test]=(v if test.startswith('void_id') else c)['cloudy'](test)
for name,extra in dict(md_prefix='job_111_192.0._2.8_',mdk_prefix='job_111_192.0.**2.8**',
    md_tilde='peer 192.0.~2.8~',md6_tilde='peer 2001:db8:~:77~',
    balanced_link='peer [192.0.](https://example.invalid/v(1))2.8',
    closed_osc='label \x1b]0;foo\x07',closed_dcs='label \x1bPfoo\x1b\\',
    open_apc='label \x1b_foo',open_pm='label \x1b^foo',open_dcs='label \x1bPfoo',
    open_sos='label \x1bXfoo',open_csi='label \x1b[1;',open_osc='label \x1b]foo',
    osc_wrap='label \x1b]8;;https://example.invalid/\x1b\\abc\x1b]8;;\x1b\\',
    comment='peer 192.0.<!-- x -->2.8',bold='peer 192.0.**2.8**',
    closed_esc_charset='peer text \x1b(B',closed_esc_csi='peer \x1b[31mred\x1b[0m').items():
    res['collection'][name]=c['collection'](name,extra)
print(json.dumps(res,indent=2))
