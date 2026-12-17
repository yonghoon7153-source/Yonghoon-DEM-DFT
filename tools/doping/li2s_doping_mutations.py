#!/usr/bin/env python3
"""Li₂S 양극 도핑 0 단계 도구의 깨기 (변이) 시험 — 검사 한 줄씩 끄고 그 도구의 selftest 가 빨개지는지 본다.
(트랙 Li₂S 양극 도핑 · 1저자 = 재민 · 카드 db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json §11 'selftest ①–⑪ · 음성 포함')

  python3 tools/doping/li2s_doping_mutations.py --selftest         # 정적 검사 (몇 초) — 변이 대상이 도구에 정확히 한 번씩 ·
                                                                   #   바꾼 소스가 문법상 맞는지 + 음성 (없는 대상 · 두 번 있는 대상 ·
                                                                   #   문법이 깨지는 변이 · 판독기가 초록 · 빨강을 가르는지)
  python3 tools/doping/li2s_doping_mutations.py                    # 변이 전부 (run 빼고 약 4 분 · run 67 개는 1 코어 약 22 분 —
                                                                   #   selftest 한 번 ≈ 20 s · 2026-12-16 3 조각 약 8 분) → '깨기 N/N 빨강'
  python3 tools/doping/li2s_doping_mutations.py --only screen      # 도구 하나만 (orbits · screen · dissolution · neb · run · runner)
  python3 tools/doping/li2s_doping_mutations.py --only screen --match 'MP|화학식'   # 이름이 정규식에 맞는 변이만
  python3 tools/doping/li2s_doping_mutations.py --only screen --shard 0/4           # 넷으로 나눠 동시에 (조각 i 는 i 번째부터 넷마다 ·
                                                                   #   사본 이름 _mut<i>_ 라 조각끼리 안 겹친다 · 넷을 다 돌리면 전수)

대상 여섯 — 바꾼 것 (2026-12-08 · run 은 2026-12-16 · runner 는 2026-12-17) 의 검사만 끈다:
  orbits       tools/doping/li2s_orbits.py           (궤도 정규형 · Burnside · 문법 · 홉 · 먼 자리 · 심기)
  screen       tools/doping/li2s_screen.py           (값 형식 · 매니페스트 봉인 · 자리 검사 · E1–E4 · G0–G4 · 순위 · UMA 구동기)
  dissolution  tools/cascade/dissolution_energy.py   (껍질 LP · 껍질 후보 · shell-fetch 갈래만 — 옛 fetch · combine 은 안 건드린다)
  neb          tools/sei/build_neb_inputs.py         (중성 셀 갈래 neutral_cell_inputs · relaxed_rows 만)
  runner       tools/doping/run_li2s_stage0_kgy.sh   (러너 bash — GPU 문 (프로세스별 조회 막힘 갈래 · GN 조임: 표본 셋 · 메모리 · 사용률 30 % · timeout ·
                                                      판단 한 줄) · S0-3 · S0-4 · S0-5 환경 · GPU 줄 검사 · QE 제 세션 (setsid) · 'bash <사본> --selftest' · 2026-12-17)
  run          tools/doping/li2s_stage0_run.py       (0 단계 kgy 구동기 — 봉인 · 판 · 체크포인트 · 기록 · 이어 돌기 · 고르기 ·
                                                      풀어낸 상태 · E2 멈춤 · picks 지문 · QE 출력 판정 · 회수 · 내보내기 · fix-tail ·
                                                      S0-3 (2026-12-17) NEB 설정 · 원자료 지문 · 경로 계획 · 경로 · 기록 · 회수 · G0 ⑥ 고르기 ·
                                                      S0-4 · S0-5 (2026-12-17) DFT 계획 · init · relax · neb 판독 · 이어 돌기 · 비용 · 회수 · 내보내기 ·
                                                      러너 J · CHECK 몸통 · watch (bash) 는 tools/doping/test_stage0_kgy_run_blocks.sh · test_stage0_s03_kgy_blocks.sh ·
                                                      test_stage0_s045_kgy_blocks.sh (RUNNER_MUTANTS=1 = 러너 몸통 깨기) 가 본다)

변이마다 도구를 고친 사본 _mut_<도구>.py 를 **그 도구와 같은 폴더**에 만들어 '--selftest' 를 돌리고 지운다 (같은 폴더의 다른 도구를
import 하고 · 저장소 뿌리를 __file__ 로 찾기 때문). 빨강 = selftest 가 N/N 이 아님 (crash 포함 · neb 은 종료코드 ≠ 0) ·
줄마다 처음 ✗ 난 시험 이름을 같이 찍는다 — 빨강이 그 변이의 자기 시험 때문인지 볼 수 있게.
li2s_screen 은 li2s_orbits 를 import 한다 — orbits 변이는 orbits 의 selftest 로만 본다 (screen 사본은 원본 orbits 를 읽는다).

⛔ 이 도구가 못 하는 것
  · 검사 '모든' 경로를 덮는다고 보증하지 않는다 — 목록에 있는 줄만 끈다 (새 검사를 넣으면 목록에 더한다).
  · 빨강의 이유를 판정하지 않는다 — 처음 ✗ 이름을 보여 줄 뿐이다 (crash 는 ✗ 없이 끝날 수 있다).
  · 실제 UMA · QE 출력에 대한 검사가 아니다 — 도구 selftest 의 장난감 계산기 · 가짜 QE 출력 · 가짜 UPF 위에서 돈다.
  · 두 겹 지킴 (한 검사를 꺼도 다른 검사가 같은 오류를 잡는 곳) 은 앞 검사를 끄면 초록이 된다 — 그런 줄은 목록에서 빼고
    아래 SKIPPED 에 이유를 적었다 (조용히 빼지 않는다).
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
from b2o3_bo_dft_mutations import problems  # noqa: E402  (대상 한 번 · 문법 검사 — 같은 규칙을 다시 쓰지 않는다)

# ── li2s_orbits ─────────────────────────────────────────────────────────────
M_ORB = [
 ("정규형 = 군 안 최소", "            if best is None or key < best:", "            if best is None:"),
 ("Burnside 음이온 인수", "            if self.k_x:\n                f *= _fix_count(self.pS[g], self.x_cand, self.k_x)",
  "            if False:\n                f *= _fix_count(self.pS[g], self.x_cand, self.k_x)"),
 ("Burnside ↔ 전수 대조", "    if len(reps) != n_b:", "    if False:"),
 ("8c 이분 거부 (가)", "    if kind == '8c':\n        raise Undefined(", "    if False:\n        raise Undefined("),
 ("문법 = 첫 · 둘째 껍질", "if 1 <= self.shell_of[i] <= 2]", "if 1 <= self.shell_of[i] <= 3]"),
 ("N_cap 문턱", "    if n_full <= n_cap:", "    if True:"),
 ("탈출 = 둘째 껍질만 (넷째 뺌)", "        n2 = {i for i in range(cell.n_li) if fam.shell_of[i] == 2}",
  "        n2 = {i for i in range(cell.n_li) if fam.shell_of[i] in (2, 4)}"),
 ("심기 결정 없음 → 멈춤", "        if beyond not in EMBED_BEYOND_OPTIONS:", "        if False:"),
 ("자리 고정 군 = S 부격자 보존", "                if ({tuple(self.reduce(p)) for p in p0 + (self.S - p0) @ R.T} == Sset",
  "                if (True"),
 ("fcc 길이 검사", "    if np.ptp(ln) > rtol * ln.mean():", "    if False:"),
 ("공공 자리 검사 (중복 · 도펀트 자리)",
  "        if len(v) != self.k_v or len(set(v)) != len(v) or any(i not in self.v_cand for i in v):", "        if False:"),
 ("Cu/I 탈출 규칙 없음 → 멈춤", "        if cu_i_escape not in CU_I_ESCAPE_OPTIONS:", "        if False:"),
 ("문법 없는 묶음 → 멈춤", "        if self.k_x or self.kind not in GRAMMAR_SITES:", "        if False:"),
 ("E2 동점 → 거리 합", "    tied2 = [k for k in tied if dsum[k] >= smax - 1e-9]", "    tied2 = list(tied)"),
 ("E2 동점 → 궤도 ID 순", "    oid, site, k = keyed[0]", "    oid, site, k = keyed[-1]"),
 ("E3 (다) 동점 → 거리 합", "    tied2 = [k for k in tied if sums[k] >= smax - 1e-9]", "    tied2 = list(tied)"),
 ("E3 (다) 동점 → 끝 궤도 ID 순", "    oid, to, k = keyed[0]", "    oid, to, k = keyed[-1]"),
 ("P1-1 심기 refuse 거부", "        if beyond == 'refuse':", "        if False:"),
 ("P1-1 심기 주기경계 동률 전개", "        return sorted({vec for v, vec in cands if v == md2}), md2",
  "        return [sorted({vec for v, vec in cands if v == md2})[0]], md2"),
 ("P1-1 심기 쌍 거리 오차 최소 선택", "    cands.sort(key=lambda t: (t[0], t[1]))", "    cands.sort(key=lambda t: (-t[0], t[1]))"),
]

# ── li2s_screen ─────────────────────────────────────────────────────────────
M_SCR = [
 # 값 형식 (⑧ null 격리 · ④ 단위)
 ("없는 값은 None (0 금지)", "        if v is not None:\n            raise TypedError(f'{st} 값은 None 이어야",
  "        if False:\n            raise TypedError(f'{st} 값은 None 이어야"),
 ("ok 값 유한", "    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)",
  "    return isinstance(x, (int, float)) and not isinstance(x, bool)"),
 ("단위 같음", "    if a.get('unit') is not None and b.get('unit') is not None and a['unit'] != b['unit']:", "    if False:"),
 ("개수 = 양의 정수", "    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:", "    if False:"),
 ("평균 = ok 만", "        if v['status'] == 'ok':\n            use.append(v['value'])",
  "        if v['status'] in ('ok', 'flagged'):\n            use.append(v['value'])"),
 ("문턱 = ok 만 (or 0 함정)", "    return (tv['value'] <= t['value']) if tv['status'] == 'ok' else None",
  "    return (tv['value'] or 0.0) <= t['value']"),
 ("결정 선택지", "    if ch not in DECISION_OPTIONS.get(did, {}):", "    if False:"),
 ("여러 칸 결정 (D06 · D07)", "        if set(parts) != set(want) or any(parts[k] not in want[k] for k in want):", "        if False:"),
 # 매니페스트 (⑨ 문 연동)
 ("빈 문자열 = 빈 칸", "    return v is None or (isinstance(v, (str, list, dict, tuple)) and len(v) == 0)", "    return v is None"),
 ("안 고른 결정 → 봉인 거부", "            miss.append(f\"결정 {did} ({d.get('topic', '')}) 안 고름\")", "            pass"),
 ("PP 해시 = 10-09", "                if info.get('expected_sha256') and psha.lower() != str(info['expected_sha256']).lower():",
  "                if False:"),
 ("MP 스냅숏 계 빠짐", "            if lost:\n                miss.append(f'MP 스냅숏에 없는 계 {lost}')",
  "            if False:\n                miss.append(f'MP 스냅숏에 없는 계 {lost}')"),
 ("MP 창 0.10", "    if _get(m, 'mp_snapshot.window_eV_per_atom') != 0.10:", "    if False:"),
 ("카드 파일 해시", "        if _sha256_file(os.path.join(root, CARD_PATH)) != _get(m, 'card.sha256'):", "        if False:"),
 ("결정 active", "        if not decision_is_active(root, did):", "        if False:"),
 ("필수 칸 id_migration_note", "    'mp_snapshot.id_migration_note',\n", ""),
 ("이미 봉인 → 다시 봉인 거부", "    if m.get('seal'):\n        raise ReadoutRefused('이미 봉인됐다", "    if False:\n        raise ReadoutRefused('이미 봉인됐다"),
 ("해시에서 seal 뺌", "    return hashlib.sha256(_canon_json({k: v for k, v in m.items() if k != 'seal'})).hexdigest()",
  "    return hashlib.sha256(_canon_json(m)).hexdigest()"),
 ("봉인 해시 다시 셈", "    if manifest_hash(m) != s['sha256']:", "    if False:"),
 ("결과 해시 = 봉인", "    if results.get('manifest_sha256') != sha:", "    if False:"),
 ("봉인 없는 판독 거부", "    if not s.get('sha256'):\n        raise ReadoutRefused('봉인 안 된", "    if False:\n        raise ReadoutRefused('봉인 안 된"),
 ("봉인 뒤 칸 고침 거부", "def set_field(m, path, value):\n    if m.get('seal'):", "def set_field(m, path, value):\n    if False:"),
 # ② 자리 검사
 ("도펀트 변위 > 1.0 Å", "    big = [i for i, d in dop.items() if d > t]", "    big = []"),
 ("빈 8c 앞뒤 비교", "for k in ('dopant_sites', 'empty_8c', 'occupied_4b', 'empty_4a')", "for k in ('dopant_sites', 'occupied_4b', 'empty_4a')"),
 ("한 자리 원자 둘", "    if after['double']:\n        reasons.append", "    if False:\n        reasons.append"),
 ("원자 수 = 자리표", "    if len(pos) != len(smap):", "    if False:"),
 ("자리 검사 → 에너지 표지", "    return with_flags(energy, 'site_reconstructed') if sc['reconstructed'] else energy", "    return energy"),
 ("국소 집합 선택지", "    if mode not in LOCAL_MODES:", "    if False:"),
 ("낮은 상태 = 둘 다 ok", "    if not (E8c['status'] == 'ok' and E4b['status'] == 'ok'):", "    if False:"),
 ("탈출 최저 홉 = ok 만",
  "    use = [(p['escape']['value'], i) for i, p in enumerate(profiles) if check(p['escape'])['status'] == 'ok']",
  "    use = [(p['escape']['value'], i) for i, p in enumerate(profiles) if check(p['escape'])['status'] in ('ok', 'flagged')]"),
 # ③ E1
 ("E1_corr 부호 (− P²V₀/2B)", "    rec['E1_corr'] = sub(raw, per_cluster(ok(corr, 'eV/cell'), n_dop))",
  "    rec['E1_corr'] = sub(raw, per_cluster(ok(-corr, 'eV/cell'), n_dop))"),
 ("E1_corr B₀ 없음 → 정의 안 됨",
  "    if stress_GPa is None or not _num(V0_A3) or not _num(B0_GPa) or B0_GPa <= 0 or V0_A3 <= 0:\n"
  "        rec['E1_corr'] = undefined('압력 보정에 필요한 응력 · V₀ · B₀ 가 없다', 'eV/cluster')",
  "    if stress_GPa is None or not _num(V0_A3) or not _num(B0_GPa) or B0_GPa <= 0 or V0_A3 <= 0:\n"
  "        rec['E1_corr'] = ok(0.0, 'eV/cluster')"),
 ("E1 이긴 상만 (G0 ⑤)", "        if lost:\n            raise ValueError(f'UMA 가 이긴 상", "        if False:\n            raise ValueError(f'UMA 가 이긴 상"),
 ("E1 묶음당 (÷ N_dop)", "    raw = per_cluster(sub(E_doped, ok(lp['E_min_eV'], 'eV/cell')), n_dop)",
  "    raw = per_cluster(sub(E_doped, ok(lp['E_min_eV'], 'eV/cell')), 1)"),
 ("D16 cstar", "    if how == 'cstar' or pick['global_min'] is None:", "    if pick['global_min'] is None:"),
 # E2 (⑩)
 ("C* = ok 만", "    use = sorted((c for c in configs if c['energy']['status'] == 'ok'), key=",
  "    use = sorted((c for c in configs if c['energy']['status'] in ('ok', 'flagged')), key="),
 ("E2 > 0 → 검색 불완전", "    if e2['value'] > 0:\n        e2 = with_flags(e2, '검색 불완전')", "    if False:\n        e2 = with_flags(e2, '검색 불완전')"),
 ("k_V 0 → E2 정의 안 됨", "    if k_v == 0:\n        return {'E2': undefined(", "    if False:\n        return {'E2': undefined("),
 ("E2 C* 값 없음", "    if cstar_energy['status'] != 'ok':", "    if False:"),
 ("E2 공공마다 한 번", "    if len(released) != k_v or len({r['w'] for r in released}) != k_v:", "    if False:"),
 ("E2 값 없는 풀어낸 상태", "    if bad:\n        return {'E2': failed(f\"풀어낸 상태 {[r['w'] for r in bad]}",
  "    if False:\n        return {'E2': failed(f\"풀어낸 상태 {[r['w'] for r in bad]}"),
 ("E2 재구성 상태 뺌", "    use = [r for r in released if r['energy']['status'] == 'ok']",
  "    use = [r for r in released if r['energy']['status'] in ('ok', 'flagged')]"),
 # E3 (⑥)
 ("봉우리 = 양옆보다 높음 (and)", "if runs[i] > runs[i - 1] and runs[i] > runs[i + 1])", "if runs[i] > runs[i - 1] or runs[i] > runs[i + 1])"),
 ("같은 값 꼭대기 묶기", "        if not runs or x != runs[-1]:", "        if True:"),
 ("미수렴 NEB → failed", "    if len(E) < 3 or not all(math.isfinite(x) for x in E) or not converged:",
  "    if len(E) < 3 or not all(math.isfinite(x) for x in E):"),
 ("수렴 여부 필수", "    if not isinstance(converged, bool):", "    if False:"),
 ("구경꾼 0.8 Å", "    if spect is not None and spect > THRESH['spectator_disp'][0]:", "    if False:"),
 ("봉우리 ≠ 1 (0 도)", "    if npk != 1:", "    if npk > 1:"),
 ("KRA = E‡ − ½(E_i + E_f)", "'KRA': mk(es - 0.5 * (ei + ef))", "'KRA': mk(es - ei)"),
 ("비대칭 D05",
  "        kra = with_flags(kra, '비대칭') if need(dec, 'D05') == 'hold' else with_note(kra, '비대칭')\n    return {'E3_escape_min': esc,",
  "        kra = with_note(kra, '비대칭')\n    return {'E3_escape_min': esc,"),
 ("탈출 최소 값 없음 → failed", "        elif any(v['status'] in ('failed', 'undefined') for v in vals):", "        elif False:"),
 ("탈출 최소 표지 합침", "            esc = flagged(m, 'eV', fl) if fl else ok(m, 'eV')", "            esc = ok(m, 'eV')"),
 ("E_eff = max", "        return ok(max(esc_min['value'], trap), 'eV', escape_term=True)", "        return ok(trap, 'eV', escape_term=True)"),
 ("E_eff 열쇠 ok 만", "    if any(v['status'] != 'ok' for v in used):", "    if False:"),
 # E4 (⑤)
 ("금속 지킴 = SCF 먼저", "    metal = gs['gap'] <= 0 or gn['gap'] <= 0", "    metal = gn['gap'] <= 0"),
 ("gap = max(0, ·)", "    g = max(0.0, gn['gap'])", "    g = gn['gap']"),
 ("nscf 판독 무효 → failed", "    if gn['verdict'].startswith('⛔'):", "    if False:"),
 # G0
 ("G0 ① 기준 = UMA C*", "            r = min(cs, key=lambda m: (m['uma']['value'], m.get('label', '')))", "            r = cs[0]"),
 ("G0 ① D06 ref", "            e = e + ([0.0] if d06['ref'] == 'include' else [])", "            e = e + []"),
 ("G0 ① 문턱", "        ok1 = (sum(_to_dec(x) for x in errs) <= _to_dec(t) * Decimal(len(errs))) if d06['group'] == 'pooled' else all(v <= _to_dec(t) for v in per_dec.values())",
  "        ok1 = True"),
 ("G0 ② 힘 문턱", "            ok2 = max(g) <= tg and max(lo) <= tl", "            ok2 = True"),
 ("G0 ③ 부호", "            put('3', _same_strict_sign(d_uma, d_dft), tested=True,",
  "            put('3', True, tested=True,"),
 ("G0 ④ 차", "            good = abs(u_dec - d_dec) <= _to_dec(THRESH['G0_4_E2_abs'][0])", "            good = True"),
 ("G0 ④ 부호", "                good = good and _same_strict_sign(u_val, d_val)", "                good = good"),
 ("G0 ⑤ 절대 차", "        absok = all(abs(_dec_sub(u['value'], d['value'])) <= _to_dec(THRESH['G0_5_E1_abs'][0]) for u, d in vals.values())",
  "        absok = True"),
 ("G0 ⑤ 순서",
  "            order = sorted(keys, key=lambda k: vals[k][0]['value']) == sorted(keys, key=lambda k: vals[k][1]['value'])",
  "            order = True"),
 ("G0 ⑥ 탈출", "            rows6[k] = _dec_sub(u['value'], d['value']).copy_abs() <= _to_dec(THRESH['G0_6_E3_abs'][0])", "            rows6[k] = True"),
 ("G0 = 여섯 다 True", "    passed = all(c['passed'] is True for c in crit.values()) and len(crit) == 6",
  "    passed = all(c['passed'] is not False for c in crit.values())"),
 # G1 – G4
 ("G1 = G0 통과 뒤", "    if g0.get('pass') is not True:\n        return {'state': 'not_evaluated'",
  "    if False:\n        return {'state': 'not_evaluated'"),
 ("G1 metallic → 통과 쪽", "        return False, 'metallic → 통과 쪽'",
  "        return True, 'metallic → 통과 쪽'"),
 ("G1 문턱 +0.10", "    return (True, '넓어짐') if _dec_cmp(v['value'], t) >= 0 else (False, '좁아짐 · 문턱 안')",
  "    return (True, '넓어짐') if _dec_cmp(v['value'], t + 1.0) > 0 else (False, '좁아짐 · 문턱 안')"),
 ("G1 닫힘 = 둘 다", "    state = 'close' if len(widened) == 2 else", "    state = 'close' if len(widened) >= 3 else"),
 ("1 단계 = 사용자 결정", "        if ok_dec:\n            return True", "        if True:\n            return True"),
 ("G2 D09", "    return G2_LITERAL if need(dec, 'D09') == 'literal' else G2_FORMULA", "    return G2_LITERAL"),
 ("G2 층 3", "    return 1 if v <= g2_threshold(dec) else (2 if v <= THRESH['G2_ceiling'][0] else 3)",
  "    return 1 if v <= g2_threshold(dec) else 2"),
 ("G2 Se 양성 대조", "    return 'active' if t == 1 else 'flag_only_user_decision'", "    return 'active'"),
 ("G3 |P|", "    flag = abs(P) > THRESH['G3_P'][0] or sd > THRESH['G3_sdev'][0]", "    flag = sd > THRESH['G3_sdev'][0]"),
 ("G3 ‖σ_dev‖", "    flag = abs(P) > THRESH['G3_P'][0] or sd > THRESH['G3_sdev'][0]", "    flag = abs(P) > THRESH['G3_P'][0]"),
 ("G4 E2 0.05", "        out['E2'] = abs(big['E2']['value'] - small['E2']['value']) > THRESH['G4_E2'][0]", "        out['E2'] = False"),
 ("G4 ΔE3 0.04", "        out['dE3'] = abs(d_b - d_s) > THRESH['G4_E3'][0]", "        out['dE3'] = False"),
 ("G4 판정 불가 목록", "    unknown = [k for k, v in out.items() if v is None and not (k == 'far_KRA' and scope == 'dE3_only')]",
  "    unknown = []"),
 # 순위 (§12 · ⑨)
 ("순위 G0 거부", "    if gates.get('g0', {}).get('pass') is not True:\n        raise GateRefused", "    if False:\n        raise GateRefused"),
 ("G1 Q6 Zr 8c/4b 근접 상반 끄기", "        if is_w_8c != is_w_4b:", "        if False:"),
 ("순위 G1 연동", "    stage1_allowed(gates.get('g1', {}), gates.get('g1_user_choice'), root=root)", "    pass"),
 ("순위 보류 (E_eff ok 아님)", "        if ee['status'] != 'ok':\n            out['held'].append", "        if False:\n            out['held'].append"),
 ("상태 못 고름 → 보류", "    if not all(v['status'] == 'ok' for v in vals.values()):\n        return None", "    if False:\n        return None"),
 ("자리 미정 0.10", "    if vals[ks[1]]['value'] - vals[ks[0]]['value'] < THRESH['site_undetermined'][0]:", "    if False:"),
 ("동점 → k_V 먼저", "        order += sorted(g, key=lambda r: (-r['k_V'], r['E1_corr']['value'], r['element']))",
  "        order += sorted(g, key=lambda r: (r['E1_corr']['value'], -r['k_V'], r['element']))"),
 ("동점 창 0.05", "    for g in _tie_groups(out['ranked'], tie_how, THRESH['rank_tie'][0]):", "    for g in _tie_groups(out['ranked'], tie_how, 0.0):"),
 ("G2 층 3 순위 밖", "        if mode == 'active' and tier == 3:", "        if False:"),
 ("등전자 순위 밖", "        if kv == 0:\n            mark =", "        if False:\n            mark ="),
 ("2 단계 K = 5", "    provisional = [r['element'] for r in order[:K]]", "    provisional = [r['element'] for r in order]"),
 # UMA 구동기 · B₀
 ("이완 수렴 = 힘", "    conv = fm <= fmax", "    conv = True"),
 ("응력 없음 = None (0 아님)", "        s = None\n    conv = fm <= fmax", "        s = np.zeros((3, 3))\n    conv = fm <= fmax"),
 ("B₀ 7 점", "    if len(V) != 7 or len(E) != 7:", "    if False:"),
 ("B₀ 최저가 끝점", "    if im in (0, 6):", "    if False:"),
 ("NEB 결정 D01–D03", "    count, ci, tangent = need(dec, 'D01'), need(dec, 'D02'), need(dec, 'D03')",
  "    count, ci, tangent = 'interior', 'staged', 'improvedtangent'"),
 ("NEB 상 수 D01", "    n_int = UMA_NEB['images'] if count == 'interior' else UMA_NEB['images'] - 2", "    n_int = UMA_NEB['images']"),
 ("NEB CI 켬 (staged)", "        neb.climb = True", "        neb.climb = False"),
 ("NEB 끝점 원자 순서", "    if len(initial) != len(final) or initial.get_chemical_symbols() != final.get_chemical_symbols():",
  "    if False:"),
 # P0-1 · P0-2 · P0-3 · P0-4 · P1-1 · P1-2 신규 방어선
 ("P0-2 봉인 D01–D16 키 누락", "    if missing_dids:\n        miss.append(f'결정 키 누락",
  "    if False:\n        miss.append(f'결정 키 누락"),
 ("P0-2 봉인 비준 선택값 일치", "            if k in chosen_map and chosen_map[k] is not None and chosen_map[k] != rat[k]:", "            if False:"),
 ("P0-2 봉인 문턱값 실행상수 일치",
  "                    or abs(float(entry['value']) - float(ev)) > 1e-12 or entry.get('unit') != eu):",
  "                    or False):"),
 ("P0-2 봉인 두 결정(본+amend1) active",
  "REQUIRED_DECISION_IDS = (DECISION_ID, AMEND1_DECISION_ID)", "REQUIRED_DECISION_IDS = (DECISION_ID,)"),
 ("P0-2 B₀ 부피 일정 대조", "    if max(diffs) > tol:", "    if False:"),
 ("P0-3 호스트 원소별 부격자 (안티사이트)", "    if sublattice_swaps:\n        reasons.append",
  "    if False:\n        reasons.append"),
 ("P0-3 symbols 원소 종 불일치", "        if species_swaps:\n            reasons.append",
  "        if False:\n            reasons.append"),
 ("P0-3 중복 orbit_id 거부", "    if dups:\n        raise ValueError(f'중복 orbit_id",
  "    if False:\n        raise ValueError(f'중복 orbit_id"),
 ("P0-3 예상 궤도 누락 거부", "    if missing_orbits:\n        why = f'열거 궤도 누락",
  "    if False:\n        why = f'열거 궤도 누락"),
 ("P0-3 미완결 궤도 C* 거부", "    if failed_orbits:\n        why = f'미완결/실패 궤도",
  "    if False:\n        why = f'미완결/실패 궤도"),
 ("P0-3 예상 외 orbit_id 거부", "    if unexpected:\n        raise ValueError(f'열거 목록에 없는 orbit_id",
  "    if False:\n        raise ValueError(f'열거 목록에 없는 orbit_id"),
 ("P0-3 NEB 좌표 없음 거부", "    if positions is None:\n        return _fail_neb",
  "    if False:\n        return _fail_neb"),
 ("P0-3 NEB 영상 수/None 누락", "    if len(positions) != len(E) or any(p is None for p in positions):", "    if False:"),
 ("P0-3 NEB 이동 원자 변위 ≥ 0.5 Å", "    if mv_disp < 0.5:", "    if False:"),
 ("P0-3 NEB 구경꾼 ≥ 이동 원자 변위", "    if max_other_end >= mv_disp:", "    if False:"),
 ("P0-3 NEB 영상 원소 순서 일치", "            if len(sym0) != nat or any(list(s) != sym0 for s in symbols):", "            if False:"),
 ("P0-3 NEB 이동 원자 원소 일치", "        if moving_symbol is not None and sym0[moving] != moving_symbol:", "        if False:"),
 ("P0-3 탈출 홉 중복 hop_id 거부", "        if len(hop_ids) != len(set(hop_ids)):", "        if False:"),
 ("P0-3 예상 탈출 홉 누락 거부", "            if missing_hops:\n                esc = failed",
  "            if False:\n                esc = failed"),
 ("P0-4 마지막 PWSCF 세그먼트", "    seg = _last_pwscf_segment(text)", "    seg = text"),
 ("P0-4 JOB DONE 필수", "    if 'JOB DONE' not in seg:", "    if False:"),
 ("P0-4 SCF 미수렴 차단", "    if re.search(r'convergence NOT achieved', seg):", "    if False:"),
 ("P0-4 SCF role 확인", "        if 'convergence has been achieved' not in seg or is_nscf:", "        if False:"),
 ("P0-4 NSCF role 확인", "        if 'End of band structure calculation' not in seg or is_scf:", "        if False:"),
 ("P0-4 선언 nbnd 밴드 수 일치", "    if bad_len:\n        raise ValueError", "    if False:\n        raise ValueError"),
 ("P0-4 기대 nk 일치", "    if expected_nk is not None and nk_declared != expected_nk:", "    if False:"),
 ("P0-4 NSCF 고정점유 (smearing 거부)", "        if smearing:\n            raise ValueError('nscf 가 고정 점유",
  "        if False:\n            raise ValueError('nscf 가 고정 점유"),
 ("P0-4 SCF↔NSCF 밀도 저장 계보",
  "    if gs_dir != gn_dir:", "    if False:"),
 ("P0-1 G0 CuI+Zr 두 묶음 필수", "        if missing_g or extra_g:", "        if False:"),
 ("P0-1 G0 DFT 에너지 단위 eV/cell",
  "                if u.get('unit') != 'eV/cell' or d.get('unit') != 'eV/cell':",
  "                if u.get('unit') != 'eV/cell':"),
 ("P0-1 G0 D07 11+8 역할 완전성", "        if set(seen_keys) != req_keys:", "        if False:"),
 ("P0-1 G0 기하 해시 UMA↔DFT 일치", "                if hk in f and f[hk] != gh:", "                if False:"),
 ("P0-1 G0 역할 공유 중복제거 분모", "        uniq_rows = [grp[0] for grp in by_gh.values()]", "        uniq_rows = list(rows)"),
 ("P1-1 G4 먼 KRA 독립 판정 (D13 both)", "            out['far_KRA'] = kd > THRESH['G4_E3'][0]",
  "            out['far_KRA'] = (kd > THRESH['G4_E3'][0]) if out['dE3'] is not None else None"),
 ("P1-2 사용자 결정 단순 문자열 거부", "    if not isinstance(rec, dict):", "    if False:"),
 ("P1-2 사용자 결정 원장 active 확인", "    if drec is None or not (drec.get('status') == 'active' and drec.get('decision_state') == 'active'):",
  "    if False:"),
 ("P1-2 G4 누락 시 stage2 비움", "    if g4 is None:\n        if not _g4_waived_for(['missing_g4']):\n            blockers.append(g4_err)",
  "    if g4 is None:\n        if False:\n            blockers.append(g4_err)"),
 ("P1-2 G4 재검 미완료 시 stage2 비움",
  "        if g4.get('redo_at_444') and not g4_redo_done and not _g4_waived_for(g4.get('redo_at_444')):", "        if False:"),
 ("P1-2 G3 응력 표지 미재검 시 stage2 비움", "    if g3_unresolved:\n        blockers.append",
  "    if False:\n        blockers.append"),
 ("P1-2 blockers 존재 시 stage2=[]", "    if blockers:\n        out['stage2'] = []",
  "    if False:\n        out['stage2'] = []"),
 # FH R2 P0-1..P0-4 · P1-5..P1-7 신규 방어선
 ("FH P0-1 봉인 B0 저장 B0_GPa 7점 재적합 대조",
  "                    if abs(float(b0_stored) - refit['B0_GPa']) > B0_REFIT_TOL:",
  "                    if False:"),
 ("FH P0-1 봉인 B0 저장 V0_A3 7점 재적합 대조",
  "                    if abs(float(v0_stored) - refit['V0_A3']) > V0_REFIT_TOL:",
  "                    if False:"),
 ("FH P0-2 G0 힘 단위 명시 eV/Å 필수",
  "            if u_uma != 'eV/Å' or u_dft != 'eV/Å':",
  "            if False:"),
 ("FH P0-2 G0 힘 배열 기대 원자 수(exp_nat) 일치",
  "            if Fu.shape != Fd.shape or Fu.ndim != 2 or Fu.shape[1] != 3 or Fu.shape[0] != exp_nat:",
  "            if Fu.shape != Fd.shape or Fu.ndim != 2 or Fu.shape[1] != 3 or Fu.shape[0] == 0:"),
 ("FH P0-2 G0 힘 원소 순서 일치",
  "            if (not isinstance(syms_u, (list, tuple)) or not isinstance(syms_d, (list, tuple))\n"
  "                    or len(syms_u) != exp_nat or list(syms_u) != list(syms_d)):",
  "            if False:"),
 ("FH P0-2 G0 힘 좌표 UMA↔DFT 일치",
  "            if not np.allclose(pu, pd, atol=1e-4, rtol=0):",
  "            if False:"),
 ("FH P0-3 SCF Gaussian smearing 금속 지킴 필수",
  "        if not gaussian_smearing:",
  "        if False:"),
 ("FH P0-3 SCF degauss 기대 폭 일치",
  "            if not mw or abs(float(mw.group(1)) - float(expected_degauss_Ry)) > 1e-5:",
  "            if False:"),
 ("FH P0-3 NSCF 고정점유 QE HOMO/LUMO 줄 필수",
  "        if not re.search(r'highest occupied, lowest unoccupied level \\(ev\\):\\s*(-?[\\d.]+)\\s+(-?[\\d.]+)', seg):",
  "        if False:"),
 ("FH P0-3 cart↔cryst 이중 k표 좌표 변환 일치",
  "                if float(np.max(np.abs(kc_to_cr - np.asarray(kr, float)))) > 1e-3:",
  "                if False:"),
 ("FH P0-3 머리말 Γ(0,0,0) 존재 필수",
  "    if require_gamma and not any(max(abs(c) for c in kc) <= 1e-5 for _, kc, _ in cart_rows):",
  "    if False:"),
 ("FH P0-3 밴드 블록 k좌표 ↔ 머리말 일치",
  "            if k_blk is None or max(abs(k_blk[d] - k_hdr[d]) for d in range(3)) > 1e-3:",
  "            if False:"),
 ("FH P0-4 SCF↔NSCF 완전 구조 지문 필수",
  "    if not gs.get('structure_fingerprint') or not gn.get('structure_fingerprint'):",
  "    if False:"),
 ("FH P1-5 G1 Δgap 단위 eV 필수",
  "    if v.get('unit') != 'eV':\n        return None, f\"단위 오류",
  "    if False:\n        return None, f\"단위 오류"),
 ("FH P1-5 G1 G0 Zr 자리 차 직접 소비 (미제공 거부)",
  "        return {'state': 'incomplete', 'why': 'G0 검증 Zr 8c−4b DFT 에너지 차 (criteria.3.dft_delta_eV_per_cell) 가 없다 — Q6 판정 불가'}",
  "        g0_delta = -0.5"),
 ("FH P1-5 G1 중복 zr_site_delta_eV ↔ G0 불일치 거부",
  "        if abs(float(zr_site_delta_eV) - delta) > 1e-6:",
  "        if False:"),
 ("FH P1-5 G1 Zr 같은 자리 중복 별칭 거부",
  "        if by_site[site] is not None:\n            return f'Zr {site} 자리 E4 자료가 중복 지정됐다 ({src})'",
  "        if False:\n            return f'Zr {site} 자리 E4 자료가 중복 지정됐다 ({src})'"),
 ("FH P1-5 G1 근접 시 양쪽 자리(8c/4b) 누락 거부",
  "    if near:\n        missing_sites = [s_ for s_ in ('8c', '4b') if by_site[s_] is None]\n        if missing_sites:",
  "    if near and by_site['8c'] is not None and by_site['4b'] is not None:\n        missing_sites = [s_ for s_ in ('8c', '4b') if by_site[s_] is None]\n        if missing_sites:"),
 ("FH P1-5 G1 비근접 시 G0 최저 자리 E4 필수",
  "        if by_site[lower_site] is None:\n            return {'state': 'incomplete',",
  "        if by_site[lower_site] is None and by_site[other_site] is not None:\n            lower_site = other_site\n        if by_site[lower_site] is None:\n            return {'state': 'incomplete',"),
 ("FH P1-6 사용자 결정 트랙 범위(DECISION_SCOPE) 일치",
  "    if drec.get('scope') != DECISION_SCOPE:",
  "    if False:"),
 ("FH P1-6 사용자 결정 결과 전(amend1/results_seen=False) 차단",
  "    if did in REQUIRED_DECISION_IDS or drec.get('results_seen') is not True:",
  "    if False:"),
 ("FH P1-6 사용자 결정 원장 승인 문(gate) 일치",
  "    if expected_gate is not None and ledger_gate != expected_gate:",
  "    if False:"),
 ("FH P1-6 사용자 결정 원장 승인 행동(choice) 일치",
  "    if expected_choice is not None and ledger_choice != expected_choice:",
  "    if False:"),
 ("FH P1-6 G3 면제 원장 후보 명시 일치",
  "        if not isinstance(cands, (list, tuple)) or candidate not in cands:",
  "        if False:"),
 ("FH P1-6 후보 G3 응력 기록 누락 시 stage2 차단",
  "    if g3_missing:\n        blockers.append",
  "    if False:\n        blockers.append"),
 ("FH P1-6 후보 G3 flag 문턱 재계산 일치",
  "    if g3['flag'] != exp_flag:",
  "    if False:"),
 ("FH P1-6 G4 판정 키(E2/dE3/far_KRA) 완전성 검사",
  "            or not {'E2', 'dE3', 'far_KRA'}.issubset(exc.keys())",
  "            or False"),
 ("FH P1-6 G4 실자료(small/big) 재판독 필수",
  "    if 'small' in g4_raw or 'big' in g4_raw:",
  "    if False:"),
 ("FH P1-7 pick_cstar expected_orbits 필수",
  "    if expected_orbits is None:\n        raise ValueError('expected_orbits (봉인된 계획 orbit_id 목록) 가 필수다 — 예상 열거 목록 없이 C* 를 판정하지 않는다')",
  "    if False:\n        raise ValueError('expected_orbits')"),
 ("FH P1-7 e3_summary expected_escape_hops 필수",
  "        if expected_escape_hops is None:\n            raise ValueError('expected_escape_hops (봉인된 계획 탈출 hop_id 목록) 가 필수다 — 예상 홉 목록 없이 탈출 최솟값을 판정하지 않는다')",
  "        if False:\n            raise ValueError('expected_escape_hops')"),
 ("FH P1-7 e3_summary 첫 껍질 공공 없음 + non-empty hops 모순 거부",
  "        if expected_escape_hops:\n            raise ValueError('has_first_shell_vacancy=False 인데 비어 있지 않은 expected_escape_hops 가 주어졌다')",
  "        if False:\n            raise ValueError('has_first_shell_vacancy=False')"),
 # FK R3 P0-1..4 · P1-5..8 · P1-10..11 신규 방어선
 ("FK P0-1 G0③ D08 forward_single_points 두 C* 행 직접 계산",
  "        if d08 == 'forward_single_points':",
  "        if False:"),
 ("FK P0-1 G0③ 중복 zr_8c_minus_4b ↔ C* 두 행 불일치 거부",
  "                if abs(_dec_sub(z['uma']['value'], d_uma_dec)) > Decimal('1e-6') or abs(_dec_sub(z['dft']['value'], d_dft_dec)) > Decimal('1e-6'):",
  "                if False:"),
 ("FK P0-2 G0 힘 양쪽 좌표(positions) 필수",
  "            if pos_u is None or pos_d is None:\n"
  "                raise ValueError(f\"{f['set']}:{role}: UMA/DFT 원자 좌표(positions_uma · positions_dft) 양쪽 모두 필수다 (공통 positions 대체 거부)\")\n"
  "            pu, pd = np.asarray(pos_u, float), np.asarray(pos_d, float)\n"
  "            if pu.shape != (exp_nat, 3) or pd.shape != (exp_nat, 3) or not (np.isfinite(pu).all() and np.isfinite(pd).all()):\n"
  "                raise ValueError(f\"{f['set']}:{role}: 좌표 배열 모양 오류 ({pu.shape} 대 {pd.shape} · 기대 ({exp_nat}, 3))\")\n"
  "            if not np.allclose(pu, pd, atol=1e-4, rtol=0):\n"
  "                raise ValueError(f\"{f['set']}:{role}: UMA/DFT 원자 좌표 또는 순서 불일치\")\n"
  "            if 'positions' in f and f['positions'] is not None:\n"
  "                pc = np.asarray(f['positions'], float)\n"
  "                if pc.shape != (exp_nat, 3) or not np.isfinite(pc).all() or not np.allclose(pc, pu, atol=1e-4, rtol=0):\n"
  "                    raise ValueError(f\"{f['set']}:{role}: 공통 positions 가 positions_uma/positions_dft 와 불일치한다\")",
  "            pu = np.array([cell3.sub[k][i] for k, i in smap_norm], float) * ((4.0 * O.V_PRIM_DFT) ** (1.0 / 3.0) / 4.0)\n"
  "            if pos_u is not None and pos_d is not None:\n"
  "                pu, pd = np.asarray(pos_u, float), np.asarray(pos_d, float)\n"
  "                if not np.allclose(pu, pd, atol=1e-4, rtol=0):\n"
  "                    raise ValueError('mismatch')"),
 ("FK P0-2 G0 힘 좌표↔자리표 일치 대조",
  "    if max_d > tol_A:",
  "    if False:"),
 ("FK P0-2 G0 힘 smap/dopant_sites/vacancy_sites 키 필수",
  "            for skey in ('smap', 'dopant_sites', 'vacancy_sites'):\n"
  "                if skey not in f or f[skey] is None:\n"
  "                    raise ValueError(f\"{f['set']}:{role}: 국소 집합 재계산에 필요한 {skey} 키가 없다 (공공 0개도 빈 목록 [] 명시 필수)\")",
  "            if not all(k in f and f[k] is not None for k in ('smap', 'dopant_sites', 'vacancy_sites')):\n"
  "                seen_keys.append((f['set'], role))\n"
  "                by_gh.setdefault(gh, []).append({'f': f, 'Fu': Fu, 'Fd': Fd, 'local_idx': list(f['local_idx']), 'syms': list(syms_u), 'pos': np.zeros((exp_nat, 3)), 'smap': [], 'dop': [], 'vac': [], 'spec': (), 'gh': gh, 'orb': {'orbit_id': '4a+0V|n3|X-|V-' if role == 'Se_cstar' else 'mut', 'fam': None, 'x': (), 'v': ()}, 'dop_typed': (), 'phys_fp': ''})\n"
  "                continue"),
 ("FK P0-2 G0 힘 local_idx 기하 재계산 일치",
  "                if sorted(int(i) for i in li) != exp_li:",
  "                if False:"),
 ("FK P0-3 SCF/NSCF 밴드 고유값 유한성(NaN) 검사",
  "    if nonfinite_eig:",
  "    if False:"),
 ("FK P0-4 카드 기본 Gaussian 폭(0.005 Ry) 강제",
  "    if expected_degauss_scf is None:\n        expected_degauss_scf = QE['degauss_Ry']",
  "    if False:\n        expected_degauss_scf = QE['degauss_Ry']"),
 ("FK P0-4 역격자 등가 중복 k점(mod 1) 거부",
  "                if _torus_dist_inf(canon_cryst[a], canon_cryst[b]) <= 1e-4:",
  "                if False:"),
 ("FK P0-4 목표 k격자 대칭 궤도 점별 다중도 일치",
  "            if rep in seen_reps or orbits[rep] != m:",
  "            if rep in seen_reps:"),
 ("FK P0-4 개수만 지정 시 Γ 가중치 기준 자동 격자 검증",
  "            if not matched_any:",
  "            if False:"),
 ("FK P1-5 set_field 비-30칸 고정 계획 수정 거부",
  "    if path not in ALLOWED_SET_FIELDS:",
  "    if False:"),
 ("FK P1-5 봉인/재검증 고정 계획 정본 대조",
  "        if m.get(sec) != canon[sec]:",
  "        if False:"),
 ("FK P1-6 fit_b0 양수 유한 B0 필수",
  "    if not (_num(b0_gpa) and b0_gpa > 0):",
  "    if False:"),
 ("FK P1-7 G1 미상 자리(site=None) 순서 추정 거부",
  "        if st is None:\n            return {'state': 'incomplete', 'why': f\"{src} 에 명시적 자리 표지 site ('8c'/'4b') 가 없다 — 순서 추정 거부\"}",
  "        if st is None:\n            st = '4b' if by_site['8c'] is not None else '8c'"),
 ("FK P1-7 G1 8c/4b 동일 출처 복제 차단",
  "            if p8[pk] == p4[pk]:",
  "            if False:"),
 ("FK P1-7 G1 G0 criteria.3 누락 시 zr_site_delta_eV 우회 차단",
  "    if g0_delta is None:\n        return {'state': 'incomplete', 'why': 'G0 검증 Zr 8c−4b DFT 에너지 차 (criteria.3.dft_delta_eV_per_cell) 가 없다 — Q6 판정 불가'}",
  "    if g0_delta is None and zr_site_delta_eV is None:\n        return {'state': 'incomplete', 'why': 'G0 검증 Zr 8c−4b DFT 에너지 차 (criteria.3.dft_delta_eV_per_cell) 가 없다 — Q6 판정 불가'}\n    if g0_delta is None:\n        g0_delta = zr_site_delta_eV"),
 ("FK P1-8 상대/절대 QE 저장 경로 구분 보존",
  "    return posixpath.normpath(s)",
  "    return posixpath.normpath(s).lstrip('/')"),
 ("FK P1-10 pick_cstar 정본 궤도 목록 공동 축소 거부",
  "            if set(exp_tmp) != set(derived):",
  "            if False:"),
 ("FK P1-10 e3_summary has_first_shell_vacancy 엄격 bool (미상 보류)",
  "    if not isinstance(has_first_shell_vacancy, bool):",
  "    if False:"),
 ("FK P1-10 e_eff escape_present 엄격 bool (미상 보류)",
  "    if not isinstance(escape_present, bool):",
  "    if False:"),
 ("FK P1-10 e_eff escape_present=False 와 non-undefined 모순 차단",
  "    if not escape_present and esc_min['status'] != 'undefined':",
  "    if False:"),
 ("FK P1-10 rank 중복 후보 원소 거부",
  "    if dup_els:\n        raise GateRefused",
  "    if False:\n        raise GateRefused"),
 ("FK P1-10 rank 봉인 명단 누락 후보 차단",
  "        if missing_els:\n            roster_blockers.append",
  "        if False:\n            roster_blockers.append"),
 ("FK P1-10 rank 봉인 명단 필수 상태(Al 4b 등) 누락 차단",
  "            if set(states_dict.keys()) != set(exp_st.keys()):",
  "            if False:"),
 ("FK P1-10 rank 탈출 홉 ID C* 기하 불일치 차단",
  "                    if (not isinstance(ehids, (list, tuple)) or len(ehids) != len(set(ehids))\n                            or set(ehids) != set(hplan['hop_ids'])):",
  "                    if False:"),
 ("FK P1-11 pressure_GPa 불완전/비유한 응력 거부",
  "    if isinstance(raw, (list, tuple)) and len(raw) == 6 and all(_num(x) for x in raw):\n"
  "        v = [float(x) for x in raw]\n"
  "        s = np.array([[v[0], v[5], v[4]], [v[5], v[1], v[3]], [v[4], v[3], v[2]]], float)\n"
  "    elif (isinstance(raw, (list, tuple)) and len(raw) == 3\n"
  "          and all(isinstance(r, (list, tuple)) and len(r) == 3 and all(_num(x) for x in r) for r in raw)):\n"
  "        s = np.array(raw, float)\n"
  "        if not np.allclose(s, s.T, atol=1e-5, rtol=0):\n"
  "            raise ValueError('응력 텐서 3×3 이 대칭이 아니다')\n"
  "    else:\n"
  "        raise ValueError(f'응력(stress_GPa) 은 유한한 숫자의 6성분 Voigt 또는 3×3 대칭 행렬이어야 한다: {stress_GPa!r}')",
  "    s = np.asarray(stress_GPa, float)\n"
  "    if s.shape == (6,):\n"
  "        s = np.array([[s[0], s[5], s[4]], [s[5], s[1], s[3]], [s[4], s[3], s[2]]])"),
 ("FK P1-11 g3_444_verified 엄격 bool (문자열 false 차단)",
  "                   g3_444_verified=(s.get('g3_444_verified') is True), g3_waiver=s.get('g3_waiver'))",
  "                   g3_444_verified=bool(s.get('g3_444_verified')), g3_waiver=s.get('g3_waiver'))"),
 ("FK P1-11 g4_redo_completed 엄격 bool (문자열 false 차단)",
  "    g4_redo_done = (gates.get('g4_redo_completed') is True)",
  "    g4_redo_done = bool(gates.get('g4_redo_completed'))"),
 ("FK P1-11 G4 면제 후보 범위 대조 (Ca 한정 면제 Mg 차단)",
  "        return all(verify_owner_decision(w, expected_choice='waive', root=root, expected_gate='G4',\n"
  "                                         candidate=r['element'], required_items=items_req or None)[0]\n"
  "                   for r in order)",
  "        return verify_owner_decision(w, expected_choice='waive', root=root, expected_gate='G4')[0]"),
 ("FK P1-11 G4 면제 항목 범위 대조 (E2 면제 far_KRA 차단)",
  "            if not isinstance(items, (list, tuple)) or not req_set.issubset({str(x) for x in items}):",
  "            if False:"),
 # FN R4 봉인·0단계 진입 차단 6건 + P2 신규 방어선
 ("FN P0-1 G0 역할별 실구조(도펀트 자리·공공 수) 대조",
  "                if actual_role_spec != G0_ROLE_SITE_SPEC[role]:",
  "                if False:"),
 ("FN P0-1 G0 NEB Zr 끝점 상태 일치 대조",
  "                if by_role_pack[r_i]['spec'] != by_role_pack[r_f]['spec']:",
  "                if False:"),
 ("FN P0-1 G0 NEB 끝점 결함 자리 동일 거부",
  "                if by_role_pack[r_i]['dop'] == by_role_pack[r_f]['dop'] and by_role_pack[r_i]['vac'] == by_role_pack[r_f]['vac']:",
  "                if False:"),
 ("FN P0-1 G0① 양립 불가 상태(8c↔4b) 동일 해시 거부",
  "                    if len(st_set) > 1:\n                        raise ValueError(f'{g}: 양립 불가 상태({sorted(st_set)})가 같은 geometry_hash ({gh}) 를 공유한다')",
  "                    if False:\n                        raise ValueError('dup')"),
 ("FN P0-1 G0① 같은 상태 cstar/second 동일 해시 거부",
  "                    if 'cstar' in r_set and 'second' in r_set:",
  "                    if False:"),
 ("FN P0-1 G0③ Zr 8c/4b C* 동일 geometry_hash 거부",
  "        if gh_8c is not None and gh_4b is not None and gh_8c == gh_4b:",
  "        if False:"),
 ("FN P0-1 G0② positions_dft 누락 시 공통 positions 대체 금지",
  "            pos_u = f.get('positions_uma')\n            pos_d = f.get('positions_dft')",
  "            pos_u = f.get('positions_uma', f.get('positions'))\n            pos_d = f.get('positions_dft', f.get('positions'))"),
 ("FN P0-1 G0② symbols_dft 누락 시 공통 symbols 대체 금지",
  "            syms_u = f.get('symbols_uma')\n            syms_d = f.get('symbols_dft')",
  "            syms_u = f.get('symbols_uma', f.get('symbols'))\n            syms_d = f.get('symbols_dft', f.get('symbols'))"),
 ("FN P0-1 G0② 공통 positions 불일치 검출",
  "                if pc.shape != (exp_nat, 3) or not np.isfinite(pc).all() or not np.allclose(pc, pu, atol=1e-4, rtol=0):",
  "                if False:"),
 ("FN P0-1 G0② 공통 symbols 불일치 검출",
  "                if not isinstance(f['symbols'], (list, tuple)) or list(f['symbols']) != list(syms_u):",
  "                if False:"),
 ("FN P0-2 G0④ E2 별도 요약 vs C*−released 직접 산출 불일치 거부",
  "                if abs(_dec_sub(u['value'], u_dec)) > Decimal('1e-6') or abs(_dec_sub(d['value'], d_dec)) > Decimal('1e-6'):",
  "                if False:"),
 ("FN P0-2 G0④ E2 released_geometry_hash 불일치 거부",
  "                if ek.get('released_geometry_hash') is not None and ek['released_geometry_hash'] != gh_r:",
  "                if False:"),
 ("FN P2 G0 UMA 0 동률 부호 불일치 (0 = 부호 없음)",
  "    return (a > 0 and b > 0) or (a < 0 and b < 0)",
  "    return math.copysign(1, a) == math.copysign(1, b)"),
 ("FN P0-3 dgap_record 도핑 출처(지문·경로·원출력) 보존",
  "        for k_ in DOPED_PROVENANCE_KEYS:\n            if g_doped.get(k_) is not None:\n                res[k_] = g_doped[k_]",
  "        pass"),
 ("FN P0-3 dgap_record 무도핑 기준 출처 분리 저장",
  "        if und_ref:\n            res['undoped_reference'] = und_ref",
  "        if False:\n            res['undoped_reference'] = und_ref"),
 ("FN P0-3 G1 명명 자리(dgap_zr_8c/4b) 명시적 site 필수",
  "        if require_site and rec.get('site') != site:",
  "        if False:"),
 ("FN P0-3 G1 8c/4b 양쪽 도핑 출처 실존·공통 대조 키 필수",
  "        if not common_pk:",
  "        if False:"),
 ("FN P0-3 G1 g0_parent ↔ G0 C* 해시 일치 대조",
  "                for gk in ('geometry_hash', 'g0_parent'):",
  "                for gk in ('geometry_hash',):"),
 ("FN P0-4 QE 점군 허용 오차 엄격화 (1e-5 vs 2e-3)",
  "def _crystal_point_group(axes, tau, tol=1e-5):",
  "def _crystal_point_group(axes, tau, tol=2e-3):"),
 ("FN P0-4 QE 점군 tau 누락 시 보수적 항등군 반환",
  "    if not tau:\n        return [np.eye(3, dtype=int)]",
  "    if not tau:\n        return lattice_ops or [np.eye(3, dtype=int)]"),
 ("FN P0-4 QE No symmetry found 출력 시 공간대칭 미인정",
  "        pg_ops = [np.eye(3, dtype=int)] if re.search(r'No symmetry found', seg) else _crystal_point_group(A_mat, lineage.get('tau'))\n"
  "        ok_grid, grid_msg =",
  "        pg_ops = _crystal_point_group(A_mat, lineage.get('tau'))\n"
  "        ok_grid, grid_msg ="),
 ("FN P1-2 생산 e4_gap_record 봉인 매니페스트 필수 (None 거부)",
  "    if not isinstance(manifest, dict):\n        raise ReadoutRefused('생산 E4 판독은 봉인된 매니페스트가 필수다 (manifest=None 또는 비-dict 거부)')",
  "    if False:\n        raise ReadoutRefused('none')"),
 ("FN P2 QE 공백 포함 저장 경로 전체 파싱",
  "    save_dirs = re.findall(r'Writing all to output data dir[ \\t]+([^\\r\\n]+)', seg)",
  "    save_dirs = re.findall(r'Writing all to output data dir\\s+(\\S+)', seg)"),
 ("FN P1-1 봉인 30칸 문자열 타입/공백 검증",
  "        if not _empty(sv_) and not _nonblank_str(sv_):",
  "        if False:"),
 ("FN P1-1 봉인 30칸 체크포인트/셸 64-hex SHA-256 검증",
  "        if not _empty(hv_) and not _is_sha256_hex(hv_):",
  "        if False:"),
 ("FN P1-1 봉인 PP 원소 지정 UPF 파일명 검증",
  "                elif not base_pp.lower().endswith('.upf') or not re.match(rf'^{re.escape(str(e))}[._-]', base_pp, re.I):",
  "                elif False:"),
 ("FN P1-1 봉인 PP 해시 64-hex(숫자 0 거부) 검증",
  "            if not _is_sha256_hex(psha):",
  "            if False:"),
 ("FN P1-1 봉인 PP 원소 간 해시 중복 거부",
  "                if sh_low in pp_seen_shas:",
  "                if False:"),
 ("FN P1-1 봉인 MP entries dict 타입 검증 (bool 거부)",
  "        if not isinstance(ent_raw, dict):",
  "        if False:"),
 ("FN P1-1 봉인 MP selected 비어 있음 거부",
  "                elif not isinstance(sel_ids, list) or not sel_ids or not all(_nonblank_str(x) for x in sel_ids):",
  "                elif False:"),
 ("FN P1-1 봉인 MP selected ⊆ all 포함 검증",
  "                elif not set(sel_ids).issubset(set(all_ids)):",
  "                elif False:"),
 ("FN P1-1 봉인 host.uma.a_conv_A 양수 검증",
  "        if not _num(a_uma) or float(a_uma) <= 0:",
  "        if False:"),
 ("FN P1-1 봉인 host.uma.a_conv_A ↔ prim_cell_A 정합 검증",
  "        elif a_from_prim is not None and abs(float(a_uma) - a_from_prim) > 1e-4:",
  "        elif False:"),
 ("FN P2 템플릿 QE 딕셔너리 deepcopy 격리",
  "        'uma_neb': copy.deepcopy(UMA_NEB), 'uma_relax': copy.deepcopy(UMA_RELAX), 'qe': copy.deepcopy(QE),",
  "        'uma_neb': UMA_NEB, 'uma_relax': UMA_RELAX, 'qe': QE,"),
 ("FN P2 CLI manifest-check 봉인 후 변조 검증",
  "    if a.cmd == 'manifest-check':\n        if m.get('seal'):",
  "    if a.cmd == 'manifest-check':\n        if False:"),
 ("FN P2 CLI mp-fill selected⊈all 거부 종료코드",
  "        if bad:\n            print('⛔ MP 채움 검증 실패: ' + ' · '.join(bad))\n            return 2",
  "        if False:\n            return 2"),
 # FQ R5 봉인·0단계 진입 차단 (P0-1 · P0-2 · P0-3 · P1 · P2) 신규 방어선
 ("FQ P0-1 MP docs 원본 목록 누락 거부",
  "    if not isinstance(docs, list) or not docs:\n        return f'MP 스냅숏 계 {c}.docs (원본 후보 문서 목록) 가 없어 select_shell({window:.2f}) 재검증을 못 한다'",
  "    if not isinstance(docs, list) or not docs:\n        return None"),
 ("FQ P0-1 MP selected 중복 ID 거부",
  "    if len(sel_ids) != len(set(sel_ids)):",
  "    if False:"),
 ("FQ P0-1 MP docs ID 집합 ≠ all ID 집합 거부",
  "    if seen_doc_ids != set(all_ids):",
  "    if False:"),
 ("FQ P0-1 MP select_shell(docs, 0.10) 재계산 일치 검증",
  "    if set(sel_ids) != set(exp_sel):",
  "    if False:"),
 ("FQ P0-1 MP 원본 shell_manifest SHA-256 대조",
  "            if not _is_sha256_hex(stored_sha) or raw_sha.lower() != stored_sha.lower():",
  "            if False:"),
 ("FQ P1 봉인 6종 동일 GBRV PP 이름 규칙 적용",
  "                elif not re.search(BN.GBRV_NAME, base_pp):",
  "                elif False:"),
 ("FQ P1 봉인 PP 디렉터리 실파일 SHA-256 대조",
  "                    elif _sha256_file(pp_path).lower() != sh_low:",
  "                    elif False:"),
 ("FQ P2 b0-fit 역순 E(V) 세 열 오름차순 정렬 저장",
  "                     ('volumes_A3', r['volumes_A3']), ('energies_eV', r['energies_eV']),",
  "                     ('volumes_A3', ev['volumes_A3']), ('energies_eV', ev['energies_eV']),"),
 ("FQ P2 봉인 volume_fractions ↔ volumes_A3 행별 대응 검증",
  "                    or any(abs(float(fr_) - float(vo_) / v_host) > B0_FRAC_TOL\n"
  "                           for vo_, fr_ in zip(b0_vols, b0_fracs))):",
  "                    or False):"),
 ("FQ P2 JSON 중복 키 거부 (object_pairs_hook)",
  "        if k in out:\n            raise ValueError(f'JSON 중복 키 거부: {k!r}')",
  "        if False:\n            raise ValueError(f'JSON 중복 키 거부: {k!r}')"),
 ("FQ P0-2 G0② cstar↔second 실제 점유 궤도 상이성",
  "                if by_role_pack[r_a]['orb']['orbit_id'] == by_role_pack[r_b]['orb']['orbit_id']:",
  "                if False:"),
 ("FQ P0-2 G0 E2 released 고정 도펀트 자리 보존",
  "    if rc['dop_typed'] != rr['dop_typed']:",
  "    if False:"),
 ("FQ P0-2 G0 E2 released far_site 허용 공공 이동 검증",
  "    if orr['orbit_id'] not in allowed_orbits or orr['v'] not in allowed_v_sets:",
  "    if False:"),
 ("FQ P0-2 G0② E4↔C* 실제 점유 궤도 일치",
  "                if by_role_pack[r_c]['orb']['orbit_id'] != by_role_pack[r_e4]['orb']['orbit_id']:",
  "                if False:"),
 ("FQ P0-2 G0② 힘 구조 site_check 재구성 거부",
  "            if sc_row['reconstructed']:",
  "            if False:"),
 ("FQ P0-2 G0④ E2 끝점 site_check 재구성 거부",
  "            if ep_c['site_check']['reconstructed']:",
  "            if False:"),
 ("FQ P0-2 G0⑥ E3 NEB 끝점 site_check 재구성 거부",
  "                if ep_n['site_check']['reconstructed']:",
  "                if False:"),
 ("FQ P0-2 G0⑥ Zr DFT 최저 상태 ↔ NEB_Zr 끝점 일치",
  "            if dft_lower_zr is not None and neb_zr_state != dft_lower_zr:",
  "            if False:"),
 ("FQ P0-2 G0⑥ NEB_CuI_initial ↔ CuI_cstar 궤도 일치",
  "            if cui_ni['orb']['orbit_id'] != cui_cs_ep['orb']['orbit_id']:",
  "            if False:"),
 ("FQ P0-3 물리 구조 지문 동종 원자 행 순열 불변",
  "        cand = sorted((el, _wrap_frac4(f - f0)) for el, f in zip(syms, fracs))",
  "        cand = [(el, _wrap_frac4(f - f0)) for el, f in zip(syms, fracs)]"),
 ("FQ P0-3 G1 생산 e4_gap_record 출처 필수 (일반 gap_record 거부)",
  "    if require_prod and not has_prod:",
  "    if False:"),
 ("FQ P0-3 G1 E4 봉인 매니페스트 SHA 일치",
  "    if manifest_sha256 is not None and msha.lower() != str(manifest_sha256).lower():",
  "    if False:"),
 ("FQ P0-3 G1 e4_provenance_sha256 무결성 검증",
  "    if obj['e4_provenance_sha256'].lower() != exp_dig.lower():",
  "    if False:"),
 ("FQ P0-3 G1 dgap_provenance_sha256 무결성 검증",
  "        if rec['dgap_provenance_sha256'].lower() != _dgap_provenance_digest(rec, und).lower():",
  "        if False:"),
 ("FQ P0-3 G1 도핑↔무도핑 자기 자신 차감 거부",
  "            if rec.get(hk) is not None and und.get(hk) is not None and rec[hk] == und[hk]:",
  "            if False:"),
 ("FQ P0-3 G1 E4 구조 지문 ↔ G0 DFT 이완 구조 일치",
  "            if not eq_r:",
  "            if False:"),
 ("FQ P0-3 G1 CuI↔Zr 원출력 재사용 거부",
  "            if isinstance(vc, str) and vc.strip() and isinstance(vz, str) and vz.strip() and vc.strip() == vz.strip():",
  "            if False:"),
 ("FQ P0-3 G1 공통 무도핑 호스트 원본 일치",
  "                    if u0.get(hk) != uk.get(hk):",
  "                    if False:"),
 ("FQ P0-3 G1 Zr 8c/4b 비대칭 g0_parent 누락 거부",
  "            if (by_site['8c'].get(gk_sym) is not None) != (by_site['4b'].get(gk_sym) is not None):",
  "            if False:"),
 ("FQ P0-3 CLI readout G1 manifest_sha256 전달",
  "                            manifest_sha256=sha)",
  "                            manifest_sha256=None)"),
 ("FQ P2 G1 상대 lineage_dir 오탐 방지 (절대 경로만 충돌 판정)",
  "                if _ldn and _is_abs_qe_path(_ldn):",
  "                if _ldn:"),
 # FT R6 봉인·0단계 진입 차단 5+2+1건 신규 방어선
 ("FT P0-1 MP 원본 JSON null/비-dict 거부",
  "        if sm_loaded and not isinstance(sm_raw, dict):",
  "        if False:"),
 ("FT P0-1 MP 원본 shell_manifest 부분계(subsystems) 완결 대조",
  "        if (not isinstance(subsystems, list) or not all(_nonblank_str(s) for s in subsystems)\n"
  "                or len(subsystems) != len(set(subsystems)) or set(subsystems) != set(exp_subs)):",
  "        if False:"),
 ("FT P0-1 MP 원본 n_docs ↔ docs 길이 일치",
  "        if isinstance(n_docs, bool) or not isinstance(n_docs, int) or n_docs != len(docs):",
  "        if False:"),
 ("FT P0-1 MP docs 화학식 원소 ⊆ chemsys 원소 검증",
  "        if not doc_els or not doc_els.issubset(allowed_els):",
  "        if False:"),
 ("FT P0-1 MP 원본 docs 내용 일치 (동일 ID 값 변조 거부)",
  "                        elif m_doc_map != r_doc_map:",
  "                        elif False:"),
 ("FT P0-1 MP 원본 query_date 일치",
  "            if not _nonblank_str(raw_date) or _get(m, 'mp_snapshot.query_date') != raw_date:",
  "            if False:"),
 ("FT P0-1 MP 원본 db_version 일치",
  "            if not _nonblank_str(raw_dbv) or _get(m, 'mp_snapshot.db_version') != raw_dbv:",
  "            if False:"),
 ("FT P0-1 MP source_binding_sha256 무결성 (mp-fill 후 변조 차단)",
  "        if not _is_sha256_hex(bind_sha) or exp_bind is None or bind_sha.lower() != exp_bind.lower():",
  "        if False:"),
 ("FT P0-1 공식 봉인 --official 시 원본 shell_manifest 필수",
  "        if shell_manifest is None:\n            miss.append('공식 봉인에는 원본 MP shell 파일(--shell-manifest)이 필수다')",
  "        if False:\n            miss.append('공식 봉인에는 원본 MP shell 파일(--shell-manifest)이 필수다')"),
 ("FT P1-1 PP 순수 파일명 강제 (하위 경로 구분자 거부)",
  "                if '/' in pfn or '\\\\' in pfn or base_pp != pfn or pfn in ('.', '..') or os.path.splitdrive(pfn)[0]:",
  "                if False:"),
 ("FT P1-1 PP 디렉터리 실파일 SHA 생성기 실경로 대조",
  "                    pp_path = os.path.join(pseudo_dir, pfn)",
  "                    pp_path = os.path.join(pseudo_dir, base_pp)"),
 ("FT P0-2 G0⑥ NEB 공공 정확히 1개 이동 검증",
  "    if len(left) != 1 or len(right) != 1:",
  "    if not left or not right:"),
 ("FT P0-2 G0⑥ escape_hops 비어 있음 보류",
  "    if not hops:\n        raise ValueError(f\"{label}: 초기 C* ({oi['orbit_id']}) 에 D04={d04_mode} 기준 허용 탈출 홉이 없다 (escape_hops 비어 있음)\")",
  "    if not hops:\n        return {'from': a_v, 'to': b_v, 'canon_key': (a_v, b_v), 'matched_hop': None, 'hops': [], 'allowed_by_key': {(a_v, b_v): None}, 'fam': fam, 'stab': fam.config_stabilizer(x_i, v_i)}"),
 ("FT P0-2 G0⑥ 초기 구조 보존 대칭 아래 비최근접 동궤도 홉 거부 (final_orbit 단독 우회 차단)",
  "    if b_v not in O._li_nbrs(cell3, a_v):\n        raise ValueError(f'{label}: 공공 이동 {a_v}→{b_v} 은 <100> 최근접 홉이 아니다')\n"
  "    stab = fam.config_stabilizer(x_i, v_i)\n"
  "    allowed_by_key = {\n"
  "        min((int(fam.pLi[g][h['from']]), int(fam.pLi[g][h['to']])) for g in stab): h\n"
  "        for h in hops\n"
  "    }\n"
  "    actual_key = min((int(fam.pLi[g][a_v]), int(fam.pLi[g][b_v])) for g in stab)\n"
  "    if actual_key not in allowed_by_key:",
  "    stab = fam.config_stabilizer(x_i, v_i)\n"
  "    allowed_by_key = {min((int(fam.pLi[g][h['from']]), int(fam.pLi[g][h['to']])) for g in stab): h for h in hops}\n"
  "    actual_key = min((int(fam.pLi[g][a_v]), int(fam.pLi[g][b_v])) for g in stab)\n"
  "    if of['orbit_id'] not in {h['final_orbit'] for h in hops}:"),
 ("FT P0-2 G0⑥ 초기 구조 보존 대칭 아래 오껍질 NN 홉 거부",
  "    if actual_key not in allowed_by_key:",
  "    if False:"),
 ("FT P0-2 G0⑥ E3 끝점 final_geometry_hash 필수 및 일치",
  "                if not _nonblank_str(e3k.get('final_geometry_hash')) or e3k['final_geometry_hash'] != ep_f_gh:",
  "                if False:"),
 ("FT P0-2 G0⑥ E3 다중 홉 시 uma_escape_hops 필수",
  "                if cand_list is not None or len(hi['hops']) > 1:",
  "                if False:"),
 ("FT P0-2 G0⑥ 선택된 NEB 홉이 UMA 최저 탈출 홉인지 검증",
  "                    if chosen_u_dec > min_u_dec:",
  "                    if False:"),
 ("FT P1-2 G0① 같은 계열 UMA 둘째 < C* 순서 모순 거부",
  "                    if _to_dec(sec_st[0]['uma']['value']) < _to_dec(cs_st[0]['uma']['value']):",
  "                    if False:"),
 ("FT P0-3 G1 실차원 셀 크기 불일치 거부 (1.05배 팽창 차단)",
  "    if max_cell_diff > cell_tol_A or max_len_diff > cell_tol_A or vol_rel_diff > vol_rel_tol:",
  "    if False:"),
 ("FT P0-3 G1 무도핑 호스트 실차원 셀/좌표 ↔ G0 undoped 대조",
  "            if not eq_u:",
  "            if False:"),
 ("FT P0-3 G1 CuI E4 부모 ↔ G0 CuI C* 대조",
  "            if dgap_cui.get(gk) is not None and dgap_cui.get(gk) != exp_cui_gh:",
  "            if False:"),
 ("FT P0-3 실차원 물리 구조 지문에 셀 크기(axes_A·vol_A3) 포함",
  "        'axes_A': [[round(float(x), 3) for x in row] for row in A],\n"
  "        'vol_A3': round(abs(float(np.linalg.det(A))), 2),",
  "        'axes_norm': [[round(float(x), 5) for x in row] for row in (A / n0)],"),
 ("FT P0-4 G1 Δgap 상태/표지 ↔ 두 E4 원판정 재유도 일치",
  "        if rec.get('status') != exp_st or sorted(set(got_fl)) != exp_fl or len(got_fl) != len(exp_fl):",
  "        if False:"),
 ("FT P0-4 E4 원판정 status/flags ↔ SCF/NSCF 원고유값 금속 판정 일치",
  "        if (e4_st != exp_e4_st or sorted(e4_fl) != exp_e4_fl\n"
  "                or abs(_to_dec(obj['e4_gap_eV']) - exp_e4_gap) > Decimal('1e-9')):",
  "        if False:"),
 ("FT P0-5 gap_record 십진 정확 뺄셈 (CBM−VBM 부동소수점 오차 제거)",
  "    gs['gap'] = float(_dec_sub(gs['cbm'], gs['vbm']))\n    gn['gap'] = float(_dec_sub(gn['cbm'], gn['vbm']))",
  "    pass"),
 ("FT P0-5 sub() 십진 정확 뺄셈 (0.10 eV 경계 부동소수점 오차 제거)",
  "    v = float(_dec_sub(a['value'], b['value']))",
  "    v = a['value'] - b['value']"),
 ("FT P0-5 G0③ Zr 8c−4b 십진 정확 뺄셈 (-1.7−(-1.6)=-0.10 경계)",
  "            d_dft_dec = _dec_sub(r8['dft']['value'], r4['dft']['value'])",
  "            d_dft_dec = float(r8['dft']['value']) - float(r4['dft']['value'])"),
 ("FT P2 G1 QE 7자리 반올림 경계 원소별 PBC 동등성 판정 (1e-5 Å)",
  "        if g0_e4_geoms and g0_e4_geoms.get(role_label) and rec.get('structure_geometry') is not None:",
  "        if False:"),
 # FW R7 봉인·0단계 진입 차단 (P0-1 · P0-2 · P0-3 · P0-4 · P1 · P2) 신규 방어선
 ("FW P0-1 MP 공통 부분계 후보 ID 집합 계 간 일치 검증",
  "            if set(other_docs) != set(ref_docs):",
  "            if False:"),
 ("FW P0-1 MP 동일 material_id 선택 필드 계 간 일치 검증",
  "                if nd != prev_nd:",
  "                if False:"),
 ("FW P0-1 MP 계별 선택 후보상 대상 조성 원자 수지 가능성 검증",
  "            if not ok_bal:",
  "            if False:"),
 ("FW P0-1 MP 비음(α≥0) 원자 수지 LP 콘 가능성 검증",
  "    if not res.success or res.x is None:\n        return False, f'대상 조성 {target} 비음(α≥0) 원자 수지 불가'",
  "    if not res.success or res.x is None:\n        return True, None"),
 ("FW P2 MP 원본 selected 중복 설명 필드(formula_pretty 등) ↔ docs 교차 대조",
  "            if fk in sd and sd[fk] != cd.get(fk):",
  "            if False:"),
 ("FW P0-2 G0 역방향 역할 선언 cell_A ↔ 봉인 host.dft 3×3×3 셀 대조",
  "                    if not ok_rc:",
  "                    if False:"),
 ("FW P0-2 G0 역방향 역할 선언 a_conv_A ↔ 봉인 host.dft 대조",
  "                    if not _num(f['a_conv_A']) or abs(float(f['a_conv_A']) - dft_ref['a_conv_A']) > 5e-4:",
  "                    if False:"),
 ("FW P0-2 G0 역방향 무힌트 좌표 추정 격자 ↔ 봉인 host.dft 대조",
  "                    if a_diag_r is not None and abs(a_diag_r - dft_ref['a_conv_A']) / dft_ref['a_conv_A'] > 0.03:",
  "                    if False:"),
 ("FW P0-2 G1 무도핑 E4 기준 봉인 host.dft 독립 도출 (G0 forward UMA 분리)",
  "        ref_u_geom = dft_host_ref['phys_geom'] if dft_host_ref is not None else (g0_e4_geoms.get('undoped') if g0_e4_geoms else None)",
  "        ref_u_geom = g0_e4_geoms.get('undoped') if g0_e4_geoms else None"),
 ("FW P0-2 G1 도핑 E4 실차원 셀 ↔ 봉인 host.dft 3×3×3 공통 셀 대조",
  "            if not ok_dc:",
  "            if False:"),
 ("FW P0-3 _dgap_provenance_digest 십진 정확 문자열 해시 (12자리 반올림 제거)",
  "        'value': _dec_canon_str(res.get('value')),",
  "        'value': round(float(res['value']), 12) if _num(res.get('value')) else None,"),
 ("FW P0-3 _verify_g1_dgap_record 저장 Δgap ≠ 원 E4 십진 정확 차이 보류",
  "            if _to_dec(rec['value']) != _to_dec(float(exact_dgap_dec)):",
  "            if False:"),
 ("FW P0-3 _g1_classify_one 원 E4 십진 차이 직접 분류 및 1-ULP 경계 불일치 보류",
  "        if (_to_dec(v['value']) != _to_dec(float(exact_dec))\n"
  "                or (_dec_cmp(v['value'], t) >= 0) != (_dec_cmp(exact_dec, t) >= 0)):",
  "        if False:"),
 ("FW P0-3 G1 G0③ tested 보수 직접 소비 (meV_conversion 상보성 일치)",
  "    near = (not c3_tested) if isinstance(c3_tested, bool) else _g1_zr_near(delta_dec)",
  "    near = _g1_zr_near(delta)"),
 ("FW P0-4 G0② Zr 4b C*/second 봉인 846 검색 문법 검증 (parse_and_verify_orbit_id)",
  "                parse_and_verify_orbit_id(by_role_pack[role_s]['orb']['orbit_id'], site_s, kv_s, n=3)",
  "                pass"),
 ("FW P1 G0⑥ 서로 모순되는 홉 표기(hop_id 대 from/to · from_site/to_site) 거부",
  "    if len(uniq_keys) > 1:",
  "    if False:"),
 ("FW P1 G0⑥ E3_escape from/to 표기 추출 및 대조",
  "    for ka, kb, tag in (('from', 'to', 'from/to'), ('from_site', 'to_site', 'from_site/to_site')):",
  "    for ka, kb, tag in (('from_site', 'to_site', 'from_site/to_site'),):"),
 ("FW P1 G0⑥ 선택된 uma_escape_hops 행 끝점 해시 필수",
  "                    if not _nonblank_str(chosen_row.get('initial_geometry_hash')) or chosen_row['initial_geometry_hash'] != ep_i_gh:",
  "                    if chosen_row.get('initial_geometry_hash') is not None and chosen_row['initial_geometry_hash'] != ep_i_gh:"),
 ("FW P1 G0⑥ Zr 동률(ΔE=0) 선언 site ↔ 실제 NEB_Zr 끝점 자리 대조",
  "                if neb_zr_state is not None and e3k['site'] != neb_zr_state:",
  "                if False:"),
 # FZ R8 봉인·0단계 진입 차단 (P0-1 · P0-2 · P1 · P2-1 · P2-2 · P3) 신규 방어선
 ("FZ P0-1 MP 엄격 양의 정수 화학식 파서 (소수식 Li1.9S 차단)",
  "def _mp_strict_formula_counts(formula_pretty):\n    \"\"\"FZ P0-1 (12-16 개정): 엄격한 양의 정수 화학식만 허용한다 — 소수 · 0 · 선행 0 · 지수 · 앞뒤 공백 · 빈 괄호 · 짝 안 맞는 괄호는 None.\n    괄호 배수는 이 파서가 직접 센다 (MP formula_pretty 가 실제로 준다 — 12-16 gabia 스냅숏 6 개: Li(TaS2)2 · Li(TiS2)2 ·\n    Li(ZrS2)2 · Li7(Cu6S5)2 · Li5(NbS2)7 · Li7(SbS)2). ⚠ 공용 dissolution_energy.formula_counts 는 괄호를 못 읽는다\n    (Li(TaS2)2 → Li1 Ta1 S2) — MP 화학식은 그 함수로 세지 않고 이 함수로만 센다 (옛 판은 그 함수와 같은 답만 받아서\n    괄호 배수를 다 거부했고, 실제 스냅숏이 mp-fill 에서 막혔다).\"\"\"\n    if not _nonblank_str(formula_pretty):\n        return None",
  "def _mp_strict_formula_counts(formula_pretty):\n    import dissolution_energy as DE\n    if not _nonblank_str(formula_pretty):\n        return None\n    s_ = formula_pretty.strip()\n    return (DE.formula_counts(s_) or None) if re.fullmatch(r'(?:[A-Z][a-z]?(?:\\d+(?:\\.\\d+)?)?|[()])+', s_) else None"),
 ("FZ P0-1 개정 (12-16) MP 괄호 배수를 곱한다 (Li(TaS2)2 → Ta 2 · S 4)",
  "                stack[-1][el] = stack[-1].get(el, 0) + cnt * mul",
  "                stack[-1][el] = stack[-1].get(el, 0) + cnt"),
 ("FZ P0-1 개정 (12-16) MP 괄호 배수 선행 0 거부 (Li(TaS2)02)",
  "            m_mul = re.match(r'[1-9]\\d*', s[pos:])",
  "            m_mul = re.match(r'\\d+', s[pos:])"),
 ("FZ P0-1 개정 (12-16) MP 빈 괄호 거부 (Li()2)",
  "            if len(stack) == 1 or not has_elem[-1]:",
  "            if len(stack) == 1:"),
 ("FZ P0-1 개정 (12-16) MP 짝 안 맞는 괄호 거부 (Li(TaS2)",
  "    if len(stack) != 1 or not stack[0]:",
  "    if not stack[0]:"),
 ("FZ P0-1 _mp_can_balance_target 비정수 선택 상 즉시 거부",
  "        cnts = _mp_strict_formula_counts(fp)\n        if not cnts:\n            return False, f'양의 정수 화학식이 아닌 선택 상: {fp!r}'",
  "        cnts = DE.formula_counts(fp.strip()) if _nonblank_str(fp) else None\n        if not cnts:\n            continue"),
 ("FZ P0-2 G0 순방향 역할 선언 cell_A ↔ 봉인 host.uma 3×3×3 셀 대조",
  "                    if not ok_fc:",
  "                    if False:"),
 ("FZ P0-2 G0 순방향 역할 선언 a_conv_A ↔ 봉인 host.uma 대조",
  "                    if not _num(f['a_conv_A']) or abs(float(f['a_conv_A']) - uma_ref['a_conv_A']) > 5e-4:",
  "                    if False:"),
 ("FZ P0-2 G0 공식/봉인 판독 힘 행 실제 cell_A 필수 (누락 보류)",
  "            if require_cell_eff and cell_arr is None:",
  "            if False:"),
 ("FZ P0-2 G0 선언 cell_A ↔ a_conv_A 내부 모순 거부",
  "                if not ok_cons:",
  "                if False:"),
 ("FZ P0-2 CLI readout G0 봉인 host.uma 전달",
  "        out['G0'] = gate_g0(res.get('g0', {}), dec, host_dft=dft_host_m, host_uma=uma_host_m)",
  "        out['G0'] = gate_g0(res.get('g0', {}), dec, host_dft=dft_host_m)"),
 ("FZ P1 G0⑥ E3 선택행 원값 직접 판정 분기 (요약 반올림 우회 차단)",
  "            if chosen_u_dec is not None:",
  "            if False:"),
 ("FZ P1 G0⑥ E3 선택행 원값 vs 요약 반올림 경계 판정 불일치 보류",
  "                if chosen_pass != rows6[k]:",
  "                if False:"),
 ("FZ P2-1 MP 원본 selected 중복 필드 엄격 타입 일치 (bool vs int 0/1 차단)",
  "            if fk in sd and type(sd[fk]) is not type(cd.get(fk)):",
  "            if False:"),
 ("FZ P2-1 MP 원본 selected deprecated 엄격 bool 일치 (int 0 차단)",
  "            if not isinstance(s_dep, bool) or not isinstance(c_dep, bool) or s_dep is not c_dep:",
  "            if bool(s_dep) != bool(c_dep):"),
 ("FZ P2-1 MP 원본 selected xyz_file 기대 파일명 일치 검증",
  "            if not _nonblank_str(s_xyz) or os.path.basename(s_xyz.replace('\\\\', '/')) != exp_xyz:",
  "            if False:"),
 ("FZ P2-2 G0⑥ 중첩 hop_id dict 펼침 및 대칭 정규화",
  "        if isinstance(hid, dict):",
  "        if False:"),
 ("FZ P3 mp-fill 검증 실패 시 기존 매니페스트 파일 보존 (검증 후 쓰기)",
  "        bad = [x for x in manifest_missing(m_cand, shell_manifest=a.shell_manifest)\n               if ('MP' in x or 'mp_snapshot' in x) and x != '빈 칸 mp_snapshot.id_migration_note']\n        if bad:\n            print('⛔ MP 채움 검증 실패: ' + ' · '.join(bad))\n            return 2\n        _dump(m_cand, a.manifest)",
  "        _dump(m_cand, a.manifest)\n        bad = [x for x in manifest_missing(m_cand, shell_manifest=a.shell_manifest)\n               if ('MP' in x or 'mp_snapshot' in x) and x != '빈 칸 mp_snapshot.id_migration_note']\n        if bad:\n            print('⛔ MP 채움 검증 실패: ' + ' · '.join(bad))\n            return 2"),
 # GC R9 봉인·0단계 진입 차단 (P0 · P1 · P2 · P3) 신규 방어선
 ("GC P0 G0 비결속 호출 비정방 cell_A 입방 3×3×3 검증",
  "                    if not ok_cub:",
  "                    if False:"),
 ("GC P0 _align_positions_to_smap 주기경계 원형 평균 정렬 (4a +A[0] 이미지 동등성)",
  "    ang = np.angle(np.mean(np.exp(2j * np.pi * df), axis=0)) / (2.0 * np.pi)\n"
  "    df_c = (df - ang) - np.rint(df - ang)\n"
  "    shift_f = ang + np.median(df_c, axis=0)",
  "    shift_f = np.mean(df, axis=0)"),
 ("GC P0 _estimate_a_conv_from_smap 유효 쌍 없을 때 DFT 기본값 무음 폴백 금지",
  "            if len(ok_r):\n"
  "                a_est = float(np.median(ok_r)) * 4.0 / math.sqrt(3.0)\n"
  "                if 4.0 <= a_est <= 8.0:\n"
  "                    return a_est\n"
  "    return None",
  "            if len(ok_r):\n"
  "                a_est = float(np.median(ok_r)) * 4.0 / math.sqrt(3.0)\n"
  "                if 4.0 <= a_est <= 8.0:\n"
  "                    return a_est\n"
  "    return (4.0 * O.V_PRIM_DFT) ** (1.0 / 3.0)"),
 ("GC P0 _estimate_a_conv_from_smap cell_A 제공 시 최소 이미지 거리 사용",
  "                    r_real = _mic_dist(c_arr, diff_pos)",
  "                    r_real = np.linalg.norm(diff_pos, axis=1)"),
 ("GC P1 readout E3 원문 JSON Decimal 토큰 주입 (17자리 경계 손실 차단)",
  "            _apply_exact_e3_decimals(raw_res, exact_res)",
  "            pass"),
 ("GC P1 _num 유한 Decimal 허용 (E3 원문 Decimal 형식 검증)",
  "    if isinstance(x, Decimal):\n        return x.is_finite()",
  "    if isinstance(x, Decimal):\n        return False"),
 ("GC P1 _dec_sub 동적 정밀도 십진 차 (28자리 초과 경계 반올림 차단)",
  "    with localcontext() as ctx:\n        ctx.prec = need_prec\n        return da - db",
  "    with localcontext() as ctx:\n        ctx.prec = 28\n        return da - db"),
 ("GC P2 MP 원본 selected 필수 핵심 필드(formula_pretty·theoretical·energy_above_hull) 누락 거부",
  "            if req_k not in sd:",
  "            if False:"),
 ("GC P2 MP 원본 selected xyz_file 필수 누락 거부 (shell-fetch / xyz_file 보유 계)",
  "        if require_xyz and 'xyz_file' not in sd:",
  "        if False:"),
 ("GC P3 _dump 임시 파일 + os.replace 원자적 교체 (쓰기 중단 시 원본 0바이트 손상 방지)",
  "def _dump(obj, p):\n"
  "    target = os.fspath(p)\n"
  "    parent = os.path.dirname(os.path.abspath(target)) or '.'\n"
  "    os.makedirs(parent, exist_ok=True)\n"
  "    fd, tmp_path = tempfile.mkstemp(prefix='.tmp_li2s_', suffix='.json', dir=parent)\n"
  "    try:\n"
  "        with os.fdopen(fd, 'w', encoding='utf-8') as fh:\n"
  "            json.dump(obj, fh, ensure_ascii=False, indent=1, default=lambda x: x.tolist() if hasattr(x, 'tolist') else str(x))\n"
  "            fh.flush()\n"
  "            try:\n"
  "                os.fsync(fh.fileno())\n"
  "            except OSError as exc:\n"
  "                if exc.errno not in (\n"
  "                    errno.EINVAL, errno.EBADF, errno.EROFS,\n"
  "                    getattr(errno, 'ENOTSUP', errno.EINVAL),\n"
  "                    getattr(errno, 'EOPNOTSUPP', errno.EINVAL),\n"
  "                ):\n"
  "                    raise\n"
  "        os.replace(tmp_path, target)\n"
  "    except BaseException:\n"
  "        try:\n"
  "            os.unlink(tmp_path)\n"
  "        except OSError:\n"
  "            pass\n"
  "        raise",
  "def _dump(obj, p):\n"
  "    with open(p, 'w', encoding='utf-8') as fh:\n"
  "        json.dump(obj, fh, ensure_ascii=False, indent=1, default=lambda x: x.tolist() if hasattr(x, 'tolist') else str(x))"),
 # GF R10 최종 GO 해제조건 (P1) + 비차단 닫기 (P2 · P3) 신규 방어선
 ("GF P1 _dec_sub db==0 원값 무반올림 반환 (29자리+ 영 피연산자 정밀도 보존)",
  "    if db == 0:\n        return da",
  "    if db == 0:\n        return da - db"),
 ("GF P1 _dec_sub da==0 copy_negate 무반올림 반환 (29자리+ 영 피연산자 정밀도 보존)",
  "    if da == 0:\n        return db.copy_negate()",
  "    if da == 0:\n        return da - db"),
 ("GF P2 MP 원본 전체 chemsys 통합 xyz_file 필수 판정 (what 부재 혼합 계 누락 차단)",
  "                raw_req_xyz = raw_from_fetch or any(\n"
  "                    isinstance(sd_, dict) and 'xyz_file' in sd_\n"
  "                    for v_ in raw_cs.values() if isinstance(v_, dict) and isinstance(v_.get('selected'), list)\n"
  "                    for sd_ in v_['selected']\n"
  "                )",
  "                raw_req_xyz = raw_from_fetch"),
 ("GF P2 gate_g0 봉인 manifest 제공 시 require_cell=False 우회 차단",
  "    require_cell_eff = (\n"
  "        True if manifest is not None else (\n"
  "            (host_uma is not None or host_dft is not None)\n"
  "            if require_cell is None else bool(require_cell)\n"
  "        )\n"
  "    )",
  "    require_cell_eff = (\n"
  "        (manifest is not None or host_uma is not None or host_dft is not None)\n"
  "        if require_cell is None else bool(require_cell)\n"
  "    )"),
 ("GF P3 _dump fsync 실제 I/O 오류(EIO·ENOSPC) 전파 및 원본 보존",
  "            except OSError as exc:\n"
  "                if exc.errno not in (\n"
  "                    errno.EINVAL, errno.EBADF, errno.EROFS,\n"
  "                    getattr(errno, 'ENOTSUP', errno.EINVAL),\n"
  "                    getattr(errno, 'EOPNOTSUPP', errno.EINVAL),\n"
  "                ):\n"
  "                    raise",
  "            except OSError:\n"
  "                pass"),
]


# ── dissolution_energy (껍질 LP · 껍질 후보 갈래) ───────────────────────────────
M_DIS = [
 ("LP 수지 (rank)", "    if int(np.linalg.matrix_rank(np.column_stack([A, b]))) > r:", "    if False:"),
 ("LP α ≥ 0", "        if (x < -tol).any():\n            continue", "        if False:\n            continue"),
 ("LP 에너지 숫자", "        if isinstance(en, bool) or not isinstance(en, (int, float)) or not math.isfinite(en):", "        if False:"),
 ("LP 최저", "    emin = min(verts.values())", "    emin = max(verts.values())"),
 ("LP 동점 기록", "    best = sorted((k for k, v in verts.items() if v <= emin + tie_eV), key=names)",
  "    best = [min(verts, key=verts.get)]"),
 ("LP 대상 밖 원소 상 뺌", "        (dropped if any(n and e not in els for e, n in p['counts'].items()) else use).append(p)",
  "        use.append(p)"),
 ("껍질 후보 자르기 없음", "window=window, max_n=None, max_sites=None, fallback_lowest=False)",
  "window=window, max_n=4, max_sites=200, fallback_lowest=False)"),
 ("껍질 후보 '창 밖 최저' 안 넣음", "max_n=None, max_sites=None, fallback_lowest=False)", "max_n=None, max_sites=None, fallback_lowest=True)"),
 ("관측 최저 늘 넣음", "    if obs and all(p[0]['material_id'] != obs[0]['material_id'] for p in picked):", "    if False:"),
 ("창 None 거부", "    if window is None:\n        raise ValueError('창 (eV/atom) 이 없다 — 조용히", "    if False:\n        raise ValueError('창 (eV/atom) 이 없다 — 조용히"),
 ("부분계 = 원소 하나부터", "    return ['-'.join(c) for r in range(1, len(els) + 1) for c in itertools.combinations(els, r)]",
  "    return ['-'.join(c) for r in range(2, len(els) + 1) for c in itertools.combinations(els, r)]"),
 ("shell-fetch 실패 기록", "                man['missing'].append(f'{cs}:{sub}')", "                pass"),
]

# ── build_neb_inputs (중성 셀 갈래) ───────────────────────────────────────────
M_NEB = [
 ("중성 tot_charge 0", 'f"    ecutrho         = {ECUTRHO}", "    tot_charge      = 0.0"]',
  'f"    ecutrho         = {ECUTRHO}", "    tot_charge      = -1"]'),
 ("nscf 고정 점유", "        system += [f\"    nbnd            = {nbnd}\", \"    occupations     = 'fixed'\"]",
  "        system += [f\"    nbnd            = {nbnd}\", \"    occupations     = 'smearing'\"]"),
 ("nbnd = nelec/2·1.35 + 8", "    nbnd = int(nelec / 2 * 1.35) + 8", "    nbnd = int(nelec / 2) + 8"),
 ("홀수 전자 거부", "    if abs(nelec - round(nelec)) > 1e-6 or int(round(nelec)) % 2:", "    if abs(nelec - round(nelec)) > 1e-6:"),
 ("z_valence 없음 거부", "    if lost:\n        raise ValueError(f\"z_valence 를 못 읽었다", "    if False:\n        raise ValueError(f\"z_valence 를 못 읽었다"),
 ("PP 가 pool 에 없음", "        if e not in pool:\n            raise ValueError(f\"{e} PP 가 pool 에 없다\")",
  "        if False:\n            raise ValueError(f\"{e} PP 가 pool 에 없다\")"),
 ("GBRV 이름 꼴", "        if pp_name_pattern and not re.search(pp_name_pattern, pool[e]):", "        if False:"),
 ("모르는 단계 거부", "    if stage not in NEUTRAL_STAGES:", "    if False:"),
 ("nscf 4×4×4", "    k = list(NEUTRAL_NSCF_K) if stage == \"nscf\" else (list(kpts) if kpts is not None else kmesh(cell, kdens))",
  "    k = (list(kpts) if kpts is not None else kmesh(cell, kdens))"),
 ("scf 띠 찍기 (verbosity high)", "    if stage in (\"scf\", \"nscf\"):\n        control.append", "    if stage in (\"nscf\",):\n        control.append"),
 ("NEB 마지막 상 필수", "        if final_atoms is None:\n            raise ValueError(\"NEB 은 final_atoms", "        if False:\n            raise ValueError(\"NEB 은 final_atoms"),
 ("NEB 끝점 원자 순서", "        if final_atoms.get_chemical_symbols() != sym or len(final_atoms) != len(atoms):", "        if False:"),
 ("NEB 끝점 셀 같음", "        if not np.allclose(final_atoms.cell.array, cell, atol=1e-6):", "        if False:"),
 ("NEB 끝점 같음 (0.5 Å)", "        if dmax < 0.5:\n            raise ValueError(f\"두 끝점이 사실상 같다",
  "        if False:\n            raise ValueError(f\"두 끝점이 사실상 같다"),
 ("NEB 상 수 ≥ 3", "        if images < 3:", "        if False:"),
 ("CI 체크포인트 (.path)", "        if ci and not os.path.isfile(os.path.join(out_dir, f\"{prefix}.path\")):", "        if False:"),
 ("CI scheme auto", "f\"  CI_scheme       = '{'auto' if ci else 'no-CI'}'\"", "f\"  CI_scheme       = 'no-CI'\""),
 ("relaxed_rows 수렴만", "    if i2 < 0 or e2 < 0 or j2 < 0:", "    if False:"),
 ("relaxed_rows 원자 목록", "    if not rows or [r[0] for r in rows] != list(symbols):", "    if not rows:"),
 ("P0-3 목표 조성 target_formula 필수", '    if target_formula is None:\n        raise ValueError("목표 조성(target_formula)을 명시해야 한다 — 짝수 전자 수만으로 중성 도핑 셀 입력을 쓰지 않는다")\n    target_counts = _parse_composition(target_formula)',
  '    target_counts = actual_counts if target_formula is None else _parse_composition(target_formula)'),
 ("P0-3 목표 조성 일치 (짝수 전자 오조성 차단)", "    if actual_counts != target_counts:", "    if False:"),
 ("P0-4 relaxed_rows 마지막 PWSCF 세그먼트", "    seg = _last_pwscf_segment(txt)", "    seg = txt"),
 ("P0-4 relaxed_rows End coords 뒤 JOB DONE 순서", "    j2 = seg.find(\"JOB DONE\", e2) if e2 >= 0 else -1", "    j2 = seg.find(\"JOB DONE\")"),
 ("FH P0-4 relaxed_rows 명시적 bfgs/SCF 실패 거부",
  '    if "bfgs failed" in low or "convergence not achieved" in low or "error in routine" in low:',
  '    if False:'),
 ("FH P0-4 relaxed_rows 양성 bfgs converged 표지 필수",
  '    if not re.search(r"\\bbfgs converged\\b", seg[:i2], re.I):',
  '    if False:'),
 ("FK P1-9 relaxed_rows 비유한(NaN/Inf) 최종 좌표 거부",
  "            if not all(math.isfinite(v) for v in xyz):\n                return None",
  "            if False:\n                return None"),
]

# ── li2s_stage0_run (0 단계 kgy 구동기 · 2026-12-16) ─────────────────────────
M_RUN = [
 ("봉인 형식 (64 자리 16진)", "    if not isinstance(expect_seal, str) or not re.fullmatch(r'[0-9a-f]{64}', expect_seal):",
  "    if not isinstance(expect_seal, str):"),
 ("봉인 없는 매니페스트 거부", "    if not seal:\n        raise Stop('봉인 안 된", "    if False:\n        raise Stop('봉인 안 된"),
 ("블록이 기대한 봉인과 같아야", "    if seal != expect_seal:\n", "    if False:\n"),
 ("봉인 검증 (verify_official_seal)", "        got = S.verify_official_seal(m, sp, pd, root=ROOT)", "        got = expect_seal"),
 ("fairchem · ase 판 = 봉인", "        if got[key] != ctx['sw'][key]:", "        if False:"),
 ("판을 못 읽으면 거부", "            raise Stop(f'{dist} 판을 못 읽었다", "            continue\n            raise Stop(f'{dist} 판을 못 읽었다"),
 ("ase 판도 본다", "    for dist, key in (('fairchem-core', 'fairchem'), ('ase', 'ase')):", "    for dist, key in (('fairchem-core', 'fairchem'),):"),
 ("HF_HUB_OFFLINE=1 필수", "    if os.environ.get('HF_HUB_OFFLINE') != '1':", "    if False:"),
 ("CUDA 안 보이면 거부", "        if not torch.cuda.is_available():", "        if False:"),
 ("연 .pt 정확히 하나", "    if len(pts) != 1:", "    if len(pts) == 0:"),
 ("연 체크포인트 해시 = 봉인", "    if S._sha256_file(pts[0]) != ctx['ck_sha']:", "    if False:"),
 ("기록 봉인 = 이번 봉인", "    if rec.get('manifest_sha256') != ctx['seal']:", "    if False:"),
 ("열거 계획 밖 배치 거부", "    if role == 'enum' and oid not in _expected_set(name):", "    if False:"),
 ("에너지 단위 · 상태 일치", "    if rec['energy'].get('unit') != 'eV/cell' or rec.get('state') != rec['energy']['status']:", "    if False:"),
 ("자리 바뀜인데 ok 거부", "    if rec['reconstructed'] and rec['state'] == 'ok':", "    if False:"),
 ("표지 = 자리 바뀜뿐", "    if rec['state'] == 'flagged' and not rec['reconstructed']:", "    if False:"),
 ("기록 조성 = 묶음", "    if composition(syms) != S.G0_ROLE_COMPOSITION[FAMILIES[name]['comp_role']]:", "    if False:"),
 ("기록 좌표 유한", "    if P.shape != (len(syms), 3) or not np.isfinite(P).all():", "    if False:"),
 ("기록 벽시계", "    if _fin(rec.get('wall_s')) is None or rec['wall_s'] < 0:", "    if False:"),
 ("잘린 마지막 줄 멈춤", "        if not tolerate_tail:\n", "        if False:\n"),
 ("남의 조각 꼬리만 건너뜀", "tolerate_tail=(own is not None and os.path.abspath(p) != os.path.abspath(own))", "tolerate_tail=(own is not None)"),
 ("조각 나눔 i::n", "    mine = items[shard_i::shard_n]", "    mine = items"),
 ("이어 돌기 — 기록 있는 배치 건너뜀", "    return mine, [it for it in mine if it not in done], own", "    return mine, list(mine), own"),
 ("init — 설정이 다르면 섞지 않음", "        if {k: v for k, v in old.items() if k != 'created'} != meta:", "        if False:"),
 ("require_run — init 먼저", "    if not os.path.exists(p):\n        raise Stop(f'{_rel(p)} 이 없다", "    if False:\n        raise Stop(f'{_rel(p)} 이 없다"),
 ("require_run — 설정이 다르면 멈춤", "    if {k: v for k, v in old.items() if k != 'created'} != _run_meta(ctx)[1]:", "    if False:"),
 ("고르기: 빠진 배치", "        if p['missing_orbits']:\n", "        if False:\n"),
 ("고르기: 실패 배치", "        if p['failed_orbits']:\n", "        if False:\n"),
 ("Se · 무도핑은 ok 여야", "        elif rs[0]['state'] != 'ok':", "        elif False:"),
 ("고르기 문제 → 멈춤 (UMA · QE 입력 없음)", "    if problems:\n        raise Stop('고르기 멈춤", "    if False:\n        raise Stop('고르기 멈춤"),
 ("released.jsonl 중복 거부", "        if r['role'] != 'released' or key in have:", "        if False:"),
 ("기록된 풀어낸 상태 = far_site", "                if r['orbit_id'] != fs['released_orbit'] or r['V'] != sorted(int(i) for i in fs['released']['V']):",
  "                if False:"),
 ("E2 승자 없음 → 문제", "        if not win:\n", "        if False:\n"),
 ("E2 문제 → 멈춤", "    if problems:\n        raise Stop('E2 멈춤", "    if False:\n        raise Stop('E2 멈춤"),
 ("앞방향 단일점 = 이완 기록 (SP 허용치)", "    if abs(e_sp - rec['energy']['value']) > SP_RELAX_TOL_EV:", "    if False:"),
 ("PP 원본 해시 = 봉인", "        if not os.path.isfile(src) or S._sha256_file(src) != ctx['pp_sha'][el]:", "        if not os.path.isfile(src):"),
 ("QE 입력 조성 = 역할", "    if composition(row['symbols']) != comp_t:", "    if False:"),
 ("picks/ 있으면 지문 확인", "    if os.path.isdir(pdir):\n        verify_picks(ctx, R)\n        log(", "    if os.path.isdir(pdir):\n        log("),
 ("picks/ 봉인", "    if pk.get('manifest_sha256') != ctx['seal'] or ix.get('manifest_sha256') != ctx['seal']:", "    if False:"),
 ("picks/ SHA256SUMS", "        if S._sha256_file(os.path.join(pdir, 'qe', p)) != h:", "        if False:"),
 ("picks/ forward 행 지문", "        if S._sha256_file(os.path.join(pdir, 'forward', r['role'] + '.json')) != r['forward_json_sha256']:", "        if False:"),
 ("forward 행 봉인 · 역할", "    if row.get('manifest_sha256') != ctx['seal'] or row.get('role') != role:", "    if False:"),
 ("forward 행 geometry_hash", "    if geometry_hash(row['cell_A'], row['symbols'], row['positions_A']) != row.get('geometry_hash'):", "    if False:"),
 ("qe: scf.in = 고르기 때 (SHA256SUMS)", "    if S._sha256_file(sin) != sums.get(f'{role}/scf.in'):", "    if False:"),
 ("qe: pw.x 판 = 봉인", "    if p['version'] is not None and p['version'] != ctx['sw']['qe']:", "    if False:"),
 ("qe: GPU 줄 없음 → 2", "    if p['header_done'] and not p['gpu']:", "    if False:"),
 ("qe: GPU 판정은 도는 중에도 (k 점 줄 뒤)", "    if p['header_done'] and not p['gpu']:", "    if p['complete'] and not p['gpu']:"),
 ("qe: 미수렴 줄 → 2 (JOB DONE 전에도)", "    if p['not_converged']:\n", "    if False:\n"),
 ("qe: QE 오류 → 2", "    if p['error']:\n", "    if False:\n"),
 ("qe: 덜 끝남 → 3 (다시 돌려도 됨)", "    if not p['complete']:\n        return 3", "    if False:\n        return 3"),
 ("qe: 수렴 표지 필수", "    if not p['converged']:\n        bad.append", "    if False:\n        bad.append"),
 ("qe: '!' 총에너지 하나", "    if p['n_bang'] != 1:", "    if False:"),
 ("qe: 원자 목록 = 입력", "    if p['symbols'] != row['symbols'] or len(p['positions_A']) != nat:", "    if len(p['positions_A']) != nat:"),
 ("qe: 좌표 허용치", "    elif float(np.abs(np.asarray(p['positions_A']) - np.asarray(row['positions_A'])).max()) > QE_POS_TOL_A:", "    elif False:"),
 ("qe: 셀 허용치", "    if p['axes_A'] is None or float(np.abs(np.asarray(p['axes_A']) - np.asarray(row['cell_A'])).max()) > QE_POS_TOL_A:",
  "    if p['axes_A'] is None:"),
 ("qe: 힘 줄 atom 1…nat", "    if p['force_idx'] != list(range(1, nat + 1)):", "    if False:"),
 ("단위: Ry/bohr → eV/Å", "RYB_EVA = RY_EV / S.BOHR_TO_A", "RYB_EVA = RY_EV * S.BOHR_TO_A"),
 ("에너지: Ry → eV", "'energy_eV': p['energy_Ry'] * RY_EV,", "'energy_eV': p['energy_Ry'],"),
 ("벽시계 h 단위", "'h': 3600.0", "'h': 60.0"),
 ("회수: 빠진 · 나쁜 역할 → 멈춤", "        if code:\n", "        if False:\n"),
 ("회수 다시: 다르면 멈춤 (섞지 않음)", "        if _files(cdir) != _files(tmp):", "        if False:"),
 ("내보내기: 덮어쓰지 않음", "    if os.path.exists(out):\n        raise Stop", "    if False:\n        raise Stop"),
 ("내보내기: picks 지문 확인", "        verify_picks(ctx, R)\n        state['picks'] = True", "        state['picks'] = True"),
 ("내보내기: scf.out = 회수 판정", "            if S._sha256_file(os.path.join(tmp, 'qe', role, 'scf.out')) != info.get('scf_out_sha256'):", "            if False:"),
 ("fix-tail: 러너가 살아 있으면 거부", "            os.kill(pid, 0)\n", "            raise ProcessLookupError\n"),
 ("fix-tail: 잘린 꼬리만 옮김", "        if not data or data.endswith(b'\\n'):", "        if not data:"),
 ("판정 줄: 멈춤 표시", "        s01 = f'S0-1 {\"멈춤 (사용자 결정)\" if stop else \"진행 중\"} ({s01})'", "        s01 = f'S0-1 진행 중 ({s01})'"),
 # ── S0-3 (UMA NEB · 2026-12-17) — 설정 · 원자료 · 계획 · 실행 폴더 · 경로 · 기록 · 이어 돌기 · 회수 · G0 ⑥ · 내보내기 · 판정 줄
 ("S0-3 설정: 상 수 = uma_neb", "    if un.get('images') != S.UMA_NEB['images']:", "    if False:"),
 ("S0-3 설정: idpp 만", "    if un.get('initial_path') != 'idpp':", "    if False:"),
 ("S0-3 설정: D02 글 못 읽으면 멈춤", "        if not mm:\n            raise Stop('D02 staged 글에서", "        if False:\n            raise Stop('D02 staged 글에서"),
 ("S0-3 설정: D02 CI fmax · 걸음 = uma_neb", "        if ci_f != fmax or tot != steps or not band > fmax:", "        if False:"),
 ("S0-3 설정: 띠 fmax 를 D02 글에서", "        band, ci_f, tot = float(mm.group(1)), float(mm.group(2)), int(mm.group(3))",
  "        band, ci_f, tot = 0.06, float(mm.group(2)), int(mm.group(3))"),
 ("S0-3 원자료: 블록 지문", "    if S._sha256_file(sp) != src_sums:", "    if False:"),
 ("S0-3 원자료: 파일 sha256 = SHA256SUMS", "        if not os.path.isfile(p) or S._sha256_file(p) != sums[fn]:", "        if not os.path.isfile(p):"),
 ("S0-3 원자료: 봉인", "    other = [fn for fn in SRC_FILES if fn != 'export_state.json' and J[fn].get('manifest_sha256') != ctx['seal']]", "    other = []"),
 ("S0-3 원자료: run_meta = S0-1 계획", "    if {k: v for k, v in J['run_meta.json'].items() if k != 'created'} != _run_meta(ctx)[1]:", "    if False:"),
 ("S0-3 원자료: S0-1 · S0-2 기준 채움",
  "    if not (es.get('picks') is True and es.get('collect') is True and vd.startswith('판정 S0-1 기준 채움') and 'S0-2 기준 채움' in vd):",
  "    if False:"),
 ("S0-3 원자료: 판 · 체크포인트",
  "    if sw.get('fairchem') != ctx['sw']['fairchem'] or sw.get('ase') != ctx['sw']['ase'] or sw.get('checkpoint_sha256') != ctx['ck_sha']:",
  "    if False:"),
 ("S0-3 원자료: index 지문",
  "    if not isinstance(ixe, dict) or ixe.get('forward_json_sha256') != fsha or ixe.get('geometry_hash') != row.get('geometry_hash'):",
  "    if False:"),
 ("S0-3 원자료: 행 geometry_hash", "    if gh != row.get('geometry_hash'):", "    if False:"),
 ("S0-3 원자료: 행 셀",
  "    if not np.allclose(np.asarray(row['cell_A'], float), ctx['cell_A'], atol=1e-9, rtol=0) or _fin(row.get('a_conv_A')) != ctx['a_uma']:",
  "    if False:"),
 ("S0-3 원자료: 행 원자 순서 · 자리표", "    if at.get_chemical_symbols() != syms or [list(s) for s in smap] != row.get('smap'):", "    if False:"),
 ("S0-3 원자료: 행 UMA 값", "    if not u_ok:", "    if False:"),
 ("S0-3 원자료: 행 자리 검사", "    if site_check_pos(ctx, pos, [tuple(s) for s in smap], syms)['reconstructed']:", "    if False:"),
 ("S0-3 원자료: picks C* = 행", "        if (pk.get('cstar') or {}).get(f) != c['orbit_id']:", "        if False:"),
 ("S0-3 원자료: e2 승자 = 풀어낸 행",
  "        if (fe.get('cstar_orbit') != c['orbit_id'] or win.get('orbit_id') != r['orbit_id'] or (r.get('source') or {}).get('w') != w",
  "        if (False"),
 ("S0-3 원자료: far_site = 풀어낸 행",
  "        if fs['released_orbit'] != r['orbit_id'] or sorted(fs['released']['V']) != sorted(int(i) for i in r['V']):", "        if False:"),
 ("S0-3 원자료: qe_collect Zr DFT 단일점", "        if e is None or q.get('geometry_hash') != rows[role]['geometry_hash']:", "        if False:"),
 ("S0-3 계획: 탈출 홉 = expected_escape_hops_for_orbit",
  "        if ids != exp['hop_ids'] or bool(esc) is not exp['has_first_shell_vacancy']:", "        if False:"),
 ("S0-3 계획: 8c 첫 껍질 정의 안 됨 기록", "            first, first_note = [], str(e)", "            first, first_note = [], None"),
 ("S0-3 계획: Cu/I 탈출 = D04", "        esc = O.escape_hops(fam, x, v, cu_i_escape=(st['D04'] if fam.k_x else None))",
  "        esc = O.escape_hops(fam, x, v, cu_i_escape=('per_defect' if fam.k_x else None))"),
 ("S0-3 계획: 먼 경로 near = 가까운 끝", "        near_far = 'final' if fh['d_to_A'] < fh['d_from_A'] - 1e-9 else 'initial'",
  "        near_far = 'initial'"),
 ("S0-3 블록 경로 수 = 계획", "    if str(spec).strip() != plan['spec']:", "    if False:"),
 ("S0-3 neb-init: S0-1 폴더 거부", "    if os.path.exists(os.path.join(R, 'run_meta.json')):\n        raise Stop(f'{_rel(R)} 는 S0-1",
  "    if False:\n        raise Stop(f'{_rel(R)} 는 S0-1"),
 ("S0-3 neb_meta 같아야 이어 돎", "    if meta != {k: v for k, v in old.items() if k != 'created'}:", "    if False:"),
 ("S0-3 neb_plan.json 같아야", "    if _read_json(os.path.join(R, 'neb_plan.json')) != plan:", "    if False:"),
 ("S0-3 neb-init 먼저", "    if not os.path.exists(mp):\n        raise Stop(f'{_rel(mp)} 이 없다 — neb-init 먼저",
  "    if False:\n        raise Stop(f'{_rel(mp)} 이 없다 — neb-init 먼저"),
 ("S0-3 경로: 원자료 단일점 0.01 eV", "        if not math.isfinite(e_sp) or abs(e_sp - ref) > SP_RELAX_TOL_EV:", "        if False:"),
 ("S0-3 경로: 끝점 미수렴 → failed", "    if not (ri['converged'] and rf['converged']):", "    if False:"),
 ("S0-3 경로: 자리 바뀜 → 표지 · NEB 안 돌림", "    elif sci['reconstructed'] or scf['reconstructed']:", "    elif False:"),
 ("S0-3 경로: 곡선 판독에 수렴 여부",
  "    return S.neb_profile(neb['energies_eV'], bool(neb['converged']), neb['positions_A'], moving=moving, cellA=cell, near=near,",
  "    return S.neb_profile(neb['energies_eV'], True, neb['positions_A'], moving=moving, cellA=cell, near=near,"),
 ("S0-3 경로: 띠 fmax 를 설정에서 넘김", "        kw = {'band_fmax': st['band_fmax_eV_A']} if st['D02'] == 'staged' else {}", "        kw = {}"),
 ("S0-3 경로: 걸음 = 설정",
  "            rn = S.uma_neb(ini, fin, calc, ctx['dec'], spring=st['spring_eV_A2'], fmax=st['fmax_eV_A'], steps=st['steps'], logfile=nl, **kw)",
  "            rn = S.uma_neb(ini, fin, calc, ctx['dec'], spring=st['spring_eV_A2'], fmax=st['fmax_eV_A'], steps=1500, logfile=nl, **kw)"),
 ("S0-3 경로: fmax = 설정",
  "            rn = S.uma_neb(ini, fin, calc, ctx['dec'], spring=st['spring_eV_A2'], fmax=st['fmax_eV_A'], steps=st['steps'], logfile=nl, **kw)",
  "            rn = S.uma_neb(ini, fin, calc, ctx['dec'], spring=st['spring_eV_A2'], fmax=0.05, steps=st['steps'], logfile=nl, **kw)"),
 ("S0-3 경로: 표지 이름을 기록", "            flags, why = list(prof['flags']), '; '.join(prof['reasons'])",
  "            flags, why = [], '; '.join(prof['reasons'])"),
 ("S0-3 기록: 봉인", "    if ctx['seal'] != rec.get('manifest_sha256'):", "    if False:"),
 ("S0-3 기록: 계획 · 원자료", "    if rec.get('plan_sha256') != meta['plan_sha256'] or rec.get('src_sums') != meta['src_sums']:", "    if False:"),
 ("S0-3 기록: 계획에 있는 경로", "    if p is None:\n        raise Stop(f\"{where}: 계획에 없는 경로", "    if False:\n        raise Stop(f\"{where}: 계획에 없는 경로"),
 ("S0-3 기록: 이름표",
  "    if any(rec.get(kk) != p[kk] for kk in ('idx', 'family', 'kind', 'source_role', 'near')) or rec.get('hop') != {kk: p[kk] for kk in HOP_KEYS}:",
  "    if False:"),
 ("S0-3 기록: 상태 ↔ 표지 · 이유",
  "    if (state == 'ok' and flags) or (state == 'flagged' and not flags) or (state == 'failed' and (flags or not why)):", "    if False:"),
 ("S0-3 기록: 셀",
  "    if not _pos_ok(rec.get('cell_A'), 3) or not np.allclose(np.asarray(rec['cell_A'], float), ctx['cell_A'], atol=1e-9, rtol=0):",
  "    if False:"),
 ("S0-3 기록: 뛰는 원자 Li",
  "    if isinstance(k, bool) or not isinstance(k, int) or not 0 <= k < nat or syms[k] != 'Li' or rec.get('moving_symbol') != 'Li':",
  "    if False:"),
 ("S0-3 기록: 끝점 해시", "        if e.get('geometry_hash') != geometry_hash(rec['cell_A'], syms, e['positions_A']):", "        if False:"),
 ("S0-3 기록: 끝점 미수렴 → failed · NEB 없음", "        if state != 'failed' or nb is not None:", "        if False:"),
 ("S0-3 기록: 자리 바뀜 → site 표지 · NEB 없음", "        if state != 'flagged' or flags != ['site_reconstructed'] or nb is not None:", "        if False:"),
 ("S0-3 기록: 멀쩡한 끝점 → NEB 있어야", "    elif not isinstance(nb, dict) or 'site_reconstructed' in flags:", "    elif False:"),
 ("S0-3 기록: NEB 안 돌렸으면 값 없음", "        if kra != 'undefined':", "        if False:"),
 ("S0-3 기록: 상 수 · 좌표", "        if (not isinstance(E, list) or len(E) != n_img or not isinstance(P, list) or len(P) != n_img", "        if (False"),
 ("S0-3 기록: 판독 = 상태", "        if kra != state or sorted(prof.get('flags') or []) != sorted(flags):", "        if False:"),
 ("S0-3 기록: 미수렴 · 값 없는 상은 failed", "        if state != 'failed' and (not nb['converged'] or any(_fin(x) is None for x in E)):", "        if False:"),
 ("S0-3 기록: 벽시계", "    if w_s is None or w_s < 0:", "    if False:"),
 ("S0-3 조각: 같은 경로 두 줄", "            if r['path_id'] in seen:", "            if False:"),
 ("S0-3 조각: 남의 꼬리만 건너뜀", "        torn_ok = own is not None and os.path.abspath(own) != os.path.abspath(p)", "        torn_ok = own is not None"),
 ("S0-3 이어 돌기: 기록된 경로 건너뜀", "    return mine, [p for p in mine if p['path_id'] not in done], own", "    return mine, list(mine), own"),
 ("S0-3 이어 돌기: failed 기록도 기록 (다시 안 돈다)", "    done = {r['path_id'] for r in recs}\n    return mine,",
  "    done = {r['path_id'] for r in recs if r['state'] != 'failed'}\n    return mine,"),
 ("S0-3 조각 나눔 i::n", "    mine = plan['paths'][i::n]", "    mine = plan['paths']"),
 ("S0-3 failed 경로 → 적고 다음 경로 (멈추지 않는다)", "        nfail += rec['state'] == 'failed'\n",
  "        nfail += rec['state'] == 'failed'\n        if rec['state'] == 'failed':\n            raise Stop('failed 에서 멈춤 (옛 규칙)')\n"),
 ("S0-3 조각의 failed 수", "        nfail += rec['state'] == 'failed'\n", "        nfail += 0\n"),
 ("S0-3 회수: 기록 없는 경로 → 멈춤", "    if miss:\n        raise Stop(f\"기록 없는 경로", "    if False:\n        raise Stop(f\"기록 없는 경로"),
 ("S0-3 회수: 실패 경로 → 쓴 뒤 멈춤", "    if failed:\n        raise Stop(f\"실패 경로", "    if False:\n        raise Stop(f\"실패 경로"),
 ("S0-3 회수: 실패 목록을 e3 에", "          'failed_paths': [{'idx': r['idx'], 'path_id': r['path_id'], 'reason': r['reason']} for r in failed],",
  "          'failed_paths': [],"),
 ("S0-3 회수: 실패 멈춤 줄의 고르기 됨 · 불가", "{'고르기 됨' if pick['status'] == 'ok' else '고르기 불가'} \"", "{'고르기 됨'} \""),
 ("S0-3 회수: 실패 멈춤 줄의 경로 목록", "        raise Stop(f\"실패 경로 {len(failed)} ({failed_brief(failed)}) · G0 ⑥",
  "        raise Stop(f\"실패 경로 {len(failed)} () · G0 ⑥"),
 ("S0-3 회수: 판독 다시 셈 = 기록", "        if S._canon_json(pr) != S._canon_json(r['profile']):", "        if False:"),
 ("S0-3 G0 ⑥: 탈출 홉 다 ok 여야", "        if bad:\n            why.append(f'{key} ({f}): 탈출 홉", "        if False:\n            why.append(f'{key} ({f}): 탈출 홉"),
 ("S0-3 G0 ⑥: Zr 상태 = DFT 낮은 쪽", "    zf = 'Zr8c' if state == '8c' else 'Zr4b'", "    zf = 'Zr4b'"),
 ("S0-3 G0 ⑥: 가장 낮은 탈출 홉", "        j = S.lowest_escape([prof[p['path_id']] for p in esc])", "        j = 0"),
 ("S0-3 G0 ⑥ 불가 → 멈춤", "    if pick['status'] != 'ok':\n        raise Stop(f\"G0 ⑥ 고르기 불가", "    if False:\n        raise Stop(f\"G0 ⑥ 고르기 불가"),
 ("S0-3 회수 다시: 다르면 멈춤", "        if _tree_bytes(cdir) != _tree_bytes(tmp):", "        if False:"),
 ("S0-3 내보내기: 덮어쓰지 않음", "    if os.path.lexists(out):", "    if False:"),
 ("S0-3 내보내기: 판정 뒤 기록 바뀜",
  "        if e3.get('records_sha256') != _records_digest(recs) or e3.get('plan_sha256') != meta['plan_sha256']:", "        if False:"),
 ("S0-3 내보내기: neb_meta 없으면 거부", "    if not os.path.exists(mp):\n        raise Stop(f'{_rel(mp)} 이 없다 — CHECK 에서",
  "    if False:\n        raise Stop(f'{_rel(mp)} 이 없다 — CHECK 에서"),
 ("S0-3 판정 줄: 멈춤 표시", "        s = f\"S0-3 멈춤 (사용자 결정) ({core}){fl}{gp}\"", "        s = f'S0-3 진행 중 ({core})'"),
 ("S0-3 판정 줄: 기준 채움 = 고르기 됨 · 멈춤 없음 · 실패 없음", "    if picked and not stop and not c['failed']:", "    if True:"),
 ("S0-3 판정 줄: 멈춤이 고르기를 이긴다 (앞 런의 회수 + 이번 런 멈춤)", "    if picked and not stop and not c['failed']:",
  "    if picked and not c['failed']:"),
 ("S0-3 판정 줄: 실패 경로가 있으면 기준 채움 아님", "    if picked and not stop and not c['failed']:", "    if picked and not stop:"),
 ("S0-3 판정 줄: 회수가 끝났으면 멈춤 줄 없이도 멈춤", "    elif stop or e3 is not None:", "    elif stop:"),
 ("S0-3 판정 줄: 실패 경로 목록", "    fl = f\" · 실패 경로 {c['failed']} ({failed_brief(c['failed_list'], 60)})\" if c['failed'] else ''", "    fl = ''"),
 ("S0-3 판정 줄: G0 ⑥ 고르기 됨 · 불가", "    gp = '' if e3 is None else (' · G0 ⑥ 고르기 됨' if picked else ' · G0 ⑥ 고르기 불가')", "    gp = ''"),
 ("S0-3 판정 줄: 실패 경로 셈", "                n['failed_list'].append(", "                (lambda *a: None)("),
 ("S0-3 내보내기: GPU 문 기록", "'STOPPED.txt', 'run.mode', 'gpu_gate.txt'):", "'STOPPED.txt', 'run.mode'):"),
 ("S0-3 폴더 알아보기", "    if os.path.exists(os.path.join(R, 'neb_meta.json')):\n        return True", "    if False:\n        return True"),
 ("S0-3 fix-tail 경로 파일", "    for p in enum_paths(R) + [os.path.join(R, 'uma', 'released.jsonl')] + neb_rec_paths(R) + dft_rec_paths(R):",
  "    for p in enum_paths(R) + [os.path.join(R, 'uma', 'released.jsonl')] + dft_rec_paths(R):"),
 ("S0-3 FIRE 로그 CI 판단", "        return len(self.segments) >= 2 if self.staged else bool(self.segments)", "        return bool(self.segments)"),
 # S0-4 · S0-5 (2026-12-17) — DFT E4 이완 · NEB 두 경로 (계획 · 원자료 사슬 · init · 다음 잡 · 판정 · 기록 · 회수 · 내보내기 · 비용)
 ("S0-45 설정: ecut = 생성기", "    if (_fin(q.get('ecutwfc_Ry')), _fin(q.get('ecutrho_Ry'))) != (BN.ECUTWFC, BN.ECUTRHO):", "    if False:"),
 ("S0-45 설정: 번짐", "    if q.get('smearing') != 'gaussian' or _fin(q.get('degauss_Ry')) != 0.005:", "    if False:"),
 ("S0-45 설정: 상 7", "    if q.get('num_of_images') != 7:", "    if False:"),
 ("S0-45 설정: NEB 단계 no-CI → CI", "    if q.get('neb_stages') != 'no-CI → CI auto (restart)':", "    if False:"),
 ("S0-45 원자료: Se_cstar · C* DFT 단일점", "        if e is None or q.get('geometry_hash') != s['rows'][role]['geometry_hash']:", "        if False:"),
 ("S0-45 원자료: picks.json Se C*", "    if (J['picks/picks.json'].get('cstar') or {}).get('Se') != row['orbit_id']:", "    if False:"),
 ("S0-45 S0-4 계획: 시작 구조 자리 검사", "        if sc['reconstructed']:\n            raise Stop(f\"{job}: DFT 셀로", "        if False:\n            raise Stop(f\"{job}: DFT 셀로"),
 ("S0-45 계획 해시 = 블록", "    if _plan_sha(plan) != expect:\n        raise Stop(f'입력 계획 해시", "    if False:\n        raise Stop(f'입력 계획 해시"),
 ("S0-45 계획 해시 형식", "        raise Stop(f'--expect-plan 은 64 자리 소문자 16진 (계획 해시) ({expect!r})')", "        pass"),
 ("S0-45 S0-3 원자료 지문", "    if not os.path.isfile(sp) or S._sha256_file(sp) != s03_sums:", "    if False:"),
 ("S0-45 S0-3 원자료 파일 sha256", "            raise Stop(f'{rel}: {fn} 의 sha256 ≠ SHA256SUMS (없거나 바뀌었다)')", "            pass"),
 ("S0-45 S0-3 원자료 S0 지문 사슬", "    if meta.get('src_sums') != src['sums'] or e3.get('src_sums') != src['sums'] or plan.get('src_sums') != src['sums']:", "    if False:"),
 ("S0-45 S0-3 계획 다시 셈", "    if neb_plan(ctx, st, src) != plan:", "    if False:"),
 ("S0-45 S0-3 기준 채움 묶음만", "    if not (es.get('collect') is True and es.get('g0_6_pick') == 'ok' and vd.startswith('판정 S0-3 기준 채움')):", "    if False:"),
 ("S0-45 S0-3 G0 ⑥ 고르기 다시 셈", "    if pick.get('status') != 'ok' or S._canon_json(pick) != S._canon_json(e3.get('g0_6_pick')):", "    if False:"),
 ("S0-45 S0-5 계획: S0-4 계획 해시", "    if _plan_sha(plan4) != plan4_sha:", "    if False:"),
 ("S0-45 S0-5 계획: 시작 끝점 해시", "        if not (eps['initial']['geometry_hash'] == hp['initial_geometry_hash'] == hp['cstar_geometry_hash'] == row['geometry_hash']):", "        if False:"),
 ("S0-45 S0-5 계획: 끝 끝점 해시", "        if eps['final']['geometry_hash'] != hp['final_geometry_hash']:", "        if False:"),
 ("S0-45 S0-5 계획: 경로 기록 ok · 홉", "        if rec['state'] != 'ok' or rec['hop'] != {kk: hp[kk] for kk in HOP_KEYS}:", "        if False:"),
 ("S0-45 S0-5 계획: 끝 끝점 자리 검사", "        if sc['reconstructed']:\n            raise Stop(f\"{key}: DFT 셀로", "        if False:\n            raise Stop(f\"{key}: DFT 셀로"),
 ("S0-45 공유 끝점: S0-4 러너 살아 있음", "    if _pid_alive(os.path.join(R4, 'runner.pid')):", "    if False:"),
 ("S0-45 공유 끝점: S0-4 단계 · 계획", "    if m4['stage'] != 'S04' or m4['plan_sha256'] != plan5['plan4_sha256']:", "    if False:"),
 ("S0-45 공유 끝점: E4 ok", "        if r is None or r['state'] != 'ok':\n            raise Stop(f\"S0-4 의 {jn}", "        if False:\n            raise Stop(f\"S0-4 의 {jn}"),
 ("S0-45 공유 끝점: 출력 지문 = 기록", "        if not os.path.isfile(po) or S._sha256_file(po) != r['out_sha256']:", "        if False:"),
 ("S0-45 init: S0-1 · S0-3 폴더 거부", "    for fn, what in (('run_meta.json', 'S0-1'), ('neb_meta.json', 'S0-3')):", "    for fn, what in (('run_meta.json', 'S0-1'),):"),
 ("S0-45 init: 다른 단계 폴더 거부", "        if old.get('stage') != plan['stage']:", "        if False:"),
 ("S0-45 init: S0-5 는 공유 끝점 필수", "    if plan['stage'] == 'S05' and not shared:", "    if False:"),
 ("S0-45 require: dft_meta = 이번 계획", "    if old != want:\n        raise Stop(f'{_rel(mp)} 이 이번 봉인", "    if False:\n        raise Stop(f'{_rel(mp)} 이 이번 봉인"),
 ("S0-45 require: 공유 끝점 사본 지문", "            if (b['e4_job'] != plan['paths'][key]['initial_job'] or not os.path.isfile(po) or S._sha256_file(po) != b['relax_out_sha256']", "            if False and (b['e4_job'] != plan['paths'][key]['initial_job'] or not os.path.isfile(po) or S._sha256_file(po) != b['relax_out_sha256']"),
 ("S0-45 실행 폴더 계획 해시 = init", "    if _plan_sha(plan) != meta.get('plan_sha256'):\n        raise Stop(f'{_rel(R)}: dft_plan.json 이 init", "    if False:\n        raise Stop(f'{_rel(R)}: dft_plan.json 이 init"),
 ("S0-45 PP 사본 = 봉인", "            raise Stop(f'PP {fn} ({el}) 의 sha256 이 봉인과 다르다 (또는 파일 없음) — QE 를 돌리지 않는다')", "            pass"),
 ("S0-45 relax: 판 = 봉인", "        if p['version'] not in (None, ctx['sw']['qe']):", "        if False:"),
 ("S0-45 S0-3 원자료: 판 · 체크포인트", "    if (sw.get('fairchem'), sw.get('ase'), sw.get('checkpoint_sha256')) != (ctx['sw']['fairchem'], ctx['sw']['ase'], ctx['ck_sha']):", "    if False:"),
 ("S0-45 S0-3 원자료: 곡선 판독 다시 셈", "        if S._canon_json(r['profile']) != S._canon_json(pr):", "        if False:"),
 ("S0-45 relax: nstep 50", "        if p['header_done'] and p['nstep'] != QE_RELAX_NSTEP:", "        if False:"),
 ("S0-45 relax: 셀 = host.dft", "        if p['header_done'] and (p['axes_A'] is None or float(np.abs(np.asarray(p['axes_A']) - cell).max()) > QE_POS_TOL_A):", "        if False:"),
 ("S0-45 relax: 읽은 시작 좌표", "    elif float(np.abs(np.asarray(p0['positions_A']) - np.asarray(job['start_positions_A'])).max()) > QE_POS_TOL_A:", "    elif False:"),
 ("S0-45 relax: BFGS ≤ 50", "    if nb > QE_RELAX_NSTEP:\n        bad.append", "    if False:\n        bad.append"),
 ("S0-45 relax: '!' = Final energy", "    if not last['bang_Ry'] or last['final_energy_Ry'] is None or abs(last['bang_Ry'][-1] - last['final_energy_Ry']) > 1e-6:", "    if False:"),
 ("S0-45 relax: 힘 nat 줄", "    if last['force_idx'] != list(range(1, nat + 1)):", "    if False:"),
 ("S0-45 relax: 응력 줄", "    if last['stress_kbar'] is None:\n        bad.append", "    if False:\n        bad.append"),
 ("S0-45 relax: 힘 · 응력은 마지막 기하의 것", "    if k >= lb:\n        mm = re.match(r'total   stress", "    if k >= 0:\n        mm = re.match(r'total   stress"),
 ("S0-45 relax: 자리 검사 → flagged", "    flags = ['site_reconstructed'] if sc['reconstructed'] else []", "    flags = []"),
 ("S0-45 relax: 수렴 = 표지 · 마지막 좌표 · JOB DONE", "    if p['conv'] and p['final_block'] and p['job_done']:", "    if p['conv']:"),
 ("S0-45 첫 SCF = S0-2 단일점 문턱", "    if e is not None and abs(e - job['sp_dft_eV']) > SP_DFT_TOL_EV:", "    if False:"),
 ("S0-45 첫 SCF 대조 5 (러너가 끊는다)", "    if bad:\n        return 5, bad", "    if False:\n        return 5, bad"),
 ("S0-45 GPU 줄 없음 → failed (relax)", "        if nogpu or sp_bad:", "        if sp_bad:"),
 ("S0-45 GPU 줄 없음 → failed (neb)", "        if nogpu:\n            st, fl, why = 'failed', [], f\"GPU 줄 없음", "        if False:\n            st, fl, why = 'failed', [], f\"GPU 줄 없음"),
 ("S0-45 neb: 판 = 봉인", "    if p['version'] != ctx['sw']['qe']:\n        bad.append(f\"NEB 판", "    if False:\n        bad.append(f\"NEB 판"),
 ("S0-45 neb: CI 차례", "    if p['ci_scheme'] != want_ci:", "    if False:"),
 ("S0-45 neb: 상 PW.out 있어야", "    if n_img_out == 0:", "    if False:"),
 ("S0-45 neb: .path 상 · 반복 = 출력", "        if pf['n_images'] != plan['settings']['images'] or pf['istep'] != p['last_iter']:", "        if False:"),
 ("S0-45 neb: 곡선 판독 flagged", "    if st_e == 'flagged':\n        return 'flagged'", "    if False:\n        return 'flagged'"),
 ("S0-45 기록: 봉인", "        raise Stop(f\"{where}: 다른 봉인의 잡 기록 ({str(rec.get('manifest_sha256'))[:12]}…) — 섞지 않는다 (사용자 결정)\")", "        pass"),
 ("S0-45 기록: 계획 · 단계 · 원자료", "    if rec.get('plan_sha256') != meta['plan_sha256'] or rec.get('stage') != meta['stage'] or rec.get('src_sums') != meta['src_sums']:", "    if False:"),
 ("S0-45 기록: 계획에 있는 잡", "    if j is None or rec.get('kind') != j['kind']:\n        raise Stop(f\"{where}: 계획에 없는 잡", "    if j is None:\n        raise Stop(f\"{where}: 계획에 없는 잡"),
 ("S0-45 기록: 상태 ↔ 표지 · 이유", "    if ((state == 'ok' and (flags or why)) or (state == 'flagged' and (not flags or not why))", "    if False and ((state == 'ok' and (flags or why)) or (state == 'flagged' and (not flags or not why))"),
 ("S0-45 기록: 출력 지문", "    if rec.get('out_sha256') != segs[-1]['sha256']:", "    if False:"),
 ("S0-45 기록: 결과 해시", "        if res.get('geometry_hash') != geometry_hash(plan['dft_cell_A'], syms, P):", "        if False:"),
 ("S0-45 기록: BFGS 범위", "        if isinstance(bs, bool) or not isinstance(bs, int) or not 0 <= bs <= QE_RELAX_NSTEP:", "        if False:"),
 ("S0-45 기록: 같은 잡 두 줄", "                raise Stop(f\"잡 {r['job']} 기록이 두 줄 — 섞지 않는다\")", "                pass"),
 ("S0-45 다음 잡: 기록된 잡 건너뜀", "        if job['job'] in done:\n            continue\n        bad = [d for d", "        if False:\n            continue\n        bad = [d for d"),
 ("S0-45 다음 잡: 앞 잡 ok 아니면 skipped", "        bad = [d for d in job['deps'] if (done.get(d) or {}).get('state') != 'ok']", "        bad = []"),
 ("S0-45 다음 잡: relax.in 지문", "        if job['kind'] == 'relax' and (not os.path.isfile(inp) or S._sha256_file(inp) != job['input_sha256']):", "        if False:"),
 ("S0-45 다음 잡: 빈 출력은 지우고 처음부터", "        if os.path.exists(out) and os.path.getsize(out) == 0:", "        if False:"),
 ("S0-45 다음 잡: QE 오류 · 메모리 → 멈춤", "            if code == 3 and msg != QE_CRASH:", "            if False:"),
 ("S0-45 다음 잡: relax restart 는 깨끗한 멈춤 + save 만", "                if stopped and os.path.isfile(os.path.join(D, 'tmp', job['prefix'] + '.save', 'data-file-schema.xml')):", "                if os.path.isfile(os.path.join(D, 'tmp', job['prefix'] + '.save', 'data-file-schema.xml')):"),
 ("S0-45 다음 잡: BFGS 합 50 이면 failed", "                    if nb >= QE_RELAX_NSTEP:", "                    if False:"),
 ("S0-45 다음 잡: 끊긴 relax 스크래치 지움", "                else:\n                    _drop_scratch(D)\n            elif job['kind'] == 'neb_noci':", "                else:\n                    pass\n            elif job['kind'] == 'neb_noci':"),
 ("S0-45 다음 잡: NEB restart 조건", "                if okp and any(parse_neb_out(t)['n_act'] for _, t in segs):", "                if False:"),
 ("S0-45 다음 잡: 끊긴 NEB 상 스크래치 지움", "                    if not stopped:\n                        _drop_scratch(D)", "                    if False:\n                        _drop_scratch(D)"),
 ("S0-45 다음 잡: 이어 돌기 입력 꼴", "            if os.path.exists(rp) and open(rp, encoding='utf-8').read() != rtxt:", "            if False:"),
 ("S0-45 이어 돌기: relax 한 줄만", "        if any('restart_mode' in ln for ln in L) or L.count('&CONTROL') != 1:", "        if False:"),
 ("S0-45 이어 돌기: NEB from_scratch 한 줄", "        if len(hits) != 1:\n            raise ValueError(\"NEB 입력에", "        if not hits:\n            raise ValueError(\"NEB 입력에"),
 ("S0-45 NEB 입력: 끝점 연속성", "    if other > NEB_CONT_TOL_A or not 0.5 * hop < float(disp[k]) < 1.5 * hop:", "    if False:"),
 ("S0-45 NEB 입력: prep 지문", "        if not os.path.isfile(inp) or S._sha256_file(inp) != pr.get('input_sha256') or (pr.get('initial_geometry_hash'), pr.get('final_geometry_hash')) != (ghi, ghf):", "        if False:"),
 ("S0-45 NEB 입력: CI 는 .path 위에서만", "    if stage == 'neb_ci' and not os.path.isfile(os.path.join(D, job['prefix'] + '.path')):", "    if False:"),
 ("S0-45 비용: 끊긴 조각은 심장 박동까지", "        used += max(0, hb - t0)", "        used += 0"),
 ("S0-45 GPU 표본: ok 줄만 최대 · 실패 셈", "        if len(t) >= 4 and t[3] == 'ok' and re.fullmatch(r'\\d{1,6}', t[1]):", "        if re.fullmatch(r'\\d{1,6}', t[1]):"),
 ("S0-45 회수: ok 아닌 잡 → 멈춤", "    notok = [r for r in recs if r['state'] != 'ok']\n    if notok:", "    notok = [r for r in recs if r['state'] != 'ok']\n    if False:"),
 ("S0-45 회수: 기록 없는 잡이면 안 씀", "    miss = [j['job'] for j in plan['jobs'] if j['job'] not in by]\n    if miss:", "    miss = [j['job'] for j in plan['jobs'] if j['job'] not in by]\n    if False:"),
 ("S0-45 회수: 앞 회수와 다르면 멈춤", "            raise Stop(f'{_rel(cdir)} 가 이미 있고 다시 만든 것과 다르다 — 섞지 않는다 (사용자 결정 · 다시 만든 것은 dft_collect.tmp)')", "            pass"),
 ("S0-45 내보내기: 판정 뒤 기록 바뀜", "        if body.get('records_sha256') != _records_digest_dft(recs) or body.get('plan_sha256') != meta['plan_sha256']:", "        if False:"),
 ("S0-45 판정 줄: 기준 채움 조건", "    if coll and not stop and not paused and not c['bad'] and str(c['ok']) == N:", "    if coll:"),
 ("S0-45 판정 줄: 잠깐 멈춤", "    elif paused and not stop:", "    elif False:"),
 ("S0-45 폴더 알아보기 (판정 줄)", "    if is_s045_run(R):\n        return verdict_s045(R)", "    if False:\n        return verdict_s045(R)"),
 ("S0-45 fix-tail 잡 기록", "    for p in enum_paths(R) + [os.path.join(R, 'uma', 'released.jsonl')] + neb_rec_paths(R) + dft_rec_paths(R):",
  "    for p in enum_paths(R) + [os.path.join(R, 'uma', 'released.jsonl')] + neb_rec_paths(R):"),
]

# 러너 (bash · 2026-12-17) — GPU 문 (kgy 프로세스별 조회 막힘 · 사용자 12-17 '합계와 사용률' · 문턱 30 %) · S0-3 환경. 'bash <사본> --selftest'
M_RUNNER = [
  ("러너 GPU: 합계 정수", '  [[ $used =~ ^[0-9]+$ ]] || { GPU_WHY="GPU 합계를 못 읽음"; return 1; }', '  true || { GPU_WHY="GPU 합계를 못 읽음"; return 1; }'),
  ("러너 GPU: 합계 ≤ 8000", '  [ "$used" -le 8000 ] || {', '  true || {'),
  ("러너 GPU: 종료 0 갈래 (프로세스 목록)", '  if [ "$rc" = 0 ]; then   # 줄마다', '  if false; then   # 줄마다'),
  ("러너 GPU: 프로세스 줄 꼴", '      [[ $line =~ ^[[:space:]]*[0-9]+,[[:space:]]*([0-9]+)[[:space:]]*$ ]] ||', '      true ||'),
  ("러너 GPU: 1024 MiB 문턱", '      [ "${BASH_REMATCH[1]}" -lt 1024 ] ||', '      true ||'),
  ("러너 GPU (GN): 막힌 갈래는 종료 꼭 1", '  { [ "$rc" = 1 ] && { [ "$apps"', '  { true && { [ "$apps"'),
  ("러너 GPU (GN): 막힘 글 꼭 그 글 (끝 줄바꿈 하나까지)", """{ [ "$apps" = "$GPU_RESTRICTED_MSG" ] || [ "$apps" = "$GPU_RESTRICTED_MSG"$'\\n' ]; }; } \\""",
   """[[ $apps == *"$GPU_RESTRICTED_MSG"* ]]; } \\"""),
  ("러너 GPU (GN): 표본 사용률 문턱", '[ "$GS_UTIL" -le "$GPU_UTIL_MAX" ]; } \\', 'true; } \\'),
  ("러너 GPU (GN): 표본 메모리 문턱", '    { [ "$GS_MEM" -le "$GPU_MEM_MAX" ] &&', '    { true &&'),
  ("러너 GPU: 사용률 문턱 30 → 31", 'GPU_UTIL_MAX=30   #', 'GPU_UTIL_MAX=31   #'),
  ("러너 GPU: 사용률 문턱 30 → 29", 'GPU_UTIL_MAX=30   #', 'GPU_UTIL_MAX=29   #'),
  ("러너 GPU (GN): 메모리 문턱 8000 → 8001", 'GPU_MEM_MAX=8000  #', 'GPU_MEM_MAX=8001  #'),
  ("러너 GPU (GN): 메모리 문턱 8000 → 7999", 'GPU_MEM_MAX=8000  #', 'GPU_MEM_MAX=7999  #'),
  ("러너 GPU (GN): 표본 셋 (산술 고리) → 하나", '  for ((i = 1; i <= 3; i++)); do   # 표본 셋', '  for ((i = 1; i <= 1; i++)); do   # 표본 셋'),
  ("러너 GPU (GN): 표본 셋 → 0 (안 봄)", '  for ((i = 1; i <= 3; i++)); do   # 표본 셋', '  for ((i = 1; i <= 0; i++)); do   # 표본 셋'),
  ("러너 GPU (GN): 표본 셋 → 둘", '  for ((i = 1; i <= 3; i++)); do   # 표본 셋', '  for ((i = 1; i <= 2; i++)); do   # 표본 셋'),
  ("러너 GPU: 표본 간격 5 초", '    if [ "$i" -gt 1 ]; then sleep "${GPU_UTIL_GAP:-5}" ||', '    if [ "$i" -gt 1 ]; then sleep "${GPU_UTIL_GAP:-0}" ||'),
  ("러너 GPU (GN): sleep 실패 → 바쁨", '    if [ "$i" -gt 1 ]; then sleep "${GPU_UTIL_GAP:-5}" || { GPU_WHY=', '    if [ "$i" -gt 1 ]; then sleep "${GPU_UTIL_GAP:-5}" || true || { GPU_WHY='),
  ("러너 GPU (GN): 표본 조회 종료 0", '  [ "$rc" = 0 ] || { GS_STATE="조회 실패 (종료 $rc)"; return 1; }', '  true || { GS_STATE="조회 실패 (종료 $rc)"; return 1; }'),
  ("러너 GPU (GN): 표본 꼭 한 줄", """  case $o in *$'\\n'*) GS_STATE="한 줄이 아니다"; return 1;; esac""", "  :"),
  ("러너 GPU (GN): 표본 꼭 두 칸", "  case $o in *,*,*|'') GS_STATE=", "  case $o in '') GS_STATE="),
  ("러너 GPU (GN): 칸마다 정수 1–6 자리", '  [[ $m =~ ^[0-9]{1,6}$ && $u =~ ^[0-9]{1,6}$ ]] ||', '  [[ $m =~ ^[0-9]+$ && $u =~ ^[0-9]+$ ]] ||'),
  ("러너 GPU (GN): 앞뒤 빈칸만 뗀다 (안쪽 빈칸 = 정수 아님)", '  m=$(_sp "${o%%,*}"); u=$(_sp "${o#*,}")', '  m=${o%%,*}; m=${m// /}; u=${o#*,}; u=${u// /}'),
  ("러너 GPU (GN): 도는 동안 실패 표본도 남긴다", """  else printf '%s, -, -, %s\\n' "$(date +%s)" "$(printf '%s' "$GS_STATE" | tr -d ',\\n')"; fi""", "  else :; fi"),
  ("러너 GPU: nvidia-smi timeout", '_nvq() { timeout -k 2 "${NV_TIMEOUT:-10}" nvidia-smi "$@"; }', '_nvq() { nvidia-smi "$@"; }'),
  ("러너 GPU: 판단 한 줄은 부를 때마다 지운다", '  GPU_NOTE=; GPU_WHY=', '  GPU_WHY='),
  ("러너 GPU: 막힌 갈래일 때만 한 줄", '  [ -n "${GPU_NOTE:-}" ] || return 0', '  true || return 0'),
  ("러너 GPU: 한 줄을 runner.log 에", '  echo "[러너] $GPU_NOTE"\n', '  :\n'),
  ("러너 GPU: 한 줄을 gpu_gate.txt 에", "  printf '%s\\t%s\\t%s\\n' \"$(date '+%F %T')\" \"${PHASE:-?}\" \"$GPU_NOTE\" >> \"$1/gpu_gate.txt\"", '  :'),
  ("러너 GPU: 대기 끝에 한 줄 남김", '  _gpu_gate_note "$R"\n}', '  :\n}'),
  ("러너 GPU: 대기 시간 넘기면 멈춤", '    [ $(( $(date +%s) - t0 )) -ge "$GPU_WAIT_MAX" ] && stop', '    [ $(( $(date +%s) - t0 )) -ge 999999 ] && stop'),
  ("러너 S0-3 환경: SRC 상대 경로", """  case "${SRC:-}" in ''|/*|*..*)""", """  case "${SRC:-}" in '')"""),
  ("러너 S0-3 환경: SRC_SUMS 64 자리", """  printf '%s' "${SRC_SUMS:-}" | grep -qxE '[0-9a-f]{64}' ||""", '  true ||'),
  ("러너 S0-3 환경: EXPECT_PLAN 있어야", '  [ -n "${EXPECT_PLAN:-}" ] || { echo', '  true || { echo'),
  ("러너 S0-45 환경: SRC 상대 경로", '  _relrepo "${SRC:-}" || {', '  true || {'),
  ("러너 S0-45 환경: SRC_SUMS 64 자리", '  _hex64 "${SRC_SUMS:-}" || {', '  true || {'),
  ("러너 S0-45 환경: EXPECT_PLAN 64 자리", '  _hex64 "${EXPECT_PLAN:-}" || {', '  true || {'),
  ("러너 S0-45 환경: CAP_GPUH 양의 정수", '  [[ ${CAP_GPUH:-} =~ ^[1-9][0-9]{0,3}$ ]] ||', '  true ||'),
  ("러너 S0-45 환경: SRC3 상대 경로", '  _relrepo "${SRC3:-}" || {', '  true || {'),
  ("러너 S0-45 환경: SRC3_SUMS 64 자리", '  _hex64 "${SRC3_SUMS:-}" || {', '  true || {'),
  ("러너 S0-45 환경: PLAN4 64 자리", '  _hex64 "${PLAN4:-}" || {', '  true || {'),
  ("러너 S0-45 환경: S04_RUN 폴더", '  { [ -n "${S04_RUN:-}" ] && [ -d "$S04_RUN" ]; } ||', '  true ||'),
  ("러너 S0-45 환경: NEBX 있어야", '  [ -n "${NEBX:-}" ] || {', '  true || {'),
  ("러너 S0-45 GPU 줄 검사 (pw)", """    f="$1/$2"; grep -aq 'number of k points=' "$f" 2>/dev/null &&""", """    f="$1/$2"; false &&"""),
  ("러너 S0-45 GPU 줄 검사 (neb 상)", """    [ -e "$f" ] && grep -aq 'number of k points=' "$f" &&""", """    false &&"""),
  ('러너 S0-45 QE 제 세션 (pw · setsid)', '    ( cd "$1" && export OMP_NUM_THREADS=1 && exec setsid "$QE_GPU_MPIRUN" --oversubscribe -np 1 "$PWX" -nk 1 -in "$3"', '    ( cd "$1" && export OMP_NUM_THREADS=1 && exec "$QE_GPU_MPIRUN" --oversubscribe -np 1 "$PWX" -nk 1 -in "$3"'),
  ('러너 S0-45 QE 제 세션 (neb · setsid)', '    ( cd "$1" && export OMP_NUM_THREADS=1 && exec setsid "$QE_GPU_MPIRUN" --oversubscribe -np 1 "$NEBX" -inp "$3"', '    ( cd "$1" && export OMP_NUM_THREADS=1 && exec "$QE_GPU_MPIRUN" --oversubscribe -np 1 "$NEBX" -inp "$3"'),
  ('러너 S0-45 QE OMP 1', '    ( cd "$1" && export OMP_NUM_THREADS=1 && exec setsid "$QE_GPU_MPIRUN" --oversubscribe -np 1 "$PWX" -nk 1 -in "$3"', '    ( cd "$1" && exec setsid "$QE_GPU_MPIRUN" --oversubscribe -np 1 "$PWX" -nk 1 -in "$3"'),
]

# 두 겹 지킴 · 다른 줄이 같은 오류를 먼저 잡는 곳 — 목록에서 뺀 이유 (조용히 빼지 않는다)
SKIPPED = [
 ("screen", "FT P0-2 _validate_g0_escape_hop <100> 최근접 선검사",
  "바로 아래 초기 구조 보존 대칭군(config_stabilizer) escape_hops 포함 검증이 비최근접 홉을 모두 거부한다 — 두 겹 지킴 (그 검사는 비최근접 동궤도 홉 우회 변이로 목록에 있다)"),
 ("orbits", "궤도 크기 합 = 원 배치 수", "Burnside ↔ 전수 대조가 먼저 잡는다 (크기 합만 틀리고 개수가 맞는 거짓 전수 정규형은 시험으로 만들 길이 없다)"),
 ("orbits", "첫 껍질 변 12", "격자 기하에서 늘 12 — 내부 단언 (틀릴 입력이 없다)"),
 ("orbits", "심은 뒤 거리 보존", "내부 단언 — 둘째 껍질 안 결함만 심고 그 거리는 정의상 보존된다 (깨진 입력을 만들 길이 없다)"),
 ("screen", "E1 도핑 셀 값 없음 지름길", "sub() 가 undefined · failed 를 그대로 넘겨 같은 답 — 지름길이다"),
 ("screen", "G1 Δgap undefined · failed → incomplete", "다음 줄 (status ≠ ok → incomplete) 이 같은 상태를 낸다 — 두 겹 지킴"),
 ("dissolution", "LP 꼭짓점 잔차 ≤ 1e-6", "rank 수지 검사 뒤에는 늘 참 — 두 겹 지킴"),
 ("dissolution", "select_shell · fetch_shell 의 창 None", "select_candidates 의 같은 검사가 먼저 잡는다 — 두 겹 지킴 (그 검사는 목록에 있다)"),
 ("screen", "FH P0-1 봉인 B0 energies_eV 7점 길이 선검사", "바로 아래 fit_b0 의 7점 검사가 같은 6점 에너지 오류를 잡는다 — 두 겹 지킴 (fit_b0 7점 검사는 목록에 있다)"),
 ("screen", "FH P1-6 _resolve_g4_for_rank small/big 한쪽 누락 선검사", "바로 아래 gate_g4(g4_raw['small'], g4_raw['big'], dec) 의 KeyError 가 같은 누락을 잡는다 — 두 겹 지킴"),
 ("screen", "FH P0-2 G0 결함 도펀트 local_idx 포함", "FK P0-2 에서 smap/dopant_sites/vacancy_sites 필수화 및 local_atoms 기하 재계산 일치 검사가 도펀트 누락을 포함해 전체 국소 집합을 강제한다 — 두 겹 지킴"),
 ("screen", "FH P0-3 목표 k격자 Γ 다중도 1 검사", "FK P0-4 의 _verify_kgrid_orbits 대칭 궤도 분할·점별 다중도 검사가 Γ 다중도 1 을 포함해 모든 k점 다중도를 강제한다 — 두 겹 지킴"),
 ("screen", "FK P1-6 봉인 저장 B0/V0 양수 선검사", "바로 아래 fit_b0 양수 유한 B0/V0 검사 + 7점 재적합 대조(B0_REFIT_TOL)가 음수/0 저장값을 함께 차단한다 — 두 겹 지킴"),
 ("screen", "FK P1-8 상대/절대 _is_abs_qe_path 선검사", "_norm_save_dir 가 선행 '/' 를 보존해 gs_dir != gn_dir 이 상대/절대 불일치를 함께 차단한다 — 두 겹 지킴"),
 ("screen", "FK P1-8 한쪽 작업 디렉터리만 제공 시 선검사", "상대 경로에 cwd 가 한쪽만 적용되면 한쪽은 절대 경로, 한쪽은 상대 경로가 되어 gs_dir != gn_dir 이 함께 차단한다 — 두 겹 지킴"),
 ("screen", "P0-2 봉인 B₀ 부피 일정 선검사", "바로 아래 fit_b0(..., expected_fractions=exp_fr, v_ref=v_host) 가 check_b0_schedule 을 동일하게 호출한다 — 두 겹 지킴"),
 ("screen", "P0-4 선언 k점 블록 수 선검사", "바로 아래 스핀 채널별 len(ch_blocks) != nk_declared 검사가 동일하게 차단한다 — 두 겹 지킴"),
 ("screen", "P0-4 SCF↔NSCF 원자 수 계보 선검사", "완전 구조 지문(structure_fingerprint)이 nat·axes·tau 를 함께 해시해 불일치를 차단한다 — 두 겹 지킴"),
 ("run", "봉인 값 넷 (FIRE · n_cap · 체크포인트 이름/과제 · PP 원소 여섯)",
  "봉인 검증 (verify_official_seal → manifest_missing) 이 정본 계획과 다른 값을 먼저 거부한다 — 다시 봉인한 매니페스트로도 그 줄에서 멈춘다 "
  "(2026-12-16 넷 다 확인 · 두 겹 지킴)"),
 ("run", "봉인 검증 해시 ≠ 기대", "바로 위 seal ≠ expect_seal 검사 뒤에는 verify_official_seal 이 같은 seal 을 돌려준다 — 내부 단언"),
 ("run", "앞방향 기록 상태 ok 만", "pick_cstar (C* · 둘째) 와 e2_record (풀어낸 승자) 가 ok 배치만 고른다 — 두 겹 지킴"),
 ("run", "앞방향 자리 검사", "이완 때 같은 site_check_pos 로 자리 바뀜이면 flagged 가 되고 고르기가 빼낸다 — 두 겹 지킴 (같은 좌표 · 같은 함수)"),
 ("run", "앞방향 원자 순서 = 다시 만든 순서", "같은 build 로 만든 기록이라 어긋남을 시험으로 만들 길이 없고 · 어긋나면 다음 단일점 대조 (SP 허용치) 가 잡는다 — 두 겹 지킴"),
 ("run", "앞방향 조성 = G0 역할", "FORWARD 표의 역할 ↔ 묶음 조성이 고정 · validate_record 가 기록 조성 = 묶음 조성을 먼저 본다 — 내부 단언"),
 ("run", "쓴 scf.in 다시 읽기 대조", "neutral_cell_inputs 가 같은 Atoms 로 쓴 입력 — 다르게 쓰인 입력을 시험으로 만들 길이 없다 (내부 단언)"),
 ("run", "roles.txt = G0 앞방향 11", "바로 다음 picks/index.json 역할 대조가 같은 바뀜을 잡는다 — 두 겹 지킴"),
 ("run", "qe: scf.in 좌표 = forward 행", "바로 위 SHA256SUMS 대조가 scf.in 바뀜을 먼저 잡는다 — 두 겹 지킴 (SHA256SUMS 까지 같이 고친 경우만 남는다)"),
 ("run", "qe: 원자 수 = forward 행", "아래 원자 목록 · 좌표 길이 대조가 같은 어긋남을 잡는다 — 두 겹 지킴"),
 ("run", "qe: 힘 블록 nat 줄에서 끊기", "힘 줄 다음 줄 (빈 줄 · 기여 블록 머리) 에서 '줄이 안 맞으면 끊기' 가 같은 일을 한다 — 두 겹 지킴"),
 ("run", "회수: gate_g0 구조 거부 → 멈춤", "qe_check_role 의 원자 · 좌표 · 셀 대조가 판독기 구조 검사보다 먼저 같은 어긋남을 잡는다 · 판독기 거부 자체는 ⑨ 에서 직접 시험 — 두 겹 지킴"),
 ("run", "내보내기: collect/ 봉인", "같은 실행 폴더는 require_run (run_meta 봉인) 이 한 봉인만 받게 한다 — collect/ 를 손으로 옮겨 오지 않으면 생길 길이 없다 (두 겹 지킴)"),
 ("run", "S0-3 원자료 행 궤도 이름 (orbit_id)", "바로 뒤 '배치로 다시 만든 원자 · 자리표' 대조가 X · V 바뀜을, picks C* · e2 승자 대조가 이름 바뀜을 잡는다 — 두 겹 지킴 (둘 다 목록에 있다)"),
 ("run", "S0-3 원자료 행 조성", "바로 앞 원자 순서 대조 (배치로 다시 만든 원자와 같아야) 가 다른 조성을 먼저 잡는다 — 두 겹 지킴"),
 ("run", "S0-3 원자료 SHA256SUMS 줄 형식 · 목록에 없는 파일", "블록 지문 (SHA256SUMS 의 sha256) 을 맞춘 SHA256SUMS 는 형식이 맞다 · 목록에 없는 파일은 다음 줄 sums[fn] 에서 KeyError (조용히 안 넘어간다) — 내부 단언"),
 ("run", "S0-3 경로 상 수 = 설정 (uma_neb 결과)", "uma_neb 가 같은 D01 · UMA_NEB['images'] 로 센다 · neb_settings 가 매니페스트 상 수를 그 값과 대조한다 — 어긋남을 시험으로 만들 길이 없다 (내부 단언)"),
 ("run", "S0-3 e3_summary 거부 → 멈춤", "계획 (has_first_shell_vacancy · hop_id) 과 기록 검사 (계획 대조) 가 같은 어긋남을 먼저 잡는다 — 내부 단언"),
 ("run", "S0-3 G0 ⑥ DFT 단일점으로 상태를 못 고름", "load_src 가 qe_collect 의 Zr 두 에너지가 유한 · 있음을 먼저 본다 — 두 겹 지킴 (그 검사는 목록에 있다)"),
 ("run", "S0-3 스프링 값 넘김", "매니페스트 스프링 0.1 = li2s_screen.uma_neb 기본값 0.1 — 값을 안 넘겨도 같은 곡선이라 시험으로 가를 길이 없다 (띠 fmax · 걸음 · fmax 넘김은 목록에 있다)"),
]

TARGETS = {
    "orbits": (HERE / "li2s_orbits.py", M_ORB, "nm"),
    "screen": (HERE / "li2s_screen.py", M_SCR, "nm"),
    "dissolution": (ROOT / "tools" / "cascade" / "dissolution_energy.py", M_DIS, "nm"),
    "neb": (ROOT / "tools" / "sei" / "build_neb_inputs.py", M_NEB, "neb"),
    "run": (HERE / "li2s_stage0_run.py", M_RUN, "nm"),
    "runner": (HERE / "run_li2s_stage0_kgy.sh", M_RUNNER, "nm"),
}


def lang_of(tool: Path) -> str:
    """py (python 사본 · ast 문법 검사) · sh (bash 사본 · bash -n 문법 검사 · 'bash <사본> --selftest')."""
    return "sh" if tool.suffix == ".sh" else "py"


def mut_path(tool: Path, slot: str = "") -> Path:
    """사본은 도구와 같은 폴더 · 이름 앞에 _mut_ (도구 자신을 덮어쓰지 않는다) · --shard i/n 이면 _mut<i>_ (동시에 도는 조각끼리 안 겹친다)."""
    return tool.with_name(f"_mut{slot}_" + tool.name)


def parse_shard(text: str):
    """'i/n' (0 ≤ i < n · n ≥ 1) → (i, n) · 아니면 None."""
    m = re.fullmatch(r"(\d+)/(\d+)", text or "")
    if not m or int(m.group(2)) < 1 or int(m.group(1)) >= int(m.group(2)):
        return None
    return int(m.group(1)), int(m.group(2))


def pick(muts, prefix=None, match=None, shard=None):
    """이름 앞부분 (--prefix) · 정규식 (--match) 으로 고른 뒤 shard (i, n) 이면 i 번째부터 n 개마다 하나 —
    같은 n 의 조각 0 … n−1 을 다 모으면 고른 변이 전부 (빠짐 · 겹침 없음)."""
    sel = [m for m in muts if (prefix is None or m[0].startswith(prefix)) and (match is None or re.search(match, m[0]))]
    return sel if shard is None else sel[shard[0]::shard[1]]


def classify_red(kind: str, stdout: str, stderr: str, rc: int):
    """P2-12: 빨강을 'expected_fail'(예상 단언 실패) 과 'exception'(예외/요약 누락 크래시) 으로 분리 판독한다.
    → (빨강?, category ∈ {'green','expected_fail','exception'}, 요약)."""
    has_tb = ("Traceback (most recent call last):" in (stderr or "")
              or "Traceback (most recent call last):" in (stdout or ""))
    if kind == "nm":
        m = re.search(r"selftest: (\d+)/(\d+)", stdout)
        if m and m.group(1) == m.group(2) and rc == 0 and not has_tb:
            return False, "green", m.group(0)
        if m and m.group(1) != m.group(2) and not has_tb:
            return True, "expected_fail", m.group(0)
        return True, "exception", (m.group(0) if m else f"crash rc={rc}")
    m_ok = re.search(r"✅ selftest (\d+)/(\d+) 통과", stdout)
    m_fail = re.search(r"⛔ selftest 실패 (\d+)/(\d+)", stdout)
    if m_ok and rc == 0 and not has_tb:
        return False, "green", m_ok.group(0)
    if m_fail and not has_tb:
        return True, "expected_fail", m_fail.group(0)
    return True, "exception", (m_ok.group(0) if m_ok else f"crash rc={rc}")


def is_red(kind: str, stdout: str, rc: int):
    """→ (빨강?, 요약). nm = 'selftest: N/M' (N ≠ M 또는 줄 없음 = 빨강) · neb = '✅ selftest N/N 통과' 가 없거나 rc ≠ 0 = 빨강."""
    hit, _, summ = classify_red(kind, stdout, "", rc)
    return hit, summ


def first_fail(stdout: str) -> str:
    return next((ln.strip() for ln in stdout.splitlines() if ln.strip().startswith("✗")), "")


def _selftest() -> int:
    ok = [0, 0]

    def chk(c, m):
        ok[0] += 1
        ok[1] += bool(c)
        print(("  ✓ " if c else "  ✗ ") + m)

    srcs = {k: p.read_text(encoding="utf-8") for k, (p, _, _) in TARGETS.items()}
    for k, (p, muts, _) in TARGETS.items():
        bad = problems(srcs[k], muts, lang_of(p))
        chk(bad == [], f"[양성] {k} 변이 {len(muts)} 개 — 대상이 정확히 한 번씩 · 바꾼 소스 문법 맞음" + (f" {bad}" if bad else ""))
        chk(len({n for n, _, _ in muts}) == len(muts), f"[양성] {k} 변이 이름이 안 겹친다")
        chk(mut_path(p) != p and mut_path(p).parent == p.parent and mut_path(p).name.startswith("_mut_"),
            f"[양성] {k} 사본은 같은 폴더의 _mut_ 파일 (도구를 덮어쓰지 않는다)")
    ten = [(f"n{i}", "a", "b") for i in range(10)]
    parts = [pick(ten, shard=(i, 4)) for i in range(4)]
    chk(sorted(x for pp in parts for x in pp) == sorted(ten) and sum(map(len, parts)) == 10
        and pick(ten, match=r"^n[13]$") == [ten[1], ten[3]] and pick(ten, prefix="n1") == [ten[1]]
        and mut_path(HERE / "x.py", "2").name == "_mut2_x.py" and mut_path(HERE / "x.py", "2") != mut_path(HERE / "x.py")
        and mut_path(HERE / "x.py", "0") != mut_path(HERE / "x.py", "1"),
        "[양성] --shard 조각 넷을 모으면 전부 (빠짐 · 겹침 없음) · --match 정규식 · --prefix · 조각마다 사본 이름이 다르다 (_mut<i>_)")
    chk(parse_shard("0/4") == (0, 4) and parse_shard("3/4") == (3, 4) and parse_shard("4/4") is None and parse_shard("1/0") is None
        and parse_shard("a/4") is None and parse_shard("") is None and parse_shard("1/4x") is None,
        "[음성] --shard 형식: i ≥ n · n = 0 · 숫자 아님 · 빈칸 · 꼬리 글자 거부")
    src = srcs["screen"]
    fake = [("없는 대상", "if 이런_줄은_없다:", "if False:")]
    chk(problems(src, fake) and "0 곳" in problems(src, fake)[0][1], "[음성] 도구에 없는 대상을 잡는다 (낡은 변이)")
    dup = [("두 번", "\n", "\n")]
    chk(problems(src, dup) and "곳" in problems(src, dup)[0][1], "[음성] 여러 번 있는 대상을 잡는다 (어느 줄을 끄는지 모름)")
    syn = [("문법", M_SCR[2][1], "    if (:")]
    chk(problems(src, syn) and "문법" in problems(src, syn)[0][1], "[음성] 문법이 깨지는 변이를 잡는다 (가짜 빨강)")
    chk(is_red("nm", "  ✗ x\nselftest: 80/81\n", 1)[0] and not is_red("nm", "selftest: 81/81\n", 0)[0]
        and is_red("nm", "Traceback ...\n", 1)[0] and is_red("nm", "selftest: 81/81\n", 1)[0],
        "[음성] 판독: N ≠ M · 줄 없음 (crash) · 종료코드 ≠ 0 = 빨강 · N/N 이고 0 = 초록")
    chk(is_red("neb", "⛔ selftest 실패 1/121\n   ✗ a\n", 1)[0] and not is_red("neb", "✅ selftest 121/121 통과 (…)\n", 0)[0]
        and is_red("neb", "", 1)[0], "[음성] neb 판독: '⛔ selftest 실패' · 빈 출력 = 빨강 · '✅ … 통과' + 0 = 초록")
    chk(classify_red("nm", "  ✗ x\nselftest: 80/81\n", "", 1)[:2] == (True, "expected_fail")
        and classify_red("nm", "selftest: 81/81\n", "", 0)[:2] == (False, "green")
        and classify_red("nm", "", "Traceback (most recent call last):\nKeyError: 'x'\n", 1)[:2] == (True, "exception")
        and classify_red("nm", "selftest: 81/81\n", "", 1)[:2] == (True, "exception")
        and classify_red("neb", "⛔ selftest 실패 1/121\n   ✗ a\n", "", 1)[:2] == (True, "expected_fail")
        and classify_red("neb", "", "Traceback (most recent call last):\nValueError: x\n", 1)[:2] == (True, "exception")
        and classify_red("neb", "✅ selftest 121/121 통과\n", "", 0)[:2] == (False, "green"),
        "[FK P2-12] 예상 단언 실패(expected_fail) vs 예외 종료(exception) vs 초록(green) 분리 판독")
    chk(first_fail("  ✓ a\n  ✗ ② 자리\n  ✗ b\n") == "✗ ② 자리", "[양성] 처음 ✗ 줄을 고른다")
    chk(exit_ok(10, 10, 0, [], require_no_exceptions=True)
        and not exit_ok(10, 10, 1, [], require_no_exceptions=True)
        and exit_ok(10, 10, 1, [], require_no_exceptions=False)
        and not exit_ok(9, 10, 0, [], require_no_exceptions=True),
        "[FN P2] --no-exceptions 시 예외 1건 이상이면 종료코드 실패(False) · 예외 0건 + 전원 빨강만 통과")
    print(f"selftest: {ok[1]}/{ok[0]}")
    return 0 if ok[0] == ok[1] else 1


def exit_ok(red: int, total: int, exc_crash: int, left: list, *, require_no_exceptions: bool = False) -> bool:
    """FN P2: 종료코드 판정 — require_no_exceptions=True 면 예외 종료 0건(예상 단언 실패만) 조건을 종료코드에 강제한다."""
    return red == total and not left and (not require_no_exceptions or exc_crash == 0)


def main() -> int:
    args = sys.argv[1:]
    if "--selftest" in args:
        return _selftest()
    only = args[args.index("--only") + 1] if "--only" in args else None
    prefix = args[args.index("--prefix") + 1] if "--prefix" in args else None
    match = args[args.index("--match") + 1] if "--match" in args else None
    shard = None
    if "--shard" in args:
        shard = parse_shard(args[args.index("--shard") + 1] if args.index("--shard") + 1 < len(args) else "")
        if shard is None:
            print("⛔ --shard 는 i/n (0 ≤ i < n)")
            return 2
    slot = str(shard[0]) if shard else ""
    no_exc = "--no-exceptions" in args
    if only is not None and only not in TARGETS:
        print(f"⛔ --only 는 {list(TARGETS)} 중 하나")
        return 2
    todo = {}
    for k, (tool, muts, kind) in TARGETS.items():
        if only not in (None, k):
            continue
        sel = pick(muts, prefix, match, shard)
        if sel:
            todo[k] = (tool, sel, kind)
    if not todo:
        print(f"⛔ 선택된 변이가 없다 (only={only!r}, prefix={prefix!r}, match={match!r}, shard={shard!r})")
        return 2
    srcs = {k: p.read_text(encoding="utf-8") for k, (p, _, _) in todo.items()}
    bad = [(k,) + b for k, (p, muts, _) in todo.items() for b in problems(srcs[k], muts, lang_of(p))]
    if bad:
        print("⛔ 변이 목록이 도구와 맞지 않는다 — 돌리지 않는다:", bad)
        return 2
    red = exp_fail = exc_crash = n = 0
    green, crashes = [], []
    for k, (tool, muts, kind) in todo.items():
        mp = mut_path(tool, slot)
        if mp.exists():
            print(f"⛔ {mp} 가 이미 있다 (앞 실행이 끊겼나) — 지우고 다시 돌린다")
            return 2
        print(f"── {k} ({tool.relative_to(ROOT)} · 변이 {len(muts)})", flush=True)
        try:
            for name, old, new in muts:
                mp.write_text(srcs[k].replace(old, new), encoding="utf-8")
                r = subprocess.run(([sys.executable] if lang_of(tool) == "py" else ["bash"]) + [str(mp), "--selftest"],
                                   capture_output=True, text=True, timeout=900, cwd=str(ROOT))
                hit, cat, summ = classify_red(kind, r.stdout, r.stderr, r.returncode)
                red += hit
                exp_fail += (cat == "expected_fail")
                exc_crash += (cat == "exception")
                n += 1
                if not hit:
                    green.append(f"{k}: {name}")
                elif cat == "exception":
                    crashes.append(f"{k}: {name}")
                why = first_fail(r.stdout) or ((r.stderr.strip().splitlines() or [''])[-1] if hit else '')
                tag = "빨강(단언실패)" if cat == "expected_fail" else ("빨강(예외종료)" if cat == "exception" else "⛔초록")
                print(f"  {tag} {name} ({summ}) {why[:110]}", flush=True)
        finally:
            mp.unlink(missing_ok=True)
    left = [str(mut_path(p, slot)) for p, _, _ in TARGETS.values() if mut_path(p, slot).exists()]
    print(f"깨기 {red}/{n} 빨강 [예상단언실패 {exp_fail} · 예외종료 {exc_crash}] ("
          + " · ".join(f"{k} {len(v[1])}" for k, v in todo.items()) + ")"
          + (f" · 초록 {green}" if green else "") + (f" · 예외목록 {crashes}" if crashes else "")
          + (f" · ⛔ 사본이 남았다 {left}" if left else ""))
    print(f"목록에서 뺀 줄 {len(SKIPPED)} (두 겹 지킴 · 내부 단언 — 이유는 SKIPPED)")
    return 0 if exit_ok(red, n, exc_crash, left, require_no_exceptions=no_exc) else 1


if __name__ == "__main__":
    sys.exit(main())
