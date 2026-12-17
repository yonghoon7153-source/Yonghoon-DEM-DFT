[CODEX 독립 리뷰] W1H-V07-RECHECK-1216 — HOLD
요청: docs/reviews/rebuttal_w1h_v07_recheck_request_20261216.md

**[추론] v0.7 직접 Python API의 판정과 12c 재사용 결속 채택을 보류한다.** 새 P1은 한 원인이다. 합성 영수증에서 음수 KE가 두 관문을 모두 통과하고, 0이 아닌 12c 재계산 차이가 정확 일치로 받아들여진다. 두 입력 모두 v0.6은 거부했다. 비차단 P2 3건과 P3 2건을 따로 적었다.

**[추론] CLI 경로에 닿는 새 P1은 확인하지 못했다.** A-10의 `post_v07/` 불채택 조건은 이번 반례로 발동하지 않는다. 미열람 상태로 보존한다. 평가에는 별도로 Codex GO와 1저자 GO가 모두 필요하다. 이번 종합 판정은 그 GO를 주지 않는다. 결과를 열거나 재실행하라는 지시도 없다.

[원자료 대조] 도구 기준은 `5b0a0ba95f16fbc6e195ff664945f4baeacb3f74`, Q5의 fix1만 `cfbe44e6c1665e8b36b177337a8e1a061d7ecdd1`이다. 요청서 §0·§1의 변경과 §2 처분, Q5만 검토했다. H는 `scripts/suyoung_3d_wave1h.py`, G는 동결 `scripts/suyoung_3d_wave1g.py`다. 증거는 `docs/reviews/codex_w1h_v07_recheck_evidence_20261216/`에 있다. 아래 출력명은 그 안의 `posix/` 기준이다. TECH는 `TECH_ERROR`를 뜻한다.

## 지난 지적과 재개방 항목

| ID | 판정 | 근거 |
|---|---|---|
| H6-P101 | 부분 | [직접 재현] 숫자 튜플·수송 동률·12c 튜플은 차단했다. 다른 형을 글로 받아 숫자 검사를 건너뛰는 H7-P101이 남는다. |
| H6-P201 | 부분 | [직접 재현] 원래의 거부형 숫자 변환과 배열 예외는 닫혔다. 최상위 형 조회와 반환 단계 예외가 남는다. H7-P201. |
| H6-P202 | 닫힘 | [직접 재현] 깨진 stderr에서 주·하위 해석기 모두 상태 2를 반환한다. |
| H6-P301 | 닫힘 | [원자료 대조] 요청서 §3의 변경 범위를 Wave 1H로 한정했다. |
| W1HV06-P2-01 | 닫힘 | [직접 재현] 버퍼 유무 모두 끊긴 파이프의 기록값과 종료값이 2다. |
| W1HV06-P2-02 | 닫힘 | [직접 재현] 시작 전에 닫힌 출력으로 갈 글은 다른 스트림에 섞이지 않는다. |
| W1HV06-P3-01 | 닫힘 | [직접 재현] test_67의 숫자 배열 상태와 api.py의 문자열 배열 상태 모두 TECH다. |
| H5-P102 | 부분 | [직접 재현] 확장 수치형·배열·튜플은 거부한다. 정수 칸의 글 하위 형은 H7-P101에 걸린다. |
| H5-P202 | 닫힘 | [직접 재현] 도움말과 사용법의 깨진 양쪽 스트림 잔여를 닫았다. |
| H4-P101 | 부분 | [직접 재현] JSON에서 원문을 보존한다. API에서 기록처럼 읽히는 글 내부는 빠진다. |
| H4-P201 | 닫힘 | [직접 재현] 출력 경로와 닫히거나 끊긴 표준 스트림 반례는 모두 차단했다. 열린 비차단 파이프는 별도 한계다. |

[추론] 11건 중 7건 닫힘, 4건 부분, 전부 열린 항목은 없다. 같은 원인을 재개방 항목마다 새 지적으로 중복 집계하지 않았다.

## Q1 · FIX-1과 새 H7-P101 (P1, 직접 API 한정)

