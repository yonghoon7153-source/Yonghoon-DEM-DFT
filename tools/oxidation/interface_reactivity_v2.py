#!/usr/bin/env python3
"""interface_reactivity_v2.py — VOLTAGE-RESOLVED electrolyte/cathode interface
reactivity (Richards/Ong 2016, Chem. Mater. 28, 266), the accurate upgrade of
interface_reactivity.py.

Why this is more accurate than v1
---------------------------------
v1 computed the SE/cathode mutual reaction at OCV (closed system). But the real
degradation happens during CHARGE, where the cathode is delithiated and the
local environment is strongly oxidizing (low mu_Li / high voltage). This tool
opens the system to a Li reservoir (GrandPotentialInterfacialReactivity) and
evaluates the most-exothermic SE/cathode reaction AS A FUNCTION OF the applied
voltage V (vs Li/Li+), via mu_Li = mu_Li(Li metal) - V. At high V the cathode
delithiates automatically, so we capture the charged-state reactivity.

  reaction energy more negative  ==  more reactive interface  ==  worse.

Outputs reaction_energy(V) for each electrolyte x cathode, and the comp1-vs-
modelc difference at each voltage (where they may diverge even though OCV is
identical).

Run on gabia/kserver116-27 (MP_API_KEY set, MP reachable, pymatgen+mp_api):
  python3 interface_reactivity_v2.py \
    --electrolytes "Li6PS5Cl:LPSCl" "Li5.4PS4.4Cl1.6:LPSCl1.6" \
    --cathodes LiCoO2 LiNiO2 "LiNi0.8Co0.1Mn0.1O2:NMC811" \
    --voltages 2.5 3.0 3.5 4.0 4.3 \
    --out interface_reactivity_v2.json

cascade 묶음 2 (2026-11-10 · 카드 db/properties/cascade_axes_bundle2_estimand_2026_11_10.json §3b)
  --closed --record_kinks --record_volumes : 행마다 'volumes' (모든 kink 산물의 같은 hull 안정 엔트리 구조 부피 ·
      반응물 hull 분해 · 아지로다이트 Li6PS5Cl 엔트리) — 같은 실행 · 같은 PhaseDiagram. 다른 모드 · 끈 기록은 그대로다.
  --closed_repro NEW.jsonl … --closed_repro_ref OLD.jsonl … : G3b 대조기 (최소 kink 반응식 · x* · dE · Composition 계수 사전).
  ⛔ 이 둘이 못 하는 것: ΔV/V · 등급 · 순위를 내지 않는다 (판독기 몫) · 구조 없는 엔트리의 부피를 추측하지 않는다 ·
     kink 목록 · 부피는 G3b 대상이 아니다 (최소 kink 만) · pymatgen 없이는 둘 다 안 돈다 (selftest 도 그 부분은 불통과로 센다).

cascade 묶음 3C (2026-12-01 · 카드 db/properties/cascade_axes_bundle3c_space_estimand_2026_12_01.json §3b 순서_봉인 ①)
  --fetch_structures --seal SEAL --seal_sha256 H --out_dir DIR : 기준 물질 · 지도용 산물 · 할라이드 암염 판 구조를 한 실행에 받는다
      (mp_api · get_entries_in_chemsys + GGA_GGA+U · entry_volume_record 로 묶음 2 기록과 대조 · 구조 JSON + CIF + fetch_log.json).
  --selftest_fetch3c : 그 부분 selftest 만 (가짜 MP 대리 · 토이 엔트리). ⛔ 못 하는 것은 그 절 머리 주석.
"""
import argparse, json, os, re, sys
from pathlib import Path


def get_entries(elements):
    key = os.environ.get("MP_API_KEY") or os.environ.get("PMG_MAPI_KEY")
    from mp_api.client import MPRester
    with MPRester(key) as mpr:
        entries = mpr.get_entries_in_chemsys(
            elements, additional_criteria={"thermo_types": ["GGA_GGA+U"]})
    print(f"[mp_api] {len(entries)} entries in {'-'.join(sorted(elements))}")
    return entries


def li_metal_mu(entries):
    from pymatgen.core import Composition
    es = [e.energy_per_atom for e in entries
          if e.composition.reduced_formula == "Li"]
    return min(es)  # Li metal reference (eV/atom)


#: 최소 kink 의 x 가 이 안쪽으로 끝점(0 또는 1)에 붙으면 **섞이지 않은 것**으로 본다.
ENDPOINT_TOL = 1e-6


def is_endpoint(x, rxn=None, tol=ENDPOINT_TOL):
    """최소 kink 가 x=0/1 끝점인가 — **두 상이 안 섞였다**는 뜻이다.

    ⛔⛔ **끝점의 뜻은 모드마다 다르다. 한 덩이로 읽으면 틀린다** (2026-09-16 실측).
      · **닫힌계** (`min_rxn_closed`, `use_hull_energy=True`): 반응물을 hull 에너지로
        재므로 끝점 값은 **구성상 정확히 0** 이다. 그래서 *끝점 = 섞어도 hull 밑으로
        안 내려간다 = **상호반응 없음*** 이라는 **정상적이고 의미 있는 판정**이다.
        찍히는 반응식은 그 끝점 상의 **자기 hull 분해**라 좌변에 상대가 없다 — 표시 부작용.
      · **열린계** (`min_rxn_grand`, `include_no_mixing_energy=True`): 끝점 값이 0 이
        아니다. 순수상의 **grand-potential 자체 분해 에너지**가 그 자리에 들어간다.
        그래서 끝점이면 그 숫자는 **계면량이 아니다** — 상대를 한 번도 안 본 값이다.
      실측: 산물 6 종(NdP₅O₁₄·Nd(PO₃)₃·Nd₂(SO₄)₃·NdCl₃·Li₃PO₄·LiPO₃)을 상대로 LPSCl1.6 을
      3.5–4.3 V 열린계로 돌렸더니 **여섯 다 같은 숫자**(−0.6535 / −1.0392 / −1.2706)가 나왔고
      반응식 좌변에 상대가 **없었다**. 전해질 혼자 분해되는 에너지를 여섯 번 다시 잰 것이다.
      오류는 안 났고 값은 그럴듯했다 — 전형적인 조용히 틀린 경로.
      (열린계에서 상대가 **이미 산화가 끝난 안정한 인산염**이면 어떤 혼합도 SE 자체 분해보다
       덜 음수라 최소가 항상 끝점으로 간다. §B 처럼 상대가 **환원 가능한 양극**일 땐 안 그렇다.)
    ⚠ 이 함수가 **안 하는 것**: ① 끝점이 c1 쪽인지 c2 쪽인지 구분하지 않는다 — 판정이 같다.
      ② 모드를 모른다. 뜻풀이는 `endpoint_meaning()` 이 한다. ③ 값을 버리지 않는다 —
      깃발만 단다 (조용히 버리면 "왜 안 나오지" 가 된다).
    """
    flag, _ = endpoint_verdict(x, rxn, tol)
    return bool(flag)


def lhs_species_count(rxn):
    """반응식 **좌변의 화학종 수**. 못 읽으면 None.

    1 이면 상대가 계산에 안 들어간 것이다 — x 를 몰라도 내릴 수 있는 판정이다.
    ⛔ 이 함수가 못 하는 것: 계수를 검산하지 않고, 남은 한 종이 c1 인지 c2 인지도
      모른다 (`is_endpoint` docstring '안 하는 것' ① 과 같은 한계).
    """
    if not rxn or "->" not in str(rxn):
        return None
    n = len([u for u in str(rxn).split("->", 1)[0].split("+") if u.strip()])
    return n or None


def endpoint_verdict(x, rxn=None, tol=ENDPOINT_TOL):
    """(flag, 근거) — **`None`(모름)을 `False`(아니다)로 뭉개지 않는다.**

    ⛔⛔ 2026-09-18 실측. CEI 9 조성 배치(46 칸)의 기록에 `mixing_x` 키가 **아예 없었고**
      (gabia 체크아웃이 게이트 도입 전), 읽는 쪽은 `.get("min_kink_at_endpoint")` 가 준
      `None` 을 **"봤고 괜찮다"** 로 읽었다. 실제로는 `pDef020` 이 4.30·4.50 V 에서
      좌변에 양극 없이 혼자 분해하고 있었다 — 그 값으로 도펀트 효과를 분해했으니
      두 칸이 통째로 틀린 수였다. 오류는 안 났다. 전형적인 조용히 틀린 경로.
    ⇒ 세 단계: ① x 가 실수면 x 로 판정 ② 아니면 **반응식 좌변 종 수**로 판정
      ③ 둘 다 못 읽으면 `None` 을 돌려준다. `None` 을 받은 호출부는 *"못 봤다"* 로
      기록해야 하고, **`False` 로 적으면 안 된다**.
    ⚠ `float('nan')` 도 '모름' 이다 — CSV 경로가 `float(r.get(k,"nan"))` 로 읽어
      오랫동안 nan 이 통과했다 (`x == x` 로 거른다).
    """
    if x is not None and x == x:
        try:
            xf = float(x)
        except (TypeError, ValueError):
            xf = None
        if xf is not None:
            return (xf <= tol or xf >= 1.0 - tol), "mixing_x=%.6f" % xf
    n = lhs_species_count(rxn)
    if n is None:
        return None, "x 도 반응식도 못 읽었다 — **모름**(false 아님)"
    return (n <= 1), f"x 없음 → 반응식 좌변 {n} 종"


def endpoint_meaning(closed):
    """끝점 깃발의 **뜻풀이 문자열** — 기록에 같이 박아 다음 사람이 모드를 안 헷갈리게."""
    if closed:
        return ("끝점(x=0/1) — 닫힌계라 **상호반응 없음**이라는 정상 판정이다 "
                "(use_hull_energy 로 끝점 값은 구성상 0). 반응식 좌변에 상대가 없는 것은 "
                "그 상의 자기 hull 분해가 찍힌 표시 부작용이다.")
    return ("⛔ 끝점(x=0/1) — 열린계에서는 이 숫자가 **계면량이 아니다**. 순수상의 "
            "grand-potential 자체 분해 에너지이고, 상대는 계산에 들어가지 않았다. "
            "호환성 판정에 쓰지 말 것. 산물 인구조사에서도 뺀다.")


def min_rxn_grand(c1, c2, gpd, pd, want_kinks=False):
    """최소 kink 의 (에너지, 반응식, x). `want_kinks` 면 **전 kink** 도 같이 준다.

    ⛔ 2026-09-16 — 종전 판은 `get_kinks()` 를 돌면서 **최소만 남기고 나머지를 버렸다.**
      그래서 Richards/Ong 논문식 *"반응에너지 vs x"* 곡선(LiPOF Fig. 1b–f 형태)을
      그릴 수 없었다. 계산은 이미 다 해 놓고 결과만 버린 것이다.
    ⚠ 이 함수가 못 하는 것: kink 의 x 가 **원자분율**인지 몰분율인지 판정하지 않는다 —
      pymatgen 이 주는 값을 그대로 옮긴다 (`x_atomic_frac` 로 이름 붙인 v1 관례를 따른다).
    ⚠ 반환하는 `min_x` 는 **호출부가 `is_endpoint()` 로 봐야** 의미가 생긴다. 이 값을 읽는
      게이트는 `run_batch`(`endpoint_degenerate` 기록) 와 `product_census`(대상에서 제외)다.
    """
    from pymatgen.analysis.interface_reactions import GrandPotentialInterfacialReactivity
    gir = GrandPotentialInterfacialReactivity(
        c1, c2, gpd, pd_non_grand=pd,
        include_no_mixing_energy=True, use_hull_energy=True)
    min_e, min_rxn, min_x, kinks = 1e9, None, None, []
    for k in gir.get_kinks():
        e = float(k[2])
        if want_kinks:
            kinks.append({"x_atomic_frac": round(float(k[1]), 6),
                          "reaction_energy_eV_per_atom": round(e, 6),
                          "reaction": str(k[3])})
        if e < min_e:
            min_e, min_rxn, min_x = e, str(k[3]), float(k[1])
    return (min_e, min_rxn, min_x, kinks) if want_kinks else (min_e, min_rxn, min_x)


# ── 캐스케이드 90종 일괄 (2026-08-19 신설) ───────────────────────────────────
#: ⛔ **한 chemsys 에 다 넣으면 안 된다.** 90종의 원소 합집합이 44개라
#:   get_entries_in_chemsys 가 부분 chemsys 를 전부 훑어 사실상 끝나지 않는다.
#:   종마다 따로 (Li,P,S,Cl,O + 그 도펀트 원소 + 상대 물질 원소) 로 돈다.
CASCADE_CSV = "db/properties/cascade_v23_all.csv"
#: MP `get_entries_in_chemsys` 가 받아 주는 원소 수 상한 (실측 2026-08-19:
#:   9원소 Ag-Cl-Co-Li-Mn-Ni-O-P-S 통과 · 10원소 Al-Br-Cl-Co-Li-Mn-Ni-O-P-S 에서
#:   `MPRestError: Please specify fewer elements`). 미리 걸러 MP 호출을 아낀다.
MAX_CHEMSYS = 9


def min_rxn_closed(c1, c2, pd):
    """닫힌계(0 V) 상호 반응 — Li 저장고를 **안 연다**.

    ⛔ 왜 따로 필요한가 (2026-08-19) — 상대가 **순수 Li 금속**이면 grand-potential 은
      정의가 안 된다(정규화 분모 0). Li 음극 쪽은 이 닫힌계 쪽으로 재야 하고,
      그게 Sundar 2025 Fig.2 의 Li-anode 판과 **같은 계산**이다.
    ⚠ 대신 **전압축이 없다.** 두 모드의 숫자를 같은 표에 섞으면 안 된다.
    ⚠ 세 번째 반환값 `min_x` 는 `is_endpoint()` 로 봐야 뜻이 생긴다 — 여기선 끝점이
      **정상 판정**("상호반응 없음")이다. `endpoint_meaning(closed=True)` 참조.
    """
    from pymatgen.analysis.interface_reactions import InterfacialReactivity
    ir = InterfacialReactivity(c1, c2, pd, use_hull_energy=True)
    min_e, min_rxn, min_x = 1e9, None, None
    for k in ir.get_kinks():
        e = float(k[2])
        if e < min_e:
            min_e, min_rxn, min_x = e, str(k[3]), float(k[1])
    return min_e, min_rxn, min_x


def kinks_table(kinks):
    """`InterfacialReactivity.get_kinks()` → [{"x", "dE_eV_per_atom", "reaction"}] (x 오름차순) — **기록용** (2026-11-04 · cascade 축 ③).

    x = 반응물 1 (설계 · 전해질) 의 원자 분율 (x = 0 은 상대 물질만 · x = 1 은 반응물 1 만 — 행의 `mixing_x` 와 같은 뜻).
    상대가 Li 금속이면 **0 보다 큰 가장 작은 x** 의 반응식이 완전 환원 끝점 (Li 를 더 넣어도 금속 Li 가 남기만 한다).
    ⛔ 못 하는 것: 이 표로 최소 kink 를 다시 고르지 않는다 (`min_rxn_closed` 몫 · 같은 kinks) · 값은 반올림 기록값이다."""
    out = []
    for k in kinks:
        out.append({"x": round(float(k[1]), 6), "dE_eV_per_atom": round(float(k[2]), 5), "reaction": str(k[3])})
    return sorted(out, key=lambda d: d["x"])


def closed_kinks(c1, c2, pd):
    """닫힌계 kink 전부 (`kinks_table` 꼴) — `--record_kinks` 일 때만 부른다 (`min_rxn_closed` 와 같은 InterfacialReactivity 설정)."""
    from pymatgen.analysis.interface_reactions import InterfacialReactivity
    return kinks_table(InterfacialReactivity(c1, c2, pd, use_hull_energy=True).get_kinks())


# ── 묶음 2 부피 갈래 (2026-11-10 · cascade 축 ⑤ ⑥ · 카드 db/properties/cascade_axes_bundle2_estimand_2026_11_10.json §2 축 ⑤ · §3b) ──
#   `--closed --record_kinks --record_volumes` 가 행마다 'volumes' 를 남긴다 — **같은 실행 · 같은 PhaseDiagram** 의 엔트리 구조 부피.
#   ⛔ 이 기록이 못 하는 것:
#     · ΔV/V 를 내지 않는다 — 부피 · hull 분해 · id 만 적는다 (판독은 analyze_cathode_reactivity.py --bundle2 · 결과 전 규칙).
#     · 부피를 추측하지 않는다 — 필요한 엔트리 하나라도 구조가 없으면 그 행의 기록 전체를 거부한다 (ok False · 사유 · 숫자 없음).
#     · MP PBE 구조 부피를 실험 · 도핑 격자 부피로 고치지 않는다 (MP 에 도핑 상이 없다 · 카드 §1c).
#     · 공간군은 기록용 (symprec 0.1 · 못 내면 None) — 판정에 안 쓴다.
#   G3b 대조기 (closed_repro_compare) 는 반응식을 pymatgen Composition 으로 읽어 계수 사전으로 비교한다 (문자열 · 원자를 손으로 세지 않는다).
VOLUMES_SCHEMA = "closed_volumes/v1"
#: 원자 부피 판 (기록만 · 카드 §2 축 ⑤ 기록만_판) 의 호스트 아지로다이트 — 같은 hull 에서 reduced formula 가 이것인 에너지 최저 엔트리.
ARGYRODITE_RF = "Li6PS5Cl"
#: G3b 허용 (카드 §4 G3b) — x · dE 는 카드 문턱 · 계수는 4 유효숫자 기록값의 반올림 폭 (항마다 ≤ 5e-4 상대) 의 두 배.
REPRO_X_TOL, REPRO_DE_TOL, REPRO_COEF_RTOL = 1e-6, 1e-5, 1e-3
#: 반응식 한 항 — '계수 화학식' 또는 '화학식' (계수 1 생략 · pymatgen Reaction 꼴 · 과학 표기 계수도 읽는다).
_PM_TERM = re.compile(r"^(?:((?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)\s+)?([A-Z][A-Za-z0-9().]*)$")


def _entry_id(e):
    """엔트리 id 문자열 — esw_grand_potential._entry_id_str 를 그대로 쓴다 (mp_api 판마다 dict · 객체 · 문자열)."""
    od = os.path.dirname(os.path.abspath(__file__))
    if od not in sys.path:
        sys.path.insert(0, od)
    from esw_grand_potential import _entry_id_str
    return _entry_id_str(e)


def entry_volume_record(e, sg_cache=None):
    """엔트리 하나 → ({phase, entry_id, material_id, volume_per_atom_A3, nsites, spacegroup, energy_per_atom_eV}, None) ·
    구조가 없거나 못 읽으면 (None, 사유). **부피를 추측하지 않는다** (구조 없는 ComputedEntry 는 거부)."""
    rf = e.composition.reduced_formula
    eid = _entry_id(e)
    st = getattr(e, "structure", None)
    if st is None:
        return None, f"{rf} ({eid or 'id 없음'}): 엔트리에 구조가 없다 — 부피를 추측하지 않는다"
    try:
        n, vol = int(st.num_sites), float(st.volume)
        same = st.composition.reduced_composition.almost_equals(e.composition.reduced_composition)
    except Exception as ex:
        return None, f"{rf} ({eid}): 구조를 못 읽는다 ({type(ex).__name__})"
    if n <= 0 or not (vol > 0) or vol != vol:
        return None, f"{rf} ({eid}): 구조 부피 · 원자 수가 이상하다"
    if not same:
        return None, f"{rf} ({eid}): 구조 조성이 엔트리 조성과 다르다"
    key = (eid, n, round(vol, 6))
    if sg_cache is not None and key in sg_cache:
        sg = sg_cache[key]
    else:
        try:
            from pymatgen.symmetry.analyzer import SpacegroupAnalyzer
            sg = SpacegroupAnalyzer(st, symprec=0.1).get_space_group_symbol()
        except Exception:
            sg = None                                   # 기록용 — 못 내면 None (판정에 안 쓴다)
        if sg_cache is not None:
            sg_cache[key] = sg
    mid = (getattr(e, "data", None) or {}).get("material_id")
    return {"phase": rf, "entry_id": eid, "material_id": None if mid in (None, "") else str(mid),
            "volume_per_atom_A3": vol / n, "nsites": n, "spacegroup": sg,
            "energy_per_atom_eV": round(float(e.energy_per_atom), 6)}, None


def reactant_volume_record(pd, comp, role, given=None, sg_cache=None):
    """반응물 하나 (설계 · 호스트 SE 또는 상대) 의 hull 분해 — 상 · 양 (원자 분율) · 부피 · id 와 혼합 원자 부피.
    (기록, []) · 문제면 (None, [사유…]). 조성이 hull 위 안정상 하나면 basis 'stable_entry' · 아니면 'hull_mixture'."""
    try:
        dec = pd.get_decomposition(comp)
    except Exception as ex:
        return None, [f"{role} {comp.reduced_formula}: hull 분해를 못 낸다 ({type(ex).__name__}: {ex})"]
    phases, why, mix, tot = [], [], 0.0, 0.0
    for e, amt in sorted(dec.items(), key=lambda t: (-float(t[1]), t[0].composition.reduced_formula)):
        v, w = entry_volume_record(e, sg_cache)
        if w:
            why.append(f"{role}: {w}")
            continue
        v["amount_atom_frac"] = float(amt)
        mix += float(amt) * v["volume_per_atom_A3"]
        tot += float(amt)
        phases.append(v)
    if why:
        return None, why
    if not phases or abs(tot - 1.0) > 1e-6:
        return None, [f"{role} {comp.reduced_formula}: 분해 양의 합이 1 이 아니다 ({tot:.8f})"]
    from pymatgen.core import Composition
    single = len(phases) == 1 and Composition(phases[0]["phase"]).reduced_composition.almost_equals(comp.reduced_composition)
    return {"formula_given": given if given is not None else comp.formula.replace(" ", ""),
            "reduced_formula": comp.reduced_formula, "role": role,
            "basis": "stable_entry" if single else "hull_mixture", "decomposition": phases,
            "mixture_volume_per_atom_A3": mix}, []


def reaction_terms_exact(reaction):
    """Reaction → [[인쇄 화학식, 부호 있는 정확한 계수], …] — pymatgen str 과 **같은 항** (reduced formula · 계수 × factor ·
    |계수| ≤ TOLERANCE 인 항은 str 처럼 뺀다) 을 반올림 없이. 반응물 = 음수. (str 은 4 유효숫자라 같은 반응도 정규화가 다르면 반올림이
    달라진다 — 카드 G1c 의 |Δ| ≤ 1e-9 를 지키려면 부피 회계는 이 계수로 한다 · 2026-11-10)."""
    tol = getattr(type(reaction), "TOLERANCE", 1e-6)
    out = []
    for comp, a in zip(reaction.all_comp, reaction.coeffs):
        f, fac = comp.get_reduced_formula_and_factor()
        amt = float(a) * float(fac)
        if abs(amt) > tol:
            out.append([f, amt])
    return out


def rxn_exact_sides(rxn, terms, rtol=5e-4):
    """기록 문자열 rxn 과 그 정확한 계수 terms (reaction_terms_exact) → (좌변, 우변) [(계수, 화학식, Composition)] — 정확한 계수로.
    문자열의 항 (화학식 · 변) 이 terms 와 같고 계수가 인쇄 반올림 폭 (4 유효숫자 · ≤ 5e-4 상대) 안이어야 한다 — 아니면 ValueError
    (다른 반응의 계수를 쓰지 않는다)."""
    from pymatgen.core import Composition
    Ls, Rs = rxn_sides_pm(rxn)
    L = [(-float(a), f, Composition(f)) for f, a in terms if a < 0]
    R = [(float(a), f, Composition(f)) for f, a in terms if a > 0]
    for tag, ex, pr in (("좌변", L, Ls), ("우변", R, Rs)):
        if sorted(f for _, f, _ in ex) != sorted(f for _, f, _ in pr):
            raise ValueError(f"{tag} 항이 문자열과 다르다")
        d = {}
        for c, f, _ in ex:
            d.setdefault(f, []).append(c)
        for c, f, _ in pr:
            if not any(abs(x - c) <= rtol * abs(x) + 1e-12 for x in d[f]):
                raise ValueError(f"{tag} {f} 계수가 문자열 ({c}) 과 반올림 폭 밖이다")
    return L, R


def closed_volume_record(pd, c1, c2, min_rxn, f1=None, f2=None, sg_cache=None):
    """`--record_volumes` 기록 (카드 §2 축 ⑤ 부피_출처 · §3b) — `min_rxn_closed` 와 **같은 PhaseDiagram** 에서:
      · products: 모든 kink (최소 kink 포함) 반응식의 산물마다 같은 hull 의 안정 엔트리 (reduced formula 같음) 의 구조 부피 ÷ 원자 수
      · reactants: c1 (설계 · 호스트 SE) · c2 (상대) 마다 hull 분해 (상 · 양 · 부피 · mp-id) 와 혼합 원자 부피 (에너지와 같은 회계)
      · argyrodite_Li6PS5Cl: 같은 hull 에서 reduced formula Li6PS5Cl 인 에너지 최저 엔트리 (원자 부피 판 · 기록만)
        — hull 원소에 Li · P · S · Cl 이 다 있지 않으면 None + argyrodite_not_applicable (사유) · 주 판 기록은 그대로 (2026-11-11 · 카드 개정 2)
    필요한 엔트리 하나라도 구조가 없거나 · 산물의 안정 엔트리가 하나가 아니거나 · 최소 kink 가 kink 목록에 없으면
    {ok: False, refused: [사유]} (부피 숫자 없음).
    ⛔ 못 하는 것: 최소 kink 를 다시 고르지 않는다 (min_rxn 은 호출부가 준 문자열) · ΔV/V 를 내지 않는다."""
    from pymatgen.analysis.interface_reactions import InterfacialReactivity
    problems = []
    ks = list(InterfacialReactivity(c1, c2, pd, use_hull_energy=True).get_kinks())
    if min_rxn not in {str(k[3]) for k in ks}:
        problems.append("최소 kink 반응식이 kink 목록에 없다 (같은 설정의 InterfacialReactivity 인데 다르다)")
    prods = sorted({c.reduced_formula for k in ks for c in k[3].products})
    stable = {}
    for e in pd.stable_entries:
        stable.setdefault(e.composition.reduced_formula, []).append(e)
    pv = {}
    for rf in prods:
        cand = stable.get(rf, [])
        if len(cand) != 1:
            problems.append(f"산물 {rf}: 같은 hull 의 안정 엔트리가 {len(cand)} 개 (하나여야 한다)")
            continue
        v, w = entry_volume_record(cand[0], sg_cache)
        if w:
            problems.append(f"산물 {w}")
        else:
            pv[rf] = v
    reac = {}
    for tag, c, f, role in (("c1", c1, f1, "SE"), ("c2", c2, f2, "partner")):
        r, w = reactant_volume_record(pd, c, role, given=f, sg_cache=sg_cache)
        problems += w
        if r:
            reac[tag] = r
    argy, argy_na = None, None
    cand = [e for e in pd.all_entries if e.composition.reduced_formula == ARGYRODITE_RF]
    if not cand:
        # 2026-11-11 (카드 개정 2 · 결과 전): 이 hull 의 원소에 아지로다이트 원소 (Li · P · S · Cl) 가 다 있지 않으면 같은 hull 에
        # Li6PS5Cl 이 **있을 수 없다** (Cl 을 F · Br 로 다 바꾼 설계 — TiF4 · ZrF4 · ZrBr4) — 원자 부피 판 (기록만) 만 '해당 없음' 으로
        # 적고 주 판 (hull 혼합) 기록은 거부하지 않는다. 원소가 다 있는데 엔트리가 없으면 예전처럼 거부한다 (MP 결손 · 추측 안 함).
        from pymatgen.core import Composition as _C
        lack = sorted({el.symbol for el in _C(ARGYRODITE_RF).elements} - {el.symbol for el in pd.elements})
        if lack:
            argy_na = f"이 hull 의 원소에 {'·'.join(lack)} 가 없다 — {ARGYRODITE_RF} 가 있을 수 없다 (원자 부피 판 해당 없음 · 기록만 판 · 주 판은 그대로)"
        else:
            problems.append(f"{ARGYRODITE_RF} 엔트리가 이 hull 에 없다 (원자 부피 판을 못 낸다)")
    else:
        e = min(cand, key=lambda x: x.energy_per_atom)
        v, w = entry_volume_record(e, sg_cache)
        if w:
            problems.append(f"아지로다이트 {w}")
        else:
            v.update({"e_above_hull_eV_per_atom": round(float(pd.get_e_above_hull(e)), 6), "n_candidates": len(cand)})
            argy = v
    kt = {}
    for k in ks:
        s = str(k[3])
        try:
            terms = reaction_terms_exact(k[3])
            rxn_exact_sides(s, terms)                  # 인쇄 문자열과 같은 반응인지 (항 · 반올림 폭)
        except Exception as ex:
            problems.append(f"kink {s[:40]}…: 정확한 계수를 못 낸다 ({type(ex).__name__}: {ex})")
            continue
        kt[s] = {"x": round(float(k[1]), 6), "terms": terms}
    if problems:
        return {"schema": VOLUMES_SCHEMA, "ok": False, "refused": problems}
    return {"schema": VOLUMES_SCHEMA, "ok": True,
            "basis": "같은 실행 · 같은 PhaseDiagram — 산물 = pd.stable_entries (reduced formula 같음) · 반응물 = pd.get_decomposition · "
                     "아지로다이트 = pd.all_entries 중 Li6PS5Cl 에너지 최저 · 부피 = entry.structure.volume / num_sites (Å³/atom) · "
                     "kink_terms = 같은 Reaction 객체의 정확한 계수 (반응식 문자열 → 항 · 반올림 없음)",
            "n_kinks": len(ks), "products": pv, "reactants": reac, "argyrodite_Li6PS5Cl": argy,
            "argyrodite_not_applicable": argy_na, "kink_terms": kt}


def rxn_terms_pm(side):
    """반응식 한 변 → [(계수, 화학식, Composition)] — 원자 수는 **pymatgen Composition** 이 센다 (괄호 화학식
    'NaLi11P2(S5Cl)2' 포함 · 화학식 문자열을 직접 세지 않는다). 못 읽으면 ValueError."""
    from pymatgen.core import Composition
    out = []
    for raw in str(side).split("+"):
        t = raw.strip()
        m = _PM_TERM.match(t)
        if not m:
            raise ValueError(f"항을 못 읽는다: {t!r}")
        c = float(m.group(1)) if m.group(1) else 1.0
        comp = Composition(m.group(2))
        if not (c > 0) or comp.num_atoms <= 0:
            raise ValueError(f"계수 · 조성이 이상하다: {t!r}")
        out.append((c, m.group(2), comp))
    return out


def rxn_sides_pm(rxn):
    """'a A + b B -> c C' → (좌변 항, 우변 항) — rxn_terms_pm 꼴. 화살표가 하나가 아니면 ValueError."""
    if not isinstance(rxn, str) or rxn.count("->") != 1:
        raise ValueError("반응식 화살표가 하나가 아니다")
    lhs, rhs = rxn.split("->")
    return rxn_terms_pm(lhs), rxn_terms_pm(rhs)


def comp_key_pm(comp):
    """조성 열쇠 — 원자 분율 (원소 · 9 자리) 묶음. 화학식 단위 · 표기 ('Li0.5Ni1O2' · 'LiNi2O4') 와 무관하게 같은 조성은 같은 열쇠."""
    return tuple(sorted((el.symbol, round(float(x), 9)) for el, x in comp.fractional_composition.items() if float(x) > 1e-12))


def rxn_atoms_pm(rxn):
    """반응식 → (좌변 {조성 열쇠: 원자 수}, 우변 {…}) — 원자 수 = 계수 × Composition.num_atoms (화학식 단위와 무관한 계수 사전)."""
    out = []
    for side in rxn_sides_pm(rxn):
        d = {}
        for c, _f, comp in side:
            k = comp_key_pm(comp)
            d[k] = d.get(k, 0.0) + c * float(comp.num_atoms)
        out.append(d)
    return out[0], out[1]


def rxn_balance_pm(rxn, rtol=REPRO_COEF_RTOL):
    """원소별 원자 수 보존 (pymatgen Composition) — (ok, 최악 상대 차, 사유 | None). 계수가 4 유효숫자 기록값이라
    원소마다 |좌 − 우| ≤ rtol × max(좌, 우) (항마다 반올림 ≤ 5e-4 상대 → 합 ≤ 1e-3). 못 읽으면 (False, None, 사유)."""
    try:
        L, R = rxn_sides_pm(rxn)
    except ValueError as ex:
        return False, None, f"반응식을 못 읽는다 ({ex})"
    def el(side):
        d = {}
        for c, _f, comp in side:
            for e, n in comp.items():
                d[e.symbol] = d.get(e.symbol, 0.0) + c * float(n)
        return d
    a, b = el(L), el(R)
    worst, bad = 0.0, []
    for e in sorted(set(a) | set(b)):
        x, y = a.get(e, 0.0), b.get(e, 0.0)
        m = max(abs(x), abs(y))
        worst = max(worst, abs(x - y) / m if m > 0 else 0.0)
        if abs(x - y) > rtol * m + 1e-9:
            bad.append(e)
    return (not bad), worst, (f"원자 수가 안 맞는 원소 {bad}" if bad else None)


def _repro_rows(paths):
    """jsonl 여럿 → 행 목록 (못 읽는 줄은 ValueError — 조용히 버리지 않는다)."""
    rows = []
    for p in paths:
        for i, ln in enumerate(Path(p).read_text(encoding="utf-8").splitlines(), 1):
            if ln.strip():
                try:
                    rows.append(json.loads(ln))
                except ValueError as ex:
                    raise ValueError(f"{p} {i} 번째 줄을 못 읽는다 ({type(ex).__name__})") from ex
    return rows


def closed_repro_compare(new_rows, ref_rows, labels=("LNO_half", "LNO_full", "Li"), expected=None,
                         tol_x=REPRO_X_TOL, tol_de=REPRO_DE_TOL, coef_rtol=REPRO_COEF_RTOL):
    """G3b 대조기 (카드 §4 G3b · ED P2-4) — 닫힌계 jsonl 의 (종, 상대) 마다 새 실행 대 원자료:
      ① 둘 다 정상 행 하나 (오류 · 건너뜀 없음) · formula 같음
      ② |Δx*| ≤ tol_x · |ΔdE| ≤ tol_de (eV/atom)
      ③ 최소 kink 반응식의 좌 · 우변 계수 사전 (pymatgen Composition 조성 열쇠 → 원자 수) 의 열쇠가 같고 값이 coef_rtol 안
    expected = 볼 (종, 상대) 목록 (없으면 두 쪽 합집합 — 한쪽에만 있으면 불통과). 반환 {ok, n_keys, n_pass, failures, …}.
    ⛔ 못 하는 것: 반응을 다시 계산하지 않는다 · kink 목록 · 부피는 안 본다 (최소 kink 만 · 카드 G3b) · 옛 열린계
      'results → by_voltage' 꼴 (reproduce_check 몫) 을 읽지 않는다."""
    def ix(rows):
        d = {}
        for r in rows or []:
            if isinstance(r, dict) and r.get("cathode") in labels:
                d.setdefault((r.get("species"), r.get("cathode")), []).append(r)
        return d
    N, O = ix(new_rows), ix(ref_rows)
    keys = sorted(set(N) | set(O), key=str) if expected is None else sorted({tuple(k) for k in expected}, key=str)
    fails, n_pass, n_str = [], 0, 0
    for k in keys:
        a_, b_ = N.get(k) or [], O.get(k) or []
        why = []
        if len(a_) != 1:
            why.append(f"새 행 {len(a_)} 개")
        if len(b_) != 1:
            why.append(f"원자료 행 {len(b_)} 개")
        if not why:
            a, b = a_[0], b_[0]
            for tag, r in (("새", a), ("원자료", b)):
                if "error" in r or "skipped" in r or not isinstance(r.get("dE_eV_per_atom"), (int, float)) \
                        or not isinstance(r.get("reaction"), str):
                    why.append(f"{tag} 행이 정상 닫힌계 행이 아니다")
            if not why:
                if a.get("formula") != b.get("formula"):
                    why.append("formula 가 다르다")
                xa, xb = a.get("mixing_x"), b.get("mixing_x")
                if not (isinstance(xa, (int, float)) and isinstance(xb, (int, float))) or abs(xa - xb) > tol_x + 1e-12:
                    why.append(f"x* 차 > {tol_x}")
                if abs(a["dE_eV_per_atom"] - b["dE_eV_per_atom"]) > tol_de + 1e-12:
                    why.append(f"dE 차 > {tol_de} eV/atom")
                try:
                    sa, sb = rxn_atoms_pm(a["reaction"]), rxn_atoms_pm(b["reaction"])
                except ValueError as ex:
                    why.append(f"반응식을 못 읽는다 ({ex})")
                else:
                    for side, da, db in (("좌변", sa[0], sb[0]), ("우변", sa[1], sb[1])):
                        if set(da) != set(db):
                            why.append(f"{side} 조성이 다르다")
                            continue
                        if any(abs(da[q] - db[q]) > coef_rtol * max(abs(da[q]), abs(db[q])) + 1e-9 for q in da):
                            why.append(f"{side} 계수가 다르다 (> {coef_rtol} 상대)")
                n_str += a["reaction"] == b["reaction"]
        if why:
            fails.append({"species": k[0], "cathode": k[1], "why": why})
        else:
            n_pass += 1
    return {"ok": bool(keys) and not fails, "n_keys": len(keys), "n_pass": n_pass, "n_fail": len(fails),
            "n_string_equal": n_str, "failures": fails[:50], "labels": list(labels),
            "tolerances": {"x": tol_x, "dE_eV_per_atom": tol_de, "coef_rtol": coef_rtol},
            "rule": "카드 §4 G3b — (종, 상대) 마다 x* · dE · 최소 kink 반응식 계수 사전 (pymatgen Composition) 이 원자료와 같다"}


