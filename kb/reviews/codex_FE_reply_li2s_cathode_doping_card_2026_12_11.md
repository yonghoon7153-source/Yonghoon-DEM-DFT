---
title: "FE 회신 (Codex · 눈가림 독립) — Li₂S 양극 도핑 카드 (개정 2 + amend1) 및 0단계 코드 (9679adb0f) 반박 · NO-GO (P0 4 · P1 2)"
date: 2026-12-11
updated: 2026-12-11
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, codex, reply, letter]
letter: FE
track: li2s-cathode-doping
channel: codex
kind: reply
status: 회신 수령 2026-12-11 (Codex 눈가림 독립 · NO-GO · P0 4 · P1 2 · 반례 12/12 우리 재현 일치 · 두 곳 처분표 claude_FE_reconcile_li2s_cathode_doping_card_2026_12_11.md)
confidence: high
verificationStatus: unverified
explored: true
authoredBy: external
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/agy_FE_prompt_li2s_cathode_doping_card_2026_12_08.md`

> Codex 독립 회신 원문 (`Codex_FE_9679adb0f.zip` sha256 `ee33870b693c49dfbb545fc7a755d4c2f4a44226f22c0c6d860ffa883c69d3a3` 안의 `Codex_FE_review.md` 그대로 · 기준 커밋 `9679adb0f` · 기존 agy FE 회신/조정 파일 미열람 · 생산 계산 0건).
> 첨부 재현 자료는 `kb/reviews/codex_FE_evidence_2026_12_11/` (`probe_results.json` · `verification.json` · `mutation_outcomes.json` · `review_probes.py.txt` · `SHA256SUMS` 4/4 OK) 에 보관했고, 12건 독립 반례 모두 우리 환경(`/tmp/venv_agy_theta`, Python 3.12 + numpy/scipy/ase)에서 `9679adb0f` 기준으로 100% 동일하게 재현됨을 확인했다.

---

# FE 독립 회신 · 결정 Li₂S 양극 도핑 스크리닝

**0단계 생산 실행 NO-GO.** 개정 2의 공공 하나 방출 정의, Cu/I 결함쌍 처리, 공공 없는 셀의 undefined, 기준 배치 대칭 열거는 살릴 수 있다. 실행 보류의 직접 근거는 Zr 배치 비교 전체와 앞방향 힘 자료 전부를 지운 합성 입력이 실제 판독기에서 G0를 통과했고, Se 대조에 대한 결정과 G4 없이도 다음 단계 명단이 나왔다는 점이다.

기준은 `agy/evac-2026-12-09`의 `9679adb0f0935b9a6d21392432799cd487720d83`이다. 원안은 FE 영어 요청서의 개정 1, 현행은 같은 커밋의 개정 2, 활성 결정 두 개, 미봉인 manifest 및 코드다. FE 회신·조정 파일은 열지 않았다. 지정 프롬프트 앞머리와 현행 카드에는 선행 리뷰의 결론 요약 또는 수정 이력을 알리는 문구가 있어 결과 존재까지 완전히 눈가림되지는 않았다. 아래 판정의 근거는 이 커밋의 파일과 독립 시험이다. 생산 UMA·QE·MD, MP 실조회는 수행하지 않았다. [카드](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json#L57) · [본 비준](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/db/governance/decisions.json#L17029) · [D01–D16 비준](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/db/governance/decisions.json#L17447)

## 직접 확인한 결함

**P0-1 · G0가 정해진 표본과 단위를 검사하지 않는다.** Cu/I 에너지 묶음만 남기고 Zr 묶음을 전부 뺐다. 힘은 역방향 한 구조만 남겼고 Cu/I의 DFT 에너지 단위를 eV/atom으로 바꿨다. 세 결손이 함께 있어도 여섯 기준을 종합한 `pass=True`가 나왔다. 비준 D07은 앞방향 11, 역방향 8이다. 계획의 구조·상태·역할·방향·기하 해시·국소 원자·양쪽 단위를 대조해야 한다. 한 기하가 C*와 방출 등 두 역할을 정당하게 겸할 때의 중복 계산 및 통계 분모도 입력 전에 정한다. [에너지·힘 게이트](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/doping/li2s_screen.py#L943) · [G0 종합](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/doping/li2s_screen.py#L1046) · [계획 표본](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json#L615)

**P0-2 · 봉인 영수증과 비준 내용이 갈라질 수 있다.** 현재 파일의 D01–D16 선택값은 독립적으로 대조했고 모두 비준과 일치한다. 그러나 임시 사본에 D13 누락, D07의 다른 허용 선택지, 실행 상수와 다른 G0 문턱을 같이 넣어도 `seal_manifest`와 `verify_sealed`가 모두 성공했다. 코드는 현재 있는 결정만 순회하고 본 결정의 active 여부만 보며, 계산에 모듈의 THRESH를 쓴다. 개정 결정의 전체 키와 값, 단위·문턱, 코드와 열거 목록의 식별자를 실제 실행 입력과 대조한다. D11도 같이 고친다. 합성 ±3% 부피점을 `b0-fit`에 주면 rc=0으로 비준된 ±6%를 기록했다. 입력 V를 봉인된 host 부피와 비교해야 한다. [봉인 검증](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/doping/li2s_screen.py#L479) · [실행 문턱](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/doping/li2s_screen.py#L959) · [B₀ 기록](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/doping/li2s_screen.py#L2020)

**P0-3 · 다른 구조와 불완전한 경로가 최저 상태로 들어간다.** Zr와 공공을 고정하고 보통 Li와 S의 좌표를 맞바꾸면 이동 원자 둘이 기록되는데도 `reconstructed=False`이고 에너지는 ok다. 같은 orbit ID를 두 번 주면 C*와 차점이 같은 ID가 된다. 단일 봉우리의 합성 에너지 배열은 영상 좌표가 아예 없어도 구경꾼 변위 null, 탈출 장벽 ok를 준다. 원소별 점유, 예상 배치/홉 ID 전수와 종결 상태, 끝점 원자 대응, 모든 영상 좌표·움직이는 원자를 검사한다. 누락과 명시적으로 재구성되어 제외된 배치를 구분한다. QE에서도 Zr 8c의 공공을 세 개 대신 하나만 둔 다른 조성이 짝수 전자 검사를 통과해 SCF 입력이 써졌다. 생산 진입점에서 봉인한 조성·궤도에 묶는다. [자리 판정](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/doping/li2s_screen.py#L597) · [C* 선정](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/doping/li2s_screen.py#L725) · [경로 판독](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/doping/li2s_screen.py#L804) · [QE 중성 입력](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/sei/build_neb_inputs.py#L1041)

**P0-4 · 끝나지 않은 전자 계산도 G1의 입력값을 낸다.** JOB DONE이 없고 k점 밴드 블록 하나만 있는 합성 출력을 SCF/NSCF로 넘기면 `gap_record`가 ok를 준다. 두 입력의 역할, 같은 구조·밀도 계보, 완결 세그먼트, 실제 k격자와 대칭 축약 후 출력 예정 k블록·밴드 수를 대조한다. 같은 계열의 끝점 문제도 재현했다. 앞 실행의 JOB DONE 뒤에 두 번째 relax의 미완결 좌표 블록을 붙이면 `relaxed_rows`가 그 좌표를 넘긴다. 마지막 실행 안에서 수렴과 좌표 블록 종료를 함께 확인한다. [E4](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/doping/li2s_screen.py#L886) · [단축된 밴드 블록](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/sei/extract_gap.py#L131) · [완료 좌표](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/sei/build_neb_inputs.py#L1010)

**P1 · 동일한 3³ 배치가 4³에서 다른 물리적 배치로 갈라진다.** Zr 8c의 공공 (1,2,4)와 (12,15,21)는 같은 3³ orbit이다. D12=vector로 실제 embed를 호출하면 서로 다른 4³ orbit `V001.003.009`, `V001.003.005`가 된다. 공공쌍 거리 제곱의 정렬 목록도 각각 [32,32,32]와 [8,24,32]로 다르다. 단위는 (a/4)²이다. 주기경계 동률을 결함군 전체에서 처리하고 같은 orbit의 모든 입력 표현이 같은 큰 셀 orbit을 주는지 검증한다. 비동등한 연장이 여럿이면 대표 선택 근거와 비교의 조건을 고정한다. D13=both에서도 탈출 경로만 undefined이면, 유효한 먼 KRA 차이를 검사하지 않고 `far_KRA=None, redo=[]`를 낸다. 먼 KRA와 탈출 대비를 독립 계산한다. [큰 셀 이식](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/doping/li2s_orbits.py#L600) · [G4](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/doping/li2s_screen.py#L1123)

**P1 · 사용자 결정과 4³ 재검 전에도 다음 단계 후보가 출력된다.** 실제 readout CLI에 합성 Se 층 3, G4·사용자 결정 없음, 후보 한 종만 주자 rc=0으로 `user_decision_required`와 비어 있지 않은 `stage2`가 함께 나왔다. 자료가 부족한 상태에도 후속 제출 목록을 읽을 수 있다. G3/G4 재계산·면제와 사용자 결정이 필요한 경우에는 필요한 근거가 올 때까지 실행 가능한 명단을 비우고, 후보별 잠정 진단만 출력한다. G1 역시 한 기준만 넓어진 경우 일반 결과 파일의 `proceed` 문자열을 사용자 결정 기록에 연결한다. [결정 경로](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/doping/li2s_screen.py#L1088) · [순위 출력](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/doping/li2s_screen.py#L1234) · [실제 CLI](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/doping/li2s_screen.py#L2030)

## 영어 요청서 Q1–Q10 판정

심각도는 원 요청서의 기준을 따른다. P0는 양이나 비교 자체의 식별 문제, P1은 판정 편향·오독 위험, P2는 명료성·견고성이다. OK/P2는 해당 설계를 유지한다는 뜻이다.

| 질문 | 원안 | 개정 2 + amend1 + 코드 | 근거 및 처분 |
|---|---|---|---|
| Q1 · E2/E3 | ill-posed · P0 | change · P0 | Cu/I는 Cu–I orbit을 고정하고 공공 하나를 이동한다. Zr은 C*의 각 공공을 하나씩 풀고 나머지 결함을 고정한 배치 중 최저 에너지를 선택한다. 각 방출 자리 동률 규칙, Cu/I의 근처 합집합, 첫→둘째 껍질 중 최소 방향성 탈출 장벽은 적절하다. 8c 첫 껍질 내부에는 허용한 최근접 변이 없다. 원안의 무제약 최소−전 공공 외부 최소는 포함관계상 양수가 될 수 없어 부호만으로 결합을 검증할 수 없다. 개정 2는 설계 부분 해제. 실제 자리·홉·후보 완전성은 P0-3이 남는다. |
| Q2 · 먼 경로 | change · P1 | change · P1 | 같은 도핑 셀에서 결함을 최대한 피해 정한 내부 비교 경로로 쓸 수 있다. 단일 3³ 셀과 Zr 한 건의 4³ 검사는 벌크·희석 극한이나 전 후보의 수렴을 입증하지 않는다. 개정판이 먼 KRA와 탈출 대비를 모두 G4에 넣은 것은 옳다. 이식 불변성과 D13 독립 판정을 고친다. E_eff는 비대칭 먼 홉의 방향성 장벽과 다를 수 있는 후보 정렬 점수다. |
| Q3 · 공공 없는 Se/Cu | OK · P2 | OK · P2, 해제 | Se_S와 Cu_Li의 E2/E3는 undefined가 맞다. 공공을 빌리거나 Frenkel 쌍을 만들면 조성과 동반 결함 또는 운반체 생성 조건이 달라진다. 무도핑 셀의 장벽을 0으로 놓아 빼는 것도 성립하지 않는다. |
| Q4 · E1/G2 | ill-posed · P0 | change · P1, 주장 범위 조건부 | 원안은 공존상 하나를 유일하게 정하지 못한다. 개정판의 고정 후보상 집합·원자수지·비음수 LP·묶음당 단위는 적절하다. Cu/I에서는 쌍당, 두 Zr 상태는 같은 조성이므로 같은 기준을 쓰면 E1_raw의 차에서 저장상이 소거된다. 다만 G0 DFT는 UMA가 고른 분해상만 계산한다. 후보 제한으로 분해 에너지 최소는 같거나 높아지고, 도핑 셀에서 그것을 빼는 제한 E1은 독립 DFT hull 값 이하가 된다. 합격 문구를 ‘고정한 분해 반응에 대한 방법 간 일치’로 한정하면 현재 6잡 상한을 지킬 수 있다. DFT hull 검증을 유지하려면 독립 DFT 경쟁상 검사가 필요하다. 773 K·공통 x_ref 층은 선별 표지이며 실험 고용도 경계가 아니다. |
| Q5 · G0 | change · P0 | change · P0 | 원안의 원자당 MAE는 결함 묶음 오차를 희석하고, 한 Zr 경로는 Cu/I를 시험하지 않는다. 개정판의 셀당 에너지, 전역·국소 힘, Zr 자리 순서, E2 절댓값·부호, E1·두 탈출 경로는 유지한다. P0-1의 11+8 역할·단위 검사가 필요하다. 각 UMA–DFT 수직 힘 비교는 좌표와 셀을 동일하게 묶고, 각 방법 고유 격자에서 따로 이완한 결과와 구별한다. G0는 검사한 기준 화학·경로의 적격성으로 제한한다. |
| Q6 · G1 | change · P1 | change · P1 | 원안의 문헌 방향 하나에 의한 자동 종결은 지나치다. 이온은 기록, 전자 두 기준 모두 확대면 종결, 하나만 확대면 사용자 결정, 나머지 유효 결과는 통과라는 개정 규칙은 PBE 선별 정책으로 수용한다. 결측이면 보류하며, 문턱 안은 실험 재현의 증거가 아니다. Zr 두 자리의 에너지를 수치상 구분하지 못하고 E4 방향이 다르면 사전 선언한 판정 불가/사용자 결정으로 보낸다. |
| Q7 · E4 | change · P1 | change · P0(판독), P1(해석) | 고정점유 PBE 고유값으로 정의한 Δgap은 같은 방법 안의 전자구조 지표다. 전자전도도는 운반체 수·이동도에도 의존한다. 두 상태의 띠끝 궤도 성분이 다르면 +U·하이브리드에서 Δgap 부호 유지, 특히 ‘넓어짐 강화’를 보장할 수 없다. PBE 전용 중단 정책으로 제한하면 HSE를 일괄 요구할 이유가 없다. +U 해석을 쓰려면 궤도·U·출처를 해당 결과 전에 고정한다. 단계 0의 필수 수정은 P0-4다. |
| Q8 · 고정 셀 | change · P1 | change · P1 | 각 방법 고유 격자의 고정변형 E1_raw는 정의된다. 원안의 응력 부호만으로 완화량과 전단을 알 수 없다. 개정판의 P, 편차응력, 원시값과 보정값 병기는 유지한다. −P²V/(2B)는 작은 등방 변형에서 host B를 빌린 근사다. 전단 완화·상변화까지 보정한 에너지로 읽지 않는다. 실제 D11 부피점과 G3 표지 뒤 큰 셀 재검을 판정에 연결한다. |
| Q9 · 열거·봉인·문 연동 | change · P0 | change · P0 | 3³ 기준 열거 수는 확인됐다. Cu/I 105, Zr 8c 전수 1,248, Zr 4b 지정 문법 846/전수 7,471, Se 1이다. 개수만으로 실제 투입·회수 집합이나 4³ 이식이 증명되지는 않는다. 계획 ID 목록 ↔ 실행 구조·조성 ↔ 끝점·경로 ↔ 판독 역할을 연결하고, 중복·누락·이종 교환·부분 출력·G4 보류 반례를 추가한다. |
| Q10 · 결과 후 재량 | change · P0 | change · P0 | E3 허용오차, G1 문턱, 공통 x_ref와 G2 식, K=5, 동점 묶기, D01–D16에는 비준값이 있다. 이것들을 다시 정할 필요는 없다. 봉인이 그 값과 실행기를 대조해야 한다. SW·체크포인트·PP·MP·host·B₀ 실제값은 미입력이고 `manifest-check`는 rc=2였다. 장비 이름보다 산출에 관여한 버전·정밀도와 실제 파일 신원이 중요하다. 단계 1·2 비용 상한은 카드대로 해당 단계 전에 별도 개정한다. |

E1 및 E4의 해석 근거. [E1 식과 단계 0 비교](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json#L58) · [분해 후보 제한](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/doping/li2s_screen.py#L690) · [LP](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/cascade/dissolution_energy.py#L255) · [Materials Project 상평형 방법](https://docs.materialsproject.org/methodology/materials-methodology/thermodynamic-stability/phase-diagrams-pds) · [Materials Project 전자구조 방법](https://docs.materialsproject.org/methodology/materials-methodology/electronic-structure)

## 실행 검증과 재현 범위

- 로컬 CPU에서 핀의 배포 소스로 orbit 37/37, screen 96/96, dissolution 34/34, QE 입력 생성기 126/126, 변이 하네스 18/18을 재현했다. repo 경로는 `tools/cascade/dissolution_energy.py` 및 `tools/sei/build_neb_inputs.py`가 맞다. 요청서에 적힌 같은 이름의 `tools/doping/` 두 경로에는 파일이 없다.
- 등록된 변이 147개를 격리된 복사본에서 병렬 실행했다. 원본 하네스의 치환식, 도구별 selftest와 빨강 판독기를 그대로 호출했다. 147개 모두 빨강이고 18개는 예외 종료를 하네스가 검출로 센 경우다. 독립 반례 12개는 이 변이의 대상 밖에서 현재 구현의 반환값을 재현한다.
- `review_probes.py`를 핀 저장소 루트에서 실행하면 `probe_results.json`과 대조할 수 있다. 스크립트의 수치·Mg 이름은 전부 시험용이다. MP 실조회, 실제 PP, 모델 체크포인트와 현장 계산 환경의 동작은 검증 범위 밖이다. 미봉인 manifest 실제 SHA-256은 `86c476218bed2b5f97fec670ab543b392e7046256f7c339d2a987944c3dd6e8e`. 카드 해시는 manifest와 일치한다.

## 재승인 최소조건

1. **비준·봉인.** 활성 결정 두 건과 D01–D16 전체, 실제 임계값·단위·코드와 열거 목록을 일치시킨다. 비어 있는 기계·과학 입력과 검증 가능한 PP·체크포인트·MP 식별자를 채우고, 실제 E(V) 7점을 D11의 host 기준 부피와 대조한다. 의도된 host/EOS 준비 자료가 확보된 뒤 생산 manifest를 봉인한다.
2. **계산 대상과 판독.** 한 합성 정상 경로와 위의 실패 경로를 생산 CLI로 검증한다. 특히 궤도·조성·자리 재구성, 같은 셀·구조의 11+8 역할과 단위, NEB 영상·끝점, SCF/NSCF 완결성을 강제한다. 과학적으로 정당한 역할 공유는 기록하고 누락을 같은 역할로 세지 않는다.
3. **결과 전에 의미 확정.** 제한상 DFT E1의 명칭, 낮은 Zr 자리를 구분 못 하는 경우, PBE G1의 주장 범위를 고정한다. 기존 데이터로 고칠 수 있는 문제라서 이 조건 자체가 새 대규모 계산을 요구하지 않는다.
4. **단계 권한.** G4 두 비교와 이식 검사, G3 재검, Se/사용자 보류가 해제될 때만 실행 가능한 순위를 낸다. 후속 구현을 단계 0 이후로 미룬다면 우선 명단 출력 경로를 닫고, G4 이식·판정 규칙 자체는 결과 전에 고정한다.

**최종 판정 · NO-GO — 현 핀으로 생산 0단계 발사 보류.**
