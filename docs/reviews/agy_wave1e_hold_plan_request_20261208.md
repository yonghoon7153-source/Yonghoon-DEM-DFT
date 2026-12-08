# [agy 반박 요청] W1E-HOLD-1208 — 수영 3D Wave 1E 세 관문 HOLD 진단 + HOLD 뒤 계획 초안

- 요청 ID = `W1E-HOLD-1208` · 받는 쪽 = agy 반박 창 (독립).
- 리뷰 핀 = 이 요청서를 넣은 커밋 (가지 `claude/stoic-knuth-NObVQ-backup` · 번호는 1저자가 첫 프롬프트에 적음).
- HOLD = 보고 숫자나 주장 · 판정을 바꾸는 새 P1 만.  P2 · P3 = 알려진 한계.
- 1저자 12-08: *"hold 인부분을 어떻게 해쳐나갈까 고민해보자"* · *"그 부분도 agy 반박받고"* — 계획은 이 반박 뒤에만 비준 · 등록 · 실행으로 간다.
- 영수증 · 평가기 출력 · 생산자 코드 읽기 · CPU 산술만이다.  서버 접속 · 잡 · GPU · 시뮬레이션은 필요 없다.  npz 는 리포에 없다 (리포 밖 · 찾지 말 것).  Rint σ 파일 · W_ad 23 런 판정 파일은 이 일과 무관하니 열지 않는다.
- 숫자 = 개발 자료 · GPU 첫 실행.  Wave 1E 공식 기록 (세 관문 SCIENTIFIC_HOLD · 기술 오류 0 · 3D GO 아님 · 1저자 12-08) 은 이 반박으로 바뀌지 않는다.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| (A) 진단 — 관문마다 숫자가 영수증 · 평가기 출력과 같은가 · 가설 (가) (나) 판정이 영수증으로 서는가 · [관찰] 로 적은 것이 정말 관찰이고 [추정] 이 추정으로 적혔는가 · '영수증으로 못 가르는 것' 이 빠짐없는가 · (B) 계획 — 어떤 길도 등록 문턱을 옮기거나 Wave 1E 를 다시 매기지 않는가 · '새 측정은 계산 전 등록' 을 지키는가 · 비용 산술 · 위험 · 권고 (나) · 갈림표 · 빠진 길 | Wave 1E 재판정 · 문턱 변경 · 실행 승인 (단계 0 · 1 = 1저자 비준 → 새 등록 (결과 0 건) → 1저자 GO 뒤) · 새 등록 문서 자체 (아직 없음) · Wave 1D 재판정 · 3D GO · 탈압 규약 (Wave 1E 등록 Q7) · ANALYZE_STATE 12 건 실행 · 원장 처분 (Claude 몫) |

## 1. 대상

- 진단 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/hold_diagnosis_20261208.md`.
- 계획 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/plan_after_hold_20261208.md`.
- 산술 스크립트 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/hold_diagnosis_arith_20261208.py` · 보관 출력 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/hold_diagnosis_arith_20261208_output.txt` (진단 · 계획의 "S n" = 이 출력의 절).
- 원천:
  - 등록 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/preregistration.md` (§4 문턱 · §5-3 재접촉 규칙 (나) · §6 결과 전 예상 · §10 1저자 결정) · Wave 1C 등록 `docs/reviews/suyoung_3d_wave1c_m3_qual_20261204/preregistration.md` §4.0 (관측 시점: Φ · f_AM · 압력 = 목표 판정 프레임 · τ² = 0.109 유지 끝).
  - 평가기 `scripts/suyoung_3d_wave1e.py` (결과 열기 전 커밋 `b8ce53269` · `dc837a569`) · 짝 압력 동등성 `scripts/suyoung_3d_am_benchmark.py` 의 `_check_pair_achieved_pressure_parity` (차 / 목표 0.30).
  - 생산자 `scripts/suyoung_3d_am_benchmark.py` (Wave 1D 생산자 커밋 `d84db0237` 과 같은 바이트): 위판 · 아래판 압력 = 격자 경계 운동량 충격 (단계 3 · 7 · 집계 = `# 3. Pre-contact unilateral wall BC` · `# 7. Final unilateral wall BC on MPM grid` · `# 9. Tally pressures` 주석 자리) · 목표 판정 = 3 프레임 연속 `p_top ≥ 0.30` 이고 `porosity ≤ por0 − 0.05` (`consec_above >= 3`) · 고정 높이 유지 뒤 `vox_load = compute_voxel_metrics_and_tau2(...)`.
  - 회수 `docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/` — 평가기 출력 `docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/eval_all_399839.json` · 영수증 여덟 (그 폴더의 out/w1e_*.json) · 러너 상태 `docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/out/wave1e_run_status.json` · sacct · out/SHA256SUMS · `docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/README.md`.
  - Wave 1D 영수증 `docs/data/suyoung_3d_wave1d_ibb_20261207/w1d_*.json` (개발 자료 · 같은 입력 재실행 짝 셋 = 등록 §6-6) · Wave 1D 회수 `docs/data/suyoung_3d_wave1d_ibb_20261207/README.md`.
  - Wave 1C 영수증 `docs/data/suyoung_3d_wave1c_ibb_20261207/w1c_*.json` · `anz_*_rgb0.json` (옛 밀도 세대 · 부호와 ANALYZE_STATE 재현만).
  - ibb 규칙 `docs/ibb_gpu_20261203/README.md` §12 · §13.
