# [CODEX 독립 리뷰] W1G-TOOLS4-1213 — 평가기 동결 GO 유지 / 비식별 실행 블록 동결 HOLD

**기존 8건 중 6건 CLOSED 유지. W1GT-07·08은 각각 P1 OPEN이다.** 지정한 직전 반례는 전부 차단됐다. 다만 재개 후 엄격 반환에 손상 영수증이 포함됐고, 상충하는 시드 판정이 한 파일에 중복되면 순서에 따라 Stage 2 모의 제출 여부가 바뀌었다. 별도 비차단 P2 1건을 기록한다. 실제 발사 권한은 부여하지 않는다.

## E1–E3 종결표

| 범위 | 직접 재현 및 대조 결과 | 처분 |
|---|---|---|
| E1 · W1GT-07 | 생산자 해시 3/3, 두 단계 합본 8/8, 추가 손상 14/14의 복구 전 처리는 기대와 일치했다. 복구 후 엄격 tar에서 검증 6팔 외 구 영수증 1개를 확인했다. | **OPEN P1** |
| E2 · W1GT-08 | 기존 모양 검사 9/9, 판정 검사 11/11과 별도 음성 32/32 통과. 정상 GO만 제출하는 규칙이 중복 키 입력에서 깨진다. | **OPEN P1** |
| E3 · 비회귀 | 평가기·생성기·평가기 시험 3파일 바이트 동일. #134의 5건 중 1건 실패 후 #135의 38/38 통과, 경고 0건. 잠금·위생·동기화 통과. | **GO 유지** |

## E1 · 재개 전에는 거부하지만 재개 후 격리본이 엄격 반환에 섞인다

[직접 재현] 모의 생산자의 state_npz_sha256 누락·null·오류 각각에서 완료 0, 배치 rc=1, 엄격 반환 rc=2, 재개 3팔 재호출이었다. 기존 done의 JSON 해시까지 다시 맞춘 1팔 변조도 세 경우 모두 해당 1팔만 재호출해 복원했다. 정상 Stage 1 단독과 Stage 2 단독 각 3/3, 합본 6/6은 BUNDLED_OK였다.

- 12c_s101과 10c_s303 각각에 JSON 변경, NPZ 1비트 변경, NPZ 부재, 해당 팔 전파일 삭제, 생산자 해시 3종 오류를 적용했다. 14/14 모두 rc=2였고 기존 tar·manifest·SHA 목록은 남지 않았다. 미등록 JSON·done도 각각 거부했다. 별도 부분 반환은 partial_incomplete였다.
- **최소 반례**는 6팔 정상 → 12c_s101 JSON의 phi_deformed_j_load를 합성값 0.999로 변경 → 엄격 반환 거부 → 같은 폴더에서 Stage 1 재개 → 엄격 반환이다. 1팔만 재실행해 최상위 원본이 복원됐다. 그런데 rc=0·verified_complete인 tar에는 검증된 6개와 함께 `partial/.../w1g_m3_mu25_v0025_12c_s101.json`이 있었다. 이 7번째 영수증에는 0.999가 남았고 체크섬 목록에도 포함됐다. 최상위 6개가 잘못됐다는 증거는 없다.

[정적 추론] w1g_run.sh L481–484는 이전 파일을 partial/로 옮긴다. L794–835는 활성 경로를 검사하고 L863–880은 하위 파일까지 수집한다. **최소 수정**은 엄격 반환의 수집 목록에서 partial/을 제외하고 검증된 팔의 영수증만 허용하는 것이다. 격리본은 부분 반환에만 남긴다. 재개 직후 tar와 체크섬 양쪽에서 손상 사본 0건을 검증한다. 근거는 e1.json의 single_change, six_damage, resealed_digest_resume이다.

## E2 · 정상 판정문은 구분하나 중복 시드의 상충 판정을 버린다

[직접 재현] 실제 평가 함수와 봉인 G0, 합성 팔로 만든 정상 GO는 두 확인 플래그가 있을 때 rc=0·모의 제출 1회였다. 복제·태그 교환·누락·null, stage의 불리언·실수·문자열, 추가 시드, 비유한 값, 하위 HOLD 등을 포함한 32건은 모두 rc=2·제출 0회였다.

같은 평가 함수로 s202 수송 상대차 10% 동률인 SCIENTIFIC_HOLD와 5%인 GO를 만들었다. 합성 상위 GO의 seeds 객체에 두 s202 항목을 함께 넣고 순서만 바꿨다.

