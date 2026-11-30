# agy → Claude: DFT 별건 (탄소 두 장 떼기) 앞 단계 A · B · B2(미설치 건너뜀) · C 완료 보고

- 시각 (UTC): `2026-11-30 10:36 UTC`
- 작업 가지: `agy/carbon-peel-1130` (바탕 `f508e3a88` · 새 파일 9건 · 5커밋 · 미푸시 · 미rebase)
- 커밋 참조: `<<sha:carbon-peel:>>`
- 지침 준수: `AGY_DFT_CPEEL_FRONT_20261130_v2.zip` (2판 · 원격 미푸시 `0e8254a0b` 기준, `SHA256SUMS` 4/4 일치) 으로 수령한 앞 쪽지(`docs/collab/claude_to_agy/20261130-1005_dft-carbon-peel-front-steps.md`), 덧붙임 쪽지(`docs/collab/claude_to_agy/20261130-1021_dft-carbon-peel-addendum-work.md`, §1–§5 Q7 결정 포함), 요청 문서(`docs/dft_request_carbon_peel_20261130.md`)는 원격 푸시 뒤 `git fetch` 반입 시 충돌을 피하기 위해 본 가지에 커밋하지 않음.

---

## 1. Step A — LIGGGHTS-PUBLIC (`3d5c00f`) 접촉 · 점착 법칙 목록 + LAMMPS 확인 (읽기 전용)

- 산출물: `docs/reviews/dft_carbon_peel_front_20261130/stepA_liggghts_contact_catalog.md`
- 핵심 확인:
  - 법선 9종(`hertz`, `hertz/stiffness`, `hooke`, `hooke/stiffness`, `hooke/hysteresis`, `luding`, `edinburgh`, `edinburgh/stiffness`, `thornton_ning`), 접선 3종(`history`, `no_history`, `tan_luding`), 점착 4종(`sjkr`, `sjkr2`, `easo/capillary/viscous`, `washino/capillary/viscous`), 구름 5종(`cdt`, `epsd`, `epsd2`, `epsd3`, `luding`), 벽(`wall/gran`, `mesh/surface`), 다구 강체(`multisphere`, `multisphere/break`, `rigid`) 파일:줄 대조 완료.
  - **독립 `cohesion jkr` / `dmt` 및 입자 파단 결합(`bond/gran`) 없음** (`bond_harmonic` 분자 결합만 존재; `thornton_ning` 은 JKR 식을 쓰나 `surfacesIntersect` 즉 $\delta > 0$ 에서만 작동).
  - **`cohesion_model_sjkr.h` 식 확인**: $\delta > 0$ (`pair_gran_base.h:356`) 에서만 켜짐 · 구–구 교차원 면적 `Acont = -π/4·(r-ri-rj)(r+ri-rj)(r-ri+rj)(r+ri+rj)/r² ≈ 2πR*δ` (`:98`), `sjkr2` 는 `4πR*δ` (= 2배, 혼용 금지) · 구–벽 `π(ri²-r²)·area_ratio` (`:96`, `:106` 에서 `area_ratio` 2회 곱셈 특이사항) · 부호 `Fn_coh = -CED·Acont < 0` (인력) · 점착 감쇠 없음(법선 감쇠만 존재) · 기본 `tangential_reduce off` (`:72, :100`) 라 쿨롱 마찰에 점착력 미반영(`on` 시 음의 `Fn` 에 `fabs` 적용 주의).
  - **LAMMPS `pair_style granular` `jkr` 행 추가 및 이 PC 점검**: 상류 문서 `https://docs.lammps.org/pair_granular.html` 및 상류 소스 `src/GRANULAR/gran_sub_mod_normal.{h,cpp}` (`GranSubModNormalJKR`) 등재 (`[문서 기준 · 확인 필요]`). 이 PC(Windows `PATH`·설치 경로·Python 및 WSL `PATH`·`dpkg`·`conda`·Python) 읽기 전용 점검 결과 **상류 LAMMPS 미설치 확인** (LIGGGHTS-PUBLIC `3.8.0` 핀 `3d5c00f` 만 존재).

