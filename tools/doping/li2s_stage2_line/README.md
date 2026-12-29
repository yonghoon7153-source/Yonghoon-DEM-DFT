# Li₂S 2 단계의 시작 줄 — 1 단계가 올라온 뒤에 앉힌다

여기 있는 것은 **아직 쓰지 않은 준비물**이다. 러너와 감시는 도는 1 단계의 지문에 묶여 있어서 (`tools/doping/li2s_stage1_kgy.sh` 의 PINS), 고칠 곳을 덧댐 (patch) 으로만 두고 원본은 건드리지 않았다.

| 파일 | 무엇 |
|---|---|
| `runner_watch.patch` | `run_li2s_stage0_kgy.sh` · `watch_li2s_stage0.sh` 에 2 단계 (`MODE=S2`) 를 더하는 덧댐 |
| `start.tmpl.sh` · `doc.tmpl.md` | kgy 에 붙일 스크립트와 노트의 틀 |
| `install.py` | 틀에 대상 파일 · 계획 해시 · 지문을 채워 `tools/doping/li2s_stage2_kgy.sh` 와 `kb/projects/li2s_stage2_kgy_line_<날짜>.md` 를 쓴다 |
| `rehearse.sh` | 임시 폴더에 앉혀 놓고 가짜 kgy 에서 끝까지 돌려 본다 (저장소는 안 바꾼다) |

구동기는 `tools/doping/li2s_stage2.py`, 줄 시험은 `tools/doping/test_li2s_stage2_kgy.py` 다.

## 앉히는 차례

구동기의 명령에는 모두 봉인 지문을 붙인다: `--expect-seal 0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe`.

1. 1 단계가 `db/raw/li2s_cathode_doping_stage1_2026_12_28/` 에 올라왔고 순위를 읽었다. 그 전에는 하지 않는다.
2. 사용자가 2 단계 (`D-2026-12-28-li2s-stage2-dft-check` — 규칙 · 상한 60 GPU-h · 기준상 vc-relax 10 개까지) 를 승인했고 원장에 비준으로 적었다. 구동기와 시작 줄은 비준 전이면 시작하지 않는다.
3. 대상 파일: `python3 tools/doping/li2s_stage2.py targets --src1 <올라온 폴더> --src1-sums <그 폴더 SHA256SUMS 의 지문> --out db/properties/li2s_cathode_doping_stage2_targets_<날짜>.json`
4. `git apply tools/doping/li2s_stage2_line/runner_watch.patch` → 두 파일의 `--selftest` (러너 90 · 감시 120). ⚠ `run_li2s_stage0_kgy.sh` 는 금속 자리 계산의 줄 (`tools/doping/metal_site_gabia.sh`) 의 지문에도 들어 있다. 그 줄을 이미 붙였으면 상관없고 (처음 푼 도구로 돈다), 아직이면 지문을 다시 박는다.
5. 계획 해시: `python3 tools/doping/li2s_stage2.py dft-plan --targets <대상 파일>` 의 `PLAN_SHA`.
6. `python3 tools/doping/li2s_stage2_line/install.py . <대상 파일> <계획 해시> <YYYY-MM-DD>`
7. 시험: `python3 tools/doping/test_li2s_stage2_kgy.py` (kgy 의 옛 git 으로는 `GITBIN=<git 2.25.1 의 bin>`) → 커밋 · 푸시 → 노트의 시작 줄을 준다.
8. 이 폴더는 지운다 (덧댐은 이미 들어갔고, 줄은 노트에 있다).

**확인해 둔 것 (2026-12-29 밤 · 검사용 · run 아님)**: 장난감 대상으로 지은 입력 일곱 가지를 진짜 QE 7.4 (CPU) 와 진짜 유사퍼텐셜로 열어 봤다. 러너가 부르는 깊이에서 모두 오류 없이 열렸고, 전자 수는 다 짝수, 메모리 어림은 많아야 12.6 GB 다. 진짜 대상에 새 원소가 들어오면 그 입력도 시작 전에 이렇게 한 번 열어 본다. 가짜 pw.x 로 도는 줄 시험은 유사퍼텐셜의 경로가 틀린 것을 못 잡는다 (12-29 gabia 의 금속 자리 줄에서 겪었다).

⛔ `rehearse.sh` 와 줄 시험은 장난감 대상 (도펀트 둘) 으로 돈다. 거기서 나온 대상 파일 · 스크립트 · 노트를 저장소에 넣지 않는다.
