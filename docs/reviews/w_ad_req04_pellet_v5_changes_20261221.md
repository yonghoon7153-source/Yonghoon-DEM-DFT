# W_ad 요청문_04 ③ 펠릿 등록 초안 v5 — 지도 (결정 자리 · 사전 공격 자리 · agy 원문 정렬 · 새 숫자 출처 · 산술 명령 · 찾은 오류)

판 12-21 · 짝 = 등록 초안 v5 `docs/reviews/w_ad_req04_pellet_prereg_draft_v5_20261221.md` (이하 v5) · 개발 자료 · 결과 0 건 · 실행 0 · 봉인 아님 · F0 승인 아님

> 이 파일 = v5 가 'v5 지도' 로 가리키는 곳 (v5 L6 · L12 · L15 · §13 L580 · §14-0 L618).  규칙은 v5 에만 있다 — 이 지도와 v5 가 어긋나면 v5 가 앞서고 이 지도를 고친다.
> 줄 번호 = v5 이 판 기준 (679 줄 · 165,605 바이트 · 파일 sha256 191b048c7dc3698e2a7206fad36adecb28c74507970489d4cc4d5f2d32b6733b) · v4 = `docs/reviews/w_ad_req04_pellet_prereg_draft_v4_20261221.md` (610 줄 · 바이트 그대로 · 파일 sha256 6c7515adabf798555ccff467cf5798308dc43eb31781385ab4f30abedf526f36 = 커밋 `33ae9d963` 의 판 + 12-21 15:45 표지 두 줄 (v4 L255 · L489 · 커밋 `ca4d1ec89`) = 지금 트리의 v4).
> 짝 문서: v4 지도 = `docs/reviews/w_ad_req04_pellet_v4_changes_20261221.md` · 사전 공격 보고 = `docs/reviews/w_ad_req04_pellet_v4_preattack_20261221/REPORT.md` (반입 `cf2c437f6` · 출력 = `docs/reviews/w_ad_req04_pellet_v4_preattack_20261221/out/pa4_cases.txt` · `docs/reviews/w_ad_req04_pellet_v4_preattack_20261221/out/pa4_sections.txt`) · agy 원문 = `docs/reviews/agy_review_req04p_v3_20261221.md` (반입 `b1a025974`) · 대조 문서 = `docs/reviews/fixplan_req04p_v4_agy_fulltext_check_20261221.md` · 고침 계획 = `docs/reviews/fixplan_req04p_v4_20261221.md` · Codex 판정문 = `docs/reviews/codex_review_req04p_v3_20261221.md` · 러너 = `scripts/req03_trackb_pellet_runner.py`.  v5 를 고치면 이 지도의 줄 번호를 다시 센다.
> 만든 법: v5 = v4 위의 정확 치환 77 개 (치환마다 v4 에서 정확히 한 번 맞아야 하고 0 번 · 두 번 이상이면 멈춘다 · 적용할 때 다시 한 번 센다 · 끝나면 v4 바이트를 다시 대조 · 치환 도구는 리포 밖) — 610 줄 → 679 줄 (+69).  바뀐 글자 전부 = v4 ↔ v5 를 `git diff --no-index` 로 대면 보인다.  절 머리로 나눠 대면 글자 같은 절 29 · 다른 절 19 (머리 · §0-1 · §0-2 · §4 · §4-1 · §5 · §6-3-1 · §6-3-2 · §6-3-3 · §7-2 · §7-3 · §7-4 · §8-2 · §8-3 · §10 · §11 · §12 · §13 · §14) · 새 절 3 (§0-0 · §11-5 · §14-0) · 없어진 절 0 — v5 §14-0 의 행 · L618 의 '글자 같은 절' 목록과 같다 [우리 확인].

---

## 1. 줄 지도

### 1-1. 1저자 결정 → v5 자리

| 결정 | 정한 것 (v5 머리 L8 · §11-5 L519–L530) | v5 자리 (절 · 줄) |
|---|---|---|
| 1저자 Q1 (16:3x · `PA4-01`) | S4 정착에 (ㄹ) — 유지 끝 기록 (k = 100) 의 P_plate ∈ [0.99, 1.01] P_op · (ㄱ)(ㄴ)(ㄷ) 그대로 | 머리 L8 · §0-0 L29 · §4 L135 · §4-1 L158 · §6-3-2 L248 · §7-3 L325 · §7-4 L332 · §11-5 L523 · §12 L551 · §14-0 L599 |
| 1저자 Q2 (16:3x · `PA4-05`) | 뺀 결합의 사유를 전부 (`exclusion_reasons` = 사유 목록) · 출처 사유가 하나라도 있으면 그 결합 = 출처 무리 (그 칸 HOLD) · 기하 사유만 = v4 대로 수 · 몫 (상한 없음) | 머리 L8 · §0-0 L29 · §6-3-2 L249 · §6-3-3 L272 · §7-3 L325 · §7-4 L337 · §11-5 L524 · §14-0 L605 |
| 1저자 Q3 (16:3x · v5 범위) | P1 둘 + 값 중립 P2 다섯 + P3 한 줄씩 + F0-7 (`PA4-03`) · `PA4-06` = 알려진 한계 (고치지 않음) | 머리 L8 · §0-0 L30 · §8-2 L383 · §10 L431 · §11 L452 · §11-5 L525 · §12 L554 · §14-0 L610 |
| 18:2x — 판정선 제안 둘 | 판 힘 평형 ≤ 1 % · KE/U_bond ≤ 10⁻⁴ = 판정선으로 넣지 않고 기록 열 그대로 · KE 기록 열에 한계 한 줄 | §4-1 L158 · §7-3 L325 · §11-5 L526 · §12 L551 · §14-0 L600 |
| 18:2x — (바) t_f 하한 | 비준값 0.01 P_op 그대로 (agy 원문 P1-03 의 0.1 P_op 안 씀) | §6-3-3 L261 · §11-5 L527 · §14-0 L606 |
| 18:2x — G-S4-6 · 분위법 | 기하 사유 상한 없음 · 분위법 = 비준 그대로 (v4 L255 = v5 L271 의 ⌈n k / 100⌉ 번째) | §7-4 L337 · §11-5 L528 |
| 18:2x — G-S4-4 RMS | RMS 분모의 비 = 기록 열 (판정에 안 씀) | §7-3 L325 · §7-4 L335 · §11-5 L529 · §14-0 L609 |
| 빈칸 일곱 | v4 Q7 비준값 그대로 · agy 의 다른 후보 둘 = 민감도 칸에 [agy 후보] 로만 | 머리 L8 · §0-0 L31 · §11-5 L530 · §13 L568 · L570 |

`PA4-01` 의 반례 둘 → v5 (출력 줄 = §4):

- ① 유지 끝 기록 하나만 −4.9 % (나머지 100 기록 = P_op · 사전 공격 Q1-b): 창 평균 0.999515 · 반쪽 평균 차 9.6125 × 10⁻⁴ (< 10⁻³) → v4 식 (ㄱ)(ㄴ)(ㄷ) 통과 = 정착 · v5 는 (ㄹ) 가 유지 끝 기록 0.9510 P_op 을 대역 밖으로 잡아 미정착 (N/A) [우리 산술 · 출력 3 줄].  −3.0 % 도 같고 (출력 2 줄) −5.1 % 는 v4 식에서도 (ㄷ) 로 걸린다 (출력 4 줄).  닫는 자리 = §4-1 L158 (ㄹ) · §7-4 L332.
- ② 지속 ±20 % 진동 (사전 공격 Q1-c): v5 격자에서 사전 공격이 고른 위상 (T 1,740 걸음 · φ −3.1241) 은 (ㄷ) 로도 걸리지만 (반쪽 평균 차 2.6016 × 10⁻³ · 출력 5 줄), 주기마다 반쪽 평균 차를 정확히 0 으로 만드는 위상이 둘씩 있다 (출력 9–14 줄).  A 0.20 · T 1,000–6,000 걸음 (10 걸음 간격) 을 훑으면 (ㄱ)(ㄴ)(ㄷ) 통과 430 개 가운데 (ㄹ) 가 426 개를 잡고 4 개는 넷 다 통과한다 (T 1,250 · 1,540 · 유지 끝 기록 0.9959–1.0041 P_op · 출력 15 줄) · 위상을 맞춘 ±50 % (T 5,000) · ±90 % (T 2,500) 진동도 넷 다 통과 (출력 7–8 줄).  ⇒ (ㄹ) 는 유지 끝 기록만 ±1 % 안인 지속 진동을 못 잡는다 — v5 는 판정선을 더하지 않고 (1저자 18:2x) KE 기록 열의 한계 한 줄과 짝지어 적는다 (§4-1 L158 · §12 L551 · 사인 가정 통과 위상 몫 2·arcsin(1/A)/π = A 20 % 에서 0.0318 · A 2 % 에서 0.3333 · 출력 16–17 줄).

### 1-2. 사전 공격 `PA4-01`–`PA4-16` → v5 자리

> 등급 · 상태 = 원장 (읽기만 · 01 · 05 = P1 · 02–04 · 06–09 = P2 · 10–16 = P3 · 06 = wontfix · 나머지 open).  성격: **값 바뀜** = 판정 · 넘김이 바뀔 수 있는 규칙 · **값 중립** = 판정선 · 값은 그대로 두고 정의 · 열 · 표지 · 한계 문장만 · **wontfix** = 고치지 않고 한계로 적음.  머리 L3 · L6 은 `PA4-01`–`PA4-16` 범위로만 들어 있어 아래 자리에서 뺐다 (`PA4-14` 는 머리가 제 자리).

