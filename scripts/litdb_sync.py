#!/usr/bin/env python3
"""litdb 통합 인덱서 — 흩어진 논문 digest 를 한 곳에서 찾을 수 있게 (브랜치 체크아웃 불필요).

왜 필요한가 (2026-07-28 실측 문제):
  논문 에이전트가 만든 digest 가 **세 군데 다른 서랍**에 흩어져 있었다 —
    ① `litdb/papers/*.md`  정본 브랜치 claude/friendly-meitner-lldvar (118장)
    ② `docs/lit_*.md`      작업 브랜치 claude/solid-state-cathode-improvement-hevry0 (29장)
                            ← **이용민 교수님 DT 계보 4편이 여기 있었다**(416~628줄 풀 digest)
    ③ `litdb/papers/*.md`  이 브랜치의 2026-07-16 동결 스냅샷 (65장)
  그 결과 "이용민 논문이 litdb 에 없다"는 **오진**이 나왔다.  실제로는 있었고, 다른 서랍이라
  안 보였을 뿐이다.  또 webapp 에는 litdb 참조가 0건이라, 파이프라인이 문헌을 볼 수 없었다.

무엇을 하나:
  git plumbing(`git ls-tree` / `git show`)으로 **어떤 브랜치도 체크아웃하지 않고** 모든 digest 를
  읽어 로컬 캐시 + 검색 인덱스를 만든다.  worktree 도, 브랜치 전환도 필요 없다.
  캐시는 재생성 가능하므로 gitignore 대상 (정본은 여전히 각 브랜치의 원본).

사용:
  python3 scripts/litdb_sync.py --sync              # 전 브랜치 스캔 → 캐시+인덱스 갱신
  python3 scripts/litdb_sync.py --search "이용민 digital twin"
  python3 scripts/litdb_sync.py --show park2020_digitaltwin_assb_foundational
  python3 scripts/litdb_sync.py --stats             # 서랍별 통계 + 중복 진단
  python3 scripts/litdb_sync.py --selftest

읽기 판 (`lit-reader` 가지 = 연구실 문헌 도구가 매일 밤 새로 만드는 글판 · 커밋하지 않는다) — 계산을 설계하기 전에 여기부터
(스킬 `.claude/skills/litdb-first/SKILL.md` · 1저자 12-24):
  python3 scripts/litdb_sync.py --fetch                       # 두 논문 가지를 새로 받기
  python3 scripts/litdb_sync.py --chapters                    # 장 목록
  python3 scripts/litdb_sync.py --chapter dem-mpm             # 장 서문: 밝혀진 것 · 엇갈리는 곳 · 열린 문제 · 먼저 읽을 논문
  python3 scripts/litdb_sync.py --card <slug>                 # 읽기 카드 한 편
  python3 scripts/litdb_sync.py --values friction --track dem # 뽑아 둔 수치 (물성 이름 정규식 · --of 논문 · --in 계)
  python3 scripts/litdb_sync.py --line <slug> 120-124         # digest 원문의 그 줄 — 결정에 쓰는 숫자는 여기서 확인
  python3 scripts/litdb_sync.py --pin                         # '근거 논문' 절에 적을 서랍 판
  python3 scripts/litdb_sync.py --basis <문서.md>             # 그 문서의 '근거 논문' 절 검사 (규칙 P 와 같은 함수)
"""
import argparse
import json
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(REPO, 'litdb_cache')
INDEX = os.path.join(CACHE, 'index.json')

# 서랍 정의 — (브랜치 glob 우선순위, 경로 패턴, 종류).  우선순위 = 같은 슬러그 충돌 시 이기는 순서.
DRAWERS = [
    {'name': 'canonical', 'branch': 'claude/friendly-meitner-lldvar',
     'pattern': r'^litdb/papers/(?!_TEMPLATE)[^/]+\.md$', 'kind': 'card', 'rank': 0,
     'note': 'litdb 정본 서랍 (CLAUDE.md 단일-서랍 규칙)'},
    {'name': 'worknotes', 'branch': 'claude/solid-state-cathode-improvement-hevry0',
     'pattern': r'^docs/lit_[^/]+\.md$', 'kind': 'note', 'rank': 1,
     'note': '건식후막 작업 브랜치의 풀 digest (정본 미승격)'},
    {'name': 'frozen', 'branch': 'claude/stoic-knuth-NObVQ',
     'pattern': r'^litdb/papers/(?!_TEMPLATE)[^/]+\.md$', 'kind': 'card', 'rank': 2,
     'note': '이 브랜치의 2026-07-16 동결 스냅샷 (참조 전용)'},
]
# 인덱스에 함께 실을 큐레이션/포지셔닝 문서 (카드가 아니라 맥락 문서)
CONTEXT_DOCS = [
    ('claude/solid-state-cathode-improvement-hevry0', 'docs/literature_yonsei_dtbl_2026.md'),
    ('claude/solid-state-cathode-improvement-hevry0', 'docs/positioning_vs_geodict.md'),
    ('claude/solid-state-cathode-improvement-hevry0', 'litdb/DRY_THICKFILM_INDEX.md'),
    ('claude/friendly-meitner-lldvar', 'litdb/INDEX.md'),
    ('claude/friendly-meitner-lldvar', 'litdb/comparison_vs_ours.md'),
]