[직접 재현] `api.stdout`에서 원래의 `Reading('-1e-400')`은 `raw_number_type`이다. 이 짝의 기계 비교·수송 비교·파일 확인을 건너뛰고 다른 시드 파일 2개만 확인했다. 보통 튜플은 필수 칸 오류를 유지한다. 5.10 대비 4.59의 16행 곱은 유리수로 정확히 경계에 있어 수송 HOLD다. 한 행만 4.5900000000000001로 올린 고정밀 원문과 튜플은 모두 TECH다. `nested.stdout`의 12c 튜플도 결속되지 않았다.

**[직접 재현] 같은 내용의 기록을 전달하는 방식만 바꾸면 v0.7에서 판정이 바뀐다.** 재현은 `python3 -B -W default "$E/fields.py"`와 `python3 -B -W default "$E/nested.py"`다. 공식 고정물의 임시 사본과 합성 상태 파일 4개를 썼다. 실제 14c 입력은 쓰지 않았다.

| 입력 | 기대 | v0.6 → v0.7 실측 |
|---|---|---|
| h1 원본에 `ke_am_over_wext_target=Decimal("-1e-400")` | TECH, 숫자 비공개 | [직접 재현] 일반 dict는 두 판 모두 TECH다. |
| 위 dict를 `Record(str)`로 감싸 `__class__=dict`로 보이게 하고 같은 dict의 조회와 순회를 전달 | TECH, 숫자 비공개 | [직접 재현] `record-tiny`는 TECH → **GO/GO, FULL**이다. 네 파일을 확인하고 h1 완료는 TECH로 내면서 `both_go=true`, `numbers_withheld=false`, 비교값 공개와 별도 12c 자격 등록 지시를 냈다. |
| 12c `c1r_roll`에 `EXACT_FULL_F64`, `rel_tau2_raw=Decimal("1e-400")`를 두고 아래처럼 전달 | 일반 dict와 같은 TECH | [직접 재현] `text-as-record`는 원문 언더플로 거부 → **OK, 사유 없음**이다. 일반 dict는 두 판 모두 TECH, 진짜 0은 OK다. |
| `nonfinite_count`에 정수 형으로 보이는 글 `"0"` 또는 정수 변환을 제공하는 `"0.9"`, `voxel_load.downsample_used`에 같은 형 `"1.9"` | 글·비정수는 TECH | [직접 재현] 두 판 모두 GO/GO다. 뒤 두 값의 정수 변환을 각각 4회와 2회 호출했다. 일반 문자열 `"0"`과 `np.str_("0")`은 TECH다. 이 경로는 기존 잔여다. |

```python
# nested.py의 작은 반례. y는 정상 12c 재계산 사본이다.
class TextMap(str):
    __class__ = dict

source = y["c1r_roll"]
source.update(status="EXACT_FULL_F64", rel_tau2_raw=Decimal("1e-400"), abs_phi_raw=0.0)
x = TextMap("carrier")
x.get, x.items = source.get, source.items
y["c1r_roll"] = x
```

[원자료 대조] H 746–750·945–980행은 실제 형으로만 내려가며 모든 str 하위 형을 글로 처리한다. 반면 H 1771–1780·2597행의 `isinstance(..., dict)`와 G 308–309·1353–1360행의 정수 검사는 객체가 내세우는 형도 받아들인다. H 2753·2961–2986행에서 반환용 완료 분류는 두 관문을 합친 뒤 계산한다. [추론] 글끼리 비교할 때의 사용자 정의 동작을 허용한 §2로는 숫자나 기록으로 읽히는 이 사례를 덮을 수 없다. 최상위와 중첩 기록 모두에서 검사한 값과 소비할 값을 통일해야 한다. 예를 들어 API 입구에서 정확한 기본형 컨테이너만 순회하고 허용한 글 하위 형은 기본 str로 바꾼 사본을 모든 검사에 일관되게 쓰거나, 필요한 글 형만 명시 허용한다. 동결 G와 판정 문턱은 그대로 둔다.

