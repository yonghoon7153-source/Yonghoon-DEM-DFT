# 우리 트리 재현 — agy 반박 COAT3A0-1206 (12-06)

- 트리 = 작업 가지 `947900d0e` (agy 판정 반입 `559f5b620` 뒤) · 명령 = `python3 -I docs/reviews/agy_coating_stage3a0_evidence_20261206/verify_coating_stage3a0.py` · rc 0 · 1.4 s (CPU).
- 돌리기 전 확인 = 스크립트가 쓰기 · 하위 프로세스 · 네트워크 호출 없음 (읽기 + 리포 모듈 `coating_mpm_impact_pilot` · `suyoung_u6_first_dev` 가져오기만).
- 결과 = 화면 75 줄 · agy 출력 (`../verify_coating_stage3a0_output.txt`) 과 다른 줄 셋 — 모두 `CaseB(C0=ex) 1-xfer dK_tot` 칸 하나의 기계 정밀도 꼴 값 (우리 +6.02e-14 · +8.47e-14 · −4.84e-14 % ↔ agy +8.42e-14 · +9.67e-14 · −6.05e-14 %) · 판정에 쓰는 값 (`E_aff/E_tr0` · `CaseA dE_tr` · `dK_tot` · 되돌이 넘침 · P1-02 지름 · 간극 · P1-03 탈락 비율 등) 은 글자 같음 (`verify_coating_stage3a0_output_ours.txt`).
- ⇒ `COAT3A0-P1-01` · `P1-02` · `P1-03` 반례가 우리 트리에서 그대로 나온다 (끝자리 차 = 부동소수 합 순서 · 환경 차로 추정 · 판정 무관).  판정 · 처분 = 1저자 결정 전 (원장 `C3A0-P101` …).
