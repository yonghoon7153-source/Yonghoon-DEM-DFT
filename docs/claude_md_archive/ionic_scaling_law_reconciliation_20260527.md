# Ionic-conductivity scaling-law reconciliation — CLAUDE.md 에서 발췌한 전문

> CLAUDE.md 의 컨텍스트 예산을 위해 본문을 옮긴 것.
> 구속력 있는 줄은 CLAUDE.md 에 원문 그대로 남아 있다.
> 발췌 도구: `scripts/context_budget.py` (제약 유실 시 거부).

### Ionic-conductivity scaling-law reconciliation — RESOLVED (2026-05-27)
**There is effectively ONE current-best model under three names.**
- `v12-clean v3` **≡** `v29_FINAL` — IDENTICAL math, verified at
  `scripts/fit_v29_physics.py:102-103` and `generate_comparison_plots.py:1144-1162`:
  `σ_ionic = C_blend(τ) · σ_grain · √(φ−0.2) · CN^(3/2) · cov^(2/5) · f_p³`
  (σ_grain=3.0, φc=0.20). `v32` = v29 + 4 extra correction terms (LIGG_LB,
  w_thin·GEOM, p50δR, r_SE/r_AM) that all refit to ≈0 ⇒ v32 ≡ v29.
- **FORM X (v4++)** `C·σ_grain·(φ−0.185)^¾·CN·√cov/√τ` (R²≈0.96) is the
  OLDER, inferior model — kept only as a legacy toggle / predictor fallback.
- Performance: R²≈0.975, LOOCV≈0.968 on **n=92** (was 0.9813 / 0.9791 on
  n=57 — the small drop is just more diverse cases, normal).
- Consumers ALREADY consistent + auto-refit live on the current corpus:
  predictor_engine (`fit_ionic_v12`, primary) and the group plots both
  fit C_blend(τ) live on whatever cases exist → no stale n=57 coefficients.
- **Cannot meaningfully fit better**: at the noise-floor ceiling (LOOCV SE
  ≈0.0045). v32 extra terms → 0; v59/v60 real-resistance τ (τ_Dijkstra_R)
  gave NO improvement (inconclusive). The only real lever is MORE DATA in
  structural gaps (CN≥7, intermediate thickness) — already growing 57→92.
- Ground-truth network solver `scripts/network_conductivity.py` (Kirchhoff,
  Holm 1967) is current/unchanged — it was never the thing in question.
- REMAINING (cosmetic, optional): plot titles still say "FORM X v32 /
  v29_FINAL" while docs/predictor say "v12-clean v3" — same model, 3 names.
  Unify the label to stop confusion. Docs: `docs/ionic_scaling_law_experiments.md`
  (line 122 declares v12-clean v3 FINAL), `docs/Scaling_Law_Report_Full.md`.

