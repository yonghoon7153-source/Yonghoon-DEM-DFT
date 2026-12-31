---
title: "HG 프롬프트 — 소듐 전해질의 환원 차례 1 단계: 결과를 열기 전에, 판독 도구가 정한 규칙대로만 말하는지 — 반박 두 곳 (Codex · agy 같은 글)"
date: 2027-01-01
updated: 2027-01-01
tags: [review, sib, sodium-ion, reduction, orca, reader, codex, agy, prompt, letter]
letter: HG
track: SIB
channel: codex
kind: prompt
status: 회신 둘 반입 (Codex 01-01 01:22 · agy 01:23 ⚑보조 · 둘 다 NO-GO) · 대조표 kb/reviews/claude_HG_reconcile_sib_stage1_reader_2027_01_01.md · 판독 도구를 새로 썼다 · 기준 커밋 ab581c92c · 연 결과 0 건 — 본문 sha256 196a8d9e1ed411d8a96b6108f82f66716c102ebe95359e289854ce5de62cd59b
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = SIB (1저자 = 진홍 · 계산 쪽 결정 = 사용자). 대상 = 판독 도구 `tools/sib/red_read.py` 와 목록 러너 `tools/sib/red_list.py`. 설계는 HF 에서 봤고 (개정 1 비준), 이번에는 그 규칙을 옮긴 코드만 본다.
> 근거 논문 = `db/properties/sib_reduction_order_estimand_2026_12_30.json`
> **반박 두 곳** — ⬇ 아래 `---` 다음 영어 본문을 **Codex 반박창과 agy 반박창 둘에 똑같이** 보낸다. 서로의 판정문은 붙이지 않는다.
> 회신은 `codex_HG_reply_sib_stage1_reader_2027_01_01.md` · `agy_HG_reply_sib_stage1_reader_2027_01_01.md` 로 원문 보존 (둘 다 본문에 `요청:` 역링크 = 이 파일) · agy 판정은 ⚑보조 ·
> 두 회신을 함께 반입한 뒤 대조표 `claude_HG_reconcile_sib_stage1_reader_2027_01_01.md` · 엇갈린 칸은 사용자에게 묻는다. 결과를 열기 전에 온 지적만 판독 규칙에 넣는다. 1 단계와 보충 세트가 다 올라오는 것은 01-02 쯤이다.

---

**[Sodium electrolyte · the program that reads stage 1 · HG] Does this reader say only what its rules allow? The results arrive in a day or two and nobody has opened them.**

We are sending this same text to two independent reviewers. If the other reviewer's reply to this letter is already in `kb/reviews/`, please do not open it.

## 0. What we are asking

Your review of the design (HF) led to amendment 1. We then wrote a new reader that follows it. **This letter is about the reader, not about the design.** The stage-1 calculations and a small supplement are running now and should finish around 2 January. No energy has been opened. A finding that reaches us before then can still change the program ahead of the result.

