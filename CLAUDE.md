# Project conventions for Claude Code sessions

## ★★★ 맨 먼저 — litdb 로 생각한다 (1저자 12-24 *"가장 좋은건 우리의 가장 큰 힘인 이 litdb로 사고하는거니까"*)

**값 · 방법 · 판정선을 고르거나, 계산을 등록하거나, 결과를 풀이하거나, 반박 창에 보내기 전에 — 먼저 우리 논문 서랍에서 답을 찾는다.**  하는 법 = 프로젝트 스킬 `litdb-first` (`.claude/skills/litdb-first/SKILL.md`).
1. **근거 지도** `docs/design_basis.md` — 우리가 쓰는 값 · 방법마다 한 줄: 근거 논문 · 문헌의 범위 · 판정.  근거가 없으면 '근거 없음' 이라고 적는다.
2. **등록마다 '근거 논문' 절** — 고른 것 ↔ 문헌 표 + '우리가 이미 본 것' (우리 기록이 문헌보다 먼저) + '어긋나는 논문' (치우침 막기) + '미리 본 답' (결과 전에 문헌으로 어림한 답).  비어 있으면 검사에서 걸린다 (`scripts/check_method_discipline.py` 규칙 P).
3. **순서 = litdb → 설계 → 계산 → 문헌과 견줌 → 반박 창.**  리뷰는 litdb 로 먼저 생각한 다음이다.  '근거 없음' 은 멈추는 까닭이 아니다 — 확인하는 법을 적고 간다.

찾기 = `python3 scripts/litdb_sync.py` 의 `--chapter` (장 서문) · `--card` · `--values` · `--line`.  결정에 쓰는 숫자는 digest 원문의 그 줄로 확인한다.

## ★★★ 지금 — 이 한 장부터 본다 (1저자 12-24 *"하네스 정리 셋으로 하고"*)

도는 계산 · 방금 확인한 것 · 1저자를 기다리는 것 · 다음 할 일 · 보류.  하나라도 바뀌면 **같은 커밋에서** `docs/NOW.md` 를 고친다 — 이틀 넘게 묵으면 커밋 전 점검이 알린다 (`scripts/check_method_discipline.py` 규칙 Q).  지난 것은 지우고 진행 기록에 남긴다.

@docs/NOW.md

## ★★ 어디에 무엇이 있나 (2026-08-12 정리 — 층이 늘어 산만해진 것에 대한 답)

| 층 | 자리 | 무엇 |
|---|---|---|
| **지금** | `docs/NOW.md` (위에 저절로 실린다) | 도는 계산 · 방금 확인한 것 · 기다리는 결정 · 보류 |
| **규범·정본** | 이 파일 · `docs/*.md` | 판정·규약·이력.  **충돌 시 이 파일이 이긴다** |
| **규칙 장** | `.claude/rules/*.md` | 쉬는 트랙의 지킬 문단 — 그 트랙의 파일을 열면 저절로 뜬다 (맨 아래 표) |
| **지도** (12-24 얼림) | `wiki/index.md` | 요약+포인터 — 쪽마다 '그때의 글' 표지 · 값과 방법은 근거 지도가 앞선다.  "X 가 뭐더라" 의 시작점 (정본을 **대체하지 않는다**) |
| **열린 항목 원장** | `docs/reviews/findings.json` | SR/RC 번호가 붙은 결함.  `check_review_findings.py` 가 자기일관 강제 |
| **진행 중 세션** | `docs/session_<날짜>_progress.md` | 오늘의 수치·판정 (압축 전 대피소) |
| **실행 계약** | `docs/reviews/*_prereg_*.md` | 런 **전에** 등록한 예측.  결과 보고 창을 옮기면 무효 |
| **근거** | `docs/design_basis.md` · 등록마다 '근거 논문' 절 | 우리 값 · 방법 ↔ 논문.  계산을 설계할 때의 시작점 (맨 위 절) |
| **불변 증거** | `docs/data/` · git 이력 · litdb 정본 브랜치 | 측정 원자료 |

★ **9–12 월 인계 · 편성 연대기 (2026-09-29 → 12-15) = `docs/claude_md_archive/chronicle_20260929_20261215.md`** — 원문 그대로 옮김 (날짜를 보고 읽는다 · 지금 상태 = 진행 기록 `docs/session_20260923_progress.md`).  연대기 가운데 지금도 지키는 것 (원문 조각 그대로):
- 봉인 가지 `claude/rint2-seal-20261118` push 금지 (11-18 봉인 · 11-20 · 11-25 인계).
- ibb GPU (12-02 · 기록 `docs/ibb_gpu_20261203/README.md`) — 지킬 것 = 같은 문서 §13 (주소 · 포트 · 계정 = 리포 · 메시지 모두 금지 · 블록 맨 앞 `set +H` · 제출 전 `sinfo` · `squeue` 로 빈 장 · 계정 GPU 사용량 · 같은 이름 잡 없을 때만 · 바깥 컴퓨터와 5 장 나누기 = 1저자 먼저 · 잡마다 끝 판정 기준 먼저 · 잡 맞춤 `watch -n 30`).  지금 카드 나눔 = `docs/NOW.md`.
- SDCP 원고 (12-03): 원고 파일 (1저자 수정 초안 · 공저자 판 v10 · 그림 PDF) · 원고 문장 · 공저자 질문 = git 밖 (리포 공개 · 미출판 · 쪽지 · ZIP 에도 넣지 않는다).
- 반박 편성: ★ **12-21 다시 두 창** (1저자 *"그리고 agy 돌아와서 반박에 agy 써도돼"* = Codex · agy 두 창에 같은 요청서 · 두 ZIP 함께 반입 → 대조표 · agy = Antigravity 표지).  (그 전 = 보관)
- 의도적 보류 (12-09) = `docs/NOW.md` 의 보류 표 (전문 = `docs/claude_md_archive/top_rules_20261224.md`) · **보고 규칙** = 보고 (용훈 포메이션 포함) 마다 '빈 자원 (ibb · hit2 · kgy) · 반박 리뷰 후보 · 이 보류 목록' 을 내가 먼저 넣는다 (1저자 12-09 *"너가 권고해야지"*). ★ 12-21 더함 (1저자 *"다른것도 명령어를 주던가"* · `SELF-250` · `SELF-251`) = 그 줄 앞에 '비준됐으나 시작 안 한 일' · '대기 중인 반박 (대기 일수)' 도 넣는다 · '1저자 대기' 로 적는 항목마다 1저자가 칠 명령 · 붙일 글을 같은 보고에 준다 · 인계표의 '대기' 는 옮기기 전에 지금 증거 (이 컨테이너 업로드 폴더 · 반입 폴더 · 리포 기록) 로 다시 확인하고, 1저자 쪽에서만 끝날 수 있는 일 (등록 · 발송 · 실행) 은 '대기' 대신 '끝났나요?' 한 줄로 묻는다 (요청문 3 회신 판정 둘이 12-14 부터 있었는데 7 일 '대기' · ep04 는 12-16 에 등록됐는데 12-21 에 '대기' 로 적음).  단 세션이 명령 · 붙일 글을 넘긴 적 없는 일은 '끝났나요?' 로 묻지 않고 세션 몫 (붙일 글 만들기) 으로 적는다 (`SELF-254` · 12-21 D3 실험 승인 요청).

★ **지금도 지키는 규약 셋** (09-23 상태 표에서 남긴 행 · 원문 그대로 · 표 전체 = `docs/claude_md_archive/top_rules_20261224.md`) — **이 파일의 문장은 날짜를 보고 읽을 것.  날짜 없는 서술을 현재형으로 읽지 말 것.**

| 축 | 상태 | 정본 |
|---|---|---|
| **PTFE 전도격자 규약** | **`centerline` 이 본문 규약** — `off` 는 **기각된 쪽** | 원장 `CL-60`(live) · `docs/reviews/ptfe_convention_prereg_20260829.md` |
| **믹서 층상 캠페인** 09-30 주 판정 = 등록된 무분리 범주 (옮긴 행 가운데 지금도 지키는 조각 · 원문 그대로) | ⛔ "효과 없음" · "동등" 아님 — §5 비교 이름 · 계약 한정어 (Codex 5 차 v2 문안) 필수 | `docs/data/mixer_final10_20260930/README.md` |
| **보고 기준 · 재실행 (옮긴 줄 가운데 지금도 지키는 조각 · 원문 그대로)** | **σ₀ 보고 기준 = 1.5 mS/cm** (1저자 10-12 *"1.5로 고정하자"* …) · 판 속도 = **plate velocity 0.01 mm/s** (1저자 — 발표 · 보고 용어 · 값 · 계산값 = DEM 지배방정식 보고서 §9-1 내부 기록) · ⇒ 값에 맞춘 "구불구불한 경로" 는 그리지 않는다 · Phase A: 한정어 셋을 떼지 말 것: (i) 등록된 estimand 는 **순서**뿐 (ii) 증분 % 는 **기술 보고 전용** (iii) QC 는 vox 0.15 · 1 wt% **한 셀**의 음성대조. · Lee: **R = 2.074 ⇒ 자릿수 정합 (Tier 1)** — "밴드 안" (0.5–2) 상한을 3.7 % 넘어 **"밴드 안" 문장 불가** · SELF-45: ⛔ **재실행 레시피를 다시 잃지 말 것** — 전송(kgy→v100 직송+rsync) · 관문 · 명령 전문이 `focus_top_defect_20260922.md` **§I-7 · §J-6-c** 에 있다. | `docs/claude_md_archive/chronicle_20260929_20261215.md` · `docs/claude_md_archive/status_table_20260923.md` |

★★ **τ 명명 규약 (2026-10-03 · 1저자 비준 *"권고대로 · 햇갈리지 않게"*) — τ 를 말하거나 키를 만들 때 먼저 볼 것.**  정본 `docs/reviews/tau_conventions_judgment_v2_20261003.md` · 리뷰 `docs/reviews/tau_review_{code,lit,physics}_20261003.md` · 목록 `docs/reviews/tau_inventory_20261003.md` · litdb 정본 `comparison_vs_ours_DEM.md` J 절 (카드 7 편 `4ba184975` · `a626f72ef`)

| 양 | 식 | 키 (새 규약) | 문헌에서 부르는 이름 |
|---|---|---|---|
| f | σ_eff/σ₀ | `f_ion_<mode>` | ε/τ² (Tjaden) · f_e = ε/τ_F (COMSOL) · 1/N_M |
| **tau2** (옛 "T") | φ·σ₀/σ_eff = φ/f | `tau2_ion_<mode>` · 방법 꼬리 예 `tau2_flux_ion_net_full` | **tortuosity factor** (Tjaden κ = τ²) = Landesfeind τ (N_M = τ/ε) = COMSOL τ_F = TauFactor τ = Nguyen τ = Minnmann 보고 τ² |
| tau | √tau2 | `tau_ion_<mode>` · 예 `tau_flux_ion_net_cf` | flux τ (Tjaden 식 3) · 웹앱 τ_Lap,eff |
| τ_geo | 최단 경로 / 두께 | `tau_geo_SE_dij` (배포 키 `tortuosity_SE_wall` 은 유지 · README 문구만) | 기하 τ (Tjaden 식 1) — **수송 τ 아님** |
| τ_e | (리포에 없음) | — | electrode tortuosity factor (Nguyen 2020) — 우리 tau2 와 다른 양 |

- **'tortuosity factor' 는 τ² (= tau2) 에만 쓴다.**  √ 값 (τ_Lap,eff · tau) 에 쓰지 않는다.
- ★ **표기 (1저자 10-05 밤 — *"comsol이랑 우리 자료에선 τ²이라 표현하지말고 그냥 수송 tortuosity"*)**: 보고 · 덱 · 그림 · COMSOL 자료에서 tau2 의 이름 = **수송 tortuosity** (예외 = 주간보고 · 쉬운 말 "이온 굴곡도" + 처음 한 번 "(tortuosity)" · 1저자 12-15 · `docs/weekly_report/README.md` §5) (영문 transport tortuosity) — 정의 한 줄 병기 (φ_SE·σ₀/σ_eff · **제곱근 아님** = 문헌의 tortuosity factor) · 짝 = 기하학적 tortuosity (τ_geo) · √ 값에는 이 이름을 쓰지 않는다 · 키 (`tau2_*`) 는 그대로
- 인계 열 "T" 의 키는 **`tau2`** — 우리 문서에서 T = 두께 · 온도, κ = 열전도도와 겹친다.
- 키에 **방법 · 이산화 · 가지**를 넣는다 (`flux`/`geo` · `net`/`vox` · `full`/`cf`).  전자 채널 꼬리표는 `_el_` (`_e_` 는 Nguyen τ_e 와 충돌).
- **협착 배수 = τ_FULL / τ_CF** (같은 망 · 가지만 다름).  ⚠ CF 의 bulk 저항이 원기둥 단면 πr² 라 T 기준 1.2–1.4× 과대 — "모형 내부 협착비" 로 부른다.  웹앱 "Constriction overhead" (τ_Lap,eff / τ_Dij) 는 **정의가 다른 둘을 섞은 비** — 협착 배수로 부르지 않는다.
- ⛔ **COMSOL Tortuosity 칸 = tau2** (√ 아님).  배터리 Porous Electrode 노드 (p.267) 엔 식이 인쇄돼 있지 않다 = **"강하게 시사"** (GUI Equation 캡처로 닫는다).  배터리 모듈 앱 예제 *Homogenizing a Heterogeneous Electrode Model* (6.4 · 1저자 업로드 PDF · 리포 미반입) 식 (1) **f_eff = ε/τ** 인쇄 · 그 예제는 Tortuosity 칸 대신 Porous Electrode 보정 **User defined** 에 f 를 직접 넣는다 · ⚠ 그 예제의 "McMullin number" = f (문헌 N_M = 1/f 역수) ⇒ **COMSOL 인계 = `f_ion` 을 User defined (fl) 칸 (같은 틀 L_mc · φ_mc — 판 간격 틀 `f_ion_gap` 과 섞지 않기)** · Tortuosity 칸이면 tau2 · **1저자 10-03: 지금까지 COMSOL 에 τ_Lap,eff 를 넘긴 적 없음** → 소급 정정 대상 없음.  (안내서 근거 · 라벨 이력 = 보관)
- σ₀ 는 tau2 · f 에서 약분된다 (raw 이온 솔브).  다른 것은 **기준 상태** — Minnmann 은 순수 SE 펠릿을 τ² ≡ 1 로 둔다 (σ₀ 1.6 mS/cm @25 °C) · 우리는 σ_grain 3.0 (펠릿 · CL-91).  절대 비교 전 **순수 SE 망 런** 이 관문 (결정 ④ · 보류).
- 결정 16 · 추가 문헌 · 라벨 고침의 처분 이력 (10-03 → 10-04) = `docs/claude_md_archive/top_rules_20261224.md` · 열린 항목 = 원장 `TAU-01`~`25` · `CL-94`.
- ⚠ 이 규약은 **문서 · 새 코드부터** 적용한다.  기존 코드 키 개명 (결정 ⑮) 은 비준 뒤 · 시험 먼저 · 웹앱 같은 묶음 (J20-l).

