# litdb 묶음 2026-11-30 — W_ad 후보 일곱 (c1–c7) · OpenAI API · litdb 프로필

- **요청**: 사용자 11-30 *"후보 일곱도 지금 하는김에 codex api로 진행하자"* → *"기존에 있는 논문 에이전트를 codex api로 하는거야"*
  (참고 = `claude/sdcp-dem-manuscript-si-pqwtv8` 의 DEM 프로필 — 가져다 쓰지 않고 본보기로만).
- **무엇을 보려고**: 공유 W_ad 보고서 8 절 (Li | 탄소 · Li | 고체전해질 계면의 점착 · 공극 · 박리) 근거 — 목록의 `purpose` 가 각 digest 의 '## 0. 읽는 목적' 이다.
- **실행**: 대피 세션 컨테이너 (claude/evac-2026-11-25) 에서
  `PROFILE=litdb ENGINE=openai TOKCAP=3500000 bash tools/litdb/run_space_codex.sh` (목록 `litdb/_curation/api_litdb_list.json` 순서 c1 → c7).
  도우미 `tools/litdb/openai_digest.py --profile litdb` (표준 digest 규칙 12 개 · 값 표지 [인쇄] · [판독] · [카드 산술] · [미확인]) ·
  모델 `gpt-6.2-astra` · 추론 `xhigh` · 출력 상한 100,000 토큰 · 자격 증명은 클라우드 프록시가 넣었다 (키를 쓰지 않았다).
- **끊김 하나**: 11-30 20:55 KST 무렵 `nohup setsid` 로 띄운 실행기가 컨테이너에서 회수됐다 (c3 응답 대기 중). 추적되는 백그라운드로 다시 띄웠고
  같은 응답 id 로 이어 받았다 — 새 청구 없음. ⇒ 클라우드에서는 실행기를 추적되는 백그라운드 (도구의 `run_in_background`) 로 띄운다.

## 결과 (7/7 · rc 0)

| key | slug | digest | 그림 | 병합 커밋 |
|---|---|---|---|---|
| c1 | `liu2026_carbon_interlayer_preconditioning_plated_li_anode_free` | 373 줄 | 20 | `7f4f7e70d` |
| c2 | `roman2026_operando_void_formation_recovery_li_se_interface` | 326 줄 | 11 | `468e5f3fe` |
| c3 | `banerjee2026_vacancy_diffusion_void_dynamics_li_se_interface` | 393 줄 | 12 | `1dda2c59f` |
| c4 | `becker2025_li_microstructure_steel_lpscl_anode_free` | 293 줄 | 30 | `59b17d12a` |
| c5 | `becker2025_li_purity_stripping_solid_state` | 349 줄 | 23 | `59b17d12a` |
| c6 | `tong2025_nondeposition_solid_solution_li_alloy_anode` | 326 줄 | 23 | `59b17d12a` |
| c7 | `orlandi2025_li_li2o_interface_atomic_structure_dft` | 298 줄 | 10 | `7d07700b6` |

- 결속: `litdb/INDEX.md` 🌱 Li 금속 음극 절 7 행 · `litdb/comparison_vs_ours.md` 참조 키 `[Liu26CPre]` `[Roman26OpVoid]` `[Banerjee26KMC]` `[Becker25Steel]`
  `[Becker25Purity]` `[Tong25LiGa]` `[Orlandi25LiLi2O]` · `litdb/figures/_sources.json` · `litdb/_curation/wishlist.md` 7 줄 ✅.
- 메인 대조: 편마다 원문과 숫자 표본을 맞춰 봤다 (digest 의 '메인 세션 대조 2026-11-30' 줄). **그림에서 읽은 값 ([판독]) 은 대조하지 않았다.**
- Orlandi 2025 의 계면 에너지 γ_int (0.449 J/m²) 는 W_ad 가 아니다 — 우리 Ag–C 그래핀 값과 숫자만 같다 (digest 와 comparison 에 적었다).
- 랩실 논문 Kang 2026 AEM 은 카드가 이미 있어 돌리지 않았다 (`kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode`).

## 비용 — `ledger.tsv`

토큰 합계: 입력 **721,132** (캐시 0) · 출력 **160,894** (그중 추론 29,527). 달러는 어림하지 않았다 (`PRICE_*` 를 안 줬다) — **청구 정본은 OpenAI 대시보드**다.
응답 id 는 `ledger.tsv` 마지막 열 (같은 응답을 다시 받을 때 쓴다 · 새 청구 없음).

## repo 밖에 있는 것

- 실행 기록 `_api_runs/openai_<slug>.{state.json,prompt.txt,response.json,log,extract.log}` · `_api_runs/openai_costs.tsv` — git 밖 (`.gitignore`).
  대피 세션 컨테이너가 회수되면 사라진다 → 11-30 인계 zip (`return_handover_2026_12_01.zip` 의 `api_runs/`) 에 사본을 넣었다.
- PDF — 출판사 PDF 는 repo 에 넣지 않는다. 사용자 원본 이름 그대로 `cN. <원제>.pdf` · SI 는 `cN. Sup) <원제>.pdf`
  (c7 SI 는 zip 둘 · xlsx 하나 = `c7. Sup1)` · `Sup2)` · `Sup3)`). 로컬 `litdb/inbox/` 에 두면 제목으로 자동 매칭된다.
