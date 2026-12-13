# Codex 독립 초소형 최종 종결 리뷰 요청서 — `COAT3B0-R2IMPL5-1213` (Stage 3B-0 r2 유일 잔여 P1 `RI-02` 및 비차단 P2 `I4-N01` 최종 마감 재검증)

- **요청일**: 2026-12-13 · **요청 대상**: Codex 독립 반박 창 (로컬 클린 클론 반입 검증)
- **선행 독립 리뷰 반입**: `CODEX_COAT3B0-R2IMPL4-1213` (**래퍼·평가기 HOLD / 비식별 실행 블록 HOLD**, 원 9/10 CLOSED [`RI-01, 03, 04, 05, 06, 07, 08, 09, 10`], 유일 잔여 P1 = `1` [`RI-02`] + 추가 비차단 P2 = `1` [`I4-N01`], 커밋 `#164` ddbf8a43abaa991c804fe29fd03aebb366e3f114, stable patch-id 930972f136389bdc3ad605d1a0df769603a6132e 보존 · 누적 `39 / 39` 독립 리뷰)
- **고정 범위 라벨**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `"S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정"` · `posthoc_amendment: true` · `amendment_id: "G3B0-R2-C1"`
- **시험 우선 커밋 순서**:
  - **`#165` (55858c85d42aaf5bc46cdefdebafd1c098405d3f)**: 시험 먼저 적색 커밋 (`scripts/test_coating_mpm_stage3b_r2.py` df5ba6c5e3fec0a5222330636c6e4405474e9ceef32653d376ab002314b0d518 — `test_11_R2IMPL4_RI02_window_consistency_and_I4N01_marker` 추가, 구현 전 `RI-02` 상향 변조 수용 적색 실패 확인).
  - **`#166` (222c6fec95f6915fa0cb06b73a1434068b21ec5e)**: 구현 녹색 커밋 (`scripts/coating_mpm_stage3b_r2.py` ab689901ba368029b46a0361c4f23953e4b2e87e43859efc3e6432331de84c33, `docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh` dab8e83a41c2ddb799b474db1870f36ff2d7f0421fe5e61d530a4ad90ae225a1, `s3b0_r2_block.txt` 9a746180c44c377a686fdcbe58edde2209f383a017a79ddf8d26769fb39b2476, 내장 MD5 `6983d65a5343dbab38db7287605a16f6` — `#165` 이후 시험 파일 0바이트 무변경, 신규 **11/11 PASS** + 기존 코팅 10모듈 **94/94 PASS** = **105/105 PASS**, `-W default` 경고 0건).
- **판정 대상 (분리 판정)**:
  1. **Stage 3B-0 r2 래퍼·평가기 (`scripts/coating_mpm_stage3b_r2.py`) 동결 및 본 발사 준비 (`GO` / `HOLD`)**.
  2. **Stage 3B-0 r2 비식별 실행 블록 (`docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh` · `s3b0_r2_block.txt`) 동결 및 본 발사 준비 (`GO` / `HOLD`)**.
  - *(신규 7원판 생산 본 발사 및 원격 접속은 본 리뷰 양면 `GO` + 1저자 별도 발사 승인 + DFT 통지 확인 후 대상 · 생산 실행 0건 · 원격 접속 0건.)*

---

## 1. 0바이트 무변경 잠금 자산

다음 자산은 모두 **0바이트 무변경**이다:
- `scripts/coating_mpm_stage3a.py` (4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2)
- `scripts/coating_mpm_stage3b.py` (b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31)
- `scripts/test_coating_mpm_stage3b.py` (d5420c356c7d8ba2b2ca12486859e7069b6ae4c6d32b31ca3b889e89c8b896e6)
- `docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md` (43fbf80ab94186aa9c76ae979e6153e4156df042d5776785837d897fd39b450c)
- `docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md` (`v3.2`, 7e206f0ce83c2dc5d63b290049a7ef45b97447f1b9b7abec783a1a2f153f35b1)
- 부분 A 봉인 11파일(`docs/data/coating_stage3b0_20261213/`, `3B0_HOLD` 영구 보존), 봉인 데이터 3트리, 상류 7핀, Wave 1F/1G 자산, 공유 기록 3종(`CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`).