⛔⛔⛔ **DO-NOT — MPM 을 "진짜 300 MPa 에 닿게" 만들려고 하지 말 것** (2026-09-22 재발, 3번째)
  **이미 돌렸고 반증됐다.**  `fam_platen_prereg_20260812.md` **§11 = R1 최종 채점 "예측 실패,
  훨씬 나쁜 쪽"**: 정직하게 목표까지 누르면 **ε_sphere = 1.125 %** 다 (실험 15.6 % 대비
  **14.5 %p 과압축**).  §11-2 가 *"서보는 **정상 작동했다** (첫 판정 철회) … **정지 기준
  재설계는 불필요.  큐에서 뺀다**"* 라고 적는다.
  ★ 원인은 정지가 아니다 — **얼린 AM 이 하중을 0 지므로 SE 가 100 % 를 지고, 무른 SE 는
    완전 치밀화로만 목표에 닿는다.**  ⇒ **②(AM 하중분담) 없이 ③ 못 간다.**
  ⛔ 그러니 **프레임 늘리기 · 서보 전환 · 정지 기준 재설계**를 "선택지" 로 내놓지 말 것.
  ⚠⚠ **`final_stress_GPa < target_GPa` 를 "목표 미달" 로 읽지 말 것** — 2026-09-22 에 내가
    그렇게 읽고 멀쩡한 런을 "실패" 로 보고했다.  `hold` 는 **목표에 닿으면 플래튼을 고정**하고
    그 뒤 침대가 **이완**한다 (LIGGGHTS 변위정지와 같다).  **도달 여부의 판별자는**
    `porosity_at_target_pct` · `settled_over_target` **이 non-None 인가**이다 —
    코드가 그 둘을 `reached` 로 게이트한다 (`mpm3d_compaction.py:3215-3216, 3429`).
    `settled_over_target` 은 **정착응력/목표**이고 1 근처가 아닌 게 정상이다
    (코드 주석 실측: real_14 **0.021** · P:S 킷 **0.009~0.049**).
  ★ **2026-09-22 신규 실측 2건** (Lee 침대, 같은 킷 mach 0.03↔0.01):
    ① **같은 스트로크면 기하가 소수점까지 같다** — `MPM_QS_FRAMES=7500` 이 기준 2500 의 정확히
       3배라 총 스트로크가 같아져 `porosity 15.525` · `thickness 121.703` 이 **09-14 와 동일**.
       ⇒ 재하율은 이 덱에서 **침대 기하를 바꾸지 않는다** (σ_e 도 안 바뀐다).
    ② **재하율은 응력에만 나타난다** — `settled_over_target` 0.6032 → **0.6577 (+9.0 %)**.
       느린 플래튼이 정착응력을 더 많이 남긴다.  기존 *"0.0306→0.01 에서 σ +4.8 %"* 와 같은 부류.
  ⚠ 남는 경고는 따로다: `stop_mode=legacy_moving` · `descend_probe_quasistatic_n=0`
    (코드 주석: *"legacy_moving 이면 porosity 는 **걸음 수의 함수일 수 있다**"*).  대안 경로는
    `--stop-freeze-probe`.  ⇒ 인용 시 **정지 규약과 증명 수를 병기**한다.

★ Phase A 의 교훈 (판정 = 09-21 에 끝남 · 전문 = 보관): ⚠ 러너의 `--expect-physics` 선언에 `ptfe_stamp` 이 **없어서** 계약 검사기가 못 잡았다 —
  선언 안 한 축은 검사도 안 된다.

★ **사용자 운영 규칙**: **보고 → 설명 → 비준 → 실행.**
★ **계산은 다음 계산의 기반 (1저자 12-22 *"지금 모든 계산의 기저를 앞으로 문제없이 시뮬레이션을 오류없이 기반을 쌓는다고 생각하고 해"*)** — 열린 어긋남을 닫자고 권할 때는 '이번 판정이 바뀌나' 가 아니라 **'이 값이 다음 단계 어디에 쓰이나'** 를 먼저 적는다 · 까닭을 모르는 채 닫는 권고는 그 쓰임이 없을 때만 (`SELF-261`).
★ **용훈 포메이션 (보고 형식 · 1저자 10-06 밤 — *"위처럼 정리하는 걸 '용훈 포메이션' 으로 정의해줘"* · *"평소에 계속 저렇게 안 해도 되고"*)** — 1저자가 **"용훈 포메이션으로 정리해줘"** 라고 하면 이 틀로 정리한다 (평소 보고에는 강제하지 않는다):
  ① **트랙별 절** — ★ 순서 = ~~**[Rint ②]** (1순위 · 기한 · 1저자 11-04 *"Rint는 1순위야 이건 기한이 있는거라서"*)~~ (✅ 닫힘 12-06 · 1저자 12-08 *"Rint2는 알아서 끝났어"* · 12-16 *"권고대로"*) → **[DEM 우선]** (1저자 11-04 *"이것들 관련해서 용훈 포메이션에서 DEM 우선 파트로 넣자"* · *"밑에 mpm, dem Fam 등 세부항목"* · *"하나로 세트화 할 수 있는 부분들은 다 하나로 뭉치자"*): 밑에 **세트 셋** — **Ⓐ DEM 신뢰성** (언로딩 = 실제 전극처럼 하중을 뺀 상태 · 고체량 맞춤 (언로딩 등록 RB-01) · 실험 원측정 · SEM 단면) · **Ⓑ DEM → MPM 연계** (FAM 압축 보정 · 소성변형 · 입자 형태 변형 · 피복 (coverage) 정의 · 입자 번호 승계 = **한 정의 묶음** — 번호 하나로 입자 형태 · 피복 · SE–SE 계면 (제안) · Rint ② 와 공통 정의 · `docs/reviews/mpm_coverage_interface_design_memo_20261103.md` §4 · Q1–Q8) · **Ⓒ 코팅 활물질 믹싱** (믹서 D2 · D3 · 확인 블록 · **코팅 과정 DEM** = 논문 밖 구현 시도 · 1저자 11-23 Q3 · 가능성 메모 → 작은 샌드박스 · ~~Codex 실무~~ → **agy 실무가 주인** (1저자 11-26 *"코팅 관련해서는 지금 … 안티그래비티한테"* · Codex = 믹서 쪽 숫자 교차검증만 · relay 스킬 §3-1) → ★ 12-15 1저자 *"Q3는 우리가 하면 되잖아"* = 코팅 3B-0 r2 보류 처분부터 본 세션 (Claude) 이 주인 (agy = 반박 창) · 가능성 메모 = `docs/reviews/coating_dem_feasibility_memo_20261126.md` (agy 11-26 · 개발 자료 · Codex 교차검증 전) · 1저자 11-26 *"믹서랑 함께 천천히"*) · ★ **믹서 논문을 세우는 법 (1저자 12-30 *"추가해도 되는데 천천히 계획잡고 논문 쓸 수 있는급으로 스토리를 고민하고 그거에 대해서 근거가 받혀지면 넣고 하면 될거 아니야"* · *"시야를 좁게하지말고"*)** — ⓐ **줄기** = 비준 논지 (`docs/hetero_thesis.md` §1 · SE 총량이 같을 때의 선코팅 → 혼합 응집 → 가압 뒤 이온 길) + 12-21 구성 (셀 성능이 본론 · DEM 은 기전 절과 SI) + 세 시드 결과 (`docs/reviews/mixer_b2_multiseed_20261202/result_summary_20261214.md` · 표면 에너지 비만 바꾼 모델에서 접촉 +4.14 · 응집 −1.75 %p) + 작은 계산 (`docs/data/mixer_size_pilot_20261229/README.md`) ⓑ 새 조건 · 새 축 · 새 제목은 **후보**로만 적고, 논문 근거와 우리 계산이 **함께** 받칠 때만 넣는다 (하루에 방향을 바꾸지 않는다) ⓒ 순서 = 축을 넓게 문헌으로 살핌 (SE 크기 · 코팅에 쓴 양 · 섞는 세기 · 순서 · 부착력 비 · SE 함량 · 가압 · 이용률 · 수명) → 두 창 반박 → 논문 급 스토리 초안 (초록 · 그림 묶음 · 문장마다 근거 · 근거 없는 칸은 빈 칸) → 1저자와 한 장씩 ⓓ **포메이션의 믹서 표 = `줄기에서 선 것 | 후보 (근거 있음 · 모자람) | 빈 칸 | 다음`** ⓔ 계획 글 · 일정은 리포에 쓰지 않는다 (공개) → **[DEM 우선 (수영)]** (1저자 11-09 · 주간보고 피드백 = DEM 은 초기 충전만 · 가압부터 탈압까지 한 모델로 · MPM 이 안 되면 다른 모델 · *"DEM 우선 이 원래 트랙이고 DEM 우선 (수영)이 재설계 트랙이야"* · *"이 부분은 claude에서 하자"* · [DEM 우선] 과 따로 본다 · 담당 = Claude 세션 · **롤프레싱 (전단 · 등방 가압) 도 이 트랙의 항목** = 1저자 12-30 *"롤프레싱도 DEM 수영 안의 항목으로 바꿔줘"*) — 그 뒤 나머지 트랙 (**W_ad** (Ag–C / VGCF 이중층 접착 · 요청문_01 · 03 은 이 트랙 소속 · 1저자 12-06 밤 *"이미 예전부터 Wad는 용훈 포메이션에 있었었어"* · `SELF-219` · ★ 요청문 03 · 04 목적 = ⛔ **12-21 1저자 정정 (정본)** (*"우리 연구의 목적은 구동압 3 MPa에서 고체전해질이 안 깨진다는 것을 증명하는 게 아니다. 방전 중 리튬이 빠져나가면서 보이드가 형성되고, 지지력을 잃은 고체전해질에 국부적인 인장응력이 집중되면서 입계가 손상되는 현상을 규명하고 이를 줄이는 것이 목적이다."*) — 답할 것 = 어디까지 지지가 사라지나 · 어느 입계부터 손상되나 · 어떤 조건이 줄이나 · 보이드 주변 국부 응력 · 손상 길이 = 보이드를 넣은 연속체 (phase-field · 요청자) 몫 · DEM 몫 = 제작압별 입계 결합 몫 · 약한 입계 분포 (면 기준 A_GB · 연속체 입계 강도 입력) · W_ad 후속 계산 · 등록 · 회신마다 이 목적에서 맡는 몫을 첫 줄에 적고 몫 없는 계산은 늘리지 않는다 · 손상이 나오게 (또는 안 나오게) 강도 · 물성을 고르지 않는다 · 한 조건의 결과를 방전 전체로 넓히지 않는다 · 보이드만 있으면 반드시 깨진다고 정하지도 않는다 · σ₁ 을 입계 법선 응력으로, 구동압을 입계 인장으로 쓰지 않는다 · '버팀 여유' · '구동압에서 열리기 어려움' 을 쓰지 않는다 (가정에서 나온 배수 = '필요 배수' 로만) · 12-15 1저자 *"우리는 2.5, 3에서 버티는게 목적"* · *"phase field 모델에 전달하는게 목적"* 을 세션이 '전면 지지 (S4) 에서 입계가 버티는지 · 버팀 여유' 로 읽은 것 = 철회 (`SELF-255`) · `docs/reviews/w_ad_purpose_correction_20261221.md` · 이력 `docs/reviews/w_ad_purpose_20261215.md`) · LHS 접촉망 · LHS DEM 런 · 50kg · 이종기술 · 기타 …) — 절마다 표 하나 `항목 | 상태 | 근거 | 다음 / 사용자 결정`.
  ② **상태** = 숫자 · 판정을 담백하게 (시험 통과 수 · 고치기 전 → 뒤 · 값 · 미리 정한 범위와의 대조).  실패 · 한계 · 끊김도 한 칸에 숨기지 않고 쓴다 (예: 시간 제한으로 끊김 = 시험 실패 아님).
  ③ **근거** = 커밋 sha · 파일 경로 · 문서 § 만 짧게.  게이트 · 커밋 과정 서술은 하지 않는다.
  ④ 확인 안 된 것은 표지 — *"관찰 (시험으로 확인 전)"* · *"추정"* · *"미확인"*.
  ⑤ 끝에 **"사용자가 정할 것"** — `[트랙]` 머리 + 번호 질문 (Q1 …) · 질문마다 **권고 한 줄** + **틀리면 무엇이 깨지나 한 줄** (1저자가 "권고대로" 라고 답하기 전에 거는 것이 보이게).  정할 것이 없으면 쓰지 않는다.
  ⑥ 직전 보고와 같은 절은 *"직전 보고와 같습니다"* 한 줄 · 결정 대기도 그대로라고 적는다.  표 밖 산문은 도입 한두 문장과 명령 블록만.
  ⑦ 빈 자원 · 반박 후보 · 보류 목록 (1저자 12-09 *"너가 권고해야지"*) — 보고마다 빈 기계 (ibb · hit2 · kgy) 에 올릴 일, agy · Codex 반박 리뷰에 맡길 일, 의도적 보류 목록 (다시 여는 조건) 을 내가 먼저 넣는다.
