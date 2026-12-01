---
title: "FC 프롬프트 — W_ad Ag–C|Li 계면 사전등록 덧붙임 2 (B8a Li₃Ag | Li) + 도구 (S0b · B8a 덧붙이기 · 옛 S0 기록 허용 목록) 반박 — 보낼 곳 = agy"
date: 2026-12-01
updated: 2026-12-01
tags: [review, wad, interface, uma, prereg, addendum, agy, prompt, letter]
letter: FC
track: wad
channel: agy
kind: prompt
status: 보냄 · 회신 받음 2026-12-01 (agy · ⚑보조 · GO 조건부) · 처분표 claude_FC_reconcile_wad_agc_li_b8a_addendum2_2026_12_01.md · Codex 는 토큰이 열리면 같은 글
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = W_ad (Ag–C | Li 계면 · U 단계). 대상 = 사전등록 `db/properties/wad_agc_li_interfaces_prereg_2026_12_01.json` 의 키 `⏩_덧붙임_2_B8a_Li3Ag_2026_12_01 (결과 전 · 계산 0 건)` ·
> 결정 `D-2026-12-01-wad-agc-li-prereg-addendum2` (active · 사용자 비준 12-01 저녁) · 도구 `tools/wad/agc_li.py` (sha256 f7d98abd… · selftest 175 · 변이 79/79) · 블록 노트 `kb/projects/wad_agc_li_u_stage_blocks_2026_12_01.md` (열린 질문 Q12 · Q13 · Q16).
> 지금 상태: gabia 블록 1 통과 (Li₃Ag 기하 보고) · kgy S0 도는 중 · S0b 는 S0 뒤 자동 · 블록 2 · B8a 덧붙이기는 그 뒤. **B8a 덧붙이기 전에 회신을 받는다.**
> 회신은 `agy_FC_reply_wad_agc_li_b8a_addendum2_2026_12_xx.md` (kb/reviews) 로 원문 보존 (`요청:` 역링크) · agy 판정은 ⚑보조 · 반영할 것은 결과 전 덧붙임 3 으로.
> ⛔ 이 글에는 에너지 · W 값을 싣지 않는다 (기하 사실 · 규칙 · 도구 동작만) · 기계 이름 · 주소는 뺐다. ⬇ 아래 **보내는 글** (영어) 만 발송한다.

---

**[W_ad · Ag–C | Li interfaces · U stage] Pre-registration addendum 2 (written before any result): a Li₃Ag | Li pair (B8a), its lattice step, and the tool changes — please check the geometry rules, the coherent/incoherent switch, and that nothing can be tuned after results**

## 0. What we are asking

We pre-registered a set of metal | electrolyte and metal | metal interface pairs. Their work of adhesion is computed first with a machine-learned potential (UMA with D3 dispersion, the "U stage"). DFT single points come later, as a separate stage.

Addendum 2 adds one pair before any energy has been computed:
- the intermetallic **Li₃Ag** (Materials Project mp-865875, Fm-3m, the D0₃ ordering of a bcc lattice) **against Li metal**, named B8a.

Please check five things:
- (a) the rule that identifies Li₃Ag as a bcc superlattice, and the choice of face;
- (b) the rule that decides whether the pair is treated as coherent or incoherent;
- (c) the cell-matching choice the tool had to make because the pre-registration has no entry for this pair;
- (d) that adding this pair cannot bias the other pairs or the comparison table;
- (e) that no rule can still be tuned after results.

For each question give a verdict (OK / change / ill-posed) and a severity:
- P0 = the quantity or a comparison is ill-defined
- P1 = a result could be biased or misread
- P2 = clarity or robustness
- P3 = nit

## 1. Context (condensed)

- **Quantity**: work of adhesion per pair from fixed-cell slab models. U stage: UMA + D3 relaxation with the same masks, thickness and vacuum rules for all pairs.
  - The coherent workflow uses the maximum over a fixed set of in-plane registries.
  - The incoherent workflow uses a supercell match within a fixed strain limit, a "mean-type" W over a fixed 9-point overlap scan, and no extra coherent registry points.
- **Lattice step S0**: every phase gets a DFT lattice constant before any interface is built.
  - Fixed-cell points at ±6 % volume (7 points), then a third-order Birch–Murnaghan fit, then ions only relaxed at V₀ (no variable-cell relaxation).
  - Coherence between two phases is decided from these S0 lattices: mismatch ≤ 1 % → coherent pair, otherwise incoherent.
- **Results-before discipline**: the pre-registration file is bound by sha256 in the tool. Every change is a separate addendum key plus a ratified ledger decision, and the tool binding is updated in the same commit.

## 2. Addendum 2 (fixed before results)

