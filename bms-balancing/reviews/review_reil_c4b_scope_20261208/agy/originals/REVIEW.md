[AGY 독립 리뷰] REIL-C4B-SCOPE-v1 — ACCEPT_IF · 추론 최상(XHigh)

- **요청 ID:** `REIL-C4B-SCOPE-v1`
- **검토자:** AGY (독립 적대적 정적 사전 검토 · 추론 강도 최상(XHigh))
- **브랜치 / 대상 커밋:** `claude/14-gate-code-review-9qkx05` / `e860fbd337d50a2944573ac02d70d9773a011138`
- **대상 문서:** `bms-balancing/docs/REIL_C4B_SCOPE_v1_20261208.md` (`46,066 B` · sha256 `cad0b571e83fe3bd2d69ab130b2c5a7c439242b7f3c2f637a62cfb460ee1d81d`)
- **판정:** **`ACCEPT_IF`** — 범위안 v1 을 후속 **C4-B 구현 요청서의 기준**으로 조건부 수용합니다(조건 `C4BS-IF1`–`C4BS-IF3` 을 범위안 v2 또는 C4-B 구현 요청서에 반영). **구현 · 시험 · 실행 · C4-B · `util_LFP.py` 읽기 · COMSOL 승인이 아닙니다.**

---

## 독립성 · 대상 취득 경위

1. **로컬 fetch 경위 (검토자 네트워크 0):** 대상 커밋 `e860fbd337d50a2944573ac02d70d9773a011138` 은 1저자가 로컬 저장소(`/home/yonghoon71/Yonghoon-BMS`)에서 직접 `fetch` 했습니다. 검토자는 `git fetch` · `git clone` 및 일체의 외부 네트워크 접근을 하지 않았습니다(**검토자 네트워크 0**).
2. **작업 트리 무변경 · 커밋 객체 읽기 전용 추출:** 검토자는 저장소 작업 트리를 전혀 바꾸지 않고(`checkout` · `pull` · 쓰기 0), `git --git-dir=/home/yonghoon71/Yonghoon-BMS/.git archive e860fbd337d50a2944573ac02d70d9773a011138` 및 읽기 전용 객체 조회(`rev-parse` · `ls-tree` · `diff`)만으로 스크래치 스냅샷을 추출해 읽었습니다.
3. **대상 동일성 프로그램 검증 (`원자료 대조`):**
   - 커밋 SHA-1 == `e860fbd337d50a2944573ac02d70d9773a011138` (**일치**)
   - `docs/REIL_C4B_SCOPE_v1_20261208.md` == `46,066 B`, sha256 == `cad0b571e83fe3bd2d69ab130b2c5a7c439242b7f3c2f637a62cfb460ee1d81d` (**일치**)
   - `evidence/reil_c4b_scope_20261208` tree == `f294f27746d9259d4ca5964b32b10ffde693e96b` (6 파일), `evidence/reil_c4a_20261208` tree == `a0e845ce621397e4a1073fa90a7c117325673942` (불변), `evidence/reil_c4a_impl_20261208` tree == `2f6ba6d9e961098d977eb5fe53005caac1f001ff` (불변), 봉인 스크립트·시험·부속·선행 증거 diff(`ede0168e..e860fbd3`) == `0` 변경.
4. **엄격한 금지 준수:** 저장소 코드 및 `evidence/reil_c4b_scope_20261208/tools/` 실행 · import 0, 설치 · venv · pip 0, 실자료(`LFP_Data.xlsx` · `util_LFP.py` · 보존 사본 `reviews/prereview_pybamm_reil_20261003/external/util_LFP.py.txt`) 개봉 0, COMSOL 0, `e860fbd337d50a2944573ac02d70d9773a011138` 이후 커밋 · 타 검토자 회신 · 종합 초안 열람 0.

---

## ① 판정 · 핵심 요약 · Q1–Q10 답

### 핵심 요약

