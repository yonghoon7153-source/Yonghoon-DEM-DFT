#!/usr/bin/env python3
"""dopant_pool_audit.py — S6 후보 나열 재현성 감사 (cascade 명단 대 MP 규칙 기반 안정 이원 화합물).

카드  db/properties/dopant_pool_audit_card_2026_12_16.json   (규칙 R1–R7 · 판정 문턱 · machine 칸)
결정  D-2026-12-16-s6-dopant-pool-audit                       (audit 는 이 결정이 active 일 때만 돈다)

  fetch  --out DIR     gabia · uma env · MP_API_KEY · 브라우저 UA. 규칙과 무관한 상위집합을 받는다
                       (계열 X 마다 '원소가 정확히 둘이고 X 를 포함' · 필드 아홉 · DB 판 · UA 고정 요청 수).
  verify DIR           스냅숏 꼴만 본다 — 계열별 문서 수 · DB 판 · 필드 · 중복 · SHA256SUMS. 규칙을 안 건다.
  audit  DIR [--out F] 규칙을 건다. 결정이 active 이고 카드 sha256 이 결정의 card_sha256 과 같을 때만.
                       기본 출력 db/properties/dopant_pool_audit.json
  --selftest           합성 스냅숏 · 합성 명단 · 합성 결정 (양성 + 음성)

세는 단계: 화합물 (환원 조성) · 쌍 (M, X) · 원소 M. ①–④ 는 로드맵 S6 그대로:
  ① N_auto ② 명단 ∩ 자동 ③ 자동에만 ④ 명단에만 (이유와 함께).

이 도구가 못 하는 것
  · MP hull 을 검증하지 않는다 — 기록한 DB 판의 기본 hull 을 그대로 믿는다.
  · 도펀트가 좋은지 · 들어가는지 말하지 않는다. 덮은 범위만 센다 (③ ≠ '놓친 좋은 도펀트').
  · 음이온 자리 도펀트를 Li 염으로 넣는 길 (Li₂Se · LiBr · LiI) 은 못 본다 — 규칙의 M 이 양이온 원소다.
  · 삼원 이상 · 혼합 음이온 전구체 · 비화학량은 안 센다.
  · MP 검색 매개변수 이름이 바뀌면 (num_elements) fetch 가 멈춘다 — 다른 검색으로 조용히 바꾸지 않는다.
  · 명단 화학식은 괄호 없는 이원식만 푼다 (91 명단이 그렇다) — 다른 꼴이면 멈춘다.
"""
import argparse
import csv
import hashlib
import inspect
import io
import json
import os
import re
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools' / 'cascade'))
from cascade_ids import base_species  # noqa: E402  (+Clrich 접기 정본)

CARD = 'db/properties/dopant_pool_audit_card_2026_12_16.json'
DECISION = 'D-2026-12-16-s6-dopant-pool-audit'
DECISIONS = 'db/governance/decisions.json'
OUT_DEFAULT = 'db/properties/dopant_pool_audit.json'
MACHINE_KEY = 'machine (도구가 읽는 칸 · 위 §2 와 같아야 한다 — 도구가 대조한다)'
RULE_KEY = '2_규칙 (자동 나열 · 정의)'
UNIVERSE_KEY = '금속_및_준금속 (Z ≤ 83 · 명시 목록)'

UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
FETCH_ANIONS = ('O', 'F', 'Cl', 'Br', 'I', 'N', 'S')
FIELDS = ('material_id', 'formula_pretty', 'elements', 'nelements', 'composition_reduced',
          'energy_above_hull', 'is_stable', 'deprecated', 'theoretical')
MUST = ('material_id', 'elements', 'composition_reduced', 'deprecated')   # 없으면 멈춘다 (카드 R5)


class Stop(Exception):
    pass


def stop(msg):
    raise Stop(msg)


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


# ───────────────────────── 조성 ─────────────────────────

def parse_formula(f):
    """'Ca3N2' → {'Ca': 3, 'N': 2}. 괄호 · 소수 · 반복 원소는 멈춘다."""
    if not re.fullmatch(r'(?:[A-Z][a-z]?\d*)+', f or ''):
        stop(f'화학식을 못 푼다: {f!r}')
    out = {}
    for e, n in re.findall(r'([A-Z][a-z]?)(\d*)', f):
        if e in out:
            stop(f'같은 원소가 두 번: {f!r}')
        out[e] = int(n or 1)
    return out


