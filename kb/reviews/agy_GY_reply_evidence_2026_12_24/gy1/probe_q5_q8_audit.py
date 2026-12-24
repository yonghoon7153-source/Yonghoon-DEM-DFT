#!/usr/bin/env python3
"""Q5, Q8, Q10 programmatic audit of card, diffusion.json, vgcf_hbn_neb.json, and cells_check.json.
Pure stdlib Python. Emits zero private paths/hostnames/accounts.
"""
import json
import math
from pathlib import Path

ROOT = Path("/tmp/gy_agy_bd1c70d1c")


def main():
    card = json.loads((ROOT / "db/properties/agc_li_diffusion_estimand_2026_12_23.json").read_text(encoding="utf-8"))
    diff = json.loads((ROOT / "db/properties/diffusion.json").read_text(encoding="utf-8"))
    vgcf = json.loads((ROOT / "db/properties/vgcf_hbn_neb.json").read_text(encoding="utf-8"))
    cells = json.loads((ROOT / "db/inputs/agc_li_diffusion_2026_12_23/cells_check.json").read_text(encoding="utf-8"))

    print("=== Q5/Q8/Q10 PROGRAMMATIC AUDIT AT COMMIT bd1c70d1c ===\n")

    # 1. Electron parity audit across all 14 DFT cells
    print("[1] Electron parity across all 14 DFT cells in cells_check.json (card sets spin OFF / nspin=1):")
    odd_with_carrier = 0
    odd_either = 0
    for row in cells["dft_cells"]:
        nel = row["electrons"]
        # Carrier is +1 Li (+3 e-) or -1 Li (-3 e-), so host parity is ALWAYS opposite to carrier parity!
        nel_host = nel - 3 if "+ Li" in row["cell"] else nel + 3
        p_c = "ODD" if nel % 2 == 1 else "EVEN"
        p_h = "ODD" if nel_host % 2 == 1 else "EVEN"
        if nel % 2 == 1:
            odd_with_carrier += 1
        if (nel % 2 == 1) or (nel_host % 2 == 1):
            odd_either += 1
        print(f"  {row['cell']:62s} | nelec={nel:3d} ({p_c:4s}) | bare_host={nel_host:3d} ({p_h:4s}) | est={row['gpu_est_GB']:4.1f} GB")
    print(f"  => {odd_with_carrier}/{len(cells['dft_cells'])} carrier cells are ODD-electron; {odd_either}/{len(cells['dft_cells'])} pairs have an ODD-electron member!\n")

    # 2. Stage-0 benchmark cross-check
    print("[2] Stage-0 benchmark cross-check:")
    lic6_scf = [r for r in diff["results"] if r["id"] == "lic6_0001_dft_scf"][0]
    lic6_uma = [r for r in diff["results"] if r["id"] == "lic6_0001_uma"][0]
    print(f"  Card lic6_surface_1_24_eV: {card['machine_checks']['controls']['lic6_surface_1_24_eV']}")
    print(f"  diffusion.json lic6_0001_dft_scf: method='{lic6_scf['method']}', endpoint={lic6_scf['endpoint_barrier_eV']}, effective={lic6_scf['effective_barrier_eV']}, asym={lic6_scf['endpoint_asymmetry_eV']}")
    print(f"  diffusion.json lic6_0001_uma: method='{lic6_uma['method']}', barrier={lic6_uma['barrier_eV']} eV (NO D3!)")

    gr2l = [r for r in vgcf["results"] if r["id"] == "Li_on_graphene_2L"][0]
    g11 = [r for r in vgcf["results"] if r["id"] == "Li_in_gallery_1L1L"][0]
    g22 = [r for r in vgcf["results"] if r["id"] == "Li_in_gallery_2L2L"][0]
    print(f"  vgcf_hbn_neb.json: 2L_gr={gr2l['Ea_forward_eV']:.4f}/{gr2l['Ea_backward_eV']:.4f}, 1L1L={g11['Ea_forward_eV']:.4f}, 2L2L={g22['Ea_forward_eV']:.4f}")
    print(f"  vgcf_hbn_neb.json D3 correction note present: {'⚠_D3_표기_정정_2026_09_23' in vgcf} (actually D3(BJ)+ATM 3-body, PAW 60/480, nspin=2, no dipole!)")
    print(f"  vgcf_hbn_neb.json h-BN corrugation warning: {vgcf['geometry_diagnostic']['flag_hbn_corrugation'][:110]}...\n")

    # 3. Plane-count stoichiometry mismatch in UMA vs DFT (111) interfaces
    print("[3] UMA vs DFT alloy plane counts in cells_check.json:")
    for k, lst in cells["contact_cells_uma"].items():
        if "(111)" in k:
            for item in lst:
                period = 4 if "Li3Ag" in k else (2 if "LiAg" in k else 1)
                rem = item["alloy_planes"] % period
                print(f"  UMA {k:18s}: planes={item['alloy_planes']:2d}, stoich_repeat={period}, rem={rem} ({'NON-STOICHIOMETRIC!' if rem != 0 else 'ok'})")

    # 4. Realistic Stage-2 GPU-h audit vs 180 h cap (total 320 h)
    print("\n[4] Stage-2 GPU-h audit (card assumes 50 SCF x 2.5 h + 4 saddles x 12 h = 173 h vs 180 h cap):")
    # Minimum required DFT single points for 12 models:
    # 11 bare hosts (C12a/C12b share host) + 12 min + 12 saddle = 35
    # + 1 bcc Li ref = 36
    # + C6(1/12) min+saddle = +2 -> 38
    # + I1,I3,I0 extra site+saddle (>2 required by card line 76: +2 each) = +6 -> 44
    # + k-check (6) = 50 (EXACT baseline BEFORE any dual-carrier or gap-control trigger!)
    # Realistic additions triggered by card's own rules:
    #   - If 3 models have |Q_+ - Q_-| <= 0.10 eV (line 278): +6 SCF
    #   - If Stage-0 graphene|hBN gap control misses 0.10 eV (line 162): +6 SCF
    #   - Realistic constrained/dimer saddle relaxation (15-25 steps x ~1.0 h = 15-25 h each, NOT 12 h)
    base_scf = 50
    extra_scf_lo, extra_scf_hi = 6, 18
    t_scf = 2.5
    s2_card = 50 * 2.5 + 4 * 12.0
    s2_real_lo = (base_scf + extra_scf_lo) * t_scf + 4 * 18.0
    s2_real_hi = (base_scf + extra_scf_hi) * t_scf + 6 * 25.0
    print(f"  Card estimate : {s2_card:.1f} GPU-h (only {180 - s2_card:.1f} h / {(180-s2_card)/180*100:.1f}% headroom vs 180 h cap)")
    print(f"  Realistic low : {s2_real_lo:.1f} GPU-h ({s2_real_lo - 180:+.1f} h OVER Stage-2 cap!)")
    print(f"  Realistic high: {s2_real_hi:.1f} GPU-h ({s2_real_hi - 180:+.1f} h OVER Stage-2 cap!)")

    # 5. Cut-list budget (6-model core: End C6,A3,I3 + Mid C12a,A1,I1; drop B1,B3,B0 & A0,I0 & C12b & surface MD)
    # Stage 1: 2 interfaces (~38 h) + 4 small models (~12 h) + MD on 4 models only (~10 h) + checks (~8 h) = ~68 h
    # Stage 2: 6 models x 3 + 1 Li_bcc + 2 C6(1/12) + 4 extra I-sites + 4 k-checks + 4 dual-carrier + 9 Q4-transfer-test = ~42 SCF x 2.0 h + 3 saddles x 18 h = ~138 h
    print(f"  Proposed 6-model core (drop B1/B3/B0, defer A0/I0/C12b, trim C-surface MD):")
    print(f"    Stage 0 (~18 h, incl. Q4 9-point strain/facet DFT test ~5 h) + Stage 1 (~65-75 h) + Stage 2 (~125-145 h) = ~210-238 GPU-h (fits safely inside 320 h cap!)")


if __name__ == "__main__":
    main()
