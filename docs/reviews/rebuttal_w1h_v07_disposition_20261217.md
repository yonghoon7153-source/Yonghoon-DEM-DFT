# W1H-V07-RECHECK-1216 처분표 — Codex HOLD (새 P1 1 = 직접 API 한정 · CLI 새 P1 0) (2026-12-17)

- 요청서 = `docs/reviews/rebuttal_w1h_v07_recheck_request_20261216.md` (리뷰 핀 `5b0a0ba95` · fix1 덧붙임 = `cfbe44e6c` · 붙인 글 = `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v07_fix_evidence_20261216/server_block/W1H-V07-RECHECK-1216_paste_20261217.txt`)
- 판정문 = `docs/reviews/codex_review_w1h_v07_recheck_20261216.md` · 증거 = `docs/reviews/codex_w1h_v07_recheck_evidence_20261216/` (Codex 한 창 · agy = 토큰 소진)
- 이 문서 = 반입 기록 + 처분 (1저자 결정 전).  표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인 = 판정문의 것 그대로.

## 0. 반입 · 재현

- ZIP `CODEX_W1H-V07-RECHECK-1216_review.zip` sha256 `a5822755b32d399601b1911cdfcb79a41e112d1726b3034f029e838dac912324` · 안의 sha256 목록 64/64 같음 · 패치 하나 (Codex 로컬 커밋 `bbd603ef6`) · stable patch-id `619b9eeacf727ac5fe5982d4b144e35298850b84` = `PATCH_IDS.txt` · 바탕 `5b0a0ba95` · 반입 = `git am` → ``514c35f60`` (판정문 + 증거 60 파일 · 그 밖 경로 0 · 주소 · 계정 · 개인 경로 · 제한 자료 경로 문자열 0 = 여기서 확인).
- 우리 트리 재현 (Python 3.13.18 · NumPy 2.5.3 · Codex = 3.12.3 · 2.5.5 · 도구 = 리뷰 핀과 바이트 같음): `fields.py` · `nested.py` · `fixture.py` · `queue.py` 의 출력이 Codex 의 `posix/*.stdout` 과 **바이트 같음** (판정값 차이 0).  나머지 증거 (`pipes` · `api` · `cli` · `probe` · 시험 74 · 동결 1G 20) 는 여기서 다시 돌리지 않음 [미확인 · Codex 보고].

## 1. 지난 회차 항목 (11) — 닫힘 7 · 부분 4

| Codex | 원장 | 판정 | 처분 |
|---|---|---|---|
| H6-P101 | `W1HJC-P101` | 부분 | 재개방 · 잔여 = `W1HKC-P101` |
| H6-P201 | `W1HJC-P201` | 부분 | 재개방 · 잔여 = `W1HKC-P201` |
| H6-P202 | `W1HJC-P202` | 닫힘 | verified |
| H6-P301 | `W1HJC-P301` | 닫힘 | verified |
| W1HV06-P2-01 (agy) | `W1HJA-P201` | 닫힘 | verified |
| W1HV06-P2-02 (agy) | `W1HJA-P202` | 닫힘 | verified |
| W1HV06-P3-01 (agy) | `W1HJA-P301` | 닫힘 | verified |
| H5-P102 | `W1HIC-P102` | 부분 | 재개방 · 잔여 = `W1HKC-P101` (정수 칸의 글 하위 형) |
| H5-P202 | `W1HIC-P202` | 닫힘 | verified |
| H4-P101 | `W1HHC-P101` | 부분 | 재개방 · 잔여 = `W1HKC-P101` (API 에서 기록처럼 읽히는 글) |
| H4-P201 | `W1HHC-P201` | 닫힘 | verified (열린 비차단 파이프 = `W1HKC-P301`) |

## 2. 새 항목 (6)

| 원장 (Codex) | 등급 | 무엇 | 처분 (1저자 결정 전) |
|---|---|---|---|
| `W1HKC-P101` (H7-P101) | **P1** · 직접 API 한정 | str 하위 형이 `__class__` 로 dict · int 를 흉내 내면, 형 검사 (실제 형 순회 = 글) 와 소비 (`isinstance` · `.get` · `.items` · `int()`) 가 갈린다 → h1 KE `-1e-400` 이 GO/GO · FULL · 12c `rel_tau2_raw 1e-400` (EXACT_FULL_F64) 이 OK · 정수 칸 `"0.9"` GO/GO.  CLI (JSON) 는 둘 다 rc 2 | **FIX-1** (§4) |
| `W1HKC-P201` (H7-P201) | P2 | `voxel_unload` 에 흉내 객체 하나면 `AttributeError` 가 밖으로 (반환 기록 없음) · 최상위 `__class__` 조회 1 회 | **FIX-2** (§4) |
| `W1HKC-P202` (H7-P202) | P2 | fix1 잡 검사가 서로 다른 조회의 어긋남 (큐 이름 · 파티션 · 창 ↔ 번호 조회 · 완료인데 큐에 대기) 을 못 봄 | 알려진 한계 — 평가 제출 (블록 4) 은 이 검사를 쓰지 않는다 (§3) · 블록 2 · 3 을 다시 쓸 일이 생기면 그때 고침 |
| `W1HKC-P203` (H7-P203) | P2 | 등록 이름의 배열 꼴 ID · 목록 밖 이름을 못 봄 | 같음 |
| `W1HKC-P301` (H7-P301) | P3 | 가득 찬 비차단 파이프에서 `-u` 모드 도움말 · `--check-w1h` = 0 바이트 rc 0 | **DOC-1** — 지원 범위 + 호출자가 정상 JSON 존재도 확인 |
| `W1HKC-P302` (H7-P302) | P3 | 순회 비용 문장 ("고유 객체 수에 선형") 이 틀림 | **DOC-1** — "공유를 펼친 입력 크기 · 오류 경로 문자열 총길이에 비례" |

