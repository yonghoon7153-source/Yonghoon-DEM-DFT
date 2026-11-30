# batch 165 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-96)

대상: `lee2023_dry_processed_sse_film_ptfe_fibrillation_bilayer` · 건식 SE 막 (분리막 PTFE 축) · 본문 9쪽, SI 10쪽.
서지: Dong Ju Lee, Jihyun Jang, Jung-Pil Lee, Junlin Wu, Yu-Ting Chen, John Holoubek, Kunpeng Yu, So-Yeon Ham, Yuju Jeon, Tae-Hee Kim, Jeong Beom Lee, Min-Sang Song, Ying Shirley Meng, Zheng Chen. *Physio-Electrochemically Durable Dry-Processed Solid-State Electrolyte Films for All-Solid-State Batteries*. *Advanced Functional Materials* **33** (2023), 2301341. DOI `10.1002/adfm.202301341` [인쇄 p.1].

## a — 순수 SE 압력별 기공·진밀도·측정 상태

이 배치에 없음.

## b — 탈압 회복과 측정법

이 배치에 없음.

## c — 항복·경도·크리프와 환산

이 배치에 없음.

## d — 단단한 입자의 하중 몫·재밍

이 배치에 없음.

## e — 큰 변형에서 점접촉 법칙의 한계와 대안

이 배치에 없음.

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음.

## g — 2D 결과의 3D 전이

이 배치에 없음.

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음.

## i — 복합 양극 압력별 기공

이 배치에 없음.

## j — 저자가 명시한 한계 중 가압·탈압 계산에 닿는 것

이 배치에 없음. Li 이중층 셀의 장기 단락은 전지 한계이지 제하·회복 계산의 한계가 아니다.

## k — DEM 한계를 직접 말한 근거

이 배치에 없음. Dong Ju Lee et al. (2023, *Adv. Funct. Mater.*)은 DEM을 쓰지 않았고 점접촉의 유효범위를 논하지 않았다.

## l — 입자 소성변형을 계산하기 어려운 이유·우회·비용

이 배치에 없음. Dong Ju Lee et al. (2023, *Adv. Funct. Mater.*)의 압연·인장은 실험이며 입자별 변형 해법이나 유효 영률 보정이 아니다.

## m — 받아들일 통찰

- [m] `lee2023_dry_processed_sse_film_ptfe_fibrillation_bilayer` | 흐름 밖: 분리막 가공. 같은 함량에서 loops를 바꾼 비교와, 비슷한 강도에서 전도도를 비교하는 시험을 따로 둔다. 0.5 wt%·30 loops는 288 kPa/1.71 mS cm⁻¹, 2 wt%·5 loops는 314 kPa/1.28 mS cm⁻¹. | 카드 §3-1·§9 / p.2, Fig. 2a,c | [인쇄] | 복합막 강도이며 입자 항복값이 아니다.
- [m] `lee2023_dry_processed_sse_film_ptfe_fibrillation_bilayer` | 단계 0·7: 원막 상면, LPSCl 제거 후 PTFE 영상, 인장 방향을 별도로 기록한다. 단축막 15 loops의 평행/수직 인장 약 260/100 kPa로 방향 하나만 보면 약한 방향을 놓친다. | 카드 §3-1·§3-5 / Fig. 2g,h p.4, Fig. S4 SI p.5, Fig. S6 SI p.6 | [판독 Fig. 2g, 100 kPa 눈금, ±8 kPa] | 표면상·분리망이지 3D 관통률이 아니다.
- [m] `lee2023_dry_processed_sse_film_ptfe_fibrillation_bilayer` | 단계 7: 이온 접촉망 대조와 환원 후 전자 누설 대조를 나눈다. 양면 흑점의 XPS와 σₑ 1.42×10⁻¹⁰ → 3.19×10⁻⁵ S cm⁻¹를 짝지은 검증 방식을 가져온다. | 카드 §3-3·§6 / p.4–6, 8, Fig. 4a–g | [인쇄] | 5 wt% PTFE, Li 한 면 접촉 3일의 증폭 시험. 저함량 작동막의 접촉전도도가 아니다.
- [m] `lee2023_dry_processed_sse_film_ptfe_fibrillation_bilayer` | 흐름 밖: 자기방전 검증. 양극 쪽 막을 고정하고 음극면만 5/30 loops로 바꿔 휴지 시험을 한다. Si 셀 200회 용량 유지율은 모두 ≈70%이나 2일 휴지 뒤 정규화 용량 0.93/0.81, 20 h 전압 4.04/3.92 V로 갈린다. | 카드 §3-4·§9 / p.5–7, Fig. 5a,f–h | [인쇄] | Si 작동압 75 MPa. Li 금속 셀의 장기 수명으로 전이하지 않는다.

## n — 원문을 더 볼 논문 에이전트 후보

- [n] W. Ji, X. Zhang, D. Zheng, H. Huang, T. H. Lambert, D. Qu, *Adv. Funct. Mater.* 2022, **32**, 2202919. | m · 건식막 물성과 LiIn 음극으로 검증한 전지 성능의 범위를 나눌 선행. 카드 §12, 본문 p.2, ref [39]. 서지 일부만(목록에 제목·DOI 없음). | 정본 카드 없음 (papers/ 목록 · DOI · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] G. Li, R. Xue, L. Chen, *Solid State Ionics* 1996, **90**, 221. | m · 저전위 PTFE 환원 배정의 원 근거와 계를 확인할 후보. 카드 §3-5·§12, 본문 p.2, 4, ref [43]. 서지 일부만. | 정본 카드 없음 · batch_166 [n] 의 Guobao 1996 (wei2024 ref [29]) 과 같은 논문 [메인 세션 대조 2026-11-30]

## 카드 문제

- **원문 내부 불일치:** p.2의 “pristine spherical shape” 옆 Fig. S2 참조는 도판과 맞지 않는다. 형상은 Fig. S1 SEM, Fig. S2는 XRD다.
- **원문 내부 단위 표기:** p.8의 “1C = 200 mA h g⁻¹” 및 Si의 3500 mA h g⁻¹은 비용량 단위다. 1시간 기준 전류로 쓰면 각각 200/1 = 200, 3500/1 = 3500 mA g⁻¹ [카드 산술]. 비용량 기준 N/P = (0.85×3500)/(12.5×200) ≈ 1.19로 인쇄 1.2와 일치한다.
- **큐·이웃:** queue의 빈 Author를 첫 쪽으로 보완했다. 후보 서지와 원문의 제목·권·논문번호 차이는 없다. 가리킨 두 카드의 해당 줄 전문이 없어 2차 수치 인용 문제는 판정하지 않았다. 정본 확인 못 함 (API).
- **n 후보 정리 [메인 세션 대조 2026-11-30]:** Z. Zhang 2021 *Nano Lett.* 21, 5233 (ref [42]) = 정본에 카드 있음 (`zhang2021_dry_ptfe_calendered_30um_sulfide_se_membrane`) → 🔗 연결 · n 에서 뺌.