| PA4 | 등급 | 성격 | v5 처분 (한 줄) | v5 자리 (절 · 줄) |
|---|---|---|---|---|
| `PA4-01` | P1 | **값 바뀜** | (ㄹ) 유지 끝 기록 P_plate ∈ P_op ± 1 % (1저자 Q1) · 남는 진동 = KE 한계 줄 | 머리 L8 · §0-0 L29 · §4 L135 · §4-1 L158 · §6-3-2 L248 · §7-3 L325 · §7-4 L332 · §11-5 L523 · §12 L551 · §14-0 L599 |
| `PA4-02` | P2 | 값 중립 | 기록 걸음 s₀ + 100 k (k = 0 … 100) · 기대 101 · 반쪽 소속 (k = 50 공유 · 51 기록씩) · 기록 평균 · 일찍 멈춘 런 = N/A (O12) | §4-1 L158 · §6-3-2 L248 · §7-3 L325 · §7-4 L332 · §11 L453 · §12 L551 · §14-0 L600 |
| `PA4-03` | P2 | 값 중립 | F0-7 결합 침대 S4 유지 기술 시험 (통과 선 없음 · 판정선 · 유지 길이 · 연장 없음 · 재시도 0 그대로 · O11) · (ㄹ) 기록 잡음 줄 | §0-0 L30 · §4-1 L158 · §8-2 L383 · §10 L431 · §11 L452 · §11-5 L525 · §12 L551 · §14-0 L610 · L612 |
| `PA4-04` | P2 | 값 중립 | 재구성 시험 짝 = 네 성분이 모두 0 아닌 짝 · O5 '0 제외' = 성분 단위 | §6-3-1 L238 · §8-2 L377 · §11 L446 · §14-0 L604 |
| `PA4-05` | P1 | **값 바뀜** | 사유 목록 · 출처 우선 무리 (1저자 Q2) · 하나 담는 꼴 = `exclusion_unreported` | 머리 L8 · §0-0 L29 · §6-3-2 L249 · §6-3-3 L272 · §7-3 L325 · §7-4 L337 · §11-5 L524 · §14-0 L605 |
| `PA4-06` | P2 | wontfix | W 점검이 S4 파단 1 건으로 0 회가 될 수 있다 · S4 값을 판정하지 않는 보조 구현 점검 (넘으면 G-S4-4 HOLD · 짝 없으면 표지만 = v4 그대로) | §0-0 L30 · §11-5 L525 · §12 L554 · §14-0 L614 |
| `PA4-07` | P2 | 값 중립 | normal_only = F_n 만 쟀거나 나머지 셋 가운데 하나라도 N/A (τ_t 만 N/A → 통과 아님) | §7-3 L325 · §7-4 L335 · §14-0 L608 · L609 |
| `PA4-08` | P2 | 값 중립 | 단위 환산 (micro 응력 1 단위 = 10⁻³ MPa) · σ̄_zz ↔ −p_vir 부호 · 상대 차 ≤ 10⁻⁶ (O13 · `tf_unit_check`) | §6-3-3 L261 · §7-3 L325 · §11 L454 · §12 L556 · §14-0 L606 |
| `PA4-09` | P2 | 값 중립 | η_n 민감도의 '다르다' = 통과 칸의 판정이 바뀜 | §8-2 L378 · §13 L567 · §14-0 L610 · L615 |
| `PA4-10` | P3 | 값 중립 | 연쇄 N/A 는 2.5 미정착에만 (`no_hold_end_dump` 는 연쇄 안 함 · 둘 다 미정착이면 3.0 = `prior_hold_unsettled` + 제 판정은 `na_reason`) | §4-1 L158 · §7-4 L332 · §14-0 L600 · L609 |
| `PA4-11` | P3 | 값 중립 | 침대 n = 2 의 중앙값 = 분위법의 아래 가운데 · 시드별 값 병기 (O14) | §7-2 L312 · §11 L455 · §14-0 L607 |
| `PA4-12` | P3 | 값 중립 | 기하 사유 = S3 면 · 칸 · S4 증가분 = 정의상 0 (0 아니면 구현 결함 표지 → 1저자) · 경계 결합은 한 번만 | §6-3-2 L249 · §7-3 L325 · §14-0 L605 |
| `PA4-13` | P3 | 값 중립 | n = 0 이면 분위 표지 없음 (칸 = N/A) | §6-3-3 L271 · §7-3 L325 · §14-0 L606 |
| `PA4-14` | P3 | 값 중립 | v4 바탕 v3 (`3075e5f14`) ↔ 두 창이 본 v3 (`c56802b8e`) = v3 L7 한 줄 차 | 머리 L3 · L6 · §14-0 L597 |
| `PA4-15` | P3 | 값 중립 | W 점검 분자 (안쪽 + 경계) ↔ 분모 (안쪽만) 차이 = 보수 쪽 한계 · 분모 = 비준값 그대로 | §7-4 L335 · §12 L555 · §14-0 L609 |
| `PA4-16` | P3 | 값 중립 | 런 요약표 D3 = `internal_only` | §7-3 L322 · §14-0 L608 |

### 1-3. agy 원문 정렬 — 대조 문서 §2 의 'v5 에서' 열 → v5 자리

| 대조 문서 §2 행 (v4 자리) | 'v5 에서' (대조 문서) | v5 자리 |
|---|---|---|
| S3 기준 덤프 (v4 L140) | 결합 목록에 type 을 더함 | §4-1 L156 |
| S4 정착 (v4 L142) | §3 (1저자 결정) | §4-1 L158 (판정선 제안 둘 = 기록 열 · KE 한계 · 18:2x) |
| S4 유지 끝 덤프 (v4 L144) | 없음 | §4-1 L160 (표지만 · v4 가 상위집합) |
| S5 방식 (v4 L145 · O1 L423) | 횡 되먹임 부피 한 줄 | §4-1 L161 |
| S5 KE 척도 (v4 L146 · L521 · L536 ⑤ 앞쪽) | [미확인] → [우리 산술 확인] | §4-1 L162 · §12 L560 · §13 L575 |
| §5 D3 '이중 강성' (v4 L177) | 표지 낱말을 원문대로 · §7-4 에도 | §5 L193 · §7-4 L340 |
| 100 걸음 간격 (v4 L220 · L505 · L514 · L536 ⑤ 뒤쪽) | [미확인] → [우리 산술 확인] · (사) B ≥ 0.5 열 설명에 표지 낱말 | §6-3-1 L236 · §6-3-3 L262 · §12 L541 · L550 · §13 L575 |
| (마) (v4 L244 · 열 L309) | 없음 (이름 그대로) | §6-3-3 L260 (표지만) |
| 방위 구간 (v4 L254) | 없음 | §6-3-3 L270 (표지 + 귀속 차이 한 줄 · §5-1 ①) |
| 분위법의 n_tension = 0 (v4 L255) | 'N/A 만으로 런을 HOLD 하지 않는다' 한 줄 | §6-3-3 L271 |
| G-O 100 MPa (v4 L374) | 없음 | §8-3 L392 (표지만) |
| §13 ⑥ (v4 L536) | §7-4 에 '표지 단 채 넘김' 한 줄 | §7-4 L341 · §13 L575 |
| §13 ⑦ (v4 L536) | [미확인] 걷음 | §13 L575 |
| 머리 (v4 L9 · L12 · L22–L23) · O9 (v4 L431) | 표지 걷음 | 머리 L13 · L17 · §0-1 L38 · L39 · §11 L450 |

표지가 걷힌 v4 19 줄 → v5 줄 (대조 문서 §2 머리의 19 자리 = 본문 14 + 머리 4 + O9 1):

| v4 | L9 | L12 | L22 | L23 | L140 | L142 | L144 | L146 | L177 | L220 |
|---|---|---|---|---|---|---|---|---|---|---|
| v5 | L13 | L17 | L38 | L39 | L156 | L158 | L160 | L162 | L193 | L236 |

| v4 | L244 | L254 | L255 | L374 | L431 | L505 | L514 | L521 | L536 |
|---|---|---|---|---|---|---|---|---|---|
| v5 | L260 | L270 | L271 | L392 | L450 | L541 | L550 | L560 | L575 |

- 셈 [우리 확인]: v4 에서 `grep -n 'agy 요약\|ZIP 반입 전\|ZIP 전'` = 18 줄 ('agy 요약' 17 · 'ZIP 반입 전' 10) + v4 L142 의 'agy 원문 확인 뒤 다시 본다' 1 줄 = 19 (대조 문서의 grep 은 'agy 원문' 도 넣어 같은 19 를 센다 · v4 L146 은 두 낱말 다).  v5 에서 같은 grep = 0 줄 · 위 v5 19 줄은 모두 'agy 원문' 낱말을 단다 · 'agy 원문' 이 든 v5 줄 = 50.  v5 에 '요약 기준' 이 남은 8 줄 (L14 · L17 · L31 · L450 · L587 · L597 · L598 · L601) 은 표지를 걷었다는 서술이다.  '[agy 후보' 가 든 줄 v4 25 → v5 31.
- 대조 문서 §2 표 = 14 행 (L19–L32) · 표 밖의 agy 원문 낱말 하나 ('생존 결합 한정 (… 실질 최소 여유 ≤ 1)' · agy 원문 P1-02 (3) · agy 원문 L64) 는 §6-3-3 L268 에 따로 넣고 §0-0 L31 에 '그 열 밖' 으로 적었다.

### 1-4. 치환 77 개 → v5 줄

> v4 줄 = 치환 앞 글이 든 줄 · v5 줄 = 새 글이 시작하는 줄 (새 줄 수가 2 이상이면 그 줄부터 아래로) · 같은 v4 줄에 치환이 여럿이면 각각 적었다 · 차례 = 치환 도구의 적용 차례 (문서 차례 · P77 만 뒤에 더함).

