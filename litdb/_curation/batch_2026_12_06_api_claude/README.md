# litdb 묶음 2026-12-06 — DEM 관련 네 편 (2 · 3 · 6 · 9) · Claude API · litdb 프로필

- **요청**: 1저자 12-06 — Claude API 크레딧으로 논문 에이전트 (이 세션 토큰은 쓰지 않는다) · 크롭 다듬기 · 정본 반영 = 메인 세션.
  2 · 3 = 1저자 강조 (카드가 나오면 같이 읽는다 — 우리 DEM 에 가져다 쓸 곳) · 6 · 9 = 평소 카드. 1저자가 이어 주는 편은 같은 목록에 붙인다.
- **목록**: `litdb/_curation/api_litdb_list_20261206.json` (dir = `litdb/inbox/dem_api_20261206`). slug · 서지 = 원문 첫 쪽에서 확인 · 못 본 것은 `[미확인]`.
  중복 확인 (12-06) = 정본 `litdb/papers/*.md` · `INDEX*.md` · `_curation/` 에서 DOI · 제목 낱말 0 건.
- **키**: Claude API 키는 클라우드 비밀 (Network secrets) 에 넣을 수 없다 (`api.anthropic.com` 요청에는 넣어 주지 않는다 · 환경 설정 문서) →
  12-01 묶음 (`../batch_2026_12_01_api_claude/README.md`) 처럼 **1저자 PC (WSL) 셸에서 `read -rs`** 로 넣는다.
  키 갱신 = Console 에서 새 키를 만들어 그 자리에 붙여 넣고, 옛 키는 Console 에서 끈다. 키를 파일 · 명령 줄 인자 · 채팅에 쓰지 않는다.

## 클라우드 DRY 시험 (12-06 · 돈 안 듦 · 보내지 않음)

| key | slug | 결과 | 요청 크기 (상한 32 MB) |
|---|---|---|---|
| 2 | `wang2026_sodium_gradient_electrode_dem_biobjective_optimization` | 지시문 · 요청 사본 만들어짐 · 크롭 43 장 중 첨부 9 | 20.3 MB |
| 3 | `nam2026_particle_packing_theory_assb_composite_electrode` | 같음 · 크롭 72 장 중 첨부 8 | 29.0 MB |
| 6 | `chang2026_li_percolation_interfacial_resistance_cathode_diagnostic` | **보류 (rc 10)** — 글 층 'proprietary' 두 곳 (p2 · p6) | — |
| 9 | `dahari2026_calendering_microstructure_rate_data_fused_imaging` | 지시문 · 요청 사본 만들어짐 · 크롭 11 장 중 첨부 10 | 18.2 MB |

- 6 번 보류 = 오탐. 두 곳 모두 본문 문장의 낱말이다 ("rather than proprietary compositional details" · "restricted disclosure of proprietary CAM surface information") — 배포 제한 표지 아님 (메인 세션 확인) → 6 번만 `NOMARKCHECK=1`.
- 3 번 부속: `Sup2)` = 그림 원자료 xlsx 4 개 (zip) · `Sup3)` = 공개 코드 저장소 주소 (txt). 실행기는 PDF 만 보낸다 — 두 부속은 같은 폴더에 둬도 되고, 같이 읽을 때 메인 세션이 따로 본다.

## 1저자 PC (WSL) 에서 돌리기

⚠ 블록을 셋으로 나눈다 — 한 번에 붙여 넣으면 `read -rs` 가 **다음 줄을 키로 읽는다** (12-06 1저자 첫 시도 · 안내 잘못).

① 준비 · DRY (키 없음 · 돈 안 듦):

```bash
cd ~/litdb-api
b=$(git rev-parse --abbrev-ref HEAD); u=$(git rev-parse --abbrev-ref @{u} 2>/dev/null); echo "가지=$b · 따라가는 곳=$u"
[ "$u" = "origin/claude/friendly-meitner-lldvar" ] && git merge --ff-only "$u" || echo "■ 정본 가지가 아님 — 멈춤"
mkdir -p litdb/inbox/dem_api_20261206
cp "<PDF 폴더>"/[2369].\ * litdb/inbox/dem_api_20261206/   # 이름 앞머리 그대로: '2. <원제>.pdf' · '2. Sup) <원제>.pdf' …
export PROFILE=litdb ENGINE=anthropic LIST_JSON=litdb/_curation/api_litdb_list_20261206.json MAXOUT=128000
DRY=1 bash tools/litdb/run_space_codex.sh 2 3 6 9       # 6 번 '보류' 는 정상
```