- **방향·정확성 평가 (`원자료 대조`):** 범위안 v1 의 C4-B 범위 정의(55 unit · 33 셀·영역 쌍 · 지역 실행 상한 31,089 · 명목 격자 6,633 · H4/ray 도달 0 · 보고 서식 분리), RUN-N1 전수 집계(7,040 행 중 1,899 오류 · 184:1,078 / 185:821 · 공통 86/89 · `m<0.6` 1,232/1,232 · 합성 표본 run 0/64 재현) 및 정적 추적(§4-2 · §4-3), RUN-N3 stderr 투영(`1,849 B` 묶음 × `31,089` = `57.48 MB` = `54.82 MiB`)과 셀 단위 11 단계(`U3 (다)`) 방향, §6 순차 호출 시간 모델(`2.57–3.27 h` · 포화 `16.3–22.1 h`)과 `StopRule_A` 4-task wave 무력화 진단은 모두 원자료 JSON/로그 및 소스 바이트와 정밀하게 일치합니다.
- **`ACCEPT_IF` 사유 (조건 3 건):** 범위안의 골격을 뒤엎을 결함은 없으나, 고치지 않고 구현 요청서로 그대로 넘기면 **구조적 실행 중단(기준 d), 격자/임계값 fail-open(기준 a·b), 또는 배열·셀 통합 결속 누락(기준 c)** 을 일으킬 구체적 계약 틈 3 건(`C4BS-IF1`–`C4BS-IF3`)이 소스 대조에서 확인되었습니다. 모두 범위안 v2 또는 구현 요청서에 간결하게 반영할 수 있는 범위이므로 `REVISION_REQUIRED` 대신 **`ACCEPT_IF`** 로 판정합니다.

### Q1–Q10 답변표