def why_skip(e_formula, c_formula, open_elements=("Li",), closed=False):
    """이 (전해질, 상대) 쌍을 **돌리기 전에** 막아야 하는 이유. 없으면 None.

    ⛔ 왜 필요한가 (2026-08-19 실측) — 두 실패가 조용하지 않게 하려고.
      ① 상대가 **순수 Li 금속**이면 grand-potential 이 정의되지 않는다.
         pymatgen 이 `grand_potential /= sum(comp[el] for el in comp
         if el not in chempots)` 로 정규화하는데, Li 저장고를 열어 두면 분모가 0 이라
         ZeroDivisionError 가 난다. **Li 음극 쪽은 닫힌계(0 V) InterfacialReactivity**
         로 따로 재야 한다 — 이 도구의 일이 아니다.
      ② chemsys 가 MAX_CHEMSYS 를 넘으면 MP 가 거절한다. NCM811 처럼 전이금속을
         셋 얹는 상대가 그렇다 → **LiCoO2 · LiNiO2 · LiMn2O4 처럼 하나씩** 쓴다.
    """
    from pymatgen.core import Composition
    cc = Composition(c_formula)
    rest = [el.symbol for el in cc.elements if el.symbol not in open_elements]
    if not rest and not closed:
        return ("상대가 순수 " + "/".join(open_elements) +
                " 이라 grand-potential 이 정의되지 않는다 "
                "(정규화 분모 0). 닫힌계 0 V InterfacialReactivity 로 따로 잴 것")
    n = len(set(el.symbol for el in Composition(e_formula).elements)
            | set(el.symbol for el in cc.elements) | set(open_elements))
    if n > MAX_CHEMSYS:
        return f"chemsys {n} 원소 > {MAX_CHEMSYS} — MP 가 거절한다 (상대를 단일 전이금속으로)"
    return None


def champion_formulas(csv_path):
    """rank_combined==1 행에서 **종당 하나**의 조성식을 만든다.

    이 함수가 **못 하는 것**: 어느 라벨(x020/x050/x100)의 챔피언인지 고르지 않는다 —
      먼저 나온 것을 쓴다. 세 라벨은 실제 농도가 전부 0.25 로 같으므로 조성 자체는
      비슷하나 **자리·시드가 다르다** (kb/results/site_preference_bar_meaning_2026_08_18.md).
    """
    import csv as _csv, io as _io, os as _os, sys as _sys
    _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(
        _os.path.abspath(__file__))), "cascade"))
    from cascade_ids import base_species
    rows = [r for r in _csv.DictReader(_io.open(csv_path, encoding="utf-8"))
            if r.get("rank_combined") == "1"]
    if not rows:
        return {}
    cols = [c for c in rows[0] if c.startswith("composition_")]
    out = {}
    for r in rows:
        sp = base_species(r["dopant"])
        if sp in out:
            continue
        parts = []
        for c in cols:
            v = r.get(c)
            if v in ("", None):
                continue
            try:
                n = float(v)
            except ValueError:
                continue
            if n > 0:
                parts.append(f"{c.split('_')[1]}{n:g}")
        if parts:
            out[sp] = "".join(parts)
    return out


def run_batch(a):
    """종마다 자기 chemsys 로 계면 반응성을 잰다. JSONL 이라 **이어달리기 가능**."""
    import time
    from pymatgen.core import Composition, Element
    from pymatgen.analysis.phase_diagram import PhaseDiagram, GrandPotentialPhaseDiagram

    forms = champion_formulas(a.batch_from) if a.batch_from is not True else {}
    if a.only:
        # 기준선용 — 캐스케이드 밖의 조성을 같은 기계로 돌린다 (resume·차단 그대로).
        forms = {}
        for spec in a.only:
            lab, _, f = spec.partition(":")
            forms[lab] = f or lab
    out = Path(a.out if a.out.endswith(".jsonl") else a.out + "l")
    done = set()
    if a.resume and out.exists():
        for ln in out.read_text().splitlines():
            try:
                done.add((json.loads(ln)["species"], json.loads(ln)["cathode"]))
            except Exception:
                pass
        print(f"[resume] 이미 끝난 (종,상대) 쌍 {len(done)}개는 건너뛴다")

    todo = sorted(forms)[: a.limit] if a.limit else sorted(forms)
    _sgc = {}                       # --record_volumes 공간군 캐시 (엔트리 id · 원자 수 · 부피 열쇠 — 기록용)
    _pdc = {}                       # chemsys → (엔트리 · PhaseDiagram · μ_Li) — 같은 chemsys 를 쌍마다 다시 받지 않는다
    print(f"종 {len(todo)}개 x 상대 {len(a.cathodes)}개 = {len(todo) * len(a.cathodes)} 쌍")
    for i, sp in enumerate(todo, 1):
        for cat in a.cathodes:
            cstr, _, clab = cat.partition(":")
            clab = clab or cstr
            if (sp, clab) in done:
                continue
            t0 = time.time()
            skip = why_skip(forms[sp], cstr, closed=a.closed)
            if skip:
                rec = {"species": sp, "cathode": clab, "skipped": skip, "seconds": 0.0}
                with out.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                print(f"[{i}/{len(todo)}] {sp:10s} vs {clab:8s} SKIP {skip[:56]}")
                continue
            try:
                elems = set(Composition(forms[sp]).elements) | set(Composition(cstr).elements)
                elems.add(Element("Li"))
                chem = sorted(e.symbol for e in elems)
                if tuple(chem) not in _pdc:  # 2026-11-16 [혁주] 1 단계: 양극 Li 함량 격자 20 쌍이 chemsys 하나 — 조회 · 상도는 한 번
                    _ents = get_entries(chem)
                    _pdc[tuple(chem)] = (_ents, PhaseDiagram(_ents), li_metal_mu(_ents))
                entries, pd, mu0 = _pdc[tuple(chem)]
                rec = {"species": sp, "formula": forms[sp], "cathode": clab,
                       "cathode_formula": cstr, "chemsys": chem,
                       "mode": "closed_0V" if a.closed else "grand_potential",
                       "mu_Li_metal_eV": round(mu0, 4)}
                if a.closed:
                    e, rxn, x = min_rxn_closed(Composition(forms[sp]), Composition(cstr), pd)
                    rec["dE_eV_per_atom"] = round(e, 5)
                    rec["reaction"] = rxn
                    rec["mixing_x"] = None if x is None else round(x, 6)
                    _fl, _why = endpoint_verdict(x, rxn)
                    rec["min_kink_at_endpoint"] = _fl      # ⚠ None = **못 봤다**
                    rec["endpoint_basis"] = _why
                    if rec["min_kink_at_endpoint"]:
                        rec["endpoint_meaning"] = endpoint_meaning(True)
                    if getattr(a, "record_kinks", False):     # 2026-11-04 cascade 축 ③ R3 (완전 환원 끝점 산물 · 기록만)
                        rec["kinks"] = closed_kinks(Composition(forms[sp]), Composition(cstr), pd)
                    if getattr(a, "record_volumes", False):   # 2026-11-10 cascade 묶음 2 축 ⑤ ⑥ (같은 실행 · 같은 PhaseDiagram)
                        rec["volumes"] = closed_volume_record(pd, Composition(forms[sp]), Composition(cstr), rxn,
                                                              f1=forms[sp], f2=cstr, sg_cache=_sgc)
                else:
                    rec["by_voltage"] = {}
                    for V in a.voltages:
                        gpd = GrandPotentialPhaseDiagram(entries, {Element("Li"): mu0 - V})
                        e, rxn, x = min_rxn_grand(Composition(forms[sp]), Composition(cstr),
                                                  gpd, pd)
                        _fl, _why = endpoint_verdict(x, rxn)
                        cell = {"dE_eV_per_atom": round(e, 5), "reaction": rxn,
                                "mixing_x": None if x is None else round(x, 6),
                                "min_kink_at_endpoint": _fl,   # ⚠ None = **못 봤다**
                                "endpoint_basis": _why}
                        if cell["min_kink_at_endpoint"]:
                            cell["endpoint_meaning"] = endpoint_meaning(False)
                        rec["by_voltage"][f"{V:.2f}"] = cell
                rec["seconds"] = round(time.time() - t0, 1)
            except Exception as ex:
                rec = {"species": sp, "cathode": clab, "error": f"{type(ex).__name__}: {ex}",
                       "seconds": round(time.time() - t0, 1)}
            with out.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            if "error" in rec:
                bad = "ERR " + rec["error"][:40]
            elif "dE_eV_per_atom" in rec:
                # 닫힌계 끝점 = **상호반응 없음**이라는 정상 판정 → 조용한 표시
                bad = "%+.4f (0 V)%s" % (rec["dE_eV_per_atom"],
                                         "  [끝점 = 반응없음]"
                                         if rec.get("min_kink_at_endpoint") else "")
                if isinstance(rec.get("volumes"), dict) and not rec["volumes"].get("ok"):
                    bad += f"  ⛔부피 기록 거부 ({len(rec['volumes'].get('refused') or [])} 사유)"
            else:
                bad = "%+.4f" % min(v["dE_eV_per_atom"] for v in rec["by_voltage"].values())
                # 열린계 끝점 = **계면을 안 쟀다** → 시끄럽게
                ne = sum(1 for v in rec["by_voltage"].values()
                         if v.get("min_kink_at_endpoint"))
                if ne:
                    bad += f"  ⛔끝점 {ne}/{len(rec['by_voltage'])} — 계면량 아님(자체분해)"
            print(f"[{i}/{len(todo)}] {sp:10s} vs {clab:8s} {bad}  ({rec['seconds']:.0f}s)")
    print(f"\n→ {out}")


