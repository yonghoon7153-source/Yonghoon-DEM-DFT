#!/usr/bin/env bash
# =============================================================================
# new_server_ibb_setup.sh — 학교 GPU 클러스터 (ibb · Slurm · 1저자 몫 RTX 3090 24 GB × 3) 를 kgy · gabia 와 같은 환경으로.
#   붙여넣기 단계별 (한 번에 다 돌리는 스크립트가 아니다) · 1저자가 붙여넣고 출력을 Claude 에게 돌려준다.
#   관리자 답 (12-02): GPU 노드끼리 고속망 · 3090 최대 4 장 묶기 가능 (우리 한도 동시 3 장) · 연속 최대 7 일 · 붐비면 사용자끼리 일정 조정 ·
#     GPU 노드에서 CPU 만 쓰는 잡도 됨 (카드 한 장 몫 20 스레드 · 최대 60 · 그동안 남의 GPU 잡이 기다릴 수 있다) · GPU 노드 CPU 60 과 cpu-60 은 따로 동시에 된다
#
#   원본: setup/new_server_esp_setup.sh (kgy · Phase 1–9) · 기록 kb/methodology/esp_z590_setup.md (kgy) · kserver116_setup.md (gabia)
#   ⭐ 새로 짜지 않고 있는 도구를 쓴다 (코드 규율 사다리):
#      빌드   tools/vgcf_hbn/build_qe_neb_gpu_kgy.sh  (QE 7.4.1 GPU pw + neb · NVHPC 루트 · cuda-cc 를 기계에서 유도 · V100 도 이것)
#      실행   tools/lib/qe_gpu_runtime.sh             (MPI · 라이브러리를 ldd 로 바이너리에게 묻는다 · 못 읽으면 시작 안 함)
#      UMA    tools/modelc_v3/uma_smoke.py            (체크포인트 · GPU 한 점)
#
#   kgy · gabia 와 같은 것
#     · QE 7.4.1 GPU — NVHPC 24.11 · 번들 CUDA 12.6 · HPC-X · cc86 (3090) · pw.x + neb.x (ph.x 는 GPU 판 없음 — CPU 빌드)
#       ⚠ 우리 도구가 출력 머리 'Program PWSCF v.7.4.1' 을 검사한다 (b2o3_bo_dft.py · b2o3_site_dft.py) — NGC 컨테이너 (최신 7.3.1) 는 안 된다
#     · conda (miniforge3) envs dft · uma — uma = kgy 의 pip 목록 그대로 (torch 2.8.0+cu128 · fairchem · ASE · simple-dftd3)
#       ⚠ K1 카드: gabia (fairchem 2.19 · ASE 3.28) 와 kgy (2.21 · 3.29) 는 판이 다르다 · 'α 에 들어가는 런은 한 기계 · 한 판'
#     · ~/work/pseudo (gabia /data/work/pseudo 사본 · SSSP 1.3.0 PBE + Nd + pslibrary PAW) · ~/.cache/fairchem (uma-s-1p1 · HF_HUB_OFFLINE=1)
#     · 경로 배치 = kgy 와 같다 (~/apps/nvhpc/Linux_x86_64/24.11 · ~/apps/qe-7.4.1-gpu · ~/apps/miniforge3 · ~/work)
#   다른 것
#     ① sudo · apt 없음 — 점검만 (Phase 0)
#     ② 계산은 전부 Slurm 잡 (sbatch) — tmux 러너가 아니다 · --time 은 7 일 이하 (긴 이완은 다시 잇기를 미리 정한다)
#     ③ 빌드 · 검증은 GPU 1 장을 잡은 잡 안에서 (CPU 전용 잡도 관리자가 허락했지만 — 빌드 직후 그 GPU 로 바로 확인하려고)
#     ④ ibb 의 주소 · 포트 · 계정은 이 파일에 쓰지 않는다 — ibb 에서 당기므로 필요 없다 (lab 우회 때만 1저자 ssh 이름 $IBB) · Slurm 계정은 필요하면 ACCT=… 로
#     ⑤ 7 월 CPU 빌드 ~/qe-7.4.1 · ~/comp2_eps 는 그대로 둔다 (새 것은 ~/apps · ~/work 아래)
#   ⛔ 못 하는 것: 관리자 설정 (모듈 · 파티션 · 노드 사이 연결) 은 안 바꾼다 · 노드 사이 연결 속도는 [미확인] (Phase 7 이 node.txt 에 적기만 한다)
#     · kgy pip 목록이 그대로 안 깔리는 줄 (로컬 · git 설치) 은 Phase 3 이 이름만 보여 준다 — 손으로 맞춘다
#
#   차례: 0 점검 → 1 저장소 → 2 옮기기 (ibb 에서 직접 · kgy 목록 · gabia pseudo · UMA 체크포인트 · NVHPC) → 3 conda → 4 빌드 잡 → 5 ~/.bashrc
#         → 6 검증 + 보정 잡 (UMA · 환경 기록 · 같은 입력 kgy 9m45s / gabia 2m42s 와 대조) → 7 3 장 시험 잡 → 8 요약
# =============================================================================


