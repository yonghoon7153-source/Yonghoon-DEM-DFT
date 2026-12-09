# 믹서 B2 다중 시드 · 따로 등록된 보고 "혼합지수 M (세 격자)" 블록 (12-09 · ibb · partition cpu · qos cpu-60 · 개발 자료)

> **무엇** — 12-09 에 판독을 마친 여섯 팔 (시드 15485863 · 86028121 · 104395301 · 시드마다 U = 0.10 · C = 1.00 · 판독 잡 400600) 의 보조량 혼합지수 M 을 세 격자에서 읽는 블록이다.  판독 README 가 *"이 판독에 없는 것 (따로)"* 에 둔 항목이다 (`docs/reviews/mixer_b2_multiseed_20261202/readout_block/README.md` §9).  1저자 12-09 *"ㄱㄱ"* = 블록 만들기까지 · 실행은 1저자 GO 뒤.
> **지킨 것** — 블록을 만드는 동안 실제 자료의 M · 분산 값을 계산 · 열람하지 않았다 (시험은 SYNTHETIC 300 원자 프레임만).  서버에서 아무것도 돌리지 않았다.  잡을 내는 명령은 `start` 하나 · 화면에는 완료 줄 · 상태 코드 · sha256 만 · 값은 출력 파일에만 · 출력에 서버 경로 · 계정이 들어가지 않는다.
> **이 폴더** — `mixer_b2_mixing.py` (도구) · `mb2mix.sh` (감싸개) · `make_block.py` (생성기 · `--check`) · `block.txt` (md5 게이트 블록) · 시험 = `scripts/test_mixer_b2_mixing.py`.
> **12-09 1저자 결정** — *"다 권고대로"* = Q1 `exempt` + 한정어 · Q2 `paired` · Q3 `na` · `rlc1` · `observer` (§2-1).  그 다섯을 도구에 묶었다 (`start --decided` · 블록 새 판 md5 02f1fc87421f95ad13d1295353d5c535).  서버 실행 0 · 실제 M 값은 아직 계산 · 열람 0 건 · 발사는 1저자 GO 뒤.

## 1. 등록이 M 에 대해 정한 것 (문서 그대로)

| 항목 | 등록 | 근거 |
|---|---|---|
| 지위 | **보조량** — 주지표가 아니다.  문턱 · 예측 방향 · 판정 범주가 없다 [관찰] | `docs/reviews/mixer_b2_prereg_20261124/ladder.md` §2 표 "혼합지수 M · 보조량" |
| 격자 | 16×16×4 · 12×12×3 · 8×8×2 — *"값을 모두 병기한다"* | 같은 줄 |
| 기준 | *"기존 E0 기준"* · *"균일 정착 E0 는 혼합지수 M 의 격자별 기준 분산을 제공한다"* | 같은 줄 · `docs/reviews/mixer_b2_prereg_20261124/registration.md` 5 줄 |
| t₀ | *"t₀ 는 E0 기준과 함께 대조하고 평가 회전 평균에서 제외한다"* — 34 번 = 각 팔 자기 t₀ | ladder.md §2 |
| 프레임 | 평가 회전 = 둘째 회전 134–233 번 100 장 · 같은 가중 · 234 번 제외 | ladder.md §3 첫 문단 · registration.md 표본 · 단위 |
| 정의 | 등록 관측기 `scripts/mixer_precal_observe.py` (다중 시드 사전등록 7 줄이 이름함) 의 `_metrics` · `mixing_summary`: 프레임마다 M = (S0 − S)/(S0 − SR) · 자르지 않음 · 이론 Lacey 분모 아님 · 칸 입자 20 개 이상 · 축 x · 프레임 SD 는 시드 불확실성이 아님 | 관측기 소스 |
| 시드 결합 · 문구 | **정하지 않았다** (§2 Q2 · Q5) → 1저자 12-09 = `paired` · 문구 = 도구 한정어 (§2-1) | — |

- 다중 시드 사전등록 본문은 M 을 말하지 않는다 [관찰 — 복원 사본 기준 · 깨진 자리에 있었는지는 알 수 없다 [미확인]].
- 기존 E0 = E0 파일럿 잡 366423 (시드 32452843 · t₀ step 1,121,000) — 11-24 B1-U · B2-U 의 M (`docs/reviews/mixer_b2_flow_20261124/b1_b2_u_comparison.json`) 과 B2-C 판독 (`docs/reviews/mixer_b2_pair_return_20261124/README.md`) 이 이 E0 를 썼다 [관찰].  그때 팔의 시드도 32452843 이었다.