def _git(*args, ok_fail=False):
    r = subprocess.run(['git', '-C', REPO] + list(args), capture_output=True, text=True)
    if r.returncode != 0:
        if ok_fail:
            return None
        raise SystemExit(f'git {" ".join(args[:2])} 실패: {r.stderr.strip()[:200]}')
    return r.stdout


def _ref(branch):
    """origin/<branch> 우선, 없으면 로컬 <branch>.  둘 다 없으면 None."""
    for ref in (f'origin/{branch}', branch):
        if _git('rev-parse', '--verify', '-q', ref, ok_fail=True):
            return ref
    return None


def _slug(path):
    b = os.path.basename(path)[:-3]                          # .md 제거
    return b[4:] if b.startswith('lit_') else b              # docs/lit_x.md ↔ papers/x.md 슬러그 통일


def _title(text, slug):
    for ln in text.split('\n'):
        if ln.startswith('# '):
            return ln[2:].strip()
    return slug


def sync(verbose=True):
    os.makedirs(CACHE, exist_ok=True)
    entries, missing = {}, []
    for d in DRAWERS:
        ref = _ref(d['branch'])
        if ref is None:
            missing.append(d['branch']); continue
        listing = _git('ls-tree', '-r', '--name-only', ref) or ''
        pat = re.compile(d['pattern'])
        n = 0
        for path in listing.split('\n'):
            if not path or not pat.match(path):
                continue
            text = _git('show', f'{ref}:{path}', ok_fail=True)
            if text is None:
                continue
            slug = _slug(path)
            rec = {'slug': slug, 'title': _title(text, slug), 'drawer': d['name'],
                   'branch': d['branch'], 'path': path, 'kind': d['kind'], 'rank': d['rank'],
                   'lines': text.count('\n') + 1, 'chars': len(text)}
            fn = f"{d['name']}__{slug}.md"
            with open(os.path.join(CACHE, fn), 'w', encoding='utf-8') as fh:
                fh.write(text)
            rec['cache_file'] = fn
            entries.setdefault(slug, []).append(rec)
            n += 1
        if verbose:
            print(f"  [{d['name']:9s}] {d['branch'][:44]:44s} {n:4d}장")
    ctx = []
    for branch, path in CONTEXT_DOCS:
        ref = _ref(branch)
        if ref is None:
            continue
        text = _git('show', f'{ref}:{path}', ok_fail=True)
        if text is None:
            continue
        fn = 'context__' + os.path.basename(path)
        with open(os.path.join(CACHE, fn), 'w', encoding='utf-8') as fh:
            fh.write(text)
        ctx.append({'path': path, 'branch': branch, 'cache_file': fn,
                    'title': _title(text, os.path.basename(path)), 'lines': text.count('\n') + 1})
    # 슬러그별 대표 = rank 최소(정본 우선).  나머지는 also_in 으로 보존 — 어느 서랍에 뭐가 있는지 투명.
    flat = []
    for slug, recs in sorted(entries.items()):
        recs.sort(key=lambda r: r['rank'])
        head = dict(recs[0])
        head['also_in'] = [{'drawer': r['drawer'], 'branch': r['branch'], 'path': r['path'],
                            'lines': r['lines'], 'cache_file': r['cache_file']} for r in recs[1:]]
        flat.append(head)
    idx = {'schema': 'litdb-index-v1', 'repo': REPO, 'n_slugs': len(flat),
           'n_files': sum(1 + len(e['also_in']) for e in flat), 'missing_branches': missing,
           'drawers': [{k: d[k] for k in ('name', 'branch', 'kind', 'note')} for d in DRAWERS],
           'context_docs': ctx, 'entries': flat}
    with open(INDEX, 'w', encoding='utf-8') as fh:
        json.dump(idx, fh, ensure_ascii=False, indent=1)
    if verbose:
        print(f"  [context  ] 큐레이션·포지셔닝 문서 {len(ctx)}건")
        print(f"→ 슬러그 {len(flat)}개 (파일 {idx['n_files']}개) → {INDEX}")
        if missing:
            print(f"  ⚠ 접근 불가 브랜치: {missing} (git fetch 필요할 수 있음)")
    return idx