- 진단의 핵심 주장 (이것부터 깨 보길 권한다):
  1. QS: 속도 효과는 잡음이 아니라 계통 — 속도 비교 7/7 같은 부호 · 느린 팔이 목표 판정 높이가 낮다 (7 중 6) · 유지 중 위판 이완이 판 속도를 따른다 (Mach 0.00125 9.3–10.4 % ↔ 0.0025 12.5–26.7 %) · 같은 입력 재실행 τ² 차 ≤ 1.63 %.
  2. SHIFT: 같은 입력 두 번의 이동 통계 0.04412 (Wave 1D) ↔ 0.05971 (Wave 1E) — 문턱 0.05 가 그 사이 · 이동 짝의 복셀 SE 몫 0.30237 = 0.30237 (σ_rel 만 ln +0.0616).
  3. SEEDS: s101 이 힘 평형이 가장 낫다 (3.66 % ↔ 10.22 · 10.28 %) · 위 → 아래 지연 = 상관 최대 지연 3 · 4 · 5 행 (6c · 8c · 10c) = 0.199 (18 팔 모두) · 머문 시간 ≥ 0.28 → FB ≤ 3.75 % (9/9).
  4. 계획 권고 (나): CPU 복셀 원점 재분석 (S-1) 먼저 → 3 장 한 잡 새 6 팔 (v/2 ↔ v/4 QS · v/2 이동 · v/2 시드 셋 · 8c 정렬 묶음) · 28.3 GPU-h · ≈ 9.5–10.1 h.

## 2. 질문

### (A) 진단

