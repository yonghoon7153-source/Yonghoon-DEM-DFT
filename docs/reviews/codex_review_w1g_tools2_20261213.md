# [CODEX 독립 리뷰] W1G-TOOLS2-1213 — 평가기 동결 HOLD / 비식별 실행 블록 동결 HOLD

**직전 반례 8개에 대한 수정은 모두 확인했다. 같은 검증 계약에 다른 입력을 적용하자 4개 항목에서 잘못된 자격 판정 또는 완료 처리가 재현됐다.** 원 항목 기준 4/8 CLOSED, P1 OPEN 4건(01·03·07·08), P0 0건. 보고 전용 진단의 별도 P2 1건을 기록한다. Stage 2 개시 자격을 부여하지 않는다.

실무 입력은 AGY practice_25, 반박은 Codex 독립 리뷰 창의 로컬 격리 클론에서 수행했다. 판정 대상은 평가기·사전검사·조건부 분해 및 셸·붙여넣기 블록의 동결이다. 실제 생산 실행은 별도 1저자 승인 사항이다.

## C1–C9 종결표

| 항목 | 직전 반례와 양성 대조 [직접 재현] | 최종 처분 |
|---|---|---|
| C1 · W1GT-01 | 5/4.5와 5/4.75 균일 경계는 수송 SCIENTIFIC_HOLD. 4.50004 요약, 16원점 복제, 신규·G0 EXACT 잔차 0.125는 rc=2. | **OPEN P1** · 비균일 16행 10% 동률이 GO |
| C2 · W1GT-02 | 공개 4개 명령에서 원본+집계 및 사전 부착 G0 양성 8/8 GO. Φ와 오프셋 1행을 각각 변조한 8/8은 TECH_ERROR. Φ 0.7408→0.7608 단일 변경도 차단. | **CLOSED** |
| C3 · W1GT-03 | 중첩 phi 누락·읽을 수 없는 NPZ·손상 JSON은 rc=2, 기존 GO 제거. | **OPEN P1** · 직렬화 실패로 GO 잔존, 필수 NPZ 항목 누락 허용 |
| C4 · W1GT-04 | 14 GiB에서 배열 읽기 0회·rc=2, 80 GiB에서 SE·AM 각 1회·rc=0. 유한 cgroup v1/v2 사용량 누락·문자·소수·음수 거부. 48 GiB와 1 B 미달 구분. | **CLOSED** |
| C5 · W1GT-05 | 배정 장치 22,528 MiB·첫 행 1,024 MiB에서 생산자 초기화 인자 2.0, 하한 8.373 미달 거부. 9,500/9,600 MiB는 8.3/8.4로 거부/통과. 레인 시작 및 팔 직전 저하 모두 모의 본팔 호출 0회, 정상 3회. | **CLOSED** |
| C6 · W1GT-06 | 상판 0.55/0.85 기본 rc=2, 투영 0회. 교집합 [0.05,0.55] 네 경로 모두 16/16 관통·τ²=1. 동일 상판 0.85는 네 경로 모두 0/16·null. | **CLOSED** · 별도 P2 참조 |
| C7 · W1GT-07 | 자식 세 개 rc=23 → 배치 rc=1, failed 3·done 0, 엄격 반환 rc=2, 부분 반환 rc=0. 재개 3회, 정상 완료 후 재개 0회. | **OPEN P1** · 완료 후 손상·부재 미검출 |
| C8 · W1GT-08 | 판정문 인자 생략·파일 누락·HOLD·TECH_ERROR·물리 결과 승격·최상위 오류는 rc=2, 모의 제출 0회. 정상 GO는 1회. | **OPEN P1** · 2시드 AND와 상충하는 판정문 수용 |
| C9 · 회귀·격리 | #125 22건 중 6건 실패 → #126 35/35 통과, 경고 0. 잠금·동기화·위생 대조 통과. | **PASS** |

## 차단 근거와 최소 종결 조건

### 01 · 원시 16행이 정확히 10% 차인데 Stage 2 자격이 열린다

[직접 재현] EVAL_STAGE1에서 s202의 G2는 15행 5.0 및 한 행 5.001, G3은 같은 순서로 15행 4.5 및 한 행 4.5009다. 좌표는 각각 16개이고 원점은 5.0과 4.5다. 모든 행의 G3/G2가 유리수로 정확히 9/10이므로 기하평균 비도 9/10이다. v2.2 §3-1의 엄격한 <10%에 따르면 수송 SCIENTIFIC_HOLD, 자격 false여야 한다. 실제 집계 5.000062494141382 및 4.500056244727244, 상대차 0.09999999999999996, GO/GO·자격 true·rc=0을 확인했다. 과학적 HOLD도 rc=0이므로 판정 필드까지 비교했다. 근거는 eval_replay.json의 nonuniform_tie다.

