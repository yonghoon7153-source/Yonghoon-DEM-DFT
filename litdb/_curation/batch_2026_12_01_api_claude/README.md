# litdb 묶음 2026-12-01 — Rint ② 탄소 섬유 접합 네 편 (1–4) · Claude API · litdb 프로필

- **요청**: 1저자 Claude API 크레딧으로 네 편을 기존 논문 에이전트 (litdb-curator 표준 digest) 로 — 11-30 OpenAI 묶음 (`batch_2026_11_30_api/`) 과 같은 틀.
- **무엇을 보려고**: Rint ② 탄소 섬유 접합 저항 (VGCF + SDCP + PTFE · 복셀 유한체적 전도도의 접합 저항 R_j · 긴 접촉 = 길이 비례 접합) —
  목록의 `purpose` 가 각 digest 의 '## 0. 읽는 목적' 이다 (1 번은 공개 코드 저장소 주소를 같이 적었다).
- **목록**: `litdb/_curation/api_litdb_list_20261201.json` (key 1–4 · dir = `litdb/inbox/rint_junction_20261201`).
  **slug 는 자리표시 `TODO_…`** — 원문 1 저자 성을 확인하고 `<성><연도>_<주제>` (소문자 · 숫자 · `_`) 로 바꾼다. 바꾸기 전에는 실행기가 rc 3 으로 멈춘다.
  저자 · 권 · 쪽은 `[미확인]` 으로 두었다 (원문으로 확인 · 지어 넣지 않는다).
- **도구**: 실행기 `tools/litdb/run_space_codex.sh` `ENGINE=anthropic` → 도우미 `tools/litdb/anthropic_digest.py`
  (같은 폴더의 `openai_digest.py` 에서 규칙 12 개 · 형식 검사 · 크롭 고르기를 불러 쓴다 — 두 파일이 같이 있어야 한다).
- **상태 (12-01)**: 실행 전. 도구는 가짜 서버 selftest 로만 확인했다 (진짜 API 호출 0 번). 첫 실제 실행은 아래 순서 (DRY → COUNT → 한 편).

## 1저자 PC (WSL) 에서 돌리기

**1. 저장소** — canon 가지 (`claude/friendly-meitner-lldvar`) checkout 에서 (이 도구가 그 가지에 올라온 뒤).
sparse checkout 이면 네 폴더 (`tools/litdb` · `litdb/_curation` · `litdb/papers` · `litdb/figures`) 말고 **파일 둘이 더 있어야 한다**
(도우미가 지시문에 넣는다 · 없으면 rc 2 `참고 파일을 못 읽었다` 로 돈 안 쓰고 멈춘다):

```bash
cd ~/litdb-api        # canon 가지 checkout (실행기는 이 아래의 litdb/_curation 으로 뿌리를 찾는다)
git pull --ff-only
git sparse-checkout add /.claude/agents/litdb-curator.md /litdb/our_dft_baseline.md /.gitignore /kb/projects/space_battery/v3_1_final/knowledge/
```

- 꼭 필요: `.claude/agents/litdb-curator.md` = 절차서 ([A]) · `litdb/our_dft_baseline.md` = 우리 기준선 ([D]) ·
  `litdb/papers/_TEMPLATE.md` · `litdb/papers/park2025_li_kinetics_agc_porous_interlayer_reservoir_free.md` (틀 · 형식 예시 — `litdb/papers` 안).
- selftest 용만: `kb/projects/space_battery/v3_1_final/knowledge/` (59 KB) — 절차서가 있으면 openai 도우미 selftest 가 이 파일들로 진짜 지시문을 만들어 본다
  (없으면 그 selftest 가 멈춰 실행기 selftest 한 줄이 ✗ 가 된다 · Claude 실행에는 필요 없다) · `.gitignore` = `_api_runs/` · `litdb/inbox/` 를 git 밖에.

**2. 파이썬** (그림 자르기 · 표지 · 제목 검사에 PyMuPDF):

```bash
python3 -m venv ~/.venvs/litdb && ~/.venvs/litdb/bin/pip install -q pymupdf pillow
```

**3. PDF** — `litdb/inbox/rint_junction_20261201/` 에 `1. <원제>.pdf` · `1. Sup) <원제>.pdf` · `2. …` · `3. …` · `4. …`.
SI 는 `Sup)` · `Sup2)` 꼴로만 알아본다. 한 key 에 본문 PDF 가 둘이면 (예: `2. … (1).pdf`) 안 보내고 rc 2 로 멈춘다.
PDF 첫 두 쪽 글 층에 목록 제목 낱말이 60 % 보다 적게 보이면 (다른 논문을 둔 경우) rc 2 로 멈춘다.

