# litdb reference-existence check (Crossref, local)

- generated: 2026-12-01T11:39:10Z (UTC) by ref_check.py 0.1.2
- cards: `origin/claude/friendly-meitner-lldvar` at commit `71f1a9e4bf524825445fd967d7b695335ea0c4ac`; 765 listed, 765 selected, 765 rows; complete: True
- network: only api.crossref.org; User-Agent `litdb-ref-check/0.1 (research tool)`; ≥ 1.0 s between requests; timeout 20.0 s; at most 2 retries (timeouts / 5xx / 429); requests this run 0, total over all rows 761
- cards were read with `git show` (read-only); nothing was written into any card.

## Counts

| status | n |
|---|---|
| MATCH | 641 |
| PARTIAL | 31 |
| MISMATCH | 3 |
| NOT_FOUND | 3 |
| NO_DOI | 67 |
| MALFORMED_DOI | 0 |
| SLUG_UNPARSED | 20 |
| NET_ERROR | 0 |

Pass = MATCH only (641 of 765). NET_ERROR is never counted as a pass.

## How to read

- **MISMATCH**: the DOI exists in Crossref, but its first author or year disagrees with the card slug.
- **NOT_FOUND**: Crossref answered 404. Not proof of a fake DOI: DOIs registered with another agency (DataCite: Zenodo, arXiv, figshare ...) are not in Crossref, and doi.org could not be checked here.
- **PARTIAL**: the DOI exists; see the reason (year ±1, part of a compound name, author not first, title wording ...).
- **NO_DOI**: the card has no DOI. Candidates are Crossref title-search hits: unverified, text only, nothing was filled into any card.
- **SLUG_UNPARSED**: the file name does not follow <firstauthor><year>[letter]_<topic>; its DOI (if any) was still looked up, but author/year were not compared.

## Non-MATCH rows (124)

