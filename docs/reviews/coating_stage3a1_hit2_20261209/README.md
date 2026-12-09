# 코팅 2D MPM Stage 3A-1 (11팔 · `GS-1(1b)` `legacy_node` `MU50`) — `hit2` 실행 블록

- **전제 승인**: `COAT3A1-IMPL2-1209` (`GO` · `P1 = 0` · `docs/reviews/agy_review_coat3a1_impl2_20261209.md`) + `P2-01..02` · `P3-01..02` 소보강 완료(`43/43 OK`, 경고 `0`, `afd05b631` `W_ad=0` 비트 일치 유지).
- **발사 전 필수 조건 (2 가지 모두 충족 뒤 1저자 직접 실행)**:
  1. **1저자 발사 GO** (`--confirm-first-author-go`)
  2. **DFT 쪽 사전 알림** (`--confirm-dft-notified`)
- **`hit2` 12-08 운용 규칙 준수**:
  - 하드웨어: CPU 20 · GPU 없음 · 96 GB RAM · WSL 한도 88 GB (Windows 몫 8 GB 확보 · 사용 상한 ≤ 80 GB).
  - 기본 설정: `WORKERS=6` (상한 10), `LIMIT_S=21600`, 스레드 환경변수 6종 전부 `=1`, 예상 RAM `< 4 GB`, 예상 벽시간 `≈ 1.5–2.5 h` [추정].
  - 파이썬 venv 경로(`PY_VENV`)는 1저자가 실행 시 환경변수로 직접 지정하며(기본 `python3` 는 `numpy` 없음), 리포와 블록에는 어떤 계정·주소·홈 경로도 넣지 않는다.

## 실행 순서 ("판 확인 → 검사 && 발사")

1. 로컬(WSL)에서 18개 핀 코드 묶음 생성:
   ```bash
   python3 scripts/make_coating_stage3a1_hit2_block.py --make-code-tgz ~/stage3a1_code.tgz
   ```
2. `stage3a1_code.tgz` 와 `hit2_block.txt` 를 `hit2` 로 옮긴 뒤 `~/coating_stage3a1_hit2_20261209/code` 에 풀고 md5 대조 + 사전 점검 (`check` 는 발사하지 않음):
   ```bash
   mkdir -p ~/coating_stage3a1_hit2_20261209/code
   tar -xzf ~/stage3a1_code.tgz -C ~/coating_stage3a1_hit2_20261209/code
   PY_VENV=<1저자_venv_python> bash ~/hit2_block_s3a1.txt
   ```
3. `CHECK_OK` 확인 · 1저자 발사 GO · DFT 사전 알림 뒤 **검사 && 발사**:
   ```bash
   PY_VENV=<1저자_venv_python> bash ~/coating_stage3a1_hit2_20261209/s3a1_hit2.sh check && \
   PY_VENV=<1저자_venv_python> bash ~/coating_stage3a1_hit2_20261209/s3a1_hit2.sh start --confirm-first-author-go --confirm-dft-notified
   ```
4. 감시 및 완료 뒤 영수증 묶음(`stage3a1_receipt.tgz`, 개인/경로/로그 제외):
   ```bash
   watch -n 30 'bash ~/coating_stage3a1_hit2_20261209/s3a1_hit2.sh status'
   PY_VENV=<1저자_venv_python> bash ~/coating_stage3a1_hit2_20261209/s3a1_hit2.sh bundle
   ```