② 키 — **이 한 줄만 따로** 붙여 넣고, 키를 붙여 넣고 Enter (화면에 안 보임):

```bash
read -rs ANTHROPIC_API_KEY && export ANTHROPIC_API_KEY
```

③ 돌리기:

```bash
COUNT=1 bash tools/litdb/run_space_codex.sh 2 3 9       # (선택) 입력 토큰 · 어림 $ (생성 없음)
bash tools/litdb/run_space_codex.sh 2 3 9               # 한 편 수 분 ~ 수십 분 · 한 시간 안에 이어 돌리면 지시문 캐시 읽기
NOMARKCHECK=1 bash tools/litdb/run_space_codex.sh 6     # 6 번 ('proprietary' = 본문 낱말 · 확인함)
unset ANTHROPIC_API_KEY
```

- `MAXOUT=128000` 을 꼭 붙인다 (실행기 기본값이 아직 100000 — 12-01 1 편이 여기서 끊겼다).
- 출력 상한에서 끊긴 편 (rc 5 · `stop_reason max_tokens`) 만 `CONT=1 bash tools/litdb/run_space_codex.sh <key>` — 처음부터 다시 돌리지 않는다 (두 번 청구).
- 그 밖의 종료 코드 · 변수 = 12-01 README 의 표와 같다.

## 결과 보내기 (ZIP · 이 묶음 네 편만)

```bash
cd ~/litdb-api && shopt -s nullglob
S=$(python3 -c 'import json; print(" ".join(i["slug"] for i in json.load(open("litdb/_curation/api_litdb_list_20261206.json", encoding="utf-8"))["items"]))')
F=(); for s in $S; do [ -f "litdb/papers/$s.md" ] && F+=("litdb/papers/$s.md"); [ -d "litdb/figures/$s" ] && F+=("litdb/figures/$s"); F+=(_api_runs/anthropic_"$s".*); done
F+=(_api_runs/anthropic_ledger.tsv litdb/_curation/api_litdb_list_20261206.json)
grep -rl 'sk-ant' "${F[@]}" 2>/dev/null && echo '■ 키 흔적 — 보내지 않는다'    # 아무것도 안 나와야 한다
zip -r ~/claude_dem_api_20261206.zip "${F[@]}"
```

- PDF 는 넣지 않는다. 메인 세션이 받아 원문 · 크롭과 대조하고, 크롭을 다듬어 INDEX · comparison 에 잇는다.

## 12-06 저녁 — 첫 실행 결과 · 이어 쓰기 · 1 번 추가

| key | 결과 (1저자 PC 화면) | 다음 |
|---|---|---|
| 2 | rc 5 · 출력 상한 128,000 에 닿음 (그중 생각 88,168) · 부분 답 저장 · 어림 $3.31 | `CONT=1` 로 이어 쓰기 (처음부터 다시 아님) |
| 6 | rc 5 · 같음 (생각 76,881) · 어림 $2.86 | `CONT=1 NOMARKCHECK=1` |
| 3 · 9 | 안 돌았음 (2 의 rc 5 에서 멈춤 — anthropic 엔진은 0 이 아니면 다음 편으로 안 간다) | 한 줄에 한 편씩 |
| 1 | 새로 붙임 (1저자 12-06 저녁 · 목록 맨 앞) | 한 줄 · PDF 를 받은 폴더에 `1. <원제>.pdf` 로 |

- 1저자가 다시 올린 `2. Diagnosing … particle-packing theory` 넷 (본문 · Sup1 txt · Sup2 pdf · Sup3 zip) = **3 번과 sha256 같음** → 새 key 없음 · 받은 폴더에 다시 복사하지 않는다 (`2.` 앞머리면 2 번 (wang) 과 섞여 rc 2).
- 한 줄 = 한 편: 줄을 나눠 붙여 넣으면 앞 줄이 rc 5 여도 다음 줄은 돈다. 상한에 또 닿은 편만 `CONT=1` 로 다시.

## 실행 기록 (12-06 저녁 · 1저자 PC · 기록 = `ledger.tsv`)