| # | 이름 | v4 줄 | v5 줄 (새 줄 수) | 무엇 |
|---|---|---|---|---|
| P01 | title | L1 | L1 | 제목 v4 → v5 |
| P02 | status | L3 | L3 | 상태 줄 (바탕 = v4 · 지금 트리의 판 · 결정 · 사전 공격 · 원문 대조 · 열린 것 · `PA4-14`) |
| P03 | order | L5 | L5 | 순서 줄 (사전 공격 · ZIP 반입 뒤 v5 → 좁은 재확인) |
| P04 | what-is-v5 | L6 | L6–L7 (2) | 'v5 가 무엇인가' 새 줄 (견줄 v4 = 지금 트리의 판 · v3 한 줄 차 · `PA4-14`) |
| P05 | decision-v5 | L7 | L8–L9 (2) | 결정 (v5) 새 줄 (1저자 Q1–Q3 · 18:2x · 빈칸) |
| P06 | names-v5 | L8 | L10–L11 (2) | 이름 (v5) 새 줄 (PA4-NN · 1저자 Qn · 18:2x · v5 표지) |
| P07 | basis-v5 | L9 | L12–L13 (2) | 근거 (v5) 새 줄 (연 것 · 새 계산 = 산술뿐) |
| P08 | basis-agy-marker | L9 | L13 | v4 근거 줄의 agy 칸 = 원문 반입 (표지 걷음) |
| P09 | rebuttal-note | L10 | L14 | 반박 줄에 원문 반입 · 원장 한 마디 |
| P10 | guard-v5 | L11 | L15–L16 (2) | 지킴 (v5) 새 줄 |
| P11 | labels-marker | L12 | L17 | 표지 줄 — 요약 기준 표지 걷음 · v5 표지 더함 |
| P12 | s0-1-row1 | L22 | L38 | §0-1 첫 행 — 요약 기준 표지 걷음 |
| P13 | s0-1-row2 | L23 | L39 | §0-1 둘째 행 — 원문 대조 · Q12 · Q13 = v5 에서 닫음 |
| P14 | s0-0 | L18 | L23–L34 (12) | §0-0 새 절 (v5 가 닫는 것 / 닫지 않는 것) |
| P15 | s0-2-open | L38 | L54 | §0-2 열린 것 칸 (O11–O14) |
| P16 | s4-table-row | L119 | L135 | §4 표 S4 행 — (ㄹ) |
| P17 | s3-dump-type | L140 | L156 | S3 기준 덤프 결합 목록에 type |
| P18 | s3-dump-marker | L140 | L156 | 같은 행 표지 (agy 원문 P1-05 (1) 과 같음) |
| P19 | s4-hold-start | L142 | L158 | 유지 시작 s₀ = 100 걸음 기록 걸음 |
| P20 | s4-settle-rule | L142 | L158 | 기록 격자 · 기대 101 · (ㄱ)–(ㄹ) · 연쇄는 미정착에만 |
| P21 | s4-record-columns | L142 | L158 | 판정선 제안 둘 = 기록 열 · KE 한계 한 줄 (18:2x) |
| P22 | s4-holdend-dump-marker | L144 | L160 | 유지 끝 덤프 행 표지 (v4 가 상위집합) |
| P23 | s5-lateral-volume | L145 | L161 | S5 횡 되먹임 부피 (V_bed) 줄 |
| P24 | s5-ke-778 | L146 | L162 | S5 KE 척도 — 7.78 우리 산술 확인 · 원문 낱말 |
| P25 | d3-label | L177 | L193 | §5 D3 표지 '법선 강성 이중 계상 진단' |
| P26 | interval-aliasing | L220 | L236 | §6-3-1 100 걸음 앨리어싱 = 1.3229 주기 확인 |
| P27 | recon-pair | L222 | L238 | 재구성 시험 짝 (네 성분 0 아님 · `PA4-04`) |
| P28 | settle-columns | L232 | L248 | §6-3-2 정착 열 (기록 수 · (ㄹ)) |
| P29 | exclusion-reasons | L233 | L249 | 사유 목록 · 출처 우선 · S4 증가분 0 · 경계 결합 한 번 (`PA4-05` · `PA4-12`) |
| P30 | ub-marker | L244 | L260 | (마) 표지 (agy 원문 P2-02 와 같은 뜻) |
| P31 | tf-units | L245 | L261 | (바) 0.01 P_op 유지 · 단위 · σ̄_zz ↔ −p_vir (`PA4-08` · 18:2x) |
| P32 | cross-report-label | L246 | L262 | (사) '100걸음 표본 하한' 표지 낱말 |
| P33 | survivor-label | L252 | L268 | '생존 결합 한정 (… 실질 최소 여유 ≤ 1)' 표지 |
| P34 | orient-boundary | L254 | L270 | 방위 경계 0.866 ↔ √3/2 귀속 차이 한 줄 |
| P35 | quantile-na | L255 | L271 | 'N/A 만으로 런 HOLD 아님' · n = 0 표지 없음 (`PA4-13`) |
| P36 | raw-reasons | L256 | L272 | 원자료 사유 목록 (`PA4-05`) |
| P37 | seed-median | L296 | L312 | §7-2 n = 2 중앙값 (`PA4-11` · O14) |
| P38 | run-summary-d3 | L306 | L322 | §7-3 런 요약표 D3 = `internal_only` (`PA4-16`) |
| P39 | s4-cols-settle | L309 | L325 | S4 표 열 — 정착 (기록 수 · (ㄹ)) |
| P40 | s4-cols-ke | L309 | L325 | S4 표 열 — 평형 · KE = 기록 열 (18:2x) |
| P41 | s4-cols-geomfrac | L309 | L325 | S4 표 열 — 기하 몫 · S4 증가분 (`PA4-12`) |
| P42 | s4-cols-reasons | L309 | L325 | S4 표 열 — `exclusion_reasons` · 무리 (`PA4-05`) |
| P43 | s4-cols-qflags | L309 | L325 | S4 표 열 — 분위 표지 n = 0 (`PA4-13`) |
| P44 | s4-cols-tfunit | L309 | L325 | S4 표 열 — `tf_unit_check` (`PA4-08`) |
| P45 | s4-cols-wcheck | L309 | L325 | S4 표 열 — normal_only 범위 · RMS 비 (`PA4-07` · 18:2x) |
| P46 | gs4-1 | L316 | L332 | G-S4-1 — (ㄹ) · 연쇄 (`PA4-01` · `PA4-10`) |
| P47 | gs4-4-normal-only | L319 | L335 | G-S4-4 — normal_only 범위 (`PA4-07`) |
| P48 | gs4-4-rms | L319 | L335 | G-S4-4 — RMS 기록 열 · 분모 한정 (18:2x · `PA4-15`) |
| P49 | gs4-6 | L321 | L337 | G-S4-6 — 사유 목록 · 출처 우선 · 기하 상한 없음 (`PA4-05` · 18:2x) |
| P50 | d3-handover-q12 | L324 | L340–L341 (2) | §7-4 D3 표지 + Q12 '표지 단 채 넘김' 줄 |
| P51 | f0-1-recon | L360 | L377 | F0-1 재구성 시험 짝 (`PA4-04`) |
| P52 | f0-2-differ | L361 | L378 | F0-2 '다르다' (`PA4-09`) |
| P53 | f0-7 | L365 | L382–L383 (2) | F0-7 새 행 (`PA4-03` · 1저자 Q3) |
| P54 | go-porosity-marker | L374 | L392 | §8-3 G-O 표지 |
| P55 | cost-v5 | L412 | L430–L431 (2) | §10 v5 가 더한 몫 |
| P56 | s11-title | L417 | L436 | §11 제목 |
| P57 | s11-scope | L419 | L438 | §11 열린 것 범위 (O11–O14) |
| P58 | o5-component | L427 | L446 | O5 '0 제외' = 성분 단위 (`PA4-04`) |
| P59 | o9-closed | L431 | L450 | O9 닫힘 (원문 반입) |
| P60 | o11-o14 | L432 | L451–L455 (5) | O11–O14 새 행 |
| P61 | s11-5 | L494 | L517–L530 (14) | §11-5 새 절 (결정 자리) |
| P62 | lim-aliasing | L505 | L541 | §12 앨리어싱 줄 표지 |
| P63 | lim-132 | L514 | L550 | §12 1.32 = 우리 산술 확인 |
| P64 | lim-settle | L515 | L551 | §12 정착 한계 — (ㄹ) · KE 한계 · 울림 · (ㄹ) 잡음 |
| P65 | lim-wcheck-units | L517 | L553–L556 (4) | §12 `PA4-06` · `PA4-15` · `PA4-08` 한계 |
| P66 | lim-778 | L521 | L560 | §12 7.78 낱말 |
| P67 | blank-zero | L524 | L563 | §13 ⬜ 0 유지 줄 |
| P68 | blank-etan | L528 | L567 | §13 η_n 민감도 '다르다' (`PA4-09`) |
| P69 | blank-slope-agy | L529 | L568 | §13 제하 기울기 창 민감도 [agy 후보] |
| P70 | blank-s6-agy | L531 | L570 | §13 S6 속도 대조 침대 민감도 [agy 후보] |
| P71 | unconfirmed-list | L536 | L575 | §13 [미확인] ⑤–⑦ 걷음 |
| P72 | filled-v5 | L539 | L578–L579 (2) | §13 v5 가 새로 채운 칸 줄 |
| P73 | ledger-v5 | L540 | L580–L581 (2) | §13 원장 줄 (v5) |
| P74 | s14-title | L542 | L583 | §14 제목 |
| P75 | s14-row | L546 | L587–L588 (2) | §14 판 기록 표 v5 행 |
| P76 | s14-0 | L551 | L593–L620 (28) | §14-0 새 절 (v4 → v5 바뀐 곳) |
| P77 | rebuttal-prev-round | L10 | L14 | 반박 줄 — 지난 회차 agy 처분 수 (8 · 4) 원문 확인 |

---

## 2. P1 → v5 가 고칠 문장을 넣은 곳

> 상태 = 모두 '고칠 문장 넣음' 까지.  닫혔는지 = 두 창 좁은 재확인이 정한다 — 이 지도 · v5 는 닫힘을 적지 않고 원장 (`docs/reviews/findings.json`) 도 바꾸지 않는다 (제안 = §8).  agy P1 다섯은 v4 가 요약으로 고칠 문장을 넣었고 (v4 지도 §2) v5 가 원문에 맞췄다.

