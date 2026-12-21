# 믹서 precal 지도 — D3 탐색 팔 실행 전 관문 G2 · G4 · G7 (2026-12-21)

**DEVELOPMENT_DATA_ONLY · PRECAL_MAP · NOT_A_VERDICT** — 개발 자료 · 런 0 · 결과 0 · 등록 전 · 실행 승인 아님 · 새 GO 아님.
기반 = 본 가지 커밋 `510510611`.  관문 = 등록 초안 v2 `docs/reviews/mixer_d3_exploration_arm_prereg_draft_v2_20261221.md` §8 (G2 L228 · G4 L230 · G7 L233).
1저자 12-21 *"모두 권고대로"* (초안 §9) = Q1 v2 기준 · Q2 다음 런 후보 = R1_B3 짝만 · Q3 72 h · 재개 없음 · Q4 새 결속 · 판독 블록 (시험 먼저 · 판정 범주 없음 · R1_B1/B2 는 다시 계산하지 않고 판독 파일을 가리킨다) · Q5 지도 시드 32452843 + B2 계열 다섯 시드 검사 · Q7 반박 없음 · Q8 등록 나중 · Q6 = 답 없음.

## 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| G2 — R1_B3 짝 10 파일 ↔ 오늘 생성기 · 핀 (§1) | G2 뒷절 — R2 · R3 12 칸 준비 경로 (`scripts/mixer_precal_prepare.py` 넓히기) |
| G4 — 지도 팔 결속 + 판독 도구 · 시험 (합성 자료) (§2) | 실제 반환으로 돌린 적 없음 · ibb 블록 · watch · 반환 꼴 (패키징) · G3 · G5 · G6 · G8 · 등록 |
| G7 — 지도 시드 · manifest · 확인 시드 후보 검사 (§3) | 확인 시드를 고르는 일 |

## 1. G2 — 11-06 준비 덱 ↔ 오늘 생성기 · 핀

방법 — ① 11-06 = `docs/reviews/mixer_first8_launch_preparation_20261106/planned_assets/` 의 `PRECAL_R1_B3_U` · `_C` (같은 폴더 `SHA256SUMS` L21–L30 = 파일과 같음) · ② 오늘 = 스크래치에서 오늘 `scripts/mixer_precal_prepare.py` 의 `prepare_case` 로 다시 생성 (메타 = JSON 들여쓰기 2 + 줄바꿈 · STL = `dem_scripts/mixer_20260919/` 복사) → sha256 + 줄 diff · ③ 같은 방법을 11-06 핀 (`docs/reviews/mixer_first8_launch_preparation_20261106/source_seal.json` 의 `source_pin`) 소스로 돌리면 10/10 이 11-06 바이트 그대로 (방법 재현) · ④ 11-09 후보 `docs/reviews/mixer_inactive_preparation_20261109/candidate/candidate_assets/` 의 `PRECAL_R1_B3_U` · `_C` = 오늘 재생성과 10/10 바이트 같음.  11-06 자산은 고치지 않았다.

| 파일 | 11-06 sha256 | 오늘 sha256 | 같음 / 다름 | 이유 |
|---|---|---|---|---|
| U `in.mixer` | caa3cda3179602a16215295ac170737124919e42d43aa58ad5a31670c7576745 | 같은 값 | 같음 | 덱 글 = 칸 레시피 · 핀 뒤 생성기 변경은 시드 입력 검사뿐 (아래) |
| U `deck_meta.json` | e9eb1bae83b1ff3e6a2b0385181b588ad8ff95737d12ed094a18122346c39791 | d0135c16fd7372c0d5e7a9ad56d198cd097434cba6a0da24c88561c8eb1ed5fd | **다름** | L5 `generator_sha256` 한 줄만 |
| C `in.mixer` | 26bf0b8c9f90225be813025650678b8e16697cbab415981201e07f1259431d62 | 같은 값 | 같음 | U 와 같음 |
| C `deck_meta.json` | aa0e32f6c239044577ab0700e21fb36c2c3e4748f4ce195e1900b69e351385c3 | 755215549c0288d9c2770bcd313fd388b8111733d139c8c6025fbcf9da32777c | **다름** | L5 `generator_sha256` 한 줄만 |
| Drum.stl (U · C 같은 바이트) | fe821a8ab6db0d94151e9d84bf19cc1fad77abb417cd640bf4577c2f87279730 | 같은 값 | 같음 | = `dem_scripts/mixer_20260919/Drum.stl` (마지막 변경 커밋 `78699fc68`) |
| Front.stl (U · C) | 443f9c3c859b2562dc041cde2af712fdfc4ab0225032ebb9420267c781843c81 | 같은 값 | 같음 | 같음 |
| Back.stl (U · C) | 2e7b962d14ced968d8178456feaf2f6a4856edd4b151070c23a8ac1588a461e5 | 같은 값 | 같음 | 같음 |

