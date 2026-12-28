# 붙여넣는 블록 · 감시 줄 · 도는 잡 — 어느 기계든 (늘 실린다)

> 이 파일에는 일부러 `paths` 머리글을 달지 않았다. 묻고 답하는 때와 압축 뒤에도 있어야 하는 규칙이라서다 (머리글이 있으면 맞는 파일을 열 때만 뜨고, 압축되면 사라진다). 기계 하나에만 걸리는 것은 그 기계의 파일에 적는다.

## 블록과 감시 줄

- 공통: 실행 스크립트에 pgrep 중복실행 가드, 출력 grep은 `grep -a`(NUL 오염 대비), watch 스크립트 관례 유지.
  · ⭐ **감시 블록은 `watch -n 30 '…'` 꼴로 준다** (사용자 2026-10-16 *"어느샌가 계속 loop로 주는데 watch 30 으로 줘"*) — 스크립트의 `--loop` · `while :; do …; sleep` 꼴로 주지 않는다.
    따옴표 안에서는 `~` 대신 `$HOME` 을 쓴다 (watch 가 `sh -c` 로 돈다). watch 는 화면 폭보다 긴 줄을 자르니 창을 넓히거나 `cut -c` 로 줄인다.
  · ⭐ **watch 는 잡에 맞춘 감시 스크립트로 준다 — 화면은 '서버매니저' ⑤ 형식** (§소통 · 사용자 2026-12-03 · gabia · kgy 잡도 같다) — squeue · grep 한 줄로 끝내지 않는다.
- ⛔ **붙여넣기 블록에서 저장소 위치를 `git rev-parse --git-common-dir` 로 유도하지 마라** (2026-10-12 gabia) — 메인 저장소에서는 **상대경로(`.git`)** 를 줘서
  사용자 셸의 현재 폴더가 다르면 `cd .git/..` 가 깨진다 (linked worktree 에서만 절대경로). 10-11 블록은 사용자가 마침 `/data/work/repo` 에 있어서 우연히 맞았다.
  ⇒ 메인 저장소 경로를 **직접** 쓴다: gabia `/data/work/repo` · kgy `~/lldvar` (`git -C <그 경로> fetch … && git -C <그 경로> worktree add …`).
  ⛔ **`FETCH_HEAD` 는 worktree 마다 따로다** (2026-11-02 gabia) — 메인에서 `fetch` 하고 다른 worktree 에서 `checkout --detach FETCH_HEAD` 하면
  그 worktree 엔 FETCH_HEAD 가 없어 `--detach does not take a path argument 'FETCH_HEAD'` 로 멈춘다. ⇒ **있는 worktree 를 올릴 때는 `git -C $W fetch … && git -C $W checkout --detach FETCH_HEAD`** (받기와 쓰기를 같은 worktree 에서) ·
  새로 만들 때만 `git -C <메인> fetch … && git -C <메인> worktree add --detach $W FETCH_HEAD` (그 FETCH_HEAD 는 메인 것이라 맞다).
  ⛔ **kgy 줄은 `--filter=blob:none` 사본을 새로 만들지 말고 `~/lldvar` 를 쓴다** (2026-12-23) — 옛 git 은 그 사본에서 `read-tree` · `archive` 를 하면 파일을 **하나씩** 받다가 `Too many open files` 로 멈춘다 (git 2.25.1 로 재현 · 2.43 은 안 그렇다). 따로 사본이 필요하면 `git clone --no-checkout ~/lldvar <자리>` 뒤 원격을 바꾼다 (`tools/zn/start_zn_kgy.sh`) · kgy 줄은 옛 git 으로도 시험한다.
  ⚠ kgy 의 `~/lldvar` 는 메인이 아니라 **`/home/kgy/Yonghoon-DEM-DFT` 의 linked worktree** 다 (`.git` 이 **파일**) — 가드는 `[ -d ~/lldvar/.git ]` 말고 `git -C ~/lldvar rev-parse --git-dir` 로 묻는다 (2026-10-12 `-d` 가드가 kgy 업로드를 막았다). gabia `/data/work/repo` 는 메인 (`.git` 폴더). push 는 두 기계 다 자격 증명을 묻는다.