| P1 | 지적 (한 줄) | 고침 (결정) | v5 의 고칠 문장 (줄) |
|---|---|---|---|
| `PA4-01` | v4 정착 식 (ㄱ)(ㄴ)(ㄷ) 은 유지 끝 기록 (= 주 산출 덤프 걸음) 을 따로 보지 않는다 — 끝 기록 하나만 −4.9 % · 지속 ±20 % 진동이 정착으로 통과 (사전 공격 Q1-b · Q1-c) | 1저자 Q1 = (ㄹ) · 남는 진동 = KE 한계 줄 (18:2x) | §4-1 L158 ((ㄹ) · KE 한계) · §4 L135 · §6-3-2 L248 · §7-3 L325 (`s4_settled` 의 (ㄹ)) · §7-4 L332 (G-S4-1) · §12 L551 |
| `PA4-05` | 출처 사유 · 기하 사유가 한 결합에 같이 있으면 사유 칸 하나에 무엇을 적느냐로 HOLD ↔ 수 · 몫 보고가 갈린다 (우선순위 없음) | 1저자 Q2 = 사유 목록 · 출처 우선 · 하나 담는 꼴 = `exclusion_unreported` | §6-3-2 L249 · §6-3-3 L272 · §7-3 L325 (`exclusion_reasons` · 무리) · §7-4 L337 (G-S4-6) |
| agy P1-01 (`R04VA-P101`) | S4 정착 부등식의 음수 분모 (σ_zz = −3.0 MPa) · 창 · 판 ↔ 비리얼 · KE · 평형 (고칠 문장 (1)–(4)) | v4 H1 + v5 (ㄹ) · 고칠 문장 (3) 판 힘 평형 ≤ 0.01 · (4) KE/U_bond ≤ 10⁻⁴ = 기록 열 (18:2x · agy 안 그대로는 아님) | §4-1 L158 · §7-3 L325 · §12 L551 |
| agy P1-02 (`R04VA-P102`) | 제외 비율 상한 없음 · 소표본 분위 (n = 5) 미지정 · n_tension = 0 · S4 파단 생존 편향 | v4 H3 · H4 · H5 + v5 사유 목록 (1저자 Q2) · '생존 결합 한정' 표지 · 'N/A 만으로 런 HOLD 아님' · 고칠 문장 (1) R-7 분위 · (2) 1 % 상한 = 넣지 않음 (18:2x · 비준 유지) | §6-3-2 L249 · §6-3-3 L268 · L271 · §7-4 L337 |
| agy P1-03 (`R04VA-P103`) | (바) t_f → 0 발산 · 압축 행 · F_n = 0 ∧ t_f ≠ 0 | v4 H6 (0.01 P_op · 비준) · 0.1 P_op 안 씀 (18:2x) · 단위 · 부호 대조 (`PA4-08`) | §6-3-3 L261 |
| agy P1-04 (`R04VA-P104`) | 빈칸 ⬜ 미폐쇄 · G-S4-4 중앙값 분모의 거짓 HOLD | v4 H8 · H11 + v5 RMS 기록 열 (18:2x) · agy 후보 둘 = 민감도 칸 | §7-3 L325 · §7-4 L335 · §13 L568 · L570 |
| agy P1-05 (`R04VA-P105`) | 재구성 필수 입력 · 부호 · 감쇠 시험 | v4 H2 + v5 결합 type 칸 · 재구성 시험 짝 (`PA4-04`) | §4-1 L156 · L160 · §6-3-1 L238 · §8-2 L377 |

---

## 3. v5 가 더하거나 바꾼 숫자 · 출처

> 이 표 밖의 숫자 = v4 그대로 (출처 = v4 지도 §3).  [우리 산술] 은 전부 §4 의 명령으로 다시 셀 수 있다.

| 숫자 · 규칙 | v5 줄 | 출처 | 표지 |
|---|---|---|---|
| S4 정착 기록 걸음 = s₀ + 100 k (k = 0 … 100) · 기대 기록 101 · 앞 반쪽 k 0–50 · 뒤 반쪽 k 50–100 (51 기록씩 · k = 50 공유) · 평균 = 기록 평균 | L158 · L332 · L453 | 사전 공격 `PA4-02` · 1저자 Q3 (값 중립) · 격자 = O12 권고 · 101 · 51 [우리 산술] (출력 1 줄) | [v5 · PA4-02 · O12 권고] |
| (ㄹ) 유지 끝 기록 (k = 100) 의 P_plate ∈ [0.99, 1.01] P_op | L158 · L332 | 1저자 Q1 (대역 = (ㄴ) 과 같은 ±1 %) | [v5 · PA4-01 · 1저자 Q1] |
| KE 한계: 사인 통과 위상 몫 2·arcsin(1/A)/π → A 20 % 약 3.2 % · A 2 % 약 33 % | L158 · L551 | 대조 문서 §3 (문장) · [우리 산술 · 사인 가정] (출력 16–17 줄) | [v5 · 1저자 18:2x] |
| (ㄹ) 만으로 한 유지 N/A — 기록마다 독립 정규 잡음 σ 0.5 % 면 약 4.6 % · σ 1 % 면 약 32 % | L551 | [우리 산술 · 정규 가정] (출력 25–27 줄의 0.0455 · 0.317) | [v5 · PA4-03] |
| 기록 주기 울림 A 1.5 % → 기록 평균 1.015 ↔ 걸음 평균 1.000 | L551 | 사전 공격 Q1-h · 다시 셈 (출력 20 줄) | [v5 · PA4-02] |
| F0-7 = F0-4 의 시드 1 침대 셋 (10 · 100 · 400 MPa) · a_b 0.25 µm · W 0.28 · S3 + S4 만 · 3 런 · 런마다 유지 2 × 10⁴ 걸음 (2.5 · 3.0 MPa 각 1 × 10⁴) | L383 · L431 · L452 | 1저자 Q3 (`PA4-03` = F0 한 항목) · 침대 = F0-4 · 규칙 = 주 팔 · 수 [우리 산술] (출력 37 줄) | [v5 · PA4-03 · O11 권고] |
| micro 응력 1 단위 = 1 pg/(µm·µs²) = 10³ Pa = 10⁻³ MPa | L261 · L556 | [우리 산술] (출력 31 줄) · 러너 L907 주석 '~12 GPa in micro kPa' [관찰 · 코드 읽기] | [v5 · PA4-08] |
| `tf_unit_check` = 같은 걸음 덤프 σ̄_zz ↔ −p_vir 부호 같음 + 상대 차 ≤ 10⁻⁶ · 어긋나면 (바) = N/A (`tf_unit_sign_mismatch`) | L261 · L325 · L454 | 고침 계획 L171 (`PA4-08` 처분) · 허용 = O5 와 같은 10⁻⁶ (O13 권고) | [v5 · PA4-08 · O13 권고] |
| (바) 하한 0.01 P_op 유지 · agy 예 \|t_f\| = 0.1414 MPa = 0.047 P_op · 환산비 21.2 | L261 | 비준값 = v4 Q5 · 예 = agy 원문 P1-03 (L72) · 대조 문서 §3 · 0.047 · 21.2 [우리 산술] (출력 32 줄) | [v5 · agy 원문 · 1저자 18:2x] |
| 7.78 = 10⁻⁴ W_comp(S1) / S4 탄성 에너지 (70 / 0.0009 = 77,778 배 · agy 의 모듈 5 GPa 가정) | L162 · L560 · L575 | agy 원문 P2-01 (L108–L113) · [우리 산술 확인] (출력 29 줄) | [v5 · agy 원문] |
| 1.3229 주기 = 0.5 √7 (dt = T_b/200 에서 100 걸음 = 0.50 T_b · Z = 7 망의 T_b/√7) | L236 · L550 · L575 | agy 원문 P2-03 · Codex X5 · [우리 산술 확인] (출력 30 줄) | [v5 · agy 원문] |
| 방위 경계: v4 = 0.866 (= cos 30.003°) · agy = √3/2 = 0.8660254 · 귀속이 다른 구간 = \|n_z\| ∈ [0.866, 0.8660254) | L270 | agy 원문 P3-01 · Codex V1 · [우리 산술] (출력 33 줄 · 그 폭 2.54 × 10⁻⁵ 는 이 지도에만) | [v5 · agy 원문] |
| 침대 n = 2 의 중앙값 = 아래 가운데 (사전 공격 예 12 · 16 → 12 · 보통 중앙값 14) | L312 · L455 | 분위법 = v4 Q3 · 예 = 사전 공격 Q3 (보고 L123) · 다시 셈 (출력 35 줄) | [v5 · PA4-11 · O14 권고] |
| n = 0 → 정수 위치 0 (원소 없음) → 분위 표지 없음 | L271 | 출력 36 줄 | [v5 · PA4-13] |
| W 점검 분자 · 분모 집합 차 — 경계 힘이 안쪽 최대의 10 배면 제 크기 대비 0.06 % 차가 0.6 % | L555 | 사전 공격 G-S4-4 예 (보고 L157) · 다시 셈 (출력 34 줄) | [v5 · PA4-15] |
| RMS 기록 열 `s4_wcheck_rel_rms_{Fn,Fs,taub,taut}` (판정에 안 씀) | L325 · L335 | agy 원문 P1-04 ⑥ (L89 '보조로 RMS(F_n) 병기') · V8 Q7 (L188 'RMS 병기') · 1저자 18:2x | [v5 · agy 원문 · 1저자 18:2x] |
| `frac_excluded_geom_S4_increment` = 정의상 0 (0 아니면 구현 결함 표지 → 1저자) | L249 · L325 | 사전 공격 `PA4-12` | [v5 · PA4-12] |

---

## 4. 산술 명령 (리포 밖에서 돌림 · stdlib 만)

- 돌린 법: 아래 블록을 파일로 두고 `python3 -B -I <파일>` (환경 = `PYTHONDONTWRITEBYTECODE=1` · 스레드 1 · Python 3.13) → 출력 40 줄 (그 아래 블록 · 그대로) · 두 번 돌려 바이트 같음 [우리 확인].
- 블록 = 154 줄 · 파일 sha256 efd5e8787d584e86b784b68dfa226c92f5c63113fe39c8c109832bfb7d8f5b70 · 출력 파일 sha256 569373463d0e8971c02f4d9a396001cd6a68f3dfa7b309690ec244fd9b20e567.
- 입력 = v5 §4-1 정착 규칙 (격자 · (ㄱ)–(ㄹ)) + 사전 공격 보고 · 출력의 예 (Q1-b · Q1-c · Q1-h · Q1-i · Q3 · G-S4-4) + agy 원문 P1-03 · P2-01 · P2-03 의 예 + 러너 L907 의 단위 주석.  F0 · DEM 결과는 쓰지 않는다 (실행 0).

