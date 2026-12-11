---
title: "FF 회신 (Codex · 독립) — DEM 요청문 03 2단계 (Σ1 쌍정 이완 도구 · R0 · 실행기 · 개정 6 · 9679adb0f) 반박 · NO-GO (P0 5 · P1 1)"
date: 2026-12-11
updated: 2026-12-11
tags: [review, wad, dem, grain-boundary, lpscl, estimand-card, codex, reply, letter]
letter: FF
track: wad
channel: codex
kind: reply
status: 회신 수령 2026-12-11 (Codex 독립 · NO-GO · P0 5 · P1 1 · 111·110 신규 제출/자동 재개/DEM 전달 보류 · 가동 중 010 중단 근거 없음 · R0 네 탐침 재사용 가능 · 처분표 claude_FF_reconcile_dem03_gb_stage2_tools_2026_12_11.md)
confidence: high
verificationStatus: unverified
explored: true
authoredBy: external
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/agy_FF_prompt_dem03_gb_theta_stage2_tools_2026_12_08.md`

> Codex 독립 회신 원문 (`Codex_FF_9679adb0f.zip` sha256 `34a8748ac6d92d060d1f4f35c0e6768c937f457adf01ef25fd8f4e1d170cfed8` 안의 `Codex_FF_review.md` 그대로 · 기준 커밋 `9679adb0f` · 개정 6 반영 `gb_rigid_separation.py` `24c53715…` · `gb_relax_mutations.py` `5339e9d7…` · 2단계 과학 출력 미열람 · 클러스터 제출 없음).
> 첨부 재현 자료는 `kb/reviews/codex_FF_evidence_2026_12_11/` (`FF_evidence.json` · `ff_checks.py.txt` · `SHA256SUMS` 2/2 OK) 에 보관했고, 소스 5건 SHA-256 일치 및 `ff_checks.py` 전 항목(합성 반례 8건 + R0 원기록 4건 재검산)을 우리 환경(`/tmp/venv_agy_theta`)에서 100% 동일 재현했다.

---

# Codex 독립 회신 FF · Li₆PS₅Cl 입계 분리 일 2단계

**NO-GO — 다음 본 잡 제출·기존 폴더 자동 재개·DEM 전달을 보류한다.** 세 원본 입력의 봉인과 R0 장수 선택은 맞다. 재개가 실패를 성공으로 바꾸고, 판독이 최종 힘을 확인하지 못하거나 R4가 미결인 결과도 채택할 수 있다. 010은 사용자 제공 상태에서 이미 가동 중이다. 이 리뷰는 중단이나 전량 재계산을 요구하지 않는다. 원출력, 제출·종료 기록, 당시 실행 신원을 보존해 사후 대조하고, 확정할 수 없는 항목은 미검증으로 남긴다. 클러스터 접속·제출·2단계 과학 출력 열람 없이 진행했다.

## 기준과 재현 범위

기준은 `agy/evac-2026-12-09`의 `9679adb0f0935b9a6d21392432799cd487720d83`이다. 초안 `4b3000fb1`의 판독기 `15b24a97…`와 개정 6 이후 판독기 `24c5371540d3f298…`, 변이 도구 `5339e9d7e34442b9…`를 구별했다. 개정 6은 `7491dc21d`에 비준되었고 `719df9dfb`에서 R0가 채워졌다. 개정 3–6, 제출·관측 스크립트, 세 폴더의 실제 입력, 네 탐침 기록을 확인했다. [FF 요청서](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/kb/reviews/agy_FF_prompt_dem03_gb_theta_stage2_tools_2026_12_08.md) · [카드 개정 3–6](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json#L209-L280)

| R0 원기록 | 장수 | 단계 최댓값, GB/장 | 등록 문턱 23에 따른 판정 |
|---|---:|---:|---|
| 010 | 3 | 16.94 | 통과 |
| 111 | 3 | 16.62 | 통과 |
| 110 | 3 | 25.78 | 거부 |
| 110 | 4 | 19.76 | 통과 |

네 기록에서 각 STEP의 계산식, footer 최댓값, 입력 .in 해시, R0.txt의 탐침 지문을 다시 맞췄다. 세 현행 SHA256SUMS의 모든 항목도 대조했다. 봉인 목록 자체의 SHA-256 접두어는 010 `efee2118a967ad46`, 111 `42f4aa1e56ef222b`, 110 `8a90c7170420e9c8`이다. 현재 110의 3장 거부 기록을 살리는 것이 맞다. [원본 탐침 폴더](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/tree/9679adb0f/db/raw/dem_req03_gb_relax_r0probe_2026_12_09)

## 재현한 차단 사유

1. **P0 · 미결 결과의 DEM 전달.** 실제 판독기와 CSV 작성기에 합성 결과를 넣었다. c-scan 꼭짓점이 ±1% 밖이면 R4가 미결인데도 보정 열에 값과 `dem_input=yes`가 함께 나온다. stress 폴더를 생략하면 보정 전 열에서도 같은 일이 일어난다. 값이 전혀 없는 재판독은 예전 CSV를 그대로 남긴다. 기존 시험도 외삽일 때 `yes`를 기대한다. 필수 게이트를 모두 통과했을 때만 기계 전달을 허용하고, 나머지 경우에는 전달 대상이 없음을 반환해야 한다. 진단값은 JSON에 보존할 수 있다. 실패한 시도에서 이전 CSV가 해당 시도의 결과처럼 남지 않게 한다. [R4와 전달 열](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/tools/wad/gb_rigid_separation.py#L1987-L2013) · [CSV 작성](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/tools/wad/gb_rigid_separation.py#L2146-L2156) · [현행 시험](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/tools/wad/gb_rigid_separation.py#L3803-L3811)
2. **P0 · 마지막 힘 누락이 R2 통과로 바뀐다.** 두 이온 스텝 중 앞 스텝만 힘 문턱을 통과하는 합성 출력에서 마지막 스텝 원자 한 줄을 제거했다. BFGS와 최종 에너지의 정상 종료 표시는 그대로였고, 판독기는 앞 스텝 힘으로 R2를 통과시켰다. 마지막 이온 스텝에 대응하는 힘 블록 하나에서 원자 번호·개수·유한 성분을 확인하고, 부족하면 원래 이완과 c-scan 모두 보류한다. [힘 블록 선택](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/tools/wad/gb_rigid_separation.py#L1566-L1582) · [R2 사용](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/tools/wad/gb_rigid_separation.py#L1918-L1942)
3. **P0 · 종료코드와 출력 신원이 재개까지 보존되지 않는다.** 모의 MPI가 정상 모양의 stdout을 남기고 종료코드 7을 냈다. 첫 실행은 멈췄지만 재개 시 그 단계를 건너뛰고 전체 종료코드 0을 냈다. 별도로 같은 원자 수의 c−/c+ 출력을 교환했을 때도 판독기가 통과시켰고 꼭짓점의 변형 방향이 뒤집혔다. 점 교환만으로 꼭짓점의 에너지까지 달라졌다고 해석해서는 안 된다. 단계마다 입력·실행 PP·출력 SHA, 종료코드와 셀을 결속하고, 성공 기록이 일치할 때만 건너뛴다. 기존 출력에서 신원을 확보하지 못하면 자동 승격을 보류한다. c-scan을 만든 stress 출력과 읽을 때 준 stress 출력도 동일해야 한다. [재개](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/tools/wad/run_gb_relax_ibb.sbatch#L202-L224) · [c-scan 출처 기록](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/tools/wad/gb_rigid_separation.py#L1426-L1440) · [c-scan 판독](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/tools/wad/gb_rigid_separation.py#L1833-L1853)
4. **P0 · R0 판정이 원래 관측과 분리된다.** 단계에 `RESULT=넘음`이 남은 실제 110 탐침의 임시 사본에서 footer 숫자만 낮추자 `r0-fill`이 통과용 줄을 재봉인했다. 모의 실행에서는 GPU 표본과 SCF 반복이 모두 0이어도 통과했다. watcher는 단계 통과 수가 0인데 최종 통과를 함께 표시했다. STEP별 장수·실제 표본·진행·종료 상태를 검사하고 단계값과 최댓값을 재계산해 footer와 대조한다. 재봉인·판독·감시는 같은 결과를 소비해야 한다. 원본 네 탐침은 위 표대로 일관된다. [탐침 작성](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/tools/wad/run_gb_relax_ibb.sbatch#L169-L185) · [재봉인](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/tools/wad/gb_rigid_separation.py#L1482-L1543) · [감시](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/tools/electronic/watch_qe_chain_ibb.sh#L151-L172)
5. **P0 · 제출 또는 재개가 의도한 작업 경계를 벗어난다.** 두 제출 가드 모두 모의 `squeue`가 종료코드 2이면 큐가 비었다고 진행했다. `RUN_DIR=$SRC`인 재개도 모의 러너에서 성공해 봉인 입력 폴더에 출력과 완료 표지를 썼다. 제출 블록이 환경 전체를 넘기므로 의도하지 않은 `RUN_DIR` 또는 `PROBE`도 전달될 수 있다. 큐 조회 성공을 먼저 요구하고, 명시적 환경·잡 루트·배타적 재개를 적용한다. 기존 출력의 백업 이동 실패 시 다음 열기로 원본을 절단하지 않게 중단한다. 제출 때 확인한 PP와 실행 보조 스크립트의 신원도 대기 뒤 확인한다. [제출 블록](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/kb/projects/dem_request03_lpscl_gb_2026_12_07.md#L469-L481) · [잡 폴더 구성](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/tools/wad/run_gb_relax_ibb.sbatch#L46-L91) · [보존 후 재실행](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/tools/wad/run_gb_relax_ibb.sbatch#L212-L222)
6. **P1 · 같은 부모에서 재시도를 두 번 발급한다.** 같은 실패 폴더와 태그를 두 빈 목적지에 차례로 주자 둘 다 `rerun.count=1`인 봉인 폴더가 만들어졌다. 실제 실행 횟수 제한은 부모 사슬에서 원자적으로 예약한다. 또 완전한 좌표 블록이 하나도 없으면 코드가 첫 SCF 실패로 간주한다. 후기 이온 이동의 흔적과 깨진 좌표만 남은 경우에는 자동 초기화 대신 보류한다. [좌표 대체](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/tools/wad/gb_rigid_separation.py#L1001-L1017) · [횟수 검사](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/tools/wad/gb_rigid_separation.py#L1244-L1254) · [자식 기록](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/tools/wad/gb_rigid_separation.py#L1317-L1329)

## FF §6 판정

심각도는 현행 상태를 기준으로 한다. OK는 표에 적은 범위에서 승인한다.

| 질문 | 판정 | 판단 |
|---|---|---|
| Q1. GPU 메모리 | **change · P0** | 2장에서 잰 여유분을 3·4장에 쓰는 식은 경험적 자원 선별에 쓸 수 있다. rank별 복제 버퍼, FFT 작업 공간, 짧은 힘 계산의 정점까지 상한으로 증명하지는 못한다. GPU 관측 또는 SCF 진척이 없는 경로의 통과 때문에 구현 변경이 필요하다. 현재 원기록에 근거한 장수 선택은 유지한다. |
| Q2. 쌍극자·대조쌍 | **change · P1** | dipfield가 다른 rigid와 open relax는 각 처리 조건을 이름에 붙여 병기할 수 있다. 두 양의 차이를 순수 이완 효과로, 구속이 다른 R3를 일반적 변분 부등식으로 해석할 수 없다. 2 meV/cell은 사전등록된 설정 점검 문턱으로 유지한다. 총에너지를 대조하고 R5는 별도로 기록한다. 전기장 보정 항만 빼도 전자밀도가 되돌아가지는 않는다. 최종 open 구조에도 sawtooth 불연속이 진공에 있는지 확인한다. |
| Q3. R1 재시도 | **change · P1** | 마지막 좌표가 같더라도 새 BFGS 이력과 β=0.1은 다른 국소최소로 갈 수 있다. 같은 초기 입계의 재시도로 기록하고, 기하 연속성과 원래 첫 SCF 대조를 보존한다. 형제 재시도 및 후기 손상을 첫 SCF 실패로 오분류하는 경로는 남는다. |
| Q4. R2 힘 | **change · P0** | QE의 최대 절대 힘 **성분**으로 거르고 벡터 크기를 따로 적는 설계는 맞다. 어느 스텝의 힘인지가 틀릴 수 있으므로 판독기 수정이 필요하다. 카드의 eV/Å 문턱은 QE 입력의 Ry/Bohr 값을 반올림한 값이다. |
| Q5. R4·c-scan | **change · P0** | 고정 면내 격자에서 단위면적당 이완 에너지의 선형탄성 근사는 σ_nn²(V/A)/(2 C_eff)이며, 이 셀에서 V/A는 법선 높이다. C_eff는 허용된 내부 이완에서의 법선 강성이다. 등방 체적탄성률 B는 사전등록된 경보용 대리값이다. 여는 경계가 하나이므로 A로 나눈다. 같은 가지의 유한 세 점·양의 분해 가능한 곡률·범위 안 꼭짓점에 한해 경계 기준의 보정을 해석한다. 열린 상태는 원래 셀에 고정되어 있다. 외삽 DEM 전달과 c± 출력 교환은 차단해야 한다. |
| Q6. 111 축소 | **OK · P1** | 같은 종의 1:1 반이동 짝, 면적 반감, 동등한 k 적분을 전제로 대칭을 강제한 반복 상태의 셀 에너지 차와 면적이 함께 절반이 된다. 156원자 셀이 숨기는 장주기 재구성까지 검증한 셈은 아니다. 이 셀에서 반이동은 격자 벡터다. QE의 항등 연산만 관측되는 것은 입력 일관성 점검으로 적합하다. |
| Q7. stress 순서 | **OK · P2** | 입계 이완이 끝나면 그 구조의 stress 단일점과 독립 초기 구조의 open 이완 사이에는 계산 의존성이 없다. 개정 순서를 유지한다. 결과 전달은 stress와 필요한 c-scan 완료 뒤에만 허용한다. |
| Q8. 봉인 | **change · P0** | 다른 .in 해시나 잘못된 장수 거부는 유효하다. 다른 탐침 본문과 정상 해시 목록을 짝지을 수 있고, footer 모순을 허용하며, 변경된 재시도·stress·c-scan 입력에는 부모 R0가 복사된다. 직접 측정과 허용된 부모 추정을 표시하고, 실제 stress OOM 뒤에는 해당 입력의 4장 탐침·재봉인을 요구한다. |
| Q9. 제출·러너·감시 | **change · P0** | 실패 rc의 재개 승격, 큐 조회 실패 통과, 작업 루트 밖 쓰기를 각각 재현했다. 코드상 보존용 파일 이동 실패 뒤 출력 절단, 대기 중 공용 PP 변경도 가능하다. 카드의 360초와 달리 상속된 PROBE_S는 900초까지 수용한다. 로그·watcher는 러너와 같은 게이트 상태를 표시해야 한다. |
| Q10. 결과 뒤 선택 가능성 | **change · P1** | 현재 작업 전에 고정된 수치·순서·열 선택은 유지한다. 필수 게이트의 미결 처리, 재시도 권리, 후속 폴더 신원, 보정값에 적용할 R3·설정경보의 범위를 결과 열람 전에 명시한다. 기타 stress/c-scan 실패는 보류로 닫을 수 있다. 새 절차는 결과 선택에 소급 적용하지 않는다. |
| Q11. 개정 6 | **change · P0** | 아홉 선택 모두 결정문이 있다. 010 rigid 기준·실행 순서·비어 있지 않은 출력 폴더 거부는 닫혔다. 나머지 판정은 아래와 같다. |

QE 근거. 힘 성분은 [QE 7.4.1 BFGS 판정](https://github.com/QEF/q-e/blob/qe-7.4.1/Modules/bfgs_module.f90#L353-L362), 전기장 에너지는 [총에너지 합산](https://github.com/QEF/q-e/blob/qe-7.4.1/PW/src/electrons.f90#L1116-L1119)과 [쌍극자 계산](https://github.com/QEF/q-e/blob/qe-7.4.1/PW/src/add_efield.f90#L109-L125)을 참조했다.

**Q11의 아홉 결정.** ① 111 연산 수는 제한된 일관성 점검으로 닫힘. ② R1은 형제 폴더와 손상 이력 대체로 미해제. ③ 010의 두 stage-1 강체 끝점은 닫힘. ④ R4의 열 이동은 구현됐으나 외삽·미결 승격으로 미해제. ⑤ open 뒤 stress 순서는 닫힘. ⑥ stress OOM에만 4장 재탐침 후 한 번이라는 정책은 명확하나 부모 R0와 구별 및 단 한 번 집행은 별도 확인 필요. ⑦ 두 파일 반입·동일 장수 재채움은 footer의 증거 검증이 부족. ⑧ 그 밖의 stress/c-scan 실패는 명시적 유보. 그 상태에서 값이나 재시도를 승인하지 않으면 운영 가능. ⑨ `prepare --relax`의 비어 있지 않은 목적지 거부는 닫힘. [비준 카드](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json#L266-L279) · [준비기](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/9679adb0f/tools/wad/gb_rigid_separation.py#L1052-L1055)

## 실행 검증

| 핀에서 수행한 검사 | 결과 |
|---|---|
| 판독기 자가시험, D3 선택 라이브러리 없는 환경 | 52/52 · 156/156 · 152/152 |
| 변이 도구 자가시험, 1단계 대조 파일과 세 봉인 폴더 재생성 포함 | 36/36 |
| 지정 Python 변이 8개 (#0, 1, 3, 19, 51, 70, 71, 72) | 8/8 검출 |
| 모의 QE/Slurm 러너 · watcher | 126/126 · 116/116 |
| §19 010 본 잡 제출 블록 · 블록 변이 | 20/20 · 7/7 검출 |
| §16 탐침 블록 · 블록 변이, HEAD 입력 그대로 | 7/15 · 4/5 검출, 둘 다 rc 1 |
| 같은 §16 시험에 채우기 전 시점의 세 R0.txt·SHA256SUMS만 복원 | 15/15 · 5/5 검출 |

§16 실패는 과거 제출 블록의 채우기 전 해시와 현재 시험 입력의 채우기 후 해시가 어긋나 발생한다. 이 실패로 네 실제 R0 원기록을 철회할 이유는 없다. 시험에 사전 봉인을 고정하면 된다. 변이는 표와 같은 표본을 실행했다. 전체 변이의 신규 인증이나 실제 QE/GPU 동작 검증으로 확대하지 않는다.

## 최소 해제조건

1. **111·110 신규 제출 전** — R0 네 원기록을 현재의 단계별 근거로 확인하고, 큐 조회 실패 중단·명시적 실행 환경·작업 폴더 경계·대기 뒤 입력/PP 확인을 적용한다. 현 R0 원기록이 일치하므로 이 리뷰만으로 네 탐침을 다시 돌릴 필요는 없다.
2. **재개·재시도 전** — 입력·출력·종료코드가 맞는 완료 단계만 건너뛰고, 이전 STOP과 실패 증거를 보존한다. R1 한 번은 원래 사슬에 묶는다. 010의 이미 지난 단계는 당시 자료로 대조하며, 확인 불능을 성공으로 메우지 않는다.
3. **어느 경계든 DEM 전달 전** — 최종 힘 블록, stress/c-scan 실행 신원, R4 범위 내 최소와 필수 게이트 통과를 하나의 전달 판정에 연결한다. 외삽·stress 없음·마지막 힘 누락·c± 교환·이전 CSV 잔존이 각각 전달을 막는 시험을 둔다. 정상 범위 내 입력이 정확히 한 열만 전달하는 양성 시험을 함께 둔다.

**최종 판정 · NO-GO**