| 질문 ID | 답 |
|---|---|
| **Q1** | 맞습니다(원자료 대조). C4 v1:17·v2:46·67-76, 부속 A/B, 원장 §57·§60·§169-170, 0b2 확인 요청, PLAN_B/INDEX/P0 와 대조한 결과 55 unit(33 셀·영역 쌍), 프로파일 7,380(A0 4,434·A1 1,474·A2 1,472), 동시 96(54·20·22), 명목 33(15·7·11), 지역 실행 상한 31,089, 명목 격자 평가 6,633, H4 22 unit 끝점 게이트 미실행으로 H4 대조/Phase B/ray 도달 0, 보고 서식(H1 머리말·U-a…U-e) C4-B 범위 밖 구분이 모두 정확히 일치합니다. |
| **Q2** | 전체 목록은 타당하나 조건 2건 보완이 필요합니다(C4BS-IF2·C4BS-IF3). (1) §57 7-1은 check_h_arrays(..., regenerate=False) + 실제 소비 바이트 결속으로 닫을 수 있으나, §2:80 설명을 'INDEX 재생성'이 아닌 '명시 manifest_sha256(d122117f…) + MANIFEST[files] 전수 sha 대조(h:430-439)'로 정정하고, hb.sealed_block 의 64개 mtime 캐시(55 unit=106개 .npy) TOCTOU 를 막는 실제 소비 바이트 결속 방식(hb 불변+시작/끝 재해시+seal_starts raw_sha256 전수 대조 또는 hb 최소 수정 명시)을 고정해야 합니다(C4BS-IF3). (2) B3 의 max_q·σ̂_v 결속은 맞는 대응이나 hb:946 은 int 키 cell(0..10)로 조회하므로 sigma_v 에도 int 키 fail-closed 와 max_q 정확 Fraction 대조를 명시하고 store[rho_denominators] 와 ctx[denominators] 키를 구분해야 합니다(C4BS-IF3). (3) B2 에 STORE_A[not_run](H4 22 unit) 이관 대조와 RES-IF1 의 C4-B 효력 확장(C4BS-N4)도 필요합니다. |
| **Q3** | 맞습니다(원자료 대조). §4-2(h:467-471, 655-675, 712-723, 807-878, 1104-1105; run:1337-1339, 1548-1581)와 §4-3(hb:378-390, 411-417, 426-432, 506-510, 580, 606, 623, 1020-1045, 1178-1193, 1349; h:903-917, 980)의 정적 추적이 소스 바이트와 일치하며, 오류 행을 원문 기록·계수하되 Ĵ·증인·시작점·공통 갱신 풀에서 제외하고 재실행하지 않는 현재 규칙은 부속 A/B 및 C4 v2 와 어긋나는 곳이 없습니다(§4-3:178 의 m_N t<0.6 12점 소표기만 C4BS-N3). |
| **Q4** | (나)는 등록 이탈 없이 충분하고(budget 유효 증인 유지·오류 서명 및 격자 실패 이유 분해 추가), (다) 22 unit 제외를 등록 이탈로 본 판단도 정확합니다(부속 A §5-4·C4 v2 결정 7·§7). (가) util_LFP.py 184-185행 정적 읽기(1저자 별도 승인 전제·실행 0)는 C4-B 규범상 필수 차단 조건은 아니나 착수 전 강하게 권고합니다: n_eval=1 이 평가 간 Model 이월을 배제할 뿐 우리 입력 구성 결함을 완전 배제하지 못하므로, 1저자가 승인하면 3-5시간 실행 전에 저비용 정적 읽기로 확인하고 미승인 시 (나)+(라) 한계 기록으로 진행하는 것이 합리적입니다. |
| **Q5** | 대체로 주장을 넘지 않으며 적절히 경계([추론 · 미확인], 합성 표본의 C4-0B1-A1 범위 밖 이력 표기, 좌표 관측은 원인 아님 명시)되어 있습니다. ROWS_A 7,040행·오류 1,899행(184:1,078/185:821)·공통 86/89·셀 의존 7행·m<0.6 1,232/1,232 및 타 목적·영역 0/726·SYNTHETIC_SAMPLE run 0/64 모두 원자료와 일치합니다. 단 머리말 16-17행의 '낮은 m 자체 아님' 대비는 A0 상자가 m_P≥0.6·m_N≥0.5라 실제로는 m_N∈[0.5,0.6) 구간 대비에 한정됨을 명기하면 더 정확합니다(C4BS-N3). |
| **Q6** | 산술·추론 방향과 셀 단위 11단계(U3 (다)) 대응은 타당합니다(stderr 1,849 B×31,089=57.48 MB=54.82 MiB, 단일 단계 50 MiB/100 MiB/4 GiB 위험 재현 확인). 다만 U3 (다) 가 실제로 작동하려면 각 셀 단계가 이전 셀 STORE_B 를 누적하지 않고 STORE_A 전체(13.2 MB)를 매 셀 중복 내장하지 않는 '비누적 셀 격리 STORE_B_c' 와 11셀 완료 뒤 전체 55 unit·33쌍 통합 집계/검증 계약이 필수입니다(C4BS-IF2). 아울러 SUPERVISOR/RULE 은 시간(19/s)보다 큐 메시지 수(호출당 8+3k)에 비례해 셀당 ~5-7 MB / ~6-9 MB 로 다소 크나 관문 아래이며, 셀 분할은 rglob stat 부하도 ~5,600만→~48만 회로 줄입니다(C4BS-N1). |
| **Q7** | 격자점 순차 호출 모델(7,542 호출, 고정분 0.17-0.5 s → 2.57-3.27 h, 이상적 병렬 1.16 h, 포화 16.3-22.1 h)과 'StopRule_A 의 COST_MIN_SAMPLES=8 은 4-task wave 에서 꺼진다'(run:59, 873, 1151) 판단은 모두 맞습니다. 다만 두 가지 설계 조건이 필요합니다: (1) run_nominal_grid(33호출)는 termination·n_eval·t_start·t_end 가 없어 기존 cost_sample_judgment/P4 적용 시 즉시 format_error 전역 중지가 되므로 별도 스키마 분리 필수(C4BS-IF1), (2) mon.rule_snapshot(monitor:215-221)은 현재 wave 의 planned(4)만 주므로 StopRule_B 는 RunnerB 에 누적 표본·셀 잔여 실행 수·단계 마감 영속 상태를 둬야 합니다(C4BS-IF1). 또 최중량 셀 #9/#10 은 C5 포화만 2.05 h (+고정분·명목 격자 ≈2.1-2.2 h)라 셀당 측정 창을 ~2.3-2.5 h 로 잡는 것이 안전합니다(C4BS-N2). |
| **Q8** | B7(Phase B 중단 집계)은 hb:1232, 1309, 1389-1394 정적 확인상 반드시 필요합니다(finalize 전 중지 시 phase_b 칸 공백). B1-B10 에 빠진 필수 계약은 셋입니다: (1) B5/B6/B8 의 run_nominal_grid 이중 스키마 분리 및 nominal refine 중지 시 201점 격자 보존(C4BS-IF1), (2) B2/B8/B9 의 셀 격리 STORE_B_c·STORE_A[not_run] 이관·11셀 통합 집계/검증(C4BS-IF2), (3) B4 실제 소비 바이트 결속 방식(hb 불변 vs 최소 변경)과 B3 sigma_v int 키 검증(C4BS-IF3). 반면 B9 외곽/판정기/끝 기록 작성기·launcher_b·승인 결속은 C4-A v3 틀을 셀 매개변수화로 재사용해 분량을 크게 줄일 수 있습니다. |
| **Q9** | §7 의 C4-A 선례 절차(범위안→구현 요청→구현·무자료 시험→구현 검토→실행 요청→실행→결과 검토→보고 서식)와 재사용 범위(venv·C6·RES-IF1·고정 명령·외곽/판정기/작성기 꼴)는 타당합니다. 셀 11단계(U3 (다)) 채택 시 11번의 별도 승인/검토로 늘리지 말고, 단일 C4-B 실행 요청서 1건 아래 셀별 RES-IF1·커밋 관문·중단 진행 규칙을 두고 마지막 통합 집계 뒤 결과 검토 1회로 묶는 것이 적정합니다. 또 REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md 의 RES-IF1 효력을 C4-B 로 넓히는 1줄 정정 위치를 구현 요청 착수 전에 고정해야 합니다(C4BS-N4). |
| **Q10** | 수용합니다 — 본 회신의 판정은 REVISION_REQUIRED 가 아닌 ACCEPT_IF 입니다. 범위안 v1 의 과학적 정의·RUN-N1 해석·셀 분할 방향·예산 모델은 견고하며, 남은 구조 조건 3건(C4BS-IF1 run_nominal_grid 스키마 분리 및 StopRule_B 영속 상태, C4BS-IF2 비누적 셀 격리 STORE_B_c 및 11셀 통합 집계 계약, C4BS-IF3 7-1 메커니즘 정정·실제 소비 바이트 결속·sigma_v int 키)을 범위안 v2 또는 C4-B 구현 요청서에 반영하면 바로 구현 요청의 기준으로 수용 가능합니다. |

