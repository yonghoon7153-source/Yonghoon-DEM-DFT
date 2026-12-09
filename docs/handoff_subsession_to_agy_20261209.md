# 서브 세션 → agy 실무 인계 (2026-12-09 · 1저자) — 일요일 (12-13) 반입 · 본 가지 복귀까지

- **1저자 12-09 (그대로)** — *"여기도 토큰이 곧 다돼서 백그라운드 작업끝나고 정리한다음에 agy로 넘어갈거니까 잘 인계 zip등이랑 프롬프트해서 주고 반박등은 agy, codex 반박 받게 해주고, 일요일날 다시 여기 와서 반입하고 여기 반입된거를 다시 원래 브랜치에 잘 인계되게 할거니까"* → 이어서 *"ㄴㄴ codex는 지금 토큰이 안열려서 내가 나중에 하라고 할때 하라고 agy한테도 전해줘"*.
- **이 기간 편성** — 실무 = agy 실무 창 · 반박 = **agy 반박 창만** · **Codex = 1저자가 하라고 할 때만** (그 전에는 Codex 에 보내지 않고, 보내자고 권하지도 않는다) · Claude (이 서브 세션) = 일요일 반입 · 공유 기록 · 본 가지 복귀 인계.
- 붙여 넣을 프롬프트 · 이 문서 사본 · 믹서 M ibb 블록 = 1저자에게 드린 ZIP (`handoff_to_agy_20261209.zip`) · 서버 접속 정보는 리포 · ZIP 어디에도 없다 (1저자가 평소대로 따로).
- 앞 인계 = `docs/handoff_subsession_to_agy_20261207.md` (같은 꼴) · 이 서브 세션의 시작 인계 = `docs/handoff_to_subsession_20261209.md`.

## 1. 가지 · 바탕

| 가지 | 지금 | 규칙 |
|---|---|---|
| 작업 가지 `claude/sdcp-dem-manuscript-si-pqwtv8` | **바탕 핀 = 이 문서가 들어간 커밋** (첫 프롬프트에 SHA · GitHub 에 있음) | 일요일 반입 전까지 Claude 도 쓰지 않는다 · agy 는 받기만 (fetch) |
| agy 실무 가지 (agy 로컬) | `agy/handoff-1209` = 바탕 핀에서 시작 | 한 줄 이력 · merge 커밋 없음 · 리포 push 없음 · 커밋 제목 앞에 트랙 (`wad-b:` · `suyoung-3d:` · `mixer-b2:` · `coating:` · `ibb:`) |
| agy 반박 창 가지 (로컬) | `agy/review-<주제>-1209` | 같은 바탕 핀 (또는 1저자가 준 실무 ZIP 을 바탕 핀 위에 `git am` 한 끝) |
| 본 가지 `claude/stoic-knuth-NObVQ` | `17bf4b330` 동결 | 아무도 push 하지 않는다 |
| 백업 가지 `claude/stoic-knuth-NObVQ-backup` | 그대로 | 읽기만 |
| 봉인 가지 `claude/rint2-seal-20261118` | 그대로 | push 금지 |

- 게이트: 12-09 서브 세션이 `f11703de3` (이 인계 바로 앞 반입 기록) 에서 212 단계 세 조각을 돌리기 시작했다 — 끝까지 못 보면 일요일에 반입 끝 커밋에서 세 조각을 다시 돌린다 (복귀 전 마지막 커밋 = 실패 0 이 조건).  이 인계 묶음이 바꾼 시험 (믹서 M 도구 84/84 · 트랙 B 러너 32/32 · 블록 9/9 · 수영 (a′) 새 시험 9/9) 은 조수가 직접 돌렸다 — 수영 3D 시험은 게이트 목록에 없다.

## 2. agy 실무가 이어받는 일 (차례 · 1저자 12-09 *"다 권고대로"* 반영)

