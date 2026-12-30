"""Record hash references, never redistribute the figures or literature texts."""
from common import *
import sys,re
root=Path(sys.argv[1]).resolve()
assert root not in Path.cwd().parents and Path.cwd()!=root
slugs=[
    "agarwal2026_umlip_applicability_domain_ssb_interfaces",
    "ahn2026_cej_agno3_pvp_li3n_anodefree",
    "gao2024_cu_i_codoped_li2s_redox_kinetics",
    "hong2026_high_valence_cation_lattice_expansion_li2s_cathode",
    "miura2025_li2s_cus_disordered_antifluorite_cu_dual_site",
    "pan2023_li2s_pi3_cation_anion_dual_doping_li_vacancy_tof_neutron_conductivity",
    "panahianjand2017_li2s_superionic_phase_transition_defect_thermo_aimd",
    "qu2026_chi0_empirical_scaling_laws_graph_free_mlip",
    "sjolin2023_accelerated_workflow_antiperovskite_sse",
    "wang2026_dual_conductivity_li2sexs1x_cathode",
    "zhang2026_anode_free_asslsb_li2s_pi3_na_current_collector"
]
images={
  "0": [
    "fig_2"
  ],
  "1": [
    "fig_5"
  ],
  "2": [
    "fig_5"
  ],
  "3": [
    "fig_2",
    "fig_S7",
    "fig_S16"
  ],
  "4": [
    "tab_1",
    "txt_p3_oct_cu_relaxed_back_tet",
    "txt_p4_78pct_tet_most_negative_55pct"
  ],
  "5": [
    "tab_S1",
    "fig_1",
    "txt_p3_rietveld_vacancy_neutrality",
    "txt_p4_sigma_68e5_85e5_figS2"
  ],
  "6": [
    "txt_p2_eps_10_333_cell",
    "txt_p4_nli8c_486"
  ],
  "7": [
    "tab_3"
  ],
  "8": [
    "tab_1",
    "fig_6"
  ],
  "9": [
    "fig_4"
  ],
  "10": [
    "fig_2",
    "fig_3"
  ]
}
pins=jsonf('data/source_pins.json')
hashes={}
for i,labels in images.items():
    slug=slugs[int(i)]
    note='litdb/papers/'+slug+'.md'
    assert sha(root/note)==pins[note]
    for label in labels:
        fn='litdb/figures/'+slug+'/'+label+'.png'
        hashes[fn]=sha(root/fn)
table=(root/'litdb/papers'/(slugs[8]+'.md')).read_text('utf-8').splitlines()[68:82]
ratios=[]
for i,row in enumerate(table,1):
    cols=[s.strip().replace('*','') for s in row.split('|')]
    assert int(cols[1])==i
    ratios.append(int(cols[6])/.470/int(cols[7]))
assert len(ratios)==14
save('data/literature.json',dict(crop_pins=hashes,
    sjolin_raw_ratio_from_rounded_table2=ratios,
    derivation='S-NEB (scaled) from Table 2 divided by wS and by CI-NEB per remaining material. Only the 14 printed rows. The 28 fitted cases are a different denominator.'))
print(len(hashes),'figure references,',len(ratios),'ratios derived')
