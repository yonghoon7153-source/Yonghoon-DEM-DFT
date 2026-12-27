#!/usr/bin/env python3
"""basis.py — litdb 로 먼저 생각한다: 문헌 찾기 · 근거 지도 · 새 계산 카드의 '근거 논문' 칸.

사용자 2026-12-24 (CLAUDE.md 첫 절 · 스킬 .claude/skills/litdb-first/SKILL.md). DEM 세션과 같은 꼴이다 — 절 이름 '근거 논문' · 판정 다섯 · '미리 본 답' · '논문 가지 판'.
순서 = litdb → 설계 → 등록 → 계산 → 문헌과 견줌 → 근거 지도 고침 → 반박 창.

찾기 (lit-reader 가지 = 문헌 DB 의 글자판 · 밤마다 새로 올라온다. 체크아웃하지 않고 git 에서 바로 읽는다):
  python3 tools/litdb/basis.py find --prop '밴드갭|띠틈' --sys 'Li2S|Li₂S' [--track dft|dem|bms|zn] [--slug RE] [--cond RE] [--unit RE] [--basis stated] [--n 40] [--quote] [--file CSV]
  python3 tools/litdb/basis.py find --card '폴라론'            # 읽기 카드 · 장 서문을 낱말로
  python3 tools/litdb/basis.py find --missing '10.1103|폴라론'  # 우리 논문들이 여러 번 인용하는데 라이브러리에 없는 논문
  python3 tools/litdb/basis.py show <slug | 장 id>              # 카드 (또는 장 서문) 한 편
쓰기 · 검사:
  python3 tools/litdb/basis.py draft gap.fixed_nscf md.replicas  # 지도의 줄을 카드 칸 꼴로 옮겨 준다 ('우리가 이미 본 것' · '어긋나는 논문' · '미리 본 답' 은 비워 둔다 — 결과 전에 직접 적는다)
  python3 tools/litdb/basis.py check [파일 …]                   # 자리 · 지도 · 표 · 새 카드 · 새 반박 요청서 (걸리면 종료 1 · kb_wiki.py lint 가 같이 부른다)
  python3 tools/litdb/basis.py table --write                    # 근거 지도 db/governance/method_basis.json → 사람이 읽는 표
  python3 tools/litdb/basis.py --hook                           # PostToolUse 훅 (stdin = 훅 JSON) — 새 카드 · 요청서를 쓰는 순간 알린다
  python3 tools/litdb/basis.py --selftest

새 카드 (db/properties 의 *card* · *estimand* · *prereg* · 이름의 날짜가 2026-12-25 부터 · 날짜가 없으면 새 카드로 본다) 의 칸:
  "근거_논문": {"논문_가지_판": "<커밋>",
               "우리가_이미_본_것": "`<우리 기록의 경로>` — 같은 양을 전에 재서 얼마였나 (문헌보다 먼저 찾는다)",
               "표": [{"고른_것": "…", "값": "…", "문헌": "값 · 조건", "논문": ["<slug>"], "판정": "다름", "할_일": "…"}],
               "어긋나는_논문": "`<slug>` — 우리 선택과 무엇이 안 맞나",
               "미리_본_답": "문헌으로 어림한 답 (결과 전에)"}
  앞의 두 줄 (우리가_이미_본_것 · 어긋나는_논문) 은 없으면 "찾았지만 없음 — 찾은 낱말: …" 이라고 적는다. 표에 '다름' · '문헌끼리 갈림' 이 있으면 어긋나는 논문은 '없음' 일 수 없다.
  새로 고른 것이 없으면 {"해당_없음": "이유"}. 줄마다 더 적어도 되는 것: "지도": "<지도의 이름>" · "인용": [{"slug", "줄", "글"}] (글자까지 견준다).
  판정 = 맞음 · 범위 안 · 다름 · 문헌끼리 갈림 · 근거 없음 (뒤의 셋은 '할_일' 이 있어야 한다).

⛔ 이 도구가 못 하는 것
  · 인용한 글이 digest 에 **있는지**만 본다. 그 글이 우리 선택을 정말 받쳐 주는지 · 빠진 반대 논문이 있는지는 사람과 반박 창이 본다.
  · '우리가_이미_본_것' 은 적은 경로가 있는지만 본다 — 그 기록이 정말 같은 양인지 · 빠뜨린 기록이 있는지는 못 본다.
  · digest 가 논문을 옳게 옮겼는지는 못 본다 — 결정에 쓰는 숫자는 그림 · 원문까지 본다.
  · 카드 없이 돌린 계산은 못 잡는다. Bash 로 쓴 파일은 훅이 못 보고 lint 때 걸린다.
  · 찾기가 0 건이면 '이 낱말로는 없다' 일 뿐이다. 물성 이름이 논문마다 달라 (이름만 7 만 가지) 낱말을 바꿔 두세 번 찾는다.
"""
import argparse
import csv
import datetime
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEDGER = 'db/governance/method_basis.json'
TABLE = 'kb/methodology/method_literature_basis.md'
REF = 'refs/remotes/origin/lit-reader'
FETCH = 'git fetch --depth 1 origin +lit-reader:refs/remotes/origin/lit-reader'     # + 가 있어야 한다 — 밤마다 통째로 덮이는 가지라 없으면 옛 판이 조용히 남는다
BASELINE = 'litdb/our_dft_baseline.md'                        # 우리 계산값의 판정 칸 — 말은 지도와 같아야 한다
SKILL = '.claude/skills/litdb-first/SKILL.md'
SINCE = '2026-12-25'                 # 이 날짜부터의 카드 · 요청서에 건다 (봉인된 옛 카드는 소급하지 않는다)
KINDS = ('방법', '문턱', '값', '해석')
NONE = '근거 없음'
NEEDS = ('다름', '문헌끼리 갈림', NONE)            # 이 셋은 할 일을 적는다
VERDICTS = ('맞음', '범위 안') + NEEDS             # DEM 세션과 같은 다섯 (이름을 바꾸지 않는다)
HOW = ('잰 값', '계산한 값', '쓴 선례', '권고', '서술')   # 그 논문의 숫자가 무엇인가 — '그 값을 쓴 선례' 는 '잰 값' 이 아니다
PIN_RE = re.compile(r'[0-9a-f]{7,40}')
OWN, COUNTER = '우리가_이미_본_것', '어긋나는_논문'       # 의무 줄 둘 — DEM 세션과 같은 이름 (글로 쓸 때는 밑줄 대신 띄어쓴다 · 1저자 12-24 · 12-27 부터 검사)
LOOKED_RE = re.compile(r'\W*찾았지만 없음\W+찾은 (?:낱말|말)\W*(\w.*)', re.S)
EXEMPT_RE = re.compile(r'해당 없음\s*[—–:=-]+\s*\S.{9,}')
BASIS_KO = {'stated': '본문', 'figure_read': '그림에서 읽음 ≈', 'digitized': '그림 수치화 ≈', 'derived_by_digest': 'digest 계산', 'cited_from_other': '재인용', 'unknown': '근거 표시 없음'}
CARD_RE = re.compile(r'(?:^|/)db/properties/[^/]*(?:card|estimand|prereg)[^/]*\.json$')
CARD_SKIP = re.compile(r'addendum|amend')                     # 덧붙임 · 개정은 본 카드의 칸을 따른다
REQ_RE = re.compile(r'(?:^|/)kb/reviews/[^/]*_(?:prompt|request)_[^/]*\.md$')
DATE_RE = re.compile(r'(20\d\d)_(\d\d)_(\d\d)')
csv.field_size_limit(10 ** 8)


def norm(s):
    """인용 대조용 — 굵게 · 코드 표시와 겹친 빈칸을 지운다."""
    return re.sub(r'\s+', ' ', re.sub(r'[*`]', '', str(s))).strip()


# ---------------------------------------------------------------- lit-reader 가지 읽기
class NoReader(Exception):
    pass