def _selftest():
    ok = True

    def chk(c, m):
        nonlocal ok
        print(("  ✓ " if c else "  ✗ ") + m)
        ok &= bool(c)

    import tempfile, os as _os
    root = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    csvp = _os.path.join(root, CASCADE_CSV)
    if _os.path.exists(csvp):
        f = champion_formulas(csvp)
        chk(len(f) == 90, f"[양성] 챔피언 조성 90종 (얻은 것 {len(f)})")
        chk(all(("Li" in v and "P" in v and "S" in v) for v in f.values()),
            "[양성] 모든 조성에 host 원소 Li·P·S 가 있다")
        chk("Ag2O" in f and "O1" in f["Ag2O"],
            f"[양성] Ag2O 챔피언에 O 가 있다 ({f.get('Ag2O')})")
    else:
        chk(False, f"[전제] {CASCADE_CSV} 가 있어야 한다")
    # ── kinks_table (2026-11-04 · 축 ③ R3 기록) — pymatgen 없이 가짜 kink 로 ─────────
    _kt = kinks_table([(2, 0.4, -0.31, "a -> b", 1.0), (0, 0.0, 0.0, "Li -> Li", 0.0), (1, 0.1234567, -0.12, "c -> d", 1.0)])
    chk([d["x"] for d in _kt] == [0.0, 0.123457, 0.4] and _kt[1]["reaction"] == "c -> d" and _kt[2]["dE_eV_per_atom"] == -0.31,
        "[양성] kinks_table: x 오름차순 · 반올림 · 반응식 문자열 (가장 작은 x>0 = 완전 환원 끝점)")
    _ap_h = _sp_kt = None
    try:
        import subprocess as _sp_kt
        _ap_h = _sp_kt.run([sys.executable, __file__, "--help"], capture_output=True, text=True, timeout=60).stdout
    except Exception:
        pass
    chk(bool(_ap_h) and "--record_kinks" in _ap_h, "[양성] --record_kinks 인자가 있다 (기본 꺼짐 — 축 ① · ② · 다른 호출부는 그대로)")
    # ── why_skip: 두 실패를 **돌리기 전에** 막는가 ────────────────────────
    try:
        chk(why_skip("Li6PS5Cl", "LiCoO2") is None,
            "[양성] LCO 는 통과 (chemsys 7)")
        chk("순수" in (why_skip("Li6PS5Cl", "Li") or ""),
            "[음성] 순수 Li 상대는 막는다 (ZeroDivisionError 예방)")
        chk(why_skip("Li6PS5Cl", "Li", closed=True) is None,
            "[양성] --closed 면 순수 Li 도 통과 (닫힌계엔 그 문제가 없다)")
        chk("chemsys" in (why_skip("Cl4Li21P4S17Al1Br3", "LiNi0.8Co0.1Mn0.1O2") or ""),
            "[음성] 10원소 NCM811 조합은 막는다 (MPRestError 예방)")
        chk(why_skip("Cl4Li21P4S17Al1Br3", "LiNiO2") is None,
            "[양성] 같은 종도 단일 전이금속 상대면 통과")

    except ImportError:
        print("  ⚠ pymatgen 없음 — why_skip 시험 건너뜀 (여기선 정상)")
    # ⛔음성 (2026-09-16 실측 사고) — `--closed --electrolytes` 는 **조용히 무시됐다.**
    #   오류도 경고도 없이 열린계를 돌리고 전압 쓸이가 찍힌 출력을 냈다. 7 종을 그렇게
    #   돌려 놓고 전압줄을 보고서야 알아챘다. 이제 **시작을 막는다.**
    import subprocess as _sp
    import sys as _sys
    _r = _sp.run([_sys.executable, __file__, "--closed",
                  "--electrolytes", "Li6PS5Cl:x", "--cathodes", "LiCoO2"],
                 capture_output=True, text=True)
    chk(_r.returncode != 0 and "구현돼" in (_r.stderr + _r.stdout),
        "[음성] `--closed --electrolytes` 는 **조용히 돌지 않고 거절한다** "
        f"(rc={_r.returncode})")
    chk("--only" in (_r.stderr + _r.stdout),
        "[음성] 거절하면서 **대안 경로(--only)를 알려 준다** — 막기만 하면 사람이 헤맨다")
    with tempfile.TemporaryDirectory() as d:
        p = _os.path.join(d, "empty.csv")
        open(p, "w").write("dopant,rank_combined\nMgO,2\n")
        chk(champion_formulas(p) == {},
            "[음성] rank_combined==1 이 없으면 빈 dict (엉뚱한 조성을 만들지 않는다)")
        p2 = _os.path.join(d, "nocomp.csv")
        open(p2, "w").write("dopant,rank_combined\nMgO,1\n")
        chk(champion_formulas(p2) == {},
            "[음성] composition_* 열이 없으면 빈 dict")
    # ── 산물 파서·인구조사 (2026-09-16 신설) ────────────────────────────────
    #   왜: 종전 판이 `min_rxn` 을 계산해 놓고 **버렸다**. 숫자만 남아 갭 단계(§C)의
    #   입력을 JSON 에서 못 읽었는데, 화면에는 찍혀서 '되는 것처럼' 보였다.
    def chk(c, n):
        nonlocal ok
        print(("  ✓ " if c else "  ✗ ") + n)
        ok = ok and bool(c)

    chk(rhs_products("0.74 A + 0.26 B -> 0.08247 Co9S8 + 0.1134 Li2SO4 + LiCl")
        == ["Co9S8", "Li2SO4", "LiCl"], "산물 파서: 계수를 떼고 산물만")
    chk(rhs_products("A -> 1.5e-2 P2S7") == ["P2S7"], "산물 파서: 지수 계수")
    chk(rhs_products("A -> LiCl + 2 Li2S") == ["LiCl", "Li2S"], "산물 파서: 계수 없는 항")
    chk(rhs_products("LiCoO2 + Li6PS5Cl") == [], "[음성] `->` 가 없으면 빈 목록 (왼쪽을 산물로 삼지 않는다)")
    chk(rhs_products(None) == [] and rhs_products(123) == [], "[음성] 문자열이 아니면 죽지 않고 빈 목록")
    chk(rhs_products("A ->") == [], "[음성] 오른쪽이 비면 빈 목록")
    _r = {"C": {"reactions": {"4.30": {"m": "x -> 0.1 Co9S8 + LiCl", "c": "x -> LiCl"}}}}
    _c = product_census(_r)
    chk(_c["n_unique"] == 2 and _c["counts"]["LiCl"] == 2, "인구조사: 중복을 센다")
    chk(_c["first_seen"]["Co9S8"] == "C@4.30V/m", "인구조사: 처음 나온 곳을 기록한다")
    chk(product_census({})["n_unique"] == 0 and product_census(None)["n_unique"] == 0,
        "[음성] 빈 입력에 죽지 않는다")
    chk(product_census({"C": {"by_voltage": {"4.30": {"m": -1.0}}}})["n_unique"] == 0,
        "[음성] `reactions` 가 없으면 0 — 숫자만 있는 옛 JSON 을 산물로 지어내지 않는다")
    _lr = {"C": {"reactions": {"4.30": {"m": "x -> 6 Li + SCl"}}}}
    _lc = product_census(_lr)
    chk("Li" not in _lc["counts"] and _lc["reservoir_excluded"].get("Li") == 1,
        "[음성] 열린 원소 홑원소(Li)를 산물로 세지 않는다 — 저장소 회계다")
    chk(_lc["counts"].get("SCl") == 1, "같은 반응의 진짜 산물은 센다")
    chk(product_census(_lr, open_elements=())["counts"].get("Li") == 1,
        "[음성] open_elements 를 비우면 Li 도 센다 (제외가 인자로 제어된다)")
    # ── 끝점 퇴화 (2026-09-16 신설) ─────────────────────────────────────────
    #   왜: dual-compat 실행에서 열린계 최소 kink 가 여섯 상대 **전부** x=0 에 걸려
    #   전해질 자체분해 산물(PCl₅·P₂S₇·SCl)이 48 회씩 §C 후보로 올라왔다. 값은
    #   그럴듯했고 오류도 안 났다 — 조용히 틀린 경로.
    chk(is_endpoint(0.0) and is_endpoint(1.0), "끝점 판정: x=0·x=1 을 잡는다")
    chk(not is_endpoint(0.5) and not is_endpoint(0.0001),
        "[음성] 안쪽 x 는 끝점이 아니다 (0.0001 도 통과시키면 진짜 계면을 버린다)")
    # ── x 가 없을 때 (2026-09-18 실측 재현) ──────────────────────────────
    #   CEI 46 칸에 `mixing_x` 키가 아예 없었다. 옛 판은 `is_endpoint(None) → False` 라
    #   기록에 `min_kink_at_endpoint: false` 가 박혔고, 읽는 사람은 "봤고 괜찮다" 로 읽었다.
    #   실제로는 pDef020 이 4.30·4.50 V 에서 좌변에 양극 없이 혼자 분해하고 있었다.
    _PDEF020 = ("Li6.4P0.8S4.1Cl1.6O0.3 -> 6.4 Li + 0.34 P2S7 + 0.12 S "
                "+ 0.06 P2O5 + 1.6 SCl")
    _MIXED = ("0.5 Li5.8Nd0.2P0.8S4.1Cl1.6O0.3 + 0.5 LiCoO2 -> 3.4 Li + 0.8 SCl "
              "+ 0.05 NdP5O14 + 0.05 Nd(PO3)3 + 0.5 CoS2 + 0.25 S")
    chk(is_endpoint(None, _PDEF020),
        "[회귀] x 가 없어도 **좌변 1 종**이면 끝점이다 — 실제로 놓쳤던 pDef020 반응식")
    chk(not is_endpoint(None, _MIXED),
        "[음성] x 가 없어도 좌변 2 종이면 끝점이 **아니다** — 멀쩡한 칸을 버리면 안 된다")
    chk(endpoint_verdict(None, None)[0] is None,
        "[음성] x 도 반응식도 없으면 **None(모름)** — False 로 뭉개면 '봤고 괜찮다' 가 된다")
    chk(is_endpoint(float("nan"), _PDEF020),
        "[음성] nan 도 '모름' 이다 — CSV 경로의 float(...,'nan') 가 통과하던 구멍")
    chk(lhs_species_count(_PDEF020) == 1 and lhs_species_count(_MIXED) == 2,
        "좌변 종 수: 1 vs 2 를 센다")
    chk(lhs_species_count("반응식아님") is None and lhs_species_count("") is None,
        "[음성] '->' 가 없으면 0 이 아니라 None — 못 읽은 것을 1 종으로 세면 전부 끝점이 된다")
    chk(endpoint_verdict(0.5, _PDEF020)[0] is False,
        "[음성] x 가 있으면 x 가 이긴다 — 반응식 표기가 x 를 덮어쓰지 않는다")
    chk("mixing_x" in endpoint_verdict(0.5, None)[1]
        and "좌변" in endpoint_verdict(None, _MIXED)[1],
        "근거 문자열이 **어느 경로로 판정했는지** 말한다 (기록에 박힌다)")
    chk("계면량이 아니다" in endpoint_meaning(False)
        and "상호반응 없음" in endpoint_meaning(True),
        "뜻풀이가 모드마다 다르다 — 닫힌계 끝점은 정상 판정, 열린계 끝점은 무효")
    _dr = {"C": {"reactions": {"3.50": {"m": "x -> PCl5 + SCl", "c": "x -> LiCl"}},
                 "endpoint_degenerate": {"3.50": {"m": True, "c": False}}}}
    _dc = product_census(_dr)
    chk("PCl5" not in _dc["counts"] and "SCl" not in _dc["counts"],
        "[음성] 끝점 퇴화 칸의 산물은 **세지 않는다** (자체분해라 계면 산물이 아니다)")
    chk(_dc["counts"].get("LiCl") == 1,
        "같은 전압의 퇴화 아닌 칸은 그대로 센다 (통째로 버리지 않는다)")
    chk(_dc["endpoint_degenerate_excluded"] == ["C@3.50V/m"],
        "뺀 칸을 **이름으로 남긴다** — 조용히 버리면 '왜 안 나오지' 가 된다")
    chk(product_census({"C": {"reactions": {"3.50": {"m": "x -> PCl5"}}}})
        ["counts"].get("PCl5") == 1,
        "[하위호환] endpoint_degenerate 필드가 없는 옛 JSON 은 전부 유효로 센다")
    chk("Li2S" in product_census({"C": {"reactions": {"0": {"m": "x -> Li2S"}}}})["counts"],
        "[음성] Li 화합물은 홑원소가 아니므로 남는다 (Li2S 를 Li 로 오인하지 않는다)")

    # ── parse_formula / p_host_ladder (2026-09-17) ──────────────────────────
    chk(parse_formula("Li3PO4") == {"Li": 3.0, "P": 1.0, "O": 4.0},
        "간단한 식을 센다")
    chk(parse_formula("LiNd(PO3)4")["P"] == 4.0
        and parse_formula("LiNd(PO3)4")["O"] == 12.0,
        "[음성] 괄호를 편다 — LiNd(PO3)4 는 P 4·O 12 다 (안 펴면 P 1 로 보인다)")
    chk(parse_formula("LiNd(PO3)4")["Li"] / parse_formula("LiNd(PO3)4")["P"] == 0.25,
        "[음성] 그래서 Li/P 가 1 이 아니라 0.25 다 (2026-09-17 실제 오독)")
    chk(parse_formula("Ni(PO3)2")["P"] == 2.0,
        "괄호 곱수가 안쪽 원소 전부에 걸린다 (Ni(PO3)2 → P 2)")
    chk("Li" not in parse_formula("Ni(PO3)2"),
        "[음성] 없는 원소를 0 으로 만들어 넣지 않는다 (키 자체가 없다)")
    chk(parse_formula("Co9S8") == {"Co": 9.0, "S": 8.0},
        "두 자리 원소기호를 한 글자로 쪼개지 않는다")

    import tempfile as _tf, os as _os
    _hdr = "cathode,electrolyte,voltage_V,x_atomic_frac,is_minimum,reaction\n"
    _body = ("LiCoO2,m,2.5,0.5,1,a -> 0.3 Li3PO4 + 0.7 CoS2\n"
             "LiCoO2,m,4.5,0.5,1,a -> 0.1 CoP4O11 + 0.5 P2S7\n"
             "LiCoO2,m,4.5,1.0,1,a -> 0.5 PCl5\n"            # 끝점 — 빠져야 한다
             "LiCoO2,m,3.0,0.5,0,a -> 9 Li3PO4\n")           # 최소 아님 — 빠져야 한다
    _fd, _pth = _tf.mkstemp(suffix=".csv"); _os.close(_fd)
    Path(_pth).write_text(_hdr + _body, encoding="utf-8")
    _L = p_host_ladder(_pth)
    _os.unlink(_pth)
    chk(_L["n_conditions"] == 2,
        "[음성] is_minimum 이 거짓인 행과 끝점 행은 세지 않는다")
    chk(_L["endpoint_excluded"] == ["m@4.5V/LiCoO2"],
        "[음성] 뺀 끝점을 이름으로 남긴다 (조용히 버리지 않는다)")
    chk(_L["by_electrolyte_voltage"]["m@2.5"]["rung_max"] == 3.0
        and _L["by_electrolyte_voltage"]["m@4.5"]["rung_max"] == 0.0,
        "사다리 칸(max Li/P) 이 전압과 함께 내려간다")
    chk(_L["by_electrolyte_voltage"]["m@4.5"]["cathodes_with_P_S_host"] == ["LiCoO2"]
        and _L["by_electrolyte_voltage"]["m@2.5"]["cathodes_with_P_S_host"] == [],
        "[음성] P-S 수용상(P2S7)이 있는 칸만 표시한다 — 인산염만 있는 칸은 비운다")
    chk(all(h["anion"] == "P-O" for d in _L["rows"] for h in d["p_hosts"]
            if h["formula"] in ("Li3PO4", "CoP4O11")),
        "P-O / P-S 구분이 실제로 붙는다")

    # ── tm_fate (2026-09-17) ────────────────────────────────────────────────
    _h2 = "cathode,electrolyte,voltage_V,x_atomic_frac,is_minimum,reaction\n"
    _b2 = ("LiCoO2,m,4.5,0.5,1,0.5 LiCoO2 + 0.5 X -> 0.1 CoP4O11 + 0.4 CoS2\n"
           "LiCoO2,n,4.5,0.5,1,0.5 LiCoO2 + 0.5 X -> 0.5 CoS2\n"
           "LiCoO2,m,2.5,0.5,1,Li5.4P1S4.4Cl1.6 -> 0.5 P2S7\n")   # 자체분해 — 분모 0
    _f2, _p2 = _tf.mkstemp(suffix=".csv"); _os.close(_f2)
    Path(_p2).write_text(_h2 + _b2, encoding="utf-8")
    _T = tm_fate(_p2); _os.unlink(_p2)
    chk(_T["n_conditions"] == 2 and _T["self_decomposition_excluded"] == ["m@2.5V/LiCoO2"],
        "[음성] 좌변에 양극이 없는 행은 분모가 0 이라 세지 않고 이름으로 남긴다")
    _r = {r["electrolyte"]: r for r in _T["rows"]}
    chk(abs(_r["m"]["share"]["phosphate"] - 0.2) < 1e-9,
        "인산염 몫 = Co 0.1 / 좌변 Co 0.5 = 0.2 — **TM 개수**로 세지 P 개수로 세지 않는다")
    chk(abs(_r["m"]["share"]["sulfide"] - 0.8) < 1e-9,
        "[음성] CoP4O11 의 P4 를 Co 4 개로 오인하지 않는다 (이 시험이 2026-09-17 에 그 오산을 잡았다)")
    chk(_r["n"]["share"]["phosphate"] == 0.0 and _r["n"]["share"]["sulfide"] == 1.0,
        "[음성] 인산염이 없으면 0 이고 황화물이 전부다")
    chk(abs(_r["m"]["accounted"] - 1.0) < 1e-9, "TM 수지가 닫히면 accounted = 1")
    _f3, _p3 = _tf.mkstemp(suffix=".csv"); _os.close(_f3)
    Path(_p3).write_text(_h2 + "LiCoO2,q,4.5,0.5,1,0.5 LiCoO2 + 0.5 X -> 0.6 CoS2\n",
                         encoding="utf-8")
    _T3 = tm_fate(_p3); _os.unlink(_p3)
    chk(abs(_T3["rows"][0]["accounted"] - 1.2) < 1e-9,
        "[음성] 수지가 안 맞으면(우변 TM 이 더 많으면) accounted 로 **그대로 보고**한다 "
        "— 조용히 1 로 정규화해 숨기지 않는다")

    _f4, _p4 = _tf.mkstemp(suffix=".csv"); _os.close(_f4)
    Path(_p4).write_text(
        "cathode,electrolyte,voltage_V,x_atomic_frac,is_minimum,reaction\n"
        "C,modelc,4.5,0.5,1,0.5 LiCoO2 + 0.5 P1 -> 0.2 Li3PO4 + 0.3 Ni(PO3)2\n"
        "C,modelc,4.5,1.0,1,X -> 0.2 Li3PO4\n", encoding="utf-8")   # 끝점 — 빠진다
    _X = {"Li3PO4": +1.5035, "Ni(PO3)2": -1.7512}
    _P = p_flux(_p4, _X); _os.unlink(_p4)
    chk(len(_P["rows"]) == 1, "[음성] 끝점 행은 예측에서 빠진다")
    _r4 = _P["rows"][0]
    chk(abs(_r4["P_to_phosphate"] - 0.8) < 1e-9,
        "인산염으로 간 P = 0.2*1 + 0.3*2 = 0.8 (괄호 곱수가 걸린다)")
    chk(abs(_r4["predicted_dE_per_atom"] - (0.6 * 1.7512) / _r4["n_atoms"]) < 1e-6,
        "[음성] **음수 교환만** 이득으로 센다 — Li3PO4(+1.50)는 0 으로 기여한다")
    chk(_r4["covered_P_frac"] == 1.0, "교환값이 다 있으면 covered = 1")
    _f5, _p5 = _tf.mkstemp(suffix=".csv"); _os.close(_f5)
    Path(_p5).write_text(
        "cathode,electrolyte,voltage_V,x_atomic_frac,is_minimum,reaction\n"
        "C,modelc,4.5,0.5,1,0.5 LiCoO2 + 0.5 P1 -> 0.5 P2S7 + 0.3 Ni(PO3)2\n",
        encoding="utf-8")
    _P5 = p_flux(_p5, _X)
    _P6 = p_flux(_p5, {})          # ⚠ 지우기 전에 두 번 읽는다 (앞판은 지우고 또 읽었다)
    _os.unlink(_p5)
    chk(abs(_P5["rows"][0]["P_to_phosphate"] - 0.6) < 1e-9,
        "[음성] P2S7 은 인산염이 아니다 — P 흐름에 안 센다 (O 가 없다)")
    chk(_P6["rows"][0]["covered_P_frac"] == 0.0,
        "[음성] 교환값이 없으면 covered 0 으로 **보고**한다 (조용히 빼지 않는다)")

    _f6, _p6 = _tf.mkstemp(suffix=".csv"); _os.close(_f6)
    Path(_p6).write_text(
        "cathode,electrolyte,voltage_V,x_atomic_frac,is_minimum,reaction\n"
        "C,nd,4.5,0.5,1,X -> 0.08 NdCl3 + 0.2 Mn(PO3)2\n"
        "C,nd,2.5,0.5,1,X -> 0.1 NdPO4\n"
        "C,nd,3.5,0.5,1,X -> 0.1 Nd2(SO4)3\n"
        "C,plain,4.5,0.5,1,X -> 0.2 Mn(PO3)2\n", encoding="utf-8")
    _D = dopant_fate(_p6); _os.unlink(_p6)
    chk(len(_D["rows"]) == 3,
        "[음성] 도펀트가 없는 전해질 행은 이 물음의 대상이 아니라 빠진다")
    _ch = {r["voltage_V"]: r["channels"][0] for r in _D["rows"]}
    chk(_ch[4.5] == "chloride" and _ch[2.5] == "phosphate" and _ch[3.5] == "sulfate",
        "염화물·인산염·황산염을 가른다")
    chk(abs(_D["takes_P_fraction"] - 1/3) < 1e-4,   # 레코드는 4자리로 반올림된다
        "[음성] NdCl3·Nd2(SO4)3 를 인산염으로 세지 않는다 (takes_P = 1/3)")
    chk(not any(_dopant_free in g["formula"] for r in _D["rows"] for g in r["phases"]
                for _dopant_free in ("Mn(PO3)2",)),
        "[음성] Mn(PO3)2 는 Nd 가 없으므로 phases 에 **아예 안 들어간다** "
        "(앞판 시험은 Cl 든 화학식만 봐서 이걸 못 쟀다)")
    chk(all("Nd" in g["formula"] for r in _D["rows"] for g in r["phases"]),
        "[음성] phases 에 든 상은 전부 도펀트를 가진다")

    # ── dopant_gap_floor (2026-09-17) ─────────────────────────────────────
    import tempfile as _tf
    with _tf.TemporaryDirectory() as _d:
        _f = Path(_d) / "fate.json"; _g = Path(_d) / "gap.json"
        _f.write_text(json.dumps({"rows": [
            {"voltage_V": 2.5, "phases": [{"formula": "NdPO4", "channel": "phosphate"}]},
            {"voltage_V": 4.5, "phases": [{"formula": "NdCl3", "channel": "halide"},
                                          {"formula": "Nd(PO3)3", "channel": "phosphate"}]},
            {"voltage_V": 9.9, "phases": [{"formula": "NdCl3", "channel": "halide"},
                                          {"formula": "NdWhoKnows", "channel": "?"}]}]}),
            encoding="utf-8")
        _g.write_text(json.dumps({"matched": {
            "NdPO4": {"matched": {"x": 1}, "band_gap_MP_eV": 5.679},
            "NdCl3": {"matched": {"x": 1}, "band_gap_MP_eV": 4.300},
            "Nd(PO3)3": {"matched": {"x": 1}, "band_gap_MP_eV": 5.487},
            "P2O5": {"matched": None, "why": "공간군 못 찾음"}}}), encoding="utf-8")
        _r = dopant_gap_floor(str(_f), str(_g))["by_voltage"]
        chk(_r["2.5"]["min_gap_ref_eV"] == 5.679 and _r["2.5"]["min_gap_phase"] == "NdPO4",
            "[양성] 상이 하나면 그 갭이 최소다")
        chk(_r["4.5"]["min_gap_ref_eV"] == 4.3 and _r["4.5"]["min_gap_phase"] == "NdCl3",
            f'[양성] 여럿이면 **최소**를 고른다 (4.3 NdCl3, 5.487 아님) — {_r["4.5"]["min_gap_phase"]}')
        chk(_r["9.9"]["min_gap_ref_eV"] is None
            and _r["9.9"]["GAP_UNKNOWN_phases"] == ["NdWhoKnows"],
            "⛔음성: 갭 모르는 상이 하나라도 있으면 **최솟값을 내지 않는다** "
            "(모르는 상이 더 좁을 수 있다 — '아는 것 중 최소' 는 바닥이 아니다)")
        chk(_r["9.9"]["min_gap_phase"] is None,
            "⛔음성: 최솟값을 안 낼 때 병목상 이름도 안 낸다 (반쪽 답을 주지 않는다)")
        _full = dopant_gap_floor(str(_f), str(_g))
        chk(_full["GAP_REF_missing"] == ["NdWhoKnows"],
            "⛔음성: 참조에 없는 상을 **조용히 버리지 않고** 이름으로 보고한다")
        chk("CEI 전체" in _full["NOT_A_CLAIM_ABOUT"],
            "[양성] 기록 자체가 '이건 CEI 전체 절연성이 아니다' 를 달고 다닌다")
        # matched:null 인 상은 갭이 있는 척하면 안 된다
        _g2 = Path(_d) / "g2.json"
        _g2.write_text(json.dumps({"matched": {
            "NdPO4": {"matched": None, "band_gap_MP_eV": 5.679}}}), encoding="utf-8")
        _r2 = dopant_gap_floor(str(_f), str(_g2))["by_voltage"]
        chk(_r2["2.5"]["min_gap_ref_eV"] is None,
            "⛔음성: matched=null 이면 band_gap 필드가 남아 있어도 **안 쓴다** "
            "(공간군을 못 맞춘 값은 다른 상의 값이다)")

    # ── reproduce_check (2026-09-19) — 같은 조성을 다시 돌렸나 ──────────────
    with tempfile.TemporaryDirectory() as _d:
        _old = Path(_d) / "old.json"
        _base = {"results": {"LiCoO2": {"by_voltage": {
            "3.50": {"modelc": -0.62382, "nd_only": -0.60793},
            "4.50": {"modelc": -0.41000, "nd_only": -0.36000}}}}}
        _old.write_text(json.dumps(_base), encoding="utf-8")
        import copy as _cp

        _same = _cp.deepcopy(_base["results"])
        _r = reproduce_check(_same, str(_old))
        chk(_r["ok"] and _r["verdict"] == "REPRODUCED" and _r["n_compared"] == 4,
            f"[양성] 같은 값이면 REPRODUCED · 겹친 칸 4 (얻은 것 {_r['n_compared']})")

        _new = _cp.deepcopy(_base["results"])
        _new["LiCoO2"]["by_voltage"]["4.50"]["nd_only"] = -0.35000   # 0.01 차
        _r = reproduce_check(_new, str(_old))
        chk((not _r["ok"]) and _r["verdict"] == "HULL_MOVED"
            and _r["worst"]["electrolyte"] == "nd_only"
            and _r["worst"]["V"] == "4.50",
            "⛔음성: 문턱 넘는 차이를 HULL_MOVED 로 잡고 **어느 칸인지** 이름으로 댄다")

        _new = _cp.deepcopy(_base["results"])
        _new["LiCoO2"]["by_voltage"]["4.50"]["nd_only"] = -0.36000 + REPRO_TOL_DEFAULT
        chk(reproduce_check(_new, str(_old))["ok"],
            "[경계] 차이가 문턱과 정확히 같으면 통과시킨다 (≤ 이다)")

        _grid = {"LiCoO2": {"by_voltage": {"9.90": {"modelc": -0.6}}}}
        _r = reproduce_check(_grid, str(_old))
        chk((not _r["ok"]) and _r["verdict"] == "NO_OVERLAP" and _r["n_compared"] == 0,
            "⛔음성: 겹치는 칸이 0 이면 **통과가 아니라** NO_OVERLAP "
            "(0 칸 비교를 '차이 없음' 으로 읽지 않는다)")

        _miss = _cp.deepcopy(_base["results"])
        _miss["LiCoO2"]["by_voltage"]["4.50"]["nd_only"] = None
        _r = reproduce_check(_miss, str(_old))
        chk(_r["n_missing"] == 1 and _r["n_compared"] == 3,
            "⛔음성: 결측(None)을 **0 차이로 세지 않는다** — 따로 n_missing 으로 센다")

        _more = _cp.deepcopy(_base["results"])
        for _row in _more["LiCoO2"]["by_voltage"].values():
            _row["nd_li_002"] = -0.61
        _r = reproduce_check(_more, str(_old))
        chk(_r["only_new"] == ["nd_li_002"] and _r["ok"],
            "[양성] 새로 들어간 조성은 대조 대상이 아니라 only_new 로 이름만 센다")

        _bad = Path(_d) / "bad.json"
        _bad.write_text(json.dumps({"voltages_V": [2.5]}), encoding="utf-8")
        chk(reproduce_check({}, str(_bad))["verdict"] == "NO_RESULTS",
            "⛔음성: results 가 없는 파일을 **조용히 통과시키지 않는다**")
        chk(reproduce_check({}, str(Path(_d) / "nope.json"))["verdict"] == "READ_FAIL",
            "⛔음성: 못 읽는 경로도 ok=False (없는 것과 같다고 안 한다)")

    # ── li_ledger_slope (2026-09-19) — 전압 기울기를 방출 Li 로 설명하기 ──────
    _t, _r = _rxn_atoms_and_released(
        "0.6732 LiCoO2 + 0.3268 Li5.4P1S4.4Cl1.6 -> 1.405 Li + 0.6732 CoS2")
    chk(abs(_t - 6.7452) < 1e-3 and abs(_r - 1.405) < 1e-9,
        f"[양성] 좌변 원자수 6.745 · 방출 Li 1.405 (얻은 것 {_t:.4f} / {_r})")
    chk(_rxn_atoms_and_released("A -> B") == (None, None),
        "⛔음성: 계수 없는 반응식은 **못 읽은 것**으로 돌려준다 (0 원자로 세지 않는다)")
    chk(_rxn_atoms_and_released("전부 분해") == (None, None),
        "⛔음성: '->' 가 없으면 못 읽은 것이다")
    _t2, _r2 = _rxn_atoms_and_released("1 LiCoO2 -> 1 CoO2 + 0.5 Li2O")
    chk(_r2 == 0.0 and _t2 == 4.0,
        "[경계] 저장소로 빠진 Li 가 없으면 released = **0** 이다 (못 읽음이 아니다)")
    chk(_rxn_atoms_and_released("1 LiCoO2 -> Li + 1 CoO2")[1] == 1.0,
        "[경계] 계수 없는 맨 'Li' 는 1.0 이다")

    def _mk(slope_map, deg=None, rel=None):
        """전압 2 점짜리 최소 results — slope_map: {label: (v35, v45)}"""
        res = {"C": {"by_voltage": {}, "endpoint_degenerate": {}, "reactions": {}}}
        for i, V in enumerate(("3.50", "4.50")):
            res["C"]["by_voltage"][V] = {k: v[i] for k, v in slope_map.items()}
            res["C"]["endpoint_degenerate"][V] = dict((deg or {}).get(V, {}))
            res["C"]["reactions"][V] = {
                k: f"1 X -> {(rel or {}).get(k, (0.0, 0.0))[i]} Li + 1 Y"
                for k in slope_map}
        return res

    _res = _mk({"modelc": (-1.0, -1.5), "a": (-1.0, -1.4), "b": (-1.0, -1.6),
                "c": (-1.0, -1.45)},
               rel={"modelc": (1.0, 1.0), "a": (0.5, 0.5), "b": (1.5, 1.5),
                    "c": (0.75, 0.75)})
    _L = li_ledger_slope(_res)
    chk(abs(_L["by_electrolyte"]["a"]["slope_dDelta_dV"] - 0.1) < 1e-9,
        "[양성] dΔ/dV 를 두 전압에서 바로 잰다 (a: +0.1)")
    chk(_L["fit"]["n"] == 3 and _L["fit"]["r2"] is not None,
        f"[양성] 세 조성이면 회귀를 한다 (n={_L['fit']['n']})")

    # ⚠ 경계는 **n=2** 다. 앞판은 조성을 둘만 넣어 n=1 로 쟀고, 그래서 `>= 3` 을
    #   `>= 2` 로 깨도 빨개지지 않았다 — 시험이 헛것을 재고 있었다 (2026-09-19 실측).
    #   n=2 면 직선이 두 점을 정확히 지나 R²=1.0 이 나온다. 그게 제일 위험한 거짓 초록이다.
    _res = _mk({"modelc": (-1.0, -1.5), "a": (-1.0, -1.4), "b": (-1.0, -1.6)},
               rel={"modelc": (1.0, 1.0), "a": (0.5, 0.5), "b": (1.5, 1.5)})
    _L = li_ledger_slope(_res)
    chk(_L["fit"]["n"] == 2, f"[전제] 이 fixture 는 n=2 여야 한다 (얻은 것 {_L['fit']['n']})")
    chk(_L["fit"]["beta"] is None and _L["fit"]["r2"] is None
        and "못 쟀다" in _L["fit"]["note"],
        "⛔음성: 점이 둘뿐이면 R² 를 내지 않고 **'못 쟀다'** 고 말한다 "
        "(두 점을 지나는 R²=1.0 을 '맞았다' 로 읽지 않는다)")

    _res = _mk({"modelc": (-1.0, -1.5), "a": (-1.0, -1.4), "b": (-1.0, -1.6),
                "c": (-1.0, -1.45)},
               rel={k: (1.0, 1.0) for k in ("modelc", "a", "b", "c")})
    chk(li_ledger_slope(_res)["fit"]["beta"] is None,
        "⛔음성: 예측변수가 전부 같으면 회귀하지 않는다 (0 으로 나누지 않는다)")

    _res = _mk({"modelc": (-1.0, -1.5), "a": (-1.0, -1.4), "b": (-1.0, -1.6),
                "c": (-1.0, -1.45)},
               deg={"4.50": {"a": True}},
               rel={"modelc": (1.0, 1.0), "a": (0.5, 0.5), "b": (1.5, 1.5),
                    "c": (0.75, 0.75)})
    chk("a" not in li_ledger_slope(_res)["by_electrolyte"],
        "⛔음성: 창 한쪽이 끝점 퇴화면 그 조성의 기울기를 **내지 않는다** "
        "(자체분해 값으로 기울기를 재지 않는다)")

    _res = _mk({"modelc": (-1.0, -1.5), "a": (-1.0, -1.4), "b": (-1.0, -1.6),
                "c": (-1.0, -1.45)},
               deg={"4.50": {"modelc": True}},
               rel={"modelc": (1.0, 1.0), "a": (0.5, 0.5), "b": (1.5, 1.5),
                    "c": (0.75, 0.75)})
    chk(li_ledger_slope(_res)["by_electrolyte"] == {},
        "⛔음성: **기준 조성**이 퇴화한 칸도 뺀다 (기준이 망가지면 Δ 가 망가진다)")

    _res = _mk({"modelc": (-1.0, -1.5), "a": (-1.0, -1.4), "b": (-1.0, -1.6),
                "c": (-1.0, -1.45)},
               rel={"modelc": (1.0, 1.0), "a": (0.5, 0.5), "b": (1.5, 1.5),
                    "c": (0.75, 0.75)})
    _res["C"]["reactions"]["4.50"]["a"] = "망가진 문자열"
    _L = li_ledger_slope(_res)
    chk(_L["n_unreadable_reactions"] == 1,
        "⛔음성: 못 읽은 반응식을 **세어서 보고한다** (조용히 빼지 않는다)")

    # ── li_ledger_identity (2026-09-28) — 항등식: 할선 = −ρ · 계수 1 ────────────
    def _rx(R, n=5):
        """비-Li 반응물 원자 0.4·6 + 0.6·3 = 4.2 인 반응식 — ρ = R / 4.2."""
        return f"0.4 Li{n}P1S4Cl1 + 0.6 CoO2 -> {R} Li + 1 CoS2"
    chk(abs(li_ledger_rho(_rx(2.1)) - 0.5) < 1e-12,
        "[양성] ρ = 나간 Li / **비-Li** 반응물 원자 (2.1/4.2 = 0.5 — 모든 원자면 2.1/6.2)")
    chk(abs(li_ledger_rho("0.21 Li + 1 CoO2 -> 1 LiCoO2") + 0.07) < 1e-12,
        "[양성] 좌변의 맨 Li(저장고에서 들어온 것)는 **음수**로 센다 (−0.21/3)")
    chk(li_ledger_rho("Li6PS5Cl -> 6 Li + 1 SCl") is not None,
        "[경계] 계수 없는 좌변(자체분해 끝점)도 계수 1 로 읽는다")
    chk(li_ledger_rho("1 X?? -> 1 Li") is None and li_ledger_rho(None) is None,
        "⛔음성: 한 항이라도 못 읽으면 None — 0 으로 세지 않는다")

    def _mki(E, R):
        """칸 하나(양극 C · 조성 A) — E: {V: 에너지}, R: {V: 나간 Li} (ρ = R/4.2)."""
        return {"C": {"by_voltage": {V: {"A": e} for V, e in E.items()},
                      "reactions": {V: {"A": _rx(R[V])} for V in E}}}
    # ρ = 0.3 (3.5·4.0 V 같은 반응) → 4.2 V 에서 0.5 로 바뀜
    _R = {"3.50": 1.26, "4.00": 1.26, "4.50": 2.1}
    _E = {"3.50": -1.0, "4.00": -1.0 - 0.3 * 0.5, "4.50": -1.15 - 0.3 * 0.2 - 0.5 * 0.3}
    _I = li_ledger_identity(_mki(_E, _R))
    chk(_I["pass"] is True and _I["n_same_reaction"] == 1 and _I["n_changed_reaction"] == 1,
        "[양성] 항등식대로 만든 칸은 통과 (같은 반응 1 쌍 · 바뀐 반응 1 쌍은 괄호 안)")
    chk(_I["prefactor_same_median"] is not None and abs(_I["prefactor_same_median"] - 1.0) < 1e-9,
        "[양성] 같은 반응 쌍의 계수 = 1")
    _I = li_ledger_identity(_mki({**_E, "4.00": -1.0 - 2 * 0.3 * 0.5}, _R))
    chk(_I["pass"] is False and _I["violations"][0]["kind"] == "same_reaction",
        "[⛔음성] 계수가 2 면(09-19 β 를 물리로 읽으면) 같은 반응 쌍에서 잡는다")
    _I = li_ledger_identity(_mki({**_E, "4.00": -1.0 + 0.3 * 0.5}, _R))
    chk(_I["pass"] is False, "[⛔음성] 부호가 반대면 잡는다 (09-19 S4 가 예측한 방향)")
    _I = li_ledger_identity(_mki(_E, {**_R, "4.50": 0.42}))
    chk(_I["pass"] is False and _I["n_rho_decreasing"] == 1,
        "[⛔음성] ρ 가 전압을 따라 줄면 잡는다 (E_min(V) 는 오목해야 한다)")
    _I = li_ledger_identity(_mki({**_E, "4.50": -1.15 - 0.8 * 0.5}, _R))
    chk(_I["pass"] is False and _I["n_rho_decreasing"] == 0
        and [v["kind"] for v in _I["violations"]] == ["bracket"],
        "[⛔음성] 반응이 바뀐 쌍의 할선이 −ρ 괄호 밖이면 잡는다 (ρ 가 제대로 늘어도)")
    _I = li_ledger_identity(_mki(_E, {V: "?" for V in _R}))
    chk(_I["pass"] is None and _I["n_unreadable"] == 2 and _I["n_pairs"] == 0,
        "⛔음성: 반응식을 못 읽으면 통과가 아니라 **판정 없음**이다")
    _res = {"C": {"by_voltage": {"1.00": {"A": -0.5}, "1.50": {"A": -0.5 + 0.07 * 0.5}},
                  "reactions": {V: {"A": "0.21 Li + 1 CoO2 -> 1 LiCoO2"} for V in ("1.00", "1.50")}}}
    chk(li_ledger_identity(_res)["pass"] is True,
        "[양성] 저장고에서 Li 를 받는 반응은 ρ < 0 이라 기울기가 **양수**다")

    def _mkb(ns, deg=None):
        """반응이 창 안에서 안 바뀌는 조성들 — 모든 Li 가 나간다 (n = 전해질 Li 수)."""
        res = {"C": {"by_voltage": {}, "reactions": {}, "endpoint_degenerate": {}}}
        for V in ("3.50", "4.00", "4.50"):
            for lab, n in ns.items():
                res["C"]["by_voltage"].setdefault(V, {})[lab] = -1.0 - 0.4 * n / 4.2 * (float(V) - 3.5)
                res["C"]["reactions"].setdefault(V, {})[lab] = _rx(f"{0.4 * n:.6f}", n)
                res["C"]["endpoint_degenerate"].setdefault(V, {})[lab] = (deg or {}).get((V, lab), False)
        return res
    _ns = {"modelc": 5.0, "a": 4.5, "b": 5.5, "c": 4.0}
    _B = li_ledger_beta_decomposition(_mkb(_ns))
    chk(abs(_B["fits"]["non_li_sampled"]["beta"] - 1) < 1e-3 and abs(_B["fits"]["non_li_sampled"]["a"]) < 1e-6,
        "[양성] 반응이 창 안에서 안 바뀌면 비-Li 예측자의 β = 1 · 절편 0 (표본 오차가 없다)")
    chk(abs(_B["fits"]["all_atoms_sampled"]["beta"] - 1) > 0.5,
        "[양성] 같은 칸에서 분모만 '모든 원자' 로 바꾸면 β 가 1 에서 멀어진다 (09-19 β≈2 의 몸통)")
    _B = li_ledger_beta_decomposition(_mkb(_ns, deg={("4.50", "a"): True}))
    chk("a" not in _B["by_electrolyte"] and len(_B["by_electrolyte"]) == 2,
        "[⛔음성] 창 끝이 끝점 퇴화인 칸은 안 쓴다 (자체분해 값으로 기울기를 재지 않는다)")
    _B = li_ledger_beta_decomposition(_mkb(_ns, deg={("3.50", "b"): None}))
    chk("b" not in _B["by_electrolyte"],
        "[⛔음성] 끝점 판정이 None(모름)인 칸도 안 쓴다 — '아니다' 가 확인된 칸만")

    # ── p_capture (2026-09-21) — 양성 둘 · **음성 넷** ───────────────────────
    #   ⛔ 음성이 본체다. 이 모드는 게이트를 코드에 박는 것이 목적이라,
    #     "게이트가 실제로 잡는가" 를 안 재면 통과해도 아무것도 보증 못 한다.
    import shutil as _sh, tempfile as _tf
    _dir = Path(_tf.mkdtemp(prefix="pcap_"))
    def _rec(sp, formula, cat, cells):
        return json.dumps({"species": sp, "formula": formula, "cathode": cat,
                           "by_voltage": cells}, ensure_ascii=False)
    def _cell(rxn, x, endpoint=False):
        return {"dE_eV_per_atom": -1.0, "reaction": rxn, "mixing_x": x,
                "min_kink_at_endpoint": endpoint}
    #: 손계산 (Nd·P·Co 수지가 맞는 픽스처다 — 도구는 수지를 안 보지만 시험은 봐야 한다)
    #    도핑 좌변  Nd 0.2 · P 1.0 · Co 1.0
    #    도핑 산물  0.2 NdP5O14 → Nd 0.2 ✓ · P 1.0 ✓ · TM-인산염 0
    #    대조 산물  0.5 CoP4O11 → Co 0.5 (좌변 Co 1.0 의 절반)
    #  ⇒ P_taken = 1.0/1.0 = 1.0 · k = 1.0/0.2 = 5 · 보호율 = 1 − 0/0.5 = 1.0
    _d = "1 Li5.8Nd0.2P1S4.4Cl1.6 + 1 LiCoO2 -> 1 Li + 0.2 NdP5O14 + 1 CoS2"
    _c = "1 Li5.8P1S4.4Cl1.6 + 1 LiCoO2 -> 1 Li + 0.5 CoP4O11 + 0.5 CoS2"
    _p = _dir / "ok.jsonl"
    _p.write_text("\n".join([
        _rec("ndP020", "Li5.8Nd0.2P1S4.4Cl1.6", "LiCoO2", {"4.30": _cell(_d, 0.50)}),
        _rec("liMatch020", "Li5.8P1S4.4Cl1.6", "LiCoO2", {"4.30": _cell(_c, 0.52)}),
    ]) + "\n", encoding="utf-8")
    _o = p_capture(_p)
    _r = _o["rows"][0]
    chk(_o["n_cells"] == 1 and _r["gate_pass"] and abs(_r["x_Nd"] - 0.2) < 1e-9,
        f"[양성] 짝을 맞춰 한 칸을 만들고 x 를 **조성식에서** 읽는다 (x={_r['x_Nd']})")
    chk(abs(_r["protection_observed"] - 1.0) < 1e-6 and abs(_r["k_observed"] - 5.0) < 1e-6
        and abs(_r["P_taken_by_Nd"] - 1.0) < 1e-6,
        f"[양성] 보호율·k·P 몫이 손계산과 같다 ({_r['protection_observed']}, {_r['k_observed']})")
    #: ⛔ 2026-09-21 회귀 — x 를 라벨에서 int("020")/1000 으로 읽어 10 배 작게 넣었고
    #   오류 없이 그럴듯한 표가 나왔다. 조성식과 라벨이 어긋나면 **이름으로 남긴다**.
    _p2 = _dir / "labelmismatch.jsonl"
    _p2.write_text("\n".join([
        _rec("ndP020", "Li5.44Nd0.02P0.98S4.4Cl1.6", "LiCoO2", {"4.30": _cell(_d, 0.50)}),
        _rec("liMatch020", "Li5.8P1S4.4Cl1.6", "LiCoO2", {"4.30": _cell(_c, 0.52)}),
    ]) + "\n", encoding="utf-8")
    _o2 = p_capture(_p2)
    chk(any("라벨" in u for u in _o2["unpaired"]),
        "[⛔음성] 라벨 x 와 조성식 x 가 다르면 **보고한다** (10배 버그 회귀시험)")
    def _one(rxn_d, x_d, **kw):
        q = _dir / f"t{abs(hash((rxn_d, x_d, str(kw))))}.jsonl"
        q.write_text("\n".join([
            _rec("ndP020", "Li5.8Nd0.2P1S4.4Cl1.6", "LiCoO2",
                 {"4.30": _cell(rxn_d, x_d, kw.get("ep", False))}),
            _rec("liMatch020", "Li5.8P1S4.4Cl1.6", "LiCoO2", {"4.30": _cell(_c, 0.52)}),
        ]) + "\n", encoding="utf-8")
        return p_capture(q)["rows"][0]
    chk(not _one(_d, 0.70)["gate_pass"] and "dx=" in _one(_d, 0.70)["gate_fail_reason"],
        "[⛔음성] G1 — 혼합비가 0.05 넘게 벌어지면 탈락 (분모가 같은 양이 아니다)")
    _thio = "1 Li5.8Nd0.2P1S4.4Cl1.6 + 1 LiCoO2 -> 1 Li + 0.1 NdP5O14 + 0.1 P2S7 + 1 CoS2"
    chk("thiophosphate" in _one(_thio, 0.50)["gate_fail_reason"],
        "[⛔음성] G2 — 티오인산염 산물이 있으면 탈락 (보호가 아니라 다른 손해다)")
    chk(_one(_d, 0.50, ep=True)["gate_fail_reason"].startswith("endpoint"),
        "[⛔음성] G3 — 끝점은 탈락 (상대가 반응식에 안 들어갔다)")
    chk(all(not r["gate_pass"] or True for r in _o["rows"]) and
        p_capture(_dir / "labelmismatch.jsonl")["n_fail"] + _o2["n_pass"] == _o2["n_cells"],
        "[양성] 탈락 행도 세어 남긴다 (조용히 버리지 않는다)")
    _sh.rmtree(_dir, ignore_errors=True)

    # ── x = 0.02 화면 전환 판정 (2026-09-28) ─────────────────────────────────
    #   픽스처: 양극 A·B × 전압 2.50·4.50 = 4 칸, 기준 E = −1.0. Δ 는 손으로 정했다.
    #   Li 자리: Nd +0.004 · O +0.002 · 둘 다 +0.006 (정확히 더해짐) — 단 (A, 4.50) 은
    #   ndo_li_002 가 **끝점**이라 분해 칸에서 빠져야 한다 (n = 3).
    #   x=0.20: Nd +0.040 · O +0.020 · 둘 다 +0.060 (정확히 10 배 → 선형).
    #   P 자리: Nd −0.007 · 둘 다 −0.005 (O +0.002 와 더하면 잔차 0).
    def _xfix(both_li=0.006, both_020=0.060, nd_share=0.02):
        dv = {"modelc": 0.0, "nd_li_002": 0.004, "o_only_003": 0.002, "ndo_li_002": both_li,
              "lim_li_002": 0.001, "nd_p_002": -0.007, "nd_p_002_asused": -0.005,
              "lim_p_002": -0.002, "lim_p_002_asused": -0.001, "nd_only": 0.040,
              "o_only_03": 0.020, "modelc_nd": both_020, "lim_li_020": 0.030}
        rx_nd = (f"1 Li5.34Nd0.02P1S4.4Cl1.6 + 1 LiCoO2 -> 1 Li + {nd_share:g} NdP5O14 "
                 f"+ {(1 - 5 * nd_share) / 4:g} CoP4O11 + 1 CoS2")
        res = {}
        for cat in ("A", "B"):
            res[cat] = {"by_voltage": {}, "endpoint_degenerate": {}, "reactions": {}}
            for V in ("2.50", "4.50"):
                res[cat]["by_voltage"][V] = {k: -1.0 + d for k, d in dv.items()}
                res[cat]["endpoint_degenerate"][V] = {
                    k: (cat == "A" and V == "4.50" and k == "ndo_li_002") for k in dv}
                res[cat]["reactions"][V] = {"nd_li_002": rx_nd}
        return res
    _xo = x002_verdicts(_xfix())
    _li = _xo["sites"]["Li"]
    chk(_li["n_common_cells"] == 3 and abs(_li["G2_additivity"]["residual_mean"]) < 1e-9
        and _li["G2_additivity"]["pass"],
        f'[양성] x002 — 끝점 칸을 빼고(n={_li["n_common_cells"]}) 정확히 더해지면 잔차 0 · G2 통과')
    chk(_xo["sites"]["P"]["G2_additivity"]["pass"]
        and abs(_xo["sites"]["P"]["delta_mean_eV_per_atom"]["both"] + 0.005) < 1e-9,
        "[양성] x002 — P 자리도 같은 규칙 (Δ 둘 다 −0.005, 음수는 더 반응)")
    chk(_xo["G1_linearity"]["both"]["pass"] and _xo["G1_linearity"]["o"]["pass"],
        "[양성] x002 — 정확히 10 배면 G1 선형성 통과")
    _xn = x002_verdicts(_xfix(both_li=0.009))
    chk(_xn["sites"]["Li"]["G2_additivity"]["pass"] is False,
        f'[⛔음성] x002 — 잔차 {_xn["sites"]["Li"]["G2_additivity"]["residual_mean"]} 이 문턱 0.0010 을 넘으면 G2 탈락 '
        '(x=0.20 문턱 0.010 을 그대로 쓰면 이게 통과해 버린다)')
    chk(x002_verdicts(_xfix(both_020=0.030))["G1_linearity"]["both"]["pass"] is False,
        "[⛔음성] x002 — x=0.20 이 10 배에서 0.030 어긋나면 G1 탈락 (비선형 → 환산 금지)")
    _xg = x002_verdicts(_xfix(nd_share=0.03))
    chk(not _xg["G4_bound"]["pass"] and _xg["G4_bound"]["violations"][0]["label"] == "nd_li_002",
        "[⛔음성] x002 — Nd 인산염이 P 를 5x 보다 많이 가져가면(0.15 > 0.10) G4 위반 = 버그 신호")
    chk(x002_verdicts(_xfix())["G4_bound"]["pass"],
        "[양성] x002 — 딱 5x(0.10)는 상한 안이다 (경계에서 거짓 경보를 안 낸다)")
    chk(_xg["G4_bound"]["n_unexplained"] == len(_xg["G4_bound"]["violations"]) > 0
        and not any(v["explained_by_string_rounding"] for v in _xg["G4_bound"]["violations"]),
        "[⛔음성] x002 G4 진단 — Nd 수지가 50 % 어긋난 문자열(0.03 vs 0.02)은 '반올림' 으로 설명하지 않는다")
    _xr = _xfix()
    for _V in ("2.50", "4.50"):
        for _c in ("A", "B"):
            _xr[_c]["reactions"][_V]["nd_li_002"] = (
                "0.4206 Li5.34Nd0.02P1S4.4Cl1.6 + 0.5794 LiCoO2 -> 2.8 Li + 0.008413 NdP5O14 "
                "+ 0.09464 CoP4O11 + 0.4848 CoS2")
    _gr = x002_verdicts(_xr)["G4_bound"]
    chk(_gr["pass"] is False and _gr["n_unexplained"] == 0
        and all(v["explained_by_string_rounding"] for v in _gr["violations"]),
        "[양성] x002 G4 진단 — 유효숫자 4 자리 반올림으로 포화 칸이 1e-4 넘으면 '설명됨' · pass 는 그대로 False "
        "(사전등록 문구를 사후에 안 고친다)")
    _xm = _xfix()
    for _c in _xm.values():
        for _row in _c["by_voltage"].values():
            _row.pop("o_only_003")
    _xmv = x002_verdicts(_xm)
    chk(_xmv["missing_labels"] == ["o_only_003"] and "sites" not in _xmv,
        "[⛔음성] x002 — 조성이 빠지면 판정하지 않는다 (0 으로 채워 통과시키지 않는다)")
    _sh3 = x002_p_share("1 Li5.34Nd0.02P1S4.4Cl1.6 + 1 LiCoO2 -> 0.005 LiNd(PO3)4 "
                        "+ 0.2 CoP4O11 + 0.1 Li3PS4 + 0.1 PCl5")
    chk(abs(_sh3["dopant_phosphate"] - 0.02) < 1e-9 and abs(_sh3["tm_phosphate"] - 0.8) < 1e-9
        and abs(_sh3["thiophosphate"] - 0.1) < 1e-9 and abs(_sh3["other"] - 0.1) < 1e-9
        and abs(_sh3["sum"] - 1.02) < 1e-9,
        "[양성] x002_p_share — LiNd(PO3)4 는 도펀트 인산염 · CoP4O11 TM · Li3PS4 티오 · PCl5 기타 "
        "(합이 1 이 아니면 그대로 보인다: 1.02)")
    chk(not _x002_rhs_has("1 Li5.4P1S4.4Cl1.6 -> 0.5 Li2SO4 + S", "Li2S"),
        "[⛔음성] _x002_rhs_has — Li2SO4 안의 'Li2S' 를 산물 Li2S 로 읽지 않는다 (항 단위)")
    _esw = {"ndo_li_002": {"composition": "x", "oxidation_limit_V": 1.92,
                           "oxidation_onset_rxn": "X -> 0.002 Nd10S19 + 0.16 Li",
                           "neutral_rxn": "X -> 0.01 Nd2S3 + 0.37 Li2S + Li3PS4",
                           "profile": [{"V_vs_Li": 1.5, "evolution_Li": 2.0},
                                       {"V_vs_Li": 1.717, "evolution_Li": 0.0}]},
            "nd_li_002": {"composition": "x", "oxidation_limit_V": 1.92,
                          "oxidation_onset_rxn": "X -> 0.3 LiS4 + 0.7 Li",
                          "neutral_rxn": "X -> 0.01 Nd2S3 + 0.37 Li2S",
                          "profile": []},
            "nd_p_002": {"composition": "x", "oxidation_limit_V": 2.14,
                         "oxidation_onset_rxn": "X -> 0.1 LiS4 + 0.7 Li",
                         "neutral_rxn": "X -> 0.02 NdPS4 + Li3PS4", "profile": []}}
    _g3 = x002_verdicts(_xfix(), esw=_esw)["G3_esw"]["predictions"]
    chk(_g3["ndo_li_002"]["pass"] is True and _g3["ndo_li_002"]["reduction_pass"] is True,
        "[양성] x002 G3 — 1.92 V + 첫 방출에 Nd10S19 + 환원 교환 0 경계 1.717 → 맞음")
    chk(_g3["nd_li_002"]["pass"] is False,
        "[⛔음성] x002 G3 — 전압이 1.92 여도 첫 방출 산물에 Nd10S19 가 없으면 '맞음' 이 아니다")
    chk(_g3["nd_p_002"]["pass"] is None and _g3["nd_p_002"]["premise_holds"] is False,
        "[⛔음성] x002 G3 — 중성 조합에 Nd2S3+Li2S 가 없으면 '틀림' 이 아니라 '전제 불성립'(None)")
    chk(_g3["o_only_003"]["pass"] is None and _g3["o_only_003"]["measured_V"] is None,
        "[⛔음성] x002 G3 — ESW 자료가 없는 조성은 통과로 세지 않는다")

    # ── x010 (2026-09-28) — 0.02–0.20 사이 곡률(꺾임) · 항등식 무결성 ──────────────
    _xx = {"nd_li_002": ("Li", .02), "nd_li_010": ("Li", .10), "nd_only": ("Li", .20),
           "nd_p_002": ("P", .02), "nd_p_010": ("P", .10), "nd_p_020": ("P", .20)}
    _km = {"Li": (0.2, -0.3), "P": (-0.3, 0.3)}   # (Δ(3.5 V)/x , Δρ/x)

    def _mk10(off=None, drop=None, break_id=None, cats=("C",)):
        """합성 결과 — **항등식을 지키고** Δ 가 x 에 선형. off: {(양극, 조성): Δ 오프셋}."""
        out = {}
        for cat in cats:
            cd = out[cat] = {"by_voltage": {}, "reactions": {}, "endpoint_degenerate": {}}
            for lab in ("modelc", *_xx):
                site, x = _xx.get(lab, ("Li", 0.0))
                k, m = _km[site]
                rho = 0.5 + m * x
                e0 = -1.0 + k * x + (off or {}).get((cat, lab), 0.0)
                for V in ("3.50", "4.00", "4.50"):
                    e = e0 - rho * (float(V) - 3.5) * (2.0 if lab == break_id and V == "4.50" else 1.0)
                    if lab != drop:
                        cd["by_voltage"].setdefault(V, {})[lab] = e
                    cd["reactions"].setdefault(V, {})[lab] = _rx(f"{rho * 4.2:.6f}")
                    cd["endpoint_degenerate"].setdefault(V, {})[lab] = False
        return out

    _v10 = x010_verdicts(_mk10())
    chk(_v10["GI_identity"]["pass"] is True
        and all(g["pass"] is True for g in _v10["GC_curvature"].values()),
        "[양성] x010 — 항등식을 지키고 Δ 가 x 에 선형이면 GI · GC 둘 다 통과")
    _v10 = x010_verdicts(_mk10(off={("C", "nd_p_010"): -0.02}))
    chk(_v10["GC_curvature"]["P"]["pass"] is False and _v10["GC_curvature"]["Li"]["pass"] is True
        and _v10["GI_identity"]["pass"] is True,
        "[⛔음성] x010 GC — 가운데 점이 직선에서 0.02 벗어나면 그 자리만 불통과 (항등식과 무관)")
    _v10 = x010_verdicts(_mk10(off={("C", "nd_li_010"): 0.006}))
    chk(_v10["GC_curvature"]["Li"]["pass"] is False,
        "[⛔음성] x010 GC — 문턱 0.005 를 조금(0.006) 넘어도 불통과 (문턱을 실제로 쓴다)")
    _v10 = x010_verdicts(_mk10(off={("C", "nd_li_010"): 0.004}))
    chk(_v10["GC_curvature"]["Li"]["pass"] is True,
        "[경계] x010 GC — 문턱 안(0.004)은 통과")
    _v10 = x010_verdicts(_mk10(off={("C1", "nd_li_010"): 0.02, ("C2", "nd_li_010"): -0.02},
                               cats=("C1", "C2")))
    chk(_v10["GC_curvature"]["Li"]["pass"] is True
        and _v10["GC_curvature"]["Li"]["info_n_cells_over_tol"] == 6
        and {(r["cathode"], r["residual"]) for r in _v10["GC_curvature"]["Li"]["info_cells_over_tol"]}
        == {("C1", 0.02), ("C2", -0.02)},
        "[⛔음성] x010 GC — 칸끼리 상쇄된 꺾임은 평균으로 통과해도 **칸별 수·목록으로 드러난다** (6 칸 · C1 +0.02 · C2 −0.02)")
    _v10 = x010_verdicts(_mk10(), repro={"verdict": "REPRODUCED", "max_abs_delta": 0.0, "n_compared": 3,
                                         "tol_eV_per_atom": 0.002})
    chk(_v10["G0_reproduce"]["tol"] == 0.002,
        "[양성] x010 G0 — 재현 허용폭을 reproduce_check 의 실제 키(tol_eV_per_atom)에서 읽는다 (09-28 첫 실행은 None 으로 찍혔다)")
    _v10 = x010_verdicts(_mk10(break_id="nd_li_010"))
    chk(_v10["GI_identity"]["pass"] is False and _v10["GC_curvature"]["Li"]["pass"] is None
        and _v10["GC_curvature"]["Li"].get("delta_mean") is not None,
        "[⛔음성] x010 GI — 항등식이 깨지면 GC 를 **판정하지 않는다** (값은 적는다)")
    _v10 = x010_verdicts(_mk10(drop="nd_p_010"))
    chk(_v10["missing_labels"] == ["nd_p_010"] and "GC_curvature" not in _v10,
        "[⛔음성] x010 — 조성이 빠지면 판정하지 않는다 (통과로 세지 않는다)")

    # ── GA (2026-09-29) — Li 맞춤 축 가산성 · 대조 짝 검사 ──────────────────────────
    _GF = {"modelc": "Li5.4P1S4.4Cl1.6",
           "nd_li_002": "Li5.34Nd0.02P1S4.4Cl1.6", "o_only_003": "Li5.4P1S4.37Cl1.6O0.03",
           "ndo_li_002": "Li5.34Nd0.02P1S4.37Cl1.6O0.03", "lim_li_002": "Li5.34P1S4.4Cl1.6",
           "lim_li_002_o": "Li5.34P1S4.37Cl1.6O0.03",
           "nd_p_002": "Li5.44Nd0.02P0.98S4.4Cl1.6", "nd_p_002_asused": "Li5.44Nd0.02P0.98S4.37Cl1.6O0.03",
           "lim_p_002": "Li5.44P0.98S4.4Cl1.6", "lim_p_002_asused": "Li5.44P0.98S4.37Cl1.6O0.03"}

    def _mkga(off=None, drop=None, formula=None, deg=None, cats=("C",)):
        """합성 결과 — 효과가 **더해지는** 계 (Li 수 · Nd · O · P 결손 항의 합). off: {(양극, 조성): 오프셋}."""
        fm = {**_GF, **(formula or {})}
        out = {}
        for cat in cats:
            cd = out[cat] = {"by_voltage": {}, "reactions": {}, "endpoint_degenerate": {}}
            for lab, f in fm.items():
                c = parse_formula(f)
                for V in ("3.50", "4.00", "4.50"):
                    dv = float(V) - 3.5
                    e = (-1.0 + (c.get("Li", 0) - 5.4) * (0.3 + 0.2 * dv)
                         + (0.004 - 0.002 * dv if c.get("Nd", 0) else 0.0)
                         + (0.002 if c.get("O", 0) else 0.0) + (1.0 - c.get("P", 1.0)) * 0.1
                         + (off or {}).get((cat, lab), 0.0))
                    if lab != drop:
                        cd["by_voltage"].setdefault(V, {})[lab] = e
                    cd["reactions"].setdefault(V, {})[lab] = f"0.4 {f} + 0.6 LiCoO2 -> 1 Li + 1 CoS2"
                    cd["endpoint_degenerate"].setdefault(V, {})[lab] = bool((deg or {}).get(lab, False))
        return out

    _vga = ga_verdicts(_mkga())
    chk(all(g["pass"] is True and abs(g["residual"]) < 1e-12 for g in _vga["GA_additivity"].values())
        and all(pr["ok"] for pr in _vga["design_pairs"].values()),
        "[양성] GA — 효과가 더해지는 계면 두 자리 다 통과 · 대조 짝 검사도 통과")
    _vga = ga_verdicts(_mkga(off={("C", "lim_li_002_o"): 0.002}))
    _gg = _vga["GA_additivity"]
    chk(_gg["Li"]["pass"] is False and abs(_gg["Li"]["info_R2_same_cells"]) < 1e-12 and _gg["P"]["pass"] is True,
        "[⛔음성] GA — Li 를 맞춘 축에서만 보이는 상호작용(대조에 +0.002)은 G2(R2 = 0)로 안 보이고 GA 가 잡는다")
    _vga = ga_verdicts(_mkga(off={("C", "ndo_li_002"): 0.0011}))
    chk(_vga["GA_additivity"]["Li"]["pass"] is False,
        "[⛔음성] GA — 문턱 0.0010 을 조금(0.0011) 넘어도 불통과 (문턱을 실제로 쓴다)")
    _vga = ga_verdicts(_mkga(off={("C", "ndo_li_002"): 0.0009}))
    chk(_vga["GA_additivity"]["Li"]["pass"] is True, "[경계] GA — 문턱 안(0.0009)은 통과")
    _vga = ga_verdicts(_mkga(off={("C1", "ndo_li_002"): 0.003, ("C2", "ndo_li_002"): -0.003},
                             cats=("C1", "C2")))
    chk(_vga["GA_additivity"]["Li"]["pass"] is True
        and _vga["GA_additivity"]["Li"]["info_n_cells_over_tol"] == 6,
        "[⛔음성] GA — 칸끼리 상쇄된 상호작용은 평균으로 통과해도 칸별 초과 수(6)로 드러난다")
    _vga = ga_verdicts(_mkga(formula={"lim_li_002_o": "Li5.34P1S4.4Cl1.6"}))
    chk(_vga["design_pairs"]["Li"]["ok"] is False and _vga["GA_additivity"]["Li"]["pass"] is None
        and _vga["GA_additivity"]["P"]["pass"] is True,
        "[⛔음성] GA 짝 검사 — O 가 빠진 대조를 lim_both 로 이으면 그 자리는 판정하지 않는다")
    _vga = ga_verdicts(_mkga(formula={"lim_p_002": "Li5.44Nd0.02P0.98S4.4Cl1.6"}))
    chk(_vga["design_pairs"]["P"]["ok"] is False
        and any("Nd 가 있다" in x for x in _vga["design_pairs"]["P"]["problems"]),
        "[⛔음성] GA 짝 검사 — 대조에 Nd 가 섞이면 잡는다")
    _vga = ga_verdicts(_mkga(formula={"lim_li_002": "Li5.4P1S4.4Cl1.6"}))
    chk(_vga["design_pairs"]["Li"]["ok"] is False
        and any("Li 가 다르다" in x for x in _vga["design_pairs"]["Li"]["problems"]),
        "[⛔음성] GA 짝 검사 — Li 를 안 맞춘 대조(Li 5.4)를 잡는다")
    _vga = ga_verdicts(_mkga(formula={"ndo_li_002": "Li5.34Nd0.02P1S4.4Cl1.6",
                                      "lim_li_002_o": "Li5.34P1S4.4Cl1.6"}))
    chk(_vga["design_pairs"]["Li"]["ok"] is False
        and any("ndo_li_002) 에 O 가 없다" in x for x in _vga["design_pairs"]["Li"]["problems"]),
        "[⛔음성] GA 짝 검사 — 'both' 와 그 대조가 **둘 다** O 가 없으면(짝끼리는 맞아도) O 효과를 못 잰다 → 잡는다")
    _vga = ga_verdicts(_mkga(drop="lim_li_002_o"))
    chk(_vga["missing_labels"] == ["lim_li_002_o"] and "GA_additivity" not in _vga,
        "[⛔음성] GA — 새 대조가 빠지면 판정하지 않는다 (통과로 세지 않는다)")
    _vga = ga_verdicts(_mkga(deg={"lim_li_002_o": True}))
    chk(_vga["GA_additivity"]["Li"]["pass"] is None and _vga["GA_additivity"]["Li"]["n_cells"] == 0,
        "[⛔음성] GA — 유효 칸이 0 이면 판정 없음 (0 칸을 통과로 읽지 않는다)")
    _vga = ga_verdicts(_mkga(), repro={"verdict": "REPRODUCED", "max_abs_delta": 0.0, "n_compared": 9,
                                       "tol_eV_per_atom": 0.002})
    chk(_vga["G0_reproduce"]["tol"] == 0.002 and _vga["tol"] == 0.0010,
        "[양성] GA — G0 허용폭은 reproduce_check 에서 읽고 · GA 문턱은 x002 G2 문턱 0.0010 이다")
    _selftest_bundle2(chk)
    _selftest_fetch3c(chk)

    print("selftest PASS" if ok else "selftest FAIL")
    return 0 if ok else 1


