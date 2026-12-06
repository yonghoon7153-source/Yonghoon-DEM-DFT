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