---

## ② 조건부 수용 관문 (미반영 시 차단 — `C4BS-IF1`–`C4BS-IF3`)

> 아래 3 건은 `ACCEPT_IF` 의 수용 조건입니다. 범위안 v2 또는 후속 C4-B 구현 요청서에 반영하지 않고 구현으로 진행하면 각각 차단 기준 `(d)/(b)`, `(d)/(c)`, `(c)/(a)` 에 해당합니다.

### C4BS-IF1 (P1)

- **근거 위치:** `docs/REIL_C4B_SCOPE_v1_20261208.md:113-116, 286; scripts/reil_c4_hb.py:265-286, 426-431, 603-628; scripts/reil_c4_h.py:1086-1121; scripts/reil_c4_monitor.py:215-221; scripts/reil_c4a_run.py:856-888, 909-939, 1327-1364`
- **차단 여부:** 예 (조건부 수용 관문 — 미반영 시 차단)
- **증거 등급:** `원자료 대조`
- **문제:** Phase B 는 같은 runner 로 run_phase_b(7,509 호출·지역 최적화 행)와 run_nominal_grid(33 호출·201점 격자 컨테이너 행 — termination·n_eval·t_start·t_end·x0·WARN_FIELDS·seal 없음) 두 스키마를 호출한다(hb:265-286, 604, 621). B5/B6/B8 이 이를 분리하지 않고 RunnerA 의 h.cost_sample_judgment·P4·row_integrity_a 꼴을 재사용하면 첫 nominal_grid 호출에서 termination=None 으로 format_error 가 발생해 즉시 지속 전역 중지 및 실행 유효성 false 가 된다(기준 (d)). 또한 6,633 명목 격자점의 무결성 스키마와 nominal refine 중지 시 hb:429 의 같은 키(unit|nominal) 덮어쓰기로 완료된 201점 격자가 유실되는 경계가 비어 있으며(기준 (b)), mon.rule_snapshot(monitor:215-221)은 현재 4-task wave 의 planned 만 제공하므로 wave 횡단 StopRule_B 의 영속 상태 계약도 필요하다.
- **최소 수정안:** 범위안 v2 또는 C4-B 구현 요청서 B5/B6/B8 에 (1) stage=='nominal_grid'(33호출)를 비용 표본에서 제외하고 별도 P4_grid·row_integrity_grid 스키마(n_points==201, 격자점별 _assess 필수 필드, wall 비음수 유한)로 검증, (2) RunnerB 측 영속 상태(셀 누적 적격 c, 셀 잔여 지역 실행 수 N_rem_stage, 단계 D_meas) 기반 StopRule_B 명세, (3) nominal refine 중지 시 완료된 nominal_grid 결과의 RunnerB/B7 보존 규칙을 고정한다.
- **닫힘 조건:** 구현 요청서 B5/B6/B8 과 B10 무자료 시험 목록에 (i) nominal_grid 통과 및 격자 필드 오염 fail-closed 대조, (ii) 4-task wave 연속 누적 ≥8 표본 뒤 StopRule_B 비용 중지 대조, (iii) nominal_grid 완료 뒤 refine 중지 시 격자 보존·중단 집계 대조가 명시됨을 확인.

