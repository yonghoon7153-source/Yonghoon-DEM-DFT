# DFT 별건 — 탄소 두 장 떼기 · 앞 단계 (Claude → agy 실무 · 2026-11-30 밤)

1저자 11-30 밤 *"그래서 이거 관련해서 agy에서 우선적으로 진행할 수 있는 부분 있으면 진행해보자"* — DFT 쪽 별건 요청 (FEM 비교용: 탄소층 두 장을 적층압으로 눌렀다가 떼는 DEM · 응력–분리변위 곡선) 가운데 **요청자 답이 필요 없는 앞 단계**를 agy 실무가 맡는다 (11-29 나눔 = 비 Rint 는 agy 실무).

## 0. 바탕 (먼저 읽기)

| 무엇 | 자리 |
|---|---|
| 요청 요지 · DEM 쪽 코드 확인 · 지난 점착 교환과 대조 · 회신 · 이 일의 표 | `docs/dft_request_carbon_peel_20261130.md` §A · §B · §B′ · §C · §D |
| 트랙 (W_ad ≠ G_c · 3 단 DEM 박리 · 3′ 단 · 압력 축 §5-4 열림) | `docs/adhesion_agc_interlayer_20260923.md` §1 · §3 · §5 |
| W 값 · 짝 원칙 ①–④ (C–C 0.332 · 실험 0.37 · Ag–C 기본 흑연 3 층 0.493) | `docs/dft_reply8_adhesion_20260930.md` · `docs/dft_reply9_adhesion_20261006.md` |
| `sjkr` ↔ JKR (LIGGGHTS 공개판에 JKR 없음 · `sjkr` 힘 = 점착 에너지 밀도 × 교차원 면적) | `docs/reviews/mixing_model_design_20260919.md` §19-1 · §19-2 |
| 평형 겹침 식 (교차원 면적 2πR*δ · E* = E/(2(1−ν²))) | `scripts/make_mixer_deck.py` `overlap_for_ced` (237 줄) |
| 6.75 배 전례 (δ_po = (4/9)δ_eq ⇒ Bo_code = 6.75 × Bo_po) | `docs/session_20260921_mixer_decisions.md` R-4 (372 줄) |
| 튜토리얼 점착 덱 (`cohesion sjkr` · `cohesionEnergyDensity`) | `dem_scripts/mixing_cohesion_20260919/in.cohesion` · `README.md` |
| LIGGGHTS 공개판 소스 핀 | `docs/data/liggghts_add_pair_pin.json` (LIGGGHTS-PUBLIC `3d5c00f…`) |

- 바탕 커밋 = 이 쪽지가 든 커밋 (`claude/sdcp-dem-manuscript-si-pqwtv8` 끝 · 본 세션 복귀 뒤 `claude/stoic-knuth-NObVQ` 끝과 같은 커밋 · 1저자가 SHA 를 프롬프트로 준다) · 네 가지 = `agy/carbon-peel-1130`.
- 교차검증 짝 (Codex 반박) = 지금 토큰 없음 → 반입 때 Claude 가 해석식 대조를 한다.

## 1. 할 일 (요청자 답 없이)

### A. 우리 LIGGGHTS 의 접촉 · 점착 법칙 목록 (읽기 전용 · 결과 0 건)

- 소스 = 핀 커밋 (공개 GitHub `CFDEMproject/LIGGGHTS-PUBLIC` 의 그 커밋).  서버 설치판은 보지 않는다 (금지 다섯) — 설치판 확인이 필요하면 1저자에게 명령 한 줄만 준다.
- 표 칸: 법선 (hertz · hooke · hooke/hysteresis …) · 접선 · 점착 (`sjkr` · `sjkr2` · 모세관 둘) · 구름 저항 · 벽 (wall/gran · mesh) · 결합 (bond) · 여러 구 강체 (multisphere · fix rigid) · JKR / DMT — 있음 · 없음 · 파일:줄.
- `sjkr` 식 그대로: 면적 (구–구 · 구–벽) · 부호 · 언제 켜지나 (겹침 > 0 일 때만인지) · 감쇠 · 접선과의 관계.
- 끝 기준 = 표 한 장 + 식 줄 인용.

### B. 두 구 떼기 — `sjkr` 이 JKR 떼는 힘을 내는가 (개발 자료 · 결과 전 예측 먼저)

**B0 결과 전 (Claude 산술 · 확인 전)** — Hertz 법선 F_H = (4/3)E*√R*·δ^1.5 · `sjkr` 인력 ≈ CED·2πR*·δ (작은 겹침) 이면:

