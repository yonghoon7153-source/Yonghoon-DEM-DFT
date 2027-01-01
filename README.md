# lit-reader — 연구실 문헌 DB (텍스트판)

이 브랜치는 코드가 아니라 **자료**다. 이 저장소 `claude/friendly-meitner-lldvar` 의 `litdb/papers/` digest 를 연구실 PC 의 문헌 도구가 읽어 만든
**읽기 카드 · 뽑은 수치 · 장 서문**을 매일 밤 텍스트로 올린다. 사람이 보는 화면(논문 그림 포함)은 연구실 PC 에만 있다.
**이 브랜치에 커밋하지 않는다** — 다음 밤에 통째로 다시 덮인다. 다른 브랜치에 합치지도 않는다.

마지막 갱신 2027-01-02 04:17 · 논문 1,187편 · 읽기 카드 1,179편 · 수치 268,056건 · 장 38개

## 다른 브랜치의 세션에서 쓰는 법

```bash
git fetch origin lit-reader
git show origin/lit-reader:papers.csv | head -n 5          # 논문 목록 — 어느 장인지, 카드가 내린 한 줄 결론
git show origin/lit-reader:chapters/se-argy.md             # 장 서문 — 그 장에서 밝혀진 것 · 엇갈리는 곳 · 열린 문제 · 먼저 읽을 논문
git show origin/lit-reader:cards/<slug>.md                 # 논문 한 편의 읽기 카드
git show origin/lit-reader:values/<slug>.csv               # 그 논문에서 뽑은 수치 (digest 줄 번호 · 인용문)
git grep -n -i "Li6PS5Cl" origin/lit-reader -- cards chapters   # 낱말로 찾기
git worktree add ../lit-reader origin/lit-reader                  # 많이 읽을 때: 폴더로 펼쳐 놓고 grep (다 쓰면 git worktree remove)
```

찾는 순서: 주제에 맞는 장의 `chapters/<id>.md` 로 흐름을 잡고 → 거기 근거로 달린 slug 의 `cards/<slug>.md` →
숫자가 필요하면 `values/<slug>.csv` → 마지막으로 digest 원문(`claude/friendly-meitner-lldvar` 의 `litdb/papers/<slug>.md`)의 그 줄.

## 들어 있는 것

| 파일 | 내용 |
|---|---|
| `papers.csv` | 논문마다 한 줄: slug · 제목 · 저자 · 연도 · 축(dft/dem/zn/sib/bms) · 장 · 카드의 한 줄 결론 · 카드 유무 · 수치 수 · DOI · digest 경로 · 우주배터리 표지 (`space` yes/no · `space_tags` = digest 의 `space:` 주석 그대로) · `same_paper` = 같은 논문을 다른 축에서 읽은 글의 slug (논문을 세거나 값을 모을 때는 한 편으로 친다). bms 축은 `claude/14-gate-code-review-9qkx05` 브랜치의 `wiki/raw/papers/` 가 그 경로이고, 아직 카드와 수치가 없다 |
| `chapters/<장 id>.md` | 장 서문(문장마다 근거 논문의 slug) · 이 장의 값 · 아직 열린 문제 · 먼저 읽을 논문 · 이 장의 논문 목록. 우주배터리 장 (`space-mission` · `space-thermal` · `space-heritage`) 은 덧붙인 장이라, 목록에 논문마다 제 축의 장(주 장)과 우주 표지가 같이 적힌다 |
| `cards/<slug>.md` | 읽기 카드: 결론 · 요점 · 본문 · 용어 · 우리 연구에 주는 뜻 · 핵심 수치 · 조심할 것. `(L61–63)` 은 digest 의 줄 번호 |
| `values/<slug>.csv` | 그 논문의 핵심 수치 절과 결과 표에서 뽑은 값: 물성 · 계 · 값 · 단위 · 조건 · 근거(basis) · 검증(status) · 줄 · 인용문 |
| `ml_values.csv` | 같은 값을 물성마다 한 단위로 맞춘 표 (σ 는 mS/cm, Ea 는 eV …) — 기계 학습 · 비교의 출발점 |
| `missing.csv` | 우리 논문들이 여러 번 인용하는데 라이브러리에 없는 논문 (DOI · 몇 편이 인용) |