[직접 재현] `fields.stdout` 끝의 두 실제 `main(argv)` 호출은 JSON 숫자 `-1e-400`과 `1e-400`을 각각 영수증과 12c 재계산에 넣었다. 둘 다 rc 2, 숫자 비공개, 양 시드 비교 칸 전부 null이다. 글·소수 개수와 잘못된 다운샘플도 거부했다. [원자료 대조] H 477–516행의 JSON 판독은 사용자 정의 형을 만들지 않는다. [추론] H7-P101은 Python 객체를 직접 넘겨야 재현된다.

## Q2 · FIX-2와 H7-P201 (P2)

[직접 재현] `api.stdout`·test_67에서 거부된 KE와 수송 행의 float 하위 형 호출은 0회다. object 배열의 넘침, 상태와 꾸림 해시 배열의 비교 예외는 TECH로 회수했다. 정상 글, 과학적 HOLD, 비관통, 완료 분류 대조는 유지됐다. [추론] 수송 행에 형 코드와 `row_storage_off_precision`을 함께 두는 처분은 타당하다. 후자는 저장 가능한 값이 없다는 뜻이며 거부된 값의 정밀도를 수치로 읽었다는 뜻은 아니다.

[직접 재현] H7-P201은 `fields.py`의 `unload-map`과 `bad-root`다. `voxel_unload=TextMap("u")`만 넣었다. 기대는 최소한 반환 기록을 남기고 동결 검사 예외면 해당 짝 TECH다. 실제는 H 2985 → 2774 → G 1080행에서 `AttributeError`가 밖으로 나가 반환 기록이 없다. 두 판에서 같다. 별도로 거부할 최상위 객체의 `__class__` 조회는 기대 0회, v0.7 실측 1회이고 결과는 TECH다. [추론] 최상위 검사도 실제 형을 먼저 확인하고, 탈압 상태 함수에는 검증한 보통 dict 또는 명시적 결측만 넘기는 편이 좋다. 이 예외만으로 잘못된 GO가 나온 사례는 없다.

## Q3 · FIX-3·5와 표준 스트림

[직접 재현] `python3 -B -W default "$E/pipes.py"`의 정상·시작 전 닫힘·읽는 쪽 단절·양쪽 닫힘 조합 40건이 기대와 같았다. 쓸 곳이 한 곳 남으면 고정 JSON 한 건만 썼고 양쪽 모두 닫히면 기록 없이 2로 끝났다. `cli.stdout` 28행 중 바뀐 것은 23·25·27행의 종료값 120 → 2뿐이다. test_52·58·65·68·69도 통과했다. [미확인] 실제 Python 3.14와 NumPy 조합.

**H7-P301 (P3) · 가득 찬 비차단 파이프.** [직접 재현] `pipes.stdout` 마지막 6행과 `full06.stdout`을 대조했다. 읽는 쪽을 열어 두고 쓰기 쪽에 더 쓸 공간이 없을 때 기대는 실패 기록과 rc 2다. 버퍼 모드는 v0.7에서 세 경우 모두 기대대로다. `-u` 모드의 도움말과 `--check-w1h`는 추가 출력 0바이트로 rc 0, 사용법 오류는 기록 없이 rc 2다. 비버퍼 결과는 v0.6과 같다. [추론] 닫힘과 단절은 종결했다. 비차단 출력은 지원 범위를 명시하고 호출자가 정상 JSON의 존재도 확인하는 편이 좋다. 과학 판정 변경은 관찰하지 않았다.

## Q4 · FIX-4, §2와 A-10

[원자료 대조] `4934665d8` 대비 H +322/−83, 시험 +540/−0, 등록 +2/−0이다. scripts의 다른 트랙 변경 3건은 이름만 대조했다. §3의 “Wave 1H 관련 변경”이라는 한정은 scripts에 대해 타당하다. 동결 G와 생산자 셋의 바이트가 같고, 자료 전체는 Git 트리 ID `f2f47e3c0cb1807650570b8fa16fdfec8f19bd86`가 같다. 제한 자료를 열지 않았다. [직접 재현] 계획 해시는 `9854bf4d195f7fffcbca86d7cc26a94575773e0fdd1d993e56296aa791e8bd56`이고 허용 범위 17개와 코드 723개가 같다.

