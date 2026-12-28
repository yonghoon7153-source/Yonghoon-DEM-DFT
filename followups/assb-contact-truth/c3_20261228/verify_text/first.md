# Reading check of the C3 write-up (`README_under_review.md`, 234 lines)

**Result.** The numbers are sound: every cell of the five tables, and nearly every number in the running text, matches the CSV files or my own recomputation. The problems are in the wording. Seven statements are contradicted by the data or the design (A1–A7). Thirteen are stronger than the evidence, or leave out a condition the design requires (B1–B13). A few small ones are likely to be misread (C).

The four to fix first:
- **A1**: one composition cell shown as standing fails by the design's own rule.
- **A2**: "판정이 어긋난 칸은 하나도 없다" is not true.
- **B1**: the summary reads as "yes" to a question the study answers only for the part that comes back.
- **B2**: sentence 1 omits the 2σ margin, without which the bound fails in half the draws in the worst case.

"L16" means line 16 of the README copy, "§" means `DESIGN_C3_v1.md`, and CSV names are files in `c3_20261228/tables/` as committed in 763904f9.

**The composition code changed while I was reading.** `c3_judge.py`, `c3c_judge_run.py` and their tests are being edited in the repository by someone else, uncommitted, and it looks like the fix for A1. The tables had not changed as of 01:34Z. A1 describes the old table and what the design's rule gives.

---

## A. 틀림 — contradicted by the data or the design

**A1. Composition step (4 단), 충전 0.8 보통 — table L122, legend L116, L160**
- Text: "△" in the table; "선 아홉 칸 가운데 셋 (충전 0.8 보통 · 방전 0.5 보통 · 비관) 은 문턱에 걸쳐 있다".
- Source: §4-5 (line 510) says "어긋남은 늘 불리한 쪽 부호로 넣는다". The 0.942 in `c3c_cells.csv` has the offset on one side only. With the other sign the interval holds the truth in 0.835 of my own 200,000 draws (post-hoc log 81: 0.8352). That is a clear failure against 0.90, not a borderline case.
- The two 방전 0.5 cells really are on the line (mine 0.899 and 0.899; log 0.8998 and 0.9001).
- By the design's rule 6 cells stand clearly, 2 sit on the line and 10 fail. The stated cause still holds for all ten: without the f_r 0.1 rows, the lowest value in any cell is 0.91 with either sign.
- Fix: 충전 0.8 보통 → "—". L160: "못 선 **열** 칸은 모두 이 때문이다. 선 **여덟** 칸 가운데 **둘** (방전 0.5 보통 · 비관) 은 문턱에 걸쳐 있다". With 1,000 draws those two can land on either side, so keep △ for them whatever the rerun prints.
- L6 ("판정 규칙은 결과를 본 뒤 하나도 바꾸지 않았다") then needs: "다만 4 단의 코드가 어긋남을 한쪽 부호로만 넣던 것을, 결과를 본 뒤 §4-5 대로 고쳤다".

**A2. "계산 전에 적어 둔 어림 (설계서 §2-5 · §3-4 · §4-8) 과 판정이 어긋난 칸은 하나도 없다" — L21**
- This is true for the ledger's usable / not usable verdicts and for the 18 "읽힌다" verdicts. It is not true elsewhere:
  - **Slow-particle map.** I derived the 5 / 50 / 95 % positions from the hand table in §3-4 and compared them with `c3b_crossings.csv`. 8 of 72 move by one test value: r₀₅ of O2 (the design said it did not know), r₅₀ of O8 · O10 · O9, and f₉₅ of O2 · O3 · O5 · O6. The last four change sentence 6: the hand values at f_w 10⁻⁵ are 98 · 95 · 95 · 95, the computed ones 93.6 · 91.3 · 91.6 · 91.6. So 10⁻⁵ becomes 10⁻⁶ there.
  - **Composition step.** 부록 A-7 expected the interval to hold the truth in 0.905–1.00. Nine cells (ten by A1) are below 0.90, seven of them below 0.10.
  - **Voltage-offset check** (§4-6 rule 4). At 5 mV, 방전 0.2 was expected at 0.08 and came out 0.13. At 10 mV two leaking places were expected and there are three (방전 0.5 added, 0.07).
