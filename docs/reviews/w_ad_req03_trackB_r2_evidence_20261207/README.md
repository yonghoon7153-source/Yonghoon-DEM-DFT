# 요청문_03 트랙 B 사전등록 초안 r2 확인 (12-07 · 개발 자료 · 판정 아님)

- 대상 = 초안 r2 `docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md` (r1 = 커밋 `37bf0dc11` 의 판 · r0 = 커밋 `25cbb358313f` 의 판).  agy 좁은 재확인 `REQ03B-R1-1207` (판정 = HOLD · 판정문 `docs/reviews/agy_review_req03_trackB_r1_recheck_20261207.md`) 의 새 P1 하나 · P2 넷 · P3 셋 (원장 `RQ3BR-P101`–`P303` · 재개방 `RQ3B-P202`) 을 r2 가 고쳤는지 숫자 · 규약 · 글자로 본다.  1저자 12-07 결정 = A안 (G-O 54 런 = `pair_style zero` · `n_nonbonded_overlap` · T1b).
- 명령 (리포 맨 위에서 · CPU · 1 초 안 · Python 3.11.18 · LAMMPS 0 · 시뮬레이션 0 걸음 · 표준 라이브러리만 · 파일 쓰기 · 하위 프로세스 · 네트워크 없음):
  - **고친 뒤 (r2)**: `python3 -I -B docs/reviews/w_ad_req03_trackB_r2_evidence_20261207/check_req03b_r2.py` → **rc 0** · [OK] 85 · [FAIL] 0 → `check_req03b_r2_output.txt` (171 줄 · 끝 줄 `ALL CHECKS PASS`).
  - **고치기 전 (r1)**: r1 초안을 리포 밖에 꺼낸 뒤 (`git show 37bf0dc11:docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md` · 그 사본 sha256 a8567475… = agy 가 본 r1) 같은 스크립트에 `--draft <그 사본>` → **rc 1** · [OK] 29 · [FAIL] 56 (문서 53 · 규약 3 · 모형 0) → `check_req03b_r2_on_r1_output.txt` (172 줄 · 출력의 초안 경로는 파일 이름만).
  - 두 판 모두 두 번 돌려 출력 바이트 같음.
- sha256: 스크립트 = 아래 `SHA256` 절 · 출력 둘 = 같은 절 (초안을 고치면 r2 출력을 다시 만든다 · r1 출력은 r1 사본이 그대로면 그대로).
- 읽는 원자료 (읽기만 · 고치지 않음) = agy 상류 LAMMPS 발췌 `docs/reviews/agy_req03_trackB_r1_recheck_evidence_20261207/lammps_098ffdefa525_bpm_excerpt.json` · 우리 재현 출력 `docs/reviews/agy_req03_trackB_r1_recheck_evidence_20261207/_repro_ours_20261207/lammps_excerpt_vs_upstream_ours.txt` (발췌 20 조각 = 상류 원문 글자 같음) · B3 실측 `docs/reviews/dft_carbon_peel_front_20261130/stepB3_lammps_bpm_summary.json` · 초안.  상류 원문은 받지 않았다 (네트워크 없음).  agy 증거 폴더 · r1 증거 폴더는 고치지 않았다.

## 검사 표지

| 표지 | 뜻 | r1 판 · r2 판 |
|---|---|---|
| [모형] | 초안과 무관한 산술 · 작은 해석 모형 · 발췌 글자 대조 | 두 판 모두 PASS (r1 판 FAIL 0) |
| [문서] | 초안의 등록 글자 (유효 글자 = 줄의 첫 '옛' 앞) | r1 판 FAIL 53 → r2 판 0 |
| [규약] | 초안이 등록한 규약을 모형에 넣은 결과 | r1 판 FAIL 3 → r2 판 0 |

## 고치기 전 → 뒤 (원장 ID 별 · r1 판에서 FAIL 이던 검사)

