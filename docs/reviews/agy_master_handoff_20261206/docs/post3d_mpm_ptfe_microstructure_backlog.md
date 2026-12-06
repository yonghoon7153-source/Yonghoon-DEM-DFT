# Post-3D MPM Backlog: Process-Induced PTFE Agglomeration & NCM Surface Coating

- **Recorded**: 2026-12-05 (from SDCP Rint ② manuscript discussion, Table S3 footnote `b`)
- **Trigger / Timing**: After 3D MPM (Suyoung 3D Wave 1C + Mixer + Coating Stage 3) is stabilized and validated.

## Scientific Motivation
- In Rint ② (fixed, identically dispersed pre-mixed scaffolds), adding 0.5 wt% SDCP isolates the **intrinsic geometric conductive-bridging gain** (`1.63 → 1.96–2.28 mS cm⁻¹`, +20–40%), while halving PTFE alone (`arm2`) gives `1.62–1.64 mS cm⁻¹`.
- In real dry-processed electrodes, the experimental conductivity gap (`1.63 → 4.68 mS cm⁻¹`, ~2.87×) is substantially larger because high-PTFE dry mixing/calendering additionally introduces **process-coupled microstructural effects** not yet represented in the fixed-dispersion scaffold:
  1. **Process-induced PTFE agglomeration / over-fibrillation** (and co-clustering / depletion of VGCF/additives driven by shear & PTFE cohesion during dry mixing — connects directly to our Mixer DEM + Coating Stage 3 pipeline!).
  2. **Insulating PTFE film / sheath coverage on NCM (and VGCF) surfaces** (shear-spread PTFE skin reducing active electronic/ionic contact area at AM–CA and AM–SE interfaces — extends `ptfe_face_alpha` from discrete fibril face-cutting to surface-adsorbed insulating PTFE film/interface resistance).

## Planned Integration Path (Post-3D MPM)
1. **Upstream (Mixing & Coating)**: Feed realistic spatial dispersion / PTFE-agglomerated states and NCM surface-coverage maps from the validated Mixer + Coating 3D simulations directly into 3D MPM compaction (instead of idealized uniform random additive seeding).
2. **Compaction (3D MPM)**: Track shear-driven PTFE fibril bundling, compaction-induced PTFE spreading along NCM surfaces, and resulting local AM–SE / AM–CA contact loss.
3. **Transport (Step 3 Rint ②+ / Step 4)**: Couple local NCM/VGCF PTFE-sheath coverage into interface contact resistance (`R_int` / `face_alpha` surface occlusion) to bridge the gap between pure geometric bridging and full process-coupled electrode conductivity.
4. **Explicit SE–SE Particle Boundaries & Contact Resistance (Continuing `docs/voxel_contact_free_gap.md` §8 Steps ③–⑤ · `CL-81` / `CL-91` / `CL-26`)**:
   - Already formally documented in `~/dem-web/docs/voxel_contact_free_gap.md` (`CL-81`, 2026-09-08): STEP3 voxel FV uses pure harmonic mean across SE–SE faces (zero explicit interface resistance term, `CONTACT_FREE` branch; `solve_sigma_z(rint=, pid=)` mechanism implemented in Stage ①, VGCF `pid` completed in Stage ② = Rint ②).
   - **Important calibration constraints already locked in `CLAUDE.md` (`CL-26`, `CL-91`)**:
     - Do **not** attribute the full `~4×` raw gap (`0.555` vs Bazzoun `0.137 mS cm⁻¹`) purely to SE–SE GB: `3.0 / 1.02 = 2.94×` is intrinsic pellet conductivity difference (Bazzoun's own LPSCl pellet is `1.02 mS cm⁻¹`; matched-pellet gap is `0.185 × 1.02 / 0.137 ≈ 1.38×`).
     - Because `3.0 mS cm⁻¹` is already a pellet value (`CL-91`), activating explicit SE–SE `pid` boundaries (Step ③) in particle-resolved 3D MPM (`W_ad` / `Suyoung 3D`) must be paired with switching input `σ_SE` to true grain-interior conductivity (Step ④) to avoid double-counting pellet-level GB resistance, followed by head-to-head voxel vs DEM contact-network comparison on an identical additive-free bed (Step ⑤).