[추론] 호출자 문맥 인자를 데이터 기록과 구분하고, 완료 분류를 안전한 입력에만 수행하며, 수송 행의 고정 코드를 유지하는 처분은 받아들인다. 글 하위 형이 숫자 칸에 못 들어간다는 문장은 H7-P101 수정 전에는 성립하지 않는다. CLI의 정상 생산자 형식, 판정 우선순위나 문턱 변경은 발견하지 못했다. [직접 재현] 경계·생산자 형식 토큰 196,324 + 1,008 + 28,692 = 226,024개 중 경계 토큰 225,016개에서 반올림으로 뒤집힌 값을 수용한 건수는 0이다. 생산자 형식 1,008개도 역전 0이다. `trace.stdout`의 GO·HOLD·비관통 세 대조와 숫자 접근 경로는 판 줄 외에 같았다. 42행 숫자 대조는 3행에서 사유 코드와 저장 자릿수 표시만 변했다.

**H7-P302 (P3) · 순회 비용의 단위.** [직접 재현] `nested.py`에서 자기 참조는 형 오류, 1만 겹 단일 경로도 정상 종료했다. `x=0`에서 `x=[x,x]`를 16회 반복하면 서로 다른 리스트 16개에 잎 검사 65,536회다. [원자료 대조] H 943–979행은 현재 경로에 있는 객체만 기억한다. [추론] 고유 객체 수에 선형이라는 해석은 성립하지 않는다. “공유를 펼친 입력 크기와 생성한 오류 경로 문자열 총길이에 비례”로 범위를 적으면 충분하다. JSON의 독립된 노드에는 이 공유가 없다.

[원자료 대조] A-10은 CPU 네 단계의 병행 실행과 미열람 보존을 허용하고, 같은 run id와 의존성·완료 표지를 요구하며 평가와 결과 열람을 뒤로 둔다. [추론] 이 순서는 타당하다. **CLI에 닿는 새 P1이 없다는 판단과 평가 GO는 별개다.** [요청자 보고] v0.1의 12c 재계산 둘은 채택하지 않고 v0.2–0.6 CPU 산출은 없다. 12월 17일 fix1으로 CPU 네 단계를 제출했고 평가는 내지 않았다. [미확인] 실제 작업 상태, 파일·실행 ID, 결과 및 미열람 이력. 서버에 접속하지 않았다.

## Q5 · fix1 발사 전 확인

**[추론] 보고된 일곱 잡 상태에서 HELD에 한정한 대기열 대체는 수용한다. 가능한 모든 다른 잡 상태를 걸러낸다는 주장은 성립하지 않는다.** 당시 제출이 잘못됐다고 볼 직접 증거는 없다. [미확인] 실제 제출 순간의 회계·대기열 일치 여부.

[원자료 대조] 추가본은 별도 가지의 추가 파일 최초 커밋으로 고정했다. `fixture.stdout`의 fix1 블록 SHA-256은 `5e5f5fd1bc9b7642884342a00c2b49460a25ab392d75cba6b707ddc3a9e73ae3`, 시험은 `f176535ce49e84e3e87aaa3e814c8089fde0234669a29edc2de915fc0ecb861e`이다. [직접 재현] `(cd "$B/red" && "${p[@]}" -c 'import sys,pathlib; s=pathlib.Path(sys.argv[1]).read_text(); exec(s[:s.index("for args,fd in")] + s[s.rindex("for args,fd in"):])' "$root/$E/pipes.py")
bash "$F/fix1_tests/test_fix1.sh"` 17/17 통과. 이전 블록은 시간 창에서 보류 셋이 빠지자 STOP했다. 고친 블록은 번호 조회와 대기열 단독 경로 모두 통과했다.

