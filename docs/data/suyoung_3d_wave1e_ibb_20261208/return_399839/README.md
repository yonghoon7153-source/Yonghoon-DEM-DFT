# Wave 1E 회수 (잡 399839 · 12-08 · 개발 자료 · GPU 첫 실행)

- 1저자가 ibb 에서 받은 w1e_ibb_jsons_399839.tgz (sha256 7cf0372c7c135d5a919889b66c8a8e6fff6931f03b1af2ce9e6ef049d90113cb = collect 화면과 같음 · 49 항목 · 경로 탈출 · 링크 0 · 홈 경로 · 계정 글자 0) 를 그대로 풀었다.  npz 는 없다 (① ② ③ ④ = 따로 받음 · ⑤–⑧ = ibb 에 둠).
- 러너: done 8/8 · 영수증 8/8 · ALL_RECEIPTS · WAVE1E_RUNNER_RC=0 · rc 0 = 7 · rc 1 = ⑦ `w1e_m3_mu25_v0025_6c_s101` (AM_3WAY_INCOMPLETE · 보고 전용 팔).
- 평가 = 결과 열기 전에 커밋한 등록 평가기 (`scripts/suyoung_3d_wave1e.py` · `b8ce53269` · `dc837a569`) 의 `EVAL_W1E_ALL` (영수증 JSON 여덟) → eval_all_399839.json · 종료 코드 1 = HOLD 가 있다는 뜻 (기술 오류 아님).  ⬜ 팔별 `VERIFY_WAVE1E_ARM` (JSON + npz) = npz ①–④ 받은 뒤.
- ✅ **공식 기록 (1저자 12-08 밤 *"권고대로 ㅇㅇ"*)** = 등록 평가기 출력대로 — 세 관문 SCIENTIFIC_HOLD · 기술 오류 0 · 3D GO 아님 · VERIFY 4/4 (아래 절).

| 관문 | 결과 | 사유 (평가기 출력 그대로) |
|---|---|---|
| 팔 묶음 | 여덟 다 있음 · 빠짐 · 중복 · 기술 사유 0 | — |
| EVAL_W1E_QS (① ↔ ② 판 속도 절반) | SCIENTIFIC_HOLD (역학 GO · 수송 HOLD) | rel_tau2 = 0.07167 ≥ 0.05 · dφ 0.00281 · dF_AM 0.0036 · AM 운동에너지 4.19 배 감소 (속도 지수 2.07) |
| EVAL_W1E_GRID_SHIFT (8c → 10c · 8c 반 칸 이동) | SCIENTIFIC_HOLD (역학 GO · 수송 HOLD) | shift_rel_tau2 = 0.05971 ≥ 0.05 · grid rel_tau2 0.09554 · 보고 전용 6c → 8c → 10c: φ 증분 0.01307 → 0.00712 (R 1.84) |
| EVAL_W1E_SEEDS (① ⑤ ⑥) | SCIENTIFIC_HOLD (역학 HOLD · 수송 GO) | 아래판 도달 압력 s101 0.31248 ↔ s202 0.27227 (상대 0.134) · ↔ s303 0.27267 (0.133) ≥ 0.10 |
| 보고 전용 μ 0 ↔ μ 0.25 (⑧ ↔ ①) | 보고만 | dφ +0.0115 · dF_AM −0.0391 · τ² 5.99 ↔ 7.32 (−18 %) |
| 보고 전용 6c (⑦) | RECONTACT_ONLY_INCOMPLETE (규칙 (나) 가 받는 꼴 · 탈압 쪽 UNLOAD_RECONTACT_HOLD) | 관문에 안 들어감 |

- 표지: physics_result false · stage3_go false · three_dimensional_go false · "개발 자료 · GPU 첫 실행".

## 팔별 VERIFY (JSON + npz · 12-08 밤)

- npz ① ② ③ ④ 를 1저자가 올림 · sha256 = collect 화면과 넷 다 같음 (① 7b2191348798… · ② bec1b5da9c09… · ③ 30dfead2e1a7… · ④ f851e98c44df…) · npz 는 리포 밖 (266–521 MB).
- `VERIFY_WAVE1E_ARM` 넷 = verified true · completion PASS · rc 0 (출력 = verify/ 폴더) → 기술 대조 통과 · 위 관문 결과 그대로.
