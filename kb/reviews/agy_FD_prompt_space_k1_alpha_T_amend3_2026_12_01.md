---
title: "FD 프롬프트 — 우주 K1 LPSCl 열팽창 α(T) 카드 개정 3 (열린 질문 일곱 · Q14 파일럿 과도 = 캠페인 멈춤 · Q23 과도 판정 2√2 × SE · 파일럿 100 ps) 반박 — 보낼 곳 = agy"
date: 2026-12-01
updated: 2026-12-01
tags: [review, space-battery, thermal-expansion, md, npt, transient, agy, prompt, letter]
letter: FD
track: space-battery
channel: agy
kind: prompt
status: 보냄 · 회신 받음 2026-12-01 (agy · ⚑보조 · GO 조건부) · 처분표 claude_FD_reconcile_space_k1_alpha_T_amend3_2026_12_01.md · Codex 는 토큰이 열리면 같은 글
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = 우주배터리 · K1 α(T) (1저자 = 사용자). 대상 = 카드 `db/properties/space_k1_lpscl_alpha_T_estimand_2026_12_01.json` 의 키
> `⏩_개정_3_열린_질문_일곱_2026_12_01 (결과 전 · 계산 0 건)` · 결정 `D-2026-12-01-space-k1-lpscl-alpha-t-amend3` (active · 사용자 비준 12-01 저녁 · 결과 전) ·
> 도구 `tools/space/k1_alpha.py` (selftest 185 · 변이 하네스 6) · 앞 반박 = EY · FA (agy · GO 조건부).
> 회신은 `agy_FD_reply_space_k1_alpha_T_amend3_2026_12_xx.md` (kb/reviews) 로 원문 보존 (`요청:` 역링크) · agy 판정은 ⚑보조 · 반영할 것은 결과 전 개정 4 로.
> ⛔ 이 글에는 값을 싣지 않는다 (α · 부피 · 우리 판독 값 없음 — 설계 · 문턱 · 규칙 · 합성 시험 비율만) · 기계 이름 · 주소는 뺐다. ⬇ 아래 **보내는 글** (영어) 만 발송한다.

---

**[Space battery · K1 · thermal expansion · third round] Amendment 3 (written before any result): seven open choices fixed, a campaign-stop rule for an unsettled pilot, and a corrected transient test — please check the statistics and that nothing can be tuned after results**

## 0. What we are asking

You reviewed this report-quantity card twice (conditional GO both times). While turning the card into code, the tool left 22 open choices. The owner has now fixed seven of them, and two new points came up and were fixed as well. All of this happened **before any calculation** (zero runs). Please check:
- (a) the statistical soundness of the new transient test and its false-stop behaviour,
- (b) that the campaign-stop rule is the right consequence,
- (c) that the seven fixed choices are sound,
- (d) that no rule can still be tuned after results.

For each question give a verdict (OK / change / ill-posed) and a severity:
- P0 = the quantity or a comparison is ill-defined
- P1 = a result could be biased or misread
- P2 = clarity or robustness
- P3 = nit

## 1. Context (unchanged, condensed)

- **System.** Our DFT-relaxed 52-atom ordered Li₆PS₅Cl cell tiled 2×2×2 (416 atoms). Potential: UMA uma-s-1p1 (omat task). Isotropic MTK NPT with Nosé–Hoover chains, dt 2 fs.
- **Quantity.** α̅_V = average over three quenched Li configurations of the weighted least-squares slope of ln⟨V⟩ against T over five in-window temperatures, 253.15–333.15 K in 20 K steps. The same three configurations are used at every temperature, with fresh velocity seeds.
- **Missing-data rule.** If an in-window temperature is missing in two or more configurations, α̅_V is not reported.
- **Discard.** The equilibration discard is **one common value for all runs**, never per temperature. It is set by a single run-length pilot at 333.15 K, the hottest window temperature.

## 2. The seven fixed choices

1. **Q1.** The G8 labels use the amendment-2 wording letter for letter.
2. **Q2.** The G8 bulk modulus B_T is the fixed-volume NVT value from the C2 control: −V ∂⟨P⟩/∂V at 293.15 K, ±1 % around ⟨V⟩_NPT(293 K). This is the same value G6 uses.
3. **Q3.** Control-run lengths (ps, equilibration + production): C1 and C3 20 + 200 · C2 20 + 140 · C4–C6 20 + t_prod · G8 UMA 20 + 200. Equilibration equals the common discard; if Q14 doubles it, every run changes together.
4. **Q5.** The C3 and C6 quench is 50 ps, the same 600 K rule as the main configurations. An earlier 30 ps figure was only a cost estimate.
5. **Q12.** The G-mode pilot frame is taken at 333.15 K, the pilot temperature of amendment 1. An older "(293.15 K)" in the G-mode text predates amendment 1.
6. **Q21.** If the runs move to a new three-GPU server, they start as one serial queue (one root, one lock file). Parallel lanes would need a new decision on run order.
7. **Q14.** See §3.

