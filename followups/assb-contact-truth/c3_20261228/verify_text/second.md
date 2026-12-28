# Second reading — changed sentences only

**Result.** The numbers hold: every figure I traced from the changed text to the corrected tables, the 86 outputs and the run records matches. Eight statements are wrong, mostly counts and record-keeping (1.1–1.8). Six are too strong or miss a condition (2.1–2.6).

Fix **1.1**, **1.2** and **2.1** first. 1.1 is the headline of all three documents, 1.2 is a false statement about the checks, and 2.1 states an extrapolation as a result.

"L" = `README_v2.md` line, "S" = `SEC12_3_v2.md` line.

## 1. Wrong

**1.1 "18 칸 … 가운데 6 칸에서 '돌아온 것은 끊겨 있던 입자다' 라고 쓸 수 있다" — L17, S3, STATUS L47**
- `c3c_cells.csv`: 3 단 stands in all 18 cells, each with its own tail, and S16 says so. Six is the number that also pass the pre-set line (30 Ω m², 10⁻⁶, r\* ≤ 5 %). The rewritten summary dropped that line.
- Fix: "18 칸 가운데 **6 칸**이 미리 그은 선 (저항 30 Ω m² · 면적 배율 10⁻⁶ 까지 견디고, 돌아온 몫이 5 % 여도 보임) 을 넘는다. 그 칸에서는 … 라고 쓸 수 있다. 나머지 열두 칸은 꼬리말이 더 좁거나 5 % 로는 안 보인다."

**1.2 "셋 다 우리 코드를 열지 않았다" — L232**
- Not true of the text reading. I opened `c3_protocol.py`, `c3b_run.py`, `c3d_run.py`, `c3_ledger.py` and the change to `c3_judge.py`. The judge-side note says it opened none. The solver side had no note when I looked.
- Fix: "판정 쪽은 우리 코드를 열지 않았다. 글 읽기는 절차의 정의를 확인하려고 코드 일부를 봤다." Add the solver side from its own note.

**1.3 "어긋난 것은 셋이고" — L23**
- Two predicted tails also changed (L219, S20): 충전 0.8 낙관 r_P 100 → 30, and 충전 0.2 낙관 f_P 10⁻⁶ → 10⁻⁴. The first is a readable cell, so sentence 7 carries a narrower tail there than predicted. The design had marked both as uncertain.
- Fix: "어긋난 것은 넷이고 …", adding "꼬리말의 두 값 (충전 0.8 낙관 r_P · 충전 0.2 낙관 f_P)".

**1.4 "뽑기의 우연으로 정해진 자리 셋" — L243, S37**
- Four verdicts are listed: 방전 0.5 보통, 방전 0.5 비관, one auxiliary cell, one ledger cell. Fix: "넷".

**1.5 "활물질의 10 % 가 돌아와야 보인다" — L210**
- 10 is the test value. The solved r\* is 5.13 % for 충전 0.8 비관 and 9.77 % for 방전 0.2 비관. Fix: "r\* 가 5 % 를 넘는다 (시험값 10 % · 푼 값 5.1 과 9.8 %)".

**1.6 "막는 자리는 같다" — L224**
- 방전 0.5 at 10 mV gives 0.073 (closed form 0.071), above both the 0.05 limit and the design's "≤ 0.06". L182 ("세 자리") and S24 say it leaks. Fix: "**크게 새는** 자리는 같다".

**1.7 "(모두 §1-8 의 값)" — S7**
- §1-8 has the freeze hash, but `7920fb68…` and `17f70b60…` appear nowhere in the design. Fix: "(판과 freeze 는 §1-8 의 값)".

**1.8 "뽑기 대신 확률을 적분으로 셈했다" — L237**
- True for C3c only. By its docstring, the ledger part used its own random draws (200,000 for the worst rows). Fix: "다시 붙이기의 확률은 적분으로, 장부는 제 난수로 따로 뽑아 셈했다".

## 2. Too strong, or a condition is missing

**2.1 "더 오래 돌리면 문장 5 · 6 의 경계는 더 느린 쪽으로 옮겨 간다" — L120–121, S33**
- No fourth cycle was solved, and the drop is itself slowing: O3 at r_w 10 fell 8.2 points, then 4.6. If that slowdown continues, O3 is at 95.4 next cycle, not under 95, and at 93.9 the cycle after.
- The same extrapolation (mine) for the other boundaries:
  - O7 at r_w 10 and O1 at f_w 10⁻⁵ also end below 95. O5 ends on the line (94.8).
  - O1 · O2 · O9 at r_w 10 and O4 · O6 · O11 at r_w 30 settle at 96–100.
  - None of the 10⁻⁶ boundaries falls below 95. O9 at 10⁻⁵ shows no clear trend.
