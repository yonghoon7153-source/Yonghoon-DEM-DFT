# AGENTS.md — Codex · Antigravity (agy) 작업 계약

이 리포는 Claude 클라우드 세션이 작업 가지를 쥔다. Codex · agy 는 1저자가 따로 켠 앱에서 손 왕복으로 일한다 (정본 = `.claude/skills/relay/SKILL.md` · `CLAUDE.md` 의 relay 편성 줄).

## 가지 · push

- 원격 (GitHub) 은 받기만 한다. push 하지 않는다 (리포 공개 · 쓰기 권한 불필요). 원격 가지를 force-push · rebase · merge 로 바꾸지 않는다.
- 일은 자기 로컬 가지에서만 한다: 실무 `codex/<트랙>-<MMDD>` · `agy/<트랙>-<MMDD>` · 반박 창 `agy/review-<주제>-<MMDD>`.
- 바탕은 일을 받을 때 쪽지 · 요청서에 적힌 가지 이름 + 커밋 (리뷰 핀) 이다.
- 기존 미추적 · 수정 파일은 이동 · 삭제 · stash · reset 하지 않는다.
- PR 은 사용자가 요청할 때만 만든다.

## 결과 넘기기

- 결과 = Claude 인계 ZIP (`patches/` · `PATCH_IDS.txt` · `files/` 바뀐 파일 사본 · `SHA256SUMS.txt` · `NOTE.txt` · `REVIEW.md`) → 1저자가 Claude 세션에 올리면 Claude 가 `git am --3way` · patch-id · 바이트 대조로 반입한다. 꼴은 relay 스킬을 따른다.
- 공유 기록 (`CLAUDE.md` · `docs/NOW.md` · `.claude/rules/` · 원장 `docs/reviews/findings.json` · 진행 기록) 은 Claude 만 고친다 — 고칠 것은 쪽지에 적는다.
- agy 판정 = Antigravity 표지 (Codex verified 아님).
- 주소 · 포트 · 계정 · 홈 경로는 리포 · 쪽지 · ZIP 에 쓰지 않는다 (리포 공개).

## 먼저 볼 것 (12-24)

- 지금 도는 것 · 방금 확인한 것 · 보류 · 열지 않는 폴더 = `docs/NOW.md`.
- 쉬는 트랙의 코드를 만지거나 그 트랙을 반박할 때는 그 트랙의 지킬 문단을 먼저 읽는다 = `.claude/rules/*.md` (Claude 세션에는 저절로 뜨지만 다른 앱에는 뜨지 않는다 · 어느 장인지 = `CLAUDE.md` 맨 아래 표).

## 근거 논문 (1저자 12-24)

- 설계 · 등록은 우리 논문 서랍 (litdb) 에서 시작한다.  하는 법과 절의 꼴 = `.claude/skills/litdb-first/SKILL.md` (`litdb-first`) · 우리 값마다의 근거 = `docs/design_basis.md`.
- 반박 창은 등록의 '근거 논문' 절도 본다: 그 논문이 정말 그 말을 하는가 (정본 서랍 가지 `claude/friendly-meitner-lldvar` 의 `litdb/papers/<이름>.md` 그 줄) · 빠진 반대 논문이 있는가 · 정의 · 조건이 같은가 · 판정이 후하지 않은가.
- 실무를 맡은 창도 같은 순서로 일하고, 새 등록에는 이 절을 쓴다.

## DEM/MPM cross-review

- 기본은 한쪽이 구현하고 다른 쪽이 독립 검증한다. 같은 파일을 동시에 수정하지 않는다.
- Claude와 Codex가 병렬로 쓸 때는 소유 파일 범위를 먼저 나눈다.
- DEM과 MPM은 서로에게 맞춰 보정하지 않는다. 각각 실험에 독립 보정한 뒤 일치하면 교차검증, 불일치하면 모델 한계로 기록한다.
- DEM은 explicit contact/network transport, MPM은 plastic morphology/stress/strain을 주 역할로 둔다.
- 수치 검토에서는 unit/scale, pressure readout, sentinel, seed, grid resolution과 provenance를 확인한다.
