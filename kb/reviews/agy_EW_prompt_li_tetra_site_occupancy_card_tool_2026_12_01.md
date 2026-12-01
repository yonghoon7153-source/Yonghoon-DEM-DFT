---
title: "EW 프롬프트 — ③ Li 사면체 자리 체류 분율 카드 + 도구 (tetra_site_occupancy.py) 반박 · 판독 규칙 세 칸 결과 전 — 보낸 곳 = agy 만"
date: 2026-12-01
updated: 2026-12-01
tags: [review, ionic, md, site-analysis, argyrodite, estimand, card, tool, agy, prompt, letter]
letter: EW
track: dft-baseline
channel: agy
kind: prompt
status: 발송 2026-12-01 (사용자 · agy 만) · 회신 받음 12-01 — Codex 에는 보내지 않는다 (사용자 12-01 — Codex 토큰이 열리면 사용자가 알려 준다)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = 우리 DFT 기준선 (1저자 = 사용자 · 통지할 제3자 없음). 대상 = 카드 `db/properties/li_tetra_site_occupancy_estimand_2026_12_01.json` (결정 `D-2026-12-01-li-tetra-site-occupancy` · active · 결과 전) + 도구 `tools/ionic/tetra_site_occupancy.py` (커밋 `8c1a48f47` · selftest 124 · 음성 61 · 변이 46/46 red) + 러너 `tools/modelc_v3/run_highT_reseed.sh` comp1 가드.
> **보낸 곳 = agy 만** — 한 곳 회신만 받는다 (kb_wiki '한 곳만 반입' 경고는 이 사유로 남긴다 · 대조표는 agy 한 곳 처분표). agy 회신은 ⚑보조.
> 회신은 `agy_EW_reply_li_tetra_site_occupancy_card_tool_2026_12_xx.md` (kb/reviews) 로 원문 보존 (본문에 `요청:` 역링크).
> ⛔ 이 카드의 양은 아무도 안 봤다 (카드 `results_seen` = 10-14 탐색 판독 한 궤적의 '면 위' 몫만). 합성 궤적의 p_k 는 시험 잡음이다 — 이 글에 값을 싣지 않는다. ⬇ 아래 **보내는 글** (영어) 만 발송한다.
> Q6 의 판독 규칙 셋과 Q7 의 길이 처분은 **아직 카드에 없다** — 회신을 본 뒤 카드 개정 1 (결과 전) 로 적고 사용자 비준을 받는다.

---

**[Li tetrahedral-site residence · argyrodite MD] Card plus analysis tool for type-0–5 site occupancy and 24g-near residence — please review the tool's interpretations and three readout rules before any trajectory is analysed**

## 0. What we are asking

We pre-registered a report-quantity card and wrote the analysis tool **before analysing any trajectory**. Writing the tool exposed places where the card was silent; the tool picked an interpretation for each, and the readout stage still has three rules the card leaves open. Please judge whether the interpretations are sound and whether the proposed readout rules are the right ones.
For each question give a verdict (OK / change / ill-posed), a severity (P0 = the quantity or the comparison is undefined, or the tool measures something else · P1 = a result would mislead without the change · P2 = wording or minor), and a concrete change. End with **GO / NO-GO** for analysing trajectories with this tool and these rules. Do not run calculations.

## 1. Context

- Two argyrodite cells from UMA machine-learned-potential MD (uma-s-1p1, omat task; Langevin NVT, dt 2 fs, friction 0.02, 5 ps equilibration, 200 ps production, frames every 100 fs = 2,000 frames; seeds 2, 3, 4; 600 / 800 / 1000 K; original cells, no tiling):
  - **comp1**: 52 atoms, Li24 P4 S20 Cl4, cubic a = 10.055 Å, no Cl on the 4d-type free-anion site.
  - **modelc**: 62 atoms, Li27 P5 S22 Cl8, a thin 60° cell 7.007 × 7.007 × 35.036 Å, Cl on 60 % of the 4d-type sites (counted from P-coordination geometry).
