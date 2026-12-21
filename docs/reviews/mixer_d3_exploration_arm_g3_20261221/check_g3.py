#!/usr/bin/env python3
"""G3 정적 계약 대조 — 믹서 precal 지도 R1_B3 짝 (11-09 후보 자산).

DEVELOPMENT_DATA_ONLY · NOT_A_VERDICT — 개발 자료 · 런 0 · 결과 0 · 등록 전 · 실행 승인 아님.

기존 코드의 검사만 부른다 (새 문턱 없음 · 줄 번호 = 이 폴더 README §1):
  생성기 선행 검사 — scripts/make_mixer_deck.py: dens_table · gm_arm · register_arm · stiffened_e ·
    ced_matrix → ced_matrix_geomean → _assert_ceiling_pairwise (soft 영률) ·
    ced_for_deck → hold_bo_pairwise_matrix → _assert_ceiling_pairwise (경화 영률) ·
    _insert_seed (insA · insB) · _require_dens_gen · _dt_k · 층상 삽입 assert · resolve_rpm
  고정 레시피 — scripts/mixer_precal_prepare.py validate_case (덱 · 메타 = 오늘 재생성 + read_d2 PASS)
  실행 덱 되읽기 — scripts/mixer_deck_readback.py read_d2 (인쇄 토큰으로 쌍별 정적 겹침 · Bo · 기하평균 힘)
  짝 — scripts/mixer_deck_diff.py diff_d2_decks (비코팅 ρ → 코팅 1 · 쌍별 F0 비)
값은 화면에만 쓴다 (파일 쓰기 · 신호 · 망 · 스레드 없음).  층상 삽입 높이만 생성기 식 (deck() 안 지역 변수) 을
그대로 옮겨 값을 다시 내고, 덱에 찍힌 region 토큰과 대조한다.

  PYTHONDONTWRITEBYTECODE=1 python3 -B docs/reviews/mixer_d3_exploration_arm_g3_20261221/check_g3.py
  … --modules <관측기 폴더> --label observer   # scripts/ 8 + 커밋 974181de3 의 make_mixer_resume.py
"""
import argparse
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
CASES = ('PRECAL_R1_B3_U', 'PRECAL_R1_B3_C')
MODS = ('make_mixer_deck', 'mixer_deck_readback', 'mixer_deck_diff', 'mixer_precal_prepare', 'make_mixer_resume')
TMP_ARM = 'G3CHECK_TMP'
RESULTS = []


def _sha(b):
    return hashlib.sha256(b).hexdigest()


def _rel(path):
    path = os.path.abspath(path)
    return os.path.relpath(path, ROOT) if path.startswith(ROOT + os.sep) else '<outside repo>'


def check(tag, ok, text):
    RESULTS.append((tag, bool(ok)))
    print(f"[{tag}] {'PASS' if ok else 'FAIL'} · {text}".rstrip())


def _gate(fn):
    """기존 fail-closed 함수 하나를 부른다 → (값, None) 또는 (None, 거부 글)."""
    try:
        return fn(), None
    except (SystemExit, AssertionError, ValueError) as exc:
        return None, f'{type(exc).__name__}: {exc}'


def _overlaps(gen, M, d, E):
    names = list(gen.TYPES) + [gen.WALL]
    rows = []
    for i in range(len(names)):
        for j in range(i, len(names)):
            if names[i] == gen.WALL and names[j] == gen.WALL:
                continue
            rows.append((f'{names[i]}-{names[j]}', gen.pair_overlap(M[i][j], names[i], names[j], d, E)))
    return rows