10 파일 중 같음 8 · 다름 2.  다른 줄 (U · C 둘 다 `deck_meta.json` L5 · 나머지 줄 · 키 · 값은 같다):
- 11-06: `"generator_sha256": "661936b78c3d60794714a63102f5461f7f42f581a5ad7da466c7c6fe0465bc27",`
- 오늘: `"generator_sha256": "dc253bc8319077bc1e41635ae30ec588eb4a14c899db075e064192c4ef9cf6f7",`

이유 — `scripts/make_mixer_deck.py` 가 핀 뒤에 두 번 바뀌었다: 661936b7… (11-06 핀 = 커밋 `dff4ceec9` 직전 판과 같음) → 커밋 `dff4ceec9` (만든 삽입 시드 거부) → 커밋 `356dfefd1` (시드 입력 = 정확한 문자열) 뒤 dc253bc8… (그 뒤 안 바뀜).  시드 32452843 의 덱 글은 그대로다 (재생성 = 같은 바이트).

결과:
- 오늘 `validate_case` (`scripts/mixer_precal_prepare.py` · 관측기 9 모듈의 하나) 가 11-06 메타를 U · C 모두 거부한다: *"metadata differs from the fixed case recipe"* (덱 바이트는 레시피와 같음 · 다른 키 = `generator_sha256` 하나).  11-06 핀 소스는 받는다.  ⇒ 11-06 메타로 돌리면 관측기가 TECH 를 낸다 (관측기는 판독 전에 `validate_case` 를 부른다).
- 배포할 짝 = 11-09 후보 (= 오늘 재생성).  같은 실패 재현과 후보 사본 (메타 한 칸만 바꿈 · 덱 · STL 원바이트) = `docs/reviews/mixer_inactive_preparation_20261109/README.md` L23–L25.  E0 (메타 498b941c… · `docs/reviews/mixer_e0_pilot_registration_20261113/registration_candidate.md` L46 Q7) · B2-U (메타 7e7b3f13… · `docs/reviews/mixer_b2_u_development_20261122/README.md` L27) 도 후보 메타로 돌았다.
- 오늘 `mixer_deck_diff.diff_d2_decks` 짝 대조 (11-06 바이트) = PASS · 오늘 `prepare_first8()` = 8 STATIC_VALID · 짝 셋 PASS.
- `lab20261014` — 생성기 `scripts/make_mixer_deck.py` L44 (AM 4.85 · SE 1.64 g/cm³) = 덱 L111–L113 (4850 · 4850 · 1640) = 메타 `dens_gen` · `dens_g_cm3`.

핀 대조 (참고):

| 묶음 | 오늘 `scripts/` 와 같음 | 다름 (고정 → 오늘) |
|---|---|---|
| 11-06 봉인 12 파일 (`docs/reviews/mixer_first8_launch_preparation_20261106/source_seal.json`) | prepare · contact_reader · measure_mixing_index · measure_bed_aspect · deck_diff · STL 셋 | observe df22dcf0… → bb2f3229… (커밋 `f67c0cc92`) · make_mixer_deck 661936b7… → dc253bc8… · readback bc0dbd47… → 791f72e9… (커밋 `a6dfe970c`) · make_mixer_resume b0930cd7… → 0505c503… |
| E0 영수증 승인 9 모듈 (`docs/data/mixer_e0_pilot_20261116_return/receipt.json` `observer_modules_sha256`) | 8 | make_mixer_resume 만 — 승인 b0930cd7704fa2298578c147ccdb5f4e38780c867193a221783affc2cd82279e (커밋 `974181de3` 의 바이트) → 오늘 0505c5035f080b438bfc912a7853a23735304cdb9d36368125f3a6bcd67022bf (커밋 `75aedf5bb` 12-08) |

