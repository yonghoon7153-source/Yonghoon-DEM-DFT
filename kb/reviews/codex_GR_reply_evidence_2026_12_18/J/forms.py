"""Offline cross check at 7aa627448. Raw inputs are synthetic, no job data.
A uses exact forms/ip_hits, not the complete shell. See A/ for end-to-end.
Theta calls the full RX scanner with local snapshots and fake identity only."""
from pathlib import Path
import sys,json,tempfile,contextlib,io,re,hashlib
r=Path(sys.argv[1]).resolve()/'kb/projects'
a=(r/'dem_req03_stage2_fetch_block_v2_2026_12_15.md').read_text(encoding='utf8')
t=(r/'dem_req03_theta_v1_kgy_blocks_2026_12_16.md').read_text(encoding='utf8')
assert hashlib.sha256(a.encode()).hexdigest().startswith('ff5f9cac5a055567')
assert hashlib.sha256(t.encode()).hexdigest().startswith('9ec6d92fc45d71f3')
A={};T={}
exec(a.split('cat > "$TMP/rd.py"')[1].split('\n',1)[1].split('def species(')[0],A)
rx=t.split("\nRX='",1)[1].split("'\nSJ=",1)[0]
exec(rx.rsplit('\ntry:\n    sys.exit(main(',1)[0],T)
def scan_theta(path):
 with contextlib.redirect_stdout(io.StringIO()) as log:
  try:rc=T['main']('scan','/tmp/gq_synthetic_home','/tmp/gq_synthetic_home','/tmp/gq_synthetic_home','syntheticlogin','example.invalid','2001:db8::77',str(path))
  except Exception as ex:return {'rc':2,'error':type(ex).__name__}
 return {'rc':rc,'address_flag':'IP 주소' in log.getvalue(),'odd_flag':'해석 못' in log.getvalue()}
def rows():
 yield 'tilde_single','peer 192.0.~2.8~'
 yield 'tilde_pair','peer 192.0.~~2.8~~'
 yield 'mixed_prefix','job_111_192.0.**_2.8_**'
 yield 'mixed_prefix_b','job_111_192.0._**2.8**_'
 yield 'mixed_prefix_c','job_111_192.0.__2.8__'
 yield 'mixed_prefix_d','job_111_192.0.<b>_2.8_</b>'
 yield 'mixed_prefix_e','job_111_192.0.*2.8*'
 yield 'mixed_prefix_f','job_111_192.0.~~_2.8_~~'
 yield 'esc_apc_open','abc \x1b_xyz'
 yield 'esc_apc_closed','abc \x1b_xyz\x1b\\'
 yield 'esc_csi_closed','abc \x1b[31mfoo\x1b[0m'
 yield 'esc_osc_closed','abc \x1b]0;name\x07foo'
 yield 'esc_osc_open','abc \x1b]0;name'
 yield 'esc_dcs_closed','abc \x1bPdata\x1b\\'
 yield 'esc_dcs_open','abc \x1bPdata'
 yield 'esc_pm_closed','abc \x1b^data\x1b\\'
 yield 'esc_sos_closed','abc \x1bXdata\x1b\\'
 yield 'unformatted','192.0.2.8'
 yield 'md_simple','peer 192.0.**2.8**'
 yield 'md_num','job_111_192.0.**2.8**'
 yield 'md_emphasis','peer 192.0._2.8_'
 yield 'md_emphasis_long','peer 192.0.__2.8__'
 yield 'md_emphasis_v6','peer 2001:db8:_:77_'
 yield 'colour_md','peer=<2001:db8:\x1b[31m:77\x1b[0m>'
 yield 'comment','<!-- peer 192.0.<b>2.8</b> -->'
 yield 'invalid_utf8_csi',b'\xff peer 192.0.\x9b31m2.8'
 yield 'cr','progress 97%\rtime'
 yield 'korean','모의 로그 완료'
 yield 'osc_dangling','peer 192.0.\x1b]cc\n'
 yield 'cgi','peer 192.0.<!-- ignore -->2.8'
 yield 'zero_letter','peer 192.0.\u034f2.8'
 yield 'variant_selector','peer 192.0.\ufe0f2.8'
 yield 'ascii_inline','peer=192.0.2.8.22'
 yield 'embedded','node_2001:db8::77.csv'
 yield 'raw_then_normalized','peer=１９２．０．２．８'
 yield 'nfkc_existing','peer=192.0.2.8\uff11\uff12\uff13'
 yield 'nested_brackets','peer=192.0.<b title=">">2.8</b>'
 yield 'case_label','peer=2001:DB8::77'
 yield 'three_component_version','Program PWSCF v.7.4.1 starts on report'
 yield 'combined','peer 192.0.<b><!-- note -->**2.8**</b>'
 yield 'json_keys',r'{"192.0\u002e2.8":"a"}'
 yield 'json_repeat',r'{"x":"192.0\u002e2.8","x":"a"}'
 yield 'json_bad','{'
 yield 'json_surrogate',r'{"f":"\ud800"}'
 yield 'json_nested',r'{"m":[["192.0\u002e2.8"]]}'
 yield 'json_mixed',json.dumps({'f':'peer 192.0._2.8_'})
 yield 'cap_under','<'*510+'b>'*510
 yield 'cap_hit','<'*512+'b>'*512
out={}
with tempfile.TemporaryDirectory() as dd:
 for k,x in rows():
  b=x if isinstance(x,bytes) else x.encode()
  f=Path(dd)/('data.json' if k.startswith('json_') else 'run.log')
  f.write_bytes(b)
  av,bad=A['forms'](b); av=list(av)
  out[k]=dict(a_match=any(A['ip_hits'](o,[]) for o in [b]+av),a_bad=bool(bad),a_view_count=len(av)+1,theta=scan_theta(f))
  if k=='md_num':out[k]['a_other_views']=[v.decode() for v in av]
  if k=='invalid_utf8_csi':out[k]['surrogate_roundtrip']=b.decode('utf8','surrogateescape').encode('utf8','surrogateescape')==b
for k in ['cap_hit','cap_under']:
 print(k,out[k],file=sys.stderr)
print(json.dumps(out,indent=2,ensure_ascii=False))