### C4BS-IF2 (P1)

- **근거 위치:** `docs/REIL_C4B_SCOPE_v1_20261208.md:78, 110, 116, 219, 234-235, 239-242, 299; scripts/reil_c4_hb.py:992-997, 1183-1193, 1196-1233, 1298-1314, 1353-1409`
- **차단 여부:** 예 (조건부 수용 관문 — 미반영 시 차단)
- **증거 등급:** `원자료 대조`
- **문제:** §5-2/§5-3 의 셀 단계 추정(STORE 10-13 MB, 커밋 30-40 MB, RSS ≈1.5 GB < 4 GiB)은 각 셀 단계가 이전 셀의 phase_b 를 누적하지 않고 STORE_A(13.2 MB) 전부를 11벌 중복 저장하지 않는 비누적 셀 격리를 전제하지만, B2/B8/§5-4 에 이 격리 계약이 명시돼 있지 않다. 이전 셀 STORE_B 를 누적하면 후반 셀에서 FILE_MAX(50 MiB)·COMMIT_MAX(100 MiB)·RSS(4 GiB)에 그대로 막힌다(기준 (d)). 반대로 셀별 격리 STORE_B_c 로 저장하면 hb.plan_counts 는 1셀만 보므로, 11셀 전체 55 unit·33(셀,영역) 완결성과 task_id 비중첩을 묶는 통합 집계·검증 단계가 B1-B10 에서 빠져 있다(기준 (c)). 또 B2 에 STORE_A[not_run](H4 22 unit) 이관 대조가 빠져 있는데 누락 시 hb._unit_state(hb:1184-1188)가 H4 에서 HStop 한다.
- **최소 수정안:** 범위안 v2 또는 구현 요청서 B2/B7/B8/§5-4 에 (1) 각 셀 단계 c 는 전체 STORE_A(9d05499e…, phase_a_complete 55·summaries 22·rho_denominators 11·not_run 22)를 메모리 검증한 뒤 셀 c 의 7 unit(5 FIT + 2 H4 not_run)만 비누적 cell-scoped STORE_B_c 에 적재·저장하고 STORE_A 는 sha256 참조 결속, (2) 셀별 사전 고정 비중첩 task_id 구간(예: 7040 + c×4000; 셀당 최대 2,874 < 4,000), (3) 11셀 뒤 읽기 전용 통합 집계·완결성 검증 단계(55 unit·33쌍·task_id 비중첩·셀별 END_RECORD sha 결속)를 추가, (4) 셀 c 정상 중지 시 c+1 진행 규칙을 고정한다.
- **닫힘 조건:** 구현 요청서 B2/B8/B9 와 B10 시험 목록에 셀 격리 STORE_B_c(STORE_A[not_run] 포함) 대조와 11셀 통합 검증(셀 누락·중복·task_id 충돌 거부) 대조가 명시됨을 확인(U3 (가)/(나) 선택 시에는 50/100 MiB·4 GiB 해소 방안 재명세).