```python
# v5 registration draft arithmetic (stdlib only) - each printed line is used in v5 / the v5 map, or re-checks a pre-attack, agy or comparison-doc number (labelled in the v5 map section 4)
import math

# --- S4 settle rule as written in v5 sec 4-1 (records k = 0..100 at s0 + 100 k; front k 0-50, back k 50-100; record means) ---
def judge(rec):
    n = len(rec)
    c_a = (n == 101) and all(math.isfinite(x) and x > 0 for x in rec)   # (ㄱ) expected 101 records, finite, > 0
    if n < 101:
        return c_a, None, None, None, None, None
    mean = sum(rec) / n
    front, back = rec[0:51], rec[50:101]
    m1, m2 = sum(front) / len(front), sum(back) / len(back)
    d = abs(m2 - m1) / mean
    c_n = 0.99 <= mean <= 1.01                                           # (ㄴ)
    c_d = d < 1e-3                                                       # (ㄷ) (p_vir = P_plate here)
    c_r = 0.99 <= rec[-1] <= 1.01                                        # (ㄹ) hold-end record
    return c_a, mean, d, c_n, c_d, c_r

def show(tag, rec):
    c_a, mean, d, c_n, c_d, c_r = judge(rec)
    if mean is None:
        print("%s: n=%d (ㄱ)=%s -> N/A" % (tag, len(rec), c_a))
        return
    v4 = c_a and c_n and c_d
    v5 = v4 and c_r
    print("%s: mean=%.6f d=%.4e hold-end=%.4f | (ㄱ)%s (ㄴ)%s (ㄷ)%s (ㄹ)%s -> v4-part %s / v5 %s"
          % (tag, mean, d, rec[-1], c_a, c_n, c_d, c_r, v4, v5))

print("grid: records =", 10000 // 100 + 1, "; front =", len(range(0, 51)), "; back =", len(range(50, 101)), "; shared = 1 (k = 50)")

# PA4-01 counterexample 1: only the hold-end record drops
for drop in (0.030, 0.049, 0.051):
    show("PA4-01 c1 hold-end -%.1f %%" % (100 * drop), [1.0] * 100 + [1.0 - drop])

# PA4-01 counterexample 2: sustained oscillation P = P_op (1 + A sin(2 pi t / T + phi)), t = 100 k (pre-attack Q1-c parameters)
def osc(A, T, phi):
    return [1.0 + A * math.sin(2 * math.pi * (100 * k) / T + phi) for k in range(101)]
show("PA4-01 c2 A=0.20 T=1740 phi=-3.1241", osc(0.20, 1740, -3.1241))
show("PA4-01 c2 A=0.7513 T=2600 phi=-3.1329", osc(0.7513, 2600, -3.1329))
show("aligned A=0.5 T=5000 phi=0", osc(0.5, 5000, 0.0))
show("aligned A=0.9 T=2500 phi=0", osc(0.9, 2500, 0.0))

# (ㄷ) alone can be beaten at every period: phases where the two half means are exactly equal (v5 grid)
def zero_d_phases(T):
    w = 2 * math.pi * 100 / T
    def sums(k0, k1):   # sum over k0..k1 of (sin(w k), cos(w k))
        return (sum(math.sin(w * k) for k in range(k0, k1 + 1)), sum(math.cos(w * k) for k in range(k0, k1 + 1)))
    s1, c1 = sums(0, 50)
    s2, c2 = sums(50, 100)
    # m2 - m1 ∝ sin(phi) (c2 - c1) + cos(phi) (s2 - s1) = 0
    phi0 = math.atan2(-(s2 - s1), (c2 - c1))
    return [phi0, phi0 + math.pi]
for A, T in ((0.20, 1740), (0.20, 2600), (0.7513, 2600)):
    for phi in zero_d_phases(T):
        show("zero-d phase A=%g T=%d phi=%.4f" % (A, T, phi), osc(A, T, phi))
cnt = {True: 0, False: 0}
allfour = []
for T in range(1000, 6001, 10):
    for phi in zero_d_phases(T):
        r = osc(0.20, T, phi)
        c_a, mean, d, c_n, c_d, c_r = judge(r)
        if c_a and c_n and c_d:
            cnt[c_r] += 1
            if c_r:
                allfour.append((T, round(r[-1], 4)))
print("A=0.20, T = 1000..6000 step 10, both zero-d phases: pass (ㄱ)(ㄴ)(ㄷ) = %d ; of those (ㄹ) catches %d , passes all four %d %s"
      % (cnt[True] + cnt[False], cnt[False], cnt[True], allfour))

# KE limit line: sine of amplitude A % passes (ㄹ) for a phase share 2 asin(1/A)/pi (A in %)
for A in (20.0, 2.0):
    print("sine phase share passing (ㄹ): A = %g %% -> %.4f" % (A, 2 * math.asin(1.0 / A) / math.pi))

# PA4-02 cases under the v5 grid
show("PA4-02 mid record (k=50) 1.06", [1.0] * 50 + [1.06] + [1.0] * 50)
show("PA4-02 run stopped at step 5900", [1.0] * 60)
show("PA4-02 ringing at record period A=1.5 %", [1.015] * 101)

# PA4-03 exponential approach from 0.9901 P_op: P = 1 - 0.0099 exp(-t/tau)
def approach(tau):
    return [1.0 - 0.0099 * math.exp(-(100 * k) / tau) for k in range(101)]
lo, hi = 10.0, 10000.0
for _ in range(200):
    mid = 0.5 * (lo + hi)
    if judge(approach(mid))[2] < 1e-3:
        lo = mid
    else:
        hi = mid
print("PA4-03 exp approach from 0.9901: (ㄷ) fails for tau >= %.1f steps (v5 grid)" % hi)
for tau in (300, 600):
    show("PA4-03 exp approach tau=%d" % tau, approach(tau))

# PA4-03 iid record noise (normal): (ㄷ) alone, (ㄹ) alone, union (bivariate normal, rho = 0.1)
def Phi(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))
sd_fac = math.sqrt(2.0 / 51 - 2.0 / 51 ** 2)
rho = (1.0 / 51) / sd_fac
print("noise: sd(m2 - m1) = sigma * %.5f (= 10/51 = %.5f) ; corr(d, hold-end) = %.4f" % (sd_fac, 10 / 51, rho))
def union_na(sig):
    a, b = 1e-3, 1e-2                    # (ㄷ) and (ㄹ) half-widths (fractions of P_op)
    sd_d, sd_e = sig * sd_fac, sig
    cond_sd = sd_d * math.sqrt(1 - rho ** 2)
    N = 4000
    h = 2 * b / N
    tot = 0.0
    for i in range(N + 1):
        e = -b + i * h
        w = 1 if i in (0, N) else (4 if i % 2 else 2)
        mu = rho * sd_d / sd_e * e
        p_in = Phi((a - mu) / cond_sd) - Phi((-a - mu) / cond_sd)
        tot += w * math.exp(-0.5 * (e / sd_e) ** 2) / (sd_e * math.sqrt(2 * math.pi)) * p_in
    return 1.0 - tot * h / 3
for sig in (0.0025, 0.005, 0.01):
    p_d = 2 * (1 - Phi(1e-3 / (sig * sd_fac)))
    p_r = 2 * (1 - Phi(1e-2 / sig))
    print("noise sigma=%.2f %%: P(N/A by (ㄷ) on P_plate) = %.4f ; P(N/A by (ㄹ)) = %.3g ; P(either) = %.4f"
          % (100 * sig, p_d, p_r, union_na(sig)))
print("all 101 records inside +-1 %% at sigma 0.5 %%: %.4f ^ 101 = %.4f" % (2 * Phi(2.0) - 1, (2 * Phi(2.0) - 1) ** 101))

# agy P2-01 arithmetic (MPa x strain = MJ/m^3)
w1 = 0.5 * 400 * 0.35
u4 = 0.5 * 3.0 ** 2 / 5000
print("agy P2-01: W_comp(S1) = %.1f ; U(S4) = %.4f ; ratio = %.1f ; 1e-4 x ratio = %.4f" % (w1, u4, w1 / u4, 1e-4 * w1 / u4))

# agy P2-03: 100 steps at dt = T_b/200 -> 0.5 T_b ; in units of T_b/sqrt(7)
print("agy P2-03: 0.5 * sqrt(7) = %.4f" % (0.5 * math.sqrt(7)))

# PA4-08: LAMMPS units micro stress unit
print("micro stress unit: 1 pg/(um us^2) = %.0f Pa = %.0e MPa" % (1e-15 / (1e-6 * 1e-12), 1e-15 / (1e-6 * 1e-12) * 1e-6))

# agy P1-03 example (comparison doc sec 3): |t_f| = 0.1414 MPa at P_op = 3.0 MPa
print("t_f example: 0.1414 / 3.0 = %.4f P_op ; ratio 3.0 / 0.1414 = %.2f" % (0.1414 / 3.0, 3.0 / 0.1414))

# P3-01 boundary
print("cos 30 deg = %.7f ; acos(0.866) = %.4f deg ; width sqrt(3)/2 - 0.866 = %.2e" % (math.cos(math.radians(30)), math.degrees(math.acos(0.866)), math.sqrt(3) / 2 - 0.866))

# PA4-15 example (pre-attack): boundary diff 0.006, inner max 1.0, boundary force 10 x inner max
print("PA4-15: 0.006 / 1.0 = %.2f %% vs own 0.006 / 10 = %.2f %%" % (100 * 0.006 / 1.0, 100 * 0.006 / 10.0))

# PA4-11: n = 2 beds, values 12 and 16 (pre-attack Q3) -> quantile rule position ceil(2*50/100)
vals = sorted([12.0, 16.0])
pos = (2 * 50 + 99) // 100
print("PA4-11: n=2 k=50 position %d -> %.1f (rule) ; usual median %.1f" % (pos, vals[pos - 1], sum(vals) / 2))

# PA4-13: n = 0 -> integer position 0 (no element)
print("PA4-13: n=0 k=1 position", (0 * 1 + 99) // 100)

# F0-7 size (v5 sec 8-2 / sec 10): beds 10, 100, 400 MPa x seed 1 x W 0.28 ; two S4 holds of 1e4 steps each
print("F0-7: runs = %d ; S4 hold steps per run = %d" % (3 * 1 * 1, 2 * 10000))

# PA4-03 on the v5 grid: two holds (2.5 then 3.0 MPa), independent noise, cascade -> P(at least one of the two cells N/A) = 1 - (1 - p)^2 (P_plate noise only)
for sig in (0.0025, 0.005, 0.01):
    p_d = 2 * (1 - Phi(1e-3 / (sig * sd_fac)))
    p_u = union_na(sig)
    print("two holds sigma=%.2f %%: (ㄷ) only %.4f ; (ㄷ) or (ㄹ) %.4f" % (100 * sig, 1 - (1 - p_d) ** 2, 1 - (1 - p_u) ** 2))
```

