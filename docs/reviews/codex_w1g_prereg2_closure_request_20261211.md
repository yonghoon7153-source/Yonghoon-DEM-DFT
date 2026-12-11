# Codex 독립 초소형 재확인 요청서 `W1G-PREREG2-1211` — Wave 1G 사전등록 v2.1 `W1G-01..07` 폐쇄 검증

- **요청 ID**: `W1G-PREREG2-1211`
- **작성일**: 2026-12-11
- **리뷰 성격**: **좁은 최종 재확인 (`C1–C5`)** — 직전 `W1G-PREREG-1211` (`CODEX_W1G-PREREG-1211_review.zip`, `stable patch-id c653461c1c05cb357cbb77626f95de5ab24cecbe`) 에서 잠긴 생산자 `10c/12c` 7역할 초기상태·시계·패킹과 2시드 AND 규약이 이미 확인된 상태에서, 보류 사유였던 **차단 P1 2건(`W1G-01`, `W1G-02`)** 및 **비차단 P2 5건(`W1G-03..07`)** 의 사전등록 v2.1 반영만 확인해 **시험 우선 Wave 1G 도구(`scripts/suyoung_3d_wave1g.py`) 및 비식별 실행 블록 구현 착수(`GO / HOLD`)** 를 판정하라. (실제 GPU 발사 승인 아님.)
- **독립성**: 실무 = AGY 실무 창 (`AGY_HANDOFF-1209_practice_22.zip`) · 반박 = Codex 독립 리뷰 창 (다른 모델 · 독립 환경).
- **바탕 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` afd05b6315a028ad68cbb7a9ecd34b26ff18227c 위에 `AGY_HANDOFF-1209_practice_22.zip` 전 패치(116개 · 기존 리뷰 `25/25` `stable patch-id` 보존)를 적층한 끝 커밋.
- **불변 표지**: `DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `contact_area_role: "diagnostic_only"` (`contact_area_gated: false`) · 신규 GPU 실행 0건 · 원격 접속 0건 · GitHub push 금지.

---

## 0. 심사 대상 및 불변 범위

- **유일 수정 대상**: `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md` (v2 → **v2.1**).
- **불변 보존 (0줄 무변경)**: 잠긴 생산자 3파일(`76d0cf3a...` 등), 동결 `scripts/suyoung_3d_wave1f.py` (`5f69e3a2...`), Wave 1E/1F 봉인 자산, 코팅 Stage 3A/3B 자산, 공유 기록 3종(`CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`).

---

## 1. 좁은 최종 재확인 체크리스트 (`C1–C5`)

1. **`C1` (`W1G-01` P1 폐쇄 — 원점 비관통·`C1R` 상태표 · 복합 우선순위 · 2시드 Stage 2 기대값)**:
   - v2.1 §3 상태별 처분표에서 ① 양쪽 수렴·양쪽 비관통 일치(`abs_diff = null`, `MATCH_NON_PERCOLATING`, `C1R = SCIENTIFIC_HOLD_NON_PERCOLATING` → `SCIENTIFIC_HOLD`, `TECH_ERROR` 아님), ② 원점/롤 관통 여부 불일치(`MISMATCH` → `TECH_ERROR`), ③ 임의 `load` FV 미수렴/결손(`TECH_ERROR`), ④ 복합 오류 우선순위(`TECH_ERROR > SCIENTIFIC_HOLD > GO`), ⑤ 2시드 Stage 1 → Stage 2 개시 자격 기대값 표(6경우)가 모순 없이 닫혔는지 확인하라.
2. **`C2` (`W1G-02` P1 폐쇄 — 작업별 `12c` CPU 메모리 하한·단위 및 사전 거부 계약)**:
   - v2.1 §2-2 표에서 행렬 비구성 Jacobi-CG 정정, 압밀 `12c` 하한(`11.218 GB` Co-Area / `≥ 13.641 GB` [`12.704 GiB`] 총 하한 → 필수 `≥ 32 GiB`), 계층 2 `12c` 초기+말기 하한(`19.092 GB` Co-Area / `≥ 24.044 GB` [`22.393 GiB`] 총 하한 → 필수 `≥ 48 GiB`), 실제 최대 RSS `[실측 전 · 미확인]` 명시, `24 GB` 보편 안전 기준 폐기, `min(MemAvailable, cgroup, slurm, RLIMIT_AS)` 기반 할당 전 `rc = 2` (`REFUSED_INSUFFICIENT_RAM`) 거부 계약이 닫혔는지 확인하라.
3. **`C3` (`W1G-03..07` P2 5건 폐쇄 확인)**:
   - `W1G-03`: `G0` 복합 키 유일 행 결속, 기존 `C1R` 이 `8c s101` 소유임을 명시, 실물 `G0` `.npz` 재해싱 및 전용 서명 영수증(`g0_c1r_and_floor_evidence.json`) 결속 + 8c 대입/NPZ 미제공 거부 인수시험 명시.
   - `W1G-04`: `C1R` 원정밀도 `float64` 주 검증(`EXACT_FULL_F64` / `WITHIN_TOL_FULL_F64`)과 영수증 `4dp/5dp` 보조 기록 분리 명시.
   - `W1G-05`: §3-3 CPU 분해를 동일 물리 창·16위상·원 입자 체적 조건의 경로별 조건부 증분 `T(p, v)` + 상호작용용 반대 교차 투영 `T(10, 12)` + 비관통 시 `τ²` 차 `null` 결측으로 정정.
   - `W1G-06`: `8,990,754,488 B = 8.991 GB = 8.373 GiB = 24 GiB 의 34.89%` (필드 할당 하한) 정정 및 `CUDA_VISIBLE_DEVICES` + `--id=<배정_장치>` 직접 조회 가용 VRAM 사전 거부(`12c ≥ 16 GiB`, `10c ≥ 10 GiB`) 명시.
   - `W1G-07`: `max_load_steps = 600,000` 루프 상한 한정 및 `FV maxiter = 5,000` 가압 `load` 한정 + Wave 1F 제하 실측(`4,285 / 4,443`) 및 `UNLOAD_FV_NONCONVERGED_REPORT_ONLY` 분리 명시; 아카이브 멤버명·로그·체크섬 파일명 위생 시험(`P5`) 반영.
4. **`C4` (위생 · 격리 · 비회귀)**:
   - v2.1 문서 CR/BOM/별칭/개인 경로/금지 문구 0건, 기존 리뷰 `25/25` `stable patch-id` 보존, 잠긴 생산자·동결 1F 평가기·Wave 1E/1F 봉인 자료·코팅 자산·공유 기록 3종 0줄 무변경 확인.
5. **`C5` (최종 판정)**:
   - 시험 우선 Wave 1G 도구(`scripts/suyoung_3d_wave1g.py`) 및 비식별 실행 블록 구현 착수(`GO / HOLD`)를 판정하라.

---

## 2. 금지 및 산출물 규칙

- **절대 미열람**: `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 트랙 B 12-07 54런 결과.
- **실행 범위**: 읽기 전용 문서·격리·정적 확인만 수행(신규 GPU 실행 금지 · 원격 접속 금지 · 실무 원본 리포 무변경 · GitHub push 금지).
- **인계 ZIP**: `CODEX_W1G-PREREG2-1211_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) — 저장소 밖 폴더에 저장하고 전체 절대 경로·크기·SHA-256·`stable patch-id`·판정 한 줄을 회신한다.