**4. 시험 (돈 안 듦)**:

```bash
cd ~/litdb-api
PYFITZ=~/.venvs/litdb/bin/python3 bash tools/litdb/run_space_codex.sh --selftest    # selftest 68/68
~/.venvs/litdb/bin/python3 -I tools/litdb/anthropic_digest.py --selftest            # selftest claude 61/61 (참고 파일이 없는 곳이면 60/60)
export PROFILE=litdb ENGINE=anthropic LIST_JSON=litdb/_curation/api_litdb_list_20261201.json
DRY=1 bash tools/litdb/run_space_codex.sh       # 지시문 · 요청 사본만 → _api_runs/anthropic_<slug>.prompt.txt · .request.dry.json
```

**5. 키** — 셸에 직접 친다 (화면에 안 보인다 · 파일 · 명령 줄 인자에 쓰지 않는다):

```bash
read -rs ANTHROPIC_API_KEY && export ANTHROPIC_API_KEY
```

**6. 세고 → 한 편 → 나머지**:

```bash
COUNT=1 bash tools/litdb/run_space_codex.sh     # count_tokens 로 입력 토큰만 (생성 없음) · 편마다 'COUNT <토큰> <입력만 어림 $>'
bash tools/litdb/run_space_codex.sh 1           # 한 편 · '✓ digest …' · '끝 rc=0 · 토큰 … · 어림 $…' 를 본다
bash tools/litdb/run_space_codex.sh 2 3 4       # 나머지 (인자 없으면 목록 순서 전부 · digest 있는 편은 건너뜀)
unset ANTHROPIC_API_KEY                         # 끝나면
```

- 지시문 (≈ 2.3 만 자) 은 캐시에 1 시간 둔다 (`CACHE_TTL=1h` 기본 · 쓰기 2 배 값 한 번 · 읽기 0.05 배). **첫 편 시작 뒤 한 시간 안에** 나머지를 돌리면 읽기가 된다.
  한 편만 돌릴 거면 `CACHE_TTL=off` 가 싸다.
- 한 편은 수 분 ~ 수십 분 걸릴 수 있다 (스트리밍 · 2 분마다 '… 생성 중' 줄). WSL 이 잠들지 않게 둔다.

## 바꿀 수 있는 것 (환경 변수)

| 변수 | 기본 | 뜻 |
|---|---|---|
| `MODEL` | `claude-opus-5-5` | `claude-fable-5-2` = 더 강함 · 값 2 배 ($8 / $40) · 조직 데이터 보존 30 일 필요 |
| `EFFORT` | `xhigh` | `low` · `medium` · `high` · `xhigh` · `max` (앵커 논문 = `max` — CLAUDE.md 11-26 규칙) |
| `MAXOUT` | `100000` | max_tokens (생각 포함 · Opus 5.5 상한 128000) |
| `CACHE_TTL` | `1h` | `5m` · `off` |
| `FALLBACKS` | `default` | 분류기 거절이면 서버가 대체 모델로 다시 돌린다 (그때 digest 작성 줄 · 기록 `model` 칸에 실제 모델) · `off` |
| `CAP_USD` · `TOKCAP` | `120` · 없음 | 다음 편 시작 전 어림 달러 · 토큰 누적이 넘으면 멈춤 |
| `NOTITLECHECK=1` · `NOMARKCHECK=1` | — | 제목 · 배포 제한 표지 검사 건너뜀 (사람이 PDF 를 확인했을 때만) |
| `PDF_MODE` · `IMG_MAX` · `IMG_MB` | `auto` · 30 · 6 | PDF 를 document 블록 / 글 층으로 · 크롭 장수 · 크기 (요청 32 MB 상한) |

## 끊기거나 멈췄을 때 (종료 코드)

- **0** digest 씀 · **2** 입력 문제 (돈 안 듦 · 메시지대로 고친다) · **3** 키 없음 · **10** 보류 (배포 제한 표지 · `_api_runs/anthropic_<slug>.hold.txt` — 실행기는 다음 편으로)
- **4** 네트워크 · HTTP. 생성 전 거절 (429 · 5xx · 529 는 세 번까지 다시 보낸다 · 월 지출 상한은 안 보낸다) 이면 다음에 그대로 다시 돌리면 된다.
  **스트림이 중간에 끊겼으면** 받은 만큼 청구됐을 수 있어서 자동으로 다시 보내지 않는다 — Console 에서 확인한 뒤 `FRESH=1 bash … <key>` (다시 청구).
