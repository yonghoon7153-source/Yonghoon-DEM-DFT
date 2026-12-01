# Wad Stage 8 고침 반입 + 재확인 (2026-12-02 새벽)

- 1저자가 12-02 01:00 KST 에 ZIP 둘과 agy 패킷 (*"두 델타 ZIP 반입 및 재확인 부탁합니다"*) 을 올렸다. 이 폴더는 그중 Wad 몫이다 (수영 몫 = `docs/reviews/agy_suyoung_delta_71_75_20261202/`).
- agy 실무 결과는 개발 자료 그대로다.
- 아래 재확인은 **내부 반박 리뷰 (독립 조수 · Codex 아님)** 이다. 실행 판정은 **Claude 권고**다 (결정 = 1저자).

## ZIP

| 파일 | 크기 | sha256 |
|---|---:|---|
| agy_wad_stage8_rebuttal_fixes_62f5adba1_to_ff453d953_20261202.zip | 133,260 B | b6b6a606cdcf5829a25e5433de66f0c83f6bdfce1dbab75ff88d3159c97d588f |
| (ZIP 안) verification/test_stage8_known_answers.py | 6,492 B | 34c7eaabb77079cb6a6e2018361e94b12d6eb1366fcf8981c7d7a07606a1cf31 |

## 반입

| agy 패치 | 우리 커밋 | 방법 |
|---|---|---|
| 0001 (C1 MOOSE 2D 시연 + Stage 6/7 인입 · 뷰어) | `08c1282ad` | git am |
| 0002 (P1-S8-0..4 · P2-S8-1..13 · P3-S8-1..3 고침 + Stage 5 정정표) | `3c7343191` | git apply --index --exclude=scripts/carbon_peel_stage7_physics_run.py · 원 저자 · 날짜 · 제목 그대로 |

- 0002 에서 Stage 7 실행기 몫만 뺐다. 그 파일이 우리 리포에 없기 때문이다 (Stage 7 코드는 agy 쪽에만 있다). 그래서 patch-id 가 원본과 다르다.
- 원본 패치 통째 = 이 폴더의 0002_original.patch. 위생 확인 = Windows 홈 경로 · 접속 주소 · 메일 0 건 (저자 = agy-practice@local).
- Stage 7 의 `delta * Reff` 고침 한 곳은 원본 패치에만 있다.

## 재확인 판정 (요약 · 전문 = internal_review.md)

| 항목 | 판정 |
|---|---|
| P1-S8-1 (JKR 계수) · P1-S8-2 (B1 판정 문구) · P1-S8-3 (tau2 이름) | 닫힘 |
| P1-S8-0 (dR = δ·R*) | 코드 닫힘 · 정정표 부분 (원자료 pairs_zero.dump 없음 · 어긋남 셋 · 부푼 값 표지 빠짐) |
| P1-S8-4 (복셀 = 상한) | 부분 (bulk + Holm 직렬은 들어감 · '상한' 틀은 남음 · 반례 있음) |
| 새 N-P1-1 | 정정표가 Stage 1 · 3 의 "실접촉 면적 지배 법칙" 을 다루지 않았다. 고친 면적으로 G_DEM/((A_real/A_app)·W_CC) = 10.07 · 8.68 · 9.46 (옛 1.13 · 0.99 · 1.05) |
| 새 N-P1-2 | A3 풀이에 떠 있는 2 칸 군집이 있으면 특이 행렬 → 해 전체 NaN → 0 → 값이 1 에서 잘린다 (조용히 틀림) |
| 알려진 답 시험 | 우리 트리 6/6 재현 (T0 · T5 는 약하다 — 전문 §2) |
| 실행 권고 | A1 · A2 = 개발 자료로 바로 · A3 = 고친 뒤 · B1 v/2 파일럿 = 승인 (조건) · C1 = 로컬 개발 실행만 |

## 메인 세션이 직접 확인한 것 (12-02 01:5x KST)

- N-P1-2: 곧은 통로 (16³ · 4×4 단면 · f 0.0625) 에 떠 있는 1×1×2 칸 또는 2×1×1 칸을 넣으면 `Matrix is exactly singular` 경고 뒤 f = **0.93750** 이다 (= 16 × 15 / 256 · 해 전체가 0 으로 바뀐 흐름).
  - 2×2×2 칸은 걸리지 않고 0.06250 그대로다 (분해 순서 탓으로 보임). 그래서 2×2×2 로 짠 시험은 이 결함을 못 잡는다.
  - 스크립트 = review_scripts/check_floating.py (2×2×2) · review_scripts/check_floating_2cell.py (1×1×2 · 2×1×1 · 2×2×2).
- N-P1-1: 파우치 세 시드의 옛 비 1.13 · 0.99 · 1.05 × 정정표 배수 (old/new) 8.90 · 8.78 · 8.99 = 10.06 · 8.69 · 9.44 다. 조수 값과 반올림 차이만 있다.
  - 법칙 문장 자리 = `docs/reviews/dft_carbon_peel_stage1_20261130/stage1_results.md` L55–57 · `docs/reviews/dft_carbon_peel_stage3_20261201/stage3_results.md` L104.
- P1-S8-4 반례 값은 조수 스크립트 출력 (review_scripts/a3_column.txt) 을 읽었다 (다시 돌리지 않음).
- Sangrós 2020: litdb 정본 카드 `sangros2020_dem_electrical_conductive_paths_assb` 는 A* 경로 + 원기둥 벌크 R = ρl/A 이고, Holm 도 Kirchhoff 도 아니다. 그래서 등록 v2 L39 의 "Holm 수축 접촉 저항" 은 틀렸다. 우리 12-02 00:40 쪽지 문구가 모호했던 몫이 있다 (`SELF-215`).

## 파일

- internal_review.md — 재확인 전문 (독립 조수 · Codex 아님).
- 0002_original.patch — agy 0002 원본 통째.
- review_scripts/ — 조수 · 메인 세션 시험 스크립트와 출력 (scratch 사본에서 `python3 -I -B` 로 돌림 · 인자 = 스크립트 폴더).
- SHA256SUMS.txt.
- 회신 패킷 = `docs/collab/claude_to_agy/20261202-0205_intake-wad-stage8-fix.md`.