- ⛔ **tmux 창의 셸(pane pid)을 `kill -STOP` 하면 tmux 가 곧바로 그 프로세스 그룹을 CONT 한다** (2026-09-26 gabia 에서 두 번 헛발질 ·
  tmux 3.4 로 재현). 러너를 얼려 다음 점을 못 띄우게 하려면 **러너 스크립트 bash(창 셸의 자식)만** STOP 하고 `ps -o stat=` 가 `T` 인지 본다 —
  창 셸까지 같이 STOP 하면 둘 다 `S` 로 돌아온다. 러너를 **죽이면** 창이 닫히며 SIGHUP 이 같은 그룹의 mpirun·pw.x 로 갈 수 있다 (돌던 점을 잃는다).
- ⛔⛔ **`pgrep -f <패턴>` 은 자기 자신을 센다 — 개수로 쓰면 틀린다** (2026-09-20 에 **하루 두 번** 밟았다).
  패턴이 명령줄에 들어간 것은 **전부** 걸린다: `watch` 프로세스 · 그 `sh -c` · pgrep 을 감싼 서브셸 ·
  그 패턴을 쓰는 다른 watch. 실측: MD 파이썬이 **2 개**인데 `pgrep -c -f disorder_ensemble_diffusion`
  이 **5** 를 줬다. 같은 함정의 앞선 판 — tmux 대기 스크립트가 자기 래퍼를 세서 **영원히 안 끝났다**.
  ```
  # ⛔ 이렇게 세지 마라
  pgrep -c -f disorder_ensemble_diffusion
  # ✅ comm 으로 거른다 (진짜 그 프로그램만)
  for x in $(pgrep -f disorder_ensemble_diffusion); do
    case "$(cat /proc/$x/comm 2>/dev/null)" in python*) echo $x;; esac; done | wc -l
  ```
  · **살았나 죽었나**만 볼 때는 개수 말고 **PID 를 잡아 `kill -0 <PID>`** 를 쓴다.
  · watch 문자열 안에서 그 패턴을 쓰면 **watch 자신이 걸린다** — 특히 조심.
- ⭐ **진행 신호는 "끝난 것" 이 아니라 "시작한 것" 으로 본다.** MD 러너는 `ensemble_results.json` 을
  런이 **끝나야** 쓴다(`disorder_ensemble_diffusion.py:507`) — 7 시간짜리면 그동안 0 으로 보여서
  멈춘 것처럼 읽힌다. `run_meta.json`(시작 시 기록) 개수를 같이 찍는다.