1. **재현**: 산술 스크립트가 영수증에서 관문 숫자를 모두 다시 내는가 (S1 · `ALL OK`)?  등록 평가기 `EVAL_W1E_ALL` 을 다시 돌린 JSON 이 보관본과 내용이 같은가?
2. **같은 입력 재실행 짝** (S3): Wave 1D ↔ Wave 1E 세 짝 (8c 기준 · 8c 0.5 dx · 6c) 이 정말 같은 입력인가 — 확인한 31 칸 · 생산자 바이트 · 환경 판 (python · numpy · taichi · 드라이버).  확인 안 한 칸 가운데 결과를 바꿀 수 있는 것이 있는가?  이 짝을 '재실행 폭' 잣대로 쓰는 것이 Wave 1D 재판정 금지 (1저자 12-08) 를 어기지 않는가?
3. **가설 (가) — QS**: "부분 지지 · 주된 설명은 아님" 판정이 영수증으로 서는가?  속도 비교 7 개는 팔을 나눠 쓰고 Wave 1C 셋은 옛 밀도 세대다 — 부호 7/7 을 근거로 쓰는 것이 과한가?  "QS HOLD 는 재실행해도 남을 가능성이 크다" 의 근거 (여유 2.17 점 ↔ 이동 통계의 재실행 폭 1.56 점) 가 맞는 비교인가 (두 팔의 정렬 오차가 묶이지 않으면 잡음은 이동 감도 크기다)?
4. **유지 중 이완 표** (S5): 이완 (`p_top_at_target − p_top_hold_end`) / `p_top_at_target` 을 '판정 순간의 과도 몫' 으로 읽는 것이 맞는가 — 고정 높이 유지에서 위판 압력이 내려가는 다른 이유 (소성 흐름 · 탄성 되돌이 · 바닥 · 뚜껑 경계 계산) 로도 같은 순서가 나오지 않는가?  특히 유지 루프는 `substep_kernel(z_lid, 0.0, 2)` 라 탈압 감쇠 (ζ 0.05 · 격자 속도를 `1 + damp_ul_c` 로 나눔 · 질량 비례) 가 켜져 있다 (진단 §2-4) — 이 감쇠가 이완 · 유지 끝 아래판 / 위판 1.17–1.25 를 얼마나 만드는가?
5. **가설 (가) — SHIFT**: 이동 짝의 복셀 조성이 같다 (SE 0.30237 = 0.30237 · 빈틈 0.00023 차) 는 관찰에서 "배열 · 이산화 몫" 으로 읽은 것이 맞는가?  이동은 MPM 격자와 복셀 격자를 함께 옮긴다 — 복셀화 몫 ↔ 동역학 몫을 이 영수증으로 가를 수 없다는 진단 §3-5 가 맞는가?
6. **정련 통과 (0.955)**: 진단이 통과한 관문을 다시 열지 않으면서 '여유가 재실행 폭보다 작다' 고 적은 것이 적절한가 (다시 열기로 읽힐 문장이 있는가)?  세 수준 R 4.40 에서 외삽을 거부한 것이 맞는가?
7. **SEEDS 지연 분석** (S6): 행 사이 차 (300 걸음 간격) 끼리의 상관 (마지막 120 행 · 지연 0–6 행) 이 지연을 재는 방법으로 타당한가?  0.199 가 세 격자에서 같은 것이 방법의 산물 (행 간격 300 걸음 × dt 가 격자마다 1/cells 로 줄어 행 수만 바뀌는 우연) 일 수 있는가 — 진단은 세 격자의 행 구간을 겹쳐 지연 ∈ [0.179, 0.219] 로 묶고 "걸음 수로 고정된 지연이면 세 격자에서 같은 행 수" 라고 가른다 (S6) — 이 논리가 맞는가?  창 60 · 200 행 · 수위 0.26 · 0.28 GPa 결과 (S6 robustness) 로 충분한가?
8. **가설 (나)**: "글자대로 맞다 · 's101 이 이상한 시드' 읽기는 영수증과 맞지 않는다" 가 서는가?  s101 의 `f_am_bot_at_target` 0.5853 (⑤ 0.7452 · ⑥ 0.7171) 처럼 다른 설명 후보를 놓친 것이 있는가?  유지 끝 아래판 / 위판 1.17–1.25 를 '지연 > 유지' 로 읽은 것이 바닥 경계 계산 (격자 마디 BC · 바닥은 격자 마디 위 · 뚜껑은 연속 위치) 의 차이와 갈리는가?
9. **보고 전용 ⑦ ⑧** · **등록 §6 예상 표** (진단 §5 · §6): 숫자와 맞음 / 틀림 판정이 맞는가?
10. **표지**: [관찰] 로 적었는데 해석이 든 문장 · [추정] 인데 단정한 문장이 있는가?  리포 공개 기준 (주소 · 포트 · 계정 · 홈 경로 · 동료 이름) 을 어긴 곳이 있는가?

### (B) 계획

11. **문턱 · 재판정**: 계획의 어떤 길이 등록 문턱을 사실상 옮기는가?  특히 — Q-2 의 묶음 GO 조건 ('평균 + 95 % 상한 < 0.05') 이 단일 짝보다 엄격한가 · S-4 / Q7 의 복셀 원점 평균 τ² 를 단계 1 주 추정량으로 바꾸는 것이 사실상 문턱 완화인가 · 기준 속도를 Mach 0.00125 로 옮기는 것 (§3-4) 이 결과를 보고 '통과하는 쪽으로 옮기는' 것인가 · ② 재사용 (QS · SHIFT · SEEDS 세 관문) 이 결과 0 건 원칙을 깨는가.
12. **Q7 의 잣대**: "오프셋 16 개 τ² 의 (최대 − 최소) / 평균 ≥ 0.05 → 오프셋 기하평균을 주로" — 이 잣대가 S-1 결과를 보고 단계 1 전에 고르는 것이라 정당한가, 아니면 단계 1 을 위해 더 일찍 (지금) 고정해야 하는가?  기하평균 · 산술평균 · σ_rel 평균 뒤 τ² 가운데 무엇이 맞는가?
13. **S-1 실현성**: Wave 1C 에서 ANALYZE_STATE 가 저장 상태로 영수증 τ² 를 그대로 재현했다 (5/5 · S9).  그 위에 SE · AM 점을 x · y 로 주기 이동해 복셀 원점만 바꾸는 재분석이 덫 없이 되는가 — 복셀 격자 = MPM 격자 (nx = 1/dx) · 부분 셀 B-spline 점유 · 바닥 `z_origin = z_floor_box` · z 는 주기가 아님 · SE 알갱이 번호 · AM 점 원천 (`deformed_mpm_points`).  '한 칸 통째 이동 = 오프셋 0 과 같음' 시험이 정확히 같아야 하는가?
14. **비용 산술** (S8 · S11): v/4 한 팔 9.3–10.1 h · 나쁜 경우 ≈ 13.5 h · 가압 ≈ 574,480 걸음 > 등록 `--max-load-steps 480000` · (나) 장 배치 · 벽시계 ≈ 9.5–10.1 h · 나쁜 경우 ≈ 13.9 h · `--time=28:00:00` 이 맞는가?  Mach 0.00125 나쁜 경우 6.97 h (등록 §3 어림 25,100 s) 를 그대로 쓴 것이 괜찮은가?
15. **Q-1 결과 전 어림**: v/2 ↔ v/4 rel_tau2 ≈ 0.0475 (= 0.07167 × 0.6621 · Wave 1D 6c μ 0 사다리 비) — 다른 격자 · 다른 μ 의 비를 옮긴 이 어림을 등록 예상으로 쓰는 것이 괜찮은가?  더 나은 어림이 있는가?
16. **권고 (나) vs (가) · (다) · (라)**: 단계 0 (CPU) 을 GPU 앞에 두는 것이 지연을 감수할 만한가?  (나) 가 세 HOLD 에 각각 답하는가 — 특히 SHIFT 를 v/2 에서 단일 짝으로 다시 묻는 것이 8c 칼날 (진단 §3-4) 을 되풀이하지 않는가?
17. **갈림표** (계획 §6): 결과가 자기 문턱을 고르는 칸 · 결과를 본 뒤 길을 고르게 되는 칸이 남아 있는가?
18. **빠진 길**: 목표 압력 유지 (servo) · 목표 가까이만 느린 두 단 속도 · 12c · 같은 입력 재실행 반복 · 긴 유지 같은 것 가운데, 계획보다 싸거나 더 결정적인 길이 있는가?

