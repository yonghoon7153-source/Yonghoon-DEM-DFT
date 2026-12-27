# CLAUDE.md — Yonghoon-DEM-DFT 프로젝트 지침

전고체전지(황화물 SE) 계산 캠페인 repo. 아래 규칙은 세션이 바뀌어도 유지되는 표준이다.

## ⭐⭐⭐ 맨 먼저 — litdb 로 생각한다 (사용자 2026-12-24 *"가장 좋은건 우리의 가장 큰 힘인 이 litdb로 사고하는거니까"*)

**값 · 방법 · 판정선을 고르거나, 계산을 등록하거나, 결과를 풀이하거나, 반박 창에 보내기 전에 — 먼저 우리 논문 서랍에서 답을 찾는다.** 하는 법 = 프로젝트 스킬 `litdb-first` (`.claude/skills/litdb-first/SKILL.md`).
1. **근거 지도** `kb/methodology/method_literature_basis.md` (원장 `db/governance/method_basis.json`) — 우리가 쓰는 값 · 방법마다 한 줄: 근거 논문 · 문헌의 범위 · 판정 (맞음 · 범위 안 · 다름 · 문헌끼리 갈림 · 근거 없음). 근거가 없으면 '근거 없음' 이라고 적는다. 우리 계산값의 판정은 `litdb/our_dft_baseline.md` 의 판정 칸.
2. **등록마다 '근거 논문' 칸** — 새 카드의 `근거_논문` = '우리가 이미 본 것' + 고른 것 ↔ 문헌 표 + '어긋나는 논문' + '미리 본 답' (결과 전에 문헌으로 어림한 답) + '논문 가지 판'. 비어 있으면 검사에서 걸린다 (`tools/litdb/basis.py check` — `kb_wiki.py lint` 와 저장 훅이 부른다 · 이름 날짜 2026-12-25 부터). 반박 요청서도 '근거 논문' 절을 두거나 그 카드를 가리킨다.
3. **순서 = litdb → 설계 → 등록 → 계산 → 문헌과 견줌 → 근거 지도 고침 → 반박 창.** 리뷰는 litdb 로 먼저 생각한 다음이다.

찾기 = `python3 tools/litdb/basis.py` 의 `find` (수치 · 카드 · 빠진 논문) · `show` (장 서문 · 카드) · `draft` (지도의 줄을 카드 칸으로). 결정에 쓰는 숫자는 digest 원문의 그 줄로 확인하고, **잰 값과 그 값을 쓴 선례를 따로** 적는다. 문헌 DB 사이트의 글자판 = `lit-reader` 가지 (밤마다 새로 나온다 · 읽기만 — 커밋 · 합치기 금지).
⛔ 근거를 억지로 늘리지 않는다 (사용자 12-24 *"억지로 막 늘리진 말고 근거가 있어야되용"*) · 봉인했거나 돌고 있는 계산을 문헌 때문에 고치지 않는다. 이 꼴은 DEM 세션과 같다 (1저자 12-24 *"가장 권고하는 방향으로 통일하자"*).

## 여기서 시작 (새 세션·압축 후 7줄)

| 묻는 것 | 정본 |
|---|---|
| **근거** — 왜 이 값 · 방법인가 | `kb/methodology/method_literature_basis.md` (원장 `db/governance/method_basis.json` · 근거 없는 줄이 맨 위에 모여 있다) |
| **지금 상태** — 뭘 이어서 하나 | **`kb/NOW.md` 한 장** (아래 한 줄이 저절로 불러온다). 트랙마다 자세한 것은 `kb/open_items.md` 의 ⏭ 절 — 통째로 읽지 말고 grep |
| **판정** — 결정됐나 | `db/governance/decisions.json` (`decision_state: active` 만 유효. proposed 는 아직 아니다) |
| **값** — 숫자가 뭔가 | `db/properties/canonical_registry.json` (값·status·`comparison_group`·`prohibitions`) |
| **금지** — 인용해도 되나 | `db/properties/citation_hazards.json` (BLOCKED / HOLD / CONDITIONAL / SUPERSEDED) |
| **리뷰** — 회신 어디 있나 | `kb/reviews/INDEX.md` (회신 letter A→BI, prompt/reply 짝) · 반박은 Codex · agy 두 곳 (§반박 두 곳 규칙) |
| **화면** — 남이 보는 표면 | `webapp/` (아래 §화면 규율) |

@kb/NOW.md

- 도는 계산 · 기다리는 답 · 다음 차례가 바뀔 때마다, 그리고 세션을 닫을 때 **`kb/NOW.md` 를 고친다** (60 줄 아래 · 이틀 넘게 묵으면 lint 가 경고한다). 트랙의 자세한 기록은 `kb/open_items.md` ⏭ 절의 그 트랙 줄에 적는다.
- Claude 가 push 하기 직전에 kb 검사가 저절로 돈다 (`.claude/settings.json` → `tools/kb_wiki.py guard`). 오류가 있으면 막힌다 — 고치고 다시 한다 (사용자 2026-12-28).

## 소통
- 한국어 대화체 **존댓말 (해요체)** 로 답한다 (사용자 2026-12-08 *'얌마 존댓말해'* — 반말로 답했다가 들음). 문어체/번역체("-했다") 금지. 짧고 구체적으로.
- 그림 라벨·캡션은 영어만 (사용자 뷰어에서 한글 폰트 깨짐).
- 사용자는 물리는 알지만 계산 세부는 배우는 중 — 새 개념은 한 단계씩 설명.
- 원격 서버 작업은 "붙여넣기 블록 제공 → 사용자가 실행 → 출력 회수" 워크플로.
  · ⛔ **인증을 묻는 명령(git push 등) 뒤에는 다른 줄을 두지 않는다** — 뒤에 할 일은 같은 줄에 `&&`·`;` 로 잇는다.
    붙여넣은 다음 줄이 `Username` 입력으로 들어간다 (2026-10-01 kgy: `tmux kill-session …` 줄이 아이디로 들어가 인증 실패 ·
    push 성공을 조건으로 건 정리라 커밋은 worktree 에 남았다 — 정리 단계는 **push 성공에 걸어 둔다**).
- ⭐ **"용훈 포메이션" = 트랙별 상태 보고 형식 (사용자 2026-10-06)** — 사용자가 *"용훈 포메이션으로 정리해줘"* 라고 하면 **그때만** 이 형식으로 낸다.
  ⚠ **평소 보고는 이 형식이 아니다** (사용자 *"평소에 계속 저렇게 안해도되고"*) — 요청이 없으면 하던 대로 짧게 쓴다. 형식:
  · **트랙마다 절 하나** (제목에 트랙 · 1저자를 같이: 예 `li2s (외부 1저자)`) + 표 **`항목 | 상태 | 근거 | 다음 / 사용자 결정`**.
    상태는 한 문장 · 근거는 커밋 해시 · 파일 · 원장 위치 · 원격 실측 시각 · 할 일이 없으면 `—`.
  · 맨 끝에 **"사용자가 정할 것"** 을 `[트랙]` 별로 모은다 — 질문마다 권고가 있으면 *"권고: …"* 를 붙인다.
  · 직전 보고와 같은 트랙은 표를 다시 그리지 않고 *"직전 보고와 같습니다"* 한 줄.
  · 백그라운드 작업이 끝나면 그 트랙 표만 다시 낸다. 시간 제한으로 끊긴 것은 실패와 구분해 적는다.
  · 값 규율은 그대로다 — 점착 W 값 · li2s 절대 수송값은 표에도 싣지 않는다 (위치만).
  · 🔔 **낼 때마다 `grep -n "🔔 용훈 포메이션" kb/open_items.md` 를 먼저 본다** — 사용자가 *"기억해뒀다가 용훈 포메이션 때 알려줘"* 한 대기 항목이다.
    그 트랙 표의 '다음 / 사용자 결정' 칸과 끝의 '사용자가 정할 것' 에 싣는다. 처리되면 표시를 ✅ 로 바꾼다 (지우지 않는다).
- ⭐ **"서버매니저" = 바깥 컴퓨터 (lmb) 의 ibb 잡 요청을 받아 처리하는 과정 전체** (사용자 2026-12-03 *"카톡 요청문을 받고 검수하고 gpu sbatch하고 watch까지 보내주는 이과정을 서버매니저로 정의해줘"*) —
  사용자가 카톡 요청문 · sbatch 를 넘기면 이 순서로 한다 (첫 사례 12-03 LZO_gap 383558 · `db/inputs/ibb_lmb_2026_12_03/` · open_items ibb 줄). 블록은 사용자가 돌린다 (나는 ibb 에 접속하지 않는다).
  ① **받기** — 받은 파일을 `db/inputs/ibb_lmb_<날짜>/` 에 고치지 않고 두고 sha256 를 적는다.
  ② **검수** — 저장소 입력과 대조: 입력 경로 · pseudo_dir / outdir 바꿔치기 · 카드 순서 · 단위 · 우리 규칙 (띠틈 = fixed nscf · vc-relax 예외 · 보고량 카드 / 승인) ·
     자원 (`--qos=rtx3090-5` · `-N 1` · 장마다 CPU 4–8 · 7 일 이내) · 쓰는 곳 `~/ahj` 만 · 실패하면 멈추는지 · pseudo md5 = 원 계산 기록. 고칠 게 있으면 내지 않고 요청자에게 돌려보낸다.
  ③ **판정 기준을 결과 전에** 정해 open_items 에 적는다 (재현이면 원 값 · 허용 차).
  ④ **제출 블록** — 검수본을 heredoc 으로 옮겨 쓰고 문턱 셋 (sha256 = 검수본 · pseudo md5 · 같은 이름 잡이 큐에 없음) 을 다 넘을 때만 `sbatch` · 블록은 여기서 가짜 홈으로 먼저 돌려 본다 · JOBID 를 open_items 에 적는다.
  ⑤ **watch** — 그 잡에 맞춘 감시 스크립트를 저장소에 두고 ibb 에는 `git fetch` → `git show` 한 줄로 받아 `watch -n 30 'bash <스크립트> <JOBID>'`.
     화면: 머리 `══ <잡 종류> · 잡 <JOBID> · <시각> ══` · 줄마다 이름표 (Slurm · 폴더 · 단계 · 이완/scf/nscf/MD · GPU · ⚠ 경고 · 끝 · 판정) · 단계 표 `[대기|진행|끝|멈춤]` ·
     진행 지표 (BFGS 스텝 · SCF 반복 · 에너지 · 힘 · 압력 · 부피 · k 점 …) · GPU 메모리 지금/최대 · 끝나면 ③ 기준과 대조한 '판정' 한 줄 (기준 넘음 ≠ 실패).
     기준 구현 `tools/electronic/watch_qe_chain_ibb.sh` · 새로 만들면 `--selftest` (음성 포함) · 경로는 `~` 로 줄이고 주소 · 계정은 찍지 않는다.
  ⑥ **카톡 회신문** — 제출 여부 · JOBID · watch 명령 · 화면에 뭐가 나오는지 · 규칙 (승인 없이 잡을 내지 않는다 · 큐에서 사라진 잡을 다시 내지 않는다) · 주소 · 계정 · 우리 내부 사정은 넣지 않는다.
  ⑦ **회수** — '판정' 줄을 받아 ③ 기준으로 판정하고 open_items · 해당 카드에 적는다. 요청자에게 보낼 완료 알림 · 운영 프롬프트 고칠 줄은 따로 만들지 않는다 (사용자 12-03 *'이건 따로 안보내도 돼 · 내가 판단할거라서 sbatch는'* — 무엇을 보낼지 · sbatch 판단은 사용자 몫).
