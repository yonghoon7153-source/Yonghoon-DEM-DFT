# [CODEX 독립 리뷰] W1G-TOOLS5-1213 — 평가기 동결 GO 유지 / 비식별 실행 블록 동결 GO

**W1GT-07·08과 T4-N01을 모두 종결한다.** 기존 W1GT-01..06을 포함해 8/8 CLOSED, 별도 T2-N01·T4-N01도 CLOSED다. 이번 범위에 남은 P1·P2는 없다. 동결 대상은 #139의 셸과 붙여넣기 블록이다. 실제 Stage 1·2 발사는 별도 1저자 승인 대상이다.

## F1–F3 판정

| 항목 | 직접 재현 및 원자료 대조 | 판정 |
|---|---|---|
| F1 · W1GT-07 | G1 손상 시 엄격 반환 rc=2. 1팔 재개 후 엄격 tar와 체크섬에서 partial/ 0건, 검증 영수증 6개, 추가 영수증·손상 사본 0개. | CLOSED P1 |
| F2 · W1GT-08 | s202 HOLD·GO 중복 및 seed_tag 중복 양순서 4/4에서 rc=2, 모의 제출 0회. 정상 GO에서 rc=0, 모의 제출 1회. | CLOSED P1 |
| F2 · T4-N01 | 필수 범위 필드 4개를 하나씩 삭제한 4/4와 형식·값 오류 12/12 모두 rc=2, 모의 제출 0회. | CLOSED P2 |
| F3 · 비회귀 | #138 블록 시험 6건 중 예상한 1건 실패. #139 공식 39/39 통과, 경고 0건. 평가기 3파일 바이트 동일, 잠금·동기화·위생 통과. | GO 유지 |

### F1 · 복구 전후 반환물

[직접 재현] 모의 6팔을 완료한 뒤 G1(12c_s101)의 phi_deformed_j_load를 합성값 0.999로 바꿨다. 거부 직후 기존 tar·manifest·SHA 목록은 모두 사라졌다. Stage 1 재개 시 해당 팔만 1회 호출됐고 활성 JSON은 변경 전 바이트로 복원됐다.

| 복구 후 순서 | 등급 | 검증 영수증 | 격리 경로 수 tar / SHA 목록 | 손상 영수증 |
|---|---|---:|---:|---:|
| 엄격 반환 | verified_complete | 6 | 0 / 0 | 0 |
| 부분 반환 | partial_incomplete | 6 | 2 / 2 | 1 |
| 엄격 재반환 | verified_complete | 6 | 0 / 0 | 0 |

부분 반환의 손상 영수증은 격리 전 원바이트와 일치했다. 각 tar의 실제 멤버와 자체 제외 SHA 목록을 양방향 대조했으며 소유자는 중립이었다. 하위 폴더 4곳에 추가한 JSON·done 파일 8건도 엄격 반환에서 모두 빠졌다.

- 두 단계 대표 팔에 가한 손상 14/14에서 엄격 반환 rc=2, 이전 산출물 잔존 0건이었다. 생산자 SHA 누락·null·오류 3/3은 완료 0, 배치 rc=1, 엄격 반환 rc=2, 재개 3팔 재호출이었다. 정상 단일 단계 각 3/3 및 합본 6/6은 통과했다.
- 영수증과 done의 해시를 함께 갱신하고 중복 키, NaN, 1e400, physics_result 누락을 각각 주입했다. 네 경우 모두 포장 거부, 재개 시 1팔 재호출, 불량 출력 완료 거부, 정상 복원을 확인했다.
- [정적 대조] w1g_run.sh의 _allowed_complete_file이 엄격 포장과 체크섬에 동일한 허용 목록을 적용한다. 부분 반환은 별도로 격리 기록을 담는다. 근거는 f1.json의 single_change·six_damage·d3_producer_digest 및 f1_fields.json이다.

### F2 · Stage 2 진입 판독