```
grid: records = 101 ; front = 51 ; back = 51 ; shared = 1 (k = 50)
PA4-01 c1 hold-end -3.0 %: mean=0.999703 d=5.8841e-04 hold-end=0.9700 | (ㄱ)True (ㄴ)True (ㄷ)True (ㄹ)False -> v4-part True / v5 False
PA4-01 c1 hold-end -4.9 %: mean=0.999515 d=9.6125e-04 hold-end=0.9510 | (ㄱ)True (ㄴ)True (ㄷ)True (ㄹ)False -> v4-part True / v5 False
PA4-01 c1 hold-end -5.1 %: mean=0.999495 d=1.0005e-03 hold-end=0.9490 | (ㄱ)True (ㄴ)True (ㄷ)False (ㄹ)False -> v4-part False / v5 False
PA4-01 c2 A=0.20 T=1740 phi=-3.1241: mean=0.995547 d=2.6016e-03 hold-end=1.2000 | (ㄱ)True (ㄴ)True (ㄷ)False (ㄹ)False -> v4-part False / v5 False
PA4-01 c2 A=0.7513 T=2600 phi=-3.1329: mean=0.989999 d=6.3349e-03 hold-end=1.6146 | (ㄱ)True (ㄴ)False (ㄷ)False (ㄹ)False -> v4-part False / v5 False
aligned A=0.5 T=5000 phi=0: mean=1.000000 d=0.0000e+00 hold-end=1.0000 | (ㄱ)True (ㄴ)True (ㄷ)True (ㄹ)True -> v4-part True / v5 True
aligned A=0.9 T=2500 phi=0: mean=1.000000 d=1.1102e-16 hold-end=1.0000 | (ㄱ)True (ㄴ)True (ㄷ)True (ㄹ)True -> v4-part True / v5 True
zero-d phase A=0.2 T=1740 phi=-0.7764: mean=1.006352 d=0.0000e+00 hold-end=0.8599 | (ㄱ)True (ㄴ)True (ㄷ)True (ㄹ)False -> v4-part True / v5 False
zero-d phase A=0.2 T=1740 phi=2.3652: mean=0.993648 d=0.0000e+00 hold-end=1.1401 | (ㄱ)True (ㄴ)True (ㄷ)True (ㄹ)False -> v4-part True / v5 False
zero-d phase A=0.2 T=2600 phi=-1.0875: mean=1.005826 d=0.0000e+00 hold-end=0.8229 | (ㄱ)True (ㄴ)True (ㄷ)True (ㄹ)False -> v4-part True / v5 False
zero-d phase A=0.2 T=2600 phi=2.0541: mean=0.994174 d=0.0000e+00 hold-end=1.1771 | (ㄱ)True (ㄴ)True (ㄷ)True (ㄹ)False -> v4-part True / v5 False
zero-d phase A=0.7513 T=2600 phi=-1.0875: mean=1.021884 d=0.0000e+00 hold-end=0.3348 | (ㄱ)True (ㄴ)False (ㄷ)True (ㄹ)False -> v4-part False / v5 False
zero-d phase A=0.7513 T=2600 phi=2.0541: mean=0.978116 d=1.1351e-16 hold-end=1.6652 | (ㄱ)True (ㄴ)False (ㄷ)True (ㄹ)False -> v4-part False / v5 False
A=0.20, T = 1000..6000 step 10, both zero-d phases: pass (ㄱ)(ㄴ)(ㄷ) = 430 ; of those (ㄹ) catches 426 , passes all four 4 [(1250, 0.9972), (1250, 1.0028), (1540, 0.9959), (1540, 1.0041)]
sine phase share passing (ㄹ): A = 20 % -> 0.0318
sine phase share passing (ㄹ): A = 2 % -> 0.3333
PA4-02 mid record (k=50) 1.06: mean=1.000594 d=0.0000e+00 hold-end=1.0000 | (ㄱ)True (ㄴ)True (ㄷ)True (ㄹ)True -> v4-part True / v5 True
PA4-02 run stopped at step 5900: n=60 (ㄱ)=False -> N/A
PA4-02 ringing at record period A=1.5 %: mean=1.015000 d=0.0000e+00 hold-end=1.0150 | (ㄱ)True (ㄴ)False (ㄷ)True (ㄹ)False -> v4-part False / v5 False
PA4-03 exp approach from 0.9901: (ㄷ) fails for tau >= 463.1 steps (v5 grid)
PA4-03 exp approach tau=300: mean=0.999654 d=6.8503e-04 hold-end=1.0000 | (ㄱ)True (ㄴ)True (ㄷ)True (ㄹ)True -> v4-part True / v5 True
PA4-03 exp approach tau=600: mean=0.999362 d=1.2647e-03 hold-end=1.0000 | (ㄱ)True (ㄴ)True (ㄷ)False (ㄹ)True -> v4-part False / v5 False
noise: sd(m2 - m1) = sigma * 0.19608 (= 10/51 = 0.19608) ; corr(d, hold-end) = 0.1000
noise sigma=0.25 %: P(N/A by (ㄷ) on P_plate) = 0.0414 ; P(N/A by (ㄹ)) = 6.33e-05 ; P(either) = 0.0414
noise sigma=0.50 %: P(N/A by (ㄷ) on P_plate) = 0.3077 ; P(N/A by (ㄹ)) = 0.0455 ; P(either) = 0.3387
noise sigma=1.00 %: P(N/A by (ㄷ) on P_plate) = 0.6101 ; P(N/A by (ㄹ)) = 0.317 ; P(either) = 0.7329
all 101 records inside +-1 % at sigma 0.5 %: 0.9545 ^ 101 = 0.0091
agy P2-01: W_comp(S1) = 70.0 ; U(S4) = 0.0009 ; ratio = 77777.8 ; 1e-4 x ratio = 7.7778
agy P2-03: 0.5 * sqrt(7) = 1.3229
micro stress unit: 1 pg/(um us^2) = 1000 Pa = 1e-03 MPa
t_f example: 0.1414 / 3.0 = 0.0471 P_op ; ratio 3.0 / 0.1414 = 21.22
cos 30 deg = 0.8660254 ; acos(0.866) = 30.0029 deg ; width sqrt(3)/2 - 0.866 = 2.54e-05
PA4-15: 0.006 / 1.0 = 0.60 % vs own 0.006 / 10 = 0.06 %
PA4-11: n=2 k=50 position 1 -> 12.0 (rule) ; usual median 14.0
PA4-13: n=0 k=1 position 0
F0-7: runs = 3 ; S4 hold steps per run = 20000
two holds sigma=0.25 %: (ㄷ) only 0.0810 ; (ㄷ) or (ㄹ) 0.0811
two holds sigma=0.50 %: (ㄷ) only 0.5208 ; (ㄷ) or (ㄹ) 0.5627
two holds sigma=1.00 %: (ㄷ) only 0.8479 ; (ㄷ) or (ㄹ) 0.9287
```

출력 줄의 쓰임 (v5 에 쓴 것 · 다시 센 것):

| 출력 줄 | 쓰인 곳 |
|---|---|
| 1 grid | v5 L158 · L332 · L453 (101 · 51 · k = 50) |
| 2–4 PA4-01 c1 | 이 지도 §1-1 ① · v5 L551 ('유지 끝 걸음의 튐은 (ㄹ) 가 잡는다') · 다시 셈 — 사전 공격 Q1-b 9.613 × 10⁻⁴ (격자 차 안) |
| 5–15 PA4-01 c2 · aligned · zero-d · 훑기 | 이 지도 §1-1 ② · §5-1 ③ (v5 본문에는 숫자로 쓰지 않음) |
| 16–17 sine phase share | v5 L158 · L551 (약 3.2 % · 약 33 %) · 다시 셈 — 대조 문서 §3 의 같은 숫자 |
| 18 PA4-02 mid record | v5 L551 ('창 가운데 한 걸음 튐은 여전히 못 잡는다' · k = 50 공유 기록에서 반쪽 평균 차 = 0) |
| 19 PA4-02 run stopped | v5 L158 ((ㄱ) 기대 기록 101 · 일찍 멈춘 런 = N/A) |
| 20 PA4-02 ringing | v5 L551 (1.015 ↔ 1.000) · 다시 셈 — 사전 공격 Q1-h |
| 21–23 PA4-03 exp approach | 이 지도 §5-1 ③ (사전 공격 τ 453 ↔ v5 격자 463.1) |
| 24–27 noise | v5 L551 ((ㄹ) 만 약 4.6 % · 약 32 %) · 이 지도 §5-1 ③ ((ㄷ) · 합) |
| 28 all 101 records | 다시 셈 — 고침 계획 L171 의 '0.954¹⁰¹ ≈ 0.9 %' (0.0091) |
| 29 agy P2-01 | v5 L162 · L560 · L575 (77,778 · 7.78) |
| 30 agy P2-03 | v5 L236 · L550 · L575 (1.3229) |
| 31 micro stress unit | v5 L261 · L556 (10⁻³ MPa) |
| 32 t_f example | v5 L261 (0.047 P_op · 21.2) · 다시 셈 — 대조 문서 §3 |
| 33 cos 30 | v5 L270 (0.8660254 · [0.866, 0.8660254)) · 폭 = 이 지도 §5-1 ① |
| 34 PA4-15 | v5 L555 (0.06 % → 0.6 %) · 다시 셈 — 사전 공격 예 |
| 35 PA4-11 | v5 L312 · L455 · 다시 셈 — 사전 공격 Q3 (12 ↔ 14) |
| 36 PA4-13 | v5 L271 (n = 0 → 표지 없음) |
| 37 F0-7 | v5 L383 · L431 · L452 (3 런 · 2 × 10⁴ 걸음) |
| 38–40 two holds | 이 지도 §5-1 ③ (사전 공격 0.531 ↔ v5 격자 0.5627) |