- The prediction table (L193–203) lists none of these except O2's r₀₅.
- Fix: "장부의 통과 · 탈락과 '읽힌다' 18 칸은 어림과 하나도 어긋나지 않았다. 어긋난 것은 느린 입자 지도의 자리 72 가운데 여덟 (한 시험값씩 · 문장 6 이 O2 · O3 · O5 · O6 에서 10⁻⁵ 이 아니라 10⁻⁶) 과 조성 단 (어림 0.905 – 1.00 · 결과는 열 칸이 0.90 아래) 이다." Add matching rows to the table.

**A3. "읽히지 않는 12 칸 에서는 같은 주장이 더 좁은 r_P · f_P 를 달고서만 선다" — L187**
- Source: `c3c_cells.csv`. 충전 0.8 비관 and 방전 0.2 비관 have r_P 100 and f_P 10⁻⁶, the widest values in the table. They are out only because r\* is 10 %.
- Fix: "12 칸 가운데 열은 더 좁은 r_P 나 f_P 를 달고서만 서고, 둘 (충전 0.8 비관 · 방전 0.2 비관) 은 r_P 100 · f_P 10⁻⁶ 이지만 r\* 가 10 % 라 빠졌다."

**A4. "잡음을 줄인다고 읽히는 칸이 늘지 않는다 … 막는 것은 전압계가 아니라 느린 입자다" — L155**
- Source: the sentence's own counts. Going from 비관 to 보통 raises the number from 1 to 3. Of the 12 unreadable cells, 10 fail on r_P or f_P and the two in A3 fail on noise alone.
- Fix: "**보통보다 더 줄여도** 읽히는 칸이 늘지 않는다 … 보통 · 낙관에서 막는 것은 전압계가 아니라 느린 입자다 (비관에서는 두 칸이 잡음 때문에 막힌다)."

**A5. "6 칸이 미리 그은 선 (느린 입자를 접촉 저항 30 Ω m² 까지 견딤) 을 넘었다" — L16**
- Source: `c3c_cells.csv`. By that criterion alone 9 cells pass. Six is the count for three criteria together (r_P ≥ 30, f_P ≤ 10⁻⁶, r\* ≤ 5 %).
- The README also never says what §4-6 rule 3 states in bold: "30 은 어림 (§4-8) 을 본 뒤에 고른 선이다". With the line at 100, one of the six is left (충전 0.8 보통).
- Fix: "미리 그은 선 (저항 30 Ω m² · 면적 배율 10⁻⁶ 까지 견디고 돌아온 몫 5 % 이하를 잡아냄) 을 넘었다. 30 은 손어림을 본 뒤 · 계산 전에 고른 선이고, 100 으로 그으면 한 칸만 남는다."

**A6. "느린 입자는 가득 찬다 … 유지 전압을 2.6 V 로 낮춰도 (O8) 같다" — L108**
- This holds for the resistive type only. In `c3b_cycles.csv` (third cycle, O10) the f_w 10⁻⁶ particles end the hold at composition 0.914, where full is 0.9998. The README's own table goes from 93 to 85 between O10 and O8 for them.
- Fix: "**저항형** 느린 입자는 가득 찬다 …"; "저항형에서는 2.6 V 로 낮춰도 (O8) 같다 (반응형 10⁻⁶ 은 93 에서 85 로 준다)".