1. **Rule (a), bcc superlattice test**: the structure counts as a superlattice of bcc if an affine map to an ideal bcc parent has a maximum principal stretch ≤ 1 % and every atom lies within 0.3 Å of a bcc site (one atom per site).
   - The fcc reading of the same structure needs a 58.7 % stretch, so the test rejects it.
   - For mp-865875: stretch 0.0 %, max deviation 0.0 Å, one-to-one, parent a = 3.2019 Å (geometry only).
2. **Face**: the parent bcc (110).
   - In D0₃ the fcc translation (½, 0, ½) maps neighbouring (110) planes onto each other, so every plane has composition Li₃Ag (stoichiometric, non-polar).
   - Plane spacing 2.264 Å; in-plane cell 6.404 × 4.528 Å.
3. **Coherence**: decided by the rule in §1 from the S0 DFT lattices of bcc Li and the Li₃Ag parent.
   - The Materials Project lattices suggest about 7 % mismatch (incoherent), but the decision uses S0 values only.
4. **S0b**: Li₃Ag gets its own lattice step (primitive 4 atoms, the same 7 points, the same settings and k-point rule). It runs separately after the running S0 set and does not touch it.
5. **Slabs**: Li₃Ag four (110) planes (≈ 6.8 Å), Li(110) five layers, starting separation 2.43 Å (the same Li–Li starting value as another Li-based pair). Relaxation decides the final gap.
6. **Stage**: B8a enters the U stage only. Whether it enters the DFT stage is decided later by the owner.
7. **Binding**: the tool binding was updated in the same commit as the addendum.

## 3. Tool behaviour that the addendum does not spell out

- **Old S0 records**: S0 started under the previous pre-registration version.
  - The tool accepts S0 records made under that version only when today's file, with exactly the addendum-2 key removed, reproduces the old file byte for byte.
  - The acceptance reason is written into the plan.
  - Any other version, an unfingerprinted file, or an S0b record made under the old version is refused.
- **Adding B8a**: one command writes a separate B8a plan and one job.
  - The main plan, the other jobs and the queue runner do not change.
  - The running queue picks the job up at its next turn; B8a waits behind the other pairs' ready jobs.
  - If B8a violates a rule, it is recorded and only B8a stops.
- **Q12, cell-matching index (no pre-registered entry for this pair)**: the other pairs use the pre-registered maximum index per pair.
  - A geometry-only scan over the plausible lattice range gives no match within the 3 % strain limit at index ≤ 7, so the smallest match is always at index 8 (≈ 232 Å²).
  - Index 8 would sit exactly at the edge, so the tool set the cap to 12. It still picks the smallest-area match that passes.
- **Q13, cell size**: the incoherent cell is ≈ 232 Å² (25.6 × 9.1 Å, near-isotropic strain ≈ 1.6 %): 263 atoms for the adhesion model and 435 atoms for the thickness control (other pairs 35–380). The potential handles this size within the memory guard.
- **Q16, queue order**: B8a waits behind the other pairs. If a shared-GPU exception for this queue ends first, B8a may not finish in this run, and a later standalone run would need a new decision.
- **Two bugs fixed before any run** (no values involved):
  - a job-kind label that would have stopped the queue after its first job;
  - a stretch computed with a symmetric-matrix eigensolver on a non-symmetric matrix. Same value for ideal lattices; it only matters for strained ones.

## 4. Questions

1. **Rule (a) and the face**: is the affine-stretch + site-distance test a sound and specific way to call Li₃Ag a bcc superlattice? Is bcc (110) the right face for a fair comparison with the other pairs' faces? Would you pre-register a second face?
2. **Coherence switch**: is deciding coherent vs incoherent from S0 lattices with a 1 % threshold sound, given the 7 % estimate? Does mixing a coherent-workflow pair and an incoherent-workflow pair in one comparison table need a rule (separate columns, a flag, no direct ranking)?
3. **Q12**: is "smallest-area match within 3 % strain, index cap 12" free of results-dependence and comparable to the other pairs' pre-registered indices? Would you fix the index to 8 instead, or require two matches and take both?
4. **Q13**: could the larger cell (263 / 435 atoms vs 35–380) bias W through finite-size or strain effects? Is a check needed before B8a enters the table?
5. **Old S0 acceptance**: is the byte-equality rule ("today minus the addendum key = old file") a safe way to keep S0 results made before the addendum?
6. **Q16 and completeness**: if B8a cannot finish in this run, should the U-stage table be closed without it (marked missing) or wait? Please pre-register one answer.
7. **Still tunable after results?** Is any choice above still open in a way a reader could adjust after seeing W? Examples: the matching cap, the starting separation, the slab thickness, the overlap grid.

## 5. Not in scope

Energy or W values (none exist yet), the DFT stage, literature comparisons.

---
_이 아래는 보내지 않는다 (기록)._ 회신 `agy_FC_reply_wad_agc_li_b8a_addendum2_2026_12_01.md` · 처분 `claude_FC_reconcile_wad_agc_li_b8a_addendum2_2026_12_01.md`.
