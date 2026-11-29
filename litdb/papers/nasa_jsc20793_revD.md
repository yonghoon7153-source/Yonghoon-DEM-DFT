<!-- digest 표준 양식 · litdb-curator · 2026-11-29
     크롭 3장 = 자동 0장 + 손 크롭 3장. 지정 PDF는 NASA NTSS 등록 화면 2쪽이며 번호가 인쇄된 그림·표는 없다.
     이미지 보기 도구(view_image)로 직접 연 그림 목록: Fig. 1 (fig_1.png), Fig. 2 (fig_2.png), Fig. 3 (fig_3.png). 원본 p.1과 p.2 전체 렌더도 각각 열었다.
     안 연 크롭: 없음. 서지·상태·범위·날짜·파일 크기는 p.1의 화면 필드에서 직접 읽었다. p.2 주석은 전체 쪽에서 읽었다. 시험 수치의 출처는 V18 기획 행이며 등록 화면에는 없다. 별도 규격 전문의 그림 유무·장수는 미확인.
     손 크롭: p.1 문서 식별·책임기관, 의무 분류·적용 범위, 공개 전문 링크·날짜를 원본 해상도로 잘랐다. Fig. 1–3은 digest 안에서 붙인 번호다. 좌표와 사유는 figures.json에 기록했다.
     다시 자른 것 0장. 글자층과 번호 캡션이 없어 지정 추출기의 --clean 결과가 0장(missing_labels 빈 목록)이었다. 공유 색인 쓰기는 임시 경로에 격리했다. -->

# Crewed Space Vehicle Battery Safety Requirements — NASA Johnson Space Center, JSC-20793 Rev D (2017)

