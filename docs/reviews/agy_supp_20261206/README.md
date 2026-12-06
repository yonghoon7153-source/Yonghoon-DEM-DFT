# agy 보충 자료 반입 — 2026-12-06 밤

- 원본 = `claude_supp_20261206.zip` (1저자 업로드 · 9,232,204 B · sha256 `42cbd922aa33511fa837a8c4ceac4023450f7671e51e42fafa7997cb00062233` = 함께 온 `.sha256` 과 같음).  보낸 곳 = agy 실무 창 · MANIFEST 작성 12-06 22:50 KST · agy 표기 = 새 실행 · 새 계산 없음 · Rint ② 제외.
- 이 폴더 = ZIP 안 파일을 바이트 그대로 옮긴 것.  뺀 것 하나 = `03_wad/AgC_VGCF_Stage5_Mold_req01_package.zip` (2,222,427 B · sha256 `aa983b3b50ac4b8785b5fe05006c8b8bbf2f8fbf4243bae51d5b683521c8dd94`) — 요청문_01 납품 초안 묶음 (그림 PDF · PNG · SVG · CSV 둘 · README).  리포 밖에 둔다.  12-06 에 1저자가 따로 올린 묶음과 파일 6/6 해시가 같다.  `MANIFEST.json` · `SHA256SUMS.txt` 의 그 줄은 이 폴더에 없는 파일을 가리킨다.
- 위생 = agy 감사 실제 걸림 0 (`06_hygiene_audit.*`) · 우리 재검사 (사용자 경로 · IP · 이메일 · 키 · 모델 이름 · 계정 · 기관 · 사람 이름 꼴) 본문 걸림 0 (HTML 안 base64 그림 데이터의 우연 일치만).

## 1. CACOV-01 — SDCP CA coverage 재계산 (`01_cacov01_sdcp_ca_coverage/`)

12-05 12:10 KST 읽기 전용 CPU 재계산.  스크립트는 데이터 위치만 `<SDCP_DATA_ROOT>` 로 가렸고 계산 줄은 그대로다 (agy 표기).  AM_S 면 가운데 각 상이 덮은 몫 (%):

| 런 | 저장값 `cov_AM_S_add` | 재현 All_add (SE 아닌 점 전부) | **CA_only (VGCF + SDCP · PTFE 뺌)** | VGCF | SDCP | PTFE |
|---|---:|---:|---:|---:|---:|---:|
| Oct_SBE | 13.1 | 13.10 | **11.56** | 11.56 | 0 | 1.60 |
| Oct_DBE | 13.5 | 13.55 | **12.79** | 11.56 | 1.28 | 0.79 |
| Rint2_SBE | 13.1 | 13.11 | **11.56** | 11.56 | 0 | 1.60 |
| Rint2_DBE | 13.6 | 13.56 | **12.80** | 11.57 | 1.28 | 0.79 |

- 같은 런인가: 저장값 13.1 · 13.5 · 13.6 이 All_add 로 다시 나온다 (차 0.0 %p 반올림 기준) · 두께 72.534 µm · 격자 263 × 263 × 385 · 주기 경계 · `dilate_z` 1.0719 가 넷 다 같다.
- 분모 = AM_S 노출 복셀 면 3,463,946 개 (여섯 방향 · 네 침대 같은 스캐폴드).  분자 = 그 면의 이웃 칸이 해당 상으로 찬 면 수 (`binary_closing` 1 회 뒤 · 안 한 값 = `CA_only_raw` 11.24 · 12.32).
- 상 번호 = 1 SE · 2 VGCF · 3 Super P (0 개) · 4 PTFE · 5 SDCP.  agy 12-06 메모의 "VGCF = 3" 은 오타였고 이 재계산이 정정한다 (원장 CACOV-01 메모의 번호 어긋남이 이것).
- ⇒ SI 의 11.6 · 12.8 % = PTFE 를 뺀 CA (SBE = VGCF · DBE = VGCF + SDCP) · 같은 런.  옛 표의 13.1 · 13.5 % = 탄소 + PTFE (SE 아닌 점 전부).  원장 `CACOV-01` = 이 반입 커밋으로 claimed_fixed (다음 커밋).