`ledger.tsv` = 1저자 PC `_api_runs/anthropic_ledger.tsv` 에서 이 묶음 9 줄 그대로 · `model` 칸만 가림 (11-30 묶음처럼 장부를 이 폴더에 둔다 · 원시 응답 · 지시문 · state · 로그는 12-01 처럼 git 밖).

| key | slug | 시도 | rc · stop | 입력 | 출력 (그중 생각) | 어림 $ |
|---|---|---|---|---|---|---|
| 2 | `wang2026_…` | 첫 시도 | 5 · max_tokens | 203,756 | 128,000 (88,168) | 3.3109 |
| 6 | `chang2026_…` | 첫 시도 (`NOMARKCHECK=1`) | 5 · max_tokens | 90,417 | 128,000 (76,881) | 2.8575 |
| 2 | `wang2026_…` | 이어 쓰기 (`CONT=1`) | 0 · end_turn | 243,995 | 60,913 (29,474) | 2.1301 |
| 6 | `chang2026_…` | 이어 쓰기 | 0 · end_turn | 141,922 | 7,447 (2,185) | 0.6525 |
| 3 | `nam2026_…` | 첫 시도 | 5 · max_tokens | 225,397 | 128,000 (78,236) | 3.3975 |
| 9 | `dahari2026_…` | 첫 시도 | 5 · max_tokens | 121,070 | 128,000 (81,104) | 2.9801 |
| 1 | `vajja2027_…` | 한 번에 끝 | 0 · end_turn | 80,918 | 114,729 (69,038) | 2.5541 |
| 3 | `nam2026_…` | 이어 쓰기 | 0 · end_turn | 275,565 | 42,828 (24,494) | 1.8947 |
| 9 | `dahari2026_…` | 이어 쓰기 | 0 · end_turn | 168,334 | 23,752 (11,910) | 1.0842 |

- 합계 = 입력 1,551,374 (그중 캐시 읽기 151,893 · 쓰기 0) · 출력 761,669 (그중 생각 461,490) · **어림 $20.86** (청구 정본 = Console). 다섯 편 모두 digest 씀 (rc 0) · 처음부터 다시 돌린 편 0 (출력 상한에 닿은 네 편은 `CONT=1` 로 이어 씀 → 버린 청구 없음).
- 이어 쓰기 이음 자리 (반입 뒤 카드 줄 번호 · 앞부분 자수 + 이어 쓴 자수): wang l.752 → l.753 (47,529 + 40,860 자) · chang l.972 → l.973 (68,750 + 6,323) · nam l.1011 → l.1012 (60,709 + 25,749) · dahari l.841 → l.842 (63,947 + 14,857). 넷 모두 끊긴 마지막 줄을 새로 썼다 — 표 행 · 제목이 깨지거나 겹친 곳 없음 (chang 은 'V–R plot' 항목과 새 'R_interface' 항목이 같은 말을 한 번 더 한다 · 뜻 변화 없음).
- 6 번 DRY 보류 (`anthropic_chang2026_….hold.txt` · 'proprietary' p2 · p6) = 위 오탐 판정 그대로 · `NOMARKCHECK=1` 로 돌았다.

## 반입 (12-06 밤 · 메인 세션)

