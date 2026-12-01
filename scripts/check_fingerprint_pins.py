#!/usr/bin/env python3
"""지문 대조 검사 — 빠른 점검 (몇 초).  1저자 12-01 A안 ②.

무엇: 지문으로 묶인 파일 묶음이 바뀌었는데 등록 문서에 새 지문이 선언되지 않은 상태를, 2 시간 게이트 전에 잡는다.

v1 범위 = 봉인 32 파일 (`scripts/run_network_194_parallel.py` 의 CODE_FILES · code_fp) ↔ 194 · 보충 20 등록 문서의
활성 §3 `code_fp` · 대기 선언 `code_fp_pending`.  이 꼴이 SELF-197 이다 (11-24 · 봉인 파일 webapp/app.py 를 고치고 대기 선언을
빠뜨림 → 게이트 3 조각의 supp20_input_receipt --selftest S0 가 2 시간 뒤에 잡았다).

판정 규칙 = 그 selftest 의 fp_state · s0b_fp 와 같다:
  registered = 체크아웃 지문 = 등록 §3 · 대기 선언 없음
  pending    = 대기 선언 하나 · 체크아웃 지문 = 대기 ≠ 등록 §3
  undeclared = 그 밖 → 실패.  고칠 것 = 두 등록 문서에 `code_fp_pending <새 지문>` 선언 (§9 개정 꼴) 또는 봉인 파일을 되돌림
  registered 인데 대기 선언이 남음 → 실패 (비준 · 재등록은 대기 선언을 지운다)
  두 등록 문서의 (§3 · 대기) 값이 다름 → 실패 (보충 §3 = 194 와 같은 한 봉인)
등록 값 읽기 = `supp20_input_receipt.registration_values` (같은 함수 · 사본 금지) · 지문 = `run_network_194_parallel.code_fp(code_hashes())`.

⚠ v1 범위 밖 (전체 게이트 몫 그대로): Rint 봉인 · 언로딩 키트 봉인 · 믹서 재봉인 · 그 밖 sha256 핀.

쓰는 법:
  python3 scripts/check_fingerprint_pins.py            # 이 리포 · rc 0 = 통과 · rc 1 = 실패
  python3 scripts/check_fingerprint_pins.py --json     # 결과 JSON
  python3 scripts/check_fingerprint_pins.py --selftest # 가짜 값 시험 (+ 리포가 있으면 실물 한 번)
"""
import argparse
import json
import os
import subprocess
import sys

REG_SUPP20 = 'docs/reviews/lhs_network_batch_registration_20261012_supp20.md'
REG_194 = 'docs/reviews/lhs_network_batch_registration_20261007_g2.md'
DEFAULT_BASE = 'origin/claude/stoic-knuth-NObVQ'


def _h12(x):
    return f'{x[:12]}…' if x else str(x)


def fp_state(vals, now):
    """(상태, 사유) — vals = registration_values 의 dict (code_fp · code_fp_pending) · now = 체크아웃 code_fp."""
    r_, p_ = vals.get('code_fp'), vals.get('code_fp_pending')
    if not r_:
        return 'undeclared', '등록 §3 code_fp 를 못 읽었다 (값 없음 또는 둘 이상)'
    if now is not None and now == r_:
        if p_ is not None:
            return 'undeclared', f'체크아웃 = 등록 §3 인데 대기 선언 {_h12(p_)} 이 남았다 (비준 · 재등록은 대기 선언을 지운다)'
        return 'registered', ''
    if p_ and p_ != r_ and now == p_:
        return 'pending', ''
    return 'undeclared', (f'체크아웃 지문 {_h12(now)} ≠ 등록 §3 {_h12(r_)} · 대기 선언 '
                          + (f'{_h12(p_)} ≠ 체크아웃 (다른 코드)' if p_ else '없음'))


def evaluate(now, regs):
    """regs = {이름: (vals, probs)} → dict(ok, items).  probs 중 '등록 문서 code_fp' 로 시작하는 것만 본다 (다른 칸 문제는 이 검사 밖)."""
    items, ok = [], True
    pairs = set()
    for name, (vals, probs) in regs.items():
        fp_probs = [str(x) for x in (probs or []) if str(x).startswith('등록 문서 code_fp')]
        st, why = fp_state(vals, now)
        good = st in ('registered', 'pending') and not fp_probs
        ok = ok and good
        items.append(dict(registration=name, state=st, why=why, code_fp=vals.get('code_fp'),
                          code_fp_pending=vals.get('code_fp_pending'), problems=fp_probs, ok=good))
        pairs.add((vals.get('code_fp'), vals.get('code_fp_pending')))
    agree = len(pairs) <= 1
    if not agree:
        ok = False
    return dict(ok=ok, now=now, agree=agree, items=items)