def load_index():
    if not os.path.exists(INDEX):
        raise SystemExit('인덱스 없음 — 먼저: python3 scripts/litdb_sync.py --sync')
    return json.load(open(INDEX, encoding='utf-8'))


def _body(rec):
    p = os.path.join(CACHE, rec['cache_file'])
    return open(p, encoding='utf-8').read() if os.path.exists(p) else ''


def search(query, idx=None, limit=15, snippet_chars=260):
    """토큰 AND 점수 검색 — 제목 가중 5, 본문 1, 슬러그 3.  한국어/영어 혼용 그대로 동작."""
    idx = idx or load_index()
    toks = [t for t in re.split(r'\s+', query.strip().lower()) if t]
    if not toks:
        return []
    out = []
    for rec in idx['entries']:
        body = _body(rec)
        bl, tl, sl = body.lower(), rec['title'].lower(), rec['slug'].lower()
        if not all((t in bl or t in tl or t in sl) for t in toks):
            continue
        score = sum(5 * tl.count(t) + 3 * sl.count(t) + bl.count(t) for t in toks)
        pos = min((bl.find(t) for t in toks if bl.find(t) >= 0), default=0)
        s = max(0, pos - snippet_chars // 3)
        snip = re.sub(r'\s+', ' ', body[s:s + snippet_chars]).strip()
        out.append({**{k: rec[k] for k in ('slug', 'title', 'drawer', 'branch', 'path', 'lines')},
                    'also_in': rec.get('also_in', []), 'score': score, 'snippet': snip})
    out.sort(key=lambda r: -r['score'])
    return out[:limit]


def get_card(slug, drawer=None, idx=None):
    idx = idx or load_index()
    for rec in idx['entries']:
        if rec['slug'] != slug:
            continue
        if drawer and rec['drawer'] != drawer:
            for alt in rec.get('also_in', []):
                if alt['drawer'] == drawer:
                    return {**rec, **alt, 'body': open(os.path.join(CACHE, alt['cache_file']),
                                                       encoding='utf-8').read()}
        return {**rec, 'body': _body(rec)}
    return None


def stats(idx=None):
    idx = idx or load_index()
    by = {}
    for rec in idx['entries']:
        by[rec['drawer']] = by.get(rec['drawer'], 0) + 1
        for a in rec['also_in']:
            by[a['drawer']] = by.get(a['drawer'], 0) + 1
    dup = [r for r in idx['entries'] if r['also_in']]
    print(f"슬러그 {idx['n_slugs']} · 파일 {idx['n_files']}")
    for d in idx['drawers']:
        print(f"  {d['name']:9s} {by.get(d['name'], 0):4d}장  — {d['note']}")
    print(f"\n중복 슬러그(여러 서랍 동시 존재) {len(dup)}건 — 대표는 rank 우선(정본>작업>동결):")
    for r in dup[:10]:
        print(f"  · {r['slug'][:52]:52s} {r['drawer']}({r['lines']}줄)"
              + ''.join(f" + {a['drawer']}({a['lines']})" for a in r['also_in']))
    if len(dup) > 10:
        print(f"  … 외 {len(dup) - 10}건")
    only = {}
    for r in idx['entries']:
        if not r['also_in']:
            only.setdefault(r['drawer'], []).append(r['slug'])
    print("\n한 서랍에만 있는 것 (= 다른 서랍에서 안 보이던 것):")
    for d, ss in sorted(only.items()):
        print(f"  {d:9s} {len(ss):4d}장" + (f"  예: {', '.join(ss[:3])}" if ss else ''))
    print(f"\n맥락 문서 {len(idx['context_docs'])}건: "
          + ', '.join(os.path.basename(c['path']) for c in idx['context_docs']))


# ── 읽기 판 (lit-reader) · '근거 논문' 절 (1저자 12-24 *"가장 좋은건 우리의 가장 큰 힘인 이 litdb로 사고하는거니까"*) ──────
CANON, READER = DRAWERS[0]['branch'], 'lit-reader'
VERDICTS = ('맞음', '범위 안', '다름', '문헌끼리 갈림', '근거 없음')      # 판정 칸은 이 다섯 가운데 하나로 시작한다
_NEEDS_ACTION = ('다름', '문헌끼리 갈림', '근거 없음')                    # 뒤에 ' — 할 일' 이 있어야 한다
_SLUGLIKE = re.compile(r'^[a-z][a-z0-9-]*\d{4}[a-z]?[-_][A-Za-z0-9_.-]+$')  # 성+연도_주제 (연도 없는 카드 이름은 서랍에 있을 때만 알아본다)


def fetch():
    _git('fetch', '-q', 'origin', CANON, READER)


def reader(path):
    """읽기 판의 파일 하나.  가지가 없으면 한 번 받아 본다 (새 컨테이너)."""
    if _ref(READER) is None:
        _git('fetch', '-q', 'origin', READER, ok_fail=True)
    ref = _ref(READER)
    if ref is None:
        raise SystemExit(f'읽기 판 가지가 없다 — git fetch origin {READER}')
    return _git('show', f'{ref}:{path}', ok_fail=True)


def chapter(cid):
    """장 서문 (논문 목록 앞까지) — 근거 괄호는 slug 만 남긴다."""
    t = reader(f'chapters/{cid}.md')
    if t is None:
        raise SystemExit(f'없는 장: {cid}  (--chapters 로 목록)')
    t = t.split('\n## 이 장의 논문')[0]
    return re.sub(r'\[근거:[^\]]*\]', lambda m: '[' + ' · '.join(dict.fromkeys(re.findall(r'`([^`]+)`', m[0]))) + ']', t)


def values(cls, of='', system='', track='', limit=80):
    """→ (맞는 줄 수, 앞에서부터 limit 줄).  물성 (분류 · 이름) 이 cls 에 맞는 수치 — 논문마다의 values/*.csv 를 전부 훑는다."""
    import csv
    import io
    import tarfile
    ref = _ref(READER) if reader('README.md') is not None else None
    raw = subprocess.run(['git', '-C', REPO, 'archive', ref, 'values'], capture_output=True)
    if raw.returncode:
        raise SystemExit('git archive 실패: ' + raw.stderr.decode('utf-8', 'replace')[:200])
    rx = [re.compile(x, re.I) if x else None for x in (cls, of, system, track)]
    n, out = 0, []
    with tarfile.open(fileobj=io.BytesIO(raw.stdout)) as tf:
        for m in tf:
            slug = os.path.basename(m.name)[:-4]
            if not m.isfile() or (rx[1] and not rx[1].search(slug)):
                continue
            for r in csv.DictReader(io.StringIO(tf.extractfile(m).read().decode('utf-8-sig'), newline='')):
                if not (rx[0].search(r['property_class']) or rx[0].search(r['property'])):
                    continue
                if (rx[2] and not rx[2].search(r['system'])) or (rx[3] and not rx[3].search(r['track'])):
                    continue
                n += 1
                if n <= limit:
                    out.append(r)
    return n, out


def digest_lines(pin, slug):
    """그 판의 digest 를 줄 목록으로.  못 보면 None."""
    t = _git('show', f'{pin}:litdb/papers/{slug}.md', ok_fail=True)
    return None if t is None else t.split('\n')


_AT = {}


def slugs_at(pin):
    """그 판의 정본 서랍에 있는 논문 이름들.  판이 이 저장소에 없으면 None (서버의 얕은 사본 등)."""
    if pin not in _AT:
        t = _git('ls-tree', '-r', '--name-only', pin, 'litdb/papers/', ok_fail=True)
        got = {os.path.basename(x)[:-3] for x in (t or '').split('\n') if x.endswith('.md')} - {'_TEMPLATE'}
        _AT[pin] = got or None
    return _AT[pin]


def basis_section(text):
    """→ '근거 논문' 절들의 본문 목록.  코드 블록 · 주석 안의 것은 절이 아니다."""
    t = re.sub(r'<!--.*?-->', '', re.sub(r'^(```|~~~).*?^\1[ \t]*$', '', text, flags=re.M | re.S), flags=re.S)
    hs = list(re.finditer(r'^(#{1,6})[ \t]+(.+?)[ \t]*$', t, re.M))
    out = []
    for i, h in enumerate(hs):
        if len(h[1]) > 1 and re.match(r'(?:[§\d.\-–]+\s*)*근거 논문\b', h[2]):
            end = next((x.start() for x in hs[i + 1:] if len(x[1]) <= len(h[1])), len(t))
            out.append(t[h.end():end])
    return out


def _tables(body):
    """→ [(머리 칸들, [줄 칸들 …]) …] — 머리 줄 바로 아래가 |---| 인 것만 표다."""
    def cells(x):
        x = x.strip()[1:]
        return [c.strip() for c in re.split(r'(?<!\\)\|', x[:-1] if re.search(r'(?<!\\)\|$', x) else x)]
    L = [cells(x) if x.strip().startswith('|') else None for x in body.split('\n')]
    rule = lambda c: c is not None and all(re.fullmatch(r':?-+:?', x) for x in c)
    out, i = [], 0
    while i < len(L) - 1:
        if L[i] is None or not rule(L[i + 1]):
            i += 1
            continue
        head, i, rows = L[i], i + 2, []
        while i < len(L) and L[i] is not None:
            rows.append(L[i])
            i += 1
        out.append((head, rows))
    return out


def basis_problems(text, at, draft=False):
    """'근거 논문' 절 (draft=True 면 근거 지도) 이 비어 있지 않은가 → (문제 목록 'CODE| 말', 정보).
    at(판) → 그 판의 논문 이름 집합 또는 None (안 보임 = 이름은 못 봤다고 표지만)."""
    info = {'pin': None, 'slugs': [], 'rows': 0, 'exempt': None, 'unseen': False}
    secs = [text] if draft else basis_section(text)
    if not secs:
        return ["P_NO_SECTION| '근거 논문' 절이 없다 (꼴 = .claude/skills/litdb-first/SKILL.md)"], info
    bad = ["P_TWICE| '근거 논문' 절이 둘 이상이다"] if len(secs) > 1 else []
    body = secs[0]
    ex = re.search(r'^\W*해당 없음\s*[—–:=-]+\s*(\S.{9,})$', body, re.M)
    if ex and not draft:
        info['exempt'] = ex[1].strip()
        return bad, info
    pin = re.search(r'논문 가지 판\s*[=:]?\s*`?([0-9a-f]{7,40})\b', body)
    have = at(pin[1]) if pin else set()
    if not pin:
        bad.append('P_PIN| 어느 판의 논문 서랍을 봤는지 없다 — 논문 가지 판 `<커밋>` (python3 scripts/litdb_sync.py --pin)')
    else:
        info['pin'], info['unseen'] = pin[1], have is None
    known = lambda s: [k for k in (re.sub(r'^litdb-canon:', '', x) for x in re.findall(r'`([^`\n]+)`', s))
                       if (k in have if have else _SLUGLIKE.match(k))]
    if pin:
        info['slugs'] = list(dict.fromkeys(known(body)))
        for x in dict.fromkeys(re.sub(r'^litdb-canon:', '', x) for x in re.findall(r'`([^`\n]+)`', body)):
            if have and _SLUGLIKE.match(x) and x not in have:
                import difflib
                near = difflib.get_close_matches(x, have, 1)
                bad.append(f'P_SLUG| 서랍에 없는 논문 `{x}`' + (f' (비슷한 이름 `{near[0]}`)' if near else ''))
    seen, verdicts = set(), VERDICTS + (('읽는 중',) if draft else ())
    for head, rows in _tables(body):
        if '판정' not in head[-1]:
            continue
        for r in rows:
            info['rows'] += 1
            who = r[0][:40]
            if len(r) != len(head):
                bad.append(f'P_CELLS| {who}: 칸이 {len(r)} 개 (머리는 {len(head)} 개)')
                continue
            if draft:
                if r[0] in seen:
                    bad.append(f'P_TWICE_ID| {who}: 같은 줄이 둘이다')
                seen.add(r[0])
            v = r[-1].lstrip('*_ ')
            got = next((x for x in sorted(verdicts, key=len, reverse=True) if v.startswith(x)), None)
            if got is None:
                bad.append(f"P_VERDICT| {who}: 판정이 {' · '.join(VERDICTS)} 가운데 하나로 시작하지 않는다")
            elif got in _NEEDS_ACTION and not re.match(r'[*_ ]*[—–:-]+\s*\S.{3,}', v[len(got):]):
                bad.append(f"P_ACTION| {who}: '{got}' 뒤에 할 일이 없다 (— 무엇을 어떻게)")
            elif got not in ('근거 없음', '읽는 중') and pin and not known(' '.join(r)) and not any(b.startswith('P_SLUG') for b in bad):
                bad.append(f"P_NO_PAPER| {who}: '{got}' 인데 논문이 없다")
    if not info['rows']:
        bad = [b for b in bad if not b.startswith('P_PIN')]
        bad.append("P_EMPTY| 절이 비어 있다 — '판정' 칸이 있는 표에 우리가 고른 것마다 한 줄 (새로 고른 것이 없으면 '해당 없음 — 이유')")
    elif not draft:
        if not re.search(r'우리가 이미 본 것[*_ ]*[—–:=-]+\s*\S.{9,}', body):
            bad.append("P_OWN| '우리가 이미 본 것 — …' 이 없다 (같은 양을 전에 잰 우리 기록과 그 값 · 없으면 '찾았지만 없음 (찾은 낱말)')")
        if not re.search(r'어긋나는 논문[*_ ]*[—–:=-]+\s*\S.{9,}', body):
            bad.append("P_COUNTER| '어긋나는 논문 — …' 이 없다 (우리 선택과 안 맞는 논문 · 없으면 '찾았지만 없음 (찾은 낱말)')")
        if not re.search(r'미리 본 답[*_ ]*[—–:=-]+\s*\S.{9,}', body):
            bad.append("P_PREDICT| '미리 본 답 — …' 이 없다 (문헌으로 어림한 답을 결과 전에 적는다)")
    return bad, info


def cited_lines(text):
    """글이 대는 원문 줄 — `이름` L12, L15–L18 → [(이름, 12, 12), (이름, 15, 18)]."""
    return [(s, int(a), int(b or a)) for s, ls in re.findall(r'`([A-Za-z0-9_.-]+)`((?:,? L\d+(?:[–-]L?\d+)?)+)', text)
            for a, b in re.findall(r'L(\d+)(?:[–-]L?(\d+))?', ls)]


def quote_problems(tsv, lines_of, text=''):
    """근거 지도의 인용문 표 (첫 줄 '# 논문 가지 판 <커밋>' · slug⇥줄⇥글) 가 digest 의 그 줄에 그대로 있는가,
    그리고 지도 (text) 가 대는 줄이 빠짐없이 표에 있는가 → (문제, 본 줄 수)."""
    pin = re.search(r'^#\s*논문 가지 판\s+([0-9a-f]{7,40})\s*$', tsv, re.M)
    if not pin:
        return ["P_PIN| 인용문 표에 '# 논문 가지 판 <커밋>' 줄이 없다"], 0
    bad, n, memo, have = [], 0, {}, {}
    for k, ln in enumerate(tsv.split('\n'), 1):
        if not ln.strip() or ln.startswith('#'):
            continue
        c = ln.split('\t')
        if len(c) != 3 or not c[1].isdigit():
            bad.append(f'P_QUOTE| {k} 째 줄: 칸이 셋이 아니다 (slug · 줄 번호 · 글)')
            continue
        if c[0] not in memo:
            memo[c[0]] = lines_of(pin[1], c[0])
        L, i = memo[c[0]], int(c[1])
        have.setdefault(c[0], set()).add(i)
        n += 1
        if L is None:
            bad.append(f'P_QUOTE| {k} 째 줄: 그 판에 없는 논문 {c[0]}')
        elif not (0 < i <= len(L) and c[2] in L[i - 1]):
            at_ = [j for j, x in enumerate(L, 1) if c[2] in x][:3]
            bad.append(f'P_QUOTE| {k} 째 줄: {c[0]} L{i} 에 그 글이 없다' + (f' (있는 줄 {at_})' if at_ else ''))
    for s, a, b in dict.fromkeys(cited_lines(text)):
        if not any(a <= i <= b for i in have.get(s, ())):
            bad.append(f'P_UNQUOTED| 지도가 대는 {s} L{a}' + (f'–L{b}' if b > a else '') + ' 이 인용문 표에 없다')
    return bad, n


def _selftest():
    ok = True
    print('litdb_sync selftest')
    idx = sync(verbose=False)
    o1 = idx['n_slugs'] > 50 and idx['n_files'] >= idx['n_slugs']
    ok &= o1
    print(f'  (1) 스캔: 슬러그 {idx["n_slugs"]} · 파일 {idx["n_files"]}  {"OK" if o1 else "FAIL"}')
    # (2) 흩어진 서랍이 실제로 합쳐졌나 — worknotes 전용 카드가 잡혀야 함
    wn = [e for e in idx['entries'] if e['drawer'] == 'worknotes']
    o2 = len(wn) > 0
    ok &= o2
    print(f'  (2) 작업브랜치 digest 흡수: {len(wn)}장  {"OK" if o2 else "FAIL"}')
    # (3) 이번 오진의 원인이던 이용민 DT 논문이 검색되나
    hits = search('digital twin', idx=idx, limit=50)
    yml = [h for h in hits if 'park2020' in h['slug'] or 'lim2025' in h['slug']
           or 'kim2024_digital' in h['slug'] or 'song2025' in h['slug']]
    o3 = len(yml) >= 3
    ok &= o3
    print(f'  (3) 이용민 DT 계보 검색: {len(yml)}편 '
          f'({", ".join(h["slug"][:28] for h in yml[:4])})  {"OK" if o3 else "FAIL"}')
    # (4) 카드 본문 로드 + 대표 선택 규칙(정본 우선)
    dupes = [e for e in idx['entries'] if e['also_in']]
    o4 = True
    if dupes:
        r = dupes[0]
        o4 = r['rank'] <= min(_d['rank'] for _d in DRAWERS if _d['name']
                              in [a['drawer'] for a in r['also_in']] + [r['drawer']])
    c = get_card(idx['entries'][0]['slug'], idx=idx)
    o4 &= bool(c and c.get('body'))
    ok &= o4
    print(f'  (4) 대표선택(정본 우선) + 본문 로드: {"OK" if o4 else "FAIL"}')
    # (5) 검색 정확도 — AND 조건, 없는 토큰이면 0건
    o5 = len(search('zzzznotarealtoken', idx=idx)) == 0 and len(search('LPSCl', idx=idx)) > 0
    ok &= o5
    print(f'  (5) 검색 AND/공집합 규약: {"OK" if o5 else "FAIL"}')
    # (6) 읽기 판 — 장 서문 · 카드 · 수치 · 원문 줄이 서로 이어지는가 (수치 표의 인용문이 digest 의 그 줄에 있다)
    ch = [ln for ln in reader('README.md').split('\n') if re.match(r'\| `dem-[a-z]+` \|', ln)]
    slug = 'bazzoun2026_dem_fem_rnm_ionic'
    n, rows = values('ionic_conductivity', of='^' + slug + '$')
    L = digest_lines(_ref(CANON), slug) or []
    hit = sum(1 for r in rows if r['status'] == 'verified' and int(r['line']) <= len(L) and r['quote'][:30].strip() in L[int(r['line']) - 1])
    o6 = len(ch) >= 5 and '장 서문' in chapter('dem-mpm') and slug in (reader(f'cards/{slug}.md') or '') and n > 10 and hit > 10
    ok &= o6
    print(f'  (6) 읽기 판: DEM 장 {len(ch)} · 수치 {n} 줄 · 원문 줄과 맞는 인용 {hit}  {"OK" if o6 else "FAIL"}')
    # (7) '근거 논문' 절 — 실제 서랍으로 (꼴의 반례는 check_method_discipline 의 P-1–P-25)
    sha = _git('rev-parse', _ref(CANON)).strip()
    doc = (f'## 근거 논문\n논문 가지 판 `{sha}`\n| 고른 것 | 문헌 | 판정 |\n|---|---|---|\n| 압력 | `{slug}` L18 | 맞음 |\n우리가 이미 본 것 — 찾았지만 없음 (ionic)\n어긋나는 논문 — 찾았지만 없음 (ionic)\n미리 본 답 — 0.1 mS/cm 앞뒤\n')
    o7 = basis_problems(doc, slugs_at)[0] == [] and any('P_SLUG' in x for x in basis_problems(doc.replace('rnm_ionic', 'rnm_ionik'), slugs_at)[0]) \
        and slugs_at('0' * 40) is None
    ok &= o7
    print(f'  (7) 근거 논문 절 · 실제 서랍 {len(slugs_at(sha) or ())} 편: {"OK" if o7 else "FAIL"}')
    print('LITDB-SYNC SELFTEST', 'PASS' if ok else 'FAIL')
    return ok


def main():
    ap = argparse.ArgumentParser(description='litdb 통합 인덱서 (전 브랜치, 체크아웃 불필요)')
    ap.add_argument('--sync', action='store_true', help='전 브랜치 스캔 → 캐시/인덱스 갱신')
    ap.add_argument('--search', default='', help='전문 검색 (토큰 AND)')
    ap.add_argument('--show', default='', help='슬러그로 카드 본문 출력')
    ap.add_argument('--drawer', default='', help='--show 시 특정 서랍 판본 선택')
    ap.add_argument('--limit', type=int, default=None, help='몇 건까지 (검색 15 · 수치 80)')
    ap.add_argument('--stats', action='store_true')
    ap.add_argument('--json', action='store_true', help='검색 결과를 JSON 으로')
    ap.add_argument('--fetch', action='store_true', help='두 논문 가지 (정본 서랍 · 읽기 판) 새로 받기')
    ap.add_argument('--chapters', action='store_true', help='읽기 판의 장 목록')
    ap.add_argument('--chapter', default='', metavar='ID', help='장 서문')
    ap.add_argument('--card', default='', metavar='SLUG', help='읽기 카드')
    ap.add_argument('--values', default='', metavar='정규식', help='뽑아 둔 수치 (물성 분류 · 이름)')
    ap.add_argument('--of', default='', metavar='정규식', help='--values: 논문')
    ap.add_argument('--in', dest='system', default='', metavar='정규식', help='--values: 계 (물질)')
    ap.add_argument('--track', default='', metavar='dem|dft|bms', help='--values: 축')
    ap.add_argument('--line', nargs=2, metavar=('SLUG', 'N[-M]'), help='digest 원문의 줄')
    ap.add_argument('--pin', action='store_true', help="'근거 논문' 절에 적을 서랍 판")
    ap.add_argument('--basis', default='', metavar='문서.md', help="그 문서의 '근거 논문' 절 검사")
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if _selftest() else 1)
    if a.fetch:
        fetch()
        if not (a.pin or a.chapters or a.chapter or a.card or a.values or a.line):
            a.pin = True
    if a.pin:
        ref = _ref(CANON)
        sha = _git('rev-parse', '--short=9', ref).strip()
        print(f"논문 가지 판 `{sha}`   (정본 서랍 {len(slugs_at(sha) or ())} 편 · {_git('log', '-1', '--format=%cd', '--date=iso', ref).strip()[:16]})")
        print('읽기 판 ' + ((_git('log', '-1', '--format=%s', _ref(READER)) or '').strip() if _ref(READER) else f'없음 — git fetch origin {READER}'))
        return
    if a.chapters:
        print('\n'.join(ln for ln in reader('README.md').split('\n') if re.match(r'\| `[a-z0-9-]+` \|', ln)))
        return
    if a.chapter:
        print(chapter(a.chapter))
        return
    if a.card:
        t = reader(f'cards/{a.card}.md')
        if t is None:
            print(f'읽기 카드 없음: {a.card}  (--values . --of 이름 · --search 로 이름 확인)'); sys.exit(1)
        print(t)
        return
    if a.values:
        n, rows = values(a.values, a.of, a.system, a.track, a.limit or 80)
        for r in rows:
            print(' | '.join((r['slug'], r['property'][:40], r['system'][:44], f"{r['value_text'][:24]} {r['unit'][:12]}".strip(),
                              r['conditions'][:70], r['basis'], 'L' + r['line'], re.sub(r'\s+', ' ', r['quote'])[:110])))
        print(f'{n} 줄' + (f' (앞 {len(rows)} 줄만 — --limit)' if n > len(rows) else '') + ' · 결정에 쓰는 숫자는 --line 으로 원문 확인')
        return
    if a.line:
        L = digest_lines(_ref(CANON), a.line[0])
        if L is None:
            print(f'정본 서랍에 없음: {a.line[0]}'); sys.exit(1)
        i, j = (int(x) for x in (a.line[1].split('-') + a.line[1].split('-'))[:2])
        for k in range(max(1, i), min(j, len(L)) + 1):
            print(f'L{k}| {L[k - 1]}')
        return
    if a.basis:
        t = open(a.basis, encoding='utf-8').read()
        bad, info = basis_problems(t, slugs_at, draft=os.path.abspath(a.basis) == os.path.join(REPO, 'docs', 'design_basis.md'))
        print('\n'.join('✗ ' + x for x in bad) or f"✓ 근거 논문 — {info['exempt'] and '해당 없음: ' + info['exempt'] or str(info['rows']) + ' 줄 · 논문 ' + str(len(info['slugs'])) + ' 편'}")
        if info['unseen']:
            print(f"⚠ 판 {info['pin']} 이 이 저장소에 없어 논문 이름은 확인하지 못했다 — python3 scripts/litdb_sync.py --fetch")
        sys.exit(1 if bad else 0)
    if a.sync:
        print('litdb 전 브랜치 스캔 (체크아웃 없음 — git plumbing):')
        sync()
        return
    if a.stats:
        stats(); return
    if a.search:
        res = search(a.search, limit=a.limit or 15)
        if a.json:
            print(json.dumps(res, ensure_ascii=False, indent=1)); return
        print(f'"{a.search}" → {len(res)}건\n')
        for r in res:
            extra = ''.join(f" +{x['drawer']}" for x in r['also_in'])
            print(f"● [{r['drawer']}{extra}] {r['slug']}  ({r['lines']}줄, score {r['score']})")
            print(f"  {r['title'][:110]}")
            print(f"  … {r['snippet'][:200]}\n")
        return
    if a.show:
        c = get_card(a.show, drawer=a.drawer or None)
        if not c:
            print(f'없음: {a.show}  (--search 로 슬러그 확인)'); sys.exit(1)
        print(f"# 서랍 {c['drawer']} · 브랜치 {c['branch']} · {c['path']}\n")
        print(c['body'])
        return
    ap.print_help()


if __name__ == '__main__':
    main()
