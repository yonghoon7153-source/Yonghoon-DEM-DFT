# Codex 독립 초소형 최종 재확인 요청서 `W1G-PREREG3-1211` — Wave 1G 사전등록 v2.2 잔여 1건 (`W1G-02` `RLIMIT_AS`) 폐쇄 검증

- **요청 ID**: `W1G-PREREG3-1211`
- **작성일**: 2026-12-11
- **리뷰 성격**: **단일 항목 최종 재확인 (`C1–C3`)** — 직전 `W1G-PREREG2-1211` (`CODEX_W1G-PREREG2-1211_review.zip`, `stable patch-id 391d23d7f7dc8e924ff7a3048363ec548994d19f`) 에서 기존 7건 중 **6건 CLOSED(`W1G-01`, `W1G-03..07`)**, 잔여 P2/P3 = 0건, **유일 미종결 P1 = `W1G-02` 유한 `RLIMIT_AS` 잔여량 차감** 1건만 남은 상태에서, v2.2 정정만 확인해 **시험 우선 Wave 1G 도구(`scripts/suyoung_3d_wave1g.py`) 및 비식별 실행 블록 구현 착수(`GO / HOLD`)** 를 판정하라. (실제 GPU 발사 승인 아님.)
- **독립성**: 실무 = AGY 실무 창 (`AGY_HANDOFF-1209_practice_23.zip`) · 반박 = Codex 독립 리뷰 창 (다른 모델 · 독립 환경).
- **바탕 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` afd05b6315a028ad68cbb7a9ecd34b26ff18227c 위에 `AGY_HANDOFF-1209_practice_23.zip` 전 패치(119개 · 기존 리뷰 `26/26` `stable patch-id` 보존)를 적층한 끝 커밋.
- **불변 표지**: `DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `contact_area_role: "diagnostic_only"` (`contact_area_gated: false`) · 신규 GPU 실행 0건 · 원격 접속 0건 · GitHub push 금지.

---

## 1. 단일 항목 재확인 체크리스트 (`C1–C3`)

1. **`C1` (`W1G-02` 잔여 P1 폐쇄 — 유한 `RLIMIT_AS` 잔여량 차감 및 반례 기대값 고정)**:
   - `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md` (v2.2 §2-2) 가 ① 유한 `RLIMIT_AS` 에 대해 `max(0, soft_limit_bytes - current_process_virtual_bytes)` (`/proc/self/status` `VmSize` 차감 · 미조회 시 fail-closed `rc = 2`), ② 유한 Slurm 한도에 대해 `max(0, slurm_limit_bytes - current_process_rss_bytes)` (`VmRSS` 차감), ③ `W1G-PREREG2-1211` 반례(호스트 `80 GiB`, cgroup `64 GiB`, Slurm `64 GiB`, `RLIMIT_AS 50 GiB`, 현재 `VmSize 36 GiB` → 잔여 `14 GiB < 48 GiB` → 배열 할당 전 `rc = 2, status = "REFUSED_INSUFFICIENT_RAM"`) 를 계층 2 필수 인수시험 기대값으로 명시했는지 확인하라.
2. **`C2` (비회귀 · 위생 · 격리)**:
   - 직전 `W1G-PREREG2-1211` 대비 수정 경로는 `preregistration_draft.md` 1파일뿐이며, 기존 종결 6건(`W1G-01`, `W1G-03..07`), 잠긴 생산자 3파일, 동결 `scripts/suyoung_3d_wave1f.py`, 봉인 Wave 1E/1F·코팅 자산, 공유 기록 3종, 위생 0건, 기존 리뷰 `26/26` `stable patch-id` 가 보존됐는지 확인하라.
3. **`C3` (최종 판정)**:
   - 시험 우선 Wave 1G 도구(`scripts/suyoung_3d_wave1g.py`) 및 비식별 실행 블록 구현 착수(`GO / HOLD`)를 판정하라.

---

## 2. 금지 및 산출물 규칙

- **절대 미열람**: `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 트랙 B 12-07 54런 결과.
- **실행 범위**: 읽기 전용 문서·격리 확인만 수행(신규 GPU 실행 금지 · 원격 접속 금지 · 실무 원본 리포 무변경 · GitHub push 금지).
- **인계 ZIP**: `CODEX_W1G-PREREG3-1211_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) — 저장소 밖 폴더에 저장하고 전체 절대 경로·크기·SHA-256·`stable patch-id`·판정 한 줄을 회신한다.