def generator_checks(gen, prep, case, meta, deck_text):
    role, bo, revs = prep._case(case)
    tag = case[-1]
    with prep._LOCK:                                   # prep._generate 와 같은 잠금 · 전역 TYPES · ARMS 를 되돌린다
        old_types, registered = gen.TYPES, False
        try:
            gen.set_phases(prep.PHASES)
            gamma = {p: (1. if p == 'SE' or role == 'C' else .1) for p in prep.PHASES}
            dens, why = _gate(lambda: gen.dens_table('lab20261014'))
            check(f'{tag}-A1', why is None, f'dens_table lab20261014 → {dens if why is None else why}')
            gw = gen.gm_wall_from_ncm(.1)
            arm, why = _gate(lambda: gen.gm_arm(gamma, gamma_wall=gw, bo_se=bo, rho_uncoated_ncm=.1))
            check(f'{tag}-A2', why is None,
                  f'gm_arm γ {gamma} · γ_W/γ_SE {gw!r} (= 0.0256 × ρ 0.1 · 규칙과 정확히 같음) · bo_se {bo!r} · '
                  f'wall_rule {arm.get("wall_rule") if arm else why}')
            if arm is None:
                return
            _, why = _gate(lambda: gen.register_arm(TMP_ARM, arm))
            registered = why is None
            check(f'{tag}-A3', registered, f'register_arm (이름 꼴 · 덮어쓰기 없음 · gm_arm 사전) {why or "OK"}')
            E, why = _gate(lambda: gen.stiffened_e(20.))
            check(f'{tag}-A4', why is None and float(f"{E['SE']:.4g}") == E['SE'] == 2e8,
                  f"stiffened_e(20) SE 영률 {E['SE']!r} Pa · 덱 인쇄 .4g = {E['SE']:.4g} (정확히 같아야)" if E else why)
            p = gen.plan(100000, cgf=151.4, stiffen_se=20., dens_gen='lab20261014')
            M_soft, why = _gate(lambda: gen.ced_matrix(TMP_ARM, p['d'], dens=gen._dens_of(p)))
            if M_soft is None:
                check(f'{tag}-A5', False, f'soft 행렬 천장 거부 {why}')
                return
            soft = _overlaps(gen, M_soft, p['d'], gen.E_PHASE)
            mx = max(soft, key=lambda r: r[1])
            check(f'{tag}-A5', mx[1] <= gen.OVL_CEILING * (1 + 1e-9),
                  f"soft (E SE {gen.E_PHASE['SE']:g}) δ0/min r ≤ OVL_CEILING {gen.OVL_CEILING:g}×(1+1e-9) · 최대 {mx[0]} "
                  f'{mx[1] * 100:.6f} % · ' + ' · '.join(f'{n} {v * 100:.6f} %' for n, v in soft))
            res, why = _gate(lambda: gen.ced_for_deck(p, TMP_ARM, hold_bo_pairwise=True))
            if res is None:
                check(f'{tag}-A6', False, f'경화 행렬 천장 거부 {why}')
                return
            _, M_new, _ = res
            stiff = _overlaps(gen, M_new, p['d'], p['E'])
            mx = max(stiff, key=lambda r: r[1])
            rows = gen.stiffness_rows(p['d'], M_soft, M_new, gen.E_PHASE, p['E'])
            ratios = [r['F0_ratio'] for r in rows if r['F0_ratio'] is not None]
            check(f'{tag}-A6', mx[1] <= gen.OVL_CEILING * (1 + 1e-9),
                  f"경화 (E SE {p['E']['SE']:g} · hold_bo_pairwise) δ0/min r 최대 {mx[0]} {mx[1] * 100:.6f} % · "
                  + ' · '.join(f'{n} {v * 100:.6f} %' for n, v in stiff)
                  + f' · 쌍별 F0 비 (경화/soft) {min(ratios):.15f}–{max(ratios):.15f}')
            s1, why1 = _gate(lambda: gen._insert_seed(meta['seed'], 'insA'))
            s2, why2 = _gate(lambda: gen._insert_seed(gen._next_prime(meta['seed'] + 2), 'insB'))
            check(f'{tag}-A7', why1 is None and why2 is None and s1 == 32452843,
                  f'_insert_seed insA {s1} · insB = _next_prime(seed+2) {s2} (1…2³¹−1 · 소수) {why1 or ""}{why2 or ""}')
            _, why = _gate(lambda: gen._require_dens_gen(TMP_ARM, p))
            check(f'{tag}-A8', why is None, f"_require_dens_gen (dens_gen {p['dens_gen']} · wall_rule · ρ 다시 검사) {why or 'OK'}")
            k, why = _gate(lambda: gen._dt_k(1.))
            check(f'{tag}-A9', k == 1, f'_dt_k(dt_factor 1) → k {k} {why or ""}')
            # 층상 삽입 높이 — deck() 지역 변수 식 그대로 (README §1 표의 줄)
            d = p['d']
            a_t = tuple(t for t in gen.TYPES if t.startswith('AM_'))
            v_am = sum(p['n'][t] * (math.pi / 6) * d[t] ** 3 for t in a_t)
            area = v_am / 0.60 / p['L']
            lo, hi = 0.0, 2 * math.pi
            for _ in range(60):
                th = 0.5 * (lo + hi)
                if th - math.sin(th) < 2 * area / p['R'] ** 2:
                    lo = th
                else:
                    hi = th
            z_top = -p['R'] + p['R'] * (1 - math.cos(th / 2))
            z_lo, z_hi = z_top + d['AM_P'], 0.78 * p['R']
            region = [ln.split() for ln in deck_text.split('\n') if ln.startswith('region ins_hi block ')]
            printed = len(region) == 1 and region[0][7:9] == [f'{z_lo:.6g}', f'{z_hi:.6g}']
            check(f'{tag}-A10', z_hi - z_lo > 4 * d['SE'] and printed,
                  f"층상 SE 층 높이 z_hi−z_lo {(z_hi - z_lo) * 1e3:.6f} mm > 4·d_SE {4 * d['SE'] * 1e3:.6f} mm "
                  f"(비 {(z_hi - z_lo) / (4 * d['SE']):.3f}) · 덱 region 토큰 {region[0][7:9] if region else None} 와 같음 {printed}")
            rpm = gen.resolve_rpm(p['R'], fr=.0827)
            fr = gen.fr_of(rpm, p['R'])
            check(f'{tag}-A11', rpm == meta['rpm'],
                  f'resolve_rpm(fr 0.0827) = 유도 rpm {rpm!r} (= 메타 rpm) · Fr {fr:.6f} · 밴드 검사는 rpm 을 줄 때만 돈다 '
                  f'(이 레시피는 안 돈다 · 참고 FR_BAND {gen.FR_BAND} 안 = {gen.FR_BAND[0] <= fr <= gen.FR_BAND[1]})')
        finally:
            if registered:
                gen.ARMS.pop(TMP_ARM, None)
            gen.TYPES = old_types


