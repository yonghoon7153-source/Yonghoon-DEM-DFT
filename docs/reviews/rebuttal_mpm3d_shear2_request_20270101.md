# 반박 리뷰 요청 (Codex · agy 두 창 · 같은 글 · **좁은 재확인**) — 전단 (롤프레싱) 을 봉인하기 전 마지막, 그리고 읽는 도구의 고침 (MPM3D-SHEAR2-0101)

- **리뷰 핀** = 이 요청서를 담은 커밋.  sha 는 프롬프트에 적는다 (가지 `claude/stoic-knuth-NObVQ-backup`).  보내는 손 = 1저자.  두 창은 서로의 판정문을 보지 않는다.
- **표지** `DEVELOPMENT_DATA_ONLY` · `physics_result: false`.
- **왜 지금** — 전단의 네 팔 (런 열여섯 · 카드 126 시간) 을 봉인하기 직전이고, 서버에서 도는 놓기 (런 스물하나) 의 결과를 며칠 안에 **고친 읽는 도구**로 읽는다.  앞 요청 (MPM3D-READ-0101) 의 P1 이 정말 닫혔는지, 고치면서 새로 틀린 것이 없는지를 그 전에 본다.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| A. 누르기의 끝을 뚜껑 · 바닥 · 안쪽 셋이 함께 정하는 고침 (`SELF-292`) | 엔진의 식 · 항복 · 접촉 규칙 · 굴림의 나머지 (등방 · 롤 전체) |
| B. 1-1 아침에 새로 정한 뚜껑의 제어 · 감쇠 · 머묾의 길이 | 옆 속도와 전단의 양 (1 · 0.1) 을 고른 근거 논문 |
| C. 읽는 조건 (등록 초안 §3) 을 보는 새 도구 | 팔끼리의 차 (접촉 · 전도도는 아직 읽지 않음) · 서버에서 런을 돌리는 실행기 (`scripts/suyoung_3d_stage5_shear_run.py`) |
| D. 등록 초안 v0.5 를 이대로 봉인해도 되는가 | 네 팔을 돌릴지 (1저자 몫 · 네 가지는 1-1 에 정해짐) |
| E. 피복 · 전도도를 읽는 두 도구의 고침 (`SELF-290` · `SELF-291`) 이 앞의 P1 다섯을 닫는가 | 문턱 0.05 칸 · 칸의 크기 · 두고 간 점을 되돌리는 거리 |

## 1. 대상 (sha256 앞자리)

| 파일 | 무엇 |
|---|---|
| `scripts/suyoung_3d_shear_dev.py` (7acc2833) · 시험 `scripts/test_suyoung_3d_shear_dev.py` (48aabf5b) | 전단 도구 · 고침 = `docs/data/suyoung_3d_shear_dev_20261230/README.md` 항목 16 |
| `scripts/suyoung_3d_shear_read.py` (228dcdf8) · 시험 `scripts/test_suyoung_3d_shear_read.py` (54c1a2eb) | 읽는 조건 0–6 을 영수증과 장면에서 보는 도구 (1-1 새로 씀) |
| `docs/data/suyoung_3d_shear_dev_20261230/servo_20270101/` | 작은 침대 열 런 (제어를 고른 여섯 + 등록할 설정 그대로 네 팔) 의 머묾 장면 (`*.holds.csv` · 20 걸음마다) 과 영수증 |
| `docs/reviews/suyoung_3d_stage5_shear_20261230/registration_draft.md` | 등록 초안 v0.5 |
| `scripts/suyoung_3d_transport.py` (351d2eab) · 시험 `scripts/test_suyoung_3d_transport.py` (9dd5ad71) · `docs/data/suyoung_3d_transport_20261231/README.md` | 이온과 전자의 유효 전도도 · '고침 (1-1)' 절 |
| `scripts/suyoung_3d_contact_area.py` (aef952c7) · 시험 `scripts/test_suyoung_3d_contact_area.py` (60fe4181) · `docs/data/suyoung_3d_contact_area_20261230/README.md` | 피복과 접촉 넓이 · 고침 |
| `docs/reviews/rebuttal_compare_mpm3d_read_20270101.md` | 앞 요청의 지적과 처분 (번호로 부를 때만) |

근거 논문 = 등록 초안의 '근거 논문' 절.  묻는 것: 그 논문이 정말 그 말을 하는가 · 빠진 반대 논문이 있는가.

## 2. A — 누르기의 끝

셋 (뚜껑 · 바닥 · 안쪽) 이 함께 목표를 세 장면 이어 넘어야 끝나고, 셋이 함께 30 % 에 닿으면 느려진다.
1. 앞의 반례 둘 (사이가 빈 두 덩어리 · 빠른 뚜껑이 단단한 덩어리를 침) 을 다시 돌려 본다.  둘째는 남는 한계로 적어 두었다: 읽는 조건 ⓪ – ③ 이 그런 런을 정말 걸러 내나.
2. 셋을 모두 속이는 새 반례가 있나.

## 3. B — 뚜껑의 제어 · 감쇠 · 머묾의 길이

