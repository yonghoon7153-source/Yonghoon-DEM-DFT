# DPC volumetric cap — CLAUDE.md 에서 발췌한 전문

> CLAUDE.md 의 컨텍스트 예산을 위해 본문을 옮긴 것.
> 구속력 있는 줄은 CLAUDE.md 에 원문 그대로 남아 있다.
> 발췌 도구: `scripts/context_budget.py` (제약 유실 시 거부).

### ★ DPC volumetric cap × resolved-grain — CROSS-CHECK (2026-06-09) ★
Built DPC (Drucker-Prager + divergent hardening cap) as `--model dpc` in
scripts/mpm_dem_match.py (servo wall, --heckel pure-SE calibration, --e-se to
swap real E=24 vs softened 1.53).  VERDICT: **the volumetric cap does NOT fit
the resolved grain.**  Full finding + data: docs/mpm_dpc_cap_crosscheck.md +
docs/data/mpm_dpc_heckel_sweep.csv.
  • Physics: a volumetric cap = particle VOLUME shrinkage.  SE (LPSCl) is a
    solid, bulk modulus 24 GPa ≫ 300 MPa → particles don't densify internally;
    powder densifies by rearrangement + isochoric shape change.  So the cap is
    unphysical for resolved grains → it makes the bed compact MORE, not less.
  • Data (pure-SE Heckel 100/300/600 MPa, servo): champion (E=1.53, no cap)
    300→11%; ADD cap → 300→0.8% (WORSE).  E=24+cap under-densifies low-P
    (100→26-35% vs Heckel ~14%, real E too stiff).  Neither E matches Heckel
    with the cap.  Empirically confirms the old note "cap doesn't fit
    resolved-grain: void-fill is isochoric shape-flow."
  • Where the cap IS correct: HOMOGENIZED REV (cap_compaction_heckel.py, 나) —
    point=powder-with-voids, volumetric compaction = void reduction → clean
    Heckel 13.9/10/8.3.  Frame [5] division: resolved-grain champion = TREND;
    homogenized DPC = ABSOLUTE; DEM = transport.
  • ⇒ softening E_eff=1.53 is IRREDUCIBLE for the resolved grain (lumps the
    contact-network jamming the continuum lacks).  "real E + cap = 더 맞는 물리"
    NOT realised here.  NACC has the same volumetric-hardening flaw → skip for
    resolved grain.
  • Small-SE trend reported BRACKETED [rigid DEM ~21% upper, plastic-continuum
    ~0.9% lower]; gap = quantified missing jamming (frame [1] LIMIT).
  • `--model jam` DONE (2026-06-09): tried density-dependent jamming (no
    particle shrinkage).  Shear-jam (σ_y/frac^k) FAILED — a diverging SHEAR
    yield can't resist the VOLUMETRIC wall load (600 still collapsed, phimin
    no effect).  Bulk-jam (la_eff=la/frac^k, packing bulk modulus diverges at
    φ_max) ENGAGES (phimin moves 600, no collapse) but OVER-stiffens (pure-SE
    36/27/22% vs Heckel 14/10/8) — continuum has no self-consistent local
    packing density.  Champion baseline same harness: 31/7/0.8 (also no
    Heckel match, collapses @600).  ⇒ TRIPLE-CONFIRMED (cap/shear-jam/bulk-jam):
    resolved-grain continuum MPM CANNOT reproduce the experimental Heckel —
    compaction Heckel is a contact-network phenomenon (DEM + homogenized-REV
    DPC own it); MPM owns MORPHOLOGY (champion ≈ SEM).  softening irreducible
    at BOTH plastic (cap fails) and elastic (real E under-densifies) levels.
    → "DEPICT SE with this tool" = the MORPHOLOGY (mpm2d_morphology.py /
    mpm2d_PS_pressure champion harness), NOT the Heckel porosity number.
    Full record: docs/mpm_dpc_cap_crosscheck.md.