- 다시 셈은 모두 맞았다 (§5-2).  사전 공격의 숫자 가운데 기록 격자에 걸리는 것 (Q1-c 의 위상 · Q1-i 의 τ · 잡음 확률) 은 v5 격자에서 조금 다르다 — 결론은 같다 (§5-1 ③).

---

## 5. 찾은 오류 (v4 · 대조 문서 · 사전 공격 · 줄 근거)

### 5-1. 새로 찾은 것 (사전 공격 · 대조 문서 · 두 창이 짚지 않음)

- ① **대조 문서 §2 L27 (방위 구간) 의 '같음 (v4 = 반열린 꼴 · √3/2 = 0.8660254)'** — 꼴은 같지만 경계 값이 다르다: v4 L254 는 숫자 0.866 을 경계로 두고 (비준 H4 = 숫자가 각도 이름보다 앞선다) agy 원문 P3-01 (L138–L140) 은 √3/2 경계를 제안했다.  \|n_z\| ∈ [0.866, 0.8660254) (폭 2.54 × 10⁻⁵ · 출력 33 줄) 의 결합이 v4 = 0–30° 칸 · agy 안 = 30–60° 칸으로 갈린다.  원장 `R04VA-P301` 제목 ('√3/2 반열린 구간') 도 같은 결 — v4 는 √3/2 를 받지 않았다.  → v5 L270 에 차이 한 줄 (값 그대로) · 대조 문서 L27 낱말 = 본 세션 (§8).
- ② **'7.78 W_S4' 낱말** — v4 L146 · L431 · L536 과 고침 계획 L47 · L112 는 agy 의 숫자를 '10⁻⁴ W_S1 ≈ 7.78 W_S4' 로 옮겼는데, agy 원문 P2-01 (L108–L113) 의 짝은 'S4 전체 탄성 에너지' (모듈 5 GPa 가정의 어림 0.0009 MJ/m³) 다 — v4 의 W_S4 (S4 시작부터 위 판이 한 일) 와 정의가 다르다.  대조 문서 L23 은 W_S4 와 U_bond(S4 끝) 을 '같은 단계 고유 척도' 로 묶었다 (척도의 부류로는 맞고 정의는 다르다).  원장 `R04VA-P201` 제목 ('10⁻⁴ W_S1 ≈ 7.78 × S4 탄성 에너지') 은 맞다.  → v5 L162 · L560 · L575 = 원문 낱말 · 숫자 [우리 산술 확인] (출력 29 줄).
- ③ **사전 공격 숫자의 격자 의존** — 사전 공격 출력 `docs/reviews/w_ad_req04_pellet_v4_preattack_20261221/out/pa4_cases.txt` 의 Q1-c · Q1-i 숫자는 그 스크립트의 기록 격자 위 값이고 v5 격자 (101 기록 · k = 50 공유) 에서는 이렇다:
  - Q1-c 위상 T 1,740 · φ −3.1241: 반쪽 평균 차 2.505 × 10⁻⁴ (통과) → v5 격자 2.6016 × 10⁻³ ((ㄷ) 로 걸림 · 출력 5 줄) · A 0.7513 · T 2,600 은 창 평균 0.990000 → 0.989999 ((ㄴ) 칼날 · 출력 6 줄).  그러나 v5 격자에도 반쪽 평균 차 0 인 위상이 주기마다 있어 결론 ('지속 진동이 (ㄱ)(ㄴ)(ㄷ) 를 통과한다') 은 같다 (§1-1 ②).
  - Q1-i 지수 접근: 'τ < 453 걸음이면 정착' → v5 격자 463.1 (출력 21 줄) · τ 300 · 600 의 차 6.987 × 10⁻⁴ · 1.290 × 10⁻³ → 6.8503 × 10⁻⁴ · 1.2647 × 10⁻³ (출력 22–23 줄).
  - 잡음: sd(d) = 0.1990 σ → 10/51 = 0.19608 σ (출력 24 줄) · (ㄷ) 만 한 유지 N/A 0.044 · 0.315 · 0.615 → 0.0414 · 0.3077 · 0.6101 · v5 규칙 ((ㄷ) 또는 (ㄹ)) 0.0414 · 0.3387 · 0.7329 (σ 0.25 · 0.5 · 1 % · 출력 25–27 줄) · 두 유지 가운데 하나라도 N/A 0.087 · 0.531 · 0.852 → (ㄷ) 만 0.0810 · 0.5208 · 0.8479 · v5 규칙 0.0811 · 0.5627 · 0.9287 (출력 38–40 줄).
  - 원장 `PA4-03` 제목의 'τ ≥ 453 · 0.315 · 0.531' = 사전 공격 격자의 숫자 (제목은 바꾸지 않는다 · 메모 제안 = §8) · v5 규칙에서는 (ㄹ) 때문에 σ ≥ 0.5 % 의 잡음 N/A 가 조금 늘어난다 — 실제 접근 꼴 · 잡음은 F0-7 이 잰다 (v5 L383 · L551).
- ④ **v4 머리의 판 ↔ 지금 트리의 v4 파일** — v4 머리 (L3 · L6) 는 커밋 `33ae9d963` 의 판인데 지금 트리의 v4 는 그 위에 12-21 15:45 표지 두 줄 (v4 L255 · L489 · 커밋 `ca4d1ec89`) 이 더 있다 (`git diff --numstat` 2 2 [우리 확인]).  v5 는 지금 트리의 v4 위에서 만들었으므로, 두 창이 `33ae9d963` 의 v4 와 v5 를 대면 그 두 줄 (v5 L271 · L512) 이 v5 의 바뀐 곳처럼 보인다.  → v5 L3 · L6 에 '견줄 판 = 지금 트리의 판 · 그 표지 두 줄은 v5 의 바뀐 곳이 아니다' 를 적음 · 요청서에 견줄 v4 의 파일 sha256 (위 머리) 을 적는 것 = 본 세션 (§8).

### 5-2. 확인 — 오류 아님

- 고침 계획 L171 의 '0.954¹⁰¹ ≈ 0.9 %' = 0.9545¹⁰¹ = 0.0091 (출력 28 줄).
- 대조 문서 §2 머리의 19 자리 = v4 grep 18 줄 + L142 (§1-3) · §2 표 14 행 (L19–L32) · 표의 'v5 에서' 열 = v5 에 전부 들어감 (§1-3).
- 대조 문서 §3 의 3.2 % · 33 % (출력 16–17 줄) · L23 의 77,778 · 7.78 (출력 29 줄) · §3 의 0.047 · 21.2 (출력 32 줄) · agy 원문 P2-03 의 1.32 (1.3229 · 출력 30 줄).
- 사전 공격 Q1-b 9.613 × 10⁻⁴ (v5 격자 9.6125 × 10⁻⁴) · Q1-h 1.015 ↔ 1.000 · Q3 12 ↔ 14 · G-S4-4 0.06 % → 0.6 % — 다시 셈 맞음 (출력 3 · 20 · 34 · 35 줄).
- Codex 판정문 X2 (v4 바탕 v3 ↔ 리뷰 핀 v3 = v3 L7 한 줄) — `git diff --numstat 3075e5f14 c56802b8e` 의 v3 = 1 1 [우리 확인] (v5 L6 · `PA4-14`).
- agy 원문 인용 대조: P1-01 고칠 문장 (3) · (4) (L42–L50) · P1-02 (3) '실질 최소 여유 ≤ 1' (L64) · P1-03 0.1 P_op (L66–L78) · P1-04 ② ④ ⑥ (L80–L89) · P2-02 '표지 부착 GO 허용, 비교 N/A' (L123) · P2-03 표지 — 고칠 문장의 표지는 'S4 법선 강성 이중 계상 진단' · 본문은 '법선 강성 이중 계상 진단' (뜻 같음 · v5 = 본문 낱말).
- 지난 회차 agy 처분 (`R04PA-*` 닫힘 8 · 부분 4) — 요약 기준 숫자 = 원문 X1 (L150) 과 같음 (v5 L14).

### 5-3. 쓰는 중 스스로 고친 것 (커밋 전 · 이 판)

- v5 L12 — 사전 공격 출력 두 파일을 상대 경로로 적었던 것 → 리포 경로.
- v5 L161 — '목표 = 0 이라 부피 분모는 영점을 바꾸지 않고 이득에만 들어간다' 에 붙인 [우리 산술] → [우리 판단] (명령으로 다시 셀 산술이 아니라 러너 L905–L907 꼴에서 읽은 판단).
- v5 L31 — '실질 최소 여유 ≤ 1' 을 대조 문서 §2 열의 내용처럼 적었던 것 → '그 열 밖의 agy 원문 낱말 (P1-02 (3))'.
- v5 L12 — v5 가 연 agy 원문 목록에 P2 · P3 · §4 · §5 를 더함 (빠져 있었음).
- v5 L335 — RMS 출처를 agy 원문 P1-04 ⑥ (L89) · V8 Q7 (L188) 로 좁힘.
- v5 L14 — 지난 회차 agy 처분 수 (8 · 4) 가 '요약 기준' 으로만 남아 있던 것 → 원문 확인 (치환 P77).
- v5 L6 — 'v4 (커밋 `33ae9d963` · … 두 창이 v5 와 견줄 판)' → 견줄 판 = 지금 트리의 판 (§5-1 ④).

---

## 6. 결정 · 대조 문서 밖에서 v5 가 더한 것

> 결정 (§1-1) · 사전 공격 처분 (§1-2) · 대조 문서 'v5 에서' 열 (§1-3) 이 값 · 방식을 정하지 않은 자리에서 v5 가 고른 것.  O11–O14 (v5 §11 L452–L455) 는 같은 부류의 권고 — 본문 자리 = §1-2 의 `PA4-03` · `02` · `08` · `11` 행.

