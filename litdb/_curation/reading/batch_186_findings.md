# batch 186 — 정독 질문 a–n 의 근거 (한 편 · 2026-11-29 · 후보 표 N-114-2)

대상: `egermann1980_suggestions_nomenclature_powder_mixtures` · 후보 밖 둘째 카드. 묶음 행 N-114의 논평은 대조만 했다.  
서지: H. Egermann, “Suggestions on the Nomenclature of Powder Mixtures”, Short Communication, *Powder Technology* **26** (1980) 235–237. DOI [미확인] (원문 미인쇄).

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복 · 경도 · 크리프 값과 정의

이 배치에 없음

## d — 단단한 입자의 하중 몫 · 재밍

이 배치에 없음

## e — 큰 변형에서의 점접촉 한계와 대안

이 배치에 없음

## f — MPM 접촉 · 다물체 · 강체 결합 · 해상도

이 배치에 없음

## g — 2D에서 3D로의 전이

이 배치에 없음

## h — DEM에서 FE · MPM으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음

## j — 저자가 밝힌 한계 가운데 가압 · 탈압에 닿는 것

이 배치에 없음

## k — DEM의 한계를 직접 말한 근거

이 배치에 없음

## l — 입자 소성변형이 어려운 이유 · 우회 · 비용

이 배치에 없음

## m — 받아들일 통찰

- [m] `egermann1980_suggestions_nomenclature_powder_mixtures` | 흐름 밖: 믹서 판독 — 조성 산포와 구조를 별도 출력한다. \(\sigma=\sigma_R\)에서 질서가 남으면 *pseudorandom*, 개별 입자가 완전히 무질서하면 *random*이므로 같은 \(M=1\)에서도 담체별 부착 · 잔류 응집체 분포를 본다. | 카드 §3·§6·§9 / p.235 Table 1, p.236 정의 | [인쇄] 분류 · [카드 산술] \(M\) 대응 · [카드 제안] 구조 출력 | 산포만으로 어느 행인지 판정 불가.
- [m] `egermann1980_suggestions_nomenclature_powder_mixtures` | 단계 0의 결과 전 판정 방식 → 믹서에 적용: 표본 크기와 무작위화 단위(개별 입자/응집체)를 먼저 명시하고 \(\sigma_R\)를 같은 척도로 비교한다. | 카드 §3·§6·§9 / p.235 Table 1 각주, p.236 오른쪽 | [인쇄] 표본 조건 · [카드 제안] 사전 등록 | 기공 연산자는 주지 않으며 정확히 한 ordered unit의 포함 여부는 원문 안에서도 다르다.
- [m] `egermann1980_suggestions_nomenclature_powder_mixtures` | 흐름 밖: 믹서 결과 보고 — \(M>1\)을 잘라 내지 말고 ‘무작위 기준보다 작은 표본 조성 분산’으로 적는다. \(M\approx1\)에서는 \(\sigma,\sigma_R\)와 불확도를 함께 보고한다. | 카드 §6 / p.235 Table 1의 *ordered*와 두 동등 산포 행 | [카드 산술] \(M-1=(\sigma_R^2-\sigma^2)/(\sigma_0^2-\sigma_R^2)\) | 분산형 지표 · 양의 분모 · 동일한 채취 기준에서만 성립. 기전 또는 완전 혼합의 증거가 아니다.

## n — 원문 참고문헌에서 더 읽을 후보

- [n] C. C. Yeung and J. A. Hersey, *J. Pharm. Sci.*, 68 (1979) 721 - 724. (서지 일부만) | m: “randomized ordered mixture”의 실제 구조와 무작위보다 나빴다는 산포 근거 대조. 카드 §4·§12 / p.236 (c), ref [9]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] P. Cook and J. A. Hersey, *Powder Technol.*, 9 (1974) 257 - 261. (서지 일부만) | m: 응집성 분말에서 무작위와 같은 품질을 얻었다는 실험의 채취 크기 · 측정 조건 확인. 카드 §4·§12 / p.236, refs [16–20] 중 [16]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]
- [n] H. Egermann, *Pharm. Ind.*, 41 (1979) 285 - 289. (서지 일부만) | m: 혼합 중 응집체에서 개별 입자가 마모되어 나온다는 주장의 실험 근거 확인. 카드 §10·§12 / p.236 오른쪽 마지막 문단, p.237 ref [26]. | 정본 카드 없음 (papers/ 목록 · 제1 저자 grep) [메인 세션 대조 2026-11-30]

## 카드 문제

- **원문 내부 불일치:** *ideally ordered*의 \(\sigma=0\) 조건이 p.235 Table 1 각주에서는 “at least one ordered unit”, p.236 오른쪽 본문에서는 “greater than one ordered unit”이다. [카드 산술] 표본 크기를 한 단위로 나눈 값이 \(u\)일 때 \(\{u:u\ge1\}\setminus\{u:u>1\}=\{1\}\).
- **인용 귀속:** 후보 꼬리 `egermann1983_ordered_vs_interactive_mixture_nomenclature` L65 · L73 · L148 · L187의 P1 빈도 문장은 Egermann 1980 p.235–237의 직문이 아니다. p.236은 완전 응집 가정에서의 품질을 말하고, 논평 p.117(a)는 완전한 ordered mixture에 필요한 해체 조건을 말한다. 두 명칭을 병기하라는 명시적 제안도 논평 p.117에 있다. 1983 카드 자체의 오기나 역사적 우선권은 확정하지 않았다.
- **카드 식별:** N-113의 같은 저자 · 같은 해 논문은 권 · 쪽이 다르다. N-114의 1981 논평은 SI가 아니다. 이 카드 쪽에만 관련 링크를 두었다.
- **n 후보 정리 [메인 세션 대조 2026-11-30]:** Hersey 1975 (*Powder Technol.* 11, 41) = 정본에 카드 있음 (`hersey1975_ordered_mixing_concept`) · Lacey 1954 (*J. Appl. Chem.* 4, 257) = 정본에 카드 있음 (`lacey1954_particle_mixing_theory_index`) → 🔗 연결 · n 에서 뺌.
- **원문 목록의 서지 차이 [메인 세션 대조 2026-11-30]:** 참고 [1] 의 끝 쪽 ‘41 - 49’ 는 정본 Hersey 카드의 원문 (4 쪽 · p.41–44) 과 다르다. Thiel–Lai–Hersey 논평 [3] 은 41–44. 카드 §12 에 반영 (인쇄값은 그대로 두고 차이만 적음).
- **메인 세션 대조 [메인 세션 대조 2026-11-30]:** p.235–237 쪽 그림으로 약 35 값 — Table 1 과 각주 · 접수 날짜 (1979-12-13 · 수정 1980-03-18) · 소속 · 인용문 · 참고문헌 [1] · [3] · [9] · [16] · [22] · [26] — 틀린 값 0. Egermann 1983 카드 참고 [1] · [2] 가 이 논문 · Thiel 논평임을 확인.
- **🔗 [메인 세션 연결 2026-11-30]:** `thiel1981_comment_ordered_random_mixture_nomenclature` (이 논문에 대한 논평 · 짝 카드) · `hersey1975_ordered_mixing_concept` ([1]) · `lacey1954_particle_mixing_theory_index` ([3]) · N-113 줄에 ‘N-113 이 이 논문을 [25] 로 인용’ 보탬 · 역링크 = `egermann1983_ordered_vs_interactive_mixture_nomenclature` · `egermann1980_ordered_vs_random_adhesion_pseudorandom_mixture_homogeneity`.
