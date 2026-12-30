# HC 에 붙이는 확인 — Li₂S 1 단계의 순위를 읽은 뒤에 스스로 해 본 것 (2026-12-30)

새 계산이 아니다. 올라온 1 단계 자료 (`db/raw/li2s_cathode_doping_stage1_2026_12_28/kgy_END_0`) 를 등록된 판독기의 함수로 다시 읽어, 순위가 무엇에 기대는지 본 것이다. 판정도 규칙도 바꾸지 않는다.

- `checks.py` — 저장소 맨 위에서 `python3 -B kb/reviews/claude_HC_repro_2026_12_30/checks.py` (1 분 안 · numpy). 에너지는 찍지 않고 크기의 갈래 (0.02 · 0.05 · 0.10 · 0.20 eV) 만 찍는다. 값은 `db/raw/li2s_cathode_doping_stage1_2026_12_28/read/rank.json` 에 있다.
- `checks.out` — 그 출력.
- `repro_*.py` · `repro_*.out` — 두 회신을 받은 뒤에 그 지적을 우리 코드로 다시 센 것 (12-30 낮 · 리뷰어의 코드를 쓰지 않았다 · 새 계산 없음 · 스크립트마다 한 줄로 다시 돌린다).

| 스크립트 | 무엇을 보나 |
|---|---|
| `repro_judge.py` | 지어낸 기록을 진짜 판독기 (`li2s_stage2.py read_out`) 에 넣는다 — 보류된 도펀트가 순서에 들어가나 · 끝점보다 낮은 안장점을 받나 · 빈 대조가 지나가나 |
| `repro_size.py` | 두 셀에서 갈리는 짝 · 층의 선 · 열쇠에서 비용의 몫 · 다른 열쇠로 센 묶음 |
| `repro_arr.py` | 0.10 eV 안의 다른 배치 · 셀을 키울 때 상태마다 오르는 양 · 풀어낼 공공이 둘인 도펀트 · Zn 의 첫 껍질 배치가 이긴다면 |
| `repro_geo.py` | Al · Ga 의 탈출과 방출이 시작하는 공공과 그 사이의 홉 수 · 먼 홉의 끝점 차 |
| `repro_ewald.py` | 공공과 도펀트의 거리와 이웃 상의 수 · 점전하로 어림한 셀 크기의 몫 (마델룽 상수로 확인) |
| `repro_rules.py` | R3 과 R6 이 어긋나는 비율 · 개정 B 의 반례 · 힘의 최대만 볼 때의 오차 |
| `repro_refs.py` | 기준상을 하나 뺐을 때 · 0 단계 DFT 길 둘의 봉우리와 힘 (원문에서) |

- `memory.txt` — pw.x 의 메모리 어림 (검사용 · 돌린 것이 아니라 어림 줄을 읽고 끊었다).

대조표는 `kb/reviews/claude_HC_reconcile_li2s_cathode_doping_stage2_2026_12_30.md` 이고, 물음은 요청서 `kb/reviews/codex_HC_prompt_li2s_cathode_doping_stage2_2026_12_30.md` 에 있다.