★ **DEM1 포맷 (1저자 10-28 — *"DEM1으로 해줘라고 하면 이 형식대로 하면됨 · claude.md에 잘 적고 기록해놔"*)**: 1저자가 **"DEM1 으로 해줘"** (또는 "DEM1 포맷으로" · "이런 sh 로") 라고 하면 LIGGGHTS 캠페인 sh 도구를 `docs/dem1/dem1_kit/tool/th_grid.sh` (기준 구현 · md5 `337e840d…` = IBB `~/th_grid.sh`) **구조 그대로** 만든다 — 케이스 표 · 템플릿만 바꾸고 구조를 새로 짜지 않는다 · 납품 = 블록 하나 (md5 게이트 · gen 까지 · `docs/dem1/dem1_kit/tool/make_block.sh` 로 검사) · 제출은 `start` 한 줄 따로 · 납품 전 `docs/dem1/dem1_kit/test/run_tests.sh all` (진짜 LIGGGHTS + Slurm 흉내 · ❌ 0 · 샌드박스에서만) · 물리 파라미터 · 원본 덱 · 러너 · restart · dump 안 바꿈 · 답 = 한국어 짧게 (인수인계 §1) · 정본 = `docs/dem1/dem1_kit/DEM1_handoff.md` (주소 · 포트는 가림) · 색인 `docs/dem1/README.md`.  ⚠ 50kg 처럼 등록 순서 · 재개 도구 (`scripts/resume_ckpt.sh` · G0–G3) 가 정해진 캠페인은 DEM1 도구로 제출 · 재개하지 않는다 — DEM1 꼴 읽기 전용 watch 만 붙인다.
★ **주간보고 생성 (1저자 11-23 — *"교수님한테 제출하는건데 뭔 나만 알 수 있는 내용으로 주간보고를 하냐"* · *"주간보고 생성 이라고 이거 정의하고 그 포멧대로"*)**: 1저자가 **"주간보고 생성"** 이라고 하면 정본 `docs/weekly_report/README.md` 대로 만든다 — 읽는 사람 = 교수님 (내부 운영 말 금지 · 장마다 목적 → 한 일 → 결과 → 의미 · 다음 · 아래 한 줄 = 교수님이 가져갈 문장) · 랩 양식 (요약표 → 요일표 → Part → `N) 제목` · `(k) 부제` 장 → 기타 사항) · 실제 그림 우선 · 없는 그림 = 빈칸 + 가져오는 명령 (채팅) · 도구 `docs/weekly_report/build_weekly.py` (틀 = 지난주 1저자 수정본) · 금지어 검사 `docs/weekly_report/lint_weekly.py` (0 이어야 전달) · 처음 읽는 사람 검사 (독립 조수) · 다음 주부터 아래 한 줄 목록을 먼저 1저자 확인 · 덱은 리포에 넣지 않는다.
★ **영상 만들기 (1저자 11-24 — *"앞으로 영상 만들때 이 영상들 레퍼런스로 만들어줘 / 보이스같은것들도"*)**: 영상 · 보이스를 만들기 전에 레퍼런스 목록 `docs/video_reference/README.md` 를 본다 — 구성 · 화면 · 자막 · 음악 · 보이스를 레퍼런스에 맞춘다 · ⚠ 이 환경은 링크 (YouTube) 를 열지 못하고 소리를 귀로 듣지 못한다 (11-24 youtube.com 접속 안 됨) → 1저자가 **영상 파일**을 주면 watch-video (`docs/avi/tools/avi_watch.py` · 장면 · 자막 · 소리 신호 · 로컬 받아쓰기 · 12-01) 로 재고, 그 밖은 1저자가 준 설명 · 캡처 · 대본 · 보이스 이름으로만 따르고, 빈 칸은 짐작으로 채우지 말고 먼저 묻는다.
★ **AVI 영상 (1저자 11-25 — *"권고안들은 저절로 판단되게 백그라운드 에이전트로"* · *"쓰고 마무리하지말고 … 내부 반박리뷰"*)**: 스킬 `.claude/skills/avi-generate/SKILL.md` 의 정본 순서 (S0–S11) 대로 만든다 — 대본 뒤 독립 조수의 반박 리뷰 (기승전결 · 전환 판단표 · P1 0 까지 재리뷰) · 내부 검수 (S9b) 뒤 다른 모델 반박 리뷰 = S9c (agy 반박 창 등 · relay 스킬 · 1저자 12-01 *"리뷰를 다른 모델(agy)등에 맡기는걸 명시"*) · 음성 판단 = 백그라운드 조수가 규칙대로 (`docs/avi/tools/avi.py` voice-auto · 판단마다 DECISIONS 한 줄) · 1저자에게 묻는 것 = 결제 · 글자 예산 넘김 · 공개 범위 · 뜻이 바뀌는 고침 · 목소리 바꿈 · 스킬 정본 확정 = Codex 반박 리뷰 뒤 → ✅ 11-25 스킬 정본 (검토 이력 = 보관) — S0–S11 + S9b 최종 흐름 검수 (보고만 · 고칠지 = 1저자) · 내부판 = 로컬 TTS (MeloTTS 기본) · 공개 = S11 승인 둘 (들은 MP4 sha256 + 공개 부속물 → 시청자 대본 + ZIP sha256) 뒤 · 지금 공개 기준에 걸린 옛 공개판 = 다른 컴퓨터에 안 나감 · 다른 가지에서 시작 = 인계 `docs/handoff_avi_skill_20261125.md` · ★ 끝맺음 (1저자 11-25 · ep01 v3.4 에 넣음) = *"지금까지 「<제목>」 (이)라는 제목으로 발표했습니다. 시청 (청취) 해 주셔서 감사합니다."* 꼴 (스킬 §4 의 8).
★ **MCP 스킬 (1저자 11-25 — *"mcp skill 항목에 관련해서 다른 계정으로 할때 mcp 연결하라고 적어놔줘용"*)**: 커넥터 · 플러그인 (MCP) 으로 기존 스킬 (AVI · 주간보고 생성 · litdb 논문 에이전트 · DEM1 · wiki · 보고자료 원칙) 을 낫게 하는 일 = **12-01 (화) 시작** (알림 = 본 세션) — 붙일 곳 목록 → 1저자 확인 → 적용 (시험 먼저) → 적용 방법을 MCP 스킬 문서에 "스킬마다 붙이는 법" 으로 적는다 · ★ **다른 계정 (다른 사람 · 새 계정 · 다른 조직) 으로 일할 때는 시작 전에 그 계정에서 커넥터 · 플러그인부터 연결 · 설치한다** (계정에 붙고 리포 · 가지를 따라오지 않는다 · 확인 = `ListConnectors` · `ListPlugins`) · 초안 = `docs/mcp/` (`README.md` · `connectors_plugins.md` · PhotoCraft `photocraft_skill/`) · 조사 = `docs/reviews/mcp_skill_survey_20261125/survey.md` · 주간보고 · 연구세미나 자동 정리 = 1저자 PC 로컬 (리포 공개 → 스킬 = 방법만 · 랩 자료의 내용 · 결과는 리포에 쓰지 않는다) → ✅ **12-01 스킬** `.claude/skills/mcp-skill/SKILL.md` (붙인 곳 = AVI watch-video (로컬 도구) · 주간보고 Drive 읽기 · litdb · 원고 SciSpace · alphaXiv · 참고문헌 로컬 Crossref · 내부판 음성 = 12-02 결정 (내부 MeloTTS · 공개 Typecast 문정) · 음성 비교 tar 반입 안 함 (1저자 12-08 닫음)).
★ **relay 편성 = Claude · Codex · agy 손 왕복 (1저자 11-26 — *"claude 너가 가장 상위 책임자+실무, codex, 안티그래비티를 지금 토큰 없을때 대피용 + 반박용"* · *"그냥 claude로하고 codex, antigravity 관련해서 따로 앱켜놓고 수동으로 왔다갔다 할게"*)**: Claude = 클라우드 세션 (본 · 서브 가운데 작업 가지를 쥔 쪽 · 한 번에 하나) = 상위 책임 + 실무 · Codex · Antigravity (= **agy** · 공식 CLI 이름 · 1저자 11-26) = 1저자가 따로 켠 앱 · 앱마다 두 창 (반박 · 실무) · 손 왕복 · 대피 + 반박 리뷰 + 실무 교차검증 · 로컬 폴더에 저장 · GitHub 은 받기만 (push 없음 · 리포 공개 · 쓰기 권한 불필요) · 결과 = 에이전트가 만든 Claude 인계 ZIP (패치 · patch-id · 사본 · 해시 목록 + 쪽지) 을 1저자가 이 세션에 올려 반입 (1저자 11-26 *"그 결과물들을 내가 너한테 반입시켜주잖아"*) · 자기 로컬 가지만 (`codex/<트랙>-<MMDD>` · `agy/<트랙>-<MMDD>` · 반박 창 `agy/review-<주제>-<MMDD>`) · 반박 = 같은 프롬프트를 둘에 → 두 ZIP 을 함께 반입 → Claude 가 대조표로 정리 (1저자 11-26 *"같이 반입해서 너가 정리"*) · 실무 = 트랙마다 주인 하나 · 실무가 끝나면 다른 쪽 반박 창이 숫자만 교차검증 (Codex 실무 → agy · agy 실무 → Codex) → 두 ZIP 함께 반입 (1저자 11-26 *"각각 실무 끝나면 agy 교차검증받고 다시 받기"*) · 공유 기록 (CLAUDE.md · 원장 · 진행 기록) 은 Claude 만 · 쪽지로 일 주기 (1저자 11-26 *"실무나누기 … 저렇게 진행하자"*) · 일을 줄 때는 늘 가지 이름 + 커밋 (서브 세션 동안 B 의 새 커밋은 stoic 에 없다) · agy 판정 = 따로 표지 · Codex verified 아님 (권고 · 1저자 확인 전) · 한쪽 토큰이 다 되면 그쪽 일을 한 방향으로 넘김 · 지금 나눔 (12-21 · 1저자 *"그리고 agy 돌아와서 반박에 agy 써도돼"*) = **실무 = Claude (작업 가지를 쥔 세션)** · **반박 = Codex · agy 두 창에 같은 요청서** (두 ZIP 함께 반입 → 대조표 · agy = Antigravity 표지) · 그 전 나눔 = 보관 · 절차 · 첫 프롬프트 · 표지 = 스킬 `.claude/skills/relay/SKILL.md` (이름 = 1저자 11-26 *"orca는 안할거고 … 명칭을 다르게"* · Orca 앱은 쓰지 않는다).
★ **로컬 GPU (1저자 12-02)** → ⛔ **12-08 반려** (1저자 *"local gpu는 반려됐고 대신 hit2 메모리 24gb에서 96gb 갈거야"*) — 연구실 PC GPU 길은 쓰지 않는다 (스킬 = 12-02 설계 기록으로만 남김) · 대신 hit2 메모리 24 → 96 GB · Windows 제한이 넘치지 않게 하는 명령 = 1저자 요청 때 (*"나중에 명령어 요청할게 오늘할듯"*).
★ **Codex 요청 전 사전 공격 리뷰 (1저자 10-20 — *"지금 거의 2주째 진전이 없었어"* · *"codex go 나올때까지는 안할거야 / 좀 잘좀 해봐"*)**: Codex 에 요청서를 보내기 **전에** 반드시 —
  ⓪ 그 설계의 '근거 논문' 절이 먼저다 (맨 위 절 · 12-24) — 절이 없거나 비어 있으면 보내지 않는다.
  ① 요청서 · 커밋 메시지 · 원장 · 계획의 숫자와 전칭 (*"무변경"* · *"전부"* · *"N/N"* · *"바이트 같음"* · *"닫힘"*) 을 git · 시험 출력과 한 줄씩 대조한다 (`SELF-124` — 범위 · 시험 판을 같이 적는다).
  ② 바뀐 함수마다 지난 HOLD 부류를 직접 돌린다 — NaN · inf · 넘침 · 빈 · 중복 · 검사 전 정규화 · 유니코드 숫자 · 공백 · 증서 ↔ 결과 결합 누락 · 다른 판본 증서.
  ③ 독립 에이전트 (고친 사람 설명 없이 diff 만) 가 HOLD 반례를 찾고, 새 시험이 옳은 이유로 실패하는지 변이 시험으로 본다 — 찾은 것은 고치거나 요청서에 한정으로 적는다.  ★ **보장마다 작은 해석 반례** (1저자 10-21 승인 · Codex 10-21 방식): 설계 · 등록 · 증서가 내세우는 보장 (불변식 · 단조 · 극한 · 인증 문턱 · "비트 같음") 마다 독립 에이전트가 손으로 풀리는 작은 반례 (몇 노드 회로 · 경로 반전 · 같은 셀 재방문 · 대비 극단 · 반올림 칼날 · 환경 차) 를 만들어 깨 본다 — 깨지면 고치거나 보장 문장을 줄인다.
  ④ 요청서 맨 위에 *"이번에 닫는 것 / 닫지 않는 것"*.
  ⑤ 재개 규칙 (Rint ② R 사슬) 지적 처분 기준 (1저자 11-09 *"ㅇㅇ 권고대로 해"*) — 정직한 흐름 (끊김 · 재부팅 · 메모리 · 디스크 부족 · 다른 기계 재실행 · 비결정적 재계산 · 폴더 옮김) 에서 틀린 결과를 받아들이는 것만 고친다 · 손으로 고친 · 서로 어긋난 기록은 등급과 무관하게 멈춤 (fail-closed) 확인 + 한정으로 적는다 (Rint ② = 12-06 닫힘 · 회차 이력 = 보관).
  ⛔ 발사 · 배포 기준을 Codex GO 아래로 낮추는 안을 내지 않는다 (1저자 10-20 기각).
  ★ **11-16 바뀜 (1저자 비준 · 실행 우선 Q1–Q4 · ★ 2026-11-16 줄 · 연대기 보관 `docs/claude_md_archive/chronicle_20260929_20261215.md`)** — 이 절 (사전 공격 ①–⑤ · Codex GO 뒤 발사) 은 이제 **논문 숫자 · 봉인 직전 · 수영 인계표** 에만 쓴다 · 개발 계산 = 리뷰 없이 바로 ("개발 자료" 표지) · HOLD = P1 (숫자 · 주장이 바뀌는 지적) 만 · P2 · P3 = 알려진 한계로 적고 계속.
  ★ 단 ① 의 대조와 끝내기 전 "내가 뭘 놓쳤지?" 한 번은 범위와 무관하게 모든 기록 (README · 등록 · 인계 · 쪽지 · 진행 기록 · 보고) 에 쓴다 (리뷰 · HOLD 아님 · 쓰는 사람 스스로) — 파일 내용 · 숫자 · 1저자 말을 말하는 문장은 그 파일 · 출력 · 원문을 연 것만 쓰고 못 열었으면 [미확인] · 끝내기 전 이 변경과 같이 고칠 자리 (원장 · 대기 지문 선언 · 상태 줄 · 포메이션 트랙 · 인계) 를 한 번 훑는다 (SELF-196 · 197 · 218 · 219 · 225 · 235).
  ⛔ 게이트 (`scripts/check_all.sh` 전체) 를 줄이는 안 (빠른 게이트) 을 내지 않는다 (1저자 10-21 *"아니 정확하게 해 줄이지는 말고"*) — 커밋을 묶어 횟수를 줄이고, 게이트 전에 `check_doc_refs` · `check_review_findings` (무인자 = 원장만 · 철회값 스윕은 `--ban-sweep` 을 따로 · `SELF-151`) 를 먼저 돌린다.  ★ **커밋한 뒤 백업 가지에 올리기 전마다** `python3 scripts/check_selftest_inventory.py --related HEAD~1` — 바꾼 파일을 읽는 시험만 찾아 돌린다 (12-27 · `SELF-281`).  게이트는 Bash `run_in_background` + `timeout` 7200000 으로만 띄운다 (`( … & )` · `nohup … &` = 자식이 SIGINT 를 무시해 194 실행기 자기검사 ⑮ 가 시간 초과 · 기본 한도 30 분 = 게이트가 잘린다 · `SELF-138` · 10-27 · 10-28).  ★ 11-06 (1저자 (가)) — 2 시간 안에 못 끝나는 기계면 **나눠** 띄운다: `CHECK_ALL_RANGE=a-b bash scripts/check_all.sh` 를 부분마다 따로 백그라운드로 차례로 (같은 HEAD · 깨끗한 트리 · 범위가 1..N 을 빈틈 · 겹침 없이 덮고 · 모든 부분 `fail=0` 일 때만 push · 단계 목록 `CHECK_ALL_LIST=1` · 단계별 시간 `CHECK_ALL_TIMES=파일` · 시험 `scripts/test_check_all_split.sh`).
  ★ **12-01 (1저자 A안 · *"A로 해 뭐.. 어쩔 수 없지"* · *"권고대로 해줘"*)** — 게이트 자체는 그대로 · 커밋하면 곧바로 **백업 가지** `claude/stoic-knuth-NObVQ-backup` 에 push (게이트 없음 · fast-forward 만) · 본 가지 push = **밤 게이트** (예약 작업 매일 02:47 KST · 백업 가지 끝을 받아 빠른 점검 + 세 조각 · 다 통과하면 본 가지 push · 실패면 push 안 하고 원인만 · 결과 = 아침 한 줄 · 밤 알림 없음) · 빠른 점검에 **지문 대조 검사** `scripts/check_fingerprint_pins.py` (1 초 · v1 = 봉인 32 파일 지문 ↔ 194 · 보충 20 등록의 §3 · 대기 선언 = SELF-197 꼴 · 그 밖 핀은 전체 게이트 몫) 를 넣음 · 낮 본 가지 push = 리뷰 핀처럼 꼭 필요할 때만 · 가벼운 일 (문서 · 커넥터 조회) 은 게이트와 같이 (본 트리는 안 건드림 · 필요한 파일만 받는 작은 작업 트리) · 무거운 일 (받아쓰기 · TTS · 큰 시험) 만 게이트 뒤 (1저자 *"같이 하면 안되는거야?"* · *"진행할 수 있는거 빨리빨리"*).
