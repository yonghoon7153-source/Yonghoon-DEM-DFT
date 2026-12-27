#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""케이스 페이지의 GPU 서버 명령 — 공개 리포에는 주소 · 계정이 없고, 적은 주소는 그 브라우저에만 남는다 (SELF-282 · 1저자 12-27 "서버 주소 가리기" · 시험 먼저).

템플릿의 명령에는 자리표시 (계정@gabia주소 · 계정@kgy주소) 만 있다.  화면의 칸에 적어 저장하면 (localStorage 열쇠 하나) 고정 블록과 첨가제 카드의 명령이
같은 함수 (`srvFill`) 로 모두 그 주소가 되어, 복사 버튼이 바로 도는 명령을 준다.

  T  템플릿 글 — IPv4 가 하나도 없다 · 칸 둘과 저장 버튼이 서버 블록 위에 있다 · /root 길이 없다 · 값은 글자로만 넣는다 · 열 때 채운다
  P  저장 전 — 두 서버의 ssh · scp 가 모두 자리표시 · 자리표시에 셸 특수문자 없음 · gabia 의 길은 ~/work 로 시작
  S  저장 뒤 — 고정 블록 · 카드 · 복사 버튼 · 다시 열기 · 고쳐 적기 · 빈칸 = 지우기
  R  꼴이 다른 값은 받지 않는다 (저장도 화면도 그대로 · 짧은 말) · 저장소에 든 이상한 값도 쓰지 않는다
  B  localStorage 가 막혀도 화면이 돈다 · 서버 블록이 없는 보관 화면에서도
  W  실제 앱이 그린 화면

  python3 webapp/test_server_hosts_hidden.py      # 종료코드 0 = PASS