[정적 추론] suyoung_3d_wave1g.py L2575–2584에서 50자리 제곱근 연산 후 float로 변환하고 L1943–1947에서 다시 십진화한다. 표시값과 합격 비교를 분리한다. 예를 들어 양쪽 원행의 정확한 십진 유리수 곱을 P, Q로 두고 10^16 min(P,Q) > 9^16 max(P,Q)인 경우에만 10%를 통과시킨다. 5%에는 20과 19를 쓴다. 비균일 동률과 양옆을 고정하고 임의의 오차 여유를 추가하지 않는다.

### 03 · 현재 입력이 무효인데 과거 GO 또는 새 GO가 남는다

[직접 재현] 정상 EVAL_STAGE1 판정문을 이미 게시한 뒤 G3의 hold_servo_max_abs_v_over_vslow 하나만 JSON 숫자 1e400으로 바꿨다. rc=1·ValueError·Traceback이 발생했고 직전 GO/GO와 stage2_eligible=true 파일은 바이트까지 그대로였다. NaN 입력에서도 잔존했다. eval_replay.json의 g0_cli.EVAL_STAGE1.qc_overflow_valid_json과 stage1.nonfinite_qc를 참조한다.

[직접 재현] 별도로 합성 G1 NPZ의 se_pts_load, am_pts_load, z_after_load 중 하나를 지우거나 SE·AM 중 한 배열을 0행으로 바꿨다. 파일 SHA를 영수증에 다시 결속한 5건 모두 rc=0·GO/GO·자격 true였다. 각 항목에 실제 침범·불일치 값을 넣은 3건은 rc=2였다. G3에서도 AM 바닥 침범은 거부되지만 해당 배열을 제거하고 해시를 갱신하면 GO였다. resource_replay.json의 adjacent_npz_resealed 및 eval_replay.json의 synthetic_npz 대조를 참조한다.

[정적 추론] L1788의 QC 복사와 L362·3576의 직렬화가 예외 처리 범위를 벗어난다. 비유한 값을 거부하고 결과 직렬화까지 실패 처리 범위에 넣는다. 기존 정상 출력이 있는 쓰기 가능한 경로에서 rc=2·TECH_ERROR·자격 false로 원자 교체하는 회귀를 둔다. L1510–1518·1559–1578은 선언한 NPZ 안의 필드 누락도 None으로 넘겨 검사를 생략한다. v2.2 L157·173에 따라 RAM 통과 후 유한 높이 및 비어 있지 않은 두 (N,3) 배열을 검증한다. 입력 해시 일치만으로 바닥 검사를 대체할 수 없다.

### 07 · 완료 표지와 불일치하는 산출물이 재사용·포장된다

[직접 재현] 정상 모의 완료 3팔 중 1팔에서 매번 원본을 복구하고 아래 조작을 하나씩 적용했다.

| 조작 | 재개 시 모의 생산자 호출 | 엄격 bundle |
|---|---:|---|
| 정상 유지 | 0 | rc=0 · verified_complete 3/3 |
| NPZ 638 B → 1 B | 0 | rc=0 · verified_complete 3/3 |
| NPZ 크기 유지, 첫 바이트 1비트 변경 | 0 | rc=0 · verified_complete 3/3 |
| JSON의 Φ 필드 변경, 완료 표지의 해시와 불일치 | 0 | rc=0 · verified_complete 3/3 |
| 해당 NPZ 제거 | 포장만 시험 | rc=0 · verified_complete 3/3 |

[정적 추론] w1g_run.sh L335–406·501–505·663–705에서 완료 시 기록한 json_sha256과 npz_bytes를 재사용·포장 때 재검사하지 않는다. 생산자가 제공하는 state_npz_sha256도 파일과 대조하지 않는다. 신규 완료·재개·엄격 포장에 공용 검증을 사용한다. 원 저장 위치에서 JSON과 완료 표지, 실제 NPZ의 크기·SHA와 영수증을 대조하고 손상 팔만 재실행 또는 부분 반환한다. 대용량 NPZ를 반환 tar에 넣을 필요는 없다. 근거는 runner_replay.json의 c7_revalidation이다.

### 08 · 상위 GO와 모순되는 하위 HOLD가 Stage 2로 전달된다

[직접 재현] 두 승인 플래그를 고정하고 정상 평가 출력에서 seeds.s202.transport_verdict 한 필드만 SCIENTIFIC_HOLD로 바꿔도 start-stage2는 rc=0, 모의 제출 1회였다. 실제 10% 동률의 s202 결과와 사유 전체를 넣거나 g0_evidence_errors 한 건을 넣은 경우에도 각각 1회였다. 다른 gate 또는 stage도 통과했다. 정상 HOLD 파일은 0회였다. runner_replay.json의 c8_verdict_check에 각 출력을 분리했다.