- **5** 거절 (`stop_reason refusal`) 또는 출력 상한 (`MAXOUT` 을 올려 `FRESH=1`) · **6** 형식 검사 실패 (`anthropic_<slug>.rejected.md` · 다시 돌리면 같은 답을 새 청구 없이 다시 검사)
- **7** Ctrl-C (부분 답만 남는다 · 이어 받기 없음) · **8** 저장된 답이 끝까지가 아님 (`FRESH=1`) · **9** digest 는 썼지만 토큰을 못 읽음 (Console 확인)
- 끝까지 받은 답은 `_api_runs/anthropic_<slug>.response.json` 에 있다 — digest 를 지우고 다시 돌려도 새로 보내지 않는다.

## 결과 보내기 (ZIP · `_api_runs` 는 git 밖에 그대로)

```bash
cd ~/litdb-api
S=$(python3 -c 'import json; print(" ".join(i["slug"] for i in json.load(open("litdb/_curation/api_litdb_list_20261201.json", encoding="utf-8"))["items"]))')
F=(); for s in $S; do [ -f "litdb/papers/$s.md" ] && F+=("litdb/papers/$s.md"); [ -d "litdb/figures/$s" ] && F+=("litdb/figures/$s"); done
grep -rl 'sk-ant' "${F[@]}" _api_runs/anthropic_* 2>/dev/null && echo '■ 키 흔적 — 보내지 않는다'   # 아무것도 안 나와야 한다
zip -r ~/claude_rint_junction_20261201.zip "${F[@]}" litdb/_curation/api_litdb_list_20261201.json _api_runs/anthropic_*
```

- 넣는 것: digest (`litdb/papers/<slug>.md`) · 그림 (`litdb/figures/<slug>/`) · 채운 목록 · `_api_runs/anthropic_*` (기록 · 로그 · state · 응답 사본 · 거절 · 부분 답 · 지시문).
  PDF 는 넣지 않는다 (출판사 PDF 는 repo 밖). 메인 세션이 받아 원문과 숫자 표본을 대조하고 INDEX · comparison 에 잇는다 (도우미는 공유 표를 건드리지 않는다).
- **기록 `_api_runs/anthropic_ledger.tsv`** (머리줄 · 새로 받은 응답마다 한 줄) — 11-30 `ledger.tsv` 열 (`key slug input_tokens cached_tokens output_tokens reasoning_tokens rc response_id`)
  + `cache_read_tokens cache_write_tokens usd_est model stop_reason when`. `input_tokens` = 캐시 포함 전체 입력 · `cached_tokens` = 캐시 읽기 ·
  `usd_est` = 도우미 가격표 어림 (claude-api 스킬 표 · Opus 5.5 = 입력 $4 · 출력 $20 · 캐시 쓰기 1 시간 $8 · 읽기 $0.20 / 100만 토큰) — **청구 정본은 Console**.

## 이 도구가 못 하는 것

- digest 내용 (수치 · 판정) 이 맞는지 모른다 — 형식만 본다 (OpenAI 판과 같은 검사 · 작성 줄만 `> 작성: Claude API …`). 원문 대조는 메인 세션.
- 진짜 API 로 시험하지 않았다 — 요청 꼴 (`anthropic-version 2026-10-21` · document · image 블록 · `cache_control` · `thinking adaptive` · `output_config.effort` ·
  `fallbacks "default"` + `server-side-fallback-2026-07-01`) 은 claude-api 스킬 문서대로다. 처음 실행에서 400 이 나면 그 메시지를 그대로 보내 준다 (생성 전 거절이라 청구 없음).
- fallback 이 돈 편은 거절된 시도의 토큰 · 달러를 따로 못 센다 (Console 정본) · 표지 · 제목 검사는 글 층만 본다 (스캔본 · 그림 속 글자는 못 본다).

## 실행 기록

- **12-01 21:21–21:35 KST · 1 편 (`xu2026_dem_cnt_polymer_composite_conductivity`) 첫 시도 = 출력 상한에 닿음** — `stop_reason max_tokens` · rc 5 · digest 안 씀 · 부분 답은 1저자 PC `_api_runs/` 에만.
  기록 한 줄 = 입력 127,926 (그중 캐시 쓰기 16,877 · 읽기 0) · 출력 100,000 (그중 생각 57,038) · 어림 $2.5792 · 모델 claude-opus-5-5 · 추론 xhigh.
  원인 = 실행기 기본 `MAXOUT` 100,000 < Opus 5.5 출력 상한 128,000 (내 설정 잘못 · 글 약 4.3 만 토큰에서 끊김).  참고 = 정본 카드 765 장 길이 가운데값 4.3 만 자 · p90 6.3 만 자 · p97 7.8 만 자.
  다음 = `MAXOUT=128000 FRESH=1` 로 다시 (다시 청구 · 한 편 최대 약 $3.0 어림) · 2 · 3 · 4 편도 같은 상한 · 또 끊기면 작업 예산 (`output_config.task_budget` · 베타 `task-budgets-2026-03-13` · 예산이 빠듯하면 덜 꼼꼼할 수 있음 → 켤지 · 값 = 1저자).
  ⬜ 실행기 고침 = `ENGINE=anthropic` 일 때 `MAXOUT` 기본값을 128000 으로 (시험 먼저).
