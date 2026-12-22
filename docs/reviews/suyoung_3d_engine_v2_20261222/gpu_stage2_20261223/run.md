# 붙이는 법 — 수영 3D 엔진 v2 · GPU 단계 ②

> `DEVELOPMENT_DATA_ONLY` · `physics_result: false`.  무엇을 왜 돌리나 = `plan.md`.
> 서버에 들어가기 · 붙이기 · 파일 옮기기는 1저자만 한다.  `<포트>` · `<계정>` · `<주소>` · `<저장소>` 는 빈칸이다 — 리포에 적지 않는다.

## 0. 붙이기 전

- 블록의 둘째 줄 `GPU2_REPO='<계정>/<저장소>'` 를 공개 저장소의 이름으로 바꾼다 (깃허브 주소에서 `github.com/` 뒤의 두 낱말).  세션이 채팅으로 드리는 블록에는 채워져 있다.
- 서버가 깃허브를 못 읽을 때만: 세션이 드리는 `gpu2_code.tgz` 를 홈에 올린다 — `scp -P <포트> gpu2_code.tgz <계정>@<주소>:~/`

## 1. 블록 1

1. 서버에 들어가 `block1.txt` 를 **통째로** 붙인다 (첫 줄 `set +H`).  붙이면 점검만 한다.
   - 끝에 **✅ 점검 모두 통과** 가 나와야 한다.  ⛔ 가 있으면 그 줄이 까닭이다.  고친 뒤 `bash ~/suyoung3d_gpu2_b1_20261223/gpu2_tool.sh check`.
   - **붙여넣기가 깨짐** 이 나오면 아무것도 하지 않은 것이다.  다시 붙인다.
2. 낸다 (한 줄):
   ```
   bash ~/suyoung3d_gpu2_b1_20261223/gpu2_tool.sh start
   ```
3. 본다 (Ctrl-C 로 나온다 · 잡에는 영향 없음):
   ```
   watch -n 30 bash ~/suyoung3d_gpu2_b1_20261223/gpu2_tool.sh status
   ```
4. 큐에서 사라지면 (약 2 시간 [추정]):
   - 맨 위가 `[b1] DONE` 또는 `DONE_WITH_FAILURES` → 5 로.
   - `[b1] CUT` 이거나 `NEW` · `CUT` · `RUNNING` 인 항목이 남음 → **2 의 줄을 그대로 한 번 더**.  멈춘 데서 이어 간다.
   - `[b1] REFUSED` → 그 줄의 까닭을 세션에 붙여 준다.  계산은 하나도 하지 않았다.
5. 묶는다:
   ```
   bash ~/suyoung3d_gpu2_b1_20261223/gpu2_tool.sh collect
   ```
6. 내 컴퓨터로 가져와 세션에 올린다:
   ```
   scp -P <포트> <계정>@<주소>:~/suyoung3d_gpu2_b1_20261223/gpu2_b1_return.tgz .
   ```
7. (세션) `python3 scripts/suyoung_3d_engine_gpu2_judge.py gpu2_b1_return.tgz --save <기록 폴더>` → 표 하나와 "블록 2 를 열 수 있다 / 열지 않는다".

## 2. 블록 2 — 세션이 블록 1 을 읽고 통과라고 한 뒤에만

1. `block2.txt` 를 통째로 붙인다 → ✅ 점검 모두 통과.
2. 낸다 (잡 넷 · 카드 한 장씩):
   ```
   bash ~/suyoung3d_gpu2_b2_20261223/gpu2_tool.sh start --block1-passed
   ```
   카드가 모자라면 골라서 낸다: `… start --block1-passed base again` (이름 = `base` · `again` · `renumber` · `shake`).  나머지는 나중에 같은 줄로.
3. 본다: `watch -n 30 bash ~/suyoung3d_gpu2_b2_20261223/gpu2_tool.sh status`
4. 끊겼으면 2 의 줄을 다시.  끝난 것과 큐에 있는 것은 건너뛴다.
5. 묶고 가져온다: `… gpu2_tool.sh collect` → `gpu2_b2_return.tgz`.

## 3. 끝 판정 (내기 전에 적음)

| 화면 | 뜻 | 할 일 |
|---|---|---|
| `DONE` | 모든 항목이 끝남 | collect |
| `DONE_WITH_FAILURES` | 계산이 스스로 멈춘 항목이 있음 (`FAILED` 줄에 까닭) · 할 수 있는 것은 다 함 | collect.  다시 할지는 세션이 정한다 (`… start retry`) |
| `CUT` · 큐에 없는데 `RUNNING` | 시간이 다 됐거나 노드가 내려감 | 같은 start 줄 |
| `NOT_REACHED` | 침대가 걸음 한도 안에 목표 압력에 닿지 못함 | 그대로 둔다 (결과의 하나) |
| `REFUSED` | 문 앞에서 멈춤 (코드 · 판 · 카드) | 세션에 알림 |

## 4. 그 밖

- **멈추고 싶을 때**: `bash ~/<블록 폴더>/gpu2_tool.sh stop` — 우리 잡에만 신호를 보낸다.  상태를 저장하고 끝나므로 나중에 이어 갈 수 있다.
- **점검이 보는 것**: 붙여넣기 지문 · 코드 15 개의 지문 (정해 둔 커밋) · python 3.10 · numpy 1.26.4 · taichi 1.7.3 · 같은 이름 잡 · 계정의 카드 5 장과 CPU 100 · 빈 카드 · 디스크 (블록 1 = 8 GB · 블록 2 = 45 GB) · 배정 끝 (2027-01-02).
- **잡 안에서 먼저 보는 것**: 코드 지문 · 판 · 카드 한 장 · 빈 메모리 · Taichi 가 정말 카드에서 도는가 (카드를 못 찾으면 Taichi 는 말없이 CPU 로 돈다).
- **서버에 남는 것**: 단계 끝의 상태 파일 (블록 2 = 약 14 GB).  묶음에는 이름 · 크기 · 지문만 들어간다.  세션이 지워도 된다고 할 때까지 둔다.
- **세션이 블록을 다시 만들 때**: `python3 scripts/make_suyoung_3d_engine_gpu2_blocks.py` (`--check` 는 견주기만 · `--make-code-tgz` 는 코드 묶음).

## 5. 확인하지 못한 것

- GPU 에서는 아무것도 돌려 보지 않았다.  이 기계에는 카드가 없다.  확인한 것은 같은 블록을 아주 작은 크기로 CPU 와 흉내 낸 Slurm 에서 끝까지 돌린 것이다 (`trial.md`).
- [미확인] 그 서버의 Slurm 이 `--signal=B:TERM@600` 을 켜 두었는지.  안 오면 시간이 다 될 때 SIGTERM 이 오고 (보통 30 초 뒤 강제 종료), 그래도 5,000 걸음마다 저장한 상태에서 이어 간다.
- [미확인] 로그인 노드에서 `raw.githubusercontent.com` 이 열리는지 (깃허브가 열리는 것은 기록에 있다).  안 되면 0 의 둘째 길.
- [미확인] 디스크 할당량.  점검은 파일 시스템의 빈 자리만 본다.