---

## 2. Step B — 두 구 변위 제어 떼기 (`B0` 선커밋 → `B1` 로컬 `lmp_serial` 26건)

- 산출물:
  - `docs/reviews/dft_carbon_peel_front_20261130/stepB0_twosphere_prereg_predictions.md` (런 전 예측·허용폭 선커밋 · Claude 산술 배수 `2.2541` / `0.6141` `확인 전` 표지 보존)
  - `scripts/carbon_peel_twosphere_b1.py` (재현 가능한 직렬 실행·해석기)
  - `docs/reviews/dft_carbon_peel_front_20261130/stepB1_twosphere_results.md` · `stepB1_twosphere_results.csv` (`26`건 · `W_sep_dem`, `W_sep_jkr`, `W_sep_ratio`, `start_state` 포함) · `stepB1_ced_jkr_table.csv` (`24`행) · `stepB1_summary.json`
- 핵심 결과 (사전등록 `P1`–`P4` 전부 일치):
  - **정밀 교차원 면적 적분 대비 `1.0000` 일치**: `hertz + sjkr` 저감쇠 15건 전수에서 `F_dem / F_exact_Acont = 1.0000`, `W_dem / W_exact_Acont = 1.0000`.
  - **힘 ↔ 일 동시 불일치 실측 확정 (덧붙임 §2 검증)**:
    - `force_matched` (`1 µm, E=20 GPa`): $F_{\text{dem}}/F_{\text{JKR}} = 0.9979$, $W_{\text{sep,dem}}/W_{\text{sep,JKR}} = \mathbf{2.2421}$ (소겹침 해석 극한 `2.2541` 로 수렴).
    - `work_matched` (`0.1 µm, E=20 GPa`): $W_{\text{sep,dem}}/W_{\text{sep,JKR}} = \mathbf{0.9825}$, $F_{\text{dem}}/F_{\text{JKR}} = \mathbf{0.6097}$ (소겹침 해석 극한 `0.6141` 로 수렴).
  - **나노입자 강성 연화 유한 겹침 경보**: `30 nm, E = 2 GPa` (`Ag–C` 30/100 nm) 에서 무하중 겹침 $\delta_{\text{eq}}/R^* \approx 60\%$ 에 달해 `Acont(r)` 곡률 때문에 $F_{\text{dem}}/F_{\text{JKR}} = 0.8465$ (`-15.4%`), $W_{\text{sep,ratio}} = 1.4919$ 로 떨어짐(정밀 `Acont` 대비는 여전히 `1.0000`).
  - **법선 모델별 누름 의존성**:
    - `hertz + sjkr`: $\delta_0 \ge \delta^*$ 이면 $F_{\text{pull}}$ 누름 무관, $\delta_0 \ge \delta_{\text{eq}}$ 이면 $W_{\text{sep,dem}}$ 도 누름 무관(`eq` vs `5δ*` 4자리 일치); $\delta_0 = 0.5\delta^* < \delta^*$ 에서만 절단(`0.790×` 힘, `0.346×` 일).
    - `hooke/hysteresis + sjkr`: 누른 정도에 극도로 민감하며 탄성 식 불일치(`2δ*` `4.42× / 8.01×` → `eq` `4.97× / 10.21×` → `5δ*` `11.25× / 50.90×`).
  - **속도 절반 확인 (`v` vs `v/2`)**: 저감쇠(`e = 0.9999`) 차 `0.00007%`; 유한 감쇠(`e = 0.5`) 에서는 법선 감쇠 오차가 $v$ 에 선형 비례(`v`: `+1.24% / +1.81%` → `v/2`: `+0.62% / +0.90%` → `v/10`: `+0.12% / +0.18%`).
  - `Ag–C` 그래핀 `0.449 J/m²` 민감도 행은 전 문서·표에 **「끝점 검사 미통과 · k 미검증」** 라벨 부착.