##############################################################################
# PHASE 0 — 점검 (ibb 로그인 노드 · 읽기만)
##############################################################################
set +H
echo "== 파티션 · GPU"; sinfo -h -o '%P %a %l %D %G' | sort -u
echo "== 노드"; sinfo -h -N -p rtx3090,cpu -o '%N %P %G %c %m %t' 2>/dev/null | sort -u
echo "== qos"; sacctmgr -nP show qos format=name,maxtresperuser,maxwall 2>/dev/null | grep -E "rtx3090|cpu-60" || true
echo "== 홈 디스크 (NVHPC 설치 ≈ 11 GB · 저장소 ≈ 4 GB · conda ≈ 10 GB)"; df -h ~ | tail -1; (quota -s 2>/dev/null | tail -2) || true
echo "== 도구"; for c in gcc g++ gfortran make git rsync curl wget python3; do printf '%-9s %s\n' $c "$(command -v $c || echo 없음)"; done
gcc --version | head -1; git --version
echo "== 7 월 것"; ls -d ~/qe-7.4.1/bin/pw.x ~/comp2_eps/pseudo ~/apps ~/work 2>&1
echo "== 인터넷"; for u in https://developer.download.nvidia.com/hpc-sdk/24.11/md5sum.txt https://download.pytorch.org/whl/cu128/ https://gitlab.com https://github.com https://pypi.org/simple/; do printf '%-66s %s\n' $u "$(curl -s -o /dev/null -w '%{http_code}' -m 20 $u)"; done


##############################################################################
# PHASE 1 — 저장소 (ibb 로그인 노드) · 그림 PNG 는 안 꺼낸다 (lab 과 같은 sparse) · 대피 동안은 대피 브랜치
#   ⚠ 인증을 묻는 줄이라 맨 끝에 한 줄로 둔다 (뒤 일은 && 로 잇는다) · git 이 2.25 보다 낮으면 (Phase 0) Phase 3 의 conda 로 git 을 깔고 그 git 으로
##############################################################################
set +H
mkdir -p ~/work && cd ~/work && git clone --filter=blob:none --no-checkout -b claude/evac-2026-12-02 https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT.git && cd Yonghoon-DEM-DFT && ( git sparse-checkout set --no-cone '/*' '!/litdb/figures/**/*.png' 2>/dev/null || { git sparse-checkout init && git sparse-checkout set '/*' '!/litdb/figures/**/*.png'; } ) && git checkout claude/evac-2026-12-02 && git log --oneline -1


##############################################################################
# PHASE 2 — 옮기기 — 12-02 실측으로 ibb ↔ gabia · kgy 직접 길은 둘 다 막힘 (키 없음 · banner 시간초과) → 2c (lab 경유) 가 기본 · 2b · 2b' 는 기록으로 남긴다
#   ⚠ 기록상 11-09 에는 kgy → ibb ssh 가 banner 교환에서 시간초과였다 (kgy_disk_reclaim_2026_11_09.json) — 방향이 반대 (ibb → kgy · gabia) 라
#     먼저 BatchMode 로 셋 다 묻고 (비밀번호 안 물음 · 10 초), 하나라도 안 되면 아무것도 안 옮기고 멈춘다 → 그때만 맨 아래 lab 우회.
##############################################################################
# 2a — kgy 에서 (읽기만): uma · dft env 의 pip 목록 (pip freeze 말고 list — conda 로 깐 것도 '이름==판' 으로 나온다)
set +H
for e in uma dft; do /home/kgy/apps/miniforge3/envs/$e/bin/python -m pip list --format=freeze > ~/env_${e}_kgy_$(date +%Y%m%d).txt; done; /home/kgy/apps/miniforge3/envs/uma/bin/python -c "import sys,torch,ase,fairchem.core as f;print('python',sys.version.split()[0],'torch',torch.__version__,'fairchem',getattr(f,'__version__','?'),'ase',ase.__version__)"; wc -l ~/env_*_kgy_*.txt

# 2b — ibb 로그인 노드에서: 연결 확인 → 크기 미리보기 (-n · 안 씀) → 당기기
#   pseudo = gabia /data/work/pseudo (원본 · kgy 것은 사본) · UMA 캐시 = kgy ~/.cache/fairchem (env 를 kgy 판으로 맞추니 같은 쪽 · 통째로 · -L 금지)
#   NVHPC 24.11 = gabia /data/apps/nvhpc/Linux_x86_64 (≈ 11 GB · kgy 도 이렇게 들였다 — esp Phase 5.1a · 옮긴 뒤 makelocalrc 는 Phase 4 잡이 한다)
set +H
G=root@121.78.116.27; K=kgy@59.12.161.91; ok=1; for h in $G $K; do ssh -o BatchMode=yes -o ConnectTimeout=10 $h 'echo "OK $(whoami)@$(hostname)"' || { echo "⛔ ibb → $h 비밀번호 없는 ssh 안 됨"; ok=0; }; done; [ $ok = 1 ] && for src in "$G:/data/work/pseudo/" "$K:.cache/fairchem/" "$G:/data/apps/nvhpc/Linux_x86_64/"; do echo "== $src"; rsync -an --stats "$src" /tmp/rsync_probe_$$/ 2>&1 | grep -E "Number of files:|Total file size" ; done; rm -rf /tmp/rsync_probe_$$
set +H
G=root@121.78.116.27; K=kgy@59.12.161.91; mkdir -p ~/work/pseudo ~/.cache/fairchem ~/apps/env_specs ~/apps/nvhpc/Linux_x86_64 && rsync -a --partial $G:/data/work/pseudo/ ~/work/pseudo/ && rsync -a --partial $K:.cache/fairchem/ ~/.cache/fairchem/ && rsync -a "$K:env_*_kgy_*.txt" ~/apps/env_specs/ && rsync -a --partial $G:/data/apps/nvhpc/Linux_x86_64/ ~/apps/nvhpc/Linux_x86_64/ && du -sh ~/work/pseudo ~/.cache/fairchem ~/apps/nvhpc && ls ~/apps/env_specs ~/apps/nvhpc/Linux_x86_64 && echo PULL_OK