- **12-01 21:46–22:02 · 1 편 다시 (`MAXOUT=128000 FRESH=1`) = 끝** — rc 0 · 출력 115,518 (생각 69,301) · digest 58,183 자 · 800 줄 · 어림 $2.7579 · 지시문 캐시 읽기 16,877.
- **12-01 22:08–22:26 · 2 편 (`wang2025_intertube_tunneling_contacts_cnt_fiber_conductivity`) = 출력 상한 128,000 에 닿음** — rc 5 · 생각 83,732 · 어림 $2.7988 · 부분 답 = PC `_api_runs/`.
  처음부터 다시 돌리면 쓴 글을 버리고 두 번 청구된다 (1 편이 그랬다 · 1저자 12-01 *"이런일 안생기게 조심해서"*) → **이어 쓰기** 를 넣었다: `anthropic_digest.py run --continue-partial` (실행기 `CONT=1`) = 부분 답의 끊긴 마지막 줄만 빼고 앞부분 그대로 · 같은 자료 · 지시 끝에 `[이어 쓰기]` 블록 (앞부분 전문) · 남은 부분만 받아 digest = 앞부분 + 이어 쓴 것 · 청구 = 입력 다시 (앞부분 포함) + 남은 출력만 · 출력 상한 (max_tokens) 에서 끊긴 편에만 · `FRESH` 와 같이 못 씀 · 또 끊기면 이은 글이 부분 답 → 한 번 더.
  시험 = 엔진 selftest 69/69 (넣기 전 63/69 · 새 시험 8) · 실행기 selftest = `CONT=1 → --continue-partial` 한 줄 통과 (이 컨테이너는 PyMuPDF 가 없어 표지 시험 셋 = 설계대로 한 칸 실패 · 바꾸기 전에도 같음).
- 지금까지 어림 합계 $8.14 (그중 끊긴 두 번 = $5.38).
- **12-01 ~22:47 · 2 편 이어 쓰기 (`CONT=1`) = 끝** — rc 0 · 출력 19,867 (생각 8,482) · 어림 $0.8148 · 앞 답 51,084 자 (끊긴 마지막 줄은 버림) + 이어 쓴 부분 → digest 630 줄.  이음 자리 (l.497 → l.498) 는 대조 (e) 에서 깨끗했다.
- **12-01 ~23:02 · 3 편 (`li2026_insitu_em_mwcnt_contact_transport`) = 끝** — rc 0 · 출력 93,098 (생각 56,089) · 어림 $2.0083 · 545 줄.
- **12-01 ~23:13 · 4 편 (`tarasevich2026_random_nanowire_network_2d_quasi3d_conductivity`) = 끝** — rc 0 · 출력 83,218 (생각 51,129) · 어림 $1.7785 · 527 줄.
- **합계 어림 $12.74** (기록 6 줄 · 그중 버린 몫 = 1 편 첫 시도 $2.58 하나 · 2 편 첫 시도는 이어 쓰기로 살렸다) · 네 편 digest 2,502 줄 · 316 kB.

## 반입 (12-01 밤 · 메인 세션)

- 받은 ZIP = `claude_rint_junction_20261201.zip` · 17,303,177 B · sha256 `4b8ed1e12dad949d44eabae0d1e6237c7580468d4b16605bb2f484c191a385c0` · 84 개 (digest 4 · 그림 · 표 48 · figures.json 4 · `_api_runs` 기록 · 실행 목록) · 경로 이상 0 · 키 흔적 0.  `_api_runs` 는 git 밖에 둔다 (이 README 의 숫자가 그 기록이다).
- **독립 대조** (조수 · Codex 아님 · 원문 PDF · SI · 크롭과 대조 · 결론 = 네 편 모두 **뜻이 바뀌는 오류 0**):

| 편 | 서지 | 대조 수 | 같음 | 뜻이 바뀜 | 작은 차이 |
|---|---|---|---|---|---|
| 1 xu2026 (SI 포함) | 같음 | 30 | 29 | 0 | 1 |
| 2 wang2025 | 같음 | 24 | 24 | 0 | 0 |
| 3 li2026 | 같음 | 22 | 21 | 0 | 1 |
| 4 tarasevich2026 | 같음 | 20 | 20 | 0 | 0 |

