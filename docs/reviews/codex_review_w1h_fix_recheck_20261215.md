[CODEX 독립 리뷰] W1H-FIX-RECHECK-1215 — HOLD
요청: docs/reviews/rebuttal_w1h_fix_recheck_request_20261215.md

**[추론] 판정 범위는 v0.2로 후처리·평가한 결과의 채택이다.** 저장할 수 없는 자릿수로 수송 HOLD가 GO로 바뀌고, 상태와 다른 창도 제 창으로 인정된다. 새 반례 P1 2건, P2 1건, 새 P3 0건이다. 기존 P1 중 H-P102·104는 닫고 H-P101·103은 부분 종결한다. GPU 실행의 유효성이나 취소·재실행은 판정하지 않았다.

- [원자료 대조] 기준 `ab735a2394df58dc0169d24860b2b9183f6e50c6` · 이전 `4d88d1f3bfe750a28e221ec531670638c8d70dd5` · 도구 v0.2 `6da7bd138141117c24c1752ad7d36500244c0d981463a25d6e2b36236d0a852e`. 아래 H, G, M은 각각 `scripts/suyoung_3d_wave1h.py`, `scripts/suyoung_3d_wave1g.py`, `scripts/suyoung_3d_am_benchmark.py`의 이 핀 행 번호다.
- [직접 재현] `DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014` · `physics_result=false` · `stage3_go=false` · `three_dimensional_go=false` · `z_alignment_tested=false` · `contact_area_role="diagnostic_only"` · `contact_area_gated=false`.
- [직접 재현] 증거 D = `docs/reviews/codex_w1h_fix_recheck_evidence_20261215`. 아래 세 반례는 모두 리포 루트에서 `python3 -B -W default "$D/verify.py"`로 재현한다. 행 번호는 `D/posix/verify.jsonl` 기준이다. 봉인 G1·G3의 영수증·t16을 그대로 읽고, 12c 재계산 출처는 모의로 붙여 결속 경로만 시험했다. H1·H2는 합성 영수증·t16·소형 NPZ다. 두 14c 파일은 실바이트의 해시와 메타데이터를 대조했다. 도구 7줄 목록과 엄격 로더를 거쳐 공개 평가 함수를 호출했다. 정상 대조는 GO/GO다.
- [미확인] 외부 12c NPZ가 없어 평가 범위는 `PARTIAL_NPZ_NOT_CHECKED`다. 아래 판정 변동은 14c 입력 검사의 반례다. 현장 FULL 평가나 실제 14c 값의 오류로 해석할 수 없다.

## 새 반례

### HF-P101 · P1 · H-P101 저장 자릿수 밖의 한 칸으로 수송 판정 반전

[원자료 대조] M1459·1475·1496–1497과 §8-A A-2·A-4는 τ², φ, σ를 각각 소수 4, 5, 6자리로 저장한다. H540–563·1304–1317은 저장값을 중심으로 한 구간의 교집합만 검사한다. G1878의 집계 대조는 허용오차가 있고 G1945–1973의 판정은 행 값의 곱을 쓴다.

[직접 재현] `precision` 18–20행. 봉인 G1 평균은 5.100015176888602다. H1의 16행은 4.59에서 시작해 비원점 1·2·3행을 4.5762, 4.5819, 4.6122로 두었다. φ는 0.31250이고 σ는 해당 비로 소수 6자리까지 만들었다. 집계 필드 4.5900136590175205와 나머지 칸을 고정하고 1행의 τ²만 바꿨다.

| τ² 입력 | 생산자 4자리 | 기대 수송 | 실제 수송 | 상대차 |
|---|---|---|---|---|
| 4.5762 | 4.5762 | SCIENTIFIC_HOLD | SCIENTIFIC_HOLD | 0.10000000003572952 |
| 4.57620001 | 4.5762 | TECH_ERROR | GO | 0.09999999991281094 |
| 4.5762 복구 | 4.5762 | SCIENTIFIC_HOLD | SCIENTIFIC_HOLD | 0.10000000003572952 |

[직접 재현] 가운데만 `both_go=true`다. 두 팔의 16개 유리수 곱을 A, B로 두고 `min(A,B) × 10^16 > max(A,B) × 9^16`을 독립 검사해 거짓·참·거짓을 확인했다. `precision_refreshed` 21–22행에서는 집계까지 다시 만들어도 4.5902 → 4.59022에 HOLD → GO였다. 정규 자릿수의 경계 10,240개에서 정수 교차곱과 도구의 불일치 0건, 봉인 1F 128행·1G 54행도 모두 통과했다.