## 2. 수영 2D 판단 자료 (`02_suyoung_2d_decision_package/`)

- Step A-2C 19 팔 + 교차 대조 1 = 20 폴더의 `arm_meta` · `receipt` · `result` JSON + 요약 셋.  큰 `trace.csv` 는 빠졌고 원 묶음 sha 는 메모 머리에 있다.  전부 개발 자료 · `do_unload=False` (가압만).
- agy 12-05 권고 (메모 §2): **K10 g24 = 안 A** (2D 종결 · g24 안 돌림 · 3D 로) · **K02 탈압 = 안 A** (가압만으로 마감 · 탈압 · 되튐은 3D Wave 1C 에서).
- ⚠ 우리 결정안 초안 (`docs/reviews/suyoung_2d_k10g24_k02unload_decision_20261206.md`) 은 두 건 다 "돌린다" 를 권고한다 — 권고가 엇갈린다.  agy 반박과 1저자 결정에서 가른다 (그 문서 Q0).

## 3. W_ad (`03_wad/`)

- `wad_dem_report_stage1_to_8.html` (8,834,213 B · sha256 `566035e84a97a6f90fe5acde220387b10e6ea91413f2d3a92d2a5893fa964f6d`) = W_ad Stage 1–8 연구 노트 (그림 8 개 내장).
- ① 23 런 R7 = ibb 잡 395821 (CPU 20 · 12-06 18:31 KST 제출 · 18:32 RUNNING · 22:45 회수 결과 없음 · 예상 끝 12-07 00:50–01:20 KST [agy 추정]) — `wad_ibb_395821_status.md`.
- Stage 8 원자료 2.85 GB = 목록 + sha256 만 (97 파일 · 2,993,635,339 B).
- 요청문_01 패널 b: 프레임 8 개 (s101 무바인더 · 1× × 그립 변위 0 · 0.05 · 0.10 · 0.20 µm) + 측정 방법 (스크립트 · 식 · 원값).  초안 패널 b 숫자 (균열 124 · 211 nm · 잔류 Ag–C 130 · 45 nm) = 0.20 µm · 가운데 슬랩 y 0.75–1.25 µm · 입자 중심 백분위 (p95 · p05) 차.  같은 정의를 전체 상자로 넓히면 무바인더 균열 64.6 nm (단면이 구불어서) · 1× 184.5 nm.
- 0.05 · 0.10 µm 으로 다시 그릴 때 위 · 아래 조각을 가르는 문턱 = 0.5 × 그립 변위 (agy 메모 §주의 3).  다시 그리기 = 1저자 GO 뒤.

## 4. 믹서 B2 (`04_mixer_b2/`)

- B2S3U (잡 384761) = 48 h 제한 TIMEOUT · 214/234 프레임 · `TECH_MISSING_TIMEOUT`.  B2S3C (384762) = COMPLETED 234/234 이지만 라이브 종결 창 뒤 회수라 `RECOVERY_ONLY` · `TECH_MISSING`.  B2S4U · C (393709 · 393710) = 12-06 약 12:15 KST 제출 · 실행 중 (22:45 회수 없음).  B2S2 = 완결 (참조용).
- 혼합도 수치는 열지 않았다 (사전등록 `docs/reviews/mixer_b2_multiseed_20261202/preregistration.md`).
- 원 `b2_report.tar.gz` 는 경로 · 계정이 들어 있어 빠졌고 sha 만 표에 있다 (메모 §2).

## 5. 코팅 Stage 3

바뀐 것 없음 (12-06 Claude 설계 리뷰 3A 조건부 GO 뒤 agy 고침 0 · `05_coating_stage3_status.txt`).