## 2. 빈칸 — 1저자가 정할 것 (값을 열기 전 · 기본값 없음 · 빠지면 `start` 가 `rules_missing`)

| Q | 깃발 | 빈칸 | 권고 (한 줄) |
|---|---|---|---|
| Q1 | `--e0-seed refuse \| exempt` | 등록은 "기존 E0" 를 이름하는데 기존 E0 는 시드 32452843 하나뿐이다.  세 시드의 E0 는 없다.  등록 관측기 `qualify_reference` 는 시드가 다르면 거부한다 (selfcheck 6/6 거부 [관찰]).  층상 캠페인은 시드마다 E0 를 따로 돌렸다 ("같은 시드 E0" · `docs/reviews/mixer_layered_prereg_20260921.md` 31 · 33 줄) | `exempt` — 기존 E0 · 시드 칸만 맞추고 나머지 칸 (기하 · 상 · 계획 수 · 밀도 세대 · 축 · NP) 은 등록 함수가 대조 · 한정어로 적음.  (`refuse` = 여섯 팔 `e0_seed` 로 멈춘 기록만 남고 M 은 없다.)  같은 시드 E0 가 필요하면 새 E0 세 런 (런마다 약 3.9 h [추정 · 파일럿 실측]) = 별도 GO |
| Q2 | `--seed-summary values \| paired \| paired-t` | 등록은 "값을 모두 병기" 뿐.  세 시드를 묶는 규칙이 M 에는 없다 (t 구간 문장은 주지표 문단에 있다) | `paired` — 시드별 C − U (M 차 · 단위 없음) + 평균 + SD (분모 2) · 구간 없음 · 범주 없음 |
| Q3 | `--b2s3c` · `--resumed-log` · `--count-rule` | 같은 여섯 팔의 자격 규칙 | 12-09 판독과 같게 `na` · `rlc1` · `observer` (값을 열기 전에 정한 것) |
| Q4 | (깃발 없음) | "t₀ 를 E0 와 함께 대조" 에 문턱이 없다.  층상 캠페인의 바닥 검사 (S0/SR ≥ 5) 는 그 캠페인 등록이다 | 격자마다 S0 · SR · S0/SR 를 보고만 (관문 아님) — 도구가 그렇게 한다 |
| Q5 | (깃발 없음) | 문구.  M > 1 (유한 표본) · 격자 사이 M 절대값 비교 금지 · 프레임 SD ≠ 시드 불확실성 · 부피 QC 미달 = 선택 칸 M — 층상 캠페인 · 관측기 문구를 옮긴 것 (B2 등록 문구 아님) | 그대로 한정어로 (출력 `limitations` 에 있다) · "코팅 효과" 로 쓰지 않음 (공동 개입) |
| Q6 | (깃발 없음) | 개발 시드 32452843 을 더한 보조 n = 4 M | 지금 안 함 — B2-C 11-24 의 M 값은 리포에 없다 (1저자 WSL 의 관측 JSON [미확인]) |

### 2-1. 1저자 12-09 결정 · 블록에 채운 꼴 (M 값 계산 · 열람 0 건인 상태)