## 3. 재현

```bash
# 0) 줄끝을 바꾸지 않은 clone (relay §5-1) — 아니면 S0 의 sha256 이 달라진다
# 1) 산술 스크립트 — 기대: rc 0 · 'S1 result: ALL OK' · 'end · exit 0' · 보관 출력과 같음
python3 docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/hold_diagnosis_arith_20261208.py > /tmp/w1e_arith.txt; echo rc=$?
diff /tmp/w1e_arith.txt docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/hold_diagnosis_arith_20261208_output.txt && echo SAME
# 2) 등록 평가기 다시 — 기대: rc 1 (HOLD 있음 · 기술 오류 아님) · 보관 JSON 과 내용이 같음
python3 scripts/suyoung_3d_wave1e.py EVAL_W1E_ALL --receipts docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/out/w1e_*.json --out /tmp/w1e_eval_all.json; echo rc=$?
python3 -c "import json; a=json.load(open('/tmp/w1e_eval_all.json')); b=json.load(open('docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/eval_all_399839.json')); print('same' if a==b else 'DIFF')"
# 3) 회수 무결성 — 기대: 38 (npz 다섯은 리포 밖이라 'FAILED open')
(cd docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/out && sha256sum -c SHA256SUMS 2>/dev/null | grep -c ': OK')
```

- 필요한 것: python 3 · numpy (taichi 없어도 됨 — 생산자 모듈은 taichi 를 함수 안에서만 부른다).  요청자 쪽 (이 작업 트리 · 2026-12-08) 결과 = 1) rc 0 · ALL OK · 2) rc 1 · same · 3) 38.
- 지연 분석의 수위 · 창을 바꿔 보려면 스크립트 머리의 `P_JUMP_GPA` · `XCORR_ROWS` 를 고쳐 돌린다 (S6 robustness 줄이 0.26 · 0.27 · 0.28 GPa · 60 · 120 · 200 행을 이미 낸다).

## 4. 판정문 · 증거 자리

- 판정문 = docs/reviews 폴더의 파일 이름 agy_review_wave1e_hold_plan_20261208.md (아직 없음).
- 증거 = docs/reviews 폴더의 폴더 이름 agy_wave1e_hold_plan_evidence_20261208 (아직 없음 · 바이트 그대로).
- ZIP = AGY_W1E-HOLD-1208_review.zip · REVIEW.md 첫 줄 = [AGY 독립 리뷰] W1E-HOLD-1208 — <판정> · 둘째 줄 = 요청: docs/reviews/agy_wave1e_hold_plan_request_20261208.md
- 판정 꼴: 맨 위 결론 (GO / 조건부 GO / HOLD) 과 범위 · 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대값과 실제값) · 닫힌 것 · 닫지 않은 것 · 돌린 명령 · 근거마다 표지 (직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인).  HOLD = 보고 숫자나 주장 · 판정을 바꾸는 새 P1 만.