11-06 쪽 봉인 · 목록 (`docs/reviews/mixer_first8_launch_preparation_20261106/static_asset_manifest.json` files[21] · [26]) 은 지금도 11-06 메타를 가리킨다 — 발사 경로는 §5 [미확인].

## 2. G4 — 지도 팔 결속 · 판독 도구

도구 `scripts/mixer_precal_map_readout.py` (`mixer_precal_map_readout/1`) · 시험 `scripts/test_mixer_precal_map_readout.py`.  모든 출력 첫 줄 = `DEVELOPMENT_DATA_ONLY PRECAL_MAP NOT_A_VERDICT` · JSON 에 `registered = null` · `execution_authorized = false`.

### 2-1. 결속

| 이름 | 처리 |
|---|---|
| `PRECAL_R1_B3_U` · `_C` | 판독 (관측기) · 칸 값 = `docs/reviews/mixer_precal_map_draft_evidence_20261104/proposed_cells.tsv` (sha256 19d04a93f362d4a8d62f46c1f392bd7712694023b53efb62d8c0b182d610c511 · 머리 · 20 행 검사) · 자산 고정 = §1 의 11-09 후보 in.mixer · deck_meta.json sha256 |
| `PRECAL_R1_B1_*` · `PRECAL_R1_B2_*` | `cell_pointer` — 다시 계산하지 않는다 · `pointer` 가 판독 파일과 sha256 을 가리킨다: B1 `docs/reviews/mixer_b1_pair_return_20261122/readback.json` (8bf55ecd… · U 368139 · C 368316) · B2 `docs/reviews/mixer_b2_pair_return_20261124/b2_u_c_contacts.json` (a352e873… · U 368758 · C 369734) · 파일이 바뀌면 TECH `pointer_pin` |
| `PRECAL_R2_*` · `PRECAL_R3_*` | `cell_no_recipe` — 준비 경로 없음 (G2 뒷절) |
| `B2` · `B2S*` · `MIXER_B2_*` (대소문자 무관 · 짝 이름 · 칸 이름 · 런 폴더 이름) | `name_b2` 거부 |

### 2-2. 입력 · 출력

| | 내용 |
|---|---|
| 입력 (`read`) | `--pair` (기본 R1_B3) · `--observer` 관측기 9 모듈 폴더 · `--u` · `--c` 런 반환 폴더 (`in.mixer` · `deck_meta.json` · `log.liggghts` · `post/`) · `--reference` E0 (job 366423) 반환 폴더 · `--n0` · `--cells` (경로만 바꾼다 · sha256 고정) · `--out` |
| 다시 쓰는 것 | 관측기 `scripts/mixer_precal_observe.py` (bb2f3229…) 의 `analyse_run` — 접촉 = `scripts/mixer_contact_reader.py` · 혼합 = `scripts/measure_mixing_index.py` 정의.  이 도구는 값을 다시 계산하지 않고 옮겨 적고 검사만 한다 |
| 주지표 | `se_frac_in_clusters` · `se_attached_any_frac` |
| AM_P / AM_S 별 | `se_attached_frac_AM_P` · `_AM_S` · `se_per_am_AM_P` · `_AM_S` (그 상 AM 0 이면 관측기가 null → null 그대로) |
| 보조 | `largest_frac` · `mean_size_number` |
| 키마다 | U · C · N0 = {t0 · t0_lo · t0_hi · bin1_mean · bin1_mean_lo · bin1_mean_hi} · `C_minus_U` · `U_minus_N0` = {bin1_mean 차 · rounding_range [a.lo − b.hi, a.hi − b.lo]} |
| 반올림 범위 | 덤프 좌표 · 반경 자릿수가 만드는 접촉 판정 폭 (관측기 lo ⊆ 등록 ⊆ hi) 의 bin1 평균 · 시드 불확도 아님 |
| M | 격자 16×16×4 · 12×12×3 · 8×8×2 마다 U · C · N0 {M_mean · S0 · SR} · C − U · U − N0 (M_mean 차) · M = (S0 − S)/(S0 − SR) (S0 = 자기 t0 칸 분산 · SR = E0 t0 칸 분산 · S = 그 프레임) · 분모 = E0 job 366423 (균일 · 점착 0 · 회전 0 · 자격 미승인 · MXE0-02 열림) · 이론 Lacey 분모 아님 · M 반올림 범위 = null '판독기 없음' |
| N0 | `docs/reviews/nonrint_go_returns_20261120/n0/observation_receipt.json` (sha256 04e7526e70dc767e0787525f5230aefadea26dcc1063aea64d19dd6b4906f980 · job 367547) 값을 옮김 · 프레임 창 = N0 창 (t0 1121184 · bin1 4418784–7683408 · 간격 32976 · 100 장 = B3 메타 step 계획과 같음) |
| 판독기 없음 (값 null · 채우지 않음) | `lacey_theoretical_denominator` · `am_free_surface_coverage` · `wall_contact` · `persistent_attachment` · `flight_state` |
| 상태 | 짝 OK (두 팔 OK) · INCOMPLETE · REFUSED / 팔 OK · TECH · UNDEFINED · REFUSED · NOT_PROVIDED |
| 출처 | 팔마다 모듈 sha256 · 입력 sha256 (`run/…` · `e0/…` 표지 · 절대 경로 없음) · 프레임 수 · 첫 · 끝 step · step 목록 digest · 도구 sha256 |
| 단위 | 관측기 그대로 (분율 0–1 · %p 로 바꾸지 않는다 · `se_per_am_*` · `mean_size_number` = 개수) |