1. **[W_ad 요청3 트랙 B 재실행]** — 등록 `docs/reviews/req03b_rerun_registration_20261209.md` (§13 Q1–Q12 = 1저자 12-09 권고대로 · 결과 0 건) · 러너 `scripts/req03_trackb_pellet_runner.py` · 블록 `docs/reviews/req03b_rerun_20261209/` · 반박 요청서 `docs/reviews/agy_req03b_rerun_request_20261209.md` (REQ03B-RR-1209 · 질문 13).
   - 차례: 1저자가 요청서를 **agy 반박 창**에 보냄 → 판정 ZIP 을 1저자가 agy 실무 창에 줌 → agy 실무가 `git am` (patch-id 대조) · 처분 (GO · 조건부 GO = 조건만 문서로 · HOLD (새 P1) = 등록 · 러너 다음 판 · 시험 먼저 · P2 · P3 = 쪽지 '원장에 넣을 것') → **원장 `SELF-229` (문법 점검이 engpot 모두 0 이어도 통과 ↔ 등록 §3-4 · §6) · `SELF-230` (블록에 sinfo · watch 줄 없음 · bundle 이 fixture_no_engpot/ 빠뜨림) 을 GO 전에 닫는다** (시험 먼저 · 블록은 생성기 `--check` · 새 md5) → 1저자 GO → ibb cpu-60 블록 → 회수 · 기록 → agy 반박 창 (결과 판독 교차검증).
   - 지킬 것: 12-07 54 런 값과 W_ad 23 런 판정 지표 = 1저자 GO 전 열지 않는다 · 요청자 자료 · 이름 · 미출판 값 = 리포 · ZIP 금지 · 리포에는 작은 묶음만 (Q10 · 원 덤프는 ibb 보관) · 진짜 LAMMPS 문법 점검 · 결정성 쌍 · 옛 54 런 대조는 잡 안에서 처음이다 — 결과를 그대로 적는다 (실패하면 Q3 대로 engpot 없이 · G_GB_reg 만 N/A).
2. **[수영 3D · Wave 1F]** — 길 (ii) 보고 `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/README.md` (§10-1 = 1저자 12-09 답 · §11 = 뚜껑 (a′) 비교 계획 · 결과 0 건) · 반박 요청서 `docs/reviews/agy_route_ii_producer_request_20261209.md` (W1E-RII-1209 · 질문 10).
   - (a′) 인자는 이미 생산자에 있다: `--lid-ramp-cells W` · `--lid-ramp-shape {linear,smoothstep}` (`--lid-bc linear` 의 하위 선택지 · 기본 끔 · 시험 `scripts/test_suyoung_3d_lid_ramp.py` 9/9 · 짧은 런 비트 확인 = 기본 끔은 Wave 1E 코드와 · (a) 경로는 `662634c3d` 와 바이트 같음 · 생산자 sha256 이 바뀌어 Wave 1E 도구 셋은 설계대로 거부).
   - 차례: 1저자가 W1E-RII-1209 를 **agy 반박 창**에 보냄 → 그와 따로 (a′) 비교 = README §11 의 7 팔 (같은 s8_0 침대 · 관문 G1–G3 · 규칙 M4 · M6 · 명령 §11-7 · 런마다 4–7 분 [추정]) 을 연구실 PC CPU 에서 (taichi 판은 비트 확인 기록과 같게 · 없으면 hit2 블록) · 개발 자료 → 결과 기록 → Wave 1F 등록 초안 (Q2 = 나머지 11 개는 대부분 Wave 1E 꼴 그대로 · 보류 ② 의 피복 · 계면 지표를 여기 넣음 · 원장 `W1ES0-P201` 무결성 거부 검사 여섯 · `W1ES0-P301` newline 고정을 새 도구에 · 결과 0 건) → agy 반박 창 → 1저자.
   - 뚜껑 (b) (두 단 속도 + 압력 유지) = (a′) 결과 뒤 · 1저자 (결과 전 어림: 넓히거나 매끈하게 해도 잠김 위치만 옮겨질 수 있다 [추정] — 그러면 (b) 로).
3. **[믹서 B2 · 혼합지수 M]** — 블록 `docs/reviews/mixer_b2_multiseed_20261202/mixing_block/` (README §2-1 = 1저자 12-09 답 · `start --decided` = e0-seed exempt · seed-summary paired · b2s3c na · resumed-log rlc1 · count-rule observer · **새 block.txt md5 02f1fc87421f95ad13d1295353d5c535** · 옛 판 c8abf2eb… 은 쓰지 않는다 · 도구 시험 84/84) · 붙여 넣을 블록 = ZIP 의 `mixer_m_ibb_block.txt` ([A] 설치 · check → [B] 빈 자원 → [C] 발사는 1저자 GO 뒤 · 끝 판정 기준 포함).
   - 차례: 1저자 GO → ibb → `out.tgz` 를 1저자가 agy 실무 창에 줌 → 판독 (M = 등록상 보조량 · 문턱 없음 · 시드별 C − U · 평균 · SD 만 · Q1 한정어를 M 문장마다 · "코팅 효과" 로 쓰지 않음) → 기록 → agy 반박 창 (숫자 교차검증) → 1저자.
   - ibb 에 E0 네 파일이 있는지 [미확인] — 없으면 README §5 대로 `--e0-root`.
