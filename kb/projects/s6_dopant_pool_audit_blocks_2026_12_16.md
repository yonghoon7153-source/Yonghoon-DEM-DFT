---
title: S6 도펀트 풀 감사 — gabia MP 받기 블록 (우주배터리 · HTCS 하위 가지)
date: 2026-12-16
updated: 2026-12-16
tags: [우주배터리, htcs, s6, dopant-pool, materials-project, gabia, block]
status: gabia 받기 끝 (12-16 · 016c90db5) · 판독은 결정 비준 뒤
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: prescriptive
evidenceScope: single-source
---

# S6 도펀트 풀 감사 — gabia MP 받기 블록

- 카드 `db/properties/dopant_pool_audit_card_2026_12_16.json` · 결정 `D-2026-12-16-s6-dopant-pool-audit` (proposed) · 도구 `tools/cascade/dopant_pool_audit.py`.
- 받기는 **규칙과 무관한 상위집합**이에요 — 계열 일곱 (O · F · Cl · Br · I · N · S) 마다 '원소가 정확히 둘이고 그 계열 원소를 포함' 하는 MP 문서 전부 · 필드 아홉 · DB 판.
  그래서 비준 전에 돌려도 돼요. 규칙을 거는 판독 (`audit`) 은 결정이 active 이고 카드 해시가 같을 때만 돌아요 (도구가 막아요).
- 허브 `kb/projects/space_battery_track_2026_11_29.md` §4 · §6 · 개념 `kb/concepts/htcs.md`.

## 블록 — gabia (MP 조회만 · 계산 아님)

**MP 조회만 (gabia CPU · 계산 · QE 아님 · 단계마다 timeout · 길어야 1,500 초)**.

- 돌리기 전: `tmux new -A -s s6` (끊겨도 남게) → 이 셸에 MP 키가 없으면 `export MP_API_KEY=…` 를 **따로 한 줄로** (키를 채팅 · 파일에 넣지 않아요 · 블록은 키 값을 찍지 않아요) → 블록.
- ① worktree `/data/work/wt_s6` (있으면 그 worktree 에서 받고 바꿔요) · ② 지문 둘 (도구 · 카드) · ③ 키 · uma env (mp-api · requests) · 올릴 폴더가 비었나 ·
  ④ 받기 (계열마다 한 줄 `X: 문서 N` · 끝에 `MP <판> · UA 고정 요청 N 건`) · ⑤ 꼴 검사 + SHA256SUMS (계열별 문서 수만 · 규칙은 안 걸어요) ·
  ⑥ 원자료에 경로 · 주소 · 기계 이름 꼴이 없나 · ⑦ 저장소로 옮기고 해시 다시 확인 · 커밋 → 받기 → 얹기 → 푸시.
- 걸리면 그 자리에서 멈추고 아무것도 올리지 않아요 (키 없음 · 지문 다름 · 빈 계열 · UA 0 건 · DB 판 없음 · 필드 없음).