[추론] 관통·수렴 행의 구간 검사 전에 `Fraction(str(value)) * 10**digits`가 정수인지 세 값 모두 확인하고 어긋나면 양 관문 TECH_ERROR로 막는다. 말단 0의 표기 차이는 허용한다. 임의로 반올림해 채택하거나 φ/σ로 τ²를 대체하지 않는다.

### HF-P102 · P1 · H-P103 같은 층 수의 다른 창을 통과시킴

[원자료 대조] §3-2는 팔별 부하 상태의 제 창을 요구한다. M3642–3643, G2724·2735·2781, H982를 따라가면 NPZ의 원정밀도 양 끝이 t16과 `w1h_window`에 기록된다. H1193–1216은 t16과 영수증을 대조하지만 H1265–1301은 상태와 추가 창 기록에서 층 수만 대조한다.

[직접 재현] `floor` 23–27행. H1 영수증 바닥은 0.025, 상단은 0.553571이다. NPZ와 `w1h_window` 바닥을 0.026, 상단을 0.5535714285714286으로 둔 한 쌍에서 NPZ 해시와 다른 칸은 고정했다.

| NPZ / 추가 창 바닥 | t16 바닥 | NPZ / t16 층 | 기대 | 실제 |
|---|---|---|---|---|
| 0.025 | 0.025 | 148 / 148 | GO/GO | GO/GO |
| 0.026 | 0.026 | 148 / 148 | TECH_ERROR | TECH_ERROR |
| 0.026 | 0.025 | 148 / 148 | TECH_ERROR | GO/GO |
| 0.027 | 0.025 | 147 / 148 | TECH_ERROR | TECH_ERROR |

[추론] t16 바닥 하나만 영수증에 맞추면 0.001 box = 0.020 µm = 0.28 dx 차이가 남아도 제 창을 썼다는 주장이 통과한다. 14c는 상태 파일의 원정밀도 양 끝과 t16·추가 창의 두 끝을 직접 대조한다. 6자리 영수증의 기존 허용폭과 층 수 검사도 유지한다. 봉인 12c에 새 필드를 요구하지 않는다.

### HF-P201 · P2 · H-P203 및 SELF-240의 사유 문자열

[직접 재현] `technical_metadata`, `refusal` 16–17행. H1의 Φ를 0.81로 놓고 H2의 AM 에너지비를 빼면 양쪽 TECH_ERROR이지만 `mech_reasons`에 차이 0.061390이 남는다. 표지를 가상 문자열 `../CANARY`로 바꾸면 `tech_reasons`에 CANARY가 남는다. 기대는 고정 사유 코드뿐이다. H1449·1761–1763에서 입력을 포함한 문장이 전달된다.

[추론] 판정 자체는 안전하게 거부한다. §8-A A-1의 열람 전 감시에는 완료·실패 표지만 허용하고, 사유 표시는 허용 목록의 고정 코드만 출력한다. 실제 개인 정보 노출은 [미확인]이다.

## 종결표와 한계

| 항목 | 처분 | 근거 |
|---|---|---|
| H-P101 | 부분 | [직접 재현] 기존 비원점 3.5 → 3.9 모순은 TECH_ERROR. HF-P101 잔여. |
| H-P102 | 닫힘 | [직접 재현] 4팔 × 필수 10칸 × 누락·오형 8종 전부 TECH_ERROR. 중복 Φ 양순서 모두 CLI rc=2이며 해당 팔의 json_duplicate_key를 확인했다. 중첩 이스케이프 중복·1e400·NaN도 거부했다. |
| H-P103 | 부분 | [직접 재현] 마찰·감쇠·arch, 240으로 줄인 y격자, 148/149층 모순은 거부했다. HF-P102 잔여. |
| H-P104 | 닫힘 | [직접 재현] 두 시드 124칸씩 일치. 재계산 rc·사후 해시·도구 지문 변조 6/6 거부. 타 시드·기대 해시 누락·비정수 격자는 연산 호출 0회. [원자료 대조] H436–525·839–984·1059–1169·1717–1747에서 등록부·출처·판본·중복을 확인한다. |
| H-P201 | 부분 | [직접 재현] NPZ 생략 시 PARTIAL_OK_NPZ_NOT_CHECKED. 실패 재시도 후 옛 성공 파일과 거부 기록은 공존한다. [추론] 새 출력 폴더·의존 조건·이번 실행 성공을 함께 확인해야 한다. |
| H-P202 | 한정 수용 | [직접 재현] 첫 줄 15075/15076 및 배정 20479/20480 MiB 경계에서 거부/통과. [미확인] 실제 장치 대응과 여유. |
| H-P203 | 부분 | [직접 재현] 기존 거부 경로 반향은 사라졌다. HF-P201 잔여. [미확인] Windows 이식성. |
| H-P204 | 문서 닫힘 | [원자료 대조] A-1·A-5는 첫 비교 수치 열람 전, 구판 대기·진행·완료 모두 격리, 같은 상태와 단일 7줄 목록, 이미 열람한 경우 기존 판정 보존과 사후 정정을 명시한다. [미확인] 현장 적용. |
| H-P301 | 닫힘 | [원자료 대조] A-4가 목표·실효 시간 차이 −0.0231%, 27.4705 h → 27.5 h, 저장 정밀도와 표시를 구분한다. |

