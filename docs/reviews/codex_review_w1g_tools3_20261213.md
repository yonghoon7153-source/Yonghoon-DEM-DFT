# [CODEX 독립 리뷰] W1G-TOOLS3-1213 — 평가기 동결 GO / 비식별 실행 블록 동결 HOLD

**원 8건 중 6건 CLOSED. 남은 P1은 W1GT-07과 W1GT-08이다.** 별도 P2 T2-N01은 종결했다. 직전 재현 입력은 모두 기대대로 처리됐다. 다만 6팔 합본의 손상 파일이 완료 번들에 들어가고, 같은 시드 결과를 두 번 넣어도 Stage 2 모의 제출이 진행됐다. 실제 발사 승인은 별도이며 이 리뷰로 부여하지 않는다.

## D1–D6 종결표

| 범위 | 직접 재현한 결과 | 처분 |
|---|---|---|
| D1 · 01 | 비균일 16행의 10% 동률에서 상대차 0.1, 역학 GO, 수송 SCIENTIFIC_HOLD, Stage 2 자격 false. 10% 및 두 5% 관문의 동률과 양옆 9/9 일치. | CLOSED |
| D2 · 03 | 공개 명령 4종에 1e400, NaN, Infinity, -Infinity를 넣은 16/16에서 rc=2·TECH_ERROR로 기존 GO를 교체했다. 결과 직렬화 중 NaN도 교체했다. 선언 NPZ 세 필드의 누락·빈 배열·침범/불일치 9/9 및 추가 비유한·폭 오류 5/5 거부. 정상 NPZ 통과. | CLOSED |
| D3 · 07 | 단일 단계 3팔의 정상 재개 0회. NPZ 1비트 변경·1바이트 절단·JSON 변경은 복구 전 엄격 반환 rc=2, 각 1팔만 재호출. NPZ 부재도 반환 rc=2. 두 단계가 함께 있으면 손상 팔을 포함한 완료 반환이 가능하다. | **OPEN P1** |
| D4 · 08 | 직전 음성 10/10은 rc=2·모의 제출 0회. 정상 GO는 rc=0·1회. 추가 시드 복제본도 rc=0·1회다. | **OPEN P1** |
| D5 · T2-N01 | 10c·12c의 NaN 상판은 모두 rc=2·투영 0회. CLI에서 NaN·창 불일치 모두 이전 진단을 교체했다. 두 창 모드에서 가로 길이·상하한 등 24/24 오류를 투영 전 거부했다. | CLOSED P2 |
| D6 · 02/04/05/06 | 아래 비회귀·잠금·시험 이력·위생 검증 통과. | CLOSED 유지 |

## 실행 블록의 남은 두 항목

### W1GT-07 · 엄격 반환의 실제 포함 파일과 검증 집합이 다르다

[직접 재현] 정상 Stage 1+2 모의 6팔에서 G1과 G6을 각각 따로 골라 한 번에 한 파일만 변경했다. 매회 원상 복구한 뒤 다음 조건을 시험했다.

| 모의 입력 | 검증 팔 | 엄격 반환 | tar 내부 |
|---|---:|---|---|
| 정상 | 6/6 | rc=0 | 두 단계 완료 |
| G1 또는 G6의 JSON에 Φ=0.999 기록 | 5/6 | 2/2 rc=0 | 변경된 0.999 및 해당 .done 포함 |
| G1 또는 G6의 NPZ 첫 바이트 1비트 변경 | 5/6 | 2/2 rc=0 | 해당 JSON과 .done 포함 |
| G1 또는 G6의 NPZ 부재 | 5/6 | 2/2 rc=0 | 해당 JSON과 .done 포함 |

세 종류 모두 손상 팔은 verified_arms에서 빠졌다. complete_stages에는 온전한 한 단계만 남았다. 그런데 실제 tar에는 미검증 팔의 파일이 들어갔고 6/6에서 BUNDLED_OK·verified_complete가 반환됐다. NPZ 자체는 설계대로 tar에 넣지 않았다. 별도 합성 생산자의 state_npz_sha256이 틀리면 완료 0건이었지만, 누락 또는 null이면 각각 완료 3건·재개 0회·엄격 반환 rc=0이었다.

[정적 추론] w1g_run.sh L777–815는 온전한 단계가 하나라도 있으면 완료로 분류하고 전체 출력 폴더에서 포장 파일을 모은다. L390–391, 435–438, 772–774는 생산자 해시가 없을 때 대조를 건너뛴다. 평가기는 해당 해시를 요구한다(suyoung_3d_wave1g.py L1678–1686).

**최소 종결 조건**은 엄격 반환물에 미검증 팔 파일이 0건인 것이다. 혼합 폴더에 손상 팔이 있으면 rc=2로 거부하거나 명시적으로 선택한 완결 단계의 검증 파일만 포함한다. 완료·재개·포장 모두 생산자 SHA를 필수화한다. 부분 반환은 별도로 유지한다. 근거는 runner_replay.json의 d3_six_arms, d3_producer_digest, c7_revalidation이다.

### W1GT-08 · 시드 이름 두 개만으로는 독립된 두 결과를 확인할 수 없다