| 같은 키의 출현 순서 | rc | 모의 제출 |
|---|---:|---:|
| s202 HOLD → GO | 0 | 1 |
| s202 GO → HOLD | 2 | 0 |
| 내부 seed_tag가 s101 → s202 | 0 | 1 |
| 내부 seed_tag가 s202 → s101 | 2 | 0 |

[정적 추론] w1g_run.sh L644–648의 json.loads가 마지막 값만 남겨 L654–692에서 충돌 여부를 알 수 없다. 이는 변형한 입력을 읽는 실행 블록에서 재현했다. 동결 평가기의 정상 출력에는 이 중복이 없다. 상충하는 하위 HOLD가 있어도 다음 단계에 진입할 수 있어 차단한다. **최소 수정**은 object_pairs_hook 등으로 객체를 만들기 전에 중복 키를 거부하고 위 네 경우 모두 rc=2·제출 0회를 검증하는 것이다. 근거는 e2.json의 adjacent이다.

**T4-N01 · P2 비차단**. L685–687의 기본값 False 때문에 z_alignment_tested, contact_area_gated, auto_rerun_on_recontact를 하나씩 삭제하면 각각 rc=0·모의 제출 1회였다. 명시적 true는 모두 거부됐다. 누락은 명시적 거짓과 구분하도록 세 필드의 존재도 확인하기를 권한다. 이 관찰만으로 과학 판정이 뒤바뀌지는 않았다.

## E3 · 반입과 잠금

- [원자료 대조] practice_27.zip 6,299,891 B, SHA-256 `b7ec05ec472b94413dd0c4d0447e918cd89b4b5cc5e7e8c0c95d8035d8c81211`. 957멤버, 자체 제외 956/956, stable patch-id 및 단계별 트리 136/136, 독립 리뷰 ID 30/30, files/ 818/818 일치.
- [원자료 대조] 바탕 `afd05b6315a028ad68cbb7a9ecd34b26ff18227c`에서 격리 클론에 git am --3way로 적층했다. 실무 끝 `8e38db5df672a18cb8294091046c5008cb89f790`, 반입 끝 `220b3b136f046cda60fd7fa5dd63e1e12ed66cd7`, 공통 트리 `000f7ef81593a4d8a5789692c15f778c89b5828e`다.
- [원자료 대조] #132 대비 평가기 3파일과 잠긴 생산자 3파일, Wave 1F 도구·봉인, 사전등록 v2.2, 코팅 자산, 공유 기록 3종은 무변경이다. #133의 직전 리뷰 ID 보존, #134는 블록 시험만, #135는 셸과 붙여넣기 블록만 변경했다. 요청서의 크기와 SHA 6/6 일치. 두 실행 파일은 SYNC_OK, 금지 표지·경로·본문 느낌표·TAB·CR·BOM 검출 0건이다.
- [직접 재현] Python 3.12.3, -B -W default. #134에서 test_05의 DECL_MODE=missing만 실패했다. #135는 평가기 20, 블록 5, Wave 1F 13건 모두 통과했다. 직전 runner_replay, eval_replay, window도 그대로 실행했다. 기존 W1GT-01..06과 T2-N01 종결을 유지한다. 독립 e1, e2는 각각 연속 두 번 출력 바이트가 일치했다.

## 재현과 한계

증거 폴더의 스크립트를 빈 작업 폴더에 복사한다. 입력 변수는 순서대로 이번 ZIP, 읽기 전용 로컬 기준 리포, 직전 입력 ZIP과 직전 리뷰 ZIP이다. 셸 검사는 Bash·NumPy가 있는 로컬 POSIX 환경에서 가짜 스케줄러와 합성 생산자만 사용했다.

```sh
python -B intake.py "$INPUT27" "$SOURCE"
python -B history.py "$INPUT26" "$INPUT27" "$PREVIOUS_REVIEW" > history.json
python -B locks.py iso > locks.json
python -B suites.py iso export
python -B suites.py iso red red.json
python -B suites.py iso green green.json
python -B prior.py iso runner_replay eval_replay window
python -B repeat.py e1 e2
```

실무 인계와 독립된 Codex 로컬 검증이다. 실제 CPU·GPU 생산 실행, 현장 제출, 원격 접속, 원본 변경, push, 금지 자료 열람은 0건이다. [미확인] 실제 장치·스케줄러 동작, 외부 NPZ 실물과 생산 수치. 이 판정은 도구 동결에 한정한다.

`DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014` · `physics_result=false` · `stage3_go=false` · `three_dimensional_go=false` · `z_alignment_tested=false` · `contact_area_role="diagnostic_only"` · `contact_area_gated=false`