- 받은 ZIP = `claude_dem_api_20261206.zip` (업로드 조각을 합친 것) · sha256 `bfd363f0224d82a5818498eb4b2899edbfda4ca92075f39d1f853968be500871` · **228 파일** = digest 5 · 그림 · 표 PNG 175 · `figures.json` 5 · `_api_runs` 기록 41 · 장부 1 · 목록 1 · 경로가 떨어져 맨 위에 평평 (경로 이상 0) · `sk-ant` 흔적 0.
- 목록 (`api_litdb_list_20261206.json`) = 정본과 바이트 같음 → 바꿀 것 없음.
- **중복 0** — 정본 `litdb/papers/` 769 장 (`git ls-tree`) · `git grep` (DOI 다섯 · 제목 낱말 · 저자 성) 으로 확인. 이름이 비슷한 정본 카드 셋 (`chang2026_performance_based_mlip_selection_sse` · `nam2026_dpe_microstructure_review` · `nam2026_primer_layer_dry_electrode_collector`) 은 DOI 가 다른 다른 논문.
- **위생 (커밋하는 파일 전부 · 카드 5 · figures.json 5 · PNG 178 · 장부 · README)**:
  - Windows 경로 0 · 홈 경로 (`/home/<사용자>`) 0 · IP 0 · 호스트 · 계정 이름 0 · 키 0 · PNG 글 덩이 (tEXt · iTXt · zTXt · eXIf) 0.
  - 모델 식별자 14 곳 가림 → `[가림]` = 카드 작성 줄 5 (편마다 1) + 장부 `model` 칸 9.
  - 이메일 10 = 전부 원문 PDF 에 인쇄된 교신 저자 주소 (vajja 1 · wang 2 · nam 3 · chang 1 · dahari 3 · PDF 글 층에서 하나씩 확인) → 정본 카드 선례 (저자 · 교신 줄) 대로 둠 (아래 '정할 것').
  - `_api_runs` 41 파일 (원시 응답 · 부분 답 · 지시문 · state · 로그 · 보류 기록) = 선례대로 git 밖 — 그 안에 모델 식별자 80 · 저자 이메일 32 · 지시문에 실린 우리 기준선의 기계 이름이 있다 (반입 안 함).
- **원문 대조** (반입 조수 · Codex 아님 · 원문 PDF · SI 의 글 층 + 쪽 그림 · 표 크롭 · 결론 = 다섯 편 모두 **다름 0 · 뜻이 바뀌는 오류 0**):

| 편 | 서지 · DOI | [인쇄] 값 대조 | 다름 | 카드 산술 다시 셈 | 크롭 문제 |
|---|---|---|---|---|---|
| 1 vajja2027 (SI 없음) | 같음 | 약 85 (Table 1–5 전부 · R-hat · ESS · α 1.1002) | 0 | 4 (평균 41.83 % · SD 7.33 · Fig. 8 곡선 ε^−0.5 꼴 · ε/τ 검산) 같음 | 0 |
| 2 wang2026 (SI 39 pp) | 같음 | 약 90 (Table 1 · S2 · S3 · S5 · 내부 장 · 경사 실험 · DEM 절차) | 0 | 5 (평균 2.78 · 중앙 2.75 · +22.8 / +6.9 % · 18.1 · 22.4 %) 같음 | SI 표 6 장 |
| 3 nam2026 (SI 68 pp) | 같음 | 약 75 (Table S8 · S10 · S11 · S12 · 본문 p.2 · 6 · 7) | 0 | 2 (부피 분율 54.6 · 66.6 · 81.3 vol%) 같음 | 본문 그림 5 장 |
| 6 chang2026 (SI 26 pp) | 같음 (DOI = 본문 p.1 인쇄 · 목록의 [미확인] 해소) | 약 65 (Table S2 20 점 ± SD · S4 · S5 · 공정) | 0 | 3 (Ea 0.38 · 0.36 · 0.45 eV · R×A) 같음 | 0 |
| 9 dahari2026 (SI 미입수) | 같음 | 약 75 (Table 1 · 2 · 두께 · 대표성 · DFN 입력) | 0 | 2 (φ×L 34.27–34.97 µm) 같음 | Table 1 크롭 없음 |

- **크롭 문제와 처리** (175 장 전수 = 접촉 시트로 보고 · 의심 칸은 PDF 쪽과 맞대 봄 · 처리 표지 = 각 `figures.json` 의 `recrop` · `manual_crop` · `note`):
  - wang2026 SI 표: `tab_S4` (= S3 본문 + S4 캡션) · `tab_S5` (= S4 본문 + S5) · `tab_S6` (= S6 + S7) · `tab_S7` (= S6 본문 + S7) 이 이웃 표와 섞임 → **캡션 경계로 다시 자름** (캡션 = 표 위 · S4 = SI p.32 끝 캡션 + p.33 · S7 = p.33 + p.34). `tab_S1` (p.31 만) · `tab_S8` (p.34 만 · 표는 p.38 까지 112 행) = 다음 쪽 이어 붙임 (S8 은 긴 변 3000 px 상한이라 74 dpi).
  - nam2026 본문 그림: `fig_1` (패널 f 만) · `fig_2` (c · f · i 오른쪽 잘림) · `fig_4` (c–g 만) → 캡션 위 그림 전체 (본문 폭) 로 다시 자름 · `fig_3` · `fig_5` = 추출기가 못 잡은 그림 (missing_labels f3 · f5) → **손 크롭** 새로 넣음 (Nature 쪽 배치 = 캡션이 그림 아래 두 단).
  - dahari2026: `tab_1` = 추출기가 못 잡은 표 (missing_labels t1 · 캡션이 표 아래) → **손 크롭** (표 + 캡션).
  - 그대로 둔 것 (가벼움): wang `fig_1` · `fig_S24` · dahari `fig_2` · `fig_5` · `fig_7` 위에 절 제목 한 줄이 같이 잘림 · vajja `fig_11` x 축 이름 끝 잘림 = 원문 그림 자체 (PDF p.9 와 같음) · chang `fig_S6` · `fig_S7` 흰 칸 0.94 = 선 그래프 (빈 크롭 아님).
  - 카드 판독은 API 가 본 옛 크롭 · 쪽 그림 기준 그대로 둠 (카드 머리 주석에 다시 자른 사실 한 줄씩).