| # | status | slug | card DOI | Crossref first author / year / title | reason |
|---|---|---|---|---|---|
| 1 | MISMATCH | dmt1975_adhesion_contact_deformation | 10.1016/0021-9797(75)90018-1 | Derjaguin / issued 1975, print 1975, published 1975 / Effect of contact deformations on the adhesion of particles (Journal of Colloid and Interface Science) | first author: slug 'dmt' vs Crossref 'Derjaguin' |
| 2 | MISMATCH | petmad2026_lightweight_universal_interatomic_potential_mad | 10.1038/s41467-025-65662-7 | Mazitov / issued 2025, online 2025, published 2025 / PET-MAD as a lightweight universal interatomic potential for advanced materials modeling (Nature Communications) | first author: slug 'petmad' vs Crossref 'Mazitov'; year ±1 (online vs print?): card 2026 vs Crossref issued 2025, online 2025, published 2025 |
| 3 | MISMATCH | pycompact2025_dem_mpfem_workflow | 10.1016/j.softx.2025.102495 | Mohammadhosseinzadeh / issued 2026, print 2026, published 2026 / PyCompact: An integrated workflow for discrete element method–multi-particle finite element method for powder compaction simulation (S… | first author: slug 'pycompact' vs Crossref 'Mohammadhosseinzadeh'; year ±1 (online vs print?): card 2025 vs Crossref issued 2026, print 2026, published 2026 |
| 4 | NOT_FOUND | he2019_dft_for_battery_materials_review | 10.1002/eem.12056 | — | Crossref 404: DOI not found in Crossref -- it may be registered with another agency (e.g. DataCite); doi.org could not be checked here |
| 5 | NOT_FOUND | mullikin1993_surface_area_estimation_digitized_planes | 10.1002/1361-6374(199303)1:1<6::aid-bio3>3.0.co;2-3 | — | Crossref 404: DOI not found in Crossref -- it may be registered with another agency (e.g. DataCite); doi.org could not be checked here |
| 6 | NOT_FOUND | so2021_dem_fabrication_degradation_ductile_particles | 10.1149/1945-7111/abe796 | — | Crossref 404: DOI not found in Crossref -- it may be registered with another agency (e.g. DataCite); doi.org could not be checked here |
| 7 | PARTIAL | devaucorbeil2020_mpm_after_25_years_review | 10.1016/bs.aams.2019.11.001 | ? / issued 2020, print 2020, published 2020 / Material point method after 25 years: Theory, implementation, and applications (Advances in Applied Mechanics) | Crossref lists no authors; first author not checkable |
| 8 | PARTIAL | kim2023_chemomech_failure_highstrain_anode | 10.1016/j.ensm.2023.103049 | Kang / issued 2023, print 2023, published 2023 / Chemo-mechanical failure of solid composite cathodes accelerated by high-strain anodes in all-solid-state batteries (Energy Storage Materials) | 'Kim' is author 4 of 8, not first author (Crossref first author: Kang) |
| 9 | PARTIAL | yadav2021_lpscl_sieved_psd_impedance_tortuosity | 10.1109/iwis54661.2021.9711800 | Ghanshyam / issued 2021, print 2021, published 2021 / Impact of Sulfide-based Solid Electrolyte Particle Size Distribution on the Electrochemistry of ASSB via Impedance Study (2021 International Work… | slug 'yadav' matches the first author's given name 'Yadav Neelam' (family 'Ghanshyam'; given/family swapped in Crossref?) |
| 10 | PARTIAL | ziemke2026_li3ocl_substitutional_defects | 10.32469/10355/97710 | ? / no year / University of Missouri Cluster (Hellbender) (?) | Crossref lists no authors; first author not checkable; Crossref record has no publication year; title differs from Crossref (word overlap 0.00) |
| 11 | PARTIAL | aminchiang2016_nmc_electronic_ionic_transport_vs_li | 10.1149/2.0131608jes | Amin / issued 2016, print 2016, online 2016, published 2016 / Characterization of Electronic and Ionic Transport in Li1-xNi0.33Mn0.33Co0.33O2(NMC333) and Li1-xNi0.50Mn0.20Co0.30O2(NMC523) as a Functi… | slug key 'aminchiang' joins the first two authors (Amin + Chiang) |
| 12 | PARTIAL | arcas2025_suncatcher | 10.1016/j.joule.2026.102678 | Agüera y Arcas / issued 2026, print 2026, published 2026 / Toward a future space-based, highly scalable AI infrastructure system design (Joule) | slug 'arcas' matches only part of the first author's compound name 'Agüera y Arcas'; year ±1 (online vs print?): card 2025 vs Crossref issued 2026, print 2026, published 2026 |
| 13 | PARTIAL | benhadjali2026_wip_vs_cup_pressing_assb_cathode_dem | 10.26434/chemrxiv.15011566/v1 | Ali / issued 2026, published 2026 / Warm Isostatic vs. Cold Uniaxial Pressing in All-Solid-State Battery Cathodes: Linking Microstructure, Transport, and Mechano-Electrochemical Response (?) | slug 'benhadjali' matches the first author's name split across Crossref given/family fields ('Ben Hadj' + 'Ali') |
| 14 | PARTIAL | devasconcelos2016_grid_indentation_nmc532_cbpvdf_composite_electrode | 10.1016/j.eml.2016.03.002 | Vasconcelos / issued 2016, print 2016, published 2016 / Grid indentation analysis of mechanical properties of composite electrodes in Li-ion batteries (Extreme Mechanics Letters) | slug 'devasconcelos' matches the first author's name split across Crossref given/family fields ('de' + 'Vasconcelos') |
| 15 | PARTIAL | jacksongreen2005_fem_elastoplastic_hemispherical_contact | 10.1115/1.1866166 | Jackson / issued 2005, print 2005, online 2005, published 2005 / A Finite Element Study of Elasto-Plastic Hemispherical Contact Against a Rigid Flat (Journal of Tribology) | slug key 'jacksongreen' joins the first two authors (Jackson + Green) |
| 16 | PARTIAL | kogutetsion2002_ep_sphere_rigid_flat | 10.1115/1.1490373 | Kogut / issued 2002, print 2002, online 2002, published 2002 / Elastic-Plastic Contact Analysis of a Sphere and a Rigid Flat (Journal of Applied Mechanics) | slug key 'kogutetsion' joins the first two authors (Kogut + Etsion) |
| 17 | PARTIAL | martinbouvard2003_dem_composite_cold_compaction | 10.1016/s1359-6454(02)00402-0 | Martin / issued 2003, print 2003, published 2003 / Study of the cold compaction of composite powders by the discrete element method (Acta Materialia) | slug key 'martinbouvard' joins the first two authors (Martin + Bouvard) |
| 18 | PARTIAL | mesarovicfleck2000_dissimilar_elastoplastic_indentation | 10.1016/s0020-7683(99)00328-5 | Mesarovic / issued 2000, print 2000, published 2000 / Frictionless indentation of dissimilar elastic–plastic spheres (International Journal of Solids and Structures) | slug key 'mesarovicfleck' joins the first two authors (Mesarovic + Fleck) |
| 19 | PARTIAL | sangros2019_dem_calendering_lib_electrode | 10.1016/j.powtec.2019.03.020 | Sangrós Giménez / issued 2019, print 2019, published 2019 / Numerical simulation of the behavior of lithium-ion battery electrodes during the calendaring process via the discrete element method (Powd… | slug 'sangros' matches only part of the first author's compound name 'Sangrós Giménez' |
| 20 | PARTIAL | sangros2020_dem_electrical_conductive_paths_assb | 10.1002/ceat.201900501 | Sangrós Giménez / issued 2020, print 2020, online 2020, published 2020 / Modeling the Electrical Conductive Paths within All‐Solid‐State Battery Electrodes (Chemical Engineering &amp; Technology) | slug 'sangros' matches only part of the first author's compound name 'Sangrós Giménez' |
| 21 | PARTIAL | sangros2020_lib_electrode_dem_mech_elec_ionic | 10.1002/ente.201900180 | Sangrós Giménez / issued 2019, print 2020, online 2019, published 2019 / Mechanical, Electrical, and Ionic Behavior of Lithium‐Ion Battery Electrodes via Discrete Element Method Simulations (Energy T… | slug 'sangros' matches only part of the first author's compound name 'Sangrós Giménez' |
| 22 | PARTIAL | thorntonning1998_adhesive_elastoplastic_contact | 10.1016/s0032-5910(98)00099-0 | Thornton / issued 1998, print 1998, published 1998 / A theoretical model for the stick/bounce behaviour of adhesive, elastic-plastic spheres (Powder Technology) | slug key 'thorntonning' joins the first two authors (Thornton + Ning) |
| 23 | PARTIAL | tovar2026_cold_spray_cathode_composite_dem_plastic_elastic_bond | 10.1016/j.surfcoat.2026.134102 | Gallegos Tovar / issued 2026, print 2026, published 2026 / Cold spray deposition of cathode composites modeled via a DEM plastic–elastic bond framework (Surface and Coatings Technology) | slug 'tovar' matches only part of the first author's compound name 'Gallegos Tovar' |
| 24 | PARTIAL | chung2008_dem_parameters_bulk_behaviour_confined_compression | 10.1080/02726350701759381 | Chung / issued 2007, print 2007, published 2007 / Influence of Discrete Element Model Parameters on Bulk Behavior of a Granular Solid under Confined Compression (Particulate Science and Technology) | year ±1 (online vs print?): card 2008 vs Crossref issued 2007, print 2007, published 2007 |
| 25 | PARTIAL | gadea2026_sse_hce_lhce_wse_lis_review | 10.1038/s43246-025-01026-4 | Gadea / issued 2025, online 2025, published 2025 / Design strategies and future directions of sparingly solvating electrolytes for lithium-sulfur batteries (Communications Materials) | year ±1 (online vs print?): card 2026 vs Crossref issued 2025, online 2025, published 2025 |
| 26 | PARTIAL | guan2026_feco_vs_in2s3_li2s_electrocrystallization | 10.1016/j.jechem.2026.09.072 | Guan / issued 2027, print 2027, published 2027 / Fe/Co codoping and sulfur-vacancy engineering regulating Li2S electrocrystallization in practical lithium-sulfur pouch cells (Journal of Energy Chemis… | year ±1 (online vs print?): card 2026 vs Crossref issued 2027, print 2027, published 2027 |
| 27 | PARTIAL | jun2026_ppma_econductive_binder_si_lowpressure_assb | 10.1038/s41467-025-66851-0 | Jun / issued 2025, online 2025, published 2025 / Electron-conductive binder for silicon negative electrode enabling low-pressure all-solid-state batteries (Nature Communications) | year ±1 (online vs print?): card 2026 vs Crossref issued 2025, online 2025, published 2025 |
| 28 | PARTIAL | kang2026_multiscale_inverse_design_ptfe_fibrillation_dry_electrode | 10.1038/s43246-025-01046-0 | Kang / issued 2025, online 2025, published 2025 / Multiscale insights enable rational design of solvent-free dry electrode processing for advanced battery electrode fabrication (Communications Materi… | year ±1 (online vs print?): card 2026 vs Crossref issued 2025, online 2025, published 2025 |
| 29 | PARTIAL | kurniawan2025_comparative_ensemble_uq_nnip | 10.1088/2632-2153/ae9fb4 | Kurniawan / issued 2026, print 2026, online 2026, published 2026 / Comparative study of ensemble-based uncertainty quantification methods for neural network interatomic potentials (Machine Learning: … | year ±1 (online vs print?): card 2025 vs Crossref issued 2026, print 2026, online 2026, published 2026 |
| 30 | PARTIAL | liu2026_ccto_colossal_dielectric_interlayer_dry_lpscl | 10.1016/j.jcis.2026.141891 | Liu / issued 2027, print 2027, published 2027 / Colossal-dielectric cathode interface engineering enables interfacial stability in dry-processed Li6PS5Cl solid-state batteries (Journal of Colloid and… | year ±1 (online vs print?): card 2026 vs Crossref issued 2027, print 2027, published 2027 |
| 31 | PARTIAL | maginn2019_best_practices_transport_selfdiffusivity_viscosity | 10.33011/livecoms.1.1.6324 | Maginn / issued 2018, online 2018, published 2018 / Best Practices for Computing Transport Properties 1. Self-Diffusivity and Viscosity from Equilibrium Molecular Dynamics [Article v1.0] (Living Jour… | year ±1 (online vs print?): card 2019 vs Crossref issued 2018, online 2018, published 2018 |
| 32 | PARTIAL | park2026_llzo_li13si4_dopant_interface_thermal_battery | 10.1016/j.jpowsour.2026.241733 | Park / issued 2027, print 2027, published 2027 / Dopant-controlled early-stage stability of LLZO/Li13Si4 interfaces for thermal batteries (Journal of Power Sources) | year ±1 (online vs print?): card 2026 vs Crossref issued 2027, print 2027, published 2027 |
| 33 | PARTIAL | tu2026_diffusion_descriptor_ml_li_sse_interface | 10.1016/j.jmst.2026.05.071 | Tu / issued 2027, print 2027, published 2027 / A diffusion descriptor integrated machine learning approach toward the discovery of solid-state electrolytes for lithium metal batteries (Journal of Mat… | year ±1 (online vs print?): card 2026 vs Crossref issued 2027, print 2027, published 2027 |
| 34 | PARTIAL | tu2026_diffusion_descriptor_ml_li_sse_interface__seminar_5min_qa | 10.1016/j.jmst.2026.05.071 | Tu / issued 2027, print 2027, published 2027 / A diffusion descriptor integrated machine learning approach toward the discovery of solid-state electrolytes for lithium metal batteries (Journal of Mat… | year ±1 (online vs print?): card 2026 vs Crossref issued 2027, print 2027, published 2027; note: companion file (e.g. a seminar script), not a paper card |
| 35 | PARTIAL | wang2026_domain_oriented_universal_machine_learning_potential | 10.1038/s41467-025-67982-0 | Wang / issued 2025, online 2025, published 2025 / Domain oriented universal machine learning potential enables fast exploration of chemical space of battery electrolytes (Nature Communications) | year ±1 (online vs print?): card 2026 vs Crossref issued 2025, online 2025, published 2025 |
| 36 | PARTIAL | xiao2020_interface_stability_ssb_review | 10.1038/s41578-019-0157-5 | Xiao / issued 2019, online 2019, published 2019 / Understanding interface stability in solid-state batteries (Nature Reviews Materials) | year ±1 (online vs print?): card 2020 vs Crossref issued 2019, online 2019, published 2019 |
| 37 | PARTIAL | zuo2022_chlorination_cathode_interface | 10.1002/anie.202213228 | Zuo / issued 2023, print 2023, online 2023, published 2023 / Impact of the Chlorination of Lithium Argyrodites on the Electrolyte/Cathode Interface in Solid‐State Batteries (Angewandte Chemie Interna… | year ±1 (online vs print?): card 2022 vs Crossref issued 2023, print 2023, online 2023, published 2023 |
| 38 | SLUG_UNPARSED | _TEMPLATE | — | — | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; no DOI on card (card says: <doi>); note: template file, not a paper card |
| 39 | SLUG_UNPARSED | ascend_horizon | — | — | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; no DOI on card (card says: n/a) |
| 40 | SLUG_UNPARSED | bzox_dry_zro2x_nmc_shell_coating_sulfide_assb | 10.1002/smll.73805 | Choi / issued 2026, print 2026, online 2026, published 2026 / Dry‐Crafted Charge‐Conductive ZrO 2 − x Cathode Shell Coating for High‐Performance Sulfide‐Based Solid‐State Batteries (Small) | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; DOI lookup: found in Crossref |
| 41 | SLUG_UNPARSED | dem_mechanical_stresses_ssb_electrode_cycling | 10.1016/j.ensm.2024.103527 | Alabdali / issued 2024, print 2024, published 2024 / Understanding mechanical stresses upon solid-state battery electrode cycling using discrete element method (Energy Storage Materials) | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; DOI lookup: found in Crossref |
| 42 | SLUG_UNPARSED | electromechanical_contact_model_particulate_systems | 10.1016/j.powtec.2024.119759 | Zhang / issued 2024, print 2024, published 2024 / An electro-mechanical contact model for particulate systems (Powder Technology) | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; DOI lookup: found in Crossref |
| 43 | SLUG_UNPARSED | hyun_han_argyrodite_moisture_degradation_design_principles | 10.1016/j.xcrp.2025.102600 | Hyun / issued 2025, print 2025, published 2025 / Elucidation of degradation mechanism of a Li-argyrodite solid electrolyte against moisture and proposal of design principles for robust stability (Cel… | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; DOI lookup: found in Crossref |
| 44 | SLUG_UNPARSED | interfacial_impedance_formulation_assb_cathode | 10.1021/acsami.4c01322 | Choi / issued 2024, print 2024, online 2024, published 2024 / Formulating Interfacial Impedances for Designing High-Energy and High-Power All-Solid-State Battery Cathodes (ACS Applied Materials &amp;… | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; DOI lookup: found in Crossref |
| 45 | SLUG_UNPARSED | intergranular_cracking_nmc811_jmca2023 | 10.1039/d3ta03057a | Parks / issued 2023, online 2023, published 2023 / Direct observations of electrochemically induced intergranular cracking in polycrystalline NMC811 particles (Journal of Materials Chemistry A) | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; DOI lookup: found in Crossref |
| 46 | SLUG_UNPARSED | jeio_tc3_me_065 | — | — | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; no DOI on card (card says: 미기재) |
| 47 | SLUG_UNPARSED | liyaru_gaf3_codoping_argyrodite | 10.34133/energymatadv.0227 | Li / issued 2026, print 2026, online 2026, published 2026 / Dual-Functional Ga/F Co-Doped Argyrodite Sulfide Electrolytes for All-Solid-State Lithium Batteries (Energy Material Advances) | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; DOI lookup: found in Crossref |
| 48 | SLUG_UNPARSED | marcolongo_ionic_correlations_failure_nernst_einstein | 10.1103/physrevmaterials.1.025402 | Marcolongo / issued 2017, online 2017, published 2017 / Ionic correlations and failure of Nernst-Einstein relation in solid-state electrolytes (Physical Review Materials) | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; DOI lookup: found in Crossref |
| 49 | SLUG_UNPARSED | nasa_jpl_d101146_energy_storage | — | — | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; no DOI on card (card says: 미확인) |
| 50 | SLUG_UNPARSED | nasa_jsc20793_revD | — | — | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; no DOI on card (card says: 미확인) |
| 51 | SLUG_UNPARSED | nasa_sabers_patents | — | — | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; no DOI on card (card says: n/a) |
| 52 | SLUG_UNPARSED | nasa_spears_2026 | — | — | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; no DOI on card (card says: n/a) |
| 53 | SLUG_UNPARSED | perseverance_ingenuity_battery | — | — | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; no DOI on card (card says: n/a` (원문 미기재)) |
| 54 | SLUG_UNPARSED | tailored_cathode_microstructure_low_pressure_assb | 10.1021/acsenergylett.4c03256 | Zhou / issued 2025, print 2025, online 2025, published 2025 / Tailored Cathode Composite Microstructure Enables Long Cycle Life at Low Pressure for All-Solid-State Batteries (ACS Energy Letters) | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; DOI lookup: found in Crossref |
| 55 | SLUG_UNPARSED | taufactor_tortuosity_factor_tomography_tool | 10.1016/j.softx.2016.09.002 | Cooper / issued 2016, print 2016, published 2016 / TauFactor: An open-source application for calculating tortuosity factors from tomographic data (SoftwareX) | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; DOI lookup: found in Crossref |
| 56 | SLUG_UNPARSED | ttu_ices_lunar_night | — | — | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; no DOI on card (card says: 미확인) |
| 57 | SLUG_UNPARSED | wet_processing_resolved_am_ssb_cathode_manufacturing | 10.1016/j.ensm.2024.103747 | Weitze / issued 2024, print 2024, published 2024 / Simulating solid-state battery cathode manufacturing via wet-processing with resolved active material geometries (Energy Storage Materials) | slug does not follow <firstauthor><year>[letter]_<topic>; author/year not compared; DOI lookup: found in Crossref |
| 58 | NO_DOI | abdullah1999_bulk_density_flowability_indicators | — | — | no DOI on card (card says: [미확인]); note: no clear English title on the card; candidate search not run |
| 59 | NO_DOI | ahn2026_cej_agno3_pvp_li3n_anodefree | — | — (candidates below) | no DOI on card (card says: n/a (미출판 투고본)); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 60 | NO_DOI | armstrong1974_elastic_recovery_surface_area_compacted_powders | — | — | no DOI on card (card says: [미확인]); note: no clear English title on the card; candidate search not run |
| 61 | NO_DOI | arzt1982_particle_coordination_densification_spheres | — | — | no DOI on card (card says: [미확인]); note: no clear English title on the card; candidate search not run |
| 62 | NO_DOI | banik2022_substitutions_oxidative_stability_argyrodite | — | — (candidates below) | no DOI on card (card says: n/a` (PDF에 DOI 미인쇄; FESTBATT 03XP0430F·DESY P22; 본문에 인쇄된 식별자); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 63 | NO_DOI | bardenhagen2000_mpm_granular_multibody_frictional_contact | — | — | no DOI on card (card says: [미확인]` (PDF 에 DOI 미인쇄 — 인쇄된 식별자는 PII `S0045-7825(99)00338-2`); note: no clear English title on the card; candidate search not run |
| 64 | NO_DOI | bardenhagen2001_mpm_improved_contact_granular_stress_waves | — | — | no DOI on card (card says: [미확인]` (PDF 에 DOI 미인쇄)); note: no clear English title on the card; candidate search not run |
| 65 | NO_DOI | bardenhagen2004_mpm_gimp_generalized_interpolation_cell_crossing | — | — | no DOI on card (card says: [미확인]` (PDF 에 DOI 미인쇄)); note: no clear English title on the card; candidate search not run |
| 66 | NO_DOI | bargatin2025_tether_2512_09044 | — | — (candidates below) | no DOI on card (card says: n/a` (첨부 원문 미기재)); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 67 | NO_DOI | basu2026_multifidelity_bandit_dopant_screening_funnel | — | — (candidates below) | no DOI on card (card says: n/a (arXiv:2604.10157v1)); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 68 | NO_DOI | begat2004_cohesive_adhesive_balance_afm_colloid_probe | — | — (candidates below) | no DOI on card (card says: [미확인]); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 69 | NO_DOI | begat2004_cohesive_adhesive_balance_partII_fine_particle_delivery | — | — (candidates below) | no DOI on card (card says: [미확인]); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 70 | NO_DOI | boschpadros2014_dem_liggghts_msc_thesis | — | — (candidates below) | no DOI on card (card says: n/a` (MSc thesis, 비출판)); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 71 | NO_DOI | bowens2017_iss_liion_startup_cycling | — | — (candidates below) | no DOI on card (card says: 없음 (워크숍 발표 슬라이드); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 72 | NO_DOI | buslik1973_universal_homogeneity_mixing_index | — | — | no DOI on card (card says: [미확인]); note: no clear English title on the card; candidate search not run |
| 73 | NO_DOI | chen2026_hot_ai_cold_space_thermal_scheduling | — | — (candidates below) | no DOI on card; note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 74 | NO_DOI | choi2024_digital_twin_review_echem | — | — | no DOI on card (card says: —(매거진, DOI 없음)); note: DOI-like strings in the header are not in the card's DOI field (not checked): 10.1021/acsenergylett.4c01931; note: no clear English title on the card; candidate search not run |
| 75 | NO_DOI | dalton2021_iss_liion | — | — (candidates below) | no DOI on card (card says: 없음 (발표 자료)); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 76 | NO_DOI | deng2026_polysulfate_layer_moisture_oxidation_lpsc__seminar_5min_qa | — | — | no DOI on card; note: companion file (e.g. a seminar script), not a paper card; note: no clear English title on the card; candidate search not run |
| 77 | NO_DOI | dyre2004_hopping_models_ion_conduction_noncrystals | — | — (candidates below) | no DOI on card (card says: ; this is the short proceedings/lecture companion to the ful); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 78 | NO_DOI | egermann1980_ordered_vs_random_adhesion_pseudorandom_mixture_homogeneity | — | — | no DOI on card (card says: [미확인]` (원문에 인쇄 없음); note: no clear English title on the card; candidate search not run |
| 79 | NO_DOI | egermann1980_suggestions_nomenclature_powder_mixtures | — | — | no DOI on card (card says: [미확인]); note: no clear English title on the card; candidate search not run |
| 80 | NO_DOI | egermann1983_ordered_vs_interactive_mixture_nomenclature | — | — | no DOI on card (card says: [미확인]` (원문에 인쇄 없음); note: no clear English title on the card; candidate search not run |
| 81 | NO_DOI | fan2026_sulfide_assb_stability_review_ECERD2600097 | — | — (candidates below) | no DOI on card (card says: 없음(미출판; draft 내 placeholder "10.1002/((please add manuscript); note: DOI-like strings in the header are not in the card's DOI field (not checked): 10.1002/((please; note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 82 | NO_DOI | feilden2024_starcloud_train_ai_in_space | — | — (candidates below) | no DOI on card (card says: 없음 (회사 백서); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 83 | NO_DOI | gan2026_defective_carbon_orr_selectivity_review | — | — (candidates below) | no DOI on card (card says: n/a` (Accepted Manuscript — PDF 어디에도 이 편 자신의 DOI 가 없다); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 84 | NO_DOI | grey1969_hausner_ratio_metal_powders | — | — | no DOI on card (card says: [미확인]` (원문에 인쇄 없음); note: no clear English title on the card; candidate search not run |
| 85 | NO_DOI | he2026_cryo4dstem_chloride_migration_moisture_argyrodite | — | — (candidates below) | no DOI on card (card says: n/a — 미출판 원고** (저널·접수/게재일·DOI 표기 없음, Word 내보내기 PDF); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 86 | NO_DOI | hersey1975_ordered_mixing_concept | — | — | no DOI on card (card says: [미확인]` (원문에 인쇄 없음); note: no clear English title on the card; candidate search not run |
| 87 | NO_DOI | hu2026_foundation_model_surrogates_active_learning | — | — (candidates below) | no DOI on card (card says: 없음` (본문 각주에 `DOI:000000/11111` 이라는 **자리표시자**가 그대로 남아 있다)); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 88 | NO_DOI | imbalzano2021_committee_uq_md_thermodynamic_averages | — | — (candidates below) | no DOI on card (card says: n/a (PDF 에 없음)); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 89 | NO_DOI | islam2026_microstructure_resolved_impedance_lpscl_symmetric_cell | — | — (candidates below) | no DOI on card (card says: n/a (manuscript — 저널·DOI 미확인; Word→PDF 2026-09-14 생성본, 16 pp); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 90 | NO_DOI | johnson1971_jkr_surface_energy_contact_elastic_solids | — | — (candidates below) | no DOI on card (card says: [미확인]); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 91 | NO_DOI | kauwe2021_ml_materials_properties_dissertation_sparks | — | — (candidates below) | no DOI on card (card says: (장별, 아래 §2)); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 92 | NO_DOI | kim2025_csp_metastable_edge_sharing_sse__seminar_5min_qa | — | — | no DOI on card; note: companion file (e.g. a seminar script), not a paper card; note: no clear English title on the card; candidate search not run |
| 93 | NO_DOI | kim2026_li_argyrodite_sei_reactive_md | — | — (candidates below) | no DOI on card (card says: n/a); note: DOI-like strings in the header are not in the card's DOI field (not checked): 10.6084/m9.figshare.30272386.v1; note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 94 | NO_DOI | li2026_na_sulfide_halide_interface_review | — | — (candidates below) | no DOI on card (card says: ⛔ `n/a` (AM 자리표시자 `10.1039/x0xx00000x` — 확정 DOI 미발급)); note: DOI-like strings in the header are not in the card's DOI field (not checked): 10.1039/x0xx00000x; note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 95 | NO_DOI | liu2026_ab_site_substitution_high_entropy_perovskite_al | — | — (candidates below) | no DOI on card (card says: n/a (본문 미확보)); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 96 | NO_DOI | liu2026_ai_ready_finetuning_solid_solid_interfaces | — | — (candidates below) | no DOI on card (card says: n/a (preprint)); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 97 | NO_DOI | lu2026_li_ag_interface_thermodynamics_kinetics | — | — (candidates below) | no DOI on card (card says: n/a (자료 DOI `10.18126/gfpd-mm33); note: DOI-like strings in the header are not in the card's DOI field (not checked): 10.18126/gfpd-mm33; note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 98 | NO_DOI | lynch2026_greenkubo_mlip_conductivity_thesis | — | — (candidates below) | no DOI on card (card says: n/a (학위논문)); note: DOI-like strings in the header are not in the card's DOI field (not checked): 10.1103/physrevmaterials.8.065401; note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 99 | NO_DOI | makino2026_mlip_battery_materials_review | — | — (candidates below) | no DOI on card (card says: 미인쇄 (Accepted Manuscript — 편집 전 원고라 DOI/권·쪽 미부여)); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 100 | NO_DOI | molerus1975_theory_of_yield_cohesive_powders | — | — (candidates below) | no DOI on card (card says: [미확인]); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 101 | NO_DOI | morrissey2013_eepa_elastoplastic_adhesion_dem_iron_ore_fines_thesis | — | — | no DOI on card (card says: [미확인 — 학위논문, DOI); note: no clear English title on the card; candidate search not run |
| 102 | NO_DOI | nase2001_granular_bond_collision_number_wet_cohesion | — | — | no DOI on card (card says: [미확인]` (원문에 DOI 인쇄 없음); note: no clear English title on the card; candidate search not run |
| 103 | NO_DOI | oguchi1986_contact_electrification_inorganic_binary_compounds | — | — | no DOI on card (card says: [미확인]); note: no clear English title on the card; candidate search not run |
| 104 | NO_DOI | onoda1990_random_loose_packing_uniform_spheres_dilatancy_onset | — | — | no DOI on card (card says: [미확인]` (쪽에 인쇄 없음); note: DOI-like strings in the header are not in the card's DOI field (not checked): 10.1103/physrevlett.64.2727; note: no clear English title on the card; candidate search not run |
| 105 | NO_DOI | pan2026_thesis_rate_capable_energy_dense_cathode_composites | — | — | no DOI on card (card says: n/a — 학위논문 (DOI 미인쇄); note: DOI-like strings in the header are not in the card's DOI field (not checked): 10.1149/1945-7111/ad5d9d; note: no clear English title on the card; candidate search not run |
| 106 | NO_DOI | pfeffer2001_dry_particle_coating_engineered_particulates | — | — | no DOI on card (card says: [미확인]` (원문에 DOI 인쇄 없음); note: no clear English title on the card; candidate search not run |
| 107 | NO_DOI | pinson1998_coordination_number_binary_sphere_mixtures | — | — | no DOI on card (card says: [미확인]); note: no clear English title on the card; candidate search not run |
| 108 | NO_DOI | shenouda2020_dem_metal_powder_am_liggghts_tutorial | — | — | no DOI on card (card says: 없음, LLNL OSTI 기술보고서)); note: no clear English title on the card; candidate search not run |
| 109 | NO_DOI | steffen2008_mpm_implementation_choices_gimp_bspline_boundary | — | — | no DOI on card (card says: [미확인]` (PDF 에 이 논문의 DOI 가 인쇄되지 않았다 — 원문 안의 DOI 는 인용 논문 Steff); note: DOI-like strings in the header are not in the card's DOI field (not checked): 10.1002/nme.2360; note: no clear English title on the card; candidate search not run |
| 110 | NO_DOI | stewart2001_dem_pept_bladed_mixer_detailed_comparison | — | — | no DOI on card (card says: [미확인] (원문에 DOI 인쇄 없음 — 첫 쪽 바닥에 PII `S0009-2509(01)00190-7` 만); note: no clear English title on the card; candidate search not run |
| 111 | NO_DOI | sulsky1994_mpm_particle_method_history_dependent_materials | — | — | no DOI on card (card says: [미확인]` (첫 쪽); note: no clear English title on the card; candidate search not run |
| 112 | NO_DOI | swinkels1983_hip_densification_plastic_yield_creep_mechanisms | — | — | no DOI on card (card says: [미확인]); note: DOI-like strings in the header are not in the card's DOI field (not checked): 10.1016/0001-6160(83)90129-3; note: no clear English title on the card; candidate search not run |
| 113 | NO_DOI | tabakovic2026_mechanical_stress_eis_ica_drt_dfn | — | — | no DOI on card (card says: n/a (SSRN abstract 6915446 — 프리프린트, DOI 미기재)); note: no clear English title on the card; candidate search not run |
| 114 | NO_DOI | thiel1981_comment_ordered_random_mixture_nomenclature | — | — | no DOI on card (card says: 미인쇄); note: no clear English title on the card; candidate search not run |
| 115 | NO_DOI | thorntonyin1991_oblique_impact_elastic_spheres_adhesion | — | — | no DOI on card (card says: [미확인 — 원문에 인쇄 없음); note: no clear English title on the card; candidate search not run |
| 116 | NO_DOI | thummala2025_when_compute_2512_17054 | — | — (candidates below) | no DOI on card (card says: n/a` (본문 미기재)); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 117 | NO_DOI | tompa2026_finetuning_mlip_foundation_strategies | — | — (candidates below) | no DOI on card (card says: n/a (preprint)); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 118 | NO_DOI | turyshev2026a_space_ai_dc_physics | — | — (candidates below) | no DOI on card (card says: 미확인); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 119 | NO_DOI | turyshev2026b_orbital_ai_dc_eclipse_battery | — | — (candidates below) | no DOI on card (card says: 없음 (preprint); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 120 | NO_DOI | uma2026_family_of_universal_models_for_atoms | — | — (candidates below) | no DOI on card (card says: 미부여 — preprint)); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 121 | NO_DOI | vanberkel2026_interconnect_bottlenecks | — | — (candidates below) | no DOI on card (card says: n/a (원문 미기재)); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 122 | NO_DOI | walton1993_chute_flow_hysteretic_normal_3d_tangential_contact_dem | — | — | no DOI on card (card says: [미확인]); note: no clear English title on the card; candidate search not run |
| 123 | NO_DOI | xu2026_xlsdft_linear_scaling_100m_atoms | — | — (candidates below) | no DOI on card (card says: 없음 (arXiv 프리프린트 2609.13115v1)); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |
| 124 | NO_DOI | yost2026_nasa_smallsat_soa_power | — | — (candidates below) | no DOI on card (card says: 없음); note: candidates = Crossref title search (unverified, text only; nothing was written into the card) |

## NO_DOI candidates (Crossref title search; unverified, text only)

- **ahn2026_cej_agno3_pvp_li3n_anodefree** -- card title: Electrochemical precursor conversion for coupled control of Li nucleation and transport in anode-free all-solid-state batteries
  - 10.1021/acsenergylett.4c03250.s004; ? ?; Electrochemical Grain Refinement Enables High-Performance LithiumAluminum-Anode-Based All-Solid-State Batteries (); Crossref score 48.28851; title overlap 0.50
  - 10.1021/acsenergylett.4c03250.s001; ? ?; Electrochemical Grain Refinement Enables High-Performance LithiumAluminum-Anode-Based All-Solid-State Batteries (); Crossref score 48.24785; title overlap 0.50
  - 10.1021/acsenergylett.4c03250.s005; ? ?; Electrochemical Grain Refinement Enables High-Performance LithiumAluminum-Anode-Based All-Solid-State Batteries (); Crossref score 48.24785; title overlap 0.50

- **banik2022_substitutions_oxidative_stability_argyrodite** -- card title: Can substitutions affect the oxidative stability of lithium argyrodite solid electrolytes?
  - 10.1021/acsaem.1c03599.s001; ? ?; Can Substitutions Affect the Oxidative Stability of Lithium Argyrodite Solid Electrolytes? (); Crossref score 90.42289; title overlap 1.00
  - 10.1021/acsaem.1c03599; Banik 2022; Can Substitutions Affect the Oxidative Stability of Lithium Argyrodite Solid Electrolytes? (ACS Applied Energy Materials); Crossref score 54.255363; title overlap 1.00
  - 10.26434/chemrxiv-2021-3j2sz; Banik 2021; Can substitutions affect the oxidative stability of lithium argyrodite solid electrolytes? (); Crossref score 66.01114; title overlap 1.00

- **bargatin2025_tether_2512_09044** -- card title: Tether-Based Architecture for Solar-Powered Orbital AI Data Centers
  - 10.2514/6.2026-1237; Bargatin 2026; Tether-Based Architecture for Solar-Powered Orbital Data Centers (AIAA SCITECH 2026 Forum); Crossref score 58.976044; title overlap 1.00
  - 10.1007/s44163-025-00823-7; Ali 2026; AI enhanced energy governance for solar powered data centers toward intelligent sustainable and resilient architectures (Discover Artificial Intelligence); Crossref score 31.960114; title overlap 0.57
  - 10.1109/icicke70053.2026.11795895; Patil 2026; AI-Assisted Predictive Thermal Management Architecture for Sustainable Space-Based Data Centers: A Feasibility Study for Future Orbital Cloud Computing (2026 2nd International Conference on Intelligent Computing and Knowledge Extrac…); Crossref score 31.188532; title overlap 0.57

- **basu2026_multifidelity_bandit_dopant_screening_funnel** -- card title: Accelerated Dopant Screening in Oxide Semiconductors via Multi-Fidelity Contextual Bandits and a Three-Tier DFT Validation Funnel
  - 10.70675/8c95f9b7zb82bz4d57z99d3zb2f27506b4e4; Galichet ?; Contributions to Multi-Armed Bandits : Risk-Awareness and Sub-Sampling for Linear Contextual Bandits (); Crossref score 33.871555; title overlap 0.30
  - 10.2139/ssrn.5639570; Salem 2025; Accelerated Discovery of 2D Optoelectronic Materials via Interpretable Graph Neural Networks and High-Throughput DFT Screening (); Crossref score 30.658663; title overlap 0.25
  - 10.22541/au.176132828.84007682/v1; Salem 2025; Accelerated Discovery of 2D OptoelectronicMaterials via Interpretable Graph Neural Networks and High Throughput DFT Screening (); Crossref score 30.634703; title overlap 0.27

- **begat2004_cohesive_adhesive_balance_afm_colloid_probe** -- card title: The Cohesive-Adhesive Balances in Dry Powder Inhaler Formulations I: Direct Quantification by Atomic Force Microscopy
  - 10.1023/b:pham.0000041453.24419.8a; Begat 2004; The Cohesive-Adhesive Balances in Dry Powder Inhaler Formulations I: Direct Quantification by Atomic Force Microscopy (Pharmaceutical Research); Crossref score 83.1566; title overlap 1.00
  - 10.1023/b:pham.0000045236.60029.cb; Begat 2004; The Cohesive-Adhesive Balances in Dry Powder Inhaler Formulations II: Influence on Fine Particle Delivery Characteristics (Pharmaceutical Research); Crossref score 53.924114; title overlap 0.58
  - 10.1016/j.ijpharm.2015.08.051; Weiss 2015; Characterisation of dry powder inhaler formulations using atomic force microscopy (International Journal of Pharmaceutics); Crossref score 52.03351; title overlap 0.88

- **begat2004_cohesive_adhesive_balance_partII_fine_particle_delivery** -- card title: The Cohesive-Adhesive Balances in Dry Powder Inhaler Formulations II: Influence on Fine Particle Delivery Characteristics
  - 10.1023/b:pham.0000045236.60029.cb; Begat 2004; The Cohesive-Adhesive Balances in Dry Powder Inhaler Formulations II: Influence on Fine Particle Delivery Characteristics (Pharmaceutical Research); Crossref score 84.70993; title overlap 1.00
  - 10.14356/kona.2005014; Begat 2005; The Influence of Force Control Agents on the Cohesive-Adhesive Balance in Dry Powder Inhaler Formulations (KONA Powder and Particle Journal); Crossref score 55.84414; title overlap 0.64
  - 10.1023/b:pham.0000041453.24419.8a; Begat 2004; The Cohesive-Adhesive Balances in Dry Powder Inhaler Formulations I: Direct Quantification by Atomic Force Microscopy (Pharmaceutical Research); Crossref score 53.670834; title overlap 0.58

- **boschpadros2014_dem_liggghts_msc_thesis** -- card title: Discrete element simulations with LIGGGHTS
  - 10.1002/9781118062142.ch94; Kloss 2011; LIGGGHTS – Open Source Discrete Element Simulations of Granular Materials Based on Lammps (Supplemental Proceedings); Crossref score 35.05901; title overlap 1.00
  - 10.1002/0470020180.ch9; ? 2004; Computational Aspects of Combined Finite‐Discrete Element Simulations (The Combined Finite‐Discrete Element Method); Crossref score 27.706657; title overlap 0.75
  - 10.1002/0470020180.ch6; ? 2004; Sensitivity to Initial Conditions in Combined Finite‐Discrete Element Simulations (The Combined Finite‐Discrete Element Method); Crossref score 27.132744; title overlap 0.75

- **bowens2017_iss_liion_startup_cycling** -- card title: International Space Station Lithium-Ion Battery Start-Up and Cycling
  - 10.1021/acs.nanolett.5b04276.s002; ? ?; Lithium-Ion Battery Cycling for Magnetism Control (); Crossref score 39.830704; title overlap 0.67
  - 10.1021/acs.nanolett.5b04276.s001; ? ?; Lithium-Ion Battery Cycling for Magnetism Control (); Crossref score 39.755577; title overlap 0.67
  - 10.1021/jacs.1c09006.s001; ? ?; Steric Effect Tuned Ion Solvation Enabling Stable Cycling of High-Voltage Lithium Metal Battery (); Crossref score 35.235397; title overlap 0.50

- **chen2026_hot_ai_cold_space_thermal_scheduling** -- card title: Hot AI in Cold Space: Thermal-Crosstalk-Aware Scheduling for Sustainable Orbital AI Clusters
  - 10.1109/icaisf70757.2026.11767409; Chandrasekaran 2026; Uncertainty-Governed Agentic AI for Sustainable Healthcare: Unifying Administrative Context Engineering and Carbon-Aware Operational Scheduling (2026 2nd International Conference on AI and Emerging Technology For Sustainable…); Crossref score 35.950233; title overlap 0.30
  - 10.47191/ijmcr/v14ispc3.20; Pawar 2026; AI-Aware Operating System Architecture: Redefining Scheduling and Memory Management (International Journal of Mathematics And Computer Research); Crossref score 33.592236; title overlap 0.25
  - 10.66104/v13w3915; Neto 2026; Thermal-Crosstalk-Aware Scheduling and Model Predictive Dynamic Voltage and Frequency Scaling for Spaceborne Multi-Chip AI Clusters in Deep Vacuum: Lumped Mult… (REMUNOM); Crossref score 33.509094; title overlap 0.50

- **dalton2021_iss_liion** -- card title: International Space Station Lithium-Ion Battery Safety Considerations
  - 10.1002/9781119772170.ch7; Barrera 2022; Space Battery Safety and Reliability (Spacecraft Lithium‐Ion Battery Power Systems); Crossref score 36.255066; title overlap 0.75
  - 10.1002/9781394342938.ch5; Zhang 2025; Lithium‐Ion Battery Cell and Pack Design Considerations (The Safety Challenges and Strategies of Using Lithium‐Ion Batteries); Crossref score 36.05317; title overlap 0.57
  - 10.1016/c2025-0-01812-4; ? 2026; Lithium-ion Battery Safety (); Crossref score 36.01577; title overlap 1.00

- **dyre2004_hopping_models_ion_conduction_noncrystals** -- card title: Hopping models for ion conduction in noncrystals
  - 10.1142/9789812706904_0018; Dyre 2007; HOPPING MODELS FOR ION CONDUCTION IN NONCRYSTALS (Superionic Conductor Physics); Crossref score 49.980938; title overlap 1.00
  - 10.1021/acs.jpcb.8b09439.s004; ? ?; Direct Evidence for Li Ion Hopping Conduction in Highly Concentrated Sulfolane-Based Liquid Electrolytes (); Crossref score 30.043005; title overlap 0.60
  - 10.1021/acs.jpcb.8b09439.s002; ? ?; Direct Evidence for Li Ion Hopping Conduction in Highly Concentrated Sulfolane-Based Liquid Electrolytes (); Crossref score 30.03298; title overlap 0.60

- **fan2026_sulfide_assb_stability_review_ECERD2600097** -- card title: Stability Issues in Sulfide-Based All-Solid-State Batteries: From Material Properties to Electrode Interfaces
  - 10.1021/acsami.1c24895.s001; ? ?; Facile Method for the Formation of Intimate Interfaces in Sulfide-Based All-Solid-State Batteries (); Crossref score 51.448517; title overlap 0.60
  - 10.1021/acsaem.9b01118.s001; ? ?; Two-Dimensional Hybrid Halide Perovskite as Electrode Materials for All-Solid-State Lithium Secondary Batteries Based on Sulfide Solid Electrolytes (); Crossref score 50.031586; title overlap 0.55
  - 10.1021/acsaem.0c02657.s001; ? ?; Synthesis and Electrochemical Properties of Li3CuS2 as a Positive Electrode Material for All-Solid-State Batteries (); Crossref score 49.77774; title overlap 0.64

- **feilden2024_starcloud_train_ai_in_space** -- card title: Why we should train AI in space
  - 10.1007/978-1-349-20888-3_1; Evans 1990; Why Should We Care? (Why Should We Care?); Crossref score 31.136383; title overlap 0.67
  - 10.15200/winn.145264.45703; Sarma 2016; Should We Train Scientific Generalists? (); Crossref score 30.81575; title overlap 0.50
  - 10.52202/083074-0060; Ravishankar 2025; Why Should We Care About Astrobiology? (IAF/IAA Space Life Sciences Symposium); Crossref score 30.56596; title overlap 0.50

- **gan2026_defective_carbon_orr_selectivity_review** -- card title: Unraveling the Catalytic Mechanisms of Defective Carbons for Selective 2e⁻/4e⁻ Oxygen Reduction: From Intrinsic Defects to Synergies with Heteroatoms and Single-Metal Atoms
  - 10.1039/d6cc05054a; Gan 2026; Unraveling the catalytic mechanisms of defective carbons for selective 2e − /4e − oxygen reduction: from intrinsic defects to synergies with heteroatoms and si… (Chemical Communications); Crossref score 108.67578; title overlap 1.00
  - 10.1021/acsami.9b20920.s001; ? ?; Oxidase-Inspired Selective 2e/4e Reduction of Oxygen on Electron-Deficient Cu (); Crossref score 50.89702; title overlap 0.43
  - 10.1021/jz301476w.s001; ? ?; Unifying the 2e and 4e Reduction of Oxygen on Metal Surfaces (); Crossref score 50.809193; title overlap 0.60

- **he2026_cryo4dstem_chloride_migration_moisture_argyrodite** -- card title: Visualizing surface-reaction-driven chloride migration and cascading failure in sulfide solid electrolytes
  - 10.1021/acs.cgd.6c00622.s001; ? ?; Moisture-Tolerant Sulfide Solid Electrolytes Enabled by Gas-Phase Surface Engineering (); Crossref score 35.73904; title overlap 0.40
  - 10.1021/acsaem.5c02258.s001; ? ?; Prediction of Cyclic Stress-Induced Mechanical Failure in Sulfide-Based Solid Electrolytes: A Reactive Molecular Dynamics Study (); Crossref score 33.614902; title overlap 0.36
  - 10.1021/acs.nanolett.1c04076.s002; ? ?; Size-Dependent Chemomechanical Failure of Sulfide Solid Electrolyte Particles during Electrochemical Reaction with Lithium (); Crossref score 32.255135; title overlap 0.36

- **hu2026_foundation_model_surrogates_active_learning** -- card title: Foundation-Model Surrogates Enable Data-Efficient Active Learning for Materials Discovery
  - 10.21203/rs.3.rs-4970585/v1; Walter 2024; Foundation model for efficient biological discovery in single-molecule data (); Crossref score 34.375732; title overlap 0.62
  - 10.1021/acsami.3c17377.s001; ? ?; Efficient Machine Learning Model Focusing on Active Sites for the Discovery of Bifunctional Oxygen Electrocatalysts in Binary Alloys (); Crossref score 31.268147; title overlap 0.50
  - 10.1101/2024.08.26.609721; Li 2024; Foundation model for efficient biological discovery in single-molecule data (); Crossref score 30.863491; title overlap 0.62

- **imbalzano2021_committee_uq_md_thermodynamic_averages** -- card title: Uncertainty estimation by committee models for molecular dynamics and thermodynamic averages
  - 10.1016/b978-0-323-85398-9.00016-2; Sadus 2024; Ensembles, thermodynamic averages, and particle dynamics (Molecular Simulation of Fluids); Crossref score 32.99004; title overlap 0.60
  - 10.1021/acs.jpcb.4c08344.s001; ? ?; Thermodynamic Parameter Estimation for Modified Oligonucleotides Using Molecular Dynamics Simulations (); Crossref score 31.309122; title overlap 0.50
  - 10.1520/d5296-19; D20 Committee ?; Test Method for Molecular Weight Averages and Molecular Weight Distribution of Polystyrene by High Performance Size-Exclusion Chromatography (); Crossref score 26.783922; title overlap 0.25

- **islam2026_microstructure_resolved_impedance_lpscl_symmetric_cell** -- card title: Microstructure-Resolved Impedance Modeling of Solid-State Batteries
  - 10.1021/acsami.8b06705.s003; ? ?; High Capacity Garnet-Based All-Solid-State Lithium Batteries: Fabrication and 3D-Microstructure Resolved Modeling (); Crossref score 46.336006; title overlap 0.86
  - 10.1021/acsami.8b06705.s002; ? ?; High Capacity Garnet-Based All-Solid-State Lithium Batteries: Fabrication and 3D-Microstructure Resolved Modeling (); Crossref score 46.212654; title overlap 0.86
  - 10.1021/acsami.8b06705.s001; ? ?; High Capacity Garnet-Based All-Solid-State Lithium Batteries: Fabrication and 3D-Microstructure Resolved Modeling (); Crossref score 46.19564; title overlap 0.86

- **johnson1971_jkr_surface_energy_contact_elastic_solids** -- card title: Surface energy and the contact of elastic solids
  - 10.70675/4d896a45z7b9bz42d2z8606z9acaa7848884; Blumentals ?; Numerical modelling of thin elastic solids in contact (); Crossref score 28.495403; title overlap 0.60
  - 10.1017/cbo9781139171731.005; ? 1985; Normal contact of elastic solids – Hertz theory (Contact Mechanics); Crossref score 28.457245; title overlap 0.60
  - 10.3103/s0025654417010083; Frolenkova 2017; Surface energy and adhesion energy of elastic bodies (Mechanics of Solids); Crossref score 28.199718; title overlap 0.60

- **kauwe2021_ml_materials_properties_dissertation_sparks** -- card title: Machine Learning of Materials Properties
  - 10.1021/acs.jpcc.9b01045.s003; ? ?; Machine Learning-Aided Design of Materials with Target Elastic Properties (); Crossref score 24.847214; title overlap 1.00
  - 10.1021/acs.jpcc.9b01045.s001; ? ?; Machine Learning-Aided Design of Materials with Target Elastic Properties (); Crossref score 24.741434; title overlap 1.00
  - 10.1021/acs.jpcc.9b01045.s002; ? ?; Machine Learning-Aided Design of Materials with Target Elastic Properties (); Crossref score 24.706596; title overlap 1.00

- **kim2026_li_argyrodite_sei_reactive_md** -- card title: Deciphering Li₂S-like SEI Formation Mechanism at Li/Argyrodite Anodic Interfaces via Large-Scale Machine-Learned Reactive Dynamics
  - 10.2139/ssrn.7357990; Kim 2026; Deciphering Li2S-like SEI Formation Mechanism at Li/Argyrodite Anodic Interfaces via Large-Scale Machine-Learned Reactive Dynamics (); Crossref score 117.38646; title overlap 1.00
  - 10.2139/ssrn.6772406; Kim 2026; Deciphering Li2S-like SEI Formation Mechanism at Li/Argyrodite Anodic Interfaces via Large-Scale Machine-Learned Reactive Dynamics (); Crossref score 117.152306; title overlap 1.00
  - 10.2139/ssrn.6020397; Kim 2026; Deciphering Li₂S-like SEI Formation Mechanism at Li/Argyrodite Anodic Interfaces via Large-Scale Machine-Learned Reactive Dynamics (); Crossref score 112.262474; title overlap 1.00

- **li2026_na_sulfide_halide_interface_review** -- card title: Interfacial Chemistry of Sulfide and Halide Solid Electrolytes in All Solid-State Sodium Batteries: From Single Electrolytes to Functionally Partitioned Architectures
  - 10.1039/d6sc05921j; Li 2026; Interfacial chemistry of sulfide and halide solid electrolytes in all solid-state sodium batteries: from single electrolytes to functionally partitioned archit… (Chemical Science); Crossref score 105.62173; title overlap 1.00
  - 10.1021/acsami.4c01652.s001; ? ?; Halide and Sulfide Electrolytes in Cathode Composites for Sodium All-Solid-State Batteries and their Stability (); Crossref score 83.7583; title overlap 0.73
  - 10.1021/acs.nanolett.6c02765.s001; ? ?; Sulfur-Enabled Structural Amorphization and Operando Interfacial Densification in Halide-Based Solid Electrolytes for Long-Lasting All-Solid-State Sodium Batte… (); Crossref score 80.40513; title overlap 0.57

- **liu2026_ab_site_substitution_high_entropy_perovskite_al** -- card title: Substitutional Effects at A- and B-Sites in High-Entropy ABO₃ Perovskites: Insights from Machine Learning-Accelerated Simulations and Active Learning
  - 10.1016/j.susmat.2026.e02070; Liu 2026; Substitutional effects at A- and B-sites in high-entropy ABO3 perovskites: Insights from machine learning-accelerated simulations and active learning (Sustainable Materials and Technologies); Crossref score 79.43703; title overlap 1.00
  - 10.1021/acs.jpcb.5c04764.s001; ? ?; Physicochemical Properties and Structure of FLiBeTh Salts: Insights from Machine Learning Accelerated Molecular Dynamics Simulations (); Crossref score 46.94968; title overlap 0.42
  - 10.1021/acs.jpca.6c00238.s001; ? ?; Machine Learning-Accelerated Path Integral Molecular Dynamics and 13C NMR Simulations Unlock New Insights into Quantum Effects in C60 Fullerene (); Crossref score 44.840656; title overlap 0.46

- **liu2026_ai_ready_finetuning_solid_solid_interfaces** -- card title: An AI-Ready Fine-Tuning Framework for Accurate Machine-Learning Interatomic Potentials in Solid–Solid Battery Interfaces
  - 10.1021/acs.jctc.6c00746.s001; ? ?; Self-Consistent Biased Fine-Tuning for Highly Accurate Reaction-Specific Machine-Learning Interatomic Potentials (); Crossref score 63.118126; title overlap 0.58
  - 10.26434/chemrxiv.15002012/v1; Steffen 2026; Self-consistent biased fine-tuning for highly accurate reaction-specific machine-learning interatomic potentials (); Crossref score 60.400642; title overlap 0.58
  - 10.26434/chemrxiv.15011777/v1; Agarwal 2026; Applicability Domain of Universal Machine Learning Interatomic Potentials at Solid-State Battery Interfaces (); Crossref score 58.268284; title overlap 0.64

- **lu2026_li_ag_interface_thermodynamics_kinetics** -- card title: Thermodynamics and kinetics of lithium at the silver-lithium battery interface
  - 10.1021/acsenergylett.5c01019.s001; ? ?; Concentration-Dependent Thermodynamics and Kinetics in Lithium-Metal Battery Electrolytes: Implications for Coulombic Efficiency (); Crossref score 44.420242; title overlap 0.67
  - 10.1007/978-94-011-4333-2_23; Weppner 2000; Solid State Electrochemical Methods for the Characterization of the Kinetics, Thermodynamics and Phase Equilibria of Lithium Battery Materials (Materials for Lithium-Ion Batteries); Crossref score 39.709362; title overlap 0.67
  - 10.1149/ma2009-02/7/422; Cox 2009; Thermodynamics and Kinetics of Lithium Storage in High Rate Hollow Carbon Nanosphere Based Lithium Ion Battery Anodes (ECS Meeting Abstracts); Crossref score 38.037113; title overlap 0.67

- **lynch2026_greenkubo_mlip_conductivity_thesis** -- card title: A Computational Investigation of Solid Electrolyte Materials Using First Principles and Machine Learning Methodologies
  - 10.1021/acsaem.2c02747.s001; ? ?; Effects of F and Cl Doping in Cubic Li7La3Zr2O12 Solid Electrolyte: A First-Principles Investigation (); Crossref score 37.232346; title overlap 0.56
  - 10.32657/10220/47566; Wang ?; Computational modeling investigation of electrolyte materials in solid oxide electrolyser cell (); Crossref score 36.081753; title overlap 0.56
  - 10.3390/ma17081810; Qi 2024; Machine Learning-Accelerated First-Principles Study of Atomic Configuration and Ionic Diffusion in Li10GeP2S12 Solid Electrolyte (Materials); Crossref score 36.02151; title overlap 0.60

- **makino2026_mlip_battery_materials_review** -- card title: Machine-Learned Interatomic Potentials for Battery Materials: From Fundamental Methodology to Emerging Applications in Electrodes, Electrolytes, and Interfaces
  - 10.1039/d6cp01595f; Makino 2026; Machine-learned interatomic potentials for battery materials: from fundamental methodology to emerging applications in electrodes, electrolytes, and interfaces (Physical Chemistry Chemical Physics); Crossref score 73.24479; title overlap 1.00
  - 10.1021/acsaem.1c02363.s001; ? ?; On the Role of Long-Range Electrostatics in Machine-Learned Interatomic Potentials for Complex Battery Materials (); Crossref score 52.164722; title overlap 0.55
  - 10.1021/acs.jctc.6c00579.s001; ? ?; Overcoming Sampling Limitations Using Machine-Learned Interatomic Potentials: The Case of Water-in-Salt Electrolytes (); Crossref score 49.2185; title overlap 0.45

- **molerus1975_theory_of_yield_cohesive_powders** -- card title: Theory of Yield of Cohesive Powders
  - 10.1016/0032-5910(75)85025-x; Molerus 1975; Theory of yield of cohesive powders (Powder Technology); Crossref score 33.86428; title overlap 1.00
  - 10.70675/39f88895z5d76z4a4bz88a4z91f915413ca7; Gans ?; Rheology of cohesive powders : experiments and modelisation (); Crossref score 25.081535; title overlap 0.50
  - 10.1021/acs.iecr.1c04786.s002; ? ?; Capability of the TFM Approach to Predict Fluidization of Cohesive Powders (); Crossref score 24.28466; title overlap 0.50

- **thummala2025_when_compute_2512_17054** -- card title: When to compute in space
  - 10.2514/6.2026-2663; Thummala 2026; When to Compute in Space (AIAA SCITECH 2026 Forum); Crossref score 27.070282; title overlap 1.00
  - 10.4135/9781506371641; Libby 2016; Misallocation of Grant Money: When the Figures Do Not Compute (); Crossref score 20.085588; title overlap 0.67
  - 10.1109/tetc.2025.3574508/mm1; Sharma ?; What, When, Where to Compute-in-Memory for Efficient Matrix Multiplication during Machine Learning Inference_supp1-3574508.pdf (); Crossref score 19.205254; title overlap 0.67

- **tompa2026_finetuning_mlip_foundation_strategies** -- card title: Fine-tuning MLIP foundation models: strategies for accuracy and transferability
  - 10.31274/td-20240617-297; Liu ?; Fine-tuning foundation models for activity of daily living analysis (); Crossref score 35.054092; title overlap 0.50
  - 10.36227/techrxiv.24191886.v1; Zhao 2023; Privacy-Preserving Fine-Tuning of Artificial Intelligence (AI) Foundation Models with Federated Learning, Differential Privacy, Offsite Tuning, and Parameter-E… (); Crossref score 34.930027; title overlap 0.50
  - 10.36227/techrxiv.24191886; Zhao 2023; Privacy-Preserving Fine-Tuning of Artificial Intelligence (AI) Foundation Models with Federated Learning, Differential Privacy, Offsite Tuning, and Parameter-E… (); Crossref score 34.872013; title overlap 0.50

- **turyshev2026a_space_ai_dc_physics** -- card title: Orbital Data Centers: Spacecraft Constraints and Economic Viability
  - 10.2514/3.62219; Sherrill 1982; Space Telescope Orbital Viewing Constraints (Journal of Spacecraft and Rockets); Crossref score 27.912977; title overlap 0.40
  - 10.2139/ssrn.7538101; Kavuru 2026; Orbital Data Centers: A Critique (); Crossref score 27.46501; title overlap 0.75
  - 10.2514/6.2015-2012; Dutta 2015; Optimal Low-Thrust Orbital Transfers for Rendezvous Between Active Spacecraft with Return Position Constraints (AIAA Guidance, Navigation, and Control Conference); Crossref score 25.79225; title overlap 0.43

- **turyshev2026b_orbital_ai_dc_eclipse_battery** -- card title: Operations, Maintenance, and Industrial Scaling of MW-Class Orbital Data Centers
  - 10.2139/ssrn.7538101; Kavuru 2026; Orbital Data Centers: A Critique (); Crossref score 27.46501; title overlap 0.75
  - 10.1109/icue49301.2020.9307075; Wiboonrat 2020; Energy Management in Data Centers from Design to Operations and Maintenance (2020 International Conference and Utility Exhibition on Energy, Environment and…); Crossref score 25.856361; title overlap 0.57
  - 10.46254/na11.20260055; Patil 2026; Rapid Manufacture of Backup Power Energy Infrastructure for AI Data Centers (Proceedings of the International Conference on Industrial Engineering and Opera…); Crossref score 25.42457; title overlap 0.25

- **uma2026_family_of_universal_models_for_atoms** -- card title: UMA: A Family of Universal Models for Atoms
  - 10.52202/085713-4310; Wood 2025; UMA: A Family of Universal Models for Atoms (Advances in Neural Information Processing Systems 38); Crossref score 24.204819; title overlap 1.00
  - 10.26434/chemrxiv.15009465/v1; Das 2026; Universal Model for Atoms (UMA) in Computational Asymmetric Catalysis: Comparing Enantioselectivity Predictions (); Crossref score 23.715136; title overlap 0.60
  - 10.4312/vh.26.1.272-275; Markič 2018; O universal e o particular. Uma vida a comparar (Verba Hispanica); Crossref score 19.852715; title overlap 0.40

- **vanberkel2026_interconnect_bottlenecks** -- card title: The Cost and Network Limits of Space-Based AI Compute
  - 10.31235/osf.io/8yp7z; Lehdonvirta 2024; Compute North vs. Compute South: The Uneven Possibilities of Compute-based AI Governance Around the Globe (); Crossref score 26.397812; title overlap 0.20
  - 10.2139/ssrn.7245538; Abdolmaleki 2026; Designing Agentic AI Workflow Portfolios under Selector Confusion and Compute Cost (); Crossref score 25.813597; title overlap 0.40
  - 10.32657/10356/202043; Zang ?; SRAM-based compute-in-memory for edge AI application (); Crossref score 25.701542; title overlap 0.20

- **xu2026_xlsdft_linear_scaling_100m_atoms** -- card title: Extreme-Scale Linear-Scaling Kohn-Sham DFT at 100 Million Atoms: Bridging Quantum Simulations and Experiments
  - 10.1021/acs.jcim.5c02741.s001; ? ?; Scaling kMeans for Multi-Million Frames: A Stratified NANI Approach for Large-Scale MD Simulations (); Crossref score 36.201607; title overlap 0.36
  - 10.1021/acs.jctc.6b00398.s001; ? ?; Combining Linear-Scaling DFT with Subsystem DFT in BornOppenheimer and Ehrenfest Molecular Dynamics Simulations: From Molecules to a Virus in Solution (); Crossref score 35.463924; title overlap 0.31
  - 10.1021/acs.jctc.6b00398.s002; ? ?; Combining Linear-Scaling DFT with Subsystem DFT in BornOppenheimer and Ehrenfest Molecular Dynamics Simulations: From Molecules to a Virus in Solution (); Crossref score 35.388515; title overlap 0.31

- **yost2026_nasa_smallsat_soa_power** -- card title: State-of-the-Art Small Spacecraft Technology
  - 10.2514/6.1984-1145; THEIS 1984; Spacecraft data management hardware state-of-the-art (Space Systems Technology Conference); Crossref score 27.803656; title overlap 0.60
  - 10.64631/bgej5109; Pedrotty 2026; State of the Art Small Spacecraft Technology (); Crossref score 27.277645; title overlap 1.00
  - 10.22541/essoar.15012772/v1; Nasika 2026; Design Logic and Equations for Infrared Payloads for NASA Small Spacecraft State-of-the-Art Open Source Web Application (); Crossref score 26.35839; title overlap 0.80