| 원장 ID | r1 판 FAIL (절 · 표지 · 수) | 무엇이 FAIL 이었나 | r2 판 |
|---|---|---|---|
| `RQ3BR-P101` · `RQ3B-P202` | §1 규약 1 · 문서 1 · §2 문서 11 | r1 의 G-O 규약 (`granular` Hertz) 을 상류 결정 (발췌 L134–173 · L333–334 → 자동 특수 갱신 True) 에 넣으면 파단 다음 걸음 (A1335) 의 쌍 힘 = 3.8922e5 nN = 11.919 f_rc · §3-2 G-O 행에 `pair_style zero` 없음 · §5-4 에 T1b · T1b-음성 행 없음 · §5-5 에 T1b 기대값 없음 | PASS |
| `RQ3BR-P201` | §2 문서 2 (T1c 행 · −0.99975) · §3 문서 2 | T1c · frame average · `n_broken_compression` 미등록 | PASS |
| `RQ3BR-P202` | §4 문서 2 | E/d 팔 k_s 규약 · E_aff · 그 팔 dt 미등록 | PASS |
| `RQ3BR-P203` | §5 문서 2 | σ_xx = σ_yy = 0 · 횡 제어 열 미등록 | PASS |
| `RQ3BR-P204` | §3 문서 1 (smooth no) · §6 문서 2 | 결합 규약의 smooth no · T6 ∫F du · §5-6 engpot 미등록 | PASS |
| `RQ3BR-P301` | §7 문서 2 | §5-5 의 `breaking >= 1.0` 단서 · §5-1 의 적분 일 2.843e-11 없음 | PASS |
| `RQ3BR-P302` | §8 규약 1 | 그림 (a) W {0.44 · 0.317 · 0.31 · 0.50} 이 T1 ∪ T2 {0.43 · 0.11 · 0.28 · 0.56 · 1.02} 밖 | PASS |
| `RQ3BR-P303` | §9 문서 2 · 규약 1 | T8 `run 0` · 첫 상자 10 λ_ref 미등록 · dt 후보 {/100 · /200} 안에 최고 모드 VV 어림 1e-3 안 값 없음 (/200 = 1.235e-3) | PASS |
| (전체) | §10 문서 26 | r2 표지 · r1 옛 문장 10 종이 유효 글자에 남음 · 새 글자 14 종 · 첫 줄 r2 | PASS |

합 = 2 + 13 + 3 + 2 + 2 + 2 + 2 + 1 + 3 + 26 = 56 (절별 집계 = 출력 끝 'FAIL 표지별' 줄과 같음).

## 절별 결과 (r2 판)

| 절 | 무엇 | 결과 |
|---|---|---|
| §1 | 발췌 인용 줄 38 개 글자 · settings 키워드 (L229–276) · 문서 기본값 (rst L330) · 자동 특수 갱신 결정 (네 조합 중 `overlay/pair no` ∧ `break yes` 하나) · 남은 렌즈 겹침 Hertz (agy 표 10 행 재현) · G-O 규약 | a 0.25 · W 0.43: δ_rem 128.80 nm · F_H 389.25 µN = 11.9 f_rc · 237.5 W A_b · a 0.25–0.30 · W 0.11–0.43 = 11.9–33.9 f_rc · 237.5–1,868.6 W A_b · r2 규약 (`zero`) 파단 다음 걸음 힘 0 |
| §2 | T1b · T1b-음성 · T1c 기대값 (처방 운동 · 걸음마다) | 파단 A1334 (마지막 결합 A1333 · F/f_rc 0.99975) · `n_nb_overlap_broken` 0→1 A1334 · `n_nb_overlap_never` 0→1 B858 · 균열 닫힘 B1957 · ρ_nb ≥ 0.1 B1086 · ≥ 1 B1916 · ρ_cl ≥ 0.1 B2087 · 끝 깊이 50.000 nm · ρ_nb 2.8829 · ρ_cl 0.8000 · 등급 pure_bond_network · 칼날 여유 최소 1.724e-7 µm · B 2.5e-4 · T1b-음성 A1335 389.22 µN = 11.9189 f_rc · 끝 1–3 94.14 µN · T1c A1333 −0.99975 · A1334 파단 |
| §3 | frame average 압축비 | ν√(1.02/0.11) = 1.0841 · ν√(0.56/0.11) = 0.8032 (결정 ν) · 0.1379 · 0.1021 (아핀 ν_aff 0.04527) |
| §4 | k_s 규약별 아핀 Voigt (λ 1.20 · a/R 0.5528 · agy 식) | 주 9.31/12.42/15.52 · ② E/d + Mindlin 고정 8.79/11.71/14.64 (−5.7 %) · ① 8.47/11.30/14.12 (−9.0 %) · ③ 보 6.63/8.83/11.04 (−28.9 %) GPa · E/d 팔 a/R 0.60: k_r 비 1.0288 · T_b 1.4745 ns · /100 14.74 ps (주 1.4955 ns · 14.96 ps) |
| §5 | 횡 경계 M/E | 1.0043 (ν_aff 0.045) · 1.2000 (0.25) · 1.6490 (0.356) |
| §6 | smooth yes | ∫F du / W A_b = 0.999998923 (1333 칸) · engpot 파단 순간 = 1.5 W A_b · ½F²/k (u_c) = 0 · F_peak/f_rc 0.534992 |
| §7 | B3 운동학 재현 (`>=`) | B3_4 \|ΔB\| 7.825e-12 · \|Δf_r\| 9.770e-15 · B3_3 \|Δf_s\| 5.707e-13 (모두 < 1e-11) · B3_3 적분 일 2.843e-11 (따로) · 등호 칼날 Δ = 2^-10: `>=` 1024 걸음 · `>` 1025 · 허용치 잔차 5e-11 = r1 (1e-10) 받음 · r2 (1e-11) 거부 |
| §8 | 그림 (a) ⊂ T1 ∪ T2 | 그림 (a) {0.43 · 0.11 · 0.56 · 0.3167 · 0.31 · 0.50} 빠짐 0 |
| §9 | T8 · VV · 첫 상자 | `run 0` 뒤 변위: 주기 1.638205 ns · 진폭 0.1 u_c · (E 최대−최소)/최소 2.468e-4 · `run 0` 없음: 진폭 0 · 입자 1 고정 2.3168 ns · VV Z10 /100 4.96e-3 · /200 1.24e-3 · /400 3.09e-4 · Z8 /100 3.96e-3 · 초안 dt 후보 {/100 · /200 · /400} · L0 12 µm → 입자 2,112 · 최종 9.60–10.43 µm · 결합 6.3–10.6 × 10³ · 상자 2 배 16,897 |
| §10 | r2 글자 | 표지 61 개가 원장 9 ID 를 덮음 · r1 옛 문장 10 종 = '옛' 뒤에만 · 새 글자 14 종 있음 |