- **Repository** `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `claude/friendly-meitner-lldvar` · **baseline commit `ab581c92c`**.
- **Rules:** entry `D-2026-12-30-sib-reduction-order-amend1` in `db/governance/decisions.json` (field `rules_text`, Korean) and the card `db/properties/sib_reduction_order_estimand_2026_12_30.json`.
- **Code to review:** `tools/sib/red_read.py` (the reader, 799 lines) · `tools/sib/red_list.py` (runs the missing single points) · the job parser they build on, `tools/sib/red_orca.py`. The old `read` command of `red_orca.py` is not used for any verdict.
- **Sets:** `db/inputs/sib_reduction_2026_12_30` (20 species, 171 starts) · `db/inputs/sib_reduction_more_2026_12_31` (10 species, 33 starts).
- **Try it** (no ORCA needed; about 1 s and 25 s): `python3 tools/sib/red_read.py --selftest` · `python3 tools/sib/test_red_read.py`. The second one invents results for both sets and walks the whole way to the verdict. `tools/sib/fake_red.py` makes the invented outputs, so you can make your own.

## 1. What is read

One molecule X (EC, PC, FEC, VC, DMC, EMC) sits next to one Na⁺ and receives one electron. States: p (before), b (electron on the molecule, bonds intact), t (transition state, one per bond), o (that bond broken). Geometries are ωB97X-D4/def2-SVPD in C-PCM, energies ωB97X-V and M06-2X with def2-TZVPPD at dielectric constants 30, 10 and 65. The reader reports three things per molecule: the potential E₁ for taking the electron, the barrier B of each bond, and the energy of the broken form. An onset is given only as a *conditional score*, the highest potential at which 1/k = 1/k⁺ + (1 + k⁻/k⁺)/k_c reaches a set rate. If bond breaking is too slow, it says "not reached".

## 2. The rules, and what we decided while coding

Rules of the amendment, in the order in which they must act: required list of jobs → qualification of states and transition states → check of each functional (four bare molecules within 0.08 V of the published potentials, differences between molecules within 0.10 V of the reference) → usable combinations → pairs. Anything that could not be checked puts the pair on hold.

Details that the amendment left open. We fixed them before any result. Please judge them.

1. **Pairs in E₁ and B.** The sign must be the same for two functionals × three dielectric constants, and the mean of the two functionals at 30 must exceed 0.15 (V or eV). Exactly 0.15 does not pass.
2. **"Higher barrier"** is said only of a molecule for which every bond in the table was found, because a missed path could be lower. "Lower" needs no such condition.
3. **Score.** k_c is the sum over the bonds that were found, with the prefactor k_BT/h. A negative barrier counts as zero and the original value is kept. An order needs the same sign in 48 combinations (two functionals, three dielectric constants, two rates, and an outer reorganization energy of 0.5 or 1.0 eV chosen for each molecule separately) and a mean above 0.15 V for each choice of the outer energies. One "not reached" puts the pair on hold.
4. **Transition state.** One imaginary mode · spin below 0.5 on Na and at least 0.8 on the molecule · the named bond stretches most and its share of the mode is at least 0.2. The share is the projection of the mode on the bond divided by √2 times its length, so two atoms moving apart alone give 1. Eleven bond-breaking modes from a cheap method gave 0.48 – 0.96, and one other mode gave 0.05.
5. **Pushing.** For each functional, the lowest transition state is displaced both ways along the mode (0.20 Å for the atom that moves most) and relaxed. One side must close and the other must break the named bond. If not, that state is dropped and the next one is pushed.
6. **Reference.** DLPNO-CCSD(T) on EC, FEC and EMC, two states each. If (T) and (T1) differ by more than 0.05 eV in any of the six, all six use (T1). Two reference jobs whose Hartree–Fock energies differ by more than 2 × 10⁻⁴ Eh are treated as different electronic states and are not used.
7. **Basis on the ion.** If the diffuse functions change a species by more than 0.05 eV, both functionals use the full basis for it.
8. **Another molecule.** A bond outside the table that stretches beyond 1.30 times, or a new bond, removes the structure. A job counts as unfinished if its echoed input, dielectric constant, temperature, coordinates or single run do not match.
9. **Li⁺ control.** FEC must have a higher score than EC at one setting (dielectric constant 30, outer energy 0.5 eV, 1 s⁻¹). Sign only. If it is reversed, every Na⁺ pair is held and we ask.

**Words allowed at this stage:** "Compared as molecules bound to one Na⁺, X takes the electron at a higher potential than Y" and "the barrier of X is lower than that of Y". **Not allowed:** "breaks first", "in the electrolyte", a comparison with a measured onset, and any order between the salt and the carbonates.

## 3. What we tested, and why we still ask

The reader has 48 unit checks and 49 end-to-end checks. We broke the two programs on purpose in 62 places and the tests noticed all of them. The same person wrote the rules, the code and the tests, so a misreading of a rule would pass everywhere. In an earlier tool the real holes were found only by a reviewer who fed it made-up records.

## 4. Questions

- **Q1.** For each rule of the amendment and each item above: where is it enforced (file and line), and is it enforced fully, partly or not at all?
- **Q2.** Please feed the reader made-up results. Can you make it state an order that the rules forbid, or hide a check that failed?
- **Q3.** Missing data: a bond that was not found, one functional gone, a failed reference job, a species that never finished. Is "not found" ever read as "high", or "not checked" as "passed"?
- **Q4.** Is the count of combinations right (item 3)? Are some of them the same number under two names, or is one missing?
- **Q5.** Are the tests for a transition state (items 4 and 5) sound for C–O bonds in five-membered rings, where several bonds stretch together?
- **Q6.** Can a job end normally in the wrong electronic state and still pass (items 6 – 8, and the orbitals that `red_list.py` carries over)?
- **Q7.** `need` lists the missing jobs before any value is shown. Does that list, or anything the program prints, give away results?
- **Q8.** Which wrong but confident sentence is this reader most likely to produce?
- **Q9.** How likely is it that everything ends on hold? If you expect that, which rule is stricter than the question needs?

## 5. Reply format and constraints

- First line: **GO / conditional GO / NO-GO** for opening the stage-1 results with this reader. If conditional, say what must change first.
- Then findings P0 – P2, each with file and line, the concrete input that goes wrong, and the smallest fix. Mark what you reproduced and what you only read.
- Then short answers to Q1 – Q9, and the evidence as a ZIP (your reply as Markdown, scripts, outputs, `SHA256SUMS`), without local paths or account names.
- **Raw results may land in `db/raw` while you work, in folders whose names start with `sib_reduction`. Please do not open or print any energy from them.**
- Do not run ORCA, do not submit any job, do not modify the repository.