- **카드에서 고친 것** (뜻 변화 없음): 작성 줄 = 모델 식별자 가림 + '메인 세션 대조 전' → 대조 날짜 · 결과 (다섯) · chang 머리 `status ✅ · 태그 **[외부]**` 보탬 · wang 머리 `status ✅ (메인 세션 대조 전)` → `status ✅` · wang · nam · dahari 머리 주석에 크롭 처리 한 줄.
- **정본 반영**: `litdb/papers/` 5 · `litdb/figures/<slug>/` 5 (PNG 178 = 받은 175 + 손 크롭 3) · `INDEX_DEM.md` = 생성 도구 (DEM 축 438 → 443 · 다섯 편 모두 자동 축 판정이 dem → `LIT_TRACK_OVERRIDE` 손댈 것 없음) · `comparison_vs_ours_DEM.md` +5 (A 압밀 = wang · B σ_ion = chang · D 패킹 = nam · J tortuosity = vajja · dahari) · `build_index.py --check` rc 0 (DEM 비교문서 편입 335/438 → 340/443 = 새 다섯 편 모두 편입 · 미편입 103 그대로 · 표 셀수 0 · 떠 있는 표 행 = 반입 전과 같은 수).
- 그대로 둔 것 (12-01 선례): 카드 §16 의 '다른 카드에 돌려줄 답' (역링크 후보) 은 다른 카드를 고치지 않고 남김 · `litdb/figures/_sources.json` · `_curation/status.tsv` 안 건드림 (N 번호 없는 묶음).
- PDF 경로: 카드에 적힌 `litdb/inbox/dem_api_20261206/…` 은 1저자 PC 의 묶음 폴더 (이 컨테이너 사본 = 업로드 폴더 · 이름 앞 업로드 id · 공백 → `_`).

## 10 번 반입 (12-06 밤 · 메인 세션) — `xie2024_grain_boundaries_surfaces_electronic_mechanical_solid_electrolytes`

- **요청 · 실행**: 1저자 12-06 밤 (W_ad 요청문_03 이 원자 입계 비교 기준으로 이 편 `Fig. 5` 를 지목) · 목록 key 10 (정본 목록에 이미 있음) · 1저자 PC 한 번에 끝 (rc 0 · end_turn) · 입력 150,633 (캐시 읽기 0 · 쓰기 16,877 — 앞 실행과 1 시간 넘게 떨어져 지시문 캐시를 다시 씀) · 출력 123,015 (그중 생각 69,468) · **어림 $3.1303** · 카드 826 줄 (67,953 자) · 크롭 20 장 중 첨부 16 (그림 16 · 표 4 장은 안 보냄 = 글 층으로 읽음).
  - 장부 `ledger.tsv` 에 10 번 줄 (모델 칸 가림) · 묶음 합계 10 줄 = 입력 1,702,007 (캐시 읽기 151,893 · 쓰기 16,877) · 출력 884,684 (그중 생각 530,958) · **어림 $23.99** (청구 정본 = Console).