[직접 재현] 추가 명령은 `python3 -B "$E/queue.py" "$F/w1h_v07_block_1_prepare_fix1.txt"`다. 블록에서 원래 환경 함수와 312–324행의 보류 행 재검사만 꺼내 서로 독립적으로 가짜 응답을 넣었다. `queue.stdout`의 `check_rc`는 첫 검사, `held_recheck_rc`는 보류 셋의 후속 검사다. 실제 제출·취소 명령은 실행하지 않았다. 41개 중 보수적인 STOP 기준과 첫 검사 차이는 11개이고, 그중 5개를 후속 검사가 막았다. 뒤의 6개에는 별도 이름이나 배열 형식처럼 기본 일곱 잡 밖의 한계도 포함한다.

- [직접 재현] 보류 셋 각각의 소실·의존 대기·다른 이름은 대기열 단독 경로에서 모두 STOP이다. 완료·실행 기대에는 대체하지 않았다. 완료의 실패 코드, 조회 명령 실패, 등록된 이름의 추가 일반 정수 잡도 STOP이다. GPU 팔 하나의 실행 지속 또는 정상 완료, 이미 취소된 보류 잡은 허용했다.
- [원자료 대조] 88–103행에서 HELD는 PENDING과 JobHeldUser의 조합 또는 이미 CANCELLED인 경우다. 회계가 있어도 이 분기에서 종료 코드는 검사하지 않는다. [추론] 대기 중인 잡의 대체 행에 종료 코드가 없다는 점 자체로 기준이 느슨해지지는 않는다. 종료 코드를 요구하는 완료 분기는 분리돼 있다.
- **H7-P202 (P2) · 서로 다른 관측의 조합.** [직접 재현] 같은 명령의 `id_*_rename` 세 건은 회계 이름은 맞되 대기열 이름만 다르다. STOP을 기대했지만 함수는 rc 0이다. 파티션만 다르거나 취소 회계와 의존 대기가 공존해도 rc 0이다. 이 다섯 경우 후속 재검사는 rc 2다. 반면 `window_failed_id_ok`·`acct_window_duplicate`처럼 한 완료 잡이 창 조회에서 실패인데 번호 조회에서 정상인 경우, `completed_live_pending`처럼 완료된 것으로 읽은 CPU 잡이 대기열에 다시 대기 중인 경우는 두 검사 모두 0이다. [원자료 대조] 88행에서 마지막 회계 행을 쓰고 95행에서 큐의 사유만 가져온다. 195–206·312–324행은 보류 셋만 다시 본다. [추론] 불일치가 있으면 같은 ID를 재조회하고 해소되지 않으면 중지한다. 서로 다른 시점의 조회만으로 당시 실행 오류를 단정하지 않는다.
- **H7-P203 (P2) · 추가 잡의 검색 범위.** [직접 재현] 같은 명령의 `old_name_array`와 `old_name_array_range`는 등록 이름 `w1h2_eval`의 추가 큐 행에서 정수 ID만 `500000_1` 또는 `500000_[1-3]`으로 바꿨다. STOP을 기대했지만 둘 다 rc 0이다. 목록에 없는 `w1h2_extra`도 0이다. [원자료 대조] 108–110행은 이름 목록과 정수 ID를 요구하고 207–208·305–306행의 별도 검사는 v0.7 이름에 한정된다. [추론] 등록 명칭의 예기치 않은 ID 형식도 중지시키고, 이름 목록 밖은 확인하지 못한다고 명시한다. [미확인] 실환경에서 해당 형식이나 충돌이 존재했는지 여부.

## 실행과 증거

[직접 재현] 로컬 Python 3.12.3, NumPy 2.5.5로 CPU 시험과 합성 대조만 수행했다. `2bb61c9b1`에서 시험만 +445행이고 v0.6에서 66–69번 네 건 실패, 두 건 건너뜀을 재현했다. `a1bb22b0c`에서 구현과 함께 67·68번 하위 사례를 보강했다. `eec6b6ffe`가 등록 두 행을 추가했다. 고정 핀의 기본 시험은 72 통과·2 건너뜀, 확장은 74/74, 동결 G는 20/20이다. 네 공식 시험 로그의 경고는 0이다. `audit.stdout`에 지문·시험 변경·기존 출력 차이를 남겼다.