---

## 2. 최종 2건(`RI-02` · `I4-N01`) 마감 요약 및 독립 재확인 항목 (`F1`–`F4`)

1. **`F1` (`RI-02` [P1] — PINCH 인접 3창 필요조건 및 `k == 1` 정확 대조)**:
   - `_verify_arm_spec_and_ledger_r2` 에 완결 PINCH (`T_pinch >= 2 W_C309`) 의 두 인접 창 쌍 필요조건 `0.5 * M(W/2) <= M(W) <= M(W/2)` 및 `0.5 * M(W) <= M(2W) <= M(W)` (기존 상대 여유 `1e-10` 및 0-일관성 보존) 을 추가하고, `pn_k == 1` (`dt <= W/2`) 일 때 `M(w) == J / (S * w)` 직접 대조를 추가(수렴 문턱 5% · 장부 `1e-12` · `I_pinch` 비관문 지위 불변).
   - 직전 `bands.py` (`peak=1.0, 1.2` 상향 변조 전부 캐시 거부·`3B0_R2_HOLD`·후속 진입 0회·번들 `rc=2`), `bounds.py` (`42/42` 대조·`126/126` 초과 거부·`k=1,625` 하향 변조 차단), `bound_export.py` (하향 변조 번들 `rc=2`), `pinch_lower.py` (중앙 펄스 하향 차단), `sparse.py`·`dwell.py`·`window.py` 를 재실행해 `RI-02` 완전 폐쇄를 확인하라.
2. **`F2` (`I4-N01` [P2] — 원문 3바이트 `"OK\n"` 건식 측정 표지 대조)**:
   - `s3b0_r2_run.sh` 에서 `tr -d '[:space:]'` 기반 표지 파싱을 제거하고 정확한 3바이트 단일 행 `"OK\n"` 원문 대조(`wc -c = 3` 및 `awk 'NR==1 && $0=="OK"'`)로 교체해 `"O K\n"`, `"O\nK\n"`, `"OK"`, `"OK\r\n"`, `" OK\n"`, `"OK\n\n"` 등 모든 손상 표지를 차단(`rc=2`, 제출 0회).
   - 직전 `current_block.py` (`55/55` required + `12/12` adversarial + `1/1` observation + **5/5 marker** 전부 `rc=2` 통과) 및 `block_e3.py` (`link`/`export_check`/`rollback`/`block_plus`) 를 재실행하라.
3. **`F3` (시험 우선 커밋 순서 · 공식 105/105 비회귀)**:
   - `#165` 적색 실패 재현 → `#166` 시험 파일 무변경 상태에서 `scripts/test_coating_mpm_stage3b_r2.py` **11/11 PASS** + 기존 코팅 10모듈 **94/94 PASS** = **105/105 PASS** (`-W default`, 경고 0건) 를 확인하라.
4. **`F4` (잠금 무변경 · 위생 0건 · 분리 최종 판정)**:
   - 모든 잠금 자산·부분 A 봉인 11파일·공유 기록 3종 0바이트 무변경, `SYNC_OK`, 21/21 핀, 위생 0건 확인 후 **래퍼·평가기** 와 **비식별 실행 블록** 에 대해 각각 `GO` / `HOLD` 를 판정하라.
   - 절대 금지: 실무 원본 리포 직접 수정 금지, 원격 접속 금지, 신규 7원판 생산 본 런 금지, `git push` 금지, `Rint σ` / `W_ad` 23런 ③ 판정 / 트랙 B 12-07 54런 결과 미열람.
   - 산출물: `CODEX_COAT3B0-R2IMPL5-1213_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) 을 저장소 밖 폴더에 저장하고 전체 절대 경로 · 크기 · SHA-256 · stable patch-id · 분리 판정 한 줄을 회신할 것.