### C4BS-IF3 (P2)

- **근거 위치:** `docs/REIL_C4B_SCOPE_v1_20261208.md:80, 82, 111-112; scripts/reil_c4_h.py:319-340, 423-463, 935-943; scripts/reil_c4_hb.py:295-330, 458-464, 567-573, 946, 1217-1220`
- **차단 여부:** 예 (조건부 수용 관문 — 미반영 시 차단)
- **증거 등급:** `원자료 대조`
- **문제:** (1) §2:80 은 check_h_arrays(..., regenerate=False) 의 INDEX 재생성이 NPY+INDEX 동시 변조를 잡는다고 적었으나, regenerate=False 에서 _attach_from_files(h:319-340)는 디스크 .npy 에서 raw_sha256 을 읽어 INDEX 를 재구성하므로 NPY+INDEX 동시 변조를 실제로 차단하는 것은 명시 manifest_sha256(d122117f…)과 MANIFEST[files] 전수 sha 대조(h:430-439)다. (2) hb.sealed_block(hb:295-330)은 (path, size, mtime_ns) 64개 캐시로 읽어(55 unit=106개 .npy > 64) 착수 check_h_arrays 만으로는 소비 시점 TOCTOU 가 닫히지 않으며, hb 불변 유지 여부가 미정이다(기준 (c)). (3) hb:946 은 (ctx.get('sigma_v') or {}).get(cell) 로 int 키(0..10)를 조회하므로, B3 가 gates 에만 적은 int 키 제한이 sigma_v 에 빠져 JSON str 키가 들어가면 예외 없이 H2 33 unit 전체가 UNFIT 이 된다(기준 (a)).
- **최소 수정안:** 범위안 v2 또는 구현 요청서 §2/B3/B4 에 (1) NPY+INDEX 동시 변조 차단 근거를 manifest_sha256+MANIFEST[files] 전수 sha 대조로 정정하고 NPY+INDEX 일관 동시 변조 거부 시험을 B10 에 고정, (2) B4 실제 소비 바이트 결속 방식(hb 불변 유지 시: 착수 check_h_arrays + 인증 INDEX 의 {label→raw_sha256} 기대표 고정 + 모든 seal_starts 의 Sobol raw_sha256(hb:464, 573) 전수 대조 + 종료 id_end MANIFEST 파일 재해시; 또는 hb 최소 수정 명시 승인) 확정, (3) B3 에 ctx['sigma_v'] 의 int 키(0..10)·11셀 유한 양수·P0 일치 fail-closed 와 ctx['max_q'] 정확 Fraction 대조, store['rho_denominators']↔ctx['denominators'] 키 구분을 명시한다.
- **닫힘 조건:** 구현 요청서 B3/B4/B10 에 NPY+INDEX 동시 변조 거부, 실제 소비 바이트 결속(및 hb 변경 여부 선언), sigma_v str 키/누락/비양수 fail-closed 대조가 모두 명시됨을 확인.


---

## ③ 비차단 개선 (`C4BS-N1`–`C4BS-N4`)

### C4BS-N1 (P3)

