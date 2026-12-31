---
title: "HH 프롬프트 — Zn–I₂ 전지 분리막의 바인더 (PVDF · PAA): 개정 10 으로 다시 쓴 판독 도구와 페이지가 정한 규칙대로만 말하는지 — 반박 두 곳 (Codex · agy 같은 글)"
date: 2027-01-01
updated: 2027-01-01
tags: [review, zn-battery, binder, dft, cluster, iodine, reader, codex, agy, prompt, letter]
letter: HH
track: zn-battery
channel: codex
kind: prompt
status: 회신 둘 반입 (agy 01-01 02:10 ⚑보조 — 사슬 4 는 조건부 GO · 나머지 NO-GO · Codex 02:11 — 넷 다 NO-GO) · 이미 낸 두 판정은 둘 다 맞다고 했다 · 대조표 kb/reviews/claude_HH_reconcile_zn_reading_tools_2027_01_01.md · 판독 도구를 고쳤다 · 기준 커밋 ab581c92c · 새로 연 값 0 건 — 본문 sha256 e80a4ae311ec6213aef4a7871dedce1a8458e24c189d7d9504a57998fd5903b8
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = Zn 배터리 (1저자 = 채정 · 계산 쪽 결정 = 사용자). 대상 = `tools/zn/lines/am10` 의 판독 도구와 페이지, 그리고 `tools/zn/lines/day_page.sh`. 규칙은 HD 에서 봤고 (개정 10 비준), 이번에는 그 규칙을 옮긴 코드를 본다.
> 근거 논문 = `db/properties/zn_step3b_binder_order_prereg_2026_12_28.json`
> **반박 두 곳** — ⬇ 아래 `---` 다음 영어 본문을 **Codex 반박창과 agy 반박창 둘에 똑같이** 보낸다. 서로의 판정문은 붙이지 않는다.
> 회신은 `codex_HH_reply_zn_reading_tools_2027_01_01.md` · `agy_HH_reply_zn_reading_tools_2027_01_01.md` 로 원문 보존 (둘 다 본문에 `요청:` 역링크 = 이 파일) · agy 판정은 ⚑보조 ·
> 두 회신을 함께 반입한 뒤 대조표 `claude_HH_reconcile_zn_reading_tools_2027_01_01.md` · 엇갈린 칸은 사용자에게 묻는다. 사슬 3 → 4 는 01-04 쯤, 바인더의 순서는 그 바로 뒤에 읽는다. 그 전에 온 지적은 결과 전에 도구를 고칠 수 있다.

---

**[Zn–I₂ cell · separator binder PVDF or PAA · HH] We rewrote the reading tools after your NO-GO. Do they now say only what the approved rules allow?**

We are sending this same text to two independent reviewers. If the other reviewer's reply to this letter is already in `kb/reviews/`, please do not open it.

## 0. What we are asking

In HD both of you told us not to read any binder value with the old rules and tools. On 31 December the 23 rules of amendment 10 were approved, and since then every reading tool of steps 2, 3, 5 and 6 has been rewritten. **This letter is about the tools and the pages they produce.** Two readings were made with them (section 3). The others are still closed: the chain length from three to four units (about 4 January), the comparison of PVDF with PAA right after it, then the iodine contacts and the maps. What you find before those dates changes the tool ahead of the result.