CSV 는 UTF-8(BOM) · CRLF 다 (엑셀에서 그대로 열린다).

## 얼마나 믿을 수 있나

- 카드와 장 서문은 AI 가 쓰고 **기계 검사를 통과한 것만** 실렸다. 카드의 문장에는 digest 의 근거 줄이 붙고, 숫자는 그 줄에
  같은 표기로 있어야 실렸다. 장 서문의 문장은 근거 카드(slug)를 달고, 숫자는 그 카드에 있어야 실렸다.
- 요약과 해석은 틀릴 수 있다. **결정에 쓰는 숫자는 digest 원문의 그 줄에서 확인한다.**
- 수치의 `status` 가 verified 면 인용문이 그 줄에 그대로 있다. `basis` 는 stated(본문에 적힘) · figure_read(그림에서 읽음) ·
  derived_by_digest(digest 가 계산) · cited_from_other(다른 논문 인용). `answer_cut` 이 yes 면 답이 길이 제한에 잘려 일부만 있다.
- 장 서문에 '낡음' 이 있으면 그 뒤 그 장의 카드가 바뀐 것이다 — 다음 밤에 다시 쓴다.

## 장

`space-` 로 시작하는 장은 우주배터리 표지가 달린 논문을 덧붙여 모은 것이다 — 그 논문은 제 축의 장(`papers.csv` 의 `chapter_id`)에도 그대로 있다.