[직접 재현] 아래는 리포 루트 기준 명령이다. `B`는 리포 밖의 빈 작업 폴더다. Git 자료 대조와 적색 사본 작성은 로컬 Git·Python으로, POSIX 시험은 전용 가상환경에서 수행했다. `fixture.py`는 추가본 시험에 필요한 옛 블록도 고정 지문으로 대조한다. 서버 블록 전체를 실행하지 않는다.

```bash
E=docs/reviews/codex_w1h_v07_recheck_evidence_20261216
P=docs/reviews/codex_w1h_v06_recheck_evidence_20261216
V=docs/reviews/codex_w1h_v05_recheck_evidence_20261216
R=docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215
F="$B/fixture"
git fetch origin claude/stoic-knuth-NObVQ-backup
git merge-base --is-ancestor 5b0a0ba95 FETCH_HEAD
git switch -c codex/review-w1h-v07-recheck-1216 5b0a0ba95
git fetch origin claude/sdcp-dem-manuscript-si-pqwtv8
D="$R/v07_fix_evidence_20261216/server_block"
git log -1 --format=%H --diff-filter=A FETCH_HEAD -- "$D/W1H-V07-RECHECK-1216_addendum_fix1.md"
git diff -U2 4934665d8 5b0a0ba95 -- scripts/suyoung_3d_wave1h.py "$R/preregistration_draft.md"
git rev-parse 4934665d8:docs/data 5b0a0ba95:docs/data
python -B "$E/red_tree.py" "$B/red"
python -B "$E/fixture.py" "$F"
sha256sum scripts/suyoung_3d_wave1h.py scripts/test_suyoung_3d_wave1h.py scripts/suyoung_3d_wave1g.py scripts/suyoung_3d_am_benchmark.py scripts/suyoung_3d_stage4_dev.py scripts/additives.py
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
unset W1H_HEAVY PYTHONUNBUFFERED
p=(python3 -B -W default)
root=$PWD
(cd "$B/red" && "${p[@]}" "$root/$P/red_launch.py")
"${p[@]}" scripts/suyoung_3d_wave1h.py --check-w1h
"${p[@]}" scripts/test_suyoung_3d_wave1h.py
W1H_HEAVY=1 "${p[@]}" scripts/test_suyoung_3d_wave1h.py
"${p[@]}" scripts/test_suyoung_3d_wave1g.py
for f in api cli; do "${p[@]}" "$P/$f.py"; done
for f in count_boundaries trace_gate_reads; do "${p[@]}" "$R/v05_fix_evidence_20261216/$f.py"; done
for f in numeric_cases streams binding compare; do "${p[@]}" "$V/$f.py"; done
"${p[@]}" docs/reviews/codex_w1h_fix_recheck_evidence_20261215/verify.py
"${p[@]}" "$V/prior.py" probe
sed 's/v0\.5/v0.7/g' "$V/prior.py" > "$B/current.py"
"${p[@]}" "$B/current.py" boundary
for f in fields nested pipes; do "${p[@]}" "$E/$f.py"; done
(cd "$B/red" && "${p[@]}" "$root/$E/fields.py" && "${p[@]}" "$root/$E/nested.py")
bash "$F/fix1_tests/test_fix1.sh"
python3 -B "$E/queue.py" "$F/w1h_v07_block_1_prepare_fix1.txt"
python -B "$E/audit.py"
```

[직접 재현] `full06.stdout`은 적색 사본에서 `pipes.py`의 마지막 비차단 6건만 분리 실행한 출력이다. 로그의 고정물은 승인된 12c 대조 사본과 합성 입력이며 개발 자료 표지와 `physics_result=false`, `stage3_go=false`, `three_dimensional_go=false`, `z_alignment_tested=false`, `contact_area_gated=false`, `contact_area_role=diagnostic_only`를 확인했다. [미확인] 실제 14c 수치와 CPU 산출의 타당성, 계산 서버와 GPU 동작, 요청자가 보고한 다른 Python 판·변이 전수 결과. 제한 경로는 검색 대상에서도 제외했다.