- Fix: "더 오래 돌리면 몇몇 절차 (O3 · O7 의 저항형 · O1 의 반응형) 에서는 경계가 더 느린 쪽으로 옮겨 갈 수 있다 (넷째 사이클은 풀지 않았다)". Drop the "그대로 곧게 이으면" sentence.

**2.2 The tail lacks its second half — L17, S3, STATUS L47**
- §4-6 rule 1 requires "(또는 접촉 면적 배율이 f_P 보다 작은)". My first-pass wording left it out too. Fix: "접촉 저항이 30 Ω m² (한 칸은 100) 를 넘거나 접촉 면적이 본체의 10⁻⁶ 보다 작은 매우 느린 입자".

**2.3 "판정은 4 단의 코드 잘못 하나를 찾아 고침" — L48, S26, S36, STATUS L47**
- `verify_judge/NOTE.md` did find the difference, but did not call it an error. It lists the offset sign under "Rules that need a decision", and calls its listed disagreements "not a rule error".
- Fix: "판정 쪽 검산이 '정해야 할 읽기' 로 짚었고, §4-5 의 '늘' 에 비추어 코드의 잘못으로 보고 고쳤다."

**2.4 "문장 1 은 r_w 0.3 으로 (O2 – O8 · O10 · O11)" — S14**
- This misses README sentence 4's condition "저항형 느린 입자만 있다고 놓을 때". Without it, the next clause ("O12 를 뺀 모두는 … 문장 1 을 못 쓴다") contradicts it. Fix: add the condition, and write "f_w 쪽 문장 1 은 O12 에서만 쓴다".

**2.5 "접촉이 10 배 나쁘면 조성을 못 읽는다" — S35**
- Eight of the 18 cells pass with those particles included. Fix: "열여덟 칸 가운데 열에서 못 읽는다".

**2.6 "나머지 다섯 칸은 46 – 105 Ω m² 까지 버틴다" — L174, S31**
- The 105 is 충전 0.8 보통, whose tail already says 100, so its margin is 5 %. Fix: add "(105 는 꼬리말이 100 인 칸이라 그 여유도 5 % 뿐이다)".

## 3. Contradictions between the three documents

- **What differed from the predictions:** README says three things, STATUS two, SEC12_3 lists more (S20–S25). Use one list, with 1.3 included.
- **Six cells or eighteen for 3 단:** S3 against S16, and L17 against the README table (1.1).
- **Sentence numbers:** see 4b.
- **S40** "고치는 것 하나 — … 그대로 맞고" announces a correction and makes none. → "고칠 것은 없다 —".
- Nothing else conflicts: which cells are readable, r_P values, 8 composition cells, 30.4 / 5.5 % / 3.5 %, hours, test and mutation counts.

## 4. The three most likely to be misread

- **a. L17**, as in 1.1: the summary says 6 cells, while the table's 3 단 column shows ○ in all 18.
- **b. "문장 1" and "문장 3" in SEC12_3** follow §3-3's numbering. README's sentence 3 is the O12 sentence, and §3-3's sentence 3 is README's 5 · 6. S19 sends the reader to the README for the wording. Fix at each use: "§3-3 의 문장 3 (README 의 5 · 6)".
- **c. L19 "돌아온 만큼은 죽은 것이 아니었다"** will be read as "that much of the loss was contact loss". What returns can include particles disconnected since the cell was new, which were never part of the loss. Fix: "'돌아온 용량은 죽은 활물질의 것이 아니었다' 까지만 답한다. 그 용량이 모두 사이클에서 잃은 것도 아니다 — 신품 때부터 끊겨 있던 몫이 섞일 수 있다."

## Holds

- **The code fix:** in `c3c_cells.csv` only `rung4`, `min_cover` and `n_cover` changed. 9 → 8 in the main reading, two dropped in the auxiliary ones, none added.
- **Post-hoc numbers** in README and SEC12_3 match 86a, 86b and 86c, including the explanation of why w_F is stricter.
- **Recomputed:** thresholds 0.55 / 2.3 / 9.1 mV, the ledger value 0.039 (the 0.038 in the judge-side output is a different row), and the ≤ 0.5-point change for the 24 h holds.
- **Records:** tests 72 · 49 · 25, mutations 60 · 42 · 33, 7 failures before the fix, stop-rule values, commits and clock times in SEC12_3.
- **The new operation lines** (L96–97) agree with the protocol definitions.

## Not checked

- "풀이는 모두 같음" (L48) and "72 칸의 판정이 하나도 다르지 않다" (L246, S36). They rest on the solver check and run/87, which I did not have.
- That C1–C3 are all the stages `DESIGN_v1.md` set (S42).