★ **게이트 X 프로토콜 (1저자 11-02 밤 — *"앞으로 게이트 x 프로토콜 이라고 내가 얘기해고 내가 해제 하기전까지는 쓸대없는 게이트 늘려가지말고 꼭 필요한 이유가 있으면 보고하고 해"*)** — 해제 전까지 전체 게이트 (`scripts/check_all.sh`) 를 새로 띄우지 않는다 · 꼭 필요하면 이유를 먼저 보고하고 1저자 답을 받은 뒤 · push 전 = 빠른 점검만 (`check_doc_refs` · `check_review_findings` · `--ban-sweep`) · 게이트 · 검사를 기다리느라 명령 · 파일 · 답을 미루지 않는다 (11-02 밤 1저자 *"뭔 게이트때문에 빠딱빠딱 안나오는거야"*). → ✅ **해제 11-03** (1저자 *"지금 게이트 x 프로토콜 켜져있는데 그건 취소하고"*) — 커밋 전 전체 게이트 (`scripts/check_all.sh`) 평소대로 (띄우는 법 = 위 줄).
★ **장 설명 기본 포맷 (1저자 10-20 — *"이게 기본 설명 포멧이야"*)** — 발표 장 하나를 풀어 달라고 하면: 첫 줄 = 무엇을 했나 (고친 줄이 있으면 그 사실) → **A. 화면 문장 (위에서 아래로)** = 요소마다 번호 (① ② …) · *뜻* · *이야기 흐름* (앞뒤 장과의 연결) · *새 개념 — 이름: 한 줄 정의* · 항목이 여럿이면 표 · *물으면 "…" → "…"* · ⚠ (뒤 장의 몫인 함정) → **B. 대본 (문장 순서대로)** = 대본 문장 그대로 + 한 줄 풀이 · 화면 요소 번호 · 고친 줄은 "고쳤어요" + 옛 문장 · 고친 이유 → **C. 하지 않을 말** = 그 장에서 꺼내면 안 되는 말과 이유 (어느 장의 몫인지) → 끝 한 줄 = 바뀐 것 (덱 · 대본).
★ **컨테이너 재시작 대비 (10-06 밤 사고 — 1저자 *"앞으로 이런 일 없게 조심해"*)**: 클라우드 세션 컨테이너가 재시작되면 리포는 GitHub 에서 새로 받고 로컬 커밋 · 스크래치 · 받은 파일 · 돌던 작업 · 설치 패키지가 전부 사라진다 (10-06 밤 로컬 커밋 2 · 작업트리 수정 · 반입 준비물 유실). ① 로컬 커밋을 쌓지 않는다 — 커밋 하나 → 게이트 → 통과 즉시 push · ② 받은 원자료 (tgz · zip) 는 기록 폴더에 먼저 넣어 push · ③ 무거운 작업 (게이트 · 에이전트) 은 동시에 두세 개까지 · ④ 진행 중 결정 · 수치는 리포 진행 파일에 적어 push (스크래치는 사라진다) · ⑤ 재시작 뒤 첫 일: `git fetch` 로 브랜치 복원 (litdb 정본 브랜치 포함 — 없으면 check_doc_refs · litdb_sync 가 실패) · 파이썬 패키지 재설치 · `bash scripts/setup_kgy_py38.sh` (게이트의 kgy 판 단계 · 10-24 · 없으면 그 단계가 실패한다) · `python3 -m pip install -r webapp/requirements.txt "pandas==2.3.3" "scipy==1.17.1" pytz` (11-06 · `pip` 이 아니라 `python3 -m pip` · `--ignore-installed` 쓰지 않기 (12-13 · 데비안 blinker 가 막으면 그 하나만 `--ignore-installed blinker`) · pandas 3.x 면 피복 selftest P8 바이트 핀이 어긋난다 · scipy 1.18 이면 가짜 cupy 시험 둘이 깨진다 `SELF-233`).  ⛔ **11-06 새벽 기계 교체 = 로컬 커밋 17 유실** (게이트가 2 시간 한도에 두 번 끊겨 push 못 한 채 쌓음 · 내 잘못 · 1저자 *"계속 이런일이 빈번한데 왜 계속 커밋을 쌓아두는거야"*) → 게이트가 끊기거나 못 돌면 **즉시 보고** · 나눠 돌린다 (위 게이트 줄) · 게이트 중 무거운 작업 없음. ⛔ **11-09 — 게이트를 기다리는 동안 옆 작업 트리에 커밋을 21 개까지 쌓음** (1저자 *"컨테이너 재시작 이런거 조심하고 항상 명심해"*) → 쌓인 것이 보이면 그 즉시 `git bundle` (origin..끝) 로 묶어 1저자에게 보내 컨테이너 밖에 사본을 둔다 · 게이트 중 새 커밋은 꼭 필요한 기록만 · 그 끝에서 게이트 한 번 → push → 다시 커밋 하나 → 게이트 → push.  ⛔ 11-10 — 내부 반박 리뷰 조수의 시험 스크립트가 kill(-1) 을 낼 수 있었다 (같은 시간대 컨테이너 재시작 4 회 · 인과 미확인 · `SELF-164`) → 조수에게 신호 실험을 맡길 때는 지시서에 넣는다: PID 이름공간 (`unshare -pf --mount-proc`) 안에서만 · kill 번호 = 직접 만든 자식 · > 1 · 자기 · 부모 아님 · pid 파일이 없으면 건너뜀.  ⛔ 11-12 밤 — 조수가 scratch 사본 시험에서 `GIT_DIR` 를 본 리포 `.git` 으로 export 한 채 selftest (임시 폴더 `git init · add -A · commit`) 를 돌려 본 가지 로컬 끝에 쓰레기 커밋 (`SELF-169` · push 전 되돌림) → 조수 지시서에 넣는다: `GIT_DIR` · `GIT_WORK_TREE` · `GIT_INDEX_FILE` 을 export 하거나 명령 앞에 붙이지 않는다 · git 이 필요하면 scratch 사본 안에서 따로 `git init`.
★ **코드 → 웹앱 순차 반영 (1저자 09-30 밤 — *"코드 고치면 webapp 고치고 이걸 순차적으로 앞으로 확실하게"*)**: 계산 · 판정 · 정의를 고치거나 파라미터 하나를 닫으면 **같은 묶음에서 웹앱 (케이스 페이지 · 그룹 비교 · 보고서 · 툴팁 · `/mixer` 개발 이력) 도 같은 정의 · 이름 · 한정어로 고친다** — 고친 코드 → 웹앱 → 게이트 → 커밋 순서 · 웹앱에 해당 화면이 없으면 그 사실을 보고에 적는다 (J20-l · `docs/reviews/lhs_handover_judgments_20260924.md`).

⛔ **멈춘 런 재개 체크리스트** (2026-09-27 사고 — 원장 `SELF-54`.  순수 SE 두 런을 체크포인트 확인 없이 INSERTING 부터 다시 돌렸다.  계산 시간은 되돌릴 수 없다):
  ★ **LIGGGHTS 재개는 `scripts/resume_ckpt.sh` 로만 한다** — 재개 요청을 받으면 정본 `docs/resume_ckpt_procedure_20260927.md` 부터 읽는다 (감시 `scripts/ckpt_watch.sh` · 믹서는 `scripts/make_mixer_resume.py`).  아래 ①–⑥ 은 그 스크립트가 하는 일이다.
  ① 멈춘 폴더부터 본다 — `log.liggghts` 의 마지막 `======` 단계 · 마지막 step · `restart_<case>/` 의 최신 파일 (compress > after_settling > settling).  ⚠ 로그의 마지막 step 은 늦다 — thermo 줄은 버퍼에 있다가 늦게 써지고 scancel 되면 사라진다 (r050 원 로그는 200002 에서 끝났는데 restart_settling_250000 이 있었다) ⇒ 진행은 restart 파일 · mesh 덤프로 본다.  **덱 전체**를 읽는다 (일부 행만 보고 판단 금지).
  ② 원본은 절대 건드리지 않는다 — 복사본에서 작업한다.
  ③ 재개 덱은 새로 짜지 말고 검증된 도구로 만든다 (ibb `~/dem_test/dem_restart.py` — `resume_ckpt.sh` 가 부른다) — `read_restart` · fix/dump ID 는 원 덱과 같게.
     순수 SE 는 판 메시 (`mesh/surface/stress … type 1`) 가 생기기 **전** 체크포인트에서 재개하면 type 1 이 없어 죽는다 — 원 덱의 템플릿 · 분포 정의 (`particletemplate/sphere` · `particledistribution/discrete`) 를 재개 덱에 다시 둔다 (빼면 `ERROR: Atom types must start from 1` · 목업 실측 — `resume_ckpt.sh` 가 after_settling · settling 재개 때 `fix pts*` · `fix pdd_mix` 줄을 `read_restart` 바로 뒤에 넣는다).
  ④ 러너는 `#SBATCH -n N` 과 `mpirun --oversubscribe --bind-to none -np N` 을 짝으로 · 제출 폴더에 `logs/` 가 있는지 (출력 경로는 제출 폴더 기준).
  ⑤ 본 제출 전 짧은 시험 (2000 step) — 셋 다 통과할 때만 본 제출 (하나라도 실패하면 제출하지 않고 기록 → 사람이 판단).
     **G1** 재개 첫 줄 (run setup 줄) — step · 원자 수 정확, CPU · 압력을 뺀 열 (KE 또는 zmax) 1e-6.  **G2** 체크포인트 step 상태를 덤프로 직접 대조 — 시험이 다시 쓴 `atom_<step>` (id 정렬 · 위치 · 속도) md5 · `mesh_<step>.stl` md5 · after_settling 은 `PLATE HEIGHT` 줄.
     **G3** 첫 정규 줄 — 원자 수 + 압력 (0 이면 KE) 5 % (느슨한 이유: MPI 분할이 바뀌면 합산 순서가 달라 조밀 충전층 궤적이 갈라진다 — r075 1000 step 뒤 압력 0.6 % · KE 8 %).  **G1–G3 는 바꾸지 않는다** (바꾸려면 근거와 함께 먼저 보고).
     ★ 10-26 (원장 KG50-02 · KG50-10 · 1저자 Q2 *"50kg 권고대로해"* · `d1b34664c`) — 본 제출 = **G0** (시험 COMPLETED · ExitCode 0:0 · 기대 끝 step · Loop time) ∧ G1–G3 · G3 = 원 로그 비교 구간 줄 결손이면 실패 (생략은 원 로그에 그 구간 줄이 없을 때만) · 시험 전 재개 덱 정적 대조 (실패 = 시험도 안 냄) · `-T` 시험만 · 정본 `docs/resume_ckpt_procedure_20260927.md` 끝 절.
     ⛔ 10-28 Codex 재검토 (리뷰 핀 `f118c1fd1`) = **자동 본 제출 HOLD** — 고칠 때까지 `resume_ckpt.sh` 는 `-T` 시험만 · 지난 예외 하나 = D0.7 (11-05 완주 · `docs/data/kg50_d07_end_20261105/`): ✅ **Codex D0.7 한 건 범위 GO (10-30 · 리뷰 핀 `09ae533d0` · `docs/reviews/codex_kg50_d07_scoped_go_20261030/` · 55/55 · 새 P1 없음)** · ✅ **11-03 Codex = D0.7 압축 체크포인트 (step 1,000,000) 재개 한 건 조건부 GO** · TIMEOUT 뒤 = 판정문 §7 (매번 새 `-T` · 새 영수증 · 원 로그 S0 + 2 · 예외 = 짧은 재확인) · 일반 도구 종결 · 물리 자격화 아님.  판정문 = `docs/reviews/codex_kg50_d07_q3b_review_20261103/codex_review_kg50_d07_compress_resume_20261103.md`.  (검토 이력 · 원장 번호 = 보관 `docs/claude_md_archive/top_rules_20261224.md`)
     ⚠ setup 줄의 메시 압력은 기준이 못 된다 — 원 런에서도 같은 step 의 앞 줄과 다르게 찍힌다 (r100 원 로그 실측: 판 접촉 뒤 압축 run 경계 1,020 곳 중 992 곳에서 달랐고 최대 1.08 배, KE 는 전부 같았다 · 선배 기록: 약 1.5 배 — step 14002 정규 0.13241 → setup 0.19935 · read_restart 직후 setup 줄은 0).  그 줄로 판정하면 영원히 제출하지 못한다.
  ⑥ 처음부터 다시 돌리는 것은 체크포인트가 정말 없을 때만 — 그때도 먼저 보고하고 승인을 받는다.  "일단 돌리고 보자" 금지.
  ⚠ **확인하지 않은 추정을 지시문에 쓰지 않는다** — 09-27 에 둘을 틀리게 썼다 (*"체크포인트는 PHASE 3 에서만"* · *"재개 첫 thermo 줄의 압력이 원 로그와 맞아야 한다"* — 이 체크리스트 ⑤ 초판에도 같은 결함이 있었다).  지시문의 문장마다 덱 · 로그의 실제 행을 댈 수 있어야 한다.

