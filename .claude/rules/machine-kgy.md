---
paths:
  - "**/*kgy*"
  - "tools/doping/*.sh"
  - "tools/doping/li2s_stage2_line/**"
  - "tools/ionic/*.sh"
  - "tools/sei/*.sh"
  - "tools/lib/qe_gpu_runtime.sh"
  - "tools/zn/*_start.sh"
  - "tools/zn/lines/**"
---

# kgy — 블록을 쓰기 전에 읽는다

> 저장소 사본 (`~/lldvar` · 옛 git) 과 도는 잡을 다루는 규칙은 `.claude/rules/machine-blocks.md` 에 있다 — 같이 읽는다.

- **kgy** (RTX3090, QE-GPU + uma env): ssh kgy@59.12.161.91.
  · ⭐ **kgy 에서 gabia 로 바로 scp 가 된다** (2026-10-30 실측 · `scp root@121.78.116.27:<경로> ~/` 가 비밀번호 없이 됐다) — gabia 파일을 kgy 로 옮길 때 WSL 중계가 필요 없다. 반대 방향 (gabia → kgy) 은 안 재 봤다.
  ⛔⛔ **QE-GPU 런타임은 추측하지 말고 `ldd` 로 바이너리에게 묻는다.** 2026-09-08 에
  같은 자리에서 **세 번** 틀렸다: ① conda mpirun 탓 → ② 런처를 뺐더니 `libgomp: TODO`
  → ③ hpcx 를 자동탐지했는데 kgy 의 pw.x 는 **`~/apps/openmpi-4.1.6`** 로 빌드돼 있었다
  (hpcx 에서 오는 건 scalapack 뿐). 머신마다 다르므로 규칙이 아니라 링크가 근거다.
  ```
  ldd <pw.x> | grep -E "libmpi|libnvomp|libgomp"   # ← 항상 여기서 시작
  M=$(ldd <pw.x> | awk '/libmpi\.so/{print $3}')   # 실제 링크된 MPI
  export OPAL_PREFIX=$(dirname $(dirname $M)) PATH=$OPAL_PREFIX/bin:$PATH
  export LD_LIBRARY_PATH=$(dirname $M):<nvhpc>/compilers/lib:/usr/local/cuda-12.6/lib64
  export OMP_NUM_THREADS=1     # libnvomp + libgomp 동시 링크 시 필수
  $OPAL_PREFIX/bin/mpirun --oversubscribe -np 1 <pw.x> -nk 1 -in x.in > x.out
  ```
  ★ `libnvomp` 와 `libgomp` 가 **둘 다** 링크돼 있으면(kgy: libfftw3_omp 가 GNU 를 끌고 옴)
  OpenMP 런타임이 둘이라 `libgomp: TODO` 로 즉사한다 → `OMP_NUM_THREADS=1`.
  `tools/doping/run_force_check_scf.sh` 가 이 전부를 ldd 에서 유도하고, 못 읽으면
  **시작하지 않는다**.
  · pw.x 를 던지기 전 `nvidia-smi` 로 **python3(UMA)가 GPU 를 쓰고 있는지** 본다 — kgy 도 공유다.
  · **uma python = `/home/kgy/apps/miniforge3/envs/uma/bin/python`** (실측 2026-09-20 ·
    fairchem ok · torch 2.8.0+cu128). envs 는 `dft · mpm · uma` 셋이다.
    ⭐ **2026-10-21: uma env 에 simple-dftd3 (python `dftd3`) 1.6.0 을 pip 로 깔았다** — 그 전엔 없어서 W_ad ② 러너 (UMA+D3 · `--d3 dftd3`) 가
    시작을 거부했다 (`No module named 'dftd3'` · kgy 에서 UMA+D3 를 돌린 첫 번째). gabia 와 같은 판 · cp311 manylinux_2_28 휠 ·
    `pip install --dry-run` 에서 dftd3 하나만 (cffi · pycparser 는 있었다) · numpy 2.4.6 · torch 그대로. D3 구현을 바꾸지 않는다.
    ⚠ `/proc/<pid>/exe` 는 `…/bin/python3.11` 로 풀리는데, **버전이 안 박힌 `…/bin/python` 을
    쓴다** — 3.11 이 올라가도 안 깨진다. base 는 `/home/kgy/apps/miniforge3/bin/python3` 라
    `import fairchem` 이 실패한다. tmux·자식 프로세스엔 **절대경로**를 박는다
    (러너면 `--python <절대경로>` 도 같이 — 자식이 base 로 떨어진다).
  · ⭐ **경로를 모르면 `/proc/<pid>/exe` 에게 묻는다 — 추측·히스토리보다 이게 낫다.**
    ```
    pgrep -af disorder_ensemble_diffusion     # ① PID 를 얻는다 (경로는 여기서 안 나온다)
    readlink -f /proc/<pid>/exe               # ② 실제 인터프리터 — 이게 정답이다
    ```
    `pgrep -af` 는 **친 그대로의 토큰**(`python3`)을 주지 해석된 경로를 안 준다. 종전 지침은
    `~/.bash_history` 를 보라고 했는데, **돌고 있는 잡이 있으면 `/proc` 이 더 정확하다**
    (히스토리는 그 줄이 실제로 성공했는지 모른다). 2026-09-20 에 이걸로 한 번에 잡았다.