4. **[코팅 3A0 → 3A-1]** — agy 실무가 기존 주인 (쪽지 `docs/collab/claude_to_agy/20261209-1030_coating-3a0-next.md`) · 처분안 → 1저자 → 시험 먼저 → (필요하면 작은 확인 런) → 3A-1 등록 초안 (결과 0 건) → agy 반박 창.  이미 다른 가지에서 시작했으면: 넘긴 커밋이 없을 때만 `agy/handoff-1209` 위로 cherry-pick 해 한 줄로 · 이미 ZIP 으로 넘긴 커밋은 그대로 두고 쪽지에 그 ZIP 이름.
5. 그대로 둘 것: 보류 다섯 (CLAUDE.md ★ 12-09 — G2c′ A·B · 피복 · 계면 따로 구현 · LHS v1.3 · 50kg D0.7 · 이종기술 D3) · AVI ep04 (다음 주 본 세션) · Rint ② (끝 · σ 비열람).

빈 자원 (12-09 낮 보고 기준 · 쓰기 전에 `sinfo` · `squeue` 로 다시 확인): ibb CPU (cpu-60) · ibb RTX 3090 = DEM 쪽 · hit2 · kgy = DFT 쪽 계산 중 (새 잡이면 DFT 쪽에 먼저 알림).

## 3. 반박 경로 (이 기간)

| 무엇 | 반박 | 리뷰 핀 |
|---|---|---|
| Claude 가 쓴 요청서 둘 (REQ03B-RR-1209 · W1E-RII-1209) | **agy 반박 창** | 바탕 핀 (이 문서가 들어간 커밋) |
| agy 실무가 새로 만든 것 ((a′) 결과 · Wave 1F 등록 초안 · 트랙 B 고침 · 결과 · 믹서 M 판독 · 코팅 처분 · 3A-1) | **agy 반박 창** — 같은 앱이므로 판정문 첫머리에 '독립성 한정 (실무 = agy · 반박 = agy 다른 창)' | 1저자가 반박 창에 실무 ZIP 을 같이 준다 (바탕 핀 위에 `git am` 한 끝) |
| 위 전부의 Codex 반박 | **1저자가 하라고 할 때만** (12-09 오후) — 그때 같은 요청서를 그대로 쓴다 (프롬프트 = ZIP 의 `later_codex/`) | 그때 정함 |

- agy 실무는 반박이 필요한 묶음마다 반박 요청서를 새 파일로 쓴다 (`docs/reviews/agy_<주제>_request_<YYYYMMDD>.md` · relay 요청서 꼴 · 맨 위 '이번에 닫는 것 / 닫지 않는 것' · 질문 번호 · 리뷰 핀 = 그 ZIP 의 끝) — Codex 가 열리면 1저자가 같은 요청서를 Codex 에도 준다.
- 판정 표지: agy 판정 = Antigravity · Codex verified 아님 · 1저자 확인 전 권고 · 원장 처리 = 일요일 Claude.
- HOLD = 숫자 · 주장이 바뀌는 P1 만 · P2 · P3 = 알려진 한계로 적고 계속 (11-16 실행 우선).

## 4. 돌려받는 꼴 (일요일 반입이 막히지 않게)