### ★★ 08-26 ~ 09-18 의 판정 31건 — **정본은 원장이고, 여기엔 지도만 둔다**

이 파일은 08-25 이후 거의 갱신되지 않았다.  그 3.5주의 판정은 전부 `docs/reviews/claims.json`
의 `CL-59` ~ `CL-89` 에 **`live`** 로 있다.  ⛔ **여기에 그 서술을 복제하지 않는다** — 산문
복제는 규율 ③ 위반이고, **복제본이 낡아 현재형으로 읽히는 것**이 규율 ④ 가 경고한 사고이며
2026-09-18 에 실제로 났다.  아래는 *"그런 판정이 있다"* 는 것만 알리는 색인이다.

| 묶음 | CL | 한 줄 (읽으려면 원장으로) |
|---|---|---|
| **PTFE 전도격자 규약** | `CL-60` | **centerline = 본문 규약** (위 정정 블록) |
| **PTFE 기하 앵커** | `CL-66` `CL-67` | `PTFE_D 0.25 µm` 앵커됨 · **`PTFE_L 40 µm` 는 출처 없음** · 피브릴 끝점거리 실측 |
| **σ_SDCP 출처** | `CL-61` | 참고문헌 [35] 는 σ_SDCP 를 뒷받침 못 한다 (§CL-81 절에 반영됨) |
| **[36] 귀속** | `CL-62` | D13 펠릿 보정값은 [36] 의 값이 아니라 원고 저자 자체 측정 |
| **A14 SWCNT sheath** | `CL-63` | 어느 격자에서도 **미해상** ⇒ σ_e 이득 헤드라인 불가 |
| **복셀 σ 의 지위** | `CL-81` | `CONTACT_FREE` 가지 (§5 표 아래에 반영됨) |
| **closure 공동 스윕** | `CL-70` | **DIRECTION-ROBUST** (centerline 규약) |
| **격자 "하한" 주장** | `CL-72` | **철회** — §CL-41 절의 배너 참조 |
| **격자수렴 판정기** | `CL-74` | 끝에서 새고 있었다 → `all(뒤쪽 전부 tol 안)` 으로 수정 |
| **exact replay** | `CL-75` | 3/3 **바이트 동일** ⇒ `δ_num` 의 재실행 성분 = 0 |
| **RNG 상별 분리** | `CL-77` | `--add-rng-per-phase` 신설 — 조성 축을 morphology 교란에서 분리.  **Phase A 필수** |
| **침대 소실·재생성** | `CL-78` | 옛 침대는 **2026-08-25 윈도우 재설치로 소실** · 같은 설계점으로 재생성 |
| **플래튼 · 도달압력** | `CL-80` `CL-82` `CL-83` | 플래튼이 목표응력이 아니라 **운동학적으로** 멈춘다 · 도달압력↔침대 상태 분리 · 고정 Mach 0.03 에선 조성 무관 |
| **Phase A 침대** | `CL-85` | 네 침대(VGCF 1·2·3·4 wt%, PTFE 1) 고정 Mach 0.03 **완주** |
| **Phase A 사전등록** | `CL-71` `CL-79` | 초안은 자기 판정을 관측 못 함 → **96팔로 개정** · Codex R9 = RUN HOLD |
| **브리지** | `CL-87` `CL-88` | `bridge = 0` 은 CLI 에서 **'기본 1.2·vox'** 함정 ⇒ **0.24 µm 물리 고정** · 감도는 두 자릿수 둔감 |
| **Methods 원고** | `CL-86` | Codex 리뷰 = **SUBMISSION HOLD** |
| **감사 커버리지** | `CL-89` | 전수 감사가 **자기 커버리지를 못 재고 있었다** — 실측으로 고침 |
| **ML · 문헌** | `CL-64` `CL-65` `CL-68` `CL-69` | 길이척도 없는 탄성모델은 입경효과를 못 낸다 · `active_surface` 는 porosity 의 대수 항등식 · μ_pp 는 모듈러스 연화의 대체재가 아니다 · 로컬 LHS 30 건으로 `φ_c` 추정 불가 |
  (표의 '위 정정 블록' · '§CL-41 절의 배너' = 규칙 장 `.claude/rules/step3-voxel-sigma.md`)

그 뒤 09-12 ~ 09-17 은 `docs/reviews/` 가 정본이다: 어댑터 적대리뷰(`codex_*_phase_a_adapter_20260912`) ·
area round 3·4·5(`codex_*_area_round{3,4,5}_2026091{4,4,5}`) · `section6_audit_20260914` ·
`gap_audit_r3_{verdicts,repair}_20260917`.

⚠ **2026-08-12 시점의 트랙 3개** (그 뒤 상태 = 진행 기록):
1. **SR-01** — ⚠⚠⚠ **2026-08-13 적대 리뷰(Codex)로 이 트랙의 결론 대부분이 철회됐다.**
   원장 `docs/reviews/claims.json` 이 정본이고, 아래는 그 현재 상태의 요약이다.

   ★★ **인용 금지 목록** (전부 retired — 원고·SI·발표에 쓰지 말 것):
   (아래 문자열은 **등록부 본문**이다 — `claims.json` `quotation_ban` 의 산문 쌍둥이.  인용 금지)
   `+52.0 %` · `+5.6 %` · `+42.15 %` · `f_artifact = 0.147` · `14.7 % 인공물 / 85.3 % 물리` ·
   `0.0277 = 참값 천장` · `브래킷 [0.000574, 0.0277] 폭 48.2배` · `점 → 참값 [×0.112, ×5.41]` ·
   `σ_e 절대값 2.67~4.62배 과대` · `규약 민감도 ≈ 7.4 % × VGCF wt%` · `×35.79` (인용 금지) ·
   `직경-보존 σ 는 하한` · `1D 망 = 격자 의존의 근본 해법` · `실험의 3.6배`.

   ★ **지금 말할 수 있는 것** (CL-24 하향판 · CL-25~28):
   · **격자 미수렴 (유효)** — 같은 침대쌍·같은 규약, vox 만 0.4 → 0.3 → 0.25:
     σ_e 비 **1.4215 → 1.1621 → 1.0849** (철회 계열 +42.15 → +16.21 → **+8.49 %**, 감속하나 안 멈춤),
     σ_ion 비 **1.0742 → 0.9926 → 0.9908** (**부호 반전**).
     ⇒ 원고의 0.4 µm 헤드라인은 격자의 산물이다.  **새 헤드라인을 아직 못 쓴다.**

   (나머지 제약 문단 = 규칙 장 `.claude/rules/step3-voxel-sigma.md` · 전문 = `docs/claude_md_archive/tracks_20260812.md`)
2. **AM 하중분담 ②** — 위 DO-NOT 블록 · 규칙 장 `.claude/rules/mpm-calibration.md`.
3. **d_h 288 프로토콜 대등화** — ✅ 09-27 완주 · 규칙 장 `.claude/rules/se-curve-dh.md`.

## ★ 지식 내비게이션 — `wiki/` (2026-08-11 신설 · **2026-12-24 얼림**)

"X 가 뭐더라" 의 지도 21 쪽 (`wiki/index.md`).  08-11 뒤로 고치지 않아 낡은 '확신 높음' 이 지금 말로 읽혔다 → 쪽마다 '그때의 글' 표지를 달고, 결정에 쓰이는 여섯 쪽은 근거 지도의 줄로 이었다.
지금 상태 = `docs/NOW.md` · 값과 방법 = `docs/design_basis.md` · 논문 = litdb.  되살리기 = 쪽을 고치고 `updated` 를 그날로, 표지는 뗀다 (짝이 안 맞으면 규칙 Q 가 잡는다).
규칙 `wiki/SCHEMA.md` · 점검 `python3 wiki/tools/lint.py` · `explored` 필드는 **사람만** 바꾼다.

## ★ 작업 규율 3줄 (2026-08-11 — ponytail/superpowers 에서 채택, 우리 사고에 맞춤)

**① 코드 쓰기 전 사다리** (ponytail): 필요한가 → **이 리포에 이미 있나** → stdlib →
기존 의존 → 그래도 필요하면 최소.  ★2번이 우리 급소다 — 실사고: `status_for_value()`
를 새로 짜서 `_sigma_status()`(network_conductivity.py:74)를 중복하고 **NaN 처리를
빠뜨렸다**.  웹앱↔킷 두 파이프라인의 같은 결함이 따로 존재하는 것도 같은 뿌리.
**② 고치기 전에 재현 테스트 먼저** (superpowers TDD): 결함을 재현하는 selftest 를
**먼저** 추가하고 그 다음에 고친다.  실효 확인됨 — 스탬프 도장 경로 버그(6b),
importlib 간선 누락(8b), 제약 문단 절단이 전부 이 순서에서 잡혔다.
**③ 컨텍스트 예산**: 이 파일은 매 세션 전부 로드된다 (2026-12-24 정리 뒤 ≈ 91 kB — 그 전 210 kB · 125 kB 를 넘으면 규칙 Q 가 알린다).  닫힌 파생 이력은
`python3 scripts/context_budget.py --closed` 로 확인하고 `--extract` 로 docs/ 에
내린다 — **제약 문단은 원문 그대로 남기고, 하나라도 유실되면 도구가 거부한다.**
★ 손으로 옮긴 뒤에는 `--moved <옛 커밋>` 으로 **사라진 줄 0** 을 확인한다 (12-24).  이력 → `docs/claude_md_archive/` · 쉬는 트랙의 지킬 문단 → `.claude/rules/` (그 파일을 열면 저절로 뜬다).
⚠ 산문 요약(caveman 류)은 금지 — 우리 가치는 한정어("하한", "relative-only",
"DO NOT re-screen")에 있고 요약은 그것부터 깎는다.
★ 실측(2026-08-11, 세션 누적 2.34M tok): **CLAUDE.md 는 1.9 % 였다** — 그 뒤 파일이 커져 이 몫은 다시 잰다.
진짜 소비는 ⓐ Read 출력 32 %(그 중 PDF/이미지 9 건이 세션의 10 % — 텍스트 추출을
먼저 쓰고 그림이 필요할 때만 렌더) ⓑ **Bash 입력 19 %**(내 heredoc — 긴 파이썬은
scratchpad 파일로 쓰고 실행) ⓒ Bash 출력 17 %(`| tail`·Grep 로 잘라 받기).
독립 호출은 한 번에 묶는다 (이 세션 Bash 1,302 회 = 왕복 봉투 비용).
계기: `python3 scripts/context_meter.py` · 훅이 50 % 초과 시 자동 고지.
**④ 정본은 밖으로 강제되지 않으면 새어나간다** (2026-08-20 전수 감사에서 추가).  실증:
08-12 에 반증된 `~9.4 %` 가 **08-19 신규 문서에서 재주장**됐고, 독립 리뷰가 그것을 (역시
낡은) 정본에 대조해 **"일치" 로 통과**시켰다 — 대조 검증조차 정본 신선도에 종속된다.
⇒ 두 규칙이 상주한다: **`check_review_findings.py --ban-sweep`**(claims.json 의
`quotation_ban` 등록부로 CLAUDE.md·docs·wiki·webapp·덱생성기를 훑어 표지 없는 철회값을
오류로) · **`check_method_discipline.py` 규칙 J**(생산 엔트리포인트를 초소형 픽스처로
**실제로 돌려** manifest 가 complete 인지 단언 — `--help` 생존만 보던 규칙 H 의 실행판).
★ **수치를 철회하는 커밋은 같은 커밋에서 원장·파생 문서를 고친다.**  감사 원문 =
`docs/reviews/fable_audit_{code,docs}_20260820.md`, 등재 = `findings.json` FA-01~05.
⑤ **부분집합 필터로 훑으면 조용히 초록이 된다** (2026-08-25 A1, 원장 SELF-02~05).  ④ 의
pptx 사례와 **같은 부류인데 대상이 코드**다.  실증: 새 규칙 M(회계) 초판이 ⓐ payload 파일만
AST 로 훑어 **다른 모듈**이 등록한 `--temp-c`·`--ea-ion-ev` 를 못 보고 오히려 "파서에 없다"
고 거꾸로 보고했고 ⓑ 이름 조각 필터가 `--dilate-z`·`--k-carbon`·`--i0-a-m2` 를 후보에서
뺐다.  ⇒ **필터를 버리고 실물을 잡는다** — 파서를 실행해(`parse_args` 가로채기) 전 옵션을,
매니페스트는 키를 **전수**로 본다.  그렇게 하자 규약 밖에서 σ 침대를 바꾸던 축이 아홉 개
나왔다 (`--dilate-z` 로 z 를 늘려도 `input_digest` 는 **파일 내용만** 덮는다 · `--se` 를
**빠뜨리기만 해도** SE 구름이 합성된다 · `periodic_xy`·`plate_rule` 은 규약 해시엔 있는데
cross-dir 고정 검사는 안 지났다).  ⇒ 상주 규칙 셋: **규칙 M**(실물 파서 전 옵션 회계) ·
**매니페스트 전수 훑기**(분류 안 된 키는 **값이 같아도** HOLD) · **`SE_PROXY` 게이트**
(합성 침대로 σ 를 주장할 수 없다).  ★ 교훈 한 줄 — **"후보를 고르는 코드" 가 곧 사각지대다.**
★★ **스윕은 자기가 못 읽는 매체에서 조용히 초록이 된다** (2026-08-20 저녁, CDXIJ-9 잔여).
초판은 평문만 읽어 `docs/seminar/*.pptx` 두 덱의 **28건**을 놓쳤다 (그 중 4건은 **발표자
노트** = 아무도 안 열어 볼 자리).  CL-24 의 **철회 헤드라인 둘**이 표지 없이 슬라이드에
살아 있는데 스윕은 "누수 0" 을 냈다 — CDXIJ-4 와 **같은 false-green, 매체만 다르다**.
(이 문단 자신이 그 값을 **다시 적지 않는 이유**가 바로 그 규칙이다 — 실제로 초판은 적었다가
스윕에 걸렸다.  등록부를 볼 것: `claims.json` `quotation_ban`.)  ⇒ 세 가지가 상주:
zip 리더(`_ban_read_lines`) · **run 을 붙여 읽기**(pptx 는 한 낱말을 여러 `<a:t>` 로 쪼개므로
공백으로 이으면 `+52.` / `0 %` 가 검사를 통과한다) · **발표 순서로 읽기**(이름순이면 보고의
`#slide12` 가 화면의 12번째가 아니다).  ⚠ 고치다 잡은 것 하나 — 순서를 정규식 `r:id="…"` 로
읽으니 접두사가 다르게 직렬화된 장을 **조용히 빠뜨렸고 하필 그것이 배너**였다 = 덱이 검사를
숨길 수 있는 구멍.  네임스페이스 정규명 파싱 + 고아 파트 강제 검사로 fail-closed.
★★ **검사기가 수동이면 없는 것과 같다** — 위 세 검사기 + 원장 매칭기를 `.github/workflows/
discipline.yml` 이 push/PR 마다 돌린다 (GPU·솔브 없음, 수 분).  ⚠ `fetch-depth: 0` 필수
(검사기가 SHA 실재를 본다).
★★ **커밋 전에는 `bash scripts/check_all.sh`** — `--selftest` 는 **검사기가 맞나**를 보고,
인자 없는 실행은 **리포가 맞나**를 본다.  둘은 서로를 대신하지 않는다.  같은 실수를 두 번
했다 (CLAUDE.md 에 철회값 인용 · `claims.json` 에 유효하지 않은 `kind`) — 둘 다 selftest 는
초록이었고 CI 가 60 초 뒤 빨간불을 냈다.  ⚠ 두 번째는 러너의 fail-closed 게이트라 **사용자의
GPU 런을 막았다** (규율 검사는 런 시작 **전에** 걸린다) — 원장 오타 하나가 계산을 세운다.  ⚠ **이력 산출물을 죽이지 않는 법**: 원본은 한 장도 안 건드리고
**배너를 1번 장으로 앞에 끼운다** — "발표된 그대로" 와 "열면 철회가 보인다" 가 둘 다 선다.

