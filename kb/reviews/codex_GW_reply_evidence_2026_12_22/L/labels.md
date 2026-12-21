# GW · Q2 실험 라벨 검토

**변경 P1.** §1b의 계산은 S₅Cl을 고정하고 Li 수로만 보상한 M 단독 치환이다. §2-3의 문헌 라벨은 합성 후 주어진 조성에서의 **이차상 검출 여부**에 가깝다. 현행 G0의 원문 확인을 대신할 수 없는 독립 검토다. 아래의 문헌 결과는 읽어 확인했고 실험을 재현하지 않았다. 계산한 것은 표에 나온 수치의 단위 환산과 경계 비교뿐이다. 행 번호는 `cd0a03148`의 `db/properties/space_htcs_estimand_2026_12_22.json`을 따른다.

## 판정을 바꾸는 사례

1. **Mg < Zn을 필수로 둘 근거가 약하다** (127–130, 139–142, 222행). [Muy 등, 2025, Fig. 6 전후 본문](https://doi.org/10.1021/acs.chemmater.4c01049)에서 Mg 0.125 단상은 S₄.₆₂₅Cl₁.₃₇₅이고, S₅Cl 시료는 Mg 0.10이다. MgS 흔적이 보고된 0.25 시료는 S₄.₇₅Cl₁.₂₅다. 이 셋은 Cl을 고정한 농도 계열이 아니다. [Jang 등, 2023](https://doi.org/10.1016/j.jallcom.2023.170273)의 ZnO 계열은 [장금지 학위논문 4장 Fig. 4.1과 직전 설명](https://oak.ulsan.ac.kr/bitstream/2021.oak/21978/2/200000668114.pdf)에서 x ≤ 0.05는 불순물 미검출, x ≥ 0.075는 LiCl 검출이다. LiCl에는 Zn이 없고 O도 함께 변했다. 따라서 Mg·Zn을 이 자료로 필수 비교하거나 등급 양 끝에 쓰지 않는다.
2. **같은 시료에 격자 치환과 불순물이 공존한다** (118, 199–202행). [Adeli 학위논문 §5.1.3, Fig. 5.4, Table 5.1](https://dspacemainprd01.lib.uwaterloo.ca/server/api/core/bitstreams/ea70d0c9-4547-4534-b30a-6ca7f36afcec/content#page=109)에서 목표 Li₅.₇Ca₀.₁₅PS₅Cl에는 Li₃PO₄가 1.5 wt% 미만 있고 Ca의 48h 점유율은 0.0125(30)이다. 화학식 단위당 환산은 (48/4) × 0.0125(30) = 0.150(36)이다. 단순히 표준불확도 두 배를 빼도 0.078이다. Ca 원자 변위 인자를 고정한 모형 의존성도 저자가 지적한다. 따라서 유력한 치환 증거이나 엄격한 단상 시료나 0.10 초과 확정으로 올리지 않는다.
3. **두 자리의 최솟값과 한 자리 실패는 다른 명제다** (37, 93, 145–172행). P 치환 실험에서 이차상이 나와도 Li 치환 경로가 열린 M은 낮은 값을 낼 수 있다. [Wang 등, 2025, Fig. 1a–d](https://doi.org/10.1002/anie.202501411)는 Y와 O를 함께 바꾼 계에서 0.05 다음 측정점 0.08부터 이차상을 보고했다. [Li 등, 2026, Fig. 1A](https://doi.org/10.34133/energymatadv.0227)는 Ga와 F를 함께 바꿨고 0.06까지 불순물 미검출, 그 다음 0.08에서 Li₂S·LiCl이 나타난다. 0.06은 마지막 미검출점이다. Li 자리 Ga는 [Adeli §5.1.3, Fig. 5.9, Table 5.5](https://uwspace.uwaterloo.ca/items/68e7ae17-0d21-4a03-8ccb-1b34363459f8)에서 0.10 시료가 보고됐다. 문헌에 맞는 자리만 별도로 대조하고 최솟값의 음성에는 두 경로 모두에 대한 근거를 요구한다.
4. **In3는 현행 문턱도 충족하지 않는다** (165, 467행). [Li 등, 2024, 초록](https://doi.org/10.1002/aenm.202402929)은 In과 F 동시 치환을 확인한다. 저장소의 `litdb/papers/li2024_inf3_argyrodite_ultrathin_film.md:65,90,464`에서 농도열은 0.08 다음이 0.10이며 보충자료에 0.15가 추가된다. ‘x > 0.08’에 해당하는 실제 관찰점 중 0.10 미만은 하나도 없다. 경계 사이의 실제 포화량은 미정이다. La·Nd·Ta·Sb는 카드에 적힌 근거만 검토했다. La·Nd의 O 및 과량 Cl, Ta의 Cl/Br 및 미지상, Sb의 Sn·I 동반 때문에 모두 부차 자료로 둔다. 특히 Sb는 혼합비 x에 0.4를 곱하면 0.07과 0.10에서 명목 Sb가 각각 0.028, 0.040이다. 이를 격자 안에서 실측한 양으로 쓰지 않는다.
5. **Ag와 Si의 증거가 다르다** (121–136행). [Choi 등, 2025, Fig. 1c 및 보충그림 2·5·6](https://www.nature.com/articles/s41467-025-61074-9)는 같은 S₅Cl에서 Ag 0.2·0.4·0.6의 XRD상 불순물 미검출, 격자 팽창과 균일한 분포를 보고했다. Ag는 단상 관찰의 유력한 양성으로 유지하되 XPS의 Ag–S 신호만으로 자리 점유량을 정량할 수 없다. Ag 하나에 걸린 세 비교는 독립적인 세 번의 검증으로 세지 않는다. [Jung 등, Fig. 1b](https://doi.org/10.1002/adfm.78249)의 Si 0.2 단상은 O 0.4를 동반하므로 별도 계열이다. Ge는 기존 계산과의 불일치를 배제 이유로 삼지 않고 다른 호스트와 같은 규칙을 적용한다. Cu·W는 현행 기록 전용을 유지한다.

## 카드의 추가 문헌 6건을 검토할 순서 (228–268행)

순서는 **고정 조성에 맞는 증거를 얻을 가능성**을 우선했다. Zhang·Adeli 확인을 요구한 현행 규칙은 그대로 유효하다.

| 순위 | 읽은 자료와 위치 | 쓸 수 있는 결과 |
|---|---|---|
| 1 | [Choi 등, Cl- and Al-Doped Argyrodite Solid Electrolyte Li₆PS₅Cl for All-Solid-State Lithium Batteries with Improved Ionic Conductivity](https://www.mdpi.com/2079-4991/12/24/4355) §§2, 3.2–3.3, Fig. 2a·3a | Cl 과량 계열 외에 Li₆₋₃ᵧAlᵧPS₅Cl 단독 계열이 있다. 550 °C 10시간 처리 후 y = 0.15 시료가 있고 미지상은 0.20에서 보고됐다. 0.15의 단상 판독과 자리 근거를 우선 확인한다. |
| 2 | [Adeli 등, Influence of Aliovalent Cation Substitution and Mechanical Compression on Li-Ion Conductivity and Diffusivity in Argyrodite Solid Electrolytes](https://doi.org/10.1021/acs.chemmater.0c03090) 초록·보충자료 합성법, [동일 저자 학위논문](https://uwspace.uwaterloo.ca/items/68e7ae17-0d21-4a03-8ccb-1b34363459f8) 5장 | 대표 조성 Ca 0.10 외에 위의 Ca 0.15와 Al·Ga 계열이 있다. 논문과 학위논문을 독립 반복으로 세지 않는다. |
| 3 | [Zhang 등, Enhancing ionic conductivity of solid electrolyte by lithium substitution in halogenated Li-Argyrodite](https://doi.org/10.1016/j.jpowsour.2019.227601) Highlights·초록 | Br에서 Al 0.2 명목 조성과 Li 자리 부분 치환을 지지한다. 원문 전체의 이차상 판독은 미확인이다. 현 G0 미충족이며 다섯 필수 짝을 확정할 수 없다. |
| 4 | [Toan 등, AC conductivity study of mechanochemically synthesized solid electrolytes of Li₆₋ₐMₐ/ₙⁿPS₅Cl](https://pubs.rsc.org/en/content/articlepdf/2024/ra/d4ra02621g) Fig. 1, Table 1 | 같은 합성법의 저농도 XRD 비교다. 0.06/n은 Mg·Zn·Ba 0.03, Al·Y 0.02이며 Ca 최대치는 0.10이다. 0.10을 가르는 짝은 없다. |
| 5 | [Cho 등, Sn-doped mixed-halide Li₆PS₅Cl₀.₅Br₀.₅ argyrodite with enhanced chemical stability for all-solid-state batteries](https://doi.org/10.1039/D5QM00394F) §3.1, Fig. 1c–d 및 Fig. S2 관련 본문 | 0.075에서 Li₄SnS₄와 Sn 편석을 보고했다. 혼합 할로겐에 한정한 이차상 근거다. |
| 6 | [Kang 등, Sn-Substituted Argyrodite Li₆PS₅Cl Solid Electrolyte for Improving Interfacial and Atmospheric Stability](https://www.mdpi.com/1996-1944/16/7/2751) §2.1, Fig. 2a | S₅Cl 액상 합성의 최대 x는 0.10이다. 증가한 이차상은 Li₂S·LiCl·Li₃PO₄이다. Sn 양성도 Sn 배제도 확정할 수 없다. |

## 최소 개정

첫 속도 시험 전, 각 증거에 호스트·자리·보상·공동 치환·합성법·명목 M/f.u.·실측 점유와 불확도·무첨가 대조·마지막 미검출점·첫 검출점·이차상 중 M 유무·검출한계·원문 위치를 고정한다. 0.10과 같거나 경계를 걸치거나 근거가 충돌하면 미정으로 둔다. 동일 조건에서 격자 내 M의 하한이 0.10을 넘는 경우와, 반복한 농도 계열에서 M 함유 이차상 및 격자 내 포화량 상한이 0.10 미만임을 지지하는 경우를 주요 대조로 삼는다. XRD 단상만 확인한 경우와 다른 조성은 해당 실험의 관찰값으로 별도 보고한다.

현재 확인 범위로는 주요 대조의 양쪽이 갖춰졌다고 볼 수 없다. 유효한 짝이나 한쪽 기준이 없어지면 G4·등급을 산출하지 않는다. 검증 불가와 계산법의 실패를 구별한다. 문헌 대조 자체에 목적을 한정하려면 그 목표와 라벨, 필수 짝, 확률, 계산 대상 및 등급 경계를 함께 개정·재비준한다. 결과를 본 뒤 자료층을 오가거나 기존 임계값을 재사용하지 않는다.