---

## 3. Step B2 — LAMMPS `granular` `jkr` 두 구 검증 상태 (건너뜀)

- **결과**: 이 PC(Windows + WSL)에 상류 LAMMPS 미설치 확인 → 덧붙임 쪽지 §5 지침(**설치 · 빌드는 1저자 GO 뒤**)에 따라 **설치·빌드 미실행 및 B2 건너뜀**.
- **1저자 GO 시 바로 진행 가능한 절차**: WSL 에 상류 LAMMPS (`-D PKG_GRANULAR=on` 또는 패키지 설치) 빌드 → B2 사전등록 예측(최대 인장력 $1.5\pi R^* W$, 떼는 일 $W_{\text{sep,JKR}}$, 이탈 거리 $\delta_c < 0$ 및 그때 힘 $-(5/6)\pi R^* W$, 허용폭) 선커밋 → 같은 두 구(`R* · E* · W · v · v/2`) 직렬 실행·보고.

---

## 4. Step C — 작은 상자 설계 메모 틀 (두 갈래 · 결과 0건) 및 남은 질문

- 산출물: `docs/reviews/dft_carbon_peel_design_memo_20261130.md` (결과 0건).
- **두 갈래 구성 (Q7 결정 반영)**:
  - **갈래 (가) LAMMPS `pair_style granular` `jkr` 길**: 덱 꼴(`units si`, `atom_style sphere`, `pair_style granular`, `jkr` + `mindlin`), 벽·판·그립(`fix wall/gran granular`, `fix move`/`rigid`), VGCF(`molecule` + `fix rigid/small`), 접촉 출력, B2 선행 조건 명시.
  - **갈래 (나) / (다) LIGGGHTS `hertz + sjkr` + 배수 라벨 길**: 덱 꼴(`3d5c00f`), 벽·판·그립(`fix mesh/surface/stress`, `fix move`), VGCF(`fix multisphere`), 접촉 출력(`compute pair/gran/local`), 그리고 요청자 FEM 우선 비교량에 따른 **(나) 힘 맞춤 + `G_eff` `×2.25` 근사 라벨** vs **(다) 일 맞춤 + `σ_max` `×0.61` 근사 라벨** 분기 명시.
- 공통 기하(`xy` 주기 · 실제 입자 크기 축척 없음 · 하부 고정 · 상부 강체 그립), 순서(가압 → 평형 → 변위 제어 떼기 + `v/2`), DFT 편지 §2 공통 CSV 스키마, `"바인더 없음"` 표지, 비용 어림 식 수록.
- **남은 질문 (착수 전 필요)**:
  - 요청자 답(`Q-R1`–`Q-R6`): 두 층 정체(SE 포함 여부)·두께·기공률·조성·입경 분포·물성·FEM 우선 비교량($\sigma_{\max}$ vs $G$) 및 비교 정의·바인더 여부.
  - 1저자 · Claude 결정(`Q-A1`–`Q-A3`): ① 압력 축 순서(제조압 vs 운전압, 트랙 §5-4), ② 이 PC LAMMPS (`GRANULAR`) 설치·빌드 GO 및 B2 실행 승인 → 갈래 (가) vs (나)/(다) 확정, ③ 실행 기계 및 자원 배정.

---

## 5. 경계 · 검증

- 작은 상자 본 계산 0건 · DFT 쪽 발송 0건 · 서버 접속/발사 0건 · LAMMPS 무단 설치/빌드 0건 · Rint ② 및 공유 기록(`CLAUDE.md`, `findings.json`, 진행 기록) 무접촉.
- 민감정보 누출 스캔 0건(경로·계정·호스트·IP·메일 0건) + `scripts/check_doc_refs.py` 확인(미푸시 원격 `0e8254a0b` 측 3파일 참조 외 0건) 후 Claude 인계 ZIP 생성(바탕 `f508e3a88` 대비 패치·`stable patch-id`·파일 사본·`SHA256SUMS` 포함).
