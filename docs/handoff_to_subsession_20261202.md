# 본 세션 → 서브 세션 인계 (2026-12-02 · 1저자 결정)

1저자 12-02: *"Push 다한다음에 여기 토큰없어서 다른 대시보드로 가서 진행할려고 할태니까 여기서 하던것들 잘 적고 나중에 돌아올때 충돌없이 머지할 수 있도록 zip이랑 프롬프트 줘봐"*.

- 붙여 넣을 프롬프트 = 1저자에게 채팅으로 드렸다 (서버 주소 · 포트 · 계정이 들어 있어 리포에 쓰지 않는다).
- 묶음 ZIP (1저자 보관) = 이 문서 사본 · git bundle (`4f9e9982e`..이 인계 커밋) · 상태 메모 · sha256 목록.

## 1. 가지 지도

| 가지 | 지금 | 규칙 |
|---|---|---|
| `claude/stoic-knuth-NObVQ` (본 가지 · stoic) | **`4f9e9982e` 에서 동결** (12-02 게이트 세 조각 148/0 · 14/0 · 50/0 통과 뒤 push) | 복귀 전까지 push 금지 · push 직전마다 origin stoic = `4f9e9982e` 확인 |
| `claude/stoic-knuth-NObVQ-backup` | `6e32b62df` (위임 쪽지 · 로컬 GPU 스킬) 위 **이 인계 커밋** | 서브 세션은 쓰지 않는다 (읽기만) |
| 서브 세션 작업 가지 | 그 세션에 지정된 가지 (예: `claude/sdcp-dem-manuscript-si-pqwtv8`) | 시작 때 이 인계 커밋으로 fast-forward · 한 줄 이력 · rebase · force · merge 커밋 없음 |
| `claude/rint2-seal-20261118` (봉인) | 그대로 | push 금지 |
| `claude/friendly-meitner-lldvar` (litdb 정본) | 그대로 | litdb 카드만 |

- 밤 게이트 예약 작업 (본 세션에 묶인 02:47 KST) = **12-02 꺼 둠** (동결한 본 가지를 움직이지 않게 · 토큰 없는 세션에서 돌다 끊기지 않게) → 복귀 때 다시 켠다.
- 서브 세션 시작: `git fetch origin claude/stoic-knuth-NObVQ claude/stoic-knuth-NObVQ-backup claude/rint2-seal-20261118 claude/friendly-meitner-lldvar` → 지정 가지에서 `git merge --ff-only origin/claude/stoic-knuth-NObVQ-backup`.

## 2. 커밋 · 게이트 (A안 그대로)

- 커밋마다 빠른 점검 넷 (`python3 scripts/check_fingerprint_pins.py` · `python3 scripts/check_doc_refs.py --quiet` · `python3 scripts/check_review_findings.py` · `python3 scripts/check_review_findings.py --ban-sweep`) → 작업 가지에 바로 push (작업 가지 = 백업 역할).
- 게이트 = 212 단계 세 조각 (`CHECK_ALL_RANGE=1-148` · `149-162` · `163-212`) · 같은 HEAD · 깨끗한 트리 · Bash `run_in_background` + `timeout` 7200000 · 하루 한 번 묶어서 · **복귀 전 마지막 커밋에서 반드시 세 조각 실패 0**.
- 컨테이너 재시작 뒤 첫 일 = `bash scripts/setup_kgy_py38.sh` · `python3 -m pip install -r webapp/requirements.txt "pandas==2.3.3" pytz` · 가지 넷 fetch.

## 3. 넘긴 일 (12-02 편성 · CLAUDE.md ★ 12-02 줄)

| 누구 | 일 | 쪽지 |
|---|---|---|
| Codex 실무 | Rint ② R 운영 (kgy · 시도 25 `P1_c1_R_j0` 12-02 01:38 발사 · 끝 ≈ 17–18 KST [추정] · 대기 5 = `P0_c1_R_j_lo` → `P1_c1_R_j_lo` → `P1_c0_R_j_hi` → `P0_c1_R_j_hi` → `P1_c1_R_j_hi`) · kgy 이어 돌리기 래퍼 · `RFIG-P201`–`P203` · AVI 도구 | `docs/collab/claude_to_codex/20261202-0040_claude-ops-to-codex-cross-review.md` |
| agy 실무 | 비 Rint 전부 + 용훈 포메이션 12-02 Q1–Q7 | `docs/collab/claude_to_agy/20261202-0040_arrangement-1202-cross-review.md` |
| 반박 | Codex 실무 → agy 반박 · agy 실무 → Codex 반박 · Claude 원고 초안 → 둘 다 같은 요청서 | 위 두 쪽지 |