[직접 재현] 봉인 G0와 합성 팔을 평가 함수에 넣어 s202 수송 상대차 10% 동률 HOLD와 5% GO를 만들었다. 같은 키로 두 판정을 넣거나 내부 seed_tag를 중복시킨 경우 순서를 바꿔도 모두 거부됐다. z_alignment_tested, contact_area_gated, auto_rerun_on_recontact, contact_area_role 누락도 모두 거부됐다. 기존 음성 32건, 중복·누락 8건, 형식·값 오류 12건을 합쳐 **52/52 제출 0회**였다. 정상 대조만 모의 제출 1회였다.

[정적 대조] w1g_run.sh L674–697은 JSON 객체를 만들 때 중복 키를 차단한다. L731–738은 세 불리언의 명시적 false와 역할 diagnostic_only를 요구한다. 동결 평가기의 정상 출력에도 네 필드가 있다. 근거는 f2.json과 prior_e2.json이다.

### F3 · 반입 및 잠금

[원자료 대조] practice_28.zip 6,397,869 B, SHA-256 `ee8e593f08698811439d9162bd6af255b332eb53ab7351629c90578c689e9e4b`. 총 983멤버, 자체 제외 982/982, stable patch-id·단계별 트리 각 140/140, 독립 리뷰 ID 31/31, files/ 840/840 일치. 직전 리뷰 패치 ID `0e3c6280726dc960fb73639c69f696fd65d88708`은 #137에서 보존됐다.

- 바탕 `afd05b6315a028ad68cbb7a9ecd34b26ff18227c`에서 별도 로컬 클론에 git am --3way로 적층했다. 실무 끝 `3f1d95020b4ab7711f522cfb6760303137c1a0a6`, 반입 끝 `03e194e8a49d8c518ecbe259f348c160104d994b`, 공통 트리 `197ad17de70b32e9c365e079d8dc2d3d2a0d470a`다.
- #132·136·140에서 평가기·블록 생성기·평가기 시험 3파일이 바이트까지 일치한다. 잠긴 생산자 3파일, Wave 1F 도구·봉인, 사전등록 v2.2, 코팅 자산 및 공유 기록 3종은 무변경이다. 요청서의 파일 6개 크기·SHA 모두 일치했다. 상세 핀은 locks.json에 있다.
- [직접 재현] #138은 블록 시험만 변경했고 test_06에서 partial/ 혼입을 검출했다. #139는 w1g_run.sh와 w1g_block.txt만 바꿨다. Python 3.12.3, -B -W default로 평가기 20 + 블록 6 + Wave 1F 13건을 통과했다. SYNC_OK, 붙여넣기 복원, 생성 배치 2건 문법 및 6팔 인자 일치를 확인했다. 셸 본문과 블록의 금지 표지·경로·별칭·느낌표·TAB·CR·BOM 검출은 0건이다.

## 재현 범위

실무 인계본을 독립 로컬 클론에서 확인했다. 직전 e1.py와 runner_replay.py는 그대로, e2.py는 임시 사본의 러너 SHA만 이번 핀으로 바꿔 재실행했다. 확장 시험 f1·f1_fields·f2는 각각 두 번 출력이 바이트까지 일치했다. 증거 폴더의 스크립트를 빈 작업 폴더로 복사하고 로컬 입력을 지정한다. 셸 시험에는 Bash와 NumPy가 있는 POSIX 환경을 쓴다.

```sh
python -B intake.py "$INPUT28" "$SOURCE"
python -B history.py "$INPUT27" "$INPUT28" "$PREVIOUS_REVIEW" > history.json
python -B locks.py iso > locks.json
python -B suites.py iso export
python -B suites.py iso red red.json
python -B suites.py iso green green.json
python -B prior.py iso e1 e2 runner_replay
python -B repeat.py f1 f1_fields f2
python -B verify_findings.py
```

[미확인] 실장치·실제 스케줄러 동작과 생산 결과. 모의 생산자와 가짜 스케줄러만 사용했다. 실무 원본 수정, 원격 접속, 실제 CPU·GPU 생산 실행, 현장 제출, push, 금지 자료 열람은 0건이다.

`DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014` · `physics_result=false` · `stage3_go=false` · `three_dimensional_go=false` · `z_alignment_tested=false` · `contact_area_role="diagnostic_only"` · `contact_area_gated=false`