**⑥ 원문을 보지 않은 서지는 채우지 않는다** (2026-09-25, 원장 `SELF-51` · `CL-90`).  실사고: 04-29 코드 주석에 원문 확인 없이
들어간 *"Wang 2020, J. Power Sources 470"* 이 NCM 경도 · NCM 영률 140 GPa · LPSCl 영률 24 GPa **세 값의 출처**로 퍼졌고, 원고 SI
표에서는 **제목까지 지어 붙은 채** 공저자 검토에서 *"검색해도 안 나온다"* 로 발견됐다 (반박 대응 노트 · 논문 초고 · 웹앱 툴팁에도
있었다).  ⚠ 같은 날 나는 같은 표의 다른 `Ref.` (Cronau 2021 → 3.0 mS/cm) 도 *"원문에 그 값이 없다"* 고 적었는데 **그것도 틀렸다**
(철회 — `CL-91`) — 정본 카드가 **본문만** 읽었고, 값은 **SI 그림 S2c** (µC-Li₆PS₅Cl 펠릿, 고적층압 평탄) 에 있었다.  틀린 것은 값이
아니라 *"단결정"* 라벨이었다.  ⇒ 서지·수치는 **원문 PDF (SI 포함) 로 확인한 litdb 정본 카드**에서만 가져오고, *"원문에 없다"* 는
판정은 **SI 까지 본 뒤에만** 쓴다.  카드가 없으면 제목 · 권호 · 값을 채우지 말고 `[미확인]` 으로 둔다.  검색 요약·기억으로 만든 서지를
원고 · 표 · 반박 노트 · 웹앱 문구에 넣지 않는다.  지어진 인용이 드러나면 `claims.json` `quotation_ban` 에 올려 스윕이 막게 한다 —
**쟀지만 다른 양인 인용** (펠릿값을 *"단결정"* 으로) 도 같다 (`CL-91`).

**⑦ 새 규칙은 짧게, 지키게 하는 건 코드로** (1저자 11-24): 두 번 넘게 지적받은 것만 한두 줄로 적고, 가능하면 검사 도구 (게이트 단계 · lint) 로 막는다 — 산문 규칙만 늘리지 않는다 (④ ⑤ 와 같은 꼴).

## ★★★ DEM ↔ MPM Complementary Simulation Frame (FINALIZED 2026-06-07) ★★★

This is the controlling epistemology for all compaction/transport work.
Do NOT calibrate one model to the other — calibrate each INDEPENDENTLY to
experiment, then compare.  Agreement = cross-validation; disagreement =
quantified model limit (information, not failure).

**[1] MPM (true plasticity reference — J2, volume-preserving flow, Taichi GPU)**
Role: experimental-anchored *true plastic* compaction reference.
Calibration anchors (experiment, NOT DEM):
  • pure-SE porosity ≈ 10% @ 300 MPa  (~~Minnmann et al., LPSCl cold-press~~)
    ⛔ **출처 철회 2026-10-03 (원장 `CL-94` · hold · 인용 금지)** — Minnmann 2021 (본문 + SI) 에 순수 SE 기공값도
    300 MPa 도 없다 (380 MPa 복합 양극 7.6–17 %, 평균 14 % 뿐).  카드 계보상 이 10 % 는 **우리 MPM 보정 수렴값**이다
    ⇒ 이 줄은 **외부 앵커가 아니다 · 출처 [미확인]**.  값 · 보정 결과 (σ_y 0.30 · 0.15) 는 그대로 — 바뀌는 것은
    "실험 앵커" 라는 지위다.  아래 2D · 3D MPM 절의 같은 인용 (표지 `CL-94`) 도 같다.
  • SEM-like core-preserved + boundary-flattening morphology  (qualitative)
  • σ_y in literature range 0.05–0.30 GPa  (LPSCl single-crystal → granular) ⚠ [미확인 · 카드 없음 · `SELF-160` 11-10 1저자 Q3] — 이 범위는 출처가 없다.  우리 `--sigma-y` 는 Hencky 편차 변형 문턱 (응력 = fixed-corotated) 이라 문헌 항복과 그대로 견주지 않는다: σ_y 0.30 이면 연화 재료 (E 1.53 · ν 0.49) 일축 압축 0.318 · 인장 0.454 GPa · 실제 강성 (E 22.06 · ν 0.36) 0.363 · 0.372 GPa (`docs/reviews/dem_redesign_direction_20261109/memo_v3_1.md` 부록 A).  견줄 원문 카드 = `litdb-canon:lee2025_heckel_argyrodite_powder_densification_nanoindentation` (나노압입 경도 1.41 GPa · Heckel 항복압) · 환산 규칙은 결과 전에 등록한다.
Production calibration (2D): E_eff = 1.53 GPa, σ_y = 0.15 GPa.  Pure-SE
yielded ≈ 86%, plastic-dominant pattern matches SEM (vis_zoom ④).
Outputs MPM uniquely provides: particle shape change, accumulated plastic
strain, stress field, volume-preserving flow into voids, compaction
mechanism visualization.
LIMITS: MPM is a continuum — NO explicit contact network → cannot give the
**contact-network** transport σ (Holm 협착 per contact).  2D ≠ 3D in absolute
scale.  Single-anchor calibration → multi-pressure / springback validation pending.
★ 정정 2026-08-11 (사용자 지적): 옛 문장은 "cannot give transport σ" 였는데 **틀렸다** —
  STEP3 (`scripts/voxel_conductivity.py` / `step3_sigma.py`) 가 MPM 상(phase) 격자 위에서
  유한체적 ∇·(σ∇φ)=0 을 풀어 **σ_ion·σ_e·k_thermal 을 낸다** (그 파일 docstring 자신이
  "gives the MPM a TRANSPORT readout (it had only mechanics)" 라고 적고 있다).
  ⇒ 못 내는 것은 **접촉망 방식의 σ** 이지 σ 자체가 아니다.  §5 표 참조.

**[2] DEM (hooke/hysteresis, no explicit plasticity)**
Role: macroscopic compaction + contact-network transport solver.
DEM has NO plasticity by construction (particles are eternal rigid spheres).
The 18× softening (E_SE bulk 24 → effective 1.35 GPa) lumps the missing
granular mechanisms (rearrangement, GB sliding, micro-fracture) into an
effective elastic modulus so that macroscopic porosity matches experiment.
Stage-E Physics (Tabor + volume contact-area re-derivation) is a 2nd
post-correction for plastic *contact area* — but particle shape itself is
NEVER deformed.
Calibration anchors (experiment): porosity @ 300 MPa + pure-SE Cronau
overlap 11–12%.

**[3] Macroscopic cross-validation = Heckel + porosity-vs-AM% (dip)**
Both DEM and MPM checked against universal compaction physics:
  • Heckel linearity ln(1/(1-D)) = K·P + A
    - DEM (pure-SE, E=1.35, 4 pressures): R² = 0.965, P_y = 138 MPa,
      σ_y_eff = 46 MPa  (6.5× softer than LPSCl single crystal 300 MPa —
      consistent with granular softening lumping)
    - MPM Heckel sweep pending (planned: same 4 pressures)
  • Furnas dip (porosity vs AM%):
    - DEM/v4 shows dip at AM ~75–85 wt% (Bouvard/McGeary geometric packing)
    - MPM RCP-like sweep (E=24, σ_y=0.3) reproduces dip — confirms it is
      a GEOMETRIC packing effect, independent of plasticity model
    - MPM true-plastic sweep: dip survives partially (P:S=7:3, AM 70-80%)
      with attenuation at high pressure → consistent with "plastic flow
      partially erases packing dip" but doesn't eliminate it
NOTE: Experimental multi-pressure Heckel for LPSCl powder is the missing
direct validation; literature data could close this loop.

**[4] Epistemology — DO NOT cross-fit DEM and MPM**
Each model is calibrated to EXPERIMENT independently.  If results converge:
cross-validation evidence.  If they diverge: quantified DEM-elastic-softening
limit, or quantified MPM-continuum-approximation limit — both are
publishable findings, NOT failures.  Forcing DEM↔MPM agreement (e.g.
tuning MPM σ_y to match DEM Heckel-derived σ_y_eff) is circular.

**[5] Division of labor (complementary, both required)**
DEM unique:
  • Explicit particle contact network → **접촉망 방식** ionic/electronic/thermal σ
    (Kirchhoff solver, Holm constriction, Stage-E)
    ★ 2026-08-11: σ 자체는 MPM 도 낸다 (STEP3 복셀 FV).  DEM 고유는 **접촉 단위의**
      협착 저항 — 접촉당 A(δ), 파괴 시 접촉 소실, Stage-E 소성면적 보정이 걸리는 자리.
  • Percolation, coverage, force chains, fracture (Auerbach)
  • Coverage of AM by SE (Stage-E shape-corrected)
MPM unique:
  • True plastic particle shape change
  • Volume-preserving void-fill flow
  • Spatial accumulated plastic strain / stress fields
  • Heckel σ_y_eff at the granular-medium scale
Both:
  • Macroscopic porosity vs (P, composition, P:S, AM%)
  • Heckel linearity & P_y
  (★ Furnas dip = DEM-only per CORRECTION 2, 2026-06-10 — resolved-grain plastic
   MPM CANNOT reproduce it at any calibration; belongs to the DEM-unique list above.)
→ DEM = TRANSPORT.  MPM = MECHANICS.  Both required; neither replaces
the other; their agreement quantifies model trust.

★★ 정정·정밀화 2026-08-11 — **σ 를 내는 솔버는 둘이다** (사용자 지적으로 발견) ★★
위 한 줄("DEM = TRANSPORT")은 6월 시점 서술이고 STEP3 도입 후로는 **과하게 단순**하다.

| | `scripts/network_conductivity.py` | `scripts/voxel_conductivity.py` · `step3_sigma.py` (STEP3) |
|---|---|---|
| 이산화 | DEM 구의 **접촉망** (접촉당 Holm 협착) | MPM **복셀 격자** (유한체적 ∇·(σ∇φ)=0) |
| 입력 | LIGGGHTS 덤프 | MPM phase grid |
| 채널 | ionic · electronic · thermal | ionic · electronic · thermal |
| 실행 위치 | **웹앱 파이프라인** | **MPM 킷** (`run_mpm.sh`) |

⇒ 정확한 문장: MPM 은 **접촉망이 없어 Holm-협착 기반 σ 를 못 낸다**.  그러나 복셀 FV 로
  **두 번째 σ** 를 낸다.
⛔ **정정 2026-09-08 (CL-81) — 옛 표기 "독립적인 두 번째 σ · 다른 이산화의 독립 측정 ·
  frame[4] 교차검증의 상대" 는 철회한다.**  복셀 FV 는 대등한 독립 측정이 **아니라**
  접촉망이 스스로 `CONTACT_FREE — upper bound, ideal contact limit` 이라 부르는 **가지 위에
  있다** (아래 §CL-81 절).  ⇒ 두 σ_ion 의 일치를 교차검증으로 인용하지 말 것.
  (2026-09-09 전수 감사 P0 — 이 문단이 다섯 줄 아래 CL-81 절과 정면 충돌한 채 표지 없이 있었다.)
⚠ 둘은 **다른 파이프라인**이다 — 웹앱은 STEP3 를 부르지 않고, 킷의 run_mpm.sh 가 부른다.
  그래서 웹앱 코드리뷰(Codex RC5 등)의 수정은 STEP3 에 자동 적용되지 않는다 — 실제로
  2026-08-11 에 thermal 무음-결손 결함이 **양쪽에 따로** 있어 각각 고쳤다.