"""
import collections
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from test_closed_param_labels import js_const, js_fn, make_case, run_node   # noqa: E402  (같은 도구 — 화면 JS 를 잘라 node 로)

_ok, _fail = 0, []
IPV4 = re.compile(r'(?<![\d.])\d{1,3}(?:\.\d{1,3}){3}(?![\d.])')
GABIA, KGY = '계정@gabia주소', '계정@kgy주소'
G1, K1, G2 = 'tester@192.0.2.10', 'run_er@198.51.100.7', 'other.user@gpu-1.example.org'      # 문서 예시 주소 — 실제 서버가 아니다
BAD = ['a b@c', 'x@y;rm', '<b>@h', '@h', 'a@', 'a', 'a@b@c', 'a@b:22', "a@b'", 'a@$(id)', 'a@b\nc', GABIA]
STATIC, CARD = 4, 6            # 서버마다 명령에 주소가 나오는 횟수 — 고정 블록 (올리기 1 · 실행 1 · 받기 2) · 카드 (STEP4 받기 2 가 더 있다)

DRIVER = r'''
const plain = h => h.replace(/<[^>]*>/g, '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&amp;/g, '&');
const box = m => ({ getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; } });
const shut = new Proxy({}, { get() { throw new Error('막힘'); } });
const full = { getItem: () => null, setItem() { throw new Error('가득'); }, removeItem() { throw new Error('가득'); } };
function open(store, bare) {            // 화면을 한 번 연다 (bare = 서버 블록이 없는 보관 화면)
  const el = {}, copied = [], fixed = (bare ? [] : FIXED).map(t => ({ textContent: t }));
  let made = [], heads = [];
  if (!bare) {
    for (const k of ['srv-gabia', 'srv-kgy', 'srv-status', 'add-variant-name']) el[k] = { value: '', textContent: '', style: {} };
    el['add-gpu-cmds'] = { set innerHTML(h) {
      made = [...h.matchAll(/<div class="cmd-block">.*?<pre>([\s\S]*?)<\/pre>/g)].map(m => ({ textContent: plain(m[1]) }));
      heads = [...h.matchAll(/<div class="srv-head"[^>]*>([\s\S]*?)<\/div>/g)].map(m => ({ textContent: plain(m[1]) }));
    } };
  }
  const document = { getElementById: k => el[k] || null, querySelectorAll: q => q.split(',').map(s => s.trim())
    .flatMap(s => s === '.cmd-block pre' ? [...fixed, ...made] : s === '.srv-head' ? heads : []) };
  const navigator = { clipboard: { writeText: t => { copied.push(t); return Promise.resolve(); } } };
  const page = new Function('document', 'localStorage', 'navigator', 'setTimeout', CODE + '\nreturn { SRV, srvInit, srvSave, updateAdditiveGpuCmds, copyCmd };')(
    document, store, navigator, () => {});
  const copy = ps => { copied.length = 0; ps.forEach(p => page.copyCmd({ parentElement: { querySelector: () => p } })); return [...copied]; };
  page.srvInit();
  const first = copy(fixed);            // 카드를 만들기 전 — 첨가제를 고르지 않은 화면은 여기서 끝난다
  page.updateAdditiveGpuCmds();
  return { key: page.SRV.key,
           save(g, k) { el['srv-gabia'].value = g; el['srv-kgy'].value = k; this.went = page.srvSave(); return this; },
           look() { return { first, fixed: copy(fixed), made: copy(made), heads: heads.map(h => h.textContent), went: this.went,
                             said: bare ? '' : el['srv-status'].textContent, boxes: bare ? [] : [el['srv-gabia'].value, el['srv-kgy'].value] }; } };
}
const out = {}, m = {}, KEY = open(box({})).key, both = JSON.stringify({ gabia: G1, kgy: K1 });
out.none = open(box(m)).look();
out.saved = open(box(m)).save(' ' + G1 + ' ', K1).look();  out.keys = Object.keys(m);  out.kept = JSON.parse(m[KEY]);
out.again = open(box(m)).look();
const p = open(box(m));
out.other = p.save(G2, K1).look();
out.one = p.save('', K1).look();  out.keptOne = JSON.parse(m[KEY]);
out.zero = p.save(' ', '').look();  out.keysZero = Object.keys(m);
out.bad = BAD.flatMap(v => [[v, K1], [G2, v]].map(([g, k], i) => { const s = { [KEY]: both }; const o = open(box(s)).save(g, k).look();
  return { v, i, kept: JSON.stringify(s) === JSON.stringify({ [KEY]: both }), ...o }; }));
out.planted = [JSON.stringify({ gabia: '<img src=x>@h', kgy: K1 }), '{깨진 글', 'null', '7', '["a"]'].map(s => open(box({ [KEY]: s })).look());
out.shut = open(shut).look();  out.shutSaved = open(shut).save(G1, K1).look();
out.fullSaved = open(full).save(G1, K1).look();
out.bare = open(box({ [KEY]: both }), true).look();
console.log(JSON.stringify(out));
'''


def chk(name, cond, why=''):
    global _ok
    if cond:
        _ok += 1
        print(f'  PASS  {name}')
    else:
        _fail.append(name)
        print(f'  FAIL  {name}' + (f"  ({IPV4.sub(lambda m: m[0].split('.')[0] + '.x', why)})" if why else ''))      # 주소는 첫 칸만 (시험 기록도 공개된다)


def hosts(cmds):
    """ssh · scp 줄이 향하는 곳을 센다 — 자리표시를 쓰는지와 상관없이 명령에서 바로 읽는다."""
    n = collections.Counter()
    for ln in (x for c in cmds for x in c.splitlines()):
        if ln.startswith('ssh '):
            n[ln.split()[1]] += 1
        elif ln.startswith('scp '):
            n.update(w.split(':')[0] for w in ln.split() if ':' in w)
    return dict(n)


def swap(cmds, g, k):
    return [c.replace(GABIA, g).replace(KGY, k) for c in cmds]


def fixed_blocks(html):
    """고정 블록의 명령 글 (jinja 를 거친 그대로)."""
    from jinja2 import Environment
    part = html[html.index("{% set zip = 'mpm_input_'"):html.index('<!-- MPM 결과 파라미터')]
    page = Environment(autoescape=True).from_string(part).render(case=dict(id='case_282', name='case_282'))
    from html import unescape
    return [unescape(x) for x in re.findall(r'<div class="cmd-block">.*?<pre>(.*?)</pre>', page, re.S)]


def main():
    html = open(os.path.join(HERE, 'templates', 'single.html'), encoding='utf-8').read()
    chk('★ T1 템플릿에 IPv4 주소가 하나도 없다 (계정@주소 포함)', not IPV4.search(html), f'{len(IPV4.findall(html))} 곳')
    chk('T2 첫 서버의 길에 /root 가 없다 (~/work)', '/root' not in html, f"{html.count('/root')} 곳")
    form = re.search(r'<form id="srv-form".*?</form>', html, re.S)
    form = form[0] if form else ''
    chk('T3 칸 둘 · 저장 버튼이 서버 블록 위에 있다', bool(form) and html.index('id="srv-form"') < html.index('GPU 서버(gabia)')
        and [x in form for x in ('id="srv-gabia"', 'id="srv-kgy"', 'type="submit"', 'onsubmit="return srvSave()"')] == [True] * 4)
    chk('T4 이 브라우저에만 남고 리포에는 없다고 적혀 있다', '이 브라우저' in form and '리포' in form)
    chk('T5 칸에 name 이 없다 (폼이 그냥 보내져도 주소가 웹 주소줄 · 서버 기록에 남지 않는다)', bool(form) and not re.search(r'\sname=', form))
    try:
        js = '\n'.join([js_const(html, 'SRV')] + [js_fn(html, n) for n in ('srvOk', 'srvFill', 'srvInit', 'srvSave')])
    except ValueError as e:
        js = None
        print(f'        ({e})')
    chk('T6 주소를 다루는 함수가 템플릿에 있다 (SRV · srvOk · srvFill · srvInit · srvSave)', js is not None)
    if js:
        chk('T7 값은 글자로만 넣는다 (innerHTML 을 쓰지 않는다)', 'textContent' in js and not re.search(r'innerHTML|outerHTML|insertAdjacentHTML|document\.write', js))
        chk('T8 화면을 열 때마다 채운다 · 뒤로 가기로 돌아온 화면도', bool(re.search(r'^srvInit\(\);', html, re.M)) and bool(re.search(r"^window\.addEventListener\('pageshow',.*persisted.*srvInit\(\)", html, re.M)))
        fixed = fixed_blocks(html)
        vals = dict(vg=2, sp=0, pt=1, sd=0, mix='ballmill', coll='ideal', vox='0.4', s4='0.5', s4chg='', s4vmin=3.0, s4vmax=4.5, s4icut=0.05, s4rint='', s4cap='',
                    s4pp=False, s4sched='', s4chain=False, s4grid=False, tempc='', eaion='', pop='')
        code = '\n'.join([js, f'const _addVals = () => ({json.dumps(vals)}); const updateOpWarn = () => {{}};']
                         + [js_fn(html, n) for n in ('_g', '_addRecipeStr', '_tpTag', '_addTag', '_addVariantName', 'updateAdditiveGpuCmds', 'copyCmd')])
        o = run_node(f'const CODE = {json.dumps(code)}, FIXED = {json.dumps(fixed)}, G1 = {json.dumps(G1)}, K1 = {json.dumps(K1)}, G2 = {json.dumps(G2)}, BAD = {json.dumps(BAD)};\n' + DRIVER)
        chk('N0 화면 JS 가 node 에서 돈다', o is not None)
        if o:
            behaviour(o, fixed)
    tmp = tempfile.mkdtemp(prefix='srv_hosts_')
    try:
        for k, v in (('WEBAPP_RESULTS_FOLDER', 'results'), ('WEBAPP_UPLOAD_FOLDER', 'uploads'), ('WEBAPP_ARCHIVE_FOLDER', 'archive'), ('WEBAPP_MPM_LAB_FOLDER', 'mpm_lab')):
            os.makedirs(os.path.join(tmp, v), exist_ok=True)
            os.environ[k] = os.path.join(tmp, v)
        import app as A
        A.app.config.update(RESULTS_FOLDER=os.path.join(tmp, 'results'), UPLOAD_FOLDER=os.path.join(tmp, 'uploads'), TESTING=True)
        make_case(tmp, 'case_282', 'mesh')
        r = A.app.test_client().get('/single/case_282')
        page = r.get_data(as_text=True)
        chk('W1 실제 앱의 케이스 페이지가 열리고 칸과 자리표시가 있다', r.status_code == 200 and all(x in page for x in ('id="srv-form"', GABIA, KGY)), str(r.status_code))
        chk('★ W2 그 화면에도 IPv4 주소가 없다', r.status_code == 200 and not IPV4.search(page), f'{len(IPV4.findall(page))} 곳')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f'\n  {_ok} PASS · {len(_fail)} FAIL')
    return 1 if _fail else 0


def behaviour(o, fixed):
    none, want = o['none'], lambda g, k, n: {g: n, k: n, 'v100': n}
    cmds = lambda s: s['fixed'] + s['made']
    chk('★ P1 저장 전: 고정 블록의 ssh · scp 가 모두 자리표시', hosts(none['fixed']) == want(GABIA, KGY, STATIC) and none['fixed'] == fixed, str(hosts(none['fixed'])))
    chk('★ P2 저장 전: 첨가제 카드의 ssh · scp 도 모두 자리표시', hosts(none['made']) == want(GABIA, KGY, CARD), str(hosts(none['made'])))
    chk('P3 자리표시에 셸 특수문자가 없다 (그대로 붙여도 이름을 못 찾을 뿐이다)', not re.search(r'[\s<>|&;()$`"\'\\*?\[\]#~!{}]', GABIA + KGY))
    paths = [x for c in cmds(none) for x in re.findall(r"([^\s']*)work/", c)]
    chk('★ P4 두 서버의 길이 모두 ~/work 로 시작한다 (따옴표 안 · 콜론 뒤도)', len(paths) >= 20 and all(re.search(r'(?:^|:)~/$', x) for x in paths), str([x for x in paths if not x.endswith('~/')]))

    chk('★ S1 저장하면 고정 블록의 모든 명령이 그 주소', hosts(o['saved']['fixed']) == want(G1, K1, STATIC), str(hosts(o['saved']['fixed'])))
    chk('★ S2 첨가제 카드의 모든 명령도 그 주소', hosts(o['saved']['made']) == want(G1, K1, CARD), str(hosts(o['saved']['made'])))
    chk('S3 주소 말고는 한 글자도 바뀌지 않는다 · 자리표시가 남지 않는다', cmds(o['saved']) == swap(cmds(none), G1, K1) and '주소' not in ''.join(x for x in cmds(o['saved']) if '@' in x))
    chk('S4 카드 머리의 서버 이름 옆도 같은 값', o['none']['heads'][:2] == [f'▸ gabia ({GABIA})', f'▸ kgy ({KGY})'] and o['saved']['heads'][:2] == [f'▸ gabia ({G1})', f'▸ kgy ({K1})'], str(o['saved']['heads']))
    chk('★ S5 다시 열어도 그대로 (카드를 만들기 전부터) · 칸에도 저장한 값', o['again']['first'] == o['saved']['fixed'] and cmds(o['again']) == cmds(o['saved']) and o['again']['boxes'] == [G1, K1])
    chk('S6 열쇠는 하나 · 앞뒤 빈칸은 떼고 담는다', len(o['keys']) == 1 and o['kept'] == dict(gabia=G1, kgy=K1), str(o['keys']))
    chk('S7 고쳐 저장하면 옛 주소가 어디에도 없다', cmds(o['other']) == swap(cmds(none), G2, K1))
    chk('★ S8 빈칸으로 저장하면 그 서버만 자리표시로 돌아간다', cmds(o['one']) == swap(cmds(none), GABIA, K1) and o['keptOne'] == dict(kgy=K1))
    chk('S9 둘 다 비우면 저장소에 아무것도 남지 않는다', cmds(o['zero']) == cmds(none) and o['keysZero'] == [])
    chk('S10 저장은 화면을 다시 열지 않고 한 줄로 알린다', o['saved']['went'] is False and '저장' in o['saved']['said'] and '지웠' in o['zero']['said'], f"{o['saved']['said']} / {o['zero']['said']}")

    bad = o['bad']
    chk('★ R1 꼴이 다른 값은 저장하지 않고 화면도 그대로다', len(bad) == 2 * len(BAD) and all(b['kept'] and cmds(b) == cmds(o['saved']) for b in bad),
        str([(b['v'], b['i']) for b in bad if not b['kept'] or cmds(b) != cmds(o['saved'])]))
    chk('R2 짧은 말로 어느 칸인지 알린다 · 적은 글을 되비추지 않는다', all(b['went'] is False and 0 < len(b['said']) <= 45 and ('gabia', 'kgy')[b['i']] in b['said'] and '<' not in b['said'] for b in bad), str({b['said'] for b in bad}))
    chk('★ R3 저장소에 든 이상한 값은 쓰지 않는다 (맞는 쪽만 쓴다)', cmds(o['planted'][0]) == swap(cmds(none), GABIA, K1) and o['planted'][0]['boxes'] == ['', K1]
        and all(cmds(x) == cmds(none) for x in o['planted'][1:]))

    chk('★ B1 localStorage 가 막혀도 화면이 열린다 (자리표시)', cmds(o['shut']) == cmds(none))
    chk('★ B2 저장이 막히면 이 화면에만 넣고 그렇다고 말한다', all(cmds(o[k]) == cmds(o['saved']) and '새로고침' in o[k]['said'] and o[k]['went'] is False for k in ('shutSaved', 'fullSaved')), o['shutSaved']['said'])
    chk('B3 서버 블록이 없는 보관 화면에서도 오류가 없다', o['bare']['fixed'] == [] and o['bare']['made'] == [])


if __name__ == '__main__':
    raise SystemExit(main())