- **근거 위치:** `docs/REIL_C4B_SCOPE_v1_20261208.md:216-223, 259-260; scripts/reil_c4_monitor.py:113-126, 281-318; scripts/reil_c4a_run.py:1244-1261, 1280-1282`
- **차단 여부:** 아니오 (비차단)
- **증거 등급:** `원자료 대조`
- **문제:** mon.supervise:281-318 은 tick 이 아니라 큐 메시지 도착마다 RSS 표본과 stop_rule 을 기록한다(C4-A w1 의 15,017 표본/792.63 s = 18.95/s 는 시간 비례가 아니라 메시지 수 결과). 셀 단계(677-696 호출)에서 ~14,000-15,000 표본/tick + ~685 줄 메타데이터로 SUPERVISOR_B_c ≈ 5-7 MB, RULE_B_c(이중 저장 시) ≈ 6-9 MB 로 범위안(3-5/3-4 MB)보다 다소 크나 50 MiB/100 MiB 아래이며, 단일 단계의 output_bytes rglob ~5,600만 stat() 부하도 셀 단계에서 ~48만 회로 대폭 준다.
- **최소 수정안:** 구현 요청서 기록 배치표에서 메시지 수(8+3k/호출) 기준으로 SUPERVISOR_B·RULE_B 크기를 재추정하고, RULE_B 이중 저장 축소 여부와 셀당 ~680 봉인 파일의 보존/커밋 형태를 명시한다.
- **닫힘 조건:** 구현 요청서 기록 크기 표에 메시지 수 기반 재추정과 seal_dir 보존 형식이 반영됨.

### C4BS-N2 (P3)

