# batch 202 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-30 · 후보 표 N-163)

대상: `koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate` · N-163은 queue 번호, S8 후보 표에 행 없음 · p3_wishlist #1.  
서지: Raimund Koerver, Isabel Aygün, Thomas Leichtweiß, Christian Dietrich, Wenbo Zhang, Jan O. Binder, Pascal Hartmann, Wolfgang G. Zeier, Jürgen Janek. *Capacity Fade in Solid-State Batteries: Interphase Formation and Chemomechanical Processes in Nickel-Rich Layered Oxide Cathodes and Lithium Thiophosphate Solid Electrolytes*. *Chem. Mater.* **29** (2017), 5574–5582. DOI `10.1021/acs.chemmater.7b00931`.

## a — 순수 SE의 압력별 기공

이 배치에 없음. Fig. S8은 전극 없는 β-Li₃PS₄의 **임피던스**이지 기공률이 아니다.

## b — 탈압 복원량과 측정법

이 배치에 없음. 성형 하중에서 작동 하중으로 낮춘 것과 해체한 사실은 있지만 복원량 측정은 없다.

## c — 항복·경도·크리프

이 배치에 없음.

## d — 복합 압밀 중 단단한 입자의 하중 몫·재밍

이 배치에 없음.

## e — 큰 변형에서 점접촉 법칙의 한계·대안

이 배치에 없음.

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음.

## g — 2D→3D 전이의 근거

이 배치에 없음. 해체 표면상은 3D 실접촉면적 환산을 검증하지 않는다.

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음.

## i — 복합 양극의 압력별 기공

이 배치에 없음. NCM:SE = 47:53은 두 고체상의 부피비이며, 압력에 따른 기공 부피비가 아니다.

## j — 가압·탈압 계산과 닿는 한계

- [j] `koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate` | “While mechanically induced contact loss is possible after disassembling”: 운전 중 저항은 하중을 유지하고, 계면 틈은 셀을 해체한 뒤 본다. 미통전 셀의 밀착과 SE에 남은 음각으로 해체 인공물 설명을 시험했다. | 카드 §3-6·4·11 / p.2, 5, 7, Fig. 6 | [인쇄] | 같은 입자의 하중하/제하 후 짝영상이 아니어서 작동 중 접촉 상실량을 정량할 수 없다.
- [j] `koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate` | 35 kN 성형 뒤 5 kN 운전; 첫 사이클 입계 저항 약 +50 Ω를 기계 이완과 연결한다. 무통전 대기 중에도 R은 늘고 새 XPS 산화 성분은 나타나지 않는다. | 카드 §3-3·3-4 / p.5–6, Fig. S3–S4 | [인쇄·저자 해석] | 시간에 따른 저항 변화이지 제하 변위·영구 변형·기공 회복 곡선이 아니다.

## k — DEM의 한계를 직접 지적한 근거

이 배치에 없음. Koerver et al. (2017, *Chem. Mater.*)은 DEM을 사용하지 않으며 점접촉·겹침의 유효 범위를 논하지 않는다.

## l — 입자 소성 계산의 어려움·우회

이 배치에 없음. Koerver et al. (2017, *Chem. Mater.*)의 “As SEs show quite limited plasticity and are unable to flow or infiltrate pores” (p.2)는 운전 중 고체가 빈틈을 메우지 못한다는 설명이다. 입자 소성의 **수치 계산 난점**이나 우회법을 제시한 문장이 아니다.

## m — 받아들일 통찰

- [m] `koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate` | **단계 7·흐름 밖: Rint ②** — 첫 충전 뒤 남는 양극 ΔR과 방전 끝의 가역 음극 ΔR을 별도 열로 기록한다. Li–In 셀의 양극 약 +140 Ω는 3.2–3.4 V vs Li–In에서 주로 생기며, LTO로 바꿔도 양극 상승은 남는다. | 카드 §3-2·3-3·3-5 / p.4–5, Fig. 3–4, Fig. S5–S8 | [인쇄·판독] | 바뀐 음극에서 같은 Ω를 요구하지 않는다. 140 Ω는 셀 규모 증가분이다.
- [m] `koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate` | **단계 0·결과 전 대조 항목** — 접촉면적 감소와 남은 접촉의 수송 저하를 별도 가설로 등록한다. 고결합에너지 산화 S·P와 입자 둘레 틈은 서로 다른 관측인데 한 양극 RQ에 함께 반영될 수 있다. | 카드 §3-4·3-6·6 / p.5–7, Fig. 4–6 | [인쇄·카드 판정] | 이 자료에서 화학/역학 기여율 또는 접촉면적을 역산할 수 없다.
- [m] `koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate` | **흐름 밖: 계면 실험 설계** — 같은 압력 이력의 무통전 대기군에서 EIS와 XPS를 함께 잰다. 175 h 대조에서 저항 증가와 산화종 출현이 일치하지 않아, 저항 증가만 본 분해 판정에는 반례가 된다. | 카드 §3-4·9 / p.6, SI p.S3–S4, Fig. S3–S4 | [인쇄·판독] | 무통전 복합분의 회로는 전지와 다르며 저항을 그대로 차감하지 않는다.
- [m] `koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate` | **단계 6–7·조건 R2** — 미통전 셀도 같은 방식으로 해체해 입자 둘레 틈과 맞은편 SE 음각을 비교한다. 사진마다 충·방전 상태와 하중 제거 여부를 붙여, 처음부터 접촉하지 않은 면과 한때 접촉했던 면을 가린다. | 카드 §3-6·4·9 / p.7, Fig. 6a–f | [인쇄·카드 판정] | 단일 표면의 음각은 3D 접촉률이나 제하 후 복원량이 아니다.

