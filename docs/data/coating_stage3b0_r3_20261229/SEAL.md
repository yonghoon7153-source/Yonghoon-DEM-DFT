# 코팅 Stage 3B-0 r3 — 보류 그대로 봉인 (2026-12-29 KST)

- **공식 판정 = `3B0_R3_HOLD` (`GATE_FAIL_C`) 그대로** · 다시 채점하지 않는다 · 같은 등록 안에서 시드 · 창 · 문턱을 바꾸지 않는다.
- **표지** — `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2`.  회수 등급 `verified_complete`.
- **밖의 확인 (한 회차)** — Codex `docs/reviews/codex_review_coat3b0r3_hold_20261229.md` · agy `docs/reviews/agy_review_coat3b0r3_hold_20261229.md` (Antigravity 표지).  두 창이 따로 짠 셈으로 같은 판정을 얻었고, 기록의 글 두 자리를 고치면 다시 돌리지 않고 봉인할 수 있다고 했다 → 고침 (대조표 `docs/reviews/rebuttal_compare_coat3b0r3_hold_20261229.md`).
- **누가 정했나** — 1저자가 '한 회차 확인 뒤 봉인으로 간다' 는 요청서를 두 창에 보내고 두 판정을 함께 올림 (12-29).
- **무엇을 닫나** — 2D 코팅 시험판을 여기서 멈춘다.  3B-1 로 넘어가지 않는다.  3D 발사의 승인은 아니다.
- **바꾸려면** — 이 폴더의 회수 자료와 판정을 고치지 않고 새 기록으로 따로 적는다.

## 3D 에서 다시 열 때 먼저 볼 것 (두 창의 말 · 결과 전에 정한다)

1. 활물질과 전해질, 날과 전해질의 접촉도 겉면 사이의 간격으로 정한다 (2D 는 격자점의 자리로 정했다).  전해질끼리만 간격을 재는 것으로는 이번에 수렴하지 않았다.
2. 유지 단계의 하중 흔들림을 줄이는 법이나, 흔들림에 덜 기대는 하중 지표를 미리 정한다 (이번 유지 후반의 폭 = 격자에 따라 2.8 → 14.8 %).
3. 시간 간격을 물리 시간으로 고정한 짝을 가장 고운 격자에도 두고, 배치는 여럿으로 한다 (배치 셋의 차이 최대 31 %).  s404 도 그 시드 집합에 넣는다.

## 봉인한 자료의 지문 (sha256)

| 파일 | 지문 |
|---|---|
| `return_436862/S3B0R3_C18_MU50_DT36H_S404/attempt_1/arm_receipt.json` | `48e947696c264d347b93b5ed521e8ed57316f70b8278262f798c43ca30dc1db9` |
| `return_436862/S3B0R3_C18_MU50_DT36_S404/attempt_1/arm_receipt.json` | `f8e2f3889019030c75d51cd4598c77dfc8ad094692c3340a3dcdf237be4178bc` |
| `return_436862/S3B0R3_C24_MU50_DT24H_S404/attempt_1/arm_receipt.json` | `21db93f24fbbc7c38b0fc9972ce279cc970a6161bb85bd571e033a13df32ba86` |
| `return_436862/S3B0R3_C24_MU50_DT24Q_S404/attempt_1/arm_receipt.json` | `057e52879628679349fdd4883be546068d541977e6b1a0360f027a3804c360ac` |
| `return_436862/S3B0R3_C36_MU50_DT36H_S101/attempt_1/arm_receipt.json` | `3d9808d31b44a524494e9cdd39a4656bf68457d209bcf0b23cb657fec97d20eb` |
| `return_436862/S3B0R3_C36_MU50_DT36H_S202/attempt_1/arm_receipt.json` | `837481da0bf02f1f9ac0cd80414d83d0aa2ef0ceedf5f96a5624a9b7dcedcd94` |
| `return_436862/S3B0R3_C36_MU50_DT36H_S404/attempt_1/arm_receipt.json` | `08dea0315a041db4146ae68da4e24b202246442d1f2b0c7d5503955c97f6baa6` |
| `return_436862/S3B0R3_C36_MU50_DT36Q_S404/attempt_1/arm_receipt.json` | `dd86255bab8d8e6985fa1527a6e4b4a5e080bd049eb28fef8cdf3d2c903e402e` |
| `return_436862/S3B0R3_C48_MU50_DT48H_S404/attempt_1/arm_receipt.json` | `3b5dce52455e282c4c59673b51ec3fb3e7e259117995c4c588824bbe70efe76d` |
| `return_436862/SHA256SUMS.txt` | `a36f8570e421203114844e4d37ea31a3772ab9ae7c8f5dd9ed8073fa7f176a2d` |
| `return_436862/r3_summary.json` | `0bd3b753e89031e18dd21f2863fcf766cb407a93f44188a88789b7f30e14ea24` |
| `recheck_20261229.json` | `a85a8cd5475e553d3f9751b71444de1926d8782363a989a64885225eadafe452` |