def reduce_comp(comp):
    """{el: 수} → 최대공약수로 나눈 정수 조성 (튜플 키). 소수는 정수에 가까울 때만."""
    ints = {}
    for e, v in comp.items():
        v = float(v)
        r = round(v)
        if r <= 0 or abs(v - r) > 1e-6:
            stop(f'정수 조성이 아니다: {comp}')
        ints[e] = r
    g = 0
    for v in ints.values():
        g = gcd(g, v)
    return tuple(sorted((e, v // g) for e, v in ints.items()))


def key_str(k):
    """표시용 — 양이온 원소 먼저 (ZrCl4 · KCl). 키 자체는 원소 알파벳 순 튜플이다."""
    k = sorted(k, key=lambda en: (en[0] in FETCH_ANIONS, en[0]))
    return ''.join(f'{e}{n if n > 1 else ""}' for e, n in k)


def split_mx(elements, anions):
    """이원 조성의 (M, X). X 는 anions 안 · M 은 나머지. 둘 다 음이온이면 (None, None)."""
    els = sorted(elements)
    if len(els) != 2:
        return None, None
    a = [e for e in els if e in anions]
    if len(a) != 1:
        return None, None
    m = [e for e in els if e != a[0]][0]
    return m, a[0]


# ───────────────────────── 카드 · 결정 ─────────────────────────

def load_card(root=ROOT):
    return json.load(open(Path(root) / CARD, encoding='utf-8'))


def machine_cfg(card):
    m = card.get(MACHINE_KEY)
    if not isinstance(m, dict):
        stop('카드에 machine 칸이 없다')
    need = ('anions_primary', 'anions_variant', 'rosters', 'roster_primary', 'level_primary', 'host',
            'radioactive', 'toxic', 'ehull_tol', 'ehull_sensitivity', 'verdict_equiv_max', 'scale_range')
    miss = [k for k in need if k not in m]
    if miss:
        stop(f'machine 칸에 없는 키: {miss}')
    rule = card.get(RULE_KEY) or {}
    r3 = rule.get('R3_M_원소_집합') or {}
    uni = r3.get(UNIVERSE_KEY)
    if not isinstance(uni, list) or len(uni) != len(set(uni)) or not uni:
        stop('카드 R3 원소 목록을 못 읽었다')
    if sorted(r3.get('독성_제외 (권고 · §10 Q4)', [])) != sorted(m['toxic']):
        stop('카드 R3 독성 목록과 machine.toxic 이 다르다')
    r2 = rule.get('R2_음이온_계열') or {}
    if r2.get('기본 (권고 · §10 Q1)') != m['anions_primary']:
        stop('카드 R2 기본 계열과 machine.anions_primary 가 다르다')
    if m['level_primary'] not in ('compound', 'pair', 'element'):
        stop(f"level_primary 가 이상하다: {m['level_primary']}")
    if m['roster_primary'] not in m['rosters']:
        stop('roster_primary 가 rosters 에 없다')
    return dict(m, universe=list(uni))


def gate(root=ROOT, decision_id=DECISION):
    """결정 active + 카드 sha256 == 결정 card_sha256. 아니면 멈춘다 (결과 전 규칙 · 비준 전 판독 금지)."""
    d = json.load(open(Path(root) / DECISIONS, encoding='utf-8'))
    hits = [x for x in d.get('decisions', []) if x.get('id') == decision_id]
    if len(hits) != 1:
        stop(f'결정 {decision_id} 이 원장에 {len(hits)} 건')
    x = hits[0]
    if x.get('decision_state') != 'active':
        stop(f"결정 {decision_id} 이 active 가 아니다 ({x.get('decision_state')}) — 비준 전에는 판독하지 않는다")
    if x.get('card') != CARD:
        stop(f"결정의 card 가 {CARD} 가 아니다")
    got = sha256_file(Path(root) / CARD)
    if x.get('card_sha256') != got:
        stop(f"카드 sha256 {got[:12]} ≠ 결정의 card_sha256 {str(x.get('card_sha256'))[:12]} — 비준 뒤 카드가 바뀌었다")
    return {'id': decision_id, 'state': 'active', 'card_sha256': got}


# ───────────────────────── 명단 ─────────────────────────

def read_roster(path):
    txt = [ln for ln in open(path, encoding='utf-8') if not ln.startswith('#')]
    rows = list(csv.DictReader(io.StringIO(''.join(txt))))
    if not rows or 'dopant' not in rows[0]:
        stop(f'{path}: dopant 열이 없다')
    sp = sorted({base_species(r['dopant']) for r in rows if (r.get('dopant') or '').strip()})
    if not sp:
        stop(f'{path}: 명단이 비었다')
    return sp


def roster_items(species, anion_all):
    out = []
    for s in sorted({base_species(x) for x in species}):     # +Clrich 접기 · 중복 제거
        comp = parse_formula(s)
        m, x = split_mx(comp.keys(), anion_all)
        if m is None:
            stop(f'명단 {s}: 이원 (M, X) 로 못 나눈다')
        out.append({'species': s, 'key': reduce_comp(comp), 'pair': (m, x), 'element': m})
    return out


# ───────────────────────── 스냅숏 ─────────────────────────

def read_sums(d):
    p = Path(d) / 'SHA256SUMS'
    if not p.exists():
        return None
    out = {}
    for ln in open(p, encoding='utf-8'):
        ln = ln.strip()
        if ln:
            h, name = ln.split(None, 1)
            out[name.lstrip('*').lstrip('./')] = h
    return out


def verify(d, require_sums=True, quiet=False):
    d = Path(d)
    mp = d / 'meta.json'
    if not mp.exists():
        stop('meta.json 이 없다')
    meta = json.load(open(mp, encoding='utf-8'))
    if not str(meta.get('mp_database_version') or '').strip():
        stop('MP DB 판이 기록되지 않았다 (무효)')
    if not isinstance(meta.get('ua_fixed_requests'), int) or meta['ua_fixed_requests'] <= 0:
        stop('UA 고정 요청이 0 건이다 (무효)')
    if tuple(meta.get('anions') or ()) != FETCH_ANIONS:
        stop(f"meta.anions {meta.get('anions')} ≠ {list(FETCH_ANIONS)}")
    sums = read_sums(d)
    if require_sums and sums is None:
        stop('SHA256SUMS 가 없다')
    if sums is not None:
        for name, h in sums.items():
            if not (d / name).exists() or sha256_file(d / name) != h:
                stop(f'SHA256SUMS 불일치: {name}')
        want = {'meta.json'} | {f'mp_binaries_{x}.json' for x in FETCH_ANIONS}
        if not want <= set(sums):
            stop(f'SHA256SUMS 에 빠진 파일: {sorted(want - set(sums))}')
    docs, counts = {}, {}
    for x in FETCH_ANIONS:
        p = d / f'mp_binaries_{x}.json'
        if not p.exists():
            stop(f'{p.name} 이 없다')
        f = json.load(open(p, encoding='utf-8'))
        lst = f.get('docs')
        if f.get('anion') != x or not isinstance(lst, list):
            stop(f'{p.name}: 꼴이 이상하다')
        if not lst:
            stop(f'{p.name}: 결과가 비었다 (무효)')
        if f.get('n') != len(lst) or (meta.get('counts') or {}).get(x) != len(lst):
            stop(f'{p.name}: 문서 수가 meta · n 과 다르다')
        seen = set()
        for doc in lst:
            miss = [k for k in FIELDS if k not in doc]
            if miss:
                stop(f'{p.name}: 필드 없음 {miss}')
            for k in MUST:
                if doc[k] is None:
                    stop(f"{p.name} {doc.get('material_id')}: {k} 값이 없다 (무효 · 기본값으로 메우지 않는다)")
            mid = str(doc['material_id'])
            if mid in seen:
                stop(f'{p.name}: 같은 material_id 두 번 {mid}')
            seen.add(mid)
            els = sorted(str(e) for e in doc['elements'])
            if len(els) != 2 or x not in els or sorted(doc['composition_reduced']) != els:
                stop(f'{p.name} {mid}: 이원 · 계열 조건이 아니다 {els}')
            docs.setdefault(mid, doc)
        counts[x] = len(lst)
    if not quiet:
        print(f"  MP {meta['mp_database_version']} · 계열별 문서 " + ' · '.join(f'{x} {counts[x]}' for x in FETCH_ANIONS)
              + f" · 합 (id 중복 제거) {len(docs)} · UA 고정 요청 {meta['ua_fixed_requests']} 건 · 필드 {len(FIELDS)} 다 있음"
              + (' · SHA256SUMS 맞음' if sums is not None else ' · SHA256SUMS 없음 (받은 직후)'))
    return meta, docs


# ───────────────────────── 규칙 ─────────────────────────

def m_allowed(m, cfg, toxic_on):
    """(허용?, 이유). 이유는 ④ 에 쓴다."""
    if m in cfg['host']:
        return False, f'호스트 원소 ({m})'
    if m not in cfg['universe']:
        return False, f'금속 · 준금속 아님 ({m})'
    if m in cfg['radioactive']:
        return False, f'방사성 ({m})'
    if toxic_on and m in cfg['toxic']:
        return False, f'독성 목록 ({m})'
    return True, ''


def is_stable(doc, tol, icsd_only):
    eh = doc.get('energy_above_hull')
    if eh is None:                      # 없는 값은 0 이 아니다 (카드 R4)
        return False
    if icsd_only and doc.get('theoretical') is not False:
        return False
    return float(eh) <= tol


def auto_sets(docs, cfg, anions, tol, toxic_on, icsd_only):
    comp, pair, elem = {}, set(), set()
    tally = {'deprecated': 0, 'ehull_none': 0, 'theoretical_none': 0}
    anion_all = set(FETCH_ANIONS)
    for mid in sorted(docs):
        doc = docs[mid]
        if doc['deprecated'] is True:
            tally['deprecated'] += 1
            continue
        if doc['deprecated'] is not False:
            stop(f'{mid}: deprecated 값이 bool 이 아니다')
        m, x = split_mx([str(e) for e in doc['elements']], anion_all)
        if m is None or x not in anions:
            continue
        if not m_allowed(m, cfg, toxic_on)[0]:
            continue
        if doc.get('energy_above_hull') is None:
            tally['ehull_none'] += 1
        if icsd_only and doc.get('theoretical') is None:
            tally['theoretical_none'] += 1
        if not is_stable(doc, tol, icsd_only):
            continue
        k = reduce_comp(doc['composition_reduced'])
        comp.setdefault(k, []).append(mid)
        pair.add((m, x))
        elem.add(m)
    return {'compound': comp, 'pair': pair, 'element': elem, 'tally': tally}


def best_doc(docs, key):
    """명단 조성과 같은 환원 조성의 (deprecated 아닌) 문서 중 E_hull 최저."""
    cands = []
    for mid, doc in docs.items():
        if doc['deprecated'] is not False:
            continue
        if reduce_comp(doc['composition_reduced']) == key:
            cands.append(doc)
    if not cands:
        return None, 0
    withv = [c for c in cands if c.get('energy_above_hull') is not None]
    if not withv:
        return {'material_id': sorted(str(c['material_id']) for c in cands)[0], 'energy_above_hull': None}, len(cands)
    b = min(withv, key=lambda c: (float(c['energy_above_hull']), str(c['material_id'])))
    return b, len(cands)


def why_not(item, level, docs, cfg, anions, toxic_on, tol, icsd_only, auto):
    m, x = item['pair']
    if x not in anions:
        return f'음이온 계열 밖 ({x})'
    ok, r = m_allowed(m, cfg, toxic_on)
    if not ok:
        return r
    if level == 'element':
        return '그 원소의 계열 안 이원 화합물 중 hull 위가 없음'
    if level == 'pair':
        return f'({m}, {x}) 쌍에 hull 위 화합물 없음'
    b, n = best_doc(docs, item['key'])
    if b is None:
        return 'MP 스냅숏에 같은 조성 없음'
    if b['energy_above_hull'] is None:
        return f"hull 없음 (E_hull 값 없음 · {b['material_id']})"
    if icsd_only and b.get('theoretical') is not False:
        return f"ICSD 대응 없음 ({b['material_id']})"
    return f"MP 에서 hull 위가 아님 (최저 E_hull {float(b['energy_above_hull']):.3f} eV/atom · {b['material_id']} · 같은 조성 {n} 문서)"


def compare(items, auto, level, docs, cfg, anions, toxic_on, tol, icsd_only):
    def lv(it):
        return {'compound': it['key'], 'pair': it['pair'], 'element': it['element']}[level]
    aset = set(auto[level]) if level != 'compound' else set(auto['compound'])
    rset = {lv(it) for it in items}
    both = rset & aset
    only_auto = aset - rset
    only_roster = {}
    for it in items:
        k = lv(it)
        if k in aset:
            continue
        only_roster.setdefault(k, {'species': [], 'why': why_not(it, level, docs, cfg, anions, toxic_on, tol, icsd_only, auto)})
        only_roster[k]['species'].append(it['species'])
    return both, only_auto, only_roster


def fmt(level, k):
    if level == 'compound':
        return key_str(k)
    if level == 'pair':
        return f'{k[0]}–{k[1]}'
    return k


def verdict_label(n3, cfg):
    if n3 <= cfg['verdict_equiv_max']:
        return 'equiv', "큐레이션은 규칙 기반 나열과 실질 동치 (판정 단계)"
    return 'gap', "누락이 열 이상 — §2c(b) 를 1 순위로 올릴 근거 (라벨 · 풀을 넓히는 것은 사용자가 따로 정한다)"


def scale_label(n, cfg):
    lo, hi = cfg['scale_range']
    return '10²–10³ 확인' if lo <= n <= hi else f'범위 밖 ({n})'


def run_audit(d, cfg, roster_species, meta=None, docs=None):
    if docs is None:
        meta, docs = verify(d, quiet=True)
    anion_all = set(FETCH_ANIONS)
    rosters = {name: roster_items(sp, anion_all) for name, sp in roster_species.items()}
    variants = []
    for an_name, anions in (('7', cfg['anions_primary']), ('3', cfg['anions_variant'])):
        anions = set(anions)
        for toxic_on in (True, False):
            for stab, tol, icsd in (('hull', cfg['ehull_tol'], False),) + tuple(
                    (f'≤{t}', t, False) for t in cfg['ehull_sensitivity']) + (('hull+ICSD', cfg['ehull_tol'], True),):
                auto = auto_sets(docs, cfg, anions, tol, toxic_on, icsd)
                for rname, items in rosters.items():
                    for level in ('compound', 'pair', 'element'):
                        both, oa, orr = compare(items, auto, level, docs, cfg, anions, toxic_on, tol, icsd)
                        n_auto = len(auto[level])
                        variants.append({'anions': an_name, 'toxic_excluded': toxic_on, 'stability': stab,
                                         'roster': rname, 'level': level, 'N_auto': n_auto,
                                         'overlap': len(both), 'auto_only': len(oa), 'roster_only': len(orr),
                                         '_sets': (both, oa, orr, auto)})
    prim = [v for v in variants if v['anions'] == '7' and v['toxic_excluded'] and v['stability'] == 'hull'
            and v['roster'] == cfg['roster_primary'] and v['level'] == cfg['level_primary']]
    assert len(prim) == 1
    p = prim[0]
    code, label = verdict_label(p['auto_only'], cfg)
    primary_lists = {}
    for v in variants:
        if v['anions'] == '7' and v['toxic_excluded'] and v['stability'] == 'hull' and v['roster'] == cfg['roster_primary']:
            both, oa, orr, auto = v['_sets']
            lv = v['level']
            primary_lists[lv] = {
                'overlap': sorted(fmt(lv, k) for k in both),
                'auto_only': sorted(fmt(lv, k) for k in oa),
                'roster_only': [{'key': fmt(lv, k), 'species': sorted(x['species']), 'why': x['why']}
                                for k, x in sorted(orr.items(), key=lambda kv: fmt(lv, kv[0]))],
            }
            if lv == 'compound':
                primary_lists[lv]['auto_material_ids'] = {key_str(k): sorted(ids) for k, ids in sorted(auto['compound'].items())}
            primary_lists[lv]['tally'] = auto['tally']
    table = [{k: v[k] for k in v if k != '_sets'} for v in variants]
    return {
        'verdict': {'code': code, 'label': label, 'level': cfg['level_primary'], 'roster': cfg['roster_primary'],
                    'auto_only_n': p['auto_only'], 'threshold_equiv_max': cfg['verdict_equiv_max'],
                    'N_auto': p['N_auto'], 'scale': scale_label(p['N_auto'], cfg)},
        'primary_config': {'anions': cfg['anions_primary'], 'toxic': cfg['toxic'], 'stability': f"E_hull ≤ {cfg['ehull_tol']} eV/atom",
                           'roster': cfg['roster_primary'], 'level': cfg['level_primary']},
        'primary_lists': primary_lists,
        'variants': table,
        'mp_database_version': (meta or {}).get('mp_database_version'),
    }


def cmd_audit(d, out, root=ROOT):
    g = gate(root)
    card = load_card(root)
    cfg = machine_cfg(card)
    meta, docs = verify(d)
    species = {name: read_roster(Path(root) / p) for name, p in cfg['rosters'].items()}
    res = run_audit(d, cfg, species, meta=meta, docs=docs)
    sums = Path(d) / 'SHA256SUMS'
    res = {
        'what': 'S6 후보 나열 재현성 감사 — cascade 명단 대 MP 규칙 기반 안정 이원 화합물',
        'card': CARD, 'decision': g,
        'snapshot': {'dir': os.path.relpath(Path(d).resolve(), Path(root).resolve()), 'SHA256SUMS_sha256': sha256_file(sums),
                     'mp_database_version': meta['mp_database_version']},
        'rosters': {name: {'path': cfg['rosters'][name], 'sha256': sha256_file(Path(root) / cfg['rosters'][name]), 'n': len(sp)}
                    for name, sp in species.items()},
        'tool_sha256': sha256_file(Path(__file__)),
        'date': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        **res,
        '금지 (카드 5b 그대로)': card.get('5b_나와도_말하지_않을_것'),
        'citable': False,
    }
    Path(out).write_text(json.dumps(res, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    v = res['verdict']
    print(f"  판정 ({v['level']} · 명단 {v['roster']}): ③ {v['auto_only_n']} → {v['label']} · N_auto {v['N_auto']} ({v['scale']}) → {out}")


# ───────────────────────── 받기 (gabia) ─────────────────────────

def ua_patch(counter, session_cls=None):
    """requests.Session.request 마다 브라우저 UA 를 끼우고 그 수를 센다 (CLAUDE.md MP 절 · Cloudflare 1010)."""
    if session_cls is None:
        import requests
        session_cls = requests.Session
    orig = session_cls.request

    def req(self, method, url, *a, **kw):
        h = {k: v for k, v in (kw.pop('headers', None) or {}).items() if k.lower() != 'user-agent'}
        h['User-Agent'] = UA
        counter[0] += 1
        return orig(self, method, url, *a, headers=h, **kw)
    session_cls.request = req
    return orig


def _norm_doc(raw):
    g = raw.get if isinstance(raw, dict) else (lambda k, default=None: getattr(raw, k, default))
    out = {}
    for k in FIELDS:
        v = g(k, None)
        if k == 'material_id' and v is not None:
            v = str(v)
        elif k == 'elements' and v is not None:
            v = sorted(str(e.get('element', e) if isinstance(e, dict) else e) for e in v)
        elif k == 'composition_reduced' and v is not None:
            v = {str(e): float(n) for e, n in dict(v).items()}
        elif k in ('energy_above_hull',) and v is not None:
            v = float(v)
        elif k == 'nelements' and v is not None:
            v = int(v)
        out[k] = v
    return out


def cmd_fetch(out, rester_factory=None, counter=None, key=None):
    """규칙과 무관한 상위집합 · 계열 X 마다 한 번 · DB 판 · UA 고정 요청 수. 실패는 멈춤."""
    out = Path(out)
    if out.exists() and any(out.iterdir()):
        stop(f'{out} 가 비어 있지 않다 — 덮어쓰지 않는다')
    out.mkdir(parents=True, exist_ok=True)
    key = key or os.environ.get('MP_API_KEY') or os.environ.get('PMG_MAPI_KEY')
    if not key:
        stop('MP_API_KEY 가 없다')
    if counter is None:
        counter = [0]
    if rester_factory is None:
        ua_patch(counter)
        from mp_api.client import MPRester

        def rester_factory(k):
            return MPRester(k, use_document_model=False)
    meta = {'tool': 'tools/cascade/dopant_pool_audit.py fetch', 'tool_sha256': sha256_file(Path(__file__)),
            'date': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'anions': list(FETCH_ANIONS),
            'fields': list(FIELDS), 'counts': {}, 'missing_values': {}}
    try:
        from importlib.metadata import version
        meta['mp_api_version'] = version('mp-api')
    except Exception:  # noqa: BLE001 — 판 문자열은 기록만 (가짜 rester 일 때 없다)
        meta['mp_api_version'] = None
    with rester_factory(key) as r:
        meta['mp_database_version'] = str(r.get_database_version())
        search = r.materials.summary.search
        params = inspect.signature(search).parameters
        if 'num_elements' not in params or 'elements' not in params or 'fields' not in params:
            stop('summary.search 에 elements · num_elements · fields 매개변수가 없다 — 검색을 바꾸지 않고 멈춘다')
        extra = {}
        if 'include_gnome' in params:
            extra['include_gnome'] = False
        meta['search'] = {'elements': '[X]', 'num_elements': [2, 2], 'include_gnome': extra.get('include_gnome', '매개변수 없음'),
                          'deprecated_default': repr(params['deprecated'].default) if 'deprecated' in params else '매개변수 없음'}
        for x in FETCH_ANIONS:
            docs = search(elements=[x], num_elements=(2, 2), fields=list(FIELDS), **extra)
            nd = [_norm_doc(dd) for dd in docs]
            nd.sort(key=lambda dd: str(dd['material_id']))
            if not nd:
                stop(f'{x}: 결과가 비었다')
            for dd in nd:
                for k in FIELDS:
                    if dd[k] is None:
                        meta['missing_values'][k] = meta['missing_values'].get(k, 0) + 1
            (out / f'mp_binaries_{x}.json').write_text(json.dumps({'anion': x, 'n': len(nd), 'docs': nd}, ensure_ascii=False, indent=0) + '\n',
                                                     encoding='utf-8')
            meta['counts'][x] = len(nd)
            print(f'  {x}: 문서 {len(nd)}', flush=True)
    meta['ua_fixed_requests'] = counter[0]
    (out / 'meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    if counter[0] == 0:
        stop('UA 고정 요청 0 건 — UA 를 확인 못 해 무효로 둔다')
    print(f"  MP {meta['mp_database_version']} · UA 고정 요청 {counter[0]} 건 · 값 없는 필드 {meta['missing_values'] or '없음'}")


def write_sums(d):
    d = Path(d)
    names = ['meta.json'] + [f'mp_binaries_{x}.json' for x in FETCH_ANIONS]
    (d / 'SHA256SUMS').write_text(''.join(f'{sha256_file(d / n)}  {n}\n' for n in names), encoding='utf-8')


# ───────────────────────── selftest ─────────────────────────

def _doc(mid, comp, eh, dep=False, theo=False):
    els = sorted(comp)
    return {'material_id': mid, 'formula_pretty': ''.join(f'{e}{n if n > 1 else ""}' for e, n in comp.items()),
            'elements': els, 'nelements': len(els), 'composition_reduced': {e: float(n) for e, n in comp.items()},
            'energy_above_hull': eh, 'is_stable': (eh == 0.0) if eh is not None else None, 'deprecated': dep, 'theoretical': theo}


def _synthetic(d, docs_by_anion, dbv='2099.01.01', ua=3, sums=True):
    d = Path(d)
    d.mkdir(parents=True, exist_ok=True)
    for x in FETCH_ANIONS:
        lst = docs_by_anion.get(x, [])
        (d / f'mp_binaries_{x}.json').write_text(json.dumps({'anion': x, 'n': len(lst), 'docs': lst}), encoding='utf-8')
    meta = {'anions': list(FETCH_ANIONS), 'mp_database_version': dbv, 'ua_fixed_requests': ua,
            'counts': {x: len(docs_by_anion.get(x, [])) for x in FETCH_ANIONS}}
    (d / 'meta.json').write_text(json.dumps(meta), encoding='utf-8')
    if sums:
        write_sums(d)


def _base_docs():
    D = {x: [] for x in FETCH_ANIONS}
    D['O'] += [_doc('mp-1', {'Al': 2, 'O': 3}, 0.0), _doc('mp-2', {'Fe': 2, 'O': 3}, 0.0), _doc('mp-3', {'Fe': 3, 'O': 4}, 0.0),
               _doc('mp-4', {'Cr': 1, 'O': 3}, 0.08), _doc('mp-5', {'Cr': 2, 'O': 3}, 0.0), _doc('mp-6', {'Li': 2, 'O': 1}, 0.0),
               _doc('mp-7', {'Tc': 1, 'O': 2}, 0.0), _doc('mp-8', {'Pb': 1, 'O': 1}, 0.0), _doc('mp-9', {'S': 1, 'O': 2}, 0.0),
               _doc('mp-10', {'K': 2, 'O': 1}, None), _doc('mp-11', {'Ba': 1, 'O': 1}, 0.0, dep=True),
               _doc('mp-12', {'Cs': 11, 'O': 3}, 0.0, theo=True), _doc('mp-13', {'Ni': 1, 'O': 1}, 0.02),
               _doc('mp-14', {'Cl': 2, 'O': 1}, 0.0), _doc('mp-15', {'W': 1, 'O': 3}, 0.0), _doc('mp-16', {'Se': 1, 'O': 2}, 0.0)]
    D['F'] += [_doc('mp-20', {'Al': 1, 'F': 3}, 0.0), _doc('mp-21', {'Zr': 1, 'F': 4}, 0.0)]
    D['Cl'] += [_doc('mp-30', {'K': 1, 'Cl': 1}, 0.0), _doc('mp-14', {'Cl': 2, 'O': 1}, 0.0), _doc('mp-31', {'Ag': 1, 'Cl': 1}, 0.04)]
    D['Br'] += [_doc('mp-40', {'Ca': 1, 'Br': 2}, 0.0)]
    D['I'] += [_doc('mp-50', {'Na': 1, 'I': 1}, 0.0)]
    D['N'] += [_doc('mp-60', {'Ga': 1, 'N': 1}, 0.0), _doc('mp-61', {'Li': 3, 'N': 1}, 0.0)]
    D['S'] += [_doc('mp-70', {'As': 2, 'S': 3}, 0.0), _doc('mp-71', {'Mo': 1, 'S': 2}, 0.0)]
    return D


def _cfg(**kw):
    uni = ['Li', 'Be', 'B', 'Na', 'Mg', 'Al', 'Si', 'K', 'Ca', 'Sc', 'Ti', 'V', 'Cr', 'Mn', 'Fe', 'Co', 'Ni', 'Cu', 'Zn', 'Ga',
           'Ge', 'As', 'Rb', 'Sr', 'Y', 'Zr', 'Nb', 'Mo', 'Tc', 'Ru', 'Rh', 'Pd', 'Ag', 'Cd', 'In', 'Sn', 'Sb', 'Te', 'Cs', 'Ba',
           'La', 'Ce', 'Pr', 'Nd', 'Pm', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu', 'Hf', 'Ta', 'W', 'Re', 'Os',
           'Ir', 'Pt', 'Au', 'Hg', 'Tl', 'Pb', 'Bi']
    c = {'anions_primary': ['O', 'F', 'Cl', 'Br', 'I', 'N', 'S'], 'anions_variant': ['O', 'F', 'Cl'],
         'rosters': {'91': 'x', '47': 'y'}, 'roster_primary': '91', 'level_primary': 'pair',
         'host': ['Li', 'P', 'S', 'Cl', 'O', 'F'], 'radioactive': ['Tc', 'Pm'], 'toxic': ['Be', 'Cd', 'Hg', 'Tl', 'Pb', 'As'],
         'ehull_tol': 1e-6, 'ehull_sensitivity': [0.025, 0.05], 'verdict_equiv_max': 9, 'scale_range': [100, 1000], 'universe': uni}
    c.update(kw)
    return c


ROSTER91 = ['Al2O3', 'Al2O3+Clrich', 'Fe2O3', 'CrO3', 'Cr2O3', 'Li2O', 'AlF3', 'ZrF4', 'ZrCl4', 'CaBr2', 'NaI', 'GaN', 'Li3N',
            'As2S3', 'BaO', 'WO3+Clrich', 'MgO']
ROSTER47 = ['Al2O3', 'Fe2O3', 'CrO3', 'Cr2O3', 'Li2O', 'AlF3', 'ZrF4', 'BaO', 'WO3', 'MgO']


def selftest():
    ok, bad = [], []

    def check(name, cond):
        (ok if cond else bad).append(name)
        if not cond:
            print(f'  ✗ {name}')

    def raises(name, fn, needle):
        try:
            fn()
        except Stop as e:
            check(name, needle in str(e))
            if needle not in str(e):
                print(f'     (멈춤 문구가 다르다: {e})')
            return
        check(name, False)

    tmp = Path(tempfile.mkdtemp(prefix='s6_selftest_'))
    try:
        # 조성
        check('화학식 Ca3N2', parse_formula('Ca3N2') == {'Ca': 3, 'N': 2})
        raises('괄호 화학식은 멈춤', lambda: parse_formula('Ca(OH)2'), '못 푼다')
        check('Li2O2 → LiO (최대공약수)', key_str(reduce_comp({'Li': 2, 'O': 2})) == 'LiO')
        raises('소수 조성은 멈춤', lambda: reduce_comp({'Fe': 2.5, 'O': 3}), '정수 조성')
        check('+Clrich 접기', base_species('WO3+Clrich') == 'WO3')
        check('split_mx Cl2O → 둘 다 음이온', split_mx(['Cl', 'O'], set(FETCH_ANIONS)) == (None, None))

        # 스냅숏 · verify
        D = _base_docs()
        snap = tmp / 'snap'
        _synthetic(snap, D)
        meta, docs = verify(snap, quiet=True)
        check('verify 양성 · id 중복 제거 (mp-14 두 계열)', len(docs) == sum(len(v) for v in D.values()) - 1)
        for name, mut, needle in [
            ('DB 판 없음 → 무효', lambda d: _synthetic(d, D, dbv=''), 'DB 판'),
            ('UA 0 건 → 무효', lambda d: _synthetic(d, D, ua=0), 'UA 고정 요청'),
            ('계열 결과 빔 → 무효', lambda d: _synthetic(d, {**D, 'Br': []}), '비었다'),
            ('SHA256SUMS 없음 → 멈춤', lambda d: _synthetic(d, D, sums=False), 'SHA256SUMS 가 없다'),
        ]:
            dd = tmp / f'n_{len(ok) + len(bad)}'
            mut(dd)
            raises(name, lambda: verify(dd, quiet=True), needle)
        dd = tmp / 'n_dup'
        _synthetic(dd, {**D, 'F': D['F'] + [D['F'][0]]})
        raises('한 계열 안 id 중복 → 멈춤', lambda: verify(dd, quiet=True), '두 번')
        dd = tmp / 'n_sum'
        _synthetic(dd, D)
        (dd / 'mp_binaries_I.json').write_text((dd / 'mp_binaries_I.json').read_text() + ' ', encoding='utf-8')
        raises('SHA256SUMS 불일치 → 멈춤', lambda: verify(dd, quiet=True), '불일치')
        dd = tmp / 'n_dep'
        bad_dep = [dict(D['O'][0], deprecated=None)] + D['O'][1:]
        _synthetic(dd, {**D, 'O': bad_dep})
        raises('deprecated 값 없음 → 멈춤', lambda: verify(dd, quiet=True), 'deprecated 값이 없다')
        dd = tmp / 'n_field'
        nofield = [{k: v for k, v in D['O'][0].items() if k != 'theoretical'}] + D['O'][1:]
        _synthetic(dd, {**D, 'O': nofield})
        raises('필드 키 없음 → 멈춤', lambda: verify(dd, quiet=True), '필드 없음')

        # 규칙
        cfg = _cfg()
        a = auto_sets(docs, cfg, set(cfg['anions_primary']), cfg['ehull_tol'], True, False)
        pairs = a['pair']
        check('Al–O · Fe–O · Cr–O 안', {('Al', 'O'), ('Fe', 'O'), ('Cr', 'O')} <= pairs)
        check('Fe2O3 · Fe3O4 = 화합물 둘 · 쌍 하나', (('Fe', 2), ('O', 3)) in a['compound'] and (('Fe', 3), ('O', 4)) in a['compound'])
        check('호스트 Li 빠짐', ('Li', 'O') not in pairs and ('Li', 'N') not in pairs)
        check('방사성 Tc 빠짐', ('Tc', 'O') not in pairs)
        check('독성 Pb · As 빠짐 (기본)', ('Pb', 'O') not in pairs and ('As', 'S') not in pairs)
        check('비금속 S–O · Cl–O · Se–O 빠짐', ('S', 'O') not in pairs and ('Cl', 'O') not in a['pair'] and ('Se', 'O') not in pairs)
        check('E_hull 없음 (K2O) 은 안정 아님 · 따로 셈', ('K', 'O') not in pairs and a['tally']['ehull_none'] == 1)
        check('deprecated (BaO) 빠짐', ('Ba', 'O') not in pairs and a['tally']['deprecated'] == 1)
        check('metastable NiO (0.02) 기본에서 빠짐', ('Ni', 'O') not in pairs)
        a2 = auto_sets(docs, cfg, set(cfg['anions_primary']), 0.025, True, False)
        check('NiO 는 ≤0.025 변형에 들어옴', ('Ni', 'O') in a2['pair'])
        a3 = auto_sets(docs, cfg, set(cfg['anions_primary']), cfg['ehull_tol'], False, False)
        check('독성 끈 변형에 Pb–O · As–S', ('Pb', 'O') in a3['pair'] and ('As', 'S') in a3['pair'])
        a4 = auto_sets(docs, cfg, set(cfg['anions_primary']), cfg['ehull_tol'], True, True)
        check('ICSD 변형에서 theoretical Cs11O3 빠짐', ('Cs', 'O') in pairs and ('Cs', 'O') not in a4['pair'])
        a5 = auto_sets(docs, cfg, set(cfg['anions_variant']), cfg['ehull_tol'], True, False)
        check('셋 계열 변형에 Ca–Br · Ga–N 없음', ('Ca', 'Br') not in a5['pair'] and ('Ga', 'N') not in a5['pair'] and ('K', 'Cl') in a5['pair'])

        # 비교 · ④ 이유
        res = run_audit(snap, cfg, {'91': ROSTER91, '47': ROSTER47}, meta=meta, docs=docs)
        L = res['primary_lists']
        ro = {x['key']: x for x in L['compound']['roster_only']}
        check('④ CrO3 = hull 위 아님 (0.080)', 'CrO3' in ro and 'hull 위가 아님' in ro['CrO3']['why'] and '0.080' in ro['CrO3']['why'])
        check('④ Li2O = 호스트', 'Li2O' in ro and '호스트' in ro['Li2O']['why'])
        check('④ As2S3 = 독성', 'As2S3' in ro and '독성' in ro['As2S3']['why'])
        check('④ ZrCl4 = 스냅숏에 없음', 'ZrCl4' in ro and '없음' in ro['ZrCl4']['why'])
        check('④ BaO = deprecated 뿐 → 스냅숏에 없음 쪽', 'BaO' in ro and '같은 조성 없음' in ro['BaO']['why'])
        check('④ MgO = 스냅숏에 없음', 'MgO' in ro)
        check('② 겹침에 Al2O3 · Fe2O3 · AlF3', {'Al2O3', 'Fe2O3', 'AlF3'} <= set(L['compound']['overlap']))
        check('+Clrich 접어 Al2O3 한 번', L['compound']['overlap'].count('Al2O3') == 1)
        check('③ 화합물에 Fe3O4 · KCl · Cs11O3', {'Fe3O4', 'KCl', 'Cs11O3'} <= set(L['compound']['auto_only']))
        check('③ 쌍에 Fe–O 없음 (쌍은 덮였다)', 'Fe–O' not in L['pair']['auto_only'] and 'K–Cl' in L['pair']['auto_only'])
        rp = {x['key']: x for x in L['pair']['roster_only']}
        check('④ 쌍 Zr–Cl = 쌍에 hull 위 없음', 'Zr–Cl' in rp and '쌍에 hull 위 화합물 없음' in rp['Zr–Cl']['why'])
        check('Cr–O 쌍은 겹침 (Cr2O3 hull 위)', 'Cr–O' in L['pair']['overlap'])
        v47 = [v for v in res['variants'] if v['anions'] == '3' and v['roster'] == '47' and v['level'] == 'pair'
               and v['toxic_excluded'] and v['stability'] == 'hull']
        check('변형 표 (셋 계열 · 47 · 쌍) 한 줄', len(v47) == 1)
        check('변형 표 줄 수 = 2×2×4×2×3', len(res['variants']) == 2 * 2 * 4 * 2 * 3)
        n3 = res['verdict']['auto_only_n']
        check('판정 단계 = 쌍 · ③ 수 일치', n3 == len(L['pair']['auto_only']))
        check('판정 9 → 동치', verdict_label(9, cfg)[0] == 'equiv')
        check('판정 10 → 누락', verdict_label(10, cfg)[0] == 'gap')
        check('규모 99 → 범위 밖 · 100 → 확인', scale_label(99, cfg).startswith('범위 밖') and scale_label(100, cfg) == '10²–10³ 확인')

        # gate
        groot = tmp / 'g'
        (groot / 'db' / 'governance').mkdir(parents=True)
        (groot / Path(CARD).parent).mkdir(parents=True, exist_ok=True)
        (groot / CARD).write_text('{"x": 1}\n', encoding='utf-8')
        csha = sha256_file(groot / CARD)

        def wdec(state, sha=csha, card=CARD, n=1):
            items = [{'id': DECISION, 'decision_state': state, 'card': card, 'card_sha256': sha}] * n
            (groot / DECISIONS).write_text(json.dumps({'decisions': items}), encoding='utf-8')
        wdec('active')
        check('gate 양성 (active · 해시 같음)', gate(groot)['state'] == 'active')
        wdec('proposed')
        raises('gate: proposed → 멈춤', lambda: gate(groot), 'active 가 아니다')
        wdec('active', sha='0' * 64)
        raises('gate: 카드 해시 다름 → 멈춤', lambda: gate(groot), '카드 sha256')
        wdec('active', n=0)
        raises('gate: 결정 없음 → 멈춤', lambda: gate(groot), '0 건')
        wdec('active', card='db/properties/other.json')
        raises('gate: 다른 카드 → 멈춤', lambda: gate(groot), 'card 가')

        # machine 칸 대조 (진짜 카드)
        real = load_card()
        mc = machine_cfg(real)
        check('진짜 카드 machine 칸 읽힘 · 원소 67', len(mc['universe']) == 67)
        check('selftest 원소 목록 = 카드 목록', sorted(_cfg()['universe']) == sorted(mc['universe']))
        broken = json.loads(json.dumps(real))
        broken[MACHINE_KEY]['toxic'] = ['Be', 'Cd']
        raises('카드 독성 목록 ≠ machine → 멈춤', lambda: machine_cfg(broken), '독성 목록')
        broken = json.loads(json.dumps(real))
        broken[MACHINE_KEY]['anions_primary'] = ['O', 'F', 'Cl']
        raises('카드 기본 계열 ≠ machine → 멈춤', lambda: machine_cfg(broken), '기본 계열')

        # 받기 (가짜 MP)
        class FakeSummary:
            def __init__(self, data, ctr, bump):
                self.data, self.ctr, self.bump = data, ctr, bump

            def search(self, elements=None, num_elements=None, fields=None, include_gnome=True, deprecated=False):
                if self.bump:
                    self.ctr[0] += 1
                return [dict(d) for d in self.data.get(elements[0], [])]

        class FakeRester:
            def __init__(self, data, ctr, bump=True):
                self.materials = type('M', (), {})()
                self.materials.summary = FakeSummary(data, ctr, bump)

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def get_database_version(self):
                return '2099.01.01'
        ctr = [0]
        fo = tmp / 'fetch_ok'
        cmd_fetch(fo, rester_factory=lambda k: FakeRester(D, ctr), counter=ctr, key='dummy')
        write_sums(fo)
        m2, d2 = verify(fo, quiet=True)
        check('fetch → verify 왕복 (가짜 MP)', m2['ua_fixed_requests'] == 7 and m2['search']['include_gnome'] is False and len(d2) == len(docs))
        ctr = [0]
        raises('fetch: UA 0 건 → 멈춤', lambda: cmd_fetch(tmp / 'fetch_noua', rester_factory=lambda k: FakeRester(D, ctr, bump=False),
                                                          counter=ctr, key='dummy'), 'UA 고정 요청 0 건')
        ctr = [0]
        raises('fetch: 계열 빈 결과 → 멈춤', lambda: cmd_fetch(tmp / 'fetch_empty', rester_factory=lambda k: FakeRester({**D, 'I': []}, ctr),
                                                            counter=ctr, key='dummy'), '비었다')
        raises('fetch: 키 없음 → 멈춤', lambda: cmd_fetch(tmp / 'fetch_nokey', rester_factory=lambda k: FakeRester(D, [0]), counter=[0], key=''), 'MP_API_KEY')
        raises('fetch: 비어 있지 않은 폴더 → 멈춤', lambda: cmd_fetch(fo, rester_factory=lambda k: FakeRester(D, [0]), counter=[0], key='dummy'), '비어 있지 않다')

        class OldSummary(FakeSummary):
            def search(self, elements=None, nelements=None, fields=None):
                return []
        class OldRester(FakeRester):
            def __init__(self):
                self.materials = type('M', (), {})()
                self.materials.summary = OldSummary({}, [0], True)
        raises('fetch: num_elements 매개변수 없음 → 멈춤', lambda: cmd_fetch(tmp / 'fetch_old', rester_factory=lambda k: OldRester(), counter=[0], key='dummy'),
               'num_elements')

        # UA 끼우기
        class FakeSession:
            def request(self, method, url, *a, **kw):
                return kw.get('headers')
        c = [0]
        ua_patch(c, session_cls=FakeSession)
        h = FakeSession().request('GET', 'https://x', headers={'user-agent': 'python-requests/2', 'X-API-KEY': 'k'})
        check('UA 끼우기 · 원래 UA 지움 · 다른 머리 유지 · 셈', h.get('User-Agent') == UA and 'user-agent' not in h and h.get('X-API-KEY') == 'k' and c[0] == 1)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    n = len(ok) + len(bad)
    print(f'selftest: {len(ok)}/{n}')
    return 0 if not bad else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--selftest', action='store_true')
    sub = ap.add_subparsers(dest='cmd')
    f = sub.add_parser('fetch')
    f.add_argument('--out', required=True)
    v = sub.add_parser('verify')
    v.add_argument('dir')
    v.add_argument('--no-sums', action='store_true', help='받은 직후 (SHA256SUMS 쓰기 전)')
    s = sub.add_parser('sums')
    s.add_argument('dir')
    a = sub.add_parser('audit')
    a.add_argument('dir')
    a.add_argument('--out', default=str(ROOT / OUT_DEFAULT))
    args = ap.parse_args()
    try:
        if args.selftest:
            return selftest()
        if args.cmd == 'fetch':
            cmd_fetch(args.out)
        elif args.cmd == 'verify':
            verify(args.dir, require_sums=not args.no_sums)
        elif args.cmd == 'sums':
            write_sums(args.dir)
            verify(args.dir)
        elif args.cmd == 'audit':
            cmd_audit(args.dir, args.out)
        else:
            ap.print_help()
            return 2
    except Stop as e:
        print(f'⛔ {e}')
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