**A7. "정말 끊긴 입자도 100.0 – 104.3 이 나온다 — … 방전이 조금 일찍 끝나기 때문이다" — L110**
- Source: I split the excess using `x_body` and `Qd` in `c3b_cycles.csv`. For O9, which is the 104.3, 1.3 points come from the discharge ending early and 3.0 from the **charge** ending early (O9 has no hold at 4.3 V). The given reason covers under a third of the largest value. In O1 the discharge does dominate (2.6 of 3.0).
- Fix: "방전이나 충전이 조금 일찍 끝나기 때문이다 (가장 큰 104.3 은 충전에 정전압이 없는 O9 이고, 주로 충전 쪽이다)".

---

## B. 지나침 — stronger than the evidence, or a required condition is missing

**B1. The summary answers the headline question too fully — L10, L16**
- Text: "'돌아온 것은 끊겨 있던 입자다' 라고 말할 수 있는 자리가 있다".
- Source: §4-6 rule 1 requires the tail "끊겨 있었거나 … 매우 느린 입자" in every cell. §4-4 (line 496) says "돌아오지 않은 몫에 대해서는 이 판독이 아무 말도 하지 못한다". The question asks whether the loss is disconnected or dead, and nowhere does the summary say that the unreturned part stays undecided.
- Fix, add to answer 2: "늘 '끊겨 있었거나, 접촉 저항이 30 (한 칸은 100) Ω m² 를 넘는 매우 느린 입자 (활물질의 5 % 까지일 때)' 라는 꼬리말이 붙는다. 그리고 이것은 돌아온 몫에 대한 말이다 — **돌아오지 않은 몫이 죽었는지는 전압으로도 말하지 못한다.**"

**B2. Sentence 1 leaves out the 2σ margin — L178, also L14 and L50**
- Source: §2-3 (line 286) judges the versions with a margin, because without one "잡음만으로 절반이 틀린다". In my 200,000-draw check at return ratio 1, the bound falls below the truth in 49.8 % of draws without the margin and 2.3 % with it. The README never mentions the margin.
- Fix: sentence 1 → "… 신품 셀의 증가분을 더하고 **측정 오차와 셀 흩어짐의 2σ 만큼 여유를 더하면**, 죽은 몫의 위쪽 한계다 …". L50 → add "구간의 두 끝은 2σ 만큼 바깥으로 민 것이다".

**B3. The registered smallest slow share is not reported — L156**
- Text: "5.6 % 만 돼도 그렇게 된다".
- Source: §4-6 rule 1 and §12-2 no. 23 register w_F, the slow share at which false claims begin. `c3c_slow.csv` (`w_flip`) gives **3.5 %** for this cell, and I reproduce 0.0350. For 충전 0.8 보통 at r_w 100 it gives 4.4 %. Both are below the 5 % named in sentence 7. The README gives only the more favourable after-the-fact 5.6 %.
- The two do not conflict. w_F assumes the pressed cell has fully settled, starting from the composition at the end of the hold, which is pessimistic. The solved case at 5 % gives 0.024.
- Fix: add "미리 등록한 셈 (다 쉰 뒤의 계단으로 어림한 w_F) 으로는 3.5 % 다 (충전 0.8 보통의 r_w 100 은 4.4 %). 5 % 에서 직접 푼 값은 0.024 로 통과한다."

**B4. Sentences 7 · 8 miss two conditions — L184–185**
- Missing: the 10 h rest (§9-4 R6: "'10 h' 를 문장에") and the trigger itself (§4-7: D beyond the threshold, and not '보류'). The README uses "문턱" without ever giving its value (보통: 2.3 mV), and '보류' does not appear at all.
- Fix: open with "누르기 전후로 10 h 씩 쉬고 잰 D 가 문턱 (5σ + 어긋남 · 보통 2.3 mV) 을 넘게 오르고 (문장 8 은 내리고), 용량이 그에 맞게 늘었을 때 ('보류' 가 아닐 때):".