def _toy_lpscl_entries(nostruct=(), drop=(), extra=None):
    """selftest 용 가상 Li–P–S–Cl 상도 (MP 아님 · 값은 지어낸 것) — ComputedStructureEntry (입방 격자 · 원자 부피 고정).
    nostruct 에 든 화학식은 구조 없는 ComputedEntry 로 · drop 은 뺀다 · extra = {화학식: (생성에너지 eV/atom, 원자 부피)}."""
    import itertools
    import warnings
    from pymatgen.core import Composition, Structure, Lattice
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        try:
            from pymatgen.core.entries import ComputedEntry, ComputedStructureEntry
        except ImportError:
            from pymatgen.entries.computed_entries import ComputedEntry, ComputedStructureEntry
    T = {"Li": (0.0, 20.3), "P": (0.0, 20.0), "S": (0.0, 26.0), "Cl": (0.0, 35.0), "Li2S": (-1.40, 15.8), "LiCl": (-1.80, 17.0),
         "Li3P": (-0.60, 15.0), "Li3PS4": (-1.10, 22.0), "LiP": (-0.45, 18.0),
         "Li6PS5Cl": ((8 * -1.10 + 3 * -1.40 + 2 * -1.80) / 13 + 0.010, 18.4)}       # 아지로다이트는 hull 위 10 meV/atom
    T.update(extra or {})
    E0 = {"Li": -1.9, "P": -5.4, "S": -4.1, "Cl": -1.8, "Na": -1.3, "Br": -1.6}
    out = []
    for f, (ef, vpa) in T.items():
        if f in drop:
            continue
        c = Composition(f)
        e = ef * c.num_atoms + sum(E0[el.symbol] * n for el, n in c.items())
        if f in nostruct:
            out.append(ComputedEntry(c, e, entry_id=f"toy-{f}"))
            continue
        sp = [el.symbol for el, n in c.items() for _ in range(int(round(n)))]
        m = 1
        while m ** 3 < len(sp):
            m += 1
        pts = [((i + .5) / m, (j + .5) / m, (k + .5) / m) for i, j, k in itertools.product(range(m), repeat=3)][:len(sp)]
        st = Structure(Lattice.cubic((vpa * len(sp)) ** (1 / 3)), sp, pts)
        out.append(ComputedStructureEntry(st, e, entry_id=f"toy-{f}", data={"material_id": f"toy-{f}"}))
    return out


def _selftest_bundle2(chk):
    """묶음 2 (2026-11-10) — --record_volumes · G3b 대조기 (closed_repro_compare) · 계수 사전 · 원자 보존 (양성 · 음성).
    ⛔ pymatgen 이 없으면 **안 돈 것** 이다 — 통과로 세지 않는다 (카드가 Composition 기반 대조를 요구한다)."""
    import copy
    import subprocess as _sp
    import tempfile
    try:
        from pymatgen.core import Composition
        from pymatgen.analysis.phase_diagram import PhaseDiagram
    except ImportError:
        chk(False, "[전제] 묶음 2 시험은 pymatgen 이 있어야 돈다 — 안 돈 것은 통과가 아니다 (gabia uma env 에서 다시)")
        return
    # ── 계수 사전 · 원자 보존 (pymatgen Composition) ────────────────────────────────────────
    H = "0.1111 Li6PS5Cl + 0.8889 Li -> 0.1111 Li3P + 0.5556 Li2S + 0.1111 LiCl"       # 묶음 1 호스트 × Li 최소 kink 꼴
    NA = "NaLi11P2(S5Cl)2 + 17 Li -> 2 Li3P + 10 Li2S + 2 LiCl + Na"                    # 괄호 화학식 — S10 Cl2 로 펴야 맞는다
    chk(rxn_balance_pm(H)[0] and rxn_balance_pm(NA)[0],
        "[양성] 원자 보존: 4 유효숫자 기록 반응식 · 괄호 화학식 NaLi11P2(S5Cl)2 를 Composition 으로 편 반응식 둘 다 맞다")
    chk(not rxn_balance_pm(NA.replace("17 Li", "16 Li"))[0] and not rxn_balance_pm(H.replace("0.5556 Li2S", "0.5656 Li2S"))[0]
        and rxn_balance_pm("A + -> B")[0] is False,
        "[⛔음성] 원자 보존: Li 하나 · 계수 1 % 를 틀리면 잡는다 · 못 읽는 반응식은 거짓 (통과 아님)")
    L1, R1 = rxn_atoms_pm("NaLi11P2(S5Cl)2 + 0.5 Li0.5Ni1O2 -> Na + Li")
    L2, R2 = rxn_atoms_pm("Li11NaP2S10Cl2 + 0.5 Li0.5NiO2 -> Na + Li")
    chk(L1 == L2 and R1 == R2 and len(L1) == 2,
        "[양성] 계수 사전 열쇠 = Composition 원자 분율 — 'NaLi11P2(S5Cl)2' ≡ 'Li11NaP2S10Cl2' · 'Li0.5Ni1O2' ≡ 'Li0.5NiO2' (문자열이 달라도 같다)")
    # ── G3b 대조기 ──────────────────────────────────────────────────────────────────────────
    REF = [{"species": "HOST", "formula": "Li6PS5Cl", "cathode": "Li", "cathode_formula": "Li", "mode": "closed_0V",
            "dE_eV_per_atom": -0.54149, "reaction": H, "mixing_x": 0.619048},
           {"species": "NaI", "formula": "NaLi11P2S10Cl2", "cathode": "Li", "cathode_formula": "Li", "mode": "closed_0V",
            "dE_eV_per_atom": -0.5, "reaction": NA, "mixing_x": 0.3},
           {"species": "HOST", "formula": "Li6PS5Cl", "cathode": "LNO_half", "cathode_formula": "Li0.5NiO2", "mode": "closed_0V",
            "dE_eV_per_atom": -0.6, "reaction": "0.9 Li0.5Ni1O2 + 0.1 Li6PS5Cl -> 0.45 LiNiO2 + 0.1 Li6PS5Cl",   # 꼴만 (계수 사전 비교용)
            "mixing_x": 0.4},
           {"species": "HOST", "formula": "Li6PS5Cl", "cathode": "LCO_half", "cathode_formula": "Li0.5CoO2", "mode": "closed_0V",
            "dE_eV_per_atom": -0.7, "reaction": "a -> b", "mixing_x": 0.5}]

    def cmp_(mut=None, **kw):
        new = copy.deepcopy(REF)
        if mut:
            mut(new)
        return closed_repro_compare(new, REF, **kw)
    r0 = cmp_()
    chk(r0["ok"] and r0["n_keys"] == 3 and r0["n_pass"] == 3,
        f"[양성] G3b: 같은 원자료 → 통과 (상대 라벨 LNO_half · LNO_full · Li 만 — LCO_half 는 안 본다 · 쌍 {r0['n_pass']}/{r0['n_keys']})")
    r1 = cmp_(lambda n: n[1].update(reaction=NA.replace("NaLi11P2(S5Cl)2", "Li11NaP2S10Cl2")))
    chk(r1["ok"] and r1["n_string_equal"] == 2,
        "[양성] G3b: 괄호를 편 같은 화학식 (문자열은 다름) 은 같은 반응식 — 계수 사전 (Composition) 으로 비교한다")
    neg = {"산물 하나 바꿈 (Li3P → LiP)": cmp_(lambda n: n[0].update(reaction=H.replace("Li3P", "LiP"))),
           "x* + 2e-6": cmp_(lambda n: n[0].update(mixing_x=0.619048 + 2e-6)),
           "dE + 2e-5": cmp_(lambda n: n[0].update(dE_eV_per_atom=-0.54149 + 2e-5)),
           "계수 1 %": cmp_(lambda n: n[0].update(reaction=H.replace("0.5556 Li2S", "0.5612 Li2S"))),
           "새 행 빠짐": cmp_(lambda n: n.pop(1)),
           "새 행 중복": cmp_(lambda n: n.append(dict(n[0]))),
           "새 행 오류": cmp_(lambda n: n[0].update(error="X")),
           "formula 다름": cmp_(lambda n: n[1].update(formula="NaLi11P2S10Cl3")),
           "x 없음": cmp_(lambda n: n[0].update(mixing_x=None)),
           "반응식 못 읽음": cmp_(lambda n: n[0].update(reaction="0.1 li6ps5cl -> x"))}
    bad = [k for k, v in neg.items() if v["ok"] or v["n_fail"] < 1]
    chk(not bad, f"[⛔음성] G3b: 산물 바꿈 · x 2e-6 · dE 2e-5 · 계수 1 % · 행 빠짐 · 중복 · 오류 · formula · x 없음 · 못 읽음 → 불통과 ({bad})")
    edge = [cmp_(lambda n: n[0].update(mixing_x=0.619048 + 9e-7))["ok"], cmp_(lambda n: n[0].update(dE_eV_per_atom=-0.54149 + 9e-6))["ok"]]
    chk(all(edge), f"[경계] G3b: x 9e-7 · dE 9e-6 차는 허용 안 (카드 1e-6 · 1e-5) — {edge}")
    chk(closed_repro_compare(REF, REF, expected=[("HOST", "Li"), ("ZrO2", "Li")])["ok"] is False,
        "[⛔음성] G3b: 기대 쌍 (expected) 이 두 쪽 다에 없으면 불통과 (빠진 설계를 통과로 세지 않는다)")
    # ── 부피 기록 (가상 상도 · ComputedStructureEntry) ──────────────────────────────────────
    ents = _toy_lpscl_entries()
    pd = PhaseDiagram(ents)
    host, li = Composition("Li6PS5Cl"), Composition("Li")
    e, rxn, x = min_rxn_closed(host, li, pd)
    vr = closed_volume_record(pd, host, li, rxn, f1="Li6PS5Cl", f2="Li")
    mix = (8 * 22.0 + 3 * 15.8 + 2 * 17.0) / 13
    c1 = (vr.get("reactants") or {}).get("c1") or {}
    chk(rxn == H and vr["ok"] and set(vr["products"]) >= {"Li3P", "Li2S", "LiCl", "LiP", "Li3PS4"}
        and abs(vr["products"]["Li2S"]["volume_per_atom_A3"] - 15.8) < 1e-9 and vr["products"]["Li2S"]["nsites"] == 3
        and vr["products"]["Li2S"]["material_id"] == "toy-Li2S" and c1.get("basis") == "hull_mixture"
        and abs(c1.get("mixture_volume_per_atom_A3", 0) - mix) < 1e-9
        and sorted(p["phase"] for p in c1.get("decomposition", [])) == ["Li2S", "Li3PS4", "LiCl"]
        and vr["reactants"]["c2"]["basis"] == "stable_entry"
        and abs(vr["argyrodite_Li6PS5Cl"]["volume_per_atom_A3"] - 18.4) < 1e-9
        and abs(vr["argyrodite_Li6PS5Cl"]["e_above_hull_eV_per_atom"] - 0.010) < 1e-6,
        "[양성] --record_volumes: 모든 kink 산물 (Li3P · LiP · Li3PS4 …) 의 같은 hull 안정 엔트리 부피 · 반응물 hull 분해 "
        "(호스트 = Li3PS4 + Li2S + LiCl 혼합 · Li = 안정 엔트리) · 아지로다이트 엔트리 (hull 위 10 meV)")
    pd2 = PhaseDiagram(_toy_lpscl_entries(extra={"Li12P2S10Cl2": ((8 * -1.10 + 3 * -1.40 + 2 * -1.80) / 13 + 0.030, 19.9)}))
    va = closed_volume_record(pd2, host, li, min_rxn_closed(host, li, pd2)[1])
    chk(va["ok"] and va["argyrodite_Li6PS5Cl"]["n_candidates"] == 2 and abs(va["argyrodite_Li6PS5Cl"]["volume_per_atom_A3"] - 18.4) < 1e-9,
        "[양성] 아지로다이트 엔트리: reduced formula Li6PS5Cl 인 엔트리 둘 (hull 위 10 · 30 meV) 중 **에너지 최저** (원자 부피 18.4 — 19.9 가 아니다)")
    vb = closed_volume_record(PhaseDiagram(_toy_lpscl_entries(nostruct=("LiCl",))), host, li, rxn)
    vc = closed_volume_record(pd, host, li, rxn.replace("0.1111 LiCl", "0.2 LiCl"))
    vd = closed_volume_record(PhaseDiagram(_toy_lpscl_entries(drop=("Li6PS5Cl",))), host, li, rxn)
    chk(vb["ok"] is False and "products" not in vb and any("LiCl" in w and "구조가 없다" in w for w in vb["refused"])
        and vc["ok"] is False and any("kink 목록" in w for w in vc["refused"])
        and vd["ok"] is False and any("Li6PS5Cl" in w for w in vd["refused"]),
        "[⛔음성] --record_volumes: 구조 없는 엔트리 (LiCl) · kink 목록에 없는 최소 kink · 아지로다이트 없음 → 기록 거부 (부피 숫자 없음 · 추측 안 함)")
    # 2026-11-11 (카드 개정 2): Cl 없는 hull (Cl 을 F · Br 로 다 바꾼 설계) — 원자 부피 판만 '해당 없음' · 주 판 기록은 그대로
    pdn = PhaseDiagram(_toy_lpscl_entries(drop=("Cl", "LiCl", "Li6PS5Cl")))
    c1n = Composition("Li3PS4")
    rxn_n = min_rxn_closed(c1n, li, pdn)[1]
    vn = closed_volume_record(pdn, c1n, li, rxn_n, f1="Li3PS4", f2="Li")
    na_n = vn.get("argyrodite_not_applicable") or ""
    chk(vn.get("ok") is True and vn.get("argyrodite_Li6PS5Cl") is None and "Cl" in na_n and "해당 없음" in na_n
        and set(vn.get("products") or {}) >= {"Li3P", "Li2S"} and (vn.get("reactants") or {}).get("c1", {}).get("basis") == "stable_entry"
        and rxn_n in (vn.get("kink_terms") or {}) and vr.get("argyrodite_not_applicable") is None and va.get("argyrodite_not_applicable") is None,
        "[양성] --record_volumes: hull 원소에 Cl 이 없으면 (Li–P–S) 아지로다이트 원자 부피 판만 '해당 없음 (Cl 없음)' · 산물 · 반응물 · "
        "정확한 계수는 그대로 기록 (ok) · Cl 있는 hull 의 기록에는 '해당 없음' 이 없다")
    vdn = closed_volume_record(PhaseDiagram(_toy_lpscl_entries(drop=("Li6PS5Cl",), nostruct=("Li2S",))), host, li, rxn)
    chk(vdn["ok"] is False and any("Li6PS5Cl" in w for w in vdn["refused"]) and any("Li2S" in w for w in vdn["refused"])
        and "argyrodite_not_applicable" not in vdn,
        "[⛔음성] --record_volumes: Cl 이 있는 hull 에서 Li6PS5Cl 이 없으면 '해당 없음' 이 아니라 거부 (다른 사유와 같이 · 부피 숫자 없음)")
    # ── 배선: run_batch (MP 대신 가상 상도) — 켜면 'volumes' · 끄면 행 꼴이 전과 같다 ─────────────────
    import types
    g = globals()
    real = g["get_entries"]
    try:
        g["get_entries"] = lambda els: _toy_lpscl_entries()
        rows = {}
        with tempfile.TemporaryDirectory() as td:
            for tag, rv in (("on", True), ("off", False)):
                o = os.path.join(td, f"{tag}.jsonl")
                ns = types.SimpleNamespace(batch_from=True, only=["HOST:Li6PS5Cl", "Li2S:Cl4Li24P4S20"], out=o, resume=False,
                                           limit=None, closed=True, record_kinks=True, record_volumes=rv, cathodes=["Li:Li"],
                                           voltages=[2.5])
                _so = sys.stdout
                sys.stdout = open(os.devnull, "w")
                try:
                    run_batch(ns)
                finally:
                    sys.stdout.close()
                    sys.stdout = _so
                rows[tag] = [json.loads(ln) for ln in open(o, encoding="utf-8")]
    finally:
        g["get_entries"] = real
    on, off = {r["species"]: r for r in rows["on"]}, {r["species"]: r for r in rows["off"]}
    keys_old = {"species", "formula", "cathode", "cathode_formula", "chemsys", "mode", "mu_Li_metal_eV", "dE_eV_per_atom",
                "reaction", "mixing_x", "min_kink_at_endpoint", "endpoint_basis", "kinks", "seconds"}
    chk(set(off["HOST"]) == keys_old and set(on["HOST"]) == keys_old | {"volumes"} and on["HOST"]["volumes"]["ok"]
        and on["HOST"]["reaction"] == off["HOST"]["reaction"] == H and on["Li2S"]["volumes"]["ok"]
        and on["Li2S"]["volumes"]["products"] == on["HOST"]["volumes"]["products"],
        "[양성] run_batch 배선: --record_volumes 를 켜면 'volumes' 하나만 더한다 · 끄면 행 열쇠가 축 ③ 판과 같다 · Li2S 설계 (= 호스트 조성) 의 산물 부피가 호스트와 같다")
    # ── run_batch 조회 캐시 (2026-11-16) — 같은 chemsys 는 한 번 · 다른 chemsys 는 따로 ─────────────────
    def _batch_calls(only, cathodes):
        calls = []
        g["get_entries"] = lambda els: (calls.append(tuple(sorted(els))), _toy_lpscl_entries())[1]
        try:
            with tempfile.TemporaryDirectory() as td:
                o = os.path.join(td, "cache.jsonl")
                ns = types.SimpleNamespace(batch_from=True, only=only, out=o, resume=False, limit=None, closed=True,
                                           record_kinks=False, record_volumes=False, cathodes=cathodes, voltages=[2.5])
                _so = sys.stdout
                sys.stdout = open(os.devnull, "w")
                try:
                    run_batch(ns)
                finally:
                    sys.stdout.close()
                    sys.stdout = _so
                return calls, [json.loads(ln) for ln in open(o, encoding="utf-8")]
        finally:
            g["get_entries"] = real
    c1, r1 = _batch_calls(["HOST:Li6PS5Cl", "Li2S:Cl4Li24P4S20"], ["Li:Li", "Li2S:Li2S"])
    chk(len(r1) == 4 and len(c1) == 1 and all("error" not in r for r in r1)
        and len({r["dE_eV_per_atom"] for r in r1 if r["cathode"] == "Li"}) == 1,
        "[양성] run_batch 캐시: 같은 chemsys 의 쌍 넷이 MP 조회 한 번을 나눠 쓴다 · 같은 조성 두 이름의 값이 같다")
    c2, r2 = _batch_calls(["HOST:Li6PS5Cl", "OX:Li2O"], ["Li:Li"])
    chk(len(c2) == 2 and len(set(c2)) == 2 and len(r2) == 2,
        "[⛔음성] run_batch 캐시: chemsys 가 다르면 따로 조회한다 (Li–P–S–Cl 과 Li–O 를 한 상도로 섞지 않는다)")
    # ── 정확한 계수 (kink_terms) — 같은 반응도 정규화가 다르면 4 유효숫자 문자열의 반올림이 다르다 ───────────
    kh, kl = on["HOST"]["volumes"]["kink_terms"], on["Li2S"]["volumes"]["kink_terms"]
    th, tl = kh.get(on["HOST"]["reaction"], {}).get("terms"), kl.get(on["Li2S"]["reaction"], {}).get("terms")
    def ratio(t):
        d = dict((f, a) for f, a in t)
        return {f: a / d["Li"] for f, a in d.items()}
    rh_, rl_ = ratio(th or [["Li", 1.0]]), ratio(tl or [["Li", 1.0]])
    try:
        Lx, Rx = rxn_exact_sides(on["HOST"]["reaction"], th)
        ok_ex = abs(sum(c * comp["Li"] for c, _, comp in Lx) - sum(c * comp["Li"] for c, _, comp in Rx)) < 1e-9
    except Exception:
        ok_ex = False
    chk(th and tl and on["Li2S"]["reaction"] != on["HOST"]["reaction"] and set(rh_) == set(rl_)
        and all(abs(rh_[f] - rl_[f]) < 1e-12 for f in rh_) and len(kh) == len(on["HOST"]["kinks"]) and ok_ex,
        "[양성] kink_terms: Li2S 설계와 호스트는 문자열 정규화가 달라도 (0.1212 · 0.1111) 정확한 계수 비가 1e-12 안에서 같다 · "
        "정확한 계수는 원자를 정확히 보존한다 · kink 마다 하나")
    bad_ex = []
    for t_mut in ([[f, a * (1.01 if f == "Li2S" else 1.0)] for f, a in th or []], [[("LiP" if f == "Li3P" else f), a] for f, a in th or []],
                  [x for x in (th or []) if x[0] != "LiCl"]):
        try:
            rxn_exact_sides(on["HOST"]["reaction"], t_mut)
            bad_ex.append(t_mut)
        except ValueError:
            pass
    chk(not bad_ex, "[⛔음성] rxn_exact_sides: 계수 1 % · 산물 바꿈 · 항 빠짐이면 문자열과 다른 반응이라 거절 (다른 반응의 계수를 쓰지 않는다)")
    try:
        h_ = _sp.run([sys.executable, __file__, "--help"], capture_output=True, text=True, timeout=60).stdout
    except Exception:
        h_ = ""
    r_a = _sp.run([sys.executable, __file__, "--closed", "--record_volumes", "--only", "H:Li6PS5Cl", "--cathodes", "Li"],
                  capture_output=True, text=True, timeout=60)
    r_b = _sp.run([sys.executable, __file__, "--record_volumes", "--record_kinks", "--only", "H:Li6PS5Cl", "--cathodes", "LiCoO2"],
                  capture_output=True, text=True, timeout=60)
    r_c = _sp.run([sys.executable, __file__, "--closed_repro", "x.jsonl"], capture_output=True, text=True, timeout=60)
    chk("--record_volumes" in h_ and "--closed_repro" in h_ and r_a.returncode != 0 and "--record_kinks" in r_a.stderr
        and r_b.returncode != 0 and "--closed" in r_b.stderr and r_c.returncode != 0,
        "[⛔음성] CLI: --record_volumes 는 --closed --record_kinks 없이 시작을 거절한다 · --closed_repro 는 --closed_repro_ref 없이 거절")
    with tempfile.TemporaryDirectory() as td:
        pn, po = os.path.join(td, "n.jsonl"), os.path.join(td, "o.jsonl")
        open(po, "w").write("".join(json.dumps(r) + "\n" for r in REF))
        open(pn, "w").write("".join(json.dumps(r) + "\n" for r in REF[:1] + [dict(REF[1], mixing_x=0.31)] + REF[2:]))
        r_d = _sp.run([sys.executable, __file__, "--closed_repro", pn, "--closed_repro_ref", po], capture_output=True, text=True, timeout=120)
        r_e = _sp.run([sys.executable, __file__, "--closed_repro", po, "--closed_repro_ref", po], capture_output=True, text=True, timeout=120)
    chk(r_d.returncode == 1 and "불통과" in r_d.stdout and "0.31" not in r_d.stdout and r_e.returncode == 0 and "통과" in r_e.stdout,
        "[⛔음성] CLI --closed_repro: 불통과면 rc 1 · 화면에는 판정 · 쌍 이름만 (값 없음) · 같으면 rc 0")



def rhs_products(rxn: str) -> list:
    """반응식 문자열 → **오른쪽(산물) 화학식 목록**. 계수는 버린다.

    예: `0.74 LiCoO2 + 0.26 Li6PS5Cl -> 0.08 Co9S8 + 0.11 Li2SO4` → ['Co9S8','Li2SO4']

    ⛔ 이 함수가 못 하는 것
      · 화학식이 유효한지 확인하지 않는다 (pymatgen 에 안 물어본다). 문자열을 자를 뿐이다.
      · `->` 가 없으면 **빈 목록**을 준다 — 추측해서 왼쪽을 산물로 삼지 않는다.
    """
    if not isinstance(rxn, str) or "->" not in rxn:
        return []
    out = []
    for term in rxn.split("->", 1)[1].split("+"):
        t = term.strip()
        if not t:
            continue
        # 앞에 붙은 계수(숫자/소수/지수)를 떼어 낸다. 없으면 그대로.
        m = re.match(r"^[0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?\s+(.+)$", t)
        out.append((m.group(1) if m else t).strip())
    return [x for x in out if x]


def product_census(results: dict, open_elements=("Li",)) -> dict:
    """모든 (양극, 전압, 전해질) 의 **최소 kink 반응**에 나온 산물을 센다.

    이것이 갭 단계(§C)의 대상 목록이다 — 카드 G2 의 선별 규칙
    (*"각 조합의 최소 반응E kink 에 등장하는 산물만"*) 을 그대로 구현한다.

    ⛔ **열린 원소(기본 Li)의 홑원소는 산물이 아니다** (2026-09-16 정정).
      grand-potential 은 Li 를 저장소로 빼는 회계를 우변에 `6 Li` 처럼 쓴다.
      그건 **상(phase)이 아니라 전기화학 장부**다. 첫 판이 이걸 세서 `Li` 가 96 회로
      1위였고, 갭 대상 목록이 그만큼 부풀었다. `reservoir` 에 따로 담아 **보이되
      대상에서 뺀다** — 조용히 버리면 "왜 안 나오지" 가 된다.
    ⛔ **끝점 퇴화 칸은 센서스에서 뺀다** (2026-09-16 정정). 열린계 최소 kink 가 x=0/1 이면
      그 반응식은 **전해질이 혼자 분해된 것**이고 상대는 계산에 들어가지도 않았다 — 계면
      산물이 아니다. 첫 판이 이걸 세서 dual-compat 실행에서 PCl₅·P₂S₇·SCl 이 48 회씩,
      `처음 나온 곳 Li3PO4@3.50V/LPSCl1.6` 이라는 **거짓 꼬리표**를 달고 §C 후보로 올라왔다.
      `results[cathode]["endpoint_degenerate"][V][electrolyte]` 를 읽어 거른다 —
      **이 필드를 읽는 게이트가 여기다** (없으면 전부 유효로 보는 하위호환).
    ⚠ 이 함수가 **안 하는 것**: 기체·홑원소(S·SO₂·PCl₅ 등)를 가려내지 않는다.
      그건 화학 판단이라 사람·카드 몫이다. 세어서 보여줄 뿐이다.
    """
    opens = {str(x) for x in (open_elements or ())}
    cnt, where, reservoir, skipped = {}, {}, {}, []
    for clab, cd in (results or {}).items():
        deg = cd.get("endpoint_degenerate") or {}
        for V, row in (cd.get("reactions") or {}).items():
            for elab, rxn in (row or {}).items():
                if (deg.get(V) or {}).get(elab):        # 끝점 퇴화 — 계면 산물 아님
                    skipped.append(f"{clab}@{V}V/{elab}")
                    continue
                for f in rhs_products(rxn):
                    if f in opens:                      # 저장소 회계 — 산물 아님
                        reservoir[f] = reservoir.get(f, 0) + 1
                        continue
                    cnt[f] = cnt.get(f, 0) + 1
                    where.setdefault(f, set()).add(f"{clab}@{V}V/{elab}")
    return {"n_unique": len(cnt),
            "counts": dict(sorted(cnt.items(), key=lambda kv: -kv[1])),
            "first_seen": {k: sorted(v)[0] for k, v in where.items()},
            "reservoir_excluded": reservoir,
            "endpoint_degenerate_excluded": sorted(skipped),
            "⛔": "열린 원소의 홑원소는 저장소 회계라 대상에서 뺐다 (reservoir_excluded). "
                 "끝점 퇴화 칸(상대가 계산에 안 들어간 자체분해)도 뺐다 "
                 "(endpoint_degenerate_excluded). "
                 "기체·홑원소(S·SO₂ 등)는 **안 걸렀다** — 화학 판단은 카드·사람 몫이다."}


#: 같은 조성을 다시 돌렸을 때 "같다" 고 볼 반응에너지 차 (eV/atom).
REPRO_TOL_DEFAULT = 0.002