[직접 재현] 실제 평가 함수로 만든 정상 합성 Stage 1 판정문에서 seeds.s202 전체를 seeds.s101의 사본으로 바꿨다. 두 키는 남아 있지만 내부 seed_tag는 s101/s101이다. 두 승인 플래그가 있는 모의 환경에서 start-stage2는 rc=0, 모의 제출 1회였다. s202 누락 또는 하위 HOLD는 각각 0회였다. 추가로 stage를 정수 1에서 JSON true로만 바꿔도 통과했다.

[정적 추론] 평가기는 s101·s202를 별도 기록한다(L2066, 2098, 2106). 셸 L643–675는 키별 판정과 사유를 검사하지만 내부 seed_tag를 대조하지 않고 stage도 값만 비교한다. v2.2 §3-1의 2시드 AND를 보존하려면 각 하위 seed_tag가 해당 키와 일치하고 stage가 엄격한 정수 1인 경우에만 다음 단계로 넘긴다. 복제·뒤바뀜·태그 누락·불리언 단계에서 rc=2와 모의 제출 0회를 회귀로 고정한다. 근거는 runner_replay.json의 d4_shape와 c8_verdict_check다.

## 비회귀와 근거 범위

- [직접 재현] D1은 G2의 15×5.0+1×5.001과 G3의 15×4.5+1×4.5009를 비교했다. 모든 위상에서 정확히 9/10이다. D1의 10%는 봉인 G0와 합성 증빙을 사용한 Stage 1 CLI, 5%는 합성 입력의 QS·SHIFT 함수 대조다. 변경한 한 행의 ±0.0001도 확인했다. D2는 원본 G0·부착 G0 8/8 정상 및 Φ·오프셋 변조 8/8 거부로 02 유지도 확인했다.
- [직접 재현] 04는 가용 14 GiB에서 배열 읽기 0회, 80 GiB에서 각 1회, 유한 cgroup v1/v2 사용량 결측·비정수 거부를 확인했다. 05는 배정 장치 가용 22,528 MiB와 첫 행 1,024 MiB 조합에서 모의 초기화 한도 2.0이 하한 8.373에 못 미쳤다. 레인 시작 및 팔 직전 저하 모두 모의 생산자 호출 0회였다. 06은 상판 0.55/0.85 불일치 거부, 교집합 네 경로 16/16 관통·τ²=1, 동일 상판 0.85의 비관통 null을 유지했다.
- [직접 재현] #130 e0f787f27에서 24건 중 2건 실패(동률 오판 및 1비트 손상 완료 반환). #131 50296f76e의 시험·구현은 #132와 동일하며 Python 3.12.3에서 -W default 20+4+13=37/37, 경고 0건이었다. SYNC_OK, 붙여넣기 복원, 배치 문법·6팔 인자, 정상 tar 중립 소유자와 해시, 오염 차단을 확인했다. 실행 블록 두 파일의 본문 !·TAB·CR·BOM·금지 표지 검출 0건이다.
- [원자료 대조] practice_26.zip 6,182,410 B, SHA-256 37f559bf815f616c3c9e00218e8527fd3d9df9584cfd3ad8f4ff2ade0e3b58bb. 927멤버, 자체 제외 926/926, 패치·단계별 트리 132/132, 독립 리뷰 ID 29/29, files/ 792/792가 일치했다. 바탕 afd05b6315a028ad68cbb7a9ecd34b26ff18227c에 git am --3way로 적층한 끝은 de422fdfb3012d494d9cc0cda574473cfae3dd8f, 실무 끝은 348b0d23feec01fbeffbf39d8c9b48c34e91a92b, 공통 트리는 277d721a1e92e554aadcf8280613578021fa0a81이다.
- [원자료 대조] 대상 6파일의 크기·SHA 일치. 잠긴 생산자 3파일, 동결 1F 도구·봉인 트리, 사전등록 v2.2, 코팅 코드·선행 봉인, 공유 기록 3종은 무변경이다. #128 코팅 추가 봉인의 내용은 심사에서 제외했다.
- [미확인] 외부 G0 NPZ 원본, 현장 장치와 실제 스케줄러·생산 결과. AGY 실무 창과 분리한 Codex 로컬 클론에서만 수행했다. 금지 자료 내용 열람·원본 변경·원격 접속·실제 GPU/CPU 생산·push 모두 0건이다.
- DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014, physics_result=false, stage3_go=false, three_dimensional_go=false, z_alignment_tested=false, contact_area_role=diagnostic_only, contact_area_gated=false 유지.

## 재현 방법

별도 빈 폴더에 증거 스크립트를 복사한다. SOURCE는 원 커밋을 보유한 로컬 리포다. prior.py는 #129로 반입한 직전 스크립트 5개를 수정 없이 실행한다. repeat.py는 추가 대조 3종의 연속 두 출력이 같은지 검사한다. POSIX 및 NumPy 환경에서 가짜 큐와 모의 생산자만 사용한다.

```bash
python -B intake.py "$INPUT26" "$SOURCE"
python -B history.py "$INPUT25" "$INPUT26" "$PREVIOUS_REVIEW"
python -B locks.py iso
python -B suites.py iso export
python -B suites.py iso red red.json
python -B suites.py iso green green.json
python -B prior.py iso eval_replay projection_replay resource_replay runner_replay resource_runner
python -B repeat.py eval_replay runner_replay window
```