**B5. Sentences 3–6 miss four conditions — L173, L180–183**
- (a) §3-3 wants the whole procedure "충전까지" named. The README never states the ordinary charge (C/10 to 4.3 V, then held until C/100 or 10 h), nor O12's 4.3 V and 2.6 V holds, so "충전을 보통대로" (L18) is undefined.
- (b) §1-6 attaches "정칙화 영향" to sentences that use the 3.0 V end-point capacity. It is absent.
- (c) §1-6 also requires "확산 계수가 조성에 따라 변하지 않는 입자". It is absent.
- (d) The slow share is 10 %, and the registered check at 20 % is not mentioned (`c3b_map.csv`, `M_over_w_3_w02`). It matters in two of twelve cases: O8 at r_w 3 goes from 48.8 to 33.1 %, O2 at f_w 10⁻⁴ from 66.8 to 61.9 %. The rest move by at most 1.2 points.
- Fix: one line under the operation table giving the charge and hold voltages; add "정칙화 영향 · 확산 계수 일정 · 느린 입자 10 % (20 % 로 확인한 열둘 가운데 둘은 5 – 16 %p 달라짐)" to the conditions. Also, "느린 줄은 76 h 까지" belongs to C3c only; C3b has no slow-diffusion rows.

**B6. "끊긴 입자와 구별되지 않는다" — sentences 5 · 6, L182–183**
- This is true for remaining capacity only. In the same runs the third-cycle coulombic efficiency is 1.0000 for truly disconnected particles, but 0.991–0.994 at r_w 30, 0.992–0.998 at r_w 100 and 0.996 at f_w 10⁻⁶, in the nine operations without a 24 h discharge hold. L111 itself reports this. The design's wording has the same gap.
- Fix: "이 절차로는 **남는 용량만으로** 끊긴 입자와 구별되지 않는다".

**B7. Conditions missing from the summary of the bounds — L14–15**
- The lower bound also needs the fresh share to return equally in every cycle; in H5 false death is 1.000 although the return ratio is constant. The upper bound needs that recovery not to grow. "고쳐 줄 때만 맞다" also ignores H1, where the uncorrected bound works.
- Fix: "신품 때 끊긴 몫이 있으면 … 고쳐 줄 때만"; "돌아오는 비율**과 신품 몫의 회복이** 사이클 수와 무관함을".

**B8. "많아야 6 %" and "에서만 버틴다" — L64, also L15 "거의 늘 0"**
- 6 % is the largest **group average**. Single cases reach 93 % (H2, first-cycle step, 1 % scatter, zero capacity error) and 57 % at 0.2 % error.
- The first-cycle step is not the only shape that holds. At 0.2 % error and scatter 0 · 0.3 · 1 · 3 %, a late step in H1 gives 69 · 45 · 23 · 41 %, against 43 · 43 · 47 · 61 % for the first-cycle step. What sets the first-cycle step apart is that scatter does not hurt it.
- Fix: "묶음 평균으로 많아야 6 %"; "**셀 사이 흩어짐을 타지 않고** 버티는 것은 신품 몫이 없고 접촉이 첫 사이클에 한꺼번에 끊긴 꼴뿐이다".

**B9. C3d omits the loss size — L168–169**
- The counts 48 · 37 · 30 · 6 are C1's verdicts at a loss of **0.293** only (§4-9). At losses 0.5 and 0.75 the stored `c1a_verdicts.csv` gives 38 and 36 cells instead of 48 (1 ms, 0.1 mV) and 8 instead of 6 (10 ms).
- Fix: "손실 0.293 에서" in front of the counts, and after "많아야 6 칸": "(손실 0.5 · 0.75 에서는 1 ms · 0.1 mV 가 38 · 36 칸으로 줄고 10 ms 는 8 칸이다)".

**B10. Detection limits for the harder cases are not reported — L31, table**
- §4-6 rule 3 asks for r\* separately for other particle sizes (G5), a mixed press (G6) and poor contact (f_r 0.1), to narrow the readable conditions. `c3c_detect.csv` has them. All six readable cells stay within 5 %; the largest is 4.0 % (충전 0.5 비관, returning particles twice the size with ten times slower diffusion).
- Fix: one sentence saying so, and in L31 "(한 종류만, 접촉이 온전히 돌아왔을 때)".