def reproduce_check(new_results, old_path, tol=REPRO_TOL_DEFAULT):
    """예전 실행과 **공통 칸**(양극 × 전압 × 조성)을 대조한다 — hull 스냅샷이 움직였나.

    왜 필요한가: MP 엔트리는 갱신된다. 새 실행에 옛 조성을 **같이** 넣어 두면 그 값이
    옛 파일과 일치하는지가 그대로 **기계 대조**가 된다. 어긋나면 두 파일의 숫자를
    **섞어서 빼면 안 된다** (Δ 의 기준선이 다른 hull 이 된다).

    ⚠ 이 함수가 **안 하는 것**
      ① 어느 쪽이 맞는지 판정하지 않는다 — 차이만 보고한다.
      ② 새 조성(옛 파일에 없는 것)은 대조 대상이 아니다 — `only_new` 로 이름만 센다.
      ③ 반응식·kink 를 안 본다. 반응에너지 숫자만 본다.
      ④ 전압 격자가 달라 겹치는 칸이 없으면 **통과시키지 않는다** — `ok=False` 로
         "대조를 못 했다" 를 말한다 (0 칸 비교를 '차이 없음' 으로 읽으면 안 된다).
      ⑤ 결측(None)을 **0 으로 세지 않는다** — `n_missing` 으로 따로 센다.
    """
    import statistics as _st
    try:
        old = json.loads(Path(old_path).read_text(encoding="utf-8"))
    except Exception as ex:
        return {"ok": False, "verdict": "READ_FAIL",
                "reason": f"{type(ex).__name__}: {ex}", "old_path": str(old_path)}
    oldr = old.get("results")
    if not isinstance(oldr, dict) or not oldr:
        return {"ok": False, "verdict": "NO_RESULTS",
                "reason": f"옛 파일에 results 가 없다 — {old_path}",
                "old_path": str(old_path)}

    deltas, worst, n_missing = [], None, 0
    old_labels, new_labels = set(), set()
    for clab, cd in oldr.items():
        ob = (cd or {}).get("by_voltage") or {}
        nb = ((new_results.get(clab) or {}).get("by_voltage")) or {}
        for V, orow in ob.items():
            nrow = nb.get(V)
            for lab, ov in (orow or {}).items():
                old_labels.add(lab)
                if nrow is None:
                    continue                       # 전압 격자가 다르다
                if lab not in nrow:
                    continue                       # 새 실행이 안 돌린 조성
                nv = nrow[lab]
                if ov is None or nv is None:       # 결측 ≠ 0
                    n_missing += 1
                    continue
                d = abs(float(nv) - float(ov))
                deltas.append(d)
                if worst is None or d > worst[0]:
                    worst = (d, clab, V, lab, float(ov), float(nv))
    for cd in new_results.values():
        for row in ((cd or {}).get("by_voltage") or {}).values():
            new_labels.update((row or {}).keys())

    out = {
        "old_path": str(old_path), "tol_eV_per_atom": tol,
        "n_compared": len(deltas), "n_missing": n_missing,
        "only_old": sorted(old_labels - new_labels),
        "only_new": sorted(new_labels - old_labels),
    }
    if not deltas:
        out.update(ok=False, verdict="NO_OVERLAP",
                   reason="겹치는 칸이 0 — 대조를 못 했다 (전압 격자·조성 이름을 본다)")
        return out
    # ⚠ 판정과 보고를 **같은 숫자**로 한다. 종전 판은 보고값만 round 하고 판정은
    #   원시 float 로 해서, 기록에 `max_abs_delta: 0.002 · ok: false` 가 같이 찍힐 수
    #   있었다 (−0.36 + 0.002 의 부동소수 잔차 2e−18). 읽는 사람이 모순으로 본다.
    mx = round(max(deltas), 6)
    out["max_abs_delta"] = mx
    out["median_abs_delta"] = round(_st.median(deltas), 6)
    out["worst"] = {"delta": round(worst[0], 6), "cathode": worst[1],
                    "V": worst[2], "electrolyte": worst[3],
                    "old": worst[4], "new": worst[5]}
    out["ok"] = mx <= tol
    out["verdict"] = "REPRODUCED" if out["ok"] else "HULL_MOVED"
    if not out["ok"]:
        out["reason"] = ("옛 실행과 값이 다르다 — MP hull 스냅샷이 움직였을 수 있다. "
                         "⛔ 두 파일의 숫자를 섞어서 빼지 않는다. 이번 파일 안에서만 뺀다.")
    return out


def _rxn_atoms_and_released(rxn, open_el="Li"):
    """반응식 → (좌변 원자수, 저장소로 빠진 `open_el` 계수). 못 읽으면 (None, None).

    ⚠ 좌변 계수 합이 1 로 정규화된 pymatgen 출력을 전제한다. 그 형태가 아니면
      원자수가 달라지므로 **읽지 못한 것으로 돌려준다** (0 으로 세지 않는다).
    """
    if not rxn or "->" not in rxn:
        return None, None
    lhs, rhs = rxn.split("->", 1)
    tot = 0.0
    for t in lhs.split("+"):
        m = re.match(r"^([0-9.]+)\s+(\S+)$", t.strip())
        if not m:
            return None, None
        try:
            tot += float(m.group(1)) * sum(parse_formula(m.group(2)).values())
        except Exception:
            return None, None
    rel = 0.0
    for t in rhs.split("+"):
        t = t.strip()
        if t == open_el:
            rel += 1.0
        else:
            m = re.match(r"^([0-9.]+)\s+" + re.escape(open_el) + r"$", t)
            if m:
                rel += float(m.group(1))
    return (tot if tot > 0 else None), rel


def li_ledger_slope(results, base="modelc", open_el="Li", lo="3.50", hi="4.50"):
    """**전압 기울기가 Li 장부로 설명되나** — 조성별 dΔ/dV 를 방출 Li 로 예측한다.

    열린계에서 반응에너지가 전압과 함께 깊어지는 것은 그 반응이 저장소로 내보내는
    Li 때문이다. 그래서 기준 조성 대비 **방출 Li/원자의 차**가 dΔ/dV 를 정해야 한다.
    이 함수는 둘을 각각 재서 회귀한다 (기울기·R²).

    ⭐ 2026-09-28 유도 — 이 관계는 **항등식**이다(li_ledger_identity). 분모를 pymatgen 과
      같게(비-Li 반응물 원자) 잡으면 칸마다 계수가 정확히 1 이다. 이 함수의 예측자는 분모가
      **모든** 좌변 원자이고 창 안 표본 전압의 평균이라 β 가 1 이 아니다 (09-19 에 2.0) —
      β 는 물리량이 아니라 **예측자 정의의 산물**이다. 분해는 li_ledger_beta_decomposition.
      09-19 기록을 재현하려고 계산은 그대로 둔다. **새 판정에는 li_ledger_identity 를 쓴다.**

    ⚠ 이 함수가 **안 하는 것**
      ① 전치인자를 이론값으로 가정하지 않는다 — 회귀로 잰다 (위 ⭐: 이 예측자로는 1 이 안 나온다).
      ② 인과를 말하지 않는다 — 상관이다. 같은 hull 이 둘 다 만든다.
      ③ 끝점 퇴화 칸을 쓰지 않는다 (계면량이 아니다). 기준 조성이 퇴화한 칸도 뺀다.
      ④ 반응식을 못 읽은 칸을 **0 으로 세지 않는다** — `n_unreadable` 로 센다.
    """
    import statistics as _st
    cath = list(results)
    volts = sorted({V for c in cath for V in (results[c].get("by_voltage") or {})})
    labels = sorted({l for c in cath for V in volts
                     for l in (results[c]["by_voltage"].get(V) or {})})

    def _deg(c, V, l):
        return bool(((results[c].get("endpoint_degenerate") or {}).get(V) or {}).get(l))

    def _usable(c, V, l):
        row = results[c]["by_voltage"].get(V) or {}
        return (row.get(l) is not None and row.get(base) is not None
                and not _deg(c, V, l) and not _deg(c, V, base))

    rows, n_unreadable = {}, 0
    for l in labels:
        if l == base:
            continue
        cells = [(c, V) for c in cath for V in volts if _usable(c, V, l)]
        if not cells:
            continue

        def _mean_delta(V):
            xs = [results[c]["by_voltage"][V][l] - results[c]["by_voltage"][V][base]
                  for (c, VV) in cells if VV == V]
            return _st.mean(xs) if xs else None

        a, b = _mean_delta(lo), _mean_delta(hi)
        if a is None or b is None:
            continue
        slope = (b - a) / (float(hi) - float(lo))
        dn = []
        for (c, V) in cells:
            if float(V) < float(lo):
                continue
            rx = (results[c].get("reactions") or {}).get(V) or {}
            t1, r1 = _rxn_atoms_and_released(rx.get(l), open_el)
            t0, r0 = _rxn_atoms_and_released(rx.get(base), open_el)
            if None in (t1, t0):
                n_unreadable += 1
                continue
            dn.append(r1 / t1 - r0 / t0)
        if not dn:
            continue
        rows[l] = {"n_cells": len(cells), "slope_dDelta_dV": round(slope, 6),
                   "d_released_per_atom": round(_st.mean(dn), 6),
                   "predictor_minus_dn": round(-_st.mean(dn), 6)}

    out = {"baseline": base, "open_element": open_el, "window_V": [lo, hi],
           "n_unreadable_reactions": n_unreadable, "by_electrolyte": rows}
    xs = [r["predictor_minus_dn"] for r in rows.values()]
    ys = [r["slope_dDelta_dV"] for r in rows.values()]
    if len(xs) >= 3 and len(set(xs)) > 1:
        mx, my = _st.mean(xs), _st.mean(ys)
        beta = (sum((x - mx) * (y - my) for x, y in zip(xs, ys))
                / sum((x - mx) ** 2 for x in xs))
        ss = sum((y - my) ** 2 for y in ys)
        rss = sum((y - (my + beta * (x - mx))) ** 2 for x, y in zip(xs, ys))
        out["fit"] = {"n": len(xs), "beta": round(beta, 4),
                      "r2": round(1 - rss / ss, 4) if ss else None,
                      "note": "beta 는 물리 전치인자가 **아니다** — 항등식(계수 1 · 비-Li "
                              "반응물 원자당)을 '모든 원자당 · 표본 전압 평균' 예측자로 근사한 "
                              "값이다 (2026-09-28 유도 · li_ledger_identity). 판정에 쓰지 않는다."}
    else:
        out["fit"] = {"n": len(xs), "beta": None, "r2": None,
                      "note": "회귀를 못 했다 (점이 3 개 미만이거나 예측변수가 상수다) "
                              "— '맞았다' 가 아니라 '못 쟀다' 이다"}
    return out


# ── Li 장부 항등식 (2026-09-28 유도) ─────────────────────────────────────────
#: 기록 db/properties/cei_li_ledger_identity_2026_09_28.json — 09-19 의 '기울기 법칙'(β≈2)은
#:   경험 법칙이 아니라 grand potential 구성의 **항등식**이다. 분모를 pymatgen 과 같게(비-Li 원자)
#:   잡으면 계수가 1 이다. 아래 둘이 그걸 확인하고(li_ledger_identity) β≈2 를 분해한다.
#: 같은 반응 두 전압의 할선이 −ρ 와 어긋나도 되는 폭 — 반응식 계수가 유효숫자 4 자리이고
#:   에너지가 1e-5 로 반올림돼 나오는 오차보다 넉넉하게 잡았다 (x002 자료 실측 최대 1.1e-4).
LI_IDENTITY_TOL = 5e-4


def _rxn_terms_strict(side):
    """반응식 한쪽 → [(계수, 화학식)]. **한 항이라도 못 읽으면 None** (_rxn_side_terms 는 건너뛴다)."""
    out = []
    for t in side.split("+"):
        m = re.match(r"^\s*([0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?)?\s*([A-Za-z][A-Za-z0-9().]*)\s*$", t)
        if not m:
            return None
        out.append((float(m.group(1)) if m.group(1) else 1.0, m.group(2)))
    return out


def li_ledger_parts(rxn, open_el="Li"):
    """반응 하나 → (ρ, 반응물 Li/N, 산물 Li/N). N = 좌변 **비-open 원자** 수. 못 읽으면 None.

    ρ = 저장고로 **나간** open_el / N. 좌변에 open_el 이 있으면(저장고에서 들어온 것) 음수로 센다.
    Li 수지로 ρ = 반응물 Li/N − 산물 Li/N 이다 (둘째·셋째 값은 그 분해).
    왜 이 분모인가: pymatgen GrandPotentialInterfacialReactivity(norm=True) 는 반응에너지를
      저장고 원소를 뺀 조성의 원자 1 개당으로 낸다 (`_get_grand_potential` 이 비-저장고 원자수로
      나눈다). 그래서 ∂E_rxn/∂V = −ρ 가 **계수 1** 로 성립한다.
    ⚠ 09-19 예측자(`_rxn_atoms_and_released`)는 분모가 좌변 **모든** 원자(Li 포함)다 — 단위가 다르다.
    """
    if not rxn or "->" not in rxn:
        return None
    lhs, rhs = rxn.split("->", 1)
    L, R = _rxn_terms_strict(lhs), _rxn_terms_strict(rhs)
    if L is None or R is None:
        return None
    n_non = rel = li_r = li_p = 0.0
    for c, f in L:
        if f == open_el:
            rel -= c
            continue
        comp = parse_formula(f)
        n_non += c * sum(v for el, v in comp.items() if el != open_el)
        li_r += c * comp.get(open_el, 0.0)
    for c, f in R:
        if f == open_el:
            rel += c
        else:
            li_p += c * parse_formula(f).get(open_el, 0.0)
    if n_non <= 0:
        return None
    return rel / n_non, li_r / n_non, li_p / n_non


def li_ledger_rho(rxn, open_el="Li"):
    """ρ 만 — li_ledger_parts 의 첫 값. 못 읽으면 None."""
    p = li_ledger_parts(rxn, open_el)
    return p[0] if p else None


def _rxn_key(rxn):
    """반응식의 순서 무관 지문 — 같은 산물·같은 계수면 같다 (pymatgen 이 항 순서를 바꿔 찍는다)."""
    lhs, rhs = rxn.split("->", 1)
    L, R = _rxn_terms_strict(lhs), _rxn_terms_strict(rhs)
    if L is None or R is None:
        return None
    return (frozenset((f, round(c, 6)) for c, f in L), frozenset((f, round(c, 6)) for c, f in R))


def li_ledger_identity(results, open_el="Li", tol=LI_IDENTITY_TOL):
    """열린계 항등식 확인 — **반응에너지의 전압 기울기 = −ρ** (ρ = 나간 Li / 비-Li 반응물 원자), 계수 1.

    유도 (2026-09-28):
      ① Φ = E − μ_Li·N_Li. pymatgen 은 반응에너지를 비-Li 원자 1 개당으로 낸다.
      ② 산물·혼합비를 고정하면 ∂E_rxn/∂μ_Li = N_Li(반응물) − N_Li(산물) = ρ.
      ③ μ_Li = μ_Li(금속) − eV ⇒ ∂E_rxn/∂V = −ρ.
      ④ 최소 꺾임을 고르는 것(min over x)은 포락선 정리로 이 미분을 안 바꾼다. 또 E_min(V) 는
         오목하다(V 에 선형인 함수들의 최소) ⇒ ρ(V) 는 V 를 따라 **줄지 않는다**.
    그래서 칸(양극, 조성)마다 이웃한 두 전압 V1 < V2 에서
      · 같은 반응이면 할선 (E2−E1)/(V2−V1) = −ρ   (|차| ≤ tol)
      · 반응이 바뀌었으면 −ρ(V2) ≤ 할선 ≤ −ρ(V1)  (± tol)
      · ρ(V2) ≥ ρ(V1) − tol
    이어야 한다. 하나라도 어기면 **유도나 반응식 읽기가 틀린 것**이다 (물리 판정이 아니다).
    끝점(자체분해) 칸도 넣는다 — 항등식은 거기서도 성립한다.

    ⛔ 못 하는 것
      · 항등식 검사다. 통과해도 '기전이 검증됐다' 가 아니다 — 구성이 그렇게 생겼다는 뜻이다.
      · 반응식을 못 읽은 쌍은 0 으로 세지 않는다 (`n_unreadable`). 확인한 쌍이 0 이면 pass=None.
      · 두 전압 사이에서 반응이 **몇 번·어디서** 바뀌었는지는 모른다 — 괄호만 본다.
    """
    import statistics as _st
    pairs = same = changed = unreadable = 0
    max_same, ratios, bad, dec = 0.0, [], [], []
    for cat, cd in results.items():
        byv = cd.get("by_voltage") or {}
        rx = cd.get("reactions") or {}
        Vs = sorted(byv, key=float)
        for lab in sorted({l for V in Vs for l in (byv.get(V) or {})}):
            for V1, V2 in zip(Vs, Vs[1:]):
                E1, E2 = (byv.get(V1) or {}).get(lab), (byv.get(V2) or {}).get(lab)
                if E1 is None or E2 is None:
                    continue
                r1, r2 = (rx.get(V1) or {}).get(lab), (rx.get(V2) or {}).get(lab)
                p1, p2 = li_ledger_rho(r1, open_el), li_ledger_rho(r2, open_el)
                if p1 is None or p2 is None:
                    unreadable += 1
                    continue
                pairs += 1
                sec = (E2 - E1) / (float(V2) - float(V1))
                where = {"cathode": cat, "label": lab, "V": [V1, V2], "secant": round(sec, 6),
                         "minus_rho": [round(-p1, 6), round(-p2, 6)]}
                if p2 < p1 - tol:
                    dec.append(where)
                if _rxn_key(r1) == _rxn_key(r2):
                    same += 1
                    max_same = max(max_same, abs(sec + p1))
                    if abs(p1) > 0.05:
                        ratios.append(sec / -p1)
                    if abs(sec + p1) > tol:
                        bad.append({**where, "kind": "same_reaction", "dev": round(abs(sec + p1), 6)})
                else:
                    changed += 1
                    if not (min(-p1, -p2) - tol <= sec <= max(-p1, -p2) + tol):
                        bad.append({**where, "kind": "bracket"})
    return {"schema": "li_ledger_identity/v1", "open_element": open_el, "tol": tol,
            "n_pairs": pairs, "n_same_reaction": same, "max_abs_same": round(max_same, 6),
            "prefactor_same_median": round(_st.median(ratios), 5) if ratios else None,
            "n_prefactor_pairs": len(ratios),
            "n_changed_reaction": changed, "n_violations": len(bad),
            "n_rho_decreasing": len(dec), "n_unreadable": unreadable,
            "violations": bad[:20], "rho_decreasing": dec[:20],
            "pass": None if pairs == 0 else (not bad and not dec)}


def li_ledger_beta_decomposition(results, base="modelc", open_el="Li", lo="3.50", hi="4.50"):
    """09-19 β≈2 가 어디서 오나 — **같은 칸·같은 창**에서 예측자만 바꿔 회귀한다 (기록용 · 판정 아님).

    칸: 그 조성과 base 가 lo·hi 두 전압에서 모두 값이 있고 끝점이 아닌 양극.
    y = [Δ(hi) − Δ(lo)] / (hi − lo) 의 칸 평균 — **정확한** 할선이다 (Δ = E(조성) − E(base)).
    x ① all_atoms_sampled : −(나간 Li / 좌변 **모든** 원자)의 차 — 09-19 예측자, 창 안 표본 전압 평균
      ② non_li_sampled    : −(ρ 차) — 분모를 비-Li 원자로, 같은 표본 평균
      ③ non_li_trapezoid  : −(ρ 차) 를 표본 전압 사이 사다리꼴로 창 적분 / 창 폭
    항등식이 정확하므로 ②·③ 이 계수 1 에서 벗어나는 만큼은 **표본 오차**다 (반응이 표본 전압
    사이에서 바뀐다). 행마다 ρ 차를 반응물 Li 항 · 산물 Li 항으로 나눈 값도 같이 싣는다.
    ⚠ 창 안 표본 전압 중 하나라도 두 예측자 반응식을 못 읽으면 그 양극을 **뺀다** — 09-19 파서
      (`_rxn_atoms_and_released`)는 계수 없는 자체분해 끝점을 못 읽는다. 뺀 결과는 `n_cells` 로 보인다.
    ⛔ 못 하는 것: 표본 전압 사이에서 반응이 바뀐 **지점**을 모른다. 인과를 말하지 않는다.
    """
    import statistics as _st
    Vw = sorted((V for V in {V for cd in results.values() for V in (cd.get("by_voltage") or {})}
                 if float(lo) <= float(V) <= float(hi)), key=float)

    def _ok(c, V, l):
        cd = results[c]
        return ((cd.get("by_voltage") or {}).get(V) or {}).get(l) is not None and \
            ((cd.get("endpoint_degenerate") or {}).get(V) or {}).get(l) is False

    labels = sorted({l for cd in results.values() for V in Vw
                     for l in ((cd.get("by_voltage") or {}).get(V) or {})} - {base})
    rows = {}
    for lab in labels:
        ys, x1, x2, x3, pr, pp = [], [], [], [], [], []
        for c, cd in results.items():
            if not all(_ok(c, V, l) for V in (lo, hi) for l in (lab, base)):
                continue
            rx = cd.get("reactions") or {}
            d1, d2, dr, dp = {}, {}, [], []
            for V in Vw:
                t1, r1 = _rxn_atoms_and_released((rx.get(V) or {}).get(lab), open_el)
                t0, r0 = _rxn_atoms_and_released((rx.get(V) or {}).get(base), open_el)
                q1 = li_ledger_parts((rx.get(V) or {}).get(lab), open_el)
                q0 = li_ledger_parts((rx.get(V) or {}).get(base), open_el)
                if None in (t1, t0, q1, q0):
                    break
                d1[V], d2[V] = r1 / t1 - r0 / t0, q1[0] - q0[0]
                dr.append(q1[1] - q0[1])
                dp.append(q1[2] - q0[2])
            else:
                E = cd["by_voltage"]
                ys.append(((E[hi][lab] - E[hi][base]) - (E[lo][lab] - E[lo][base]))
                          / (float(hi) - float(lo)))
                x1.append(-_st.mean(d1.values()))
                x2.append(-_st.mean(d2.values()))
                x3.append(-sum((float(b) - float(a)) * (d2[a] + d2[b]) / 2 for a, b in zip(Vw, Vw[1:]))
                          / (float(hi) - float(lo)))
                pr.append(_st.mean(dr))
                pp.append(_st.mean(dp))
        if ys:
            rows[lab] = {"n_cells": len(ys), "slope_exact": round(_st.mean(ys), 6),
                         "all_atoms_sampled": round(_st.mean(x1), 6),
                         "non_li_sampled": round(_st.mean(x2), 6),
                         "non_li_trapezoid": round(_st.mean(x3), 6),
                         "minus_d_rho_reactant_Li_term": round(-_st.mean(pr), 6),
                         "minus_d_rho_product_Li_term": round(_st.mean(pp), 6)}

    def _fit(key):
        xs = [r[key] for r in rows.values()]
        ys = [r["slope_exact"] for r in rows.values()]
        if len(xs) < 3 or len(set(xs)) < 2:
            return {"n": len(xs), "a": None, "beta": None, "r2": None}
        mx, my = _st.mean(xs), _st.mean(ys)
        b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
        a = my - b * mx
        ss = sum((y - my) ** 2 for y in ys)
        rs = sum((y - a - b * x) ** 2 for x, y in zip(xs, ys))
        return {"n": len(xs), "a": round(a, 6), "beta": round(b, 4),
                "r2": round(1 - rs / ss, 4) if ss else None}

    return {"schema": "li_ledger_beta_decomposition/v1", "base": base, "window_V": [lo, hi],
            "sampled_V": Vw, "by_electrolyte": rows,
            "fits": {k: _fit(k) for k in ("all_atoms_sampled", "non_li_sampled", "non_li_trapezoid")}}


def parse_formula(f: str) -> dict:
    """화학식 → {원소: 개수}. **괄호를 편다** (`LiNd(PO3)4` → P 4, O 12).

    ⛔ 이 함수가 못 하는 것
      · 화학식이 실재하는지 모른다 — 문자열을 셀 뿐이다.
      · 수화물 점표기(`CaSO4.2H2O`)·전하(`SO4^2-`)·동위원소는 안 읽는다.
      · 닫는 괄호가 모자라면 **거기서 끝난 것으로 본다** (예외를 안 낸다).
    ⚠ 괄호를 안 펴면 `LiNd(PO3)4` 가 P 1·Li/P 1 로 보인다(참값 P 4·Li/P 0.25).
      2026-09-17 에 이 버그로 Li 예산 사다리를 한 칸 틀리게 찍었다.
    """
    def blk(s, i):
        c = {}
        def add(el, n):
            c[el] = c.get(el, 0.0) + n
        while i < len(s):
            ch = s[i]
            if ch == "(":
                sub, i = blk(s, i + 1)
                n = re.match(r"[0-9]*\.?[0-9]*", s[i:]).group(0)
                i += len(n)
                k = float(n) if n else 1.0
                for el, v in sub.items():
                    add(el, v * k)
            elif ch == ")":
                return c, i + 1
            elif ch.isupper():
                el = re.match(r"[A-Z][a-z]?", s[i:]).group(0)
                i += len(el)
                n = re.match(r"[0-9]*\.?[0-9]*", s[i:]).group(0)
                i += len(n)
                add(el, float(n) if n else 1.0)
            else:
                i += 1
        return c, i
    return blk(f or "", 0)[0]


def p_host_ladder(csv_path, p_element="P", ladder_element="Li"):
    """최소 kink 반응의 **P 를 받은 상**과 그 Li:P 를 (전해질, 전압, 양극) 별로 뽑는다.

    §2 가설 카드의 1·2·4 번(*"저전압엔 P 가 PS4 에 갇혀 있다가 전압이 오르며 풀려나고,
    풀려난 양이 늘어 Nd 이득이 커진다"*)을 **산물로 직접 검사**하는 자리다.
    공급(풀려난 P 의 양)이 느는지, 아니면 **받아 줄 방의 Li 값이 내려가는지**를 가른다.

    입력은 `cei_x_scan_panels.csv` 꼴 — cathode·electrolyte·voltage_V·x_atomic_frac·
    is_minimum·reaction 열. `is_minimum` 이 참인 행만 본다.

    rung = 그 조건에서 **P 를 받은 상 중 Li/P 가 가장 큰 값** = 아직 살아 있는
    가장 비싼 방. 여러 상이 P 를 나눠 가질 수 있으므로 min·max 를 둘 다 남긴다.

    ⛔ 이 함수가 못 하는 것
      · **최소 꺾임 하나만** 본다. 나머지 꺾임은 안 본다 (Fig. 2 와 같은 한정).
      · 계수를 안 본다 — "P 가 몇 mol 갔나" 가 아니라 "어느 상으로 갔나" 다.
        그래서 *공급량*을 직접 재지 못한다. 방의 Li 값만 잰다.
      · 끝점(x=0/1) 행은 **세지 않고 이름으로 남긴다** (자체분해라 계면 산물이 아니다).
      · 어느 상이 실제로 생기는지는 hull 이 정한다 — 이 함수는 읽기만 한다.
    """
    import csv as _csv
    rows, skipped = [], []
    with open(csv_path, encoding="utf-8") as fh:
        for r in _csv.DictReader(fh):
            if str(r.get("is_minimum", "")).strip() not in ("1", "True", "true"):
                continue
            try:
                x = float(r.get("x_atomic_frac", "nan"))
            except ValueError:
                x = None
            tag = f'{r["electrolyte"]}@{r["voltage_V"]}V/{r["cathode"]}'
            if is_endpoint(x, r.get("reaction", "")):
                skipped.append(tag)
                continue
            hosts = []
            for f in rhs_products(r.get("reaction", "")):
                c = parse_formula(f)
                nP = c.get(p_element, 0.0)
                if nP <= 0:
                    continue
                hosts.append({
                    "formula": f,
                    "li_per_P": round(c.get(ladder_element, 0.0) / nP, 4),
                    "anion": ("P-O" if c.get("O", 0) > 0 else
                              "P-S" if c.get("S", 0) > 0 else
                              "P-Cl" if c.get("Cl", 0) > 0 else "P-only"),
                })
            rows.append({
                "electrolyte": r["electrolyte"], "cathode": r["cathode"],
                "voltage_V": float(r["voltage_V"]), "x_atomic_frac": x,
                "p_hosts": hosts,
                "rung_max_li_per_P": max((h["li_per_P"] for h in hosts), default=None),
                "rung_min_li_per_P": min((h["li_per_P"] for h in hosts), default=None),
                "has_P_S_host": any(h["anion"] == "P-S" for h in hosts),
            })
    rows.sort(key=lambda d: (d["electrolyte"], d["voltage_V"], d["cathode"]))
    by_ev = {}
    for d in rows:
        k = f'{d["electrolyte"]}@{d["voltage_V"]:g}'
        b = by_ev.setdefault(k, {"n_cathodes": 0, "rung_max": None,
                                 "cathodes_with_P_S_host": []})
        b["n_cathodes"] += 1
        if d["rung_max_li_per_P"] is not None:
            b["rung_max"] = (d["rung_max_li_per_P"] if b["rung_max"] is None
                             else max(b["rung_max"], d["rung_max_li_per_P"]))
        if d["has_P_S_host"]:
            b["cathodes_with_P_S_host"].append(d["cathode"])
    import datetime as _dt
    return {"generated_by": "tools/oxidation/interface_reactivity_v2.py --p_host_ladder",
            "generated_at": _dt.date.today().isoformat(),
            "method": ("최소 kink 반응식의 우변에서 P 를 포함한 상을 뽑고 그 상의 Li:P 를 센다. "
                       "rung = 그 조건에서 가장 큰 Li/P (아직 살아 있는 가장 비싼 방). "
                       "MP·pymatgen 을 안 쓴다 — 이미 기록된 반응식 문자열만 읽는 후처리다."),
            "source_csv": str(csv_path), "n_conditions": len(rows),
            "endpoint_excluded": sorted(skipped), "rows": rows,
            "by_electrolyte_voltage": by_ev,
            "⛔": "최소 꺾임 하나만 본다 (Fig. 2 와 같은 한정). 계수를 안 보므로 "
                 "'풀려난 P 의 양' 이 아니라 '어느 상이 P 를 받았나' 를 잰다. "
                 "끝점 행은 endpoint_excluded 로 뺐다."}


TM_DEFAULT = ("Co", "Ni", "Mn")

def _rxn_side_terms(side: str):
    """반응식 한쪽 → [(계수, 화학식, {원소:개수})]. 못 읽는 항은 조용히 버리지 않고 건너뛴다."""
    out = []
    for t in side.split("+"):
        m = re.match(r"^\s*([0-9]*\.?[0-9]+)?\s*([A-Za-z0-9().]+)\s*$", t)
        if not m:
            continue
        out.append((float(m.group(1)) if m.group(1) else 1.0, m.group(2),
                    parse_formula(m.group(2))))
    return out


#: ⛔ 게이트 셋 — 2026-09-18 에 **결과를 보기 전에** 박았고 2026-09-21 라운드에서 동결했다
#:   (db/properties/cei_protection_allcells_prereg_2026_09_21.json §3).
#:   통과 열이 적다고 이 수를 풀지 않는다 — 풀면 사전등록이 죽고 그때까지의 판정도 같이 죽는다.
P_CAPTURE_DX_MAX = 0.05


def p_capture(jsonl_path, dopant="Nd", tms=TM_DEFAULT, dx_max=P_CAPTURE_DX_MAX,
              doped_prefix="ndP", control_prefix="liMatch"):
    """양극 TM 보호율 표 — 도핑계와 **Li-맞춤 대조**를 짝지어 읽는다.

        보호율(실측) = 1 − (도핑계 TM-인산염 몫) / (대조 TM-인산염 몫)
        TM-인산염 몫 = (산물 중 TM-P-O 상이 가져간 TM) / (좌변 양극이 내놓은 TM 전량)
        k(실측)      = (Nd 인산염 산물의 P) / (그 산물의 Nd)

    게이트 셋(위 상수·아래 판정)은 결과를 보기 전에 정해진 것이고 여기서 바꾸지 않는다.
      G1 |Δmixing_x| ≤ 0.05   — 최소 꺾임이 다른 혼합비면 분모가 같은 양이 아니다
      G2 티오인산염(P–S, 무산소) 산물이 있으면 무효 — 보호가 아니라 다른 손해다
      G3 끝점(min_kink_at_endpoint) 제외 — 상대가 반응식에 안 들어갔다

    ⛔ 이 함수가 못 하는 것
      · **속도·두께·연속성** — 전부 0 K hull 열역학이다.
      · **최소 꺾임 하나만** 본다 (전 혼합범위는 x-스캔이 따로 본다).
      · 탈락 행을 **버리지 않는다** — `gate_pass=False` 로 남기고 사유를 적는다.
      · 도핑계와 대조의 짝이 없으면 그 칸은 아예 안 만든다(조용한 결측이 되지 않게 이름을 남긴다).
    """
    rows, unpaired = {}, []
    with open(jsonl_path, encoding="utf-8") as fh:
        for ln in fh:
            ln = ln.strip()
            if not ln:
                continue
            r = json.loads(ln)
            if "error" in r or "by_voltage" not in r:
                continue
            rows[(r["species"], r["cathode"])] = r

    def cell_metrics(rec, V):
        c = (rec.get("by_voltage") or {}).get(V)
        if not c or "->" not in (c.get("reaction") or ""):
            return None
        lhs, rhs = c["reaction"].split("->", 1)
        L, R = _rxn_side_terms(lhs), _rxn_side_terms(rhs)
        tm_lhs = sum(n * sum(k.get(x, 0.0) for x in tms) for n, _, k in L)
        p_lhs = sum(n * k.get("P", 0.0) for n, _, k in L)
        nd_lhs = sum(n * k.get(dopant, 0.0) for n, _, k in L)
        tm_phos, nd_p, nd_in_p, thio, phases = 0.0, 0.0, 0.0, [], []
        for n, f, k in R:
            tm, p, o, sf = (sum(k.get(x, 0.0) for x in tms), k.get("P", 0.0),
                            k.get("O", 0.0), k.get("S", 0.0))
            if p > 0 and tm > 0:
                tm_phos += n * tm
            if p > 0 and k.get(dopant, 0.0) > 0:
                nd_p += n * p; nd_in_p += n * k[dopant]; phases.append(f)
            if p > 0 and sf > 0 and o == 0:
                thio.append(f)
        return {"mixing_x": c.get("mixing_x"), "endpoint": bool(c.get("min_kink_at_endpoint")),
                "tm_lhs": tm_lhs, "p_lhs": p_lhs, "nd_lhs": nd_lhs,
                "tm_phosphate": tm_phos, "nd_P": nd_p, "nd_in_P": nd_in_p,
                "thiophosphate": thio, "nd_phases": phases, "reaction": c["reaction"]}

    doped = sorted(sp for sp, _ in rows if sp.startswith(doped_prefix))
    out = []
    for sp in dict.fromkeys(doped):
        ctrl = control_prefix + sp[len(doped_prefix):]
        #: ⛔ x 는 **라벨에서 뽑지 않는다**. 2026-09-21 에 `int("002")/1000 = 0.002` 로
        #   10 배 작게 들어갔고, 오류 없이 그럴듯한 숫자가 나와 식 대조가 통째로 틀렸다
        #   (kb/methodology/silent_wrong_path_2026_09_13.md 와 같은 모양).
        #   ⇒ **조성식에서 Nd 개수를 읽는다.** 라벨은 대조용으로만 쓴다.
        _any = next((rows[k] for k in rows if k[0] == sp), None)
        x_nd = parse_formula((_any or {}).get("formula", "")).get(dopant)
        if x_nd is None:
            unpaired.append(f"{sp} (조성식에서 {dopant} 를 못 읽었다 — 칸을 만들지 않는다)")
            continue
        _lab = sp[len(doped_prefix):]
        if _lab.isdigit() and abs(x_nd - int(_lab) / 100.0) > 1e-6:
            unpaired.append(f"{sp} (라벨 x={int(_lab)/100:g} 과 조성식 x={x_nd:g} 가 다르다)")
        for (s2, cat) in sorted(k for k in rows if k[0] == sp):
            if (ctrl, cat) not in rows:
                unpaired.append(f"{sp}@{cat} (대조 {ctrl} 없음)")
                continue
            d_rec, c_rec = rows[(sp, cat)], rows[(ctrl, cat)]
            for V in sorted(d_rec["by_voltage"]):
                d, c = cell_metrics(d_rec, V), cell_metrics(c_rec, V)
                if d is None or c is None:
                    continue
                fail = []
                if d["endpoint"] or c["endpoint"]:
                    fail.append("endpoint")
                if d["mixing_x"] is None or c["mixing_x"] is None:
                    fail.append("mixing_x 없음")
                else:
                    dx = abs(d["mixing_x"] - c["mixing_x"])
                    if dx > dx_max:
                        fail.append(f"dx={dx:.3f}>{dx_max}")
                if d["thiophosphate"]:
                    fail.append("thiophosphate:" + ",".join(d["thiophosphate"]))
                if d["tm_lhs"] <= 0 or c["tm_lhs"] <= 0:
                    fail.append("자체분해(좌변 양극 없음)")
                share_d = d["tm_phosphate"] / d["tm_lhs"] if d["tm_lhs"] > 0 else None
                share_c = c["tm_phosphate"] / c["tm_lhs"] if c["tm_lhs"] > 0 else None
                #: ⛔ share_d 가 None 이면(좌변 양극 없음 = 자체분해) 보호율은 **없는 값**이다.
                #   0 으로 그리지 않는다 (CLAUDE.md — 없는 값을 0 으로 그리지 않는다).
                prot = ((1 - share_d / share_c)
                        if (share_d is not None and share_c) and share_c > 0 else None)
                out.append({
                    "cathode": cat, "voltage_V": float(V), "x_Nd": x_nd,
                    "species": sp, "control": ctrl,
                    "mixing_x": d["mixing_x"], "mixing_x_control": c["mixing_x"],
                    "delta_x": (None if d["mixing_x"] is None or c["mixing_x"] is None
                                else round(abs(d["mixing_x"] - c["mixing_x"]), 6)),
                    "tm_phosphate_share": None if share_d is None else round(share_d, 6),
                    "tm_phosphate_share_control": None if share_c is None else round(share_c, 6),
                    "protection_observed": None if prot is None else round(prot, 6),
                    "P_taken_by_Nd": (round(d["nd_P"] / d["p_lhs"], 6) if d["p_lhs"] > 0 else None),
                    "k_observed": (round(d["nd_P"] / d["nd_in_P"], 4) if d["nd_in_P"] > 0 else None),
                    "nd_phases": "|".join(d["nd_phases"]),
                    "P_to_thiophosphate": "|".join(d["thiophosphate"]),
                    "gate_pass": not fail,
                    "gate_fail_reason": ";".join(fail)})
    out.sort(key=lambda d: (d["cathode"], d["voltage_V"], d["x_Nd"] or 0))
    cols = {}
    for r in out:
        cols.setdefault((r["cathode"], r["voltage_V"]), []).append(r["gate_pass"])
    full = sorted(k for k, v in cols.items() if v and all(v))
    return {"source_jsonl": str(jsonl_path), "n_cells": len(out),
            "n_pass": sum(1 for r in out if r["gate_pass"]),
            "n_fail": sum(1 for r in out if not r["gate_pass"]),
            "n_columns": len(cols), "full_pass_columns": [f"{c}@{v:.2f}V" for c, v in full],
            "unpaired": sorted(set(unpaired)),
            "gates_frozen": {"G1_dx_max": dx_max, "G2": "티오인산염(P-S, 무산소) 산물 무효",
                             "G3": "끝점 제외",
                             "⛔": "2026-09-18 사전등록 · 2026-09-21 동결. 통과 열이 적다고 풀지 않는다"},
            "rows": out}




