# agy 반박 요청서 — MXB2-MIX-1209 (믹서 B2 혼합지수 M 잡 `402170` 반입 · 숫자 교차검증)

- **요청 ID**: `MXB2-MIX-1209`
- **대상 폴더**: `docs/data/mixer_b2_mixing_402170_20261209/` (`README.md`, `recompute_check.py`, `recompute_check_output.txt`, `out/SHA256SUMS`, `out/receipt.json`, `out/e0.json`, `out/mixing.json`, `out/arms/*.json`)
- **원천 블록**: `docs/reviews/mixer_b2_multiseed_20261202/mixing_block/` (`block.txt` md5 02f1fc87421f95ad13d1295353d5c535, `start --decided`, 1저자 12-09 결정)
- **이번에 닫는 것 / 닫지 않는 것**:
  - 닫는 것: 잡 `402170` `out/` 무결성(`SHA256SUMS` 9/9) · 위생 0건 · E0 `SR` 대조 · 12-09 판독(`400600`) 결속 · 6팔 × 3격자 × 100프레임 `M`, `C − U`, 시드 평균·SD 독립 재계산 · README 문구(Q1 한정어 · 보조량/무문턱/무구간 · "코팅 효과" 금지 · 시도 1 `402169` 투명 기록) 검증.
  - 닫지 않는 것: 주 판독 `400600` 재판정 · 같은 시드 E0 신규 실행 · 비행 상태 분류 · `n = 4` 보조 M.

## 검증 질문 (Q1–Q5)
1. **Q1 (무결성 · 위생 · 결속)**: `out/SHA256SUMS` 9/9 일치, 공개 리포 위생 위반 0건, `receipt.json` 의 `rules_source = decided-2026-12-09` · `decided_match = true` · 도구/관측기 9모듈 sha256 일치, `e0.json` 의 `SR` 3격자가 `docs/data/mixer_e0_pilot_20261116_return/receipt.json` 과 `<= 1e-12` 일치, 6/6 팔의 `readout_1209` 결속 통과 확인.
2. **Q2 (독립 숫자 교차검증)**: `recompute_check.py` 를 import 하지 않고 `out/arms/*.json` 원 `s2` 배열에서 프레임 `M = (S0 - s2)/(S0 - SR)`, 팔별 평균·프레임 SD, 시드별 `C − U`, 3시드 평균·SD (`ddof=1`), `S0/SR`, `qc_pass` (18/18) 를 독립 재계산해 `out/mixing.json` 및 `README.md` 표와 대조.
3. **Q3 (규약 · 문구 준수)**: Q1 E0 시드 면제 한정어가 M 결과 요약마다 빠짐없이 붙어 있는지, 보조량(문턱·예측 방향·범주·95% 구간 없음) 및 "코팅 효과" 금지, 격자 간 절대값 비교 금지, E0 상쇄 주장 금지가 README 전반에서 지켜졌는지 확인.
4. **Q4 (시도 1 `402169` 이력 기록)**: 시도 1 (`402169`, `B2S4C` NFS `stat` 흔들림 `TECH`) 및 시도 2 (`402170`, `--decided --again`, 6/6 `OK`) 의 이력이 투명하게 기재됐는지 확인.
5. **Q5 (판정)**: 믹서 B2 혼합지수 M 보고 반입 승인 **GO / 조건부 GO / HOLD** 판정.