미는 동안 안쪽의 하중이 6.1 % 처지던 것을, 제어의 세기 10 → 40 · 평균 보는 장면 40 → 160 · 머묾의 감쇠 0.05 → 0.02 로 1.8 % 로 줄였다.
1. `servo_20270101` 의 장면에서 초안 §3 아래의 표를 도구 없이 다시 센다 (미는 장면만의 평균 · 밀지 않은 짝의 같은 걸음).
2. 새 제어는 머묾이 시작될 때 3–5 % 넘친다 (옛 제어 2 %).  끝의 기공률이 0.03 %p 안에서 같다는 것만으로 "답을 바꾸지 않는다" 고 해도 되나.  전단 팔과 짝의 넘침이 다르면 (1 % 쯤) 문제가 되나.
3. 평균을 길게 보는 제어가 늦게 반응해서 생기는 다른 탈 (진동 · 민 뒤의 넘침 5 %) 이 등록 침대 (8 칸 · 활물질 4 µm 54 알) 에서 커질 까닭이 있나.
4. 머묾의 길이: A 는 전단 1 (높이 11.4 µm 까지) 과 가라앉는 4,000 걸음, B 는 전단 0.1 (높이 10.2 µm) 과 멈춤을 보는 10,000 걸음이 들어가야 한다.  `--stage-a-steps 150000` · `--hold-steps 22000` 이 넉넉한지 도구의 시계로 다시 센다.

## 4. C — 읽는 조건을 보는 도구

1. 등록 초안 §3 의 표와 도구가 같은 말을 하나 (번호마다).
2. 지키지 않은 런을 '읽어도 된다' 고 하는 장면 · 지킨 런을 막는 장면을 만들어 본다 (예: 갈라진 팔의 앞부분 · 빠진 장면 · NaN · 미는 일이 끝나는 장면의 무게).

## 5. D — 등록 초안 v0.5

1. 작은 침대에서 **팔의 기공률 차를 이미 보았다** (② − ③ +0.1 · ④ − ③ −1.1 · ③ − ① +1.7 %p · 초안 '우리가 이미 본 것').  이것이 등록의 선이나 팔을 고르는 데 쓰인 곳이 있나.  미리 본 답은 그 전에 적은 것이다.
2. '다르다' = 세 충전의 부호가 모두 같고 평균이 선을 넘을 때 — 차이가 없을 때 헛것을 잡을 몫과, 선 크기의 참 차이를 놓칠 몫을 적어 달라 (이온 세 방향 평균 10 % · 피복 2 %p · 기공 1 %p).
3. 봉인하기 전에 글에서 꼭 고쳐야 할 것 하나를 고른다면.

## 6. E — 읽는 도구의 고침 (앞 요청의 P1 다섯만)

1. `MR01-P101` (좁은 접촉의 전도도를 낮게) · `M3R-102` (맞댄 면이 칸 가운데에 오면 끊김) · `M3R-103` (안 풀린 답을 받아들임) · `M3R-101` (피복 −11 %) 의 반례를 고친 도구로 다시 돌려 값을 나란히 적는다.  `M3R-104` · `MR01-P103` 은 A 에서.
2. 자리와 방향이 제멋대로인 눌린 공에서 평균 어긋남이 −0.7 ~ −0.3 % 라는 말을 다시 센다 (다른 씨앗으로).
3. 고치면서 새로 생긴 P1 이 있나.

## 7. HOLD = P1 만

① 셋을 속이는 누르기를 읽는 조건도 놓칠 때 ② 새 제어나 머묾의 길이 때문에 팔의 차가 §4 의 선을 넘게 움직일 때 ③ 도구가 지키지 않은 런을 통과시킬 때 ④ 등록의 규칙이 결과와 무관하게 한쪽 답을 낼 때 ⑤ 고친 읽는 도구가 답 아는 문제에서 5 % 넘게 틀릴 때 (접촉의 지름이 네 칸 이상).  모두 숫자로 보인다.  그 밖은 P2 · P3.  **A · B · C · D · E 를 따로 판정한다.**

## 8. 돌리는 법과 지킬 것

- `python3 scripts/test_suyoung_3d_shear_read.py --selftest` (1 초) · `python3 scripts/test_suyoung_3d_transport.py --selftest` · `python3 scripts/test_suyoung_3d_contact_area.py` (NumPy · SciPy · 1–3 분) · `python3 scripts/test_suyoung_3d_shear_dev.py Stages StagesOnDisk Plates` (Taichi 1.7.3 · CPU · 몇 분).
- 작은 침대 하나를 다시 보기: `python3 scripts/suyoung_3d_shear_read.py docs/data/suyoung_3d_shear_dev_20261230/servo_20270101/low.json --twin docs/data/suyoung_3d_shear_dev_20261230/servo_20270101/rough.json --still-steps 3000`.
- **열지 않는다** (검색 · `git show` 로도): `**/verdict_results.json` · `docs/reviews/coating_mpm_cluster_stage2b_20261203/results*` · Wave 1E – 1H 의 반환 폴더 (`docs/data/suyoung_3d_wave1*/return_*`) · W_ad 23 런 ③ 판정 · `docs/data/req03_trackb_pellet_20261207/`.  `docs/data` · `docs/reviews` 를 통째로 재귀 검색하지 않는다.
- 서버 접속 · 잡 제출 0.  도구를 고치지 않는다 (고칠 것은 판정문에).  판정문 · 증거에 서버 주소 · 계정 · 개인 경로 · 사람 이름 · 메일을 쓰지 않는다 (리포 공개).

## 9. 돌려받을 것

- **판정문** (아직 없는 파일 · docs/reviews 아래) — Codex: codex_review_mpm3d_shear2_20270101.md · agy: agy_review_mpm3d_shear2_20270101.md.  맨 위 결론을 A · B · C · D · E 마다 (GO / 조건부 GO / HOLD) · 새 지적 (번호 · 등급 · 기대값과 실제값 · 되풀이하는 명령) · 못 본 것.
- **증거** 폴더 하나 (작은 반례 스크립트와 출력) · **ZIP** = `CODEX_MPM3D-SHEAR2-0101_review.zip` 또는 `AGY_MPM3D-SHEAR2-0101_review.zip` (relay 꼴).
- 근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