## 3. The transient check and what happens when it fails

**The check.**
- In the 333.15 K pilot, after the discard D, compare the mean volume of the first 20 ps after D with the mean of the last 20 ps.
- Q23 (new) sets the yardstick to the **end window's block-averaged standard error SE_end for both windows**, because a drifting first window inflates its own SE and hides the drift.
- The test is the 2-SE test on a difference of two means with equal SE: |mean_first − mean_last| ≤ 2√2 × SE_end (≈ 2.83 SE_end).

**Q14 (fixed).**
- If the check fails at D = 20 ps, D is doubled once, to 40 ps for all runs, and the same check is repeated on the same pilot trajectory. No new MD is run for this.
- If it fails again, **the whole α(T) campaign stops**: no main, outer, control, quench, G-mode or G8 run starts. The record says "campaign stopped — pilot transient not settled", and the next step is a new owner decision.
- The reason for stopping everything: D is common and the pilot is the only transient check. If the hottest temperature has not settled, the other temperatures cannot be trusted with the same D. And losing 333 K would make α̅_V unreportable under the missing-data rule anyway.

**Pilot length (new).** Equilibration 20 + production 80 = 100 ps (10,001 lines).
- After D = 40 ps, 6,000 points remain: the 4,000-point window minimum plus a 2,000-point margin. The old length had zero margin, so one missing line would fail the check for "not enough data".
- The tool now refuses to seal a plan whose pilot leaves less than this margin.

**Synthetic tests (tool selftests; no real data).**
- A 1.5 % linear volume drift that lasts 30 ps: the first check passes 0/30 (before Q23: 18/30). The second check passes 27/30 and 3/30 stop.
- No transient at all, AR(1) noise, 1,000 trials each: the campaign-stop rate is 2.8 % at τ_V = 0.1 ps, 11.4 % at 1 ps and 18.3 % at 2 ps. The card's prior estimate of τ_V is 1–2 ps.
- Our reading: a 20 ps window holds only about 5–10 independent samples at τ_V = 1–2 ps, so SE_end is itself noisy and often low. The two checks share one trajectory and tend to fail together.

## 4. Questions

1. **Q23 statistic.** Is |Δ| ≤ 2√2 × SE_end the right test here, given:
   - the block SE comes from a 20 ps window,
   - the windows are separated by a gap,
   - the volume series is autocorrelated?
   Would you instead use pooled SE, an effective-sample correction, a slope test over the post-discard segment, or longer windows? Please answer with the rule, not a value.
2. **False stops.** Is an 11–18 % false-stop rate acceptable when a stop costs no data (only an owner decision)? If not, name the smallest pre-registered change you would make: longer windows, a different α level, or a minimum number of independent samples per window.
3. **Campaign stop.** Is stopping everything the right consequence, versus marking only 333 K missing and running the rest? Is anything lost by not running the colder temperatures?
4. **Shared trajectory.** Is it acceptable that the D = 40 ps check reuses the same pilot trajectory, or should the second check use a fresh pilot, since the first check already looked at the same data?
5. **Seven choices.** Any problem with Q1–Q3, Q5, Q12 or Q21? In particular:
   - B_T from C2 NVT for G8 (Q2), versus NPT fluctuation or the static EOS;
   - quench 50 ps (Q5);
   - the pilot frame for G-mode (Q12).
6. **Still tunable after results?** Is there any remaining rule a reader could adjust after seeing volumes or α? The 15 choices still open run on recommended values and are recorded as "undecided" in the readout. Which of them, if any, must be fixed **before** the first run?
7. **Machine move.** If the runs move from the planned 48 GB workstation to a new three-GPU server (24 GB each), what must be repeated on the new machine before any α run? We plan to repeat G1 (static EOS vs DFT) and the G-mode gate and to keep one software build.

## 5. Not in scope

Absolute α values (this card never quotes them outside), literature comparisons, and the second composition (a later amendment).

---
_이 아래는 보내지 않는다 (기록)._ 회신 `agy_FD_reply_space_k1_alpha_T_amend3_2026_12_01.md` · 처분 `claude_FD_reconcile_space_k1_alpha_T_amend3_2026_12_01.md`.