def tm_fate(csv_path, tms=TM_DEFAULT):
    """양극의 전이금속이 **어디로 가는가** — 인산염 / 황화물 / 그 밖.

    §2 의 남은 물음에 답하려는 것이다: *"Nd 가 없으면 양극 금속이 인산염으로
    끌려 들어가는가"*. 계면 반응식은 조건마다 혼합비 x 가 달라서 계수를 가로로
    비교하면 안 되므로, **좌변 양극이 가진 TM 을 분모로 정규화**한다:

        share = (산물 중 그 갈래에 들어간 TM) / (좌변 양극이 내놓은 TM 전량)

    0~1 이고 x 에 무관하다. 좌변 양극 항이 없으면(자체분해) 그 행은 분모가 0 이라
    **세지 않고 이름으로 남긴다**.

    ⛔ 이 함수가 못 하는 것
      · 구조 불안정(균열·비정질화·변형)을 재지 않는다. **무엇이 소모되는지**만 읽는다.
      · 최소 꺾임 하나만 본다.
      · 황화물로 가는 것도 양극 소모다 — '인산염만 나쁘다' 는 뜻이 아니다.
      · 어느 쪽이 에너지상 유리한지는 말하지 않는다. 그건 교환에너지 계산이다.
    """
    import csv as _csv
    out, skipped = [], []
    with open(csv_path, encoding="utf-8") as fh:
        for r in _csv.DictReader(fh):
            if str(r.get("is_minimum", "")).strip() not in ("1", "True", "true"):
                continue
            rxn = r.get("reaction", "")
            if "->" not in rxn:
                continue
            tag = f'{r["electrolyte"]}@{r["voltage_V"]}V/{r["cathode"]}'
            lhs_tm = 0.0
            for t in rxn.split("->", 1)[0].split("+"):
                m = re.match(r"^\s*([0-9]*\.?[0-9]+)?\s*([A-Za-z0-9().]+)\s*$", t)
                if not m:
                    continue
                n = float(m.group(1)) if m.group(1) else 1.0
                c = parse_formula(m.group(2))
                lhs_tm += n * sum(c.get(x, 0.0) for x in tms)
            if lhs_tm <= 0:                      # 자체분해 — 분모가 없다
                skipped.append(tag)
                continue
            bins = {"phosphate": 0.0, "sulfide": 0.0, "other": 0.0}
            where = {"phosphate": [], "sulfide": [], "other": []}
            for t in rxn.split("->", 1)[1].split("+"):
                m = re.match(r"^\s*([0-9]*\.?[0-9]+)?\s*([A-Za-z0-9().]+)\s*$", t)
                if not m:
                    continue
                n = float(m.group(1)) if m.group(1) else 1.0
                f = m.group(2)
                c = parse_formula(f)
                tm = sum(c.get(x, 0.0) for x in tms)
                if tm <= 0:
                    continue
                k = ("phosphate" if c.get("P", 0) > 0 else
                     "sulfide" if c.get("S", 0) > 0 else "other")
                bins[k] += n * tm
                where[k].append(f)
            out.append({"electrolyte": r["electrolyte"], "cathode": r["cathode"],
                        "voltage_V": float(r["voltage_V"]),
                        "cathode_TM_total": round(lhs_tm, 6),
                        "share": {k: round(v / lhs_tm, 6) for k, v in bins.items()},
                        "phases": where,
                        "accounted": round(sum(bins.values()) / lhs_tm, 6)})
    out.sort(key=lambda d: (d["electrolyte"], d["voltage_V"], d["cathode"]))
    return {"source_csv": str(csv_path), "n_conditions": len(out),
            "self_decomposition_excluded": sorted(skipped), "rows": out,
            "⛔": "분모는 좌변 양극이 내놓은 TM 전량이다 (x 무관). 구조 불안정이 아니라 "
                 "소모 행선지를 읽는다. 황화물도 양극 소모다. 최소 꺾임 하나만 본다."}


def p_flux(csv_path, exchange, base="modelc", n_p_per_fu=None):
    """Fig. 1 의 Δ 를 **예측**해 본다 — 양 x 이득 / 원자수.

    가설: Nd 의 이득은 *"인산염 경로로 간 P 하나당 교환 이득"* x *"그런 P 가 몇 개냐"* 다.
    교환 이득(`exchange`)은 이미 쟀고 4.0 V 위에서 포화한다. 그러면 Δ 가 계속 커지는 것은
    **양**이 커져야 설명된다. 그 양을 여기서 센다.

        predicted_dE_per_atom = sum_over(P-수용상) n_P x |ΔE_exchange| / n_atoms(반응식)

    · 무도핑 반응식의 P 수용상을 쓴다 — Nd 가 **대신 가져갔을** P 다.
    · n_atoms 는 그 반응식 좌변의 총 원자수다 (Fig. 1 의 eV/atom 과 같은 분모).
    · 교환값이 없는 상은 **빼지 않고 세어 보고한다** (covered_P_frac) — 조용히 0 으로
      치면 예측이 낮게 나오고 그게 "안 맞는다" 로 읽힌다.

    ⛔ 이 함수가 못 하는 것
      · 이것은 **모형 예측**이지 hull 계산이 아니다. 맞으면 기전이 그럴듯하다는 뜻이고,
        틀리면 기전이 빠진 게 있다는 뜻이다. 어느 쪽도 hull 값을 대체하지 않는다.
      · Nd 가 실제로 그 P 를 전부 가져간다고 **가정**한다 (상한이다).
      · 최소 꺾임 하나만 본다.
    """
    import csv as _csv
    rows = []
    with open(csv_path, encoding="utf-8") as fh:
        for r in _csv.DictReader(fh):
            if (str(r.get("is_minimum", "")).strip() not in ("1", "True", "true")
                    or r["electrolyte"] != base or "->" not in r.get("reaction", "")):
                continue
            try:
                x = float(r.get("x_atomic_frac", "nan"))
            except ValueError:
                x = None
            if is_endpoint(x, r.get("reaction", "")):
                continue
            rxn = r["reaction"]
            n_atoms = 0.0
            for t in rxn.split("->", 1)[0].split("+"):
                m = re.match(r"^\s*([0-9]*\.?[0-9]+)?\s*([A-Za-z0-9().]+)\s*$", t)
                if not m:
                    continue
                n = float(m.group(1)) if m.group(1) else 1.0
                n_atoms += n * sum(parse_formula(m.group(2)).values())
            gain, p_tot, p_cov, hosts = 0.0, 0.0, 0.0, []
            for t in rxn.split("->", 1)[1].split("+"):
                m = re.match(r"^\s*([0-9]*\.?[0-9]+)?\s*([A-Za-z0-9().]+)\s*$", t)
                if not m:
                    continue
                n = float(m.group(1)) if m.group(1) else 1.0
                f = m.group(2)
                c = parse_formula(f)
                nP = n * c.get("P", 0.0)
                if nP <= 0 or c.get("O", 0) <= 0:      # 인산염만 (P–S·P–Cl 은 다른 경로다)
                    continue
                p_tot += nP
                hosts.append(f)
                if f in exchange:
                    p_cov += nP
                    gain += nP * max(0.0, -exchange[f])   # 음수(Nd 이김)만 이득이다
            rows.append({"cathode": r["cathode"], "voltage_V": float(r["voltage_V"]),
                         "n_atoms": round(n_atoms, 4),
                         "P_to_phosphate": round(p_tot, 6),
                         "P_per_atom": round(p_tot / n_atoms, 6) if n_atoms else None,
                         "covered_P_frac": round(p_cov / p_tot, 4) if p_tot else None,
                         "predicted_dE_per_atom": round(gain / n_atoms, 6) if n_atoms else None,
                         "hosts": hosts})
    rows.sort(key=lambda d: (d["voltage_V"], d["cathode"]))
    return {"source_csv": str(csv_path), "base_electrolyte": base, "rows": rows,
            "⛔": "모형 예측이다 (Nd 가 그 P 를 전부 가져간다고 가정 — 상한). "
                 "교환값 없는 상은 빼지 않고 covered_P_frac 으로 보고한다. 최소 꺾임만."}


def dopant_gap_floor(fate_json, gap_json, dopant="Nd"):
    """전압마다 **hull 이 도펀트에 배정한 상**들의 참조갭을 붙이고 최솟값을 낸다.

    왜 (2026-09-17): Fig 2 는 *"전압이 오르면 Nd 가 경쟁하는 상대가 바뀐다"* 까지만
      말할 수 있다 (pairwise 해상도 한계, D-2026-09-17-pairwise-exchange-resolution-limit).
      그 다음 질문 — *"바뀐 상대가 전자를 막느냐"* — 는 교환에너지가 아니라
      **hull 이 실제로 고른 상의 갭**으로 답한다. 이 함수가 그 둘을 잇는다.

    ⛔⛔ 이 함수가 **못 하는 것 — 여기가 제일 중요하다**:
      · **"CEI 가 절연이다" 를 말하지 않는다.** 전자 누설의 병목은 *산물 전체* 중
        최소 갭이고, 이건 **도펀트 함유 상만** 본다. Li3PO4·전이금속 인산염·S 등
        나머지 산물은 여기 안 들어간다. 섞어 읽으면 과대주장이다.
      · 갭은 **MP PBE 참조값**이다 — 우리 계산이 아니다 (§C 가 그걸 잰다).
        Nd 함유 상은 4f 배치 때문에 **하한**이고, PBE 자체가 30-50% 과소다.
      · 상이 여럿일 때 최솟값을 내지만 **부피분율은 모른다** — 미량상이 병목처럼
        보일 수 있다.
    """
    fate = json.load(open(fate_json, encoding="utf-8"))
    gj = json.load(open(gap_json, encoding="utf-8"))
    gaps = {k: v.get("band_gap_MP_eV") for k, v in (gj.get("matched") or {}).items()
            if v.get("matched") is not None}
    by_v, unknown = {}, set()
    for r in fate.get("rows", []):
        v = r.get("voltage_V")
        d = by_v.setdefault(v, {"phases": {}, "n_conditions": 0})
        d["n_conditions"] += 1
        for ph in r.get("phases", []):
            f = ph.get("formula")
            g = gaps.get(f)
            if g is None:
                unknown.add(f)
            e = d["phases"].setdefault(f, {"formula": f, "n": 0,
                                           "channel": ph.get("channel"),
                                           "gap_ref_eV": g})
            e["n"] += 1
    out = {}
    for v in sorted(by_v, key=lambda x: (x is None, x)):
        ph = by_v[v]["phases"]
        known = [e["gap_ref_eV"] for e in ph.values() if e["gap_ref_eV"] is not None]
        miss = sorted(f for f, e in ph.items() if e["gap_ref_eV"] is None)
        out[str(v)] = {
            "n_conditions": by_v[v]["n_conditions"],
            "phases": sorted(ph.values(), key=lambda e: -e["n"]),
            # ⛔ 결측이 하나라도 있으면 최솟값을 **내지 않는다** — 모르는 상이 더
            #   좁을 수 있으므로 "아는 것 중 최소" 는 바닥이 아니다.
            "min_gap_ref_eV": (min(known) if known and not miss else None),
            "min_gap_phase": (min(ph.values(), key=lambda e: e["gap_ref_eV"])["formula"]
                              if known and not miss else None),
            "GAP_UNKNOWN_phases": miss or None}
    return {"dopant": dopant, "fate_source": fate_json, "gap_source": gap_json,
            "by_voltage": out,
            "GAP_REF_missing": sorted(unknown) or None,
            "NOT_A_CLAIM_ABOUT":
                "CEI 전체의 전자 절연성. 병목은 **산물 전체 중 최소 갭**이고 이 표는 "
                "도펀트 함유 상만 본다. 갭은 MP PBE 참조값(Nd 상은 하한)이다."}


# ── x = 0.02 화면 전환 판정 (2026-09-28) ─────────────────────────────────────
#: 개정문 db/properties/cathode_cei_x002_amendment_2026_09_28.json §3 — **실행 전에 박았다.**
#:   값을 보고 아래 수를 고치지 않는다 (고치면 사전등록이 죽는다).
X002_AMENDMENT = "db/properties/cathode_cei_x002_amendment_2026_09_28.json"
X002_BASE = "modelc"
X002_SITES = {
    "Li": {"x": 0.02, "P_fu": 1.00, "nd": "nd_li_002", "o": "o_only_003",
           "both": "ndo_li_002", "lim_nd": "lim_li_002"},
    "P": {"x": 0.02, "P_fu": 0.98, "nd": "nd_p_002", "o": "o_only_003",
          "both": "nd_p_002_asused", "lim_nd": "lim_p_002", "lim_both": "lim_p_002_asused"},
    "Li_x020": {"x": 0.20, "P_fu": 1.00, "nd": "nd_only", "o": "o_only_03",
                "both": "modelc_nd", "lim_nd": "lim_li_020"},
}
#: G1 — |Δ(x=0.20) − 10·Δ(x=0.02)| (09-19 S1 과 같은 문턱)
X002_G1_TOL = 0.010
#: G2 — 가산성 잔차. x=0.20 의 사전등록 문턱 0.010 을 농도비(0.02/0.20)만큼 줄였다.
X002_G2_TOL = {0.02: 0.0010, 0.20: 0.010}
#: 이 캠페인이 '유의' 로 부르는 폭 — |Δ| 가 이 안이면 크기를 인용하지 않는다 (부호만).
X002_BAND = 0.010
#: G4 — Nd 가 가져갈 수 있는 P 의 상한 계수 (NdP5O14 의 P/Nd = 5).
X002_K_MAX = 5


def _x002_cells(res, labels, base=X002_BASE):
    """base 와 labels 가 **모두** 값이 있고 끝점이 아닌 (양극, 전압) 칸.

    ⚠ 끝점 판정이 None(판정 불가)인 칸도 뺀다 — '아니다' 가 확인된 칸만 쓴다.
    ⚠ 조성마다 유효칸이 다르므로 **비교할 조성 묶음마다** 칸을 새로 잡는다(09-19 공통기준 규약).
    """
    out = []
    for cat, cd in res.items():
        deg_all = cd.get("endpoint_degenerate") or {}
        for V, row in (cd.get("by_voltage") or {}).items():
            deg = deg_all.get(V) or {}
            if all(row.get(l) is not None and deg.get(l) is False for l in (base, *labels)):
                out.append((cat, V))
    return out


def _x002_d(res, cell, lab, ref):
    c, V = cell
    return res[c]["by_voltage"][V][lab] - res[c]["by_voltage"][V][ref]


def _x002_mean(res, cells, lab, ref=X002_BASE):
    """Δ = E(lab) − E(ref) 의 칸 평균. **양수 = 덜 반응**. 칸이 없으면 None (0 이 아니다)."""
    if not cells:
        return None
    return sum(_x002_d(res, c, lab, ref) for c in cells) / len(cells)


def _x002_by_v(res, cells, lab, ref=X002_BASE):
    by = {}
    for c in cells:
        by.setdefault(c[1], []).append(_x002_d(res, c, lab, ref))
    return {V: round(sum(v) / len(v), 6)
            for V, v in sorted(by.items(), key=lambda t: float(t[0]))}


def x002_p_share(rxn, dopant="Nd", tms=TM_DEFAULT):
    """반응식 → 좌변 전해질의 P 가 **어느 방**으로 갔나 (몫, 합 ≈ 1). 못 읽으면 None.

    방 다섯: 도펀트 인산염 · 전이금속 인산염 · Li 인산염 · 티오인산염(P–S, 무산소) · 기타(PCl5·P2O5·P).
    ⚠ LiNd(PO3)4 처럼 Li 와 Nd 를 같이 품은 상은 **도펀트 인산염**으로 센다 (도펀트를 먼저 본다).
    ⚠ 이 함수가 못 하는 것: 끝점(자체분해) 여부를 모른다 — 호출부가 끝점 칸을 먼저 뺀다.
    """
    if not rxn or "->" not in rxn:
        return None
    lhs, rhs = rxn.split("->", 1)
    L, R = _rxn_side_terms(lhs), _rxn_side_terms(rhs)
    p_lhs = sum(n * k.get("P", 0.0) for n, _, k in L)
    if p_lhs <= 0:
        return None
    acc = dict.fromkeys(("dopant_phosphate", "tm_phosphate", "li_phosphate",
                         "thiophosphate", "other"), 0.0)
    for n, f, k in R:
        p = k.get("P", 0.0)
        if p <= 0:
            continue
        has_o = k.get("O", 0.0) > 0
        if has_o and k.get(dopant, 0.0) > 0:
            acc["dopant_phosphate"] += n * p
        elif has_o and any(k.get(t, 0.0) > 0 for t in tms):
            acc["tm_phosphate"] += n * p
        elif has_o and k.get("Li", 0.0) > 0:
            acc["li_phosphate"] += n * p
        elif k.get("S", 0.0) > 0 and not has_o:
            acc["thiophosphate"] += n * p
        else:
            acc["other"] += n * p
    out = {k: round(v / p_lhs, 6) for k, v in acc.items()}
    out["sum"] = round(sum(acc.values()) / p_lhs, 6)
    out["dopant_products"] = [f"{n:g} {f}" for n, f, k in R if k.get(dopant, 0.0) > 0]
    return out


def x002_esw_edges(esw_results):
    """ESW 원장 results → 조성별 {산화 onset, 환원 쪽 교환 0 첫 경계, 첫 방출 반응}.

    ⛔ 환원 쪽은 `reduction_limit_V` 필드를 **쓰지 않는다** — 그 값은 '아직 Li 를 흡수하는 마지막 단계'
      를 집는 계통 오류다 (HZ-esw-reduction-limit-label). profile 에서 evolution_Li == 0 인 첫 경계를 읽는다.
    """
    out = {}
    for lab, r in (esw_results or {}).items():
        prof = sorted(r.get("profile") or [], key=lambda e: e["V_vs_Li"])
        red = next((e["V_vs_Li"] for e in prof if abs(e["evolution_Li"]) < 1e-6), None)
        out[lab] = {"composition": r.get("composition"),
                    "oxidation_onset_V": r.get("oxidation_limit_V"),
                    "reduction_edge_V_zero_exchange": red,
                    "oxidation_onset_rxn": r.get("oxidation_onset_rxn"),
                    "neutral_rxn": r.get("neutral_rxn")}
    return out


def _x002_rhs_has(rxn, formula):
    """반응식 **오른쪽**에 그 화학식이 산물로 있나 (부분문자열이 아니라 항 단위 — Li2S ≠ Li2SO4)."""
    if not rxn or "->" not in rxn:
        return False
    return any(f == formula for _, f, _ in _rxn_side_terms(rxn.split("->", 1)[1]))


def x002_verdicts(results, esw=None, repro=None):
    """x = 0.02 화면 전환의 판정 G1·G2·G4(+G3·G5 관찰) — **이미 나온 결과 JSON 만** 읽는다 (MP 불필요).

    results : interface 실행의 `results` (양극 → by_voltage · reactions · endpoint_degenerate)
    esw     : ESW 실행의 `results` (없으면 G3 을 '자료 없음' 으로 둔다 — 통과로 세지 않는다)
    repro   : interface 실행의 `reproduce_check` (G0 — 도구가 이미 판정했다, 여기선 옮겨 적기만 한다)

    ⛔ 이 함수가 못 하는 것
      · 문턱을 고르지 않는다 — 위 X002_* 상수(개정문 §3)만 쓴다.
      · 조성이 빠지면 **판정하지 않는다** (빠진 조성 이름을 적고 끝낸다 — 0 으로 채우지 않는다).
      · 계면 반응의 **절대값**을 내지 않는다 — 전부 modelc 기준 Δ 다 (1저자 인용정책).
      · 속도·두께·연속성·부동태를 말하지 않는다 (0 K hull).
    """
    labels = set()
    for cd in results.values():
        for row in (cd.get("by_voltage") or {}).values():
            labels |= set(row)
    need = {X002_BASE} | {v for s in X002_SITES.values()
                          for k, v in s.items() if isinstance(v, str)}
    missing = sorted(need - labels)
    out = {"schema": "cei_x002_verdicts/v1", "amendment": X002_AMENDMENT,
           "base": X002_BASE, "missing_labels": missing,
           "G0_reproduce": ({"verdict": repro.get("verdict"), "ok": repro.get("ok"),
                             "max_abs_delta": repro.get("max_abs_delta"),
                             "n_compared": repro.get("n_compared")} if repro else None)}
    if missing:
        out["⛔"] = f"조성이 빠졌다 {missing} — 판정하지 않는다 (0 으로 채우지 않는다)"
        return out

    sites = {}
    for name, s in X002_SITES.items():
        cells = _x002_cells(results, [s["nd"], s["o"], s["both"]])
        d = {k: _x002_mean(results, cells, s[k]) for k in ("nd", "o", "both")}
        resid = (d["nd"] + d["o"] - d["both"]) if cells else None
        by_v = {k: _x002_by_v(results, cells, s[k]) for k in ("nd", "o", "both")}
        tol = X002_G2_TOL[s["x"]]
        lim = {}
        for key in ("nd", "both"):
            lk = s.get("lim_" + key)
            if not lk:
                continue
            cl = _x002_cells(results, [s[key], lk])
            lim[key] = {"pair": [s[key], lk], "n_cells": len(cl),
                        "nd_term_by_V_eV_per_atom": _x002_by_v(results, cl, s[key], ref=lk)}
        sites[name] = {
            "x": s["x"], "labels": {k: s[k] for k in ("nd", "o", "both")},
            "n_common_cells": len(cells),
            "delta_mean_eV_per_atom": {k: (round(v, 6) if v is not None else None) for k, v in d.items()},
            "delta_by_V": by_v,
            "G2_additivity": {"residual_mean": (round(resid, 6) if resid is not None else None),
                              "tol": tol,
                              "pass": (abs(resid) <= tol) if resid is not None else None},
            "within_resolution_band": ((abs(d["both"]) < X002_BAND) if d["both"] is not None else None),
            "li_matched": lim}
    out["sites"] = sites

    lin = {}
    for key in ("both", "o", "nd"):
        a, b = X002_SITES["Li_x020"][key], X002_SITES["Li"][key]
        cl = _x002_cells(results, [a, b])
        da, db = _x002_mean(results, cl, a), _x002_mean(results, cl, b)
        r = (da - 10 * db) if cl else None
        lin[key] = {"pair": [a, b], "n_cells": len(cl),
                    "delta_x020": (round(da, 6) if da is not None else None),
                    "delta_x002": (round(db, 6) if db is not None else None),
                    "residual": (round(r, 6) if r is not None else None),
                    "pass": (abs(r) <= X002_G1_TOL) if r is not None else None,
                    "gated": key in ("both", "o")}
    out["G1_linearity"] = lin

    shares, g4_bad = {}, []
    for name, s in X002_SITES.items():
        bound = X002_K_MAX * s["x"] / s["P_fu"] + 1e-6
        for lab in (s["nd"], s["both"]):
            for cat, cd in results.items():
                for V, rx in (cd.get("reactions") or {}).items():
                    if (cd.get("endpoint_degenerate") or {}).get(V, {}).get(lab) is not False:
                        continue
                    sh = x002_p_share(rx.get(lab))
                    if sh is None:
                        continue
                    shares.setdefault(lab, {}).setdefault(cat, {})[V] = sh
                    if sh["dopant_phosphate"] > bound:
                        # ⚠ 사후 진단 (2026-09-28 첫 실행에서 9 건) — pymatgen 반응식 문자열은 계수가
                        #   **유효숫자 4 자리**다. 포화 칸(Nd 전량 → NdP5O14)이면 문자열 자체의 Nd 수지가
                        #   1e-4 쯤 어긋나고, 몫/상한이 정확히 그만큼 넘는다. 두 비가 같고 Nd 불균형이
                        #   반올림 폭(5e-4) 안이면 '문자열 반올림으로 설명됨' 이다. pass 판정은 안 바꾼다.
                        L_, R_ = (_rxn_side_terms(t) for t in rx.get(lab).split("->", 1))
                        ndl = sum(n * k.get("Nd", 0.0) for n, _, k in L_)
                        ndr = sum(n * k.get("Nd", 0.0) for n, _, k in R_)
                        r_nd = (ndr / ndl) if ndl > 0 else None
                        r_sh = sh["dopant_phosphate"] / (bound - 1e-6)
                        g4_bad.append({"label": lab, "cathode": cat, "V": V,
                                       "dopant_phosphate": sh["dopant_phosphate"],
                                       "bound": round(bound, 6),
                                       "nd_rhs_over_lhs": (round(r_nd, 6) if r_nd else None),
                                       "explained_by_string_rounding": bool(
                                           r_nd and abs(r_sh - r_nd) <= 1e-5 and abs(r_nd - 1) <= 5e-4)})
    for cat, cd in results.items():               # 무도핑 기준 — TM 이 방을 대는 몫
        for V, rx in (cd.get("reactions") or {}).items():
            if (cd.get("endpoint_degenerate") or {}).get(V, {}).get(X002_BASE) is False:
                sh = x002_p_share(rx.get(X002_BASE))
                if sh is not None:
                    shares.setdefault(X002_BASE, {}).setdefault(cat, {})[V] = sh
    out["p_share"] = shares
    out["G4_bound"] = {"k_max": X002_K_MAX, "pass": not g4_bad, "violations": g4_bad,
                       "n_unexplained": sum(1 for g in g4_bad if not g["explained_by_string_rounding"]),
                       "note": ("pass 는 사전등록 문구 그대로(상한 + 1e-6 절대)다. 반응식 문자열이 유효숫자 4 자리라 "
                                "포화 칸은 1e-4 쯤 넘을 수 있다 — explained_by_string_rounding 은 **사후 진단**이다 "
                                "(2026-09-28 첫 실행 9 건이 전부 이것이었다). n_unexplained > 0 이면 진짜 신호다.")}

    if esw is not None:
        edges = x002_esw_edges(esw)
        pred = {}
        for lab, want in (("ndo_li_002", 1.92), ("nd_li_002", 1.92), ("o_only_003", 2.14),
                          ("nd_p_002_asused", 1.92), ("nd_p_002", 1.92)):
            e = edges.get(lab)
            if not e or e["oxidation_onset_V"] is None:
                pred[lab] = {"predicted_V": want, "measured_V": None, "pass": None,
                             "note": "ESW 자료 없음 — 통과로 세지 않는다"}
                continue
            m = e["oxidation_onset_V"]
            nd10 = _x002_rhs_has(e.get("oxidation_onset_rxn"), "Nd10S19")
            # 전제: 중성 조합에 Nd2S3 와 Li2S 가 같이 있어야 1.92 V 유도가 선다 (O 단독은 전제 없음)
            premise = (want == 2.14 or (_x002_rhs_has(e.get("neutral_rxn"), "Nd2S3")
                                        and _x002_rhs_has(e.get("neutral_rxn"), "Li2S")))
            ok = abs(m - want) <= 0.005 and (want == 2.14 or nd10)
            pred[lab] = {"predicted_V": want, "measured_V": m,
                         "premise_holds": premise,
                         "pass": (ok if premise else None),
                         "note": (None if premise else "중성 조합에 Nd2S3 + Li2S 가 없다 — 전제 불성립 (틀림이 아니다)"),
                         "first_release_has_Nd10S19": nd10,
                         "reduction_edge_V": e["reduction_edge_V_zero_exchange"],
                         "reduction_pred_V": 1.717,
                         "reduction_pass": (abs(e["reduction_edge_V_zero_exchange"] - 1.717) <= 0.005
                                            if e["reduction_edge_V_zero_exchange"] is not None else None)}
        out["G3_esw"] = {"edges": edges, "predictions": pred,
                         "⚠": "P 자리는 중성 조합에 Nd2S3 + Li2S 가 없으면 예측의 전제가 안 선다 — 틀림이 아니라 전제 불성립으로 읽는다 (개정문 G3)."}
    else:
        out["G3_esw"] = None
    return out


# ── x = 0.10 곡률 확인 (2026-09-28) ──────────────────────────────────────────
#: 사전등록 db/properties/cathode_cei_x010_curvature_prereg_2026_09_28.json — **실행 전에 박았다.**
#:   x002 G1(선형성)은 원점(x = 0 → Δ = 0, 정의상)과 0.02 · 0.20 두 점이라 매끈한 곡률(2 차)은
#:   이미 묶여 있다. 못 보는 것은 **그 사이의 꺾임**(산물이 바뀌는 농도)이다. 가운데 x = 0.10 이
#:   두 점을 잇는 직선 위에 오나를 본다. 값을 보고 아래 수를 고치지 않는다.
#: ⛔ 같은 날 첫 초안은 09-19 '기울기 법칙'(β≈2)의 표본 밖 예측(GS)도 걸었다. **실행 전에 뺐다** —
#:   그 관계는 항등식이라(li_ledger_identity) 새 조성으로 반증될 수 없고, 통과해도 정보가 없다.
#:   대신 항등식 자체를 이 실행의 무결성 검사(GI)로 쓴다.
X010_PREREG = "db/properties/cathode_cei_x010_curvature_prereg_2026_09_28.json"
X010_BASE = "modelc"
X010_SITES = {"Li": {"x": (0.02, 0.10, 0.20), "labels": ("nd_li_002", "nd_li_010", "nd_only")},
              "P": {"x": (0.02, 0.10, 0.20), "labels": ("nd_p_002", "nd_p_010", "nd_p_020")}}
#: GC 허용폭 — 유의폭 0.010 을 농도비(0.10/0.20)로 줄였다 (x002 G2 축척 선례).
X010_CURV_TOL = 0.005


def x010_cell_residuals(results):
    """자리별로 칸마다 d(0.10) − 직선(0.02↔0.20) — |잔차| 큰 순. GC 의 칸별 정보와 결과 기록이 같이 쓴다.

    ⚠ 판정이 아니다 — GC 는 칸 **평균**으로 판정한다(사전등록). 이건 평균이 지우는 칸별 꺾임을 보이려는 것이다.
    """
    out = {}
    for site, s in X010_SITES.items():
        (x0, x1, x2), rows = s["x"], []
        w = (x1 - x0) / (x2 - x0)
        for c in _x002_cells(results, s["labels"]):
            d = [_x002_d(results, c, l, X010_BASE) for l in s["labels"]]
            rows.append({"cathode": c[0], "V": c[1], "residual": round(d[1] - (d[0] + w * (d[2] - d[0])), 6),
                         "delta": [round(v, 6) for v in d]})
        out[site] = sorted(rows, key=lambda r: (-abs(r["residual"]), r["cathode"], float(r["V"])))
    return out


def x010_verdicts(results, repro=None):
    """x = 0.10 곡률 판정 — **이미 나온 결과 JSON 만** 읽는다 (MP 불필요).

    GI 무결성: li_ledger_identity 가 이 실행 전체에서 통과해야 한다. 어기면 에너지나 반응식
       읽기가 틀린 것이라 GC 를 **판정하지 않는다** (값은 적는다).
    GC 곡률: 자리별로 base 와 세 농도가 모두 유효한 칸에서 Δ 평균을 내고, x = 0.10 값이
       0.02 · 0.20 두 점을 잇는 직선에서 벗어난 양 ≤ X010_CURV_TOL 이면 통과.
       칸별로 같은 양이 문턱을 넘는 칸 수도 적는다 (정보 — 평균이 칸끼리 상쇄된 꺾임을 지운다).
    G0 재현: 실행이 x002 파일과 대조한 결과를 옮긴다 (정보 — GC 는 **이 실행 안에서만** 빼므로
       MP 스냅샷이 움직여도 GC 는 유효하다).

    ⛔ 못 하는 것
      · 문턱을 고르지 않는다 — X010_CURV_TOL(사전등록)만 쓴다.
      · 조성이 빠지거나 칸이 0 이면 **판정하지 않는다** (pass=None · 이유를 적는다).
      · 점 하나라 0.02–0.10 · 0.10–0.20 **안쪽**의 꺾임은 못 본다 — 통과는 '0.10 에서 직선 위' 까지다.
      · 절대값을 내지 않는다 — 전부 modelc 기준 Δ 다 (1저자 인용정책). 인과를 말하지 않는다.
    """
    labels = set()
    for cd in results.values():
        for row in (cd.get("by_voltage") or {}).values():
            labels |= set(row)
    need = {X010_BASE, *(l for s in X010_SITES.values() for l in s["labels"])}
    miss = sorted(need - labels)
    out = {"schema": "x010_verdicts/v2", "prereg": X010_PREREG,
           "G0_reproduce": ({**{k: repro.get(k) for k in ("verdict", "max_abs_delta", "n_compared")},
                             "tol": repro.get("tol_eV_per_atom", repro.get("tol"))}
                            if isinstance(repro, dict) else None),
           "missing_labels": miss}
    if miss:
        out["⛔"] = f"조성이 빠졌다 {miss} — 판정하지 않는다 (0 으로 채우지 않는다)"
        return out
    gi = li_ledger_identity(results)
    cells_all = x010_cell_residuals(results)
    out["GI_identity"] = {k: gi[k] for k in ("pass", "n_pairs", "n_same_reaction", "max_abs_same",
                                             "prefactor_same_median", "n_changed_reaction",
                                             "n_violations", "n_rho_decreasing", "n_unreadable",
                                             "violations")}
    gc = {}
    for site, s in X010_SITES.items():
        cells = _x002_cells(results, s["labels"])
        if not cells:
            gc[site] = {"pass": None, "why": "세 농도가 모두 유효한 칸이 0 이다", "n_cells": 0}
            continue
        (x0, x1, x2) = s["x"]
        w = (x1 - x0) / (x2 - x0)
        m = [_x002_mean(results, cells, l) for l in s["labels"]]
        chord = m[0] + w * (m[2] - m[0])
        per = [r["residual"] for r in cells_all[site]]
        ok = abs(m[1] - chord) <= X010_CURV_TOL
        gc[site] = {"labels": list(s["labels"]), "n_cells": len(cells),
                    "delta_mean": [round(v, 6) for v in m], "chord_at_x010": round(chord, 6),
                    "residual": round(m[1] - chord, 6), "tol": X010_CURV_TOL,
                    "pass": ok if gi["pass"] is True else None,
                    "info_n_cells_over_tol": sum(abs(r) > X010_CURV_TOL for r in per),
                    "info_max_abs_cell_residual": round(max(abs(r) for r in per), 6),
                    "info_cells_over_tol": [r for r in cells_all[site] if abs(r["residual"]) > X010_CURV_TOL],
                    "info_x010_minus_5x_x002": round(m[1] - 5 * m[0], 6)}
        if gi["pass"] is not True:
            gc[site]["why"] = "GI(항등식 무결성)가 통과하지 않았다 — 판정하지 않는다 (값만 적는다)"
    out["GC_curvature"] = gc
    return out



# ── Li 맞춤 축 가산성 GA (2026-09-29) ─────────────────────────────────────────────
#: 사전등록 db/properties/cathode_cei_limatched_additivity_prereg_2026_09_29.json — **실행 전에 박았다.**
#:   값을 보고 아래 짝·문턱을 고치지 않는다 (고치면 사전등록이 죽는다).
GA_PREREG = "db/properties/cathode_cei_limatched_additivity_prereg_2026_09_29.json"
GA_BASE = "modelc"
GA_SITES = {
    "Li": {"nd": "nd_li_002", "o": "o_only_003", "both": "ndo_li_002",
           "lim_nd": "lim_li_002", "lim_both": "lim_li_002_o"},
    "P": {"nd": "nd_p_002", "o": "o_only_003", "both": "nd_p_002_asused",
          "lim_nd": "lim_p_002", "lim_both": "lim_p_002_asused"},
}
#: GA 문턱 — x002 G2(x = 0.02 가산성) 문턱을 **그대로** 쓴다. 새로 고르지 않는다
#:   (P 자리 Nd 항 두 판의 4.5 V 값을 x002 G5 에서 이미 봤다 — 문턱을 고를 자격이 없다).
GA_TOL = X002_G2_TOL[0.02]
#: 짝 검사의 조성 허용폭 (화학식 문자열 반올림)
GA_PAIR_TOL = 1e-6