- **근거 위치:** `docs/REIL_C4B_SCOPE_v1_20261208.md:250-263, 300; reil_c4_arrays_0b1_20261013/INDEX.json; evidence/reil_p0_20261006/P0_RESULT.json`
- **차단 여부:** 아니오 (비차단)
- **증거 등급:** `원자료 대조`
- **문제:** 셀별 상한이 균일하지 않아 최경량 셀 #3 은 2,725 실행·명목 1 unit(C5 포화 1.94 h)인 반면 최중량 셀 #9·#10 은 2,869 실행·명목 5 unit(1,005 격자)·696 호출로 C5 순차 포화만 2.05 h 이며 호출 고정분(696×0.17-0.5 s = 0.03-0.10 h)과 명목 격자를 합하면 ≈ 2.1-2.2 h 로 U4 (가) 예시 '셀당 ≈ 2 h' 를 소폭 넘는다.
- **최소 수정안:** 구현 요청서 예산표에서 셀당 측정 창을 최중량 셀(#9/#10) 포화 2.05 h + 호출 고정분 + 명목 격자를 덮는 여유(예: ≥ 2.3-2.5 h)로 산정한다.
- **닫힘 조건:** 구현 요청서 셀별 예산표가 최중량 셀 #9/#10 의 포화+고정분+명목 격자를 포함함을 확인.

### C4BS-N3 (P3)

- **근거 위치:** `docs/REIL_C4B_SCOPE_v1_20261208.md:16-17, 138-141, 177-179; reil_c4_arrays_0b1_20261013/INDEX.json; evidence/reil_c4a_20261208/run/ROWS_A.json`
- **차단 여부:** 아니오 (비차단)
- **증거 등급:** `원자료 대조`
- **문제:** (1) §4-3:178 은 A1/A2 프로파일의 t<0.6 점을 '10점 + 명목-0.05=0.59' 라 적었으나 INDEX.json 실측은 m_P 10-11점(#3,#5,#6,#9,#10)과 m_N 10-12점(#4,#7,#8,#9,#10 에 0.56·0.58 추가)이다. (2) 머리말 16-17행의 A0 726 run(오류 0) 대비는 A0 상자(m_P∈[0.6,1.1], m_N∈[0.5,1.1]) 특성상 m_N∈[0.5,0.6) 구간 한정 관측이며 m<0.5·m_P<0.6 은 A0 에서 미관측이다.
- **최소 수정안:** 후속 문서(범위안 v2 또는 구현 요청서)에서 m_N 12점과 A0 대조 구간 한정을 1줄 보정한다.
- **닫힘 조건:** 후속 문서에 두 표기 보정이 반영됨.

### C4BS-N4 (P3)

- **근거 위치:** `docs/REIL_C4B_SCOPE_v1_20261208.md:81, 272-289; docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md:40, 64-67`
- **차단 여부:** 아니오 (비차단)
- **증거 등급:** `원자료 대조`
- **문제:** REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md 의 RES-IF1 효력이 'C4-A 의 b1·b2·c' 로 한정돼 있음은 §2:81 이 정확히 짚었으나 그 1줄 확장 위치가 미정이고, §7-1 은 셀 11단계 채택 시 실행 요청·승인·결과 검토를 1건으로 묶는지(셀별 RES-IF1·커밋 관문 유지 + 통합 결과 검토 1회) 11회 분리하는지 명시하지 않았다.
- **최소 수정안:** 구현 요청서 착수 전 RES-IF1 효력 C4-B 확장 문안의 기록 위치를 정하고, 11셀을 단일 C4-B 실행 요청서 1건 + 셀별 관문 + 통합 결과 검토 1회로 묶는 절차 경계를 명시한다.
- **닫힘 조건:** 구현 요청서에 RES-IF1 C4-B 효력 문안과 11셀 실행/검토 경계가 명시됨.


---

## ④ 미확인 · 미실행 항목 (`NOT_RUN` / `NOT_EVALUATED`) 및 보존 상태

### 미확인 · 미실행 목록

- NOT_RUN: 저장소 스크립트(reil_c4_hb.py · reil_c4_h.py · reil_c4a_run.py · reil_c4_monitor.py · reil_c4a_launch.py · reil_c4a_env_gate.py 등) 및 evidence/reil_c4b_scope_20261208/tools/ 4개 스크립트의 실행 및 import 일절 미수행
- NOT_EVALUATED: util_LFP.py (실자료 및 보존 사본 reviews/prereview_pybamm_reil_20261003/external/util_LFP.py.txt 포함) 및 LFP_Data.xlsx 미개봉 — RUN-N1 의 util 184-185행 내부 원인은 미확인(1저자 별도 승인 필요)
- NOT_RUN: SP/reil_env18/venv · pytest · 설치 · 네트워크 · COMSOL 계산 일절 미수행
- NOT_EVALUATED: Phase B 실제 3변수 프로파일 · 4변수 τ 상자 · 1변수 다듬기의 실측 평가 수·오류율·호출당 고정분·실측 RSS 합 (실행 전 추정 영역)
- NOT_EVALUATED: 대상 커밋 e860fbd337d50a2944573ac02d70d9773a011138 이후 커밋, 타 검토자 회신, 종합 초안 미열람 (독립성 유지)

### 보존되는 승인·보류 상태 (변경 0)

- 이 회신의 `ACCEPT_IF` 는 **범위안 v1 을 후속 C4-B 구현 요청서의 기준으로 조건부 수용**하는 정적 검토 의견일 뿐입니다.
- **미승인 유지:** C4-B 구현, 무자료 시험(수집·RED·GREEN), 실자료 실행, **C4-B 승인**, **`util_LFP.py` 읽기**(U1 (가) 는 1저자의 별도 명시 승인 필요), 자료 개봉·맞춤·설치·환경 재구축·배열 재생성·기존 증거/원장 수정.
- **COMSOL:** 사용자가 사용 가능하다고 알릴 때까지 **보류 그대로** (계획 0).

---

## ⑤ 독립 검증 요약 및 증거 파일

- `evidence/TARGET_IDENTITIES.json` — 대상 커밋, 4 개 커밋 이력(`e17047d2..e860fbd3`), tree SHA-1(`40`자 완전 해시), 대상 문서·인용 증거·봉인 파일·스크립트 23 종의 바이트 크기 및 SHA-256(`64`자 완전 해시), `.gitattributes` 및 비밀 패턴 0 hits 기록.
- `evidence/SCOPE_CROSSCHECK.md` — 55 unit / 33 쌍 / 11 셀별(`#0–#10`) 규모·포화 비균질성, `STORE_A` 키·수, `ROWS_A` RUN-N1 전수 집계, `SYNTHETIC_SAMPLE.json` 선례, `07_phase_a.stderr.log` 묶음 구조, `SUPERVISOR_A` 표본율·RSS, §6 순차 호출 몬테카를로 재현 대조표.
- `VERDICT.json` — 표준 8 키 기계 판독 판정 파일 (`request_id`, `reviewer`, `target_commit`, `verdict`, `independence_note`, `answers` Q1–Q10, `findings` `C4BS-IF1..IF3`/`C4BS-N1..N4`, `not_verified`).
- `PROMPT_RECEIVED.txt` — 수신 요청 원문 바이트 그대로 사본.