### 2-3. 고정값

- 관측기 9 모듈 sha256 = E0 영수증 `docs/data/mixer_e0_pilot_20261116_return/receipt.json` (sha256 6b00895f113776c811cf7885d02db8fc31a6a92ace9ab50191f24b83a86f7da7) `observer_modules_sha256`.  폴더 파일마다 보통 파일 · sha256 대조 → 그 바이트를 직접 compile · exec (pyc 안 씀) → 관측기 자기 묶음 (`_BOOT_ERROR` · `_BOUND_DIGESTS`) 재확인.  하나라도 다르면 import 전에 `observer_pin`.
- ⚠ 오늘 `scripts/` 는 거부된다 (make_mixer_resume 다름 · §1).  관측기 폴더 = `scripts/` 의 8 + 커밋 `974181de3` 의 `make_mixer_resume.py` (B2 판독 블록 `docs/reviews/mixer_b2_multiseed_20261202/readout_block/make_block.py` L40 과 같은 방법):

```bash
set +H
OBS=<빈 새 관측기 폴더>; mkdir -p "$OBS"
for m in mixer_precal_observe mixer_precal_prepare mixer_contact_reader measure_mixing_index measure_bed_aspect make_mixer_deck mixer_deck_readback mixer_deck_diff; do cp "scripts/$m.py" "$OBS/"; done
git show 974181de3:scripts/make_mixer_resume.py > "$OBS/make_mixer_resume.py"
python3 -B scripts/mixer_precal_map_readout.py check-observer --observer "$OBS"
python3 -B scripts/mixer_precal_map_readout.py read --pair R1_B3 --observer "$OBS" --u <U 반환 폴더> --c <C 반환 폴더> --reference <E0 반환 폴더> --out <출력.json>
```

- E0 4 파일 (in.mixer 8b588b24… · deck_meta.json 498b941c… · log.liggghts 26ec53c7… · post/mix_1121000.liggghts e3039064…) = `docs/data/mixer_e0_pilot_20261116_return/case_inventory.json` · N0 영수증 · 칸 표 · R1_B3 자산 · pointer 판독 파일 = 위 sha256.
- `read` 화면 = 머리 줄 · 상태 · 코드 · `out_sha256` 만 (값은 `--out` JSON).  rc 0 = OK · 2 = 그 밖.

### 2-4. fail-closed

| 자리 | 코드 |
|---|---|
| 짝 단위 (관측기 부르기 전 · 짝 REFUSED · 값 없음) | `name_invalid` · `name_b2` · `cells_pin` · `cell_pointer` (+ pointer 블록) · `cell_no_recipe` · `observer_pin` · `observer_boot` · `observer_bound` · `e0_pin` · `n0_pin` · `n0_shape` |
| 팔 · 부르기 전 (팔 REFUSED) | `run_dir` (없음 · 심볼릭 링크 · U = C 같은 폴더) · `name_b2` (런 폴더 이름) · `run_files` · `seed_meta` · `seed_b2` · `seed_deck` · `asset_pin` (다른 자산 · U/C 바뀜) · `asset_1106_meta` (11-06 원 메타) |
| 팔 · 부른 뒤 (TECH · 관측기 상태가 TECH/UNDEFINED 면 그 상태 · 값 없음) | `observer_output` (예외 · 머리 · 구조 · 격자 셋 · 격자 상태) · `module_digest` · `input_digest` (결과 입력 sha256 ≠ 이 도구가 읽은 값 · 판독 중 바뀜) · `observer_status` · `binding` (case · role · seed · 회전 · NP · 밀도 세대 · 기준 = E0 seed 32452843 회전 0) · `frame_plan` (N0 창과 정확히 같아야) · `reference_frame` (E0 t0 1121000 · 고정 sha256) · `value` (유한 실수) · `range_order` (lo ≤ 값 ≤ hi) |