## 한정

- [모형] 은 산술 · 작은 해석 모형이다 — LAMMPS 를 돌리지 않았다.  자동 특수 갱신 결정 = 발췌 L134–173 · L333–334 를 옮긴 것 · 걸음 순서 (pair → bond, 다음 걸음 `pre_force` → pair) 는 발췌 밖이라 [미확인] → 초안 T1b-음성이 실행에서 확인한다.  T1b 기대값 = 처방 운동의 산술 (칼날 여유 1.7e-7 µm 는 배정밀도 위치 반올림 ~1e-15 µm 보다 훨씬 크다 [추정 · LAMMPS `fix move` 의 위치 계산 방식은 발췌 밖]).  T8 = 1 차원 조화 진동자 velocity-Verlet (LAMMPS 아님).  아핀 Voigt = agy 식 (λ 1.20 · 첫 접촉 a 하나 · 실제 침대는 a 분포).
- 발췌는 agy 의 것이고 상류 원문과의 글자 대조는 우리 재현 출력 한 줄 (`FILES_CONTENT_MATCH 5/5 · SNIPPETS_SAME 20/20`) 을 읽어 확인한다 — 이 스크립트는 상류 원문을 받지 않는다.
- [문서] 는 글자 검사다 — 뜻이 맞는지는 사람 · agy 좁은 재확인이 본다.  유효 글자 = 각 줄의 첫 '옛' 앞 (r1 · r2 모두 틀린 옛 문장을 '옛:' · '옛 (r1):' 뒤에 남긴다).
- `compute bond/local` 의 b1 = 결합 기준 길이 라는 읽기는 single() L1226 (`svector[0] = ri_norm`) 과 L311 (`Fr_elastic_mag = Kr_type * (rc_norm - ri_norm)`) 로만 한 [추정] 이다.
- Song E 의 시험 방식 (외팔보 굽힘 · FE 역맞춤 · ν 0.37 가정) = 정본 가지 litdb 카드 song2025_porous_argyrodite_modulus_fracture_toughness §3.1 글자 (원문 PDF 는 이번에 다시 보지 않음).
- G-O 의 λ · a/R · Z 는 agy 산술 그대로 (우리 재현 안 함 · r1 과 같음) · λ_ref 1.20 은 그 범위의 가운데로 결과 전에 고른 값이다.
- agy 검증 스크립트 (`docs/reviews/agy_req03_trackB_r1_recheck_evidence_20261207/verify_req03_trackB_r1.py`) 를 r2 위에서 돌리면 rc 0 이고 저장 출력과의 차이는 초안 digest 한 줄뿐이다 — 그 스크립트의 초안 검사는 r1 문구 (r2 의 '옛 (r1)' 줄에 남음) 만 보므로 r1 ↔ r2 를 가르지 못한다.

## SHA256

```
c0a98b5b2904f00a0202b443f7148ef1c3140ac24907798dc882734229fbea54  check_req03b_r2.py
1ce03d6c72fa6f35ae1032bcbee040a9a72fcad95e4827c0e9240c56ef909159  check_req03b_r2_output.txt
3e72f82b2a3c4efb747f23c09cfc9a7a7c1ab0a008f31abd09b6de0f239c7629  check_req03b_r2_on_r1_output.txt
b82ea5ab20eb6f38e6ae1b1ef76076a2b5fff5cc0a543d99fa945cde1042a538  ../w_ad_req03_trackB_prereg_draft_20261206.md (r2 초안)
a8567475bdf373b21a3fccdd81026dabcae183513a70eaa6d1781249bd59f3ab  r1 초안 (커밋 37bf0dc11 의 같은 파일 · git show 사본 · = agy 가 본 r1)
```