- **산출물 회수 기본 경로 = `C:\Users\Administrator\Downloads\`** (1저자 지정 2026-09-01).
  scp 블록은 이 경로를 기본으로 쓰고, 받은 뒤 해시 대조까지 한 블록에 넣는다
  (PowerShell `Get-FileHash -Algorithm SHA256` · cmd `certutil -hashfile <경로> SHA256`).

## 도는 잡을 다룰 때 (gabia 와 kgy 에서 배웠다 · 어느 기계에나 걸린다)

- ⭐ **"출력이 멈췄다" 를 죽었다로 읽지 마라 — 90 초 표본으로 가른다** (2026-09-20 실측).
  LOBSTER nscf 가 **20.8 시간** 출력 0 바이트였다. 살아 있었다. 판별은 `/proc` 세 줄이면 된다:
  ```
  PIDS=$(for x in $(pgrep -f <입력파일명>); do [ "$(cat /proc/$x/comm)" = pw.x ] && echo $x; done)
  cpu(){ s=0; for x in $PIDS; do s=$((s+$(awk '{print $14+$15}' /proc/$x/stat))); done; echo $s; }
  T0=$(cpu); sleep 90; echo "$(( ($(cpu)-T0)/100 )) 초 / 90 초 · 랭크 $(echo "$PIDS"|wc -l)"
  ```
  **랭크수 × 90 초에 근접**하면 계산 중이다. 0 이면 멈춘 것. I/O·출력이 0 인 것은 **단서가 아니다** —
  nscf 는 k-점이 **끝나야** 쓰고, Davidson 중엔 디스크를 안 건드린다.
  · 합계가 그 사이면 **랭크마다 따로** 본다 — 10 랭크 중 9 개가 CPU 0 인 채 31 시간을 보낸 좀비가 있었다 (`machine-gabia.md` 의 `--mca btl` 줄).
  · 실측 원가 (gabia CPU 8 랭크 · nat 120 · ecutwfc 70/560): **SCF 10h33m** ·
    **nscf 는 k-점 하나에 ~20 h** (`nbnd=920`, 시작 wfc 가 `546 atomic + **374 random**`, `nosym`).
    LOBSTER 용 큰 nbnd + 난수 밴드가 값을 다 먹는다 — 다음에 같은 계를 돌리면 nbnd·k-격자가
    정말 그 값이어야 하는지 **던지기 전에** 확인한다.
- ⛔⛔ **살아 있는 MPI 잡에 `gdb -p` 를 붙이지 마라** (2026-09-20, 내가 했다).
  gdb 는 붙는 순간 대상을 **정지**시킨다. `timeout` 이 gdb 를 죽이면 랭크가 `T`(stopped) 로
  남을 수 있다 (이번엔 운 좋게 자동 detach 로 풀렸다 — 운이었다). 20 시간짜리 잡에 얹을 위험이
  아니다. ⇒ 진단은 위 `/proc` 표본으로 하고, 그래도 스택이 필요하면 `perf top -p` 를 쓴다
  (읽기만 한다). 상태 확인: `ps -o stat= -p <pid>` 가 `T` 면 `kill -CONT`.
- ⛔ **살아있는 MPI 잡의 환경을 복사해서 새 mpirun 을 띄우지 마라** (2026-09-19, 세 번 헛발질).
  `/proc/<pid>/environ` 의 `OMPI_MCA_orte_hnp_uri`·`ess_base_jobid` 등은 **그 잡의 런타임 상태**라
  새 mpirun 이 옛 데몬에 붙으려다 `mpirun does not support recursive calls` 로 죽는다.
  ⇒ 가져올 것은 **`PATH`·`LD_LIBRARY_PATH`·`OPAL_PREFIX` 셋뿐**이고, 그 다음
  `unset $(env | grep -oE '^(OMPI|PMIX)_[A-Za-z0-9_]*')` 로 전부 지운 뒤
  **`OMPI_ALLOW_RUN_AS_ROOT=1` 만 다시 넣는다**(같이 지워진다).
- ⛔⛔ **`pkill -f "pw.x"` 금지 — 이름으로 잡으면 남의 계산을 같이 죽인다.**
  2026-09-19 실측: LOBSTER 를 8 랭크로 재시작하면서 `pkill -f "pw.x"` 를 썼고,
  같은 기계에서 돌던 **NdP5O14 vc-relax 가 이온스텝 5 에서 같이 죽었다** (03:31,
  Davidson 한가운데서 에러 없이 끊김 — 밖에서 죽인 시그니처). 7시간 51분을 모르고 보냈다.
  ⇒ **입력 파일 이름으로 잡는다** (잡마다 유일하다):
  ```
  pgrep -af "lobster_scf.in"          # ① 먼저 보고
  pkill -f "lobster_scf.in"           # ② 그 다음에 죽인다
  ```
  PID 를 직접 쓰는 것도 좋다. `pw.x`·`python3`·`mpirun` 같은 **공용 이름으로는 절대** 안 된다.
  ⛔ **스크립트 이름도 공용이다** — `disorder_ensemble_diffusion` 으로 잡으면 그 드라이버를 쓰는
  **모든** MD 가 걸린다. 2026-09-21 kgy 에서 `for x in $(pgrep -f disorder_ensemble_diffusion); do
  kill $x; done` 으로 **lpsocl s6/T800 을 43 %(≈7.4 h)에서 죽였다** (cascade 를 잡으려던 것).
  잡을 가르는 것은 `--out_root`·`--label` 같은 **잡 고유 인자**다: `pgrep -af "lpsocl_box331_400ps/s6"`.
- ⭐ **랭크를 바꾸기 전에 스크래치에서 프로브한다** — 돌던 잡을 죽이고 나서 안 되는 걸 알면 최악이다.
  별도 폴더 + `ESPRESSO_TMPDIR=<scratch>` 로 90 초만 띄워 `Parallel version` 헤더와
  `Estimated max dynamical RAM` 만 보고 죽인다. `ESPRESSO_TMPDIR` 이 입력의 `outdir` 을 덮으므로
  **라이브 잡의 `.save` 가 안 다친다**. 2026-09-19 에 이 프로브가 값어치를 했다 —
  바로 죽였으면 LOBSTER 는 죽고 재시작은 segfault 였다.
  ⚠ **견적 줄만 보고 끊는 프로브는 `GFORTRAN_UNBUFFERED_PRECONNECTED=y` 를 준다** (2026-11-17 gabia) — gfortran 이 파일로 가는 출력을 버퍼에 모아서,
  견적 줄이 버퍼에 남은 채 끊으면 **빈칸**이 된다 (1 회차 B144 · I148 · I200 빈칸 → 2 회차 후보마다 2–3 초). SSH 끊김에 대비해 tmux 안에서 돌린다.

## Materials Project 조회

- **Materials Project REST 조회**: ⛔ **403 을 키 문제로 읽지 마라 — Cloudflare 가 UA 를 막는다**
  (2026-09-21 gabia 실측). `urllib` 기본 UA 로 치면 `error 1010 · browser_signature_banned` 로
  **무키 요청도 똑같이 403** 이다. 키는 멀쩡했다(32자 신 API 키).
  ```
  # 판별: 무키 요청도 403 이면 인증이 아니라 문턱이다
  UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
  # urllib: headers={"X-API-KEY": KEY, "User-Agent": UA}   ← UA 를 반드시 준다
  curl -s -H "X-API-KEY: $MP_API_KEY" -H "accept: application/json" <url>   # curl UA 는 대개 통과
  ```
  · ⛔ **정정 2026-09-22: `mp_api` 는 gabia 의 `uma` env 에 있다.** 종전 이 줄은 *"어느 conda env 에도
    없다 (dft·mace·mlipx·sevennet·uma 전부)"* 라고 단언했는데 **틀렸다** — 실측:
    `/data/apps/miniforge3/envs/uma/bin/python -c "import mp_api,pymatgen"` → **ok**.
    나머지 넷(dft·mace·mlipx·sevennet)은 여전히 **없다**(전부 `ModuleNotFoundError` 확인).
    ⇒ **MP·pymatgen 작업은 `uma` env 로 간다.** stdlib REST 는 그 env 를 못 쓸 때의 대안이지 기본이 아니다.
    ⚠ 이 오기를 그대로 믿고 **한 번 우회 경로를 설계할 뻔했다** — env 하나만 물어보면 갈리는 것을
    "전부 없다" 로 적어 둔 게 원인이다. **없다고 쓸 때는 어디까지 봤는지 같이 적는다.**
  · ⚠ **MP 가 id 를 옮기는 중이다** — `mp-1211324` 로 물으면 `mp-aaacqxxk` 가 돌아온다. 기록엔 둘 다 남긴다.