def main(argv=None):
    ap = argparse.ArgumentParser(description='G3 static contract check for the R1_B3 pair; prints only, writes nothing')
    ap.add_argument('--modules', default=os.path.join(ROOT, 'scripts'))
    ap.add_argument('--label', default='scripts/')
    ap.add_argument('--assets', default=os.path.join(ROOT, 'docs', 'reviews', 'mixer_inactive_preparation_20261109',
                                                     'candidate', 'candidate_assets'))
    a = ap.parse_args(argv)
    sys.dont_write_bytecode = True
    mod_dir = os.path.abspath(a.modules)
    sys.path.insert(0, mod_dir)
    import make_mixer_deck as gen
    import mixer_deck_readback as rb
    import mixer_deck_diff as diff
    import mixer_precal_prepare as prep
    print('DEVELOPMENT_DATA_ONLY NOT_A_VERDICT — mixer precal map D3 · G3 static contract · R1_B3 pair (11-09 candidate assets)')
    print(f'python {sys.version.split()[0]} · modules = {a.label} · assets = {_rel(a.assets)}')
    for m in MODS:
        mod = sys.modules[m]
        same_dir = os.path.dirname(os.path.abspath(mod.__file__)) == mod_dir
        with open(mod.__file__, 'rb') as f:
            print(f'  module {m}.py sha256 {_sha(f.read())} · from modules folder {same_dir}')
        if not same_dir:
            check('M0', False, f'{m} imported outside the modules folder')
    loaded = {}
    for case in CASES:
        with open(os.path.join(a.assets, case, 'in.mixer'), 'rb') as f:
            deck = f.read()
        with open(os.path.join(a.assets, case, 'deck_meta.json'), 'rb') as f:
            raw = f.read()
        meta = json.loads(raw)
        loaded[case] = (deck, meta)
        print(f'  asset {case}/in.mixer sha256 {_sha(deck)} ({len(deck)} B) · deck_meta.json sha256 {_sha(raw)} ({len(raw)} B)')
    for case in CASES:
        deck, meta = loaded[case]
        tag = case[-1]
        print(f'--- {case}')
        generator_checks(gen, prep, case, meta, deck.decode('utf-8'))
        binding, why = _gate(lambda: prep.validate_case(case, deck, meta))
        check(f'{tag}-B', why is None and binding['registered'] is None and binding['execution_authorized'] is False,
              'validate_case → ' + ('STATIC_VALID (덱 · 메타 = 오늘 재생성 · read_d2 PASS · registered null · '
                                    'execution_authorized false)' if why is None else why))
        r = rb.read_d2(deck, meta)
        ok = r['verdict'] == 'PASS'
        rows = r.get('pairs', [])
        mx = max(rows, key=lambda x: x['overlap_fraction']) if rows else ('-', float('nan'))
        check(f'{tag}-C', ok,
              f"read_d2 {r['verdict']} {r['failures'] or ''}· 인쇄 SE Bo {r.get('Bo_SE')!r} vs bo_se {r.get('bo_se')!r} "
              f"(상대 {rb.D2_FORCE_REL:g}) · 쌍별 정적 겹침 ≤ 0.01×(1+{rb.D2_FORCE_REL:g}) 최대 "
              f"{mx['pair'] if rows else '-'} {mx['overlap_fraction'] * 100 if rows else float('nan'):.6f} % · "
              + ' · '.join(f"{x['pair']} {x['overlap_fraction'] * 100:.6f} %" for x in rows))
    (du, mu), (dc, mc) = loaded[CASES[0]], loaded[CASES[1]]
    res = diff.diff_d2_decks(du, dc, mu, mc)
    worst = max((abs(t['ratio'] / t['rule'] - 1) for t in res['table']), default=float('nan'))
    print('--- pair')
    check('P-D', res['verdict'] == 'PASS',
          f"diff_d2_decks {res['verdict']} {res['failures'] or ''}· F0 비 C/U vs 규칙 √(γ비 곱) (상대 {rb.TOL['f0_ratio']:g}) "
          f'최대 상대 차 {worst:.3e} · ' + ' · '.join(f"{t['pair']} {t['ratio']:.9f}/{t['rule']:.9f}" for t in res['table']))
    n_pass = sum(ok for _, ok in RESULTS)
    print(f'G3 static checks: {n_pass}/{len(RESULTS)} PASS (개발 자료 · 판정 아님 · 동적 계약은 런 뒤 · 이 도구 밖)')
    return 0 if n_pass == len(RESULTS) else 2


if __name__ == '__main__':
    raise SystemExit(main())