- **받은 ZIP** = `claude_xie2024_api_20261206.zip` · sha256 `d5297e159dd04d2fb937d797fbd524b8e6eec574bd031122e71ad9e4f9f84aa9` · 3,791,509 B · **29 파일** = digest 1 · PNG 20 (그림 16 · 표 4) · `figures.json` 1 · `_api_runs` 기록 5 (추출 로그 · 실행 로그 · 지시문 · 원시 응답 · state) · 장부 1 (PC 전체 10 줄) · 목록 1 · 경로 보존 (경로 이상 0 · 링크 0) · `sk-ant` 흔적 0.
  - PC 실행이 본 PDF 두 개의 sha256 (state 기록) = 이 컨테이너 업로드 사본과 같음 (본문 `d2b48004…` · SI `e346e384…`).
  - 목록 (`api_litdb_list_20261206.json`) = 정본과 바이트 같음 · 장부 앞 9 줄 = 이 폴더 `ledger.tsv` 와 모델 칸 말고 같음.
- **중복 0** — 정본 `litdb/papers/` 774 장 (파일 목록) · 글 파일 grep (DOI `10.1002/aenm.202304230` · 제목 · `project_grainboundary`) → 카드 0 · DOI 는 `INDEX.md` '시트: DFT 관련' 11.0 행 (status 📄) 과 이 묶음 목록에만. 이름이 비슷한 `xie2024_agc_buffer_layer_lithiation_delithiation_mechanism` 은 DOI 가 다른 다른 논문 (Ag/C 완충층 · comparison §I-33).
- **위생 (커밋하는 파일 전부 · 카드 · figures.json · PNG 20 · 장부 줄 · README · `webapp/data.py` 두 줄)**:
  - Windows 경로 0 · 홈 경로 0 · IP 0 · 호스트 · 계정 이름 0 · 키 0 · PNG 글 덩이 (tEXt · iTXt · zTXt · eXIf) 0.
  - 모델 식별자 2 곳 가림 → `[가림]` = 카드 작성 줄 1 + 장부 `model` 칸 1.
  - 이메일 2 = 원문 인쇄 교신 저자 주소 (`pcanepa@nus.edu.sg` 본문 p.1 · `pcanepa@uh.edu` SI p.1 · PDF 글 층에서 확인) → 앞선 반입처럼 그대로 둠 (1저자 Q1 대기와 같은 처리).
  - `_api_runs` 5 파일 = 선례대로 git 밖 — 그 안에 모델 식별자 8 (실행 로그 3 · 지시문 1 · 원시 응답 2 · state 2) · 저자 이메일 2 (원시 응답) · 지시문에 실린 우리 기준선의 기계 이름 (반입 안 함).
- **원문 대조** (반입 조수 · Codex 아님 · 원문 PDF · SI 의 글 층 + 쪽 그림 확대 + 표 크롭) — 결론 = **[인쇄] 값 다름 0 · 뜻이 바뀌는 오류 0** · 카드 산술 셈 1 고침:

| 편 | 서지 · DOI | [인쇄] 값 대조 | 다름 | 카드 산술 다시 셈 | 크롭 문제 |
|---|---|---|---|---|---|
| 10 xie2024 (SI 19 pp) | 같음 | 약 400 (SI `Table S3` Li₆PS₅Cl 11 행 66 칸 (기계 대조) + 다른 계 행 약 60 · `Table S4` 72 칸 (기계 대조 68) · `Table S1` 60 · `Table S2` 9 · `Fig. 5` 막대 글자 22 · `Fig. 3` HSE06 11 · `Fig. S4` Li₆PS₅Cl 면 7 · 본문 · SI 글 수치 약 100 (방법 · 범위 · 날짜 · 자금 · 참고문헌)) + 인용문 42 | 0 | W_ad = 2γ − σ 11 행 (±0.01) · 원자 수 · 조성 분해 11 행 · K_Ic 재계산 (Li₂S · Na₂S 입계만 E/2 로 안 맞음 = 카드 §14 ① 확인) · bulk/입계 비 · R_pp 12 계 · 트랙 B 배율 14.3 · 56 · S rich/poor W_ad 평균 0.74 · 0.41 · LLZO 조성 합 · NZSP (110) 12 f.u. · IPR 극한 = 같음 · **σ ≈ 0 · 음수 모형 수 '8' → 11 (고침)** | `tab_S3` (p.10 만 · p.11 빠짐) |