관측기 사유 글은 절대 경로를 `<U>` · `<C>` · `<E0>` · `<path>` 로 지운다.

### 2-5. 하지 않는 것

- 판정 범주 · 문턱 · 통계 없음 — 출력과 도구 소스에 `practical` · `direction_only` · 2.0 %p 규칙 · t 구간 · 짝지은 통계가 없다 (시험 Readout 06 · 07 이 지킨다).  bin1 프레임 SD 를 싣지 않는다 (초안 v2 §4 · 11-04 L59).
- R1_B1 · R1_B2 다시 계산 없음 · B2 이름 · B2 계열 시드 받지 않음 · 판독기 없는 다섯 항목을 다른 값으로 채우지 않음.
- B2 판독 블록 (`docs/reviews/mixer_b2_multiseed_20261202/readout_block/`) 은 꼴만 보았고 판정 논리는 옮기지 않았다.  ibb 블록 · watch 는 만들지 않았다.
- 런 · 제출 · 원격 접속 없음.

## 3. G7 — 시드

| 함수 (CLI) | 검사 |
|---|---|
| `check_map_seed` (`check-map-seed --run <런 폴더>`) | 메타 `seed` = 정수 32452843 (`seed_meta`) · B2 계열 시드 · 그 흐름 = `seed_b2` · 덱 삽입 시드 = [32452843] (균일) 또는 [32452843, 32452867] (층상) 아니면 `seed_deck` · 파서 = `mixer_deck_diff.seed_signature` (주석 무시 · 생성기와 같은 토큰화) |
| `check_map_manifest` (`check-manifest [--json <목록>]`) | 지도 칸 이름만 (B2 이름 · 지도 밖 이름 = `manifest_name`) · 중복 거부 · 시드 ≠ 32452843 = `manifest_seed` (B2 계열이면 사유에 표기) · 기본 = 고정 칸 표 20 행 → OK · seed_set [32452843] |
| `check_confirmation_seeds` (`check-confirmation-seeds a,b,…`) | 차례: 꼴 (정수 1…2³¹−1 · bool 아님) → 빈 · 중복 → **금지 6 과 교집합** (`confirm_forbidden`) → 소수 (`confirm_prime` · 덱이 합성수를 거부 · `scripts/make_mixer_deck.py` L1192–L1196) → 파생 흐름 겹침 (`confirm_derived`) |

- 금지 6 = 지도 32452843 + B2 계열 49979687 · 67867967 · 15485863 · 86028121 · 104395301.  9 월 DEV = `make_mixer_deck.CAMPAIGN_SEEDS` (`scripts/make_mixer_deck.py` L362 · 32452843 · 49979687 · 67867967) ⊂ 금지 6 · 초안 §3 L134 가 DEV 로 적은 것 = 32452843 하나 ⇒ 더할 시드 없음.  `mixer_deck_diff.HOLDOUT_SEEDS` (`scripts/mixer_deck_diff.py` L586) ⊂ 금지 6.
- 파생 흐름 — 층상 덱 둘째 삽입 시드 = `_next_prime(s + 2)` (`scripts/make_mixer_deck.py` L1201).  금지 흐름 = 32452867 · 49979693 · 67867979 · 15485867 · 86028157 · 104395303.  후보 {s, 다음 소수} 가 금지 시드 · 금지 흐름 · 다른 후보 흐름과 겹치면 거부 (예: 15485857 → 흐름 15485863 = 금지 시드).
- 실측 — 고정 칸 표 manifest = OK · 11-09 후보 R1_B3 U · C = OK (삽입 32452843 · 32452867) · [1299709, 179424673] = OK (흐름 1299721 · 179424691) · 49979687 = `confirm_forbidden` · 57204983 = `confirm_prime`.
- `helpers_sha256` (출력) = 읽는 순간의 make_mixer_deck · mixer_deck_diff · make_mixer_resume sha256 — 정보용.  시드 파서가 쓰는 `make_mixer_resume.logical_commands` · `_tokens` 는 커밋 `974181de3` 과 오늘 AST 같음 [관찰 · 이 작업에서 비교].