- **1저자 12-09 "다 권고대로" = Q1 exempt + 한정어 · Q2 paired · Q3 na · rlc1 · observer.**  (Q4 · Q5 · Q6 은 깃발이 없는 칸이라 이번 답의 대상이 아니었다 — 인계 `docs/handoff_to_subsession_20261209.md` §3-3 표 = Q1–Q3.  도구는 표의 권고대로 동작한다: Q4 보고만 · Q5 한정어 · Q6 안 함.)
- **블록이 받는 자리 (코드 확인)**: 다섯 규칙 = `start` 깃발 `--e0-seed` (Q1) · `--seed-summary` (Q2) · `--b2s3c` · `--resumed-log` · `--count-rule` (Q3) — 도구의 `RULES` 표 · 기본값 없음 (빠지면 `rules_missing` · 모르는 값 `rules_value`) → `plan.json` · `start.json` · `receipt.json` · `mixing.json` 의 `rules` 칸.  셋째 묶음은 판독 도구 (`mixer_b2_readout.py`) 의 자격 함수 `eligibility` 로 그대로 넘어가고, `--e0-seed` 는 팔마다 `e0_binding.seed_rule` (등록 관측기 `qualify_reference` 의 시드 칸), `--seed-summary` 는 `mixing.json` 의 `seed_summary` 를 정한다.  옛 판 block.txt 에는 규칙 칸이 없었다 (설치 · md5 게이트 · `check` 까지 · `start` 는 따로 한 줄).
- **채운 꼴 (12-09 · 도구 고침 · 시험 먼저)**: `start --decided` = 위 다섯 (도구 상수 `DECIDED` · 출처 표지 `decided-2026-12-09`).  기본값이 된 것이 아니다 — 깃발도 `--decided` 도 없으면 그대로 `rules_missing`.  `--decided` 옆에 다른 값의 깃발이 있으면 `rules_conflict` (아무것도 내지 않고 시도 폴더도 만들지 않는다) · 같은 값이면 받는다.  `--decided` 의 셋째 묶음이 프로필의 12-09 판독 영수증 규칙과 다르면 `rules_decided` 로 멈춘다.  기록 = `rules_source` (`decided-2026-12-09` 또는 `command_line`) · `decided_match` · `decided_rules` · `decided_note` (plan · start · receipt · mixing) · `START_OK … source=… decided=yes|no`.  `check` 의 다음 줄과 `selfcheck` (`SELFCHECK_DECIDED … readout_rules_1209=same`) 가 결정을 보여 준다.  긴 꼴 (다섯 깃발) 도 같은 규칙이다.
- **Q1 한정어 — M 결과 문장마다 붙인다**: *"E0 기준은 같은 시드 E0 가 아니다 — 기존 E0 (잡 366423 · 시드 32452843) 의 시드 칸만 면제했다.  면제 근거: 등록이 '기존 E0 기준' 을 이름하고 (ladder.md §2) 기존 E0 는 이것 하나뿐이다 · 등록 관측기 (qualify_reference) 는 같은 시드를 요구한다 · 나머지 기준 칸 (기하 · 상 · 계획 수 · 밀도 세대 · 축 · NP) 은 등록 함수가 대조했다 · 같은 시드 E0 는 돌리지 않았다 (1저자 12-09)."*  도구 출력의 한정어 (`limitations`) 에도 같은 근거를 넣었다.  (§5 마지막 줄: U · C 가 같은 SR 을 써도 E0 영향이 상쇄된다고 쓰지 않는다 — 그대로.)
- **Q2** = 시드별 C − U · 평균 · SD (분모 2) 만 — 구간 · t · 범주 없음 (M 은 등록상 보조량 · 문턱 없음).  **Q3** = 12-09 판독 (잡 400600) 과 같은 세 깃발 — `--decided` 때 도구가 영수증 규칙과 맞는지 본다.
- **블록 판**: 새 block.txt md5 = 02f1fc87421f95ad13d1295353d5c535 (489,087 B · 7,816 줄 · 도구 · 감싸개만 바뀜 · 판독 도구 · 관측기 9 파일 = 그대로).  **옛 판** = c8abf2eb351a07cf9154773061150828 (12-09 · `--decided` 없음) — ibb 에 옛 판을 이미 풀었다면 새 판으로 다시 풀어 덮는다 (같은 폴더 `~/mixer_b2_mixing_20261209/`).

## 3. 블록이 하는 것

