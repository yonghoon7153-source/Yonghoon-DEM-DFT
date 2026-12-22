# lit-reader — 연구실 문헌 DB (텍스트판)

이 브랜치는 코드가 아니라 **자료**다. 이 저장소 `claude/friendly-meitner-lldvar` 의 `litdb/papers/` digest 를 연구실 PC 의 문헌 도구가 읽어 만든
**읽기 카드 · 뽑은 수치 · 장 서문**을 매일 밤 텍스트로 올린다. 사람이 보는 화면(논문 그림 포함)은 연구실 PC 에만 있다.
**이 브랜치에 커밋하지 않는다** — 다음 밤에 통째로 다시 덮인다. 다른 브랜치에 합치지도 않는다.

마지막 갱신 2026-12-23 04:15 · 논문 1,000편 · 읽기 카드 1,000편 · 수치 158,953건 · 장 34개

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
| `papers.csv` | 논문마다 한 줄: slug · 제목 · 저자 · 연도 · 축(dft/dem/bms) · 장 · 카드의 한 줄 결론 · 카드 유무 · 수치 수 · DOI · digest 경로 · 우주배터리 표지 (`space` yes/no · `space_tags` = digest 의 `space:` 주석 그대로). bms 축은 `claude/14-gate-code-review-9qkx05` 브랜치의 `wiki/raw/papers/` 가 그 경로이고, 아직 카드와 수치가 없다 |
| `chapters/<장 id>.md` | 장 서문(문장마다 근거 논문의 slug) · 이 장의 값 · 아직 열린 문제 · 먼저 읽을 논문 · 이 장의 논문 목록. 우주배터리 장 (`space-mission` · `space-thermal` · `space-heritage`) 은 덧붙인 장이라, 목록에 논문마다 제 축의 장(주 장)과 우주 표지가 같이 적힌다 |
| `cards/<slug>.md` | 읽기 카드: 결론 · 요점 · 본문 · 용어 · 우리 연구에 주는 뜻 · 핵심 수치 · 조심할 것. `(L61–63)` 은 digest 의 줄 번호 |
| `values/<slug>.csv` | 그 논문의 핵심 수치 절에서 뽑은 값: 물성 · 계 · 값 · 단위 · 조건 · 근거(basis) · 검증(status) · 줄 · 인용문 |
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
| `bms-assb-cathode` | 고체전지 복합양극 | 복합양극의 접촉 손실은 아직 다른 손실과 갈리지 않는다 |
| `bms-cam-degrade` | 양극 소재 화학-기계 열화 | Ni가 많을수록 격자는 크게 줄지만 열화 연결은 상관 수준이다 |
| `bms-degmode` | 열화 모드 진단 | 곡선을 잘 맞춰도 열화 모드 분해는 유일하지 않다 |
| `bms-eis` | 임피던스 · DRT · 기준전극 | 3전극은 상대극 몫을 가르나 기준 전위는 빌린 값이다 |
| `bms-health` | 건강 예측과 머신러닝 | 건강 예측 ML은 용량을 맞히지만 열화 모드는 가르지 못한다 |
| `bms-state` | 셀 모델 · 상태 추정 · 안전 | 맞는 곡선이 맞는 매개변수를 보장하지 않는다 |
| `dem-anodefree` | 무음극 · 리튬 금속 음극 | 무음극 셀의 성패는 계면 접촉과 Li 흐름이 가른다 |
| `dem-contact` | 접촉역학과 소성 | 고밀도 압밀은 독립 점접촉과 캡 없는 이력 법칙의 한계를 드러낸다 |
| `dem-degrade` | 화학-기계 열화와 계면 | 사이클 열화는 접촉 손실과 계면 분해가 얽혀 일어난다 |
| `dem-etc` | 그 밖의 문헌 | 전체 값이 맞아도 분포와 다른 지표는 따로 움직인다 |
| `dem-micro` | 복합양극 미세구조 | 고-CAM 복합양극의 병목은 SE 이온 경로다 |
| `dem-mpm` | MPM과 연속체 모형 | MPM은 붙는 한 속도장에서 입자별 속도장으로 나아갔다 |
| `dem-process` | 전극 공정 | 혼합 공정이 압밀 전 배치를 정하고 성능을 가른다 |
| `dem-size` | SE 입도 효과 | 작은 SE는 양극 공극을 줄이지만 밀링은 SE의 σ를 깎는다 |
| `dem-twin` | 디지털 트윈과 최적화 | 제조 사슬 대리모형은 계산을 줄이지만 구조와 검증은 물리에 기댄다 |
| `se-adjacent` | 인접 분야와 기초 이론 | 인접 분야의 값은 조건을 붙여야 옮길 수 있다 |
| `se-anode` | 음극 · 리튬 금속 계면 | Li 금속 계면의 수명은 환원층과 박리 공극이 가른다 |
| `se-argy` | 아지로다이트 조성 설계 | 음이온 무질서가 전도를 열고 공도핑은 안정성을 얻는다 |
| `se-cathode` | 양극 계면과 코팅 | 양극 코팅은 반응을 막는 만큼 수송을 내준다 |
| `se-family` | 다른 전해질 계열 | 높은 전도도와 넓은 안정창은 한 물질에서 잘 겹치지 않는다 |
| `se-lis` | Li–S 전환형 양극 | 셔틀을 막으면 황 전환 속도가 새 병목이 된다 |
| `se-mech` | 기계 · 열 물성과 막 공정 | 황화물 전해질의 기계 물성 숫자는 모형과 측정 조건에 묶여 있다 |
| `se-ml` | 스크리닝 · 기술자 · 머신러닝 | 싼 대리 계산은 값이 아니라 순위와 거르기까지 맡는다 |
| `se-mlip` | 원자간 퍼텐셜(MLIP) 방법론 | 범용 MLIP의 정적 오차는 수송과 계면 정확도를 보증하지 않는다 |
| `se-review` | 분야 지도와 리뷰 | 고체전해질의 병목은 전도도에서 계면으로 옮겨 갔다 |
| `se-stability` | 전기화학 · 화학 안정성 | 황화물 전해질의 겉보기 안정은 계면이 만든다 |
| `se-transport` | 이온 수송 기구와 확산 해석 | 무질서가 Li 경로를 잇고, 전도도 값은 통계가 흔든다 |
| `space-heritage` | 우주 배터리 실적 · 표준 | 비행 실적은 온도를 관리한 전지에서 나왔다 |
| `space-mission` | 우주 임무 · 시스템 요구 | 일조가 긴 궤도를 골라도 배터리 요구는 남는다 |
| `space-thermal` | 극한 열환경 전지 거동 | 극한 온도의 손실은 대개 계면과 접촉에서 생긴다 |
| `zn-interface` | Zn 음극 · 분리막 계면 | (아직 없음) |
| `zn-iodine` | 요오드종 결합 · 폴리요오드 셔틀 | (아직 없음) |
| `zn-solvation` | Zn²⁺ 용매화 · 리간드 교환 | (아직 없음) |