- **Repository** `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `claude/friendly-meitner-lldvar` · **baseline commit `ab581c92c`**.
- **Rules:** entry `D-2026-12-31-zn-binder-cluster-amend10` in `db/governance/decisions.json` (Korean, 23 rules, with the numbers in the field `machine`).
- **Code to review:** the folder `tools/zn/lines/am10` — `zn_rules.py` (shared rules), `zn_funnel.py` (reads the jobs), `zn_chain.py` (step 2), `zn_bind.py` and `zn_rank.py` (step 3), `zn_esp.py` (step 5), `zn_iodine.py` (step 6), the page makers `chain_page.py`, `order_page.py`, `esp_page.py`, `iodine_page.py`, and `zn_pack.py` (data tables sent with a page). `tools/zn/lines/day_page.sh` calls them in order.
- **How to run them.** The originals in `tools/zn` are pinned by calculations that are still running, so the new tools are put into a copy: `python3 tools/zn/lines/reading_fixes.py shadow <new empty folder>`. Inside that folder the tools sit in `tools/zn` and the page makers in `tools/zn/lines`. Each takes `--selftest` and needs less than a minute. `zn_esp.py` needs numpy, the drawing tools need matplotlib and Python 3.12. The copy uses links. If your system does not allow them, copy the files of `am10` over their namesakes in a throwaway clone.

## 1. The calculation in brief

Molecular fragments in a continuum solvent (r2SCAN-3c, SMD water, ORCA 6.1.1). Step 2 asks how many PAA units are enough. Step 3 replaces one water of [Zn(H₂O)₆]²⁺ by a binder group and compares PVDF, PAA as –COOH and –COO⁻, and cellulose. Step 5 maps the electrostatic potential on the fragments. Step 6 asks whether contact with I₂ or I₃⁻ is favourable. Every species is searched twice from independent starts (groups A and B). The search width of a species is the difference between the lowest free energies of the two groups.

## 2. What we decided while turning the rules into code

The rules left these open. We fixed them before the results. Please judge them.

1. **Missing width in step 6.** Rule 1 closes the whole table when a width is missing. For iodine we hold only the rows and pairs that contain the species, because rule 19 treats this step row by row.
2. **Missing check in step 6.** A failed single point with the hybrid functional or with the other Zn radius holds the row, like a failed SMD18 single point.
3. **Pairs in step 6.** The width of a pair uses the two complexes and the two fragments. The lone iodine species cancels.
4. **–COO⁻ in step 6.** A statement in favour of the –COO⁻ side must survive taking off 0.38 eV at the default Zn radius, and also taking off 0.30 eV together with the radius 1.39 Å. A statement against that side carries no such test.
5. **Equal free energies.** If several structures share the lowest G, the statement is made only if it holds for the energy of each of them.
6. **Received values.** A tool accepts an earlier result only as a closed record: rule version, seals of the sets, fingerprint, and the same structure label, job and energy. Reading incomplete data withdraws the earlier record.
7. **"No lasting contact found"** and **"fell off"** need every normally finished structure to have left. Failures or other shapes in between mean hold. The counts are printed.
8. **Sixth check of step 3** (five waters counted as four plus one). It is computed only for pairs that passed the first five. If the ranges of the two PAA arrangements overlap, both are computed.
9. **Four units.** The I₃⁻ species start with twice the usual number of structures. If their width still exceeds the limit, it is reported and not doubled again. If the change from three to four units also exceeds 0.05 eV, the tools stop and we ask the user before adding a fifth.
10. **Step 5.** The order of two sites needs both to be seen in at least two low-energy shapes. A site seen once is shown as an example. The hybrid check is computed only for PVDF and PAA, the one pair whose order may be stated. A spread above 20 kcal/mol between shapes stops the reading before any number is printed.

## 3. What has been read with these tools

- **Chain length** (`db/properties/zn_step2_chain_reading_2026_12_31.json`, page `docs/collab/zn_day05_2026_12_31.html`): from two to three units, two of five quantities change by more than 0.05 eV (exchange with –COO⁻ −0.067, I₃⁻ next to –COO⁻ −0.078 eV). Verdict: add four units.
- **Sulfate check** (`db/properties/zn_step3a_reading_2026_12_31.json`): going from the water-separated to the direct Zn²⁺–SO₄²⁻ pair gives −0.13 eV, while a Raman ratio implies about +0.006 eV. Verdict: does not agree. Claims in favour of –COO⁻ must therefore survive the corrections of rule 12.

The raw outputs are in `db/raw/zn_step2a_2026_12_24`, `db/raw/zn_step2d_2026_12_28`, `db/raw/zn_step2e_2026_12_28`, `db/raw/zn_step2f_2026_12_29` and `db/raw/zn_step3a_2026_12_28` (`python3 tools/zn/zn_collect.py --unpack <run> --to <folder>`). The chain reading also received a list of species whose lowest shape may have been missed, made by `tools/zn/lines/am10/shortlist_check.py`.

## 4. What we tested, and why we still ask

Each tool has unit checks, a walk from invented outputs to the finished page, and a list of deliberate breaks (more than 400 in all). The tests notice every break. The same person turned the rules into code and wrote the tests, so a misreading passes everywhere. In HD the real holes were found by made-up records, not by our tests.

## 5. Questions

- **Q1.** For each of the 23 rules: where is it enforced (file and line), and fully, partly or not at all? A table is best.
- **Q2.** Please feed made-up records to `zn_chain.py`, `zn_rank.py`, `zn_iodine.py` and `zn_esp.py`. Can you obtain a statement that the rules forbid, or hide a check that failed?
- **Q3.** Please recompute both readings of section 3 from the raw outputs with your own code. Do you get the same numbers, chosen structures and verdicts?
- **Q4.** Which of our ten decisions in section 2 are wrong or too lenient, and which are stricter than needed?
- **Q5.** The width of a difference is the larger of the root of the summed squares and the one-sided sum over the species that do not cancel (`joint` in `zn_rules.py`). Is the cancellation right in every place where it is used?
- **Q6.** Can a record from an older set, an older rule version or an incomplete run enter a later step?
- **Q7.** Please read the sentences that the four page makers can produce. Does any of them say more than the registered wording in the field `rules` and in the registrations `db/properties/zn_step3b_binder_order_prereg_2026_12_28.json`, `db/properties/zn_step5_esp_prereg_2026_12_28.json` and `db/properties/zn_step6_iodine_prereg_2026_12_28.json`?
- **Q8.** If PVDF and PAA cannot be separated, does the page say so in a way that an experimental partner will not misread?
- **Q9.** Which wrong but confident sentence are these tools most likely to produce?

## 6. Reply format and constraints

- First line: **GO / conditional GO / NO-GO**, separately for the four readings to come: four units · PVDF against PAA · iodine · maps. If conditional, say what must change before which reading.
- Then findings P0 – P2, each with file and line, the concrete record that goes wrong, and the smallest fix. Mark what you reproduced and what you only read.
- Then short answers to Q1 – Q9, and the evidence as a ZIP (your reply as Markdown, scripts, outputs, `SHA256SUMS`), without local paths or account names.
- **New raw results may land in `db/raw` while you work, in folders whose names start with `zn_step3b_` or `zn_step2g_`. Please do not compute or print any energy from them.** The sets named in section 3 are open.
- Do not run ORCA or any other calculation of energies, do not submit any job, do not modify the repository.