- ⛔⛔ **`1저자` 는 트랙마다 다르다 — 결정 항목을 쓸 때 트랙을 먼저 쓴다** (2026-09-22 확인).
  · **ESW · cascade · 우리 DFT 기준선** → **사용자가 1저자**다. 결정이 그 자리에서 나고
    통지할 제3자가 **없다**. *"1저자 결정 대기"* 로 적으면 **이미 내려진 결정이 대기로 보인다.**
  · **li2s (LPSCl@Li₂S · 소셀 유리 · 회신 letter A→BU)** → **사용자가 1저자가 아니다** (논문 1저자 = 외부).
    ⏩ **2026-10-30 위임 — 외부 1저자 확인을 받지 않는다** (사용자 *"li2s (lpscl@li2s)는 이제 제1저자 확인안받고 원하는데로 해도돼"* ·
    `D-2026-10-30-li2s-first-author-confirmation-waived`): 이 트랙의 결정 · 카드 개정 · 판정 · 마감은 회신을 기다리지 않고 내가 정해서 진행한다.
    원장에는 **'사용자 (위임 10-30)'** 로 적고 *'잠정 · 외부 1저자 동의 대기'* 를 새로 달지 않는다 · 편지는 확인 경로가 아니다 (보낼지는 사용자 몫) · 정한 것은 보고한다.
    안 바뀌는 것: 이미 봉인된 기록 (외부 1저자가 확정한 판정 · 마감 파일 · 회신 원문) · 값 규율 (절대 수송값 비인용 · 결과 전 규칙 · 재개 조건).
    (옛 규칙 2026-09-22~10-29: 회신이 필요했고 사용자의 *"진행해"* 는 실행 승인일 뿐이라 **잠정**으로 내렸다 — 그 기간 기록의 '잠정' 은 그 뜻이다.)
    ⏹ **2026-11-16 li2s 계열 전부 닫음** (사용자 *"li2s는 여기까지만 하자 · 더 하는거는 데이터 낭비일듯하다"*) — 옛 li2s (10-30) · li2s-2 (11-10 · S1 멈춤) · li2s-3 (11-16 · 2 단계 |W| = 0).
    **새 li2s 카드 · 트랙 · 런을 제안하지 않는다** — 위임 10-30 으로 열지 않고, 다시 열면 사용자가 새로 정한다. 문장은 각 마감 기록에서만
    (`lpscl_glass_dense_protocol_ensemble_closed_2026_11_16.json` · `D-2026-11-16-li2s3-dense-protocol-ensemble-closed`). ⚠ SEI 트랙의 Li₂S 결정 NEB 와 아래 'Li₂S 양극 도핑' (12-08 사용자가 연 트랙) 은 이름만 비슷한 다른 트랙이다.
  · **CEI (Nd 계면 · `db/properties/cei_figs/index.html` · 원고 틀 카드)** → **사용자가 1저자가 아니다.** 1저자는 **실험 쪽 다른 사람**이다
    (2026-09-30 확인 — 사용자 *"다른 사람 (실험 쪽 1저자)"* · 페이지를 그 사람에게 송부). '1저자 조성' = 그 사람의 목표 조성이다.
    사용자의 결정은 **"사용자"** 로 적는다.
    · **NdO-LPSCl1.6 원고 같이 읽기 = 한국어 해석 + 우리 계산과 비교만** (사용자 2026-10-28 *'그런거 까진 안해도돼 · 그냥 한국어해석이랑 우리 계산이랑 비교만 해보면돼'*) —
      [ref] 후보 · 문장 · 형식 · 자리표시 점검은 하지 않는다. 비교에 싣는 우리 값은 그대로 원장 규율 (허용 문장 · 잠정 표시 · BLOCKED) 을 따른다. ⚠ 09-17~29 에 내가 CEI 를 '우리 DFT' 로 묶어 **"1저자 = 사용자"** 로 적었다 — 그 기간 원장·화면의
    CEI "1저자 결정/비준" 은 **사용자(계산 담당) 결정**으로 읽는다. 비준된 결정 항목은 봉인이라 고치지 않는다.
  · **B₂O₃ 원고 (BO-LPSC1.6 · paper #2)** → **사용자가 1저자가 아니다** (사용자 2026-10-20 *'어차피 내 논문은 아니여서 수정은 안할거야'*) —
    원고 문장은 고치지 않고 같이 읽기만 한다 · 우리 계산값이 원고에 들어가 있으면 인용 규율 (BLOCKED · CONDITIONAL) 과 어긋나는 곳만 짚는다.
    B₂O₃ 계산 쪽 결정 (자리 훑기 등) 은 그대로 '사용자' 로 적는다 (CEI 와 같은 꼴).
  · **SDCP 원고 (Manuscript_Wiley v13)** → **사용자가 1저자가 아니다** (사용자 2026-12-08 *'내가 1저자가 아니니까'*) — 인용 점검은 **reference 가 그 문장에 맞는지만** 말한다 (맞음 · 반만 맞음 · 안 맞음 · 확인 못 함) ·
    원고 고칠 꼴 · 결정 질문 · 원고 서술 (측정 · 가정 표기 · 숫자 · 방법 문구) 지적을 내지 않는다 (*'reference가 맞냐 안맞냐만 얘기혀'* · *'이런 츳코미 말고'* — VGCF 'Measured' 를 '제조사 값' 으로 바꾸라 했다가 들음 · 잰 값이다) · 판정 정본 `kb/papers/sdcp_v13_citation_check_dft_dem_2026_12_08.md` §7.
  · **[혁주] (LZO 코팅 NCA721 · NCA811 | Li₆PS₅Cl 계면 · 요청 문서 2026-11-16)** → **사용자가 1저자가 아니다** — 1저자 = 혁주 (사용자 확인 2026-11-16) · 사용자는 계산 담당 · 계산 쪽 결정은 '사용자' 로 적는다 (CEI 와 같은 꼴). 요약 · 계획 `kb/projects/hyeokju_lzo_interface_2026_11_16.md` · 혁주 문서가 스스로 그은 선 (속도 · 생성량 · 보호 효과는 실험과 함께 · 두 계면 따로로 차단 효과 증명 안 함 · band gap ≠ 안정 전압) 을 그대로 지킨다.
  · **우주배터리 (LEO 우주 데이터센터 · 극한 열환경 황화물 전고체전지 · 2026-11-29 개설)** → **사용자가 1저자다** (사용자 *"난 우주배터리 박사가 될려고 해"* · *"용훈 포메이션에는 '우주배터리' 로 정의해서 일 진행해보자"*) — ESW · cascade 와 같은 꼴 (결정이 그 자리에서 나고 통지할 제3자가 없다) · 용훈 포메이션 절 제목은 `우주배터리 (1저자 = 사용자)`.
    허브 `kb/projects/space_battery_track_2026_11_29.md` · 외부 기획 원문 (v3.1 FINAL · 사용자 승인 2026-11-29) 은 `kb/projects/space_battery/v3_1_final/` 에 해시 그대로 두고 고치지 않는다 — 기획의 주장 30 건 (V01–V30) 은 **우리 판정이 아니다** (원문을 대조한 뒤에만 상태를 올린다 · 기획 수치는 문헌 소환값처럼 우리 db 값과 섞지 않는다). 가지 (dft · dem · bms · 전기화학 · lit-reader) 는 합치지 않고 링크로만 잇는다 (bms 가지의 BRANCHES.md).
    **HTCS 는 이 트랙의 하위 가지다** (사용자 2026-12-16 *'htcs를 우주배터리 하위로 용훈 포메이션 조정해줘'*) — S6 도펀트 풀 감사 → 우주 HTCS 카드 (새 카드 · ⏹ 1호는 2026-12-23 계산 없이 닫음 · 다시 여는 조건은 `space_htcs_closed_2026_12_23.json` 에만) · 용훈 포메이션에서는 따로 절을 만들지 않고 `우주배터리` 절 안의 HTCS 행으로 싣는다 (허브 §4 · 정의 `kb/concepts/htcs.md`).
  · **Li₂S 양극 도핑 (전고체 Li–S 무음극 전지의 Li₂S bulk 도핑 · 2026-12-08 사용자 개설)** → **사용자가 1저자가 아니다** — 1저자 = **재민** (실험 쪽 · 주간보고를 쓴 사람 · 사용자 확인 2026-12-08) · 사용자는 계산 담당 · 계산 쪽 결정은 '사용자' 로 적는다 (CEI · [혁주] 와 같은 꼴) · 용훈 포메이션 절 제목은 `Li₂S 양극 도핑 (1저자 = 재민)` ·
    허브 `kb/projects/li2s_cathode_doping_track_2026_12_08.md` · 카드 `li2s_cathode_doping_screen_estimand_2026_12_08.json` (proposed) · 출발점 = 실험 쪽 주간보고 (12-07) 의 도핑 표 (PDF 는 저장소에 안 둔다) ·
    닫힌 li2s 계열 (유리) 의 재개가 아니다 (대상 = 결정 Li₂S 양극 · 사용자가 새로 열었다).
  · **Zn 배터리 (채정 · MOF-808 코팅 셀룰로스 분리막의 바인더 PVDF → PAA · 수계 Zn–I₂ · ZnSO₄ · 2026-12-21 사용자 개설)** → **1저자 = 채정** (실험 · 원고 · 사용자 확인 2026-12-21) · 사용자는 계산 담당 · 계산 쪽 결정은 '사용자' 로 적는다 (CEI · [혁주] · Li₂S 양극 도핑과 같은 꼴) · 용훈 포메이션 절 제목 `Zn 배터리 (1저자 = 채정)` · 태그 `Zn 배터리` (litdb 새 축) · 허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` · 출발점 = 채정 요청 PPT (논문 그림이 있어 저장소에 안 둔다) · ✅ 12-23 채정 답 (허브 §0): 범위 넷 (교환 · 단계별 탈용매화 · ESP · 요오드종 결합) · 2 M ZnSO₄ 첨가제 없음 · 셀룰로스 산화 처리 안 함 · 필요한 것은 그때그때 묻는다 · **날마다 진행분을 HTML 한 장** (`docs/collab/zn_day<NN>_<날짜>.html` · 1일차 = 12-23 · 웹앱 공유 보고서에 같이) · ORCA 분자 계산은 SDCP 때 설정 · 교훈 (허브 §3) 을 그대로 쓴다.
  · **Ag–C 리튬 확산 (태영 요청 · 리튬이 든 탄소와 Li–Ag 합금 곁의 Li 이동 장벽 × 리튬화 정도 · 2026-12-23 사용자 개설)** → 1저자 = **태영** (사용자 확인 2026-12-24) · 사용자는 계산 담당 · 계산 쪽 결정은 '사용자' 로 적는다 (CEI · Zn 배터리와 같은 꼴) · 용훈 포메이션 절 제목 `Ag–C 리튬 확산 (1저자 = 태영)` — W_ad 와 따로 (사용자 *'용훈 포메이션에 또 별도로 넣으면 좋을듯'*) · 도는 곳 = kgy · 허브 `kb/projects/agc_li_diffusion_track_2026_12_23.md` · 카드 `agc_li_diffusion_estimand_2026_12_23.json` (proposed — 반박 GY 뒤 사용자 비준 전에는 UMA 도 DFT 도 돌리지 않는다) · 은 분율의 경향은 장벽만으로 말하지 않는다 (띠로만) · 절대 확산 계수는 내지 않는다.
  ⚠ 2026-09-22 에 이걸 **두 번 틀렸다**: ① 넷을 다 "1저자 대기" 로 묶었고
  ② 그걸 고치면서 "1저자 = 사용자라 통지 불필요" 로 **반대쪽으로 과잉 정정**했다.
  트랙을 안 쓰면 어느 쪽인지 알 수 없다.
- **남이 읽는 공유 보고서 (docs/collab HTML · 동료 · 외부 1저자에게 보내는 글) 에는 우리 내부 사정을 최대한 뺀다** (사용자 2026-11-24 *'우리 내부 모델 사정 · DEM 9차 회신 이런 내용은 최대한 빼줘 · 그건 우리 db나 md 등에만 써서 우리만 확인하면 되는 부분'*) —
  회신 · 편지 차수와 날짜 · 내부 점검 단계 (점검 셋 · 표본 수 · 운영 기준 숫자) · 수렴 실패 · 재시도 사정 · 계산 자원 (GPU · 메모리 한도) 은 원장 · md 에만 둔다.
  보고서에는 값 · 방법 · 쓰는 법 · 한계 · "확인 중 / 확인 끝" 한 줄만 쓴다. ⚠ 값에 붙는 사용 조건 (미검증 예측 · 민감도 시나리오로만 · 방법이 섞인 비) 은 내부 사정이 아니다 — 남긴다.
- **공유 HTML 을 만들거나 새 판을 내면 웹앱 '공유 보고서' 표에 같은 작업으로 넣고, 답에 "웹앱도 고쳤다 (공유 보고서)" 를 적는다** (사용자 2026-11-24 *'앞으로 html 생성하거나 그럴 때 공유 보고서 이 부분 수정하거나 추가하는 걸 자동으로 진행해줘 · 웹앱도 수정했다고 얘기해주고'*).
  공유 HTML 은 `docs/collab/` 에 둔다 (예외: CEI 페이지 `db/properties/cei_figs/` — 표에 든 보고서의 폴더는 같은 그물에 걸린다 · `data.collab_dirs()`) · 표의 집은 `webapp/data.py` `COLLAB_REPORTS` (slug · rel · title = 문서 `<h1>` · date · track · nav_parent = 사이드바 캠페인 url · 같은 트랙의 옛 판은 earlier).
  이미 걸린 보고서를 고쳐도 웹앱이 그 파일을 그대로 띄우므로 "웹앱 공유 보고서에도 반영" 을 같이 알린다.
  장치 둘: Write/Edit 훅 (`.claude/settings.json` → `tools/collab/check_collab_registry.py --hook`) 이 표에 없으면 바로 알리고,
  `webapp/tests/test_collab_reports.py::test_every_collab_html_is_on_the_reports_page` 가 표 밖 HTML 을 빨간불로 잡는다 (Bash 로 쓴 파일은 훅이 못 본다 — 시험이 그물이다).
- **회의록을 바탕으로 한 외부 과제 문서에는 기업 이름 · 기업 얘기를 넣지 않는다** (사용자 2026-11-16 *'SDI 라는 말같은거 빼고 본질만 넣어 · 기업에 대한 얘기는 하지말고 빼'*) — 관찰 문장 · 그 문장에 대한 질문 · 계산 답만 쓴다. 문서 제목 · 파일 이름에도 넣지 않는다. 봉인된 내부 원장 (비준된 결정 · 카드 원문) 은 고치지 않는다.
- **'절대값은 안 쓰고 상대 차이만' (1저자 인용정책) 은 팀이 다 아는 전제다 — 대화에서 따로 강조 · 설명하지 않는다** (사용자 2026-10-23 *'사람들은 다 알고있는거라 호들갑 안 떨어도 돼'*). 원고 · 화면 · 편지의 값 규율 자체는 그대로다.

## 작업 원칙 (사용자 2026-11-24 · 기존 규칙과 부딪히면 기존 규칙이 앞선다)
- **주관적 결과물 (그림 · 덱 · 영상 · 원고 문장 · 웹 화면) 을 낼 때 항목별 10 점 기준표를 같이 낸다** (예: 그림 = 원칙 준수 · 가독성 · 정확성 · 출처 / 영상 = 대본 · 화면 · 목소리 · 정확성 / 원고 = 논지 · 시제 · 출처 · 영어) — 사용자가 점수 · 번호로 답할 수 있게. 숫자 결과물 (판독 · 판정) 에는 쓰지 않는다 (미리 정한 판정 규칙을 따른다).
- **화면 디자인은 `kb/methodology/design_judgment_2026_11_29.md` 틀로 판단한다** (사용자 2026-11-29 *'디자인을 판단할 때 이걸 바탕으로'* · 디자인 벤치마크 영상) — 고치기 전 · 후 **짝 비교를 먼저** 보여 주고, `node tools/design/ai_tell_check.js <파일|주소>` 로 기계 티 (제목 위 작은 라벨 · 제목 한 단어 이탤릭 · 구역 번호 · 상자 남발 · 링크 화살표) 와 실수 (글자 대비 · 묻힌 버튼 · 자리표시 글 · 가로 넘침 · 작은 터치) 를 0 으로 만든 뒤 10 점 표를 낸다 (합계 점수는 내지 않는다 · 내 점수는 확신 낮음).
- **화면 결과물은 렌더해서 직접 본다** — 코드 시험 통과만으로 '됐다' 하지 않는다: 영상 0.5–1 초 간격 전체 · 웹 데스크톱 폭 + 폰 폭 캡처 · 덱 장마다. 무엇으로 봤는지와 못 본 것을 보고에 적는다.
- **새 규칙은 짧게, 지키게 하는 건 코드로** — 같은 지적을 두 번 넘게 받은 것만 한두 줄로 적고, 가능하면 검사 도구 (자동 점검 · lint · 시험) 로 막는다. 산문 규칙만 늘리지 않는다.

## 반박 두 곳 규칙 (1저자 = 사용자 2026-11-26)
> 여기서 '1저자' 는 이 규칙을 준 사용자다 — 원고 1저자가 외부인 트랙 (CEI · B₂O₃ 원고 · [혁주]) 이어도 반박 판정은 계산 쪽 일이라 **사용자에게 묻는다**.
- 반박이 필요하면 **요청서 하나**를 만들고, **같은 프롬프트**를 Codex 반박창과 agy (Antigravity) 반박창 **둘에** 준다 — 서로의 판정문은 보지 않게 (요청서에 다른 쪽 회신을 붙이지 않는다).
- 두 결과 (인계 ZIP) 는 **함께 반입**하고, Claude 가 **항목별 대조표** (일치 · 엇갈림 · 우리 재현 · 처분) 하나로 정리한다.
- **엇갈린 칸은 한쪽을 조용히 고르지 않는다** — 1저자에게 질문한다 (권고 한 줄).
- **agy 판정은 따로 표지 (⚑보조) 를 단다** — Codex 판정과 같은 무게로 '확인됨' 처리하지 않는다 (몇 번 대조한 뒤 1저자가 정한다).
- 파일: 회신 `kb/reviews/codex_<라벨>_reply_…` · `agy_<라벨>_reply_…` (둘 다 본문에 `요청:` 역링크) · 대조표 `claude_<라벨>_reconcile_…`.
  `kb_wiki.py reviews` 가 두 회신을 다 짝짓고 agy 에 ⚑보조 를 달며, 11-26 이후 요청서에서 한 곳만 반입했거나 대조표가 없으면 경고한다 (lint 경고).

## 데이터 규율 (어기면 안 되는 것)

> **값을 인용하기 전 30초**: `canonical_registry.json`(값·status·`comparison_group`·`prohibitions`)
> → `citation_hazards.json`(BLOCKED/HOLD/CONDITIONAL/SUPERSEDED) → `db/governance/decisions.json`.
> 검증은 `python3 tools/db/validate_canonical.py`. **아래 규율은 그 원장의 사람용 요약이고,
> 충돌하면 원장이 이긴다.**

- **Band gap**: fixed-occupations nscf의 VBM/CBM 고유값만 인정. DOS-threshold 판독 금지 (~0.3 eV 과소).
  Canonical: comp1 2.066 / modelc(LPSCl1.6) 2.099 / +B2O3 1.9671 / LPSOCl(+O) 2.2309 eV
  (계별 `source_path` 는 `db/properties/canonical_registry.json` — lpsocl 만 `lpsocl_dos_gap.json` 이다).
  ✅ **네 값 다 방법일치 해소됨** — comp1 2026-08-24(2.0656 재현) · **modelc 2026-09-11**
  (fixed-occ nscf 재계산). 레지스트리 `method_integrity_flag.severity` 가 둘 다 *"해소됨"* 이다.
  ⛔ 2026-09-18 정정: 이 줄은 *"modelc 는 실행본이 **영구** 미해소"* 라고 적혀 있었고 **7일 낡았었다**.
  원장이 이미 해소로 바뀐 뒤에도 여기가 안 바뀌어서, 다음 사람이 멀쩡한 값을 의심하게 만든다
  (실제로 그랬다). **원장을 고쳤으면 이 파일도 같이 본다.**
- **BVSE** (tools/comp1_v3/): ⛔ **softBV 가 아니다** — b=0.37 고정 Brown 형식 BV 합, Li–X R0 = S 2.105 / Cl 2.249 / O 1.466
  (Li–O 만 Brown–Altermatt 값으로 확인 · **S·Cl 은 출처 기록 없음** · 이 값이면 실제 Li 자리 BVS ≈ 1.7); BVSE=(BVS−1)² (valence² · Morse·Coulomb 항 없음 · eV 아님);
  ⚠ 2026-10-21 정정: 이 줄이 'softBV' 라고 적혀 있어서 B₂O₃ 원고 Methods 가 softBV 논문(Chen & Adams 2017)을 출처로 달았다 —
  코드 주석('Brown')과 `kb/concepts/bvse.md`(07-27 정정)는 이미 아니라고 했다. 문헌 BVSE(Morse형 eV)와 같은 축에 놓지 않는다.
  ~0.25 Å voxel; 채널% = above-min ≤ iso. **정량·순위는 원본 주기셀 값만** 인용(큐빅 박스는 표시용, ±1.3%p 표본 편차).
- **MLIP-MD** (tools/modelc_v3/, tools/ionic/): UMA-s-1p1(omat), Langevin NVT, dt 2 fs, friction 0.02,
  equilib 5 ps / prod 200 ps, **MSD 창 2–50 ps 고정**, 아레니우스는 600/800/1000 K 3점(400/500 K 제외 판정),
  σ는 Nernst–Einstein(Haven=1) — **절대값 인용 금지, 비율도 멀티시드 판정만**(단일시드 1.33× 철회 사례, SEMIFINAL 2026-07-09).
  · Ea 오차막대는 600 K 3-시드 — ⛔ **이 줄은 결정계(modelc·lpsocl box331 558원자)에만 해당한다.**
    2026-09-22 회신 BS 에서 1저자가 잡았다: 범위를 안 적어 둬서 이 문장이 **소셀 유리 캠페인 서술에
    딸려 들어갔고**, 정작 그 카드는 처음에 600 K 를 **감김으로 배제**했다(5 ps lag p90 MSD 48.9 Å² =
    무상관 한계 48.88, 상한 550 K). ⭐ 2026-09-28 회신 CH 가 결과 전 편입 규칙을 줬고(C1·C2 만으로 정한다 · 초과분은 기록),
    09-29 600 K 파일럿이 C1·C2(MTO · 보수 σ 8.8σ) 통과 → **셋째 점 편입** (p90² 중앙 55.7 · 최대 70.4 · MSD@50 51.8 Å² 기록 ·
    `lpscl_smallcell_glass_md_amendment_ch_2026_09_28.json` · 개정 결정은 09-30 사용자 비준 · active). 유리 쪽 오차막대는 **구조(담금질) 시드 5 의 IQR** 이고
    **풀링 금지**다 — 속도 시드의 열잡음과 **다른 양**이다. 계마다 카드가 온도·시드를 따로 선언한다.
    ⛔ **2026-09-30 이 소셀 유리 캠페인은 닫혔다** (외부 1저자 회신 CN · 카드 §4 **갈래1**): 본 런 C2 465 K 0/5 · 550 K 1/5 →
    N_pass **1/15** (400 K 제외 1/10 · 600 K 포함 2/11) ⇒ **이 유리의 Li 수송 계수·Ea 를 보고하지 않는다** — 위 600 K 편입은
    쓰일 곳이 없어졌다. ⚠ *'이 온도에서 확산하지 않는다'* 로 읽지 않는다 (C1 11/11 · 550 K 는 경계 4 · 통과 1 로 문턱 부근 ·
    600 K 는 명확히 통과). 허용·금지 문장은 마감 `lpscl_smallcell_glass_md_closed_2026_09_30.json` 에서만 가져온다
    (결정 `D-2026-09-30-lpscl-smallcell-glass-closed` · 판정은 외부 1저자 확정 · 사용자 비준 09-30 · active).
    ⏭ 같은 날 **새 카드 v2 (잠정)** — 550 K 800 ps · 600 K 400 ps · 같은 5 시드 · 새 난수 · 기계–시드 교차
    (`lpscl_smallcell_glass_md_v2_estimand_2026_09_30.json` · `D-2026-09-30-lpscl-smallcell-glass-md-v2` **proposed** · 사용자 실행 승인 ·
    외부 1저자 동의 대기 = 편지 CO). **옛 카드의 재개가 아니다** · 절대값·상온 전도도는 v2 에서도 안 낸다 · 옛 런은 v2 판정에 안 쓴다.
    ⏩ **2026-10-30 li2s 트랙 전체를 닫았다** (사용자 위임 · 편지 DA 는 발송 안 함): v2 (10-05 v2-2) · 대조 계 (10-19 c2) · B 650 K (b2 · R 없음) · 모델 검증 (p1) 의
    확정 · 금지 문장과 미해결 목록은 **`lpscl_smallcell_glass_track_closed_2026_10_30.json` 에서만** 가져온다 (`D-2026-10-30-lpscl-smallcell-glass-track-closed` · 재개 조건 없음 · 새 질문은 새 트랙).
    ⏹ 그 뒤 연 li2s-2 (11-10 · `lpscl_glass_dense_window_closed_2026_11_10.json`) · li2s-3 (11-16 · `lpscl_glass_dense_protocol_ensemble_closed_2026_11_16.json`) 도 닫았고
    **li2s 계열은 여기서 끝이다** (사용자 2026-11-16 · 새 li2s 트랙을 제안하지 않는다 — 위 '1저자' 절 li2s 줄).
  ⭐ **1저자 인용정책 2026-09-18**: *"절대값은 안 쓰고, QE 시뮬레이션에서 나온 값의 **상대 차이**가
  난다 이 정도로만 쓴다."* ⇒ σ·D 뿐 아니라 **Ea 도 계 간 상대차로만** 쓴다. 레지스트리에서
  `canonical · citable` 로 올라간 값도 이 정책 아래 있다 — canonical 은 *값이 확정*이라는 뜻이지
  *절대값을 인용해도 된다*는 뜻이 아니다.
- **UMA는 Li₃N에 사용 금지** (2026-06 결정론적 편향 판정). LPSCl 계열 MD에는 UMA가 검증된 표준.
- ⛔ **argyrodite 셀의 DFT 이완은 고정셀 + EOS 가 기본이다 — vc-relax 를 쓰지 않는다** (사용자 2026-10-15 *"이 사항은 기본인데"*):
  등방 스케일 부피 격자 → BM3 → V₀ 에서 **이온만** relax (정본 `kb/methodology/computational_methods_canonical.md` §3-1 —
  정적 스냅숏 셀은 cubic 이 아니라 vc-relax 셀 뒤틀림은 배치 선택의 인공물 · 유한 기저 Pulay 함정).
  예외는 **사용자 허락**으로만: 2026-09 새 Nd PP 결합 세기 보기 1 회 · 2026-10-15 비-argyrodite 기준상 Li₂S·Li₃PS₄ vc-relax 2 잡 · 2026-10-19 그 9 월 Nd 구조 (새 vc-relax 아님) 를 분해 · Bader · ELF 에 재사용 (`D-2026-10-19-nd-q23-ppswap-structure`) · 2026-10-23 Nd Q2 분해 생성물 (비-argyrodite 기준 결정 · MP 엔트리 구조에서 시작) vc-relax (`D-2026-10-23-nd-q2-decomp-card`) · 2026-10-27 CEI 생성물 띠틈 결정 9 + 대조 잡 P₂O₅ 1 vc-relax (MP 엔트리 구조 · 9월 CEI 띠틈과 같은 체인 · 분자결정 SO₂·S₂Cl₂ 는 MP 셀 고정 · `D-2026-10-27-cei-product-gaps` + 개정 1) · 2026-11-16 [혁주] Li₂ZrO₃ 띠틈 1 vc-relax (MP 관측 구조 · 같은 체인 · `D-2026-11-16-hyeokju-lzo-stage2a-li2zro3-gap`) · 2026-11-17 [혁주] 생성물 ZrO₂ 띠틈 1 vc-relax (MP 관측 구조 · 같은 체인 · `D-2026-11-17-hyeokju-lzo-stage2a-amend2-zro2`) · 2026-12-03 [혁주] Li₂ZrO₃ ibb 재현 1 vc-relax (11-16 과 같은 입력 · 기계 확인 · 값은 11-16 카드 그대로 · 사용자 12-03) · 2026-12-08 [Li₂S 양극 도핑] E1 기준상 DFT vc-relax ≤ 6 잡 (비-argyrodite 기준 결정 · MP 구조에서 시작 · UMA 껍질 LP 에서 이긴 상만 · 프리미티브 Li₂S 는 10-09 것 · 사용자 *'다 권고대로'* · 카드 초안 개정 2 G3 · `D-2026-12-08-li2s-cathode-doping-screen` 은 2026-12-08 사용자 비준 · active (*'다 권고대로 할게'* · 개정 2 그대로 · 739cede4)).
  ⚠ 2026-10-14 Nd 자리 카드 G3 에 내가 'vc-relax' 를 적었다 (10-15 결과 전 개정) — **카드·입력에 이완 방식을 적을 때 이 줄부터 본다.**
  ⭐ **EOS 는 조건부다 — 압력 어림이 먼저** (사용자 2026-10-23 *'앞으로 이런 경우가 있으면 eos까지 갈 필요가 없는거넹'* → 규칙으로 비준):
  기준 셀에서 **이온 이완** (tstress) → 셀마다 ΔE_V ≈ −P²V/(2B) (B = 우리 DFT B₀ 21.7–32.5 GPa 범위 전체로) →
  **|P| ≤ 2 GPa 이고 그 보정이 결론 (부호 · 문턱) 을 못 바꾸면 EOS 를 돌리지 않는다** (보정 전 · 후를 같이 싣는다) · 바꿀 수 있으면 그 셀만 EOS.
  근거 = Nd Q1: 단일점 +0.24 → 기준 셀 이온 이완 +0.59 → EOS V₀ +0.49 eV/Nd · 압력 어림 −0.098 대 EOS −0.100 · EOS 12 점 + V₀ 2 잡이 kgy 일주일이었다.
  ⛔ **이온 이완은 빼지 않는다** (제일 크게 움직인 게 이온 이완 +0.35) · 이미 봉인된 카드의 EOS 규칙 (Nd Q1 G3 등) 은 그대로 두고 **새 카드부터** 쓴다.
  UMA 경로는 형상 무제한 셀 필터라 셀 정책이 다르다 (`db/properties/cell_policy_gap_2026_09_13.json` GAP-1·2).
- **장벽(Ea)을 인용할 때는 홉 수 검산 한 줄을 같이 싣는다** (1저자 2026-09-27 · `D-2026-09-27-barrier-hop-count`):
  Γ = ν₀·exp(−Ea/kT) (ν₀ 10¹³ s⁻¹ **가정** · T 명시) · 평균 대기 1/Γ · 시간 창 t 가 있으면 N = Γ·t.
  "빠르다/느리다" 서술이 이 줄과 차수에서 모순이면 쓰지 않는다. 차수 검산이지 확산계수·전도도가 아니다.
  구현 `tools/sei/collect_neb.py::hop_check` (계기: li2026 JACS 의 0.97 eV → 243 s 동안 N ≈ 0.1).
- **짧은 MD 에서 '반응·분해 없음 · 안정' 을 쓸 때는 관측창 한 줄을 같이 싣는다** (사용자 2026-10-05 · `D-2026-10-05-md-observation-window`):
  Ea₁ = kT·ln(ν₀·t·n) (ν₀ 10¹³ s⁻¹ **가정** · T · 궤적 총 시간 t · 반응 기회 n 명시 · 정상성 가정) 은 **기대 사건 1 개인 장벽**이다 —
  그 장벽의 반응도 63 % 만 보이고 더 높은 장벽도 보일 수 있다 (절대 경계 아님). 95 % 검출은 Ea₉₅ = kT·ln(ν₀·t·n / (−ln 0.05)).
  꼴: *'관측창 (…): 기대 사건 1 ≈ Ea₁ eV (검출 63 %) · 95 % 검출 ≈ Ea₉₅ eV'* — *'그보다 높은 장벽은 못 본다'* 꼴은 쓰지 않는다
  (Ea₁ 예: 5 ps·298 K ≈ 0.10 eV · 20 ns·350 K ≈ 0.37 eV · 셀 3 h ≈ 1.0 eV). 홉 수 검산의 거울상이다.
  ⏩ 개정 1 `D-2026-11-09-md-observation-window-amend1` (사용자 비준 2026-11-09 · Codex DV Q7 → DX · DY 문구 확인) — 원 결정 문구는 봉인 그대로 둔다.
  구현 `tools/sei/collect_neb.py::observation_window` · `--obs_window T t [n]` (계기: kim2026 Adv. Energy Mater. 5 ps AIMD '무반응').
- **화학결합 규모(≳ 2 eV) 흡착·결합에너지는 공개 구조가 있으면 결합 자리 배위수부터 센다** (사용자 2026-10-05 · `D-2026-10-05-adsorption-site-coordination`):
  저배위(단글링 본드 · 과환원 · 수산화 없음) 자리면 '그 자리의 결합 포화 에너지' 로만 쓰고 표면 일반 흡착 세기·기전 근거로 쓰지 않는다 ·
  구조가 없으면 '배위 미확인' 을 같이 적는다 · 우리 흡착 결과 기록도 배위수를 싣는다 (계기: yuan2026 Nat. Commun. SiO₂–TFSI⁻ 3.11 eV = 1-배위 Si).
- **양극 쪽 산화 · CEI 판단은 우리 셀 작동창 2.5–4.25 V (vs Li/Li⁺) 에서 한다** (사용자 2026-11-09 *"li 대비 2.5~4.25V 로 판단해야돼 · 우리 cycle 은 저렇게 돌아가니까"*) — Li 금속 쪽은 0 V.
  grand-potential 산화 개시 (2.14 V 류) 는 이 창 아래라 **창 전체가 열역학적 산화 구간**이다 ⇒ '안정' 은 창 안의 분해 산물 · 부동태로 판단한다 (예: O 단독 대조에서 Li₃PO₄ 는 창 맨 아래 2.50–2.70 V 에서만 평형 · 위는 Li₄P₂O₇ → LiPO₃ → P₂O₅ · `kb/concepts/se_redox_frontier.md` 4 장 ④).
- 평균류 지표(site mean-3p 등)는 **그림 표시 창과 동일한 창**(-8..0 eV)으로 계산·인용.
- 슬랩 계산은 기하 승계(verified-carry: 마지막 ATOMIC_POSITIONS 스플라이스 + 검증) + local-TF/저β 믹싱.

## 그림 하우스 스타일 (모든 새 그림)
- `tools/figures/house_style.py` import (INK #1f2937, MUT #6b7280; 원소 팔레트 Li #0d9488 / P #7c3aed /
  S #c05621 / Cl #65a30d / O #be123c / B #0284c7; gap 밴드 #fef9c3 + #2563eb dashed).
- spines top/right 제거, dpi 300, 같은 계열 그림은 기존 family와 양식 통일.
- 데이터 그림은 **Origin-ready CSV를 동시 출력**해 db/properties/에 등록 (열 이름 명시적).
- .opju 자동화는 클라우드에선 불가 — 로컬 Windows Claude Code + originpro로 (CSV가 우리 쪽 절반).
- **발표 덱 (08-18 랩 템플릿)**: 아래 화살표는 08-18 덱 4장의 그림 (`image8.png` 크롭 · `kb/seminars/build_cascade_briefing_2026_10.py::down_arrow`) 이 **표준**이다 — 벡터로 다시 그리지 않는다 (사용자 2026-10-13 *'화살표는 원복했어 저게 표준이야'* · Codex CW 가 흐리다고 했지만 사용자 결정).
- **발표 덱 영어 문구는 내기 전에 문법·어순을 확인한다** (사용자 2026-10-13 · 지도교수가 영어 문법에 예민): 문장/조각 구분 (문장 = 마침표 · 조각 = 마침표 없음) · 목록 병렬 (단수·복수·품사) · 직렬 쉼표 (A, B, and C) · 관사 · DFT 에서 두 뜻인 말 피하기 ('cell' → battery cell / simulation cell) · ■ 제목 형식은 덱 안에서 통일.
  · **본문 · bullet · 아래 줄에 '라벨: 내용' 콜론 문장을 쓰지 않는다** (사용자 2026-10-13 *'우리 : 이런 문장 잘 안써'*) — 문장이나 그냥 구로 쓴다. 08-18 덱은 콜론을 'Step N: …' 같은 장 제목과 약어 풀이에만 썼다 (191 문단 중 18).
  · **장 제목은 08-18 덱 순서를 따른다 — Introduction → Results & Discussion** (사용자 2026-10-13 *'introduction - results & discussion 이게 순서적으로 맞아'*) — 본문 장에 'Approach' · 'Progress' 같은 새 장 이름을 만들지 않는다.
  · **'gate' 같은 은어를 슬라이드에 쓰지 않는다** (사용자 2026-10-13 *'gate 같은 단어는 안썼으면'*) — 평이한 말로 쓴다: *(used for screening)* · *(not used for screening)* · 그림 라벨 'gate funnel' → 'literature thresholds'.
  · **출처 표기는 랩 표준** (사용자 2026-10-13 *'논문 표기가 우리 랩 표준'*): *저널 약칭*, 권, 첫 쪽 (연도). — 예 *Chem. Commun.*, 62, 10277 (2026). 저자 이름을 넣지 않는다 (08-18 덱 그대로). 내가 다른 꼴 (쉼표 없음 · 저자 앞세움) 로 바꿨다가 되돌렸다.

## 계산 자원 (최종 갱신 2026-09-23 — KISTI 종료 반영)
- ⛔⛔ **KISTI neuron(x3430a02) — 접근 종료 (1저자 2026-09-15)**. 새 계산을 KISTI 로 계획하지 않는다.
  ⚠ 2026-09-23 에 이 줄이 살아 있는 채로 남아 있어서 W_ad SE|SE 를 KISTI 로 옮기자고 제안했다가 1저자가 잡았다
  (기록은 `db/properties/lpscl_li2s_layer1_closed_2026_09_15.json` 에만 있었다). **우리 기계는 전부 단일 노드**다 —
  gabia A6000 48 GB · host 62 GB / kgy 3090 24 GB (공유) / V100 32 GB. MPI 분할은 노드 총량을 못 넘는다.
  ⇒ QE 추정(`Estimated max dynamical RAM`)이 그 안에 안 들면 **질문·모델 크기를 바꾼다** (li2s 선례: 400 → 120 원자).
  (옛 기록: Slurm · QOS 제출 제한 · scancel 직후 재제출 금지 · pseudo /scratch/x3430a02/kgy/manuscript_support/pseudo)
- ⭐⭐ **1저자 (2026-09-23): 큰 계산은 GPU 로.** W_ad DFT 같은 큰 잡을 CPU(host RAM)로 돌리는 계획을 세우지 않는다 ⇒
  큰 잡의 메모리 상한은 **GPU 한 장** (gabia 48 GB).
  ⛔⛔ **QE 계산 실행(run)은 CPU 로 안 한다 · 검사(check)는 CPU 로 해도 된다** (사용자 2026-10-11 *"검사용으로 cpu 쓰는건 되는데 run으로는 안쓴다"*).
  · 검사 = 메모리 추정치 읽기 프로브 (`Estimated max dynamical RAM` · 수 초~90 초 · timeout/PID 로 끝냄) · 입력 생성·파싱 · 작은 확인. 결과를 내는 계산은 아니다.
  · run = 결과를 내는 SCF·relax·NEB·nscf 전부 → GPU pw.x / neb.x.
  ⚠ 10-11 에 이걸 **두 번 틀렸다**: ① 사용자 *"qe 관련해서 cpu 안쓴다니까"* 를 듣고 검사 프로브까지 금지로 넓혀 이 자리를 고쳤고
  ② 그 직후 사용자가 *"검사용은 되는데 run 으로는 안쓴다"* 로 바로잡았다 — 09-23 의 같은 정정 (*"ㄴㄴ 이런 큰작업은 gpu로 하라는 얘기였어"*) 을 반대 방향으로 반복했다.
  사용자 말이 짧으면 **검사인지 run 인지** 를 먼저 가른다.
  ⭐ **CPU 를 쓰는 블록을 낼 때는 첫 줄에 '검사용 (메모리 프로브 · run 아님 · N 초 뒤 자동 종료)' 이라고 먼저 말한다** (사용자 10-11 *"아 메모리 프로브 용이면 괜찮아 · 그걸 얘기해줘야지"* — 10-11 의 혼선은 내가 그 한 줄을 안 써서 생겼다).
- **kgy** (RTX3090, QE-GPU + uma env): ssh kgy@59.12.161.91.
  · ⭐ **kgy 에서 gabia 로 바로 scp 가 된다** (2026-10-30 실측 · `scp root@121.78.116.27:<경로> ~/` 가 비밀번호 없이 됐다) — gabia 파일을 kgy 로 옮길 때 WSL 중계가 필요 없다. 반대 방향 (gabia → kgy) 은 안 재 봤다.
  ⛔⛔ **QE-GPU 런타임은 추측하지 말고 `ldd` 로 바이너리에게 묻는다.** 2026-09-08 에
  같은 자리에서 **세 번** 틀렸다: ① conda mpirun 탓 → ② 런처를 뺐더니 `libgomp: TODO`
  → ③ hpcx 를 자동탐지했는데 kgy 의 pw.x 는 **`~/apps/openmpi-4.1.6`** 로 빌드돼 있었다
  (hpcx 에서 오는 건 scalapack 뿐). 머신마다 다르므로 규칙이 아니라 링크가 근거다.
  ```
  ldd <pw.x> | grep -E "libmpi|libnvomp|libgomp"   # ← 항상 여기서 시작
  M=$(ldd <pw.x> | awk '/libmpi\.so/{print $3}')   # 실제 링크된 MPI
  export OPAL_PREFIX=$(dirname $(dirname $M)) PATH=$OPAL_PREFIX/bin:$PATH
  export LD_LIBRARY_PATH=$(dirname $M):<nvhpc>/compilers/lib:/usr/local/cuda-12.6/lib64
  export OMP_NUM_THREADS=1     # libnvomp + libgomp 동시 링크 시 필수
  $OPAL_PREFIX/bin/mpirun --oversubscribe -np 1 <pw.x> -nk 1 -in x.in > x.out
  ```
  ★ `libnvomp` 와 `libgomp` 가 **둘 다** 링크돼 있으면(kgy: libfftw3_omp 가 GNU 를 끌고 옴)
  OpenMP 런타임이 둘이라 `libgomp: TODO` 로 즉사한다 → `OMP_NUM_THREADS=1`.
  `tools/doping/run_force_check_scf.sh` 가 이 전부를 ldd 에서 유도하고, 못 읽으면
  **시작하지 않는다**.
  · pw.x 를 던지기 전 `nvidia-smi` 로 **python3(UMA)가 GPU 를 쓰고 있는지** 본다 — kgy 도 공유다.
  · **uma python = `/home/kgy/apps/miniforge3/envs/uma/bin/python`** (실측 2026-09-20 ·
    fairchem ok · torch 2.8.0+cu128). envs 는 `dft · mpm · uma` 셋이다.
    ⭐ **2026-10-21: uma env 에 simple-dftd3 (python `dftd3`) 1.6.0 을 pip 로 깔았다** — 그 전엔 없어서 W_ad ② 러너 (UMA+D3 · `--d3 dftd3`) 가
    시작을 거부했다 (`No module named 'dftd3'` · kgy 에서 UMA+D3 를 돌린 첫 번째). gabia 와 같은 판 · cp311 manylinux_2_28 휠 ·
    `pip install --dry-run` 에서 dftd3 하나만 (cffi · pycparser 는 있었다) · numpy 2.4.6 · torch 그대로. D3 구현을 바꾸지 않는다.
    ⚠ `/proc/<pid>/exe` 는 `…/bin/python3.11` 로 풀리는데, **버전이 안 박힌 `…/bin/python` 을
    쓴다** — 3.11 이 올라가도 안 깨진다. base 는 `/home/kgy/apps/miniforge3/bin/python3` 라
    `import fairchem` 이 실패한다. tmux·자식 프로세스엔 **절대경로**를 박는다
    (러너면 `--python <절대경로>` 도 같이 — 자식이 base 로 떨어진다).
  · ⭐ **경로를 모르면 `/proc/<pid>/exe` 에게 묻는다 — 추측·히스토리보다 이게 낫다.**
    ```
    pgrep -af disorder_ensemble_diffusion     # ① PID 를 얻는다 (경로는 여기서 안 나온다)
    readlink -f /proc/<pid>/exe               # ② 실제 인터프리터 — 이게 정답이다
    ```
    `pgrep -af` 는 **친 그대로의 토큰**(`python3`)을 주지 해석된 경로를 안 준다. 종전 지침은
    `~/.bash_history` 를 보라고 했는데, **돌고 있는 잡이 있으면 `/proc` 이 더 정확하다**
    (히스토리는 그 줄이 실제로 성공했는지 모른다). 2026-09-20 에 이걸로 한 번에 잡았다.
- **gabia** (A6000 단일 GPU, QE-GPU + fairchem/UMA): root@121.78.116.27. **pw.x와 UMA 동시 실행 금지** (VRAM 47/48 GB 점유 사례) — nvidia-smi 로 확인 후 실행.
  · ⭐ **어느 잡이 GPU 냐를 먼저 가른다 — 2026-09-22 에 여기서 틀렸다.**
    **GPU 줄**: **탄성(el)** · NEB(`qe-7.4.1-gpu/bin/neb.x`) · G1 · PP-swap vc-relax · UMA MD/담금질.
    **CPU 줄**: LOBSTER SCF/nscf 등 `qe-7.4.1-cpu` 빌드.
    ⇒ **CPU pw.x 와 UMA 는 공존한다**(2026-09-22 실측: LOBSTER 8랭크 CPU 799 %·RSS 39.6 GB 가
      UMA 담금질 시작 전후로 **불변**). 금지는 **GPU pw.x ↔ UMA** 에만 걸린다.
  · ✅ **2026-10-01 탄성 strain_23_m 을 EXIT 로 약 1 시간 세웠다가 재개했다** (`D-2026-10-01-gabia-elastic-pause-wad-uma` · 사용자 *"23_m 을 잠깐 stop했다가 하자"* · 이번 한 번으로 끝남):
    02:27 러너 bash 만 STOP (T) → 감시 `stop23m.sh` 가 BFGS 스텝 끝에서 EXIT → 그동안 W_ad SE 쌍 UMA 8+8 (≈ 49 분 · li2s MD 옆 · 시작 문턱 12,000 · 감시 45,500 발동 0) →
    03:28 얼린 러너 `kill -9` → 새 러너 tmux `el_mc2x_1001` (`stopped` + .bfgs → restart · 새 출력에 *Atomic positions and unit cell read from directory* ·
    *initial density is read from file* · *Starting wfcs from file* 확인 · 첫 SCF 뒤 `number of bfgs steps = 20` — 19 에서 섰으니 이력 승계 ✓). 같은 정지가 다시 필요하면 **새 결정**을 받는다.
    ⚠ 새 출력의 `반복 N회` (watch) 는 **새 파일의 SCF 반복 수**라 이어서 도는지 알려 주지 않는다 — 위 세 줄과 첫 SCF 뒤 `number of bfgs steps` 로 가른다.
  · ✅ **2026-10-14 예외 (7) — 2026-10-16 12:48:08 소멸** (gabia 몫 3 런 rc 0 · 각 9.2 h · 가드 발동 0 · 피크 합계 39,351 MiB · 우리 MD 최대 2,096 MiB · 기록 `lpscl_glass_bmeas_650k_runlog_2026_10_14.json` `✅_완주_gabia_2026_10_16`) ⇒ **지금 살아 있는 공존 예외 0 건** · 새 공존은 새 결정 (A 650 K 포함). 아래는 그 예외의 기록이다 (`D-2026-10-14-gabia-uma-coexist-pwx-li2s-bmeas-650k` · 사용자 10-14 *"(나) 카드 하나 더 … 한번 해봐"* → AskUserQuestion '지금 시작 (잠정)' 비준): li2s **B 측정 가능 조건 카드 (잠정) 의 B 650 K · 400 ps gabia 몫 3 런만** (seed2·4·5 · `--seed` 2000 + 시드 · 한 번에 하나) · 곁의 GPU pw.x = Li₃Nd r2 → 그 뒤 재개되는 탄성 · 가드는 예외 (6) 과 같다 · 러너 `tools/ionic/glass_main_queue_gabia.sh` `PRESET=bmeas650` (카드 결정은 **proposed** — `CARD_STATE_OK 'active proposed'` 로 '잠정 실행' 줄을 찍고 돈다 · 예외 결정은 늘 active 여야 한다). 3 런이 끝나면 소멸 · ② 단계 A 650 K · 다른 UMA 런 · 다른 GPU pw.x 잡 · kgy 몫으로 넘어가지 않는다 (A 650 K 는 새 결정). kgy 몫 (seed1·3) 은 공존 예외 대상이 아니다 (`run_600k_kgy.sh` `PRESET=bmeas650` · cascade v7 · Nd 어닐 옆).
  · ✅ **2026-10-13 예외 (6) — 2026-10-14 19:47:20 소멸** (gabia 몫 3 런 rc 0 · 가드 발동 0 · 피크 합계 39,351 MiB · 기록 `lpscl_glass_control_li3ps4_runlog_2026_10_05.json` `✅_완주_600K_2026_10_14`) → 10-14 예외 (7) 이 대체 (원장 superseded · 승인 내용 그대로 지문만 다시 냄). 아래는 그 예외의 기록이다 (`D-2026-10-13-gabia-uma-coexist-pwx-li2s-control-600k` · 사용자 10-13 *"저번처럼 gabia, kgy에서 나눠 돌리자"* → AskUserQuestion 비준): li2s **대조 계 B 600 K · 400 ps 의 gabia 몫 3 런만** (seed2·4·5 · 카드 §1b 시드–기계 대응 · 한 번에 하나) · 곁의 GPU pw.x = **Li₃Nd r2** (37.2 GB) → 그 뒤 재개되는 탄성 · 가드는 예외 (5) 와 같다 + **pw.x 작업방 둘 감시** (`PWX_WATCH` = `sei_control/li3nd_mp-976264_p333_r2` · `elastic_modelc_2x` · 하나라도 *.out 이 없으면 시작 거부 14) + `nvidia-smi pmon` 점유 표본 · 러너 `tools/ionic/glass_main_queue_gabia.sh` `SYSTEM=B` (`EXCEPTION_ID`·`CARD_DECISION` 기본값 = 이 예외·카드). 3 런이 끝나면 소멸 · 다른 UMA 런·다른 GPU pw.x 잡 (r1·r3)·kgy 몫으로 넘어가지 않는다. kgy 몫 (seed1·3) 은 공존 예외 대상이 아니다 — 사용자 10-13 *"지금 cascade 옆에서"* (`db/inputs/lpscl_glass_control_li3ps4_2026_10_05/run_600k_kgy.sh`).
  · 소멸한 예외 (5) (`D-2026-10-05-gabia-uma-coexist-elastic-li2s-control` · li2s 대조 B 담금질 gabia 몫 3 시드 · 탄성 옆 · pmon 점유 표본): **10-11 19:39:47 소멸** (3 시드 rc 0 · 가드 발동 0) → 10-13 예외 (6) 이 대체 (원장 superseded · 승인 내용 그대로 지문만 다시 냄). 바로 아래 '1건' 줄은 옛 (4) 기록이다.
  · ⚠ **지금 살아 있는 예외는 1건 — 범위가 좁다** (`D-2026-09-30-gabia-uma-coexist-elastic-li2s-v2` · 사용자 09-30 *"옛 예외와 같은 조건"*):
    li2s 유리 MD **v2 카드(잠정) 첫 묶음의 gabia 몫 5 런만** (600 K seed2·4·5 · 400 ps · 550 K seed1·3 · 800 ps · `--seed` 1000 + 시드) ·
    조건·가드·러너는 아래 옛 예외(3)와 **같다** (러너 `EXCEPTION_ID` 기본값 = v2). 5 런이 끝나거나 탄성이 끝나면 소멸한다. ⏩ **10-03 16:56:59 소멸** (gabia 몫 5 런 끝 · 가드 발동 0) ⇒ **지금 살아 있는 공존 예외 0 건** — 원장 어휘에 '소멸' 이 없고 비준 다이제스트가 status_history 까지 덮어서 결정 항목은 **안 건드렸다** (`decision_state` active 로 남지만 효력 없음 · 소멸 기록 = `lpscl_smallcell_glass_md_v2_runlog_2026_10_01.json` `✅_완주_2026_10_03`). 새 공존은 새 결정.
    옛 예외(3)는 **2026-09-30 14:47:57 소멸**했고 (gabia 몫 4 런 끝 · 피크 GPU 합계 43,391 MiB) 새 예외가 명시적으로 **대체·재봉인**했다 —
    옛 ID 로는 러너가 결정 검사에서 멈춘다. 아래는 옛 예외(3)의 기록이다
    (`D-2026-09-29-gabia-uma-coexist-elastic-li2s-main` · 1저자 09-29 *"직렬로 하나씩"*):
    li2s 본 런 **gabia 몫 4 런만**(465 K seed5 · 550 K seed3·4·5) 탄성 modelc_2x (GPU pw.x) 옆에서 **한 번에 하나씩** ·
    (⚠ 09-29 원문 '나머지 8 런 · 550 K seed1–5' 는 셈 오류 — 550 K seed1 = 파일럿 P-2 겸용 · 실제 남은 본 런 7 · seed1·2 세 런은 1저자 09-29 저녁 결정으로 **kgy** ·
    기록 `lpscl_smallcell_glass_md_amendment_ch_2026_09_28.json` `✅_본런_2차_배치_kgy_2026_09_29`) ·
    러너 `tools/ionic/glass_main_queue_gabia.sh` 가 건다: GPU 합계 > **46,000** · 우리 MD > **3,500 MiB**(300 s 뒤) · host < 8,192 MiB ·
    탄성 최신 .out 에 새 GPU 메모리 오류 → **우리 MD 만** kill 하고 예외를 닫는다 (큐 정지). 시작은 합계 ≤ 42,500 일 때만.
    ⛔ 다른 UMA 런·다른 GPU pw.x 잡·둘 이상 동시로 **넘어가지 않는다**. gabia 몫 4 런이 끝나거나 탄성이 끝나면 소멸한다 (남은 범위는 쓰이지 않는다).
    ⚠ **탄성 쪽 과학 조건은 09-11 에 이미 조건부다** (`D-2026-09-11-elastic-conv-threshold` 2차 개정 · ratified): 공존 허용 ·
    대신 탄성 잡이 하나라도 OOM·비정상 종료면 **modelc_2x 를 처음부터**. 2026-09-28 에 내가 이 개정을 못 보고 사전등록 원문만 보고
    *'공존하면 탄성 결과가 무효'* 라고 말했다 — **사전등록을 인용할 땐 `amendment` 파일까지 본다.**
    (09-11 개정의 '중단' 은 경합으로 인한 비정상 종료다 — 09-27 23_p 의 EXIT 통제 정지 + BFGS 이력 승계는 해당 안 됨 · 1저자 09-29)
  · 소멸한 예외: `D-2026-09-28-gabia-uma-coexist-v4-li2s465` (V4 ↔ 465 K seed3·4 · 3,500 MiB) 는 **쓰이지 않고** 소멸했다 —
    V4 러너 START_MAX 2048 때문에 대기 모드로 떴고, V4 가 끝난 6 초 뒤 단독으로 발사됐다 (09-28 20:36).
  · 옛 예외: 2026-09-23 에 준 예외 1건(SE|SE 대조 DFT 5잡 · `D-2026-09-23-gabia-gpu-exception-sese`)은
    **실행 전에 철회했고 쓰인 적이 없다** (1저자 · 같은 날). 6층 슬랩의 CPU 추정치가 50–56 GB 로 48 GB 를 넘었다
    (GPU OOM 실측이 아니다). 4층 SE|SE · CP2K · 다른 GPU pw.x 잡에 **자동으로 넘어가지 않는다** — 필요하면 새 결정을 받는다.
    러너 `tools/wad/run_sese_gpu.sh` 는 `ALLOW_UMA_COEXIST=1` 을 줘도, 원장에서 **active** 인 결정 ID 가 아니면
    시작하지 않는다 (⑧ 게이트 · 철회된 이 ID 가 기본값이라 그대로 켜면 막힌다).
  · 📏 **VRAM 실측**: **탄성 41 GB** (`kb/projects/cascade_rebuild_log_2026_09.md` §3-1 —
    그것 때문에 **V100 서버를 새로 세웠다**) · **UMA 담금질 120원자 1.5 GB**(호스트 RSS 2 GB).
    ⇒ 탄성 + UMA = 42.5/49 GB 로 **들어는 가지만** 여유 6.5 GB 다. 47/48 사례의 재현이라 **안 한다** — 단 위 예외 1건만 (09-30 옛 (3) 소멸 → (4) v2 5 런)
    (modelc_2x 23_p 실측 **30.6 GB (첫 SCF) → 40.0 GB (09-29 01:26)** — pw.x VRAM 은 계산 단계마다 다르다 · 기록 피크 41.2 GB
    + li2s 120 원자 MD 1 런 **2.0 GB** = 최악 43.2 / 49.1 GB). ⚠ 한 시점 값으로 '보통' 을 말하지 마라 — 첫 SCF 의 30.6 을 보통으로 적었다가 틀렸다.
  ⚠ 내가 `build_elastic_strain_inputs.py`(입력 **생성기**)만 보고 *"탄성은 DFT SCF 니까 CPU"* 라고
    단정했다가 틀렸다. **생성기는 실행 경로를 말해 주지 않는다** — 러너 스크립트의 바이너리 경로를 본다.
  · UMA python = **`/data/apps/miniforge3/envs/uma/bin/python`** (envs: dft·mace·mlipx·sevennet·uma).
    tmux 커맨드에는 **절대경로**를 박는다 — base 의 `python3` 는 fairchem 이 없다.
    ⛔ `pgrep -af` 는 **친 그대로의 토큰**(`python3`)을 주지 해석된 경로를 안 준다 — 여기서 경로를 캐지 않는다
    (2026-09-12 실패). 모르면 `~/.bash_history` 의 `conda activate` 줄이 답이다.
  · ⭐ **CPU pw.x 를 1 랭크로 돌리지 마라 (2026-09-19 실측, 6.8 배)**. LOBSTER SCF 가
    `-np 1 · OMP=8` 로 돌고 있었는데 **CPU 118 %** 였다 — 20 코어 중 1.2 개. iteration 1 이
    **4시간 40분**을 넘겼고 그대로면 며칠이었다. `-np 8 -nk 2` 로 **798 %**, 하룻밤으로 줄었다.
    ```
    pw.x = /data/apps/qe-7.4.1-cpu/PW/src/pw.x   (libmpi = /lib/x86_64-linux-gnu, GNU OpenMP)
    mpirun = hpcx (PATH 앞단) + **--allow-run-as-root 필수** (root 계정이라 가드에 막힌다)
    mpirun --allow-run-as-root --bind-to none --mca btl self,vader -np 8 pw.x -nk 2 -inp x.in
    ```
    · ⛔ **`--mca btl self,vader` 를 빼지 마라** — 안 주면 단일 노드인데도 OpenMPI 가 TCP 를 쓴다. 2026-08-31 modelc nscf 는
      `btl_tcp … recv failed: Connection reset by peer` 한 줄 뒤 10랭크 중 9개가 CPU 0 으로 **31 h 좀비**였다
      (`run_gap_nscf_gabia.sh`·`run_sese_gpu.sh` 는 이미 기본값). 2026-09-23 Nd k-탐침이 이 예시대로 떠서 같은 줄을 1번 찍었다 —
      이번엔 오류 뒤에도 out 이 자랐다(무해). 판별은 CPU 합계가 아니라 **오류 뒤 out 이 자라는가 · 랭크별 CPU** 다.
    · **랭크를 올려도 총 메모리가 안 는다** — 실측 `Estimated max dynamical RAM` 총계가
      np 2/4/8 에서 전부 **~33 GB** (16.65 / 8.33 / 4.17 GB per process). 메모리 걱정 말고 올려라.
    · **OMP 는 여기서 거의 일을 안 한다** (8 스레드에 118 %). `OMP_NUM_THREADS=1` + 랭크로 간다.
      kgy 와 달리 `libnvomp` 는 없어서 즉사는 안 하고 **느려지는** 형태로 나타난다.
  · ⭐ **"출력이 멈췄다" 를 죽었다로 읽지 마라 — 90 초 표본으로 가른다** (2026-09-20 실측).
    LOBSTER nscf 가 **20.8 시간** 출력 0 바이트였다. 살아 있었다. 판별은 `/proc` 세 줄이면 된다:
    ```
    PIDS=$(for x in $(pgrep -f <입력파일명>); do [ "$(cat /proc/$x/comm)" = pw.x ] && echo $x; done)
    cpu(){ s=0; for x in $PIDS; do s=$((s+$(awk '{print $14+$15}' /proc/$x/stat))); done; echo $s; }
    T0=$(cpu); sleep 90; echo "$(( ($(cpu)-T0)/100 )) 초 / 90 초 · 랭크 $(echo "$PIDS"|wc -l)"
    ```
    **랭크수 × 90 초에 근접**하면 계산 중이다. 0 이면 멈춘 것. I/O·출력이 0 인 것은 **단서가 아니다** —
    nscf 는 k-점이 **끝나야** 쓰고, Davidson 중엔 디스크를 안 건드린다.
    · 실측 원가 (gabia CPU 8 랭크 · nat 120 · ecutwfc 70/560): **SCF 10h33m** ·
      **nscf 는 k-점 하나에 ~20 h** (`nbnd=920`, 시작 wfc 가 `546 atomic + **374 random**`, `nosym`).
      LOBSTER 용 큰 nbnd + 난수 밴드가 값을 다 먹는다 — 다음에 같은 계를 돌리면 nbnd·k-격자가
      정말 그 값이어야 하는지 **던지기 전에** 확인한다.
  · ⛔⛔ **살아 있는 MPI 잡에 `gdb -p` 를 붙이지 마라** (2026-09-20, 내가 했다).
    gdb 는 붙는 순간 대상을 **정지**시킨다. `timeout` 이 gdb 를 죽이면 랭크가 `T`(stopped) 로
    남을 수 있다 (이번엔 운 좋게 자동 detach 로 풀렸다 — 운이었다). 20 시간짜리 잡에 얹을 위험이
    아니다. ⇒ 진단은 위 `/proc` 표본으로 하고, 그래도 스택이 필요하면 `perf top -p` 를 쓴다
    (읽기만 한다). 상태 확인: `ps -o stat= -p <pid>` 가 `T` 면 `kill -CONT`.
  · ⛔ **살아있는 MPI 잡의 환경을 복사해서 새 mpirun 을 띄우지 마라** (2026-09-19, 세 번 헛발질).
    `/proc/<pid>/environ` 의 `OMPI_MCA_orte_hnp_uri`·`ess_base_jobid` 등은 **그 잡의 런타임 상태**라
    새 mpirun 이 옛 데몬에 붙으려다 `mpirun does not support recursive calls` 로 죽는다.
    ⇒ 가져올 것은 **`PATH`·`LD_LIBRARY_PATH`·`OPAL_PREFIX` 셋뿐**이고, 그 다음
    `unset $(env | grep -oE '^(OMPI|PMIX)_[A-Za-z0-9_]*')` 로 전부 지운 뒤
    **`OMPI_ALLOW_RUN_AS_ROOT=1` 만 다시 넣는다**(같이 지워진다).
  · ⛔⛔ **`pkill -f "pw.x"` 금지 — 이름으로 잡으면 남의 계산을 같이 죽인다.**
    2026-09-19 실측: LOBSTER 를 8 랭크로 재시작하면서 `pkill -f "pw.x"` 를 썼고,
    같은 기계에서 돌던 **NdP5O14 vc-relax 가 이온스텝 5 에서 같이 죽었다** (03:31,
    Davidson 한가운데서 에러 없이 끊김 — 밖에서 죽인 시그니처). 7시간 51분을 모르고 보냈다.
    ⇒ **입력 파일 이름으로 잡는다** (잡마다 유일하다):
    ```
    pgrep -af "lobster_scf.in"          # ① 먼저 보고
    pkill -f "lobster_scf.in"           # ② 그 다음에 죽인다
    ```
    PID 를 직접 쓰는 것도 좋다. `pw.x`·`python3`·`mpirun` 같은 **공용 이름으로는 절대** 안 된다.
    ⛔ **스크립트 이름도 공용이다** — `disorder_ensemble_diffusion` 으로 잡으면 그 드라이버를 쓰는
    **모든** MD 가 걸린다. 2026-09-21 kgy 에서 `for x in $(pgrep -f disorder_ensemble_diffusion); do
    kill $x; done` 으로 **lpsocl s6/T800 을 43 %(≈7.4 h)에서 죽였다** (cascade 를 잡으려던 것).
    잡을 가르는 것은 `--out_root`·`--label` 같은 **잡 고유 인자**다: `pgrep -af "lpsocl_box331_400ps/s6"`.
  · ⭐ **랭크를 바꾸기 전에 스크래치에서 프로브한다** — 돌던 잡을 죽이고 나서 안 되는 걸 알면 최악이다.
    별도 폴더 + `ESPRESSO_TMPDIR=<scratch>` 로 90 초만 띄워 `Parallel version` 헤더와
    `Estimated max dynamical RAM` 만 보고 죽인다. `ESPRESSO_TMPDIR` 이 입력의 `outdir` 을 덮으므로
    **라이브 잡의 `.save` 가 안 다친다**. 2026-09-19 에 이 프로브가 값어치를 했다 —
    바로 죽였으면 LOBSTER 는 죽고 재시작은 segfault 였다.
    ⚠ **견적 줄만 보고 끊는 프로브는 `GFORTRAN_UNBUFFERED_PRECONNECTED=y` 를 준다** (2026-11-17 gabia) — gfortran 이 파일로 가는 출력을 버퍼에 모아서,
    견적 줄이 버퍼에 남은 채 끊으면 **빈칸**이 된다 (1 회차 B144 · I148 · I200 빈칸 → 2 회차 후보마다 2–3 초). SSH 끊김에 대비해 tmux 안에서 돌린다.
- **Materials Project REST 조회**: ⛔ **403 을 키 문제로 읽지 마라 — Cloudflare 가 UA 를 막는다**
  (2026-09-21 gabia 실측). `urllib` 기본 UA 로 치면 `error 1010 · browser_signature_banned` 로
  **무키 요청도 똑같이 403** 이다. 키는 멀쩡했다(32자 신 API 키).
  ```
  # 판별: 무키 요청도 403 이면 인증이 아니라 문턱이다
  UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
  # urllib: headers={"X-API-KEY": KEY, "User-Agent": UA}   ← UA 를 반드시 준다
  curl -s -H "X-API-KEY: $MP_API_KEY" -H "accept: application/json" <url>   # curl UA 는 대개 통과
  ```
  · ⛔ **정정 2026-09-22: `mp_api` 는 gabia 의 `uma` env 에 있다.** 종전 이 줄은 *"어느 conda env 에도
    없다 (dft·mace·mlipx·sevennet·uma 전부)"* 라고 단언했는데 **틀렸다** — 실측:
    `/data/apps/miniforge3/envs/uma/bin/python -c "import mp_api,pymatgen"` → **ok**.
    나머지 넷(dft·mace·mlipx·sevennet)은 여전히 **없다**(전부 `ModuleNotFoundError` 확인).
    ⇒ **MP·pymatgen 작업은 `uma` env 로 간다.** stdlib REST 는 그 env 를 못 쓸 때의 대안이지 기본이 아니다.
    ⚠ 이 오기를 그대로 믿고 **한 번 우회 경로를 설계할 뻔했다** — env 하나만 물어보면 갈리는 것을
    "전부 없다" 로 적어 둔 게 원인이다. **없다고 쓸 때는 어디까지 봤는지 같이 적는다.**
  · ⚠ **MP 가 id 를 옮기는 중이다** — `mp-1211324` 로 물으면 `mp-aaacqxxk` 가 돌아온다. 기록엔 둘 다 남긴다.
- **ibb** (학교 GPU 클러스터 · Slurm · 2026-12-03 ~ 2027-01-02): 파티션 rtx3090 (gpu02 · gpu03 · 노드마다 3090 24 GB × 4) · qos `rtx3090-5` (5 장 · 같은 계정을 DEM 도 쓴다 — 12-03 사용자: 배분 없이 바깥 컴퓨터 운영 세션이 쓰고 다른 곳은 자제 요청) · QE 7.4.1 GPU (cc86) · uma env · 잡 하나는 **한 노드 안에서만** (노드 나눔 2 배 느림 · k 풀은 노드를 넘기면 OOM · 12-02 실측) · **`-t` 는 7 일까지 · `--mem` 을 꼭 적는다** (DEM 세션 12-23 · 1저자 확인: 파티션 화면은 14 일이지만 계정 한도에 걸려 `AssocMaxWallDurationPerJobLimit` 로 시작하지 않는다 · 안 적으면 노드 전체 515 GB 를 잡는다 · 우리 pw.x 3–4 장 잡의 실측 최대 15.4 GB → 64 GB · 7 일을 넘을 계산이면 이어 돌릴 준비를 먼저) · 24 GB 넘는 잡은 한 노드 여러 장 평면파 나눔 (12-03 한 노드 4 장 실측: 3 장 대비 평면파 ×1.34 · 장마다 메모리 1/N · 한 장에 들어가면 k 풀 4 가 ×1.59 로 더 빠르다) · 주소 · 포트 · 계정은 저장소에 쓰지 않는다 · 셋업 `setup/new_server_ibb_setup.sh` · 실측 `kb/open_items.md` ibb 줄.
- **desktop WSL**: ORCA r2SCAN-3c (SDCP 분자 계열).
  · ⭐ **로컬 Windows 는 둘이다 — 블록을 낼 때 이름을 맞게 쓴다** (사용자 2026-12-01 *'여기서 하는건 hit 아니고 lab이야'* · 내가 lab 을 'hit WSL' 로 불렀다):
    **lab** = `yonghoon71@DESKTOP-IK8J81H` (Windows 사용자 Administrator · 로컬 체크아웃 `$DFT_REPO` · `dftpull` · litdb PDF 는 `~/litdb-api/litdb/inbox` · 바탕화면 '우주 관련' · api-pilots) ·
    **hit** = `bml@DESKTOP-L60RV2M` (Dell Precision 7920 · Windows 사용자 BML · DEM LIGGGHTS · 12-01 WSL 메모리 진단 · GPU 카드 고르는 중 — 12-02 ASUS 5060 Ti 는 높이 120 mm + 위쪽 8 핀이라 7920 (한도 111 mm) 에 안 들어가 취소 · '높이 111 mm 이하 · 전원 단자 끝 (또는 보조 전원 없음)' 카드 문의 중 · 그동안 GPU 일 = ibb 3090 × 3).
    **hit2** = 위 **hit** 과 같은 기계 (12-23 사용자 화면에서 확인 — 컴퓨터 이름이 같다 · 12-08 에 RAM 을 8 GB × 3 → × 12 로 늘렸다 · Xeon Silver 4210R 물리 코어 10): RAM DDR4 96 GB · WSL memory 88 GB (`free -g` 86 · swap 22) · vmIdleTimeout · instanceIdleTimeout = −1 · autoMemoryReclaim = gradual · GPU 없음 → QE run 없음 (검사만) · **ORCA 는 CPU 프로그램이라 여기서 돌린다** (Zn 배터리 · 사용자 12-23 *'cpu 관련해서는 hit2가 비니까 거기서 진행하면 좋을거 같은데'* · `kb/projects/zn_step0_hit2_block_2026_12_23.md`).
     쓰는 규칙 다섯 (알림 그대로): ① 새 작업은 1저자 승인 뒤 ② 직전에 WSL 에서 `free -g` 와 도는 프로세스를 본다 ③ 한 번에 ≈ 80 GB 안 (Windows 몫 8 GB) ④ numpy 가 필요하면 K02 venv (Python 3.14.4 · numpy 2.5.5) 를 고정 경로로 — 기본 python3 에는 numpy 가 없다 · 경로는 1저자에게 받는다 ⑤ 블록은 '판 확인 줄 → 검사 && 발사' · 주소 · 계정 · 홈 경로는 저장소 · ZIP · 쪽지에 쓰지 않는다.
- 공통: 실행 스크립트에 pgrep 중복실행 가드, 출력 grep은 `grep -a`(NUL 오염 대비), watch 스크립트 관례 유지.
  · ⭐ **감시 블록은 `watch -n 30 '…'` 꼴로 준다** (사용자 2026-10-16 *"어느샌가 계속 loop로 주는데 watch 30 으로 줘"*) — 스크립트의 `--loop` · `while :; do …; sleep` 꼴로 주지 않는다.
    따옴표 안에서는 `~` 대신 `$HOME` 을 쓴다 (watch 가 `sh -c` 로 돈다). watch 는 화면 폭보다 긴 줄을 자르니 창을 넓히거나 `cut -c` 로 줄인다.
  · ⭐ **watch 는 잡에 맞춘 감시 스크립트로 준다 — 화면은 '서버매니저' ⑤ 형식** (§소통 · 사용자 2026-12-03 · gabia · kgy 잡도 같다) — squeue · grep 한 줄로 끝내지 않는다.
- ⛔ **붙여넣기 블록에서 저장소 위치를 `git rev-parse --git-common-dir` 로 유도하지 마라** (2026-10-12 gabia) — 메인 저장소에서는 **상대경로(`.git`)** 를 줘서
  사용자 셸의 현재 폴더가 다르면 `cd .git/..` 가 깨진다 (linked worktree 에서만 절대경로). 10-11 블록은 사용자가 마침 `/data/work/repo` 에 있어서 우연히 맞았다.
  ⇒ 메인 저장소 경로를 **직접** 쓴다: gabia `/data/work/repo` · kgy `~/lldvar` (`git -C <그 경로> fetch … && git -C <그 경로> worktree add …`).
  ⛔ **`FETCH_HEAD` 는 worktree 마다 따로다** (2026-11-02 gabia) — 메인에서 `fetch` 하고 다른 worktree 에서 `checkout --detach FETCH_HEAD` 하면
  그 worktree 엔 FETCH_HEAD 가 없어 `--detach does not take a path argument 'FETCH_HEAD'` 로 멈춘다. ⇒ **있는 worktree 를 올릴 때는 `git -C $W fetch … && git -C $W checkout --detach FETCH_HEAD`** (받기와 쓰기를 같은 worktree 에서) ·
  새로 만들 때만 `git -C <메인> fetch … && git -C <메인> worktree add --detach $W FETCH_HEAD` (그 FETCH_HEAD 는 메인 것이라 맞다).
  ⛔ **kgy 줄은 `--filter=blob:none` 사본을 새로 만들지 말고 `~/lldvar` 를 쓴다** (2026-12-23) — 옛 git 은 그 사본에서 `read-tree` · `archive` 를 하면 파일을 **하나씩** 받다가 `Too many open files` 로 멈춘다 (git 2.25.1 로 재현 · 2.43 은 안 그렇다). 따로 사본이 필요하면 `git clone --no-checkout ~/lldvar <자리>` 뒤 원격을 바꾼다 (`tools/zn/start_zn_kgy.sh`) · kgy 줄은 옛 git 으로도 시험한다.
  ⚠ kgy 의 `~/lldvar` 는 메인이 아니라 **`/home/kgy/Yonghoon-DEM-DFT` 의 linked worktree** 다 (`.git` 이 **파일**) — 가드는 `[ -d ~/lldvar/.git ]` 말고 `git -C ~/lldvar rev-parse --git-dir` 로 묻는다 (2026-10-12 `-d` 가드가 kgy 업로드를 막았다). gabia `/data/work/repo` 는 메인 (`.git` 폴더). push 는 두 기계 다 자격 증명을 묻는다.
- ⛔ **tmux 창의 셸(pane pid)을 `kill -STOP` 하면 tmux 가 곧바로 그 프로세스 그룹을 CONT 한다** (2026-09-26 gabia 에서 두 번 헛발질 ·
  tmux 3.4 로 재현). 러너를 얼려 다음 점을 못 띄우게 하려면 **러너 스크립트 bash(창 셸의 자식)만** STOP 하고 `ps -o stat=` 가 `T` 인지 본다 —
  창 셸까지 같이 STOP 하면 둘 다 `S` 로 돌아온다. 러너를 **죽이면** 창이 닫히며 SIGHUP 이 같은 그룹의 mpirun·pw.x 로 갈 수 있다 (돌던 점을 잃는다).
- ⛔⛔ **`pgrep -f <패턴>` 은 자기 자신을 센다 — 개수로 쓰면 틀린다** (2026-09-20 에 **하루 두 번** 밟았다).
  패턴이 명령줄에 들어간 것은 **전부** 걸린다: `watch` 프로세스 · 그 `sh -c` · pgrep 을 감싼 서브셸 ·
  그 패턴을 쓰는 다른 watch. 실측: MD 파이썬이 **2 개**인데 `pgrep -c -f disorder_ensemble_diffusion`
  이 **5** 를 줬다. 같은 함정의 앞선 판 — tmux 대기 스크립트가 자기 래퍼를 세서 **영원히 안 끝났다**.
  ```
  # ⛔ 이렇게 세지 마라
  pgrep -c -f disorder_ensemble_diffusion
  # ✅ comm 으로 거른다 (진짜 그 프로그램만)
  for x in $(pgrep -f disorder_ensemble_diffusion); do
    case "$(cat /proc/$x/comm 2>/dev/null)" in python*) echo $x;; esac; done | wc -l
  ```
  · **살았나 죽었나**만 볼 때는 개수 말고 **PID 를 잡아 `kill -0 <PID>`** 를 쓴다.
  · watch 문자열 안에서 그 패턴을 쓰면 **watch 자신이 걸린다** — 특히 조심.
- ⭐ **진행 신호는 "끝난 것" 이 아니라 "시작한 것" 으로 본다.** MD 러너는 `ensemble_results.json` 을
  런이 **끝나야** 쓴다(`disorder_ensemble_diffusion.py:507`) — 7 시간짜리면 그동안 0 으로 보여서
  멈춘 것처럼 읽힌다. `run_meta.json`(시작 시 기록) 개수를 같이 찍는다.
- **산출물 회수 기본 경로 = `C:\Users\Administrator\Downloads\`** (1저자 지정 2026-09-01).
  scp 블록은 이 경로를 기본으로 쓰고, 받은 뒤 해시 대조까지 한 블록에 넣는다
  (PowerShell `Get-FileHash -Algorithm SHA256` · cmd `certutil -hashfile <경로> SHA256`).

## Git
- 브랜치 **claude/friendly-meitner-lldvar** 에만 커밋/푸시. PR 생성 금지(요청 시에만).
- force-push는 --force-with-lease만. 커밋 메시지에 모델 ID 넣지 않기.

## VESTA 산출물
- .vesta 파일은 **ASCII 전용 + CRLF** (em-dash 등 비ASCII가 IMPORT_DENSITY 파싱을 깨뜨린 사례).
- 부피 데이터 cube는 aboveMin 관례(맵 최소 빼기), .vesta + .cube를 쌍으로 배포(같은 폴더).
- 구조 배포는 xyz + POSCAR(.vasp) 페어 (xyz는 격자 없음 → Boundary 타일링은 vasp).

## litdb (문헌)
- "논문 에이전트" 요청 = litdb-curator 서브에이전트: litdb/papers/ digest + INDEX.md + comparison_vs_ours.md 갱신.
  · **"논문 에이전트를 Codex API 로"** = 같은 표준 digest 를 OpenAI API 로 (사용자 2026-11-30): 목록 `litdb/_curation/api_litdb_list.json` 에 key · slug · title · venue · purpose 를 적고
    `PROFILE=litdb ENGINE=openai bash tools/litdb/run_space_codex.sh <key…>` → 메인이 원문 표본 대조 뒤 INDEX · comparison · `_sources` 결속. 클라우드에서는 추적되는 백그라운드로 띄운다 (`nohup setsid` 는 회수돼 끊겼다) · 선례 `litdb/_curation/batch_2026_11_30_api/`.
- 문헌 수치는 소환값 — 우리 db 절대값과 섞지 않기 (방법 명시 없이 이식 금지).
- **논문을 찾을 때는 최근 2년 발견 검색이 먼저, 기본 논문은 그 뒤** (사용자 2026-11-24 *'최신논문은 이런 서칭에 안 잡히는거야?'*) — 제목 없이 주제어 + 연도 · 저자의 최근 논문으로 찾는다. 아는 제목을 확인만 하는 검색은 옛 논문만 돌려준다 (그날 사카모토 추천 6 편이 전부 2019–2023 이었다).
- **litdb 를 볼 때는 `litdb/figures/<slug>/` 의 크로핑 PNG 를 Read 로 같이 본다** (digest 텍스트만
  보고 답하지 않기). 어느 그림인지는 그 폴더의 figures.json caption 으로 찾고, 없으면
  `tools/litdb/extract_figures.py --inbox` 로 먼저 만든다. **본 그림/안 본 그림을 구분해 말한다.**
  그림에서만 읽은 값은 `figure-read ≈` 표기. 표(tab_*.png)는 PDF 텍스트가 더 정확하다.
  · 그림 PNG 는 **글자 검색 대상이 아니다** (`.rgignore` · §컨텍스트 절약) — 어느 그림인지는 `figures.json` caption 을
    검색해서 찾고, PNG 는 경로로 Read 하거나 Glob 으로 목록을 본다 (둘 다 영향 없음).

## 화면(webapp)·claim 결속 규율 (2026-09-08 도입 · 2026-09-09 문서화)

> 규율이 원장에만 있고 **화면에 안 실리면** 사람은 화면을 인용한다. 그래서 결속(binding)이다.
> 대상은 `webapp/` 전체와, 화면이 읽어 가는 문서다.

- **철회·비인용 값은 자기 claim id 를 단 요소 *안*에 있어야 한다** (`data-claim`).
  근처에 ⛔ 표지를 두는 것은 **결속이 아니다** — 값이 복사·발췌될 때 표지가 따라가지 않는다.
  우연 일치는 면제가 아니라 **부인을 선언**한다 (`data-claim-not`, id 를 이름으로 대서 · 셀 단위로).
- **표식은 텍스트 노드다** (`.claim-mark`). CSS `content:` 로 그리면 **복사·인쇄·텍스트 추출·
  보조기기에 안 나간다** — 화면에만 있는 경고는 경고가 아니다.
- **매처는 숫자를 값으로 본다** (`0.199 ≡ 0.1990`). 문자열 일치가 아니다.
  조건 셋을 같이 본다: **부호 · 단위 · 출처**(`origin="external"`).
- **litdb 는 남의 문서다** → `origin="external"`. 우리 계 이름이 없으면 `suspect` 로 두고
  **목록에는 남긴다** (조용히 버리지 않는다).
- **철회에는 "대체값 없음" 을 적을 자리가 있다** — `retracted.instead_kind`
  (`sentinel_none` | `claim_ref` | `prose`). 이 자리가 없으면 사람이 아무 문장이나 채운다
  (2026-09-08 실측 사고: 죽은 키 `FINAL_for_paper.Ea_eV_PAPER` 를 3주간 "이것만 인용하라" 고 가리켰다).
- **`validate_hazards()` — 인용위험 원장도 검사 대상이다**: level 어휘 · claim 실재 ·
  **점표기 키 실재** · id 중복.
- ⛔ **`unbound == 0` 은 지표가 아니다.** 자동 결속 경로가 지나가면 구조적으로 0 이 된다.
  지표는 **표면별 음성시험**이다 — 렌더된 HTML 에서 선언만 지우고 다시 스캔해서 잡히는지 본다.
  래칫(`_LEGACY_UNBOUND`)을 **다시 채우는 것이 완화다** (시험이 `== {}` 를 강제한다).
- **브라우저에서 마크다운을 다시 파싱하지 않는다** (`marked.parse` 금지 린트).
  판정은 **서버 한 곳**에서 한다 — 두 곳에서 파싱하면 두 판정이 갈린다.
- 새 화면·새 숫자를 올릴 때: 숫자는 레지스트리에서만 오고(화면이 자체 보관 금지),
  표면을 추가하면 **음성시험 표면 목록에도 추가**한다.

## 원고 작성
- kb/templates/manuscript_prompts.md 의 템플릿 사용 (figure 단위 요청, Wiley 스타일 R&D, 학술 5문장 재번역,
  로컬 PDF 기반 reference list).
- 레퍼런스는 링크가 아니라 **로컬 PDF/litdb digest 기준**으로 작성, 인용 역할 확인 후 삽입(2026-07 Kim/Cui 교훈).
- **교수님 어록 · BML 작성 가이드 (사용자 2026-10-20 전달)** — 원고 글에 늘 건다:
  · 시제: 실험·모델링·분석 **행위 = 과거** · 관찰·측정 결과 = 과거 (그림을 직접 가리키면 현재 *XRD patterns in Fig. 1 show*) · **모델링 결과 = 현재** · 그림 기술 = 현재 · 일반 사실·이론 = 현재 · 시사점·결론 = 현재.
  · 변수는 **italic** (단위·원소·라벨은 정체) · 첨자·minus·en-dash 는 LLM 출력을 붙인 뒤 다시 본다 · 약어는 처음 나올 때만 정의 (다시 안 쓰면 정의 안 함).
  · **빈칸으로 남겨 두지 않는다** · reference 는 미리 뽑아 둔다 (BML 양식: 저자, 제목, 저널 권 (연도) 쪽. DOI) · Methods 는 결과 절 순서대로 · 빠짐없이 그러나 compact (긴 모델링 세부는 SI).
  · 첫 적용: `kb/papers/b2o3_bo_lpsc16_methods_2026_10_20.md` (규칙 적용 표 = Docs 문서 4 절).

## 코드 규율 (2026-08-11 채택)
- **새 스크립트 쓰기 전 기존 것부터 찾는다** (tools/ 에 py 305 · sh 106 · 62k줄 — 중복이 진짜 위험).
  사다리: ① 이게 있어야 하나 → ② tools/ 에 이미 있나(`grep -rl`) → ③ 기존 도구에 플래그 추가로 되나
  → ④ stdlib 로 되나 → 그 다음에 새 파일. **기존 도구 확장이 새 파일보다 항상 낫다.**
- 물리 규약(MSD 창 2–50 ps, 자유절편 D)은 여러 파일에 복사돼 있다 — 수정하면
  `python3 tools/convention_check.py` 로 갈라졌는지 확인 (0 위반 유지, 예외는 EXEMPT 에 **사유 명시**).
- **전수 변이 시험은 P0 · P1 고침에만 돌린다 — P2 · 문구 · 표기만 고친 묶음은 고친 함수에 닿는 변이 + 새 음성 시험만 돌린다** (사용자 2026-11-24 *'권고대로'* · W_ad a5 Codex ES 반입에서 P2 탭/공백 한 줄에도 전수 변이 ≈ 2.5 h 가 돌았다).
  P0 · P1 = 다음 단을 잘못 열 수 있는 길 (판정 · 잠금 · 기록 보존 · 채택). 고친 곳이 여러 단이 같이 쓰는 길 (잠금 · 반송본 비교 · 판독 공통 함수) 이면 P2 라도 전수로 간다.
  범위를 줄였으면 그 이유를 build log (또는 그 묶음의 기록) 에 한 줄 남긴다 — 줄인 판단도 기록이다.
- **새 도구는 `--selftest` 를 단다 — 음성 경로(틀린 입력을 잡아내는지) 포함.**
  양성만 있는 selftest 는 통과해도 아무것도 보증 못 한다 (vasp 번들 v2 선례).
- 도구 docstring 에 **"이 도구가 못 하는 것"** 을 적는다 (한계 은폐가 제일 비싼 버그).
- ⛔ **조용히 틀린 경로** — 선언은 맞는데 실행 경로가 다른 일을 하고 오류가 안 난다.
  2026-09-13 하루에 **여섯 건**이 나왔고 전부 selftest 초록이었다 (`kb/methodology/silent_wrong_path_2026_09_13.md`).
  · 새 필드를 기록에 넣을 때 **"이 값을 읽는 게이트가 어디냐"** 를 한 줄로 답하지 못하면 배선이 없는 것이다.
  · `x or DEFAULT` 전에 **0·""·[] 가 유효한지** 묻는다 — 특히 정렬·min·max 키에서 치명적이다
    (`e_above_hull or 9e9`: 최선값 0.0 이 최악값으로 둔갑, **81일** 생존).
  · 잘린 창에서 메타를 찾을 때 **"못 찾음"과 "없음"을 구분**한다. 창이 우연이면 넓히고,
    **정책이면 유지하되 창 밖 발견을 보고**한다 (그래야 다음 사람이 정책을 우연으로 안 읽는다).
  · 화면·출력에서 **없는 값을 0 으로 그리지 않는다** (`or 0.0` → `—`).
  · msd.json 의 `D_Li_cm2_s`·`msd_Li_A2` 는 드라이버의 **옛 정의(단일 시간원점 · 실험실 좌표 · 골격 COM 미제거)** 다 —
    카드가 '골격 COM 제거 · 시간원점 평균' 을 선언했으면 **궤적에서 다시 낸다** (`judge_eprime.card_curve_from_run`).
    2026-10-01 cascade v6 첫 판독이 이걸 읽었다 (고친 뒤에도 결론은 같았다 · 0/40).
- ⚠ **시험을 쓴 뒤 대상을 일부러 깨서 빨간불을 확인한다.** 안 하면 헛것을 잰다 —
  2026-09-13 에 내가 쓴 시험 **셋이 엉뚱한 것을 쟀고** 셋 다 통과했다 (창이 아니라 다른 필터가
  막고 있었음 · 호출부만 되돌려 함수는 그대로 · 리스트의 *존재*만 보고 *채워짐*은 안 봄).
- ⭐ **판독·분석 도구를 고치면 그 도구로 과거 마감부터 재현한다 (대조 잡 · 상시 절차)** (li2s 외부 1저자 회신 CX 2026-10-19 · 이 트랙에서 도구 결함이 네 번 나왔다):
  재현 못 하면 판정 보류 · 한 열만 어긋나면 그 열을 같은 잣대로 안 읽는다. 기록 지표의 창·블록 수도 **과거 기록을 낸 명령과 같은 값인지** 시험으로 본다 (p90² 창 수 7 대 8 선례).
- 진행 보고·붙여넣기 출력 해석은 **짧게**. 단, 새 개념 설명은 위 소통 규칙대로 한 단계씩 — 압축하지 않는다.
- **도구 출력은 기본이 요약이다.** 매번 찍히는 목록은 플래그 뒤로 숨긴다
  (`kb_wiki.py lint` 은 레거시 49건을 한 줄로 — 목록은 `--legacy`. 이 한 건이 출력 81% 감소).

## 계산 규율 — **던지기 전에 보고량 정의** (2026-08-28 채택 · 용어 2026-09-01 개정)

> **용어 규율 (2026-09-01, 1저자 결정).** 사람이 읽는 표면 — 원고·SI·슬라이드·발표·
> 웹앱 화면·리뷰 프롬프트·1저자 설명 — 에는 **필드에서 쓰는 말**만 쓴다.
> · `estimand` → **보고량** / 정의된 측정량 (영문: *the reported quantity* ·
>   *target quantity* · *well-defined observable*)
> · `canary`·`카나리` → **대조 잡** / 검증용 대조 계산 (영문: *control calculation* ·
>   *sanity-check job*)
> · `claim ceiling` → **허용 서술 범위**
> ⚠ **코드 필드명·과거 기록은 안 바꾼다** — `kind: "estimand"`, `canary_geometry`,
> `estimand_card.md` 같은 기계 경로를 개서하면 원장·게이트가 끊기고, 회신 원문을
> 고쳐 쓰면 이력이 깨진다. 바꾸는 것은 **앞으로 쓰는 산문**이다.

- **새 물리량을 계산하기 전에 `kb/templates/estimand_card.md` 를 채운다** (파일명은 기계
  경로라 그대로, 부르는 이름은 **보고량 카드**).
  리뷰에 보내는 것은 번들이 아니라 그 카드의 §1–3 이다 — *"무엇을 원하고, 어떤 식으로 재고,
  **이 계에서 그게 잘 정의되는가**"*.
- 채택 배경: SDCP-doped 흡착에너지를 **여덟 번** 계산했고 여덟 번 반려됐다. 받은 리뷰는
  전부 *"제대로 돌렸나"*(무결성·해시·INCAR·pin·게이트)였고 전부 통과했다.
  *"맞는 양을 재고 있나"* 는 여덟 번째에야 물었고 즉시 P0 가 나왔다.
  (⚠ 회신 N: "일곱 번은 안 돌려도 됐다" 는 철회 — 카드 블라인드 재생 시 확실히 잡는 것은
  #7–8 정도다. 여덟 실패의 원인은 하나가 아니라 층위다.)
- **판정 기준 (회신 N 문구): admissible state 가 여럿인데 선택·집계 규칙이 없으면
  스칼라 보고량은 정의되지 않는다.** 열린 껍질 · 자성 기판 · 산화환원 활성은 그 위험
  신호다. 걸리면 상태를 선언해 `X(상태)` 로 정의하거나, 집계 규칙(최저/앙상블/분포)을
  미리 적거나, 질문을 바꾼다.
- 보고량·마감 판정은 **`db/governance/decisions.json` 에 등록**한다 (proposed → 사람이
  ratify 해야 active). 해석 레지스트리는 이미 있다 — 새로 만들지 말고 그 그래프에 붙인다.
- **검증 게이트를 결과 보기 전에 정한다.** 그리고 게이트는 **"기준과 대상이 같은 제약인가"**
  까지 물어야 한다. 실측 두 층: phaseB 는 `mol_doped` 자화가 **0.175**(ISMEAR=1 결함)였고,
  wave1 은 **1.0000** 이지만 `NUPDOWN=1` 로 **강제**한 값이라 검증이 아니다 — 정작 복합체는
  `NUPDOWN=−1` 자유로 돌아 −0.31/3.72 μB 에 떨어졌다. **제약된 기준에서 자유로운 복합체를
  뺐다** (2026-08-28 정정, `kb/methodology/estimand_before_running_2026_08_28.md` §2.1).
  ⚠ 회신 O: 고치는 법은 "전 계에 같은 NUPDOWN 값" 이 **아니라** 같은 **state-selection
  policy** 다 — 전부 자유 바닥상태이거나, 선언된 해리채널과 양립하는 대응 제약.
- **규약 대조 30초**: `rg -l "<계>.*<양이름>|<양이름>" kb/ db/properties/ db/governance/decisions.json` — 이미 판정·카드가 있으면 그게 이긴다.
  ⚠ 2026-10-11: 이 줄이 `kb/` 만 가리켜서 **`db/properties/li2s_cellconv_card_2026_09_01.json` (같은 보고량 · 문턱 30 meV · 메모리 실측 45 GB) 을 못 보고**
  10-09 에 새 카드를 써 문턱을 0.05 eV 로 새로 정했다 (비준 전에 철회). **카드는 `db/properties/*card*`·`*estimand*` 에 있다** — 파일 이름으로도 찾는다
  (`ls db/properties | grep -i "<계>.*\(card\|estimand\|prereg\)"`).
- ⚠ **카드 원문 절의 값을 말하기 전에 같은 파일의 `⏩_개정_*` 키와 결정 원장의 amend 항목부터 본다** — 원문은 봉인이라 고친 뒤에도 옛 값이 그대로 남는다.
  2026-11-16 b2o3 2 단계 온도를 원문 §8 의 600/650/700 K 로 말했는데, 개정 1 (11-09 active · 사용자 지적) 이 이미 300/600/800/1000 K 로 바꿔 놨었다 — 09-28 탄성 사전등록 (amendment 안 봄) 과 같은 실수다.
- ⭐ **속도시험·파일럿 런에도 그 카드의 판정 게이트를 먼저 건다 — 비용만 재지 않는다** (2026-10-01 cascade v6).
  H0 속도시험 런이 40 런보다 먼저 끝났고 궤적도 있었는데 비용만 쟀다. 카드 정의 곡선으로 보면 이미 자격 미달 모양이었다
  (부창비 3.27·0.65·0.11) → 40 런을 다 돌린 뒤(누적 242.10 GPU-h) **자격 0/40 · 방법상 무효** (`cascade_d_rel_closed_2026_10_01.json`).
  v5 카드의 'H0 자격 없음 → 운영상 중단' 게이트가 v6 로스터를 줄이며 빠졌다 — **카드를 줄일 때 게이트가 같이 빠지지 않았는지 본다.**

## 마감 규율 — **닫힘 조건을 먼저 박는다** (2026-08-28 채택)

- 캠페인을 닫을 때 **`db/properties/<계>_closed_<날짜>.json`** 를 남긴다:
  확정값 · **허용 서술(이대로만)** · **금지 서술** · **재개 조건(이것들만)**.
- 순서가 핵심이다 — 데이터를 보고 "닫혔다" 고 판단하지 않는다. **조건을 먼저 정하고,
  그게 채워졌으므로 닫는다.** SDCP 는 조건 없이 두 번 닫았다가 두 번 물렸다
  (2026-07-17 doped v1 철회 · 2026-08-28 회신 M 마감보류).
- **재개 조건 밖의 이유로 다시 열지 않는다.** "새 자세를 하나 더 봤다" 는 재개 사유가 아니다.
- 선례: `db/properties/sdcp_neutral_closed_2026_08_28.json`
- ⭐ **재개 규칙도 결과 전에 박는다 — 1저자 2026-09-24** *"이런 재개 규칙을 갖고 있으면 좋고 앞으로도
  그렇게 반영을 해줘"*. 수렴·민감도 걱정이 있는 설정(k · 셀 · 컷오프 …)은 **싼 탐침 하나 + 문턱 + 발동하면
  할 일**을 결정에 같이 적는다 (예: k 한 단계 올린 SCF 1 개 · |ΔE| > 1 meV/atom 이면 dense-k 재계산).
  발동하면 ① 규칙대로 하거나 ② **안 할 거면 1저자 명시 결정으로 닫는다** (결정 원장 · 이유 · 한계를 남긴다) —
  조용히 넘어가지 않는다. ⚠ 발동 ≠ 자동 실행이다: 1저자는 비용 대비 가치를 보고 ② 를 고를 수 있다.
  선례: Nd k-탐침 3.2 meV/atom > 1 → 1저자가 ② 로 닫음 (*"그 이상은 과투자"* · `D-2026-09-24-nd-icohp-close`).

## 컨텍스트 절약 (2026-08-11)
- 자동 compact 은 **기본값(실제 한계 근처)** 으로 둔다. `autoCompactWindow` 로 창을 좁혀
  50% 발동을 걸었다가 **압축 루프**를 맞았다(2026-08-11 철회 — 요약+파일 재독이 곧바로
  임계를 다시 넘겨 연속 3회 압축, 다른 브랜치 세션 사실상 정지). 다시 넣지 않는다.
  대신 상태줄(`tools/claude/statusline.py`)이 사용률을 상시 표시 — 70%↑ 에서 손으로 `/compact`.
- 읽기는 **부분 읽기 우선**: 큰 파일은 offset/limit, 검색은 head_limit.
  `kb/index.md`(25 KB)·`kb/open_items.md`(72 KB)는 **통째로 읽지 말고 grep**.
- **레포 전체 글자 검색은 `.rgignore` 가 PNG 를 뺀다** (2026-09-30 · 사용자 요청). 실측: 레포 전체 rg
  **56.3 s → 0.1 s**, 결과 같음(7 파일). 원인은 `litdb/figures` 의 그림 PNG 5,074 장(2.4 GB)이었다 —
  Grep 도구의 20 s 제한에 걸려 **시간 초과가 나고** 폴더를 좁혀 다시 찾게 만들었다(같은 날 두 번).
  · 영향은 **ripgrep 글자 검색에만** 있다 — 파일 이름 찾기(Glob)·경로 Read·git·ls 는 그대로다(임시 파일로 확인).
  · ⚠ `grep -r` 은 `.rgignore` 를 **안 읽는다** — 레포 전체는 rg·Grep 로 찾거나 `--exclude='*.png'` 를 준다.
  · 새 대용량 바이너리가 생겨 다시 느려지면 **재서** `.rgignore` 에 더한다 (재지 않고 넣지 않는다).
  · ⚠ 레포 크기 (09-30): 작업 폴더 3.2 GB 중 `litdb/figures` 2.4 GB · `.git` 6.2 GB · 코드·기록(kb 31 · db 87 · tools 23 MB)은 작다.
- **방금 쓴 파일을 다시 읽지 않는다.** 만든 파일 내용을 답변에 다시 붙여넣지 않는다.
- 긴 출력은 파일로 떨군 뒤 grep (`… > /tmp/x.log` → 필요한 줄만).
- 세션을 새로 여는 것보다 **이어가는 게 싸다**(프롬프트 캐시). 정리는 `/clear` 말고 `/compact` —
  `/clear` 는 CLAUDE.md·kb 재독을 다시 유발한다.
- 진짜 절감은 **재논증 방지**다: 이미 판정된 건 kb 카드에서 확인하고 다시 논증하지 않는다.

## kb 위키 규율 (2026-08-11 채택)
- kb 문서를 만들거나 크게 고치기 전에 **kb/SCHEMA.md 를 읽는다** (규칙 원본).
- 새 문서는 `python3 tools/kb_wiki.py new <dir> <slug>` 로 생성 (frontmatter 필수 — 기존 문서 소급 없음).
- 답이 안 난 반복 질문 → `kb/questions/` 카드, 논지 방어 → `kb/syntheses/` 카드 (반론 절 삭제 금지).
- `explored:` 는 **사람만** true 로 바꾼다. 근거가 하나뿐이면 `confidence: high` 금지.
- 마무리: `python3 tools/kb_wiki.py index` 재생성 + `lint` **0 errors** (kb/index.md 손편집 금지).
- 채택 배경: kb/methodology/llm_wiki_adoption_2026_08_11.md.

## 하위 폴더 지침
- **`research-agent/`** (논문 자동비서 — Scholar alert → triage → 분석 큐 → vault/litdb → 디제스트 메일):
  규칙은 **`research-agent/CLAUDE.md`** 다. 2026-09-09 에 이 파일에서 분리했다 —
  여기 있는 동안 상대경로 10개가 repo 루트에서 안 풀렸고 "이 폴더는 논문 에이전트다" 가
  이 계산 캠페인 repo 를 가리켰다.
  ⚠ 위 §litdb 의 *"논문 에이전트 요청 = litdb-curator"* 와 **이름만 같고 다른 것**이다.