- 카드가 짚은 원문 내부 불일치는 직접 확인한 것이 모두 참이었다 (1 편 Fig. 2 계열 색 ↔ Table S2 · S5 80° 값 · 본문 '최대 1.25' ↔ 표 1.31 · 2 편 Fig. 8 ↔ Fig. 10–11 의 Rc · Eq. 6 · 3 편 비저항 인쇄값 7.49 × 10⁴ Ω m · 4 편 Fig. 3c ↔ 식 (2) · '(Δ ≫ 1)').
- **메인 세션이 고친 곳** (산술 둘은 원문 숫자로 다시 셈 · 뜻은 그대로):
  - 1 편 §5.6: '0.7–1.0 vol%: ×2.5 안' → Sim/Exp 0.59 · 1.15 · 4.3 · 2.7 (SI Table S4 로그 보간) · '0.5–0.6 vol% ≈5.6 배' → 0.5 vol% ≈4.7 배 (0.505 실측점과 바로 대면 5.7) · 0.6 vol% 5.6 배 · 주장 표의 '×2.5–6' → '최대 ≈6 배'.
  - 3 편 §3d: 로그 평균 R_c 1.8 × 10⁴ (10^4.25) → 2.0 × 10⁴ Ω (10^4.31 · 인쇄된 여섯 값) · 머리말에 `digested` · `status ✅` (지시문 형식).
  - 2 편: 'from 2 kΩ to 10⁶ kΩ' 의 [미확인] 다섯 곳을 뗐다 (PDF p.8 글자 bbox 에서 위첨자 '6' 확인) · §14 가리킴 (§14a 에 그 행 없음) · §14a-1 칸의 고치다 만 흔적.
  - 네 편 모두 작성 줄의 '메인 세션 대조 전' → 대조 날짜 · 결과.
  - 1 편 SI 표 크롭 7 장 (tab_S1–S7) 을 캡션 경계로 다시 잘랐다 — 이 SI 는 표 캡션이 표 **아래**인데 도구가 캡션을 걸친 표를 하나로 묶어 이웃 표와 섞였다 (tab_S2 = S2 + S3 위 · tab_S4 = S4 + S5 …) · S3 (SI p.8–10) · S7 (p.11–12) 은 이어 붙였다 · 영역 = 그 figures.json 의 `parts` · 카드 값은 SI 글 층에서 가져와 영향 없음.
- **정본 반영**: `litdb/papers/` 4 · `litdb/figures/<slug>/` 4 · `INDEX_DEM.md` (생성 도구 · DEM 축 436 → 438 · 같은 실행에서 다른 세션이 먼저 넣은 카드 셋의 행도 함께 생김) · `comparison_vs_ours_DEM.md` §B-Rint ② 탄소 접합 +4 · `webapp/data.py` 축 수동 지정 둘 (xu2026 · tarasevich2026 = 'conductivity' 낱말 때문에 DFT 축으로 가던 것 → DEM).
- PDF 경로: 카드에 적힌 `litdb/inbox/rint_junction_20261201/…` 은 1저자 PC 의 묶음 폴더다 (이 컨테이너의 사본은 inbox 바로 아래 · 4 편 파일 이름에 ' - ' 가 하나 더 있다 — PC 원본 이름 = 카드 그대로).
- 12-06 밤 1저자 = 작성 줄 모델 이름 가림 (네 장 · xu2026 · wang2025 · li2026 · tarasevich2026 · `모델 [가림]` · 그 줄 말고는 안 바꿈 · 12-06 묶음 README '남은 것' Q2).

## 남은 것 (⬜)

- 실행기: `ENGINE=anthropic` 일 때 `MAXOUT` 기본 128000 (시험 먼저) — 그 전에는 명령에 `MAXOUT=128000` 을 붙인다 · 끊기면 `CONT=1` (처음부터 다시 금지).
- 추출 도구 (`tools/litdb/extract_figures.py`): 캡션이 표 아래인 문서에서 표 검출이 캡션을 걸친 큰 표를 내면 캡션에서 자르기 (반례 = 이 SI 의 쪽 10 · 시험 먼저).
- 확인 못 한 것 (대조 조수): GitHub DEM-ECP 저장소 (네트워크 없음) · 1 편 Fig. S2 · Fig. 9 · 2 편 Fig. 5 · 7c · 7d 막대 하나하나 판독 · [D] 우리 값 자체의 정확성 · 한국어 문장 품질.
