---
paths:
  - "**/*gabia*"
  - "tools/zn/*.sh"
  - "tools/zn/lines/**"
  - "tools/electronic/*.sh"
  - "tools/elastic/*.sh"
  - "tools/wad/*.sh"
  - "tools/sei/*.sh"
  - "tools/lib/qe_gpu_runtime.sh"
---

# gabia — 블록을 쓰기 전에 읽는다

> `CLAUDE.md` 의 '계산 자원' 에서 옮긴 글이다 (12-29). **GPU pw.x 와 UMA 를 같이 돌리는 예외는 지금 0 건이다** — 새로 하려면 새 결정을 받는다. 원장에 `active` 로 남은 셋 (10-14 · 10-19 · 12-01) 도 정해 둔 끝이 지나 효력이 없다. 기록과 이 파일에서 고친 한 줄의 원문은 `kb/methodology/gabia_coexist_exceptions_archive_2026_12_29.md` 에 있다.
> 도는 잡을 다루는 규칙 (죽이기 · 멈춘 것처럼 보일 때 · gdb · 랭크 바꾸기) 은 어느 기계에나 걸려서 `.claude/rules/machine-blocks.md` 에 있다 — 같이 읽는다.

- **gabia** (A6000 단일 GPU, QE-GPU + fairchem/UMA): root@121.78.116.27. **pw.x와 UMA 동시 실행 금지** (VRAM 47/48 GB 점유 사례) — nvidia-smi 로 확인 후 실행.
  · ⭐ **어느 잡이 GPU 냐를 먼저 가른다 — 2026-09-22 에 여기서 틀렸다.**
    **GPU 줄**: **탄성(el)** · NEB(`qe-7.4.1-gpu/bin/neb.x`) · G1 · PP-swap vc-relax · UMA MD/담금질.
    **CPU 줄**: LOBSTER SCF/nscf 등 `qe-7.4.1-cpu` 빌드.
    ⇒ **CPU pw.x 와 UMA 는 공존한다**(2026-09-22 실측: LOBSTER 8랭크 CPU 799 %·RSS 39.6 GB 가
      UMA 담금질 시작 전후로 **불변**). 금지는 **GPU pw.x ↔ UMA** 에만 걸린다.
    ⚠ 이 공존은 2026-09 의 기록이다 — 2026-10-11 부터 **QE 의 run 은 GPU 에서만 한다** (`CLAUDE.md` 의 '계산 자원'). CPU pw.x 는 검사로만 쓴다.
  · 📏 **VRAM 실측**: **탄성 41 GB** (`kb/projects/cascade_rebuild_log_2026_09.md` §3-1 —
    그것 때문에 **V100 서버를 새로 세웠다**) · **UMA 담금질 120원자 1.5 GB**(호스트 RSS 2 GB).
    ⇒ 탄성 + UMA = 42.5/49 GB 로 **들어는 가지만** 여유 6.5 GB 다. 47/48 사례의 재현이라 **안 한다** (살아 있는 예외 0 건)
    (modelc_2x 23_p 실측 **30.6 GB (첫 SCF) → 40.0 GB (09-29 01:26)** — pw.x VRAM 은 계산 단계마다 다르다 · 기록 피크 41.2 GB
    + li2s 120 원자 MD 1 런 **2.0 GB** = 최악 43.2 / 49.1 GB). ⚠ 한 시점 값으로 '보통' 을 말하지 마라 — 첫 SCF 의 30.6 을 보통으로 적었다가 틀렸다.
  ⚠ 내가 `build_elastic_strain_inputs.py`(입력 **생성기**)만 보고 *"탄성은 DFT SCF 니까 CPU"* 라고
    단정했다가 틀렸다. **생성기는 실행 경로를 말해 주지 않는다** — 러너 스크립트의 바이너리 경로를 본다.
  · UMA python = **`/data/apps/miniforge3/envs/uma/bin/python`** (envs: dft·mace·mlipx·sevennet·uma).
    tmux 커맨드에는 **절대경로**를 박는다 — base 의 `python3` 는 fairchem 이 없다.
    ⛔ `pgrep -af` 는 **친 그대로의 토큰**(`python3`)을 주지 해석된 경로를 안 준다 — 여기서 경로를 캐지 않는다
    (2026-09-12 실패). 모르면 `~/.bash_history` 의 `conda activate` 줄이 답이다.
    ⇒ 도는 잡이 있으면 `readlink -f /proc/<pid>/exe` 가 히스토리보다 정확하다 (2026-09-20 kgy · `machine-kgy.md` 에 두 줄).
  · ⭐ **CPU pw.x 를 1 랭크로 돌리지 마라 (2026-09-19 실측, 6.8 배)**. LOBSTER SCF 가
    `-np 1 · OMP=8` 로 돌고 있었는데 **CPU 118 %** 였다 — 20 코어 중 1.2 개. iteration 1 이
    **4시간 40분**을 넘겼고 그대로면 며칠이었다. `-np 8 -nk 2` 로 **798 %**, 하룻밤으로 줄었다.
    (⚠ 지금은 **검사 (메모리 프로브) 에만** 쓰는 법이다 — run 은 GPU · 2026-10-11 사용자.)
    ```
    pw.x = /data/apps/qe-7.4.1-cpu/PW/src/pw.x   (libmpi = /lib/x86_64-linux-gnu, GNU OpenMP)
    mpirun = hpcx (PATH 앞단) + **--allow-run-as-root 필수** (root 계정이라 가드에 막힌다)
    mpirun --allow-run-as-root --bind-to none --mca btl self,vader -np 8 pw.x -nk 2 -inp x.in
    ```
    · ⛔ **`--mca btl self,vader` 를 빼지 마라** — 안 주면 단일 노드인데도 OpenMPI 가 TCP 를 쓴다. 2026-08-31 modelc nscf 는
      `btl_tcp … recv failed: Connection reset by peer` 한 줄 뒤 10랭크 중 9개가 CPU 0 으로 **31 h 좀비**였다
      (`run_gap_nscf_gabia.sh`·`run_sese_gpu.sh` 는 이미 기본값). 2026-09-23 Nd k-탐침이 이 예시대로 떠서 같은 줄을 1번 찍었다 —
      이번엔 오류 뒤에도 out 이 자랐다(무해). 판별은 CPU 합계가 아니라 **오류 뒤 out 이 자라는가 · 랭크별 CPU** 다.
    · **랭크를 올려도 총 메모리가 안 는다** — 실측 `Estimated max dynamical RAM` 총계가
      np 2/4/8 에서 전부 **~33 GB** (16.65 / 8.33 / 4.17 GB per process). 메모리 걱정 말고 올려라.
    · **OMP 는 여기서 거의 일을 안 한다** (8 스레드에 118 %). `OMP_NUM_THREADS=1` + 랭크로 간다.
      kgy 와 달리 `libnvomp` 는 없어서 즉사는 안 하고 **느려지는** 형태로 나타난다.
  · **GPU pw.x · neb.x 의 실행 환경**도 kgy 와 같은 법으로 바이너리에게 묻는다 (`ldd`) — `tools/lib/qe_gpu_runtime.sh` 의 `qe_gpu_require` 가 그 일을 한다. 까닭과 손으로 하는 법은 `machine-kgy.md` 에 있다.
  · ⏸ **GPU pw.x 를 BFGS 스텝 끝에서 세웠다가 이어 돌리는 법과, 정말 이어졌는지 보는 네 줄**은 보관 파일의 첫 기록에 있다 (2026-10-01 · strain_23_m · 도구 `tools/elastic/pause_relax_at_bfgs.sh`). 세우려면 그때마다 새 결정을 받는다.