[직접 재현] 직전 64개를 그대로 재실행했다. 결속 6·평가 12·계산 전 3건이 새로 거부되며 1건은 rc=2 그대로 반향만 사라졌다. 구 시험 43–44행은 G의 일반 로더를 직접 거치므로 중복 키 폐쇄는 새 시험의 H 엄격 입구와 명시적 사유로 확인했다. 5.1 대 4.59는 수송 HOLD, 4.5901은 GO다. 비관통은 수송 HOLD, 비수렴·원점 모순·잘못된 C1R·혼합 실패는 양쪽 TECH_ERROR, 음수 KE는 기계 HOLD다.

[원자료 대조] 등록서 차이는 47행 추가·삭제 0행이다. H1632–1653·1743–1748에서 G 기계·압력·수송 판정과 우선순위를 유지한다. [추론] 점검 범위에서 정상 대조 거짓 거부나 문턱·정의 변경을 찾지 못했다. 두 P1은 이번에 발견한 잔여 검증 공백이며 v0.2에서 처음 생겼다고 단정하지 않는다. 새 P3는 없다.

[요청자 보고] 열람 0건·기존 단계 보류·격리 및 두 실행 환경의 통과 기록. [미확인] 실제 파일·현장 블록·열람 이력과 변이 57건의 재현. [추론] 비교 수치 열람 전에 두 P1의 음성 시험과 정상 대조를 고정하고 같은 문턱으로 재확인한다. 이미 열람했다면 A-1에 따라 원판정을 보존한다.

## 재현 명령과 출처

[직접 재현] 로컬 CPU, Python 3.12.3, NumPy 2.5.5. 외부 계산 서버 접속·새 시뮬레이션·잡 조작·push 없음. 타 리뷰어 판정문과 제한 자료는 열지 않았다.

```sh
D=docs/reviews/codex_w1h_fix_recheck_evidence_20261215
git diff --stat 4d88d1f3b ab735a239 -- scripts docs/data
git diff --numstat b482114af 3d3d557cd -- scripts
git diff 4d88d1f3b ab735a239 -- docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md
sha256sum scripts/suyoung_3d_wave1h.py scripts/suyoung_3d_wave1g.py scripts/suyoung_3d_am_benchmark.py scripts/suyoung_3d_stage4_dev.py scripts/additives.py
python3 -B -W default scripts/test_suyoung_3d_wave1h.py
W1H_HEAVY=1 python3 -B -W default scripts/test_suyoung_3d_wave1h.py
python3 -B -W default scripts/test_suyoung_3d_wave1g.py
python3 -B -W default scripts/suyoung_3d_wave1h.py --check-w1h
python3 -B -W default docs/reviews/codex_w1h_prereg_evidence_20261215/probe.py
python3 -B -W default "$D/verify.py"
```

[직접 재현] 별도 사본에서 `git show b482114af:scripts/<파일>`로 H와 시험을 꺼내 기본 명령을 실행했다. 41개 중 실패 13·오류 7·건너뜀 1. 그 시험을 유지하고 H만 v0.2로 교체하면 40 통과·1 건너뜀이다. 구현 커밋은 시험도 +70/−4행 보강했다. 최종 기본 40 통과·1 건너뜀, 전체 41/41, G 20/20, CHECK_W1H_OK. 요청서의 전체 비교 구간에는 별도 코팅 파일 3개 추가도 있다. 시험 커밋 직전부터는 H와 시험 두 파일만 바뀌었다. 잠긴 생산자·G·docs/data 변경 0건.

[직접 재현] `D/audit.json`은 커밋별 Git 지문·차이·재실행 비교표다. `D/posix/`의 red_summary는 비공개 경로를 제외하려고 구판 stderr에서 ERROR·FAIL·Ran·FAILED로 시작하는 행만 원바이트로 추렸다. cross·h·heavy·g·check는 각각 교차·기본·전체·G·점검의 표준 출력과 오류 원본이다. legacy_direct와 legacy_repeat 64행, verify와 verify_repeat 27행은 각 두 번의 출력이 바이트 일치한다.