## 4. 시험

| | 결과 |
|---|---|
| red (도구 없음 · 65 메서드) | Ran 62 · failures 4 (Cli) · errors 59 (58 + RealObserver setUpClass 1 → 그 3 은 안 돎) · 통과 0/65 |
| green | 65/65 → 67/67 → **69/69** · skip 0 (RealObserver 3 = 승인 9 모듈 실제 관측기) |
| green 단계에서 더함 (red 를 거치지 않음 · docstring 표지) | Readout 32 (사유 절대 경로 지움) · Seeds 12 (확인 시드 소수) — 둘 다 변이 생존을 메움 · ObserverPins 11 (실제 N0 영수증 꼴 통과) · Seeds 13 (고정 칸 표 manifest 통과) |
| 변이 24 (최종 시험 파일) | 죽음 23 · 생존 1 = `insert_count` (등가 — 삽입 수 검사를 빼도 `got != want` 가 0 · 3 개를 같은 `seed_deck` 로 거부 · 사유 글만 다름) |
| 기존 | `scripts/test_mixer_precal_observe.py` 43/43 · `scripts/test_mixer_precal_prepare.py` 14/14 |

Python 3.13 · `PYTHONDONTWRITEBYTECODE=1` · 스레드 1.  합성 = 가짜 관측기 객체 (관측기 결과 꼴) + 11-09 후보 덱 · 메타를 담은 임시 런 폴더 + 합성 E0 · N0 (시험 안 고정값) · RealObserver 3 = 승인 9 모듈 실제 관측기 (묶음 로드 · 후보 메타 수용 / 11-06 메타 거부 · 프레임 없는 폴더 = TECH).

## 5. [미확인]

1. 실제 R1_B3 반환으로 돌린 적 없음 — 100k 덤프에서 관측기 시간 · 메모리 · 실제 덤프 이름이 N0 창과 정확히 같은지 (메타 step 계획 대조로만 같음).
2. 발사 경로 — 11-06 발사 초안은 11-06 봉인 · 목록 (11-06 메타) 을 읽어 후보 메타로 내면 막힌다 (`docs/reviews/mixer_e0_pilot_registration_20261113/registration_candidate.md` L353).  B1 은 'A/B V2 승인 B' 배포로 갔다 (`docs/reviews/mixer_b1_pair_20261120/README.md` L10) — R1_B3 후보 자산이 그 배포에 들었는지 · 72 h 한도 (Q3) 가 들어가는지.
3. ibb 패키징 (블록 · watch · 반환 꼴) — 없음.
4. M 의 반올림 범위 — 판독기 없음.
5. 11-06 원 메타 직렬화 = 들여쓰기 2 + 줄바꿈으로 가정 (핀 소스 재생성이 바이트 같아 맞는 것으로 봄) · 원 준비 스크립트 자체는 다시 돌리지 않음.
6. R2 · R3 칸 레시피 · 벽 γ 0.00896 · 0.0128 덱 — 생성 안 함 (G2 뒷절 · G3).

## 6. 초안 v2 에 고칠 것 (세션 몫)

- L26 · L228 — 11-06 `planned_assets` 를 덱 출처로 적고 G2 를 [미확인] 으로 둔다 → 11-06 메타는 오늘 `validate_case` 가 거부 · 배포 짝 = 11-09 후보 (= 오늘 재생성 · 10/10 같음) 로 (§1).
- L230 — *"9 모듈 = E0 영수증 승인 값"* 은 맞지만 오늘 `scripts/make_mixer_resume.py` 는 승인 바이트가 아니다 → 관측기 폴더 = scripts/ 8 + 커밋 `974181de3` 의 resume (§2-3).
- L176 *"지도 팔용 블록 없음"* · L178 *"없음"* — 개발 도구가 생겼다 (이 폴더 · 실제 반환 미검증).
- L134 — 49979687 · 67867967 은 B2 계열 (11-24 시드 짝) 이면서 9 월 DEV (`CAMPAIGN_SEEDS`) 다 · 금지 집합은 같다 (6).