- **카드에서 고친 것** (뜻 변화 없음 · 고친 줄마다 '메인 세션 12-06' 표지):
  1. 작성 줄 = 모델 식별자 가림 + '메인 세션 대조 전' → 대조 날짜 · 결과.
  2. §10 ① σ ≈ 0 · 음수 모형 수 '8 개' → '11 개' (바로 뒤 목록 11 개 = `Table S3` 와 같음).
  3. §0 ① 'CSL Σ 값은 원문 어디에도 없다' → '이 논문 입계 모형의 CSL Σ 값은 없다' (원문에 문헌 예 Σ3(111) Li₃ClO · Σ2(110) LLTO [p.3] · LLZO Σ5 [p.8] 가 있다).
  4. §0 ① 'bulk 띠 간격만 HSE06' → 'bulk 띠 간격 + LLZO (001) Zr 끝 표면 1 개' (§4e · p.5 와 맞춤) · 'vdW 언급 없음' 에 SI `Table S4` 의 'vdW-DF' = Li₃YCl₆ 탄성 인용값 표기뿐 덧붙임.
  5. 쪽 그림 확대로 푼 [미확인] 셋 — §4b 후보 표면 수 = 10⁵ (위첨자 · p.3) · §4g 파괴 응력 ζ_c = K_Ic/√(Y·a) (근호가 Y · a 를 다 덮음 · p.8) · §5.2 · §14 ② · 끝 보고 ② LLZO σ 최저 입계 = {111̄} (막대 셋째 자리 · p.4).
  6. §14 ⑤ 보탬 — 본문 0.23 / 0.57 = 같은 S-rich (111̄) 입계 · 두 환경 · 표 두 행 = 서로 다른 두 모형 · SI §S8 의 μ 규약 (S-rich 입계 = S 풍부 꼭짓점) 으로 0.23 ↔ 표 0.33 불일치는 남고 0.57 은 표에 대응 행이 없다.
  7. 머리 주석에 `tab_S3` 다시 자른 사실 한 줄 · 🎤 줄 = `litdb/talks/` grep 이 편 언급 0 건 · §16 = 이 편을 인용한 카드 0 · 이 편이 인용한 논문 중 같은 논문 카드 8 편 (아래) · 끝 보고 '못 한 것' 두 줄에 화살표.
- **크롭** (20 장 전수 = 하나씩 열어 봄 · 처리 표지 = `figures.json` 의 `parts` · `recrop` · 맨 위 `note`):
  - `tab_S3`: 표가 SI PDF p.10–11 두 쪽인데 도구 크롭이 p.10 만 담았다 (Li₆PS₅Cl 11 행이 있는 p.11 빠짐) → **다음 쪽 이어 붙여 다시 자름** (parts = p.10 [31.0, 152.0, 577.9, 689.6] + p.11 [31.0, 30.0, 577.9, 690.0] · 회색 점선 = 쪽 이음 · 긴 변 3000 px 상한이라 179 dpi · 1360 × 2998 px).
  - 그대로 둔 것 (가벼움): `fig_S5` 오른쪽 빈 칸이 넓다 (그림이 쪽 왼쪽 · 영역 오른끝 612 pt = SI 쪽 폭 · 잘림 없음) · `fig_1` 아래 단위 'J m²' 의 음의 지수 · `fig_S1` a 패널 z 축 눈금 없음 = 원문 그림 자체.
  - 나머지 19 장 = 잘림 · 이웃 섞임 없음. 카드 판독은 API 가 본 옛 크롭 · 글 층 기준 그대로 (Table S3 값은 원래 글 층에서 읽어 영향 없음).