def _ga_formula(results, label):
    """반응식 좌변에서 전해질(Cl 을 가진 항)의 조성을 읽는다 — 처음 읽히는 칸.
    못 읽으면 None 이다 (추측하지 않는다)."""
    for cd in results.values():
        for rxs in (cd.get("reactions") or {}).values():
            rx = (rxs or {}).get(label)
            if not rx or "->" not in rx:
                continue
            for term in rx.split("->")[0].split(" + "):
                toks = term.strip().split()
                if not toks:
                    continue
                comp = parse_formula(toks[-1])
                if comp.get("Cl", 0) > 0:
                    return comp
    return None


def ga_design_pairs(results, sites=None):
    """Li 맞춤 대조가 **설계대로 짝인가** — 원자료 반응식의 조성으로 직접 본다.

    lim_nd ↔ nd · lim_both ↔ both: Nd 만 빼고 Li · P · S · Cl · O 가 같다 · lim 쪽 Nd 0 · 짝 쪽 Nd > 0.
    both · o 는 O 가 있고 nd 는 O 가 없다.
    ⛔ 짝이 틀리면(라벨을 잘못 이었거나 조성을 잘못 넣었으면) GA 를 판정하지 않는다.
    """
    sites = sites or GA_SITES
    out = {}
    for site, s in sites.items():
        comp = {k: _ga_formula(results, lab) for k, lab in s.items()}
        probs = [f"{k}({s[k]}) 조성을 반응식에서 못 읽었다" for k, v in comp.items() if v is None]
        if not probs:
            for lim, par in (("lim_nd", "nd"), ("lim_both", "both")):
                a, b = comp[lim], comp[par]
                if a.get("Nd", 0) > GA_PAIR_TOL:
                    probs.append(f"{lim}({s[lim]}) 에 Nd 가 있다")
                if b.get("Nd", 0) <= GA_PAIR_TOL:
                    probs.append(f"{par}({s[par]}) 에 Nd 가 없다")
                for el in sorted((set(a) | set(b)) - {"Nd"}):
                    if abs(a.get(el, 0) - b.get(el, 0)) > GA_PAIR_TOL:
                        probs.append(f"{lim}({s[lim]}) ↔ {par}({s[par]}) 의 {el} 가 다르다 "
                                     f"({a.get(el, 0):g} vs {b.get(el, 0):g})")
            if comp["nd"].get("O", 0) > GA_PAIR_TOL:
                probs.append(f"nd({s['nd']}) 에 O 가 있다")
            for k in ("both", "o"):
                if comp[k].get("O", 0) <= GA_PAIR_TOL:
                    probs.append(f"{k}({s[k]}) 에 O 가 없다")
        out[site] = {"ok": not probs, "problems": probs,
                     "compositions": {s[k]: v for k, v in comp.items()}}
    return out


def ga_verdicts(results, repro=None, sites=None):
    """Li 맞춤 축 가산성 판정 — **이미 나온 결과 JSON 만** 읽는다 (MP 불필요).

    자리마다 base 와 다섯 조성(nd · o · both · lim_nd · lim_both)이 모두 유효한 칸(09-19 공통기준 규약)에서
      N0 = E(nd) − E(lim_nd)       O 없을 때, Li 를 맞춘 Nd 항
      N1 = E(both) − E(lim_both)   O 있을 때, Li 를 맞춘 Nd 항
      GA 잔차 = 칸 평균(N1 − N0) · |잔차| ≤ GA_TOL 이면 통과
      = Li 를 맞춘 축에서도 Nd 항이 O 에 기대지 않는다 = 두 효과가 Li 보정과 무관하게 더해진다.
    정보: R2 = 같은 칸의 E(nd) + E(o) − E(both) − E(base) (x002 G2 와 같은 양) ·
          R_O = [E(lim_both) − E(lim_nd)] − [E(o) − E(base)] (Li 가 모자란 상태의 O 항 − 기준 O 항).
          세 잔차는 R2 + GA + R_O = 0 으로 묶여 있다(대수) — R2 ≈ 0 이면 R_O ≈ −GA 라 따로 판정하지 않는다.
    짝 검사(design_pairs): 반응식 조성으로 대조가 설계대로 짝인지 본다. 틀리면 그 자리는 판정하지 않는다.
    G0 재현: 실행이 x002 파일과 대조한 결과를 옮긴다 (정보 — GA 는 **이 실행 안에서만** 뺀다).

    ⛔ 못 하는 것
      · 문턱을 고르지 않는다 — x002 G2 문턱(GA_TOL)만 쓴다.
      · 조성이 빠지거나 칸이 0 이면 **판정하지 않는다** (pass=None · 이유) — 0 으로 채우지 않는다.
      · x = 0.02 의 Δ 크기를 인용 가능하게 만들지 않는다 — 유의폭 안이라 부호·가산성만 쓴다 (x002 결정).
      · Nd 의 점유 자리 · 합성 가능성 · 전압 기울기 기전 · 절대 반응에너지를 말하지 않는다.
    """
    sites = sites or GA_SITES
    labels = set()
    for cd in results.values():
        for row in (cd.get("by_voltage") or {}).values():
            labels |= set(row)
    need = {GA_BASE, *(l for s in sites.values() for l in s.values())}
    miss = sorted(need - labels)
    out = {"schema": "ga_verdicts/v1", "prereg": GA_PREREG, "tol": GA_TOL,
           "G0_reproduce": ({**{k: repro.get(k) for k in ("verdict", "max_abs_delta", "n_compared")},
                             "tol": repro.get("tol_eV_per_atom", repro.get("tol"))}
                            if isinstance(repro, dict) else None),
           "missing_labels": miss}
    if miss:
        out["⛔"] = f"조성이 빠졌다 {miss} — 판정하지 않는다 (0 으로 채우지 않는다)"
        return out
    pairs = ga_design_pairs(results, sites)
    out["design_pairs"] = pairs
    ga = {}
    for site, s in sites.items():
        cells = _x002_cells(results, list(s.values()))
        if not pairs[site]["ok"]:
            ga[site] = {"pass": None, "n_cells": len(cells),
                        "why": "Li 맞춤 대조의 짝이 설계와 다르다 — 판정하지 않는다 (design_pairs 참조)"}
            continue
        if not cells:
            ga[site] = {"pass": None, "n_cells": 0, "why": "여섯 조성이 모두 유효한 칸이 0 이다"}
            continue
        per = []
        for cat, V in cells:
            row = results[cat]["by_voltage"][V]
            E = {k: row[lab] for k, lab in s.items()}
            base = row[GA_BASE]
            n0, n1 = E["nd"] - E["lim_nd"], E["both"] - E["lim_both"]
            per.append({"cathode": cat, "V": V, "N0": n0, "N1": n1, "r_ga": n1 - n0,
                        "r2": E["nd"] + E["o"] - E["both"] - base,
                        "r_o": (E["lim_both"] - E["lim_nd"]) - (E["o"] - base)})
        n = len(per)
        mean = {k: sum(r[k] for r in per) / n for k in ("N0", "N1", "r_ga", "r2", "r_o")}
        by_v = {}
        for r in per:
            by_v.setdefault(r["V"], []).append(r["r_ga"])
        over = sorted((r for r in per if abs(r["r_ga"]) > GA_TOL),
                      key=lambda r: (-abs(r["r_ga"]), r["cathode"], float(r["V"])))
        ga[site] = {"labels": dict(s), "n_cells": n,
                    "N0_mean": round(mean["N0"], 6), "N1_mean": round(mean["N1"], 6),
                    "residual": round(mean["r_ga"], 6), "tol": GA_TOL,
                    "pass": abs(mean["r_ga"]) <= GA_TOL,
                    "info_R2_same_cells": round(mean["r2"], 6),
                    "info_R_O": round(mean["r_o"], 6),
                    "info_by_V": {V: round(sum(v) / len(v), 6)
                                  for V, v in sorted(by_v.items(), key=lambda t: float(t[0]))},
                    "info_n_cells_over_tol": len(over),
                    "info_max_abs_cell_residual": round(max(abs(r["r_ga"]) for r in per), 6),
                    "info_cells_over_tol": [{"cathode": r["cathode"], "V": r["V"],
                                             "residual": round(r["r_ga"], 6)} for r in over]}
    out["GA_additivity"] = ga
    return out

def dopant_fate(csv_path, dopant="Nd"):
    """도펀트가 최소 꺾임에서 **어느 상으로 가는가** — 인산염 / 황산염 / 염화물 / 그 밖.

    왜 필요한가 (2026-09-17): 교환에너지(`cei_tm_exchange_*.json`)는 *"Nd 가 P 를
    잡으러 간다면 얼마나 이로운가"* 를 잰다. 그런데 **Nd 가 애초에 P 로 안 갈 수도**
    있다 — LiMnO2 계에서는 3.5 V 위 전 구간에서 **NdCl3** 로 간다. 그 조건에서는
    교환이 일어나지 않으므로 교환에너지가 적용되지 않는다.
    ⛔ 그 교환 계산의 chemsys 는 Co-Li-Mn-Nd-Ni-O-P 로 **Cl·S 가 빠져 있었다** —
      NdCl3·Nd2(SO4)3 채널을 구조적으로 볼 수 없었다. 이 함수가 그 사각지대를 메운다.

    ⛔ 못 하는 것: 최소 꺾임 하나만 본다. 왜 그 채널이 이기는지는 말하지 않는다
      (그건 Cl·S 를 넣은 hull 을 다시 풀어야 한다).
    """
    import csv as _csv
    rows, skipped = [], []
    with open(csv_path, encoding="utf-8") as fh:
        for r in _csv.DictReader(fh):
            if (str(r.get("is_minimum", "")).strip() not in ("1", "True", "true")
                    or "->" not in r.get("reaction", "")):
                continue
            try:
                x = float(r.get("x_atomic_frac", "nan"))
            except ValueError:
                x = None
            tag = f'{r["electrolyte"]}@{r["voltage_V"]}V/{r["cathode"]}'
            if is_endpoint(x, r.get("reaction", "")):
                skipped.append(tag)
                continue
            got = []
            for t in r["reaction"].split("->", 1)[1].split("+"):
                m = re.match(r"^\s*([0-9]*\.?[0-9]+)?\s*([A-Za-z0-9().]+)\s*$", t)
                if not m:
                    continue
                f = m.group(2)
                c = parse_formula(f)
                if c.get(dopant, 0) <= 0:
                    continue
                ch = ("phosphate" if c.get("P", 0) > 0 and c.get("O", 0) > 0 else
                      "sulfate" if c.get("S", 0) > 0 and c.get("O", 0) > 0 else
                      "chloride" if c.get("Cl", 0) > 0 else
                      "oxide" if c.get("O", 0) > 0 else
                      "sulfide" if c.get("S", 0) > 0 else "other")
                got.append({"formula": f, "channel": ch,
                            "n_dopant": round(
                                (float(m.group(1)) if m.group(1) else 1.0) * c[dopant], 6)})
            if not got:                 # 도펀트가 없는 전해질 — 물음의 대상이 아니다
                continue
            rows.append({"electrolyte": r["electrolyte"], "cathode": r["cathode"],
                         "voltage_V": float(r["voltage_V"]), "phases": got,
                         "channels": sorted({g["channel"] for g in got}),
                         "takes_P": any(g["channel"] == "phosphate" for g in got)})
    rows.sort(key=lambda d: (d["electrolyte"], d["voltage_V"], d["cathode"]))
    n = len(rows)
    return {"source_csv": str(csv_path), "dopant": dopant, "n_conditions": n,
            "takes_P_fraction": round(sum(r["takes_P"] for r in rows) / n, 4) if n else None,
            "endpoint_excluded": sorted(skipped), "rows": rows,
            "⛔": ("최소 꺾임 하나만. 도펀트가 인산염으로 안 가는 조건에서는 "
                  "교환에너지(cei_tm_exchange)가 적용되지 않는다 — 그 레코드의 chemsys 에는 "
                  "Cl·S 가 없어 이 채널들을 볼 수 없었다.")}


# ══════════════════════════════════════════════════════════════════════════════════════════════════
# cascade 묶음 3C 구조 받기 (2026-12-01 · 카드 db/properties/cascade_axes_bundle3c_space_estimand_2026_12_01.json §3b 순서_봉인 ① ·
#   결정 D-2026-12-01-cascade-bundle3c-space · 도구 사다리 '구조 받기는 기록기에 --fetch_structures 를 더한다')
#   --fetch_structures --seal <봉인 1 단계> --seal_sha256 <해시> --out_dir db/raw/cascade_axes_bundle3c_<날짜>
#   기준 물질 다섯 · 지도를 그릴 (구조가 필요한) 산물 · LiCl · LiBr · LiI 암염 판 (같은 MP 판 · GGA_GGA+U · 공간군 225 · 에너지 최저) 을
#   **한 실행**에 받는다 — 묶음 2 와 같은 호출 (get_entries_in_chemsys + thermo_types GGA_GGA+U) · 같은 부피 · 공간군 함수
#   (entry_volume_record · symprec 0.1) 로 묶음 2 기록과 대조한다.
#   ⛔ 못 하는 것: bvlain · 산화수 · 류 판정을 하지 않는다 (러너 --classify 몫) · 구조를 고치지 않는다 · 산물의 대조 실패는 U-struct 로
#      적기만 한다 (기준 물질 · 암염 판 · 카드와의 불일치는 거부) · urllib 길이 없다 (mp_api 만 — CLAUDE.md: 기본 UA 는 Cloudflare 403 ·
#      키 문제로 읽지 말 것) · 이어 받기 없음 (출력 폴더에 fetch_log.json 이 있으면 거부 — 한 실행).
# ══════════════════════════════════════════════════════════════════════════════════════════════════
B3C_FETCH_SCHEMA = "cascade_bundle3c_fetch/v1"
B3C_VOL_RTOL = 0.005          # 카드 §2 ⑤ '원자 부피가 기록과 0.5 % 넘게 다름'
B3C_SG_ID_SYMPREC = 0.1       # 묶음 2 기록 (entry_volume_record) 과 같은 판정
B3C_THERMO = ["GGA_GGA+U"]


def _b3c_runner():
    """tools/cascade/product_bvse_bvlain.py (카드 상수 · 해시 · 카드 파서 — 순수 함수만 쓴다)."""
    cd = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cascade")
    if cd not in sys.path:
        sys.path.insert(0, cd)
    import importlib
    return importlib.import_module("product_bvse_bvlain")


def _b3c_client(key):
    from mp_api.client import MPRester
    return MPRester(key)


def _b3c_sg(st, symprec):
    from pymatgen.symmetry.analyzer import SpacegroupAnalyzer
    a = SpacegroupAnalyzer(st, symprec=symprec)
    return a.get_space_group_symbol(), int(a.get_space_group_number())


def b3c_fetch(seal_path, seal_sha, out_dir, client=None, card_path=None, ledger_path=None, card_refs=None):
    """카드 §3b ① — (기록, rc). rc 0 = 다 받음 · 2 = 거부 (기록에 refused · ok 거짓). client = MP 대리 (selftest 는 가짜)."""
    B = _b3c_runner()
    from pathlib import Path as _P
    out_dir = _P(out_dir)
    log = {"schema": B3C_FETCH_SCHEMA, "tool": "tools/oxidation/interface_reactivity_v2.py --fetch_structures",
           "tool_sha256": B.sha256_file(os.path.abspath(__file__)), "seal": {"path": str(seal_path), "sha256": seal_sha},
           "started_utc": B.utc_now(), "host": __import__("platform").node(), "python": sys.executable,
           "thermo_types": B3C_THERMO, "items": [], "refused": [], "ok": False}
    for mod in ("pymatgen", "mp_api"):
        try:
            from importlib.metadata import version as _v
            log[mod] = _v(mod)
        except Exception:
            log[mod] = None
    if (out_dir / "fetch_log.json").exists():
        return {**log, "refused": ["fetch_log.json 이 이미 있다 — 구조 받기는 한 실행이다 (이어 받기 없음)"]}, 2
    try:
        raw = _P(seal_path).read_bytes()
    except OSError as ex:
        return {**log, "refused": [f"봉인 기록을 못 읽는다 ({ex})"]}, 2
    if B.sha256_bytes(raw) != seal_sha:
        return {**log, "refused": [f"봉인 기록 sha256 {B.sha256_bytes(raw)} ≠ 받은 값"]}, 2
    seal = json.loads(raw.decode("utf-8"))
    ref = []
    if seal.get("stage") != "stage1":
        ref.append(f"봉인 기록이 1 단계 판이 아니다 (stage {seal.get('stage')})")
    cp = _P(card_path or B.CARD)
    ct = cp.read_text(encoding="utf-8") if cp.is_file() else ""
    log["card_sha256"] = B.sha256_bytes(ct.encode("utf-8"))
    if log["card_sha256"] != (seal.get("card") or {}).get("sha256"):
        ref.append("카드 sha256 ≠ 봉인 (카드가 바뀌었다)")
    miss = B.card_check(ct)
    if miss:
        ref.append(f"카드에 없는 설정 조각 {miss[:3]}")
    if card_refs is None:
        card_refs, rp = B.parse_card_refs(json.loads(ct)) if ct else ([], ["카드 없음"])
        ref += rp
    seal_refs = [(r["name"], r["group"], r["mp_id"], r["spacegroup"], r.get("nsites_card")) for r in seal.get("refs") or []]
    if seal_refs != [(r["name"], r["group"], r["mp_id"], r["spacegroup"], r.get("nsites_card")) for r in card_refs]:
        ref.append("봉인의 기준 물질 (이름 · 무리 · mp-id · 공간군 · 자리 수) ≠ 카드 §4 G3")
    try:
        d = json.loads(_P(ledger_path or B.LEDGER).read_text(encoding="utf-8"))
        x = [y for y in d.get("decisions", []) if y.get("id") == B.DECISION]
        if not (len(x) == 1 and x[0].get("decision_state") == "active" and x[0].get("card") == B.CARD_REL):
            ref.append(f"결정 {B.DECISION} 이 active 가 아니거나 카드가 다르다")
    except (OSError, ValueError):
        ref.append("결정 원장을 못 읽는다")
    plan = seal.get("fetch_plan") or []
    if not plan:
        ref.append("봉인에 받기 계획 (fetch_plan) 이 없다")
    if ref:
        return {**log, "refused": ref}, 2
    if client is None:
        key = os.environ.get("MP_API_KEY") or os.environ.get("PMG_MAPI_KEY")
        if not key:
            return {**log, "refused": ["MP_API_KEY 가 환경에 없다"]}, 2
        client = _b3c_client(key)
    by_role = {r["name"]: r for r in card_refs}
    try:
        log["mp_db_version_before"] = client.get_database_version()
        cache, sgc = {}, {}

        def entries(chemsys):
            k = tuple(sorted(chemsys))
            if k not in cache:
                cache[k] = list(client.get_entries_in_chemsys(list(k), additional_criteria={"thermo_types": B3C_THERMO}))
            return cache[k]
        (out_dir / "structures").mkdir(parents=True, exist_ok=True)
        for it in plan:
            roles, f = list(it["roles"]), it["formula"]
            row = {"key": it.get("key"), "formula": f, "roles": roles, "request": it.get("request"), "recorded": it.get("recorded"),
                   "why": [], "verdict": None}
            es = entries(it["chemsys"])
            if "halide_rocksalt" in roles:
                cand = []
                for e in es:
                    if e.composition.reduced_formula != f or getattr(e, "structure", None) is None:
                        continue
                    sym, num = _b3c_sg(e.structure, B3C_SG_ID_SYMPREC)
                    if num == 225:
                        cand.append((float(e.energy_per_atom), _entry_id(e), e))
                cand.sort(key=lambda t: (t[0], t[1]))
                row["rocksalt_candidates"] = [{"entry_id": c[1], "energy_per_atom_eV": round(c[0], 6)} for c in cand]
                if not cand:
                    log["refused"].append(f"{f}: 같은 MP 판에 공간군 225 (Fm-3m) 엔트리가 없다 (암염 판 · 카드 개정 1 의 3)")
                    log["items"].append({**row, "verdict": "refused"})
                    continue
                e = cand[0][2]
                row["selection_rule"] = "reduced formula 같음 · 공간군 225 (symprec 0.1) · energy_per_atom 최저 (같으면 entry_id 순)"
            else:
                rq = it["request"]
                hit = [e for e in es if _entry_id(e) == rq["entry_id"]]
                if not hit:
                    hit = [e for e in es if str((getattr(e, "data", None) or {}).get("material_id")) == rq["material_id"]]
                if not hit:
                    new = None
                    try:
                        docs = client.materials.search(material_ids=[rq["material_id"]], fields=["material_id"])
                        new = str(getattr(docs[0], "material_id", None) or docs[0]["material_id"]) if docs else None
                    except Exception as ex:  # noqa: BLE001 — 못 받은 것을 사유로 남긴다
                        row["why"].append(f"materials.search 실패 ({type(ex).__name__})")
                    if new and new != rq["material_id"]:
                        row["id_migrated_to"] = new
                        hit = [e for e in es if str((getattr(e, "data", None) or {}).get("material_id")) == new]
                if len(hit) != 1:
                    row["why"].append(f"기록된 엔트리를 하나로 못 찾는다 ({len(hit)} 개)")
                    row["verdict"] = "U-struct"
                    if "ref" in roles:
                        log["refused"].append(f"기준 물질 {f}: 기록된 엔트리를 못 받는다")
                    log["items"].append(row)
                    continue
                e = hit[0]
            st = e.structure
            vr, w = entry_volume_record(e, sgc)
            if w:
                row["why"].append(w)
                row["verdict"] = "U-struct"
                if "ref" in roles or "halide_rocksalt" in roles:
                    log["refused"].append(f"{f}: {w}")
                log["items"].append(row)
                continue
            sym, num = _b3c_sg(st, B3C_SG_ID_SYMPREC)
            sym2, num2 = _b3c_sg(st, 0.01)
            mid = vr["material_id"]
            row["returned"] = {"material_id": mid, "entry_id": vr["entry_id"]}
            row["id_changed"] = bool(it.get("request") and (it["request"].get("material_id") != mid or it["request"].get("entry_id") != vr["entry_id"]))
            row["fetched"] = {"reduced_formula": vr["phase"], "spacegroup": vr["spacegroup"], "spacegroup_number": num,
                              "spacegroup_symprec_0.01": sym2, "nsites": vr["nsites"], "volume_per_atom_A3": vr["volume_per_atom_A3"],
                              "energy_per_atom_eV": vr["energy_per_atom_eV"], "is_ordered": bool(st.is_ordered)}
            chk = {"formula": vr["phase"] == f}
            rec = it.get("recorded")
            if rec:
                rel = abs(vr["volume_per_atom_A3"] - rec["volume_per_atom_A3"]) / rec["volume_per_atom_A3"]
                chk.update(spacegroup=vr["spacegroup"] == rec["spacegroup"], nsites=vr["nsites"] == rec["nsites"],
                           volume_rel_diff=rel, volume=rel <= B3C_VOL_RTOL + 1e-12)
            if "ref" in roles:
                cr = by_role.get(f) or {}
                chk.update(card_mp_id=(it["request"] or {}).get("material_id") == cr.get("mp_id"), card_spacegroup=vr["spacegroup"] == cr.get("spacegroup"),
                           card_nsites=cr.get("nsites_card") in (None, vr["nsites"]))
            if "halide_rocksalt" in roles:
                chk.update(spacegroup_225=num == 225)
            row["checks"] = chk
            bad = [k for k, v in chk.items() if v is False]
            row["why"] += [f"대조 실패 {bad}"] if bad else []
            row["verdict"] = "ok" if not bad else "U-struct"
            if bad and ("ref" in roles or "halide_rocksalt" in roles):
                log["refused"].append(f"{f} ({'기준 물질' if 'ref' in roles else '암염 판'}): 카드 · 기록과 다르다 {bad}")
            if row["key"] is None:
                row["key"] = f"{f}_{mid}_rocksalt"
            jp = out_dir / "structures" / f"{row['key']}.json"
            jraw = json.dumps(st.as_dict(), sort_keys=True, separators=(",", ":")).encode("utf-8")
            jp.write_bytes(jraw)
            from pymatgen.io.cif import CifWriter
            cpath = out_dir / "structures" / f"{row['key']}.cif"
            CifWriter(st).write_file(str(cpath))
            row["files"] = {"json": f"structures/{row['key']}.json", "json_sha256": B.sha256_bytes(jraw),
                            "cif": f"structures/{row['key']}.cif", "cif_sha256": B.sha256_file(cpath)}
            row["structure_sha256"] = row["files"]["json_sha256"]
            log["items"].append(row)
        log["mp_db_version_after"] = client.get_database_version()
    except Exception as ex:  # noqa: BLE001 — MP 오류는 거부로 남긴다 (403 은 UA · Cloudflare 일 수 있다 — CLAUDE.md)
        log["refused"].append(f"MP 조회 실패 ({type(ex).__name__}: {str(ex)[:160]}) — 403 이면 키가 아니라 UA (Cloudflare) 를 먼저 의심")
    b, a = log.get("mp_db_version_before"), log.get("mp_db_version_after")
    log["same_mp_version"] = b is not None and b == a
    if not log["same_mp_version"] and "mp_db_version_after" in log:
        log["refused"].append(f"MP 판이 받는 동안 바뀌었다 ({b} → {a})")
    log["mp_version_equals_bundle2"] = b == "2026.09.28"
    log["finished_utc"] = B.utc_now()
    cnt = {}
    for r in log["items"]:
        cnt[r.get("verdict")] = cnt.get(r.get("verdict"), 0) + 1
    log["verdict_counts"] = cnt
    log["ok"] = not log["refused"]
    return log, (0 if log["ok"] else 2)


