---
paths:
  - "**/*hit2*"
  - "**/*wsl*"
  - "setup/**"
  - "tools/zn/*_start.sh"
  - "tools/zn/lines/**"
---

# 로컬 컴퓨터 (lab · hit · hit2) — 블록을 쓰기 전에 읽는다

> 블록과 도는 잡을 다루는 규칙은 `.claude/rules/machine-blocks.md` 에 있다 — 같이 읽는다.

- **desktop WSL**: ORCA r2SCAN-3c (SDCP 분자 계열).
  · ⭐ **로컬 Windows 는 둘이다 — 블록을 낼 때 이름을 맞게 쓴다** (사용자 2026-12-01 *'여기서 하는건 hit 아니고 lab이야'* · 내가 lab 을 'hit WSL' 로 불렀다):
    **lab** = `yonghoon71@DESKTOP-IK8J81H` (Windows 사용자 Administrator · 로컬 체크아웃 `$DFT_REPO` · `dftpull` · litdb PDF 는 `~/litdb-api/litdb/inbox` · 바탕화면 '우주 관련' · api-pilots) ·
    **hit** = `bml@DESKTOP-L60RV2M` (Dell Precision 7920 · Windows 사용자 BML · DEM LIGGGHTS · 12-01 WSL 메모리 진단 · GPU 카드 고르는 중 — 12-02 ASUS 5060 Ti 는 높이 120 mm + 위쪽 8 핀이라 7920 (한도 111 mm) 에 안 들어가 취소 · '높이 111 mm 이하 · 전원 단자 끝 (또는 보조 전원 없음)' 카드 문의 중 · 그동안 GPU 일 = ibb 3090 × 3).
    **hit2** = 위 **hit** 과 같은 기계 (12-23 사용자 화면에서 확인 — 컴퓨터 이름이 같다 · 12-08 에 RAM 을 8 GB × 3 → × 12 로 늘렸다 · Xeon Silver 4210R 물리 코어 10): RAM DDR4 96 GB · WSL memory 88 GB (`free -g` 86 · swap 22) · vmIdleTimeout · instanceIdleTimeout = −1 · autoMemoryReclaim = gradual · GPU 없음 → QE run 없음 (검사만) · **ORCA 는 CPU 프로그램이라 여기서 돌린다** (Zn 배터리 · 사용자 12-23 *'cpu 관련해서는 hit2가 비니까 거기서 진행하면 좋을거 같은데'* · `kb/projects/zn_step0_hit2_block_2026_12_23.md`).
     쓰는 규칙 다섯 (알림 그대로): ① 새 작업은 1저자 승인 뒤 ② 직전에 WSL 에서 `free -g` 와 도는 프로세스를 본다 ③ 한 번에 ≈ 80 GB 안 (Windows 몫 8 GB) ④ numpy 가 필요하면 K02 venv (Python 3.14.4 · numpy 2.5.5) 를 고정 경로로 — 기본 python3 에는 numpy 가 없다 · 경로는 1저자에게 받는다 ⑤ 블록은 '판 확인 줄 → 검사 && 발사' · 주소 · 계정 · 홈 경로는 저장소 · ZIP · 쪽지에 쓰지 않는다.
