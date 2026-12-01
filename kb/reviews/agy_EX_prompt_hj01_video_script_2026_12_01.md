---
title: "EX 프롬프트 — 혁주 편 설명 영상 (LZO 코팅 계면 계산 · 10 분) 대본 · 화면 · 출처 바깥 반박 (S4b) — 보낸 곳 = agy 만"
date: 2026-12-01
updated: 2026-12-01
tags: [review, video, avi, script, hyeokju, lzo, agy, prompt, letter]
letter: EX
track: hyeokju-lzo
channel: agy
kind: prompt
status: 보냄 · 회신 받음 2026-12-01 (agy 만 · GO 조건부 — `agy_EX_reply_hj01_video_script_2026_12_01.md` · 처분 `claude_EX_reconcile_hj01_video_script_2026_12_01.md`) · Codex 는 토큰이 열리면 (사용자 12-01)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = [혁주] LZO 코팅 계면 (연구 1저자 = 혁주 · 영상은 우리 제작 · 반박 판정은 사용자에게 묻는다 — CLAUDE.md 반박 두 곳 규칙). 사용자 12-01 *'지금은 독립적으로 dft반박에 올려서 확인받고 오자'* — AVI 스킬에는 바깥 반박 단계가 아직 없어서 (스킬은 사용자가 원래 가지에서 직접 고친다) 이 편만 따로 한다.
> **보낸 곳 = agy 만** · agy 회신은 ⚑보조 · 회신은 `agy_EX_reply_hj01_video_script_2026_12_xx.md` 로 원문 보존 (`요청:` 역링크).
> 함께 올릴 꾸러미 = 내부 대본 S4 r3 동결 사본에서 만든 **시청자 쪽 자료만** (`viewer_script.md` · `screen_text.md` · `sources.md` · `report.txt` · `README.md`) — 제작 기록 · 결정 · 내부 리뷰 (S3 r1 · r2) 는 넣지 않는다 (처음 보는 눈). ⚠ 대본과 보고서에 **우리 계산 값**이 들어 있다 (이 영상의 내용이라 뺄 수 없다) · 사람 이름 · 서버 주소 · 회사 이름은 없다 (꾸러미 도구가 걸러 막는다). ZIP = `hj01_script_review_package.zip` · sha256 `f50bfc766b8ce6669cbbbed614316886afb9246a88a8657b822da62281efc3a3` · 원본 = 동결 사본 r3 (작업 폴더 review/frozen_r3 · 14 파일 · 해시 목록 review/frozen_r3.sha256 · 10:14.9) · 만든 도구 = 작업 폴더 ext_review/make_package.py (이름 · 경로 · 회사 이름이 섞이면 거부).
> ⬇ 아래 **보내는 글** (영어) + ZIP 을 agy 에 올린다.

---

**[Explainer video · interface calculation report] Independent review of a 10-minute Korean script, its on-screen text and its sources — please check content, flow and audience fit before we record the voice**

## 0. What we are asking

The attached package is a narrated explainer video (Korean, ≈ 10 minutes, synthetic voice, motion graphics) that walks through one calculation report. The script has passed our own internal review twice. We want an independent reader to check three things before the voice is generated: (1) **content** — every claim, number and qualifier against the report (`report.txt` is the only content source; `sources.md` maps each number to its report section), and nothing that the report says it does *not* show may be implied; (2) **flow** — does one question stand early, is there a turn, does the ending answer that question, are the five chapter cards and the transitions in the right places; (3) **audience fit** — the audience is lab members plus an experimental graduate student who is new to DFT: each calculation should be defined in one sentence, then the result, then what the number means for the battery; analogies are deliberately limited to one or two in the whole video, and abbreviations are spelled out once.
Please do **not** spend effort on Korean style polish unless it changes meaning or makes a sentence hard to follow by ear.
For each finding give a severity — **P1** = a claim or number is wrong, overstated or unsupported by the report, or the question/arc does not stand · **P2** = listening, transition or audience-fit problem · **P3** = polish — and a concrete rewrite (keep the same numbers and qualifiers). End with **GO / NO-GO for recording the voice** (if GO is conditional, on which changes).

## 1. Package (attached ZIP)

- `viewer_script.md` — every sentence with its model time; each line shows the subtitle text and the spoken form (how the synthetic voice reads abbreviations and numbers).
- `screen_text.md` — the on-screen words, labels, source lines and figures, shot by shot (times are from a speech-rate model, not from a recorded voice).
- `sources.md` — each number on screen or in speech ↔ the report section it comes from, with the rounding used.
- `report.txt` — the calculation report (the only content source).

## 2. Decisions already fixed (please judge within them)

- Audience and scope as above; no person or company names; the requester's document is called only "the request document".
- Spoken numbers are limited to those that carry the story; model sizes and similar details stay on screen only.
- The title is fixed: 「LZO 코팅, 계산은 어디까지 말할까」 ("LZO coating — how far can the calculation speak?"). The closing sentence repeats the title.
- Five chapter cards (a row of dots plus a short title, ≈ 4 s, no narration) group the 13 scenes.
- Length up to ≈ 10:15 is acceptable.

## 3. Questions

- **Q1 (claims vs report).** Is any sentence or on-screen line stronger than the report allows (for example "stable", "protects", "reacts" where the report only gives thermodynamic driving forces, windows or a bounded observation)? Is any qualifier from the report dropped?
- **Q2 (numbers).** Does every number match its source line and the report after the stated rounding? Is any number shown without a source line?
- **Q3 (what the report does not show).** The report lists what it does not answer (rates, amounts, protection, real cell conditions, …). Does the video imply any of these anywhere, including in the ending?
- **Q4 (observation window).** The molecular-dynamics part reports that no persistent bond formed within a finite observation window. Is that stated as a bounded observation (not as "no reaction") everywhere, with its assumptions?
- **Q5 (flow).** Does the opening question stand within about 25 s, is there a turn, and does the ending answer both halves of the question? Are the chapter cards placed where the topic actually changes?
- **Q6 (audience fit).** Where would a DFT beginner get lost (an undefined term, a jump, too many new terms in one scene)?
- **Q7 (screen).** Is any on-screen line a full sentence where keywords would do, or does any screen show a number without its condition?
- **Q8 (anything else).** Anything that would mislead a viewer who watches only once.

## 4. Reply format

One block per question: `Qn — verdict (OK / change) · findings with severity, location (scene / line time) and a concrete rewrite`. Then anything else at P1. Final line: `GO` or `NO-GO` for recording the voice.