★★★ **정밀화 2026-09-08 (CL-81) — 복셀 σ 는 접촉망의 `CONTACT_FREE` 가지 위에 있다.**
  정본 `docs/voxel_contact_free_gap.md`.  접촉망은 접촉마다 **Holm `R = 1/(2σa)`** 를 직렬로
  넣고 그것을 뺀 가지를 코드가 스스로 **`CONTACT_FREE — upper bound, ideal contact limit`**
  이라 부른다.  복셀 FV 는 면을 **harmonic mean** 으로만 잇는다 ⇒ SE 셀↔SE 셀 = 3.0 mS/cm,
  **계면 저항 항이 정확히 0** 이다.  ~~먹이는 σ 도 grain-interior 가정값 3.0 mS/cm 다 (펠릿 아님)~~
  ⛔ 정정 2026-09-25 밤 (원장 `SELF-51` · `CL-91`) — **먹이는 3.0 은 펠릿값이다**: Cronau 2021 **SI 그림 S2c** 의 µC-Li₆PS₅Cl
  펠릿, 적층압 ≥146 MPa 평탄 2.88–3.46 mS/cm (판독) 의 하단.  옛 *"단결정"* 라벨은 거짓이었고 (철회), 같은 날 오후의 *"Cronau 2021
  원문에 3.0 없음 · Br 만 측정"* 도 본문만 읽은 거짓 음성이었다 (철회).  ⇒ 순수 SE 펠릿 수준의 입계 저항은 입력 σ 안에 **이미 있고**,
  펠릿의 잔류기공 벌점은 STEP3 의 명시 기공과 **부분 이중계상**될 수 있다 (반대 방향 · 크기 미상 — SI 에 밀도 없음).  아래의
  *"CONTACT_FREE 상한"* 은 입력 펠릿에 없는 **복합체 접촉 저항**에 대한 서술로 한정하고, 기공 이중계상이 정량될 때까지 **엄밀한
  상한**이라 부르지 않는다 (⬜ 재해석 = 저자 결정).
  ★ 크기는 **이미 저장돼 있었다** — `case_master.csv` 의 `R_brug_over_full`(= σ_cf/σ_full,
  이온 채널) **n=157 중앙값 4.04×(Hertz) · 6.69×(소성면적), 범위 2.3~13.6×**.
  ⛔ **철회 2026-09-13 (L2 판정 `SELF-24`·`L2-07`)** — 옛 문장 *"문헌 삼각측량: kim2025 EIS 의
  GB-only 3.75× 가 우리 4.04 와 8 % 안에서 만난다"* 는 **인용 금지**.  `R_brug_over_full` 은
  **CONTACT_FREE/FULL** 이고 CF 는 **같은 접촉망의 bulk-only 가지**이므로 그 배수는 **그 접촉
  모델·그래프 내부의 민감도**이지 실험 대비 오차가 아니다 (Codex 반례: 같은 4구에서
  CF/FULL 3.6477 인데 Bruggeman/FULL 0.2771 — 하나는 1보다 크고 하나는 작다).
  ⚠ 그 배수를 **하나의 보정 배수로 다른 MPM/voxel 솔버에 이식할 수 없다**.
  ★ **무너지지 않은 것**: 복셀 FV 가 CF 가지 위에 있고 Holm 항이 정확히 0 이라는 **구조적
  결론**은 그대로다 — L2 판정이 CF = bulk-only 임을 오히려 확인했다.
  ⚠ 배수 4.04/6.69 자체는 **재계산되지 않았다** (Codex 에 실코퍼스 원자료가 없다).
  ⚠ **결손이 둘이고 처방이 다르다**: 기하 협착은 격자를 조이면 좋아지지만, **본질적 계면 저항은
  항 자체가 없어 h→0 극한에서도 0** 이다 — *"더 조이면 되지 않나"* 가 답이 아니다.
  ⚠ **상대비교도 자동으로 안전하지 않다** — 그 배수가 코퍼스에서 **6배 산포**한다 (침대 구조에
  걸린다; 플래튼 Mach 편향처럼 모든 팔에 같은 크기로 걸리는 부류가 **아니다**).
  ⛔ **인용 규약**: STEP3 σ_ion **절대값**을 실험 옆에 적을 때 *"협착 미포함 = CONTACT_FREE 상한"*
  을 함께 적는다.  σ_ion 상대비교에 *"공통모드 상쇄"* 를 근거 없이 쓰지 않는다.
  ⚠ 12-24: 실험 옆에서는 '상한' 이라는 낱말을 쓰지 않는다 — *'접촉 저항을 넣지 않은 값'* 이라 적는다 (입력 3.0 이 이미 펠릿값이라 실험보다 낮게도 나올 수 있다 · 위 09-25 정정 · 근거 지도 T2).
  ★ **상별 비대칭**: VGCF 100 은 [분말 83 ↔ 단섬유 1e4] **밴드의 낮은 끝**이라 융합 결손을
  σ 로 lumping 한 것이 정합적이다(CL-47 (ii)).  **SDCP 250 은 그 밴드가 없다**(CL-61) — [35] 의
  유일한 값이 **접촉저항 없는** 캐스팅 필름인데 그조차 10 S/cm 다 ⇒ 융합 결손이 **보상 없이**
  얹힌다.  (값의 지위는 `Assumed (저자 지정)` 그대로 — 다투지 않는다.)
  ★ **SDCP 는 새로 돌릴 것이 없다**: `sdcp_inert_prereg_20260903`(σ_SDCP=0 팔) 과 closure 3×3 의
  `C₂` 축(→2.5 = ×1/100)이 이미 등록돼 있고, 문헌의 10 S/cm 가 **그 범위 안**이다.
  ⬜ **미실행 1순위 = 복셀 ÷ 접촉망 대조** — ⚠⚠ **공짜가 아니다** (초판의 *"GPU 불요"* 는 같은 날
  CL-81 이 스스로 철회했다).  두 이산화가 **같은 침대·같은 첨가제 상태**로 있는 쌍이 리포에
  **없다**: 복셀 σ_ion 은 SBE/DBE 첨가제 팔뿐(`ion8_*`)이고 접촉망 σ_ion 의 DEM 침대는 첨가제
  **이전**이다.  PTFE·SDCP 가 이온 절연이라 섞으면 그 차이가 협착 결손과 **교란**된다 ⇒
  (a) 코퍼스에 DEM 케이스가 있는 침대에서 **첨가제 없는 STEP3 σ_ion 1 솔브** 또는 (b) PTFE
  이온-차단 스윕으로 **경계 짓기**.  ★ 크기 추정 4.04×/6.69× 는 접촉망 **안**의 비라 무영향.
  ⚠ Phase A(σ_e, `--no-ion`)는 무관하다 — `SE(6)` 기본 0.0 · `sid 9` 고정 0 ⇒ SE–SE 면에 전자
  전류가 없다.  ⛔ 그 면제를 **이온 축으로 옮기지 말 것**.
  ⚠ 그 대조를 할 때 (원장 `RINT-09` · `RINT-06` 열림): FULL ≤ vox ≤ CF 는 불변식 아님 · 고정 브리지에서는 계면이 브리지 공 표면에 놓여 격자를 조여도 *"미수렴하거나 잘못된 형상 · 면적으로 수렴할 수 있음"* (`docs/reviews/contact_resistance_pipeline_draft_v2_20261006.md` 의 vox 사다리 절).
  ★ **10-02 ① 계면 저항 항 = 기구 구현 (기본 OFF · 비트 동일 · `step3_sigma --selftest-rint`)** —
  `solve_sigma_z(rint=, pid=)` 가 다른 sid (또는 같은 sid · 다른 입자 번호) 면에 r [Ω·cm²] 를 직렬로
  넣는다 · 조립 = 진단 같은 배율 · 매니페스트 `interface_*` (`record` 축 · p2 보존 · 채택 시 p3) ·
  정본 `docs/voxel_contact_free_gap.md` §8.  6 단계 (① 상 경계 → ② VGCF 번호 → ③ SE 번호 → ④ 입력 σ
  내부값 규약 → ⑤ 위 대조 → ⑥ 웹앱) · Codex 는 ⑥ 뒤 한 번.  ⚠ **값 인용 단계 아님** — r 를 켜면 입력
  σ 규약(펠릿값)이 바뀐다 (④).
  (위의 *'Codex 는 ⑥ 뒤 한 번'* 은 10-03 에 ② 설계 **전에** 한 번 으로 바뀌었다 · 10-03 → 10-28 의 검토 · 고침 이력 = `docs/claude_md_archive/rint_interface_20261028.md` · Rint ② = 12-06 닫힘 · AM–AM 막 (①′) 은 기구만 · 기본 끔 · 정량 채택 · 생산 HOLD)

---

## Viewing figures / PDFs on this WSL machine

WSL paths (`/home/yonghoon/...`) cannot be opened directly with
`explorer.exe`.  Always **copy the file to the Windows Downloads
folder first**, then launch explorer from there.

