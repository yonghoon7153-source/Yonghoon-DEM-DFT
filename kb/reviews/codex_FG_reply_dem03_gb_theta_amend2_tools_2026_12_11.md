---
title: "FG 회신 (Codex · 독립) — DEM 요청문 03 θ 개정 2·3 도구 (CSL 쌍결정 · UMA 훑기 · V3b · 실행기 · 9679adb0f) 반박 · NO-GO (V1 선행 해제 조건 명시)"
date: 2026-12-11
updated: 2026-12-11
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, codex, reply, letter]
letter: FG
track: wad
channel: codex
kind: reply
status: 회신 수령 2026-12-11 (Codex 독립 · NO-GO · V1 은 입력 17개 + 단일 체크포인트 SHA 고정 시 먼저 GO 전환 가능 · sweep/V3b/감시기 P0 수정 필수 · 처분표 claude_FG_reconcile_dem03_gb_theta_amend2_tools_2026_12_11.md)
confidence: high
verificationStatus: unverified
explored: true
authoredBy: external
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/agy_FG_prompt_dem03_gb_theta_amend2_tools_2026_12_09.md`

> Codex 독립 회신 원문 (`Codex_FG_9679adb0f.zip` sha256 `5e584a7b84aff42fa04ec8f36d1366c172c6cebc1c38346dc5182343d8424a6b` 안의 `Codex_FG_review.md` 그대로 · 기준 커밋 `9679adb0f` · `gb_theta_uma.py` `b9a07dce…` · `gb_csl_bicrystal.py` `e7c6dd51…` · 생산 계산/제출 0건).
> 첨부 재현 자료는 `kb/reviews/codex_FG_evidence_2026_12_11/` (`evidence.json` · `recount_summary.csv` · `fg_coupling.py.txt` · `SHA256SUMS` 3/3 OK) 에 보관했고, 소스/원자료 12건 SHA-256 일치 · `recount_summary.csv` 바이트 일치 · `fg_coupling.py` 3/3 반례를 우리 환경(`/tmp/venv_agy_theta`)에서 100% 동일 재현했다.

---

# Codex 독립 리뷰 FG · 고각 입계 θ 도구

**현 배포본 NO-GO. V1 단독 수집과 sweep 모두 현재 상태로는 ibb에 제출 보류.** V1은 기준 입력과 실제 로드하는 모델만 외부에서 고정해도 새 폴더에서 먼저 열 수 있다. sweep에는 별도 수정이 필요하다. θ 생산 계산, QE 실행, 클러스터 제출은 하지 않았다.

검토 핀은 `agy/evac-2026-12-09@9679adb0f0935b9a6d21392432799cd487720d83`이다. 지정된 영어 요청, 원 카드와 개정 1–3, 개정 3 결정, 코드, 구조 자료를 직접 대조했다. 다른 FG 회신은 열지 않았다. 아래 ‘재현’은 구조 재생성 또는 별도 임시 폴더에서 합성 입력·출력으로 실제 함수를 호출한 결과다. 운영 중 일어난 사건을 뜻하지 않는다. P0는 해당 결과 또는 제출 승인을 막는 결함, P1은 과학적 해석이나 후속 판정에 필요한 조건이다. [요청서](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/kb/reviews/agy_FG_prompt_dem03_gb_theta_amend2_tools_2026_12_09.md) · [원 카드와 개정](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json)

## 실행과 재현

| 검사 | 결과 |
|---|---|
| 구조 생성기 자가시험 | 138/138 |
| θ 드라이버 자가시험 | 187/187 |
| 단일 GPU 제출 스크립트 모의시험 | 93/93 |
| 감시기 자가시험 | 68/68 |
| 선택 변이 | 생성기 4/4, θ 드라이버 8/8 검출. 전체 변이 세트에 대한 주장은 하지 않는다. |
| 구조만 재열거 | 후보별·끝면별·면별 CSV 세 개 모두 핀의 원본과 바이트 일치 |

다음 수는 에너지를 사용하지 않은 **생성 직후**의 수다. 오른쪽 두 열은 개정 3의 입계 번호 순서다. 실제 이완 이후의 생존 수는 아직 없다.

| 면 | ref 후보 | δ=0에서 기하적으로 열림 ① / ② | 그중 전체 셀 V3 구조 검사 통과 ① / ② |
|---|---:|---:|---:|
| Σ3 (111) | 425 | 381 / 381 | 359 / 359 |
| Σ3 (112) | 62 | 0 / 0 | 0 / 0 |
| Σ5 (210) | 12 | 0 / 0 | 0 / 0 |
| Σ1 (110) | 300 | 122 / 122 | 102 / 102 |
| Σ1 (100) | 608 | 416 / 416 | 332 / 332 |

다섯 면 모두 rot 후보는 0이다. Σ3 (112)의 62개와 Σ5 (210)의 12개는 δ를 +1.5 Å로 벌리면 두 입계 모두 기하적으로 분리된다. 이 사실은 사전등록된 δ=0 조건을 바꿀 근거로 쓰지 않았다. [원본 구조 집계](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/db/raw/dem_req03_gb_theta_checks_2026_12_09_amend2/counts_summary.csv)

## FG §6 문항별 판정

**Q1 · change · P0 — 면 사이에 비교할 양의 영점.** 두 입계에 대한 초과에너지를 2A로 나누면 두 입계 평균이 되며, 열 수 있는 집합에서 ①·② 대표를 따로 골라도 수학적 모순은 없다. 단, 각 결과에는 대표 SID가 붙어야 한다. `choose`는 각 면 안의 최저 후보를 빼서 `sigma_bar_rel_J_m2`를 만든다. 각 면의 최저가 정의상 같은 영점이 되므로 이 열로 면 간 입계 형성에너지나 각도 효과를 비교할 수 없다. 같은 조성·넓이·원자 수의 면 내 순위와 V3b 차이에는 문제가 없다. **최소 수정**은 산출량을 ‘각 면 최저 대비 차이’로 한정해 카드·수출표에 명시하는 것. 면 간 평균 초과에너지가 정말 필요할 때만 동일 방법·조성·적절한 탄성 기준의 벌크 항을 결과 전에 정의한다. [순위 산식](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L588) · [입계 에너지의 벌크 참조 정의](https://pubs.acs.org/doi/10.1021/acsmaterialsau.3c00064)

**Q2 · OK · P1 — 두 시점 모두에서 열리는 상태만 사용.** ‘만든 끝면을 보존하며 평면으로 분리하는 절차’라면 δ=0 및 이완 뒤의 틈을 모두 검사하는 조건이 적절하다. (112)와 (210)의 결과 표기는 ‘이 규약에서 분리 가능한 대표 없음’이다. 파괴가 불가능하다거나 분리일이 0이라는 뜻은 없다. 후에 이완 상태만을 대상으로 삼고 싶다면 다른 질문으로 등록하면 된다. [구조 판정](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L629) · [개정 3](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json)

**Q3 · change · P0 — 평행이동 불변성 검사를 실제 승인 조건으로.** 입계의 실제 틈 중심을 셀 경계로 옮기고 Cartesian 좌표를 유지한 채 c를 늘리는 기하는 맞다. (111)의 한 후보는 두 틈이 모두 약 0.151 Å인데 ②를 가로지르는 P–S 접촉이 둘이었고, 개방 뒤 둘 다 사라졌다. 틈은 보존할 결합과 비대칭 쌍극자를 보증하지 않는다. 합성 시험에서는 불변성 문턱 초과 뒤에도 분리 결과가 채워졌다. **최소 수정**은 실패 시 그 사본의 값·V3 인계를 보류하고, 결합 및 적용 대상 쌍극자 검사를 실제 넘기는 셀에서 확인하는 것. [좌표 이동](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_csl_bicrystal.py#L649) · [개방과 검사 실패 처리](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L1104)

**Q4 · change · P0 — 개정 3의 얇은 셀 대체 규칙은 작동하고, 최종 인계에 구멍이 있다.** 진짜 LPSCl 조성의 얇은 상태에서 전체 셀 검사 `False`이면 다음 적격 순위로 넘어간다. 요청서 초안의 ‘표지만 붙인다’는 설명은 이 경로에서는 해소됐다. 다른 입계에서 원래 PS₄ 연결이 틀린 22개를 대상 입계만 보아 되살릴 이유가 없다. 반면 `pick_open`은 누락과 `None`을 허용하며, 두꺼운 셀의 명시적 실패도 최종 인계에 도달했다. **최소 수정**은 생산 입력에서 `ok is True`를 요구하고, 최종 선택 셀에도 같은 검사를 적용하는 것. 전부 탈락한 경우와 검사 미실시는 다른 상태로 기록한다. [얇은 셀의 대체](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L1084) · [미상값 처리](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L629) · [최종 인계](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L1270)

**Q5 · OK · P1 — 허용오차로 뽑은 세 대표의 뜻을 한정.** 고정된 에너지·SID 순서를 앞에서부터 읽고 이미 남긴 대표와만 비교하므로 A–B, B–C가 각각 동률이어도 A–C가 동률이 아니면 C를 남긴다. 같은 합성 예를 재현했다. 이는 에너지 간격으로 중복을 줄이는 규칙이며 구조 대칭의 증거는 아니다. 서로 다른 실제 끝면도 제외될 수 있다. 셋 미만이면 사전규칙대로 판정 불가로 남긴다. 선별 누락 자체를 검출하는 문제는 Q8이다. [끝면별 선별](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L604)

**Q6 · change · P0 — 근접 범위와 두께 시험의 정의는 쓸 수 있으나 승격 경로가 부정확.** 입계별 적격 최저를 기준으로 범위를 잡고, 대표가 같으면 두꺼운 셀 하나를 쓰되 주 셀은 입계별로 고르는 규칙은 정합한다. c 재탐색을 생략한 결과는 선택한 간격에서의 두께 민감도다. 재현에서 ㉠ 두꺼운 셀의 V3 구조 검사 실패 후 그 셀이 `main`이 됐고 ㉡ 열린 셀 미수렴·두께 미판정에도 V3 입력은 준비 완료였으며 ㉢ 두꺼운 구조 파일의 c·틈 중심 등 메타데이터는 얇은 셀 값이었다. 두꺼운 대표로 바꿔도 근접 상태들의 범위는 얇은 셀에서 온다. **최소 수정**은 수렴·구조·평행이동을 통과한 실제 주 셀에서 메타데이터를 다시 만들고, 미판정과 얇은 셀 참고 범위를 따로 표시하는 것. [두께 미판정](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L1175) · [주 셀 변경](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L1204) · [구조 출력](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L1247)

**Q7 · change · P2 — ‘상한’의 대상을 바로잡으면 기록용으로 충분.** 이산 이동의 최소는 같은 *다대일 최근접 거리 목적함수*를 모든 연속 이동에서 최적화한 값의 상한이다. 일대일 구조 대응의 상한으로 해석할 수는 없다. 실제 1,407개 전부에서 기록된 최선 대응이 비일대일이었다. 원자 두 개를 일대일로 배정할 수 없는 예도 확인했다. `H_TIE` 단일연결은 사슬로 길어질 수 있지만 고정된 벌크의 최대 묶음 폭은 0.0030035 Å라 이번 열거에는 영향이 없다. 거리의 정의와 `bijective`를 함께 보존하고 등가 판정에 쓰지 않으면 된다. 실행 키의 번호는 ① 중앙, ② 가장자리로 통일되어 있다. [대응 탐색](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_csl_bicrystal.py#L746) · [입계 식별자](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_csl_bicrystal.py#L129)

**Q8 · change · P0 — 봉인 파일이 유효해도 대상이 바뀔 수 있다.** `rot` 거부(rc 2), 잘못 선언한 벌크 해시 거부(rc 8), 현 핀의 개방 거리 일치, 공유 D3·SCF 입력 생성 경로를 확인했다. 다음은 합성 반례로 분리해 확인했다.

- **후보**. 파일 자체의 해시와 벌크 해시 표기가 맞으면, 잘못된 면 이름·두 배 넓이·일부 재구성 불가인 모형도 preflight를 통과했다. 문자열 `"false"`도 참처럼 소비된다. 고정 벌크에서 만든 신뢰 후보의 외부 해시, 면·넓이·조성·알갱이 재구성, 불리언 타입을 대조한다. [후보 판독](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L755) · [재구성 뒤 preflight](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L883)
- **대표와 출력**. 실제 적격 최저를 `choice.ranked`에서 빼면 저장된 순위로만 재계산해 누락을 놓친다. 같은 원자 수의 완결 출력 두 개를 서로 바꾸면 V3b 합격 여부가 뒤집혔다. 한 태그를 세 번 나열하고 실제 출력 하나만 둬도 통과했다. 적격 얇은 상태 전체에서 순위를 다시 만들고 서로 다른 끝면·SID·태그 세 개와 각 실행의 입력/출력 지문을 검증한다. [재선별](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L1337) · [출력 판정](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L1483)
- **R0와 R1**. 개별 STEP이 3 GPU에서 한도 초과로 적혔는데 4 GPU 성공 요약을 붙이면 R0가 받아들였다. 또 실제 `v3b-prepare`가 생성한 `mode=v3b-scf` 폴더에서 실패를 만들자 공용 R1은 relax 전용이라 거부했다. 각 STEP의 GPU 수·결과·최댓값과 요약을 대조하고, SCF 전용 재시도 경로를 시험하거나 ‘재시도 미지원·판정 불가’로 명시한다. 이는 V3b 전 조건이다. [R0](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L1383) · [R1 위임](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L1506) · [공용 R1](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_rigid_separation.py#L1228)

**Q9 · change · P0 — 재개가 다른 실행의 상태를 사용하고 감시기가 다른 봉인의 판정을 표시.** 계산기를 바꾸고 같은 시작 구조로 재개하자 새 계산기 평가가 0회인데 이전 완료 결과가 반환됐다. 후보 해시는 검사하지만 모델·드라이버·설정·개정의 동일성은 캐시 사용 조건에 없다. 잘린 `rigid.jsonl`과 봉인 본문만 쓴 뒤 끊긴 경우는 자동 재개 불가도 재현했다. 금지된 V1 `RUN_DIR`도 거부 전에 기존 완료 표지를 지웠다. 현재 PID 조회는 같은 노드의 사전 점검이라 여러 노드의 동시 시작을 직렬화하지 않는다. **최소 수정**은 캐시를 읽기 전에 실행 지문과 폴더 소유를 확인하고, 거부 시 기존 표지를 보존하는 것. 복구를 구현하기 전에는 전용 새 폴더·단일 작성자만 허용해도 된다. [재개](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L842) · [실행 식별](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L898) · [러너](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/run_gb_theta_uma_ibb.sbatch#L48)

감시기에서는 다른 봉인을 가리키는 게이트 파일이 합격으로 표시됐다. 올바른 JSON의 들여쓰기만 바꾸자 개별 두 조건은 실패, 종합은 통과로 표시됐다. 정상 진행 표시에는 값을 보지 못했지만 자유 형식 예외 문구의 시험 문자열이 화면으로 복사됐다. 숫자가 실제로 누출됐다는 증거는 없다. JSON을 파싱해 현재 봉인의 SHA와 대조하고, 미결속은 ‘판정 미확인’, 오류는 허용된 상태 코드만 표시하도록 고친다. [로그 표시](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/watch_gb_theta_uma_ibb.sh#L80) · [판정 표시](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/watch_gb_theta_uma_ibb.sh#L89)

**Q10 · change · P1 — 결과 전에 고정할 것과 이후에 구현할 것을 구분.** V1의 15개 비교점과 중복 확인용 2개 입력은 면적·δ만 맞춰서는 부족하다. 한 원자의 좌표가 다른 두 세트가 각각 자체 입력 검사를 통과했고, 모의 판정기로 다른 구조의 기준 곡선과 비교해도 통과했다. 생산 판정기가 모의 봉인을 거부하는 대조시험도 통과했다. 문제는 모의 허용 옵션 자체가 아니라, 실제 UMA 봉인에서도 `inputs_sha256`를 DFT 입력과 비교하는 줄이 없다는 점이다. 또한 모델을 이름으로 로드한 뒤 찾은 체크포인트 둘을 목록으로 기록해도 통과한다. 실제 로더가 연 파일 하나의 SHA가 필요하다. [모델 로드](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/relax_uma_d3.py#L174) · [모델 기록](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L278) · [V1 입력 기록](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L431) · [V1 판정](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/tools/wad/gb_theta_uma.py#L453)

## 해제조건과 발사 순서

1. **V1 단독을 먼저 여는 조건.** 지정 커밋의 1단계 `manifest.json` 및 `SHA256SUMS`에 17개 입력을 대조하고 실제 로더가 사용하는 체크포인트 하나의 SHA와 코드 판을 고정한다. 전용 새 폴더에서 실행하며, 출력 SHA를 먼저 기록하고 판정기는 같은 입력 지문을 다시 확인한다. 구판 감시기를 쓰는 동안에는 그 화면을 합격 근거로 삼지 않는다. 기존 GPU 슬롯 사용 순서를 지킨다. 이 조건이면 V3b·V2 수정을 기다릴 필요 없이 V1 단독 수집 가능. [1단계 입력 정본](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/db/raw/dem_req03_gb_sep_010_398866/SHA256SUMS)
2. **sweep 전 조건.** 실제 후보를 고정 벌크에 결속하고, 후보표·계산기·설정·도구·적용 개정 지문이 같은 상태만 재사용한다. 동시 작성과 거부 시 기록 손실을 막는다. 얇은 대체→두께 판정→최종 인계 경로에서 미상·미수렴·불변성 실패가 준비 완료가 되지 않게 한다. 두께 미판정과 유효 후보 부재의 상태, 산출할 면 간/면 내 비교 범위를 데이터가 나오기 전에 고정한다.
3. **V3b와 최종 θ 판정 전 조건.** 전체 순위에서 나온 서로 다른 실행 세 건, 각 입출력, R0 증거, R1 실패 처리를 확인한다. V3b 대표 부족·V2 미구현·검증자료 부재의 표기는 ‘판정 불가’로 고정한다. 카드 §6·§9에 따라 탐색 자료 취득과 검증된 θ 주장을 구분한다. V1 실패 시 (112)·(210) 후속 sweep 중단, 별도 표지의 (111) DFT 경로는 보존한다. [카드](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f0935b9a6d21392432799cd487720d83/db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json)

**최종 판정 · NO-GO.** 이 검토는 고정 커밋의 도구 제출 여부를 판정했다. 실제 ibb 슬롯, GPU 및 캐시에 대한 현장 확인은 수행하지 않았다.
