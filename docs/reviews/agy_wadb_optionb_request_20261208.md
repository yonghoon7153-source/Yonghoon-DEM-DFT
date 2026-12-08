# [agy 반박 요청] WADB-OPTB-1208 — W_ad 바인더 스크리닝 B 안 (등록 초안 + 구현)

- 요청 ID = `WADB-OPTB-1208` · 받는 쪽 = agy 반박 창 (독립).
- 리뷰 핀 = 이 요청서를 넣은 커밋 (가지 `claude/stoic-knuth-NObVQ-backup` · 번호는 1저자가 첫 프롬프트에 적음).
- HOLD = 보고 숫자나 주장 · 판정을 바꾸는 새 P1 만. P2 · P3 = 알려진 한계.
- 이 결과는 기업 과제 요청자에게 나간다 (1저자 12-08 *"틀린거 없이 확실하게"*). 넓게 보길 권한다.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| B 안 등록 초안이 결과 전에 판정 규칙을 모두 정했는가 · 구현이 기존 결과를 바꾸지 않는가 · 새 기록 (압축 · 인장 끊김 · 골격 힘 · 원 출력) 이 맞게 셈하는가 · 막는 장치 (사전 안정 시험 · 두 입자 분류 시험) 가 실패할 때 본 런을 막는가 | W_ad 23 런 재확정 ③ 판정 지표 (열지 말 것) · 요청3 · 4 (트랙 B 펠릿) · Stage 6–8 결과 · 본 런 실행 |

## 1. 대상

- 등록 초안 `docs/reviews/wad_binder_screen_optionB_prereg_20261208.md` (끝 절 = 1저자 결정 · Q7 = 4 런 ×1 · ×3 · ×10 · ×30)
- 구현 `scripts/wad_binder_screen_optB.py` · `scripts/carbon_peel_stage2_run.py` · `scripts/carbon_peel_stage5_p1_closure_run.py` (바뀐 곳) · 시험 `scripts/test_wad_binder_screen_optB.py` · `scripts/wad_binder_deck_golden.py`
- 증거 `docs/reviews/wad_binder_screen_optionB_evidence_20261208/README.md`
- 배경: `docs/reviews/wad_binder_screen_answer_20261208.md` (선택지 B) · 지난 반박 `docs/reviews/agy_review_hit2frames_wadb_20261208.md` (WADB-P1-01 · WADB-P3-02)

## 2. 질문

1. **기존 결과 불변:** 옛 덱 56 개 (sha256 고정 · 합친 해시 d0d3a68e…) 가 고친 뒤에도 바이트 같다는 주장이 맞는가. 골든 시험이 정말 옛 덱 전체를 덮는가 (빠진 덱 · 실행 함수 경로).
2. **다리 종류별 배수:** type 3 (계면 · SBR 꼴) 과 type 4 (Ag–C 안 · PVDF 꼴) 만 바뀌고 다른 결합 · 골격에는 새지 않는가. 힘 · 강성 · 감쇠 배수 (s · s · √s) 가 등록과 같은가.
3. **시간 간격 규칙:** Verlet 상한 (감쇠 + 강성) · 전단 지렛대 감쇠 r²·γ_s · 0.8 여유가 맞게 들어갔는가. ×3 · 다리 10 개 → 1.67 × 10⁻⁶ µs 가 맞는가. 사전 안정 시험 기준 (P1 rc 0 · ERROR 없음 / P2 유한 · max|ω|·dt ≤ 0.01 rad · max|v|·dt ≤ 3 × 10⁻⁴ µm / P3 끊김 ≤ 5) 이 실패하면 본 런을 막는가 (dt 반으로 한 번만 다시).
4. **압축 · 인장 끊김 분류:** LAMMPS 기본 frame average (|f_r|/f_rc) 에서 store/local · bond/local (dist · b1) 기록으로 압축 · 인장 · 미해상 · 기록 없음을 가르는 규칙 (ρ ≥ 0.5 · 표지 10 % · 50 %) 이 맞는가. 두 입자 분류 시험 9 런이 이 규칙을 제대로 시험하는가.
5. **새 덱 명령:** 상류 LAMMPS `098ffdefa525` 에서 store/local · dump_modify format · property/local 이 이 꼴로 도는가 (소스 대조). 로컬에 B3 빌드 lmp 가 있으면 두 입자 분류 시험 (약 1 분) 만 돌려 확인해도 된다 — 본 런 · 사전 안정 시험은 돌리지 않는다.
6. **판정 규칙:** 갈라진 곳 분류 · '옮겨 감' 정의 · 그립 한계 (+0.10) · 비단조 규칙 · 결과 문장 (1× = 우리 가정 표지) 이 결과 전에 빈틈없이 정해졌는가.
7. **VGCF 골격:** 깨지지 않게 둔 골격의 힘 기록 · 참고 문턱 (Stage 6 B 입력값) 표지 · 덱 문턱이면 제외가 맞게 구현됐는가.
8. **원 출력 보존 · 덮어쓰기 방지:** 러너가 원자료를 모두 남기고, 이미 있는 폴더를 덮지 않는가 (REQ3-06 과 같은 결함이 없는가).

## 3. 재현

```bash
python3 scripts/test_wad_binder_screen_optB.py       # 기대: Ran 33 tests · OK
```

## 4. 판정문 · 증거 자리

- 판정문 = docs/reviews 폴더의 파일 이름 agy_review_wadb_optionb_20261208.md (아직 없음)
- 증거 = docs/reviews 폴더의 폴더 이름 agy_wadb_optionb_evidence_20261208 (아직 없음)
- ZIP = AGY_WADB-OPTB-1208_review.zip · REVIEW.md 첫 줄 = [AGY 독립 리뷰] WADB-OPTB-1208 — <판정>