## 3. 평가 (블록 4) 와 A-10 — 확인한 것

- [원자료 대조 · Codex] A-10 의 `post_v07/` 불채택 조건 (CLI 경로에 닿는 새 P1) 은 **발동하지 않는다** → CPU 넷 (418730–418733) 의 산출은 그대로 보존 · 미열람.
- 평가 = **Codex GO + 1저자 GO** 둘 다 필요 (A-10 · 블록 4 의 `--codex-go --first-author-go`).  이번 Codex 판정은 GO 를 주지 않았다 (판정문 Q4).
- [여기서 확인] 블록 4 (`w1h_eval_v07.sh`) 는 v0.7 평가기를 **CLI 로만** 부른다 (JSON 파일 → 기본형) — Codex: *"JSON 판독은 사용자 정의 형을 만들지 않는다 · H7-P101 은 Python 객체를 직접 넘겨야 재현"*.  또 블록 4 는 `w1h_expect_check` 를 쓰지 않는다 (같은 이름 큐 행 · 끝난 단계의 `.out` 표지 `TASK=… RC=0` · 아직 큐에 있으면 afterok 의존) ⇒ `W1HKC-P202` · `P203` 은 블록 4 에 닿지 않는다.

## 4. v0.8 고침 계획 (1저자 결정 전 · 시험 먼저)

- **FIX-1** (`W1HKC-P101`): API 입구에서 실제 형 (`type()`) 으로만 순회해 **정규화 사본** 하나를 만들고 (정확한 dict · list · tuple 만 들여다봄 · 허용한 str 하위 형 → 기본 `str` 사본 · 그 밖 = 지금처럼 `raw_number_type`), 그 사본을 모든 검사 · 소비 (`isinstance` 자리 · 정수 검사 · 반환용 완료 분류 포함) 에 쓴다.  최상위 · 중첩 기록 모두.
- **FIX-2** (`W1HKC-P201`): 최상위도 실제 형을 먼저 보고 (`__class__` 조회 0 회), 탈압 상태 함수에는 검증한 기본 dict 또는 명시적 결측만 넘긴다 → 동결 검사 예외 = 그 짝 `TECH_ERROR` + 반환 기록.
- **DOC-1** (`W1HKC-P301` · `P302`): 지원 범위 · 비용 문장 (README · 등록 A-11).
- **시험 먼저**: Codex `fields.py` (record-tiny · unload-map · bad-root · 정수 흉내) · `nested.py` (text-as-record) 반례를 공식 시험으로 → v0.7 에서 빨강 확인 → v0.8.
- **지키는 것**: CLI 출력 = v0.7 과 바이트 같음 (공식 고정물 · Codex `cli` · `trace` · `boundary` 증거로 대조) · 동결 1G · 생산자 셋 · 문턱 · 판정표 · 우선순위 · 계획 해시 그대로 · 등록 **A-11** = v0.8 은 API 입구만 · **평가에는 쓰지 않음** (평가는 A-10 의 v0.7 그대로 · 서버 블록 바꿈 없음).

## 5. 사용자가 정할 것 — [DEM 우선 (수영) · Wave 1H]

✅ **1저자 12-17 16:25 *"W1H 권고대로"*** = Q1 권고 범위 (FIX-1 · FIX-2 · DOC-1 · `P202` · `P203` = 알려진 한계) · Q2 (가).

- **Q1 v0.8 범위** — 권고: FIX-1 · FIX-2 · DOC-1 (시험 먼저) · `P202` · `P203` = 알려진 한계.  틀리면: `P202` · `P203` 을 지금 안 고치면, 다시 제출할 일이 생겨 블록 2 · 3 을 그대로 다시 쓸 때 같은 조합이 통과할 수 있다 (지금 평가 제출에는 닿지 않음).
- **Q2 평가 GO 를 받는 길** — 권고: (가) v0.8 뒤 Codex 한 창에 **한 요청**으로 ① v0.8 닫힘 ② 블록 4 = v0.7 CLI 평가 (A-10 그대로) 의 GO 를 함께 묻는다.  대안: (나) v0.8 없이 ② 만 지금 묻는다 (빠르지만 API P1 은 열린 채).  틀리면: (가) 는 v0.8 + Codex 한 회차만큼 평가가 늦다 (CPU 넷이 그보다 오래 돌면 실제 지연 없음) · (나) 는 Codex 가 "P1 먼저" 라고 답하면 한 회차를 더 쓴다.