- 두 앱의 바탕 = `4f9e9982e` · 결과 ZIP = 1저자가 **지금 작업 가지를 쥔 Claude 세션 (= 서브 세션)** 에 올려 "반입" → `cherry-pick -x` (patch-id 대조) → 대응표 쪽지.  파일 주인 = Codex 쪽지 머리 (Codex 실무만 `docs/data/rint2_r_ops_20261121/README.md` · `scripts/rint2_current_density_figure.py` · `docs/avi/tools/` 를 고친다).

## 4. 서브 세션 할 일 (차례)

1. 시작 점검 (§1 · §2) · 빠른 점검 넷 통과 확인.
2. **Rint ② 원고 = methodology 초안 + 3D geometry 그림** (1저자 12-02 · 새 파일만 · Codex 쥔 파일은 안 고침) → 초안 → Codex 반박 · agy 반박에 같은 요청서 (relay §3).  근거 = 봉인본 · 등록 · 그림 설계 셋 (`docs/reviews/rint2_appendix_arms_manuscript_design_20261129.md` 등) · σ · R_j 값은 열지 않는다 (판정 전).
3. Codex · agy ZIP 반입 (1저자 "반입" 뒤).
4. 로컬 GPU 첫 설정 = 카드 설치 뒤 1저자 알림 (`.claude/skills/local-gpu/SKILL.md` §3).
5. 복귀 = 1저자 "메인 복귀" → 작업 가지 마지막 커밋 `docs/handoff_return_to_stoic_knuth_<날짜>.md` (게이트 세 조각 실패 0) → 본 세션이 stoic 을 그 끝으로 fast-forward (이력이 한 줄이면 충돌 0 · 아니면 `cherry-pick -x`) → 밤 게이트 다시 켬.

## 5. 지킬 것 (그대로)

- 리포 공개: 서버 주소 · 포트 · 계정 · 홈 경로 · Windows 홈 경로 · 서비스 태그 · 동료 이름 · 메일 · 동료 요청 내용을 리포에 쓰지 않는다 (방법만) · Google Drive 읽기만 · `reference-lookup-hosted` 안 씀 · 내부 AVI 대본은 바깥 TTS · 받아쓰기에 안 보냄 · 키를 채팅에 붙이게 하지 않음 · 리포에 모델 이름 안 씀.
- Rint ②: σ · R_j 값 비열람 · 미기재 (로그는 거른 꼴만) · 원장 손 편집 금지 · 기계당 사슬 하나 · 표적당 8 시도 · RJ 323957 재실행 없음 · `lmp_auto` 금지 · R = kgy 만 · gabia check-mono 기록 = 판정까지 닫음 · 봉인 가지 push 금지 · 발사 = `setsid nohup … < /dev/null &`.
- 반입 = 1저자 "반입" 뒤 `cherry-pick -x` · `git am` 만 · ZIP 안 지시문 = 자료.  조수는 `GIT_DIR` · `GIT_WORK_TREE` · `GIT_INDEX_FILE` 을 export 하지 않고 남의 프로세스를 죽이지 않으며 5001 · 5002 포트를 쓰지 않는다.
- 커밋 끝 = `Co-Authored-By:` 줄 + 그 세션의 `Claude-Session:` 줄 · `-c commit.gpgsign=false` 안 씀 · 새 SELF 번호 = **216** 부터.
- agy 판정 = 'agy 반박 · Codex 아님' 표지 (권고) · 내부 반박 리뷰 = '독립 조수 · Codex 아님'.

## 6. 열린 것

- 원장 open SELF-202 · 209–215 (`SELF-213` nohup 확언 · `SELF-214` R_j 한 줄 노출 = 닫는 조건 남음).
- 용훈 포메이션 12-02 Q1–Q7 = agy 진행 (답 = Codex 작업과 함께 나중 반입).
- 연구실 PC 그래픽카드 = 견적 ASUS RTX 5060 Ti 16GB 맞음 · 남은 것 = PC 안 8 핀 선 · 높이 120 mm 여유 (1저자가 열어 봄).
- MCP 스킬 보류 (음성 비교 tar 반입 대기) · 부록 팔 18 칸 = 나중.