| 장 id | 이름 | 장 서문 제목 |
|---|---|---|
| `bms-assb-anode` | 고체전지 압력 · 음극 · 셀 | Li-In 영점과 운전 압력 요구치는 원전이 흐리다 |
| `bms-assb-cathode` | 고체전지 복합양극 | 복합양극의 접촉 면적은 아직 확산계수나 반응 속도와 따로 재지 못했다 |
| `bms-cam-degrade` | 양극 소재 화학-기계 열화 | Ni가 많을수록 격자는 크게 줄지만 열화 연결은 상관 수준이다 |
| `bms-degmode` | 열화 모드 진단 | 곡선을 잘 맞춰도 열화 모드 분해는 유일하지 않다 |
| `bms-eis` | 임피던스 · DRT · 기준전극 | 3전극은 상대극 몫을 가르나 기준 전위는 빌린 값이다 |
| `bms-health` | 건강 예측과 머신러닝 | 건강 예측 ML은 용량을 맞히지만 열화 모드는 가르지 못한다 |
| `bms-state` | 셀 모델 · 상태 추정 · 안전 | 맞는 곡선이 맞는 매개변수를 보장하지 않는다 |
| `dem-anodefree` | 무음극 · 리튬 금속 음극 | 무음극 셀의 수명은 접촉과 방전 끝 Li 고갈이 정한다 |
| `dem-contact` | 접촉역학과 소성 | 접촉 하나의 소성 법칙은 이웃 접촉이 간섭하는 고밀도에서 어긋난다 |
| `dem-degrade` | 화학-기계 열화와 계면 | 접촉 손실이 용량을 깎지만 박리와 분해의 몫은 아직 나뉘지 않았다 |
| `dem-etc` | 그 밖의 문헌 | 한 지표가 맞아도 분포와 다른 성능은 따로 봐야 한다 |
| `dem-micro` | 복합양극 미세구조 | 복합양극의 전도는 공극률만이 아니라 경로의 연결과 접촉이 정한다 |
| `dem-mpm` | MPM과 연속체 모형 | 물질점법은 붙기만 하던 접촉을 분리까지 넓혔고 탈압 검증이 남았다 |
| `dem-process` | 전극 공정 | 조성이 같아도 섞고 누르는 방법이 전극의 전도와 용량을 가른다 |
| `dem-size` | SE 입도 효과 | 작은 SE는 대체로 양극 성능을 높이지만 너무 갈면 이득을 잃는다 |
| `dem-twin` | 디지털 트윈과 최적화 | 대리모형은 빠르지만 구조는 물리 계산이 다시 다듬는다 |
| `se-adjacent` | 인접 분야와 기초 이론 | 인접 문헌의 숫자는 조건을 붙여야만 옮길 수 있다 |
| `se-anode` | 음극 · 리튬 금속 계면 | Li 계면은 벗길 때 공극으로, 쌓을 때 균열로 무너진다 |
| `se-argy` | 아지로다이트 조성 설계 | Cl 과잉과 무질서가 전도도를 올리고 치환은 안정성을 산다 |
| `se-cathode` | 양극 계면과 코팅 | 코팅은 계면 반응을 줄이지만 그 이득은 두께와 전압에 따라 달라진다 |
| `se-family` | 다른 전해질 계열 | 전도도와 전위창은 잰 층을 밝혀야 견줄 수 있다 |
| `se-lis` | Li–S 전환형 양극 | 황 양극의 전도도는 올랐지만 기전과 용량 출처는 흐리다 |
| `se-mech` | 기계 · 열 물성과 막 공정 | 황화물 전해질은 무르다는 데 모였지만 인성은 아직 어림에 머문다 |
| `se-ml` | 스크리닝 · 기술자 · 머신러닝 | 싼 대리 계산은 후보의 순위까지만 맞혔다 |
| `se-mlip` | 원자간 퍼텐셜(MLIP) 방법론 | 범용 MLIP의 정적 오차는 수송 물성을 보증하지 않는다 |
| `se-review` | 분야 지도와 리뷰 | 고체전지의 병목은 전도도에서 계면으로 옮겨 갔다 |
| `se-stability` | 전기화학 · 화학 안정성 | 황화물 전해질의 안정성은 분해 전압보다 분해 뒤의 산물이 가른다 |
| `se-transport` | 이온 수송 기구와 확산 해석 | Li 전도는 전체 홉 수보다 경로의 연결과 이온 상관에 달려 있다 |
| `sib-model` | SEI 연속체 모형 · 매개변수 | SEI 성장 식은 리튬 셀에서 왔고 소듐 셀 모형에는 SEI 항이 없다 |
| `sib-reduction` | 전해질의 환원 · 분해 · 기체 | 소듐 계산에서는 FEC가 먼저 환원되고 용매와 염의 차례는 엇갈린다 |
| `sib-sei` | SEI 성분 · 용해 · NMR · XPS | 소듐 SEI 무기염은 리튬보다 잘 녹지만 용량 손실을 다 설명하지 못한다 |
| `sib-solvation` | Na⁺ 용매화 · MLIP | 농도가 오르면 Na⁺ 곁의 용매가 줄지만 그 수는 세는 법마다 다르다 |
| `space-heritage` | 우주 배터리 실적 · 표준 | 비행 실적은 온도를 관리한 전지에서 나왔다 |
| `space-mission` | 우주 임무 · 시스템 요구 | 궤도 연산의 배터리 요구는 일식 가정이 정한다 |
| `space-thermal` | 극한 열환경 전지 거동 | 영하의 용량 손실은 계면과 접촉이 가른다 |
| `zn-interface` | Zn 음극 · 분리막 계면 | 수명은 늘었지만 카복실기의 기구는 아직 가설이다 |
| `zn-iodine` | 요오드종 결합 · 폴리요오드 셔틀 | 셔틀 억제는 관찰됐지만 그 기구는 가려지지 않았다 |
| `zn-solvation` | Zn²⁺ 용매화 · 리간드 교환 | Zn²⁺ 탈용매화 값은 물의 기준과 끝 상태에 달려 있다 |