```bash
set +H; echo "MP 조회만 (gabia CPU · 계산 · QE 아님 · 단계마다 timeout · 길어야 1500 초)"
B=claude/friendly-meitner-lldvar; MAIN=/data/work/repo; W=/data/work/wt_s6; PY=/data/apps/miniforge3/envs/uma/bin/python; R=/data/work/runs/s6_mp_$(date +%m%d_%H%M%S); O=db/raw/dopant_pool_audit_2026_12_16/gabia
( echo "== ① 판 받기 — worktree $W (있으면 그 worktree 에서 받고 바꾼다)" \
 && if [ -e $W ]; then git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD; else git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --detach $W FETCH_HEAD; fi \
 && git -C $W log --oneline -1 | cut -c1-90 \
 && echo "== ② 지문 — 도구 · 카드" \
 && ( cd $W && printf '%s\n' \
   "2566b067f54eeba7f5c2ffad6563f1c624668a741941acb120f7b7c0e2aecca6  tools/cascade/dopant_pool_audit.py" \
   "e7a9937875e416c12c739bf1275e2bcfce97f4a2c31f2a120a339acd1392431c  db/properties/dopant_pool_audit_card_2026_12_16.json" \
   | sha256sum -c --quiet - ) && echo "  ✓ 둘" \
 && echo "== ③ MP 키 (값은 안 찍는다) · uma env · 올릴 폴더가 비었나" \
 && { [ -n "${MP_API_KEY:-}${PMG_MAPI_KEY:-}" ] || { echo "⛔ MP_API_KEY 가 이 셸에 없다 — 'export MP_API_KEY=…' 를 따로 한 줄로 친 뒤 이 블록을 다시 (키는 채팅 · 파일에 넣지 않는다)"; false; }; } \
 && timeout 120 $PY -I -c "import mp_api.client, requests; from importlib.metadata import version as v; print('  mp-api', v('mp-api'), '· requests', v('requests'))" \
 && { [ ! -e $W/$O ] || { echo "⛔ $O 가 이미 있다 — 덮어쓰지 않는다"; false; }; } \
 && echo "== ④ 받기 — 계열 일곱 · 원소 둘 · 브라우저 UA (로그 $R/fetch.log)" \
 && mkdir -p $R && ( cd $R && timeout 1200 $PY -I $W/tools/cascade/dopant_pool_audit.py fetch --out $R/mp > $R/fetch.log 2>&1; rc=$?; grep -aE '문서|UA 고정|⛔' $R/fetch.log | tail -n 9; exit $rc ) \
 && echo "== ⑤ 꼴 검사 (규칙은 안 건다) · SHA256SUMS" \
 && timeout 120 $PY -I $W/tools/cascade/dopant_pool_audit.py sums $R/mp \
 && echo "== ⑥ 새는 것 — 경로 · 주소 · 기계 이름" \
 && { ! grep -rlaE '/data/|/root|/home/|([0-9]{1,3}\.){3}[0-9]{1,3}' $R/mp && ! grep -rlaF "$(hostname)" $R/mp || { echo "⛔ 원자료에 경로 · 주소 · 기계 이름 꼴이 있다 — 올리지 않는다"; false; }; } && echo "  ✓ 없음" \
 && echo "== ⑦ 저장소로 옮김 — $O" \
 && mkdir -p $W/$O && cp $R/mp/* $W/$O/ && ( cd $W/$O && sha256sum -c --quiet SHA256SUMS ) && echo "  파일 $(ls $W/$O | wc -l) 개 · 해시 맞음" \
 && echo "== 끝 — 다음 줄의 푸시가 자격 증명을 묻는다" \
) && cd $W && git add $O && git commit -q -m "space HTCS S6: gabia MP binary snapshot (7 anion families, rule-independent superset)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01QtbBQvJTvwH5CtkzA6CTzs" && git fetch -q origin $B && git rebase -q FETCH_HEAD && git push origin HEAD:$B || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

- 화면: `== ①` … `== 끝` · ④ 계열마다 `X: 문서 N` 과 `MP <판> · UA 고정 요청 7 건 · 값 없는 필드 …` · ⑤ `MP <판> · 계열별 문서 … · 합 (id 중복 제거) N · … · SHA256SUMS 맞음`.
- ④ 는 MP 응답 속도에 따라 몇십 초에서 몇 분이에요. 조용해도 정상이에요 (진행은 `tail -f $R/fetch.log`).
- 끊겼을 때: ④ 의 파이썬은 `timeout` 이 따로 프로세스 그룹을 만들어 고아로 끝까지 돌 수 있어요 (길어야 1,200 초). 정리는 **그 런 폴더 이름으로만** (`pkill -f "<그 런 폴더>/mp"` · 공용 이름 금지) · 다시 돌리면 새 런 폴더를 써요.

## 가짜 홈 시험 (12-16 · 여기)

- 가짜 `/data/work` (bare 원격 · 메인 clone · uma env 대신 venv + 가짜 `mp_api` (계열마다 문서 몇 개 · 요청은 가짜 어댑터로 가서 UA 셈만 오른다)) 에서 블록을 경로만 바꿔 돌렸어요.
  저장소는 도구 · `cascade_ids.py` · 카드 세 파일만 담은 씨앗이에요 (3 GB 전체 clone 대신).
- **양성** — ① 판 받기 → ② 지문 둘 ✓ → ③ 키 · env (`mp-api 0.0.0+fake`) · 빈 폴더 → ④ 계열 일곱 줄 + `UA 고정 요청 7 건 · 값 없는 필드 {'energy_above_hull': 1}`
  → ⑤ 합 (id 중복 제거) 8 · SHA256SUMS 맞음 → ⑥ ✓ 없음 → ⑦ 파일 9 개 · 해시 맞음 → 가짜 원격에 푸시 (파일 9 개 · meta.json 에 경로 0).
- **음성 일곱 — 다 멈췄고 원격은 그대로** (푸시 0):

  | 넣은 잘못 | 멈춘 단계 | 찍힌 줄 |
  |---|---|---|
  | MP 키 없음 | ③ | `MP_API_KEY 가 이 셸에 없다` |
  | 블록의 도구 지문 한 글자 다름 | ② | 지문 다름 → 멈춤 |
  | 성공 뒤 같은 블록 다시 (올릴 폴더 있음) | ③ | `… 가 이미 있다 — 덮어쓰지 않는다` (원격은 첫 푸시 그대로) |
  | MP 요청이 HTTP 를 안 탐 (UA 셈 0) | ④ | `UA 고정 요청 0 건 — UA 를 확인 못 해 무효로 둔다` |
  | 원자료에 `/home/…` | ⑥ | `원자료에 경로 · 주소 · 기계 이름 꼴이 있다 — 올리지 않는다` |
  | 원자료에 이 기계 이름 | ⑥ | 같음 |
  | 원자료에 IP 꼴 | ⑥ | 같음 |

- 도구 `--selftest` 62/62 · 표적 변이 27/27 빨간불 (첫 판 26/27 — '비금속 허용' 이 살아남아 합성 문서에 SeO₂ 를 넣고 다시).
- ⚠ **여기서 못 본 것** — 진짜 MP (계열마다 문서 수 · `num_elements` 인자 · Cloudflare 가 이 UA 를 받는지 · 걸리는 시간) 와 gabia uma env 의 `mp_api` 판.
  블록이 ③ 에서 판을 찍고 ④ 에서 인자 · UA 셈을 확인하니, 사용자가 돌린 화면으로 판정해요.
  ⚠ 첫 음성 묶음은 시험 함수가 키를 안 넘겨 셋이 ③ 에서 멈췄어요 (표적이 아닌 곳) — 키를 넘겨 다시 돌린 결과가 위 표예요.

## 실행 기록 — gabia 12-16 (사용자 실행)

- 런 폴더 `s6_mp_1216_201345` (gabia 시계) · 단계 ①–⑦ 다 통과 · 커밋 `016c90db5` (블록이 만든 커밋 · 꼬리말 있음).
- **MP 2026.09.28** · 계열별 문서 O 2548 · F 546 · Cl 430 · Br 319 · I 456 · N 917 · S 1044 · 합 (id 중복 제거) **6110** · UA 고정 요청 13 건 · 필드 9 다 있음 · 값 없는 필드 없음.
- 여기서 다시 봤어요 (12-16): `verify` 같은 수 · SHA256SUMS 맞음 · 경로 · 주소 꼴 0. 규칙을 거는 판독 (`audit`) 은 아직 안 돌렸어요 — 결정이 proposed 라 도구가 막아요.

## 판독 기록 — 12-22 (본 세션 · 결정 active 뒤) · S6 닫힘

- 결정 `D-2026-12-16-s6-dopant-pool-audit` active (사용자 12-21 '다 권고대로') · 카드 sha256 `e7a99378…` = 결정의 card_sha256 · 도구 sha256 `2566b067…` = 블록 핀 · `verify` 다시 같음 (MP 2026.09.28 · 6110 · SHA256SUMS 맞음).
- `audit` → `db/properties/dopant_pool_audit.json` — 이 파일의 커밋으로 S6 은 닫혀요 (카드 §9). 기본 설정 = 일곱 계열 · 91 명단 · 쌍 · hull ≤ 1e-6 · 독성 여섯 뺌.

| 단계 | ① N_auto | ② 겹침 (91 ∩ 자동) | ③ 자동에만 | ④ 명단에만 |
|---|---|---|---|---|
| 쌍 (판정 단계) | 387 | 82 | **305** | 8 |
| 화합물 | 731 | 82 | 649 | 9 |
| 원소 | 58 | 35 | 23 | 2 |

- **판정: ③ 305 ≥ 10 → '누락이 열 이상 — §2c(b) 를 1 순위로 올릴 근거'** (라벨일 뿐 · 풀을 넓히는 계산은 사용자가 따로 정해요) · 규모 N_auto 387 → '10²–10³ 확인'. 결과 전 예상 (카드 §4 '거의 확실히 ③ ≥ 10') 과 같아요.
- ③ 원소 23: 알칼리 셋 (K · Rb · Cs) · 란타넘족 열 (Ce · Pr · Eu · Tb · Dy · Ho · Er · Tm · Yb · Lu) · 백금족 여섯 (Ru · Rh · Pd · Os · Ir · Pt) · Au · Re · Bi · Te — 카드 §4 의 예상 목록에 Re 가 더해졌어요. 쌍 305 목록은 json `primary_lists.pair.auto_only`.
- ④ 이유: 쌍 8 = Li–X 일곱 (호스트 Li) + As–S (독성 목록 As). 화합물 단계는 여기에 **CrO₃** 하나가 더해져요 (MP hull 위가 아님 · 최저 E_hull 0.046 eV/atom · 같은 조성 11 문서). 명단의 나머지 쌍은 다 hull 위 화합물이 있어요.
- 민감도 (변형 96 줄 · json `variants`): ③ 쌍은 일곱 계열이면 266–342 (안정 문턱 · ICSD · 독성 제외 여부와 무관) · 세 계열 (O · F · Cl · 로드맵 문구) 이면 102–130 · 47 부분집합과 견주면 119–381 → 어느 변형에서도 ≥ 102 라 판정이 안 바뀌어요.
- 인용: citable false · 허용 문장은 카드 §5a 꼴만 — *'규칙 R1–R7 (MP 2026.09.28) 로 뽑은 안정 이원 화합물은 쌍 387 개 · 그중 cascade 91 명단이 덮는 것 82 개'* · 금지는 §5b 그대로 (json `금지` 칸): N_auto 를 '스크리닝한 후보 수' 로 · ③ 을 '좋은 도펀트를 놓쳤다' 로 · hull 위를 합성 가능 · 무독성으로 쓰지 않아요.
- ⚠ 카드 파일의 `status` 칸은 'proposed — 규칙 초안' 그대로예요. 결정이 카드를 sha256 으로 묶고 있어서, 고치면 다음 판독이 멈춰요. 상태는 결정 원장 (active) 이 정본이에요.
- ⏭ 다음: 우주 HTCS 카드 초안 (proposed). 이 목록이 HTCS 요소 1 (후보 라이브러리) 의 재료예요. S6 재개는 카드 §9 의 두 경우뿐이에요 (MP 판이 바뀌고 HTCS 카드가 새 판을 요구할 때 · 무효 조건이 뒤에 드러날 때).
