# Li₂S 2 단계의 시작 줄 — 틀과 채우는 법

줄은 둘이다. 작은 셀 (A · kgy) 과 큰 셀 (B · gabia). 스크립트는 틀 하나에서 나온다. 붙일 줄은 노트에 있다: `kb/projects/li2s_stage2a_kgy_line_2026_12_30.md` · `kb/projects/li2s_stage2b_gabia_line_2026_12_30.md`.

| 파일 | 무엇 |
|---|---|
| `start.tmpl.sh` | 두 기계가 같이 쓰는 스크립트의 틀 (시작 · watch · stop · upload) |
| `doc_a.tmpl.md` · `doc_b.tmpl.md` | 노트의 틀 |
| `install.py` | 틀에 대상 파일 · 계획 해시 · 지문을 채워 스크립트와 노트를 쓴다 |

고치면 이 차례로 다시 만든다. 봉인 지문은 `0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe` 다.

1. 대상 파일: `python3 tools/doping/li2s_stage2.py targets --expect-seal <봉인> …` (1 단계와 큰 셀의 원자료에서 만든다).
2. 계획 해시: `python3 tools/doping/li2s_stage2.py dft-plan --expect-seal <봉인> --targets <대상 파일> --bundle A` (B 도) 의 `PLAN_SHA`.
3. `python3 tools/doping/li2s_stage2_line/install.py . <대상 파일> <A|B> <계획 해시> <YYYY-MM-DD>` 를 두 번.
4. 시험: `python3 tools/doping/li2s_stage2.py --selftest` · `python3 tools/doping/test_li2s_stage2_kgy.py` (kgy 의 옛 git 으로는 `GITBIN=<git 2.25.1 의 bin>`) · `… --mutate`.

⚠ 이미 붙인 줄의 스크립트는 처음에 푼 도구로 이어 돈다. 그래도 도는 동안에는 `li2s_stage2.py` · `run_li2s_stage0_kgy.sh` · `watch_li2s_stage0.sh` 와 대상 파일을 고치지 않는다 — 지문이 달라지면 새로 붙이는 줄이 시작하지 않는다. 이 셋은 금속 자리 계산의 줄 (`tools/doping/metal_site_gabia.sh`) 의 지문에도 들어 있다. 그 계산의 눈금 단계는 끝났고, 금속 단계의 줄을 만들 때 지문을 다시 박는다.
⚠ Γ 한 점의 입력은 `K_POINTS gamma` 로 적는다. `automatic 1 1 1` 이면 큰 셀의 메모리가 두 배라 48 GB 에 안 들어간다.