- **정본 반영**:
  - `litdb/papers/` 1 · `litdb/figures/<slug>/` (PNG 20 = 받은 20 중 `tab_S3` 바꿈 · `figures.json`).
  - `webapp/data.py` `LIT_TRACK_OVERRIDE` 한 항목 (+ 주석 한 줄) — 자동 축 판정이 dft (type 'DFT (VASP …)' · 낱말 dft 2 : dem 0) 라 그대로면 어느 인덱스에도 안 들어간다 → 11-30 배치 선례대로 dem (W_ad · W_f = DEM 결합 법칙 G_Ic 입력 · 트랙 B).
  - `INDEX_DEM.md` = 생성 도구 (DEM 축 443 → 444 · '기타' 81 → 82). 같이 바로잡힌 줄 2 = 오늘 SI 보강 커밋 둘 (`7f7a00d2f` sakuda2013 · `000a5bce2` tron2023) 이 크롭을 더하고 다시 생성하지 않아 낡아 있던 그림 배지 (sakuda2013 🖼 5 → 8 · tron2023 🖼 19 → 26) — 고치기 전 트리에서 생성만 돌려도 이 두 줄만 바뀌는 것을 먼저 확인.
  - `comparison_vs_ours_DEM.md` +1 = §I-37 (I 절 = W_ad ↔ G_c 를 섞지 않는 축 · I-3 song2025 · I-6 pustorino · kim2024 와의 자리).
  - `build_index.py --check` rc 0 (digest 770 → 771 · 어느 인덱스에도 없는 것 0 · DEM 비교문서 편입 340/443 → 341/444 = 새 편 편입 · 미편입 103 그대로 · 표 셀수 0 · 떠 있는 표 행 = 반입 전과 같은 수).
- **그대로 둔 것**: `INDEX.md` '시트: DFT 관련' 11.0 행 (같은 DOI · status 📄) = 사람 큐레이션 표라 안 건드림 · 카드 §16 역링크 = 남의 카드 안 고침 (12-01 선례) · `litdb/figures/_sources.json` · `_curation/status.tsv` 안 건드림.
- **이 편에서 남은 것 (⬜)**:
  - 1저자: `INDEX.md` 11.0 행을 ✅ (카드 연결) 로 바꿀지.
  - 역링크 후보 = 이 편이 인용한 논문 중 정본에 같은 논문 카드가 있는 8 편 — [6] `famprikis2019_…` · [10] `kasemchainan2019_…` · [20]=[116] `kim2021_review_oxide_sulfide_se_interfaces` · [42] `kalnaus2023_…` · [53] `kraft2017_…` · [86] `damore2022_…` · [99] `wang2022_resistive_…` · SI [20] `deng2016_elastic_superionic_electrolytes_dft` (`Table S4` E · ν 출처) — 한 줄씩 (메인 세션 · 다음 묶음).
  - 추출 도구: 여러 쪽 표 첫 쪽만 — 반례 +1 (Xie SI `Table S3`) · 아래 '추출 도구' 줄과 같은 계열 (시험 먼저).
- PDF 경로: 카드의 `litdb/inbox/dem_api_20261206/10. …` 은 1저자 PC 의 묶음 폴더 (이 컨테이너 사본 = 업로드 폴더).

## 남은 것 (⬜)

- 1저자: 카드 안 원문 인쇄 교신 저자 이메일 10 곳 — 지금은 정본 선례대로 둠 · 지우길 원하면 한 커밋.
- 1저자: 12-01 묶음 카드 네 장 (xu2026 · wang2025 · li2026 · tarasevich2026) 작성 줄에 모델 식별자가 그대로 있다 (이번 범위 밖 · 같은 가림을 할지).
- ✅ 1저자 12-06 밤 Q1 = 저자 이메일 그대로 (앞선 묶음과 같은 처리 · 10 번 Xie 2 곳 포함) · Q2 = 12-01 카드 네 장 모델 이름 가림 (작성 줄만 · 12-01 README 에 한 줄).
- 실행기: `ENGINE=anthropic` 일 때 `MAXOUT` 기본 128000 (시험 먼저) — 12-01 항목 그대로.
- 추출 도구: Nature 쪽 배치 (캡션이 그림 아래 두 단) 에서 그림 일부만 자르는 것 (nam fig_1 · 2 · 4) · 캡션 위 표가 이웃 표와 섞이는 것 (wang SI S4–S7 · 12-01 xu2026 SI 와 같은 계열 · 캡션 위치만 반대) · 여러 쪽 표 (S1 · S8) 첫 쪽만 — 반례 = 이 묶음 (시험 먼저).
- 카드 §16 역링크 후보 (vajja → TauFactor · Usseglio-Viretta · Nguyen · chang → Minnmann 2021 · Shi 2020 · Ogihara · Siroma · nam → schwietert2020 · Walther 2020 · Shi 2020 · dahari → SliceGAN · Tjaden 2016 · Landesfeind 2019 · wang → Chayambuka 2022) — 정본에 있는 카드면 한 줄씩 (메인 세션 · 다음 묶음).