# ⏩ 12-02 실측 (2b 첫 줄): ibb → gabia 'Permission denied (publickey)' · ibb → kgy 'Permission denied (publickey,password)' —
#   망은 닿는다 (호스트 키 받음) · ibb 의 공개키가 두 서버에 없다. ⇒ 2b' (반대 방향 확인) 먼저 · 안 되면 2c (lab 우회) ·
#   ibb 키를 gabia root 에 넣는 길은 권하지 않는다 (공용 클러스터 계정이 gabia root 를 얻는다 — 넣을지는 사용자 결정).
# 2b' — gabia 에서 한 번 · kgy 에서 한 번 (읽기만): 그 기계의 ~/.ssh/config 에 ibb 이름이 있으면 그 이름으로 (주소 · 포트는 여기 안 쓴다)
set +H
: "${IBB:?먼저 export IBB=<이 기계 ~/.ssh/config 의 ibb 이름>}" && ssh -o BatchMode=yes -o ConnectTimeout=10 "$IBB" 'echo "OK $(whoami)@$(hostname)"' || echo "⛔ $(hostname) → ibb 비밀번호 없는 ssh 안 됨"
#   둘 다 OK 면 밀어 넣기 (gabia: rsync -a --partial /data/work/pseudo/ $IBB:work/pseudo/ && rsync -a --partial /data/apps/nvhpc/Linux_x86_64/ $IBB:apps/nvhpc/Linux_x86_64/ ·
#   kgy: rsync -a --partial ~/.cache/fairchem/ $IBB:.cache/fairchem/ && rsync -a ~/env_*_kgy_*.txt $IBB:apps/env_specs/) — 받는 쪽 폴더는 ibb 에서 먼저 mkdir -p