**Path:** `/mnt/c/Users/안용훈/Downloads/`
(Windows: `C:\Users\안용훈\Downloads\`)

⚠ **PC 가 둘이다** (2026-09-27 — 이 경로로 scp 가 *"No such file or directory"* 로 실패했다):
`yonghoon71@DESKTOP-IK8J81H` 의 WSL 에서는 **`/mnt/c/Users/Administrator/Downloads/`** 다.  프롬프트의 사용자@기계를 보고 고른다.
ibb 는 WSL 에 `ibb` 접속 별칭이 **없다** — `scp -P <포트> 사용자@<주소>:…` 로 쓴다 (주소는 사용자가 준다 · 리포에 적지 않는다).

### Single file

```bash
DL="/mnt/c/Users/안용훈/Downloads"
cp <path/to/file.png> "$DL/" && explorer.exe "$(wslpath -w "$DL/<file.png>")"
```

### Multiple files (open Downloads folder once)

```bash
DL="/mnt/c/Users/안용훈/Downloads"
cp docs/figures/<glob>.png "$DL/" && explorer.exe "$(wslpath -w "$DL")"
```

### Concrete example (the brittle z-distribution plots)

```bash
DL="/mnt/c/Users/안용훈/Downloads"
cp docs/figures/brittle_z_*.png "$DL/" && explorer.exe "$(wslpath -w "$DL")"
```

This convention applies to PNGs, PDFs, STL files, and any other output
the user wants to view through Windows.  When suggesting view commands,
always use this `cp … "$DL/"` pattern — never call `explorer.exe` on a
raw `/home/...` WSL path because Windows can't resolve it.

---

## ★ litdb 정본(단일 서랍) 규칙 (2026-07-16) ★

(이 절은 카드를 **넣는** 규칙이다.  카드로 **생각하는** 규칙은 맨 위 절 · 스킬 `litdb-first`.)

논문 카드(litdb digest)의 정본은 **`origin/claude/friendly-meitner-lldvar` 브랜치의
`litdb/`** 하나뿐이다 — 어느 세션(공책)에서 일하든 새 카드는 거기에만 넣는다
(사용자 데스크탑 워처도 동일; litdb 한정 해당 브랜치 커밋/푸시 상시 승인 2026-07-16).
- 이 브랜치(stoic-knuth)의 `litdb/`는 **2026-07-16자 동결 스냅샷** — 참조는 가능,
  추가/수정 금지.  기존 63장은 정본으로 이관 완료.
- 중복 사례(교훈): ECER-D-26-00097 리뷰를 두 세션이 각자 digest — 정본은
  `fan2026_sulfide_assb_stability_review_ECERD2600097.md`, 이 브랜치의
  `li2026_sulfide_stability_review_ecer.md`는 동결 사본.  **카드 만들기 전 정본
  INDEX 먼저 확인.**
- ★★ **중복 확인은 INDEX 로 하지 마라 — 인덱스가 하나가 아니다** (2026-09-03 실측 사고).
  정본 `litdb/` 에는 인덱스가 **셋**이다: `INDEX.md`(argyrodite SE 축 전용) ·
  **`INDEX_DEM.md`**(DEM·건식전극 축) · `INDEX_DEM_snapshot_2026-07-16.md`(동결).
  내가 `INDEX.md` 만 DOI grep 하고 *"없다"* 고 판정해 **이미 526줄 2판까지 있던 카드**
  (`kang2025_bollard_anchored_binder_dry_electrode`, digested 2026-08-29)를 새 카드로
  만들 뻔했다 — ECER 사고와 **같은 구조, 원인만 다르다**(그때는 세션이 갈렸고 이번엔
  검색 범위가 갈렸다).
  ⇒ **유일하게 안전한 확인은 파일 목록 자체를 보는 것**이다:
  ```
  git fetch origin claude/friendly-meitner-lldvar
  git ls-tree FETCH_HEAD litdb/papers/ --name-only          # 전수
  git grep -i '<DOI 또는 제목 낱말>' FETCH_HEAD -- litdb/    # 인덱스 무관
  ```
  ⚠ 에이전트에게 중복 판정을 맡길 때도 **"INDEX 를 보라" 가 아니라 "papers/ 를 보라"** 로
  지시한다.  (이번엔 에이전트가 스스로 `INDEX_DEM.md` 를 찾아내 보강으로 처리했다 —
  판정 근거를 보고하게 시킨 것이 값을 했다.)
- 방법: `git fetch origin claude/friendly-meitner-lldvar` → `git worktree add
  ../litdb-canon origin/claude/friendly-meitner-lldvar -b tmp-litdb` → 카드 추가
  → 그 브랜치로 커밋/푸시 → worktree 제거.  코드/문서 등 litdb 외 파일은 여전히
  이 브랜치에만.
- ★ **논문 찾는 순서 (1저자 11-24)**: 최근 2 년 발견을 먼저 검색하고, 기본 (고전) 논문은 그 뒤에 찾는다 — 본 세션 · 서브 세션 · 논문 에이전트 · 문헌 조사 조수 모두.
- ★ **논문 에이전트 추론 강도 (1저자 11-26)**: 기본 xhigh (`.claude/agents/litdb-curator.md` 머리 `effort: xhigh`) · 앵커 논문 (우리 판정 · 등록 값이 직접 기대는 논문) = max (부를 때 effort 를 max 로) · 11-29 (일) 18 시 비교 시험 (같은 한 편을 xhigh · max 로 한 번씩 → 독립 대조) 뒤 다시 본다 → ✅ 시험 (블라인드 두 팔 · 독립 대조) = 뜻 바뀌는 오류 0 대 0 · max 가 크롭 · 가정 표지 더 · 시간 약 2 배 → 1저자 11-29 밤 *"권고대로"* = 기본 xhigh 그대로 · 앵커 max.

---

## 랩 AI 워크플로 규약 (2026-07-16)

`docs/lab_ai_workflow_conventions.md` — 랩 내부 공유 deck digest.  그림 요청 시
**기존 figure format(축·boundary·font·size) 재현 + svg/png/csv 동시 산출**(opju는
사용자 로컬 Origin), 원고는 **figure 단위** 작성·모든 패널 논의·관찰→기전 연결,
reference는 로컬 PDF+형식예시 기반(링크만으로 금지), 웹검색 시 참고문헌 list-up
동봉, SEM binary-map 정량화·dQ/dV 후처리 즉시 지원.  산출 후 기호/첨자 자체 검수.

## ★ 이종기술 논지 정본 (1저자 비준 2026-10-05 · *"중간에 이게 흔들리면 전체가 흔들려버리니까"*) — `docs/hetero_thesis.md`

**논문 · 보고 · 믹서 설계에서 코팅 · 분산을 말하기 전에 그 문서를 본다.**  비준 블록 (고정 문장 · 하지 않는 말 · 예측 P1–P3) = 표지 `THESIS:BEGIN ratified=…` 사이 — 웹앱 `/hetero` 가 그 블록을 **읽어** 띄운다 (베끼지 않는다 · `webapp/test_hetero_transcript_page.py` ⑨–⑬).  바꾸려면 저자 비준.
원리 (§2) = 면적당 ΔW = 2(√γ_A − √γ_S)² ≥ 0 × 크기 (쌍 Bo ∝ W·R\*/(ρ·R³)) — 같은 γ 면 SE–SE 가 AM_P–AM_P 의 ≈194 배 · SE→AM 부착이 SE–SE 의 1.8 배 ⇒ 비코팅에서 SE–SE 응집이 남으려면 **γ_A/γ_S < 0.31** [산술 · 어림] — 그 비는 모른다 (§2-8 판가름 수).
⚠ 모델 ↔ 논지 어긋남 (§3) · 결정 D1–D6 (§4 · ✅ 1저자 10-14 권고대로 · D2 = 기하평균 결합 규칙 구현 · D3 = SE–SE 점착 유동성 실측 앵커 설계 초안 `docs/reviews/mixer_d3_se_flowability_anchor_design_20261015.md` · 결과 0 건 · ✅ 1저자 10-15 Q1–Q12 권고대로 → ⬜ Codex 첫 검토 (설계 + 결정 · Q9) → 10-21 사전 공격 리뷰 = 설계 보장 14 중 깨짐 8 · 조건부 5 · 선례 위험 1 (요청서 초안 `docs/reviews/codex_mixer_d3_design_request_20261021.md` §2-3) → ✅ 1저자 10-21 *"고친뒤 보내자"* = 설계 v2 (새 파일) 에서 고친 뒤 독립 재공격 → 발송 (D3 문서 숫자 gen1 = `MXD2-07` 도 v2 에서)) · 배경 문헌 reference 화 = 10/21 자료 뒤 (§6 · 검색 낱말뿐 — 아직 인용 아님).

## ★ 보고자료 작성 원칙 (2026-10-02 피드백 음성 337 · 1저자 10-05 "앞으로 보고자료 만들 때 원칙") — 정본 `docs/report_making_principles.md`

**그림 · 덱 · 보고서를 만들기 전에 그 문서를 본다.**  요지 (발표 · 논문 · 포스터 · 과제 발표 공통):
그림 위 짧은 설명 + 아래 그림 · 빈 곳 없이 좌우 조화 (비울 거면 다 비움) · 패널 그래프 크기 · 붙이는 배율 통일 ·
범례 · 주석은 그림 밖 (편집 가능한 원본) · 눈금 7–8 개는 많다 · "0.0" → "0" · **그래프 테두리 = 네 변** (1저자 12-28 · 그 전 11-03 규칙 '위 · 오른쪽 없음' 은 끝남) · AI 가 지은 축 이름 · 기호는 우리 정의로 · 데이터 상식 검사 (AM fraction 0 같은 값) ·
한글 맑은 고딕 · **Origin 기본 세팅 = 0.7 · 눈금 28 · 축 제목 34 · Arial · 축과 선 2 pt · 격자선 없음 · 배경 투명** (1저자 12-28 세팅 파일 · 그 전 받아쓰기 판독 'Aptos · 12 × 9 cm' 를 대신함) ·
최상급 · 디커플링 안 한 기전 단정 금지 (데이터가 말하는 현상만) · 약어 첫 정의 · "3:7" 붙여 쓰기 · 천 단위 콤마 금지 (지수) · 개조식 끝 · 표 언어 통일 ·
발표 자료는 워드 파일이 아니다 (넘치면 페이지 추가) · 마감을 지키고 못 지키면 미리 말한다.
⚠ 지금 덱 생성기의 한글 = KoPubWorld돋움체 (이전 지정) ↔ 피드백 = 맑은 고딕 — **⬜ 1저자 결정** · 생성기 반영은 비준 뒤. → ✅ 주간보고 = 맑은 고딕 (1저자 12-08 · `docs/weekly_report/README.md` 참고 절 · 다른 덱은 그대로 열린 결정).
**주관적 결과물 기준표 (1저자 11-24)**: 그림 · 덱 · 영상 · 원고 문장 · 웹 화면을 드릴 때 항목별 10 점 기준표를 같이 드린다 (예: 그림 = 원칙 준수 · 가독성 · 정확성 · 출처 / 영상 = 대본 · 화면 · 목소리 · 정확성 / 원고 = 논지 · 시제 · 출처 · 영어) — 1저자는 '별로' 대신 점수 · 번호 ('화면 4 점 · 16 번 장면 글자 많음') 로 답한다 · 숫자 결과물 (런 판독 · 판정) 에는 쓰지 않는다 (등록 판정 규칙이 이미 있다).
**화면 결과물은 렌더해서 본다 (1저자 11-24)**: 그림 · 덱 · 웹 페이지 · 영상은 코드 시험 통과만으로 '됐다' 하지 않는다 — 영상 = 0.5–1 초 간격 장면 전체 · 웹 = 데스크톱 · 폰 폭 캡처 · 덱 = 장마다 렌더 · 무엇으로 봤는지 보고에 적는다.

## ★ 논문 · 그림 · 발표 작성 원칙 — 교수님 어록 (1저자 11-16 · *"claude.md에 있어도 되는 말들"*) — 원문 `docs/professor_writing_guidance_20261116.md`

**원고 · SI · 그림 · 발표 자료를 만들기 전에 원문을 본다.** 요지 (원문이 앞선다):
- **시제** — 실험 · 모델링 · 분석 행위 = 과거 · 관찰 · 측정 결과 = 과거 (그림을 직접 가리키면 현재: *"XRD patterns in Fig. 1 show"*) · 모델링 결과 = 현재 · 그림 자체 기술 = 현재 · 알려진 일반 현상 · 이론 = 현재 · 결과에서 나온 시사점 · 결론 = 현재 · **초록 = 현재형**.
- **변수는 항상 italic** · 정의를 정확하게 (말로 넘어간 것도 논문에서는 정확히) · 측정 · 계산은 원리부터 알고 (XRD 예).
- **초록 우선** — 그림 셋의 줄거리 → 초록 → 본문. 그림 셋과 캡션만 봐도 이야기가 읽혀야 한다 · 갖고 있는 데이터 때려박기 금지 · 최종 핵심 결과가 나와야 한다 · 제목 = 해결하려는 문제가 직관적으로 · 큰 그림을 잃지 않기.
- **Figure 1 = 논문의 concept** (심심하면 안 된다) · 설명이 필요한 곳은 scheme · 이해가 안 되면 종이에 scheme 을 그려 본다.
- **그림** — 글씨 크게 20–24 pt (Origin 포함) · inset 숫자가 읽히게 (가독성이 가장 중요) · 축에 'x' 표시 금지 · deviation (오차) 넣기 · 잘 나온 논문 benchmarking.  (위 보고자료 원칙의 랩 Origin 기본값 34 / 28 × size factor 0.7 ≈ 24 / 20 pt = 같은 범위로 보인다 — 추정 · 내 산술 · 랩 템플릿 대조 전.)
- **Graphical abstract** — 일반론 금지 · 이 논문의 출발점에 초점 · 효과보다 핵심 메시지 · 독창적 아이디어 · 글자 최소 · 1–2 초에 눈에 들어오게 · 그림만 보고 제목이 유추되게.
- **빈칸 남기지 않기** — title page · reference · 기기 조건 (논문 참고해 미리) 을 채워 두고 계속 들여다본다.
- **technique ↔ science 를 확실히 구분** (오진단 조심 · 스크리닝 때 주의) · 이야기 · 판단 근거는 과학적 지식으로 · 목적에 맞는 DOE (틀에 박힌 것 말고).
- **영어** — 문장마다 이게 최선인지 · 미숙한 영어로 초안을 내지 않는다 · peer review 를 받는다 · 연구세미나 자료도 영어로.
- **Claude 몫** — *"적당하네"* 로 끝내지 말고 빈틈을 스스로 찾아 품질을 올린다.

---

## ★ 쉬는 트랙 — 만지기 전에 볼 규칙 장 (옛 'Current roadmap & open tasks' · 12-24 정리)

트랙의 파일을 열면 규칙 장이 저절로 뜬다.  명령으로만 다룰 때나 식 · 값을 말로만 다룰 때는 **그 장을 먼저 읽는다**.  오른쪽 칸 = 어길 때 가장 비싼 금지 줄 (원문 조각 그대로) · 전부는 그 장에 있다.

| 트랙 (옛 절 이름) | 규칙 장 | 금지 줄 |
|---|---|---|
| σ_ionic form FINALIZED — T1 production · Stage-E SAT-blend · 62:38 | `.claude/rules/scaling-laws.md` | "⚠ DO NOT add more form terms." · "⚠ NEVER re-screen φc. φc_P, φc_S, δ stay FROZEN at (0.200, 0.195, 0.040)." · "DO NOT re-try am_se_cn / coverage / size-ratio / GB / size terms for 62:38" · "when changing a base-form ingredient, GREP every `_cov_frac` / `_sat_baselog` callsite" |
| σ_electronic Stage 22.5 FINALIZED (Stage 21 = 옛 판) | `.claude/rules/scaling-laws.md` | "⚠ DO NOT re-add the 4 dropped terms." · "⚠ DO NOT lower to MINIMAL FORM (5 LIVE)." · "**φ_AM < 0.3 에서 Stage 22.5 를 쓰지 말 것**" · "⚠ DO NOT re-fit these locked exponents." |
| σ_thermal Stage T1 FINALIZED | `.claude/rules/scaling-laws.md` | "⚠ DO NOT switch back to Hertz Stage E target." · "⚠ DO NOT remove EXCL." · "⚠ DO NOT re-attempt to push thermal higher" · "재실행 전까지 이 절의 인과 서술은 **인용 금지**, 수치는 유효." |
| E_SE calibration · MPM cap/champion · DPC cap · PER-CASE 512 matcher (CORRECTION 1 · 2) · 3D MPM compaction · DEM→MPM SCAFFOLD · SE-DUMP · regime map · coverage PLASTIC vs RIGID | `.claude/rules/mpm-calibration.md` | "**모든 porosity 는 ε_sphere 로 통일해 보고할 것.**" · "use ε_union for those" (예외 = 겹침이 큰 DEM 의 조밀한 순수 SE) · "E_SE = 1.35 FINAL" (DEM 접촉 모델) · "Production LOCKED defaults: **E_SE=1.53, ν_SE=0.49, σ_y=0.30, target=0.30 GPa, readout=wallP**" (3D MPM) · "For porosity-incl-dip use DEM, NOT the resolved-grain plastic MPM." · "DON'T unfreeze the AM" · "**porosity lock/clamp = 신뢰성 0 (조작).**" · "**일치를 증명서로 쓰면 순환**" · "⚠ NEVER report the voxel-adjacency `coverage_AM_*_mpm_pct`" |
| SE 응답곡선 베드-전이 = 기각 · σ(φ, d_h) 2변수 · MPM 재하율 함정 | `.claude/rules/se-curve-dh.md` | "`d_h/dx = (V_free/S_AM)/dx ≳ 3.5`" · "3.5 미만이면 격자를 올리거나 **결과를 하한으로 라벨**" · "**물리상수 인용 금지**" · "`--mach 0.03` 필수" (`scripts/fit_dh_collapse.py` 의 옵션 · MPM 런의 것은 `--platen-mach`) |
| 설계→구조 ML 예측기 확정 · Digest→model backlog · Big goal · 5-phase plan | `.claude/rules/ml-structure.md` | "σ 삼중항은 **의도적으로 ML 타깃이 아님**" · "**★ use_porosity_pct 는 학습·노출 금지 열**" · "되돌리려면 --derived-products (대조 전용). ★DO NOT 되돌리지 말 것." · "**백로그 항목 완료 시마다 코드·전기화학·물리 3각 적대 리뷰 필수.**" |
| 활성 트랙 (2026-07-15): SDCP manuscript + STEP · 황화물 SE 기계 안정성 = Fan 2026 | `.claude/rules/cycling-degradation.md` | "**i0 SC/PC 정량 부재 확인 → 값 미지정, 스윕 전용.**" · "인용은 "submitted to ECER" 로만" · "SDCP 캠페인 문단은 2026-08-13 부로 HISTORICAL — 인용 금지." |
| SR-01 · CL-24 … CL-72 의 STEP3 줄 · 절대 σ_e | `.claude/rules/step3-voxel-sigma.md` | "**k 로 σ_e 에 하한/상한을 붙이지 말 것**" · "**"하한" 이라는 단어를 이 축에서 쓰지 말 것.**" · "**어느 격자의 값도 헤드라인이 아니다.**" · "**절대 이득은 그 앵커의 값**으로 라벨할 것." |

Working branch: `claude/stoic-knuth-NObVQ`. Never put the model identifier
in commits/PRs. sklearn is NOT installed in the cloud container →
predictor (GPR/RF) training can only be statically checked here; real
training verified on the user's WSL machine.

(옛 세션 목록 = `docs/claude_md_archive/recently_completed_old_session.md` · 절마다의 전문 = 규칙 장이 가리키는 보관 파일)
