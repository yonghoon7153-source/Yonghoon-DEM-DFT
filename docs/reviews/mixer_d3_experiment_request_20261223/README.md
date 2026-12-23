# 믹서 D3 실험 요청문 (2 단계 · `SELF-254`) — 초안과 근거 (2026-12-23)

> **지위** — **초안 2판** (두 창 판정 = 둘 다 HOLD → 고침 · 대조표 `docs/reviews/rebuttal_compare_mxd3_expreq_20261223.md`) · 보내지 않음 · 보내는 사람 = 1저자.  보내기 전에 두 반박 창 (Codex · agy) 이 같은 요청서로 본다 (등록 v3 §8-1 Q7 · `docs/reviews/rebuttal_mixer_d3_exp_request_20261223.md`).
> **옛 판** — 11-04 뼈대 `docs/reviews/mixer_precal_experiment_request_outline_20261104.md` · 합본 초안 `docs/reviews/mixer_precal_experiment_request_combined_draft_20261104.md` 를 지도 결과 뒤 다시 쓴 것이다.  합본 초안의 언로딩 원측정 (Ⓐ) 은 12-09 부터 보류라 넣지 않았다.

| 파일 | 무엇 |
|---|---|
| `request.md` | 보낼 글 (읽는 사람 = 승인하실 분과 측정하실 분) |
| `fig_request.png` · `.svg` · `.csv` | 그림 1 · 값 (판독 파일에서 읽어 만든다) |
| `make_fig.py` | 그림 만들기 (`python3 docs/reviews/mixer_d3_experiment_request_20261223/make_fig.py`) |

## 글의 숫자는 어디서 왔나

| 글 | 값 | 근거 |
|---|---|---|
| 0.2 · 21 · 212 배 | Bo_code 0.21244 · 21.244 · 212.44 | 등록 v3 §2 축 정의 (SE–SE 당기는 힘 / SE 알갱이 무게) |
| SE 의 1/10 · SE 와 같음 | γ_AM/γ_SE = 0.10 (U) · 1.00 (C) | 같은 표 |
| 10.6 · 20.7 · 96.4 · 93.0 % | 10.629 · 20.723 · 96.379 · 93.037 | `docs/data/mixer_d3_r1b3_readout_436522_20261223/README.md` §2 |
| "가르지 못했습니다" (0.2 배) | 좌표 범위 [−0.12, +0.79] · [−0.18, +0.83] %p 가 0 을 품음 | 같은 README §3 |
| 4.1 %p · 1.8 %p · 기준 | +4.138 · −1.753 %p (n = 3) · 군집 구간 상단 ≤ −2.0 과 접촉 구간 하단 ≥ +2.0 을 함께 | `docs/data/mixer_b2_readout_400600_20261209/README.md` §3 |
| 떼는 힘의 비 약 0.3 · 1.0 | √0.10 = 0.316 · √1 = 1 (같은 탐침 · 기하평균 규칙 · 매끈한 면) [산술] | `docs/hetero_thesis.md` §2 |
| 1 µm · 9 µm · 4 µm · 0.15 mm | 실물 지름 (SE · 큰 NCM · 작은 NCM) · 모형 SE 의 지름 (묶음 배수 151.4) | 등록 v3 §2 · 생성기 `scripts/make_mixer_deck.py` |
| 3.9–4.4 · 1.6–1.9 %p | 95 % 대응 t 구간 [+3.903, +4.372] · [−1.899, −1.607] | `docs/data/mixer_b2_readout_400600_20261209/README.md` §3 |

## 글에 넣지 않은 것

- *"코팅 효과가 …"* · 세 점을 잇는 선 · 문턱 · 시드 하나로 한 유의성 · 실제 물성값 (등록 v3 §6 의 금지 목록).
- 혼합지수 M — 격자마다 C − U 의 부호가 달라 적지 않았다 (판독 README §2).
- 장비 · 시료 · 사람 · 일정 — 1저자와 승인하실 분이 정한다 (빈칸).