## n — 원문 확인을 권할 참고문헌

- [n] Sakuda, A.; Hayashi, A.; Tatsumisago, M. Sulfide Solid Electrolyte with Favorable Mechanical Property for All-Solid-State Lithium Battery. *Sci. Rep.* 2013, 3, 2261. | a·c·m: 황화물 냉간 성형의 기계적 근거와 실제 측정량 확인. 카드 §12, 본문 ref 13. | 정본 확인 못 함 (API)
- [n] Zhang, W.; Weber, D. A.; Weigand, H.; Arlt, T.; Manke, I.; Schröder, D.; Koerver, R.; Leichtweiß, T.; Hartmann, P.; Zeier, W. G.; Janek, J. Interfacial Processes and Influence of Composite Cathode Microstructure Controlling the Performance of All-Solid-State Lithium Batteries. *ACS Appl. Mater. Interfaces* 2017, 9, 17835–17845. | m: 복합 양극 조성·조립·계면저항 배정 선례. 카드 §3-3·4·12, ref 29. | 정본 확인 못 함 (API)
- [n] Zhang, W.; Schröder, D.; Arlt, T.; Manke, I.; Koerver, R.; Pinedo, R.; Weber, D. A.; Sann, J.; Zeier, W. G.; Janek, J. Electro(chemical) Expansion during Cycling: Monitoring the Pressure Changes in Operating Solid-State Lithium Batteries. *J. Mater. Chem. A* 2017, 5, 9929–9936. | j·m: 해체 후 형상과 구분되는 작동 중 압력 측정법. 카드 §3-6·12, ref 40. | 정본 확인 못 함 (API)
- [n] Kondrakov, A. O.; Schmidt, A.; Xu, J.; Geßwein, H.; Mönig, R.; Hartmann, P.; Sommer, H.; Brezesinski, T.; Janek, J. On the Anisotropic Lattice Strain and Mechanical Degradation of High- and Low-Nickel NCM Cathode Materials for Li-Ion Batteries. *J. Phys. Chem. C* 2017, 121, 3286–3294. | m: Ni-rich NCM의 이방 격자 변형과 파괴를 구분할 근거. 카드 §3-6·12, ref 41. | 정본 확인 못 함 (API)
- [n] Ishidzu, K.; Oka, Y.; Nakamura, T. Lattice Volume Change during Charge/Discharge Reaction and Cycle Performance of Li[NiₓCoᵧMn_z]O₂. *Solid State Ionics* 2016, 288, 176–179. | m: 탈리튬화에 따른 부피 변화의 원자료. 카드 §3-6·12, ref 48. | 정본 확인 못 함 (API)

## 카드 문제

- **원문 내부 불일치 — 수치·단위:** 본문 214 µA cm⁻² ↔ Fig. S1 캡션 2.14 A cm⁻²(10⁴배); 0.1 C × 200 mAh g⁻¹ × 0.0107 g cm⁻²는 0.214 mA cm⁻²를 지지한다. p.5의 140 Ω 옆 **180 Ω·cm⁻²**는 R/A 수치이며, 같은 기하 면적에서 통상 ASR은 R×A ≈110 Ω·cm²다. 조립 445/446 MPa, 운전 약 70/64 MPa도 양쪽 출처를 보존했다.
- **원문 내부 불일치 — 전압·그래프:** 단자 하한과 음극 가정을 더하면 2.00+0.60 = 2.60 V이나 결과 절은 2.7 V. Fig. S1b 고율 평균 표시는 명목 전압창 밖에도 있다. Fig. 1b 캡션의 색·기호는 그림 내부 범례와 다르다. Fig. S3a,b의 fresh 약 130 Ω 규모와 Fig. S3c 초기 적합합 약 1 kΩ 사이의 대응 설명은 없다.
- **원문 내부 불일치 — 시료·표기:** 무통전 평형 본문 ≥180 h ↔ Fig. S4 175 h; 산화 S 본문 163.7 ↔ Fig. 5c 163.5 eV. 50회 성능은 율속 시험 포함이나 XPS 설명에는 50회 0.1 C. p.8 SI 안내문 Li₄Ti₅O₁₀ ↔ 실제 LTO Li₄Ti₅O₁₂. SI p.S5 “Figure 5”는 Fig. S5이며, Fig. S7은 캡션의 R이 아니라 종축·범례의 C다.
- **서지·이웃 카드:** 본문 p.1에서 5574–5582, Isabel Aygün, Jan O. Binder 확인. SI는 Isabel Dursun, Jan Binder이며 제목 문구도 다르다. [F]의 후속 인용 키만으로 2차 인용 오류를 확인할 수 없어 남의 카드 수정 판정은 하지 않았다.