1. 12-08 판독 도구 (`docs/reviews/mixer_b2_multiseed_20261202/readout_block/mixer_b2_readout.py` · sha256 = 잡 400600 의 도구) 를 바이트 그대로 함께 설치해 그 기계를 쓴다 — 팔 찾기 · 회수 영수증 · 묶음 스트림 · 프레임 자격 · 로그 계약 (등록 또는 RLC-1) · 자격 규칙.  관측기 아홉 파일 = 같은 승인 값.
2. E0 기준 찾기 (`check` · 읽기만): `$HOME` (또는 `--e0-root`) 아래 깊이 9 에서 ① 네 파일 (in.mixer · deck_meta.json · log.liggghts · post/mix_1121000.liggghts) 이 E0 수령 inventory 의 sha256 과 같은 폴더 ② 없으면 e0_full_result.tar.gz (크기 = receipt).  둘 다 없으면 `e0_missing` 으로 멈춘다.
3. 잡 안 E0: 네 파일만 준비 (묶음이면 한 번 스트림하며 해시 = receipt) → 등록 관측기 `_load` (PRECAL_E0 고정 레시피 · 등록 로그 계약 · D13) → 세 격자 기준 분산이 E0 수령 receipt 값과 같아야 한다 (상대 1e-12).  어긋나면 팔을 읽지 않는다 (`e0_unavailable`).
4. 잡 안 팔 (6 프로세스): 12-09 판독과 같은 자격 + **12-09 판독 결속** (프레임 목록 해시 · 쓴 101 장 · 제어 파일 · id/type/radius · 상별 수 · 두 접촉 평균 — 하나라도 다르면 `readout_binding`) → `qualify_reference` (Q1 규칙) → `_metrics` 그대로 → 프레임마다 M 식 · 평균 · SD 재계산 대조.

## 4. 명령 (1저자)

0. **블록 옮기기** (약 484 KB · 붙여넣기 대신 파일): WSL 에서
   `scp -P <포트> docs/reviews/mixer_b2_multiseed_20261202/mixing_block/block.txt <사용자>@<주소>:~/block_mb2mix.txt`
   ibb 에서 `md5sum ~/block_mb2mix.txt` = 02f1fc87421f95ad13d1295353d5c535 (이 폴더의 block.txt · 12-09 새 판 · 옛 판 c8abf2eb351a07cf9154773061150828 은 쓰지 않는다) 인지 본 뒤 `bash ~/block_mb2mix.txt` — 설치 · md5 게이트 · `check` 까지 (잡을 내지 않는다).
1. `check` 화면 (값 없음): `CHECK_ARM` 여섯 줄 · `CHECK_E0 source=folder|archive|missing …` · `CHECK_TOOLS` · `CHECK_ENV` · `CHECK_QUEUE` (같은 이름 `mxb2mix` · cpu-60 사용) · `CHECK_DISK` · 끝 줄 `CHECK_OK arms=6 e0=…` 또는 `STOP codes=…` · 그 다음 줄 = `next (only after the first author's GO; rules decided 2026-12-09) = bash ~/mixer_b2_mixing_20261209/mb2mix.sh start --decided`.
2. **1저자 GO 뒤** 한 줄 (규칙 = §2-1 의 12-09 결정):
   `bash ~/mixer_b2_mixing_20261209/mb2mix.sh start --decided`
   (= `start --e0-seed exempt --seed-summary paired --b2s3c na --resumed-log rlc1 --count-rule observer` · 화면 `START_OK … source=decided-2026-12-09 decided=yes`)
   → 다시 check · 같은 이름 잡 없음 · cpu-60 사용 + 6 ≤ 60 일 때만 `sbatch --parsable --no-requeue --partition=cpu --qos=cpu-60 --nodes=1 --ntasks=1 --cpus-per-task=6 --time=0-03:00:00 --job-name=mxb2mix` 하나 · 두 번째 `start` 는 `previous_run` 으로 거부 (`--again` = 새 시도).
3. `bash ~/mixer_b2_mixing_20261209/mb2mix.sh status` → 끝나면 `show` (`MIX_E0` · `MIX_ARM` 여섯 줄 · `MIX_PAIRS` · 출력 sha256 · `OUT_TGZ`) → `out.tgz` 하나를 WSL 로 옮겨 Claude 세션에 올린다.  값은 그때 처음 연다.

- 출력 (`runs/<시각>_<시도>/out/`): `e0.json` (E0 자격 · 기준 분산 · receipt 대조) · `arms/<팔>.json` (자격 · 12-09 결속 · 격자마다 S0 · SR · 프레임별 M 과 칸 통계 · 평균 · SD · QC) · `mixing.json` (팔 표 · Q2 규칙대로 C − U · 시드 요약 · 한정어) · `receipt.json` · `SHA256SUMS`.

## 5. 시험 · 확인 못 한 것