def changed_sealed(root, base, code_files):
    """base 끝 ↔ HEAD + 작업 트리에서 바뀐 봉인 파일 (정보용 · 실패 판정에 안 씀)."""
    names = set()
    for args in (['diff', '--name-only', f'{base}...HEAD'], ['diff', '--name-only', 'HEAD']):
        try:
            out = subprocess.run(['git', '-C', root] + args, capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            return None
        if out.returncode != 0:
            return None
        names |= {ln.strip() for ln in out.stdout.splitlines() if ln.strip()}
    return sorted(n for n in names if n in set(code_files))


def real_run(root, base):
    sys.path.insert(0, os.path.join(root, 'scripts'))
    import run_network_194_parallel as NP          # noqa: E402  (봉인 집합 · 지문 정본)
    import supp20_input_receipt as S               # noqa: E402  (등록 값 읽기 정본)
    now = NP.code_fp(NP.code_hashes(root=None if os.path.realpath(root) == os.path.realpath(str(NP.ROOT)) else root))
    regs = {}
    for rel in (REG_194, REG_SUPP20):
        regs[rel] = S.registration_values(reg_doc=os.path.join(root, rel))
    res = evaluate(now, regs)
    res['changed_sealed_files'] = changed_sealed(root, base, list(NP.CODE_FILES))
    res['scope'] = 'v1: 봉인 32 파일 ↔ 194 · 보충 20 등록 (그 밖 핀 = 전체 게이트)'
    return res


def selftest():
    A, B, C = 'a' * 64, 'b' * 64, 'c' * 64
    n_ok = n_fail = 0

    def chk(name, cond):
        nonlocal n_ok, n_fail
        print(('  PASS  ' if cond else '  FAIL  ') + name)
        if cond:
            n_ok += 1
        else:
            n_fail += 1

    two = lambda v: {'194': (dict(v), []), 'supp20': (dict(v), [])}  # noqa: E731
    chk('T1 registered (체크아웃 = 등록 §3 · 대기 없음) → 통과', evaluate(A, two({'code_fp': A}))['ok'] is True)
    chk('T2 pending (대기 하나 · 체크아웃 = 대기 ≠ 등록) → 통과', evaluate(B, two({'code_fp': A, 'code_fp_pending': B}))['ok'] is True)
    r3 = evaluate(B, two({'code_fp': A}))
    chk('T3 undeclared (체크아웃 ≠ 등록 · 대기 없음 = SELF-197 꼴) → 실패 · 사유에 "대기 선언 없음"',
        r3['ok'] is False and all(i['state'] == 'undeclared' and '없음' in i['why'] for i in r3['items']))
    chk('T4 대기 선언이 있어도 체크아웃 ≠ 대기 (다른 코드) → 실패', evaluate(C, two({'code_fp': A, 'code_fp_pending': B}))['ok'] is False)
    chk('T5 registered 인데 대기 선언이 남음 → 실패', evaluate(A, two({'code_fp': A, 'code_fp_pending': B}))['ok'] is False)
    r6 = evaluate(B, {'194': ({'code_fp': A, 'code_fp_pending': B}, []), 'supp20': ({'code_fp': B}, [])})
    chk('T6 두 등록 문서 값이 다름 → 실패 (agree False)', r6['ok'] is False and r6['agree'] is False)
    chk('T7 등록 §3 을 못 읽음 (None) → 실패', evaluate(A, two({'code_fp': None}))['ok'] is False)
    r8 = evaluate(A, {'194': ({'code_fp': A}, ['등록 문서 code_fp — 값이 둘 이상']), 'supp20': ({'code_fp': A}, [])})
    chk('T8 등록 code_fp 문제 (값 둘) 가 있으면 → 실패', r8['ok'] is False)
    r9 = evaluate(A, {'194': ({'code_fp': A}, ['등록 문서 harvest_pin — 자리 없음']), 'supp20': ({'code_fp': A}, [])})
    chk('T9 code_fp 와 무관한 칸 문제는 이 검사 밖 → 통과', r9['ok'] is True)
    chk('T10 체크아웃 지문 None (계산 실패) → 실패', evaluate(None, two({'code_fp': A}))['ok'] is False)
    chk('T11 대기 = 등록 (모순 선언) · 체크아웃 = 둘 → 실패', evaluate(A, two({'code_fp': A, 'code_fp_pending': A}))['ok'] is False)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if all(os.path.exists(os.path.join(root, p)) for p in (REG_194, REG_SUPP20, 'scripts/run_network_194_parallel.py')):
        try:
            real = real_run(root, DEFAULT_BASE)
            chk(f'T12 실물 한 번 (이 리포) — 상태 {[i["state"] for i in real["items"]]} · 판정 {real["ok"]}',
                all(i['state'] in ('registered', 'pending', 'undeclared') for i in real['items']))
        except Exception as e:  # pragma: no cover
            chk(f'T12 실물 한 번 — 예외 {type(e).__name__}: {e}', False)
    else:
        print('  SKIP  T12 실물 (리포 파일 없음)')
    print(f'{n_ok} PASS · {n_fail} FAIL')
    return 0 if n_fail == 0 else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description='지문 대조 검사 (빠른 점검) — 봉인 32 파일 지문 ↔ 194 · 보충 20 등록 선언')
    ap.add_argument('--root', default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))), help='리포 뿌리 (기본 = 이 파일의 리포)')
    ap.add_argument('--base', default=DEFAULT_BASE, help='바뀐 봉인 파일을 셀 기준 ref (정보용)')
    ap.add_argument('--json', action='store_true', help='결과를 JSON 으로')
    ap.add_argument('--selftest', action='store_true', help='가짜 값 시험 + 실물 한 번')
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    res = real_run(a.root, a.base)
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        for i in res['items']:
            print(f"  {'✓' if i['ok'] else '✗'} {i['registration']}: {i['state']}" + (f" — {i['why']}" if i['why'] else '')
                  + (f" · 문제 {i['problems']}" if i['problems'] else ''))
        if not res['agree']:
            print('  ✗ 두 등록 문서의 (§3 · 대기) 값이 다르다 (한 봉인이어야 한다)')
        ch = res.get('changed_sealed_files')
        print(f"  · 체크아웃 지문 {_h12(res['now'])} · 기준 {a.base} 뒤 바뀐 봉인 파일 = {ch if ch is not None else '셀 수 없음'}")
        print(('✓ 지문 대조 통과' if res['ok'] else '✗ 지문 대조 실패 — 봉인 32 파일이 바뀌었으면 두 등록 문서에 code_fp_pending 선언')
              + f" ({res['scope']})")
    return 0 if res['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
