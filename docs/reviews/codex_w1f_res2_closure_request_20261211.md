# Codex 독립 초소형 최종 재확인 요청서 `W1F-RES2-1211` — Wave 1F (`job 402802`) 보고서 포함 봉인 `W1F-01..07` 폐쇄 검증

- **요청 ID**: `W1F-RES2-1211`
- **작성일**: 2026-12-11
- **리뷰 성격**: **좁은 최종 재확인 (`C1–C5`)** — 직전 `W1F-RES-1211` (`CODEX_W1F-RES-1211_review.zip`, `stable patch-id 5a350775e5382477499846820844ee2f067b9e8f`) 에서 **공식 3관문 판정 JSON 3종과 9팔 원시 영수증이 이미 100% 재현 완료**된 상태에서, 보류 사유였던 문서 P1 2건(`W1F-01`, `W1F-02`)과 비차단 P2/P3 5건(`W1F-03..07`)의 정정 및 체크섬 갱신(`14e54b960`)만 확인해 보고서 포함 봉인 확정(`GO / HOLD`)을 판정하라.
- **독립성**: 실무 = AGY 실무 창 (`AGY_HANDOFF-1209_practice_20.zip`) · 반박 = Codex 독립 리뷰 창 (다른 모델 · 독립 환경).
- **바탕 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` afd05b6315a028ad68cbb7a9ecd34b26ff18227c 위에 `AGY_HANDOFF-1209_practice_20.zip` 전 패치(109개 · 기존 리뷰 `23/23` `stable patch-id` 보존)를 적층한 끝 커밋.
- **불변 표지**: `DEVELOPMENT_DATA_ONLY / WAVE1F_M3_8C_ROUTE_II_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `contact_area_role: diagnostic_only` (`contact_area_gated: false`) · 신규 GPU 실행 0건 · 원격 접속 0건 · GitHub push 금지.

---

## 0. 직전 `W1F-RES-1211` 대비 변경 범위 (`14e54b960` — 문서 2파일 + 체크섬 1파일만 변경)

- **바이트 불변 보존**:
  - `docs/data/suyoung_3d_wave1f_20261211/return_402802/` 원시 회수 트리 **42/42 파일 0바이트 무변경**.
  - 공식 3관문 판정 JSON (`eval_w1f_qs.json`, `eval_w1f_grid_shift.json`, `eval_w1f_seeds.json`) 및 진단 JSON 5종 (`tau2_geom16_all8.json`, `layer2_coverage_interface_all8.json`, `analyze_state_rgb_12cases.json`, `arm0_gpu_bitcheck_vs_w1e.json`, `arm8_mu00_and_q2_lid_diag.json`) **8/8 파일 0바이트 무변경**.
  - 잠긴 생산자 3파일(`76d0cf3a...` 등), 동결 평가기 `scripts/suyoung_3d_wave1f.py` (`5f69e3a2...`), Wave 1E 자산, 코팅 Stage 3A/3B 자산, 공유 기록 3종(`CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`) 전부 0줄 무변경.
- **정정된 3파일**:
  1. `docs/data/suyoung_3d_wave1f_20261211/README.md`: `W1F-01..07` 전원 반영.
  2. `docs/data/suyoung_3d_wave1f_20261211/npz_external_manifest.json`: `W1F-07` 3행 크기 표기 정정 (`2,238,172,372 B; ~2.24 GB / 2.08 GiB total`).
  3. `docs/data/suyoung_3d_wave1f_20261211/SHA256SUMS.txt`: 위 2파일 해시만 갱신(나머지 **50/52** 항목 바이트 동일 · 자기 자신 제외 · LF · POSIX 정렬).

---

## 1. 좁은 최종 재확인 체크리스트 (`C1–C5`)