- **실무 ZIP** = 늘 바탕 핀부터 누적 — `git format-patch <바탕 핀>..agy/handoff-1209` · `PATCH_IDS.txt` (`git patch-id --stable`) · `SHA256SUMS.txt` · `HANDOFF_NOTE.md` (트랙별 상태 · 숫자 · 남은 것 · 1저자 결정 대기 · 원장에 넣을 것 표) · `files/` (바꾼 파일 사본) · 이름 `AGY_HANDOFF-1209_practice_01.zip` (회차마다 `_02` …) — 일요일에는 마지막 번호 하나만 반입한다.
- **반박 ZIP** = 반박 창 커밋만 (`git format-patch <받은 끝>..agy/review-<주제>-1209` · 새 파일 = 판정문 + 증거) · 이름 `AGY_<요청 ID>_review.zip` — agy 실무가 받아 `agy/handoff-1209` 에 `git am` 하면 다음 실무 ZIP 에 같이 들어간다 (일요일 = 원 반박 ZIP 의 patch-id 와 대조).
- 공유 기록 (CLAUDE.md · `docs/reviews/findings.json` · `docs/session_20260923_progress.md`) 은 agy 가 고치지 않는다 — 쪽지 `docs/collab/agy_to_claude/YYYYMMDD-HHMM_<주제>.md` (UTC · 새 파일) 에 '원장에 넣을 것' · 쪽지에 agy 커밋 SHA 를 쓰지 않는다 (`<<sha:커밋 제목 앞 낱말>>`).
- 리포 공개: 서버 주소 · 포트 · 계정 · 노드 이름 · 홈 경로 · Windows 홈 경로 · 동료 이름 · 메일 · 요청자 자료 · 미출판 값 · 원고 · 모델 이름 = 패치 · ZIP 금지 · 문서에 sha256 을 백틱으로 감싸지 않는다 · 서버에서 돌려받은 묶음은 ZIP 에 sha256 만 적고 리포에는 작은 파일만 (경로 · 노드 · 계정 가림).
- 서버 일: agy 는 서버에 접속하지 않고 블록만 만들어 1저자에게 준다 (맨 앞 `set +H` · 제출 전 `sinfo` · `squeue` · 같은 이름 잡 없음 · 잡마다 끝 판정 기준 먼저 · `watch -n 30`) · 실행은 1저자 GO 뒤.
- 판정 지표는 1저자 GO 전 열지 않는다 · Rint σ (`verdict_results.json`) 열지 않는다 · 개발 계산 = "개발 자료" 표지.

## 5. 일요일 (12-13) — Claude 서브 세션에서

1. 작업 가지 fetch (바탕 핀 그대로인지 확인) → 1저자가 올린 마지막 실무 ZIP + 반박 ZIP 들 반입 (ZIP sha256 → 안쪽 SHA256SUMS → 위생 검사 → `git am --3way` → patch-id 대조 → 파일 사본 대조) → 원장 · 대응표 쪽지 `docs/collab/claude_to_agy/` · 진행 기록 → bundle 드림 → 빠른 점검 넷 → push.
2. 게이트 212 단계 세 조각 실패 0 (반입 끝 커밋).
3. 본 가지 복귀 인계 `docs/handoff_return_to_stoic_knuth_<날짜>.md` (§0 = 본 세션에 붙여 넣을 프롬프트) → 본 세션이 stoic · 백업 가지를 그 끝으로 fast-forward (한 줄 이력이면 충돌 0) → 밤 게이트 다시 켬 → AVI ep04.

## 6. 이 서브 세션 (12-09) 에서 한 것 · 열린 것

- 반입: agy MXB2-RES-1209 GO `5fae3b134` · W1E-S0-1209 GO `35b075492` (대응표 `docs/collab/claude_to_agy/20261209-1300_intake-mxb2res-w1es0-sha-map.md`).
- 1저자 *"다 권고대로"* 실행 (조수 셋 · 이 문서 바로 앞 커밋들): 믹서 M 블록 `--decided` + 판독 README 문구 (`MB2RS-P201` · `P202` · `P301` · `P302` claimed_fixed) · 트랙 B 등록 §13 + 요청서 REQ03B-RR-1209 · 수영 (a′) 인자 · 비교 계획 · 요청서 W1E-RII-1209 · 단계 0 README 문구 (`W1ES0-P202` · `P302` claimed_fixed).
- 열린 원장 (이번 주): `MB2RS-P303` · `W1ES0-P201` · `W1ES0-P301` · `SELF-229` · `SELF-230` (트랙 B GO 전) · `MXB2R-P201`–`P302` · `W1EH-P102` (뚜껑) · `SELF-225` · `SELF-226` · 새 SELF 번호 = 231 부터 (Claude 만).
- 남은 반입: 코팅 3A0 실무 ZIP (agy 실무가 이어서 끝내고 일요일 묶음에 같이).