[정적 추론] w1g_run.sh L599–617은 최상위 값 위주로 검사한다. EVAL_W1G_REFINE_10C_12C·stage 1·범위 표지, 필수 두 시드 역학/수송 GO, G0 오류와 각 사유 목록이 모두 비었는지 확인한다. 하위 판정과 상위 자격이 모순되면 제출 전에 rc=2로 거부한다.

## 별도 비차단 관찰

**T2-N01 · P2 · 조건부 CPU 분해의 잘못된 창 입력** [직접 재현] 10c 상판 NaN은 투영 전 rc=2였다. 12c 상판만 NaN이면 내부 함수는 10c 창으로 64회를 계산해 rc=0을 반환했고, 공개 명령은 JSON 직렬화에서 ValueError로 종료해 이전 진단을 남겼다. 정상 유한 창의 수정은 확인했다. 이 경로는 §3-3의 보고 전용 진단이고 새 공식 GO를 만들지 않아 별도 비차단으로 분류했다. L2931–2985·3754–3762에서 두 창의 유한성·순서를 먼저 검사하고 거부 시 현재 오류 상태를 표시하도록 권고한다. projection_replay.json에 함수와 CLI 결과가 구분돼 있다.

## 반입·실행 근거와 한계

- [원자료 대조] practice_25.zip 6,003,600 B, SHA-256 3cae7aa6c2cb0f59980f84e525a627ae55cabefdf327a50f08a8521109ee72f2. 전체 887멤버, 자기 제외 886/886, stable patch-id 127/127, 직전 독립 리뷰 28/28, files/ 757/757 일치. 로컬 격리 클론에서 afd05b6315a028ad68cbb7a9ecd34b26ff18227c 위에 git am --3way로 반입했다. 실무 끝 35738ca11e3c6c2a94e76009fbd68ac1dd4561ba와 적층 끝 7322a23a6e4dcebfea2d1657ea1e248809d9d0ec의 트리 a58de0690a5e715c2ad54139bb1bd896c28f5b4e가 일치한다. 중간 트리도 127/127 일치했다.
- [원자료 대조] #124 리뷰 뒤 #125는 시험 2파일만, #126은 구현 3파일만, #127은 문서 2파일만 변경됐다. 대상 6파일의 크기와 SHA 일치. 생산자 3파일, Wave 1F 도구·봉인 트리, 사전등록 v2.2, 코팅 자산, 공유 기록 3종의 변경은 0건이다. intake.json, history.json, locks.json 참조.
- [직접 재현] Python 3.12.3, -W default. #125는 19+3 중 6실패, #126은 19+3+13 전부 통과, 경고 0건. red.json과 green.json에 개별 결과를 기록했다. 1F 시험명은 비식별을 위해 번호만 기록했다. 생성기 --check는 SYNC_OK, 본문 !·TAB·CR·BOM·별칭 검출 0건. 가짜 스케줄러로 붙여넣기 복원·6팔 인자·배치 문법·정상 반환 tar 소유자 0:0·자기 제외 해시 및 오염 로그·멤버명·소유자 거부를 확인했다.
- [직접 재현] 봉인 G0 영수증 및 집계의 유일한 일치 행에서 독립 기하평균 5.588107571809236을 대조했다. 새 팔·바닥 증빙·소형 투영 입력은 합성했다. 재현 스크립트 5종은 각각 2회 실행해 출력 바이트가 동일했다.
- [미확인] 외부 G0 NPZ 원본, 실제 장치 가용량·실제 스케줄러·생산 수치. 원본 저장소 수정, 원격 접속, 실제 GPU/CPU 생산 실행과 push는 0건이다. 지정 금지 자료의 내용은 열람하지 않았다.
- 고정 범위는 DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014, physics_result=false, stage3_go=false, three_dimensional_go=false, z_alignment_tested=false, contact_area_role=diagnostic_only, contact_area_gated=false다.

### 재현 명령

증거 폴더의 스크립트를 빈 검증 디렉터리에서 사용한다. SOURCE는 고정 원 커밋들을 포함한 로컬 저장소다. 입력 ZIP과 소스는 읽기 전용으로 두며, 반입 시 생성된 iso가 대상 사본이다. 회귀·모의 스크립트는 POSIX·NumPy 환경에서 실행한다.

```bash
python -B intake.py "$INPUT25" "$SOURCE"
python -B history.py "$INPUT24" "$INPUT25" "$PREVIOUS_REVIEW"
python -B locks.py iso
python -B suites.py iso export
python -B suites.py iso red red.json
python -B suites.py iso green green.json
python -B repeat.py eval_replay resource_replay projection_replay runner_replay resource_runner
```