| 더한 것 | v5 줄 | 까닭 | 표지 |
|---|---|---|---|
| 기록 수 열 `n_records_win` · `s4_settled` 의 (ㄹ) 칸 | L248 · L325 | (ㄱ) 101 기록 · (ㄹ) 를 결과 뒤에 볼 수 있게 | [v5 · PA4-01 · PA4-02] |
| 단위 대조 열 `tf_unit_check` · N/A 사유 `tf_unit_sign_mismatch` | L261 · L325 · L454 | 고침 계획 L171 의 'σ̄_zz = −p_vir 대조' 를 열 · 허용 (O13) 으로 | [v5 · PA4-08 · O13 권고] |
| RMS 기록 열 이름 `s4_wcheck_rel_rms_{Fn,Fs,taub,taut}` | L325 · L335 | 18:2x 'RMS 를 기록 열로' 의 열 이름 · 네 성분 | [v5 · 1저자 18:2x] |
| 사유 하나만 담는 꼴 (v4 `exclusion_reason`) = `exclusion_unreported` (v4 L321 표지의 뜻을 넓힘) | L337 | 1저자 Q2 를 기록 꼴로 지키게 | [v5 · PA4-05] |
| 기하 사유 = S3 면 · 칸 · S4 증가분 = 정의상 0 (0 아니면 구현 결함 표지 → 1저자) · 경계 결합은 boundary 행 모집단이라 더하지 않음 | L249 · L325 | `PA4-12` 의 두 지적 (증가분 정의 · 몫 이중 셈) | [v5 · PA4-12] |
| 연쇄 예 (`no_hold_end_dump` 는 연쇄 안 함 · 둘 다 미정착이면 3.0 = `prior_hold_unsettled` + 제 판정 `na_reason`) | L158 · L332 | `PA4-10` 의 '미정착에만' 을 예로 | [v5 · PA4-10] |
| (바) 에 agy 의 현실 예 (0.1414 MPa = 0.047 P_op · 21.2) | L261 | 0.1 P_op 을 안 쓰는 까닭 (대조 문서 §3) | [v5 · agy 원문 · 1저자 18:2x] |
| (ㄹ) 의 기록 잡음 줄 (σ 0.5 % → 약 4.6 % · 1 % → 약 32 %) | L551 | (ㄹ) 가 한 기록으로 재는 대가 · F0-7 이 잴 것 | [v5 · PA4-03] |
| '생존 결합 한정' 의 k = S3 뒤 누적 · 법선 여유 M_f 는 혼합 파단이면 1 보다 클 수 있다 | L268 | agy 원문 P1-02 (3) 의 '실질 최소 여유 ≤ 1' 이 성립하는 범위 | [v5 · agy 원문 · 우리 판단] |
| 7.78 낱말 어긋남 줄 · 방위 경계 귀속 차이 줄 | L162 · L560 · L270 | §5-1 ② · ① | [v5 · agy 원문] |
| S5 횡 되먹임 부피 (V_bed) 줄의 '목표 0 → 부피 분모는 이득에만' | L161 | 러너 L905–L907 (c_pvir 를 읽고 sx = 1 − α σ_xx / K_lat_est) 와 같은 꼴 | [v5 · agy 원문 P2-01 · 우리 판단] |
| `PA4-06` 한계 한 줄 — '보조 구현 점검' 낱말을 v4 G-S4-4 (넘으면 HOLD · 짝 없으면 표지만) 와 맞춰 적음 | L554 | 고침 계획 L171 = 'v4 §12 그대로' (v4 L517 = v5 L553 의 `wcheck_na_breaks` 줄 · 그대로 둠) · 이번 일 지시 = 한 줄 더함 · 규칙 · 값 바뀜 없음 | [v5 · PA4-06 · wontfix] |
| F0-7 의 기록 목록 · 실패 처리 · '결과 전 개정으로만' | L383 · L452 | 1저자 Q3 은 'F0 한 항목' 까지 — 기록 · 실패 처리 = O11 권고 | [v5 · PA4-03 · O11 권고] |
| §10 v5 몫 (F0-7 · 기록 열 출력량) | L431 | F0-6 실측으로 확정 · 작다 [추정] | [v5] |
| [agy 후보] 자리 = §13 민감도 칸 | L568 · L570 | 결정 ③ (빈칸 = v4 Q7 그대로) | [v5 · agy 원문] |
| 새 절 §0-0 · §11-5 · §14-0 | L23–L32 · L519–L530 · L593–L618 | 'v5 가 무엇인가' 를 §0 에 · 결정 자리 · 바뀐 곳 | [v5] |

---

## 7. 연 것 · 열지 않은 것

- 연 것: v4 (전부) · v4 지도 · 사전 공격 보고와 출력 두 파일 (경로 = 이 지도 머리 · 사전 공격 스크립트는 돌리지 않음) · agy 원문 (P1-01 – P1-05 · P2-01 – P2-03 · P3-01 · P3-02 · §4 V1–V8 · §5 · X1 L150) · 대조 문서 §1–§6 · Codex 판정문 (X2 · V1 · V3 · V5) · 고침 계획 (L47 · L68–L71 · L112 · L119 · L169–L173) · 진행 기록 '12-21 (서브) 16:38 KST' 줄의 첫머리 · 원장 `docs/reviews/findings.json` (읽기만 · `PA4-*` · `R04VA-*` 의 제목 · 등급 · 상태) · `docs/reviews/claims.json` 의 인용 금지 목록 (읽기만 · v5 · 이 지도 대조 · 걸림 0) · 러너 L905–L909 · `scripts/check_doc_refs.py` (규칙 읽기만).
- 리포 검사 `scripts/check_doc_refs.py` 는 돌리지 않았다 — docs/ 의 모든 .md 를 스스로 읽어 이번 일 지시의 제한 파일을 열 수 있어서.  같은 규칙 (백틱 경로 실재 · 백틱 커밋 실재 · sha256 길이) 을 v5 · 이 지도 두 파일에만 건 리포 밖 검사로 대신했다 (빠진 경로 · 커밋 0).
- 열지 않음 (지킴 · 이번 일 지시의 제한 목록): 트랙 B 12-07 펠릿 결과 폴더 전체 · 12-09 재실행 폴더의 옛 대조 수 파일 · W_ad 23 런 ③ 판정 · 요청문 04 순서 추정 문서 · 코팅 MPM 2b 결과 · Wave 1H 원 출력 · 판정 · 판정 결과 JSON 들.  그 폴더들에 grep · find 를 재귀로 돌리지 않았고 docs/data · docs/reviews 를 통째로 훑지 않았다.  agy 증거 스크립트 (agy 원문의 재현 명령) 는 돌리지 않았다.

---

## 8. 본 세션 몫 (이 지도 · v5 커밋은 바꾸지 않음)

- 원장 `docs/reviews/findings.json` — 바꾸지 않음 · 제안:
  - `PA4-01` · `02` · `04` · `05` · `07`–`16` → claimed_fixed (이 v5 커밋 · 자리 = §1-2) · `PA4-01` 메모 = '위상 맞은 지속 진동 = 남은 한계 (v5 L158 · L551)'.
  - `PA4-03` → claimed_fixed · 메모 = 'F0-7 항목 · 판정선 · 유지 길이 그대로 · 실측 = F0 · 제목 숫자 = 사전 공격 격자 (v5 격자 = v5 지도 §5-1 ③)'.
  - `PA4-06` = wontfix 그대로 · 메모 = 'v5 §12 L554 한계 한 줄'.
  - `R04VA-P101` → claimed_fixed (v4 H1 + v5 (ㄹ) · 판정선 제안 둘 = 기록 열 (1저자 18:2x) — agy 안 그대로는 아님) · `R04VA-P102` → claimed_fixed (H3 · H4 · H5 + v5 L268 · L271 · 사유 목록 · 기하 상한 없음 = 18:2x) · `R04VA-P103` → claimed_fixed (H6 · 0.01 P_op 비준 유지 · 0.1 안 씀) · `R04VA-P104` → claimed_fixed (H8 · H11 + RMS 기록 열 + [agy 후보] 민감도 칸) · `R04VA-P105` → claimed_fixed (H2 + type 칸 + `PA4-04` 시험 짝) · `R04VA-P201` → claimed_fixed (O1 + V_bed 줄 L161 + 7.78 확인 · 원문 낱말) · `R04VA-P202` → claimed_fixed (v4 열 + L341) · `R04VA-P203` → claimed_fixed (L262 표지 · 1.3229 · D3 표지 L193 · L340 · §10 S1 이동 = v4 H11) · `R04VA-P301` (claimed_fixed `33ae9d963`) 에 메모 '0.866 유지 · 귀속 차 폭 2.54 × 10⁻⁵ · v5 L270'.
- 대조 문서 L27 의 '같음' → '같은 꼴 · 경계 값 다름 (0.866 ↔ √3/2)' (§5-1 ①) · L23 의 W_S4 ↔ U_bond(S4 끝) 문장에 '정의는 다름' (§5-1 ②) — 본 세션이 고칠지 정한다.
- 진행 기록: v5 · 이 지도 한 줄 (가지 · 커밋 · 다음) + 1저자 12-21 18:2x 결정 줄 (v5 L8 이 '바탕 트리에 없음 [미확인]' 으로 적은 것).
- 요청서 (두 창 좁은 재확인 · Codex · agy 같은 요청서): 리뷰 핀 = v5 커밋 · 견줄 v4 = 지금 트리의 판 (파일 sha256 = 이 지도 머리) · `ca4d1ec89` 표지 두 줄은 v5 의 바뀐 곳이 아님 (§5-1 ④).  질문 후보 (셋 이하):
  - ① (ㄹ) 의 남은 구멍 — 위상 맞은 지속 진동 (§1-1 ②) · 창 가운데 한 기록 튐 (k = 50 공유 기록 · 출력 18 줄) · (ㄹ) 기록 잡음 N/A (σ 0.5 % 에서 한 유지 약 4.6 % · 두 유지 합 0.5627) 를 이대로 둘지.
  - ② `PA4-05` · `PA4-12` 의 구제 · 이중 셈 길이 닫혔나 (사유 목록 · 출처 우선 · 하나 담는 꼴 = `exclusion_unreported` · S4 증가분 0).
  - ③ `PA4-06` '보조 구현 점검' 낱말 ↔ G-S4-4 HOLD · 방위 경계 0.866 ↔ √3/2 · 혼합 파단에서의 '실질 최소 여유 ≤ 1'.
- `docs/reviews/claims.json` · CLAUDE.md · README: 바꿀 것 없음 (새 철회값 · 인용 금지 후보 없음).