**B11. "한 숫자로 말하는 규칙은 거의 늘 틀린다" — L66.** 288 of 432 is two thirds. Fix: "셋 가운데 둘에서 틀린다".

**B12. "그때는 식으로도 깨진다" — L62.** It breaks only if the extra recovery exceeds the disconnected share that did not return. Fix: "깨질 수 있다".

**B13. The list of sentences not to use — L189.** It omits one the design rules out whatever the result (one-page summary, line 56): "ASSB 에서 접촉 손실과 활물질 손실이 갈린다". Fix: add it.

---

## C. 헷갈림 — likely to be misread (small)

- **L198** "저항형 5.8 %p" is after setting values above 100 to 100. Unclipped, the largest is 6.0 (O9, r_w 30). Add "(100 넘는 칸은 100 으로 놓고)".
- **L154** "방전 접근은 거꾸로다": only the order of the SOCs reverses; the trade-off is the same. → "방전 접근은 SOC 순서만 거꾸로다".
- **L111** "O8 · O10 · O12 만 0.999 이상" is true for r_w 30 and 100. At r_w 10, O11 also reaches 0.9998.
- **L32** "거짓 주장을 내지 않은" means "with probability at most 0.05"; the main cell has 0.024. → "거짓 주장을 0.05 이하로 낸".
- **L30** D is the difference between the **changes since pressing** (§4-2). This matters to anyone using two real cells.
- **L116** starts at 2 단 without saying what 1 단 is, and 2 단 lacks its tail from §4-7 ("느린 입자일 수 있다 · 어긋남을 따로 잴 것"). △ was added after judging but is not marked `[사후]`.
- **L164 and L203** 140–170 h comes from the returned-particle rows; 140–146 · 159–164 h comes from the rows where nothing returns. Say so, or use one range.
- **L6** cites 설계서 §12-3, which does not exist yet.

---

## Checked and found correct

- **C3a:** every cell of the table; 15,552 × 4; 288 of 432 and the seven other pairs; the 589 contradiction rows and their description (recounted case by case); 43–61 % and 14–24 % (as group averages).
- **C3b:** all 144 map values and all 72 crossing entries; 82 %, 98 %, 17 %, 106, 100.0–104.3, 4.7; coulombic efficiency 0.989 and 0.991–0.998.
- **C3c:** all 18 rows (apart from A1); the 54 D values and their bold marks; 2 · 3 · 1 readable cells; +1.09 mV, 0.024, 1.21 mV, 5.6 % (linear estimate); offset numbers; capacity gains 4.6–5.2, 0.8–1.9 and 4.1 %; the 2 h results (5–6 cells, 0.053); the comparison with C1's model; 140–170 h.
- **C3d:** all six rows, recounted from the stored table.
- **Sentence table:** the operations and interval ends in sentences 3–6 are right and always use the cautious end; resistive and reactive values are not mixed; sentences 7 · 8 name exactly the six readable cells. Only the conditions above are missing.
- **Prediction table:** 34 of 36; 1.05 mV; 5.8 and 4.4 points; the rest of the rows.
- **L200's explanation** (the largest of many draws). The log computes it only for false comfort, but my 200,000-draw runs of the worst rows support all three: 0.012, 0.023 and 0.085 against the drawn 0.019, 0.043 and 0.108.
- **Records:** plumbing numbers, test counts 64 · 49 · 25, mutation counts 54 · 42 · 31 (all caught), run counts, failures 0, clock times.

## Not checked

- I did not re-solve the particle model. Everything in C3b and C3c rests on the stored outputs being right.
- The literature statements behind the design, and the original C1 through-thickness runs (I used only the stored comparison and tables).
- `verify_judge/`, `verify_solver/` and the three placeholders, as instructed.
- The new composition code and whatever table it produces.

I changed nothing in the repository. My scripts are in `/tmp/claude-0/s/949229781174/scratchpad/assb-truth/c3/read_check/work/`.