| 양 | 식 | 비고 |
|---|---|---|
| 평형 겹침 | δ_eq = (3π√R*·CED / (2E*))² | `overlap_for_ced` 와 같은 식 |
| 최대 인장 겹침 | δ* = (π√R*·CED / E*)² = (4/9)δ_eq | 믹서 R-4 기록과 같음 |
| 떼는 힘 (최대 인장력) | F_pull = (2/3)π³·R*²·CED³ / E*² | 누른 겹침 ≥ δ* 이면 누른 정도와 무관 (탄성 · 감쇠 0 극한) |
| 평형 인력 / 떼는 힘 | 27/4 = 6.75 | 믹서 R-4 의 6.75 배와 같은 수 |
| JKR 에 맞춘 점착 에너지 밀도 | CED_JKR = (9·W·E*² / (4π²·R*))^(1/3) | F_pull = 1.5πR*·W 로 놓고 푼 값 → R* · E* 마다 다르다 (크기가 섞이면 한 값으로 모든 쌍을 못 맞춘다) |

- 예측 (agy 가 허용폭을 정해 런 전에 커밋): LIGGGHTS 최대 인장력 = 해석 F_pull · CED_JKR 을 넣으면 1.5πR*·W.  hooke/hysteresis 같은 이력 법선이면 누른 정도에 따라 달라질 것 (같은 식이 안 맞음).
- 숫자 점검 (Claude · 11-30): R* 50 nm · E* 10 GPa · CED 3 × 10⁸ J/m³ 에서 수치 최대 = 해석 F_pull (상대 차 < 10⁻⁸) · δ*/δ_eq = 0.4444 · 비 6.7500 · W 0.332 의 CED_JKR = 5.33 × 10⁸ 에서 F_pull = 1.5πR*·W (같은 값).

**B1 런 (작게 · 로컬 직렬)** — 1저자 PC 에 LIGGGHTS 직렬 빌드 (09-19 점착 대조쌍을 돌린 `lmp_serial` 꼴) 가 있으면 직접 돌리고, 없으면 덱 · 읽는 스크립트 · 해석 스크립트 · 명령 블록까지 만들어 1저자에게 준다 (두 구 = 수 초).

- 쌍: 같은 두 구 + 다른 크기 쌍 (Ag–C 꼴) · 반지름 = 자리 표시 (요청자 답 전 · 예 0.03 · 0.1 · 0.3 · 1 µm) · E 두 값 (실제 급 · 낮춘 값) · 법선 hertz (+ 핀 소스에 있으면 hooke/hysteresis) · 누름 = δ* 아래 · 위 몇 단계 · 변위 제어 떼기 속도 v · v/2.
- W = 0.332 · 0.37 (C–C 두 시나리오) · 0.493 (Ag–C 기본).
- 출력 CSV 칸: R1 · R2 · R* · E* · W · CED · 법선 모델 · 누른 겹침 · 속도 · 최대 인장력 · 그때 겹침 · 해석 F_pull · 1.5πR*·W · 비.
- 끝 기준 = 해석 대조표 + CED_JKR 표 (쌍 · 크기 · E 칸) + 법선 모델마다 "누른 정도에 달리나" 한 줄.

### C. 작은 상자 설계 메모 틀 (결과 0 건)

- 새 파일 `docs/reviews/dft_carbon_peel_design_memo_<YYYYMMDD>.md`: 기하 (주기 xy · 아래 판 고정 · 위층을 잡는 방법) · 순서 (P 로 누름 → 평형 기준 → 변위 제어 떼기 · 속도 절반 확인) · 출력 (DFT 편지 §2 칸 그대로 · CSV 꼴) · 점착 매핑 (B 결과 + 어느 기준으로 맞출지) · E 두 값 · "바인더 없음" 표지 · 축척 없음 (실제 입자 크기) · 시드 · 비용 어림 식 (입자 수 · 시간 간격 = 레일리 시간 · 떼는 거리 ÷ 속도).
- 빈칸 = 요청자 답 (어느 두 층 · 두께 · 기공률 · 조성 · 입자 크기 · FEM 과 맞출 정의) · 압력 축 순서 = 1저자 (트랙 §5-4).
- 끝 기준 = 메모 + 빈칸 목록.

## 2. 하지 않는 것

- 작은 상자 본 계산 · DFT 쪽에 값 보내기 (보내는 것은 1저자 · 결과는 1저자 확인 뒤).
- W 를 결과에 맞추기 (W = 고정 입력) · SE 쌍 값 쓰기 (보류 합의) · W_ad 와 G_eff 를 같은 이름으로 부르기.
- 서버 (kgy · gabia · ibb) · 잡 · Rint · 공유 기록 (CLAUDE.md · 원장 · 진행 기록) 손대기.
- 위 B0 식 · 6.75 를 확인된 사실로 옮기기 — Claude 산술 · 확인 전 표지 그대로.

## 3. 넘길 것

- Claude 인계 ZIP (relay §5-3 꼴): 반입할 커밋의 패치 · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 `docs/collab/agy_to_claude/<YYYYMMDD-HHMM>_dft-carbon-peel-front-steps.md` (A 표 · B 대조표 · C 메모 자리 · 남은 질문).
- 반입 = 1저자 "반입" 뒤 Claude (본 세션) · 우리 트리에서 B 해석 대조를 다시 돌린다.