- **Quantity A** — p_k(T): the fraction of Li-frames in which a Li is assigned to a tetrahedron of type k = 0–5 (Morgan 2021 classification). Tetrahedra are built from the **ideal F-43m anion framework** fitted to each cell; each real anion is paired with the nearest ideal site, and the pairing must be one-to-one (G1 stops otherwise). Vertices follow the paired anions' instantaneous positions (site-analysis 1.11.0 polyhedral sites, reference centres). Vertex labels come from P-coordination geometry (16e = bonded to P · 4a = six P around, octahedral · 4d = four P around, tetrahedral). Types 2 and 5 have the same vertex set and are split by the shared-face rule (the face with only one free anion contains 4d → type 5, whose face centre is the 24g position; contains 4a → type 2). A commitment radius r_c = 0.5 Å (sensitivity 0.3 and 0.7 Å) suppresses fly-through assignments.
- **Quantity B** — q(r): the fraction of Li-frames in which a Li stays within r of a type-5 shared-face centre (24g) for at least two consecutive frames (200 fs); r = 0.5 Å main, 0.3 and 0.7 Å sensitivity.
- **Gates**: G0 tool committed before results + selftest; G1 tetrahedron count per cube 4 · 16 · 48 · 4 · 16 · 48 (comp1) and the 5-formula-unit equivalent for modelc, one-to-one pairing; G2 ≥ 99.9 % of Li-frames assigned; G3 type-0 (inside PS₄) occupancy = 0; G4 stationarity: p_5 and p_2 each differ by ≤ 0.05 between the first and last 100 ps of a run; G5 at least two seeds passing G4 per (system, T); G6 framework rigidity per run (our existing framework-MSD gate, β < 0.3 on the 2–50 ps window).
- **Comparison** (the card's wording): Δp_k = p_k(modelc) − p_k(comp1) and Δq(r) at the same T, reported with the three-seed range (min–max). "Larger / smaller" only when the two systems' seed ranges do not overlap; otherwise "not distinguished with this number of seeds". Only relative statements between the two systems are made.
- Files (if you have the repository): the card above, the tool `tools/ionic/tetra_site_occupancy.py` (its docstring lists what it cannot do), the runner `tools/modelc_v3/run_highT_reseed.sh`, background `litdb/papers/morgan2021_anion_disorder_superionic_mechanism_li6ps5x.md`.

## 2. Interpretations the tool made where the card was silent

1. **Pairing configuration.** The card says anions are paired with the nearest ideal site but not *which configuration* is paired. Pairing on a single 600–1000 K frame failed G1 in 40 of 40 synthetic 1000 K-like frames (P–P neighbour ±10 % and P-coordination angle checks break). The tool pairs once on the **drift-removed time-averaged structure**; vertices remain instantaneous. If an anion migrates, the average blurs and G1 stops (or G6 catches it).
2. **Vertex images in the thin cell.** site-analysis unwraps vertices to the image nearest the reference centre; in the 60° modelc cell that margin is only 0.55–0.88 Å, so thermal motion flipped images and stopped the run as "too distorted" (3 of 6 tests on the real modelc V0 with 1000 K-like noise). The tool tracks framework displacements frame to frame, overrides each site's **private** `PolyhedralSite._unwrap` to follow that tracking, and cross-checks every vertex of every site in every frame (mismatch → G2 stop). This relies on site-analysis 1.11.0 internals (version pinned; a version change that stops calling `_unwrap` is caught by the cross-check).
3. **G2 is measured by geometric assignment** (each Li-frame must lie in some tetrahedron of the tracked framework), which is stricter than counting site-analysis's own assignments.
4. **q(r) "two consecutive frames"** is counted only when both frames are near the **same** 24g; passing two different 24g positions in two single frames counts as two spikes.
5. **Settings check.** Each trajectory is compared with the card's MD settings from the driver's own records (sidecar `aimd_results.json`; `run_meta.json` three levels up; the path `s<seed>/d0.00_cfg0/T<K>`). A **different** value → the run is "excluded"; a **missing** record → "unverified", recorded but not excluded. Friction, the UMA task and the thermostat type are not written by the driver anywhere, so they cannot be checked (the runner's fixed values are trusted).
6. Known limitation, not addressed: the tool counts **instantaneous structures with commitment**, not inherent structures (Morgan quenched each frame to 0 K). Motion inside the 100 fs save interval is not seen.

## 3. Questions

- **Q1 (pairing).** Is pairing on the drift-removed time-averaged structure sound? Can a partially mobile anion produce a pairing that passes G1 but is wrong, and if so what check would catch it?
- **Q2 (image handling).** Is overriding a private method plus a per-frame cross-check acceptable, or should the thin cell be handled differently (for example a tiled analysis cell, or vertices unwrapped once and then followed by the tool without site-analysis's unwrap)?
- **Q3 (G2).** Is the geometric-assignment definition of G2 the right one?
- **Q4 (q(r)).** Is the same-24g reading of "two consecutive frames" the intended one, and is two frames (200 fs) a sensible persistence threshold at 600–1000 K?
- **Q5 (settings).** Is "different → excluded, missing → unverified (kept)" the right policy, given that friction and the UMA task cannot be checked from files?
- **Q6 (readout rules — proposed, not yet in the card).**
  (a) Table per (system, T): the seed values, their mean and [min, max]. The headline Δ is the **difference of seed means**, labelled as such; the verdict is decided **only** by strict non-overlap of the two [min, max] ranges — touching or equal endpoints count as overlap ("not distinguished").
  (b) G6 per run: the framework gate is run on the same trajectory and its result is bound to the trajectory by sha256; a run with **no** G6 result cannot pass and is excluded (recorded).
  (c) G5 is applied after G4 and G6 exclusions; the ranges in (a) use only the remaining seeds (≥ 2).
  Are these rules right? What would you change?
- **Q7 (production length conflict).** Our run ledger records the existing modelc 800 and 1000 K trajectories as **100 ps** (the runner default) while another entry says 200 ps; the 600 K ones are 200 ps. We will read the files before stage 2. If 800/1000 K are 100 ps, which is defensible: (a) rerun modelc 800/1000 K at 200 ps (≈ 60 GPU-hours), (b) amend the card so both systems use 100 ps at those temperatures with G4 halves of 50 ps, or (c) compare at 600 K only? The first analysis stage is comp1 and modelc at 600 K, which does not depend on this.
- **Q8 (anything else).** Any way the quantity, the comparison or the tool remains undefined, or could still be tuned after seeing results?

## 4. Reply format

One block per question: `Qn — verdict · severity · reason (one paragraph) · concrete change`. Then anything outside Q1–Q8 you consider P0/P1. Final line: `GO` or `NO-GO` for analysing trajectories with this tool and these rules (if GO is conditional, say on which changes).