> slug `nasa_jsc20793_revD` · type `doc · NASA 기술표준 등록 기록` · DOI 미확인 · [로컬 PDF 2쪽](<../inbox/V18 NASA JSC-20793 Rev D.pdf>) · SI·부속 없음 · digested `2026-11-29`
> 작성: Codex CLI (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 2026-11-29 (원문 PDF 는 사용자 WSL 에만 — 등록 기록 크롭 직접 봄)
> 태그 **[외부]** **[우주]**
<!-- space: scenario= · hyp= · claim=V18 -->

> elements: —
> methods: —

## 1. 한 줄 요약

NASA 기술표준시스템(NTSS)의 등록 기록은 JSC-20793 Rev D가 **유인 우주비행용 전지를 설계하고 그 안전성을 검증할 때 쓰는 문서**임을 뒷받침한다. 지상 취급자와 승무원, 우주선 밀폐 공간, 거주 구역에 인접한 비가압 공간까지 범위를 명시한다. V18의 **80 Wh 초과 PPR**을 비롯한 개별 시험 조건은 이 두 쪽에서 확인할 수 없다. (p.1, Fig. 1–2)

## 2. 서지와 판본

| 항목 | 로컬 원문에서 읽은 내용 | 근거 |
|---|---|---|
| 표제·식별자 | *Crewed Space Vehicle Battery Safety Requirements*. 화면의 Document Number는 `JSC-20793_D`, Version은 `D`, Change Number는 `0`이다. 읽기 목록의 ‘JSC-20793 Rev D’와 대응한다. | p.1, Fig. 1 |
| 기관 | NTSS는 Office of the NASA Chief Engineer의 기술표준시스템이다. 개발 주체 분류에는 `NASA Standard`, 책임 조직에는 `JSC - Johnson Space Center`가 기재돼 있다. | p.1 머리, Fig. 1 |
| 날짜 | Document Date는 2017-03-08, Submitted Date는 2017-09-27 12:00, Next 5-Year Review Date는 2022-03-08이다. 마지막 날짜의 필드명은 검토 **예정일**이다. 후속 검토 결과와 현재 최신판은 미확인. | p.1, Fig. 1·3 |
| 등록 상태 | 저장 화면의 Is Active?는 `ACTIVE`. NASA Core Standard는 `No`, NASA Endorsed Standard Status는 `Not NASA Endorsed`, NASA Mandatory Standard는 `Not a NASA Mandatory Standard`다. | p.1, Fig. 1–2 |
| 문서 입수 범위 | 지정 파일은 NTSS 상세 화면의 이미지 PDF다. p.1에 전문 파일명 `jsc-20793_revd.pdf`와 크기 **957.43 KB**가 표시된다. 접근 분류는 `Internet Public`, NTSS 공개 승인 표시는 `JSC DAA 40389`다. 이 파일명은 화면 속 링크이며 제공된 PDF에 전문이 첨부돼 있지 않다. 실시간 포털·전문은 미확인. | p.1, Fig. 3 |
| 등록 부가 정보 | 키워드는 `battery safety`, `space vehicle`. p.2에는 이 표준에 연결된 Application Notes와 Lessons Learned가 없다고 표시된다. 이는 해당 화면의 연계 기록 수에 관한 정보다. | p.1, Fig. 3 및 p.2 |

## 3. 적용 범위와 검증 대상

**누가 쓰는가.** Document Scope의 독자는 유인 우주비행에 투입할 배터리 구동 차량, 휴대 장비, 실험 장치의 설계자다. 차량 주전원만을 뜻한다고 읽으면 휴대 장비와 실험 장치를 빠뜨리게 된다. (p.1, Fig. 2)

**무엇을 입증하는가.** 범위문은 배터리 내부와 그 주변에 반영할 설계 조치, 그리고 안전한 배터리를 제공했음을 입증할 검증을 함께 다룬다. 안전의 대상은 다음 세 경우다. (p.1, Fig. 2)

| 사용 상황 | 범위문이 명시한 안전의 의미 |
|---|---|
| 지상 인력·승무원 | 사람이 배터리를 안전하게 취급하고 사용할 수 있어야 한다. |
| 유인 우주선의 밀폐 환경 | 밀폐된 선내에서 안전하게 사용할 수 있어야 한다. |
| 거주 구역 인접 비가압 공간 | 해당 공간에 안전하게 장착하거나 그곳에서 사용할 수 있어야 한다. |

**어디까지 인용할 수 있는가.** ‘비가압 공간’은 설치 위치에 붙은 말이다. 이 문장에는 시험 챔버 압력, 온도, 노출 시간, 합격 기준이 없다. 마찬가지로 `ACTIVE`는 문서 상태이고 `Mandatory`는 별도 분류다. 특정 사업이 이 규격을 계약·임무 요구조건으로 채택했는지는 별도 근거가 필요하다. (p.1, Fig. 1–2)

## 4. 수치와 방법

| 찾는 양 | 지정 자료가 제공하는 근거 |
|---|---|
| 에너지 문턱, 열폭주 전파 판정, 가속도·온도·진공·아웃가스 시험 조건 | n/a. 등록 화면에는 요구 조항, 시험 프로파일, 합격·불합격표가 없다. 아래 V18 절의 수치는 기획 등록부에서 읽었다. |
| 셀 성능·물성 | n/a. 셀 화학계·조성, 용량·수명, 이온전도도·활성화에너지, 산화 안정창, 탄성계수, 밴드갭의 측정값이 제시되지 않는다. |
| 실험·원자 계산 | n/a. 시편 구성, 시험 결과, DFT 코드·함수·의사퍼텐셜·k점·컷오프·무질서 모형, AIMD·MLIP·NEB 조건은 기재돼 있지 않다. |

## Figure set

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1 | p.1의 표제, Document Identifiers, Responsible NASA Organization. 문서번호, 버전, 변경번호를 각각 읽을 수 있다. | V18이 지칭한 판본과 책임기관을 식별한다. |
| 2 | p.1의 Endorsed Standard, Mandatory Standard, Document Scope. 의무 분류와 범위문 전체가 함께 보인다. | 유인 적용, 세 가지 안전 상황 및 의무 분류를 인용하는 근거다. |
| 3 | p.1의 접근 분류, 공개 PDF 링크, 검토 예정일과 제출일. | 어느 파일에 조문이 있는지 특정하고 날짜의 성격을 구별한다. |

세 장 모두 NTSS 페이지의 무번호 화면 발췌다. 규격 자체의 도면·실험 그래프에 해당하는 그림 번호는 미확인이다. [Fig. 1](../figures/nasa_jsc20793_revD/fig_1.png) · [Fig. 2](../figures/nasa_jsc20793_revD/fig_2.png) · [Fig. 3](../figures/nasa_jsc20793_revD/fig_3.png)

## 6. 후처리와 판독

두 쪽 모두 래스터 이미지다. 원본 두 쪽을 렌더해 읽은 뒤 p.1의 식별·범위·전문 링크를 확대 대조했다. 그림 눈금에서 추정한 값은 없다. NTSS의 ‘verification’은 안전성을 입증할 검증을 뜻한다. 검증을 실시했다는 성적서나 시료별 측정 데이터는 이 등록 화면에 제시되지 않는다.

## 우주 임무 관점

### (a) 시나리오 · 가설 · 게이트

읽기 목록은 `space-heritage`, 시나리오와 가설은 공란, 주장은 V18 하나다. 기획의 A–E는 일조·일식 LEO, 장기 안전모드, 달 표면, 심우주처럼 운용 환경을 나눈다. JSC 범위문이 묻는 것은 **유인 우주비행 장비인가, 누가 취급하며 거주 구역과 어디서 맞닿는가**다. A–E 중 특정 열이력이나 H1–H6의 검증 결과를 배정할 자료가 없다. 비행 적합성 검토는 기획의 장기 확장 과제이며 이 등록 기록으로 K0–K5 계산 게이트 통과를 판정할 수 없다. [읽기 목록](../_curation/space_reading_list.json) · [시나리오 §1](../../kb/projects/space_battery/v3_1_final/knowledge/02_MISSION_SYSTEM_MODEL.md) · [가설 §3](../../kb/projects/space_battery/v3_1_final/knowledge/00_RESEARCH_CHARTER.md) · [게이트 §3](../../kb/projects/space_battery/v3_1_final/knowledge/03_DOE_AND_COMPUTE_GATES.md)

### (b) 등록부 해당 행 (기획 원문 요약)

V18의 `existing_claim`은 NASA JSC-20793 Rev D, EP-WI-035/036, GEVS(14.1 Grms/TVAC), ASTM E595, ESA ECSS-E-ST-20C 및 HB-20-02A를 함께 든다. `actual_test_conditions`에는 유인 전지의 **>80 Wh PPR**, 발사 환경, 아웃가스 **TML ≤1%, CVCM ≤0.1%**, ESA 배터리 시험 핸드북이 적혀 있다. 모두 **기획 행의 서술·소환값**이다.

기획이 `what_source_supports`에 적은 것은 규격 코드의 실존과 ECSS-E-ST-20-08C(태양전지) 대 20C/HB-20-02A(배터리)의 구분이다. 기획은 상용 무인 LEO의 자체 시험을 예로 들며 임무별 tailoring(적용 요구의 조정)이 필요하다고 해석했고, 상태를 `PARTIALLY VERIFIED`로 두었다. [주장 등록부 V18, 19행](../../kb/projects/space_battery/v3_1_final/knowledge/05_CLAIM_REGISTER.csv)

### (c) 원문 대조 판정

| V | 기획 주장 | 판정 | 근거 (쪽 · 그림) |
|---|---|---|---|
| V18 | NASA·ESA 시험 규격의 실존과 용도를 구분하고 유인·무인 임무에 맞게 참조한다. | 부분 지지 | p.1, Fig. 1은 JSC-20793_D·D·JSC를, Fig. 2는 유인용 설계·검증 범위와 NASA 의무 분류를 직접 보여 준다. Fig. 3에 표시된 전문은 별도 파일이다. p.2에도 다른 규격이나 수치 조건은 없다. |

- **확인한 부분.** 유인 우주선 관련 규격 하나의 실존, 책임기관, 적용 범위는 원문 필드와 일치한다. 이 기록만으로 모든 상용 무인 LEO 데이터센터에 일률 적용할 근거는 없다. 개별 사업의 tailoring 절차와 Starlink의 HASS/인증 관행도 이 기록으로는 미확인이다.
- **조문이 필요한 부분.** >80 Wh에서 어떤 배터리에 어떤 PPR 요구가 발동하는지는 미확인이다. 확인에 필요한 것은 Fig. 3에 표시된 규격 전문에서 문턱·단위·대상·예외를 함께 명시한 조항이다.
- **다른 원전이 필요한 부분.** EP-WI-035/036, GEVS의 14.1 Grms·TVAC, ASTM E595의 TML·CVCM 기준 및 ESA 세 코드의 구분은 이 두 쪽에 나오지 않는다. 그 문서들의 실존·개정판·시험 수준은 이번 판정의 근거에 포함되지 않는다.

### (d) 온도 구분 · 우리 계산과의 연결

원문은 밀폐·비가압이라는 환경을 명시한다. 외부 우주 환경, 선내·팩 내부, 실제 셀 각각의 온도와 그 이력은 모두 미기재다. 기획에서 K0 DFT의 물성, K1–K2 MLIP의 온도 의존 수송·팽창, K3 DEM/FEM의 접촉 손실을 연결하려면 독립적으로 확보한 **셀 온도 이력과 기계적 경계조건**이 필요하다. JSC 등록 화면은 이 계산들의 입력값이나 합격선을 제공하지 않는다.

## 7. 우리 DFT 기준선과의 대조

비교 대상은 comp1(Li₆PS₅Cl)과 modelc(Li₅.₄PS₄.₄Cl₁.₆)다. NASA 등록 범위에 이 두 황화물이나 전고체전지를 지정하는 문구는 없다. [우리 DFT 기준선](../our_dft_baseline.md)

| 비교축 | 우리 쪽에서 묻는 것 | JSC 기록과 대조한 결과 |
|---|---|---|
| 이온수송·전자구조 | MLIP-MD의 Li 이동과 DFT 고유값 기반 밴드갭 | 대응하는 수송 측정·전자구조가 없어 조성별 순위와 수치 일치는 판정할 수 없다. |
| 산화·열 안전 | Grand-potential 계산으로 판독하는 분해 개시 | 유인 장비의 안전 검증에는 셀·주변 구조·사용 상황이 들어간다. 분해 개시 전압에서 열폭주나 전파 시험 합격 여부를 도출할 근거가 없다. |
| 역학·설치 환경 | 결정의 relaxed-ion 탄성 및 후속 접촉 모델 | 범위문 속 ‘거주 구역 인접 비가압 공간’만으로 셀 적층압이나 장착 하중을 정할 수 없다. |

## 8. 인용 가능 문장과 한계

“NASA JSC의 JSC-20793 Rev D 등록 기록은 유인 우주비행용 배터리 구동 차량·휴대 장비·실험 장치의 설계자를 대상으로, 배터리 내부와 주변의 설계 조치 및 안전성 입증을 문서의 목적으로 명시한다.” (로컬 NTSS 기록 p.1, Document Scope, Fig. 2)

규격을 목록에 인용할 근거는 Fig. 1, 적용 범위를 인용할 근거는 Fig. 2다. V18의 정량 요구를 인용하려면 각 규격의 해당 판본과 조항이 필요하다. 별도 전문 `jsc-20793_revd.pdf`의 조문·그림은 미확인이다.