# ⏩ 12-02 실측 (2b'): gabia → ibb · kgy → ibb 둘 다 'Connection timed out during banner exchange' (11-09 kgy 와 같은 증상 — 학교 쪽이 바깥에서
#   들어오는 ssh 를 안 받는다) ⇒ **2c (lab 경유) 가 기본 길** · NVHPC 는 Phase 4 잡이 NVIDIA 에서 직접 받는다 (옮기지 않는다) · 서버 접근 설정은 안 바꾼다.
# 2c-1 — kgy 에서 (읽기만): 2a 블록 그대로 (pip 목록 둘)
# 2c-2 — lab (yonghoon71@DESKTOP-IK8J81H · WSL) 에서: lab 의 ~/.ssh/config 에 'Host ibb' 별칭 (주소 · 포트 · 계정은 그 파일에만 · 이 저장소엔 안 쓴다)
#   gabia pseudo · kgy UMA 캐시 · kgy pip 목록 → lab → ibb · 인증을 묻는 줄들이라 한 줄로 잇는다
set +H
R=~/relay_ibb && mkdir -p $R && rsync -a --partial root@121.78.116.27:/data/work/pseudo/ $R/pseudo/ && rsync -a --partial kgy@59.12.161.91:.cache/fairchem/ $R/fairchem/ && rsync -a 'kgy@59.12.161.91:env_*_kgy_*.txt' $R/ && du -sh $R/* && ssh ibb 'mkdir -p ~/work/pseudo ~/.cache/fairchem ~/apps/env_specs' && rsync -a --partial $R/pseudo/ ibb:work/pseudo/ && rsync -a --partial $R/fairchem/ ibb:.cache/fairchem/ && rsync -a $R/env_*_kgy_*.txt ibb:apps/env_specs/ && ssh ibb 'du -sh ~/work/pseudo ~/.cache/fairchem; ls ~/apps/env_specs' && echo RELAY_OK


##############################################################################
# PHASE 3 — conda (ibb 로그인 노드 · 패키지 설치만 · 계산 아님): miniforge3 → env uma · dft = kgy 목록 그대로
#   ⚠ 12-02 Phase 0: ibb 에는 7 월 conda (anaconda3 · ~/.conda/envs/myenv) 가 이미 PATH 앞에 있다 — 새 것은 conda.sh 를 켜지 않고
#     ~/apps/miniforge3/bin/conda 를 경로 그대로 · env 는 -p (경로) 로 만든다 (이름으로 찾으면 ~/.conda/envs 와 섞인다) · myenv 는 안 건드린다
#   torch +cu128 는 PyTorch 색인에서 · 드라이버 570 (CUDA 12.8) 이라 cu128 가 돈다
##############################################################################
set +H
mkdir -p ~/apps && cd ~/apps && { [ -x ~/apps/miniforge3/bin/conda ] || { curl -fL -o Miniforge3.sh https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh && bash Miniforge3.sh -b -p ~/apps/miniforge3; }; } && for e in uma dft; do L=$(ls ~/apps/env_specs/env_${e}_kgy_*.txt | tail -1); [ -s "$L" ] || { echo "목록 없음: $e (Phase 2)"; continue; }; [ -x ~/apps/miniforge3/envs/$e/bin/python ] || ~/apps/miniforge3/bin/conda create -y -q --override-channels -c conda-forge -p ~/apps/miniforge3/envs/$e python=3.11; grep -vE '^(pip|setuptools|wheel)==' "$L" > /tmp/req_$e.txt; ~/apps/miniforge3/envs/$e/bin/python -m pip install -q --extra-index-url https://download.pytorch.org/whl/cu128 -r /tmp/req_$e.txt || echo "⚠ $e: 일부 실패 — 위 줄을 Claude 에게"; done; for e in uma dft; do ~/apps/miniforge3/envs/$e/bin/python -m pip list --format=freeze > ~/apps/env_specs/env_${e}_ibb.txt; echo "== $e kgy 와 다른 줄"; diff <(sort ~/apps/env_specs/env_${e}_kgy_*.txt) <(sort ~/apps/env_specs/env_${e}_ibb.txt) | grep '^[<>]' | head -20; done; ~/apps/miniforge3/envs/uma/bin/python -c "import sys,torch,ase,fairchem.core as f;print('python',sys.version.split()[0],'torch',torch.__version__,'fairchem',getattr(f,'__version__','?'),'ase',ase.__version__)"


##############################################################################
# ⚠ 12-02 실측: '--gres=gpu:1' (종류 없음) 은 qos 한도 (gres/gpu:rtx3090=3 · gres/gpu:a100=0) 에 걸려 QOSMaxGRES… 로 대기 → GPU 요청은 늘 'gpu:rtx3090:N'
# PHASE 4 — 빌드 잡 (GPU 1 장 · 3 시간 상한): NVHPC 24.11 (gabia 에서 옮겨 왔으면 이 노드 gcc 로 makelocalrc · 없으면 NVIDIA 에서 받고 md5 대조) → QE 7.4.1 GPU pw + neb
#   빌드는 tools/vgcf_hbn/build_qe_neb_gpu_kgy.sh 그대로 (kgy · V100 와 같은 configure) · cuda-cc 는 그 노드의 3090 에서 읽는다
##############################################################################
set +H
mkdir -p ~/work/ibb_jobs && cd ~/work/ibb_jobs && cat > build_qe741_gpu.sbatch <<'EOF'
#!/bin/bash
#SBATCH -J qe741_build
#SBATCH -p rtx3090
#SBATCH --qos=rtx3090-5
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 16
#SBATCH --gres=gpu:rtx3090:1
#SBATCH -t 03:00:00
#SBATCH -o build_%j.log
set -o pipefail
echo "[$(date '+%F %T')] $(hostname) · $(nvidia-smi --query-gpu=name,driver_version,compute_cap --format=csv,noheader)"
# ⚠ ibb 는 7 월 conda env (myenv) 의 gcc · make 가 PATH 앞에 있다 — NVHPC 설치 · makelocalrc 가 그 gcc 를 박지 않게 conda 경로를 뺀다 (빌드 스크립트와 같은 거름)
CURL=$(command -v curl) || { echo "STOP: curl 없음"; exit 1; }   # ibb 의 curl · wget 은 anaconda3 경로 — 경로를 빼기 전에 잡아 둔다
# ⚠ 12-02 실측 (잡 381097): QE 7.4 configure 가 git 을 요구한다 (GPU 빌드 외부 코드를 git 으로 받음 · "configure: error: git needed") —
#   ibb 의 git 은 myenv (conda) 안이라 아래 거름에서 빠진다 → git 하나만 담은 폴더 (~/apps/bin_extra · 이름에 conda 없음) 를 PATH 에 남긴다
GIT=$(command -v git) || { echo "STOP: git 없음"; exit 1; }; mkdir -p "$HOME/apps/bin_extra" && ln -sf "$GIT" "$HOME/apps/bin_extra/git"
PATH="$(printf '%s' "$PATH" | tr ':' '\n' | grep -viE 'conda|miniforge|mamba|/envs/' | paste -sd: -)"; export PATH
export PATH="$HOME/apps/bin_extra:$PATH"; git --version || { echo "STOP: git 링크가 안 돈다"; exit 1; }
unset CFLAGS CPPFLAGS CXXFLAGS FFLAGS FCFLAGS LDFLAGS
# ⚠ 12-02 실측 (잡 381096): GPU 노드에 /usr/bin/g++ 가 없다 (gcc 8.5 · gfortran · make 만) → OpenHPC 모듈 gnu12 (12.2 · gcc · g++ · gfortran)
#   NVHPC 설치가 이 gcc 를 localrc 에 박는다 — 실행 잡 (bench.sbatch) 과 qegpu() 도 같은 모듈을 부른다 (libstdc++ 판)
type module >/dev/null 2>&1 || source /etc/profile.d/lmod.sh 2>/dev/null || source /opt/ohpc/admin/lmod/lmod/init/bash 2>/dev/null
module load gnu12/12.2.0 || { echo "STOP: module load gnu12 실패"; exit 1; }
for c in gcc g++ gfortran make; do printf '%-9s %s\n' $c "$(command -v $c || echo 없음)"; done; gcc --version | head -1
command -v gcc >/dev/null && command -v g++ >/dev/null && command -v make >/dev/null || { echo "STOP: gnu12 를 불렀는데도 gcc · g++ · make 중 없는 것이 있다"; exit 1; }
NVROOT=$HOME/apps/nvhpc; NV=$NVROOT/Linux_x86_64/24.11; F=nvhpc_2024_2411_Linux_x86_64_cuda_12.6.tar.gz
if [ -x "$NV/compilers/bin/nvfortran" ] && [ ! -f "$NV/compilers/bin/.ibb_localrc_done" ]; then   # gabia 에서 옮겨 온 트리 — 이 노드의 gcc 로 localrc 를 다시 만든다 (esp 5.3 · 안 하면 gabia 의 gcc-13 경로를 잡는다)
  GF=$(command -v gfortran || true)
  "$NV/compilers/bin/makelocalrc" "$NV/compilers/bin" -x -gcc "$(command -v gcc)" -gpp "$(command -v g++)" ${GF:+-g77 "$GF"} && touch "$NV/compilers/bin/.ibb_localrc_done" || { echo "STOP: makelocalrc 실패"; exit 1; }
fi
if [ ! -x "$NV/compilers/bin/nvfortran" ]; then                                 # 옮겨 온 트리가 없을 때만 NVIDIA 에서 받는다 (md5 대조)
  mkdir -p ~/work/src && cd ~/work/src || exit 1
  [ -s "$F" ] || "$CURL" -fL --retry 3 -o "$F" "https://developer.download.nvidia.com/hpc-sdk/24.11/$F" || { echo "STOP: NVHPC 받기 실패 (CDN 403 이면 gabia /data/apps/nvhpc 를 lab 거쳐 옮기고 makelocalrc — esp Phase 5.1a · 5.3)"; exit 1; }
  "$CURL" -fsSL https://developer.download.nvidia.com/hpc-sdk/24.11/md5sum.txt | grep " $F\$" | md5sum -c - || { echo "STOP: md5 불일치"; exit 1; }
  tar xpzf "$F" && NVHPC_SILENT=true NVHPC_INSTALL_DIR="$NVROOT" NVHPC_INSTALL_TYPE=single "./${F%.tar.gz}/install" || exit 1
fi
# QE 7.4.1 소스는 여기서 받아 둔다 — 빌드 스크립트는 없을 때만 wget 으로 받는데 ibb 의 wget 은 conda 경로라 위에서 빠졌다
[ -f ~/apps/qe-7.4.1-src/configure ] || { cd ~/apps && "$CURL" -fL --retry 3 -o qe741.tar.gz https://gitlab.com/QEF/q-e/-/archive/qe-7.4.1/q-e-qe-7.4.1.tar.gz && tar xzf qe741.tar.gz && rm -rf qe-7.4.1-src && mv q-e-qe-7.4.1 qe-7.4.1-src; } || { echo "STOP: QE 소스 받기 실패"; exit 1; }
cd ~/work/Yonghoon-DEM-DFT || exit 1
JOBS=${SLURM_CPUS_PER_TASK:-16} bash tools/vgcf_hbn/build_qe_neb_gpu_kgy.sh configure || exit 1
grep -q -- "-D__CUDA" ~/apps/qe-7.4.1-src/make.inc || { echo "STOP: make.inc 에 -D__CUDA 없음"; exit 1; }
JOBS=${SLURM_CPUS_PER_TASK:-16} bash tools/vgcf_hbn/build_qe_neb_gpu_kgy.sh build || exit 1
ls -l ~/apps/qe-7.4.1-gpu/bin/pw.x ~/apps/qe-7.4.1-gpu/bin/neb.x
ldd ~/apps/qe-7.4.1-gpu/bin/pw.x | grep -E "libmpi|libnvomp|libgomp|not found"
echo "[$(date '+%F %T')] BUILD_OK"
EOF
sbatch --parsable ${ACCT:+-A $ACCT} build_qe741_gpu.sbatch


##############################################################################
# PHASE 5 — ~/.bashrc 블록 (한 번만 · kgy Phase 8 과 같은 이름 · qegpu 는 ldd 로 묻는 도구를 부른다)
##############################################################################
set +H
grep -q "ibb DFT/ML environment" ~/.bashrc || cat >> ~/.bashrc <<'EOF'
# ===== ibb DFT/ML environment (setup/new_server_ibb_setup.sh) =====
# conda 는 켜지 않는다 — 7 월 anaconda3 · myenv 가 그대로 쓰인다 · 우리 env 는 절대경로 ($HOME/apps/miniforge3/envs/uma/bin/python)
export PSEUDO_DIR="$HOME/work/pseudo" ESPRESSO_PSEUDO="$HOME/work/pseudo"
export HF_HUB_OFFLINE=1
export NVVER="24.11" NV="$HOME/apps/nvhpc/Linux_x86_64/24.11"
export QEGPU="$HOME/apps/qe-7.4.1-gpu/bin"
# qegpu: 이 셸만 GPU-QE 런타임으로 — MPI · 라이브러리는 ldd 로 pw.x 에게 묻는다 (tools/lib/qe_gpu_runtime.sh · 못 읽으면 멈춘다)
qegpu() { conda deactivate 2>/dev/null; module load gnu12/12.2.0 2>/dev/null; . "$HOME/work/Yonghoon-DEM-DFT/tools/lib/qe_gpu_runtime.sh" && qe_gpu_require "$QEGPU/pw.x" && export OMP_NUM_THREADS=1 && echo "GPU-QE: mpirun=$QE_GPU_MPIRUN"; }
# ===== end ibb DFT/ML environment =====
EOF
tail -3 ~/.bashrc


##############################################################################
# PHASE 6 — 검증 + 보정 잡 (GPU 1 장 · 빌드 뒤): V0 GPU · torch · V1 UMA 한 점 · V2 D3 · V3 환경 기록 ·
#   V4 같은 입력 (유리 검사 A_s3 · 120 원자 · Γ · 52/520) — 그 입력 그대로 kgy 9m45s · gabia 2m42s (db/raw/lpscl_glass_model_check_2026_10_19)
##############################################################################
set +H
B=~/work/ibb_bench_2026_12; mkdir -p $B/A_G1 $B/A_G3p $B/K_G3p $B/K_G3k && cd ~/work/Yonghoon-DEM-DFT && S=db/raw/lpscl_glass_model_check_2026_10_19/qe_sp && for d in A_G1 A_G3p; do sed -e "s#pseudo_dir *= *'[^']*'#pseudo_dir  = '$HOME/work/pseudo'#" -e "s#outdir *= *'[^']*'#outdir      = './tmp'#" $S/sp/A_s3/scf.in > $B/$d/scf.in; done && for d in K_G3p K_G3k; do sed -e "s#pseudo_dir *= *'[^']*'#pseudo_dir  = '$HOME/work/pseudo'#" -e "s#outdir *= *'[^']*'#outdir      = './tmp'#" $S/kpt/k222_A_s3/scf.in > $B/$d/scf.in; done && grep -h "pseudo_dir\|outdir" $B/A_G1/scf.in && ls $HOME/work/pseudo/{cl_pbe_v1.4.uspp.F.UPF,li_pbe_v1.4.uspp.F.UPF,P.pbe-n-rrkjus_psl.1.0.0.UPF,s_pbe_v1.4.uspp.F.UPF}
cd ~/work/ibb_jobs && cat > bench.sbatch <<'EOF'
#!/bin/bash
#SBATCH -p rtx3090
#SBATCH --qos=rtx3090-5
#SBATCH -N 1
#SBATCH -o %x_%j.log
# 한 갈래 = 폴더 하나 (-J 이름) · 랭크 하나에 GPU 한 장 · NK = 풀 수 · VERIFY=1 이면 앞에 UMA · D3 · 환경 기록
B=$HOME/work/ibb_bench_2026_12; REPO=$HOME/work/Yonghoon-DEM-DFT; PW=$HOME/apps/qe-7.4.1-gpu/bin/pw.x
cd "$B/$SLURM_JOB_NAME" || exit 2
{ hostname; nvidia-smi --query-gpu=index,name,driver_version,memory.total --format=csv,noheader; nvidia-smi topo -m; nvidia-smi topo -p2p r 2>&1 || true
  ls /sys/class/infiniband 2>/dev/null; for n in /sys/class/net/*; do echo "$n $(cat $n/speed 2>/dev/null)"; done; } > node.txt
if [ "${VERIFY:-0}" = 1 ]; then
  U=$HOME/apps/miniforge3/envs/uma/bin/python
  (cd "$REPO" && HF_HUB_OFFLINE=1 $U tools/modelc_v3/uma_smoke.py db/structures/b2o3_relaxV0.xyz cuda) > uma_smoke.txt 2>&1
  $U -c "import dftd3; print('D3 import OK')" >> uma_smoke.txt 2>&1
  $U - <<'PY' > env_record.json
import json, hashlib, subprocess, sys, os, importlib.metadata as md
H = os.path.expanduser
def sha(p):
    try: return hashlib.sha256(open(H(p), 'rb').read()).hexdigest()
    except OSError: return None
lst = subprocess.run([sys.executable, '-m', 'pip', 'list', '--format=freeze'], capture_output=True, text=True).stdout
smi = subprocess.run(['nvidia-smi', '--query-gpu=name,driver_version', '--format=csv,noheader'], capture_output=True, text=True).stdout.strip()
v = {d: (md.version(d) if d in {x.metadata['Name'].lower() for x in md.distributions()} else None) for d in ('torch', 'fairchem-core', 'ase', 'numpy')}
print(json.dumps({"machine": "ibb", "gpu_driver": smi, "pw_x_sha256": sha('~/apps/qe-7.4.1-gpu/bin/pw.x'), "neb_x_sha256": sha('~/apps/qe-7.4.1-gpu/bin/neb.x'),
                  "uma_pip_list_sha256": hashlib.sha256(lst.encode()).hexdigest(), "versions": v, "python": sys.version.split()[0]}, ensure_ascii=False))
PY
fi
type module >/dev/null 2>&1 || source /etc/profile.d/lmod.sh 2>/dev/null || source /opt/ohpc/admin/lmod/lmod/init/bash 2>/dev/null
module load gnu12/12.2.0 2>/dev/null   # 빌드와 같은 C++ 런타임 (libstdc++)
source "$REPO/tools/lib/qe_gpu_runtime.sh" && qe_gpu_require "$PW" || exit 2
export OMP_NUM_THREADS=1
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits -l 5 > gpumem.csv 2>/dev/null & SMI=$!
T0=$(date +%s)
"$QE_GPU_MPIRUN" --oversubscribe --bind-to none -np "$SLURM_NTASKS" "$PW" -nk "${NK:-1}" -in scf.in > scf.out 2> scf.err; RC=$?
echo "RC=$RC WALL_S=$(( $(date +%s) - T0 ))" > done.txt
kill $SMI 2>/dev/null; wait $SMI 2>/dev/null; rm -rf tmp
EOF
J1=$(sbatch --parsable ${ACCT:+-A $ACCT} -J A_G1 -n 1 -c 20 --gres=gpu:rtx3090:1 -t 01:00:00 --export=ALL,NK=1,VERIFY=1 bench.sbatch) && echo "A_G1 $J1"


##############################################################################
# PHASE 7 — 3 장 · CPU 60 시험 (A_G1 이 끝나고 PWSCF v.7.4.1 · JOB DONE 이 보이면) · 관리자 답 12-02 조건 · 잡마다 --time 1 h 30 m (한도 7 일)
#   ⏩ 12-03 부터 qos rtx3090-5 (GPU 5 · CPU 100 · qos 시간 한도 없음 · 파티션 최대 14 일 · rtx3090-3 은 계정에서 빠짐 — 옛 qos 로 내면 거부) · 아래 줄은 12-02 시험 때 기록 ·
#   ⚠ DEM 과 나눠 쓴다 (DEM 쪽 답 12-02): 평소 DFT 2 장 + DEM 1 장 (같은 계정 qos rtx3090-3 = GPU 3 · CPU 60) ·
#     이 Phase 는 GPU 3 장 또는 GPU 노드 CPU 60 을 혼자 쓴다 → **시작 전 DEM 에 알리고 DEM 0 장을 확인한 뒤 제출** · 창 = 아래 여섯 잡 차례 (어림 3–5 h · 최대 9 h)
#   한 노드 3 장:  A_G3p = A_s3 (Γ) 평면파 나눔 (-nk 1) · K_G3p = k222 (k 8 · 한 장 추정 29.4 GB → 24 GB 에 안 듦) 평면파 나눔 ·
#                  K_G3k = 같은 것을 k 풀 3 (-nk 3 · 장마다 메모리가 넘칠 수 있다 — 넘치면 그것이 답) · gabia 같은 입력 55m02s
#   두 노드 3 장:  K_X3p · K_X3k = 위 둘을 노드 둘에 2 + 1 장으로 (--gpus-per-task=rtx3090:1 · 고속망 · node.txt 에 망 종류 · 속도)
#                  이 꼴을 Slurm 이 거부하면 (gpus-per-task 미지원) 노드마다 1 장 (-N 2 --ntasks-per-node=1 --gres=gpu:rtx3090:1) 로 바꿔 2 장 시험
#   CPU 60 (검사용 · 속도 비교 · run 아님 · 1 시간 30 분 뒤 자동 종료) — 7 월 CPU 빌드 ~/qe-7.4.1 · 랭크 30 × 2 스레드 몫:
#                  A_C60g = GPU 노드 CPU 만 (GPU 0 장) — 같은 qos 의 CPU 60 을 다 쓰니 3 장 잡들과 같은 사슬 맨 끝에
#                  A_C60c = cpu-60 노드 — DEM CPU 잡이 cpu-60 을 상시 쓰므로 기본은 안 낸다 (cpu-60 이 비면 맨 아래 주석 줄)
#   차례: A_G3p → K_G3p → K_G3k → K_X3p → K_X3k → A_C60g (afterany 사슬 · 하나가 실패해도 다음은 돈다)
##############################################################################
set +H
B=~/work/ibb_bench_2026_12; mkdir -p $B/K_X3p $B/K_X3k $B/A_C60g $B/A_C60c && cp $B/K_G3p/scf.in $B/K_X3p/ && cp $B/K_G3p/scf.in $B/K_X3k/ && cp $B/A_G1/scf.in $B/A_C60g/ && cp $B/A_G1/scf.in $B/A_C60c/ && cd ~/work/ibb_jobs && cat > cpu60.sbatch <<'EOF'
#!/bin/bash
#SBATCH -N 1
#SBATCH --ntasks=30
#SBATCH --cpus-per-task=2
#SBATCH -t 01:30:00
#SBATCH -o %x_%j.log
# 검사용 속도 비교 (run 아님 · SCF 한 번 · 1 시간 30 분 뒤 자동 종료) — 7 월 CPU 빌드 · 랭크 30 (물리 코어) · OMP 1
source /opt/ohpc/pub/apps/anaconda3/etc/profile.d/conda.sh 2>/dev/null; conda activate myenv 2>/dev/null
export OMP_NUM_THREADS=1
cd "$HOME/work/ibb_bench_2026_12/$SLURM_JOB_NAME" || exit 2
{ hostname; lscpu | grep -E "Model name|^CPU\(s\)|Thread|Socket"; } > node.txt
T0=$(date +%s); mpirun -np "$SLURM_NTASKS" "$HOME/qe-7.4.1/bin/pw.x" -nk 1 -in scf.in > scf.out 2> scf.err; RC=$?
echo "RC=$RC WALL_S=$(( $(date +%s) - T0 ))" > done.txt; rm -rf tmp
EOF
A=${ACCT:+-A $ACCT}; J2=$(sbatch --parsable $A -J A_G3p -n 3 -c 20 --gres=gpu:rtx3090:3 -t 01:30:00 --export=ALL,NK=1 bench.sbatch) && J3=$(sbatch --parsable $A -J K_G3p -n 3 -c 20 --gres=gpu:rtx3090:3 -t 01:30:00 --export=ALL,NK=1 --dependency=afterany:$J2 bench.sbatch) && J4=$(sbatch --parsable $A -J K_G3k -n 3 -c 20 --gres=gpu:rtx3090:3 -t 01:30:00 --export=ALL,NK=3 --dependency=afterany:$J3 bench.sbatch) && J5=$(sbatch --parsable $A -J K_X3p -N 2 -n 3 --gpus-per-task=rtx3090:1 -c 20 -t 01:30:00 --export=ALL,NK=1 --dependency=afterany:$J4 bench.sbatch) && J6=$(sbatch --parsable $A -J K_X3k -N 2 -n 3 --gpus-per-task=rtx3090:1 -c 20 -t 01:30:00 --export=ALL,NK=3 --dependency=afterany:$J5 bench.sbatch) && J7=$( [ -x ~/qe-7.4.1/bin/pw.x ] && sbatch --parsable $A -J A_C60g -p rtx3090 --qos=rtx3090-5 --dependency=afterany:$J6 cpu60.sbatch || echo "없음 (7 월 CPU 빌드 없음)") && echo "창 사슬: A_G3p $J2 → K_G3p $J3 → K_G3k $J4 → K_X3p $J5 → K_X3k $J6 → A_C60g $J7 (검사용 · run 아님)"; squeue -u $USER -o '%.10i %.8j %.9T %.10M %.4D %.12b %R'
# (cpu-60 이 비었을 때만) sbatch ${ACCT:+-A $ACCT} -J A_C60c -p cpu --qos=cpu-60 cpu60.sbatch   # 검사용 · run 아님 · 1 시간 30 분 뒤 자동 종료


##############################################################################
# PHASE 8 — 요약 (잡이 다 끝난 뒤 · 읽기만) — 갈래마다 판 · 병렬 꼴 · 메모리 · 벽시계 · 에너지 · GPU 메모리 최대
#   에너지는 같은 입력의 gabia · kgy 값과 같아야 한다 (병렬 꼴만 다르다) — 다르면 속도보다 그게 먼저다
##############################################################################
set +H
cd ~/work/ibb_bench_2026_12 && for d in A_G1 A_G3p K_G3p K_G3k K_X3p K_X3k A_C60g A_C60c; do [ -f $d/scf.out ] || { echo "== $d (출력 없음)"; continue; }; echo "== $d  $(cat $d/done.txt 2>/dev/null)"; grep -a -m1 "Program PWSCF" $d/scf.out; grep -a -m4 -E "Number of MPI processes|K-points division|R & G space division|GPU acceleration is ACTIVE" $d/scf.out; grep -a -m1 "Estimated max dynamical RAM" $d/scf.out; grep -a -E "^!|convergence has been achieved|PWSCF.*WALL|JOB DONE" $d/scf.out | tail -4; grep -a -iE "out of memory|cudaErrorMemory|error" $d/scf.err $d/scf.out 2>/dev/null | head -3; [ -s $d/gpumem.csv ] && awk -F', *' '$2+0>m[$1]{m[$1]=$2+0} END{for(i in m) printf "  GPU%s 최대 %d MiB\n",i,m[i]}' $d/gpumem.csv; done; echo "== 검증"; cat A_G1/uma_smoke.txt A_G1/env_record.json 2>/dev/null; echo "== 노드 · 연결 (한 노드 · 두 노드)"; sed -n 1,16p A_G3p/node.txt 2>/dev/null; head -20 K_X3p/node.txt 2>/dev/null; echo "== 참고 (저장소 · 같은 입력)"; grep -a -h "^!" ~/work/Yonghoon-DEM-DFT/db/raw/lpscl_glass_model_check_2026_10_19/qe_sp_gabia_k222_2026_10_23/sp/A_s3/scf.out ~/work/Yonghoon-DEM-DFT/db/raw/lpscl_glass_model_check_2026_10_19/qe_sp_gabia_k222_2026_10_23/kpt/k222_A_s3/scf.out 2>/dev/null
