---
title: "Codex HE 회신 — 도핑한 Li₆PS₅Cl 의 전극 쪽 반응: 다섯 답과 다섯 문장 (eb3690640) — 다섯 수는 다 재현 · 문장 A · D NO-GO · B · C · E 조건부 · P0 셋 · P1 다섯 · P2 셋 · Q1–Q9 · 영어 대체 문장 다섯"
date: 2026-12-31
updated: 2026-12-31
tags: [review, cascade, argyrodite, dopant, interface, thermodynamics, codex, reply, letter]
letter: HE
track: cascade
channel: codex
kind: reply
status: "수령 2026-12-31 17:24 (사용자가 붙여 넣음 · 증거 ZIP 79 파일 · SHA256SUMS 일치) · 우리 확인 kb/reviews/claude_HE_checks_2026_12_31/ · 대조표 kb/reviews/claude_HE_reconcile_cascade_neutral_recalc_claims_2026_12_31.md · 계산 0 건"
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_HE_prompt_cascade_neutral_recalc_claims_2026_12_30.md` · 증거 `kb/reviews/codex_HE_reply_evidence_2026_12_31/` (ZIP sha256 `c5e4575ae5758c7c…` · 우리 저장소의 파일을 그대로 담은 snapshot/ 은 뺐다) · 우리 확인 `kb/reviews/claude_HE_checks_2026_12_31/` · 대조표 `kb/reviews/claude_HE_reconcile_cascade_neutral_recalc_claims_2026_12_31.md`

> 아래는 증거 ZIP 의 `HE_reply.md` 원문 그대로다. 대상은 커밋 `eb3690640` 의 결과 기록과 요청서의 문장 A–E · 물음 Q1–Q9 이다.
> 상대 검토자의 회신은 보지 않았다고 적었다. 회신의 판정은 리뷰어의 권고이고, 고칠지는 사용자가 정한다.

**A NO-GO · B 조건부 GO · C 조건부 GO · D NO-GO · E 조건부 GO**  |  HE §5의 원문 사용 판정입니다.

# HE 독립 재검토 · Li₆PS₅Cl의 산소 치환과 전극 반응

다섯 집계 **29/29 · 36/36 · 29/29 · 25/25 · 20/29**를 모두 재현했습니다. 가장 강한 결과는 **Li·P·Cl과 첨가 원소의 수를 고정하고 S만 O로 바꿨을 때 두 전극 모두에서 평형 반응 구동력이 작아졌다는 것**입니다. 이 결과와 산화물 전체를 무첨가 조성과 비교한 결과는 서로 다릅니다. Li 쪽에서 전체 효과가 불리한 21건 중 §3b의 금속 관련 항이 산소 효과를 압도한 경우는 **1건**입니다.

판정은 [지정 커밋 eb3690640](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/tree/eb3690640cbe9e03f5fb667e866f60e24bbbc469)에 한정했습니다. 다른 검토자의 회신을 열지 않았습니다. 저장소에 쓰지 않고 별도 사본에서 CPU로 저장값과 상평형 선형계획만 검산했습니다. DFT·학습 퍼텐셜·클러스터 실행은 없었습니다. 아래 **재현**은 실제 실행, **추가 검산**은 결과 후 분석, **원문 대조**는 문서 또는 논문 확인을 뜻합니다. P0는 해당 문장을 그대로 쓰면 결론이 달라지는 경우입니다.

## P0–P2 지적과 최소 수정

파일 표기에서 카드와 결과는 2026-12-28자 [판정 카드](snapshot/db/properties/cascade_neutral_recalc_estimand_2026_12_28.json)와 [결과 JSON](snapshot/db/properties/cascade_neutral_recalc_result_2026_12_28.json)을 가리킵니다. 코드는 [기본 계산](snapshot/tools/cascade/neutral_recalc.py), [표·전압](snapshot/tools/cascade/neutral_report.py), [후속 계산](snapshot/kb/reviews/claude_HE_repro_2026_12_30/own.py), [성분 대조](snapshot/kb/reviews/claude_HE_repro_2026_12_30/metal_part.py)에서 확인할 수 있습니다.

**P0-1 · A의 부호와 대상** — 요청서 §1·§5 A, 카드 45–48행, `neutral_recalc.py:242–258,337–340` **[재현]**

반응 에너지 E는 혼합비에 따른 값 중 가장 음수인 값입니다. ΔO = E(산소 포함) − E(같은 첨가 원소, 무산소)가 양수이면 E가 올라가고 |E|가 작아집니다. A의 ‘lowers the reaction energy’는 이 부호를 거꾸로 전달합니다. 전해질과 전극을 각각 가능한 평형 상들의 혼합물로 놓았고, 치환된 결정이나 실제 접촉면을 만들지 않았습니다. **두 전극에 대한 평형 반응 구동력의 크기가 감소했다**고 쓰세요. 2–10%와 2–19%의 분모는 전극별 무첨가 조성의 |E|입니다. 먼저 29쌍을 보고하고, 이미 본 7쌍을 포함한 36쌍은 별도 기술 통계로 구분하세요.

**P0-2 · D의 ‘금속이 산소 효과를 압도했다’** — 요청서 §3b·§5 D, `neutral_recalc.py:337–340`, `metal_part.py:19–31`, 결과 JSON 789–815행 **[재현·추가 검산]**

무첨가 조성을 U, 무산소 금속 조성을 M, 그 M에서 형식상 금속 황화물만큼 덜어 낸 대조를 F, 산소가 들어간 짝을 X라고 두겠습니다. 같은 전극에서 항등식은 다음과 같습니다.

> E(X) − E(U) = [E(X) − E(M)] + [E(M) − E(F)] + [E(F) − E(U)]  
> 전체 차이 = 산소 치환분 + §3b의 금속 관련 잔차 + Li₂S·P₂S₅ 수지 차이

기존 CSV의 `metal_share`는 뒤 두 항의 합입니다. 예를 들어 Li 쪽 Al₂O₃에서는 **+27.18 + 4.65 − 64.98 = −33.14 meV/혼합 원자**입니다. 산소와 금속 관련 잔차가 모두 유리해도 전체는 불리합니다. 이 분해는 선택한 대조 순서에 따라 달라지므로 각 항을 독립적인 인과 효과로 읽을 수 없습니다.

- 불리한 21건 모두에서 수지 항 하나의 음의 크기가 산소 효과를 넘습니다. 모두 Li를 덜어 낸 조성입니다.
- 7건은 금속 관련 잔차도 양수입니다. 음의 잔차가 산소 효과보다 큰 경우는 CrO₃ 한 건입니다. 해당 두 항은 −54.58과 +53.51 meV/혼합 원자입니다.
- 'metal'을 기존 표의 넓은 뜻인 E(M) − E(U)로 정의하면 21건의 진술은 뺄셈상 자동으로 참입니다. **15/36은 계산 조건을 명시해 남기고 원인 문장은 삭제**하세요. [분해표](out/decomposition.csv) · [교차 집계](out/synthesis.json)

**P0-3 · §3d의 일반적인 부호 반전 한계** — `own.py:55–65,115–127`, 결과 JSON 845행 **[재현·추가 검산]**

원본은 무산소 쪽 결정의 평형 껍질 위 높이 hM을 0으로 고정하고 산소 쪽 hX만 올립니다. 각 조성에서 전해질 원자분율 x를 다시 최적화하므로 에너지는 `minₓ [E(x) − x·h]`입니다. Al₂O₃와 양극에서 원래의 최적 x부터 0.431과 0.391로 다릅니다. 공통 높이가 자동으로 상쇄되지 않습니다.

같은 가상 높이 차이 1.55 eV/O를 넣으면 hM = 0일 때 ΔO가 +2.44, hM = 0.10 eV/전해질 원자일 때 −1.49 meV/혼합 원자입니다. 임계 차이는 1.641에서 1.495 eV/O로 이동합니다. 가상 조건으로 만든 수학적 반례이며 실제 결정 높이는 미측정입니다. 1.64와 0.725 eV/O는 hM = 0, 전극 및 후보 상 목록 고정 시 29쌍 중 가장 작은 임계값으로 한정하세요. ‘이 차이보다 작으면 항상 안전하다’는 근거가 없습니다. [반례](out/synthesis.json) · [한쪽 충분조건](out/height_bound.json)

**P1-1 · G2 대조에 V2 필수 짝이 빠짐** — 카드 76–77·111행, 결과 JSON 31행, `neutral_recalc.py:316,342–345,560–561` **[재현 후 사후 보완]**

판정은 `site_swap`을 읽지만 원래 pymatgen 대조 대상은 `host/design/metal_only/anion_only`입니다. 원래 128개 조성 × 21갈래 = 2,688개입니다. 자리 교환 조성 중 기존과 겹치는 하나를 제외하면 71개가 추가됩니다. 이 중 V2가 실제로 쓰는 무산소 35개 × 두 전극 = **70개**가 원 대조에 없습니다. ZrO₂의 무산소 반대편 조성만 이미 있었습니다.

확장 대조에서 GGA 계열 2,688 + 1,491개와 r²SCAN 206개 모두 기준 2×10⁻⁵ eV 이내였습니다. 추가 1,491개 중 가장 큰 차이도 5.0×10⁻⁷ eV 미만입니다. **수치 불일치는 발견하지 못했으나 원래 시점의 전수 확인이라고 쓰면 안 됩니다.** 결과에 HE 사후 대조를 붙이고, 다음 판부터 판정에 쓰는 고유 조성·갈래 목록과 대조 완료 목록이 같아야 통과시키세요. [G2 행별 기록](out/g2_extend.json)

**P1-2 · 판독 명령이 검증 실패에도 판정을 씀** — `neutral_recalc.py:612–624` **[복사본 음성시험]**

- 헤더를 199회로 바꾸면 거부합니다. 헤더를 200회로 둔 채 모든 배열을 1회로 줄이면 종료 0으로 원래 다섯 수가 그대로 나옵니다. 다른 MP 판명과 틀린 도구 지문도 각각 통과합니다.
- BaO의 G1 대조값 하나를 0.1 eV/atom 바꾸면 최대 차이 0.100002로 **기록하고도** 판정을 씁니다. G2 기록이 없는 복사본에서 Al의 반대편 무산소 양극값을 0.1만큼 낮추면 V2가 35/36으로 바뀐 채 종료 0입니다.

최소 수정은 판독 직전에 승인된 자료·도구 지문, 필수 조합, 교란 배열별 유한한 200개, G1의 195개와 오차 한도, 같은 원자료 지문에 연결된 G2의 범위와 오차를 확인하는 것입니다. 실패 시 진단만 남기세요. 실제 받은 자료의 지문과 배열은 정상입니다. [일곱 대조](out/negative.json)

**P1-3 · B의 해석과 금속의 정의** — `own.py:108–111`, `metal_part.py:19–31`, 결과 JSON 119–123·775–810·846행 **[재현·추가 검산]**

P 차감과 Li 차감의 무산소 조성 차이는 정확히 5n Li − n P입니다. 이를 성분 수지로 쓰면 (5n/2) Li₂S − (n/2) P₂S₅입니다. 실제로 들어 있는 두 상의 양을 잰 것은 아닙니다. 또 P 차감 쪽의 총원자 수가 4n 더 많고 최적 혼합비도 다시 정해집니다.

| 금속 없는 대조에서 얻은 차이 / 원래 두 조성의 차이 | 양극 최소·중앙·최대 | Li 금속 최소·중앙·최대 |
|---|---:|---:|
| §3a처럼 무첨가 조성에서 교환 | 0.632 · 0.899 · 1.043 | 0.954 · 1.008 · 1.153 |
| §3b처럼 양쪽에서 각각 n M과 nq/2 S를 빼고 교환 | 0.842 · 1.095 · 1.463 | 1.019 · 1.070 · 1.403 |

첫 행의 무금속 대조는 n = 1과 2의 두 종류입니다. 둘째 행에서 Li 쪽은 36건 전부 비가 1을 넘습니다. 금속 황화물 잔차의 양쪽 차이가 교환 효과를 일부 상쇄합니다. 비율을 인과적 설명률로 해석할 수 없습니다. **금속을 빼고 형식 조성만 바꿔도 같은 방향과 비슷한 규모가 재현됐다**고 한정하세요.

**P1-4 · C의 단위와 전압 범위** — 카드 46·51·86–88행, 결과 JSON 125–158행, `neutral_recalc.py:242–258,278–283,352–358,379–385` **[재현·추가 검산]**

열린계 값에는 양 끝 조성 자체의 분해도 들어가며, 분모는 혼합물의 **Li를 제외한 원자 수**입니다. 요청서의 14/19/30은 그 차이를 다시 4식단위 안의 치환 O 수 k로 나눈 지표입니다. 같은 조성을 8식단위로 쓰면 같은 반응 에너지에서 이 지표만 절반이 됩니다. 산소 원자당 에너지로 표기하지 마세요. 232개 원래 차이는 **16.94 / 55.92 / 148.61 meV/비Li 혼합 원자**입니다. r²SCAN 확인은 닫힌계 두 전극에만 해당합니다. 닫힌계 결과 54–65행의 ‘산소 하나당’ 표기에도 같은 정규화 문제가 있습니다.

추가로 교란값 92,800개에 대해 최적 혼합비를 재계산했습니다. 기초값 29×8 = 232개 비교에서는 두 성분이 모두 들어갑니다. 교란 후에는 46,400개 짝·전압·회차 중 **111개**에서 적어도 한쪽이 전해질만의 분해였습니다. 한쪽씩 세면 120건이며, 같은 최솟값을 허용하면서 양극 몫을 최대화해도 모두 10⁻⁶ 미만입니다. 특히 Sb₂O₅의 4.25 V 무산소 쪽이 89/200입니다. 판독기는 기초값 혼합비만 검사합니다. **양극 참여와 부호를 동시에 요구하면 이 점은 111/200**입니다. 참여한 회차만 분모로 잡으면 111/111입니다. 전체 232점 중 부호와 참여를 동시에 190/200 이상 충족한 점은 231개입니다. Sb₂O₅에서 이 점을 제외해도 일곱 점이 남습니다. 기등록 집계 29/29를 유지하되 ‘모든 뽑기에서 양극과의 반응이 확인됐다’는 표현은 피하세요. [양극 참여](out/contexts.json) · [회차별 대조](out/annotations.json)

**P1-5 · E의 관측 대상** — `neutral_report.py:108,111–126,135–150`, 결과 JSON 768–770·852행 **[재현·원문 대조]**

전해질만 놓고 평형 Li 함량이 최초로 줄어드는 계산 전압입니다. 측정 전류가 시작되는 전압이나 분해량의 변화를 직접 예측하지 않습니다. ‘전류의 산화 개시 전압’으로 읽히는 용어를 피하고, 사후 분석·기준 조성·판별 분해능을 명시하세요. Q6에 예외 네 쌍과 문헌의 차이를 적었습니다.

**P2 · 집계 문구 및 판정 경계** — 요청서 §1–2, 카드 17–21·50·57·83–90행, `neutral_recalc.py:188–219,360–385,409–415` **[재현]**

1. 뒤섞기에서는 **첫 문장 기준인 90% 이상**과 **전건 같은 방향**을 나누세요. 화학식만 섞은 경우와 같은 화학식의 다른 구조까지 섞은 경우 순입니다. V1은 27개 이상 22/200·51/200, 29개 전부 9/200·36/200입니다. V2는 33개 이상 50/200·61/200, 36개 전부 31/200·45/200입니다. 11–26%와 25–31%는 전자에 해당합니다. 기초 부호만 세었고 유의확률로 해석하지 않습니다. 414행의 Li 차감 쪽 동점도 통과하는 비교를 엄격한 P > Li로 통일해도 400회 집계는 같았습니다.
2. 36건은 원소 35종, 판정용 29건은 원소 28종입니다. Cr₂O₃와 CrO₃가 함께 들어갑니다. B·Si 등을 포함하므로 ‘35개 첨가 원소’가 정확합니다. 카드 57행의 고산화수 주의 목록 중 실제 산화물 Cu₂O의 형식 전하는 +1입니다.
3. 기초값 반올림은 표시에만 쓰세요. 예컨대 0.004 meV가 0.00으로 반올림되면 362행의 부호 판정에서 빠집니다. 이 묶음은 반올림 전 값으로 재계산해도 다섯 집계가 같습니다. ‘오차 교란 때 95%’는 V1–V3의 부호에 적용합니다. V4는 자료 범위와 두 방법의 기초 부호, V5는 두 전극의 기초값 비율을 봅니다.

## Q1–Q9

### Q1. 다섯 수가 맞습니까?

**네. 지정 자료에서 집계와 수치가 맞습니다.** 원 G2 절차의 공백은 위와 같이 사후 확인으로 구분해야 합니다. 카드 활성화 커밋 `3f1db7e88`이 첫 원자료 커밋 `c459a8d5f`보다 앞서며, 초안 대비 활성화 때 바뀐 최상위 키는 상태와 이력뿐입니다. 도구·자료 지문 9개를 지정 커밋에서 대조했습니다. 카드 15–21행에는 과거 결과와 실제 에너지에 큰 교란을 준 예행연습을 이미 봤다고 적혀 있습니다. 사전 고정한 집계와 완전 맹검 예측은 구별하세요.

| 질문 | 독립 재집계 | 검산한 값과 근거 |
|---|---:|---|
| V1 산소 치환 | 29/29 | 양극 11.43 / 44.05 / 62.52, Li 12.61 / 51.23 / 100.58 meV/혼합 원자. 24와 48 meV/atom 교란에서 양쪽 각각 200/200 |
| V2 무산소 P 차감 대 Li 차감 | 36/36 | 양극 33.86 / 66.29 / 103.60, Li 108.24 / 216.72 / 253.87 meV/혼합 원자. 두 교란 폭에서 양쪽 각각 200/200 |
| V3 열린계 LiNiO₂ | 29/29 | 여덟 전압, 기초값 232/232 양수. 저장된 각 점에서 ΔO 부호 200/200. 양극 참여 조건은 P1-4 참조 |
| V4 r²SCAN | 25/25 | 29쌍 중 25쌍. GGA 계열 대비 ΔO 비가 양극 0.724–1.271, Li 1.054–1.372 |
| V5 같은 수의 O만 넣은 대조 | 20/29 | 양쪽 비가 각각 0.75–1.25인 경우. 비의 중앙값은 양극 1.102, Li 1.007 |

V1·3·4·5에서 먼저 뺀 일곱은 BaO·CaO·Ga₂O₃·GeO₂·HfO₂·Na₂O·SnO₂입니다. V4의 추가 제외는 CoO·Fe₂O₃·Nb₂O₅·Sb₂O₅이며, 필요한 GGA 쪽 상 중 각각 Li₂Co₁₂P₇·FeNi₃₅S₃₂·Li₅(NbS₂)₇·Li₃Ni₂SbO₆에 해당하는 조성이 r²SCAN 표에 없습니다. V5에서 벗어난 아홉은 Al₂O₃·B₂O₃·Cr₂O₃·CrO₃·Fe₂O₃·In₂O₃·MgO·Sc₂O₃·WO₃입니다. 허용폭을 20%와 30%로 바꾼 사후 대조는 각각 15/29, 25/29였습니다. V5는 효과 크기의 근사 범위입니다. 두 성분의 완전 가산성을 뜻하지 않습니다.

**독립 경로.** 원래 프로그램은 생성물 양과 혼합비를 직접 풉니다. [별도 계산](tools/dual.py)에서는 저장된 MP 구조별 총에너지를 읽고 원소별 화학퍼텐셜 μ에 대해 가능한 최대 하한 t를 구했습니다. 각 후보 상 j에 대해 `cⱼ·μ ≤ Uⱼ`, 두 출발물 i에 대해 `Nᵢt ≤ cᵢ·μ − Fᵢ`입니다. c는 원소 수, U는 후보 상 총에너지, F는 각 출발 조성의 닫힌계 평형 에너지입니다. 열린계에서는 μLi를 금속 기준에서 V만큼 낮춰 고정하고 N에서 Li를 뺍니다. 자료와 선형계획 해법은 공유하므로 독립된 물리 데이터로 세지 않습니다. <!-- lint-skip-path: 리뷰어 증거 폴더의 길이거나 줄여 적은 이름 · 원문 그대로 -->

- Al₂O₃ 짝 `Li18P4S17Cl4Al2O3` 대 `Li18P4S20Cl4Al2`에서 ΔO = **+44.158 / +27.184 meV/혼합 원자**입니다. 같은 X를 U와 견주면 **−8.133 / −33.142**로 바뀝니다. 양극, Li 순입니다.
- [GGA 4,725개와 r²SCAN 206개](out/dual.json)의 원자료 대비 최대 절대차는 각각 5.0×10⁻⁷ eV 이내입니다. G1은 195/195개, 최대 5.0×10⁻⁶ eV입니다. 지정한 판독 명령의 출력은 [저장된 판독본](out/out.json)과 바이트가 같고, `own.py`와 `metal_part.py`의 출력도 동봉된 로그와 같습니다.
- [조성·표 검산](out/audit.json)에서 현재 91개 모두 형식 전하 중성입니다. 수정된 26개 중 19개는 옛 전하 불일치, 7개는 중성이었지만 Cl을 하나 더 넣었던 경우입니다. 산화물에서 바뀐 것은 후자의 Al₂O₃·B₂O₃·MgO·Nd₂O₃·Sm₂O₃·WO₃·ZnO입니다. **기존 산소 효과를 봐서 뺀 일곱과는 다른 집합입니다.**
- [교란 재생](out/noise_probe.json)에서 158,800 + 43,600개가 모두 같습니다. 전극 과잉, 절반·¼ 첨가량에서도 원래의 두 부호 집계가 유지됐습니다. 추가 세 양극 조성에서도 동일합니다. 이들은 사후 민감도 확인입니다.


**격자점 사이도 확인했습니다.** [추가 검산](out/interval.json)에서 반응 최솟값은 전압에 따라 달라지는 여러 일차함수의 최솟값이므로 오목합니다. X 곡선의 양 끝을 잇는 직선은 그 구간에서 X의 하한입니다. 그 직선에서 M 곡선을 뺀 값의 하한을 별도 선형계획으로 구했습니다. 29×7 = 203구간 전체에서 ΔO 하한이 양수였고 가장 작은 하한은 14.07 meV/비Li 혼합 원자였습니다. [고정된 교란 200회](out/perturbed.json)에서도 40,600구간의 하한이 모두 양수였습니다. 이 계산은 사용한 상 목록 내에서 부호만 보완합니다. 기등록 결과는 여전히 여덟 전압의 판정입니다.

### Q2. 두 번째 답은 철회해야 합니까?

**36/36은 남기고 귀속을 수정하세요.** 모든 쌍의 변화 벡터는 같은 방향입니다. 크기는 n과 조성 및 최적 혼합비에 따라 달라집니다. 금속 없는 대조만으로도 그 방향과 규모를 대체로 재현했습니다. §3b의 72개 대조를 양 전극에서 다시 계산한 잔차 범위는 양극 −38.57∼+21.47, Li −182.78∼+20.06 meV/혼합 원자입니다. 이는 F에 형식상 MₙSₙq/₂에 해당하는 양을 더한 경로의 차이입니다. 다른 성분을 먼저 넣으면 기여분도 달라질 수 있습니다.

### Q3. 산소가 인을 미리 묶어 둔 것입니까?

**가능한 설명이지만 인과 기여분은 정해지지 않습니다.** 전해질 평형에서 산소가 Li₃PO₄에 들어가는 경우는 32/36, 판정 대상에서는 26/29입니다. 나머지는 Al·B·Hf·Si 관련 상입니다. Li와 함께 평형을 다시 구하면 24/36에서 산소가 Li₂O에 들어갑니다. Al 쌍은 처음부터 산소가 LiAl₅O₈에 있으면서도 양쪽 ΔO가 양수입니다.

[추가 검산](out/contexts.json)으로 Li₃PO₄의 조성에 해당하는 모든 구조를 양쪽 입력 기준과 생성물 목록에서 함께 빼도 양쪽 29/29가 남았습니다. 이 모델에서 같은 부호가 나오기 위해 Li₃PO₄가 반드시 필요한 것은 아닙니다. 다른 인산염 등으로 재평형하므로 이 시험으로 특정 상의 기여율을 얻을 수는 없습니다. **혼합물의 진술에는 DFT가 더 필요하지 않습니다.** 특정 결정의 실제 짝 차이를 구하려면 양쪽의 대응 구조 에너지가 필요합니다. Q8의 한쪽 충분조건은 부호에 한정됩니다.

### Q4. MP2020 보정이 원인일 가능성을 없앴습니까?

**완전히 배제할 수 없습니다.** 모든 상에 원소 수에 비례하는 같은 선형 상수를 더하면 각 반응의 물질수지가 맞아 그 항은 상쇄됩니다. [인위적 점검](out/corrections.json)에서 모든 O에 −0.5, 모든 S에 +0.4 eV를 일괄 더했을 때 ΔO 변화는 5.1×10⁻¹² meV/혼합 원자 미만이었습니다. 실제 [MP 음이온 및 GGA+U 보정](https://docs.materialsproject.org/methodology/materials-methodology/thermodynamic-stability/thermodynamic-stability/anion-and-gga-gga%2Bu-mixing)은 화학 환경과 혼합 방식에 따라 달라져 이런 상쇄가 보장되지 않습니다.

[MP의 순수 r²SCAN 설명](https://matsci.org/t/how-to-apply-corrections-to-scan-energy-calculations/64371)과 스냅샷의 별도 함수 표를 확인했습니다. 25쌍은 공통 조성만 남기거나 공통 자료 ID만 남겨도 양쪽 부호가 유지됩니다. 같은 ID도 두 계산의 구조가 완전히 같음을 보증하지는 않습니다. **MP2020이 없어도 같은 부호가 나오는 경로가 있다는 근거**입니다. 보정을 제거한 동일 GGA 원시 에너지 비교까지 한 것은 아닙니다.

[Hautier 등 원문 첫 쪽](https://ceder.berkeley.edu/publications/Hautier_2012_ternary_oxides.pdf#page=1)의 24 meV/atom은 이원 산화물에서 삼원 산화물을 만드는 **반응** 135건의 오차의 표준편차입니다. 여기서는 가장 낮은 구조를 남긴 각 조성에 독립 정규 교란 하나를 주고 모든 비교에서 공유했으며, 껍질에서 0.12 eV/atom 이내만 사용합니다. 황화물의 계통오차, 같은 오류가 여러 상에 함께 나타나는 경우, 누락된 상의 영향을 95% 확률로 배제한 시험으로 읽을 수 없습니다.

### Q5. 15/36은 쓸 수 있습니까?

**배정 규칙과 기초값을 명시한 사후 집계로 쓸 수 있습니다.** P 차감 10·Li 차감 26인 원표에서 양극 33, Li 15, 양쪽 15입니다. 전부 P 차감이면 양쪽 36, 전부 Li 차감이면 양쪽 5입니다. 반면 산소 치환분 자체의 부호는 두 규칙 모두에서 36/36 유지됩니다. La₂O₃는 Li 쪽 기초값 +2.34 meV/혼합 원자이나 양의 부호가 129/200입니다. **사후로 95%를 요구하면 양쪽 14/36**입니다. 이 수로 원래의 15를 조용히 교체하지 마세요.

### Q6. 최초 산화 전압은 남깁니까?

**계산에서의 최초 Li 손실로 한정해 남기세요.** 전해질 단독의 평형 Li 수가 처음으로 초기값 아래가 되는 경계입니다. [원래 238행 표](out/original_onset.csv)는 그대로 재생됐습니다. CSV에서 0.1 mV 단위로 기록한 뒤 차이를 1 mV로 반올림하고 절대차 ≤2 mV를 같다고 셉니다. 별도로 각 조성의 닫힌계 껍질 에너지를 지지하는 최소 Li 화학퍼텐셜을 직접 구했습니다. 이 방식에서도 32쌍의 차이는 1 μV 미만입니다. 이는 연산 결과의 일치 범위입니다.

**같은 경계가 같은 반응량을 보장하지 않습니다.** [첫 전이 재검산](out/first_transition.json)에서 전압이 일치한 32쌍은 Li 한 개를 방출할 때의 순 상변화 계수도 쌍 안에서 일치했습니다. 두 경계의 앞뒤 0.05 mV와 0.2 mV에서 같은 결과입니다. 그러나 6쌍은 그 경계에서 바뀌는 Li의 총량이 달랐고, 32쌍 중 무첨가 기준과도 일치하는 것은 11쌍뿐입니다. 이는 계산된 평형 분해의 결과이며 실제 계면의 반응 경로를 식별하지 않습니다.

**명목 Li 수를 유지하는 전압 구간이 없는 쌍도 있습니다.** 고정 조성의 평형을 지지하는 Li 화학퍼텐셜의 최솟값과 최댓값을 각각 구하니 CoO·CrO₃·Fe₂O₃·MnO·MoO₃·Nb₂O₅·NiO·Ta₂O₅·WO₃ 아홉 쌍은 양쪽 모두 그 폭이 수치상 0이었습니다(허용차 10⁻⁷ V). 예를 들어 Fe₂O₃ 기준의 두 조성은 명목 Li 수 18에 대해 경계 직전 30에서 직후 16으로 넘어갑니다. 이런 경우에도 ‘명목 Li 수를 밑도는 경계’는 정의됩니다. 유한한 안정 구간의 끝이라고 부르면 오해가 생깁니다. 유한한 구간이 있는 쌍만 사후로 따로 보면 23/27입니다. 원래의 32/36은 그대로 보존하세요.

- 기본 상 목록에서 예외는 Al₂O₃ −216, Y₂O₃ −41, B₂O₃ +17, HfO₂ +19 mV입니다. [LiS₄를 빼면](out/dual.json) 같은 네 쌍이 남지만 무첨가 기준도 2.140에서 2.256 V로 바뀝니다. 사전에 정한 원표의 반대 방식으로 Li·P를 차감하면 [35/36](out/annotations.json)입니다. 금속만 넣은 조성과 무첨가 조성의 19/6/11도 수지 차이를 포함합니다.
- **원문 확인.** [Xu 등 공개본, 13쪽](https://arxiv.org/pdf/2010.08805#page=13)과 [표 S2·S3, 46–47쪽](https://arxiv.org/pdf/2010.08805#page=46)의 ΔLi=0 구간 상한은 2.02와 2.022 V입니다. 표시 자릿수가 달라 소수 둘째 자리에서 같다는 정도가 적절합니다. 모델은 Li₆PS₅Cl과 Li₆PS₄OCl이고, CV에서 2.22→3.1 V를 보고한 산소 시료는 **Li₆.₂₅PS₄O₁.₂₅Cl₀.₇₅**입니다. 각각 13원자인 두 계산식의 상분해 기준 높이 차이를 환산한 −0.165 eV/O는 산소 단독 사례입니다. 금속 동시 첨가 결정으로 옮길 수 없습니다. [출판판](https://doi.org/10.1002/eem2.12282)의 모든 수가 같은지는 확인하지 않았습니다.
- **원문 발췌 확인.** [Han 등](https://doi.org/10.1002/smll.77147) 본문 4–5쪽과 Fig. 3a,b 및 S16에서 읽은 LSV의 겉보기 산화 개시 전압은 LPSC 2.61, LPSOC 2.65, O-LPSOC 2.81 V입니다. 뒤 두 시료는 주상 분율이 60.4→78.3 wt%로 바뀌고 잔류 LiCl·Li₂S도 달라집니다. 산소 하나만 바꾼 대조로 해석하기 어렵습니다.
- **원문 확인.** [Banik 등 공개 원고, 5–6쪽 Fig. 2](https://par.nsf.gov/servlets/purl/10394080#page=5)는 Si/Ge와 할라이드가 다른 시료의 단계별 CV입니다. HE의 S/O 치환을 직접 검증하지 않습니다.

따라서 ‘실험과 계산이 일치했다’와 ‘실험이 계산을 반박했다’는 두 표현을 모두 피하세요. 계산 경계와 전류 검출 전압을 표에서 분리하면 됩니다. 에너지 차이로 분해된 물질의 양을 말하는 결과 JSON 746·770행의 표현도 ‘구동력의 크기’로 한정하세요.

### Q7. 선행연구가 있습니까?

**산소 치환과 전극의 반응성을 다룬 선행연구는 있습니다.** 제가 확인한 범위에서는 같은 M·Li·P·Cl 수를 유지하고 S/O만 바꾼 쌍에 대해 두 전극의 혼합 최소 반응 에너지 차이를 분리해 여러 M에 대해 비교한 논문을 확인하지 못했습니다. 금속+산소계와 그 무산소 짝의 계면 계산이 전 문헌에 없다고 단정할 수도 없습니다.

2024–2026년을 먼저 검색한 뒤 앞선 연구까지 확인했습니다. [검색식](references/searches.json)과 [OpenAlex·Crossref 수집 목록](references/literature_index.json)에 검색 범위를 기록했습니다. 별도 서지 검색에서 중복을 제거한 DOI 290건 중 초록 정보가 있는 것은 176건입니다. 검색 결과 수이며 전문을 읽은 논문 수가 아닙니다. [열람 판본 및 페이지 기록](references/pages.json)도 따로 두었습니다.

| 확인 범위 | 가장 가까운 자료 | HE와 구별할 점 |
|---|---|---|
| 공개 전문을 확보하여 해당 본문·그림 직접 확인 | [Yang 등, Adv. Sci. 2026, Fig. 4a,b·6쪽 및 10쪽](https://pmc.ncbi.nlm.nih.gov/articles/PMC13360120/#fig4) | O 치환 SSE와 대응하는 벌크 SEI의 껍질 위 에너지를 비교합니다. 산소가 많을수록 SEI의 상분해 경향이 커지는 결과와 두 출발물의 반응 구동력이 작아지는 결과는 동시에 성립합니다. HE의 Li 쪽 반례로 분류하지 마세요. |
| 공개 전문의 해당 면 직접 확인 | [Shim 등, 8쪽 Fig. 5D](https://pmc.ncbi.nlm.nih.gov/articles/PMC9534954/), Q6의 Xu·Banik | Shim은 Cl/Br 조성에 O를 단계적으로 넣고 사이클 후 S 2p를 비교합니다. 산소 단독 대조와 계면 안정성 논의는 선행합니다. |
| 원 논문의 일부 그림·본문 발췌 직접 확인 | [Wang Y/O, Fig. 5와 S3](https://doi.org/10.1002/anie.202501411), [Jang Zn/O, Fig. 1](https://doi.org/10.1016/j.jallcom.2023.170273), [Yang La/O, Fig. 3](https://doi.org/10.1016/j.electacta.2025.146619), [Xu Nd/O, Fig. 3](https://doi.org/10.1016/j.nanoen.2026.112246) | Wang의 Li 접촉 그림은 원 조성과 Y/O 동시 치환을 비교합니다. 해당 그림들에서 동일한 양의 금속을 둔 무산소 대조에 해당하는 계산을 확인하지 못했습니다. 논문 전체와 보충자료 전부에 없다고 확대하지 않습니다. |
| 초록·공개 보충자료 서지 확인, 본문·보충 PDF 미확인 | [Sun 2021](https://pubmed.ncbi.nlm.nih.gov/34779200/), [Hwang 2024](https://doi.org/10.1021/acsnano.4c06345) | Sun은 Li₆PS₅₋ₓClOₓ와 Li 적합성, Hwang은 NCM811 및 Br/Cl 아지로다이트의 산소 치환 계면 모사·실험입니다. 금속을 고정한 HE 대조가 초록에 제시되지는 않습니다. |
| 공개 초록·검색용 본문 일부 또는 서지, 전수 원문 미확인 | [Cl-rich O 치환](https://doi.org/10.1016/j.nxmate.2024.100233), [Nb/O](https://doi.org/10.1016/j.electacta.2024.145341), [다른 Nb/O](https://doi.org/10.1002/adsu.202500041), [Mo/O](https://doi.org/10.1002/smll.202501901), [In₂O₃](https://doi.org/10.1002/adfm.202313308), [Ga₂O₃](https://doi.org/10.1016/j.cclet.2025.111952) | 산소 단독 또는 복합 첨가를 다룹니다. 이 가운데 무산소 짝이 보충자료에만 있을 가능성은 열어 두었습니다. |

원고는 ‘최초’ 대신 **조성 대조의 구체적인 설계**를 기여로 내세우는 것이 안전합니다. 예를 들어 “We quantified the change in equilibrium reaction driving force on replacing S with O at fixed Li, P, Cl and added-element content, separately for two electrode compositions.”라고 쓰면 됩니다.

### Q8. 한 번만 추가 계산할 수 있다면?

**산소가 있는 Al 조성 Li₁₈P₄S₁₇Cl₄Al₂O₃의 지정한 결정 배치 한 개를 먼저 이완하고, 현재 자료와 호환되는 같은 에너지 기준에서 평형 상 대비 높이 hX를 구하는 것**을 권합니다. 두 전극에서 모두 한쪽 임계값이 가장 낮고, 처음부터 O가 Li₃PO₄로 배분되지 않는 사례입니다. 계산 전에 배치와 기준을 정해야 합니다.

이유는 간단합니다. 무산소 높이 hM ≥ 0이고 후보 상·전극 에너지가 고정되어 있다면, hM이 커질수록 무산소 반응 에너지는 더 낮아지거나 유지됩니다. 따라서 ΔO(hX,hM) ≥ ΔO(hX,0)입니다. X의 **절대 높이**가 양극 102.54, Li 45.31 meV/전해질 원자보다 각각 낮으면 해당 부호를 보장합니다. 둘 다 보려면 작은 쪽인 **45.31 meV/전해질 원자**보다 오차 여유를 두고 낮아야 합니다. 3 O/48원자로 환산했습니다. [29쌍 경계 검산](out/height_bound.json)

충족하지 못해도 반전으로 판정할 수 없습니다. 다음 최소 대조는 같은 구조 계열에서 O를 S로 되돌린 **Li₁₈P₄S₂₀Cl₄Al₂**입니다. 두 결정의 높이를 양쪽에 따로 넣고 혼합비를 각각 다시 최적화하세요. 새 상 때문에 평형 껍질이 바뀌거나 에너지 기준이 맞지 않으면 위 수치 한계를 그대로 쓰지 마세요. 한 쌍의 판단은 다른 28쌍으로 일반화할 수 없습니다.

### Q9. 그 밖에 남은 P0/P1

추가 차단 사유는 위에 모두 기재했습니다. **기존 다섯 수는 남기고 A의 부호, D의 원인, §3d의 무조건적 한계부터 고치세요.** G2 보완 시점과 기초값·교란값에서의 양극 참여 범위를 기록하면, 저장된 조성별 열역학 대조를 그 범위 안에서 방어할 수 있습니다.

## 원고에 넣을 수 있는 대체 문장

아래 문구는 표와 함께 쓰는 안입니다. 각 항을 따로 인용한다면 평형 상과 분모에 대한 공통 전제도 함께 옮기세요.

**Common definition.** We represented each bulk composition by its equilibrium phase assemblage in the 2026-09-28 Materials Project snapshot. We defined reaction driving force as the magnitude of the most negative reaction energy over mixing ratios, using the separate equilibrium assemblages as the reference.

**A.** In all 29 prespecified oxide pairs, replacing S with O at fixed Li, P, Cl and added-element content reduced the calculated reaction driving force against both Li₀.₅NiO₂ and Li metal. The decreases corresponded to approximately 2–10% and 2–19% of the respective undoped reference magnitudes. The seven previously examined pairs showed the same direction.

**B.** In all 36 oxygen-free pairs, the composition obtained by removing P and balancing Li gave a smaller driving force than its Li-removal counterpart at both electrodes. A post hoc metal-free control reproducing the formal exchange of n P for 5n Li gave differences of similar magnitude.

**C.** For all 29 pairs, the oxygen contrast retained its sign at each of eight potentials between 2.50 and 4.25 V vs Li/Li⁺ in the Li-open LiNiO₂ calculation, which includes self-decomposition. In separate closed-system calculations, r²SCAN reproduced the sign at both electrodes for all 25 pairs meeting the phase-coverage criterion.

**D.** Under the original composition assignments, 15 of 36 oxygen-containing compositions had a smaller nominal driving force than the undoped reference at both electrodes. In a post hoc sensitivity analysis, this count was 36 with P removal throughout and 5 with Li removal throughout.

**E.** In an exploratory equilibrium calculation for the electrolyte alone, the potentials at which equilibrium Li content first fell below the nominal value agreed within the 2 mV comparison criterion for 32 of 36 pairs under the original assignments. Nine pairs had no finite potential interval retaining the nominal Li content. A current-based experimental onset can differ from this thermodynamic boundary.

---

검산 파일의 읽는 순서는 [README](README.md)에 있습니다. 요청서의 계산을 재현한 것과 추가 민감도 분석은 구별했습니다. 논문의 그림과 PDF는 재배포하지 않습니다.