- 시험 (`python3 scripts/test_mixer_b2_mixing.py [--python <3.8>]` · 전부 SYNTHETIC): 도구 전 **0/36** → 도구 뒤 **72/72** (Python 3.11.18 · numpy 2.4.6 · scipy 1.17.1) · **72/72** (Python 3.8.20 · numpy 1.24.4 · scipy 1.10.1).  세 격자가 서로 다른 값을 내게 만든 프레임에서 M = 시험 안 독립 재계산.  도구 변이 10 개 (격자 이름 뒤바꿈 · SR 을 자기 t₀ 로 · refuse 무시 · 12-09 결속 둘 제거 · E0 receipt 대조 제거 · E0 묶음 해시 대조 제거 · 화면에 값 · C − U 부호 · t 값) = 10/10 잡힘.
- **12-09 `--decided` (시험 먼저)**: 새 점검 12 개 (D1–D11 · X5) 를 먼저 넣고 옛 도구에서 돌림 = 11 개 실패 (D2 = "결정이 기본값이 되지 않았다" 를 지키는 칸이라 옛 도구에서도 통과) → 도구 고침 뒤 **84/84** (Python 3.11.18 · numpy 2.4.6 · scipy 1.17.1) · **84/84** (Python 3.8.20 · numpy 1.24.4 · scipy 1.10.1) · 고치기 전 판도 같은 조건에서 72/72.  새 코드 변이 8 개 (결정 값 바꿈 · 충돌 검사 뺌 · decided_match 늘 참 · 판독 영수증 결속 뺌 · 영수증 출처 칸 뺌 · 출처 표지 안 적음 · 면제 근거 한정어 뺌 · check 다음 줄에서 --decided 뺌) = 8/8 잡힘.  ⚠ 이 컨테이너의 루트 디스크 여유가 약 1.5 GB 라 도구의 디스크 관문 (2 GB + 자료) 에 시험 대부분이 걸린다 (`/tmp` 에서 35/57) — 시험 임시 폴더를 tmpfs 에 두고 (`TMPDIR=/dev/shm/<폴더>`) 돌렸다.  관문 자체는 바꾸지 않았다.
- **건식 start (서버 없음 · 12-09)**: 빈 합성 HOME (팔 · E0 · Slurm 없음 · 가짜 sbatch = 부르면 기록하고 거절) 에 옛 판 · 새 판 블록을 풀어 봄 — 옛 판: `start` = `rules_missing` · `start --decided` = 모르는 인자 · 긴 꼴 = `e0_missing,missing` 에서 멈춤.  새 판: `start` = 그대로 `rules_missing` · `start --decided` 와 긴 꼴 = `rules_missing` 없이 `e0_missing,missing` (자료가 없어서) 에서 멈춤 · `--decided --seed-summary paired-t` = `rules_conflict` · `selfcheck` = `SELFCHECK_DECIDED … readout_rules_1209=same` · sbatch 부름 0 · 시도 폴더 0.  합성 여섯 팔 + 가짜 Slurm 에서는 `start --decided` 가 잡 하나를 내고 끝까지 돈다 (D4–D7).
- ibb 에 E0 가 아직 있는지 · 어디인지 [미확인] — 수령 기록에 삭제 기록은 없다.  없으면 네 파일 (약 24 MB) 을 ibb 의 한 폴더에 같은 꼴로 두고 (in.mixer · deck_meta.json · log.liggghts · post/mix_1121000.liggghts — 마지막은 post/ 아래) `--e0-root <그 폴더>` (check · start 둘 다).
- 실제 E0 로그 · 덱이 등록 관측기를 통과하는가 — E0 파일럿 관측이 같은 관측기로 OK 였다 [관찰 · `docs/data/mixer_e0_pilot_20261116_return/README.md` §3].  ibb 의 같은 파일로는 아직 [미확인].
- 시간 [추정] — 12-09 판독 (잡 안 223 s) 과 비슷 + E0 준비 (폴더면 수 초 · 묶음이면 약 26 GB 를 풀며 읽어 수 분).  한도 3 h.
- `exempt` 에서 SR 은 다른 시드의 침대 값이다 — U · C 가 같은 SR 을 써도 E0 영향이 상쇄된다고 쓰지 않는다 (M 은 S0 와 SR 을 함께 쓴다).
