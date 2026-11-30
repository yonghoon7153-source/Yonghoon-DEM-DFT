# batch 201 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-30 · 후보 표 N-162)

대상: `ogihara2012_porous_electrode_eis_symmetric_cell_ionic_resistance_tortuosity` · 후보 표 밖 `p3_wishlist #6` · 3 순위 DEM 카드(수송 실험 방법).
서지: Nobuhiro Ogihara, Shigehiro Kawauchi, Chikaaki Okuda, Yuichi Itou, Yoji Takeuchi, and Yoshio Ukyo — *Theoretical and Experimental Analysis of Porous Electrodes for Lithium-Ion Batteries by Electrochemical Impedance Spectroscopy Using a Symmetric Cell* — *Journal of The Electrochemical Society* **159** (7), A1034–A1039 (2012) · DOI `10.1149/2.057207jes`.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 일축 환산

이 배치에 없음

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음

## e — 큰 변형의 점접촉 한계와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D 결과의 3D 전이 근거

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음

## j — 가압·탈압 계산에 닿는 저자 명시 한계

이 배치에 없음

## k — DEM 한계의 직접 근거

이 배치에 없음

## l — 입자 소성변형이 어려운 이유와 우회

이 배치에 없음

## m — 받아들일 통찰

- [m] `ogihara2012_porous_electrode_eis_symmetric_cell_ionic_resistance_tortuosity` | **단계 7·결과 전 대조 항목:** 액상 기공 수송 대조는 차단 스펙트럼에서 공통 직렬 절편을 뺀 **가로 폭**을 쓴다. 두 동일 전극의 셀 전체 폭이면 \(ASR_{\rm ion,el}=3\Delta(Z'S)_{\rm cell}/2\); 단전극 폭이면 \(3\Delta\)다. | 카드 §3-2·§6-1 / p.3 Fig. 2·식 (2), p.5 Fig. 5 | [인쇄·카드 산술] | 이미 단전극 정규화했거나 \(R_{\rm ion}\)으로 피팅한 값에 계수를 중복 적용하지 않는다.
- [m] `ogihara2012_porous_electrode_eis_symmetric_cell_ionic_resistance_tortuosity` | **단계 0·7:** 전도상·분율·방향·단전극 두께·벌크 기준을 먼저 정한다. \(\sigma_{\rm eff}=h/ASR_{\rm ion,el}\), 우리 수송 \(\tau_e=\phi\sigma_0/\sigma_{\rm eff}\)이며 제곱근이 아니다. | 카드 §6-2·§8 / p.6 식 (7), p.7 기호표 | [카드 산술] | Ogihara의 실측 출력은 \(R_{\rm ion}\)이다. 실제 \(h,\phi,\sigma_0\) 조합이 없어 \(\tau_e\) 숫자는 없고, 액상 기공 분율을 고체 SE 분율과 혼동하면 안 된다.
- [m] `ogihara2012_porous_electrode_eis_symmetric_cell_ionic_resistance_tortuosity` | **흐름 밖: 계면저항 분리 실험.** 같은 양극·20 °C에서 SOC 0% 차단과 50% 반응을 짝짓는다. 약 20 Hz 이상은 중첩하고 저주파만 수직선/반원으로 갈린다. 온도 기울기도 \(E_{a,\rm sol}=14.9,\ E_{a,\rm ion}=16.3,\ E_{a,\rm ct}=57.6\ \mathrm{kJ\,mol^{-1}}\)로 갈린다. | 카드 §3-2–4·§4-2 / p.4–6 Fig. 5–8, Table I | [인쇄] | 이 재료에서 확인한 차단 조건이다. 고온의 저주파 45° 확산 꼬리를 고주파 기공 전송선에 합치지 않는다.
- [m] `ogihara2012_porous_electrode_eis_symmetric_cell_ionic_resistance_tortuosity` | **흐름 밖: TLM 검산.** 차단 \(R_{\rm ion}/3\)와 반응형 정확 DC 식을 별도 시험한다. Fig. 3(b)에서 식 (4)의 DC 값 126.7 Ω, 식 (5)의 앞 두 항 128.8 Ω. | 카드 §3-1·§11 / p.3 식 (4)–(6), p.4 Fig. 3 | [카드 산술] | 식 (5)를 임의 저항비의 항등식으로 검증하지 않는다. 이 값은 가상 원통 한 개의 계산이다.

## n — 원문 참고문헌에서 더 읽을 후보

- [n] R. D. Levie, *Electrochim. Acta*, **8**, 751 (1963). | m: 원통 기공 분포 전송선의 경계 조건·기하 정의. 카드 §3-1·§12, p.2 ref. 9. 서지 일부만. | 정본 확인 못 함 (API)
- [n] M. Itagaki, S. Suzuki, I. Shitanda, and K. Watanabe, *Electrochemistry*, **75**, 649 (2007). | m: 차단·반응 저주파 극한, 특히 \(R_{\rm ion}/3+R_{\rm ct}\)의 근사 조건 확인. 카드 §11–12, p.3 ref. 11. 서지 일부만. | 정본 확인 못 함 (API)
- [n] C. H. Chen, J. Liu, and K. Amin, *J. Power Sources*, **96**, 321 (2001). | m: 동일 전위 대칭 전극을 사용해 상대전극 응답을 분리하는 방법. 카드 §4-2·§12, p.2 ref. 12. 서지 일부만. | 정본 확인 못 함 (API)
- [n] J. H. Jang, S. Yoon, B. H. Ka, Y. H. Jung, and S. M. Oh, *J. Electrochem. Soc.*, **152**, A1418 (2005). | m: 저주파 누설과 기공 구조에 따른 비이상적 차단 가지를 구별할 근거. 카드 §3-2·§12, p.5 ref. 6. 서지 일부만. | 정본 확인 못 함 (API)

## 카드 문제

- **원문 내부 불일치 — 수식:** p.3 식 (5)의 \(R_{\rm ct}+R_{\rm ion}/3\)은 식 (4)의 정확 DC 값 \(\sqrt{R_{\rm ion}R_{\rm ct}}\coth\sqrt{R_{\rm ion}/R_{\rm ct}}\)의 전개 앞 두 항이다. Fig. 3(b)의 \(R_{\rm ion}=100,\ R_{\rm ct}=300/\pi\) [Ω]에서 각각 128.8, 126.7 Ω [카드 산술]. 식 (3)의 양의 허수부 표기도 식 (1)과 그림의 음의 \(Z''\) 축에서는 크기로 읽어야 한다.
- **원문 내부 불일치 — 정규화·단위:** p.7의 \(n\)은 면적당 기공 수이나 식 (7)은 총 기공 수처럼 쓴다. \(n\)[cm⁻²]이면 \(R_{\rm ion,L}L/n\)의 단위는 Ω cm²이지 Ω가 아니다. p.6의 “per unit area”는 길이당 \(R_{\rm ion,L}\)에 맞지 않고, Fig. 3의 \(C_{\rm dl}\) 단위 mF cm⁻²는 면적당 \(C_{\rm dl,A}\)에 해당한다.
- **원문 내부 불일치 — 그림:** p.5의 이론 “Fig. 4” 지칭은 실제 Fig. 3에 대응한다. Fig. 6은 본문 20–60 °C와 달리 범례에 10 °C도 있다. Fig. 8의 윗축 20 °C 점선은 아래 축 약 \(3.47\pm0.02\) [판독]이나 \(1000/293.15=3.411\) [카드 산술]. p.6의 \(R_e\)가 다른 저항보다 2–4자릿수 작다는 말은 60 °C 부근 \(R_{\rm ct}/R_e\approx14/1.9\approx7\)에는 해당하지 않는다.
- **타 카드:** `inoue2017`·`kang2026`의 실제 인용 줄이 없어 불일치는 판정하지 않았다. [F]의 서지 메모와 논문 첫 쪽 서지는 일치한다.
