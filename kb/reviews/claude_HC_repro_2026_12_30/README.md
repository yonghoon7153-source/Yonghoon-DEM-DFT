# HC 에 붙이는 확인 — Li₂S 1 단계의 순위를 읽은 뒤에 스스로 해 본 것 (2026-12-30)

새 계산이 아니다. 올라온 1 단계 자료 (`db/raw/li2s_cathode_doping_stage1_2026_12_28/kgy_END_0`) 를 등록된 판독기의 함수로 다시 읽어, 순위가 무엇에 기대는지 본 것이다. 판정도 규칙도 바꾸지 않는다.

- `checks.py` — 저장소 맨 위에서 `python3 -B kb/reviews/claude_HC_repro_2026_12_30/checks.py` (1 분 안 · numpy). 에너지는 찍지 않고 크기의 갈래 (0.02 · 0.05 · 0.10 · 0.20 eV) 만 찍는다. 값은 `db/raw/li2s_cathode_doping_stage1_2026_12_28/read/rank.json` 에 있다.
- `checks.out` — 그 출력.
- `memory.txt` — pw.x 의 메모리 어림 (검사용 · 돌린 것이 아니라 어림 줄을 읽고 끊었다).

물음은 요청서 `kb/reviews/codex_HC_prompt_li2s_cathode_doping_stage2_2026_12_30.md` 에 있다.
