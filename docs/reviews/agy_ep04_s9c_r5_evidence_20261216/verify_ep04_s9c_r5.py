#!/usr/bin/env python3
"""Deterministic verification script for EP04-R5-S9C-1216 (ep04 r5 S9c review).

Default mode (no arguments): verifies repo-pinned artifacts on the current checkout
without requiring the unpacked external bundle (deterministic across machines and
clean Linux /tmp E2E reruns).

Optional ``--bundle <dir>`` mode: additionally verifies the unpacked S9c review
bundle (MANIFEST.sha256, repo-vs-bundle byte identity, timeline/SRT/schedule
reproduction, C6 ban_sweep across all bundle text files, C8 ASR 35-span audit,
and C9 generated-file consistency).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LITDB_REF = "7044ddf6c21c4e837367140c94f171f0fe680fa9"

EXPECTED_REPO_SHA16 = {
    "docs/avi/ep04_mpm/script.md": "67192775a1b6d1c9",
    "docs/avi/ep04_mpm/scenes.json": "27ee38d8876692e1",
    "docs/avi/ep04_mpm/sources.md": "991fbe553fe3dad8",
    "docs/avi/ep04_mpm/review/rubric_ep04_v5.md": "8ed74a1b6a663131",
    "docs/avi/ep04_mpm/review/final_check_r5.md": "cde1c3c06c79c6e6",
    "docs/avi/ep04_mpm/review/final_flow_review_r5.md": "ddbfabb53b1b3ec9",
}

EXPECTED_LITDB_CARDS = {
    "bardenhagen2000_mpm_granular_multibody_frictional_contact": (
        "bd0758cf5b1b2a1fb1637c55a7dce72d55349b80",
        "a7cd186bdb3d8731",
    ),
    "cardenasbarrantes2020_rigid_deformable_mixture_compaction_nscd": (
        "5500422e6ff82773056e0accc89268c5f0d9fd7f",
        "2a4cf40d3cad4e5e",
    ),
    "cardenasbarrantes2022_soft_spheres_3d_compaction_nscd": (
        "893f81ae4cdbd8ac7707699699564ded31f15a85",
        "1fbc0e0646a33fe5",
    ),
    "doux2020_pressure_effects_sulfide_se_jmca": (
        "60095c438e53816b691c40365256f64197c9d80a",
        "4764b9b0db4c3e3c",
    ),
    "homel2017_mpm_field_gradient_partitioning_fracture_self_contact": (
        "65cc5dd17765dc9582ae03d0320d2fe920d4e449",
        "37777788261447de",
    ),
    "miss2026_insitu_conductivity_porosity_pressure_compaction": (
        "64cfcc00fa02aec7039ecbc35831aae7ebbe82b0",
        "8b88570d2cfdeadc",
    ),
    "nezamabadi2022_mpm_cd_plastic_particle_compaction": (
        "cd3bb4f57550a0e51acafaf97e5ace6b35061f72",
        "89fea8a356b7da76",
    ),
    "nguyen2017_mpm_bpm_deformable_particle_compaction": (
        "d2e2da4d797805339cd69127558841ae980a8764",
        "3e847ba9fba212ee",
    ),
    "sulsky1994_mpm_particle_method_history_dependent_materials": (
        "abce3d310c65fa60485e9250c1f93e8e81b03e29",
        "6e3813e0337a2019",
    ),
    "thompson2026_high_pressure_densification_lps_lpscl_xrd_tomography": (
        "7a7ac7dfaf91d47172596c3e1c589af897ad3de2",
        "d248f7efa559b651",
    ),
    "walton1993_chute_flow_hysteretic_normal_3d_tangential_contact_dem": (
        "8ff77a3b9359dd69b8b4a62575688a008e521a6c",
        "c4ef9db5a08a4af1",
    ),
}

EXPECTED_REPO_RECORDS_25 = [
    ("docs/avi/series_plan.md", "88cdb35181d4"),
    ("docs/data/suyoung_2d_k02ul_20261207/K02UL_A05_g16_s303/result.json", "d3a7f9267f06"),
    ("docs/data/suyoung_2d_k02ul_20261207/K02UL_F05_g16_s303/result.json", "dd31abd17989"),
    ("docs/data/suyoung_2d_k02ul_20261207/README.md", "068128ddf313"),
    ("docs/data/suyoung_3d_wave1d_ibb_20261207/w1d_m3_mu25_v0025_8c.json", "43d335305658"),
    ("docs/data/suyoung_3d_wave1e_stage0_20261209/README.md", "0a4481687c74"),
    ("docs/reviews/agy_master_handoff_20261206/results_summaries/stepA2c_offline_analysis.json", "8a5aeb16716b"),
    ("docs/reviews/agy_review_w1e_s0_20261209.md", "43eb69f06ad7"),
    ("docs/reviews/dem_redesign_direction_20261109/seminar_feedback_20261113.md", "db8ce54786c6"),
    ("docs/reviews/suyoung_2d_k10g24_k02unload_decision_20261206.md", "5df1e6bf5e85"),
    ("docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/hold_diagnosis_20261208.md", "530b4e1ed41d"),
    ("docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/plan_after_hold_v2_20261208.md", "22d3c91d5d36"),
    ("docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/stage0_registration_20261208.md", "0a316121c08f"),
    ("docs/reviews/suyoung_contact_mini_return_20261126/README.md", "a72988de47d8"),
    ("docs/reviews/suyoung_next_registrations_20261125/reg1_contact_mini_20261125.md", "0b210db57920"),
    ("docs/reviews/suyoung_next_registrations_20261125/reg2_unloading_sf_20261125.md", "de0ea39e5b2d"),
    ("docs/reviews/suyoung_next_registrations_20261125/reg3_ladder_rerun_20261125.md", "cfc26813f802"),
    ("docs/reviews/suyoung_planA_step1_unload_u7u8_20261202/preregistration.md", "5954e573c111"),
    ("docs/reviews/suyoung_planA_step1_unload_u7u8_20261202/results.md", "c7f58ded5a45"),
    ("docs/reviews/suyoung_planA_step2_3b_rigid_se_20261202/preregistration.md", "b77839cc4a5d"),
    ("docs/reviews/suyoung_plate_operator_20261126/readback_a.md", "4b43c008ee25"),
    ("docs/reviews/suyoung_q13_return_20261125/README.md", "a9d65c339233"),
    ("docs/reviews/tau_conventions_judgment_v2_20261003.md", "8f104e82e384"),
    ("docs/weekly_report/draft_lines_20261207.md", "2400e2abf529"),
    ("scripts/suyoung_3d_am_benchmark.py", "eeb688222494"),
]

C6_PATTERNS = [
    ("job_id_6dig", r"(?<!\d)(?:39\d{4}|40\d{4}|41\d{4})(?!\d)"),
    ("internal_stage", r"\b(?:K02UL|K02|K10G24|W1[D-H]|Wave\s*1[D-H]|Stage\s*[1-3][A-Z]?|Step\s*A\d|Rint|REQ0[1-4]|COAT3)\b"),
    ("seed_arm", r"\b(?:s30[1-9]|g16|g20|g24|F00|F05|A05|C2|m3_mu25|v0025)\b"),
    ("path_or_url", r"(?:" + "/h" + r"ome/|" + "/m" + r"nt/|[A-Z]:" + chr(92) + chr(92) + r"|https?://|@|\b\d{1,3}(?:\.\d{1,3}){3}\b)"),
    ("git_branch", r"(?:claude/|stoic-knuth|friendly-meitner|sdcp-dem)"),
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob_hash(data: bytes) -> str:
    hdr = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(hdr + data).hexdigest()


def run_git(*args: str) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        ["git", "-C", str(ROOT), *args],
        capture_output=True,
        check=False,
    )


def find_key(obj: object, target: str) -> object | None:
    if isinstance(obj, dict):
        if target in obj:
            return obj[target]
        for v in obj.values():
            r = find_key(v, target)
            if r is not None:
                return r
    return None


def verify_repo() -> int:
    failures = 0
    print("=== [1] REPO ARTIFACT SHA-256 (PREFIX 16) ===")
    for rel, exp16 in EXPECTED_REPO_SHA16.items():
        p = ROOT / rel
        if not p.is_file():
            print(f"  FAIL missing: {rel}")
            failures += 1
            continue
        got16 = sha256_bytes(p.read_bytes())[:16]
        ok = got16 == exp16
        if not ok:
            failures += 1
        print(f"  {'OK  ' if ok else 'FAIL'} {rel} sha256[:16]={got16}")

    print("\n=== [2] LITDB 11 CARDS @7044ddf6c ===")
    chk_ref = run_git("cat-file", "-e", f"{LITDB_REF}^{{commit}}")
    if chk_ref.returncode != 0:
        print("  SKIP litdb commit not present in local git objects")
        failures += 1
    else:
        lit_ok = 0
        for slug, (exp_blob, exp_sha16) in sorted(EXPECTED_LITDB_CARDS.items()):
            r_blob = run_git("rev-parse", f"{LITDB_REF}:litdb/papers/{slug}.md")
            r_raw = run_git("show", f"{LITDB_REF}:litdb/papers/{slug}.md")
            got_blob = r_blob.stdout.decode("ascii").strip() if r_blob.returncode == 0 else "ERR"
            got_sha16 = sha256_bytes(r_raw.stdout)[:16] if r_raw.returncode == 0 else "ERR"
            ok = (got_blob == exp_blob) and (got_sha16 == exp_sha16)
            if ok:
                lit_ok += 1
            else:
                failures += 1
                print(f"  FAIL {slug}: blob={got_blob} sha16={got_sha16}")
        print(f"  litdb_cards_matched={lit_ok}/{len(EXPECTED_LITDB_CARDS)}")

    print("\n=== [3] REPO RECORDS (25 PATHS) BLOB HASH ===")
    rec_ok = 0
    for rel, exp_blob12 in EXPECTED_REPO_RECORDS_25:
        p = ROOT / rel
        if not p.is_file():
            print(f"  FAIL missing: {rel}")
            failures += 1
            continue
        got_blob12 = git_blob_hash(p.read_bytes())[:12]
        if got_blob12 == exp_blob12:
            rec_ok += 1
        else:
            failures += 1
            print(f"  FAIL {rel}: got={got_blob12} exp={exp_blob12}")
    print(f"  repo_records_matched={rec_ok}/{len(EXPECTED_REPO_RECORDS_25)}")

    print("\n=== [4] C1 INDEPENDENT ARITHMETIC & SCENES.JSON CHART GEOMETRY ===")
    scenes = json.loads((ROOT / "docs/avi/ep04_mpm/scenes.json").read_text(encoding="utf-8"))
    shots = {sh["id"]: sh for sc in scenes["scenes"] for sh in sc["shots"]}
    elems = {(sh["id"], el["id"]): el for sh in shots.values() for el in sh.get("elements", [])}

    # s01 Miß 2026 Table S2
    se_rec = (0.5975 / 0.588 - 1.0) * 100.0
    nmc_rec = (0.29875 / 0.276875 - 1.0) * 100.0
    s01_ratio = elems[("s01b", "s01_bar_se")]["h"] / elems[("s01b", "s01_bar_am")]["h"]
    print(f"  s01 Miß 2026 Table S2: SE={se_rec:.4f}% (disp 1.6%), NMC={nmc_rec:.4f}% (disp 7.9%), bar_ratio={s01_ratio:.6f} (1.6/7.9={1.6/7.9:.6f})")

    # s03 Doux 2020 bars
    s03_scale1 = elems[("s03b", "s03_b1")]["h"] / 68.3
    s03_scale2 = elems[("s03b", "s03_b2")]["h"] / 75.4
    print(f"  s03 Doux 2020 bars: px/pct={s03_scale1:.4f}, {s03_scale2:.4f} (exact 4.6000)")

    # s08 single disk bars
    s08_scale = (770.0 - 680.0) / 5.0
    s08_vals = {
        k: elems[("s08b", k)]["h"] / s08_scale
        for k in ("s08_a1", "s08_a2", "s08_b1", "s08_b2")
    }
    print(f"  s08 bars (18 px/%): a1={s08_vals['s08_a1']:.2f}%, a2={s08_vals['s08_a2']:.2f}%, b1={s08_vals['s08_b1']:.2f}%, b2={s08_vals['s08_b2']:.2f}%")

    # s10 49-disk unloading ratio
    s10_bar_ratio = elems[("s10b", "s10_bS")]["h"] / elems[("s10b", "s10_bF")]["h"]
    s10_pct = (s10_bar_ratio - 1.0) * 100.0
    print(f"  s10 bars: S/F={s10_bar_ratio:.6f} ({s10_pct:.2f}% vs -20.23% 16c)")

    # s11 64-disk 18 bars & g20 F00 dots vs stepA2c_offline_analysis.json
    a2c = json.loads(
        (ROOT / "docs/reviews/agy_master_handoff_20261206/results_summaries/stepA2c_offline_analysis.json").read_text(encoding="utf-8")
    )
    pr = find_key(a2c, "pressure_ratios_S_over_F05")
    ratios = []
    for gk in ("g12", "g16", "g20"):
        for pk in sorted(pr[gk].keys()):
            ps = pr[gk][pk]["per_seed"]
            for sk in sorted(ps.keys()):
                ratios.append(ps[sk]["ratio_S_over_F05"])
    s11_bars = [
        el["h"] / 260.0
        for el in shots["s11b"]["elements"]
        if re.match(r"^s11_r\d\d$", el.get("id", ""))
    ]
    max_s11_diff = max(abs(a - b) for a, b in zip(s11_bars, ratios))
    g20_cb = find_key(a2c, "g20_f00_cb20_per_seed")
    g20_f00 = [g20_cb[sk]["phi_d_native25"] for sk in sorted(g20_cb.keys())]
    dot_phis = [0.90 + (pt[0] - 700.0) / 6000.0 for pt in elems[("s11c", "s11_ours")]["points"]]
    max_dot_diff = max(abs(a - b) for a, b in zip(sorted(dot_phis), sorted(g20_f00)))
    print(
        f"  s11 ratios: n={len(ratios)}, all>1={all(r > 1 for r in ratios)}, "
        f"range={min(ratios):.6f}..{max(ratios):.6f}, s11b_bar_max_diff={max_s11_diff:.8f}"
    )
    print(
        f"  s11 g20 F00 phi_d={[round(x, 6) for x in sorted(g20_f00)]}, "
        f"s11c_dots={[round(x, 5) for x in sorted(dot_phis)]}, max_dot_diff={max_dot_diff:.6f}"
    )

    # s12 K02UL s303 g16 springback & lift-off threshold check
    r_a05 = json.loads((ROOT / "docs/data/suyoung_2d_k02ul_20261207/K02UL_A05_g16_s303/result.json").read_text(encoding="utf-8"))
    r_f05 = json.loads((ROOT / "docs/data/suyoung_2d_k02ul_20261207/K02UL_F05_g16_s303/result.json").read_text(encoding="utf-8"))
    e_a = r_a05["h_sep"] / r_a05["h_u"] - 1.0
    e_f = r_f05["h_sep"] / r_f05["h_u"] - 1.0
    liftoff_pct = (1e-3 / r_a05["p_target_over_E"]) * 100.0
    print(
        f"  s12 K02UL s303 g16: A05={e_a*100:.4f}% (diff={abs(e_a-r_a05['e_springback']):.1e}), "
        f"F05={e_f*100:.4f}% (diff={abs(e_f-r_f05['e_springback']):.1e}), "
        f"disks={r_a05['n_am_disks']}AM+{r_a05['n_se_disks']}SE, liftoff=1e-3/{r_a05['p_target_over_E']}={liftoff_pct:.2f}%"
    )

    # s13 3D wave1d box
    w1d = json.loads((ROOT / "docs/data/suyoung_3d_wave1d_ibb_20261207/w1d_m3_mu25_v0025_8c.json").read_text(encoding="utf-8"))
    print(
        f"  s13 3D wave1d: box={w1d['box_um']}, n_am={w1d['n_am']}, n_se={w1d['n_se']}, "
        f"target_gpa={w1d['target_gpa']}, eps_load={w1d['voxel_load']['eps_voxel']*100:.3f}%, "
        f"eps_unload={w1d['voxel_unload']['eps_voxel']*100:.3f}%, dx_um={w1d['dx_um']}"
    )

    # s14 3D shift & 3-share decomposition + tau2 definition
    d_tot = 6.8834 - 7.3205
    shift_rel = abs(d_tot) / 7.3205 * 100.0
    sh_win = -0.2085 / d_tot * 100.0
    sh_vox = +0.0722 / d_tot * 100.0
    sh_dyn = -0.3008 / d_tot * 100.0
    s14_bar_pct = elems[("s14b", "s14_bar")]["h"] / ((640.0 - 470.0) / 5.0)
    s14_w_pct = elems[("s14c", "s14_w")]["h"] / 4.0
    s14_v_pct = -elems[("s14c", "s14_v")]["h"] / 4.0
    s14_d_pct = elems[("s14c", "s14_d")]["h"] / 4.0
    bench_lines = (ROOT / "scripts/suyoung_3d_am_benchmark.py").read_text(encoding="utf-8").splitlines()
    tau2_line = next((f"L{i}: {l.strip()}" for i, l in enumerate(bench_lines, 1) if "tau2_bulk = " in l), "MISSING")
    print(
        f"  s14 shift_rel={shift_rel:.4f}% (bar={s14_bar_pct:.2f}%), "
        f"shares=(win={sh_win:.2f}%, vox={sh_vox:.2f}%, dyn={sh_dyn:.2f}%, sum={sh_win+sh_vox+sh_dyn:.2f}%)"
    )
    print(f"  s14c bars (4 px/%): w={s14_w_pct:.1f}%, v={s14_v_pct:.1f}%, d={s14_d_pct:.1f}% (sum={s14_w_pct+s14_v_pct+s14_d_pct:.1f}%)")
    print(f"  s14 tau2 producer: {tau2_line}")

    print("\n=== [5] REPRODUCTION OF P2 / P3 FINDINGS IN SCENES.JSON ===")
    # EP04R5-P2-01: s08b dashed line y=680 vs s08_nb2 (3.0%) y=694.54, size=40 & s08_nb1 (4.1%) y=674.02
    y_line = elems[("s08b", "s08_5")]["points"][0][1]
    nb1 = elems[("s08b", "s08_nb1")]
    nb2 = elems[("s08b", "s08_nb2")]
    print(
        f"  EP04R5-P2-01 s08b: s08_5 y={y_line}, "
        f"s08_nb2(3.0%) y_base={nb2['y']} size={nb2['size']} (y_top~{nb2['y']-0.7*nb2['size']:.1f}, line intersects={nb2['y']-0.7*nb2['size'] < y_line < nb2['y']}), "
        f"s08_nb1(4.1%) y_base={nb1['y']} gap_to_line={y_line - nb1['y']:.2f}px"
    )
    # EP04R5-P2-02: s14_src1 character count & anchor
    s14_src1 = elems[("s14b", "s14_src1")]
    print(f"  EP04R5-P2-02 s14b: s14_src1 at={s14_src1['at']!r} len={len(s14_src1['text'])} chars")
    # EP04R5-P3-02: LPSCl unexpanded acronym count
    lpscl_hits = [
        f"{sh['id']}:{el['id']}"
        for sh in shots.values()
        for el in sh.get("elements", [])
        if "lpscl" in str(el.get("text", "")).lower()
    ]
    lpscl_speech = [
        ln["id"]
        for sc in scenes["scenes"]
        for ln in sc["lines"]
        if "lpscl" in ln["text"].lower()
    ]
    print(f"  EP04R5-P3-02 acronym LPSCl: screen={lpscl_hits}, speech={lpscl_speech}")

    print("\n=== [6] C6 PUBLIC-SAFETY SWEEP ON REPO VIEWER FILES ===")
    viewer_files = [
        ROOT / "docs/avi/ep04_mpm/script.md",
        ROOT / "docs/avi/ep04_mpm/scenes.json",
        ROOT / "docs/avi/ep04_mpm/sources.md",
        ROOT / "docs/avi/ep04_mpm/ep04.srt",
    ]
    ban_cmd = [sys.executable, "-I", str(ROOT / "docs/avi/tools/ban_sweep_files.py"), *[str(p) for p in viewer_files]]
    r_ban = subprocess.run(ban_cmd, capture_output=True, text=True, check=False)
    print(f"  ban_sweep_files rc={r_ban.returncode}: {r_ban.stdout.strip().splitlines()[-1] if r_ban.stdout.strip() else ''}")
    if r_ban.returncode != 0:
        failures += 1

    c6_hits = 0
    for sc in scenes["scenes"]:
        for ln in sc["lines"]:
            for txt in (ln["text"], ln.get("say") or ""):
                for name, pat in C6_PATTERNS:
                    if re.search(pat, txt, re.I):
                        c6_hits += 1
                        print(f"  C6 HIT line {ln['id']} [{name}]: {txt}")
        for sh in sc["shots"]:
            for el in sh.get("elements", []):
                for k in ("text", "label", "prefix", "suffix"):
                    v = str(el.get(k, ""))
                    for name, pat in C6_PATTERNS:
                        if re.search(pat, v, re.I):
                            c6_hits += 1
                            print(f"  C6 HIT elem {sh['id']}:{el.get('id')} [{name}]: {v}")
    print(f"  scenes_json_custom_c6_hits={c6_hits}")
    if c6_hits > 0:
        failures += 1
    return failures


def verify_bundle(bundle_dir: Path) -> int:
    failures = 0
    print("\n=== [B1] BUNDLE MANIFEST.SHA256 & REPO BYTE IDENTITY ===")
    manifest = bundle_dir / "MANIFEST.sha256"
    m_sha = sha256_bytes(manifest.read_bytes())
    ok_cnt = 0
    bad_cnt = 0
    for line in manifest.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        exp_h, rel = line.split("  ", 1)
        p = bundle_dir / rel
        if p.is_file() and sha256_bytes(p.read_bytes()) == exp_h:
            ok_cnt += 1
        else:
            bad_cnt += 1
            failures += 1
    print(f"  MANIFEST.sha256 sha256[:16]={m_sha[:16]}, checked={ok_cnt}/{ok_cnt+bad_cnt}, fail={bad_cnt}")

    pair_map = [
        ("docs/avi/ep04_mpm/script.md", "01_script/script.md"),
        ("docs/avi/ep04_mpm/scenes.json", "02_scenes/scenes.json"),
        ("docs/avi/ep04_mpm/sources.md", "03_numbers/sources.md"),
        ("docs/avi/ep04_mpm/review/rubric_ep04_v5.md", "07_rubric/rubric_ep04_v5.md"),
        ("docs/avi/ep04_mpm/review/final_check_r5.md", "07_rubric/final_check_r5.md"),
        ("docs/avi/ep04_mpm/review/final_flow_review_r5.md", "06_reviews/final_flow_review_r5.md"),
    ]
    eq_cnt = sum(1 for a, b in pair_map if (ROOT / a).read_bytes() == (bundle_dir / b).read_bytes())
    print(f"  repo_vs_bundle_byte_equal={eq_cnt}/{len(pair_map)}")
    if eq_cnt != len(pair_map):
        failures += 1

    print("\n=== [B2] C9 TIMELINE, SCHEDULE, SHORT DURATIONS & CARD_PATHS ===")
    sys.path.insert(0, str(ROOT / "docs/avi/tools"))
    import avi_timeline  # noqa: E402
    import scene_check  # noqa: E402

    scenes = json.loads((bundle_dir / "02_scenes/scenes.json").read_text(encoding="utf-8"))
    tl_b = json.loads((bundle_dir / "02_scenes/timeline_r5.json").read_text(encoding="utf-8"))
    tl_r = avi_timeline.build(scenes, audio_timing=bundle_dir / "02_scenes/audio_timing_r5.json")
    max_dt_l = max(max(abs(a["t0"] - b["t0"]), abs(a["t1"] - b["t1"])) for a, b in zip(tl_b["lines"], tl_r["lines"]))
    max_dt_c = max(max(abs(a["on"] - b["on"]), abs(a["off"] - b["off"])) for a, b in zip(tl_b["captions"], tl_r["captions"]))
    max_dt_s = max(max(abs(a["t_start"] - b["t_start"]), abs(a["t_end"] - b["t_end"])) for a, b in zip(tl_b["shots"], tl_r["shots"]))
    sched_issues: list[object] = []
    sched = scene_check.schedule(scenes, tl_r, sched_issues)
    smap = {(e.shot["id"], e.id): e for e in sched}
    print(
        f"  timeline_match: lines={len(tl_b['lines'])} max_dt={max_dt_l:.6f}s, "
        f"captions={len(tl_b['captions'])} max_dt={max_dt_c:.6f}s, "
        f"shots={len(tl_b['shots'])} max_dt={max_dt_s:.6f}s, sched_issues={len(sched_issues)}"
    )
    for sid, eid in [("s08b", "s08_nb1"), ("s08b", "s08_nb2"), ("s08b", "s08_lb"), ("s08b", "s08_la"), ("s14b", "s14_src1"), ("s15a", "s15_need")]:
        e = smap[(sid, eid)]
        print(f"  mp4_dur {sid}:{eid} = {e.t_in:.2f}-{e.t_out:.2f}s (dur={e.t_out - e.t_in:.2f}s)")

    # C9 card_paths §1/§2 scene omissions
    cp_text = (bundle_dir / "04_cards/card_paths.md").read_text(encoding="utf-8")
    cp_s1 = dict(re.findall(r"^\|\s*\d+\s*\|\s*`([^`]+)`\s*\|\s*([^|]+)\|", cp_text.split("## 1.")[1].split("## 2.")[0], re.M))
    cp_s2 = dict(re.findall(r"^\|\s*\d+\s*\|\s*`([^`]+)`\s*\|\s*([^|]+)\|", cp_text.split("## 2.")[1], re.M))
    print(
        f"  card_paths_s1_check: sulsky1994={cp_s1['sulsky1994_mpm_particle_method_history_dependent_materials'].strip()!r} (missing s06), "
        f"thompson2026={cp_s1['thompson2026_high_pressure_densification_lps_lpscl_xrd_tomography'].strip()!r} (missing s15)"
    )
    print(
        f"  card_paths_s2_check: decision_20261206={cp_s2['docs/reviews/suyoung_2d_k10g24_k02unload_decision_20261206.md'].strip()!r} (missing s12), "
        f"seminar_feedback={cp_s2['docs/reviews/dem_redesign_direction_20261109/seminar_feedback_20261113.md'].strip()!r} (missing s15)"
    )

    print("\n=== [B3] C6 ALL-TEXT BAN SWEEP & C8 CER SUMMARY ===")
    txt_files = sorted(p for p in bundle_dir.rglob("*") if p.is_file() and p.suffix.lower() in (".md", ".txt", ".tsv", ".json", ".srt"))
    r_ban = subprocess.run(
        [sys.executable, "-I", str(ROOT / "docs/avi/tools/ban_sweep_files.py"), *[str(p) for p in txt_files]],
        capture_output=True,
        text=True,
        check=False,
    )
    print(f"  bundle_text_files={len(txt_files)}, ban_sweep rc={r_ban.returncode}: {r_ban.stdout.strip().splitlines()[-1] if r_ban.stdout.strip() else ''}")
    cer = json.loads((bundle_dir / "09_watch/cer.json").read_text(encoding="utf-8"))
    rn = cer["read_numbers"]
    num_like = [sp for sp in rn["all_spans"] if sp.get("number_like")]
    print(
        f"  cer_read_numbers={rn['cer']*100:.2f}% (distance={rn['distance']}/{rn['ref_chars']}), "
        f"spans={rn['spans']}, number_like={len(num_like)}, outside_script={len(rn.get('outside_script_time', []))}"
    )
    return failures


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", type=Path, default=None, help="Optional path to unpacked S9c bundle directory")
    args = ap.parse_args()
    fails = verify_repo()
    if args.bundle is not None:
        fails += verify_bundle(args.bundle)
    print(f"\nRESULT: {'PASS' if fails == 0 else 'FAIL'} (failures={fails})")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
