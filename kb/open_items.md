# 미결 리스트 (Open Items)

> 세션이 바뀌어도 유지되는 미결 사항 추적. 닫을 때 날짜+근거를 남기고 ✅로 옮긴다.
> 등록: 2026-07-27 (MAX 감사 후속).

## ⏭ 다음 세션이 **바로 이어서 할 것** (2026-08-28 등록 · 최종 갱신 **2026-12-28**)

<!-- 갱신 규칙 (2026-12-28 고침 · 사용자 '네 가지 권고대로'): '지금 상태' 는 kb/NOW.md 한 장에만 적는다 (60 줄 아래 · lint 가 본다). 여기는 트랙마다의 줄만 고치고,
     밀려난 내용은 접힌 '지난 갱신 기록' 맨 위에 한 항목으로 옮긴다. 이 제목 줄에는 이어 붙이지 않고 '최종 갱신' 날짜만 바꾼다. -->

**지금 상태 → `kb/NOW.md`** — 도는 계산 · 사용자를 기다리는 것 · 다음 차례 · 지금 건드리지 않는 것을 그 한 장에만 적는다 (새 세션이 저절로 읽는다). 아래는 트랙마다의 줄이다.
- 📚 **litdb 먼저 (전 트랙 · 사용자 12-24 · DEM 세션과 같은 꼴 → CLAUDE.md 첫 절)** — ✅ 근거 지도 `kb/methodology/method_literature_basis.md` (원장 `db/governance/method_basis.json`) 48 줄 · 논문 60 편: 맞음 13 · 범위 안 8 · 다름 8 · 문헌끼리 갈림 9 · **근거 없음 10** · 우리 계산값의 판정은 `litdb/our_dft_baseline.md` 의 새 칸 · 도구 `tools/litdb/basis.py` · 스킬 `litdb-first`. 12-25 부터의 새 카드는 `근거_논문` 칸이, 새 반박 요청서는 '근거 논문' 절이 비면 `kb_wiki.py lint` 가 멈춘다 (옛 카드는 소급 없음). ⏩ **12-27**: 의무 줄 둘 ('우리가 이미 본 것' · '어긋나는 논문') 을 더했다 (DEM 세션과 같은 이름). **지도에서 나온 할 일**: Cl 을 늘릴 때 탄성률의 방향이 문헌 한 편과 반대다 (우리 두 값은 비교 묶음이 달라 방향을 쓰지 않는다) · Li₂S 도핑의 셀 크기 · 폴라론 · 띠틈 문턱은 근거 없음 → 받을 논문 목록 `litdb/_curation/to_get_dft_2026_12_24.md` (58 편 · DOI 다 확인) 첫머리. **남은 일**: 값 표로 찾은 줄만 읽었고 장 통독은 아직이다 — 읽을 순서 `se-lis` · `zn-solvation` · `zn-iodine` · `se-mech` · `se-anode`.
- 🔋 **Zn 배터리 (1저자 = 채정 · 계산 쪽 결정 = 사용자 · 12-21 개설)** — ⏩ **12-31 19:50 사슬 4 의 네 종을 봉인하고 세 줄을 냈다** (`kb/projects/zn_step2g_chain4_2026_12_31.md` · `db/inputs/zn_step2g_2026_12_31` 192 개 · gabia 맨 토막 둘 · hit2 Zn–COO⁻ · kgy Zn–COOH · ✅ 셋 다 걸렸다 (19:54 – 19:58) · 앞 계산 뒤에 저절로) → gabia 가 올라오면 I₃⁻ 둘의 세트 (`zn_step2h_<날짜>` · 개정 7 의 법 · ibb CPU · ✅ 짓기 · 줄 · 판독 · 페이지의 도구는 다 됐다 · 12-31 22:32 · 지어낸 값으로 끝까지 돌려 봤다 · 차례 = `tools/zn/lines/README.md`) → 여섯이 다 오면 3 → 4 · ✅ 물만 두른 아연의 기준값은 더 낮은 쪽으로 정했다 (사용자 12-31 19:56 · 개정 11 active) → ✅ 3 단계 앞부분을 개정 10 의 도구 (`tools/zn/lines/am10/zn_bind.py` · 값을 열기 전에 올렸다) 로 읽었다 (12-31 20:20 · `db/properties/zn_step3a_reading_2026_12_31.json`): 황산 이온의 점검은 **어긋난다** (−0.13 eV · 우리 방법이 음이온을 더 좋아한다 · 이미 거는 0.38 eV 보다 작아 다음 단계의 규칙은 그대로다) · –COO⁻ 와 황산 이온은 가르지 못한다. 바인더끼리 견주는 도구 (`zn_rank.py`) 도 고쳤다 (시험 78 · 깨기 53/53). ✅ 페이지 (`order_page.py`) 와 한 줄 도구의 3 단계 길도 고쳤다 (12-31 밤 · 시험 67 · 34 · 깨기 20/20 · 지어낸 값으로 여섯째 확인까지 끝까지 돌려 봤다). 여섯째 확인의 종은 PAA 의 두 배열이 겹치면 많아야 여섯이다 (3b 등록의 덧). ⏭ 6 · 5 단계의 도구가 남았다. ⏩ **12-30 09:07 사용자 *'권고대로 진행하자 / 상한 1월 7일은 꼭 안지켜도돼'***: 개정 7 (I₃⁻ 네 종을 ibb CPU 에서 다시) · 개정 8 (3 단계 나머지를 판정 전에 시작) active · 개정 9 (01-07 은 목표로만 · 넘을 것 같아도 세우거나 종을 빼지 않는다) active · 셀룰로스 두 종 올라옴 (`e1509a036` · `a166db503`) · ✅ **4 단계 읽음** (`7d545b386` · 첫 물 1.25 · 마지막 물 4.51 eV (용매 없이) · –COO⁻ 의 영향은 Zn 반지름에 따라 바뀌어 가르지 못함 · 4일차 페이지 `docs/collab/zn_day04_2026_12_30.html`) → ⏭ `coo_w4_out1` 을 시작 수 두 배로 다시 (규칙 · 결론에는 안 닿음 · gabia) ⏮ 카드 비준됨 (사용자 12-23 *'Zn 카드 전체 승인'* · `D-2026-12-23-zn-binder-cluster` active). ✅ **0 · 1 단계의 잡이 다 끝났다** (hit2 · 12-23 22:39 · 올린 것 `db/raw/zn_binder_cluster_2026_12_23/hit2_1224_090542` · `4be3b7e87`): 0 단계 통과 (기준 넷 다) · ⚠ **1 단계는 기준 밖** — 프로판산 이온 교환 ΔE −0.592 eV · 기준 −0.44 ± 0.10 · 까닭 = 프로그램마다 연속 용매 셈법이 다르다 · 아세트산 이온은 실험보다 0.38 eV 세게 붙는다 (ΔG −0.437 대 −0.055) → –COO⁻ 가 중성 바인더보다 세다는 말은 받은 값의 차가 0.48 eV 를 넘을 때만 (개정 1). 수치와 까닭 = 허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` §2-5. ✅ **2 단계 준비**: 견적 (hit2 한 대: 카드대로 58 일 · 줄이면 22 – 37 일 / hit2 · gabia · kgy: 8 – 14 일 / 여기에 ibb CPU 40 칸: 5 – 9 일 (ibb 를 잰 뒤 고침) · 가운데 어림 · 종 하나는 한 기계에서) 과 카드 개정 1 `kb/projects/zn_step2_plan_and_cost_2026_12_24.md` · 결정 `D-2026-12-24-zn-binder-cluster-amend1` (**active** · 12-24) · 도구 `tools/zn/zn_search.py` (12-24: 물 모형을 COSMO 로, 차례를 새 점수로 바꿈) · `tools/zn/zn_funnel.py` (개정 1 이 비준돼 있어야 시작한다) · 2일차 페이지 `docs/collab/zn_day02_2026_12_24.html` (웹앱 `/reports/zn-day02` · 아세트산 결과 넣음). ✅ 12-24 낮에 끝난 확인 둘: 새 점수가 결과 전 규칙을 넘었다 (처음 보는 구조 21 개 · 0.056 eV · 계획 §4 · `db/raw/zn_start_score_test_2026_12_24/`) → 이 점수로 줄을 세운다 / 아세트산이 실험보다 세게 붙는 0.38 eV 가운데 Zn 반지름의 몫은 0.08 eV 뿐이다 (허브 §2-5). ✅ **사용자 비준 12-24 오후** (*'이걸로하자 ㅇㅇ'* · 2 단계 열기 · 개정 1 · hit2 · gabia · kgy · ibb CPU 40 칸 · 상한 2 주 · 사용자 12-24 16:23 *'그리고 gabia쪽도 cpu 써도 돼 빠르게 할 수 있잖아'* — gabia 몫 다섯 종 그대로). **⏭**: ✅ 시작 구조를 만들기 전 확인 둘 끝 (12-24 · 새 시작 96 개 · DFT 아홉): COSMO 를 그대로 쓴다 (최저끼리 0.023 eV 낮다) · Zn 종은 두 걸음 (0.011 eV) (계획 문서 §4 · `db/raw/zn_start_water_model_2026_12_24/`) → ✅ 확인할 여덟 종의 시작 구조를 만들어 봉인 (12-24 · `db/inputs/zn_step2a_2026_12_24` · 294 개) → ✅ hit2 · gabia · kgy 의 시작 · watch · 올리기 줄 `kb/projects/zn_step2_start_lines_2026_12_24.md` (사용자가 붙인다) → 셋 다 올라오면 판독 → 둘째 묶음. ⛔ **지문을 박은 파일을 고치지 않는다** — 첫 묶음이 다 올라올 때까지 `tools/zn/zn2_start.sh` 의 PINS 여덟 개. I₂ 판독 고침은 그 뒤에 넣는다 (ibb 점검 쪽 지문은 12-24 에 점검이 끝나 풀렸다). ✅ **ibb 점검 통과** (12-24 · 잡 437342 · hit2 와 가장 크게 1.3 × 10⁻⁷ Eh · 칸 스물짜리 잡 하나 ≈ hit2 한 대 · `kb/projects/zn_step2_ibb_check_2026_12_24.md`) → ✅ **둘째 묶음을 첫 묶음의 답보다 먼저** (사용자 12-24 20:32 · 개정 2 active · 값은 첫 묶음 판독 뒤에만) → ✅ 앞 여섯 종 봉인 (12-24 밤 · `db/inputs/zn_step2b_2026_12_24` · 259 개 · 출처 `db/raw/zn_step2b_starts_2026_12_24/`) → ✅ 요오드 네 종 (i3_paa2r_m · i3_paa2r_h · i3_paa3rr_m · i3_paa3rr_h) 도 봉인 (12-25 · `db/inputs/zn_step2c_2026_12_25` · 192 개 · 출처 `db/raw/zn_step2c_starts_2026_12_25/`) → ⏸ ibb 제출 줄은 쓰지 않는다 (12-27 · 한 번도 안 냈다 · 붙이면 두 번 돈다) → ⏩ **12-27 둘째 묶음을 우리 기계로** (사용자 *'우선 kgy gabia에서 진행하자'*): gabia 여섯 종 (어림 21 – 38 시간) · kgy 요오드 네 종 (첫 묶음이 끝난 뒤 저절로 · 17 – 31 시간 · hit2 로 바꾸면 13 – 24 · 둘 가운데 한 곳에서만) · 줄 `kb/projects/zn_step2b_own_machines_2026_12_27.md` · 스크립트 `tools/zn/zn2b_start.sh` · ✅ 개정 3 active (사용자 12-28 *'네 가지 권고대로'* · 도는 곳만 바꾼다) · ✅ gabia 여섯 종 12-28 00:17:50 시작 (사용자 화면 00:21: 0 / 6) · ✅ 요오드 네 종은 **hit2** 에서 12-28 01:21:02 시작 (사용자 화면 01:24:32 · 단일점 5 / 48) → ⛔ kgy 의 둘째 묶음 줄은 붙이지 않는다 (두 번 돈다). **첫 묶음**: gabia 다섯 종 끝 (12-25 13:40) · hit2 한 종 끝 (12-25 14:03) — 둘 다 17.1 시간 · 어림의 0.45 배 → ✅ 셋 다 올라옴 (12-28 · hit2 `b62ea87ca` · gabia `0d1b5d7f9` · kgy `fdbc71290` · `db/raw/zn_step2a_2026_12_24/`) → ✅ **판독 = '줄이지 않는다'** (`db/properties/zn_step2_first_set_reading_2026_12_28.json`: 여덟 종 가운데 i3_paa1_m 에서 줄인 고르기가 0.029 eV 높다 · 기준 0.02) → 둘째 묶음 열 종에 카드의 고르기로 빠진 이완 · 진동을 더한다 (개정 1 ② · 2 ③) → ✅ **사용자 12-28 02:05 *'kgy로 하자'*** (개정 4 active): 아직 시작 안 한 세 종 (i3_paa3rr_h · zn_paa2r_h · zn_paa3rr_h) 은 kgy · 나머지는 그 자리에서 끝난 잡부터 잇는다 → ✅ **세 기계에 줄을 붙였다** (사용자 12-28 02:34 – 02:35 화면: gabia · hit2 는 옛 런을 세우고 걸렸다 (5 분 뒤 저절로) · kgy 는 02:34:58 시작 · 4 랭크 · `kb/projects/zn_step2d_both_selections_2026_12_28.md` · 스크립트 `tools/zn/zn2d_start.sh` · 어림 gabia 21 – 24 · hit2 26 · kgy 26 시간) → **⏭ 끝나면 기계마다 올리기** (`zn2d_start.sh <기계> upload`) · ⛔ 옛 줄 (`zn2b_start.sh`) 은 이제 붙이지 않는다. ⏭ **zn_paa3rr_m (주 숫자의 종) 은 훑기 폭 0.068 eV (카드의 고르기 · 기준 0.05) → 카드 3 절대로 시작 수를 한 번 두 배로** (묶음마다 480 → 960) → ✅ 고른 45 구조를 봉인 (12-28 · `db/inputs/zn_step2e_2026_12_28` · 출처 `db/raw/zn_step2e_starts_2026_12_28/`) · hit2 의 줄 `kb/projects/zn_step2e_double_starts_2026_12_28.md` (둘째 묶음이 끝나면 저절로 시작 · 어림 10 – 18 시간 · 읽는 법을 계산 전에 적었다) → ✅ **걸었다** (사용자 12-28 08:58:32 · 둘째 묶음이 끝나기를 기다린다). 12-28 08:50 화면: gabia 는 넷 가운데 셋이 끝났고 마지막 zn_paa2r_m 이 돈다 (다시 어림 9 – 10 시간) · kgy 는 첫 종의 이완 열째 (다시 어림 세 종에 20 – 25 시간) · gabia paa2r_h 의 진동 하나는 허수 모드라 러너가 밀어서 다시 이완 · 진동까지 마쳤다 (규칙대로). ✅ **gabia 몫 네 종 끝 · 올라옴** (12-28 16:19 끝 · 16:37 올림 `ebc3aacad` · 잡 233 · 지문 다 맞음 · `db/raw/zn_step2d_2026_12_28/gabia_1228_163729`): 훑기 폭 (카드의 고르기) 0.000 · 0.000 · 0.017 · 0.035 eV 로 다 0.05 안이라 더 늘릴 종이 없다 · 밀어서 다시 이완한 paa2r_h 의 구조 A2 는 그래도 극소가 아니라 빠졌다 (답은 A1 이라 영향 없음) · 에너지는 셈하지 않았다 (열 종이 다 모인 뒤에만). ⛔ 둘째 묶음과 두 배 세트가 다 올라올 때까지 `tools/zn/zn2d_start.sh` · `tools/zn/zn2e_start.sh` 의 PINS 도 고치지 않는다. 채정에게 물을 것: 3 단계 전 — PAA 가 산 그대로인지 Na⁺ 로 중화했는지 · 분자량 · 잰 pH (2일차 페이지에도 적었다) / 6 단계 전 — H 셀 원액의 I₂ : I⁻ 비. 범위 = 교환 · 단계별 탈용매화 · ESP · 요오드종 결합 (2 M ZnSO₄ · 첨가제 없음 · 셀룰로스 산화 처리 안 함 · 허브 §0) · IR/Raman · 투과 장벽 · MD 는 미룸 (취소 아님). ⏭ **4 단계 (물을 하나씩 떼는 에너지) 를 gabia 에 이어서 걸 수 있게 했다** (12-28 · 사슬 길이도 채정의 답도 기다리지 않는 단계): 정의 · 말하는 규칙을 결과 전에 등록 (`db/properties/zn_step4_desolvation_prereg_2026_12_28.json`) · 종 열여덟 (훑은 것 열다섯) 의 시작 구조를 봉인 (`db/inputs/zn_step4_2026_12_28` · 출처 `db/raw/zn_step4_starts_2026_12_28/`) · 도구 `tools/zn/zn_strip.py` · 줄 `kb/projects/zn_step4_desolvation_2026_12_28.md` §5 (둘째 묶음이 끝나면 저절로 시작 · 어림 40 시간) → ✅ 사용자가 12-28 13:14 에 걸었고 **16:29:24 에 저절로 시작했다** (사용자 화면 16:33: 1 / 18 끝 · 랭크 8) → 끝나면 (어림 12-30 아침 – 낮) `zn4_start.sh upload`. 지금 예상은 "Zn 반지름에 따라 바뀐다 — 가르지 못한다" 다. ⛔ 그 묶음이 올라올 때까지 `tools/zn/zn4_start.sh` 의 PINS 도 고치지 않는다. ⏩ **3 단계 앞부분을 먼저 돌린다** (사용자 12-28 13:23 *'셀룰로스 먼저 돌리기'* · `D-2026-12-28-zn-binder-cluster-amend5` active): 사슬 길이와 상관없는 종 아홉 (황산 이온 · –COO⁻ 의 짝 · 셀룰로스) 의 정의 · 말하는 규칙을 결과 전에 등록 (`db/properties/zn_step3a_exchange_prereg_2026_12_28.json`) · 시작 구조 328 개를 봉인 (`db/inputs/zn_step3a_2026_12_28` · 출처 `db/raw/zn_step3a_starts_2026_12_28/`) · 도구 `tools/zn/zn_bind.py` · kgy 줄 `kb/projects/zn_step3a_exchange_2026_12_28.md` §4 (둘째 묶음이 끝나면 저절로 시작 · 어림 3 일) → ✅ 사용자가 12-28 14:35 에 걸었다 (watch 14:35: 둘째 묶음이 끝나기를 기다리는 중) → 끝나면 `zn3a_start.sh upload`. PAA 와 PVDF 의 본 비교는 사슬 길이를 읽은 뒤에 세트를 짓는다 — 도구 `tools/zn/zn_rank.py` 와 순서를 말하는 여섯 조건 `db/properties/zn_step3b_binder_order_prereg_2026_12_28.json` 은 결과 전에 적어 뒀고, 새로 훑을 열 종의 시작 구조도 다 골랐다 (12-29 · 454 개 · `db/raw/zn_step3b_starts_2026_12_29/` · 시작 줄의 틀과 앉히는 차례 `tools/zn/lines/README.md`). 산 꼴과 이온 꼴을 다 내므로 채정의 답 (PAA 의 상태) 은 기다리지 않고, 어느 줄을 앞세울지에 쓴다. ⚠ 앞부분의 판독기는 분자 수가 느는 세 줄에서 1 M 몫이 빠져 있다 (결과 전에 찾음 · 황산의 판정과 교환식에는 안 닿는다 · 등록의 `⏩_정정_2026_12_28`) → 그 세 줄은 `zn_rank.py` 로 읽고, `zn_bind.py` 는 그 묶음이 올라온 뒤 고친다. ⛔ 그 묶음이 올라올 때까지 `tools/zn/zn3a_start.sh` 의 PINS 도 고치지 않는다. ⏩ **5 단계 (ESP 지도) 의 도구와 말하는 규칙** (12-28 · 결과 전): `tools/zn/zn_esp.py` · `db/properties/zn_step5_esp_prereg_2026_12_28.json` — 구조가 모이는 대로 여기서 셈한다 (붙일 줄이 없다). ⏩ **6 단계 (I₂ · I₃⁻ 결합) 의 도구와 말하는 규칙** (12-28 · 결과 전 — 2 단계의 사슬 길이 판독이 –COO⁻ · I₃⁻ 의 결합을 화면에 내므로 그보다 먼저 올렸다): `tools/zn/zn_iodine.py` · `db/properties/zn_step6_iodine_prereg_2026_12_28.json` — 시작 구조를 여기서 훑는 중 (12-29 새벽 — 아홉 종 모두 끝 · `db/raw/zn_step6_starts_2026_12_29/` · 나머지는 어림 하루 반). PAA 쪽 세트는 사슬 길이를 읽은 뒤에, PVDF · 셀룰로스 쪽 세트는 3 단계 뒤에 지어 줄을 드린다 (저마다 어림 70 시간). 채정의 I₂ : I⁻ 비는 I₅⁻ 를 더할지에만 쓴다. ⏩ **12-29 ibb CPU 를 다시 쓴다** (사용자 *'ibb cpu도 사용가능한거니까 Zn 시뮬 관련해서 참고해용'*) — 3 단계 앞부분의 셀룰로스 두 종 (`cell_w5` · `cell`) 만 ibb 로 (칸 40 · 줄 `kb/projects/zn_step3_ibb_line_2026_12_29.md` · 도구 `tools/zn/zn3_ibb.sh` · 가짜 클러스터 시험 68/68 · 변이 23/23 · 개정 6 **active**) → ✅ **14:51:59 시작** (사용자가 줄을 붙임 · 잡 445343 = `cell_w5` 어림 28 – 65 시간 · 445344 = `cell` 어림 10 – 20 시간). kgy 는 나머지 일곱 종이 끝나면 세우고 올린다. ⏭ 3 단계 나머지와 6 단계도 사슬 길이가 정해지면 같은 표에 줄을 더해 ibb 에 낸다. ✅ **3일차 페이지** (12-29 · 사용자 *'오늘자까지의 계산을 html 급으로 정리해서'* · *'처음보는 사람도 이해되게 해주고 csv나 cif 같은거 있음 같이 추출해서 보내자'*): `docs/collab/zn_day03_2026_12_29.html` (`/reports/zn-day03`) · 끝난 열두 종의 구조와 첫 ESP 지도 · 자료 묶음 (CSV 여섯 · 구조 열여섯) · 에너지 비교는 싣지 않았다. 사슬 판독 페이지는 4일차로 낸다 (`tools/zn/lines/chain_page.py --day 4`). ✅ **1 – 3일차 종합본** (12-29 · 사용자 *'1~3일차 다 합쳐서 최종본을 줘봐용'*): `docs/collab/zn_day01_03_2026_12_29.html` (`/reports/zn-day01-03`) · 날짜 페이지 셋은 그대로 두고 겹치는 글을 한 장으로 모았다. ⏩ **12-29 밤**: 둘째 묶음이 다 끝났다 (kgy 19:24 · hit2 20:02 → hit2 것은 21:24 에 올라왔다 · `abe6dbb31` · 지문 1,020 개 다 맞음 / kgy 것은 21:31 · `5a0972473` · 1,004 개 다 맞음) · hit2 의 두 배 세트가 20:13 부터 돈다 · ibb 의 `cell` 이 20:50 에 끝났다 (6 시간 · 어림 10 – 20). 두 배 세트까지 올라오면 세 묶음을 함께 읽는다. ⚠ **12-29 밤에 찾은 것 (값을 셈하기 전)**: 시작 구조를 추린 xTB 점수가 I₃⁻ 가 붙은 사슬 2 · 3 의 네 종에서는 DFT 차례와 맞지 않는다 (상관 −0.24 – −0.07 · 점수로 낮은 넷이 DFT 최저를 0.130 – 0.541 eV 놓친다 · Zn 종은 0.044 안) → **개정 7 을 제안했다** (`D-2026-12-29-zn-binder-cluster-amend7` · proposed · 규칙과 근거 `kb/projects/zn_step2f_iodide_starts_2026_12_29.md` · 숫자 `db/raw/zn_start_score_iodide_2026_12_29/`): 그 네 종만 물의 몫을 ALPB 로 바꾼 점수와 맨 토막의 낮은 꼴에서 출발한 시작으로 다시 훑어 ibb CPU 에서 한 번 더 돌린다 (도구 `tools/zn/zn_again.py`). ✅ **승인 12-30 09:07 KST** ('권고대로 진행하자') → 세트 `db/inputs/zn_step2f_2026_12_29` 를 앉히고 ibb 줄에 네 종을 더했다 (`tools/zn/zn3_ibb.sh` · `f4e221def30b…`). 6 단계의 I₃⁻ 종도 같은 점수로 다시 줄을 세운다. ⏩ **12-30**: 비는 hit2 · gabia 의 CPU 에서 3 단계의 나머지 (PVDF ↔ PAA) 를 사슬 길이의 판정 전에 시작하는 **개정 8 을 제안했고 승인됐다** (`D-2026-12-30-zn-binder-cluster-amend8` · active · 12-30 09:07 KST *'권고대로 진행하자'*). 받을 네 종의 답이 굳은 뒤에만 짓고, 값은 판정이 난 뒤에만 읽는다. 도구 (`zn_chain.py keep --only` · `zn_rank.py build --early` · `read --chain`) 와 기계 줄은 진짜 시작 구조로 끝까지 시험했다. 세트 `db/inputs/zn_step3b_2026_12_30` 를 앉히고 줄을 냈다 (`kb/projects/zn_step3b_binders_2026_12_30.md`). ⏩ **12-30 (준비 · 값 아님)**: 순서를 말하는 여섯째 조건 (첫 껍질의 물을 하나 줄여 세기) 은 3 단계의 나머지를 읽어야 종이 정해지므로 세트가 하나 더 든다 (많아야 네 종 · 하루쯤). 그 규칙을 결과 전에 적었고 (등록의 `추가_기록_2026_12_30_여섯째_확인의_세트`), 도구 (`zn_rank.py build · read --after`) 와 페이지까지 가짜 값으로 끝까지 시험했다. 시작 구조는 여기서 미리 훑는다. 6 단계 (I₂ · I₃⁻) 의 페이지와 자료 묶음을 만드는 도구도 결과 전에 만들어 가짜 값으로 끝까지 돌려 봤다 (`tools/zn/lines/iodine_page.py` · 한 줄 `day_page.sh iodine`). 5 단계 (겉면의 정전 퍼텐셜 지도) 도 구조를 모아 셈하고 페이지와 자료 묶음을 내는 도구를 만들어 지어낸 퍼텐셜로 끝까지 돌려 봤다 (`tools/zn/zn_esp.py pick · run · read` · `tools/zn/lines/esp_page.py` · 한 줄 `day_page.sh esp`). 배좌 사이가 벌어지면 멈추고 여쭙는 문턱이 어느 값에 걸리는지도 값을 내기 전에 등록에 적었다. 진짜 지도는 3 단계의 구조가 다 올라온 뒤 여기서 셈한다 (어림 10 시간). ⏩ **12-30 10:30**: I₃⁻ 네 종이 ibb 에서 돈다 (09:24 시작 · 잡은 `kb/projects/zn_step3_ibb_line_2026_12_29.md`) · 4 단계의 한 종을 시작 수 두 배로 다시 도는 gabia 줄을 드렸다 (`kb/projects/zn_step4b_double_starts_2026_12_30.md` · 시작 44 · 그 가운데 23 은 앞 세트와 좌표가 같아 값이 같은지 본다). ⏩ **12-30 10:48 — 그 한 종이 gabia 에서 돌기 시작했다** (단일점 44 부터 · 저녁 7 시쯤 끝 → `zn4b_start.sh upload`). I₃⁻ 와 Zn 이 함께 붙는 종 (`i3_zn_paa3rr_m`) 의 시작 점수도 DFT 로 확인했다: 새 점수가 그대로 맞는다 (`db/raw/zn_start_score_i3_zn_2026_12_30/` · 규칙은 결과 전에 적은 것). 사용자 물음 *'–COO⁻가 첫 물을 더 쉽게 떼는지는 … 이걸 위해서 시뮬레이션은 더 진행되고 있는건가?'* → 없다. 물을 연속 매질로 다룬 모형에서 Zn 반지름에 답이 걸려 있어 같은 계산을 더 돌려도 안 풀린다 → 둘째 껍질의 물까지 분자로 넣는 계산을 설계해 반박 HD 로 묻고, 그 뒤에 승인을 여쭙는다. ⏩ **12-30 16 시쯤 — HD 의 글을 드렸다** (`kb/reviews/codex_HD_prompt_zn_binder_cluster_rules_2026_12_30.md` · 두 곳에 같은 글). 미리 해 본 것: 물 열둘을 둘째 껍질에 두면 Zn 반지름에 따른 이동은 작아지지만 (−0.22 → −0.15 · −0.06 → +0.01 eV) 둘의 차는 그대로 0.16 eV 움직인다 — 껍질만 더해서는 안 풀릴 수 있다. ⏩ **12-30 17:00 — agy (⚑보조) 의 HD 회신이 왔다 (NO-GO)**: 지금 규칙과 판독 도구로는 읽지 말라 · 첫 물 떼기는 여기서 멈추라 (C). 우리가 다시 보니 도구의 허점은 맞고 (읽은 값에는 안 걸렸다), 가장 위험한 것은 답이 없는 종을 까닭을 안 보고 '떨어졌다' 로 적는 것이다. 문헌 한 줄 (wei2022) 을 잘못 옮긴 것도 맞아서 바로잡았다. `kb/reviews/agy_HD_reply_zn_binder_cluster_rules_2026_12_30.md` · `kb/reviews/claude_HD_checks_2026_12_30/README.md` → 규칙과 상관없는 허점은 12-30 저녁에 고쳤다 (원본은 묶여 있어 고친 사본으로 읽는다 · `tools/zn/lines/reading_fixes.py` · 묶어 둔 줄이 다 올라오면 `apply --uploaded`) → ⏭ Codex 의 회신이 오면 대조표 → 규칙을 여쭌다 (사슬 판정 전 = 12-31 저녁). ⏩ **12-31 16:00 – 16:17 — 기다리던 것이 다 올라왔다** (지문 · 누출 이상 없음): I₃⁻ 네 종 (`cc1075020` · `e60942d46` · `3a749615d` · `05f84bacc`) · 4 단계의 한 종 (`1e23d70d1` · 읽음 · −0.012 eV · 결론 그대로 · 4일차 페이지 고침) · 3 단계 앞부분의 일곱 종 (`0141481ae` · 아직 안 읽음). ⏩ **12-31 15:52 — Codex 의 HD 회신 (NO-GO)** → 대조표와 개정 10 의 전문을 썼다 (`kb/reviews/claude_HD_reconcile_zn_binder_cluster_rules_2026_12_31.md`). ✅ **12-31 16:47 — 사용자가 개정 10 을 권고대로 승인했다** (*'권고대로'* · `D-2026-12-31-zn-binder-cluster-amend10` active · 규칙 스물셋 · 엇갈린 다섯 칸은 표 3 절의 권고) → ✅ 사슬 쪽 판독 도구를 고쳐 먼저 올리고 (`e4eaa425c` · `tools/zn/lines/am10/`) ✅ **12-31 17:16 — 사슬 길이를 읽었다: 사슬 4 를 더한다.** 2 → 3 에서 다섯 수 가운데 둘이 0.05 eV 를 넘었다 (교환 ΔG –COO⁻ −0.067 · I₃⁻ 결합 –COO⁻ −0.078 eV). 고르기에는 민감하다 (문턱을 넘은 양이 훑기 폭보다 작다) — 등록한 규칙대로 간다. 다른 코드로 ORCA 출력에서 다시 셈해도 같다 (`kb/reviews/claude_HD_checks_2026_12_30/chain_recheck.out`). 판독 `db/properties/zn_step2_chain_reading_2026_12_31.json` · 5일차 페이지 `docs/collab/zn_day05_2026_12_31.html`. → ⏭ 여섯 종 (paa4rrr · zn_ · i3_ × –COOH · –COO⁻) 의 시작 구조를 찾는 중 → 01-02 쯤 줄을 낸다 → 3 → 4 의 판정 (01-04 쯤 · 넘으면 묻는다). 3 단계의 교환 · 결합은 그 뒤에 읽는다. ✅ 판독 도구: 3 단계 (앞부분 12-31 20:20 읽음 · 바인더의 페이지 `25b6fea09`) · 사슬 4 (`c0e9ec27d`) · 6 단계 (요오드 · 12-31 23:43 · 지어낸 값으로 세트 짓기부터 페이지까지) 를 개정 10 으로 고쳤다. ✅ 5 단계 (겉면의 퍼텐셜) 도 01-01 00:02 에 고쳤다 — 이제 2 – 6 단계의 판독 도구가 다 개정 10 이다. 셀룰로스의 지도는 여기서 먼저 셈하는 중이다 (`--early`). ✅ **반박 HH 를 마쳤다 (01-01 05:13)**: 회신 둘 (agy 02:10 ⚑보조 · Codex 02:11) 이 다 도구를 고치라고 했고 이미 낸 두 판정은 맞다고 했다 → 2 – 6 단계의 판독 도구와 페이지를 고쳐 넣었다 (`tools/zn/lines/am10` · 시험 1,250 가지 · 일부러 낸 고장 238 가운데 236 을 잡고 둘은 해가 없다) · 대조표 `kb/reviews/claude_HH_reconcile_zn_reading_tools_2027_01_01.md` · 등록 셋에 결과 전 추가 기록 · 요오드를 돌리는 원본 (`tools/zn/zn_iodine.py`) 에도 '토막과 공유 결합' 을 가르는 자를 넣었다. ✅ 갈린 칸 하나는 정했다 (사용자 2027-01-01 07:22 *'셋 다 권고대로'* · HH 대조표 3 절): 요오드의 규칙 18 은 그대로 · '음이온 둘이 맞닿은 쪽의 오차는 따로 재지 않았다' 를 함께 적는다 (판독 · 페이지 · 자료 묶음에 넣었다). ⏭ **01-01 01:01 — PVDF 를 입힌 분리막 두 편 (Zn-34 · Zn-35) 을 읽고 넣었다**: 3 단계 등록의 추가 기록 · 근거 지도 `zn.binder_only_coating` · 바인더 페이지의 '이 값이 말하지 않는 것' 과 '물어볼 것'. 규칙과 세트는 그대로다. 남은 것 = 채정의 답 (바인더만 입힌 막의 대조 · 사용자가 물어보기로 함).
- 🧪 **Li₂S 양극 도핑 (12-08 개설 · 사용자 *'용훈 포메이션에 li2S 관련해서 … 진행해보자 · UMA로 스크리닝해서 우리 cascade 하는 느낌으로 보기'*) · 1저자 = 재민 (실험 쪽 · 사용자 확인 12-08 · 사용자 = 계산 담당)** — ✅ **2 단계의 DFT 두 줄을 읽었다 (01-01 · `13a6c7bb7` · `b28894a9c` · `db/properties/li2s_cathode_doping_stage2_ab_reading_2027_01_01.json`)**: 도펀트 여섯 모두 비용과 녹이는 에너지가 UMA 와 문턱 안에서 맞는다 · 'Zn 은 Al · Ga · Br · Cl 보다 앞' 이 DFT 의 두 셀에서도 남았다 · Zn 과 Mg 는 가르지 못한다 → **▶ 장벽 줄 (kgy GPU · `kb/projects/li2s_stage2c_kgy_line_2027_01_01.md` · 22 잡 · 어림 4 – 12 시간 · 상한 14) 을 드렸다** · 앞의 것: ⏩ **S0-5 끝 · 회수 · 판독 끝 (12-23 · 여섯 잡 다 ok · GPU 103.95 / 150 시간 · `a70b75372`)** → ⏸ **S0-6 (UMA) 끝 · 고르기에서 멈춤 (12-24 09:06 · 과제 155/155 · 미수렴 0 · DFT 0 시간)** → ✅ 올라온 기록 판독 (`3457a0e97`): 까닭은 구리가 아니라 **요오드 상 하나** (UMA 가 2.4 배로 부풀리고 아주 낮게 봄 · 허브) → 그 상을 빼면 이긴 상은 ZrS₂ · Li₂Se · LiI · Li₃CuS₂ (다 닫힌 껍질 · 입력 있음 · 금속용 설정 필요 없음) → ✅ **부피 규칙 사용자 비준 12-24 오후** (`D-2026-12-24-li2s-stage0-volume-guard` active) → ✅ **S0-7 끝 · 회수 (`ad4bf4feb` · vc-relax 넷 다 ok · GPU 0.63 / 10 시간) → G0 판정 = 여섯 기준 모두 통과** (12-24 오후 · `db/properties/li2s_cathode_doping_stage0_g0_2026_12_24.json`) → ✅ **E4 (띠틈 · S0-8) 끝 · 올라옴 (12-28 · `eb3dfacac`) → G1 판정 = 통과** (`db/properties/li2s_cathode_doping_stage0_g1_2026_12_28.json`) → ✅ **1 단계 UMA 시간 상한 = GPU 한 장 72 시간** (사용자 12-28 01:56 *'상한 72시간 승인'* · `D-2026-12-28-li2s-stage1-uma-cap` active · 어림 35 – 39 시간 · 큰 셀 규칙이 걸리면 51 시간쯤) → ✅ **1 단계 준비 끝 (12-28)**: 시작 줄 `kb/projects/li2s_stage1_kgy_line_2026_12_28.md` (kgy GPU · 어림 35 – 50 시간) · 등록 카드 `db/properties/li2s_cathode_doping_stage1_prereg_2026_12_28.json` · 기준상 목록은 12-16 봉인에 이미 있어 gabia 줄이 필요 없다 → ✅ **시작했다** (사용자 · 12-28 09:00:05 화면: 조각 둘 · 과제 34,160 = 봉인한 계획과 같다 · 0 단계와 견주는 대조 다섯을 지나 기준상을 돈다 · 수렴 못 함 0) → ✅ **올라왔고 순위를 읽었다 (12-30 · `acb3504e9` · 41.3 / 72 시간 · `db/properties/li2s_cathode_doping_stage1_reading_2026_12_30.json`)**: 위 다섯 Zn · Al · Ga · Mg · Cl (여섯째 Br 과 Cl 은 비김) · 여섯 다 '준안정' 표지 · 층 3 으로 빠진 것 열여섯 · Mg · Al 이 Ca · Y 보다 싸다는 견줌은 맞는다 · 값은 원자료에만 → ✅ **반박 HC 의 두 회신을 반입했다 (12-30 낮 · 둘 다 처음 안 그대로는 시작하지 말라 · 대조표 `kb/reviews/claude_HC_reconcile_li2s_cathode_doping_stage2_2026_12_30.md`)**: 판독기의 허점 (보류된 도펀트가 순서에 든다) 은 우리 실수 · 순위의 거의 전부가 셀 크기에 흔들리는 비용 하나에서 나온다 · 남는 말은 (큰 셀에서) Zn 이 맨 앞 하나 → ✅ **고친 2 단계 비준 (사용자 12-30 12:04 *'권고대로해'* · 여섯 도펀트 · 큰 셀의 배치를 UMA 로 다시 찾기 → 비용과 녹이는 에너지 → 장벽 · 띠틈은 미룸 · GPU 14 – 46 시간 (상한 60) · vc-relax 여덟 (많아야 10))** → **▶ ① 큰 셀 다시 찾기 (kgy GPU · 12-30 14:23 시작 · 어림 1 – 2 시간 · `kb/projects/li2s_bigcell_kgy_line_2026_12_30.md` · 구동기 `tools/doping/li2s_bigcell.py`)** → ② 판독기 고침 · 여섯의 DFT 대상 · 큰 셀 단일점 → 줄 둘 (kgy · gabia) → 🟡 **2 단계 규칙은 순위 전에 적어 뒀다 (12-28 밤 · 비준 대기 · `D-2026-12-28-li2s-stage2-dft-check` · `kb/projects/li2s_stage2_plan_2026_12_28.md`)**: 장벽은 UMA 안장점에서 DFT 한 번씩 · GPU 13 – 46 시간 · 상한 60 제안 (NEB 로 다시 풀면 18 – 25 일 더) · ✅ 구동기와 시작 줄의 틀은 만들어 가짜 기계에서 끝까지 돌려 봤다 (12-29 · `tools/doping/li2s_stage2.py` · 앉히는 차례 `tools/doping/li2s_stage2_line/README.md`) → 1 단계 읽기 (결과를 보기 전에 Matsuda 2024 를 읽는다 — 아직 서랍에 없다 · `litdb/_curation/to_get_dft_2026_12_24.md` 3 번 · 4 번 Landgraf 2025 는 12-28 에 공개 전문으로 읽고 허브에 적었다) · 그 사이 `li2s_screen.py` 의 시험 문장 셋을 넣는다 (보충 변이 12-24 끝 · 빨강 267 · 초록 3 = 시험의 틈 · 허브에 문장 그대로) · 허브 `kb/projects/li2s_cathode_doping_track_2026_12_08.md` · 카드 `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` · `D-2026-12-08-li2s-cathode-doping-screen` (**active** · 사용자 비준 12-08 *'다 권고대로 할게'* · 739cede4 · 계산 0 건) · 출발점 = 실험 쪽 주간보고 (12-07) p4 도핑 표 3 편 (Li₂Se₀.₂S₀.₈ · Zr⁴⁺ · Cu⁺/I⁻ — 원문 litdb 에 없음 · 주간보고 PDF 는 저장소에 안 둠) · 닫힌 li2s 유리 계열의 재개가 아니다 (대상 = 결정 Li₂S 양극) · ✅ 논문 셋 digest (12-08 · 논문 에이전트 표준 · litdb §J-107 Zr · J-108 Cu/I · J-109 Se · 1a8bbd1b) → 카드 §10 입력 = 허브 §5b (개정 후보 — 카드 · 결정은 안 고침) · ✅ **카드 초안 개정 1** (12-08 · 사용자 *'저건 권고대로해 · 새로운 포메이션의 시작이니까 처음을 잘 잡고 해보자'* · 개정 다섯 + 쓰다가 찾은 셋 — 무도핑 장벽은 정의 안 됨 → E3 기준 = 같은 셀 먼 경로 · Cu_Li 도 공공 없음 · 다공공 E2 초안 정의) · 상한 = 잡 수 (사용자 권고대로) · ✅ **agy 반박 FE 회신 받음** (12-08 · ⚑보조 · *'코드 보류 · P0 여섯'* · `kb/reviews/agy_FE_reply_li2s_cathode_doping_card_2026_12_08.md`) → 처분표 `kb/reviews/claude_FE_reconcile_li2s_cathode_doping_card_2026_12_08.md` (숫자 다 재현 · 반영 대부분) · ✅ **사용자 결정 일곱 = 다 권고대로** (12-08 *'다 권고대로 ㅇㅇ'* · 질문에 ③ 기준상 DFT vc-relax 예외 ≤ 6 잡 허락이 같이 들어 있었다 · ② 는 권고 본문 '이대로' = 세 층 · ⑦ 기계는 아직 사용자) → ✅ **카드 초안 개정 2** (12-08 · 카드 키 `초안_개정_2 (2026-12-08 · 비준 전 · 계산 0 건)` · §2 E1–E4 다시 씀 (껍질 LP · 풀어내기 · <100> 홉만 · nscf 4×4×4) · G0 셀당 0.10 eV · G1 전자 굳은 문 (0 단계 끝 판정) · G2 0.261 eV 세 층 · 새 절 §11 도구 계획 · §12 1 단계 명단 27 · 배치 ≈ 33,224 · 순위 E_eff · K = 5 (초안)) → ✅ **비준 12-08** (사용자 · 명단 · 순위 · U 값 · UMA NEB 설정 · 기계 다 권고대로 · 739cede4) → ✅ 코드 (§11) 0 단계 도구 (12-08 · 새 셋 `tools/doping/li2s_{orbits,screen,doping_mutations}.py` + `dissolution_energy.py` 껍질 LP · `build_neb_inputs.py` 중성 셀 · selftest 다 통과 · 깨기 147/147) → ✅ 개정 1 D01–D16 권고대로 (사용자 12-08 *'ㅇㅇ 권고대로'* · `D-2026-12-08-li2s-cathode-doping-amend1-open-decisions` active · 매니페스트 `db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json` 봉인 전 · 남은 것 = 기계 칸 30 · ⚠ 봉인 전 카드 파일 고치면 봉인 거부) → ⏭ 기계 칸 (gabia · MP · UMA B₀) → 봉인 → 0 단계 대조 잡 · Codex 에는 토큰이 열리면 같은 글. ⏩ **12-11 Codex FE 독립 회신 수령 (`agy/evac-2026-12-09`)**: **NO-GO** (생산 0단계 발사 보류 · 계산 0건 · `kb/reviews/codex_FE_reply_li2s_cathode_doping_card_2026_12_11.md` · 증거 `kb/reviews/codex_FE_evidence_2026_12_11/` · 두 곳 처분표 `kb/reviews/claude_FE_reconcile_li2s_cathode_doping_card_2026_12_11.md` ⚑ agy 정리) — 독립 반례 12/12 우리 재현 100% 일치: **P0 넷** (① G0 표본·역할·단위 미검사 ② 봉인↔비준·`b0-fit` 부피 미대조 ③ 호스트 Li/S 안티사이트·중복 궤도·영상 없는 NEB·QE 조성 미결속 ④ 미완결 QE SCF/NSCF·이완 세그먼트 채택) + **P1 둘** (3³→4³ 이식 비불변·G4 탈출 결측 시 먼 KRA 생략 · 미승인/G4 결측 시 stage2 명단 출력) + **결과 전 문구 3건** (Q4 제한상 DFT E1 명칭 · Q6 근접 Zr 두 자리 E4 상반 분기 · Q7 PBE 전용 중단 문구) → ✅ **12-11 병렬 코드 수정 · 재검증 완료 (`1121cebc5`)**: 4파일 수정 (`tools/sei/extract_gap.py` 는 `b2o3` 개정 7 고정 SHA `30d0933b…` 원본 보존) · selftest 40/111/34/133/45/18 · 변이 **197/197 빨강** · Codex 반례 **12/12 차단** → ✅ **12-11 결과 전 문구 3건 비준(`07ba98dae` · 카드 `⏩_문구_정리_2026_12_11_결과_전` + `manifest.json` 카드 SHA 동기화 + `gate_g1` Q6 구현 · selftest 112/112 · 변이 198/198 빨강) + 좁은 Codex 재확인 프롬프트 `FH` 작성** (`kb/reviews/codex_FH_prompt_li2s_cathode_doping_r2_2026_12_11.md`) → ⏩ **12-11 Codex FH 회신 수령 (`NO-GO` · 30칸 자료 수집·입력 GO · 봉인/Stage 0 보류 · `kb/reviews/codex_FH_reply_li2s_cathode_doping_r2_2026_12_11.md` · 증거 `kb/reviews/codex_FH_evidence_2026_12_11/` · 처분표 `kb/reviews/claude_FH_reconcile_li2s_cathode_doping_r2_2026_12_11.md` ⚑ agy 정리)** — 원래 FE 12/12 전부 해소·`extract_gap.py` 보존 확인 · 신규 반례 5스크립트 100% 재현 일치: **P0 넷**(① `B₀` 봉인 재적합 대조 ② G0 힘 원자 수·단위 대조 ③ QE 7.4.1 `verbosity='high'` 2중 k표 오판독+k경로 검증 ④ 양쪽 구조표 필수+`bfgs failed` 차단) + **P1 셋**(⑤ Q6 G0 차이 직접 소비 ⑥ 타 트랙 결정 ID·부분 G4·G3 누락 차단 ⑦ 예상 궤도/홉 ID 필수) + **P2 하나**(카드 §2 `+U` 옛 문장 폐기 표지) → ✅ **12-13 FH R2 수정 · 검증 완료 (`ca18bd181` · 합본 `290ed5d8e`)**: 5파일 수정 (`extract_gap.py` `30d0933b…` 원본 보존) · selftest 40/120/34/137/45/18 · FH 변이 **42/42 빨강** · FH 5스크립트 & FE 12/12 전부 차단/통과 · 3차 재확인 프롬프트 **`FK`** 발송 → ⏩ **12-13 Codex FK 회신 수령 (`NO-GO` · 30칸 작성 GO · 봉인/0단계 보류 · `kb/reviews/codex_FK_reply_li2s_cathode_doping_r3_2026_12_13.md` · 증거 `kb/reviews/codex_FK_evidence_2026_12_13/` · 처분표 `kb/reviews/claude_FK_reconcile_li2s_cathode_doping_r3_2026_12_13.md` ⚑ agy 정리)** — FE 12/12 + FH 5스크립트 + QE 7.4.1 이중표 + `extract_gap.py` 보존 확인 · 추가 변형 반례 5/5 JSON 재현 일치: P0 4건(Zr `C*` 2행 직접 차 · 국소 힘 좌표/자리표 재계산 · SCF `NaN` · 36점 k격자 등가점/다중도) + P1 7건(고정 계획·양수 `B₀`·G1 자리 추정 제거·QE 경로·`NaN` 좌표·순위 명단/상태/면제) + P2 1건 → ✅ **12-13 FK R3 수정 · 검증 완료 (`1a3db024c` · 합본 `987bf17d1`)**: 3파일 수정(`extract_gap.py` `30d0933b…` 원본 보존) · selftest 40/132/34/140/45/19 · 표적 변이 **78/78 빨강(`expected_fail=78 · exception=0`)** · FK 5스크립트(`fk_qe_probe` 17/17 · `fk_qe_full` 64·36 PASS) & FE 12/12 전부 차단/통과 · 4차 재확인 **`FN`** 수령 (12-13 · 5/5 JSON 재현 일치 · `kb/reviews/codex_FN_reply_li2s_cathode_doping_r4_2026_12_13.md` · 처분표 `claude_FN_reconcile_li2s_cathode_doping_r4_2026_12_13.md` ⚑ agy 정리 · **NO-GO**: 30칸 미봉인 초안 GO · 봉인·0단계 차단 P0 4 + P1 2 · 순위 전용 P1 3 분리). → **R4 봉인·0단계 6건 수정 완료** (`81433d283` / 합동 기준 `20ebe864c` · 7종 selftest PASS · FN+FK 변이 72/72 빨강 `exception=0` · `fn_g0`/`fn_qe`/`fn_manifest` 전건 통과 · `extract_gap.py` 불변 · 순위 전용 P1 3건 0단계 뒤로 분리) → ⏭ 5차 좁은 재승인 **`FQ`** (`kb/reviews/codex_FQ_prompt_li2s_cathode_doping_r5_2026_12_13.md`) Codex 병렬 발송. → **5차 `FQ` 수령 (12-13 · 5/5 재현 일치 · `codex_FQ_reply_li2s_cathode_doping_r5_2026_12_13.md` · 처분표 `claude_FQ_reconcile_li2s_cathode_doping_r5_2026_12_13.md` ⚑ agy 정리 · 30칸 초안 GO · 봉인/0단계 NO-GO: 봉인 2건 + 0단계 2건)**. → **R5 전건 수정 완료 (`7b6e3f5f8` = `CODE_COMMIT_R6` · 6종 selftest PASS · 변이 104/104 빨강 `exception=0` · `fq_*` 5종 통과 · `extract_gap.py` 불변)** → ⏭ 6차 재승인 **`FT`** (`kb/reviews/codex_FT_prompt_li2s_cathode_doping_r6_2026_12_13.md`) Codex 병렬 발송. → **6차 `FT` 수령 (12-13 · ZIP 60/60 · `codex_FT_reply_li2s_cathode_doping_r6_2026_12_13.md` · 처분표 `claude_FT_reconcile_li2s_cathode_doping_r6_2026_12_13.md` ⚑ agy 정리 · 초안 GO · 봉인/0단계 NO-GO: P0 5 + P1 2 + P2 1)**. → **R6 수정 완료 (`b20cbf1c7` · 6도구 144/20/40/140/PASS/34 · 핵심변이 133/133 RED · `extract_gap.py` 불변) → 7차 좁은 재승인 `kb/reviews/codex_FW_prompt_li2s_cathode_doping_r7_2026_12_13.md` 발송 준비 끝 (GO 즉시 `kgy` 0단계 투입 대기)**. → **7차 `FW` 수령 (12-14 · ZIP 74/74 · `codex_FW_reply_li2s_cathode_doping_r7_2026_12_13.md` · 처분표 `claude_FW_reconcile_li2s_cathode_doping_r7_2026_12_14.md` ⚑ agy 정리 · 초안 GO · 봉인/0단계 NO-GO: P0 4 + P1 1 + P2 1)**. → **R7 수정 완료 (`9b17c9c30` · `li2s_screen` 148/148 · 핵심변이 152/152 RED · `extract_gap.py`/`dissolution_energy.py` 불변) → 8차 좁은 재승인 `kb/reviews/codex_FZ_prompt_li2s_cathode_doping_r8_2026_12_14.md` 발송 준비 끝 (GO 즉시 `kgy` 0단계 투입 대기)**. → **8차 `FZ` 수령 (12-14 · ZIP 83/83 · 반례 4/4 일치 · `codex_FZ_reply_li2s_cathode_doping_r8_2026_12_14.md` · 처분표 `claude_FZ_reconcile_li2s_cathode_doping_r8_2026_12_14.md` ⚑ agy 정리 · FW 6묶음 전부 차단 · 남은 필수 3건: `P0-1` 소수식 · `P0-2` 순방향 `host.uma` · `P1` E3 원값)**. → **R8 수정 완료 (`18b9808a2` · `li2s_screen` 151/151 · 핵심변이 167/167 RED · `extract_gap.py`/`dissolution_energy.py` 불변) → 9차 좁은 재승인 `kb/reviews/codex_GC_prompt_li2s_cathode_doping_r9_2026_12_14.md` 발송 준비 끝 (GO 즉시 `kgy` 0단계 투입 대기)**. → **9차 `GC` 수령 (`codex_GC_reply_li2s_cathode_doping_r9_2026_12_14.md` · ZIP 93/93 & 4/4 일치): 30칸 채움·공식 봉인 GO 획득 / 0단계 NO-GO (`li2s_screen.py` P0 1 + P1 1 + 비차단 P2/P3 · 수정 대기)**. → **R9 수정 완료 (`6463ae555` · `li2s_screen` 154/154 · 핵심변이 178/178 RED · `extract_gap.py`/`dissolution_energy.py` 불변) → 10차 좁은 재승인 `kb/reviews/codex_GF_prompt_li2s_cathode_doping_r10_2026_12_14.md` 발송 준비 끝 (공식 봉인 GO 유지 · 0단계 GO 즉시 `kgy` 투입 대기)**. → **10차 `GF` 수령 (`codex_GF_reply_li2s_cathode_doping_r10_2026_12_14.md` · ZIP 108/108 & 6/6 일치): 공식 봉인 GO 유지 · 0단계 조건부 GO (P0 해소 · `_dec_sub` 4줄 수정+회귀로 별도 11차 재심 없이 최종 GO 해제 착수)**. → **✅ 최종 GO 마감 (`105308532` · `_dec_sub`+P2/P3 완료 · `li2s_screen` 157/157 · 핵심변이 183/183 RED · `gf_precision` 15/15 + 산술 432/432 통과 · 별도 11차 재심 불필요 → `kgy` 공식 봉인·0단계 즉시 착수 가능)**. ⏩ **S0-8 끝** (kgy · 12-25 01:07:42 · SCF 5/5 · nscf 5/5 · 4.56 / 10 GPU-h · 사용자 화면 12-27 11:03) → 올리는 줄 (`kb/projects/li2s_stage0_s08_kgy_blocks_2026_12_24.md`) → G1 판정. ⏩ **12-30 저녁 — 큰 셀을 읽었고 DFT 두 줄을 만들었다**: Zn · Al · Ga 의 가장 낮은 배치가 바뀌었다 (빈자리가 도펀트 바로 옆 · `e625843aa` · GPU 1.2 시간 · `db/properties/li2s_cathode_doping_bigcell_reading_2026_12_30.json`). 두 셀과 세는 법 셋에서 다 남는 말 = 'Zn 은 Al · Ga · Br · Cl 보다 앞이고, Zn 과 Mg 는 가르지 못한다'. → ⏭ 붙일 줄 둘: 작은 셀 kgy `kb/projects/li2s_stage2a_kgy_line_2026_12_30.md` (42 잡 · 어림 6 – 24 시간 · 상한 30) · 큰 셀 gabia `kb/projects/li2s_stage2b_gabia_line_2026_12_30.md` (25 잡 · 3 – 9 시간 · 상한 12 · B₂O₃ 가 끝나면 저절로). 기준상은 여덟이 아니라 아홉 (우리 실수 · 승인받은 열 안) · 큰 셀 입력의 k 점 꼴을 고쳐 메모리를 반으로 줄였다. → 판독기 `tools/doping/li2s_stage2_read.py` 는 결과 전에 썼다 (시험 69 · 등록의 추가 기록 2) → 올라오면 읽고 → 장벽: 도는 도구 · 붙일 줄의 틀 · 판독을 12-31 새벽에 미리 썼다 (읽는 법은 등록의 추가 기록 3 · ✅ 두 줄이 올라온 뒤 01-01 에 저장소에 넣었다). ⏩ **12-31 16:19 — DFT 두 줄이 돌기 시작했다** (kgy 작은 셀 51 잡까지 · gabia 큰 셀 25 잡).
- 🧲 **Ag–C 리튬 확산 (요청 = 태영 · 12-23 개설 · 1저자 = 태영 · 사용자 확인 12-24 · 계산 쪽 결정 = 사용자)** — 사용자 12-23 *'관련해서 확인해보고 이것도 계획을 짜보고 codex, agy 리뷰 받고 진행해보자 용훈 포메이션에 또 별도로 넣으면 좋을듯'* · 도는 곳 = kgy. 허브 `kb/projects/agc_li_diffusion_track_2026_12_23.md` · 카드 `db/properties/agc_li_diffusion_estimand_2026_12_23.json` · `D-2026-12-23-agc-li-diffusion` (**proposed**) · 셀 셈 `db/inputs/agc_li_diffusion_2026_12_23/cells_check.py` · 에너지 0 건. 묻는 것 = 리튬이 든 탄소 면 · Li–Ag 합금 면 · 둘이 맞닿은 틈에서 Li 가 움직이는 데 드는 에너지 × 리튬화 세 상태 (LiAg+LiC₁₂ · Li₃Ag+LiC₆ · Li+LiC₆) · 은 분율은 장벽만으로 안 정해져 띠로만 · 절대 확산 계수는 안 냄. **⏭**: ① ✅ 반박 GY 를 Codex · agy 에 보냄 (사용자 12-24) → ✅ **Codex 회신 12-24 = NO-GO (비준 보류)** — P0 넷 (운반자를 Q 로 골라 E_m 까지 정함 · 호스트와 이어짐의 정의 · 작은 셀 보정 옮기기 · Maxwell 값을 위쪽 한계로 읽음) · 우리 코드로 다 재현 (`kb/reviews/codex_GY_reply_agc_li_diffusion_card_2026_12_24.md` · `kb/reviews/claude_GY_repro_2026_12_24/README.md`) → ✅ **agy 회신 (⚑보조) 도 12-24 = NO-GO** (`kb/reviews/agy_GY_reply_agc_li_diffusion_card_2026_12_24.md`) → ✅ 우리 재현 · **대조표 끝** (`kb/reviews/claude_GY_reconcile_agc_li_diffusion_card_2026_12_24.md` · 엇갈린 칸 여섯) → ⏸ **보류 · 🔔 용훈 포메이션 대기 항목** (사용자 12-24 *'태영이로부터 회신문이 더 있을 예정이라서 그거 참고하고 다시 진행하자'* · *'기억하고 있어봐'*): 태영 회신이 오면 대조표와 나란히 읽고, 그때 두 물음 (첫 판 = 0 단계 + 끝 상태 셋 C6 · A3 · I3 · 엇갈린 칸 여섯) 을 다시 여쭙는다. 그 전에는 카드 · 도구를 안 고친다 · 두 곳이 같이 권한 논문 둘 (Thomas 2024 · Zhou 2025) 은 12-24 litdb 에 들어왔다 → 카드에서 바뀌는 것 일곱 = 허브 §5-1 (덮임 경향 · 0.17 eV 근거를 뺀다 · Li₃Ag 는 D0₃ 하나의 값 · 합금 기준 둘) · ✅ 경로 도구의 결함 다섯은 먼저 고쳤다 (12-24 낮 · 허브 §6) + 태영 답 (면을 따라가나 · 층을 가로지르나) → 개정 1 → **사용자 비준** ② 태영에게 물을 것 다섯 (허브 §5 · 'drt' = DFT 는 사용자가 답함 · 요청문은 사용자가 보낸다) ③ 비준 뒤 도구 → 0 단계 대조 → '끝' 세 모형. 상한 320 GPU 시간 (kgy 약 두 주).
- 🧂 **SIB (소듐 이온전지 음극의 SEI · 1저자 = 진홍 · 12-30 개설 · 우리 몫 = DFT · MLIP · COMSOL = 동재 · 계산 쪽 결정 = 사용자)** — 허브 `kb/projects/sib_dft_mlip_track_2026_12_30.md` · ✅ 받을 논문 47 편 (`litdb/_curation/to_get_sib_2026_12_30.md`) 과 논문 에이전트 프롬프트 (허브 §3) · litdb 네 번째 축 (`INDEX_SIB.md`) → ✅ PDF 47 편은 다 받으셨다 (12-30) → ✅ 듀엣이 읽기 시작했다 (12-30 저녁 · 태그 `SIB` · DFT 58 편보다 먼저) → ✅ 1 – 16 번 카드가 다 들어왔다 → ✅ 보고량 카드 (환원 차례) 초안 · 봉인한 시작 구조 171 개 · 도구 · kgy 줄 · 반박 글 HF (12-30 밤 · `db/properties/sib_reduction_order_estimand_2026_12_30.json` · `D-2026-12-30-sib-reduction-order` active · `kb/projects/sib_reduction_line_2026_12_30.md`) → ✅ 1 단계를 kgy 와 ibb 의 CPU 로 나누는 줄 (12-31 아침 · `kb/projects/sib_reduction_ibb_line_2026_12_31.md` · 판독의 버그 하나를 시작 전에 고쳤다) → ✅ 사용자 승인 (12-31 15:51) → ⏩ 1 단계가 돈다 (12-31 16:17 kgy · 16:18 ibb 잡 451293 – 451296 · 어림 1 – 2 일 · 상한 8 일) → ⏩ 12-31 HF 의 두 회신 (agy 17:25 ⚑보조 · Codex 18:05) = 둘 다 1 · 2 단계 NO-GO. 시작한 뒤에 왔다. 우리 확인 (`kb/reviews/claude_HF_checks_2026_12_31/README.md`): 지적은 거의 다 맞지만 판독 도구 · 판정 규칙 · 식의 것이라 **도는 1 단계는 끝까지 돌린다**. ⚠ **우리 실수: 기준 분자 DFDMC · TFDMC 를 다른 이성질체로 만들었다** (논문의 그림 S1 을 안 보고 약자에서 짐작했다). G0 은 둘만 쓸 수 있고 두 분자는 다시 낸다. ⛔ 고치기 전에는 읽지 않는다 → ✅ 대조표와 개정 1 초안 (`kb/reviews/claude_HF_reconcile_sib_reduction_order_card_2026_12_31.md`) → ✅ 다섯 칸을 모두 권고대로 정했다 (사용자 12-31 19:56 · `D-2026-12-30-sib-reduction-order-amend1` active) → ✅ 새 판독 (`tools/sib/red_read.py` · 규칙의 세부는 대조표 4-1 절) 과 보충 세트 (`kb/projects/sib_reduction_more_2026_12_31.md` · 종 열 · 시작 서른셋 · ibb 잡 넷 · 어림 6 – 13 시간 · 1 단계의 잡 뒤에 저절로) 를 냈다 (12-31 밤 · 결과를 열기 전) → ⏭ 1 단계와 보충 세트가 다 올라오면 `red_read.py need` 로 모자란 한 점의 목록을 짓고 줄 하나를 더 낸다 (✅ 줄을 만드는 도구 `tools/sib/list_line.py` 와 시험은 됐다 · 12-31 22:55 · 지어낸 목록으로 끝까지) → 읽기 → HF 의 답을 반영하고 2 단계 (찬 껍질) · 다음 카드 = MLIP 의 분자동역학 (Na⁺ 가 어느 용매를 고르나 · 논문에서 정해진 것은 허브 §4-3 · 12-31 · 받을 논문 여덟 편을 더했다 · NMR 과 녹는 정도는 잰 값을 먼저 쓰는 쪽을 권했다 (허브 §4-6)). 의견은 사용자에게 파일로만 드렸다 (2판 12-31 · 01-05 까지 쓰신다) — ✅ 받을 논문 여덟 (48 – 55) 의 카드가 다 들어왔고 (12-31 19:52) 의견 3판을 드렸다 (12-31 20:02 · 2판의 녹는 정도 두 숫자가 틀려서 뺐다) · 웹앱 화면 `/sib` (12-31) · 읽을 때 어긋나 보이는 논문 = Dahbi 2016 (허브 §4-4). ⛔ 원고 내용은 저장소에 적지 않는다 · ⚠ **12-31 저녁**: ibb 의 sib_b (17:45) · sib_c (17:23) 가 계산 하나씩에서 멈췄다. 이완은 되는데 해석적 진동의 식 (CP-SCF) 이 그 구조에서만 안 풀려 ORCA 가 꺼졌다 (메모리 8/40 GB · 기계 탓 아님). 그런 시작은 같은 수준의 수치 진동으로 다시 내고 (`.gn` · `.tn` · `.zn`), 다른 데서 스스로 꺼진 계산 하나로 줄 전체가 서지 않게 했다 (`tools/sib/red_orca.py` · 시험 73/0 · 줄 시험 81/0 · 33/0 · 깨기 17/17). 카드의 보고량과 규칙은 그대로다. kgy 와 도는 a · d 는 옛 도구로 돌고, 같은 까닭으로 멈추면 시작하는 줄을 다시 붙인다. ✅ **01-01 반박 HG 의 두 회신 (Codex 01:22 · agy 01:23 ⚑보조) = 둘 다 NO-GO** (판독 도구만 · 도는 계산은 그대로 둔다). 우리 확인에서 거의 다 맞았다 (`kb/reviews/claude_HG_checks_2027_01_01/README.md`) → ✅ **판독 도구를 결과를 열기 전에 새로 썼다** (`tools/sib/red_job.py` 새 파일 · `red_read.py` · `red_list.py` · 규칙의 세부와 대조표 `kb/reviews/claude_HG_reconcile_sib_stage1_reader_2027_01_01.md` · 옛 판독기의 '예순둘을 다 잡는다' 는 도구가 맞다는 뜻이 아니었다) → ✅ **갈린 칸 하나는 '양마다 따로'** (사용자 2027-01-01 07:22 *'셋 다 권고대로'* · 개정 2 `D-2026-12-30-sib-reduction-order-amend2` · 전위는 닫힌 꼴의 짝 셋만 · 도구에 넣었다) · ✅ kgy 의 줄이 01-01 03:21 에 멈췄다가 (EC 의 고비 하나에서 진동의 식이 안 풀렸다) 07:26 에 다시 돈다 (그 시작은 수치 진동으로 이었다 · 여섯 종 가운데 넷 끝) · 못 낸 시작이 있으면 까닭과 수만 보고 한 번 더 낸다.
- 📚 **litdb 12-08 둘 (사용자 요청)** — nam2026 (입자 채움 이론 · ASSB 복합 전극) 강조 보강 + 공개 코드 리뷰 · hong2026 (무음극 SSB 계면 공학 리뷰) 새 digest (그림 12 · Fig. 6 손 크롭) · 공유 표 합침 (INDEX · comparison §B · §E · DEM §I-39) · 커밋 99c615c0 · hong2026 은 우주 읽기 목록에 안 넣음 (저온 자료 없음 · V13 근거 아님).
- 🧭 **복귀 12-07 (사용자 *'이제 원래 브랜치로 돌아가야되니까 충돌안되게 잘 머지할 수 있도록 프롬프트 써주고'*)** — ✅ **본 세션이 들였다 (12-07)** — friendly `b176895bc` → `2c857e07` ff-only · push · 점검: lint 0 · 결정 235 · 판정 8 · 그래프 ✅ · 규약 0 · litdb 색인 rc 0 · 실행기 시험 24/24 · 웹앱 711 passed · 1 skipped · **1 failed = `test_gallery_day_comes_from_git_not_checkout`** (이 컨테이너가 얕은 clone · 커밋 168 · 날짜 5 종 — 환경 · 전체 기록이면 통과 · 대피 세션 712 passed) · 새 컨테이너라 패키지를 다시 깔았다 (flask · markdown · gunicorn · pymupdf · ase · `~/.venvs/litdb`) · 환경 '기본 클라우드 환경' 에 설치 스크립트 저장 (사용자 승인 · 다음 새 컨테이너부터 · 아직 검증 전). ✅ 사용자 12-07: lab `~/wt_litdb_gaps` friendly 로 되돌림 · 로컬 웹앱 받기 + 다시 띄움 (`dftwebstop; dftwebbg`) · ✅ litdb 정리 세션 (session_019HKnbz…) 은 더 쓰지 않는다 (사용자 12-07) — litdb 일은 본 세션에서 · Xie 2024 friendly 쪽 카드에 '같은 논문 · 정본 = xie2024_gb_…' 한 줄 (§0b ② 를 본 세션이 함). 원래 줄: 복귀 카드 `kb/projects/handoff_2026_12_07_return_to_origin.md` (§0 = 본 세션 프롬프트 · §0b = litdb 정리 세션 프롬프트 · 머리 = 충돌 여섯 풀이 · Xie 2024 카드 둘) · lab `~/wt_litdb_gaps` 를 friendly 로 되돌리는 한 줄 = §0 ■5 · 대피 인계 (12-02) 는 지난 갱신 기록 맨 위.
- 🔨 **litdb 취성 파괴 · DEM-DFT 14 편 (Claude API · lab · 12-07)** — 목록 `litdb/_curation/api_litdb_list_fracture.json` · 실행 `litdb/_curation/batch_fracture/run_lab.sh` (746c38466 · 시험 24/24) · lab tmux `litfrac` 12-07 16:2x 시작 (옛 판 39ca234b8 로 도는 중 · 끝날 때까지 worktree 안 올림) → ✅ **12-07 반입 849d271c2** (ZIP 161 MB · 그림 347 바이트 일치 · 숫자 표본 대조 · INDEX '🔨' 절 · comparison · DEM §I-38 (머지 전 I-37) · 코드 대조 키 1 (Xie 저장소 직접) · 2 · 7 · $58.82) · ✅ 키 13 Zenodo 조회 ZIP 대조 12-07 (6 원소 자료 · 학습 설정 · 어긋남 셋 · 회신 내용은 안 바뀜 · 대신 빠뜨린 Agarwal 2026 · D'Amore 2022 를 회신에 넣음).
  ✅ **DEM 요청문 03 회신문 12-07 보냄** (`kb/projects/dem_request03_lpscl_gb_2026_12_07.md` §5 · 보낸 판의 '§I-37' = 지금 §I-38) · **DEM 답 12-07** (같은 파일 §6 · T(δ) 꼴 · a 0.25 µm · d 0.866 µm · 결정식 · 우리 검산 일치) ⏭ (2) 보고량 카드 초안 (복귀 뒤 본 세션 · DEM 에 공유는 사용자 · ⏩ 계산 기계 = ibb 3090 한 장 — 사용자 12-07 밤 'ibb 한자리 남았어' · 카드 · 비준 · 메모리 프로브 먼저) · Xie 2024 카드 둘 = 사용자 12-07 '권고대로' (대피 쪽 카드가 W_ad · DEM 정본 · friendly 쪽 카드 표지는 litdb 정리 세션) · 원래 기록: (Li₆PS₅Cl 1 µm 입계 물성 · 사용자 12-07 *'14 개 다 되면 그것들 참고해서 회신'* + *'기존 litdb 내용들이랑'*): (1) 입계 W_sep(θ) · 분리 곡선 문헌 (2) 대표 입계 W_sep · T(δ) 계산 = 새 계산이라 보고량 카드 + 사용자 결정 먼저 (3) 기준 물성 — 미리 본 것: E 22.06 · ν 0.356 = 우리 comp1 정본 (`elastic.json` comp1_v3) 과 같다 · 27.4 GPa 는 원장에 없다 (modelc 정본 27.66 · ν 0.303 · comp1 과 다른 비교 묶음) · W_f 0.43 J/m² 출처 확인 필요 (Pustorino 2γ 0.20–0.78 은 종결 · μ 조건값 · '0.20 = LPSCl 벽개 에너지' 단독 인용 금지).
- 🧱 **DEM 요청문 03 (2) 입계 강체 분리 곡선 — 카드 비준 12-07 · ibb 3090 한 장** — ⏩ **12-29: 응력 관문 (R4) 111 · 010 둘 다 통과 · 110 은 셋째 단계에서 세워 회수 · 010r2 도는 중 (어림 01-01)** — 허브 §33 · 판독 `db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx111_412183_read_2026_12_29/` · ⏩ **12-24 면내 어긋남 카드 (010 · proposed) 개정 1** — 비준 전에 따로 깨 보는 점검에서 결론을 바꿀 흠 둘이 나와 (나누는 값 · 묶어 두기만 한 구속) 보고량을 '자리 평균 ÷ 공개 구조 자리' 로, 훑기를 둘로 고쳤다 (허브 §32-1 · 증거 `db/raw/dem_req03_gb_shift_card_check_2026_12_24` · 계산 0 건) · 반박을 받자고 권고를 바꿈 → 요청서 `kb/reviews/codex_GZ_prompt_dem03_gb_shift_card_2026_12_24.md` → ✅ **두 회신 다 12-24 = NO-GO** · 대조표 `kb/reviews/claude_GZ_reconcile_dem03_gb_shift_card_2026_12_24.md` → ⏹ **사용자 12-24: 계산하지 않고 닫음** (`D-2026-12-24-dem-req03-gb-inplane-shift-closed` · 마감 `db/properties/dem_req03_gb_inplane_shift_closed_2026_12_24.json` · DEM 회신에 '×0.5 는 가정' 문장을 붙인다 · 허브 §32-3) · ⏩ **12-23 지금: 110 = 436457 도는 중 (4 장) · 010r2 = 436627 그 뒤 대기 · 111 · 010r1 · θ V1 회수본은 저장소에 있음 · 판독기가 개정 7 (메모리 실측은 기록만 · 010r2 읽는 길) 을 읽게 고침 (허브 §30) · **111 읽음 → 설정 점검 하나에 걸려 멈춤** (값은 판독 폴더에만 · 새 계산 없이 본 까닭 후보 = Xie 의 떼어 낸 판이 입계 속 알갱이와 Li 배열이 안쪽까지 다름 · 허브 §31) · ✅ Xie 판 둘 (111 · 010) 대조 SCF `gbxslab` = 잡 436754 끝 · 판독 (12-23 밤) → **두 면 다 0.05 J/m² 안 = 설정은 맞다 · 걸린 까닭은 이완 상태** (`D-2026-12-23-dem-req03-xie-slab-control` · 카드 개정 8 · `kb/projects/dem_req03_xie_slab_control_2026_12_23.md` §5) · ▶ 응력 (R4) 잡 셋을 냈다 (12-23 21:04 · 436859 – 436861 · `D-2026-12-23-dem-req03-stress-before-010r2` **active** · 올리는 줄 준비 끝 · `kb/projects/dem_req03_stress_jobs_2026_12_23.md`) · ✅ 010r2 회수 블록 준비 끝 (시험 560/560 · 허브 §30)** · ⏩ **12-08: 398789 첫 점 SCF 수렴 뒤 힘 계산 GPU 메모리 14.9 GB 할당 실패 (G0 갈래 · 뒤 16 점 안 돌림 · 폴더는 기록) → 사용자 '같은 입력 · 3090 두 장' → 개정 1** (카드 키 '⏩_개정_1_2026_12_08_결과_전' · `D-2026-12-08-dem-req03-gb-sep-amend1-2gpu` active · 실행기 NGPU=2 b1bf2a2d… · 시험 36/36 · 제출 블록 v2 가짜 홈 5/5) → ✅ **12-08 블록 v2 제출 JOBID 398866** (3090 두 장 · 문턱 넷 ✓ · 폴더 ~/work/ibb_jobs/gbsep010_398866) → ⏭ 감시 · 첫 점 GPU 메모리 (장마다) 확인 · 값은 판독을 부를 때만. ⏩ **12-08 DEM 확인 요청 (카드 상태 · 12-07 회신 원문 · 항목 대조) → 회신 판 넘김** (허브 §7 · 전문 `kb/projects/dem_request03_trackA_reply_send_2026_12_08.md` · 보낼지는 사용자) → ✅ **12-08 DEM §6 답 받음** (허브 §8 원문) → **판독 도구 결과 전 개정 2** (점 CSV 에 dE_uber · resid · in_fit · 요약 CSV 13 줄 · dem_input yes = W_sep_rigid 하나 · RMSE 둘 · 구조 메타 · δ_c 두 정의 · G4 를 못 넘으면 UBER 칸 비움 (D3 포함) · 보고량 · 게이트 · 판정 식 그대로 · `D-2026-12-08-dem-req03-gb-sep-amend2-read-outputs` active · 사용자 비준 (AskUserQuestion) · 도구 sha256 90dc2c1f… · selftest 52 · 변이 16 다 빨강 · 92afac37b) → §6 회신 판 넘김 (`kb/projects/dem_request03_s6_reply_send_2026_12_08.md` · 보낼지는 사용자) · ⏭ 판독은 사용자가 부를 때만 — ibb `wt_gbsep` 을 92afac37b 이상으로 올린 뒤 `read … --summary_csv` (도는 398866 은 영향 없음 · 실행기가 시작할 때 입력을 복사했다). ⏩ **12-08 DEM θ 계열 비용 · 일정 질문 (정보 요청 · 계산 시작 아님 · 요청자에게 '저각 · 고각 3–4 종 · PBE+D3' 를 약속했다고 함) → 답 판 넘김** (허브 §9 · 전문 `kb/projects/dem_request03_theta_cost_reply_2026_12_08.md` · sha256 7e3b56a4… · 보낼지는 사용자) — 구조만 본 점검: 지금 셋 다 Σ1 (010 · 111 = ⟨110⟩ 법선 반전 입계 · 110 = ⟨100⟩ 같은 방위 · 에너지 안 읽음) · θ 셋 DFT 직접 170–2,000 장-시간 (어림) ⇒ 저각 · 고각 3–4 종은 ibb 기간 (01-02) 안에 안 됨 · 권고 = 범위를 바로잡음 (DFT = Σ1 쌍정 · PBE 주 · D3 사후 · θ 는 UMA 게이트 V1–V3 통과 때만 고각 2–3 종 · K_n · T_n,max 뺌) · ⏭ DEM · 1저자가 약속 / 범위를 정함 · θ 를 하면 θ 카드 초안 (비준 먼저) · 398866 장마다 GPU 메모리 · 점당 시간으로 비용 식 맞춤. ⏩ **12-08 밤 DEM 1저자 결정 1–6 (허브 §10 · 원문 sha256 e052bbf6…) → θ 카드 초안 `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json` (`D-2026-12-08-dem-req03-gb-theta-uma` proposed) + 2 단계 개정 3 (카드 키 '⏩_개정_3_2026_12_08_결과_전' · `D-2026-12-08-dem-req03-gb-sep-amend3-stage2` proposed)** — 111_0.45 = 156 원자 원시 셀 (면내 a/2 대칭 · 최악 0.026 Å) · 110 열린 상태 형식 전하 쌍극자 +0.014 e/Å → 열린 상태 dipfield (구조 점검 `db/raw/dem_req03_gb_theta_checks_2026_12_08/` · 에너지 안 읽음) · θ §9 = 1 단계 판독이 θ 비준보다 먼저 와서 판독 전 커밋이 V1 을 고정 · 회신 판 `kb/projects/dem_request03_theta_card_reply_2026_12_08.md` (ac42a598… · 보낼지는 사용자) · ⏭ 비준 (사용자 · 고를 거리 θ ①–④ · 2 단계 ①–③ · 장 수 가 / 나 / 다). ⏩ **12-08 22:07 사용자 화면: 398866 16/17 끝 · 17_kp_d10p00 SCF 도는 중 · 장마다 최대 23.4 / 24 GB → 사용자 *'결과 받아들이고 dem한테 인계할 수 있도록 준비'* = 판독을 불렀다** → ✅ 22:20 잡 끝 (17/17 · RC=0 · WALL 73,430 s · 장마다 최대 23.4 / 24 GB · 값 안 염) → **판독 도구 D3 길 결함 (실제 dftd3 1.6.0 호출에서 리스트 → AttributeError · 개정 2 selftest 는 가짜 D3) → 개정 4 (결과 전 · numpy 배열 · 실제 호출 시험 넷 · 2 체 관례 확인 · sha 90dc2c1f… → 552a83cd… · PBE 본 경로 그대로 · `D-2026-12-08-dem-req03-gb-sep-amend4-d3-path` proposed)** → ⏭ 회수 블록 (원자료 `db/raw/dem_req03_gb_sep_010_398866/` · 홈 경로 가림 · 가짜 홈 음성 7 · 통과 · 원격 앞섬 · 신원 있음 ✓) · PBE 본 판독 = 봉인 판 · D3 부 = 개정 4 비준 뒤 → 판독 (G0–G5 · k 탐침 · 카드 §9 결과 기록 `db/properties/dem_req03_gb_separation_010_result_<날짜>.json` + CSV) → DEM 전달 판 (보낼지는 사용자). ⏩ **12-08 밤 비준 (739cede4 · θ · 개정 3 · 4 · '다 권고대로') → 회수 (58b53a1c · 원자료 58 파일 · RAW_SHA256SUMS) → 봉인 판 판독 (비준 커밋 25 초 뒤) → ✅ 1 단계 닫음 (카드 §9)** — 판정 '게이트 걸림: G0_mem' (k 탐침 δ 10 점 견적 25.0 GB/프로세스 > 23 · 주 15 점 ≤ 22.85 · 17 점 다 수렴 · 카드의 G0 행동 '멈추고 보고 (장 수 · 모델 결정)' → 장 수는 개정 3 (가) 3 장 · 걸린 탐침 k 는 2 단계에 안 씀) · G1 표지 (δ 0 힘 0.133 eV/Å · 곡선은 냄) · G2 · G3 · G4 · G5 · k 탐침 통과 (2 단계 k = 20 Å 규칙) · D3 부 = 고친 판 552a83cd (PBE 출력 두 판 바이트 같음) · 값 = 결과 기록 `db/properties/dem_req03_gb_separation_010_result_2026_12_08.json` + CSV 셋 (_points · _summary · _d3 · 이 줄과 화면에는 W 값을 안 쓴다) · 판독 출력 원본 `db/raw/dem_req03_gb_sep_010_398866_read_2026_12_08/` · DEM 편지 둘 — 1 단계 결과 `kb/projects/dem_request03_stage1_result_letter_2026_12_08.md` · θ 회신 고친 판 (비준 반영) `kb/projects/dem_request03_theta_card_reply_2026_12_08.md` (보낼지는 사용자) · ⏭ θ 도구 (CSL 쌍결정 만들기 · UMA 몰이 · 이완 길 · θ 카드 §10) → V1 UMA 단일점 (ibb · 출력 지문 먼저) · 2 단계 010 입력 ((가) 3 장 · R0 장마다 ≤ 23 GB 힘 할당 포함). 옛 줄: 카드 `db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json` (결정 `D-2026-12-07-dem-req03-gb-rigid-separation` active · 게이트 G0–G5 · k 탐침 = 결과 전) · 1 단계 = 010_0.25 (156 원자 · δ 0–10 Å 15 점 + 탐침 2 · 입력 `db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25` · 어림 1–2 일) · 블록 = 카드 키 '⏩_제출_블록_2026_12_07' (가짜 홈 4/4) · ✅ **12-07 제출 JOBID 398789** (판 1ce156c54 · 문턱 셋 ✓ · 폴더 `~/work/ibb_jobs/gbsep010_398789`) → watch `watch -n 30 'VERDICT=none bash $HOME/work/wt_gbsep/tools/electronic/watch_qe_chain_ibb.sh 398789'` (값 판정 없음) · 값은 사용자가 판독을 부를 때만 (`gb_rigid_separation.py read`) · 끝나면 결과 기록 → DEM 공유 (사용자). ⏩ **12-09 결정 대기 셋 = 권고대로** (사용자 *'권고대로 ㄱㄱ'* · θ 카드 빈칸 8 · R0 식 3–4 장 · 2 단계 이완 길 ②–⑩ · 권고 없는 칸은 위임) → 결과 전 개정 **17ebc444** (θ 개정 1 · 분리 개정 5) · 2 단계 실행기 **R0 탐침 모드 74c1bb9c** (PROBE=1 · 단계마다 ≤ 6 분 · 에너지 안 남김 · 시험 126 · 감시 116 · 변이 16/16) · 도구 에이전트 둘 진행 중 (A = θ 개정 1 A · V3b · comp1 후보 수 / B = 이완 길 개정 5 · 입력 다시 만들기 · r0-fill) → ⏭ 리뷰 · 커밋 → ibb R0 탐침 블록 (010 · 111 = 3 장 · 110 = 3 · 4 장) → r0-fill → agy FF (§4–§5) → 대조 → 2 단계 3 잡 + θ 2 잡 (ibb). ⏩ **12-09 A 끝: θ 후보 0** (4fe50299 · 다섯 면 × rot · ref 다 0 · rot = ③ 쌍극자 ≥ 0.099 e/Å · ref = ④ 두 입계를 잇는 변환이 0.5 Å 안에도 없음 · 원자료 `db/raw/dem_req03_gb_theta_checks_2026_12_09/` · 허브 §14) → **사용자 결정: (가) 'θ 없음' 으로 닫기 (권고) / (나) 만들기 규칙 개정 2**. ⏩ **12-09 서브 (`claude/evac-2026-12-09`)**: θ 결정을 다시 물음 (설명 붙임 · 답 대기) · 에이전트 B 를 같은 브리프로 처음부터 다시 냄 (백그라운드 · 부분 패치 안 씀) · 기준선 `gb_relax_mutations.py --selftest` 30/31 (실행기 손 변이 셋이 두 곳 — 74c1bb9c 뒤 · B 범위). ⏩ **12-09 사용자 '나머지는 권고대로'**: ibb R0 탐침은 agy FF 전에 낸다 (B 리뷰 · 커밋 뒤 · 2 단계 이완 잡은 그대로 FF 뒤 · 허브 §15) · θ 는 '(나) 를 하면 손해가 있나' 질문에 답하고 다시 물음 · 컨테이너 재시작으로 B 가 멈췄다가 같은 worktree 에서 이어 돎. ⏩ **12-09 θ = (나) (사용자 '그래도 해보는게 낫지 않을까? 나로 가자')** → 개정 2 고를 거리 물음 (권고 ⓐ) · θ 카드 키 · 허브 §15 · B 작업 스냅숏 10 분마다 push (사용자 '재시작돼도 휘발되지 않게'). ⏩ **12-09 θ 개정 2 비준 (사용자 '권고대로')** — `D-2026-12-09-dem-req03-gb-theta-uma-amend2` (결정 245) · 에이전트 C 가 θ 도구 · 반박은 FF (2 단계 · B 뒤) / FG (θ) 로 나눔. ⏩ **12-09 에이전트 B 끝 (4b3000fb1)** — 2 단계 도구 · 입력 다시 만듦 · 메인 재실행 다 같음 · FF 발송 준비 끝 · R0 탐침 블록 허브 §16 (시험 15/15) · B 결정 거리 아홉 = agy 인계 §2-1 (사용자 결정 대기) · ⏭ 사용자가 agy 로 (일요일 12-13 까지 · agy 인계 `kb/projects/handoff_2026_12_09_agy.md`). ⏩ **12-09 agy (`agy/evac-2026-12-09`)**: C θ 시험 넷 (138 · 184 · 93 · 68) + B 2 단계 D3 (56 · 158 · 146) 합동 재실행 통과 · `counts` B 판 (`15b24a97`) 재계산 바이트 일치 (Σ3 (111) 425 / 열 수 있음 381 / V3 점검 359 불변) · FG 요청서 `kb/reviews/agy_FG_prompt_dem03_gb_theta_amend2_tools_2026_12_09.md` 작성 (`3d3d2b169`) · 사용자 지시 16:31 (원래 반박 창에서 실무 진행 중 → FF · FG 는 agy 반박 생략 · Codex 반박 대기에 누적) · **ibb R0 탐침 넷 제출 (12-09 16:30 KST 실측)**: `r0p010` **401922** (3 장 · RUNNING · 01_gb_relax E_pw 12.44 · 실측 13.0/24 GB/장) · `r0p111` **401923** (3 장 · PENDING) · `r0p110a` **401924** (3 장 · PENDING) · `r0p110b` **401925** (4 장 · PENDING) · ✅ **12-09 16:32 비준 (사용자 *'위에 권고안은 다 권고대로'*)**: 분리 개정 6 (`D-2026-12-09-dem-req03-gb-sep-amend6-b-decisions` active · B 1–9 권고대로 · R4 표지 DEM 칸 `W_sep_relax_cscan` 이동 · `prepare --relax` 비어 있지 않은 폴더 거부 · R0·`r0-fill` 뒤 2 단계 본 잡 바로 제출) + θ 개정 3 (`D-2026-12-09-dem-req03-gb-theta-uma-amend3-c-decisions` active · C Q1–Q8 + 입계 번호 ① 가운데 / ② 경계 통일 · Q7 `v3_input_check` 걸리면 통과하는 다음 `σ̄` 최저 상태로 넘김) → 코드 반영 (`gb_rigid_separation` 56/56 · 158/158 · 152/152 · 전수 변이 py 778/795 · 1 단계 마감 대조 잡 바이트 0 차 · 입력 봉인 해시 불변 / `gb_theta_uma` 187/187 · 변이 96/96 · 허브 §17) ⏩ **12-09 17:31 실측 (사용자 watch · 허브 §18)**: `401922` (`010_0.25` 3장 · **통과 16.94 GB/장**) · `401923` (`111_0.45` 3장 · **통과 16.62 GB/장**) · `401924` (`110_0.47` 3장 · **넘음 25.78 GB/장** · 거부) · `401925` (`110_0.47` 4장 · **통과 19.76 GB/장** · 실측 최대 17,186 MiB) → ✅ **ibb 4잡 회수 (`0f4b7b197` · `db/raw/dem_req03_gb_relax_r0probe_2026_12_09/` · `RAW_SHA256SUMS` 4/4) + `r0-fill` 4/4 완료** (111 대칭 점검 4/4 통과 `expected 1 == found 1` · 세 면 모두 23 GB/장 안: `010` 3장 `16.94` · `111` 3장 `16.62` · `110` 4장 `19.76` / 3장 `25.78` 거부 · 새 봉인 `efee2118…` / `42f4aa1e…` / `8a90c717…` · 허브 §19) → 2단계 첫 잡 제출 블록 준비 (`gbrlx010` · `010_0.25` 3장 · `tools/wad/test_stage2_gbrlx010_block.sh` 20/20 · 변이 7/7) → ⏩ **12-09 19:55 제출 · RUNNING (사용자 watch)**: `gbrlx010` **JOBID `402147`** (`010_0.25` · 3장 · `gpu03` · 한도 6일 · 폴더 `~/work/ibb_jobs/gbrlx010_402147` · `R0 NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과` · `01_gb_relax → 02_open_relax`) ⏩ **12-10 09:31 진행 (사용자 watch)**: 경과 13:35 · `01_gb_relax` BFGS 25 · SCF 26 · 최대 성분 힘 0.0252 ≤ 0.0257 eV/Å (막바지) · GPU 최대 17.7 / 24 GB · `02_open_relax` 대기 → ⏭ `402147` 완료 뒤 회수 · 판독 + `gbrlx111` (3장) → `gbrlx110` (4장). ⏩ **12-11 Codex FF 독립 회신 수령 (`agy/evac-2026-12-09`)**: **NO-GO** (`111`·`110` 신규 제출 · 자동 재개 · DEM 전달 보류 · **가동 중 `010` (`402147`) 중단 근거 없음 · R0 네 탐침 재사용 가능** · `kb/reviews/codex_FF_reply_dem03_gb_stage2_tools_2026_12_11.md` · 증거 `kb/reviews/codex_FF_evidence_2026_12_11/` · 처분표 `kb/reviews/claude_FF_reconcile_dem03_gb_stage2_tools_2026_12_11.md` ⚑ agy 정리) — `ff_checks.py` 반례 8/8 + R0 4/4 우리 재현 100% 일치: **P0 다섯** (① 외삽/stress 누락 DEM `yes`·낡은 CSV 잔존 ② 마지막 힘 블록 누락 시 앞 스텝 폴백 ③ 실패 `rc 7` 재개 승격·`c±` 출력 교환 ④ `r0-fill` STEP 초과 무시·0 표본 통과·watcher 불일치 ⑤ `squeue` 오류 통과·`RUN_DIR=$SRC` 오염·환경 상속·백업 실패 절단) + **P1 하나** (형제 재시도 중복·후기 좌표 손상 오분류) → ⏭ FG 회신 수령 뒤 FE·FF·FG 병렬 수정. ⏩ **12-11 Codex FG 독립 회신 수령 (`agy/evac-2026-12-09`)**: **NO-GO** (`V1`·`sweep` 보류 · `V1` 은 1단계 17개 입력 SHA + 단일 로드 체크포인트 SHA 고정 시 먼저 GO 전환 가능 · `kb/reviews/codex_FG_reply_dem03_gb_theta_amend2_tools_2026_12_11.md` · 증거 `kb/reviews/codex_FG_evidence_2026_12_11/` · 처분표 `kb/reviews/claude_FG_reconcile_dem03_gb_theta_amend2_tools_2026_12_11.md` ⚑ agy 정리) — 소스/원자료 12건 SHA·구조 CSV 바이트 일치 + `fg_coupling.py` 3/3 재현 일치: Q1 면 내 상대량 영점 · Q3 평행이동 불변성 보류 · Q4 `ok is True` 및 두꺼운 셀 V3 차단 · Q6 두꺼운 셀 메타/미수렴·미판정 차단 · Q8 후보/V3b 재선별/출력교환/R0·R1 · Q9 캐시 지문/V1 거부 보존/감시기 JSON·SHA · Q10 V1 17개 입력·단일 체크포인트 SHA → ✅ **12-11 FF · FG 병렬 코드 수정 · 합동 교차 검증 완료 (`c3e6c5e41` · `0a61de4d2`)**: FF 8파일 (selftest 56/164/177 · 36 · 144 · 130 · 36 · 블록 17/22 · 변이 40/40·6/6·8/8 빨강 · 1단계 마감 `010` 바이트 일치 · R0 4건 유지 · 반례 8/8 차단) + FG 5파일 (합동 selftest 140/232/102/93 · 변이 39/119/21/20 빨강 · `counts` CSV 3/3 바이트 일치 · 결합 반례 3/3 차단 · V1 17입력·단일 체크포인트 SHA 고정) → ✅ **12-11 결과 전 문구 비준(`07ba98dae` · 분리·θ 카드 `⏩_문구_정리_2026_12_11_결과_전`) + 좁은 Codex 재확인 프롬프트 `FI`(FF-r2) · `FJ`(FG-r2) 작성** (`kb/reviews/codex_FI_prompt_dem03_gb_stage2_tools_r2_2026_12_11.md` · `kb/reviews/codex_FJ_prompt_dem03_gb_theta_amend2_tools_r2_2026_12_11.md`) → ⏩ **12-11 Codex FJ 회신 수령 (V1 단독 NO-GO · 전체 sweep+V3b+watcher NO-GO · `kb/reviews/codex_FJ_reply_dem03_gb_theta_amend2_tools_r2_2026_12_11.md` · 증거 `kb/reviews/codex_FJ_evidence_2026_12_11/` · 처분표 `kb/reviews/claude_FJ_reconcile_dem03_gb_theta_amend2_tools_r2_2026_12_11.md` ⚑ agy 정리)** — 5/5 반례 스크립트 재현 일치: **P0 셋**(① V1 미사용 캐시 체크포인트 봉인 ② 실제 `build` 5면 전원 `dipole_ok` 숫자 타입→`preflight` rc 2 ③ V3b 판정기가 러너 `rc=17`·출력 변조 통과) + **P1 다섯**(④ V1 `--v1_src`/점별 SHA 우회 ⑤ 외부 캐시 `rigid.jsonl`/이완 쌍 교체 ⑥ 후보 소실·`separable` 위조·미등록 `kind` ⑦ `PSEUDO_SHA256` 입력 봉인 누락 ⑧ 감시기 보류 두꺼운 셀 ‘주 셀’ 오표시) + **P2 셋**(V1 `RUN_DIR==JOBDIR` 표지 보존 · 보류 시 옛 `*_main_bound.json` · 카드 V3b SCF R1 정합) → ⏩ **12-11 Codex FI 회신 수령 (010 공식 판독 NO-GO/진단 조건부 GO · 111·110 제출 NO-GO · Q2 R0 42/42 및 1단계 `010` 바이트 일치 통과 · `kb/reviews/codex_FI_reply_dem03_gb_stage2_tools_r2_2026_12_11.md` · 증거 `kb/reviews/codex_FI_evidence_2026_12_11/` · 처분표 `kb/reviews/claude_FI_reconcile_dem03_gb_stage2_tools_r2_2026_12_11.md` ⚑ agy 정리)** — P0 셋(작업 `RC=7`/`STOPPED` 무시 · `σzz=NaN`/다른 셀 stress/JSON 실패 시 CSV 잔존 · `c-scan` 같은 구조 가지 미검증) + P1 셋(대기 중 입력·PP 재봉인 차단 + §19 `111`/`110` 제출 블록 · 최종 `open` 전기장 보정 결속/CSV `dipfield` · 감시기 STEP/영수증) + P2 둘 → ✅ **12-13 FI · FJ R2 병렬 수정 · FI+FJ 합동 교차 검증 완료 (`b0e9377cf` · `290ed5d8e`)**: FI 8파일 (selftest 56/183/185 · 36 · 151 · 153 · 36 · 블록 17(6)/27(12)/32(22) · FI 변이 24/24 빨강 · 1단계 `010` 3/3 & R0 `r0-fill` 6/6 바이트 일치 · `fi_reader`/`fi_shell` 결함 전원 차단 · §19 `111`/`110` 제출 블록 추가) + FJ 7파일 (합동 selftest 142/266/51/107(22)/109(22) · FJ 변이 25/25+3/3 빨강 · `counts` CSV 3/3 바이트 일치 · `fj_fresh_planes` 5/5 실제 면 PASS · FI 6키 영수증/`V3B_RUNTIME_SHA256` 정합) · 3차 재확인 프롬프트 **`FL`** · **`FM`** 발송 → ⏩ **12-13 Codex FL · FM 회신 동시 수령 (9/9 JSON 완전 재현 일치)**: **FL** (`kb/reviews/codex_FL_reply_dem03_gb_stage2_tools_r3_2026_12_13.md` · 처분표 `claude_FL_reconcile_dem03_gb_stage2_tools_r3_2026_12_13.md` ⚑ agy 정리 · **010 공식 판독 NO-GO / 111·110 조건부 GO · Q2 통과 · `402147` 중단 근거 없음** · P0 3 + P1 5(Slurm `--export` 규격·핀 필수화 포함) + P2 2) · **FM** (`kb/reviews/codex_FM_reply_dem03_gb_theta_amend2_tools_r3_2026_12_13.md` · 처분표 `claude_FM_reconcile_dem03_gb_theta_amend2_tools_r3_2026_12_13.md` ⚑ agy 정리 · **V1 단독 조건부 GO(로더 1건) / 전체 NO-GO** · P0 2 + P1 4(감시기 `①`/`②` 키 정합 포함) + P2 3 + P3 1) · 12-13 10:58 `ibb` `gbrlx010` (`402147`) `01_gb_relax` 수렴 완료 → `02_open_relax` BFGS 4 진행 중 (GPU 최대 21.5/24 GB) → ✅ **12-13 FL · FM R3 병렬 수정 · FL+FM 합동 교차 검증 완료 (`7a109d63f` · `987bf17d1`)**: FL 8파일 (selftest 56/213/190 · 36 · 159 · 168 · 36 · 블록 17(6)/33(14)/46(28) · FL 변이 25/25 빨강 · §19 Slurm `--export` 규격·`EXPECTED_*` 필수화 · 1단계 `010` 3/3 & R0 6/6 바이트 일치 · FL 5스크립트 전원 차단) + FM 6파일 (합동 selftest 142/289/57/121(24)/119(25) · AST 41/157 · 표적 변이 4/43 빨강 · `counts` 3/3 & `fj_fresh_planes` 5/5 PASS · V1 로더 바이트 교차검증·`NaN` 차단·감시기 `①`/`②` · `fm_joint` 원문 FL 합동 100% PASS) · 4차 재확인 **`FO` · `FP`** 수령 (12-13 · 4/4 & 6/6 JSON 재현 일치): **FO** (`codex_FO_reply_dem03_gb_stage2_tools_r4_2026_12_13.md` · 처분표 `claude_FO_reconcile_dem03_gb_stage2_tools_r4_2026_12_13.md` ⚑ agy 정리 · **Q2 GO · `111`→`110` 순차 제출 조건부 GO(PP 불변성 1건) · 010 공식 판독 NO-GO(P0 2 + P1 3) · `402147` 중단 근거 없음**) · **FP** (`codex_FP_reply_dem03_gb_theta_amend2_tools_r4_2026_12_13.md` · 처분표 `claude_FP_reconcile_dem03_gb_theta_amend2_tools_r4_2026_12_13.md` ⚑ agy 정리 · **V1 단독 NO-GO(2건: 성공 로드 증명 + `--export=ALL` 제거) · 전체 NO-GO(5점 필수·공백 에너지·감시기 등)**). → **R4 병목 집중 수정 완료** (`FO` `7b0d42529`: 작업 전용 읽기 전용 `$RR/pseudo_local` + `010` 판독 P0/P1 전건 + 공용 `FP P0-3` 6/6 동시 해소 · selftest `56/233/198`/`164`/`176` · FL+FO 변이 45/45 빨강 · `fo_*` 4종 & 1단계 `010` 3/3·R0 6/6 불변 / `FP` `20ebe864c` = `CODE_COMMIT_R5`: V1 단독 1 GPU 집중 · 성공 가중치 로드 바이트 필수 + `--export=ALL` 제거·V1 env/부분재개 가드 + 예외 시 `v1_gates.json` 삭제 + 잘못된 `MODE` 표지 보존 · selftest `65/302/144` · `fp_loader`/`fm_loader`/`fm_joint` 100% 통과 · `sweep`/`V3b`/감시기 후속 분리) → ⏭ 5차 좁은 재승인 **`FR`** (`kb/reviews/codex_FR_prompt_dem03_gb_stage2_tools_r5_2026_12_13.md`) · **`FS`** (`kb/reviews/codex_FS_prompt_dem03_gb_theta_v1_r5_2026_12_13.md`) Codex 병렬 발송. → **5차 `FR` · `FS` 동시 수령 (12-13 · 9/9 JSON 완전 재현)**: **`FR`** (`codex_FR_reply_dem03_gb_stage2_tools_r5_2026_12_13.md` · 처분표 `claude_FR_reconcile_dem03_gb_stage2_tools_r5_2026_12_13.md` ⚑ agy 정리 · **`111`→`110` 순차 제출 조건부 GO**(`pseudo_local 0500` + §19 핀 단독) · `010` 판독 P0 1 + P1 4 · `402147` 유지) · **`FS`** (`codex_FS_reply_dem03_gb_theta_v1_r5_2026_12_13.md` · 처분표 `claude_FS_reconcile_dem03_gb_theta_v1_r5_2026_12_13.md` ⚑ agy 정리 · **Q2 러너 완전 해제 ✅** · V1 단독 재승인 조건 딱 2건: 가중치↔모듈 파라미터 지문 대조 + `--json`/`--sealed` 경로 충돌 보호). → **R5 전건 수정 완료 (`FR` `09628a938`: `pseudo_local 0500` + §19 `d184a81b…` + `010` 판독 7건 · selftest 507/177/187 · 변이 66/66 빨강 · `fr_*` & `fm_joint` 100% 통과 / `FS` `74502ec04`: V1 가중치↔활성 파라미터 지문 대조 + `--json`/`--sealed` 보호 + P2 4건 · selftest 77/326/158 · 변이 41/32 빨강 · `fs_load_extra` 0/8 우회 · 합동 `CODE_COMMIT_R6 = 7b6e3f5f8`)** → ⏭ 6차 재승인 **`FU`** (`kb/reviews/codex_FU_prompt_dem03_gb_stage2_tools_r6_2026_12_13.md`) · **`FV`** (`kb/reviews/codex_FV_prompt_dem03_gb_theta_v1_r6_2026_12_13.md`) Codex 병렬 발송. → **6차 `FU` · `FV` 동시 수령 (12-13)**: **`FU`** (ZIP 157/157 · `codex_FU_reply_dem03_gb_stage2_tools_r6_2026_12_13.md` · 처분표 `claude_FU_reconcile_dem03_gb_stage2_tools_r6_2026_12_13.md` ⚑ agy 정리 · **`111`→`110` 순차 제출 추가 코드 수정 없이 조건부 GO 확정** · `010` 판독 P0 1 + P1 3 대기 · `402147` 유지) · **`FV`** (ZIP 88/88 · `codex_FV_reply_dem03_gb_theta_v1_r6_2026_12_13.md` · 처분표 `claude_FV_reconcile_dem03_gb_theta_v1_r6_2026_12_13.md` ⚑ agy 정리 · **러너 완전 통과 ✅** · Python 2파일 P0 1 + P1 2 + P2 1만 남음). → **R6 수정 완료 (`b20cbf1c7` · `FV`+`FU` `fm_joint` 100% PASS) → 7차 좁은 재승인 `kb/reviews/codex_FX_prompt_dem03_gb_stage2_tools_r7_2026_12_13.md` (`534/534` · `188/188` · `194/194` · 변이 `88/88` · §19 핀 `6705e242…`) · `kb/reviews/codex_FY_prompt_dem03_gb_theta_v1_r7_2026_12_13.md` (Python 2파일 한정 `93/344/142/158` · 러너 `73ab9b9d…` 무변경) 발송 준비 끝**. → **7차 `FX` · `FY` 동시 수령 (12-14)**: **`FX`** (ZIP 175/175 · `codex_FX_reply_dem03_gb_stage2_tools_r7_2026_12_13.md` · 처분표 `claude_FX_reconcile_dem03_gb_stage2_tools_r7_2026_12_14.md` ⚑ agy 정리 · Q2 통과 · `402147` 완주 유지 · 010 `P0-1` / 111·110 `P1-1`+§19 / 승계 `P0-2`+`P1-2`) · **`FY`** (ZIP 98/98 · `codex_FY_reply_dem03_gb_theta_v1_r7_2026_12_13.md` · 처분표 `claude_FY_reconcile_dem03_gb_theta_v1_r7_2026_12_14.md` ⚑ agy 정리 · 러너 Q2 통과 · **재승인 필수조건 `relax_uma_d3.py` P0 2건만**). → **R7 수정 완료 (`9b17c9c30` · `FY`+`FX` `fm_joint` 100% PASS) → 8차 좁은 재승인 `kb/reviews/codex_GA_prompt_dem03_gb_stage2_tools_r8_2026_12_14.md` (`547/547` · `211/211` · `202/202` · 변이 `108/108` · §19 핀 `c4c6f5ae…`) · `kb/reviews/codex_GB_prompt_dem03_gb_theta_v1_r8_2026_12_14.md` (Python 2파일 한정 `112/355/142/158` · 변이 `57/57` · 러너 `73ab9b9d…` 무변경) 발송 준비 끝**. → **8차 `GA` · `GB` 수령 (12-14)**: **`GA`** (ZIP 197/197 · 반례 5/5 일치 · `codex_GA_reply_dem03_gb_stage2_tools_r8_2026_12_14.md` · 처분표 `claude_GA_reconcile_dem03_gb_stage2_tools_r8_2026_12_14.md` ⚑ agy 정리 · Q2 OK · `402147` 유지 · 010 `P0-1`/`P1-2` · 111/110 `P1-1`+§19 · 승계 `P0-2`) · **`GB`** (ZIP 105/105 · `gb_extra` 일치 · `codex_GB_reply_dem03_gb_theta_v1_r8_2026_12_14.md` · 처분표 `claude_GB_reconcile_dem03_gb_theta_v1_r8_2026_12_14.md` ⚑ agy 정리 · **FY P1/P2 전부 해제 ✅ · 러너 Q2 OK · `relax_uma_d3.py` P0 2건만 남음**). → **R8 수정 완료 (`18b9808a2` · `GB`+`GA` `fm_joint` 100% PASS) → 9차 좁은 재승인 `kb/reviews/codex_GD_prompt_dem03_gb_stage2_tools_r9_2026_12_14.md` (`563/563` · `241/241` · `210/210` · 변이 `128/128` · §19 핀 `7e50747b2fef…`) · `kb/reviews/codex_GE_prompt_dem03_gb_theta_v1_r9_2026_12_14.md` (`relax_uma_d3.py` 1파일만 수정 · `133/355/142/158` · `gb_theta_uma`/러너 무변경) 발송 준비 끝**. → **9차 `GD` · `GE` 수령 (`codex_GD_reply_dem03_gb_stage2_tools_r9_2026_12_14.md` ZIP 213/213 & 5/5 일치 · `codex_GE_reply_dem03_gb_theta_v1_r9_2026_12_14.md` ZIP 114/114 & 4/4 일치): Q2/기존반례 전부 통과, 각각 `GD` P0 1+P1 3+P2 1 · `GE` `relax_uma_d3.py` 1파일 P0 2건만 남음 (수정 대기)**. → **R9 수정 완료 (`6463ae555` · `GE`+`GD` `fm_joint` 100% PASS) → 10차 좁은 재승인 `kb/reviews/codex_GG_prompt_dem03_gb_stage2_tools_r10_2026_12_14.md` (`569/569` · `274/274` · `220/220` · 변이 `150/150` · §19 핀 `c1ad116e1e03…`) · `kb/reviews/codex_GH_prompt_dem03_gb_theta_v1_r10_2026_12_14.md` (`relax_uma_d3.py` 1파일만 수정 · `156/355/142/158` · `gb_theta_uma`/러너 무변경) 발송 준비 끝**. → **10차 `GG` · `GH` 수령 (`codex_GG_reply_dem03_gb_stage2_tools_r10_2026_12_14.md` ZIP 227/227 & 5/5 일치: 010 조건부 GO · P0 0건 · P1 2+P2 1 · `codex_GH_reply_dem03_gb_theta_v1_r10_2026_12_14.md` ZIP 126/126 & 5/5 일치: P0-2 해제 · `relax_uma_d3.py` P0-1 1건만): R10 병렬 수정 착수 → 11차 `GI`·`GJ` 예정**. → **R10 수정 완료 (`105308532` · `GH`+`GG` `fm_joint` 100% PASS) → 11차 좁은 재승인 `kb/reviews/codex_GI_prompt_dem03_gb_stage2_tools_r11_2026_12_14.md` (`574/574` · `312/312` · `229/229` · 변이 `176/176` · §19 핀 `a2c302fdae8c…`) · `kb/reviews/codex_GJ_prompt_dem03_gb_theta_v1_r11_2026_12_14.md` (`relax_uma_d3.py` 1파일만 수정 · `183/355/142/158` · `gb_theta_uma`/러너 무변경) 발송 준비 끝**. → **11차 `GI` · `GJ` 수령 (`codex_GI_reply_dem03_gb_stage2_tools_r11_2026_12_14.md` ZIP 241/241: ✅ 2단계 전 경로 최종 GO 마감 · 재심 불필요 / `codex_GJ_reply_dem03_gb_theta_v1_r11_2026_12_14.md` ZIP 137/137: 기존 209건 오봉인 0건 · `relax_uma_d3.py` 1파일 `_extra_state` P0-1 1묶음+P2 2건 수정 착수 → 마지막 12차 `GK` GO 후 Claude 정본 복귀)**. → **R11 수정 완료 (`a01e4a64d` · `relax_uma_d3.py` 1파일만 · `187/355/142/158` · 변이 57/57 · 256건 오봉인 0건) → 마지막 12차 `kb/reviews/codex_GK_prompt_dem03_gb_theta_v1_r12_2026_12_15.md` 발송 준비 끝 (GO 즉시 Claude 정본 복귀)**. → **✅ 12-15 Codex GK V1 단독 최종 GO (`codex_GK_reply_dem03_gb_theta_v1_r12_2026_12_15.md` · P0–P3 0건 · 355건 오봉인 0건 · 추가 재승인 불필요) ⇒ 3트랙(`GF`·`GI`·`GK`) 전원 최종 GO 완료 · Claude 정본 복귀 카드 `kb/projects/handoff_2026_12_15_return_to_origin.md` 작성**.
- 📑 **SDCP 원고 v13 인용 점검 (12-08 · 사용자는 이 원고의 1저자가 아니다 · reference 맞음 / 안 맞음만)** ⏹ **닫음 12-08** (사용자 *'sdcp는 우선 닫고 나중에 또 오면 봐보자'* · 재개 = 원고 새 판이 오면) — 판정 정본 `kb/papers/sdcp_v13_citation_check_dft_dem_2026_12_08.md` §7 · 안 맞음 4 ([42] · [43] · [18] 서지 · [56] — 12-08 사용자 PDF: Jain 2011 Table I Ni 6.0 · Wang 6.4 · 6.2 없음 · 이 인용은 08-23 에 내가 원문 없이 달았다) · 반만 맞음 2 (SI Table S1 Ref. S1 · S2) · 확인 못 함 0 · 나머지 맞음 · 원고 고칠 꼴 · 서술 지적은 안 낸다 (사용자 *'이런 츳코미 말고'*) · [56] 대체 권고 = Moore *et al.* *Phys. Rev. Mater.* 8, 014409 (2024) 하나 (출판본 확인 — p. 014409-6 Table I 'values used by the Materials Project' · -8 Table II 'Reported MP' 둘 다 Ni 6.2 · 번호 그대로) · [43] 대체 = 딱 맞는 논문 없음 · 가장 가까운 Pinson *et al.* *J. Phys. D* 31, 457 (1998) 로 바꾸면 반만 맞음 (부분 배위수 · 껍질 규칙 없음) · 넓은 검색 (12-08 에이전트) 도 딱 맞는 것 없음 · 후보 다섯 다 반만 맞음 (가장 가까운 Li *et al.* *ACS Energy Lett.* 11, 4334 (2026) 입자마다 이웃 수 · Agnolin–Roux *PRE* 76, 061302 (2007) 간극 h 안 이웃 수 · 점검 문서 §8) · 사용자 PDF 로 Li 2026 출판본 확인 (본문만 · p. 4336 객체마다 번호 · 맞닿은 개체 = 이웃 · p. 4338 degree = 이웃 수 · 껍질 · 거리 숫자 없음) → **반만 맞음 · 지금 [43] 보다 낫다** · 원고 양식 [43] Z. Li, S. Deng, Y. Liu, J.-M. Hu, *ACS Energy Lett.* 2026, 11, 4334 · ⏩ 12-08 SI PDF (이웃 = 7×7 팽창 · 최대 3 화소 = 60 nm · NMC 입자마다 graphite 이웃 수) → **맞음** (폭만 다름 · 0.15 µm 는 그 논문 값이 아님) · ✅ **12-08 마무리** — 원고에서 바꿀 곳 = [42] → Hu 2018 · [43] → Li 2026 · [18] 저자 넷 (S.-K. Jung · M. De Volder · T.-H. Kim · G. Song) · [56] → Moore 2024 · ✅ 인계본 (12-08) 노란 칠 6 곳 다 맞게 들어감 (점검 문서 §8 끝) · SI Table S1 S1 · S2 칸은 **그대로** (사용자 12-08 *'그냥 이렇게 가자'* · 반만 맞음 그대로 · 틀린 인용 아님 · 남는 위험 = S2 칸의 6.2 가 S2 출처로 읽힐 수 있음) · ⏭ Jain 2011 litdb 카드 = 사용자가 나중에 논문 에이전트로 (12-08 · PDF 는 저장소에 안 둔다).
- 🖼 **litdb 빠진 그림 57 편 · 키 116 (사용자 12-02 *'끝까지가도 되고'*)** — 진단 `--why_gaps` (519bec1f3) · lab 실측 `litdb/_curation/crop_gaps_why_2026_12_02_found.json` (a9535a2a5): found_now 22 · 덩어리 가운데 캡션 15 · 그래픽 없음 14 · 영역 막힘 9 · 판정 떨어짐 7 · no_text 29 · PDF 없음 16 · 그 밖 4 → ⏭ 빠진 것만 채우는 다시 자르기 → 덩어리 가운데 캡션 고침 → … (인계 카드 §2). ⏩ **12-02 (대피 세션) — ① 도구 끝**: `extract_figures.py --fill_gaps` (`--why_gaps` 와 같은 대상 · dry 로 고르고 임시 폴더에 보통 추출 → 지금 figures.json 에 없는 키만 PNG · 행을 더함 · 기본 미리보기 · `--apply` 로 씀 · 거름 = 이미 있는 키 · 지금도 안 잘림 · 같은 번호 둘 · 기존 크롭과 다른 PDF · 이미 있는 파일 이름 (디스크 · 다른 행 · git 색인) · PNG 가 디스크에 없는 sparse 폴더 · 손으로 고친 JSON 꼴 · 더한 행 `gap_fill` 표지 · missing_labels 에 `resolved` (손 크롭 선례 꼴) · selftest 287 · 변이 16 다 빨강 · `--audit` 출력 바이트 같음) · ⚠ 인계 카드 §2 의 `git sparse-checkout add '/litdb/figures/<slug>/'` 는 PNG 를 못 꺼낸다 ('!/litdb/figures/**/*.png' 가 이김 · 임시 저장소 실측) → `'/litdb/figures/<slug>/*.png'` · ⏭ lab 블록 (미리보기 → needs_checkout 꺼내기 → 적용 → 대피 브랜치로 push) → 새 크롭 열어 보기. ⏩ **12-02 (대피) — ① 끝 · lab 적용 21 장 다 열어 봄**: 맞음 18 · 틀림 2 (luo2022 fS2 = SI p1 의 남의 'Figure 2' · nisar2024 f5 = 그림 6 히스토그램) · 머리말 줄 1 (wang2022 f1 → 위 43 px 잘라냄) · 그 김에 기존 크롭 틀린 것 넷 (zaby2026 fS2 · fS4 · fS17 = 옆 그림 S3 · S5 · S18 의 위쪽만 · nisar2024 f6 = 범례 잘림) → 틀린 행 · PNG 는 빼고 figures.json `withdrawn` 에 기록 · nisar 는 f5 크롭을 f6 로 옮김 · `--fill_gaps` 에 검사 둘 (page_order = 번호 차례를 깨는 쪽 · overlap = 같은 쪽 다른 번호 그림 크롭과 50 % 이상 겹침 · 표 · 손 크롭 · 패널 제외) — 이번 21 장에 걸면 5 장이 멈춘다 (틀린 2 + 기존 이웃이 틀린 zaby 3) · selftest 293 · 변이 32/32 빨강 · 기록 `litdb/_curation/crop_gaps_fill_2026_12_02_review.json` (판정 21 · 처분 · 기존 행 목록 차례 30 · 겹침 35 — 손 안 댐) · ⏭ ② 덩어리 가운데 캡션 (15) · zaby S2 · S4 · S17 · nisar 그림 5 진짜 그래픽은 PDF 가 있는 lab 에서. ⏩ **12-02 (대피) — ② 도구**: `doc_page_blocks` — 블록 둘째 줄부터 그 줄 ~ 끝이 캡션 판정을 받으면 그 줄에서 블록을 나눈다 (extract · `--why` · `--why_gaps` 같은 블록 · 나눔 · 안 나눔 기록 = diag `mid_split`) · 막이 여섯 `MID_GUARDS` (prose_wrap 본문 꼴 앞 줄이 문장 중간 끝 · in_caption 같은 블록 캡션 문장 안 · weak_head 쉼표 · 빈칸 · en-dash 구분 — 셋은 굵은 머리 + 앞 줄 끝 보통이면 풀림 · key_has_caption · key_ambiguous · no_line_geometry) · `--why_gaps` 의 caption_mid_block 갈래 = 막이 열쇠 · 합성 (g) 는 이제 found_now · (g2) prose_wrap · selftest 316 (+23) · 변이 23 → ⏭ lab 블록 (옛 5a14e6549 / 새 extract 회귀 · why_gaps · fill 미리보기) → 적용 → 새 크롭 열어 보기. ⏩ **12-02 ② lab 회귀 · 미리보기 (a5b7dc0e4)**: 57 편 · 크롭 옛 796 → 새 810 · 더함 14 (빠진 키 11) · **잃음 0** · 좌표 바뀜 6 (huang2022 f1 · pranami fS5 · fS9 · fS13 · sakuda f4 · zaby f6 — 나란히 놓인 두 그림의 캡션이 한 덩어리라 옛 판이 둘을 쪽 폭 한 크롭으로 잘랐던 꼴로 보인다 · 그림을 봐야 안다 → 다시 자르기는 따로 판정) · 나눔 21 · 안 나눔 20 (key_has_caption 14 · prose_wrap 5 · weak_head 1 — 막힌 것 대부분 본문 문장 'Fig. 8. Both methods …') · 채우기 미리보기: 더할 것 = **zaby fS2 · fS17 = ① 에서 뺀 키** → `--fill_gaps` 에 withdrawn 막이 (figures.json withdrawn 키는 다시 잘려도 안 넣음 · selftest 317 · 변이 2/2 빨강) · png_not_on_disk 8 (huang2025 f13 · kim2026 fS7 · lischka f1 · nadeem f4 · patil f5 · thornton f1 f2 f8 — 꺼낸 뒤 적용) · overlap 4 (huang f2 · sakuda f5 · zaby f5 = 옛 넓은 크롭과 · nisar f5 = f6 과 같은 그림 — 맞게 막음) → ⏭ lab 적용 8 장 → 열어 보기 → 나란히 그림 다시 자르기 판정. ⏩ **12-02 ② 적용 · 판정 끝** (lab 23ca8ce61 · 8 키 6 편 · withdrawn 막이로 ① 에서 뺀 넷 건너뜀): 8 장 다 열어 봄 — 맞음 4 (huang2025 f13 · kim2026 fS7 · lischka f1 · nadeem f4) · 그림 맞음 · 너무 넓음 3 (thornton f1 · f2 · f8 = 스캔본이라 왼쪽 단 본문 · 식이 같이 → PNG 에서 왼쪽 단 잘라냄 · recrop) · 잘림 1 (patil f5 = 아래 30 % 만 → withdrawn) · 기록 `litdb/_curation/crop_gaps_fill_2026_12_02_mid_review.json` → ⏭ 나란히 그림 다시 자르기 (huang2022 f1↔f2 · sakuda f4↔f5 · zaby f6↔f5 · pranami fS5–S14 · lab 렌더 보고 판정) · ③ caption_rejected · ④ no_text · ⑤ 영역 · 그래픽 없음. ⏩ **12-02 나란히 그림 판정 끝** (lab 렌더 7a365c21a · 12 장 열어 봄): 옛 넓은 크롭 6 장이 두 그림 (· 두 캡션) 을 한 장으로 잘랐던 것 확인 → 새 판으로 바꿈 (huang2022 f1 · sakuda f4 · zaby f6 · pranami fS5 · fS13 · fS9 (새 렌더도 쪽 폭이라 왼쪽 단만 남김)) · 캡션은 다음 그림 머리 앞에서 자름 · pranami fS6 · fS10 · fS14 새 렌더는 쪽 폭 (틀림 · digest 안 씀) → 안 넣음 · ⏭ lab 채우기로 짝 셋 (huang f2 · sakuda f5 · zaby f5) 더함 → 해시 대조. ✅ **12-02 ② 끝** (lab dec11f3d9 · 짝 셋 해시 = 본 렌더 그대로): 빠진 키 10 채움 (huang2025 f13 · kim2026 fS7 · lischka f1 · nadeem f4 · thornton f1 f2 f8 · huang2022 f2 · sakuda f5 · zaby f5) · 기존 크롭 6 고침 (두 그림 → 한 그림 · 캡션 자름) · 뺌 1 (patil f5) · 처음 15 키 중 안 풀린 8 = prose_wrap 셋 (jadidi f3 · kahle f7 · f13) + 스캔본 영역 없음 넷 (patil f1 · f4 · storakers f5 · f7) + 뺌 1 · 기록 `litdb/_curation/crop_gaps_fill_2026_12_02_mid_review.json` → ⏭ ③ caption_rejected 7 · ④ no_text 29 확인 · ⑤ crop_no_graphics 14 · crop_no_region 9 · kahle f7 · f13 앞 줄 글 확인 (prose_wrap 이 맞았나). ⏩ **12-02 ③ 도구 고침** (caption_rejected 7 키): kahle2020 다섯 ('Fig. S2 We plot …' · verb_rest) = 머리 굵음 + 뒤 보통이면 캡션 (`_typo_register` · 블록 읽는 곳 하나 `text_blocks` · 논문마다 비움) · pranami fS2 ('Figure 2(a):' · no_separator) = 번호에 붙은 패널 + . : | 면 캡션 (같은 번호 둘 → duplicate_labels) · chen2011 f5 ('Fig. 5. ˜V' 수식 글꼴로 블록이 갈림 · too_short) = 손 크롭으로 남김 · selftest 328/0 · 변이 14/14 빨강 → ⏭ lab 옛/새 대조 (빠진 그림 논문 · 라이브러리 전체 판정 바뀐 블록 · kahle 글꼴 진단) → 미리보기 → 적용 → 사람 리뷰. ⏩ lab 대조 (8fabee4f8): PDF 148 · 블록 41,948 중 판정 바뀐 블록 10 = kahle SI 6 (그림 S1–S3 · 표 S2–S4) + pranami SI 패널 4 · 본문을 캡션으로 잘못 잡은 것 0 · 잃음 0 · kahle 본문 f2 · f5 는 글꼴 이름이 가려져 (AdvOT…) 굵기를 못 읽었고 pranami fS2 는 채우기가 dup_label 로 건너뜀 → 같은 날 보강: 머리 · 뒤 글꼴 짝이 같은 문서의 글로 받은 캡션 짝과 같으면 캡션 (how doc_style) · 채우기는 캡션마다 패널 글자가 다른 같은 번호 묶음을 통째로 더함 (패널 하나만 이미 있으면 안 옮김) · selftest 335/0 · 변이 15/15 → ⏭ lab: 판정 바뀐 블록이 kahle · pranami 밖에 없으면 그 두 편만 채우기 적용 → PNG 사람 리뷰. ⏩ lab 8dc73232d: 판정 바뀐 블록 13 (밖 0 · 남은 verb_rest 0) → kahle f2 · f5 · fS1 · fS2 · fS3 더함 → 다섯 장 다 직접 봄 · 맞음 (`litdb/_curation/crop_gaps_fill_2026_12_02_caprej_review.json`) · pranami fS2 · fS2p2 는 lab 작업 폴더 sparse (png_not_on_disk) → ⏭ 꺼낸 뒤 다시 · why_gaps 보고는 `| head` 로 끊겨 안 써짐 (다시). ⏩ lab 4b1601296: pranami fS2 (패널 b) · fS2p2 (패널 a) 더함 → 두 장 직접 봄 · 맞음 · why_gaps 다시 (83 키: no_text 26 · pdf_not_found 16 · crop_no_graphics 14 · crop_no_region 12 · found_now 6 · caption_mid_block 3 · crop_blank 2 · no_text_layer 2 · caption_rejected 1 · refs_only 1) → ✅ **③ 끝** (7 키 중 6 채움 + 패널 1 · 남은 chen f5 = 손 크롭) → ⏭ kahle f7 · f13 (가운데 줄 · 글꼴 짝 근거) · ④ no_text · ⑤ 영역 · 그래픽. ⏩ **②b 도구** (같은 날): 블록 가운데 캡션 줄의 막이 (prose_wrap · weak_head · in_caption) 를 굵기 말고 글꼴 짝으로도 푼다 — 그 줄의 머리 (한 글꼴) · 뒤 첫 글자 글꼴 짝이 문서에서 글로 받은 캡션 짝이고 앞 줄 끝 글꼴 ≠ 머리면 나눔 (by doc_style · kahle 본문 글꼴 이름이 가려져 굵기 근거가 안 섬) · selftest 339/0 · 변이 5/5 → ⏭ lab: 전체 PDF 가운데 줄 판정 대조 · kahle · jadidi 채우기 · 리뷰. ⏩ lab 7917a2897: 가운데 줄 후보 102 중 판정 바뀐 줄 4 (jadidi f3 · kahle f7 · f13 · liu2026 f8 — 전부 진짜 캡션 · 잘못 나눈 것 0) → kahle f7 · f13 · jadidi f3 더함 → 세 장 직접 봄 · 맞음 (jadidi f3 은 위 본문 식 (1) 잘라냄) · 기록 `litdb/_curation/crop_gaps_fill_2026_12_02_mid2b_review.json` → ✅ **②b 끝** · why_gaps 80 키 (caption_mid_block 0 · caption_rejected 1 = chen f5 손 크롭) → ⏭ ④ no_text 26 · ⑤ crop_no_graphics 14 · crop_no_region 12 · (선택) digest 가 안 다루는 번호 구멍 (liu2026 f8 등) 채우기. ⏸ **12-02 사용자: '우선 여기까지 · 기억했다가 오리진 (friendly) 브랜치로 돌아가서 진행'** (토큰 부족) → 복귀 뒤 이어서: ④ no_text 26 (PDF 에 번호 글이 없음 — 다른 판 PDF · SI 판 확인) · ⑤ crop_no_graphics 14 · crop_no_region 12 · crop_blank 2 (키마다 `--why --why_key` 진단부터 · 옛 스캔본 섞임) · pdf_not_found 16 (SI PDF 구하기) · chen2011 f5 손 크롭 · (선택) digest 밖 번호 구멍 (liu2026 f8) · 진단 방법 = 최신 보고 `crop_gaps_why_2026_12_02_mid2b.json` 의 키마다 PDF 글에서 번호 흔적 정규식 검색 + `--why` 출력 · 쪽 글자 수 · 그림 수를 lab 에서 한 파일로 (대피 세션 스크래치패드의 diag45.py 는 남지 않는다 — 다시 쓴다). ⏩ **12-08 ④ 도구 (복귀 뒤)** — no_text 26 의 뿌리로 보이는 것 = lab 링크 폴더가 다른 파일을 가리킴 (12 편 '지금 그림 0 · 0.1 s' · 본문=SI 같은 파일 · luo2022 SI p1 = 남의 문서): `--why_gaps` 원본 대조 — 논문마다 pdf_facts (링크 대상 · 크기 · sha16 · 쪽 · 글자 · 'Fig' 낱말 · 1 쪽 머리) · source_check (쪽 (본문 / SI) 마다 저장 행 (손 크롭 빼고) 을 지금 추출기가 같은 키 · 같은 쪽으로 다시 자르나 · 저장 3 이상에서 절반 미만이거나 본문=SI 같은 파일이면 의심) → 의심 쪽 키는 새 원인 `pdf_mismatch` (found_now 보다 먼저 · 한계 = 추출기 퇴행도 의심으로 보인다) · `--fill_gaps` 도 그 쪽 키를 안 옮긴다 · `--pdf_roots <폴더…>` = 의심 PDF 와 같은 이름 파일을 찾아 같은 잣대로 대조 (relink 후보 · same_page 많은 차례 · 숨김 폴더 · 같은 sha 사본 뺌 · 못 읽는 후보는 오류로 남김 · 뿌리마다 있음 · PDF 수) · `--why_pages <폴더>` = 캡션 · 후보 줄이 있는 실패 키의 쪽 그림 JPEG (캡션 빨강 · 최종 크롭 파랑 · 경계 주황 …) · selftest 359/0 · 변이 22/22 빨강 → ⏭ lab 블록 (보고 `litdb/_curation/crop_gaps_why_2026_12_08.json` + 쪽 그림 `litdb/_curation/crop_gaps_pages_2026_12_08/`) → 쪽 그림 직접 보기 → 4/4 후보는 링크 고침 → 영역 · 그래픽 없음 고침 설계. ⏩ **12-08 lab 쪽 그림 30 장 다 봄 → 고침** (c1b6f705 렌더 · 꼴 13 · 기록 `litdb/_curation/crop_gaps_classes_2026_12_08.md`): 약한 그래픽 문 (벡터 < 6 · 점 구름 · 성긴 선 그림) · 그림 안 글 (바탕 담김 · 캡션 옆 짧은 줄 · 스캔 쪽) · 옆 단 캡션 합침 막이 · 본문 '(cf.' 뒤 가짜 캡션 → `extract_figures.py` 9ba14895 (selftest 415/0 · 변이 26 다 잡힘 · hong2026 옛/새 대조 같음) · 남긴 꼴 = 쪽 · 단 넘는 캡션 (mun f6 · liyaru fS9 · whitten f5 · hong2026 f6) · 스캔 캡션 둘 (patil f2 · storakers f1) · chen2011 f5 손 크롭 · ⏭ **lab 블록 2** (가짜 홈에서 끝까지 통과): 내용으로 원본 찾기 + 링크 바꿈 (`--pdf_find --relink_apply` · `~/litdb_gap_inbox` 의 링크만) → 다시 진단 + 쪽 그림 (`crop_gaps_why_2026_12_08b.json` · `crop_gaps_pages_2026_12_08b/`) → 라이브러리 전체 `--refresh` 미리보기 (`refresh_preview_2026_12_08.log` · 장수 바뀐 논문만 · 적용 안 함) → push → 바뀐 논문 열어 보고 적용 판정. ⏩ **12-08 lab 에서 도는 중** (사용자 붙여넣기 '받은 판 89c418075' 뒤 화면 조용 = ① 이 C: PDF 3,510 개의 첫 2 쪽을 /mnt/c 너머로 읽는 중 · 로그는 첫 편 '[1/N]' 줄이 나올 때 한꺼번에 찍힌다) · 확인 블록 (단계 · 90 초 CPU · 열린 PDF 폴더 + 지문 · 로그 크기) 을 답에 줌 · ⚠ 블록 끝 push 는 **거절된다** (원격이 9 커밋 앞섬) — 커밋은 `~/wt_litdb_gaps` 에 남는다 → 끝나면 병합 + push 한 줄 (마지막 커밋 'lab run 12-08b' 확인 → fetch → merge → push · 여기서 가짜 원격으로 거절 → 병합 → push 통과). ⏩ **12-08 lab 결과 → 고침 셋**: ① 원본 찾기가 후보 하나 (11 MB · 1 쪽에 DOI) 의 미리 자르기에서 2.5 h 넘게 서서 43 편 중 36 편이 못 돌았다 → 후보마다 자식 프로세스 + 시간 제한 (`--find_timeout` 300 s · 넘은 후보는 '확인 못 함' · 링크 안 바꿈 · e6308dd3 · selftest 418 · 변이 9 다 잡힘) · ③ 45 편 `--refresh` 미리보기가 PyMuPDF 안에서 SIGSEGV (rc 139) 로 통째로 죽음 → 편마다 자식 프로세스 + 시간 제한 (`--refresh_timeout` 1800 s · 죽거나 넘은 편은 '비교 못 한 편' · 표와 `--apply` 에서 빠짐 · rc 5 · faulthandler 스택 · 86dd34a1) · 커밋된 보고서 19 개에 lab 홈 경로 (계정 이름 포함) 1,712 곳 → 도구가 `~/` 로 쓰고 19 파일을 같은 식으로 가림 (키 · 형 그대로 · bc65a1f0 · ⚠ git 기록에는 옛 경로가 남는다) → ⏭ lab 블록 4 (①② push + ③ 다시) 출력 대기 → 바뀐 논문 열어 보고 적용 판정. ⏩ **12-09 lab 블록 5 (83170055 · 병합 9ccc7b4c)**: 다시 진단 → `--fill_gaps --apply` 36 키 · 24 편 (안 옮김 pdf_not_found 14 · pdf_mismatch 14 · not_cropped_now 9 · withdrawn 5 · 그 밖 6) → 36 장 다 봄 (`litdb/_curation/crop_gaps_fill_2026_12_08_review.json`): 맞음 31 · 틀림 2 (park2026 f2 = 그림 2 아래 띠만 · wu2026 fS15 = 캡션 CCD 인데 SEM · EDS 띠 → 둘 다 뺌 · withdrawn) · 겉모양 2 (deklerk2018 fS4 위 본문 줄 → 144 px 잘라냄 · ning2023 fS16 가로축 이름 아래 반 잘림 → 둠) · 확인 못 함 1 (storakers1997 f7 위) · 틀린 둘 다 가로/세로 > 5 띠 (나머지 ≤ 3.8) → 띠 크롭을 사람 확인으로 돌리는 검사 후보. `--refresh` 미리보기 (`refresh_preview_2026_12_08b.log` · rc 5): 43/45 비교 (yu2025 SIGSEGV = PyMuPDF find_tables → get_layout (onnx) 안 · lu2024 1800 s 넘음) · 키 바뀐 16 편의 빠지는 키는 손 크롭 (manual_crop) 이거나 이름 바꾼 행 (liu2025 fED1) — 추출기 퇴행 0 · `--apply` 가 실제로 덮어쓸 편은 peng2026 · vanberkel2026 둘뿐 (🔒 편은 건너뜀) → **적용 안 함 (지금)** → ⏭ lab: 두 편 새 판 크롭 렌더 → 옛 · 새 나란히 · park2026 그림 2 · ning fS16 · storakers f7 다시 자르기 · pdf_mismatch 5 편 · pdf_not_found 14 키는 맞는 SI PDF 가 있어야 한다 (사용자).
- ⏸ **대기 · hit RTX 5060 Ti 16 GB** (사용자 12-02 *'gpu 오면 얘기해줄게 그때 작업하자'*) — 설치 뒤 hit 의 Claude 앱 (TeamViewer) 에 GPU 인계 섹션. 지금은 손대지 않는다. ⏩ **12-02 저녁 (사용자 덧붙임)**: ASUS 5060 Ti (높이 120 mm + 위쪽 8 핀) 는 7920 에 안 들어간다 (옆판 평평 · 기판→틀 가장자리 ≈ 11–12 cm 사진 어림 · Dell 한도 111 mm) → **구매 안 함** · 업체에 '높이 111 mm 이하 · 전원 단자 끝 (또는 보조 전원 없음)' 카드 문의 중 · 그동안 GPU 일 = ibb 3090 × 3 · local-gpu 스킬 §3 · §6 카드 줄은 그 스킬이 있는 쪽에서 고친다 (이 저장소에는 없다).
- 🎬 **[혁주] 설명 영상 hj01 (AVI)** — ✅ **최종 r13** (635.70 s · sha256 4037c60d…) · 승인 ① (*'이거말고는 괜찮아 수정하고 승인'*) · 승인 ② (*'승인이야'* · 공개판 꾸러미 2a89718e… · 시청자 대본에 화면 문헌 넷 더함) · 올리기는 사용자 · 목소리 결정 공개판 = 문정 · 내부판 = Melo · 남은 Typecast 글자 1,654.
- 🎁 **AVI 인계 ZIP (DEM 브랜치 AVI · MCP 스킬 개발용)** — ✅ **최종 ZIP 보냄 12-02** (`avi_hj01_handoff_final_2026_12_02.zip` · 212 MB · sha256 a25b7682… · ZIP 1 을 대신함) · 목록 `kb/projects/avi_hj01_handoff_2026_12_01.md` · 받는 쪽이 DEM 세션에 넘긴다 (사용자).
- 🚀 **우주 · cascade 묶음 3C — ✅ 마감 12-01** (`db/properties/cascade_axes_bundle3c_closed_2026_12_01.json` · `D-2026-12-01-cascade-bundle3c-space-closed` 비준 · 1 차 G6 멈춤 → 덧붙임 2 (가) → 봉인 v2 f5f6adc0 → 다시 돌림 850d0a3b6: G6 통과 · **G3 불통과 (간격 0.0097 eV < 0.10)** → 시나리오 C 판정 없음 · 산물 0 건 · 재개 조건 §9 ①–③ 만)
- ✅ **우주 · K1 열팽창 α(T) — ⏹ 보류 마감 12-13 (머리값 보류 `withheld` · G6 4.49σ + 293 K 1차 정상성 Q8)**: 개정 3 → agy FD (GO 조건부 · 합성 재현으로 agy 셈 하나 바로잡음) → **개정 4 비준** (과도 판정 W 30 ps · 10 ps 고정 블록 · Student-t · 파일럿 140 ps · G-mode 293.15 K NVT · 열린 질문 15 결정) → 도구 반영 88b8048f3 (selftest 221 · 합성 문 τ_V 2 ps 0.8 % · 변이 151 · 드라이버 48) · ⏭ **학교 RTX 3090 × 3 (12-02 도착) 로 옮기는 '기계 옮기기' 개정** (FD Q7: G0 · 환경 해시 · 416 · 1,404 원자 VRAM 드라이런 · G1 · G-mode · 파일럿도 새 서버) → 0 단계 · ⚠ 카드 문구 '비용 0.1 % 미만' 은 실제 ≈ 0.3 % (도구 노트에 바른 값) ⏩ **12-02 개정 5 비준 (사용자 '권고대로 하고' · 결과 전)** — 기계 = ibb (`D-2026-12-02-space-k1-lpscl-alpha-t-amend5-ibb` · 카드 키 '⏩_개정_5_기계_옮기기_ibb') · α 런은 ibb 한 기계 · 한 판 (uma env = kgy 판) · 시작 조건 = ibb 보정 (A_s3 에너지 1e-6 Ry 안) · 환경 해시 봉인 · G0 다시 · VRAM 드라이런 416 · 1,404 (1,404 OOM → G7 은 gabia · 미리 선언 · 드라이런 전 바꿀 수 있음) · G1 · G-mode · 파일럿 새 서버 · 큐는 처음 직렬 하나 (나누기는 보정 뒤 새 결정) · 연속 최대 7 일. ⏩ **12-06 ibb 시작 조건 ③ 준비** (기계 배정 위임 · ibb = K1) — 잡 `tools/space/k1_g0_vram_ibb.sbatch` (G0 둘 → VRAM 416 · 1,404 × default · turbo) · 드라이런 도구 `k1_vram_dryrun.py` (15/15) · 감시 (21/21) · 블록 = K1 도구 문서 끝 절 · ⏭ 사용자 제출 → 판정 회수 → plan seal (새 루트) → 첫 잡 · ⚠ c1–c3 담금질 구조 반입 길 (큐가 담금질 잡을 건너뛰는 길 없음) 은 첫 잡 전에 정한다 ⏩ **12-06 개정 6 — 기계 ibb → kgy (결과 전 · 사용자 *'그게 나을듯'* · 기계 배정 위임)** — ibb 잡 395909 는 자리 대기 (예상 12-08 14:39) 라 취소 (사용자 scancel) · kgy 는 ③ 마감으로 빔 · `D-2026-12-06-space-k1-lpscl-alpha-t-amend6-kgy` active · 카드 키 '⏩_개정_6_기계_kgy' · 시작 조건 ① 해당 없음 (kgy = 기준 기계) · ② env_record 를 G0 잡이 남김 · ③ G0 + VRAM 드라이런 kgy (판정 규칙 그대로 · 카드 표본은 다른 사람 화면 앱 포함) · 담금질 c1–c3 도 새 루트 큐가 만든다 (개정 5 의 'kgy 0 단계 기록' 은 저장소에 없음 → 반입 길 불필요) · 도구 206f71a44 (잡 bash 로 · judge --machine 16 · 감시 tmux 34) · 블록 = K1 도구 문서 끝 절 (가짜 HOME 양성 1 · 음성 3) · ✅ ibb 395909 취소 끝 (12-06 · sacct CANCELLED · 큐에 없음 · 계산 0) ⏩ **12-07 kgy 시작 조건 ②③ 끝** (00:33 · 156 s) — G0 221 · 48 · env_record b160fbc9 · VRAM 416 fits · 1,404 fits (G7 도 kgy) · 카드 최대 23,984 MiB (98 %) ⚠ (1,404 turbo · 다른 사람 몫 포함 · 기준 넘음 ≠ 실패) · 도구 결함 (gpumem.csv 0 바이트 · 판정기가 카드 검사를 조용히 건너뜀) → 46058ee4e 고침 · 카드 키 '⏩_개정_6_시작_조건_②③_kgy' ⏩ **12-07 봉인 · 첫 잡 블록** — 감시 `tools/space/watch_k1_queue.sh` (cda6f1ce9 · selftest 29 · 값 안 냄) · 블록 = K1 도구 문서 끝 절 (④ 지문 미리 보기: UMA 체크포인트 = 원장 07068e9c · 가짜 HOME 양성 1 · 음성 3) · 루트 `~/work/runs/k1_alpha_kgy_2026_12_07` ⏩ **12-07 02:49 첫 잡 시작 (kgy tmux k1_q)** — 지문 미리 보기 통과 (UMA 07068e9c = 원장) · 봉인 9e32fdda · 첫 잡 지문 기준 · G1 EOS 끝 · G9 포논 진행 · 카드 키 '⏩_개정_6_봉인_첫_잡_kgy' ⏩ **12-07 02:53 G1 통과** (V₀ 비 −1×10⁻⁵ · B₀ 비 +1×10⁻⁵ · ΔB′ −0.045 · 문턱 1 % · 20 % · 1.5) — 너무 가까워 원자료 대조: UMA 크기 에너지 (−215.9 eV) · 지문 uma · 8 점 수렴 · 독립 재맞춤 같음 → 진짜 · 카드 키 '⏩_개정_6_G1_판정_kgy' · 큐 다시 (queue_2 · G-mode NVT → 담금질 → 파일럿 140 ps → G-mode 판독) ⏩ **12-07 0 단계 끝 (7.90 GPU-h)** — 파일럿 과도 첫 판정 통과 (버림 20 ps) · τ_V 0.066 ps · t_prod 200 ps (규칙 아래 끝) · G-mode turbo (ΔP 최대 4×10⁻⁴ GPa) · 카드 키 '⏩_개정_6_파일럿_G-mode_판정_kgy' · **11:06 주 15 런 시작** (queue_3 · 각 220 ps · turbo) → G8 UMA 둘 → ⏭ G8 DFT (밖 잡) 앞 멈춤 · ⚠ C3 · G7 (1,404 turbo 98 %) 은 띄우기 전 카드 사용 다시 보고 사용자 결정 · 12-07 사용자 *'kgy는 놔두지 뭐 그대신 dem 쪽에서 ibb gpu 사용할세'* — K1 은 kgy 그대로 (개정 7 · ibb 병렬 안 함) · ibb 빈 GPU 는 DEM 쪽이 쓴다 (이 세션은 ibb 에 잡을 올리지 않는다) ⏩ **12-09 G8 DFT 탐침 블록** (K1 도구 문서 끝 절 · kgy tmux `k1g8` · 봉인 worktree 2b87799e 그대로 · 지문 넷 · 점 10 · 점마다 ≈ 8 분 · VRAM 여유 12,000 MiB 문턱 · 가짜 HOME 양성 1 · 음성 9) → ⏭ 사용자 실행 → 끝나면 g8-table · `g8 --choose_M` · M 점 블록 → ledger-add → 큐 다시 (C3 · G7 은 띄우기 전 카드 사용 보고 사용자 결정 — 그대로). ⏩ **12-09 12:09 사용자 실행 → ④ DRY_RUN 에서 멈춤**: ① ✓ (GPU 3,995 MiB) · ② ✓ · ③ 입력 10 점 생김 · ④ ⛔ `/home/kgy/work/pseudo` 에 밑줄 표기 PP 넷 (li · P · s · cl) 없음 → 시작 안 함 · 계산 0 · 원인 = G8 틀 `runs/static_ab/a/scf.in` 이 밑줄 이름 · static_ab manifest 가 '파일명은 기계에서 맞춘다' 라 했는데 kgy 에 안 맞춰 둠 · 실행기는 `-f` 만 봄 → 고친 블록 (PP `cp -n` + static_ab sha256 대조 · `$D` 있음 · 출력 0 꼴의 ①) 은 대피 서브 세션이 (인계 카드 §2). ⏩ **12-09 서브**: 고친 블록 냄 — K1 문서 '## kgy G8 DFT 탐침 블록 — 고친 판' 절 (① 있는 입력 10 · 출력 0 · ③ PP 넷 검사용 `cp -n` + 해시 · 있던 파일 안 덮음 · ④ 로그 dry2) · 가짜 HOME `tools/space/test_k1g8_block.sh` 87/87 · 변이 17/17 → **사용자 실행 대기** · 12:44 감시 (사용자) = k1_q 없음 · G8 DFT [멈춤] · GPU 3.9 / 24 GB · 누적 53.29 / 450 GPU-h. ⏩ **12-09 12:56 띄움 (사용자)**: 고친 블록 ①–⑤ 통과 · PP 넷 ← `~/work/pseudo_wadu` (해시 맞음) · tmux `k1g8` · 첫 점 `k1g8_T253.15_s12500` · 입력 지문 `f4290f2fae9df163` · 10 점 ≈ 1.5 h ⏩ **12-09 17:31 완료 실측 (사용자 watch)**: `완료 10 / 10 · 진행 0 · 문제 0` (16–18 회 SCF 수렴 · 점당 평균 31분 · `tmux k1g8` 끝남 · GPU 3,903 / 24,576 MiB) → `g8-table` · `g8 --choose_M` 통과 (12-09 17:45 · 사용자 실행 · `plan check` `9e32fdda…` 결정 5 건 · `g8_table.json` 10 행 · **`M = 20 (개정 2 Q3)`** · `tau_V` 0.052/0.067 ps · 간격 5.0 ps · 격자 20/20 `enough=True` · 탐침 겹침 5/5 · 탐침 PWSCF WALL 합 **4.53 GPU-h** · 점당 27.2 분 → 본 런 추가 30 점 · 전체 40 점 · 어림 ≈ 13.6 h) → `M=20` 본 런 블록 준비 (K1 문서 끝 절 · `tools/space/test_k1g8_m20_block.sh` 41/41 · 변이 13/13) → ⏩ **12-09 19:38 띄움 (사용자)**: ①–⑤ 통과 (`g8-inputs --M 20` 40점 · 기존 10점 무변경 · `DRY_RUN` 설정 균일 `key 070d5476` · 건너뜀 10 · 대기 30 · `tmux k1g8` · 첫 새 점 `k1g8_T253.15_s102500` 시작 · `완료 10 / 40 · 진행 1 · 문제 0` · 예상 완료 ≈ 12-10 09:15 KST) ⏩ **12-10 09:17 완료 40/40 (사용자 watch)**: `완료 40 / 40 · 진행 0 · 문제 0` (16–18 SCF · 30점 평균 26분 · `tmux k1g8` 끝남 · GPU 3,853 / 24,576 MiB) ⏩ **12-10 09:44 큐 블록 ① 재개 (사용자)**: ①–⑤ 통과 (`g8-table` 40행 · `PWSCF WALL 17.979 GPU-h` · `ledger-add g8_dft done` · 누적 `71.27 / 450.0 GPU-h` · `c2-volume --apply` 결정 6건 · UMA 지문 `3ab6f56c…` 일치 · `tmux k1_q --k1_block 1` · `C1 0/2 [진행]` `c1_c1_T293.15_P+0.20` · `C2 0/4` · 남은 6런 ≈ 13–15 h · 예상 완료 12-10 23시–12-11 01시 KST) ⏩ **12-11 07:19 블록 ① (34/34) 완료 · 자동 정지 (사용자 watch)**: `C1 2/2 · C2 4/4` 결측 0 · 누적 **`87.57 / 450.0 GPU-h`** (장부 39행 · 로그 `[K1] 봉인 순서 끝 (이 블록)` · GPU 3.8/24 GB · 판독 전) ⏩ **12-11 07:38 사용자 결정 ('가 권고대로')**: 봉인 판 `2b87799e` 그대로 `--k1_block 2` 14런 (`C3` 포함 · 실제 OOM 시에만 대안 개정 · `results_seen = false`) ⏩ **12-11 07:57 블록 ② 기동 (사용자 watch)**: `tmux k1_q --k1_block 2` (`② 바깥 0/6 [진행]` · `main_c3_T233.15 · t 2.3 ps · eq · T 235 K` · GPU `15.4/24 GB` · 누적 `87.57 / 450 GPU-h` · 바깥 6런 ≈ 18 h → `C3` 12-12 새벽 · 전체 ≈ 60–75 h) → ⏭ 완료 뒤 한 번 판독 (`g9`/`g8`/`readout`). ⏩ **12-13 18:50 완주 · 잠정 판독 (`643b95f4…`) · 원시 진단 · 정식 보류 마감 (사용자 12-13 '권고대로 하고')**: 봉인 48/48 완료(`done 47` · `missing 1`: `c6_c6_T253.15` · `C3` 1,404원자 `turbo` OOM 없이 2/2 완료 · 누적 `144.73 / 450 GPU-h`) · `headline = null` (보류 2건: `293.15 K` `c1`/`c2` 1차 정상성 `Q8` + `G6` NPT vs NVT `4.49σ`) · `G1`/`G-mode(turbo)`/`G3`/`G4`/`G5`/`G7`/`C4`/`C5` 통과 · `G8`(40점 DFT) `'G8 fail (UMA bias exceeds threshold)'` (`2σ` 비유의) · `G9` `R(253 K)=0.837` `cold_caveat` · 원시 진단(새 계산 0건)에서 1차 실패 7건 전원 `f_hop=0` 및 NVT 동일 `50–100 ps` 느린 요동 확인 → **마감** `db/properties/space_k1_lpscl_alpha_T_closed_2026_12_13.json` (`citable: false`) · `D-2026-12-13-space-k1-lpscl-alpha-t-closed` active · 우주 허브 §8 갱신 · 재개 시 `500–1,000 ps` + 긴 블록 SE + `G8` 분산 저감 새 카드 · **kgy GPU 비었다**.
- 🚀 **우주 · HTCS (하위 가지 · 12-16 사용자 *'htcs를 우주배터리 하위로 용훈 포메이션 조정해줘'*)** — ⏹ **12-23 닫힘 — 사용자 12-23 17:05 *'HTCS 1호 닫기'*** (`D-2026-12-23-space-htcs-closed-before-stage2` active · `db/properties/space_htcs_closed_2026_12_23.json`): 듀엣이 논문 다섯을 끝냄 (N-249 – N-253) → 조성표 36 줄을 우리가 따로 읽어 다 맞음 → 라벨 다시 셈 (Ga 거의 안 녹음 0.075 · Sn 미정 · 나머지 그대로) → 단순한 규칙 둘이 여전히 넘어 **여는 조건이 안 참** (잣대 넷 다) → 미리 정한 대로 2 단을 안 열고 닫음 (GPU 0 · GX 대조표 8 절) · 옛 결정 `D-2026-12-22-space-htcs-solubility-map` 은 대체됨 · **할 일 없음** (다시 여는 조건은 마감 기록에만) · 아래는 지난 기록 · ① S6 도펀트 풀 감사 ✅ **12-22 판독 · 닫힘** (결정 `D-2026-12-16-s6-dopant-pool-audit` active · 사용자 12-21 '다 권고대로' · MP 2026.09.28 · 쌍 N_auto 387 · 91 명단과 겹침 82 · ③ 자동에만 305 · ④ 명단에만 8 (Li 일곱 · As) → 라벨 '누락이 열 이상 — §2c(b) 1 순위 근거' · 풀을 넓히는 계산은 사용자 · 민감도 96 변형 다 ③ ≥ 102 · citable false · `db/properties/dopant_pool_audit.json` · 기록 `kb/projects/s6_dopant_pool_audit_blocks_2026_12_16.md`) · ⚠ 큐레이션은 47 이 아니라 계획 91 종 (47 = 06-29 O·F 부분집합) · 🟡 ② **우주 HTCS 카드 초안 개정 2 · 12-22 (proposed · 에너지 계산 0 건)** — `db/properties/space_htcs_estimand_2026_12_22.json` · `D-2026-12-22-space-htcs-solubility-map` · 묻는 것 = 도펀트가 '논문에서 단상으로 보고된 도펀트' 쪽인가 (개정 2 에서 좁힘 · 새 축 ⑧ 녹는 에너지 · UMA · 등급만 · eV 비인용) · 규칙 목록 731 → 원소 · 산화수 76 → 셀 122 · 후보 자격 39 (대조를 빼면 27 줄 · 43 셀) · 1 단 MP 계면 반응은 기록만 · 2 단 알려진 도펀트 시험 (녹음 Ag · Mg · Si · Al · Ca 대 거의 안 녹음 Y · La · Nd · Sb · Ta · 우연 0.020 · 떨어지면 지도 없이 닫음 · 단순한 규칙 둘도 넘으므로 넘어도 증명은 아님) · 3 단 지도 104 셀 · 4 단 DFT 는 3 단 전에 개정으로만 · 반박 GW 두 곳 다 NO-GO → 사용자 *'모두 권고대로 진행'* → 개정 1 반영 끝 (대조표 `kb/reviews/claude_GW_reconcile_space_htcs_card_2026_12_22.md` §6 · §7 · 재현 `kb/reviews/claude_GW_repro_2026_12_22/README.md` 는 옛 커밋에서만 돈다) · 도구 `tools/space/htcs_designs.py` (판정 규칙 · 카드 대조까지 코드 · `check` ✅ · selftest 185) · ⚠ '거의 안 녹음' 다섯 가운데 Li₆PS₅Cl 에 금속만 넣은 실험이 하나도 없다 (Zn · Ga 는 금속만 넣은 보고와 같이 넣은 보고가 반대라 미정) → 미리 정한 갈래대로 질문을 좁힘 · ⚠ 상한 90 GPU-h 는 전체 어림 101 – 252 보다 작다 → 속도 시험 뒤 사용자가 한 번만 다시 정함 · ✅ 라벨 논문 다섯 읽고 라벨 표 다시 (12-22 · `3b889b39f`) · **재확인 GX** (`kb/reviews/codex_GX_prompt_space_htcs_card_rev2_2026_12_22.md`): ✅ **Codex 회신 12-22 · 조건부 GO** (`kb/reviews/codex_GX_reply_space_htcs_card_rev2_2026_12_22.md` · 2 단은 중단 시험으로 유지 권고) — 우리 재현 `kb/reviews/claude_GX_repro_2026_12_22/README.md`: 코드 지적 넷 다 맞음 · 라벨은 시료 71 줄로 다시 읽어 Ca 미정 · Ga 거의 안 녹음 (4 대 6 · 우연 389/18900) · 저자가 표시 안 한 봉우리까지 세면 Si 미정 · In 거의 안 녹음 (3 대 7) 인데 어느 쪽이든 시험은 열림 · **Al 하나가 여닫음을 정한다** · ✅ **agy 회신 (⚑보조) 12-22 · NO-GO · '지금 닫기' 권고** (`kb/reviews/agy_GX_reply_space_htcs_card_rev2_2026_12_22.md`) → **대조표** `kb/reviews/claude_GX_reconcile_space_htcs_card_rev2_2026_12_22.md` (26 줄 · 우리 재현 `agy_repro`): agy 만 잡은 진짜 결함 셋 (녹음 대조 하나가 높으면 등급 기준이 뒤집힘 · 한 묶음만 빈 자리 · 동률이 다른 묶음 후보까지 풀음) · 전하 × 원자번호 한 줄이 어느 라벨 배치에서나 라벨을 다 가른다 → 시험을 넘어도 구별이 안 된다 · ✅ **사용자 답 12-23 *"HTCS 모두 권고대로"* (엇갈린 여섯 칸 다 권고대로 · 대조표 §6)** — ① 2 단을 돌리나 (Codex) / 지금 닫나 (agy) → **논문부터 (GPU 0)**: '단순한 규칙 둘이 떨어지는 라벨 표' 를 여는 조건으로 더하고, 그런 실험 (거의 안 녹음 Na · K · Rb · B · Cu / 녹음 In · Ba · Bi · Sb³⁺ · Hf 등) 을 찾으면 돌리고 못 찾으면 닫는다 · ② 라벨 잣대 = 저자가 표시한 둘째 상 + 회절을 보인 시료만 (Ca 미정 · Ga 거의 안 녹음) · ③ 되풀이 · 세 열 규칙은 지금대로 · ④ 미정 원소는 후보 자리에서 뺌 · ⑤ 같이 넣은 판은 4 단 규칙 뒤 · ⑥ 볼밀 문장 지움 · 카드는 안 고침 (개정 2 그대로 · proposed · 비준 아님) · Kang 2023 원문 확인 = Sn 미정 (0.075 / 0.10) · ✅ **라벨 문헌 찾기 12-23** (검색 15 회 · 초록까지 · GPU 0 · 대조표 §7): 단순한 규칙 둘을 떨어뜨리는 농도열은 안 나옴 → 여는 조건 안 참 · ⏭ litdb 다섯 편 (듀엣) = Seol 2023 (Ga · Electrochim. Acta 441, 141757) · Hwang 2024 (Sn · 10.1021/acsaem.4c02036) 먼저 · 그다음 Kang 2023 · Hikima 2020 · Toan 2024 → 라벨 다시 봉인 → 개정 3 또는 마감 기록 (마감 쪽이 유력) · ✅ 우리 문서의 저자 · 자리 글 고침 12-22 (Al–Cl 논문 제1저자 'Yu' → **Choi** · Ca 는 원문이 48h 에만 · Al 은 조성식의 가정 — `db/literature/lpscl_doping_precursor_compounds_review.md` · `kb/results/cascade_v23_literature_grounding_2026_06_25.md` · `kb/methodology/dopant_site_preference_literature.md` · `scripts/doping/site_preference.py` · `db/doping/site_preference_initial.json` · 자리 · 점수 그대로) · ⏳ 같은 글이 남은 도구 셋 (`tools/doping/site_preference.py` Ca · Al · `preflight.py` · `substitute_struct.py` 의 'Yu 2022') 은 Li₂S S0-5 회수 뒤에 (회수 기록이 도구 지문을 담고 있다) · 정의 `kb/concepts/htcs.md` · 허브 §4 · §6 · 용훈 포메이션에서는 `우주배터리` 절 안의 HTCS 행.
- ✅ **추출기 뒤처리 닫음 12-02** (사용자 *'그렇게 크리티컬한거 아니면 닫자'*) — lu2024 다시 자르기 (0576c5741) · 웹앱 'Figure 2-1' 링크 (51676f5ea) · yang2021 쉼표 캡션 규칙 + zhou2026 SI 그림 3-11 키 `fS3` → `fS3-11` (3d97d1ca9 · selftest 234 · 웹앱 172 통과) · lu2024 그림 1 · 4 맨 위 얇은 쪽 선은 **그대로 둔다** (사소 · PDF 가 lab 에만 있다).
- 🖥 **학교 GPU 클러스터 ibb (12-03 ~ 01-02 · RTX 3090 24 GB · qos rtx3090-5 (5 장 · 12-03 · 같은 계정을 DEM 도 씀 · 12-02 첫 기록은 × 3 · rtx3090-3) · 홈은 링크 (12-15 확인 · 실제 경로 셸 길 = `kb/projects/dem_req03_theta_v1_ibb_blocks_2026_12_15.md` §2-1) · **잡 하나 최대 7 일 · `--mem` 을 적는다 (12-23 · 14 일로 내면 시작하지 않는다 · 안 적으면 노드 전체를 잡는다 · DEM 03 허브 §31)** · CPU 는 따로 cpu-60)** — 사용자 12-02 *'kgy, gabia 에서 설정한 환경처럼 ibb 도'* → `setup/new_server_ibb_setup.sh` (faa6215f7 · 붙여넣기 Phase 0–8 · kgy 판 그대로: NVHPC 24.11 · CUDA 12.6 · HPC-X · cc86 · QE 7.4.1 pw + neb · 빌드 = `tools/vgcf_hbn/build_qe_neb_gpu_kgy.sh` · 실행 = `tools/lib/qe_gpu_runtime.sh` · uma/dft env = kgy pip 목록 그대로 · pseudo · UMA 캐시는 lab 을 거쳐 · 주소 · 계정은 안 씀) · 보정 = 같은 입력 유리 검사 A_s3 (kgy 9m45s · gabia 2m42s · E −2428.95245987 Ry 두 기계 같음) · 3 장 시험 = k222 (gabia 55m02s · 한 장 추정 29.4 GB → 평면파 나눔 / k 풀) · NGC 컨테이너 안 씀 (최신 7.3.1 · 우리 도구가 v.7.4.1 머리를 검사) · ⚠ 24 GB 에 안 드는 잡 (b2o3 9 단계 · B 자리 · Li₂S NEB · 탄성 · W_ad V4 — 실측 30–41 GB) 은 gabia · K1 은 '기계 옮기기' 개정 뒤 (Q21 처음엔 직렬 큐 하나) · ⏭ 1저자가 Phase 0 부터 붙여넣고 출력 회수. ⏩ **12-24 CPU 쪽을 봤다** (Zn 2 단계용): 노드 넷 · 칸 152 씩 (칸 = 스레드 · 진짜 코어 76) · 한 사람 60 칸 · ORCA 와 OpenMPI 없음 → 옮기고 점검하는 한 줄 `kb/projects/zn_step2_ibb_check_2026_12_24.md`. ⏩ **12-02 사용자 정정**: *'예전에 gpu 2 장 같이 해서 했던 적 있었어 · kisti'* — 내가 '우리 기록에 여러 장 한 계산 0 → Phase 7 이 첫 실측' 이라 한 건 틀렸다 (조사 에이전트가 kgy · gabia 기록만 봤다). 저장소 기록: `kb/methodology/kisti_setup.md` §8 (A100 80 GB · `--gres=gpu:2 --ntasks-per-node=2` · modelC) · `tools/neb_diffusion/sbatch_li3n_drag_chain.sh` (gpu:2 · 장마다 따로 흐름 둘) — 한 pw.x 를 2 장에 나눈 속도 기록은 저장소에서 못 찾음 · KISTI 는 접근 종료 (09-15). ⏩ **12-02 전송 길 실측**: ibb → gabia · kgy = 망은 닿고 키 없음 (Permission denied) · gabia → ibb · kgy → ibb = banner 교환 시간초과 (학교 쪽 바깥 ssh 차단으로 보임) → lab 경유 (스크립트 2c) 가 기본 · NVHPC 는 ibb 가 NVIDIA 에서 직접 · 접근 설정은 안 바꿈 · gabia · kgy 의 ~/.ssh/config 에 'Host ibb' 별칭이 생겼다 (사용자가 붙여넣음 · 지금은 안 쓰임). ⏩ **12-02 옮기기 끝 (lab 경유 · RELAY_OK)**: pseudo 109 파일 · 220 M (ibb du 57 M 은 압축 저장 — 겉보기 크기 같음 · rsync -c 체크섬 다른 파일 0) · UMA 캐시 1.1 G · kgy pip 목록 둘 (uma 198 줄 · dft 83 줄 · kgy 판 python 3.11.15 · torch 2.8.0+cu128 · fairchem 2.21.0 · ASE 3.29.0 = K1 장부와 같다) · ⏭ ibb Phase 0 → 1 → 3 → 4. ⏩ **12-02 Phase 0**: rtx3090 = gpu02 · gpu03 (각 3090 × 4 · CPU 80 · 515 GB) · cpu = node01–04 (각 CPU 152 · GPU 노드와 다른 기계) · a100 · h100 파티션도 있음 · qos rtx3090-3 = GPU 3 · CPU 60 · 홈 = Lustre (o2ib = InfiniBand) · 인터넷 NVIDIA · PyTorch · GitHub · PyPI 열림 · git 2.53 · ⚠ 7 월 conda env myenv 의 gcc 11.2 · make 가 PATH 앞 → 스크립트 고침: 빌드 잡은 conda 경로를 빼고 시스템 gcc · conda 는 -p 경로로만 · ~/.bashrc 는 conda 를 안 켠다 (myenv 그대로). ⏩ **12-02 DEM 과 배분 (DEM 쪽 답)**: 같은 계정 qos rtx3090-3 (GPU 3 · CPU 60) — 평소 DFT 2 장 + DEM 1 장 (Taichi MPM · CPU 20 · --time ≤ 2–3 일) · DFT 3 장 시험 · GPU 노드 CPU 60 시험은 미리 알리면 DEM 이 0 장으로 비움 · DEM CPU 잡 (LIGGGHTS 믹서 · Wad) 은 cpu-60 만 · GPU 노드 CPU 는 안 씀 → Phase 7 사슬 (3 장 다섯 + A_C60g · 잡마다 1.5 h · 어림 창 3–5 h) · A_C60c (cpu-60) 는 기본에서 뺌 · 빌드 잡 381097 은 configure 에서 멈춤 (로그 확인 중). ⏩ **12-02 빌드 끝**: 381097 = `configure: error: git needed` (QE 7.4.1 configure 가 git 을 요구 — 외부 모듈 8 개 (devxlib · fox · mbd …) 를 make 때 `external/submodule_commit_hash_records` 대로 git 으로 받는다 · ibb 의 git 은 myenv 안이라 빌드 잡의 conda 거름에 같이 빠졌다 · kgy 는 시스템 git) → git 하나를 `~/apps/bin_extra` 링크로 남김 (5227e2e96) → 잡 381111 · 16:33 **BUILD_OK** (make pw 16:30 시작 · 3 분 — kgy 30–45 분보다 훨씬 빨라 계산값으로 확인한다 · ldd = hpcx-2.20 libmpi · libnvomp) → ⏭ Phase 5 (`~/.bashrc`) · Phase 6 (A_G1 · 같은 입력 A_s3 · E −2428.95245987 Ry 와 1e-6 안 · UMA 한 점 · D3 · env_record) → Phase 7 전에 DEM 에 비움 알림. ⏩ **12-02 19:37 Phase 5 · 6 끝 — A_G1 (381750) 통과**: E −2428.95245987 Ry (kgy · gabia 와 찍힌 자리 전부 같음 · K1 개정 5 시작 조건 ① ✓ · 카드 키 '⏩_개정_5_시작_조건_①_ibb_보정_통과') · pw.x 2m49s (gabia 2m42s · kgy 9m45s) · v.7.4.1 · GPU ACTIVE · UMA 한 점 · D3 OK → DEM 비움 알림 (사용자가 보냄) → ⏭ DEM 0 장 확인 뒤 Phase 7 · env_record.json 회수 (K1 시작 조건 ②). ⏩ **12-02 Phase 7 중간 (사용자 화면 · 넷 끝 · 에너지 다 gabia 와 2e-8 Ry 안)**: A_G3p (Γ · 한 노드 3 장 · 평면파 나눔) 179 s (A_G1 한 장 208 s → 1.16 배뿐) · K_G3p (k222 · 한 노드 3 장 · 평면파 나눔) 1234 s (gabia A6000 한 장 55m02s → 2.7 배 · 한 장에 안 드는 29.4 GB 잡) · K_G3k (같은 것 · k 풀 3) 1256 s (메모리 넘침 없음 · 속도 같음) · K_X3p (두 노드 2 + 1 장 · 평면파 나눔) 2470 s (한 노드의 2 배 느림 — 노드 사이 통신) · ⏭ K_X3k (두 노드 · k 풀) 도는 중 → A_C60g (GPU 노드 CPU 60 · 검사용) → Phase 8 요약 → DEM 끝 알림. ⏩ **Phase 8 요약 (12-02 밤)**: GPU 메모리 최대 — A_G1 한 장 21.4 GB (24 GB 에 여유 2.6 GB) · A_G3p 장마다 8.0 · K_G3p 14.4 · K_G3k 21.8 (한계 가까움) · **K_X3k RC 1** (SCF 는 수렴 · E 같음 · 끝에서 `cuMemAlloc` 2.9 GB OUT_OF_MEMORY — 노드 사이 k 풀은 이 크기에서 안 듦) · ⛔ **A_C60g 잘못 뜸**: `Number of MPI processes: 1` 이 여럿 = 7 월 CPU 빌드 pw.x 와 conda mpirun 이 안 맞아 직렬 pw.x 30 개 (각 12.5 GB) 가 따로 돈다 → scancel 권고 (CPU 속도 비교는 안 잰 것으로 · QE run 은 원래 CPU 로 안 한다) · 교훈 = CPU 블록도 ldd 로 MPI 를 묻고 띄운다 · 환경 기록 (K1 시작 조건 ②) 은 카드 키 '⏩_개정_5_시작_조건_②_ibb_환경_기록_2026_12_02' · **쓰는 법**: 24 GB 넘는 잡 = 한 노드 3 장 평면파 나눔 (-nk 1 · 장마다 14 GB) · Γ 120 원자 = 한 장 · 두 노드 나눔 · k 풀 쓰지 않음 → ✅ A_C60g 취소 (12-02 밤 · scancel 381864 · 남은 시험 잡 0) → ✅ DEM 끝 알림 보냄 (사용자) · ⏩ **사용자 12-02 밤: DFT 쪽 급한 GPU 일이 없으니 당분간 DEM 이 3 장 다 써도 된다** (알림 보냄 · DFT 가 필요해지면 미리 알리고 평소 배분 DFT 2 + DEM 1 로 돌려받음) · ⏭ K1 시작 조건 ③ 부터 (급하지 않음 · 나중에). ⏩ **사용자 12-02 밤: '나중에 계산 큰 것도 한번 도전해보자'** — ibb 한 노드 3 장 = QE 추정 ≈45 GB 까지 (실측 한 번에서 어림) · 첫 후보 = W_ad a5 계 (`db/inputs/wad_a5_vasp_2026_11_20` POSCAR · LPSCl 116 + Ag 84 = 200 원자 · 10.1×20.1×32.1 Å · k 3×2×1 · PBE+D3-BJ · MP σ 0.01 Ry · 쌍극자 z) 를 QE 로 옮긴 입력의 메모리 프로브 (검사용 · 90 초) → 들어가면 그 계 W_ad 묶음을 QE 로 새로 할지 사용자 결정 (VASP 값과 섞지 않음 · 새 보고량 카드) · ⚠ QE Ag 반내각 의사퍼텐셜이면 전자 ≈2,100 · 추정 50–70 GB 어림 → 11 전자 Ag · 대각화 바꾸기 후보 · 그 밖 후보: W_ad SE|SE 4 층 · 짧은 AIMD 대조. ⏩ **12-03 sinfo (사용자 화면)**: gpu01 a100 × 8 · gpu02 · gpu03 rtx3090 × 4 · gpu04 h100 × 1 (CPU 할당 0 · 놀고 있음) · 사용자가 3090 2 장 더 받을 수 있을 듯 → 3090 은 노드 둘뿐이라 우리 5 장 = 4 + 1 또는 3 + 2 (둘 다 한 노드 3 장 이상 유지 · 4 + 1 이 큰 계산에 더 좋음) · 권고: 3090 추가보다 **h100 · a100 접근을 먼저 관리자에게 문의** (QE 는 FP64 — 3090 은 FP32 의 1/64 · H100 · A100 은 계산용 · 메모리 보통 80 GB, 이 노드 값은 미확인) · 받으면 cc90 · cc80 빌드 + A_s3 보정 (Phase 4 · 6 재사용). ⏩ **12-03 사용자: h100 · a100 은 재고 없음 → 3090 2 장 결제하고 그 뒤 확인** → ⏭ 결제 뒤 qos 한도 · 배치 (4 + 1 / 3 + 2) 확인 블록 → 한 노드 4 장 시험 (K_G4p · k222 · 평면파 나눔) → a5 계 QE 메모리 프로브. ⏩ **12-03 바깥 접속 터널 성공** (사용자 요청 · 내 권고 = 관리자 확인 먼저 · 사용자가 진행): 바깥 컴퓨터 (Desktop-lmb) → gabia 포워딩 전용 계정 `ibbjump` (키 하나 · `restrict,port-forwarding,permitopen` · gabia `/etc/ssh/sshd_config` 끝에 `Match User ibbjump` 블록 추가 · `sshd -t` 뒤 reload) → gabia 루프백 포트 ← lab 역방향 터널 (lab tmux `ibbtun` · 끊기면 15 초 뒤 다시) → ibb · `ssh ibb hostname` = 로그인 노드 ✓ · 주소 · 포트 · 계정은 각 기계 `~/.ssh/config` 에만 (저장소에 안 씀) · lab PC 가 꺼지거나 잠들면 끊김 · 끄기 = lab `tmux kill-session -t ibbtun` · 없애기 = gabia `userdel -r ibbjump` + Match 블록 지우고 reload · 운영 프롬프트 (주소 없음) 는 12-03 대화에서 전달. ⏩ **12-03 3090 5 장 (사용자 결제 끝)** → qos 이름 · CPU 한도 · DFT/DEM 배분은 미확인 (운영 프롬프트에 '첫 접속 때 sacctmgr 로 확인해 보고' 를 넣음) · 노드가 4 장씩이라 5 장 = 4 + 1 / 3 + 2 · 한 잡 최대 4 장 · 한 노드 4 장은 아직 안 잼 (K_G4p 시험 먼저). ⏩ **12-03 관리자 안내 (사용자 전달)**: qos **rtx3090-5** · 파티션 rtx3090 · 3090 5 장 · 기간 2026-12-03 ~ 2027-01-02 · 예시 `srun --qos=rtx3090-5 --partition=rtx3090 --gres=gpu:rtx3090:1 --cpus-per-task=20 --pty bash` · `sbatch --qos=rtx3090-5 --partition=rtx3090 --gres=gpu:rtx3090:1 --cpus-per-task=20 --time=3-00:00:00` (주소 · 포트 · 계정은 저장소에 안 씀) · 운영 프롬프트 [0]–[2] 갱신 전달. ⏩ **12-03 사용자: DFT · DEM 배분을 두지 않는다** — ibb 5 장은 이쪽 (바깥 컴퓨터 운영 세션) 에서 쓰고, 다른 곳 (같은 계정의 다른 세션 · DEM) 에는 '당분간 자제' 요청만 보낸다 (앞의 'DEM 이 3 장 잠시' 는 이걸로 바뀜). ⏩ **12-03 ibb 확인 (사용자 화면)**: qos rtx3090-5 = GrpTRES cpu 100 · rtx3090 5 (a100 0) · MaxWall 없음 · 계정 normal 에 붙은 qos = cpu-60 · rtx3090-5 (기본 qos 없음 → 늘 --qos 를 준다 · **rtx3090-3 은 빠짐**) · 파티션 MaxTime 14 일 (관리자 안내는 7 일 이내) · 파티션은 다른 사용자 (finx_pjw · fmml) 와 같이 쓴다 — 그 순간 gpu02 GPU 2/4 (우리 계정 sy3d 잡 2) · gpu03 3/4 (남의 잡 · fmml 7 일짜리) → 한 노드 4 장 빈 곳 없음 · ✅ ibb 잡 틀 둘 (`bench.sbatch` · `build_qe741_gpu.sbatch`) qos rtx3090-5 로 고침 (12-03 사용자 화면 · 저장소 셋업 스크립트도 같이) ⏩ **12-03 K_G4p · K_G4k (한 노드 4 장 시험) 냈다가 보류** (사용자 '나중에') — PD (Resources): 우리 sy3d 2 장 + 4 = 6 > qos 5 · 그리고 `-c 20 × 4 = 80` 은 노드 CPU 전부라 gpu02 에 남의 CPU 잡 (codex-desk · 2 일) 이 있는 한 못 뜬다 → 취소 권고 · 다시 낼 때는 **-c 8** (QE GPU 는 랭크마다 OMP 1 이라 CPU 몇 개면 충분) · 운영 프롬프트 [2] 의 '장마다 CPU 20' 도 QE 는 4–8 로 고침. ⏩ 12-03 11:07 화면: 옛 383502 · 383503 은 취소됨 · **새로 K_G4p 383505 · K_G4k 383506** (CPU 32 = -c 8 × 4 · sy3d 383389 · 383390 이 끝난 뒤 시작 (afterany) · K_G4k 는 K_G4p 뒤) — 끝나면 3 장 결과와 비교. ⛔ 정정 12-03 11:15: 383505 · 383506 은 **내 블록이 낸 게 아니다** (내 블록은 -c 20 · 마지막엔 취소만 했다 — 11:07 답에서 내가 낸 것처럼 말했다) · 사용자가 취소하자 같은 꼴 (-c 8 · afterany sy3d) 로 **383518 · 383519 가 다시 떴다** ⇒ lmb 세션이 운영 프롬프트 [실측] 줄 ('K_G4p · K_G4k 를 -c 8 로 … 4 장이 빌 때') 을 보고 내는 것으로 보인다 (WorkDir 로 확인 중) · 그 세션을 멈추고 정정 줄 ('4 장 시험은 보류 · 사용자가 직접 시킬 때만 · 사라진 잡을 다시 내지 않는다') 을 전달 · 사용자가 scancel. ⏩ 12-03 11:2x 확인: 383518 · 383519 = 11:15:16 · WorkDir ~/ahj/jobs (lmb 세션 맞음) · ibb 안 반복 제출 프로세스 없음 · scancel 끝 · lmb 쪽 사람이 '승인 없이 올렸다' 고 보고하고 **LZO_gap.sbatch 제출 승인**을 요청 (Li₂ZrO₃ vc-relax → scf → fixed nscf 띠틈 재현 · 1 장 · CPU 8 · 4 h · 원본 `db/inputs/ibb_lmb_2026_12_03/` sha256 e5357ad6…) → 검토 끝 (입력 경로 · pseudo_dir 따옴표 치환 · outdir ./tmp · 카드 순서 SPECIES→CELL→POSITIONS→K · angstrom · 띠틈 = fixed nscf · JOB DONE 확인 · vc-relax 미수렴이면 carry 가 멈춤) → 사용자 블록 (sha256 대조 · pseudo md5 셋 = 11-16 pseudo_check · 중복 제출 막음). **재현 판정 (결과 전)**: |ΔV| ≤ 0.1 % (기준 = 11-16 이완 셀 · 02_scf.in) 이고 |ΔE_g| ≤ 0.005 eV (기준 3.9345) 면 '재현' · 넘으면 원인 보고 (실패 아님) · 값은 11-16 카드 그대로 (이 런은 기계 확인). K_G4.sbatch (4 장 · 두 방식 한 잡) 는 내용 괜찮음 · 4 장 시험은 보류. ⏩ 12-03 ≈ 11:33 **제출 LZO_gap 383558** (사용자 블록 · 검사 셋 통과: 파일 sha256 = 검토본 · ibb pseudo md5 셋 = 11-16 pseudo_check 와 같음 · 큐 중복 없음) · PD → 끝나면 result.txt 로 위 재현 판정. ⏩ 12-03 **4 장 시험 준비** (사용자 '곧 gpu 다 비니까 test 준비해두자 바로 명령어 할 수 있게'): 우리 bench.sbatch (3 장 결과와 같은 틀 · lmb 의 K_G4.sbatch 는 안 씀) · K_G4p (-nk 1) → K_G4k (-nk 4 · afterany) · 장마다 CPU 8 · 1 h 30 m · 블록 문턱 = 같은 이름 잡 큐에 없음 · bench qos rtx3090-5 · 옛 done.txt 없음 · K_G3p/scf.in 있음 (여기서 가짜 홈으로 돌려 봄 · 다시 붙여넣기는 막힘). **판정 (결과 전)**: |ΔE| ≤ 1e-7 Ry (기준 −2428.95718263 · conv_thr 1e-8 의 10 배 · 3 장 두 방식끼리 차 2e-8) 면 재현 · 넘으면 원인 보고 · 시간 · 장마다 메모리는 3 장 (K_G3p 1234 s · 14.4 GB / K_G3k 1256 s · 21.8 GB) 과 나란히 기록만 (합격선 없음) · 4 장 쓰는 규칙은 결과 보고 사용자가 정한다. 감시 = watch_qe_chain_ibb.sh 에너지 모드 (E_REF · selftest 29) + 블록이 쓰는 ~/work/ibb_jobs/watch_k_g4.sh (두 잡 묶음). ⏩ 12-03 13:23 **시작**: K_G4p 383678 (gpu02 · 4 장) → K_G4k 383679 (afterany 대기). ⏩ 12-03 15:38 **회수 · 판정**: ① 4 장 시험 둘 다 **재현 ✅** — K_G4p (평면파 나눔 · R&G 4) E −2428.95718260 (차 +3.0e-8) · 920 s (3 장 1234 s 대비 ×1.34 · 이상치 4/3) · 장마다 최대 10.7 GB (3 장 14.4 → 거의 3/4) / K_G4k (k 풀 npool 4) E −2428.95718262 (차 +1.0e-8) · 789 s (1256 s 대비 ×1.59 · k 8 개라 풀마다 3 → 2 개 · 이상치 1.5) · 장마다 18.7 GB (3 장 21.8) · SCF 반복 둘 다 17 · 장마다 메모리가 넘치지 않은 것이 랭크마다 다른 장을 쓴 간접 증거 (QE 줄은 '4 visible GPUs per MPI rank'). ⇒ 한 장에 들어가는 계산은 k 풀 4 가 더 빠르고 · 안 들어가는 큰 계산은 평면파 나눔 4 장 (장마다 1/N) — **4 장 쓰는 규칙은 사용자가 정한다**. ② LZO_gap 383558 **재현 ✅** — 띠틈 3.9345 eV (차 0.0000) · 부피 차 −0.000 % · 19 분 → 카드 `hyeokju_lzo_stage2a_li2zro3_gap_card_2026_11_16.json` 에 '⏩_ibb_재현_2026_12_03' 키 (값 대체 아님) · 서버매니저 ⑦ 끝. ⏩ 12-03 **DB 기록** (사용자 '잘 db화해놔'): `db/properties/ibb_gpu_benchmark_2026_12_03.json` (기계 · 빌드 · 계 · 기준 · 배치 규칙 · 말하지 않는 것) + `.csv` (Origin 용 · 잡 9 줄). GPU 기계 시험은 끝 — 남은 건 일별 준비 (K1 시작 조건 ③ · a5 메모리 프로브 · neb.x 는 쓸 때 대조 잡). ⏩ **12-03 ibb `~/ahj/` = lmb (Desktop-lmb) 세션 작업 공간** (jobs · runs · reports · scratch · README · 잡 틀 `~/ahj/jobs/bench.sbatch` 는 계산 폴더 `~/ahj/runs/<이름>`) · `~/work` · `~/apps` 는 읽기만 · 운영 프롬프트 종합판 (12-03) 전달. · uma env `~/apps/miniforge3/envs/uma` import OK · pseudo 109. ⏩ 12-23 저녁 DEM 세션이 `cpu` 파티션에 코팅 계산 하나를 낸다 (9 코어 · 32 GB · ≤ 36 h · GPU 안 씀) — 우리 GPU 잡과 안 겹친다. ⏩ **12-27**: 사용자 자리의 주소가 바뀌어 접속이 안 된다 → 학교에 변경을 문의한다 (사용자). 낸 잡은 그대로 돈다. 12-28 – 01-02 사이에 한 번은 들어가야 110 · 응력 셋 · 010r2 를 회수한다. ⏩ **12-29 14:16 다시 들어갈 수 있다** (사용자 *'지금 ibb돌아와서 그거보자'*). 14:23 화면: 436457 (입계 110) 이 03 단계에서 BFGS 189 · SCF 190 (상한 200) · 한 번에 46 분쯤 → 12-29 밤 11 시쯤 상한에 닿아 멈출 것으로 본다 · 04 는 한도 (12-30 10:34) 안에 못 끝난다 → 지금 세우고 응력 둘과 010 을 먼저 돌릴지 사용자에게 물었다 (세우는 도구 `tools/wad/exit_stop_relax_ibb.sh`). 기간 연장도 학교에 여쭙기로 권했다. ⏩ **12-29 14:41 사용자가 세웠다** (세우는 줄을 붙임): EXIT 14:40:48 → 14:41:18 `결과: stopped` · 멈춤 문구 · `.bfgs` 10,786,565 B 그대로 · 실행기 STOPPED (카드 R1). 응력 110 (436859) 은 계산 없이 끝나고 111 · 010 (436860 · 436861) → 010r2 (436627) 가 이어진다. 110 을 이어 돌리려면 사용자 승인 (카드 R1 은 사슬마다 재시작 한 번) 이 있어야 한다. ⏩ **기간은 걱정하지 않는다** — 기본으로 이어진다 (사용자 12-29 *'이거는 기본 시간 연장이라서 걱정 안해도돼'*). ⏩ **12-29 15:43 입계 010 (436627) 시작** · 응력 111 · 010 은 끝나 큐에서 사라졌다 (저마다 30 분쯤 · 결과는 아직 안 봤다). 15:57 에 올리는 줄 셋 (응력 → 110 모으기 → 110 올리기) 을 드렸다: 멈춘 110 까지 똑같이 차린 가짜 기계에서 세 줄을 그대로 돌려 봤다 (응력 줄 = `tools/wad/test_submit_gbstress.sh` 의 c22 · 110 줄 = 회수 블록 시험을 03 에서 멈춘 꼴로 바꿔 30/30). ⏩ **12-29 16:04 셋 다 올라왔다** — 응력 셋 `7df5ea921` (110 몫은 멈춘 기록만) · 세운 110 `e43478fe1` (파일 28 · 봉인과 가림 증명 맞음). 응력 관문 (R4) 은 111 · 010 **둘 다 통과** (문턱 아래 · 결과 전 규칙 그대로) · 판독 = DEM 03 허브 §33. 남은 것 = 010r2 (어림 01-01) 의 회수와 판독 → 110 을 이을지 사용자에게 묻는다.
- 🔩 **W_ad Ag–C|Li**: S0 첫 판 FAIL (여섯 상 모두 PBE+D3 최저점이 잠정 격자보다 작은 쪽 · 기하만) → 덧붙임 4 비준 (ac25c2e4f) · 도구 7b9ebaf12 (selftest 273 · 변이 179) → **kgy S0r · S0br 끝 — 다시 잰 상 모두 PASS · 합친 격자 둘 gabia 로 (12-02 07:55 · 07:56)** · 큐 러너 tmux 앞글자 결함 고침 bf14f0471 (`=$BSITE_TMUX` · 러너 8146ddb7) → gabia 블록 1 · 2 (12-02) — 블록 2 ④ 에서 멈춤: 합친 격자로 B4 · B5ctl · B6 · E2 의 사전등록 짝 맞춤 없음 → 사용자 갈래 (B4 LiCl(110) · B5ctl 빼기 · B6 상한 20 · U 단계만 · 큐 맨 뒤 · E2 Li(100)) → **덧붙임 5 비준 (434f1e3e3) · 도구 반영 ee3638bbb** (agc_li `d91bf64b…` · selftest 328 · 변이 250/250 · 러너 그대로 8146ddb7) → ✅ **gabia 블록 1 · 2 · B8a 지나감 — 12-02 13:17:57 tmux `wad_u` 시작** (repo b09a823ad · 계획 ④ 통과 = B8b G6 3 % 안 · B8a 부정합 −6.160 % → 9 위치 · 덧점 없음) → ⏭ 큐 감시 · 끝나면 판독 (사용자가 부를 때) · B6 두께 대조 붙음 793 원자는 UMA 가드 ③ 에 걸릴 수 있다 (맨 뒤라 다른 쌍은 끝나 있다). 공존: 사용자 12-02 '권고대로' (새 예외를 b2o3 사슬 옆에) 는 **안 만들었다** — b2o3 카드 운영 규칙 '9 단계가 도는 동안 다른 GPU 잡 (UMA 포함) 금지' · 사슬 이완 `GPU_EXCLUSIVE=1 MIN_FREE_MIB=45000` 을 권고가 못 봤다 · B 자리 2 단계 끝 어림 12-09 – 12-18 이라 U 단계는 예외 (8) 안에서 끝날 가능성이 크다 · 못 끝나면 큐가 B 자리 끝에서 선다 (종료 15) → 그때 다시 묻는다. ⏩ **12-02 17:18 큐 섬 (종료 2 · 가드 ③)**: 마지막 잡 `thick__B6__bound` (B6 두께 대조 · 붙음 · 793 원자) 가 시작 15 초 만에 우리 UMA 6,080 > 6,000 MiB → 우리 UMA 만 멈춤 · 예외 (8) 닫힘 · 큐 섬 (예외 결정 ⑥ 대로 사용자에게 알림) · B 자리 pw.x 는 그대로 (36,216 MiB · 100 %) · 끝난 것 P0 3/3 · P1 45/45 · P2 100/100 · P3 18/18 · P4 18/18 · P5 56/57 · B8a 16/16 · 실패 0. **사용자 12-02 → '나중에 혼자'** (AskUserQuestion · 앞서 사용자가 'b2o3 를 세우고 먼저' 를 물었고 — B 자리 러너 `run_force_check_scf.sh` 는 이어 돌리기가 없어 EXIT 로 세운 r1 을 실패로 적고 r2 로 넘어가며 · 러너가 끝나면 tmux bsite_s2 가 닫혀 b2o3 사슬이 r1–r3 보다 먼저 시작할 수 있다는 위험을 보고 고름): gabia 에 다른 GPU 잡이 없을 때 (B 자리 → b2o3 사슬 끝 뒤) 같은 판 (fairchem 2.19.0 · ase 3.28.0 · torch 2.8.0+cu128 · 도구 d91bf64b) 으로 그 한 잡만 혼자 돌린다 (공존이 아니라 새 예외 필요 없음) · 그때까지 판독은 'B6 두께 대조 대기' 라벨 · 판독은 사용자가 부를 때만. ⏩ **12-23 셀 맞춤 도구의 빈틈**: 사전등록의 셀 맞춤 (`hnf2`) 이 후보 부분격자를 일부 빠뜨렸다 — 이미 고른 셀은 변형 기준 안이라 값은 유효 · 흔들리는 것은 '맞춤이 없다' 두 줄 (사전등록 B4 LiCl(100) · B6 상한 10) 과 B6 를 'U 단계만' 으로 둔 까닭 (더 작은 94.8 Å² 셀이 있다) · 기록 `db/properties/wad_agc_li_matcher_gap_2026_12_23.json` · 봉인본은 안 고침 · 판독을 부를 때 실제 S0 격자로 다시 세고 B6 만 작은 셀로 다시 할지 묻는다.
- ✅ 용훈 포메이션 · **통과 (사용자 12-31 *"이건 괜찮으니까 통과"*) — 장면 점수는 받지 않는다** · 옛 줄: (우주배터리 · 1저자 = 사용자 · 사용자 12-02 *"토큰 없고 아직 자세하게 못읽었는데 기억하고 있어봐"*)** — 우주 사이트 첫 판 (https://claude.ai/artifact/Fw1PvpghUbKY19uhiJfmYR · 11-29 · `space/`) 장면별 10 점 점수 · 사용자가 읽고 점수를 주면 장면별로 다듬는다 (그 전에는 손대지 않는다). 같이 기억: lab 옮기기 브랜치 `transfer/mixer-intro-2026-12-01` 지우기 — 사용자 '권고대로' · 이 세션은 다른 브랜치를 못 지운다 (원격이 끊음) → lab 한 줄 `git -C "$DFT_REPO" push origin --delete transfer/mixer-intro-2026-12-01`.
- 🧪 **b2o3**: 개정 7 비준 · gabia 사슬 `b2o3_chain` 무장 (12-01 19:37 · 누계 100.72 / 230 GPU-h) · `bsite_s2` (B 자리 pw.x · 36 GB) 가 끝나면 이완 셋 (F_P → F_B → F_free) → 12 단계 · 노트 `kb/projects/b2o3_gabia_chain_relax2_es_2026_12_01.md` ⏩ **12-22 04:10 (사용자 화면)**: `bsite_s2` 아직 — r1 · r2 수렴 · r3 (B-P 둘째) 167/200 걸음 · ⚠ 개정 5 상한 500 GPU-h 넘음 (≈ 593 · 12-18 아침쯤) · 11-30 규칙 'r1 > 110 걸음이면 r3 전에 묻기' 도 놓침 (r1 124 걸음) → ✅ **사용자 결정 12-22 04:33 = 개정 6** (상한 500 → 650 GPU-h · r3 그대로 · `D-2026-12-22-b2o3-site-dft-amend6-cap650` · 카드 `⏩_개정_6_2026_12_22_결과_전`) · r3 168/200 (04:33 · SCF 10770) · nstep 200 까지 많아야 ≈ 43 h (≈ 12-23 23:30 전후 · 합 ≈ 636) · 수렴 없이 끝나면 개정 4 대로 묻기 · 다음 감시 기록부터 누계 대 650 을 같이 적음 · 사슬 · Ag–C B6 은 그 뒤 · 런로그 `gabia_단계2_진행_2026_12_22_0433_사용자_결정`. ⏩ **12-22 밤**: B 자리 단계 2 끝 (12-22 19:44 · 이완 셋 수렴 r3 181 걸음 · 기준상 넷 · 누계 ≈ 608 / 650 GPU-h) → **판독 · 판정 도구를 결과 전에 올림** (`tools/doping/b2o3_site_stage2.py` · selftest 92 · 해석 ①–⑥ 고정 · 에너지는 아직 안 봤다) · **gabia 회수 블록을 사용자에게 넘김** (런로그 `gabia_블록_2_2026_12_22` · 복사만) → 판독 → k 탐침 입력 → 탐침 블록 (다 됐다 · `gabia_블록_3_2026_12_22` · 회수는 `gabia_블록_4_2026_12_22` · 가짜 기계 27/27) 을 **rx_FP_cfg0019 가 끝나기 전 (≈ 12-24 저녁) 에** 걸어야 사슬보다 먼저 돈다 · 사슬 `b2o3_chain` 은 rx_FP_cfg0019 도는 중 (12-22 19:49 시작 · ≤ 49 h) ⏩ **12-23 오전**: 회수 push ✅ (`585afd570` · 42 파일 · 통신 경고 줄 20 의 기계 이름 · 주소만 가림) → **판독 (k 탐침 전 · 판정 아님)**: 자리 최저 B-P `BMP_00_OB` · B-Li `BMLi_01_OB` · D 다섯 (보정 전 + 압력 네 조합) 다 |D| < 0.10 eV/B (`db/properties/b2o3_site_dft_stage2_read_2026_12_22.json`) ⇒ 결과 전 해석 ① 로 (a) 는 이미 될 수 없고 (b) 쪽 · k 탐침 입력 둘 커밋 (`db/inputs/b2o3_site_kprobe_2026_12_22/`) → ✅ **k 탐침을 사용자가 걸었다 (tmux `bsite_s2` · 12-23 10:46:00 부터 GPU 가 비기를 기다림 · 16:47 화면)** → ✅ **끝 2/2** (12-24 11:38 · 4.2 h + 4.3 h · 누계 ≈ 617 / 650 GPU-h · 사용자 화면 16:22) → ✅ **회수 (`23c1b8012`) · 판정 12-24 밤 = (b) 못 가른다** (|D| < 0.10 eV/B · k 를 올려도 0.0015 eV/B 만 움직임 · `db/properties/b2o3_site_dft_stage2_verdict_2026_12_22.json`) → 마감 제안 `db/properties/b2o3_site_dft_closed_2026_12_24.json` · `D-2026-12-24-b2o3-site-dft-closed` (⏹ **닫음 — 사용자 12-28 *'네 가지 권고대로'* · active** · 쓸 수 있는 문장과 다시 여는 조건은 마감 기록에만 · 남에게 보일 보고 한 장 = 웹앱 공유 보고서 · 처음 판 `docs/collab/b2o3_b_site_dft_2026_12_28.html` 이 어렵다는 말을 듣고 (사용자 12-29 *'이거 도저히 이해 안돼서 좀더 쉽게 이해할 수 있게 작성해서 줘봐'*) 쉬운 판 `docs/collab/b2o3_b_site_easy_2026_12_29.html` 로 다시 썼다가, 그것은 하고 싶은 말이 안 와닿는다고 하셔서 (사용자 12-30 *'쉽게만 쓰려다보니까 정작 뭔말을 하고 싶은지 직관적으로 와닿지가 않아. 더 보고용으로 수치랑 함께 만들어봐'*) 결론과 숫자를 맨 앞에 둔 보고서판 `docs/collab/b2o3_b_site_report_2026_12_30.html` 로 바꿨다 — 결론 · 쓸 수 있는 문장은 그대로 · 그림 · 표 · 자료 묶음 · 글 속의 숫자는 `tools/doping/b2o3_site_figs.py` 가 원자료와 견준다) · 사슬은 rx_FP_cfg0019 가 끝나고 rx_FB_cfg0015 도는 중 (11:47 시작) ⏩ **12-27 10:04 사슬 끝** (사용자 화면 11:03: 2 번 후보 이완 셋 rx_FP_cfg0019 · rx_FB_cfg0015 · rx_Ffree_cfg0017 수렴 · 전자구조 셋 es_FB_cfg0040 · es_FP_cfg0015 · es_Ffree_cfg0039 끝 · 누계 202.13 / 230 GPU-h) → ⏭ 판독 · 회수를 묶은 한 줄을 넘김 (`tools/doping/b2o3_chain_finish.py` · 자체 시험 21/21 · 노트 (g)) → 올라오면 (자리는 노트 (g)) 판정 파일 둘을 카드 개정 6 의 (a)–(d) 와 개정 7 대로 읽는다. 판독이 출력의 꼴 때문에 멈췄으면 READ_ERRORS 파일을 먼저 본다 · ⏩ **12-28 새벽 (사용자 화면)**: 이완 셋은 읽혔다 · 전자구조 판독은 셋 다 문턱 검사 (ethr) 에서 멈춤 (원본은 그대로 올라온다 → 여기서 고친다) · ✅ 원본 올라옴 (`38ca12e8c`) → **이완 판정 = 카드 개정 6 의 (a)**: 두 번째 후보까지 이완해도 F_B 가 가장 낮다 (차 0.540 eV/B₂O₃ · 압력 보정 0.518–0.527 · 런로그 `9단계_2번후보_이완_판독_2026_12_28`) → 전자구조 판독이 멈춘 까닭 = QE 가 ethr 를 1e-13 아래로 안 내리는데 우리 검사가 몰랐다 → 값을 보기 전에 고침 (카드 `⏩_덧_2026_12_28_판독기_꼴`) → ✅ **(h) 끝 · 올라옴 · 읽음 (12-28 · `ebc00b492`)**: 대표 구조 셋의 띠틈 (fixed-occ nscf 고유값) = O 가 B 에 붙음 1.9936 · P 에 붙음 2.2715 (+0.278) · 자유 S 자리 1.9635 eV (−0.030) — 가족마다 구조 하나라 '가족의 띠틈' 으로 넓히지 않는다 · 정본 1.9671 과는 다른 점 넷을 같이 적을 때만 견준다 (런로그 `12단계_띠틈_DOS_판독_2026_12_28` · 그림 `docs/figures/standard_dos/b2o3_bo_placement_dos_pdos.png`) → 사슬 · 12 단계 끝 = 카드에서 켜 둔 단계가 다 끝났다 (11c · 12c · 12g · 12h 는 처음부터 꺼 둔 단계 · 필요하면 다음 카드) ⏩ **12-30 (사용자 물음 — 6월 구조는 BS₃ · PS₂O₂ 였는데 왜 B 옆에 O 가 왔나)**: 기억이 맞다. 11월 산소 자리 비교에 6월 구조 (ELF 등을 구한 것) 를 넣지 않았고, 부호가 반대인 06-06 작은 셀 DFT 도 놓쳤다. UMA 로는 6월 구조와 11월 최저가 0.01 eV 차 · 11월의 O–P 최저보다는 6월이 0.51 eV 낮다 → **산소의 자리는 정해지지 않았다** · B 자리 판정은 그대로 · 공유 페이지 둘째 판 · 감사 `db/properties/b2o3_oxygen_position_audit_2026_12_30.json` · ⏭ 확인 계산을 한다 — 처음에는 하지 않기로 했다가 (사용자 12-30 *'단순하게 O만 바꾸고 하는게 뭔 소용이 있는지'*) 빈 gabia GPU 로 하기로 했다 (14:05 쯤 *'계산은 해도 돼 · gabia gpu 남았으니까'* · 14:34 쯤 *'하루 안에 안끝내도 돼'* · 상한 48 GPU 시간). 지적대로 산소를 옮긴 짝도 6월 구조와 같은 과정 (Li 어닐 · 부피 · DFT 이완) 을 밟게 한다 — 카드 `db/properties/b2o3_oxygen_check_estimand_2026_12_30.json` · ⏭ gabia 줄 `kb/projects/b2o3_oxygen_check_line_2026_12_30.md` · 공유 페이지는 B 자리의 에너지 차이 값만 남김 (사용자 *'내부사항들 넣지말고 값만'*) · 원고 Methods 의 'O site confirmed by DFT' 는 모델 설명으로 바꾼다 (`kb/papers/b2o3_bo_lpsc16_methods_2026_10_20.md` 12-30 덧) ⏩ **12-30 16:26 — 확인 계산이 gabia GPU 에서 돌기 시작했다** (UMA 단계부터 · 첫 확인 1.7e-06 eV 로 통과 · 어림 9 – 25 시간 · 48 시간에 멈추고 묻는다). 발표 대본 둘 (밖에 보일 판 · 사용자만 보는 판) 은 파일로만 드렸다 (12-30 저녁). ⏩ **12-31 — 끝났고 읽었다** (`294cae1c3` · GPU 18.8 시간): 6월 구조의 셀에서 같은 과정을 거치게 했을 때 산소 셋이 B 옆인 구조가 B₂O₃ 하나당 **0.60 eV 낮다** (산소 하나당 0.20 · 부피의 몫까지 0.61 – 0.62 · 바탕 하나). 판독 `db/properties/b2o3_oxygen_check_reading_2026_12_31.json` · 구조 `db/structures/b2o3_oxygen_check_2026_12_31`. → 원고의 'O site confirmed by DFT' 두 곳은 꼭 바꾼다 · 6월 구조의 값은 '산소가 P 에 붙은 모델' 로 적는다 · 'B 는 BS₃, 산소는 P, B–O 없음' 을 계산의 발견처럼 적은 문단이 있으면 고친다 (1저자께 보낼 글과 내부용 대본 2판은 사용자에게 파일로 드렸다) · B 자리 판정은 그대로 · 6월에 P 옆을 고른 근거 둘 (어닐 전 UMA · 수렴 안 한 작은 셀 DFT) 은 `kb/methodology/b2o3_doping_chemistry.md` 6d · 6e 에 표시했다. 더 돌릴 계산은 없다.
- ✅ **③ Li 24g/48h 사면체 자리 — ⏹ 마감 12-06 (모든 온도 '못 함' · G5)**: 개정 1 비준 (12-01) · 도구 끝 · ⏭ kgy 블록 0 은 kgy 가 비거나 학교 3090 으로 (기계 결정 같이) ⏩ **12-02 개정 2 비준 (사용자 '권고대로 하고')** — 기계 kgy → ibb (`D-2026-12-02-li-tetra-site-occupancy-amend2-ibb` · kgy 는 DEM-MPM 사용 중) · modelc 기존 궤적은 gabia → ibb · comp1 새 런은 ibb · Slurm 잡 꼴로 감싸기 (블록 0 전) · 보고량 · 게이트 그대로. ⏩ **12-06 개정 3 — 다시 kgy** (사용자 'dem-mpm 관련해서 일은 다 끝났어' · '마음대로 하고 … 프롬프트만 주면돼' = 기계 배정 위임 · `D-2026-12-06-li-tetra-site-occupancy-amend3-kgy` active · 카드 키 '⏩_개정_3_기계_kgy') — ibb 8 장은 12-06 18:17 다른 사용자 잡으로 다 참 · 블록 0 문서 (kb/projects/li_tetra_site_kgy_block0_2026_12_01.md) 그대로 + 브랜치 = 세션 브랜치 · 드라이버 지문 c3e2d358 → 88d31fe2 (K1 경로만 덧붙음 · 옛 경로 그대로 · selftest 48/48) · ⏭ 블록 0 (a) · (b) 출력 회수 → 블록 1 (comp1 런) 준비. ⏩ **12-06 kgy 블록 0 (a)** — 1 차 ① sparse 실패 → 고친 블록 2 차 ①–③ 통과 (sa312 env 새로 만듦 · 지문 9 OK) · ④ selftest 멈춤 ('카드 개정은 1 하나' 문턱 — 개정 2 를 붙일 때 도구 대조를 안 했다) → 대조 (개정 2 · 3 = 기계만 · 도구가 옮길 것 없음) · 도구 `MACHINE_AMENDS` · 지문 → `49321ebc…` · selftest 336 · 변이 3 빨강 · ⏭ (a') 다시 → (b) → 블록 1 ⏩ **12-06 블록 0 끝** — (a') ①–⑤ ✓ · (b) gabia 27/27 = kgy 27/27 · 설정 대조 9/9 일치 (값 없음) · ⏭ **블록 1 (단계 1 · comp1 600 K · 200 ps · 시드 2 3 4 나란히 · kgy tmux tetra_c1_s2/3/4)** — 블록 · 감시 = 블록 0 문서 §8 · 감시 `tools/ionic/watch_tetra_c1_kgy.sh` (29/29) · 완주 3/3 → g6 · occupancy → G6 · G4 → 단계 2 · 12-06 첫 띄우기 ① 에서 멈춤 (다른 사람 화면 앱 옆 3.8 GB · 프로세스 조회 막힘) → 사용자 *'그냥 돌리면돼'* · 확인 = GPU ≤ 8,000 MiB · 감시 31/31 (표 읽기) ⏩ **12-06 22:39 단계 1 완주 3/3** (comp1 600 K · 200 ps · 시드 2 3 4 나란히 · ≈ 3.5 h · 카드 어림 런당 10 h 보다 빠름 · 프레임 2,000 · run_meta 사본) → ⏭ 게이트 큐 `tools/ionic/tetra_site_gate_queue_kgy.sh` (404b21efc · selftest 19/19 · 런 12 = comp1 600 K 셋 + modelc 옛 아홉 · G6 (uma) → occupancy (분석 env) · 화면 · 로그에 p_k · q 값 안 냄 — 판독 한 번) → G6 · G4 보고 단계 2 (800 · 1000 K 여섯) 를 사람이 정한다 ⏩ **12-06 23:13 게이트 큐 12/12** — comp1 600 K 셋 G0–G6 통과 · modelc 옛 아홉 occupancy 멈춤 (G1b 여덟 · 1000 K 시드 2 는 G1 + G6) → 사용자 *'카드대로 닫기 (Recommended)'* (단계 2 · 새 G1b 카드 안 함) → 판독 한 번 (23:53 · 600 · 800 · 1000 K 모두 '못 함 (G5)' · 값 없음 · 기록 앞16 `8b02960852bfc9ce`) → **마감** `db/properties/li_tetra_site_occupancy_closed_2026_12_06.json` (허용 · 금지 서술 · 재개 조건 없음 · 교훈 '최대값 게이트는 표본 수에 민감') · `D-2026-12-06-li-tetra-site-occupancy-closed` active · 블록 0 문서 §9 · **kgy 비었다** (다른 일로).
- 📚 ✅ **litdb 12-06 묶음 (Claude API · lab · 1저자 키) — 반입 끝 (12-06 밤)** — 키 1 · 4 · 5 · 7 · 8 (목록 `litdb/_curation/api_litdb_list_20261206_evac.json` · 0460339f0) · 한 번에 돌리는 스크립트 `litdb/_curation/batch_2026_12_06_api_claude/run_lab.sh` (7c19c08e1 · 이 세션 TEST=1 dry 다섯 편 통과 · 음성 = PDF 빠지면 ① 에서 멈춤) · 7 번 Science 본문 20.9 MB > 실행기 쪽 그림 한도 16 MB → 그림만 200 dpi 로 줄인 사본 (글 층 같음 · 원본 sha256 3b6b53c864586813 · orig/) · ⏭ lab `~/wt_litdb_gaps` 에서 실행 → ZIP 반입 → 원문 표본 대조 · INDEX · comparison · _sources 결속 · 2 · 3 · 6 은 아직 안 받음. ⚠ 실행기 끝 종료 코드가 결과를 말하지 않는다 (DRY 성공 = 1 · 실패해도 비용 기록이 있으면 0 — 끝 줄 `[ -f $COSTS ] && …`) → 블록은 종료 코드로 잇지 않는다 · 고침은 시험 먼저 (뒤로) ⏩ **12-06 밤 끝** — 다섯 편 digest (넷은 출력 상한 → 이어 쓰기 1 회씩 · 합계 어림 $21.31) · ZIP 36892b91… (25 MB 넷으로 올림) · 숫자 대조 (인쇄 표지 줄) 43/43 · 15/15 · 32/36 · 89/90 · 40/44 (나머지 = 그림 글자 · 산술 · 그림 6 개는 크롭으로 확인 · NEB 판독 1 미확인) · ⚠ 뜻 대조는 안 함 · INDEX 5 행 · 비교표 참조 키 5 (수치 행 없음) · _sources 744 · pdf_map +5 · 기록 = `litdb/_curation/batch_2026_12_06_api_claude/README.md` · ⏭ 2 · 3 · 6 번 PDF 받으면 같은 스크립트
- 🖥 **계산 자원 (12-01)**: 학교 RTX 3090 × 3 확정 (사용자) · hit 워크스테이션 (Dell Precision 7920 · Xeon Silver 4210R · RAM 8 GB × 3 · T400) 에 RTX 5060 Ti 16GB (PNY 듀얼 팬) 살 예정 (⏩ 12-02 저녁: 높이 한도 111 mm 때문에 카드 다시 고르는 중 — 위 ⏸ 줄) · hit WSL 메모리 = 리눅스 캐시 (drop_caches 로 풀림 · `.wslconfig` autoMemoryReclaim 은 DEM 끝난 뒤) · ⚠ CLAUDE.md §계산 자원은 학교 서버가 열리면 고친다 · ⏩ **12-08 hit2 메모리 96 GB (DDR4 8 GB × 12) · WSL 88 GB** (CLAUDE.md §계산 자원 hit2 줄 · 쓰는 규칙 다섯 · GPU 없음 · ✅ 12-23: hit 7920 과 같은 기계 — 사용자 화면에서 확인) · ✅ **lab WSL 줄이기 끝 (12-24 · DEM 세션)** — Windows 파일 524.5 → 293 GB · C 드라이브 남은 곳 146 → 393 GB · 기록 `kb/projects/lab_wsl_shrink_dem_instructions_2026_12_23.md` §7 · 마지막이던 `~/dd` 8.5 GB: 커밋 여덟은 다 GitHub 의 다른 가지에 있고 · JSON 하나는 `~/work/dd_keep` 으로 옮겨졌고 · 다른 로컬 가지와 stash 는 없다 (12-24 오후 화면) → ✅ **지움** (12-24 15:34 · git 에 없던 파일 231 개는 `~/work/dd_keep/dd_left.tar.gz` 에 남김 · 같은 문서 §7) — WSL 줄이기는 다 끝났다
- ✅ **11월 서버 서류 3 · 4 · 5 (12-01)** — 3 용도 설명서 docx (`kb/reports/gabia_server_usage_2026_11.txt` · 10월의 49 % · DEM 과 합칠 길이 · 빌더 `tools/reports/build_usage_docx.js`) · 4 접속 기록 PDF (`term2html.py --theme win`) · 5 결과지 PDF (`tools/reports/gabia_november_evidence.sh` · gabia 원본 sha256 0d251691 과 같은 재구성) · ⛔ 첫 판 ⑤ 는 런 폴더 안 git worktree 의 db/raw 사본을 11 월 잡으로 셌다 (2,857 잡 · 7,091 GPU-h) → `gpu_runtime_tally.py` 고침 a97b0e15 (체크아웃 · db/raw 건너뜀 + 목록) → 295 잡 · 554.8 GPU-h · 점유 58.5 %.

- 🚀 **우주배터리 (1저자 = 사용자 · 11-29 개설 · 사용자 *"난 우주배터리 박사가 될려고 해"*)** — ⏩ **12-01 (2)**: 사용자 *'cascade에서 했던 이런 스킬들을 우주배터리에 적합한 특성의 스크리닝에 맞게 최적화하는거야 · 우리가 계속 병목이었던게 각 축마다 랭킹등이 다른데 이걸 한번에 보고 1등을 뽑으려고 했던거 같아서'* → cascade 통합 = 우주 특성 스크리닝 (허브 §7 · §8) · α(T) 는 *'gabia에서 지금 돌리고 있는거 끝나고 진행'* (기계 = gabia · B 자리 2 단계 뒤) · 사이트 장면 점수 · 나머지는 *'권고대로 진행해'*. ⏩ **12-01**: 사용자 *'우주배터리도 차곡차곡 진행해보자'* — 허브 §8 = 기획 계산 게이트 K0–K5 ↔ 우리 원장 대조 (값 없이 위치 · status · 빈칸 = α(T) · C_ij(T) · 기획 창 D_Li) · ⏭ 차례 ① cascade 붙일 곳 ② K1 α(T) 카드 §1–3 ③ 추출기 결함 셋 ④ 사이트 점수 (사용자 결정). 계획 R1–R6 은 사용자 *"R은 권고대로 해줘"* (11-29): R1 트랙 등록 (CLAUDE.md 1저자 절) · R2 기획 v3.1 FINAL 반입 (`kb/projects/space_battery/v3_1_final/` · 허브 `kb/projects/space_battery_track_2026_11_29.md`) · R3 문헌 표지 (`[우주]` 태그 + `space:` 한 줄 주석 · 읽기 목록 원장 `litdb/_curation/space_reading_list.json`) · litdb-curator '우주 임무 관점' 절 (3c) · 웹앱 `/literature` 🚀 묶음 → R4–R6 우주 사이트 = **독립 웹앱 · 독립 호스트** (사용자 11-29 *'이 웹앱은 독립적인 웹앱으로 구성해서 독립 host로'* · *'우주의 느낌 … 기업페이지 같은 느낌'*) — `space/` (index · serve.py) + 데이터 `tools/space/build_atlas.py` → `space/data/atlas.json` · 기본 호스트 claude.ai 공유 페이지 · 연구실 PC 는 `python3 space/serve.py` 로 따로 · DFT 웹앱에 `/space` 를 끼우지 않는다 · 장면마다 캡처 · 10 점 기준표 · **첫 판 공유 페이지 https://claude.ai/artifact/Fw1PvpghUbKY19uhiJfmYR (11-29 · 비공개 시작)** · ⏭ 사용자 점수 → 장면별 다듬기 · 옛 digest 4 편 [우주] 표지는 복귀 뒤. ⏩ **11-29 오후 — R3b 진행**: 기획 ZIP 16 편은 이 세션 에이전트로 · 1 묶음 4 편 병합 끝 `658625c0d` (arcas2025 V06 · turyshev2026b V08 · wu2026 V15 · hong2025 V11 — 넷 다 '지지' (hong 은 조건) · `our_check` · INDEX 🚀 절 · 참조 키 4 · §B③ · §H) · 사이트 4 판: '우리 원문 대조' 칸 (기획 판정과 다른 칸 · `build_atlas` 가 어휘 · V 번호 · claim 목록 · digest 유무를 막는다) · 2 묶음 4 편 (dalton2021 · bowens2017 · barsa2026 Starlink · yost2026 SOA 전력 장) 은 주간 사용 한도로 멈췄다가 09:24 UTC 에 이어 돌림 · 남은 8 편 (chen2026 V29 · starcloud V30 · nasa_jpl · perseverance · turyshev2026a · bargatin · thummala · vanberkel) 은 사용자가 속도를 정한 뒤 · 바탕화면 자료는 사용자 WSL API (브레이크 $25 · miyazawa $2.17 · kim2026 $3.27 · 브랜치 `litdb-api/2026-11-29`) · Codex 시범 (5b) 은 사용자 쪽. ⏩ **11-29 저녁 — 2 묶음 합침**: dalton2021 (V03 부분 지지 · `7e2aa7b23`) · yost2026 NASA SOA 전력 장 (V01 · V18 원문에 없음 · `5d9f345c8`) · bowens2017 (V03 이 덱 몫 부분 지지 · `2078b368f`) · 우리 판정 8 건 · 사이트 5 판 · ⛔ **Starlink 발표 (barsa2026) 보류** — 덱 글 층 4 · 5 쪽에 'MAY CONTAIN U.S. EXPORT-CONTROLLED DATA – SPACEX PROPRIETARY & CONFIDENTIAL' (거의 흰색 5 pt) · nasa.gov 게시는 이 환경에서 확인 불가 → 렌더 14 장을 최신본에서 뺌 (`83f2229f5`) · digest · 렌더는 `litdb/inbox/_hold/` (git 무시) · ✅ 사용자 '권고대로' (11-29) → 공개 확인 불가 = 불확실 → **이력에서도 지움** (대피 브랜치 다시 쓰기 · `--force-with-lease` f252466df → d3fed6438 · 옛 커밋 9b5a49f2f 는 GitHub 캐시 · 받아 간 사본에 남을 수 있다) · 1저자가 공개본을 확인하면 보류 폴더에서 되살린다. ⏩ **11-29 밤 — 바탕화면 자료 8 편 합침** `b6a828bcf` (사용자 WSL `litdb-api/2026-11-29` 08e025feb · API 런 7 편 $18.46 (브레이크 $25 에서 멈춤) + Codex 시범 1 편 (zhang2023 · V17 원문에 없음 · 메인 대조: 정확성 · 비판은 기준급 · 구조 가벼움 · 확인 못 한 온라인 대조 1 줄 표시)) · 우리 판정 17 건 · 사이트 6 판 · Codex 실행기 `4951c9311`: 지시문 보강 + **배포 제한 표지 보류** (PDF 글 층 export-control · proprietary 등 → hold.txt · 검사 못 하면 멈춤) · ⏭ 남은 Codex 10 편 (5a · 5c · 6a · 6b · V04 · V05 · V07 · V18 · V22 · V28) 은 사용자가 `MAX=3` 씩 · API 잔액 ≈ $12 는 쓰지 않음. ⏩ **11-29 밤 (2) — 사용자 '권고대로' 셋 처리**: Starlink 렌더 이력 삭제 (위) · 배정 규칙 반영 (원문이 직접 자료를 주면 더하고 없거나 반사실이면 뺀다 · 목록 `dissent_resolution` · `27ea55d58`) · 기획 ZIP V 번호 2 편 합침 — chen2026 V29 지지 (`7495e4526` · 기획 제목은 원문 제목 아님 · 온도는 모의 칩 온도) · Starcloud 백서 V30 지지 (Starcloud 몫 · `55dcd205f`) · 우리 판정 20 건 · 사이트 8 판 · 나머지 기획 ZIP 6 편은 Codex `archive` 모드 (`3347f3790` · 사용자 WSL 에 PDF 6 개 꺼냄) · 바탕화면 3 편 Codex 도는 중 (19:42 ttu_ices 부터) · ⏭ 추출기 결함 (같은 그림 번호 둘이면 앞 크롭을 기록 없이 지움 · Starcloud 에서 발견) 고치기. ✅ 에이전트 이견 넷은 같은 날 '권고대로' 배정 규칙으로 처리 (`27ea55d58` · 목록 `dissent_resolution`). ⏩ **11-29 밤 (3) — Codex 한도 → OpenAI API 직접 실행기**: Codex (ChatGPT 로그인) 사용 한도 12-03 15:21 까지 · archive a1 turyshev2026a 끝 · a2 nasa_jpl 은 부분 digest 41 KB 에서 끊김 · API 크레딧 $168 은 안 쓰였음 → 사용자 *'ㅇㅇ 진행해요'* → `tools/litdb/openai_digest.py` (Responses API 백그라운드 · 응답 id 로 재개 · 형식 검사 통과만 digest · 키는 환경 변수만 · selftest 54 · 변이 22 다 빨강) + `run_space_codex.sh` `ENGINE=openai` (표지 검사 → 그림 자르기 → 도우미 · 0 아니면 멈춤 · 가격 없으면 1 편 · selftest 39 · 변이 12 다 빨강) `c479e2ddc` · ⏭ 시범 a4 (Bargatin · 9 쪽 · 크롭 6 · PDF 가 여기도 있어 원문 대조 가능) → 대시보드 비용 → PRICE_* 브레이크로 남은 10 편 (V04 · V05 · V07 · 5a · 5c · 6a · 6b · a3 · a5 · a6) + JPL 부분 · 사용자 Codex 묶음 (ttu V28 · jeio V22 · jsc V18 · turyshev2026a · JPL 부분) push 대기. ⏩ **11-29 밤 (4) — API 시범 · Codex 묶음 합침**: a4 bargatin2025 OpenAI API 시범 (입력 46,735 · 출력 12,630 토큰 · 5 분 · rc 0 · 사용자 브랜치 b65a8cd6a) — 메인 세션이 로컬 PDF 와 숫자 48 개 · `Fig. 3` · `Fig. 4` 판독을 대조해 다 맞음 (그림 제목 100/1000-node 대 캡션 101/1,001 어긋남도 잡음) · Codex 5 편: ttu_ices V28 부분 지지 (5–7 kg/W 는 선행문헌 인용 · 10–18 h 교차점 없음) · jeio V22 지지 (제조사 사양 한정 · 표 크롭 확인) · jsc20793 V18 부분 지지 (로컬 PDF 는 NTSS 등록 기록 2 쪽 — 규격 전문은 구할 자료) · turyshev2026a (`Table X` PDF 대조) · JPL D-101146 (사용 한도 직전 끝 · §11 까지 있음 · 끝 보고만 없음) — 읽기 목록 39 중 들어옴 27 · 우리 판정 23 · 제목 고침 2 (bargatin · ttu) · ⏭ 사용자 대시보드 금액 → PRICE_* 브레이크 → 남은 10 편 (V04 · V05 · V07 · 5a · 5c · 6a · 6b · a3 · a5 · a6) · 추출기 결함 둘 (#76 같은 그림 번호 둘 · 새: 'Figure 2-1' 꼴 장-항 번호를 못 읽음 — JPL 은 Codex 가 손 크롭 25 장). ⏩ **11-29 밤 (5) — 사이트 10 판 · 디자인 틀**: 사용자 *'이 내용 좋다 webapp에 잘 추가해줭 · 너의 의견도'* · *'gif 퀄리티'* · *'볼만한 영상 · 페이지 list (토글)'* · *'상용 웹앱 느낌'* → 시나리오 A–E '자세히 보기' (쉽게 풀면 · 근거 칸마다 표지 기획 / 문헌 / 우리 산수 / 원문 대조 전 · Claude 의견) + A 대 B 비교 표 + 볼거리 26 (`space/content/scenario_explainers.json` · `watchlist.json` · `build_atlas` 가 표지 어휘 · 기획 인용 원문 대조 · digest · https · 자리표시 글을 막는다 · selftest 43 · 변이 12 빨강) · 본 웹앱 `/literature` 🚀 접이에도 같은 함수로 (시험 3 · 깨기 3 빨강) · 궤도 우리 산수 (원궤도 · 원통 그림자 · J2): 600 km dawn–dusk 식 한 해 ≈93 일 · 최장 20.7 분 · 5 년 ≈6,900 번 / 1,600 km 0 번 / 550 km 53° ≈26,000 번 (기획 29k 는 위쪽 어림) · Starcloud '> 95 %' 는 태양전지 이용률 (GPU 가동률 아님) · 볼거리는 이 세션 망에서 사이트를 못 열어 '검색으로 찾음' 표시 · 디자인 판단 틀 `kb/methodology/design_judgment_2026_11_29.md` + 점검 도구 `tools/design/ai_tell_check.js` (selftest 19 · 변이 18 빨강) — 고치기 전 21 걸림 → 0 · ⏭ 사용자 짝 비교 · 점수 → 장면별 다듬기 · 볼거리 제목은 망이 열리면 확인 · ✅ #80 10 편 병합 (아래 (6)). ⏩ **11-29 밤 (6) — OpenAI API 10 편 병합**: 사용자 push `4e65bd6b8` (`litdb-api/2026-11-29`) → 대피 브랜치에 경로 단위로 가져옴 (git merge 는 공통 조상이 달라 add/add 충돌 → 중단 · 파일만) · digest 10 + 그림 폴더 10 · `_sources.json` 합집합 · `pdf_map.tsv` +10 · INDEX 10 행 (`build_index --check` 표 셀수 0 건) · 비교표 참조 키 10 (⛔ 물성 4 축 행 안 만듦 · lu · rustomji 외부 σ 는 우리 MLIP-MD 와 순위 안 매김 · aktekin 1.75 V 는 환원 경계 정성 대조 후보 · peng 은 산화물 LLZO) · Perseverance 슬라이드는 캡션이 없어 쪽 그림 9 장을 메인 세션이 렌더 (슬라이드마다 수출통제 기술자료 없음 검토 문구) · 크롭 0 인 셋 (SPEARS 기사 · SABERS 브리프 · ASCEND 자료) 은 시험 면제에 이유 · 우리 원문 대조 판정 (`space_reading_list.json` our_check): V04 지지 (기사 서술 범위) · V05 부분 지지 · V07 부분 지지 · V17 부분 지지 둘 (peng 전자빔 · aktekin X선 분석빔) · V27 부분 지지 둘 (lu · rustomji) · thummala · vanberkel · Perseverance 는 V 없음 · ⏭ 추출기 결함 후보 하나 더: lu2024 `Fig. 2` 크롭이 패널 c–e 만 (#76 · #79 와 같이 본다). ⏩ **11-29 밤 (7) — 'A 와 B' 를 따로 페이지로 · `space` 명령 인계**: 사용자 *'A 와 B — 무엇을 얻고 무엇을 잃나 … a,b 눌렀을 때 자세히 보기 → 더 자세한 페이지 · 지금 페이지에서는 빼고'* → 첫 화면에서 표를 빼고 A · B 의 '자세히 보기' 가 `#ab` 페이지를 연다 (두 시나리오 나란히 · 궤도 그림 · 쉽게 풀면 · 근거 · 의견 + 한 표 + 종합 의견 · 돌아가기 · 공유 링크 `#ab`) · C · D · E 는 그대로 펼침 · 계산기는 첫 화면에 남기고 메뉴 이름 '방열판' (`80a7a17ee` · 공유 페이지 13 판 · 점검 도구 첫 화면 · `#ab` 데스크톱 · 폰 0) · 사용자 *'오리진 브랜치 갈 때 저거 관련해서도 잘 인계해줘'* → `space` 정본을 `tools/claude/dev_aliases.sh` 로 (`dft` 와 같은 꼴 · 작업 트리 안 건드림 · `FETCH_HEAD` 안 씀 — v1 은 `dftpull` 의 reset 과 겹치면 체크아웃을 대피 브랜치로 돌릴 수 있었다 · selftest ⑩–⑰ · 변이 5 빨강) · 지금 WSL 은 '대피 다리 v2' (bashrc · 스스로 물러남) · ⏭ 복귀 때 다리 지우는 한 줄 = 복귀 카드 `handoff_2026_11_25_evacuation.md` ■6 · §7. 사용자가 먹일 논문 12 편 · 문서 6 은 허브 문서 §읽기 목록 · lit-reader 표지 요청은 사용자가 전달 (11-29 프롬프트). ⛔ 가지 합치지 않음 (bms 가지의 BRANCHES.md) · 기획 주장 30 건은 우리 판정 아님 · 랩 실물 정보 L01–L05 는 채울 때 사용자에게 묻는다.
  - ⏭ **cascade 묶음 3 (우주 판) 카드 (12-01 · proposed)** — `db/properties/cascade_axes_bundle3_space_estimand_2026_12_01.json` · 결정 `D-2026-12-01-cascade-bundle3-space` · 시나리오 A ① · B ⑤NCM 대리 · C 새 축 ⑦ (Li 쪽 비금속 산물 BVSE 문턱 평균 · 출처 있는 R0 표) · 다른 축은 문 · 묶음 2 나란히 · **요청서 EV (agy 만)** `kb/reviews/agy_EV_prompt_cascade_bundle3_space_card_2026_12_01.md` 발송 대기 (사용자) → 회신 → 처분표 → 비준 (주축 확인 칸) → 도구 결과 전 커밋 → gabia CPU.
- ✅ **litdb 18편 병렬 정리 끝 (11-24 · W_ad Li 친화성 · 공극 · Ag–C 층 · Jeff Sakamoto 공저 9 편)** — digest 18 · 그림 · 공유 파일 합침 `3679fd75` (INDEX 새 절 🌱 · comparison §E 9 행 · §J-88–J-91 · DEM §I-11–I-22 · pdf_map 3) · 웹앱 PI 오탐 고침 (metzler2025 · cicvaric2026 — '저자가 아니다' 문장) · 그림 주석 파서 셋 고침 `adc62956` · W_ad DEM 보고서 **8 절 문헌 근거** `841e2834` (웹앱 공유 보고서 반영) · 18 번 slug li_anode → metal_anode (Na 계). **남은 것**: ① 우선 12 편은 11-24b 로 다 먹음 (아래 줄) ② ✅ 웹앱 기존 표시 문제 둘 — 고침 11-24 `aed3ff8d` · `f34e8934` (사용자 *'2,3번은 진행하고'* · 아래 줄 ③). 카드 `kb/projects/handoff_2026_11_24_litdb18_resume.md` 는 기록.
- ✅ 용훈 포메이션 · **처리 11-30 (전 🔔 대기 · [litdb] 다음 후보 논문 · 사용자 11-24 *"1번에 해당하는 논문들은 지금 토큰 문제때문에 꼭 필요한 거 골라서 얘기해주고 나머지는 추후에 기록했다가 먹여줄게, 용훈 포메이션에도 기록을 해놔"*)** — **꼭 필요한 셋** ✅ **11-25 먹임** (digest `kotakadi2025_metallic_interlayers_li_li6ps5cl_operando_sem` · `sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free` · `park2025_li_kinetics_agc_porous_interlayer_reservoir_free` · 바로 아래 줄): ① Kotakadi *Joule*, 9, 102175 (2025) — Li ¦ Li₆PS₅Cl 사이 금속 인터레이어 (우리 계 그대로 · 11-24b 보고 5 편이 추천) ② Sandoval *Joule*, 7, 2054 (2023) — 같은 Au · Ag 층의 황화물 판 (가넷 Ko · Haslam 질문의 LPSCl 짝 · 보고 2 편 · 옛 목록 표 2 #6) ③ Park *Adv. Energy Mater.*, 15, 2405129 (2025) — Ag–C 다공 층 안 Li 수송 · 기공률 기준값 (Lee 2020 의 기공 미기재 칸 · 보고 3 편). **나중에 먹일 일곱**: Liu *Electrochim. Acta*, 574, 149375 (2026) · Roman *Matter*, 9, 102949 (2026) 🏷 Jeff Sakamoto · Banerjee *Adv. Sci.*, 13, e15827 (2026) · Becker *Adv. Energy Mater.*, 15, 2404975 (2025) · Becker *Nat. Commun.*, 16, 5395 (2025) · Tong *ACS Energy Lett.*, 10, 6207 (2025) · Orlandi *ACS Appl. Mater. Interfaces*, 17, 21958 (2025). 서지 · 추천한 보고 = `litdb/_curation/wishlist.md` 끝 절 · 전체 74 편 = `litdb/_curation/batch_2026_11_24b/extra_papers_2026_11_24b.md`. 11-25 묶음이 더 추천한 23 편 (둘 이상 추천 1 = Yoon 외 *ACS Nano* 2024 · 74 목록과 겹침 3) = `litdb/_curation/batch_2026_11_25/extra_papers_2026_11_25.md`. 11-25b Li–S 한 편 (shen2026 · 아래 ✅ 줄) 이 더 추천한 8 편 = `litdb/_curation/batch_2026_11_25b/extra_papers_2026_11_25b.md` (argyrodite + Li–S 둘 · Mistry *Faraday Discuss.* 269, 369 (2026) · Yu *Nat. Mater.* 24, 1082 (2025)). **사용자가 정할 것**: ~~셋을 언제 줄지~~ ✅ · 일곱을 언제 먹일지 (권고: W_ad 보고서 다음 판을 낼 때). ⏩ **11-30 — 처리 중**: 사용자 *'후보 일곱도 지금 하는김에 codex api로 진행하자'* → PDF 일곱 (+ SI) 를 이 세션에 올림 → OpenAI API 로 실행 중 (새 litdb 프로필 = 기존 논문 에이전트를 API 로 · 29697c3f5 · 목록 `litdb/_curation/api_litdb_list.json` · c1–c7 · 이 컨테이너 · 프록시 자격 증명 · 토큰 상한 350 만) → ✅ **11-30 일곱 편 끝 · 병합** (전부 rc 0 · 입력 ≈ 72 만 · 출력 ≈ 16 만 토큰 · 숫자 표본만 원문 대조 · 그림 판독 대조는 안 함 · INDEX 🌱 절 일곱 행 · comparison 참조 키 일곱 · wishlist ✅ · 커밋 7f4f7e70d · 468e5f3fe · 1dda2c59f · 59b17d12a · 마지막 c7). 중간에 실행기가 관리 밖 백그라운드라 한 번 끊겼다 (20:55 KST) → 세션 추적 백그라운드로 다시 띄워 같은 응답을 이어 받음 (재청구 없음).
- ✅ **litdb 11-25 3 편 끝 (꼭 필요한 셋 · 사용자 *'논문에이전트 부탁해요'*)** — Kotakadi *Joule*, 9, 102175 (2025) · Sandoval *Joule*, 7, 2054 (2023) (Sup2 엑셀 넷만 · 나머지 안 받음) · Park *Adv. Energy Mater.*, 15, 2405129 (2025) · 배치 `litdb/_curation/batch_2026_11_25/` · 공유 파일 합침 (INDEX 3 행 · comparison §E 4 행 · 참조 키 3 · DEM I-34–36 + §A 한 줄 · wishlist · 후보 목록 ✅ · `_sources` Sandoval 손 크롭 포함 17) · 옛 digest 11 편에 '이어 읽기 · 바로잡기 (11-25)' (haslam2025 의 '합금 층은 SE 쪽에 안 남는다' 는 LLZO 한정 · 관점 논문 digest 의 'sputtered' → 전자빔 증착 · metzler · kang 의 '흔한 Ag/C 층 29 %' 는 그 배합 · 2D · 380 MPa 뒤 값). ⚠ **[우리 그룹] kang2026 SI 표 S3 의 D_interlayer 3.15 × 10⁻¹⁰ m² s⁻¹ (출처 Ref. S3 = Park 2025 · S4)** — Park 원문 GITT 값은 Ag–C 50 nm 3.14 × 10⁻⁹ cm² s⁻¹ (= 3.14 × 10⁻¹³ m² s⁻¹ · `Fig. S9a` 축을 그림으로 확인) 이라 10³ 배 차 · S4 원문 미확인이라 확정 아님 · κ_e 1000 S m⁻¹ 도 Park 원문에서 못 찾음 (kang digest 끝 절). **남은 것**: W_ad 보고서 8-3 정정 (LPSCl 에서는 Au · Ag 가 SE 쪽에도 남는다 — Sandoval 2023) · 8-4 · 8-7 보강.
- ✅ **litdb 11-25b 1 편 끝 (사용자 *'이건 li-s 관련 논문인데 논문에이전트 부탁해요'*)** — Shen et al., *ACS Nano* (2026, ASAP) DOI 10.1021/acsnano.6c12314 · 액체 SSE (CPME/THF 22:3) Li–S · digest `litdb/papers/shen2026_thf_cpme_cosolvent_quasi_solid_sulfur_lis.md` · 그림 31 · INDEX Li–S 절 · comparison `[Shen26CoSol]` + §J-96 (물성 4축 행 없음) · Li–S digest 7 편에 🔗 줄 · 컨테이너 재시작으로 에이전트를 한 번 다시 띄움 (그림은 유지) · 화면 캡처는 안 함.
- ✅ **litdb 11-26 API 묶음 10 편 끝 (사용자 *'논문 에이전트를 지금 이 토큰으로 말고 api를 소모해서'* · 사용자 WSL 의 `claude -p` · 잰 비용 $56.73 = 9 편 $50.64 + 1 번 재작성 $6.09 · 1 번 첫 시험분은 안 잼)** — 새 논문 2 (shang2026 PEO/UiO-66 고분자 Li–S · shi2026 O/Se 자리 선택 argyrodite) + 11-25b 추천 8 편 (mistry 분리막 SLEI · yu2025 Nazar argyrodite 산화 · zhang FPDS · lai MtBE · peng 용매 선별 · liu2025 BDTS · shao 리뷰 · gadea 리뷰). 사용자 push 브랜치 `litdb-api/2026-11-26` → evac 병합 `7f4716b15` · `94792ea09` → 결속: INDEX 10 행 · 참조 키 10 · 판정 J-97..J-106 · `_sources.json` 은 추출기 함수로 다시 만듦 (+10 · 다른 값 변화 0) · wishlist · 11-25b 후보표 ✅ 블록 (append). `build_index --check` rc 0 · DFT 290/290 · 웹앱 문헌 시험 통과. 10 편 다 필수 절 넷 · 본/안 본 그림 구분 · 홉 수 · 관측창 규칙. ⚠ pdf_map 은 안 건드림 (이번 런은 PDF 를 직접 줬다 · 자동 매칭 예외표). 실행 스크립트는 WSL 에만 (`~/litdb-api/_api_runs/run.sh` v3 · `redo1.sh`) — 키는 `read -s` 로만 넣고 파일에 안 쓴다.
- ✅ **litdb 11-24b 12 편 끝 (11-24 · 우선순위 목록 전부 · 사용자 *'나머지도 먹여줄태니까 또 병렬로'* · 영상 · 원자료 포함)** — digest 12 (Baer · Chu · Becker · Haslam · Choi · Hiraoka · Sandoval · Ko · Lee 2020 · Kasemchainan · Xie · Lepley) · 공유 파일 합침 `b5006a84` (INDEX 🌱 12 행 · comparison §E 14 · §I 재귀속 · J-92–95 · DEM I-23–33) · 18 편 첨언 `015602b8` (29 카드 · 'Lepley W' 다섯 값 = Dupré 재구성 · Seymour 의 Kasemchainan 인용 · Metzler 의 Lee 89 % 등) · W_ad 보고서 8 절 · 7-1 표 `ec9409c4` (웹앱 공유 보고서 반영) · 다음 후보 `d842cfc2` (74 편 · `litdb/_curation/batch_2026_11_24b/extra_papers_2026_11_24b.md` · 우선 10 편 = wishlist 끝 절) · 웹앱 PI 오탐 (굵은 '아니다') `2c00a7bf`. Chu 영상: b4 = S10 (Cu 박리) · Au · Ag 박리 영상은 안 받음 (사용자 '권고대로해'). **남은 것**: ① 다음 후보 10 편을 먹일지 (사용자) ② 그림 추출 도구 — ✅ `eb019175` (11-24 · 사용자 *'2,3번은 진행하고'*): 로마 숫자 표 캡션 (TABLE I. · S-II) · 캡션이 표 아래라 아래가 거의 백지인 표는 캡션 위를 자른다 (같은 쪽만 · `auto_fallback` 표시 · 눈 확인) · **남은 한계 그대로**: 벡터만 그림 · 표가 앞 쪽에 있는 캡션 (쪽 경계) · 두 단 본문 캡션 · 같은 bbox 두 그림 · `--clean` 이 video_frames 를 지움 ③ ✅ 웹앱 표시 `aed3ff8d` — digest 줄머리 주석 숨김 (외부 문서도 **닫힌** 것만 · 끝까지 안 닫힌 주석은 글자로 남김 · 접기는 여전히 우리 문서만) · 머리 주석으로 시작하는 digest 404 편의 제목이 slug 로 떨어지던 것 → 첫 `#` 줄 (목록 제목과 664/664 일치) · 폰 폭 (≤ 860 px) 가로 넘침 — 인라인 code · 링크 · 머리 부제 · `·` 로 이은 긴 줄은 넘칠 때만 끊고 머리 버튼은 다음 줄 · 문서 상자 여백과 인용 들여쓰기 줄임 (표 · 코드 블록은 그대로 제 안에서 스크롤) · 실측 390 px — 논문 664 쪽 + 화면 6 쪽 (/ · /literature · /todo · /governance · /ledger · /talk) 가로 넘침 0 · 768 · 1440 도 봄 (1440 은 규칙이 미디어 쿼리 안이라 그대로). 옛 CSS 에서도 넘치던 /literature (새 논문 칩의 긴 slug · 576 px) · /governance (표 둘 · 1064) · /ledger (표 둘 · 584) 를 `f34e8934` 로 같이 잡음 (칩 줄바꿈 · 표 넷을 기존 `.tbl-scroll` 상자에) · 남은 것: 폰 폭 /governance 산출물 표의 '상태' 칸이 한 음절씩 줄바꿈 (표가 제 안에서 스크롤해 읽을 수는 있다 · 옛날과 같은 칸 배치).
- **W_ad 은 a5 (11-20)**: 개정 5 v2 · 해석 1 비준 (둘 다 active) · 도구 받아들임 (28ef1ea3) → 내부 독립 리뷰 EM **NO-GO** (P0 2 · P1 4) → 고침은 갈래 에이전트가 한도로 멈춰 미완 패치 `kb/projects/handoff_2026_11_20_a5_fix_wip.patch` → 서브 세션이 이어서 (카드 §1) · Codex 리뷰도 받기로 (사용자) · W0 는 지워졌을 가능성 높음 (A5 새로) · DEM 편지 10 은 a5 끝난 뒤. ⏩ **11-22 (대피 세션)**: 미완 패치 얹음 → 시험 a5 124/124 · V5 303/303 · round2 194/194 · G5 집계 재현 같음 · EM 재현 스크립트 고침 전/후 (P0-1 · P0-2 · P1-1 · P1-2 · P1-3 · P2 막힘) · 돌연변이 놓친 셋 (m09 · m18 · 부하에서만 m12) 시험 조임 → 51/51 · 묶음 다시 빌드 (MANIFEST 8439e129 · 잡 입력 같음 · 빌드 기록 ④ ⑤) · Codex 편지 EN 발송 (사용자). ⏩ **11-22 (대피 세션 · 둘째)**: Codex EN **NO-GO** (P0 1 · P1 3 · P2 1 · P3 1 — 끊긴 c2 가 재시작 실패 · 남의 행 머리여도 `--killed` 경로에서 c1 보조 채택 · EM 반례는 막힘 · 회신 `codex_EN_reply_wad_a5_em_fixes_2026_11_22.md`) → 고침 (러너 killed5 · 검사기 killed_problems — 끊긴 단도 행 머리 · 재시작 원문 · killed.json 대조 · run_aborted 중단 영수증 필수 · 시작점 유실 가드 + written_s ≤ 첫 c 단 · 옛 반송 묶음 재실행 종료 4 · 수집기 행 수 ≥ 1 · README §3 둘로) → 시험 a5 163/163 · V5 313/313 · round2 194/194 · 돌연변이 84/84 (새 m52–m84 33 + 옛 51) · EM 탐침 같음 · G5 재현 같음 · 묶음 다시 빌드 (MANIFEST b01d0861 · 잡 입력 같음 · 빌드 기록 ⑥) · ⏭ Codex 편지 EO (`kb/reviews/codex_EO_prompt_wad_a5_en_fixes_2026_11_22.md`) 사용자 발송 대기. ⏩ **11-23**: EO 발송 (사용자) · 회신 대기 — 회신 오면 원문 보존 (`codex_EO_reply_*` · 첨부 폴더) → GO 면 업체 묶음 (zip · 인계 JSON · 한국어 운영 안내) → a5 반송 → DEM 회신 10 · NO-GO 면 고침. ⏩ **11-23 회신 EO NO-GO** (P0 1 · P1 4 · P2 1 — `codex_EO_reply_wad_a5_en_fixes_2026_11_23.md` · EN 반례는 막힘): ① 첫 전자행이 'SDA:' 에서 잘려도 1 행 → 완전한 행만 세기 ② killed.json 영수증 판독이 러너 · 검사기에서 갈림 · attempt.start 잡 이름 미대조 ③ 중단 영수증 시간이 180 h 상한에서 빠짐 ④ 장부 ↔ 보존 폴더 부분 복구 · (P2) final.json 에 시도 ID 묶기 → ✅ **고침 끝 (11-23 · 갈래 에이전트 · 도구 df5ea438 · 묶음 0fbc4976 · MANIFEST f10dedef… · 도구 35592b07…)** — 완전한 전자행만 셈 (러너 · 검사기 같은 규칙) · 한 줄 기록 REC1 (양쪽 같은 문법) · attempt.start 잡 · 단계 · 변형 대조 · 중단 시간 출처 통일 + 180 h 상한 다시 계산 · 장부 ↔ 보존 폴더 양방향 · final.json 시도 ID · selftest a5 211/211 (기본 awk · gawk · C.UTF-8) · V5 313 · round2 194 그대로 · 돌연변이 113/113 · EO 반례 전부 막힘 · EN 재현 그대로 종료 8 · G5 집계 바이트 같음 · EM 탐침 9/10 같음 (p7 라벨만 바뀜 · 채택 없음 같음) · 메인이 다시 빌드해 바이트 같음 · 빌드 기록 ⑧ → EP 발송 (11-23 사용자) → **EP 회신 NO-GO (11-23 · `codex_EP_reply_wad_a5_eo_fixes_2026_11_23.md` · 첨부 `codex_EP_evidence_2026_11_23/`)** — EO 원래 반례는 다 막힘 · 남은 것: (P0) 칸 수만 맞고 숫자를 못 읽는 c2 행으로 c1 보조 채택 · 콜론 앞 'SDA' 절단을 0 스텝으로 · (P1) 180 h 넘은 시도에 남의 0 초 영수증 한 장으로 c2 · 부분 복구 뒤 status.tsv 선행 c1 · (조건부) 빈 영수증 칸 · 비 UTF-8 사유 · 완료 시도 run_id 대조 · attempts 없는 final.json · (P2) 장부 순서 — 재승인 조건 ①–④ (빌드 기록 ⑨) → ✅ **고침 끝 (11-23 · 작업자 · 도구 a97eba79 · 묶음 891e106e · MANIFEST 679d7050… · 도구 af7848e1…)** — 숫자로 읽히는 행만 (칸 6 · 7 · N 양의 정수 · ncg 정수 · 나머지 실수 · 'SDA' 머리 조각 = 손상) · 보존 폴더 영수증만 시간 출처 (진행 폴더에 섞이면 실행 전 · 반송 때 거부) · status.tsv run_id 칸 + 이력 ↔ 폴더 대조 · 끝난 시도 run_id · t_start ↔ 시작 기록 · final.json 없으면 미채택 · 재포장 전 final.json 검사 · 영수증 빈 칸 거부 · 비 UTF-8 사유는 쓸 때 거부 · 장부 순서 = 기록 · 시작 시각 순 · selftest a5 236/236 (mawk · gawk · C.UTF-8) · V5 313 · round2 194 · 돌연변이 140/140 · EN · EO 반례 그대로 · G5 바이트 같음 · EM 탐침 9/10 같음 (p7 라벨만) · 메인 재빌드 바이트 같음 · 메인 selftest 236/236 재현 · 빌드 기록 ⑩ → ⏭ **EQ 편지 발송 (사용자)** `kb/reviews/codex_EQ_prompt_wad_a5_ep_fixes_2026_11_23.md` · 위협 범위 §1b 넣음 (사용자 11-23 'ㅇㅇ' — 업체 실수 · 부분 복구까지 · 일부러 맞춰 꾸민 위조는 범위 밖 · Q-EQ-7 · 빌드 기록 ⑪) → EQ 발송 (11-23 사용자) → **EQ 회신 NO-GO (11-23 · `codex_EQ_reply_wad_a5_ep_fixes_2026_11_23.md` · 첨부 `codex_EQ_evidence_2026_11_23/`)** — 위협 범위 GO · EP 반례 다 막힘 · 범위 안 남은 것: 앞 공백 뒤 'SDA' 절단 · 310 자리 숫자 · 남의 killed.json 으로 상한 넘김 · run/ 옛 체크포인트 복구가 기존 반송본 덮어씀 · 0 바이트 status.tsv · 잘린 종료 기록으로 계속 · 재포장이 현장 오류를 지움 · final code 0 + REVIEW · 공백 잡 ID · 저장 뒤 사유 손상 (빌드 기록 ⑫) → ⏭ 고침 → ER 편지 → GO 면 업체 묶음 (zip · 인계 JSON · 한국어 안내) → a5 → DEM 편지 10. **[혁주] MD-1**: kgy 도는 중 (11-20 20:55 생산 126/1000 ps · 끝 어림 11-22 오후 · 카드 §2). ⏩ **11-22**: 세 시드 생산 1000/1000 ps 끝 (run.log 11-22 10:28:41 · s1 · s2 · s3 rc 0 · 프레임 10001 씩 · 사용자 붙여넣은 kgy watch 16:42) → 판독 블록 (카드 §2 · 결과 회수는 이 브랜치로). ⏩ **11-22 결과 전 개정 3 (사용자 선택 → 비준 · `D-2026-11-22-hyeokju-lzo-md1-amend3` active)**: 생산 시작 (t = 0) 때 이미 문턱 안이던 쌍은 판정에서 뺀다 (담금질 · 식힘 때 생긴 접촉 · 기록만) · 판독 도구 bb8dbee3 (selftest 34/34 · 깨기 6/6 · 개정 3 없으면 옛 판과 출력 같음) · kgy 판독 블록 = 런로그 `판독_블록_2026_11_22` (판독 판 = 이 브랜치 worktree `~/wt_hj_md1_read` · 가짜 kgy 로 끝까지 시험). ⏩ **11-22 판정 (판독 커밋 b90ed7ef · 무결성 3/3)**: P–O 새 쌍 지속 사건 시드 0/3 → **관측창 안 개시 없음** (관측창 ≈ 0.60 eV · 검출 63 %) · Zr–S 1/3 (시드 3 · 1.2 · 1.5 ps) → **시드 하나에서만** (개시 관측 아님) · 개정 3 영향 없음 · 문장은 카드 `⏩_2026_11_22_MD1_판정` 허용 문장에서만 · ⏭ 사용자 결정: 혁주 공유 · 더 돌릴지 (새 개정) · 혁주 자료 대기. ⏩ **11-24 Codex ET GO** (ES 다섯 건 닫힘 · 회신 `kb/reviews/codex_ET_reply_wad_a5_es_fixes_2026_11_24.md`) → 배포 zip `wad_a5_vasp_2026_11_20_990f8f84.zip` (sha256 dc1fbcad… · MANIFEST 01e39753…) · 인계 `db/properties/wad_a5_vasp_handoff_2026_11_24.json` · m201 '등가' 설명 정정 (빌드 기록 ⑱ · 코드 그대로) · ~~⏭ 사용자 결정: 업체 발송~~ ✅ **보냄** (사용자 11-25 *'이건 이미 보냈엉'* · 발송 시각 미상 · 인계 zip sha256 dc1fbcad… · MANIFEST 01e39753… 으로 기록 · 인계 `✅_업체_발송_2026_11_25` · 빌드 기록 ⑲) → ⏭ 반송 오면 인계 '보낼_때' ⑤ · DEM 편지 10 은 그 뒤. · ⏩ 11-26 공유 보고서 (`docs/collab/wad_dem_interface_adhesion_report_2026_11_24.html` · 웹앱 `/reports/wad-dem`) 고침 (사용자 *'Wad 보고서 수정할 수 있는거 수정해봐'*): 3 절에서 계산 자원 (메모리) · 표본 수 · 허용 문턱 숫자를 뺌 (11-24 공유 보고서 규칙) · 2-4 에 '문헌 값과 견줄 때' 한 항목 (yu2025 *Nat. Mater.* LPSCl–그래핀 0.27 eV/Å² ≈ 4.3 J/m² — 두 표면 에너지 합을 넘어 같은 축에 안 놓음) · 판 표시에 11-26 줄 — 값 · 상태 표시는 그대로 (LPSCl|Ag 는 '확인 중' 유지). · ⏩ **11-30 요청 (탄소 두 장 떼기 · FEM 비교)**: 'C–C W 를 DEM 에 넣어 극판 두 장 떼기 · 적층압별 첫 끊김 · 최대 인장응력 · 응력–분리변위 곡선 · DEM 의 카본블랙 · VGCF 물성' → 가능 (DEM 박리 시험) · 사용자가 카톡으로 '받아야 할 것' 목록을 보냄 → ⏭ 요청자 회신 (두 층 · 바인더 먼저) 오면 DEM 작업 프롬프트 하나 (아직 안 씀) · 기록 `kb/projects/wad_cc_separation_request_2026_11_30.md`. · ⏩ **DEM 첫 답 (11-30)**: 지금 DEM 엔 탄소 · Ag · 바인더 입자가 없다 → 새 작은 모델 · 점착은 sjkr 을 JKR 떼는 힘에 맞춤 (두 구 시험부터) · 요청자 답 뒤 작은 상자 · 우리 읽기 = 힘을 맞추면 일이 JKR 의 ≈ 2.25 배 (상수배) → 짧은 답 보냄 (사용자) · DEM 2차: 두 구 시험에서 힘 · 일 둘 다 재고 배수 2.25 · 0.61 그쪽 검산도 같음 · 방향 (JKR 코드 · 한쪽 맞춤 + 배수 라벨) 은 두 구 결과 뒤 작은 상자 전 · ⏭ 요청자에게 'FEM 에서 먼저 맞출 양 (최대 인장응력 · G) · 계면 요소 꼴' 질문 추가 (카톡 초안 = 기록 문서). ⏩ **11-30 (2)**: 사용자 *'a5 관련된 시뮬레이션은 아직 안끝났어'* (외주 진행 중 · 회신 10 그대로 대기). 별건 요청자 2차 회신 (두 층 = 위 Ag–C ↔ 아래 VGCF · FEM 은 선형 감소형 cohesive zone · **최대 인장응력 우선**) → 원고 (Kang 2026 AEM · litdb 카드 있음) 와 대조 — VGCF 층 SBR 비율만 다름 (표 S2 · S4 = 2 : 1) → **DEM 편지 3 · 요청자 카톡 초안 2** (`kb/projects/wad_cc_separation_request_2026_11_30.md` · DEM 편지 3 보냄 (사용자 11-30) → DEM 3차 답 (설계 메모 반영 · 검산 같음 · LAMMPS JKR 우선 · 결과 0 건) → 짧은 답 (JKR 매개변수 정의 · 몰드 150 MPa 이력) → DEM 4차 두 줄 반영 · 다음 = DEM 설계 메모 · 두 구 시험 · 카톡 초안 2 는 지금 안 보내고 다음 소식과 같이 — 사용자 11-30). ⏩ **12-01 요청자 추가 요청** — LPSCl 이 닿는 **Ag–C 층**의 점착 (Li 안 참 = LPSCl \| C · LPSCl \| Ag 는 있음 · Li 참 = LPSCl \| Li · Li \| Ag–C 는 새로) · 사용자 *'2,3는 권고대로 · 4는 맞아'* (LPSCl \| Li = 반응 전 · 반응 뒤 둘 다 선언 · 기본 = 반응 뒤 Li₂S \| Li · W 와 γLi 짝 · 같은 요청자 = 한 묶음) · 사용자 *'다 하면 안돼? lpscl|li도 하고'* → 범위 = 전부 (LPSCl | Li 반응 전 · 산물 셋 | Li · Li | C 둘 · Li | Ag 둘 · γLi · Li 안 찬 쪽 둘) · 순서 = UMA 전부 → 쌍마다 DFT 확인 · 기록 `kb/projects/wad_cc_separation_request_2026_11_30.md` 12-01 절 · ⏭ 카드 초안 → 계산 자리 결정. ⏩ **12-11 (agy · `agy/evac-2026-12-09`)**: `W_ad a5` 최종 반송 수령 (`wad_a5_return_2026-12-10.zip` → `db/raw/wad_a5_vasp_2026_11_20/final_return_2026_12_10/` · `SHA256SUMS` 6/6 OK · `a5_return.tgz` `fb0c4f8d…`) · `build_a5_vasp_package.py --check` **rc 0 · OK (`c1` 주 기준 수렴)** (`W0=none` → `A5f` 227 OK → `c1` 122 · `MAXMIX 200` · `history_max 120` · 재시작 일치 · 34.4/180 h · 위반/고장 0 · `a5_result_2026_12_11.json` `9731ae00…`) · 11-20 집계 바이트 재현 통과 뒤 공식 G5 재집계 1회 (`db/raw/wad_aprime_v5_vasp_2026_09_27/g5_collect_2026_12_11_a5/` · `5f2042d4…` · `SHA256SUMS` 3/3 · **rc 0 · G3 PASS · G4 PASS (e70 `a5_c1` primary) · G5 PASS · `usage_eligible true`** · 필수 라벨 'G5 원시 결과를 본 뒤 정한 재시도 (개정 5 · 1저자 결정)' · W·Δ 값은 원자료 폴더에만 · 11-20 기록 보존) · 결과 기록 (`wad_aprime_v5_vasp_result_2026_10_15.json` `⏩_3단계_a5_반송_G5_재집계_2026_12_11`) · 인계/빌드 로그 (`⑳`) · ✅ **DEM 회신 10 발송 완료 + DEM 10차 회신 수령 (12-11)** (`kb/projects/wad_dem_reply_10_send_2026_12_11.md` · 원문·우리 읽기 `kb/projects/wad_dem_reply_draft_2026_09_23.md` `§DEM 10차 회신` · SE 쌍·Ag–C 라벨 갱신/정정 및 정보 금지 규약 전원 수용 · `a5` ZIP/tgz 해시 양쪽 일치 · SE 쌍 보류(H) 유지 · 추가 DFT 요청 없음 · 향후 보류 해제 시 회신 4 §3 '계면 쪽 최종 기하 상이' 조건 확인 메모).
  - ⏭ **W_ad Ag–C 층 카드 (12-01)** — §1–3 proposed `db/properties/wad_agc_li_interfaces_estimand_2026_12_01.json` · 결정 `D-2026-12-01-wad-agc-li-interfaces` (proposed) · 요청 전 자체 점검으로 두 곳 고침 (B1 반응 전 = 붙음 · 뗌 **둘 다** 같은 LPSCl 고정 · B8 Li₃Ag 대 Li 속 Ag 고용체는 열린 질문) · **요청서 EU (agy 만)** ✅ 12-01 발송 · ✅ 회신 **NO-GO** (P0 3 · ⚑보조) → 처분표 `kb/reviews/claude_EU_reconcile_wad_agc_li_interfaces_card_2026_12_01.md` (엇갈림 0) → 카드 개정 1 (결과 전) · ✅ **사용자 결정 셋 + 비준 (12-01 · active)** — 탄소 대조 = 흑연 결정자 가장자리 1 건 · B6 = 그래핀 위 Li 흡착 · DEM 넘김 = 기본 Li₂S|Li · min · max → ⏭ 세부 사전등록 (면 · 셀 · 위치 격자 · 설정 · 문턱 · 코드 결속 · 결과 전) → 회신 반입 → 대조 → 비준 → 세부 사전등록 · ✅ 탄소 종류 = **카본블랙 (덴카블랙 류)** (사용자 12-01 *'흑연은 interlayer로 많이 안써용'*) → A1 · B5 · B6 재선언 대기 (agy Q4 회신 뒤 · 결과 전 · 기존 흑연 값은 보고서 라벨이 이미 '흑연 기저면' 이라 요청자에게 따로 안 알린다 · 사용자 12-01) · U 단계 gabia 는 B 자리 2 단계와 겹치면 시작 때 공존 / 기다림을 묻는다.
- **b2o3 1 단계**: UMA 끝 — 8 단계 54/54 (≈ 72 GPU-h) → 8b 진단 ⑤ **사유 ③** (100 ps 본 판독 F_B · 0.518 는 보존 · 50 ps 는 0.155 < 0.20 '못 가른다' → 두 시점 일치 미충족 · 최종 UMA 승자 서술 안 함 · 확정 문장은 런로그 `8b_판독_⑤_2026_11_13`) · 1 단계 UMA 합계 ≈ 74.5 / 85 GPU-h · ⏭ 결과 JSON 회수 블록 (gabia → 대피 브랜치) · 9 단계 DFT (가족마다 UMA 최저 둘 = 6 단일점 · 사유 ③ 은 DFT 진입을 막지 않는다) 는 DY 확인 4 (EOS 입력 결속) 도구 먼저 — 사용자 결정. ⏩ **9 단계 DFT 준비 (11-13 사용자 'ㅇㅇ ㄱㄱ')**: v1 도구 → gabia 검사 (8 단계 실제 데이터 결속 통과 · B PP 복사) → **Codex EF NO-GO** (P1 6 · P2 6 — 실행 섞임 · 다시 결속 · 탐침 격자 · 이완 기준 · 전자 수 · EOS 보류 대상) → **v2** (`tools/doping/b2o3_bo_dft.py` selftest 119/119 · 깨기 73/73 · 실행기 GPU 확인 · `reject` · 카드 개정 5 v2 문구 · 결정은 여전히 proposed) → gabia v2 검사 통과 (HEAD 328cf95b1 · selftest 119/119 · prepare `$R/s9_v2` · 입력 sha256 로컬 = gabia 6/6 · 런로그 `9단계_v2_검사_2026_11_13`) → Codex EG 발송 (11-13) → **EG NO-GO** (P1 2 · P2 4 — JOB DONE 앞에 끼워 넣은 응력 · 힘 · 최종 좌표 조각이 EOS 보류를 풀었다 · reject 가 판정의 잡 목록을 믿었다 · G5 캐시 · GPU 조회 종료코드 · 판 혼합 복구) → **v3** (블록 문법 = 한 계산 상태 · 힘 원자 번호 · QE 7.4.1 고정 · reject 다시 결속 · selftest 142/142 · 깨기 87/87 · 런로그 `9단계_EG_회신_v3_2026_11_13`) → gabia v3 검사 통과 (HEAD df8ba73f2 · selftest 142/142 · prepare `$R/s9_v3` · reject 시운전 · 런로그 `9단계_v3_검사_2026_11_13`) → Codex EH 발송 (11-13) → **EH NO-GO** (P1 2 · P2 2 — 유한하지 않은 힘 · 좌표 · 압력 토큰 앞부분 판독이 EOS 보류를 풀었다 · BFGS 판독 실패 시 대조 건너뜀 · 응력 본문 미검사) → **v4** (숫자 토큰 전체 · 유한 · 응력 3 행 × 6 · P = 대각합/3 · BFGS 필수 · 검사 뒤 쓰기 · selftest 178/178 · 깨기 109/109 · 실측 회귀 244 개 같음 · 런로그 `9단계_EH_회신_v4_2026_11_13`) → gabia v4 검사 통과 (HEAD 67cca09c0 · selftest 178/178 · prepare `$R/s9_v4` · 입력 6 = v2 · v3 바이트 같음 · 런로그 `9단계_v4_검사_2026_11_13`) → Codex EI 발송 (11-13) → **EI NO-GO** (P1 1 · P2 1 · P3 1 — EH 넷은 닫힘 · 분수 좌표 1e308 이 셀 변환에서 inf 로 대상까지 · 판정 경로가 만들 입력 자리와 겹치면 덮음 · 변이 하나가 두 동작 · DY 확인 4 좁은 조건 해제 가능) → **v5** (변환 뒤 기하 검사 · 판정은 잡 · 구조 폴더 밖 · selftest 182/182 · 깨기 113/113 · 런로그 `9단계_EI_회신_v5_2026_11_13`) → gabia v5 검사 통과 (selftest 182/182 · prepare `$R/s9_v5` · 입력 6 = v2–v4 바이트 같음 · 런로그 `9단계_v5_검사_2026_11_13`) → Codex EJ 발송 (11-13) → **EJ NO-GO** (P2 1 — 생성할 입력 쪽 링크로 판정이 입력을 덮음 · EI P1 · P3 닫힘 · DY 확인 4 해제 유지) → **v6** (쓸 파일 실제 경로 겹침 거부 · selftest 185/185 · 깨기 114/114 · 런로그 `9단계_EJ_회신_v6_2026_11_13`) → gabia v6 검사 통과 (HEAD 46e212782 · selftest 185/185 · prepare `$R/s9_v6` · 입력 6 = v2–v5 바이트 같음 · 런로그 `9단계_v6_검사_2026_11_13`) → Codex EK 발송 → **EK 조건부 GO** (11-14 · gabia/Linux 생성 · 판독 범위 · EJ P2 해제 · Windows 짧은 경로명 P2 는 범위 밖 · 런로그 `9단계_EK_회신_2026_11_14`) → **사용자 비준 (11-14 · 결정 active · DY 확인 4 좁은 조건 해제)** → **gabia 단일점 6 끝 (11-14 16:29:44 · 완료 6 · 실패 0 · 183 분)** → read_sp 통과 · k 탐침 3 끝 (11-15 23:23 · 완료 3 · 실패 0) → k 탐침 발동 안 함 → **기준 셀 이완 3 실행 중 (11-16 09:17:51 · tmux b2o3_s9rx · 런로그 `9단계_이완_시작_2026_11_16`)** → ⏭ 이완 끝 → read_relax.
- **돌고 있는 것**: ⏩ **11-29 10:31 — 11b 판정: 셋_다_움직임** (8 런 사건 합 83 · 78 · 72 · 대조 modelc 0 → 비교 유효 · 봉인 문장 *'새 배치 셋도 골격이 움직였다 — b2o3 조성 고유 (또는 UMA 공통 오류) 쪽으로 기운다 · 08-25 마감 그대로'* · 결과 `db/properties/b2o3_bo_stage11b_framework_result_2026_11_29.json`) → ✅ 회수 끝 (e4ffb0a11 · `db/raw/b2o3_bo_stage11b_md_2026_11_23` · 78 파일 · census 32 = 판독 로그 · β 기록 붙임) · ⏭ 12 단계 띠틈은 gabia GPU 가 빌 때나 다른 기계 (사용자). ⏩ **11-29 10:10 실측**: **11b 끝** (11-28 23:26:42 · 8/8 · 실패 0 · 405 ps × 4 온도 · ≈ 133 h · 상한 안) → 판독 블록 (`11b_판독_블록_2026_11_29` · CPU · tmux `s11b_read` · `tools/doping/read_b2o3_11b.sh`) · B 자리 단계 2: 기준상 넷 끝 (00:05 · 4/4 · 36 분) · r1 이완 도는 중 (걸음당 SCF 53–74 회 · 1.2–1.5 h → 이완 셋 ≈ 2–3 주 어림 · **개정 5: 상한 500 GPU-h · 그대로** · 사용자 11-29 · `D-2026-11-29-b2o3-site-dft-amend5-cap500` · 런로그 `gabia_r1_진단_2026_11_29_1021`) · ⚠ gabia GPU 는 그동안 이걸로 찬다 — 12 단계 띠틈 · 개정 6 이완은 그 뒤나 다른 기계. ⏩ **11-28 13:48** gabia tmux `bsite_s2` (B 자리 DFT 단계 2 · 개정 4) 걸림 — 11b 가 끝나고 GPU 가 비면 기준상 넷 → 이완 셋 (GPU 혼자 · 11b 이어 돌리기가 필요하면 bsite_s2 먼저 세움). ⏩ **11-30 (bsite_s2)**: 기준상 넷 끝 (11-29 00:05) · r1 걸음 16 (11-30 17:58 · 수렴 전) · 11-29 오전부터 GPU 를 python3 (4.4 GB · 사용자 DEM 쪽) 와 나눠 써 반복당 2–3 배 느림 → 사용자 '내일이면 단독' → 혼자 돌면 r1 끝 ≈ 12-03 – 06 · 셋 다 ≈ 12-09 – 18 · GPU-h ≈ 290–510 (상한 500) · ⏭ r1 이 수렴하면 진단 한 줄로 걸음 수 → ≈ 110 걸음 넘으면 r3 전에 상한 묻기 (런로그 `gabia_공존_수용_2026_11_30`). ⏩ **11-25 13:19 실측 (11b)**: 대조 둘 끝 (ctrl_s1 26.34 h · 11-24 12:21) · cfg0040 둘 T800 220 / 405 ps · 줄마다 41.2 ps/h → 어림 끝 cfg0040 11-26 04시 · cfg0015 11-27 19시 · cfg0019 11-29 10시 (cfg0019 가 150 h 상한 11-29 16:01 **전에 시작**하므로 큐가 안 설 듯 — 아래 '넷째는 상한에 걸린다' 는 11-23 속도 29.4 ps/h 기준의 옛 어림) · 범위 11-28 04시 (61 ps/h) ~ 11-30 24시 (29 ps/h). ⏩ **11-23** gabia **b2o3 11b 골격 열적안정 MD** (tmux b2o3_s11b · 11-23 10:01:09 발사 · 사용자 '발사 — gabia 혼자' · 계획 4a33eb41 · 단위 8 = 배치 3 + 1×2×5 대조 × 시드 2 · 단위마다 300 → 600 → 800 → 1000 K 각 405 ps · 두 줄 · 런로그 `11b_발사_2026_11_23`) — **속도 29.4 ps/h 한 줄** (11:03:51 · GPU 를 DEM 쪽 python3 와 같이 씀 · 카드 어림의 약 1/5) → 어림 끝: 대조 11-25 17시 · cfg0040 11-28 02시 · cfg0015 11-30 11시 · **넷째 cfg0019 는 상한 150 h 에 걸려 큐가 선다** → 사용자 11-23 *'그냥 놔두고 중간에 stop돼도 다시 이어서 할 수 있음 됐지 뭐'* → 결정 `D-2026-11-23-b2o3-bo-11b-cap-continue` (active) · **큐가 서면 런로그 `11b_이어돌리기_규칙_2026_11_23` 의 이어 띄우기 블록** (실행기 새 판 v2 · RESUME=1 · 돌던 판은 안 덮음 · cfg0019 ≈ 57 h → 12-02 저녁 어림) · 감시 = 런로그 `11b_감시_v2_2026_11_23` · 그동안 gabia GPU pw.x 못 씀 (11b 이어 돌리기 → 9 단계 2 번 후보 이완 셋 (개정 6 active) → 12a/12b 띠틈 — ⏩ **12-01 개정 7 비준** (운영값 · 도구 b2o3_bo_dft_es.py dfdb6e44 · 상한 230 GPU-h · 사용자 *'gabia 빈 뒤 (원래 순서)'* — kgy 로 당기지 않음 · `D-2026-12-01-b2o3-bo-placement-amend7-es` · kgy 검토는 `kb/projects/b2o3_bo_stage12_kgy_2026_12_01.md` 에 기록만) · 2 번 후보 이완 도구 (`b2o3_bo_dft_relax2.py`) 아직 없음). 11a 포논 ✅ 끝 (셋 다 STABLE · 회수 bc7e7456). ⏩ **11-23 22:50** kgy **b2o3 B 자리 DFT 카드 — O 를 B 옆으로 옮긴 조합 239 개 UMA 이완** (tmux bsite_ob0 · 남의 python3 (7.4 GB · GPU 100 %) 와 나눠 씀 · 사용자 선택 · 구조당 ≈ 1 분 · 런로그 `db/properties/b2o3_site_dft_runlog_2026_11_23.json` · 감시 `watch -n 30 'bash $HOME/w_bsite_ob0.sh'`) → 끝나면 pick_ob (바탕마다 최저 하나 → 12) → 10월과 같은 어닐 (500 K × 20 ps) 블록 → DFT 메모리 프로브는 GPU 가 빈 뒤 (kgy 는 프로세스별 조회 권한 없음 — 메모리 사용량 · 사용률로 본다). (11-23 오전 11a 줄은 지난 갱신 기록 맨 위)
- **b2o3 B 자리 DFT (11-24)**: 어닐 끝 → 단일점 12 개 고름 (kgy 블록 3 · 자리 × 산소 묶음마다 낮은 셋 · 런로그 `db/properties/b2o3_site_dft_runlog_2026_11_23.json` `kgy_블록_3_결과_2026_11_24`) → ✅ 메모리 프로브 끝 (11-25 · 사용자 *'그냥 보호 하지말고 그냥 돌려'* · v3 은 mpirun 이 300 초에 안 끝나 멈춤 → v4 (< /dev/null · timeout -k) · 우리 몫 ≈ 19.5 GB · 남의 몫 3.6 GB 와 합계 23.1 / 24.6 GB · out of memory 없음 · 런로그 `kgy_블록_4_v4_결과_2026_11_25`) → 블록 5 (단일점 12 · medium · tmux `bsite_sp` · 런로그 `kgy_블록_5_2026_11_25`) · ✅ 단일점 판독 도구 `read_sp` 결과 전에 커밋 (11-25 · selftest 85/85 · 깨기 10/10 · 런로그 `도구_read_sp_2026_11_25` 에 블록 6) → ⛔ **블록 5 멈춤 (11-25)**: BMLi_00 이 반복 2 에서 GPU 메모리 부족 (addusdens_g 8.99 GB 할당) 으로 스스로 죽음 · BMLi_01_OB 같은 꼴 · 첫 SCF 오차 2–5 만 Ry (B-P 프로브도 2 만 · 57 Å 막대 셀 공통 · 9 단계 29 Å 셀은 ≈ 100) → 큐 세움 (블록 5c · 보관본 둘) → **개정 1** (사용자 11-25 선택: local-TF β 0.2 · V100 32 GB · `D-2026-11-25-b2o3-site-dft-amend1` active · 카드 `⏩_개정_1_2026_11_25_결과_전`) · 실행 11-28/29 예약 (아래 🔔) · 런로그 `kgy_블록_5c_결과_2026_11_25`. → ✅ **sp_dft_v2 12/12 끝 (11-28 06:40:10 · kgy · 개정 1 믹싱 · 개정 2·3 · 실패 0 · 총 2033 분 · 마지막 점 BMP_05 반복 109 · 마지막 오차 < 1e-8 Ry)** → ✅ 판독 (11-28 · G1 12/12 · G2 통과 · 런로그 `kgy_블록_7_결과_2026_11_28`): 단계 2 이완 후보 B-P = BMP_04_OB · BMP_00_OB (둘째 +0.214 eV) · B-Li = BMLi_01_OB (둘째 +0.766 → 하나) · G3 기록 O–B − O–P = −1.242 (B-P) · −0.766 (B-Li) eV/셀 · UMA 순서 = DFT 순서 12/12 (기록만) → ✅ **단계 2 도구 결과 전 커밋 (11-28)** — `b2o3_site_dft.py` relax_inputs · ref_inputs · mp_fetch (selftest 148/148 · 변이 30/30 · 런로그 `도구_단계2_2026_11_28`) · **개정 4** (사용자 11-28 *'gabia에 tmux로 걸어두자 ㅇㅇ'* · 상한 *'Raise cap to 250'* · `D-2026-11-28-b2o3-site-dft-amend4-gabia` active · 카드 `⏩_개정_4_2026_11_28_결과_전`): 기계 gabia (11b 끝난 뒤 · GPU 혼자) · 기준상 넷 먼저 → 이완 r1 BMP_04_OB · r2 BMLi_01_OB · r3 BMP_00_OB · 상한 150 → 250 GPU-h (지금까지 ≈ 36) · disk_io medium · ✅ gabia 블록 1 끝 (11-28 13:48:58 · 런로그 `gabia_블록_1_결과_2026_11_28`): Li₃PS₄ 다형 둘 받음 (MP DB 2026.09.28 · id 그대로) · 이완 입력 셋 (UMA 셀 ↔ 기준 셀 최대 1.76 % · 0.92°) · 기준상 넷 · DRY_RUN 통과 · **tmux `bsite_s2` 가 11b 끝을 기다린다** (그 뒤 기준상 → r1 → r2 → r3) · 그 다음 판독기 (이완 · 기준상 · 압력 어림 · k 탐침 → D · 결과 전 커밋) · ⚠ 11b 이어 돌리기가 필요해지면 bsite_s2 를 먼저 세운다. ⏩ **11-30 (2)**: 사용자 *'b2o3는 그냥 납둬'* — 개정 6 이완 · 12 단계 띠틈 · 상한 판단 다 지금 그대로 (r1 수렴 때 진단 한 줄만). ⏩ **12-01 07:40**: r1 걸음 22 · 반복 1316 · GPU 36.2 GB (같이 쓰던 python3 빠짐) · 어림 (걸음 수 57–113 가정) r1 끝 ≈ 12-03 – 12-06 · 셋 다 ≈ 12-09 – 12-19 · GPU-h ≈ 92 / 500 (런로그 `gabia_단계2_진행_2026_12_01_0740`). ✅ 07:52 진단: GPU pw.x 혼자 · 100 % · SCF 22 걸음 1.21 h (반복당 1.3 분) = 혼자 속도로 돌아옴 (python3 빠짐 ≈ 04–05 시 · 런로그 `gabia_r1_진단_2026_12_01_0752`).
- ✅ 용훈 포메이션 · **예약 11-28/29 ([b2o3] B 자리 DFT 단일점 다시 · 사용자 11-25 *"이건 나중에 11-28, 29쯤에 하자 · 용훈 포메이션에 예약으로 적어놔줘"*)** — 개정 1 그대로 (local-TF β 0.2 · V100 32 GB · 12 점 전부 새 폴더 `sp_dft_v2` · 옛 `sp_dft` 는 그대로). 실행 전에: ① 도구 — `b2o3_site_dft.py sp_inputs` 믹싱 덮어쓰기 (sp_plan 에 기록) · `read_sp` 가 같은 인자로 재생성 (G2) · 단계_2 이완 입력도 같은 믹싱 · selftest 음성 경로 ② V100 — 비었나 · `ldd` 로 pw.x 런타임 · PP 6 개 MD5 · worktree · 메모리 프로브 (검사) ③ 그다음 12 점 발사 · 감시. 비용 지금까지 kgy ≈ 2 GPU-h (상한 150). ⏩ **11-26**: 사용자 *'그리고 지금 kgy 비어서 지금 돌리자'* → **개정 2 (기계만 kgy · GPU 가 빈 때 · 시작 문턱 1,500 MiB)** `D-2026-11-26-b2o3-site-dft-amend2-kgy` (active · 결과 전) · ① 도구 `--mixing` 끝 (selftest 111/111 · 변이 6/6 · 계획 settings.mixing · read_sp G2 재생성) · ② V100 준비는 안 한다 (기계 kgy) · ③ kgy 블록 6 (sp_dft_v2 · tmux bsite_sp2) 전달 — 런로그 `kgy_블록_6_2026_11_26` · 발사가 확인되면 🔔 → ✅. ⏩ **11-26 (2)**: 블록 6 이 시작 문턱 (1,500 MiB) 에서 멈춤 — kgy GPU 는 esp 의 전체 화면 데모 ≈ 3.5 GB 가 계속 쓴다 → 사용자 *'데모 옆에서 지금 시작 · 문턱 남의 몫 4,000 MiB 이하'* → **개정 3** `D-2026-11-26-b2o3-site-dft-amend3-kgy-threshold` (active · 결과 전 · 위험 둘 감수: 우리 점 메모리 부족 · 데모 멈춤) · 블록 6c 전달 (런로그 `kgy_블록_6c_2026_11_26` · 멈추는 법 포함). ⏩ 11-28: 발사 · 완주 확인 (12/12 · 실패 0 · 11-28 06:40) — 예약 처리됨 (✅).
- **li2s 계열**: ⏹ **전부 닫음 (11-16 · 사용자 *"li2s는 여기까지만 하자 · 더 하는거는 데이터 낭비일듯하다"*)** — 새 li2s 카드 · 트랙 · 런을 제안하지 않는다 (CLAUDE.md li2s 줄 · 다시 열면 사용자가 새로 정한다 · SEI 트랙 Li₂S 결정 NEB 는 다른 트랙). **li2s-3**: ✅ **닫힘 (11-16 · 카드 7 그대로 · 사용자 수용)** — 대조 잡 v6 same True → 판독 허가 갱신 (인정 = kgy endline_facts 값 · 카드 커밋 e13ea178) · 결정 `D-2026-11-14-li2s3-queue-endline-lost-ack` active → kgy 사다리 판독 한 번 (10:58 · 16 런 valid · **W = []** — A 는 700 K · B 는 750 K 에서만 두 시드 측정 가능 · C1 16/16 · 제외 9 = C2 경계 · 구분 불가 7 · 골격 이동 2) · 갈래 '닫는다' · cond550 자격 False · pressure 경고 0 → 마감 기록 `db/properties/lpscl_glass_dense_protocol_ensemble_closed_2026_11_16.json` · 결정 `D-2026-11-16-li2s3-dense-protocol-ensemble-closed` (active · 위임 10-30) · 허용 문장은 마감 기록에서만 (S2 k = 0 + 구조군 문구) · D · R · Ea 값 없음 · 재개 조건 없음 (새 질문은 새 카드). 2 단계 82.165 / 160 GPU-h.
- **cascade**: 묶음 2 닫힘 (11-11 사용자 비준 · `db/properties/cascade_axes_bundle2_closed_2026_11_11.json`) · 다음 = DFT 확인 후보 카드 (사용자 결정 · `/cascade#bundle2` 를 보고 정함). ⏩ **11-30**: 사용자 *'cascade 의 결과랑 흐름들은 우주배터리에 통합이 될거야 · 스토리도 그렇고'* — DFT 확인 후보 카드 결정도 우주배터리 쪽에서 (허브 §4). ⏩ **12-28**: 사용자 *'재계산 준비 시작'* — 91 조성 가운데 전하가 맞지 않는 19 개 (11-10 발견) 를 고쳐 다시 계산하는 새 카드를 쓴다 (묶음 1 · 2 의 재개가 아니다 · 닫힌 값은 그대로). → ✅ **카드 · 도구 · 자료 준비 끝 (12-28 밤 · 사용자 비준 22:59 *'권고대로'* · `D-2026-12-28-cascade-neutral-recalc`)**: 카드 `db/properties/cascade_neutral_recalc_estimand_2026_12_28.json` · 조성표 `db/properties/cascade_neutral_roster_2026_12_28.json` (26 조성이 바뀐다 = 전하가 안 맞던 19 + Cl 을 하나 더 넣어 뒀던 7) · 자료 = Materials Project 공개 자료 2026-09-28 판 (`db/raw/mp_snapshot_2026_09_28` · 11 월과 같은 판 · 키 없이 받음) · 도구 `tools/cascade/neutral_recalc.py` · `neutral_rerank.py` · `mp_snapshot.py`. 대조 둘 통과: 안 바뀐 65 조성의 195 값이 11 월 봉인값과 같다 (차이 5e-6 eV 아래) · 옛 91 조성의 순위를 접속 없이 다시 돌려 11 월 판독과 다른 곳 0. → ✅ **계산하고 읽었다 (12-28 23:15 · 11 분)**: `db/properties/cascade_neutral_recalc_result_2026_12_28.json` (표 둘 · 그림 · `tools/cascade/neutral_report.py`). 게이트 다섯 통과 · V1 29/29 · V2 36/36 · V3 29/29 · V4 25/25 (자료 없는 넷 빼고) · V5 20/29. 한 줄: 산소는 어느 금속과 넣어도 두 전극 쪽 반응을 줄이고 (전해질 안에서 32/36 이 Li₃PO₄ 로), 금속의 몫은 P 를 대신한다고 세느냐 Li 를 대신한다고 세느냐에서 갈린다. 순위 기록은 부피 축이 규칙대로 빠지면서 많이 바뀌었다 (조성만 고치면 상위 10 에서 하나 · SiO₂ → MgO). ⏩ **덧 (12-30 저녁 · 결과를 본 뒤)**: 금속을 빼고 P 와 Li 만 같은 만큼 맞바꿔도 자리의 차이가 거의 다 나온다 (가운데 0.90 배 · 1.01 배). 36/36 은 'P₂S₅ 가 적고 Li₂S 가 많은 조성이 덜 반응한다' 를 서른여섯 번 본 것이다. 산화물 전체로 보면 Li 금속 쪽에서 호스트보다 덜 반응하는 것은 36 가운데 15 다 (`kb/reviews/claude_HE_repro_2026_12_30/README.md` · 화면 `/cascade` 의 둘째 답 곁에도 붙였다). 반박 글 HE (`kb/reviews/codex_HE_prompt_cascade_neutral_recalc_claims_2026_12_30.md`) 를 드렸다. 둘째 답의 문장을 고칠지는 회신 뒤에 여쭙는다. ⏩ **덧 (12-29 새벽 · 결과를 본 뒤의 셈이라 판정이 아니다)**: 산화가 시작되는 전압을 따로 셌다 (`tools/cascade/neutral_report.py onset` · 표 `db/properties/cascade_neutral_recalc_2026_12_28_onset.csv`). 산소를 넣은 것과 뺀 것은 36 가지 가운데 32 가지에서 같고, 옮기는 쪽은 금속이다. 그래서 "산소가 산화를 늦춘다 · 전위창을 넓힌다" 는 쓰지 않는다. 12-28 견줌에서 빠뜨린 Banik 2022 가 같은 방향이고, 올라갔다고 잰 Han 2026 (Li₃PO₄ 가 섞인 복합체) 을 같이 든다. → ✅ **사용자가 정했다 (12-29 *'카드 초안 쓰고'*)**: 도핑된 구조를 만들어 금속의 자리부터 DFT 로 가른다. 초안 `db/properties/cascade_metal_site_dft_estimand_2026_12_29.json` · `D-2026-12-29-cascade-metal-site-dft` (proposed · 결과 전). 물음은 '어떤 식으로 달아 넣어도 같은 자리가 낮은 금속이 있는가' 다: 서랍의 금속 치환 논문에서 말한 자리는 다 조성식에 적은 자리와 같았다. 0 K 의 PBE 값만으로는 못 정한다. 합성 온도의 몫 (0.2 eV 쯤) 과 PBE 의 치우침 (0.25 eV 쯤) 이 둘 다 P 자리 쪽이라고 어림했다 (서랍 밖 Kam 2023 의 그림을 읽었다 · 받을 목록 67). 그래서 진동을 같이 계산하고, 그 논문의 Li₇PS₆ 값에 눈금을 맞춰 읽는다. 다섯 가운데 셋 넘게 "가르지 못한다" 로 끝날 수 있다고 보고, 양 끝까지만 하고 한 번 멈춘다. → ✅ **계산 승인 (12-29 08:55 *'자리 계산 승인'* · 원장 active)**: gabia GPU · 보통 105 시간 · 상한 150 · 대조 Zn 과 Ge 부터. **⏭ 도구 만들기 (시작 배치 · UMA 찾기와 진동 · DFT 입력 · 읽기) ** · 요청서 HA (`kb/reviews/codex_HA_prompt_cascade_metal_site_card_2026_12_29.md`) 를 사용자가 두 곳에 보냈다 (12-29). 확인 (12-28): 11 월 확산 비 (v7) 에 쓴 셀 스무 개 (`db/structures/cascade_pilot`) 는 두 처방 다 전하 합이 0 이라 이 문제와 상관없다. `/cascade` 의 묶음 2 표에는 전하가 안 맞는 19 개를 ‡ 로 표시했다. ⏩ **HA 두 회신 (12-29 15:24 Codex · 15:31 agy)**: 둘 다 이대로는 시작하지 말라 → ✅ 원문과 식으로 다시 셈해 대조표를 만들었다 (`kb/reviews/claude_HA_reconcile_cascade_metal_site_card_2026_12_29.md` · 스물세 줄 · 막는 항목은 대부분 맞았다 · 눈금의 값을 잘못 읽은 것은 우리 실수). 개정 1 을 다시 썼다 (`D-2026-12-29-cascade-metal-site-dft-amend1` · proposed): 눈금의 값은 논문의 보충 그림으로, Li 배치의 몫은 센 값의 양 끝에서 모두 성립하는 말만 쓰고 (12-29 저녁에 고침 — 온도 사다리로 재는 법은 답을 아는 모형에서 크게 틀려서 거뒀다 · `kb/reviews/claude_HA_repro_2026_12_29/repro_ladder.py` · 찾기가 남기는 몫도 같은 모형에서 재서 판정 폭을 0.27 로 잡았다 · `repro_search.py`), 진동은 2×2×2 셀로, 말에는 머리와 조건을 붙인다. → ✅ **확인 (사용자 12-29 19:28 *'ㅇㅇ 권고대로해 gabia gpu는'* · 다섯 칸 다 권고대로 · 개정 1 active · 시작 승인은 눈금 단계까지)**. → ✅ **도구와 시작 줄 (12-29 밤)**: 구동기 `tools/doping/metal_site.py` · 줄 `tools/doping/metal_site_gabia.sh` · 문서 `kb/projects/cascade_metal_site_line_2026_12_29.md` · 등록 `db/properties/cascade_metal_site_dft_prereg_2026_12_29.json` (설정 · 가짜퍼텐셜 지문 · 카드의 문헌 문장 넷 고침). 셀프테스트 260 · 판독의 식을 다른 코드로 다시 짜서 가짜 기록 120 벌로 견줬고 (`repro_read.py`), 일부러 깨는 시험은 도구 234 가지 · 줄 27 가지 (결과는 등록 10 절), 가짜 gabia 96 항목. 눈금 값은 저자들의 원본 그림 파일로 다시 읽어 맞췄다 (차 0.0014 eV 안 · 문턱 0.01 · `kamsrc.py`). 눈금 단계가 끝나면 도구가 저절로 멈춘다. → ⛔ **첫 시작이 바로 멈췄다 (12-29 20:39 · GPU 시간 0)**: 시작 전 확인 (GBRV 받기 · UMA · pw.x) 은 다 지났는데 첫 계산 `LiCl/p0` 이 원소 파일을 못 찾았다. 입력에 적은 길이 한 단 짧았다 (우리 실수). 시작 전 확인은 한 단 위에서 돌았고 가짜 pw.x 는 길을 안 따라서 시험이 못 봤다. → ✅ **고친 줄**: 길은 한 곳에서만 정하고, 시작 전 확인도 본 계산과 같은 자리에서 돌고, 가짜 pw.x 는 입력의 길에서만 파일을 연다. 셀프테스트 261 · 가짜 gabia 111 항목 · 거기에 진짜 pw.x (CPU · 검사용) 를 물려 첫 여덟 계산까지 봤다. 멈춘 폴더에서 이어진다 (규칙과 수는 그대로 · 등록 11 절). → ▶ **시작했다 (사용자가 고친 줄을 붙임 · 첫 계산 21:33 KST)**: 멈췄던 LiCl 일곱 점과 Li₂S 가 끝났고 (GPU 시간 0.1), UMA 로 시작 구조를 이완하고 있다. → ✅ **눈금 단계 끝 · 올라왔다 (12-30 08:59 · `d704a40fd` · `db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901` · GPU 3.9 시간 · UMA 249 · DFT 22)**: 멈출 사유 0 건. 판독 `db/properties/cascade_metal_site_gauge_reading_2026_12_30.json` 을 따로 짠 판독기 (`kb/reviews/claude_HB_repro_2026_12_30/`) 로 다시 셈해 열일곱 줄이 다 같다 (차 5 × 10⁻⁷ eV 안). 굳힌 여유 W 0.42 (처음 0.27 + 호스트의 ε 작은 끝이 −0.15 보다 낮은 만큼의 두 배 0.15 · 멈추는 선 0.47) · E 0.25 eV. **⏩ 12-30 16 시쯤 HB 의 글을 드렸다** (`kb/reviews/codex_HB_prompt_cascade_metal_site_gauge_2026_12_30.md` · 여유를 줄이는 길 셋을 묻는다) → ⏩ **17:00 agy (⚑보조) 의 HB 회신 (NO-GO) — 가장 큰 지적이 맞다**: Li₇PS₆ 의 진동을 3.5 % 늘어난 셀에서 내서 맞춤이 양수로 나왔다 (우리 실수 · 결과 전에 '양수가 나오면 셈부터 의심한다' 고 적어 두고도 못 찾았다). 다른 퍼텐셜 둘로 압력을 풀어 보니 맞춤이 세 온도에서 똑같이 −0.07 eV 가 되고 여유는 0.42 → 0.31 – 0.35 쯤으로 줄 것 같다 (어림 · 호스트의 몫은 UMA 로 다시 내야 정해진다). 도구의 허점 여덟도 맞다 (`kb/reviews/claude_HB_checks_2026_12_30/README.md`). → ⏭ Codex 의 회신과 대조 → 규칙을 고치고 (고침 계산 GPU 20 분쯤 · 진동은 셀마다 압력이 없는 부피에서) 여쭌다 → 금속. → ✅ **12-31 HB 의 Codex 회신 (조건부 GO) 과 대조했다** (`kb/reviews/claude_HB_reconcile_cascade_metal_site_gauge_2026_12_31.md`): 여유를 줄이는 A · B 는 둘 다 버린다. 엇갈린 칸 셋 (눈금을 다시 내나 · 대조의 뜻 · 호스트의 배치) 과 개정 2 를 여쭌다. → ✅ **같은 날 HE 의 두 회신도 대조했다** (`kb/reviews/claude_HE_reconcile_cascade_neutral_recalc_claims_2026_12_31.md`): 다섯 수는 다 맞다. 거둔 말 셋 = '금속이 산소를 누른다' (21 건의 까닭은 조성의 균형) · '금속 자신이 돕는다' (묽어짐이었다) · 결정의 높이 1.6 · 0.7 eV 의 뜻. 전압 쪽 값의 단위는 Li 를 뺀 원자당이다. 고친 문장 다섯을 여쭌다. · ✅ **12-31 18:30 사용자 '둘 다 권고대로'**: HE 네 칸 (둘째 답은 방법의 주의로만 · 15/36 은 SI 로 · 결정의 DFT 는 지금 안 함 · 산소의 크기는 바꾼 황의 비율로 — `D-2026-12-28-cascade-neutral-recalc-claims` · 쓸 문장 다섯 = HE 대조표 4 절) · HB 세 칸 (눈금의 진동을 다시 · Zn · Ge 뒤에 늘 멈춤 · 호스트를 더 안 찾음 — `D-2026-12-29-cascade-metal-site-dft-amend2`). 고친 도구 `tools/doping/metal_site.py` 를 넣었다 (셀프테스트 326 · 깨기 31/31 · 줄 시험 111 · Codex 의 사례 일곱 다 막힌다 · 올라온 눈금 기록에서 진동 다섯과 Li₇PS₆ 의 부피 한 걸음부터 잇는 것을 봤다). ⏭ gabia 의 줄 → 올라오면 읽고 (`read`) 3가 금속을 여쭌다 · 이야기 줄기 3판. ⏩ 01-01: 그림 초안 셋을 드렸고 (파일로만), 반박 요청 HI 도 드렸다 (비공개라 저장소에 글이 없다 · 회신도 파일로만 받는다). → ✅ 두 회신을 넣은 4판대로 쓰기 시작한다 (사용자 2027-01-01 07:22 *'셋 다 권고대로'*). 말의 범위도 한 번 고쳤다: 안 넣은 전해질과 견준 수를 본문에 싣되 자리 둘을 늘 나란히 (`D-2026-12-28-cascade-neutral-recalc-claims-amend1`). 원고는 파일로만 드린다. → ✅ **원고 1판 (본문 · 보충 자료 · 한국어 길잡이) 을 드렸다** (01-01 08:01 · 파일로만). 아직 승인받지 않은 새 문장은 노란 바탕으로 표시했다. 원고를 볼 반박 요청 HJ 도 같이 드렸다 (비공개 · 회신도 파일로만). → ✅ **노란 문장을 그대로 쓰고 제목도 정했다** (사용자 2027-01-01 08:12 *'둘 다 권고대로'* · `D-2026-12-28-cascade-neutral-recalc-claims-amend2`). 조건을 바꿔 본 확인을 공개 도구로 다시 내어 `db/properties/cascade_neutral_recalc_checks_2027_01_01.json` 에 넣었고 (`/cascade` 에도 표를 붙였다), 원고 2판을 드렸다 (파일로만 · 수 하나를 바로잡았다). ⏩ **초록만 봤던 Yang 2026 (Adv. Sci. 13, e76563 · 공개본) 을 전문으로 읽었다**: 산소만 넣은 Li6PS4ClO 의 Li 금속 쪽 반응 에너지를 표로 실어 우리 값과 견줬다 (산소 하나마다 1.44 와 1.47 eV · 결과 기록의 `⏩_문헌_2027_01_01`). 그 논문의 분자동역학에서는 산소를 넣어도 환원되는 빠르기가 뚜렷이 바뀌지 않았다 → '느려진다' 로 쓰지 않는다. 이 견줌을 넣은 3판을 드렸고 (08:46 · 파일로만) 새 문장 넷을 여쭈었다 → ✅ 그대로 쓴다 (사용자 2027-01-01 08:59 *'그대로 쓰기'* · `D-2026-12-28-cascade-neutral-recalc-claims-amend3`). → ✅ **반박 HJ 의 두 회신을 받았다** (01-01 09시 · 둘 다 조건부 통과 · 비공개라 저장소에 글이 없다). 두 곳이 저마다 짚은 것 가운데 가장 큰 것은 결론의 말이었다: 원소의 양만 받는 셈에서 '자리를 알아야 한다' 는 나오지 않는다 → 제목과 결론을 바꿨다 (사용자 2027-01-01 09:26 *'둘 다 권고대로'* · `D-2026-12-28-cascade-neutral-recalc-claims-amend4`: 견주는 조건 = 시료의 Li 와 P 의 양). 확인을 넓혀 새 파일로 냈고 (`db/properties/cascade_neutral_recalc_checks_v2_2027_01_01.json` · 오차 5,000 번 · 두 배 오차 1,000 번 · `/cascade` 의 표도 이 파일을 읽는다) 4판을 드렸다 (파일로만). ✅ 새 문장도 그대로 쓴다 (사용자 2027-01-01 12:49 *'그대로 쓰기'*). → ✅ **gabia 의 자리 계산을 읽었다** (01-01 · `db/properties/cascade_metal_site_dft_reading_2027_01_01.json`): 01-01 12:00 에 Ge 셀의 작은 허수 진동 둘 때문에 멈췄고 (셀 안은 안정 · 화면의 '3 번 밀어도' 는 우리가 잘못 쓴 글), 개정 3 (`D-2026-12-29-cascade-metal-site-dft-amend3` · 사용자 15:34 *'바로 읽기'*) 으로 세는 법을 정한 뒤 값을 열었다. Zn 은 723 K 에서 서지만 823 K 에서 0.03 eV 가 모자라 못 가른다. Ge 는 S 와 Cl 을 두 쌍 맞바꾸면 값이 1.2 eV 바뀌어 (UMA) 판정하지 않는다: 정돈된 셀에서는 Li 자리의 Ge 가 P 에 안 붙은 S 를 하나만 만나고, 섞이면 둘을 만난다. → ✅ **사용자가 정했다 (01-01 16:26 *'DFT로 확인'* · `D-2026-12-29-cascade-metal-site-dft-amend4`)**: S 와 Cl 을 두 쌍 맞바꾼 셀 여덟 (Ge · Zn × 두 자리 × 무늬 둘) 을 gabia 에서 DFT 로 이완한다 (어림 한 시간 반 · 상한 6 시간). 읽는 법은 결과 전에 정했다: 더 크게 바뀐 무늬가 0.5 eV 를 넘으면 '정돈된 셀 하나로는 자리를 정하지 못한다' 로 닫고, 0.1 eV 보다 작으면 폭을 DFT 값으로 다시 세어 판정하고, 그 사이면 값만 적는다. 어느 갈래든 읽고 닫는다. 실제 Li₆PS₅Cl 은 케이지 가운데 자리의 62 % 를 Cl 이 차지하니 (Kraft 2017) 처음 셀은 실제 시료와 다른 셀이다. 근거 지도에 `site.anion_mixing` 을 더했다. ⏭ 올라오면 `metal_site.py read` 로 읽는다.
- **웹앱 (11-11 · 11-12)**: cascade 묶음 2 패널 · 여백 메모 접기 버튼 · 미결 리스트 · 판정 원장 · Dashboard 를 글처럼 · 인용 위험 표 '파일' 칸이 한 글자씩 세로로 나오던 것 고침 (표 칸 쪼그라듦 브라우저 시험 `webapp/tests/table_layout.test.mjs`). ⏩ **11-17**: 캠페인에 '계면 부반응 (열역학)' 추가 — `/interface-thermo` (통합 보고 `docs/collab/sulfide_se_interface_thermo_2026_11_17.html` 를 iframe 으로 · 원본은 `/interface-thermo/report` 라 표면 결속 검사가 자동으로 훑는다) · 배지 = Ag–C (`ag2s`) + LZO (`hyeokju`) 살아 있는 결정 합 (사용자 *'아직 추가 안됐는데?'*). ⏩ **12-28** (사용자 *'우리 webapp도 최신 내용으로 갱신해봐 · b2o3 html도 잊지말고 · zn도 새로 섹션 만들어서 넣고'*): 트랙 단계표 `db/pipelines/track_ladders.json` 하나를 두고 (트랙 11 · 단계마다 기록과 허용 문장 자리) 홈 · 새 화면 넷 (`/zn` · `/li2s-cathode` · `/space-battery` · `/agc-li`) · 옛 캠페인 화면 맨 위의 '지금까지' 가 거기서 읽는다. **단계가 바뀌면 이 표를 고친다** — 허브나 결정이 표보다 새것이면 `kb_wiki.py lint` 가 알린다. 같이 고친 것: 홈 카드를 마감 결정에서 저절로 · 결정 본문이 400 자에서 말없이 잘리던 것 (276 건 중 179) · 접속이 끝난 KISTI 와 셀을 푸는 입력을 내주던 `/compute` · 별표가 기호로 뜨던 화면 여섯 · 일지의 빈 다섯 주 표시. ⏩ **12-29**: 어두운 모드에서 안 읽히던 글자를 고쳤다 (`27bb1d6b6` 부터). 대비 4.5 아래인 글자 조각이 처음 잰 34 쪽에서 어두운 모드 13,202 · 밝은 모드 3,613 이었고, 39 쪽으로 넓혀 다시 재서 두 모드 다 0 이다. CEI 페이지의 화학식 색 (글은 그대로) 과 문헌 화면의 별 단추 · doi 링크 (폰에서 24 px) 도 고쳤다. 화면을 고치면 `node tools/design/ai_tell_check.js <주소> --dark` 도 같이 본다 — 밝은 모드만 재면 이 문제를 놓친다.
- 📚 **litdb 3 편 (11-16 · 사용자 *"논문 에이전트 부탁해용"* · *"이것도 부탁해요"* · litdb-curator 3 병렬)**: chen2024 (NCM622\|LNO\|LPSC 계면 SCL · `J-77` · §A · §B③ · §H E_v 행 보강) · wei2026 (HEA Li–S 중간층 · `J-78`) · ahmed2026 (Co:LLZTO 소결 분위기 · `J-76` · §F) → INDEX · comparison 결속 · litdb 웹앱 시험 25 통과. ✅ **도구 결함 고침 (11-16 · 사용자 *"권고대로 하고"*)** `tools/litdb/extract_figures.py` — SI 캡션 블록이 *Fig. Sx* 줄보다 14–18 pt 위 공백 머리 줄에서 시작하면 그림 아래를 잘랐다 (wei2026 SI 57 · chen2024 SI 9 · ahmed2026 0) → `page_blocks` · `tighten_caption_tops` (캡션 위 끝 = 첫 글줄 · `extract` · `why` 둘 다) · selftest 93/93 (새 12 · 깨기 4/4) · 로컬 6 PDF 옛/새 비교: ahmed 19 장 불변 · chen · wei 는 SI 그림 아래만 늘고 표는 머리 빈 줄만 빠짐 · 고친 뒤 남은 잘림 0. 커밋된 크롭 중 새 판보다 모자란 것은 chen `fig_S6` 하나 (축 제목이 글자라 그래픽 측정이 놓침) → 다시 렌더. 같이 고친 것: 옆캡션 시험 (gao2026 Fig. 13) 이 고치기 전부터 실패 — 시험 재료 (정사각 픽스맵 비율) 탓 · `keep_proportion=False`. (위 `_side_rect` 2단 조판 결함은 별개 · 그대로)
- 📚 **litdb 둘째 묶음 3 편 (11-16 오후 · 사용자 *"논문 에이전트 부탁할게용 · 논문 3개야"*)**: warren2026 (액상 티오인산 → Li₆PS₅Cl · 분자 DFT ³¹P 보정 감사 · `J-79` · §A · §E) · liu2026 (In³⁺ 치환 Li₁₀SnP₂S₁₂ · 띠틈 두 모델 대칭 불일치 · 형성에너지 μ 부호 · `J-80` · §D · §E · §F) · hu2026 (Yb 염화물 SE 탄화수소 껍질 · 흡착 체류시간 · 겉보기 CV 개시 · `J-81` · §B · §C ⛔) → INDEX · comparison 결속 · `_sources` 장수 (warren 25 → 34 · liu 38 → 39 · 손 크롭 포함) · 웹앱 전체 시험 662 통과 · 1 skip. ✅ **추출기 결함 ① · ② 고침 (11-16 · 사용자 *"권고대로 해줘"*)** `tools/litdb/extract_figures.py`: ① 대문자 'In' (원소 · *In situ*) 을 본문 표지에서 뺌 (`ELEMENT_IN`) ② 표 캡션 양식 **문서 단위 다수결** (`table_caption_below` · 위 붙음 ≥ 2 · 과반) → 아래 캡션 문서만 캡션 위 표 (`table_rect_above` · 같은 쪽 위 캡션에서 끊음) · 위에 표가 없으면 아래 표 (단 바로 아래에 다른 표 캡션이 붙은 표는 그 캡션 몫) · `figures.json` 에 `table_caption_vote` · selftest 117/117 (새 24 · 깨기 7/7) · 로컬 6 편 옛/새: liu +fS3 · warren +본문 Fig. 2 (*In situ*) + SI 표 7 · S8 자리 바로잡음 · 옛 엉뚱한 S10 크롭 제거 · 나머지 4 편 불변 · 새 자동 크롭 ↔ 에이전트 손 크롭 IoU 0.93–1.00. ③ 쪽을 건너는 캡션 · 두 쪽 표 (warren S5 · S10) 는 손 크롭으로 둠. 커밋된 크롭은 안 바꿈 (손 크롭이 이미 있음).
- 🗂 **사수 11-13 세미나 쪽별 검토 (11-16 · 사용자 *"MD도 추가해봥"* · *"db, md 로 저장해놔줘"* · *"각 페이지마다 설명 · 우리 데이터와의 비교 · 추가로 필요한 부분"*)**: `kb/seminars/bml_seminar_2026_11_13_logic_review_ko.md` + `db/properties/seminar_review_bml_2026_11_13.json` (`pages` 33 · `findings` 33). 핵심 — p8 MD Ea 대조는 `HZ-cross-system-Ea` BLOCKED · 탄성 E 는 비교군 다름 (증가는 전단에서만 · B 는 내려감) · 결정성 계열은 σ · E 가 같이 움직여 단독으로 분리 불가 · DEM 은 탄성만 (자기 항복강도 60–110 MPa ≪ 300 MPa) · B₂O₃ 는 '방향' 까지. ⚠ 첫 판의 Li–Cl 4a/4d 분할값은 10-14 분류기 정정에 걸려 뺐다 (JSON `정정_2026_11_16`). ⏭ b2o3 9 단계 자리 DFT 결과가 나오면 p24–25 (B–O 대 모델) 다시 본다. 🔔 **교수님 숙제 (사용자 · 녹취 34:39–36:00)**: 앞부분 DEM 에 **소성 변형** — *"용훈이가 빨리빨리 디벨롭을 해서 이쪽은 보강을 하세요"* (없으면 '과제용 · 논문용 아님') · 쪽마다 발표자 · 교수님 발언은 기록 `pages[].발표자_녹취 · 교수님`.
- 🗂 **6 월 덱 두 판 유효성 대조 (11-16 · 사용자 *"이 내용들이 아직 유효한건가"* · *"해당 md 나한테도 줘용"* · 사수 수정판 PDF)**: `kb/results/MASTER_structure_property_logic_2026_06_21.md` 머리 11-16 배너 — 06-22 pptx (27 장 · 우리) 대 06-23 PDF (24 쪽 · 사수). 사수 판은 PMF · 자리별 PDOS · CDD · UPS · ESW 개념도와 몇몇 기전 문장을 뺐다. 아직 ⛔ = MD 계간 대조 · σ 절대값 (p2 · p5 · p6 · p10) · Zener A 증가 (p13) · 4a/4d 90/10 (p16–17) · '환원 한계 1.24 V' (p23) · **새 문장 p22 'LPSC1.6 산화 안정성 저하 = VBM 이동'** (p21 · p23 과 어긋남).
- 🧪 **b2o3 2 단계 온도 (11-16 · 사용자 *"ㅇㅇ 그걸로 먼저해 · 나중에 시간 남으면 650 700도 해도 좋고"*)**: 개정 1 (11-09 active) 의 300 / 600 / 800 / 1000 K × 시드 2 × 400 ps + 같은 1×2×5 셀 modelc 대조 8 런 그대로가 '먼저' · 650 · 700 K 는 시간 남으면 (덧붙일 때 돌리기 전에 개정 · 판정에는 안 씀) · 카드 `⏩_메모_2026_11_16_2단계_온도`. ⚠ 11-16 에 내가 원문 §8 의 옛 600/650/700 을 말했다 (개정 1 안 봄 → CLAUDE.md 계산 규율에 한 줄). ⏭ **이어가는 순서 (사용자 *"b2o3 끝나면 이어갈 수 있게"*)**: 9 단계 이완 3 끝 → read_relax (압력 어림 · EOS 생략 판정) → 10 고르기 (DFT 순서) → 11a 포논 → 11b 골격 열적안정 (개정 1 값 그대로 · 사용자 '2 단계 발사' 뒤) → 12a/12b 띠틈 · DOS · (시간 남으면 650 · 700 K 개정 뒤).
- 🆕 **SDI 과제 (Ag–C 인터레이어 · crack · 사용자 11-16 *"내가 도와줄 수 있는 부분이 있나?"* · *"시뮬레이션부터 그림 · docs 까지 계획"*)**: 계획 문서 (Claude Docs) https://claude.ai/artifact/U8zUyerDe92osWJsxk7S6U (11-16 사용자: 기업 이름 · 기업 얘기 뺌 · 문서 이름 'Ag–C 인터레이어 crack 부반응 계산' · 내려받기 판 `docs/collab/agc_interlayer_crack_calc_2026_11_16.html`). ① Q1 Li 환원 사다리 = 원장 값 (`esw_lis4excluded.json` comp1 · **1.717 V 에서 Li 5 개 → 5 Li₂S + LiCl + P** · 1.242 V 는 P → LiP₇ · 0.87 V 아래 Li 8 개 → Li₃P + 5 Li₂S + LiCl) → 그림 1 `docs/figures/sdi_agc/fig1_lpscl_li_uptake_profile.png` + CSV `db/properties/sdi_agc_lpscl_li_uptake_profile_2026_11_16.csv` (새 도구 `tools/oxidation/plot_li_uptake_profile.py` · selftest 17 · 변이 3 잡음). ⚠ 11-16 첫 채팅 답에서 내가 계단을 한 칸 밀어 말했다 (1.24 V 를 Li 5 개 단계로) — 그림 · 문서가 맞다. ② **Q2 결과 (11-16 사용자 gabia 실행 · 커밋 2a6504dc8 · 게이트 G1–G4 통과)**: Ag₂S + 2 Li → Li₂S + 2 Ag = **1.914 V** · Li–Ag 합금 0.592 · 0.369 · 0.140 · 0.072 V · 열린계 Ag | Li₆PS₅Cl 에서 Ag₂S 는 격자 2.0 V 부터 (1.9 V 없음) · 닫힌계 반응 0 ⇒ crack 의 Ag₂S 는 국소 전위 ≥ 1.91 V 일 때만 · Li 가 오면 Li₂S + Ag (Ag₂S 당 Li 2). 그림 2 `fig2_ag2s_li_uptake_profile.png` · 그림 3 `fig3_ag_lpscl_window_map.png` (+ CSV) · 문서 Q2 절 갱신 (전위 지도 위젯 · 계면 표). 카드 `sdi_agc_ag2s_window_card_2026_11_16.json` 에 `결과_2026_11_16` · 결정 `D-2026-11-16-sdi-agc-ag2s-window` **active (11-16 사용자 명시 승인 · 결과를 본 뒤)**. ⚠ `esw_grand_potential.py` 의 `reduction_limit_V` 키는 아직 옛 off-by-one 규칙 (Ag₂S 0.592 · comp1 1.242) — 사다리만 읽는다. ③ **Q3 MD 보류 (11-16 사용자 '권고대로')** — MD 는 조성 고정 닫힌계라 닫힌계 반응 0 을 다시 보는 셈 · 1.91 V 위는 Li 뺀 모델이 따로 필요 · 다시 꺼내면 새 카드 (카드 메모 `⏩_메모_2026_11_16_Q3_MD_보류`).
- 🆕 **[혁주] LZO 코팅 양극 계면 (1저자 = 혁주 · 사용자 = 계산 담당 · 사용자 11-16 *"이것도 [혁주] section으로 정의하고 관련해서 dft, md 관련해서 진행해보자"*)**: 요약 · 계획 `kb/projects/hyeokju_lzo_interface_2026_11_16.md` · ① **1 단계 열역학 active** (`D-2026-11-16-hyeokju-lzo-stage1-reactivity` · 닫힌계 혼합 곡선 × y 1.0→0.1 · 열린계 2.5–5.0 V · 이름 추정 조성 · 3.8/4.4 V 라벨은 혁주 자료 뒤) → gabia tmux `hj_s1` (`db/inputs/hyeokju_lzo_s1_2026_11_16/run_s1.sh`) · ② **2a Li₂ZrO₃ 띠틈 active** (CEI 체인 · vc-relax 허락) → gabia 검사 (구조 · Zr PP) 뒤 kgy · ③ **MD proposed** (UMA 검증 MD-0 먼저 · G1 · G2 문턱 승인 대기) · 혁주 자료 대기: 정확한 조성 · 전압 기준 (Li–In?) · 화성 충전 용량 · 4 쪽. ⏩ **1 단계 끝 (11-16 23:55 · 게이트 통과 · 카드 `결과_2026_11_16`)**: LPSCl–NCA −377 → −681 meV/atom (y 1.0 → 0.2) · LZO–NCA 0 → −28 · LPSCl–LZO −92 (Li₃PO₄ · ZrO₂ · Li₂S · LiCl) · 그림 `docs/figures/hyeokju_lzo/fig_s1a_mixing_curves.png` · `fig_s1b_min_vs_li.png` · 카드 밖 관찰: 열린계 LZO 가 3.5 V 부터 자체 분해 (ESW 는 따로 · 사용자 결정) · 2a: gabia 검사 끝 (Li₂ZrO₃ C2/c 12 원자 · Zr GBRV v1 · SSSP json 없음) → 개정 1 proposed (컷오프 탐침 90/720 · P2O5 대조 잡) · kgy 실행기 `db/inputs/hyeokju_lzo_s2a_2026_11_16/run_kgy.sh` → 사용자 블록 대기. ⏩ **11-17**: 2a 개정 1 (`D-2026-11-16-hyeokju-lzo-stage2a-li2zro3-gap-amend1`) · MD 문턱 (`D-2026-11-16-hyeokju-lzo-md`) **사용자 비준** (본 세션 복귀 뒤 AskUserQuestion · 결과 전) → 둘 다 active · 2a 판독은 kgy 잡 끝난 뒤 개정 1 규칙으로. ⏩ **11-17 2a 판독**: Li₂ZrO₃ E_g(PBE) **3.93 eV** (fixed-occ nscf · 60/480 · 탐침 90/720 과 |Δ| 0.004 eV · P₂O₅ 대조 잡 통과) · VBM O 2p · CBM Zr 4d (PDOS) · 같은 체인 Li₃PO₄ · LiCl 보다 좁다 · 카드 `결과_2026_11_17` · 원자료 `db/raw/hyeokju_lzo_s2a_2026_11_16/kgy_results_1117`. ⏩ **11-17 전압 기준 = Li/Li⁺** (사용자 *'Li/Li+ 기준이얌'*) — Li–In 환산 없음 · 남은 혁주 자료 = 실제 조성 · 화성 충전 용량 · 4 쪽 · 기존 NCA–LPSCl 계산 파일. ⏩ **11-17 권고대로 (사용자 'ㄱㄱ')**: 1b Li₂ZrO₃ 안정 창 카드 (`D-2026-11-17-hyeokju-lzo-stage1b-li2zro3-window`) · 2a 개정 2 ZrO₂ 띠틈 (`D-2026-11-17-hyeokju-lzo-stage2a-amend2-zro2` · vc-relax 허락) 둘 다 **사용자 비준 (결과 전)** · 카드 커밋 cf0d21a4 · 다음 = gabia 블록 (창 두 판 + LLZO 재현 + ZrO₂ 구조 받기) → 레지스트리 zro2 → kgy ZrO₂ 실행. ⏩ **11-17 1b 판독** (카드 `결과_2026_11_17` · 원자료 `db/raw/hyeokju_lzo_s1b_2026_11_17` · gabia 커밋 1ed6f0be): Li₂ZrO₃ 창 **0.05–3.40 V** (vs Li/Li⁺ · MP grand potential · 0 K · LiO8 뺀 판 = 보고값 · 모든 상 판은 3.37 V 에 LiO8 계단 · 기록만) · 산화 첫 계단 = ZrO₂ + O₂ (Li 2 개를 한 계단에) · 3.8 · 4.4 V 는 창 밖 (산화 쪽 · 위치이지 판정 아님) · LLZO 기준 6 월과 같다 (0.036 · 2.884 V · 7 분기점 전체) · 1 단계 카드 밖 신호 (3.4–3.5 V) 와 맞는다. 레지스트리 `zro2` declared insulator (2a 개정 2 B3) → kgy ZrO₂ 띠틈 블록 대기. ⏩ **11-17 2a 그림**: `docs/figures/hyeokju_lzo/fig_s2a_li2zro3_dos_pdos.png` + Origin CSV `db/properties/hyeokju_lzo_s2a_li2zro3_dos_pdos_origin.csv` (SEI 띠틈 그림과 같은 꼴 · `fig_sei_dos_pdos.py --raw` · Zr 색 #36508f). ⏩ **11-17 2a 개정 2 ZrO₂ 판독** (카드 `결과_개정_2_ZrO2_2026_11_17` · 원자료 `kgy_results_zro2_1117` · 회수 77b9d592): P₂O₅ 대조 잡 Δ 0.0004 통과 · 컷오프 탐침 |ΔE_g| 0.033 > 0.02 → **90/720 값 3.66 eV 보고** · VBM O 2p 93 % · CBM Zr 4d 86 % · Li₂ZrO₃ (3.93) 보다 0.28 eV 좁다 (상대) · 두 패널 그림 `docs/figures/hyeokju_lzo/fig_s2a_lzo_zro2_dos_pdos.png` + CSV. ⏩ **11-17 MD-0 준비**: 카드 ② (주기 · 변형 ≤ 3 %) 대로는 가장 작은 계면이 401 Å² ≈ 600 원자라 DFT 단일점이 GPU 한 장에 안 든다 (ZSL 탐색 `db/properties/hyeokju_lzo_md0_interface_match_scan_2026_11_17.json` · 6 % 까지 풀어도 230 Å² 안 짝 0) → 사용자 11-17 AskUserQuestion **'비정질 LZO 층'** (LPSCl (001) 결정 슬랩 + UMA 로 녹였다 식힌 Li₂ZrO₃ 층) · ① 벌크 후보 96 · 144 원자 (`db/properties/hyeokju_lzo_md0_bulk_structures_2026_11_17.json`) · 다음 = gabia 메모리 프로브 (검사용 · 후보 5 개 · `db/inputs/hyeokju_lzo_md0_probe_2026_11_17`) → ✅ **프로브 끝 (12:57 · `db/properties/hyeokju_lzo_md0_memory_probe_2026_11_17.json`)**: B96 3.78 · B144 6.93 · I148 10.68 · I200 18.20 · I248 23.56 GB → 크기 = 사용자 (11-17 'B144' · 'I148 급 · kgy') → ✅ **MD-0 실행 개정 1 비준** (`D-2026-11-17-hyeokju-lzo-md0-exec-amend1` · 결과 전 · 카드 커밋 802f55cd) → ✅ **결과 전 도구** (run_li_interface_md 일정 · 고정 · 시드 (옛 --seed 미사용 고침) · build_li_interface --sandwich · mlip_committee md0_check · generate_dft_inputs --from_traj 가 --pp · --traj_kpoints 를 넘김 (옛 경로는 --pp 를 버렸다)) · 계면 시작 구조 142 원자 (`db/properties/hyeokju_lzo_md0_structures_2026_11_17.json`) → ✅ kgy UMA 두 런 시작 (11-17 13:33:39 · tmux hjmd0 · worktree ~/wt_hj_md0 = 768c833f · R=/home/kgy/work/runs/hj_md0_1117 · ZrO₂ 옆) → k 탐침 메모리 (13:37 · 벌크 2×2×2 disk_io high 13.2 GB · 계면 2×2×1 20.3 GB → kgy 초과) → 사용자 '계면 k 탐침 그 한 장만 gabia' (카드 `⏩_개정_1_운영_메모_2026_11_17`) → ✅ UMA 끝 (15:10 · 생산 평균 606 K · 회수 55da4fd8) · 스냅숏 10 장 점검 이상 없음 (1.5 Å 안 쌍 0 · O–O · S–S · S–O · Zr–S 결합 0 · PS₄ 그대로 · 비정질 블록 Zr 은 CN 5 가 많음 · 기록만) · 런로그 `db/properties/hyeokju_lzo_md0_runlog_2026_11_17.json` → ✅ kgy DFT 11 점 시작 (15:21:30 · tmux hjmd0dft) → 다음 = b2o3 이완 끝나면 gabia 계면 k 1 점 → 회수 → md0_check.
- 🗒 **[혁주] 남은 일 (11-17 · 사용자 *'지금까지 진행한 [혁주] 관련 내용 html 로 공유 · 더 남은것들은 todo에 넣으면 되고'*)** — 공유 보고 `docs/collab/lzo_coated_nca_lpscl_progress_2026_11_17.html` (1 단계 · 1b 창 · 2a 띠틈 · MD-0 진행 · 카드 허용 문장만 · 기업 이름 0):
  1. MD-0 계면 k 탐침 1 점 — gabia · b2o3 9 단계 이완이 끝난 뒤 (t = 1 ps · 2×2×1 · disk_io 'high' · GPU 독점) → 결과를 kgy 로 가져온다.
  2. MD-0 판정 — kgy `mlip_committee.py md0_check` (벌크 · 계면 두 모델 · `R=/home/kgy/work/runs/hj_md0_1117` 그대로 둔다) → 런로그 · 카드에 판정 기록.
  3. 둘 다 통과 → MD-1 결과 전 개정 (카드 §4 · 사용자 비준) · 하나라도 불통과 → MD-1 없음 (사용자 결정으로만 다르게).
  4. 혁주 자료 받기 — 실제 NCA 조성 (Ni:Co:Al) · 화성 충전 용량 · LZO 코팅 조성 · 두께 · 함량 · 결정성 · 요청 문서 4 쪽 · 기존 NCA–LPSCl 계산 파일. ⏩ **11-26**: 사용자 *'이건 그냥 가지고 있어봐 보내진 않을꺼야'* — 요청은 **보내지 않는다** · 목록 · 이유는 `kb/projects/hyeokju_lzo_interface_2026_11_16.md` '전과 뒤' 절 표로 보관 · 지금 판 = '자료 받기 전 판' 그대로 (혁주 쪽에서 따로 오면 5 번대로).
  5. 자료가 오면 — 전이금속 분율이 0.02 넘게 다르면 1 단계 다시 · 3.8 · 4.4 V → y 라벨 (y = 1 − Q충전/Q이론 · 부반응 몫 오차 띠).
  6. (사용자 결정) 통합 보고 페이지 사례 B 에 1b 창 · ZrO₂ 띠틈 허용 문장을 실을지.
  7. 공유 보고 송부 (사용자) · MD-0 판정이 나오면 같은 파일에 판정 절을 더해 새 날짜 판으로 낸다. ⏩ **11-23**: 사용자 *'혁주 관련해서 이제 html 하나로 종결지어서 보낼 수 있는건지'* → 답: **'자료 받기 전 판' 으로는 보낼 수 있다** — 11-17 판은 그대로 두고 MD-0 통과 · MD-1 판정 (카드 허용 문장 · 관측창 한 줄 · 금지 문구) 을 더한 새 날짜 판 `docs/collab/lzo_coated_nca_lpscl_report_2026_11_23.html` 을 만들었다 (런로그 `공유_보고_11_23판` · 보낼지 · 언제는 사용자) · 3.8 · 4.4 V y 라벨은 혁주 자료 (실제 NCA 조성 · 화성 충전 용량 · 요청 문서 4 쪽) 가 와야 붙는다. ✅ **12-01 사용자 *'혁주는 이미 보냈어'*** — 11-23 판을 보냈다 (보낸 시각 미상 · 자료 받기 전 판).
- 📄 **통합 보고 페이지 (11-17 · 사용자 *'SDI, 혁주 html을 통합해서 같이 한 페이지'* · *'하나의 큰 주제로 두고 밑으로 작은 섹션 · 열역학 (MP 등)'*)**: `docs/collab/sulfide_se_interface_thermo_2026_11_17.html` — 큰 주제 '황화물 고체전해질 계면 부반응 — 열역학 계산' 아래 사례 A Ag–C crack (보낸 판 `agc_interlayer_crack_calc_2026_11_16.html` sha 68b00ef4 의 문장 · 그림 그대로) · 사례 B LZO 코팅 NCA | LPSCl (1 단계 허용 문장 · 표 · 그림 2 + 2a 띠틈 3.93 eV 참고) · 개념 · 한계 · 방법 · 용어는 한 번 · '왜 Li 에 닿으면 0 V 인가' 상자 (사용자 11-17 '이내용도 추가해줘') · 기업 이름 0. ⏩ **11-17 여백 메모 · 형광펜** (사용자 *'여기서도 메모랑 하이라이트 넣을 수 있게 만들어줘'* · *'기존 포멧 가져와'*): `/interface-thermo` 에 문헌 페이지와 같은 docnote (오른쪽 클릭 메모 · 🖍 형광 · 접기 · `/notes` · ⌘K 딥링크) — 본문은 iframe 그대로 두고 부모 화면에서 단다 · 보고서 파일 · 새 탭 보기 · 내려받기는 원본 그대로 (sha 시험) · 메모는 이 화면에만 붙는다 · 저장은 기존 `/api/comments` · `/api/highlights` (rel = 보고서 경로) · 커밋 8cee8a7d.
- 🧱 **구조 파일 결함 (11-17 · 16e 질문에 답하다 발견 · 사용자 *'권고대로해'*)**: 정본 `db/structures/lpscl_F43m_24G_canonical.cif` 는 Cl 이 PS₄ 꼭짓점 사이 4d 구멍에 있다 (S–Cl 2.36 Å · Li 케이지 가운데 4c 는 빔) — cascade 09-12 팽창 · 감사 ① 의 원인 후보 (확정 아님). 정본은 경로 · 바이트 그대로 (도구 13 · md5 대조) · 고친 판 `lpscl_F43m_24G_ideal_Clcage_2026_11_17.cif` + 그림용 V0 판 `paper_figures/comp1_V0_cubic_Clcage_2026_11_17.*` · 깨진 사본 넷 `*.BROKEN_Cl_in_4d_hole` · 관문 `substitute_struct.refuse_unphysical_base` (할로젠–S < 3 Å 면 멈춤 · substitute_compound · run_cathode_interface · preflight · predict_best_site) · tier_cascade NCM comp1 기본값 → `comp1_V0_k444.cif`. 레포 안 그림 스크립트는 깨진 파일을 안 읽는다 (bv_structure_panels = k444) · VESTA 로 직접 그린 구조 그림이 있는지는 사용자 확인 · 기록 `db/properties/argyrodite_canonical_cif_4d_halide_2026_11_17.json`. ⏩ **11-26** (사용자 *'권고대로 하고'*): 레포 안 VESTA 구조를 **구조 자체로** 다시 봤다 — Cl·S 가 같이 든 .vesta 3 개 (`lpsocl_v0` · `bvse_b2o3` 표시 상자 둘) S–Cl 최소 3.63–3.67 Å (깨진 판 2.36 Å) ⇒ 깨진 판으로 만든 것 없음 · 남은 것 = 사용자 PC 에서 직접 그린 그림 · 기록 같은 JSON `⏩_레포_VESTA_구조_재확인_2026_11_26`.
- 🧷 **W_ad 외주 2차 중간 반송 (11-17 · 건엽 · 업체 운영자 중단)**: 19 잡 중 13 완료 · optB88 첫 잡 미수렴 → 사용자 결정 `D-2026-11-17-wad-round2-interim-stage4-optb88-closed` — 단계 4 (C–C PBE+D3 2 잡) 지금 · optB88 4 잡 닫기 (δ_XC+vdW 미완료 · G5_C 영향 없음) · 보관 `db/raw/wad_round2_vasp_2026_10_22/interim_return_2026_11_17/` · ⏩ **11-20 최종 반송 처리 끝** — 단계 4 C–C PBE+D3 2 잡 OK · `--check` rc 3 (optB88 4 닫힘 · 은 a4 종료 · 공통 고장 0) · `--collect` 한 번: **G3 · G4 · G5_C PASS** (80 % 발동 없음 · 신호 0 · δ 미완료 · ②′ C–C OK) · 보관 `db/raw/wad_round2_vasp_2026_10_22/final_return_2026_11_19/` · 결과 `db/properties/wad_round2_vasp_result_2026_11_19.json` (W 값은 집계 JSON 에만) → ✅ 은 V5 G5 집계 한 번 (11-20 · G5 INCOMPLETE 오차표만 · 예정 그대로 · 크기 민감 Li·PS₄ 바깥 A · B · `wad_aprime_v5_vasp_result_2026_10_15.json` ⏩_2단계_G5_집계_2026_11_20) · ✅ 업체 서버 run/ 은 업체가 알아서 둔다 (사용자 11-20) · ✅ DEM 회신 10 초안 (11-20 · `kb/projects/wad_dem_reply_draft_2026_09_23.md` 회신 10 절 · 흑연 운영 기준 충족 · 은 미완료 · 크기 효과 · C–C 두 방법 차 · Ag–C 정정) → ⏭ 사용자 검토 · 발송 (판단 둘: §4 C–C 를 넣을지 · §7 둘째 줄). · ⏩ **은 e70 far 재시도 (11-20 같은 날 사용자가 '그대로' 를 거둠)** → 개정 5 초안 (proposed · `db/properties/wad_aprime_pilot_prereg_v5_amendment_5_e70_retry_2026_11_20.json` · `D-2026-11-20-wad-aprime-v5-e70-a5-retry`) — 새 진단: 네 시도 다 기본 MAXMIX 로 Broyden 이력이 44 에서 막힘 · 사다리 ⓪ 보존 ⓐ WAVECAR (sha 확인) → A5 → c1 (MAXMIX 200 · AMIX 0.1 · AMIN 0.01) → c2 (ALGO All) · 보조 채택 = 정체 폭 u_W ≤ 0.002 J/m² (판정에 더함) · a5 가 마지막 → v2 (캡처 둘째 묶음: LMAXMIX 안 넣음 · NBANDS 충분 · A5 = LDIPOL 끄고 먼저 수렴 · c1 NELM 400 · c2 TIME 0.1 · 상한 180 h) → ✅ **v2 비준 (11-20 · 결정 active)** → ✅ 도구 (b0931878 갈래 에이전트 + 28ef1ea3 주 세션 검토: a5 67 · V5 279 · 외주 2차 194 · 돌연변이 22/22 · 11-20 G5 집계 재현 sha 같음 · 묶음 MANIFEST 026abb2d · 기록 `db/properties/wad_a5_build_log_2026_11_20.json`) → ⏭ 발송 전 독립 리뷰 (도는 중) → zip · 운영 안내 · handoff → 건엽 · **DEM 편지 10 은 a5 끝난 뒤 보낸다 (사용자 11-20)**.
- 📚 **litdb Banerjee 2020 *Chem. Rev.* 계면 리뷰 (11-17 · 사용자 *'논문 에이전트 부탁해용'* · *'지금 가장 reference가 많이 있는 논문'*)**: `litdb/papers/banerjee2020_interfaces_interphases_assb_review.md` (두 PDF = 한 편 · 그림 36 · 참고문헌 341 · _sources 573) · e5de9cd2. 후속: ① 원전 Top 5 (ref 51 Banerjee 2019 ACS AMI · ref 119 Ito 2014 Li₂O–ZrO₂ 코팅 NCA · ref 80 Tang 2018 · ref 87 Auvergniot 2017 · ref 41 Tan 2019) + 차순위 4 → `litdb/_curation/wishlist.md` 에 저장 (11-17 · 사용자 *'나중에 토큰 나오면 할게 · 저장만'* · 상태 대기 · PDF 는 사용자) · ② `_sources` 색인 도구가 통째로 다시 쓰면 남의 항목 8 개가 바뀐다 (그림 수 낡음 · docx SI 출처 주석 지워짐) → 도구 고침 · ③ `kim2025` digest 의 'LTO 1.75–4.25 V (Banerjee 2019)' — 원전 표 (리뷰 Fig. 17) 는 상한 ≈ 3.7 V → 확인 · ④ Li₃P 분류 충돌 (리뷰 '이온전도 · 안정' 대 우리 conductor-LEAK · MP 띠틈 0.70 eV) — xiao2020 에 이어 둘째.
- 🗞 **주간 정리 11-16 ~ 11-22 (11-23 · 사용자 *'지금 일주일동안 했던거 주간보고 만들고 webapp 대피브랜치에도 추가하고 나중에 잘 머지되게'*)**: `kb/reports/weekly_2026_11_22.md` → `/weekly` 기본 문서 · 작업 기록 journal 한 줄 (11-23 09:30) · 빈 구간 주석 11-10 ~ 11-22 커밋 600 (`webapp/app.py` JOURNAL_GAPS · 실측 명령 주석) · 숫자는 카드 · 런로그 허용 문장만 · 점착 W 값 없음 · 11-09 ~ 11-15 주는 주간 정리 없음 (커밋 448). 병합: friendly 는 merge-base 6e3b12186 이후 litdb · tools/litdb 만 고쳤다 → webapp · kb 겹침 없음 (가상 병합으로 확인).
- 📚 **litdb 4 편 (11-23 · 사용자 *'논문 에이전트 부탁해용'* · litdb-curator 4 병렬 · digest 만 쓰고 git 안 씀)**: liu2026 Li-In-S 포일 (Li|Li₆PS₅Cl · 일함수 차 '내장 전기장' · *Nat. Commun.*) · kansara2026 실험–계산 통합 리뷰 (*J. Mater. Chem. A*) · pandey2026 MXene 이온전도 계면 리뷰 (*Chem. Rec.*) · baseden2014 He 원자 DFT 손계산 (*J. Chem. Educ.* · 방법 원전) — 그림은 메인이 먼저 잘랐다 (litdb venv · 5 · 18 · 20 · 3 장 · pandey Fig. 5 · 11 놓침 → 에이전트가 손 크롭 + 끝 번호 Fig. 19 도 놓친 것 발견) → ✅ **결속 끝 (11-23)** — INDEX 4 행 · 참조 키 [Liu26LiInS] · [Kansara26Rev] · [Pandey26MX] · [Baseden14He] · §B (B① LPSCl 창 세 번째 문헌 점 · 2.14 V 에 Li-rich facet 규약 단서 · B③ Li₂TiO₃ 전환 코팅) · §C (ML 탄성 오차 스케일 · 복합양극 E 부인 · 6 GPa 문턱) · §E (Li-In-S 산물 = 우리 환원 계단 · 금속성 인터레이어 ≠ 전자 차단) · §H (E_hull 판본 의존) · J-82 Li-In-S 일함수 · BIEF 감사 · J-83 계산 리뷰 판정 · J-84 MXene 리뷰 판정 · J-7 He 원자 방법 원전 블록 · build_index --check DFT 254/254 · 문헌 시험 215 통과. ✅ 추출기 결함 고침 (11-23): 번호 공백 검사가 1..최대 추출 번호만 봐서 끝 번호 누락을 못 잡았고, 캡션은 인정됐는데 자르기에서 떨어진 번호도 최대 번호 밖이면 보고에서 빠졌다 (pandey Fig. 19 = p25 '영역 없음') → `missing_labels` ③ 본문 'Fig./Figure/Table/Scheme N' 참조 최댓값 대조 (`text_refs` · 줄 끝 하이픈 잇기 · 단수 쉼표 목록 안 받음 · SI 는 SI 입력이 있을 때만) ④ 자르기에서 떨어진 번호는 위치와 상관없이 · 키워드 첫 글자 대문자만 · selftest 117 → 138 · 변이 9/9 빨간불 (호출부 되돌림 · 하이픈 · 대소문자 포함) · inbox 10 묶음 옛/새 대조: 그림 전부 같음 · 사라진 보고 0 · 새 보고 = pandey f19 + warren SI fS15–S18 (SI 본문 p10 이 'Figure S15' 를 가리키는데 캡션 글 없음 · S18 은 Table S7 캡션의 오타로 보임 — 다음 큐레이션 때 확인 · 이미 있는 figures.json 은 안 고침).
- 📚 **litdb 3 편 (11-23 오후 · 사용자 *'논문 에이전트 부탁해요'* · litdb-curator 3 병렬 · digest 만 쓰고 git 안 씀)**: lin2026 P 도핑 Li–S 리뷰 (*J. Mater. Chem. A* · `J-85` · 재수록 그림–본문 어긋남 18 · `Fig. 8e1` PS₄³⁻ 띠 = 'P–S 고정' 의 끝은 티오인산) · zhang2026 AI 다중 척도 리뷰 (*ACS Nano* · `J-86` · J-7 블록 · §H 행 '우리 MLIP-MD 수송값은 DEM · 연속체에 그대로 못 넘김' · 교차척도 사례 20 중 진짜 7) · sun2026 SSB 계면 전기기계 Account (*Acc. Chem. Res.* · `J-87` · §B② 식 4 = 우리 구속 ESW 와 같은 1 차 꼴 · §B③ Raman 'GPa 응력' 화학 교락 · §C ⛔ · §E R2D) — 그림은 메인이 먼저 잘랐다 (11 · 35 · 8 장 · 끝 번호 대조 판 · 빠짐 0) · 에이전트가 캡션 교정 (lin 5 · zhang 29 · sun 5 · `caption_fix` · PNG 그대로) → ✅ **결속 끝 (11-23)** — INDEX 3 행 · 참조 키 [Lin26PLiS] · [Zhang26AIMS] · [Sun26EMGap] · build_index --check rc 0 · 문헌 시험 215 통과. ⏭ 후보 (결정 아님): SE 쪽 V̄_Li · G 레지스트리 등록 (Sun 식 4 · χ 의 입력 — 하려면 보고량 카드부터) · 원장에 압력 · 리튬화 상태 칸 (Zhang `Fig. 32`) · 웹앱 METHOD_MAP 에 'raman' 키 없음 (sun digest methods 가 elastic 만 연결).
- **사용자 결정 대기**: cascade DFT 후보 · `/ro_st4.log` 지우기. ⏩ **11-23**: ~~[W_ad] Codex EO 편지 발송~~ ✅ 11-23 보냄 (회신 NO-GO 수령 · 고침 끝) · ~~[W_ad] Codex EP 편지 발송~~ ✅ 11-23 보냄 (회신 NO-GO · 고침 끝) · ~~[W_ad] Codex EQ 편지 발송~~ ✅ 11-23 보냄 (회신 NO-GO · 위협 범위 GO · 고침 끝 — 트리 관문 하나 · MANIFEST 8e295bae · 메인 재빌드 바이트 같음 · selftest 266/266) · ~~[W_ad] Codex ER 편지 발송~~ ✅ 11-23 보냄 (회신 NO-GO · Q-ER-6 GO · 범위 안 P0 셋 (0 스텝 오분류 · 시간 기록 충돌 · 중간본 사실 후퇴) · P1 둘 (준비 폴더 삭제 · 마지막 단 종결 순서 · 종료 기록 대조) · 원문 `codex_ER_reply_wad_a5_eq_fixes_2026_11_23.md` · 빌드 기록 ⑭ · 고침 끝 — 같은 트리 관문 위에 일곱 · MANIFEST 50beb026 · 메인 재빌드 바이트 같음 · selftest 279/279) · 🆕 [W_ad] **Codex ES 편지 발송** (`kb/reviews/codex_ES_prompt_wad_a5_er_fixes_2026_11_23.md` · 보내는 글 사본 받음 · 사용자) · [혁주] 새 날짜 공유 보고를 언제 보낼지 · ~~[b2o3] 11b 블록은 11a 판정을 본 뒤~~ ✅ 11b 발사 (11-23 10:01) · [b2o3] 11b 큐가 상한에서 서면 이어 띄우기 블록 (런로그 `11b_이어돌리기_규칙_2026_11_23` · 어림 11-30) · ~~[b2o3] B 자리 DFT 형성 에너지 새 카드 비준~~ ✅ 11-23 사용자 'ㅇㅇ kgy에서 진행하자' (`D-2026-11-23-b2o3-site-dft` active · 카드 `db/properties/b2o3_site_dft_estimand_2026_11_23.json` · 기계 kgy) → 도구 `tools/doping/b2o3_site_dft.py` (selftest 36/36 · 깨기 13/13) · kgy 블록 1 (PP · 조합 239 · 메모리 프로브 · 조합 UMA 이완) = 런로그 `db/properties/b2o3_site_dft_runlog_2026_11_23.json` → 사용자 붙여넣기 대기 · ~~[b2o3] 개정 6 비준~~ ✅ 11-23 사용자 비준 (AskUserQuestion · 결과 전 · `D-2026-11-23-b2o3-bo-placement-amend6-relax2` active): 판독 규칙 그대로 · 2 번 후보 셋 다 (F_P cfg0019 → F_B cfg0015 → F_free cfg0017) · DFT 합계 상한 200 GPU-h (9 단계 실제 ≈ 100.7 포함) · 11b 이어 돌리기 먼저 → 이완 셋 → 12a/12b · Codex 확인 없음 (대조 잡 + 음성 시험 · 돌연변이) → ⏭ 얇은 새 도구 `tools/doping/b2o3_bo_dft_relax2.py` (gabia 가 비기 전에).

<details><summary>지난 갱신 기록 — 2026-11-11 까지 이 제목 줄에 이어 붙여 온 원문 그대로 + 그 뒤 밀려난 '지금 상태' (최신 먼저 · 59 항목)</summary>
- (12-27 낮의 '지금 상태' · 12-28 에 밀려남 — 그 뒤로 지금 상태는 `kb/NOW.md` 에만 적는다) **지금 상태 — 2026-12-27 (낮)** · **도는 것**: ⚠ **ibb 에는 사용자가 지금 못 들어간다** (사용자 12-27 *'ibb는 지금 내 자리 ip가 바뀌어서 접속이 안돼. 이거 관련해서는 학교측에 변동해달라고 문의드릴거고 우선 kgy gabia에서 진행하자'*) — 낸 잡은 접속 없이도 돈다: 110 = 436457 (12-27 11:03 화면: 7 일 가운데 4.0 일 · 03 이완 BFGS 118 걸음 · 04 는 아직 · 한도 12-30 10:34 라 빠듯할 수 있다) → 응력 셋 (436859 · 436860 · 436861) → 010r2 = 436627 (⚠ 그 화면의 노드 칸이 2 다 — 다시 들어가면 `scontrol show job 436627` 로 하나인지 본다 · 회수할 때까지 ibb 의 `state_gbrlx010r2` · `input_gbrlx010r2` · `gbrlx010r1_433743` 폴더를 지우지 않는다). ⏰ **ibb 를 쓸 수 있는 때는 01-02 쯤까지** — 그 전에 들어가야 회수한다. **kgy**: Zn 첫 묶음 세 종을 걸어 둠 (12-27 14:32) · Li₂S 띠틈 S0-8 은 끝 (12-25 01:07 · 10 / 10 · 4.56 GPU-h · 올리기 대기). **gabia**: GPU 비었음 — b2o3 사슬 끝 (12-27 10:04 · 누계 202.13 / 230 GPU-h · 판독 · 회수를 묶은 한 줄 = `kb/projects/b2o3_gabia_chain_relax2_es_2026_12_01.md` (g)) · Zn 첫 묶음 다섯 종 끝 (12-25 13:40 · 올리기 대기). **hit2**: 비었음 — Zn 첫 묶음 한 종 끝 (12-25 14:03 · 올리기 대기). **사용자가 붙일 줄** (12-27): 올리기 셋 (hit2 · gabia Zn · kgy Li₂S) · b2o3 판독과 회수 하나 (gabia) · 둘째 묶음 시작 둘 (gabia · kgy · `kb/projects/zn_step2b_own_machines_2026_12_27.md`). **사용자 답을 기다리는 것**: ① B₂O₃ 의 B 자리 비교를 '못 가른다' 로 닫을지 (`D-2026-12-24-b2o3-site-dft-closed` 제안 · 사용자 12-27 *'B자리는 닫는 이유에 대해서 자세하게 설명해주고'* → 설명하고 다시 묻는다) ② push 직전에 kb 검사를 돌려 오류가 있으면 막는 훅 (권고: 넣는다 · 초안은 저장소 밖) ③ Zn 개정 3 (둘째 묶음을 어느 기계에 나눴는지 · `D-2026-12-27-zn-binder-cluster-amend3` 제안) ④ 하네스 정리에서 무엇을 옮길지 (`kb/methodology/harness_review_2026_12_27.md` §2 · 권고: A 지금 상태 한 장 · C 위키 표지 · D push 검사는 지금, B 기계 규칙 나누기는 12-29 부터). **⏭ 차례**: ① Li₂S 가 올라오면 G1 판정 (🧪 줄) ② Zn 첫 묶음 셋이 다 올라오면 '줄여도 되는가' 판독 → 커밋 → 그 뒤에만 둘째 묶음을 읽는다 (🔋 줄) ③ b2o3 가 올라오면 판정 파일 둘을 카드의 규칙대로 읽는다 (🧪 b2o3 줄) ④ ibb 에 다시 들어가면 110 · 응력 셋 · 010r2 의 화면 → 올리는 줄 (`kb/projects/dem_req03_stress_jobs_2026_12_23.md` §6 · 110 의 이완은 2 단계 회수 블록으로 먼저). 대피 가지 (evac `220390aeb`) 는 지우지도 더 쓰지도 않는다 — 지우려면 사용자에게 묻는다.
- (12-25 새벽의 '지금 상태' · 12-27 낮에 밀려남) **지금 상태 — 2026-12-25 (새벽)** · **도는 것**: ibb 110 = 436457 (4 장 · 끝 ≈ 12-28 – 29 · 한도 12-30 10:34 → **12-28 에 화면을 한 번 본다**) → 응력 셋 (gbstr110 = 436859 · gbstr111 = 436860 · gbstr010 = 436861 · 저절로 · 하나씩) → 010r2 = 436627 (그 뒤에 저절로 · 7 일 · 64 GB · 회수할 때까지 ibb 의 `state_gbrlx010r2` · `input_gbrlx010r2` · `gbrlx010r1_433743` 폴더를 지우지 않는다) · gabia b2o3 사슬 (rx_FB_cfg0015 · 12-24 11:47 시작 · B 자리 k 탐침은 회수 · 판정까지 끝났다) · gabia CPU 에서 Zn 첫 묶음 (12-24 20:33 시작 · 다섯 종 · 랭크 다섯 → 다시 잡기 줄을 드렸다). kgy: pw.x 가 돈다 (12-24 20:31 화면 · Li₂S 띠틈일 것이다 · 화면으로 확인 못 함) · Zn 몫은 바빠서 멈춤 → 걸어 두기 줄. hit2: Zn 첫 묶음 (12-24 20:56 시작 · 한 종 · 랭크 여덟). **✅ 12-24 오후 사용자 답**: **Li₂S** 부피 규칙 비준 (`D-2026-12-24-li2s-stage0-volume-guard` active) · **Zn** 2 단계 열기 + 개정 1 + 기계 넷 · 상한 2 주 비준 (`D-2026-12-24-zn-binder-cluster-amend1` active) · **Ag–C** 는 태영의 다음 회신까지 보류 (🧲 줄 🔔). ⏹ **입계 010 어긋남** 은 계산하지 않고 닫음 (사용자 12-24 15:13 *'이게 진짜 권고면 해도돼'* · `D-2026-12-24-dem-req03-gb-inplane-shift-closed` · 🧱 줄). ✅ Zn 둘째 묶음은 ibb 에서 먼저 시작한다 (사용자 12-24 20:32 *'ibb 먼저 시작'* · `D-2026-12-24-zn-binder-cluster-amend2`). **사용자 답을 기다리는 것 둘** (12-24 밤): ① B₂O₃ 의 B 자리 비교를 '못 가른다' 로 닫을지 (`D-2026-12-24-b2o3-site-dft-closed` 제안 · 권고: 닫는다) ② push 직전에 kb 검사 (`tools/kb_wiki.py lint` · 안에 `tools/litdb/basis.py check`) 를 돌려 오류가 있으면 막는 훅을 하네스에 넣을지 (권고: 넣는다 · 초안은 저장소 밖에서 시험까지 끝났고 저장소에는 안 넣었다). **⏭ 차례**: ① Li₂S: kgy 띠틈 (S0-8) — 사용자가 시작 줄 (`kb/projects/li2s_stage0_s08_kgy_blocks_2026_12_24.md`) → 끝나면 올리기 → G1 판정 (🧪 줄) ② Zn: ✅ ibb 점검 통과 (12-24 18:54 · `kb/projects/zn_step2_ibb_check_2026_12_24.md`) · 첫 묶음 (여덟 종 · `kb/projects/zn_step2_start_lines_2026_12_24.md`) 이 gabia · hit2 에서 돈다 · kgy 걸어 두기 → 셋 다 올라오면 판독 · 둘째 묶음은 열 종을 다 봉인하고 ibb 제출 줄을 드렸다 (`kb/projects/zn_step2b_ibb_lines_2026_12_24.md` · 앞 여섯 종 12-24 밤 · 요오드 네 종을 더한 새 줄 12-25 · 사용자가 붙인다 · 🔋 줄) ③ ✅ gabia k 탐침 회수 · B 자리 판정 (b) 못 가른다 → 마감 비준 대기 (🧪 b2o3 줄) ④ 응력 셋이 다 끝나면 (≈ 12-29 – 30) 올리는 줄 (`kb/projects/dem_req03_stress_jobs_2026_12_23.md` §6 · 110 의 이완은 2 단계 회수 블록으로 먼저) · 010r2 회수 줄 (436627 이 끝나면 · 🧱 줄). 대피 가지 (evac `220390aeb`) 는 지우지도 더 쓰지도 않는다 — 지우려면 사용자에게 묻는다. 원격 줄은 다 본 가지 (friendly) 를 받는다.
- (12-24 낮의 '지금 상태' · 12-24 오후에 밀려남) **지금 상태 — 2026-12-24 (낮)** · **도는 것**: ibb 110 = 436457 (4 장 · 끝 ≈ 12-28 – 29 · 한도 12-30 10:34 → **12-28 에 화면을 한 번 본다**) → 응력 셋 (gbstr110 = 436859 · gbstr111 = 436860 · gbstr010 = 436861 · 저절로 · 하나씩) → 010r2 = 436627 (그 뒤에 저절로 · 7 일 · 64 GB · 회수할 때까지 ibb 의 `state_gbrlx010r2` · `input_gbrlx010r2` · `gbrlx010r1_433743` 폴더를 지우지 않는다) · gabia b2o3 사슬 (rx_FP_cfg0019 · ≤ 12-24 20:50) → B 자리 k 탐침 둘 (사슬 잡이 끝나면 저절로) · 클라우드 Zn 점검 셈 (눈가림 확인 · 아세트산 반지름). kgy GPU 와 hit2 는 비어 있다. **⏭ 사용자 답을 기다리는 것 넷**: ㉠ **Li₂S** — 부피가 1.5 배 밖으로 간 상을 빼는 규칙 (`D-2026-12-24-li2s-stage0-volume-guard` proposed · 비준되면 kgy 시작 줄 하나로 이어 돈다 · 🧪 줄) ㉡ **Zn** — 2 단계를 여는가 · 개정 1 (`D-2026-12-24-zn-binder-cluster-amend1` proposed) · 기계 넷으로 상한 2 주 (🔋 줄 · ibb 보기 줄을 같이 드림) ㉢ **입계 010 어긋남** 카드 (개정 1 · `D-2026-12-23-dem-req03-gb-inplane-shift` proposed) — 반박 GZ 를 먼저 받자고 권고를 바꿨다 (🧱 줄) ㉣ **Ag–C** — 첫 판 좁히기 · 엇갈린 칸 여섯 (🧲 줄). **⏭ 차례**: ① gabia k 탐침이 끝나면 블록 4 (회수) → 판정 (🧪 b2o3 줄) ② 응력 셋이 다 끝나면 (≈ 12-29 – 30) 올리는 줄 (`kb/projects/dem_req03_stress_jobs_2026_12_23.md` §6 · 110 의 이완은 2 단계 회수 블록으로 먼저) · 010r2 회수 줄 (436627 이 끝나면 · 🧱 줄) ③ kgy 차례: Li₂S S0-7 (작은 잡 넷) → 입계 010 어긋남 (비준되면 · 하루에서 이틀) → Ag–C (개정 1 · 비준 뒤). 대피 가지 (evac `220390aeb`) 는 지우지도 더 쓰지도 않는다 — 지우려면 사용자에게 묻는다. 원격 줄은 다 본 가지 (friendly) 를 받는다.
- (12-24 아침의 '지금 상태' · 12-24 낮에 밀려남) **지금 상태 — 2026-12-24** · **도는 것**: ibb 110 = 436457 (4 장 · 끝 ≈ 12-28 – 29 · 한도 12-30 10:34 → **12-28 에 화면을 한 번 본다**) → 응력 셋 (gbstr110 = 436859 · gbstr111 = 436860 · gbstr010 = 436861 · 저절로 · 하나씩) → 010r2 = 436627 (그 뒤에 저절로 · 7 일 · 64 GB 로 맞춤 · 회수할 때까지 ibb 의 `state_gbrlx010r2` · `input_gbrlx010r2` · `gbrlx010r1_433743` 폴더를 지우지 않는다) · 클라우드 Zn 점검 셈 (눈가림 확인 · 아세트산 반지름 · ≈ 12-24 12 시까지) · gabia b2o3 사슬 (rx_FP_cfg0019 · ≤ 12-24 20:50) → B 자리 k 탐침 둘 (12-23 10:46 에 걸림 · 사슬 잡이 끝나면 저절로) · DEM 세션 lab WSL 줄이기. **⏭ 차례**: ① gabia k 탐침이 끝나면 블록 4 (회수) → 판정 (🧪 b2o3 줄) ② Zn: 0 · 1 단계 끝 (1 단계는 기준 밖 · 까닭 찾음 · 아세트산 이온은 실험보다 0.38 eV 세게 붙는다) → **사용자 결정 셋** — 2 단계를 여는가 · 개정 1 (`D-2026-12-24-zn-binder-cluster-amend1` proposed) · 상한 3 주 (🔋 줄) · hit2 는 비어 있다 ③ DEM 03: 111 의 설정 점검이 걸린 까닭을 가렸다 — 대조 잡 `gbxslab` (436754) 이 두 면 다 기준 안 → **설정은 맞고 이완 상태 차이다** (허브 §31) → ✅ 응력 (R4) 잡 셋을 냈다 (12-23 21:04 · 110 바로 뒤) → ⏭ 셋이 다 끝나면 (≈ 12-29 – 30) 올리는 줄을 준다 (`kb/projects/dem_req03_stress_jobs_2026_12_23.md` §6 · 110 의 이완은 2 단계 회수 블록으로 먼저) · 010r2 회수 블록도 준비 끝 (436627 이 끝나면 붙일 줄 · 🧱 줄) ④ **kgy**: Li₂S S0-6 (UMA) 은 끝 · 고르기에서 멈춤 (12-24 09:06 · 이긴 상에 구리 금속) → **사용자가 올리기 줄을 붙인다** → 이긴 상 목록을 보고 결정을 한 번에 묻는다 → S0-7 → G0 판정 (🧪 Li₂S 줄) · GPU 는 비어 있다 ⑤ Ag–C 리튬 확산 (1저자 = 태영 · 확인됨 12-24): 반박 GY 두 회신 다 12-24 = NO-GO → 대조표 끝 → 사용자 답 (좁히기 · 엇갈린 칸 여섯) → 개정 1 → 비준 (🧲 줄) ⑥ 입계 ⓐ (면내 어긋남) 카드 초안 씀 (`D-2026-12-23-dem-req03-gb-inplane-shift` **proposed** · 허브 §32) — 사용자가 설명을 청해 (12-24) 풀어서 다시 묻는다 (kgy 하루 반쯤). 대피 가지 (evac `220390aeb`) 는 지우지도 더 쓰지도 않는다 — 지우려면 사용자에게 묻는다. 원격 줄은 다 본 가지 (friendly) 를 받는다.
- (12-24 새벽의 Zn 배터리 줄 · 12-24 아침에 밀려남) 🔋 **Zn 배터리 (1저자 = 채정 · 계산 쪽 결정 = 사용자 · 12-21 개설)** — 카드 비준됨 (사용자 12-23 *'Zn 카드 전체 승인'* · `D-2026-12-23-zn-binder-cluster` active). ✅ **0 단계 통과** (기준 넷 다) · ⚠ **1 단계는 기준 밖** — 프로판산 이온 교환 ΔE −0.592 eV · 기준 −0.44 ± 0.10 · ✅ 까닭 찾음: 프로그램마다 연속 용매 셈법이 다르다 (논문의 프로그램 NWChem 으로는 −0.502 로 기준 안). 남은 여섯 잡은 hit2 에서 다시 돌고 있다 (12-23 19:41:57 시작 · 세 시간쯤 어림 → **끝난 화면을 기다린다**). 수치와 까닭 = 허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` §2-5. ✅ **12-24 에 준비한 것**: ① 2–6 단계 견적과 줄인 차례 (카드 개정 1 초안 여섯 · 비준 전) `kb/projects/zn_step2_plan_and_cost_2026_12_24.md` — 카드대로면 hit2 로 59 일 · 줄이면 22 – 37 일 · kgy 의 CPU 까지 쓰면 10 – 24 일 ② 시작 구조 훑기 `tools/zn/zn_search.py` · 견적 `tools/zn/zn_cost.py` · 2 단계의 차례를 돌리는 도구 `tools/zn/zn_funnel.py` (개정 1 이 비준되기 전에는 시작하지 않는다) ③ 물속 첫 물 떼기가 문헌보다 컸던 까닭 확인 — 3 분의 2 가 Zn 반지름 (2.10 ↔ 1.39 Å) 하나 · 교환 에너지는 같은 바꿈에 0.07 eV 만 움직인다 (`db/raw/zn_pyscf_check_2026_12_24`) ④ 2일차 페이지 `docs/collab/zn_day02_2026_12_24.html` (웹앱 `/reports/zn-day02`). **⏭**: hit2 가 끝난 화면 → 올리는 줄 (`kb/projects/zn_step0_hit2_block_2026_12_23.md` 세 번째 블록 · 그 전에는 `tools/zn/` 의 zn_collect · zn_orca · zn_starts · watch 를 고치지 않는다 — 시작 줄 · 올리는 줄이 지문을 본다) → I₂ 판독 고침 → 1 단계 판정 기록 → **사용자 결정 셋** (2 단계를 여는가 · 개정 1 · 상한 3 주 · 계획 문서 §6). 채정에게 물을 것: 3 단계 전 — PAA 가 산 그대로인지 Na⁺ 로 중화했는지 · 분자량 · 잰 pH (2일차 페이지에도 적었다) / 6 단계 전 — H 셀 원액의 I₂ : I⁻ 비. 범위 = 교환 · 단계별 탈용매화 · ESP · 요오드종 결합 (2 M ZnSO₄ · 첨가제 없음 · 셀룰로스 산화 처리 안 함 · 허브 §0) · IR/Raman · 투과 장벽 · MD 는 미룸 (취소 아님).
- (12-23 의 Zn 배터리 줄 · 12-24 에 밀려남) 🔋 **Zn 배터리 (1저자 = 채정 · 계산 쪽 결정 = 사용자 · 12-21 개설)** — ⏩ **카드 비준됨 (사용자 12-23 *'Zn 카드 전체 승인'* · 작은 곁 계산 다섯 포함)** · ⏩ **hit2 에서 도는 중 (사용자가 12-23 15:17:31 시작 · 15:30 화면: 프로브 끝 · 0 단계 2/8 · 기체 값은 기준 안 · I₂ 프로브는 계산은 됐고 열화학 표 판독만 안 됨 — 뒤 단계를 안 막음 · 허브 §2-5)** · ✅ **0 단계 통과 (16:47 화면 · 기준 넷 다 · 허브 §2-5)** · ⏸ **hit2 를 세우고 (19:08) 결과를 올렸다 (`9a52db1e0`) → 남은 여섯 잡은 다시 켠 hit2 에서** (사용자 12-23 *'hit2 복귀됐는데 그냥 hit2에서 진행할까?'* · 19:41:57 다시 시작 · kgy 줄은 옛 git 문제를 고쳐 뒀다 — ✅ 점검 통과 (12-23 20:50 · 다섯 잡의 에너지가 hit2 와 1.4 × 10⁻⁹ Eh 안 · 1.4 – 1.8 배 빠름) → 2 단계부터 kgy 의 CPU 도 나눠 쓸 수 있다 · `kb/projects/zn_step0_kgy_block_2026_12_23.md` · 계산은 안 옮겼다) · ⚠ **1 단계는 '멈춤' 이 정해졌다** — 프로판산 이온 교환 ΔE −0.592 eV · 기준 −0.44 ± 0.10 · ✅ **까닭 찾음 (12-23 밤)**: 논문의 프로그램 (NWChem) 으로 우리 구조를 다시 셈하면 −0.502 eV 로 기준 안 · 차 0.09 eV 는 연속 용매의 정전기 셈법 차 (허브 §2-5 · `db/raw/zn_nwchem_check_2026_12_23`) · 작은 계산 일곱은 필요 없어짐 · ⏭ hit2 의 나머지가 끝나면 2 단계를 여는 결정 (문턱 0.05 → 0.10 eV 개정 · 견적과 함께) 을 사용자에게 묻는다 · ⏩ 기계를 gabia → hit2 로 바꿈 (사용자 12-23 *'cpu 관련해서는 hit2가 비니까 거기서 진행하면 좋을거 같은데 ram사양도 좋고'*) (`kb/projects/zn_step0_hit2_block_2026_12_23.md` · ORCA 를 kgy 에서 옮기고 바로 시작 · gabia 블록은 돌리지 않는다). 범위 = 채정 답 12-23: 교환 · 단계별 탈용매화 · ESP · 요오드종 결합 넷 · 2 M ZnSO₄ 첨가제 없음 (I⁺ 조건 아님) · 셀룰로스 산화 처리 안 함 (허브 §0 원문) · IR/Raman · 투과 장벽 · MD 는 미룸 (취소 아님). ① 카드 `db/properties/zn_binder_cluster_estimand_2026_12_23.json` (`D-2026-12-23-zn-binder-cluster` **active** · 카드 파일은 승인한 판 그대로) · 2–6 단계 상한은 0 단계 실측 뒤 견적과 함께. ② 입력 `db/inputs/zn_binder_cluster_2026_12_23/` (시작 구조 19 · 잡 22 = 프로브 5 · 0 단계 8 · 1 단계 9 · 봉인 `8fd411c239ec31b7`) · 도구 `tools/zn/` (zn_starts · zn_orca · watch_zn_gabia · zn_draw). ③ gabia **CPU ORCA** 블록 + watch 한 줄 = `kb/projects/zn_step0_gabia_block_2026_12_23.md` (지문 `6eb368eb3e278f3c` · 러너가 원장에서 비준 · 카드 해시를 확인한다 · 도는 GPU 체인 옆에서 돈다) — 프로브가 ORCA 문법 (SMD18 · B3LYP/G · SMD 해석 헤시안) 을 먼저 보고 안 되면 멈춘다. ④ 1일차 페이지 `docs/collab/zn_day01_2026_12_23.html` (웹앱 `/reports/zn-day01` · 캠페인 줄 `/zn`) · 설계 안내 페이지도 12-23 범위로 고침. ⏭ 블록 → 0 단계 판정 (배위수 6 · Zn–O · 첫 물 떼기) → 통과하면 1 단계 (문헌 −0.44 eV 되살리기) → 그 실측으로 2–6 단계 견적 → 2일차 페이지. 채정에게 물을 것 (그 계산 앞에서): 3 단계 전 — PAA 가 산 그대로인지 Na⁺ 로 중화했는지 · 분자량 · 잰 pH / 6 단계 전 — H 셀 원액의 I₂ : I⁻ 비. 앞 기록: 요청 PPT 4 장 판독 · 허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` (바뀐 곳 §2-3 · §2-4) · litdb 37 편 (`litdb/INDEX_ZN.md` · `comparison_vs_ours_Zn.md`).
- (12-22 복귀 ~ 12-23 오후의 '지금 상태' 머리 · 12-23 저녁에 밀려남) **지금 상태 — 2026-12-22 (🏠 본 세션 복귀 끝 · evac `220390aeb` 를 friendly 로 ff-only (381 커밋) · push `d30d637c4..220390aeb` · 검사 다 통과: index 852 그대로 · lint 0 · reviews INDEX 그대로 · 결정 258 · 규약 0 · litdb 색인 rc 0 · 웹앱 719 통과 · 1 건너뜀 · 누출 665 줄 = 알려진 가짜 꼴만 · evac 는 지우지도 더 쓰지도 않음 (원격 블록 지문 · GV 때 friendly 로) · 대피 가지에서 더 받을 것 없음 (복귀 카드가 가리킨 파일 · 블록 지문 셋 · 12-13 – 12-21 결정 11 건 다 있음))** · ⏩ **12-22 04:10 사용자 화면 셋**: ibb 433743 (010r1) RUNNING 22:18 · 111 (412183) 4/4 · 보존 ✅ · kgy S0-5 기록 4/6 · NEB_CuI_noCI 도는 중 · GPU ≈ 65.11 / 150 h · gabia B 자리 r3 167/200 걸음 · ⚠ B 자리 상한 500 GPU-h 넘음 (≈ 593 · 런로그 `gabia_단계2_진행_2026_12_22_0410`) → ✅ **사용자 결정 04:33 *'그냥 놔두면 안되는거야?'* = 개정 6 (상한 650 · r3 그대로 · `D-2026-12-22-b2o3-site-dft-amend6-cap650`)** · r3 168/200 · 늦어도 ≈ 12-23 23:30 끝 → 사슬 자동 시작 · ✅ **GU 두 회신 · 대조표 끝 12-22** (Codex 조건부 GO · agy ⚑보조 NO-GO — P1 열 갈래 다 재현 · 우리 원시 파일 2,469 개에서 나온 것은 CR 진행 줄 (다른 캠페인 로그 50 개) 하나뿐 · 나머지 아홉은 0 · 지금 push 블록은 쓰지 않는다 · §5 조건부 GO · V1 런 그대로 보존 · `kb/reviews/claude_GU_reconcile_dem03_gt_fix_bundle_2026_12_22.md`) · ✅ **사용자 답 12-22 *'모두 권고대로 진행'*** (① 회수 검사를 좁힌 계약으로 — 12-21 '서식 목록' (GT ①) 을 대신함 ② 로컬 회수는 지금 블록으로 먼저 · push 는 고친 블록 — '작은 GV 뒤 회수' 순서를 대신함 ③ 엇갈린 넷 다 고침) → **로컬 회수 한 줄 둘 넘김** (111 ibb 412183 · θ V1 kgy · 판 39c993af3 고정 · push 안 함) ✅ **θ V1 로컬 회수 끝** (kgy · 13 파일 · 누출 0 · 봉인 = 카드 · `ID=20261221_063048` · `DG=af06dd41…` · 커밋 `04fd7bcb7` · push 는 GV 블록으로 · 값 안 봄) · ✅ **111 로컬 회수 끝** (ibb 412183 · 29 파일 · 영수증 4 · 누출 0 · `D=14f6edd9…` · 커밋 `a9e89cc02`) ✅ **GV 2 단계 몫 끝** (`847b01745` · 회수 `31e07e2d44790a0e` · push `f8f44d03466603b7` · 시험 다시 돌림 357 · 79 · 16 다 통과) ✅ **111 '보기만' 통과** (ibb · 사용자 12-22 · 로그 95 줄 · 파일 12 개 · push 0 번) · ✅ **GV θ 몫 끝** (`1d41826ff` · 회수 `3653a2b472a84b68` · push `0d22dd450a64a2eb` · 판정 `fd6ab14db1e8c64b` · 시험 461) ✅ **Codex GV 회신 12-22** (전송 NO-GO · 새 로컬 회수 θ GO · 2 단계 조건부 · §5 조건부 · 기존 로컬 회수본은 그대로 · `kb/reviews/codex_GV_reply_dem03_narrowed_contract_2026_12_22.md` · 우리 재현 일곱 가지 다 맞음 `kb/reviews/claude_GV_repro_2026_12_22/README.md`) ✅ **agy GV 회신 · 대조표 · 고친 블록 합침 12-23** (`kb/reviews/claude_GV_reconcile_dem03_narrowed_contract_2026_12_23.md` · 새 지문 push 2 단계 `78c4a5c14fc4cda2` · θ `a194cfe36418f48e` · 새 회수 `9d7cc7e9c4df30de` · `645a87286bf7c05f`) ✅ **셋 다 저장소에 올라옴 12-23** — 111 `a107fb470` · θ V1 `746b9e291` · 010r1 `f1ceedc5d` (내용 지문은 허브 12-23 줄) · ✅ **θ V1 판정 = 통과** (① · ② · 값의 자리는 θ 카드 `V1_판정`) → 입계 ⓐ 카드 초안을 쓸 수 있다 (사용자 12-21 *'V1 뒤 카드 초안'*) · ✅ **사용자 12-23 *'권고대로'*** (둘 · 결과 전): 장마다 메모리 23 GB 는 시작 전 어림에만 쓰고 정상으로 끝난 잡의 실측은 기록만 (`D-2026-12-23-dem-req03-stage2-r0-measured-peak-record-only`) · 010 두 번째 잇기 설정 비준 (`…-amend3-second-continuation` active) ⏭ 판독기에 두 규칙을 넣고 시험 → 그 뒤에 111 판독 (W 는 파일에만) · 우주 HTCS 카드 초안 ✅ (12-22 · proposed · 🚀 우주 · HTCS 줄) → 반박 GW ✅ (두 곳 다 NO-GO · 대조표 끝 · ✅ 사용자 답 여덟 12-22 다 권고대로) → **카드 개정 1 ✅ (12-22)** → 라벨 논문 다섯 ✅ (듀엣 12-22 · 여섯 편 다 확인) → **카드 개정 2 ✅** (`3b889b39f` · Ca 녹음 · Ga 미정 · 질문을 좁힘) → 재확인 GX: ✅ Codex 회신 12-22 (**조건부 GO** · 우리 재현 끝 — 지적 다 맞음 · Ca 미정 · Ga 거의 안 녹음) · ✅ agy 회신 · 대조표 · 사용자 답 여섯 (*'HTCS 모두 권고대로'* 12-23) → 라벨 문헌 찾기 ✅ (12-23 · 여는 조건 안 참) → 논문 다섯 (듀엣) → 개정 3 또는 닫는 기록 (자세히는 🚀 우주 · HTCS 줄) · ✅ **433743 (010r1) 끝 12-23** — sacct FAILED 4:0 · 2-02:51:34 (rc 4 = 다 돌았지만 완료 검사 실패 · 카드 R1 두 번째 걸림 — 49 번째 SCF 가 300 반복 안에 수렴 못 함 · 힘은 내려가던 중 0.0069 Ry/Bohr) · 보존 ✅ (18 파일 · 4.0 M · tar `ba8ed80a0af30408…`) → ✅ **사용자 12-23 *'110 기존꺼 이어서 할 수 있게 처리해놔'*** = 110 다음에 010 을 이어 돌릴 준비 (막힌 까닭 = QE 가 SCF 문턱을 1e-10 대로 자동으로 조임 · 카드 문턱 1e-8 은 넘었었다) → ✅ **사용자 12-23 *'010은 그럼 dependency로 걸어놔줘'* · *'그리고 time limit 걸지마'*** → **제출 줄 준비 끝** (`kb/projects/dem_req03_gbrlx010r2_submit_2026_12_23.md` §1 · 110 뒤 자동 시작 · 시간 한도 = 파티션 최대 14 일 · 3 장 · 도구 `tools/wad/gb_relax_rerun2.py` · `tools/wad/submit_gbrlx010r2_ibb.sh` · 이어받기는 진짜 QE 7.4 작은 모형으로 확인) · 설정 (upscale 1 · β 0.2 · SCF 상한 500 · 재시작) 은 비준됨 (위) · ✅ **제출 = 잡 436627** (12-23 · 110 뒤에 대기 중 · 3 장 · 한도 14 일) — 대기하는 동안 ibb 의 `state_gbrlx010r2` · `gbrlx010r1_433743` 폴더를 지우지 않는다 · ✅ **110 제출 = 436457** (12-23 10:34:55 KST · gpu03 · 4 장 · `OK110=1`) — 14:04 화면: 01 · 02 끝 · 03 도는 중 · 장마다 최대 23.39 / 24 GB (무거운 두 단계 가운데 02 는 넘겼다 · 남은 고비 04) · S0-5 END → 회수 (블록 새 지문 `d2517a4e9d0cb462` · 본 가지로) → G0 · ✅ 듀엣 litdb 끝 (Zn 26 편 · 아지로다이트 6 편) · ✅ Zn 설계 안내 페이지 보강 (🔋 줄).
- (12-21 복귀 준비의 '지금 상태' 머리 · 12-22 본 세션 복귀로 밀려남) **지금 상태 — 2026-12-21 (🧭 복귀 준비 끝 · 복귀 카드 `kb/projects/handoff_2026_12_21_return_to_origin.md` (§0 = 본 세션 프롬프트) · friendly 끝 `d30d637c4` (speech-coach 28 커밋) 를 evac 에 --no-ff 로 합침 · 충돌 0 · 본 세션은 ff-only · 대피 기록 = `kb/projects/handoff_2026_12_16_evacuation.md` §5)** · ✅ **GL 고친 묶음 반입** (A 4 + B 1 커밋 · `git am` 깨끗) · 시험 18 묶음 = 에이전트 수 (환경 차이 셋 · 허브 §28-5) · θ V1 kgy 핀 다시 (`--check` rc 0) · 원격 블록 가지 = evac (대피 동안 · Li₂S S0 · 회수 v2 · 제출 v2 · 010r1 · θ V1 kgy) · ✅ **402147 바이트 대조 같음 → r1 발급 · 커밋 `951ee1440`** (010r1 제출은 111 이 큐를 떠난 뒤) · ✅ **전수 변이 끝** (블록 하네스 전원 빨강 · θ 드라이버 196/204 = 알려진 8 · grs 2,237 → 빨강 1,829 · 초록 408 = 에이전트 수 · 고친 줄 초록 0 · 허브 §28-5) · ✅ **GM 회신 반입** (사용자 12-17 *'codex 리뷰만'* · 처분표 `kb/reviews/claude_GM_reconcile_dem03_gl_fix_bundle_2026_12_17.md` · `dbd6e9cf4`) · `TUSER=kgy` 그대로 (사용자 *'권고대로'*) · ✅ **고친 묶음 GN-A · GN-B 합침** (`489410e4b` · `79012be76` · θ 핀 다시 `95a8042ff` · kgy 제한 갈래 ≤ 30 % = 사용자 12-17) · 시험 다 통과 · ✅ **GN 회신 반입** (Codex · (i) 회수 자동 push NO-GO — 111 은 현장 보존만 · (ii) 판독 GO · (iii) 010r1 · 110 순차 제출 GO · (iv) θ NO-GO · P1 셋 · 처분표 `kb/reviews/claude_GN_reconcile_dem03_gm_fix_bundle_2026_12_17.md`) → ✅ **GP 합침** (GP-A `a12a0a2a2` · GP-B `6dc518745` · θ 핀 `5c183ed80` · 시험 다 통과) → ✅ **GP 회신 반입** (Codex · (i) 회수 자동 push NO-GO — 111 보존만 · (ii) 판독 GO · (iii) 010r1 · 110 GO · (iv) θ `--check` · `--run` GO · §4 NO-GO · 처분표 `kb/reviews/claude_GP_reconcile_dem03_gn_fix_bundle_2026_12_17.md`) → ⏳ **GQ 고친 묶음** (사용자 12-17 *'GQ 만들고 재확인'*) — ✅ GQ-A 합침 `48c010d9d` (회수 v2 · 지문 `8bc2dbb6ca3879dc` · 시험 215/215 · 변이 192/192) · ✅ GQ-B 합침 `048f7bfec` (θ §4 · §5 · 실행기 NUL · V1 지문 §2 `ab64fe817a5c6456` · §4 `cb1b3451ff1ffb14` · §5 `7d2330270cf7c9ac` · 시험 다 통과 · 변이 블록 261 · 실행기 132 · 생성기 23 · 감시 43 빨강 · 드라이버 212/220 = 알려진 초록 8) · ✅ GP 판 grs 전수 변이 끝 (2,283 → 빨강 1,884 · 초록 399 · GL 판 대비 새 초록 0) · ⏭ **GQ 요청서** (`kb/reviews/codex_GQ_prompt_dem03_gp_fix_bundle_2026_12_17.md` · 코드 `048f7bfec`) — 사용자 12-18 *'둘 다 권고대로'* (§3 한계 셋 받아들임) → ✅ **GQ 회신** (Codex 12-18 · (i) 회수 자동 push NO-GO · 111 보존 GO · (iv) §2 `--check` GO · **현재 판 `--run` NO-GO** · §4 NO-GO · §5 GO · P1 셋 = GPU 판독 실패 · 2 단계 숫자 라벨 + 강조 · θ 단일 밑줄 · 처분표 `kb/reviews/claude_GQ_reconcile_dem03_gp_fix_bundle_2026_12_18.md`) → ✅ 사용자 12-18 *'셋 다 권고대로'* → ▶ **GR** (✅ GR-A 합침 `5c85445af` · 회수 v2 지문 `a93de97bf362ce7f` · 시험 251/251 · 변이 225/225 / ✅ GR-B 합침 `7aa627448` · V1 지문 §2 `13f7a135d831f350` · §4 `4f98bba2429ac494` · §5 `2fa049b190c25325` · 합친 판 θ 시험 다 통과 · 변이 블록 287 · 생성기 32 빨강 · 실행기 변이 도는 중) → ✅ **GR 회신** (Codex 12-18 · (i) 회수 자동 push NO-GO · (iv) §2 `--check` GO · **`--run` 조건부 GO** (판독기 두 줄 + 재핀 + 무효 봉인 확인 + GPU 반납 확인 → V1 한 번) · §4 NO-GO · §5 GO · 처분표 `kb/reviews/claude_GR_reconcile_dem03_gq_fix_bundle_2026_12_18.md`) · ✅ **사용자 12-18 *'둘 다 권고대로'* → GS-0 반영** (실행기 판독기 두 줄 · 음성 시험 · 핀 다시 · V1 지문 §2 `64cada50fa499a28` · 실행기 V1 회수까지 얼림 · 실행기 변이 143/143 빨강) · GS-A 합침 `59951c6b1` (회수 v2 지문 `ba381f6618699818`) · GS-B 합침 `d29905e33` (θ §2 `8898735de0c87dba` · §4 `31fd940679720221` · §5 `9a5819908f2797a4` · 합친 판 블록 374 · 빈 HOME 374 · 생성기 52 · 실행기 200 · 변이 블록 348 · 생성기 36) · GS 요청서 `kb/reviews/codex_GS_prompt_dem03_gr_fix_bundle_2026_12_18.md` (V1 뒤 보냄 · **반박 두 곳 다시 — Codex · agy 같은 프롬프트** · 사용자 12-21 *'agy 돌아와서 반박에 agy 써도 돼'* · GM–GR 의 Codex 한 곳 예외 끝) · ✅ **ibb 412183 (111) 끝 12-21** (sacct COMPLETED 3-11:26:40 · RC=0 · WALL_S 300393 · 단계 수렴 4/4 · R0 통과 · GPU 최대 21.0/24 GB) → ✅ **111 현장 보존 12-21** (블록 `845c7f4960b92b87` · `~/work/preserve/gbrlx111_412183_20261220T204907Z.tar` · 파일 29 · 뺀 것 없음 · 12 M · tar sha256 `ca2eb20cf5cd68e3…` · 파일 지문 대조 통과 · 읽기 전용 · 전송 없음) → ✅ **010r1 제출 12-21 · 잡 433743** (블록 `48255005215b2b79` · gpu03 · 3 장 · R0 NGPU 3 · 장마다 16.94 ≤ 23 GB 통과 · 시작 실측 14.2 GB/장 · 단계 02_open_relax_r1 진행 · 한도 7 일) → ⏭ 433743 이 큐를 떠난 뒤 110 (`6a5695e56e9ca49c` · `OK110=1`) (ibb 는 01-02 까지 — 110 은 늦어도 12-29 쯤) · 회수는 GS 뒤 · ⚠ **Li₂S S0-5 멈춤 (J) 12-20 17:56:33** (GPU 문 6 시간 안 빔 — 다른 잡 · 잡 3/6 기록 ok (EP_Zr_final · EP_CuI_final · NEB_Zr_noCI) · 50.57/150 GPU-h · 12-21 PAUSE_NOW 는 쓰이지 않음 · 러너가 다시 붙일 때 지움) → 12-21 06 시 확인 블록 ✅ (S0-5 STOP · 우리 QE 0 · 무효 봉인 일치 · 09:07 실패 기록만) 이지만 **GPU 표본 4,152 MiB · 사용률 62–65 % ⚠** (다른 잡 — S0-5 를 6 시간 막은 것과 같은 꼴 · 실행기 문 30 % 를 못 넘어 §2 는 아직 안 붙임) → 우리 프로세스 없음 확인 (남의 계정 잡) → ✅ **사용자 12-21 'V1 한 번 사용률 조건 뺌'** (결정 `D-2026-12-21-dem-req03-gb-theta-uma-amend6-v1-util-gate-off` active · 카드 ⏩ 개정 6 · 실행기 UTIL_MAX 30 → 100 · `e26c1da775374e9c` · 메모리 ≤ 8,000 MiB · 나머지 검사 그대로 · 실행기 201/201 · 블록 376/376 · 생성기 52/52 · 확인 블록 34/34 · 문턱 변이 50/50 빨강) → ✅ **V1 런 12-21 06:30:48–06:31:40 · `gbthv1_20261221_063048`** (새 §2 `c382d2de11c1db4e` · RC 0 · 52 s · 단일점 15/15 · 봉인 sha256 `c59dcf82fdcb721574058a0197114904a5fdde5d104083d0cbb9983994a82b62` (사용자 cat 12-21 · 카드 'V1_기록_봉인' 에 먼저 적음) · 제한 갈래 ✓ 2 번 · GPU 카드 최대 5.7 GB · 사용률 최대 61 % · 값 안 봄) → ✅ **Codex GS 회신 12-21** (`kb/reviews/codex_GS_reply_dem03_gr_fix_bundle_2026_12_21.md` · 증거 44 · (i) 회수 v2 자동 push NO-GO · (iv-a) θ §4 회수 자동 push NO-GO · (iv-b) §5 v1-judge GO · (iv-c) V1 에 쓴 §2 · 개정 6 GO · **V1 실행 보존 · 다시 안 돌림** · P0 없음 · P1 셋 = 코드 표시 · 밑줄 · 보이지 않는 태그 조합 (두 회수기) / 링크 제목 중첩 · 정규화 순서 (θ §4) / 읽을 수 없는 과거 봉인 폴더를 없음으로 셈 (확인 블록 · §2 · §4 · 실행기)) → ✅ **agy GS 회신 12-21** (`kb/reviews/agy_GS_reply_dem03_gr_fix_bundle_2026_12_21.md` · 판정 넷 일치 · P1 8) → ✅ **처분표** `kb/reviews/claude_GS_reconcile_dem03_gr_fix_bundle_2026_12_21.md` (두 회신 P1 반례 우리 재현 — θ §4 25 꼴 · 2 단계 27 꼴 통과) → ✅ 사용자 12-21 *'셋 다 권고대로'* → ✅ **고친 묶음 GT** (GT-A 합침 `5f530bce5` · 회수 v2 지문 `7564d9a086718064` · 504/504 · 변이 385/385 / GT-B 합침 `484fad117` · θ §2 `781839b5a3a2d80c` · §4 `f126e98aca496fec` · §5 그대로 · 확인 블록 `899dd027ce9b9245` · 실행기 · `CODE_SHA` 그대로 · 블록 422 · 변이 초록 8 은 시험 파일 고쳐 빨강 (`bd8e7d0cf`) · 우리 재현 62 꼴 다 멈춤) → ✅ **GT 두 곳 재확인** (요청서 `kb/reviews/codex_GT_prompt_dem03_gs_fix_bundle_2026_12_21.md` · 회신 둘 12-21 · 자동 push (i) · (iv-a) 둘 다 NO-GO · §5 Codex 조건부 GO (등록 쌍 직접 대조) · agy GO · V1 보존 · 두 곳 다 '자동 push 떼고 확인 뒤 회수' 조건부 GO · 우리 재현 Codex 8 · agy 34 꼴 다 재현) → **처분표** `kb/reviews/claude_GT_reconcile_dem03_gs_fix_bundle_2026_12_21.md` → ✅ 사용자 12-21 *'셋 다 권고대로'* (회수 길 = 자동 push 떼고 서식 목록 확인 뒤 같은 내용만 push · §4 · §5 등록 쌍 직접 대조 · 짧은 GU 두 곳 뒤 회수) → ✅ **고친 묶음 GU 합침** (GU-A `5938a6584` · 회수 v2 지문 `b940f561ac8b974b` · 새 push 블록 `b0903319a929267e` · GU-B `67fadd9e5` · θ §2 `801c2c20fc9261da` · §4 `e266b90ee3ed8ac8` · 새 §4-1 push `c0e6cc973a3afdec` · §5 `86ec08ab97ef187c` · 확인 블록 · 실행기 · CODE_SHA 그대로 · 합친 트리 기준 시험 다 통과 — 2 단계 602 · 16 · 79 · 168 (3.11 · 3.12) · θ 블록 487 · 확인 74 · 실행기 201 · 생성기 81 · 핀 `--check` rc 0) → ⚠ 서식 규칙 갈림 (GT 반례: 2 단계만 3,162 줄) → ✅ 사용자 12-21 *'θ 맞추고 GU'* → ✅ **GU-C 합침** `a267d11e3` (θ §4 `2f4e2bc8dea73e93` · 2 단계만 0 줄 · θ 블록 491 · θ 블록 전수 변이 493/493 (첫 판 492 — f94 시험에 1 초 틈 뒤 7/7) · 실데이터 36,108 항목 — `.cif` 밑줄 강조 14,880 새로) → ✅ **GU 두 곳에 보냄** (12-21 · 사용자 · 같은 글 · 요청서 `kb/reviews/codex_GU_prompt_dem03_gt_fix_bundle_2026_12_21.md` · 리뷰 대상 `7c8400ae7`) → ✅ **Codex GU 회신** (12-21 · `kb/reviews/codex_GU_reply_dem03_gt_fix_bundle_2026_12_21.md` · (i) · (iv-a) · (iv-b) 다 조건부 GO — 로컬 회수 GO · 지금 목록만 보고 push NO-GO · P1 둘: 서식 목록이 비는 반례 (이메일 자동 링크 · 제목에 `\"` 든 참조 정의 — 이 세션 재현 같음) · 보기 명령 누락 (2 단계 200 줄 · 가변 ref · θ CR/ESC) · P2 둘 · P3) → ⏭ agy 회신 기다림 → 대조표 → 회수 · 🧭 **입계 범위 재검토** (12-21 · 허브 §29 · Xie 셋 = Σ1 · 입방 {110} · {110} · {100} · 혼합면 {110}|{100} 은 CSL 없음 · 어느 카드에도 없음 · 그림 `docs/figures/dem_req03_gb/`) → 사용자 *'V1 뒤 카드 초안'* (검증 ⓐ 같은 셀 병진 훑기 · 실행은 GO 뒤) · 사용자 12-21 *'다 권고대로'* — GU 는 agy 회신 기다려 대조 → 작은 GV (P1-1 · P1-2 · P2-1) 뒤 회수 → 회수 · 회수 §4 는 그 뒤 · V1 끝 화면 → ✅ S0-5 12-21 13:37 다시 시작 (같은 블록 `f70078e5d6c0692f` · GPU 3906 MiB/12 % · `NEB_Zr_CI` 부터 · 쓴 GPU ≈ 50.57/150 h — watch 첫 화면의 125 h 는 옛 `cur.txt` 착시) · (옛 순서: S0-5 지금 멈춤 → 확인 블록 (`9d8313824698848b` · `kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md`) → V1 한 번 → S0-5 다시 · GS 에이전트 둘 → Codex 재확인 · 그 뒤 ⏭ GS-0 (실행 길) · GS (회수기) (사용자) · 09:11 런 **무효** (결정 `D-2026-12-18-dem-req03-gb-theta-uma-amend5-v1-void-run` · 봉인 `a574dc3a…` · 값 안 봄) → GR 판으로 다시 · kgy = S0-5 지금 · θ V1 = S0-4 끝난 뒤 · S0-5 전 (사용자) · 지금 열린 길 = 111 보존 → 010r1 → 110 · ✅ **Li₂S S0 끝** (kgy END 12-16 23:40:48 · S0-1 · S0-2 기준 채움 · G0 숫자 판정은 S0-4 · S0-5 뒤) → ✅ **회수 끝 `ecfd249bb`** (evac · 72 파일 · 누출 0 · 판독 = Li₂S 허브 S0 절 '⏩ 12-17') · ✅ **S0-3 끝 · 회수 `92ae662cc`** (kgy END 12-17 17:38 · 15/15 · 실패 0 · 표지 0 · 기준 채움 · G0 ⑥ 고르기 됨 · 판독 = Li₂S 허브 S0 절) → ✅ **S0-4 · S0-5 블록 준비** (합침 `257614d30` · 결정 `D-2026-12-17-li2s-cathode-doping-amend2-stage0-gpuh` = CAP 40 · 150 GPU-h · 끝점 공유 · S0-4 지금 → S0-5) → ✅ **S0-4 끝 · 회수 `6654402f1`** (kgy END 12-18 01:12:41 · 이완 4/4 ok · 실패 0 · 표지 0 · 쓴 GPU 2.01 h / 40 · 기준 여기서 다시 봄 · 누출 0 · 판독 = Li₂S 허브 S0 절 '⏩ 12-18') → ⚠ θ V1 두 번 (09:07 런 = 시작 때 GPU 문턱 멈춤 · 표본 31 % · 봉인 없음 / 09:11 런 `gbthv1_20261218_091154` = RC 0 · 단일점 15/15 · 봉인 `a574dc3a9fa1f7ee…` · 값 안 봄 · kgy 보존 — Codex GQ 가 '--run NO-GO' 한 판으로 돎 · 사용자 12-18 **무효** · GR 판으로 다시) → ▶ **S0-5 도는 중** (kgy · 12-18 09:21 KST J · 첫 잡 EP_Zr_final · 블록 `f70078e5d6c0692f` · 보통 ≈ 3.6 일 · 상한 150 GPU-h · θ 재실행은 GR 재확인 뒤 S0-5 '잠깐 멈춤' 으로) · S0-6 · E4 nscf 는 G0 뒤 · ⏭ 1 단계 UMA 상한 개정 (사용자) · 보충 변이 · θ V1 `--check` · `--run` 은 GP (iv) GO → S0-4 끝난 뒤 · S0-5 전 (사용자 12-17 · 결과는 kgy 보존) · ⚠ §2 가 GQ-B 로 바뀜 (실행기 NUL 거부만 · 옛 §2 로 돌리면 새 §4 가 실행기 핀에서 멈춤) · 사용자 12-18: S0-4 끝나면 **새 §2 로 바로** (GQ 회신 안 기다림) · §4 회수 · `v1-judge` 는 GQ 재확인 뒤 · ibb 111 (`412183`) 도는 중 — 큐를 떠나면 현장 보존 블록만 (`kb/projects/dem_req03_gbrlx111_preserve_block_2026_12_17.md` · 전송 없음) · 회수는 GQ 재확인 뒤 (GP (i) 자동 push NO-GO · 사용자 12-17 *'ㅇㅇ'*) · 010r1 제출은 111 이 큐를 떠나고 큐 판별 고침 (GN-A) 뒤 · ⛔ 2 단계 W · ΔW · σ̄ 수치 비노출 · 처음에 `main` 으로 잘못 올렸다가 되돌림 (카드 §5).
- (12-16 대피 직전의 '지금 상태' 머리 · 12-17 서브에서 밀려남) **지금 상태 — 2026-12-16 (🚚 대피 — 서브 브랜치로 · 인계 카드 `kb/projects/handoff_2026_12_16_evacuation.md` §0 · GL 고친 묶음 A · B 끝 → 패치로 인계 (검토 전) · DEM 03 GL 질문 넷 권고대로 · 010r1 개정 ① 비준 · Li₂S 0 단계 매니페스트 봉인)** · ✅ **GL 회신 둘 반입** — Codex `kb/reviews/codex_GL_reply_dem03_gb_rerun_theta_kgy_2026_12_16.md` (증거 20/20) · agy ⚑보조 `agy_GL_reply_…` (붙인 글) → 대조표 `kb/reviews/claude_GL_reconcile_dem03_gb_rerun_theta_kgy_2026_12_16.md` · **B6 둘 다 도달 불가 → 개정 1 (dict 겉포장) 유지 조건 충족** · 회수 블록 둘 (2 단계 회수 v2 · V1 kgy §4) 은 둘 다 **고치기 전 사용 금지** · ✅ **사용자 답 12-16 밤 *'ㅇㅇ'* = 질문 넷 다 권고대로** (대조표 §5 · 허브 §28-4) → ▶ 고친 묶음 둘 **끝** (㉮ 2 단계 회수 · 제출 쪽 = 에이전트 A 4 커밋 · ㉯ θ V1 kgy 쪽 = 에이전트 B 1 커밋) → **패치로 `kb/projects/handoff_2026_12_16/` (검토 전 · A → B 순서로 깨끗이 붙음 · 핀 다시 쓰면 grs 두 줄)** → 서브 세션이 얹기 · 검토 · 전수 변이 · 핀 다시 · 402147 바이트 대조 (에이전트 A 가 이미 같음 확인) · 111 이 끝나기 전에 회수 v2 준비 → 다시 리뷰 (GM) 받을지 묻기 · 🚚 **12-16 밤 대피** — friendly 세션 토큰 소진 → 서브 브랜치 (대피 동안 우리는 friendly 에 안 쓴다 · 발표 교정 앱 세션 커밋은 들어올 수 있다 · 복귀는 카드 ■6) · ▶ **111 = ibb 412183 RUNNING** (gpu03 · 사용자 watch 12-16 22:16:15 에 4:25:33 ⇒ 시작 ≈ 17:51 · 예상 12-18 08:11 보다 일찍) · ⚠ 그 watch 는 옛 잡 402147 (12-15 회수 끝 · FAILED 4:0 = EXIT 정지) 을 보고 있었다 → 412183 감시 줄 (KIND="입계 이완" VERDICT=gates) 을 줌 · 첫 111 화면 받으면 단계 · 장마다 GPU 메모리 확인 · ⏸ **010r1** — ✅ 결과 전 개정 ① 비준 `D-2026-12-16-dem-req03-gbrlx010-rerun-r1-amend2-legacy-parent` (예외 = 402147 02 좌표만 · 01 = 기존 증거 수준 표시 · R7 · R8 고친 뒤 r1 입력 · 바이트 다르면 묻기 · `rerun_ledger.json` 동반) · 고친 묶음 뒤 · 111 이 큐에서 빠진 뒤에만 (둘 다 `~/work/wt_gbsep`) · 110 은 ibb 끝 (01-02) 전 자리 없음 · ⏸ **θ V1 (kgy)** — 고친 묶음 ㉯ · 핀 다시 뒤 `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md` §2 (§4 회수는 고친 판으로) · 412113 은 다시 내지 않는다 · 📦 **Li₂S 도핑 0 단계** — ✅ **B (kgy) 12-16 끝** (`92b440808` · ⑤ 고침 뒤 통과 · UMA 이완 걸음 0 = 10-09 DFT 셀이 이미 문턱 안 · 원자료 4 · 해시 4/4 · 누출 0) · ✅ **A (gabia) 12-16 끝** (첫 런 ⑤ SSH 끊김 → tmux 재실행 `== 끝` · 푸시만 다시 → `951d6ceae` · 해시 1865 + PP 6 · 누출 0 · ⑥ mp-1153 → mp-1153 · 새 꼴 id 0) · ⚠ **mp-fill 시험 (사본) 막힘 = 도구 쪽** (MP 괄호 화학식 `Li(TaS2)2` · `Li7(Cu6S5)2` 등 6 개를 엄격 파서가 공용 파서와 같은 답일 때만 받았다) → ✅ **12-16 고침** `eeb5c9d46` (`li2s_screen.py` 9fd9ca0d → 49cc63fa · 엄격 파서만 쓴다 · 소수 · 0 · 빈 괄호 · 짝 안 맞는 괄호 거부 그대로 · 공용 파서 그대로 · selftest 158/158 · 블록 하네스 36/36 (가짜 MP 에 `Li(ZrS2)2` · 같은 입력에서 옛 판은 gabia 와 같은 줄로 막힘 확인) · 세 블록 지문 새 판 · 블록 A 꺼내기 지문 53e074d8) · 실제 gabia 사본 재현 = 옛 판 rc 2 (괄호 여섯) · 새 판 rc 0 · ✅ 변이 MP 관련 41/41 빨강 (12-16 · 괄호 넷 포함) · ⏳ 나머지 309 봉인 뒤 도는 중 (초록이면 시험부터 고치고 봉인 검사 길이면 고친 도구로 봉인 다시 검증) — 첫 묶음 45: 빨강 43 · 초록 2 (G0 ① 문턱 · FH P0-2 좌표 · 판독 문 · 봉인 그대로) → 시험 두 개 더함 (도구 d0292a02 · 160/160 · 두 변이 빨강 재확인) · 조각 4–27 남음 · ✅ **L1 12-16 끝** ('봉인 가능' · 매니페스트 814bde23 → 740b249a) · ✅ **L2 봉인 12-16** (사용자 *'권고대로 봉인해'* · 좁은 반박 없이 = 변이 + 실제 재현으로 갈음 · 봉인 0ddb3b2d… · 파일 6c2a0c33… · 카드 5d3209d3 그대로) · ⚠ 1 단계 구동기는 껍질 상 원자 수를 `_mp_strict_formula_counts` 로만 센다 (허브) (`kb/projects/li2s_stage0_machine_fields_blocks_2026_12_15.md`) → ⏭ **0 단계 대조 잡 = kgy** (사용자 12-16 *'권고대로 kgy로 0단계 블록 만들어줘'* · 봉인한 소프트웨어 판 · UMA 체크포인트가 kgy 것) · ✅ 블록 준비 12-16 (노트 `kb/projects/li2s_stage0_kgy_blocks_2026_12_16.md` · 에이전트 → 메인 검토 · 합침 d6b5dd648 · 시험 묶음 34/34 · li2s_screen 지문 d0292a02 로 바꿈) — S0-1 UMA (기준 묶음 다섯 2,201 배치 이완 → C* · 둘째 · 풀어낸 상태 · E2) → S0-2 DFT 단일점 11 (GPU) 을 러너 하나가 이어 돈다 · ▶ **S0-1 시작 12-16** (사용자 · kgy · CHECK 통과 → U 19:11:51 · 19:17 기록 148/2201 · 실패 0 · 자리바뀜 1 (기록만) · 4.2 s/배치 · UMA 남은 ≈ 1.2 h 어림 · GPU 6.5 GB) · ⏭ 첫 scf 끝 (watch `QE 1:끝`) 화면 → 남은 시간 · GPU-h 다시 잡기 · END/멈춤 뒤 회수 블록 · 뒤 블록 (UMA NEB · E4 · DFT NEB · 역방향 · 기준상 vc-relax) 은 앞 결과 뒤 · ⚠ kgy GPU 는 S0-1 이 먼저 쓴다 (사용자가 12-16 블록을 돌림) — θ V1 (DEM 03) 은 S0-1 뒤 · GL ③ 답 뒤 · 💬 답 없는 제안: HTCS 개념 카드 `kb/concepts/htcs.md` + Thakur 2026 litdb · ⛔ ■4: 원격 `agy/evac-2026-12-09` · `claude/evac-2026-12-09` · lab `wt_agy_1209` · 로컬 번들 지우기는 사용자에게 묻고 나서만 · 나중: b2o3 gabia bsite_s2 r3 확인 · W_ad Ag–C|Li U 256/257 판독 · 에이전트 worktree 둘 정리 · 기억만: W_ad DEM 10차 끝 · K1 α(T) 보류 (citable: false) · 지난 상태 (12-15 복귀 ~ 12-16 GL 작성) = 아래 접힌 기록 맨 위.
- (12-15 friendly 복귀 ~ 12-16 GL 작성까지의 '지금 상태' · 12-16 GL 발송으로 밀려남) **지금 상태 — 2026-12-15 (friendly 복귀 · 대피 작업 반입 끝)** · `claude/evac-2026-12-09` (서브 27 + agy 82 + 서브 검수 1 = 110 커밋 · 직선) 을 friendly 로 **fast-forward** (`1d3deda75` → `08a57ba90` · 병합 커밋 없음) · ■1 문턱 다 맞음 (friendly 안 움직임 · 조상 OK · 보호 경로 0 · CLAUDE.md · .claude 변화 0) · ■3: lint 0 errors (경고 '한 곳 회신만' = 대피 전 agy EU–FG + 대피 중 Codex FH–GK · 알려진 것) · 결정 248 · 판정 8 · 그래프 ✅ · 배선 일치 · 규약 0 · 핀 둘 그대로 (`30d0933b…` · `59d0cad6…`) · 보호 경로 0 · 반입 기록 = `kb/projects/handoff_2026_12_15_return_review.md` (서브 검수 · §3 주의점: root 컨테이너에서 relax 러너 시험 107/312 = 회귀 아님 · 비특권 312/312) · `kb/projects/handoff_2026_12_15_return_to_origin.md` (agy 복귀 카드 · 7 트랙 정본 §3 · §5) · ⏭ 7 트랙: (1) ⏰ ibb gbrlx010 **402147 한도 12-15 19:55 KST** — 끝났는지 · 끊겼는지 사용자에게서 받기 → 수렴이면 GI 최종 GO 대로 회수 · 공식 판독 → gbrlx111 (3 장) → gbrlx110 (4 장) (허브 §19 · FU P1-4) / 끊기면 다시 낼지 사용자 결정 (러너는 02 를 처음부터) · ⚠ 허브 §19 블록은 `B=agy/evac-2026-12-09` 에서 판을 받는다 → 다음 블록부터 friendly 로 바꿔 낸다 (agy 브랜치를 지우면 옛 블록이 깨진다) · (2) θ V1 단독 ibb 블록 (GK 최종 GO · 아직 없음 · 가짜 홈 시험 뒤) · (3) Li₂S 0 단계 기계 칸 30 → 봉인 (kgy · GF 최종 GO) · (4) b2o3 gabia bsite_s2 r3 확인 · (5) W_ad Ag–C|Li U 256/257 판독 먼저 · (6) W_ad DEM 10차 끝 · (7) K1 α(T) 정식 보류 마감 (citable: false) — (6)(7) 기억만 · ⛔ 묻고 나서만: 원격 `agy/evac-2026-12-09` · `claude/evac-2026-12-09` · lab `wt_agy_1209` · 로컬 번들 지우기. · ⏰ **402147 (17:05 갱신)**: 16:31 watch = BFGS 74 · 힘 성분 0.0557 (문턱 0.0257) · GPU 장마다 21.5 GB (R0 16.94 보다 +4.6 → 110 4 장 R0 19.76 은 24 GB 넘을 수 있음 · 110 전 확인) · 한도 전 EXIT 정지 블록 (허브 §20) 을 사용자가 ≈ 17:00 실행 — 점검 통과 (BFGS 줄 76 · .bfgs 6.1 MB · EXIT 없음) · tmux `x402147` 가 **19:15 KST** 에 EXIT · 결과 `exit_stop.log` 는 19:40 쯤 받기 · 잇기 = 카드 R1 다시 돌리기 (개정 6 ② · `prepare --rerun` · EXIT 출력 시험 `tools/wad/test_rerun_exit_stopped.py` 7/7) — ✅ 사용자 12-15 '권고대로': 010 다시 돌리기 (`gbrlx010r1` · `-t 7-00:00:00`) 먼저 → 111 → 110 (`D-2026-12-15-dem-req03-gbrlx010-rerun-r1` · 허브 §20-1) · ⛔ **그러나 `prepare --rerun` 이 402147 폴더를 거부** (옛 12-09 실행기 → postcheck 없음 · 끝-끝 시험 재현 · 허브 §21 발견 ①) + 지금 실행기 영수증 ↔ 회수 가림 충돌 (발견 ② · 111/110/010r1 판독 전 고칠 것) → 차례 재결정 대기 · 회수 블록 준비됨 (37/37) · θ V1 블록 준비됨 (83/83 · `HOME` 을 --export 에 더함 — ALL 없는 꼴은 ibb 첫 실행 · 허브 §22) · ✅ 111 · 110 제출 블록 v2 됨 (허브 §23 · `kb/projects/dem_req03_stage2_submit_blocks_v2_2026_12_15.md` · HOME · PATH · LD 넘김 · 큐 앞머리 gbrlx · r0p · `-t 7` · 파티션 한도 · ldd — 로그인 노드에 없을 수 있는 `libcuda.so.1` 하나만 빼고 봄 · 가짜 HOME 146/146 · 변이 95/95 · 공용 부품 17/17 · §19-2 · §19-3 옛 블록엔 '쓰지 않음' 표지) · ⚠ r1 블록은 에이전트 F (옛 실행기 부모 분기 · 가림 증명) 뒤에 맞춤 · ⏩ **12-15 19:45–20:10**: 402147 끝 (watch 19:45 · sacct FAILED 4:0 · 5-23:20:16 · 02 미수렴 · STOP rc 4 = EXIT 정지 그대로) → **회수 push `0be078d00`** (`db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010_402147/` 20 파일 · RAW_SHA256SUMS · SHA256SUMS 통과 · 홈 · 계정 · 주소 0) → 고정판 `read --relax` (`d9fd…` · 저장소 자리에서) rc 0: 01 R1 · R2 · 끝 줄 · 끝 구조 통과 · **02 R1 못 넘음** (bfgs converged 없음 · 마지막 SCF 미수렴 = EXIT 로 끊김 · R2 · R5 는 끊긴 마지막 SCF 라 못 읽음) · 대조 잡 (개정 5 ⑨ · 둘 다 2 meV/셀 안) · G2 빌림 · R0 통과 · W_sep_relax 없음 (허브 §24) · θ V1 제출 블록 ④ 멈춤 (제출 안 함) = **ibb 홈이 링크** (진단 블록: 실제 경로 ≠ `$HOME` · 캐시 · ibb_jobs 다 그 아래 · 체크포인트는 진짜 파일) → 블록은 그대로 · **실제 경로 `HOME` 셸에서 내기** (θ 문서 §2-1 · 가짜 홈 92/92 · 변이 61/61 · s21 · e03 · e03p) · θ V1 제출 = 잡 `412113` (12-15 20:05 KST · gpu02 · 실제 경로 `HOME` 셸 · ④ 통과) → ⛔ **거부 rc 2** (20:07–20:08 · 3 분 · GPU 0 GB · 0/15 · 봉인 없음) — UMA 결박 검사기 (`relax_uma_d3.py` · 12-13·14 에 넣음) 가 fairchem 이 UMA 를 만들 때 읽는 **패키지 안 표 파일 둘** (`models/uma/Jd.pt` · `…/quaternion/wigner_d_coefficients.pt`) 까지 체크포인트로 세서 'torch.load 3 개 · 경로 충돌 · 비허용 컨테이너' 로 거부 (fairchem 2.21.0 소스로 확인 · 2.19.0 도 Jd.pt 를 읽음 ⇒ 판 · 기계 문제 아님 · 검사기는 리뷰 때 가짜 로더로만 시험됐었다) ⇒ **그대로 다시 내지 않는다** · 고침 = 그 두 파일만 실제 경로 정확 일치 + 해시 기록으로 따로 적고 나머지 규칙 그대로 (진짜 fairchem 2.21.0 로더 + 가짜 가중치로 재현 · 시험 중) · 고치면 블록 핀 (`relax_uma_d3.py` f7834089) 이 바뀐다 → **좁은 리뷰 (Codex · agy 같은 프롬프트) 받고 다시 내기 = 사용자 12-15 '권고대로'** (요청서는 고침 · 시험이 끝나면) · ✅ **θ V1 기계 = kgy** (사용자 12-15 *'이건 kgy로 옮기고 111은 ibb에서 하고 ㅇㅇ'* · 카드 개정 4 · `D-2026-12-15-dem-req03-gb-theta-uma-amend4-v1-kgy` active · 허브 §26) → 결박 고침 (에이전트 H · 12-15 밤 끝 · 허브 §28): 패키지 보조 파일 (Jd.pt · wigner 계수) 결함은 고침 (진짜 fairchem 2.21.0 로더 하네스 13/13 · selftest 198/198 메인 재실행) · ⛔ 그러나 가중치 지문 증명이 다른 까닭 둘로 여전히 거부 — ⓐ 체크포인트 최상위 = dict 아닌 `MLIPInferenceCheckpoint` (읽기 추적이 그 필드를 못 봄) · ⓑ 회전 상수 버퍼 `backbone.Jd_0..2` 가 결속 때 float64 → 첫 계산 뒤 float32 (봉인 전 검사가 GPU 일 다 끝난 뒤 거부) → ✅ 사용자 12-16 *'a,b 권고대로 하세요'* (`D-2026-12-16-dem-req03-gb-theta-uma-weight-proof-rule` active · (a) MLIPInferenceCheckpoint 한 종류 · 가중치 칸 둘 · 읽기 추적 · 설정 칸 지문만 (b) Jd_0..2 만 낮은 정밀도 값 비교 · 나머지 바이트 · 보조 파일 2.21.0 sha256 고정) · kgy 실물 확인 (12-16 · 검사용 · 계산 아님) = 예상과 같음 (최상위 MLIPInferenceCheckpoint · model 152 키 / ema 153 키 · Jd float64 · 체크포인트 07068e9c… = 원장 기준 · 보조 파일 해시 = 2.21.0 · fairchem 2.21.0 · torch 2.8.0 · python 3.11.15) → ✅ **12-16 고침 구현 · kgy 블록 끝 (에이전트 둘 · 메인 검토 · 커밋 · ⛔ GL 반박 전 · 허브 §28-2)**: `relax_uma_d3.py` `a34b7dbc…` (H 패치 + (a)(b) · ⚠ 구현 중 P0 하나 찾아 고침 = 2.21.0 변환 체크포인트의 설정 칸 OmegaConf 노드를 펴지 않으면 다시 결박 거부였음) · kgy 블록 `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md` (실행기 · 핀 생성기 · 감시 `--kgy` · 시험) · 은퇴 ibb 블록 시험은 핀한 판 재생 · ✅ kgy 설정 칸 프로브 통과 (12-16 · 실물에도 OmegaConf 노드 있음 = P0 진짜 · 편 뒤 순수) · ✅ dict 최상위 = 개정 `…-weight-proof-rule-amend1-dict-top` (사용자 12-16 '권고대로' · 유지 조건 = GL 둘 다 '운영에서 안 닿음' 확인) (결정 ② 원문과 다름 · 운영에서는 닿지 않음 · 권고 = 지금 꼴 + 결정 개정) → ✅ GL 요청서 작성 (12-16 · `kb/reviews/codex_GL_prompt_dem03_gb_rerun_theta_kgy_2026_12_16.md` · 증거 폴더 `codex_GL_evidence_2026_12_16/` · 하네스 27/27 at `f7b53dc6…`) · ⏳ **발송 = 사용자 (Codex · agy 두 창에 같은 글)** → 두 회신 반입 · 대조표 → 둘 다 GO → kgy 제출 · 412113 은 다시 내지 않는다 · WIP 패치 파일은 기록으로만 남김 · 차례 = **(A) 111 → 010r1 → 110** (사용자 12-15 *'a로 해'* · 결정 ④ 차례만 개정 `D-2026-12-15-dem-req03-gbrlx010-rerun-r1-amend1-order` active) · ✅ **111 제출 = 잡 `412183`** (12-15 ≈21 시 KST · v2 블록 그대로 · 판 `63ca50512` · 원래 셸 · ① 파티션 한도 14 일 · ldd not found 0 · ②③ 통과 · 3 장 · -t 7 일) → 감시 `watch_qe_chain_ibb.sh 412183` · ⏳ **12-15 21 시 무렵 PENDING (Resources) = 카드 부족 (CPU 아님)** (gpu02 카드 3/4 · CPU 58/80 · gpu03 카드 2/4 · CPU 40/80 · 한 노드에 3 장이 안 남음 · 남의 잡 3 장 + 우리 계정 DEM 2 장) · Slurm 예상 시작 **12-21 02:39** (시간 한도 기준 추정 · = gpu02 남의 잡 406990 끝 시각 · gpu03 은 drain 아님 (12-15 밤 sinfo `mixed`) 인데 계획에서 빠진 까닭 미확인 → 12-16 09 시 확인: 412183 에 노드 지정 · 제외 · 특성 없음 · 예약 없음 · `sbatch --test-only` 같은 잡 (3 장 · 7 일) 가정 = gpu03 12-21 20:53 · gpu02 12-24 15:21 ⇒ gpu03 를 빼놓은 게 아니다 · 412183 이 이미 가장 이른 자리 · ⚠ 돌고 있는 잡 시간 한도만으로는 gpu03 가 12-18 08:11 (DEM w1h_h2 412124 한도) 에 3 장이 비는데 Slurm 답은 두 노드 다 그보다 정확히 3 일 12 시간 42 분 늦다 — 이 출력만으로는 무엇을 세는지 모름 · 할 일은 안 바뀜 (그대로 대기 · 잡이 일찍 끝나면 당겨짐)) → **12-16 09:30 다시 보니 예상 시작 12-18 08:11:44 로 당겨짐** (= DEM w1h_h1 · h2 한도 끝 · gpu03 3 장 빔 · 시간 한도 계산과 같다 · 계획 노드 칸은 비어 있음) · rtx3090 의 다른 대기 잡 넷은 전부 Dependency 대기 (경쟁 없음) ⇒ 12-21 은 어젯밤 계획이었고 3 일 12 시간 42 분 차이의 까닭은 못 가렸다 (지금은 상관없음) · 사용자 *'대기 시켜놓을게'* · ⚠ 일정: 111 이 12-18 에 시작해 7 일을 다 써도 ≤ 12-25 → 010r1 (7 일 잡) 은 12-25 → 01-01 로 빠듯하게 들어감 (그 전에 GL 리뷰 + 결과 전 개정 · 사용자) · 110 은 자리 없음 → 111 이 시작하거나 끝날 때 다시 정한다 (허브 §25) · 첫 화면 (01 SCF · GPU 메모리 ≈ R0 16.62 GB/장) 은 시작 뒤 · ⚠ 블록 ① 의 libmpi 줄 가림이 `$HOME` 글자만 봐서 링크 홈에서 실제 경로 (계정 이름 들어감) 를 화면에 찍었다 (저장소엔 안 남음) → ✅ 110 · 010r1 블록 `pwd -P` 가림 고침 (12-15 밤 · v2 시험 154/154 · 변이 103/103 · r1 88/88 · 57/57 · 허브 §27) · 010r1 은 010 잇기 고침 (구 러너 부모 증명 · 가린 회수 증명 · 12-15 밤 커밋 · ⛔ 반박 전 · 허브 §27) 의 반박 두 곳 회신 + 결과 전 개정 (사용자 · 결정 ②–④ 의 '새 코드 없이' 전제가 깨짐) 뒤 · 111 이 큐에서 빠진 뒤 (같은 `wt_gbsep` · 블록이 큐에 2 단계 잡 있으면 멈춤 · 미리 줄 세우지 않음)
- (12-15 서브의 '지금 상태' 머리 · friendly 복귀로 밀려남) **지금 상태 — 2026-12-15 (서브 `claude/evac-2026-12-09` · agy 대피 작업 반입 검수 끝 · friendly 복귀 대기)** · agy 82 커밋 (`01a67b2f2` → `74f696a96` · 사람 81 + `ibb` 1 = R0 탐침 원출력 `0f4b7b197`) 을 서브가 fast-forward 로 받음 · agy 복귀 카드 `kb/projects/handoff_2026_12_15_return_to_origin.md` (sha256 `1f12a710…`) · **서브 검수 기록 + friendly 복귀 프롬프트 = `kb/projects/handoff_2026_12_15_return_review.md` §0** · 점검: lint 0 · 결정 248 (+4: θ 개정 2 · 분리 개정 6 · θ 개정 3 · K1 보류 마감 · 다 active) · 판정 8 · 그래프 ✅ · 규약 0 · 핀 둘 그대로 · 보호 경로 0 · 시험 다시 돌림 (relax 러너 · stage2 블록은 **비특권 사용자로만** 통과 — root 는 `-w` 가 늘 참이라 pseudo_local 검사에서 멈춤 · r0fetch 블록은 이미 쓴 블록이라 15/23 · 기록 §3) · **3 트랙 최종 GO (Codex)**: GF Li₂S 0 단계 `52fb5d5c2` · GI 2 단계 `105308532` · GK θ V1 단독 `a01e4a64d` (⚑ agy 정리 표지는 그대로 · 확정은 사용자) · ⏰ **ibb `gbrlx010` 402147 은 12-15 19:55 KST 에 6 일 한도** (12-14 10:26: 02_open_relax BFGS 35 · 최대 성분 힘 0.0703 / 문턱 0.0257 · 끊기면 02 를 처음부터 — 다시 낼지는 사용자) → 수렴하면 회수 · 판독 → `gbrlx111` (3 장) → `gbrlx110` (4 장) (FU P1-4) · ibb 1 장 θ V1 `v1-run → v1-judge` · kgy Li₂S 0 단계 (30 칸 채움 → 봉인) · gabia `bsite_s2` · `b2o3_chain` · W_ad Ag–C|Li U 256/257 대기 · 닫힘: W_ad DEM 10차 (`f66c403a0`) · K1 α(T) 보류 마감 (`citable: false`) · ⛔ DEM 03 W · ΔW · σ̄ 수치 비노출 · DEM 리포 내용 섞지 않음.
- (12-09 서브의 '지금 상태' 머리 · 12-15 서브에서 밀려남) **지금 상태 — 2026-12-09 (서브 `claude/evac-2026-12-09`)** · ⛔ **대피 중** (friendly 토큰 소진 · 인계 카드 `kb/projects/handoff_2026_12_09_evacuation.md` · 대피 동안 friendly 에 쓰지 않는다 · 서브 기록 = 카드 §6 · 복귀 = 카드 ■6) · 서브 시작 점검 = 기대값 (lint 0 · 결정 244 · 판정 8 · 그래프 ✅ · 규약 0) · SDCP v13 인용 점검 닫음 (12-08) · **DEM 03**: 결정 셋 권고대로 (12-09 · 17ebc444 · R0 탐침 모드 74c1bb9c) · θ 개정 1 구현 4fe50299 → **comp1 V0 쌍결정 후보 다섯 면 다 0 (Σ3 (111) 포함) → **θ = (나) · 개정 2 비준 (사용자 12-09 '권고대로' · `D-2026-12-09-dem-req03-gb-theta-uma-amend2` · ⓐ 두 입계 평균 · V3 두 입계 다 엶 · H_TIE 0.01 Å)** → 에이전트 C (θ 도구) → 반박 FG (θ) · FF (2 단계) 로 나눔 → ibb (2 단계 먼저)** · B 작업은 10 분마다 스냅숏 push (`kb/projects/handoff_2026_12_09/agentB_wip_snapshot/`) · **에이전트 B (이완 길 개정 5 · 입력 다시 만들기 · r0-fill) — 서브에서 처음부터 다시 냄 (12-09 · 같은 브리프 · 백그라운드 · 컨테이너 재시작 뒤 이어 돌림)** → 리뷰 · 시험 · 커밋 → ⏭ ibb R0 탐침 블록 (**FF 전에 낸다 — 사용자 12-09 '나머지는 권고대로'** · 허브 §15) → agy FF → 2 단계 · 기준선 메모: `gb_relax_mutations.py --selftest` 30/31 (74c1bb9c 뒤 실행기 손 변이 셋이 두 곳에 걸림 → B 범위 · B 에게 알림) · **K1 G8 DFT 탐침 — 고친 블록 냄** (서브 12-09 · K1 문서 '고친 판' 절 · 밑줄 이름 PP 를 해시 맞는 점 표기 사본에서 `cp -n` · 있던 파일은 안 덮음 · 가짜 HOME 87/87 · 변이 17/17 · `tools/space/test_k1g8_block.sh`) → **12:56 띄움 (사용자 · ①–⑤ 통과 · PP 넷 ← `~/work/pseudo_wadu` · kgy tmux `k1g8` · 10 점 ≈ 1.5 h)** → 감시 '완료 10 / 10 · 문제 0' 을 받으면 g8-table → M → ledger-add → 큐 다시 · 브리핑 12-09: gabia b2o3 자리 DFT r2 BFGS 59 진행 · b2o3_bo 사슬 대기 · wad_agc_li_u 12-02 가드 ③ 멈춤 그대로 · ibb GPU 5 · cpu-60 · hit2 CPU 빔 (사용자).
- (12-09 friendly 대피 직전의 '지금 상태' 머리 · 12-09 서브에서 밀려남) **지금 상태 — 2026-12-09** · ⛔ **12-09 대피 → 서브 브랜치** (friendly 토큰 소진 · 인계 카드 `kb/projects/handoff_2026_12_09_evacuation.md` · 대피 동안 friendly 에 쓰지 않는다 · 복귀 = 카드 ■6) · SDCP v13 인용 점검 닫음 (12-08) · **DEM 03 결정 대기 셋 = 권고대로 (사용자 12-09 *'권고대로 ㄱㄱ'*)** → 결과 전 개정 17ebc444 · R0 탐침 모드 74c1bb9c (push) · 에이전트 A 끝 (θ 개정 1 구현 4fe50299 · **comp1 V0 쌍결정 후보 다섯 면 다 0 · Σ3 (111) 포함 → θ 닫을지 사용자 결정 대기 · 권고 'θ 없음' 으로 닫기** · 허브 §14) · 에이전트 B (이완 길 개정 5) 대피로 멈춤 → 서브 세션이 같은 브리프로 다시 (카드 §3) → ⏭ ibb R0 탐침 블록 → agy FF → 2 단계 · **K1 G8 DFT 탐침 블록 12-09 12:09 ④ DRY_RUN 에서 멈춤** (kgy `~/work/pseudo` 에 밑줄 표기 PP 넷 없음 · 입력 10 점만 생김 · 계산 0) → 고친 블록 (카드 §2) · 브리핑 12-09: gabia b2o3 자리 DFT r2 BFGS 59 진행 · b2o3_bo 사슬 대기 · wad_agc_li_u 12-02 가드 ③ 멈춤 그대로 · ibb GPU 5 · cpu-60 · hit2 CPU 빔 (사용자).
- (12-08 의 '지금 상태' 머리 · 12-09 에 밀려남) **지금 상태 — 2026-12-08** · litdb 크롭 고침 (9ba14895) · digest 둘 (99c615c0 · 원격 patra2026 과 병합 4e9d33af) · litdb ③ 고침 셋 (e6308dd3 · 86dd34a1 · bc65a1f0) → lab 블록 4 출력 받음 → 크롭 고침 다섯 · 키 단위 미리보기 (5447996b) → lab 블록 5 대기 · **Li₂S 양극 도핑 트랙 개설 · 카드 초안 개정 1 (473ed205) · agy 반박 FE 처분 일곱 = 다 권고대로 (사용자 12-08) → 카드 초안 개정 2 (d85e2c04) → ✅ 비준 (12-08 · 739cede4 · 개정 2 그대로) → ⏳ 코드 (§11 · 12-08 밤 작업 중) → 0 단계** · **DEM 03 — 확인 요청 회신 판 (허브 §7) · §6 답 받음 → 판독 도구 결과 전 개정 2 비준 (92afac37b) · §6 회신 판 넘김 (허브 §8 · 보낼지는 사용자) · θ 계열 비용 · 일정 질문 → 답 판 (허브 §9 · 권고 = 범위를 바로잡음 · 보낼지는 사용자)** · **12-08 밤 DEM 1저자 결정 1–6 → θ (UMA 길) 카드 + 2 단계 개정 3 (1 단계 값을 열기 전에 커밋 · 허브 §10) → ✅ 비준 (739cede4 · 사용자 '다 권고대로' · 판독 도구 개정 4 · Li₂S 개정 2 같이)** · ✅ **ibb 398866 회수 (58b53a1c) → 1 단계 판독 · 닫음 (판정 '게이트 걸림: G0_mem' · 값 = 결과 기록 · 허브 §11) → DEM 편지 둘 (1 단계 결과 · θ 회신 고친 판 · 보낼지는 사용자)** → DEM 받음 확인 (12-08 밤 · 질문 없음 · 회신 없음 · 허브 §12) · ibb 장: θ 2 장 그대로 · 나머지 3 장 = DEM Wave 1E 다음 단계 (≈ 10 h · 12-09~) · 2 단계는 시작 전에 1저자 (사용자) 통지 · **ibb 잡 (θ 둘 · 2 단계) = agy 반박 뒤 (사용자 12-08 밤)** → ✅ θ 도구 (0b9f7ec3 · 시험 벌크로 후보 0 → θ 카드 빈칸 결정 8 대기 · 벌크 원본 · 끝면 · Xie ③④ 기록만 등) · ✅ 2 단계 이완 도구 + 입력 셋 (f966c27c · ⛔ 제출 막힘 = R0 3–4 장 메모리 식이 카드에 없음 · 카드 애매 ①–⑩ 사용자 결정 대기 · 변이 전수 490/502 는 에이전트 실행 · 메인 재현 안 함) · agy 요청서 FF 틀 (`kb/reviews/agy_FF_prompt_dem03_gb_theta_stage2_tools_2026_12_08.md` · ae5aa55f · §4 · §5 는 도구 뒤 · 질문 1 = 카드 ④ '두 입계 같음' 문구가 회전 쌍정의 법선 나사를 못 담고 극성 면 (111) · (112) 반사 후보는 다 떨어진다 — 처분 때 사용자에게) → V1 UMA 단일점 블록 · 2 단계 010 입력 (V3 입력은 UMA Σ3 (111) 훑기 뒤) → FF 발송 → 대조 → 제출. · ⏹ SDCP v13 인용 점검 닫음 (12-08 · 6c29d2e5 · 새 판이 오면 다시)
- (12-07 밤의 '지금 상태' 머리 · 12-08 에 밀려남) **지금 상태 — 2026-12-07 (밤 · 복귀 끝)** · 대피 세션이 friendly 의 litdb 정리 세션 커밋 21 개 (12-06 · 끝 b176895bc) 를 먼저 들였다 (병합 3be2ecec9 · 충돌 여섯 · 전부 litdb) → 본 세션은 ff-only 한 줄.
- (12-02 오후의 '지금 상태' 머리와 🧭 대피 줄 · 12-07 복귀 직전에 밀려남) **지금 상태 — 2026-12-02 (오후 · 대피 직전)** · 반박은 agy 만 (Codex 토큰 없음) · 오늘 밤 새 판정 둘 (W_ad 덧붙임 4 · TTS 목소리) 은 사용자 결정. 🧭 **대피 12-02 (사용자 *'여기 토큰 다돼서 서브 브랜치로 가자'*)** — 인계 카드 `kb/projects/handoff_2026_12_02_evacuation.md` (§0 = 서브 세션 프롬프트 · 충돌 0 조건 = 대피 동안 friendly 에 아무도 안 씀 · lab `~/wt_litdb_gaps` push 줄은 대피 브랜치로). ⏩ **12-02 대피 세션 시작** — 브랜치 `claude/evac-2026-12-02` (사용자 선택 · 시스템 지시의 `main` 대신 — origin/main 은 'Initial commit' 하나뿐 · 날짜 이름 선례 11-12 · 11-20 · 11-25) · friendly 끝 `d7066cde9` (카드 커밋 · 그 위 커밋 없음) 에서 시작 · 시작 점검 기대값과 같음 (lint 0 errors · 결정 229 · 판정 8 · 그래프 ✅ · 배선 일치 · 규약 0 · build_index rc 0 · 공유 보고서 시험 17 passed) · CLAUDE.md 는 friendly 끝 판 그대로 · 원격 블록의 fetch · checkout · push 는 이 브랜치로.
- (12-01 밤의 '지금 상태' 머리와 바뀐 세 줄 · 12-02 새벽에 밀려남) **지금 상태 — 2026-12-01 (밤)** · 반박은 agy 만 (Codex 토큰 없음) · 오늘 agy FD · FC 처리 끝 · FB 는 3C 마감으로 안 보냄. ‖ - 🎬 **[혁주] 설명 영상 hj01 (AVI)**: r9 최종에 사용자 피드백 #6 (숨소리 · 쉼 · 1:35 · meV · 동그라미 · 기승전결 · 질문으로 끝내지 않기 · litdb · 썸네일) → 사용자 기준 영상 (믹서 introduction · lab Downloads · 옮기기 브랜치 `transfer/mixer-intro-2026-12-01` · sha aa869367 · 다 봤으니 지워도 됨) 을 같은 잣대로 잼 (scratchpad `voice_cmp/` · 문장 끝 억양 · 문장 사이 높낮이 · 쉼 · 장 무음) → 사용자 *'저 영상을 reference 해서 잘 만들어봐 · 99999 목표'* → r11 (142 문장 · 음절 중앙 23 · 쉼 0.22/0.41/0.77 · 장 무음 1.0–1.1 s · ≈ 10:30) · 목소리 시험 smart 선택 (568 자) · 독립 흐름 검토 '고치면 좋음' 7/10 (P1 띠틈 장 '왜' · 끝 정리 비교 대상) → ⏭ **조수가 검토 반영 → 전체 TTS (≈ 4.6k 자 · 5,000 넘거나 여유 1,500 아래면 멈추고 묻기) → S5 · S7 · S8 · S9 → 기준 대비 표** (사용자 *'권고대로'*) · 작업 폴더 scratchpad `avi_hj/work/hj01_lzo_interface` (DECISIONS · COMPARE_LOG 정본) ‖ - 🎁 **AVI 인계 ZIP (DEM 브랜치 AVI · MCP 스킬 개발용 · 사용자 12-01 *'잘 기억해둬줘'*)** — 목록 `kb/projects/avi_hj01_handoff_2026_12_01.md` (결과물 · 피드백 · 독자 작업 · 묶는 법) · ⚠ 원본은 클라우드 scratch 에만 있다 → **hj01 이 끝나는 대로 1 차 ZIP 을 사용자에게** · 검사 덧붙임 (받아쓰기 · ECAPA · VAD · 사용자 '권고대로' · 스킬 밖) 과 Qwen3-TTS · MeloTTS 비교 (별도 실험 · 공개판 목소리 = Typecast 문정 유지) 가 끝나면 2 차 ZIP · 사용자 12-01: 믹서 기준 영상이 좋은 건 **사용자의 손 튜닝 (조교)** 덕이다 (다른 엔진 · 복제 아님). ‖ - 🔩 **W_ad Ag–C|Li**: 덧붙임 2 (B8a Li₃Ag) 비준 + 도구 4822e909e · agy FC (GO 조건부) → **덧붙임 3 비준** (따로 파일 `wad_agc_li_interfaces_prereg_addendum3_2026_12_01.json` · 계면 방식 열 · 평균형 열 · 'U 단계만' · 미완주 pending · 두께 대조는 §4 그대로) · gabia 블록 1 통과 (Li₃Ag 규칙 (a) 0.0 %) · kgy S0 도는 중 (12-01 21:51 7/53 · 점당 3–10 분) · S0b tmux `wad_s0b` 가 S0 뒤 자동 · ⏭ **S0 격자가 gabia 에 오면 블록 2** (공존 큐 `wad_u`) → S0b 격자 오면 **B8a 덧붙이기** (노트 `kb/projects/wad_agc_li_u_stage_blocks_2026_12_01.md`)
- (12-01 저녁의 '지금 상태' 머리와 여섯 줄 · 12-01 밤에 밀려남) **지금 상태 — 2026-12-01 (저녁)** · 반박은 agy 만 (Codex 토큰 없음 · EX · EZ · FA 처리 끝). ‖ - 🎬 **[혁주] 설명 영상 hj01 (AVI)**: r5 승인 뒤 1저자 *'보고서를 그냥 영상으로 옮긴거 같아'* → 물음 중심으로 새로 (S2 다시 · 장 5) → 미리보기 v2 (8:37 · 방어 문장 덜어냄 · 화살표 · 넘김 고침) **★ 1저자 승인** (*'영상은 승인이야'* · 리뷰 고리는 1저자 선택으로 건너뜀) → ⏭ r7 동결 · sources.md · 글자 예산 다시 (대본 조수) → S5 촘촘한 점검 → S6 Typecast (키 · 결제는 1저자) · 작업 폴더 = scratchpad `avi_hj/work/hj01_lzo_interface` (리포 밖 · DECISIONS · COMPARE_LOG 가 정본 기록) ‖ - 🚀 **우주 · cascade 묶음 3C**: EZ (agy · GO 조건부) → 카드 개정 1 → **비준** (`D-2026-12-01-cascade-bundle3c-space` active · ⑦ 계산 0 건) · ⏭ ⑦ 도구 (조수 도는 중) → gabia 구조 받기 → 기준 물질 bvlain → G3 · τ 봉인 → 산물 → 판독 ‖ - 🚀 **우주 · K1 열팽창 α(T)**: FA (agy 2 차) → 개정 2 → **비준** (`D-2026-12-01-space-k1-lpscl-alpha-t` active) · 기계 = gabia (빨라야 12 월 말) — **학교 RTX 3090 × 3 확정 (사용자 12-01)** 이라 옮길지 새 결정 (옮기면 G1 · G-mode 그 기계에서 다시) · ⏭ 결과 전 도구 (조수 도는 중) ‖ - 🔩 **W_ad Ag–C|Li**: 개정 3 (UMA 전부 → B7 Ag(111)|Li DFT 단일점 확인 → 사용자 결정 · D 단계 멈춤) · 사전등록 덧붙임 1 **비준** (B1 46 원자 등) · U 단계 도구 fce56dbb3 · ⏭ **사용자 붙여넣기**: gabia 블록 1 (시험 · Li₃Ag 받기) · kgy 블록 S0 (DEM-MPM 옆 · 사용자 *'지금'*) → S0 PASS → gabia 블록 2 (공존 큐 `wad_u`) · B8a 는 Li₃Ag 기하 보고 뒤 덧붙임 2 (노트 `kb/projects/wad_agc_li_u_stage_blocks_2026_12_01.md`) ‖ - 🧪 **b2o3**: 개정 7 **비준** (12a/12b 운영값 · 상한 230 GPU-h · gabia · 원래 순서) · 2 번 후보 이완 도구 + gabia 사슬 f39e8d4b0 · ⏭ **사용자 붙여넣기**: gabia (a) → (b) → (c) — tmux `b2o3_chain` 이 `bsite_s2` 끝 + GPU 빈 뒤 이완 셋 → 12 단계 셋 (노트 `kb/projects/b2o3_gabia_chain_relax2_es_2026_12_01.md`) · B 자리 `bsite_s2` r1 이완 도는 중 (12-01 15:26 걸음 29 · 셋 다 ≈ 12-09 – 12-18) ‖ - 🔬 **③ Li 24g/48h 사면체 자리**: 카드 개정 1 (proposed) · 도구 고침 조수 다시 도는 중 (재시작 때 끊김) → 비준 → kgy 블록 0 (kgy 는 DEM-MPM 중 · 학교 3090 으로 옮길 수도)
- (12-01 새벽의 '지금 상태' · 12-01 저녁에 밀려남) **지금 상태 — 2026-12-01 (새벽)** · ⏩ **반박 (12-01 사용자 *'우선은 agy에만 해 codex 지금 토큰이 없어서'*)** — 다음 반박 요청서 (③ 24g/48h 카드 + 도구 · 우주 스크리닝 카드 · W_ad Ag–C 점착 카드) 는 **agy 에만** 보낸다 · 요청서 머리에 'Codex = 토큰 없어 보류 (사용자 12-01)' · agy 판정은 ⚑보조라 그것만으로 '확인됨' 처리하지 않는다 · 한 곳 반입 lint 경고는 이 사유로 남긴다 · Codex 에 같은 요청서를 나중에 보내지 않는다 — Codex 토큰이 열리면 사용자가 다른 일 때 알려 준다 (사용자 12-01 *'이거는 안해도 돼 · 나중에 딴걸 할때 codex 토큰 열렸다고 얘기해줄게'*) · ✅ EU (W_ad Ag–C 카드) agy 발송 12-01 · 회신 대기 · ✅ **복귀 끝 — 본 세션 (friendly)** — 대피 브랜치 `claude/evac-2026-11-25` 를 ff-only 로 들였다 (friendly `8e97d237..c20d96b4` · 충돌 0) · ■2 점검 전부 기대값 (웹앱 707 통과 · 1 실패 = litdb 정리 세션의 DEM 카드 7 편 비교 항목 → ✅ 12-01 본 세션이 달아 그 시험 통과 · 사용자 '이 세션에서') · 옛 digest 넷 우주 표지 ✅ (37/37) · ⏭ 사용자: litdb 정리 세션에 복귀 카드 §0b 붙이기 · 로컬 `space` 브랜치 줄 확인 · 다음 일은 복귀 카드 §0 ■10 · 아래 목록 그대로 (대피 세션이 11-30 밤에 맞춰 둠).
- (11-30 밤 의 '지금 상태' 머리 · 12-01 복귀로 밀려남) **지금 상태 — 2026-11-30 (밤)** · ⏏ **대피 마감 · 본 세션 복귀 준비 끝** (사용자 11-30 *'내일 새벽에 origin 브랜치로 옮길거야'* · *'push 다 끝내고 원래 브랜치 잘 돌아갈 수 있도록 … 빠진거 없이 인계'*) — 대피 브랜치 `claude/evac-2026-11-25` 가 friendly 끝 `8e97d237b` (litdb 정리 세션 커밋 95) 를 `--no-ff` 로 먼저 들였다 (병합 `1bfaf7565` · 충돌 둘 = `tools/litdb/openai_digest.py` 대피 판 · `litdb/figures/_sources.json` 키 합집합 735) ⇒ friendly 쪽은 `git merge --ff-only origin/claude/evac-2026-11-25` 한 줄 · 복귀 카드 `kb/projects/handoff_2026_12_01_return_to_origin.md` (§0 본 세션 프롬프트 · §0b litdb 정리 세션 프롬프트 · §1 우주배터리 · §2 대피 중 한 것 전부 · §4 인계 zip) · 점검 기대값 = 카드 §0 ■2 (웹앱 707 통과 · 1 실패는 friendly 단독에도 있는 litdb 정리 세션 몫 — 11-30 DEM 카드 7 편 비교 항목) · 복귀 뒤 본 세션 몫: 옛 digest 넷 우주 표지 · space 다리 지우기 · 로컬 웹앱 pull · 🔔 W_ad a5 회신 10 · 보류 둘 (③ · kgy 접속) 그대로 · b2o3 는 감시만 (사용자 '그냥 납둬').
- (11-25 밤 ~ 11-30 의 '지금 상태' 머리 · 11-30 밤 복귀 준비 끝으로 밀려남) **지금 상태 — 2026-11-25 (밤)** · ▶ **대피 세션 (11-25 · 서브)** — 브랜치 `claude/evac-2026-11-25` (사용자 선택 11-25 · 시스템 지시의 `main` 대신 — origin/main 은 'Initial commit' 하나뿐 · 날짜 이름 새 브랜치 선례 11-12 · 11-20) · friendly 끝 `163aeb428` (인계 카드 · litdb 7 커밋 머지 · 그 위 커밋 없음) 에서 시작 · 시작 점검 기대값과 같음 (lint 0 · 결정 205 · 판정 8 · 그래프 ✅ · 배선 일치 · 규약 0 · litdb --check 0 (digest 672 · DFT 280/280 · 빠진 것 0) · 공유 보고서 시험 17 passed) · CLAUDE.md 는 인계 카드 커밋 판 그대로 · 원격 블록의 fetch · checkout 은 이 브랜치로 · 인계 카드 `kb/projects/handoff_2026_11_25_evacuation.md` (friendly 에는 쓰지 않는다 · 복귀는 그 카드 ■6) · 🔔 B 자리 DFT 11-28/29 (V100) 그대로.  ⏩ **11-30 (밤) 복귀 준비**: 사용자 *'내일 새벽에 origin 브랜치로 옮길거야 · 우주 배터리 관련해서는 오리진 브랜치에서 잘 인계되게'* → 복귀 카드 `kb/projects/handoff_2026_12_01_return_to_origin.md` (§0 friendly 세션 프롬프트 · §1 우주배터리 인계 표 · 충돌 둘 처리 · 점검 기대값) · litdb API 묶음 (c1–c7) 은 이 컨테이너에서 도는 중 — 끝난 편부터 대조 · 병합.
- (11-25 저녁의 '지금 상태' 머리 · 11-25 밤 대피 세션 시작으로 밀려남) **지금 상태 — 2026-11-25 (저녁)** · ⏏ **대피 (서브 브랜치)** — 본 세션이 오버나잇에 토큰을 다 쓸 것 같아서 (사용자 11-25 *'평소처럼 서브 브랜치로 갈때 필요한 프롬프트 주고 머지할때 충돌안나게'*) 인계 카드 `kb/projects/handoff_2026_11_25_evacuation.md` (§0 = 서브 세션 프롬프트 · 충돌 0 = 대피 동안 friendly 에 안 쓴다 · 복귀는 ff-only) · 원격 마지막 실측 11-25 13:19 (gabia 11b) · kgy 단일점 큐 세움 · 🔔 B 자리 DFT 11-28/29 (V100).
- (11-23 밤 ~ 11-25 의 '지금 상태' 머리 · 11-25 저녁 대피로 밀려남) **지금 상태 — 2026-11-23 (밤)** · ⏏ **대피 마감 · 본 세션 복귀** — 대피 브랜치 `claude/evac-2026-11-20` 를 friendly 로 들인다 · 복귀 카드 `kb/projects/handoff_2026_11_23_return_to_origin.md` (§0 = 본 세션 프롬프트 · §0b = litdb 정리 세션) · friendly 에 쌓인 litdb 정리 커밋 60 (끝 7e1959c79) 은 대피 쪽에 먼저 `--no-ff` 머지 (b17141d58 · 충돌 0 · 같이 바꾼 파일 셋 = litdb INDEX · comparison · _sources 자동 합침) → friendly 쪽은 `--ff-only` 한 줄 · 점검 (머지 뒤): lint 0 · 결정 204 · 판정 8 · 그래프 ✅ · 배선 일치 · 규약 0 · litdb --check rc 0 · build_index selftest 35/0 · 웹앱 시험 (카드 §0 ■2) · W_ad ES 편지는 본 세션에서 받는다 (발송 대기 · 사용자) · 원격 블록의 fetch · push 는 들인 뒤부터 friendly 로.
- (11-22 ~ 11-23 의 '지금 상태' 머리 · 11-23 밤 복귀로 밀려남) **지금 상태 — 2026-11-23** · ▶ **대피 세션 (11-22 · 서브)** — 브랜치 `claude/evac-2026-11-20` (사용자 선택 11-22 · 시스템 지시의 `main` 대신 — origin/main 은 'Initial commit' 하나뿐 · 날짜 이름 새 브랜치 선례 09-28 · 10-02 · 10-22 · 11-08 · 11-12) · friendly 끝 `6e3b12186` (인계 카드 커밋 · 그 위 커밋 없음) 에서 시작 · 시작 점검 기대값과 같음 (lint 0 · 결정 200 · 판정 8 · 그래프 ✅ · 배선 일치 · 규약 0 · 패치 sha f31eb96ee271b6f3 · `git apply --check` ok) · CLAUDE.md 는 인계 카드 커밋 판 그대로 · 원격 블록의 fetch · push 는 이 브랜치로 · 인계 카드 `kb/projects/handoff_2026_11_20_evacuation.md` (friendly 에는 쓰지 않는다 · 복귀는 그 카드 ■6).
- (11-23 오전의 '돌고 있는 것' · 11-23 11시에 밀려남) **돌고 있는 것**: ⏩ **11-23** gabia **b2o3 11a 포논** — 안정성 대상 셋 (F_B UMA 어닐 최저 3 · cfg0040 · cfg0015 · cfg0019) UMA 이완 fmax ≤ 0.01 (tmux b2o3_s11a · 11-22 22:01:09 발사 · GPU 를 다른 python3 잡과 같이 씀 · pw.x 아님 · 런로그 `11a_발사_2026_11_23`) → 포논 (tmux b2o3_s11ph · `/data/work/runs/b2o3_bo_2026_11_09/s11a_phonon` · 구조마다 변위 769 · 사용자 '돌고 있어' · 포논만 보는 watch = 런로그 `11a_포논_watch_2026_11_23`) → ⏭ 판정 (결과 전 규칙 `11a_포논_블록_2026_11_22` · STABLE / SOFT 보류 / UNSTABLE) 기록 → 결과 회수 블록 → 11b 블록 (사용자 '권고대로' 순서 · 회수 → 11a → 11b → 12). kgy 는 지금 우리 잡 없음 ([혁주] MD-1 생산 · 판독 끝). (11-20 ~ 11-22 의 이 줄은 지난 갱신 기록 맨 위)
- (11-20 ~ 11-22 의 '돌고 있는 것' · 11-23 에 밀려남) **돌고 있는 것**: ⏩ **11-20** gabia **b2o3 9 단계 기준 셀 이완 3 끝** (11-20 08:31:03 · 완료 3 · 실패 0 · FB 57 · Ffree 113 · FP 111 걸음 · 결과 안 읽음 · 런로그 `9단계_이완_끝_2026_11_20` 에 read_relax 블록) → ✅ **판독 끝 (11-20)** — F_B 최저 · 승자–차저 0.471 eV/B₂O₃ (압력 보정 0.447–0.455) · |P| ≤ 0.33 GPa → EOS 생략 · 10 단계 = F_B UMA 어닐 최저 3 · 런로그 `9단계_판독_2026_11_20` → 다음 11a 포논 · 11b 골격 열적안정 (2 단계 · 사용자 '발사' 필요) · 12a/12b 띠틈 · DOS · 결과 회수 블록 (gabia → push) · gabia **[혁주] MD-0 계면 k 탐침 1 점 블록 개정** (gabia 에 DEM 이 돌고 있어 OMP 1 · RAM 여유 16 GB 문턱 · tmux hjmd0k · 2×2×1 · kgy t = 1 ps 좌표 지문 대조 · MD-0 런로그 `gabia_계면_k탐침_블록_개정_DEM_옆_2026_11_20` · kgy 는 남이 4 GB 써서 빠듯해 안 씀) → ⏩ 11-20 11:43 실행기가 GPU 독점 확인에서 물러남 (python3 4,380 MiB · 100 % · 계산 0 · 입력은 그대로) → 사용자가 '지금 같이' 선택 → ✅ **끝 (11-20 13:40 · 112 분 · SCF 17 · 수렴 · 런로그 `gabia_k탐침_끝_2026_11_20`)** → ✅ **MD-0 판정 (11-20 · 8db9bf74) — 두 모델 G1 · G2 통과 (힘 MAE 0.026 · 0.031 eV/Å · 상대 E RMSE 0.32 · 0.48 meV/atom) · k 탐침 미발동** → ✅ MD-1 개정 2 비준 (11-20 · `D-2026-11-20-hyeokju-lzo-md1-amend2` · LPSCl Li 바깥 | 비정질 LZO · 시드 3 · 600 K · 1 ns · P–O · Zr–S 1 ps 지속) → ⏭ kgy 세 시드 동시 (런로그 `hyeokju_lzo_md1_runlog_2026_11_20.json`) · (옛: b2o3 이완 11-16 09:17:51 시작 · tmux b2o3_s9rx · 잡마다 GPU 독점 · 런로그 `9단계_이완_시작_2026_11_16`) · kgy 는 li2s-3 끝 (11-16 판독 · 닫힘) · [혁주] 2a Li₂ZrO₃ 띠틈 끝 (11-17 04:11:57 · 판독 끝) · [혁주] 2a 개정 2 ZrO₂ 띠틈 끝 (11-17 13:43 · 회수 77b9d592) · [혁주] MD-0 UMA 끝 (11-17 15:10 · 회수 55da4fd8) · [혁주] MD-0 DFT 11 점 끝 (kgy 11-17 15:21:30 → 17:11:20 · 실패 0 · 회수 1f5cce90 · R=/home/kgy/work/runs/hj_md0_1117 는 지우지 않는다 — md0_check 가 그 절대경로를 읽는다) · kgy 는 지금 우리 잡 없음.
- (11-20 의 '지금 상태' 머리 · 11-22 에 밀려남) **지금 상태 — 2026-11-20** · ⏸ **대피 (11-20 밤)** — 본 세션이 주간 사용 한도에 걸려 서브 세션으로 옮긴다 · 인계 카드 `kb/projects/handoff_2026_11_20_evacuation.md` (§0 붙여넣기 프롬프트) · 이 카드 커밋이 friendly 세션의 마지막 커밋이다 (대피 세션은 friendly 에 쓰지 않는다 · 복귀는 ff-only · friendly 가 움직였으면 대피 브랜치에서 --no-ff 뒤 ff-only).
- (11-17 ~ 11-20 의 '지금 상태' 머리 · 11-20 에 밀려남) **지금 상태 — 2026-11-17** · ✅ **복귀 끝** — 본 세션이 대피 브랜치 `claude/evac-2026-11-12` (끝 74d5a672) 를 friendly 로 들였다 (복귀 카드 `kb/projects/handoff_2026_11_17_return_to_origin.md` §0 경우 C · friendly 가 37fb17f49 뒤로 litdb 커밋 2 + push 중 4 를 더 올려 `--no-ff` 두 번 · 가상 머지 충돌 0 · 점검 = lint 0 · 결정 193 · 판정 8 · 규약 0 · litdb --check rc 0 · 웹앱 662 통과 · friendly 끝 5be7978e). 대피 인계 (11-12) 는 `kb/projects/handoff_2026_11_12_evacuation.md`. ⟨대피 항목⟩ - **대피 (11-12 오후)**: 이 커밋이 friendly 세션의 마지막 커밋이다 — 대피 세션은 friendly 에 쓰지 않는다 · 복귀는 대피 브랜치에서 먼저 friendly 를 --no-ff 머지 → friendly 는 ff-only. ⏩ **대피 세션 시작 (11-12)**: 브랜치 `claude/evac-2026-11-12` (사용자 선택 · 날짜 이름 새 브랜치 — 09-28 · 10-02 · 10-22 · 11-08 선례 · friendly 끝 `fb3fc7df` (인계 카드 커밋 · 그 위에 다른 커밋 없음) 에서 시작) · 시작 점검 기대값과 같음 (lint 0 · 결정 185 · 판정 8 · 그래프 ✅ · 규약 0 위반 · li2s-3 판독 도구 sha16 60a7ef3ce31d0bb2) · b2o3 블록 v3 지문 확인 (진단 도구 86b359f9… = 70020852 판 · 판 고정 판독기 872d91f7… · 개정 4 결정 active) · CLAUDE.md 는 11-10 복귀 때와 같음 · 원격 블록의 fetch 는 이 브랜치로.

- 이전 머리 **2026-11-17 새벽** — 🔁 **복귀 준비 끝** — `kb/projects/handoff_2026_11_17_return_to_origin.md` (§0 = 본 세션 프롬프트 · §0b = litdb 정리 세션 프롬프트 · 로컬 웹앱 안내). 대피 브랜치가 friendly 끝 37fb17f49 (litdb 정리 228 커밋) 를 먼저 `--no-ff` 머지했다 (9c2276537 · 충돌 1 `litdb/figures/_sources.json` 키 합집합) → friendly 쪽은 `git merge --ff-only origin/claude/evac-2026-11-12`. 대피 인계 (11-12) 는 `kb/projects/handoff_2026_11_12_evacuation.md`.
- 이전 상태 **2026-11-14 오후 (li2s-3 줄)** — **li2s-3 판독**: **판정 보류 (11-14 13:28 · 큐 로그 끝 줄 없음 · 런 valid · 판독 한 번 안 씀 · 수송값 안 열림)** → 카드 개정 4 '큐 끝 줄 유실 인정' (결과 전 · 위임 10-30) → 내부 반박 리뷰 EL 조건부 GO (11-15 · P0 장부 전체 지문 · P1 결정 칸) → 고친 판 dbac0855 (selftest 200 · 변이 32/32) → EL 재확인 GO (11-15) → N-P2-1 시험 넷 → 최종 판 8e1f16a4 (selftest 205 · 변이 36) → ⏭ kgy 블록 (selftest · endline_facts · 대조 잡 v6 · 런로그 `개정4_EL_재확인_2026_11_15`) → 판독 허가 갱신 (언제_읽나 문구 · 그 뒤 허가 고정) · 결정 활성 (위임 10-30) → readout · pressure 한 번 — 옛 블록: kgy 판독 블록 (verify → readout 한 번 → pressure · tmux li2s3ro · 카드 `판독_허가_2단계` · 대조 잡 v3 63fb4bb1 그대로 · 블록은 li2s-3 런로그 `진행_2026_11_14_1309`) · cond550 은 사다리 판독이 자격을 준 뒤 큐 v2 로.
- 이전 상태 **2026-11-13 오후** — b2o3 9 단계 도구 v1 → v6 (Codex EF · EG · EH · EI · EJ NO-GO 고침 · gabia v2–v6 검사 통과 · EK 발송) · 돌고 있는 것: kgy li2s-3 2 단계 12/16 (11-13 10:51 · A11 T750) · 나머지는 지금 상태와 같다.
- 이전 상태 **2026-11-13 오전** — b2o3 9 단계: v1 도구 (selftest 66/66 · 깨기 38/38) · gabia 검사 1 · 2 (8 단계 실제 데이터 결속 통과 · B PP 복사 · 메모리 어림) · Codex EF 발송 대기 · 나머지는 지금 상태와 같다.
- 이전 상태 **2026-11-12 오후** — 돌고 있는 것: gabia b2o3 1 단계 8 단계 39/54 (11-12 14:08 · 끝 ≈ 11-13 오전 10 시 → 블록 v3) · kgy li2s-3 2 단계 8/16 (≈ 80 ps/h · 끝 ≈ 11-14 새벽) · 나머지는 지금 상태와 같다.
- 이전 상태 **2026-11-11 저녁** — 돌고 있는 것: gabia b2o3 8 단계 24/54 · kgy li2s-3 2 단계 4/16 (DEM 잡과 GPU 를 같이 써서 ≈ 55 ps/h · 다음 런 시작 때 GPU 6 GB 문턱에 1 시간 막히면 큐가 멈출 수 있었다 — 11-12 11:18 시작은 4187 MiB 로 통과) · li2s-3 판독 · cascade · 사용자 결정 대기는 지금 상태와 같다 · 웹앱 = cascade 묶음 2 패널 · 메모 접기 · 미결 리스트 · 판정 원장 · Dashboard 글처럼.
- 🔁 **토큰 한도 인계 (11-11 오후)** — `kb/projects/handoff_2026_11_11_token_limit.md` 부터 읽는다 (돌고 있는 것 둘: gabia b2o3 8 단계 → 11-13 오전 블록 v3 · kgy li2s-3 2 단계 → 11-14 새벽 readout · pressure 한 번 · 허가 키 걸림)
- 🔁 **cascade 묶음 2 판독 G2 멈춤 (11-11)** — gabia 회수 bfdf4349 (해시 23 일치) → `--bundle2` rc 2 · Cl 을 F · Br 로 다 바꾼 설계 셋 (TiF4 · ZrBr4 · ZrF4) 은 hull 에 Li6PS5Cl 이 있을 수 없는데 기록기가 기록만 판 (원자 부피) 때문에 그 줄 부피 전체를 거부 (9 줄) · 새 축 값 0 건 → 기록기 · 판독기 고침 (결과 전 · selftest 176 · 31 · 깨기 14/14) · 카드 개정 2 · `D-2026-11-11-cascade-axes-bundle2-amend2` ✅ 사용자 비준 11-11 (active) → gabia 재실행 (회수 4259cb18 · 부피 거부 0) → ✅ **판독 11-11** (막는 게이트 전부 통과 · 순위 축 ① ③ ⑤NCM ⑥ ④ · 선택 As2S3 · BaO · Na2O · SiO2 · SrCl2 · SrO) → 마감 기록 `cascade_axes_bundle2_closed_2026_11_11.json` · `D-2026-11-11-cascade-axes-bundle2-closed` ✅ 사용자 비준 11-11 — **묶음 2 닫힘** (재개는 카드 §9 조건만 · 다음 = DFT 확인 후보 고르기는 새 카드 · 사용자 결정)
- 🆕 `/cascade` 맨 위 '묶음 2 · 원소별 효과' 패널 (두 축 Pareto 그림 · 호스트 대비 표 · 마감 결정 + 판독 sha16 결속 · 시험 8 · 깨기 7/7) — 사용자 '원소의 효과를 pareto 로' · 옛 폴더 2026_11_10 은 판독에 안 씀 · kgy: li2s-3 2 단계 큐 계속 (11-11 13:16 3/16 · 끝 ≈ 11-14 02–03 시)
- ✅ 대조 잡 v3 same = True → 카드 '판독_허가_2단계' (sha256 63fb4bb1…) · ⏭ 16 런 + 큐 끝 줄 뒤 readout · pressure 한 번 · gabia: b2o3 8 단계 17/54 (끝 ≈ 11-13 09:46 → 블록 v3)
- 이전 갱신 **2026-11-10** — 🆕 **cascade 묶음 2 카드 (proposed · 트랙 cascade · 1저자 = 사용자)** `db/properties/cascade_axes_bundle2_estimand_2026_11_10.json` · `D-2026-11-10-cascade-axes-bundle2` — 사용자 '전체 다른 축으로 랭킹' · 'al2s3 al2o3 에 매몰' → 새 축 ④ 작동창 도펀트 행방 · ⑤ 분해 ΔV/V · ⑥ Li 쪽 산물 품질 + 축 ① · ③ · 가중치 없는 약점 순위 (leximin) · GPU 0 → 내부 반박 리뷰 ED (조건부 GO · 문장 1–19 반영 9337cbba) → ✅ **사용자 비준 11-10 (active)** → ⏭ 도구를 계산 전에 커밋 (부피 · 창 갈래 · G3b 대조기 · 판독기 --bundle2) → gabia CPU 블록
- 🔁 **내부 반박 리뷰 회신 둘 (11-10 밤)**: EB (li2s-3 판독 도구) **NO-GO** — P0 생산 프레임 수 기대값 +1 (4001 대 4000 · 올바른 16 런이 전부 invalid → '닫는다') · P1 6 → ✅ 고침 들임 (도구 0697c527 · selftest 83/83 · 깨기 49/49 · 카드 개정 EB · `D-2026-11-10-li2s3-dense-protocol-ensemble-amend2` active 위임 10-30) → ⏭ kgy 새 블록 (control v2 + verify · CPU 검사) · 큐 v2 리뷰는 16 런 판독 전 · EC (b2o3 개정 4 · 진단 도구 v2) **조건부 GO** — P1 2 (gabia 블록 순서 · 도구 지문 · 끝 구조만 걸린 부모 분류) · P2 5 → 도구 v3 를 리뷰 에이전트가 자기 worktree 에서 · 카드 개정 4 문장 A–F · 블록 v3
- ✅ 도구 v3 들임 (sha256 86b359f9 · selftest 87/87 · 깨기 51/51)
- ✅ **개정 4 사용자 비준 11-10 (active · 카드 1dcc5407)** · ⏭ 8 단계 끝 (≈ 11-13 10:03) 뒤 gabia 블록 v3 · 원문 `kb/reviews/internal_E{B,C}_reply_*`
- ⚠ **b2o3 회신 EA (11-10 밤)** — 개정 3 그대로의 최종 판정 보류 · D1 · D2 찬성 · 54 런 계속 → 카드 개정 4 (proposed
- 🔔 사용자 비준) · 진단 도구 고침 · 8 단계 본 판독도 고친 도구 커밋 뒤에만
- ⚠ **li2s-3 회신 DZ NO-GO (11-10 저녁 · P1 6 · P2 3)** — 2 단계 **판독 보류** · 16 런은 계속 돈다 (사후 검증으로만 받는다)
- ⛔ **v1 큐가 멈추면 다시 띄우지 않는다** · 고침 → 편지 EB
- 🔁 **모델 전환 인계 (11-10 18:15 · 같은 세션 · 같은 브랜치)** — `kb/projects/handoff_2026_11_10_model_switch.md` 부터 읽는다 (돌고 있는 것 둘 · 기한 있는 도구 둘 · 사용자 결정 대기 셋)
- ✅ **사용자 '권고대로해' (11-10 저녁)** → b2o3 카드 개정 3 (어닐 시간 진단 · `D-2026-11-10-b2o3-bo-placement-anneal-time-diagnostic` active) · Codex 편지 둘 발송 대기 (DZ li2s-3 · EA b2o3 — 보내는 글 전달)
- ⚠ cascade: 사용자 '내가 생각하기엔 cascade 는 답이 없네' → B 카드 착수 보류 · 닫을지 사용자 결정 대기
- 📚 **cascade 갭 본문 확인 끝 (11-10 · 다섯 편)** — 갭은 서지만 좁아짐 (보고서 '본문 확인 결과' 절)
- 🔔 사용자: 좁아진 B 카드 / A · ▶ **li2s-3 2 단계 발사 (kgy · 11-10 17:17:20 · tmux li2s3s2 · 첫 런 A11 600 K · 16 런 · 끝 ≈ 11-12 저녁 ~ 11-14)** — 결과는 다 끝나고 판독 도구 커밋 뒤 한 번
- ✅ **li2s-3 결정 active (11-10 · `D-2026-11-10-li2s3-dense-protocol-ensemble` · 8ba3eb86)** — 본 카드 · 큐 스크립트 (selftest 21/21 · 깨기 8/8) · ▶ 사용자 kgy 검사 블록 (worktree ~/wt_li2s3 · selftest · DRY_RUN) → 발사 (tmux li2s3s2 · 16 런 · 상한 160 h) · 아래 '설계 초안' 줄은 그 전 상태 · ▶ **li2s-3 설계 초안 (11-10 · 사용자 '이어서해' · 'li2s-2 이게 여기서 끝이라고?')** — `db/properties/lpscl_glass_dense_protocol_ensemble_estimand_2026_11_10.json` (draft · 결정 미등록 · 안 돌림) · 다음 = 사용자 kgy 읽기 블록 한 줄 → 본 카드 · 결정 → 문지기 스크립트 → kgy 2 단계 16 런
- 📚 **논문 에이전트 다섯 (목록 120–124 · cascade 갭 본문 확인)** 실행 중 — 11-10 사용 한도로 둘이 끊겨 다시 이음 · 끝나면 갭 판정
- ✅ **b2o3 8 단계 도는 중 (gabia 단독 · 11-10 09:58:21 시작 · 54 런 × 100 ps · 끝 어림 11-13 오전 · 1 단계 상한 85 GPU-h)** · 파일럿 영수증: 끝 꼴 셋 다 F_B · 에너지는 100 ps 에서도 내려가는 중 (마지막 50 ps 에 0.36 eV · 승자 문턱 0.20)
- 🔔 사용자 결정 대기 — 진단 (런마다 50 ps 프레임 이완) 을 판독 전에 미리 정할지 · 그 쓰임을 Codex 에 물을지 (권고: 둘 다 · 런은 안 세움) · 사용자 로컬 웹앱에서 개념 카드 '산화·환원의 첫 자리' 확인 (11-10 · 사용자 '아 뜬다') · 논문 에이전트 4 편 끝 · ▶ 다음 = 8 단계 끝나면 어닐 판독 (첫 런 2 시간 초과 · 누적 85 GPU-h 초과 예상이면 세우고 보고)
- ✅ **복귀 완료 (11-10 · friendly ← claude/evac-2026-11-08 · fast-forward 60 커밋 · 충돌 0 · 끝 29823ad4 · 점검 기대값: lint 0 · 결정 174 · 판정 8 · 규약 0 · litdb rc 0 · b2o3 69/69 · anneal · inputs 3/3 · neb · 웹앱 642 통과 2 건너뜀 — 이 컨테이너가 얕은 복제라 git 날짜 시험 1 건이 처음엔 실패 → 이력을 더 받아 통과 (들이기 탓 아님))** · 사용자 로컬 웹앱 안내 전달 · 논문 에이전트 2 편 (목록 118 범용 MLIP 적용 영역 · 119 초박막 복합 SE) 진행 · ▶ 다음 = b2o3 7b (gabia · 블록 전달) · **복귀 준비 (11-10 · 사용자 '원래 브랜치로') — 복귀 카드 kb/projects/handoff_2026_11_10_return_to_origin.md** · **li2s-2 트랙 마감 (S1 stop_track · B 1/5 · 사용자 수용)** · **b2o3 7a 파일럿 끝 (78 분) → 7b 는 복귀 뒤** · 2026-11-09 — **b2o3 6 단계 거름 판정 완결 (135 성공 · 합집합 18 · 계획 54 · 파일럿 cfg0040 F_B) → 7a 파일럿 런** · **b2o3 1 단계 6 단계 발사 (gabia · 20:07:12 · 135 이완만 · SEED 20261109)** · **b2o3 v1.3 사용자 비준 (11-09 · 결정 셋 active · 관측창 개정 1 포함) → 1 단계 입력 · 도구 · SEED 20261109 고정 → 기계 상태 확인 뒤 6 단계 발사** · **b2o3 Codex DY 회신 GO (11-09 · 12b8bdef) — 사용자 v1.3 새 비준 대기 → 비준되면 1 단계 발사 블록** · **b2o3 DX 고침 끝 (v1.3 · 12b8bdef · 실행 목적 · 계획 항목 보존 · EOS 입력 · 깨기 22/22) → Codex DY 프롬프트 (발송 전 · 사용자가 보낸다) · 회신 뒤 사용자 새 비준** · **b2o3 DX 회신 NO-GO (11-09) — 새 P1 파일럿 결과 재사용 (실행 목적) · P2 실행기 중복 제거 · EOS 입력 검사 → 고치는 중 → DY** · **b2o3 Codex DX 발송 (11-09 · 사용자) · 회신 대기** · **b2o3 DW 고침 끝 (v1.2 · 93937466 · 판독기 단계 사슬 · 파일럿 시간축 · NaN 기하 · EOS 기준 순서 · selftest 57/57 · 깨기 13/13) → Codex DX 프롬프트 (발송 전 · 사용자가 보낸다) · DX 회신 뒤 비준 다시 묻기** · **b2o3 DW 회신 NO-GO (11-09 · 조건부 비준 미충족) — 판독기 단계 결속 · 파일럿 시간축 · NaN 기하 고치는 중 → DX** · **b2o3 1 단계: 사용자 조건부 비준 ('go면 비준' · Codex DW GO 면 셀구축 v1.1 · 개정 1 v1.1 active → 1 단계 블록) · DW 회신 NO-GO** · **웹앱 개념 카드 '산화·환원의 첫 자리' (`/concept/se_redox_frontier` · 그림 6 장 · Kang 문장 17 · σ\* 반결합 · Li₃PO₄ 두 경로)** (⚠ 대피 브랜치에만 있음 · **복귀 머지 때 사용자에게 확실히 전달** — 인계 카드 §6) · **kgy 디스크 회수 끝 (QE 파동함수만 236.7 GB · 89 → 64 % · 여유 318 GB · 남길 파일 손실 0)** · **포논 빈 캐시 · census B 결합 (v2) · 판 섞기 거부 고침 (DV 후속 단계 조건)** · **관측창 규칙 개정 1 proposed (DV Q7 · 사용자 비준 대기)** · 논문 에이전트 Gil-González 2022 · Liu 2022 갱신 + 116 새 digest (Kang [39–41] 대조 · 진행) · **DV 해제조건 네 묶음 고침 끝 (큐 실패 전파 · 결과 결속 · 생성 짝 · 판독기 `b2o3_bo_readout.py`) → 사용자 비준 대기 + Codex 확인 (편지 DW)** · **Codex DV NO-GO** (1 단계 생산 보류 · 해제조건 네 묶음: 큐 실패 전파 · 실물 결속 · 생성 짝 검증 · 판독기 · 포논 빈 캐시 · B 결합은 각 후속 단계 전) · **Codex DV 프롬프트 준비 (발송 전 · 사용자가 보낸다)** · **셀구축 v1.1 + 카드 개정 1 v1.1 (DU 설계 고침 · DU_대응표) → Codex DV 재리뷰 준비** · **포논 · 골격 판정기 고침 (DU P1-7·8·9 · 09-26 집계 완전 재현)** · **어닐 도구 고침 (DU P1-4 · P2 · selftest 25 · 깨기 5/5)** · **생성기 고침 (DU P1-2·3·P2·Q10 · selftest 38/38 · 깨기 7/7)** + Nd 닫음 확인 (사용자 'Nd는 끝났어') · 6월 Stage 0 원본 없음 (로컬 백업은 EOS 자산뿐) · **Ewald ½ 고침 + 과거 영향 재현** (Nd 09-07 셀 · Q1 후보가 바른 커널에서 바뀜 · 마감 재개 조건 밖 · 사용자 결정 셋 · ⏭-NOW-z29) · **Codex DU NO-GO** (1 단계 보류 · 도구 고침 진행 · 과거 영향 둘: Ewald ½ · 골격 판정기 거리) · 셀구축 v1 정의 + b2o3 카드 개정 1 (본 셀 1×2×5) (⏭-NOW-z29) · b2o3 B·O 배치 UMA 재탐색 카드 (proposed · 비준 대기 · ⏭-NOW-z29) · B 자리 UMA 비교 G4 닫음 + 비준 · b2o3 MD 다시 보기 (사용자 '처음부터 구조를 만들어야 안 흔들리잖아' · 사건이 도펀트 자리 둘에 몰림 · 새 카드 여부 대기 · ⏭-NOW-z29) · 로컬 웹앱 안내 기록 (주간보고는 대피 브랜치에만 · 복귀 때 로컬 되돌리기 · ⏭-NOW-z29) · 주간 정리 11-02 ~ 11-08 게시 (`/weekly` · ⏭-NOW-z29 첫 줄) · li2s-2 B12 탈락 (두 계 다 탈락 하나씩 · 남은 여섯 전부 통과해야 2 단계) · A13 진행 · (11-08) li2s-2 A12 통과 · B12 진행 (14:05) · 대피 세션 시작 13:51 KST · 브랜치 claude/evac-2026-11-08 (사용자 선택 — 시스템 지정 main 은 3 월 빈 초기 커밋이라 안 씀 · 10-22 선례) · friendly 끝 b683040a (인계 카드) 그대로 · 시작 점검 넷 기대값과 같음 (lint 0 · 결정 168 · 규약 0 · 드라이버 1ca75960 · 러너 00e08de0) · 🚚 **대피 11-08** (friendly 토큰 소진 → 서브 대시보드 세션 · 인계 카드 `kb/projects/handoff_2026_11_08_evacuation.md` §0 프롬프트 · 대피 중 friendly 에 쓰지 않는다) · li2s-2 1 단계 kgy 진행 (A11 fail · B11 녹음 통과 · A 는 탈락 하나 남음) · cascade 문헌 갭 보고서 → 🔔 본문 확인 다섯 편 · (11-06) li2s-2 Codex DS NO-GO (P1 1 · P2 1) → 고침 + DT 발송 전 독립 리뷰 3 차 (1 차 P1 · P2 = 내 고침의 구멍 → 고침 · 2 차 P3 → 고침 · 3 차 P0–P2 없음) · 깨기 501/501 → Codex DT 발송 → **회신 DT 조건부 GO** (P2 1 = 시계 설명 → 카드 v14) → 결정 활성 → ▶ **kgy 1 단계 발사 11-06 21:22 KST** (A11 진행 · ⏭-NOW-z29 li2s-2 줄) · 원격 셋 (kgy · gabia · ibb) 유휴 (11-06 사용자 알림 — kgy 는 li2s-2 Codex GO 대기 · 승인된 다른 계산 없음 · cascade 는 방향 (🔔 A · B) 대기) · (같은 날 앞) li2s-2 Codex DR NO-GO → 고침 + DS 발송 전 독립 리뷰 3 차 → Codex DS 발송 · cascade 방향 점검 → ✅ novelty 후보 둘 다 · B 부터 → ✅ 문헌 갭 보고서 (개념 선점 · 도펀트별 숫자 표가 빔) → 🔔 본문 확인 다섯 편 (PDF 또는 호스트 허용 · ⏭-NOW-z29 cascade 줄) · (11-05) li2s-2 Codex DQ NO-GO → 고침 + DR 발송 전 독립 리뷰 9 차 → Codex DR 발송 · cascade 축 ③ V 산물: 맹검 불가 → +U 산물 사후 민감도 (선택 V2O5 → Sb2O5 · SiO2 · → ✅ 축 ①②③ 첫 묶음 마감 비준 · `D-2026-11-05-cascade-axes-bundle-closed`) · cascade 축 ② 판독 (G4 ⛔ · R4 표시만) → 축 ③ Li 금속 음극 판독 — G4 · G7 통과 · 합치기 R3 첫 선택 = V2O5 하나 (R2 모름
- 🔔 사용자 결정 · ⏭-NOW-z29 cascade 줄) · li2s-2 DO 고침 뒤 DP 전 독립 리뷰 둘 → 고침 c8e7f1fc (카드 v9 · selftest 232 · 113 · 깨기 287/287) → **Codex DP 발송 대기** · cascade 축 ① 판독 (게이트 통과 · R1 변별) · 합치는 규칙 비준 · 축 ② 가수분해 카드 비준 → gabia 실행 · 회수 대기 (⏭-NOW-z29 cascade 줄) · cascade v7 마감 비준 (실질_동등_지지 · 회수 924858bf · ⏭-NOW-z29) · Li₂S 승격 비준 (absolute_citable · 예외 hazard · ⏭-NOW-z29) · 탄성 짝 닫힘 (G · E 보고 안 함 · b2o3 영률은 필요해지면 UMA 유한온도 MD 새 카드 · ⏭-NOW-z29) · li2s-2 Codex DG ~ DN NO-GO → 고침 (DN 091689c2) + DO 전 독립 리뷰 셋 (P0 3 갈래 → a5666b7c · 시험 구멍 일곱 07abd5e1 · d3165b1a · 0e0c8739 · Windows 대비 39c02ed7 · 깨기 222 / 222 빨강 (전체 실행 218 · 39c02ed7 + 시험 구멍 넷을 이유 검사로 고친 뒤 다시 4 / 4 · 0e0c8739)) → DO NO-GO → 고침 115aa9eb → DP 발송 전 독립 리뷰 둘 → 고침 c8e7f1fc (카드 v9 · 깨기 287 / 287 빨강 (전체 6eb03a10 빨강 264 · 무효 20 (주석 중간 자리 — 하네스 고침) · 초록 3 (DP18 · DP67 · DP68 — 시험 보강) → c8e7f1fc 에서 그 23 개 23 / 23)) → DP 발송 대기 (⏭-NOW-z29) · Li₂S 4×4×4 판독 C1 통과 · G4 gabia 확인 · 승격 🔔 비준 대기 (⏭-NOW-z29) · Nd 묶음 마감 (Q1 · Q3′ 카드 비준 · MP_07 Bader 닫음 · ELF 후처리 안 함 · ⏭-NOW-z29) · li2s-2 새 트랙 열림 · Codex DF 발송 대기 (⏭-NOW-z29) · Li₂S 4×4×4 사슬 끝 (11-03 08:01 G2b ok · 회수 → C1 판독 대기 · ⏭-NOW-z28 첫 줄) · 탄성 12_m 진행 · cascade v7 38/40 · CEI 12/12 회수 (판독 대기) · MP_07 Bader 갈래 ② → 닫음 (11-03) · 주간 정리 10-26 ~ 11-01 게시 (`/weekly` · ⏭-NOW-z28 첫 줄) · li2s 외부 1저자 확인 위임 (⏭-NOW-z28 첫 줄) · Li₂S 4×4×4 gabia 자동 사슬 실행 중 (06:51 붙듦 걸림 · 12_p 뒤 P1 → NEB · ⏭-NOW-z28) · NiP₂O₆ 띠틈 재추출 (판독 전 · ⏭-NOW-z27) · NdO 4.5 DFT Methods 본문판 · SI 판 (B₂O₃ 꼴 · ⏭-NOW-z28) · cascade v7 재개 결정 (상한 592 · CEI 끝나면 자동 · ⏭-NOW-z28) · CEI 생성물 11 종 띠틈 카드·도구 (1저자 박재현 요청 · kgy · gabia 조회 대기 · ⏭-NOW-z27) · 웹앱 최신화 · litdb 9 편 병합 · NdO Intro 2–5문단 · O 산화 근거 = 방향만 · 장벽 비교는 원고 그대로 (사용자) (⏭-NOW-z26) · 본 세션 복귀 · W_ad 해제 발송 · cascade 게이트 ≈ 33/40 🔔 · NdO 원고 같이 읽기 (⏭-NOW-z25) · 대피 마감 · friendly 복귀 카드 handoff_2026_10_26_return_to_origin.md (fast-forward · 충돌 0 · ⏭-NOW-z24) · 주간 정리 10-19~10-25 (⏭-NOW-z23) · 대피 브랜치 claude/evac-2026-10-22 (⏭-NOW-z22 · 사용자 결정 셋 · W_ad CZ 고침 · 발송 전 자체 검토 고침 셋 · 묶음 v2 다시 빌드 b9450f6f… · 편지 DB → NO-GO → 해제조건 넷 + P2 고침 → 묶음 v3 bf7b2ac9… → 편지 DC → NO-GO (P1 2) → DC 고침 → 묶음 v4 39522906… → 편지 DD → NO-GO (P1 2) → DD 고침 → 묶음 v5 714324cc… → 편지 DE → **GO** → 업체 zip dc4047e3… → **업체 발송 10-23** (파일럿 반송 대기) · Nd S 빈자리 마감 비준) · 대피 (서브 대시보드 · 인계 카드 handoff_2026_10_22_evacuation.md · ⏭-NOW-z21) · W_ad CZ NO-GO → 고침 설계는 인계 카드 §2 · W_ad 외주 2차 ② 이완 · 봉인 (G1p ③ 기준 고침) · ④ UMA 단일점 · ⑤ VASP 묶음 빌드 → Codex CZ 발송 대기 (⏭-NOW-z17 ② 줄) · li2s 밀도 기준 1.88 원문 확인 (사용자 PDF · Sakuda 2013 p.2 · p.5 = 75Li₂S·25P₂S₅ 열간프레스 유리 펠릿 · 결정 아님 → litdb §13 · 편지 DA 문단 정정) · B₂O₃ Methods 본문 압축판 · SI 전체판 → 사용자가 1저자에게 송부 (⏭-NOW-z20) · B₂O₃ Methods 문장별 읽기 1–3 (smearing 0.01→0.01–0.02 Ry 정정 · 참고문헌 19 · LPSC1.6/O-LPSC1.6 k 격자 확인 → 본문 반영) · 10-20: 본 세션 복귀 (서브 세션 135 커밋 빨리감기) · Nd S 빈자리 v2 판독 = 구분 안 됨 (금속성 단서) · 마감 제안 (⏭-NOW-z19) · li2s 모델 검증 (BVSE 끝 · UMA 경로 kgy 끝 · 회수 ✓ · QE = Nd EOS 뒤 → 편지 DA ≈ 10-27) · Nd 전하 떼어내기 v1 = 바늘 셀이라 정의 안 됨 → 중성 S 빈자리 v2 비준 · gabia ndsvac 09:21 발사 · **본 세션 복귀 카드** `handoff_2026_10_20_return_to_origin.md` · cascade 정지 (DEM) (⏭-NOW-z18) · Nd EOS 점마다 ≈ 18.6 h → 12 점 끝 ≈ 10-26 · W_ad 2차 ③ 깨기 23/23 · ④ 러너 · CZ 초안 (⏭-NOW-z17) · W_ad 외주 2차 빌드 ①②③ · Nd EOS 맞춤 도구 결과 전 (⏭-NOW-z17) · kgy 전원 끊김 재시작 (⏭-NOW-z16 끝 줄) · 10-16 세미나 당일 (⏭-NOW-z16 · 1부 대본 쉬운 판 · Docs 대본 · 자세한 설명 · 노트 붙여넣기) · 10-15 저녁 → 10-16 (⏭-NOW-z15 · 사용자가 서브 세션으로 이어받음): 세미나 사용자 8쪽 (1단계 파이프라인) **최종 확정** (5793ed5) → 사용자 9쪽 (슬림판 8장 · 9월 감사) ✅ 설명 두 번 (빨간 블록판 · 필드 용어 교체본) · 교체본 pptx 는 사용자에게 · 대본 §8 (3b026679 · 8179968f · 76574667) · 디펜스 S8 → 사용자 10쪽 (슬림판 9장 · 배치 표본과 MLIP 완화) ✅ **최종** (사용자 자기 판 · 13011218) → 사용자 11쪽 (슬림판 10장 · DFT 기준 계산) 교체본 v2 전달 → 사용자가 자기 판으로 고치는 중 (탄성 불렛 상태 구절 뺌 · relaxed-ion 제안 · 1단계 UMA 탄성도 relaxed-ion 이었다 — b8c4f873) → 사용자 12쪽 (슬림판 11장 · 안정창) ✅ **최종** (10-16 · 정의 · 옛 하한 1.242 V 를 그림에 · 91 개 재계산 · 0.423 vs 0.898 V · MP 약어 상자 · 출처 두 편 · 대본 §11 · 디펜스 S11) → 부록 장 (08-18 'Step 3' 부피 필터를 두 기준 부피로 · 100 → 1,284) **교체본 전달 · 사용자 확인 대기** → 사용자 13–14쪽 (파일럿) → 한 장 ✅ **최종** (10-16 · 사용자 판 = 교체본 v1 + 출처 셋 He → Jung → Phuthi in press · 셋째 불렛 세 갈래 한 줄 · 둘째 불렛 'fitting window' (매달린 분사 고침) · Jung 그림 '(b)' 지움 — 전부 반영 · 진행표 뺌 · 불렛 넷 콜론 없음 · 문헌 그림 둘 캡션 · 대본 §12 (판정 세 갈래 · 탐침 대표 쌍) · 디펜스 S13 질문 셋 (진행 · 탐침 선택 효과 · 600 K 를 400 ps 로)) → 부록 25 · 26쪽 검토 (10-16): 26쪽 BVSE 그림 각주 *'valleys are low-energy regions'* 가 그림 정의 (높이 = Li 이 들어가기 쉬운 정도) 와 **반대** · *'not a screened candidate'* 는 B₂O₃ 가 91 개 안에 있어 헷갈림 → 불렛 · 각주 교체안 전달 (⚠ 같은 틀린 각주가 레포 빌더 `build_cascade_briefing_2026_10.py` 백업 장에 남아 있다 — 사용자 덱이 정본이라 이번엔 안 고침 · 빌더를 다시 돌리면 고칠 것) · 25쪽은 3,615 (본 배치) vs 3,675 (8월 재실행 60 포함) 표기 · 19.56 (같은 MLIP 로 다시 완화한 DFT 호스트) vs 11쪽 19.55
- ⚠ 사용자 판 (10-16) 은 캡션을 '3675' 로 바꿨다 — 그림은 3,515 + 100 = **3,615** 라 되돌리라고 알림 · 25쪽 쪽 번호 '1' (한 장짜리 교체본에서 따라옴) · 28쪽 BVSE 는 교체안 그대로 반영 ✅ → → 사용자 3–7쪽 다섯 장 검토 (처음 보는 사람 기준 · 계산 용어 · 보편성) 전달 — 3쪽은 그대로 (사용자 · 캡션 약어 · 콜론 불렛 제안 안 씀) · 6쪽 this work host 'argyrodite' (사용자 판) · 7쪽 숫자 원장 대조 일치 → 다음 다섯 장 → 사용자 14 · 15쪽 ✅ **최종** (10-16 · 14쪽 제목 'Plan' 은 사용자 판 · 15쪽 질문 셋 · 설명 전달) — 사용자 틀 유지 (점선 상자 이름 'Milestones' → 'Next steps' (사용자 *'milestones이라는 단어를 쓰나'* · 랩 덱에 없던 말) + Phuthi 그림 · 사용자 *'이걸 잘 수정해서 reference 빼고 등등'*) · 제목 Results & Discussion · ■ Future plans · 항목 1–3 에 Stage 이름 (사용자 *'stage 2 라는 이름은'*) · 10-15 결정에 맞춤 ('ranking margin' · 'run scope' 없앰) · 'Literature:' · 'Reproduced from' 줄 → 캡션 + 오른쪽 위 출처 · 맨 아래 줄 콜론 없앰 / 15쪽 Discussion points = **교수님이 경험으로 답할 질문 넷** (사용자 *'우리거에 너무 치중'* 뒤 바꿈 · 초안) · 요약 장 없음 (사용자) · 대본 §14 · §15 · 디펜스 S14 · cascade 목적 정정 `D-2026-10-15-cascade-objective-scope` (다축 · D_rel 은 한 축 · 09-12 결정 대체) · 축 확장 계획 `D-2026-10-15-cascade-screening-axes-plan` (D_rel 판독 뒤 · 계산 승인 아님 · BVSE · 계면 반응성 녹여낼 조건 포함) · 디펜스 S7 Q&A 다수 (가중치 · 25 % 필터 · 693 · BVSE/계면 · B₂O₃) · V5 검사기 SCF 계약 검토 (4050264) · W_ad 탄소 카드 · 개정 4 v2 (1aa9d7a · 세미나 뒤 선택 3 건) / 10-15: W_ad V5 VASP 반송 (G3 PASS · G4 INCOMPLETE → 은 쪽 '미완료' · kgy UMA 단일점 대기 · DEM 회신 10 초안) · Nd 자리 DFT kgy 대기열 (site10_uma 뒤) · 세미나 8장 두 판 · 9장 어닐 히스토그램 · 7장 Origin CSV · 10-14 저녁: 10-14 저녁: 녹는 에너지 러너 (gabia CPU · 실행 대기) · 8장 화면에 에너지 기준 블록 · 10-14 (⏭-NOW-z14): cascade 1단계 보충 (As₂S₃ 안정창·계면 91 · 계면 산물 재생성 · HOLD 유지) · 8쪽 = 파이프라인 박스 / 10-13 (⏭-NOW-z13): 세미나가 금 10-16 으로 미뤄짐 · 덱 2–6장 확정 · 다섯 논문 원문 대조 (Miara digest 새로) · cascade v7 14/40 (재부팅 뒤 1.5 배 느림) · li2s 대조 B 회수는 10-12 에 끝 · li2s 대조 B 600 K 발사 (kgy seed1 · gabia seed2) · litdb 세미나 여섯 편 병합
- 🔔 우리 DFT 기준선 결정 3 건 대기 / 10-12 밤 (⏭-NOW-z12): 10-13 연구세미나 덱 (cascade 진행 브리핑 19장 · 원장 정독 반영 — 91 전부 완화 · 9월 재건 장 · 스토리라인·대본·디펜스 · 장별 Origin CSV · 슬림판 (08-18 문법 · 문헌 그림 5) · 미감 리뷰 CW 회신 반영 (조건부 GO · P0 3 + P1)) · li2s 대조 B 담금질 5 시드 회수 끝 (faa6dac · e9b03863 · 해시 대조 OK) · 10-12: kgy 재부팅 (01:11) 으로 cascade 러너·P1_Al2O3_G 끊김 → 09:51 이어받기 (--settle 6.8444 · 누적 101.10 · 12/40 · 새 worktree ~/wt_cv7main_1012 · 감시 유령 줄 고침) · Li₃Nd r2 BFGS 이력 승계 확인 (49 · |F| 0.0264) · 10-11: gabia 탄성 13_m 잠정 정지 (BFGS 171 · 이력 보존) → Li₃Nd P0-2 control r2 재개 (restart · 옛 드라이버의 EXIT→수렴 오판 고침) · Li₂S 셀 수렴은 09-01 카드 (30 meV · 4×4×4 = gabia 단독 + 메모리 재프로브) 로 정렬 · li2s 대조 B 담금질 5 시드 끝 (외부 1저자 트랙 · 다음 = 회수 → 시드 게이트 → 600 K) · 10-09 (⏭-NOW-z11): Li₂S NEB 셀 수렴 카드·결정 proposed · kgy GPU 2×2×2 대조 준비 · 10-07 (⏭-NOW-z10): cascade v7 탐침 끝 → **T* = 1000 K** (7 런 · 73.07 / 141 GPU-h · 회수 cca58f1e · SHA256SUMS 22) · 본 라운드 상한 결정 proposed (461.4 GPU-h = 단가 최댓값 11.5341 × 40 · 사용자 비준 대기) · litdb Phuthi 2026 Chem. Mater. MLIP 관점 (J-59) · DEM 9차 회신 보관 · 다음 DEM 편지는 V5 반송 뒤 한 번에 (🔔) · 10-06 (⏭-NOW-z9): 10-06 (⏭-NOW-z9): P1b (b) k9 넷 8 잡 끝 → 회수 bc2a0200 → 레포 재집계 = kgy → 사전 규칙 REPLACE → 새 마감 카드 + 결정 비준 (active · 마감 (a′) superseded 재봉인) · DEM 회신 9 초안에 §5b 덧붙임 (발송 대기) · CEI 주 서술 = 쉬운 스토리 4단계 (원고 틀 카드 머리 · 스토리 그림) · litdb ⭐ lee2025 Science 할라이드 편석 (본문+SM) · 10-05 밤 늦게 (⏭-NOW-z8 · origin 복귀 완료): evac 65 커밋 no-ff 병합 4dcfc22 · 충돌 0 · ■2 점검 전부 기대값 (웹앱 637 passed · 환경 누락 패키지만) · convention 1 위반 = evac 끝부터 있던 WINDOW_AUX → 줄 표시 181fbe4 · 10-05 밤 (⏭-NOW-z7 · 대피 세션 마감): origin 복귀 카드 (no-ff · 가상 병합 충돌 0 · 웹앱 637 passed) · 원격 = kgy cascade v7 · li2s 대조 seed1 · P1b k9 넷 / gabia 탄성 · li2s 대조 seed3 · 10-05 (⏭-NOW-z6 계속): li2s 회신 CQ 수령 → v2-2 확정 · v2 마감 기록 (결정 proposed · 비준 대기) · 캠페인 계속 = 대조 계 a-Li₃PS₄ 새 카드 · p90² 측정 대기 · 10-04 (⏭-NOW-z6 계속): li2s v2 판독 N550 2/5 · N600 5/5 → v2-2 (규칙 적용 · 확정은 외부 1저자 · 편지 CQ 발송 대기) · cascade v7 탐침 800 K 탈락 · 1000 K H0 s1 통과 · 주간 정리 09-28~10-04 게시 + 화면 갱신 (W 값 정정) · 신간 2편 논문 에이전트 · 10-03 (대피 세션 claude/evac-2026-10-02 · ⏭-NOW-z6): P1b 기계 대조 G1 PASS · 이완 2/5 · li2s v2 10/10 끝 (결과 미열람 · 편지 CO 발송 대기) · 편지 CP 회신 → v7 카드 + 개정 비준 active (판독기 온도 결속 · 400 ps · 대표 쌍 탐침
- ⏩ 러너 작성 ✅ selftest 81 · 깨기 26/26 · kgy 실행 승인 → 사전점검 블록) · litdb 신간 3편 · 10-02: 점착 P1b (Ag(111)|흑연) 카드·입력 · kgy 실행 대기 (결정 proposed · 사용자 비준 뒤) · V2 registry 넷이 대칭으로 둘이었다 · 편지 CP 발송 보류 · 10-01: cascade D_rel 파일럿 마감 (⏭-NOW-z4 · v6 방법상 무효 · 자격 0/40 · 판독기 곡선 정의 정정) · cascade 화면 fail-closed 해제 (깔때기 G2 정정 창 · OCV 빈칸 = 안정창 없음 21 탈락 · v3_pinned 82 행 정정) · D_rel v7 탐침 카드 초안 · W_ad SE 쌍 UMA+D3 예측 결과 기록 · DEM 회신 9 초안 (발송 대기) · 탄성 23_m 재개 · li2s v2 두 기계 진행 (편지 CO 발송 대기). 그 앞 ⏭-NOW-z3 (SDCP C-12 v42 1단계 회신 보관·재검증 · 1저자 결정으로 닫음 · 2단계 보류 · CEI 페이지 §4 이하 점검·PDOS 셀 정정·실험 쪽 1저자에게 송부). 그 앞 ⏭-NOW-z2 (origin 복귀 머지 · CEI 화면 줄임 · Li 맞춤 가산성 GA 통과). 그 앞 ⏭-NOW-z: 대피 세션 마감: origin 복귀 카드 kb/projects/handoff_2026_09_29_return_to_origin.md (§0 붙여넣기 프롬프트) · 머지 요청 최종 (fast-forward · 충돌 0) · 원격은 gabia 탄성 23_p 재개 + li2s 4 런 큐 · V100 WAD-CC · kgy 꺼짐. 그 전 경과: 대피 세션 (evac 브랜치 · 머지 요청 문서 kb/projects/merge_request_2026_09_28.md · li2s 600 K·465 K 발사 · CEI §0 환원 열 정정 · CEI 화면 전체를 Nd x = 0.02 로 전환 · Li 장부 기울기 = 항등식 · x = 0.10 곡률 사전등록). 그 앞 ⏭-NOW-y 는 09-28 새벽: 주간보고 09-21~27 게시 · 서브 브랜치 대피 인계 카드. 원격 실행 상태는 ⏭-NOW-x 마지막 실측(09-27 14:02) 그대로 — gabia V4 본 잡 9 개 진행(bound 끝 · 남은 8) · 탄성 23_p EXIT 정지(BFGS 67 · 새 러너로 재개) · V5 VASP 준비본 v6 Codex CK GO → 1저자 비준 대기 · li2s 편지 CH 회신 대기. 앞 블록 ⏭-NOW-x 는 09-26 저녁 → 09-27, ⏭-NOW-w 는 09-24 아침, ⏭-NOW-v·u 는 09-22

</details>
>
> ⚠ 2026-09-28 정정 — 이 머리 줄이 **굵게 표시를 굵게 안에 겹쳐** 적혀 있어서 대시보드에 `**` 가 글자로 새고
> `test_no_literal_bold_markers_in_rendered_body` 가 빨간불이었다 (09-27 CK GO 갱신 때 생김). 머리 줄에는 굵게를 한 겹만 쓴다.

> 순서가 있다. 앞이 끝나야 뒤가 뜻이 있다.
>
> ⚠ **이 절의 상태 문장은 실측으로만 쓴다.** 2026-09-07 까지 여기 머리가 "ORCA 8잡 실행 중"
> 이었는데 같은 날 실측은 **프로세스 0개**였다 — 워처·기억이 아니라 `ps`·receipt·git log 로
> 받친다(`kb/projects/restart_runbook_2026_09_07.md`). 세션을 닫을 때 이 절을 갱신한다.

<details><summary>지난 세션 인계 기록 — ⏭-NOW (2026-09-10) ~ ⏭-NOW-z29 (2026-11-03) · 원문 그대로 (최신 먼저 · 53 절 · 2026-11-11 에 접음)</summary>

### ⏭-NOW-z29. 2026-11-03 — Li₂S 4×4×4 판독 (C1 통과 · 승격 제안) · 탄성 12_m (마지막 점) · Nd 마감 · li2s 결론 질문
- 📰 **주간 정리 11-02 ~ 11-08 게시 (11-09 · 사용자 *'일주일동안 한거 다시 주간보고하게 webapp 갱신해줘'* · 대피 브랜치)** — `kb/reports/weekly_2026_11_08.md` = `/weekly` 기본 문서 · 작업 기록 (`/log`) 에 11-09 항목 + 11-02 ~ 11-08 빈 구간 표시 (커밋 222 · 실측 명령은 `webapp/app.py` JOURNAL_GAPS 주석). 그림 1 = cascade v7 부모별 ln[D(P1)/D(P2)] · 95 % 구간 · 등가영역 (`tools/figures/fig_weekly_2026_11_08.py` · 마감 `1_확정` 과 판독 JSON 을 서로 대조해 어긋나면 안 그림 · 절대 D 는 안 읽음 · selftest 11 · 깨기 7/7 · Origin CSV `weekly_cascade_v7_equivalence_origin_2026_11_08.csv`). 본문 숫자 · 인용문은 원장과 대조해 고쳤다 (cascade 범위 문장을 마감 §2 ① 그대로 · 탄성 '14:18' 은 끝난 시각이 아니라 watch 로 본 시각).
- ⚠ **로컬 웹앱 (127.0.0.1:5001) 은 로컬 체크아웃을 읽는다 (11-09 사용자 *'webapp 갱신 됐어?'* → *'관련해서 기록만 해줘'*)** — 주간 정리 11-08 (`964bea9f`) · A13 기록 (`c522c2a5`) 은 대피 브랜치 `claude/evac-2026-11-08` 에만 있다 (friendly 는 `b683040a` 그대로) → 로컬이 friendly 면 화면에 안 보인다. 지금 보기 = 로컬에서 `git fetch origin claude/evac-2026-11-08 && git switch claude/evac-2026-11-08` (웹앱은 `use_reloader=True` 라 파일이 바뀌면 다시 뜸 · 빈 구간 줄 (`app.py` JOURNAL_GAPS) 이 안 보이면 재시작) · 복귀 때 보기 = friendly ff 머지 뒤 `git pull --ff-only`. 사용자가 로컬을 옮겼는지는 **미확인** (기록만 요청) → ⏭ 복귀 카드 §0 에 두 경우를 다 적는다: 로컬이 evac 에 있으면 `git switch claude/friendly-meitner-lldvar && git pull --ff-only` · friendly 에 있으면 `git pull --ff-only` (09-28 선례 — 안 되돌리면 그 뒤 friendly 에 쌓이는 것이 로컬 화면에 안 보인다 · 인계 카드 `handoff_2026_11_08_evacuation.md` §6 체크리스트에 올림).
- 🔎 **b2o3 MD 다시 보기 (11-09 · 트랙 b2o3 UMA-MD · 1저자 = 사용자 · 사용자 *'b2o3 md 관련한거 … 더 발전시킬 수 있는거 있나 · 아님 처음부터 b2o3 구조를 만들어야지 구조가 안흔들리잖아'*)** — 계산 0 사후 탐색 `db/properties/b2o3_eventrate_site_localization_2026_11_09.json` (판정 아님 · 마감 · 봉인 문장 그대로): 모든 b2o3 런이 **배치 하나** (128 원자 챔피언 · 512 원자는 2×2×1 복사 · cfg0) 였고, 사건 (15 런) 이 골격 자리 9 곳에 몰렸다 — B30 의 BS₃ 의 S 셋 (각 10–11 런) · O 둘 단 PS₂O₂ (P29 · 8 런) · 그 옆 Cl · S. **같은 셀의 B31 BS₃ 와 PS₃O (P92) 는 15 런 내내 0** · 보통 자리는 B 에서 15–18 Å. 사건 수는 400 ps 내내 거의 그대로 (297 → 260) · 새로 움직이는 원자는 앞쪽에 몰림 (175 대 40). 셀 모양만의 탓은 아니다 (modelc 도 같은 폭 5.7 Å 셀에서 16 런 다 단단 · 공정성 감사 09-10). ⏭ 제안 (사용자 결정 대기): 배치를 여러 개 새로 만들고 (B–O 결합 꼴 포함 · 대조군과 같은 상자형 셀 · **에너지로만 고름** — 흔들림을 보고 고르지 않는다) 골격 게이트부터 재는 새 카드 → 통과하면 그때 전도도 카드 (마감 재개 조건 (a)(b)(c)). ⏸ 같은 날 앞서 고른 'B 자리 UMA 비교 G4 닫기 + 비준' · 'B 자리 DFT 카드' 는 사용자 *'ㄴㄴ b2o3 md 관련한거 얘기한거였어'* 로 **기록 안 하고 멈춤** (확인 뒤 기록) · ⏩ **11-09 확인**: B 자리 UMA 비교는 G4 안 하고 닫고 카드 비준 (`D-2026-11-09-b2o3-site-screen-g4-close` · `D-2026-10-14-b2o3-site-screen` active · 결과 뒤 · 글자 그대로 · 남는 문장은 'UMA 로는 경계선이다' 뿐) · B 자리 DFT 카드는 안 씀 · b2o3 MD 는 **새 카드 쓰기** (사용자 '카드 쓰기' + *'한번 UMA로 다시 b랑 O 위치 관련해서 선호하는 site preference를 발전된 코드로 탐색해볼까'* → 1 단계 = UMA B·O 배치 탐색).
- 🧪 **b2o3 B·O 배치 UMA 재탐색 카드 (11-09 · proposed · 트랙 b2o3 UMA-MD · 1저자 = 사용자)** — `db/properties/b2o3_bo_placement_estimand_2026_11_09.json` · `D-2026-11-09-b2o3-bo-placement-uma`. 1 단계: modelc (2,2,1) 20 f.u. (세 방향 ≥ 11 Å · 할로겐 고정) · 옛 챔피언과 같은 농도 (Li116P16B4S82O6Cl32) · Ewald 바탕 배치 12 × O 꼴 세 가족 (B–O · P–O · 자유 S) = 36 구조 · UMA 500 K 20 ps 어닐 + 이완 → 가족 최저 · 짝 비교 (여유 0.20 eV/B₂O₃) → 가족마다 최저 둘 DFT 단일점 (gabia · 여유 0.10) · k 탐침. 2 단계 (판독 + 사용자 발사 뒤 · 지금 정함): 에너지만으로 고른 3 배치 × 600/650/700 K × 시드 2 × 400 ps + 같은 셀 modelc 대조 6 런 · 사건 합 ≤ 2 단단 / ≥ 12 움직임. 선행 작업 (결과 전): 생성기 `b2o3_enumerate.py` 의 '자리 모자라면 PS₄ 전체로 조용히 넘어감' 막기 · `--fix_halogen` · 조성 검사 · gabia 실행기 · 판독기 · (2 단계 전) 사건 집계에 B 중심. 상한 1 단계 UMA 50 · DFT 30 · 2 단계 200 GPU-h. ⏭ 사용자 비준. ⏩ **11-09 비준 (결과 전)** — AskUserQuestion '비준 — 선행 작업부터 (Recommended)' → `D-2026-11-09-b2o3-bo-placement-uma` active · ⏭ 선행 작업 P1 (생성기) → 후보 36 → P2 (gabia 실행기) → gabia 점검 블록 (검사용) → 1 단계 발사. ⏩ **11-09 ⚠ 2 단계 온도 다시 엶 (사용자 지적)** — 카드 §8 의 600/650/700 K 는 09-23 사건 빈도 카드 (옛 챔피언이 800/1000 K 에서 포화라 개시 구간을 잰 것) 에서 **이유 표기 없이 옮긴 것**이다 — 표준 (MLIP-MD 600/800/1000 K · 대조 modelc · lpsocl 0 사건도 그 온도) 에서 벗어난다는 말을 카드 · 요약에 안 썼고, 비준 창에도 안 보였다. 2 단계 온도는 미결 (사용자 결정 뒤 결과 전 개정) · 사용자 요청으로 셀 구축 전 과정을 6 월 파이프라인과 나란히 다시 읊는 중 · 선행 작업 (P1 생성기) 은 그 검토 뒤로 멈춤. ⏩ **11-09 ⚠ 카드 §1b 셀 근거 틀림 (자체 발견)** — '면내 ≳ 11 Å 에서 Dcc 수렴 (LPSOCl 형상 비교 08-27)' 은 같은 파일 `📬_150ps_재검` 에서 **철회된 관찰** (`⛔_철회_2_Dcc수렴` · 70 ps 일치 1.3 % → 150 ps 12.4 %) 이다. 살아 있는 것: 면내 5.7 Å 셀은 확산이 34–42 % 낮다 (제약 확실) · 2×2×2 (11.4 Å · 종횡비 5) 와 3×3×1 (17 Å · 1.7) 의 Tr/3 가 14.4 % 다르다 (1 시드) — **11 Å 면 충분하다는 근거는 없다**. 셀 선택 (2,2,1) 대 대조군과 같은 (3,3,1) 은 사용자 검토 뒤 결과 전 개정으로 고친다. ⏩ **11-09 셀구축 v1 정의 · 개정 1 · Codex DU** — 사용자 *'이 과정을 셀구축 이라고 정의해서 원장에 기록하고 … codex 리뷰'* + *'post-processing (band gap, dos) … 노하우 … phonon … 열적으로도 안정한지'* + *'2*2*5는 너무 커져서 안되 그럼 취소'*: `db/properties/cell_construction_protocol_v1_2026_11_09.json` (`D-2026-11-09-cell-construction-protocol-v1` proposed · 0–13 단계 · [기존]/[제안] 꼬리표 · b2o3 MD 시행착오 15 줄 → 규칙 · 11 안정성 (UMA Γ 포논 · 300/600/800/1000 K 골격 게이트 + 같은 셀 대조 · hull 꼬리표) · 12 후처리 모듈 (띠틈 R1–R6 · DOS 창 · Bader 게이트 · ELF · ICOHP · BVSE · 탄성 · 수송 MD)) · 카드 `개정_1_셀구축_v1_2026_11_09` (`D-2026-11-09-b2o3-bo-placement-amend1` proposed · 본 셀 **1×2×5** (128 원자 · 최소 폭 5.72 Å 선언 · 같은 셀 modelc 대조) · B 45 전수 × 세 꼴 · DFT k 3×2×1 (탐침 4×2×1) · 띠틈 nscf 7×4×2 · 합계 어림 130–200 GPU-h). ⏭ 사용자가 `kb/reviews/codex_DU_prompt_cell_construction_v1_2026_11_09.md` 의 보내는 글을 Codex 에 발송 (기준 커밋 af6b9464 · 브랜치 claude/evac-2026-11-08) → 회신 원문 보존 → 고침 → 사용자 비준 → 선행 도구 고침 → 1 단계. ⏩ **11-09 DU 회신 NO-GO** (`kb/reviews/codex_DU_reply_cell_construction_v1_2026_11_09.md` 원문 · 기준 af6b9464 · 생산 계산 없음 · 합성 시험 재현): 1 단계 전 P1 — ① `b2o3_enumerate.ewald_matrix` 역격자 항 ½ 이중 (α 바꾸면 에너지가 −3.51 → −7.56 eV · 독립 합 −2.931 · 순위 반전 재현) ② Li 공공 대칭 경로는 원리상 공공을 못 만든다 ③ Ewald 반올림 중복 제거는 다른 구조를 버린다 (45 그대로) ④ `run_anneal.py` 재개가 이름만 봐서 입력 · 시간 변경과 실패를 무시 · 실행기 20 ps 고정 · DFT 전 P1 — ⑤ k 탐침이 가족 대비를 못 볼 수 있음 · 회색 경계 ⑥ 최종 셋 중 둘은 DFT 이완본이 없음 (계보) · 포논 · MD 전 P1 — ⑦ `uma_phonon.py` 캐시가 다른 구조 힘 재사용 ⑧ 허수 모드가 있어도 '국소 최소' 출력 ⑨ `framework_site_census.py` 비직교 셀 최소상 오측정 (2.900 → 4.932 Å 거짓 이탈) · NaN 통과. P2: 이완 거짓 미수렴 · 할로겐 재배치 경로 옛 freeS · 유효 설정 한곳 확정 · 절차 요약 구판 잔재. Q: 봉인 문장 '옛 흔들림은 옛 배치 쪽' 삭제 · 승자 = 최저 대 차저 · 관측창은 기대 1 사건 (63 %) · 95 % 검출 ≈ 0.68 eV · 2 단계는 '낮은 관측 사건 수' 범주 (전도도 자격 아님). ⚠ **과거 영향 (자체 판단 · 확인 필요)**: Ewald ½ 는 6 월 챔피언 Stage 0 · 10-14 B/Nd 자리 비교 후보 · Nd Q1 Rietveld 후보 고르기에 쓰였다 · 골격 판정기 거리 오류는 09-26 b2o3 사건 빈도 · 대조 (box331) 셈에 쓰였다 → 고친 도구로 다시 재는 원격 블록 필요 (검사용 CPU). ⏭ 도구 고침 (selftest 음성 + 깨기) → 과거 영향 기록 · 재검 → 설계 고침 → DV 재리뷰. ⏩ **11-09 Ewald ½ 고침 (DU P1-1)** — `tools/doping/b2o3_enumerate.py::ewald_matrix` selftest 18/18 (외부 기준 Madelung · α 불변 · 깨기 M1 → 8 빨강) · 과거 영향 재현 `db/properties/ewald_recip_half_impact_2026_11_09.json`: ① 6월 Stage 0 (재구성 · seed 미확인) B 쌍 상위 셋 같음 · 전체 배치 top300 겹침 176/300 · ② Nd 09-07 n4/n5 셀 (CEI/Nd 계산 바탕 셀) = 옛 커널 1 등 · 바른 커널 top10 과 0/10 · n5 는 새 최저보다 +1.04 eV (top10 밖) — 셀 안 비교값은 그대로 · 바뀌는 건 선택 근거 · ③ 10-14 modelc10 MLi 4/6 (UMA 최저 후보는 남음 → G4 닫음 유지) · ④ Nd Q1 후보 0/23 (Q1 최저 MLi_04 · MP_07 도 바뀜) — Q1 마감 재개 조건 밖이라 **다시 열지 않음** · 새 카드 · 메시지 한 줄 · 6월 원본 대조 = 사용자 결정. ⏩ **11-09 생성기 고침 (DU P1-2 · P1-3 · P2 · Q10)** — `tools/doping/b2o3_enumerate.py`: spglib 경로 제거 (원리상 공공 안 생김) · void 탐색을 명시한 생성법으로 + 실제 host 거리 검증 (Li–Li ≥ 2.1 · Li–양이온 ≥ 2.6 Å **[제안]** · 27-이미지 최소상 — 옛 감싸기는 수직폭 5.72 Å 셀에서 3.25 Å 배위가 정확하지 않았다) · Li 채우기 쌍 제약 + 전수 (C ≤ 10⁶ · 1×2×5 에서 욕심이 18/45 B 배치에서 최저를 놓침 · 최대 1.10 eV) · O 꼴 가족 모자라면 멈춤 · free_s = 배치의 실제 S · `--fix_halogen` · O 없는 바탕 `base_noO/` · 조성 · 전하 검사 · `manifest.json` + `--verify` · 1×2×5 실행 시험 45 바탕 × 3 = 135 · 22 s. 추가 발견 (`ewald_recip_half_impact_2026_11_09.json` 추가_발견): Nd 09-07 'free_s' 셀은 자유 S 2 < O 3 이라 **자유 S 에 O 0 개** (Nd 꼭짓점 2 · P 1 — 옛 조용한 넘어감) · 6월 Stage 0 시작 배치 298/300 이 채운 Li–Li < 2.1 Å. 사용자 결정: **Nd 는 닫음** (*'이건 닫아도 돼 Nd는 끝났어'* — 새 카드 · 메시지 한 줄 없음) · 6월 원본 대조 불가 (로컬 백업 = EOS 자산뿐). ⏩ **11-09 어닐 도구 고침 (DU P1-4 · P2)** — `tools/doping/run_anneal.py`: 재개는 이름이 아니라 **정체성** (입력 sha256 · 구조 해시 · 단계 · 온도 · 시간 · dt · 마찰 · 이완 설정 · seed · 모델) — 같은 이름에 다른 정체성이면 멈춤 (새 --out) · 상태 converged / unconverged / failed 분리 · failed 는 다음 실행에서 다시 돈다 · 실패 있으면 종료코드 1 · 정체성 없는 옛 기록은 멈춤 (`--accept_legacy_records` 로만 — ⚠ cascade 등 옛 결과 폴더로 재개하면 이제 멈춘다) · 수렴은 실제 최종 힘 (마지막 허용 걸음 수렴 = 수렴 · LJ 재현) · `--check_results` (요청 시간 · 온도 · 개수 대조) · **옛 판은 selftest 가 실패해도 종료코드 0** 이라 실행기의 '자가시험 실패면 멈춤' 이 못 멈췄다 → `sys.exit(main())`. 실행기 `db/inputs/ndo_site_2026_10_14/run_uma_kgy.sh`: TIME_PS · TEMP · SEED 환경변수 (기본 20 · 500 · 20261014 = 옛 동작) · 끝나면 `--check_results` rc 로그 · b2o3_enumerate manifest 는 `--verify` 뒤 O 꼴 파일만 (dry-run 135 개 확인). ⏩ **11-09 포논 · 골격 판정기 고침 (DU P1-7 · P1-8 · P1-9)** — `tools/electronic/uma_phonon.py`: 캐시를 구조 해시 · 모델 · δ · nfree 에 결박 (다르면 멈춤 · 정체성 없는 옛 캐시도 멈춤) · 병진을 고유벡터로 가림 (겹침 ≥ 0.9 **[제안]**) · 비병진 허수 < −30 → UNSTABLE · −30 ~ −5 → **SOFT (보류)** · 둘 다 0 일 때만 STABLE ('국소 최소의 필요조건 · 열적 안정 아님') · selftest 9 · 깨기 3/3. `tools/ionic/framework_site_census.py`: 27-이미지 최소상 · NaN · 간격 · 길이 · 프레임 원소 순서 → **invalid** (종료코드 2 · 집계 멈춤) · B 중심 (`B_center`) · 옛 파일은 '미측정' · Windows 경로 · selftest 22 + 집계 14 · 깨기 5/5. `msd_diffusive_check.py` selftest 정확히-0 비교 셋 → 허용오차. 과거 영향 (`db/properties/du_tool_fixes_past_impact_2026_11_09.json`): 골격 판정 최소상은 과거 셀 (512 · 558 원자) 에서 정확했다 · **09-26 사건빈도 집계 완전 재현** · NaN 없음 · 6월 포논은 새 판정으로도 STABLE (Γ · 이 셀) · 확인 불가 셋 (옛 이름 재개 · 옛 selftest 로그 · 6월 포논 캐시). ⏩ **11-09 설계 고침 (DU P1-5 · P1-6 · P2 · Q1–Q9) → 셀구축 v1.1 · 카드 개정 1 v1.1 (둘 다 proposed)** — 4 바탕 전부 (반올림 중복 제거 없음) · 5 '선언한 표본에서 찾은 최저' (F_B 56 · F_P 4,960 · F_free 4) · 6 거름 한계 · 7 탐침 세 시점 기록 (max − min ≤ 0.05 · 끝 꼴 같음 → 20 ps · 운영 규칙) · 8 **승자 = 최저 대 차저** (여유는 회색영역 운영값 · 오차 보증 아님) · 9 가족 대표 셋을 두 k (3×2×1 · 4×2×1) 에서 · 발동 = 변화 · 순서 · 경계 · EOS 생략은 B 범위 전체 보정 뒤 판정이 그대로일 때만 · 10 **갈래 b** — 안정성 대상 (승자 가족 UMA 어닐 최저 셋) 과 전자구조 대상 (DFT 이완 가족 대표 셋) 을 나눔 (추가 DFT 0) · 11a fmax 0.01 을 실행 조건으로 (RELAX_FMAX · --require_fmax) · 11b **낮은 관측 사건 수 범주** (전도도 자격 아님) · 관측창 = 기대 사건 1 (63.2 %) · 95 % ≈ 0.68 eV · 봉인 문장에서 '옛 배치의 성질' 삭제 (Q1) · 유효_설정 한 곳 · 1c 옛 형상 팔은 별도 질문으로 내림 · 남은 것: **판독기** (1 단계 실행 전에 만든다). ⚠ 관측창 규칙 (`D-2026-10-05-md-observation-window` · CLAUDE.md '원래 못 본다') 의 문구는 봉인이라 안 고쳤다 — 고칠지는 사용자. ⏩ **11-09 DV 프롬프트** `kb/reviews/codex_DV_prompt_cell_construction_v1_1_2026_11_09.md` (기준 ad4f41b8 · 발송 전) — 도구 6 · 설계 · 과거 영향 · Codex 최소 수정과 다르게 한 곳 다섯 (Li 후보 void + 문턱 · 전수 채우기 · Rietveld 경로 멈춤 · 갈래 b · 실행기 확장) · Q1–Q7 (Q6 = 판독기 전에 1 단계를 시작해도 되나 · Q7 = 전역 관측창 문구 개정 권고 여부). ▶ 다음: 사용자가 DV 발송 → 회신 원문 보존 → (GO 면) 판독기 + gabia/kgy 발사 블록. ⏩ **11-09 DV 회신 NO-GO** (`kb/reviews/codex_DV_reply_cell_construction_v1_1_2026_11_09.md` 원문 · 기준 ad4f41b8): DU P1 1·2·3·8 해제 · 4·7·9 부분 · 5·6 설계상 해제 · 새 P1 — ① 큐가 실행 · 검사 실패를 성공으로 끝낸다 (마지막 echo · 게다가 `echo "$(date …) rc=$?"` 는 date 의 종료코드를 찍는다 — 여기 bash 5.2 에서도 재현 · **10-14 · 10-16 자리 UMA 런 로그의 '끝 rc=' 는 믿을 수 없다**) ② 완료 구조를 지우거나 바꿔도 재개 · 결과 검사가 통과 ③ 포논 캐시만 비우면 A 정체성 + B 힘 ④ BS₃ 강체 회전이 사건 3 (B 결합 S 를 자유 S 로). P2: manifest 부모–자식 짝 · li_candidates 해시 · 대기 뒤 입력 재대조 · 신·구 census 섞으면 B 사건 사라짐 · G3 분모 · 끝 꼴 분류 계약 · 옛 k 재개 참조 (→ 고침 · 개정 1 reopen_criteria 를 9_DFT ② 로) · Windows md.log. P3: '선택된 t_a 보다 긴 결과를 제외' · 비용표 k 탐침 2→3. Q2–Q4 조건부 찬성 · Q5 판독기 넷 (연속 파일럿 · 세 끝점 · 보류 규칙 · EOS 가족별 B) · Q6 판독기 먼저 · **Q7 전역 관측창 문구 개정 권고** (봉인 원문 보존 · 새 개정 · 기대 사건 1 = 0.77446 eV · 63.2 % · 95 % = 0.67991 eV · +0.10 eV 도 26.9 %) — 사용자 결정. ⏩ **11-09 DV 해제조건 네 묶음** — ① 큐: run_rc · check_rc 를 명령 바로 뒤에 저장 · 찍고 nonzero 로 끝냄 (실행 rc · 검사만 실패 13) · 제출 때 입력 · 소스 sha256 → 대기 뒤 재대조 (바뀌면 12) · `run_uma_kgy.sh --selftest` 5/5 · 깨기 3/3 ② `run_anneal.py` 결과 파일 결속 (`verify_outputs` — 재개 · 검사 한 함수 · 지우거나 바꾸면 멈춤 · `--rerun_mismatched`) · 로그 닫기 · 깨기 3/3 ③ 생성기 `--verify` 부모–자식 짝 + Li 후보 보고서 해시 (40/40 · 깨기 2/2 · 135 세트 다시 통과) ④ **판독기 `tools/doping/b2o3_bo_readout.py`** (screen · extract · pilot · anneal · eos) + 카드 `판독_계약` (끝 꼴 1.8 · 2.3 Å · G3 분모 = 성공 수 · 엄격 > · 보류 넷 · 짝 n < 3 보류 · 연속 파일럿 세 끝점 · EOS 가족별 B 독립 2³) · selftest 21/21 · 깨기 7/7 · P3 두 문구 · 개정 1 reopen 참조 → 9_DFT ②. ▶ 다음: 사용자 비준 (개정 1 v1.1 · 셀구축 v1.1) — Codex DV 는 '판독기 구현 뒤 유효 개정을 비준' 을 해제조건으로 걸었다 · 포논 빈 캐시 · B 결합 분류는 그 단계 전에. ⏩ **11-09 DV 후속 단계 조건** — 포논: 빈 캐시로 새로 시작하면 정체성 새로 씀 (Codex 순서 재현 = 멈춤 · 깨기 1/1) · census v2: B 에 붙은 S · O 를 B-bonded 로 (BS₃ 강체 회전 사건 0 · B–S 이탈은 B-bonded 1) · `census_rules` 판 표시 · v1/v2 섞인 집계는 멈춤 · 09-26 v1 재집계 완전히 같음 (원궤적 재판독은 아님) · 24 + 집계 15 · 깨기 2/2. **관측창 규칙 개정 1 (proposed · `D-2026-11-09-md-observation-window-amend1`)** — Ea₁ = kT·ln(ν₀tn) 은 기대 사건 1 (63.2 %) · 95 % = kT·ln(ν₀tn/3) · 예 1000 K · 0.8 ns: 0.774 / 0.680 eV · +0.10 eV 도 26.9 % · 비준되면 `collect_neb.py::observation_window` 줄 · CLAUDE.md 문구 갱신 (비준 전엔 안 바꿈). ⏩ **11-09 조건부 비준** — 사용자 *'go면 비준이야'*: Codex DW 가 GO 면 `D-2026-11-09-cell-construction-protocol-v1` · `D-2026-11-09-b2o3-bo-placement-amend1` 을 active 로 · 조건부 GO · NO-GO 면 다시 묻는다 · DW 검토 범위 `ad4f41b8..837cc6e8` 로 고정 (eb114df9) · DW 발송은 사용자. ⏩ **11-09 DW 회신 NO-GO** (`kb/reviews/codex_DW_reply_cell_construction_v1_1_release_2026_11_09.md`) — DV ①–③ 닫힘 · ④ 판독기: P1-1 단계 결속 · P1-2 파일럿 시간축 · P1-3 EOS 기준 순서 (DFT 전) · P2 NaN 기하 · P3 관측창 근사 · Q2 누락 ≠ 실패 · k_f 미달 정책. 조건부 비준 미충족 → proposed 그대로. ▶ 고친 뒤 DX. ⏩ **11-09 DW 고침 끝 (v1.2 · 93937466)** — 판독기 단계 사슬 (`screen` → `extract` → `pilot` → `anneal` · 앞 단계 파일 sha256 묶음 + 판정 · 영수증 다시 내기 대조 · 정체성 · 시작 파일 · 설정 · 누락 ≠ 실패 · k_f 미달 보류 [제안]) · run_anneal `md_traj` 기록 + 궤적 · 기하 검사 · 파일럿 간격은 런 기록에서만 · EOS 기준 순서 · 0.10 판정 보존 · 관측창 개정안 정확식 (−ln 0.05). 카드 판독_계약 · 절차 v1.2 (`DW_대응표_2026_11_09`) · 결정 이력. 판독기 selftest 57/57 · run_anneal ⑨ · 검사 13 개를 하나씩 꺼서 전부 빨간불. ▶ DX 프롬프트 `kb/reviews/codex_DX_prompt_cell_construction_v1_2_release_2026_11_09.md` (발송 전) · 회신 GO 여도 비준은 사용자에게 다시 묻는다 (조건부 비준은 DW 에 걸렸던 것). ⏩ **11-09 DX 발송 (사용자)** · 회신 대기 → 오면 `codex_DX_reply_cell_construction_v1_2_release_2026_11_09.md` 로 원문 보존. ⏩ **11-09 DX 회신 NO-GO** (`kb/reviews/codex_DX_reply_cell_construction_v1_2_release_2026_11_09.md`) — DW 지적 다 닫힘 · 새 P1 파일럿 런 기록을 8 단계 결과로 넣어도 통과 (실행 목적 구분 없음) · P2 실행기가 내용 같은 시작 파일 둘을 하나로 · EOS 입력 유효성 (DFT 전) · Q3 결과 전 규칙 찬성 · 고친 판 카드는 사용자 새 비준 필요. ⏩ **11-09 DX 고침 끝 (v1.3 · 12b8bdef)** — 실행 목적 (run_anneal `--purpose` · 계획 manifest purpose → 실행기 → 정체성 · 판독기 대조: 파일럿 런 기록을 8 단계로 재사용하면 거부 · 같은 바이트 새 8 단계 런은 통과) · 실행기 계획 항목 경로 기준 보존 · EOS 입력 유효성 · [제안] 8 단계 base seed 하나. 판독기 69/69 · 실행기 큐 6/6 · 입력 3/3 · 검사 22 개 하나씩 꺼서 전부 빨간불. ▶ DY 프롬프트 `kb/reviews/codex_DY_prompt_cell_construction_v1_3_release_2026_11_09.md` (발송 전). ⏩ **11-09 DY 회신 GO** (`kb/reviews/codex_DY_reply_cell_construction_v1_3_release_2026_11_09.md`) — DX 세 지적 닫힘 · 추가 차단 결함 없음 · GO 는 비준이 아니다 (사용자가 v1.3 카드 · 절차를 새로 비준해야) · SEED 운영 규칙 (발사 전에 정하고 재시도에서도 유지) 을 카드에 넣음 · 시작 전 확인 넷 (비준 · 판 고정 + SEED 기록 · 계획 manifest + 새 출력 폴더 + t_a · EOS 결속은 DFT 전) = 카드 `1단계_시작_전_확인_DY`. ⏩ **11-09 사용자 비준 v1.3** (AskUserQuestion '비준 + 발사 준비 (Recommended)' · 관측창 개정 1 도 '비준 (Recommended)') — `D-2026-11-09-cell-construction-protocol-v1` · `D-2026-11-09-b2o3-bo-placement-amend1` · `D-2026-11-09-md-observation-window-amend1` active (지문 결속) · 같은 slot 의 `D-2026-11-09-b2o3-bo-placement-uma` · `D-2026-10-05-md-observation-window` 는 superseded (승인 내용 그대로 · 지문만 다시 · cascade cap 10-28 선례) · 관측창 도구 줄 (`collect_neb.py` 기대 사건 1 + 95 % 정확식) · CLAUDE.md 문구 갱신. 1 단계 입력 고정: `db/inputs/b2o3_bo_placement_2026_11_09/candidates` (135 구조 · manifest sha 9bacb849… · Codex 가 쓴 세트와 같은 이름 · Ewald) · SEED 20261109 (발사 전 · 재시도도 같은 값) · 도구 = 12b8bdef 바이트 · 기록 `db/properties/b2o3_bo_placement_stage1_runlog_2026_11_09.json`. ▶ 기계 상태 확인 블록 (gabia · kgy) → 6 단계 발사 블록. ⏩ **11-09 20:03 기계 = gabia** (GPU 1 MiB · 계산 없음 · kgy 는 li2s-2 B13 담금질 92 %) — 6 단계 발사 블록 제공 (R `/data/work/runs/b2o3_bo_2026_11_09` · 세션 `b2o3_s6` · 135 이완만 · SEED 20261109) · 출력 회수 대기 · 도는 동안 gabia GPU pw.x 금지. ⏩ **11-09 20:07:12 6 단계 시작** (gabia tmux `b2o3_s6` · 해시 재대조 통과) · 감시 `watch -n 30 'bash $HOME/w_b2o3_s6.sh'`. ⏩ **21:06 6 단계 끝 135 / 135** (≈ 1 GPU-h) → 거름 판정 (`screen` · plan_dir) → 완결이면 7a 파일럿 런 (100 ps · 세션 `b2o3_s7a`). ⚠ 감시 스크립트가 rc 줄을 못 보여 줌 (grep '끝 rc' ↔ 큐 '끝 run_rc=') — 1 단계 뒤 실행기 고침 (지금은 판 고정이라 안 고침). ⏩ **6 단계 판정 complete** — run_rc 0 · check_rc 0 · 성공 45/45/45 · 실패 0 · 누락 0 · 상위 6 바탕이 가족끼리 안 겹쳐 합집합 18 · 8 단계 계획 54 · 파일럿 `cfg0040_E-2252.241_O-bo4` (6 단계 전체 최저 · F_B) · GPU ≈ 0.87 h. ▶ 7a 발사 블록 (첫 붙여넣기에서 발사 줄이 빠짐 · 다시 줌). ⏩ **21:28:06 7a 파일럿 런 시작** (MD 74 ps/h → 100 ps ≈ 1.35 h) · 8 단계 어림: t_a 20 ps 면 ≈ 15.5 GPU-h (합계 ≈ 18 · 상한 30 안) · t_a 100 ps 면 ≈ 73 GPU-h → 카드대로 멈추고 사용자 보고. ⏩ **11-10 7a 파일럿 런 끝** (09:07 감시 · 1 / 1 · 78 분 · 누계 ≈ 2.2 GPU-h) → 7b (추출 · 스냅숏 이완 3 · 영수증 t_a) 는 복귀 뒤 friendly 세션 (복귀 카드 §0 블록). ⏩ **11-10 7b 끝 · 영수증 t_a = 100 ps** (gabia · friendly 복귀 뒤) → 8 단계 어림 ≈ 73 GPU-h · 1 단계 합계 ≈ 76 > 상한 30 → 카드대로 **멈춤 · 🔔 사용자 결정** (상한을 올려 54 × 100 ps · kgy 를 더할지 · 다른 길) · 8 단계 미발사 · 영수증 내용 회수 요청. ⏩ **11-10 사용자 '상한 올려도돼'** → 카드 개정 2 (1 단계 UMA 상한 30 → 85 GPU-h · 계획 그대로 54 × 100 ps · gabia 단독 · Codex 는 묻지 않음 — 상한 숫자만) · 결정 `D-2026-11-10-b2o3-bo-placement-stage1-cap` · ▶ 8 단계 발사 블록 전달 (≈ 70 h). ⏩ **11-10 09:58:21 8 단계 시작** (gabia tmux `b2o3_s8` · 54 × 100 ps · 10:30 첫 런 41 ps · 76.7 ps/h) → 런당 ≈ 80 분 · 끝 ≈ **11-13 10 시 KST** · 합계 ≈ 74 / 85 GPU-h · 끝나면 anneal 판독 · 영수증 내용 회수 대기. ⏩ **11-10 영수증 내용 회수**: 끝 꼴은 셋 다 F_B · 에너지가 20 → 50 → 100 ps 로 계속 내려감 (폭 1.05 eV · 마지막 50 ps 에 0.36 eV — 가족 거름 문턱 0.2 의 1.8 배) → 100 ps 도 덜 자리 잡음 (카드 · 영수증: t_a 는 운영 규칙 · 수렴 증거 아님) · 8 단계는 그대로 진행 · 🔔 사용자: 진단 둘 (구조별 50 ps 프레임 이완 · 파일럿 시드 반복 — 판정엔 안 씀) 을 판독 전에 정할지 · Codex 에 짧게 물을지. ⏩ **11-10 사용자 '권고대로해' → 카드 개정 3** (`D-2026-11-10-b2o3-bo-placement-anneal-time-diagnostic` active · 비준 커밋 ed24b57d): 8 단계 뒤 54 런의 50 ps 프레임을 이완해 50 ps 시점 가족 판독을 한 번 더 · 잠정 기본 규칙 = 두 시점에서 같은 가족이 승자일 때만 승자 문장 (낮추기만) · 이완 54 개 ≈ 1–3 GPU-h · 판독 계약 · 기계 값 그대로 · Codex 편지 EA 초안 (`kb/reviews/codex_EA_prompt_b2o3_anneal_time_diagnostic_2026_11_10.md` · 회신 기한 = 판독 전) · ⏭ 진단 도구 (프레임 떼기 · 결속 · anneal_judge 호출 · selftest) 를 진단 결과를 읽기 전에 커밋 · 판독기와 $R/src 판은 안 건드린다. ⏩ **11-10 진단 도구 커밋** `tools/doping/b2o3_bo_anneal_diag.py` (extract · judge · selftest 34/34 · 깨기 14/14 · 판독기는 판 고정 그대로 불러 씀) · 8 단계 뒤 블록 ①–⑤ = 런로그 `8b_진단_블록_준비_2026_11_10` (본 판독 → 진단 worktree $R/diag_src → 프레임 → 이완만 (판 고정 실행기) → judge). ⏩ **11-10 밤 Codex EA 회신** (`kb/reviews/codex_EA_reply_b2o3_anneal_time_diagnostic_2026_11_10.md`): 개정 3 그대로의 최종 판정 보류 · P1-1 여유 부족 · 보류를 '순서 역전' 으로 씀 · P1-2 성공 런 집합이 시점마다 다르면 섞임 · P2-1 Δ 요약 보강 · P2-2 도구는 100 ps 결과 공개 전에 · D1 · D2 · md.log 진단 찬성 · 추가 MD 는 해제 조건 아님 → 카드 개정 4 (본 판독 보존 · 가족별 성공 집합이 두 시점에서 같을 때만 시간 비교 · 사유 다섯 갈래 · 회신 문장 · 기록 보강 · md.log 구간 [40,50] · [90,100] ps · 실패 처리 · 도구 요건) · 결정 `D-2026-11-10-b2o3-bo-placement-amend4-ea` **proposed** · 🔔 사용자 비준 · ⏭ 진단 도구 고침 (결과 전) → 그 뒤에만 8 단계 본 판독. ⏩ **11-10 진단 도구 v2 (개정 4 규칙 · 결과 전)** — selftest 49/49 (실제 판독기 사슬 정상 경로 · 회신 EA 반례 · 음성 23 종) · 깨기 22/22 · 🔔 개정 4 사용자 비준 → 그 뒤에만 8 단계 본 판독 (런로그 8b 블록 ①–⑤).
- ▶ **cascade v7 본 라운드 끝 (11-04 · 트랙 cascade · 1저자 = 사용자)** — kgy 러너 rc 0 (로그 끝 04:14:32 '판정은 사람이 친다') · 40 / 40 런 · 누적 513.10 / 상한 592 GPU-h (`D-2026-10-28-cascade-v7-main-round-cap2`) · 기록 `cascade_v7_main_runlog_2026_10_07.json` `✅_본라운드_끝_2026_11_04` · 판독기 10-08 뒤 무변경 · ⏩ **판정 (11-04 09:54) = 실질_동등_지지** (40 런 · 자격 통과 36 · rc 0 · `✅_판독_2026_11_04` · T* 1000 K · UMA · 공통 고정셀 · 자격 통과 집합에 조건부 — 600 K · 작동 온도 · 실제 재료 동등 아님) · 회수 924858bf (126 파일 OK) · 유효 부모 6/10 · 비 1.10 [1.03, 1.17] · ✅ 마감 `cascade_d_rel_v7_closed_2026_11_04.json` + `D-2026-11-04-cascade-v7-main-closed` **비준 active** (사용자 11-04) · D_rel 237 확장 **미룸** · 첫 묶음 **① NCM 계면 분해 먼저** · 세미나 14쪽 대조 = 축 확장 계획 기록 `세미나_14쪽_대조_2026_11_04` (⭐ 남은 둘: 합치는 규칙을 ① 결과 전에 · 15쪽 질문 셋 교수님 답 기록 없음 → 사용자에게) · ⏩ **축 ① 카드 (11-04 · proposed)** `cascade_axis_ncm_interface_estimand_2026_11_04.json` + `D-2026-11-04-cascade-axis-ncm-interface` — 닫힌계 pseudo-binary (M6 규약 · Xiao F4) · LiNiO₂ 만충 · 반충 (1차 = 반충) · LCO 민감도 · 호스트만 NCM811 대리 점검 (G6) · 판독 = 호스트 대비 δ (|δ| ≥ 10 · IQR < 10 이면 변별 없음 선언) + 도펀트 행방 MP 갭 등급 · 첫 초안 (열린계 전압 격자) 은 결과 전에 버림 (4.3 V 에서 양극이 빠진 자기 분해 = ESW 와 겹침 · M6 초판 실측) · 비용 gabia CPU ≈ 45 분–1.6 h + 갭 10–20 분 · ✅ 비준 active (사용자 11-04 · ce4fc685) · ⚠ **개정 1 (결과 전)**: 대상 조성 = 1 단계 계면 표 (cascade_interface_90.jsonl) 그대로 — 지금 CSV 의 champion_formulas 는 90 종 · 9 종 조성 다름 (라벨 순서) → 첫 러너 출력 (cascade_axis_ncm_2026_11_04) 은 안 씀 · 러너 v2 (--only 91 · 새 폴더 cascade_axis_ncm_v2_2026_11_04 · manifest 실행마다 MP 판) · ✅ 판독기 `analyze_cathode_reactivity.py --axis_ncm` (selftest 15 · 깨기 25/25 · 회수 전 커밋) · ✅ **판독 (11-04)** — gabia v2 회수 68ead087 · 게이트 전부 ⭕ · 'NCM 대리' (G6 0.89 · 0.90) · R1 갈림 (IQR 26 meV/atom) · O/S 10 짝 모두 산화물 쪽이 덜 발열 (+11 ~ +74 · 상대값) · 등급 ⓐ64 ⓑ2 ⓒ3 ⓓ18 ㉧4 · 카드 `판독_2026_11_04` · ✅ **합치는 규칙 비준 (11-04 · 사용자 '권고대로 해줘')** `D-2026-11-04-cascade-axes-combination-rule` — 새 숫자 없음 · 봉인된 위험 표시로 빼고 · 연속 축 둘 이상이면 가중치 없는 Pareto (순위 없음) · 축 ① F1 금속성 (Ag2O · Cu2O) · F2 δ ≤ −10 (19 종) · 표시 없음 70 · ✅ **축 ② 가수분해 카드 비준 (11-04 · 사용자 '비준 — 바로 진행')** `D-2026-11-04-cascade-axis-hydrolysis` — 같은 91 종 · 짝 H₂O · R1 δ_hyd · R2 H₂S 몫 · G7 축 ① 과 |ρ| ≥ 0.8 이면 표시만 · 위험 표시 F1_hyd δ_hyd ≤ −10 · F2_H2S Δf ≥ +0.10 · 러너 `AXIS=hyd` · 판독기 `--axis_hyd` + 합치기 (selftest 11 · 깨기 18/18 · 회수 전 커밋 d22bb622) → gabia 실행 · 회수 083ce64b (SHA ok · MP 2026.09.28 앞뒤 같음) → ⏩ **판독 (11-04)** `cascade_axis_hyd_readout_2026_11_04.json` — G1 · G1b · G2 · G3 · G5 · G7 ⭕ (축 ① 과 ρ 0.759 · 안 겹침) · **G4 ⛔ (IQR 4.37 < 10 — 이 축은 안 갈린다)** · 91 중 8 만 호스트와 다름 (질화물 넷 더 가수분해 쪽 · M2O5 넷 덜한 쪽) · F2_H2S 32 · O/S 짝 2/10 · 합치기 **R4 표시만 · 선택 집합 없음** (G4 를 넘은 연속 축이 ① 하나) · 사용자 '권고대로 다음 축 카드를 열어' → ⏩ **축 ③ Li 금속 음극 카드 (11-04 · proposed · 결과 전)** `cascade_axis_li_anode_estimand_2026_11_04.json` + `D-2026-11-04-cascade-axis-li-anode` — 같은 91 종 · 짝 Li 금속 (`--cathodes 'Li:Li'`) · 닫힌계 pseudo-binary · R1 δ_Li · R2 도펀트 행방 MP 갭 등급 (축 ① 규칙 그대로) · G1b 호스트 반응 음수 + Li₂S · Li₃P · LiCl · G4 IQR ≥ 10 · G7 축 ① 과 |ρ| ≥ 0.8 이면 겹침 · 위험 표시 F1_Li 금속성 · F2_Li δ_Li ≤ −10 · 비용 gabia CPU ≈ 25–35 분 · ✅ **비준 active (사용자 11-04 '비준 — 바로 진행')** → 러너 `AXIS=li` (+ `--record_kinks`) · 판독기 `--axis_li` (selftest 16 · 깨기 24/24 · 축 ① · ② 재현 같음 · 회수 전 커밋) → gabia 실행 · 회수 7223d520 (SHA ok · MP 2026.09.28 앞뒤 같음) → ⏩ **판독 (11-05)** `cascade_axis_li_readout_2026_11_05.json` — 게이트 전부 ⭕ · G4 IQR 46.12 (갈림) · G7 축 ① 과 ρ 0.608 (안 겹침) · 69/91 호스트와 다름 (37 더 · 32 덜 발열) · F1_Li 금속성 30 · F2_Li 37 · O/S 짝 10/10 · **합치기 R3 첫 선택 집합 = V2O5 하나** (세 축 표시 66 빼고 남은 25 의 Pareto) · ⚠ V2O5 는 축 ① · ③ R2 모름 (V 산물 +U 미판정 · 축 ③ V12P7 · 같은 줄 Nb2O5 · Ta2O5 는 금속성 표시로 빠짐) · ✅ 사용자 결정 (11-05 · AskUserQuestion): 'V 산물 확인 카드' → ⏩ **맹검 불가가 드러나 사후 민감도로 처리 (11-05)** — V 산물 MP 갭이 회수 파일에 이미 있었다 (축 ③ V12P7 0.0 · 축 ① Li3VO4 4.034 · 선택 뒤에 읽음) → 새 카드 대신 `analyze_cathode_reactivity.py --sens_plusU_gap` (봉인 판독 재현 ⭕ 뒤 '+U 산물 = 미판정' 규칙 하나만 같은 봉인 문턱의 MP 갭 등급으로 · 91 설계 전부 · selftest 10 · 깨기 8/8) → `cascade_axes_plusU_gap_sensitivity_2026_11_05.json`: 선택 봉인 [V2O5] → 민감도 **[Sb2O5, SiO2]** (V2O5 는 축 ③ V12P7 금속성으로 빠짐 · Sb2O5 의 축 ① 모름은 양극 Ni 산물 Li3Ni2SbO6 에서 옴) · 기록 = 계획 `+U_민감도_2026_11_05` (허용 · 금지 문장 · 한계: Cr2O3 MP 0.0 같은 자성 설정 의심) · 합치는 규칙 `+U_민감도_2026_11_05` (규칙 무변경) · ✅ 사용자 결정 (11-05 'cascade 권고대로'): ① → ⏩ **축 ①②③ 첫 묶음 마감** `cascade_axes_bundle_closed_2026_11_05.json` + `D-2026-11-05-cascade-axes-bundle-closed` (active · 비준 commit 58052c8a) — 봉인 선택 V2O5 (R2 모름) · 민감도 [Sb2O5, SiO2] 같이 봉인 · 허용 · 금지 문장은 그 파일에서만 · 재개 조건 = V12P7 등 우리 DFT 카드 · 새 축 카드 · 후보 DFT 확인 (R6) · MP 판 바뀜 (② · ③ 갈래는 재개 조건으로 남음) · kgy GPU 는 비었다 — li2s-2 1 단계는 Codex DN GO → 결정 활성 뒤 · ⏩ **11-06 방향 점검 (사용자)**: *'cascade가 뭔가 길을 잃은거 같긴해'* → 권고 = cascade 계산을 멈추고 세미나 15쪽 질문의 답 · 산출물부터 정한다 (V12P7 금속성 확인은 묶음 마감의 재개 조건일 뿐 — 중요도 낮음) → 사용자 *'novelty를 우선 · 전구체 형태로 한다는 게 merit 는 아닌 것 같다'* → litdb 에서 후보 둘: **A** '이로운 분해' 도펀트 설계 (우리 그룹 `kang2025_highvoltage_parasitic_reaction_benefit_sulfide_assb` 확장) · **B** 분해 부피 변화 화학-기계 (우리 그룹 리뷰 `kang2026_intertwined_electrochemo_mechanical_sulfide_assb_review`) → ✅ **사용자 11-06 *'권고대로'* — 둘 다 · B 부터** (권고 근거: B 는 비어 있던 '기계 안정성' 축을 화학과 잇는 숫자로 채우고 첫 숫자가 MP 구조만으로 나온다 · A 는 우리 랩이 개념 (O 도핑 → Li₃PO₄ · 이로운 기생반응) 을 실험으로 이미 냈다) → ✅ **문헌 갭 보고서 11-06** (`reports/황화물 분해 부피 도펀트 문헌 갭.md` · 노트 `research_notes/황화물 분해 부피 도펀트 문헌 갭/` · 출판사 원문이 막혀 초록 · 스니펫 수준 근거는 표시) — 결론: **개념은 둘 다 선점 · 비어 있는 것은 한 아지로다이트 호스트의 도펀트별 숫자 표** · B = 분해 ΔV/V 는 Wang–Mollenhauer 2026 (황화물 7 종 히트맵 · 숫자 · 도펀트 없음) · Xin Li 계열 (구속 열역학 · Cl 함량 계열만) 이 있음 → 남은 자리 = 도펀트별 두 전위 표 · 회계 (Li 저장소 · 기체 · 정규화 · 국소/셀) 선언 · 양극 쪽 산화 수축 → 접촉 손실 (실험 근거 있음) · 역학 환산 / A = 이로운 산물 도핑은 실험 약 20 편의 상식 · 산물 물성 순위는 코팅 (Sundar 2025) · 물질 전체 (Lomeli 2024) 뿐 → 남은 자리 = SE 도펀트별 산물 품질 점수 · 금속 소수상 분율 · 연결 · Li⁺ 방출량 (계산 0 건 · 부동태와 상충 가능) · 🔔 **사용자: 갭 단정 전 본문 확인 다섯 편 (Wang–Li 2022 JACS Au · Fitzhugh 2021 EES · Fitzhugh 2019 AEM · Tian 2020 JES · Zhu 2016 JMCA) — PDF 올리기 또는 출판사 호스트 허용** · 그 전 cascade 계산 없음 · 갭이 살아 있으면 회계 규약 · 판정 게이트를 보고량 카드로 먼저 ⏩ **11-10 사용자가 다섯 편 PDF (본문 + SI · 목록 120–124) 를 올림 → 논문 에이전트 다섯 실행** (slug wang2022_two_parameter_space_dendrite_constriction · fitzhugh2021_sei_design_constrained_ensemble · fitzhugh2019_ht_functionally_stable_interfaces_sulfide · tian2020_electrochemo_mechanical_stress_assb · zhu2016_first_principles_interface_stability_assb · 비교표 J-70–74 · digest 마다 '갭 질문에 대한 답' 절) · 끝나면 갭 보고서 결론을 본문 근거로 다시 판정 → 살아 있으면 보고량 카드 (회계 규약 · 게이트) 먼저. ⏩ **11-10 다섯 편 본문 확인 끝 (digest 다섯 · J-70–74) → 갭 보고서에 '본문 확인 결과' 절**: 갭은 서지만 좁아진다 — ✅ 본문 확인 대기 항목 해소 · 접는 것 = B 의 음극 쪽 **할로겐** 도펀트 축 (Wang–Li 2022 가 한 호스트 Li₅.₅PS₄.₅Cl₁.₅ 에 F · Br · I 의 K* · E_hull 을 ML 예측 그림으로) · '부피를 스크린 축으로 쓴 HT 없음' (Fitzhugh 2021 이 예외 · 코팅 · 유리 · 양극 쪽) · A 의 'SEI 설계' 이름 (Fitzhugh 2021 제목) · 남는 것 = **B** 도펀트별 ΔV/V 숫자 표 (회계 선언 · hull 기반 · 할로겐 밖 · 양극 전위 2.5–4.25 V · 역학 환산) · **A** SE 도펀트의 산물 물성 순위 (0 건) · Tian 2020 은 LiPON 뿐 · Zhu 2016 은 정성 3 유형 · Fitzhugh 2019 는 부피 무시 · litdb 정정: nolan2018 의 '3.1 배' 네 곳에 잣대 불일치 꼬리 (같은 잣대 1.3 · 2.2 배) · 🔔 **사용자: 좁아진 B (양극 쪽 · 회계 선언부터) 로 보고량 카드를 쓸지 · A 로 갈지** — 그 전 cascade 계산 없음. ⏩ **11-10 저녁 사용자: '내가 생각하기엔 cascade 는 답이 없네 이런거 보니까'** (갭 판정을 본 뒤) → 좁아진 B 보고량 카드 착수를 **보류** · 에이전트 의견 = 선별 사슬로서의 cascade 는 닫는 쪽 (v7 동등 · 축 묶음 · 갭 보고서는 기록으로 남김) · 🔔 사용자: 닫을지 (마감 기록) · GPU 0 짜리 양극 쪽 ΔV/V 표 하나만 보고 닫을지.
- ✅ **Li₂S 승격 비준 (11-03 · 트랙 SEI · 1저자 = 사용자)** — 사용자 *'보냈고 승격 비준'* → `D-2026-11-03-li2s-neb-cellconv-promote` active (비준) · `sei_neb.json` results `v2/li2s` absolute_citable **true** · 예외 hazard `HZ-sei-neb-li2s-cc-cellconv` (CONDITIONAL · 허용 문장 하나 + 홉 수 검산 줄 · 파일 전체 BLOCKED `HZ-sei-neb-retracted` 는 그대로) · validate_canonical ✅ · 웹앱 시험 (hazard · 표면 · 값 · 기록 · 주) 통과. 같은 날 li2s-2 **Codex DJ 발송** (DI 적용 확인 + 정전 복구 개정 · 기준 0f51518d) → 회신 NO-GO (아래 li2s-2 줄) · 변이 72 는 44 까지 (44 빨강) 돌고 DJ 고침으로 대체
- ✅ **Li₂S 4×4×4 판독 (11-03 · 트랙 SEI · 1저자 = 사용자)** — 회수 72850282 (SHA ok) → `collect_neb.read_one` (읽기만 · main() 은 sei_neb.json 을 다시 써서 안 씀): 4×4×4 vs 3×3×3 **ΔEa −12.9 meV ≤ 30 → 카드 C1 통과 (셀 수렴)** · C3 · G1–G5 통과 (G4 해석 2 건 — endpoints_relaxed 는 10-10 과 같은 기준 빌드 플래그 · ase_version 은 기준을 kgy 에서 만든 내 누락, λ₁ 이 정확히 4/3 배라 축약 같음) · 기록 = runlog `결과_4x4x4_2026_11_03` · sei_neb.json v2/li2s `cell_convergence_status = converged_3x3x3_vs_4x4x4` + `cell_convergence_2026_11_03` (기존 값 안 덮음 · 카드 §5) · 🔔 승격 `D-2026-11-03-li2s-neb-cellconv-promote` **proposed** (absolute_citable · 인용 값 = 4×4×4 · 허용 문장 하나 · 비준 전엔 BLOCKED 그대로 · 값은 원장에서만) · ⏭ 선택: gabia G4 확인 블록 (같은 worktree 로 3×3×3 기준 payload 빌드 · 검사용 · 몇 초 — 허용 밖 차이가 나오면 G4 다시)
- ✅ **Nd 묶음 마감 (11-03 · 트랙 CEI/Nd · 1저자 = 실험 쪽 · 결정은 사용자)** — 사용자 *'Nd는 이제 마무리하자'* · 🔔 두 항목에 *'이건 그냥 마무리하고'* → `db/properties/nd_q123_closed_2026_11_03.json` (확정 문장은 각 원장에서 그대로 복사 · 금지 · 미해결 7 · 재개 조건 (a) ELF 후처리만 (b) Bader 방법 개정 (c) Q1 · Q2 카드 그대로) · 결정 `D-2026-11-03-nd-q123-closed` active · Q1 카드 `D-2026-10-14-ndo-site-stability-estimand` · Q3′ 카드 `D-2026-10-27-nd-q3p-same-cell` **비준** (결과 뒤 · 글자 그대로 · `비준_시점_결과`) · Q3′ = 허용 문장 없음 (MP_07 Bader 방법 개정 없이 닫음 · ELF SCF 둘 끝 · 후처리 안 함 — '그냥 마무리' 에서 읽음) · 설명 페이지 생성기 '잠정' 판정 = 카드 + 1저자 동의 기록 (selftest 43/43 · 깨기 2/2 · 다시 만들어도 바이트까지 같음 → Artifact 그대로) · ⚠ **12-29**: Q1 의 자리 문장은 **0 K 의 값**인데 문장과 설명 페이지에 그 말이 없다. 합성 온도 (550 °C 쯤) 의 몫이 P 자리 쪽으로 0.2 eV 쯤 (0.4 까지), PBE 함수의 치우침이 같은 쪽으로 0.25 eV 쯤이라고 어림했다 (논문 2 자리 카드의 3 절 · 어림이고 Nd 로 계산한 것이 아니다). 둘을 더하면 Q1 의 차이가 절반 아래로 줄 수 있다 → 남에게 쓸 때는 '0 K · PBE' 를 붙인다. 페이지의 '적어도 이만큼' 은 이 어림과 맞지 않는다. 닫힌 판정은 그대로다 · ✅ **12-29 사용자 *'권고대로해'*** → 설명 페이지의 그 문장을 *'이 계산 조건 안에서는 '적어도 이만큼' 으로 읽어요. 0 K, PBE 값이라 합성 온도에서는 줄어들 수 있어요.'* 로 고쳤다 (생성기로 다시 냄 · selftest 43/43 · 마감 기록이 적은 옛 공유 링크는 이제 열리지 않는다 — 정본은 웹앱의 공유 보고서) · ⏭ 사용자 몫: 1저자 통지 (Q1 · Q2 메시지 초안 · 설명 페이지 공유 — 보낼지) · kgy Nd 파일 정리 (재개 (a) 쓰려면 `nd_q3p_1027/elf/` 만 남김)
- 📖 **CEI 1저자 연구세미나 덱 같이 읽기 (11-06 · 박재현 *Argyrodite electrolyte for all-solid-state Li metal battery* 31 쪽 · 트랙 CEI · 1저자 = 실험 쪽 · 한국어 해석 + 우리 계산 비교만 · 덱은 안 고친다)** — 우리 값이 들어간 자리와 원장 대조: ① Fig. 3g Li₂S 0.305 eV = 3×3×3 값 → 인용값은 4×4×4 **0.29 eV** (정해진 문장 · jellium 단서 · `HZ-sei-neb-li2s-cc-cellconv`) ② Fig. 3g Li₃Nd 0.229 eV = **SI 전용 · Li₂S 와 나란히 비교 금지** (`HZ-li3nd-neb-si-conditional` · 3×3×3 은 NEB 미수렴 · 셀 재배열로 확인 불가 — 덱 Future plans 의 '셀 크기 확장 (~10.30)' 은 지워져 있지만 결과는 '확인 불가') ③ Fig. 3h · 5f 띠틈 Li₂S 3.9 · Li₂O 5.24 · Li₃PO₄ 5.73 = 09-13 전 옛 MP 값 (정정 3.39 · 4.90 · 5.82 · Li₃P 0.70 · LiCl 6.65 는 같음 · 역할 분류는 그대로 · `HZ-sei-gaps-pre-20260913-nonground-polymorph`) ④ Fig. 5f NdP₅O₁₄ 5.39 = 우리 PBE 5.393 (CONDITIONAL 단서 · `HZ-cei-gap-ndp5o14-unreproduced`) · SCl(S₂Cl₂) 2.87 · SO₂ 2.88 · Ni(PO₃)₂ 4.44 는 원장에 없음 (10-27 카드 판독 전 · watch 값 S₂Cl₂ 2.656 · SO₂ 2.520 · MP 2.88 · 3.15 · 1.49 (GGA+U) 와 안 맞음 → 출처 확인) ⑤ Fig. 5e = `cei_interface_V_x002_2026_09_28.json` NMC811 × Nd@P x=0.02 곡선 · 산물 이름 일치 · y 축이 반응에너지 절대값 (x=0.02 판정은 부호 · 가산성만) · 우리 판정 (ratified): 1저자 조성 (P 자리) 은 무도핑보다 약간 더 반응 (−, 유의폭 ±0.010 안) · Nd 는 산화 onset 을 2.14 → 1.92 V 로 · 고전압 NdP₅O₁₄ 는 P 의 1 할 몫 (9 할은 무도핑처럼 전이금속 인산염) — 덱의 '산화 안정성 향상' 은 실험 근거 (CV · OCV · DRT · XPS) 이고 우리 hull 계산은 그 방향을 지지하지 않는다 (같은 양이 아니다 — 열역학 구동력 대 동역학 · 계면). ✅ **사용자 11-06: 기록만** (*'그냥 이렇게 썼다고 알아둬 · 이미 내 손에 떴어'* — 1저자에게 전하지 않음 · 덱은 이미 나갔다) · 원고 초안이 다시 오면 (덱 28 쪽 '초안 재송부') 이 대조부터 본다
- ▶ **li2s-2 새 트랙 열림 (11-03 · 사용자 *'트랙을 열어봐 · kgy 에서 하면 되려나'* · *'codex 리뷰도 받고'* · 위임 10-30)** — 카드 `db/properties/lpscl_glass_dense_window_estimand_2026_11_03.json` · 결정 `D-2026-11-03-li2s2-dense-window` **proposed** · 1 단계 = 실험 밀도 고정 NVT 담금질 (B 1.88 · A 1.9135 부피가법 · 시드 11–15 · kgy 한 기계 · 한 번에 하나 · 6–9 일 · 상한 230 GPU-h) → 2 단계 = 600–750 K × 시드 11 · 12 × 400 ps 측정 창 (상한 230) → 3 단계 (R(T) · ΔEa) 는 따로 결정 · 도구 `melt_quench_uma.py --fix_density` (sha16 05fd2de2ce69fdf7 · selftest 126/126 · 깨기 4/4) · ⏩ **Codex DF = NO-GO** (P0 1 · P1 5 · P2 4 · 고정 밀도 NVT 방향 조건부 찬성 · `codex_DF_reply_…`) → **반영 947e83ba0** (결과 전): 녹음 판독량 window_mto_v1 (창 안 원점 · 문턱 승계) · gate_check NVT 구멍 셋 · `--stage1_verdict` · `--stage1_summary` (2 단계 시드 = 공통 통과 중 작은 둘 · 한쪽 계 닫힘 = 트랙 멈춤) · 러너 `tools/ionic/li2s2_stage1_runner.py` (첫 시드 녹음 판정이 담금질을 멈춤 · 상한 · 잠금) · selftest 152 · 15 · 깨기 7/7 · 5/5 · R0 ✅ (LiCl 2.07 · DF 확인) · ⏭ **Codex DG 발송** (`kb/reviews/codex_DG_prompt_li2s2_df_fixes_2026_11_03.md` · 고친 곳만) → GO 면 결정 활성 → kgy worktree · 러너 발사 (cascade v7 끝 ≈ 11-04 · 러너가 GPU 빌 때까지 기다림) · 2 단계 전: MD 압력 스냅숏 도구 · ⏩ **11-04 현재**: Codex DG → DH → DI → DJ → DK → DL → DM → DN 전부 NO-GO → 고침 (DM 고침 206d9d52 · 3d97d145 은 DN 에서 해제 · 마지막 DN 고침 091689c2 — 완료 판단 필드가 있는데 타입이 틀리면 해석할 수 없는 기록 (보류) · NUL 꼬리 문구 · 카드 v6) → ⭐ **DO 전 독립 리뷰 셋** (사용자 *"codex go 받을 수 있게 확실히좀 해봐"* · 서브에이전트 · Codex 방식 재현) → P0 3 갈래 (첫 시드 녹음 fail 이 지워짐 · 보존 · 끊긴 폴더 판정 세탁 · MD 뒤 산출물 안 봄) · P1 · P2 스무 건 남짓 → 고침 a5666b7c · 카드 v7 · 리뷰어 스크립트 재실행 모두 막힘 → 깨기가 시험 구멍 일곱 (DO6 · DO19 · DO24 · D22 · D23 · N5 · DN8 — 대부분 새 검사가 같은 입력을 먼저 잡아 가림) 을 드러냄 → 이유 검사 더함 (07abd5e1 · d3165b1a · 0e0c8739) · Windows 대비 (Codex 는 Windows · 시험만 · 39c02ed7) · 드라이버 sha16 e0ab597b426158d6 · selftest 220 · 100 · 깨기 222 / 222 빨강 (전체 실행 218 · 39c02ed7 + 시험 구멍 넷을 이유 검사로 고친 뒤 다시 4 / 4 · 0e0c8739) (`db/raw/li2s2_pre_do_review_2026_11_04/README.md`) → Codex DO 발송 (802290db) → **회신 DO NO-GO** (P0 복구 때 본 녹음 fail 을 장부에 안 적음 · P1 같은 열쇠 둘 · 러너가 무효 장부를 정상 꼴로 덮어씀 · P2 요약 예외 · 자식 신호 마스크 · `codex_DO_reply_li2s2_dn_fixes_2026_11_04.md`) → 같은 꼴 전체 고침 (115aa9eb · 카드 v8 · selftest 223 · 105) · DP 발송 전 독립 리뷰 둘 (첫째 P0 1 · P1 2 · P2 2 · 둘째 P1 2 · P2 4 · `db/raw/li2s2_pre_dp_review_2026_11_04/README.md`) → 고침 c8e7f1fc (카드 v9 · selftest 232 · 113) · 깨기 287 / 287 빨강 (전체 6eb03a10 빨강 264 · 무효 20 (주석 중간 자리 — 하네스 고침) · 초록 3 (DP18 · DP67 · DP68 — 시험 보강) → c8e7f1fc 에서 그 23 개 23 / 23) → **Codex DP 발송 대기** (`kb/reviews/codex_DP_prompt_li2s2_do_fixes_2026_11_04.md`) → GO 면 결정 활성 · kgy 는 esp 계정 그래픽 앱이 GPU ≈ 4 GB · 72 % 를 쓴다 (사용자 '놔둬야돼') → 발사 때 --start_max_mib 6000 · 첫 시드 벽시계로 속도 확인 ('사용자 (위임 10-30)') · kgy 1 단계 발사 · ⏩ **11-05**: 회신 DP NO-GO → 고침 (카드 v10 · 깨기 368/368) → Codex DQ 발송 (a4a29216) → **회신 DQ NO-GO** (P1 2 — 판정이 읽는 md_init_raw.xyz 가 지문 밖 · 정본 없는 미해결 기록 · P2 1 — 모순된 STOP · `codex_DQ_reply_li2s2_dp_fixes_2026_11_05.md`) → 같은 꼴 전체 고침 (c947a83c · 카드 v11) · DR 전 독립 리뷰 9 차 (`db/raw/li2s2_dr_mutation_2026_11_05/README.md` · 7 차 P0 = 내 6 차 고침의 퇴행 → 되돌림 · 8 · 9 차 P0–P2 없음) · 드라이버 250 · 러너 153 · 깨기 448/448 (5652bc84) → Codex DR 발송 (`kb/reviews/codex_DR_prompt_li2s2_dq_fixes_2026_11_05.md`) → GO 면 결정 활성 · kgy 1 단계 발사 (--start_max_mib 6000) · ⏩ **11-06**: **회신 DR NO-GO** (P1 2 — 기준 앞의 완료된 입력 불일치 판정을 무시 · '경로는 있는데 파일이 아님' 을 '없음' 으로 · P2 1 — Q5 문구 · `codex_DR_reply_li2s2_dq_fixes_2026_11_05.md`) → 고침 (86c2c229 · 카드 v12 — 기준 앞 면제는 실제 진행 중 incomplete 만 · 경로 상태 · 생성 예외는 부재 → 정상 파일만) · DS 전 독립 리뷰 3 차 (`db/raw/li2s2_ds_mutation_2026_11_06/README.md` · 1 차 P2 = 내 고침이 '진행 중' 을 상태만으로 정의한 구멍 → a807a8a6 · 2 · 3 차 P0–P2 없음) · 드라이버 252 · 러너 157 · 깨기 472/472 (cb4ba293) → Codex DS 발송 (`kb/reviews/codex_DS_prompt_li2s2_dr_fixes_2026_11_06.md`) → GO 면 결정 활성 · kgy 1 단계 발사 (--start_max_mib 6000) · ⏩ **11-06 (2)**: **회신 DS NO-GO** (P1 1 — 완료 여부를 확인 못 한 판정 (plan · 완료 기록을 옮김) 을 '진행 중' 으로 면제 · P2 1 — 직접 판정이 판독기가 거부하는 판정 링크를 따라감 · `codex_DS_reply_li2s2_dr_fixes_2026_11_06.md`) → 고침 (bd21f70c · 카드 v13 — 진행 판정 셋 (완료 · 진행 중 확인 · 확인 불가) · 지름길은 진행 중 확인 + 같은 plan · 완료 기록 시각 앞 · 직접 판정 경로 검사 · quench_ps 카드 대조) · DT 전 독립 리뷰 3 차 (`db/raw/li2s2_dt_mutation_2026_11_06/README.md` · 1 차 P1 · P2 = 내 고침이 카드와 대조 안 한 plan 값에 기댄 구멍 → 71296772 · 2 차 P3 → d888f9a7 · 3 차 P0–P2 없음) · 드라이버 254 · 러너 160 · 깨기 501/501 (e7aac6a1) → Codex DT 발송 (`kb/reviews/codex_DT_prompt_li2s2_ds_fixes_2026_11_06.md`) → GO 면 결정 활성 · kgy 1 단계 발사 (--start_max_mib 6000) · ⏩ **11-06 (3)**: **회신 DT 조건부 GO** (`codex_DT_reply_li2s2_ds_fixes_2026_11_06.md` · 63331be6 재현 · 새 P0 · P1 없음 · P2 1 — 시계 차이가 늘 보수적 보류로만 실패하지는 않는다 (완료 기록 시계가 앞서면 면제가 설 수 있다)) → 카드 v14 (시계 전제 = 회신 문구 그대로 · 운영 범위: kgy 한 기계 · 도는 동안 사람 들여다봄 없음 · 발사 때 시계 영역 기록 · 확인 전 대조) · 도구는 회신이 재현한 판 그대로 → 결정 `D-2026-11-03-li2s2-dense-window` **활성** (사용자 위임 10-30) → kgy 1 단계 발사 블록 전달 (--start_max_mib 6000 · esp 앱 그대로) → ▶ **발사 11-06 21:22 KST** (러너 tmux li2s2s1 · 21:23 A11 · GPU 5,501 MiB · worktree 9e18cd4e = 5a8a019a 도구) → ⏩ **11-07**: A11 (13.2 h) **fail** — PS₄ 보존율 11/12 < 1.0 (녹음은 통과 · A 는 탈락 하나 남음 — 하나 더면 트랙 닫힘 · 카드 4/5) · B11 녹음 통과 · 진행 중 (끝 ≈ 23:45 KST) · 10 시드 ≈ 132 GPU-h (상한 230) · GPU 8,487 MiB = 우리 MD 자신 4.5 GB (11-08 nvidia-smi · esp 등 ≈ 4.0 GB 그대로 → 6,000 문턱 걱정 없음 · 11-07 의 '우리 밖 ≈ 3 GB' 는 틀린 추정) · ⏩ **11-08 14:05**: A12 **통과** (11-07 23:35 → 11-08 12:40 · ≈ 13.1 h) → A = 탈락 1 · 통과 1 (A13–A15 셋 다 통과해야 4/5) · B12 진행 (12:41 시작 · 14:05 프레임 116 · 끝 ≈ 11-09 01:50) · B11 판정 줄은 감시 창 밖 → 판정 파일 읽기 요청 · 13:36 의 MD 는 B12 였다 (runlog `진행_2026_11_08`) · ⏩ **11-08 판정 파일**: B11 **통과** (11-07 23:34 · 사유 비어 있음) → A 탈락 1 · 통과 1 / B 통과 1 · 2 단계 후보에서 시드 11 은 빠짐 (A11 탈락) · ⏩ **11-09 07:50**: B12 **탈락** (PS₄ 14/15 · 01:11) → 두 계 다 탈락 하나씩 · 남은 여섯 (A13–A15 · B13–B15) 이 전부 통과해야 2 단계 (그때 시드 13 · 14) · 하나라도 탈락이면 트랙 멈춤 · A13 진행 (01:12 시작 · runlog `진행_2026_11_09`) · ⏩ **11-09 08:44** (새 감시 블록 · 최근 traj 순): A13 프레임 606 / 1051 (≈ 80.6 /h) → 판정 ≈ 14:20 · 그룹 정리 줄 전체가 보여 B12 의 PID 377268 = 11-08 13:36 의 우리 MD 로 확인 · GPU 8,951 MiB · 누적 ≈ 59.3 GPU-h (runlog `진행_2026_11_09.⏩_관측_2026_11_09_0844`) ⏩ **2026-11-10 트랙 마감** — B13 fail (PS₄ 13/15) → 03:23:39 stop_track (B 1/5 · A pending 2/3 · 77.9/230 GPU-h) · 사용자 *'이거 수용하고'* · `db/properties/lpscl_glass_dense_window_closed_2026_11_10.json` · `D-2026-11-10-li2s2-dense-window-closed` (위임 10-30) · 재개 조건 없음 · kgy 출력 폴더는 남김. ⏩ **2026-11-10 사용자 '이어서해' → 새 카드 li2s-3 설계 초안** (닫힌 카드는 안 연다 · 마감이 허용한 '다른 시드 게이트는 새 카드'): 바꾸는 것 하나 = 시드 포함 규칙 (PS₄ = 1.0 선택 → 기록만 · 문턱 없음) · 본 값에서 낸 사후 어림으로 옛 게이트는 B 가 4/5 를 넘을 확률 ≈ 6 % · 입력 = li2s-2 담금질 여섯 (다시 안 만든다) · 2 단계 = kgy 단독 16 런 (seed 11 · 12 · 600–750 K · 400 ps · 상한 160 GPU-h) · 도구: 담금질 드라이버 · 1 단계 러너는 카드 경로가 고정이라 안 건드리고 판정 파일을 읽는다 · MD 는 v2 kgy 러너를 환경변수로 · 읽기 블록 `db/inputs/li2s3_dense_ensemble_2026_11_10/check_inputs_kgy.sh` (시험함) · 🔔 사용자: 그 블록 출력 → 본 카드 · 결정 등록 · 발사 블록. ⏩ **11-10 16:47 kgy 입력 확인 → 본 카드 · 결정 `D-2026-11-10-li2s3-dense-protocol-ensemble`**: 여섯 구조 sha256 · 기록값 회수 (탈락 셋의 결함 = 3 배위 P + S–S · B13 은 P–P 꼴 · 통과한 B11 에도 다리 S) · 골격 게이트는 생산 첫 프레임 대비로 읽는다고 결과 전에 박음 (결함 시드는 글자 그대로 읽으면 판정이 안 선다) · 큐 `db/inputs/li2s3_dense_ensemble_2026_11_10/run_stage2_kgy.sh` (selftest 21/21 · 깨기 8/8 · 상한 160 h · 첫 런 8 h 를 도구가 건다) · ▶ 사용자 kgy 검사 블록 → 발사 (tmux li2s3s2) · 도는 동안 판독 소비자 · 압력 도구 · Codex 편지 초안. ⏩ **11-10 저녁 Codex DZ 회신 NO-GO** (`kb/reviews/codex_DZ_reply_li2s3_ensemble_definition_2026_11_10.md` · P0 0 · P1 6 = 실패 · 깨진 파일을 완료로 · 첫 런 한도 재시작 우회 · 비용 미확정을 0 으로 · 실행 설정 ≠ 카드 대조 없음 · GPU 대기 뒤 입력 결속 없음 · 손상 궤적을 골격 통과로 / P2 3 = 기존 S–S 쌍 소멸 미기록 · '산출 전체' 가 R 모집단 과장 · 3.2 % 에서 '우연' 결론 안 나옴 · 구조군 정의 · 여섯 시드 재사용은 조건부 찬성) → 카드 개정 DZ (결과 전 · 세 층 구조군 · 회신 문구 채택 · 골격 기록 ⓐ–ⓒ 기록만 · PS₄-only = 평가 불가 · 시드별 기술표 · 사후 어림 문장 낮춤) · 결정 `D-2026-11-10-li2s3-dense-protocol-ensemble-amend1` · 16 런은 계속 (v1 · 사후 검증 ①–⑦ 로만 받는다 · EB 에서 충분한지 묻고 아니면 v2 로 재실행) · ⛔ v1 큐가 멈추면 다시 띄우지 않는다 · cond550 · 3 단계는 v1 로 안 돌린다 · ⏭ 고친 큐 v2 · 사후 검증기 · 판독 소비자 · 압력 도구 · 대조 잡 → 편지 EB. ⏩ **11-10 판독 도구 `tools/ionic/li2s3_stage2_readout.py`** (verify · readout · control · selftest 31/31 · 깨기 25/25 · readout 은 카드 판독 허가가 있을 때만) · ⏭ kgy 대조 잡 (새 worktree · CPU 분석) · 압력 도구 · 고친 큐 v2 · 편지 EB · ⛔ 도는 큐의 ~/wt_li2s3 는 올리지 않는다. ⏩ **11-10 압력 도구 (pressure · 36/36 · 깨기 5/5) · 편지 EB 초안** (`kb/reviews/codex_EB_prompt_li2s3_dz_fixes_2026_11_10.md` — v1 런 사후 검증으로 받아도 되는가 · 큐 v2 를 추가 런 전으로 미뤄도 되는가) · 🔔 사용자: EB 발송 · kgy 대조 잡.
  ⏩ **Codex DG 회신 (11-03 · NO-GO · DF 핵심 MSD 반례 해제)** → 고침 (결과 전): 닫는 사건 (첫 시드 녹음 미충족) 은 판정 closes_system · STOP (ack 불가) · 장부 세 겹으로 재시작에도 남음 · 모든 탈출 경로에서 자식 멈춤 → 장부 · STOP → 잠금 해제 · 실행 중 상한 (카드 stage1_cap_gpu_h) · 판정에 원자료 지문 · 최종 구조 대조 · 선언 시드 전부 · flock · 입력 검사 · 카드 본문 · 드라이버 615445c9e0f54710 (selftest 185) · 러너 d736a65cbc775038 (selftest 36 · 진짜 판독 함수 · 깨기 36/36) · ⏭ Codex DH 발송 (`kb/reviews/codex_DH_prompt_li2s2_dg_fixes_2026_11_03.md`)
  ⏩ **Codex DH 회신 (11-03 · NO-GO · DG 일반 반례 대부분 해제)** → 고침 (결과 전): 장부 = 실행 목록 (빈 장부 · 누락 · 음수 · 하한 비용으로 통과 못 함 · 산출물 위 빈 장부 거부 · 고아 런 = 보수 상한) · run_id 로 폴더 · plan · 판정 · 장부를 묶음 (복사 · 자리 바꿈 · 중복 = 무효) · 그룹 정리를 대표와 따로 (TERM 무시 일꾼까지 · 못 비우면 런을 안 닫음) · 첫 시드 invalid = STOP invalid (27 · terminal 아님 · 폴더를 옆으로 + ack 로 재개) · 재판정 이력 · 드라이버 bc325e25ef7f2bba (selftest 191) · 러너 ee20b434b428b590 (selftest 49 · 깨기 53/53) · ⏭ Codex DI 발송 (`kb/reviews/codex_DI_prompt_li2s2_dh_fixes_2026_11_03.md`)
  ⏩ **Codex DI 회신 (11-03 · NO-GO → Codex 가 고침 묶음)** → 그대로 적용 (b7d11f81 · Linux 러너 58/58 · DI 의 보류 사유 해소) · ⏩ **정전 복구 개정 (사용자 '2번으로 가자')** → 0f51518d: 판정 없이 끊긴 런 (결과 파일 없음) 은 그 run_id 의 STOP 확인으로 시드마다 1 회 재시도 · 재부팅 고아 런 비용은 `--attest_cost` 로 사람이 근거를 보고 상한 (하한 이상) · 처음 제안의 '이전 부팅 마지막 로그 = 상한' 은 하한이라 버림 · 드라이버 193 · 러너 65 · 깨기 72 진행 중 · ⏭ Codex DJ 발송 (`kb/reviews/codex_DJ_prompt_li2s2_outage_rule_2026_11_03.md`)
  ⏩ **Codex DJ 회신 (11-03 · NO-GO · 정전 복구 방향 찬성 · P0 3 · P1 1 · Q1–Q4)** → 고침 **89d48885 ~ 7ac0be8e** (결과 전 · 위임 10-30): 재시도 이력은 필드가 아니라 실행 이력으로 (두 번째 실행부터 재시도 필드 필수 · 직전 실행 · 확인된 STOP · 선언 · stage1_attempt.json 대조 · 끊긴 런 재시도 수는 앞 실행 종류로 셈) · 판정 파일 없음 / 못 읽음 구분 (못 읽음 = 차단) · 보존 · 신원 검사를 invalid 런까지 · 장부 → 폴더 방향 · 증언은 하한이 유한 · 일치할 때만 (미상이면 비용 미확정 그대로) · 잠금 먼저 · 이미 확정된 것 거부 · 재시도 사유 = 카드 retry_reasons (결과와 무관한 사건 · `--ack_stop` 때 `--retry_reason` · `--retry_event` · `--retry_evidence` · `--declared_by`) · MD 완료 · FIRE 미완 = 보류 · 끝까지 돈 invalid 런은 다시 판정 못 하는 이유 선언 · 증언 필드 (사건 · 시각 기준 · 불확실성 · H 산출 · 확인자) · 실효 상한 = 230 + min(정전 손실, 45) · 상한 런은 budget_cap_raised 만 · 드라이버 207 · 러너 79 (Linux) · 깨기 **116 / 116 빨강** (본 판 초록 둘 = 시험 구멍 → 시험 보탬 d1fb5380 · `db/raw/li2s2_dj_mutation_2026_11_03/`) · ⏭ Codex DK 발송 (`kb/reviews/codex_DK_prompt_li2s2_dj_fixes_2026_11_03.md`) → GO 면 결정 활성 → kgy 1 단계 발사 블록 (cascade v7 끝난 뒤)
  ⏩ **Codex DK 회신 (11-04 · NO-GO · P0 2 · P1 2)** → 고침 **5f794e30** (결과 전): MD 완료 = 드라이버의 완료 기록 `md_done.json` (FIRE 전 · run_id · 스텝 · traj · thermo 해시 · 프레임 안 셈 · 손상된 완료 궤적 = 보류) · 실행 상태 = `run_kind` 한 곳 · **정전 추가 예산 없앰** (카드 v3 · 상한 = 230 그대로 · 사용자 *'정전이 그렇게 큰가?'* — kgy 10 월 끊김 셋 → 1 단계 동안 한 번 이상 ≈ 45–60 % · 재시도는 남기고 예산 혜택만 뺌) · 증언 양수 · 드라이버 207 · 러너 80 · 깨기 **125 / 125 빨강** (K1 시험 구멍 → 보탬 · `db/raw/li2s2_dk_mutation_2026_11_04/`) · ⏭ Codex DL 발송 (`kb/reviews/codex_DL_prompt_li2s2_dk_fixes_2026_11_04.md`)
  ⏩ **Codex DL ~ DP (11-04 ~ 05 · 전부 NO-GO)** → 각각 결과 전 고침 (카드 v4–v9 · 깨기 기록 `db/raw/li2s2_d{l,m,n,o,p}_mutation_*`) → **Codex DP 회신 (11-05 · NO-GO · P0 1 저장 경계 신호 · P1 2 현재 폴더 미해결 기록 · 요약이 러너보다 느슨 · P2 2)** → 고침 091353ed · e1455a2d · 698e1a8d + **DQ 발송 전 독립 리뷰 6 차** (같은 리뷰어 · 매번 반례 재현): 1 차 P1 1 · P2 7 · P3 2 → a06ca37a (요약 = 러너 같은 함수 · STOP 판독 · 장부 지문 · 판정 쓰기 구간 · 낡은 요약) · 2 차 P2 2 → 4b71cc21 (충돌은 닫지 않음 · 같은 입력이면 비과학적 판정 대체) · 3 차 P1 1 → ebf6b2ee (판정 쓰기 · 장부 적기 한 구간 · 장부가 비면 폴더 앞 판정) · 4 차 P1 1 → 5e08f724 (폴더 판정 기록 전체) · 5 차 P2 1 → 70f5b96a (첫 판정도 이력에) · 6 차 **P3 를 넘는 지적 없음** · 카드 v10 (`개정_DP_회신_고침_v10_2026_11_05` · 값 지문 그대로) · 드라이버 240 · 러너 135 (Windows 129) · 깨기 **368 / 368 빨강** (`db/raw/li2s2_dq_mutation_2026_11_05/`) · P3 둘 (잘못 보류 쪽 · 출구 = 사람) 은 한계로 적고 Codex 에 '기록되는 해결 명령' 이 필요한지 물음 · ✅ **Codex DQ 발송** (사용자 11-05 · `kb/reviews/codex_DQ_prompt_li2s2_dp_fixes_2026_11_05.md` · 기준 커밋 a4a29216) → ⏭ **회신 대기** → GO 면 결정 `D-2026-11-03-li2s2-dense-window` 활성 · kgy 1 단계 발사 (`--start_max_mib 6000` · esp 계정 GPU 앱은 그대로 둔다)
- ✅ **탄성 짝 닫힘 (11-03 · 트랙 탄성 · 1저자 = 사용자)** — 사용자 *'ㅇㅇ 그냥 stop하자'* (검사 ② 회색 권고 수용) → `db/properties/shear_b2o3_vs_lpscl16_2x_closed_2026_11_03.json` · `D-2026-11-03-shear-pair-closed` (active · 비준): modelc_2x 전단 기반 G · E **보고 안 함** · b2o3 128 은 1e-3 로 안 돌림 · 1e-4 재실행 없음 · 짝 판정 네 갈래 없음 · DEM 의 SE 영률은 modelc(62) 그대로 · 재개는 새 카드로만 (마감 §5 — strain 0.01 + 같은 골짜기 게이트 · 또는 64 원자급 새 모델). b2o3 영률 질문 (*'1e-4 로 60 개짜리?'*) → b2o3 는 128 원자 (Li₅₈P₈B₂S₄₁O₃Cl₁₆ · 반으로 못 쪼갠다 — 64 원자면 B₂O₃ 농도 2 배 = 다른 모델) · 7 월 실패 원인 = ± 전단이 서로 다른 국소 최소로 이완 (`kb/results/b2o3_elastic_analysis_2026_07_03.md`).
- ✅ **탄성 modelc_2x 12/12 끝 (11-03 14:18 사용자 watch · 트랙 탄성 · 1저자 = 사용자)** — 러너가 fit 까지 함 (고유값 전부 양수 · C44/C55/C66 나옴) · ⏭ 회수 블록 (gabia → `db/raw/elastic_modelc_2x_2026_11_03/` · fit · 입력 · 출력 꼬리 · 수렴 요약) → 짝 사전등록 (`shear_b2o3_vs_lpscl16_2x_prereg_2026_09_10.json`) 세 검사 (고유값 · 금지 off-diagonal · C44/55/66) → 통과면 B · G · E_VRH · ν · Zener (60-BFGS 사후 개정 표기) + 부수 보고 (modelc(62) 대비 셀 크기 효과) · ⚠ 짝 판정 네 갈래는 b2o3 (128) 를 아직 안 돌려서 보류

### ⏭-NOW-z28. 2026-10-28 — cascade v7 재개 결정 (트랙 cascade · 1저자 = 사용자) · CEI 체인 진행 (z27) · NdO 4.5 DFT Methods (트랙 CEI)
- ✅ **Li₂S 4×4×4 사슬 끝 (11-03 · 트랙 SEI · 1저자 = 사용자)** — gabia `■ DONE G2b ok` 08:01:03 (CI 12 반복 수렴 · 끝점 bfgs 15 둘) → 08:01:04 탄성 러너 풀림 (rc 0 · 12_m 진행 · GPU 41,124 MiB) · P1 → 끝 ≈ 3.8 일 (어림 10.86 일) · ⏭ gabia 회수 → `db/raw/li2s_neb_cellconv_2026_10_09/c444/` → 카드 C1 (|ΔEa| ≤ 30 meV) · G3–G5 판독 (값은 판독 전) · 런로그 `관측/11_03_10:38_사용자_watch`. cascade v7 38 / 40 · 누적 494.33 / 592 · 끝 어림 11-04 (런로그 `관측_2026_11_03_1038`).
- 👁 **gabia Li₂S 4×4×4 (11-02 09:02 사용자 붙여넣기 · 트랙 SEI · 1저자 = 사용자)** — 재부팅 없음 (uptime 193 일) · **G1 ok 10-31 15:25:13** (끝점 이완 ≈ 25.9 h · 설계 어림 ≈ 72 h 보다 짧다) → **NEB no-CI 10-31 15:25:18 시작** · GPU 35,584 MiB · 100 % · 탄성 러너 971786 `T+` (붙든 채 정상 → 사슬 끝에 풀림 → 12_m) · 런로그 `관측/11_02_09:02_사용자_붙여넣기` · ⚠ 얼려 둔 탄성 러너 971786 은 tmux **`r2el`** 안에 있다 (10-26 `r2stop_el_1026.sh` 가 r2 를 세운 뒤 같은 창에서 러너를 띄웠다 · 로그 `/root/logs/el_modelc2x_1026.log`) — r2 가 끝났어도 그 창은 닫지 않는다. (11-02 첫 판에 `el_mc2x_1001` 이라고 잘못 적었다 — 그건 10-01 러너의 옛 창이다.)
- 📰 **주간 정리 10-26 ~ 11-01 게시 (11-01 · 사용자 '일주일동안 뭐했는지 주간보고하고 웹앱 추가하자')** — `kb/reports/weekly_2026_11_01.md` = `/weekly` 기본 문서 · 작업 기록 (`/log`) 에 11-01 항목 + 10-06 ~ 10-31 빈 구간 표시 (커밋 637 · 실측 명령은 `webapp/app.py` JOURNAL_GAPS 주석). 그림 1 = Nd Q3′ Bader 밀도 품질 진단 (`tools/figures/fig_weekly_2026_11_01.py` · 기록 재현 · 깨기 selftest 8 · Origin CSV `weekly_nd_q3p_bader_density_check_origin_2026_11_01.csv`). ⚠ 그림을 만들다 찾음: Nd Q3′ 런로그 잡음_분포의 원소별 '원자당' 극대 수는 **위쪽 중앙값**이었다 (평균 아님) — 런로그에 주석 `주석_2026_11_01_잡음_분포_정의` (결론 영향 없음). 본문 숫자는 원장 · 런로그와 대조해 고쳤다 (SCF 고유값 진단을 띠틈으로 안 씀 · pp.x 는 GPU 빌드 · CEI 체인은 10-27 23:13 에 걸어 두고 Nd SCF 뒤 계산 시작). 웹 시험 642 통과 · kb lint 0 errors.
- ⛔ **10-30 오후 kgy 정전 (사용자 13:38 뒤 알림 · 시각 미상)** — 돌던 것: CEI 띠틈 체인 tmux ceigap (MnP₂O₆ vc-relax · 06:15 BFGS 13 · 스텝당 ≈ 100 분) · cascade 대기 tmux cv7main (런 없음 · 누적 446.56 그대로) · Nd Q3′ 블록은 아직 안 침. ⏭ **켜지면 순서대로**: ① 읽기만 (부팅 시각 · 시계 — 10-16 정전 때 2018 로 초기화 · tmux · GPU · 디스크 · CEI 상마다 JOB DONE · MnP₂O₆ 01 꼬리) ② CEI 다시 (run_kgy.sh 같은 R = 이어 돌리기 · 끝난 단계는 지문으로 건너뜀 · 끊긴 단계는 그 입력부터 다시 — MnP₂O₆ 01 이 안 끝났으면 처음 기하부터 (10-16 Li₃PS₄ 선례) 또는 기하 승계는 splice_relaxed 가 미수렴 vc-relax 의 셀을 안 넘겨서 따로 정한다) ③ cascade 대기 다시 (~/cv7_resume_1028.sh --wait — ⛔ ② 보다 먼저 띄우면 ceigap 이 없어서 cascade 가 바로 시작한다) ④ Nd Q3′ 블록 (시작 조건 그대로). ⏩ **켜짐 (사용자 · 'nd@p도 돌리자')** → 순서 바꿈: Nd Q3′ 를 먼저 (GPU 가 비었으니 시작 조건 없이) → CEI 는 run_kgy.sh 의 WAIT_FOR=ndq3p 로 Nd 뒤에 스스로 시작 (원래 설계 순서 · 끊긴 MnP₂O₆ .out 은 `.cut_1030` 으로 보관 뒤 그 단계부터) → cascade 는 `bash ~/cv7_resume_1028.sh` (ceigap 이 끝날 때까지 기다림). 블록 셋 + watch 전달. ⏩ **15:36 실행**: CEI 다시 (15:36:52 · MnP₂O₆ 01 BFGS 16 에서 끊김 → `.cut_1030` 보관 · 처음 기하부터) · Nd Bader 두 점은 **이미 끝나 있었다** (10-27 밤 실행 · 출력 미회수였음) · ELF 는 O NC 파일 MD5 불일치 (사이트 판 80a85145 ≠ Q3 2e7c0b1a) 로 건너뜀 → gabia Q3 폴더의 파일을 kgy 로 옮겨 ELF 는 MnP₂O₆ 뒤 시작 조건으로 · ✅ cascade 대기 15:41:56 다시 (tmux cv7main · ceigap 뒤 이어받기) · CEI MnP₂O₆ 01 15:36:53 처음부터 · ✅ O NC 파일 옮김 → ELF 15:42:42 시작 조건 대기 (NC 6 ✓) · Bader SCF 는 10-27 22:11–23:11 에 끝났었다 · Bader 후처리 실행기 `run_bader_pp_kgy.sh` + 요약 도구 `--roles` (결과 전 · selftest 11 · 27 · 깨기 7 · 5) → ✅ bader 실행파일 (gabia 와 같은 파일 · kgy 에서 gabia 로 바로 scp) · 후처리 16:48:56 끝 · 회수 5f6d35f3 · ⛔ **MP_07 AE 밀도 이상** (음의 밀도 0.19 e · Bader 극대 원자당 115 대 MLi_04 12) → **판독 보류** (C1–C4 안 냄) · 진단: 금속 아님 (틈 MP_07 2.50 · MLi_04 1.95 eV) · 음의 밀도는 save 밀도 단계 · PAW 구 겹침으로는 설명 안 됨 → ⏭ MP_07 Bader SCF 다시 (같은 입력 · 새 폴더 · ELF 뒤) 로 save 문제인지 가른다.
- 🧹 **kgy 정리 (10-31 · 사용자 '버려도 되는 잉여 파일 지우자')** — 디스크 **87 % → 77 %** (여유 121 → 208 GB). ① 다 쓴 worktree 21 개 ≈ 63 GB (b2o3_s6_src · li2s_glass_src · li2s_v2_src · lldvar_p1 · wt_agc_1002 · wt_agck12/9_1005 · wt_bmeas650_1014 · wt_bmeas_1016 · wt_ceigap (변경 1 = 10-30 extract_gap 수정 · 저장소에 있음) · wt_cv7main_1007/1012 · wt_cv7probe_1003 · wt_li2sB_up_1012 · wt_li2scc_1009 · wt_li3ps4_1005 · wt_li3ps4_600k_1013 · wt_mcsp_1021 · wt_ndq3p_1027 · wt_t50_1019 · wt_wadp2s_1021 — 전부 push 된 커밋의 사본) + prune ② CEI 끝난 7 상의 outdir wfc 임시파일 21 GB (NiP₂O₆ 10.1 · P₂O₅ 3.0 · Li₂SO₄ 3.0 · S₂Cl₂ 2.6 · Li₃PO₄ 1.0 · SO₂ 0.7 · LiCl 0.6 · 06 JOB DONE 확인 뒤) ③ 닫힌 · 회수된 계산 wfc 임시파일 5.2 GB (li2s 2×2×2 NEB 3.0 · force_check_700K 2.2) — `.save` · 출력은 그대로. 가드: 도는 잡 (cwd · 명령줄) · ~/work 링크가 가리키면 건너뜀 (가짜 홈으로 시험). 남김: 쓰는 worktree 넷 (wt_ceigap_1030 · wt_cv7main_1028 · wt_ndq3p_1030 · wt_ndbader_1030) · 본 저장소 · ~/lldvar · DEM (dem-*) · 변경 있는 mpm_fig_wt · lpsocl-331 · wad_v100_src · ymd-neb · 원장 ~/work/lpsocl_v0. 🔔 사용자: ~/work/bml 155 GB (기록에 없음) · li3n_dft 12 · vgcf_hbn 9.1 · runs/y_dft 5.5 GB 정리 여부. ⏩ **11-09 답 · 회수 블록** (`db/properties/kgy_disk_reclaim_2026_11_09.json`): 사용자 *'내꺼에 대한것만 지워야돼'* · *'bml 폴더는 내꺼야 (공유 기계 · 내 랩)'* · *'work 에 있는 것도 … 내 simulation 관련 · DEM 도 있을 수 있고 · 용량은 크지 않을 것'* ⇒ 지울 범위 = ~/work 전체 + 저장소 사본 · 홈의 나머지 (sdcp · pa* · kits_vgcfE · kg50_mpm · mpm_fig_wt · apps · .cache) 는 안 건드림. 조사 (11-09): 여유 98 GB · 89 % · 파동함수 상위 20 합 347 GB (bml 162 · CEI 97 · Nd ≈ 38 · li3n 14.5 · li2s 11.7 …) · QE 0 · li2s2 UMA 도는 중. 블록 = `db/inputs/kgy_disk_reclaim_2026_11_09/reclaim_wfc.py` (sha256 e3d9e36c…) — 닫힌 런 14 는 파동함수 전부 · 그 밖은 짝 QE 출력이 끝난 단위만 · 제외 CEI (판독 전 · 97 GB 는 판독 · 회수 뒤 후보) · li2s2 · 가드 도는 잡 · 24 h · 링크 · 남길 파일 재확인 · 가짜 홈 18 경우 시험. ibb 이동은 안 함 (파동함수는 재생성 가능 · kgy → ibb ssh banner 시간초과). 결과는 붙여넣기 뒤 기록. ⏩ **11-09 결과 ✅**: 지움 236.7 GB (3,243 파일 · bml 은 전부 `comp2v2_dft_0K` 162.4 · Nd 닫힌 런 ≈ 41 · lldvar sei_neb 7.5 · y_dft 5.6 · li2s 11.7 · 힘 대조 4.7 …) · df 916G 중 사용 551G · **여유 318G · 64 %** · 남길 출력 · 전하밀도 378 개 중 없어진 것 0. 건너뜀 135.4 GB: CEI ≈ 95 (제외 · 그중 outdir 임시 *.wfcN 35.7 GB 는 06 JOB DONE 확인 뒤 언제든 · .save 는 판독 뒤) · li3n 14.5 (짝 폴더에 미완 출력 p0_min2.out 외 3 · slab_bare.out) · Yonghoon-DEM-DFT/tmp galler · hbn · graphene .save (짝 출력 없음) — 64 % 라 더 안 지운다. 지운 목록 = kgy `~/reclaim_wfc_2026_11_09.log`.
- 🔑 **li2s 위임 (10-30 · 트랙 li2s = LPSCl@Li₂S · 논문 1저자 = 외부)** — 사용자 *'li2s (lpscl@li2s)는 이제 제1저자 확인안받고 원하는데로 해도돼'* → `D-2026-10-30-li2s-first-author-confirmation-waived` (active) · CLAUDE.md 1저자 줄 고침. 외부 1저자 회신 · 동의를 기다리지 않는다 · 원장에는 '사용자 (위임 10-30)' · 편지는 확인 경로 아님. ⏭ 위임 아래 다시 읽고 정할 것: 편지 DA 의 Q-DA-1~6 (우리 제안: A 650 K 안 돌림 · 'b2 — R 없음' 으로 닫기 · 다리 교환 = 미해결 목록 · 트랙 마감 문서 · 모델 검증 p1 문장 확정 · 미해결 ① '부분 해소' · BVSE 따로 싣기) · proposed 결정 둘 (`D-2026-09-11-lpscl-li2s-interphase` · `D-2026-10-19-lpscl-smallcell-glass-model-check`) — 자동 비준 아님. ✅ **같은 날 처리 (위임 · 편지 DA 는 발송 안 함)**: Q-DA-1~7 을 편지의 우리 제안대로 → **B 측정 가능 카드 마감** `lpscl_smallcell_glass_control_bmeasurable_closed_2026_10_30.json` (b2 · R 없음 = b2c · A 650 K 안 돌림 · `D-2026-10-30-lpscl-smallcell-glass-bmeasurable-closed`) · **트랙 마감** `lpscl_smallcell_glass_track_closed_2026_10_30.json` (주문장은 원장 파일에서 복사 · BVSE 따로 · 미해결 7 + 담금질 2 + 새 3 · 재개 조건 없음 · 1층 재개 조건은 안 지움 · `D-2026-10-30-lpscl-smallcell-glass-track-closed`) · 모델 검증 결정 **active** (결과 전 커밋 셋 대조 · 개정 10 은 kgy 원자료 회수 뒤였지만 판독량은 안 봄 — 편지 §6 에 적었던 것) · 09-11 계면상 카드 **superseded** (비준된 적 없이 닫힘 · 질문은 답 못 함) · 새 트랙 (Q-DA-7) 은 지금 안 엶 (GPU 가 차 있음 · 설계 초안은 마감 §6 · 열 때는 새 카드 + 사용자 결정) · 리뷰 색인 DA = '발송 안 함'.
- ▶ **cascade v7 남은 7 런** — 10-28 08:09 상한 461.4 게이트로 정지 (33 / 40 · 누적 446.56 · 설계대로) → 사용자 *'남은 7런 돌게 명령어줘'* + AskUserQuestion **상한 592 · CEI 끝나면 자동** → `D-2026-10-28-cascade-v7-main-round-cap2` (active · 592 = 446.56 + 7 × 단가 최댓값 20.685) · 옛 상한 결정 superseded (지문만 다시 냄).
- 러너 고침 (`run_cascade_v7_probe.py` · selftest PASS): ① 상한 결정을 superseded_by 사슬 끝에서 읽는다 ② 이어받기 때 budget.json 상한을 원장 값으로 맞추고 `cap_changes` 이력 (안 하면 감시 화면이 옛 461.4 · '남은 0') ③ `--resume --dry_run` 이 이어받기 검사를 읽기만으로 미리 돈다 (명단 · 남은 폴더 · 준비 사본 · 다음 런 비용 미리 보기) — 깨기 8/8 빨강 (사슬 3 · 상한 맞춤 1 · dry 미리 보기 4).
- ⏳ **kgy 대기 시작 10-28 10:20:34** (tmux cv7main · 러너 로그 *⏳ tmux ceigap 가 끝나면 cascade 이어받기 (상한 592)* · dry rc 0 확인 (상한 592 · 사슬 · 이어받기 검사 통과 · 다음 런 P2_Al2S3_G s2 · 남은 7 런 중 7 시작) · 런로그 `⏳_대기_시작_2026_10_28`) — 블록 `~/cv7_resume_1028.sh` (새 worktree `~/wt_cv7main_1028` → dry run → tmux cv7main 이 tmux ceigap 끝을 5 분마다 확인 → 이어받기) · 가짜 kgy 환경 시험 4 경우 통과 · 런로그 `▶_재개_결정_2026_10_28`. ⏭ 붙여넣기 출력 (dry rc · 상한 줄 · 대기 줄) 회수 → 런로그. 어림: ~~CEI 끝 ≈ 10-29 → … 끝 ≈ 11-02~~ ⏩ 10-28 20:11 정정 — CEI 의 TM+U 상이 이온 스텝당 ≈ 1 h 라 CEI 끝이 며칠 밀린다 → cascade 끝도 그만큼 뒤 (혼자 런당 ≈ 11.8 GPU-h · 남은 7 런 · 끝 누적 ≈ 530 은 그대로).
- 📖 **NdO 원고 Results 5 (NMR) 다시 읽기 (10-28 · 트랙 CEI · 1저자 = 실험 쪽 · 문장은 안 고침)** — ⭐ 사용자 10-28: 앞으로 **한국어 해석 + 우리 계산 비교만** ([ref] 후보 · 문장 점검 안 함 · CLAUDE.md CEI 줄) · NMR 쉬운 설명 요청 → 답함. 아래는 그 전에 적은 것 — 새로 찾은 것: 본문 ⁷Li 자리표시 **[1.48] → [1.16] ppm 이 `wu2026_ta_argyrodite_selfpassivating` (Angew. Chem. 2026 · Ta 치환) 의 무도핑 1.48 → Ta 1.16 ppm 과 소수 둘째 자리까지 같다** → 1저자 메모에 더한다 (실측값으로 바꿀 자리 · 그림 1g,h 는 10-27 판에서 아직 빈 틀). [ref] 후보: 3문장 morgan2021 · deklerk2016 · wu2026 / 7문장 wang2020 · feng2020 · wu2026 / 9문장 (Nd³⁺ 상자성) litdb 에 없음. 우리 계산값 없음 — 인용 규율 걸리는 곳 없음. Xu 2026 (Nd–O · Nano Energy) 은 ³¹P NMR 이 없었다 — 이 원고의 ³¹P 가 그 빈자리를 채운다.
- 🌐 **webapp 용어집에 NMR 설명 (사용자 10-28 *'nmr 설명을 우리 webapp에도 넣어줘 · glossary에?'*)** — 카드 `nmr_shift` (전자 구조) + 더보기 `kb/concepts/nmr_shift.md` (다섯 단계 · 원고 Fig. 1g · 1h 대 보기 · 해석 · 우리 계산과의 관계 = 원장 경로만 · 못 하는 것) · 그림 7 `docs/figures/nmr_shift/*.svg` (`tools/figures/build_nmr_shift_figures.py` · selftest 양성 1 + 음성 4 · 깨기 4/4 빨강 · ⁷Li 봉우리 = 원고 문장 숫자 검사) · litdb 13 편 methods 줄에 NMR 선언 (실제로 NMR 을 잰 논문만 · shin2026 의 '어휘 없음' 주석 갱신) → 카드 아래 논문 15 · Artifact 판 https://claude.ai/artifact/D5ERPbX5k8yvW3RnzdpMjD.
- 📝 **NdO 원고 4.5 DFT calculations (사용자 10-28 *'그냥 내 부분 method로 작성해줘라 · 저번 b2o3로 썼던 버전이랑 같은 형식으로'* · 트랙 CEI · 1저자 = 실험 쪽 박재현 · 원고 문장은 안 고침)** — `kb/papers/ndo_lpscl16_methods_2026_10_28.md` (본문 압축판 ≈ 440 단어 · SI 판 ≈ 920 단어 · 식 S1–S3 · 참고문헌 14 Elsevier 꼴 · 확인할 것 9 · 원고 숫자 출처 표 · 문장별 근거 표) + Word 둘 `kb/papers/ndo_lpscl16_methods_main_2026_10_28.docx` · `…_SI_2026_10_28.docx` (검사 PASS · 렌더 4 · 6 쪽) · 빌더 `tools/manuscripts/build_ndo_methods_docx.py` (한 원본에서 Word 와 md · selftest 11 · 깨기 4: 인용 순서 · 인용 빠짐 · md 갈라짐 · 짝 없는 '_' 가 Word 에서 사라지던 버그 — 렌더에서 잡음). 그림 넷: Fig. 3f,g NEB (Li₂S 3×3×3 V_Li⁻ · Li₃Nd 2×2×2 중성) · Fig. 3h = **MP 조회값** (우리 QE 아님 · 원고 숫자는 09-13 정정 **전** 판 — 출처 표) · Fig. 5e,f = pymatgen 계면 반응성 (NMC811 × LPSCl₁.₆ · NdO-LPSCl₁.₆ · 12 점 다 중간 x) · Fig. SX = 09-19 Nd CEI 띠틈 체인 (PAW psl · frozen-4f). ⏭ 확인할 것 1 (Li₃Nd NEB k · Li PP · QE 판 = gabia 한 줄 블록) · 2 (MP 띠틈의 계산 종류 · r2SCAN 출처 가능성) · 3 (Fig. 3h 숫자 ↔ 문장) · 1저자에게 보낼지는 사용자.
  ⏩ **같은 날 고침 (사용자 10-28)**: ① Fig. 3h 막대는 6 월 **MP 그림**의 숫자였다 (우리 8 월 QE DOS 체인 값 아님 · 그림 대조) → 사용자 *'우리 qe 값으로 하는게 맞는듯'* → 그림 값 = 우리 QE fixed-occ (Li₂S 3.44 · Li₃P 0.71 · Li₂O 4.99 · β-Li₃PO₄ 5.91 · 암염 LiCl 6.26 · Origin CSV `db/properties/ndo_fig3h_sei_gaps_qe_origin.csv`) · Methods 3 문단 = 8 월 SEI 체인 (같은 도구 규칙 · 밴드 수 5/5 · LiCl nk 35 대조) ② *'method니까 값은 안써도 될듯'* → SI 의 결과 값 넷 뺌 (Li₃Nd E_hull · 끝점 1.4 eV · μ_Li⁰ · LiCl hull 위) ③ NdP₅O₁₄ 는 09-19 체인으로 계산했다 (사용자 확인) → SI Fig. SX 문단에 이름 · 값을 원고에 넣으면 단서 (`HZ-cei-gap-ndp5o14-unreproduced`) 동반. 확인할 것 2 · 3 해소 · 새 10 (그림마다 PP 세트 다름 · 맞추려면 Li₂S · Li₂O · Li₃P 를 PAW 로 더 — 사용자 결정).
  ⏩ 사용자 10-28 *'우리 안한거는 빼도 되는거 아니야?'* · *'li2s 안했다는건 빼도 될듯'* → SI NEB 문단에서 '안 한 것' 두 문장 (3×3×3 시도 경위 · Li₂S 셀 수렴 미시험) 뺌 · Li₃Nd *'재구성된 2×2×2 모델 · 셀 크기에 수렴 안 됨'* 한 문장은 남김 (`D-2026-10-26-li3nd-neb-si-conditional` 조건 — 빼려면 결정 개정).
  ⏩ 사용자 10-28 *'li3nd 한해서 3*3*3은 크게 이완돼서 못했다 부분 추가할까?'* → Li₃Nd 만 3×3×3 시도 경위를 다시 넣음 (끝점도 크게 재배열 · 그 사이 CI-NEB 미수렴 · 107 원자) — 해 봤는데 안 된 일이라 '안 한 것' 이 아니다.
  ⏩ 사용자 10-28 *'이딴 지엽적인건 좀 빼줄래? 논문이 니 일기장이야?'* · *'이 수정들을 반영해서 짧은 버전도 마무리'* → SI 에서 기록용 디테일 (조회 시기 · 도구 · 파일 이름 · 판 번호 · 2π · 밴드 35 % · 섞음 · Broyden · 셀 거리 · 잔류 압력 · 중간 x 문장 등) 뺌 (≈ 680 단어) · 본문판 마무리 (≈ 370 단어 · NEB 이미지 수 · MP ID · 배경 전하 · smearing · 조성식 · 전압 범위 → SI) · 빌더가 판마다 인용 번호를 다시 매긴다 (본문판 13 개 = MV 빠짐 · selftest 13 · 깨기 확인). 올려 준 본문판 docx 는 직전 판과 글자 · 서식 같았다 (수정 없음 확인).
  ⏩ **독립 검토 (10-28 · 서브에이전트 · 22 건) 반영** — 기록과 하나씩 대조 → 반영 17 · 안 함 4 (#5 'not converged' 는 비준 문장 그대로 · #6 의 2π · #17 유한셀 보정 = 사용자 지엽 정리로 뺀 것 · #9 8c 문장은 맞다 · #20 단위 환산) · 보내기 전 1 (#10 Fig. 3h 막대). 주요: 반응에너지에 반응물 자체 분해가 들어간다는 문장 (열린계 `include_no_mixing_energy=True`) · *x* = Li 뺀 원자당 · 전압 여섯 나열 · MP2020 보정 + Wang 2021 Sci. Rep. (참고문헌 SI 15 · 본문 14) · PBE 과소 문장 · Nd 스핀/U 를 SI 2 로 (NEB 포함) + 4f 준위 빠짐 한 줄 · Fig. SX 단수 (NdP₅O₁₄) · 본문 2 문장 정리 + SI 한계 안내. #1 (Li₃Nd 단서 끝 꼬리 *'…not compared with other phases'*) → 사용자 *'빼 둔 채 · 예외 기록'* → **`D-2026-10-28-li3nd-neb-si-ndo-tail` 비준 active** (이 원고 SI 에서만 · `HZ-li3nd-neb-si-conditional` 예외 줄). 본문 ≈ 450 · SI ≈ 800 단어 · Word 둘 다시 빌드 (검사 PASS · 렌더 확인) · md 표 `독립 검토 (10-28) 반영`. ⏭ **보내기 전 (사용자)**: ① ✅ 확인할 것 1 닫힘 (10-28 gabia 붙여넣기 · Li₃Nd NEB k 3 3 3 · Li GBRV · Nd spdn PAW · nspin/U 없음 · QE NEB 7.4.1 · 09-19 Nd 띠틈 10 폴더 nspin/U 0 줄 (생성기 출력 양성 대조로 grep 확인) · 8 월 SEI P rrkjus · O kjpaw 0.1 · Li/Cl GBRV — Methods 문장 그대로 · `db/raw/ndo_methods_2026_10_28/gabia_check_1_2026_10_28.log`) ② Fig. 3h 막대 = 새 CSV ③ NdP₅O₁₄ 값을 넣으면 단서 문장 ④ 참고문헌 원고 목록에 합칠 때 번호 다시.
  ⏩ **발송 묶음 (사용자 10-28 *'csv주고 handoff도 같이줘'* · *'이거랑 같이 보낼게'*)** — Word 둘 (사용자 Downloads) + `db/properties/ndo_fig3h_sei_gaps_qe_origin.csv` + **새 `db/properties/ndo_fig5ef_reaction_energy_origin.csv`** (NCM811 × LPSCl₁.₆ · NdO-LPSCl₁.₆ · 여섯 전압 · 최소 반응식 · Nd 산물 · 원장 `cei_interface_V_x002_2026_09_28.json` 에서 옮김 · 머리 줄에 읽는 법 = x 0.02 차이는 전 칸 평균이 ±0.010 안 → 크기 · 덜/더 반응으로 안 읽음 · 산물로 비교) + 인계 카드 `kb/projects/handoff_ndo_methods_2026_10_28.md` (1저자용 · 그림 셋 할 일 · NdP₅O₁₄ 단서 영어 한 줄 · 11 종은 다음 주). ⏭ 사용자가 박재현에게 전달.
  📖 **NdO 원고 REELS 문단 (Fig. S10 · 10-28 사용자 붙여넣기 · 한국어 해석 + 우리 계산 비교만)** — O 만: 정본 띠틈 LPSCl₁.₆ 2.099 → LPSOCl 2.2309 eV (같은 비교군 · +0.13 · 방향 같음 · 우리 셀 O 0.2 대 원고 0.03 ≈ 7 배라 크기 못 견줌 · 기록은 'O 2p 가 VBM 아래 2.3 eV 넘게 묻혀 가장자리 상태 없음') · Nd 몫: 정본 띠틈 없음 (n5fu PDOS 는 DOS 문턱 판독 · 전도띠 쪽 Nd 지분 ≈ 1/4 은 잠정 카드 `ndo_passivation_argument_2026_09_14.json` · 인용 안 함) · 전자 전도도 = 계산 안 함 (같은 카드 §4: 2 eV 대 진성 캐리어 ≈ 0 → 'consistent with' 수위가 맞다).
- 🖥 **웹앱 화면 폭 고침 (사용자 10-28 *'웹앱에 이렇게 최적화 안되어 있는게 꽤 있는거 같은데'* → *'웹앱 수정 됐어?'*)** — 조사 에이전트가 102 쪽 × 두 폭 (1920 · 1440) 실측 → 원인 8 갈래. 고친 것: ① 메모 여백을 메모 · 초안이 있을 때만 연다 (`docnote.js` syncOn · 개념 페이지 15 쪽 본문 428 → 1274px @1920 · 388 → 874 @1440) ② `.content` 1240 → 1600px + min-width:0 ③ 961–1280px 개념 페이지 격자 깨짐 ④ `.doc img` 폭 제한 ⑤ 대시보드 최신 카드 한 줄 (`grid-latest`) ⑥ `.doc` 900 → 1200px ⑦ `.doc table` 스크롤 상자 + position:relative (KaTeX MathML 이 빠져나가 /concept/beta-gate 2182px 이던 것) ⑧ /paper 메모가 문단 옆에 (`.dn-host`) · 카드 안 mono id 줄바꿈. 덤: `plotlyFont` 를 `<head>` 로 (/cascade · /compare 차트 오류) · kb/physics Nd₂O₃ 문서 그림 두 장 경로 (`../../` → `/api/file/`). 메모 창은 그대로다 — 메모가 있거나 오른쪽 클릭으로 쓸 때만 열리고, 0 건이면 머리 배지가 *'📝 메모 0 · 본문 오른쪽 클릭으로 추가'* (개념 · 문헌 모달 · 이제 /paper 에도 · 사용자 *'메모창은 아예 없어진거야?'* 에 답). 시험: 웹앱 642 passed (CSS 잠금 시험 포함 · 일부러 깨면 FAIL) · docnote 브라우저 시험에 '메모 0 → 여백 안 엶 / 초안 → 엶 / 취소 → 닫음' 추가 (일부러 깨면 FAIL). 다시 잰 결과 (102 쪽): 가로 넘침 @1920 2 → 0 · @1440 13 → 0 · 새 페이지 오류 0 · /paper kim2025 메모 27 개가 문단 옆.
- ⛔ **10-30 06:15 원격 두 화면 (사용자 붙여넣기)**
  · **gabia — 탄성 러너 얼린 채 GPU 빈 지 ≈ 31 h (내 실수)**: 10-27 붙듦 블록대로 13_m 이 10-28 23:07:54 에 스스로 끝났고 (BFGS 51 · |F| 0.0018) 러너 971786 은 T 로 얼어 있다 · GPU 1 MiB. Li₂S 4×4×4 실행기를 '13_m 이 끝나기 전에 드린다' 고 했는데 안 드렸다 (task 86 · 87). 풀기 = `pause_relax_at_bfgs.sh --release /data/work/runs/li2s_neb_cellconv_444_1027/elastic_hold.txt` (12_p 로 이어짐). 🔔 사용자 결정: 지금 풀고 Li₂S 를 12_p 뒤로 vs 실행기를 만들 때까지 빈 채로.
  · ⏩ **처리 (10-30)**: gabia 탄성 러너 06:31:11 풀림 (S+) → 12_p 시작 (GPU 23.8 GB · 100 %) · 순서 개정 `D-2026-10-30-li2s-444-after-12p` **비준 active** (사용자 '탄성 지금 풀기 · Li₂S 는 12_p 뒤' · '이번에는 확실하게 해') · 자동 사슬 `db/inputs/li2s_neb_cellconv_2026_10_09/run_li2s444_chain_gabia.sh` (12_p pw.x 확인 → 붙듦 → GPU 빔 → P1 david/ppcg/paro (≤ 46,000 MiB · 처음 통과) → 끝점 → no-CI → CI → **어떻게 끝나든 러너 풀기** · selftest 13 · 깨기 4/4 · P1 기준은 실행 기록에 결과 전) → ✅ **06:50:55 사용자 실행 · 06:51:58 붙듦 걸림** (HEAD 09c7f83b5 · 점검 통과 = GPU pw.x · neb.x · 탄성 러너 971786 T · 12_p pw.x 3156442 는 끝까지 돈다 · 최대 1,209,600 s · EXIT 안 만듦) · 09:12 watch 12_p bfgs 2 · |F| 0.006465 · GPU 41,138 MiB 99 % → ⏭ 12_p 가 스스로 끝나면 GPU 빔 두 번 → P1 → 사슬 (사람 손 없음) · 다음 볼 줄 = chain.log `✓ strain_12_p 끝` · `✓ P1`. ⏩ **13:10:15 12_p 끝 (BFGS 6 · |F| 0.0025) → 13:27:50 P1 david 통과 (VRAM 최고 39,138 MiB · 반복당 286.5 s · 어림 10.86 일 ≈ 11-10) → 사슬 시작 (끝점 이완)** · 탄성 11 / 12 · 러너 T 그대로 · 런로그 `관측`. kgy NiP₂O₆ 재추출 4.2728 eV (↑132/↓124 · 닫힌 껍질 6/6 재현 · 원인 = nscf 가 scf 저장본의 점유 설정을 다시 읽어 tot_magnetization 을 버림 · 판독 전).
  · **kgy — NiP₂O₆ 01–06 끝 (21.6 h) · 갭 −4.894 = 도구 오류**: `extract_gap.py` 가 스핀분극 nscf 에서 M 을 못 읽으면 조용히 0 으로 셌다 → 고침 (머리말 up/down · 없으면 멈춤 · QE HOMO/LUMO 대조) · ⏭ kgy 블록 (worktree 의 도구만 바꿈 · 7 상 다시 뽑아 대조 · NiP₂O₆ 교체 · MnP₂O₆ 은 자동). MnP₂O₆ vc-relax BFGS 13 · M 20.00 · 스텝당 ≈ 100 분. kgy 디스크 85 %.
- ✅ (11-03 돌았고 닫힘 · Nd 묶음 마감 ⏭-NOW-z29) Nd Q3′ (ndq3p) 를 언제 돌릴지 — CEI 뒤에 띄우면 cascade 와 GPU 를 같이 써서 런 단가가 오른다 (592 는 단가 최댓값 20.685 기준 · 그보다 비싼 런이 나오면 마지막 런이 게이트에 걸릴 수 있다). ⏩ **10-30 사용자 '지금 돌리자'** → 지금은 GPU 가 안 된다 (MnP₂O₆ 13.8 GB + Nd ≈ 10 GB · 24 GB 카드) → run_kgy.sh 에 시작 조건 (`START_AFTER_FILE` = CEI 의 CoS₂ 01_vcrelax.out · `START_AFTER_TMUX` = ceigap · 시험 11 · 깨기 3/3) → 점검은 지금 · 계산은 MnP₂O₆ 이 끝나는 순간 (금속 넷 옆) · 런로그 `실행_10_30_시작_조건` · ⏭ kgy 블록 출력 · 카드 비준 (권고: 비준).

### ⏭-NOW-z27. 2026-10-27 저녁 — CEI 생성물 11 종 띠틈 (트랙 CEI · 1저자 = 실험 쪽 박재현 · 요청자 · 결정은 '사용자') · kgy
- **요청**: 박재현 카톡 — CEI 파일 생성물 11 종 (Li₂SO₄ · SCl(=S₂Cl₂) · CoS₂ · LiCl · NiS₂ · Ni(PO₃)₂ · SO₂ · Mn(PO₃)₂ · MnS₂ · Ni₃S₄ · Li₃PO₄) 의 띠틈을 NdP₅O₁₄ 아래 그림에 · 사용자 *'이렇게도 들어왔는데 kgy에서 진행하자'* (실행 승인) · 사용자가 박재현에게 *'이번 주는 안 되고 다음 주'*.
- **출처 대조**: 목록 · 첫 등장 전압이 `cei_figs/cei_x_scan_panels_x002.csv` 원고 조성 (nd_p_002_asused) **반응 최소점 24 칸** 의 Nd 없는 생성물과 정확히 같다 (NiS₂ 3.5 V 포함). '칸수/367' 은 재현 못 함 (그쪽 집계).
- **카드 · 결정 (proposed)**: `db/properties/cei_product_gap_card_2026_10_27.json` · `D-2026-10-27-cei-product-gaps` · 런로그 `cei_product_gap_runlog_2026_10_27.json`. TM 6 종은 허용 상태가 여럿 → **X(MP 자성 배치 · MP U 규약)** 로 선언 · 분자결정 SO₂ · S₂Cl₂ 는 MP 셀 고정 · LiCl · Li₃PO₄ 는 기존 값 (6.2603 · 5.9121) + kgy 대조 잡 3 종 (LiCl · Li₂S · Li₃PO₄ β · |Δ| ≤ 0.02 eV 통과해야 다음) · MP 대조는 GGA/GGA+U 출처만 (09-30 r2SCAN 교훈).
- **도구 (결과 전)**: `fetch_sei_structures.py --pick` (관측 다형 · hull 상 · MP 자성 · 갭 출처 꼬리표 · selftest 20 · 깨기 5/5) · `build_dft_inputs.py` TM 경로 (`--tm_state mp --hubbard mp --ecut_min --fixed_cell --pseudo_dir_run` · selftest TM 25 · 깨기 8/8 · 옛 입력 바이트 동일) · `run_sei_dft.sh` (`SEI_MIN_FREE_MIB` VRAM 대기 · 01_relax.in 고정셀 · selftest 14 · 가짜 pw.x e2e).
- ⏭ **다음**: ① gabia 조회 블록 (검사용 · MP API · PP 복사 · QE 안 돈다) → push ② 여기서 다형 확인 · 레지스트리 'declared' 등록 · 입력 생성 · kgy 러너 ③ kgy (Nd Q3′ ndq3p 뒤 · cascade 옆) ④ 판독 R1–R6 · Origin CSV.
- ✅ **사용자 결정 셋 (카드 §9) — 10-27 '권고대로해 ㅇㅇ'**: ① vc-relax 허락 ② TM = MP 자성 배치 + MP U ③ 관측 다형 → `D-2026-10-27-cei-product-gaps` **비준 active** · CLAUDE.md 이완 예외 줄에 올림.
- ✅ gabia 조회 (b44d899c · 문제 0): 다형 9 · MP 자성 · 갭 출처 (전부 GGA · NiP₂O₆ 만 GGA+U) · PP 복사. ⚠ **09-19 CEI 갭은 PAW psl 세트 · 08 SEI 갭 (LiCl · Li₂S · Li₃PO₄) 은 GBRV 세트였다** → 카드 '같은 PP' 전제 거짓 · CoS₂ MP 자리 모멘트 0 인데 요약 총 4.0 μB (그대로 옮기면 비자성 둔갑) · MnS₂ 규칙 결과 = Pnnm (hauerite 아님).
- ✅ **개정 1 비준 (10-28 '그냥 이대로 비준하자' · active)** (`D-2026-10-27-cei-product-gaps-amend1` · 카드 §12 · 비준은 대조 잡·LiCl·Li₃PO₄ 결과 뒤 · 내용은 결과 전 그대로): PP = 09-19 PAW psl + GBRV Co·Ni·Mn · LiCl·Li₃PO₄ 다시 잼 · 대조 잡 = P₂O₅ (5.186) 하나 · TM 'Unknown' 처리 (a/nm/b/c) · MnP₂O₆ MP 대조 없음 · Mn 90/1080. 입력 12 · run_kgy.sh 준비 끝 (개정 1 proposed 면 '잠정 실행').
- 🔔 박재현에게 그동안 MP 값을 줄지 (출처 꼬리표와 같이만 · 금속 넷은 '금속').
- ▶ **kgy CEI 갭 체인 실행 중** (10-28 09:20 watch: 대조 잡 P₂O₅ 5.1864 ✅ Δ 0.0004 · LiCl 6.264 · Li₃PO₄ 5.930 (08 GBRV 대비 +0.004 · +0.018 · 기록만) · Li₂SO₄ 03 k 84/100 · 개정 1 비준 10-28 → 정식 · **19:14 watch: 완주 6 / 12** — Li₂SO₄ 6.056 · S₂Cl₂ 2.656 · SO₂ 2.520 (닫힌 껍질 다섯 끝 · 전부 절연체) · NiP₂O₆ vc-relax M 8.00 μB (선언 FM · MP 7.88 · R4 안) · 남은 MnP₂O₆ → 금속 넷 · ~~어림 끝 ≈ 10-29~~) · **20:11: NiP₂O₆ vc-relax BFGS 6 · 이온 스텝당 ≈ 1 h** (스핀 + U ortho-atomic 힘 · 응력 · SCF 16 회 — 닫힌 껍질보다 훨씬 무겁다 · 멈춤 아님) ⇒ 끝 어림은 며칠 단위로 정정 · cascade 재개도 그만큼 밀린다 · 설정 변경 없음 · 자세한 감시 = `watch_gabia.py --sei_only` (순서 · 단계별 벽시계 · 자기모멘트 · 지금 단계의 BFGS/SCF/k 진행 · 대조 잡 · 러너 로그 끝).
- ▶ Li₂S 4×4×4 자동 사슬 gabia 실행 중 (10-30 06:51 붙듦 걸림 · 12_p 끝나면 P1 → NEB · ⏭-NOW-z28 의 ⏩ 10-30 줄) · (그대로) Nd Q3′ kgy 실행 출력 대기 ✅ (11-03 Nd 묶음 마감).

### ⏭-NOW-z26. 2026-10-27 낮 — 웹앱 최신화 · litdb 9 편 병합 · NdO Intro 2–5문단 · site-analysis 1.11.0

- ✅ **웹앱 최신화** (사용자 *'웹앱도 최신으로 수정을 해줘'*) — 화면 넷이 10-04 ~ 10-06 에서 멈춰 있었다:
  · **원장 참조 파싱** — `webapp/data.py::ledger_doc_ref` (경로 = 첫 공백 · `#` 앞). 결정 card `kb/open_items.md ⏭-4 (…)` 를 통째로 경로로 읽어 `/kb` 에 '⛔ 파일 없음' · 판정 원장에 죽은 문자열 2 (그 kb 문서 · `wad_aprime_pilot_prereg_v5` 카드 json) 였다 → 고침 · 시험 4 (음성 포함 · 호출부 되돌리기 · 헬퍼 '#' 만 자르기 두 깨기 다 빨간불).
  · **대시보드** (daily_refresh ⛔ dashboard · 10-06 에서 20 일) — 문장을 결정 제목 · 마감 파일 허용 서술에서 읽는 카드 7: li2s 카드 셋 마감 (게이트 통과 수만) · cascade v6 → v7 (런로그 최신 관측 줄) · ESW G2 · SDCP C-12 · Nd S 빈자리 · Li₃Nd r2 · NEB (장벽 숫자 없음) · 인용 검산 규칙 셋 + Nd ICOHP 09-24 마감 줄 · SDCP 08-28 카드의 'VASP 0잡' 줄에 당시 표시. 제목에 W · 수송 절대값 단위가 오면 옮기지 않는 거름 (`_CARD_UNIT_BAN`). → daily_refresh dashboard ✅.
  · **`/adhesion` 원장** (`db/pipelines/adhesion_pipeline.json` · 10-06 에서 멈춤) — 로그 9 줄 (10-08 CU ~ 10-27 해제 발송 · W 값 없음) · V5 · DEM 열린 항목 상태 · 외주 2차 열린 항목 새로 · 단계 문구.
  · **`/cascade` 카드 계보**에 v7 — 말단이 v6 · v7 둘 (v7 은 supersedes 가 아니라 v6 마감의 재개 조건으로 열렸다 · 시험 기대값 그 이유로 고침).
  · **`/li2s` 처음 보는 분께** (10-04 에서 멈춤) — 10-05 확정 · 대조 계 c2 (통과 수는 마감 기록 자리표시) · 650 K 는 '판독 끝 · 결과는 편지 DA 로 먼저' (숫자 안 실음) · 음성 시험 1 (숫자를 박으면 빨간불 확인).
  · litdb 10-14 묶음 넷 (LPSCl 진밀도 1.64 계보) → `comparison_vs_ours_DEM.md` §A 블록 (최신 digest 표면 시험).
- ✅ **litdb 9 편 병합** (에이전트 9 개 · 보고 사본 scratchpad `litdb_merge/`) — INDEX.md 8 행 (+ INDEX_DEM `meng2026` · `build_index.py`) · `comparison_vs_ours.md`: 참조키 [Xu26CP] · [Burov26CT] · [Park26FIB] · [Guan26FeCo] · [Luo26Sep] · [He26Cl4D] · J-0 [WangG26uMLFF] · A · B (B①–③ · B④ · B⑤ 셋) · C · D 행 · §H 두 칸 (Cl 재분배 축 새 행 · E_v 행 보강) · J-1 외부 대조 한 줄 · 새 블록 **J-63** (LLZO\|Li₁₃Si₄ 열전지) · **J-64** (Li\|LLZO MLMD · Arrhenius D–T 짝 밀림) · **J-65** (MatterGen F⁻ 깔때기) · **J-66** (FeCo Li₂S CHE 사다리) · **J-67** (Li–S 분리막 리뷰) · **K-15** (Zn–I₂ 후막) · DEM §F 한 줄. `build_index.py --check` 미등재 0 · DFT 비교 223/223 · 새 표 행 칸 수 대조 0 불일치 (uMLFF 행의 `|F_DFT|` 이스케이프 · LLZO 행 셋째 칸 고침) · `_sources.json` 재생성. ⚠ 에이전트가 고친 추출기 결함 (도구는 안 고침): 글리프 텍스트 플롯 건너뜀 · 캡션 아래 오배정 (burov S27 — `--dedupe --apply` 가 맞는 그림을 지울 수 있다) · Research Square · Word 원고 레이아웃 캡션 앵커 실패 · APS 로마 숫자 표.
- ✅ **NdO 원고 Intro 2 · 3문단** 번역 · 해석 (트랙 CEI · 1저자 = 실험 쪽) — 우리 값 없음 · [ref] 후보: 2문단 Kang 2025 (같은 그룹) · Schwietert 2020 / 3문단 Kang 2025 (원래 뜻 그대로 인용) · O 치환 = `yang2025_lao_dualdoping_argyrodite_lacl3` (La→P 자리 · O→PS₃O — Nd/O 와 가장 가까운 선례) · Sb = `ma2024_sb_doping_lpsc_conductivity` · Song 메카노퓨전 · Nb = litdb 없음 / 4문단 (대가 · 연구 공백) O 치환 σ 손실 = `yang2025_lao…` (La 가 커서 격자는 늘어남 — O 단독 문헌이 더 맞다) · 다층 SE = `lu2024_lowtemp_assb_li2zro3_interface`. 다음 = 5문단. ⚠ **결과 문단에서 쓸 것 — 산화 onset (내가 처음에 '없다' 고 잘못 말했고 사용자가 잡았다 · esw*.json 만 보고 CEI 장부를 안 봤다)**: `db/properties/cei_esw_Li_x002_2026_09_28.json` (Li 개방 · MP hull · LiS₄ 포함 · 조성만으로 hull 분해) — comp1 = modelc = **LPSOCl = O 만 0.03 = 2.14 V** · Nd 들어간 조성 **1.92 V** (Nd₁₀S₁₉) ⇒ 이 축에선 O 가 onset 을 안 올리고 Nd 는 낮춘다. 정본 2.256 V (`esw_lis4excluded.json` · LiS₄ · SCl₃ · Li₅PS₄Cl₂ 제외) 는 comp1 · modelc 뿐 — 두 기준을 섞지 않는다. 원고가 '산화 안정성 향상' 을 우리 계산으로 말하면 다른 축 (생성물 · 부동태화 · 동역학) 이어야 한다. O 효과를 우리 MD 로 받치는 것은 레지스트리 금지 (`difference_with_lpsocl_as_O_effect`).
- ✅ **NdO 원고 Intro 5문단 (Herein)** 번역 · 해석 — 조성식 전하 균형 ✓ · x = 0.02 (Li5.44Nd0.02P0.98S4.37O0.03Cl1.6) = CEI 장부 `nd_p_002_asused` 그대로 · 탄성률 15.1 → 13.9 GPa · 접착 에너지 = AFM 힘 분광 (실험 · 우리 W_ad 아님) · 산화 전하량 349.6 → 257.5 mC = CV 적분 (Fig. 4a 색 라벨 대조 ✓ — 텍스트 추출이 줄을 섞었을 뿐).
  · ⛔ **Li₂S ↔ Li–Nd 장벽 비교가 원고 다섯 곳**에 있다 — 초록 (ms 9) · Intro 5 (*'the Li–Nd alloy lowers the Li migration barrier relative to Li2S'*) · 결과 (ms 32 · 0.305 대 0.229 eV) · 결론 (ms 48) · Fig. 3f,g 캡션 (ms 81). `D-2026-10-26-li3nd-neb-si-conditional` (active · 사용자 10-26) 이 막은 그 순위 문장이다 (원고가 그 결정 전 판으로 보인다). ✅ **사용자 10-27 결정 — 이 원고는 원고 그대로 둔다 · 다시 짚지 않는다** (결과 문단 · Fig. 3g · 결론에서도). Methods 의 NEB 는 실제 돌린 설정대로 적는다 (Li₂S 3×3×3 · V_Li⁻ · jellium / Li₃Nd 2×2×2 · 중성 공공 · CI-NEB).
  · **O 와 산화 안정성** (사용자 10-27 *'확실히 O가 그런면에는 산화안정성을 높이는거의 근거가 되긴 하네'*) — 장부가 받치는 것은 (나) 뜻뿐: onset (P 에 안 묶인 S²⁻ · 2.14 V) 은 O 로 안 움직이고, 그 뒤 O 에 묶인 P 가 인산염으로 더 높은 전위까지 남는다 (LPSOCl: 골격 2.356 V → Li₄P₂O₇ 2.700 · LiPO₃ 2.914 · P₂O₅ 3.690 V / 원고 조성: Li₃PO₄ → NdPO₄ 2.446 → LiNd(PO₃)₄ 3.079 V · 끝까지 인산염). 대조는 comp1 이 아니라 **같은 Cl 의 짝** (modelc ↔ `o_only_003` · `nd_p_002` ↔ `nd_p_002_asused`) — onset 에서 빠지는 Li 는 같고 차이는 2.36 V 뒤에만 난다. 크기: x = 0.02 에서 O 에 묶인 P 0.8 % · 2.36 V 에서 덜 빠지는 Li 식단위당 0.02 (0.6 %) 대 실험 Q −26 % ⇒ 계산은 '반응한 한 단위가 내는 전자 수' 만 주고 −26 % 는 '얼마나 반응했나' (부동태화 · 속도 · 탄소 접촉) 쪽이다 — **방향 · 생성물의 근거이지 크기의 근거가 아니다.** Fig. 4a CV 도 같은 꼴 (두 곡선이 figure-read ≈ 2.9 V 에서 같이 올라가고 높이만 다르다). 원고 결과 문단 (ms 34) 은 이미 *'may … limit decomposition'* 으로 써 있어 이 범위 안이다. ⚠ 원고 조성의 hull onset 은 1.92 V (Nd 황화물 · 식단위당 Li 0.016) — 결과 문단에서 같이 본다. 다음 = 결과 문단 · 끝에 4.5 DFT Methods.
- 🔧 **site-analysis 1.11.0** (10-23) — ③ 24g/48h 계획 줄에 판 고정 1.11.0 (면 공유 다면체 자리 공간 분할 · `transition_events()`) · 착수는 보류 그대로.
- 사용자가 정할 것: ✅ [CEI] NdO 원고의 장벽 비교 — 원고 그대로 (사용자 10-27) · 그대로: cascade 상한 재비준 (≈ 560 권고) · li2s 편지 DA 발송 · ✅ Nd Q1 카드 비준 (11-03) · DEM 회신 10 (단계 1–4 반송 뒤) · ✅ gabia r2 닫는 숫자 (11-02 · li3nd 런로그 `✅_r2_닫음_2026_10_26` · 누적 BFGS 311 · 미수렴).

### ⏭-NOW-z25. 2026-10-27 — 본 세션 복귀 (evac 82 커밋 fast-forward) · W_ad 해제 파일 발송 · cascade v7 도는 중 (게이트 ≈ 33/40) · NdO 원고 같이 읽기 시작
- ✅ **본 세션 복귀** (경우 A · `aaa275e2` → `5b6d67ba` · 강제 없이 push · ■2 전부 기대값: lint 0 · 결정 149 · 판정 8 · 규약 0 위반 · 웹 2 failed (대피 전부터의 둘) / 635 passed / 2 skipped · selftest 열한 개 통과). 이제 원격 회수 블록은 friendly 로.
- ✅ **W_ad 단계 1–4 해제 파일 + 메일 업체 발송 (트랙 W_ad · 1저자 = 사용자)** — 사용자 10-27 *'wad는 보냈어'* (발송 시각 미상) · 빌드 기록 `⑧_해제_파일_발송_2026_10_27` · ⏭ 반송 → `--check` (등록부 sha 999aa2da…) → `--collect` · 은 V5 G5 는 DEM 회신 10 과 같이 (🔔).
- ▶ **cascade v7 재개 결정 (10-28 · 사용자 AskUserQuestion: 상한 592 · CEI 끝나면 자동)** — 33 / 40 에서 상한 461.4 게이트 정지 (08:09:20 · 설계대로) → 새 결정 `D-2026-10-28-cascade-v7-main-round-cap2` (active · 옛 상한 결정 superseded) · 러너가 대체 사슬을 따라 상한을 읽는다 · kgy 대기 tmux cv7main 블록 전달 · 런로그 `▶_재개_결정_2026_10_28` · ⏭ 붙여넣기 출력 회수.
- 👁 **cascade v7 (트랙 cascade · 1저자 = 사용자)** — kgy 10-27 09:31 · 31 / 40 · 누적 420.23 / 461.4 GPU-h · [32] P2_Al2S3_F s2 끝 ≈ 17:48 · 게이트 어림 ≈ 33 / 40 에서 멈춤 (≈ 10-28 아침) · 🔔 상한 재비준 (40 런 다 = ≈ 545–560 · 상한은 러너 시작 때만 읽으므로 올리면 선 뒤 새 worktree 에서 `--main --resume`) · 런로그 `관측_2026_10_27_0931` · ⚠ 대피 세션 기록의 'kgy 도는 잡 없음' 은 틀렸다 (10-20 재개 · 출력 회수가 빠졌었다).
- 👁 **gabia (사용자 10-27 *'gabia r2는 진즉에 끝났어'*)** — 탄성 modelc_2x 9 / 12 끝 · 13_m 진행 (새 출력 BFGS 11 · 09:31) · 12_p · 12_m 대기 (D-2026-10-14-elastic-60bfgs-gate-continue = 수렴까지 · 12 점 다 되면 fit). ⏭ 읽기 블록 → r2 닫는 숫자 (li3nd 런로그 `✅_r2_닫음_<날짜>`) · 13_m 이어받기 세 줄 · r2 드라이버 tmux · ⚠ 사용자 watch 가 `wt_li2sk_1023/tools/elastic/watch_elastic.sh` 를 쓴다 — 그 worktree 를 정리하기 전에 watch 를 `wt_r2el_1026` 쪽으로 옮긴다.
- 📖 **NdO-LPSCl1.6 원고 같이 읽기 (트랙 CEI · 1저자 = 실험 쪽 · 사용자는 공저자 · 문장은 1저자 의도대로)** — 사용자 10-27 *'너무 비판적으로는 읽지말고 1저자가 쓰려고 하는 의도대로'* · 원고 docx + 그림 PDF 업로드 (저장소 밖 · 86 문단) · 사용자가 글을 붙이면 번역 · 해석 → 끝에 4.5 DFT Methods. 인용 규율만 짚는다: Fig. 3g Li₂S 0.305 eV = BLOCKED (`HZ-sei-neb-retracted`) · Li₃Nd 0.229 eV = SI 단서 문장만 · Li₂S 와 순위 금지 (`HZ-li3nd-neb-si-conditional`) → ✅ 사용자 10-27: 이 원고의 장벽 비교 · Fig. 3g 는 원고 그대로 · 다시 짚지 않는다 (z26) · Fig. 3h Li₂O 5.24 · Li₂S 3.90 = 금지 문구 (정정본 4.90 · 3.39 · Li₃PO₄ 5.82 · `HZ-sei-gaps-pre-20260913-nonground-polymorph`) · Fig. 5e,f 는 빈칸 (반응 에너지 대 전압).

### ⏭-NOW-z24. 2026-10-26 밤 — 대피 세션 마감 · friendly 복귀 카드 (fast-forward · 충돌 0) (대피)
- 🚚 **복귀 카드** `kb/projects/handoff_2026_10_26_return_to_origin.md` (§0 = friendly 세션에 붙일 프롬프트) · 머지 요청 `kb/projects/merge_request_2026_10_26.md` ·
  friendly 끝 = `aaa275e20` (대피 인계 카드) 그대로 → evac 82 커밋 (원격 회수 9 · 이 카드 커밋 포함) 을 `--ff-only` 로 · 점검 (evac 끝 = FF 뒤 트리) = kb lint 0 · 결정 149 · 그래프 ✅ ·
  convention 0 · 바뀐 도구 selftest 13 PASS · 웹앱 635 passed · 실패 2 (대피 전부터 — 10-20 복귀 카드 ■2 와 같은 둘). 대피 브랜치는 지우지 않는다.
- ✅ Nd Q2 끝 (트랙 CEI · 결정은 '사용자' · 747ba5913 · 판독 `nd_q2_decomp_readout_2026_10_26.json` · 메시지 초안 `kb/projects/nd_q2_message_send_2026_10_26.md` · 송부는 사용자) ·
  Nd 설명 페이지 갱신 (fbabb8b2f · 새 Artifact 링크 = Q3 런로그 `✅_1저자_설명_페이지_갱신_2026_10_26` · 비공개 · Share 는 사용자 · Q1 카드가 proposed 라 '잠정' 표지).
- ✅ W_ad 파일럿 반송 처리 · 사용자 결정 D1–D3 (0289eb3eb · 496244e36) · 단계 1–4 해제 파일 (sha `d4f757b9…`) → 🔔 사용자가 업체에 보낸다 → 반송 대기 · 은 V5 G5 집계는 DEM 회신 10 과 같이.
- ✅ Li₃Nd 사용자 결정 셋 (트랙 SEI · 1저자 = 사용자 · 9927d8ef3 — 3×3×3 NEB 재실행 안 함 · 2×2×2 장벽은 SI 단서 문장만 = `HZ-li3nd-neb-si-conditional` · r2 지금 정지) →
  gabia tmux `r2el` (`/root/r2stop_el_1026.sh` · worktree `/data/work/wt_r2el_1026`) · 10-26 20:21 KST 실측 = r2 아직 돎 (pw.x 37,228 MiB · 다음 BFGS 줄 대기) · 탄성 13_m ⏸ · 12_p · 12_m 대기.
  ⏭ 사용자가 `/root/logs/r2stop_el_1026.log` · `/root/logs/el_modelc2x_1026.log` 를 붙이면 → li3nd 런로그 `✅_r2_닫음_<날짜>` · 탄성 이어 가기 세 줄 확인 →
  r2 드라이버 tmux `li3nd_r2_res_10231732` 가 끝난 뒤 `wt_li2sk_1023` 정리. ⛔ `wt_r2el_1026` 은 탄성이 끝날 때까지 둔다.
- 📖 NdO-LPSCl1.6 원고 (CEI · 사용자 논문 아님 · 문장은 안 고침) 같이 읽기 시작 — Introduction 1–2 문단 (우리 계산값 없음 · 메모: Fig. 5e,f 자리 빈칸 · Intro 의 '전자가 새는 계면상' 대
  우리 분류의 Li₃Nd 금속 → Fig. 3 에서 같이 본다) · 원고 파일은 저장소에 없다 (사용자 업로드 — 다시 받는다).
- 🔔 사용자 송부 · 확인 대기: W_ad 해제 파일 · 메일 · Nd Q1 · Q2 메시지 · 설명 페이지 공유 · li2s 편지 DA (발송 여부) · ✅ Q1 카드 비준 (11-03) · kgy 상태 (대피 세션이 아는 도는 잡 없음) ·
  litdb 10-14 카드 넷 비교표 누락 (웹앱 실패 하나). cascade 상한 재비준 🔔 그대로.

### ⏭-NOW-z23. 2026-10-26 — 주간 정리 10-19~10-25 · Nd Q2 kgy 6 잡 회수 대기
- ✅ **주간 정리 10-19 ~ 10-25** — `kb/reports/weekly_2026_10_25.md` (`/weekly` 최신 · 트랙마다 1저자 · §0 마감 둘 = li2s 대조 계 c2 · Nd S 빈자리 · W 값 · li2s 수송값 없음 · Nd Q1 은 카드 §5 문장만 (카드 proposed 표시)) ·
  그림 1 = Nd EOS 대 압력 어림 (`tools/figures/fig_weekly_2026_10_25.py` · 기록 셋만 읽음 · −0.098 / −0.1005 를 못 내면 안 그림 · selftest 4 · 가드 둘 깨기 빨강) · Origin CSV `db/properties/weekly_nd_eos_pressure_origin_2026_10_25.csv` ·
  `test_weekly.py` 6/6 · 결속 스캔 bound 0 · unbound 0 · kb lint 0 errors. ⚠ 10-05 ~ 10-18 두 주는 주간 정리가 없다 (문서에 적음).
- ⏭ **Nd Q2 (트랙 CEI · 1저자 = 실험 쪽 · 결정은 '사용자')** — kgy 6 잡 (10-24 11:38 기준 3 / 6 끝 · 정본 · Li₂S · Li₃PO₄) 끝 확인 → 회수 블록 (ndq2 끝난 뒤에만 · 가드 있음) → Pulay · G_V · 완료 →
  k 탐침 입력 (정본 k442 · 상 0.18 Å⁻¹ · 대칭 켬 = 새 run root) → collect (`--basis … --bulk_modulus_GPa 25 --bulk_modulus_range 21.7 32.5 --pair doped host`) → 판독 기록 → 1저자 메시지 초안 (송부는 사용자). · ⏩ 10-26 끝 (747ba5913 · ⏭-NOW-z24)
- 🔔 사용자 송부 대기 셋 (직전과 같음): li2s 편지 DA · Nd Q1 1저자 메시지 · (W_ad) 보낸 zip sha · 메일 MANIFEST sha 확인. cascade 상한 재비준 🔔 그대로.

### ⏭-NOW-z22. 2026-10-22 — 대피 세션 (claude/evac-2026-10-22) · 사용자 결정 셋 · W_ad CZ 고침 시작 (대피)
- 🚚 **대피 브랜치 = `claude/evac-2026-10-22`** (사용자 10-22 AskUserQuestion — 시스템 지정 `main` 은 3 월 빈 초기 커밋이라 덮지 않음) · friendly 끝 `aaa275e20` 에서 시작 · ⛔ 대피 중 friendly 에 쓰지 않는다 (원격 회수 블록도 이 브랜치로 push) · 복귀는 인계 카드 ■6 (friendly ← `--ff-only`). 시작 점검 10/10 카드 기대값과 같음 (결정 143 · W_ad 53 · 228 · 122 · 75 · 41 · li2s 68 · 9).
- ✅ **사용자 결정 셋 (*'권고대로하자'* · 인계 카드 §4 · 83b7183a)** — [W_ad] LOCPOT 면평균을 파일럿 `P2S_S_A_far` 에 **더한다** · [W_ad] 고친 묶음을 Codex 에 **한 번 더** (편지 DB · diff 만) — 둘 다 빌드 기록 `wad_round2_build_log_2026_10_17.json` `⑤-1_사용자_결정_2026_10_22` (카드 · 개정 4 · 결정은 안 바꿈) · [SEI] Li₃Nd r2 — 이번 실행 한도 (≈ BFGS 386 · ≈ 10-30) 안에 못 끝나면 **미수렴으로 닫는다** → 결정 `D-2026-10-22-li3nd-r2-close-at-run-limit` **active** (런로그 `li3nd_p333_control_runlog_2026_10_11.json` 단계.마감_규칙_2026_10_22).
- ✅ **W_ad CZ 고침 일곱 끝 (트랙 W_ad · 1저자 = 사용자)** — 해제조건 하나 = 커밋 하나: R1 01c1cc4bd · R2 90ba35b17 · R3 744edd949 · R4 c4725b51e · R5 0eaa4896a · R6 44b095ef9 · R7 (LOCPOT 면평균 · 묶음 v2 · 빌드 기록) 은 `W_ad round 2 CZ fix (7/7)` 커밋 · 시험 round2 121/121 (CZ 전 53) · V5 229 · interfaces 79 · s3 41 · se_sym_slab 122 · CZ 재현 사례마다 음성 시험을 먼저 쓰고 빨간 것을 본 뒤 고침 · 깨기 80 사본 (각자 자기 시험만 빨강) · **묶음 v2 = `db/inputs/wad_round2_vasp_v2_2026_10_22/` · MANIFEST `92e41141…94af66`** (레포 밖 재빌드 바이트 동일 · sha256sum -c OK) · 옛 폴더 (v1 · 31e47474…) 는 CZ NO-GO 그대로 · 카드에서 바꾼 곳 여섯 (regex 글자 · 커널 줄 꼴 · 영어 요약 '25 when nothing fails' 등) 은 빌드 기록 ⑤-2 에 이유와 함께.
  - ✅ **발송 전 자체 검토 (적대적 검토 에이전트 · 지적 8 = P0 2 · P1 1 · P2 5 · 전부 재현 + 우리가 하나 더)** → 고침 셋 `c11446827` (S1 환경 증거를 무결성 전에 · 모든 머리줄 · 사다리 밖 무결성 · 봉인 확정 모순 / S2 전역 감사를 --check · --a4_result 도 · V5 load_a4_result) · `a9cf825b0` (S3 끊긴 시도 시작 표지 · 장부 미상 보류 · `--killed` / S4 단조 시계 elapsed_s) · `a551036e3` (S5 grep -e · regex 형식 / S6 판정 줄·칸 나눔 = awk / S7 stdout.log · PP 기록 sha 결박 / S8 WAVECAR.info 형식 / S9 INCAR 빈 대입) · 시험 round2 156/156 (mawk · gawk) · V5 237 · 깨기 42 (전부 빨강) · **묶음 v2 같은 폴더 다시 빌드 `3d684e502` · MANIFEST `b9450f6f…`** (첫 v2 `92e41141…` 은 발송 안 함 · 바뀐 파일 넷 · 잡 입력 그대로) · 빌드 기록 `⑤-3_자체_검토_고침_2026_10_22`.
  - ⏭ 편지 DB **개정** ✅ `kb/reviews/codex_DB_prompt_wad_outsourcing_round2_v2_2026_10_22.md` (Codex · 고친 곳 diff 8d41e4e0..3d684e502 · §2b 자체 검토 표 · Q-DB-1–7 해제조건 · Q-DB-8 이탈 여덟 · Q-DB-9 LOCPOT · Q-DB-10 자체 검토 고침 · Q-DB-11 발송 승인 `b9450f6f…`) → 발송 (사용자) → 회신 **NO-GO** (원문 `kb/reviews/codex_DB_reply_wad_outsourcing_round2_v2_2026_10_22.md` · c475bf304 · P0 1 시도 열거 · P1 3 끊긴 시도 커널 부정 증거 · 봉인 완결성 순서 · 손으로 넣는 초 선행 0 = 8진수 · 카드 · 구조 · 잡 행렬 · 물리 설계는 그대로).
  - ✅ **DB 해제조건 넷 + P2 고침** — `ea3bc0093` (① 시도 열거 · ② 커널 부정 증거) · `4e8d0ceba` (③ 봉인 완결성) · `576a6d644` (④ 초 10진수 · 장부 항 검사) · `881580040` (P2 regex fullmatch · LOCPOT 머리 · run_id) · 시험 round2 **169/169** (gawk · mawk) · 깨기 사본 20 전부 빨강 → **묶음 v3** 새 폴더 `db/inputs/wad_round2_vasp_v3_2026_10_22/` (MANIFEST **`bf7b2ac9…`** · `3e70329cb` · v2 폴더는 DB 검토본이라 그대로) · **배포본 확인** (해제조건 끝줄) = v3 사본 위 selftest 167/169 (빨강 둘 = 합성 봉인 대조 시험 · 예상) · DB 음성 사례 전부 초록 · 빌드 기록 `⑤-4_DB_고침_2026_10_22`.
  - ✅ **사용자 결정 (10-22 AskUserQuestion *'DC 확인 뒤 업체 (권고)'*)** → 편지 DC 초안 `kb/reviews/codex_DC_prompt_wad_outsourcing_round2_v3_2026_10_22.md` (d3f41b333 · 기준 3e70329cb · Q-DC-1–7 · 배포본 확인 · 러너 v2/v3 전후 대조 표 · 범위 밖 폴더 (`run/<잡>_r3` 류) 를 질문 Q-DC-6 으로 · 부록 A · B = 확인 스크립트 원문) → 발송 (사용자) → 회신 **NO-GO** (원문 `codex_DC_reply_wad_outsourcing_round2_v3_2026_10_22.md` · 4c1ae1e00 · P1 2 — 시도 폴더 읽기 실패를 '시도 없음' 으로 (새 회귀) · 러너 장부 elapsed_s 숫자 접두부 (잔존) · Q-DC-2 · 3 · 5 GO · ④ 미등록 흔적은 '감사되지 않음' 으로).
  - ✅ **DC 고침** `d538279df` (읽기 실패 ≠ 없음 — 시도 열거 · 증거 파일 · run_aborted · 반송 폴더 / 러너 전체 값 — 장부 elapsed_s · judge rc · wsha 64 자 / 미등록 실행 흔적 = UNREGISTERED_ATTEMPT 보류) · 시험 182/182 (gawk · mawk · 고치기 전 판 169/182) · 깨기 21 + 다시 3 (안 잡힌 F02 → 시험 더함 · F15 → bash rc 검사 뺌) → **묶음 v4** `db/inputs/wad_round2_vasp_v4_2026_10_22/` (MANIFEST **`39522906…`** · `1e4d113d2` · v3 폴더 그대로) · 배포본 확인 = 부록 A 종료 0 (빨강 정확히 예상 둘) · 부록 B 러너 v3 대 v4 표 · 빌드 기록 `⑤-5_DC_고침_2026_10_22`.
  - ✅ 편지 DD (`kb/reviews/codex_DD_prompt_wad_outsourcing_round2_v4_2026_10_22.md`) → 발송 (사용자) → 회신 **NO-GO** (원문 `codex_DD_reply_…` · 31603c13c · P1 2 — 봉인 필터가 run_aborted 루트 감사 불가를 버림 · 뺀 bash rc 검사는 awk -v 이스케이프 때문에 동등하지 않음 · P2 2 · Q-DD-2 · 3 GO).
  - ✅ **DD 고침** `c4d0f0d39` (봉인 필터 루트 기록 · judge 값 ENVIRON — rc · nelm · ediff · ENCUT 숫자 꼴 enc_eq · a_eligible · P2 문구) · 시험 186/186 (gawk · mawk · 고치기 전 판 180/186) · 깨기 7 전부 빨강 → **묶음 v5** `db/inputs/wad_round2_vasp_v5_2026_10_22/` (MANIFEST **`714324cc…`** · `9ddfbe448` · v4 폴더 그대로) · 배포본 확인 = 부록 A 종료 0 · 부록 B 러너 v4 대 v5 (\060 · \061 · INCAR 이스케이프만 바뀜) · 빌드 기록 `⑤-6_DD_고침_2026_10_22`.
  - ✅ 편지 DE → 회신 **GO · 발송 동의** (원문 `codex_DE_reply_wad_outsourcing_round2_v5_2026_10_22.md` · P0/P1 없음 · 비차단 P2 1 = selftest 시험 이름의 -0 설명 — 발송 뒤 검사기 고칠 때 같이) · **업체 zip** `wad_round2_vasp_2026_10_22_v5_9ddfbe448.zip` (sha256 `dc4047e3…` · 172 파일 · 저장소와 바이트 동일) · 발송 기록 `db/properties/wad_round2_vasp_handoff_v5_2026_10_22.json` (보낼 때 체크리스트 ①–⑤) · 빌드 기록 `⑤-7_DE_GO_2026_10_22`.
  - ✅ **업체 발송** (사용자 10-23 *'외주 보냈엉'* · handoff `발송_2026_10_23`) — ⏳ 사용자 확인 둘: 보낸 zip sha 가 `dc4047e3…` 인지 · 메일 본문에 MANIFEST sha `714324cc…` 를 적었는지.
  - ⏭ **파일럿 반송 대기** (단계 P · 5 잡) → 반송 오면 handoff '보낼_때' ⑤: `sha256sum -c` → `--check` → 파일럿 원문으로 재시작 · 커널 읽기 문구 확정 → `--seal_registry` → 해제 파일 (상한 = 파일럿 실측 · 1저자 확인) · 그때 Codex DE P2 (selftest 시험 이름 -0) 같이.
- ✅ **Nd S 빈자리 마감 비준 (트랙 CEI · 1저자 = 실험 쪽 · 결정은 '사용자')** — 사용자 10-22 AskUserQuestion *'비준 (권고)'* → `D-2026-10-20-nd-s-vacancy-closed` **active** (digest 8e4dcb9e…) · 마감 기록 `db/properties/nd_s_vacancy_closed_2026_10_20.json` status = closed · 허용 문장은 하나 (구분 안 됨 · n 2 대 2 · 넷 다 부분 점유) · 새 계산 0. ⏭ 실험 쪽 1저자에게 보낼지 · 보낸다면 허용 문장 그대로만 = 사용자 (기록 `6_송부`).
- ⏩ **10-23 13:14 kgy 원격 (사용자 붙여넣기)** — **Nd EOS 12 / 12 수렴** (트랙 CEI · 1저자 = 실험 쪽 · 결정은 '사용자' · 11:22:23 끝 · 실패 0 · 총 9336 분 · 기록 `ndo_site_dft_runlog_2026_10_15.json` `✅_EOS_12점_끝_2026_10_23` · 값은 --fit 으로만) → ⏭ 회수 블록 (대피 브랜치 · `db/raw/ndo_site_eos_2026_10_16/` · 26 파일) → `make_eos_inputs.py --fit` → `--v0` → V₀ relax 둘 (kgy · li2s 사슬 뒤). **li2s QE 사슬 시작** (트랙 li2s · 외부 1저자 · sp 10/10 · pulay 1/2 · kpt 대기 · GPU 23.6 / 24.6 GB · 기록 `lpscl_glass_model_check_runlog_2026_10_19.json` `관측_2026_10_23_1314`) → ⏭ '■ 끝' 붙여넣기 → 회수 → `--sp`. cascade v7 은 cv7main 이 10-20 19:37 부터 돌고 있다 (P1_Al2O3_C__T1000__s2 · 6.01 h · 130.5 / 405 ps) — 자세한 감시 (`~/bin/cv7_watch.py`) 출력 대기 (예산 줄). · ⏩ **Nd EOS 회수 ✅ 721556a06** (26 파일 · 해시 ✓ · 입력 바이트 ✓) → `--fit` = **V0_relax** (끝점 연장 없음 · 바닥 표시 0 · `ndo_site_eos_fit_2026_10_23.json`) — ⚠ 결과 뒤 진단: MLi_04 계단 = Nd 에서 먼 Li51 하나 0.88 Å 자리 바꿈 (원자 평균 0.08 Å 라 0.3 Å 문턱에 안 걸림 · 규칙 그대로 · 다음 카드에 원자별 최대 문턱 제안) · V₀ 입력 둘 `db/inputs/ndo_site_eos_v0_2026_10_23/` (MLi_04 시작 x 1.00 · MP_07 x 1.04) → ⏭ kgy 발사 블록 (li2s 사슬 잠금 대기 · tmux ndsite_v0) · ⏩ **Nd Q1 EOS 판독 ✅** (V₀ 회수 1fdf43b9b · site_dg.py 결과 전 명령 그대로) **ΔG_site +0.49 eV/Nd** (≥ +0.10 → 카드 §5 문장 · 하한 쪽 · G2 같은 부호 · G7 안 함 · E₀ 대조 < 5 meV) — Rietveld 4b 와 반대 방향이지만 조건이 달라 '실험이 틀렸다' 아님 · 기록 `ndo_site_dft_runlog_2026_10_15.json` `✅_Q1_EOS_판독_2026_10_23` → ⏭ 실험 쪽 1저자 통지 (사용자) · ⏩ Nd V₀ 15:39:53 시작 (li2s 사슬 끝과 같은 시각) · **li2s k222 = kgy GPU OOM** (SCF 수렴 뒤 addusforce · QE 어림 29.4 GB > 24 GB · cascade 탓 아님) → 사용자 *'필요하면 gabia에서 잠깐 저거 stop하고 해도 되고'* → 러너 `run_nd_elf_nc_gabia.sh` JOB=dirs · R2_NSTEP=remaining (selftest 55 · 깨기 6/6) · 입력 `gabia_k222_2026_10_23/` · 카드 개정 10 (Γ 기계 대조 0.01 GPa · 판독은 k 뒤 한 번) · 결정 `D-2026-10-23-gabia-li2s-k222-pause-li3nd` active · li2s 회수 ✅ de26e3be1 (42 파일 · 해시 ✓) → ⏭ gabia 블록 · ⏩ gabia li2sk 16:24–17:32 (r2 BFGS 64 에서 59 분 정지 → nstep 136 재개) · 회수 8a0abefe8 · Γ 기계 대조 ΔP 0.00000 GPa · **`--sp` 판독 = A p1 · B p1** (중앙 ε₁ 둘 다 +0.9 % · 띠 ±0.2 % · Pulay · k 대조 문턱 아래 · p0 재개 없음 · 기록 `lpscl_glass_model_check_sp_readout_2026_10_23.json`) → ✅ 편지 DA §6 모델 검증 · Q-DA-4–6 (발송판 `kb/projects/li2s_glass_bmeas_650k_letter_DA_send_2026_10_19.md`) → ⏭ 발송은 사용자 (외부 1저자) · 회신 오면 원문 보존 → B 650 K 카드 · 모델 검증 카드 마감 → 트랙 마감 문서 · 새 트랙 (UMA+D3 밀도 → 측정 온도 창 파일럿 → 본 런 · 어림 ≈ 300–500 GPU-h · 1–1.5 달) 은 이야기만 했다 — 사용자 *'그냥 … 편지나 보내면 됨'* → *'저기에서 내용 수정해서 줘봐'* ⇒ 편지 Q-DA-7 로 1저자에게 묻는다 (절대값 정책 언급 없이)
- ⏩ **Nd Q2 닫힌계 분해 구동력 (트랙 CEI · 1저자 = 실험 쪽 · 결정은 '사용자')** — 사용자 10-23 *'1번하자'* → 결과 전 카드 `db/properties/nd_q2_decomp_estimand_2026_10_23.json` · 결정 `D-2026-10-23-nd-q2-decomp-card` **active** (사용자 10-23 AskUserQuestion 비준 · 상 = vc-relax · 자리 = kgy · EOS 조건부 규칙 CLAUDE.md 에) · X = 9 월 vc-relax 도핑 셀 그대로 (구조 결정 10-19) + modelc_V0_k663 host · 기저 = MP hull 합집합 (QE 전 봉인) · 설정 = 9 월 탐침 (PAW psl 70/560) · **EOS 대신 압력 어림 −P²V/2B** (사용자 *'eos까지 갈 필요가 없는거넹'* · Q1 뒤돌아보기 −0.098 대 EOS −0.100 eV/Nd) · ✅ G0 골격 (구조 결정 재개 ①) 통과 — `per_site_bond_analysis.py --framework` (09-18 재현 11/11 · 깨기 5/5) · `convex_hull_ehull.py` 분해 엔트리 id · DB 판 기록 (selftest 10 · 깨기 2/2). ⏭ ① gabia CPU 블록 (검사용 · 사용자 실행 대기) (MP hull · 9 월 탐침 힘·응력 · PAW sha256) → ② G5 · 기저 봉인 → ③ `dft_decomp_check.py` 확장 (결과 전) → ④ 입력 · 블록.

### ⏭-NOW-z21. 2026-10-22 — W_ad 외주 2차 ⑤ 묶음 → Codex CZ NO-GO · Li₃Nd r2 추세 · 대피 (서브 대시보드)
- 🚪 **대피 (사용자 10-22 *'이거 한다음에 또 토큰 다 써서 서브 대시보드로 가야되니까 … 머지할때 충돌 안나게끔'*)** — 인계 카드 `kb/projects/handoff_2026_10_22_evacuation.md` §0 프롬프트를 서브 대시보드 세션에 붙인다 · **이 카드 커밋이 friendly 의 마지막 커밋** (복귀 = `--ff-only` · 경우 A) · 원격 회수 블록도 대피 브랜치로 push · 시작 점검 기대값 (10-22 실측): lint 0 · 결정 143 · 판정 8 · 규약 0 위반 · 웹 2 failed (기존 둘) · 635 passed · selftest W_ad 다섯 (53 · 228 · 122 · 75 · 41) · li2s 둘 (68 · 9).
- ⛔ **W_ad 외주 2차 (트랙 W_ad · 1저자 = 사용자)** — ⑤ 묶음 v1 `db/inputs/wad_round2_vasp_2026_10_22/` (24 잡 · MANIFEST 31e47474… · 8d41e4e0) → Codex CZ **NO-GO** (회신 원문 `kb/reviews/codex_CZ_reply_wad_outsourcing_round2_bundle_2026_10_17.md` · c443d793): 설계 · 구조 봉인 · 집계 산식 · G1p ③ 기준 고침은 GO · 반송 검사 경로 P0 다섯 (판정 순서가 확정 모순을 rc 뒤에 봄 · ⓐ→ⓑ WAVECAR 결박 · 최종 결과만 환경 감사 · optB88 GGA·커널 판독 · 인프라 중단 미상 비용 0 초) + P1 · 해제조건 일곱 (새 계산 없음). ⏭ 대피 세션이 인계 카드 §2 설계대로 고침 (해제조건 하나 = 커밋 하나 · 재현 사례마다 음성 시험 · 깨기) → 묶음 v2 새 폴더 → 🔔 사용자: LOCPOT 면평균 추가 여부 (권고 더함) · 편지 DB 여부 (권고 봄) · 발송.
- 👁 **Li₃Nd r2 (트랙 SEI · 1저자 = 사용자)** — 사용자 *'이거 왜 안끝나지 오히려 F는 올라가긴 하는데'* → 추세 블록 (gabia 10-22 09:15): BFGS 0→223 전 이력 거부 0 · 리셋 0 · 스텝당 하강 −5.2 → −1.8 → −0.45 → −0.30 mRy · 최근 25 스텝 max|F| 성분 = 문턱 (1e-3 Ry/bohr · QE 기본) 의 1.4–3.3 배 · 218 부터 Total force 상승 = 더 가파른 비탈 (같은 때 하강도 커짐) · degauss 0.02 · 이번 실행 한도 ≈ BFGS 386 (≈ 10-30) · 권고 그대로 둠 · 한도에서 안 끝나면 '미수렴' (422c8c9b · 런로그 `단계.r2_관측_2026_10_22_0915`).

### ⏭-NOW-z20. 2026-10-21 — B₂O₃ Methods 본문판 · SI 판 1저자 송부 · BVSE 'softBV' 정정
- ✅ **B₂O₃ 원고 Methods (트랙 B₂O₃ 원고 · 1저자 = 다른 사람 · 계산 쪽 결정은 '사용자')** — 문장별 같이 읽기 끝 → 본문 압축판 (2.5 절 · 약 450 단어 · 참고문헌 18) + SI 전체판 (Computational Details · 식 S1–S4 · 참고문헌 20) (feabcac9) → **사용자가 10-21 1저자에게 보냄** (사용자 *'오케이 1저자한테 보냈어'*). 파일 `kb/papers/b2o3_bo_lpsc16_methods_main_2026_10_21.docx` · `…_SI_2026_10_21.docx` · 기록 `kb/papers/b2o3_bo_lpsc16_methods_2026_10_20.md` 8–8n · Docs 문서 (본문 압축판 절 + SI 전체판).
  - 읽으면서 고친 우리 쪽 오기: BVSE 'softBV' 이름표 (CLAUDE.md · `kb/concepts/bvse.md` · ebd59696) · LPSC₁.₆ ELF 는 다른 SCF (SG15 ONCV 80/320 Ry) 라고 SI 에 밝힘 · DOS 7×7×1 · MSD 식 (S1) 은 실행 코드 그대로 (시간 원점 하나).
  - ⏭ 1저자 회신 대기. **1저자에게 아직 안 간 것 = 원고 쪽 메모** (원고 MD 단락의 σ = 단일 시드 273 K 판 · 'room-temperature' ↔ 273 K · BO MD 값 = HZ-b2o3-md-ea BLOCKED · BO Eₐ 끝자리 출처 없음 · BVSE 두 값이 그림용 상자 값 (원래 셀이면 LPSC₁.₆ ↔ O-LPSC₁.₆ 순서 뒤집힘) · ELF Table S2 가 NC 와 USPP 를 섞음 · 'Hamiltonian' · '60 ps' · 'XX.XX' 빈칸 둘 · Schlipf–Gygi 권·쪽) — 보낼지 = 사용자 (위치 = md 8h–8l · '원고 숫자의 출처' 표). ✅ **결정 (사용자 10-21 *'이거는 굳이야'*): 안 보낸다** — 메모는 기록으로만 남는다.
  - ✅ (가) LPSC₁.₆ ELF 를 USPP 60/480 으로 다시 계산 — **안 한다** (사용자 10-21 *'이거는 굳이야'* · SI 의 '별도 SCF' 문장 그대로). 남은 열린 선택 (사용자): BVSE R₀ (Li–S · Li–Cl) 출처 없음 → Brese–O'Keeffe 값 민감도 (CPU 수 분 · 모든 BVSE 숫자에 걸림 · 트랙 우리 DFT 기준선).
- 원격: 그 밖은 ⏭-NOW-z19 (10-20) 기록 그대로. 👁 **kgy Nd 자리 EOS 10-21 17:54 (사용자 붙여넣기)** — 수렴 8 / 12 (MLi_04 여섯 · MP_07 x0.98 · x1.00 · x1.00 616 분) · MP_07 x1.02 진행 · 오류 0 · MP_07 점마다 ≈ 10 h → 남은 넷 끝 ≈ 10-23 오전 (어림) → `--fit` · V₀ relax · ΔG (기록 `ndo_site_dft_runlog_2026_10_15.json` `관측_2026_10_21_1754` · 에너지는 판독 도구로만).
- ✅ (10-30 위임으로 닫음 — 편지는 발송 안 함 · 트랙 마감 `lpscl_smallcell_glass_track_closed_2026_10_30.json` · ⏭-NOW-z28 첫 줄) ~~⏳~~ **li2s 편지 DA (트랙 li2s · 외부 1저자) 진행 확인 (사용자 10-21 *'이거 진행 상황'*)** — 본문 (B 650 K 판독 · Q-DA-1~3) 은 10-19 초안 (1484f6ed · 발송판 `kb/projects/li2s_glass_bmeas_650k_letter_DA_send_2026_10_19.md`) · 모델 검증 절 (Q-DA-4) 은 QE 결과 뒤. 모델 검증 = BVSE ✅ · UMA 경로 70 ✅ · QE ⏩ **10-21 축소 13 잡** (x = 1.00 PBE 단일점 10 + Pulay 64/640 2 + k 2×2×2 1 · ≈ 3 GPU-h · 카드 `9_개정_2026_10_21_단일점_축소` · 사용자 *'EOS 70점 … 말이 된다 생각해?'* → *'그럼 해도 될듯'*) — kgy tmux `li2s_qe_sp` 가 Nd EOS 잠금 (/tmp/ndsite_eos.lock) 이 풀리면 바로 시작 (✅ 10-21 21:00:01 발사 · 잠금 대기 확인 · worktree ~/wt_mcsp_1021 · RUN ~/work/runs/li2s_model_check_sp_2026_10_21) (사용자 *'이거 다음에 바로 되게 tmux로 묶어놓자'* · 러너 `db/inputs/lpscl_glass_model_check_2026_10_19/run_qe_sp_kgy.sh`) · ⚠ A_s2 는 UMA 자기일관 −0.60 % > 0.5 % (카드 규칙) 로 판독에서 빠진다 (A 4 구조 · QE 결과 아님) · 판독 = `glass_model_check.py --sp`. Nd EOS 12 점 끝이 ≈ 10-23 오전으로 당겨져 발송도 ≈ 10-24~25 로 당겨질 수 있다 (어림) — 순서는 사용자 10-21 결정 — Nd EOS 뒤 li2s QE 먼저 (≈ 3 h) → 그 뒤 Nd `--fit` · V₀ 이완. 1.88 ✅ **10-21 원문 확인** (사용자 PDF · sha256 cc61f8c0…) — Sakuda 외, *Sci. Rep.*, 3, 2261 (2013) p.2 *'the density of the glass was 1.88 g cm⁻³'* = 75Li₂S·25P₂S₅ 를 약 200 ℃ 로 열간프레스한 **투명 유리 펠릿** (상대밀도 분모) · p.5 Methods: bulk 유리를 못 만들어 펠릿으로 대신 · '결정 밀도로 추정한 값과 거의 같다' (결정상·값 없음 → β/γ 질문에 답 없음) · 측정법 미기재 ⇒ '결정 Li₃PS₄' 오기 확정 · 이탈 숫자 불변 · 편지 DA 문단을 확인 문장으로 바꿈 (두 벌) · runlog `lpscl_glass_control_li3ps4_runlog_2026_10_05.json` `✅_밀도_기준_1.88_원문_확인_2026_10_21` · litdb digest §13 (digest 오기 정정 · 원문 오식 '18 Pa' · 'McSram') · comparison §I 행 · 모델 검증 카드 '나머지' 문장 + `glass_model_check.py` 출력 (selftest 48/48).

### ⏭-NOW-z19. 2026-10-20 — 본 세션 복귀 · Nd S 빈자리 v2 판독 (CEI) · 사용자 확인 대기
- ✅ **본 세션 복귀 (트랙 공통)** — 서브 세션 135 커밋을 빨리감기로 들임 (e19e7ebf4 → 34142a3d9 · 복귀 카드 `kb/projects/handoff_2026_10_20_return_to_origin.md` 경우 A · 충돌 없음) · ■2 점검이 기대값 그대로: kb lint 0 · 결정 142 · 판정 8 · 그래프 무결성 ✅ · 규약 0 위반 · 웹 시험 2 failed (기존 둘) · 635 passed · 2 skipped · selftest 일곱 전부 통과 (Nd 떼어내기 30 · gabia 러너 42 · 유리 검증 48 · 담금질 113 · EOS 입력 27 · 계면 빌더 75 · 2차 VASP 묶음 53).
- ✅ **Nd S 빈자리 v2 (트랙 CEI · 1저자 = 실험 쪽 · 결정은 '사용자')** — gabia ndsvac 12:34:15 '■ 끝 · 끝 코드 0' (SCF 넷 22 · 16 · 20 · 16 반복 · 카드 §4 발동 없음) → r2 재개 tmux `li3nd_r2_res_10201234` (15:21 BFGS 188 · |F| 0.0112) → 회수 블록 ④ `ec303b1ae` (SHA ✓) → 판독 = **구분 안 됨** (ΔE 옆 − 먼 −0.11 eV · 값 겹침 · 문턱 0.3 미만) + **넷 다 부분 점유 (금속성)** 단서 · 런로그 `nd_anion_removal_runlog_2026_10_19.json` 세 항목 · 마감 기록 `db/properties/nd_s_vacancy_closed_2026_10_20.json` + 결정 `D-2026-10-20-nd-s-vacancy-closed` **proposed**. ⏭ 사용자 비준 · 실험 쪽 1저자에게 보낼지 (허용 문장 하나 그대로만). → ✅ **비준 10-22** (⏭-NOW-z22 · 송부는 사용자).
- ✅ **Nd 1저자 설명 페이지 (트랙 CEI · 1저자 = 실험 쪽 · 결정은 '사용자')** — 사용자 *'처음보는 사람도 이해가 되게 html … pauling, 전기음성도로 서술'* → `db/properties/cei_figs/cei_nd_electronegativity.html` (생성기 `tools/figures/build_nd_electronegativity_page.py` · selftest 23 · 음성 8 · 깨기 4/4 · Origin CSV 6 · 비공개 Artifact 링크는 Q3 runlog `✅_1저자_설명_페이지_2026_10_20`) · 틀 = 1저자 카톡 Pauling 값 → Δχ → '방향은 Nd 가 대신하는 원자가 정한다' (Nd@P 면 S 전자 더 · Nd@Li 면 조금 덜) · 이번 DFT (Nd@Li) 는 기대와 같은 방향 · Q1 · Q2 · S 빈자리는 안 실음. ⏭ 보낼지 · Nd@P Bader 할지 = 사용자.
- ⏭ **B₂O₃ 원고 (BO-LPSC1.6 · paper #2) 같이 읽기 (트랙 = **원고 1저자는 사용자가 아니다** — 사용자 10-20 *'어차피 내 논문은 아니여서 수정은 안할거야 · 그래도 이렇게 보는거 나쁘지 않은듯'* ⇒ 원고 문장은 고치지 않고 같이 읽기만 · 우리 계산과 걸리는 점만 모은다)** — 사용자가 Manuscript v1 · method 형식 docx 두 개를 줌 (업로드 · 저장소 밖) · 2 번 문단 (합성 · XRD · Raman) 번역 · 대조 끝: 격자 수축은 실험 사실이지만 원인 설명 (작은 B³⁺ · O²⁻) 은 우리 DFT 와 안 맞음 (x 0.2 셀 화학식 단위당 부피 +0.14 % = 사실상 그대로 · O 만 LPSOCl −0.98 % · `eos.json` · `b2o3_eos_dft_result.json` · `lpsocl_eos_dft_result.json` · HZ-eos-v0-extensive 대로 f.u. 당만) · x 0.05 의 P₂S₅ 는 우리 예측에 없음 (UMA hull 16.7 → 37.5 · +20.8 meV/atom · 생성물에 P₂S₅ 없음 · LiCl 은 도핑 전에도) → '고용 한계' 문구 · 피크 재대조 권고 · Raman 은 간접 일치. ⚠ 같이 읽을 때 먼저: 8 번 문단 MD (Ea · σ) = **HZ-b2o3-md-ea BLOCKED** · 12 번 'Murnaghan' → 우리 기록은 BM3 · B 는 우리 DFT 에서 삼각 BS₃ (6 번 NMR '[tetrahedral / trigonal]' 자리와 대조). ✅ **method 단락 초안 10-20** (`kb/papers/b2o3_bo_lpsc16_methods_2026_10_20.md` · 사용자 *'맞고 틀린거 여부 따지지말고 한 부분 관련해서 method 작성'* → 기록대로만 · 2.5 형식) → 같은 날 **compact 판** (사용자가 BML 작성 가이드 docx + 교수님 어록 13 항을 주며 *'compact 하게 · docs 로'*): 891 단어 · 시제 규칙 · 변수 italic · 외삽 온도 273 K (기록) · 참고문헌 15 개 BML 양식 (검색 목록 대조 · crossref 는 프록시 403) · 문장별 설명 표 28 행 · Docs https://claude.ai/artifact/T1VW5kXxfbi1ToVH7GxyuM (저장소 사본 = 위 kb 파일) · **Word 파일** 본문판 `kb/papers/b2o3_bo_lpsc16_methods_main_2026_10_21.docx` · SI 판 `kb/papers/b2o3_bo_lpsc16_methods_SI_2026_10_21.docx` (사용자 method 템플릿 서식 · 10-21 둘로 나눔 · 옛 `…_2026_10_20.docx` 는 SI 판으로 이름 바꿈) → 10-21 참고문헌을 원고 양식 (번호.탭 저자, *저널* 연도, *권*, 쪽 · 본문 위첨자 [n]) 으로 · QE 2017 · 2020 (GPU) 추가 + SSSP 원 라이브러리 GBRV · PSlibrary 인용 = 18 개 (사용자 *"권고대로 해"* · *"권고대로 해줘"*). ✅ B·O pseudo 확인 (10-21 사용자 · 백업 A `b2o3_nscf_dos.in`: Li·B·S·Cl GBRV USPP · P psl 1.0.0 USPP · O psl 0.1 PAW) · ✅ UMA 저자 순서 · ✅ GBRV · PSlibrary 원 논문 인용 (10-21) · ✅ Monkhorst–Pack 원 논문 인용 = **19 개** (10-21 3 번 문장 · 사용자 *'권고대로 해줘'*) · ⚠ **smearing 정정 (10-21)**: 초안의 *'0.01 Ry'* 는 생성기 `b2o3_dft_eos.py` 값이었고 BO 실행 입력 (백업 A `eos_v*.in` · `relax_v0.in`) 은 **0.02** (전자구조 SCF 만 0.01 · k 3×3×1 · DOS/gap nscf 7×7×1) → 본문 *0.01–0.02 Ry* · ✅ **계별 k 격자 (10-21 백업 실행 입력 · 사용자 PowerShell·WSL)**: LPSC1.6 6×6×3 (백업 B `lpscl16_verify_20260520/modelC_v2_eos_v096–v106.in` · `modelC_v3/V0_relax.in`) · O-LPSC1.6 2×2×1 (백업 A `lpsocl_eos/v094–v106/relax.in` · V₀ = gabia `/data/work/runs/lpsocl_dft/01_relax_v0.in` 러너 기록) · BO-LPSC1.6 3×3×1 · degauss 셋 다 0.01 (BO 구조 이완만 0.02) → 본문 3 번 문장에 넣음 · kgy·gabia 사본 없음. 남은 것: 원고 번호 합치기 · LPSC1.6·O-LPSC1.6 `smearing=` 종류 (MV 인지 · 첫 블록이 못 봄) · ⚠ **ELF 예외** — O-LPSC1.6 ELF 러너 머리말 *NC ONCV · 80/320 · fixed · k444* (`tools/electronic/run_lpsocl_elf_gabia.sh`) → ELF 문장에서 따로 적는다 · 짚을 것: 같은 62 원자 셀인데 LPSC1.6 (6×6×3) 과 O-LPSC1.6 (2×2×1) 의 k 밀도가 크게 다르다 (원고의 격자 부피 비교와 걸림 · 판단 없이 위치만). ✅ MV 다섯 입력 모두 확인 (10-21) · ✅ **4 번 문장 고침**: BO EOS 6 점 · V₀ 모두 `forc_conv_thr` 1e-3 (본문 10⁻⁴ 는 생성기 값이었다 · 내 실수) → 사용자 제안대로 다수 값을 본문에: *'below 10⁻³ Ry bohr⁻¹ (10⁻⁴ Ry bohr⁻¹ for LPSC₁.₆)'* · SCF *'10⁻⁸ Ry or tighter'* · ✅ `.out` 확인: 쓰인 이완 전부 `bfgs converged` (LPSC1.6 12 · O-LPSC1.6 8 · BO 6 · 한도 걸림 0 · BO v1.06 은 힘 0 회 = 빠진 점) · ✅ 이름을 원고대로 아래첨자 (LPSC₁.₆ · Word 서식 / Docs 유니코드) · *Li⁺ accessible* · *Fermi energy* (사용자 *'본문에 맞춰'*) · 🔎 계별 설정이 다른 이유 기록: LPSC1.6 만 있음 (k×L ≥ 40 · 1 번 논문) · O-LPSC1.6 2×2×1 · BO 3×3×1/0.02/1e-3 은 **기록 없음** (BO 생성기는 'modelC 와 같은 프로토콜 · MV 0.01 · 자동 k 4×4×1' 이라 적었는데 실행은 다름) · k×L 42/14/21 Å · 세 계 자체의 k 수렴 계산은 없음 (가까운 기록: 6 월 comp1 k 사고 뒤 k×L ≥ 40 규칙 · Nd 120 원자 셀 k441↔k661 0.013 meV/atom) → ✅ 사용자 10-21 *'없으면 그냥 이렇게 표시'* — 새 계산 없이 3 번 문장 그대로 · ⚠ ELF 설정이 계마다 다름 (LPSC1.6 ONCV 80/320 mv 6×6×3 · O-LPSC1.6 ONCV 80/320 fixed 4×4×4 · BO = USPP SCF 로 보임 — 원고가 LPSC1.6 대 BO ELF 비교) · 사용자 질문 *'뒤에 정의되는데 미리 써도 되나'* → 원고는 3 절에서 이름을 정의 (2.5 보다 뒤) · 1 번 문단 일반화 + 계별 숫자를 3 번 문단으로 옮기는 안 권고 (결정 대기). 원고 숫자 출처 표 (판단 없이 위치만): MD '60 ps' ↔ 생산 200 ps · σ 8.7/6.5 = **273 K 단일 시드 판** (Ea 0.197/0.198 은 3-시드 판) · BVSE 4.37·3.40 = **표시용 상자** ↔ 6.74 = 원래 셀 (원래 셀로는 3.32/4.74/6.73) · 'Murnaghan' ↔ BM3. ⏭ Methods 문장별 읽기: 1·2 번 문단 끝 (10-21 · 7 번 콜론 자리에서 나눔 · 2 번 문단은 사용자 요청으로 세 모델 같은 꼴로 통일 · BO 문장에 'O site confirmed by DFT') · 3 번 문단 (EOS) 확인 끝 (LPSC₁.₆ EOS 배치 = V₀ 배치 확인 · 저장소 `modelC_DFT_EOS_V0.cif` 는 S↔Cl 한 쌍 다른 옛 판 → STRUCTURES_NOTE 고침) · 4 번 문단 첫 두 문장 겹침 정리 (UMA 모델 이름 → 2 번 문단 · MD 문장 [10] 뺌 · 'The V₀ cells (62, 62, 128 atoms …)' 괄호 빼고 한 문장으로 · friction 0.02 ASE ≈ 2 ps⁻¹ 확인) · 4 번 문단 시드 문장 'at least three' 로 통일 (10-21 사용자 *'통일이 안되어 보여서'* · 3/4/3 시드 기록 확인) · D 문장 정리 + MSD 를 번호 붙인 식 (1) 로 (식 번호 하나씩 밀림 · 시간 원점 = 생산 시작 하나라 앞 50 ps 만 맞춤에 쓰임 — 1저자 메모 · 10-21) · Eₐ · σ 문장 권고 적용 (두 문장 · run-averaged · D₀/k_B/T 정의 · md 8h–8i · 가중 · ± 차이 · 원고 σ 옛 판 · BO BLOCKED · BO 0.198 출처 없음은 1저자 메모) · BVSE 문단 고침 (md 8j–8k — 'simplified' · softBV/[14] 뺌 · 참고문헌 18 개 · R₀ 값은 남김 · CLAUDE.md · kb/concepts/bvse.md 'softBV' 정정) · **본문 압축판 (약 450 단어) + SI 전체판 (식 S1–S4 · 참고문헌 20) 전달 (md 8m · `…_main_2026_10_21.docx` · `…_SI_2026_10_21.docx`)** · ELF 는 (나) 로 밝힘 — (가) LPSC₁.₆ ELF USPP 재계산은 열린 선택 · Schlipf–Gygi 권·쪽 1저자 확인 · 1저자 메모 (원고 σ 옛 판 · BO MD BLOCKED · BVSE 상자 값 · ELF NC/USPP 섞임 · R₀ 출처) 정리해서 넘길 것 · ELF 문장에서 LPSC1.6 ELF 가 NC ONCV SCF 였던 점 (`elf_bonds_3sys_origin.csv`) 을 짚는다 · 원고 같이 읽기는 3 번 문단 이후부터.
- ▶ **cascade v7 재개 결정 (트랙 cascade · 1저자 = 사용자)** — 사용자 *'cascade 이어서 하자'* (10-19 중단 확인: 러너 · MD 없음 · 누적 266.03 · 21 / 40) → kgy 블록 = `~/cv7_resume_1020.sh` (P2_Al2S3_A s2 attic → `--main --resume --dry_run` rc 0 → tmux cv7main) · 기록 `cascade_v7_main_runlog_2026_10_07.json` `▶_재개_결정_2026_10_20` · Nd EOS 와 공유하면 ≈ 32–34 / 40 에서 상한 게이트 (어림) · 40 런 다 하려면 상한 ≈ 505–550 — 🔔 상한 재비준 = 사용자. ⏭ 붙여넣기 출력 회수.
- 👁 **Nd 자리 EOS — M_Li 여섯 점 끝 · 미리보기 (트랙 CEI/Nd · 1저자 = 실험 쪽 · 잠정)** — 10-20 20:18 MLi_04 x1.08 수렴 (6 / 12) → 사용자 요청으로 그림 · BM3 미리 맞춤 (판정 아님 · 규칙 안 바꿈): V₀ 1184 Å³ (x 1.007 · 한 점 빼기 ±0.3 %) · B₀ 는 정해지지 않음 (28–41 GPa · B′ ≈ 21) · 잔차 지그재그 (x 1.02 −0.34 · x 1.04 +0.32 meV/atom) · BFGS 83–87 대 46–66 → 바닥 확인이 가를 일 (`ndo_site_eos_mli04_preview_2026_10_20.{png,json}` · runlog `👁_MLi_04_6점_미리보기_2026_10_20`). ⏭ MP_07 여섯 점 → --fit.
- ⏭ **사용자 확인 대기** — kgy W_ad ② 부모 이완 (z17 '실행 결과 미확인') · gabia 탄성 `el_mc2x_1001` (r2 뒤 재개 대기로 기록) · `wt_ndrm_1019` 정리 (지금 r2 드라이버가 `wt_svac_1020` 쪽인지 `ps -o args` 로 확인한 뒤에만 · `wt_svac_1020` 은 지우지 않는다).
- ⏭ 다음 (복귀 카드 ■7 순서) — li2s 모델 검증 QE (kgy Nd EOS 끝 ≈ 10-26 뒤) · Nd 자리 EOS 끝나면 `make_eos_inputs.py --fit` → `--v0` (15:21 MLi_04 다섯 점 수렴 · x108 진행) · W_ad ② 확인 → ④ UMA 단일점 → Codex CZ · cascade v7 재개 (DEM 뒤 · 사용자 결정).

### ⏭-NOW-z18. 2026-10-19 — li2s 모델 검증 (UMA↔DFT 압력–부피 + BVSE) · Nd Q3 끝 · Nd 떼어내기 (CEI) · cascade 정지
- ✅ **li2s 회신 CX 처리 (트랙 li2s · 외부 1저자)** — 대조 계 c2 마감 · B 650 K 카드 개정 CX · 결정 셋 비준 (da5f98bd · ef9e6e15) · B 650 K ①단계 판독 (N_B 5/5 · 골격 이동 2 → R 집합 3 → **b2 · R 없음**) · 골격 이동 = P₂S₇ 꼴 이량체 안 다리 교환 · A T₅₀ 다섯 시드 (중앙 380.0 · B 407.9 · Δ +27.9 K) · 1.88 = Sakuda 유리 밀도 (추정 · ⏳ 사용자 원문 PDF 확인) · 편지 DA 초안 (1484f6ed).
- ✅ **li2s 모델 검증 카드 (잠정 · 결정 D-2026-10-19-lpscl-smallcell-glass-model-check proposed · 외부 1저자 동의 = 편지 DA Q-DA-4)** — 사용자 *'그냥 닫아? … 전혀 발전적이지 않은거 같은데'* → *'이것만 하고 합쳐서 편지 보내자'* (0bf323b7 · 기계 판독 값 4ec3424b). A 구조 회수 (4418f1c5 · c53e80a7 · 지문 5/5 ✓). **BVSE 끝 (1d17941a)**: iso 0.5 채널 A < B 완전 분리 (중앙 20.5 대 28.7 %) · onset 30 축 전부 바닥 0.05 (구분력 없음) · 정적 채널 방향이 600 K MD 와 반대 (사후 관측). 도구 결과 전 커밋: glass_model_check.py BVSE (f3749ea0 · 22/22) · EOS 판독 + QE 입력 (b1d8b1f0 · 48/48 · 깨기 5/5) · melt_quench_uma.py --eos_path (55371136 · 113/113).
  ✅ **UMA 경로 70 점 kgy 끝 · 회수 (1fcd674d · 해시 81 ✓ · 기록 5612c77e)** — 70/70 수렴 · 경로마다 토폴로지 x = 1.00 과 같음 (뺀 점 0 · A s5 = 47/1 원래부터) · P_UMA(x=1) 기록만 · ε 안 읽음 · ⚠ meta 의 fairchem 버전 '?' (다음 kgy 블록 때 한 줄). ⏭ QE 70 + 대조 6 은 **kgy Nd EOS 끝난 뒤 (≈ 10-26)** (사용자 결정) → `glass_model_check.py --qe_inputs` (kgy · pseudo_dir) → 러너 → 회수 → `--eos` → 편지 DA 에 새 절 · 발송 (≈ 10-27).
  ⚠ 발견: `generate_dft_inputs.py --from_xyz` 가 `--electron_maxstep` · `--mixing_*` CLI 를 받기만 하고 안 넘긴다 (조용히 틀린 경로 · 저장소에 그 조합 입력 없음 · 미수정).
- ✅ **Nd Q3 (CEI · 1저자 = 실험 쪽)** — ELF 최소상 고친 판 회수 (47a54e5d · Nd–S 8/8) · 해석 정정 (e7a55ae3) · 주간 슬라이드 (d15ba7bf). 1저자 카톡 주장 넷에 답 (사용자에게 초안 전달): Nd@Li 모델에서는 Li 대비 음이온 전자 **덜** · 밀도는 Nd 옆이 +17–21 % · ⚠ 1저자 비교 (Nd–S 대 P–S) 는 **Nd@P** 그림이라 비교 상대가 다르다 (Nd@P Bader 는 Q1 뒤 · 사용자 결정). Bader 옆/먼 분류는 이미지 전수 최소상으로 다시 재도 0 개 어긋남.
- ⛔ **Nd 전하 떼어내기 v1 (CEI · D-2026-10-19-nd-anion-removal → 10-20 superseded)** — 첫 점 rm_Cl114 가 100 반복 미수렴 (0.04 Ry 정체 · 재시도는 같은 입력이라 끝자리까지 같다 · 전자 584 ✓) → 진단 (ab63a973): 계보 셀이 **바늘 꼴** (면 안 7.00 · 6.92 Å · 높이 56.9 Å = 원시 셀 ≈ 10 개 한 줄) 이라 결함 이미지가 전하 판 · 배경 전하 띠 휨 Ewald 15.9–17.1 V/e (가림 없음) → ε∞ 4–5 가정 Cl 3–4 · S 7–8 eV > 띠틈 ≈ 2 eV ⇒ 전하 분리 금속 · **이 셀에서 전하 떼어내기는 정의 안 됨** (값 없음 · ⚠ 카드 쓸 때 내가 띠 휨 크기를 안 쟀다). 중성 계보 SCF 는 15 반복 수렴 (대조). ⏳ 10-20 01:46 기준 gabia `ndrm` 은 재시도 중 — **사용자에게 끄기 블록 줌** (cwd 로 PID → kill → 러너가 '결정론적 미수렴' 없이 '두 번 실패' 로 멈추고 r2 재개 · 안 끄면 ≈ 03:40 같은 결과).
- ⏩ **Nd 중성 S 빈자리 v2 (CEI · 결정 D-2026-10-20-nd-s-vacancy-neutral active · 사용자 비준 10-20 · 기계 D-2026-10-20-gabia-nd-svac-pause-li3nd active)** — 사용자 *'S 넷 중성으로 (권고)'* · 옆 51 · 112 / 먼 54 · 115 · 중성 · 닫힌 껍질 · 전자 586 · 상태 규칙 (일부만 부분 점유 → 구분 안 됨) · 문턱 0.3 eV (셀 쌍극자 최악 어림) · 미수렴이면 멈춤 → 넷 같은 수치 (β 0.1 · ndim 16 · 상한 200) 로 한 번 → 또 안 되면 닫음 (카드 §4) · 도구 30/30 · 깨기 5/5 · 러너 42/42 · 깨기 4/4 (e1ba8cba). ✅ ① v1 러너 03:42:48 '두 번 실패' 로 끝 · r2 재개 (tmux li3nd_r2_res_10200342 · 드라이버 = wt_ndrm_1019 — 지우지 않는다) ② DRY_RUN 09:11 (4 입력 · 전자 586 · 프로브 27.97 GB · 결정 pause · 667b1be4) ③ **tmux `ndsvac` 09:21 발사** (worktree `wt_svac_1020` @d0521b38e · r2 다음 BFGS 줄 기다림 → SCF 4) ⏭ ④ '■ 끝' 이면 회수 블록 = `kb/projects/handoff_2026_10_20_return_to_origin.md` §2 (가짜 폴더로 시험함 · v1 증거 같이) → `nd_anion_removal.py --readout --runs db/raw/nd_s_vacancy_2026_10_20`.
- ✅ **cascade v7 정지 (트랙 cascade · 1저자 = 사용자)** — 사용자 *'stop 말고 완전 kill해줘'* (kgy CPU 를 DEM 에) · 19:07:35 러너 끝 (run 22 11.11 GPU-h · 누적 266.03) (56fcd92d) · 재개 = DEM 뒤 attic 옮기고 `--resume` (P2_Al2S3_A s2 다시).
- 🔁 **본 세션 복귀 (사용자 10-20 *'원래 메인 브랜치로 넘어가야되는데 충돌안나게'*)** — 카드 `kb/projects/handoff_2026_10_20_return_to_origin.md` §0 프롬프트를 본 세션 (…CTzs · 마지막 커밋 e19e7ebf4 10-15 21:54 KST) 에 붙여 넣는다 · 같은 브랜치 선형 이력이라 로컬 변경 · 로컬 커밋이 없으면 `--ff-only` 로 충돌 0 · ⛔ `origin/main` 은 3 월 빈 초기 커밋 (공통 조상 없음) — 머지 대상 아님.
- ⏳ **사용자 결정 대기**: li2s 편지 DA 발송 시점 (DFT 뒤) · 1.88 원문 확인 ✅ (10-21) · Nd Q2 (분해) · Nd@P Bader (✅ 11-03 닫힘 — MP_07 방법상 못 읽음) · Nd 결과를 실험 쪽 1저자에게 보낼지 · r2 (Li₃Nd 대조) 는 그대로 두기 (권고 · 부드러운 방향으로 계속 내려가는 중).

### ⏭-NOW-z17. 2026-10-17 — W_ad 외주 2차 빌드 ①②③ (탄소 P2′ · C–C · 은 a4) · Nd EOS 맞춤 도구 (결과 전)

- ✅ **W_ad 외주 2차 비준 (트랙 W_ad · 1저자 = 사용자 · AskUserQuestion 10-17)** — 선택 2 (S_A/PBE 대표 + 80 % 발동 규칙) · 단계 상한 1.5 배 · 전자 스텝 ≥ 1 뒤 충돌 = 실행 실패 · '비준 · 빌드 시작' → `D-2026-10-15-wad-p2small-vasp-card` · `D-2026-10-15-wad-aprime-v5-e70-a4-rerun` **active** (347ea67d). 빌드 기록 `db/properties/wad_round2_build_log_2026_10_17.json`.
- ✅ **① 빌더** (048fe8d8) — `build_aprime_interfaces.py --build P2S` (SE 2층 V5 절단 1×3 + 흑연 AB 2층 · registry A · 끝점 10 Å) · `p05_probe` · `check_rigid_shift` · relax_uma_d3 ROLES P2S · selftest 75/75 · 깨기 11/11 · 초기 구조 `db/inputs/wad_p2small_geometries_2026_10_17/` (S_A 398 · Li_A 362 원자 = 카드 식).
- 🟢 **② 부모 둘 UMA+D3 이완 — kgy (사용자 10-17 'kgy · cascade·EOS 옆')** — 러너 `db/inputs/wad_p2small_geometries_2026_10_17/run_relax_kgy.sh` (ce87bc90 · 입력 해시 · simple-dftd3 필수 · 체크포인트 07068e9c… 결박 · 시작 ≤ 16,000 · 합계 > 23,500 이면 우리만 종료 · 상한 4,000 MiB) · **붙여넣기 블록 전달 — 실행 결과 미확인** (10-18 13:35 tmux ls 에 wadp2s 없음 = 아직 안 띄움). ✅ **10-21 21:24 발사** (그때까지 한 번도 안 띄웠다 · OUT 없음 확인) — kgy uma env 에 simple-dftd3 가 없어 1차 거부 (끝 코드 7 · 계산 0) → pip dftd3==1.6.0 (gabia 와 같은 판 · dry-run 에서 dftd3 하나만) → tmux wadp2s · 프로브 2,666 MiB · 결박 ✓ · S_A 이완 중 (기록 `wad_round2_build_log_2026_10_17.json` `②_발사_kgy_2026_10_21`). ✅ **21:42 끝 (둘 다 수렴) → 회수 6d3538d9 → 봉인** — 1차는 G1p ③ 마스크 깃발로 거부 (검사가 정책을 이완 구조에서 다시 계산 · 동률 S 6 · 3) → 기준을 빌드 초기 구조로 고침 (카드 'G2 와 같다' · 시험 · 깨기 3/3) → 봉인 통과 (구조 9 · 끝점 10 Å · 80 % 규칙 발동 안 함 · `db/inputs/wad_p2small_seal_2026_10_17/`) · ✅ **④ UMA 단일점 10-22 01:06 끝** (9 구조 · 벽시계 16 초 · 결박 ✓ · 회수 eb48146b · 에너지는 반송 뒤 한 번 집계) → ✅ **⑤ 묶음 빌드 10-22** `db/inputs/wad_round2_vasp_2026_10_22/` (24 잡 · MANIFEST sha256 31e47474… · 다시 빌드 바이트 동일 · 기록 `⑤_묶음_빌드_2026_10_22`) · ⏭ **Codex CZ 묶음 리뷰 발송 (사용자)** `kb/reviews/codex_CZ_prompt_wad_outsourcing_round2_bundle_2026_10_17.md` → 회신 반영 (묶음을 고치면 MANIFEST sha 를 갈아 적는다) → 업체 발송 → 파일럿 반송. ⚠ 그 판 (ce87bc90) 은 SHA256SUMS 뒤에 '■ 큐 끝' 을 queue.log 에 덧붙인다 → 회수 대조 = queue.log 마지막 줄 뺀 해시 + 나머지 파일 (러너는 cde3bea4 에서 고침 · 봉인 영향 없음). ⏭ 출력 받기 → 회수 (relax · logs · SHA256SUMS → `db/raw/wad_p2small_relax_2026_10_17/`) → `build_aprime_s3.py --seal_p2s` (5ecce4c7 · 계보 · G1 · G2 · 결박 · p05 · G3 · D3 만 G3 예측 80 % 규칙 · selftest 40/40 · 깨기 12/12) → 봉인 커밋.
- ✅ **③ VASP 묶음 도구** (96a04533) — `tools/wad/build_round2_vasp_package.py` (24 잡 · 단계 P/1–4 · 상한 117/170/586/204/24 · 전체 1,080 h · 사다리 0 → r1 ⓐ+ⓑ → r2 ⓑ · a4 한 번 · 러너 awk = 검사기 판정 계약 · ⓐ 자격 · 재시작 확인 · 해제 파일 · 공통 환경 고장 6 · 0 스텝 기록 · 조기 경보 · 검사기·집계기 · 등록부 봉인) · selftest 53/53 · 깨기 1차 18/22 → 시험 보탬 → 넷 다 빨강 (그 과정에서 러너 ISTART 읽기 버그 고침) → **최종 23/23 빨강** (b880eff0) · **V5 도구 개정 4**: 시도별 NELM 을 INCAR 에서 · `adopt_a4` · 실물 V5 반송 재검사·재집계 **바이트 일치** · selftest 228/228. 실제 묶음은 봉인 뒤에 만든다.
- ⏭ **④ UMA 단일점** (kgy · 봉인 구조 9 · 러너 `db/inputs/wad_p2small_geometries_2026_10_17/run_uma_sp_kgy.sh` ✅ cde3bea4 — 봉인 sha 대조 · `relax_uma_d3.py --energies` · 같은 가드 · 결박 대조 · 시험 11/11 · 봉인 커밋 뒤 실행) → **⑤ Codex CZ 묶음 리뷰** (초안 `kb/reviews/codex_CZ_prompt_wad_outsourcing_round2_bundle_2026_10_17.md` ✅ 3ce45927 · 봉인 뒤 칸 채움) (질문 후보: 전하이동 신호 문턱 둘 · 파일럿 S_A far LOCPOT 면평균 더할지 (INCAR 가 바뀌므로 봉인 전) · 재시작 확인 문구 · optB88 되울림 · 상한·해제 절차) → 전달 프롬프트 + zip → 사용자 발송.
- ✅ **Nd 자리 G3 EOS 맞춤 도구 결과 전 커밋 (트랙 CEI/Nd · 1저자 = 실험 쪽 · 잠정)** (aca21edd) — `make_eos_inputs.py --fit` (eos_plan.json 2 단계 그대로) · `--v0` (3 단계) · selftest 27/27 · 깨기 7/7. ⏩ **10-18 13:26 관측: 2 / 12 끝** (MLi_04 x0.98 · x1.00 · BFGS 84 · 83 · 점마다 ≈ 1,112–1,133 분) — 계획 어림 '점마다 1.5–4 h' · '10-20~21' 은 틀렸다 → **12 점 끝 ≈ 10-26** (+ 연장 · V₀ relax) · 에너지는 안 읽음 · 기록 `ndo_site_dft_runlog_2026_10_15.json` `G3_EOS_관측_2026_10_18_1326` (⛔ 같은 기록의 'GPU 프로세스 1 개 → cascade 안 보임' 은 틀려서 정정 — kgy nvidia-smi 가 프로세스별 정보를 막는다 · 감시 스크립트가 그 안내 줄을 1 개로 셌다 · `tools/sei/watch_qe_relax.sh` 고침 selftest 35/35). ⚠ **10-19 발견: 두 모델의 O 배치 공간이 달랐다** — M_P 후보는 O 가 한 P 에 몰린 배치까지 (MP_07 = PSO₃) · M_Li 는 'O 셋이 서로 다른 PS₄' 만 (생성기 거르기 · 250 중 109 버림) → ΔG 가 P 자리 쪽으로 치우쳤을 수 있다 (M_P 안 UMA: 몰린 배치가 +0.33 · +1.27 eV/셀 낮음 · 단서) · 제안 = M_Li 를 같은 공간으로 다시 뽑아 UMA → DFT 단일점 → 최저가 바뀌면 G3 다시 · EOS M_Li 절반 다시 (기록 `ndo_site_dft_runlog_2026_10_15.json` `⚠_O_배치_비대칭_발견_2026_10_19`). ⏩ **10-19 사용자: EOS 는 그대로 둔다 (궁금)** · 읽기 규칙 결과 전 기록 (`G3_EOS_계속_읽기_규칙_2026_10_19_EOS_결과_전`): ΔG ≥ +0.10 이면 Li 선호 문장 가능 (비대칭은 P 쪽으로만 민다) · 그 밖이면 M_Li 다시 뽑기 전 결론 없음. 같이: 6 월 최종 Nd@Li 의 9 월 새 PP (frozen-4f vc-relax) 판으로 분해 · Bader · ELF — gabia `/data/work/runs/nd_ppswap_2026_09_16` 남은 SCF 확인 (읽기 블록 전달) · vc-relax 예외 확장은 사용자 결정으로 기록할 것. ⏭ 12 점 끝 → 회수 → --fit → (연장이면 --extra) → --v0 → V₀ relax 둘 (kgy) → site_dg.py → G7 → §5 문장.
- 🔔 사용자 결정 남음 (직전 보고와 같음): B G4 다형 (권고 ② 닫기) · B 카드 비준 · 편지 CX 발송 · cascade 상한 재비준 (10-18 13:35 cv7_watch: 20 / 40 · 누적 236.16 · [21/40] A s2 도는 중 · EOS 와 공유하면 런마다 ≈ 18.7 GPU-h → **≈ 33 / 40 · 10-27 아침 게이트** 어림 · 40 런 다 시작하려면 상한 ≈ 515 어림 · 기록 `cascade_v7_main_runlog_2026_10_07.json` `관측_2026_10_18_1335`) · 세미나 교수님 답 · 24g/48h 분석 카드.

### ⏭-NOW-z16. 2026-10-16 — 세미나 당일: 1부 대본 쉬운 판 · Docs 대본 / 자세한 설명 · 노트 칸 붙여넣기

- ✅ **세미나 대본 · 설명 문서 둘 (트랙 cascade · 1저자 = 사용자 · 사용자 *'1~15pg 대본 부탁할게용 · 자세한 설명도 · docs 두개'*)** — Claude Docs '세미나 대본 1–15쪽' (https://claude.ai/code/artifact/0ecac255-3204-4900-9752-773f2b9aefaa) · '세미나 자세한 설명 1–15쪽' (https://claude.ai/code/artifact/d8a5051b-2b4a-446b-b9c7-455c49275ee5 — 쪽마다 무엇을 보여 주나 · 개념 한 단계씩 · 숫자와 출처 · 예상 질문 · 말하지 않을 것 · 숫자 출처 표 · 원장 대조).
- ✅ **노트 칸 붙여넣기 (사용자 *'여기 들어가는용으로 붙여넣기용'* · PowerPoint 노트 칸)** — 쪽별 블록 15 개 (채팅). 덱 pptx 를 주면 노트를 한 번에 넣은 파일로 돌려줄 수 있다고 알림.
- ✅ **쉬운 판 (사용자 *'나도 이해안되고 듣는 사람도 이해안될거 같은데 좀 쉬운 설명으로 · 1분 오버해도 되니까'*)** — 쪽마다 '무슨 질문에 답하나' 먼저 · 용어 (DFT · MLIP · 전구체 · 안정창 · 분자동역학) 를 처음 나올 때 풂 · 쪽당 1–2분 · 약 20분. **발표용 정본 = `kb/seminars/Research_Seminar_2026_10_16_cascade_script_plain_ko.md`** · Docs 대본도 같은 글로 바꿈 · 옛 대본 파일 (`…_2026_10_13_cascade_script_ko.md`) 머리에 가리킴 (옛 1분판 · 2분판 · 장별 결정 기록은 그대로).
  · 함께 바뀐 문장: 3쪽 마무리 (사용자 *'우리 랩실은 황화물 코팅이 특화가 되어 있고 … 여러축을 통해서 도펀트 스크리닝'* → '저희 랩은 황화물 고체전해질 코팅에 특화 …') · 8쪽 '그 구조로 Li 지형 · 단단함, 조성으로 안정창 · 계면 반응성' (안정창 · 계면 반응성은 구조가 아니라 조성 + MP 상 자료) · 12쪽 '91 개 전부의 창을 다시 구했다' (재유도 · 새 DFT 아님) · 15쪽 끝 = 2부로 ('감사합니다' 아님).
- 📝 **전체 제목 안 (사용자 결정 · 10-16 전달)** — 표지 *Atomistic and Particle-Scale Simulation of Sulfide All-Solid-State Batteries* (대안 *Simulation of Sulfide All-Solid-State Batteries: From Dopant Screening to Composite Cathodes* · 'Design' 은 과장이라 피함) · 1부 간지 *DFT/MLIP Screening of Dopant Precursors for Li₆PS₅Cl*.
- 사용자 덱 남은 확인 (선택): 부록 27쪽 그림 제목 '3675' → 3,615 (그림 안 구조 수) · '1284' → 1,284.
- ✅ **10-16 23:54 — cascade v7 재개 (트랙 cascade · 1저자 = 사용자)** — 대기 스크립트가 li2s · Nd 끝을 보고 이어받기 · 누적 198.81 승계 (J 끊긴 시도 정산 3.87) · [19/40] 게이트 ✓ · ▶ J 23:54:25 · 05:54 기준 130.6 / 405 ps (EOS pw.x 와 공유 · ≈ 21.8 ps/h → J ≈ 18.6 GPU-h 어림). ⚠ EOS 가 며칠 겹치면 40 런 전에 비용 게이트에 걸릴 수 있다 (어림 ≈ 36 / 40) → 상한 재비준은 사용자 결정. li2s 650 K 다섯 런 gabia 한 곳에 모임 (kgy 2 런 rsync -c · mv · msd 5) · ⛔ 결과는 CX 회신 전까지 안 연다. 기록 `cascade_v7_main_runlog_2026_10_07.json` `✅_재개_2026_10_16` · `lpscl_glass_bmeas_650k_runlog_2026_10_14.json` `합치기_2026_10_17`.
- ✅ **10-16 23:52 — li2s B 650 K kgy seed3 재실행 끝 (트랙 li2s · ⛔ 외부 1저자 · watch · 결과값 없음)** — rc 0 · 7.4 h · seed1 (13.9 h) 과 함께 kgy 몫 끝 ⇒ **B 650 K 다섯 런 5 / 5** (gabia 2·4·5 + kgy 1·3) · li2s 가 끝나 cascade 대기 스크립트가 이어받기를 띄움 (cv7main 살아 있음 · 정산 값 확인 대기). ⏭ 인벤토리 · kgy → gabia 합치기 (rsync -c) · ⛔ 결과는 편지 CX 회신 전까지 안 연다 (CX 발송 기록 없음 — 사용자 확인). 기록 `lpscl_glass_bmeas_650k_runlog_2026_10_14.json` `✅_완주_kgy_2026_10_17`.
- ⛔ **10-16 약 11:34 — kgy 전원 끊김 (재부팅 약 13:43 · who -b 2018-01-01 = 시계 초기화 · last -x 'crash') — 우리 잡 셋이 끊겼다** · ① cascade v7 (트랙 cascade · 1저자 = 사용자) — J s1 시도 (약 07:41:54 시작 · md.log 마지막 쓰기 11:33:54 · 75.4 / 405 ps) · 끝난 런 18 / 40 · 누적 194.94 → `--settle` 어림 3.867 (꺼진 시간 안 셈) ② li2s B 650 K kgy seed3 (트랙 li2s · ⛔ 외부 1저자) — seed1 ✅ rc 0 (10-15 23:07:14 · 13.9 h) · seed3 는 약 12.4 h 돌다 끊김 (✅ 줄 없음 · 내용 안 엶) → 흔적 attic 뒤 같은 설정 (--seed 2003) 으로 다시 ③ Nd 자리 DFT (트랙 CEI/Nd · 1저자 = 실험 쪽) — Li₂S ✓ · Li₃PS₄ vc-relax 25 스텝에서 끊김 (JOB DONE 0) · 후보 6 시작 전 → 처음부터 다시. site10_uma (07:25:52 · 25/25) 는 끊기기 전에 끝났다. ⏭ **재시작 블록 줌 (실행 결과 미확인)** — 권고 순서: li2s seed3 · Nd 먼저 → 둘 다 끝나면 cascade 혼자 (대기 tmux cv7main). ⚠ **비용 게이트**: 다음 런 시작 조건 누적 ≤ 461.4 − 20.685 = 440.7 → 22 런이 다 시작하려면 앞 21 런 평균 ≤ 11.5 GPU-h (단독 7.7 · 재부팅 뒤 Unity 부하 단독 11.8 · 공유 14–20.7) — 막히면 상한 재비준은 사용자 결정. 기록 `cascade_v7_main_runlog_2026_10_07.json` · `lpscl_glass_bmeas_650k_runlog_2026_10_14.json` · `ndo_site_dft_runlog_2026_10_15.json` 의 `⛔_kgy_전원_끊김_2026_10_16`.
- ✅ **10-16 21:23 — Nd 자리 비교 Q1 DFT 단일점 판독 (트랙 CEI/Nd · 1저자 = 실험 쪽 · 잠정)** — kgy 8 점 끝 (실패 0) · site_dg.py --qe rc 0 · G1 ✓ · **G2 ✓ (UMA · DFT 같은 부호)** · **G3 발동** (단일점 |ΔG| < 0.30 ⇒ 두 최저 셀 MP_07 · MLi_04 를 고정셀 + EOS 로 이완한 뒤에만 부호 · 지금은 §5 문장 없음) · G4 k 탐침 입력 커밋 (`db/inputs/ndo_site_dft_kprobe_2026_10_16/` · k 3 3 1) · G7 발동 (단일점 문턱 기준) — 판정이 EOS 뒤 0.10 문턱이라 EOS 뒤 조건부로 할지 ⏳ 사용자. 값은 `db/properties/ndo_site_dft_q1_readout_2026_10_16.json` 에만. ✅ 회수 40a1b6aa (20 파일 · 해시 19/19 · 8 입력 = repo 입력) · ✅ G4 k 탐침 (22:39 · 회수 d128a588) — 움직임 0.017 ≤ 0.05 ⇒ 안 걸림 · k 2 2 1 그대로 · ✅ G3 EOS 설계 (결과 전 · `db/inputs/ndo_site_eos_2026_10_16/eos_plan.json`) · 입력 12 (selftest 14/14) · 사용자 '2로해' = kgy · cascade 와 같이 · ⏭ kgy 발사 (ndsite_eos) → 맞춤 도구 (결과 전 커밋) → V₀ relax → ΔG (문턱 0.10) → G7 → §5 문장 → 1저자 통지.
- ✅ **10-16 — site10_uma 판독 (B₂O₃ · Nd₂O₃ 자리 비교 UMA · 정본 LPSCl1.6 10 f.u. · 25 구조 · kgy 07:25 끝 · site_dg.py rc 0)** — 게이트 다 통과 (24 후보 수렴 · 조성차 8 Li₂S − 2 Li₃PS₄ ✓). **B (우리 DFT 기준선 · 1저자 = 사용자)**: |ΔG_site(UMA)| < 0.20 ⇒ 카드 문장 *'UMA 로는 경계선이다'* · M@Li 최저가 한 배치 (BMLi_01) 에 기댄다 · **G4 (Li₃PS₄ 다형 재확인) 발동** — 다형이 더 낮으면 ΔG 는 내려가기만 해서 '경계선' 범주는 안 바뀐다 → ⏳ 사용자 ① 이완 / ② 명시 결정으로 닫기 (권고 ②). **Nd 보조 host (CEI/Nd · 1저자 = 실험 쪽)**: 부호 + (Li 자리 쪽이 낮다 · Rietveld host UMA 와 같은 방향 · 판정 아님) · G7 발동 안 함 · 밖으로 내는 문장 없음. 값은 `db/properties/site_uma_modelc10_readout_2026_10_16.json` 에만 (UMA 내부). ✅ 회수 f1ddce18 (33 파일 · SHA256SUMS 32/32 · 요약 ΔG = 화면 값) · ⏳ B G4 결정 · B 카드 비준 대기.
- ✅ **10-16 15:43 — li2s B 650 K gabia 몫 세 런 끝 (트랙 li2s · ⛔ 외부 1저자 · 사용자 watch 붙여넣기 · 결과값 없음)** — seed2·4·5 각 9.2 h · rc 0 · 가드 0 · 피크 합계 ≤ 39,351 MiB · 큐 끝 12:48:08 · **공존 예외 (7) 소멸** (CLAUDE.md 갱신 · 지금 살아 있는 공존 예외 0 건) · 기록 `lpscl_glass_bmeas_650k_runlog_2026_10_14.json` `✅_완주_gabia_2026_10_16`. gabia GPU 는 Li₃Nd r2 pw.x 혼자 (BFGS 117 · 37,250 MiB) → 그 뒤 탄성 재개. ⏭ kgy 몫 (seed1·3) 확인 → 인벤토리 · 합치기 · ⛔ 650 K 결과는 편지 CX 회신 전까지 안 연다 (CX = 10-14 초안 · 발송 대기).
- ⏭ 세미나 뒤: ① 15쪽 질문 셋에 교수님이 준 답을 축 · 선택 규칙 결정 (결과 전) 의 근거로 기록 ② cascade v7 본 라운드 판독 (10-15 감시 기준 끝 10-24 전후 · 40 런 뒤 한 번) ③ 그 뒤 축 확장 계획 `D-2026-10-15-cascade-screening-axes-plan` 시작 ④ 빌더 `build_cascade_briefing_2026_10.py` 의 BVSE 각주 (그림 정의와 반대) 는 빌더를 다시 돌릴 때 고친다.

### ⏭-NOW-z14. 2026-10-14 새벽 — cascade 1단계 보충 (As₂S₃ · 계면 산물) · 8쪽을 파이프라인으로

- ✅ **cascade 1단계 보충 (트랙 cascade · 1저자 = 사용자 · 사용자 10-13 *"안된거 … db 나 명령어 필요하면 얘기하던가"*)** — gabia · MP db **2026.04.13 (90 종과 같은 판)** · 러너 `db/inputs/cascade_as2s3_mp_2026_10_13/run_gabia.sh` (a154e22 · dry-run · 음성 5) · 결과 9225dd9 (322 s · CPU 만).
  · As₂S₃ 안정창 rank 1 세 행 → `oxidation_stability_cascade_as2s3_addendum_2026_10_13.json` (v3_pinned 는 안 건드림 · 호스트를 같은 상 집합에서 다시 재서 기존 값 재현 · x050 은 '창 없음') · 계면 양극 3 · Li 1 · 탄소 1 행 (`--only As2S3:As2Cl4Li28P2S20` — `--batch_from cascade_all_302` 는 CSV 순서 탓에 기존 12 종 조성식이 바뀌어 안 씀) ⇒ 커버리지 안정창 · 계면 **91** (`p07_stage1_coverage_by_ledger.csv` 재생성 · 내보내기 도구가 보충 파일을 같이 센다 · 없으면 멈춘다).
  · 계면 산물 밴드갭 재생성 (고친 도구) — 화학식 540 · E_hull 0 이 524 · 16 은 MP 에 E_hull 0 항목이 없다. **HOLD 유지** (`HZ-cascade-product-gaps-nonground-polymorph` ✅_재생성_2026_10_14_gabia): 공통 351 중 20 이 금속/절연이 뒤집혔고 같은 반응 693 중 97 판정이 바뀌었으며, R-3c Cr₂O₃ · Fe₂O₃ 의 MP 갭이 0 eV 라 판정이 MP 갭 품질에 민감하다. 등급 변경은 사용자 결정.
  · 남은 것: AlI₃ 1순위 배치 (한 라벨) 의 UMA 탄성 · EOS · BVS (GPU 일 · 지금 GPU 는 예외 (6) · cascade v7 · li2s 로 차 있음 · 권고 = 비면 다시 정한다 · 2순위로 안 바꾼다) · `cascade_product_bvse.json` (옛 mp-id).
  · ⚠ 내가 10-13 에 '계면 산물은 지금 다시 만드는 중' 이라고 말한 것은 틀렸다 — 08-19 판 그대로였다 (도구만 09-13 에 고쳐져 있었다). 디펜스 문서의 같은 문장도 고쳤다.
- 🎤 **8쪽 (빌더 슬림판 7장) = 파이프라인 (사용자 10-14 *'그냥 예전에 어떤 파이프라인으로 했었는지를 보여주는 건 어때 · 안된거 있음 그건 얘기해주고'*)** — 커버리지 막대 (89–91 / 91, 차이를 못 보여 줌) 를 빼고 08-18 점선 번호 박스 'Pipeline' 다섯 단계 (사이트 열거 91 · UMA 완화 + 부피 필터 3,675 · 담금질 693 선별 · 서술자 넷 91 · 점수·순위 89) + 캡션. 옛 글머리 'EOS/elastic (DFT)' 는 91 전구체에 DFT 탄성이 있는 것처럼 읽혔다 (DFT 는 호스트 기준 9장 · 전구체별 탄성은 UMA) — 뺐다. 단계 이름은 11장 감사 문장과 같은 말. 대본 7장 · 슬림판 표 · 스토리라인 · 디펜스 갱신 · 두 덱 재빌드 (검증 통과).
  · ⚠ 사용자 덱 사본은 우리 빌드보다 한 장 많다 (사용자 8쪽 = 빌드 7쪽) — 사용자가 직접 고쳐 쓰는 덱이면 이 장만 옮겨 넣는다.
- ✅ **사용자 10-14 *"권고대로 하고"* — 받은 결정** (트랙 cascade · 우리 DFT 기준선 = 1저자 사용자): 계면 산물 HOLD 유지 (위험 원장 `✅_사용자_결정_2026_10_14`) · AlI₃ 2순위 안 씀 · 1순위 UMA 지표는 GPU 가 비면 (`p06` 메모 갱신) · kinisi #222 는 정식 릴리스까지 watch (카드 안 바꿈 · li2s 는 외부 1저자 동의 필요) · litdb 도구 셋 (figref.js 가 `<code>` 안 그림 표기 링크 · extract_figures 쪽넘김·하이픈 번호 + 음성 selftest · INDEX ✅ 표 빈 줄 15) 은 권고대로 하되 **세미나 뒤** (화면 코드라 시험 범위가 넓다) · zhou 머리 태그는 그대로.
- ✅ **용훈 포메이션 답 (10-14)** — **[li2s]** 다음 편지는 *'시뮬 끝내고'* = 600 K 다섯 런이 끝난 뒤 (판독 점검 목록을 박고 한 번에 · 트랙 끝 조건 제안 포함 · 외부 1저자 트랙이라 사용자 승인은 실행 시점 · 내용은 잠정) · **[우리 DFT 기준선 · 탄성]** *'bgfs는 계속 끝날떄까지 보자'* → 60-BFGS 게이트 개정 `D-2026-10-14-elastic-60bfgs-gate-continue` (active · 결과 본 뒤 · 기록 `shear_b2o3_vs_lpscl16_2x_amendment_2026_10_14_bfgs_gate.json`) · **[W_ad]** *'wad는 아직 회신 안옴'* — 🔔 DEM 편지 대기 그대로.
- 🎤 **10-14 오후 — 7장 확정 · 감사를 8장으로 (트랙 cascade · 1저자 = 사용자)** — 사용자 *"ㅇㅇ 진행해"* · *"틀린거라도 랭킹 한번 추가해서"* · *"옆에 관련 plot"* · *"점수표 관련해서는 틀린 내용이라는걸 나중에 얘기할거니까 인용해도 될듯"* · *"그 다음페이지가 이런 방향성이 왜 잘못됐어서 방향성을 바꿨는지"* → AskUserQuestion *'감사를 8장으로, 세부 셋은 근거로'*.
  · 점수 재실행: 8월 표 `cascade_v23_ranked_v2.csv` (89 · As₂S₃ · AlI₃ 없음 · 원장 분류 recovered_unvalidated · diagnostic_only) 를 **같은 도구** (`tools/figures/plot_cascade_insights.py`) 로 8월 입력에서 바이트까지 재현한 뒤, 재실행 둘을 더해 91 → `db/properties/seminar_2026_10_13_cascade/p07_stage1_composite_score_91.csv` (내보내기 도구 `p07c` · 재현 실패면 멈춤 · selftest 17). 89 개 순서 그대로 (순위 상관 0.9999 · 상위 15 같음) · AlI₃ 38 · As₂S₃ 53. ⚠ 8월 챔피언 행이 지금 원장 순위 1 행과 89 개 중 43 개에서 다르다 (안 바꿨다 — 바꾸면 다른 순위). ⚠ **에너지 항 (`de` = 원자당 에너지 − 호스트 원자당 에너지) 은 넣은 원소의 기준이 없다** — 음이온족 평균이 산화물 −0.72 … 요오드화물 −0.41 eV/atom 로 결합 세기 순 · 상위 10 차의 큰 두 항 = 산화 시작 +0.11 · 에너지 +0.07. 9월 감사 네 항목에 없다 → 8장에 넣을지 사용자 결정 대기.
  · 덱: 7장 = 점선 박스 (5단계 91 · 3,675 · 693 selected · 91 · 91) + 상위 10 막대 (`fig_p07_stage1_score_top10.png` · 강조 없음) · 순서 7 → **8 감사** → 9 배치 표본 · 10 DFT 기준 · 11 안정창 (감사의 근거) → 12 파일럿. 10장 → 11장 bullet 90 → 91 · 상세판 10장 '산물 밴드갭 다시 내는 중' → '10-14 에 다시 냈고 아직 안 쓴다'. 대본 7장 ✅ 확정 · 8–11 순서·다리 말만 고침 (⏳ 그 장을 볼 때 확정) · 스토리라인 막 2 = 3–7 · 막 3 = 8–15 · 디펜스 S7 점수 Q&A (식 · 산화물이 위인 이유) · S8–S11 재배열. pNN CSV 이름은 그대로 (p08 = 9장 · p09 = 10장 · p10 = 11장).
  · 🧠 사용자 질문 (ML · 원소 효과 · 빨리 뽑는 디스크립터) — litdb 조사 (서브 에이전트 · 그림 18 장 봄) + 우리 잡음비 실측 (같은 전구체 안 SD / 전구체 사이 SD: de 0.27 · blocking 0.38 · dV 0.88 · Li–Li 무질서 0.92–0.98 · 격자 뒤틀림 1.5–1.8 · BVS 1.94 · 영률 1.59 · G/B 2.10 — ⚠ x 라벨 복사본을 따로 센 값 · 10-14 저녁 복사본을 칸 하나로 합치면 영률 0.95 · de 0.27 · blocking 0.38 · 감사 정본은 그대로 1.104 · 0.205) → 답은 대화에.
- 🎤 **10-15 — 덱 8 · 9 · 백업 (트랙 cascade · 1저자 = 사용자 · 사용자 *'권고대로 해봐 · 빨간 블록 그거랑 지금 버전 둘다 줘봐'*)** — 슬림판 8장 = **빨간 블록판 기본** (상세판 8장의 분홍 상자 'exploratory data · no dopant ranking' 을 되살림 · δ 는 결정 목록 다섯째 줄 빨강 · 'Found on Oct 14' 는 대본으로) · 옛 판은 `--alt8` 검토본 + 두 판 2장 파일 (사용자에게 보냄 · 사용자가 고른다) · 9장 = 담금질 에너지 변화 히스토그램 추가 (원장 `cascade_all_302` 주 묶음 **693** · 중앙 0.81 eV / 슈퍼셀 · 8월 Step 5 의 681 · 'top ten unchanged' 는 안 옮김 · CSV `p08_anneal_energy_change.csv` · 내보내기 selftest 20) · **백업 20–23** = 08-18 덱 Step 3 · 4 · 5 · 8 그대로 + 'August 18 version, superseded' 표지와 바뀐 이유 (두 덱 다 · 1–19 장 번호 그대로) · 대본 8 · 9 · 백업 행 고침 (녹는 에너지 시연 한 줄 · 머신러닝 한 줄) · 디펜스 '11장 왼쪽' → 8장. ⏭ 사용자 8장 판 선택 → 대본 확정 · 13 · 15장 진행 숫자는 발표 직전 cv7_watch 로 갱신 (10-15 10:16 = 16/40 · 157.09 GPU-h · 덱은 아직 12/40) · 그 다음 10장부터.
- ⚠ **10-15 — cascade 목적 정정 (트랙 cascade · 1저자 = 사용자 · 사용자 *"언제 우리 목적이 수송이 되었지는 모르겠다? 나는 양극재 코팅용 sulfide 전고체 스크리닝을 한거긴 한데"*)** — 내가 7장 가중치 답에서 *'도핑의 목적은 수송인데 코팅 점수를 썼다'* 고 썼다 → **틀렸다**. 1단계 목적 = 양극 쪽 안정성 (코팅): 3장 Purpose ('raise electrochemical and mechanical stability without slowing Li-ion transport') · `docs/cascade_pipeline_guide.md` §0 · 점수 도구 이름 'composite cathode-coating score'. 수송은 '늦추면 안 된다' 는 조건. '수송이 목적' 이 기록에 처음 나온 곳 = 08-28 에이전트 문서 (`kb/methodology/cascade_design_contract_2026_08_28.md` §3 *"전도도와 계면 부착일 — 우리 문제의 목적 그 자체"* · 사용자 발언 기록은 못 찾음) → 09-12 결정 `D-2026-09-12-cascade-primary-objective` (BJ2 권고 · 사용자 비준) 은 **수송 축 셋 (B1 · B3 · σ) 사이에서** 고른 것이라 '안정성 vs 수송' 을 묻지 않았는데 문구가 'cascade 의 주목적' 이다. 디펜스 S7 ③ · S10 · '주목적이 없었다는 건?' 세 줄 고침. ✅ **사용자 10-15 *'우린 수송에 한한 cascade를 하려 했던게 아니고 D_rel 등은 하나의 축인거지'*** → `D-2026-10-15-cascade-objective-scope` (active · 09-12 결정 superseded · 2단계 규칙은 그대로 옮김 · 기록 `db/properties/cascade_objective_scope_amendment_2026_10_15.json` · 옛 기록에 superseded 표시) · 대본 14장 '설계 순위' 줄 → '축별 결과를 미리 정한 선택 규칙으로' · 상세판 14장 'Then' 줄 (재빌드 · 9장 캡션 콜론도 빌더 상태로 맞춰짐 · 슬림판은 바뀐 줄 없음) · 08-28 문서 · 방향 문서 · 원장 정독 노트에 정정 주석. ⏭ 축을 합치는 선택 규칙 (가중 · 우선순위 · Pareto) 은 결과 전에 새 결정으로.
- 💡 **cascade 산화 안정성 축 후보 (트랙 cascade · 1저자 = 사용자 · 사용자 10-15 *"oxidation onset potential 말고도 이런 산화안정성의 term 이 되는 수치 같은 것도 나중에 cascade 에 추가 가능한가?"*)** — 가능 (10-15 결정 '다축' 과 맞음). 후보: ① 작동 전압 (4.0–4.3 V) 에서의 분해 구동력 (`tools/oxidation/esw_grand_potential.py` 같은 틀 · 고정 전압 읽기 플래그 필요) ② 충전 양극과의 계면 반응 에너지 (전압별 · `tools/oxidation/interface_reactivity_v2.py --voltages` · 1단계 '계면 반응성' 은 닫힌계 판이었고 점수에 안 들어감) ③ 분해 산물의 막 성질 (산물 밴드갭 · 10-14 바닥상태 상 재생성 표 · 판정 기준 전이라 보류) ④ 기계적으로 묶인 안정창 (`tools/oxidation/constrained_esw.py` · comp1/modelc 구현 → 도펀트로 확장 필요) ⑤ VBM 위치 (DFT · 짧은 목록만). 넣기 전: 보고량 카드 (x = 0.25 조성이라는 점 선언) · 91 개 상관으로 겹침 확인 · 축 합치는 규칙은 결과 전 · MP 값과 우리 DFT 값 한 표 금지 · CEI 트랙 도구는 재사용만 (그쪽 결과·판정은 안 가져옴). + 사용자 같은 날 *"대기 안정성 요런 느낌도"* · *"우리 Nd 했던것처럼 NCM과 같이 있을때 분해산물들을 스크리닝할 수도 있겠지?"* → **대기 (수분) 안정성**: 가수분해 구동력 dE_H₂S (`tools/cascade/stability_axes.py` T11 · Lee 2024 식 · 계면 반응과 같은 계산 틀 · 8월 47 종 → 91 로 확장 필요) · HSAB 정성 등급 · Zhu 2020 문헌 ΔG_hyd 대조표 (`cascade_air_axis_lit_vs_tier_v2.csv` · 문헌값 · 우리 계산 아님) · 구동력 ≠ 속도 (반응 MD 는 비싸고 MLIP 의 물 반응 검증이 따로 필요). **NCM 과 닿을 때 분해 산물 스크리닝**: Nd CEI 카드 (`cathode_cei_decomposition_estimand_2026_09_16.json` — 전압별 ① 산물 상 ② 구동력 ③ 전자 부동태화) 의 틀을 91 개에 = 위 ② + ③ 묶음 · 1단계 닫힌계 계면 표 (산물 통계 보류) 의 상위판. **권고 첫 묶음 = NCM 분해 산물 (전압별 + 부동태화) + 가수분해 구동력** — 둘 다 MP 자료 계산 · 도구 있음 · cascade 용 카드 새로 (1저자 = 사용자). → ✅ **사용자 10-15 *'ㅇㅇ 관련해서 원장에 기록해놨다가 나중에 cascade D_rel 축 끝나고 나면 같이 진행해보자'* · *'이런식으로 우리가 screening으로 할 수 있는 계산들이면 다른 축에서도 추가를 하자'*** → `D-2026-10-15-cascade-screening-axes-plan` (active · 계산 승인 아님 · 기록 `db/properties/cascade_screening_axes_plan_2026_10_15.json` — 첫 묶음 둘 + 다른 축 후보 표 + 원칙). ⏭ **v7 본 라운드 판독이 끝나면 이 계획을 꺼내 사용자와 시작** (D_rel 237 확장과 병행 여부는 그때). + 사용자 *'두개도 나중에 cascade 할때 잘 녹여내보자 ㅇㅇ'* → 기록 파일에 'BVSE · 계면 반응성 녹여낼 조건' 절 (BVSE = 정본 규약 · 수송 1차 지표 · D_rel 예측 검증 · trade-off 같이 / 계면 = 상대 전부 · 전압별 · 관점 선언 · 산물 판정 규칙과 HOLD 해제 조건을 결과 전에).
- ⚠ **웹 시험 2 개 실패 (10-15 발견 · 이번 변경 전부터 · 382 중)** — ① `test_v3_governance.py::test_kb_index_lists_only_ledger_referenced_docs`: 원장 evidence 문자열 'kb/open_items.md ⏭-4 (Li₃Nd P0-2 control · 회신 I)' 가 kb 목록에 부분 문자열로 걸린다 (HEAD 원장에 이미 있음) ② `test_webapp.py::test_recent_digests_are_on_every_litdb_surface`: 10-14 digest beutl2024 가 `litdb/comparison_vs_ours.md` 에 없다. 둘 다 손대지 않았다.
- ✅ **10-15 밤 — 사용자 9쪽 (슬림판 8장 · 9월 감사) 끝 (트랙 cascade · 1저자 = 사용자)** — 기본 설명 포맷 두 번 · 사용자 *'너무 우리만 알고 있는 단어들은 … 필드에 있는 단어로'* → 한 장 pptx 교체본 (상자 · 서식 그대로 · Carlito 로 줄 수 확인 · 사용자 판이 원본이라 빌더는 안 바꿈) · 대본 §8 말 맞춤 (76574667) · 디펜스 S8 (감사 대답 '원장' → 결과표 · 기록 · Wyckoff 질문 · 문턱 δ). ⏭ 다음 = 사용자 10쪽 (슬림판 9장 · 담금질) · 같은 옛 말 (ranking margin · readout · 237-design roster · run scope) 이 사용자 15·16쪽에 남음 → 그 쪽에서 같은 말로 · 디펜스 S14 '순위는 D_rel 과 δ 로 매깁니다' 도 그때 (10-15 결정과 어긋남).
- ✅ **10-15 밤 — 사용자 10쪽 (슬림판 9장 · 배치 표본과 MLIP 완화) 끝 (트랙 cascade · 1저자 = 사용자 · 사용자 *'이게 최종이야'*)** — 불렛 둘 (*'Substitution sites were enumerated, not assumed, so 147 compositions gave 237 candidates.'* · *'Annealing lowered every structure's energy, so results depend on the configuration used.'*) · 열지도 = 3,675 구조 전부 (Wyckoff 라벨 · `p08_structures_per_site_pair_3675_*.csv`) · 사용자 Origin 히스토그램 (693 · x 축 ΔE · 'median -811.5' · CSV `p08_anneal_energy_change_origin.csv`) · 맨 아래 줄 *'All 693 annealed structures found a lower-energy configuration (median ΔE = −0.81 eV per 52-atom cell).'* · 대본 §9 (97eea293 … 13011218) · 디펜스 S9 (3,675 = 실행 수 · 서로 다른 구조 3,660 · 693 → 690). 히스토그램 글씨 (슬라이드 약 6 pt) 는 사용자 선택으로 그대로. ⏭ 다음 = 사용자 11쪽 (슬림판 10장 · DFT 기준).
- ⚠ **10-15 밤 — cascade 설계 목록 단위가 기록과 어긋난다 (트랙 cascade · 1저자 = 사용자 · 세미나 뒤 결정)** — 비준 기록 `cascade_design_roster_amendment_2026_09_12.json` 은 '설계 = 조성 · 237' 인데, 본 배치 3,615 행을 **조성만으로 묶으면 147** 이다. 237 은 조성 + cation_site + anion_site + charge_compensation 묶음 (08-28 계약 그룹키 · 90 전구체 · 묶음마다 15–30 행) · S1 계약은 Li 24g/48h 를 못 가르므로 (Li 전체) 그 기준이면 **215**. 대표 규칙 (`D-2026-09-12-cascade-representative-selection` · '같은 조성의 배열 중 ΔE 중앙값') 과도 단위가 갈린다 — 자리 변형이 '설계' 인지 '배열' 인지. ⏭ 정정 기록 (proposed) 을 써서 사용자에게 147 · 215 · 237 중 단위를 묻는다 (봉인 기록은 안 고침). 세미나 화면은 *'237 candidate composition–site combinations'* · 대본 · 디펜스 S8 은 정정함.
- ✅ (옛 줄) 덱 다음: 8장 (감사 · 사용자 9쪽) 부터 — ✅ 에너지 항 기준 문제는 10-14 저녁 화면에 올렸다 (아래 줄).
- ✅ **10-14 19:55 — li2s 대조 B 600 K 다섯 런 끝 (트랙 li2s · ⛔ 외부 1저자 · 사용자 watch 붙여넣기 · 결과값 없음)** — gabia seed2·4·5 (9.2 · 9.1 · 9.2 h · rc 0 · 가드 0 · 큐 끝 19:47:20) · kgy seed1·3 (10.6 · 11.6 h · rc 0 · 큐 끝 13:58:38) · **공존 예외 (6) 소멸** (CLAUDE.md 갱신) · 장부 누적 등분 ≈ 73.7 / 140 GPU-h (벽시계 그대로 98.7 · 멈춤 없음) · 기록 `lpscl_glass_control_li3ps4_runlog_2026_10_05.json` `✅_완주_600K_2026_10_14`. ⏩ **③ 판독 도구 대조 모드 + 점검 목록 커밋 ✅ (10-14 · 판독 전 · 결과 미열람)** — `glass_v2_readout.py --control` (sha16 097c8a8092e011e7 · v2 함수 무변경) · 점검 목록 `lpscl_smallcell_glass_control_li3ps4_readout_checklist_2026_10_14.json` (카드 §2 18 항목 + §1 보고량 ①–④ + §5 기록 · ⏳ 둘은 인벤토리에서) · 목록을 맞추다 결과 전에 잡은 것: **p90² 창 수 오류** (400 ps = 4000 프레임을 (n−1)·dt/50 로 세면 7 창 · v2 기록 8 창 → prod_ps 기준 · CLI 와 같은 값) · 보고량 ③ 산포가 출력에 없었다 (R 집합 주 · N 집합 기록 — 카드가 집합을 안 적어 결과 전에 정함) · **대조 잡** A ↔ v2 마감 (D/중앙 어긋나면 판정 보류 · p90² 만 어긋나면 B p90² 보류) · selftest 68 · 깨기 24/24 빨강 · CLI 끝까지 rc 3/2 경로 확인 · 기록 runlog `✅_판독_도구_점검목록_2026_10_14`. ⏩ **① 인벤토리 ✅ · ② 합치기 rsync ✅ (10-14 · 결과값 없음)** — A v2 600 K msd sha16 다섯 다 10-03 과 같음 · B gabia 셋 파일 7 · 4000 프레임 · kgy → gabia `.incoming` `rsync -c` 빈 출력 (바이트 같음 · kgy 인벤토리 줄은 붙여넣기에서 잘림) · **판 설치 시각: gabia 04-23 · kgy 07-01 → A·B 사이 판 변화 없음** (카드 §1b '두 계에 같은 식') · gabia 벽시계 tsv 27.46 h → 장부 누적 등분 73.71 / 140 · 기록 runlog `✅_인벤토리_합치기_2026_10_14`. ⏩ **④ 판독 ✅ (10-14 · gabia · 7d10da8 · rc 0) — 규칙 적용 갈래 c2** (확정은 외부 1저자): A N 5/5 (대조 잡: v2 마감 D/중앙 · p90² · β 그대로 재현) · **B N 1/5** (C1 5/5 · C2 통과 seed2 · 경계 넷 β 0.820–0.873 · 미통과 0) · 골격 열 런 통과 · R 없음 · 사전 문장 '같은 게이트 · 같은 600 K 에서 B 는 과반이 통과하지 못했다 (1차 관측)'. 기록 runlog `✅_판독_2026_10_14` (+ 기록 열: 늦은 창 β A·B 5/5 띠 안 — 구제 금지 · σ 끝값 두 계 같은 크기 · STO). 원자료 회수 783c428 (D 없음). 📝 **편지 CX 초안** `kb/reviews/li2s1a_CX_prompt_li2s_glass_control_readout_2026_10_14.md` · 발송판 `kb/projects/li2s_glass_control_readout_letter_CX_send_2026_10_14.md` (Q-CX-1 c2 확정 · Q-CX-2 결과 전 선택 셋 · Q-CX-3 트랙 끝: (가) 여기서 닫기 = 제안 · (나) 'B 측정 가능 조건' 카드 하나 뒤 닫기). ⏩ **10-14 사용자 *"(나) 카드 하나 더 … 결과와 상관없이 그걸로 트랙을 닫아요. 한번 해봐"* + AskUserQuestion '지금 시작 (잠정)'** → 카드 `lpscl_smallcell_glass_control_bmeasurable_estimand_2026_10_14.json` (잠정 · 650 K 한 점 · B 먼저 · N_B ≥ 3 이면 A 650 K · 그때만 R · 어느 갈래든 트랙 마감 · 상한 66 GPU-h) · 결정 `D-2026-10-14-lpscl-smallcell-glass-control-bmeasurable` **proposed** · gabia 공존 예외 (7) `D-2026-10-14-gabia-uma-coexist-pwx-li2s-bmeas-650k` **active** ((6) superseded) · 러너 두 개 `PRESET=bmeas650` (selftest 65 · 23 · 깨기 12/12) · 감시 TT · TS · 실행 기록 `lpscl_glass_bmeas_650k_runlog_2026_10_14.json` · 편지 CX Q-CX-3 = (나). ⛔ 650 K 결과는 회신 전까지 안 연다 (v2 선례). ⏭ 발사 블록 (gabia · kgy) → 편지 CX 발송 → 회신 → 카드 개정 · 비준 → 판독 도구 온도 인자 → B 판독.
- 🧪 **10-14 저녁 — 녹는 에너지 입력 · 8장 화면 (트랙 cascade · 1저자 = 사용자 · 사용자 *"한번 해보지 뭐"* · *"이건 gabia에서 해도 될듯"* · *"mp 받고 바로 돌릴 수 있도록 코드 짜자"*)** — 카드 `db/properties/cascade_dissolution_energy_estimand_2026_10_14.json` + 결정 `D-2026-10-14-cascade-dissolution-energy` **proposed** (비준 대기 · 실행은 승인). 도구 `tools/cascade/dissolution_energy.py` (fetch · collect · combine · selftest 18 · 깨기 18 전부 실패) · 러너 `db/inputs/cascade_dissolution_2026_10_14/run_gabia.sh` (MP 받기 → 1단계 원본 수집 → 1단계와 같은 run_uma_screening.py 로 **CPU** 이완 (gabia GPU 는 pw.x ↔ UMA 규칙) → 합치기 → element_effects · 로컬 가짜 시험 끝까지 rc 0 · 거부 5 경로). 대조 잡 = canonical 재이완이 1단계 baseline 을 0.5 meV/atom 안에서 재현해야 결과를 낸다 (md5 57e24e164d1b 확인). 조성으로 센 사실 (결정적): 1단계 3,660 구성 = **1,220 칸 × x020·x050·x100 복사본** (같은 조성 · 807 칸 0.1 meV/atom 안 · 127 칸 > 1 meV/atom) · **245 칸 (20 %) 형식전하 ≠ 0** (감사 ② 의 크기 · 음이온 자리 변형 · 질화물 5 · NbCl₅ · TaCl₅) · Li₂S · LiCl 30 칸은 호스트와 같은 조성 (null 대조) → 적격 2,835 구성 · 82 전구체 · +U 혼합 표지 9 (CoO · Cr₂O₃ · CrO₃ · Fe₂O₃ · MnO · MoO₃ · NiO · V₂O₅ · WO₃). 집계 = 칸 복사본 중앙값 → 칸 최저 (결과 전 · 복사본 하나가 튀면 기준 원자당 수십 eV). 곁 수정: element_effects 가 AlI₃ 재실행 15 행을 두 번 셌고 (v23 우선으로 고침) · Li 염의 단위 수를 Li 로 셌다 (key_element 로 고침) · 데모 다시 냄. **8장 화면**: 오른쪽 아래 'Found on Oct 14 while rescoring' (감사 목록과 따로) · 콜론 문구 정리 (발견 = 문장 · 결정 = 명사구) · 상세판도 한 문단 · 두 덱 검증 통과 · 대본 · 디펜스 S7 · S8 · 스토리라인 맞춤. ⏩ **10-14 20:10 실행 끝 · 회수 6156b3e · 판독 기록 `cascade_dissolution_energy_demo_readout_2026_10_14.json`** — 게이트 G1 (기준 재현 2.4e-7 eV/atom) · G2 · G3 통과 · 82/91 전구체. **그런데 1단계 구조 위에서는 녹는 에너지가 정의되지 않는다**: 카드 규칙 (호스트 = UMA 최저) 이 H2 (comp1) 를 골랐고 구성은 H1 (canonical) 상태에서 와서 ΔE(H2) = ΔE(H1) + 24.52 eV ÷ (n·기준 원자) 정확히 (n·key 1 또는 2) · null 대조 H1 ~0 · H2 +0.4715 eV/atom · H1 호스트는 교환상 위 511 meV/atom (H2 40) · H1 기준 셀당 값 중앙 −21.6 eV = basin 간격의 88 % (부피 · 교환상 원자 수로 설명 안 됨). 순위 · element_effects 데모 결과 읽지 않는다. ⏭ 사용자 결정: 2단계 전에 카드에 null 대조 게이트 (≤ 5 meV/atom) · 호스트 = 같은 출발 상태 를 더할지 · 카드 비준 여부. 감시 = `db/inputs/cascade_dissolution_2026_10_14/watch.sh` (도는 worktree 를 건드리지 않게 `git show` 로 /data/work/watch_diss1014.sh 에 꺼내 `watch -n 30` · 이완 시작/끝 · 대조 잡 기준값 · 어림 끝 시각).
- 🧠 **10-14 저녁 — 원소 효과 분석 틀 (트랙 cascade · 1저자 = 사용자 · 사용자 *"잘못된 구조여도 저걸 적용하는 코드는 정립할 수 있잖아 지금"*)** — `tools/cascade/element_effects.py` (numpy 만 · selftest 31 · 일부러 깬 24 개 전부 빨간불 (몇 개는 멈춤으로)): ① 라벨 관문 (잡음비 · 음이온족 R² · 구성 탐침 = 뺀 Li 수 · 바뀐 원자 수와 순위 상관) ② 양이온 + 음이온 가법 효과 (구성 부트스트랩 5–95 % · 양이온은 두 족 이상만) ③ 원소 특징 12 개 ridge · 양이온 통째 빼기 · 음이온족 통째 빼기 · 무작위 5 겹 · 라벨 섞기 p · 상위 10 농축 ④ 녹아 들어가는 에너지 (교환상 Li₂S · LiCl · Li₃PS₄ 로 조성 정확히 닫음 · 같은 모델 에너지 JSON 이 들어오면 계산). `--label_csv` 로 2단계 라벨 (D_rel · 녹는 에너지) 을 바꿔 끼운다 — 후보 ~40 이면 `--features` 로 ≤ 8 개 (n/5 · 안 고르면 거부) · 구조 특징은 `--features_csv`. **데모 (인용 금지)** `db/raw/cascade_element_effects_demo_2026_10_14/` (READING.md = 해석): de 는 잘 맞지만 (양이온 빼기 Q² 0.63) 상위 계수가 화학식 비 · 구성 순위가 뺀 Li 수와 ρ 0.49 → 에너지 기준 문제의 증거 · 차단 비율은 음이온족 빼기 −0.34 (정의가 외래 원자 수) · E 는 관문 탈락 (잡음비 0.95 · 복사본 따로 세면 1.59) · 계면 Δ 는 잡음 없지만 원소 특징으로 예측 안 됨 (Q² < 0 · p 0.99 — 생성상 목록 문제). ⏭ 다음 = 녹는 에너지 입력 (전구체 91 + LiCl MP 구조 → 같은 UMA 이완 · 호스트 e_host) — 보고량 카드 먼저 · 사용자 진행 결정 대기.
- 🧪 **Nd/O-LPSCl1.6 '안정한가' (트랙 CEI/Nd · ⛔ 1저자 = 실험 쪽 박재현 · 사용자 10-14 *"잠시 Nd로 와야 될거 같에 … 1저자가 이 물질이 안정한지를 보고 싶어하는거 같거든"* · 카톡 4 줄 = 'Nd/O 치환이 전자 배치를 바꾼다 · Nd–S·P–O 에서 음이온에 전자 더 · 부피 아닌 밀도 · 전기화학 아님 · 이온결합보다 전자 배치')** — 사용자 질문 둘: *"elf 로 뭔갈 보고 싶어 하는거 같은데 볼 수 있나"* · *"nd 가 계산값도 안정하게 나올지"*.
  · 기록 대조 (조사 에이전트 + 원장 확인): **Rietveld 는 Nd 를 P 자리 (4b · 점유 0.02 · P 0.98 · O 16e 0.0075 · 불확도 없음 · Nd 가 P 열변위 공유)** 에 둔다 (`db/structures/ndo_lpscl16_rietveld_2026_09_07/00_SOURCE_Rietveld_NdO_LPSCl1.6.cif`). 우리 6월 DFT 는 Li 자리 (Track 1 · 120 원자 · x 0.20). Nd@P 대 Nd@Li 로 실제 잰 것 = UMA 같은 조성 교환 부호뿐 (Li 자리 우세 · `site_preference_raw_78.csv` · antisite 벌점 포함). ⛔ kb 세 곳의 'cfg23 = Nd@P · 1.633 eV/cell' 은 O 자리 비교의 오표기였다 → 정정 줄 + `HZ-nd-site-cfg23-mislabeled` (BLOCKED). Rietveld 셀 (n4fu/n5fu · Nd@P x 0.40–0.50) 은 UMA 어닐 뒤 Nd 가 6 배위 NdS₅Cl 로 바뀌어 'P 자리 이름표만' 남는다 (`ndo_lpscl16_n5fu_icohp_2026_09_10.json`). 6월 Nd–S ICOHP 는 PP 탓 (BLOCKED · 새 PP 로 약 8 배) — 6월 ELF 도 같은 계산이라 Nd 주변은 못 믿는다. 도핑 셀 hull 위 에너지 · 결함 형성에너지 · 고용 한계 = **아무도 안 계산** (조성 수준 MP hull 만).
  · ⚠ 내가 10-14 에 사용자에게 'UMA 342 배치에서 Nd@Li 가 Nd@P 보다 1.633 eV/셀 낮다' 고 말한 것은 틀렸다 (위 오표기를 원장 대조 없이 옮김) — 같은 답에서 정정했다.
  · 제안 (잠정 · 1저자 동의 전): ① 보고량 카드 §1–3 먼저 — 닫힌계 자리 비교 (Y 선례 `y_site_preference_dft_2026_09_07.json` 의 조성 균형 QE · 새 Nd PP · 저장소 조건부) + 도핑 전 대비 hull 위 에너지 증가 · 'Nd@P 불리' 로 나올 때 쓸 문장을 결과 전에 ② GPU 로 계산 ③ 그 뒤 ELF · Bader · Δρ (도핑 전과 같은 설정). 1저자에게 물을 것: Rietveld 에서 Nd 를 4b 로 둔 근거 (Li 자리 모델과 R 대조) · '안정' 의 뜻.
  · ▶ **10-14 사용자 *"1,2,3,4를 해보자"* (실행 승인 · GPU 자리 = *'kgy 지금'*)** — ① 카드 `db/properties/ndo_lpscl16_site_stability_estimand_2026_10_14.json` + 결정 `D-2026-10-14-ndo-site-stability-estimand` **proposed** (Q1 ΔG_site 조성 균형 · Q2 닫힌계 분해 구동력 · Q3 Bader/ELF/Δρ 묘사 · G1–G6 · 허용/금지 결과 전 고정 · §6 설정 미기입 = 비준 전 조건) ② 후보 23 개 `db/inputs/ndo_site_2026_10_14/` (M_P 10 · M_Li 10 · host 3 · Rietveld 5 f.u. 같은 격자 · 형식전하 Ewald 같은 예산 · `make_candidates.py` 결정적 재생성) ③ kgy 실행기 `run_uma_kgy.sh` (UMA 500 K × 20 ps + 이완 · VRAM ≥ 4000 MiB · 감시 `~/w_ndsite_uma.sh`) — **사용자 실행 대기**. 다음: 결과 → 모델별 상위 3 → DFT 단일점 (kgy · 같은 nd_scf 설정) + Li₂S · Li₃PS₄ (MP 바닥 다형 · gabia MP 키로 받기) → Q1 · 그 다음 Q3.
  · 🔎 **10-14 곁가지 — B₂O₃ 의 B 자리 (트랙 우리 DFT · 사용자)**: 'cascade 말고 B 가 Li 보다 P 를 선호한다' 는 계산은 **찾지 못했다** — repo · gabia b2o3md · KISTI 백업 A/B 를 봤다 (안 본 곳과 근거는 `kb/results/site_preference_findings_2026_06_19.md` 2026-10-14 줄). 있는 것은 cascade UMA 교환 (x 따라 뒤집힘) 과 반경 필터가 정한 P_4b 챔피언뿐. 확정하려면 Nd 와 같은 조성 균형 DFT (B@P 대 B@Li) — 제안만 · Nd 가 먼저.
  · 🧪 **10-14 B · Nd 정본 LPSCl1.6 10 f.u. UMA 짝 (사용자 *"빠르게 uma로 screening 해봐도 돼 nd 때처럼"* · *"5fu 기존에 있는거에 · 10fu · nd2o3가 들어가야되니까 2개 3개씩"*)** — 카드 `db/properties/b2o3_site_screen_estimand_2026_10_14.json` + 결정 `D-2026-10-14-b2o3-site-screen` **proposed** (우리 DFT · 1저자 = 사용자 비준 대기) · Nd 카드에 보조 host modelc10 (결과 전). 후보 `db/inputs/{b2o3,ndo}_site_2026_10_14/candidates_modelc10/` (각 M@P 6 · M@Li 6 · host 1 · 같은 시드 = 같은 자리 배치 · Cl 배열 고정). kgy Nd Rietveld 어닐 **10-14 13:32 진행 중** (사용자 watch). modelc10 25 개는 `SESSION=site10_uma WAIT_FOR=ndsite_uma` 로 그 뒤에 줄 선다 (실행기 일반화 · 시험: 줄 섬 · 해시 · 개수 음성). **13:39 두 세션 다 살아 있음** (site10_uma 는 줄 섬). 기준상 Li₃PS₄ 받음 → `db/structures/li3ps4_mp-985583.cif` (MP Pnma · E_hull 0 · 다른 다형 I-42m +0.0074 · Pnma +0.0138 eV/atom). 실행기에 `--refs` (Li₂S · Li₃PS₄ 를 후보와 같은 run_anneal.py 로 **이완만** · 후보 쪽 소스와 바이트 비교 · 실패하면 저장소 항을 안 찍음) · `--watch-only` (감시가 구조 폴더를 본다 — 옛 감시는 2 개마다 쓰는 json 만 봐서 첫 두 구조 동안 진행이 안 보였다) 추가 · 로컬 LJ 시험 (성공 · 이어서 · 코드 다름 8 · CIF 없음 7 · VRAM 3 · 실패 10 · 미수렴 10). 다형 재확인 게이트 (Nd G7 · B G4 · 문턱 ± 0.11 eV/도펀트) 를 결과 전에 넣었다. ✅ **14:01 kgy `--refs` 끝** — Li₂S · Li₃PS₄ 둘 다 수렴 (3 · 26 걸음 · 부피 MP 대비 +0.34 · +1.74 %) · 저장소 항 기록 `db/properties/site_refs_uma_li2s_li3ps4_2026_10_14.json` (UMA 내부 값 · 인용 금지). ΔG 계산기 `db/inputs/ndo_site_2026_10_14/site_dg.py` (조성차를 Li₂S/Li₃PS₄ 로 정확히 닫음 · 오류 · 미수렴 · 개수 · 조성 이상이면 ΔG 안 냄 · 다형 재확인 표지 · selftest 17 + 일부러 깬 7 개 다 잡힘 (하나는 멈춤으로) · 실제 후보 파일 이름 · 조성으로 시험). **14:36 속도**: ndsite 1/23 끝 · host_01 MD 1 ps — 구조당 ≈ 1 시간 (62 원자 · 3090 을 cascade v7 · li2s 600 K 와 나눠 씀 · 작은 셀이 시분할에 특히 손해) → ndsite 끝 ≈ 10-15 낮 · site10 (120–128 원자 · 25) 은 그 뒤 1.5–2 일 어림. 감시 고침: 줄 서기 없이 띄운 런을 '아직 시작 전' 으로 찍던 판정 (로그 '시작' 줄만 봄 → 구조 폴더도 봄) · MD 속도 · 구조당 평균 · 어림 끝 줄 추가 (stat %W 못 읽으면 건너뜀). **14:4x kgy 확인 (읽기만)**: 어닐 PID 1070353 GPU 위 (/dev/nvidia fd 26 · CPU 100 % · 경과 1:17:42) · 같이 도는 GPU 잡 = cascade v7 (PID 773297 · 15:12:49) · MPM payload `mpm_webapp_payload.py` (PID 1091358 · 21 분 · GPU 여부 모름) · ⚠ **li2s 600 K kgy 프로세스가 없다** (seed1 10-13 15:45 발사 · 러너는 seed1 → seed3 직렬 — 끝났거나 seed3 가 안 떴을 수 있음 · 외부 1저자 트랙 · 사용자 확인 대기). 줄이는 방법은 사용자 결정 대기 (① 그대로 ② site10 을 V100 으로 — 비어 있고 UMA env 살아 있으면 ③ cascade v7 잠깐 정지 — 사용자 트랙 · li2s 는 외부 1저자라 제안 안 함 · 20 ps 단축은 권고 안 함). ⏭ ndsite_uma 가 끝나면 (감시에 `끝 rc=0`) kgy 에서 site_dg.py → 모델별 최저 · ΔG_site(UMA) · Nd 상위 3 → DFT 단일점 입력.
  · ✅ **10-15 09:23 — Nd Rietveld UMA 어닐 23 / 23 끝 → ΔG_site(UMA) 판독 (트랙 CEI/Nd · 1저자 = 실험 쪽 · 사용자 실행 승인 · 잠정)** — kgy 18.6 h · 23 개 전부 수렴 · 개수·조성·조성차 (8 Li₂S − 2 Li₃PS₄) 게이트 통과 · site_dg selftest 17/17 · 모델별 상위 3 = DFT 단일점 후보 (M@P MP_07·09·00 · M@Li MLi_03·04·05) · UMA 부호는 카드의 사전 기대와 같은 방향 (판정 아님 · 값은 `db/properties/ndo_site_uma_rietveld_readout_2026_10_15.json` 에만 · UMA 내부 · 인용 금지). ✅ ① 회수 38197e6 (해시 30/30) ✅ ② DFT 입력 8 (`db/inputs/ndo_site_dft_2026_10_15/` · `make_inputs.py` 가 카드 §6 을 읽어 쓴다 · selftest 13 · 변이 4/4 빨강 · ⚠ 생성기 `generate_dft_inputs.PSEUDOS` 의 Nd 기본값은 4f-원자가 z=14 — 카드 PP 로 덮고 대조한다 · 기준상 vc-relax 는 `run_force_check_scf.sh` 완료 판정에 bfgs 수렴 + 최종 scf 를 더함 · selftest 11 · 변이 3/3 빨강) ✅ ③ GPU 자리 = kgy · site10_uma 뒤 자동 (사용자 10-15 · 실행 기록 `db/properties/ndo_site_dft_runlog_2026_10_15.json` · 기준상 vc-relax 이유도 거기) ✅ ④ 발사 10-15 10:08:47 (kgy tmux `ndsite_dft` · site10_uma 끝나면 자동 시작 · 점검: nd_scf 와 설정 같음 (mixing_ndim 8 = 기본값) · DRY_RUN 8 점) ✅ ⑤ 판독 도구 결과 전 커밋 (`site_dg.py --qe` · selftest 32 · 변이 6/6 · G4 k = 3 3 1 정의) · ⏭ 8 점 끝 → `--qe` 판독 → G4 탐침 · G3 (고정셀 + EOS) · G7 → §5 문장 → 1저자 동의.

### ⏭-NOW-z13. 2026-10-13 — 세미나 금요일로 · 덱 장별 확정 · 원격 상태 · li2s 600 K 발사 · litdb 병합 · 🔔 결정 3 건

- 📅 **연구세미나가 금 10-16 으로 미뤄졌다** (사용자 10-13 *'금요일로 미뤄져서 여유롭게'*). 표지 날짜를 October 16, 2026 으로 바꿨다 (빌더 · 두 덱). 파일 이름의 `2026_10_13` 은 경로라 그대로 둔다.
- 🎤 **슬림판 장별 확정 (트랙 cascade · 1저자 = 사용자)** — 2 · 3 · 4 · 5 · 6장 ✅ (대본 머리 🗂 표에 커밋). 5장 표는 **다섯 논문을 원문과 하나씩 대조**해 고쳤다:
  Miara n 45 → **128** ('via Anderson' 과 Anderson 참고문헌 뺌 · 45 는 Miara 원문에 없는 Anderson 의 인용 수 · Miara digest 새로 `litdb/papers/miara2015_llzo_cation_dopants_cathode_interphases.md`) ·
  Lee 칸 *P-site cations and halides* · 첫 bullet 에서 'one or two' 뺌 · 둘째 bullet *adds its cation and anion together, in its formula ratio* · 기계 축 칸에서 'gate' 뺌.
  Xiao digest 의 '폴리음이온 최다' 정정 (Table 1: 불화물 79 > 폴리음이온 66). 6장은 08-18 표로 되돌리고 셋째 열을 *anion vs host* 로 (Al · Li · Mg 는 일곱 족 모두 — 원장 실측).
  장 제목은 08-18 순서 (Introduction → Results & Discussion) 로 되돌렸다. 새 덱 규칙 셋 (콜론 문장 · 'gate' · 장 제목 순서) 은 CLAUDE.md 슬라이드 영어 규칙에 있다.
- ⏭ 덱 다음: 7장 (사용자 8쪽 · 1단계 계산 범위 막대) 부터 — 대본 7장은 옛 단계 표 기준이라 새로 쓴다. 발표 전날 13 · 15장 진행 숫자 갱신 (지금 14/40 · 124.70 GPU-h) · 마지막에 대본 한 파일 + 슬라이드 노트.
- 🛰 **원격 10-13 14:23 (사용자 붙여넣기)** —
  · kgy cascade v7 본 라운드: 14 / 40 · 124.70 / 461.4 GPU-h · H 런 진행 (165.5 / 405 ps). ⚠ **재부팅 (10-12) 뒤 런이 약 1.54 배 느리다** (≈ 52.7 → 34 ps/h · GPU 메모리는 우리 MD 하나뿐) — 유력 원인 = 재부팅과 함께 뜬 **Unity 프로세스 둘 (사용자 esp · CPU 239 % · 227 %)** 이 GPU · CPU 를 같이 쓰는 것 (가설 · 프로세스별 GPU 는 아직 못 봄 · GPU 자체는 전력 상한 만부하로 보통) — 남의 프로세스라 끄지 않는다 · 사람이 정한다 ·
    지금 속도면 끝 어림 10-26 무렵 (⏭ 판독 뒤 → `D-2026-10-15-cascade-screening-axes-plan` 를 사용자와 시작) (watch 의 10-22 는 빠른 런이 섞인 평균) · 상한 안 (432.8 ≤ 461.4). 읽기만 하는 확인 블록을 줬다 · 기록 `cascade_v7_main_runlog_2026_10_07.json` `관측_2026_10_13_1423`.
  · gabia: Li₃Nd r2 restart BFGS 70 · force 0.0308 (14:22) · 탄성 modelc_2x 는 12 점 중 9 점 끝 · **13_m 은 BFGS 171 에서 EXIT 로 세운 것** (watch 가 '끝' 으로 보여 주지만 수렴 아님 — 10-11 결정) · 12_± 는 아직 · r2 가 끝나면 탄성 재개.
  · li2s 대조 B 담금질: gabia seed3·4·5 · kgy seed1·2 **회수 끝 (10-12 · faa6dac · e9b0386 · 해시 통과)** — gabia watch 의 '다음: 회수' 줄은 10-11 끝 메시지가 남은 것. gabia 옛 업로드 worktree `/data/work/wt_li2sB_up_1012` ✅ 10-13 정리 (트리가 원격과 같음 · 변경 0).
- 🧪 **li2s 대조 B 600 K 본 런 발사 (트랙 li2s · ⛔ 외부 1저자 · 사용자 실행 승인)** — kgy seed1 **15:45:41** (PID 635293 · cascade v7 옆 · 포장 `run_600k_kgy.sh`) · gabia seed2 **16:19:56** (PID 4000951 · 공존 예외 (6) · Li₃Nd r2 옆 · 러너 sha16 b583163815af45c8 — 비준 원문의 23b8fd45aafbeb31 과 다른 것은 selftest 고침 `⚠_gabia_selftest_실패_고침_2026_10_13`). 남은 순서 gabia seed4 → seed5 · kgy seed3. 감시 `w_li3ps4_600k_g.sh` · `w_li3ps4_600k_k.sh` (`--loop 300`). 기록 `lpscl_glass_control_li3ps4_runlog_2026_10_05.json` (`발사_600K_2026_10_13` · `✅_gabia_발사_2026_10_13`).
  ⚠ 기계별 fairchem·ase 판이 다르다 (gabia 2.19.0 / 3.28.0 · kgy 2.21.0 / 3.29.0 · torch 같음) — B 담금질이 기계별로 갈린 것의 후보 하나 (판정 아님 · 원인 미분류). ⏭ 두 기계 dist-info 설치 시각 확인 (읽기만) → `⚠_기계별_판_차이_2026_10_13` 에 적고 다음 편지에 더한다.
- 📚 **litdb 세미나 논문 여섯 편 병합 (0efb243)** — zhang2026 · feng2020 · wang2020 · yuan2026 · nisar2021 · zhou2026 §22 → INDEX · comparison (§A-W · J-61 · J-62). 도구 쪽 남은 것 (사용자 결정 전): 웹앱 `figref.js` 가 `<code>` 안의 그림 표기를 링크하지 않는다 (기존 digest 대부분) · `extract_figures.py` 쪽넘김 캡션 · 하이픈 번호 (`Fig. 3-1.`) · INDEX ✅ 표 중간 빈 줄 15 개 (그 아래 101 행이 표로 안 그려질 수 있다 · 칸 수가 2–20 칸으로 제각각이라 기계적으로 못 붙인다).
- ✅ 용훈 포메이션 · **①② ✅ 처리 (10-14 사용자 *"권고대로 하고"*) · ③ ✅ 처리 12-06 (⏹ 마감 — 모든 온도 '못 함' · `db/properties/li_tetra_site_occupancy_closed_2026_12_06.json`) = 정식 분석 (트랙 우리 DFT 기준선 · 1저자 = 사용자 · 통지할 제3자 없음 · 사용자 10-13 *"이거 기억을 해둬요"*)** — 세미나 논문 Feng 2020 · Wang 2020 digest 가 드러낸 우리 기록 세 건. **결정 전이다 — 파일은 안 고쳤다.** 근거 `litdb/papers/feng2020_li_deficient_argyrodite_cl_disorder.md` §7d · `litdb/comparison_vs_ours.md` §A 정정 후보 행 · §A-W 긴장 1건. ⏩ **11-26**: 사용자 *'권고대로 하고'* — ③ 은 **B 자리 DFT 예약 (11-28/29) 이 끝난 뒤** 한다 (보고량 카드 §1–3 부터 · site-analysis ≥ 1.10 판 고정 · 별도 env · 음성 시험 먼저). ⏩ **11-30**: 용훈 포메이션에서 '시작 조건 채워짐' 을 보고 → 사용자 *'일단 가지고 있어봐 · 나중에 처리하고'* — 보류 유지 (복귀 시점 · kgy 접속과 같이). ⏩ **12-01**: 사용자 *'이건 kgy에서 진행하자 md 잖아'* → 보고량 카드 초안 `db/properties/li_tetra_site_occupancy_estimand_2026_12_01.json` (proposed · Morgan 형 0–5 + 24g 근방 · comp1 새 MD 9 런 (kgy) + modelc 기존 궤적 9 (gabia → kgy) · site-analysis 1.11.0 · G0–G6) · 빈 음이온 틀 기하 확인 (점유 아님): comp1 사면체 136 ✓ · 형 2 · 5 는 꼭짓점 묶음이 같아 공유면 규칙으로 48 · 48 · modelc 실제 구조 Delaunay 127 ≠ 170 → 이상 틀로 만든다 · ✅ **12-01 비준** (사용자 '비준 — 카드 그대로' · `D-2026-12-01-li-tetra-site-occupancy` active) · ⏭ 도구 `tools/ionic/tetra_site_occupancy.py` + selftest (여기서 · 결과 전 커밋) · 러너에 comp1 한 줄 → kgy 블록 0 (env · selftest · modelc 궤적 받기) → 블록 1 (comp1 600 K 3 런).
  ① **"modelc 4d anti-site 12.5 % (1/8)"** — `kb/results/lpscl_structural_analysis_v3.md` 가 Cl 자리를 Li 배위수 (Z(Li) ≥ 5 → 4a · < 5 → 4d) 로 가른 산물로 보인다. P 배위 기하 (4d = P 4 개 사면체 · 4a = P 6 개 팔면체) 로 세면 4d 5 자리 중 Cl 3 (60 %) · Cl 8 개 중 3 개가 4d (37.5 %) · 4a 의 S 0 — 화학량론이 강제한 최소 혼합이다 (`db/compositions/modelc_v3.json` 은 이미 37.5 % 로 적는다). 걸린 곳: 그 문서 (91 · 92 · 97 · 235 · 490 행) · `kb/results/lpscl_vs_lpscl16_FULL_report_2026_06_17.md:44` · `kb/results/paper_figure_plan_v3.md:140` · `kb/papers/lpscl_vs_lpscl16_seminar_v1.md:598` · `kb/results/ionic_cage_descriptors_comp1_modelc.md` · ⚠ `db/properties/bonds.json:407` 의 headline (4d-Cl 이 4a-Cl 보다 Li–Cl 결합 40 % 강하다 · 1/8) 은 같은 분류기 위에 서 있다 → 고칠 때 어느 Cl 이 4d 냐부터 다시 가른다. 금요일 덱 (10-16) 에는 없다 (10-13 rg). **권고: 원문은 두고 정정 주석을 단다 · bonds.json 은 자리를 다시 가른 뒤 headline 을 다시 판정한다.** ✅ 10-14 — 다섯 문서 머리에 정정 주석 · `bonds.json` 에 `⛔_정정_2026_10_14` (headline 재판정 대기).
  ② **`db/properties/comp2_md_arrhenius.json:82` 의 `physics_verdict`** *"VACANCY is the robust conductivity lever"* — comp1 → modelc 쌍은 공공 · Cl 양 · 4d-Cl (0 → 60 %) 이 한꺼번에 바뀌어 공공 효과만 못 가른다 (Wang 2020 은 x 와 4d-Br 이 같이 움직여 반대쪽에서 같은 교락 · Feng 원문도 둘을 "완전히 분리하기 어렵다"). 같은 방향의 과잉 서술: `litdb/papers/he2023_halogen_chemistry_solid_electrolytes.md:486` ("에너지 지형이지 Li 결핍이 아니다" — Feng 원문보다 세다). 같은 문장의 'sigma300 ~4x comp1' 은 단일시드 사다리이고 (문장 스스로 적는다) comp1 Ea 는 HOLD (`HZ-comp1-Ea-diffusive-gate`) 다. 이 파일을 가리키는 곳: `canonical_registry.json` · `md_protocol_generations.json` · `kb/concepts/ordered_vs_disordered.md` · `kb/methodology/computational_methods_canonical.md`. **권고: "공공과 4d-Cl 둘 다 레버이고, 우리 데이터로는 우열을 못 가린다" 로 고친다.** ✅ 10-14 — physics_verdict 첫 구절 교체 (옛 문장 = `physics_verdict_superseded_2026_10_14`) · he2023 digest 정정 주석.
  ③ **Li 의 24g / 48h 체류 분율** — Feng (⁶Li NMR · DFT) 과 Wang (24g 점유) 이 기전으로 내세우는 양을 우리 MD 궤적에서 직접 센다 (새 계산 0 · 분석만). 새 물리량이라 **보고량 카드 §1–3 부터** 쓴다 (24g / 48h 판정 기하 · 문턱 · 온도 · 시드 집계). 도구는 `tools/ionic/aimd_jump_stats.py` (궤적 · 자유 음이온 중심 기준 hop) 를 넓히는 것이 먼저다. **권고: 세미나 (10-16) 뒤에 한다.**
    ↳ 🔧 **10-14 도구 후보 = `site-analysis` ≥ 1.10.0** (bjmorgan · MIT · 사용자가 붙여 준 GitHub 인사이트 요약 + PyPI 메타데이터 확인) — [Morgan21] 이 argyrodite 의 48h (type 5) · 24g (공유면) 배정에 쓴 바로 그 도구다 (`litdb/papers/morgan2021_anion_disorder_superionic_mechanism_li6ps5x.md`). 1.10.0 (10-12) 이 **비직교 셀의 주기경계 거리** · 기준 구조와 궤적의 원점 차이 정렬을 고쳤다 → 우리 modelc 셀은 **60° 비직교 (1×1×5)** 라 그 전 판이면 거리가 틀린다 ⇒ **≥ 1.10 필수 · 판 고정** (관리자 보고상 예제 배정 4.4 % 가 판에 따라 바뀐다). ⚠ **Python ≥ 3.12** 라 uma env (3.11) 에 못 깐다 → 분석용 env 를 따로 둔다. 이동 사건 추출 (#94) 은 다음 릴리스. 카드에 적을 것: 판 · 자리 정의 (이상 구조의 다면체) · 미배정 프레임 처리 · 저장 간격 (사이 숨은 hop 은 못 본다). 음성 시험 = 공개 Li₆PS₅Cl 궤적 하나를 1.9 / 1.10 으로 비교 + 원점 이동 · 원자 순서 바꿔도 점유율 · 체류시간 · hop 수가 같은가 (자리 반경 · 전이 조건 고정).
    ↳ ✅ **10-14 사용자 *"권고대로 하고"*** — 정식 분석 도구 = site-analysis ≥ 1.10 (판 고정 · 별도 env · 음성 시험 먼저) · 세미나 뒤. **빠른 보기 (탐색 · 보고량 아님)** = `tools/ionic/cage_jump_descriptors.py --li_sites` (가장 가까운 음이온 4 개 사면체의 무게중심 좌표 λ_min · 27 이웃상 최소상 — 반올림만 쓰면 60° 셀에서 틀린다 · selftest 음성 포함 · 변이 둘 잡음): 0 K 완화 구조 comp1 24/24 사면체 안 (λ_min 0.14–0.16) · modelc 25/27 안 · **2/27 면 위 (λ_min ≈ 0, 24g 형)** · τ 0.15 는 comp1 의 48h 를 자르므로 τ ≤ 0.10 으로 본다. MD (gabia `modelc_full` T600 · comp1 T600) 는 사용자 실행 대기.
    ↳ 🛰 **10-14 gabia MD 빠른 보기 (탐색 · 보고량 아님)** — `modelc_full/d0.00_cfg0/T600/traj.xyz` 400 프레임 (5 개마다) · Li 27: λ_min p10 / p50 / p90 = 0.002 / 0.124 / 0.197 · 면 위 (τ 0.05) 21 % · (τ 0.10) 39 % · 사면체 밖 (< 0) 10 % — 0 K 의 7 % 보다 훨씬 많고, 분포가 끊김 없이 이어져 두 상태 몫은 문턱에 달렸다 (정식 분석은 체류 조건으로 지나가는 것과 머무는 것을 갈라야 한다 — site-analysis). comp1 은 `find … -name traj.xyz -path '*600*'` 가 못 찾았다 → 파일 이름 확인 대기. ⚠ 기록상 프레임이 남은 comp1 궤적이 없을 수 있다고 봤다 (`run_comp1_seeds.sh` 는 프레임을 안 남김 · synthesis 문서 "4fu 궤적 cleaned" · 셀 확대 사다리 미실행) → **10-14 gabia 전수 find (`/data/work` · `/root` · 경로에 comp1 · 1 MB 초과) 가 찾았다**: `/data/work/runs/mlmd_4fu_comp1/T{600,800,1000}/md_T{T}.traj` (ASE 바이너리 · 각 5.0 MB · = `li_transport.json` comp1 4fu 정본 런 경로) · xyz 후보 0. synthesis 문서의 "cleaned" 에 정정 줄을 달았다. **10-14 comp1 결과 (탐색 · 보고량 아님)**: `md_T600.traj` 1101 프레임 · 0.1 ps 간격 · 0–110 ps = **평형 10 ps 포함** (`md_T600.log` 시간 열) → ASE 로 extxyz 변환 · 0.5 ps 간격 (modelc 와 같음) · 생산 구간만 (앞 100 버림) 201 프레임 × Li 24: λ_min p10 / p50 / p90 = 0.001 / 0.117 / 0.192 · 면 위 τ 0.05 **23.1 %** · τ 0.10 **42.1 %** · 밖 9.8 % (평형 포함 전체 22.7 / 42.2 / 9.6 — 차이 없음). **modelc (20.7 / 39.0 / 9.7) 와 같다** (⚠ 아래 🔁 에서 정정 — 시드 · 블록 오차를 달고 보니 τ 0.05 의 2.2 %p 는 잡음보다 크다) — 2–3 %p 차이는 오차막대 없이는 같다고 읽고, 방향도 '조성이 24g 를 늘린다' 의 반대다. 미리 정한 읽기대로 ⇒ 600 K 프레임 단위 면 쪽 비율은 **열 번짐이 지배**하고 0 K 의 조성 차이 (modelc 2/27 면 위 · comp1 0/24) 가 안 보인다. ⛔ 이걸로 '우리 MD 가 24g 증가를 보인다 / 안 보인다' 어느 쪽도 쓰지 않는다 (단일 시드 · 프레임 단위 · 체류 조건 없음 · 점유율이 아니다). 정식 분석 카드 §1–3 에 넣을 것: 체류 조건 (site-analysis) · 시간 평균 Li 밀도의 24g / 48h 몫 (Wang 의 회절 점유에 가까운 양 · `tools/ionic/li_density_cube.py` 가 있다) · 열 번짐이 작은 낮은 온도.
    ↳ 🔁 **10-14 사용자 *"시드 여러개인 다른걸로도"*** — 시드 확장 (여전히 탐색). **modelc 600 K 궤적**: gabia `modelc_full` + `/data/work/runs/highT_reseed_traj` s2·s3·s4 (`md_run_ledger.json` locations) + 백업 B `modelC_v3/aimd/T600` (PMF 원본). **comp1**: 시드 러너 `run_comp1_seeds.sh` 에 `--save_traj` 가 없어 s2·s3 은 MSD 만 남았다 (gabia find 로도 확인) → 프레임 있는 것 = 정본 4fu 1 + 백업 A `md_results/ToBeDelete_md_600K{,_v2}` (52 · 416 원자 · a = 10.12 Å — 정본 10.0551 과 다르다 · 원장 `A-comp1-supercell-md` = reference · 08-20 밴 해제) + 백업 B `comp1_v3/disorder_diffusion` (내용 미확인 · 사용자 *"D:\v100, kisti 백업\runs 여기"*). `comp1_v3/aimd_5fu` 는 인공 5 f.u. 셀이라 자리 분석에서 뺀다. 도구에 `--blocks` (연속 시간 블록 산포 = 오차의 바닥) · 파일 간 산포 줄을 달았다 (2656d73). **10-14 결과 (탐색 · 보고량 아님)**: modelc 600 K 5 런 (gabia 4 + 백업 B 1) 면 위 τ 0.05 **0.209 ± 0.004** (런 간 SD) · τ 0.10 0.390 ± 0.005 · 밖 0.102 ± 0.003 — 옛 런 (백업 B 0.215) 도 새 런과 같고, 런마다 블록 SE 0.003–0.007 ≈ 런 간 SD → 이 양에서는 블록 SE 가 시드 오차의 쓸 만한 대용이다. comp1 정본 0.231 ± 0.004 (블록 SE) · 0.421 ± 0.011 · 0.098 ± 0.003 → modelc 보다 **+2.2 %p (z ≈ 5) · +3.1 %p (z ≈ 3)** · 밖은 같다 ⇒ 앞 줄의 '같다' 를 정정: 프레임 단위 면 쪽 비율은 **comp1 이 조금 높다** (방향은 여전히 'Cl 이 많으면 24g 가 는다' 의 반대 · comp1 은 런 1 개). comp1 백업 A (a = 10.12 Å): 52 원자 0.318 ± 0.027 (블록 SD 0.054 = 다른 런의 약 7 배 → 정상상태가 아니다) · 416 원자 0.360 ± 0.006 · 밖 0.203 / 0.245 (정본의 2.1–2.5 배) → 정본보다 +9–13 %p = 시드 잡음이 아니라 **다른 설정** (격자 · 음이온 배열? · 퍼텐셜? · 열욕?) ⇒ 정본 시드로 섞지 않는다 · 진단 (Cl 4a/4d · 온도 · 시간 순 블록) 대기. 백업 B 에는 `disorder_diffusion` 궤적이 없다 (WSL 목록 실측 · 1 MB 넘는 xyz/traj 0) · `aimd_5fu` 는 버리는 값 (사용자 10-14). ⛔ 어느 것도 점유율이 아니다.
    ↳ 🧪 **10-14 백업 A 진단 (탐색 · 사용자 Nd 전환으로 보류)** — 파일 셀이 **정육면체가 아니다** (10.12 Å · 84.283 / 95.717 / 95.717° · 52 · 416 원자 같음). 그 셀로 읽으면 자유 S 가 52 원자 9 (기대 4) · 416 원자 64 (기대 32) → PS4 결합이 끊겨 보인다 ⇒ **셀–좌표 불일치 의심** (08-20 '밴 해제' 근거는 MSD 사이드카뿐이었다 — 구조는 안 봤다). 같은 셀로 본 Cl 4a/4d (52: 4d 4/4 · 416: 19/32) 도 그래서 아직 못 믿는다. 52 원자 런은 시간 순 블록 8 개에서 면 위 0.403 → 0.264 · 밖 0.288 → 0.134 로 계속 준다 (정상상태 아님). 판별 스크립트 = 파일 셀 vs 같은 변의 정육면체로 PS4 온전성 (처음 · 가운데 · 끝) · 자유 음이온 · Cl 4a/4d · λ — 가짜 셋 (정상 · 불일치 · 동등 비직교 셀) 으로 가름 확인 (세션 scratchpad `diag/c1_cellcheck.py` · 대화 기록에 전문). 돌아오면 gabia 에서 돌린다 → 불일치면 원장 `A-comp1-supercell-md` 상태 재검토를 사용자에게 올린다. ⛔ Feng 2020 ⁶Li NMR 값과 숫자로 대지 않는다 (방법 · 온도 · 조성이 다르다).
    ↳ 🔧 **10-27 site-analysis 1.11.0 (2026-10-23 · PyPI · MIT · Python ≥ 3.12 그대로) — 판 고정을 1.11.0 으로 올린다** (사용자가 저장소 링크를 다시 줌 · 릴리스 노트 확인): ① **면을 공유하는 다면체 자리가 공간을 빈틈 없이 나눈다** — 전에는 numba 면 공유면 틈에 미배정 · 없으면 겹침 (두 백엔드 결과가 달랐다) ⇒ 48h 사면체 둘이 24g 면을 공유하는 우리 질문에 **바로 걸린다** · ② `Trajectory.transition_events()` — 10-14 에 '다음 릴리스' 로 기다리던 이동 사건 추출 (#94 자리 · 새 자리에 들어간 프레임 · 머물기 시작한 프레임 · 원자 · 떠난/들어간 자리) · ③ `shared_faces()` · `site_adjacency()` (면 공유 인접 행렬) · ④ 바뀐 것: `atom_sites` → `geometric_sites` · `committed_sites` (폐기 예고) · 기준 중심 없는 다면체·동적 Voronoi 자리는 2.0 에서 제거 (빌더 기본은 넣는다) · 겹치는 다면체 자리 미지원. 1.10.0 의 비직교 셀 최소상 · 원점 정렬 고침은 그대로 들어 있다. ⇒ 카드에 **판 = 1.11.0 고정** · 자리 = 기준 중심 있는 다면체 · 'committed' 쪽 배정을 체류로 쓴다 (판독 규칙은 카드 §1–3 에서 결과 전에) · 음성 시험 (원점 이동 · 원자 순서 · 1.10 대 1.11 차이 기록) 은 그대로 먼저. ⚠ 사용자 단서 그대로 — 자리 정의 · 분석 기준에 민감하므로 기하 경로만으로 실험 전도도를 입증하지 않는다 (보고량은 체류 분율 · 이동 사건 수까지). 착수는 아직 아님 (세미나 뒤 보류 그대로).

### ⏭-NOW-z12. 2026-10-12 밤 — 10-13 연구세미나 덱 · li2s 대조 B 회수 끝

- 🎤 **cascade 진행 브리핑 덱 (트랙 cascade · 1저자 = 사용자 · 사용자 '내일 세미나 · 결과가 아니라 이렇게 돌렸고 · 뭐가 더 돌아갈 거고 · 목적' · '필드·문헌 용어')** — `kb/seminars/Research_Seminar_2026_10_13_cascade_progress.pptx` (19장 · 11장 = September audit → Stage 2 · 08-18 사용자 덱을 편집해 랩 템플릿 유지 · 빌더 `kb/seminars/build_cascade_briefing_2026_10.py` · 패키지 검증 PASS · LibreOffice 렌더로 장별 확인). 2장 'DFT simulations so far' 8칸은 **그림 자리를 비워 뒀다** (사용자가 칸마다 요청해서 채운다). 스토리라인 `kb/seminars/Research_Seminar_2026_10_13_cascade_storyline_ko.md` · 대본 `…_script_ko.md` · 디펜스 `…_defense_ko.md` · 방향 문서 `kb/seminars/cascade_briefing_2026_10_direction.md` (08-18 덱 판정 · 허용/금지 숫자 · 참고문헌 · 10-12 정정 블록).
- 🎤 **슬림판 덱 (사용자 'PPT 가 글로 빼곡한 걸 교수님이 싫어하셔 · 핵심만 · 내가 먹여준 ppt 처럼')** — `kb/seminars/Research_Seminar_2026_10_13_cascade_progress_lean.pptx` (같은 19장 · 같은 순서 · 같은 장 번호라 CSV 도 그대로 맞음 · 장마다 메시지 하나 + bullet ≤ 2 + 그림 하나 + 한 줄 결론 · 본문 단어 약 40 % 감소). 빌더 `build_cascade_briefing_2026_10.py --lean` (공용 장은 함수로 묶음) · 대본 끝 '슬림판으로 발표할 때' 표 (화면에 없는 세부는 말로). 🔁 같은 밤 사용자 *'딱 ai가 만든 느낌 안나냐?'* → **08-18 덱 문법으로 다시 짬**: 카드 · 배지 · ✓/✕ 아이콘 · 큰 숫자 타일 · 셰브런 · 가운데 표어 제거 → ■ 한 줄 + bullet ≤ 2 (파랑/빨강 강조) · 08-18 덱 4장의 빨간 점선 번호 박스 + 아래 화살표 (원본 image8 크롭 그대로) · 템플릿 표 · CSV 에서 그린 그림 4 (`kb/seminars/assets_2026_10_13/fig_p07 · p10 · p12(도식) · p13` · `export_cascade_briefing_csvs_2026_10.py --figures` · 새 CSV `p07_structures_by_anion_family.csv`) · '— not …' 말투 정리. QA 는 Carlito (Calibri 대체) 를 깔고 다시 렌더했다 (그 전 렌더는 DejaVu 라 글이 실제보다 넓었다). ⏭ 2장 그림 8칸은 두 덱 다 비어 있다 — 사용자의 옛 PPT (Nd₂O₃ · B₂O₃ · h-BN · Li₃N · Li₂S · 접착 · SDCP) 를 받으면 그림을 채운다.
- 🔎 **cascade 원장 정독 (사용자 '2개는 왜 빠졌지? 우리 추가하지 않았었나' · '지금 돌아가는 cascade script 들도 그 이후의 것' · 트랙 cascade)** — 노트 `kb/seminars/cascade_db_reading_2026_10_12.md`. As₂S₃ · AlI₃ 는 **08-20~25 재실행(`as2s3_recover` · 원자가 표에 As +3 추가)** 으로 채워져 **91 전부 완화 · 3,675 구성 · 담금질 693** (`cascade_all_302_2026_08_25.csv`). 뒤 단계 표는 재실행 전이라 안정창·계면 90 (As₂S₃ 없음) · 별도 상·게이트 깔때기 89. 옛 대본·방향 문서의 '89/91' 은 낡은 `cascade_pool_accounting.csv` 를 옮긴 것 → 머리말 주석으로 표시. 덱은 Stage 1 (v23 · 09-19 탐색 강등) → 11장 9월 감사 → Stage 2 (주 보고량 D_rel · 237 · S1 · ΔE 중앙값 대표 = 09-12 비준 · S3 δ 제안) → v7 파일럿 순으로 고침 · 계면 문구 정정 (계면 표 = 도핑 조성 vs 양극·Li·탄소 / 별도 상 표 = 전구체 자체 · 도핑 자료 아님). 감사 장 둘째 줄은 확정된 것만 ('기준 부피가 같은 조성 DFT 평형보다 ~40 %' — 가짜 basin 확정 아님). `tools/seminar/check_script_claims.py` 상대경로 크래시 고침 · 문서 넷 통과.
- 🧭 **cascade 열린 결정 (사용자 = 1저자)**: AlI₃ 순위 2 사용 여부 · As₂S₃ 하류 전파 (안정창·계면·별도 상·깔때기) · S3 순위 여유 δ · #7 실행 범위 · 산물 갭 재생성 (HOLD) · 탄성 60-BFGS 게이트 · dualx 처리 — 전부 결과 전에. 설득 보강 3 (새로움 한 줄 · 방법 고침 상자 → 11장이 일부 대신 · 토론 질문 + 목표 날짜) 은 사용자 답 대기.
- 📈 **장별 Origin CSV** — `db/properties/seminar_2026_10_13_cascade/` (p06 · **p07 커버리지** · p08 · p09 · p10 · p13 · p18 + README · 감사 장이 11장에 들어가 옛 p12 · p17 → p13 · p18 · p06 · p07 은 원장에서 직접 센다 · 생성기 `kb/seminars/export_cascade_briefing_csvs_2026_10.py --selftest` 10). ⚠ p09 EOS 는 **적합 곡선만** — comp1·modelc 의 DFT E–V 원점(8·11)은 레포에 없다 (eos.json 은 컨테이너 경로만). 원점이 필요하면 원격에서 출력 회수.
- 🖼 **2장 칸 그림 (사용자가 로컬 PPT 에 직접 넣는 중 · 10-13)**: 1 Li₆PS₅Cl = 구조 · 2 Nd/O = 계면 모델 + PDOS + COHP 합성 (결과 그림 · 사용자 선택 · 대본에 '값 안 읽음' 가리킴) · 3 B₂O₃/O = 구조 + **아레니우스 그래프** — 원장 BLOCKED (`HZ-b2o3-md-ea` 축 전체 마감 · σ 비 · 단일시드 1.33× 철회) 을 알렸고 사용자가 넣기로 결정 (*'그냥 넣어 차피 안 물어봐'*) ⇒ **내부 세미나 표시일 뿐 인용·원고·화면의 선례가 아니다** (원장 그대로 BLOCKED) · 디펜스 S2 에 답 한 줄. 그 그림 = `docs/figures/seminar_2026_09_07/arrhenius_3sys.png` (`tools/figures/fig_seminar_3sys.py` · 3계 · b2o3 RETRACTED 표시와 세대 각주 포함) — 사용자 요청으로 **SVG 사본을 스크래치에서 같은 코드로 뽑아 사용자에게만 보냈다 (레포에 새 파일로 안 남김 · PNG 는 원본과 픽셀 동일 확인)**. Nd/O 칸의 PDOS · COHP 는 벡터 사본을 레포에 남겼다 (`docs/figures/ndo_lpscl16/*.svg|pdf` · 5c782c3). · 6 Li₂S = **li2s/LPSCl 계면상 트랙** (사용자 10-13 *'li2s/lpscl 그거 의미로 넣은건데'*) — 내가 SEI NEB (V_Li · 셀 크기) 로 잘못 매핑해 캡션·대본을 썼다가 고침: 칸 제목 'Li₂S–Li₆PS₅Cl interphase' · 캡션 '< glass model · MLIP-MD >' · 대본·스토리라인·디펜스 정렬 (트랙 li2s · 판정 외부 1저자 · 값 없음).
- 🗂 **발표 대본 누적 (사용자 10-13 *'대본들 계속 누적해서 마지막에 정리해서 줘'*)** — 장마다 사용자와 확정한 대본을 `kb/seminars/Research_Seminar_2026_10_13_cascade_script_ko.md` 해당 절에 쌓고 머리의 **🗂 장별 확정 현황** 표를 갱신한다 (지금 ✅ 2 · 3장). ⏭ 마지막에: 장별 [스토리라인 한 줄 + 대본] 한 파일 (내부 메모 빼고) + 덱 슬라이드 노트로 정리해 준다. 장을 확정할 때마다 한 장 PPT (노트 포함) 도 줄 수 있다.
- ⏭ 발표 전: kgy cascade watch 로 13장 진행 숫자 (12/40 · 101/461 GPU-h · 10-12 기준) 갱신 (CSV p13 도) · PowerPoint 에서 줄바꿈 확인 (원본 한글 글꼴 대체 렌더였다). ⏩ 10-16 사용자 덱 13쪽에서 진행표를 뺐다 — 화면 갱신은 필요 없고, 물으면 발표 직전 `cv7_watch` 숫자를 말로 (디펜스 S13).
- 🪞 **덱 미감 리뷰 편지 CW (Codex) — ✅ 회신 10-13 · 조건부 GO · P0 3 + P1 반영 (사용자 '미감 어떤지 codex 한테 리뷰받고 오자')** — 프롬프트 `kb/reviews/codex_CW_prompt_seminar_lean_deck_aesthetics_2026_10_12.md` (렌더 ee98c15) · 회신 원문 `…_CW_reply_…_2026_10_13.md`. **P0** (50ceafe): p11 한 표 → 두 목록 (행끼리 짝이 아니었다 · 원장 확인) · p12 He 그림 위 'Literature:' 꼬리표 + 'Hence' → 'Our pilot:' · p13 Jung 5b 꼬리표 + 출처 줄. **P1** (커밋 'lean deck CW P1'): 그림 키움 (p06 · p08 · p10 · p13 · p14) · 그림 밑 마무리 문장 → 말로 · p05 표 14 pt · p06 가로 막대 · p07 커버리지 한 장 (둘 다 슬라이드 크기로 그려 그림 글씨 = 화면 글씨) · ■ 제목 짧게 · '순위 없음' 은 15장 한 번 · 14·15장 화살표 뺌 · p01–p15 단어 1,372 → 995. ⚠ 3장 화살표는 한때 벡터로 바꿨다가 **사용자가 원복** (10-13 *'화살표는 원복했어 저게 표준이야'* — 08-18 그림 크롭이 표준 · CLAUDE.md §그림 하우스 스타일에 적음). 같은 날 스토리라인 8장 '담금질' 한 줄 정정 · 디펜스에 슬림판 화면 질문 5 (6 · 11 · 12 · 13 · 14장 — 문헌 그림이 우리 결과인가 · 두 목록이 짝인가). Codex 가 못 본 것 하나 더: p07·p08 '모든 배치를 담금질' → **선별된 693 만** (`anneal_converged` · 상세판 p08 도 같은 문장 고침 · 그 밖 상세판 글자 변화 없음 확인). 대본 '슬림판으로 발표할 때' 표를 새 화면에 맞췄다 (화면에서 뺀 문장 → 말할 자리). 반영 안 한 것: p08 열지도 속 라벨 키우기 (원본 그림 PNG 라 Origin 에서) · Codex 의 p12 캡션 (그림 위 꼬리표와 같은 말이라 꼬리표 하나로).
- ✅ **li2s 대조 B 담금질 회수 끝 (외부 1저자 트랙)** — gabia seed3·4·5 `faa6dac` (47 파일 · 59 MB) · kgy seed1·2 `e9b03863` (30 파일 · 39 MB) · 둘 다 repo 에서 SHA256SUMS 통과 · runlog `✅_gabia_회수_2026_10_12` · `✅_kgy_회수_2026_10_12`. kgy 가드 실패 원인 = `~/lldvar` 가 linked worktree (`.git` 파일) → CLAUDE.md 에 적음. gabia 에 옛 업로드 worktree `/data/work/wt_li2sB_up_1012` (HEAD ee83432d2 · 원격에 없는 커밋) 가 남아 있다 — 내용이 원격과 같을 때만 지우는 정리 블록을 줬다 (실행 결과 미확인).
- ⏭ li2s 다음: repo 에서 시드 게이트 (A 원장 문턱) · 밀도 이탈 · T₅₀ 스캔 → 600 K 러너 B 일반화 (결과 전 · 시험 포함) → 기계·공존 결정.

### ⏭-NOW-z11. 2026-10-09 — Li₂S NEB 셀 수렴 (2×2×2 대조 · kgy GPU)

- 🟢 **Li₂S V_Li⁻ c→c 장벽 셀 수렴 카드·결정 proposed (10-09 · 트랙 SEI NEB — 원고·1저자 미정 · 사용자 'li3Nd, li2s 관련해서 논문에 넣어야' → '2×2×2 먼저 · gpu 로 · kgy 에서')** — 카드 `db/properties/li2s_neb_cellconv_estimand_2026_10_09.json` · 결정 `D-2026-10-09-li2s-neb-cellconv` (**proposed** · 비준 = 사용자) · 실행 기록 `li2s_neb_cellconv_runlog_2026_10_09.json`. 기준 3×3×3 (v2/li2s · provisional_single_cell · citable=false · HZ-sei-neb-retracted). 규칙 (결과 전): 2×2×2 (23 원자 · λ₁ 8.07 Å) 는 ΔEa 기록만 · 3×3×3 지위 안 바꿈 · 게이트 실패면 '측정 불가' (설정 바꿔 재시도 금지) / **4×4×4 (191 원자 · λ₁ 16.14 Å) 가 판정** — |ΔEa| ≤ 0.05 eV 면 `converged_3x3x3_vs_4x4x4` · 넘으면 `not_converged_at_3x3x3` · 인용위험 해제는 별도 결정. 입력 `db/inputs/li2s_neb_cellconv_2026_10_09/` (gabia 업로드 0e6c83af2 · 해시 4/4) · 로컬 건식 빌드 OK (selftest 74/74 · payload 차이 = 셀 크기 칸 9 개뿐). ⚠ kgy GPU 는 cascade v7 본 라운드와 공유 — cascade GPU-h 는 벽시계라 겹친 런을 runlog 에 적는다 · 합계 > 12,000 MiB 면 NEB 를 PID 로 멈춘다. ⏩ **2×2×2 끝 (10-09 22:32 → 10-10 12:00 · kgy GPU · cascade 와 공유)** — 체인 v1 은 같은 초에 G1 STOP (끝점 입력 빌드 단계 누락 + WORK 미생성 · 가짜 러너 시험이 못 잡음) → v2 (진짜 러너·생성기 + 가짜 QE 로 시험) 로 재발사 · 회수 87b2a544 (해시 30/30) · **G1–G5 통과** (G4 는 기준 빌드 플래그 해석 1 건 명시) · ΔEa(2) 는 실행 기록 `결과` 칸에만 (기록만 · 3×3×3 지위 안 바꿈). ⏭ 4×4×4 (191 원자) VRAM 검사 프로브 (CPU 추정치 읽기 가능 · run 은 GPU 만 · 사용자 10-11) 로 kgy 24 GB 에 드는지 → 기계 결정. 결정 `D-2026-10-09-li2s-neb-cellconv` 는 아직 proposed (사용자 비준 대기).

- 🔁 **10-11 정정 — 같은 보고량 카드가 이미 있었다** (`db/properties/li2s_cellconv_card_2026_09_01.json` · 4×4×4 문턱 **30 meV** · 09-23 P1 메모리 실측 QE 추정 **45.15 GB** · 1저자 09-23 *'영률 끝내고 li2S 끝내자 나중에'*). 10-09 카드의 0.05 eV 는 비준 전에 **철회**하고 결정 `D-2026-10-09-li2s-neb-cellconv` (proposed) 를 09-01 카드 C1–C3 로 정렬 · 10-09 카드는 2×2×2 대조 기록으로 남김. 실행 기록의 4×4×4 어림 19–20 GB 는 틀림 (실측 45 GB 가 이김). CLAUDE.md '규약 대조 30초' 가 `kb/` 만 가리켜서 놓쳤다 → `db/properties/` · 결정 원장 · 파일 이름까지 보게 고침. ⏭ gabia 순서 (사용자 10-11 *'13 끝나면 li2s로 넘어가자'* → *'아님 li3nd r2를 먼저 하는게 낫나?'*): 탄성 러너는 13_m 뒤에 **12_p · 12_m 이 남아 있다** (TAGS 순서) · 13_m 은 BFGS 166 으로 `D-2026-09-11-elastic-conv-threshold` 60 스텝 게이트를 이미 넘었다 (규칙상 modelc_2x = 측정 불가 · 12 점 fit 안 함 — ① 지금 닫기 / ② 명시 개정은 사용자 결정 · 미결). Li₃Nd r2 = `PAUSED_0910_2304` (step 40 · |F| 0.0326 · VRAM 37.7 GB · 재시작 드라이버 `restart_qe_relax.sh --run`) — 바로 걸 수 있다 · Li₂S 4×4×4 는 메모리 손잡이 재프로브가 먼저.

- ⏸ **gabia 전환 결정 active (10-11 · 사용자 '13m bgfs 뜨면 잠정 stop하고 li3nd 로 넘어가자' · 'resume 잘 걸려야돼' · 트랙 탄성 + SEI NEB Li₃Nd = 사용자 1저자)** — `D-2026-10-11-gabia-elastic-pause-li3nd-r2` · 실행 기록 `li3nd_p333_control_runlog_2026_10_11.json`. ⚠ 옛 SEI 드라이버가 r0–r3 를 전부 '수렴' 으로 찍었다 — EXIT 로 세운 relax 의 JOB DONE 을 수렴으로 읽은 결함 (r2·r3 는 09-10 EXIT) → `restart_qe_relax.sh` stopped 갈래 (e6941d4 · selftest 28 · 깨기 3/3) · watch 도. 새 도구: `tools/elastic/pause_relax_at_bfgs.sh` (러너만 얼림 · BFGS 줄 직후 EXIT · 좀비 판정 · 남은 EXIT 정리 · selftest 19 · 깨기 5/5) · r2 대기 `db/inputs/li3nd_p333_control_2026_10_11/run_r2_after_pause_gabia.sh` (정지 성공 → r2 restart 판정 → GPU 0 × 2 → --run · selftest 13 · 깨기 5/5). ⏭ 사용자: 정지·대기 블록 (r2 .out 이 EXIT 정지일 때만 진행) → watch → r2 끝나면 탄성 재개 (새 러너 · 13_m restart) · 60 BFGS 게이트 ① / ③ 미결 · r3·r1 은 따로.

### ⏭-NOW-z10. 2026-10-07 — cascade v7 탐침 끝 (T* = 1000 K) · 본 라운드 상한 proposed

- ✅ **cascade v7 탐침 끝 (트랙 cascade · 1저자 = 사용자)** — 10-06 21:40:17 러너 규칙대로 멈춤. 800 K 탈락 (H0 s1 부창비 [1.72, 0.86, 0.84]) · 1000 K 여섯 런 (H0 s1·s2 · 대표 쌍 부모 C × P1/P2 × 시드 3·4) 전부 자격 통과 · 골격 static ⇒ **T* = 1000 K**. 누적 **73.07 / 141 GPU-h** · 런별 단가 실측 10-07 19:12 watch (최댓값 11.5341). 회수 **cca58f1e** `db/raw/cascade_v7_probe_2026_10_03/` (SHA256SUMS 22 일치 · 궤적·msd 는 kgy 에만 · 해시 14 줄) · ⚠ 러너 로그 파일은 회수 경로에서 못 찾았다 (단가는 watch 출처). 기록 `cascade_v7_probe_runlog_2026_10_03.json` `✅_탐침_끝_2026_10_06`.
- 🧭 **본 라운드 상한 결정 ✅ 비준 active (10-07 · 사용자 '비준이야' · 지문 결속 8383986)** — `D-2026-10-07-cascade-v7-main-round-cap` · **461.4 GPU-h** (단가 최댓값 × 40 · 평균이면 ≈ 418) · 넘으면 다음 런 안 띄우고 보고 · 탐침 시드 3·4 집계 제외 · 결과 문장에 셀 크기 라벨 (공통부피 한 변 ≈ 1.6 nm < Phuthi 2026 bulk 하한 2 nm · 카드는 안 바꿈). ⏭ 사용자 비준 + 기계·시점 → ✅ 본 라운드 러너 = `run_cascade_v7_probe.py --main` (10-07 · 고정 명단 40 · 런 사이 판독기 없음 · selftest 104 · 깨기 7/7) · 사용자 '던지자' → kgy 사전점검 ✅ (19:57) → ⏩ **10-07 20:04:49 발사** (tmux `cv7main` · 러너 PID 1283841 · worktree `~/wt_cv7main_1007` d283ce52 · 첫 런 P1_Al2O3_A s1 · 끝 어림 10-08 04:13 · 40 런 어림 ≤ 10-27) · 감시 `python3 ~/bin/cv7_watch.py --out_root ~/work/runs/cascade_v7_main_1007 --loop 300` (실행 기록 `cascade_v7_main_runlog_2026_10_07.json`) → 40 런 (kgy 단독 직렬이면 ≈ 17–19 일 어림) → `judge_eprime --card v7 --probe_json`.
- ✅ **li2s 대조 B 담금질 kgy 몫 끝 (10-07 14:21 · 외부 1저자 트랙)** — seed1 32.0 h · seed2 14.7 h · 둘 다 rc 0 · result.json · seed3 표시에서 설계된 멈춤 · kgy GPU 비어 있음 (runlog `✅_kgy_몫_끝_2026_10_07`). ⏭ 회수는 gabia 몫과 같이.
- 📩 **Codex CT 회신 (10-08 · cascade 본 라운드 러너) — 조건부 GO · P0 없음 · 도는 MD 계속** — P1 셋 (최종 판독 입력 결박·중복 · 정리 없이 끝난 시도의 비용 · 자식 생성 직후 정리) + P2 (이어받기 명단·판독기 해시 · v7 partial · watcher --log) **이행** (judge 결박·중복 거부·partial 거부 · 러너 --settle·신호 구간·명단 대조 · watcher --log 제한 · selftest 전부 PASS · 깨기 13/13). 도는 러너는 안 바꿈 — 고친 곳은 **비정상 종료 복구(새 worktree · --settle)와 40 런 뒤 판정**에서만 쓰인다 (runlog `📩_회신_CT_2026_10_08`). ⛔ 비정상 종료 뒤 옛 worktree 로 바로 --resume 금지. Codex CU (P1b k9) 회신 10-08 조건부 GO · 값 유지 · 정정은 다음 DEM 편지 (🔔 항목) · 집계기 신원 검사 보강은 다음 재집계 전 · CV (CEI) 는 청중용 그림 초안 뒤.
- 🤝 **CEI 방향 합의 (10-08 · 사용자 ↔ 실험 1저자 박재현 · 트랙 CEI)** — 고전압 안정성은 x = 0.02 산물 배분(작고 설명이 길다) 대신 **CEI 전자 절연성** 쪽으로. 줄거리: 분해 산화물 후보 (기존 그림) → 그 물질은 절연성 → 고전압에서만 나오는 Nd 산물 (**NdP₅O₁₄ 포커스**) 이 무도핑 대비 어떤 의미인가 (절연 · Li 이동 BVSE) · 고전압에서 절연이 중요한 이유는 문헌으로. 박재현 메모: ① 고전압 구간 산화물 정리 ② 고전압에서 왜 전자 절연성이 중요한가 ③ 받은 데이터 그래프의 의미. 역할: 1저자가 요청 → 사용자가 자료 (CSV 등). 겹치는 작업 없음. 원자료 확인: x = 0.02 Nd 산물 사다리 (NMC811·LNO) NdPO₄ (2.5–3.0 V) → LiNd(PO₃)₄ (3.5) → Nd(PO₃)₃ (4.0) → **NdP₅O₁₄ (4.3–4.5)** · LCO 는 4.0 V 부터 NdP₅O₁₄ · LiMnO₂ 는 NdCl₃ — 4.3 V 이상 Ni·Co 양극에서 Nd 산물은 NdP₅O₁₄ 하나 (박재현 관찰과 같다). PBE 갭 Nd 인산염 넷 5.4–6.0 eV (NdP₅O₁₄ 은 참조 불일치 단서). ⚠ 무도핑 고전압 산물에 금속성·작은 갭 황화물 (CoS₂ · Ni₃S₄ · NiS₂) 이 있고 Nd 는 Ni 일부를 NiS₂ 쪽으로 옮긴다 → '층 전체가 더 절연적' 은 아직 안 셌다. ⏭ 황산염 분류 수정 → ① CSV (Nd 산물 사다리 + 갭 + Li 함량 + 무도핑 고전압 산물 비교) ② litdb 근거 묶음 ③ CV §1 설명문 ④ BVSE 는 보고량 카드 먼저 (Li 없는 NdP₅O₁₄ = 기하 통로만).
- 📩 **Codex CV 회신 (10-08 · CEI 쉬운 스토리 · 트랙 CEI = 실험 쪽 1저자) — 조건부 GO · 스토리 그림 NO-GO** — 숫자 재현 (NMC811 4.3 V Ni 인산염 13.25 → 10.08 % · 분모 = 선택된 반응식의 Ni). P0: '먼저 잡는다'·'계면에 남는 층' → 산물 배분·후보로 교체 (회신 §1 설명문). P1 (고칠 것): ① `--simple` 회색 막대 = x=0 끝점 하나 (Li 맞춤 아님 · 범례 LPSCl1.6 아님) → x 별 대조군 ② 고농도 라벨 'Nd₂O₃ x' → 'Nd content x; fixed O = 0.03' ③ **황산염을 황화물로 세는 분류 오류** (`tools/oxidation/interface_reactivity_v2.py` 1934행 · 그림 `metal_fate` 같은 규칙 · undoped CSV 두 행 황화물 60.13→50.13 · 60.27→43.05) ④ 정수 반올림이 4.5 V 반대 부호 (7.5→8.1 %) 를 숨김 → 소수 한 자리 ⑤ x≥0.10 평탄 = Ni 인산염 0 · Mn 몫 남음 (Nd(PO₃)₃ 는 x=0.15 부터). 추천 한 장 = NMC811 금속별 표 (고친 뒤). 청중용 한 장 설계: 산물 두 상자 + x 별 대조군 농도의존성 (또는 대조군 대비 %p · 0 선) + '산물은 달라진다 · 고전압 안정성 개선을 입증한 것은 아니다'. ⏭ 사용자 결정 대기.
- 🛰 **gabia 실측 10-08 19:23** — li2s 대조 B: seed3 끝 (10-07 20:19 · 47.5 h · rc 0) · seed4 quench 200k/450k (전체 ≈ 48 % · 끝 어림 10-09 20시 · seed5 끝 어림 10-11 20시) · GPU 43,909 / 46,000 · 우리 2,512 MiB · 가드 발동 0. 탄성 modelc_2x: 끝 9 점 (11 p/m · 22 p/m · 33 p/m · 23 p/m · 13_p) · **strain_13_m BFGS 108 (10-04 02:32 시작 · Total force 0.0095 Ry/Bohr)** · 남은 12_p · 12_m. 🔴 **사전등록 게이트 발동 확인 필요 — 결정 `D-2026-09-11-elastic-conv-threshold` (active): 'strain 점마다 60 BFGS 스텝 안에 수렴 · 하나라도 넘기면 그 계는 이 설정에서 측정 불가 · 12 점 fit 안 함'.** 13_m 108 > 60 (23_p 도 09-27 기록 BFGS 66 — 그때 게이트를 안 불렀다) · 이 게이트를 바꾼 개정은 원장에 없다 (09-23 nstep 200 은 러너 설정이지 게이트 개정이 아니다). ⏭ 사용자 결정 (탄성 · 1저자 = 사용자): ① 규칙대로 modelc_2x '측정 불가' 로 닫기 (13_m 정지 · gabia GPU 비움) ② 안 따를 거면 명시 결정으로 게이트 개정 (이유·한계 기록 — 결과를 본 뒤의 개정임을 같이 적는다).
- 🛰 원격 나머지 — li2s 대조 B 담금질 gabia seed3→4→5 · 탄성 strain_13_m · V5 VASP 외주.

### ⏭-NOW-z9. 2026-10-06 — P1b k9 넷 REPLACE (결정 proposed) · CEI 쉬운 스토리 · litdb lee2025

- ✅ **P1b (b) k9 넷 (트랙 W_ad · 1저자 = 사용자) — 10-06 비준 완료** — 8 잡 rc 0 (kgy · 17 h 35 m / 상한 30 h) → 회수 **bc2a0200** (friendly · k9set/ 26 파일 · SHA256SUMS 251 레포에서 전부 일치) → `--k9set_collect` 레포 재집계 = kgy 집계 (키 15 · 경로 셋 빼고 동일) → 사전 규칙 **REPLACE** (두께 k9 PASS · 폭 OK). 새 마감 카드 `db/properties/wad_agc_graphite_closed_2026_10_06.json` (closed: false · ⚠_상태 proposed) · 결정 `D-2026-10-06-wad-agc-graphite-closed-k9` **proposed** (supersedes `D-2026-10-05-wad-agc-graphite-closed` · 같은 slot · 제목·문장에 W 값 없음). ✅ **10-06 비준** (AskUserQuestion '비준 (Recommended)' · 결정 active · ratification 커밋 15dc2a3 · 옛 마감 superseded + 재봉인 · 두 마감 카드 갱신) · DEM 회신은 '회신 9 초안에 붙이기' → `kb/projects/wad_dem_reply_draft_2026_09_23.md` §회신 9 **§5b** (마감 카드 허용 서술 그대로 · 사용자 검토·발송 대기). ⏭ 발송 전 사용자가 볼 것: DEM 8차 표에 이미 있는 Ag–C 값과 §5b 의 관계를 한 줄 넣을지. (옛 계획 — 비준 받으면: 새 결정 active + ratification (커밋 지문) · 옛 마감 decision_state superseded + superseded_by + status_history + **재봉인** (decision_digest 다시) · 새 카드 closed: true · 8_비준 갱신 → DEM 회신 (회신 9 초안에 붙일지 따로 낼지 사용자에게 묻는다 · 라벨 동반).) W 값은 마감 카드·결과 기록에만.
- ✅ **CEI (1저자 = 실험 쪽 다른 사람 · 사용자 결정)** — 주 서술을 쉬운 스토리 4단계로 (원고 틀 카드 `kb/syntheses/cei_nd_manuscript_framing_2026_09_18.md` 머리 · 사용자 "이정도면 이해할 수 있어"): P 가 고전압에서 양극 금속을 인산염으로 끌어간다 → Nd 가 P 를 먼저 잡는다 → NdP₅O₁₄ 가 CEI 로. 그림 `cei_story_p_pulls_ni_nd_takes_p.png` (+ 금속별 표 · 무도핑 · Nd₂O₃ 판 · 농도 판 · 한 장 요약) · 도구 `tools/figures/plot_cei_tm_fate.py` (--nd · --simple · --ncm · --story · selftest 음성 포함). 새 계산 없음. ⚠ x 0.02 효과는 작다 (NMC811 Ni 인산염 13 → 10 % @4.3 V) · 열화 억제 말하지 않음. ⏸ XPS 짝 맞추기는 **잠정 종결** (사용자 10-06 *'곧 찍을거라서 우선 잠정으로 닫고 보고 안해줘도됑'*) — 실험 XPS (P 2p · TM 2p · Nd 3d) 가 오면 그때 연다 · 그 전에는 상태 보고에 싣지 않는다.
- ✅ **litdb ⭐ lee2025** (Science 388, 724 · 할라이드 편석 · 트랙 li2s = 외부 1저자 · 잠정 해석) — 본문 7 쪽 + SM 67 쪽 + 영상 · digest·INDEX·comparison·그림 64 (c998e67 · 2ac8d8b). 실험 쪽 Li₂S 최고 조건은 이 논문의 편석 단계를 거치지 않았다 (SE 를 Thinky 밖에) · 할로겐 없는 SE 대조 Fig. 3F.
- ✅ **origin 복귀 확인 (사용자 10-06 '잘됨')** — 로컬 pull · 웹앱 재시작 끝. 인프라 행은 닫는다.
- 🔔 용훈 포메이션 · **대기 (W_ad · DEM 다음 편지 · 사용자 10-06 *"지금 DEM 쪽도 바뻐서 나중에 … 결과오면 한번에 하자 · 기억해뒀다가 나중에 용훈 포메이션 요청할때 알려줘"*)** — ⏩ **10-15 V5 반송 · 회신 10 초안** (`kb/projects/wad_dem_reply_draft_2026_09_23.md` §회신 10 · ① 라벨 '미완료' 확정 · §1 ② 숫자만 UMA 단일점 뒤 · §2 (나) 는 재개 규칙 1저자 비준 뒤) — 발송 전이라 🔔 유지. V5 VASP 외주 결과가 오면 **한 편지로 한 번에**: ① V5 대조 결과 (은 쪽 라벨 '작은 모델 지정 표본에서 운영 기준 충족' 또는 '미재현/미완료') ② **LPSCl|Ag 를 시나리오 계산에 넣을지 재합의 질문** (SE 쌍 보류는 V5 로 자동 해제 안 됨 — DEM 9차 '라벨만 바꾼다' · 흑연은 DFT 경로 없어 계속 보류) ③ 📎 Ag|흑연 3층 라벨 한 줄 (k 수렴 = 대표 registry 하나의 12×12×1 만 · DEM 9차 'k와 두께가 수렴' 되짚기). 그 전까지는 DEM 에 따로 보내지 않는다. DEM 질문 ② (Ag–C ↔ VGCF 기하) 는 V5 와 무관하게 DEM 이 진행. · ⏩ **Codex CU (10-08 · 조건부 GO · 값 유지)** — 같은 편지에 더 싣는다: ① P1 정정문 *'지난 §5b 의 「기판만 흑연 3층으로 바꿨다」 를 정정 — 면내 셀·변형·방법·직접 분리 끝점을 맞춘 비교지만 셀 c 와 주기 영상 간격도 달라졌으므로, 같은 k 에서 본 차이도 순수 두께 효과로 분리한 결과는 아니다'* + 표본 보충 (10 Å top_fcc 한 쌍 · 8 Å 대응 세 쌍 중 V2 둘은 대칭 동치 · V2 10 Å 병기값 끝점 미통과·k 미검증) ② DEM 의 'k와 두께가 수렴' → *'대표 registry 의 k9→k12 탐침과 같은 대표의 k9 3→4 층 두께 점검이 각각 사전 기준 통과'* ③ Ag–C 라벨 두 문장 (마감 카드 `2c_정정_덧붙임_2026_10_08` 그대로)
- ✅ **DEM 회신 9 발송 → DEM 9차 수령 (10-06 · 트랙 W_ad)** — SE 쌍은 별도 칸 'UMA+D3 예측 · 미검증' (보류 그대로) · **Ag–C 행 기본 = 흑연 3층 (P1b)** · 그래핀 1장은 이력·민감도 · 산술 전부 일치 · 새 요청 없음. 원문·우리 읽기 = `kb/projects/wad_dem_reply_draft_2026_09_23.md` §DEM 9차 회신. 📎 DEM 의 'k와 두께가 수렴' 표현 ↔ 우리 라벨 (k 수렴 = 대표 registry 12×12×1 만) — **다음 편지 (V5 결과) 에 넣는다** (1저자 10-06). V5 가 와도 SE 쌍 보류는 자동으로 안 풀린다 (DEM 9차 '라벨만 바꾼다') — 풀려면 재합의 질문을 편지에 명시 (LPSCl|Ag 만 · 흑연은 DFT 경로 없음).
- ⏩ **V5 VASP 외주 반송 수령 (10-15 · 사용자 업로드 · 트랙 W_ad · 1저자 = 사용자)** — 검사 17/18 OK · G3_c2_far_i 는 r1 채택 (215 스텝) · **G4_e70_far 는 r1 까지 미수렴 → 값 없음** (개정 3 '다른 설정으로 더 돌리지 않는다') · **G3 PASS** · **G4 INCOMPLETE** (k·σ PASS · e70 값 없음) ⇒ G5 는 UMA 가 무엇이든 'INCOMPLETE (오차표만)' · 은 쪽 라벨 **'작은 모델 지정 표본에서 미완료'** · 총 W 인용 불가 (값은 집계 JSON 에만). 기록 `db/properties/wad_aprime_v5_vasp_result_2026_10_15.json` · 원자료 `db/raw/wad_aprime_v5_vasp_2026_09_27/final_return_2026_10_15/` (레포 묶음에서 다시 낸 집계 = 처음 집계 · cmp). 도구: `relax_uma_d3.py --energies` 에 GPU 문턱·감시·상한 (selftest 42) · V5 `--collect --p1_result` = 카드 §1b ② 크기 효과 (정보 · selftest 202) — 둘 다 UMA 결과 전. ⏭ kgy UMA 단일점 12 구조 → 업로드 → `--collect --uma … --p1_result db/properties/wad_se_pairs_uma_result_2026_10_01.json` → 기록 2단계 → DEM 편지 한 통 (위 🔔). ~~재개 규칙 (DEM 이 넣겠다 할 때만)~~ → **사용자 10-15 결정: 지금 다시 연다 + 탄소 작은 모델까지 한 번에 외주** (이유 = LPSCl 이 Ag–C 층의 Ag·C 에 다 닿는다 · G5 는 아무도 안 봤다 · UMA 단일점 93f55d1 은 집계 전). 초안 둘 `db/properties/wad_p2small_vasp_card_2026_10_15.json` (탄소 · Δ_C + δ_vdW optB88 + ②′ C–C · SE 2층 1×3 + 흑연 2층 · 문턱 결과 전) · `db/properties/wad_aprime_pilot_prereg_v5_amendment_4_e70_rerun_2026_10_15.json` (e70 두 단계 쌍극 보정 · 러너 고칠 점) — 커밋 d789d8f. ✅ **Codex CY 회신 10-15 — 조건부 GO** (`kb/reviews/codex_CY_reply_wad_outsourcing_round2_design_2026_10_15.md` · 탄소 추가·은 a4 찬성 · 최소 수정 여섯 묶음 뒤 빌드 · 발송 승인은 CZ · 기존 검사기 SCF 판정 빈틈 넷 발견 — NaN · 스텝 0 · 덧붙은 재시작 블록 → OK · 반복행 없음 → 미수렴으로 합쳐짐). ⏭ **세미나 뒤 이어서 (사용자 10-15 '백그라운드로 처리하고 세미나 끝나고 이어서')**: ① ✅ 백그라운드 결과 검토·커밋 — **카드·개정 4 v2** (CY 여섯 묶음 + 질문별 요구 · Δ_C = V5 집계기 D3 규약 · δ_XC+vdW 개명 · '같은 바닥상태' 삭제 · 부모 둘만 이완 + p05 강체 탐침 G1p · 탄소 Gaussian σ 0.05 + σ/2 검사 복구 · k Γ3×2 → Γ6×2 · 사다리 r1 = ⓐ + ⓑ(AMIN 0.01) · r2 = ⓑ 재사용 · ⓐ 자격 다섯 · 질문별 실패 전파 · 파일럿 = 은 a4 + 탄소 S_A 쌍 + C–C optB88 쌍 · 단계별 누적 상한 · 검토 보탬 = 선택 2 발동 규칙 (CLAUDE.md 재개 규칙) · 전하이동 신호 문턱이 우리 제안임을 표시) · **검사기 SCF 판정 계약 `4050264`** (새 상태 SCF_UNVERIFIED = 미확인 · OK 아님 · r1 자격 아님 · 확인된 미수렴 SCF_NOT_CONVERGED 는 유한값 > EDIFF 뿐 · OUTCAR 수렴 줄과 어긋나도 미확인 · 단일점 전제 = 요약 줄 F= 뒤 전자 행 없음 · 스텝 1…N ≤ NELM · selftest 202 → 222 · 일부러 깨기 12/12 빨강 · 10-15 재검 = selftest 222 · 실물 반송 재검사·재집계 둘 다 저장본과 바이트 일치 · 깨기 1 건 (미확인을 r1 자격에 넣기) 208/222 빨강) ② **사용자 (1저자) 가 정할 것** — ⓐ 수치 점검 범위: 선택 2 = 'S_A/PBE 대표 점검' (24 잡 · 기대 585–720 노드-시간 ≈ 24–30 노드-일 · 발동 규칙 = PASS 했지만 문턱 80 % 넘는 검사는 Li_A 에 더하거나 명시적으로 닫기) / 선택 1 = Li_A/PBE · S_A/optB88 검사 추가 (42 잡 · 1,278–1,579 ≈ 53–66 노드-일) · **권고 2** · v1 의 '17 잡 ≈ 16 노드-일' 은 버림 (σ 검사 복구 · k 재설계 · C–C · 사다리 반영) ⓑ 누적 상한 = 단계 기대의 1.5 배 (권고 그대로) ⓒ 전자 스텝 1 개 이상 뒤 충돌 = 실행 실패로 사다리 한 단 소모 (권고 그대로) · CZ 에 물을 것: 전하이동 신호 문턱 둘 (우리 제안) · 파일럿 S_A far 의 LOCPOT 면평균 추가 여부 · 탄소 POTCAR TITEL 은 업체 보유본으로 확인 ③ 빌드 (P2′ 빌더 · 부모 둘 UMA+D3 이완 블록 · p05 강체 · 봉인 · VASP 묶음 v7 · 러너 사다리 · 검사기·집계기 확장) — ⚠ 러너의 재시도 판정은 검사기와 **같은 SCF 계약**으로 (봉인된 V5 run_all.sh 는 아직 OUTCAR 문구로 판정 · 같은 탐침 집합으로 러너·검사기 교차 selftest) · `check_job` 의 NELM 은 시도 이름으로 박혀 있다 (r1 = 300 · 나머지 200) → a4 · r2 를 넣을 때 그 시도의 검증된 INCAR 에서 읽는다 ④ CZ 묶음 리뷰 → 전달 프롬프트 + zip → 발송. G5 · §1b ② 는 a4 반송 뒤. (이전 기록 ↓) ⏩ **10-08 진행 (사용자 붙여넣기 표)**: 18 잡 중 9 끝 (파일럿 s_outer_A bound/far + li_outer A/B bound/far 4 + G3_c2 bound/far_i/far_ii) · 1 진행 (G4_e70_bound · ENCUT 650 · 49 SCF 스텝 · 415 s/스텝) · 8 남음 (G4_e70_far · G4_k1 ×2 · G4_s05 ×2 · p05_bound · s_outer_B ×2). ⚠ **G3_c2_far_i = 정확히 200 SCF 스텝 = NELM 200 상한** → 미수렴 가능 · 러너의 사전등록 재시도 r1 (AMIX 0.1 · BMIX 0.01 · NELM 300) 이 돌았는지 `run/status.tsv` · `INCAR.r1` · OUTCAR 'EDIFF was not reached' 로 확인 요청 (외주). ⏩ **10-08 외주 감사 회신 — far_i 는 실제 미수렴** (OSZICAR 200 스텝 마지막 |dE| 2.3e-3 · |d eps| 3.3e-5 · rms(c) 진동) · status.tsv 는 converged 1 · r1 안 돎. 원인 = **우리 패키지 버그**: VASP 5.4.4 는 NELM 소진에도 OUTCAR 에 'aborting loop because EDIFF is reached' 를 찍는다 (경고 줄은 VASP 6 부터) → 러너(bash)·회수 검사기(`parse_outcar`) 둘 다 수렴으로 읽음. 나머지 8 잡은 OSZICAR 마지막 스텝 |dE|·|d eps| < 1e-6 진짜 수렴 (64–153 스텝). **이행**: 회수 검사기 `check_job` 에 OSZICAR 마지막 스텝 검사 (`oszicar_last` · EDIFF 1e-6 · 못 읽음 = 미수렴) · selftest 199/199 (재현 음성 3 + r1 채택 1 + 양성 1) · 깨기 2/2. 외주 러너 본문은 안 바꿈 (MANIFEST 결박) — 재시도는 `tools/wad/v5_rerun_r1.sh JOB` (run_all.sh 의 run_one 을 그대로 꺼내 씀 · 한 번만 · 끝난 뒤 OSZICAR 로 다시 봄) → `PACK_ONLY=1 bash run_all.sh`. ⏩ **사용자 승인 10-08 (① · '전달할 프롬프트 부탁')** — far_i r1 한 번 + 남은 9 잡 상시 승인 (OSZICAR 마지막 스텝 |dE|·|d eps| > 1e-6 이면 r1 한 번 · 그 밖 재실행·설정 변경 금지). 전달 프롬프트 `kb/projects/wad_v5_vasp_r1_request_2026_10_08.md` (스크립트 전문 + sha256 8a4c4891…) · 발송 대기. W 값은 18 잡 회수 뒤 `--collect` 에서만. 반송되면 `--collect --pp_registry db/raw/wad_aprime_v5_vasp_2026_09_27/pp_registry_2026_10_05.json --pp_registry_sha256 a279d529… --uma uma.json` → G5.
- 📨 **lee2025 는 li2s 외부 1저자가 보내 준 논문** (사용자 10-06) — '외부 1저자에게 전할지' 질문은 없어진다. digest '우리 대비' 는 그쪽에 되돌려 줄 질문 재료 (잠정).
- 🛰 **원격 (16:23)** — kgy li2s 대조 B seed1 290k/450k (끝 어림 10-07 새벽) · cascade v7 탐침 1000 K P1 s4 진행 / gabia li2s seed3 160k/450k (끝 어림 10-07 저녁 · 가드 조용 · GPU 43,909 / 46,000) · 탄성 strain_13_m 오래 끔 (BFGS 스텝 수 다음 watch 에서).

### ⏭-NOW-z8. 2026-10-05 밤 늦게 — **origin 복귀 완료 (friendly ← evac no-ff · 충돌 0 · 점검 전부 기대값)**

- ✅ **병합** — 본 세션(friendly)이 복귀 카드 §0 그대로 실측: status 비었음 · 안 올린 로컬 0 · merge-base `721f9538` · friendly 에만 2 (litdb/ 만) · evac 에만 65 · merge-tree CONFLICT 0 → **경우 C** · `git merge --no-ff` → **`4dcfc22`** · push 8e3d7a5d..4dcfc22 (강제 없이). evac 브랜치는 그대로 둔다 (기록 · 아무것도 더 push 안 함).
- ✅ **■2 점검** — validate_canonical (결정 118 · 그래프 ✅ · 원자료 일치) · kb lint 0 errors · litdb --check 0편 · _sources.json 파싱 OK · 웹앱 **637 passed · 2 skipped** · agc_graphite 71 통과 · run_quench_kgy selftest PASS · cascade v7 probe selftest PASS · 다섯 화면 200 · /weekly 머리 = 주간 정리 09-28~10-04. ⚠ 첫 판에서 pytest 10 실패·selftest 3 실패·agc 실패가 났는데 **전부 이 컨테이너에 pytest·flask·numpy·ase·matplotlib 가 없어서**였다 (설치 뒤 전부 기대값 · 코드 문제 아님).
- 🔧 **convention_check 1 위반 (병합과 무관 · evac 끝 `fa729b30` 부터)** — `tools/ionic/glass_v2_readout.py:72 WINDOW_AUX = (50, 200)`. 회신 CO 개정 (10-04 비준) 의 **기록 전용 열**이라 규약 이탈이 아님 → 파일 EXEMPT 대신 **줄 표시 `aux-window-ok: <사유>`** (brit-ok 와 같은 창 규칙 · 사유 필수) 를 검사기에 더하고 selftest 양성 + ⛔음성 3 건 · 실제 파일 표시 지워 빨간불 확인 → **`181fbe4`** · 0 위반. 복귀 카드의 기대값 '0 위반' 은 evac 에서도 안 맞았던 것 (대피 세션이 마지막 점검에서 못 본 것).
- 🛰 **원격** — 이 세션은 아직 아무 출력도 안 받았다. ⏭-NOW-z7 의 마지막 실측 (kgy 22:49 · gabia 20:50) 이 최신이다. 건드린 것 없음.
- ⏭ **다음** — ⏭-NOW-z7 의 '복귀 뒤 순서' ①→⑦ 그대로 (① 사용자 로컬 pull + 웹앱 재시작 안내는 복귀 첫 답에서 했다). Render 가 friendly 를 따라가면 이미 떠 있다.

### ⏭-NOW-z7. 2026-10-05 밤 — 대피 세션 마감 · **origin 복귀 카드 (no-ff · 가상 병합 충돌 0 · 웹앱 637 passed)**

- 📦 **복귀 카드** `kb/projects/handoff_2026_10_05_return_to_origin.md` (§0 = origin 세션에 붙일 프롬프트 · 경우 C = no-ff 가 기대) · **머지 요청** `kb/projects/merge_request_2026_10_05.md` (커밋 표 · 시험 · 원격 · 원장 변화 · 알려진 것 · 다음 일). 사용자 10-05 *'이제 다시 origin 대시보드/브랜치로 복귀 … 충돌되지않고 잘 머지되게'*.
- ✅ **가상 병합 실측 (10-05 밤)** — merge-base `721f9538` · friendly 에만 2 (DEM 쪽 litdb τ 세션 `e7f425b8` · `8e3d7a5d` · `litdb/` 만) · evac 에만 65 (이 블록 커밋 포함) · `git merge-tree` CONFLICT 0 (같이 바꾼 파일 `litdb/figures/_sources.json` 하나 · 자동 병합 · 병합본 JSON 파싱 OK). 병합 트리를 커밋으로 만들어 임시 worktree 에서 돌림: validate ✅ (결정 118) · kb lint 0 · convention 0 · litdb 인덱스 누락 0 · 웹앱 **637 passed · 2 skipped · 0 failed** · 다섯 화면 (/weekly · /li2s · /cascade/rebuild · /adhesion · /log) 200 · 대피 세션 도구 selftest 7 PASS ⇒ **no-ff** (⛔ rebase — evac 해시에 비준 13 건 · 원격 러너 worktree 4 곳).
- 🛰 **원격 (마지막 실측 kgy 22:49 · gabia 20:50)** — kgy: cascade v7 탐침 (tmux cv7probe · @a2924895) · li2s 대조 B seed1 quench 50,000/450,000 (tmux li3ps4q · @c704348b · seed3 표시에서 종료 코드 3 = 설계) · P1b (b) k9 넷 (tmux agck9 · @6adf297c · 22:48:11 · 8 잡 · 상한 30 h · 끝 어림 10-06 오후) / gabia: 탄성 strain_13_m (tmux el_mc2x_1001) · li2s 대조 B seed3 (tmux li3ps4g · @17aced0b · 공존 예외 (5)) / 외주: V5 VASP 16 잡 (지시 발송 여부 모름). ⛔ 러너 worktree 안 옮김 · **병합 뒤 원격 회수 push 는 friendly 로** (evac 로 안 보냄).
- ⚠ **/governance 에 점착 W 값이 결정 문장으로 뜬다** — 결정 화면이 제목·문장을 그대로 보여 준다. 대피 전부터 있던 결정 문장 (V2 보고 · WAD-CC DEM 입력 · SE|SE 경보의 문헌값) + 대피 세션이 쓴 P1b 마감 결정 제목·문장의 헤드라인 숫자 (내 실수). 비준 본문은 못 고친다 → 화면에서 가릴지는 복귀 뒤 webapp 반영 때 **사용자 결정** · 앞으로 결정 제목·문장 · kb 카드에 W 값을 쓰지 않는다 (`/kb?path=` 도 kb 문서를 그대로 렌더한다).
- ⏭ **복귀 뒤 순서** (merge_request §7): ① 사용자 로컬 `git switch claude/friendly-meitner-lldvar && git pull --ff-only` · 웹앱 재시작 (app.py 변경) · 다섯 화면 ② P1b (b) 회수 → `--k9set_collect` → REPLACE 면 새 마감 결정 / 아니면 (a′) 그대로 → DEM 회신 (회신 9 에 붙일지 사용자) ③ li2s 대조 계 (외부 1저자) 시드·회수·장부·600 K 러너·대조 모드·다음 편지 ④ cascade v7 감시 ⑤ 탄성 ⑥ V5 VASP 반송 → G5 ⑦ webapp 반영 + /governance 질문.

### ⏭-NOW-z6. 2026-10-03 — 대피 세션 (claude/evac-2026-10-02) · **P1b 기계 대조 G1 PASS · 첫 이완 진행**

- 🌿 **브랜치** — 인계 카드의 '이 세션 브랜치' 가 시스템 지시상 `main` 인데 `origin/main` 은 03-25 Initial commit 이라 쓸 수 없어서, 09-28 선례대로 `claude/evac-2026-10-02` 를 friendly 끝 `721f9538` (인계 카드 커밋) 에서 만들었다. friendly 에는 쓰지 않는다 (복귀 = ff 또는 no-ff · 인계 카드 ■6).
- ✅ **시작 점검 (10-03)** — kb lint 0 · validate_canonical 배선 일치 · 그래프 ✅ · convention 0 · agc_graphite 47/0 · cc_graphite 53/53 · judge_eprime PASS · 웹앱 **633 passed · 1 failed · 2 skipped** (기대 634 · 0). 빨강 1 = `test_recent_digests_are_on_every_litdb_surface` — 10-03 digest `nguyen2020_electrode_tortuosity_factor` 가 `litdb/comparison_vs_ours_DEM.md` J 절에 `` `nguyen2020_…` `` 로 **줄여** 적혀 시험(전체 슬러그 부분일치)이 못 찾는다. litdb 세션(friendly 직접 쓰기) 영역이라 **안 고쳤다** — 그 세션이 전체 슬러그로 적으면 초록.
- ✅ **P1b 기계 대조 G1 PASS** (트랙 W_ad DFT · 1저자 = 사용자 · kgy · 사용자 붙여넣기 10-03) — CTRL 두 잡 (V2_top_fcc 2단계 입력 그대로 · bound 706 s · far 521 s) kgy–V100 |ΔW| **1.0e-7** J/m² (문턱 0.002) · ΔF bound −0.00027 · far −0.00014 meV ⇒ kgy pw.x (256293a3) = V100 (912d8c8f) 같은 W · V2·WAD-CC 와 같은 표에 놓는 조건 충족. 속도 V100 대비 **3.94× · 3.72× 느림**. 기록: `db/pipelines/adhesion_pipeline.json` (P1b state_text · log 70). · ⏩ 10-04 정정: 이 줄에 W 값 두 개를 적었었다 (/todo · 대시보드 · /adhesion 에 떴다 — 점착 W 는 화면에 안 싣는다) → 지우고 |ΔW| 만 남김 · 판정 불변
- 🟢 **P1b 1단계 이완 2/5 끝 (10-03 16:29 watch)** — top_fcc 37,470 s (10.4 h · 피크 13.8 GB) · top_hcp 16,565 s (4.6 h · 11.3 GB) · hollow_fcc 진행 177 분 (BFGS 13) · GPU 5.3 GB (출처 모를 잡 사라짐). ✅ **총 견적 (카드 §8)**: 이완 실측 top_fcc 10.4 h · top_hcp 4.6 h (피크 13.8 · 11.3 GB) → 남은 1단계 12–31 h (hollow_fcc 잔여 · s01 · N4 ×1.3) + 2단계 31 × (CTRL 평균 10 분 × 3–5) = 16–26 h ⇒ 끝 10-04 저녁 ~ 10-06 새벽 · 발사부터 총 1.9–3.2 일 (7 일 안 → kgy 그대로 · V100 이전 질문 없음). 기록 `adhesion_pipeline.json` log 71. ⏭ 1단계 5/5 → 러너가 2단계 입력 자동 생성 (P0 · INCOMPLETE 판정) → SCF 31 — 2단계 첫 잡 벽시계로 견적 재확인. ⏩ **10-04 15:08 watch** — 1단계 **7/7 끝** (N3 hollow_fcc 16,168 s · N3 s01 20,548 s · N4 top_fcc 35,014 s · 피크 9.6 GB) · 2단계 SCF 09:27 시작 · **6/31 끝** (개당 50–80 분 · 피크 7.8 GB) · Ed_p10 진행 · GPU 합계 6.7 GB (탐침과 공유) → 남은 25 ≈ 하루 (10-05 오후 · 어림). · ⏩ **10-05 2단계 31/31 끝 (kgy 13:35) · 회수 d2bfb55a · 재생성 대조 ✅ · 레포 집계 = kgy 집계 · G0·G1·G3·두께 PASS · G4 FAIL (k 9×9×1 축) → 카드대로 라벨 동반 · 새 계산은 1저자(사용자) 결정 대기** · 결과 기록 `db/properties/wad_agc_graphite_result_2026_10_05.json` (W 값은 거기에만 · 화면 안 실음) · 원장 log 74. · ⏩ **1저자 결정 (c)** — 대표 k 12×12×1 탐침 2 잡 (`D-2026-10-05-wad-agc-kprobe12` · 입력 k9 와 두 줄만 다름 · 판독 |ΔW| ≤ 0.01 → 9×9×1 수렴 · 헤드라인 불변 · run_kgy.sh STAGE=kprobe · 도구 selftest 54 · 깨기 2/2). · ⏩ **10-05 kgy 발사** (tmux agck12 · c704348b) — 첫 DRY_RUN 은 러너가 거부 (탐침 jobs.json 해시 칸이 k9 값 그대로 · 도구 버그) → 정정 9160143e (입력 바이트 불변 · selftest 57 · 깨기 4/4) · 15:39 watch: bound SCF 1 회째 · **k 점 74** (k9 41 · 예상과 일치) · GPU 합계 7.9 / 24.6 GB. · ⏩ **k12 탐침 끝 (21:30) · 판독 CONVERGED_AT_K9** (9×9×1 수렴 · 레포 재집계 일치 · 회수 365a53ae · 값은 결과 기록에만) → ⏳ 1저자 결정 (a′ 라벨로 닫기 / b 넷도 k9). · ⏩ **P1b 마감 (a′ · 사용자)** — 헤드라인은 사전등록 registry 평균 + 'G4 k FAIL · 9×9×1 에서 k 수렴 확인' 라벨 · 마감 카드 `db/properties/wad_agc_graphite_closed_2026_10_05.json` · 결정 `D-2026-10-05-wad-agc-graphite-closed` active · ⏭ DEM 회신 (라벨 동반). · ⏩ **P1b 마감 재개 ① (b) — 사용자 '지금 kgy 에서'** · 나머지 넷 (N3 registry 셋 + N4) 9×9×1 · 8 잡 · 결정 `D-2026-10-05-wad-agc-graphite-k9-registry` active · 판독 규칙 결과 전 고정 (10 잡 전부 OK → 헤드라인 교체는 새 마감 결정 · 아니면 (a′) 그대로) · 상한 30 h · ⏭ kgy 점검 블록 → 발사 (tmux agck9) → 회수 · DEM 회신은 그 뒤 (값은 결과 기록에만). · ⏩ **(b) kgy 발사 22:48:11** (tmux agck9 · DRY_RUN 통과 · 첫 잡 k 점 41 ✓) — li2s kgy 장부 구간 기록 (3 → 2 → 3 잡).
- 📨 **편지 CP 발송 (10-03 · 사용자 'codex 돌아왔다 cp 보내자' · 트랙 cascade = 사용자 1저자)** — `codex_CP_prompt_cascade_v7_probe_card_2026_10_01.md` 본문 그대로 (v7 탐침 카드 · Q-CP-1~5 · 인용 파일 4 실재 확인 · 결정 `D-2026-10-01-cascade-v7-probe-card` proposed 그대로). ⏭ 회신 → `codex_CP_reply_…` 원문 보존 → P0 처리 → 카드 비준 뒤에만 탐침 (GPU 0 · 회신 전 안 돌림).
- ✅ **li2s 유리 MD v2 — 10/10 끝 (10-03 · 사용자 watch 붙여넣기 · ⛔ 트랙 li2s = 외부 1저자)** — gabia 5/5 `[2026-10-03 16:56:59] ✅ T600 seed5 끝 · 33646 s · 피크 합계 43147 · 우리 1992 MiB · host 최저 44485 MiB` → `■ 큐 끝` (가드 발동 0) · kgy 5/5 (10-02 12:56:44). gabia 공존 예외 (4) `D-2026-09-30-gabia-uma-coexist-elastic-li2s-v2` 는 자기 조건대로 **16:56:59 소멸** — 원장 어휘에 '소멸' 이 없고 비준 다이제스트가 status_history 까지 덮어서 결정 항목은 안 건드렸다 — active 로 남지만 효력 없음 (CLAUDE.md 같은 줄 ⏩). ⚠ 처음에 status_history 에 한 줄 붙였다가 validate_canonical 이 '승인 이후 내용 변경' 으로 잡아 되돌렸다. 기록 `lpscl_smallcell_glass_md_v2_runlog_2026_10_01.json` `✅_완주_2026_10_03` · results_seen false. ⚠ **편지 CO 는 아직 초안(발송 대기)** 이고 카드가 '결과는 회신 CO 전까지 안 본다' 라서 판독은 CO 회신 뒤다. ⏭ ① 두 기계 인벤토리 (해시·크기·종료 코드만 · 결과값 출력 없음) ② CO 발송 (사용자) ③ 회신 뒤 판독.
- 📩 **편지 CP 회신 수령 (10-03 · 사용자 붙여넣기 · 트랙 cascade = 사용자 1저자)** — 원문 `kb/reviews/codex_CP_reply_cascade_v7_probe_card_2026_10_03.md`. **초안 그대로 실행 NO-GO · 온도 탐침 방향 조건부 GO**. P0-1 판독기가 온도 기록 불일치를 안 잡음 → ✅ **고침** (`judge_eprime.protocol_binding_errors` · 온도 일곱 곳 결속 + prod·dt·save · selftest 59 → 74 · 깨기 8/8 빨강 · v6 경로는 봉인 보존으로 안 건드림). P0-2 10 % 자격 기준의 통계적 역할 · P0-3 H0 → 40 런 자동 착수 끊기 · P1 골격 경보는 보조 지표 → ✅ **사용자 결정 4** (AskUserQuestion: 생산 400 ps · 쌍 실패면 다음 사다리 온도 · 탐침 시드 3·4 집계 제외 · 본 런 결속 + 경보 거부권) → 판독기 반영 (`select_probe_temperature` 계획 6 런/온도 · `main_v7` T* 는 탐침 산출물에서만 · selftest 91 · 새 규칙 깨기 9/9) · 개정 `db/properties/cascade_estimand_card_v7_probe_amendment_cp_2026_10_03.json` + 결정 `D-2026-10-03-cascade-v7-amend-cp` — ✅ **10-03 사용자 비준 (AskUserQuestion '비준') · v7 카드 결정과 함께 active** (탐침 상한 ≈ 141 GPU-h 추정 · 본 라운드 ≈ 471 GPU-h 추정 · 본 라운드 상한은 첫 런 전 다시 비준). ⏭ 400 ps 탐침 러너 작성 (태그 `<구조>__T<T>__s<시드>` · 계획 6 런/온도) → 실행 승인 (kgy · P1b 와 GPU 공유 여부 · 시점). 우리 재현 (합성 브라운 null · 실제 MD 아님): 200 ps 399/512 통과 = 회신과 같음 · **400 ps 254/256 · 800 ps 128/128** (같은 10 % · 같은 창) — 생산 길이가 표집 잡음을 줄인다. 대표 부모 추첨 = **C** (시드 20261003 · v5 값 본 A·B 제외). v7 결정은 proposed 그대로 · 탐침 GPU 0.
- 📚 **litdb 신간 3편 (10-03 · 사용자 '잘 크롭핑하고 논문에이전트' · 1·2번 심층 · 논문 에이전트 3 병렬 · 커밋·공유파일은 이 세션이 합침)** — `wu2026_asslsb_li2s_reaction_mechanisms_engineering_review` (*Chem. Soc. Rev.* 리뷰 · 그림 13/18 실독 · li2s 가설 원출처 Cronk 는 표 2 한 행뿐 · 경쟁 기전 둘(할라이드 편석 LiX-rich ref 101 · Li₂S–LiX 고용체 ref 125) · '탈리튬 장벽' 3.78/4.10 eV 는 홉 수 검산으로 장벽 불가 · ESW 축 미명명 4) · `nosrati2026_anion_engineering_sulfide_se_review` (*Small* 리뷰 · 15/15 실독 · `Table 1` 2행 = modelc 조성 20.2 mS/cm ↔ 홉 수 검산 700–1600 배 모순 · '할라이드·O → VBM↓ → 4.8 V' 는 B① 불성립 · 기계 방향 일치) · `sun2026_ml_sulfur_additive_lnmo_graphite_bdtt` (*JPCL* · SI XLSX 'HOMO (Hartree)' 열은 실제 eV · LUMO 단위 미확정 · GBR > SVR 미재현 · E_ads 상태 미선언 = 회신 N 외부 반례). INDEX 3 행 · 비교표 Ref key 3 · §J-52·53·54 · Nosrati 축별 행 10 (A3·B3·C2·D1·E1·F1). 크롭 52 장 (Nosrati 표 1 p.34·35 손 렌더). ⛔ INDEX_DEM·_DEM 은 litdb 세션 소관이라 안 건드림 (Wu 에이전트가 INDEX_DEM 등재 여부를 물음 → 합칠 때 litdb 쪽 판단). 웹앱 표면 시험(`test_recent_digests_are_on_every_litdb_surface`): 우리 세 편은 통과 · 빨강 1 은 시작 때와 같은 nguyen2020 (litdb 세션 digest · digested 10-03 · `comparison_vs_ours_DEM.md` 의 슬러그가 `nguyen2020_` 로 줄어 있음) — 우리 파일이 아니라 안 고침. ⏭ 원전 확보 후보: Nosrati ref 228 (modelc 조성 σ 원전) · 139 · 193 · 61 / Wu ref 113 · 101 · 127 · 59.
- ✅ **li2s v2 인벤토리 (10-03 · 사용자 붙여넣기 · 결과값 출력 없음 · ⛔ 트랙 li2s = 외부 1저자)** — 10 런 전부 rc 0 · 파일 7 · 중단 흔적 없음 · msd.json 해시 10 개 서로 다름 · 두 기계 드라이버 sha16 c3e2d358ee53cefa · gabia 예외 (4) 런별 피크 합계 최대 43,437 MiB (가드 46,000 안). 기록 `lpscl_smallcell_glass_md_v2_runlog_2026_10_01.json` `✅_인벤토리_2026_10_03`. 📨 편지 CO 초안에 **[10-03 덧붙임] 실행 상태** 단락 추가 (10 런 완주 · 결과 미열람 · 사용 ≈ 63 h + 35 h) — 발송은 사용자. ⏭ 합치기·판독은 CO 회신 뒤.
- 🧪 **ESW E2 (Wu digest §11-iii · 트랙 ESW = 사용자 1저자)** — E2a 는 계산 없이 답이 있다: 우리 hull 의 comp1 2.256 V 단계는 1.717 V 산물(Li₃PS₄ + Li₂S + LiCl)에서 Li₂S 만 S + 2Li 로 바뀌는 반응 ⇒ **우리 산화 onset = Li₂S 산화 전위**. E2b (0.246 V 원인 분해: 보정 MP2020/끔 × 상 제외 GG/없음) 블록과 결과 전 읽는 법 = `db/inputs/esw_e2b_li2s_2026_10_03/e2b_block_gabia.sh` (gabia uma env · CPU 1 분 · 로컬 가짜 엔트리 시험 통과). ✅ **실행 (10-03 · 사용자 붙여넣기 · 107 entries)**: 대조 2.256 V 재현 · 네 칸 모두 onset = Li₂S 산화 전위 · 보정 끄면 −0.252 V (= Li₂S S 보정 −0.503 eV ÷ 2 · 보정 끈 진단값이 문헌 2.00–2.01 V 와 0.01 V 안) · LiS₄ 는 보정 켰을 때만 −0.116 V ⇒ **0.246 V = MP2020 황 음이온 보정**. 결과 `db/properties/esw_e2b_li2s_correction_2026_10_03.json`. ✅ 1저자 결정 '원인 확인으로 갱신 · 등급 유지' → `HZ-esw-reduction-limit-label` 에 10-03 키 · 비교표 §B① 행 · J-52 · Wu digest ⏩ (CONDITIONAL 유지 · RESOLVED 는 남은 조건 확인 뒤). E3 (LPSCl|S₈ 계면 반응성)은 `interface_reactivity_v2.py` 에 상 제외 옵션이 없어 우리 ESW hull(GG 3상 제외)과 어긋난다 → 도구 확장 뒤. E4·Br-rich·Se 등과 li2s L1–L3 은 보고량 카드·결정(li2s 는 외부 1저자) 먼저.
- 📚 **litdb 신간 2편 (10-03 · 사용자 '어떻게 neb 진행했는지 … 우리랑 뭐가 다른지' · '마지막 dft section 논리 전개' · 논문 에이전트 2 병렬)** — `cao2026_dual_binder_18um_sulfide_electrolyte_film` (*Adv. Mater.* · §J-55 · NEB 감사: VASP PBE-D3 CI-NEB 0.55/0.85/1.20 eV 가 자기 실측 σ·Ea 와 홉 수로 **10⁴–10¹⁵ 배** 모순 · 이미지 수 4↔7 · 'LiTFSI-PMEMA' 모형에 TFSI 없음·PMEMA 아닌 사슬 · 고분자 계산 방법 0 줄 · 정렬 Cl@4a · 전하·끝점 미기재 = 우리 SEI NEB 철회 축 · 우리와는 '다른 양'(0 K 한 경로 vs MLIP-MD 유효 Ea · 상대값 정책)) · `qi2025_high_voltage_limits_halide_sulfide_assb` (*J. Energy Chem.* · §J-56 · DFT 절 논증 10단계 중 지지 1 (LPSC–NCM 비호환) · `Fig. 6a` 'LZC' = 원료 대리 · LiNiO₂/Li₀.₂₅NiO₂ = 4.2/4.5 V 가 아니라 방전/충전 · NiO 1.97 '절연' vs ZrO₂ 3.40 '전도' 자기모순 · LZPO 우위 = `Table S2` 순환 · 닫힌계 = 우리 `--closed` 모드). INDEX 2 행 · Ref key 2 · §J-55·56 · 축 행 Cao A1·B1·C1 + Qi B6·D3. 크롭 정정: Cao S10 손 크롭·S4 교체·재크롭 14·표 3 / Qi 손 크롭 4 (S13·S16·S20·S23)·재크롭 2·SI 캡션 21 복원. 📝 Cao 의 DEM 축 제안 (기공 34.99→14.36 % · 바인더별 σ 3.23/2.67/1.81/1.56/0.42 · 막 ASR vs 셀 분극 · `Table S3` 건식막 13 편)은 `comparison_vs_ours_DEM.md` 가 litdb 세션 소관이라 **안 넣음** — 합칠 때 litdb 쪽 판단 (digest 는 webapp 판정 track = dft). ⚠ **에이전트 사고 1 건**: Qi 에이전트가 멈춘 자기 명령을 끄려고 컨테이너 안에서 `pkill -f "rev"` 를 썼다 (CLAUDE.md 금지 패턴 · 이름으로 죽이기) — 자기 셸만 죽고(exit 144) 그 시각 긴 잡 없음 · Cao 에이전트 정상 완료 · `git fsck` 연결성 이상 없음. 원격 기계와 무관. 🔧 보고된 결함 (고치지 않음 · 후보): ① `webapp/data.py::paper_figure_notes` 가 그림당 주석 3 개에서 먼저 자르고 나중에 정렬 → 앞 절에서 그림을 인용하면 `## Figure set` 표 행이 빠진다 (정렬 뒤 자르면 해결) ② `extract_figures.py` 가 1.5 pt 미만 선 경로를 걸러 평평한 선 그래프를 놓치고, 2 배 줄간격 SI 캡션을 첫 줄에서 자른다.
- 🧭 **cascade v7 탐침 러너 작성 · kgy 실행 승인 (10-03 · 사용자 '그리고 CP 탐침 러너를 언제 쓸지 정하는 거야. 지금 kgy에서 돌리자' · 트랙 cascade = 사용자 1저자 · 통지할 제3자 없음)** — `tools/doping/run_cascade_v7_probe.py` (매 런 전 `judge_eprime --probe` 의 next 하나만 · T* 규칙은 판독기 한 곳 · T*·사다리 소진이면 멈춤 · **본 라운드 안 띄움** · 상한은 원장 cost_cap 141 · D 는 화면·감시에 안 나옴) · selftest **81 ✓** (음성 포함) · 깨기 **26/26 빨강**. ⚠ selftest 가 잡은 함정: 판독기 `_same` 은 |b| < 1 에서 절대 허용오차라 dt(ps) 0.001 = 0.002 로 봤다 → 러너는 전용 `dt_matches` · 판독기 자신의 사용처 6 곳은 온도·≥2 fs 라 영향 없음. 실행 기록 `db/properties/cascade_v7_probe_runlog_2026_10_03.json` (발사 칸 비어 있음). kgy 는 P1b pw.x 와 GPU 공유 — 넘치면 P1b 러너가 자기 잡을 멈춘다 · 공유로 단가가 오르면 상한이 12 런 전에 걸린다(멈추고 보고). ⏭ 사용자: 사전점검 블록 (새 worktree `~/wt_cv7probe_1003` · selftest · dry_run · 아무것도 안 띄움) 붙여넣기 → 발사 블록 (tmux `cv7probe`). ⏩ **10-03 20:24:38 발사** — dry_run 통과 (kgy selftest PASS · 준비 3 구조 입력 해시 = repo · 판독기 selftest PASS) → tmux `cv7probe` · 러너 PID 1960683 · 첫 런 `H0_host__T800__s1` (GPU 합계 5,271 → 7,834 MiB · 첫 외삽 끝 10-04 07:10). 감시 `python3 ~/bin/cv7_watch.py [--loop 300]` (`tools/doping/watch_cv7probe.py` · D 없음 · 러너 worktree 안 건드림). ⏭ 런이 끝날 때마다 판독기가 다음을 고른다 — 사람 손 없음 · 멈춤 코드가 뜨면 그때 본다. ⏩ **10-04 13:58 watch** — `H0_host__T800__s1` 10.72 GPU-h · **자격 미달** (부창비 [1.72, 0.86, 0.84] · 골격 static · 사건 17117 · T 802.9 K) ⇒ **800 K 탈락** (나머지 5 런 안 돎) → `H0_host__T1000__s1` 65 % (끝 ≈ 17:39) · 누적 10.72 / 141 · 단가 실측 10.72 → 12 런 상한 안. ⏭ 1000 K H0 s1 미달이면 사다리 소진 → v7 열지 않음. ⏩ **10-04 17:59 watch** — `H0_host__T1000__s1` 10.50 GPU-h · **자격 통과** (부창비 [1.16, 0.99, 0.92] · 첫 조각 1.16 은 위 문턱 1.2 까지 0.04 · 골격 static · 사건 23936 · T 1000.1 K) ⇒ 1000 K 계속 · 판독기 next = H0 s2 (17:38:54 발사 · 끝 ≈ 10-05 04:01) · 누적 21.22 / 141 · 단가 실측 [10.72, 10.50] → 1000 K 남은 5 런 ≈ 53.6 (누적 ≈ 74.8 · 상한 안). ⏭ 1000 K 남은 5 런 (H0 s2 → P1_Al2O3_C s3 · P2_Al2S3_C s3 · 같은 쌍 s4) 하나라도 미달이면 사다리 소진 → v7 열지 않음 · 전부 통과면 T* = 1000 K (≈ 10-06 밤 · 어림 · 본 라운드는 러너가 안 띄움).
- 📩 **회신 CO 수령 (10-04 · 사용자 붙여넣기 · ⛔ 트랙 li2s = 외부 1저자 · 결과 미열람 상태)** — 원문 `kb/reviews/li2s1a_CO_reply_li2s_glass_v2_card_2026_10_04.md`. 방향 확인 + 판독 전 고칠 것: 800 ps σ 도 **'b_min 에 닿았으나 여전히 하한'** · 두 온도 **공통 b 256 열** (잣대 차이 표시) · **끝 두 b 에서 통과가 한쪽뿐이면 경계** · 온도마다 **σ 거리 다섯** (near-miss) · 550 K 가 뒤집히면 마감에 '옛 런이 틀렸던 것이 아니라 당시 해상도로는 선언할 수 없었던 것' · 대조 계 후보 **a-Li₃PS₄ 유리** (기록만) · **골격 게이트 숫자** (P 이탈 프레임 ≤ 5 % · S 소속 이동 0 · S–S < 2.30 Å 0) · 기계 효과 = 궤적 잡음 · 옛 550 K β 기술 비교 · **보조 창 50–200 ps 기록 열**. → 개정 `lpscl_smallcell_glass_md_v2_amendment_co_2026_10_04.json` · 결정 `D-2026-10-04-lpscl-smallcell-glass-md-v2-amend-co` (**proposed**) · 판독 도구 결과 전 커밋 (`msd_diffusive_check` c2_verdicts common_b/two_end opt-in · `quench_ss_event --production` · 새 `glass_v2_readout.py` · selftest 217 · 42 · 20 · 깨기 12/12 빨강). ⚠ 잠정 둘: 골격 게이트를 이 묶음에도 거는가 (우리 읽기 = 기록만 · 둘째 묶음부터) · seed5 담금질 결함 (PS₃ · S–S 2.03 Å) 을 첫 프레임 대비로 읽는가. ⏭ 사용자 비준 (카드 v2 + 개정 CO · 골격 범위 선택) → 합치기 (kgy 5 → gabia) → 판독 한 번 → 외부 1저자에게 판독 편지 (잠정 둘 포함). ⏩ **10-04 비준** (사용자 = 카드 저자 · '비준 · 판독으로' · 골격 '기록만 · 게이트는 650 K부터' — 잠정) → 두 결정 active · 판독은 `--framework record`. ⏭ 합치기 블록 (kgy → gabia `.incoming` · 체크섬 · sha16 대조) → 판독. ⏩ 10-04 합치기 ✅ (5 런 체크섬 같음) · 첫 판독 시도는 selftest 실패(미니 트리에 드라이버 없음 · 블록이 tail 의 성공을 봄)로 **결과 전에 멈춤** → 판독 도구 정정 (오류·결측 런이면 갈래 보류 · rc 3 · 드라이버 같이 꺼냄) · 기록 runlog `⚠_판독_도구_정정_2026_10_04_결과_전`. ⏩ **10-04 판독 (gabia · fa729b30 · rc 0)** — N₅₅₀ **2/5** (seed4·5 통과 · seed1 +1.85σ near-miss · seed2·3 경계) · N₆₀₀ **5/5** → **갈래 v2-2 (규칙 적용 · 확정은 외부 1저자)** · 공통 b256 으로도 v2-2 (잣대 차이 아님) · 옛 사다리면 550 K 4/5 (참고) · 보조 창 50–200 β 0.91–1.03 (10/10 구간 안 · 기록) · 골격 첫 프레임 대비 0/10 (seed5 는 글자 그대로만) · D 상대 산포 IQR 7.5 % · 3.5 %. 기록 runlog `✅_판독_결과_2026_10_04`. ⏭ 골격 세부 회수 → 판독 편지 → 회신 뒤 마감. ⏩ 10-04 세부 회수 ✅ (골격 첫 프레임 대비 P 변화 프레임 최대 0.6 % · S 이동 0 · 새 S–S 0 · seed5 담금질 결함만 글자 그대로 · 생산 T 정상 · 첫 시도 결과 줄 0) → 📨 **편지 CQ 초안** `kb/reviews/li2s1a_CQ_prompt_li2s_glass_v2_readout_2026_10_04.md` (Q-CQ-1 갈래·문장 · 2 보조 창 문장 · 3 골격 잠정 · 4 다음 설계 · 5 p90² 기록) — 사용자 발송 대기.
- 📅 **주간 정리 09-28 ~ 10-04 게시 + 화면 갱신 (10-04 밤 · 사용자 '10월 28일~오늘까지 진행했던 부분 주간보고 추가하고 webapp갱신하자' — 9월 28일로 읽음 · 지난 호 09-21~27)** — `kb/reports/weekly_2026_10_04.md` (`/weekly` 기본 문서 · 처음 보는 사람용 · 한눈에: 커밋 167 · 결정 25 · 회신 6 · 마감 3 · 새 citable 0 · digest 33 · W·D·σ·Ea 값 없음) · 그림 `tools/figures/fig_weekly_2026_10_04.py` (li2s v2 판정 · cascade 부창비 v6 vs v7 · selftest 양성 49 · 음성 12 · 가드 다섯 지워 빨간불 5/5) + CEI 그림 재사용 · Origin CSV 2. 화면: /li2s 요약 절 v2 줄 (잠정 · 숫자는 v2 실행 기록 자리표시 3 · 시험 +3 · 깨기 3/3) · /cascade/rebuild §17 v6 마감 · §18 v7 탐침 · §19 화면 · /adhesion P1b 로그 2 · /log 09-25~10-04 빈 구간 (커밋 298 실측). ⚠ **정정 (내 실수)**: 10-03 에 P1b 기계 대조 CTRL 두 잡의 **W 값 두 개**를 adhesion 원장(log 70 · state_text)과 이 파일 G1 줄에 적어 /adhesion · /todo · 대시보드에 떴다 → 지우고 |ΔW| 만 남김 (판정 불변 · 로그에 정정 기록). ❓ **남이 적은 W 값이 화면에 남아 있다** (안 고침 — 남의 줄 · 봉인 결정): WAD-CC 결정 요약(비준) · 09-30 로그·⏭ 줄의 C–C 값 · 인용위험 문구의 SE|SE 값 — 사용자 판단 대기. · ⏩ **10-05 사용자: 화면 반영은 복귀 머지 뒤** (*"또 혼선이 올 수 있으니까 webapp에는 나중에 반영하자"* — 로컬 체크아웃을 대피 브랜치로 안 옮김) → 머지 요청·복귀 카드에 '머지 뒤 /weekly · /li2s · /cascade/rebuild · /adhesion · /log 확인' 을 넣는다.
- 📚 **litdb 신간 2편 (10-05 · 사용자 '이거 논문에이전트 부탁할게요' · '그다음 이거' · 논문 에이전트 2 병렬 · 크롭·합치기·커밋은 이 세션)** — ① `yuan2026_layered_composite_electrolyte_stress_homogenization_li_metal` ([Yuan26LCE] · *Nat. Commun.* in press · PEO-LiTFSI + 2D 비정질 SiO₂ 층상 막 · INDEX EXTERNAL · §C 기계 ⛔ 행 · **§J-57**) — 본문 그림 6/6 · 재크롭 5 (도구가 윗띠를 자름 · Fig. 4·5 패널 누락) · 손 크롭 34 (SI 글꼴 인코딩 깨짐 · Fig. 6 도구 누락 · Table S8 오탐 교체) · Sup2 DFT 구조 · Sup3 원자료 22 시트 재분석 (`dataset_summary.csv`). 판정: '응력 균질화' 는 원자료상 '압력 증가가 1/4' 까지 (두 셀 CV 같음) · 🔴 DFT 3.11 eV 는 1-배위 Si 단글링 본드 포화 (구조 감사) · FEM 시간축 미정의 · PFM 4 M ↔ 실조성 ≈1.2 M · t⁺ 무보정 · **DEM 쪽에 더 걸림 → DEM 표면 등록은 DEM 세션 몫** (안 건드림). ② `kim2026_electrolyte_interfacial_reactivity_alloying_anode_pulverization` ([Kim26BiSEI] · *Adv. Energy Mater.* · Na‖Bi 합금 음극 · EC/PC vs TEGDME · INDEX EXTERNAL · §H 관측창 행 · **§J-58**) — 34/48 실독 · 손 크롭 2 · 동영상 3 은 정지 프레임만 · 🔴 그림 표지·표 내부 모순 4. build_index --check 0 · DFT 201/201 편입 · 웹앱 637 passed. digest 날짜 10-05 (주간 정리 09-28~10-04 의 33 편과 안 겹치게). ❓ **사용자 결정 후보 (결정 아님 · 트랙 = 우리 DFT 기준선 · 사용자 1저자)**: (가) 짧은 MD '무반응' 문장마다 관측창 Ea_max = kT·ln(ν₀t) 한 줄 (홉 수 검산의 거울상 · 우리 T3 계획 ≈0.37 eV) (나) 화학결합 규모(≳2 eV) 흡착값은 공개 구조가 있으면 결합 자리 배위수부터 센다 (다) 원자료가 공개되면 그림이 아니라 시트로 다시 잰다 · Ea 차 ↔ σ 비 한 줄 정합.
- 🗂 **점착 W 값 정리 PPT 2 장 (10-05 · 사용자 '지금 까지 나온 W 값 종류 관련해서 표로 작성해줘 ppt sheet로 (UMA, QE 구분해서)' · 트랙 W_ad = 사용자 1저자)** — 생성기 `tools/figures/slide_wad_w_table_2026_10_05.js` (pptxgenjs · **숫자 없음** — 결과 기록 5 개(`wad_cc_graphite_result` · `wad_aprime_pilot_result_v2`·`v4` · `wad_sese_4L_result` · `wad_se_pairs_uma_result`)와 점착 원장에서 읽고 게이트 상태를 확인 · 다르면 안 만든다 · selftest 양성 7 · 음성 9). ① QE: WAD-CC (DEM 두 시나리오) · V2 Ag|그래핀 (G3 FAIL 라벨) · V4 벤젠 조각 (eV/조각 · J/m² 환산 금지) · SE|SE 4층 (경보 · DEM 금지) + 진행·대기 (P1b · V5) ② UMA: SE 쌍 4 종결 (registry 범위 · ATM 열 · 12 Å) + V2 방법 대조 + 라벨 상자 (카드 1a). 산출 pptx 는 세션 scratchpad → 사용자 전달 (sha16 f37a8a60bb0030c0) — **레포·화면에 안 올림** (점착 W 화면 규율). 렌더 QA 3 회 (겹침 · 낱말·숫자 끊김 고침) · validate 통과.
- ⚖ **상시 규칙 둘 비준 (10-05 · 사용자 '권고대로 진행' · 트랙 = 우리 DFT 기준선 · 사용자 1저자)** — ① `D-2026-10-05-md-observation-window`: 짧은 MD 의 '반응·분해 없음 · 안정' 에 관측창 Ea_max ≈ kT·ln(ν₀·t) 한 줄 (홉 수 검산의 거울상 · 구현 `tools/sei/collect_neb.py::observation_window` · `--obs_window` · selftest +8 · 깨기 3/3 빨강 · 계기 kim2026) ② `D-2026-10-05-adsorption-site-coordination`: ≳ 2 eV 흡착·결합에너지는 공개 구조가 있으면 결합 자리 배위수부터 (저배위면 '그 자리 포화 에너지' 로만 · 계기 yuan2026 3.11 eV = 1-배위 Si). 둘 다 active (digest 결속 · validate ✅ 111 건) · CLAUDE.md §데이터 규율 홉 수 줄 아래 두 줄. ⏭ 우리 T3 반응 MD 를 돌리면 '무반응' 문장마다 관측창 줄 (≈ 0.37 eV @ 20 ns · 350 K).
- 📩 **회신 CQ 수령 (10-05 · 사용자 붙여넣기 · ⛔ 트랙 li2s = 외부 1저자)** — 원문 `kb/reviews/li2s1a_CQ_reply_li2s_glass_v2_readout_2026_10_05.md`. **v2-2 확정** · 마감 문장 끝 절 좁힘 (*'…550 K 는 800 ps 로도 과반이 게이트를 통과하지 못했다 (N₅₅₀ = 2/5 · 나머지 셋은 모두 경계이며 미통과는 없다). 이 프로토콜에서 게이트를 안정적으로 통과하는 온도는 600 K 이며, 550 K 는 문턱 부근이다.'*) · 늦은 창 한 줄 (10 런 0.909–1.029 · 해석 없음) · 골격 ③ 에 일시 변화 수도 게이트 (문턱 따로 · 눈금 런당 0–2) · **여기서 닫지 않는다 → 다음 = 대조 계 a-Li₃PS₄ 유리 (5 시드 · 600 K 400 ps · 같은 게이트 · D 상대차)** · 650 K·Ea 는 그 뒤 별도 카드 · p90² 따로 재서 넣기 + 도구 누락 기록 · 산포 보고량. → 마감 `db/properties/lpscl_smallcell_glass_md_v2_closed_2026_10_05.json` · 결정 `D-2026-10-05-lpscl-smallcell-glass-md-v2-closed` **proposed (사용자 비준 대기)** · 회신 해설 검산 셋 (600/650 1/kT 간격 1.49 ≠ 1.3 · 600 K seed2 늦은 창 0.931 → 0.909 하락 · 산포 IQR 은 줄고 max/min 은 1.22 → 1.26 로 커짐 — 판정 영향 없음 · 다음 편지에서 알림). ⏭ ① 비준 ② p90² 측정 (gabia 읽기 전용 · 10 런 · 50 ps 창 · 결과 전 형식 고정 — 블록은 요청 시) ③ 대조 계 보고량 카드 초안 → 편지 CR ④ /li2s 화면 반영은 복귀 머지 뒤. · ⏩ **비준 10-05 · active** (AskUserQuestion '비준 (active)' · 다음은 '둘 다' — p90² 블록 먼저 → 출력 기다리며 대조 계 카드 초안). · ⏩ p90² gabia 발사 10-05 11:24:22 (tmux p90v2 · 도구 054c295e sha16 46eff8d3 · selftest PASS · 120 창) · 대조 계 카드 초안 `lpscl_smallcell_glass_control_li3ps4_estimand_2026_10_05.json` + 결정 `D-2026-10-05-lpscl-smallcell-glass-control-li3ps4` proposed + 편지 CR 초안 (`li2s1a_CR_prompt_…` · Q-CR-1~6 · 사용자 검토 · 발송 대기). · ⏩ **p90² 측정 끝 (10-05 11:25:30 · 120 창 · 실패 0 · summary sha16 bc1ab31e77ff95ca)** — 600 K 초과 창 35/40 (런 중앙 55.2–61.2) · 550 K 29/80 (런 중앙 45.3–48.5) · 마감 §4 `✅_측정_2026_10_05` · 편지 CR §0 반영 (기록만 · 판정 무관). · ⏩ **회신 CR 수령 (10-05)** — 원문 `li2s1a_CR_reply_…` · 검산 셋 수용 (CQ 회신 머리말 정정 줄 · v2 마감 확인 줄) · 카드 개정 결과 전 (R ≥ 4 시드 · 검출한계 모의 기준 R₅₀ 1.20 / R₈₀ 1.25 · B 두 배 1.30 / 1.50 · 골격 게이트 600 K · 일시 변화 ≤ 5 · c2 1차 관측 · N_eff · 밀도 −15 % 단서 · T₅₀ (A ≈ 384 K) 차 ≥ 100 K 사전 문장 · 대조표) · 판독 도구에 R·검출한계 (`ratio_boot` · `ratio_detect_limit` · 같은 부트스트랩 · selftest R 11 · 깨기 2/2) · 결정 proposed → **사용자 비준(실행 승인) 대기** · 실행 전 남은 것: 판독 대조 모드 (B 읽기 · N_eff · 골격 문턱 · p90² · T₅₀ · 대조표) · 담금질·MD 러너 · gabia 공존 결정. · ⏩ **비준 10-05 · active** (AskUserQuestion '비준 + 실행 준비 시작' · 대조 계 카드 결정 digest 결속). · ⏩ **10-05 B 담금질 kgy 발사** (tmux li3ps4q · c704348b · START 15:35:59 · 시드 1→5 차례로) — 발사 전 러너 중복 실행 가드 배선 정정 (`--out_root $RUN` · 살아 있는 프로세스 시험 · selftest 13 · 깨기 3/3) · 기록 `db/properties/lpscl_glass_control_li3ps4_runlog_2026_10_05.json`. · ⏩ ⚠ **비용 견적 오류 (10-05 19:21)** — seed1 melt 100 ps 가 222.9 분 (kgy 3 잡 공유) ⇒ 시드당 ≈ 33–39 h · 카드 §6 '시드당 3 h · 15 GPU-h' 는 A 의 잰 적 없는 어림을 옮긴 것 (실측 장부 28.7–47.0 h 를 안 봤다) · 점유 환산으로도 담금질 ≈ 70–80 + MD ≈ 40 > 총상한 80 → **사용자 결정 대기 · 외부 1저자 동의 필요** (runlog `⚠_비용_견적_오류_2026_10_05`). · ⏩ 사용자 **'계속 + 편지'** (실행 승인 · 잠정) → 결정 `D-2026-10-05-lpscl-smallcell-glass-control-cost` proposed (셈법 점유 환산 · 상한 140 제안 · active 전에는 80 에서 시드 끝 멈춤) · 편지 CS 초안 `kb/reviews/li2s1a_CS_prompt_li2s_glass_control_cost_2026_10_05.md` (발송 대기). · ⏩ **편지 CS 발송됨** (사용자 · 10-05 · 발송판 `kb/projects/li2s_glass_control_cost_letter_CS_send_2026_10_05.md`) → 회신 CS 대기. · ⏩ **회신 CS 수령 (10-05)** — 원문 `kb/reviews/li2s1a_CS_reply_li2s_glass_control_cost_2026_10_05.md` · kgy 는 등분으로 상한 비교 (과대평가 = 보수적 · 벽시계 병기) · **140 수용** + 80 이 틀린 이유 기록 (템플릿 §4-c 신설) · MD 재견적 v2 장부 벽시계 43.2 h · 등분 19.2–23.1 GPU-h · 개정 `…_amendment_cs_2026_10_05.json` · ⏳ 사용자 선택 둘 (상한 140/160 · 넷에서 멈출 때) → 비준. · ⏩ **비준 10-05 · active** (사용자 '140 유지' · '다섯째를 마저' · 지문 결속 a01f331c) — 총상한 140 (등분 점유 · 벽시계 병기) · 넷에서 멈추면 다섯째 하나 결과와 무관 · 추가 ≤ 16.5. · ⏩ **담금질 gabia 로 나눔 (10-05 · 사용자 'gabia에서 진행하자')** — A 와 같은 시드–기계 대응 (kgy seed1·2 · gabia seed3·4·5) · 공존 예외 (5) `D-2026-10-05-gabia-uma-coexist-elastic-li2s-control` (탄성 13_m 옆 · 한 번에 하나 · 예외 (4) 가드 + pmon 점유 표본) · 러너 MACHINE=gabia (selftest 27 · 깨기 8/8 — `tail | grep -q` pipefail 함정 확인·차단). · ⏩ **gabia 발사 10-05 20:48:40** (tmux li3ps4g · seed3 → 4 → 5 · 17aced0b6) — 점검 ✅ (탄성 최신 strain_13_m.out 1 분 전 · pmon 0/99) · 첫 watch GPU 합계 42,649 MiB (가드 46,000) · kgy 는 B/seed3·4·5 표시로 seed2 뒤 멈춤.

### ⏭-NOW-z5. 2026-10-02 밤 — **friendly 토큰 소진 → 서브 대시보드로 대피 (인계 카드) · P1b kgy 발사 블록 전달**

- 📦 **대피 인계 카드** `kb/projects/handoff_2026_10_02_evacuation.md` — §0 = 서브 대시보드 세션에 붙일 프롬프트 (브랜치 · 점검 기대값 · 상태 · 충돌 안 나게 · 돌아가기 · 운영 규칙) · §3 원격 · §4 바로 쓸 kgy 블록 (G1 기계 대조 · 총 견적 · 실패 시 · 원자료 회수).
- ⛔ **충돌 0 의 조건**: 이 카드를 담은 커밋이 friendly 의 마지막 커밋이다 — 대피하는 동안 friendly 에 아무도 쓰지 않는다 (원격 push 도 대피 브랜치로). 복귀 = `git merge --ff-only`.
- ⚠ **friendly 에 쓰는 세션이 하나 더 있다** — `session_01H191Ni4xzj9H5ftstAm7Ft` (litdb tortuosity 묶음 · 10-02 16:38·18:22 UTC 커밋 둘 · 이 카드는 그 위에 얹음). 그 세션이 계속 쓰면 복귀는 `merge --no-ff` (litdb/ DEM 쪽 파일만 고쳐서 겹칠 파일은 적음 · 대피 세션은 그 파일을 안 건드린다).
- 원격 마지막 실측 10-02 22:05 KST (kgy 점검 · DRY_RUN rc 0). P1b 발사 블록·watch 는 줬고 **발사 출력은 못 봤다** — 다음 세션은 사용자 출력으로만 갱신.

### ⏭-NOW-z4. 2026-10-01 — **cascade D_rel 파일럿 마감 (v6 방법상 무효 · 자격 0/40) · 판독기 곡선 정의 정정**

- 🔒 **cascade D_rel 파일럿 닫음 (트랙 cascade · 사용자 = 1저자 · AskUserQuestion '방법상 무효' · '마감 + 재개 조건')** — 마감 기록 `db/properties/cascade_d_rel_closed_2026_10_01.json` · 라운드 결과 `db/properties/cascade_v6_round_result_2026_10_01.json` · 결정 `D-2026-10-01-cascade-d-rel-closed` (active). v6 41/41 런 끝 (242.10 / 320 GPU-h) → 자격 **0/40** (① D_inc plateau 40 · ② 부창 기울기비 40 · ③ 사건 수 0 · 검사 불가 0) → 유효 부모 0 → 구간 판정 없음. MSD 가 2–100 ps 내내 아래로 휨 (추세 음 40/40 · 부창비 중앙 2.25 · 0.78 · 0.49) · 무도핑 H0 1 런도 같은 방향. 화면 `/cascade` 판정 밴드에 실림 (test_v3_cascade_sdcp 33/33 · 깨기 확인). ⛔ 재개 사유가 아닌 것: v6 런 연장 · 다른 창 재판독 · 문턱 완화 · 자격 무시 가정계산.
- ⛔ **판독기 결함 (조용히 틀린 경로)** — 첫 판독 (a9e123ab5) 이 msd.json 의 옛 곡선 (단일 시간원점 · 실험실 좌표 · 골격 COM 미제거) 을 읽었다. 카드 v4 §2 (v5 · v6 승계) 는 골격 COM 제거 · 시간원점 평균. 결과 보기 전 고침 `f0a0e16ad` (궤적에서 · 교차확인 · selftest 47/47 · 깨기 5 종) → 재판독도 0/40. v5 가정계산 (0.688 · 1.381) 도 옛 곡선 — v5 결과 기록에 덧붙임.
- ⚠ **속도시험 H0 런에 자격을 안 걸었다** — 걸었으면 40 런 전에 멈췄다 (H0 부창비 3.27 · 0.65 · 0.11). v5 카드의 H0 게이트가 v6 로스터 축소 때 빠졌다 → CLAUDE.md §계산 규율 한 줄.
- ⚠ **같은 날 정정 — OCV 빈칸은 결측이 아니라 '교환 0 구간 없음' = 안정창 없음 (트랙 ESW · 사용자 = 1저자 · AskUserQuestion 둘 다 권고안)** — 옛 batch 는 OCV 를 `min(V | evo == 0)` 로 적고 그런 단계가 없으면 None 을 남겼다 (82/82 기록 산화·환원 값 있음 · 오류 0). 내가 오전에 '자료가 없어 판정 불가' 로 잘못 설명해 결정이 났었다. ⇒ 깔때기 G2: 21 종 **탈락(안정창 없음)** · 판정 불가 0 (숫자 89→89→68→41→25→0 그대로) · `v3_pinned` 82 행 reduction_limit_V · window_V = null + edge_note (현행 esw_window_edges 출력과 같다 · 옛 값 legacy 보존) · 결정 `D-2026-10-01-cascade-esw-no-stable-window` (오전 결정 amends) · 인용위험의 '82 행 재실행 필요' 오진 정정 · 감사 원장 재고정.
- 📝 **D_rel v7 탐침 카드 초안 (proposed · 트랙 cascade = 사용자 1저자 · AskUserQuestion '탐침 카드부터 쓴다')** — `db/properties/cascade_estimand_card_v7_probe_2026_10_01.json` · 결정 `D-2026-10-01-cascade-v7-probe-card` (proposed). 온도 하나만 바꾼다 (600 K → T* · 사다리 800 → 1000 K · v6 준비 구조 재사용). 탐침 = 무도핑 H0 두 시드가 v6 와 같은 자격을 먼저 통과 + 골격 경보 ok 인 가장 낮은 온도 · 한 시드로 정하지 않음 · 사다리 건너뛰지 않음 · 출력에 D 안 찍음 (`judge_eprime.py --probe` · selftest 음성 · 깨기 확인). 탐침 상한 30 GPU-h (kgy). ⏳ 외부 리뷰 (마감 §5 ①) · 사용자 비준 · 탐침 실행 승인 — 그 전엔 GPU 0. · ⏸ **편지 CP 발송 보류 (2026-10-02 · codex 토큰 없음 · 사용자가 기억해 두기로)** — 카드는 proposed 그대로 · GPU 0
- ✅ **kgy 원자료 푸시 (65942718d)** — `db/raw/cascade_v6_2026_10_01/` · repo 재확인: manifest sha 5/5 · 런 41 · 궤적 sha 41 · n_frames 2000 · 판독 0/40 (도구 f0a0e16ad clean) · worktree `/tmp/wt_cv6raw` · `/tmp/wt_cv6judge` · tmux `cv6j` `cv6j2` 정리 끝. ⚠ 첫 push 는 내 블록 탓에 실패 — push 뒤 줄이 Username 으로 들어갔다 (가드가 커밋을 남겨 손실 없음 · CLAUDE.md §소통).
- ✅ **웹앱 cascade 화면 fail-closed 해제 (09-22 부터 · test_webapp 3 건) — 트랙 ESW · 사용자 = 1저자 결정** — 원인: 09-22 ESW 정정 A 가 `v3_pinned` 만 재유도하고 깔때기 파일들엔 머리 경고만 달아 감사 원장 해시 4 개가 깨졌다. 깔때기 G2 는 옛 창(계통적으로 넓음)으로 판정돼 있었다. ⇒ `build_screening_funnel.py` 가 **정정 창 ox − ocv** 로 G2 판정 (OCV 없는 행은 옛 창을 상한으로만 — 상한 < 0.05 V 확정 탈락 5 · 그 밖 **판정 불가 16** (사용자 AskUserQuestion '판정 불가로 둔다') · 옛 창은 `window_V_legacy` 로 보존 · selftest 6 · 깨기 3) → 89종 깔때기 재생성 **89→89→68→41→25→0** (옛 89→89→84→45→28→1 · G4 끝점 28 → 25: SiS₂ · WO₃ · MoO₃ 빠짐 · 최종 WO₃ → 없음) → 감사 원장 재생성 (4 파일 출처·한계 기재 · `--check` 통과). OCV 있는 68 종은 정정해도 판정 그대로 (정정 창 최소 0.082 V). 47종 역사 스냅샷 · `b2o3_esw.json` 은 재생성 안 함 (머리 경고 · 데이터 불변). 화면의 깔때기 숫자 **사본**(`CASCADE_V2_META` 89–89–84–45–28–1 · endpoint 28)을 지우고 `_derive_funnel_v2_meta()` 가 JSON 에서 채운다 (시험 3 · 깨기 확인). 결정 `D-2026-10-01-cascade-funnel-esw-corrected-window` · 인용위험 `HZ-esw-reduction-limit-label` 에 10-01 덧붙임. 재개: OCV 없는 21 종의 OCV 를 계산(MP 상도)하면 정정 창으로 다시 판정.

### ⏭-NOW-z3. 2026-09-30 — **SDCP C-12 v42 1단계 완료 회신 보관·재검증 · 1저자 결정으로 닫음 (2단계 7잡 보류)**

- 🔒 **C-12 닫음 (1저자 "그럼 관련해서 sdcp는 이렇게 닫아줘")** — 닫힘 기록 `db/properties/sdcp_c12_closed_2026_09_30.json` · 결정 `D-2026-09-30-sdcp-c12-close-hold-stage2` · 인용위험 `HZ-sdcp-c12-eads-ungated-hold` (HOLD). 다시 여는 것은 재개 조건 셋뿐 (리뷰의 자세·자기 상태 지적 → 수행측 `run_staged.sh 2` · 인용 결정 → 한 묶음 · ENCUT·POTCAR 지적 → v43). ⏭ 1저자가 수행측(건엽)에 '2단계 보류 · v42 작업 폴더 보존' 카톡 — 보냈는지는 다음 세션에 확인.

- ✅ **C-12 v42 1단계 (1저자 = 사용자)** — mirae 회신 zip(업로드 sha 36105d58…) 을 우리 쪽에서 재검증: 보낸 번들 130 파일 바이트 동일 · 승계 7잡 = repo v41 원자료 · 분석기 재실행 무결성 129/0/0 · 1단계 게이트 vacconv ok. 게이트 밖 D c1 −0.164 → c2 −0.165 eV · 기체 스핀 대조 ≤ 0.04 meV. 분석기 rc 3 (인용 불가 셋 — 2단계로 안 풀림). 수행측 RESULTS 의 sensitivity 'complete' 는 1단계 범위라서다 (캠페인 전체 = 미완 7). 기록 `db/properties/sdcp_c12_v42_stage1_2026_09_30.json` · 원자료 `db/properties/sdcp_c12_v42_stage1_raw/`. ⏭ **2단계 7잡 진행 여부 = 1저자 판단** → 안 하면 닫힘 기록 먼저 · mirae 회신문.
- ✅ **W_ad A′ V5 VASP 패키지 v6 외주 발송 (09-30 · 1저자 "이거 외주 보냈엉" · 트랙 W_ad → 1저자 = 사용자)** — 업로드 사본 sha256 5b7cad0b… = 보관 zip (커밋 f4441c426 판). 개정 3 v6.1 **ratified** · 결정 `D-2026-09-27-wad-aprime-v5-vasp-route` **active** (`prereg_ratify.py` · 빌더 selftest 194/194 · ⚠ 비준 기록이 발송 뒤 — 발송을 비준으로 기록). 준비 기록 `wad_aprime_v5_vasp_handoff_v6_2026_09_27.json` §발송 · 점착 원장 로그. ⏭ ③ 메일에 MANIFEST sha(8118bbc0…) 적었는지 1저자 확인 · 반송 오면 `build_v5_vasp_package.py --check` → `--seal_pp` → 16 잡. · ⏩ **파일럿 2 잡 반송 (10-05 21:23 · 업체)** — `--check` 파일럿 OK (VASP 5.4.4 · PBE_54 · 첫 시도 수렴 · bound 10.4 h · far 4.9 h · 67.6 GB) · MANIFEST 일치 · 금지 0 · **PP 등록부 봉인** `db/raw/wad_aprime_v5_vasp_2026_09_27/pp_registry_2026_10_05.json` (sha a279d529…) · ⏭ 업체에 16 잡 지시 (사용자) → 최종 반송 → `--collect` (등록부 · UMA).
- ✅ **CEI 페이지 §4 이하 전면 점검 · 송부 (09-30 · 트랙 = CEI · 사용자 "4 밑에 내용들도 전체적으로 수정하고 송부하자 1저자한테" → 수신 = 실험 쪽 1저자 · 비공개 Artifact 링크)** — 원자료 대조 감사 두 벌(§6–§8 · §S1–§9+파일)을 **다시 검산한 것만** 넣었다. 큰 것:
  · ⛔ **PDOS 셀 이름표가 틀렸었다** — 화면(§0·§0b·§9)은 'Li 자리 x = 0.20 · 120 원자' 라 적었고 09-28 시험이 그걸 지켰다. 실물은 **n5fu = Cl8Li31Nd2O3P3S19 · 66 원자 · Nd 가 부모 P 자리 · P 자리 x = 0.40**(Rietveld 유래 · 1저자 조성과 같은 자리·같은 O/Nd 비, 농도 20 배). 120 원자 셀은 BVSE 의 셀. 화면 정정 + 해석 카드 `ndo_passivation_argument_2026_09_14.json` 에 `⛔_2026_09_30_정정_PDOS_셀은_P_자리다` (봉인된 x002 개정문 ③ · x002 결과 금지 줄에 같은 혼동이 남아 있다 — 고치지 않고 그 키가 정정한다). 시험은 원장(구조 SUMMARY)에서 이름표를 유도해 대조한다.
  · §8: '다섯이 0.01 안 · 3.5/4.3/4.5 V 뒤바뀜' → **여섯(LPSOCl₁.₆ 포함) 0.01–0.04** (다섯으로 세면 뒤바뀜은 3.5 V 뿐) · x = 0.20 옛 판도 4.0 V 이상에서만 순서가 같았다.
  · §7: NiP₄O₁₁ 은 **NMC811 4.5 V**, MnP₄O₁₁ 은 **NMC811** (LiNiO₂·LiMnO₂ 아님) · 3.5 V '새로 망가뜨리지 않는다' 는 **LiCoO₂ 한정** · 고전압 '판정 뒤집힘' 은 상끼리 비교(x = 0.02 는 P 의 1 할만 Nd 인산염) · Li₃PO₄ 끝점 x = 1.0 **실측됨**.
  · §6: 등록 문구는 '8 종의 편차 중앙값 +0.053' 이 원문(화면이 원문을 고쳐 인용하고 있었다) · 사다리 문장은 MP 로도 처음부터 안 선다 · G3 문구대로면 갭 축은 상쇄 가설 쪽(구동력 축과 답이 다르다 — 판정 미등록).
  · §8b 분류 '다섯 인정 · 하나 범위 축소(⑤)' (⑥ 은 공개 = 인정) · ⑥ 출처를 −0.147 이 실제로 있는 파일로 · ⑧ 10.3 % = LiCoO₂ 4.3 V 한 열 · 머리·§9 의 '0.22 V 좁힌다' 정량 인용 제거(§0 경고와 모순).
  · 방법 절 'MP 에서 직접 뽑는 법' 에 **전압창(get_element_profile) · 참조 갭(summary.search)** 스니펫 추가 + 기존 스니펫 `import os` 누락(NameError) 수정. 사용자 결정 표기 '1저자' → '사용자' 15 곳 (CLAUDE.md CEI 줄). 원고 틀 카드 ②④⑥⑧ 같은 정정.
  · 결속 시험 +5 (§8 폭·뒤바뀜 CSV 재계산 · §7 TM 인산염 행 양극 = P 수용상 원장 · MP 스니펫 셋·import os·전압창 판독 규칙 · 0.22 V 정량 인용 금지 · §8b 분류·⑥ 출처) — 다섯 다 대상을 깨서 빨간불 확인.
  · 📦 **인계 묶음 (09-30 · 사용자 "인계해서 일을 저쪽한테 양도" · 수신 = 실험 쪽 1저자)** — 인계 카드 `kb/projects/handoff_cei_2026_09_30.md` · 읽기 지침서 `kb/projects/cei_reading_guide_2026_09_30.md`(처음 보는 대학원생 눈높이 — 개념마다 비유→뜻→이 페이지→흔한 오해) · AI 프롬프트 `kb/projects/cei_explainer_prompt_2026_09_30.md`(+1저자 안내문). zip 은 푸시된 커밋에서 `git show` 로 꺼낸 파일만 담는다(서버 주소·키 없음 확인 · 사용자 이메일은 봉인 기록 4 개의 비준자 칸에만 있다).
  · 🔎 **외부 송부 전 Codex 리뷰 CM (09-30 · 사용자 "codex한테 리뷰 받고 우리가 수정하고 보내자")** — 프롬프트 `kb/reviews/codex_CM_prompt_cei_nd_handoff_2026_09_30.md` · 기준 커밋 `fbfb639` · 첨부 `cei_handoff_2026_09_30.zip`(127 파일 · MANIFEST sha 대조 0 불일치). **회신 전에는 1저자에게 보내지 않는다** — 회신 → P0/P1 수정 → 송부판 같은 링크 재게시 → zip 재생성 → 송부. NdP₅O₁₄ 개정안(`D-2026-09-30-cei-ndp5o14-reference-mismatch`)은 **사용자가 CM 회신을 보고 비준**한다 (사용자 09-30 '회신 보고 비준할겡').
  · ✅ **회신 CM 수령·이행 (09-30 · Codex · NO-GO · P0 7 · P1 6)** — 원문 `kb/reviews/codex_CM_reply_cei_nd_handoff_2026_09_30.md`. 수치·무결성은 통과(해시 127 · 95 시험 · 82/14/1 · 120/19/101 · 17 열 재현)였고 **요약·교육 문구가 계산 범위를 넘은 것**을 고쳤다 — 전부 원자료로 먼저 검산: P0-1 부제·§0·§9·프롬프트 '열화 억제' → **'고전압 계면 분해 산물의 재분배'** (열화·누설·저항은 판정 안 함 · 제목 '선점' → '행선지를 바꾼다') · P0-2 NdP₅O₁₄ '원인 확인 · 같은 구조 재현' → **참조 불일치 확인 · +0.003 은 보조 비교** (기본 StructureMatcher 는 scale=True 유사 판정 · 부피 배제 안 함 · P₂O₅ '반증' 철회 · 9 종 참조 계산 종류 미확인 명시) — 결과 기록 3_판단 교체(초판은 `3_판단_초판_철회` 로 보존) · 개정안(proposed) 문구·reopen 범위 축소 · 인용위험 노트 `⭐_2026_09_30_참조_불일치_확인` · P0-3 Nd₂S₃ 는 **중성** 조합(`neutral_rxn`) · 산화 개시는 **Nd₁₀S₁₉** — 갭 하나로 누설 판정 안 함 · P0-4 충전 Li 방향(양극 → 음극) · 계산은 μLi 를 정하고 Li 양은 결과 · P0-5 x = 0.02 부호는 보고하되 해소된 방향·순위 아님 — 칸별 **Li 23/23 + · P 18/22 − (2.5 V 네 칸 +)** · P0-6 '1 할 : 9 할' 은 **고전압 Co·Ni·NMC811** 의 배분 (원자료 재계수: LiCoO₂ 4.3 V Nd 10 % · TM 90 % / 2.5 V 는 Li₃PO₄) · P0-7 **Fig. 1·2 생성기가 x002 를 게시 폴더에 일반 이름으로 쓰려 하면 멈춤** (`history_overwrite_refusal` · `--suffix` · selftest 음성 5) — 인계 카드 재현 명령 셋을 `review_output/` 로 · 09-30 실측 세 명령 산출이 게시본 x002 와 **바이트 동일** · P1 94 % = 72 조건 합산 비 · 공통 상 = 존재 여부 범위 · 보정 상쇄 보장 없음 · frozen-4f 갭 '하한' 철회 · 원고 틀은 제안(active 결정·인용위험 우선) · 목표 조성 **1244 원자**(옛 618 = 반정수 근사) · §4 '손편집 정본 · sections_new.html 은 조각' 인계 카드에 복원. §9 금지 서술 34 → **36** (열화 억제 · Nd–S 갭 누설 판정). 결속 시험 +5 (P0-3 산물 이름 · P0-5 칸별 부호 · P0-6 문장 단위 조건 · P0-7 이력 해시 불변 + 카드 명령 산출 = 게시 CSV · 옛 문장 되살림) — 진짜로 깬 9 건 전부 빨간불 · 옛 시험 넷은 과잉 문장을 '있어야 한다' 로 묶고 있어서 뒤집음. kb lint: URL 속 `public-docs/` 오탐 수정. ✅ **사용자 결정 2 건 (09-30)**: NdP₅O₁₄ 줄인 판 **비준** (`D-2026-09-30-cei-ndp5o14-reference-mismatch` active · 지문 `sha256:df7dbad1…` · 비준 commit `a0e2c9efb` · 인용위험 조건 문구 교체 · 화면 표식 `[미재현 · 참조 불일치]` · 결속 시험이 비준 뒤 상태를 강제) · 봉인 기록 4 개의 이메일 = **가린 파생본**(zip 안에서만 · 원본 봉인 불변 · MANIFEST 에 원본/파생본 해시·가린 목록). ✅ 송부판 **v3** 같은 비공개 링크 재게시 (https://claude.ai/artifact/8cxFDQ2jFcBRppF9Hu1SZ4 · `<title>` Nd Redirects Phosphorus) · 인계 zip **v2** `cei_handoff_2026_09_30_v2.zip` (기준 커밋 `ab62caedc` · sha256 `186ed897f763744ca63c43961841922d2c4048885d70e0f1cf071bbbd57cd6ce` · 130 파일 · 봉인 기록 4 개 = 이메일만 가린 파생본(content_digest 검산 통과) · `04_CEI_결정_인용위험_발췌.json`(결정 14 · 인용위험 7 · decision_digest 검산 통과) · `REDACTIONS.md` · 이메일 음성 검사 0) — 풀어서 MANIFEST 129/129 일치 · 재현 명령 셋 산출 = 게시본 · 옛 명령은 멈춤 확인. 생성기 `make_zip_v2.py`(세션 scratch). ⏭ **사용자가 링크를 Share 로 공유 + zip 과 안내문(`kb/projects/cei_explainer_prompt_2026_09_30.md` §2)을 실험 쪽 1저자에게 송부.**
  · 📤 **송부판 = 비공개 Artifact** https://claude.ai/artifact/8cxFDQ2jFcBRppF9Hu1SZ4 (v1 · 09-30) — 정본 `cei_figs/index.html` 에서 작업 메모(HTML 주석 14 · 날짜 정정 이력 · 대화 인용 · 내부 결정 표기 '사용자')만 뺀 읽기판이다. 숫자·판정·금지 서술은 정본과 같다(절 14 · 그림 9 동일 확인). 게시 계약 때문에 PDF 버튼을 뺐고 밝은 팔레트로 고정했다. ⚠ **비공개라 사용자가 페이지의 Share 로 1저자에게 공유해야 열린다.** 생성 스크립트는 세션 scratch(`build_share.py` · `to_artifact.py`)라 repo 에 없다 — 정본이 바뀌면 같은 방식으로 다시 만들어 같은 링크에 재게시한다.
  · ❓ **남은 질문 둘** (송부는 안 막는다): ① NdP₅O₁₄ 의 MP 6.336 eV 가 **어느 계산**(GGA NSCF 인지 r2SCAN 인지 · mp-560681 ↔ 우리 mp-aaabfxkr 같은 구조인지)에서 왔나 — 조회 한 번이면 '원인 미확정' 이 풀릴 수 있다(붙여넣기 블록은 이 세션 답에 있다). **1차 조회 (09-30 사용자 gabia 실행 · 중간에 멈춤)**: MP 에 NdP₅O₁₄ 다형체가 **둘 다 hull 위(E_hull 0)** — P2₁/c `mp-4736` 갭 **5.39**(전자구조 원천 task 717219 · setyawan_curtarolo 밴드) · Pmna `mp-560681` 갭 **6.336**(원천 task 2743338 하나가 구조·에너지·전자구조 전부). **우리 5.393 은 P2₁/c 의 5.3904 와 0.003 eV 차다.** electronic_structure 조회는 mp_api 문서 모델 불일치(pydantic `equivalent_labels` 누락)로 죽어 task 계산 종류·구조 대조까지 못 갔다 → 2차 블록(`use_document_model=False` · 우리 01_vcrelax 초기/최종 구조 ↔ 두 다형체 StructureMatcher) 대기. ⚠ 판정은 2차 결과 전까지 **안 바꾼다** — 화면·인용위험 원장의 '원인 미확정' 유지. **2차 조회 (09-30 사용자 실행 · 완주)**: ① `mp-aaabfxkr` = **Pmna · 갭 6.3358** — 우리 구조의 출처는 Pmna 엔트리(= mp-560681 의 새 ID 로 보인다). ② StructureMatcher(기본 허용오차): 우리 **시작·이완 구조 둘 다** P2₁/c `mp-4736` 과도 Pmna `mp-560681` 과도 **일치** — 두 MP 엔트리가 사실상 같은 구조다. 우리 이완 구조 공간군 P222₁(symprec 0.01) · Pmna(0.1) · 시작 구조는 P1(둘 다). ③ 세 task 의 계산 종류 = **r2SCAN Structure Optimization · GGA Static · GGA NSCF Line** — 새 ID(aaagacfa · aaacxsnz · aaabouzj)로만 돌아와 원래 번호와의 짝은 미확정이다(717219 = NSCF Line 은 setyawan_curtarolo 원천이라 확실). ⇒ **가설: Pmna 6.336 은 r2SCAN 갭**(같은 화합물의 GGA 밴드 갭 5.39 와 우리 PBE 5.393 은 0.003 차). 짝 확인 블록(번호 하나씩 조회) 대기 — 확인 전 판정 불변. **→ 확정 (09-30 · 같은 날)**: MP 새 ID 는 옛 번호의 26 진(a=0) 표기다(알려진 짝 aaabfxkr→560681 · aaacqxxk→1211324 로 검산) — aaagacfa = **mp-2743338 = r2SCAN Structure Optimization**(Pmna 6.336 의 원천) · aaacxsnz = mp-1330731 = GGA Static · aaabouzj = mp-717219 = GGA NSCF Line(P2₁/c 5.39 의 원천). ⇒ **원인 = 참조 계산 종류 불일치**. 기록 `cei_gap_ndp5o14_reference_check_2026_09_30.json` · 개정안 `D-2026-09-30-cei-ndp5o14-reference-mismatch` (**proposed** — 비준하면 인용위험 조건·[미재현] 표식·결속 시험을 같이 바꾼다) · 인용위험 항목에 원인 주석(level 은 CONDITIONAL 그대로) · 화면 §6·머리·§9·방법 절 갱신 · 결속 시험 +1(상태 일관성 — 비준 전후 한쪽만 바뀌면 빨간불). ② (확인 결과 **이미 등록된 위험**) ESW 환원 한계 off-by-one = `HZ-esw-reduction-limit-label` (CONDITIONAL · 09-22) — 화면 §0 은 중립점 1.717 V 를 쓰고 방법 절 스니펫도 그 규칙으로 적었다. `esw_grand_potential.py` 의 `limits_from_steps` 도 `min(μ | evolution>0)` 라 같은 뿌리로 보인다(해석 카드의 옛 'ESW 1.24–2.14 · Nd 1.52–1.92' 가 그 값) — 도구를 고칠지는 따로 정한다.
- 🔄 **li2s 합치기 1단계 — 인벤토리 (09-30 · 사용자 붙여넣기 · 읽기 전용 · ⛔ 트랙 li2s = 외부 1저자)** — 판독 대상 11 런 전부 있음 (각 61M · 파일 7). kgy 5: 본 런 s1/T465 · s2/T465 · s2/T550 + 파일럿 P-2 `lpscl_glass_md_2026_09_24/pilot/T550`(v0 = `md_init_raw.xyz` 원시 · 550 K seed1 겸용) + 600 K `lpscl_glass_md_2026_09_26/pilot600/T600`(v0 = relax `final.xyz`) · gabia 6: s3·s4·s5 × T465·T550. msd.json sha16 — s1/465 `839a20aa` · s2/465 `cded7687` · s3/465 `b62c9383` · s4/465 `e7bcadeb` · s5/465 `11dfb289` · P-2/550 `7be1a36a` · s2/550 `ccb01de5` · s3/550 `9543a800` · s4/550 `c4fc3929` · s5/550 `6055cdd1` · 600 `8b2ffffd`. ⚠ `aimd_results.json` 해시가 **같은 온도끼리 전부 같다**(465 `922afed3` · 550 `38d99043` · 600 `bf3aa04c`) — 드라이버가 여기에 **설정 sidecar**(T_K · save_fs · n_frames · prod_ps · dt_fs)만 쓴다 (`disorder_ensemble_diffusion.py:314`) ⇒ 같은 설정·같은 프레임 수로 완주했다는 확인이지 결과 중복이 아니다. gabia 받을 자리 4 곳 없음(충돌 없음) · /data 2.1 TB 남음. ⏭ 2단계: gabia 부모 폴더 → kgy rsync → `.incoming` → 체크섬 빈 출력 → 해시 대조 후 mv (b2o3 s5·s6 선례).
- ✅ **li2s 런별 판독 결과 (09-30 · gabia `readout_0930` · 사용자 붙여넣기 · ⛔ 트랙 li2s = 외부 1저자 · 규칙 기계 적용 사실)** — 원장 `lpscl_smallcell_glass_md_amendment_ch_2026_09_28.json` `✅_본런_판독_결과_2026_09_30`. **C1 11/11 통과** (MSD@50 MTO 7.9–51.8 Å²). **C2 (MTO · 사다리 끝 σ · 2σ)**: 465 K 통과 0 · 미통과 4 · 경계 1 · 550 K 통과 1 (P-2) · 경계 4 · 600 K 통과 1 ⇒ **N_pass 1/15** (committed path 1/10 · 600 K 포함 2/11) · 두 온도 다 통과한 시드 0. P-2 3.40σ · 600 K 8.81σ 기록값 재현 ✅. ⚠ 판독 블록 ③′ 이 도구 plateau σ 를 썼던 것을 본 런 값 보기 **전에** 정정 기록(`7e1b37095`) — 도구 σ 로는 550 K 통과 3 이지만 **갈래는 어느 σ·어느 분모로도 같다.** ⇒ 카드 §4 **갈래1 '이 프로토콜로 측정되지 않는다'** 에 해당 (확정은 외부 1저자 · prod 연장·문턱 완화 금지). Ea 는 안 냈고, 갈래1 이 확인되면 Ea 적합 단위 질문(A/B/C)은 필요 없어진다. 다음: 회신 CC 'C2 미통과 원인별 기록' (`--scan --mto` c·m·D_inc 행 · 읽기 전용) → 외부 1저자 편지 초안.
- ✅ **WAD-CC 흑연 C|C 결과 (09-30 · V100 53 잡 rc 0 · 트랙 = 점착 W_ad · 1저자 = 사용자)** — 회수 V100 → kgy `~/incoming` → kgy 임시 worktree 커밋 `e0bcbfa44` (사용자 'kgy로 해도돼') · `--verify_stage2` ✅ (pw.in sha 44 같음) · `--collect --atm` (simple-dftd3 1.6.0 · V100 집계와 행 차이 0). **사전등록 게이트 전부 통과** — G0 9/9 · 흑연 대조 S33_AB 0.350 J/m² IN_BAND · G3 · G4 · 두께 PASS. 헤드라인 C–C W_inc(S33, 2성) **0.332 J/m²** [0.298, 0.350] (PBE+D3(BJ) 2체 조건부 · 이상 기저면) · 실험 0.37 ± 0.01 과 나란히 · 짝 규칙 ② = **2체**. 결과 기록 `db/properties/wad_cc_graphite_result_2026_09_30.json` · 점착 원장 CC 계 · run · log. ✅ **1저자 결정 (09-30): DEM 입력 = (c) 둘 다 시나리오** (`D-2026-09-30-wad-cc-dem-input-both-scenarios` · active) → 📨 **DEM 회신 8 발송** (사용자 · 초안 그대로) → ✅ DEM 8차 회신 수령 (아래 줄).
- ✅ **DEM 8차 회신 수령·보관 (09-30 · 1저자 붙여넣기 · 트랙 = 점착 W_ad · 1저자 = 사용자)** — 원문 `kb/projects/wad_dem_reply_draft_2026_09_23.md` §DEM 8차 회신. C–C 0.332 를 덴카·VGCF 세 쌍 공통 값 · 라벨 그대로 · 짝 ② = 2체 동의 · 세 시나리오 표 (DFT · 실험 · 민감도 3체 — DEM 에서 w 를 맞추지 않음) · **새 요청 없음 · 열린 질문 0** · SE 쌍 (LPSCl | Ag · LPSCl | C) 보류 그대로 · DEM 박리 시험 0 건 (질문 ② 기하부터). 산술 셋·짝 거리 검산 일치. 📎 보내지 않은 메모: 끝점까지 맞춘 짝은 Ag–C 10 Å 끼리 (0.449 ↔ 0.332 · 3체 0.373 ↔ 0.257) — 다음 편지가 생기면 한 줄 (1저자 판단). 기록 결과 기록 `DEM_8차_회신_2026_09_30` · 점착 원장 log·open. ⏭ C|C 쪽 남은 계산 없음 · 점착 다음 = V5 VASP 외주 반송.
- ✅ **li2s 소셀 유리 캠페인 닫힘 (09-30 · 외부 1저자 회신 CN · 갈래1 확정 · ⛔ 트랙 li2s = 외부 1저자)** — 원문 `kb/reviews/li2s1a_CN_reply_li2s_main_readout_2026_09_30.md`. 마감 `db/properties/lpscl_smallcell_glass_md_closed_2026_09_30.json` (허용 ①–⑩ · 금지 9 · 기록 · **재개하지 않는다** — 다음 설계는 새 카드). 판정: 갈래1 확정 · 주문장 마지막 문장 좁힘 ('…확산영역 데이터를 얻지 못했다. 따라서 Li 수송 계수와 활성화 에너지를 보고하지 않는다') · 주 표기 1/15 (+1/10 · 2/11 괄호) · Ea 적합 단위 질문 소멸 (판독 전 후보 기록은 남김) · P–S–S 문구 확정 · (가) 'P 의 4 배위 유지' 필수 · (나) 정체 온전율 보고량 · (다) 기각 · 550 K 문턱 부근 (경계 4 · 통과 1) · 600 K 명확히 통과 · STO–MTO 폭 기록. NEB 마감 §7 ②·④ 에 라운드 기록 (⚠ 처음에 '(소진 선언 아님)' 으로 적었다가 /li2s 가 '소진' 글자로 소진 표시를 그리는 걸 시험이 잡아 문구를 바꿈) · /li2s 요약 절 닫힘 반영 (자리표시 15 · 결속 시험 +4 · 깨기 4/4) · CLAUDE.md MLIP-MD 절 갱신. ✅ **사용자 비준 09-30 ('셋 다 비준')** — 결정 `D-2026-09-30-lpscl-smallcell-glass-closed` · 개정 CC · CH 모두 active (digest 결속 · validate ✅). 판정은 외부 1저자가 확정했다.
- 🟢 **li2s 유리 MD v2 — 두 기계 발사 (10-01 01:43 gabia · 01:46 kgy) · 카드 잠정 (09-30 · 사용자 '이거 gabia, kgy에서 더하자' · '아직 이온전도도 값 관련해서는 안 닫힌거잖아' · ⛔ 트랙 li2s = 외부 1저자 → 실행 승인 ≠ 규칙 동의)** — 옛 카드 재개가 아니라 마감 §5 의 **새 카드**. AskUserQuestion: '잠정 카드로 바로' · 'gabia 옛 예외와 같은 조건' · '550 K 800 ps + 600 K, 5 시드'. 카드 `db/properties/lpscl_smallcell_glass_md_v2_estimand_2026_09_30.json` · 결정 `D-2026-09-30-lpscl-smallcell-glass-md-v2` (proposed) · gabia 예외 (4) `D-2026-09-30-gabia-uma-coexist-elastic-li2s-v2` (active · 사용자 비준 · 옛 (3) 대체·재봉인). 설계: 같은 5 시드 (relax final.xyz · 값 판별) · `--seed` 1000 + 시드 (MD 난수 1551–1555 · 1601–1605 · 옛 런과 안 겹침) · 교차 배정 gabia `600:2 550:1 600:4 550:3 600:5` / kgy `600:1 550:2 600:3 550:4 550:5` · C2 σ 사다리를 b_min 50 ps 에 닿게 (800 ps 끝 b 512 · 8 블록 · 400 ps 256 · 하한 표기 · 옛 사다리 1–32 는 최대 3.2 ps 블록이었다) · 갈래 온도당 3/5 · 상한 150 GPU-h (추정 112). ⛔ 절대값·상온 전도도·결정 비교는 v2 밖 (§9 · Q-CO-3). 러너: gabia `tools/ionic/glass_main_queue_gabia.sh` 확장 (T:seed:prod · VSEED_OFFSET · LABEL_PREFIX · 큐 형식 13 · selftest 음성 22 · 돌연변이 5/5) · kgy `db/raw/lpscl_glass_md_v2_2026_09_30/glass_kgy_q_v2.sh` (내장 selftest 음성 13 · 돌연변이 5/5). 편지 `kb/reviews/li2s1a_CO_prompt_li2s_glass_v2_card_2026_09_30.md` (Q-CO-1~6 · 사용자 검토·발송 대기). ⏭ 붙여넣기 블록 하나씩: ① gabia 상태·worktree·selftest ② 구조 옮김 (kgy→gabia seed1·2 · gabia→kgy seed3·4·5 · 값 판별) ③ 두 기계 DRY_RUN ④ 발사 ⑤ run_meta 확인. 결과는 회신 CO 전까지 안 본다.
  · ✅ **발사 실측 (10-01)** — gabia tmux `glassv2` · T600 seed2 PID 159407 01:43:00 · run_meta·dt OK · GPU 43,015 MiB (탄성 strain_23_m 41,376 + 우리 1,616 · 가드 46,000) / kgy tmux `li2sv2` · T600 seed1 PID 241103 01:46:05 · run_meta·dt OK · GPU 11,420 MiB. 구조 옮김 양방향 체크섬·sha 일치 · 두 DRY_RUN 5 구조 값 OK. 기록 `db/properties/lpscl_smallcell_glass_md_v2_runlog_2026_10_01.json`. ⏭ watch 두 기계 (`~/logs/w_li2sv2.sh`) · 편지 CO 발송 (사용자) · 결과는 회신 CO 전까지 안 본다 · 예상 끝 gabia ≈ 10-03 밤 · kgy ≈ 10-03 새벽 (추정).
- ✅ **li2s 유리 MD v2 — kgy 몫 5 런 끝 (10-02 12:56:44 · 사용자 점검 붙여넣기 · ⛔ 트랙 li2s = 외부 1저자)** — 큐 마지막 줄 `■ 큐 끝 · 600:1:400 550:2:800 600:3:400 550:4:800 550:5:800` (`✅ T550 seed5 끝 (rc 0)`). ⏭ gabia 몫 상태 확인 → 원자료 회수 → v2 판독 (카드 v2 는 proposed · 외부 1저자 동의 = 편지 CO 대기 — 판정 문장은 그 뒤).
- ✅ **W_ad SE 쌍 → DEM — UMA+D3 예측 끝 · 결과 기록 · DEM 회신 9 초안 (10-01 · 1저자 = 사용자 · 결정 `D-2026-10-01-wad-se-pairs-uma-prediction-to-dem` · 카드 `D-2026-10-01-wad-se-pairs-uma-card` active)** — 사용자 'DEM에서는 도대체 어떤 값을 쓰라는거야' → 'UMA 예측 계산 → 라벨 달아 넘김' · 'vasp 계산이랑 같이 비교해보면 좋을듯'. gabia GPU (탄성 23_m 정지 창 02:27–03:28) · 이완 8 (@7ca3cfc57) + W 8 (@d84299f3c) ≈ 49 분 → 원자료 `80c398511` (사용자 · gabia worktree 커밋 · SHA256SUMS 80) → 레포 `relax_uma_d3.py --collect` (**새** · sha 사슬 · G1·G2·G3 · registry 합쳐짐 · 헤드라인 · selftest 36/36 · 돌연변이 6/6) + `build_aprime_interfaces.registry_distance` (**새** · 44/44 · 돌연변이 4/4) → 결과 기록 `db/properties/wad_se_pairs_uma_result_2026_10_01.json`: **게이트 전부 통과** (G1 8/8 · G2 8/8 · G3 대표 2/2) · registry 합쳐짐 0/4. ⚠ 흑연 A·B 값이 네 자리까지 같았다 → 같은 모델 두 번이 아님 (sha 다름 · 이완 뒤 1.31 Å) · 이 모형에서 흑연 면이 옆으로 거의 평평 (끝점 에너지 차 0.6–5 meV / 303 Å²). **값·라벨은 결과 기록에서만.** ⏭ ① DEM 회신 9 초안 `kb/projects/wad_dem_reply_draft_2026_09_23.md` §회신 9 — **사용자 검토·발송** (요청받지 않은 값을 먼저 보내는 편지 · 5번 끝점 덧붙임은 넣을지 사용자 판단) ② 외주 V5 오면 카드 1b ①(G5) ②(크기 효과) → 새 결과 기록. · ⏸ **10-02 사용자: '외주한거 오면 관련해서 더 진행하자'** — V5 반송까지 새 점착 계산 없음 · P1b · E(d) 착수도 그때 정한다 · 반송 오면 `--check` → `--seal_pp` → 사용자가 업체에 확인 연락 → 16 잡 → `--collect` → G5 · 회신 9 발송은 V5 와 무관 (사용자 판단)
- 🟢 **W_ad P1b — Ag(111)|흑연(0001) 3층 카드·입력 준비 (10-02 · 트랙 W_ad DFT = 사용자 1저자 · 사용자 'P1b 이건 지금 할 수 있는건가? 우리꺼로?' → 'kgy 가능할듯 ㅇㅇ')** — 카드 `db/properties/wad_agc_graphite_prereg_2026_10_02.json` · 결정 `D-2026-10-02-wad-agc-graphite` (**active** · 10-02 사용자 '비준 · 지금 발사' · digest sha256:083b3578ab3e6464…) · 도구 `tools/wad/agc_graphite.py` (selftest 47 · 깨기 12 전부 빨강) · 입력 `db/inputs/wad_agc_graphite_2026_10_02/` (1단계 7 잡 = 기계 대조 2 (V2_top_fcc 2단계 입력 그대로) + 이완 5 (흑연 3층 × registry 넷 + 4층 두께) · run_kgy.sh). V2 와 같은 옆 셀·QE·제약 · 끝점 10 Å · G1 기계 대조 |ΔW| ≤ 0.002 (FAIL → 헤드라인 보류) · G3 · G4 (k 9×9×1) · 두께 ≤ 0.02 · β 0.1 대체 판 결과 전. ⚠ **V2 의 registry 넷은 대칭으로 둘**이었다 (bridge ≡ top_fcc · top_hcp ≡ hollow_fcc · W 16 자리 같음) — V2 값 그대로 · 표본 해석만 (V2 결과 기록 덧붙임 · DEM 회신 5 의 'registry 4 곳' 은 회신 9 에 한 줄 넣을지 사용자 판단). ⚠ kgy 3090 은 FP64 가 약하다 — CTRL 두 잡(V100 179 · 140 s)과 첫 이완 실측으로 총 견적, 7 일 넘으면 다시 묻는다. ✅ kgy 점검 (PP ✓ · pw.x qe-7.4.1-gpu sha 256293a3 · selftest 47/0 · DRY_RUN rc 0) → ✅ 비준 → ⏳ **kgy 발사 (tmux agc · worktree ~/wt_agc_1002 · RUN ~/work/runs/wad_agc_graphite_2026_10_02)** — 다음: 기계 대조 두 잡 W 와 벽시계 (V100 179 · 140 s) → 첫 이완 실측으로 총 견적. ⚠ GPU 에 출처 모를 잡 96 % (0.8 GB).
  · ✅ **탄성 23_m 재개 (10-01 03:28 · 새 러너 tmux `el_mc2x_1001` · 로그 `/root/logs/el_modelc2x_1001.log`)** — 얼린 러너 1967071 `kill -9` · 좀비·창 정리 · EXIT 파일 없음 · restart 로 기하·밀도·wfc 를 파일에서 읽음 (새 출력 세 줄 확인) · pw.x 463627 · GPU 29.8 GB (첫 SCF). ✅ 첫 SCF 뒤 `number of bfgs steps = 20` (10-01 · 사용자 붙여넣기) — 옛 출력이 BFGS 19 에서 섰으니 **이력 승계 확인** (처음부터면 0). ⏭ 남은 점 23_m → 13_p/m → 12_p/m → 12/12 면 fit. 옛 출력 = `strain_23_m.out.stopped_1001_0328`.
  · ⚠ **gabia `/data/work/repo` 자동 repack 실패 (10-01 · 미해결)**: `fatal: bad object worktrees/wt_li2s_v2_0930/HEAD` — worktree 생성·커밋·푸시는 됐다 (80c398511 푸시 성공) · 돌고 있는 li2s 러너 무관 · 원인은 **읽기만** 확인 (`git cat-file -t 6824cd27c…` · shallow 여부) · **gc·worktree prune 금지** (li2s worktree 정보 삭제 위험).
- 📨 **li2s 편지 CN 발송됨 (09-30 · 사용자 · 초안 그대로 · ✅ 회신 CN 수령 · ⛔ 트랙 li2s = 외부 1저자)** — `kb/reviews/li2s1a_CN_prompt_li2s_main_readout_2026_09_30.md`. 회신 CL *'결과 나오면 채워서 다시 주세요'* 에 대한 답장: CL 빈 칸 둘(600 K 결과 · 본 런 착수) + 본 런 판독(C1 11/11 · C2 465 K 0/5 · 550 K 1/5 · N_pass 1/15) + C2 미통과 원인 (케이지 절편 형 2 · 미분류 2 · `f81c8faee`) + 다섯 시드 전수 (정체 온전 P 12·12·9·5·5) + 정정 공개 셋 (σ · 원인 규칙 창 목록 · 도구 β 표시 결함). 확인 요청 다섯: Q-CN-1 갈래1 확정·문구 · Q-CN-2 분모 · Q-CN-3 Ea 적합 단위 질문 닫기 · Q-CN-4 (= Q-CL-3) · Q-CN-5 (= Q-CL-4). ⚠ 600 K 기록의 '편지 CM' 은 CEI 가 먼저 써서 **CN**. 회신이 오면 `li2s1a_CN_reply_…` 로 보존 → 갈래1 확정이면 마감 기록.
- ✅ **발송 뒤 고칠 것 고침 (09-30 · 사용자 '고칠거 고치자')** — ① `msd_diffusive_check.py` (새 sha16 c1f8f9b467149c91): `loglog_slope` 에 곡선 도달 검사 (창 스캔 '100-300!' 칸 β 가 잘린 창 값을 찍던 결함) · `--beta_boot` 판정 줄을 **주 MTO · σ 사다리 끝** 으로 (`c2_verdicts` · 종전 STO 우선 · plateau σ 가 09-30 ③′ 실수의 근원) · selftest 200→210 · 깨기 4/4 빨간불 · 원장 표 11 행 재판정 11/11 일치. 판독은 563915d3a 판으로 끝났고 그대로 재현된다. ② 해명_1 이름 규약 정오 (원시 = `md_init_raw.xyz` · relax = `final.xyz` · 값으로 가린다 · 카드 파일 불변) — 원장 `⚠_해명_1_이름_규약_정오_2026_09_30`.
- ✅ **li2s 본 런 kgy 몫 3/3 끝 (09-30 · 큐 마지막 줄 `[2026-09-30 15:51:51] ■ 큐 끝 · 465:1 465:2 550:2` · 사용자 watch · ⛔ 트랙 li2s = 외부 1저자)** — T465 seed1 ✅ · T465 seed2 ✅ · T550 seed2 ✅ ⇒ **본 런 7 개 전부 끝**(gabia 4 + kgy 3). kgy GPU 에는 cascade v6 만 (37/41 · P1_Al2O3_J__s1 52 % · 216.39 / 320 GPU-h). watch 의 '600 K 파일럿 — 판독 대기' 는 낡은 문구(판독 09-29 끝). ⏭ 사용자 *'nd 끝나면 gabia, kgy 합치자'* — CEI 송부 뒤 두 기계 산출을 한 곳에 모으고(해시 대조) → 회신 CH 규칙(C1·C2 · 감김 기록)으로 판독.
- ✅ **li2s 본 런 gabia 몫 4/4 끝 (09-30 14:47:57 · 사용자 watch 붙여넣기 · ⛔ 트랙 li2s = 외부 1저자)** — T465 seed5 33531 s · T550 seed3 33734 s · seed4 33676 s · seed5 33598 s (전부 done=1 · 405/405 ps). 큐 로그 마지막 줄 "■ 큐 끝". 피크 GPU 합계 최대 **43,391 MiB**(가드 46,000 안) · 우리 MD 1,992–2,038 MiB · host 최저 44,279 MiB. T550 seed5 시작 전 구조 게이트 OK(최단 P–S 2.0302 · PS₄ 11/12 · ρ 1.6181). 지금 GPU 에는 **탄성 modelc_2x pw.x 하나**(PID 2706850 · 41,376 MiB)만 돈다. ⇒ 공존 예외 `D-2026-09-29-gabia-uma-coexist-elastic-li2s-main` 은 **소멸**(gabia 몫 4 런 끝) — gabia 에서 UMA 를 더 돌리려면 새 결정이 필요하다. kgy 2차 (09-30 15:27 watch): T465 seed1 ✅ · T465 seed2 ✅ · **T550 seed2 377.6/405 ps** (≈93 % · 시작 ≈09:58 추정 → 약 52 s/ps → 남은 27 ps ≈ 25 분 추정). cascade v6 는 37/41 · 216.39/320 GPU-h (마스터 372656 살아 있음). ⚠ kgy watch 의 'li2s 600 K 파일럿 — 판독 대기' 는 **낡은 고정 문구**다 — 09-29 에 판독했다(위 줄). 다음: T550 seed2 끝 → 본 런 7 개 전부 끝 → 판독 `msd_diffusive_check.py`(C1 · C2 · 감김 · 규칙은 외부 1저자 회신 CH).
- 원격 실측 (09-30 · 사용자 붙여넣기 · 읽기 전용): gabia `/data` 2.3 TB 남음 · `/` 275 GB · GPU 43,351 / 49,140 MiB · RAM 44 GB 여유 / kgy `/` 314 GB 남음 · GPU 4,938 / 24,576 MiB · RAM 55 GB 여유. gabia 에 `/data/youngjin` (사용자가 WinSCP 로 만듦 · root 소유 · 0755) — 친구 전용 계정은 아직 없음.

### ⏭-NOW-z2. 2026-09-29 낮 — **origin 복귀 머지 · CEI 화면 줄임 · Li 맞춤 가산성 GA 통과 (gabia 4 분)**

> 이 블록 동안 원격은 **gabia CPU 1 잡**(GA · MP hull · GPU 안 씀)만 사용자가 돌렸다. 탄성 23_p · li2s 큐 · V100 WAD-CC 는 ⏭-NOW-z 마지막 실측(09-29 01:26) 그대로 — 새 실측 없음.

- 🆕 **kgy 실측 09-29 20:17 (사용자 K0 · 읽기 전용) — 재개할 것 없음.** 부팅 2026-06-20 10:03 = **재부팅 없었다** (기록의 'kgy 꺼짐 09-29 01시' 는 접속 불가였다). ① **cascade v6** 마스터 PID 372656 살아 있음 · code 8e138ba1 (= manifest) · rc 기록 54/62 스텝 (MD 33/41 · rc≠0 0) · 누적 195.97 / 320 GPU-h · 도는 런 `P1_Al2O3_I__s1` 100.0/205 ps (md.log 20:17) · 러너 로그 `~/work/runs/cascade_v6_40run_0921.log` (nohup · tmux 아님). ② **li2s 600 K 파일럿 끝** — 2026-09-28 20:43 · ensemble_results.json 있음 · md.log 405.0 ps · v0_xyz = seed1/final.xyz (relax · 교정대로) · results_seen false → 기록 `lpscl_smallcell_glass_md_amendment_ch_2026_09_28.json` `✅_재발사_확인_2026_09_29`. ⏭ 600 K 판독 (사전등록 규칙 그대로) · watch `~/logs/w_kgy_0929.sh` (마스터 PID · MD 끝/시작 · 도는 런 ps · md.log 15 분 경보).
- ✅ **li2s 600 K 파일럿 판독 (09-29 · ⛔ 외부 1저자 트랙 · 규칙 적용 사실)** — 판독 형식을 결과 전에 커밋(`6c4a87cce` · p90 은 50 ps 창 8 개 · C2 주 = MTO) → kgy L1: C1 MTO MSD@50 51.8 Å² ✅ · C2 β_MTO 0.9233 (STO 0.5331 병기 · 판정 안 씀) · σ 사다리 b 1→32 0.0027→0.0140 단조 (b_min 아래 · 보수값 0.0140 · 하한) → 0.8 까지 **8.81σ** → **규칙대로 셋째 점 편입**. 기록: 5 ps lag p90² 창별 −0.1 · +6.1 · +21.5 · +15.0 · +2.0 · +6.3 · +15.6 · +7.3 (중앙 55.7 · 최대 70.4 · 7/8 창 초과) · MSD@50 51.8 > 48.88. 기록 `amendment_ch` `✅_600K_파일럿_판독_결과_2026_09_29` · CLAUDE.md '600 K 감김 배제' 줄 갱신 · /li2s 요약 now_next 갱신. ⏭ gabia 1차 4 런 상태 → seed1·2 구조 옮기기 → 큐 2차 → 편지 CM.
- ✅ **li2s 본 런 2차 = kgy 3 런 (09-29 저녁 · 1저자 '빼기 — 2차는 3 런' · 'kgy 에서 지금')** — ⚠ 09-29 새벽의 '남은 8 런 · 550 K seed1–5' 는 **셈 오류** (550 K seed1 = P-2 겸용 · 편지 CH · 회신 CH) → 실제 7 = gabia 1차 4 (465:5 ✅ 33,531 s · 550:3 ✅ 33,734 s · 550:4 도는 중 20:06~ · 550:5) + kgy 3 (465:1 · 465:2 · 550:2). kgy 러너 `db/raw/lpscl_glass_md_main_2026_09_28/glass_kgy_q_0929.sh` (sha16 ad75ffc7e09c7d29 · gabia 러너 검사 셋 이식 · 로컬 음성 9 종) · gabia 러너 기본 큐에서 550:1 제거 + 음성 시험 (깨서 빨강). gabia 런당 ~9.3 h (견적의 2 배+). CLAUDE.md gabia 예외 줄 정정. ⏭ kgy DRY_RUN → 발사.
- ✅ **CEI 원고 틀 확정 + 분해 그림 SI 이동 (09-29 · 트랙 = CEI · 결정 = 사용자 (⚠ 09-30 정정: CEI 1저자는 실험 쪽 다른 사람 — CLAUDE.md) '그림1 이 꼭 필요한 내용인거야?' → 'ㅇㅇ si 쪽으로 가는게 좋을듯 · 둘다 해줘')** — ① 원고 틀 카드 `kb/syntheses/cei_nd_manuscript_framing_2026_09_18.md` **확정** — 승인 전에 x = 0.02 원장과 어긋난 7 곳 정정 (논지 '막는다' → 'k·x 만큼 돌린다 · 1 할/9 할' · x = 0.02 반응식 추가 · 정량 규칙 표에 17/24 통과·다섯 열 어긋남 · k 비단조(4 V 의 Nd(PO₃)₃) · 절대값은 원고에 안 씀 · 원고 Fig. 2 '갭 5.68 → 5.98 → 6.34 (MP · 넓어진다)' 삭제 → '10 종 전부 넓은 갭 절연체' 까지만 · NdP₅O₁₄ 갭 '돌고 있다' → 예측 틀림·미재현). ② 페이지: 옛 분해 그림 (c) 를 떼어 **§2 Fig. 1 (Nd 가 가는 상 · k 표기)** · (a)(b) 는 **SI §S1 Fig. S1** (id s1 그대로 · §8 뒤) · 절 밖 참조 22 곳 문맥별 정정 · 목차 'S1 분해 (보충)'. ③ 생성기 패널 함수화 — 옛 출력 26 파일(x002·x020) 바이트 동일 확인 + 새 3 파일 (`cei_nd_o_decomposition_x002_si.png` · `cei_nd_phase_x002.png/.csv`). ④ 시험 81 → 82: SI 두 패널 · 새 Fig. 1 = 원자료 반응식 재계수 = CSV = 캡션 · 1 할/9 할 — 깨서 빨간불 7/7. 웹앱 606 passed (cascade 3 제외). ⑤ (같은 날 · 1저자 '§2 블록 크게 바꿀 내용 없지?') §2 요지 한 줄만 정정 — '전량 → 1 할' 이 4 V 이상 전부처럼 읽혔다: 4.0 V 의 LiNiO₂·NMC811 은 Nd(PO₃)₃ 6 % · LiMnO₂ 는 NdCl₃ 0 % ⇒ 'Co·Ni·NMC811 양극이면 · 6–10 %(최대 1 할) · 9 할 이상 · LiMnO₂ 0 %' + (Fig. 1). '먼저 잡는다' 는 제목 '선점' 과 같은 뜻(원고 틀 승인)이라 그대로 · 시험 82 → 83. ⑥ (같은 날 · '§2b 도 읽고 수정') 요지: '120 칸 · 17/24 통과(NMC811 6/6)' 가 식 바로 뒤라 '식이 17 열에서 맞았다' 로 읽혔다 — 통과는 비교 게이트이고 식이 맞는 열은 **견줄 수 있는 11 중 셋**(NMC811 은 3.5 V 하나) · 'x = 0.02 는 10.3 %' 는 **LiCoO₂ 4.3 V 한 열** 값 → 잴 수 있는 x = 0.02 칸 16 개 **−3~12 %** 병기 (NMC811 4.5 V −3 % = |Δx| 0.030 최대 칸 · 상자에 내역). 본문: 읽는 법 사다리에 Nd(PO₃)₃(3) 추가(4.0 V 에서 k 가 한 번 준다) · SI 이동 때 남은 '(c) 는 장식이 아니라 계수다' → '§2 Fig. 1 은' (내 이동 누락) · P₂S₇ '4.5 V · x ≥ 0.10' → 16 칸(LiCoO₂ 4.5 · LiMnO₂ 4.0 이상). 시험 83 → 85. ⑦ (같은 날 · 1저자 'ㅇㅇ 부탁해용') 머리 요약 이득 줄의 '조건이 2026-09-21 에 크게 넓어졌다 — 17/24 통과' 삭제 → '통과는 같은 잣대로 잴 수 있다는 뜻 · 식이 맞는 열 11 중 셋 · x = 0.02 실측 16 칸 −3~12 % (§2b)' · 같은 요약의 '전량' 줄에 양극 범위(Co·Ni·NMC811 · LiMnO₂ 는 NdCl₃) — §2 요지와 같게 · 시험 85 → 86. ⑧ (같은 날 · 1저자 '전혀 이해안되는데 쉬운 버전 밑으로') §2b 읽는 법 상자 아래 `#s2b-plain` '쉽게 다시 읽기' 8 문단 (칸·열·게이트·최소 꺾임·분모 없이). ⚠ 쓰다가 찾은 것 — **인산염을 면한 금속은 반응에서 빠지지 않는다**: 비교 가능한 72 칸 합계로 그 몫의 94 % 가 황화물(CoS₂·NiS₂ 등) · 6 % 가 황산염·염화물 (반응식 재계수). ⇒ 보호율 = '녹은 금속이 인산염 대신 다른 산물이 된다' 이지 '양극이 덜 녹는다' 가 아니다. 쉬운 상자에만 적었고, 제목 '양극을 얼마나 아끼나' · 머리 요약 '양극 TM 이 그만큼 덜 빠진다' · §0 '코팅이 하는 일 가운데 양극을 아끼는 부분' 은 이 커밋에선 안 고침 → ⑨ 에서 고침 (원고 틀 논지 'P 가 양극 금속을 소모하는 경로의 일부를 돌린다' 는 이 사실과 맞는다). 고전압 NMC811 의 큰 어긋남도 반응식으로 확인 — Nd ≥ 10 % 에서 인산염에 남는 금속은 Mn 뿐 (MnP₄O₁₁·Mn(PO₃)₂) · 보호율 46–48 % 에서 멈춤. 시험 86 → 87. ⑩ (같은 날 · '§3 도 수정할 부분 갱신') §3 모식도가 '무도핑의 고전압 대안은 P₂S₇ 뿐 · 4.3 V 부터 P₂S₇' 로 §2·§0 과 어긋나 있었다 → 셋째 칸을 **양극 전이금속 인산염** (4 V 이상 네 양극 전부 · P₂S₇ 는 LiMnO₂ 4.3 V 에서만 — P 수용상 원자료 재계수) · Nd 칸 '있을 때만 열리는 방' → '전해질 속 Nd 가 대는 방' · 읽는 법 '하나 더'. 검산 고리 ③−④ = ⑤−⑥ = ① 의 번호가 화면에 없었다 → 10 반응 표(①–⑩ · cei_formation 순서) + 헤스 법칙 한 줄. 원자료의 ⑦ **Li₂S 경로 +0.4627 (Nd 짐)** 이 화면에 빠져 있었다 → 밀려난 Li 세 행선지 (Li₂O · Li₂S 지고 LiCl 만 이긴다). 기전 카드에 4 V 이상 상대 = 전이금속 인산염 (§2 Fig. 2). 요지: 틀린 절반을 이름으로 · Li₂S 한정 · 'Xiao 선행' 은 사다리 순서로 좁힘. 시험 88 → 89. ⑨ (같은 날 · 1저자 '고치자 ㅇㅇ') 보호율을 '양극을 아낀다' 로 읽는 표현 8 곳을 원고 틀 논지 쪽으로 — §2b 제목 '금속 인산염을 얼마나 줄이나' · 머리 요약 '인산염으로 덜 끌려간다 — 양극이 덜 녹는 것은 아니다' · '아껴진 → 인산염을 면한 양극 TM' · §0 코팅 문단 '코팅을 대신하지 않는다 — 반응은 그대로 · 산물만 바뀐다' · 읽는 순서 · Fig. 3 캡션 제목 'keeps out of phosphate products' + (b) 에 '72 칸 합계 94 % 가 황화물' · 읽는 법 'TM 인산염을 줄이는' · §2b 머리말 ⚠. §9 에 금지 항목 하나(33 → 34 · 머리 요약 개수 같이). 원고 틀 카드 ② 에 ⚠ 09-29 보강 · ⑧ 에 한 줄 (논지 문장은 안 바꿈). 시험 87 → 88.

- ✅ **origin 복귀** — `claude/evac-2026-09-28` 49 커밋을 fast-forward 로 들임 (`2be9af3a9..ae881f54f` · 충돌 0 · evac 브랜치 보존). 점검: kb lint 0 · validate_canonical 결정 92 ✅ · convention 0 · 웹앱 603 passed / 3 failed(cascade 매니페스트 — 알려진 것) / 2 skipped · interpretation_cards 79 · glass 큐 selftest ✅ · cc_graphite 53/53. 사용자 로컬 `git switch claude/friendly-meitner-lldvar && git pull --ff-only` 완료 (09-29).
- ✅ **CEI 화면 줄임 (1저자 "compact · 의미가 잘 전달되게 · 논문에 써야")** — 머리 자리×농도 카드 50 → 37 줄 (①자리=부호 ②농도=크기 ③고전압에서 자리 차) · 표 머리 "+ = 덜 반응 (좋은 쪽)" · §0b 질문 둘 102 → 63 줄 (답 먼저 · '효과 없음' 틀 걷기 · 낡은 "P 자리는 이 계산에 없다" 문장은 접힌 이전 판으로 · 기전 문장을 §0 의 09-28 틀 "방을 누가 대느냐 · x = 0.02 에서 1 할" 로).
- ✅ **Li 맞춤 축 가산성 GA (트랙 = CEI · 결정 = 사용자 (⚠ 09-30 정정: CEI 1저자는 실험 쪽) · "gabia에 다 명령어로 줘봐용")** — 사전등록 `cathode_cei_limatched_additivity_prereg_2026_09_29.json` · 결정 `D-2026-09-29-cei-limatched-additivity` (active) · 실행 전 커밋 `9b42a8324` · gabia 14:04:55–14:08:57 · 원자료 `9227f4ec4` (사용자 push) → **두 자리 통과**: Li 맞춘 Nd 항 O 없음/있음 차 Li +0.000003 · P −0.000005 (문턱 0.0010 · 칸 23 · 22 · 넘는 칸 0) · 짝 검사 OK · G0 216 칸 차 0. 결과 기록 `cei_ga_result_2026_09_29.json` (**proposed — 1저자 확인 시 ratified**) · 09-19 범위 기록 §4 열린 항목을 x = 0.02 에서 닫음(★_10) · 화면 7 곳에서 'Li 를 보정하지 않으면' 조건 제거 + 결속 시험 `test_ga_additivity_line_matches_the_result` (깨서 3/3 빨강) · 시험 `test_interpretation_cards.py` 80.
  · ⛔ 조용히 틀린 경로 고침: `interface_reactivity_v2.py` 끝이 `main()` 만 불러 판정 거부(2)·항등식 실패(1)가 종료코드로 안 나갔다 → `raise SystemExit(main())`.
- ✅ **1저자 '권고하는걸로 해줘' (09-29)** — ① GA 결과 기록 **ratified** ② 항등식 결정 `D-2026-09-28-cei-li-ledger-identity` **비준 · active** (09-19 결정의 '기울기 설명 검증 전' 을 amends) → 화면 5 곳(머리 카드 · §0b 상자 · §1 상자 · 방법 상자 · §9)과 Nd 카드(`ndo_passivation_argument_2026_09_14.json`) 2 곳의 '검증 전' 딱지를 '항등식(유도·확인)' 으로 교체 · 사전등록 예측 실패 기록('부호가 틀렸고')과 'Nd 화학의 효과로 읽지 않는다' · '09-19 직선 계수 인용 금지' 는 유지 · 시험 `test_slope_mechanism_stays_forbidden_on_both_surfaces` 를 새 결정 기준으로 바꿈 (결정 비준 확인 · 두 화면 '항등식' · 기울기 옆 '검증 전' 0 · β 미게재) — 깨서 3/3 빨강 (첫 판 '결정 깨기' 는 필드 이름만 바꾼 헛깨기라 상태를 진짜로 proposed 로 바꿔 다시 확인).
- ⏭ 남은 것: x = 0.20 의 Li 맞춤 가산성은 안 쟀다 (필요할 때만) · 나머지는 ⏭-NOW-z 의 순서 그대로.

### ⏭-NOW-z. 2026-09-28 낮 — **대피 세션 (evac 브랜치 · friendly 앞 19 커밋 · fast-forward 가능) — li2s 회신 CH·CL 이행 · 600 K·465 K 발사 · S54·다섯 시드 전수 · CEI §0 정정**

> **머지 판단은 `kb/projects/merge_request_2026_09_28.md` 하나로 된다** (커밋 · 시험 · 원격 · 원장 변화 · 알려진 빨간불 · 다음 일).
> ⚠⚠ **1저자 요청 (09-28 · "이거 나중에 꼭 얘기해줘야돼")** — 사용자 **로컬 체크아웃이 지금 `claude/evac-2026-09-28` 에 있다** (09-28 14시 로컬 웹앱에서 §0 정정을 보려고 옮겼다). friendly 에 fast-forward 한 **직후 반드시** 사용자에게 로컬을 되돌리라고 말한다: `git switch claude/friendly-meitner-lldvar && git pull --ff-only` (로컬 웹앱 127.0.0.1:5001 은 로컬 체크아웃을 읽는다). 말하지 않으면 사용자 로컬이 evac 에 남아, 그 뒤 friendly 에 쌓이는 것이 로컬 화면에 안 보인다.
> 🔚 **09-29 새벽 — 대피 세션 마감.** origin 세션에 붙여 넣을 프롬프트 = `kb/projects/handoff_2026_09_29_return_to_origin.md` §0 (점검 → 경우 A/B/C → 충돌 규칙 → 로컬 되돌리기 안내 → 원격 상태 → 다음 일). 머지 요청 `kb/projects/merge_request_2026_09_28.md` 최종 (49 커밋 · 603 passed · cascade 3 빨강은 09-22 부터).

- 🆕 **원격 실측 09-28 21:32 (gabia · 사용자 watch)**: **V4 9/9 끝 (20:36:09 · rc 0 · 피크 41,520 MiB)** → ✅ 원자료 `ebd0abe7a` (사용자 · gabia) · **결과 기록 `wad_aprime_pilot_result_v4_2026_09_28.json`** (proposed):
  ΔE_frag **0.1915 eV/조각** (F = E_int · PBE 단독 −0.062 · ΔD3 +0.253 · s-dftd3 2체 교차 0.007 meV 차) · ATM −18.2 meV → 2체+ATM 0.173 · **G3 FAIL** (i 3.55 ✓ · ii 직접 8→10 **6.73 > 5 meV**) ·
  G4 k1 +0.0001 · s05 0.0000 meV PASS (둘 다 실행 입력·k 점 수·degauss 로 **진짜 0** 확인 — 띠간격 절연체 · 큰 셀) · e70 'ecut 미검증' · 측방 영상 5.07 Å.
  → **DEM 회신 7 초안** (`wad_dem_reply_draft_2026_09_23.md` §회신 7 · 벤젠 참고 · V2 ATM 열 · C|C 착수 소식 + 문헌 카드 양 정의 질문) — 1저자 발송 대기. 점착 DFT 마감 기록은 **WAD-CC 결과 뒤로** 미룬다.
  **li2s 465 K seed3·seed4 발사 20:36:15** (V4 끝 6 초 뒤 · GPU 1 MiB · **공존 예외 미사용 → 자기 조건대로 소멸**) · 21:32 에 110 / 405 ps · 끝 ≈ 00:05 → D(2–50) 비 (2 배) · 그동안 gabia GPU pw.x 금지.
- 원격 (마지막 실측 09-28 12–14 시): kgy — li2s 600 K 파일럿 relax (tmux gp600 · PID 3367458 · 11:57 재발사 · ⚠ 11:46 원시로 잘못 던졌다 중단 · 산출 보존) · cascade v6 (28/41 · 164/320 GPU-h) · gabia — V4 7/9 (19–20 시 끝) · 465 K 가드 러너 glass465b (wait — V4 시작 문턱 2048 · V4 끝나면 seed3·seed4 자동 발사).
- li2s (⛔ 외부 1저자 트랙): 회신 CH 이행 (개정 v3 proposed · 2σ · **600 K 편입 규칙을 결과 전에 커밋**) · 회신 CL (부분) — 두 문턱 확인 · **465 K '2 배' 확정 + 단서 (착수 전 커밋)** · 편지 CL 초안 발송됨 → 다음 편지 = 결과와 함께.
- 새 사실: S54 는 P50 에서 109 ps (1191 K) 방출 · 짝 S59 는 P55 → P30 · 다섯 시드 정체 온전 P **12·12·9·5·5** (배위 PS₄ 는 1·1·1·1·0.917 — seed4 는 게이트 통과인데 5/12) · 두 400 K 런은 **난수까지 같았다** (401) — 2.2 배는 초기구조 차.
- CEI §0 (같이 읽기): 환원 열·창 폭 비교 **철회** (교환 0 첫 경계로 다시 읽으면 네 조성 모두 1.717 V · Nd 는 산화 쪽만) · 결론 단락 셋 · 막힌 값을 강제하던 시험 둘 뒤집기 · 70/70.
- **CEI 화면 x = 0.02 전환 (09-28 오후 · 트랙 = CEI · 결정 = 사용자 — ⚠ 09-30 정정: CEI 1저자는 실험 쪽)** — 사용자 *"0.02에 맞게 이 webpage를 전면 업데이트"* ·
  결정 `D-2026-09-28-cei-page-x002` (active) · 개정문 `cathode_cei_x002_amendment_2026_09_28.json` (게이트 G0–G5 · **결과 전 커밋 349ecfa90**) ·
  gabia 실행 14:42–14:59 (16 조성 · ESW 9 · 도펀트 7 × 열린/닫힌) → 원자료 커밋 4e51aba3a · 결과 `cei_x002_result_2026_09_28.json`.
  · 판정: G0 재현(240 칸 차 0) · G1 선형 · G2 가산(잔차 ≤ 1e-5) · G3 ESW **예측 5/5 적중**(1.92 V 는 x 와 무관 · 양만 1/10) ·
    **G4 적힌 그대로 위반 9** — 전부 반응식 계수 반올림(유효숫자 4 자리 · Nd 수지로 확인) · ✅ **1저자 09-28 "ㅇㅇ 그렇게 해줘" — '위반 9 · 원인 규명(반올림)' 으로 닫음**
    (결정 `D-2026-09-28-cei-x002-result` active · 결과 기록 ratified · 판정 문구·문턱은 그대로 · 'G4 통과' 금지 · 결속 시험 `test_x002_g4_closure_matches_the_ledger` 깨서 빨간불 5/5).
  · 새 사실: x = 0.02 에서 Nd 는 Co·Ni·NMC 칸에서 **전량** 인산염, 가져가는 P = k·x (**NdP₅O₁₄ 1 할**) — **9 할은 여전히 양극 TM 인산염**.
    x = 0.20 의 “전해질이 방을 전부 댄다” 는 포화점(5 × 0.20 = 1) 착시였다. Nd₂(SO₄)₃ 경로는 x = 0.02 최소 꺾임에서 0 회(0.20 은 8 회).
    계면 Δ 는 전 칸 평균이 유의폭(±0.010) 안 — 부호만(Li 자리 + · P 자리 −). 판별종은 x = 0.02 에서도 같은 10 종(§6 갭 그대로 유효).
  · 화면 정정 셋: "−50.8 meV/atom" 은 **LiCoO₂ 한 양극** 값이었다(양극 넷 −22.8 ~ −50.8) · §2 반응식 상자의 LPSCl₁.₆ 줄이 원장과 달랐다 ·
    §8b ⑧ 문장이 거꾸로였다(10.3 % 는 **면한** 몫). kb 카드 `cei_nd_manuscript_framing_2026_09_18.md` 반론 절도 같이 고침.
  · 구조 계산(PDOS·BVSE·이완 구조)은 x = 0.20 셀에 남기고 이름을 달았다 — x = 0.02 셀은 약 618 원자(단일 GPU 48 GB 초과).
  · 그림은 옛 파일을 **덮지 않고** `_x002` 로 따로 (09-17 기록 셋의 원자료 · 09-20 주간보고가 옛 파일을 가리킨다) ·
    생성기 `--series x002` (기본 x020 은 바이트 동일 확인) · 시험 +6 (값 결속 · 화면 깨서 빨간불 6/6).
- 🔴 웹앱 3 건 (⏭-NOW-w 그대로) — ✅ 1저자 09-28: **cascade v6 가 끝난 뒤 한 번에** 다시 만든다.
- **li2s 발표 덱 (09-28 오후 · 사용자 요청 "처음 보는 사람도 이해되게 · 필드 용어로 · html 공유")** — Slides 아티팩트 https://claude.ai/artifact/65foANsmpCVCaVG4zHEmuM (19 장 · 비공개 — 공유는 사용자가 Share 메뉴에서). 그림 8 장 `docs/figures/li2s_deck_2026_09_28/` · 생성기 `tools/figures/fig_li2s_deck_2026_09_28.py` (`--selftest` 15 · 깨서 빨간불 5) · CSV `db/properties/li2s_deck_2026_09_28_*.csv`.
  · 싣지 않은 것: D · σ · Ea 절대값 · 두 400 K 런의 D 비 · 300 K 외삽 · 결정질/400 원자 비교 (카드 §1c · 1저자 인용정책). β 는 내부 진단값이라 슬라이드에 '잠정' 을 박았다.
  · ⚠ li2s 는 **외부 1저자 트랙**이다 — 밖으로 돌리기 전에 외부 1저자 확인을 받는 게 맞다 (특히 β · S54 해석). 465 K·600 K 결과가 나오면 2(요약)·6(연표)·13(예비 계산)·17(진행 중) 장을 갱신한다.
  · 웹앱 `/li2s` 맨 위에 **「처음 보는 분께」 절**(같은 줄거리 · 그림 8 · 연표 · 측정 설계 · 말할 수 있는/없는 것 · 용어) — 문구는 `db/properties/li2s_brief_2026_09_28.json`, **결과 숫자는 그 파일에 없다**: 자리표시 {이름} 을 `sources` 가 가리키는 원 기록에서 `data.li2s_brief()` 가 채운다 (못 읽으면 `—` + 경고). 결과가 새로 나오면 요약 기록의 문장·sources 만 고치면 된다. 시험 `test_li2s.py -k brief` 9 (깨서 빨간불 6/6).
- **CEI Li 장부 '기울기 법칙' = 항등식 (09-28 저녁 · 1저자 *"빨리 할 수 있는 부분이면 진행하자"* · 트랙 = 우리)** — 09-19 의 dΔ/dV = a + β·(−Δ방출Li) (β 2.0051 · '유도 안 함 · 검증 전')는 경험 법칙이 아니라 grand potential 구성의 **항등식**이다: pymatgen 이 반응에너지를 **비-Li 원자당**으로 내므로 dE/dV = −ρ (ρ = 나간 Li / 비-Li 반응물 원자) · 계수 1 · 절편 0. 확인 `--li_identity`: x002 자료 같은 반응 55 쌍 계수 중앙값 **1.00001** · 바뀐 265 쌍 괄호 위반 0 · ρ 감소 0 (09-19 자료도 같다). β≈2 = 분모(모든 원자) · 칸 선택 · 표본 전압의 겹침 (같은 칸에서 분모만 바꾸면 2.89 → 1.13). 부호는 반응물 Li 항이 정하고 산물이 0–55 % 되돌린다. 기록 `cei_li_ledger_identity_2026_09_28.json` · 결정 `D-2026-09-28-cei-li-ledger-identity` **proposed** (허용/금지 서술 교체 · 09-19 '검증 전' 딱지 걷기 — **1저자 비준 뒤 화면 반영**, 그 전엔 화면 안 바꿈) · 09-19 두 기록엔 포인터만. 도구 selftest 138 · 깨기 10/10 빨강.
  · **x = 0.10 곡률 확인 사전등록** `cathode_cei_x010_curvature_prereg_2026_09_28.json` · 결정 `D-2026-09-28-cei-x010-curvature` (active) — GC |Δ(0.10) − 직선(0.02↔0.20)| ≤ 0.005 · GI 항등식 무결성(깨지면 GC 판정 안 함) · G0 x002 재현(정보). 첫 초안의 GS(β = 2.0 기울기 예측)는 항등식이라 **실행 전에 뺐다**. 조성 nd_li_010 Li5.1Nd0.1P1S4.4Cl1.6 · nd_p_010 Li5.6Nd0.1P0.9S4.4Cl1.6 (+ 양 끝·기준 다섯). 실행 `db/raw/cei_x010_2026_09_28/run.sh` → ✅ **gabia 18:24–18:28 (3 분 · @17640b9f2 · 원자료 cf17c5542)**: G0 재현 120 칸 차 0 · GI 항등식 통과(같은 반응 23 쌍 계수 1.0 · 위반 0) · **GC 통과 두 자리** (어긋남 Li +0.0004 · P +0.0008 · 문턱 0.005 · 칸 Li 23 · P 20) — 칸별로는 고전압 한 칸씩(LiMnO₂ 4.3 V 0.0053 · LiNiO₂ 4.0 V 0.0052)이 문턱을 살짝 넘는다(정보 · 그 칸 Δ 의 1 할 안팎). 결과 `cei_x010_result_2026_09_28.json` (**proposed** — 1저자 확인 시 ratified) · 사전등록 ratified(실행으로) · 화면 머리 2×2 의 '곡률은 못 본다' → x = 0.10 문장 교체 + 결속 시험 `test_x010_curvature_line_matches_the_result` (깨서 빨간불 8/8) · 도구 G0 허용폭 키 수정·칸별 목록(`x010_cell_residuals`) · selftest 139.
- **W_ad 흑연 층간 C|C 사전등록 (09-28 저녁 · 1저자 *"이것도 진행하자"* · *"덴카-덴카, 덴카-vgcf, vgcf-vgcf"* · 트랙 = W_ad DFT (우리) · 1저자 = 사용자)** —
  무음극 조성 확정(LPSCl | Ag–C (Ag + Denka Black) | VGCF) → 탄소–탄소 세 쌍은 DFT 에서 모두 **흑연 기저면|기저면**이고 입자 사이라 면내 회전이 임의(= 비정합).
  카드 `db/properties/wad_cc_graphite_prereg_2026_09_28.json` · 결정 `D-2026-09-28-wad-cc-graphite` (**active · 실행 전**) · 코드 `tools/wad/cc_graphite.py`
  (selftest 52 · 일부러 깨기 20/20 빨강 · 실제 V2 2단계 입력과 설정 20 키 동일 · 카드 문턱 결속 · `--verify_stage2` = V100 이 만든 2단계 입력을 repo 에서 다시 만들어 대조) · 입력 `db/inputs/wad_cc_graphite_2026_09_28/` (1단계 이완 9 → 2단계 SCF 44 · `run_v100.sh` 한 번에).
  · 모델: S33_{AB,SP,AA} (6층 3|3) · M41_{AB,SP,AA} (4층 위 그래핀 = V2 기하) · S44_AB · M61_AB (두께) · M41_AB_V2a (V2 격자 +1.078 %) · a 2.46604 · k 18×18×1 · far ≥ 10 Å · mv 0.01 (V2 와 맞춤).
  · 판정: GC S33_AB ∈ 0.31–0.47 · G3/G4 |ΔW| ≤ 0.01 · 두께 ≤ 0.02 · 이완 유효성. 정보: W_inc 2성 (W_AA+3W_SP)/4 (= Wang σ0 정의의 GSFE 평균) ↔ Wang 0.37 ± 0.01 (비정합 직접 측정) · σ0 ↔ 0.022 · V2 비 · ATM.
  · litdb `wang2015_graphite_cleavage_energy` (본문+SI · 논문 에이전트) — 09-23 계획의 '원문 확보 전 봉인 금지' 해소 · 0.37/0.39/σ0 22 mJ/m² 는 PDF p1·p4·p5·p6 에서 직접 확인.
  · ⏭ V100 실행 (1저자) → 회수 → repo 에서 2단계 재생성 sha 대조 + `--collect --atm` → 결과 기록 → DEM 회신 (**C–C 값 선택은 1저자** — DFT W_inc / 실험 0.37 / 둘 다 시나리오).
  · 🟢 **V100 발사 (09-28 22:3x · kgy 막힘 → gabia 경유 ssh `git archive` · CODE_ID 61e41bc6 · 해시 4 개 일치)** — 사용자 MPM(`mpm3d_compaction.py` 12.9 GB · GPU 100 %) 옆 공존:
    START_MAX_MIB 24000 (카드 이력에 실행 설정 변경 기록 · 1저자 '걍 돌려도돼') · KILL 31000 · tmux `wadcc` · 회수도 gabia 경유.
  · 📨 **DEM 7차 회신 초안 공유 (1저자 경유 · 비준 전)** — 그쪽 C–C 카드 없음 · 헤드라인 2체 유지 · C–C 둘 다 시나리오 (짝에 따라 비 1.2 ↔ 1.0 → '판별 불가' 보고 가능).
    우리가 틀린 두 곳 정정 (결정성·작용기는 W 자체 · 덴카 = 카본블랙 → '이상 기저면 조건부') — 카드 §0·§7 · Wang digest §0·§7b · 회신 메모 (`wad_dem_reply_draft_2026_09_23.md`).
  · ✅ **DEM 7차 회신 비준 (09-28 23:00 · 1저자 'ㄱㄱ' · 짝 규칙 문장 넣음)** — 원문 `wad_dem_reply_draft_2026_09_23.md` §DEM 7차 회신 원문 · §3 짝 규칙 ①–④ (② = 흑연 대조에서 Wang 0.37 에 더 가까운 D3 열 · 차 ≤ 0.01 이면 2체)를 **결과 전에 코드 결속** (`PAIR_TIE` 0.01 · `pairing_choice` · `--collect --atm` 의 `pairing_column` · selftest 53 · 깨기 22/22 빨강) · 커밋 7cf90944 · DEM 쪽 문서 기록은 DEM 세션 몫 (최종본 1저자에게 전달).
- 🟢 **탄성 modelc_2x 재개 — 대기 러너 가동 (09-28 23:17 · 1저자 '이거 다시 진행하자 가드 풀고' · 트랙 = 우리 · 1저자 = 사용자)** — 465 K 두 런이 끝나면 (≈ 09-29 00:05) 새 러너가 자동으로 뜬다 (23_p BFGS 67 이력 승계 → 23_m → 13 → 12 → fit). 실측·확인 방법은 탄성 절 '▶ 재개 대기 러너' 줄. ✅ **발사 09-29 00:03:30** (465 K 끝 00:02:05 → GPU 1 MiB 2 회 연속 00:03:29 → exec @7cf909446) · **이력 승계 확인**: 로그 `restart_mode=restart (BFGS 이력 승계) (상태 stopped)` · 새 out `The initial density is read from file` · `Starting wfcs from file` · 첫 accuracy 3.72e-5 Ry (처음부터면 ~1e4) · 옛 out → `strain_23_p.out.stopped_0929_0003` · GPU 30,586 MiB. ⏭ ~01:0x 첫 `number of bfgs steps` ≈ 68 확인 (watch `/root/logs/w_el_0928.sh`).
- ✅ **li2s 465 K 조기확인 (09-29 00:02 끝 · ⛔ 외부 1저자 트랙 · 사실 보고)** — seed3·seed4 D(2–50) 비 **STO 1.38 · MTO 1.33 ≤ 2 배** ⇒ 절차대로 계속 · 생산 평균 T 464.4 · 467.0 K (n 200,000) · MSD@50 9.4 · 10.2 Å² (C1·C2·감김 판독은 아직) · 기록 `lpscl_smallcell_glass_md_amendment_ch_2026_09_28.json` `✅_본런_465K_조기확인_결과_2026_09_29` · ⏭ 다음 편지 · 본 런 나머지 기계 = kgy 또는 탄성 뒤 (gabia 는 00:03:30 부터 탄성).
- 🟢 **li2s 본 런 나머지 8 런 → gabia 탄성 옆 한 번에 하나씩 (09-29 · 1저자 '직렬로 하나씩' · 트랙 = gabia 운용 우리)** — 예외 (3) `D-2026-09-29-gabia-uma-coexist-elastic-li2s-main` (active · 09-28 예외는 소멸·supersede 재봉인) · 러너 `tools/ionic/glass_main_queue_gabia.sh` (selftest 29 · 음성 16 · 돌연변이 8/8 빨강 · 가드: 합계 > 46,000 · 우리 > 3,500 (300 s 뒤) · host < 8,192 · 탄성 새 OOM → 우리만 kill + 큐 정지) · 큐 465:5 → 550:3 → 550:4 → 550:5 → 465:1 → 465:2 → 550:1 → 550:2 (seed1·2 는 kgy → gabia `$ROOT/init/seed<S>_final.xyz` 로 옮겨야 — 없으면 기다림). ⚠ 정정: 09-28 23:0x 에 '탄성 사전등록상 공존하면 무효' 라고 말했다 — 09-11 2차 개정 (`D-2026-09-11-elastic-conv-threshold`) 으로 이미 조건부였다 (CLAUDE.md 교훈). 23_p EXIT 통제 정지는 09-11 조항의 '중단' 아님 (1저자 09-29 · 새 결정 부속 해석). · ➕ flock 중복 가드 (큐 둘 금지 · 음성 +1 → selftest 30 · 음성 17 · 돌연변이 9/9). ✅ 1저자 09-29 *'seed1,2 는 나중에 혀'* · *'kgy가 잠시 꺼져있어'* → 첫 발사는 gabia 구조 **4 런만** (`QUEUE='465:5 550:3 550:4 550:5'` · 끝나면 종료 0) · seed1·2 (465 · 550 × 2) 는 kgy 가 켜지면 구조를 `$ROOT/init/seed<S>_final.xyz` 로 옮겨 같은 러너로 따로. ⚠ kgy 가 꺼질 때 li2s 600 K 파일럿 (tmux gp600) 이 돌고 있었는지 켜지면 먼저 본다 — 끊겼으면 규칙대로 흔적 보존 뒤 재실행. 🟢 **발사 09-29 01:25:36** (tmux `glassq` · worktree `/data/work/wt_li2s_0929`) — 구조 판별 4/4 값으로 OK (seed5 최단 P–S 2.0302 · PS₄ 11/12 · ρ 1.6181) · T465 seed5 PID 2023556 · run_meta = seed3 T465 판 (01:26:37) · 시작 전 GPU 합계 39,990 MiB. ⚠ **탄성 pw.x 가 39,972 MiB** — 00:17 첫 SCF 때 30,586 에서 올랐다 (단계마다 다르다 · 09-11 기록 피크 41.2 GB 안). 결정문 rationale 의 '보통 32.6 GB (여유 16.5)' 는 첫 SCF 값 기준이라 낙관이었다 — 실제 합계 ≈ 42 GB · 물리 한도까지 ≈ 7 GB · 가드 46,000 까지 ≈ 4 GB. 최악 43.2 GB 분석은 그대로.
- ✅ **Nd CEI 머리 2×2 에 가운데 x = 0.10 행 (09-29 · 1저자 *'이거 내용도 추가안됐는데 수정해서 넣자 0.1도 돌렸잖앙'* · 트랙 = 우리 CEI)** — Li 자리 +0.0183 (20/20) · P 자리 −0.0344 (16/20) · 여섯 조성 공통 칸 = 09-19 의 같은 20 칸 · 09-19 네 값 재현 차 5e-6 · 가운데 어긋남 공통 20 칸 Li +0.0001 · P +0.0008 (판정은 GC 자리별 유효칸 그대로) · 머리 문장 '0.02 · 0.10 · 0.20 을 잇는 다리' · Nd 카드 §8 같은 값 · 결과 기록 `cei_x010_result_2026_09_28.json` **ratified** (이 발화를 1저자 확인으로 적음 — 아니면 되돌린다) · 결속 시험 +1. ⚠ 사용자가 본 화면은 09-28 15:38–18:54 KST 판 (x010 문장이 들어간 ae0275cf 이전) — 그 화면 서버는 evac 을 다시 받아야 한다.
- ⏭ **1저자 확인 둘** (+ WAD-CC V100 실행) — ~~x010 결과 기록(proposed → ratified)~~ ✅ 09-29 ratified · 항등식 결정(proposed → active, 비준되면 화면(머리 2×2 문단 · §1 상자 · 방법 상자 · §9) 교체 + 결속 시험 → 저녁 600 K 판독 · V4 집계 · 465 K 발사 확인 → 새벽 465 K 조기확인 → li2s 다음 편지 → CEI 같이 읽기 §2 (x = 0.02 판) → (v6 끝) cascade 매니페스트. (CEI G4 처리는 09-28 오후 닫힘.)

### ⏭-NOW-y. 2026-09-28 새벽 — **주간보고 09-21~27 게시 · 이 세션 컨텍스트 소진 → 서브 브랜치로 대피 (인계 카드)**

> 이 블록 동안 **원격 기계를 안 건드렸다** (계산 0 · kgy·gabia·V100 명령 0). 원격 상태는 ⏭-NOW-x 의 마지막 실측
> (09-27 14:02 · V4 bound 끝 · far 진행)이 최신이고, 그 뒤는 사용자가 붙여 줄 watch 출력으로만 갱신한다.

- ✅ **주간보고** `kb/reports/weekly_2026_09_27.md` (화면 `/weekly` 기본 문서 · 처음 보는 사람용 용어 풀이 · §0 = canonical 갱신 1 (lpsocl Ea 5시드) + 봉인 문장 1 (b2o3) · 새 citable 0 · ⛔ W 값 미게재) ·
  그림 3 장 `docs/figures/weekly_2026_09_27/` · 도구 `tools/figures/fig_weekly_2026_09_27.py` (selftest 양성 12 · 음성 8 · 음성 가드 6 개 지워서 빨간불 확인) · Origin CSV 4 벌 (`db/properties/*_origin_2026_09_27.csv`).
- ✅ 지난 두 주 주간보고 제목 **요일이 하루씩 밀려** 있었다 (`(일) ~ (토)` → 실제는 월 ~ 일) — 제목만 고치고 정정 줄을 달았다.
- ✅ 이 절 머리 줄의 겹친 굵게 → 대시보드 `**` 누출 (웹앱 시험 1 건 빨간불) 수정 — 위 ⚠ 정정.
  웹앱 전체 시험 실측 (09-28): **584 passed · 2 skipped · 3 failed** — 남은 3 건은 cascade manifest (⏭-NOW-w 🔴 · 09-22 ESW 수정 여파 · 해시만 다시 박지 않는다)로 알려진 빨간불이다.
- 📦 **대피 인계 카드** `kb/projects/handoff_2026_09_28_evacuation.md` — 다음 세션(서브 브랜치)에 붙여 넣을 프롬프트 · 지금 상태 · 열린 일 · 돌아오는 법(병합 요청 문서).
- ⏭ 이어서 할 것은 ⏭-NOW-x 의 ⏭ 줄 그대로 — ① V4 9 잡 집계(+ATM 열) → DEM 회신 7 → 점착 DFT 마감 기록 ② V5 개정 v6.1 1저자 비준(외주 보낼 때 1저자가 알림) ③ li2s CH 회신 → 개정 v2 → 본 런 설계 ④ 탄성 23_p 새 러너로 재개(V4 뒤) ⑤ cascade 산물 갭 재생성(HOLD) ⑥ Li₂S 4×4×4 gabia 재프로브(탄성 뒤).

### ⏭-NOW-x. 2026-09-26 저녁 → 09-27 새벽 — **A′ S4 V2 끝 · DEM 인계 (남은 것 V4 하나) · gabia 탄성 동결 + V4 GPU 시험 대기**

- 🔴 **A′ (W_ad · 사용자 1저자) — S4-1 `V2_top_fcc_relax` (V100 · 00:17–03:12 UTC · 10069 s) 가 nstep 200 을 헛돌았다**: 199/199 스텝 `energy_new > energy_old` · bfgs 이력 초기화 22 회 ·
  Total force 0.1297–0.1322 Ry/Bohr 제자리 · 고정 Ag 바닥층 3 원자(z 0.50) 에 **+0.195 Ry/Bohr 씩 같은 +z 힘** = 에너지·힘 불일치. 러너는 "미완료 · 뒤 잡 안 돌림" 으로 멈춤 (뒤 3 잡 미착수 · GPU 유휴).
  · **원인** = 쌍극자 보정 톱니 불연속 구간 `[c−1.5, c−0.5] Å` 가 기판 바닥층의 **주기 영상(z = c+0.5) 1.0 Å 아래** — QE 문서 *"change of slope must be located in the empty region, or else unphysical forces"*.
    종전 `make_endpoints` 검사는 흡착층 쪽만 보고 `empty_in_both_endpoints: True` 를 **상수**로 적었다 (한쪽 검사 + 상수 깃발 · 내 설계 오류 · `silent_wrong_path` 사례 8).
  · ✅ 고침 `build_aprime_interfaces.dip_region` (집합의 진공 중앙 · 양쪽 핵 ≥ 4 Å · 폭 1 Å · 미달 SlabError · selftest **26/26** · s3 **16/16** · 음성 3) → **S3v2 패키지** `db/inputs/wad_aprime_s3v2_2026_09_26`
    (구조 sha 38 = v1 동일 · pw.in 38/38 emaxpos/eopreg 만 · 후보 9 여유 4.0/4.0 Å · manifest `069894c6…`). v1 패키지는 보존 · 실행 금지.
  · 📄 **개정 2** `wad_aprime_pilot_prereg_v5_amendment_2_2026_09_26.json` · **S3v2 봉인** `wad_aprime_s3v2_seal_2026_09_26.json` · 결정 `D-2026-09-26-wad-aprime-amend-2-dipole-region` ·
    `D-2026-09-26-wad-aprime-s3v2-seal` — ✅ **1저자 '비준' (09-26 저녁)** → 전부 active · 개정 2 digest e2bec8f0a7f9eac0… · 봉인 v2 6df8c01382a17b61… · v1 봉인 결정 superseded. 진단 기록 `db/raw/wad_aprime_s4_v2_2026_09_26/…_fail1_dipreg_diag_2026_09_26.json` (실패 실행 값 사용 금지).
  · ⏭ 비준되면: 개정 2 · 봉인 v2 · 결정 2 를 active/ratified 로 (digest 기입 · v1 seal 결정 superseded) → 커밋·푸시 → **V100 코드 갱신은 kgy `v100-serve` 경로** (kgy fetch → update-ref → V100 `git archive | tar`) →
    V100 에서 실패 폴더 `V2_top_fcc_relax_fail1_dipreg` 보관 확인 → 러너 `IN=db/inputs/wad_aprime_s3v2_2026_09_26/qe` 로 4 잡 재발사 → **재개 규칙**(첫 10 BFGS 스텝 Total force 감소 · energy_new < energy_old 다수) 확인.
  · ⚠ V4 GPU 시험(gabia) 은 **탄성(modelc_2x · 41 GB) 이 끝난 뒤** — GPU pw.x 둘을 겹치지 않는다.
  · ✅ **S4 V2 결과 (09-26 22:4x)** — `db/properties/wad_aprime_pilot_result_v2_2026_09_26.json` (citable false): registry 4 W 폭 0.0004 · d₀ 격자 안 국소 최소 · **G3 FAIL**(직접 8→10 Å ΔW > 0.01 · D3 꼬리) · **G4 수치 미검증(k)** · e70·smearing ½ 통과 · UMA Δ 참고. ⚠ 첫 집계의 끝점 조각 문턱 오독 정정(조각 = V3·V4 모델). ✅ 1저자 '권장하는걸로' (09-26): 8 Å 값 + G3 FAIL 라벨 + 10 Å 병기 · 게이트 읽기 확정 · DEM 회신 5 발송 ✅ → **DEM 5차 회신 수령**(V2 두 값·라벨 수령 · SE 쌍 보류 확정 · 질문: 48 GB 안의 더 작은 SE 소모델 → **프로브 3 변형 전부 불합격(61–80 GB) · 없음 확정** · 회신 6 발송 ✅) · 결정 `D-2026-09-26-wad-aprime-v2-report`. ✅ **DEM 6차 확인 수령 (09-26 밤)** — SE 쌍(질문 ①) 보류 유지 · Ag–C 두 값(라벨 그대로)으로 질문 ② 기하(Ag–C ↔ VGCF 호스트)부터 설계 · C–C 쌍은 DEM 쪽 문헌 카드 · 벤젠 조각 참고로 수령 → **열린 질문 0** (원문 `wad_dem_reply_draft_2026_09_23.md` §DEM 6차 확인). 🟢 **V4 GPU 시험 실행 중 — 시험 1 `trial_V4_far_e52_m2` 시작 09-27 10:31:39** (248767 끝 10:31:38 · 시작 전 GPU 합계 1 MiB · 호스트 여유 56.8 GB · pw.x 425606 · 순간값 38,826 MiB = CPU 추정 33.58 GB 의 ~1.16 배 · 판정은 피크) (새 판 ac99c7c45 · jobs.json d6415d75 · DRY_RUN ⛔ 0). ✅ **시험 1 far 셀 합격 (10:40:19)**: 완료 1 · 중단 0 · **피크 39,230 MiB** (≤ 44,000 · CPU 추정 33.55 GB 의 ~1.14 배) · 519 s · rc 0 (⚠ 내가 'rc 2 가 정상' 이라 했는데 gabia 는 0 — 판정에서 rc 를 뺀 게 맞았다) → **bound·far·G4 k1·s05 6 잡 실행 허가**. ✅ **시험 2 G3 c+2 셀 합격 (10:48:43)**: 완료 1 · 중단 0 · 피크 **41,518 MiB** (여유 2,482 · CPU 추정 35.36 GB 의 ~1.15 배) → **두 셀 합격 = 본 잡 9 개 허가** · 기록 `db/raw/wad_aprime_v4_gpu_trial_2026_09_26/trial_result_2026_09_27.json` · 🟢 **본 잡 발사 (09-27 10:52:30 · tmux `v4main` · 런 `/data/work/runs/wad_aprime_s4_v4_2026_09_27` · 9 잡 · 첫 잡 V4_s_outer_A_bound)**. ✅ 집계기 조각 모드 `collect_aprime_s4.py --v4 <S3v2 패키지> --raw <원자료>` (ΔE_frag eV/조각 · G3 5 · G4 10 meV = ΔE_frag **변화** · e70 = RESOURCE_BLOCKED · 측방 영상 거리 · selftest 25/25 · 돌연변이 3 빨간불). ✅ **D3 3체(ATM) 열 — V2 계산 (09-27)**: 결정 `D-2026-09-23-wad-d3-twobody-atm-separate` 의 '별도 열' 의무가 V2 보고 때 빠져 있었다 → ΔW_ATM **−0.069 J/m²** (8 Å · W 의 −16 %) · −0.076 (10 Å) → 2체+ATM 0.366 · 0.373 · 헤드라인 2체 유지 · ⏭ 다음 DEM 회신(V4 와 함께)에 별도 열 · 기록 `db/raw/wad_aprime_s4_v2s2_2026_09_26/d3_atm_column_2026_09_27.json`. 📦 **V5 VASP 외주 준비본 (09-27 · 1저자 'vasp 외주건으로 만들어보고 codex 리뷰 · 될지는 모르지만 준비')** — 패키지 `db/inputs/wad_aprime_v5_vasp_2026_09_27` (18 단일점 · 봉인 S3v2 구조 sha 결박 · PAW_PBE Li_sv/P/S/Cl/Ag · ENCUT 520 · MP1 σ 0.136 · IVDW 12 명시 · LDIPOL · 재시도 1 회 · 파일럿 1 잡) · 도구 `tools/wad/build_v5_vasp_package.py` (build/check/collect · selftest 37 · 돌연변이 5 · 가짜 VASP 끝-끝) · 개정 3 초안 + `D-2026-09-27-wad-aprime-v5-vasp-route` (proposed) · ⚠ 결과 전 D3 만 예측: V5 G3(ii) +0.0095 (문턱 0.01) 경계선 → 3b(G5 자격용 G3 를 W_PBE 로) 를 CE 에 물음 · **Codex CE 회신 = NO-GO** (`codex_CE_reply_…` · P0 4: 성능 태그 `NCORE = 1 ; EFIELD = 0.01` 우회 · 지난 OUTCAR 재사용(VASP_CMD=false 로도 OK) · POTCAR sha 미검사·TITEL 날짜 버림 · UMA NaN → G5 PASS · P1 5: 승인본 미대조 · 결측·빈 반송 exit 0 · r1 과잉 승격 · D3 1 % 는 예산 아님 (ΔD3 허용 폭 0.0949) · **G3 산술: +0.0095396 + 0.0004 = 0.0099396 < 0.01 — 내 'FAIL' 서술 틀림** · 3b 원안 반대 · 3c 찬성) → ✅ **v2 (09-27)**: 도구 v2 (selftest 82 · CE 재현 전부 음성 · 배포 러너 bash+가짜 VASP 실제 실행 · 돌연변이 20/20) · 패키지 재생성 (구조 불변 · INCAR 에 VDW_RADIUS 50.2 / VDW_CNRADIUS 21.17 · MANIFEST `ab945a7b…`) · 개정 3 v2 (digest `243ccf8c…` · 3c 채택안 · 3b′ 문턱 없는 잔차 진단 · PP PBE_54 전체 TITEL · VASP 버전 일치 · D3 예산 쌍 0.005 / G3 차이의 차이 0.001 · 파일럿 2 잡 재사용 · 최대 36 실행) · 결정 여전히 proposed · **Codex CF 회신 = NO-GO** (`codex_CF_reply_…` · P0 3: 설정·PP 모순 + rc/미수렴 조합을 r1 이 덮음 · PP 등록부 없이(또는 `{}`) 최종 G5 PASS · G4 far 에 같은 D3 이동(0.045 %)으로 ΔW 0.021 FAIL → 0.019 PASS · P1 3: 마지막 TOTEN NaN 인데 앞 값 사용 · 실물 5.4.4 `Edisp (eV)  -28.80731` 무콜론 못 읽음 · tar 실패인데 '✅ 끝' exit 0 · D3 예산 조건부 찬성 · 3b′/3c 찬성 · 리뷰어 환경엔 simple-dftd3 없어 selftest 재현 안 함) → ✅ **v3 (09-27)**: 증거 모순을 실행 상태보다 먼저 (모순 = r1 자격 없음 · 시도 사이 일관성은 모든 시도) · 최종 `--collect` 는 봉인 PP 등록부 필수 (없으면 2 · `--pilot` 만 예외) + 등록부 내용 검증 · G4 같은 기하 Edisp 동일성 ≤ 1e-4 eV · 에너지 = 마지막 레코드 유한수 + 최종 FREE ENERGIE 구획만 · **실물 VASP 5.4.4 OUTCAR 픽스처** (SDCP C12 정적 · SCF 단계 TOTEN 은 D3 빠짐 · DIPOL 줄 없음 · `min pos 520`/NGZF 560 = INCAR DIPOL_z 0.4278+½ 실측 → DIPOL 검증 둘째 길) · INCAR 에코 제외 · D3 계수 해석값 대조 · 러너 포장 실패 4 + `PACK_ONLY=1` · total_w_citable · run_id 형식 · 원자적 mkdir · selftest **130** · 돌연변이 **38/38** (첫 판에서 '최종 구획 요구' 가 살아남아 시험 보강) · 패키지 재생성 (입력 불변 · MANIFEST `da260794…`) · 개정 3 v3 (digest `a4ac661d…`) · ✅ Codex CG 회신 **NO-GO** (새 P0 없음 · P1 3 — POTCAR 본문 누출(준비 실패·PACK_ONLY) · 봉인 파일럿 run_id 미대조 · TITEL 접두 오판 · S3/S5 찬성 · S4 조건부) → **v4** (도구 f35606c6… · 허용 목록 포장 + 구성원 검사 · PILOT_NOT_SEALED · TITEL 접두 규칙 · 권고 3 · selftest **155/155** · 돌연변이 **13/13** · 패키지 재생성 입력 불변 MANIFEST `ccbc0988…` · 개정 3 v4 digest `dbcbc486…` · 실제 패키지 끝-끝에서 리뷰어 세 재현 전부 차단) → ✅ Codex CI 회신 **NO-GO** (CG P1 3 해제 · 새 P0 없음 · **P1 1: pack() 이 find/sort/tar tzf 실패를 성공으로 승격** · S1–S6 전부 찬성 · 재현 묶음 zip → `db/raw/codex_CI_repro_2026_09_27`) → **v5** (pack() 단계별 성공 확인 · TITEL_TRUNCATED · cut 게이트 문구 · selftest **175/175** · 돌연변이 CI **11/11** · MANIFEST `85bfebdb…` · 개정 3 v5 digest `2b3a0ad4…` · 실제 패키지 주입 4 종 전부 종료 4 · 리뷰어 repro 스크립트 그대로 종료 0) → ✅ Codex CJ 회신 **NO-GO** (CI 경로 3 해제 · **P1: 관리 파일 목록 쓰기 실패가 뒤 명령에 가려짐** (23·24 구성원 묶음 종료 0) · S1–S6 찬성 · 권고 3 · zip 13 파일 → `db/raw/codex_CJ_repro_2026_09_27`) → **v6** (쓰기마다 검사 + 목록 내용 검증(디스크 기준) · sha 명령/형식 분리 · 정리 실패 ⚠ 0 · 발송 조건 · 지원 환경 · selftest **194/194** · 돌연변이 CJ **12/12** · MANIFEST `8118bbc0…` · 개정 3 v6 digest `eb5e36fa…` · 실제 패키지에 리뷰어 probe 둘 --assert-fixed 종료 0) → ✅ **Codex CK GO** (09-27 · 준비본 v6 기술 검토 · CJ 주입 17 + 추가 16 전부 종료 4 · 새 P0/P1 없음 · S1 잔여 위험 문장 · P2 정리 2 → 개정 3 **v6.1** digest `8a1554e9…` (문구만 · 패키지 MANIFEST `8118bbc0…` 그대로) · zip 18 파일 → `db/raw/codex_CK_repro_2026_09_27`) → ⏭ **1저자 비준** (개정 v6.1 → 결정 `D-2026-09-27-wad-aprime-v5-vasp-route` active — 비준은 1저자 몫 · GO ≠ 실행·인용 승인) → 업체·예산 → 파일럿 2 잡 → --seal_pp → 16 잡 → --collect. · 배포 zip `wad_aprime_v5_vasp_2026_09_27_v6_f4441c426.zip` (sha256 `5b7cad0b897cb54c…` · `db/properties/wad_aprime_v5_vasp_handoff_v6_2026_09_27.json`) 1저자 보관 — **외주 보낼 때 알려 주기로** (비준 → 발송 순서). ⏭ **점착 DFT 마감 순서**: V4 집계(+ATM 열) → 결과 기록 → DEM 회신 7 (V4 참고 + V2 ATM 열) → **마감 기록** (SE|SE 경보 원인 미분류로 닫음 · P1/P2 없음 · P3 요청 없음 · V3 제외 · V5/G5 미검증 · 허용·금지 · 재개 조건) + 원장 systems 갱신 (P1a·P1b·P2 '입력 전' 이 낡음). ⚠ 정오(결과 전): 게이트 읽기 근거의 '0.01 J/m² × ~100 Å² ≈ 6 meV' 는 **63 meV** — 조각 문턱은 카드 원문 그대로(면적 환산보다 ~12 배 엄함) · `wad_aprime_gate_reading_erratum_2026_09_27.json`. 🔎 **첫 반복 accuracy 16,527 Ry 원인 = Li PP 원자밀도 부족 (설정 오류 아님)**: starting charge 510.5582 → 534 (−23.44 e) · modelc_2x 도 563.6566 → 588 (−24.34 e) — **Li 하나당 0.4508 e 로 두 계가 6 자리까지 같다** (V4 Li52·P8·S42·Cl8 vs modelc Li54·P10·S44·Cl16 · 다른 원소 비율이 달라 Li 만의 몫으로 확정) ⇒ `li_pbe_v1.4.uspp` 의 원자밀도가 ~2.55 e (부분 이온화 기준) · QE 가 밀도를 4.6 % 균일하게 키워 Li 없는 벤젠에 ~1.4 e 가 더 얹힘 → 출발 쌍극자 −118 D · Potential amp 3.15 Ry → 반복마다 26 → 7.5 D · −0.70 → −0.20 Ry 로 정상 감쇠 · accuracy 16,527 → 1,032. 우리 LPSCl 계산 전부(탄성·SE|SE)가 같은 출발을 겪고 수렴했다 — 본 잡은 SCF 반복이 조금 더 들 뿐. — 패키지 `db/inputs/wad_aprime_v4_gpu_trial_2026_09_26` (far 셀 · G3 c+2 셀 · 52 Ry · electron_maxstep 2) · gabia tmux `v4trial` · worktree `/data/work/repo_wad` · `WAIT_PIDS=248767`(23_p) · START 2048 · KILL 44,000 · 런 `/data/work/runs/wad_aprime_v4_trial_2026_09_26` · DRY_RUN ✓ (PP 6 해시 · GPU 런타임). ⚠ **결과 전 정정**: 첫 발사판은 calc=scf 라 첫 시험 뒤 러너가 멈출 판이었고 PASS 의 'rc 0' 도 틀렸다 (잘린 SCF = exit 2) → calc probe · rc 판정 제외 · 러너 ⑪ 가드 (조용히 틀린 경로 10번째). 판정 = 완료(probe 규칙) · killed 0 · peak ≤ 44,000 → 그 셀 종류 본 잡. ⏭ **DEM 에 남은 인계 1 건 = V4_s_outer_A 9 잡**(gabia · GPU 시험 `electron_maxstep 2` scf → 피크 ≤ 44,000 MiB 면 본 실행 · CPU 추정 33.6/35.4 GB @52 Ry · 순서 bound·far → G3 3 → G4 k1 2 · s05 2 · e70 은 RESOURCE_BLOCKED) — 조각 모델이라 G3/G4 는 ΔE_frag 변화 5·10 meV · eV/조각 · J/m² 환산 금지.
  · ✅ **S4-1 완료 (09-26 19:16 · V100 · S3v2)** — 4 잡 모두 1 BFGS 스텝에 수렴 · 톱니 진폭 0.0035 Ry · 재개 규칙 통과. ✅ 원출력 회수 (43cf9c6fe) · ✅ `--v2_ed` ×4 → `db/inputs/wad_aprime_s4_v2_stage2_2026_09_26` (29 잡 · d₀ 3.3017/3.3045) · **부록 봉인 ✅ 비준** (`wad_aprime_s4_v2_stage2_seal_2026_09_26.json` · 9085cb4aec2bf184…) → kgy serve → V100 29 잡 실행 (tmux `s4v2c` · 4 세트 순차) → S4 집계기(미작성) → G3·G4 판정 · 결과 기록.
- ✅ **b2o3 사건빈도 — 15 런 통합 완료 (09-26 22:3x)**: kgy s5 3/3 끝 → gabia `s5.incoming` rsync → `rsync -c --dry-run` 빈 출력(바이트 동일) → 막는 파일(107 B) `s5.blocker_removed_0926` 로 치우고 mv → **s2–s6 전부 3/3 msd.json + ensemble** (s2·3·4 gabia · s5·6 kgy · 개정 1·2).
  ⚠ 카드대로 다음은 **전도도 자격(--mto)이 아니라** ① 무효조건(512 · [2,2,1] · 조성 · 400 ps · save_fs 100 · turbo 전 15 런) ② 런마다 `framework_site_census.py --card lpsocl_box331_closure_amendment_2026_09_11.json` ③ 온도별 사건 빈도(Garwood 95 % · 0 이면 단측 상한) · k/5 · t₁ 중앙값(절단) · 움직인 원자 비율(P 32 · 자유 S 48 · Cl 64) · 겉보기 활성화는 10 사건 이상 온도 2 개 이상일 때만. ⛔ D·Ea·σ 재개 금지 (카드 금지 서술).
  ✅ **결과 (09-26 23:0x)** `db/properties/b2o3_framework_event_rate_result_2026_09_26.json`: 무효 0 · P 결합 음이온 이탈 **0** (15 런) · 세 온도 모두 사건 있음 (자유 S 42–71 · Cl 8.5–52 · P 중심 2–19 /ns/셀 vs 대조군 0 · 상한 0.75) · ⚠ 과분산(분산/평균 2–17) · 650 K 비단조 · 겉보기 활성화 χ²/dof 15·33 (서술). 봉인 문장만 인용.
- ⏭ **탄성 modelc_2x (사용자 1저자) 재개 — 1저자 09-26 "b2o3 끝나서 modelC 영률 다시 이어가자"** (09-23 순서 b2o3 → 탄성 → Li₂S 그대로). 러너 `run_elastic_relaxedion_gabia.sh`
  **`SYS=modelc_2x` 명시**(09-23 함정: SYS 없이 comp2 기본값으로 대기했었다) · 수렴점 skip · 소진점(23_p 등) nstep 200 · trust 0.05 재실행 · VRAM 가드 32000 · host 30 GB.
  ✅ **발사 09-26 18:11:49** (tmux `el_mc2x` · repo `/data/work/repo` @30e1e90eb · 로그 `/root/logs/el_modelc2x_0926.log`): 점검 = GPU 1 MiB · host 55 GB · 러너 최신판 ✓ · V0 ✓ · 6/12 수렴 ·
  `23_p` 옛 .out → `strain_23_p.out.exhausted_0926_1811` 보관 · **`restart_mode='restart'`(BFGS 이력 승계) · nstep 200 · trust 0.05** · 18:19 실측 SCF 11 반복 · pw.x **30,018 MiB**(PID 248767).
  남은 순서 23_p → 23_m(찌꺼기 덮어씀) → 13_p/m → 12_p/m → 12/12 면 fit → `elastic_fit.txt` 붙여받기. watch: `ALL=1 bash tools/elastic/watch_elastic.sh`.
  ⏸ **러너 동결 (09-26 밤 · 1저자 'stop해도돼' + '아쉬운데' → 23_p 는 끝까지 · 다음 점은 V4 뒤)**: 23_p pw.x **248767** 은 계속 (bfgs 55 · Total force 0.0048 · 5h43m) ·
  러너 스크립트 bash **248598** 만 STOP — ✅ 확인 09-27 00:07 (2 s 간격 3 회 `T+` · 창 셸 `Ss+` · pw.x `Rl`) (창 셸 248597 까지 STOP 하면 tmux 가 CONT 해서 두 번 헛발질 — CLAUDE.md 공통). 23_p 가 끝나도 23_m 을 안 띄운다.
  ▶ **재개 = `kill -CONT 248598`** (V4 가 GPU 를 비운 뒤 · cmdline 이 run_elastic_relaxedion 인지 먼저) — 러너가 23_p 상태(수렴이면 skip · 소진이면 FAIL 표시)를 보고 23_m 부터 이어 간다.
  ⚠ watch 의 "진행 strain_23_m · 반복 1" 은 **9일 전 찌꺼기 파일**이었다 → ✅ watch 고침 (09-27 · 최근 갱신 파일을 진행으로 · '⏸ 중단' 상태 · selftest 15).
  📊 **23_p 진단 (09-27 10:0x · 1저자 'bfgs 몇 번')**: 이 실행 BFGS **50 → 66** (16 스텝 · 15.4 h · 스텝당 ~58 분) · 거부 0 · 이력 초기화 0 (건강) · max|F| 0.0007–0.0012 (최근 15 중 7 이 < 1e-3 — 힘 조건은 사실상 충족) · **ΔE 매 스텝 −3.1…−4.8e-5 Ry (문턱 1e-5 의 3–5 배 · 줄어드는 경향 없음)** = 평평한 방향으로 미끄러지는 중 · σ_yz −5.17 → −5.00 kbar (아직 움직임). 막는 건 에너지 조건 — 끝이 안 보임 (최악 nstep 200 까지 ~183 스텝 ≈ 7 일).
  ⚠ **러너 재개 결함 고침 (09-27)**: EXIT 로 세운 relax 가 `unconverged` 로 떨어져 restart 줄이 지워지고 **원래 좌표에서 처음부터** 돌 판이었다 → `stopped` 상태 + `_resume_restart` (소진·세운 점 + `tmp_<t>/<t>.bfgs` 있을 때만 승계) · selftest 음성 10 · 돌연변이 3 빨간불 (조용히 틀린 경로 11번째). ⇒ **23_p 를 세웠으면 재개는 새 러너로만** (옛 러너 코드로 새로 띄우면 처음부터 돈다).
  ⏸ **23_p EXIT 감시 발사 (09-27 10:26:30 · 1저자 · tmux `stop23p` · 스크립트 `/root/logs/stop23p.sh` · 로그 `/root/logs/stop23p.log`)**: '대기 — 지금 BFGS 66' 확인 → BFGS 67 끝(`new trust radius` 줄 +1)에서 `strain_23_p.EXIT` → pw.x 248767 이 저장하고 섬 → v4trial 자동 시작 · EXIT 파일은 감시가 지운다. ✅ **23_p 곱게 섬 (09-27 10:31:35)**: BFGS 67 끝 10:31:30 → EXIT → 5 s 뒤 종료 · 출력 끝 **'Program stopped by user request' + JOB DONE** (새 러너 `stopped` 판정 문구 실측 일치) · `strain_23_p.bfgs` 3,932,165 B @10:31:26 (이력 저장). 재개 = 새 러너 → BFGS 67 부터 restart. 탄성 러너 248598 여전히 `T+`.
  ▶ **재개 대기 러너 가동 (09-28 23:17 · 1저자 '이거 다시 진행하자 가드 풀고')** — gabia 블록 E1 실측: 옛 러너 248598 `kill -9` (`T+` · 자식 = 좀비 mpirun 248755 · **CONT 안 함** — 옛 코드는 23_p 를 unconverged 로 읽고 23_m 으로 넘어가며, 그때 GPU 가 비어 보여 UMA 옆에 바로 pw.x 를 띄웠을 것) · stop23p 감시 없음 · EXIT 파일 없음 · `.bfgs` 3,932,165 B @09-27 10:31 · 옛 out 마지막 `number of bfgs steps = 67` · 새 worktree `/data/work/wt_elastic_0928` @7cf909446 (c181c2f3 포함 · selftest ✅) · DRY_RUN 물리 설정 11 줄 = 09-26 로그 (diff 0 — 사전등록 무효조건 '설정 다름' 대조) · 대기 러너 `/root/logs/el_resume_0928.sh` (tmux `el_mc2x_0928` · 로그 `/root/logs/el_modelc2x_0928.log`): 465 K 두 PID (1848161 · 1848169 · 명령줄 대조) 끝 → GPU used ≤ 500 MiB 2 회 연속 → 새 러너 exec. **기다린 이유**: 탄성 사전등록 무효조건 *'gabia 에서 pw.x 와 UMA 를 동시에 돌렸다'* (`shear_b2o3_vs_lpscl16_2x_prereg_2026_09_10.json`) · 465 K 발사 기록 *'두 런이 도는 동안 GPU pw.x 를 올리지 않는다'*. 로컬 시험: 가짜 PID·nvidia-smi 로 양성 1 · 음성 3 (EXIT 파일 · 러너 이름 겹침 · GPU 재점유 리셋). ⚠ 발견: 09-26 창 셸 248597 이 `bash -c "cd /data/work/repo && SYS=modelc_2x bash tools/elastic/run_elastic_relaxedion_gabia.sh > …"` 로 **러너 이름을 달고 있었다** → 가드 `pgrep -fc ≤ 2` 에 1 로 셌다 (명령 치환 서브셸은 pgrep 으로 exec 돼 안 센다 — 로컬 재현) · 대기 러너·watch(`/root/logs/w_el_0928.sh`)는 이름을 안 단다. ⏭ 확인 둘: ① 뜬 직후 로그 `strain_23_p.in ← … restart_mode=restart (BFGS 이력 승계) (상태 stopped)` ② ~1 h 뒤 새 out 첫 `number of bfgs steps` ≈ 68 (1 이면 처음부터 — 즉시 멈추고 본다). ⚠ 뜨면 gabia GPU 를 수일 잡는다 (23_p 최악 ~7 일 + 남은 5 점) — li2s 본 런 나머지는 kgy 또는 탄성 뒤. ✅ **09-29 00:03:30 발사 · 이력 승계 확인** (density·wfc from file · 첫 accuracy 3.72e-5 Ry) — ⏭-NOW-z 줄 참조.
  ⏹ **분할 취소 (09-26 밤 · 1저자 'v100 관련해서 안 옮겨도 돼')** — 탄성은 gabia 에서 끝까지. 아래 패키지는 만들어 뒀지만 **미사용**. 옛 계획:  strain_12_p · 12_m 을 **V100** 에서 (`db/inputs/elastic_modelc_2x_split_2026_09_26/qe` · gabia 러너 패치본 그대로 · PP sha 4 종 정본 일치 · run_sese_gpu.sh · KILL 32,200 MiB — gabia 실측 30.0 GB 라 빠듯). ⚠ **gabia 가 12_p 에 닿기 전에** V100 pw.out 을 gabia `$WORK/strain_12_{p,m}.out` 로 넣는다 (안 넣으면 gabia 가 다시 돈다).
- 🟢 **li2s 회신 CC 후속 (09-26 저녁 · 추석 끝 · 사용자 '바로 하면 됨')** — B 실측 3 건 ✅: T550 β STO 0.805 · MTO 0.856 · **σ(β) 0.010** (b=12 · 사다리 성김) → STO 는 '경계·구분 불가' · T400 β 0.641 = 9.9 σ 아래 · seed5 궤적: P30 이 49 ps(용융)에 S32 잃고 PS₃ · S–S 는 388 ps 냉각 중(설정 912 K) S54–S59 **P30–S59–S54 말단 과황화** · 300 K 까지 97.9 % 유지 (raw `db/raw/lpscl_smallcell_glass_cc_2026_09_26/seed5_ss_event_cc.json`).
  기록 `db/properties/lpscl_smallcell_glass_md_cc_followup_2026_09_26.json` (B1–B3 · A1 C2 원인별 · A2 점유환산 장부 67.4 h vs 벽시계 156.9 · A3 카드 개정 초안 9 항 · C 400 K 연장 미결). ✅ **C 채택 (사용자 '채택 ㄱㄱ' · 400 K prod **800 ps** · 파일럿 재실행 → 재판독 → 본 런)** · 개정 초안 `lpscl_smallcell_glass_md_amendment_cc_2026_09_26.json` + 결정 `D-2026-09-26-lpscl-smallcell-glass-amend-cc` (proposed · 외부 1저자 확인 대기) · **최종 보고판 `kb/projects/li2s_glass_external_first_author_report_2026_09_26.md`** (4 수정 반영 · Q-CC-1~3) → ⏳ 사용자 검토 → 발송 → 회신 CD. 🟢 **파일럿 400 K 800 ps 발사 (09-26 20:11 · kgy tmux `gp400x` · PID 2826487 · 초기구조 relax 판 final.xyz f7d95f98… · run_meta 무효조건 전건 ✅ · 3-way 공유라 ≈ 1 일)** → ✅ **끝 (09-27 14:07 watch: 드라이버 마지막 줄 `→ …/ensemble_results.json` · md.log 805 ps = 평형 5 + 생산 800 · 415.7 K · 단일 온도라 Ea None 은 정상)** → ✅ **`--beta_boot` 재판독 (09-27)**: β STO **0.4266** · MTO **0.4195** · 행렬 0.4015 · σ 0.0157 (b=12 · 하한) → 둘 다 0.8 에서 ≈ 24σ 아래 ⇒ **C2 미통과** (추정자·블록 선택 무관) ⇒ 결과 전 문구대로 **'이 프로토콜로 400 K 는 측정되지 않는다'** · ⚠ 도구 라벨 '경계·구분 불가' 는 σ > 0.005 를 글자 그대로 적용한 것 (0.005 = β 0.805 의 문턱 거리) — 우리 읽기 'σ > |β−0.8|' 는 잠정 · 외부 1저자 확인 대상 · 어느 쪽이든 미통과 · P-1 (원시 초기구조) 0.641 → 0.427 은 STO(2–50) 가 첫 50 ps 만 쓰므로 생산 길이 탓일 수 없음 (초기구조 relax 와 함께 옴) · 기록 `lpscl_smallcell_glass_md_cc_followup_2026_09_26.json` → ⏳ 외부 1저자 통지 · 본 15런 설계(400 K 처리)는 외부 1저자·카드 저자 몫 · 남은 기록: **C1 미통과** (MSD@50 STO 2.9 · MTO 2.6 Å² < 3) · 감김 없음 (≪ 48.88) · MTO 창 스캔 D_inc 0.007 → 0.004 (50 ps 뒤 평평) · 노화 **판정 불가** (STO D 전반 4.77e-7 / 후반 750–798 1.91e-7 = 비 2.50 이지만 후반 적합 R² 0.033 · 절편 10.9 Å² — 단일 원점 · P-1 과 같은 사정) · 도구 기본 모드 D 열이 `--window` 를 안 따르는 조용히 틀린 경로 기록 (고침 대기) → ✅ **회신 CD 수령 (09-27)** `li2s1a_CD_reply_…`: Q-CC-1 **MTO** (σ 하한 명시 · 보수값 = 사다리 끝 · β 부트스트랩도 b_min 50 ps) · P-2 5.4σ → **3.4σ** 정정 · 7 χ²₃ 5.42 쓰지 않음 (포함 판 주 결과 · 제외 판 판정 안 함) · 8 등분 가정은 상한 비교에 안 씀 · 550 K 겸용 = 예외 명시 또는 재실행 (카드 저자 선택 — **겸용 유지로 적음 · 사용자 확인 대기**) · 새 1 다른 네 시드 P 배위 이탈 통계 (도구 추가 537cd709c) ✅ **측정 09-27** (kgy 1·2 · gabia 3·4·5) — 끊김 5 시드 모두 · seed5 만 미회복 → 첫째 갈래 (잠정) · P30 끝까지 간 이탈은 **냉각 중 설정 931 K** 시작 · ⚠ 앞 보고 748/141 은 '이탈 P 조합' 상위 넷을 P 별 셈으로 옮긴 오류 (P30 CN3 751 · CN2 7 · CN4 244 · P50 33) → CH 에 정정 · raw `db/raw/lpscl_smallcell_glass_cc_2026_09_26/p_coord_5seeds_cd_2026_09_27.json` · 새 2 P–S–S 열적 경로 문장 (1저자 문구 앞부분이 자료와 안 맞음 → **수정안 Q-CH-3 · 잠정** · 무게 2/5 시드) · 게이트 A 메모 → 개정 초안 v2 · 결정 proposed 갱신 → ✅ **통합 편지 CH 발송** (사용자 · 09-27) `kb/reviews/li2s1a_CH_prompt_li2s_cd_reply_pilot800_2026_09_27.md` → ⏳ **외부 1저자 회신 대기** (Q-CH-1 폭 규칙 · Q-CH-2 본 런 400 K = 결과 전 기록 '465·550 만' 확인 · Q-CH-3 P–S–S 문구 수정안 · 550 K 겸용은 발송으로 카드 저자 확정) · 회신 오면 원문 보존 → 개정 v2 확정·비준 → 본 런 설계 · 파일럿 단독 초안은 흡수(미발송).
- 📚 **논문 에이전트** — Oginni et al., *Next Materials* 13 (2026) 103432 (리뷰 · 계산 설계 방법론) → litdb-curator 진행 중 (inbox `0926-1.`) → 끝나면 litdb 파일만 커밋.

### ⏭-NOW-w. 2026-09-23 새벽 — **SDCP/PTFE 세미나 정리 · [Li26MCI] 병합 · 🔴 웹앱 cascade 화면이 어제부터 닫혀 있다**

- 🟢 **li2s 소셀 유리 MD (⛔ 외부 1저자 트랙 · 사용자 'ㄲ' = 실행 승인만) — 2026-09-24 아침** · 카드 `lpscl_smallcell_glass_md_estimand_2026_09_21.json`
  · 담금질: seed1·2 kgy ✅ · seed3·4 gabia ✅ (09-24 05:04 · 1050/1050 ps) · **seed5 gabia 발사 블록 전달** (tmux `q5` · `/data/work/repo` ·
    도구 sha `d94403bc1d61fbce` = seed3·4 와 같은 코드) → ⏳ plan.json 대조 (seed3 대비 차이 = `seed` 하나여야).
  · 🔴 **발견 — `final.xyz` 는 relax 본이다** (`run_melt_quench` 가 FIRE fmax 0.05 · 고정셀 **뒤에** 쓴다 · 개정 ③ 과 plan.json 은 원래 그렇게 적었다).
    카드 해명 1 의 *"final.xyz = 원시 · 게이트 A 는 원시에서"* 가 틀렸다 → 정오 기록 `lpscl_smallcell_glass_md_gateA_erratum_2026_09_24.json`
    (카드는 안 고친다 · 지문 1e35b1e7). seed1 기준값(ρ 1.6212 · PS₄ 1.0 · 최단 2.037 = P–S)도 relax 본 · 밀도 칸은 **문턱이 없다**.
    ⇒ 게이트 A 는 **두 판 다 재고 판정은 외부 1저자에게** (Q1–Q5). 새 플래그 `melt_quench_uma.py --seed_gate` (원시·relax 두 판 · `md_init_raw.xyz`).
  · 🟢 **파일럿 2런 kgy 발사 (09-24 오전 · tmux `gp400` · `gp550`)** (seed1 · 400/550 K · 400 ps · turbo · 초기구조 **원시 잠정**
    `md_init_raw.xyz` sha `573371c2…` · `--seed 1` → 난수 401/551 · GPU 여유 ≥ 9 GB 가드 통과 · worktree `~/li2s_glass_src` @3b0338081)
    `~/work/runs/lpscl_glass_md_2026_09_24/pilot/T{400,550}` — ✅ **run_meta 무효조건 전건 통과** (PID 1760069 · 1760075 · turbo · free-S=0 Cl=12 ·
    kgy 16.2/24.6 GB 100 %). ✅ **seed5 gabia 발사** (재전달 블록 · tmux `q5` · repo eed064c59 · 도구 sha `d94403bc…` = seed3·4 같은 코드 ·
    watch `/data/work/runs/q5_watch.sh`) — ⏳ plan 줄 `120 원자 · turbo · 900 ps` 확인 대기.
    ✅ seed3·4 `--seed_gate` (단일 파일 `git show c238f3cdf:` · sha 47c7e0aa): 원시 최단 P–S **1.965 · 1.964** · relax 2.006 · 2.032 ·
    ρ 1.5933 · 1.5910 · 🟡 **seed3 다리 S 1** (P₂S₇ 형 · PS₄ 보존율은 1.0000) → **Q7**. ⇒ 네 시드 전부 원시 P–S < 2.0 (Q2 근거).
    게이트 읽는 법은 결과 전에 정오 기록 §6 (STO · P-1 D비 < 2 · P-2 MSD@50 < 48.88).
  · `--seed_gate` 실측 (kgy seed1·2): **seed1 relax 가 기준값 재현** (PS₄ 1.0000 · 2.037 P-S · ρ 1.6212) · 🔴 **원시 최단 P–S seed1 1.988 · seed2 1.943 < 2.0**
    (P–S 제외면 2.197 / 2.184) — 원시로 재면 기준 자신이 떨어진다 = Q2 실측 확인. seed2 ρ 1.5782 (−2.65 %). 원시↔relax 변위 rms 0.24–0.30 · max 0.59–0.67 Å
    (정오 기록의 '~0.1 Å' 추정 정정). 🟡 **Q6 새로**: 총상한 180 GPU-h 를 공유 GPU 에서 어떻게 세나 (cascade 선례 = 벽시계) → 시드별 wall_min 장부.
    장부: seed1 **35.1 h** (카드 이전 런) · seed2 **47.0** · seed3 **28.7** · seed4 **28.9 h** → 카드 몫 지금까지 **104.6 h** (견적 60 h) + seed5 · 파일럿 진행 중
  · 🔴 **파일럿 결과 (09-25 저녁 · kgy · 각 9.6/9.7 h)** — §6 잠정 읽기: **P-2 (550 K)** C1 ✓ · MSD@50 30.7 < 48.88 ✓ · C2 beta* **0.80 경계** (미반올림 필요) / **P-1 (400 K)** C1 ✓ · **C2 ✗ beta* 0.64** → 카드대로면 본 15런 **보류**.
    ⛔ **§6 정정**: 도구의 D 열은 STO 모드에서 `msd.json` 저장값(2–50 창)을 읽기만 한다 — 350–398 창의 D 로 못 쓴다 (두 창 D 가 1.050e-06 으로 같았다) → D₃₅₀₋₃₉₈ 는 자유절편 재적합 (정오 기록 `⛔_정정_§6_D열`). 판정·갈래는 **외부 1저자** (Q8 셋).
    ✅ 재적합 (09-25): T400 D₂₋₅₀ 1.050e-06 · D₃₅₀₋₃₉₈ **3.944e-07 → 비 2.66 > 2 ✗** · beta* 0.641 ✗ / T550 beta* **0.805** (경계 ✓) · MSD@50 30.0 ✓. `--scan`: 늦은 창 c ↑ · m ↓ · β ↓ = sub-diffusion 쪽.
    🔎 **MTO 확정 (09-25 · traj 에서 되살림 · lag ≤ 200)**: c 상수(0.6–1.0) · m 상수 · β → 1.0 · D_inc ≈ 1.05e-06 일정 = **케이지 절편형** — STO 의 sub-diffusion 신호와 어긋남 (STO 늦은 창 요동 가능). C2 미통과는 두 곡선 다 같음(0.641/0.56). P-1 은 그대로 미통과 · Q8-④ 를 이 어긋남으로 갱신.
    ⇒ **P-1 미통과 · P-2 경계 통과 → 본 15런 보류 (잠정)** — 판정·갈래는 외부 1저자 (Q1–Q9 편지 `kb/projects/li2s_glass_external_first_author_letter_2026_09_25.md`).
    ✅ **seed5 담금질 끝 (09-25 20:12 · 33.0 h · plan 차이 seed 만)** — `--seed_gate`: **두 판 모두 PS₄ 0.9167** (12 P 중 1) · P–S 제외 최단 **S–S 2.031/2.099 Å** (S–S 결합 형성 의심) · ρ 1.6181 · 변위 max 1.03 → Q9 (기록·제외 vs 재담금질).
    Q6 장부: seed2–5 + 파일럿 = **156.9 h** (견적 69 · 상한 180 의 87 %). ⏸ **추석 — 편지 발송·외부 1저자 회신은 연휴 뒤** (1저자 09-25). 우리 쪽 li2s 실행 큐는 비었다 · 회신 전 어떤 li2s 계산도 던지지 않는다.
    → 벽시계로 세면 본 15런 전에 상한 근처 ⇒ **Q6 은 본 캠페인 전 필수**. 외부 1저자 질문은 이제 **Q1–Q7** (정오 기록 §4).
- ✅ **SDCP/PTFE (C-12 v41, 1저자 = 사용자)** — 사람용 정리 `kb/results/sdcp_ptfe_c12_eads_brief_2026_09_23.md`
  (숫자의 지위 · 1.83/2.54 Å 와 DFT 힘 · PTFE −0.79 크기 검증 · Kang 2025 대비 · 대기 12잡 · 세미나 멘트·예상 질문).
  수치 정본은 `db/properties/sdcp_c12_v41_eads_ungated_2026_09_21.json` §9 (D3 독립재현 0.5/2.6 meV · 분산모델 4종
  PTFE −0.66~−0.79 · D 부호 불변). 값은 여전히 `citable: false`.
  ✅ **v42 1단계 완료 회신 (09-30 · mirae · 12/12 · STAGE1_PASS)** — 우리 쪽 재검증: 보낸 130 파일 바이트 동일 · 승계 7잡 = v41 원자료 ·
  분석기 재실행 무결성 129/0/0 · vacconv Δ_vac −0.6 meV. 게이트 밖 D (sigma→0) c1 −0.164 → c2 **−0.165 eV** (진공 +4 Å · 0.6 meV) ·
  기체 스핀 대조 ≤ 0.04 meV → 사전등록 게이트 셋 중 둘 닫힘 (셋째 = 2단계 자세·자기 분기). 분석기 rc 3 (POTCAR 사후 신원 · ENCUT 0.01 eV ·
  외부 앵커 — **2단계로 안 풀림**). 기록 `db/properties/sdcp_c12_v42_stage1_2026_09_30.json` · 원자료 `sdcp_c12_v42_stage1_raw/` (새 5잡).
  🔒 **닫음 (09-30 · 1저자 "그럼 관련해서 sdcp는 이렇게 닫아줘") — 2단계 7잡 보류.** 닫힘 기록 `db/properties/sdcp_c12_closed_2026_09_30.json`
  (확정값 · 허용 서술 한 문장 · 금지 9 · 재개 조건 셋: 리뷰의 자세·자기 상태 지적 → `run_staged.sh 2` / 인용 결정 → 2단계+POTCAR 확인+외부 기준 한 묶음 /
  ENCUT·POTCAR 지적 → v43) · 결정 `D-2026-09-30-sdcp-c12-close-hold-stage2` (active) · 인용위험 `HZ-sdcp-c12-eads-ungated-hold` (HOLD).
  수행측 요청(2단계 보류 · v42 작업 폴더 보존)은 1저자가 카톡으로 직접 보낸다 — 폴더 보존이 재개의 전제다.
  ⚠ 1저자가 9/23 내부 연구세미나 슬라이드에 −0.96(TOTEN F)/−0.79 를 쓰려 했다 — 정본은 −0.955, Preliminary 각주 권고.
- ✅ **세미나 3편 (Li₂S · Li–S ASSB · 2026-09-23 밤)** — litdb-curator 3 + **메인 PDF 재대조 통과**. digest ·
  INDEX · comparison §J-44/45/46 · DEM §I-7/8. 트랙별 판정 (값을 섞지 않는다):
  · [Zhang26PI3] CP2K AIMD 231원자 · 800 K 1점 · 40 ps · 궤적 1 · **담금질 램프 없음** → li2s 유리 트랙엔 *정반대 규율 사례*로만
    (외부 1저자 트랙 — 판단은 그쪽 몫) · W_ad BW (B) 근거 **안 됨** (자원·기저 수준 미기재 · 벌크 · A′ 판정 불변).
  · [Wang25MIEC] 계산은 LPS·MIEC 유리 4셀뿐 (Li₂S 계산 없음). 🔴 figshare 구조를 **메인이 독립 재현**: PS₄ 0/13 · 0/12 · 2/10 · 0/9
    (NMR 84–100 %) · 형식전하 +1/+4/0/+2 — P–S 문턱 2.4→3.0 Å 불변 ⇒ 갭·ICOHP·AIMD Ea 는 **비교 금지**. UMA↔DFT 시험세트 **부적합**.
  · [Liu26Sn] "Li⁺ 추출 장벽" **계산 안 됨** (Tafel 상대 Ea · 본문 10.46 vs `Fig. 3f` 25 kJ/mol) · Bader *"1.32 e⁻ S→Sn"* =
    `Fig. S6` 의 **Sn 원자 라벨** 오독 (메인 그림 확인: 옆 S +1.65 vs 벌크 +1.68) · 그래핀 흡착 −0.46 eV/분자는 **W_ad P2 기준점 아님**.
    ⭐ 살아남는 한 줄: *"양이온–S 가 센 S 자리에서 Li–S 가 약하다"* 는 **우리 comp1 per-site ICOHP 에 이미 있다**
    (Li–S(PS₄) −1.3438 vs Li–S(4d) −2.5677 eV · `per_bond_json/bonds_comp1_k444.json`) → Nd·O·B 근처로 **계산 0** 확장 가능 (제안 · 결정 아님).
  · 🔧 문장 출처: *"DFT and mesoscale … nucleation-growth"* 는 첫 docx SI 의 **숨은 인용 메타데이터** 안의 SI ref [5] 초록
    (Adv. Mater. 2023, 2206762) — 출판 PDF 엔 없다. ⚠ docx 에서 뽑은 문장은 PDF 로 다시 확인한다.
  · 🔴 **도구 결함** `tools/litdb/extract_figures.py` `_side_rect` — 2단 조판(Nature 식)에서 그림을 **캡션 단 폭으로만** 자른다
    (Wang Fig. 1–5 잘림 · Fig. 3i 갭 패널 · 5a–c 누락). 에이전트가 이 논문만 손으로 다시 잘랐고 **도구는 그대로** — `--refresh` 하면 다시 잘린다.
- ✅ **[Li26MCI] (Li·Jeon·Persson 2026 MLST, Na₃PS₄‖Na)** digest·그림 25·병합(INDEX · Ref key · §E · §H · §J-42) 완료.
  `kb/concepts/cv_vs_dqdv_and_two_windows.md` §8-4 부분 정정(kim2026·lomeli2024 누락, "분야 전체의 공백" 과장).
  🔎 확보 1순위 = **ref 19 Li et al. *J. Phys. Chem. C* 129, 16043 (2025)** (Li₇P₃S₁₁‖Li — "평탄" 의 원전).
- 🔴 **웹앱 cascade 화면이 fail-closed 다 (2026-09-22 ESW 가장자리 수정의 부작용).** `cascade_audit_manifest.json` 이
  해시를 박은 4파일(`oxidation_stability_cascade_v3_pinned.json` · `b2o3_esw.json` · `cascade_screening_funnel{,_v2}.json`)을
  어제 고쳐서 불일치 → 헤드라인 타일·감사 그림 0개. `webapp/tests/test_webapp.py` 3건 빨간불(정상 경보다).
  ⛔ **원장 해시만 다시 박지 않는다** — `rebuild_pool_inputs.py:119` 가 `window_V` 를 읽어 퍼널 게이트로 넘기므로
  **풀 입력 → `build_screening_funnel.py` → 감사 그림 → `build_cascade_audit_manifest.py`** 순서로 다시 만들어야 하고,
  **퍼널 통과 목록이 바뀔 수 있다**(ESW 트랙 = 1저자 사용자 결정). 세미나 뒤 따로 한다.
- ✅ **box331 시드 확장 끝 (2026-09-23 낮)** — 새 시드 s5·s6 12런 C1·C2·C2b·C6 전건 기록
  (`box331_seedext_c2b_c6_2026_09_23.json` · C2b 20.1–99.6/이온 · C6 12/12 rigid).
  · **lpsocl** — 600 K 새 시드 둘 다 C2 탈락(11·15 %) · C3 compatible → 개정문 R5 **규칙 A 적용**:
    레지스트리 Ea **0.1804 → 0.1809 [0.1790, 0.1829]** · 허용문 0.180 → **0.181 ± 0.002** · 평가 A-09-11 → A-09-23(15런) 대체.
  · **modelc** — 5시드 C3(09-18, A: compatible)의 C2b·C6 빈칸이 닫혔다. ⏳ **HOLD 해제·canonical 승격은 1저자 비준 대기**(사전등록 §3 A).
  · 러너 `--label modelc` 하드코딩 → `$SYS` (lpsocl s5·s6 run_meta label 이 'modelc' — 원본 보존, 원장에 정정 기록).
- ⏭ **b2o3 MD — 전도도는 닫힌 채로, 질문을 바꿔 두 가지** (1저자 2026-09-23 "우선 해보자"):
  · ✅ **09-25 s6 옮김 완료** (kgy 3/3 → gabia `s6.incoming` → 막는 파일(246 B) 치우고 mv · json 8개 sha 찍힘 — kgy 쪽 대조 대기) · gabia 는 지금 **s4**.
  · ✅ **개정 2 (1저자 09-25 '바로 돌리자') — s5 도 kgy** → `b2o3_framework_event_rate_amendment_2_2026_09_25.json` + `D-2026-09-25-b2o3-eventrate-machine-amend-2`
    (gabia OUTROOT 에 `s5` **파일**을 먼저 놓아 s4 뒤 멈춤 · kgy tmux `b2o3_s5` · worktree `~/b2o3_s6_src` · 끝나면 s6 과 같은 옮김). ⏳ 막는 파일 · 발사 블록 전달.
  · ✅ **kgy 분할 = s6 만 (1저자 09-24 선택)** → 개정문 `db/properties/b2o3_framework_event_rate_amendment_2026_09_24.json`
    (카드 원문·원결정 불변 · 카드 지문 e40a5ee5 를 가리킨다) + 결정 `D-2026-09-24-b2o3-eventrate-machine-amend`.
    s6 정본 = kgy 런 · 세 온도 끝나 `ensemble_results.json` 이 생기면 통째로 gabia `/root/work/runs/b2o3_221_eventrate_400ps/s6/` 로.
    ⏰ **옮김 마감 ≈ 09-27 18:00** (gabia 가 s6 에 닿는 시각) — 넘기면 gabia 의 s6 을 결과 열람 없이 PID 로 멈춘다.
  ① ✅ **완료** — `b2o3_c6_census_512_2026_09_23.json`: 4/4 **framework_mobile**, 런당 사건 30–56 (200 ps) vs modelc·lpsocl 30런 0.
    PS₄ 는 안 깨지고(P결합 음이온 이탈 0) P 중심이 통째로 옮기며(3.7–6.5 Å) 자유 S·Cl 이 흐른다(최대 10.6·16.0 Å). 진단. ⚠ census 는 P 중심 규칙이라
    **B 를 안 세고** BS₃ 의 S 는 '자유 S'(2.0 Å)로 분류된다 — 결과와 같이 적는다.
  ② ✅ **카드 비준·발사 준비 (2026-09-23)** — `b2o3_framework_event_rate_prereg_2026_09_23.json` · 결정 `D-2026-09-23-b2o3-framework-event-rate`
    (active·ratified). 512원자 · 600/650/700 K · 400 ps · 시드 2–6 · **turbo** · **gabia**(탄성은 이 뒤로). 보고량 = 원소군별 사건 수·움직인 원자 수·첫 사건 시각.
    러너 `run_box331_seed_extension.sh SYS=b2o3`(가드 0 음성 2건 통과). ⏳ 발사 후 run_meta 무효조건 즉시 확인 → 끝나면 census 15런.
    ⛔ **발사 취소 (1저자 2026-09-23 "gpu여야 된다니까 취소취소")** — gabia 블록 실행 보류. 카드·결정은 봉인된 채 그대로(기계를 바꾸면 개정문+재비준).
    ✅ **재발사 2026-09-23 13:29 (1저자 "다시 gpu로 수정해서 돌리자")** — 취소 원인은 CPU 가 아니었다: 내 블록의 안전장치가 repo 셸
    스크립트(탄성 러너) 실행 중이라 pull 을 건너뛰었고 옛 러너가 b2o3 를 몰랐다. ⇒ **새 worktree** `/root/work/repo_b2o3_evt` @aac448854 에서
    발사 · tmux `b2o3_evt` · 드라이버 PID 3322562 · GPU 5.6 GB(컴파일 중) · 로그 `/root/logs/b2o3_221_eventrate.log`.
    run_meta ✓ 512 · [2,2,1] · [600,650,700] · 400 ps · save_traj · turbo · label b2o3 · **save_fs 100**(명령줄 확인 — run_meta 필드가 아니다) ⇒ **무효 조건 전건 통과**.
  · 🔴 **탄성 러너를 멈췄다 (PID 3014241, 대기 45 h)** — b2o3 UMA 와 GPU pw.x 동시 금지(1저자 선택 '탄성 뒤로'). ⚠ **발견: 그 러너는 SYS 가 없어
    기본값 `comp2` 로 대기 중이었다** (cwd /data/work/runs/elastic_comp2 · MINFREE 6000 · 로그 이름만 el_modelc2x.log). 9/10 원래 계획은
    `SYS=modelc_2x → b2o3` — 그대로 뒀어도 modelc_2x 영률은 시작되지 않았다(조용히 틀린 경로). 상태 저장 `/root/logs/elastic_runner_saved_0923.txt`.
    ⏭ b2o3 끝나면(≈5–6일) **`SYS=modelc_2x`** 를 명시해 재개한다 (수렴한 strain 은 러너가 건너뛴다).
- ✅ **Nd ICOHP 판정 = C1 (PP 가 원인)** — Nd79 가장 가까운 S 5개 **−3.779 eV** (6월 −0.481 · 문턱 −2.0) · 대조군 P–S −5.669/Li–S −1.658 은 6월과 같다 · spilling 1.19 %.
  기록 `db/properties/nd_icohp_frozen4f_result_2026_09_23.json` · 6월 Nd–S **영구 비인용**(`nd_icohp.json` 표시 · `HZ-nd-icohp-june-nds-pp`).
  ⏭ 원자료(ICOHPLIST · ICOBILIST · lobsterout) 회수 → `db/raw/nd_lobster_frozen4f_2026_09_23/`.
  ✅ **k-탐침 끝 (09-24 10:31 KST 확인 · SCF 15 iteration · JOB DONE)** — **ΔE(k331−k221) = −0.028316 Ry = −3.210 meV/atom > 문턱 1** ⇒
    `D-2026-09-18-nd-icohp-kmesh` **재개 조건 2 발화 · dense-k LOBSTER 재개** (규칙이라 선택 아님). C1 은 유지 + 한계 1줄 (여유 1.78 eV 는 뒤집힐 크기 아님 — 예상).
    ⏳ **1저자 결정 대기**: k 값 (권고 k 3 3 1 — 탐침 outdir 이 그 SCF 전하밀도라 SCF 생략 · ⛔ 지우지 말 것) · 기계 (GPU 규칙 09-23) · nbnd ≥ 546 (920 과다).
    기록 `nd_icohp_frozen4f_result_2026_09_23.json` `enforcement_④_k_탐침_2026_09_24` · `!` 원문 **E_k331 −6399.21429237 Ry** (차 −0.02831583 Ry).
    ✅ **닫음 (1저자 · 선택지 b · '그 이상은 지금 nd 건은 과투자')** → `D-2026-09-24-nd-icohp-close` · 기록 `nd_icohp_pp_swap_closed_2026_09_24.json`.
    남긴 것 한 줄: *PP 를 frozen-4f PAW 로 바꾸자 Nd–S −0.48 → −3.78 eV (약 8 배) · 대조군 P–S·Li–S 1 % 안 그대로 ⇒ 6월 약한 Nd–S 는 PP 탓*.
    dense-k 는 **안 돌린다** (k 3 3 1 결정은 같은 날 superseded) · k 2 2 1 미수렴은 한계로 · 재개 = Nd–S 를 정량으로 써야 할 때만.
    탐침 outdir `tmp_kprobe` 4.4 GB 는 재개하면 SCF 를 아낀다 — 디스크 필요하면 지워도 됨.
  (옛 기록) 🟢 **k-탐침 도는 중 (enforcement ④ · 1저자 "이것도 진행하고" · k 3 3 1)** — gabia CPU `/data/work/runs/nd_ppswap_2026_09_16/kprobe_k331`
  · 16:42 KST 발사 · 8랭크 npool 2 · k 5개 · 총 RAM 34.2 GB (원 SCF 32.5) · pw.x PID 3364447–3364453·3364457 · 원본과 다른 줄 3줄(prefix·outdir·K_POINTS).
  · watch `kprobe_k331/kprobe_watch.sh` (PID 고정 · CPU 는 직전 표본 대비). 판정: 원 SCF **−6399.18597654 Ry** 대비 |ΔE| ≤ **0.0088 Ry (1 meV/atom · nat 120)**
    → 넘으면 C1 판정의 한계에 *"k 2 2 1 → 조밀 k LOBSTER 필요"* 를 단다. 원 SCF 10 h 33 m.
  · 09-24 00:08 — 8/8 랭크 · CPU 800 % · 경과 07:26 · SCF iteration 8 · 오차 0.0118 → 0.00112 → 0.000298 Ry.
    ⚠ `kprobe.err` 끝에 `btl_tcp … recv(24) failed: Connection reset by peer (104)` (rank 1) — MPI 가 멈춰도 CPU 는 100 % 라
    **CPU 로는 못 가른다**. 판별 = err 이후에도 out 이 자라는가 (붙여넣기 블록 전달 · 결과 전 판정: 한 반복 ≈55 분 넘게 out 정지면 멈춤 의심 → 1저자 결정).
    ✅ **판별 00:23 — 무해**: err 23:21:40 (그 1줄뿐) · out 00:03:39 (**err 뒤**) · 누적 cpu 18635 → 22174 → 26478 s = 반복당 59–72 분 ·
    iteration 8 (≈22:52 시작)이 오류를 지나 00:03 에 끝났다 · mpirun 3364444 `btl 지정 없음`. 08-31 좀비(9/10 랭크 CPU 0)와 다르다.
    ⏭ watch CPU 가 800 → ≈100 % 로 떨어지면 그게 좀비 신호 → PID 로 끊고 `--mca btl self,vader` 재시작(1저자 결정). 다음 반복 끝 ≈01:05–01:15.
- ⏭ **kgy Li₂S P1 탐침 (li2s 셀수렴 카드 §3 · 공유 GPU 라 벽시계는 상한)** — worktree `~/lldvar_p1` @c8f0f2db ·
  GBRV 해시 kgy = gabia (Li `02cc4b38…` · S `84ad7318…`) · kgy `~/work/pseudo` 의 Li·S 는 GBRV 뿐(PAW 없음 → 전용 폴더 불요).
  ⛔ kgy 에 Li₂S 이완본이 없어 빌더가 멈췄다 → gabia `sei_dft/li2s*/01_vcrelax.out` (sha `0bcb294b19b23c24`, v2 NEB 가 쓴 것)을 rsync 로 옮겼다
  (`~/work/runs/sei_dft/li2s_mp-1153/`). ✅ 입력 생성 `~/work/runs/li2s_p1_probe_2026_09_23/li2s/scf_probe/scf_probe.in` —
  4×4×4 · **191원자** · λ₁ 16.14 Å · 전자 766 · q −1 · k 2×2×2 · 60/480 · maxstep 3 · GBRV Li/S.
  ⛔ **P1 불통과 (17:38)** — 러너 `calc=probe`: QE 추정 **45.15 GB/랭크** · 15 s 만에 합계 23 964 MiB → KILL 23 000 가드가 우리 PID 만 멈춤
  (VRAM 하한 21.1 GB · 벽시계 못 잼). UMA MD 1392411(cascade eprime_P2_Al2S3_B) **생존**(2902 MiB · 92 %). 카드 §3b 기록.
  ⚠ 러너 버그 1건 발견·수정 `c6d120d01`: kgy nvidia-smi 는 프로세스 목록 대신 *"Process-level GPU information is restricted."* 문장을 준다 → PID 로 읽던 것.
  ✅ 1저자 결정 **"영률 끝내고 li2S 끝내자 나중에"** → gabia 탄성(modelc_2x) 뒤 단독 재프로브(ppcg/paro) → 통과 시 NEB. kgy 는 이 입력에 불가.
- 🔴 **cascade 산물 갭 원장이 비바닥 다형 (2026-09-23 발견 · cascade 트랙 = 사용자 1저자)** — `db/properties/cascade_product_gaps.json`(08-19 생성)의 산물 **352종 중 241종이 E_hull > 0 항목**
  (Li₂S mp-1125 Pnma · LiCl · LiF · Li₃PS₄ · AlCl₃ 0.0 eV/E_hull 0.91 · NiO 0.0 eV/E_hull 1.31 …). 생성 도구 `sei_product_gaps.py` 의 `or 9e9` 버그는 09-13 에 고쳤는데 **이 파일은 재생성 안 됨**.
  위에 선 문장: *"693 반응 중 481개(69 %) 금속 산물"* (`kb/results/interface_axes_90_2026_08_19.md` — 머리에 ⛔ 달았다). 인용위험 **HOLD** `HZ-cascade-product-gaps-nonground-polymorph`.
  ⏭ gabia: `bash tools/oxidation/run_cascade_extras.sh` (MP API · uma env) 로 재생성 → 693 반응 병목·금속 비율·주범 재계산 → `cascade_product_bvse.json` 도 새 mp-id 로. 결과 보고 전 역할 분류가 바뀌는지 먼저 본다.
- ✅ **결정 3건 비준** (`97edeb233` · 형식 복원 뒤 172줄 추가만): W_ad SE 대칭 두 장 · D3 2체 + ATM 따로 · QE D3 3체 표기. `vgcf_hbn_*.json` 표기 정정 · QE 생성기 4곳 `dftd3_threebody = .true.` 명시(결과 불변).
  ⏭ SDCP 옛 QE 기록(phaseB · wave1.5 — 닫힌 캠페인)의 같은 표기 정정은 **아직** (우선순위 낮음).
  ⚠ 내 실수: `decisions.json` 을 indent 2 로 다시 써서 7146줄 diff 를 냈다 → 원래 형식(indent 1)으로 복원. JSON 원장을 고칠 때는 **원래 형식을 먼저 재현**하고 쓴다.
- 🟢 (끝남 — 위 판정) **gabia Nd frozen-4f LOBSTER** (`/data/work/runs/nd_ppswap_2026_09_16/lobster_frozen4f`) — nscf **JOB DONE 14:33** (2 d 0 h 36 m · k 4 · nbnd 920 · wfc 09-23 확인) →
  LOBSTER 5.1.1 **PID 3337949** (14:44 KST 발사 · OMP 8 · 래퍼가 끝나면 `lobster_scf.in` 을 `.orig` 로 되돌린다).
  · 판정량은 **결과 전에** 카드에 고정: Nd79 의 가장 가까운 S 5개 평균 (C1 < −2.0 / C2 > −1.0 eV) — `nd_icohp_pp_swap_card_2026_09_16.json` §2b.
  · 실측(결과 전 기록 §2c): 실제 기저 **546 함수**(P/S/Cl 3d 미사용) → 밴드 547+ 무시 · 사면체법 불가로 Gaussian smearing. **nbnd 920 은 과다** — 다음 LOBSTER 는 실제 기저 수로 잡는다.
  · ⏭ `rc=` 가 찍히면 완료 블록(원복 확인 · spilling · 원소쌍 평균 · Nd 원자별 이웃) → C1/C2/C3 판정 → enforcement ③ 한계 기록 → ④ k-탐침(SCF 10.5 h 급이라 k 값·실행 여부 1저자).
  · ⚠ q_watch 의 *"LOBSTER CPU 0 % ← 700 미만이면 seed4 중단"* 은 **끝난 nscf(pw.x)** 를 보는 문턱이다 — LOBSTER 프로그램과 무관하니 seed4 를 죽이지 않는다.
- ⏭ **새 캠페인: LPSCl | Ag–C | VGCF 점착일 (DEM 쪽 요청 · 트랙 = 우리 DFT → 1저자 = 사용자)** — **계산 0, 리뷰 대기.**
  계획·카드 **v3** `kb/projects/wad_lpscl_agc_vgcf_plan_2026_09_23.md` (**§0′ 이 유효판**) · Codex **BV 회신 수령 = NO-GO** (`kb/reviews/codex_BV_reply_wad_lpscl_ag_c_vgcf_2026_09_23.md`).
  1저자 지시: **두 리뷰 받기 전에 파이프라인을 걸지 않는다** → 두 리뷰 다 왔고 둘 다 NO-GO. 본 계산은 Codex 재개 조건 5묶음 뒤.
  · 🔴 Codex 새 P0 두 건 — **우리 재계산으로 재현**: ① 러너 `build_ncm_1L` 은 LiNiO₂ 가 아니다 (R-centering 누락 → Ni–O 최단 3.667 Å · 2.5 Å 안 O 0개;
    정상은 1.973 Å · 6) — v6 stage 11 이 이 빌더를 썼다. 러너 docstring ⛔ · `adhesion.json` 발견 블록 ② SE 단순 z 절단은 PS₄ 8/48 을 끊는다 —
    PS₄ 보존 창 z = 1.26–3.78 · 6.28–8.80 Å 가 있으나 비대칭(Li 면 vs S 면) 슬랩이 된다.
  · ⏭ **다음**: 구조 빌더·검증기(재개 조건 1) · 1저자 결정 4건(계획 §0′: SE 종결 · LiNiO₂ 종결·두께 · 상태 정책/U · DEM 접촉법칙 문의) — Codex 잘린 두 칸은 받음(≤ 0.10 J/m² 표본별 · registry ≥ 4).
  · ✅ **SE 대칭 슬랩 빌더·검증기 (재개 조건 1 의 SE 절반)** `tools/wad/se_sym_slab.py` — selftest 45 (음성 포함 · 돌연변이 11종 전부 빨간불 확인).
    구조 `db/structures/wad_se_slabs_2026_09_23/` (.vasp + .xyz + manifest): **s_outer Li₇₆P₁₂S₆₂Cl₁₂ 162원자 · li_outer Li₆₈P₁₂S₅₈Cl₁₂ 150원자**
    (= Pustorino 6층 조성) · PS₄ 12/12 부모 S 일치 · 전하 0 · 양면 동일 = **x 축 C2 (편차 9e-5 Å)**.
    ⚠ 발견: comp1_V0_k444 는 **−4 축이 없다** (Li 정렬이 입방 대칭을 깬다 — 벌크에서 z 를 뒤집는 연산은 C2x 하나). 계획 §0′ 의 *"−4 회전반전이 z → −z"* 는 이 구조에 안 맞는다.
  · ✅ **SE|SE 대조 입력 5잡** `db/inputs/wad_sese_control_2026_09_23/` (벌크 SCF · 두 슬랩 SCF = 무이완 W_sep PBE/PBE+D3 2체 · 두 슬랩 PBE 이완 = Pustorino 대조)
    — comp1 정본 설정(GBRV Li/S/Cl + P rrkjus · 52/520 · 슬랩 k 4 4 1 · 벌크 k 4 4 4). 식은 결과 전에 코드로 고정: `se_sym_slab.py --collect <RUN>`
    (W = [E_s + E_li − n·E_bulk]/2A, n = P 합/4, μ 상쇄). ✅ **경보 운영값 봉인 (결과 전 · 1저자 "너가 권장하는대로")** `D-2026-09-23-wad-sese-alarm-band`
    → **v2 로 대체 (2026-09-23 밤 · "ㄱㄱ")** `D-2026-09-23-wad-sese-alarm-band-v2` — 구간 그대로, 결정문 벽개식 계수만 일반형 (6층 6 · 4층 4)
    — 이완 PBE W_cleave 0.3–0.7 J/m² 밖 = 원인 미분류 경보 · > 1 = PS₄ 절단·wrap 먼저 점검 · 무이완 < 이완 = 경보. **합격선 아님**. `--collect` 가 출력.
  · ⏸ **gabia 러너 — 잡 0 확인 (1저자 붙여넣기 2026-09-23 밤: 로그가 17:23:58 시작 대기 줄에서 끝남 · 실행 폴더에 runner.log 뿐)** · ✅ **러너 정지 확인 (2026-09-24 00:08 · PID 3374935 · tmux `wad_sese` 닫음 · 남은 bash 없음)** · tmux `wad_sese` · worktree `/data/work/repo_wad` @265faeff · 로그 `/data/work/runs/wad_sese_2026_09_23/runner.log`
    · `WAIT_PIDS` 3207227·3210946 (li2s 담금질 seed 3·4) · `ONLY_PIDS` 3322562 (b2o3) · 시작 때 GPU 15.3 GB · 호스트 27 GB.
    ⛔ 도는 동안 `/data/work/repo_wad` 를 갱신하지 않는다. 집계는 다른 clone 에서 `se_sym_slab.py --collect`.
  · ⛔ **gabia GPU 예외 — 실행 전 철회 · 미사용 종료 (2026-09-23 밤 · 1저자 "ㄱㄱ" · BW Q8 네 가지 기록 · 비준 revoked)**. 러너에 ⑧ 게이트: `ALLOW_UMA_COEXIST=1` 이어도 원장 active 결정 ID 가 아니면 시작 안 함.
    (옛 기록) **gabia GPU 예외 (1저자 "이거 하돼")** `D-2026-09-23-gabia-gpu-exception-sese` — 러너 `tools/wad/run_sese_gpu.sh`: li2s 시드 종료 대기(PID·cmdline) ·
    합계 VRAM < 40 GB 시작 · > 44 GB 즉시 중단(우리 PID 만) · 호스트 여유 ≥ 16 GB 시작 · < 4 GB 중단 · `ALLOW_UMA_COEXIST=1` 필수. CLAUDE.md gabia 절에 한 줄.
    ~~⏭ gabia: worktree → DRY_RUN → tmux 발사~~ (발사는 했고 잡은 0 개 — 예외 철회로 끝)
  · 📨 **DEM 회신 수령 (2026-09-23 저녁)** — 정정 넷 전부 수용 · w = W · 헤드라인 = 고정기하 W_sep (+ DFT@UMA 값도 → G_c 띠) · 종결 두 면 그대로 ·
    🆕 **P2 LPSCl|graphite(0001) 을 P1 우선순위로** 요청(Ag 5.7 vol% · 16배 규칙) · 같은 SE 슬랩 요구 · 848원자 5점 비용 요청.
    원문·읽기·**회신 2 초안** `kb/projects/wad_dem_reply_draft_2026_09_23.md`. ✅ **P2 수용 (1저자 "ㅇㅇ 그러자")** → `D-2026-09-23-wad-p2-lpscl-graphite-scope`.
    격자 정합 후보(메인 재계산): **P2 = SE 1×3 + 흑연 직사각 4×7 (+2.19/+1.14 %) ≈ 820원자** · **P1 = SE 1×2 + Ag(111) 2×7 (a 4.086: +0.46/−0.57 %) ≈ 436원자**.
    ⏳ 회신 2 발송(사용자 · **정정본** — Ag 셀 표기·층수 가정·820원자는 GPU 불가 → KISTI) · 결정 7 격자 정합 규칙(어느 쪽을 변형) 봉인.
    ⛔ **SE|SE 슬랩은 gabia GPU 에 안 들어간다 (CPU 1랭크 추정 · 2026-09-23 밤)**: 벌크 6.7 GB · **S 바깥 슬랩 55.8 GB · Li 바깥 50.2 GB** (k 9) > A6000 48 GB.
    그대로 두면 슬랩 pw.x 가 수 초에 수십 GB 를 잡아 2 s 가드보다 빨리 b2o3 UMA 를 칠 수 있다 → gabia 러너(tmux wad_sese) 정지 블록 전달.
    → ~~KISTI A100 4장 평면파 분산으로 이전 제안~~ ⛔ **철회 (rejected)** — **KISTI 는 2026-09-15 에 접근 종료**. CLAUDE.md 계산 자원 절이 09-08 판이라 KISTI 가 살아 있었다 → 고침.
    ⏭ **SE|SE = 4층(110/98원자) · 진공 15 Å · k 3×3×1 로 축소** (추정 6층의 0.40–0.48 · Pustorino 3층↔6층 차 0.02 J/m²) → CPU 추정 확인 → gabia GPU.
    ⏭ **P1·P2 전체 계면 평면파 DFT 는 우리 기계로 불가** → (A) 작은 모델 DFT 로 UMA+D3 검증(li2s 선례 · MLIP 금지 규칙 예외 필요) vs (B) CP2K 가우스 기저 — **1저자 결정** (계획 §0′ *KISTI 없이*).
    (스크립트 `tools/wad/sbatch_sese_kisti.sh` 는 기록으로 남김 — 쓰지 않는다)
  · 📨 **Codex BW 회신 수령 (2026-09-23 밤)** `kb/reviews/codex_BW_reply_wad_validation_without_cluster_2026_09_23.md` — (A) 를 *검증된 전체 계면 절대 W* 로 넘기는 것 **NO-GO** ·
    제한 파일럿 **조건부 GO** · CP2K 필수 아님 · 권고 경로 **A′** (작은 주기 모델 DFT 값 ↔ 전체 계면 UMA+D3 예측 분리 · 큰 계면 값은 DEM 민감도 시나리오로만).
    V3·V4 조각형은 **진단용**(eV/조각 · J/m² 문턱 이전 불허) · SE|SE 4층 식 계수 **4** · 분리 참조는 두 끝점 같은 셀 · 대표 registry E(d) 대조 · 보고량 이름 *"SE 에 정합되도록 변형된 박막의 고정기하 분리일"*.
    반영: 계획 §0′ *BW 회신 반영* · DEM 발송판 **회신 2‴** (2·2′ 폐기). ✅ **1저자 "ㄱㄱ" (2026-09-23 밤)** → `D-2026-09-23-wad-a-prime-scope` (active) ·
    `D-2026-09-23-wad-sese-alarm-band-v2` (active · v1 superseded) · gabia 예외 retracted · 회신 2‴ 발송 승인 (근거 줄 ID 만 v2·A′ 로) — ⏳ **발송 확인 대기**.
    ⏭ **A′ 파일럿 사전등록** (작은 주기 모델 5점 · 운영 기준 ≤0.10/|MSE|≤0.05/수치≤0.02 J/m² · 분리 참조 같은 셀) → **4층 SE|SE 입력 + CPU 추정** (새 잡 = 자원 적합성 별도 확인).
    ✅ **4층 SE|SE 입력 생성 (09-24 새벽)** `db/inputs/wad_sese_control_4L_2026_09_24/` · 구조 `db/structures/wad_se_slabs_4L_2026_09_24/` —
    S 바깥 Li₅₂Cl₈P₈S₄₂ **110** · Li 바깥 Li₄₄Cl₈P₈S₃₈ **98** (합 = 벌크 셀 4개 → 계수 4) · 진공 15 Å · 슬랩 k 3 3 1 · **벌크 k 3 3 3 (면내 밀도 맞춤)** ·
    검증 7/7 · C2 9e-5 Å. jobs.json 에 경보 v2 · A′ 결정과 **PP 내용 해시** — 러너 ⑨ 게이트가 실행 기계 파일과 대조(불일치면 시작 안 함).
    ⏭ **실행 기계 = V100 (1저자 "v100은 비었어" · rsync)** — gabia 는 b2o3 UMA 가 GPU 를 쓰고 있고 공존 예외는 닫혔다.
    ⚠ V100 의 옛 계산(static_ab)은 PP 를 **밑줄 이름**으로 썼다 — 우리 입력은 점 이름. 내용 해시로 확인 후 점 이름 링크.
    🔧 **V100 컨테이너가 다시 만들어져 QE-GPU·NVHPC·pseudo 가 없었다 (09-24)** → kgy 에서 NVHPC 13 GB·QE 소스·pseudo rsync ·
    makelocalrc · configure ✓ (`-D__CUDA` · GPU_ARCH=70). ⏭ build → **빌드 검증** (static_ab/a 09-13 값 −1022.94654233 Ry · |ΔE| ≤ 1e-5)
    → DRY_RUN (⑨ PP 해시 ×4) → tmux `wad4l` 실행 + 30 분 $STORE 백업. 레시피 `kb/platforms/v100_uma_setup_2026_09_14.md` 함정 ⑨.
    ⚠ 1차 빌드 실패 (09-24): 내가 rsync 에서 cc86 산출물을 거른 탓에 devXlib 이 반쪽(`install/libcuda_devxlib` 표시만) →
    `device_fbuff_m.mod` 없음. 처방 = `make clean` (upstream 이 표시·FoX·MBD 까지 지운다) 뒤 재빌드.
    ✅ **재빌드 성공 (09-24 01:29)** — pw.x sha256 `912d8c8fdbfb3a8a` · hpcx-2.20 · CUDA 12.6 · libnvomp 만 · STORE 백업.
    ✅ **빌드 검증 통과** — static_ab/a −1022.94654233 Ry = 09-13 값 (|ΔE| < 1e-8 · 봉인 1e-5) · 6m14s.
    🟢 **V100 tmux `wad4l` 실행 중 (09-24 01:44~)** · DRY_RUN ✓ (PP ⑨ ×4 기준과 같음). 잡별 (wall · 피크 VRAM 합계):
    벌크 SCF 104 s · 10,350 MiB · **S 바깥 SCF 693 s · 32,038 MiB (한도 32,768 — 여유 730 MiB, 힘 계산 포함 통과)** · Li 바깥 SCF 556 s · 29,724 MiB ·
    S 바깥 PBE 이완 02:07 시작 → Li 바깥 이완. 이완 도중 OOM 이면 diagonalization 만 ppcg 로 (물리 설정 불변).
    ⚠ 09-24 10:31 watch: runner.log 마지막 줄이 **03 S 바깥 이완 시작(02:07)** 이고 완료표에 03 이 없다 · GPU 30,834 MiB 점유 · 순간 0 % ·
    pw.out 1,625 줄 매치 ⇒ **끝난 것으로 안 읽는다** (사용자 '끝남' 보고 → 이온 스텝 수 · Total force · JOB DONE · GPU 표본 확인 블록 전달).
    ✅ 10:44 확인: **돌고 있다** — 이온 스텝 82 · Total force 0.019–0.024 Ry/Bohr · pw.out 13 초 전 수정 · GPU 86–98 % · 10.7 GB (nstep 200 · forc 1e-3).
    ✅ **23:13 S 바깥 이완 끝** (rc 0 · 완료 판정 통과 · 21.1 h · 피크 **32,378 / 32,768 MiB = 98.8 %** — 여유 390 MiB) → **Li 바깥 이완 23:13 시작**
    (30.3 GB · 89 % · 끝 ≈ 09-25 저녁 추정). 판정은 두 이완 뒤 `--collect`. ⏭ BFGS 스텝·마지막 힘·$STORE 백업 확인 블록 전달.
    ⏭ 다 끝나면 `test_adhesion.py::test_missing_vram_is_dash_not_zero` 를 합성 원장 주입으로 (지금 전제 = 빈 VRAM 잡이 원장에 있다).
    ✅ S 바깥 수렴 내역: **199 bfgs 스텝 / nstep 200** (한 스텝 남기고) · Total force 0.0018 · 원자료 E(이완 · PBE) −2152.35487740 Ry (W 아님 · 원장·화면 미게재) ·
    $STORE 백업 `/home/ubuntu/runyourai/1/runs/wad_sese_4L_2026_09_24` (pw.out 23:13:16 — 원본과 **cmp 같음 ✅**).
    ⭐ **결과 전 선언**: Li 바깥이 nstep 200 에서 미수렴이면 마지막 좌표로 이어서 이완 1회 (verified-carry · 설정 불변) → 그래도 미수렴이면 멈추고 보고.
    집계 명령은 **`--qe_in db/inputs/wad_sese_control_4L_2026_09_24`** 필수 (collect 기본 입력은 6층 · 러너 끝 안내문도 고침 — V100 인스턴스는 옛 문구).
    ✅ **09-25 08:12 Li 바깥 이완 끝** (rc 0 · 완료 판정 통과 · 9.0 h · 피크 30,274 MiB) ⇒ **5잡 전부 끝** → ⏳ collect 블록 전달 (경보 v2 판정).
    ⚠ **집계 (09-25 · V100) — 경보 v2 발화**: 이완 PBE W_cleave **0.277** J/m² 가 운영 구간 0.3–0.7 **아래** (원인 미분류 · 합격선 아님) ·
    무이완 PBE 1.103 · PBE+D3 2체 1.518 · 무이완 ≥ 이완 정상 · Li 바깥 105 BFGS · −TS 0 · missing 없음. 문헌 Pustorino 0.47 (= γ_rich + γ_def · **같은 정의** 검산) 보다 0.19 낮다.
    이완이 W 를 75 % 낮췄다 (슬랩 속까지 움직였는지 미상). 결과 기록 `db/properties/wad_sese_4L_result_2026_09_25.json` (인용 불가 · 원인 후보 5 · 점검 제안 2 — 1저자 결정).
    ✅ **1저자: A·B 둘 다 → A 본 뒤 Codex 리뷰.** A = `se_sym_slab.py --relax_check` (새 플래그 · 문턱은 결과 기록과 같은 값 · selftest 58/58) —
    V100 에서 최종 좌표를 찍어 받아 여기서 돌린다. B = 벌크 이완 입력 `db/inputs/wad_sese_bulkrelax_4L_2026_09_25/` (V100 tmux `bulkrelax`) — 첫 SCF 가 −1022.94625093 Ry 와 같아야 한다.
    ✅ **A 결과 (09-25)**: 두 슬랩 다 **PS₄ 온전 · 짝 바뀜 0 · 진공 이탈 0** · Li 가 자리 하나 거리(1.6–2.8 Å) 이동 ·
    **속층 이완 신호** S 바깥 1.241 Å (Li) · Li 바깥 0.302 Å (겨우) — 원인은 안 가른다 (②·①·Li 재배치 열림). 원자료 `db/raw/wad_sese_4L_2026_09_25/`.
    ✅ **B 결과**: 내장 대조 ✅ · **0 BFGS 스텝** (이미 원자 극소) → ΔW 0 < 0.05 ⇒ 후보 ②(원자판) 해당 없음. 🔴 그런데 **벌크 응력 yz 10.8 kbar**
    (xx +13 · yy/zz −6.5 · P ≈ 0) — 셀 모양이 평형 아님. **사후 관찰**: 두 슬랩 뼈대가 z 에 비례해 y 로 밀림 (P dΔy/dz 0.028 · 0.061) = 균일 y–z 전단
    3–6 % ⇒ 가설 **②′ 기준 벌크의 셀 모양** (슬랩이 갇힌 전단을 풀었다). ⏭ **B′** epitaxial_ab vc-relax (입력 `…/05_bulk_vcrelax_epi_pbe` · 실행 전 문턱
    ΔW′ > 0.05) — ✅ **1저자 'b′ 하고 통합해서'** (V100 tmux `bulkvc`) → 결과를 **Codex BX** §4 에 붙여 한 번에 발송.
    ✅ **B′ 결과**: c 가 y 로 3.42° 기울고 z −1.7 % · E_05 −1022.96421634 Ry · **ΔW′ 0.0775 > 0.05** ⇒ **②′ 기준 벌크 셀 모양이 약 0.08 J/m² 설명**.
    사후 보정 **W′ 0.354** (경보 판정 대체 아님 · Pustorino 0.47 대비 −0.12). Li 바깥 슬랩 전단 0.061 ≈ 벌크 0.060 · S 바깥은 절반.
    ⚠ **범위 밖 발견**: comp1 V0 셀이 이 설정에서 전단 10.8 kbar 를 품는다 — 다른 계산 영향은 1저자. **Codex BX 발송 가능** (§4 통합 · Q3′·Q3″ 추가).
    ✅ **Codex BX 회신 수령 (09-25)** `kb/reviews/codex_BX_reply_wad_sese_4L_alarm_2026_09_25.md` — 원인 진단 **조건부 GO** · '방법 검증 완료'·DEM 승격 **NO-GO**.
    Codex 독립 재계산 1.103035 / 0.276958 / 0.354426 (+0.077469) 일치 (⚠ 전체 pw.out 없어 원출력은 미검증).
    🔴 **P0 (재현됨)**: 완료 판정기가 QE 실패 문구 `bfgs failed … convergence not achieved` + 최종 좌표 + JOB DONE 을 **완료로 통과** → ✅ 러너 `_done` · 집계 `parse_pw` 둘 다
    **마지막 실행만 · `bfgs converged` 명시 요구 · 실패 문구 거부** 로 수정 (selftest 62/62 · 54/0 · 음성 5 · 돌연변이 빨간불). ⏳ **이번 두 슬랩 원출력 확인 블록 전달** (Program PWSCF 1개 · bfgs 줄 · NOT achieved 0).
    ✅ **P1 문구 정정 7건** (결과 기록 `⛔_정정_회신BX_2026_09_25`): 4층 값 = '선택한 참조에 대한 슬랩 쌍 초과에너지' · **'Pustorino ±0.16 보고' 철회 (우리 산술)** · '이미 원자 극소' → '힘 기준 만족' ·
    **+0.0775 = 참조 변경 효과 (순수 전단 아님 · 문턱 0.05 는 크기 분류)** · Pulay 등방성 보장 아님 · 절반 전단 ≠ 미수렴 · epitaxial = '같은 면내 격자 · 법선 자유 참조'.
    📝 **DEM 허용 서술 (Q6) 확정** → 결과 기록 `허용_서술_DEM_Q6` (2‴ 에 붙일지는 1저자). ⏭ **1저자 결정**: W′ 새 ID · P1 작은 계산(벌크 cutoff·k 응력 안정성) · Q3″ 3항 점검.
    ✅ **1저자 '권장하는걸로 파이프라인을 다시 짜자' (09-25)** → `D-2026-09-25-wad-reference-state-policy` (active · 정책 · 결과 뒤): 참조·기판 **제약 상태 라벨** 의무 · SE|SE 두 참조 병기 ·
    comp1 V0 정본 불변(응력은 조건) · P1·P2 = '지정 comp1 셀 조건부' · P0 규칙 · 순서 v4. 계획 **§0″** (`wad_lpscl_agc_vgcf_plan_2026_09_23.md` · status v4) · DEM 초안 **§회신 3** (2‴ 부록 or 별도).
    ✅ P0 원출력 확인 — 네 잡 헤더 1 · NOT achieved 0 · `bfgs converged` 마지막 · 성분별 힘 < 1e-3 (`db/raw/wad_sese_4L_2026_09_25/lastrun_check_2026_09_25.txt`).
    ✅ 사후 아핀 분석 — Li 바깥 가운데 = 균일 전단으로 대부분 · **S 바깥 가운데 Li 는 아핀 빼도 1.33 Å** (Li 자리 이동 · 에너지 분해 아님). Q3″ 대조: 끝점 동일 ✅ · 같은 기판 = 정합 (a) 일 때 (권고) · 잔류 응력 = 조건 누락 → 결정으로 명시.
    ⏳ **② 벌크 수치 민감도 7 SCF** `db/inputs/wad_sese_bulk_sensitivity_2026_09_25` (cubic/epi × 52k4·70k3·70k4 + epi 내장 대조 07_epi_e52_k3 = 05 ± 1e-5 Ry) · 집계 `se_sym_slab.py --bulk_sens` (selftest 72/72 · 음성 5 · 돌연변이 3 빨간불) ·
    진단 R1(σ_yz 부호 같고 ≥ 5 kbar) · R2(ΔW′ 스프레드 ≤ 0.02) — **결과 뒤 정한 진단 규칙** · 슬랩 W 수렴 인증 아님. V100 발사 블록 전달. 그 다음 ③ A′ 사전등록.
    ✅ **② 끝 (09-25 18:14 · V100 27 min · 7/7 rc 0)** — 내장 대조 ✅ (2e-8 Ry) · **R1 ✅** σ_yz 10.8 kbar 네 설정 동일 · **R2 ✅** ΔW′ 0.0775 네 설정 동일(스프레드 0) ·
    70 Ry/k4 대비 −0.16 meV/atom (52/k3 가 벌크 에너지 차·응력에 사실상 수렴). 원자료 `db/raw/wad_sese_4L_2026_09_25/bulk_sens_result_2026_09_25.json`. ⛔ 슬랩 W 수렴 인증 아님.
    ⚠ ~/wad4l 은 git 저장소가 아니라 kgy rsync 사본 — 갱신은 플랫폼 문서 함정 ⑦ 식 (kgy `v100-serve` ref → `git archive | tar`) · `CODE_ID` 파일로 커밋 기록. ⏭ **③ A′ 파일럿 사전등록 카드**.
    ✅ **1저자 '이거 하게 전체적으로 하고 DEM 보낼 회신도' (09-25)** → **결정 7 = (a)** `D-2026-09-25-wad-lattice-matching-rule-a` · **A′ 카드 초안** `db/properties/wad_aprime_pilot_prereg_2026_09_25.json`
    (draft · 봉인 전 · 계산 0 — V2 직접 DFT · V3/V4 진단 · V5 프로브 조건 · G1–G6 · 갈래 0–3 · 140 GPU-h 제안) → ⏳ **Codex BY** `codex_BY_prompt_wad_aprime_pilot_prereg_2026_09_25.md` (발송 대기 · Q1–Q8).
    📨 **DEM 회신 2‴+부록 발송판** (`wad_dem_reply_draft_2026_09_23.md` §회신 2‴+부록 · 2‴ 미발송 확인 → 이 판) — 1저자 발송 대기. 선행 확인(카드 §선행): Ag PBE a · Ag/C PP 해시 · 빌더 selftest · V5 CPU 프로브.
    🔴 **Codex BY NO-GO (09-25 저녁)** — 봉인·본계산 보류 · 경로 찬성 · 재승인 최소조건 6 (`codex_BY_reply_wad_aprime_pilot_prereg_2026_09_25.md` · 원문). → **카드 v2** `wad_aprime_pilot_prereg_v2_2026_09_25.json`
    (조성 4층 정정 · SE 부분 고정 마스크 + 결정 7 개정 `D-2026-09-25-wad-lattice-matching-rule-a-amend-1` **proposed** · G5 비자명 W 쌍 5 · 분모 고정 · Ag₁₃·C₂₄H₁₂ 제외 · −TS 삭제 · 끝점 양쪽 ≥ 8 Å + dipfield eamp=0 · G2 `--interface_check` 구현(96/96 · 돌연변이 4 빨간불) ·
    G3/G4 대상군별 · 장치별 한도 · 허용 문구 P1′ 한정 · 단계별 봉인 S1–S4). ⚠ **V5 ≈ 246 GB 추정** (SE|SE 32 GB 스케일 · Ag 19 e) → RESOURCE_BLOCKED 예상 → 갈래0 (G5 NOT_TESTED · UMA 예측 내부 전용). V3/V4 37–42 GB gabia 만.
    ⏭ **1저자 확인 권고 5** (카드 v2 `⭐_1저자_확인_필요`): ① 부분 마스크 + 개정 비준 ② Ag₁₃ 제외 ③ 갈래0 내부 전용 ④ 표본 5 정의 ⑤ V5 자원 현실 → Codex BY 재심 → S1 봉인.
    📨 **DEM 3차 회신 수령** (정합·라벨 수용 · 부록 값 미사용 · 부탁 1 잔류 응력 GPa · 부탁 2 시나리오는 DEM 초안) → 회신 4 초안 (`wad_dem_reply_draft_2026_09_23.md` §회신 4 · PBE 응력 GPa 지금 · PBE+D3 는 선행 배치 12·13 뒤).
    🧪 **선행 배치** `db/inputs/wad_aprime_prep_2026_09_25` (08–11 Ag fcc·그래핀 vc-relax PBE/PBE+D3 · 12·13 comp1 D3 relax/vc-relax · 읽는 규칙 결과 전) · 집계 `se_sym_slab.py --aprime_prep` (음성 6) · ⛔ Ag/C(/H) PP 해시 kgy 에서 받아 채운 뒤 V100 발사.
    🔴 **Codex BZ NO-GO (09-25 밤)** — v2 봉인·S2 보류 · 비준 5 유지 · G2 우회 4경로 실측(마스크 누락/[-1]/흡착층만 통과 · NaN 통과 · 흡착면 뒤집힘 통과 · V2 경로 없음) · G5 종결별 평균 누락(상쇄 반례) · G3 조작 미정의 · G5↔G3/G4 · S1/S3 경계.
    → **G2 재작성** (`interface_check` 마스크 필수 + `fixed_mask_policy` 집합 일치 · 비교 전 유한성 · `normal_sign(init)` · V2 모드 substrate/ads + 측방 제약 · CLI `--fixed_idx` 필수 · `--mask_policy`) selftest **110/110** · BZ 음성 9 · 돌연변이 5 빨간불 · **카드 v3** `wad_aprime_pilot_prereg_v3_2026_09_25.json`
    (G5 종결별 평균 복구 + G3·G4 PASS 전제 · G3 두 셀(영상/거리 분리) · Ag₄ 비영 초기 자화·절대자화 · S3 전 예외 4 · S1 봉인 범위 확대 · registry 결정적 규칙 · 결정 내용 digest · RESOURCE_BLOCKED 예상/실측) · DEM 회신 4 §3 → 확인 요청.
    ⏭ **1저자 확인 3** (`⭐_1저자_확인_v3`: G5 v1 기준 복구 · Ag₄ 절차 · S1 범위) → **Codex CA** `codex_CA_prompt_wad_aprime_pilot_prereg_v3_2026_09_25.md` (발송 대기) → S1 봉인 전 채울 것: UMA 체크포인트 sha·fairchem 버전 · 선행 배치 값 · 흡착층 빌더.
    🔴 **Codex CA NO-GO (09-25 밤)** — BZ 이행 인정 · 남은 것: V2 측방 마스크 **선택 입력**(생략·Ag 만·부분집합 통과 · P0) · `int(i)` 자동 변환(0.9·−0.9·True · P1) · G3 |ΔW|·끝점별 기록·문구 · G5 문구 종결별 · CPU 프로브 예외 누락·electron_maxstep · registry 중점 주기영상 반례.
    → 코드: 금속 기판 모드 측방 마스크 **필수 + 흡착층 전체 집합** · PS₄ 모델 측방 제약 깃발 · `_validate_idx` 타입 검사(변환 없음) · CLI 파싱/검증 분리 — **120/120** · CA 음성 10 · 돌연변이 8 빨간불 · CLI JSON 소수 rc 2. **카드 v4** `wad_aprime_pilot_prereg_v4_2026_09_25.json` (G3 기록·문구 · G5 종결별 · 프로브 CPU/GPU·scf·원출력 보존 · registry Σ·최소영상·동률·감기 · Ag₄ 정책 문구 · S1 빈 항목 봉인 불가).
    ⏭ **Codex CB** `codex_CB_prompt_wad_aprime_pilot_prereg_v4_2026_09_25.md` (발송 대기). S1 결박값은 카드 밖 `db/properties/wad_aprime_s1_bindings_2026_09_25.json` 에 모은다 (재심 중 카드 SHA 불변):
    🔒 **S1 봉인 (09-25 밤 · 1저자 '가장 권장하는거면 비준')** — 카드 v5 content_digest `126aa58ebdc4803b…` · 결정 `D-2026-09-25-wad-aprime-s1-seal` active · UMA 추론 모드 **default** 확정. 본문 불변 (정오·개정은 별도 파일). ⏭ **S2**: 빌더로 기하 생성 → 최적화 전 마스크·registry·좌표 sha 기록 → UMA+D3 이완(gabia uma env · b2o3 끝난 뒤 GPU) → `--interface_check` → 분리 셀 CPU 프로브 → GPU 프로브 → S3 봉인.
    📨 **DEM 회신 4 발송본** `kb/projects/wad_dem_reply_4_send_2026_09_25.md` (09-25 · 1저자 발송).
    ✅ **S2 끝 (09-25 22:40 gabia)** — UMA+D3 이완 12/12 수렴 (default · simple-dftd3 1.6.0 · 첫 발사는 MixedPBCError 로 전부 실패 → 3축 pbc 수정 `e472bef31` 재발사). 후검: **후보 9** (V2×4 · V4_s_outer_A · V5×4) · **INCOMPLETE 3** (V3×2 Ag₄ 개방 +16–17 % · V4_li_outer Li 1.46 Å). gabia 가 산출물 커밋 `30e1e90eb`.
    📦 **S3 패키지** `db/inputs/wad_aprime_s3_2026_09_25` (manifest sha 2a0e9a9b5f5fef4a… · 잡 38) + D3 결박 검사 입력 `wad_aprime_d3check_2026_09_25` (외부 −0.5037974 Ry). ⏭ **1저자 S3 비준** → S4 · 비준 전 가능: gabia CPU 프로브 5 (예외 ③) · V100 D3 결박 검사 (예외 ②).
    🔎 **CPU 프로브 (09-25 밤 · gabia · 70 Ry · 분리 셀)** — V5 ×4 **89–109 GB** → **RESOURCE_BLOCKED (실측)** → G5 **NOT_TESTED** · UMA 예측 내부 전용 (갈래0). V4_s_outer_A 70 Ry 52.4 GB → G4 e70 불가 · 기본 52 Ry 프로브 다음 → GPU 시험은 b2o3 s4 뒤. `db/raw/wad_aprime_s3_probe_2026_09_25/`.
    🔒 **S3 봉인 + 개정 1 비준 (09-26 · 1저자 '비준')** — `db/properties/wad_aprime_s3_seal_2026_09_26.json` (a1074e51b64d98d2…) · manifest 2a0e9a9b5f5fef4a… · 결정 2건 active. **S4 실행 집합**: V2 relax 4 (V100 · 발사 블록 전달) → 2단계 `--v2_ed` → V4_s_outer_A 9 (gabia GPU 시험 · b2o3 s4 뒤). 제외 V5 전부·⑤·V4 e70 → **G5 NOT_TESTED**. W_UMA+D3 := W_UMA + ΔE_D3,QE.
    🔴 **D3 결박 검사 FAIL (09-26 00:01 V100)** — QE −0.50431702 vs 외부 −0.5037974 Ry (|Δ| 5.2e-4 > 1e-5). 컷오프가 ~60 % · 잔차 0.2 mRy 구현 차. 문턱 불변 → **개정 1 proposed** `wad_aprime_pilot_prereg_v5_amendment_1_2026_09_26.json` (UMA+D3 W 의 D3 = QE 출력 · 외부 D3 는 기하 생성 라벨 · 새 계산 0) → 1저자 비준 (S3 비준과 함께).
    📨 **DEM 4차 회신 수령** (라벨 수용 · 한 기하 성립 (a)(b) · 시나리오 i–iv 초안) → **회신 5 초안** (§회신 5): (i) 기준선은 V2 만 · SE 계면 V5 RESOURCE_BLOCKED 예상 → 미리 정정 · (iv) V2 가능 · (ii)(iii) 내부 전용 기본. 1저자 발송 대기.
    🟢 **Codex CB 조건부 GO (09-25 밤)** — 코드 차단 해제 · 조건 4 (UMA 결박 · 선행 값 · 빌더+registry 구현·시험 · registry 전역 d_min 동률/Σ∖{A} 차단) → 전부 이행: **`tools/wad/build_aprime_interfaces.py`** (V2·V3·V4·V5 · `registry_select` · `make_endpoints` · 20/20 · 돌연변이 4) ·
    **카드 v5 = S1 봉인 후보** `wad_aprime_pilot_prereg_v5_2026_09_25.json` (UMA·PP·D3·코드 sha 결박 · 선행 값 · registry 명세 · GPU 프로브 문구). ⏭ **1저자 비준** (카드 + 추론 모드 default) → content_digest 봉인 → **S2** (기하 생성 · 마스크/registry 기록 · UMA 이완 · interface_check · 프로브).
    ✅ **선행 배치 끝 (V100 09-25 21:21 · 9/9 rc 0 · 깃발 0)**: Ag a₀ PBE 4.1448 · **PBE+D3 4.0705** (실험 4.086) · 그래핀 2.4668/2.4660 · **정합 변형률(PBE+D3 격자)** P1 +0.85/−0.19 % · P2 +1.94/+0.89 % · V2 +1.08 % → 3 % 규칙 미발동 ·
    **라벨 응력 PBE+D3** 입방 고정 xx +0.71 · yy +2.65 · zz +2.66 · yz −1.11 · **p −2.01 GPa 인장** / epi c 9.40 (−6.5 %) — ⚠ 지정 셀이 D3 아래 인장 상태 = 라벨 조건 (참조 셀 변경은 새 결정 · 1저자). DEM 회신 4 표 채움 · `db/raw/wad_aprime_prep_2026_09_25/`.
    ✅ **UMA 결박 (gabia 09-25)**: fairchem.core **2.19.0** · torch 2.8.0+cu128 · cuda 12.8 · `uma-s-1p1.pt` **sha 07068e9c76702ca1** (1119 MB · HF snapshot be289645…) · task omat · 추론 모드 제안 default (1저자 확인). ⏳ 선행 배치 값 · 흡착층 빌더(registry 구현).
    🔧 `run_sese_gpu.sh _done`·`parse_pw` **vc-relax 갈래 추가** (옛 판은 vc-relax 를 SCF 기준으로 통과 — 실제 통과한 실패 이완은 없음 · 05 는 bfgs converged 확인) · `watch_lpsocl_400ps.sh` 남은 런 수 표 기준 (kgy b2o3 '남은 0런' 오기 · 음성 2).
    🔴 **러너 결함**: 기록된 `pw.x PID 563677` 이 **없다** (ps 빈 줄) — `pgrep -P mpirun | head -1` 이 pw.x 가 아닌 자식을 잡았거나 사라진 PID 다.
    완료표 `peak_self_MiB` 가 **세 잡 모두 0** = 자기 VRAM 측정이 한 번도 안 됐다 (컨테이너 PID 공간 ≠ nvidia-smi PID 도 의심). 가드는 mpirun 을 죽이므로 안전은 유지 ·
    기록 필드가 거짓 0 이다 ('조용히 틀린 경로'). V100 진단: 트리 = 래퍼 563671 → mpirun 563691 → **pw.x 563705** · nvidia-smi 는 **호스트 PID 3312066**.
    ✅ **러너 수정** (`run_sese_gpu.sh` ⑩): comm 으로 pw.x 찾기 · 트리 통째로 PID+comm 대조 정지 (종전엔 **래퍼만** TERM → pw.x 고아 · 죽은 PID 가 재사용되면 남의 프로세스) ·
    못 잰 칸 '—'. selftest 48/0 · 돌연변이 5종 빨간불. ⚠ V100 의 **지금 인스턴스는 옛 코드** — 가드 발동 조건(44 GB · 호스트 4 GB)이 그 기계에서 사실상 안 걸려 재시작 안 함.
    ⛔ **정정 (09-25)**: 위 '가드 발동 조건이 사실상 안 걸린다' 는 **틀렸다** — V100 발사가 `KILL_MIB=32700` 이었고 S 바깥 이완 피크 32,378 MiB 는 **322 MiB** 차였다.
    발동했으면 옛 `_stop` 이 래퍼만 죽여 pw.x 가 고아로 남았다 (운이었다).
    📊 (09-25 최종은 위 결과 기록) **중간값 (판정 보류 · 인용 금지)** `--collect`: 무이완 W_sep PBE **1.103** · PBE+D3(BJ) 2체 **1.518** J/m² (A 101.10 Å² · n 4.0) ·
    −TS 경고 없음. ⚠ 경보 v2 는 **이완 PBE W_cleave** 에만 건다 — 무이완 1.1 은 경보 대상 아님 (무이완 ≥ 이완 이 정상).
  · 🆕 **웹앱 `/adhesion` — 점착 파이프라인 섹션 (09-24 · 1저자 요청)**: 원장 `db/pipelines/adhesion_pipeline.json` 하나를 읽는다
    (단계 · DFT→DEM 인계 규약 · 계 · 실행 · 리뷰 · 위험 · 열린 것 · **누적 로그**) + 결정은 scope `adhesion.` 실시간.
    ⛔ 판정 전 물리값은 원장·화면에 싣지 않는다 · COMSOL 은 이름만 (관할 밖 — 1저자). 시험 `webapp/tests/test_adhesion.py` 13.
    ⏭ **새 사실은 원장 `log` 에 한 줄씩 덧붙인다** (이완 끝나면: 판정 줄 + 결과 기록 파일 경로).
  · 대시보드 파생 카드 5장 (점착 원장 최신 줄 · b2o3 사건빈도 봉인 · Nd C1 · cascade fail-closed · 세미나 3편) + 축 '점착 · 계면' ·
    worklog 09-23·24 8항목 + 빈 구간(09-15~22 · 커밋 340 실측) 주석 · aJ 오독 다섯 번째 자리(d_rel_targets) 정정.
    (러너에 NP · PSEUDO_DIR · NO_LOCK 추가, GPU 사용량은 장별 최댓값). gabia 예외는 **한 번도 발동하지 않은 채** 소멸.
  · ✅ **문헌 3편 인입·병합** (1저자 제공 PDF · 수치는 메인이 PDF 텍스트로 재대조): `pustorino2025_…`(LPSCl 파괴에너지 = 2γ · (100) 화학량론 벽개 ≈ 0.47 · (110) 0.37 J/m²) ·
    `maurer2015_…`(Ag|그래핀 분산 7방법 0.19–0.45 J/m² — 0.3 경계를 가로지른다) · `giovannetti2008_…`(Ag 약결합군 · LSDA · 화학흡착 Pd ≈ 0.52 J/m² = "구간 ≠ 기전").
    ⚠ 05:38 턴 중단 때 첫 실행 셋이 **같이 취소**됐다(그림만 남음) → 재실행. 도는 동안 Esc 금지.
  · ✅ **comp1 SE 종결 재계산**: PS₄ 보존 창 = Li 8 + free S 2 · Cl 0 → Li 2|6 틈 두 곳만 +2/+2 (Tasker 보상) · 4|4 는 극성. DEM 의 "Cl 쪽" 은 comp1 절단으로 불가.
  · ✅ **QE D3 3체 기본값 = TRUE** (7.4.1 INPUT_PW.def) — repo QE 생성기 어디도 `dftd3_threebody` 를 안 적는다 ⇒ `vgcf_hbn` "D3BJ" 는 실제 D3(BJ)+ATM. 표기 정정 여부 = 1저자.
  · ⏭ **DEM 회신 초안** `kb/projects/wad_dem_reply_draft_2026_09_23.md` — 1저자 검토 후 DEM 세션(`claude/stoic-knuth-NObVQ`)에 붙여 넣기. 그쪽 트랙 §6 의 두 오류(Maurer "mJ/J 판별 영향 없음" · Pustorino 0.20 = 벽개) 정정 포함.
  · ⏭ **1저자 결정**: SE 종결 (가 대칭 두 장 / 나 비대칭 한 장) · "Cl 쪽" 처리 · D3 ATM 끄기 · `vgcf_hbn` 표기 정정 · NCM 상태 정책/U · (DEM 답 오면) 헤드라인 W_sep 수용 여부.
  · 내부 리뷰(Fable) = **NO-GO (v1)** → `kb/reviews/internal_review_wad_agc_fable_2026_09_23.md`. P0 4건 원문 대조 확인 · v2 반영:
    ① 기준값은 **이완만 · uma-s-1p1** (v1 은 800 K MQA 로 읽었다 — 결과 문서 `kb/results/adhesion_final.md` 를 안 봤다)
    ② SE 는 **정방 20.11 Å** 인데 계면 셀은 육방 351.5 Å² — 빌더가 **wrap** (추정, 원본 유실) ⇒ 기준값 숫자 재사용 안 함, 정방 셀에서 NCM 부터 재계산
    ③ 검증 짝 = UMA ↔ **PBE(D3 없음)** · 물리흡착 짝은 DFT+D3 직접 ④ 옛 숫자 병합 금지 (출판 1.277 = 20 중 5 seeds 선별).
  · ⛔ **내 오류 정정**: 커밋 `b27dd3b8e` 에서 실험값을 *"0.194 J/m²"* 로 옮겼다 — **AFM aJ** 다(원장 오독 승계). `adhesion.json` 에 정오표 블록
    (`⛔_정정_2026_09_23_실험값_단위_aJ`). *"v5 는 실험의 5배 · 0.19 → 물리흡착 급"* 철회.
  · ⛔ repo 금지 규칙 *"MLIP 절대값 인용 금지 (σ · W_ad)"* (`webapp/fairchem.py`) — DEM 에 UMA 절대값은 못 넘긴다 → 결정 §6-1 (DFT 값 or 같은 프로토콜 비).
  · ⏭ 1저자 결정 5건 (계획 §6) · V100 백업 슬랩 셀 확인(wrap 가설, 선택) · Codex 회신 오면 v3 → 카드 봉인 → decisions.json proposed.
  · 요청서의 *"Fan 2026 K_IC → G_c 는 CLAUDE.md 에 이미 반영"* 은 **repo 의 어느 CLAUDE.md 에도 없다** (litdb digest 에 K_IC 0.2–0.4 MPa·m½ 은 있다 — 리뷰 논문의 2차 인용).
- ✅ `webapp/tests/test_v3_records.py::test_gallery_carries_hazard_and_policy` — 테스트가 정책 접두어를 **둘만 복사**해 두고
  정책은 셋이라(`oxidation_stability_cascade` 누락) 정상적으로 막힌 파일을 "평범한데 막혔다" 로 읽었다 →
  `artifact_policy.is_governed()` 를 직접 쓰게 고침 · 음성(평범한 파일에 policy 주입 → 잡힘) 확인.

### ⏭-NOW-v. 2026-09-22 낮 — **논문 4편이 우리 원장을 세 군데 고쳤다**

> 앞 블록 ⏭-NOW-u(같은 날 오전, li2s BU)는 **그대로 살아 있다** — 회신·부록 전달과
> 블록규칙 개정 여부가 여전히 막고 있다. 이 블록은 그 위에 얹힌 문헌 트랙이다.

#### 인입 완료 4편 (digest + 병합대기 · 커밋 `3bf606fe4` → `381b161c9`)

| 편 | 한 줄 | 우리 쪽으로 튄 것 |
|---|---|---|
| **schwietert2020** | 2.24 V 는 **층②(골격보존 탈리튬화)**, 우리 2.256 은 **층①(분해 개시)** — 0.016 V 차는 **서로 다른 두 추정량의 우연** | 🔴 **Zhu15 3.4× 감사** (아래) |
| **marcolongo** | LGPS `H_c` = 0.36/0.42/0.61 (전부 <1) | SI `Fig. S3` 의 "2 ps 이후 기울기" 가 **우리 MSD 창 하한의 외부 출처**가 됐다 |
| **haruyama2014** | 우리 v5 기하의 **프로토콜 원전이지 셀 수치 원전이 아니다** | 🔴 SCL 정량 0건 → 방법론 카드 §2 말미 신설 · 🟡 `refs.json[37]` 귀속 정정 제안 |
| **wang2022**(Canepa) | 🟡 **선점 아님**(아르지로다이트 슬랩 0개) · 저자가 공백을 직접 지목 | 🔴 **음극 반응식 방향 뒤집힘 → BLOCKED** (아래) |
| **morgan2021** | 무질서 기전의 정본인데 **D 0 · Ea 0 · 배열 1개 · 시드 1개 · 온도 1점** | ✅ BU 의 "구조 산포" 물음에 **"문헌에도 없다"** 가 답이다 |

#### 🔴 새로 막는 것 3건

1. **`HZ-anode-b2o3-reaction-direction` (BLOCKED)** — `anode_interface_b2o3.json` 의
   `reaction` 문자열 네 줄이 **Li 을 내놓는 방향**이다(0 V 는 흡수 쪽인데).
   그래서 **Li₂S 가 없고 원소 S 와 자유 Li 가 공존**한다. 원인 후보는
   `tools/oxidation/anode_interface_stability.py:78` nearest-V 선택인데,
   도구가 `evolution`(부호 있는 Li 흡수량)을 안 적어 **방향을 가를 수단이 없다.**
   ⏭ **할 일**: `evolution` 기록 + 방향 선언 넣고 재실행 → RESOLVED 로 올린다.
   그때까지 **반응식 문자열 인용 금지**, 산물 목록은 *"재확인 대기"* 단서와 함께.
   ⚠ "결론은 안 바뀐다" 는 **확인된 게 아니다** — "확인 안 됐다" 가 맞다.
2. 🔴🔴 **Schwietert × Zhu15 3.4× 감사 — 같은 날 정체가 드러났다. 우리 코드 버그다.**
   ⛔ **`window_V` 전량 BLOCKED** (`HZ-esw-reduction-limit-label`, 커밋 `2189d6478`).
   · **원인**: `esw_cascade_batch.py:417-421` 과 `constrained_esw.py:91-94` 가 똑같이
     `red = max(V | evolution > 1e-6)` 을 쓴다 ⇒ **Li 교환이 0 인 행**(= 진짜 안정 구간의
     아래 가장자리)이 필터에서 빠져 환원 한계가 **항상 한 계단 아래**로 잡힌다.
   · **실측**: 1.242 V 는 아직 **Li 을 5개 흡수**한다(`+5Li → 5Li₂S + LiCl + P`).
     교환 0 은 **1.717 V**. ⇒ 창은 **1.717–2.256 = 0.539 V** 이지 1.014 V 가 아니다.
     cascade 전수 재유도: **356 행 중 0 행 빼고 전부 넓다** (중앙 **+0.475** · 최대 **+0.676 V**).
   · ✅ **우연이 아니라 같은 양이었다** — 우리 "OCV" **1.717** 이 `[Schw21]`·`[Zhu15]` 의
     환원한계 **1.72** 와 **0.003 V** 차다. 위에 적혀 있던 *"같은 양인지 미확인"* 은 **닫혔다.**
   · ✅ **2026-09-22 실행 완료 (gabia, `--audit_edges`)** — 배제 포함/배제 두 판을 돌렸다.
     **우리 1.717 / 2.256 이 라이브 MP 조회에서 그대로 재현됐다**(저장된 steps 가 아니라 실제 상도).
     **배제 몫 = 정확히 +0.116 V**(`our_dft_baseline.md` 의 "LiS4 포함 시 2.14" 와 소수점까지 일치).
     🔴 그리고 **실제로 빠진 상은 `LiS4` 하나뿐**이다(107 → 106) — `SCl3`·`Li5PS4Cl2` 는
     이 chemsys 에 **없다**. *"상 3개를 뺐다"* 는 서술은 과하다.
     · **환원 가장자리는 배제와 무관**하다(두 판 모두 1.717).
     ⇒ **남은 미해결은 산화 한 변 `0.130 V` 하나**다(2.14 vs 문헌 2.01).
     ⛔ *"MP 판본 탓"* 으로 단정하지 않는다 — 이 계산은 판본을 못 가른다. 0.130 은 **다른 축 전부의 상한**이다.
     ⏭ 산출물 회수: gabia `/data/work/runs/esw_edge_audit_comp1_2026_09_22.json` → repo.
   ⇒ 감사는 **"닫혔다" 가 아니라 "3.4× → 1.86×, 어긋나는 변이 둘에서 하나로"** 다.
   ⏭ 여전히 *"우리 창이 실험 1.25 V 와 잘 맞는다"* **쓰지 않는다.**
   ⏭ **닫는 계산 1건 (이 컨테이너엔 pymatgen 이 없다)**: comp1 프로파일 재실행으로
     `evolution == 0` 구간 양 끝을 직접 출력 + **LiS₄ 포함/배제 두 판**.
     ⚠ 던지기 전에 보고량 카드 — *"환원 한계 ≡ Li 교환이 0 에서 벗어나기 시작하는 가장 높은 φ"*.
   ⏭ **도구 수정은 1저자 결정 후에.** cascade 인쇄값을 전부 움직이는 정의 변경이라
     조용히 고치지 않는다. `constrained_esw.py` 는 그 행을 **계산조차 안 하므로** 먼저 추가.
   ⏭ 라벨 교체(`our_dft_baseline.md` L20 *"환원 한계 1.717(= 종전 OCV) / 두 번째 평탄 1.242"*)는
     **재실행 후에** 인쇄한다. 지금은 값 보존 + 🔴 단서만 붙여 뒀다.
3. **Morgan 의 "협동 운동"** — 본문 축자가 *"concerted ion motions in **all our systems**"*
   인데 그 중 **네 계는 확산이 0** 이다. ⏭ `jeon2026_concerted_li_motion_…` 을 인용할 때
   이 견제를 같이 건다. **"협동 운동 관측" 을 성과로 쓰지 않는다.**

#### ✅ 같은 날 닫힌 것 3건

- **`computational_methods_canonical.md:44`** 가 *"공간전하층 상세는 §2 말미"* 라고
  가리키는데 **그 자리가 비어 있었다** (K_IC·μm 입자역학은 있고 SCL 만 없음).
  Haruyama 실독으로 근거가 생겨 채웠다. 이제 "문헌도 정성뿐" 이 **확인된 사실**이다.
- **`beta-gate.md` §7-3 정정** — *"He 2018 은 원칙만 말하고 창을 고정하지 않는다"* 가
  **틀렸다**. 원문+SI+`pymatgen-analysis-diffusion` 코드 확인: 하한 `0.5a²`(코드 4.5 Å²),
  상한 `<0.7 t_tot`(코드 0.5), **코드에만 있는 최소창 게이트**까지 있다.
  ⚠ β 문턱 0.8 판정은 **안 바뀐다**(He 가 고정한 건 적합 창이지 β 문턱이 아니다).
- **`db/external/PENDING.md` P3 닫음** — `## ✅ 닫힌 것` 절 신설해 옮겼다(지우지 않았다).

#### 🟢 BU 에 쓸 외부 앵커가 생겼다 (카드에 박음 · 규칙은 안 건드림)

`kim2024` Table 1, `Li₆PS₅Cl` 50 % **두 배열**: Ea 차 **AIMD_PBE 9 meV · MTP_optB88 10 meV**
(원문 표로 직접 대조). ⭐ 그런데 **같은 두 배열의 σ_RT 는 23.3 vs 37.1 = 1.59 배**다 —
**Ea 9 meV 인데 σ 1.6 배**. D₀ 가 같이 움직인다 ⇒ *"Ea 산포가 작으니 σ 도 작겠지"* 금지.
⚠ 결정·대칭구별·n=2 라 **유리 시드 산포의 하한 참고점**으로만. ⛔ 이 값으로 R 문턱을
다시 계산하지 않는다(문턱은 χ² 분포에서 나온다).

#### ✅ 인입 트랙은 닫혔다 (2026-09-22 종료)

원 PDF **1~15번 전부** digest + 병합 완료. `build_index --check` 가
**digest 313편 · 어느 인덱스에도 없는 것 0편 · DFT 179/179 전부 편입**을 준다.
화면 시험 `test_recent_digests_are_on_every_litdb_surface` **PASSED**.
신설된 §J 블록: **J-29~J-41** (13개). 커밋 `b0260753a` → `288e42c8a`, 총 72개.

#### ✅ A·B 는 **같은 날 결정되고 적용됐다** · C·D 는 사용자 실행 대기

⛔⛔ **용어 정정 2판 (2026-09-22) — 1판도 틀렸다. 이게 정본이다.**

**`1저자` 는 트랙마다 다르다.**

| 트랙 | 1저자 | 뜻 |
|---|---|---|
| **ESW · cascade · 우리 DFT 기준선** | **사용자 본인** | 결정이 그 자리에서 난다. 통지할 제3자가 **없다** |
| **li2s (소셀 유리 · 회신 letter A→BU)** | **사용자가 아니다** | 규칙·판정을 준 **외부 1저자**가 있고 **회신이 필요하다** |

· 1판(*"넷 다 1저자 결정 대기"*)이 틀렸다 — A·B 는 대기가 아니었고 C·D 는 결정이 아니었다.
· 2판(*"1저자 = 사용자라 통지 대상 없음"*)**도 틀렸다** — 그건 **ESW 트랙에만** 맞는다.
⚠ 그래서 규칙은 이렇게 적는다: **결정 항목을 쓸 때 트랙을 먼저 쓴다.**
트랙 없이 *"1저자 결정"* 이라고만 쓰면 **어느 쪽인지 알 수 없고 실제로 두 번 틀렸다.**

| # | 무엇 | 상태 |
|---|---|---|
| **A** | ESW 환원한계 라벨 (**ESW 트랙 — 사용자가 1저자**) | ✅ **결정·적용 완료**(`8a0e202d3`). 코드 1곳 통합 · 356 행 재유도(82 행은 표시) · hazard **CONDITIONAL** 로 하향 · `our_dft_baseline.md` 라벨 교체 |
| **B** | BU 블록규칙 (**li2s 트랙**) | 🟡 **②로 잠정 적용**(`f418bb6ee`) — **확정 아니다.** 규칙을 준 것은 **외부 1저자**이고 회신 대기다. ②가 ①의 상위집합(연속 정수면 수식 동일)이라 먼저 넣었고, ①로 오면 `/Δb` 한 줄 빼면 되돌아간다. `results_seen` **false** 라 편향 없음 |
| **C** | BU 회신 + 부록 전달 | 🟡 **사용자 실행** — 파일 둘 다 `kb/reviews/` 에 있다 |
| **D** | gabia A6000 확인 | 🟡 **사용자 실행** — 비어 있으면 담금질 4시드가 8일 → 절반 |

**우리 손으로 할 수 있는 것** (결정 없이 진행 가능)
1. **음극 반응식 방향 수정** — `anode_interface_stability.py` 에 `evolution` 기록 +
   방향 선언. **수용 게이트 2줄이 이미 원장에 있다**(Li 계수 양수 · 원소 S 없고 Li₂S 있음).
   ⚠ MP 접근이 필요하다(이 컨테이너는 UA 문제 이력 있음 — CLAUDE.md §MP 참조).
2. **떠 있는 표 행 305건** — `build_index --check` 가 이제 보고한다. ⛔ "빈 줄만 지우면
   된다" 가 아니다: 위쪽이 표가 아닌 자리는 **자기 헤더+구분자가 필요**하다. 편집 판단.
   고친 뒤 `check_orphan_rows` 를 **종료코드에 승격**하고 selftest 음성⑤를 뒤집는다.
3. 원장 후속(급하지 않음): `md_conductivity_protocol.md` §3 · `kb/concepts/md.md` §6 ·
   `haven_ratio_measured_*.json` 문맥 · pranami kb 5건 · `extract_figures.py` 3건
   (**한 쪽에 캡션 2개면 y좌표로 분할** — lomeli `fig_S2` ≡ `fig_S3` 바이트 동일이 실증) ·
   `refs.json` 의 `zhu2015` 엔트리 제목·저자 정정 + `schwietert2021` 신규 ·
   `cascade_screening_funnel*.json` 의 G4 `literature_analog` 에 sjolin2023.
4. 🟡 **`[Dutra25Rev]` ref 218 귀속 재확인** — 거기 달린 `Fig. 5c` 는 그 논문 그림이 아니다.

#### 🧭 이번 라운드의 교훈 (다음 사람용)

- **칸수 검사는 *버려짐*은 보는데 *밀림*은 못 본다.** jung2026 §C·§D 와 schwietert §E 가
  **§B 의 열순서**로 쓰여 있었는데 칸 수가 넷으로 같아 `build_index.py --check` 가 통과했다.
  **하루에 세 번 걸렸다** — 세 번째(lomeli)는 원인이 달랐다: 칸을 더 쓴 게 아니라
  `` `|ΔE_rxn|<100` `` 의 **파이프 미이스케이프**였고, 같은 문구가 같은 파일의 다른 행에는
  **이미 이스케이프돼 있었다**. ⇒ 병합할 때 **헤더 열 순서를 직접 읽는다**. 칸 수로 못 가른다.
- ⛔⛔ **`✅ 0건` 이 지표가 아니었다.** `check_tables()` 는 `헤더+구분자` 로 시작하는 조각만
  본다 — 표가 **빈 줄로 조각나면** 그 뒤 행은 검사에서 통째로 빠진다. 실측 **305건**이고,
  **도구가 생성하는 `INDEX_DEM.md` 만 0건**이었다(사람이 손대는 셋은 전부 걸렸다).
  `check_orphan_rows()` 신설(`288e42c8a`). **초록불을 볼 때마다 "이 검사가 이 줄을 봤나" 를 묻는다.**
- **독립성을 과하게 주장하지 않는다.** 오늘 *"세 번째 독립 확인"* 이라고 썼다가 원문
  참고문헌을 대조하니 **Wang22 ref 14 = Chaney24 ref 11 = 같은 Wenzel 2018** 이었고,
  Wang/Canepa 의 분해식은 **그 Wenzel 소환**이었다 ⇒ 독립은 셋이 아니라 **둘**(실험·동역학).
  ESW 관례 표본 셋도 전부 Zhu 2015 계보라 *"관례가 일관된다"* 까지만 적었다.
- **원장의 `fix`/`what`/`why` 는 기계가 읽는 필드다** — 점 들어간 약어(`f.u.`·`cf.`·`et al.`)를
  쓰면 검사기가 **키 경로로 읽는다**(실측: `f.u` → 최상위 키 `f` 없음으로 빨간불).
- **가리키는 곳이 비어 있으면 경계가 약해진다** (위 SCL 건). 포인터를 쓸 때 대상이
  실재하는지 같이 본다.
- **원문을 못 구해 2차 요약에 기댄 문장은 원문이 오면 반드시 다시 본다** (위 beta-gate 건).
  `PENDING.md` 를 닫을 때 *"이 항목이 막고 있던 문장"* 을 같이 훑어야 한다.

---

### ⏭-NOW-u. 2026-09-22 오전 — **li2s 회신 BS·BT·BU · 합의를 코드로 · 🟡 블록규칙 개정 여부 회신 대기**

#### ✅ **막혀 있던 것이 풀렸다 — 회신 BU 에서 판정 규칙 확정** (2026-09-22)

BT 의 IQR 초안은 **폐기**됐다. 1저자가 분산비 판을 제시했고 검산해 **그대로 받았다**.
카드에 박았다 (`…glass_md_estimand_…json` §`✅_결과전_확정_회신BU_…`).

```
σ̄²_within = 시드별 부트스트랩 σ²(Ea) 의 **평균**   ·   s²_seed = 시드별 Ea 표본분산
R = s²_seed / σ̄²_within          귀무(구조 산포 없음) 아래  R ~ χ²₄ / 4

  R > 4.45          ⇒ 구조 산포 있음      (단측 p < 0.00135 · SD 비 2.110)
  2.37 < R ≤ 4.45   ⇒ 시사적, 판정 보류   (SD 비 1.540)
  R ≤ 2.37          ⇒ 구조 산포 **미검출**. ⛔ *"통계로 설명된다"* 고 쓰지 않는다.
                       검출한계(σ_struct ≈ 2 σ_within)를 같이 적는다
```

🔴 **내 IQR 초안은 두 군데 틀렸다** — ① n=5 의 IQR 이 SD 보다 **더 흔들린다**
(모의 20,000 회: 상대산포 IQR **0.573** vs SD **0.365**) ② `IQR ≈ 1.349 σ` 는 **모집단**
관계인데 **n=5 표본**에 썼다(표본 평균비 **1.053**). 더 나쁜 통계량에 **28 % 틀린 상수**.

**같이 확정된 것 셋**
· **블록 길이 규칙** (값은 나중, 규칙은 지금): `σ(b)` 가 **연속 세 b 에서 상대변화 ≤5 %**
  인 최소 `b`. plateau 안 나오면 **블록을 안 고르고 판정 보류** · `b` 는 **전 시드 하나로 고정**
· **부트스트랩**: 세 온도 블록을 **한 번에 재표본해 Ea 를 직접 적합** (온도별 D 전파 금지 —
  그 단계에서 대칭 가정이 들어온다)
· **`reduced χ²` 열 추가** (dof=1 이라 약하지만 온도 역전은 즉시 드러난다)

#### ✅ 합의 3건을 **코드로 내렸다** — 그리고 🔴 **블록 규칙의 구멍을 찾았다** (`64b6488e0`)

| 합의 | 어디 |
|---|---|
| 3 온도 동시 재표본 → Ea 직접 적합 | `msd_diffusive_check.py:joint_ea_bootstrap()` · CLI `--ea_boot` |
| 블록 plateau 규칙 | 같은 파일 `choose_block_plateau()` · CLI `--block_scan` |
| `reduced χ²` (dof 1) | 같은 함수가 점추정·재표본 양쪽에서 기록 |
| 분산비 판정 | `arrhenius_compat.py:variance_ratio_verdict()` · CLI `--vr` |

⛔ **부트스트랩은 여기까지 "입력을 만드는 코드가 없는 선언"이었다** — `msd_multi_origin()`
이 원점을 이미 평균해 줘서 재표본할 단위가 없었다. 생산자 `msd_per_origin_from_traj()` 를 붙였다.

🔴 **블록 규칙이 부트스트랩 잡음에 걸린다** (합성 궤적 실측). 같은 σ(b) 곡선에서
**B=150 → b=12 · B=3000 → b=7** — **복제 수가 답을 바꿨다.** 원인 둘 —
① σ 의 MC 오차 ≈ `1/√(2B)` 인데 B=150 이면 **0.058 > 문턱 0.05** (문턱이 뜻을 가지려면 **B ≥ 1800**)
② 상대변화는 **b 간격에 비례** ⇒ 성긴 사다리가 문턱을 쉽게 만든다.
⇒ **규칙은 안 바꿨다** (결과 전에 합의한 것이다). 가드 둘을 붙여 그 자리에서 **기권**하게 했다.
규칙 개정 여부는 **`kb/reviews/li2s1a_BU_addendum_block_rule_guards_2026_09_22.md` 로 1저자에게 물었다 — 회신 대기.**

⚠ 합성 궤적에서는 **B=3000 에서도 σ(b) 가 단조 상승**했다. 실제 궤적에서도 그러면
**규칙대로 판정 보류**가 된다 — 그 가능성을 미리 적어 둔다.

⚠ `results_seen` 은 **false 유지** (담금질 seed2 422/1050 ps).

#### ✅ **계보도 닫혔다 — 배포본은 seed1 궤적의 마지막 프레임이다**

1저자가 **정확값 지문**(격자 12 자리 + 첫 원자 좌표)을 줘서 `grep` 한 번에 갈렸다.
· `A/seed1/traj.xyz` **1,051 프레임 중 일치 1 개 = 프레임 1050(마지막)** · `|Δa| = 4.2×10⁻¹³`
· `Cl #1` 을 셀 안으로 감아 대조 → **0.1036 Å** = 예측한 relax 변위 대역(0.1–0.4)의 아래 끝
⇒ **`seed1/traj.xyz` 프레임 1050 을 고정셀 relax 한 것.** provenance §3 미결 해소.
🔴 **내 가변셀 가설 철회** — `|Δa| = 3.9×10⁻⁵` 는 배포본↔**ev01/ev18** 차이였을 뿐이고,
그 근거의 **우연 확률이 3.8 %** 라 애초에 약했다(1저자 지적, 검산 일치).
⚠ *"300 K 50 ps"* 의 **길이는 아직 미확인** — 헤더에 `t_ps` 가 없다. 프레임 수만 안다.

#### ⭐ 오늘 닫힌 것

1. **회신 BS** (`li2s1a_BS_*`) — 600 K 문구 정정. `CLAUDE.md` L44 · `kb/concepts/md.md`
   L179·L330 · `computational_methods_canonical.md` L242 **네 곳에 결정계 한정**을 박았다.
   원인은 **적용 범위 미표기**였고 설계는 멀쩡했다.
2. **회신 BT** (`li2s1a_BT_*`) — 내 BS §6 을 **철회**했다. 창끝 MSD 를 궤적 전체 공식에
   넣어 N_eff 를 8 배 과소평가 → *"셀이 정밀도 천장 25 % 를 정한다"* 가 틀렸다.
   실제 범위는 **34.3 % – 11.5 %**.
   · **relax 프레임 동정 닫힘** — 격자 12자리 **0/36**, 좌표 10⁻⁶ Å **0/36**
     (최근접 0.0179 Å = 기준의 4 자릿수 위) ⇒ **배포 파일은 36 중에 없다. 별도 relax 다.**
     ⚠ 그 relax 의 **로그를 못 찾았다** — 찾으면 계보가 완전히 닫힌다.
   · **C2 의 정체 확정** — 우리 궤적은 **unwrap**(`msd_diffusive_check.py:526` + 음성시험
     `:1820`). 감김 인공물이 아니라 **자기이미지** 기준이고 **1/L 보정**이다.
3. **코드 3 커밋** — 앞선 회신들은 **서술만**이었고 오늘 코드가 바뀌었다:
   · `6ecc482a5` — `msd.json` 이 **두 MSD 를 다른 이름으로** 적는다
     (`msd_max_A2` ↔ `msd_at_fit_window_end_A2`) + `site_distance_A`·`n_eff_he2018`.
     selftest **15 건**, 파괴 4 종 빨간불.
   · `5794ea3f3` — **내 앞 커밋 메시지의 "0 위반" 이 틀렸다는 정정.** EXEMPT 안 쓰고
     정본 창으로 시험을 고쳤다.
   · `cdbb1efca` — `msd_diffusive_check --rsd`: He 식(귀무모형) + 로그정규 구간 +
     **블록 부트스트랩**. **RSD > 0.30 이면 대칭 ± 차단**. `--rsd_block` **기본값 없음**.
     selftest **157 ok**.

#### ⏭ 다음 (순서)

1. 🟡 **위 판정 문턱 합의** — 막고 있는 것
2. **담금질** seed2 `422/1050 ps`(19.8 ps/h · 09-23 밤 예상) → seed3·4·5.
   **시드당 53 h, 4 개면 ≈8 일.** GPU 를 cascade·lpsocl 과 3 등분 중 — **기계 나눌지 결정**
3. **논문 3~12 번 digest — 아직 안 돌렸다.** inbox 25 파일 수령·크로핑 완료 상태.
   순서 **10(Nernst-Einstein) → 6(Schwietert) → 3(Canepa)**. 10 이 1 순위인 이유:
   유리 MD 의 σ 가 전부 `H_R=1` 위에 서 있고 `wang2026` 이 Haven 을 **전문 0 회**로 안 다룬다
4. `jung2026` 선점 판정 **🟡 인접** — §Related work 에 구별선. 구별선은 *"이원"* 이 아니라
   **"전하중성을 어디서 닫느냐"**(그들은 Li 가감, 우리는 염 내부 중성)

---

### ⏭-NOW-t. 2026-09-21 심야 — **보호율 전조건 라운드(120 칸) · 사전등록 k 는 ≤3.5 V 만 맞았다 · 화면 전면 갱신**

1저자 질문 *"NCM 에서는 고전압 안정성을 못 본 거야?"* → 확인해 보니 **NMC811 은 보호율 캠페인에서 한 번도 안 돌았다**
(게이트 탈락이 아니라 **행이 0 개**였다). → *"모든 조건에서 다 돌려볼까"* → gabia 에서 **4 양극 × 6 전압 × 5 농도 = 120 칸** 실행.

**⭐ 결과 보기 전에 사전등록을 커밋했다** — `db/properties/cei_protection_allcells_prereg_2026_09_21.json` (커밋 `7b6744ec2`).
예측 k {2.5:1, 3.0:1, 3.5:4, 4.0:"3 또는 5", 4.3:5, 4.5:5} · 핵심가설 *"k 는 전압이 정하고 양극은 안 정한다"* · 반증조건 셋 · 게이트 동결.

**판정 — 절반은 틀렸고, 그걸 그대로 적었다**
- ✅ **≤3.5 V 는 맞았다.** 2.5 V k=1 · 3.0 V k=1 · 3.5 V k=4, **네 양극에서 같다**.
- ⛔ **≥4.0 V 는 틀렸다.** hull 이 Nd(PO₃)₃(k=3)와 NdP₅O₁₄(k=5)를 **섞어** 내서 실효 k 가 3~5 로 흩어지고 **양극·농도마다 다르다**.
  등록 문구가 *"4.0 V 는 3 또는 5, 1 이나 4 면 틀린 것"* 이었는데 **4 가 나왔다**.
- ✅ 상 사다리는 맞았다(예측 밖 상 **0 개**) · ✅ 통과 열 **2 → 17**.
- 집계: 120 칸 중 **탈락 19**(통과 101) · (양극,전압) 열 **24 중 17** 전 농도 통과 · **NMC811 6/6**.

**⭐ 이 라운드가 새로 알려준 것 — 식과 실측은 다른 양이다**
식이 세는 것은 Nd 가 가로챈 **P** 의 몫, 실측은 인산염을 면한 **양극 TM** 의 몫이다. 둘이 같아지는 것은
**가로챈 P 가 원래 그 TM 에게 갈 P 였을 때뿐**이다. 저전압 NMC811 은 도핑·대조의 TM-인산염 몫이 **둘 다 0.100**
(= **Mn 분율**)이라 Nd 가 P 를 25 % 가져가도 **보호율이 0** 이다. ⇒ §9 에 금지 항목으로 올렸다(29 → **30**).

**깨지는 자리 셋** — ⓐ 저전압 NMC811 Mn 바닥 · ⓑ **단조롭지 않은 열이 셋**(LiMnO₂ 3.00 V 가 크게
1.5 → 44.9 → 9.8 → 100 → 100 %, NMC811 4.00·4.30 V 가 끝에서 1.3·2.3 %p 작게 — 게이트는 통과하지만
곡선으로 읽으면 안 된다) · ⓒ 고전압·고농도 과대예측(NMC811 4.30·4.50 V, x ≥ 0.15).
⚠ **ⓑ 를 보고 단조성 게이트를 지금 넣지 않았다** — 결과를 보고 문턱을 만들면 사전등록이 죽는다. **다음 라운드 후보**로만 적었다.

**화면·그림·도구 갱신**
- `plot_cei_nd_protection.py` **전면 재작성** — 자료를 120 행 CSV 에서 읽고, (b) 를 *P 목적지 막대* → **예측 vs 실측 산점**으로 바꿨다.
  `_column_k` 는 **포화 안 된 점에서만** k 를 읽고(포화점은 hull 이 상을 섞어 k 가 다르다), 갈리면 평균 내지 않고 **죽는다**.
  통과 열 수는 **자료에서 센다**. selftest 양성 16 · **음성 17**.
- ⛔ **조용히 틀린 경로 하나 잡았다** — `write_pred_csv` 가 k 집합 원소가 2 개면 **말없이 그 열을 건너뛰어**,
  그림은 곡선 3 인데 예측선 CSV 는 **2 열**이었다(주연 LiCoO₂ 4.30 V 가 빠졌다). 오류 없음. 이제 `_column_k` 를 같이 쓰고 못 읽으면 죽는다.
- `index.html` — TL;DR · §2b 요지줄 · Fig. 3 alt/캡션 · 읽는 법 세 문단 · §9(항목 30) 를 새 수로 갱신.
  **"24 칸" 정정 상자는 지우지 않고 2 차 층을 얹었다** — 그때 24 는 이 표의 분모가 아니라서 틀렸고,
  지금은 **열의 개수로서 맞다**(전조건 격자를 실제로 다 쟀으므로).
- 시험 `test_interpretation_cards.py` **62 → 100** — (2026-09-30 회신 CM +5 · `test_cm_*` — Nd₂S₃/Nd₁₀S₁₉ 산물 이름 · x = 0.02 칸별 부호 · 9 할 조건(문장 단위) · Fig. 2 재현의 이력 해시 불변 · 옛 단정 문장 되살림, 진짜로 깬 9 건 전부 빨간불 · 옛 시험 넷 뒤집음(부제 '열화 억제' · '부피 가설은 반증됐다' · '그 몫의 94 %' 문구 · NdP₅O₁₄ 노트 이름)) · 분모 시험을 새 CSV 에 재결속 + 신규 다섯 · (2026-09-28 +1) §0 결론 단락 음성시험 + 환원 열 시험 둘을 **뒤집음** (막힌 `reduction_limit_V` 를 강제하던 것 → 교환 0 첫 경계 대조) · (2026-09-28 x = 0.02 전환 +6) 계열 카드 몫 · §1 분해표 · §2 몫 표 · §0 x = 0.02 ESW 행 · Li 맞춤 범위와 −50.8 한정 · §4·§5 x = 0.02 축 — 전부 원자료에 값으로 결속, 화면을 일부러 깨서 여섯 다 빨간불 확인 · (2026-09-28 G4 마감 +1) 원장 결정 · 결과 기록 status · 화면 G4 문구 셋을 묶음 (확인 대기 잔존 · 'G4 통과' 격상 · 위반 이력 삭제를 잡는다) — 깨서 빨간불 5/5 · (2026-09-28 x = 0.10 곡률 +1) 머리 2×2 의 x = 0.10 문장을 판정 파일 · 결과 기록 · 원자료(도구 `x010_cell_residuals` 로 다시 셈)에 값으로 묶음 — 옛 '곡률은 못 본다' 잔존 · 판정과 문장 어긋남까지, 깨서 빨간불 8/8. · (2026-09-29 +1) 머리 2×2 가운데 x = 0.10 행 결속 (`test_x010_row_on_the_2x2_matches_the_raw` · 원자료 → 도구 공통 20 칸 = 결과 기록 = 보고서 표 = Nd 카드 · 화면·카드 값을 깨서 둘 다 빨강) · (2026-09-29 Li 맞춤 가산성 GA +1) §0b span#ga-additivity · §1 그림 설명의 잔차·칸 수를 판정 파일 · 결과 기록 · 원자료(도구 `ga_verdicts` 재판정)에 값으로 결속 + 통과일 때만 옛 조건 문장·목차 표지 소멸 · (2026-09-29 §1 정리 +1) §1 조성표 11 행(Li 맞춤 대조 넷 포함)의 조성·Nd·O·전하를 원자료 반응식 좌변(도구 `_ga_formula`)과 형식 산화수로 다시 센 값에 결속 (`test_s1_composition_table_matches_the_raw`) + GA 시험에 §1 판정 목록 GA 줄(잔차·칸 수·문턱·통과)을 더함 · (2026-09-29 분해 그림 SI 이동 +1) 옛 3 패널 시험을 둘로 — `test_fig_s1_decomposition_is_si_two_panels` (SI 자리·두 패널·옛 3 패널 미게재·철회 표지) · `test_fig1_is_the_phase_ladder_in_s2_and_matches_the_raw` (원자료 반응식 재계수 = CSV = 캡션 · 1 할/9 할) · (2026-09-29 §2 요지 +1) `test_s2_lead_share_and_scope_match_fig1` — 접어도 보이는 §2 한 줄의 몫(4 V 이상 6–10 % · 최대 1 할)·양극 범위(Co·Ni·NMC811 · LiMnO₂ 는 NdCl₃)·9 할 짝을 Fig. 1 CSV 에 결속 · (2026-09-29 §2b +2) `test_s2b_lead_separates_gate_pass_from_fit_and_scopes_x002` (요지의 '통과 ≠ 식이 맞음' · 견줄 수 있는 11 중 셋 · x = 0.02 10.3 % 는 LiCoO₂ 4.3 V 한 열 · 잴 수 있는 x = 0.02 칸 16 개 −3~12 % · 음수 칸 = |Δx| 최대 칸) · `test_s2b_reading_box_ladder_and_thiophosphate_scope` (읽는 법 사다리 = Fig. 1 CSV 의 k 넷 · SI 이동 전 '(c)' 참조 잔존 · P₂S₇ 16 칸 범위) · (2026-09-29 머리 요약 +1) `test_tldr_protection_bullets_do_not_read_gate_pass_as_benefit` (이득 줄의 '넓어졌다' 잔존 · 통과 ≠ 이득 · 11 중 셋 · x = 0.02 16 칸 −3~12 % · '전량' 줄의 양극 범위) · (2026-09-29 §2b 쉬운 상자 +1) `test_s2b_plain_box_matches_the_raw` (쉬운 말로 옮긴 수 전부 — 19/120 · 17/24 · 5 · 1 · 11 = 3+3+5 · 구간 · Mn 바닥 10 % 두 자리 · 저전압 최대 25 % · 고전압 NMC811 46–48 % 멈춤 · 71·75 % · 26–29 %p · 수열 · 예시 · G1 0.05 — 와 '인산염을 면한 금속의 94 % 는 황화물' 을 반응식에서 다시 셈) · (2026-09-29 보호율 뜻 +1) `test_protection_is_not_read_as_cathode_sparing` (§3 +1) `test_s3_reactions_loops_and_schematic_match_the_records` (10 반응 표 = cei_formation · 고리 · 교차점 ②⑨ 보간 · 세 행선지 · 모식도 = P 수용상 원자료) · (보호율 뜻) (§9 밖 화면에 '양극을 아끼·아껴진 양극·덜 빠진다·phosphate spares·코팅이 하는 일 가운데 양극' 되살림 음성 · §2b 제목 · §9 새 항목·Fig. 3 캡션·원고 틀 카드의 72 칸·94 % 를 반응식 재계수 도우미 `_tm_escape_to_sulfide` 에 결속)
  (정의되지 않는 열을 0 으로 그리지 않는지 · P/TM 조건이 결속됐는지 · 단조성 게이트가 사후에 안 들어갔는지 ·
  오차 계층이 **예측식 기준**으로 원장과 같은지 · **이 ⏭ 블록이 화면과 같은 수를 말하는지**).
  마지막 것이 이번 리뷰 P2 #3 의 재발방지다 — 종전에는 ⏭ 를 아무것도 안 지키고 있었다.
  **일곱 가지로 깨서 빨간불 확인.**

**⭐ 외부 코드리뷰 라운드 (2026-09-21 심야, 커밋 `ad79ffda1` 대상)**
독립 재계산·실물 변조로 **10 건**이 왔고 **전부 재현됐다**. P1 둘이 내 설계 결함이었다.
- **P1 ① 오차 기준이 틀렸다** — 화면·시험이 식의 오차라면서 `P_taken_by_Nd` 와 뺐다.
  NMC811 4.00 V 가 5.49 ↔ **14.63 %p**. 원장은 처음부터 식 기준이었다 → **화면이 원장과 어긋나 있었다**.
- **P1 ② `_column_k` 의 포화 검사가 공통 k 로 됐다** — 그 행의 자기 k 로 봐야 한다.
  k=3·x=0.20 이면 그 행 예측은 75 % 인데 100 % 곡선을 그렸다. **내 selftest 가 그 입력을 "통과" 로 축복**하고 있었다.
- P2 여덟: 농도 완전성 미검사(행 지우면 승격) · CLEAN 열 결측을 조용히 생략하고 PNG 저장 후 죽음 ·
  캡션 "every comparable column" 이 실제 11/12 · 패널 (c) 상한 0.20 이 0.244·0.288 을 잘라냄 ·
  점선을 전부 혼합비 이동으로 설명(LiMnO₂ 4.5 V 는 Δx ≤ 0.0024) · 고정 문자열 시험 둘 ·
  ⏭ 블록에 철회된 ≤2.5 %p 잔존 · selftest 가 /tmp 하드코딩(Windows 에서 죽음).
- **전부 고쳤다.** selftest 양성 16 · 음성 11 (→ 2차 리뷰 뒤 **17**). 되살린 가드: 빈 패널 선택 · 중복 패널 dedupe · tempdir 정리.

**⭐ 2차 리뷰 — "고친 것이 고쳐졌나" (2026-09-22, 커밋 `8a00827a6` 대상)**
네 변조(k→99 · k→3 · 1.5→20 % · 미정의 열 교체)는 **전부 빨간불** — 10 건은 닫혔다. 그런데 **고치면서 새로 생긴 것 셋 + 잠복 넷**이 나왔고 전부 고쳤다:
- ① `_full_pass` 의 기대 농도를 **자료 합집합**으로 만든 탓에 낯선 농도 **한 행**이 다른 23 열을 조용히 강등시켰다
  (17 → **1**, (c) 제목 "1 of 24", (b) 점 0, PNG 정상 저장). ⇒ 열마다 농도 집합이 같은지 검사하고 다르면 **죽는다** — 조용한 강등도 조용한 승격만큼 나쁘다.
- ② 시험 쪽 쌍둥이 `_prot_counts` 가 P2-4 수정을 안 받아 탈락 행을 지우면 **시험 18 · 생성기 17** 로 갈렸다. ⇒ 전농도통과 판정은 **생성기 함수 한 곳**에서 받는다.
- ③ ⏭ 시험이 철회 문턱(2.5)을 **정확한 굵기 표기 한 가지로만** 금지해, 굵기 없는 재주장은 **통과**하고 `**세 개뿐**` 같은 동의 표기는 **실패**했다. (이 노트에 그 문장을 인용하자 새 검사기가 바로 잡았다 — 이력은 주장 꼴로 적지 않는다.) ⇒ 별표를 벗기고 "≤X %p 로 맞는" 꼴의 모든 주장을 찍어 현행 문턱과 다르면 위반. 검사기를 깨는 음성 시험 동봉.
- ④ (c) 가 `dmax` 로만 축을 잡아 자료가 전부 비교 가능하면 **게이트 선·라벨이 축 밖**으로 나갔다 ⇒ 상한 = max(자료, 게이트×1.3).
- ⑤ CLEAN ⊆ 전농도통과 를 **선언만** 하고 검사 안 해 CLEAN 열의 한 농도가 탈락하면 4 점으로 그렸다 ⇒ `_preflight` 에서 죽인다.
- ⑥ 포화 행의 `k_observed=None` 을 공통 k 로 봐줬다(P1-2 의 반쪽) ⇒ 죽인다 — Nd 인산염이 없으면 k 규칙의 증거가 아니다.
- ⑦ 포화 전 점에 k 가 없으면 "갈린다 `[]`" 라 했다 ⇒ "없다" 로 갈라 말한다.
- 그 밖에: 오차 계산을 `_prot_deviation` 한 곳으로 모았고(오차 계층·⏭ 두 시험이 같은 문턱), 화면 "11 개" 문구를 `len(dev)` 에서 만든다.
  ⚠ 이 diff 밖: LiMnO₂ 4.3 V 는 |Δx| = 0.050423 으로 선 **위** 0.0004 인데 상류 사유 문자열이 `dx=0.050>0.05`(`interface_reactivity_v2.py:1329` 의 `:.3f`) 라 독자가 모순으로 읽는다 — 상류 정밀도 문제, 안 건드렸다.
  ⚠ MP 추론(8a00827a6): Pna2₁ 4 의 배수 논거는 맞지만 **필요조건**이다(어떤 Pna2₁ 구조든 만족). Li₆PS₅Cl "배열이 하나뿐" 은 과하다 — "부분점유를 표현 불가" 까지가 맞는 문장(13 원자 셀에서 Li 6/12 배치는 여럿).

**⛔ 다음 사람용**
- 결과 기록 `cei_protection_allcells_result_2026_09_21.json` 은 **`status: proposed`** 다 — 1저자 판정 전.
- 통과 열 17 개 중 **5 개는 보호율이 정의되지 않는다**(도핑·대조 양쪽에 TM 인산염 없음). 그림은 0 이 아니라 **빈칸**이다.
  식과 견줄 수 있는 것은 **11 개**(LiMnO₂ 3.50 V 는 Nd 인산염이 안 나와 k 가 없다).
  식이 **≤3.1 %p** 로 맞는 열은 **셋뿐**이다(LiCoO₂ 4.30 V · LiNiO₂ 3.50 V · NMC811 3.50 V).
  ⛔ **오차는 예측식 기준이다** — CSV 의 `P_taken_by_Nd` 로 재면 NMC811 4.00 V 가 5.5 %p 로 보이는데
  식 기준은 **14.6 %p** 다. **"17 열 통과" 를 "17 열에서 식이 맞는다" 로 읽지 마라.**
- gabia 에서 돌렸다 — LOBSTER 와 겹치지 않게 **입력/인자 이름으로** 잡았다(`pw.x`·`python3` 같은 공용 이름 금지).

### ⏭-NOW-s. 2026-09-21 저녁 — **CEI 정본 보고서 쇄신 · Li₂S 회신 반박문 · NdP₅O₁₄ 는 이대로**

기계 상태는 ⏭-NOW-r 그대로다 (이 세션에서 재측정하지 않았다 — kgy seed2 담금질·gabia LOBSTER·V100 제외).

**오늘 저녁 끝난 것**
- **CEI 정본 보고서 쇄신** `db/properties/cei_figs/index.html` (1저자 "다 쇄신한다는 느낌으로 재정렬"):
  부제 **"고전압 양극 계면 열화 억제"** · **§0 도입**(Banik(Mo·Zeier) 동의 + 자가반증 onset 표 2.14 → **1.92 V**) ·
  **층 가르기**(open: s0·s2·s2b·s6·s7·sf / 접힘: s1·s3·s4·s5·s8·s8b·s9 + 질문둘 카드 — 요지 한 줄은 접힘 밖) ·
  **Fig 번호 1..8 유일**(보호율 2→3 · 양극별 3→8 — 종전 1,2,2,4,5,6,7,3) · **Fig. 1 2×2 → 1×3**(옛 (c) "×6.58" 패널
  제거 — Li 장부라 철회된 해석을 그림 제목이 광고하고 있었다; 캡션의 취소선 철회문도 걷고 ⛔ 는 읽는 법 상자로) ·
  **§6 10/10**(NdP₅O₁₄ **5.393** 미재현 −0.943 eV · 등록 예측 6.33–6.46 **실패 기록**, 문턱 안 옮김 · 부피 가설 반증) ·
  §9 25 → **28** · 인용위험 **`HZ-cei-gap-ndp5o14-unreproduced`**(CONDITIONAL, 화면 표 행·예측 카드에 data-claim) ·
  시험 8개 추가(`test_interpretation_cards.py`, 일곱 가지로 깨서 빨간불 확인). 생성기 `plot_cei_nd_o_decomposition.py` 는
  이제 **index.html 을 안 덮어쓴다**(참고 조각만) — docstring 에 박았다.
- **Li₂S 검토 회신 반박문** (보낸 파일 `lpscl_smallcell_glass.{vasp,vesta,xyz}`, `D:\QE\10. Li2S\` · repo 밖):
  조성 Li₄PS₄Cl 은 **설계**(0층 hull — Li₃PS₄:LiCl 1:1, Li₂S 는 별상) · packing 아님(1200 K → 1 K/ps NPT 담금질, a 15.46→13.98) ·
  PS₄ 12/12 는 표본 크기 · **밀도 1.62 와 셀 통계는 인정**(우리 경보 −15 %, 원인 미지목, 5 시드 설계). 1저자에게 경어체 회신문 전달.
- **NdP₅O₁₄** — 1저자 "그냥 이대로 가면 되는거야?" → **예.** 남은 건 MP 6.336 의 엔트리·범함수 **조회**(계산 아님).

**⛔ 다음 사람용**
- §6 **G2 산수**(NdCl₃ 4.337 / NdPS₄ 2.264 vs P₂O₅ 5.186 → 등록 문구대로면 "더 좁은 갭 층 추가")는 **결정 원장 미등록**.
  화면에 "판정 미등록 · 인용 금지" 로 박아 뒀다. 등록·비준은 1저자.
- **생성기 드리프트**: `plot_cei_nd_o_decomposition.py` 가 `cei_dual_compat.csv` 의 Li₃PO₄ `mixing_x` 를 빈칸 → **1.0** 으로
  내보낸다(원장·화면은 "x 미실측 · 끝점은 추론"). repo CSV 는 **복사하지 않았다** — 없는 값을 1.0 으로 그리는 경로다. 고칠 것.
- `pending_forbidden_phrases` "축합될수록 갭이 넓어진다" 는 kb 두 문서(open_items · cei_nd_manuscript_framing)에 교육 문장으로
  살아 있다 — 켜려면 그 요소에 `data-claim` 을 먼저 단다.
- ⚠ 리뷰어 에이전트 지적은 이 블록 커밋 뒤 같은 커밋 계열에 반영한다 (미반영이면 아래 줄이 그 목록이다).

**그 뒤 같은 세션에서 더 한 것 (2026-09-21 밤)**
- **Li₂S 계보 판별** — 검토자가 *"P–S σ 0.013 은 300 K 치고 좁다"* 고 지적. repo 안의 원시 36 vs relax 36 으로 갈랐다:
  원시 **0.0451 Å** · relax **0.0127 Å** · 고전 예상 √(kT/k) 0.047–0.055. ⇒ **보낸 파일은 0 K relax 구조**이고
  *"UMA P–S 가 뻣뻣하다"* 는 **기각**. 기록 `lpscl_smallcell_glass_provenance_2026_09_21.json`.
  ⛔ 내가 앞 회신에서 "궤적 최종 프레임" 이라고 **근거 없이 단정했던 것**이 틀렸다.
- **`aimd_jump_stats.py --export_frame`** 신설 — `--export_stage {raw_md,relaxed,time_averaged}` **필수**.
  xyz·vasp 둘 다 stage·t_ps·원본 sha·셀 밖 원자수를 주석에 박는다. selftest 양성 2 · **음성 3**.
  실측: repo 프레임이 **셀 밖 116/120** — 검토자가 본 숫자와 같다(unwrap 좌표).
- **봉인 카드 정정 주석** — `lpscl_li2s_interphase_prereg` 의 *"hull·실측 일치"* 에서 **'실측' 은 실험이 아니다**
  (UMA hull ↔ MP DFT hull 두 계산). 원문은 안 고치고 `⛔_정정_2026_09_21_실측_이라는_말` 로 덧댔다.
- **CEI 자기리뷰 반영** — P0 하나(§3 답 카드가 철회된 6.6 배를 증거로 인용) + P1 열 개. 25 곳.
  ⚠ 리뷰어 지적 중 **하나는 틀렸다** — "Nd 꼴등" 은 원장(`dopant_multiaxis_result` §4) 문구 그대로라 안 고치고 한정만 달았다.

**✅ 1저자 판단 둘 다 닫혔다 (2026-09-21 저녁 · "ㄱㄱ")**
- **"24 칸" 의 분모 — 출처를 찾았다.** 선행 지표 `cei_tm_fate_2026_09_17.json` 의 (양극,전압) 격자가
  **4 × 6 = 24** 이고, 그 수가 산문으로 옮겨와 **다른 표의 분모**가 돼 있었다. 실제 표는
  `cei_nd_protection_curve.csv` **34 행**(통과 22 · 탈락 12 · 열 7). 화면 5 곳을 CSV 수로 바꾸고
  §2b 에 정정 상자를 실었다. **탈락 12 와 "전 농도 통과 열 둘" 은 불변** — 바뀐 건 분모 하나다.
  원장에는 `⛔_정정_2026_09_21_24_칸_의_분모` 로 덧댔다(원문 보존).
- **제목** — "Nd 는 인산염 싱크다" → **"Nd 는 P 를 선점한다"** (탭 `Nd Intercepts Phosphorus`).
  옛 제목이 §3 철회문(*"NdPO₄ 가 Li₃PO₄ 보다 깊은 싱크"*, +1.5035 eV/P 양수)의 축약으로 읽혔다.
  ⚠ 기계 경로(`decisions.json` 의 `scope: cei.phosphate_sink` 등)는 **안 바꿨다**.
- 시험 3 개 추가. ⚠ 그중 하나는 **첫 판이 헛것을 쟀다** — `\b7\b` 같은 맨 숫자는 페이지 어디에나 있어
  열 수를 지워도 통과했다(break-verify 에서 잡음). 문맥에 묶어 다시 썼고 네 가지로 깨서 확인했다.

**다음 (순서)** — ⏭-NOW-r 의 1~3 그대로: 소셀 seed2 첫 실측 → 카드 견적 갱신 → seed3–5 · v42 회신 대기 · lpsocl C-gates.

### ⏭-NOW-r. 2026-09-21 오후 — **v42 발송 준비 끝 · 소셀 재개조건 ① 이 ② G-B7 에 들어갔다 · V100 NFS 함정**

| 기계 | 지금 |
|---|---|
| **V100** | ⛔⛔ **이 캠페인에서 뺀다 — uma env 가 깨졌다.** DEM 이 같은 env 를 공유하는데 오늘 15:45 pip 이 돌아 cu12 payload(nccl·nvshmem·cusparseLt)를 지우고 cu13 으로 갈아엎다 멈췄다 (mtime 확정 · `kb/platforms/v100_uma_setup_2026_09_14.md` 함정 ⑧). 복구 불가(nvshmem 이 kgy 에도 없고 인터넷 차단 · 대안 env 없음). ✅ G-B7 18 사건은 **삭제 직전 15:29 에 끝나** 살았고 원자료는 repo 로 회수 완료 |
| **kgy** | 🟢 lpsocl s6 + cascade v6 **+ 소셀 유리 담금질 seed2 (17:06 발사 · turbo · `~/work/runs/lpscl_smallcell_2026_09_16/A/seed2`)**. ⚠ GPU util 100 % 3-way 공유라 15 h 견적은 늘어난다 — 첫 시드 실측으로 카드 견적을 갈아끼운다 || **kgy** | 🟢 lpsocl s6/T800 재시작 (14:1x · 세 번 실패 뒤 — 아래) + cascade v6 40런. GPU 공유 |
| **gabia** | 🟢 LOBSTER nscf 3차 (PID 3003581 · 13:57 · 15:38 에 1/4 k-점 진행 중) · ETA 09-23 낮. ⏸ **탄성(modelc_2x) 재개는 그 뒤** — GPU 는 비었지만 호스트 available **15 GB** (LOBSTER 40 GB) 에 pw.x 는 >23.8 GB 요구 → OOM 킬러가 LOBSTER 를 잡는다. 러너에 F 선행조건(nstep 200 · trust_radius_max 0.05 · 23_p 재실행 · 완료판정 `bfgs converged`) + 호스트 RAM 가드 넣음 (`793bc03b7`) — 같은 명령으로 재개하면 된다 |

**오늘 오후 끝난 것**
- **SDCP C-12 v42** — 러너 승계(`SKIP_COMPLETE=1` + `CONTINUE_FROM`) · 19잡 입력 v41 과 바이트 동일 ·
  실물 7잡 픽스처 e2e(승계 7·건너뜀 7·nzmag 2 가 승계된 부모 기하로 실행) · 자체리뷰 17항목
  `runs/sdcp_c12_2026_08_30/SELF_REVIEW_v42.md`. 산출물 커밋 `91bdffb35` (zip `9a3976b8b13a…` · IDENTITY · SEND_MAIL).
  ⚠ 첫 렌더는 v40→v41 배너("지우고·멈추고 알려 주십시오")를 그대로 달고 나갈 뻔했다 — 승계 메일은
  **반대 지시**라 렌더러에 `_banner(continuation)` 분기 (`d5d4414e9`). **발송은 1저자.**
  남은 위험: mirae 가 습관대로 §2(처음부터)로 돌리는 것 · `CONTINUE_FROM` 경로가 로그 추정.
- **소셀 합집합 규칙 정정** (`846a2e02e`): 원시 끝점 쌍을 공유하는 사건은 **둘 다** 버린다 (lag 간 겹침은
  구조적으로 0 — 끝점이 (t, t+lag) 라 lag 이 다르면 sha 가 같을 수 없다). 24 → **18**.
- **Li₂S 셀수렴 P1 입력 경로** — `build_neb_inputs.py --scf_probe` (`d81284cc0`). 4×4×4 = 191 원자 · k 2 2 2 ·
  λ₁ 16.04 Å. ⏳ **실측은 아직** — 카드가 kgy 지정인데 kgy GPU 가 MD 로 차 있고, gabia 는 사유가 낡음. 기계 결정 대기.

**⛔ 오늘 밟은 것 (다음 사람용)**
- **lpsocl s6 재시작 세 번 실패**: ① 붙여넣기 훼손 → 한 줄로 · ② `REPO` 기본값 틀림 → `REPO=$HOME/lldvar` ·
  ③ 맨 `python3` 가 `(base)` 로 풀려 `ModuleNotFoundError: ase` (2 분 뒤 traceback). 러너에 `PY=` + import
  사전검사 (`42338fbea`) — 던지기 **전에** 막는다.
- **V100 에서 UMA 가 안 뜨는 것처럼 보인 것**: conda env 가 **NFS** 위(`$STORE/opt/miniforge3/envs/uma`)라
  import 가 파일 개수당 왕복 지연으로 10 분+ (매핑 25 → 1163 파일 / 7.6 분). 두 번을 2·5 분에 죽였다.
  판별은 `read_bytes` 가 아니라 **`rchar`·`/proc/<pid>/maps` 의 NFS 파일 수** (문서 정정 `b9c637c0e`).
  체크포인트는 kgy 에서 scp (11 MB/s) 로 로컬 사본 · 실행은 `env LD_LIBRARY_PATH=$CONDA_PREFIX/lib HF_HUB_OFFLINE=1 $CONDA_PREFIX/bin/python -u`.
- ⛔ `for x in $(pgrep -f disorder_ensemble_diffusion); do kill $x; done` 으로 **lpsocl s6/T800 을 43 % 에서 죽였다**
  (cascade 를 잡으려던 것). CLAUDE.md 금지 이름에 스크립트 이름 추가. 잡은 `--out_root` 로 가른다.

**다음 (순서)**
1. ⭐ **소셀 유리 MD 카드 `proposed` — 1저자 비준 대기.** `lpscl_smallcell_glass_md_estimand_2026_09_21.json` ·
   결정 `D-2026-09-21-lpscl-smallcell-glass-md`. **400/465/550 K · 120 원자 1×1×1 · 독립담금질 5 시드 · 400 ps · default 모드** ·
   보고량은 **N_pass/15 와 Ea 시드 IQR**(절대값 아님 — 대조가 없다. 대조 = Phase B 별도 카드).
   **파일럿 2런 먼저**: 400 K(노화 · 전·후반 D 2배 이내) · 550 K(감김 · MSD < 48.88 Å²). 둘 다 통과해야 본 15런.
   기계 **V100**(유휴 · 긴 MD 는 NFS 판단이 맞는 워크로드) · 총상한 **180 GPU-h** · 견적 ≈137 h.
   ⚠ V100 은 대여 기계다(09-14 소멸 이력) — 시드마다 결과를 $STORE 로 복사한다.
   ⚠ modelc 9런은 turbo 라 **같은 표에 못 놓는다**(V100 은 Volta 라 turbo 불가) — Phase B 도 전부 새로 돈다.
2. ✅ 소셀 재개조건 ① **소진 확정**(1저자 2026-09-21 · 사후 비준 · 결정 active) + `/li2s` 에 **NEB 가지 절 신설**(마감 0/9 · ① 라운드 0/18 · 재개조건 소진/열림). 종전 화면은 사다리 옆 한 줄로 *"9/9 생존 → 다음은 UMA-NEB"* 라 3 일 낡아 있었다. 남는 재개조건 ②·④ 뿐 — 둘 다 새 선언이 필요하고 지금 열 이유 없음.
2. ✅ v42 메일 **발송됨 (2026-09-21 오후)** → mirae 회신 대기. 기대: `✓ 승계 <잡>` 7줄 · nzmag 2 + vacconv 3 실행 · 1단계 통과 → 2단계 7.
3. lpsocl 15/15 → C1/C2 → C3 → A/B/C (⚠ run-mode 미기록 시드 하나 먼저 해소).
4. Li₂S 4×4×4 P1: 기계 정하면 `--scf_probe` 입력 → 단일 SCF 3 iteration → peak VRAM·벽시계 → 카드 §3 기입.

---

### ⏭-NOW-q. 2026-09-21 낮 — **셋 다 다시 섰다. 그리고 cascade 가 v5 로 23 h 헛돌았다.**

| 기계 | 지금 |
|---|---|
| **gabia** | 🟢 **LOBSTER nscf 3차 발사 13:57** (PID 3003581). 게이트 전수 통과 — 전하밀도 101 MB(09-19 SCF) · k `2 2 1 0 0 0`(비준값) · available **55 GB** · pw.x 0. ETA **≈47 h → 09-23 낮**. ⚠ 20 h 씩 출력 0 바이트가 정상이다(nscf 는 k-점이 끝나야 쓴다) |
| **kgy** | 🟢 **cascade v6 진짜 발사 13:55** — out_root `~/work/runs/cascade_v6_40run_0921` · code_id `8e138ba1` · 남은 **41 런**(속도시험 1 + 40) · 상한 320 GPU-h |
| **V100** | 소셀 재개조건 ① — 궤적 회수·census 대기 (⏭-NOW-p 아래 그대로) |

**⛔⛔ 사고: cascade 가 v5 계획으로 23 h · 21.73 GPU-h 를 태웠다**

- `~/work/runs/cascade_v6/` 는 **이름만 v6 이고 내용은 v5** 다 (30 런 · 5 구조 · 3 온도).
  **지우지 않는다**(증거). 진짜 v6 는 `cascade_v6_40run_0921/` 이다.
- 원인은 **kgy 가 pull 을 안 한 채 발사**했고, 내가 준 **발사 블록에 계획 게이트가 없었다**.
  감시 블록에는 넣어 놓고 정작 던질 때 안 넣었다.
- 두 번째 원인: 내가 준 확인 명령 `grep -c "P2_Al2S3_J" run_eprime_pilot.py` 가 **틀렸다.**
  v6 는 부모 이름을 코드에 안 박고 `cascade_v6_parents_2026_09_19.json` 에서 읽는다
  (`load_roster`) — grep 은 영원히 0 이다.
- 세 번째: `run_eprime_pilot.py` **docstring 이 7 일째 v5 를 설명**하고 있었다(코드는 v6).
  2026-09-21 에 고쳤다(커밋 8e138ba1).

**⇒ 계획 확인은 grep 이 아니라 계획을 만들어 보는 것이다**
```
cd ~/lldvar && python3 -c "
import sys; sys.path.insert(0,'tools/doping')
import run_eprime_pilot as R
from collections import Counter
print('MD', len(R.MD_STRUCTURES), R.TEMPS, R.SEEDS, R.TOTAL_CAP_GPU_H)
print(dict(Counter(s['stage'] for s in R.build_plan('/tmp/x'))))"
```
나와야 하는 줄: `MD 20 (600,) (1, 2) 320.0` · `{'prep': 21, 'md_perf': 1, 'md': 40}`
⭐ watch 화면의 **`완료 스텝 N/M`** 도 지표다 — M = `구조수 + 11`. v5 때 **24/16**(분자>분모)이
어긋남의 흔적이었고, v6 는 **1/32** 로 맞는다.

**⏳ 남은 것**
- 21.73 GPU-h 를 어느 예산에 다는가 — v6 상한 320 과 **별개**로 기록한다(다른 캠페인이다)
- LOBSTER 끝나면 `D-2026-09-18-nd-icohp-kmesh` **enforcement ④** — k-탐침 SCF 1 개
- 1~9 / 10~19 분할(논문 vs revision)이 **repo 에 없다** — 1저자는 db 에 있다고 했는데 grep 0.
  ⚠ 그 분할대로면 vacconv(10–12)가 revision 인데, **vacuum_convergence 는 Figure 2e 의 hard gate** 다
  (`|D(c2) − D(c1)| ≤ 0.005 eV`, 실패시 Figure 2e 제거). 분할과 게이트가 어긋난다 — 밤 미팅 안건

---

### ⏭-NOW-p. 2026-09-20 밤 — **LOBSTER nscf 가 두 번 끊겼다. NdP5O14 갭이 끝나야 다시 던진다.**

> 1저자 2026-09-20: *"그래 이거 끝나고 하자"* — **이거 = `/data/work/runs/cei_gap/NdP5O14*/03_nscf_gap`**.
> 그게 끝나고 호스트 메모리가 풀려야 LOBSTER 를 올릴 수 있다.

| | |
|---|---|
| **막는 것** | **호스트 메모리.** LOBSTER nscf 요구 `Estimated total dynamical RAM > **39.68 GB**` vs 실측 `available` **32 GB** (21:00, NdP5O14 갭이 GPU+호스트를 쓰는 중). ⛔ 7.7 GB 모자란다 |
| **선행** | NdP5O14 `03_nscf_gap` 완주 (`JOB DONE` 확인) |
| **판단 대기** | **Γ-only 로 갈 것인가** — 아래 §3 |

**실측 (전부 `/proc`·출력에서 확인한 것)**

- **경로**: `/data/work/runs/nd_ppswap_2026_09_16/lobster_frozen4f` · `lobster_nscf.in`
- **입력 규모**: nat 120 · ecutwfc 70 / ecutrho 560 · **nbnd 920** · `nosym` · K_POINTS `2 2 1 0 0 0` → **k-점 4**
- **원가**: SCF **10h33m**(완주) · nscf **k-점 1 개에 23.6 h**(`total cpu time 84924.5 secs`)
  ⇒ 4 k-점 = **≈47 h**
- **1 차 종료 (09-20 13:46)**: `Computing kpt #: 2 of 2` 찍고 끊김.
  `JOB DONE` 없음 · QE 오류 없음 · **dmesg OOM 기록 없음**(4월·7월 것뿐) · 내 대기 스크립트도 아님
  (NdP5O14 는 **19:47** 시작 = 6 h 뒤). ⇒ **원인 미상.**
  ⛔ `.save/` 가 전부 09-19(SCF) 자다 — **nscf 산출물이 안 나왔다. LOBSTER 가 먹을 게 없다.**
- **2 차 시도 (09-20 20:57)**: `setsid nohup` 으로 재던짐. 8 랭크 `Rl` 로 붙었으나
  ⛔ **`Threads/MPI process: 20`** (8 랭크 × 20 = **160 스레드 / 물리 20 코어**, 8× 과다구독) ·
  ⛔ **메모리 부족**(위) ⇒ **중단 결정.**

**⛔ 내가 만든 손실 하나** — 2 차 시도를 `2> lobster_nscf.err` 로 던져서 **1 차의 stderr 를 덮어썼다.**
어제 끊긴 단서가 거기 있었을 수 있고 이제 없다. ⇒ 다음부터 **`2>>`(append)** 로 간다.

**3. 재시작 전에 정할 것 — Γ-only 로 갈 것인가 (1저자 판단)**

| | A. 2×2×1 그대로 | B. Γ-only |
|---|---|---|
| k-점 | 4 | **1** |
| 벽시계 | ≈47 h | **≈12 h** |
| 위험 노출 | 47 h 를 두 번 잃었다 | **1/4** |
| 대가 | — | ⚠ **ICOHP 가 k-샘플링에 딸린다 — 방법 변경이다** |

- `nbnd=920` 은 **깎을 수 없다** — `build_lobster_nd.py:100` 이 LCAO 기저 함수 수(≈867)에서
  유도한다(`int(nbf*1.05)+10`). LOBSTER 가 기저 수 이상의 밴드를 요구한다.
- **k-점 병렬화(`-nk`)로는 총 일이 안 준다** — 어떻게 쪼개도 47 h (한 k-점 × 4).
  **유일한 레버가 k-점 수 자체**다.
- ⇒ B 로 가면 **개정 기록이 먼저**다 (보고량 눈금 변경).

**4. 재시작 블록 (갭 끝난 뒤 · 메모리 게이트 포함)**

```
W=/data/work/runs/nd_ppswap_2026_09_16/lobster_frozen4f; cd $W
free -g | awk 'NR==2{if($7<45){print "⛔ available "$7" GB < 45 — 던지지 마라"; exit 1} else print "✓ "$7" GB"}' || exit 1
OMP_NUM_THREADS=1 setsid nohup mpirun --allow-run-as-root --bind-to none \
  -x OMP_NUM_THREADS=1 -np 8 \
  /data/apps/qe-7.4.1-cpu/PW/src/pw.x -nk 2 -inp lobster_nscf.in \
  > lobster_nscf.out 2>> lobster_nscf.err < /dev/null &
sleep 60; grep -aE "Parallel version|Threads/MPI|Estimated (max|total)" $W/lobster_nscf.out | head -4
```
나와야 하는 줄: `running on **8** processor cores` · `Threads/MPI process: **1**`

⛔ **죽일 때는 `pkill -f "lobster_nscf.in"`** — `pw.x` 로는 절대 안 된다 (2026-09-19 에 그걸로
NdP5O14 vc-relax 를 같이 죽였다).

---

### ⏭-NOW-o. 2026-09-19 오후 — **cascade v6 가 실행 직전까지 왔다. 막는 것은 숫자 하나.**

| | |
|---|---|
| **막는 것** | **총상한 GPU-h 하나.** 카드 §6 이 비어 있고 *"빈 채로는 배치를 시작하지 않는다"*. ⛔ V100→3090 환산을 추정으로 때우지 않는다 — 추정이 곧 상한이 된다 |
| **절차** | ① kgy 에서 H0 600 K **1 런**(소상한) → ② 실측 × 40 + 준비 21 → ③ 1저자 총상한 기입 → 카드 `ratified` → ④ 배치 40 런 |
| **선행** | kgy 에 `lpsocl_box331_400ps` **4 런**이 남았다. kgy 는 QE 와 GPU 를 공유하니 **그게 끝난 뒤** 시작한다 |

**오늘 끝난 것**
- **부모 배열 10 개 완성** — A·B 승계 + C~J 신규 8 (seed 3~10). 빌더 명령을 A·B 의
  `compound_summary.json` 에서 복원해 인자를 한 글자도 안 바꿨다.
  전수 검증 **5/5**(조성·자리지도 digest·배열 고유성·distinct-parent·P1↔P2 자리).
  기록 `db/properties/cascade_v6_parents_2026_09_19.json` (sha256 20 개).
- **기계 kgy 확정** — V100 컨테이너가 2026-09-14 에 **한 번 소멸한 이력**(이 파일 1165 줄)이
  근거다. 40 런 · 연속 수일을 대여 기계에 안 얹는다. 카드 **§2b** 신설: 바뀌는 것이
  부모 수 **와** 기계 **둘**임을 명시 · kgy 에서도 **default**(turbo 안 켠다) ·
  **섞지 않는다**(kgy·default 는 제3 조합) · 견적 132 GPU-h 는 **V100 숫자라 무효**.
- **화면에 카드 계보** — 1저자 *"12/13 처럼 혼동하는 일 없게"*. 09-12 에 카드 셋 · 09-13 에
  둘인데 화면이 어느 게 지금 것인지 말하지 않았다. `data.cascade_card_lineage()` +
  `/cascade` 밴드. **★말단은 그래프 사실이지 유효 판정이 아니다**(말단인데 `proposed` —
  v6 가 그 상태)를 **화면 텍스트로** 적었다. 시험 3(음성 2) → 33 통과, **셋 다 깨서 빨간불 확인**.

**⚠ 다음 사람이 알아야 할 것**
- **Al 자리가 부모끼리 겹친다** — (93,145) A·D·H · (88,140) E·I. 고유값 10 중 **7 종**.
  `--method spread` 가 결정론적 후보 집합에서 고르기 때문. **그대로 쓴다**(고르면 편향)
  지만 부모 간 SE 가 그만큼 **낙관적**일 수 있다. 미결로 끝나면 이 줄이 근거다.
- **v5 의 30 런은 재활용 못 한다** (궤적 미저장 → 자격 판정 불가). v6 는 전부 새로 돈다.
- **계산은 아직 0 건이다.** 구조만 만들었다.

**딴 기계 상황** — gabia: LOBSTER nscf(k점 2 중 1 째, 8 랭크) + NdP5O14 체인이 tmux
`ndp5o14` 에서 **LOBSTER 종료를 기다렸다가 자동 시작**하도록 예약돼 있다
(`kill -0 <pid>` 대기 — `pgrep -f "lobster_nscf.in"` 은 **자기 자신을 잡아** 영원히 안 깨어난다.
같은 실수 반복 금지). NdP5O14 vc-relax 는 16:37 수렴 · 스플라이스 완료(셀 8.914/9.156/13.180).


### ⏭-NOW-n. 2026-09-18 밤 — **Nd 논지가 무너졌다가 더 단단하게 다시 섰다**

> 같은 날 뒤 블록이다(앞은 ⏭-NOW-m). 한 줄 요약: **Δ 반응에너지 축을 버리고 산물 축으로 옮겼다.**

**① 🔴 §1 Fig. 1 의 주장이 Li 장부였다 — Li-맞춤 대조군으로 확인**
화면 §1 이 *"O 는 전압에 평평, Nd 는 6.6 배 급등, 고전압은 Nd 가 주역"* 이라 적었다.
grand potential 은 **dΦ/dV = +N_Li** 라 Li 를 덜 든 조성이 전압과 함께 유리해 *보인다*.
Nd³⁺↔3Li⁺ 는 f.u. 당 Li 0.6 을 뺀다. **전하중성을 포기한 Li-맞춤 무-Nd 대조군**을 넣으니
Nd 항이 **−50.8 meV/atom**(4.5 V)로 **부호가 뒤집혔다**. ΔN_Li = 0 인 O 치환만 평평(−5.5 meV/V).
· ⚠ 화면 §9 가 *"전하중성 때문에 이 설계로는 못 뗀다"* 고 이미 적어 놨었다 — **그걸 뗀 것**이다.
· 철회: 리드 · Fig. 1 캡션 (c) · R4 · §2 "P₂S₇ 0 %". **원문은 `<s>` 로 남기고 ⛔ 를 텍스트 노드로 붙였다**
  (CSS content 로 그리면 복사·인쇄·추출에 안 나간다 — 화면 규율).

**② ⭐ 새 주논지 — Nd 가 P 를 가로채 양극 TM 소모를 막는다**
`cei_tm_fate_2026_09_17.json` 이 계산해 놓고 그림으로 안 올린 지표가 답이었다.
**예측식을 곡선보다 먼저 세웠다** — x = 0.02·0.20 두 점만 보고 NdP₅O₁₄ 화학식(P/Nd = 5)에서
`보호율 = min(1, k·x/(1−x))` 를 유도한 뒤 0.05·0.10·0.15 를 돌렸다. 맞춘 매개변수 **0 개**:

    LiCoO2 4.30V  10.3/10.2 · 26.6/26.3 · 55.9/55.6 · 88.4/88.2 · 100/100   (k=5, NdP5O14)
    LiNiO2 3.50V   7.2/ 8.2 · 20.9/21.0 · 45.1/44.4 · 71.4/70.6 · 100/100   (k=4, LiNd(PO3)4)

**k 는 §1 패널 (d) 의 상 사다리다.** 전압이 오를수록 hull 이 더 축합된 Nd 인산염을 골라
Nd 하나의 수용력이 커진다(1→4→5) — **필요해지는 구간에서.** (d)는 장식이 아니라 계수다.
· 게이트를 **코드에** 넣었다: |Δmixing_x| ≤ 0.05(분모가 같은 양인가) · 티오인산염 무효 · 끝점.
  24 칸 중 다섯 점 전부 통과한 열은 **정확히 둘**, 양극마다 하나씩. 탈락 12 행도 CSV 에 남긴다.
· 1저자 조성 x=0.02 → 보호 **10.3 %**, 조성식 Li 5.40 → 5.44. P 치환은 전 구간 Li 를 **늘린다**.

**③ 🔴 자가반증 — 산화창은 넓어지지 않는다 (원장에 이미 있었다)**
`cei_esw_Li_2026_09_16.json`: comp1·modelc·lpsocl 전부 **2.14 V** 인데 **modelc_nd 는 1.92 V**.
**Nd 는 창을 0.22 V 좁힌다.** ⇒ 원고 문구를 **"고전압 양극 계면 열화 억제"** 로 바꿔야 한다
("안정성" 을 창으로 읽으면 우리 데이터가 반증). Banik 2022(**Yifei Mo**·**Zeier**)가
*"치환으로는 산화 안정성 못 바꾼다, 코팅이 필요하다"* 로 닫아 놨다 — **동의하면 도입부가 된다.**
· 확정안: `kb/syntheses/cei_nd_manuscript_framing_2026_09_18.md` (반론 8 개 포함, **1저자 승인 대기**)

**④ ⭐ 걱정했던 게 호재로 뒤집혔다 — 양면 호환성**
§7 dual-compat 10 종에 **무도핑 고전압 산물(CoP₄O₁₁·Ni(PO₃)₂)이 하나도 없었다.**
채워 보니 NdP₅O₁₄ **−0.0790** vs CoP₄O₁₁ **−0.1334** · Ni(PO₃)₂ **−0.1270** —
**Nd 산물이 덜 반응한다**(유의폭의 4.8~5.4 배). 무도핑 TM 인산염은 전해질에 환원돼
TM 을 황화물로 **한 번 더** 뺏긴다(CoP₄O₁₁ → CoPS + CoS₂). ⚠ Mn 계는 예외.

**⑤ 도구 셋 — 전부 "조용히 틀린 경로"**
· `interface_reactivity_v2.py` 끝점 게이트가 **x 가 없으면 `False`** 를 돌려줬다. 실측 **7/144 칸**을
  놓치고 있었고 gabia 판은 게이트가 아예 **없었다**(2026-08-19 판). → 반응식 좌변 종 수로 폴백,
  못 읽으면 `None`(모름). `c26ce5152`
· `run_sei_dft.sh` 머리말 *"계가 3–32 원자라 메모리 문제 없다"* 가 **거짓**이 돼 있었다
  (NdP₅O₁₄ **80 원자**). 그날 gabia MemAvailable 은 **2.2 GB**. → fail-closed 프리플라이트. `320fb6895`
· `bvse_standalone.py` 에 .xyz 입력. **그리고 내가 쓴 시험이 헛것을 쟀다** — 회전 fixture 가
  이미 CIF 관례 행렬이라 `return L` 로 깨도 통과했다. fixture 가 회전됐다는 것 자체를 시험에 넣었다. `1ce28a1f6`

**⑥ 지금 돌고 있는 것 (02:13 실측)**
· `NdP5O14` vc-relax (80 원자, SCF 1회) — **결과 보기 전 예측 갭 6.33~6.46 eV**
  (MP 6.336 + 8 종 재현 편차 +0.053). 나오면 10 종 중 최대이고 "축합될수록 갭이 넓어진다" 가 닫힌다.
· `Nd3PO7` vc-relax (66 원자, SCF 6회) · LOBSTER SCF iteration 1 (01:48 이후 무갱신 — 다음에 또 같으면 볼 것)

**⑦ 다음에 할 것**
1. **NdP₅O₁₄ 갭**이 예측 창(6.33~6.46) 안인지. 벗어나면 8 종이 맞은 재현이 이 상에서만 깨진 것이니 논지에 쓰기 전에 원인을 본다.
2. **원고 문구·그림 순서 1저자 승인** — `kb/syntheses/cei_nd_manuscript_framing_2026_09_18.md`.
   새 순서: Fig.1 P 포획 곡선 · Fig.2 상 사다리+갭 · Fig.3 양면 호환성 · 옛 Fig.1(a)(c)는 SI.
3. **webapp 최종본** — 빈 절(§6 갭 결과) 닫고 새 논지 순서로 재구성.
4. ⚠ **안 한 것**: argyrodite CEI 문헌 정밀 훑기(novelty ①이 여기 달렸는데 1저자가 이번엔 뺐다) ·
   **Nd 계 이온전도도**(BVSE 시작했다가 `bvse_nd_doping_2026_09_18.json` status **paused**;
   Nd/O 를 못 갈랐다 — 선행 CSV 가 O 단독으로도 채널 3.32 → 4.74 % 를 보인다).
   둘 다 심사에서 물어올 축이다.

### ⏭-NOW-m. 2026-09-18 — **소셀 NEB 가 열렸다 · 조용한 기본값 세 개를 뽑았다 · G1 기록을 화면에 실었다**

> 오늘 하루치다. **던지기 직전 grep 하나가 캠페인 하나를 살렸다** — 그 얘기부터.

**① 🔴 LOBSTER 를 k = 2 2 1 로 던질 뻔했다 (카드는 6 6 1)**
`build_lobster_paw_inputs.py` 의 `--kpoints` **기본값이 `"2 2 1 0 0 0"`** 이었고 아무도 안 줬다.
빌더 요약이 셀 출처·부피·nbnd·basis 는 다 찍으면서 **k 만 안 찍어서** 화면상 정상이었다.
K_POINTS 를 따로 grep 해서 잡았다. 그대로 돌았으면 PP 와 k 가 같이 바뀌어 **8.5배의 원인을 못 가른다.**
· 고침: 기본값 제거·required·요약에 출력 (`4cc3a5e07`). **형제 도구 둘에도 같은 줄이 있었다**
  (`build_elastic_strain_inputs.py`·`build_v0_relax_input.py`) → 전수로 제거하고 호출부 4곳에
  같은 값을 **명시**했다(거동 불변, `a3d5dcc7a`). 2026-06-04 timelog 가 이미 "나중에 고칠 것" 으로
  적어둔 그 버그다.
· ⚠ **남은 질문**: b2o3 elastic 결과(`kb/results/b2o3_elastic_analysis_2026_07_03.md`)는 k=2 2 1 로
  돌았는데 그 셀에 적정했는지 **확인 안 했다**. 이제 스크립트에 값이 보인다.

**② k-메시 결정 — 6월 LOBSTER 런이 gabia 에 없다**
카드 §4 의 근거 *"6월 ICOHP 는 k661"* 을 실물로 확인하려 했으나 **6월 Nd LOBSTER 런 자체가 없다**
(ICOHPLIST·lobsterin·lobsterout 을 /data/work·/root 전수 검색; 실재 LOBSTER 런 넷은 전부 2 2 x).
repo 사본에는 lobsterout 이 없어 k 를 읽을 수도 없다. **'못 찾음' 이지 '없음' 이 아니다 — KISTI 는 안 봤다.**
⇒ `D-2026-09-18-nd-icohp-kmesh` **active**(1저자 비준): **k = 2 2 1**, 9월 n5fu 와 맞춘다.
6월↔우리 k 일치는 **미상으로 선언**하고 ICOHP 판정문에 한계로 적는다.
· 감사: `db/properties/nd_icohp_k_mesh_audit_2026_09_18.json` · 카드 §4 에 정정 추가(원문 보존)

**③ Nd PP-swap vc-relax 판정 — V0 통과, 그런데 기준선이 DFT 가 아니다**
ΔV/V = **−0.1524 %** (문턱 2 %) → EOS 재개 불필요로 **제안**. 셀 **모양**도 지켜졌다
(길이 0.27 % · 각 0.10° 안, 감소는 거의 전부 c 축 수축).
⛔ **6월 V0 는 UMA-s-1p1 BM3 champion 이지 DFT V0 가 아니다** (`eos.json` v7_DFT 는 여전히 `pending`).
이 한정 없이 −0.15 % 를 인용하면 안 된다. · `nd_ppswap_vcrelax_result_2026_09_18.json`
· **argyrodite 판정**(1저자 질문): 네 조건 다 충족 → `argyrodite-type framework`.
  ⛔ `F-43m` 아님(P1) · PS₄ 8/10 만 pristine(2개는 oxythiophosphate) · S/Cl 4a·4d 혼합은 **표지**다.

**④ 소셀 NEB — §0 의 셋이 채워져 계산 금지가 풀렸다**
`D-2026-09-18-lpscl-smallcell-neb-estimand` **active**. §0b(경로 선택·집계) 비준 —
모집단은 **문턱이 고른다**(사람이 N 을 안 고른다) · 최대변위 내림차순 ·
끝점 게이트 **A ≥ 1.0 Å · B(비-Li RMSD) ≤ 0.5 Å** · 전부 기각이면 분포 안 내고 정지 ·
집계는 중앙값+Q1/Q3, **최저값 금지**, N<3 이면 나열, **Ea 번역 금지**.
· 후보 **9 건** 확정(`neb_candidates_2026_09_18.json`) — 도구 기록에 `truncated=false`,
  `taken == n_total == 9`. 이미지보정 0/9.
· 끝점 게이트 **9/9 생존**(UMA 탐침, `endpoint_gate_2026_09_18.json`) —
  🔴 **내 예상("대부분 기각")이 틀렸다.** 50 ps 순변위 0 은 *"영구 이사"*, 게이트 A 는
  *"그 순간 다른 골짜기"* — 다른 질문이다. Li 가 넘어갔다가 **돌아온** 것이다.
  ⇒ 장벽을 잴 대상이 9 건 있고, 그것은 **가역 나들이의 장벽**이지 순수송 장벽이 아니다.
· ⚠ 골격 RMSD 가 **0 이 아니다**(0.158–0.274) ⇒ NEB 장벽에 **Li 이동 + 골격 이완이 섞인다**.
  ev01 의 단일 원자 최대는 **0.6163 Å** 로 RMSD 문턱이 안 잡는 종류다.

**⏭ 바로 다음 (순서대로)**
1. 🔴 **ⓑ 카드(장벽)의 허용 서술을 UMA-NEB *전에* 봉인한다.** 부모 카드는 "ⓐ 통과 뒤" 라고
   적었지만 **ⓐ 는 UMA-NEB 산물(안장 부근 이미지)을 필요로 한다** — 그 순서대로면 장벽을
   본 뒤에 서술을 쓰게 된다. 카드보다 엄격하게 간다. (§0b-③ 집계는 이미 봉인됨)
2. UMA-NEB 9 건 → 안장 부근 이미지 → QE 단일점 → ⓐ 게이트(G-N1 수렴 · G-N2 F_RMSE ≤ 0.15)
3. kgy 의 `endpoint_gate_uma.json` 을 repo 로 회수 — §2 표의 `non_li_max_A` 열이 **미완**이다
   (ev01 만 있다. '없음' 이 아니라 '아직 안 옮김')
4. LOBSTER 끝나면 **ICOHP C1/C2/C3 판정** (`Nd79` Nd–S: |ICOHP|>2.0 → PP 가 원인, 6월 영구
   비인용 / <1.0 → 9월 −4.080 의심 / 사이면 미판정). + 사전등록된 **k-탐침**
   (k 만 바꾼 SCF 1개, |ΔE|/atom ≤ 1 meV)

**진행 중 (실측)**
· gabia: LOBSTER SCF — 22:13 시작, `Estimated max dynamical RAM > **27.18 GB**`(하한),
  FFT `(100,100,1000)` · 3.62 M G-vector. CPU=경과·GPU 100 % 로 **정상 작동 확인**.
  ⚠ NSCF 는 더 크다. NdPS₄(9.7 GB)가 같은 카드에 있다 — 끝나면 여유가 생긴다.
· kgy: lpsocl 시드연장 6 런 (~95 h)

**오늘 고친 도구 (전부 selftest + 깨보기 확인)**
· `watch_gap_nscf.sh` — ICOHP 집계가 **6월 값을 반으로** 읽고 있었다 (헤더 2줄 · 스핀 열 2개를
  `$(NF)` 가 spin2 만 집음). 우리 frozen-4f 는 **비분극**이라 온값 → 2배 어긋난 비교가 될 뻔했다.
  자리별 Nd–S + C1/C2/C3 판정(문턱은 **카드에서 읽는다**)을 붙였다.
· `aimd_jump_stats.py` — `--hop_events_all`(문턱이 N 을 고른다) · 케이지 0개 궤적에서
  **처리 안 된 채 죽던** `argmin of empty` 수정(이제 건너뛴다고 **말한다**, 0 으로 안 그린다)
· `melt_quench_uma.py` — `--endpoint_gate`. ⚠ 본문의 `_today()` 가 **9 건을 다 이완한 뒤**
  터졌다 — selftest 가 헬퍼만 부르고 **본문을 안 탔다**(이 파일 세 번째). stub 계산기로 전 경로 시험 추가.
· `scfin_to_struct.py` — **`--bulk`**. 벌크 유리에 슬랩+분자 논리가 돌아 120 원자를
  '분자 72/슬랩 48' 로 **지어내 가르고 셀 밖으로 폈다**(.vesta 분율 1.65·−0.16). 오류 없이.
  VBONDS 에 **P–S 가 없어 결합이 하나도 안 그려졌고** VSTYLE 에 P·Cl 이 없어 둘 다 회색이었다.
  ⚠ 붙이면서 **플래그만 만들고 배선을 안 해** `--bulk` 가 아무 일도 안 한 적이 있다 — 내 실수.

**화면**
· `/li2s` G1 단계에 **사실 행이 하나도 없었다** — 제목과 "미실시로 종결" 만 떠서
  "G1 은 실패했다(=UMA 가 틀렸다)" 로 읽히게 돼 있었다. 실제로는 **한 점도 안 돌았다**.
  사다리 5칸·죽은 자리·**종결 ≠ 미결**을 실었다. G1 사전등록도 §6f 로 이틀치를 메웠다
  (⑤ gabia 48 GB OOM 이 마감 카드에만 있었다).
· `/li2s` 에 **L-1~L-4 사다리** 신설 — 그 사다리가 **repo 어디에도 없었다**(채팅에만).
  실제 상태: L-1 done · L-2 **deferred_by_declaration**(← '지금 여기' 아니다) ·
  L-3 **split**(400 원자 영구불가 / 120 원자 통과, ⛔ 둘은 다른 질문) · L-4 blocked(별도 카드 필요).
  NEB 는 **사다리 밖 가지**다. `li2s_track_ladder_2026_09_18.json`

**⚠ 내가 오늘 틀린 것 (다음 사람이 반복하지 않게)**
1. "끝점 대부분 기각될 것" — 9/9 생존. 두 지표를 같은 질문으로 읽었다.
2. `--kpoints` 를 안 줬다 — 도구 기본값이 카드를 이길 뻔했다.
3. `--bulk` 플래그를 만들고 **배선을 안 했다** (CLAUDE.md 가 경고하는 바로 그것).
4. `_today()` — 없는 이름을 썼고 selftest 가 본문을 안 타서 안 잡혔다.
5. `validate_canonical.py` 를 **빨간불로 두고 푸시했다** (검사와 커밋을 `&&` 로 안 묶었다).
6. 새 시험 여럿이 처음에 **내 기대값이 틀려서** 빨간불이었다 (Nd2 평균 −0.341→−0.339 ·
   awk 필드 $4→$5 · lag 5 ps 에 10 ps 램프).

### ⏭-NOW-l. 2026-09-17 — **§2 가설이 다 정정됐고 G1 이 실측으로 닫혔다. Nd PP-swap 진행 중.**

> 하루에 많이 바뀌었다. 순서대로 읽으면 된다.

**A. §2 가설 카드 — 네 항목 전부 한정됐다** (전에는 3 번에만 ⛔ 였다)
- 1·2 번(저전압엔 P 가 PS₄ 에 갇혀 있다) — **산물에 안 보인다.** 2.5 V 에서 이미 Li₃PO₄ 다.
- 4 번(풀려나는 P 의 양이 는다) — **기각.** `P/atom` 이 전압에 평평하다(0.042~0.054).
- 3 번 범위 — P₂S₇ 는 LiMnO₂ 에서만 4.3 V↑. 나머지는 **전이금속 인산염**(전부 Li/P=0).
- 대신 확정: **P 수용상의 Li/P 가 3 → 2 → 1 → 0 으로 내려간다** (전해질 6 종 전부).
- 레코드 `cei_p_host_ladder_*` · `cei_tm_fate_*` · `cei_p_flux_*` · 결정 4 건 **전부 proposed**.

**B. Fig. 2 를 교체했다** — 옛 막대 집계(양극 개수)를 지우고 **교환에너지 그림**으로.
- (a) 전압 vs 교환 ΔE — 2.5 V 0/24 음수 → 3.5 V **100 %** 음수
- (b) ΔE vs Li/P — §3 사다리를 전이금속까지 넓힌 것
- 생성기 `tools/figures/plot_cei_p_host_ladder.py` (새 파일 · 이유는 docstring)

**C. ⛔ 2 상 교환으로 hull 산물을 예측하지 않는다** — 오늘 **세 번** 어긋나서 원장에 박았다
(`D-2026-09-17-pairwise-exchange-resolution-limit`, policy). 금지 서술 셋이 그 카드에 있다.

**D. ⛔ G1 (Li₂S 1층) — gabia 48 GB 도 OOM. 사다리 5 칸 전수 실측.**
- 죽은 자리 `newd_gpu.f90 : newq_gpu : 135` — USPP 증강전하를 320³ 격자에 까는 배열.
  **격자 × 원자 수**로 정해져 nbnd·대각화기와 무관하다 ⇒ 지금까지의 모든 축이 못 건드린다.
- 실측 GPU 33.9/48.5 GB · host rss 29.6/62 GB (**host 는 여유였다** — 내 예상이 틀렸다).
- 재개 조건 ①(gabia 재시도)은 **소진**. ②(보고량 재설계)·③(모델 교체)은 살아 있다.
- ⭐ **1저자 지시: Li₂S 는 소셀로 간다** (`lpscl_smallcell_2026_09_16`, kgy, n_fu 12 · L 14.14 Å).
  담금질 ETA 8.3 h. 끝나면 **새 보고량 카드부터** (재개 조건 ② 경로 — 1 층 결과의 검증이
  아니라 소셀 자신의 질문이다).

**E. 지금 도는 것**
| 무엇 | 어디 | 상태 |
|---|---|---|
| Nd PP-swap (120원자 vc-relax→scf→dos) | gabia GPU 28 GB | 진행 (step 0). 끝나면 §C NdPO₄ 갭 |
| Li₂S 소셀 담금질 | kgy | ETA 8.3 h |
| 탄성 relaxed-ion Cij | gabia | **정지 중** — PP-swap 이 GPU 를 물고 있다 |

**F. ⛔ 탄성 재개 전에 반드시 — `nstep`**
- `strain_23_p` 는 **nstep 50 소진**이라 미수렴이다. **그 응력을 Cij 에 쓰면 안 된다. 재실행.**
- 남은 4 점 + 23_p 에 `nstep = 200` · `trust_radius_max = 0.05` 를 넣고 던진다.
- 끝난 6 점은 `bfgs converged` 로 진짜 통과 — 건드리지 않는다.
- `watch_elastic.sh` 의 거짓 초록은 고쳤다 (`bfgs converged` 로만 판정 · `⛔ 스텝소진` 상태 신설).

**G. 아직 안 닫힌 것** (원장에 열린 채로 둔다)
- Fig. 1 Δ 의 4.0 → 4.5 V **성장** — 교환 ΔE 는 포화(−1.751)하는데 Δ 는 1.9 배 커진다.
  `Nd 포획률`(20 → 57 %)이 유력하나 정량이 안 맞는다(비 0.44~1.08).
- 2.5 V 의 +0.0147 — 교환으로 전혀 설명 안 된다.
- ⛔ 이 둘은 **2 상 교환으로 못 닫는다**(C). 닫으려면 hull 쪽(`interface_reactivity_v2`)이다.
- LiMnO₂ 에서 Nd 가 NdCl₃ 로 가는 것 — 방향은 Mn/Ni 부호가 설명하나 **0.30 eV/P 띠 안**이라 판정 불가.

**H. 비준 대기 (전부 proposed · 1저자가 ratify)**
`D-2026-09-17-cei-p-host-li-ladder` · `-cei-tm-phosphate-exchange` ·
`-nd-channel-preference` · `-pairwise-exchange-resolution-limit`

### ⏭-NOW-k. 2026-09-16 — **논문 방향이 양극 CEI 로 옮겨갔다. Li₃Nd 트랙은 미결인 채 내려놓는다.**

> 📋 **세션 인수인계**: `kb/projects/handoff_2026_09_16_cathode_cei.md`
> (§A–§E 전체 · 철회 3 건 · 이번에 밟은 함정 7 개 · 다음 우선순위 · 예약된 것).
> 새 세션은 **그것부터** 읽는다.

> 1저자 지시 (2026-09-16): *"li3Nd 관련해서는 닫자 … li3Nd 는 **미결** 이라고 적어놔 —
> webapp 이고, **필요성 하** 이런 표시도 넣어놔줘. 논문 방향성이 달라졌으니까."*

- ⬇ **필요성 하 — Li₃Nd 음극계면 트랙 전체** (⏭-4 · ⏭-4b · cc333 재개 · 선행검사 체인).
  **⛔ 닫힌 것이 아니다 — 미결이다.** 해소돼서 내려가는 게 아니라 **논문이 다른 것을
  묻게 돼서** 우선순위가 내려간다. 판정은 여전히 안 났고, 아래 미결은 그대로 살아 있다:
  - ⏭-4 P0-2 control (pristine 3×3×3 rattle): r1·r2 진행, **r3 미착수**.
    *"같은 Nd 재배열이 공공 없이도 나오나"* 는 **아직 답이 없다.**
  - ⏭-4b 선행검사 체인: **재기동 안 됨**.
  - cc333(3×3×3 NEB): 08-27 중단 — **폐기 아님**, restart 가능한 채로 멈춰 있다.
  - ⚠ `db/properties/sei_electronic_class.json` 의 li3nd `neb_gate` 는 여전히
    **"열림"** 이다. 그건 *방법상* 열렸다는 뜻이지 *하라는 뜻이 아니다* —
    거기에도 이 항목을 가리키는 표시를 달았다.
- 🟡 **필요성 중 — Li₂S 4×4×4 셀수렴**. 1저자 2026-09-16: *"li2S 는 4×4×4 는
  해볼 가치는 있을 듯."* 카드 `db/properties/li2s_cellconv_card_2026_09_01.json` 이
  이미 있고 판정(C1 30 meV)도 박혀 있다.
  ⚠ **아직 착수 조건이 다 안 찼다** — 카드의 게이트는 *"1저자 승인 **+ 메모리 실측 통과**"*
  두 개다. 승인 쪽은 이 발언으로 찼고 **메모리 실측(P1)은 아직 안 했다.**
  그걸 하기 전에 던지지 않는다. 기계는 카드대로 kgy.
  ⛔ **2026-09-23 P1 불통과** (카드 §3b): QE 추정 **45.15 GB** · kgy 에서 15 s 만에 VRAM ≥ 21.1 GB(하한) → 가드 중단.
  kgy 3090 에는 공유 여부와 무관하게 안 들어가고, gabia 48 GB 도 45/48 이라 그대로는 비권장.
  ✅ **1저자 결정 (2026-09-23): "영률 끝내고 li2S 끝내자 나중에"** — gabia 순서 b2o3 → 탄성 modelc_2x → **Li₂S** (단독 GPU · ppcg/paro 재프로브 먼저 · 통과해야 NEB).
- ⬇ **필요성 하 — CEI 모델을 캐스케이드로 옮기기**. 1저자 2026-09-16:
  *"지금 발전시키고 있는 이 모델을 나중에 cascade 에도 잘 적용하면 좋겠다."*
  계획 카드: `kb/methodology/cei_model_transfer_to_cascade_2026_09_16.md`.
  🔴 그 카드가 찾아 둔 구멍 하나 — `interface_reactivity_v2.py:225` 가 **캐스케이드
  배치 경로에서만 `want_kinks` 없이** 호출한다. `cascade_interface_90.jsonl` 286 행이
  전부 **최소 kink 산물만** 들고 있다(실측). 고치는 건 한 줄인데 **JSONL 스키마가
  커지므로 결정 사안**이다.
  ⏳ **지금은 안 한다** — 양극 CEI §C 가 한 바퀴 돌고 나서. 반 바퀴에서 옮기면
  아직 안 굳은 것을 옮긴다.

- 🔴 **필요성 상 — 문헌 대조를 계산 **전에** 했어야 했다** (2026-09-16 발견).
  하루 종일 hull 기반 계면 스크리닝을 하고 나서야 litdb 를 봤고, **Xiao 2019 (Joule,
  Ceder)** 이 *"Li 원자분율↑ ⇔ 산화한계↓"* 와 *"ortho < pyro < meta"* 를 **이미 발표**한 것을
  찾았다. 우리 §3 Li/P 사다리는 **같은 세 계열·같은 순서**다. ⇒ 그 관계는 **우리 발견이 아니고**
  독립 확인이다. 기록 `db/properties/lit_xiao2019_li_budget_precedence_2026_09_16.json`.
  · **banik2022**(Yifei Mo = grand-potential 원저자 + Zeier): *"치환으로는 황화물 SE 산화
    안정성을 못 바꾼다 — 양극 코팅이 필요하다."* 우리 §5 *"도펀트 일곱이 에너지 축에서
    구분 안 된다"* 와 **같은 방향**이다.
  · ⚠ **274 편 중 3 편만 봤다.** aykol2016 · anderson2024(LLZO 도펀트 스크리닝) ·
    adeli2019 · cha2024 · 104(dopant engineering) 이 남았다 — **이 대조는 시작이지 완결이 아니다.**
  · ⛔ **원고에서 *"Li 예산이 축이다"* 를 신규 주장으로 쓰지 않는다.** 쓸 수 있는 신규는
    *"3가 도펀트가 그 저-Li 경로를 계면에서 제자리에 연다"* 이고 Xiao 인용 **위에** 세운다.

- 🔴 **필요성 상 — 양극 CEI**. 여기가 지금 논문의 축이다. §A·§B·§D 끝났고
  §E(dual compatibility)가 2026-09-16 에 붙었다 —
  cha2024 를 읽고 찾은 **§B 가 절반만 본 것**(전해질 vs 양극만 봤고, 사이에 생기는
  CEI 상이 **전해질 쪽과도** 괜찮은지는 미검사였다). 닫힌계 0 V 20 쌍.
  결과 `db/properties/dual_compat_result_2026_09_16.json` + 판정
  `dual_compat_amendment_2026_09_16.json`.
  - ⭐ **쓸 수 있는 것**: V_ox ↔ 전해질 적합성이 **정면 충돌**한다 —
    Li₃PO₄ 4.193 V/0.0000 · Li₄P₂O₇ 4.319/−0.0167 · LiPO₃ 4.980/−0.0388 ·
    LiNd(PO₃)₄ 5.013/−0.0434 로 **완전 단조**(ρ = −1, 사전등록 단측 정확순열
    p = 1/24 = 0.042). 전압에 강해질수록 전해질과 더 반응한다.
  - 🔴 **황산염이 계급으로 나쁘다**: Li₂SO₄ −0.0940 · Nd₂(SO₄)₃ −0.1470 으로
    **모든 인산염보다 음수**. 그런데 Li₂SO₄ 는 §B 인구조사 **1 위(65 회)** 다 —
    제일 많이 만든다고 예측하는 상이 전해질 쪽에선 거의 최악이다.
  - ⛔ **철회**: *"O/P 응축도 **하나로** 정렬된다"* 는 사전등록 P1 반증으로 철회됐다
    (Li₄P₂O₇ −0.0167 > NdPO₄ −0.0192). 대체는 **응축도 × 양이온 2 인자**인데
    **post-hoc 가설**이다 — 검정된 것처럼 쓰지 않는다.
  - ⛔ 같은 명령의 **열린계 실행은 무효**다
    (`dual_compat_open_..._INVALID_endpoint_degenerate.json`). 최소 kink 가 x=0 에
    걸려 전해질 자체분해를 여섯 번 다시 쟀고, 그 인구조사가 PCl₅·P₂S₇·SCl 을
    48 회씩 **거짓 꼬리표**로 §C 후보에 올렸다. **그 목록을 §C 대상으로 쓰지 않는다.**
    도구는 고쳤다(`is_endpoint`/`endpoint_meaning`, 인구조사가 퇴화 칸을 뺀다,
    음성 selftest 8 + 깨서 빨간불 3). ⚠ **닫힌계의 끝점은 정상 판정**이다 —
    한 깃발로 읽으면 멀쩡한 판정을 버린다.
  - ⭐ **NdPS₄ 가 양쪽에서 나온다** (양극 쪽 §B · 전해질 쪽 §E) → §C 우선순위 상향 근거.
    mp-id 확보돼 있다 (`gap_targets_mpid_2026_09_16.json`, mp-aaaaafmc).

  §C(분해산물 갭) 대상 규칙이 2026-09-16 에 비준됐다 —
  **판별종 10 종(신규 9)**, `cathode_cei_gap_target_amendment_2026_09_16` ·
  결정 `D-2026-09-16-cathode-cei-gap-target`. 다음 한 수는 **NdPO₄ 파일럿**이고,
  gabia GPU 줄(탄성 → G1 파일럿 → Nd PP-swap vc-relax) 뒤다.
  - 📄 **화면 보고서**: [CEI 계면 반응성 — Nd/O 분해와 Li 예산](https://claude.ai/artifact/JpXxNZwwXt3QgB7f3jMpwo)
    (같은 URL 이 갱신된다 · v3 = §1 분해 · §2 산물 · §3 검증(가설 절반 철회) ·
    §4 x-스캔 · §5 갭 대상 규칙 · 배경 지식 없이 읽는 설명 포함).
    ⚠ `citable: false` — 1저자·리뷰 판정 전이다. 원자료는
    `db/properties/cei_interface_V_2026_09_16.json` · `cei_formation_2026_09_16.json`.
- ⛔ **이 항목은 Li₃Nd 의 과학적 판정을 바꾸지 않는다.** class=metal(measured) 도,
  hull +0.197 eV/atom 도, `cite_with` 조건절도 그대로다. 바뀐 것은 **우리가 무엇을
  다음에 할 것인가** 뿐이다.

### ⏭-NOW-j. 2026-09-15 밤 — **modelc 를 HOLD 로 확정하고, 곧바로 재개 조건 2 를 발동했다.**

> 이 세션도 **원격 기계를 안 건드렸다** (계산 0). 아래 kgy 블록은 **사용자 실행 대기**다.

| 한 일 | 결과 |
|---|---|
| modelc 3×3×1 게이트 사슬 | C1·C2·C2b·C4·C5·C6 통과 · **C3 만 inconclusive** → `modelc_box331_closed_2026_09_15.json` (HOLD) |
| s3/600 `--scan` c 판별 (계산 0) | **판별 불가** — c 1.30→12.51(10배)인데 β 가 흔들리고 잔차 \|Δβ\|max 0.023 은 케이지 쪽. 되살릴 근거 없음 → **제외 유지 · HOLD 확정** |
| 레지스트리 | `modelc_box331_cell_conditioned / MD_Ea_eV = 0.1683` · **provisional · citable false** · `comparison_group` 을 lpsocl 과 **분리** |
| 700 K 검토 (1저자 질문) | 지렛대 기하 계산 — 600→700 교체는 CI **×1.564**, 700 추가는 **×0.976**. ⇒ 온도로는 안 풀린다. 해설 카드 `modelc_arrhenius_temperature_set_2026_09_15.json` (`/composition/modelc` 에 뜬다) |
| **재개 조건 2 발동** | 사전등록 `modelc_box331_seed_extension_prereg_2026_09_15.json` + 결정 `D-2026-09-15-modelc-box331-seed-extension` (**proposed** — 1저자 비준 필요) |
| /governance 렌더 | 재개조건 **파이썬 repr 누출** 6건 수정(목록을 문자열로 다뤘다) · 툴팁 `**` **100개** → 0 (`canonical.plain_text` + `|plain` 필터) · **오래된 비준 9건 토글** |
| litdb | kim2026·hyun_han(수분열화 2편) INDEX·비교표 병합 + 그림 33·22장 · meng2026 그림 6장 · he2026 DEM 비교표 블록 |

> ### ▶ **지금 대기 중인 실행 — kgy: modelc 시드 5·6 (57 h)**
>
> 사전등록이 먼저다(위 카드). 판정 규칙 A/B/C 는 **결과 보기 전에** 박아 뒀다.
> · A: CI95 ⊂ ±0.050 → C3 통과 → HOLD 해제 심사
> · B: 여전히 경계 → **HOLD 유지·종결, 추가 시드 없음**
> · C: 점추정이 ±0.050 밖 → C3 실패 → 3점 단일 Ea 보고 철회
> ⛔ 예산 6런. **7번째 시드는 없다.**
>
> ⚠ **lpsocl 은 여기 없다.** lpsocl 마감(비준됨)의 재개 조건 R1–R4 에 시드 추가가 없고
> *"'한 시드만 더' 는 재개 사유가 아니다"* 가 명시돼 있다 — 대칭을 맞추려면 **개정문 + 재비준**이 필요하다.
> (lpsocl 도 600 K 자격 시드가 **2개**다 — modelc 와 같은 2/3/3 구조.)

> ### 🔴 1저자 비준 대기 (누적)
> ① modelc HOLD 마감 카드 ② Li₂S 1층 마감 카드 ③ **`D-2026-09-15-modelc-box331-seed-extension`**
> ④ lpsocl 시드 확장 여부(개정문을 쓸 것인가) ⑤ SDCP 코드 라벨(QE vs VASP) ⑥ Table S1 ref 48/49 → [51,52]
> ⑦ 원고 "The deprotonated." 두 단어 조각 삭제

### ⏭-NOW-i. 2026-09-15 낮 — **브랜치 병합 트랙을 닫았다. 실행 중인 것은 NOW-h 그대로.**

> 이 세션은 **원격 기계를 안 건드렸다** (계산 0 · V100·kgy·gabia 명령 0). 저장소 안의 일만 했다.
> 원격 상태는 NOW-h 표가 최신이고, 그 뒤 실측은 사용자가 붙여 준 watch 출력이 있어야 갱신된다.

| 닫은 것 | 결과 |
|---|---|
| 인계 §4.1 `windows-reinstall-backup-oducnh` | ✅ 병합 `47e080690`. ⚠ **"SDCP 파일 5개 없음" 은 이름 기준** — 08-23 판이고 우리 쪽에 09-08 Table S1·08-30 Methods v9 가 있었다. **9/16 마감 위협 아님.** 회수본 머리에 대체 표식 |
| 인계 §4.3 `rescue/…nd-pair01` | ✅ 키 단위 대조 `fcfa1fc02` — 저쪽만 있던 34키(`dft_validation_2026_06_16`, pair01 v0·U=8.0) 회수, `⚠_계보`·citable 아님. 세미나 md 는 Axis-3 블록만 부록 R |
| webapp 시험 | ✅ 09-13 부터 떨어져 있던 `/cascade` §4b `|bold` 6슬롯 회복(`5745dcca9`) — 인계 §7 사다리에 webapp 시험이 없어서 아무도 못 봤다 → 사다리에 추가. 현재 **459 passed / 2 skipped** |

> ### ⏰ 예약 — **gabia 탄성이 끝나면, b2o3 로 가기 전에 Li₂S G1 을 한 번 본다** (1저자 지시 2026-09-15)
>
> 탄성 실측 09-15 17:07 = **strain 5/12 완료 · `strain_33_m` 진행 중(8.5 h 경과 · BFGS 9스텝)** · 대기 6.
> 점마다 BFGS 스텝 수가 달라 편차가 크다 — 남은 7점이 **대략 3–5일**(보장 아님).
>
> **끝나면 할 것 (15초)**: gabia 에서 Li₂S G1 파일럿 1점(t=20 ps)을 던져 본다.
> · 되면(`iteration # 2` 이상) → 마감 재개 조건 ① 충족 → 1층 트랙 재개
> · `cuMemAlloc` OOM → device 도 부족 → **완전 종결**
> · host OOM·스왑 폭주 → host 가 벽 → **종결**  (옆 창에서 `free -g` 같이 볼 것)
> ⭐ 근거: 실패한 것은 **단일 device 할당 23.03 GB** 이고 A6000 은 **48 GB** 다.
> 그리고 지금 그 카드에서 pw.x 가 **40 GB 를 점유한 채 돌고 있다**(실물 증거).
> ⚠ 단 host 62 GB vs 추정 110.15 GB 는 **미검증** — 반반이다. 마감은 그때까지 유지.
> 카드: `db/properties/lpscl_li2s_layer1_closed_2026_09_15.json`

> ### 🔴 새로 발견 (2026-09-15) — `/explorer` · `/governance` 에 **본문 별표가 노출된다**
> 렌더 실측: `/explorer` `**` 88개(표본 44 중 **본문 35** · 툴팁 9) · `/governance` 42개.
> `/` 와 `/cascade` 는 0 (오늘 고쳤다). **음성시험이 이 두 표면을 안 본다** —
> `test_no_literal_markdown_asterisks` 는 `/cascade` 3개 URL, 카드 시험은 `/composition/<Nd>` 뿐이다.
> ⇒ ① 두 표면을 음성시험 목록에 추가 ② 본문 35곳에 `|bold` 배선. 툴팁(`title=`)은 **평문으로** 고친다
> (HTML 태그가 안 먹어 `|bold` 로 못 고친다 — 오늘 `non_citable` 범례에서 실측).

**남은 것 (이 트랙)**
- ✅ **SDCP 본문 DFT(슬랩) 문단 확정 (2026-09-15, 1저자 "이걸로 확정")** — 원장 정합 점검 통과. 확정본과 변경 3건은
  `kb/papers/self_doping_dft_paragraph_2026_09_08.md` §확정본. 제출 전 남은 손질 둘: **"The deprotonated." 두 단어 꼬리 삭제** ·
  **Table S1 `Ref. 48/49` → 본문 번호 `[51,52]`** (`table_s1_build.js` 46–47행 → docx 재생성)
- ⏳ **1저자 결정**: ① SDCP 원고 코드 표기 **QE**(원고·Table S1 09-08) vs 값을 낸 코드 **VASP**(methods_dft_v9 08-30) — wave1 값이 BLOCKED 인 지금은 안 보이지만 값 복구 시점에 맞춰야 한다 ② 개정문 사후판정 논리 정정(`lpscl_li2s_layer1_amendment_2026_09_12.json` → 회신 BR) 비준 여부
- 인계 §6-2 `main` 병합 금지 범위 (ADR 0009 는 다른 브랜치 문서) — 1저자 판정 사항, 미판정
- 다른 세션 메모 "체크포인트 로컬 overlay" — **안 했다**: 1.1 GB × 16 호출을 2일 라운드에 펴면 몇 분이고 GPU-h 예산을 안 먹는다(V100 카드 자체 논리). 라운드 사이에 심볼릭 링크 → 로컬 복사 + sha256 대조로 하면 된다

### ⏭-NOW-h. 2026-09-15 새벽 — **E′ 파일럿이 V100 에서 돈다.**

| 트랙 | 상태 |
|---|---|
| **E′ 파일럿** | 🟢 **실행 중** — V100 tmux `eprime`. out_root `$STORE/runs/eprime_2026_09_14`, 로그 `$STORE/runs/eprime_2026_09_14.log`. 준비 5 + MD 11 호출 = **30런**, 상한 10 / 120 GPU-h (비준). code_id `634da438b`. 감시는 `tools/doping/watch_eprime.py --out_root …` |
| **G1 (Li₂S 1층)** | ⛔⛔ **미실시로 종결 · 1층 트랙 마감 (2026-09-15)**. ①② kgy GPU 단독 14–15초 OOM · **pw.x 실측 110.15 GB** (GPU 24.6 · 노드 26 · gabia 48 전부 미달) · ③ MPI 는 분산이지 감축 아님 · **④ KISTI 접근 종료**. 사다리 소진. ⚠ §6c "Davidson 4벌 ≈ 18 GB" 가 틀린 추정이었고 ②③이 그 위에 세워져 있었다. ⇒ 1·2층은 **'UMA 미검증 조성' 표지로만 · 인용 금지**, 남은 시드 4개 **영구 보류**(7.4일 절약). 마감 카드 `db/properties/lpscl_li2s_layer1_closed_2026_09_15.json` (재개 조건 셋 · 1저자 비준 대기) · ✅ **대각화기 축 종결** — `cg` 단독 적용 실측도 110.15 GB 그대로(Davidson·ndim2·cg 셋이 같은 수). 이 추정에 대각화기 작업공간이 안 들어간다 ⇒ 어느 대각화기도 안 내려간다. ⭐ **남은 후보 하나: gabia GPU 48 GB** — 실제로 터진 것은 **단일 device 할당 23.03 GB** 였고 48 GB 카드는 그걸 담는다(⚠ host 62 GB 가 110 추정에 미달이라 host 에서 막힐 수 있다 — 미검증). **탄성 ~6일 끝난 뒤 15초 시험**, 되면 재개 조건 ① 충족 |
| **회신 BR 후속** | ⏸ 300 K hold 연장(동역학 갇힘 진단 ②)은 G1 뒤. 나머지 4시드 보류 유지 |
| **브랜치 병합** | ✅ **§4.1 병합 완료 (2026-09-15 새벽, `47e080690`)** — `claude/windows-reinstall-backup-oducnh` 12커밋 3-way merge. 충돌은 `kb/index.md` 만(재생성). 검증 사다리 통과 — 단 **webapp 시험은 병합 전부터 3건 떨어져 있었다**(`/cascade` §4b 패널 `p4b.*` 6슬롯이 `|bold` 없이 db 문자열을 찍어 `**` 노출 · 09-13 `e6ad796e7` 부터 · 인계 문서 §7 사다리에 webapp 시험이 빠져 있어 아무도 못 봤다) → 이 커밋에서 고침. ⚠ **정정: "파일 5개가 없다" 는 이름 기준이었다 — 실체는 08-23 판이고 우리 쪽에 더 새 판이 있었다** (`Table_S1_DFT_parameters.docx` 09-08 · `methods_dft_v9` 08-30 · 문단 카드 09-08). **9/16 마감 위협 아님.** 회수본 머리에 대체 표식을 달았다(`docs/manuscripts/README.md` · 두 md 머리). 건진 것: `tools/sdcp/check_ldauu_provenance.py`(U 6.2 = MP 세트, 7/7) · 리비전 방어 카드 · VASP↔QE 변환표. ⏳ **1저자 결정 남음: 원고 코드 표기(QE) vs 값을 낸 코드(VASP)** — 값 복구 시 맞춘다. §4.2 는 §4.1 부분집합(안 함) · ✅ **§4.3 rescue 잔여 2건 키 대조 닫음** — `modelc_nd_doped.json` 에 저쪽만 있던 블록 34키(`dft_validation_2026_06_16`, pair01 v0 계보·U=8.0)를 `⚠_계보` 표식과 함께 회수, 세미나 md 는 Axis-3 보강 블록만 부록으로 · §6-2 main 병합 금지 범위 미판정 |

**바로 볼 것 (순서)**
1. **첫 prep 이 rc=0 인가.** `torch 2.14 + fairchem 2.22` 는 공식 조합이 아니고, 확인된 것은
   **단일점 추론 한 번**뿐이다. 수백 스텝 FIRE 가 첫 실사용이라 여기가 첫 위험 자리다.
2. **속도 시험(H0 600 K s1) 실측 GPU-h.** 소상한 10 을 넘으면 러너가 스스로 멈춘다(rc=4).
   넘지 않으면 남은 29런 투영이 총상한 120 과 대조된다.
3. 끝나면 집계·자격 판정은 **러너 밖**이다 (`msd_diffusive_check.aggregation_eligible`).

**V100 접속 규율** (`kb/platforms/v100_uma_setup_2026_09_14.md` 함정 ⑥·⑦)
- `LD_LIBRARY_PATH` 를 **셸에 export 하지 않는다** — `env … python` 앞자리에만. 전역이면 ssh 가 깨진다.
- ssh 는 `env -u LD_LIBRARY_PATH ssh $SSHOPT kgy@59.12.161.91`. `~/.ssh` 가 root 소유라
  설정 파일을 못 쓴다 → 옵션을 명령줄로.
- repo 갱신은 `git archive` 한 스트림. ⛔ **라운드가 도는 중에 `tools/` 를 통째로 덮지 않는다** —
  manifest 의 `code_id` 와 실제 실행 코드가 갈라진다. 필요한 파일만 `git show` 로 집는다.

### ⏭-NOW-g. 2026-09-15 새벽 — **V100 이 열렸다. G1 은 modelc 뒤.**

| 트랙 | 상태 |
|---|---|
| **V100** | ✅ **완료** — `max\|F\| 0.1626 eV/Å · Tesla V100-PCIE-32GB`. 함정 다섯을 `kb/platforms/v100_uma_setup_2026_09_14.md` 로 묶었다 |
| **G1 (kgy)** | ⏸ **modelc 종료 대기**. 파일럿이 GPU OOM 실측을 남겼고 재시도 사다리 4단계가 카드 §6c 에 있다 |
| **modelc** | 돌는 중 (9h+) — 안 건드린다 |

**바로 다음 (순서대로)**

1. **E′ 파일럿** — V100. repo clone(`~/lldvar`, sparse) → `tools/doping/run_eprime_pilot.py`.
   비용 상한 10 / 120 GPU-h 비준됨(`D-2026-09-13-cascade-pilot-estimand-v5-eprime`, active).
   ⚠ 실행 전 매번: `export LD_LIBRARY_PATH="$CONDA_PREFIX/lib:$LD_LIBRARY_PATH"` · `export HF_HUB_OFFLINE=1`.
   ⚠ 초반 출력을 한 번 더 본다 — torch 2.14 + fairchem 2.22 는 공식 조합이 아니고 단일점 하나로만 확인했다.
2. **G1** — modelc 끝나면 `nvidia-smi` 로 여유 확인 후 `run_force_check_scf.sh`.
   또 OOM 이면 사다리 ②(`diago_david_ndim=2`) → ③(CPU NP=8) → ④(KISTI).
3. **리뷰 BR 후속** — 유지시간 연장(갇힘 진단 ②)은 G1 결과 보고 결정. 남은 시드 4개는 계속 보류.

**오늘 닫힌 것**: turbo 응력(10프레임, ΔV/V ≤ 0.0017 % — 원인에서 배제) · 원자료 7파일 해시 회수 ·
G4 를 경보로 강등(비준) · 개정문 사후판정 논리 정정(비준) · 유지구간 +0.39 % 표류 발견.


### ⏭-NOW-f. 2026-09-14 저녁 — **회신 BR 이 내 해석을 반려했다. 순서가 바뀌었다.**

> ⛔ 내가 쓴 *"압력·밀도가 평탄하므로 셀 문제는 배제됐다"* 는 **틀렸다**. 우리가 가진 것은
> 마지막 10 ps(표본 11개)의 **단기** 안정성뿐이다. 철회 기록은
> `db/properties/lpscl_li2s_layer1_g2_seed1_2026_09_14.json` §0·§2·§5.

**회신 BR 권장 순서 (이 순서대로)**

1. **기존 기록 확인** — 유지 구간 **전체**의 블록별 압력·밀도 추세. 새 계산 0, 제일 싸다.
   도구는 됐다: `melt_quench_uma.py --gate_check <run> --hold_blocks 5`.
   ⛔ **thermo.csv 가 아직 없다** — base64 전송이 두 번 깨졌다(263/1051 행만 살아남음). 평문으로 받는다.
2. **같은 프레임 모드별 응력 대조** — turbo − default. 미리 정한 프레임 표본, 새 MD 0 (traj.xyz 에서).
3. **400원자 G1** (QE PBE, 힘 **+ 응력**). 소수 점 선평가 → 명백한 실패면 중단. 단 초기 통과를 전체 통과로 읽지 않고 **사전 지정 표본 범위** 유지.
4. 필요할 때 **제한된 이력 진단** (①시작밀도 짝 ②300 K 유한 연장 ③압축-해제 — 자격은 기록 §7).
5. **남은 시드 4개** — 보류 유지.

**비준 대기 (1저자)**
- `D-2026-09-14-li2s-layer1-density-alert` — **G4 는 합격선이 아니라 적정성 경보**. proposed.
- 개정문 사후판정 논리 정정 (`lpscl_li2s_layer1_amendment_2026_09_12.json` → `⛔_정정_2026_09_14_회신_BR`).
  결과를 보고 정한 기준은 **탐색 기준**이다. 이미 본 자료를 사전등록 합격으로 바꾸지 못한다. G1 응력 문턱도 같다.

**V100**: `/tmp/fix_torch.sh` (torch cu126 **fairchem 뒤에**) → `sm_70 ✅` → E′ 파일럿. kgy 와 안 겹친다.


### ⏭-NOW-e. 2026-09-14 오후 — **1층 g2 seed1 이 끝났다. 다음 한 수는 G1.**

1. **G1 (QE 단일점 대조) 을 먼저 돌린다.** 남은 시드 4개(44.5 h/시드 = **7.4일**)는 **보류**.
   G1 불통과면 1·2층 결과는 'UMA 미검증 조성' 표지로 인용 금지다 — 그 표지 달 구조를 더 만들지 않는다.
   개정 ⑧ 에 따라 **응력**을 포함한다 (문턱은 대조를 돌린 뒤 봉인 — 지금 정하면 사후 맞춤).
2. **turbo 응력 단일점 2번** (스냅샷 1점, turbo vs 기본). 비용 ≈ 0.
   turbo 등가성 카드가 스스로 "힘만 봤다" 고 적었는데 이번에 다투는 양이 응력이다.
3. **원자료 회수**: kgy `<li2s_layer1_g2>/A/seed1/{plan,result}.json · thermo.csv · gr_partials.csv`
   → `db/properties/li2s_layer1_g2_raw/A_seed1/` + sha256 결박.
   그 전까지 `db/properties/lpscl_li2s_layer1_g2_seed1_2026_09_14.json` 의 수치는 **붙여넣기 출처**다.
4. **리뷰 BR 발송 대기** — `kb/reviews/codex_BR_prompt_li2s_layer1_g2_density_2026_09_14.md`
   (결정 기준 밴드가 비정질 합격선이 될 수 있나 · cross-net 의 지위 · 갇힘 vs 평형 · turbo 응력 · G1 셀 크기).
5. **V100**: `/tmp/fix_torch.sh` (torch cu126 **fairchem 뒤에** 강제 재설치) → `sm_70 ✅` 확인 → E′ 파일럿.

> ⚠ 1층 밀도 −17.86 % 는 **G4 가 발화**하지만, 게이트가 적어둔 원인("셀 문제")은 같은 thermo 가
> 배제한다 (⟨P⟩ −0.03 ± 0.08 GPa · ρ 평탄 0.34 %). **멈추는 것은 맞고 원인 이름은 틀렸다.**


### ⏭-NOW. 2026-09-13 기준 (git log · selftest · 회신 원문 · 서버 화면 실측)

> 하루에 바뀐 게 많다. **막고 있는 것은 딱 둘**이다 — 1저자 비준, 그리고 빌더 규칙 하나.

#### ⏭-NOW-b. 같은 날 **저녁 최종** (2026-09-13 18:30 · 위 ⏭-NOW 보다 이게 최신)

> ⏭-NOW 는 회신 BP 시점이다. 그 뒤 **BQ → BQ-2 → BQ-3 세 리뷰가 왔고 스윕이 끝났다.**
> 회신 BQ-3: **§4b 해제 NO-GO 유지 · 다음 진단 10스윕 조건부 GO · MD 승인 아님.**
> 실행 전 최소조건 3개를 **전부 이행**했다. 지금 막고 있는 것은 **V100 에서 10스윕을 돌리는 것**과
> **25줄 원자료를 repo 로 가져오는 것** 둘이다.

**⏭ 바로 다음 (순서대로)**
1. ~~25줄 원자료 회수~~ **완료 (커밋 `214cbcf5d`)** — `db/properties/cascade_pilot_4b_raw/` 26개.
   repo 안에서 재판정 재현: 판정 0/25 · 사유 16/25 · V100 결과와 줄별 **0 차이** ·
   새 규칙(양방향 수렴) 조건별 자격 2/1/3/1/1 — 옛 규칙과 같다. `regate_inrepo_<commit>.json`.
2. **10스윕 실행** — `tools/doping/run_eos_10sweep.py` (동결: 5구조 × W3_f02/W3_f005 · ±3 % 7점 ·
   relax 3000 · `--apply_eos_v0 --fixed_shape_relax --no_anneal --no_elastic`). 한 라운드 고정,
   CLI 로 조건·분율 변경 불가, MD·탄성 자동 진행 없음. ⚠ **선언된 차이**: 25줄 스윕은
   `--fixed_shape_relax` 가 없었다(0단계가 CellFilter=GAP-2) → 그 축은 25줄과 직접 비교 불가.
3. 끝나면 `round_closed.json` 의 조건별 자격 집계를 보고 **사람이** 종료 문구를 고른다:
   "준비 확보(어느 한 조건 5/5)" / "정한 준비법·비용 안에서 v4 파일럿 준비 미확보".
   ⛔ 결과 보고 구조별 유리한 조건을 섞지 않는다 · 실패해도 창·시드·문턱을 넓히지 않는다.
4. 그 다음 BQ-4 — 10스윕 결과 + 원자료로 §4b 최종 해제를 다시 묻는다.

**⛔ 내가 BQ-3 에서 틀린 것 4건** (`cascade_pilot_4b_blocked_2026_09_13.json` → `⛔⛔⛔_회신BQ3`):
§4b① 오인용("per-구조 EOS V₀" 가 아니라 "같은 형상 정책") · "완화 부족이었다" 확정 →
조건부 표현 · "조건 독립성" 프레임 → "설정별 적합 결과와 사용 자격" · 원자료 미제공.

**BQ-3 최소조건 이행 (커밋 `f20875fb7` 이후, selftest 121 → 141 · 드라이버 9)**
- ① 자격에 **양방향 수렴** 요구(하강 0/7 → 거부) · 기록↔부피점 **1:1 대응** · `_conv_verdict`
  **유한 힘 기준만**(반환값·NaN 으로 못 덮음) · 문구 "한 골짜기로 정의되지 않는다" 삭제 ·
  regate 에 `eligibility_changed`.
- ② 점별 extxyz 프레임(셀·PBC·atom_id·힘·E·σ·메타, **미수렴점 포함**, 재독 ≤1e-8 Å) ·
  승계 = 상승 가지 **|Vᵢ−V₀| 최소 수렴점**(동률=낮은 인덱스) + 확인 순서 ①~④ 기록 ·
  `compare_frames`(골격 병진 제거·MIC·Li/골격 RMSD 분리·이웃 ID 집합 — **판정 안 함**) ·
  **결과 폴더 재사용 거부** + 최종 파일 sha256·run_id 결속.
- ③ `run_eos_10sweep.py` — 동결 사양 · flock 가드 · dry_run · 판정 없는 집계.

**§4b 셀 정책 — 스윕 완결, 판정 대기**
- `ALLDONE 18:11:09`. 5조건 × 5구조 = **25/25**. `--regate` 소급 재판정:
  **판정 변경 0/25 · 사유 변경 16/25**.
- ★ **V₀ 조건간 산포 + 자격**: 질서 H0 **0.05 % · 5/5** / P1_B 0.72 %·2/5 /
  P2_A 2.01 %·**0/5** / P1_A 3.38 %·1/5 / P2_B 32.98 %·**0/5**.
  V₀ 는 Å³ 단위라 분모가 없다 — 회신 BQ Q2 의 창 의존 비판에서 자유롭다.
- ⚠ **B₀′ 는 질서 구조에서 fmax 0.005 면 창과 무관해진다**(4.34/4.38, 창이 2배 다른데도).
  f02 의 2.1배 흔들림(4.12/5.82/8.72)은 물리가 아니라 **완화 부족**이었다.
- 원장 `db/properties/cascade_pilot_4b_regate_2026_09_13.json` (**citable: false**) ·
  화면 `/cascade` §4b 패널이 그 파일 **하나만** 읽는다.
- ⛔ 이 런의 `final_v0_applied` 구조는 **검증 전까지 MD 입력으로 쓰지 않는다**(리뷰어 지시).
- **남은 것은 Q1b/Q3 하나** — 점별 셀·좌표 저장 + V₀ 최근접 수렴점 승계. 재실행 필요(1.5 h,
  조건 2개로 줄이면 36분). **이것만 사후 복원이 불가능하고, 하필 골짜기 질문에 답한다.**

**BQ-2 이행 완료 (커밋 `48f78ee0` → `1d4ef323`, selftest 53 → 110)**
- P0-1 `downstream_eligible`(자격 ≠ 적합품질) · P0-3 실패 구조 승격 차단 ·
  Q1a 수렴 정의 오탐 · Q2 shape/offset 배선 · Q5 경계 최소 + `v0_centric_ok` ·
  Q4 `--audit_pressure`(산술 판정, 일괄 반전 금지) · Q6 추론 설정 실기록 + **turbo=TF32 정정** ·
  `--regate` · watch 두 갈래 분리.
- ⛔ **철회 2건** (`cascade_pilot_4b_blocked_2026_09_13.json`): *"7/7 수렴 → 미수렴 가설은
  죽는다"*(상승 갈래만 셌다) · *"창 좁히니 26·247배 → 창 효과로 설명 안 된다"*(공통 부피점에서
  비교해야 한다). **숫자는 실측이고 철회한 것은 추론이다.**

**오늘 잡은 결함 둘 — 같은 부류다 (계산은 했는데 결과가 쓰이는 경로에 안 닿았다)**
- `data.list_papers` 가 머리말 **첫 18줄**만 읽어 `digested` 표기를 놓쳤다 →
  논문 **최소 7편**이 265편 목록 맨 뒤로 **조용히 가라앉았다**. 창 60줄로 넓히고 회귀시험 2건 추가.
- webapp claim 결속이 **장식이었다** — `forbidden_phrases` 가 없어 스캐너가 찾을 문자열이
  없었고, `data-claim` 을 지워도 음성시험이 통과했다. 문구 등록 후 제대로 빨간불.
  ⇒ **표면을 추가하면 음성시험을 반드시 실제로 돌려본다.**

**litdb — 5편 전부 들어왔다**
- #114 Yu · #115 Li-FDI · #116 Li-NaRev · #117 Makino · #118 Wang(Li-rich Mn, 945행).
  전부 digest + INDEX + 그림. webapp 265편.
- ✅ **Li₃N 등재 완료 (2026-09-13)** — MP α P6/mmm **0.984 eV** · β 1.218 → **둘 다 `conductor-LEAK`**.
  [Li26FDI] 의 대체재가 우리 기준으론 개선이 아니다 ⇒ 그들은 **다른 축(이온수송)** 을 말하는 게 맞다.
  ⛔ 그 조회 중 **더 큰 것**을 찾았다: `sei_product_gaps.py` 가 `E_hull or 9e9` 때문에
  **최소 E_hull 항목을 구조적으로 배제**하고 있었다(0.0 은 파이썬에서 거짓). 2026-06-24 이래 전 값이
  준안정 다형의 갭이었다. 재조회로 10개 전부 정정 — **역할 분류는 하나도 안 바뀌었다**(칸 유지).
  `HZ-sei-gaps-pre-20260913-nonground-polymorph` 등록.
- 🔴 **여전히 미해소: Li₃P 4자 충돌 자체.** 우리 `sei_products.json` gap 0.70 eV=`conductor-LEAK` ↔
  `[Xiao20Rev]` *"passivating"* ↔ `[Li26FDI]` *"이온수송이 문제"* ↔ `[Zhu15]` 산화한계 0.85 V.
  그리고 **[Li26FDI] 가 고른 대체재 Li₃N 이 자기 Fig.1g 최협갭**(figure-read ≈1.1 eV)인데
  우리 표에 **Li₃N 이 없다**. ⇒ 결정 실험 1건: **Li₃N 밴드갭을 DFT 로** 재서 등재.
  ⚠ UMA 금지(2026-06 판정) · fixed-occ nscf VBM/CBM 만 인정.
  ⛔ 이 계산이 문헌 논쟁을 끝내지는 않는다 — **우리 원장의 자기정합성**을 메울 뿐이다.

**배포 — 확인 불가 상태로 남아 있다**
- `render.yaml` 에 **`branch:` 도 `autoDeploy:` 도 없다.** 둘 다 Render 대시보드에만 있는
  암묵 설정이라 레포에서 확인할 수 없다. 세션 프록시가 외부 사이트를 막아(403) 라이브 대조도
  불가. 화면 캡처의 "완성 259편" vs 로컬 265편이 배포 지연인지 집계 차이인지 **미확정**.
  ⇒ 대시보드에서 ① 배포 브랜치 ② Auto-Deploy 여부 ③ 마지막 배포 커밋 을 확인해야 한다.

**cascade 재건 — 회신 BP 수령, 파일럿은 "실행 전"**
- **정적대조 ④⑤ 완료.** V100(Tesla V100-32GB)에 QE 7.4.1 GPU 를 새로 세워 돌렸다
  (NVHPC 24.11 · `-gpu=cc70,cuda12.6` · hpcx · 랭크1/`-nk 1` · 점당 7~10분).
  결과 `db/properties/static_pair_dft_2026_09_13.json` · 원본 `runs/static_ab/{a,b}/scf.out` + `compare.json`.
  **δΔE +6.13 meV/atom** · 힘 벡터 RMSE 0.0655/0.0971 **⚠경보 0.05 초과** · 응력차 0.193/0.215 ✅.
  **(a) 고정셀 원자 정상점 후보**(|F_DFT| 0.00093) · **(b) 는 DFT 정상점 아님**(0.0888, S 최대 0.160, 등방압 0.402).
  **오차가 S 에 몰린다** — (b) 에서 DFT 가 S 를 10.6배 세게 당기고 방향은 반대(전체 cos −0.979).
- **회신 BP: 조건 1 이행 인정**(리뷰어가 해시 대조 + δΔE·힘 RMSE 독립 재현). **파일럿 조건부 GO**,
  ⛔ **"지금 코드 그대로의 즉시 실행 승인은 아니다"**. 원문 `kb/reviews/codex_BP_reply_static_pair_result_2026_09_13.md`.
- **카드 v4** `db/properties/cascade_rebuild_estimand_card_v4_2026_09_13.json` (v1·v2·v3 보존).
  보고량이 **"형상 제약을 포함한 처방 총효과"** 로 바뀌었다 — 전단은 P1·P2 에서 **상쇄되지 않는다**.
  §4b 셀 정책 선결조건 5 · §4c Q6 운영 판단(실행 **전에** 기록) 신설.
- **거버넌스 등록** `D-2026-09-13-cascade-pilot-estimand-v4` (proposed). ⚠ 카드 v1·v2·v3 는
  **결정으로 등록된 적이 없었다** — CLAUDE.md 가 요구하는데 빠져 있었고 v4 에서 처음 붙였다.
- ⛔ **셀 정책 3간극** `db/properties/cell_policy_gap_2026_09_13.json` (BP 지적 → 우리가 실물 확인):
  GAP-1 'fixed-cell' 은 **DFT 에만** 걸린 정책(바로 다음 줄이 `UMA full relax`) ·
  GAP-2 UMA 기본 경로가 형상 무제한 `CellFilter` ·
  **GAP-3 `eos_sweep` 이 `atoms_ref` 를 안 바꿔 EOS V₀ 가 후속 탄성에 전달되지 않는다**(post-anneal 구조가 들어간다).
  → GAP-2·3 코드 이행 (`run_mlip_postproc.py --apply_eos_v0 --fixed_shape_relax`, selftest **14/14** 음성 5).
  GAP-1 은 README 에 적용범위 명시. **기본 동작은 안 바꿨다** — 미적용 시 record 에 경고가 박힌다.
- **BO 조건 감사** `db/properties/bo_conditions_audit_2026_09_13.json` — 카드에 **적힌 것**과 코드에 **있는 것**을 갈랐다.
  #1 ✅ · #5 ✅ · #3 🟡(독립 홉 사건 정의를 기존 도구와 **대조 안 함**) · #4 ⬜(분석 단계, 지금 불필요)
  · 🔴 **#2 — 카드 §1b 의 'O 3개가 서로 다른 P 에' 규칙이 빌더에 없다**(grep 0건).
- **⏭ 막고 있는 것 = 이 #2 하나.** 빌더 강제(패치) vs `planA.json` 수동 확인 — **1저자 선택**.
- **⏭ 비준 대기 8건**: 카드 v4 · `D-2026-09-13-…`(결정) · `cell_policy_gap` · `bo_conditions_audit` ·
  `static_pair_dft` · `static_pair_uma` · `cascade_axis_global_audit` · `cascade_reanchor` · `b2o3_mechanism_correction`.

**논문 에이전트 — 계보 9/9 완료 + MERGE 완료**
- #7 Nolan **2018**(*Joule* 2, 2016–2046) · #8 **Xiao** 2020(*Nat. Rev. Mater.* 5, 105–126) · #9 Lu 2024 digest 작성.
- ⚠ **계보 카드 #8 행의 서지가 틀렸었다** — 1저자는 **Yihan Xiao**, 교신은 **Ceder**(Meng 아님),
  "Wang" 은 **Samsung**. ⇒ *"Cronk 2026 과 같은 Meng 그룹"* 연결 **무효**. inbox #104 `Bai2026` 에 이은 **두 번째 파일명 오기**.
- ⚠ **#7 은 2018 이라 #4(2019)·#5(2021)의 *조상*이다** — "방법 교과서" 는 후속이 아니다.
- ★ 우리 `interface_reactivity` 산물 5종이 전부 #8 에 예측으로 있고 **4종은 실험 관측까지** 붙는다 — 계보 8편 중 첫 지점.
- MERGE 완료 (INDEX 3행 · comparison Reference key 3 + 축 A4·B3·E1·F1 + J-7 블록 3 · 계보 카드 3행, `⏳ 대기` 0).
- 🔴 **형제 digest 충돌 3건은 합치지 않고 카드로 뺐다** — `kb/questions/coating_lineage_sibling_conflicts_2026_09_13.md`.
  제일 위험한 것: **1.717 vs 1.72 가 우연인가** (#6 은 우리 1.717 이, #7 은 우리 1.242 가 문헌 limit 자리라 한다).
  **⏭ 다음 수는 계산 0** — 레지스트리에서 `reduction_limit_V`·`ocv_self_decomposition_V` 의 `method` 를 읽는 것.

**화면(webapp)**
- **`/cascade/rebuild` 신설** — `kb/projects/cascade_rebuild_log_2026_09.md` 누적 일지(발표용). `md_html` 서버 렌더라 결속 자동.
- `/methods` **§3-1 신설** + 용어집 `fixed_cell_eos` — 고정셀+EOS 규약, 대가인 편차응력, 탄성 Cij 에 무는 자리.
  ⚠ 초판에 *"모든 구조가 공유하는 성질"* 이라 썼다가 **BP 정정으로 철회**(허용할 뿐 강제 아님).
- ⛔ **webapp 테스트를 못 돌렸다** — 이 컨테이너에 flask 가 없고 V100 sparse checkout 에도 `webapp/` 이 없다.
  **새 화면이라 음성시험을 꼭 통과시켜야 한다.**

**서버 (2026-09-13 03:30 화면 실측)**
- **gabia** `el`(modelc_2x 탄성): **strain 2/12 완료**, `strain_22_p` 진행, 대기 9. **~15 h/점** · GPU **31,824 MiB**.
  ⇒ 남은 ~9점 ≈ **6일**. ⛔ **다른 GPU 작업을 얹지 마라** — 러너 `MINFREE=32000` 가드에 걸려 다음 점이 멈춘다.
- **kgy** `li2s_layer1_g2` seed1 quench 153/1050 ps (23.9 ps/h, ETA 37.5 h, 담금질 **1e+12 K/s**) + `modelc_box331_400ps` 2/9.
  ⚠ **gabia 의 `/data/work/runs/li2s_layer1`(담금질 5e+12) 은 대체된 옛 세대다** — 거기 seed2 가 멈춰 있는 것은 정상이다.
  (2026-09-13 에 이것으로 헛경보를 한 번 울렸다.)
- **V100** (runyour, `ssh v100`): 32코어·125 GB·**V100-PCIE-32GB**·901 GB 여유. QE 7.4.1 GPU + repo `~/lldvar`(sparse) +
  pseudo 4종 해시검증본 `~/work/pseudo`. **GPU 유휴.** ⛔ 탄성은 못 받는다(31.8 GB 필요, 총 32.8 GB) ·
  UMA turbo 도 못 쓴다(Volta 라 bf16/TF32 없음) · SEI 큐 = li3nd(37.7 GB) 도 못 받는다.

**규율 점검**: kb lint **0 errors** · canonical validator **0 위반** · `convention_check` **0 위반** ·
selftest `generate_dft_inputs` 51 · `run_mlip_postproc` 14 · `run_force_check_scf` 6 · `build_qe_neb_gpu` 11 · `nav` 통과.

### ⏭-NOW. 2026-09-12 기준 상태 (git log · selftest · 회신 원문으로 받침 — 서버 실측은 오전 값)

> ⛔ **오늘의 교훈 — 기록을 먼저 읽는다.** cascade 앵커·게이트를 이틀 붙잡았는데
> `cascade_pipeline_anatomy_2026_08_13.md`(게이트 2.8 %)·`uma_relax_check_hosts.json`(comp1_k444 가
> DFT 평형 19.55, UMA 유지 +0.06 %)·`b2o3_ehull_result.json` 2026-09-07 정정(B–O 없음)에 **답이 이미 있었다.**
> 같은 자리에서 §6→§7→§8→§9→§10→§11→§12 정정 7회. 원인은 매번 "원시 파일 전수 전에 결론".

**cascade — 재건 (수리 아님, 1저자 결정 2026-09-12)**
- 회신 **BN NO-GO**(카드 v1·v2) → 회신 **BO 조건부 GO**: 정적대조 2 SCF + 한 대비 파일럿 ≤30 런,
  **'UMA 내부 진단' 한정**. 원문: `kb/reviews/codex_BN_reply_*` · `codex_BO_reply_*`. 카드 정본 **v3**
  `db/properties/cascade_rebuild_estimand_card_v3_2026_09_12.json` (v1·v2 보존, proposed — **1저자 ratify 대기**).
- host 교체: canonical(20.71, DFT 평형 **아님**) → **comp1_V0_k444 (DFT k444 평형 19.55)**. 재앵커 산술
  `cascade_reanchor_comp1k444_2026_09_12.json` — 단 'UMA 편향 ~0'·'가짜 basin'·'B₂O₃만 진짜 basin' 은 **가설**(BO).
- 도구 3종 준비 (selftest 통과): `run_force_check_scf.sh` 응력 완료검사 **6/6** · `substitute_compound.py`
  `--index_plan/--emit_index_plan` **16/16** · `generate_dft_inputs.py --static_pair/--compare_static_pair` **47/47**.
- **⏭ 다음 한 수 = `scratchpad/static_pair_sequence.md` ①→⑤**: gabia 블록(`static_b_geom_gabia.sh`, tmux `sab`)으로
  (b) 기하 + UMA 단일점 → scp → `--static_pair` → 러너 2점(kgy/gabia, pw.x·UMA 동시 금지) → `--compare_static_pair`
  → **회신 BP**. 파일럿(P1 Al₂O₃ / P2 Al₂S₃ @ Li_24g·S_16e, 공통 부모 2·속도 2·온도 3)은 ⑤ 뒤.
  ⚠ 빌더에 '16e O 3개가 서로 다른 P' 규칙 없음 — planA.json 손으로 확인.
- 강등: v23 3,615행 = 탐색 자료. 4축·front 39·`de_post_anneal` 판정 금지. 681 구조는 자산이나 새 표본 아님.
  `cascade_base_strain_2026_09_12.json` **superseded**(§12).

**b2o3 — 기전 서술 정정** (`b2o3_mechanism_correction_2026_09_12.json`, proposed)
- ⛔ 철회 "B 가 사면체를 싫어해 좌절". 실측 B58/B59 = **삼각 BS₃**(S 1.80–1.85, 4번째 이웃 Li), **B–O 0개**, O 는 P 인산염.
  고친 기전 = **B·O 분리**(열역학은 보레이트를 원함). 협업 md **v2** 발송(`BO-LPSCl 기전 제안 v2.md`) — v1 폐기.
- 포논 = **Γ점·셀폭 5.7/5.7/57.6 Å** 한계 명시. 전단 −2.87 은 같은 셀 → 아티팩트 의심. gabia `el`(QE 탄성) 결과 대기.
- cascade 오염과 **격리 확인**: b2o3 는 modelC host·DFT·V/atom 19.03 — canonical 안 거침. cascade 의 B2O3 52원자 행은 별개.

**서버 (오전 실측, 갱신 필요)**: gabia tmux `el`·`qe`·`w` 생존, GPU 100 % 41 GB(QE), UMA 프로세스 0. **⇒ (b) 블록은 QE 끝난 뒤.**
**논문 에이전트**: 계보 9편 중 **6 완료**, 남은 #7 Nolan 리뷰 · #8 Banerjee · #9 Lu 2024(본문 수령).
**비준 대기(1저자)**: 카드 v3 · `cascade_axis_global_audit`(BO 정정 반영) · `cascade_reanchor` · `b2o3_mechanism_correction`.

### ⏭-NOW. 2026-09-11 17:30 기준 **실측** 상태 (ps·nvidia-smi·tmux·git log 로 받침 · 14:40 판을 갱신)

> ⛔ **오늘의 교훈이 하나뿐이다 — 던지기 전에 서버를 본다.**
> 같은 실수를 **두 번** 했다. ① 힘 대조 파일럿을 아침 내내 다시 돌렸는데 tmux `fcgap` 에
> 09-09 완주 기록이 있었다. ② modelc 갭 nscf 를 다시 돌리려 했는데 gabia 에 09-03 완주본이
> 있었다. 둘 다 **계산이 아니라 기록이 밀린 것**이었다. `tmux ls` · `pgrep` · 런 디렉터리
> 전수는 30초다.

**▶ 지금 돌고 있는 것 (셋)**
- **gabia 탄성 — ⏸ 정지 (2026-09-11 18:50).** V0_relax 가 `forc_conv_thr 1e-4` 에 21 BFGS·809 SCF·12 h 동안
  |F| 2.5–3.2e-3 으로 진동만 했다(재점검 2번 갈래 만료). 박제 `/data/work/runs/elastic_modelc_2x/PAUSED_0911_1850/`
  (SHA256 기록). 개정안 `shear_b2o3_vs_lpscl16_2x_amendment_2026_09_11.json`(proposed · 관측 후): forc 1e-3 · etot 1e-5
  **두 계 동일**, PAUSED 기하 승계, strain 점당 60 BFGS 게이트. **1저자 비준 뒤, Li₂S 1층이 끝난 뒤** 재시작 (pw.x·UMA 동시 금지).
- **gabia Li₂S 1층 — ▶ 시작 (18:55 경)** `tmux l1` · `/data/work/runs/li2s_layer1/{A,control_li7ps6}/seed1..5` ·
  `melt_quench_uma.py` NPT 1200 K 100 ps → 10¹² K/s 900 ps → 300 K 50 ps · 시드당 ~6 h → 약 2.5 일. 판정 지표는 카드 §2 (결과 보기 전 고정).
- **kgy lpsocl MD — ✅ 마감 (값).** 9/9 완주 → 게이트 전부 충족 → `lpsocl_box331_closed_2026_09_11.json`.
  **Ea(3×3×1 cell-conditioned) = 0.180 ± 0.002 eV** (gen2 첫 등록, `MD_Ea_eV/lpsocl_box331_cell_conditioned`).
  C2 8/9 (600 K = s2·s3, R1) · C2b inter-cage 20/55/94 홉/이온 · C6 census 9/9 rigid(β 경보 3칸은 '이탈 없는 저β') ·
  C3 compatible (ΔEa −0.024, CI [−0.039, −0.008] ⊂ ±0.050 — 구간이 0 을 벗어나 다르니 '완전 직선' 은 금지) · C4·C5 충족.
  ⚠ 관측 후 개정(BL) 뒤의 마감 · ③ STO Ea 는 1저자가 봤을 가능성(tail -40 기록) — 결과 파일에 명시. 외부 리뷰 아직 없음.
- **kgy 힘 대조 — ✅ 판정 완료 (20/20).** `R = dF(b2o3)/dF(modelc) = **0.951**` (상대 0.943) ≤ 문턱 1.25
  → 봉인문구 **"두 계에서 UMA 의 골격 힘 정확도가 비슷하다"** — 조성 특이 포텐셜 결함 가설이 약해진다.
  b2o3 0.4198 / modelc 0.4417 eV/Å · cos 0.880/0.893. 기록 `b2o3_uma_vs_dft_force_result_2026_09_11.json` ·
  판정원장 `A-2026-09-11-b2o3-uma-force-contrast` (**diagnostic_unbound** — 인용 자격 안 바꾼다).
  ⛔ b2o3 전도도 축 인용 불가·β 게이트 not_assessed 는 **그대로**. ⚠ 봉인 밖 관측: 두 계 **모두** 상대 오차 0.53–0.56 —
  'modelc 는 믿고 b2o3 만 의심' 구도의 한 다리가 빠진다. 다음: ① 원소별 dF 회수(B·O 가 특히 나쁜가) ② MP 완화
  구조(in-distribution) 몇 점으로 0.42 가 온도 탓인지 화학 탓인지 가르기.
- **kgy Nd DOS** — PID 2400966 `run_gap_nscf_gabia.sh DOS=1 ndo_lpscl16_n5fu_O-distributed`.

**⏸ 되살릴 것**
- **SEI 큐** — 어제와 동일. 탄성이 끝나야
  `cd /data/work/repo && tmux new -s sei -d 'bash tools/sei/restart_qe_relax.sh --run'`.
  r2 박제 `/data/work/runs/sei_control/li3nd_mp-976264_p333_r2/PAUSED_0910_2304/`
  (step 40 · |F| 0.032609 · E −14652.33022106 · `.bfgs` sha 3feb4c36).

**✅ 오늘(09-11) 닫힌 것**
- **LPSOCl 3×3×1 캠페인 마감 (값)** — 위 '지금 돌고 있는 것' 항목 참조. 회신 BL 의 GO 항목 전부 이행(개정안 비준 · 도구 2판 · C2b 계수 · C6 census · C3).
- **Li₂S 카드 1층 개정(b)** — 타깃 a-Li₃PS₄·LiCl / a-Li₃PS₄+LiCl, a-Li₇PS₆ 대조잡. 조성 **3:5:2 (2 = VGCF)** 1저자 확인. 1저자: "논문처럼 Li₃PS₄ 쪽을 파자".
- **탄성 modelc_2x V0_relax 정체** — `forc_conv_thr 1e-4` 에 21 BFGS·800+ SCF, |F| 2.5–3.2e-3 진동(12 h). 재점검 2번 갈래 만료. 제안: 박제·정지 → 1층(UMA) → 두 계 모두 1e-3 으로 개정(관측 후·비준) 재시작. ⚠ 탄성 사전등록 무효조건 'pw.x·UMA 동시' 라 1층은 정지 뒤에만.
- **SDCP C-12 v41 발송 (1저자, 17:00 경) — v40 교체·폐기 통지.** v40 은 census/n_total 이 러너 작업폴더
  `_hostpool/` 을 잡 폴더로 세어 **첫 VASP 전에 멈췄다**(수정 `f90e82e63`·`fd16f0c52`, e2e selftest 에 재현 추가).
  v41: 잡 19개 지문 `8a7ae28f` 동일 · **잡 폴더 바이트 동일**(v40 zip 과 diff 0) · zip sha256
  `76d76d50e4da…` · 커밋 `521e18358`(IDENTITY/SEND_MAIL/zip). 차이 파일 = census.py · run_staged.sh ·
  MANIFEST.json · README_REQUEST.md · SUBMIT_CONTRACT.md(시작 전 확인·회신 절, v40 엔 없었음 — 메일에 밝힘) ·
  governance/decisions.json 사본(추가 결정뿐). 렌더러에 `--changes_md` 추가(분기 없는 교체판은 렌더 거부).
  **보고자 회신 대기.** gabia 미추적 `db/properties/neb_*.{log,xyz}`·`prospective_basins_…json` 은 별건.
- **litdb: Cronk 2026 Nat. Commun.** (파일명 'Bai2026' 은 오기) — 같은 DOI 의 두 번째 읽기축
  `cronk2026_lis_cathode_interphase_chemistry` (`19caadd6b`). LPSCl@Li₂S 카드 함의: 결정 Li₇PS₆ 배제 ·
  Li₂S 복합체 σ/Ea 는 문헌 공백 · 1층 조성 후보 2안(비정질 Li₃PS₄·xLiCl / Li₃PS₄+나노 LiCl) 은 1저자 판단 후.
- **gap 원장 4/4 해소 · N 항목 닫음.** modelc 실행본이 gabia
  `/data/work/runs/gap_nscf/modelc/nscf_gap.{in,out}` 에 있었다 — `occupations='fixed'` ·
  `K_POINTS 8 8 2` → **68 irr**(정본 일치) · VBM 2.4447 / CBM 4.5436 / **gap 2.0989**
  (정본 2.099, 소수 넷째 자리). ⇒ 네 계가 같은 `gap-fixedocc-eigenvalue-v1` 등급.
  **논문 표에 단서 없이 나란히 쓸 수 있다.** comp2 2.04 는 여전히 다른 줄.
  ⚠ 사본이 gabia 한 곳뿐(`needs_duplication`).
- **힘 대조 카드 §4 3판 비준** (`content_digest 87091598…`). `fixed` → `smearing/gaussian`.
  근거: b2o3 **0 K −TS 0.000** vs **700 K −TS −0.00318 Ry** matched 대조 —
  갭이 닫힌 건 조성이 아니라 **온도** 탓이다. `fixed` 는 nbnd=nelec/2 로 여유 밴드가 0 이라
  그 상태를 표현할 수 없다. beta 0.05~0.2 · ndim 8~16 · maxstep 400~600 **전부 실패**했다.
  ⛔ **smearing 종류가 갈랐다**: gaussian 49회 수렴 / **mv 118,698 Ry 발산**.
- **도구 3건** — `generate_dft_inputs` `--help` 가 철회된 local-TF 를 권하고 있었다 /
  `--smearing` 기본 mv → **gaussian** · `scf_from_xyz` 의 mv 하드코딩 제거(manifest 가
  호출부 값과 무관하게 "mv" 라고 거짓말했다) / `prereg_ratify` 가 `record` 만 봐서
  `kind:"estimand"`(=`card`) 문서의 **비준 자체를 막고 있었다**.
- **결정문 드리프트** — `D-2026-09-08-b2o3-uma-vs-dft-force` 의 statement 가 1판
  (800·1000 K · 온도 2축)으로 3일간 남아 있었다. 카드 기준으로 맞췄다.

**⏭ 바로 다음 (순서 있다)**
(17:30: 1 대조 잡 ✅ 통과 · 2 v2 20점 ✅ 기동 — 남은 건 3 과 아침 `--collect`.)
1. **대조 잡 판정** — `~/work/runs/fc_control_smear/modelc_2_t10ps` 실행 중(GPU, 회당 ~13 s).
   좌표해시 `bf6710fec368b7b8` 이 본배치와 **일치 확인됨**(§8 무효조건 1번 통과).
   `-TS` ~0 이면 대조군이 안 흔들린 것 → 2번으로. 크면 그 크기를 결과 파일에 적고 진행.
2. **힘 대조 20점** — ⚠ **입력 재생성부터.** 본배치 20점의 scf.in 은 local-TF 철회
   **9분 전** 생성물이다(러너 09-08 22:53:30 / 철회 커밋 23:02:32). 새 디렉터리
   `force_check_700K_v2` 에 만든다 — 옛 배치는 실패 증거라 덮지 않는다.
3. **ICOHP·DOS CSV 원장 등재 + claim 결속** (아래 남은 사무).

**⛔ 남은 사무 (짧다)**
- ICOHP·DOS CSV **원장 등재 + claim 결속** — 인용 제한 셋을 값 요소 *안*에:
  P–S −6.288 을 `ICOHP_PS` 와 못 섞음(방법 대조 안 함) · Rietveld 유래 대조군이라
  main track(cfg141)으로 못 옮김 · frozen-4f 라 4f 주장 불가 · DOS **곡선**은 irr 10 k
  tetrahedra 라 표시용(갭·성분비는 유효).
- `elastic.json` 의 **b2o3_champion 에 setup/strain_step/n_scfs 가 없다** (나머지 넷은 있다).
  2026-07-03 판의 입력이 어디에도 없어 그 Cij(K 27.02 포함)는 설정 미확인으로 남는다.
  canonical B0 24.48 은 별개 EOS 라 무관.
- **`gap2_{b2o3,modelc2x}`(156·160원자)는 세워뒀다** — 힘 대조와 **다른 셀**이라 카드의
  대조 잡이 아니다. kgy GPU 에서 OOM(128원자는 되고 160은 안 된다). 큰 셀 갭은 별건.
- **kgy 클론이 셋**이다: `~/lldvar`(정본) · `~/work/Yonghoon-DEM-DFT`(낡음) ·
  `~/Yonghoon-DEM-DFT`(**SDCP 원고 브랜치**). kgy 블록은 `~/lldvar` 만 쓴다.
  그리고 `python3` 은 `/bin/python3`(시스템)이라 **`$CONDA_PREFIX/bin/python`** 을 쓴다.
  tmux 서버가 7월부터 떠 있어 새 세션이 **옛 환경**을 물려받는다 — env 를 명령 문자열 안에.

<!-- 아래는 2026-09-10 판 (이력) -->
### ⏭-NOW(이력). 2026-09-10 23:20 기준 **실측** 상태 (ps·nvidia-smi·git log 로 받침)

**▶ 지금 돌고 있는 것 (둘)**
- **gabia 탄성 26잡** — `tmux el` · `/data/work/runs/elastic_{modelc_2x,b2o3}` · pw.x 30.9 GB.
  modelc_2x V0 relax SCF 3회차에서 시작. 러너 `tools/elastic/run_elastic_relaxedion_gabia.sh`
  (SYS=modelc_2x → b2o3 순차), 감시 `tools/elastic/watch_elastic.sh`. **2~4일.**
  사전등록: `db/properties/shear_b2o3_vs_lpscl16_2x_prereg_2026_09_10.json` (판정 네 갈래 봉인).
- **kgy 힘대조** — b2o3 9점 재시도 (`~/work/runs/force_check_700K`).
  아침에 `--collect` 20/20 → `force_contrast` R.

**⏸ 오늘 멈춘 것 — 되살려야 한다**
- **SEI 큐 전체 정지.** `tools/sei/restart_qe_relax.sh --run` 드라이버를 죽였고(GPU 양보),
  r2·r3 를 `prefix.EXIT` 로 깔끔히 종료했다. r2 박제:
  `/data/work/runs/sei_control/li3nd_mp-976264_p333_r2/PAUSED_0910_2304/`
  (step 40 · |F| 0.032609 · E −14652.33022106 Ry · `.bfgs` sha 3feb4c36).
  ⛔ **탄성이 끝나야** `cd /data/work/repo && tmux new -s sei -d 'bash tools/sei/restart_qe_relax.sh --run'`.
  먼저 걸면 드라이버 가드(GPU_FREE_MIB=20000)가 탄성 잡 사이 틈에 끼어들어 둘이 서로 민다.

**✅ 오늘 닫힌 것**
- **ndo_lpscl16 n5fu ICOHP** — spilling 1.75 % · **Nd–P 쌍 없음** · 배위수가 조성을 재구성
  (P 3개 전부 PS₃O · Nd 2개 전부 NdS₅Cl) · P–O −8.416 이 lpsocl −8.41 과 일치.
  → `db/properties/ndo_lpscl16_n5fu_icohp_2026_09_10.json`
- **DOS/PDOS** — gap 2.1616 (fixed-occ) · CBM 에 Nd 없음(S p 40 % + P s 25 % + Li p 16 %).
  CSV·PNG 가 `db/properties/ndo_lpscl16_n5fu_*` · `docs/figures/ndo_lpscl16/`.
- **b2o3 셀확장 진단** — 회색(판정 없음). 그리고 같은 날 감사가 그 해석을 좁혔다
  (`b2o3_vs_modelc_framework_fair_2026_09_10.json`): **"b2o3 고유" 는 공정 비교에서도 산다**
  (온도별 대면 4/4 분리) · 인용해 온 800 K 기준선 **0.79 는 P 가 만든 값**이라 modelc 과
  나란히 쓸 때는 {Cl,S} 기준 **0.66** · 온도 단조성 없음(900 K 0.21/0.77/0.29).

**⛔ 남은 사무 (짧다)**
- ICOHP·DOS CSV **원장 등재 + claim 결속** — 인용 제한 셋을 값 요소 *안*에:
  P–S −6.288 을 `ICOHP_PS` 와 못 섞음(방법 대조 안 함) · Rietveld 유래 대조군이라
  main track(cfg141)으로 못 옮김 · frozen-4f 라 4f 주장 불가 · DOS **곡선**은 irr 10 k
  tetrahedra 라 표시용(갭·성분비는 유효).
- `elastic.json` 의 **b2o3_champion 에 setup/strain_step/n_scfs 가 없다** (나머지 넷은 있다).
  2026-07-03 판의 입력이 어디에도 없어 그 Cij(K 27.02 포함)는 설정 미확인으로 남는다.
  canonical B0 24.48 은 별개 EOS 라 무관.

**오늘 고친 도구 (전부 우리 도구끼리 관례가 갈린 것)**
`<prefix>_dos.dat` vs `.dos` · `_pdos.` vs `.pdos.` · `E-EF` vs `E_minus_Ef` · repo 두 벌 ·
plot_dos 가 스무딩 없음(family σ 0.15) · plot_dos 가 y 자동배율을 창 밖 준core 델타에 맡김 ·
plot_dos 가 **DOS-threshold 갭을 인용 가능한 수처럼 라벨에 박음**(→ `[fixed-occ nscf]` 결속) ·
msd_diffusive_check 의 save_fs 가정·thin 표기 죽은 코드·라벨 중복 · 탄성 VRAM 가드 14000→32000(실측).

**2026-09-07~08 에 들어와 이 원장이 모르고 있던 것** (전부 `db/governance/decisions.json` 에 active):
- `D-2026-09-08-lpsocl-box331-closure-conditions` — LPSOCl 3×3×1 400 ps 9런 **닫힘 조건 확정**
  (아레니우스를 하나도 그리기 전에). C3 = ΔEa 직접계산 · δEa 0.050 eV.
  → `db/properties/lpsocl_box331_closure_conditions_2026_09_07.json`
- `D-2026-09-08-cascade-d-rel-estimand` — cascade 보고량 카드 비준 (아래 ⏭-2)
- `D-2026-09-07-b2o3-md-closure-retrospective` — b2o3 **UMA-MD 전도도 축 전체 마감**(D·Ea·σ·구간 Ea
  전부 인용 불가, 인용 가능한 수 0개) · `D-2026-09-07-b2o3-cell-expansion-diagnostic`(재개용 사전등록) ·
  `D-2026-09-08-b2o3-uma-vs-dft-force`(골격 creep 힘 대조, 결과 보기 전 봉인)
- 실측 재기동: `kb/projects/restart_runbook_2026_09_07.md` — **지금 무엇이 어디서 도는지의 정본**
- 규율: QE-GPU 런타임은 **`ldd` 로 바이너리에게 묻는다**(CLAUDE.md · `tools/doping/run_force_check_scf.sh`)

</details>


### ⏭-0. SDCP doped 재개 — **회신 R4 조건부 GO · Stage A 는 1저자 결정으로 정지** (2026-08-28 등록 · **2026-09-09 갱신**)

> ⛔ **2026-09-09 정정 — 아래 "▶ ORCA 8잡 실행 중" 은 사실이 아니었다.**
> 2026-09-07 실측(`kb/projects/restart_runbook_2026_09_07.md` §1·§3-2): desktop 의 Stage A
> **ORCA 프로세스 0개**, 재부팅 **전에도** 안 돌고 있었다. 실제로 이 캠페인에서 돈 것은
> `gs4`·`gs5` **둘뿐**이고 — `gs4` 수렴 완료(cyc 138 · `conv=1` · E −10051.702558950057 Eh),
> `gs5` 는 `rc=143`(=128+15 SIGTERM, 09-05 15:44경 밖에서 죽음) — **`gs0`–`gs3`·`gs6`·`gs7`
> 은 시작도 안 했다.** 종전 기록의 "gs0·gs1 완료" 는 **미확인**으로 둔다(0 이라고 적지 않는다).
> ✅ **1저자 결정 (2026-09-07): gs 는 돌리지 않는다** — *"gs는 돌리지말자, 굳이인거잖아"*.
> 근거: gs* 는 Stage B 의 부모 구조용인데 Stage B 가 회신 R4 **NO-GO** 이고, 원고 Figure 2e
> 는 gabia 의 doped n=6 이 답하며 그 경로는 gs* 를 안 읽는다. `gs4` 는 `DONE` 으로 남긴다.
> **재개 조건**: 그 전제(Stage B NO-GO · doped 경로가 gs 를 안 읽음)가 깨지거나 **중성 대조**가
> 필요해질 때. 그 밖의 이유로 다시 열지 않는다.
- 회신 R3: 실측 fail-open 5건 (seed 미강제 · 미이완 부모 수용 · dependency 문장뿐 ·
  analyzer fail-open · hybrid 미배선) + **관측량 회수 계약 P0** (Hirshfeld/UNO 입력 부재).
- ✅ 전건 구현 (`build_v7c_trimer.py` 재작성 3차): receipt 3중 결속 · seed/dmin 강제 ·
  depends_on + DEPENDENCY_NOT_MET · analyzer 양성증거/중복적발/PENDING 비영 ·
  Hirshfeld+UNO UCO 계약 · localization class 사전규칙 + remap validator ·
  hybrid 조성별 그룹 + NoAutoStart · --compare METHOD_DEPENDENT.
  **selftest 40건 = R3 GO 요건 9 의 1:1 봉인.** 실물 8-seed stage A 성공
  (고유 torsion 8벡터 · 전 접합 dmin ≥ 2.04 Å).
- ✅ **회신 R4 접수 (2026-08-29)** — `kb/reviews/codex_R4_doped_reopen_impl2_reply_2026_08_29.md`
  **판정: 중성 Stage A 8개 ORCA Opt 조건부 GO / Stage 0·Stage B·hybrid 전부 NO-GO.**
  검증 고정점 커밋 `096122b`. selftest 40건은 통과했으나 **별도 공격 재현에서 fail-open 다수** —
  R2(문서만 봄) → R3(실행해 봄) → R4(공격해 봄) 로 검사 강도가 한 단계씩 올라왔고 매번 걸렸다.
  - 새 위험 4: hybrid 가 **vertical XYZ 로 SP 생성**(adiabatic 최종구조 아님) · Opt 에
    `StabPerform` 없음(BS 는 SP 도 면제) · 예시 `--neutral_xyz` 경로가 **시작구조를 덮어씀** ·
    실제 cycle 은 4-leg 이 아니라 **6항**(`h1a·h1b·h2_s·h2_t·h2_bs·h0`).
  - P0-0~5 전부 **불충분**. 대표적 통과 사례: Löwdin 블록 없어도 OK · **UHF·+1·doublet 출력이
    neutral RKS 부모로 통과** · 주석 한 줄로 중복검사 우회 · 임의 문자열이 stable 증거.
  - localization 0.5/0.3 은 **라우팅 기준으로만** 조건부 수용. Hirshfeld 병기 + partition
    일치(`PARTITION_DEPENDENT`) + ring 별 집합 + BS 양·음 lobe 분리 필요.
- ~~▶ **ORCA 8잡 실행 중** (2026-08-31 실측: gs0·gs1 완료 · gs2 진행)~~ ⛔ **2026-09-07 실측으로 반증** (위 정정 블록). 🔴 gs2 가 gs0 보다 **137 meV 낮다**(미수렴) — 갈아타면 사후선택이라 gs0 로 간다. 집계는 **conformer 앙상블**이다: 두 극소가 창 0.030 eV 안이면 축퇴 집합이라 **최저값 단일 인용 금지** (`db/properties/sdcp_stageA_conformer_rule_2026_08_31.json`, proposed). ⚠ 실행 기계 표기가 문서마다 다르다(데스크탑 WSL vs gabia CPU) — 확인 필요.
- ▶ 종전 문구(참고): **데스크탑 ORCA 8잡뿐** (조건 6: SHA 동결 · `--allow_*` 전면 금지 ·
  읽기전용 정본 + seed 별 scratch · 시작/최종 XYZ 파일 분리 + SHA·ORCA 버전·명령 기록 ·
  builder 파일 SHA · **이 결과로 Stage B 를 열지 않는다**). GPU 자원과 경합 없음.
- ⛔ Stage B 의 열쇠는 계산이 아니라 **P0-2~5 재수정 + 회귀시험 6**
  (교차-seed/wrong-state receipt · localization 누락·행 재배열 · duplicate→dependency ·
  BS 안정성 · adiabatic 최종구조 hybrid · 빈 method 비교).

### ⏭-1. T13 확인 — ✅ **판정 완료 (2026-08-29)** — 본문은 이 파일 맨 아래 `## ✅ 닫힌 항목` 절로 옮겼다 (2026-09-09). 요지: 창 2–50 ps 는 200 ps 궤적 안이라 **길이는 문제가 아니었고**, 대신 **셀이 D 를 1.79배** 움직인다.

### ⏭-2. 39설계 D_rel 측정 — **회신 AL = NO-GO 유지.** 해제조건 8건 중 **5건 이행(#1·#2·#2b·#5·#6) + #7 봉인**, 남은 것은 **#3·#4·#8** (2026-09-09 갱신)

> ✅ **2026-09-08 비준·이행 (여기 반영, 종전 "7건 미이행" 은 낡았다)**
> - **#1·#2b·#5·#6 = 보고량 카드로 확정** — `db/properties/cascade_d_rel_estimand_2026_09_08.json`
>   (`status: ratified`, 1저자 비준 14:11Z) · 결정 `D-2026-09-08-cascade-d-rel-estimand` **active**.
>   · 보고량 = `D_rel(design, host)` = D*(design)/D*(host), **600 K · 2–50 ps 창 · cell-conditioned**.
>   · 설계의 대표 = **점수 중앙값을 낸 실제 행 하나**(행별 `score_row = 3·m+b` → 그 행의 구조·좌표
>     sha256·anneal seed 를 박고 MD 는 그 구조로 돈다). 짝수 복제본은 좌표 sha256 사전순 앞.
>   · **삭제된 것**: 300 K σ 게이트 · Deng **0.90 문턱** · 2온도 외삽 · `|ρ|<0.2 ⇒ 축 근거 없음`.
>   · 판정은 ρ̂ 단독 금지 — **ρ̂ + Fisher 95 % CI + 유효표본수**(클러스터 보정)로 보고하고,
>     n=39 로는 **±0.2 등가 반증 불가**(n≥69 필요)를 결과 보기 전에 선언했다.
> - **구현**: Step 1 `8c9338c96`(aggregate_designs → 대표 행 선택) · Step 2 `46566ca64`(어닐 seed·구조해시를 축 CSV 까지).
> - **#7 봉인 완료**: `db/properties/cascade_seal_v2_2026_09_08.json` (`label: v2_2026_09_08`,
>   sealed_at 2026-09-08T14:41:28, 미정 규칙 0건) · 커밋 `93d1eb98b`→`3e4e1492b`→`c221ac933`.
> - ⛔ **캠페인은 아직 승인되지 않았다.** 카드가 정한 것은 **무엇을 재는가** 뿐이다.
>   남은 해제조건 **#3(전 시드 end-to-end 재실행) · #4(label-blind v2 동결) · #8(39 밖 sentinel 파일럿)**.
>   금지 서술은 카드 §5 — 300 K σ·σ비·0.90 게이트, 2온도 외삽 300 K, `|ρ|<0.2` 근거,
>   bulk Ea/D, **v1 의 front·순위**, MLIP 순위를 물리 예측으로 읽는 것.

대상·견적: `db/properties/d_rel_targets_2026_08_28.json` (Pareto front 39, CSV sha256 포함).
규약 **600 K · 200 ps · 1시드 · 2×2×2**, 처리량 실측 25 ps/h → **312 GPU-h ≈ 2GPU 6.5일.**
✅ T13(2026-08-29)이 **1시드·200 ps 를 실측 확인**했다 — 길이는 증량 불필요.
🔴 **그러나 2×2×2 셀 수렴은 확인 안 됐다** (2×2×2 vs 3×3×1 = 14.4 %, 정합 두 시점).
전 설계가 같은 셀이면 **공통 편향은 비에서 상당 부분 상쇄**되지만, T13 이 "편향은 계마다
다르다" 를 실측했으므로 그 상쇄는 **가정이지 검증이 아니다** — 착수 전 표기 필요.
⚠ 조건 셋: 전 설계가 **같은 창(2–50 ps)** · **같은 셀(2×2×2)** · **두 창 병기 보고**.
~~축은 `D_rel_vs_host`(host 대비 비), 게이트 **0.90** (Deng 2026 의 σ 손실 7 % 허용 / 31 % 실패 사이).~~
⛔ **폐기 (회신 AL P0-5 · 2026-09-08 비준 카드 §1)** — Deng 의 7 %/31 % 는 **표면 코팅 LPSC 의 상온
pellet EIS** 라 벌크 25 % 치환 문턱으로 옮길 외적 타당성이 없다(물리 게이트가 아니라 임의 운영 cutoff).
tracer D 는 σ 게이트가 아니다. 현행 축은 **`D_rel`(600 K · 2–50 ps · cell-conditioned)** 이고
게이트 문턱은 없다 — 판정은 ρ̂ + CI + 유효표본수다. 정본: `db/properties/cascade_d_rel_estimand_2026_09_08.json`.
⛔ 절대 σ 로 되돌아가지 말 것 — `sigma_300K_S_cm_NE` 는 도구가 거부한다(인용 금지 규율).

🔴🔴 **2026-08-30 — 예측기가 자기 자신을 재현 못 한다 (새 계산 0)**
`db/properties/cascade_axis_retest_2026_08_30.json` · 재현 `axis_corr_csv.py --stability`
- 각 설계에서 점수가 매겨진 행 3개는 **한 시드 안의 x020/x050/x100** 이다 —
  배치가 아니라 **같은 구조의 재평가**다 (`screen_de_per_atom` 7자리 일치가 물증).
- 그런데 재검사 상관이 낮다: 예측기 `li_mobility_score` **ρ ≈ 0.22**,
  `bvs_li_proxy_score` **ρ ≈ 0.08**, 탄성 G 0.31, Pugh 0.26, 이동부피비 0.31.
  ⇒ **사전등록 문턱 |ρ| ≥ 0.35 를 예측기가 자기 자신과도 못 넘는다.**
- 같은 100설계에서 재평가만 바꿔 Pareto 를 다시 뽑으면 front 겹침 **Jaccard 0.23–0.27**
  (크기 33/38/37 vs 정본 median 29). front 구성원 대부분이 바뀐다.
- ⚠ 정본 재현은 정상이다 — median-of-3 재구현 front 가 사전등록 39설계와 **39/39 일치**.
  불안정한 것은 규약이 아니라 **그 규약이 딛는 축**이다.
- ⇒ 지금 던지면 실패 가지(|ρ| < 0.2 ⇒ '이동도 축 근거 소멸')가 **물리가 아니라
  재평가 잡음으로** 켜질 수 있다. 원인 진단(같은 구조에서 G 가 ±12 %) 전에는 안 던진다.
- 부수 실측: 큰 셀 단일시드 D RSD **8.4 %** ⇒ D_rel(1시드/1시드) RSD 11.8 %
  = 게이트 여유 10 % 가 **0.84σ**. 그리고 `D_rel(300)/D_rel(600) = exp(−ΔEa/k·600)` 이라
  600 K 게이트가 300 K σ 대리가 되려면 ΔEa < **5 meV** 여야 한다.
- ⛔⛔ **회신 AL 접수 = NO-GO** (312 GPU-h 본계산 **및 5×2 파일럿 둘 다 금지**).
  `kb/reviews/codex_AL_reply_cascade_d_rel_2026_08_30.md`
  - **내 '같은 구조' 전제가 틀렸다** — 동일성 물증으로 쓴 `screen_de_per_atom` 은
    **anneal 전** 값인데 축(BVS·G)은 anneal 뒤 `post_relax.xyz` 에서 계산된다.
    실측: 227 삼중쌍에서 anneal 전은 110개 일치, **anneal 후는 0개** (중앙 산포 6e-3).
    원인은 `run_anneal.py` 가 Langevin RNG·초기속도 seed 를 안 받는 것.
    ⇒ ρ 0.22·Jaccard 0.23–0.27 은 **파이프라인 재실행 불안정성**이지 metric 재현성이 아니다.
  - **P0-1** 39 target 이 합성 벡터다 (축마다 독립 중앙값 ⇒ 어느 실제 행에도 없다).
    이름을 구조 ID 로 쓰면 predictor(config A)와 D(config B)를 상관시킨다.
  - **P0-2** 집계식 불일치 — `median(3m+b) ≠ 3·median(m)+median(b)`.
    실측 **169/227** 설계가 다르다 (최대차 0.0696).
  - **P0-4** `|ρ|<0.2 ⇒ 축 근거 없음` **삭제**. n=39 에서 ρ̂=0 도 Fisher 95% ±0.31.
    ±0.2 동등성엔 n≥69 필요하고 39개는 독립도 아니다 (30 dopant·10여 구조환경).
  - **P0-5** tracer D 는 σ 게이트가 아니다 — σ비 = (n_Li 비)(D* 비)(H_R 비)이고
    Li 수가 host 24 대비 **18–28** 이다. Deng 7%/31% 는 표면코팅 pellet EIS 라 이식 불가.
    ⇒ 보고량을 **600 K 조건부 tracer D_rel** 로 한정하고 300 K σ·0.90 게이트는 **제거**.
  - **해제조건 8개** (회신 §실행 승인 해제조건) 를 다 채우기 전엔 안 던진다.
    파일럿도 39 밖 sentinel 이거나 blind 여야 한다 — rank-spaced 5×2 는 **격리 실패**.

**⛔ 아직 없는 것 (착수 전 필수)**
0. **재평가 잡음 원인** (위 🔴🔴) — 이게 먼저다.
1. **39설계 구조가 없다.** targets 는 이름·기술자만 있다 (`n_replicates: 15` = 배치 후보 수).
   host 2×2×2 + 39 도핑 셀을 만드는 빌더가 tools/ 에 없다 — `make_md_supercell.py` 확장 검토.
   ⚠ 배치는 `tools/doping/substitute_struct.py` 가 `np.random.default_rng(seed)` 로 만들어
   **시드 재현 가능**하지만 정본 CSV 에 `method` 열이 없다 — 어떤 method 로 만든 건지 모르면
   재생성 구조가 **점수를 매긴 그 구조라는 보장이 없다.**
2. **런처가 없다.** `run_lpsocl_md.sh` 계열은 계 하나짜리다. 39 × (host 1) 큐·중복가드·
   ledger 등재를 하는 캠페인 스크립트 필요.
⇒ "GPU 가 논다 = 바로 던진다" 가 **안 된다**. 던지기 전 준비가 하루치 있다.

### ⏭-3. 사전등록 채점 — **기준을 고치지 말 것**
`db/properties/prereg_d_rel_2026_08_28.json` 에 **라벨이 없는 상태에서** 순위를 얼려 뒀다
(예측기 `li_mobility_score`, 39설계 전부 채점 가능, CSV 해시 포함).
D_rel 이 들어오면 그 파일의 `성공기준_사전확정` **그대로** 채점한다:
- ~~주기준 `Spearman(predicted_rank, D_rel) < 0` 이고 `|ρ| ≥ 0.35 · p < 0.05`~~
  ⛔ **2026-09-08 비준 카드 §3 으로 교체** (`db/properties/cascade_d_rel_estimand_2026_09_08.json`,
  `D-2026-09-08-cascade-d-rel-estimand` active). 점추정 문턱 하나로 판정하지 않는다 —
  **ρ̂ + Fisher 95 % CI + 유효표본수**(환경 단위 블록 부트스트랩/cluster-robust)를 함께 보고한다.
  검정력 사전 고지: n=39 는 **진짜 ρ=0.35 여도 통과확률 약 50 %**, 80 % power 에는 ρ≈**0.47** 이 필요하다.
  ⚠ **이건 "측정 뒤에 기준을 고친 것" 이 아니다** — D_rel 은 **한 런도 돌지 않았고**(#3 미이행),
  카드가 *결과 보기 전* 시점에 비준됐다(status_history 가 순서의 증거). 바뀐 것은 **문턱이 아니라
  판정의 형태**이고, 예측기·순위 동결(`prereg_d_rel_2026_08_28.json`)은 그대로다.
- ~~실패 조건 `|ρ| < 0.2` ⇒ 이동도 축 근거 소멸~~ ⛔ **회신 AL P0-4 로 삭제** (2026-08-31 반영) — n=39 에서는 ρ̂=0 이어도 Fisher 95 % 구간이 ±0.31 이라 이 문턱이 '예측 못 한다' 를 뜻하지 못한다. 등가성을 주장하려면 n≥69 가 필요하다. ⚠ ⏭-2 에는 반영돼 있었는데 여기만 남아 같은 파일 안에서 충돌했다

⛔⛔ **측정 뒤에 기준을 고치면 이 기록의 의미가 통째로 사라진다.** 우리 acquisition 근거
(enrichment 1.22 p=0.43 · ordering 3.35)가 전부 retrospective 라서 만든 장치다 —
그걸 사후에 손보면 같은 자리로 돌아간다.

### ⏭-4. ⬇ **필요성 하 (2026-09-16 · 논문 방향 전환 — ⏭-NOW-k)** · Li₃Nd P0-2 control — **회신 I 가 "가장 급한 한 수" 라 한 것이 장부에 없었다** (2026-08-29 등록)
`kb/reviews/codex_I_reply_neb_hold_2026_08_27.md` §2 P0-2 · 실행순서 3 · §9-4 (L169/L318)
- **내용**: pristine 3×3×3 Li₃Nd 에 **대칭 끄고 rattle 2–3 시드 → 이완**.
  같은 Nd 재배열 패턴이 **공공 없이도** 나오면 ⇒ 원인은 공공이 아니라 **Fm-3m 셀 자체의
  q≈1/3 soft mode** 이고, 그때는 **끝점부터 다시**다 (MD 로 옮겨도 해결 안 됨 —
  같은 불안정 구조에서 낸 MD Ea 도 조건부 값이 된다).
- **왜 급한가**: cc333 3주 재개보다 **먼저**다. 회신 I 원문 — *"다음 한 수는 P0-2 control
  (pristine 3×3×3 rattle). 3주 재개보다 먼저다."* 3주를 던지기 전에 **끝점이 유효한지**를
  이게 가른다. 회신 I 표에도 `⏸ 미착수 — 이제 가장 급한 한 수` 로 적혀 있었다.
- 🔴 **까먹은 이유가 구조적이다**: 회신 I 안에만 있고 **이 파일에 항목이 없었다**
  (2026-08-27 → 08-29 사이 `grep "rattle\|pristine" kb/open_items.md` = 0건).
  리뷰 회신의 처방은 회신 파일에 두지 말고 **장부로 승격**해야 한다.
- **엔진**: cc333 relax 와 **같은 pw.x** 여야 한다. control 에 UMA 를 쓰면 방법이 바뀌어
  대조가 무의미해진다(재현시험 규율과 같은 함정). `tools/cascade/uma_relax_check.py` 에
  `rattle()` 이 이미 있으나 그건 UMA 경로 — DFT 쪽 rattle 생성기는 **없다**(신규 필요).
- **자원**: gabia A6000 유휴 + CPU 19코어 유휴. 돌고 있는 `nscf_gap`(modelc) 과 경합 없음.
- ⚠ **지금 돌고 있는 CPU 는 이게 아니다** — `pw.x -in nscf_gap.in`, cwd `/data/work/runs/gap_nscf/modelc`.
  P0-2 control 은 **한 번도 착수된 적이 없다.** (2026-08-29 시점 기록)
- ✅ **2026-08-30 착수 확인 — 지금 GPU 를 쓰고 있는 것이 이것이다.**
  `li3nd_mp-976264_p333_r0..r3` (rattle 시드 4). 실측: r0 ✓완료 `bfgs=0` ·
  E=−14652.03510974 · Fmax 1.6e-5 / r1 진행 `bfgs=13` · Fmax 0.0126 / r2·r3 대기.
  - ✅ **2026-08-31 갱신**: r1·r2 **진행**, **r3 미착수**.
    🔴 r1(−14652.03534)·r2(−14652.03576)가 r0(−14652.03511)보다 **낮다** ⇒
    r0 는 정지점이지 최소가 아니다. 다만 8.8 meV/108원자 = 0.08 meV/원자라 잡음과
    구별되지 않는다. ⇒ **결정적 관측량은 에너지가 아니라 Nd 변위 패턴이다** —
    r1~r3 가 서로 같은 방향인지, 그리고 공공(vacancy) 계산의 재배열과 같은지.
  GPU pw.x pid 4053765 · **37,736 MiB**.
  ⚠ r0 의 `bfgs=0` 은 이상이 아니다 — 무섭동 기준 구조라 처음부터 힘이 0 에 가깝다.
  ⚠ 화면의 **"van Hove 쓸이" 패널과 헷갈리지 말 것** — 그 캠페인은 08-28 에 끝났고
    GPU 를 잡은 것은 이 rattle control 이다 (2026-08-30 오판 사례).
  ⇒ 판정(같은 Nd 재배열이 공공 없이도 나오나)은 r1~r3 회수 후.

### ⏭-4b. ⬇ **필요성 하 (2026-09-16 — ⏭-NOW-k)** · li3nd 선행검사 체인이 **죽어 있다** — 화면이 이틀 감췄다 (2026-08-30 등록)
- **실측**: `pgrep -af run_prereq_chain` = **빈 출력**. 로그
  `/data/work/runs/prereq_chain_0828_0115.log` 마지막 쓰기 **08-28 02:20**.
  그런데 `watch_all.py` 화면은 08-30 까지 `🔄 진행 중` 이었다.
- **원인이 코드에 있었다**: `alive()` 가 문자열 `"-"` 를 냈고 **파이썬에서 `"-"` 는 참**이라
  그 절은 구조적으로 "안 돌고 있다" 를 낼 수 없었다. `elif not run` 가지(완주 판정·
  재기동 안내)는 **죽은 코드**였다. → 2026-08-30 수정(`Alive.__bool__`) + prereq 패널에
  로그 나이·GPU 3분기 진단 추가.
- **재기동** (⏭-4 의 rattle control 이 GPU 를 비운 뒤 — 리뷰 J5 는 동시 실행을 금지한다.
  여유 20,000 MiB 미만이면 스크립트가 알아서 기다린다):
  `nohup bash tools/sei/run_prereq_chain.sh --wait > /data/work/runs/chain3.log 2>&1 &`
- 🔴 **교훈**: 워처 출력은 **근거가 아니라 주장**이다. 판정에 쓰기 전에 실물
  (`pgrep` · 로그 mtime · `nvidia-smi`)로 받친다. 이번에 나도 화면만 보고
  "GPU 대기 중이니 죽일 필요 없다" 고 틀린 판독을 냈다.

### ⏭-5. 곁가지 (막히면 이것부터)
- **ESW 환원한계 규약** — `kb/questions/esw_reduction_limit_field_2026_08_28.md`.
  pymatgen 소스 확인은 끝났고(경계의 **아래쪽**을 집는다) 필드 분리 결정만 남았다. 정본 수치라 사람 확인 필요.
- **웹앱 서버 pull** — 2026-08-28 메모 UI(2열 배치·그림 첨부·코멘트 서식) 반영하려면 서버에서 pull.

---

### ⏭-6. 🟡 C-12 외주 VASP 번들 — **v41 발송 2026-09-11 (v40 교체·폐기 통지) · 보고자 회신 대기** (2026-08-31 신설 · 2026-09-11 갱신)

⚠ **이 캠페인이 장부에 한 번도 없었다.** Stage A(v2→v13)가 회신 AJ 이후 **C-12 로 개명**
되고 v14→v18 까지 갔는데, 리뷰 30라운드(N~AV)가 장부에 안 올라왔다. ⏭-4 가 적어 둔
교훈("리뷰 처방을 회신 파일에 두지 말고 장부로 승격")이 그대로 재발했다.

- **무엇을 재나**: LiNiO₂(104) 위 SDCP 단량체 vs perfluorodecane 조각의 **조각 간 대비 D**
  (사전 고정한 네 잡의 직접 대입). 개별 절대 흡착에너지는 보고하지 않는다.
- **지금 상태 (2026-09-11)**: **v41 발송** — v40 은 census `_hostpool` 버그로 보고자 쪽에서 시작 전에 멈췄고(잡 0개 실행), v41 은 같은 19잡·같은 입력(잡 폴더 바이트 동일)에 검사 스크립트만 고친 판. 상세는 ⏭-NOW '오늘 닫힌 것'. ⚠ 아래 v18 시점 서술은 이력이다.
- **(이력 2026-08-31) 지금 상태**: `sdcp_c12_v18` 봉인 완료 · **VASP 한 잡도 안 돌았다.**
  회신 AV = NO-GO (P0 4건 · P1 1건).
- **2026-08-31 이행 완료**: P0-1 `895af2ed` · P0-2 `1b3fbefc` · P0-3 `d29c322e` ·
  P0-4 `4aed52ff` · P1-5+해제조건⑦ `290513d3`,`ddc6d7ca`.
  해제조건 ①~⑦ 닫힘.
- ✅ **해제조건 ⑧ 닫힘 (2026-09-01)** — gabia 에서 v19 재생성 완료. v18 argv 를 `--out` 만
  바꿔 그대로 썼다. ZIP `c423b082…` · MANIFEST `6d8dd2f4…` · 커밋 `3817eb5d` · **git_dirty false**
  (v18 은 true 였다). verify_zip PASS(rc 0 · 해시확인 110/110) · 배포본 selftest **294/294**
  (v18 274) · 보고량 판정 검사 94건(v18 87) · 비UTF8 로케일 PASS.
  기록: `runs/sdcp_c12_2026_08_30/IDENTITY_v19.json` · 리뷰 **AY** 발송 대기.
- ✅ **회신 AY = NO-GO (P0 5건) → 전건 이행 · v20 재생성 (2026-09-01)**
  ZIP `e0fb9e14…` · MANIFEST `e1b935e6…` · 커밋 `1d03cae9` · 배포본 selftest
  **300/300**(v19 294 · v18 274). 잡은 16개 그대로 — 계산은 안 늘렸다.
  P0-1 이 핵심: AV 판이 launcher 우회를 **닫은 게 아니라 미룬 것**이었다
  (러너가 PATH 에서 mpirun 을 찾았다). 이제 봉인된 절대경로 + 상별 재해시 +
  영수증 8열 대조. P0-2 는 고치는 대신 **주장을 내렸다**(토큰은 소유권 증명이
  아니다). 보고량 이름은 1저자 결정으로 **E_ads**, 단서는 Methods 가 진다.
  기록: `runs/sdcp_c12_2026_08_30/IDENTITY_v20.json` · 리뷰 **AZ** 발송 대기.
- 🔴 **거버넌스 간선이 아직 안 닫혔다** — `D-2026-08-30-sdcp-c12-path` 가
  proposed 인데 전역 마감정책을 supersede 한다. 회신 AW P0-3 이 불허 판정.
  AZ Q5 로 '발송을 막는가' 를 물어 두었다.
- ⛔ **v18 을 돌리지 않는다.** 계산 추가는 필요 없다 — analyzer·runner·반송계약 수정과
  재생성만이다 (회신 AV Q6).
- ⚠ **잡 수의 정본은 MANIFEST/IDENTITY_v18(16잡)** 이다.
  `sdcp_c12_protocol_2026_08_30.json` 은 12·19 로 적고 있어 낡았다 (citation_hazards 등재됨).
- ⚠ **보고량 이름의 정본은 `sdcp_c12_claim_prereg_2026_08_31.json`** 이다. 프로토콜 §1 은
  "adsorption energy" 라 부르는데 claim prereg 가 그것을 금지어로 지정했다 — 번들에
  모순되는 사전등록 둘이 달려 있다.
- 🔴 **거버넌스 미등록**: C-12 보고량이 `db/governance/decisions.json` 에 없다
  (`grep -c c12` = 0). 세 사전등록 파일이 전부 "proposed — 사람이 ratify" 라 적었지만
  등록 자체가 안 됐다. CLAUDE.md 규율 위반.

### ⏭-7. 폴라론 S0 (ORCA) — 🔴 **회신 V = NO-GO · P0 5건** (2026-09-02 갱신)

- **회신 U (2026-09-01) = NO-GO — phase L 도 돌리지 말 것.**
  기록: `kb/reviews/codex_U_reply_polaron_S0_2026_09_01.md`. 리뷰어가 **직접 빌더를
  돌려 재현**했다 (UTF-8 selftest 152건 PASS · 생성 정상 확인).
- 🔴 **P0 아홉 중 둘이 같은 유형 — 합성 fixture 가 실물과 달라 결함을 숨겼다.**
  · π 판정식이 **좌표축 의존** — 이상적 p_normal 을 넣어도 0.34–0.67 이라 문턱 0.60 이면
    **완전한 π 궤도도 5/6 탈락**. 우리 fixture 가 축 정렬이라 안 보였다.
  · spin parser 가 `0 C:` 콜론을 강제 — 실제 ORCA 6.1 출력엔 콜론이 없다. fixture 가
    인위적으로 콜론을 넣어 가렸다.
  ⇒ **selftest 152건이 전부 통과한 채로** 그랬다. 이 캠페인의 fixture 는 **실물 ORCA
    출력 조각**이어야 한다.
- 나머지 P0: `%loc Randomize 0` → 공식 키는 **`Random 0`** · localized MO 에너지로
  core 거르기 불가(ORCA 가 orbital energy 없다고 명시) · 분석기에 **`ADEQUATE` 경로
  자체가 없음**(폐기한 전체-pilot verdict 를 냄) · basin 수가 **job 이름 순서**에 따라
  1 또는 2 + 전역 α↔β 반전을 다른 상태로 세어 `basin ≥2` 를 **거짓 충족** 가능 ·
  restart 가 에너지를 원래 불안정 출력에서 계속 읽음 · 미관측 positive control 을
  `NO_VALUE` 가 아니라 방법 실패로 바꿈 · 생성물이 S0 사전등록이 아니라 **구판**을 가리킴.
- ✅ **P0 9건 전건 이행 (2026-09-01, `35eb8a9f`) — selftest 152 → 195.**
  · π 는 **MO 계수**로 3×3 `P = Σ vvᵀ` → `n̂ᵀPn̂/tr P` (회전불변, 이상적 π 에서 정확히 1).
    계수 없으면 통과 불가, Cauchy–Schwarz 상한으로 **기각만** 한다.
    신설 시험이 **종전 식이 0.335 로 무너지는 것**을 같은 자리에서 재현해 기록한다.
  · fixture 를 각 블록의 **공식 ORCA 형식**으로 (Loewdin `0 C :` · Hirshfeld 콜론 없음).
  · `Random 0` + `OCC/VIRT/T_CORE` 명시 · 코어는 **국재화 전 canonical 창** + AO 성격.
  · S0 전용 판정: `ADEQUATE` 신설, 최저 에너지 경로 **삭제**, basin 1개면 막는다.
  · basin 군집: 완전연결 + 추이성 검사(`CLUSTER_AMBIGUOUS`) · 게이트 행 제외 ·
    `Σ|s|` 정규화 · 전역 α↔β 정준화 · 링 면제 해는 링 축도 제외.
  · 게이트/결측이 positive control **앞**에 온다 (결측 = `NO_VALUE`).
  · manifest 가 S0 prereg + 그 해시를 봉인하고 러너가 `$BUILDER` 해시를 대조.
    S0 사전등록을 **재발행**했다 (`status_history` 가 순서의 증거).
  · 러너에 `loccheck` 단계 — H₂O 하나로 `%loc` 구문·`.loc` suffix·인쇄 블록 30초 확인.
- 🔴 **아직 안 한 것**: 실물 ORCA 확인 0회 · Q3 `localized_no_rotation` control ·
  `RING_ASSIGNMENT_UNRESOLVED` · `S0_EPS1_ANION_REFERENCE_INADEQUATE` · R0/R1 교차비교.
- 🔴 **회신 V (2026-09-02) = NO-GO · P0 5건.** "P0 9건 전부 이행" 이 실물과 달랐다.
  · **P0-1 은 우리 절차 오류**였다 — 리뷰 V 에 적은 사전등록 해시는 **작업 트리** 것이고
    같이 적은 커밋에는 그 변경이 없었다. 리뷰어가 그 커밋을 받아 옛 파일을 봤다.
    ⇒ `tools/review_manifest.py` 신설: `git show <commit>:<path>` 로만 해시를 계산하고
      **작업 트리를 안 본다.** dirty 거부 · 없는 경로 거부 · `--require_pushed` 로
      원격 포함 확인. selftest 9(음성 4).
  · P0-2 사전등록을 **파일 해시만** 결박했다 → builder·parent·atom_manifest·functional·
    ε·realization·status 를 파싱해 fail-closed 교차검증 (음성 8). 리뷰어 반례
    (미이완 start.xyz)가 시험으로 들어갔다.
  · P0-3 `loccheck → L` 이 문구였다 → `LOCCHECK_PASS.json` 증서를 L·seeds 가 **강제**.
    ORCA 6.1 문서의 **`.loc.gbw`** 도 지원 (L2 가 증서 suffix 로 `%moinp` 를 고친다).
  · P0-4 추이성 검사가 불완전 → **연결성분마다 clique 검사** (반례 재현·수정 확인).
  · P0-5 restart 가 **미완결 출력을 대표로 승격** → 판정 segment 에서 정상종료 요구.
  · Q1 π 를 `pi_orientation_score` 로 제한 · Q2 상한 기각 경로 폐기 ·
    Q6-1 `S0_EPS1_ANION_REFERENCE_INADEQUATE` 기준을 결과 보기 전에 봉인.
  selftest 195 → **212**.
- 🔴 **비준 두 건이 phase L 을 막는다** (사람 몫): S0 사전등록 · 전역 마감정책.
- 🔴 **아직 안 한 것**: Q6-2 `localized_no_rotation` control · Q6-3
  `RING_ASSIGNMENT_UNRESOLVED` · Q6-4 R0/R1 교차비교 · 실물 ORCA 확인 0회.
- ▶ **다음 한 수**: 리뷰 W 발송 (`kb/reviews/codex_W_prompt_polaron_S0_2026_09_02.md`).
  ⚠ phase L 에는 `Rotate` 가 없으므로 L 성공을 Rotate 검증으로 쓰지 않는다.

⚠ 이것도 장부에 없었다.

- **무엇을 묻나**: 자가도핑 SDCP 의 H-제거 n=6 라디칼에서 스핀이 백본에 있나 술폰산에 있나
  (`F_bb` / `F_SO3` / `F_other`). ε=1 적합성 pilot **한정**이다.
- **상태**: `bundles/sdcp_polaron_S0_inputs.zip` gabia `/data/work/runs/sdcp_polaron_S0` 에
  생성 완료, **코어 대기**. ORCA 실행 32회 예정 (측정 16 + probe 13 + L 2 + L2 2), Opt 없음.
- 사전등록 2건 등록됨: `sdcp_polaron_pilot_prereg_2026_08_31.json` ·
  `..._prereg_S0_2026_08_31.json`. 거버넌스 결정 2건 **proposed**
  (`D-2026-08-31-sdcp-polaron-Fbb` · `...-S0-four-layer`) — 사람이 ratify 해야 active.
- ▶ 리뷰 U 발송 대기 (`kb/reviews/codex_U_prompt_polaron_S0_2026_08_31.md`).
- ⚠ **실물 ORCA 미검증** — `%loc` 출력 형식 · `Rotate` 동작 · `NoIter` probe 가 스핀
  인구를 찍는지 전부 모른다. phase L 첫 실행이 곧 smoke test 다.
- ⚠ 이 세션에서 생성기·seed 생성기·분석기가 **셋 다 예외로 죽어 있었는데 selftest 40건이
  전부 통과**했다 (`689bc1dc`·`cf88fb9c`). 함수를 부르지 않는 시험은 그 함수가 죽었는지 모른다.

#### ⏭-NOW-c. 같은 날 **밤 최종** (2026-09-13 22:00 · 위 ⏭-NOW-b 보다 이게 최신)

> 10스윕이 끝났고, **골짜기 질문의 답이 처음 나왔다.** 지금 막고 있는 것은 **1저자의 종료 문구 결정** 하나다.

**⏭ 바로 다음 (순서대로)**
1. **BQ-4 발송** — `kb/reviews/codex_BQ4_prompt_10sweep_basin_2026_09_13.md` (작성 완료, 대상 커밋 `c8dbf3a82`).
   묻는 것 넷: P1-a/P1-b 해제 · 힘 문턱 결론 · **내가 쓰려는 골짜기 문단의 허용 범위** · §4b 최종 판정.
2. **종료 문구 결정 (1저자)** — 두 조건 다 `all_five: false` 라 *"준비 확보"* 는 닫혔다.
   남은 것은 *"정한 준비법·비용 안에서 v4 파일럿 준비 미확보"* 하나. ⛔ 내가 고르지 않는다.
3. 결정 뒤 **마감 기록** `db/properties/cascade_pilot_4b_closed_2026_09_13.json`
   (확정값 · 허용 서술 · 금지 서술 · **재개 조건**). 재개 조건은 BQ-4 Q6 의 답을 받아 쓴다.
4. (선택) 골짜기 표를 webapp §4b 화면에 결속 — 숫자는 레지스트리에서만, 음성시험 표면 목록에도 추가.

**★ 10스윕 결과 (`ALLDONE 20:03:42`, 5구조 × 2조건)**
- **W3_f02 1/5 · W3_f005 1/5 — 둘 다 `all_five: false`.** 자격은 질서 H0 뿐.
- **답: 힘 문턱을 4배(0.02→0.005) 조여도 준비 상태가 안 바뀐다.** BQ-3 이 설계한 질문의 답이다.
- 막는 것은 **전부 이력현상**이다 — 10줄 전부 상승 7/7 **및** 하강 7/7 수렴. 수렴 문제가 아니다.
  적합 품질도 아니다: `W3_f005 P1_Al2O3_B` 는 **r²=0.999999 인데 차단**됐다.
- 모양 기준이 실제로 일한다: `W3_f02 P1_A`(V₀차 0.997 %)·`P2_B`(0.977 %)는 V₀ 기준만 보면 통과인데
  shape 17 %·25 % 로 잡혔다. BQ-2 Q2 분해가 없었으면 자격을 받았을 줄이다.
- H0 두 조건: V₀ 4066.4 vs 4065.3 (**0.029 %**) · B₀ 26.2/27.2 · **B₀′ 4.18 vs 6.43 (54 %)**.
  ⚠ 이번 라운드는 창이 하나뿐이라 BQ-3 의 *"f005 면 창과 무관"* 을 **재확인 못 한다**.
- ⚠ 25줄 대비 **W3_f02 자격 3/5 → 1/5.** 창은 같다(0.97…1.03 7점). 후보 원인은
  `--fixed_shape_relax` 하나로 좁혀지지만 **A/B 를 안 돌렸다 — 분리 안 됨** (BQ-4 Q2).

**★ 골짜기 비교 — BQ-2 Q1·Q3 가 요구했고 25줄로는 못 했던 것**
`db/properties/cascade_pilot_4b_basin_2026_09_13.json` (**citable: false**) · 140 프레임 전수.
- 질서 H0: 두 조건 모두 **7/7 점 이웃 집합 동일**, 0.1 Å 넘게 움직인 Li **0 개**.
- 무질서 넷: 두 조건 모두 **7/7 점 이웃 집합 변화**, 56 점에 걸쳐 90 개 중 **15–45 개**가 이웃을 바꿈.
- **움직이는 것은 Li 다** — 70 점 중 66 점에서 최대변위 원자가 Li (나머지 4 는 전부 H0 이고 ≤0.010 Å 잡음).
  무질서 56 점은 **전부** Li. RMSD(Li)/RMSD(골격) = 2.7–4.5 배.
- 자기검사: 프레임에서 다시 센 이력현상 벡터 20 개가 기록값과 **최대차 0.0 eV**.
- ⛔ **판정 아님.** `neighbor_sets_changed` 는 사실 진술이지 *"다른 골짜기"* 가 아니다 —
  BQ-3 Q5-3 이 RMSD 문턱을 불승인했고 끝점 두 장은 중간 경로를 증명 못 한다.
  골격도 0.115–0.198 Å 움직였다(0 이 아니다).

**⚠ 내가 먼저 신고한 약점 (BQ-4 §6)**
- **`n_steps = 0` 승계 검사가 실패할 수 없는 형태였다** — 자격 통과한 H0 두 줄 모두 V₀ 적용 후
  완화가 0 스텝이라 `4_displacement_vs_scaled_start` 가 *스케일 출발점을 자기 자신과* 비교했다
  (rmsd 0.0 · identical). **이 통과는 증거가 아니다.** 최종힘도 문턱 바로 밑(0.004619/0.005 = 92 %).
- `--fixed_shape_relax` 원인 미분리 · 끝점 비교의 한계.

**도구** `run_mlip_postproc.py` selftest **141 → 153** (`--pair_frames` 추가 — 새 파일 대신 기존 도구 확장).
새 검사 12건 전부 **대상을 일부러 깨서 빨간불 확인**(9종 고장). 그 과정에서 **내가 쓴 시험 하나가
임시폴더를 앞선 시험과 공유해 엉뚱한 것을 재고 있었다** — 양성 검사는 그대로 통과했다.


#### ⏭-NOW-d. 같은 날 **심야 최종** (2026-09-13 23:30 · 위 ⏭-NOW-c 보다 이게 최신)

> **회신 BQ-4 종결 GO.** *"§4b 를 충족해서 해제하는 것이 아니라 이번 준비 라운드를 미확보로 종결하는 것."*
> MD·탄성 진입 NO-GO 유지 · 추가 계산은 종결 조건 아님. 지금 막고 있는 것은 **1저자 비준 하나**다.

**⏭ 바로 다음 (순서대로)**
0. ~~BQ-5 발송~~ → **회신됨: E′ 방향 GO · 카드 NO-GO 세 묶음** → **카드 v5.1 로 닫음** (집계식 기하평균·로그·구간 위치 판정 · β 경보 강등·골격 경보·홉 도구 규약 · 비용 상한 '첫 계산 전 비준' 절차 + 실패 전파 7). BQ-6 회신: ①③ 해제 · **② 미해제** (run_verdict 에 부창 검사 없음 · MSD/d² 는 홉 수 아님 · 골격 경보 범위) → **v5.2**: `msd_diffusive_check.aggregation_eligible` 신설(리뷰어 합성 사례 2건을 selftest 로) · MSD 대용값 경보 강등 · 사건 게이트 유지 · `framework_alarm` 범위 명시. **남은 것 = 1저자 숫자 두 개** (성능 시험 소상한 · 총상한, 제안 10/120 GPU-h) + 비준 (+ 선택 BQ-7 로 ② 닫힘 확인). 원래 항목: 카드 `db/properties/cascade_rebuild_estimand_card_v5_Eprime_2026_09_13.json` · 결정 `D-2026-09-13-cascade-pilot-estimand-v5-eprime` (proposed, v4 supersede 예정). **계산 0건.** 회신 → 1저자 비준 → 비용 상한 GPU-h 기입 → 실행 스크립트(상수 동결) → 직접 완화 5 + MD ≤30. ⛔ 이건 여전히 **파일럿**(UMA 내부 진단)이지 본 cascade 가 아니다.
1. ~~1저자 비준~~ → **✅ 비준 2026-09-13** (지시 '1번 해결', 리뷰어 문구 그대로). 카드 `closed: true` · 결정 active(digest 결속) · validate_canonical ✅. 원래 항목: `db/properties/cascade_pilot_4b_closed_2026_09_13.json` 의
   `종료_문구.proposed_value_from_BQ4` 를 `value` 로 승인(또는 수정). 승인되면
   결정 원장 `D-2026-09-13-cascade-pilot-4b-cell-policy-closure` 를 active 로 올리고 카드 `closed: true`.
   ⛔ 에이전트가 고르지 않는다. ⛔ `closed: false` 인 채로 active 로 올리면 `validate_canonical` 이 거부한다(배선됨).
2. H0 최종 파일(`final_v0_applied.xyz`)을 **쓸 때** V100 에서 회수해 기록의 `final_sha256` 과 대조 (리뷰어 Q1 — 파일 자체는 미대조).
3. ~~litdb 백로그 36건~~ → **INDEX.md 병합 완료 (2026-09-13 심야)**: `_pending_index_*.md` 30건 중 28건의 ① 행을 `INDEX.md` 에 옮김(Digest 완료 23 · MLIP 방법론 5, 4열 행 3건은 3·4열을 합쳐 3열로 — 내용 손실 없음) + ren2026 3차 패스 문단 삽입. `build_index.py --check` 33 → **5** (pranami2015 는 ① 이 INDEX 행이 아니라 comparison 블록이라 행 없음 · 나머지 4 는 `_INDEX_proposals.md` 의 뼈대 — 실물 대기, 등재 안 하는 게 맞다).
   ✅ **②③ 도 병합 완료 (2026-09-13 심야, 지시 '2,3번도 같이')** — `comparison_vs_ours.md` 2053 → 3861 줄. Reference key +10 · J-0 +8 · §A 행 +14 & 끝 블록 6 · §B +4 · §C 블록 2 · §D 1 · §F +2 · §H +3 · **J-7 +21 항목** · J-9c–f 4 소절 · J9-e′ 개정 행(원문 보존) · 신설 **J-12…J-19** 8 절.
   번호 충돌은 §J 머리의 📎 배정표대로 풀었다 (초안 J-11/J-12/J-13 → J-12…J-17, UQ 축 J-18, GB 축 J-19; J-9c ×4 → c·d·e·f 슬러그순). `--check` comparison 미편입 33 → **4**(뼈대).
   ⏳ **미처리 = ④ 이후 항목**: properties/·db/ 갱신 4건(liu_finetuning·maginn·ou·wilson — **db 규율상 원장 경로로만**), talk 역링크 초안 2건, 도구 버그 보고 2건(aqib ⑤ pdf_text 파일명 충돌 · basu ⑤ extract_figures), inbox 확보 후보(zaby·muy·he·zhao), jang ② Reference key 행(표 형식 아님), pranami ① INDEX 행. 각 pending 파일 2행 참조.
4. (선택) 골짜기 표 webapp 결속 — 웹앱은 **로컬 전용**이다 (2026-08-07 `79fd69503` 클라우드 배포 폐지 · `dem-analyzer.onrender.com` 은 그때도 `/` 404). 우리 브랜치의 `render.yaml` 은 죽은 배포를 가리키는 잔재 — 지울지 1저자 결정.
5. **주간 정리 화면 신설 (2026-09-14)** — `/weekly`(작업 기록 하위) ← `kb/reports/weekly_2026_09_14.md` (9/7~9/13 을 슬라이드 양식으로: 섹션 → ■ 결과 → • 근거 → 그림). 그림 2장 신규 `tools/figures/fig_weekly_2026_09_14.py`(selftest 8/8): LPSOCl 3×3×1 아레니우스 · §4b E(V) 이력 5패널(진단). ⚠ 이번 주 **확정값은 LPSOCl Ea 하나** — 나머지 진단값은 `citable: false` 로 적었다. 다음 주는 새 파일 `weekly_<날짜>.md` 를 만들면 화면이 최신을 집는다. ⏳ V100: **재대여 확인(2026-09-14 새 pem `Tesla_V100_20260914_101429.pem`, 옛 컨테이너 소멸)** → 재설정(UMA env cu126 · 체크포인트 해시 · repo sparse) — QE 는 다시 안 세운다(다음 잡은 UMA 만). ⛔ 옛 컨테이너의 H0 `final_v0_applied.xyz`(항목 2)는 repo 에 없어 **회수 불가** — E′ 는 새로 완화하므로 영향 없음.
6. ✅ **E′ 카드 v5.2 비준 (2026-09-14, 지시 "비준 비준 비준")** — 비용 상한 **10 / 120 GPU-h** 확정 · 카드 `ratified` · 결정 `D-2026-09-13-cascade-pilot-estimand-v5-eprime` **active** · v4 `superseded`. `prereg_ratify.py` 로 도장, `validate_canonical` ✅. ⚠ agent 대필(전문 축자검토 기록 없음). ⇒ **실행을 막는 것은 이제 없다.** 다음: 실행 스크립트(상수 동결: V 4066.479695 Å³ · 원본 셀 행렬 · fmax 0.02 · 창 2–50 ps) → 직접 완화 5 → **첫 H0 600 K 속도 시험(소상한 10 GPU-h)** → 남은 29 런. 선행 조건은 V100 환경 검증(sm_70 · 체크포인트 07068e9c… · HEAD).

**★ 회신 BQ-4 가 깎은 내 서술 여섯** (`cascade_pilot_4b_blocked_2026_09_13.json` → `⛔⛔⛔_회신BQ4`)
"모양 기준이 없었으면 통과했을 두 줄"(거짓 — B₀′ −55.94·−27.51 로도 막힘) · "차단은 전부 이력현상"(6줄 B₀′·1줄 r² 도 실패) ·
"힘 문턱은 준비 상태를 바꾸지 않는다"(분류만 같음) · "같은 창"(실제 부피점 다름) · "0스텝이라 수렴 의심"(수렴 유효) ·
"끝점으로 때우지 않는다"(함수는 맞고 **호출부**가 때움). **첫째가 제일 비쌌다 — 상위 사유가 다른 실패를 가리는 구조를 내가 믿었다.**

**같은 날 고침** (selftest 161 · 러너 13 · 6종 고장 전부 빨간불 확인): `_compose_reason`(사유 전부 잇기, 라이브·regate 공용) ·
승계 호출부 끝점 대체 → 차단 · `prepared()`(EOS 자격 ∧ 적용 ∧ 수렴 ∧ 최종 파일) · 0스텝 `zero_update` 꼬리표 ·
`validate_governance` 뼈대 마감 카드 게이트. 원자료 10줄 재판정: 판정 0 · 자격 0 · **사유 6 변경**(가림 해제,
`regate_reason_unmasked_d0a0ba115.json`). 새 집계로도 1/5 · 1/5.

**허용 서술은 카드의 `허용_서술_이대로만_쓴다` 만** — 특히 '움직이는 것은 Li 다' 대신
*'최대 상대변위는 Li 에 나타났고, 골격에도 차이가 남았다'*, '끝점' 대신 *'각 부피점에서 얻은 두 완화 종료 구조'*.


## 🔴 판정 대기

### 1. 🔴 modelc MD Ea 정본 — **닫는 방법이 무효화됐다 (2026-08-01)**

> ⛔ **β=0.8 하드게이트는 2026-08-26/27 폐기됐다** (`kb/concepts/beta-gate.md` §7-5·§7-8b, 회신 F). 아래 '게이트 통과/실패' 문구는 **경보값**으로만 읽는다. 판정축은 자유절편 (c, m) · 홉 수 · 다중 창이고, 도구는 2026-08-30 에 교체됐다(§7-8e). ⚠ **양방향이다** — 문턱을 내리면 '다 통과' 가 아니라 **통과했던 것도 무효**다(§7-6). (2026-08-31 전수 조사에서 붙임)
- **원래 계획**: comp1 멀티시드 보강 → 전 조성 3-seed 통일 → modelc 0.197±0.032 정본 확정.
- **실행함**: kgy 에서 comp1 seed 2/3 완주(6런). 3-seed Ea = 0.2681 ± 0.0576 까지 나왔다.
- **⛔ 그런데 그 값을 쓸 수 없다.** 확산영역 게이트에서 **6/6 전부 케이지**로 판정됐다
  (β 0.17–0.79). 창을 2-50 → 100-200 으로 옮겨도, 시드 MSD 를 평균해도 β 가 0.8 을
  못 넘는다. s3 의 `D(600) 1.36e-06 ≈ D(800) 1.37e-06`(비 1.007) 이 그 증상이었다.
- **따라서 #1 은 '시드를 더 돌면 닫히는' 항목이 아니다.** 저이동도 계에서 200 ps 가
  부족한 게 근본 원인이라, **셀 확대(2×2×2, Li 24→192) 또는 시간 연장** 후에야 닫힌다.
- ~~⚠ 비교 상대인 modelc 0.197±0.032 · b2o3 · LPSOCl 도 **같은 프로토콜**이다(미검사).~~
  → **2026-08-04 일부 판정**: LPSOCl 첫 게이트 검사 — **600 K 이 4시드 앙상블 평균에서
  탈락** (β 0.61, MSD 는 97 Å²@200 ps 로 충분 = 홉 통계 문제; 시드별 0.52~0.98 갈림).
  800 K 0.86 / 1000 K 1.02 통과. → **Ea 0.287±0.024 는 케이지 오염된 600 K 점을 포함** —
  재검토 필요 (paper_first_author_requests_2026_08.md §4 의 선택지 3안).
  **modelc·b2o3 3시드 평균 검사 완료 (v2)**: modelc 0.87/0.93/0.92 · b2o3 0.81/0.83/0.97
  전부 통과 — 단일시드 '아슬' 해소. b2o3 600 K 3시드 D 가 등록 D_600_mean 을 재현(1.039 vs
  1.041e-5). **잔여 이슈는 LPSOCl 600 K 하나** — 30런(lpsocl 600 재실행 포함, 2026-08-04 결정) MTO-β 로 1차 판정, 안 되면 1600 ps 프로브.
  게이트 통과 전까지 전부 인용 보류.
- 근거: `kb/results/mlip_md_diffusive_gate_2026_08_01.md` ·
  `tools/ionic/msd_diffusive_check.py`

#### ⏱ **1600 ps 연장 판정 (2026-08-06) — 시간으로는 안 닫힌다**

`comp1_seeds_p1600` (s2 단일시드, prod 200 → **1600 ps**, 8배). 같은 게이트로 재판정:

| T | 200 ps β | **1600 ps β** | D 변화 | 판정 |
|---|---|---|---|---|
| 600 K | 0.64 | **0.37** | 3.44e-06 → 2.37e-06 (−31 %) | ⛔ **더 나빠졌다** |
| 800 K | 0.31 | **0.61** | 5.20e-06 → 1.04e-05 (+100 %) | ⛔ 크게 올랐지만 미달 |
| 1000 K | 0.69 | **0.97** | 2.11e-05 → 3.78e-05 (+79 %) | ✅ **처음 통과** |

**① 200 ps 값들은 자기 오차막대보다 더 틀려 있었다.** 같은 시드에서 Ea 0.2194 → **0.3526**,
**Δ +0.1331 eV = 3-시드 산포(±0.0576)의 2.3배**. 게이트 규율이 사후로 정당화됐다 —
"숫자가 모였다"와 "인용 가능하다"는 다른 사건이라는 것의 실측 사례다.

**② 창 재적합도 구제가 아니다** (`tools/ionic/msd_refit_window.py --policy both`,
산출 `db/properties/msd_window_scan_comp1_p1600.csv`):
- **600 K = 어떤 창에서도 β∈[0.8,1.2] 창이 없다.** 도구가 `없음` 을 반환 = 확산 영역 부재.
- 800 K 는 창 `1–1600` 에서 β 0.81 이 나오지만 **하한 1 ps 는 ballistic 을 포함**하고
  D 가 **0.59×** 로 떨어진다 → 확산영역을 찾은 게 아니라 억지로 맞춘 것.
- ⚠ **1000 K 의 β-선택창 `없음` 을 실격으로 읽지 말 것** — 그 정책은 **끝점을 1600 ps 에
  고정**하고 시작점만 찾으므로 "꼬리 전체를 포함한 창에서는 안 된다"는 뜻이다.
  규약 창(2–50)의 β 0.97 을 뒤집지 않는다. 꼬리가 지저분한 원인은 **단일 시간원점**이다.

**③ MTO 로도 못 고친다.** `run_comp1_seeds.sh` 는 프레임을 안 남겨 소급 적용이 불가하고,
설령 켜도 MTO 는 β **추정의 산포**를 줄이는 장치지 β **중앙값 0.37** 을 올리지 못한다.
0.37 은 통계 흔들림이 아니라 **진짜 케이지**다.

> **→ 결론: 남은 수는 셀 확대뿐이다.** 62원자 셀에 Li 27개가 근본 원인이고,
> 시간(8배)으로는 1000 K 한 점만 건졌다. **현재 comp1 에는 인용 가능한 Ea 가 없다.**
> 1000 K 단일 점으로는 아레니우스가 성립하지 않는다.

#### 📉 파급 — 6점 아레니우스 500 K 레그를 뒤로 미뤘다 (2026-08-06)

600 K 를 1600 ps 로도 못 뚫었는데 계획의 **500 K 는 100 K 더 낮고 prod 는 1/4(400 ps)** 였다.
`chain_after_c1long.sh` 사슬을 끊고 **700/900 K 선행판**으로 바꿨다
(`TEMP_PROD="700:200 900:200"`, 18런 + lpsocl 600 재실행 3런 ≈ 1일):

- 대상(modelc·lpsocl·b2o3)은 comp1 보다 빠르고, **신규 런은 MTO 를 갖는다** → 700/900 이
  **MTO 효과의 첫 실측**이 된다.
- 그 β 로 **500 K 필요 prod 를 실측 기반으로 정한 뒤** 500 K 를 건다.
  **6점을 포기한 게 아니라 순서를 바꾼 것.**
- ⚠ 부수 검증: `md_temperature_feasibility.py` 가 500 K 필요량을 modelc 103 / b2o3 104 ps 로
  본다. comp1 실측(1000 K 200 ps 조차 탈락)과 나란히 두면 **그 추정이 낙관적일 수 있다** —
  700/900 결과가 이 도구의 검산도 겸한다.

### 2. 🟡 comp2 disorder ensemble — **d=0.5 판정 완료 / d=1.0 측정 실패 (2026-08-01)**

> ⛔ **β=0.8 하드게이트는 2026-08-26/27 폐기됐다** (`kb/concepts/beta-gate.md` §7-5·§7-8b, 회신 F). 아래 '게이트 통과/실패' 문구는 **경보값**으로만 읽는다. 판정축은 자유절편 (c, m) · 홉 수 · 다중 창이고, 도구는 2026-08-30 에 교체됐다(§7-8e). ⚠ **양방향이다** — 문턱을 내리면 '다 통과' 가 아니라 **통과했던 것도 무효**다(§7-6). (2026-08-31 전수 조사에서 붙임)
- **d=0.50 ✅ 인용 가능**: Ea **0.151 ± 0.068 eV** (config 3개). 확산영역 게이트를
  개별 9/9(β 0.81–1.12) + 온도별 평균 3/3(β 0.92/1.00/0.97) 로 **완전히 통과**.
  MSD 45–280 Å² 로 통계도 충분하다.
  ⚠ 다만 **config 산포가 45%** 다 — "ordered(0.276)보다 낮다"까지만 말하고
  값 자체를 정밀 인용하지 말 것. cfg0 의 0.087 은 아티팩트가 아니라 **실제 산포**였다.
- **d=1.00 ⛔ 측정 실패**: 개별 8/9 케이지(β 0.11–0.93), 평균도 0.27/0.46/0.78.
  겉보기 Ea 0.378 은 케이지 진동을 맞춘 값이라 의미가 없다.
  → **"disorder 를 더 늘리면 Ea 가 다시 오른다"는 비단조성을 주장하면 안 된다.**
- **남은 것**: d=1.0 을 셀 확대/시간 연장으로 다시 재야 추세(0 → 0.5 → 1.0)가 완성된다.
- 등록: `db/properties/comp2_disorder_ensemble.json`

### 3. ~~VGCF 2×2 barrier 행렬 + 기전 판정~~ → ✅ **완료 (2026-07-30)** — 본문은 `## ✅ 닫힌 항목` 절. 요지: 209 meV 는 거의 전부 VGCF 쪽이고 기전은 **confinement**.

### 4. SDCP complex_doped_v2 DFT relax — k 2×2×1 재실행 수렴 여부
- k 1×1×1 정체(150 iter, 0.0837 Ry) → 2×2×1로 재시작. accuracy가 0.08을 뚫고
  내려가는지 확인 필요. VRAM 46.9/48 GB로 임계 (OOM 시 diago_david_ndim=2).
- ⛔ **"메모리 큰 다른 기계로 옮기면 되지 않나" 는 아니다 (2026-08-19 재확인).**
  `sbatch_phaseB_v3_kisti.sh` 헤더가 이미 진단해 뒀다 — 226원자 스핀분극 DFT+U 는
  ecutrho 를 내려도 안 된다(파동함수·Davidson 배열은 ecutwfc·nbnd 로 정해짐, 그것만
  30 GB 대). 해법은 **더 큰 메모리 한 장이 아니라 G-벡터를 여러 랭크로 분산**
  (`mpirun -np 4 ... -nk 1` → 랭크당 1/4). 옛 `run_stream <gpu>` 판이 처리량만 늘리고
  메모리는 그대로였던 것과 같은 함정이다.
  · kgy 실측(2026-08-19): available **32 GB**(total 62, MD 가 25 사용) · 16 코어 ·
    `which pw.x` 빈 출력 → **경로 아님**. RTX3090 은 VRAM 24 GB 로 gabia 보다 작다.
  · ⇒ 경로는 **KISTI** (`sbatch_phaseB_v3_kisti.sh`, amd_a100nv_8, GPU 4장).
  · 2026-08-19 1저자 판단: **이 건은 외주**. 우리 쪽에서 더 안 판다.
- reference_dft(절대 binding 기준)는 0 ionic step이라 from-scratch 별도 결정 필요.

### 5. h-BN 시트 굴곡 0.27–0.37 Å (vgcf_hbn_neb.json flag_hbn_corrugation)
- 자유 h-BN 단층은 <0.01 Å 평면이어야 정상. Li-유도 pucker인지 4×4 셀 리플인지
  relax 미완인지 미해결 — h-BN 표면 수치(7 meV) 정량 인용 전 확인.

### 6. ~~LPSOCl COHP 곡선 원자료 회수~~ → ✅ **완료 (2026-07-29)** — 본문(+ 6b 회수 절차)은 `## ✅ 닫힌 항목` 절. ⚠ 인용 제약(곡선 면적 ≠ ICOHP)은 그 절에 그대로 있다.


### 7. ~~litdb 인덱스 정합 — digest 156편 중 67편이 INDEX 어디에도 없다~~ → ✅ **닫음 (2026-08-06)** — 본문은 `## ✅ 닫힌 항목` 절. 남은 것(`comparison_vs_ours.md` 미언급분)은 인덱스 정합이 아니라 내용 작업이다.

### 10. ~~ELF·그림 계 표시명이 4가지로 갈렸다~~ → ✅ **닫음 (2026-08-06)** — 본문은 `## ✅ 닫힌 항목` 절. ⚠ 이미 만든 PNG 는 옛 라벨 그대로다.

### 8. lpscl16 PDOS 의 VB-top DOS 가 비정상적으로 작다 (2026-08-04 발견 · 판별 대기)
- gap 정합 검사 중 발견: lpscl16 DOS/PDOS 파일의 **CB 에지는 정본 2.099 와 정합**하는데,
  **E=0(VBM) 에서 DOS 가 0.019 states/eV** — lpsocl(1.59)·b2o3(2.82)의 **1/80~1/150**.
  원소투영·총DOS 모두 동일 → 투영 문제 아님.
- 두 가설: (a) modelc VB top 이 실제로 뾰족한 단일 밴드 꼭대기(분산 큰 밴드, 물리) —
  anti-site 배치 차이로 가능 (b) VBM 정렬 기준이 이 DOS 런과 다른 런에서 옴(아티팩트).
- **판별**: 서버의 modelc nscf 고유값에서 VBM k-점 근방 밴드 분산 확인, 또는 dos 재생성
  시 자체 고유값 VBM 으로 재정렬. 판별 전까지 **lpscl16 VB-top DOS '모양' 인용 보류**
  (gap·적분량 인용은 무관).
- 맥락: 세 PDOS 파일의 gap 인코딩 자체는 셋 다 정본과 정합 ✅ (2026-08-04 검사).

### 9. 🔴 comp1 PMF 침투 F* 0.20 eV 가 **β 게이트 문제를 그대로 물려받는다** (2026-08-05 발견)

> ⛔ **β=0.8 하드게이트는 2026-08-26/27 폐기됐다** (`kb/concepts/beta-gate.md` §7-5·§7-8b, 회신 F). 아래 '게이트 통과/실패' 문구는 **경보값**으로만 읽는다. 판정축은 자유절편 (c, m) · 홉 수 · 다중 창이고, 도구는 2026-08-30 에 교체됐다(§7-8e). ⚠ **양방향이다** — 문턱을 내리면 '다 통과' 가 아니라 **통과했던 것도 무효**다(§7-6). (2026-08-31 전수 조사에서 붙임)
- **1저자 지적**: "comp1 은 β 값 못 믿는다며?" — 맞다. **같은 궤적에서 나온 값이다.**
  `comp1_Cl1.0_T600_Li.cube` (deck 600 K MLIP-MD) → PMF F* 0.20 eV 이고,
  `comp1 Ea 0.2532` 도 같은 deck 궤적 산출이다. 게이트 문서(2026-08-01) §4 가 이미
  "deck 궤적 msd.json **미검사**"로 적어 뒀고, **같은 프로토콜의 s2·s3 는 6/6 전부 케이지**
  (β 0.17–0.79). 즉 deck 궤적만 아직 검사를 안 했을 뿐 형제들은 전부 탈락했다.
- **영향 방식이 D 와 다르다 (중요)**:
  - $D$·$E_a$ — 케이지면 MSD 기울기가 $D$ 가 아니다. **직접 무효.**
  - $F^*$ — 밀도 $\rho$ 는 *점유* 측정이라 케이지여도 정의는 된다. 하지만 $F^*$ 는
    **연결 경로에서 가장 덜 방문된 voxel** 이 정하는데, 케이지면 그게 바로 안 가본 곳이다.
    → $\rho \to 0$, $F \to$ 큼 → **$F^*$ 는 상한(과대)** 이다.
- ⚠ **비교에 미치는 방향까지 나쁘다**: 표집 부족은 **더 갇힌 계에서 더 심하다**.
  comp1 이 modelc 보다 더 갇혔으므로 comp1 의 $F^*$ 가 더 부풀려진다
  → 보고된 **0.20 → 0.17 (−15%) 감소폭이 과장됐을 수 있다** (부호는 유지될 가능성 큼).
- **독립성 주장 범위 정정**: MASTER 의 "BVSE 와 독립적으로 확인"은 맞다(BVSE 와는 독립).
  그러나 **MD 와는 독립이 아니다** — 같은 궤적을 MSD 대신 밀도로 본 것이라
  "게이트 탈락"과 "케이지 밀도"는 **같은 관측의 두 표현**이다. 상호 검증으로 쓰면 순환논증.
- **판별(둘을 한 번에)**: kgy 의 comp1 **1600 ps** 연장이 정확히 이 검사다.
  궤적이 길어지면 병목 voxel 이 채워지므로 — ① β 가 오르는가 ② **$F^*$ 가 내려가는가**.
  $F^*$ 가 내려가면 0.20 은 표집 상한이었던 것. 둘 다 안 변하면 600 K 에서 실제로 갇힌 것.
- **그때까지**: F* 0.20/0.17 은 **"600 K, 표집 상한"** 딱지와 함께만 인용.
  슬라이드·원고에 온도(600 K)와 이 단서를 반드시 병기.
- 관련: open_items #1 · `kb/results/mlip_md_diffusive_gate_2026_08_01.md` §4 ·
  `kb/results/MASTER_structure_property_logic_2026_06_21.md` · `tools/ionic/li_percolation.py`

### 11. 🔶 **+B₂O₃ 가 축 사이에서 충돌한다 — 전도도 1등 ↔ 공기안정성 최악군** (2026-08-05 신설)

**계기**: [Zhu20] SI 엑셀(2026-08-05 입수)의 **이성분 황화물 가수분해 ΔE** 47종 표에서
`B₂S₃ = **−0.901 eV**` — 47종 중 뒤에서 두 번째다(꼴등 Al₂S₃ −0.910).
부호 규약: **양수 = 흡열 = 가수분해 불리 = 공기 안정**. 우리 host 기준선은 **Li₂S = +0.225 eV**.

**왜 우리 문제인가** — 우리 `+B₂O₃` 는 **다른 축에서는 최선**이다:
- PMF ΔF_perc **0.1607 eV**(4시드) < modelc 0.173 — 4계 중 최선
- MD Ea 0.199±0.034 ≈ modelc 0.197 — 동급 ⛔ **이 값은 2026-08-23 철회다** (레지스트리
  `status: retracted`): 0.199 는 600–1000 K **전구간 단일 직선** 적합인데 아레니우스가
  800 K 위에서 굽는다(구간 Ea 600→800 **0.222** / 800→1000 **0.077**, 145 meV 차).
  대신 쓸 것은 **저온 구간 Ea** 다. 아래 충돌 논증은 이 숫자에 의존하지 않는다 —
  "전도도 축에서 나쁘지 않다" 정도로만 읽는다.
- 그런데 우리 자체 결과가 **"B–S 가 free-S 를 −1.1 → −2.15 eV 로 안정화"** = **B 가 실제로 S 와 결합한다**.
  [Zhu20] 기준이면 **그 B–S 결합이 가장 가수분해되기 쉬운 결합**이라는 뜻이다.

**판정해야 할 것**
1. 이성분 B₂S₃ 값이 **격자 안 B(도핑 농도 x=0.25)** 에 그대로 전사되는가?
   ⚠ 이건 **양이온의 S 친화도 프록시**지 도핑된 LPSCl 의 ΔG_hyd 가 아니다 → **#12 로만 닫힌다.**
2. B 가 O 를 데리고 들어오는 형태(B₂O₃)라 **B–O 가 유지되면** 이 위험이 상쇄되는가?
   (우리 구조에서 B 의 1차 배위가 S 인지 O 인지 — 기존 궤적/구조로 즉시 셀 수 있다)
3. 상쇄가 안 되면 **cascade 점수 체계에 공기안정성 축을 넣어야** 한다 (현재 없음).

**비용**: 2번은 기존 구조 후처리 = 새 계산 0. 1·3번은 #12 에 의존.

**★ 2026-08-05 보강 — B 가 S·Cl 양쪽에서 최악으로 확정**
전사본 전수에서: **B₂S₃ −0.901** · **Li₃BS₃ −0.893** · **BCl₃ −0.120**(HCl 보정 환산 −0.834).
즉 황화물 축에서도, 염화물 축에서도 최하위군이다. → **방어선은 "B 가 B–O 로 남는가" 하나뿐**이고,
그래서 위 판정 2번(우리 구조에서 B 의 1차 배위가 S 인가 O 인가)이 **핵심 계산**으로 승격된다.
계산 목표는 ΔG 값이 아니라 **분해 산물에서 B 의 행선지**다.

**Nd 도 같이 흔들린다**: **LiNdS₂ −0.273**(민감) ↔ **NaNdS₂ +0.221**(안정) — **알칼리 종에 따라
부호가 뒤집힌다.** Li 계에서 "Nd 가 대기 안정을 준다"는 이 표로는 지지되지 않는다.
⚠ **Mg·Co·Ni·Mo 는 데이터셋에 아예 없다** — 프록시 자체가 불가.

---

### 12. 🔶 **가수분해 축(ΔG_hyd) 착수 조건이 갖춰졌다 — [Zhu20] 레시피 + 정답지** (2026-08-05 신설)

§H 의 *"moisture ΔG_hyd 계산 **0건**"* 을 닫는 항목. 종전엔 **레시피만** 있었는데
(SI Methods 의 Step 1–4), 2026-08-05 에 **SI 엑셀 = 정답지**가 들어왔다:

| 시트 | 행 | 내용 |
|---|---|---|
| `M-S` · `M-Cl` | 47 · 54 | 양이온별 **가수분해 반응식 + ΔE (eV)** |
| `Li-M-S` · `Na-M-S` · `Li-M-Cl` · `Na-M-Cl` | 53 · 66 · 15 · 40 | 0 V 환원 / 4.5 V 산화 반응식 + 에너지 |

**단계 (이 순서로)**
1. **파이프라인 재현 검산** — 우리가 구현한 것으로 **문헌 값을 먼저 맞춘다**.
   앵커: `Li₂S +0.225` · `P₂S₅ −0.156` · `GeS₂ +0.412` · `SiS₂ −0.847`.
   ⚠ 이걸 못 맞추면 그다음 숫자는 전부 무의미하다.
2. 우리 조성으로 확장 — comp1 · modelc · **LPSOCl** · **+B₂O₃** · Nd.
3. `air_hsab` **정성 tier → 정량 축**으로 승급, cascade 점수에 편입 여부 판정(#11-3).

**★ 2026-08-05 발견 — [Zhu20] 논문 자체의 규약 불일치 (검산 시 반드시 반영)**
염화물 값이 **SI 본문과 엑셀에서 다르다**: LiCl 본문 **+0.977** vs 엑셀 **1.335**.
차이 **0.357 eV = k_BT·ln(10⁶) @300 K = HCl 1 ppm 부분압 보정항**(HCl 1개당).
증거 3중 — Fig 1b 의 1 ppm 선 위치 · Fig S1 의 **기준선**(≈0.98/1.53, 본문 규약) ·
그런데 **같은 Fig S1 의 데이터 점**(≈1.34/1.88)과 Fig 3c 는 엑셀과 일치.
→ **염화물 표·산점도가 HCl 보정을 빠뜨렸고, Fig S1 한 장 안에서 두 규약이 섞여 있다.**

⚠ **순위가 바뀐다**: Li₂ZrCl₆ 0.632 → **−0.08** · Li₃YCl₆ 0.886 → +0.17(경계) ·
LiAlCl₄ 0.383 → −0.33. 그리고 **환산값 쪽이 실험(LYC/LZC 는 습기에 약하다)과 더 잘 맞는다.**
전사 CSV 에 원본·환산 두 열을 병기했고 **환산은 우리 추론**임을 명시했다.
→ **A2 검산은 반드시 본문값 +0.977 로** 맞춘다(규약 확정용).

**⚠ 규율**
- 엑셀 값은 **문헌 소환값**이다. 전사 CSV 헤더에 그 사실을 박고, 우리 db 절대값과 같은 표에 넣지 않는다.
- 구현 전까지 **"우리가 가수분해를 계산했다"는 서술 금지** — 지금 우리 보유는 0건이다.
- 이성분 프록시(#11-1)와 조성 ΔG_hyd(본 항목)는 **다른 양**이다. 섞어 인용하지 않는다.

**연결**: 심사 중인 리뷰(ECER-D-26-00097)가 §3.1 에서 이 논문을 **ref [84]** 로 인용하고,
같은 절 맺음의 "미래 모델 4요건" 중 **④ 고체–기체 반응 열역학**이 정확히 이 축이다
(→ `kb/reviews/ECERD2600097_review_notes.md` Q6).

### 13. 🔴 **`air_hsab` 등급이 이름·근거 둘 다 부정확하다 — 문헌 대조로 확인** (2026-08-05 신설)

**무엇을 했나**: [Zhu20] SI 전사본(`db/properties/zhu2020_si_hydrolysis_energies.csv`)의
이성분 황화물 가수분해 ΔG 로 우리 cascade 47종 (옛 06-29 판 · 지금 풀 91) `air_hsab` 등급을 **산화수까지 맞춰** 대조했다.
기준선 = **Li₂S +0.225 eV**(양수 = 가수분해 불리 = 보호적).

| | |
|---|---|
| 대조 가능 | 35종 (M-S 표에 같은 산화수가 있는 것) |
| **맞음** | **26** |
| **어긋남** | **9** — ⚠ **전부 같은 방향**(우리가 0.2 로 깎았는데 문헌은 보호적) |

어긋난 9종: **In³⁺ +0.599** · Sn⁴⁺ +0.441 · Ba²⁺ +0.422 · Na⁺ +0.416 · Ge⁴⁺ +0.412 ·
Ga³⁺ +0.362 · Sr²⁺ +0.359 · Ca²⁺ +0.264(CaO·CaF₂)

**왜 틀렸나** — 이름이 곧 원인이다. 우리 등급은 **Pearson softness** 로 키를 잡는데,
[Zhu20] 이 보인 실제 구동변수는 **oxophilicity**(양이온이 S 대신 O 를 얼마나 원하나)다:
- **Sb³⁺ +0.535 ↔ Sb⁵⁺ −0.167** — 같은 원소가 산화수로 **0.70 eV 뒤집힌다**. HSAB 로는 설명 불가
- **Zn²⁺ +1.081 > Ag⁺ +1.040** — softness 서열과 반대
- 알칼리토(Ca·Sr·Ba)는 **hard acid 인데 보호적** — softness 축에선 나올 수 없는 결과

⚠ **가장 아픈 칸은 In³⁺** 다. 문헌(InF₃ 치환 아지로다이트)이 효과를 보고하는 계열인데
우리 등급은 최하(0.2)로 깎아 놨다 — 심사 중인 리뷰도 §3.2 에서 InF₃ 를 대표 사례로 든다
(→ `kb/reviews/ECERD2600097_review_notes.md` Q9).

✅ **반대로 잘한 것**: **산화수를 등급 키로 쓴 결정(ml-13)은 검산으로 정당화됐다**.
Sb₂O₅→Sb⁵⁺ −0.167 · TiO₂→Ti⁴⁺ −0.304 · ZrO₂ −0.459 · SiO₂ −0.847 · B₂O₃ −0.901 —
전부 우리 0.2 와 일치. 원소 심볼만 썼으면 Sb 를 borderline 으로 잘못 올렸을 것이다.

**조치**
1. ✅ (2026-08-05) 도구 주석·면책 문구에 **검산 결과와 한계**를 박았고, 뜻이 맞는 키
   `air_protect_tier` 를 **병기**했다(기존 `air_hsab` 는 하위호환으로 유지).
2. ✅ (2026-08-05) **테마 축(`air_stability`)의 metric_key 를 `air_protect_tier` 로 이관**했고,
   F 보너스를 뺀 **순수 등급 `hsab_grade_raw`** 를 별도 열로 분리했다(검산은 이 열로 해야 맞는다 —
   검증 대상이 "HSAB 로 가릴 수 있나"이지 "F 화학이 좋은가"가 아니다).
   ⚠ **남은 소비자는 `tools/cascade/codoping_ml.py` 하나인데, 여기선 못 지운다** —
   `air_hsab` 가 학습된 모델의 **피처 이름**이라(`SINGLE_FEATS`, `db/properties/codoping_ml_v2_meta.json`)
   이름을 바꾸면 저장된 메타와 어긋난다. **제거 = 재학습**이 전제다. 그전까지 별칭 유지.
3. ✅ (2026-08-05) **문헌 대조축을 상설화**했다 — 손으로 센 숫자를 문서에만 두지 않는다.
   - 테마 **`air_stability_lit`** 신설 (metric `dG_hyd_MS_lit`, [Zhu20] 소환값, **35/47 커버**)
   - 도펀트 행에 `dG_hyd_MS_lit` · `dG_hyd_MS_ref` · `dG_hyd_MCl_lit_pub` ·
     `dG_hyd_MCl_preset_ours` · `dG_hyd_MCl_ref` 추가
   - **`db/properties/cascade_air_axis_lit_vs_tier.csv`** (Origin-ready) — 47행 전수 대조표.
     빌드마다 재생성되므로 **일치 26 / 과소평가 9 / 문헌 없음 12** 가 검증 가능해졌다.
   - webapp: 소환값 전용 면책 카드(출처·계산수준·조건·매칭·커버리지·염화물 규약·프록시 한계) 노출
   - ⚠ **조합 랭킹의 null 처리를 고쳤다** — 기존 `cascade.html` 은 norm 이 null 이면 **0** 으로 깔았다.
     0 은 "가장 나쁨"이라 기하평균에서 그 도펀트를 말살하는데, **데이터 없음 ≠ 나쁨**이다.
     → 선택 축에 결측이 있는 도펀트는 **랭킹에서 제외**하고 몇 종이 왜 빠졌는지 표시한다.
     (지금까지는 null 이 하나도 없어서 안 터졌을 뿐 — 이 테마가 처음 12개를 만든다.)
4. ⏳ **근본 해결은 #12** — [Zhu20] 레시피로 ΔG_hyd 를 **직접 계산**해 정성 등급을 **대체**한다.
   이제 대조축이 상설이라 #12 산출물이 나오면 **같은 CSV 에 열 하나 더**로 3자 대조가 된다.

**그전까지 읽는 법 (중요)**
- 이 열은 **Cu/Ag/Zn 계열 식별용**으로만 쓴다.
- **낮은 등급을 "공기 불안정"으로 읽지 않는다** — 그건 판정이 아니라 **판정 없음**이다.
- 이 열로 도펀트를 **탈락시키지 않는다**(9종이 부당하게 깎여 있다).
- **문헌축(`air_stability_lit`)과 정성축(`air_stability`)을 합산하지 않는다** — 계산 수준이 다르다.
  둘을 나란히 놓고 **어긋나는 곳을 보는 것**이 이 축의 용도다.

### 14. 🟡 **화학→역학 다리: ΔV_rxn × C_ij (그리고 Griffith K_IC)** (2026-08-05 신설)

**어디서 나왔나** — 심사 중인 리뷰 §3.5 검토(`kb/reviews/ECERD2600097_review_notes.md` Q18–Q22).
원고는 *"분해 산물의 몰부피 차이 → 인장응력 → 미세균열 → 입자 파단 → 단락"* 사슬을 **전부 정성으로만**
쓴다. 그 사슬의 재료 상수를 **우리가 이미 갖고 있다** — 새 대형 계산 없이 조립만 하면 된다.

**세 조각 (전부 repo 안에 있음)**

| 조각 | 소스 | 등급 | 상태 |
|---|---|---|---|
| ① 0 V 환원 산물 집합 (Li₃P·Li₂S·LiCl) | `db/properties/oxidation_stability.json` 계보 · `sei_products.json` | ★ grand-potential | ✅ 있음 |
| ② 탄성상수 full Cij + B₀ | `elastic.json` `dft_0K_relaxed_ion_stress_strain_full_Cij` · `eos.json` | ★ paper-grade DFT (E_VRH 가 실험 ~23 GPa 와 일치) | ✅ 있음 |
| ③ 표면에너지 γ | `adhesion.json` `surface_energies` (`two_gamma`) | ⚠ **UMA 슬랩** — 같은 파일에 vacuum 아티팩트 이력 | ✅ 있음(등급 낮음) |

**할 일**
1. **ΔV_rxn 산출** — ①의 균형 반응식에 MP 셀부피를 넣어 *소모 SE 1 몰당* ΔV 를 낸다.
   ⚠ **정규화 기준을 열 이름에 박는다**(per f.u. / per atom / per anion), 그리고
   **음극에서 소모되는 Li 금속 부피를 포함한 값과 제외한 값을 둘 다** 낸다 — **부호가 갈리는 자리**다.
2. **응력 스케일** σ ≈ B·ε_v, ε_v = ΔV/V. ②의 B₀ 와 도핑계 B₀(`cascade_v23_champions.csv`
   `eos_B0_GPa`)로 범위를 낸다.
3. **Griffith 경로** G_c ≈ 2γ, **K_IC = √(E·G_c)** → 임계 결함 크기 a_c = K_IC²/(πσ²).
   ⚠ **이상취성이라 실제 인성의 하한**이고 γ 가 UMA 라 **자릿수 주장까지만**.
4. 산출물: `db/properties/interface_volume_stress.json` + Origin-ready CSV, 하우스 스타일 그림 1장.

**스코핑 결과 (⚠ 확정 아님 — 이 항목을 실제로 할 이유)**
- ②③ 로 낸 LPSCl 이상취성 **K_IC ≈ 0.2 MPa·m^½ 급**.
- 원고 **§5.1 이 인용하는 K_IC 는 0.2–0.4 MPa·m^½ 급**
  (`litdb/papers/miao2023_role_of_interfaces_solid_state_batteries.md` 대조).
  → 우리 값이 **그 구간 하단**에 앉는다. 이상취성이 하한이어야 한다는 기대와 **부호가 맞는다.**
- 그 K_IC 를 원고의 **임계 입자크기 ~3 μm** 에 되먹이면 필요한 국소 인장응력이 **수십 MPa 급**,
  이를 B₀ 로 나누면 **부피 불일치 ~0.3 %** 면 충분하다는 계산이 나온다.
  ★ **방향 주의 — 이건 원고를 반박하지 않고 지지한다**(기전이 매우 쉽게 성립).

**⚠ 스코핑 해석 정정 (2026-08-05, [Famprikis19] 반영)**
처음엔 *"우리 Griffith 값이 문헌 K_IC 구간 하단에 앉는다"* 를 **좋은 신호**로 적었다. 절반만 맞다.
[Famprikis19](*Nat. Mater.* 18, 1278)가 못박기를, **파괴인성은 탄성계수와 달리 치밀도·입경·불순물·
기존 균열·기공에 강하게 의존하며 실험으로 결정해야 하는 양**이다. 그러면:
- 문헌의 0.2–0.4 는 **특정 시편 미세구조의 값**이지 재료상수가 아니다.
- 우리 Griffith 값은 **이상취성 단결정 하한**이다.
- **둘은 애초에 같은 양이 아니다** → 근접성을 *"자릿수가 맞는다"* 이상으로 해석하면 안 된다.
→ #14 의 산출물은 **"K_IC 를 계산했다"가 아니라 "이상취성 하한을 냈다"** 로만 부른다.
그리고 실제 파괴 판정은 **K_IC 를 sweep 파라미터로 받는 DEM/CZM** 쪽 몫이다
(원전: `bucci2017…czm` — [Famprikis19] 의 K_IC 담론이 기대는 유일 근거).

**규율**
- γ 가 UMA 이므로 **문헌 K_IC 와의 근접성을 검증 논거로 쓰지 않는다** (`litdb` 소환값과 섞지 않기).
- **μm 급 입자 역학은 우리 셀(nm)로 못 다룬다.** 우리가 대는 건 **재료 상수**이고 입자 스케일은
  DEM/연속체 몫 — 이 경계를 흐리지 않는다.
- b2o3_champion 전단은 **withheld** 상태(`kb/results/b2o3_elastic_analysis_2026_07_03.md`) —
  도핑계 G 를 쓰려면 재측정이 먼저다.
- ✅ **탄성 쪽 앵커는 오히려 강해졌다** — [Famprikis19] 소환 thiophosphate glass **E ≈ 20 / G ≈ 7 GPa**
  (McGrogan 나노인덴테이션)가 우리 relaxed-ion 22.06 / 8.13 과 같은 자리이고
  clamped-ion 52.31 / 20.12 는 2.4–2.9 × 어긋나 배제된다.
  ⚠ **유리 vs 결정 아지로다이트**라 *"실험이 검증했다"* 는 금지 — *"같은 자리, clamped 배제"* 까지만.


### N. ✅ **gap 정본 fixed-occ 실행본** — **4/4 해소 · 닫힘** (2026-08-07 신규 · 2026-09-11 닫음)

> ✅ **2026-09-11 — modelc 확인, 이 항목 닫는다.**
> gabia `/data/work/runs/gap_nscf/modelc/nscf_gap.{in,out}`:
> `occupations='fixed'` · `K_POINTS 8 8 2` → **68 irr**(정본 `68 irr` 일치) · nbnd 190 ·
> **VBM 2.4447 / CBM 4.5436 / gap 2.0989**(정본 2.099, 소수 넷째 자리 재현) · `JOB DONE`.
> ⛔ **계산이 아니라 기록이 밀린 것이었다** — 08-31 16:51 시작본이 09-03 02:57 에 완주했는데
> 그 사실이 8일간 원장에 안 올라왔다. 오늘 같은 날 `fcgap`(힘 대조 파일럿)도 같은 이유로
> 다시 돌렸다. **던지기 전에 서버를 본다** 가 이 항목이 남기는 교훈이다.
> → `canonical_registry` modelc `method_integrity_flag` 해소 · `method_id` 에 `__k882` 복원
>   (⚠ 같은 라벨을 2026-08 에 한 번 잘못된 근거로 붙였다 철회한 적이 있다 — 이번엔 실제
>   실행본이 근거다) · `artifacts.json` `A-comp1-modelc-gap-run` → canonical.
> ⚠ 사본이 gabia 한 곳뿐이다(`needs_duplication`). 3중 수색 실패는 **2026-06-16 원본**에
> 대한 것이고 그건 지금도 없다 — 닫는 근거는 원본 발견이 아니라 **재계산 재현**이다.
> ⇒ 네 계(comp1·modelc·b2o3·lpsocl)가 이제 같은 `gap-fixedocc-eigenvalue-v1` 등급이다.
> 한 표에 나란히 쓸 때 더 이상 단서를 달지 않아도 된다.
> ⛔ 단 comp2(2.04)는 여전히 `legacy-dos-threshold__unverified` — 다른 줄이다.

> ✅ **2026-08-31 갱신** — 제목의 "4종 미확보" 는 낡았다.
> · b2o3 ✅ 2026-08-20d (백업 A, `occupations='fixed'`, VBM 2.4717 / CBM 4.4388 — 정본 일치)
> · lpsocl ✅ 2026-08-20g (kgy `03b_nscf_gap`, VBM 2.3870 / CBM 4.6179)
> · comp1 ✅ 2026-08-24 재계산 (VBM 2.1281 / CBM 4.1937 / gap **2.0656** / 170 irr).
>   2026-08-31 재실행도 `JOB DONE` 으로 같은 값.
> · **modelc ✅ 2026-09-03 완주** — 08-31 16:51 재시작(`--mca btl self,vader`, np 10 -nk 10)이
>   그대로 끝났다. 확인은 2026-09-11 (위 참조).
> 근거: `db/governance/artifacts.json` 의 `A-{b2o3,lpsocl,comp1-modelc}-gap-run` ·
> `canonical_registry.json` `_history` 2026-08-20d/g · `kb/methodology/offline_archive_index_2026_08_20.md`
> ⚠ 아래 표의 "(파일 없음)" 은 그 시점 기록이다.

**값을 의심하는 게 아니다** — comp1 2.066 / modelc 2.099 / b2o3 1.9671 은 `electronic.json` 이,
lpsocl 2.2309 는 **`lpsocl_dos_gap.json`** 이 정본으로 기록하고 있다(레지스트리 source_path 참조).
문제는 **재현성**이다.

우리 규율은 "갭은 **fixed-occupations nscf** 의 VBM/CBM 고유값만 인정" 인데,
**계통별 실행본**이 없다. 정확히 말하면:

- ✅ **방법은 repo 에 있다** — `tools/electronic/standard_dos/nscf_gap.in` 이 generic
  fixed-occ 템플릿이고 `occupations='fixed'` 다.
- ⛔ **계통별로 남은 `*_nscf.in` 은 전부 `occupations='tetrahedra_opt'`(DOS 용)** 이라
  fixed-occ 근거로 쓰면 안 된다.
- ⛔ 그래서 정본을 만든 **그 실행**(입력·출력)을 파일로 되짚을 수 없다.

★ 템플릿 주석이 결정적이다 — modelc(rhombo)에 **`6 6 2`** 를 제시한다.
DOS 용 `8 8 2` 와 다르다. 즉 DOS 파일만 보고 method_id 를 정정하면 안 됐다.

| 계 | standard_dos 의 nscf.in | electronic.json 의 kpts 기록 | 판정 |
|---|---|---|---|
| comp1 | `tetrahedra_opt` · k 8 8 8 | `170 irr (k888 nscf)` | k888 강하게 시사, 입력 미확보 |
| modelc | `tetrahedra_opt` · k 8 8 2 | `68 irr` | k-mesh **단정 불가** (템플릿은 6 6 2 제시) |
| b2o3 | (파일 없음) | `25 irr (fixed-occ nscf)` | **fixed-occ 명시** — 근거 제일 강함 |
| lpsocl | (파일 없음) | `lpsocl_dos_gap.json` 의 method 에 fixed-occ 명시 | 방법은 명확, 실행본 없음 |

⚠ 2026-08-07 5라운드에 modelc 의 `method_id` 를 `k882` 로 "정정" 했는데, 그 근거가
바로 저 tetrahedra 파일이었다 — **오류를 정정하면서 같은 종류의 오류를 반복했다.**
철회하고 k 표기를 다시 뺐다.

**닫는 방법 (순서대로)**
1. 실제 fixed-occ 입력·출력을 찾는다 (gabia `/data/work/` · kgy · KISTI 스크래치)
2. 없으면 백업에서 회수
3. 끝까지 없으면 **동일 조건으로 재계산**하거나, 그때까지 `provenance_open` 을 유지하고
   필요하면 status 를 낮춘다

레지스트리 4개 항목에 `provenance_open` 필드로 표시했고, **`validate_canonical.py` 가 매번 찍는다**
(요약 줄 + 전용 경고 블록). 레지스트리·문서에만 있으면 검사를 돌려도 무경고 ✅ 라 놓친다
— Codex 6라운드 후속 지적. 화면 값은 그대로 쓰되 이 사실이 같이 남는다.

- 근거: Codex 6라운드 감사 (comp1) + 확인 결과 4종 전부로 확대


### O. ✅ **Nd 갭 — 3종 자체 측정 완료 (2026-08-12 마감)** — 본문은 `## ✅ 닫힌 항목` 절. 정본값 frozen-4f **Nd₂O₃ 3.948 / LiNdO₂ 3.698 / Nd₂S₃ 0.770 eV** (`db/properties/sei_electronic.json`), MP 우회 폐기.

### P. 🔴 **SDCP·PTFE 자리 선호 — "Li 를 선호한다"는 지금까지 판정된 적이 없다** (2026-08-11 신설)

**✅ 2026-08-28 — `sdcp_neutral` 은 닫혔다.** 확정값·허용서술·금지서술·**재개 조건 4개**를
`db/properties/sdcp_neutral_closed_2026_08_28.json` 에 못박았다. 재개 조건(자리대비 n≥3 ·
쌍 DFT 이완 · k 직접검증 · 피복률 수렴) **밖의 이유로 다시 열지 않는다** — 조건 없이 두 번
닫았다가 두 번 물린 것이 이 문서를 만든 이유다 (CLAUDE.md 「마감 규율」).
~~이 항목에 남은 것은 doped 뿐이다.~~ ⛔ **2026-08-31 정정** — doped 도 2026-08-28 에 **마감됐다**(`sdcp_doped_closed_2026_08_28.json`, active·ratified, `D-2026-08-28-sdcp-doped-scope-closure`). neutral·doped 둘 다 마감이고 남은 것은 **재개 조건뿐**이다 (neutral 4건 / doped 회신 O 7건). ⚠ 아래 표·서술 중 doped 의 **자리선호 방향** 문구는 마감의 금지목록('무선호 를 포함한 방향 서술 일체')에 걸린다 — 원고·슬라이드에 쓰지 않는다.

**★★★ 2026-08-28 wave1.5 + 회신 M — 마감 보류로 정정.**
wave1.5 는 성공(basin A 확정, 3다리 검증)했으나, 그 위에 우리가 세운 **basin-매칭 ΔE_site 가
잘못된 보고량** 이었다(회신 M P0): 혼합-basin 쌍에서 다른 슬랩을 빼면 슬랩 gap 49.718 meV 가
산술적으로 들어와, "두 시드 1 meV 재현"(v2)은 착시였다. 직접 총에너지차가 진실이다:

| 조각 | net4 쌍 basin | 직접차 Ni−Li | 판정 |
|---|---|---:|---|
| ptfe_c10 | A/B 혼합 | +100.22 meV | ⛔ 자리선호 아님 (gap 포함). **pm1 단일 +49.77** |
| ptfe_dimer | **B/B** | +36.16 | ✅ 고정-basin. pm1 36.07 과 **0.087 meV** 재현 |
| sdcp_neutral | B/A 혼합 | −40.70 | ⛔ 동상. pm1 +9.27 — **30 meV 해상도에서 미해결** |
| sdcp_doped | **A/A** | −18.95 | 고정-basin이나 단일 시드·상대 스핀 미열거 — 인용 불가 |

허용 서술 (회신 M): 전부 **"UMA-selected matched pose 에서의 vertical energy contrast"** 로
한정. neutral 은 "무선호" 가 아니라 사전등록 판정바닥(max(30 meV, 쌍 편차) · n<3 NO_VERDICT —
`kb/questions/sdcp_site_preference.md`, **v2 가 이 자체 규약을 안 읽었다**) 아래 미해결.
"105 meV branch 갈림" 도 철회 — pm1 ΔE(+86.45, 미수렴 포함) vs net4 ΔE(−18.95)의 차였다.

라디칼을 닫으려면 (회신 M 설계): **statics 16개** = 2 site × 2 기판상태 × 2 상대스핀 × 2 상.
NUPDOWN 은 라디칼 기여 ±1 (2S_z) — net4 는 3과 5, pm1 은 AFM 배열 정/역 × NUPDOWN=1
(**NUPDOWN=−1 금지** — 해제 예약값). 원고에 핵심 아니면 **③ 제외 + 추출 부호만 유지** 권고.
phaseB 원자료(zip)는

프로토콜 정본: `kb/methodology/site_preference_protocol_2026_08_11.md`
도구: `tools/sdcp/site_screen.py` (게이트 회귀시험 11/11 통과) · 실행기 `run_site_screen_gabia.sh`

**★ 정정 (같은 날, gabia 216자세 전수 실측)** — 배포 자세 2종만 보고 "Ni 를 안 재봤다"고
적었던 것은 틀렸다. freeze 0.85 재스캔 전수를 게이트에 넣으면 **Ni 접촉 자세가 넉넉히 있다**:

| 조각 | 자세 | 게이트 통과 | **Ni 접촉** | 최단 Ni |
|---|---:|---:|---:|---|
| doped | 108 | 75 | **66** | 2.59 Å (H···Ni) |
| neutral | 108 | 90 | **54** | 2.57 Å (H···Ni) |

정확한 서술: **"안 재봤다"가 아니라 "짝을 안 지었다".** 챔피언이 Li 접촉이었을 뿐이고,
Li 자세와 Ni 자세가 같은 방향·roll 로 짝지어져 있지 않다. 게다가 **자리가 분자 방향에 종속**
(`etherO_down` r180/r270 → 거의 전부 Ni, r0 → Li)이라 방향 미고정 비교는 두 효과가 섞인다.
(배포 자세 2종이 Ni 접촉 없이 Li 만 갖는 것 자체는 그대로 사실 — 그 둘로는 비교 불가.)

**★ VASP 단일점 두 자세는 접촉 종류가 다르다** (Δ 인용 금지의 구체적 근거):
doped `r0_g20` 최근접 = **H···Ni 2.89 Å** (Li 3.06, 배위 없음) / neutral `r180_g22` = **O···Li 2.09 Å**
(진짜 배위, Ni 없음). Δ 는 "도핑 효과"가 아니라 "다른 접촉 방식의 차"다.

**★ 레거시 풀 오염**: neutral 18/108 자세가 가로 이미지 **4.01–4.03 Å** (`etherO_down` r90/r270)
— 순위 풀에 주기이미지 겹침 자세가 섞여 있었다.

**★ 게이트 재교정 (우리 초판이 틀렸다)**: "비금속···양이온 < 2.00 Å 일괄 = 반응" 컷이
O···Li 1.75–1.94 Å 를 33건 잘못 죽였다. Li–O 배위는 1.90–2.20 Å 가 정상이고 기체상 LiOH 는
1.58 Å 다 — **짧다고 반응이 아니다.** 원소쌍별 **탈락 <0.80 Σr_cov · 태그 <0.92 Σr_cov** 로 교체.
자체검사 14개(F···Li 1.35 탈락 / 1.60 태그 / 2.00 무태그)로 고정.
재교정 뒤 **같은 33건이 EXTRACTION 으로 다시 잡혔다**(수·격자점 분포 일치) — 짧은 O···Li 는
반응이 아니라 **술포네이트가 표면 Li 를 뽑아 올린 것**이었다. 초판은 맞는 답을 틀린 이유로 냈다.

**★★ 최종 판정 — 레거시 스캔으로는 자리 선호를 물을 수 없다** (검열-왜곡 검사 결과)

| 조각 | 검열 | 검열 최저 | 살아남은 최저보다 낮은 것 | 분포 Δ |
|---|---|---|---|---|
| doped | EXTRACTION 33, **전부 Li** | **−1.267** | Li **33/33** | −0.174 → **무효** |
| neutral | EXTRACT 26(Li) + IMAGE 18(Li9·Ni9) | −0.252 | Li 12/35 · Ni **9/9** | +0.146 → **무효** |

doped 의 "Ni 우세"는 Li 상위 33개를 통째로 잘라낸 뒤 찌꺼기를 비교한 **착시**다.
neutral 은 Ni 강한 자세가 이미지 게이트로 전멸했다. **둘 다 방향을 인용하면 안 된다.**
"가려지지 않았다"도 "졌다"도 아닌 **"이 데이터로는 물을 수 없다"**.

**★ 2차 재교정 후 재실행 결과 (확정)** — 엄격한 규칙(변위 Li>0.80 Å **AND** 기판 O 이웃
2개 이상 상실)으로 216 자세 전수 재판정:

| 조각 | 통과 | EXTRACTION | 변화 |
|---|---:|---:|---|
| doped | 75 | **33** | 그대로 — **진짜 추출로 확정** |
| neutral | 64 → **90** | 26 → **0** | 전부 정상 배위로 되살아남 |

**neutral 의 26건은 오판이었다** (거리 <2.20 Å 만으로 죽었다). Codex 지적이 정확했다.
**doped 의 33건은 엄격한 규칙에서도 그대로다** — 표면 Li 가 실제로 움직였고 배위를 잃었다.

> **★ 자기도핑이 Li 추출 경로를 연다** — −SO₃• 라디칼은 108 자세 중 **33**, −SO₃H 중성형은
> **0**. 단 UMA 기준이고, DFT+U 는 그 추출이 불리(`+0.336 eV`)하다고 이미 쟀다. 즉 이 비대칭은
> "doped 가 Li 를 뽑는다"의 증거이자 **"UMA 가 doped 에서만 추출 끝점을 과안정화한다"** 의
> 증거이기도 하다.

**★★ `champion_report.py` 의 −1.267 eV 정체 확정 → todo #30 닫힘**
freeze 1.0 → 0.85 에서 −0.258 → **−1.267 eV** 로 5배 깊어졌던 그 값이 검열된 33개 Li 접촉
자세의 최저와 **정확히 일치**한다. **−1.267 은 결합이 아니라 Li 추출 끝점**이고,
VASP+U 가 `dE_extract = +0.336 eV`(불리)로 이미 반증한 과정이다.
champion_report 가 사전등록한 세 가설 (a)화학흡착 (b)Li추출 (c)미수렴 슬랩기준선 중
**(b) 로 확정** — 사전등록 덕에 사후 합리화가 아니다.

**★ 별건 — 출처 불일치**: `db/structures/sdcp_poses_phaseB/` 는 freeze **1.0** 의 `r90_g22`/`r180_g01`
인데, `db/properties/sdcp_phaseB_dftu_v1.json` 의 VASP 단일점은 freeze **0.85** 의 `r0_g20`/`r180_g22` 다.
**구조 그림과 그 표를 한 자리에 올리면 안 된다.** 폴더 README 에 박아 뒀다. 0.85 기하는 repo 에 없다.

**막혀 있는 것**: `sdcp_v7c_neutral.xyz`(C₁₁H₁₆O₆S₂, 35) · `sdcp_v7c_doped.xyz`(C₁₁H₁₅O₆S₂, 34)
의 **기체상 ORCA 기하가 repo 에 없다** — gabia `$MOLDIR` 에만. 조성은 Phase-B 자세에서 분자를
떼어 역확인했다. → `run_site_screen_gabia.sh fetch` 로 회수 후 sha 고정.

**설계 요지** (하자 5개를 구조적으로 막음): 7자리 전수 × 피보나치 12방향 × roll 4 = 조각당 364 자세 ·
**Li/Ni 대조쌍 강제 보존** · freeze **1.0 과 0.85 이중 프로토콜** · 세로 이미지 게이트(샌드위치 재발 방지) ·
Li 추출 격리 · 판정 바닥 max(30 meV, 쌍 편차) · 검열(못 잼)과 패배를 분리.

**Codex 교차검증 상태**: 슬랩·PTFE 조각 sha256 동일 / Li·Ni·O_top 앵커 좌표가 독립 구현끼리
소수점까지 일치 / C10 가로이미지 문제를 양쪽이 독립 발견(Codex 는 azimuth 3개로 축소, 우리는 112건
자동 탈락) / 표면 자리 등가성 결론 동일. 우리가 추가한 것 = 추출격리·이중 freeze·SDCP 지원·
카이랄성 불변식·게이트 회귀시험. 아직 없는 것 = **basin 클러스터링(주기 RMSD)** — Codex 쪽을 이식할 것.

### Q. 🔴 **Li₃N(001) 6층 243원자 2점 테스트 — 원고 리비전의 유일한 진짜 구멍** (2026-08-12 신설)

방어 카드: `kb/syntheses/li3n_barrier_revision_defense_2026_08_12.md` (반론 C2·C3 가 여기에 걸려 있다).

- **무엇이 비었나**: 우리 Li₃N 장벽은 전부 **4층 슬랩**(Li₂N 4면 + Li 3면, 135+1 = 136 atoms)에서
  나왔다. 문헌 [54] Kim/Cui 는 6층. 계산 논문 리비전에 거의 반드시 오는
  "slab-thickness convergence?" 질문에 **지금 답이 없다.**
- **동시에 닫히는 두 번째 구멍**: 4층 슬랩에는 보고 최소점보다 **0.085 eV 낮은 2N-bridge pocket**
  이 있다 (drag p0, E_ads −3.073 vs −2.988 eV). 이게 얇은 슬랩 artifact 면 6층에서 사라지고
  문헌의 on-N 우물 순서와 일치하게 된다. `db/properties/diffusion.json` 의
  `li3n_drag_p0_site_identity_2026-07-17` 이 이 실험을 **결정 실험으로 지정해놓고 미실행**.
- **실행 방법**: 6층 3×3 N-노출 슬랩(243원자) 생성 →
  `tools/neb_diffusion/li3n_uma_investigate.py sites --layers 6 --supercell 3 3`
  (빌더 `build_li3n_001` 은 `tools/neb_diffusion/li3n_mlneb_gpaw.py`).
  구속이완 **2점만** (on-N xy · pocket xy, z 자유). kgy·gabia 한 대씩 나누면 병렬.
- **비용**: 243/136 → SCF 스텝당 5–6배. 며칠 규모.
- **왜 지금인가**: 리비전은 통상 2–3개월 뒤에 온다. 지금 걸면 질문이 올 때 답이 손에 있고,
  안 오면 안 쓰면 된다. 결과가 어떻게 나오든 우리에게 불리하지 않다
  (값 유지 → 수렴 확인 / pocket 소멸 → 문헌 일치 / 값 변동 → 투고 중에 알게 된 것).
- **함께 돌릴 것 — 3자리 스캔 (2026-08-12 추가)**: 우리 4층 슬랩의 최소점은 실측상
  **on-Li** 다 (사용자 육안 확인 + 배위 실측 + 2026-06-09 db 판정, 카드 §C7).
  문헌 [54]는 on-N 이 우물. 어느 쪽이 맞는지는 **atop-N / bridge 두 자리 구속이완**이면
  결판난다 (on-Li 는 min4 로 이미 있음). adatom xy: atop-N (7.560252, 0.150836),
  bridge (6.517350, 1.643699). 같은 두 자리를 6층에서 반복하면 두께 축까지 동시에 닫힌다.
- **상태**: 미착수. 입력 미생성. **원고 v5 는 자리 이름을 쓰지 않는 방향으로 회피 중** —
  리비전에서 물어보면 이 4런이 답이다.

---

### R. ✅ **litdb 인덱스 미편입 5편 + MLIP 3부작 비교표 — 닫음 (2026-08-19)** — 본문은 `## ✅ 닫힌 항목` 절. 앵커값 UMA 힘 MAE **30.0 meV/Å** (`db/properties/mlip_bench_li3ps4_uma.json`). ⚠ 구조적 원인(`--check` 를 세션 마감 절차에 넣기)은 **여전히 미결**이다.
---

### S. ✅ **U(Ni 3d) = 6.2 eV 의 원전 — 닫음 (2026-08-23, 신설 당일)**

- **무엇** — SDCP 원고 v5 SI Table S1 의 `Hubbard U (Ni 3d) = 6.2 eV` 만 Source 가 비어 있다.
  `kb/methodology/terminology_register.md` §42 가 이미 *"⚠ 원전 미보유(Dudarev)"* 로 기록.
- **왜 지금 문제인가** — 2026-08-23 지도교수 지시: *"영률 수치같은거 그런거는 뭘 참고해서
  쓴 거면 있어야지."* 정량값에 출처를 요구하는 규칙에 이 한 값이 걸린다.
- ✅ **닫힘 (2026-08-23)** — gabia 에서 `check_ldauu_provenance.py` 실행, **MATCH**:
  ```
  [API.MPRelaxSet.CONFIG]  Ni U = 6.2 (F/ · O/)
  O-group 대조: {'Co': 3.32, 'Mn': 3.9, 'Ni': 6.2, 'Fe': 5.3}
  ```
  O-group 네 값이 **MP 파라미터 세트 그대로**라 우연 일치가 아니다.
  ⇒ Table S1 의 Source 를 `Ref. S3, S4` 로 채웠다 (S4 = Jain 2011).
  ⛔ **12-08 정정**: Jain 2011 Table I 의 Ni = 6.0 eV (Wang 6.4) · 6.2 는 그 논문에 없다 — 원문을 안 읽고 단 인용이라 안 맞다 (SDCP v13 점검 §7 · 사용자 PDF).
  Wang–Maxisch–Ceder *PRB* **73**, 195107 (2006) 은 그 U 세트의 방법론 조상 —
  심사에서 더 요구하면 그때 추가한다.
- ⚠ **남는 것** — 이 확인은 "6.2 이 이 계에 옳다" 를 말하지 않는다. U 민감도(4 vs 6.2)는
  여전히 미실시다.
- **닫는 방법 (1분)** — 우리 6.2 가 Materials Project 기본값과 같은 값인지 확인:
  ```bash
  # gabia (SDCP 계산이 있는 곳) — repo 는 /data/work/repo, uma env
  ssh root@121.78.116.27
  cd /data/work/repo && git fetch origin
  git show origin/claude/md-status-monitoring-q2xbu1:tools/sdcp/check_ldauu_provenance.py > /tmp/chk.py
  python3 /tmp/chk.py          # rc 0 MATCH / 1 MISMATCH / 2 확인불가
  ```
  - **MATCH** → 인용 후보 Wang–Maxisch–Ceder *PRB* **73**, 195107 (2006) ·
    Jain *et al.* *PRB* **84**, 045115 (2011). 생성기
    `docs/manuscripts/sdcp_dft_methods_build.js` 의 `ROWS`·`REFS` 각 한 줄만 고치면 끝.
  - **MISMATCH** → 출처가 MP 가 아니다. Source `-` 유지하고 **그 사실을 카드에 기록**.
- ⚠ **이 확인은 "6.2 이 이 계에 옳다" 를 말하지 않는다.** U 민감도(4 vs 6.2)는 미실시 —
  심사에서 물으면 별개 계산이다.
- 관련: 항목 P (SDCP·PTFE 자리 선호) · `kb/syntheses/sdcp_eads_revision_defense_2026_08_23.md`
- 도구: `tools/sdcp/check_ldauu_provenance.py` (`--selftest` 7/7, 음성 경로 포함)

## 📄 PDF 확보 대기 (원전 미보유 — 웹/재인용 딱지 상태)

| # | 서지 | DOI | 왜 필요한가 |
|---|---|---|---|
| ~~1~~ | ✅ **확보·다이제스트 완료 (2026-07-28)** de Klerk et al. | 10.1021/acs.chemmater.6b03630 | digest: deklerk2016_diffusion_site_disorder_argyrodite.md — 75%는 min-rate 지표·비단조·단일 배열이었음이 판명. ✅ SI 통합 완료(2026-07-28) — Tables S1-S3 전표 수록, figure-read 값 SI 정밀값으로 교정(75/50 비 1.99x 확정, 300K σ* Cl 최대 교정) |
| 2 | Adeli et al., Angew. Chem. Int. Ed. 58, 8681 (2019) | 10.1002/anie.201814222 | Li5.5PS4.5Cl1.5 실험 원전 (9.4 mS/cm) — modelc Cl-rich Rietveld 점유율 ground truth |
| 3 | Deng, Wang, Chu, Luo, Ong, J. Electrochem. Soc. 163, A67 (2016) | 10.1149/2.0061602jes | SQS 반례 원전 (A=0.92) — ordered_vs_disordered 문서 '경계 사례' 논증의 원본 |
| ~~4~~ | ✅ **확보·다이제스트 완료 (2026-07-28)** Kim et al., Nano Energy 124, 109436 | 10.1016/j.nanoen.2024.109436 | **신규성 판정 완료**: enumerate 6 특성배열+단일 random supercell, config-분산 오차막대 **없음** → 우리 다중 config×멀티시드 산포 보고는 신규 기여로 원고 기재 가능 (digest: kim2024_mtp_argyrodite_disorder_gb.md) |
| ~~5~~ | ✅ **확보·다이제스트 완료 (2026-07-28) — 단 귀속 오류 판명** Schlem et al. AEM 1903719 | 10.1002/aenm.201903719 | 실물 = **Li3MCl6(Y,Er) 기계화학 논문, LPSCl 데이터 0건** → 'ordered 0.25' 앵커 철회, li_transport 정정 완료. '무질서=공정변수'의 최정밀 외부 실증(Er 무질서 88→2.5% 연속 조절)으로 가치 전환. **신규 미결: LPSCl 0.25/0.22의 진짜 원전 추적** (후보: Schlem 2019 계열 argyrodite 논문 — 서지 확인 필요) |
| (6) | Kim rapid-thermal (10.2 mS/cm, liu2022 재인용) | liu2022 참고문헌에서 확인 | 공정–무질서 관계 보강 (우선순위 낮음) |
| 7 | **Chouchane, Yao, Cronk, Zhang, Meng**, "Improved Rate Capability for Dry Thick Electrodes through Finite Elements Method and Machine Learning Coupling", *ACS Energy Lett.* **2024, 9, 4** | (미확인) | **DEM/미세구조 트랙 직접 선행** — `Library of Real Particles → Stochastic Generation → FEM → 입자별 평균 SOD → Random Forest` 워크플로. Chouchane 은 ARTISTIC(Franco) → Meng 계보. `talks/moon2026_cau_...` 슬 32가 "Reference Work"로 인용. 2026-08-03 덱 재판독으로 발견 |

확보 시 "논문 에이전트"(litdb-curator)로 다이제스트 → 서베이 ⚠딱지 승격.
진행: #1 de Klerk·#2 Adeli·#3 Deng·#35쌍·#36쌍(Schlem 추정) — 2026-07-28 큐레이터 5기 가동.

### 스크리닝 방법론 논문 위시리스트 (지도 피드백 "co-doping screening develop" 지원)

| # | 서지 | DOI | 왜 |
|---|---|---|---|
| S1 | Xiao, Wang, Ceder et al., *Joule* 3, 1252 (2019) "Computational screening of cathode coatings" | 10.1016/j.joule.2019.02.006 | **cascade의 직계 조상** — 양극 코팅 HT 스크리닝의 표준 프레임 (안정성+ESW+수송 게이트) |
| S2 | Zhu, He, Mo, *ACS Appl. Mater. Interfaces* 7, 23685 (2015) | 10.1021/acsami.5b07517 (구기재 5b01004는 오기 — PDF 실물 확인) | **grand-potential ESW 방법 원전** — 우리 oxidation CSV가 쓰는 바로 그 방법 |
| S3 | Richards, Ong, Ceder et al., *Chem. Mater.* 28, 266 (2016) "Interface stability" | 10.1021/acs.chemmater.5b04082 | pseudo-binary 계면 반응성 — MLIP 캠페인 ①(Li\|SE)의 열역학 짝 |
| S4 | Sendek et al., *Energy Environ. Sci.* 10, 306 (2017) "12k candidates" | 10.1039/C6EE02697D | **ML 스크리닝 대표작** — TabPFN 노선의 선행, 발표 인용 앵커 |
| S5 | Kahle, Marcolongo, Marzari, *EES* 13, 928 (2020) HT-AIMD 스크리닝 | 10.1039/C9EE02457C | AIMD 기반 HT의 방법 규율 (수렴·통계) — 우리 MD 규율과 대조 |
| S6 | Fujimura et al., *Adv. Energy Mater.* 3, 980 (2013) | 10.1002/aenm.201300060 | ML×전도도 예측의 원조 — 역사 앵커 |
| S7 | Ong et al., *EES* 6, 148 (2013) Li₁₀±₁MP₂X₁₂ family | 10.1039/C2EE23355J | 조성족 치환 스크리닝 원형 (LGPS M/X 스캔) |

## 🧠 ML 후속 (트리거 대기 — 데이터 나오면 전체 진행)

> 랩 PPT(TabPFN) 판독에서 나온 계획: kb/projects/ml_opportunities_from_lab_ppt_2026_07.md.
> 각 항목은 **트리거 조건**이 충족되면 착수한다.

### M1. TabPFN 벤치 — codoping 비선형 타깃
- **트리거**: 없음 (지금 가능 — 로컬 WSL/kgy GPU 반나절).
- 내용: champions Δe_post_anneal · litransport bvs proxy를 조성 특징에서 TabPFN으로
  예측, 현행 numpy ridge와 LOOCV 성능표 비교 → 사이트 ML 탭에 병기.
  근거: litdb hollmann2025 (≤10k행/500특징 스윗스팟, 튜닝 0).
  + [Sendek17 선례 이식] X-randomization(랜덤 대비 농축배수로 보고) + cR²_p
  유의성 — 소표본(그들 40 ≈ 우리 47) 정직성 지표의 인용 선례 확보.

### M2. pair CV를 leave-one-dopant-out으로 (codoping_ml v2.1)
- **트리거**: 없음 (코드 수정만).
- 내용: 같은 도펀트를 공유하는 쌍(A–B, A–C)은 비독립 — pair 단위 CV는 누수.
  랩 PPT의 Group-CV 관행 대조에서 발견한 우리 구멍.

### M3. TabPFN 역설계 루프 1회전 → 첫 실측 라벨
- **트리거**: M1 완료 + gabia GPU 여유 (comp1 seeds 종료 후).
- 내용: 가상 후보(1081쌍 × 농도축) TabPFN 스코어링 → 불확실성 페널티로 상위 5쌍
  선별(winner's curse 완화 — [Sendek17]의 적용영역 d/ε/A 3지표가 기성 구현체,
  P_LR vs d 그림 양식 그대로 이식) → UMA 공동치환 슈퍼셀 검증 = codoping 첫 라벨.
  mlip_next_campaigns ①(Li|SE 계면)과 후보 공유.

### M4. disorder 서러게이트 (active learning)
- **트리거**: disorder ensemble d×cfg 표본 ≥ 9 (현재 3). ~~Kim 2024 PDF~~ ✅ 확보 완료(2026-07-28) — 기술자 설계 시 그들 E_rel·Boltzmann 가중 방식 참조 가능.
- 내용: 배열 기술자(anti-site 분포·Ewald·BVS 채널%) → D 예측, 다음 cfg 선택에 사용.

### M7. MD 프로토콜 업그레이드 2건 (Kahle 2020 이식)
- **트리거**: comp1 멀티시드 수확 시 함께 적용 (코드 반나절).
- 내용: ① MSD 피팅창 t'-스캔 1회 검증(우리 2-50 ps 고정창이 창 길이에 둔감함을
  데이터로 입증 — Kahle Fig S3 양식) ② Ea에 Bayesian 오차 전파(현행 시드 std 보완).
  근거: kahle2020 digest §3 — per-material 자동 수렴판정·블록 분산 SE의 원전.

### ~~M6~~. ✅ cascade 양극 반응성 게이트 — **완료·판정 완료 (2026-08-20)** — 본문은 `## ✅ 닫힌 항목` 절. 판정 요지: 게이트가 **vacuous**(unique_kill 0) — 맞는 물리가 변별을 주지는 않는다.

### M5. P2D 물성 export 인터페이스 (랩 P2D 데이터셋과 동기화)
- **트리거**: 랩 후막 전고체 P2D 데이터셋 스키마 확정 (다음주 랩 계획).
- 내용: db/properties(σ·E·ESW)를 P2D 입력 파라미터 포맷으로 내보내는 export —
  DFT(우리)→P2D(랩)→TabPFN 멀티스케일 연결. ⚠ σ는 MLIP 상한임을 명시 필수.

## 🎤 심포지엄 대응 (2026-07-28 신설 — T1–T8)

전지기술 심포지엄 2026 기술세션 3-3(이상욱, 성균관대) · 3-4(문장혁, 중앙대) 덱 분석에서 나온 실행 항목.
전체 근거·좌표는 **`kb/projects/symposium_2026_competitive_analysis.md`**,
digest는 `litdb/talks/`, 벤치마크 수치는 `db/properties/external_benchmarks_symposium_2026.json`.

| ID | 항목 | 왜 (우리 약점/기회) | 비용 | 우선 |
|---|---|---|---|---|
| **T1** | **UMA 외삽 대리지표 설계** (재정의 2026-07-28 · **원전 확인 2026-08-26**) | 우리 MLIP-MD는 **스냅샷 수준 외삽 판정이 전무**하다. ⚠ 이상욱 랩의 γ(=γ_select 2 / γ_break 10→5→2)는 **MTP 선형 기저 위 maxvol·D-optimality 정의**라 UMA(비선형 등변 GNN)로 **숫자를 그대로 옮길 수 없다** (⚠ *"정의 자체가 없다"* 는 2026-08-26 에 **과했던 것으로 판정** — 아래 🔴 참조). 이식할 것은 논리뿐: ①대리지표 하나 정한다 ②**선별 문턱과 중단 문턱을 분리** ③중단 문턱을 조여 수렴 판정. 후보 대리지표: 궤적 스냅샷 UMA vs DFT 단일점 오차 분포 / 앙상블 분산. 🆕 **2026-08-26 · Shapeev 2016 본문 확인** (`litdb/papers/shapeev2016_moment_tensor_potentials.md`): **⛔ 그 논문에 γ 는 없다** (전수검색 `active learn`·`maxvol`·`D-optimal`·`extrapolat`·`grade` 전부 0회 — 학습이 100 % passive). ⚠⚠ **그 논문의 `γ` 는 ℓ₂ 정칙화 파라미터**(`Table 5.1` MTP₁ 3·10⁻⁹ / MTP₂ 0) — **외삽등급과 섞으면 T1 이 통째로 틀린다**. **확보한 것 = γ 의 전제**: `V = Σ_α c_α B̃_α(u)` 는 **계수에 선형**이고 학습이 `Xc = g` 라 **설계행렬 `X` 가 존재**한다 ⇒ *"MTP 에는 `X` 가 있다"* 를 **원전으로** 쓸 수 있게 됐다(전엔 덱 숫자뿐). 🔴 **그러나 여기서 *'UMA 에는 정의 불가'* 로 넘어가면 근거를 넘는다** (2026-08-26 정정 — Shapeev 2016 판독만으로 내린 결론이었다): **Gubaev 2019 본문이 정반대를 말한다** — *"As the model in this paper has a **nonlinear dependence on its parameters**, we apply a **generalization of the D-optimality criterion to the nonlinear case**"*. 즉 **비선형 모델로 가는 길이 이미 논문에 있다.** ⇒ 현재 판정: **정의는 일반화될 수 있고, 우리를 막는 것은 `X`의 부재가 아니라 OMat24 훈련셋을 우리가 갖고 있지 않다는 것**(실무적 장벽). 이 편이 T1 에 **유리하다** — *"원리적으로 불가"* 가 아니라 *"대리지표를 세우면 된다"* 가 되기 때문이다. ⚠ 확정은 **Gubaev 2019 · Podryabinkin 2017 본문 판독 뒤**(둘 다 inbox 대기). 그 전까지 어느 쪽도 원고에 쓰지 않는다. **추가 논거**: MTP 는 기저 수 `#A` 를 42→9,300 으로 키워 힘오차를 5배 낮출 수 있는데(`Fig. 5`, `(#A)^−0.227`) **UMA 엔 그 손잡이가 없다** ⇒ 우리 신뢰 논증은 *"수렴을 보였다"* 가 못 되고 *"범위 안임을 보였다"* 여야 한다 = **T1 이 필수인 이유**. **남은 것**: γ 문턱(2 · 10↔5↔2)의 정본 — **Podryabinkin & Shapeev 2017**(CMS 140, 171–180) 유력하나 **본문 미확인**. 확보 전까지 문턱 숫자의 출처는 **덱(citable=no)** 뿐 | 중 | **1** |
| **T7** | **3계층 스킬 로딩** (Level 1 YAML 메타 ~100토큰 신설) | 우리는 Level 2만 있다(CLAUDE.md + tools/). 매 세션 전체를 훑는 구조적 이유 | 소 | **1** |
| **T2** | **ICOHP 기반 P–S 약화 기술자** | `air_hsab` 정성 tier를 정량으로. 그들은 양성자화 시 ICOHP −6.43 → −4.69 eV (27% 약화) | 중 | 2 |
| **T4** | **반응좌표 기반 검증셋** | pre-mixing→reactants→TS→products 단계별 UMA vs DFT 단일점. 학습이 아니라 **검증**으로 전용 | 소 | 2 |
| **T5** | **영역분해 MSD** | 계면/벌크 구획 마스크로 D 분리. 기존 파이프라인 확장만 | 소 | 2 |
| **T3** | **Li\|LPSCl 반응 MD (UMA)** — 프로토콜 확정 | 완전 공백 축. **셀** Li(100)‖LPSCl(100) 직접접촉, 횡단면 ~3 nm², Li 6 nm ‖ LPSCl 10 nm (~7,000원자), NVT **350 K**, **≥20 ns**. ⚠ **우리 표준 200 ps로는 결정 핵생성(11 ns)을 절대 못 본다 = 결과가 없다.** 비용 초과 시 [두께 절반 + 20 ns] > [두께 유지 + 2 ns]. **1순위 관측량은 D가 아니라 잔존 PS₄ 층수 vs 시간**(z-bin + P–S 거리컷; **층 간격 ≈0.5 nm = a/2** 로 nm 환산 — 2026-08-04 검산). 착수 전 게이트: 1 ns UMA MD → 20 ps 스냅샷 → QE 단일점 대조 (UMA는 Li 금속‖황화물 반응 영역에서 검증된 적이 없다 — Li₃N 편향 전례). 벤치마크: interphase ~11 nm · Li₂S 결정화 · D비 0.36. **★★ 2026-08-26 — 벤치마크 3줄에 실험 쪽 불확도를 달았다** (Luo 2022 원논문 본문+SI 정독, `litdb/papers/luo2022_cryotem_li_dendrite_sulfide_interphase.md` §11b): **① interphase ~11 nm** — 대조군인 실험 cryo-TEM `~12 nm` 는 **덴드라이트 1개·시야 1개·측정 화살표 1개**이고 **오차막대·s.d.·N 이 하나도 없다**; 게다가 실험 계는 **평면 Li 슬랩이 아니라 셀을 단락시킨 단일 Li 덴드라이트를 기계적으로 뜯어낸 껍질**(HRTEM 시야에 LPSCl 이 없다 → **12 nm 는 하한일 수 있음**), 조건은 **25 °C·48 h**(우리 350 K 와 다름), 두 온도 시료는 **전착 전하량이 ~4× 다르다**(0.4 vs 0.6 mA cm⁻²). ⇒ 🔴 **"11 vs 12 nm 일치" 를 정량 일치로 쓰지 않는다 — 허용은 "같은 자릿수(10 nm 급)" 까지.** **60 °C 두께 숫자는 원논문에도 없다**(비정질 바깥층 `~3 nm` 뿐). **② Li₂S 결정화** — 여기는 **오히려 단단해졌다**: 실험(0.33 nm (111) fringe + FFT + Raman 372 cm⁻¹)·MTP MD·우리 열역학 3산물이 **서로 다른 이유로 "결정상은 Li₂S 하나"** 로 수렴한다 ⇒ **T3 성공 판정 1순위를 두께가 아니라 이쪽으로 옮긴다.** ⚠ 단 실험의 상 동정은 **d=0.33 nm 하나뿐**(EELS/EDS/SAED 0건)이고 **지지막 graphite (002)=0.335 nm 와 사실상 구별 불가** — 동정을 살리는 것은 TEM 이 아니라 **Raman** 이다. **③ D비 0.36** — 실험 쪽 대조값이 **아예 없다**(Luo 에 확산계수 0건). 계산-계산 대조로만 남는다. **④ 신규 T3 관측량**: Luo 에 따르면 고온(60 °C)은 **다핵 → 다결정 → 입계** 영역이고 우리 350 K 는 그보다 더 높다 ⇒ T3 계면상이 **다결정·비균일이어도 정상**이다. **"결정립 개수/배향 분산"을 관측량에 추가**한다(z–t 밀도 열지도만으로는 안 잡힌다). **⑤ 시간척도 경고**: Luo 의 AIMD 는 500 K·**8 ps** 에 결정 Li₂S 가 생겼다 주장하지만 MTP 는 350 K·**11 ns** — **1,000× 충돌**. 우리는 Luo 계산부를 채택하지 않는다. **★ 2026-08-04 실물 검증 추가**: ① **구획 마스크를 "계면 ±d"로 잡지 말 것** — 결정 Li₂S 핵은 **계면에서 LPSC 쪽 ~3 nm 안쪽(z≈75 Å, 초기 계면 z≈105 Å)**에서 시작한다 → **LPSC 쪽 0–5 nm 를 독립 bin** ② **초기 접촉 간격·평형화 프로토콜을 명시**할 것 (원논문은 *"direct contact"* 한 마디뿐, 이완 절차 0줄 → "즉시 분해"가 초기 배치 의존일 수 있음) | 대 | **2** |
| **T8** | **P2D 파라미터 export** (=M5) | 문장혁 랩 발표로 **소비자가 특정됨**. 우리가 파라미터 생산, 그들이 셀 스케일 소비 | 중 | 3 |
| **T6** | **litdb 그래프층** | 멀티홉 가설 생성 부재. digest **위에** 얹기(대체 아님) — 방법 맥락·인용금지 규칙 보존이 조건 | 중 | 4 |

**하지 않기로 한 것**: CSP(문제설정 다름) · 자체 MLIP 학습(UMA 횡단 속도가 우리 강점) ·
셀 스케일 FEM(상하류 관계 유지).

### T9–T12 — 이상욱 랩 논문 실물에서 추가된 항목 (2026-07-28)

| ID | 항목 | 근거 (논문 실물) | 비용 | 우선 |
|---|---|---|---|---|
| ~~**T9**~~ | ✅ **완료 (2026-07-28)** — 계면 상대 5종 {양극 만충/반충, **SE(LPSCl)**, **Li 음극**, LiNbO₃ 대조} 47종 (옛 06-29 판 · 지금 풀 91) 전수 | **M6의 'vacuous' 판정을 우리 데이터로 확정 반증.** 축별 탈락: 양극 만충 **2** · 반충 **3** · **SE 29** · **Li 음극 35** · LNO 4. 코어 생존자 **11 → 3종**(CaF₂·LiF·MgO). 앵커 재현도 정확 — LPSCl vs Li −541.5 (Lee 2024 Li₆PS₅I −539.2, 0.4% 차) · vs LNO −108.8 (−107.5, 1.2%). 상세: **판정 이력 V1** | — | ✅ |
| ~~**T10**~~ | ⛔ **폐기 (2026-07-28)** — E_hull 필터가 우리 풀에서 무력 | **예측이 빗나갔다.** hull ≥ 50 meV 탈락 **0종**(최대 CrO₃ 46, 나머지 ~0). 원인은 기준이 아니라 **풀**이다 — 47종 (옛 06-29 판 · 지금 풀 91)이 애초에 안정한 흔한 이성분 화합물로 큐레이션돼 있어 어떤 열역학 안정성 기준도 통과한다. → 음성 결과를 `pool_provenance` 논증의 **정량 근거**로 전환. ⚠ '안정성이 안 중요하다'가 **아니다** — 발견 깔때기(Kim 2026은 ECW에서 94.3% 제거)에선 압도적으로 센 게이트고, 우리 풀은 그 단계를 이미 통과한 상태에서 시작할 뿐. 상세: **판정 이력 V2** | — | ⛔ |
| **T11** | 🔶 **부분 완료 (2026-07-28)** — pseudo-binary ΔE_H₂S 47종 (옛 06-29 판 · 지금 풀 91) 계산됨 | 최악군이 전부 알칼리·알칼리토 산화물(Na₂O −192 · BaO −160 · SrO −116 · Li₂O −108 · CaO −74 meV/atom)로 화학적으로 타당. 불화물은 전부 0 근처. Li₂O·CaO는 SE 축에서도 탈락 = 두 축이 같은 화학을 다른 각도에서 본다. **⚠ 남은 것: host LPSCl 자체의 ΔE_H₂S 기준선** — 없으면 '개선인지'를 말할 수 없다. ⚠ 이상욱 랩 반응 MD(SevenNet 500 ps, ICOHP, Sn 유인)와 **같은 것이 아니다**(0 K 열역학 vs 동역학) | 소 | **1** |
| **T12** | **van Hove 상관함수** MSD 파이프라인 추가 | Lee 2024 Fig 3e: "cage에 갇힘 vs 자유 확산"을 MSD 기울기가 아니라 **거리–시간 지도**로 판별. 우리 disorder_ensemble의 "ordered frozen" 판정을 선명하게. **✅ 도구 확정 (2026-08-04 ESI): `pymatgen-diffusion`**(Note S4, Zhu 2015) · G_s/G_d 분해 eq S4 — 그들도 **G_d 결과는 미게재**라 우리가 G_d 를 그리면 그 자체로 신규. ⚠ 도입 시 **컬러 정규화 기준 명시 필수**(§11-N8). ⛔ **2026-08-04 [Jun22] 본문 실물 검증 — 판정축은 self-part 한정**: Jun 2022 Fig 4(c) 는 **σ 가 10⁴ 배 다른 세 배열의 G_d 지도가 육안 구별 불가**였다(§20.7). G_s 는 갇힘을 확실히 가르지만(⚠ 띠 중심 ~4 Å, 5 Å 은 상한) **G_d 는 전도도 판별력이 없다** → 우리 게이트 판정에는 **G_s 만** 쓰고, G_d 는 협동성의 정성 서술로만. `[Lee24MO]`·`[Kim25CSP]` 에 이어 **3건 연속 같은 방향** | 소 | 2 |
| **T14** 🆕 | **Li–(S,Cl)₄ CSM(연속대칭척도)을 기존 UMA-MD 궤적에 후처리** (2026-08-04 신설) | Kim 2025 CSP 본문 실물 검증(`kim2025_csp…` §19 N5): 그들의 인과사슬 `edge-sharing → 왜곡↑ → D↑` 에서 **첫 화살표는 Li₄SiGeS₆에서 끊기고 뒤 고리(CSM↔D)만 남는다** — Fig 5b 최고 CSM(5.5–6.0)은 edge 가 아니라 **corner rank 8·9·10** 이고, 그 셋이 Fig 3d 에서 **corner 중 유일하게 D≠0**. → **CSM 은 연결방식의 부산물이 아니라 독립 기술자**이므로, corner/edge 축이 정의되지 않는 우리 host 에서도 **의미가 있다**. 구현은 pymatgen `chemenv` 또는 SI eq 10 직접(≈30줄), **새 시뮬레이션 0**(기존 600 K 궤적 재사용). BVSE 채널 % 와 **교차검증** — 두 지표가 어긋나는 도펀트 자체가 결과. ⚠ 그들은 **같은 조성 안 폴리모프 줄세우기로만 검증** → 47종 (옛 06-29 판 · 지금 풀 91) 횡단 사용은 논문 미검증 용법, "농도별 상대 지표"로만 | 소 | 2 |
| **T15** 🆕 | **순위·비율 주장에 "시뮬레이션 온도의 D" 를 의무 병기** (2026-08-04 신설) | Kim 2025 LYC 본문 실물 검증(`kim2025_li3ycl6…` §20a·N1): Fig 4 의 600 K 총 MSD 는 기보고 4골격이 **92–115 Å² = ±12 %** 인데 300 K 외삽 σ 는 **3.4–18.8 = 5.5×** 로 벌어지고, **hcp_2 는 600 K 최속인데 300 K 에선 밑에서 둘째로 순위가 뒤집힌다**. 즉 논문 제목 주장("hcp > ccp")이 전부 **외삽이 만든 것**인데 Ea 는 본문에 한 개도 없다. 같은 논문의 antisite 축도 동일(600 K 총 MSD 103 → 108 인데 σ 12.6 → 3.6). **우리도 600/800/1000 K → 300 K 외삽이라 노출이 같다.** → 규율: σ 비교표·그림에 **T_sim(600 K)의 D 열을 함께** 싣고, `D(600 K)` 서열과 `σ(300 K)` 서열이 어긋나면 **그 불일치를 결과로 기술**한다. 첫 적용 대상 = **Nd σ-drop 0.52×**(Ea 0.224≈0.227 불변 → prefactor 지배 서사가 600 K D 에서도 보이는지). 구현은 `tools/ionic/` 기존 산출물 재집계 = **새 시뮬레이션 0** | 소 | **1** |
| **T16** 🛠 | **다원자 음이온 회전 자기상관을 기존 궤적에서 후처리** (2026-08-26 신설 · **2026-08-28 도구 완성** `tools/ionic/anion_rotation_acf.py`, selftest 20건 — 돌리는 것만 남았다. 도구가 τ 를 내는 조건이 셋 다 갖춰져야 한다: 강체 아님 · 고원(libration) 아님 · **τ 가 창의 50 % 이내**. 셋 중 하나라도 걸리면 τ 대신 사유를 낸다) | `shin2026_bh4_reorientation_li_transport_li6ps5x` 실물: ⁷Li 와 ¹¹B 의 SLR **Ea 가 세 시료 모두 0.01 eV 이내로 붙고 함께 움직이는데 ³¹P 만 따로 논다**(Li 0.27/0.29/0.35 · B 0.28/0.30/0.34 · P 0.18/0.16/0.16). 그리고 **회전 자유도만 얼린 대조 MD 에서 D(500 K)가 네 배열 전부 2.0–3.0배 감소** (`Table S9`) — 인과 증거다. **우리 축엔 회전 자유도가 아예 없다**(정적 기술자만: 자리·채널·BVSE·blocking). **구현 = 새 시뮬레이션 0회**: 필요한 것은 P–S 결합벡터 시간열뿐이고 우리 궤적(600/800/1000 K · 200 ps · dt 2 fs)에 이미 있다. 배향 자기상관 C_ℓ(t) → τ_rot → Ea_rot 를 뽑으면 **¹¹B SLR 의 계산 대응물**이 되고 우리 Li Ea 와 **같은 단위로** 비교된다. T12(van Hove)·T14(CSM)와 같은 "기존 궤적 재사용" 계열. ⚠ **한계 — 우리 host 엔 BH₄ 가 없다.** 우리가 잴 수 있는 것은 PS₄ 회전이고 그건 그 논문이 **"안 돈다"고 판정한 대상**이다 ⇒ "PS₄ 느리다"가 나와도 **재확인이지 신규가 아니다**. **신규가 되려면** Cl 함량(comp1→modelc) 의존성이나 **우리 도펀트(B₂O₃·O 치환)가 PS₄ 회전을 바꾸는지**를 재야 한다 — 거기가 문헌 공백이다. ⛔ **BH₄ 를 cascade 도펀트 축에 넣는 것은 별개 문제이고 지금은 못 한다**: BVSE 에 **Li–BH₄ R0 파라미터가 없고**, 다원자 회전체를 점 이온으로 뭉개면 이 논문 결론을 **원리적으로 못 본다**. UMA 도 음성테스트 선행 필요(Li₃N 전례 · B–H 신축 주기 0.01–0.03 ps 라 dt 2 fs 가 아슬아슬) | 소 | **2** |
| ~~**T13**~~ ✅ **완료 (2026-08-29 · ⏭-1)** | ~~MSD 생산길이 200 ps 의 타당성 재검토~~ (2026-08-04 신설) | Lee 2024 ESI 실물: 그들은 **NPT 10 ns = 우리의 50배**. 우리 창(2–50 ps)이 고정이라 길이 자체가 곧바로 치명적이진 않지만, **느린 계에서 창 안의 유효 hop 수가 충분한지** 점검이 필요. 참고로 그들 Fig S5(a) 는 10 ns 에도 MSD 26 Å²(RMS ~5 Å)에 그친다 — **길이만으로 해결되지 않는다**는 반증이기도 하다 | 중 | 3 |

> 🔑 **T9·T10·T11은 셋 다 비용이 작고 셋 다 우리 깔때기의 약점을 직접 친다.** M6 인프라를
> 그대로 재사용하므로 묶어서 한 번에 돌리는 것이 맞다.

> 🔁 **2026-08-04 · Lee 2024 ESI 29 pp 실물 검증이 T10·T11 의 성격을 바꿨다**
> (`litdb/papers/lee2024_multicomponent_argyrodite_mixed_oxidation_mtp.md` §12):
> - **T10 (E_hull)** — 이미 V2 로 폐기됐지만, **애초에 베낄 레시피 자체가 없었다**:
>   ESI 29 pp 전체에서 `hull`·`convex`·`synthesiz` 검색 **0회**. 어떤 상도표·참조 DB·functional 로
>   hull 을 잡았는지 **본문에도 ESI 에도 기술이 없다.** → 폐기 판정과 무관하게, 이 논문을
>   **E_hull 방법 출처로 인용하면 안 된다.**
> - **T11 (ΔE_H₂S)** — ⛔ **'그들 Table S4 값을 이식한다'는 선택지가 사라졌다.**
>   ESI Table S3/S4 를 85행 전수 전사해보니 **할로겐을 분해하지 못한다**: Cl↔Br 8쌍 중 **7쌍 계면
>   3값 완전동일**, D₁.₅ 혼합비 뒤집기 **7/7 완전동일**, I/Cl/Br 3종 통째 동일 골격 4개
>   (그런데 같은 묶음 σ 는 최대 **3.18×** 차). 우리 축은 **Cl-rich** 이므로 **직접 계산 필수로 승격.**
>   ✅ 다만 우리 T9 앵커 재현(−541.5 vs −539.2, −108.8 vs −107.5)은 **여전히 유효**하다 —
>   그 앵커는 **모체 Li₆PS₅I 단일 조성**이라 할로겐 분해 문제와 무관하다.
> - 전수 데이터는 `db/properties/lee2024_si_84_structures.csv`(85행), 재현 코드는
>   `tools/litdb/lee2024_si_tables_transcribe.py`.

### 🔬 T1b — **PBE 가 황화물 골격을 무르게 보는가** (2026-08-26 제안 · Y 앙상블 뒤 착수)

**질문.** b2o3 의 UMA-MD 골격 creep 이 "UMA 라서" 인가, **"PBE 계열이라서"** 인가.

**왜 지금 나왔나.** 사용자가 "MTP 로 돌렸으면 어땠을까"(이상욱 랩 사용 도구)를 물었고,
답을 찾다 `kim2024_mtp_argyrodite_disorder_gb` 가 **정확히 이 실험을 이미 했다**는 것을 확인했다:

| 학습 functional (같은 MTP 아키텍처) | 결과 |
|---|---|
| **optB88-vdW** | ✅ site-disorder 의존성 재현 · σ80 % 2.3 mS/cm (실험 2.3–2.5) |
| **PBE** | ⛔ 실패 |
| **PBE-D3(BJ)** | ⛔ 실패 |

⇒ **포텐셜 형태가 아니라 참조 이론이 갈랐다.** 우리 UMA 는 OMat24 = **PBE 계열**이다.
즉 "MTP 로 바꿨다면" 의 답은 *"PBE 데이터로 훈련했다면 같은 문제를 봤을 것"* 일 수 있다.

**물리적 가설.** 황화물 골격은 **분산력이 S···S 접촉을 잡는** 몫이 크다. PBE 는 그것을
과소평가 → 음이온 부격자가 무름 → 우리가 본 골격 creep. (D3(BJ) 도 실패한 것은
"분산을 아무거나 붙이면 되는 게 아니다" 를 뜻한다 — 아직 미해석.)

**⭐ 싼 검사 (MLIP 훈련 불필요).** 우리 b2o3 0 K DFT 는 **PBE(vdW 없음)** 였다
(`b2o3_eos_dft_result.json` "QE PBE EOS" · elastic 은 QE PAW PBE). 같은 셀을
**vdW 보정 DFT**(optB88-vdW 또는 PBE-D3)로 다시 이완하면 가설이 참일 때:

- S···S 접촉 거리가 **짧아진다**
- B₀ 가 **올라간다** (현재 PBE 값 24.48 GPa)

QE 이완 몇 개면 된다. 나오면 "PBE 계열이 황화물 골격을 무르게 본다" 가 **우리 계에서 직접**
확인되고, 그것이 UMA 아티팩트 판정의 **물리적 근거**가 된다. 지금은 근거가
"같은 UMA 로 modelc 는 7/7 rigid 인데 b2o3 만 움직인다" 는 **대조 논거 하나뿐**이다.

**⛔ 이 검사가 못 하는 것**
- 0 K 이완이 유한온도 creep 을 직접 재는 게 아니다. 부격자 강성의 **대리지표**다.
- vdW 로 B₀ 가 올라가도 "그래서 MD 가 옳아진다" 를 뜻하지 않는다 — 그건 vdW 학습
  MLIP 로 MD 를 다시 돌려야 답한다.
- functional 을 바꾸면 **정본 비교쌍이 깨진다**. 이 검사는 **진단 전용**이고,
  기존 PBE 값들을 대체하지 않는다.

**⚠ MTP 를 실제로 도입한다면의 함정** (같은 조사에서 나옴)
- **전이 안 된다.** 우리 핵심 증거가 "같은 포텐셜·같은 T 에서 modelc rigid vs b2o3 mobile"
  인데, MTP 를 조성마다 따로 훈련하면 그 대조가 깨진다 → **한 MTP 가 두 조성을 같이 덮게**
  훈련해야 한다.
- R_cut 5–6 Å 단거리 · 장거리 정전기 없음.
- 비용(Kim 2024): lev 8 = 1일 / lev 12 = 3.5일 / lev 16 = 9일 + DFT 데이터 생성 별도.
  도달 정확도 E 2.88 meV/atom · F 0.073 eV/Å (Cl 조성).

**연결**: T1(외삽 대리지표)과 같은 뿌리다. T1 은 "우리 포텐셜이 범위 밖인가" 를 재고,
T1b 는 "범위 안이어도 참조 이론이 틀렸나" 를 잰다. 둘 다 있어야 b2o3 판정이 닫힌다.

**🎙 2026-08-26 구술 판독으로 붙은 정황** (`litdb/talks/lee2026_skku_mlip_materials_design.md` §99-3)
사용자가 그 자리에서 **직접 질문**했고(A1), 답은 **"MTP = 동력학 / universal potential = static"** 이었다.
덱 슬 8 이 그 배경을 인쇄해 놓았다 — `DFT PES ──softening──▶ uMLIP PES`,
범례 *노란 점 = 평형 근처 훈련점 / 빨간 점 = 보강이 필요한 고에너지 상태*.

| | |
|---|---|
| 우리 b2o3 β≥0.60 @700 K | **universal potential 로 얻은 동역학 결과** = A1 이 권하지 않는 조합 |
| ⛔ **그런데 판정은 안 바뀐다** | A1 은 **STT 전용**(citable=no)이고, 이유가 **속도인지 PES 품질인지도 미확정**(Q-T2). 우리 근거는 여전히 modelc 12/12 · lpsocl 12/12 · b2o3 만 붕괴 라는 **우리 데이터**다 |
| ⇒ | **정황이 늘었을 뿐 증거는 그대로** → **T1b 를 실제로 돌려야 한다**(우선순위 ↑) |

⭐ **T1b 에 대조군이 하나 더 생겼다**: 슬 22 의 **fine-tuned SevenNet**(MAE_F **0.57 eV/Å**)과
슬 14 의 **MTP**(**0.073 eV/Å**). 계·훈련셋이 달라 우열 비교는 금지지만,
**"GNN 계열이 힘을 얼마나 거칠게 보는가"** 의 자릿수 감각을 준다.
→ 우리 T1 대리지표(스냅샷 UMA vs DFT 단일점)의 **합격선을 정할 때 참고 눈금**이 된다:
`MAE_F ≲ 0.1 eV/Å` 면 MTP 급, `≳ 0.5` 면 반응계 fine-tune 급.

**📄 2026-08-26 — SevenNet 원전을 받아 읽었다** (`litdb/papers/park2024_sevennet_parallel_gnn_md.md`;
Park, Kim, Hwang, Han, *JCTC* **20**, 4857–4868, 2024. 본문 12 pp + SI 5 pp 전수 + 그림 8/8 판독)

> ### 🔴 **판정: 이 논문으로 T1b 는 닫히지 않는다.**
> SevenNet 은 **NequIP 기반 등변 GNN = 우리 UMA(eSEN)와 같은 계열**이 맞다. 그러나 그 논문은
> **PES softening 을 재는 실험을 하나도 하지 않았다**: `soften` **0회** · **NVE/에너지 보존 0** ·
> **장시간 드리프트 0** · **고온 스냅샷의 MLIP↔DFT 재평가 0** · **포논·탄성 0** · **D/Ea/MSD 0** ·
> **fine-tune 전후 비교 0**. 정확도는 오직 **MP 결정 test set = 평형 근처**에서만 잰다.
> ⇒ *"softening 은 GNN 공통 성질이다/아니다"* 를 **이 문헌으로 말할 수 없다.**
> ⚠ Shapeev γ 판독에서 *"UMA 에는 γ 정의가 없다"* 로 근거를 넘어간 전례를 반복하지 않는다.

**그래도 얻은 것 — 정황 2개(둘 다 덱과 반대 방향) + 경고 1개**

| | 내용 |
|---|---|
| **정황 ①** | SevenNet-0 은 **결정 구조만** 학습했는데도(저자 명시 *"liquid or amorphous are not present in the training set"*) **5000 K 초가열 → 3000 K 평형 → −33 K/ps 급랭**으로 112,000원자 비정질 Si₃N₄ 를 만들었고 **Si 4배위·N 3배위·g(r)·g(θ)** 가 DFT 참조와 부합했다. 우리 UMA 의 **OMat24 는 AIMD·Rattled 부분집합을 포함**한다 ⇒ **비평형 방향으로 우리 훈련셋이 더 넓다.** 덱 슬 8 의 *"평형 근처 편중 → 고에너지 연화"* 기구가 결정적이라면 **더 좁게 학습한 SevenNet-0 이 먼저 무너졌어야 한다** |
| **정황 ②** | **평형 근처 힘 정확도는 GNN 과 MTP 가 동급**이다 — SevenNet-0 base **F MAE 0.070 eV/Å** vs 덱 슬 14 MTP 벌크 LPSCl **0.073 eV/Å**. ⇒ 덱 슬 22 의 **0.57 eV/Å 은 fine-tuned + H₂O 반응계**라 **아키텍처가 아니라 계 탓**일 가능성이 크다. **"GNN 계열이라서 힘을 거칠게 본다" 는 읽기는 지지되지 않는다** |
| **⚠ 경고** | **비정질 생성에서 "골격 연화" 는 원리적으로 안 보인다** — 목표 상태가 이미 무질서이기 때문. 우리 b2o3 판정 지표는 **결정 골격이 안 움직여야 하는데 움직인다**(log-log MSD β ≥ 0.60 @700 K)이고, 이건 그 논문의 실험 설계로 **검출 불가능**하다. 계도 다르다(공유결합 네트워크 SiO₂/Si₃N₄ ↔ 이온성 황화물 + 초이온 Li) |

⇒ **원래 계획은 그대로다**: b2o3 셀을 **vdW 보정 DFT**(optB88-vdW / PBE-D3)로 재이완해
S···S 접촉거리·B₀(현 PBE 24.48 GPa)를 비교한다.

⭐ **다만 값싼 최소판이 하나 생겼다 (T1 의 실행 가능한 축소판)**
b2o3 **700 K 궤적 스냅샷 몇 개**를 **UMA 단일점 vs 우리 DFT** 로 재평가해 **힘 MAE** 를 낸다.
합격선 눈금은 위 정황 ② 표가 준다 — **≲0.1 eV/Å 이면 MTP 급 / ≳0.5 면 반응계 fine-tune 급**.
⇒ b2o3 가 modelc·lpsocl 대비 **힘 오차가 유독 크면** "UMA 가 이 조성에서 범위 밖"이 직접 확인되고,
**같으면** 원인이 PES 정확도가 아니라 다른 데(참조 이론 = T1b 본류)에 있다는 뜻이 된다.

🔴 **그 논문을 읽다 새로 생긴 미확인 2건 (우리 쪽 공백)**
- **우리 UMA 의 메시지패싱 층 수 T 를 모른다.** SevenNet-0 은 `T=5 × r_c 5 Å = 유효 수용영역 25 Å`
  이라고 명시하는데, 우리 digest 에는 **6 Å cutoff 만** 있고 층 수가 없다 ⇒ **슬랩·계면 두께 설계의
  하한을 계산할 수 없다.** (확인 비용 0 — 모델 config 한 줄)
- **UMA 에 LAMMPS 다중 GPU 경로가 있는가.** 우리는 **ASE 단일 GPU** 다. T3 계획의 전제가 걸린다.

🔧 **부수 소득 — T3 비용이 처음으로 숫자가 됐다** (우리 산술, 논문 실측에서 유도)
`112,000원자 · 60 ps · 12.7 h · 8×A100` ⇒ **1.58×10⁶ atom·ps/day per A100**
(교차검증 `14,000원자 · 12.5 h · 1 GPU` = 1.61×10⁶, 저자의 효율 0.98 과 일치 ✓)
⇒ **T3-small(7,000원자 × 20 ns) ≈ 89 A100-day** · **T3-large(50 ns) ≈ 500 A100-day**.
⇒ ⛔ **gabia(A6000 1장)·kgy(RTX3090)로는 불가** — KISTI 다중 GPU 필요.
⇒ 단 7,000원자를 8장에 쪼개면 **875원자/GPU = 저이용 구간**(그 논문 `Fig. S1`·`Fig. S2`: 448원자/GPU 에서
효율 0.79, 14,000원자/GPU 에서 0.98) ⇒ **원자/GPU 를 최대화하는 편이 이득**.
⇒ **이상욱 랩이 계면 20/50 ns 를 GNN 이 아니라 MTP 로 돌린 이유의 "속도 쪽" 답**이 확보됐다
(`Q-T2` 는 **절반만** 닫힌다 — PES 품질 쪽은 이 논문이 답하지 않는다).

### ⚠ σ 절대값 규율 — 근거 재정의 (2026-07-28)

지금까지 "MLIP σ 절대값 인용 금지"의 근거는 `kim2024`(훈련 functional에 따라 σ₈₀%가 **8배** 갈림)
하나였다. `lee2024` ESI Table S1이 **반대 방향의 데이터**를 준다:

| 조성 | AIMD | MTP_optB88 | 실험 |
|---|---:|---:|---:|
| Li₆PS₅I | 0.84 | **0.001** | **0.001** |
| Li₆PS₅Cl | 4.6 | **2.46** | **2.3–2.5** |
| Li₃YCl₆ | 14 | **0.56** | **0.51** |

**optB88-MTP는 8개 계에서 실험과 잘 맞고, 크게 틀리는 쪽은 AIMD다**(Li₆PS₅I에서 840배).

→ 정확한 명제: **"MLIP σ 절대값은 (a) 훈련 functional이 그 계에 맞고 (b) 같은 물질군에서
실험 검증을 거친 경우에만 신뢰할 수 있다."**
**우리 UMA는 둘 다 미충족**(OMat24 = PBE 계열이라 optB88 아님 · 우리 계 실험 대조 없음)
→ **인용 금지 규율 유지. 단 이유가 "MLIP는 원래 못 믿는다"가 아니라 "우리 설정이 검증되지
않았다"로 바뀐다.** 규율이 약해지는 게 아니라 정확해지는 것이고, **T1의 필요성이 커진다**.

### 이상욱 랩 논문 확보 위시리스트 (사용자가 탐색·제공 예정)
| 순위 | 논문 | 왜 |
|---|---|---|
| ~~1~~ ✅ | **Nano Convergence 2026, 13, 27** — 코팅 스크리닝 (**17,230 Li·O 산화물** → Li₃Sc₂(PO₄)₃) | **확보·정독 완료** (`litdb/papers/kim2026_hts_li3sc2po43_coating_midni_ncm.md`). ⚠ 종전 표기 '17,233 Li-P-S-O'는 덱 저해상도 전사 오류 — 2026-08-03 철회 |
| 2 | **Adv. Funct. Mater.** (revision) — argyrodite 가수분해 SevenNet | T2 방법 원본. **3부작 중 유일한 공백** — Q4(H₂S 정량)+T2 가 한 번에 닫힌다 |
| **2b** 🆕 | **자료집 목차 페이지** (이상욱 섹션 앞뒤 1–2 pp) | Q-T1(다음 발표자 이름 불일치). 비용 0 |
| ~~**8**~~ 🔶 **절반 완료 2026-08-26** | ~~**Shapeev 2016** MTP (Multiscale Model. Simul. 14, 1153)~~ ✅ **확보·정독** (`litdb/papers/shapeev2016_moment_tensor_potentials.md`) + **Novikov 2021** MLIP package (MLST 2, 025002) ⛔ 미확보 | **Shapeev 2016 에서 얻은 것 = 기저·선형성·설계행렬**(T1 논증의 앞쪽 절반). **얻지 못한 것 = γ 정의 그 자체** — 🔴 **그 논문에 γ 가 없다**(전수검색 0회). ⇒ 다음 표적은 **8b: Podryabinkin & Shapeev 2017** (Comput. Mater. Sci. **140**, 171–180, arXiv 1611.09346) + Novikov 2021 |
| **9** 🆕 | **Merchant 2023 GNoME** (Nature 624, 80) | 강의 서사의 출발점(`[STT 08:02]` 2.2 M / 38만). 자체 digest 없이 참조로만 존재 |
| ~~**10**~~ ✅ | **Park 2024 SevenNet** (JCTC 20, 4857) | **확보·정독 완료 2026-08-26** (`litdb/papers/park2024_sevennet_parallel_gnn_md.md`, 본문 12 pp + SI 5 pp + 그림 8/8). **판정: T1b 는 안 닫힌다**(그 논문도 softening 미측정) · **정황 2개는 반대 방향** · **부수 소득 = T3 비용 1.58×10⁶ atom·ps/day per A100** |
| ~~**11**~~ ✅ | **Luo 2022** ACS Energy Lett. 7, 3064–3071 | **확보·정독 완료 2026-08-26** (`litdb/papers/luo2022_cryotem_li_dendrite_sulfide_interphase.md`, 본문 8 pp + SI 9 pp + 그림 10장 크로핑·5장 판독). **판정: T3 두께 벤치마크는 오차막대가 없다**(시야 1개·화살표 1개) · **60 °C 두께는 원논문에도 숫자 없음** · **부수 소득 = Li₂S 결정화 벤치마크가 오히려 단단해졌다**(실험·MTP·우리 열역학 3중 수렴) + Raman anchor 2점(Li₂S 372 / PS₄³⁻ 425 cm⁻¹) |
| ~~3~~ ✅ | ~~~~**Chem. Eng. J.** (under review)~~ → **J. Power Sources (revision)**~~ → 실물은 **SSRN preprint 6020397 (저널명 없음)** — Li\|argyrodite 계면 MTP | **확보·정독 완료** (`litdb/papers/kim2026_li_argyrodite_sei_reactive_md.md`; **본문 실물 독립 검증 2026-08-04**, inbox #3·폴더 `이상욱`). ⚠ "Chem. Eng. J. under review ⛔→ **J. Power Sources (revision)**"는 **덱 표기일 뿐 논문에 근거 없음** — 인용 시 "[Kim, SSRN preprint 6020397, 미심사]" 병기. **⛔ SI 미확보 확정** (프리프린트의 SI 링크가 공란 → 대안은 figshare 원자료 `10.6084/m9.figshare.30272386.v1`) |
| ~~4~~ ✅ | **JACS 2025, 147, 47381 — 준안정 3기술자** | **확보·정독 완료 + 본문 실물 독립 검증 2026-08-04** (`litdb/papers/kim2025_csp_metastable_edge_sharing_sse.md` §19). ⚠ **SI 24 pp 실물은 아직 미확보** — Table S1·S2, Fig S1–S12, eq 1–11 은 2026-07-28 판독 승계 |
| 5 | **Adv. Energy Mater.** (revision) — Dynamic properties 후속 | **Q5: config-variance 오차막대 추가됐나** — 우리 신규성 주장의 유효범위가 걸림 |
| 6 | Rare Metals 2025, 44, 2366 | CSP 보조 |
| 7 | arXiv:2601.04746 — BEARS 스킬 3계층 | T7 실측치 |

### 🆕 선행연구 대비 위치 규정 — 확보 예정 (2026-08-16 신설 · 사용자 제공 예정)
> 계기: 세미나 6장(`Where prior screening stops`)을 쓰다가 **"LPSCl 도펀트 계산 스크리닝
> 선례 없음" 이 사실이 아님**을 확인했다. "아무도 안 했다" 는 주장은 쓰지 않는다.
> 우리 주장은 **무엇을 바꾸는가**로만 방어한다 — 외부 이성분 화합물을 통째로 넣는다는 점,
> 그리고 기계 물성 축이 있다는 점.

| 순위 | 논문 | 왜 필요한가 | 상태 |
|---|---|---|---|
| **A1** | **Miara, Richards, Wang, Ceder — Chem. Mater. 2015, 27, 4040**<br>LLZO 가넷 **도펀트 45종 × Li/La/Zr 세 자리 결함에너지** | **우리 포지셔닝의 가장 직접적인 비교 대상.** 자리별 계산 도펀트 스크리닝의 직계 선례이고, Anderson 2024 가 이 예측을 받아 59종을 실제 합성했다. 지금은 Anderson digest 안의 **인용값(Fig 3d)** 으로만 있어 방법 세부(code·functional·셀·U)를 모른다 | ~~🔜 **사용자가 논문 제공 예정** — 받으면 litdb-curator 로 digest~~ ✅ **2026-10-13 digest** `litdb/papers/miara2015_llzo_cation_dopants_cathode_interphases.md` (본문 8 pp · SI 없음) — ⚠ 이 행의 *"도펀트 45종"* 은 **원문에 없다** (원문 = **128 이온종 × 3 자리**, `Table 1` · 45 는 Anderson 의 수) · 할 일 4 답 = 음이온 자리 치환 **0 건** · 할 일 3 (세미나 행) ✅ 10-13 사용자 반영 (*Miara 2015 · one cation, 3 sites (Li, La, Zr) · 128* · 'via Anderson' 과 Anderson 참고문헌 뺌) · 방법 세부는 digest §0S-3 (U 는 원문에도 없음) |
| A2 | Lee 2024, *J. Mater. Chem. A* **12**, 7272 — argyrodite 84 구조 MTP-MD 전수 | 황화물·MLIP·체급 유사. 이미 digest 있음(`lee2024_multicomponent_argyrodite_mixed_oxidation_mtp`) — **비교표에 이미 반영됨**. 추가 확보 불필요 | ✅ 보유 |
| A3 | Jun 2022, *J. Mater. Chem. A* **10**, 7888 — argyrodite 계산 스크리닝 기술자(ion-cage 균일도, 한양대 ERICA) | 같은 계열의 argyrodite 계산 스크리닝. digest 보유(`jun2022_argyrodite_ion_cage_size_descriptor`) | ✅ 보유 |

**A1 받으면 할 일**
1. digest 생성 → `litdb/papers/miara2015_llzo_dopant_site_defect_energy.md` — ✅ 2026-10-13 실제 slug 는 계면 절까지 담아 `miara2015_llzo_cation_dopants_cathode_interphases`
2. `litdb/comparison_vs_ours.md` 에 계보 note 추가 — 축은 **"무엇을 바꾸는가"** 하나로 고정
3. 세미나 덱 6장 표의 `Miara 2015 (via Anderson)` 행을 **직접 인용**으로 승격
   (`tools/seminar/rebuild_cascade_deck.py` SPEC 임시키 29 → 6번 슬라이드)
4. 확인할 것: 45종의 **음이온 자리 도핑이 있는지** — 없다면 "우리는 화합물 통째로" 주장이 더 강해지고,
   있다면 그 부분은 주장에서 빼야 한다

### 🔁 판정 정정 이력 (우리가 냈다가 뒤집은 판정)

웹앱 **`/benchmarks` → 판정 정정 이력**에 ①주장 →②무엇이 틀렸나 →③어떻게 알았나 →④지금 무엇을 아나
형식으로 전문 수록. 여기엔 색인만 둔다.

| ID | 무엇을 뒤집었나 | 근거 |
|---|---|---|
| **V1** | M6 계면 게이트 'vacuous' 판정 철회 — 가장 쉬운 상대(양극)만 계산한 결과였다 | Kim 2026 Table S1 + 우리 T9 전수 |
| **V2** | T10(E_hull) 예측 빗나감 — 원인은 기준이 아니라 큐레이션된 풀 | 우리 T10 전수 (음성 결과) |
| **V3** | σ 규율 근거 재정의 — kim2024만으론 절반. AIMD가 840× 틀리는 쪽이다 | lee2024 ESI Table S1 |
| **V4** | T1을 'γ 확보' → 'UMA용 대리지표 설계'로 재정의 — γ는 MTP 전용이라 정의 자체가 없다 | kim2026 SEI 실물 |

> 📌 **덱 정정 원장(외부 6건)과 나란히 둔다.** 한쪽만 있으면 정직성이 아니라 남 탓이 된다.

### 🧪 T1 진행 — 모델 위원회 (UMA + MACE-MP-0 + SevenNet-0)

- 도구 `tools/ionic/mlip_committee.py` (sample → predict×3 → analyze). **새 MD 불필요**, 기존 궤적 후처리.
- 문턱은 임의 상수를 만들지 않고 **표본 분포에서 유도**: 선별 = 중앙값×2 · 중단 = p95.
  (kim2026의 γ_select/γ_break **논리 구조만** 차용)
- 기준선 대상: `/data/work/b2o3md/modelc_full/d0.00_cfg0/T600/traj.xyz` (2000 프레임 × 62원자).
- **CPU 실행** — comp2 disorder MD가 GPU를 쓰고 있어 충돌 회피. 단일점만 하므로 CPU로 충분.
- ⛔ **이 지표는 절대 정확도를 말하지 않는다.** 세 모델이 전부 PBE 계열이라 V3의 functional 각인
  문제를 풀지 못한다 — **일치해도 절대 σ 인용 금지는 그대로**. 재는 것은 "이 배열이 훈련 분포에서
  이상한가"뿐이고, 그 목적에는 같은 functional 계열인 것이 오히려 무해하다.
- **✅ 기준선 교정 완료 (2026-07-28)** — modelc 600 K, 62원자, 200/2000 프레임, 3엔진 CPU.
  프레임 단위 중앙 **0.3175** · p95 **0.3669** eV/Å → `db/properties/mlip_committee_baseline.json`
- ⚠ **위원회 독립성이 보이는 것보다 낮다**: 쌍별 mace|sevennet **0.202** < sevennet|uma 0.215 <
  mace|uma **0.317**. **가장 잘 맞는 쌍이 훈련셋을 공유한다(MPtrj)** — UMA만 OMat24.
  불일치를 지배하는 것은 아키텍처가 아니라 **훈련 데이터**이고, 실질 **3명이 아니라 2진영**이다.
- **원소별(정규화 후)**: P 0.333 > S 0.277 > Li 0.235 > Cl 0.182.
  원시 절대값으로는 P/Cl = 5.9배였는데 정규화하면 **1.8배**로 압축된다 — 원시 순위의 대부분이
  **힘 크기**였다. 단 **순서는 살아남는다**: 모델들이 **PS₄ 골격에서 가장 덜 합의**한다.
- 🔑 **T3에 직결**: T3의 1순위 관측량이 **잔존 PS₄ 층수**인데 위원회가 가장 덜 합의하는 게 바로 그
  PS₄다. → T3 착수 게이트를 **벌크가 아니라 Li 계면 구조에서** 다시 잡아야 하고, QE 단일점 대조를
  병행해야 한다(대리지표는 DFT를 대체하지 않는다).
- 다음: ① 정적 구조(comp1 V0) 기준선 — 평형에서의 하한 ② **Li 계면 슬랩 탐지 모드** (T3 게이트)
  ③ 훈련셋이 다른 4번째 엔진 검토 ④ QE 단일점 대조 ~20 스냅샷

### ⏳ 발표 구술 txt 대기
두 발표 모두 구술 내용 txt를 받기로 함. 받으면 각 digest `§99` 를 채우고
미해결 질문(lee Q1–Q6 / **moon Q1b·Q2·Q3·Q4·Q5·Q6·Q7·Q8** — Q1은 2026-08-03 재판독으로 종결,
Q7·Q8은 재판독으로 신설)을 닫는다. **이 항목은 닫지 말 것.**

### 🆕 BEARS arXiv 확보 대기 (2026-08-03 덱 재판독 발)
`talks/moon2026_cau_...` digest Q3·Q7·Q8이 전부 BEARS/스킬 논문으로만 닫힌다:
**arXiv:2601.04748**(3계층 스킬 로딩 토큰 절감 실측치) + BEARS 본문(Validator의 **"8종 구조 검증 지표"**
목록, "40+ skills"와 에이전트별 [3]/[5]/[6]/[8] 표기의 관계). ⚠ **우리 DEM 산출 구조에도 고정 검증
세트가 없다** — 그들 8종 목록이 나오면 우리 세트 설계의 출발점으로 쓴다.

### 🆕 6월 계보 rescue 브랜치 감사 (2026-08-11, 낮은 우선순위)
컨테이너 교체 중 작업트리가 6월 계보(a90fd1c)로 갈렸다가 복구됨. 고유 커밋 7개를
`rescue/lineage-2026-06-nd-pair01` 브랜치에 보존해 푸시했고, 표본 대조(6.29 μB ·
k441/k661)로는 오늘 계보에 내용이 이미 있음 — 다만 **7커밋 전수 대조는 안 했다**.
한가할 때 rescue 브랜치 diff 를 전수 감사하고 이 항목을 닫는다. 다 있으면 브랜치 삭제.

## ✅ 닫힌 항목

> 본문에서 **원문 그대로 옮겨 온** 것들이다 (이동 2026-09-09). 판정·근거·⚠ 단서는 하나도 지우지 않았다.
> 본문 자리에는 같은 번호의 한 줄 stub 이 남아 있어 `#3`·`#7`·`§O`·`⏭-1` 같은 바깥 인용이 계속 걸린다.
> 여기 들어온 뒤에는 **재개 조건이 따로 적힌 것만** 다시 연다.

| 항목 | 닫은 날 | 한 줄 |
|---|---|---|
| ⏭-1 T13 창·길이 | 2026-08-29 | 길이는 문제가 아니었다 · 셀이 D 를 1.79배 움직인다 |
| 3 VGCF 2×2 barrier | 2026-07-30 | 209 meV 는 VGCF 쪽 98.9 % · 기전 = confinement |
| 6 LPSOCl COHP 회수 | 2026-07-29 | 회수 성공 · 곡선 면적 ≠ ICOHP (인용 제약) |
| 7 litdb 인덱스 정합 | 2026-08-06 | 손 맞춤 → 생성으로 전환 (`build_index.py --check`) |
| 10 계 표시명 통일 | 2026-08-06 | `DISP` / `DISP_LONG` 로 house_style 에 등록 |
| O Nd 갭 3종 | 2026-08-12 | frozen-4f 자체 측정 · MP 우회 폐기 |
| R litdb 미편입 5편 + MLIP 비교 | 2026-08-19 | UMA 힘 MAE 30.0 meV/Å 앵커 |
| M6 cascade 양극 반응성 게이트 | 2026-08-20 | 게이트가 vacuous — unique_kill 0 |

### ⏭-1. T13 확인 — ✅ **판정 완료 (2026-08-29)**

> ⛔ **β=0.8 하드게이트는 2026-08-26/27 폐기됐다** (`kb/concepts/beta-gate.md` §7-5·§7-8b, 회신 F). 아래 '게이트 통과/실패' 문구는 **경보값**으로만 읽는다. 판정축은 자유절편 (c, m) · 홉 수 · 다중 창이고, 도구는 2026-08-30 에 교체됐다(§7-8e). ⚠ **양방향이다** — 문턱을 내리면 '다 통과' 가 아니라 **통과했던 것도 무효**다(§7-6). (2026-08-31 전수 조사에서 붙임)
`db/properties/t13_msd_length_verdict_2026_08_29.json`
- **길이는 문제가 아니었다.** 2–50 ps 창은 200 ps 궤적 안에 들어가므로 805 ps 로 늘려도
  같은 값 — **생산길이 200 ps 는 이 창 규약에서 타당**.
- 대신 **창이 이르다**: D_inc 0.126(2–50) → 0.110(80–400), **−13.5 % 단조**.
  절대 D 인용 시 과대 방향 병기.
- 케이지/느린전이 판별은 **미판정** (잔차 0.049 vs 문턱 0.05 경계 + c↑·β↑ 가 두
  시나리오 어느 쪽과도 불일치). 다만 두 경우 다 D 는 인용 가능.
- 🔴 부수 발견: **셀 크기로 D 가 1.79배** (62원자 6.632e-06 vs 558원자 1.190e-05,
  같은 T600·805 ps). 창 편향보다 훨씬 크다 — ⏭-2 는 전 설계 **같은 셀 크기** 필수.
- ✅ **상쇄 가정 기각 (small800 --scan 완료)**: 창 편향이 계마다 다르다 —
  558원자 **−12.7 %** vs 62원자 **−20.5 %** (7.8 %p 차). 비 D_small/D_long 이
  0.619(2–50) → 0.564(80–400) 로 **9 % 이동** = D_rel 게이트 폭(0.90)과 같은 자릿수.
  ⇒ "비율이라 편향이 상쇄된다" 는 **실측으로 기각**. 처방은 기준 변경이 아니라
  **두 창 병기 민감도 보고**(같은 궤적 후처리 = 추가 GPU 0).
- ✅ **길이 무관을 실측으로 확인** (논증 아님): 62원자·창 2–50 에서 **200 ps 4시드 평균
  6.2705e-06 ± 2.10e-06** vs **805 ps 6.632e-06** = +5.8 %, 시드 산포 안. 길이 4배가
  창 2–50 의 D 를 안 움직인다.
- 🔑 **따름정리 — #1 의 '셀 또는 시간' 이 '셀' 로 좁혀졌다**: 805 ps 로도 62원자 600 K 는
  β 0.75 로 게이트 실패(200 ps 4시드 앙상블도 0.61 탈락). 558원자는 같은 온도 0.82~0.93 통과.
  ⇒ **저이동도 600 K 게이트의 처방은 시간 연장이 아니라 셀 확대다.**

  ✅ **2026-08-31 — 셀 확대를 실제로 쟀다.** LPSOCl 3×3×1(558원자) 두 점 Ea **0.1697 eV**
  vs 62원자 **0.2855 eV** = **−116 meV**. 회신 AK 판정: 3×3×1 은 **새 보고량(셀 조건부)**
  이고 기존 0.287 eV 는 **62원자 조건부 값**이다. 계간 Ea 비교는 `citable:no` 로 잠겼다.
  ⇒ 이 항목의 잔여 이슈는 "600 K 하나" 가 아니다 — **셀이 Ea 를 116 meV 움직인다**
  (예비값, T800 완주 대기). 근거 `db/properties/lpsocl_box331_two_point_2026_08_31.json` ·
  `..._estimand_2026_08_30.json` · `kb/reviews/codex_AK_reply_lpsocl_box331_md_2026_08_30.md` · `e830df80`
- ⛔ **철회 (같은 날)**: "496원자 1.234e-05 vs 558원자 1.190e-05 = 3.7 % ⇒ 2×2×2 수렴" 은
  **길이·창이 다른 값을 뺀 것**이었다 (496 쪽은 `lpsocl_shape_compare_70ps_2026_08_27.json`
  의 70/150 ps · 창 2–30 값과 소수 셋째 자리까지 일치, 805 ps·창 2–50 이 아니다).
  **정합 비교 기존 기록은 2×2×2 vs 3×3×1 Tr/3 = 14.4 %** 이고 70·150 ps 두 시점 모두
  같아 '셀에 붙은 차이' 로 이미 승격돼 있다 (면내 성분은 18.7 %). ⇒ **2×2×2 미수렴.**
  62원자 배제만 유효 (등가축 불일치 + Tr/3 34–42 % 저하 + β 실패, 삼중 근거).

### 3. ~~VGCF 2×2 barrier 행렬 + 기전 판정~~ → ✅ **완료 (2026-07-30)**
- **2×2 행렬**: 1L|1L 0.3567 · 2L|1L(VGCF 2층) 0.1495 · 1L|2L(h-BN 2층) 0.3802 · 2L|2L 0.1473 eV.
  → 209 meV 는 거의 전부 VGCF 쪽 (**−207.2 meV = 98.9%**), h-BN 만 두껍게 하면 **+23.5 meV 악화**.
- **기전 = CONFINEMENT.** 표면 대조군 `Li_on_graphene_2L` = **0.2848 eV** 가 나왔다.
  같은 그래핀 1L→2L 변화가 자유 표면에서는 **+11.9 meV**(NEB 허용오차 ~20 meV 안 → **0**),
  갤러리 안에서는 **−207.2 meV**. 17배 차이 + 부호 반대.
  ⚠ +11.9 meV 를 '약간 악화'로 인용하면 안 된다 — 0 과 구별 안 되는 값이다.
- **논문 문장 확정**: "이중층 탄소 기판이 유리하다"(일반화) ❌ →
  "**갇힌 Li 에 대해** 벽 두께가 유리하다"(VGCF 다발 구조 특화) ✅
- 등록: `db/properties/vgcf_hbn_neb.json` `mechanism_verdict_2026_07_30` ·
  `vgcf_mechanism_origin.csv` · 그림 `docs/figures/vgcf_hbn/vgcf_mechanism.png` ·
  정리 `kb/results/vgcf_hbn_gallery_mechanism_2026_07_30.md`
- **남은 것(별도 항목 아님, 인용 규율)**: 3L 포화 미확인 → 0.147 eV 는 '수렴값'이 아니라
  **2L 값**으로만 인용. h-BN 굴곡은 #5 로 계속.

### 6. ~~LPSOCl COHP 곡선 원자료 회수~~ → ✅ **완료 (2026-07-29)**
- 회수 성공(md5 대조 일치). N 이 `lpsocl_icohp.json` 과 정확히 일치:
  P-S 19 · P-O 1 · Li-S 106 · Li-Cl 42 · Li-O 5 · S-S 54.
  산출: `db/properties/lpsocl_cohp_curves_origin.csv` ·
  `docs/figures/icohp/lpsocl_COHP_curves.png` · webapp Bonding 탭 실시간 렌더.
- **읽을 때 남는 제약(⚠ 인용 전 필독)**: COHPCAR 격자가 −15.03 eV 에서 시작해서
  **곡선 면적 ≠ ICOHP** 다. 창 안 비율 — P-O **30%** · Li-Cl 45% · Li-O 47% ·
  P-S 81% · Li-S 89%. 곡선은 "어느 에너지에서 결합/반결합인가"만 말하고,
  세기는 ICOHP 표(적분값)에서 인용한다. 그림·사이트 모두 이 커버리지를 표기한다.
  더 넓은 창이 필요하면 **LOBSTER 재실행**(COHPstartEnergy 확대)이 필요하다.
- 물리 판독: 모든 패널에서 반결합 상태가 E_F 위(비점유) — host 결합이 깨끗하다.
  P-O σ* 는 +3.5 eV. Li-Cl 은 −4.3 eV 한 봉우리에 몰려 있고 Li-S 는 −2~−9 eV 에
  넓게 퍼진다(같은 세기대, 다른 성격).

### 6b. ⏳ 예전 항목 원문 (참고용 — 회수 절차)
- `COHPCAR.lobster` 가 gabia
  `/data/work/runs/lpsocl_dft/lobster_ext/` 에만 있고 수십 MB라 repo 로 못 옮긴다.
- **회수 경로**: gabia 에서 `tools/figures/extract_cohp_curves.py` 로 패널 곡선만
  압축 CSV(~20 KB)로 뽑아 gzip+base64 전송 → `db/properties/lpsocl_cohp_curves_origin.csv`.
  그러면 webapp Bonding 탭이 자동으로 그리고,
  `tools/figures/fig_lpsocl_cohp_curves.py` 가 논문용 PNG 를 낸다.
- **⚠ 정규화 규약 주의**: 신규 추출기는 **결합당 평균**(∫|E_F = −ICOHP/bond, 자기일관),
  구형 `docs/figures/icohp/*_COHP_curves.csv`(modelc·nd·b2o3)는 **합(sum)** 이다.
  둘을 같은 그림/표에서 높이 비교하면 안 된다 (사이트는 '구형 CSV' 배지로 구분 표시).
- **회수 후 확인**: 추출기가 찍는 N 이 `lpsocl_icohp.json` 의 N(P-S 19 · Li-S 106 ·
  Li-Cl 42 · Li-O 5 · S-S 54 · P-O 1)과 일치해야 한다. 어긋나면 P–S dmax(기본 2.6 Å)를
  조정해야 하는 신호다.

### 7. ~~litdb 인덱스 정합 — digest 156편 중 67편이 INDEX 어디에도 없다~~ → ✅ **닫음 (2026-08-06)**
**해결**: 손으로 맞추면 또 밀리므로 **생성**으로 바꿨다.
- `tools/litdb/build_index.py` → `litdb/INDEX_DEM.md` (DEM·MPM 축 95편, 주제 7묶음, 그림 수 포함).
- `--check` = 두 인덱스 어디에도 없는 digest 보고. **지금 159편 중 0편.**
- 재감사(2026-08-06): 미등재 64편이 **전부 DEM 트랙**이었다 — 아래 '진짜 누락 SE 4편'은
  그새 등재돼 이미 해소. `INDEX.md` 는 SE 축 그대로 두고 머리말에 DEM 축 위치만 안내.
- 남은 것: `comparison_vs_ours.md` 미언급 98편은 **별개 문제**(우리 값 대비가 없는 digest).
  인덱스 정합이 아니라 내용 작업이라 여기서 닫지 않는다.

<details><summary>원래 감사 내용 (2026-07-29)</summary>

- **사이트·db 는 멀쩡하다.** webapp `list_papers()` 는 디렉터리를 직접 읽어 156편 전부 잡는다
  (파일 수 = 사이트 수 = 156). 문제는 **마크다운 인덱스 두 개만** 뒤처져 있다는 것.
- `litdb/INDEX.md` (갱신 2026-06-23 표기, 파일 mtime 07-28): **67편 미등재**.
  `litdb/INDEX_DEM_snapshot_2026-07-16.md` 도 그 67편을 담지 않는다.
- `litdb/comparison_vs_ours.md`: **98편 미언급** (우리 값 대비가 없는 digest).
- 미등재 67편의 대부분(≈63)은 **DEM·기계·건식전극 클러스터** — SE 캠페인과 축이 달라
  argyrodite 전용 INDEX 에 안 들어간 것이 설계상 자연스럽다. 다만 **SE 축 4편은 진짜 누락**:
  `huang2022_li2sis3_anomalous_conductivity_bvse` ·
  ~~`lee2024_multicomponent_argyrodite_mixed_oxidation_mtp`~~ **✅ 해소 2026-08-04** (INDEX 행 + comparison `[Lee24MO]` 키
  + 축 A 4행 신설; 본문 실물 독립 검증 §11 = 교정 6·신규 16) ·
  ~~`kim2026_hts_li3sc2po43_coating_midni_ncm`~~ **✅ 해소 2026-08-03** ·
  `yun2023_deciphering_degradation_halide_vs_sulfide`
  — 앞 3편은 2026-07-28 캠페인에서 우리가 직접 먹인 것들이다. **남은 진짜 누락 2편: huang2022 · yun2023.**
- **판정**: 급하지 않다(사이트가 정본). 다만 논문 에이전트가 digest 를 쓸 때
  **INDEX 갱신을 같이 하도록 되어 있는데 그게 최근 3건에서 안 됐다** — 에이전트 지침 점검 필요.
  DEM 클러스터는 별도 인덱스로 분리 유지가 맞다(축이 다름).
</details>

### 10. ~~ELF·그림 계 표시명이 4가지로 갈렸다~~ → ✅ **닫음 (2026-08-06)**
`LPSOCl` / `LPSOCl1.6` / `LPSOCl (Li27P5S21OCl8)` / `LPSOCl (O-substituted)` 가 섞여 있었다.
**db/properties 가 이미 `LPSOCl1.6`** (hops_per_ion.csv·bv_path_segments_lpsocl.csv) 이므로
**데이터 쪽에 맞춘다** — CSV 열 이름과 그림 범례가 같은 말을 해야 한다.
- `tools/figures/house_style.py` 에 **DISP / DISP_LONG** 등록: 계 비교 그림은 `DISP`
  (LPSCl1.6 · LPSOCl1.6 · B2O3@LPSCl1.6 · comp1), 조성식이 요점인 단일계 그림(ELF·COHP)은
  `DISP_LONG` (`LPSOCl1.6 (Li₂₇P₅S₂₁OCl₈)`).
- 스크립트 5개 라벨 교체 완료. ⚠ **이미 만들어진 PNG 는 옛 라벨 그대로**다 — ELF 는 cube 가
  gabia 에만 있어 재생성이 서버 작업이므로, 다음에 그 그림을 손댈 때 같이 다시 뽑는다.


### O. ✅ **Nd 갭 — 3종 자체 측정 완료 (2026-08-12 마감)** (2026-08-07 신규)

**✅ 마감 (2026-08-12)** — frozen-4f PP 로 3종을 직접 쟀다. `/data/work/runs/sei_dft_frozen4f/`
6단계 완주, spin-unpolarized.

| 상 | 우리 (PBE, frozen-4f) | MP (그동안 인용하던 값) |
|---|---:|---:|
| Nd₂O₃ | **3.948** | 3.81 (+3.6%) |
| LiNdO₂ | **3.698** | 4.21 |
| Nd₂S₃ | **0.770** | 1.79 |

1단계 합격 기준(Nd₂O₃ 가 절연체 · MP 와 정합)을 통과했으므로 **MP 인용 우회를 폐기하고
우리 값을 쓴다**. Li 계 6종과 같은 프로토콜이라 같은 표에 올릴 수 있다
(`comparison_group = gap-fixedocc-frozen4f-v1`). db 등재 완료
(`db/properties/sei_electronic.json` `*_frozen4f` 항목).

**frozen-4f 확인은 헤더가 아니라 전자수로 했다**: LiNdO₂ Li₄Nd₄O₈ → 4×3+4×11+8×6 = 104
= 실제 `nelec 104.0`; Nd₂S₃ Nd₈S₁₂ → 8×11+12×6 = 160 = 실제 `nelec 160.0`.

**남은 것**: 나머지 4종(NdPO₄ · NdOCl · NdCl₃ · NdS)은 아직 MP 소환값이다.
`tools/figures/plot_nd_sei_gaps.py` 의 하드코딩을 고칠 때 **우리 값 3 + MP 4 를 섞지
말고 출처를 표시**할 것. Nd₂S₃ 는 우리 0.77 vs MP 1.79 로 2배 이상 차이나므로,
그림에 MP 값을 남겨 둔 채 우리 값을 얹으면 안 된다.

**아래는 마감 전 기록이다 (경위 보존).**

**지금 상태**: Nd 상 갭은 전부 **MP 소환값**이다. 우리 계산은 두 번 실패했고 원인은 확정됐다 —
4f 를 원자가에 둔 PBE(+U) 의 SCF 해가 **금속**이라 fixed-occ 갭이라는 양이 성립하지 않는다
(`kb/projects/sei_products_2026_08_06.md` §최종 판정).

**⚠ 이건 "숫자 하나" 가 아니다.** repo 안에서 MP 갭에 의존하는 Nd 상이 7종이다 —
NdPO₄ 5.55 · NdOCl 4.77 · NdCl₃ 4.30 · LiNdO₂ 4.21 · Nd₂O₃ 3.81 · Nd₂S₃ 1.79 · NdS 0.00
(`tools/figures/plot_nd_sei_gaps.py` 하드코딩). 여기에 Nd₂O₃@LPSCl1.6 도핑 라인,
cascade Nd 후보, `nd_icohp.json` 이 얹힌다. **PP 하나로 축 전체가 살아난다.**

**닫는 방법**: `tools/sei/nd_frozen4f.py --plan` (0단계 인벤토리 → 확보 경로 A/B/C →
Nd₂O₃ 1단계 검증 → 나머지 → 등재). 판별 기준은 **z_valence** — frozen-4f ≈ 11 vs
4f-in-valence ≈ 14 (지금 우리 것). MP 의 VASP `Nd_3` 가 전자다.

**⛔ 함정 (도구에 가드 넣음)**: `build_dft_inputs.find_pseudos` 는 pseudo 디렉터리에서
**파일명 알파벳 첫 번째를 조용히 고른다**(`setdefault`). 새 PP 를 넣기만 하면
`Nd.paw.z_14…` 가 그대로 이겨서 **똑같은 금속 해**가 나온다. `--inventory` 가
'◀ 실제로 뽑힘' 을 찍고 frozen-4f 가 아니면 ⛔⛔ 경고한다.

**중단 기준**: 1단계(Nd₂O₃) 불합격 + 원인 30분 내 미해결 → MP 인용 유지, 보류로 기록.
⚠ **U 를 돌려 가며 갭이 열릴 때까지 맞추지 않는다** — frozen-4f 는 애초에 U 가 필요 없는 게 요점.

**등재 시 규칙**: 새 `comparison_group` = `gap-fixedocc-frozen4f-v1`. Li 계 6종(4f 무관)과
PP 계열이 달라 **같은 묶음이 아니다**.

**★★ 2026-08-12 재실행 — frozen-4f PP 가 **이미 있다**. 경로 A/B/C 불필요.**

```
Nd.pbe-spdn-kjpaw_psl.1.0.0.UPF   z_valence = 11.0   → frozen-4f   ◀ 실제로 뽑힘
```

08-07 인벤토리는 "Nd UPF 하나뿐이고 z=14.0" 이었다. 그 사이 /data/work/pseudo 가
바뀌었고, 지금 build_dft_inputs 가 **실제로 고르는 것**이 frozen-4f 다(도구의
'◀ 실제로 뽑힘' 표시로 확인). 즉 확보 단계는 끝났고 **1단계(Nd₂O₃ 검증)** 로 바로 간다.
ld1.x 생성도, VASP 외주도 필요 없다.
(참고: `ld1.x` 도 `/data/apps/qe-7.4.1-cpu/bin/` 에 **있다** — 2026-08-12 실측. 지금은 안 쓰지만 경로 B 가 막혀 있지 않다는 뜻이다.)

⚠ 그래도 1단계 합격 전에는 갭을 등재하지 않는다 — PP 가 frozen-4f 라는 것과
  그 PP 로 절연체 해가 나온다는 것은 별개다. 합격 기준(§계획 1단계) 셋을 그대로 적용.

**★ 0단계 실행 결과 (2026-08-07, gabia) — 아래는 그때 기록, 위가 최신**

- 인벤토리: `/data/work/pseudo` 에 Nd UPF 가 **하나뿐이고 z=14.0**(4f-in-valence).
  frozen-4f 없음 → **확보 경로 A/B/C 필요**. (A: 기성품 탐색부터 — 란타나이드는
  "RE-in-core" 세트가 따로 있는 경우가 많다)
- ⚠ **레퍼런스 회수 중에 별개 문제가 나왔다** — `tools/figures/plot_nd_sei_gaps.py` 의
  하드코딩 7종 중 **3종이 방금 받은 MP 값과 어긋난다**:

  | 상 | 그림 하드코딩 | MP 재조회 | material_id |
  |---|---|---|---|
  | NdOCl / NdCl₃ / LiNdO₂ / NdS | 4.77 / 4.30 / 4.21 / 0.00 | 4.769 / 4.300 / 4.212 / 0.000 ✓ | mp-23058 / 23183 / 1222355 / 1748 |
  | **NdPO₄** | 5.55 | **5.679** | mp-3584 |
  | **Nd₂O₃** | 3.81 | **3.708** | **mp-1045**(Ia-3, 40원자) |
  | **Nd₂S₃** | 1.79 | **0.760** | mp-438 |

  그림 주석이 *"numbers hard-coded from run"* 이고 **material_id 를 안 남겼다** —
  그래서 어긋난 3종의 원인(다형체 차이인지 값 갱신인지)을 그 파일만으로는 못 가린다.
  Nd₂S₃ 는 우리 구조(`sei_nd2s3_mp-438.vasp`)와 **ID 가 같은데도 2.4배** 차이라 특히 수상하다.

- ⛔ **도구 버그도 함께 잡았다**: `--reference` 가 조성만으로 "MP 최안정" 을 고르는 바람에
  Nd₂O₃ 를 **mp-1045(40원자)** 로 잡았다. 우리 실물은 **mp-2763(5원자)** 다. 다형체가 다르면
  갭도 다르므로 그대로 두면 표적이 아니라 **오답지**가 된다. → `PINNED` 로 우리 구조 ID 를
  고정하고, MP 최안정과 다르면 `mp_most_stable` 로 그 사실을 같이 기록하게 고쳤다.

**닫기 전에 할 것 (추가)**: `plot_nd_sei_gaps.py` 의 7종에 **material_id 를 박고**, 어긋난
3종의 출처를 가린다. 그림이 이미 쓰이고 있으므로 이건 frozen-4f 확보와 **독립적으로** 급하다.

**★ 출처 규명 완료 (2026-08-07 gabia `--polymorphs` 실행, 08-10 등재)** — 어긋난 2종 다
**준안정 '예측만' 다형체를 골랐던 것**으로 확정:
- Nd₂S₃ 1.79 = **mp-32586** (I-42d, 40원자, hull +0.020, ⚠예측만) ★그림 값과 일치.
  관측 바닥상은 mp-438(Pnma) 0.760. 화학적으로도 가벼운 Ln 은 α-사방정(Pnma)이 맞다.
- NdPO₄ 5.55 = **mp-1103387** (I4₁/amd 제논타임형, hull +0.018, ⚠예측만) ★일치.
  관측상은 mp-3584(P2₁/c 모나자이트) 5.679 — Nd 는 모나자이트가 맞다.
→ 남은 일: `plot_nd_sei_gaps.py` 값 교체(1.79→0.760, 5.55→5.679) + 7종 전부 material_id
  주석 (todo #32). `db/properties/sei_products.json` 의 1.79 도 같이.

### R. ✅ **litdb 인덱스 미편입 5편 + MLIP 3부작 비교표 — 닫음 (2026-08-19, 신설 당일)**

> **닫은 방법**: kgy 본 실행이 끝나 **UMA 힘 MAE 30.0 meV/Å** 이 확정 → 그 값을 앵커로
> `INDEX.md` 새 절 3개(🤖 MLIP 방법론 / 🧰 방법론(ML) 추가분 / 🧪 자체·공저) + `comparison_vs_ours.md`
> **새 축 J** 를 한 번에 썼다. `build_index.py --check`: **어느 인덱스에도 없는 것 0편 · DFT 76/76 ✅**.
> 판정 카드 `kb/results/uma_force_accuracy_li3ps4_2026_08_19.md` 신설, 값 `db/properties/mlip_bench_li3ps4_uma.json`.
>
> **본 실행 결과 (n=243, 시범 n=20 의 26.3 이 버텼다)**: 힘 MAE **30.0 meV/Å**(Li 13.2 / P 36.8 / S 40.9),
> 보정 후 에너지 13.5 meV/atom, 상대에너지 RRMSE 2.4 %, 실패 0/243.
> 같은 test set 공표값 **PET-MAD 기저 63.9 · LoRA 39.2 · bespoke 35.6** ⇒ **범용이 전용을 이겼다.**
> ⭕ 자기적합(낙관치) 13.49 ≈ train-적합 13.45 ⇒ 잔차는 **적합 부족이 아니라 진짜 모델 오차** (결과를 강화).
> ⇒ **"UMA sulfide PES softening" 알리바이 철회.**
> ⚠ **응력·장벽·Cl 은 여전히 미측정** — NEB 0.528 격차는 **별건으로 남는다.**
> ⛔ **2026-08-20 정정 — cascade 부피 편향(+32.7 %)은 여기서 뺀다. 원인이 이미 닫혀 있었다.**
>   fmax 사다리가 primary card 에 있다: `0.05 → 27.478 Å³/atom` (잔류압 +0.1865 GPa) ·
>   `0.01 → 20.442` · `0.002 → 20.415`. **충분히 수렴한 UMA host 는 DFT 대비 +4.4 %** 로 정상이다.
>   ⇒ +32.7 % 는 **모델 편향이 아니라 미수렴**이다 — 이걸 "미측정·별건" 으로 남겨두면
>   닫힌 결론을 다시 논증하게 된다(F5 유형. 실제로 2026-08-20 에 이 실측을 인용해 놓고도
>   stress 파인튜닝을 처방으로 올렸다 — 처방이 진단보다 앞섰다).
>   **올바른 순서**: ① Stage 02 를 `fmax ≤ 0.01` + 충분한 step 으로 고친다 →
>   ② residual stress / volume convergence 게이트 추가 → ③ 재실행 후에도 systematic
>   stress error 가 남을 때만 DFT stress 벤치 → ④ 그 뒤에도 필요할 때만 파인튜닝.
>   ⇒ **지금 DFT 라벨 100–400개를 만드는 것은 낭비다.**
>   근거: `kb/reviews/codex_A_cascade_ml_2026_08_20.md` §2-2 (§2-2b 는 ③ 도달 시까지 보류).
>
> **남은 후속 (여기서 파생 — 전부 미착수, 새 DFT 0)**
> ① UMA 보존성 유한차분 점검 ② 기존 궤적의 **비-Li 골격 MSD @600/800/1000 K**
> (Zhang npj 가 MACE-MP-0 의 LGPS 골격이 1050 K 부터 녹는 걸 잡았고 **우리 앵커가 그 바로 아래**)
> ③ 52 → 416원자 셀 비용 실측 ④ **Li₃P 벌크 UMA 검증** (Li₃N 금지 규율의 자매계 — 계면 작업의 필수 관문)
>
> ⚠ **구조적 원인은 안 닫혔다** — `INDEX.md` 는 사람 큐레이션이라 **에이전트가 digest 를 만들 때마다
> 같은 구멍이 다시 생긴다.** `--check` 를 세션 마감 절차에 넣는 건 **여전히 미결.**

<details><summary>신설 당시 원문 (참고용)</summary>

#### R(원문). 🟡 litdb 인덱스 미편입 5편 + MLIP 3부작 비교표 — kgy 벤치 결과 나오면 한 번에 쓴다

- **상태**: digest·그림은 **전부 커밋·푸시 완료** (`e375c69d` · `1bac12aa` · `4ab86d6f`,
  파일 수 디스크=원격 일치 확인). 남은 것은 **인덱스/비교표 편입 하나뿐**이다.
- `python3 tools/litdb/build_index.py --check` 가 잡는 5편 (전부 **dft 축**):

  | slug | 왜 아직 안 넣었나 |
  |---|---|
  | `petmad2026_lightweight_universal_interatomic_potential_mad` | UMA 힘 MAE 확정 대기 |
  | `zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill` | 〃 |
  | `lai2025_haml_li_metal_lpscl_interface_doping_seFO` | 〃 (γ 게이트 축) |
  | `kauwe2021_ml_materials_properties_dissertation_sparks` | 위 셋과 같은 ML 축 |
  | `lee2026_mechanical_halogen_argyrodite_drycoating` | 이전부터 미편입 |

  `comparison_vs_ours.md` 도 **같은 5편**이 미편입 (DFT 71/76).
  각 digest 안에 `## INDEX·비교표에 넣을 항목 (수동 병합 대기)` 초안이 이미 있다.
- **왜 한 번에 쓰나** — 다섯이 한 논지로 얽혀 있다:
  PET-MAD ↔ Zhang npj 가 둘 다 **"필요한 ab initio 구조 = O(10²)"** 로 수렴하고,
  Lai 는 거기서 **"벌크·수송 = 파인튜닝 노선 / 계면 반응 = HAML(γ 게이트) 노선"** 으로 갈린다.
  ⇒ 세 카드의 비교표에 **UMA 힘 MAE 실측값**이 공통으로 들어가야 하므로,
  값이 확정되기 전에 쓰면 곧바로 다시 고쳐야 한다.
- **막고 있는 것 (2026-08-19 23:5x 현재 kgy 에서 실행 중)**:
  `tools/mlip/bench_against_dft.py --train …/Li3PS4/train.xyz --test …/test.xyz --tag li3ps4_uma`
  → `db/properties/mlip_bench_li3ps4_uma.json`
- **시범(n=20) 예비값** ⚠ *본 실행 전까지 인용 금지* — 힘 MAE **26.3 meV/Å**(Li 11.8 / P 31.0 / S 36.1),
  보정 후 에너지 MAE 9.9 meV/atom, 상대에너지 RRMSE 2.3 %, 참조보정 R² 0.764.
  같은 test set 공표값: **PET-MAD 기저 63.9 · LoRA(N=1940) 39.2 · bespoke(N=1940) 35.6 meV/Å**.
  ⇒ 사실이면 **학습 안 한 UMA 가 이 데이터로 1940개 학습한 전용 모델보다 힘이 정확하다**.
  ⚠ 못 믿는 이유 셋: ① `--limit 20` 은 **앞에서 20개를 자르므로** α/β/γ 3상·온도 16점 중
  한 슬라이스에 몰렸을 수 있다 ② 20개로 원소 3개 적합이라 R² 가 느슨하다
  ③ 보정계수(Li +0.094 / P +0.031 / S +0.125 eV)는 **PBE↔PBEsol 차이를 흡수한 항**이라
  그 자체를 물리로 읽으면 안 된다.
- **닫히면 따라오는 것**: preflight 이 알리바이로 쓰던 **"UMA sulfide PES softening"** 의 근거가
  사라진다 ⇒ NEB 0.528 vs MD 0.253 격차의 남은 후보는 **경로 선택**.
  ⚠ 단 이 벤치는 **응력(라벨 없음)과 장벽을 안 잰다** — 격차를 이걸로 닫을 수는 없고,
  "UMA 힘이 틀려서"라는 설명 하나만 지운다.
- **재발 항목이다** — #7(2026-08-06 "digest 156편 중 67편 미편입") 과 같은 종류.
  그때 닫은 방식은 `build_index.py` 신설이었는데, `INDEX.md` 는 **사람 큐레이션**이라
  도구가 자동 생성하지 않는다 ⇒ **에이전트가 digest 를 만들 때마다 이 구멍이 다시 생긴다.**
  구조적으로 닫으려면 `--check` 를 커밋 훅이나 세션 마감 절차에 넣어야 한다 (미결).

</details>


### ~~M6~~. ✅ cascade 양극 반응성 게이트 — **완료·판정 완료** (2026-08-20)
- **검증 통과**: 닫힌계 pseudo-binary ΔE_rxt로 LPSCl/LCO **만충 −322.7 (Xiao −339, 0.95×) /
  반충 −454.9 (−493, 0.92×)**, 리튬화 순서(반충이 더 발열)까지 재현.
  반응식도 `Li₂S + Li₃PO₄ + Co₉S₈` 로 물리적으로 타당.
- **교훈(기록용)**: 초판을 개방계 `GrandPotentialInterfacialReactivity` + 전위 스캔으로 짰다가
  −810~−1544 meV/atom 이 나왔고, V=4.30 반응식이 `Li6PS5Cl -> 6 Li + SCl + 0.5 P2S7 + 0.5 S` 로
  **양극이 아예 빠진 자체분해**였다. Li 저장소를 열면 코팅 탈리튬 분해가 상호반응을 압도한다.
  xiao2019 digest 227번 줄이 ΔE_rxt를 "**닫힌계**"로, 222번 줄이 만충/반충을 **조성 축**으로
  명시하고 있었다. → **개방계는 Li 음극 쪽 도구, 양극 F4 게이트는 닫힌계**.
- **전수 완주**: 47 코팅 × {LiCoO₂, Li₀.₅CoO₂} = **94쌍** (gabia, 2026-07-28).
- ✅ **회수 완료** (repo `db/properties/cathode_reactivity_cascade.csv`, 94쌍 전수).
- ✅ **판정 완료** (2026-08-20, `tools/cascade/analyze_cathode_reactivity.py` →
  `db/properties/cathode_reactivity_verdict.json`). 결과가 셋인데 **셋 다 예상과 다르다**:

  ① ⛔ **게이트가 vacuous 다.** 89/94 쌍 통과 · 코팅 42/47종 (옛 06-29 판 · 지금 풀 91) 통과. 탈락 5종
     (BaO · MnO · Na₂O · Sb₂O₅ · TiF₄)이 **전부 이미 G1–G4 에서 죽어 있다**
     → `unique_kill = 0`, **완전 중복 게이트**(G2 와 동종). 임의 비율 문턱이 아니라
     깔때기의 unique_kill 규약으로 판정했다. 물리는 맞다 — 황화물 SE↔산화물 양극은
     큰 구동력, 산화물 코팅↔산화물 양극은 작은 구동력. **맞는 물리가 변별을 주지는 않는다.**

  ② ⚠ **S1 성공조건 ②의 답은 YES 지만 자명하다.** "host LPSCl(−322.7)보다 완화되는
     코팅이 있는가" → **47/47 전부** (−107 ~ 0 구간). 그러나 비교가 *황화물 vs 산화물 양극*
     대 *산화물 vs 산화물 양극*이라 **화학이 다르다.** 코팅 개념 자체의 타당성을 재현한
     것이지 **후보 간 변별이 아니다.** 이 문장을 "코팅이 효과 있다"로 읽으면 안 된다.

  ③ ⭐ **진짜 신호는 게이트가 놓친 쪽에 있다 — Li 흡수(scavenging).**
     25행에서 검출, 그중 **게이트를 통과하면서** 흡수하는 것이 **23행**이다:
     Al₂O₃→LiAl₅O₈ · WO₃→Li₂WO₄ · Nb₂O₅→LiNbO₃ · MgF₂→LiF · Ta₂O₅→LiTaO₃ 등.
     전부 |dE_rxt| < 100 meV 로 통과하는데 **양극에서 Li 를 빼앗는다.**
     Al₂O₃ 코팅의 Li inventory 소모는 **실험적으로 알려진 현상**인데 dE_rxt 축은 못 잡는다
     → Xiao F4 게이트의 **사각지대**다.

  ④ **리튬화 비대칭이 기구가 다름을 드러낸다.** host LPSCl 은 반충이 더 나쁘고(−454.9,
     탈리튬 양극이 더 산화적 = S 산화 구동), 산화물/불화물 코팅은 **18종이 반대로 만충이
     더 나쁘다**(Li 흡수 = Li 함유 삼원상 형성 구동). 9종만 host 와 같은 방향이다.
     ⇒ **두 계를 같은 "반응성" 언어로 묶어 서술하면 기구를 뭉갠다.**

- ⛔ **2026-08-20 이름 정정 (codex 리뷰 C)**: 이 축을 **"G6" 라 부르지 않는다.**
  `cascade_stability_axes_verdict.json` 의 `T9_interface_axes` 가 이미 **G6 = SE_LPSCl**,
  **G7 = Li anode** 로 쓰고 있고, `cathode_full/half` 도 **그 파일에 이미 등록**돼 있다
  (kill 2/3, core unique 둘 다 `[]`). 즉 오늘 새로 나온 것은 축이 아니라
  **94쌍 반응식 전수 + Li 흡수 분석**이다. 올바른 구분:
  `historical funnel = G1–G5` · `cathode full/half = post-hoc cathode audit` ·
  `SE / Li = 별도 post-hoc interface diagnostics`. **셋을 하나로 묶지 않는다.**
- **남은 것**: 깔때기 조인은 **하지 않는다** — 추가 축소 기여가 없는 축을 단계로 올리면
  깔때기가 실제보다 촘촘해 보인다. 대신 **Li 흡수를 적용범위가 적힌 별도 진단축으로 등록**
  (③이 근거). ⚠ 컷 근처 ±20 meV 순위 주장 금지.
  ⚠ 컷 근처 ±20 meV 순위 주장 금지 (Xiao 100 meV는 관례컷 + Sundar 2025의 "분해산물 전자전도도
  미고려" 비판을 그대로 받음).