def git(root, *a, text=True):
    p = subprocess.run(['git', '-C', str(root)] + list(a), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode:
        raise NoReader(p.stderr.decode('utf-8', 'replace').strip()[:200])
    return p.stdout.decode('utf-8-sig', 'replace') if text else p.stdout


def reader_date(root):
    try:
        return git(root, 'log', '-1', '--format=%cI', REF).strip()
    except NoReader:
        raise NoReader(f'lit-reader 가지가 없다 (0 건이 아니라 못 읽은 것이다) — 먼저: {FETCH}')


def banner(root, today=None):
    d = reader_date(root)
    age = ((today or datetime.date.today()) - datetime.date.fromisoformat(d[:10])).days
    print(f"# lit-reader {d[:16].replace('T', ' ')} 판" + (f' · {age} 일 전 것 — 새로 받기: {FETCH}' if age > 2 else ''), file=sys.stderr)


def value_rows(root, slug=None, path=None):
    """수치 줄 (dict) 들. path = 문헌 도구가 내려받게 해 준 CSV · 아니면 가지의 values/*.csv 전부 (또는 slug 하나)."""
    if path:
        with open(path, encoding='utf-8-sig', newline='') as fh:
            yield from csv.DictReader(fh)
        return
    import tarfile
    reader_date(root)
    tf = tarfile.open(fileobj=io.BytesIO(git(root, 'archive', REF, f'values/{slug}.csv' if slug else 'values', text=False)))
    for m in tf:
        if m.isfile() and m.name.endswith('.csv'):
            yield from csv.DictReader(io.StringIO(tf.extractfile(m).read().decode('utf-8-sig'), newline=''))


def find_values(rows, pats, n, quote=False, out=print):
    col = {'prop': ('property', 'property_class'), 'sys': ('system',), 'track': ('track',), 'chapter': ('chapter',), 'slug': ('slug',), 'unit': ('unit',),
           'cond': ('conditions',), 'basis': ('basis',)}
    pats, k, slugs = {q: re.compile(p, re.I) for q, p in pats.items() if p}, 0, set()
    for r in rows:
        if all(any(p.search(r.get(c) or '') for c in col[q]) for q, p in pats.items()):
            k += 1
            slugs.add(r['slug'])
            if k <= n:
                out(f"{r['slug']} L{r['line']} · {r['property'][:60]} · {r['system'][:50]} · {r['value_text'][:40]} {r['unit']} · {r['conditions'][:110] or '조건 안 적힘'} · "
                    f"{BASIS_KO.get(r['basis'], r['basis'])}" + (f"\n    «{r['quote'][:200]}»" if quote else ''))
    out(f'— {k} 건 · {len(slugs)} 편' + (f' (앞 {n} 건만 보였다 · --n)' if k > n else '') + ('' if k else ' · 이 낱말로는 없다. 물성 이름을 바꿔 다시 찾는다'))
    return k


def find_cards(root, pat, n, out=print):
    reader_date(root)
    one = {r['slug']: r for r in csv.DictReader(io.StringIO(git(root, 'show', f'{REF}:papers.csv'), newline=''))}
    p = subprocess.run(['git', '-C', str(root), 'grep', '-c', '-i', '-E', pat, REF, '--', 'cards', 'chapters'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode not in (0, 1):
        raise NoReader(p.stderr.decode('utf-8', 'replace')[:200])
    hits = sorted((ln[len(REF) + 1:].rsplit(':', 1) for ln in p.stdout.decode('utf-8').splitlines()), key=lambda x: -int(x[1]))
    for f, c in hits[:n]:
        s = Path(f).stem
        out(f"{f} · {c} 번 · {(one.get(s) or {}).get('chapter_id', '')} · {(one.get(s) or {}).get('one_liner', '')[:160]}")
    out(f'— {len(hits)} 편' + (f' (앞 {n} 편만 · --n)' if len(hits) > n else ''))
    return len(hits)


# ---------------------------------------------------------------- 근거 한 줄의 검사
def check_ref(root, slug, quote, line=None):
    """→ (오류 목록, 경고 목록). 인용 글이 digest 에 글자 그대로 있어야 한다. 줄 번호는 digest 가 고쳐지면 밀리므로 경고만."""
    p = Path(root) / 'litdb' / 'papers' / f'{slug}.md'
    if not slug or not re.fullmatch(r'[A-Za-z0-9_\-]+', str(slug)) or not p.is_file():
        return [f"digest 가 없다 — litdb/papers/{slug}.md"], []
    q = norm(quote or '')
    if len(q) < 12:
        return [f'{slug}: 인용 글이 없거나 너무 짧다 (digest 글 그대로 12 자 이상)'], []
    hit = [i for i, t in enumerate(p.read_text(encoding='utf-8').splitlines(), 1) if q in norm(t)]
    if not hit:
        return [f'{slug}: 인용 글이 digest 에 없다 «{q[:50]}…» — 그 줄을 다시 읽고 옮긴다'], []
    if line not in (None, '') and int(re.sub(r'\D.*', '', str(line).lstrip('L')) or 0) not in hit:
        return [], [f'{slug}: 인용한 줄이 L{line} 에서 L{hit[0]} 로 옮겨 갔다']
    return [], []


def check_ledger(root, doc=None):
    """근거 지도 → (오류, 경고, 항목 이름들)."""
    err, warn, ids = [], [], {}
    if doc is None:
        p = Path(root) / LEDGER
        if not p.is_file():
            return [f'{LEDGER} 이 없다'], [], {}
        doc = json.loads(p.read_text(encoding='utf-8'))
    if not PIN_RE.fullmatch(str(doc.get('논문_가지_판') or '')):
        err.append(f"{LEDGER}: '논문_가지_판' (어느 커밋의 litdb/papers 를 봤나) 이 없다")
    for it in doc.get('items') or []:
        i = str(it.get('id') or '')
        e = []
        if not re.fullmatch(r'[a-z0-9_]+(\.[a-z0-9_]+)+', i):
            e.append("id 는 'gap.fixed_nscf' 꼴이어야 한다")
        if i in ids:
            e.append('id 가 두 번이다')
        ids[i] = it
        for k in ('track', 'what', 'ours', 'range'):
            if not str(it.get(k) or '').strip():
                e.append(f'{k} 가 비었다')
        if it.get('kind') not in KINDS:
            e.append(f"kind '{it.get('kind')}' ∉ {'/'.join(KINDS)}")
        if it.get('verdict') not in VERDICTS:
            e.append(f"verdict '{it.get('verdict')}' ∉ {'/'.join(VERDICTS)}")
        where = it.get('where') or []
        if not where:
            e.append('where (우리 파일) 가 비었다')
        for w in where:
            if not (Path(root) / re.split(r'[\s:#(]', str(w))[0]).exists():
                e.append(f"where 파일이 없다 '{w}'")
        refs = it.get('refs') or []
        if it.get('verdict') == NONE:
            if refs:
                e.append("'근거 없음' 인데 refs 가 있다")
            if not str(it.get('searched') or '').strip():
                e.append("'근거 없음' 이면 무엇으로 찾았는지 (searched) 적는다")
        elif not refs:
            e.append(f"근거 논문이 비었다 — 없으면 verdict 를 '{NONE}' 으로 적는다")
        n = len({r.get('slug') for r in refs})
        if it.get('verdict') in NEEDS and not has_todo(it.get('action')):
            e.append(f"'{it.get('verdict')}' 에 할 일 (action) 이 없다")
        if it.get('verdict') == '문헌끼리 갈림' and n < 2:
            e.append("'문헌끼리 갈림' 인데 논문이 둘이 안 된다")
        for r in refs:
            a, b = check_ref(root, r.get('slug'), r.get('quote'), r.get('line'))
            if not str(r.get('lit') or '').strip():
                a.append(f"{r.get('slug')}: lit (그 논문의 값 · 방법과 조건) 이 비었다")
            if r.get('how') not in HOW:
                a.append(f"{r.get('slug')}: how '{r.get('how')}' ∉ {'/'.join(HOW)}")
            e += a
            warn += [f'{LEDGER} {i}: {x}' for x in b]
        err += [f'{LEDGER} {i or "(이름 없음)"}: {x}' for x in e]
    if not ids:
        err.append(f'{LEDGER} 에 항목이 없다')
    return err, warn, ids


def has_todo(s):
    return len(re.sub(r'[\W_]', '', str(s or ''))) >= 4


def has_paper(root, slug, pin=None):
    """True · False · None (지금 서랍에 없고 적어 둔 판도 이 사본에 없어 못 본다). 이름은 나중에 바뀔 수 있어 적어 둔 판에서도 찾는다."""
    if not re.fullmatch(r'[A-Za-z0-9_\-]+', str(slug or '')):
        return False
    f = f'litdb/papers/{slug}.md'
    if (Path(root) / f).is_file():
        return True
    if not PIN_RE.fullmatch(str(pin or '')):
        return False
    see = lambda x: subprocess.run(['git', '-C', str(root), 'cat-file', '-e', x], stdout=subprocess.PIPE, stderr=subprocess.PIPE).returncode == 0
    return see(f'{pin}:{f}') or (False if see(pin + '^{commit}') else None)


def two_lines(root, get, pin=None, conflict=False):
    """의무 줄 둘 → [(걸린 것, 두 주 지난 카드면 봐줘도 되나)]. get(이름) = 적힌 글 · conflict = 표에 '다름' · '문헌끼리 갈림' 이 있다."""
    out = []
    for name, what in ((OWN, '같은 양을 전에 잰 우리 기록의 경로와 그 값'), (COUNTER, '우리 선택과 안 맞는 논문의 이름과 무엇이 안 맞나')):
        t = get(name)
        t = ' / '.join(map(str, t)) if isinstance(t, list) else str(t or '')
        ticks, m = re.findall(r'`([^`\n]+)`', t), LOOKED_RE.match(t)
        if len(re.sub(r'[\W_]', '', t)) < 8:
            out.append((f"'{name}' 이 없다 — {what} (없으면 '찾았지만 없음 — 찾은 낱말: …')", False))
        elif re.match(r'\W*(?:찾았지만\s*)?없[음다]', t):
            if not m or len(re.sub(r'[\W_]', '', m.group(1))) < 2:
                out.append((f"'{name}' 이 없다고만 적었다 — 무슨 낱말로 찾았는지 적는다 ('찾았지만 없음 — 찾은 낱말: …')", False))
            elif name == COUNTER and conflict:
                out.append((f"표에 '다름' 이나 '문헌끼리 갈림' 이 있는데 '{name}' 이 없음이다", False))
        elif name == OWN:
            led = Path(root) / 'db/governance/decisions.json'
            ours = [x for x in ticks + re.findall(r'[\w.\-]+(?:/[\w.\-]+)+', t) if '..' not in x and not x.startswith(('/', 'litdb/papers', 'litdb/figures')) and '/' in x and (Path(root) / x).exists()]
            ids = [x for x in re.findall(r'D-20\d\d-[\w\-]+', t) if led.is_file() and f'"{x}"' in led.read_text(encoding='utf-8')]
            if not ours and not ids:
                out.append((f"'{name}' 에 있는 우리 기록이 없다 — 저장소 안의 경로나 결정 번호를 적는다", True))
        else:
            bad = [x for x in ticks if re.fullmatch(r'[A-Za-z0-9_\-]*(?:19|20)\d\d[A-Za-z0-9_\-]*', x) and has_paper(root, x, pin) is not True]
            if bad:
                out.append((f"'{name}' 에 서랍에 없는 논문 `{bad[0]}`", True))
            elif not any(has_paper(root, x, pin) for x in set(ticks + re.findall(r'[A-Za-z0-9_\-]{6,}', t))):
                out.append((f"'{name}' 에 논문 이름이 없다 — 서랍의 이름을 백틱으로 적는다", False))
    return out


def day_of(rel, doc=None):
    m = DATE_RE.search(Path(rel).name)
    return '-'.join(m.groups()) if m else str((doc or {}).get('date') or '')[:10]


def check_card(root, rel, ids, doc=None, today=None):
    """새 계산 카드의 근거_논문 칸 → (오류, 경고). 옛 카드 · 덧붙임 · 개정이면 빈 목록."""
    rel = str(rel).replace('\\', '/')
    if not CARD_RE.search('/' + rel) or CARD_SKIP.search(Path(rel).name):
        return [], []
    try:
        doc = doc if doc is not None else json.loads((Path(root) / rel).read_text(encoding='utf-8'))
    except ValueError as x:
        return [f'{rel}: JSON 이 깨졌다 ({x})'], []
    if not isinstance(doc, dict) or (day_of(rel, doc) or SINCE) < SINCE:
        return [], []
    if '근거_논문' not in doc:
        return [f"{rel}: '근거_논문' 칸이 없다 — 이 계산이 고른 값 · 방법 · 문턱마다 litdb 근거를 한 줄씩 적는다 (꼴 = {SKILL})"], []
    v, err, warn = doc['근거_논문'], [], []
    rows = v.get('표') if isinstance(v, dict) else None
    if isinstance(v, dict) and '해당_없음' in v:
        if len(re.sub(r'\s', '', str(v['해당_없음'] or ''))) < 8:
            err.append(f"{rel}: '해당_없음' 에 이유가 없다")
        if rows:
            err.append(f"{rel}: '해당_없음' 과 표를 같이 적었다")
        return err, warn
    if not isinstance(rows, list) or not rows:
        return [f"{rel}: '근거_논문' 이 비었다 — '표' 에 우리가 고른 것마다 한 줄 (새로 고른 것이 없으면 {{\"해당_없음\": \"이유\"}})"], []
    pin = str(v.get('논문_가지_판') or '')
    if not PIN_RE.fullmatch(pin):
        err.append(f"{rel}: '논문_가지_판' (어느 커밋의 litdb/papers 를 봤나) 이 없다")
    if len(re.sub(r'\s', '', str(v.get('미리_본_답') or ''))) < 8:
        err.append(f"{rel}: '미리_본_답' 이 없다 — 문헌으로 어림한 답을 결과 전에 적는다")
    day = day_of(rel, doc)
    old = re.fullmatch(r'\d{4}-\d\d-\d\d', day) and ((today or datetime.date.today()) - datetime.date.fromisoformat(day)).days > 14
    for x, soft in two_lines(root, v.get, pin, any(isinstance(r, dict) and r.get('판정') in NEEDS[:2] for r in rows)):
        (warn if soft and old else err).append(f'{rel}: {x}')
    for k, r in enumerate(rows, 1):
        at = f'{rel} 근거_논문 표[{k}]'
        if not isinstance(r, dict):
            err.append(f'{at}: 줄이 객체가 아니다')
            continue
        miss = [q for q in ('고른_것', '값', '문헌') if not str(r.get(q) or '').strip()]
        if miss:
            err.append(f"{at}: {' · '.join(miss)} 이 비었다")
        if r.get('판정') not in VERDICTS:
            err.append(f"{at}: 판정 '{r.get('판정')}' 이 {' · '.join(VERDICTS)} 가운데 하나가 아니다")
        elif r['판정'] in NEEDS and not has_todo(r.get('할_일')):
            err.append(f"{at}: '{r['판정']}' 에 할_일 이 없다")
        papers = r.get('논문') if isinstance(r.get('논문'), list) else [r['논문']] if r.get('논문') else []
        if not papers and r.get('판정') != NONE:
            err.append(f"{at}: '{r.get('판정')}' 인데 논문이 없다")
        for x in papers:
            h = has_paper(root, x, pin)
            if h is None and old:                    # 봉인된 뒤 이름이 바뀐 논문일 수 있다 — 두 주 지난 카드는 경고만
                warn.append(f'{at}: `{x}` — 지금 서랍에 없고, 적어 둔 판 {pin} 도 이 사본에 없어 이름을 못 봤다')
            elif not h:
                err.append(f'{at}: 서랍에 없는 논문 `{x}`' + (f' (적어 둔 판 {pin} 도 이 사본에 없다)' if h is None else ''))
        if r.get('지도') and r['지도'] not in ids:
            err.append(f"{at}: 근거 지도에 없는 이름 '{r['지도']}'")
        for q in r.get('인용') or []:
            a, b = check_ref(root, q.get('slug'), q.get('글'), q.get('줄')) if isinstance(q, dict) else (['인용이 객체가 아니다'], [])
            err += [f'{at}: {x}' for x in a]
            warn += [f'{at}: {x}' for x in b]
    return err, warn


def check_request(root, rel, text=None):
    """새 반박 요청서 — '근거 논문' 절이 있거나, 절이 있는 문서를 가리키는 줄 (근거 논문 = `경로`) 이 있어야 한다."""
    rel = str(rel).replace('\\', '/')
    if not REQ_RE.search('/' + rel) or (day_of(rel) or SINCE) < SINCE:
        return [], []
    t = text if text is not None else (Path(root) / rel).read_text(encoding='utf-8')
    body = [m.group(1) for m in re.finditer(r'^#{2,6}[ \t]+(?:[§\d.\-–]+\s*)*근거 논문\b[^\n]*\n(.*?)(?=^#{1,6} |\Z)', t, re.M | re.S)]
    body += re.findall(r'^\W*근거 논문\s*=\s*(`[^`\n]+`)', t, re.M)
    if not body:
        return [f"{rel}: '근거 논문' 절이 없다 — 리뷰받기 전에 litdb 로 먼저 생각한다 (절이 있는 카드면 한 줄 `근거 논문 = ` 뒤에 백틱으로 경로)"], []

    def by_doc(b):
        """절이 있는 문서 (카드) 를 가리키거나 이유 있는 해당 없음 — 의무 줄 둘은 그 카드에 있다."""
        ref = [Path(root) / x for x in re.findall(r'`([^`\n]+)`', b) if '/' in x and '..' not in x]
        return bool(EXEMPT_RE.search(b)) or any(f.is_file() and re.search('근거[_ ]논문', f.read_text(encoding='utf-8', errors='replace')) for f in ref)
    own = [b for b in body if NONE in b or any(has_paper(root, x) for x in re.findall(r'`([^`\n]+)`', b))]
    if any(by_doc(b) for b in body):
        return [], []
    if not own:
        return [f"{rel}: '근거 논문' 절에 서랍에 있는 논문 이름도, 절이 있는 문서도 없다 — `slug` 로 적거나 '{NONE}' · '해당 없음 — 이유' 로 적는다"], []

    def said(name):
        m = re.search(name.replace('_', '[ _]') + r'[*_ ]*[—–:=-]+[ \t]*([^\n]+)', '\n'.join(own))
        return m.group(1) if m else ''
    return [f"{rel}: '근거 논문' 절의 {x}" for x, _ in two_lines(root, said, conflict=bool(re.search(r'(?<!\w)(?:다름|문헌끼리 갈림)(?!\w)', '\n'.join(own))))], []


def check_place(root):
    """원칙이 조용히 사라지지 않았나 — CLAUDE.md 첫 절 · 스킬 · 저장 훅."""
    rd = lambda f: (Path(root) / f).read_text(encoding='utf-8') if (Path(root) / f).is_file() else ''
    first = re.search(r'^## (.*?)$(.*?)(?=^## |\Z)', rd('CLAUDE.md'), re.M | re.S)
    err = [] if first and 'litdb' in first.group(1) and 'litdb-first' in first.group(2) else ["CLAUDE.md 첫 절이 'litdb 로 먼저 생각한다' (스킬 litdb-first) 가 아니다"]
    if 'name: litdb-first' not in rd(SKILL):
        err.append(f'{SKILL} 이 없다')
    if 'litdb/basis.py' not in rd('.claude/settings.json'):
        err.append('.claude/settings.json 에 저장 훅 (tools/litdb/basis.py --hook) 이 없다')
    return err


def check_baseline(root, ids):
    """기준값 표의 판정 칸 ('<판정> … `value.x`') 이 지도의 판정과 같은가 · 지도의 value.* 가 빠짐없이 표에 있는가."""
    p = Path(root) / BASELINE
    t = p.read_text(encoding='utf-8') if p.is_file() else ''
    want = {i: it for i, it in ids.items() if i.startswith('value.')}
    got = {}
    for ln in t.splitlines():
        if ln.startswith('|'):
            cell = ln.rstrip().rstrip('|').rsplit('|', 1)[-1]
            for seg, i in re.findall(r'(.*?)`(value\.[a-z0-9_]+)`', cell):
                got[i] = seg.strip(' ·')
    err = [f"{BASELINE}: `{i}` 의 판정이 지도와 다르다 (표 '{got[i][:20]}' · 지도 '{it.get('verdict')}')" for i, it in want.items() if i in got and not got[i].startswith(str(it.get('verdict')))]
    return err + [f"{BASELINE}: 판정 칸에 `{i}` 가 없다" for i in want if i not in got] + [f"{BASELINE}: 지도에 없는 이름 `{i}`" for i in got if i not in want]


def draft(root, names):
    """지도의 줄 → 카드의 "근거_논문" 칸 꼴. 직접 적을 셋 (우리가 이미 본 것 · 어긋나는 논문 · 미리 본 답) 은 비워 둔다."""
    ids = check_ledger(root)[2]
    lost = [n for n in names if n not in ids]
    if lost or not names:
        return None, f"근거 지도에 없는 이름: {' · '.join(lost) or '(없음)'} — 이름은 {TABLE}"
    try:
        pin = git(root, 'log', '-1', '--format=%h', '--abbrev=9', '--', 'litdb/papers').strip()
    except NoReader:
        pin = ''
    rows = [dict({'고른_것': i['what'], '값': i['ours'], '문헌': i['range'] + (f" (찾은 말: {i['searched']})" if i['verdict'] == NONE else ''),
                  '논문': list(dict.fromkeys(r['slug'] for r in i.get('refs') or [])), '판정': i['verdict']}, **({'할_일': i['action']} if has_todo(i.get('action')) else {}), 지도=i['id']) for i in map(ids.get, names)]
    return '"근거_논문": ' + json.dumps({'논문_가지_판': pin, OWN: '', '표': rows, COUNTER: '', '미리_본_답': ''}, ensure_ascii=False, indent=2) + ',', None


# ---------------------------------------------------------------- 사람이 읽는 표
def esc(s):
    return re.sub(r'\s+', ' ', str(s)).replace('|', '\\|').strip()


def table_text(doc):
    items = doc.get('items') or []
    n0 = sum(it.get('verdict') == NONE for it in items)
    papers = sorted({r['slug'] for it in items for r in it.get('refs') or []})
    L = ['---', 'title: "근거 지도 — 우리가 쓰는 값 · 방법과 문헌"', 'date: 2026-12-24', f"updated: {doc.get('updated')}", 'tags: [methodology, litdb, 근거, governance]', 'status: 사용 중',
         'kind: reference', 'system: repo', 'confidence: medium', 'verificationStatus: unverified', 'explored: false', 'authoredBy: agent', 'effort: high', 'claimType: mixed',
         'evidenceScope: multi-source-mixed', '---', '', '# 근거 지도 — 우리가 쓰는 값 · 방법 ↔ 문헌', '',
         f'> **이 파일은 손으로 고치지 않는다.** `{LEDGER}` 을 고치고 `python3 tools/litdb/basis.py table --write` 로 다시 낸다. 쓰는 법 = 스킬 `litdb-first` (`{SKILL}`).',
         '> 사용자 2026-12-24 *"우리가 쓰는 값과 방법을 한 줄씩 적고, 줄마다 근거 논문과 문헌의 범위를 붙입니다. 근거가 없으면 없다고 적습니다."* DEM 세션의 지도와 판정 말이 같다.',
         f"> 논문 가지 판 `{doc.get('논문_가지_판')}` · 인용한 줄은 `litdb/papers/<이름>.md` 의 L 번 줄이고, 검사가 글자까지 견준다.",
         '> **판정** — 맞음 · 범위 안 · 다름 · 문헌끼리 갈림 · 근거 없음 (뒤의 셋에는 할 일). (한 편) = 받쳐 주는 논문이 하나뿐이다. 근거 없음 = 틀렸다는 뜻이 아니라 말해 주는 논문을 못 찾았다는 뜻이다.',
         '> 논문마다 붙은 말 — 잰 값 · 계산한 값 · 쓴 선례 (그 논문이 골라 쓴 것) · 권고 · 서술. 쓴 선례는 잰 값이 아니다.',
         f"> 문헌 값은 소환값이다. 조건과 함께만 옮기고 우리 절대값과 한 축에 놓지 않는다. 여기 적힌 우리 쪽은 설정 · 문턱이고 계산 결과가 아니다 (결과의 판정은 `litdb/our_dft_baseline.md`).", '']
    if doc.get('read_scope'):
        L += [f"읽은 범위: {esc(doc['read_scope'])}", '']
    L += [f'항목 {len(items)} 개 · 근거 논문 {len(papers)} 편 · ' + ' · '.join(f"{v} {sum(i.get('verdict') == v for i in items)}" for v in VERDICTS) + f'. **근거 없음 {n0} 개**.', '']
    if n0:
        L += ['## 근거가 없는 것 (먼저 메울 곳)', ''] + [f"- `{it['id']}` {esc(it['what'])} — 우리: {esc(it['ours'])}. 찾은 말: {esc(it['searched'])}." for it in items if it.get('verdict') == NONE] + ['']
    for tr in dict.fromkeys(it.get('track') for it in items):
        L += [f'## {tr}', '', '| 우리가 고른 것 | 값 · 방법 | 문헌 (값 · 조건 · 논문) | 판정 · 할 일 |', '|---|---|---|---|']
        for it in items:
            if it.get('track') != tr:
                continue
            rs = it.get('refs') or []
            refs = ''.join(f"<br>· `{r['slug']}` L{r['line']} [{r['how']}] {esc(r['lit'])}" for r in rs) or f"<br>· 찾은 말: {esc(it.get('searched'))}"
            v = it['verdict'] + (' (한 편)' if len({r['slug'] for r in rs}) == 1 else '') + (f" — {esc(it['action'])}" if has_todo(it.get('action')) else '')
            L.append(f"| {esc(it['what'])} ({it['kind']})<br>`{it['id']}` | {esc(it['ours'])}<br>{' · '.join('`' + esc(w) + '`' for w in it['where'])} | {esc(it['range'])}{refs} | {v} |")
        L.append('')
    return '\n'.join(L).rstrip('\n') + '\n'


def run_check(root, files=None):
    """→ (오류, 경고). files 를 주면 그 카드 · 요청서만 (원장은 이름을 읽으려고 늘 본다)."""
    err, warn, ids = check_ledger(root)
    if files is None:
        tp = Path(root) / TABLE
        if ids and not err and (not tp.is_file() or tp.read_text(encoding='utf-8') != table_text(json.loads((Path(root) / LEDGER).read_text(encoding='utf-8')))):
            err.append(f'{TABLE} 가 원장과 다르다 — python3 tools/litdb/basis.py table --write')
        err += check_place(root) + check_baseline(root, ids)
        files = [p.relative_to(root).as_posix() for d in ('db/properties', 'kb/reviews') for p in sorted((Path(root) / d).glob('*')) if p.is_file()]
    else:
        err, warn = [], []
    for f in files:
        for fn in (lambda: check_card(root, f, ids), lambda: check_request(root, f)):
            a, b = fn()
            err += a
            warn += b
    return err, warn


def hook(stdin_text):
    """PostToolUse — 방금 쓴 파일이 새 카드 · 요청서 · 근거 지도면 걸린 것을 말한다. 아니면 조용히."""
    try:
        path = (json.loads(stdin_text).get('tool_input') or {}).get('file_path') or ''
    except ValueError:
        return None
    p = Path(path)
    root = next((d for d in p.parents if (d / 'litdb' / 'papers').is_dir() and (d / 'db' / 'properties').is_dir()), None)
    if root is None:
        return None
    rel = p.resolve().relative_to(root.resolve()).as_posix()
    if rel == LEDGER:
        err = check_ledger(root)[0] or [f'근거 지도를 고쳤다 — 표를 다시 낸다: python3 tools/litdb/basis.py table --write']
    elif CARD_RE.search('/' + rel) or REQ_RE.search('/' + rel):
        err = run_check(root, [rel])[0]
    else:
        return None
    if not err:
        return None
    return json.dumps({'hookSpecificOutput': {'hookEventName': 'PostToolUse', 'additionalContext': 'litdb 근거 검사: ' + ' / '.join(err[:6])}}, ensure_ascii=False)


# ---------------------------------------------------------------- CLI
def main(argv=None):
    ap = argparse.ArgumentParser(description='litdb 로 먼저 생각한다 — 찾기 · 근거 지도 · 새 카드의 근거 논문 칸')
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--hook', action='store_true')
    ap.add_argument('--root', default=str(ROOT))
    sub = ap.add_subparsers(dest='cmd')
    f = sub.add_parser('find')
    for k in ('prop', 'sys', 'track', 'chapter', 'slug', 'unit', 'cond', 'basis', 'card', 'missing', 'file'):
        f.add_argument('--' + k)
    f.add_argument('--n', type=int, default=40)
    f.add_argument('--quote', action='store_true')
    sub.add_parser('show').add_argument('name')
    sub.add_parser('check').add_argument('files', nargs='*')
    sub.add_parser('table').add_argument('--write', action='store_true')
    sub.add_parser('draft').add_argument('names', nargs='+')
    a = ap.parse_args(argv)
    if a.selftest:
        return _selftest()
    root = Path(a.root)
    if a.hook:
        out = hook(sys.stdin.read())
        if out:
            print(out)
        return 0
    try:
        if a.cmd == 'find':
            if not a.file:
                banner(root)
            if a.card:
                return 0 if find_cards(root, a.card, a.n) else 1
            if a.missing:
                rx, k = re.compile(a.missing, re.I), 0
                for r in csv.DictReader(io.StringIO(git(root, 'show', f'{REF}:missing.csv'), newline='')):
                    if rx.search(' '.join(str(x) for x in r.values())):
                        k += 1
                        if k <= a.n:
                            print(f"{r['cited_by_ours']} 편이 인용 · {r['first_author']} {r['year']} · {r['title'][:120]} · {r['journal']} · https://doi.org/{r['doi']}")
                print(f'— {k} 편')
                return 0 if k else 1
            pats = {k: getattr(a, k) for k in ('prop', 'sys', 'track', 'chapter', 'slug', 'unit', 'cond', 'basis')}
            if not any(pats.values()):
                print('⛔ 무엇을 찾을지 하나는 준다 (--prop · --sys · --slug · --card …)', file=sys.stderr)
                return 2
            return 0 if find_values(value_rows(root, path=a.file), pats, a.n, a.quote) else 1
        if a.cmd == 'show':
            banner(root)
            for d in ('cards', 'chapters'):
                try:
                    print(git(root, 'show', f'{REF}:{d}/{a.name}.md'))
                    fig = root / 'litdb' / 'figures' / a.name
                    if d == 'cards':
                        print(f"digest: litdb/papers/{a.name}.md" + (f' · 그림: litdb/figures/{a.name}/ (figures.json 의 caption 으로 고른다)' if fig.is_dir() else ' · 그림 폴더 없음'))
                    return 0
                except NoReader:
                    continue
            print(f"⛔ 카드도 장도 '{a.name}' 이 없다", file=sys.stderr)
            return 1
    except NoReader as x:
        print(f'⛔ {x}', file=sys.stderr)
        return 2
    except re.error as x:
        print(f'⛔ 정규식이 틀렸다: {x}', file=sys.stderr)
        return 2
    if a.cmd == 'draft':
        text, why = draft(root, a.names)
        print(text or f'⛔ {why}')
        return 0 if text else 1
    if a.cmd == 'table':
        err, _, _ = check_ledger(root)
        if err:
            print('\n'.join('⛔ ' + x for x in err[:20]))
            return 1
        t = table_text(json.loads((root / LEDGER).read_text(encoding='utf-8')))
        if a.write:
            (root / TABLE).write_text(t, encoding='utf-8')
            print(f'썼다 — {TABLE}')
        else:
            print(t)
        return 0
    if a.cmd == 'check':
        err, warn = run_check(root, a.files or None)
        for x in err:
            print('⛔ ' + x)
        for x in warn[:20]:
            print('⚠ ' + x)
        print(f'근거 검사: 오류 {len(err)} · 경고 {len(warn)}')
        return 1 if err else 0
    ap.print_help()
    return 2


# ---------------------------------------------------------------- 시험
def _selftest():
    import contextlib
    import shutil
    import tempfile
    res = [0, 0]

    def chk(c, msg):
        res[0] += 1
        res[1] += bool(c)
        print(('  ✓ ' if c else '  ✗ ') + msg)

    def cli(*argv, stdin=None):
        o, e = io.StringIO(), io.StringIO()
        old = sys.stdin
        try:
            if stdin is not None:
                sys.stdin = io.StringIO(stdin)
            with contextlib.redirect_stdout(o), contextlib.redirect_stderr(e):
                rc = main(['--root', str(T)] + list(argv))
        finally:
            sys.stdin = old
        return rc, o.getvalue(), e.getvalue()
    T = Path(tempfile.mkdtemp(prefix='basis_st_'))
    try:
        for d in ('litdb/papers', 'litdb/figures/aa2020_gap', 'db/properties', 'db/governance', 'kb/reviews', 'kb/methodology'):
            (T / d).mkdir(parents=True)
        (T / 'litdb/papers/aa2020_gap.md').write_text('# A\n\n- 띠틈은 **PBE** `고정 점유` nscf 로 읽었다 (3.4 eV)\n', encoding='utf-8')
        (T / 'litdb/papers/bb2021_gap.md').write_text('# B\n- DOS 문턱으로 읽어 0.3 eV 작다고 적었다\n', encoding='utf-8')
        ok = {'id': 'gap.fixed_nscf', 'track': '공통', 'kind': '방법', 'what': '띠틈 읽는 법', 'ours': 'PBE · 고정 점유 nscf', 'where': ['db/properties'], 'range': '두 편', 'verdict': '맞음',
              'refs': [{'slug': 'aa2020_gap', 'how': '쓴 선례', 'lit': 'PBE 고정 점유', 'line': 3, 'quote': '띠틈은 PBE 고정 점유 nscf 로 읽었다'}]}
        none = dict(ok, id='gap.k_grid', what='k 격자', verdict=NONE, refs=[], searched='밴드갭 × 격자', action='한 단계 올려 본다')

        def led(*items, **kw):
            (T / LEDGER).write_text(json.dumps(dict({'schema': 'method_basis/v2', 'updated': '2026-12-24', '논문_가지_판': 'abc1234', 'items': list(items)}, **kw), ensure_ascii=False), encoding='utf-8')
            return check_ledger(T)
        e, w, ids = led(ok, none)
        chk(not e and not w and set(ids) == {'gap.fixed_nscf', 'gap.k_grid'}, '지도 — 굵게 · 코드 표시가 섞인 줄도 글자로 맞댄다 · 근거 없음은 찾은 말 · 할 일과 함께 통과 · 맞음은 할 일이 없어도 된다')
        bad = lambda **k: ' '.join(led(dict(ok, **k))[0])
        r0 = ok['refs'][0]
        chk('digest 가 없다' in bad(refs=[dict(r0, slug='zz2020_none')]) and 'digest 가 없다' in bad(refs=[dict(r0, slug='../papers/aa2020_gap')]) and '없다 «' in bad(refs=[dict(r0, quote='띠틈은 HSE06 으로 읽었다 (5 eV)')])
            and '너무 짧다' in bad(refs=[dict(r0, quote='띠틈')]) and 'lit' in bad(refs=[dict(r0, lit='')]), '음성: 없는 논문 · 폴더를 빠져나가는 이름 · digest 에 없는 인용 · 짧은 인용 · 빈 문헌 값')
        chk('how' in bad(refs=[dict(r0, how='')]) and 'how' in bad(refs=[dict(r0, how='논문')]), "음성: '잰 값' 인지 '쓴 선례' 인지 안 적으면 걸린다")
        chk('근거 논문이 비었다' in bad(refs=[]) and 'searched' in ' '.join(led(dict(none, searched=''))[0]) and 'refs 가 있다' in bad(verdict=NONE, searched='x', action='본다 다시') and '두 번' in ' '.join(led(ok, ok)[0])
            and 'where 파일이 없다' in bad(where=['db/none.json']) and 'where (우리 파일) 가 비었다' in bad(where=[]) and 'range' in bad(range=' ') and 'kind' in bad(kind='기타') and 'verdict' in bad(verdict='일치') and 'id 는' in bad(id='Gap'),
            '음성: 근거 칸이 빔 · 근거 없음인데 찾은 말 없음 · 근거 없음인데 논문이 있음 · 같은 이름 둘 · 없는 파일 · 빈 칸 · 모르는 어휘 (옛 판정 말도)')
        two = dict(r0, slug='bb2021_gap', quote='DOS 문턱으로 읽어 0.3 eV 작다고', line=2)
        chk('할 일' in bad(verdict='다름') and '할 일' in bad(verdict='문헌끼리 갈림', refs=[r0, two]) and '할 일' in ' '.join(led(dict(none, action=' '))[0]) and not led(dict(ok, verdict='다름', action='고유값끼리만'))[0],
            "음성: 다름 · 문헌끼리 갈림 · 근거 없음에 할 일이 없으면 걸린다")
        chk('둘이 안 된다' in bad(verdict='문헌끼리 갈림', action='고유값끼리만') and not led(dict(ok, verdict='문헌끼리 갈림', action='고유값끼리만', refs=[r0, two]))[0], '문헌끼리 갈림은 논문이 둘은 있어야 한다')
        chk('L9 에서 L3' in ' '.join(led(dict(ok, refs=[dict(r0, line=9)]))[1]) and not led(dict(ok, refs=[dict(r0, line=9)]))[0], '줄 번호만 밀리면 경고 (오류 아님)')
        chk('논문_가지_판' in ' '.join(led(ok, **{'논문_가지_판': ''})[0]) and '논문_가지_판' in ' '.join(led(ok, **{'논문_가지_판': '최신'})[0]), '음성: 어느 판의 서랍을 봤는지 없으면 걸린다')
        (T / LEDGER).unlink()
        chk('이 없다' in check_ledger(T)[0][0] and '항목이 없다' in ' '.join(led()[0]), '음성: 원장이 없거나 비면 오류')
        # 자리 (원칙이 조용히 사라지면 걸린다)
        led(ok, none)
        cli('table', '--write')
        chk('CLAUDE.md' in cli('check')[1] and 'SKILL.md' in cli('check')[1] and 'settings.json' in cli('check')[1], '음성: 맨 위 원칙 · 스킬 · 저장 훅이 없으면 걸린다')
        (T / '.claude/skills/litdb-first').mkdir(parents=True)
        (T / SKILL).write_text('---\nname: litdb-first\n---\n', encoding='utf-8')
        (T / '.claude/settings.json').write_text('{"hooks": "tools/litdb/basis.py --hook"}', encoding='utf-8')
        (T / 'CLAUDE.md').write_text('# 지침\n\n## 소통\n\n## 맨 먼저 — litdb 로 생각한다\n', encoding='utf-8')
        chk('첫 절' in cli('check')[1] and 'SKILL.md' not in cli('check')[1] and 'settings.json' not in cli('check')[1], '음성: 원칙이 첫 절이 아니면 걸린다')
        (T / 'CLAUDE.md').write_text('# 지침\n\n## 맨 먼저 — litdb 로 생각한다\n스킬 `litdb-first`\n\n## 소통\n', encoding='utf-8')
        chk(cli('check')[0] == 0, '자리 셋이 다 있으면 통과')
        val = dict(ok, id='value.gap', what='띠틈')
        base = lambda v, i='value.gap': (T / BASELINE).write_text(f'| 물성 | 값 | 판정 |\n|---|---|---|\n| 띠틈 | 3.4 | {v} `{i}` |\n', encoding='utf-8')
        led(ok, none, val)
        cli('table', '--write')
        r1 = cli('check')
        base('다름 — 다시 본다')
        r2 = cli('check')
        base('맞음', 'value.none')
        r3 = cli('check')
        base('맞음')
        chk('판정 칸에' in r1[1] and '지도와 다르다' in r2[1] and '지도에 없는 이름' in r3[1] and cli('check')[0] == 0, '기준값 표의 판정 칸은 지도와 같은 말이어야 한다 (빠짐 · 다른 말 · 없는 이름은 걸린다)')
        (T / BASELINE).unlink()
        led(ok, none)
        cli('table', '--write')
        # 표
        (T / TABLE).unlink()
        rc0, o0, _ = cli('check')
        rc1, _, _ = cli('table', '--write')
        rc2, o2, _ = cli('check')
        t = (T / TABLE).read_text(encoding='utf-8')
        chk(rc0 == 1 and '원장과 다르다' in o0 and rc1 == 0 and rc2 == 0 and '근거 없음 1 개' in t and '`aa2020_gap` L3' in t and '찾은 말: 밴드갭 × 격자' in t and '| 맞음 (한 편)' in t and '| 근거 없음 — 한 단계 올려 본다' in t and '쓴 선례' in t and '`abc1234`' in t, '표 — 없으면 걸리고, 다시 내면 통과 · 근거 없는 것이 맨 앞에 모인다')
        (T / TABLE).write_text(t.replace('PBE', 'HSE'), encoding='utf-8')
        chk(cli('check')[0] == 1, '음성: 표를 손으로 고치면 걸린다')
        cli('table', '--write')
        # 카드 — 두 세션 (DEM · DFT) 이 같은 꼴
        row = {'고른_것': '띠틈', '값': 'PBE', '문헌': '3.4 eV (PBE 고유값)', '논문': ['aa2020_gap'], '판정': '맞음'}
        full = {'논문_가지_판': 'abc1234', OWN: '`db/properties/old_gap.json` — 3.4 eV (작년 판)', '표': [row], COUNTER: '`bb2021_gap` — DOS 문턱으로 읽어 0.3 eV 작다', '미리_본_답': '3.4 eV 앞뒤 (문헌 3.0–4.2). 이 밖이면 판독법부터 본다'}
        (T / 'db/properties/old_gap.json').write_text('{}', encoding='utf-8')
        tab = lambda *r, **k: dict(full, 표=list(r), **k)

        def card(v, name='x_card_2026_12_25.json', **kw):
            rel = f'db/properties/{name}'
            (T / rel).write_text(json.dumps(dict({'date': '2026-12-25'}, **({} if v is None else {'근거_논문': v}), **kw), ensure_ascii=False), encoding='utf-8')
            r = cli('check', rel)
            (T / rel).unlink()
            return r
        hit = lambda v, word: card(v)[0] == 1 and word in card(v)[1]
        chk(card(full)[0] == 0 and card(tab(row, {'고른_것': 'k', '값': '4×4×4', '문헌': '말한 논문 없음 (찾은 말: 격자)', '논문': [], '판정': NONE, '할_일': '한 단계 올려 본다'}))[0] == 0
            and card({'해당_없음': '속도 시험이라 새로 고른 값이 없다'})[0] == 0, '새 카드 — 표 · 근거 없음 (할 일과 함께) · 이유 있는 해당 없음은 통과')
        chk(hit(None, '칸이 없다'), '반례 1: 절 없음')
        chk(hit({}, '비었다') and hit([], '비었다') and hit(tab(), '비었다') and hit('있음', '비었다'), '반례 2: 빈 절')
        chk(hit(tab(dict(row, 논문=['zz2020_none'])), '서랍에 없는 논문') and hit(tab(dict(row, 논문=['../papers/aa2020_gap'])), '서랍에 없는 논문'), '반례 3: 서랍에 없는 논문 이름')
        chk(hit(tab({k: v for k, v in row.items() if k != '판정'}), '판정') and hit(tab(dict(row, 판정='좋음')), '판정') and hit(tab(dict(row, 판정='일치')), '판정'), '반례 4: 판정 없음 · 다섯 말 밖의 판정')
        chk(all(hit(tab(dict(row, 판정=v, 할_일=d)), '할_일') for v in NEEDS for d in ('', ' ', '—')) and card(tab(dict(row, 판정='다름', 할_일='고유값끼리만 견준다')))[0] == 0, "반례 5: '다름' · '문헌끼리 갈림' · '근거 없음' 에 할 일 없음")
        chk(hit({'해당_없음': ''}, '이유') and hit({'해당_없음': '없음'}, '이유') and hit(dict(full, 해당_없음='속도 시험이라 새로 고른 값이 없다'), '같이'), "반례 6: 이유 없는 '해당 없음' · 표와 같이 적은 '해당 없음'")
        chk(hit(tab(dict(row, 논문=[])), '논문이 없다') and hit(tab(dict(row, 값='')), '값') and hit(tab('글'), '객체') and hit(dict(full, 논문_가지_판='최신'), '논문_가지_판') and hit(dict(full, 미리_본_답='모름'), '미리_본_답')
            and hit({k: v for k, v in full.items() if k != '미리_본_답'}, '미리_본_답') and hit(tab(dict(row, 지도='gap.none')), '지도에 없는') and card(tab(dict(row, 지도='gap.fixed_nscf')))[0] == 0,
            '음성: 논문 없는 맞음 · 빈 칸 · 글자뿐인 줄 · 판 없음 · 미리 본 답 없음 · 지도에 없는 이름')
        sp = lambda **k: dict(full, **k)
        chk(card(sp(**{OWN: '찾았지만 없음 — 찾은 낱말: 띠틈 · gap · Li2S'}))[0] == 0 and card(sp(**{COUNTER: '찾았지만 없음 (찾은 말 띠틈 × DOS)'}))[0] == 0 and card(sp(**{OWN: ['db/properties/old_gap.json 3.4 eV', '둘째 기록']}))[0] == 0
            and card(sp(**{COUNTER: 'bb2021_gap 은 DOS 문턱으로 읽었다'}))[0] == 0, '의무 줄 둘 — 경로 · 논문 이름, 또는 찾은 낱말이 있는 없음이면 통과')
        chk(hit({k: v for k, v in full.items() if k != OWN}, OWN) and hit({k: v for k, v in full.items() if k != COUNTER}, COUNTER) and hit(sp(**{OWN: ' '}), OWN) and hit(sp(**{COUNTER: '—'}), COUNTER), '음성: 의무 줄이 하나라도 없거나 비면 걸린다')
        chk(all(hit(sp(**{n: x}), '낱말') for n in (OWN, COUNTER) for x in ('찾았지만 없음 — 여러 번 찾아봤다', '없음 — 우리가 처음 하는 계산이다', '찾았지만 없음 — 찾은 낱말: —', '찾았지만 없음 — 찾은 낱말: k')), "음성: '없음' 만 적고 무슨 낱말로 찾았는지 없으면 걸린다")
        chk(hit(sp(**{OWN: '전에 재 봤고 3.4 eV 였다고 기억한다'}), '우리 기록이 없다') and hit(sp(**{OWN: '`db/properties/none.json` 3.4 eV 였다'}), '우리 기록이 없다') and hit(sp(**{OWN: '`litdb/papers/aa2020_gap.md` 3.4 eV'}), '우리 기록이 없다')
            and hit(sp(**{OWN: '결정 D-2026-12-01-none-such 에서 봤다'}), '우리 기록이 없다'), '음성: 우리 기록의 경로가 없거나 · 없는 파일이거나 · 남의 논문이거나 · 없는 결정 번호면 걸린다')
        chk(hit(sp(**{COUNTER: '`zz2020_none` 은 더 크다고 했다'}), '서랍에 없는') and hit(sp(**{COUNTER: '몇몇 논문은 다르게 말한다고 들었다'}), '논문 이름이 없다'), '음성: 어긋나는 논문의 이름이 없거나 서랍에 없으면 걸린다')
        no = {COUNTER: '찾았지만 없음 — 찾은 낱말: 띠틈 · DOS'}
        chk(hit(dict(tab(dict(row, 판정='다름', 할_일='고유값끼리만 견준다')), **no), "'다름'") and hit(dict(tab(dict(row, 판정='문헌끼리 갈림', 할_일='고유값끼리만 견준다')), **no), "'다름'")
            and card(dict(tab(dict(row, 판정=NONE, 논문=[], 할_일='한 단계 올려 본다')), **no))[0] == 0, "음성: 표에 '다름' · '문헌끼리 갈림' 이 있는데 어긋나는 논문이 없다고 적으면 걸린다")
        aged = check_card(T, 'db/properties/x_card_2026_12_25.json', {}, {'근거_논문': sp(**{OWN: '`db/properties/moved.json` — 3.4 eV'})}, today=datetime.date(2027, 2, 1))
        void = check_card(T, 'db/properties/x_card_2026_12_25.json', {}, {'근거_논문': sp(**{OWN: ''})}, today=datetime.date(2027, 2, 1))
        chk(not aged[0] and '우리 기록이 없다' in ' '.join(aged[1]) and OWN in ' '.join(void[0]), '두 주 지난 카드가 가리키던 파일이 옮겨졌으면 경고만 한다 (빈 줄은 그대로 오류)')
        cq = lambda g, z=3: tab(dict(row, 인용=[{'slug': 'aa2020_gap', '줄': z, '글': g}]))
        chk(card(cq('띠틈은 PBE 고정 점유 nscf 로'))[0] == 0 and hit(cq('없는 글을 적어 넣었다 정말'), '없다 «') and card(cq('띠틈은 PBE 고정 점유 nscf 로', 9))[0] == 0, '인용을 적으면 digest 와 글자까지 견준다 (선택)')
        chk(card(None, 'x_card_2026_12_24.json')[0] == 0 and card(None, 'x_card_addendum_2026_12_25.json')[0] == 0 and card(None, 'x_runlog_2026_12_25.json')[0] == 0 and card(None, 'x_estimand.json')[0] == 1
            and card(None, 'x_estimand.json', date='')[0] == 1 and card(None, 'x_prereg_2027_01_02.json')[0] == 1, '옛 카드 · 덧붙임 · 카드가 아닌 기록은 걸지 않는다 · 이름에 날짜가 없으면 date 칸 · 둘 다 없으면 새 카드로 본다')
        rc, o, _ = cli('draft', 'gap.fixed_nscf', 'gap.k_grid')
        d = json.loads('{' + o[o.index('"근거_논문"'):].rstrip().rstrip(',') + '}')['근거_논문']
        chk(rc == 0 and [r['판정'] for r in d['표']] == ['맞음', NONE] and d['표'][0]['지도'] == 'gap.fixed_nscf' and hit(d, '미리_본_답') and hit(d, OWN) and hit(d, COUNTER)
            and card(dict(d, 논문_가지_판='abc1234', 미리_본_답='3.4 eV 앞뒤로 나올 것이다', **{OWN: full[OWN], COUNTER: full[COUNTER]}))[0] == 0
            and cli('draft', 'gap.none')[0] == 1, '지도의 줄을 카드 칸으로 옮겨 준다 — 직접 적을 셋은 비워 둬서 그대로는 안 통한다')
        p = T / 'db/properties/y_estimand_2026_12_26.json'
        p.write_text('{', encoding='utf-8')
        chk(cli('check')[0] == 1 and 'JSON 이 깨졌다' in cli('check')[1], '음성: 깨진 카드도 걸린다 (전체 검사가 폴더를 훑는다)')
        p.unlink()
        # 요청서
        q = 'kb/reviews/codex_HA_prompt_x_2026_12_26.md'

        def req(text, rel=q):
            (T / rel).write_text(text, encoding='utf-8')
            r = cli('check', rel)
            (T / rel).unlink()
            return r[0]
        cp = 'db/properties/w_card_2026_12_26.json'
        (T / cp).write_text(json.dumps({'date': '2026-12-26', '근거_논문': full}, ensure_ascii=False), encoding='utf-8')
        two = '- **우리가 이미 본 것** — `db/properties/old_gap.json` 3.4 eV\n- **어긋나는 논문** — 찾았지만 없음 — 찾은 낱말: 띠틈 × DOS\n'
        chk(req(f'# 요청\n\n## 근거 논문\n- `aa2020_gap` 은 고정 점유로 읽었다\n{two}\n## 질문\n') == 0 and req(f'# 요청\n## 3. 근거 논문 — 먼저 본 것\n근거 없음 — 밴드갭 × 격자\n{two}') == 0 and req(f'# 요청\n근거 논문 = `{cp}`\n') == 0
            and req(f'# 요청\n## 근거 논문\n카드 `{cp}` 의 표\n') == 0 and req('# 요청\n## 근거 논문\n해당 없음 — 도구 고침이라 새로 고른 값이 없다\n') == 0, "새 반박 요청서 — '근거 논문' 절 (논문 · 근거 없음 · 이유 있는 해당 없음) 이나 절이 있는 카드를 가리키는 줄이면 통과")
        chk(req('# 요청\n\n## 질문\n`aa2020_gap`\n') == 1 and req('# 요청\n## 근거 논문\n많이 봤다\n## 질문\n`aa2020_gap`\n') == 1 and req('# 요청\n근거 논문 = `db/properties/none.json`\n') == 1 and req(f'# 요청\n근거 논문 = `{LEDGER}`x\n## 근거 논문\n해당 없음\n') == 1
            and req('# 요청\n', 'kb/reviews/codex_GZ_prompt_x_2026_12_24.md') == 0, '음성: 절이 없거나 · 절 안에 논문 이름이 없거나 · 없는 파일을 가리키거나 · 이유 없는 해당 없음이면 걸린다 · 옛 요청서는 그대로')
        chk(req('# 요청\n\n## 근거 논문\n- `aa2020_gap` 은 고정 점유로 읽었다\n') == 1 and req('# 요청\n## 근거 논문\n근거 없음 — 밴드갭 × 격자\n' + two.split('\n')[0] + '\n') == 1 and req('# 요청\n## 근거 논문\n`aa2020_gap` 다름 — 다시 본다\n' + two) == 1
            and req(f'# 요청\n## 근거 논문\n`aa2020_gap`\n## 질문\n{two}') == 1, '음성: 요청서가 절을 직접 쓰면 의무 줄 둘이 그 절 안에 있어야 한다')
        (T / cp).unlink()
        # 훅
        hk = lambda rel: cli('--hook', stdin=json.dumps({'tool_input': {'file_path': str(T / rel)}}))[1]
        (T / 'db/properties/z_card_2026_12_27.json').write_text('{"date": "2026-12-27"}', encoding='utf-8')
        chk('근거_논문' in hk('db/properties/z_card_2026_12_27.json') and hk('kb/methodology/x.md') == '' and '표를 다시 낸다' in hk(LEDGER) and cli('--hook', stdin='글자')[1] == '', '훅 — 새 카드의 빈 칸을 바로 말하고 다른 파일에는 조용하다')
        (T / 'db/properties/z_card_2026_12_27.json').unlink()
        # 찾기 (가짜 lit-reader 가지)
        rc, _, er = cli('find', '--prop', '밴드갭')
        chk(rc == 2 and '못 읽은 것' in er and '+lit-reader' in er, '음성: 가지가 없으면 0 건이 아니라 못 읽었다고 말한다 (받는 줄까지)')
        env = dict(os.environ, GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_NOSYSTEM='1', GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')
        env.pop('GIT_CONFIG_COUNT', None)
        L = T / 'lr'
        for d in ('values', 'cards', 'chapters'):
            (L / d).mkdir(parents=True)
        H = 'slug,paper,title,track,chapter,property,property_class,system,value_text,value_min,value_max,unit,conditions,basis,status,line,quote,locator,caveat,answer_cut\r\n'
        (L / 'values/aa2020_gap.csv').write_bytes(('\ufeff' + H + 'aa2020_gap,A 2020,T,dft,ch,밴드갭,gap,Li2S,3.4,3.4,3.4,eV,PBE,stated,verified,3,q,,,\r\n').encode('utf-8'))
        (L / 'values/bb2021_gap.csv').write_bytes(('\ufeff' + H + 'bb2021_gap,B 2021,T,dft,ch,밴드갭,gap,Li3PS4,2.1,2.1,2.1,eV,,figure_read,verified,2,q,,,\r\n').encode('utf-8'))
        (L / 'papers.csv').write_bytes(('\ufeff' + 'slug,chapter_id,one_liner\r\naa2020_gap,se-lis,한 줄 결론\r\n').encode('utf-8'))
        (L / 'missing.csv').write_bytes(('\ufeff' + 'doi,cited_by_ours,title,first_author,year,journal,method_or_tool,cited_by_slugs\r\n10.1/x,5,Polaron in Li2S,Park,2018,CM,,a\r\n').encode('utf-8'))
        (L / 'cards/aa2020_gap.md').write_text('# 카드\n폴라론이 있다\n', encoding='utf-8')
        (L / 'chapters/se-lis.md').write_text('# 장\n', encoding='utf-8')
        for c in (['init', '-q'], ['add', '-A'], ['commit', '-q', '-m', 'x']):
            subprocess.run(['git', '-C', str(L), '-c', 'commit.gpgsign=false'] + c, check=True, env=env)
        for c in (['init', '-q'], ['fetch', '-q', str(L), '+HEAD:' + REF]):
            subprocess.run(['git', '-C', str(T)] + c, check=True, env=dict(env, GIT_ALLOW_PROTOCOL='file'))
        (T / 'litdb/papers/old2019_name.md').write_text('# 옛 이름\n', encoding='utf-8')
        for c in (['add', 'litdb/papers'], ['commit', '-q', '-m', 'p']):
            subprocess.run(['git', '-C', str(T), '-c', 'commit.gpgsign=false'] + c, check=True, env=env)
        sha = subprocess.run(['git', '-C', str(T), 'rev-parse', 'HEAD'], stdout=subprocess.PIPE, env=env).stdout.decode().strip()
        (T / 'litdb/papers/old2019_name.md').unlink()
        gone = tab(dict(row, 논문=['old2019_name']))
        chk(card(dict(gone, 논문_가지_판=sha[:9]))[0] == 0 and hit(dict(tab(dict(row, 논문=['zz2020_none'])), 논문_가지_판=sha[:9]), '서랍에 없는 논문') and card(dict(gone, 논문_가지_판='abc1234'))[0] == 1
            and sha.startswith(json.loads('{' + cli('draft', 'gap.fixed_nscf')[1].strip().rstrip(',') + '}')['근거_논문']['논문_가지_판']), '나중에 이름이 바뀐 논문은 적어 둔 판에서 찾는다 · 그 판에도 없으면 걸린다')
        late = check_card(T, 'db/properties/x_card_2026_12_25.json', {}, {'근거_논문': dict(gone, 논문_가지_판='abc1234')}, today=datetime.date(2027, 2, 1))
        chk(not late[0] and '못 봤다' in ' '.join(late[1]), '두 주 지난 카드의 논문 이름을 이 사본에서 확인할 수 없으면 경고만 한다 (봉인된 카드는 못 고친다)')
        a, b, c = cli('find', '--prop', '밴드갭|띠틈', '--sys', 'li2s'), cli('find', '--prop', '밴드갭'), cli('find', '--prop', '없는물성')
        chk(a[0] == 0 and 'aa2020_gap L3' in a[1] and '3.4 eV · PBE · 본문' in a[1] and '— 1 건 · 1 편' in a[1] and '— 2 건 · 2 편' in b[1] and '그림에서 읽음' in b[1] and '조건 안 적힘' in b[1] and c[0] == 1 and '다시 찾는다' in c[1],
            '찾기 — 값 · 조건 · 근거의 종류 · digest 줄 · 없으면 1')
        chk('한 줄 결론' in cli('find', '--card', '폴라론')[1] and cli('find', '--card', '없는말')[0] == 1 and 'https://doi.org/10.1/x' in cli('find', '--missing', 'polaron')[1] and '폴라론이 있다' in cli('show', 'aa2020_gap')[1]
            and '그림: litdb/figures/aa2020_gap/' in cli('show', 'aa2020_gap')[1] and cli('show', 'se-lis')[0] == 0 and cli('show', 'zz')[0] == 1, '카드 · 장 · 빠진 논문 찾기 · 카드 보기 (그림 폴더까지)')
        chk(cli('find')[0] == 2 and cli('find', '--prop', '(')[0] == 2 and cli('find', '--prop', '밴드갭', '--file', str(L / 'values/bb2021_gap.csv'))[1].count('L2') == 1, '음성: 찾을 말이 없거나 정규식이 틀리면 2 · 내려받은 CSV 로도 찾는다')
        with contextlib.redirect_stderr(io.StringIO()) as buf:
            banner(T, today=datetime.date.today() + datetime.timedelta(days=9))
        chk('일 전 것' in buf.getvalue(), '가지가 사흘 넘게 묵었으면 새로 받으라고 말한다')
    finally:
        shutil.rmtree(T, ignore_errors=True)
    print(f'selftest: {res[1]}/{res[0]}')
    return 0 if res[0] == res[1] else 1


if __name__ == '__main__':
    sys.exit(main())