def b3c_fetch_main(a):
    from pathlib import Path as _P
    if not (a.seal and a.seal_sha256 and a.out_dir):
        print("⛔ --fetch_structures 는 --seal · --seal_sha256 · --out_dir 가 있어야 한다")
        return 2
    B = _b3c_runner()
    out = _P(a.out_dir)
    log, rc = b3c_fetch(a.seal, a.seal_sha256, out)
    if rc != 0 and not out.is_dir():
        print("⛔ 거부 — " + "; ".join(log["refused"]))
        return rc
    out.mkdir(parents=True, exist_ok=True)
    if not (out / "fetch_log.json").exists():
        (out / "fetch_log.json").write_text(json.dumps(log, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    B.write_sums(out)
    print(f"구조 받기 {'⭕' if log['ok'] else '⛔'} · 항목 {len(log['items'])} · 판정 {log.get('verdict_counts')} · MP 판 "
          f"{log.get('mp_db_version_before')} → {log.get('mp_db_version_after')} · fetch_log sha256 {B.sha256_file(out / 'fetch_log.json')}")
    for x in log["refused"][:10]:
        print("   ⛔", x)
    return rc


def _selftest_fetch3c(chk):
    """묶음 3C 구조 받기 — 가짜 MP 대리 (토이 엔트리 · MP 조회 없음) 로 양성 · 음성."""
    import tempfile
    from pathlib import Path as _P
    try:
        from pymatgen.core import Lattice, Structure
        try:
            from pymatgen.core.entries import ComputedStructureEntry
        except ImportError:
            from pymatgen.entries.computed_entries import ComputedStructureEntry
    except ImportError:
        chk(False, "[전제] 묶음 3C 구조 받기 시험은 pymatgen 이 있어야 돈다 — 안 돈 것은 통과가 아니다")
        return
    B = _b3c_runner()

    def rocksalt(a, A="Li", X="F"):
        return Structure.from_spacegroup("Fm-3m", Lattice.cubic(a), [A, X], [[0, 0, 0], [.5, .5, .5]]).get_primitive_structure()

    def antifluorite(a):
        return Structure.from_spacegroup("Fm-3m", Lattice.cubic(a), ["O", "Li"], [[0, 0, 0], [.25, .25, .25]]).get_primitive_structure()

    def li3n(a=3.6, c=3.9):
        return Structure(Lattice.hexagonal(a, c), ["N", "Li", "Li", "Li"], [[0, 0, 0], [0, 0, .5], [1 / 3, 2 / 3, 0], [2 / 3, 1 / 3, 0]])

    def wurtzite(a=3.9, c=6.3, X="Cl"):
        return Structure.from_spacegroup("P6_3mc", Lattice.hexagonal(a, c), ["Li", X], [[1 / 3, 2 / 3, 0], [1 / 3, 2 / 3, .38]])

    def ent(st, mid, e_pa):
        return ComputedStructureEntry(st, e_pa * len(st), entry_id=f"{mid}-GGA", data={"material_id": mid})

    def vrec(e):
        v, _ = entry_volume_record(e)
        return {k: v[k] for k in ("spacegroup", "nsites", "volume_per_atom_A3", "energy_per_atom_eV")}

    E = {"refF": ent(antifluorite(4.6), "toy-2", -4.0), "refP": ent(rocksalt(4.0), "toy-1", -4.5), "p3n": ent(li3n(), "toy-new-3", -3.0),
         "hull": ent(wurtzite(), "toy-4", -4.10), "rs_hi": ent(rocksalt(5.1, X="Cl"), "toy-5", -4.05),
         "rs_lo": ent(rocksalt(5.2, X="Cl"), "toy-6", -4.08), "pv": ent(rocksalt(4.2, A="Li", X="F"), "toy-7", -4.4)}
    E["pv"] = ent(rocksalt(4.2), "toy-7", -4.4)

    class Fake:
        def __init__(self, ents, versions=("2026.09.28", "2026.09.28"), migrate=None):
            self.ents, self.v, self.mig = list(ents), list(versions), migrate or {}
            self.materials = self

        def get_database_version(self):
            return self.v.pop(0) if len(self.v) > 1 else self.v[0]

        def get_entries_in_chemsys(self, els, additional_criteria=None):
            assert additional_criteria == {"thermo_types": B3C_THERMO}
            return [e for e in self.ents if {x.symbol for x in e.composition.elements} <= set(els)]

        def search(self, material_ids=None, fields=None):
            return [{"material_id": self.mig[m]} for m in material_ids or [] if m in self.mig]
    cref = [{"name": "Li2O", "group": "F", "mp_id": "toy-2", "spacegroup": "Fm-3m", "nsites_card": 3},
            {"name": "LiF", "group": "P", "mp_id": "toy-1", "spacegroup": "Fm-3m", "nsites_card": None}]
    pv_rec = vrec(E["pv"])
    pv_rec["volume_per_atom_A3"] *= 1.01

    def plan():
        return [{"key": "Li2O_toy-2", "formula": "Li2O", "roles": ["ref"], "chemsys": ["Li", "O"],
                 "request": {"material_id": "toy-2", "entry_id": "toy-2-GGA"}, "recorded": vrec(E["refF"])},
                {"key": "LiF_toy-1", "formula": "LiF", "roles": ["product", "ref"], "chemsys": ["F", "Li"],
                 "request": {"material_id": "toy-1", "entry_id": "toy-1-GGA"}, "recorded": vrec(E["refP"])},
                {"key": "Li3N_toy-old-3", "formula": "Li3N", "roles": ["product"], "chemsys": ["Li", "N"],
                 "request": {"material_id": "toy-old-3", "entry_id": "toy-old-3-GGA"}, "recorded": vrec(E["p3n"])},
                {"key": "LiF_toy-7", "formula": "LiF", "roles": ["product"], "chemsys": ["F", "Li"],
                 "request": {"material_id": "toy-7", "entry_id": "toy-7-GGA"}, "recorded": pv_rec},
                {"key": None, "formula": "LiCl", "roles": ["halide_rocksalt"], "chemsys": ["Cl", "Li"], "request": {"spacegroup_number": 225},
                 "recorded": None}]

    def world(td, seal_mut=None, ledger_state="active"):
        td = _P(td)
        ct = B.CARD.read_text(encoding="utf-8")
        seal = {"stage": "stage1", "card": {"sha256": B.sha256_bytes(ct.encode("utf-8"))}, "refs": json.loads(json.dumps(cref)),
                "fetch_plan": plan()}
        if seal_mut:
            seal_mut(seal)
        sp = td / "seal.json"
        sp.write_text(json.dumps(seal), encoding="utf-8")
        lp = td / "dec.json"
        lp.write_text(json.dumps({"decisions": [{"id": B.DECISION, "decision_state": ledger_state, "card": B.CARD_REL}]}), encoding="utf-8")
        return sp, B.sha256_file(sp), lp, td / "out"
    with tempfile.TemporaryDirectory() as td:
        sp, ss, lp, out = world(td)
        log, rc = b3c_fetch(sp, ss, out, client=Fake(E.values(), migrate={"toy-old-3": "toy-new-3"}), ledger_path=lp, card_refs=cref)
        it = {r["key"]: r for r in log["items"]}
        rs = [r for r in log["items"] if "halide_rocksalt" in r["roles"]]
        chk(rc == 0 and log["ok"] and log["same_mp_version"] and len(log["items"]) == 5 and it["Li2O_toy-2"]["verdict"] == "ok"
            and it["LiF_toy-1"]["checks"]["card_spacegroup"] is True,
            f"[양성] 3C 구조 받기: 기준 물질 둘 · 산물 둘 · 암염 판 하나를 한 실행에 · MP 판 앞뒤 같음 ({log['refused']})")
        chk(it["Li3N_toy-old-3"]["verdict"] == "ok" and it["Li3N_toy-old-3"].get("id_migrated_to") == "toy-new-3" and it["Li3N_toy-old-3"]["id_changed"]
            and it["Li3N_toy-old-3"]["returned"]["material_id"] == "toy-new-3" and it["Li3N_toy-old-3"]["request"]["material_id"] == "toy-old-3",
            "[양성] id 가 옮겨졌으면 (옛 → 새) 둘 다 적는다 (materials.search 로 새 id · CLAUDE.md MP id 이동)")
        chk(it["LiF_toy-7"]["verdict"] == "U-struct" and abs(it["LiF_toy-7"]["checks"]["volume_rel_diff"] - 0.0099) < 2e-4 and log["ok"],
            "[음성] 산물의 원자 부피가 기록과 0.5 % 넘게 다르면 U-struct 로 적는다 (산물은 거부가 아니다)")
        chk(len(rs) == 1 and rs[0]["returned"]["material_id"] == "toy-6" and len(rs[0]["rocksalt_candidates"]) == 2
            and rs[0]["fetched"]["spacegroup_number"] == 225 and rs[0]["key"] == "LiCl_toy-6_rocksalt",
            "[양성] 암염 판 = 같은 MP 판 · 공간군 225 후보 중 energy_per_atom 최저 (wurtzite hull 엔트리는 후보 아님)")
        files_ok = all(B.sha256_file(out / r["files"]["json"]) == r["files"]["json_sha256"] for r in log["items"] if r.get("files"))
        st_back = Structure.from_dict(json.loads((out / it["Li2O_toy-2"]["files"]["json"]).read_text()))
        chk(files_ok and st_back.composition.reduced_formula == "Li2O" and (out / it["Li2O_toy-2"]["files"]["cif"]).is_file(),
            "[양성] 구조 JSON (러너가 읽는다) · CIF (사람이 본다) 를 쓰고 해시를 적는다 · JSON 은 그대로 되읽힌다")
        (out / "fetch_log.json").write_text("{}")
        log2, rc2 = b3c_fetch(sp, ss, out, client=Fake(E.values()), ledger_path=lp, card_refs=cref)
        chk(rc2 == 2 and "한 실행" in log2["refused"][0], "[음성] fetch_log.json 이 이미 있으면 거부 (한 실행 · 이어 받기 없음)")
    cases = [
        ("봉인 기록 sha256", lambda: None, {"bad_sha": True}),
        ("1 단계", lambda s: s.update(stage="final"), {}),
        ("카드 sha256", lambda s: s["card"].update(sha256="0" * 64), {}),
        ("기준 물질", lambda s: s["refs"][0].update(spacegroup="P1"), {}),
        ("active", None, {"ledger_state": "proposed"}),
    ]
    for word, mut, opt in cases:
        with tempfile.TemporaryDirectory() as td:
            sp, ss, lp, out = world(td, seal_mut=mut if callable(mut) and mut.__code__.co_argcount == 1 else None,
                                    ledger_state=opt.get("ledger_state", "active"))
            log, rc = b3c_fetch(sp, "f" * 64 if opt.get("bad_sha") else ss, out, client=Fake(E.values()), ledger_path=lp, card_refs=cref)
            chk(rc == 2 and any(word in x for x in log["refused"]) and not log["items"], f"[음성] {word} 이 맞지 않으면 받기 전에 거부")
    with tempfile.TemporaryDirectory() as td:
        sp, ss, lp, out = world(td)
        log, rc = b3c_fetch(sp, ss, out, client=Fake([e for k, e in E.items() if k not in ("rs_hi", "rs_lo")]), ledger_path=lp, card_refs=cref)
        chk(rc == 2 and any("225" in x for x in log["refused"]), "[음성] 같은 MP 판에 Fm-3m 엔트리가 없으면 거부 (암염 판은 카드가 요구한다)")
    with tempfile.TemporaryDirectory() as td:
        sp, ss, lp, out = world(td)
        bad = dict(E)
        bad["refF"] = ent(antifluorite(4.9), "toy-2", -4.0)
        log, rc = b3c_fetch(sp, ss, out, client=Fake(bad.values()), ledger_path=lp, card_refs=cref)
        chk(rc == 2 and any("기준 물질" in x for x in log["refused"]), "[음성] 기준 물질의 원자 부피가 기록과 다르면 거부 (U-struct 로 넘기지 않는다)")
    cref_sg = json.loads(json.dumps(cref))
    cref_sg[0]["spacegroup"] = "P1"
    with tempfile.TemporaryDirectory() as td:
        sp, ss, lp, out = world(td, seal_mut=lambda s: s["refs"][0].update(spacegroup="P1"))
        log, rc = b3c_fetch(sp, ss, out, client=Fake(E.values(), migrate={"toy-old-3": "toy-new-3"}), ledger_path=lp, card_refs=cref_sg)
        chk(rc == 2 and any("기준 물질" in x and "card_spacegroup" in x for x in log["refused"]),
            "[음성] 봉인 · 카드가 같아도 받은 기준 물질의 공간군이 카드 (P1) 와 다르면 거부")

    def wrong_formula(s):
        s["fetch_plan"][3].update(request={"material_id": "toy-2", "entry_id": "toy-2-GGA"}, chemsys=["F", "Li", "O"])
    with tempfile.TemporaryDirectory() as td:
        sp, ss, lp, out = world(td, seal_mut=wrong_formula)
        log, rc = b3c_fetch(sp, ss, out, client=Fake(E.values(), migrate={"toy-old-3": "toy-new-3"}), ledger_path=lp, card_refs=cref)
        it = {r["key"]: r for r in log["items"]}
        chk(it["LiF_toy-7"]["verdict"] == "U-struct" and it["LiF_toy-7"]["checks"]["formula"] is False,
            "[음성] 기록된 id 로 받은 엔트리의 화학식이 산물과 다르면 U-struct (화학식 대조)")
    with tempfile.TemporaryDirectory() as td:
        sp, ss, lp, out = world(td)
        log, rc = b3c_fetch(sp, ss, out, client=Fake(E.values(), versions=("2026.09.28", "2026.12.01")), ledger_path=lp, card_refs=cref)
        chk(rc == 2 and not log["same_mp_version"] and any("바뀌었다" in x for x in log["refused"]),
            "[음성] MP 판이 받는 동안 바뀌면 거부 (앞 · 뒤 판을 둘 다 적는다)")
    dis_st = Structure(Lattice.cubic(4.2), [{"Li": 0.5, "F": 0.5}, {"F": 0.5, "Li": 0.5}], [[0, 0, 0], [.5, .5, .5]])
    E["pv"] = ent(dis_st, "toy-7", -4.4)
    pv_rec.clear()
    pv_rec.update(vrec(E["pv"]))
    with tempfile.TemporaryDirectory() as td:
        sp, ss, lp, out = world(td)
        log, rc = b3c_fetch(sp, ss, out, client=Fake(E.values(), migrate={"toy-old-3": "toy-new-3"}), ledger_path=lp, card_refs=cref)
        it = {r["key"]: r for r in log["items"]}
        chk(rc == 0 and it["LiF_toy-7"]["verdict"] == "ok" and it["LiF_toy-7"]["fetched"]["is_ordered"] is False
            and all(r["fetched"]["is_ordered"] is True for k, r in it.items() if k != "LiF_toy-7" and r.get("fetched")),
            "[양성] 받은 구조마다 is_ordered 를 적는다 (부분 점유 토이 = 거짓 · 판정은 러너 --classify 의 U-disorder)")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--electrolytes", nargs="+",
                    help='comp:label, e.g. "Li6PS5Cl:LPSCl"')
    ap.add_argument("--batch_from", nargs="?", const=CASCADE_CSV,
                    help="캐스케이드 CSV 에서 90종 챔피언을 읽어 **종마다 따로** 돈다")
    ap.add_argument("--resume", action="store_true", help="JSONL 에 이미 있는 쌍은 건너뛴다")
    ap.add_argument("--limit", type=int, help="앞 N 종만 (시범용)")
    ap.add_argument("--only", nargs="+",
                    help='캐스케이드 대신 지정 조성만 — "label:formula" '
                         '(기준선용: "LPSCl:Li6PS5Cl")')
    ap.add_argument("--closed", action="store_true",
                    help="닫힌계 0 V (Li 저장고 안 엶) — **Li 음극 쪽은 이걸 써야 한다**")
    ap.add_argument("--record_kinks", action="store_true",
                    help="--closed 에서 kink 전부를 행에 'kinks' 로 남긴다 (기록용 · 최소 kink 판정은 그대로 · cascade 축 ③ R3)")
    ap.add_argument("--record_volumes", action="store_true",
                    help="--closed --record_kinks 와 같이: 같은 PhaseDiagram 의 엔트리 구조 부피를 행에 'volumes' 로 남긴다 "
                         "(모든 kink 산물 · 반응물 hull 분해 · 아지로다이트 Li6PS5Cl · cascade 묶음 2 축 ⑤ ⑥). 구조가 없으면 거부 (추측 안 함)")
    ap.add_argument("--closed_repro", nargs="+", metavar="NEW_JSONL",
                    help="G3b 대조기 — 새 닫힌계 jsonl 의 최소 kink 반응식 · x* · dE 를 --closed_repro_ref 원자료와 대조 "
                         "(pymatgen Composition 계수 사전 · MP 불필요 · 화면에는 값 없이 판정 · 수만)")
    ap.add_argument("--closed_repro_ref", nargs="+", metavar="OLD_JSONL", help="--closed_repro 의 원자료 jsonl")
    ap.add_argument("--closed_repro_labels", nargs="+", default=["LNO_half", "LNO_full", "Li"],
                    help="--closed_repro 가 볼 상대 라벨 (기본 LNO_half LNO_full Li — 카드 §4 G3b)")
    ap.add_argument("--closed_repro_out", metavar="JSON", help="--closed_repro 결과 JSON (사유 · 값 포함 — 회수 대상)")
    ap.add_argument("--cathodes", nargs="+", default=["LiCoO2", "LiNiO2"],
                    help='comp[:label] cathodes')
    ap.add_argument("--voltages", nargs="+", type=float,
                    default=[2.5, 3.0, 3.5, 4.0, 4.3])
    ap.add_argument("--out", default="interface_reactivity_v2.json")
    ap.add_argument("--li_ledger", metavar="RESULTS_JSON",
                    help="전압 기울기를 **방출 Li** 로 설명해 본다 (MP 불필요 — 이미 나온 반응식만 읽는다)")
    ap.add_argument("--li_ledger_base", default="modelc", metavar="LABEL",
                    help="--li_ledger 기준 조성 (기본 modelc)")
    ap.add_argument("--reproduce_check", metavar="OLD_JSON",
                    help="예전 실행과 **공통 칸**을 대조해 hull 스냅샷이 움직였는지 본다 "
                         "(새 조성을 옛 조성과 함께 다시 돌릴 때)")
    ap.add_argument("--reproduce_tol", type=float, default=REPRO_TOL_DEFAULT,
                    metavar="EV", help=f"--reproduce_check 문턱 (기본 {REPRO_TOL_DEFAULT} eV/atom)")
    ap.add_argument("--dopant_fate", metavar="PANELS_CSV",
                    help="도펀트가 최소 꺾임에서 인산염/황산염/염화물 중 어디로 갔나")
    ap.add_argument("--dopant", default="Nd", help="--dopant_fate 가 추적할 원소")
    ap.add_argument("--dopant_gap_floor", metavar="FATE_JSON",
                    help="hull 이 도펀트에 배정한 상의 **참조갭**을 전압별로 붙인다 "
                         "(--gap_ref 필요). ⛔ CEI 전체 절연성 주장 아님")
    ap.add_argument("--gap_ref", metavar="MATCHED_JSON",
                    help="공간군 맞춘 MP 참조갭 (sei_product_gaps --match_spacegroup 산출)")
    ap.add_argument("--p_flux", metavar="PANELS_CSV",
                    help="Fig. 1 의 Δ 를 '양 x P당 교환이득 / 원자수' 로 예측해 본다 "
                         "(--exchange 로 교환 레코드를 준다)")
    ap.add_argument("--exchange", metavar="JSON",
                    default="db/properties/cei_tm_exchange_2026_09_17.json",
                    help="--p_flux 가 쓸 교환에너지 레코드")
    ap.add_argument("--ladder_csv", metavar="CSV",
                    default="db/properties/cei_figs/cei_li_budget_ladder.csv",
                    help="Li 쪽 교환에너지 (§3 사다리) — --exchange 와 합친다")
    ap.add_argument("--tm_fate", metavar="PANELS_CSV",
                    help="양극 전이금속이 인산염/황화물 중 어디로 갔는지 (좌변 TM 으로 정규화)")
    ap.add_argument("--p_capture", metavar="RUN_JSONL",
                    help="보호율 표 — 도핑계×Li-맞춤 대조 JSONL 에서 게이트(동결)를 적용해 뽑는다")
    ap.add_argument("--p_host_ladder", metavar="PANELS_CSV",
                    help="x-scan 패널 CSV 를 읽어 최소 꺾임의 P 수용상·Li:P 사다리를 뽑는다 "
                         "(MP·pymatgen 불필요 — 이미 나온 반응식만 읽는다)")
    ap.add_argument("--x002", metavar="RESULTS_JSON",
                    help="x = 0.02 화면 전환 판정 G0–G5 (개정문 cathode_cei_x002_amendment_2026_09_28) "
                         "— 이미 나온 결과만 읽는다 (MP 불필요)")
    ap.add_argument("--x002_esw", metavar="ESW_JSON",
                    help="--x002 와 같이: ESW 원장(esw_grand_potential.py 산출)으로 G3 onset 예측을 대조한다")
    ap.add_argument("--x010", metavar="RESULTS_JSON",
                    help="x = 0.10 판정 — GC(0.02–0.20 사이 곡률) · GI(Li 장부 항등식 무결성) "
                         "(사전등록 cathode_cei_x010_curvature_prereg_2026_09_28 · MP 불필요)")
    ap.add_argument("--x002_ga", metavar="RESULTS_JSON",
                    help="Li 맞춤 축 가산성 GA · 대조 짝 검사 (사전등록 "
                         "cathode_cei_limatched_additivity_prereg_2026_09_29) — 이미 나온 결과만 읽는다 (MP 불필요)")
    ap.add_argument("--li_identity", metavar="RESULTS_JSON",
                    help="Li 장부 항등식(dE/dV = −ρ · 계수 1) 확인 + 09-19 β≈2 분해 "
                         "— 이미 나온 결과만 읽는다 (MP 불필요 · 기준 조성은 --li_ledger_base)")
    ap.add_argument("--fetch_structures", action="store_true",
                    help="cascade 묶음 3C 구조 받기 (카드 §3b ① · 한 실행) — --seal (1 단계 봉인) · --seal_sha256 · --out_dir")
    ap.add_argument("--seal", metavar="JSON", help="--fetch_structures 의 봉인 기록 (1 단계)")
    ap.add_argument("--seal_sha256", metavar="HEX", help="--fetch_structures 의 봉인 기록 sha256 (노트 · 원장 값)")
    ap.add_argument("--out_dir", metavar="DIR", help="--fetch_structures 출력 폴더 (db/raw/cascade_axes_bundle3c_<날짜>)")
    if "--selftest_fetch3c" in __import__("sys").argv:
        _n = [0, 0]

        def _c(c, m):
            _n[0 if c else 1] += 1
            print(("  ✓ " if c else "  ✗ ") + m)
        _selftest_fetch3c(_c)
        print(f"fetch3c selftest: ✓ {_n[0]} · ✗ {_n[1]} — {'PASS' if not _n[1] else 'FAIL'}")
        raise SystemExit(0 if not _n[1] else 1)
    if "--selftest" in __import__("sys").argv:
        raise SystemExit(_selftest())
    a = ap.parse_args()
    if a.fetch_structures:
        return b3c_fetch_main(a)
    if a.closed_repro or a.closed_repro_ref:
        if not (a.closed_repro and a.closed_repro_ref):
            ap.error("⛔ --closed_repro 와 --closed_repro_ref 는 같이 준다")
        try:
            out = closed_repro_compare(_repro_rows(a.closed_repro), _repro_rows(a.closed_repro_ref),
                                       labels=tuple(a.closed_repro_labels))
        except (ValueError, OSError) as ex:
            print(f"⛔ G3b 재현 대조: 입력을 못 읽는다 — {type(ex).__name__}: {ex}")
            return 2
        out["inputs"] = {"new": a.closed_repro, "ref": a.closed_repro_ref}
        if a.closed_repro_out:
            Path(a.closed_repro_out).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        bad = ", ".join(f"{f['species']}×{f['cathode']}" for f in out["failures"][:8])
        print(f"G3b 재현 대조: {'통과' if out['ok'] else '⛔ 불통과'} · 쌍 {out['n_pass']}/{out['n_keys']}"
              + (f" · 불통과 {out['n_fail']} ({bad})" if out["n_fail"] else ""))
        return 0 if out["ok"] else 1
    if a.record_volumes and not (a.closed and a.record_kinks):
        ap.error("⛔ --record_volumes 는 --closed --record_kinks 와 같이만 — 모든 kink 산물의 부피를 같은 실행에서 적는다 "
                 "(카드 cascade_axes_bundle2 §3b · 열린계 · kink 없는 기록은 구현돼 있지 않다)")
    if a.x002_ga:
        _D = json.loads(Path(a.x002_ga).read_text(encoding="utf-8"))
        out = ga_verdicts(_D["results"], repro=_D.get("reproduce_check"))
        out["source"] = {"interface": a.x002_ga}
        Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        if out.get("missing_labels"):
            print(out["⛔"])
            return 2
        _P = {True: "통과", False: "불통과", None: "판정 없음"}
        g0 = out["G0_reproduce"] or {}
        print(f'G0 재현  {g0.get("verdict")} · 최대 차 {g0.get("max_abs_delta")} · 칸 {g0.get("n_compared")} '
              f'(허용 {g0.get("tol")})')
        for site, pr in out["design_pairs"].items():
            print(f'짝 검사 {site:3s} ' + ("OK" if pr["ok"] else "⛔ " + " · ".join(pr["problems"])))
        for site, g in out["GA_additivity"].items():
            if "residual" not in g:
                print(f'GA {site:3s} 판정 없음 — {g.get("why")}')
                continue
            print(f'GA {site:3s} Li 맞춘 Nd 항  O 없음 {g["N0_mean"]:+.5f} · O 있음 {g["N1_mean"]:+.5f} · '
                  f'잔차 {g["residual"]:+.6f} (허용 {g["tol"]}) → {_P[g["pass"]]}  n={g["n_cells"]}')
            print(f'    정보: R2(같은 칸) {g["info_R2_same_cells"]:+.6f} · R_O {g["info_R_O"]:+.6f} · '
                  f'칸별 초과 {g["info_n_cells_over_tol"]} (최대 {g["info_max_abs_cell_residual"]}) · '
                  f'전압별 {g["info_by_V"]}')
        print(f'→ {a.out}')
        return 0
    if a.x010:
        _D = json.loads(Path(a.x010).read_text(encoding="utf-8"))
        out = x010_verdicts(_D["results"], repro=_D.get("reproduce_check"))
        out["source"] = {"interface": a.x010}
        Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        if out.get("missing_labels"):
            print(out["⛔"])
            return 2
        _P = {True: "통과", False: "불통과", None: "판정 없음"}
        g0 = out["G0_reproduce"] or {}
        gi = out["GI_identity"]
        print(f'G0 재현  {g0.get("verdict")} · 최대 차 {g0.get("max_abs_delta")} · 칸 {g0.get("n_compared")}')
        print(f'GI 항등식  {_P[gi["pass"]]} · 쌍 {gi["n_pairs"]} (같은 반응 {gi["n_same_reaction"]} · '
              f'최대 차 {gi["max_abs_same"]} · 계수 중앙값 {gi["prefactor_same_median"]}) · '
              f'괄호 위반 {gi["n_violations"]} · ρ 감소 {gi["n_rho_decreasing"]} · 못 읽음 {gi["n_unreadable"]}')
        for site, g in out["GC_curvature"].items():
            if "delta_mean" not in g:
                print(f'GC {site:3s} 판정 없음 — {g.get("why")}')
                continue
            print(f'GC {site:3s} Δ(0.02/0.10/0.20) {g["delta_mean"]} · 직선 {g["chord_at_x010"]} · '
                  f'잔차 {g["residual"]:+.4f} (허용 {g["tol"]}) → {_P[g["pass"]]}  n={g["n_cells"]} · '
                  f'칸별 초과 {g["info_n_cells_over_tol"]} (최대 {g["info_max_abs_cell_residual"]})')
            if g.get("why"):
                print(f'    {g["why"]}')
        print(f'→ {a.out}')
        return 0
    if a.li_identity:
        _res = json.loads(Path(a.li_identity).read_text(encoding="utf-8"))["results"]
        gi = li_ledger_identity(_res)
        bd = li_ledger_beta_decomposition(_res, base=a.li_ledger_base)
        out = {"schema": "li_ledger_identity_check/v1", "source": a.li_identity,
               "identity": gi, "beta_decomposition": bd}
        Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        _P = {True: "통과", False: "불통과", None: "판정 없음"}
        print(f'항등식 dE/dV = −ρ (ρ = 나간 Li / 비-Li 반응물 원자) → {_P[gi["pass"]]}')
        print(f'  같은 반응 {gi["n_same_reaction"]} 쌍 · 최대 |할선+ρ| {gi["max_abs_same"]} · '
              f'계수 중앙값 {gi["prefactor_same_median"]} (n {gi["n_prefactor_pairs"]})')
        print(f'  반응이 바뀐 {gi["n_changed_reaction"]} 쌍 · 괄호 위반 {gi["n_violations"]} · '
              f'ρ 감소 {gi["n_rho_decreasing"]} · 못 읽음 {gi["n_unreadable"]}')
        print(f'β 분해 (같은 칸 · 창 {bd["window_V"][0]}–{bd["window_V"][1]} V · 표본 {bd["sampled_V"]})')
        for k, f in bd["fits"].items():
            print(f'  {k:18s} β {f["beta"]} · 절편 {f["a"]} · R² {f["r2"]} (n {f["n"]})')
        print(f'→ {a.out}')
        return 0 if gi["pass"] is True else 1
    if a.dopant_gap_floor:
        if not a.gap_ref:
            sys.exit("⛔ --dopant_gap_floor 는 --gap_ref 가 있어야 한다 — "
                     "갭 참조 없이 '넓다/좁다' 를 말하지 않는다")
        out = dopant_gap_floor(a.dopant_gap_floor, a.gap_ref, a.dopant)
        Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f'{a.dopant} 함유 상의 참조갭 — 전압별 (⛔ CEI 전체 절연성 아님)')
        print(f'  {"V":>5} {"조건":>4} {"최소갭":>8}  {"병목상":14s} 배정된 상')
        for v, r in out["by_voltage"].items():
            mg = r["min_gap_ref_eV"]
            ps = " · ".join(f'{x["formula"]}({x["gap_ref_eV"]})' for x in r["phases"])
            print(f'  {v:>5} {r["n_conditions"]:>4} '
                  f'{(f"{mg:.3f}" if mg is not None else "—"):>8}  '
                  f'{str(r["min_gap_phase"]):14s} {ps}')
            if r["GAP_UNKNOWN_phases"]:
                print(f'        ⛔ 갭 모르는 상 {r["GAP_UNKNOWN_phases"]} — 최솟값 안 냄')
        print(f'→ {a.out}')
        return 0
    if a.x002:
        _D = json.loads(Path(a.x002).read_text(encoding="utf-8"))
        _esw = (json.loads(Path(a.x002_esw).read_text(encoding="utf-8"))["results"]
                if a.x002_esw else None)
        out = x002_verdicts(_D["results"], esw=_esw, repro=_D.get("reproduce_check"))
        out["source"] = {"interface": a.x002, "esw": a.x002_esw}
        Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        if out.get("missing_labels"):
            print(out["⛔"])
            return 2
        _V3 = {True: "통과", False: "초과", None: "판정 없음(칸 0)"}
        g0 = out["G0_reproduce"] or {}
        print(f'G0 재현   {g0.get("verdict")} · 최대 차 {g0.get("max_abs_delta")} · 칸 {g0.get("n_compared")}')
        for k, r in out["G1_linearity"].items():
            print(f'G1 선형성 {k:4s} {r["pair"][0]:>12} vs 10×{r["pair"][1]:<16} 잔차 {r["residual"]}'
                  f'  {_V3[r["pass"]]}{"" if r["gated"] else "  (게이트 아님 · 09-19 S1 재현)"}  n={r["n_cells"]}')
        for n, s in out["sites"].items():
            dm, g2 = s["delta_mean_eV_per_atom"], s["G2_additivity"]
            print(f'G2 {n:8s} x={s["x"]:.2f} Δ(Nd) {dm["nd"]} Δ(O) {dm["o"]} Δ(둘 다) {dm["both"]} '
                  f'잔차 {g2["residual_mean"]} (문턱 {g2["tol"]}) {_V3[g2["pass"]]}'
                  f'{"  · 유의폭 ±0.010 안" if s["within_resolution_band"] else ""}  n={s["n_common_cells"]}')
        _g4 = out["G4_bound"]
        _tail = "" if _g4["pass"] else f' (그중 문자열 반올림으로 설명 안 되는 것 {_g4["n_unexplained"]})'
        print(f'G4 상한   {"통과" if _g4["pass"] else "⛔ 위반 " + str(len(_g4["violations"]))}{_tail}')
        if out["G3_esw"]:
            for lab, p in out["G3_esw"]["predictions"].items():
                print(f'G3 ESW    {lab:16s} 예측 {p["predicted_V"]} · 실측 {p["measured_V"]} · '
                      f'{ {True: "맞음", False: "틀림", None: "판정 없음"}[p["pass"]] }'
                      f'{" (" + p["note"] + ")" if p.get("note") else ""}')
        print(f'→ {a.out}')
        return 0
    if a.li_ledger:
        _res = json.loads(Path(a.li_ledger).read_text(encoding="utf-8"))["results"]
        out = li_ledger_slope(_res, base=a.li_ledger_base)
        Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=2),
                               encoding="utf-8")
        print(f'전압 기울기 vs 방출 Li — 기준 {out["baseline"]} · '
              f'창 {out["window_V"][0]}–{out["window_V"][1]} V')
        print(f'  {"조성":18s} {"dD/dV 실측":>12} {"-D(방출Li/원자)":>16} {"칸":>4}')
        for l, r in sorted(out["by_electrolyte"].items(),
                           key=lambda kv: kv[1]["slope_dDelta_dV"]):
            print(f'  {l:18s} {r["slope_dDelta_dV"]:+12.5f} '
                  f'{r["predictor_minus_dn"]:+16.5f} {r["n_cells"]:>4}')
        f = out["fit"]
        print(f'  적합: n={f["n"]} · beta={f["beta"]} · R2={f["r2"]}')
        print(f'  {f["note"]}')
        if out["n_unreadable_reactions"]:
            print(f'   !! 반응식을 못 읽은 칸 {out["n_unreadable_reactions"]} '
                  f'(0 으로 세지 않았다)')
        print(f'-> {a.out}')
        return 0
    if a.dopant_fate:
        out = dopant_fate(a.dopant_fate, a.dopant)
        Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f'{out["n_conditions"]} 조건 · {a.dopant} 가 인산염으로 간 비율 '
              f'{out["takes_P_fraction"]:.0%} → {a.out}')
        for e in sorted({r["electrolyte"] for r in out["rows"]}):
            for c in sorted({r["cathode"] for r in out["rows"]}):
                seq = [",".join(r["channels"]) for r in out["rows"]
                       if r["electrolyte"] == e and r["cathode"] == c]
                print(f'  {e:10s} {c:8s} ' + " → ".join(seq))
        return 0
    if a.p_flux:
        import csv as _c
        E = json.loads(Path(a.exchange).read_text(encoding="utf-8"))
        dE = {k.split(",")[0]: v["E_eV_per_P"]
              for k, v in E["reactions"].items() if v.get("ok")}
        with open(a.ladder_csv, encoding="utf-8") as fh:
            for row in _c.reader(fh):
                if len(row) >= 5 and row[0] and row[0] != "donor_phosphate":
                    dE.setdefault(row[0], float(row[3]))
        out = p_flux(a.p_flux, dE)
        out["exchange_record"] = a.exchange
        out["n_exchange_phases"] = len(dE)
        Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        import statistics as _st
        print(f'{len(out["rows"])} 조건 · 교환값 {len(dE)} 상 → {a.out}')
        print(f'{"V":>5} | {"P/atom":>8} | {"covered":>8} | {"예측 Δ (상한)":>13}')
        for V in sorted({r["voltage_V"] for r in out["rows"]}):
            rs = [r for r in out["rows"] if r["voltage_V"] == V]
            cv = [r["covered_P_frac"] for r in rs if r["covered_P_frac"] is not None]
            print(f'{V:5.1f} | {_st.mean(r["P_per_atom"] for r in rs):8.4f} | '
                  f'{(_st.mean(cv) if cv else 0):8.0%} | '
                  f'{_st.mean(r["predicted_dE_per_atom"] for r in rs):13.4f}')
        return 0
    if a.tm_fate:
        out = tm_fate(a.tm_fate)
        Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f'{out["n_conditions"]} 조건 · 자체분해 제외 '
              f'{len(out["self_decomposition_excluded"])} → {a.out}')
        return 0
    if a.p_capture:
        # 순수 후처리다 — MP 도 pymatgen 도 안 쓴다.
        out = p_capture(a.p_capture)
        Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        csv_out = Path(a.out).with_suffix(".csv")
        keys = ["cathode", "voltage_V", "x_Nd", "species", "control", "mixing_x",
                "mixing_x_control", "delta_x", "tm_phosphate_share",
                "tm_phosphate_share_control", "protection_observed", "P_taken_by_Nd",
                "k_observed", "nd_phases", "P_to_thiophosphate", "gate_pass",
                "gate_fail_reason"]
        with open(csv_out, "w", encoding="utf-8", newline="") as fh:
            w = __import__("csv").DictWriter(fh, fieldnames=keys)
            w.writeheader()
            for r in out["rows"]:
                w.writerow({k: r.get(k) for k in keys})
        print(f'{out["n_cells"]} 칸 · 통과 {out["n_pass"]} · 탈락 {out["n_fail"]} · '
              f'열 {out["n_columns"]} → {a.out} · {csv_out}')
        print(f'  전 농도 통과 열 {len(out["full_pass_columns"])}: '
              f'{", ".join(out["full_pass_columns"]) or "없음"}')
        if out["unpaired"]:
            print(f'  ⚠ 짝 없는 칸 {len(out["unpaired"])}: {out["unpaired"][:3]}')
        return 0
    if a.p_host_ladder:
        # 순수 후처리다 — MP 도 pymatgen 도 안 쓴다. 그래서 여기서 바로 끝낸다.
        out = p_host_ladder(a.p_host_ladder)
        Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=2),
                               encoding="utf-8")
        csv_out = Path(a.out).with_suffix(".csv")
        with open(csv_out, "w", encoding="utf-8", newline="") as fh:
            w = __import__("csv").writer(fh)
            w.writerow(["electrolyte", "cathode", "voltage_V", "p_host_formula",
                        "li_per_P", "anion"])
            for d in out["rows"]:
                for h in d["p_hosts"]:
                    w.writerow([d["electrolyte"], d["cathode"], d["voltage_V"],
                                h["formula"], h["li_per_P"], h["anion"]])
        print(f'{out["n_conditions"]} 조건 · 끝점 제외 {len(out["endpoint_excluded"])} '
              f'→ {a.out} · {csv_out}')
        for k, b in sorted(out["by_electrolyte_voltage"].items()):
            ps = f' · P-S 수용상: {",".join(b["cathodes_with_P_S_host"])}' if b["cathodes_with_P_S_host"] else ""
            print(f'  {k:>18}  rung(max Li/P) = {b["rung_max"]}{ps}')
        return 0
    if a.batch_from or a.only:
        if a.only and not a.batch_from:
            a.batch_from = True
        return run_batch(a)
    if not a.electrolytes:
        ap.error("--electrolytes 또는 --batch_from 중 하나는 있어야 한다")
    # ⛔ 2026-09-16 실측 — `--closed` 는 `run_batch` 안에서만 읽힌다(`a.closed` 는
    #   199·215·217·218 행에만 있다). 아래 경로는 그 플래그를 **한 번도 안 본다.**
    #   그래서 `--closed --electrolytes ...` 는 오류 없이 **열린계를 돌려 놓고**
    #   전압 쓸이가 찍힌 출력을 낸다 — 닫힌계 0 V 인 척하는 그럴듯한 결과다.
    #   (2026-09-16 에 7 종을 그렇게 돌렸고, 전압줄을 보고서야 알아챘다.)
    #   조용히 무시하지 않고 **시작을 막는다** — kb/methodology/silent_wrong_path_2026_09_13.md
    if a.closed:
        ap.error("⛔ --closed 는 이 경로(--electrolytes)에서 **구현돼 있지 않다** — "
                 "지금까지 조용히 무시됐다. 닫힌계는 배치 경로에만 있으니 "
                 "`--only \"라벨:조성\"` (또는 --batch_from) 으로 돌릴 것. 예: "
                 "--closed --only \"Nd:Li4.8Nd0.2P1S4.4Cl1.6\" --cathodes LiCoO2 "
                 "--out db/properties/x.jsonl")

    from pymatgen.core import Composition, Element
    from pymatgen.analysis.phase_diagram import PhaseDiagram, GrandPotentialPhaseDiagram

    elems = set()
    for s in a.electrolytes + a.cathodes:
        elems |= set(Composition(s.split(":")[0]).elements)
    elems.add(Element("Li"))
    elements = sorted(e.symbol for e in elems)
    print("chemsys =", elements)
    entries = get_entries(elements)
    pd = PhaseDiagram(entries)
    mu0 = li_metal_mu(entries)
    print(f"mu_Li(metal) = {mu0:.4f} eV/atom")

    results = {}
    for cat in a.cathodes:
        cstr, _, clab = cat.partition(":"); clab = clab or cstr
        cc = Composition(cstr)
        results[clab] = {"composition": cstr, "by_voltage": {}, "reactions": {},
                         "kinks": {}, "endpoint_degenerate": {}}
        print(f"\n######## cathode {clab} ({cstr}) ########")
        for V in a.voltages:
            mu = mu0 - V
            gpd = GrandPotentialPhaseDiagram(entries, {Element("Li"): mu})
            row, rxn_row, kink_row, deg_row = {}, {}, {}, {}
            for spec in a.electrolytes:
                estr, _, elab = spec.partition(":"); elab = elab or estr
                try:
                    e, rxn, x, kinks = min_rxn_grand(Composition(estr), cc, gpd, pd,
                                                     want_kinks=True)
                    row[elab] = round(e, 5)
                    rxn_row[elab] = rxn          # ⭐ 2026-09-16: 버리지 않는다 (아래 주석)
                    kink_row[elab] = kinks       # ⭐ x-스캔 곡선용 전 kink
                    deg_row[elab], _why = endpoint_verdict(x, rxn)
                    # ⛔ 끝점이면 상대가 계산에 안 들어간 값이다 — 조용히 넘기지 않는다.
                    #   ⚠ x 가 None 이어도 반응식으로 설 수 있다 → %.3g 를 쓰면 안 된다.
                    mark = (f"  ⛔끝점 ({_why}) — 계면량 아님(자체분해)" if deg_row[elab]
                            else ("  ⚠끝점 **판정 불가** — " + _why
                                  if deg_row[elab] is None else ""))
                    print(f"  V={V:.2f}  {elab:9s}: {e:.4f} eV/atom   {rxn}{mark}")
                except Exception as ex:
                    row[elab] = None
                    rxn_row[elab] = None
                    kink_row[elab] = []
                    deg_row[elab] = False
                    print(f"  V={V:.2f}  {elab}: ERR {type(ex).__name__}: {ex}")
            results[clab]["by_voltage"][f"{V:.2f}"] = row
            results[clab]["endpoint_degenerate"][f"{V:.2f}"] = deg_row
            # ⛔ 2026-09-16 — 종전 판은 `min_rxn` 을 **계산해 놓고 버렸다.** 숫자만 남아서
            #   "어떤 상으로 분해되나" 를 JSON 에서 못 읽었고, 그게 갭 단계(§C)의 입력이다.
            #   화면에는 찍혔으니 '되는 것처럼' 보였다 — 조용히 틀린 경로.
            results[clab]["reactions"][f"{V:.2f}"] = rxn_row
            results[clab]["kinks"][f"{V:.2f}"] = kink_row

    cen = product_census(results)
    print(f"\n══ 산물 인구조사 — 갭(§C) 대상 후보 {cen['n_unique']} 종 ══")
    for f, n in cen["counts"].items():
        print(f"  {f:16s} {n:3d} 회   처음 나온 곳 {cen['first_seen'][f]}")
    if cen.get("reservoir_excluded"):
        print(f"  (저장소 회계로 제외: {cen['reservoir_excluded']} — 상이 아니라 전기화학 장부다)")
    _deg = cen.get("endpoint_degenerate_excluded") or []
    if _deg:
        _tot = sum(len(r or {}) for cd in results.values()
                   for r in (cd.get("reactions") or {}).values())
        print(f"  ⛔ 끝점 퇴화로 제외: {len(_deg)}/{_tot} 칸 — 전해질 자체분해라 계면 산물이 아니다")
        if len(_deg) == _tot:
            print("  ⛔⛔ **전부 퇴화했다 — 이 실행은 계면을 한 번도 안 쟀다.** "
                  "상대가 이미 산화가 끝난 상이면 열린계로는 못 잰다. 닫힌계(--closed --only)로 갈 것.")
    print("  ⛔ 이 목록은 **최소 kink 산물**만이다. 다른 kink 의 상은 여기 없다 (카드 G2).")
    print("  ⚠ 기체·홑원소(S·SO₂·PCl₅)는 **안 걸렀다** — 갭 대상인지는 카드·사람이 정한다.")

    repro = None
    if a.reproduce_check:
        repro = reproduce_check(results, a.reproduce_check, a.reproduce_tol)
        print(f"\n══ 재현 대조 vs {a.reproduce_check} ══")
        print(f"  {repro['verdict']} · 겹친 칸 {repro['n_compared']} · "
              f"문턱 {repro['tol_eV_per_atom']} eV/atom")
        if repro.get("worst"):
            w = repro["worst"]
            print(f"  최대 차 {w['delta']:.6f}  ({w['cathode']} {w['V']} V "
                  f"{w['electrolyte']}: {w['old']} → {w['new']})")
        if repro.get("only_new"):
            print(f"  이번에 새로 들어간 조성: {', '.join(repro['only_new'])}")
        if repro.get("only_old"):
            print(f"  ⚠ 옛 파일에만 있는 조성: {', '.join(repro['only_old'])}")
        if repro.get("n_missing"):
            print(f"  ⚠ 한쪽이 결측인 칸 {repro['n_missing']} (0 으로 세지 않았다)")
        if not repro["ok"]:
            print(f"  ⛔ {repro.get('reason', '')}")

    Path(a.out).write_text(json.dumps({
        "product_census": cen,
        "reproduce_check": repro,
        "method": "GrandPotentialInterfacialReactivity (Richards/Ong 2016), "
                  "open to Li reservoir; mu_Li = mu_Li(metal) - V; "
                  "use_hull_energy=True; MP GGA_GGA+U. More negative = more "
                  "reactive interface at that voltage.",
        "mu_Li_metal_eV": round(mu0, 4),
        "voltages_V": a.voltages,
        "results": results,
    }, indent=2))
    print(f"\n→ {a.out}")


if __name__ == "__main__":
    # ⛔ 2026-09-29 — 종전엔 `main()` 만 불러서 판정 거부(return 2 · 조성 빠짐)와 항등식 실패(return 1)가
    #   **종료코드로 안 나갔다** (전부 0). run.sh 의 `V EXIT=$?` 가 거부를 성공처럼 찍을 수 있었다 (조용히 틀린 경로).
    raise SystemExit(main())