1. **`C1` (`W1F-01` P1 폐쇄 — §1 문턱 4곳 정정 & `8c→10c` 10% 유지)**:
   - `README.md` §1 표 14–15행이 사전등록 `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md` §3-1 (132–135행) 및 동결 평가기와 1:1 일치하는지 확인:
     - `EVAL_W1F_QS`: `|ΔΦ| < 0.01`, `|Δf_AM| < 0.05`, `rel_τ²_geom16 < 5%`, 등록 비교쌍 압력 동등성 `< 10%`.
     - `EVAL_W1F_GRID_SHIFT` 시프트(`8c↔shxy`): `|ΔΦ| < 0.005`, `|Δf_AM| < 0.03`, `rel_τ²_geom16 < 5%`.
     - `EVAL_W1F_GRID_SHIFT` 세분화(`8c↔10c`): `|ΔΦ| < 0.01`, `|Δf_AM| < 0.05`, `rel_τ²_geom16 < 10%` 유지 (`11.711% ≥ 10.0%` → `SCIENTIFIC_HOLD`).
2. **`C2` (`W1F-02` P1 폐쇄 — §3-4 Q2 스파이크 결론 정정)**:
   - `README.md` §3-4 결론 문장이 원시 궤적 및 §3-4 표와 일치하는지 확인: 본 팔 8개의 `≥ 8 MPa` 양의 압력 증가 사건 = **래치 전(`Stage 1`) 1건**(팔 ⑧ `μ=0.00`, `140,100→140,400` 걸음 `0.19002→0.19830 GPa`, `+8.28 MPa`; `μ=0.25` 7팔 0건) · **래치 직후 12프레임 과도 구간 13건**(팔별 `0–3`건) · **Stage 2 정상 구간 0건(`0/8` 팔)**.
3. **`C3` (`W1F-03..07` 비차단 정정·한정 확인)**:
   - `W1F-03`: 단일 수평 위상 시프트 한정(`z_alignment_tested = false`, 완전 편향 제거 일반화 금지), 등록 바닥 허용치(`≥ 바닥면 − 0.6 dx`) 위반 `0/8` 및 SE 음수 최솟값(`−0.4609 ~ −0.2881 dx`) 명시, 단일 시드 3격자 수렴 비보증 및 후속 사전등록 요건 명시.
   - `W1F-04`: 등록 비교쌍 압력 동등성 최대 `2.997%` 한정(미등록 ②–⑥ `3.233%` 주석) 및 QS 최대 `KE/W_ext` 부등식 `≤ 0.000253` 정정.
   - `W1F-05`: 사전등록 §5-2 보고 전용 미수록 항목(강체 대리 피복 · 계면/피복 16-위상 CV · 등가접촉반경 분포) 명시.
   - `W1F-06`: 원 봉인본(`return_402802/`) 해시 보존 및 클러스터 짧은 별칭 잔존 범위(23파일 31회 · 파일명 1곳)와 공개 사본 배포 시 비식별 처리 원칙 명시(수정본 `README.md`·`npz_external_manifest.json` 신규 별칭 유입 0건).
   - `W1F-07`: `README.md` 4행 사전등록 실경로(`suyoung_3d_wave1f_m3_qual_20261209/preregistration.md`) 및 `npz_external_manifest.json` 3행 크기 표기(`2,238,172,372 B; ~2.24 GB / 2.08 GiB total`) 일치.
4. **`C4` (무변경 보존 · 체크섬 · `readme.py` 비회귀)**:
   - `docs/data/suyoung_3d_wave1f_20261211/SHA256SUMS.txt` **52/52** `sha256sum -c` 통과, 직전 봉인(`ecbeedd09`) 대비 50/52 파일 바이트 불변, `docs/reviews/codex_w1f_res_evidence_20261211/readme.py` 재실행 통과, 공유 기록 3종·잠긴 생산자·동결 평가기·외부 아카이브 경계(`[미확인 · 외부 아카이브]`) 불변.
5. **`C5` (최종 판정)**:
   - `docs/data/suyoung_3d_wave1f_20261211/` 보고서 포함 봉인 확정(`GO / HOLD`)을 판정하라 (후속 계산 승인은 본 리뷰 범위 밖).

---

## 2. 금지 및 산출물 규칙

- **절대 미열람**: `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 트랙 B 12-07 54런 결과.
- **실행 범위**: 읽기 전용 문서·체크섬·비회귀 검증만 수행(신규 GPU 실행 금지 · 원격 접속 금지 · 실무 원본 리포 무변경 · GitHub push 금지).
- **인계 ZIP**: `CODEX_W1F-RES2-1211_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) — 저장소 밖 폴더에 저장하고 전체 절대 경로·크기·SHA-256·`stable patch-id`·판정 한 줄을 회신한다.
