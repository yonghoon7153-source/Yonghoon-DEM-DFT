#!/usr/bin/env bash
# =============================================================================
# test_stage2_fetch_block_v2.sh — DEM 03 2 단계 회수 블록 v2 (현행 실행기 잡 · 가린 회수 증명) 가짜 HOME 시험 (2026-12-15)
#
#   bash tools/wad/test_stage2_fetch_block_v2.sh           # 구조 · 양성 · 서식 목록 · 음성 칸 (수는 끝 줄 · 문서 '시험' 절)
#   bash tools/wad/test_stage2_fetch_block_v2.sh --mutate  # 블록 검사를 한 줄씩 끄고 빨개지는지 → '변이 k/K 빨강' (회수 블록 mut · push 블록 pmut)
#   KEEP=1 · ONLY="c01 n17" · VERBOSE=1 · S2_FETCH_DOC=<옛 판 문서> (새 칸이 옛 판에서 빨간지)
#
# 블록 원문 = kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md 의 첫 ```bash 울타리 = 회수 블록 (셋째 줄 'N=… ; J=…' 만 칸마다 바꿔 끼운다) ·
#   둘째 ```bash 울타리 = push 블록 (셋째 줄 'N=… ; J=… ; D=…' — D 는 회수 블록 ⑦ 이 찍은 내용 지문).
# 12-21 GT (사용자 '셋 다 권고대로' · 처분표 claude_GT_reconcile_…) — 회수 블록은 push 하지 않는다 (가림 · 검사 · 로컬 커밋 → 로컬 ref refs/gbrlx/collect/<이름>_<번호> ·
#   서식 목록 · 내용 지문) · push 는 따로 push 블록이 (로컬 커밋 다시 대조 · origin 이 움직였으면 새 끝 위에 같은 회수 폴더로 다시 · 그 SHA 만).
#   양성 칸 = 회수 블록 (push 시도 0 — 가짜 git 이 push 를 적고 origin 의 pre-receive 훅이 받은 것을 적는다) → push 블록 (push 한 번 · 원격 대조) ·
#   가드 · 못 읽은 서식 · 검사본 상한은 이제 정보 ('⚠' 줄 + 서식 목록) — 멈추는 것은 주소 · 계정 · 호스트 · 홈 경로 (글자 그대로 · 서식 벗긴 검사본) · 이름 꼴 ·
#   GU-A 칸: U1 일대일 (u01–u07) · V1 안 바뀐 출력 (v01 · v02) · V4 부른 셸 옵션 (c37–c39 · n99m · n99n) · V8 이름 (n99l · v8a–v8c) · push 블록 (p00 · pp01 · pp03 · pn01–pn14) ·
#   로컬 ref (n100 · n101) · 서식 목록 (f01 양성 · f02 반례 꼴 다 (멈춤 또는 목록) · f03–f08 · funit) · 가드 오탐 막기 칸은 '가드 0' 으로 (c26 · c35 — 가드가 정보라).
# 잡 폴더 = 실제 현행 실행기 tools/wad/run_gb_relax_ibb.sbatch 를 가짜 홈에서 돌려 만든다 (영수증 · 사후 검사 · pseudo_local 은 실행기가 쓴다 ·
#   가짜 pw.x 는 진짜 QE 처럼 PP 줄에 $ESPRESSO_PSEUDO (= <잡 폴더 실제 경로>/pseudo_local) 를 찍는다):
#   gbrlx111_510111 = 111_0.45 네 단계 다 수렴 (영수증 4) · gbrlx110_510110 = 110_0.47 04 실패 (영수증 3 + 사후 검사 1 · STOPPED) ·
#   gbrlx111_510112 = HOME 이 심볼릭 링크인 집에서 111 (PP 줄에 실제 경로) · gbrlx110_510114 = 같은 집에서 110 (04 실패 · 사후 검사) +
#   EXIT 도우미 꼴 exit_stop.log (논리 경로 $HOME 줄) — 한 잡 폴더에 두 꼴이 다 있다. 실제 경로 = $T/data$T/symhome 라 논리 경로 글자를
#   품는다 (ibb 처럼 /home/<계정> → /<다른 뿌리>/home/<계정> 꼴 · 12-15 ibb 실측: HOME 이 링크) → 논리 경로를 먼저 가리면 실제 경로가 '$T/data~' 로
#   새고 시험이 잡는다 (변이 '긴 것부터' 끄기).
#   가짜 UPF 라 실행기는 가짜 PP 목록으로 돈다 → 돈 뒤 PSEUDO_SHA256 · 영수증 PP_SHA256 을 정본 목록으로 바꿔 끼운다 (ibb 에서는 처음부터 정본).
#   칸마다 같은 집 경로 ($T/home · $T/symhome → $PHY) 를 새로 만들고 잡 폴더를 그대로 되돌린다 (출력 안 절대 경로가 영수증과 맞게).
#   12-16 리뷰 GL 칸 — 집 꼴 다섯 (보통 잡 폴더 글을 그 자리 실제 경로로 옮기고 영수증을 맞춘다): '#' 든 집 · ~/work 가 <계정>_work 링크 ·
#   링크 세 단 (논리 → 중간 → 실제 · 중간 경로가 exit_stop.log 에) · 링크 대상에 '..' (realpath 만 맞힌다) · 잡 폴더가 집 아래 다른 곳 (RUN_DIR 꼴) ·
#   회수 도중 바꿔치기 (가짜 git 이 fetch 때 · 가짜 python3 가 가림 직후 잡 폴더를 바꾸고 가짜 sacct 가 되돌린다) · 상속된 GIT_AUTHOR_* · git 설정 author.* ·
#   누출 (홈 경로로 시작하는 다른 경로 · <계정>_… · 파일 이름의 계정 · 호스트 이름 · 짧은 호스트 이름) · 누출 검사 깨짐 · 호스트 이름 없음 ·
#   홈 별칭이 두 자리로 풀림 (passwd 홈 = ~/work 링크 대상) · 남은 wt_fetch worktree · 다른 잡의 pseudo_local.
#   12-17 리뷰 GM 칸 (Codex 반례 입력을 이 시험 잡 폴더로 옮긴 것): 주소 꼴 (IPv6 축약 · 대괄호 · 확장 대문자 · 홑 콜론 앞뒤 · 'addr:' · 문장 끝 점 IPv4 · 파일 이름) ·
#   대소문자 호스트 · 계정 · 버전 칸 (QE 머리 줄만) · 오탐 막기 · 가리기 전 PP 신원 (집 꼴 fakealias = base/b/c/../home · c → base/z/sub · passwd 홈 ≠ 실제 홈 ·
#   원소별 파일 · 목록 · pseudo_local 없음/링크) · 보낼 커밋 (가짜 git 이 push 직전 HEAD 를 움직임 · commit 훅 · autocrlf) · 남의 FETCH_HEAD (가짜 git 이 fetch 뒤 덮음) · 010r1 잡 (510113).
#   12-17 리뷰 GN 칸 (Codex 반례 입력 그대로 + 같은 갈래): 주소 — 라벨 + 확장자 'peer=<IPv6>.conf' (111 · 110 · 010r1) · '<IPv6>.conf' · 파일 이름 '<IPv6>.csv' ·
#   ANSI · OSC · ESC ( B · <b> 태그 · HTML 주석 · NUL 로 갈린 IPv4 · 파일 이름의 태그 · 서식으로 갈린 호스트 이름 · 홈 경로 · .out 끝 · 가운데의 머리 줄 꼴 'v.<IPv4>' ·
#   밑줄 라벨 'peer_fe80::7' (+ %eth0) · '<IPv6>.<포트>' · 'peer.fe80::7' — 음성은 다 원격 바이트 그대로 (remote_same) · 이 세션 ref 0 (no_sref) / 태그 — push.followTags + 주석 태그 (c24 ·
#   양성마다 원격 ref 변화 = 대상 가지 하나) / 이 세션 ref — 지우기 한 번 · 늘 실패 · 다른 프로세스가 옮김 (가짜 git 이 ^{commit} 읽은 뒤) · fetch 가 ref 를 쓴 뒤 실패 · 붙여 넣는 셸의 FR · FS · 구조 s01.
#   12-17 리뷰 GP 칸 (Codex 반례 입력 그대로 + 같은 갈래): 서식 겹침 — 주석 안 태그 · 주석 안 색 · 태그 이름 안 색 · 따옴표 안 '>' · 강조 (** · _ · ~~ · `) ·
#   8 비트 CSI (0x9B 바이트 · U+009B) · DCS 끈 · 폭 없는 공백 / 못 읽은 서식 (백스페이스 · 줄 가운데 CR · 안 닫힌 OSC · CSI · 여러 줄 주석) / 파일 이름도 (강조 · 주석 안 태그 ·
#   안 닫힌 OSC · 8 비트 CSI) / QE 판 예외 — 99_sample.out 머리 줄 · 단계 출력 맨 앞 판 = 주소 (111 · 110 · 010r1) · 다섯 토막 · 태그 든 판 · 확인한 판 (7.4.1) 이 아닌
#   네 토막 판 · 판을 네 토막으로 바꿔 끼운 블록에서 단계 밖 출력 (99_ · 봉인에 없는 05_) / 이 세션 ref — fetch 뒤 첫 읽기 전에 옮김 (끝 코드 0 · 1 · 셸에 앞 블록 FOK=1) ·
#   ls-remote 실패 · 꼬리가 같은 다른 ref 줄 (양성) — 음성은 다 원격 바이트 그대로 · 이 세션 ref 는 0 (원격 가지와 다르면 남기고 알림).
#   12-18 리뷰 GQ 칸 (Codex A/focus.json · J/forms.json 입력 그대로 + 같은 갈래): 숫자 라벨 + 강조 — 'job_111_<주소 + **>' (markdown_prefix · J md_num) · 꼬리 라벨 (markdown_suffix) ·
#   파일 이름 (namesplit) · 계정 · 호스트 이름 (named_account · named_host) · 주석 안 · '~~' (commented_prefix · code_prefix) · 강조로 만든 태그 '<**b**>' · '<_b_>' (bold_in_tag · md_tag) ·
#   안 보이는 글자 U+034F · U+FE0F (hidden_char · hidden_selector) · 못 푼 바이트 (wrong_utf8) / 같은 갈래 — 단일 밑줄 강조 + 밑줄 라벨 · '*' 라벨 · 토막 안 '**' + 라벨 · IPv6 라벨 ·
#   '~' 하나 (GFM) · U+E0100 · U+180B · 파일 이름의 U+034F · 계정 · 홈 경로 (U+034F · '_' 든 집 'ho_me' 에서 'ho_**me**') · 낱말 사이 '<br>' + 토막 안 '<b>' /
#   양성 — '_' · 강조 · 태그 · C++ 이름이 든 보통 글 (c26) · ls-remote 를 묻지 않게 (GIT_TERMINAL_PROMPT=0 · c27) · '_' 든 집 (c28) /
#   ls-remote — 맞는 줄 + 끝 코드 128 · 줄 끝 여분 칸 · 같은 줄 둘 · 탭 대신 빈칸 (Codex lsr_* · ④ 에서 멈춤 · ref 는 받은 SHA 그대로 남기고 알림).
#   12-18 리뷰 GR 칸 (Codex A/extra.json · A/render.json 입력 그대로 + 같은 갈래): 줄 · 셀 경계 태그 — '111<br><b>…</b>…' (break_prefix) · 표 옆 칸의 주소 · 계정 · 호스트 이름 (table_bold · table_user ·
#   table_host) · '<span>' 라벨 + '<br>' (tag_break) · 010r1 단계 출력 끝 · 파일 이름 · 주석 안 · 경계와 주소 사이 주석 · 강조로 만든 '<**td**>' · U+034F · '<TH>' · '<Th class=…>' (IPv6) ·
#   '</tr><tr>' · '<BR/>' · '<td class=…>' / 강조 CommonMark 꼴 'job_111_2001:d**b**8:…:_7_' (md_full_v6) / 전 판 갈래 따로 — 낱말 사이 인라인 '<i>' (n89q) · '*' 라벨 + 토막 안 '__' (n89r) /
#   양성 c29 (Codex table_clean · break_clean · 주소 없는 표 · 경계 태그 사이 보통 수 · 밑줄 라벨 + '**') — 음성은 다 ⑤ 에서 멈춤 · 원격 바이트 그대로 · 이 세션 ref 0.
#   12-18 리뷰 GR 둘째 고침 칸 (블록 태그도 경계 — br · pre + CommonMark 0.31.2 HTML 블록 시작 조건 6 이름 62 개 · θ 회수기와 같은 목록 · 이름 그대로일 때만): '<div>' · '<p>' · '<ul><li>' ·
#   '<h2>' · '<table><tbody>' · '<pre>' · '<blockquote>' · '<hr/>' · '<DIV CLASS=…>' · '<param …>' · '<colgroup>' · '<COL …/>' (n90 – n90l) / 양성 c30 (목록 태그로 갈린 보통 수 ·
#   목록에 없는 '<span>' · '<pre-x>' · '<para>' · '<colx>' · '<h7>' 는 인라인).
#   12-21 리뷰 GS 칸 (Codex · agy ⚑보조 반례 입력 그대로 + 우리 재현 꼴 · 처분표 claude_GS_reconcile_… · 칸마다 보기 라벨과 서식 가드를 따로 본다 — gs · n91 – n99k):
#   S1 화면 기준 보기 — 안 보이는 태그 ('<link>' · '<param>' · '<base>' · '<track>' · '<col>' · '<colgroup>' · '<head>' · '<basefont>' · '<option>') · 숨김 상자 (style · script · template · title) ·
#   화면 블록 (hgroup · textarea · noscript · xmp · listing · select · button · svg · img · input) · '<wbr>' (가드만) / S2 강조 순서 — 백틱 · '~~' 를 먼저 벗긴 '_' 라벨 (+ 파일 이름) · 태그 안 짝 '__b__' /
#   S3 링크 — 보통 · 괄호 목적지 · 이름 · 줄임 · 접은 참조 · 그림 · IPv6 · 계정 · 호스트 · 파일 이름 · 문자 참조 섞임 · 제목 안 미끼 · 교차 구간 · 긴 제목 (900 자 읽음 · 2,005 자 못 읽음) ·
#   ']' '(' 사이 글자 (폭 없는 공백 · U+034F · ANSI · '**' · CR · 전각) · 여러 줄 목적지 · 제목 · 대괄호 든 글 · 글 표지 안 ']' · 링크 안 링크 / S8 FF · VT · NEL (+ 주소 토막 안 FF · ANSI) ·
#   커서 이동 ANSI (가드만) / S15 처리 지시 · 선언 · CDATA · 짧은 주석 '<!-->' · '<!--->' · '--!>' · HTML5 속성 꼴 · 줄 넘는 태그 (가드만) · 안 닫힌 '<?' / S17 '<b id=* class=_>' · base_present /
#   NFKC 전각 물결 · 문자 참조 '&#46;' · 역슬래시 (가드만) / S16 파일 이름 'notes(1).log' · '-note.txt' / S9 호출자 IFS ($'\n\t' · ':' · 빈 값 — c31 – c33 · 양성) · sha256sum 이 꼴만 맞는
#   다른 값 (증명 다시 대조) · 63 자 · 16 진 아닌 글자 · 끝 코드 1 · 가린 사본이 링크 (n99f – n99j) / 검사본 상한 512 (n99k) / 가드만 g02 · g03 (c29 · c30 에서 옮김 — 꺾쇠 태그에 닿은 두 토막 수 ·
#   목록 밖 인라인 태그로 라벨이 붙은 주소 · 보기는 주소 꼴 아님 · 가드는 멈춤) / 양성 c26 줄 더 (보통 글의 수 · 강조 · 백틱 · 태그) · c35 (숫자 든 호스트 이름 + 강조로 가른 수 '4*5*6').
#
# 가짜: HOME · bare origin (claude/evac-2026-12-16) · squeue · sacct · getent · hostname (· uname) · pw.x · mpirun · ldd · nvidia-smi · UPF 넷 ·
#   git · python3 · cp · sha256sum 은 진짜를 감싼 것 (바꿔치기 · 검사 깨짐 · 복사 흉내 · sha256 이상 출력 (정한 파일이 표준 입력일 때만) 때만 끼어든다)
# 진짜: bash · coreutils · git · sha256sum · awk · sed · find · python3 · 실행기 · 런타임 lib · gb_relax_parent_proofs.py (push 된 폴더 판독)
#
# ⛔ 못 하는 것: 진짜 ibb (Slurm squeue/sacct 출력 · 인증 · git 판) · 진짜 QE 출력 (PP 줄은 R0 탐침 실물 출력과 같은 꼴로 흉내) ·
#   실행기가 정말 영수증을 썼는지 (블록 ③ 도 못 가린다 — 문서 '못 하는 것') · root 로 돌리면 실행기를 setpriv 로 DAC 우회 권한을 빼고 돌린다
#   (안 빼면 pseudo_local 읽기 전용 검사가 root 에게 안 걸린다 · setpriv 없으면 멈춘다).
# =============================================================================
set -u
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=${S2_FETCH_DOC:-$REPO/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md}   # S2_FETCH_DOC = 다른 판 문서로 (옛 판에 새 칸을 돌려 빨강을 확인할 때)
INP=db/inputs/dem_req03_gb_relax_2026_12_08
RAWP=db/raw/dem_req03_gb_relax_stage2_2026_12_15
R1P=db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1
BR=claude/evac-2026-12-16
TUSER=ibbtestuser
MODE=${1:-test}
NJ0='N=FILL_JOB_NAME; J=FILL_JOBID'
REAL_GIT=$(command -v git); REAL_PY=$(command -v python3); REAL_CP=$(command -v cp); REAL_SHA=$(command -v sha256sum); REAL_FIND=$(command -v find)
[ -x "$REAL_GIT" ] && [ -x "$REAL_PY" ] && [ -x "$REAL_CP" ] && [ -x "$REAL_SHA" ] && [ -x "$REAL_FIND" ] || { echo "⛔ git · python3 · cp · sha256sum · find 를 못 찾는다"; exit 2; }

BLOCK0=$(awk '/^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC")
[ -n "$BLOCK0" ] || { echo "⛔ 블록을 못 찾았다: $DOC (첫 bash 울타리)"; exit 2; }
grep -qxF "$NJ0" <<< "$BLOCK0" || { echo "⛔ 블록에 '$NJ0' 줄이 없다"; exit 2; }
BLOCK=$BLOCK0
NJD0='N=FILL_JOB_NAME; J=FILL_JOBID; D=FILL_DIGEST'
PBLOCK0=$(awk '/^```bash$/ {n++; if (n == 2) {b=1; next}} b && /^```$/ {exit} b {print}' "$DOC")   # 12-21 GT push 블록 (옛 판 문서엔 없다 — 그때 양성 칸은 회수 블록 끝에서 빨갛다)
[ -z "$PBLOCK0" ] || grep -qxF "$NJD0" <<< "$PBLOCK0" || { echo "⛔ push 블록에 '$NJD0' 줄이 없다"; exit 2; }
PBLOCK=$PBLOCK0

PRIV=()
if [ "$(id -u)" = 0 ]; then
  command -v setpriv >/dev/null 2>&1 || { echo "⛔ root 인데 setpriv 가 없다 — 실행기 pseudo_local 읽기 전용 검사를 재현 못 한다 (root 아닌 계정으로 돌린다)"; exit 2; }
  PRIV=(setpriv --bounding-set -dac_override,-dac_read_search,-fowner)
fi

T=$(mktemp -d "${TMPDIR:-/tmp}/s2fetchv2.XXXXXX") && [ -d "$T" ] || { echo "⛔ 임시 폴더를 못 만든다"; exit 2; }
trap '[ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || { chmod -R u+w "$T" 2>/dev/null; rm -rf "$T"; }' EXIT
die() { echo "⛔ $*"; exit 2; }

# ── 시험 잡 폴더: 실제 현행 실행기 (가짜 pw.x · 가짜 UPF) ───────────────────────────────────────────────
FX=$T/fx
PPN=$(awk '{print $2}' "$REPO/$INP/111_0.45/PSEUDO_SHA256" | tr '\n' ' ')
mkdir -p "$FX/repo/tools/wad" "$FX/repo/tools/lib" "$FX/bin" "$FX/mpi/lib" "$FX/mpi/bin" "$FX/outs_111" "$FX/outs_110" "$FX/outs_r1" "$FX/jobs/plain" "$FX/jobs/sym" \
  && cp "$REPO/tools/wad/run_gb_relax_ibb.sbatch" "$FX/repo/tools/wad/" && cp "$REPO/tools/lib/qe_gpu_runtime.sh" "$FX/repo/tools/lib/" || die "시험 폴더 준비 실패"
# 가짜 출력 — 면마다 실제 입력에서 (원자 · 격자 · 입력 이름 · 열린 면 전기장 줄) · 111 = 넷 다 수렴 · 110 = 04 만 BFGS 미수렴 (JOB DONE 은 있다)
python3 -B - "$REPO/tools/wad" "$REPO/$INP" "$FX" "$REPO/$R1P" <<'PY' || die "가짜 출력을 못 만든다"
import os, sys
sys.path.insert(0, sys.argv[1])
import gb_rigid_separation as g
inp, fx, r1 = sys.argv[2], sys.argv[3], sys.argv[4]
PP = "".join(f"     PseudoPot. # {i + 1} for {e:<2s} read from file:\n     @PP@/{u}\n     MD5 check sum: {m}\n     Pseudo is Ultrasoft, Zval =  7.0\n\n"
             for i, (e, u, m) in enumerate([("Cl", "cl_pbe_v1.4.uspp.F.UPF", "fc6f6913ecf08c9257cb748ef0700058"),
                                            ("Li", "li_pbe_v1.4.uspp.F.UPF", "e912e257baa3777c20ea3d68f190483c"),
                                            ("P", "P.pbe-n-rrkjus_psl.1.0.0.UPF", "8b930f418f0a4573dca56cd030ffe088"),
                                            ("S", "s_pbe_v1.4.uspp.F.UPF", "88d86576ff6df21479756cfb9bdac1df")]))


def with_pp(t):  # PP 줄은 머리 (프로그램 줄 · 입력 이름 · 격자) 뒤
    k = t.index("\n\n", t.index("Program PWSCF")) + 2
    return t[:k] + PP + t[k:]


def one(face, n, good, base=inp):
    txt = open(os.path.join(base, face, n + ".in")).read()
    cell, rows = g._input_cell(txt), g._input_rows(txt)
    els, p0 = [e for e, _ in rows], [list(p) for _, p in rows]
    p1 = [[x + (0.004 if i == 0 and k == 2 else 0.0) for k, x in enumerate(p)] for i, p in enumerate(p0)]
    kw = dict(stress=False, cell=cell, init_pos=p0, input_name=n + ".in")
    st = [(-3060.10, 0.20, 0.0), (-3060.12, 0.05, 0.0), (-3060.13, 0.01, 0.0)]
    if "tefield" in txt:
        kw.update(efield=[-0.0011, -0.0012, -0.0012], dipole=[0.0421, 0.0425, 0.0426])
    if "'scf'" in txt:
        t = g._fake_relax_out(els, st[:1], bfgs=False, **{k: (v[:1] if k in ("efield", "dipole") else v) for k, v in kw.items()})
    elif good:
        t = g._fake_relax_out(els, st, mid_pos=p1, final_pos=p1, **kw)
    else:
        t = g._fake_relax_out(els, st, bfgs=False, mid_pos=p1, **kw)
    t = t.replace("     Writing all to output data dir ./tmp/\n", f"     Writing all to output data dir ./tmp_{n}/{n}.save/\n")
    return with_pp(t)


for face, d, bad in (("111_0.45", "outs_111", ""), ("110_0.47", "outs_110", "04_open_relax")):
    for n in ("01_rigid_d08p00", "02_rigid_d10p00", "03_gb_relax", "04_open_relax"):
        open(os.path.join(fx, d, n + ".out.tpl"), "w").write(one(face, n, n != bad))
# r1 (발급한 010_0.25_r1 · 단계 02_open_relax_r1 하나 · 수렴 — 12-17 리뷰 GM P3 · 010r1 회수 칸)
open(os.path.join(fx, "outs_r1", "02_open_relax_r1.out.tpl"), "w").write(one(os.path.basename(r1), "02_open_relax_r1", True, base=os.path.dirname(r1)))
PY
printf '#!/bin/bash\nshift 3\nexec "$@"\n' > "$FX/mpi/bin/mpirun"
: > "$FX/mpi/lib/libmpi.so.40"
printf '#!/bin/bash\necho "\tlibmpi.so.40 => %s/mpi/lib/libmpi.so.40 (0x1)"\n' "$FX" > "$FX/bin/ldd"
cat > "$FX/bin/nvidia-smi" <<'EOF'
#!/bin/bash
case "$*" in *memory.used*) exit 0;; *index,name*) for i in $(seq 0 $((NGPU - 1))); do echo "$i, FAKE 3090, 0, 24576 MiB"; done;; *) seq 0 $((NGPU - 1));; esac
EOF
printf '#!/bin/bash\nexit 0\n' > "$FX/bin/squeue"
printf '#!/bin/bash\necho fakenode\n' > "$FX/bin/hostname"
cat > "$FX/bin/pw.x" <<'EOF'
#!/bin/bash
n=$(basename "$4" .in); mkdir -p "tmp_$n"; echo x > "tmp_$n/wfc"
for i in $(seq 0 $((NGPU - 1))); do echo "$i, 15900"; done >> gpumem.csv
[ -f "$FAKE_OUTS/$n.out.tpl" ] || exit 1
sed "s#@PP@#$ESPRESSO_PSEUDO#g" "$FAKE_OUTS/$n.out.tpl"
EOF
chmod +x "$FX/bin/"* "$FX/mpi/bin/mpirun"
mkupf() { mkdir -p "$1"; for u in $PPN; do printf 'fake UPF %s\n' "$u" > "$1/$u"; done; }
mksrc() {  # $1 = 입력 폴더 (저장소 상대 · $INP/111_0.45 · $R1P) → $FX/src_<이름> (PP 목록만 가짜 UPF 지문 · 봉인 밖이라 SHA256SUMS 는 그대로)
  local S=$FX/src_${1##*/}; rm -rf "$S"; cp -r "$REPO/$1" "$S" || return 1
  mkupf "$FX/upf"; ( cd "$FX/upf" && awk '{print $2}' "$REPO/$1/PSEUDO_SHA256" | xargs sha256sum ) > "$S/PSEUDO_SHA256"
}
run_runner() {  # $1 = 집 · $2 = 잡 이름 · $3 = 잡 번호 · $4 = 입력 폴더 (저장소 상대) · $5 = 가짜 출력 폴더 · $6 = 장 수 (그 폴더 R0.txt 가 통과로 적은 장 수 · CPU 장마다 4)
  local S=$FX/src_${4##*/} sums pps
  mkupf "$1/work/pseudo"; mksrc "$4" || return 1
  sums=$(sha256sum < "$S/SHA256SUMS" | cut -c1-64); pps=$(sha256sum < "$S/PSEUDO_SHA256" | cut -c1-64)
  ( cd "$1" && env -i PATH="$FX/bin:/usr/bin:/bin" HOME="$1" SLURM_JOB_NAME="$2" SLURM_JOB_ID="$3" SLURM_CPUS_PER_TASK=$(( $6 * 4 )) NGPU="$6" \
      SRC="$S" REPO="$FX/repo" PW="$FX/bin/pw.x" EXPECTED_SUMS_SHA256="$sums" EXPECTED_PP_SUMS_SHA256="$pps" FAKE_OUTS="$5" \
      ${PRIV[@]+"${PRIV[@]}"} bash "$FX/repo/tools/wad/run_gb_relax_ibb.sbatch" ) > "$FX/run_$3.log" 2>&1
}
fixrc() {  # $1 = 영수증 · 사후 검사 — OUT_SHA256 · PP_SHA256 를 지금 파일로 (손으로 다시 쓴 꼴 — 블록 ③ 은 이것을 못 가린다)
  local d n; d=$(dirname "$1"); n=$(basename "$1"); n=${n%.*}
  sed -i -e "s/^OUT_SHA256=.*/OUT_SHA256=$(sha256sum < "$d/$n.out" | cut -c1-64)/" -e "s/^PP_SHA256=.*/PP_SHA256=$(sha256sum < "$d/PSEUDO_SHA256" | cut -c1-64)/" "$1"; }
relocate() {  # $1 = 잡 폴더들 위 · $2 = 옛 앞부분 · $3 = 새 앞부분 — 맨 위 보통 파일 글을 그대로 바꾸고 (실행기가 새 자리에서 돈 꼴) 영수증 · 사후 검사를 맞춘다
  python3 -B - "$1" "$2" "$3" <<'PY' || return 1
import os, sys
root, old, new = sys.argv[1], os.fsencode(sys.argv[2]), os.fsencode(sys.argv[3])
for j in sorted(os.listdir(root)):
    for n in sorted(os.listdir(os.path.join(root, j))):
        p = os.path.join(root, j, n)
        if os.path.isfile(p) and not os.path.islink(p):
            b = open(p, "rb").read()
            if old in b:
                open(p + ".tmp", "wb").write(b.replace(old, new))
                os.replace(p + ".tmp", p)
            if old in open(p, "rb").read():
                sys.exit(1)
PY
  local x; for x in "$1"/*/*.receipt "$1"/*/*.postcheck; do [ -e "$x" ] || continue; fixrc "$x" || return 1; done; }
canon() {  # $1 = 잡 폴더 — 정본 PP 목록 + 영수증 · 사후 검사 PP_SHA256 (ibb 꼴)
  local c x
  chmod u+w "$1/PSEUDO_SHA256" 2>/dev/null; cp -f "$REPO/$INP/111_0.45/PSEUDO_SHA256" "$1/PSEUDO_SHA256" || return 1
  c=$(sha256sum < "$1/PSEUDO_SHA256" | cut -c1-64)
  for x in "$1"/*.receipt "$1"/*.postcheck; do [ -e "$x" ] && { sed -i "s/^PP_SHA256=[0-9a-f]\{64\}$/PP_SHA256=$c/" "$x" || return 1; }; done
  return 0
}
PHY=$T/data$T/symhome   # 링크 집의 실제 경로 — 논리 경로 ($T/symhome) 글자를 품는다 (가림 차례 '긴 것부터' 가 필요한 꼴)
mkdir -p "$T/home/work/ibb_jobs" "$PHY/work/ibb_jobs" && ln -s "$PHY" "$T/symhome" || die "집 폴더 준비 실패"
case "$PHY" in *"$T/symhome"*) ;; *) die "실제 경로가 논리 경로를 품지 않는다";; esac
run_runner "$T/home" gbrlx111 510111 "$INP/111_0.45" "$FX/outs_111" 3; RC1=$?
run_runner "$T/home" gbrlx110 510110 "$INP/110_0.47" "$FX/outs_110" 4; RC2=$?
run_runner "$T/symhome" gbrlx111 510112 "$INP/111_0.45" "$FX/outs_111" 3; RC3=$?
run_runner "$T/symhome" gbrlx110 510114 "$INP/110_0.47" "$FX/outs_110" 4; RC4=$?
run_runner "$T/home" gbrlx010r1 510113 "$R1P" "$FX/outs_r1" 3; RC5=$?   # 12-17 리뷰 GM P3 — 발급한 r1 입력 그대로 (회수 칸 봉인 035ad112…)
J1=$T/home/work/ibb_jobs/gbrlx111_510111; J2=$T/home/work/ibb_jobs/gbrlx110_510110; J3=$PHY/work/ibb_jobs/gbrlx111_510112; J4=$PHY/work/ibb_jobs/gbrlx110_510114
J5=$T/home/work/ibb_jobs/gbrlx010r1_510113
[ "$RC1" = 0 ] && [ "$RC3" = 0 ] && [ "$RC2" = 4 ] && [ "$RC4" = 4 ] && [ "$RC5" = 0 ] || { tail -n 5 "$FX"/run_*.log; die "실행기 rc 111=$RC1 · 110=$RC2 · 111(링크)=$RC3 · 110(링크)=$RC4 · r1=$RC5 (0 · 4 · 0 · 4 · 0 이어야)"; }
# EXIT 도우미 꼴 기록 — 도우미는 $HOME (논리 경로) 로 적는다 (402147 실물 exit_stop.log 꼴) · 실행기 PP 줄은 실제 경로 (readlink -f .)
printf '%s\n' "[2026-12-17 09:00:00 KST] 시작 — 잡 510114 · $T/symhome/work/ibb_jobs/gbrlx110_510114 · 04_open_relax · prefix 04_open_relax" \
  "[2026-12-17 09:40:10 KST] EXIT 생성 $T/symhome/work/ibb_jobs/gbrlx110_510114/04_open_relax.EXIT · BFGS 줄 3" > "$J4/exit_stop.log" || die "exit_stop.log 실패"
[ "$(ls "$J1"/*.receipt | wc -l)" = 4 ] && [ ! -e "$J1/STOPPED.txt" ] && grep -qx 'RC=0 WALL_S=[0-9]*' "$J1/done.txt" \
  && [ "$(ls "$J2"/*.receipt | wc -l)" = 3 ] && [ -f "$J2/04_open_relax.postcheck" ] && grep -q '^STOP 04_open_relax rc=4 (' "$J2/STOPPED.txt" \
  && [ "$(ls "$J4"/*.receipt | wc -l)" = 3 ] && [ -f "$J4/04_open_relax.postcheck" ] && grep -q '^STOP 04_open_relax rc=4 (' "$J4/STOPPED.txt" \
  && grep -qF "$J1/pseudo_local/cl_pbe_v1.4.uspp.F.UPF" "$J1/01_rigid_d08p00.out" && grep -qF "$J3/pseudo_local/s_pbe_v1.4.uspp.F.UPF" "$J3/04_open_relax.out" \
  && grep -qF "$J4/pseudo_local/s_pbe_v1.4.uspp.F.UPF" "$J4/04_open_relax.out" && ! grep -qF "     $T/symhome/work" "$J4/04_open_relax.out" \
  && grep -qF "$T/symhome/work/ibb_jobs/gbrlx110_510114 " "$J4/exit_stop.log" \
  && [ "$(ls "$J5"/*.receipt | wc -l)" = 1 ] && [ -f "$J5/02_open_relax_r1.receipt" ] && grep -qF "$J5/pseudo_local/s_pbe_v1.4.uspp.F.UPF" "$J5/02_open_relax_r1.out" \
  || die "실행기가 만든 잡 폴더 꼴이 예상과 다르다 (영수증 4 · 3+사후 검사 · PP 줄 실제 경로 · 링크 집 110 은 PP 실제 경로 + exit_stop.log 논리 경로 · r1 영수증 1)"
for j in "$J1" "$J2" "$J3" "$J4" "$J5"; do canon "$j" || die "정본 목록 바꿔 끼우기 실패 $j"; done
cp -a "$J1" "$J2" "$J5" "$FX/jobs/plain/" && cp -a "$J3" "$J4" "$FX/jobs/sym/" || die "잡 폴더 보관 실패"
# 집 꼴 다섯 (12-16 리뷰 GL) — 실행기 PP 줄은 잡 폴더 실제 경로 (readlink -f .) 라 그 자리 실제 경로로 옮긴다
WL=$T/scratch/${TUSER}_work   # ~/work 링크가 가는 곳 (계정 이름 + '_' — grep -w 가 못 잡던 꼴)
for k in hash wlink hops dotdot rundir fakealias under; do mkdir -p "$FX/jobs/$k" && cp -a "$FX/jobs/plain/." "$FX/jobs/$k/" || die "잡 폴더 복사 실패 $k"; done
relocate "$FX/jobs/hash" "$T/home/" "$T/ho#me/" && relocate "$FX/jobs/wlink" "$T/home/work/" "$WL/" && relocate "$FX/jobs/hops" "$T/home/" "$T/hopreal/h/" \
  && relocate "$FX/jobs/dotdot" "$T/home/" "$T/dd/z/h/" && relocate "$FX/jobs/rundir" "$T/home/work/ibb_jobs/" "$T/home/runs/" \
  && relocate "$FX/jobs/fakealias" "$T/home/" "$T/fa/z/home/" && relocate "$FX/jobs/under" "$T/home/" "$T/ho_me/" || die "잡 폴더 옮기기 실패"   # under = '_' 든 집 (12-18 GQ P1-2)
printf '%s\n' "[2026-12-17 09:00:00 KST] 시작 — 잡 510111 · $T/hop1/work/ibb_jobs/gbrlx111_510111 · 04_open_relax" \
  "[2026-12-17 09:40:10 KST] EXIT 생성 $T/hop2/h/work/ibb_jobs/gbrlx111_510111/04_open_relax.EXIT · BFGS 줄 3" > "$FX/jobs/hops/gbrlx111_510111/exit_stop.log" \
  && echo "cp $WL/pseudo/cl_pbe_v1.4.uspp.F.UPF (~/work 아래 · 잡 폴더 밖 실제 경로)" >> "$FX/jobs/wlink/gbrlx111_510111/03_gb_relax.err" || die "기록 꼴 쓰기 실패"

# ── 가짜 origin — 실제 111 · 110 입력 + 회수와 상관없는 파일 둘 ──
mkorigin() {
  local S=$T/src; rm -rf "$S"; mkdir -p "$S/$INP" "$S/litdb/figures/x" "$S/kb"
  cp -r "$REPO/$INP/111_0.45" "$REPO/$INP/110_0.47" "$S/$INP/" && mkdir -p "$S/${R1P%/*}" && cp -r "$REPO/$R1P" "$S/$R1P"
  echo "keep me" > "$S/kb/README_fake.md"; printf 'PNG\0fake' > "$S/litdb/figures/x/fig.png"
  git -C "$S" init -q -b "$BR" && git -C "$S" -c user.name=t -c user.email=t@t add -A && git -C "$S" -c user.name=t -c user.email=t@t commit -q -m "fake base" \
    && git clone -q --bare "$S" "$T/origin.git" \
    && printf '#!/bin/sh\ncat >> ../mock/received\n' > "$T/origin.git/hooks/pre-receive" && chmod +x "$T/origin.git/hooks/pre-receive"   # 12-21 GT — 받은 push 를 칸의 mock/received 에 적는다 (회수 블록 0 번 · push 블록 1 번)
}
mkorigin || die "가짜 origin 생성 실패"
BASE_SHA=$(git --git-dir="$T/origin.git" rev-parse "refs/heads/$BR")

ok=0; bad=0; FAILED=""
want() { [ -z "${ONLY:-}" ] || grep -qw -- "$1" <<< "$ONLY"; }
chk() {
  local n=$1; shift
  if "$@"; then ok=$((ok+1)); else
    bad=$((bad+1)); FAILED="$FAILED $n"; echo "  ✗ $n"
    [ -n "${VERBOSE:-}" ] && [ -f "${CUR:-/x}/out.txt" ] && tail -15 "$CUR/out.txt" | sed 's/^/      │ /'
  fi
}

mk_case() {  # $1 = 칸 · $2 = 잡 이름 · $3 = 잡 번호 · [$4 = 집 꼴: (빈칸) 보통 · sym · hash · wlink · hops · dotdot · rundir · fakealias · under]
  CUR=${T:?}/c/$1; CN=$2; CJ=$3; HSUF=""; XENV=(); PPRE=""; JS=${4:-plain}
  chmod -R u+w "$CUR" "${T:?}/home" "$PHY" "${T:?}/ho#me" "${T:?}/ho_me" "${T:?}/scratch" "${T:?}/hopreal" "${T:?}/dd" "${T:?}/fa" "${T:?}/pwhome2" "${T:?}/alt" 2>/dev/null
  rm -rf -- "$CUR" "${T:?}/home" "${PHY:?}" "${T:?}/ho#me" "${T:?}/ho_me" "${T:?}/scratch" "${T:?}/hopreal" "${T:?}/hop1" "${T:?}/hop2" "${T:?}/dd" "${T:?}/ddh" \
    "${T:?}/fa" "${T:?}/fah" "${T:?}/pwhome2" "${T:?}/alt"
  mkdir -p "$CUR/bin" "$CUR/mock" "$T/home" "$PHY"
  case "$JS" in
    sym) CH=$T/symhome; CHP=$PHY;;
    hash) CH="$T/ho#me"; CHP=$CH; mkdir -p "$CH";;
    under) CH="$T/ho_me"; CHP=$CH; mkdir -p "$CH";;   # '_' 든 집 (12-18 GQ P1-2 — 'ho_**me**' 처럼 밑줄 라벨 + 강조로 갈린 홈 경로)
    wlink) CH=$T/home; CHP=$T/home; mkdir -p "$WL" && ln -s "$WL" "$CH/work";;
    hops) CH=$T/hop1; CHP=$T/hopreal/h; mkdir -p "$CHP" && ln -s "$T/hopreal" "$T/hop2" && ln -s "$T/hop2/h" "$CH";;
    dotdot) CH=$T/ddh; CHP=$T/dd/z/h; mkdir -p "$CHP" "$T/dd/z/q" "$T/dd/b" && ln -s "$T/dd/z/q" "$T/dd/b/c" && ln -s "$T/dd/b/c/../h" "$CH";;
    fakealias) CH=$T/fah; CHP=$T/fa/z/home; mkdir -p "$CHP" "$T/fa/z/sub" "$T/fa/b/home" && ln -s "$T/fa/z/sub" "$T/fa/b/c" && ln -s "$T/fa/b/c/../home" "$CH";;   # base/b/home = 다른 실제 폴더
    *) CH=$T/home; CHP=$T/home;;
  esac
  [ "$(cd "$CH" && pwd -P)" = "$CHP" ] || { echo "      집 꼴 $JS 차림 실패"; return 1; }
  mkdir -p "$CH/work/ibb_jobs" "$CH/work/pseudo"
  cp -r "$T/origin.git" "$CUR/origin.git"
  git clone -q "$CUR/origin.git" "$CH/work/Yonghoon-DEM-DFT" 2>/dev/null
  git -C "$CH/work/Yonghoon-DEM-DFT" worktree add -q --detach "$CH/work/wt_gbsep" HEAD
  if [ "$JS" = rundir ]; then   # 실행기 RUN_DIR 꼴 — 잡 폴더는 집 아래 runs/ 에 있고 ~/work/ibb_jobs/<잡> 은 그 링크
    mkdir -p "$CH/runs" && cp -a "$FX/jobs/rundir/." "$CH/runs/" && for x in "$CH/runs"/*; do ln -s "$x" "$CH/work/ibb_jobs/${x##*/}"; done
  else cp -a "$FX/jobs/$JS/." "$CH/work/ibb_jobs/"; fi
  mkupf "$CH/work/pseudo"
  : > "$CUR/mock/queue"; echo 0 > "$CUR/mock/sq_rc"; echo "$CH" > "$CUR/mock/pwhome"; echo ibbtestlogin > "$CUR/mock/hostname"
  cat > "$CUR/bin/squeue" <<EOF
#!/bin/bash
cat "$CUR/mock/queue"; exit \$(cat "$CUR/mock/sq_rc")
EOF
  cat > "$CUR/bin/sacct" <<EOF
#!/bin/bash
[ -e "$CUR/mock/swap_back" ] && [ -d "$CUR/mock/orig" ] && cp -p "$CUR/mock/orig/"* "$(JDOF)/"
[ -e "$CUR/mock/sacct_fail" ] && exit 1
printf '%s\n' 'JobID|JobName|State|ExitCode|Elapsed|Start|End' '$CJ|$CN|COMPLETED|0:0|1-02:03:04|2026-12-16T10:00:00|2026-12-17T12:03:04' '$CJ.batch|batch|COMPLETED|0:0|1-02:03:04|2026-12-16T10:00:00|2026-12-17T12:03:04'
EOF
  cat > "$CUR/bin/getent" <<EOF
#!/bin/bash
[ "\$1" = passwd ] && [ "\$2" = "$TUSER" ] && { echo "$TUSER:x:1000:1000::\$(cat "$CUR/mock/pwhome"):/bin/bash"; exit 0; }
exit 2
EOF
  printf '#!/bin/bash\n[ -s "%s" ] && exec cat "%s"\nexit 1\n' "$CUR/mock/hostname" "$CUR/mock/hostname" > "$CUR/bin/hostname"
  cat > "$CUR/mock/swap.sh" <<EOF
#!/bin/bash
# 회수 도중 바꿔치기 — .out · .in · done.txt 를 바꾼다 (원본은 mock/orig · sacct 가 swap_back 이면 되돌린다)
J0="$(JDOF)"; [ -e "$CUR/mock/swapped" ] && exit 0; : > "$CUR/mock/swapped"; mkdir -p "$CUR/mock/orig"   # 한 번만 (12-21 GT — push 블록의 fetch 에서 다시 안 바꾼다)
for f in 01_rigid_d08p00.out 03_gb_relax.in done.txt; do cp -p "\$J0/\$f" "$CUR/mock/orig/\$f"; done
echo "     SWAPPED_MARKER" >> "\$J0/01_rigid_d08p00.out"; echo "! swapped" >> "\$J0/03_gb_relax.in"; printf 'RC=7 WALL_S=1\nswapped\n' > "\$J0/done.txt"
EOF
  cat > "$CUR/bin/git" <<EOF
#!/bin/bash
case " \$* " in *" push "*) printf '%s\n' "\$*" >> "$CUR/mock/pushlog";; esac   # 12-21 GT — push 시도를 다 적는다 (회수 블록은 0 번이어야)
case " \$* " in *" fetch "*) [ -e "$CUR/mock/swap_on_fetch" ] && bash "$CUR/mock/swap.sh";; esac
case " \$* " in *" commit "*) [ -e "$CUR/mock/id_sneak" ] && export GIT_AUTHOR_NAME="Sneaky Name";; esac
# 12-17 GM P2-b — 다른 세션이 같은 저장소의 FETCH_HEAD 를 덮은 꼴 (진짜 fetch 뒤 남의 후손 커밋을 적는다)
case " \$* " in *" fetch "*) if [ -e "$CUR/mock/foreign_sha" ]; then "$REAL_GIT" "\$@" || exit \$?
  printf '%s\t\tbranch foreign\n' "\$(cat "$CUR/mock/foreign_sha")" > "\$("$REAL_GIT" -C "\$2" rev-parse --absolute-git-dir)/FETCH_HEAD"; exit 0; fi;; esac
# 12-17 GM P2-a — push 직전 worktree HEAD 가 움직인 꼴 (다른 커밋이 붙음)
case " \$* " in *" push "*) [ -e "$CUR/mock/move_head" ] && "$REAL_GIT" -C "\$2" -c user.name=t -c user.email=t@t commit -q --allow-empty -m sneaky;; esac
# 12-17 GN P2-2 — 이 세션 ref 지우기 실패 (늘 · 한 번) · ^{commit} 을 읽은 바로 뒤 다른 프로세스가 그 ref 를 옮김 · fetch 가 ref 를 쓴 뒤 실패 끝 코드
case " \$* " in *" update-ref -d refs/gbfetch/"*) [ -e "$CUR/mock/urd_fail" ] && exit 1
  [ -e "$CUR/mock/urd_fail_once" ] && [ ! -e "$CUR/mock/urd_failed" ] && { : > "$CUR/mock/urd_failed"; exit 1; };; esac
case " \$* " in *" rev-parse --verify -q refs/gbfetch/"*"^{commit} "*) if [ -e "$CUR/mock/ref_move" ]; then "$REAL_GIT" "\$@"; rc=\$?
  "$REAL_GIT" -C "\$2" update-ref "\${6%"^{commit}"}" "\$(cat "$CUR/mock/ref_move")"; exit \$rc; fi;; esac
case " \$* " in *" fetch "*) [ -e "$CUR/mock/fetch_fail_after" ] && { "$REAL_GIT" "\$@"; exit 1; };; esac
# 12-17 GP P2-2 — fetch 가 이 세션 ref 를 쓴 바로 뒤 (첫 SHA 를 읽기 전) 다른 것이 그 ref 를 이 저장소의 다른 커밋으로 옮김 (끝 코드 = fetch 그대로 · early_ref_err 면 1 · Codex ref_before_read · ref_before_err)
case " \$* " in *" fetch "*) if [ -e "$CUR/mock/early_ref" ]; then "$REAL_GIT" "\$@"; rc=\$?; f="\${!#}"; f="\${f#*:}"
  "$REAL_GIT" -C "\$2" update-ref "\$f" "\$(cat "$CUR/mock/early_ref")" || exit 44
  [ -e "$CUR/mock/early_ref_err" ] && exit 1; exit \$rc; fi;; esac
# 12-17 GP P2-2 — ls-remote 실패 (원격 가지를 못 읽음) · 꼬리가 같은 다른 ref 줄을 하나 더 줌 (이름이 정확히 같은 줄만 읽는지)
case " \$* " in *" ls-remote "*) [ -e "$CUR/mock/lsr_fail" ] && exit 128
  if [ -e "$CUR/mock/lsr_extra" ]; then "$REAL_GIT" "\$@" || exit \$?; printf '%s\trefs/heads/x/refs/heads/%s\n' "\$(cat "$CUR/mock/lsr_extra")" "$BR"; exit 0; fi;; esac
# 12-18 GQ P2 — ls-remote 가 맞는 줄을 찍은 뒤 끝 코드 128 · 줄 끝에 여분 칸 · 같은 줄 둘 · 탭 대신 빈칸 (Codex lsr_*) / 묻지 않게 (GIT_TERMINAL_PROMPT=0) 부르지 않으면 실패 (Codex lsr_ok 의 47)
case " \$* " in *" ls-remote "*) [ -e "$CUR/mock/lsr_noprompt" ] && [ "\${GIT_TERMINAL_PROMPT:-}" != 0 ] && exit 47
  [ -e "$CUR/mock/lsr_late" ] && { "$REAL_GIT" "\$@" || exit \$?; exit 128; }
  [ -e "$CUR/mock/lsr_broken" ] && { "$REAL_GIT" "\$@" | sed 's/\$/ extra/'; exit 0; }
  [ -e "$CUR/mock/lsr_twin" ] && { "$REAL_GIT" "\$@" || exit \$?; "$REAL_GIT" "\$@"; exit \$?; }
  [ -e "$CUR/mock/lsr_space" ] && { "$REAL_GIT" "\$@" | tr '\t' ' '; exit 0; };; esac
exec "$REAL_GIT" "\$@"
EOF
  cat > "$CUR/bin/python3" <<EOF
#!/bin/bash
[ "\$3" = proof ] && [ -s "$CUR/mock/bound_sed" ] && sed -i -f "$CUR/mock/bound_sed" "\$5"   # 12-21 GT V8 — 증명 다시 대조 직전에 결속 목록을 바꿈
[ "\$3" = one ] && [ -s "$CUR/mock/bound_sed1" ] && sed -i -f "$CUR/mock/bound_sed1" "\$7"   # 12-21 GT U1 — 일대일 대조 직전에 결속 목록을 바꿈
"$REAL_PY" "\$@"; rc=\$?
[ "\$3" = redact ] && [ -e "$CUR/mock/g_drop" ] && rm -f "\$6/02_rigid_d10p00.receipt"   # 12-21 GT U1 — 가린 사본에서 영수증 하나 빠짐
[ "\$3" = redact ] && [ -e "$CUR/mock/g_extra" ] && "$REAL_CP" "\$6/01_rigid_d08p00.receipt" "\$6/09_extra.receipt"   # 가린 사본에만 영수증 하나 더
[ "\$3" = final ] && [ -e "$CUR/mock/cref_race" ] && "$REAL_GIT" -C "$CH/work/Yonghoon-DEM-DFT" update-ref "refs/gbrlx/collect/${CN}_$CJ" "$BASE_SHA"   # 12-21 GT — 대조 뒤 로컬 ref 가 그사이 생김
[ "\$3" = redact ] && [ -e "$CUR/mock/swap_on_redact" ] && bash "$CUR/mock/swap.sh"
[ "\$3" = redact ] && [ -e "$CUR/mock/g_link" ] && "$REAL_CP" "\$6/01_rigid_d08p00.out" "$CUR/mock/gcopy" && ln -sfn "$CUR/mock/gcopy" "\$6/01_rigid_d08p00.out"
[ "\$3" = check ] && [ -e "$CUR/mock/check_fail" ] && exit 2
exit \$rc
EOF
  cat > "$CUR/bin/cp" <<EOF
#!/bin/bash
# 블록의 스냅숏 복사 (cp -P -t <스냅숏> -- …) 때만 끼어든다: cp_link = 복사 뒤 한 파일을 링크로 (복사 중 바꿔치기 흉내) · cp_fail = 복사 뒤 실패 코드
"$REAL_CP" "\$@"; rc=\$?
if [ "\$1" = -P ] && [ "\$2" = -t ]; then
  [ -e "$CUR/mock/cp_link" ] && [ -f "\$3/03_gb_relax.err" ] && ln -sfn "$CUR/mock/queue" "\$3/03_gb_relax.err"
  [ -e "$CUR/mock/cp_fail" ] && exit 1
fi
exit \$rc
EOF
  cat > "$CUR/bin/find" <<EOF
#!/bin/bash
# 12-21 GT U1 — ③ 의 영수증 · 사후 검사 목록 find (-printf · *.receipt) 때만 끼어든다: find_fail = 첫 칸만 내고 끝 코드 1 (Codex J/proof partial) · find_zero = 아무것도 안 내고 0 ·
#   find_dup = 칸마다 두 번 · find_err0 = 아무것도 안 내고 끝 코드 1 (Codex error)
case " \$* " in *"*.receipt"*"-printf"*)
  [ -e "$CUR/mock/find_fail" ] && { "$REAL_FIND" "\$@" | head -z -n 1; exit 1; }
  [ -e "$CUR/mock/find_err0" ] && exit 1
  [ -e "$CUR/mock/find_zero" ] && exit 0
  [ -e "$CUR/mock/find_dup" ] && { "$REAL_FIND" "\$@" | sed -z p; exit 0; };; esac
exec "$REAL_FIND" "\$@"
EOF
  cat > "$CUR/bin/sha256sum" <<EOF
#!/bin/bash
# 12-21 GS S9 — 인자 없이 'sha256sum < 파일' 로 부를 때만 끼어든다: 그 파일 경로가 mock/sha_pat 꼴이면 mock/sha_out 을 찍고 (REAL = 진짜 값) mock/sha_rc 로 끝남
if [ \$# = 0 ] && [ -s "$CUR/mock/sha_pat" ]; then
  f=\$(readlink -f /proc/self/fd/0 2>/dev/null)
  case "\$f" in \$(cat "$CUR/mock/sha_pat")) if [ "\$(cat "$CUR/mock/sha_out")" = REAL ]; then "$REAL_SHA"; else cat "$CUR/mock/sha_out"; fi; exit \$(cat "$CUR/mock/sha_rc" 2>/dev/null || echo 0);; esac
fi
exec "$REAL_SHA" "\$@"
EOF
  chmod +x "$CUR/bin/"* "$CUR/mock/swap.sh"
}
JDOF() { echo "$CH/work/ibb_jobs/${CN}_$CJ"; }
fp_tree() { ( cd "$1" 2>/dev/null && find . -printf '%P %y %s %m\n' | LC_ALL=C sort && find . -type f -exec sha256sum {} + 2>/dev/null | LC_ALL=C sort ) | sha256sum | cut -c1-64; }
wt_fp() { echo "$(git -C "$CH/work/wt_gbsep" rev-parse HEAD) $(git -C "$CH/work/wt_gbsep" status --porcelain | sha256sum | cut -c1-16) $(cat "$CH/work/wt_gbsep/kb/README_fake.md" | sha256sum | cut -c1-16)"; }
main_fp() { echo "$(git -C "$CH/work/Yonghoon-DEM-DFT" rev-parse HEAD) $(git -C "$CH/work/Yonghoon-DEM-DFT" status --porcelain | sha256sum | cut -c1-16)"; }
origin_refs() { git --git-dir="$CUR/origin.git" for-each-ref --format='%(refname) %(objectname)' | LC_ALL=C sort; }
cnt() { if [ -f "$1" ]; then wc -l < "$1"; else echo 0; fi; }
snap() { JD_FP=$(fp_tree "$(JDOF)"); WT_FP=$(wt_fp); MAIN_FP=$(main_fp); ORG_FP=$(fp_tree "$CUR/origin.git"); ORG_REFS=$(origin_refs); PUSH0=$(cnt "$CUR/mock/pushlog"); RECV0=$(cnt "$CUR/mock/received"); }
untouched() {
  [ "$(fp_tree "$(JDOF)")" = "$JD_FP" ] || { echo "      잡 폴더가 바뀌었다"; return 1; }
  [ "$(wt_fp)" = "$WT_FP" ] || { echo "      wt_gbsep 이 바뀌었다"; return 1; }
  [ -n "${SKIP_MAIN_FP:-}" ] || [ "$(main_fp)" = "$MAIN_FP" ] || { echo "      메인 작업 폴더가 바뀌었다"; return 1; }
}
run_block() {
  local b=${1:-$BLOCK}
  b=${b/"$NJ0"/"N=$CN; J=$CJ"}
  snap
  ( cd "$CH" && env -i HOME="$CH$HSUF" USER=$TUSER PATH="$CUR/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 \
      GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 ${XENV[@]+"${XENV[@]}"} bash --norc --noprofile -c "$b" ) > "$CUR/out.txt" 2>&1
}
has() { grep -aqF -- "$1" "$CUR/out.txt"; }
no_guard_info() { ! has "⚠ ${GDF}" && grep -aq "^  ⚠ 서식 목록 [0-9]* 줄 (파일 [0-9]* 개 · 가드 0 · " "$CUR/out.txt" || { echo "      가드 정보 줄이 있다 (오탐)"; return 1; }; }   # 12-21 GT — 가드 오탐 막기 칸 (c26 · c35)
last_stage() { [ "$(grep -a '^== ' "$CUR/out.txt" | tail -1 | cut -c1-6)" = "== $1" ]; }
origin_sha() { git --git-dir="$CUR/origin.git" rev-parse "refs/heads/$BR"; }
origin_unchanged() { [ "$(origin_sha)" = "${CASE_BASE:-$BASE_SHA}" ]; }
remote_same() { [ "$(fp_tree "$CUR/origin.git")" = "$ORG_FP" ] || { echo "      원격 (origin.git) 바이트가 바뀌었다"; return 1; }; }   # 12-17 GN P1-1 — 멈춤은 원격을 바꾸기 전
sref_list() { git -C "$CH/work/Yonghoon-DEM-DFT" for-each-ref --format='%(refname) %(objectname)' refs/gbfetch/; }
no_sref() { [ -n "${REF_LEFT:-}" ] || [ -z "$(sref_list)" ] || { echo "      이 세션 ref 가 남았다: $(sref_list | tr '\n' ' ')"; return 1; }; }   # 12-17 GN P2-2 (REF_LEFT=1 = 남는 것이 맞는 칸)
no_push() { [ "$(cnt "$CUR/mock/pushlog")" = "$PUSH0" ] && [ "$(cnt "$CUR/mock/received")" = "$RECV0" ] || { echo "      push 를 했다 (git push $(cnt "$CUR/mock/pushlog") · 받음 $(cnt "$CUR/mock/received") — 회수 블록은 push 를 안 한다)"; return 1; }; }   # 12-21 GT
cref_list() { git -C "$CH/work/Yonghoon-DEM-DFT" for-each-ref --format='%(refname) %(objectname)' refs/gbrlx/; }
no_cref() { [ -n "${CREF_LEFT:-}" ] || [ -z "$(cref_list)" ] || { echo "      로컬 회수 ref 가 남았다: $(cref_list | tr '\n' ' ')"; return 1; }; }
stopped_at() { has "⛔ 멈췄다" && has "$2" && origin_unchanged && remote_same && no_sref && no_push && no_cref && last_stage "$1" && ! has "✅ 회수 커밋 끝" && ! has "✅ 회수 push 끝" && untouched; }
dgst() { sed -n 's/^  push 블록 셋째 줄: N=[^;]*; J=[^;]*; D=\([0-9a-f]\{64\}\)$/\1/p' "$CUR/out.txt" | tail -1; }
listed() { grep -a '^    파일:줄 ' "$CUR/out.txt" | grep -qF -- " $1"; }   # 서식 목록 줄에 ' $1' 로 시작하는 칸이 있나 (12-21 GT · 검사본 상한 칸은 빈칸이 든다)
collected_ok() {  # 회수 블록 끝 (12-21 GT — push 안 함): '✅ 회수 커밋 끝' · push 시도 0 · 원격 그대로 · 이 세션 ref 0 · 로컬 회수 ref = 커밋 하나 · 임시 worktree 지움 · 내용 지문 = ls-tree sha256 · 서식 목록 줄 · 손대지 않음
  local M=$CH/work/Yonghoon-DEM-DFT DL=$RAWP/${CN}_$CJ c d
  has "✅ 회수 커밋 끝 (push 안 함" || { echo "      '✅ 회수 커밋 끝' 줄 없음"; return 1; }
  no_push && origin_unchanged && remote_same && no_sref || return 1
  c=$(git -C "$M" rev-parse --verify -q "refs/gbrlx/collect/${CN}_$CJ^{commit}") && [ "$(cref_list | wc -l)" = 1 ] || { echo "      로컬 회수 ref 가 하나가 아니다: $(cref_list | tr '\n' ' ')"; return 1; }
  d=$(git -C "$M" ls-tree -r --full-tree "$c" -- "$DL" | sha256sum | cut -c1-64)
  [ -n "$(dgst)" ] && [ "$(dgst)" = "$d" ] && has "  커밋 $c · 로컬 ref refs/gbrlx/collect/${CN}_$CJ" || { echo "      내용 지문 · 커밋 줄이 다르다 (찍은 $(dgst) · ls-tree $d)"; return 1; }
  [ "$(git -C "$M" rev-parse "$c^")" = "${CASE_BASE:-$BASE_SHA}" ] || { echo "      로컬 회수 커밋의 부모 ≠ 받은 판"; return 1; }
  [ ! -e "$CH/work/wt_fetch$CJ" ] && ! git -C "$M" worktree list | grep -q "wt_fetch$CJ" || { echo "      임시 worktree 남음"; return 1; }
  has "  서식 목록 비었음 — " || has "  ⚠ 서식 목록 " || { echo "      서식 목록 줄 없음"; return 1; }
  untouched
}
collected_listed() { collected_ok && listed "$1" || { echo "      서식 목록에 '$1' 없음"; return 1; }; }
info_listed() { collected_ok && has "⚠ $1" && listed "$2" || { echo "      '⚠ $1' 줄 · 서식 목록 '$2' 칸 없음"; return 1; }; }
run_push() {  # $1 = push 블록 (빈칸 = 문서 원문 · 변이 MPB) · $2 = D (빈칸 = 회수 블록 ⑦ 이 찍은 값) — 같은 가짜 홈 · 셸 (PPRE = 부른 셸 머리) → pout.txt
  local b=${1:-${MPB:-$PBLOCK}} d=${2:-$(dgst)}
  b=${b/"$NJD0"/"N=$CN; J=$CJ; D=$d"}
  ( cd "$CH" && env -i HOME="$CH$HSUF" USER=$TUSER PATH="$CUR/bin:/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 \
      GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 ${XENV[@]+"${XENV[@]}"} bash --norc --noprofile -c "${PPRE:-}$b" ) > "$CUR/pout.txt" 2>&1
}
phas() { grep -aqF -- "$1" "$CUR/pout.txt"; }
pushed_ok() {  # $1 = 결속 수 (영수증 + 사후 검사) · $2 = 가린 회수 증명 줄 수 (빈칸 = 결속 수 · 12-21 GT V1 — 안 바뀐 출력은 줄 없음) — 양성 공통: 회수 블록 (push 없음) → push 블록 → 원격 대조
  local V=$CUR/verify DST=$RAWP/${CN}_$CJ JD want_files nb=$1 np=${2:-$1} x rec out raw red   # rec · out · raw · red 는 아래 while read 가 쓴다 (전역이면 변이 셈 red 를 덮는다)
  JD=$(JDOF)
  [ -n "${PSKIPC:-}" ] || collected_ok || return 1
  run_push
  [ "$(cnt "$CUR/mock/pushlog")" = $((PUSH0 + 1)) ] && [ "$(cnt "$CUR/mock/received")" = $((RECV0 + 1)) ] || { echo "      push 가 한 번이 아니다 (git push $(cnt "$CUR/mock/pushlog") · 받음 $(cnt "$CUR/mock/received"))"; tail -4 "$CUR/pout.txt"; return 1; }
  phas "✅ 회수 push 끝" || { echo "      push 블록 '✅ 회수 push 끝' 줄 없음"; tail -4 "$CUR/pout.txt"; return 1; }
  [ -z "$(cref_list)" ] || { echo "      push 뒤 로컬 회수 ref 가 남았다"; return 1; }
  [ "$(git --git-dir="$CUR/origin.git" ls-tree -r --full-tree "refs/heads/$BR" -- "$DST" | sha256sum | cut -c1-64)" = "$(dgst)" ] || { echo "      push 된 회수 폴더 내용 지문 ≠ 회수 블록이 찍은 D"; return 1; }
  [ "$(origin_sha)" != "$BASE_SHA" ] || { echo "      push 안 됨"; return 1; }
  [ "$(origin_refs | grep -v "^refs/heads/$BR ")" = "$(grep -v "^refs/heads/$BR " <<< "$ORG_REFS")" ] \
    || { echo "      원격 ref 가 대상 가지 말고도 바뀌었다 (12-17 GN P2-1): $(origin_refs | grep -v "^refs/heads/$BR " | tr '\n' ' ')"; return 1; }
  rm -rf "$V"; git clone -q -b "$BR" "$CUR/origin.git" "$V" || return 1
  [ -z "$(git -C "$V" diff --name-status "${PBASE:-$BASE_SHA}" HEAD | awk -v d="$DST/" '!($1 == "A" && index($2, d) == 1)')" ] && [ "$(git -C "$V" rev-parse HEAD^)" = "${PBASE:-$BASE_SHA}" ] || { echo "      회수 폴더 밖 변경 · 부모 ≠ origin 끝"; return 1; }
  [ -f "$V/kb/README_fake.md" ] && [ -f "$V/litdb/figures/x/fig.png" ] && [ -f "$V/$INP/111_0.45/SHA256SUMS" ] || { echo "      다른 파일이 지워졌다"; return 1; }
  ( cd "$V/$DST" && sha256sum -c --quiet RAW_SHA256SUMS && sha256sum -c --quiet SHA256SUMS ) || { echo "      RAW_SHA256SUMS · SHA256SUMS 실패"; return 1; }
  [ "$(git -C "$V" log -1 --format='%an <%ae>|%cn <%ce>')" = "ibb <ibb@localhost>|ibb <ibb@localhost>" ] || { echo "      커밋 작성자 · 커미터 ≠ ibb: $(git -C "$V" log -1 --format='%an <%ae>|%cn <%ce>')"; return 1; }
  ! grep -rqF -e SWAPPED_MARKER -e "! swapped" "$V/$DST" && ! grep -qx -e swapped -e 'RC=7 WALL_S=1' "$V/$DST/done.txt" || { echo "      회수본에 바꿔치기 글이 있다 (스냅숏이 아니다)"; return 1; }
  want_files=$( { cd "$JD" && find . -maxdepth 1 -type f ! -name '*.EXIT' -printf '%f\n'; echo "collect_$CJ.txt"; echo RAW_SHA256SUMS
                  [ -e "$CUR/mock/sacct_fail" ] || echo "sacct_$CJ.txt"; [ "$np" -gt 0 ] && echo redaction_proof.txt; } | LC_ALL=C sort | tr '\n' ' ')
  [ "$(cd "$V/$DST" && ls -A | LC_ALL=C sort | tr '\n' ' ')" = "$want_files" ] || { echo "      파일 목록 다름: $(cd "$V/$DST" && ls -A | LC_ALL=C sort | tr '\n' ' ') ≠ $want_files"; return 1; }
  ! grep -rqF -e "$CH" -e "$CHP" "$V/$DST" && { [ -n "${ALLOW_T:-}" ] || ! grep -rqF -e "$T" "$V/$DST"; } || { echo "      홈 · 실제 경로 · 임시 경로 남음"; return 1; }
  ! grep -rqwF "$TUSER" "$V/$DST" || { echo "      계정 남음"; return 1; }
  for x in "$V/$DST"/*.out; do
    [ -z "$(awk 'p { if ($1 !~ /^~\/work\/ibb_jobs\/[^\/]+\/pseudo_local\/[^\/]+$/) print FILENAME; p = 0 } /PseudoPot\. #.*read from file:/ { p = 1 }' "$x")" ] || { echo "      PP 줄 가림 꼴 다름 ($x)"; return 1; }
  done
  local po=03_gb_relax.out; [ "$CN" = gbrlx010r1 ] && po=02_open_relax_r1.out   # r1 = 단계 하나 (12-17 GM P3)
  ! grep -q "PseudoPot" "$JD/$po" || grep -q "^     ~/work/ibb_jobs/${CN}_$CJ/pseudo_local/cl_pbe_v1.4.uspp.F.UPF$" "$V/$DST/$po" || { echo "      PP 줄이 ~/work/ibb_jobs/${CN}_$CJ/pseudo_local 이 아니다"; return 1; }   # v02 = PP 전에 죽은 꼴 (PP 줄 없음)
  python3 -B "$REPO/tools/wad/gb_relax_parent_proofs.py" redaction --dir "$V/$DST" > "$CUR/redaction.txt" 2>&1; local rrc=$? nrc
  nrc=$(cd "$V/$DST" && ls -A | grep -cE '\.(receipt|postcheck)$')   # 볼 영수증 · 사후 검사 0 개면 끝 코드 3 (판정 아님 · 2026-12-16 리뷰 GL R10)
  if [ "$nrc" = 0 ]; then [ "$rrc" = 3 ] || { echo "      판독 (redaction --dir) — 볼 영수증 0 개인데 끝 코드 $rrc ≠ 3"; cat "$CUR/redaction.txt"; return 1; }
  else [ "$rrc" = 0 ] || { echo "      판독 (redaction --dir) 이 거부 (끝 코드 $rrc)"; cat "$CUR/redaction.txt"; return 1; }; fi
  [ "$(grep -c ': 가림 증명$' "$CUR/redaction.txt")" = "$np" ] && [ "$(grep -c ': 직접 일치$' "$CUR/redaction.txt")" = $((nrc - np)) ] || { echo "      가림 증명 수 ≠ $np 또는 직접 일치 ≠ $((nrc - np))"; cat "$CUR/redaction.txt"; return 1; }
  [ "$(git --git-dir="$CUR/origin.git" log -1 --format=%s "refs/heads/$BR")" = "DEM 03 stage 2: $CJ $CN job folder raw (RC=$(sed -n 's/^RC=\([0-9]*\) .*/\1/p' "$V/$DST/done.txt"), home path redacted, redaction proof $np)" ] || { echo "      커밋 메시지 다름"; return 1; }
  if [ "$np" -gt 0 ]; then
    [ "$(sed -n 1p "$V/$DST/redaction_proof.txt")" = "SCHEMA=gb_relax redaction-proof v1" ] && [ "$(sed -n 2p "$V/$DST/redaction_proof.txt")" = "JOB=$CJ $CN" ] \
      && [ "$(grep -c '^BOUND ' "$V/$DST/redaction_proof.txt")" = "$np" ] || { echo "      증명 머리 · 줄 수 다름"; return 1; }
    while read -r _ rec _ out raw red; do   # raw = 실행기가 적은 OUT_SHA256 · red = 회수 .out · raw = 원 잡 폴더 .out
      [ "${raw#raw=}" = "$(sed -n 's/^OUT_SHA256=//p' "$V/$DST/$rec")" ] && [ "${raw#raw=}" = "$(sha256sum < "$JD/$out" | cut -c1-64)" ] \
        && [ "${red#red=}" = "$(sha256sum < "$V/$DST/$out" | cut -c1-64)" ] && [ "${raw#raw=}" != "${red#red=}" ] || { echo "      증명 줄 값 다름 ($rec)"; return 1; }
    done < <(grep '^BOUND ' "$V/$DST/redaction_proof.txt")
  fi
  grep -qx "BOUND=$nb (영수증 $(ls "$JD"/*.receipt 2>/dev/null | wc -l) · 사후 검사 $(ls "$JD"/*.postcheck 2>/dev/null | wc -l) · 가리기 전 결속 확인 · redaction_proof.txt $np 줄 = 가림이 바꾼 출력 · 안 바뀐 출력은 OUT_SHA256 직접 일치)" "$V/$DST/collect_$CJ.txt" \
    || { echo "      collect BOUND 줄 다름"; return 1; }
  [ ! -e "$CH/work/wt_fetch$CJ" ] && ! git -C "$CH/work/Yonghoon-DEM-DFT" worktree list | grep -q "wt_fetch$CJ" || { echo "      임시 worktree 남음"; return 1; }
  untouched
}

c01_fmt() { local e; e=$(grep -a '^    파일:줄 ' "$CUR/out.txt" | tr ' ' '\n' | grep -E '^[^ ]+:[0-9]+$|\(' | grep -vE '^(chain\.log|node\.txt|r0_gate\.txt):[0-9]+$')
  [ -z "$e" ] || { echo "      실행기 한글 기록 밖 칸: $(echo $e | cut -c1-200)"; return 1; }; }
c01() { mk_case c01 gbrlx111 510111; run_block "${1:-}"
  chk "c01 서식 목록 (GT) — QE 출력 · 입력 · 영수증 · 봉인 입력 (manifest.json · R0.txt) · collect · sacct · 증명 칸 없음 (뜨는 것은 실행기 한글 기록 chain.log · node.txt · r0_gate.txt 뿐)" c01_fmt
  chk "c01 양성 (111 · 영수증 4 · 다 수렴): 회수 블록 push 0 · push 블록 push 1 · 회수 폴더만 · 가린 회수 증명 4 줄 · 판독 4/4 가림 증명 · 누출 0 · 손대지 않음" pushed_ok 4
  chk "c01 collect — DONE RC=0 · STOPPED 없음 · 봉인 42f4aa1e · PP_LOCAL=bad (가짜 UPF) · 뺀 것 pseudo_local(d)" bash -c '
    c="$1/verify/$2/collect_510111.txt"; grep -qx "DONE=RC=0 WALL_S=[0-9]*" "$c" && grep -qx "STOPPED=없음" "$c" && grep -q "^SEAL=SHA256SUMS sha256 42f4aa1e" "$c" &&
    grep -q "^PP_LOCAL=bad " "$c" && grep -qx "SKIPPED=pseudo_local(d) " "$c" && grep -q "^510111|gbrlx111|COMPLETED|0:0|" "$1/verify/$2/sacct_510111.txt"' _ "$CUR" "$RAWP/gbrlx111_510111"; }
c02() { mk_case c02 gbrlx110 510110; run_block "${1:-}"
  chk "c02 양성 (110 · 04 실패 · 영수증 3 + 사후 검사 1 · STOPPED): push · 증명 4 줄 · 판독 4/4" pushed_ok 4
  chk "c02 collect DONE RC=4 · STOPPED 줄 · 증명에 04_open_relax.postcheck · 뺀 것에 tmp_04_open_relax(d)" bash -c '
    c="$1/verify/$2/collect_510110.txt"; grep -qx "DONE=RC=4 WALL_S=[0-9]*" "$c" && grep -q "^STOPPED=STOP 04_open_relax rc=4 (" "$c" &&
    grep -q "^BOUND 04_open_relax.postcheck OUT_SHA256 04_open_relax.out raw=" "$1/verify/$2/redaction_proof.txt" && grep -qx "SKIPPED=pseudo_local(d) tmp_04_open_relax(d) " "$c" &&
    grep -q "STOPPED STOP 04_open_relax rc=4" "$1/out.txt"' _ "$CUR" "$RAWP/gbrlx110_510110"; }
c03() { mk_case c03 gbrlx111 510111; local H=$CH JD; JD=$(JDOF)
  : > "$JD/04_open_relax.EXIT"; mkdir -p "$JD/exit_stop.lock"; echo "TAINTED 04_open_relax — 시험 (오염 표지 꼴)" > "$JD/04_open_relax.tainted"
  echo "[2026-12-17 12:00:00] 재개 거부 (rc=3 · 기존 done/STOP 보존): STOP: 시험 $H/work/ibb_jobs/x" > "$JD/resume_refused.log"; touch "$CUR/mock/sacct_fail"
  echo "# dirty" >> "$H/work/wt_gbsep/kb/README_fake.md"
  run_block "${1:-}"
  chk "c03 양성 (남은 EXIT · lock · 오염 표지 · 재개 거부 기록 · sacct 실패 · wt_gbsep 더러움) — 회수 (남은 wt_fetch worktree 는 12-16 부터 멈춤 = n30)" pushed_ok 4
  chk "c03 경고 줄 (오염 · EXIT · 재개 거부 끝 줄 가림 · sacct) · collect TAINTED · SKIPPED" bash -c '
    grep -q "⚠ 오염 표지" "$1/out.txt" && grep -q "⚠ 남은 EXIT 파일: 04_open_relax.EXIT" "$1/out.txt" && grep -q "⚠ 재개 거부 기록 (resume_refused.log) — 끝 줄: .*STOP: 시험 ~/work/ibb_jobs/x$" "$1/out.txt" &&
    grep -q "⚠ sacct 못 읽음" "$1/out.txt" && c="$1/verify/$2/collect_510111.txt" && grep -qx "TAINTED=04_open_relax.tainted " "$c" &&
    grep -qx "SKIPPED=04_open_relax.EXIT(f) exit_stop.lock(d) pseudo_local(d) " "$c" && grep -qx "EXIT_LEFT=04_open_relax.EXIT " "$c"' _ "$CUR" "$RAWP/gbrlx111_510111"; }
c04() { mk_case c04 gbrlx111 510112 sym; run_block "${1:-}"
  chk "c04 양성 (HOME 이 심볼릭 링크 · PP 줄에 실제 경로) — 실제 경로도 ~ 로 · 증명 4 줄 · 판독 4/4" pushed_ok 4; }
c05() { mk_case c05 gbrlx111 510111; local JD; JD=$(JDOF); rm -f "$JD"/*.receipt; run_block "${1:-}"
  chk "c05 양성 (영수증 · 사후 검사 0 — 증명 파일 안 씀 · BOUND=0)" pushed_ok 0
  chk "c05 증명 파일 없음 · 화면 '결속 0 개'" bash -c '[ ! -e "$1/verify/$2/redaction_proof.txt" ] && grep -q "결속 0 개" "$1/out.txt"' _ "$CUR" "$RAWP/gbrlx111_510111"; }
c06() { mk_case c06 gbrlx110 510114 sym; run_block "${1:-}"
  chk "c06 양성 (HOME 링크 · 실제 경로가 논리 경로 글자를 품음 · 110 실패 · 영수증 3 + 사후 검사 1 · PP 줄 = 실제 경로 · exit_stop.log = 논리 경로) — 둘 다 ~ 로 · 증명 4 줄 · 판독 4/4" pushed_ok 4
  chk "c06 회수 exit_stop.log 두 줄 다 '~/work/ibb_jobs/gbrlx110_510114' (논리 경로 가림) · 04 .out PP 줄 '~/work/ibb_jobs/…/pseudo_local' (실제 경로 가림) · 'data' 조각 없음" bash -c '
    d="$1/verify/$2"; [ "$(grep -c "~/work/ibb_jobs/gbrlx110_510114" "$d/exit_stop.log")" = 2 ] &&
    grep -qx "     ~/work/ibb_jobs/gbrlx110_510114/pseudo_local/s_pbe_v1.4.uspp.F.UPF" "$d/04_open_relax.out" && ! grep -rqF "data~" "$d" &&
    grep -q "^BOUND 04_open_relax.postcheck OUT_SHA256 04_open_relax.out raw=" "$d/redaction_proof.txt"' _ "$CUR" "$RAWP/gbrlx110_510114"; }

# ── 12-16 리뷰 GL 양성 (R1 스냅숏 · R3 별칭 가림 · git 신원) ──
c07() { mk_case c07 gbrlx111 510111; touch "$CUR/mock/swap_on_fetch" "$CUR/mock/swap_back"; run_block "${1:-}"
  chk "c07 양성 (R1 · fetch 때 잡 폴더 .out · .in · done.txt 를 바꿨다가 sacct 때 되돌림) — 스냅숏대로 회수 · 증명 raw = 영수증 · red = 회수 .out · 바꾼 글 없음" pushed_ok 4
  chk "c07 바꿔치기가 정말 일어났다 (원본 보관 셋)" test "$(ls "$CUR/mock/orig" 2>/dev/null | wc -l)" = 3; }
c08() { mk_case c08 gbrlx111 510111; touch "$CUR/mock/swap_on_redact" "$CUR/mock/swap_back"; run_block "${1:-}"
  chk "c08 양성 (R1 · 가림 직후 잡 폴더 .out · .in · done.txt 를 바꿨다가 sacct 때 되돌림 — 봉인 · done · 결속이 다 그 사이) — 스냅숏대로 회수" pushed_ok 4
  chk "c08 바꿔치기가 정말 일어났다 (원본 보관 셋)" test "$(ls "$CUR/mock/orig" 2>/dev/null | wc -l)" = 3; }
c09() { mk_case c09 gbrlx111 510111 hash; run_block "${1:-}"
  chk "c09 양성 (R3 · HOME 에 '#' — 전 판 sed 구분자) — 회수 · PP 줄 ~/work/ibb_jobs/…" pushed_ok 4; }
c10() { mk_case c10 gbrlx111 510112 sym; HSUF=/; : > "$CUR/mock/pwhome"   # passwd 홈 칸이 빔 (getent 가 홈을 못 줌) — 끝 '/' 를 passwd 홈이 덮지 못하게
  printf '%s\n' "note $PHY/scratch/run1" "note $T/symhome/scratch/run2" >> "$(JDOF)/03_gb_relax.err"; run_block "${1:-}"
  chk "c10 양성 (R3 · HOME 끝에 '/' · 링크 집 · passwd 홈 모름 · ~/work 밖 경로 (실제 · 논리)) — 회수 · PP 줄 ~/work/ibb_jobs/… ('~work' 아님)" pushed_ok 4
  chk "c10 회수본에 '~work' · '~scratch' 없음 · .err 두 줄 'note ~/scratch/run1' · 'note ~/scratch/run2'" bash -c '! grep -rqF -e "~work" -e "~scratch" "$1/verify/$2" &&
    grep -qx "note ~/scratch/run1" "$1/verify/$2/03_gb_relax.err" && grep -qx "note ~/scratch/run2" "$1/verify/$2/03_gb_relax.err"' _ "$CUR" "$RAWP/gbrlx111_510112"; }
c11() { mk_case c11 gbrlx111 510111 wlink; run_block "${1:-}"
  chk "c11 양성 (R3 · ~/work 가 <계정>_work 로 가는 링크 · PP 줄 = 그 실제 경로) — 회수 · 누출 0" pushed_ok 4
  chk "c11 ~/work 아래 잡 폴더 밖 실제 경로도 ~/work 로 (.err 줄)" bash -c 'grep -qx "cp ~/work/pseudo/cl_pbe_v1.4.uspp.F.UPF (~/work 아래 · 잡 폴더 밖 실제 경로)" "$1/verify/$2/03_gb_relax.err"' _ "$CUR" "$RAWP/gbrlx111_510111"; }
c12() { mk_case c12 gbrlx111 510111 hops; run_block "${1:-}"
  chk "c12 양성 (R3 · 링크 세 단 HOME · exit_stop.log 에 논리 · 중간 경로) — 회수 · 누출 0" pushed_ok 4
  chk "c12 exit_stop.log 두 줄 다 ~/work/ibb_jobs/gbrlx111_510111 (중간 경로도 가림)" bash -c '[ "$(grep -c "~/work/ibb_jobs/gbrlx111_510111" "$1/verify/$2/exit_stop.log")" = 2 ]' _ "$CUR" "$RAWP/gbrlx111_510111"; }
c13() { mk_case c13 gbrlx111 510111; echo "$T/pwhome" > "$CUR/mock/pwhome"; echo "note $T/pwhome/scratch/run1" >> "$(JDOF)/03_gb_relax.err"; run_block "${1:-}"
  chk "c13 양성 (R3 · passwd 홈이 HOME 과 다르고 기록에 그 경로) — 회수 · 그 경로도 ~ 로" pushed_ok 4
  chk "c13 .err 줄 'note ~/scratch/run1'" bash -c 'grep -qx "note ~/scratch/run1" "$1/verify/$2/03_gb_relax.err"' _ "$CUR" "$RAWP/gbrlx111_510111"; }
c14() { mk_case c14 gbrlx111 510111
  printf '[user]\n\tname = Real Person\n\temail = real@example.org\n[author]\n\tname = Real Author\n\temail = author@example.org\n[committer]\n\tname = Real Committer\n\temail = committer@example.org\n' > "$CUR/gitconfig"
  XENV=(GIT_CONFIG_GLOBAL="$CUR/gitconfig" GIT_AUTHOR_NAME="Real Person" GIT_AUTHOR_EMAIL=real@example.org GIT_COMMITTER_NAME="Real Person" GIT_COMMITTER_EMAIL=real@example.org); run_block "${1:-}"
  chk "c14 양성 (R3 · 셸에 GIT_AUTHOR_* · GIT_COMMITTER_* · git 설정 user.* · author.* · committer.*) — 커밋 작성자 · 커미터 = ibb" pushed_ok 4; }
c15() { mk_case c15 gbrlx111 510111 dotdot; run_block "${1:-}"
  chk "c15 양성 (R3 · HOME 링크 대상에 '..' — 링크를 글자로 풀면 틀리고 realpath 만 맞는 꼴) — 회수 · 누출 0" pushed_ok 4; }
c16() { mk_case c16 gbrlx111 510111 rundir; run_block "${1:-}"
  chk "c16 양성 (R3 · 잡 폴더가 집 아래 runs/ · ~/work/ibb_jobs/<잡> 은 링크 (실행기 RUN_DIR 꼴)) — PP 줄 ~/work/ibb_jobs/… (잡 폴더 별칭이 홈 별칭보다 먼저)" pushed_ok 4; }

neg() {  # $1 칸 · $2 이름 · $3 번호 · $4 단계 · $5 ⛔ 문구 조각 · $6 설명 · 나머지 = 손댈 명령
  local id=$1 nm=$2 jb=$3 st=$4 frag=$5 msg=$6; shift 6
  mk_case "$id" "$nm" "$jb"; "$@"; run_block "${MB:-}"
  chk "$id 음성 ($msg) — $st 에서 '$frag' 로 멈춤 · push 안 함 · 손대지 않음" stopped_at "$st" "$frag"; }
n01() { MB=${1:-} neg n01 gbrlx999 510111 "①" "은 이 블록 대상이 아니다" "이름이 셋 밖" true; }
n02() { MB=${1:-} neg n02 gbrlx111 FILL_JOBID "①" "가 숫자가 아니다" "잡 번호 자리표시" true; }
n03() { local b=${1:-$BLOCK}; MB=${b/"EXP=035ad11242b22c899ec6e319ca334e3b6ede6a2359d1aa3ff492663605aa0835;;"/"EXP=FILL_AFTER_PREPARE_RERUN;;"} \
  neg n03 gbrlx010r1 510113 "①" "봉인 sha256 이 아직 자리표시다" "gbrlx010r1 봉인 칸을 자리표시로 되돌림 (12-17 GM P3 전 꼴 · 잡 폴더는 있다)" true; }
n04() { MB=${1:-} neg n04 gbrlx111 510111 "①" "이 아직 큐에 있다" "잡이 큐에 있음" eval 'printf "510110\n510111\n" > "$CUR/mock/queue"'; }
n05() { MB=${1:-} neg n05 gbrlx111 510111 "①" "squeue 조회 실패" "squeue 실패" eval 'echo 1 > "$CUR/mock/sq_rc"'; }
n06() { MB=${1:-} neg n06 gbrlx111 510111 "①" "잡 폴더 없음" "잡 폴더 없음" eval 'chmod -R u+w "$(JDOF)"; rm -rf "$(JDOF)"'; }
n07() { MB=${1:-} neg n07 gbrlx111 510111 "①" "done.txt 없음" "done.txt 없음" eval 'rm -f "$(JDOF)/done.txt"'; }
n08() { MB=${1:-} neg n08 gbrlx111 510111 "①" "'RC=N WALL_S=S' 한 줄이 아니다" "done.txt 두 줄" eval 'echo junk >> "$(JDOF)/done.txt"'; }
n09() { MB=${1:-} neg n09 gbrlx111 510111 "①" "done RC=0 인데 STOPPED.txt 가 있다" "RC=0 인데 STOPPED" eval 'echo "STOP 04_open_relax rc=4 (x)" > "$(JDOF)/STOPPED.txt"'; }
n10() { MB=${1:-} neg n10 gbrlx110 510110 "①" "인데 STOPPED.txt 가 'STOP …' 한 줄이 아니다" "RC=4 인데 STOPPED 없음" eval 'rm -f "$(JDOF)/STOPPED.txt"'; }
n11() { MB=${1:-} neg n11 gbrlx110 510110 "①" "인데 STOPPED.txt 가 'STOP …' 한 줄이 아니다" "STOPPED 두 줄" eval 'echo "STOP again" >> "$(JDOF)/STOPPED.txt"'; }
n12() { MB=${1:-} neg n12 gbrlx110 510110 "①" "인데 STOPPED.txt 가 'STOP …' 한 줄이 아니다" "STOPPED 머리가 STOP 아님" eval 'sed -i "s/^STOP/HALT/" "$(JDOF)/STOPPED.txt"'; }
n13() { MB=${1:-} neg n13 gbrlx111 510111 "①" "봉인 (SHA256SUMS) 과 다르다" "봉인 입력 바뀜" eval 'echo "! x" >> "$(JDOF)/03_gb_relax.in"'; }
n14() { MB=${1:-} neg n14 gbrlx111 510111 "①" "SHA256SUMS ≠ gbrlx111 봉인" "다시 봉인한 SHA256SUMS" eval 'J0=$(JDOF); echo "! x" >> "$J0/03_gb_relax.in"; ( cd "$J0" && L=$(awk "{print \$2}" SHA256SUMS) && sha256sum $L > S.n && mv S.n SHA256SUMS )'; }
n15() { MB=${1:-} neg n15 gbrlx111 510111 "①" "PSEUDO_SHA256 없음" "PP 목록 없음" eval 'rm -f "$(JDOF)/PSEUDO_SHA256"'; }
n16() { MB=${1:-} neg n16 gbrlx111 510111 "②" "PP 를 이 잡의 pseudo_local 밖에서 읽은 출력: 03_gb_relax.out" "PP 를 ~/work/pseudo 에서 읽은 출력 (영수증도 손으로 맞춤)" \
  eval 'J0=$(JDOF); sed -i "s#$J0/pseudo_local/#$CH/work/pseudo/#" "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"'; }
n17() { MB=${1:-} neg n17 gbrlx111 510111 "③" "01_rigid_d08p00.receipt 가 가리기 전 잡 폴더 파일과 안 묶인다 (다른 줄: OUT_SHA256 )" "출력이 영수증 뒤에 바뀜" eval 'echo "     tail" >> "$(JDOF)/01_rigid_d08p00.out"'; }
n18() { MB=${1:-} neg n18 gbrlx111 510111 "③" "03_gb_relax.receipt 가 가리기 전 잡 폴더 파일과 안 묶인다 (다른 줄: RUNTIME_SHA256 )" "영수증 RUNTIME 다름" eval 'sed -i "s/^RUNTIME_SHA256=.*/RUNTIME_SHA256=$(printf "%064d" 0)/" "$(JDOF)/03_gb_relax.receipt"'; }
n19() { MB=${1:-} neg n19 gbrlx110 510110 "③" "04_open_relax.postcheck 가 가리기 전 잡 폴더 파일과 안 묶인다 (다른 줄: RC )" "사후 검사 RC ≠ done RC" eval 'echo "RC=5 WALL_S=100" > "$(JDOF)/done.txt"'; }
n20() { MB=${1:-} neg n20 gbrlx111 510111 "③" "02_rigid_d10p00.receipt — 02_rigid_d10p00.in 또는 02_rigid_d10p00.out 이 없다" "영수증의 출력 없음" eval 'rm -f "$(JDOF)/02_rigid_d10p00.out"'; }
n21() { MB=${1:-} neg n21 gbrlx111 510111 "③" "다른 줄: PP_SHA256 )" "PP 목록이 영수증 뒤에 바뀜" eval 'echo "# 시험 줄" >> "$(JDOF)/PSEUDO_SHA256"'; }
n22() { MB=${1:-} neg n22 gbrlx111 510111 "④" "~/work/wt_fetch510111 가 이미 있다 — 지우지 않는다" "~/work/wt_fetch510111 자리에 남의 폴더" eval 'mkdir -p "$CH/work/wt_fetch510111" && echo mine > "$CH/work/wt_fetch510111/notes.txt"'
  chk "n22 남의 폴더 그대로 (notes.txt)" bash -c '[ "$(cat "$1/work/wt_fetch510111/notes.txt" 2>/dev/null)" = mine ]' _ "$CH"; }
n23() { mk_case n23 gbrlx111 510111; local P=$CUR/pre; git clone -q -b "$BR" "$CUR/origin.git" "$P"
  echo "# changed" >> "$P/$INP/111_0.45/SHA256SUMS"; git -C "$P" -c user.name=t -c user.email=t@t commit -qam pre && git -C "$P" push -q origin "$BR"
  CASE_BASE=$(origin_sha); run_block "${1:-}"; chk "n23 음성 (origin 봉인 ≠ 잡 폴더 봉인) — ④ 에서 멈춤 · push 안 함" stopped_at "④" "SHA256SUMS 가 잡 폴더 것과 다르다"; CASE_BASE=""; }
n24() { mk_case n24 gbrlx111 510111; local P=$CUR/pre; git clone -q -b "$BR" "$CUR/origin.git" "$P"
  mkdir -p "$P/$RAWP/gbrlx111_510111"; echo x > "$P/$RAWP/gbrlx111_510111/old.txt"; git -C "$P" add -A && git -C "$P" -c user.name=t -c user.email=t@t commit -qm pre && git -C "$P" push -q origin "$BR"
  CASE_BASE=$(origin_sha); run_block "${1:-}"; chk "n24 음성 (목적 폴더가 origin 에 이미 있음) — ④ 에서 멈춤 · push 안 함" stopped_at "④" "가 origin 에 이미 있다"; CASE_BASE=""; }
n25() { MB=${1:-} neg n25 gbrlx111 510111 "①" "B 를 넘는 파일" "한 파일 60 MiB" eval 'truncate -s 60M "$(JDOF)/03_gb_relax.err"'; }
n26() { MB=${1:-} neg n26 gbrlx111 510111 "⑤" "계정 이름이 남았다 (파일:줄 03_gb_relax.err:" "계정 이름이 든 다른 경로" eval 'echo "scratch /scratch/$TUSER/run1" >> "$(JDOF)/03_gb_relax.err"'; }
n27() { MB=${1:-} neg n27 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "IPv4 주소" eval 'echo "btl_tcp: connect to 192.0.2.10 failed (RFC 5737 문서용 주소)" >> "$(JDOF)/03_gb_relax.err"'; }
n28() { MB=${1:-} neg n28 gbrlx111 510111 "①" "가림이 봉인 · 영수증 파일을 바꿨다: PSEUDO_SHA256" "PP 목록에 홈 경로 (영수증은 맞춤)" \
  eval 'J0=$(JDOF); echo "# $CH/work/pseudo" >> "$J0/PSEUDO_SHA256"; for x in "$J0"/*.receipt; do fixrc "$x"; done'; }
# ── 12-16 리뷰 GL 음성 ──
n29() { mk_case n29 gbrlx111 510111; touch "$CUR/mock/swap_on_fetch"; run_block "${1:-}"
  [ -d "$CUR/mock/orig" ] && cp -p "$CUR/mock/orig/"* "$(JDOF)/"   # 시험이 바꾼 것을 되돌린 뒤 '손대지 않음' 을 본다
  chk "n29 음성 (R1 · fetch 때 잡 폴더 .out · .in · done.txt 를 바꾸고 그대로) — ⑤ 에서 '회수 중에 바뀌었다' 로 멈춤 · push 안 함 · 손대지 않음" \
    stopped_at "⑤" "잡 폴더가 회수 중에 바뀌었다 (스냅숏과 다름: 01_rigid_d08p00.out 03_gb_relax.in done.txt)"; }
n30() { mk_case n30 gbrlx111 510111; local H=$CH
  git -C "$H/work/Yonghoon-DEM-DFT" worktree add -q --detach "$H/work/wt_fetch510111" HEAD && echo junk > "$H/work/wt_fetch510111/junk.txt"
  run_block "${1:-}"
  chk "n30 음성 (R5 · 앞 회가 남긴 이 저장소 worktree ~/work/wt_fetch510111) — ④ 에서 멈춤 · push 안 함 · 손대지 않음" stopped_at "④" "~/work/wt_fetch510111 가 이미 있다 — 지우지 않는다"
  chk "n30 남은 worktree 그대로 (junk.txt · 등록)" bash -c '[ "$(cat "$1/work/wt_fetch510111/junk.txt" 2>/dev/null)" = junk ] && git -C "$1/work/Yonghoon-DEM-DFT" worktree list | grep -q "wt_fetch510111"' _ "$H"; }
n31() { MB=${1:-} neg n31 gbrlx111 510111 "⑤" "홈 경로가 남았다 (파일:줄 03_gb_relax.err:" "R3 · 홈 경로로 시작하는 다른 경로 (<홈>_other — 전 판은 '~_other' 로 바꿔 올렸다)" eval 'echo "cp ${CH}_other/notes.txt" >> "$(JDOF)/03_gb_relax.err"'; }
n32() { MB=${1:-} neg n32 gbrlx111 510111 "⑤" "계정 이름이 남았다 (파일:줄 03_gb_relax.err:" "R3 · <계정>_tmp 경로 ('_' 도 경계 — grep -w 는 못 잡았다)" eval 'echo "scratch /scratch/${TUSER}_tmp/run1" >> "$(JDOF)/03_gb_relax.err"'; }
n33() { MB=${1:-} neg n33 gbrlx111 510111 "⑤" "계정 이름이 남았다 (파일:줄 ${TUSER}_notes.txt(파일 이름))" "R3 · 파일 이름에 계정" eval 'echo x > "$(JDOF)/${TUSER}_notes.txt"'; }
n34() { MB=${1:-} neg n34 gbrlx111 510111 "⑤" "호스트 이름이 남았다 (파일:줄 03_gb_relax.err:" "R3 · 로그인 노드 호스트 이름" eval 'echo "connected to ibbtestlogin port 22" >> "$(JDOF)/03_gb_relax.err"'; }
n35() { MB=${1:-} neg n35 gbrlx111 510111 "⑤" "⛔ 멈췄다 — 마지막" "R3 · 누출 검사가 깨짐 (끝 코드 2 · 아무 말 없음)" eval 'touch "$CUR/mock/check_fail"'; }
n36() { MB=${1:-} neg n36 gbrlx111 510111 "①" "잡 폴더에 회수가 쓰는 이름이 이미 있다: redaction_proof.txt" "잡 폴더에 심은 증명 파일" eval 'echo "SCHEMA=gb_relax redaction-proof v1" > "$(JDOF)/redaction_proof.txt"'; }
n37() { MB=${1:-} neg n37 gbrlx111 510111 "②" "PP 를 이 잡의 pseudo_local 밖에서 읽은 출력: 03_gb_relax.out" "다른 잡 (gbrlx110_510110) 의 pseudo_local (영수증은 맞춤)" \
  eval 'J0=$(JDOF); sed -i "s#$J0/pseudo_local/#$CH/work/ibb_jobs/gbrlx110_510110/pseudo_local/#" "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"'; }
n38() { MB=${1:-} neg n38 gbrlx111 510111 "②" "PP 를 이 잡의 pseudo_local 밖에서 읽은 출력: 03_gb_relax.out" "'PseudoPot.  #' (빈칸 둘) + ~/work/pseudo (영수증은 맞춤)" \
  eval 'J0=$(JDOF); sed -i -e "s|PseudoPot\. #|PseudoPot.  #|" -e "s#$J0/pseudo_local/#$CH/work/pseudo/#" "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"'; }
n39() { MB=${1:-} neg n39 gbrlx111 510111 "①" "잡 폴더를 스냅숏으로 복사하지 못했다" "R1 · 복사 중 한 파일이 링크로 바뀜 (흉내)" eval 'touch "$CUR/mock/cp_link"'; }
n39b() { MB=${1:-} neg n39b gbrlx111 510111 "①" "잡 폴더를 스냅숏으로 복사하지 못했다" "R1 · 복사 실패 코드" eval 'touch "$CUR/mock/cp_fail"'; }
n40() { MB=${1:-} neg n40 gbrlx111 510111 "⑤" "홈 경로가 남았다 (파일:줄 03_gb_relax.err:" "R3 · 홈 경로를 뒤에 품은 다른 경로 (/mirror<홈>/…)" eval 'echo "cp /mirror$CH/x" >> "$(JDOF)/03_gb_relax.err"'; }
n41() { MB=${1:-} neg n41 gbrlx111 510111 "②" "PP 를 이 잡의 pseudo_local 밖에서 읽은 출력: 03_gb_relax.out" "PP 줄 하나의 경로가 빈 줄 뒤 (PseudoPot 수 ≠ 읽은 PP 수)" \
  eval 'J0=$(JDOF); python3 -c "import sys; p=sys.argv[1]; s=open(p).read(); s=s.replace(\"read from file:\n\", \"read from file:\n\n\", 1); open(p, \"w\").write(s)" "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"'; }
n42() { MB=${1:-} neg n42 gbrlx111 510111 "②" "PP 를 이 잡의 pseudo_local 밖에서 읽은 출력: 03_gb_relax.out" "PP 경로 = pseudo_local/.. (폴더)" \
  eval 'J0=$(JDOF); sed -i "0,\#$J0/pseudo_local/cl_pbe_v1.4.uspp.F.UPF#s##$J0/pseudo_local/..#" "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"'; }
n43() { MB=${1:-} neg n43 gbrlx111 510111 "②" "PP 를 이 잡의 pseudo_local 밖에서 읽은 출력: 03_gb_relax.out" "PP 경로 = pseudo_local/sub/<파일> (한 단 더)" \
  eval 'J0=$(JDOF); sed -i "s#$J0/pseudo_local/cl_#$J0/pseudo_local/sub/cl_#" "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"'; }
n44() { MB=${1:-} neg n44 gbrlx111 510111 "④" "~/work/wt_fetch510111 가 이미 있다 — 지우지 않는다" "R5 · wt_fetch 자리에 끊어진 링크" eval 'ln -s "$T/nowhere" "$CH/work/wt_fetch510111"'; }
n45() { MB=${1:-} neg n45 gbrlx111 510111 "⑥" "커밋 작성자 · 커미터가 ibb 가 아니다" "R3 · 커밋 때 다른 작성자가 끼어듦 (가짜 git 이 GIT_AUTHOR_NAME 을 다시 넣음)" eval 'touch "$CUR/mock/id_sneak"'; }
n46() { MB=${1:-} neg n46 gbrlx111 510111 "①" "계정 이름 · 호스트 이름 · python3 중 없는 것이 있다" "R3 · 호스트 이름을 못 얻음 (hostname · uname 실패 — 호스트 이름 누출 검사가 빈 채로 돌면 안 된다)" \
  eval ': > "$CUR/mock/hostname"; printf "#!/bin/bash\nexit 1\n" > "$CUR/bin/uname"; chmod +x "$CUR/bin/uname"'; }
n47() { mk_case n47 gbrlx111 510111 wlink; echo "$WL" > "$CUR/mock/pwhome"; run_block "${1:-}"
  chk "n47 음성 (R3 · passwd 홈 = ~/work 링크 대상 — 한 별칭이 '~' 와 '~/work' 두 자리로 풀림) — ① 에서 멈춤 · push 안 함 · 손대지 않음" stopped_at "①" "홈 경로 별칭 하나가 두 자리로 풀린다"; }
n48() { MB=${1:-} neg n48 gbrlx111 510111 "⑤" "호스트 이름이 남았다 (파일:줄 03_gb_relax.err:" "R3 · 호스트 이름이 FQDN 이고 기록에 짧은 이름" \
  eval 'echo ibbtestlogin.cluster.example > "$CUR/mock/hostname"; echo "connected to ibbtestlogin port 22" >> "$(JDOF)/03_gb_relax.err"'; }

# ── 12-17 리뷰 GM (Codex 한 곳) — P1-1 누출 · P1-2 가리기 전 PP 신원 · P2-a 보낼 커밋 대조 · P2-b 세션 전용 ref · P3 010r1 봉인 · 버전 칸 ──
QV4() { local b=${1:-$BLOCK} o='QE_V = b"7.4.1"' n='QE_V = b"7.4.1.2"'; printf '%s' "${b/"$o"/"$n"}"; }   # 12-17 GP P1-1 — 확인한 빌드 판을 네 토막으로 바꿔 끼운 블록 (예외 길 자체를 시험 · 블록 원문은 7.4.1)
c17() { mk_case c17 gbrlx111 510111; local J0; J0=$(JDOF)
  sed -i 's/Program PWSCF v\.7\.4\.1 starts on/Program PWSCF v.7.4.1.2 starts on/' "$J0/01_rigid_d08p00.out"; fixrc "$J0/01_rigid_d08p00.receipt"; run_block "$(QV4 "${1:-}")"
  chk "c17 양성 (GM P3 · GP P1-1 · 검증한 버전 칸 — 확인한 빌드 판을 네 토막 (7.4.1.2) 으로 바꿔 끼운 블록에서 이 잡 단계 출력 맨 앞 머리 줄 'Program PWSCF v.<그 판> starts on' 은 IPv4 로 안 본다) — 회수 · 증명 4 줄" pushed_ok 4
  chk "c17 회수본 01 .out 머리 줄 = 'Program PWSCF v.7.4.1.2 starts on' (그대로)" bash -c 'grep -q "^     Program PWSCF v\.7\.4\.1\.2 starts on " "$1/verify/$2/01_rigid_d08p00.out"' _ "$CUR" "$RAWP/gbrlx111_510111"; }
c18() { mk_case c18 gbrlx111 510111
  printf '%s\n' "terminate called after throwing an instance of 'std::bad_alloc'" "  integer :: n" "Elapsed 12:34:56 · step 1-02:03:04" "MAC 00:1a:2b:3c:4d:5e" "mpirun (Open MPI) 4.1.6 · cuda 12.4.1" \
    "range 1.2.3 · coordinate -3060.10000000" "build 2026.12.17.1 · id 300.200.100.50" >> "$(JDOF)/03_gb_relax.err"; run_block "${1:-}"
  chk "c18 양성 (GM P1-1 오탐 막기 — C++ 'std::bad_alloc' · Fortran ':: n' · 시각 12:34:56 · MAC · 세 토막 버전 · 좌표 · 날짜 판 · 255 넘는 토막) — 회수 (주소로 안 본다)" pushed_ok 4; }
c19() { mk_case c19 gbrlx111 510111 fakealias; echo "note $T/fa/b/home/scratch/x" >> "$(JDOF)/03_gb_relax.err"; run_block "${1:-}"
  ALLOW_T=1 chk "c19 양성 (GM P1-2 · Codex alias 집 — HOME → base/b/c/../home · c → base/z/sub) — 회수 · 증명 4 줄 (PP 줄 = 실제 집 경로)" pushed_ok 4
  chk "c19 '..' 을 글자로 줄인 다른 폴더 (base/b/home) 는 별칭이 아니다 — 그 글은 ~ 로 안 바뀌고 그대로 (전 판은 '~/scratch/x' 로 바꿨다)" bash -c '
    grep -qxF "note $3/fa/b/home/scratch/x" "$1/verify/$2/03_gb_relax.err" && ! grep -qxF "note ~/scratch/x" "$1/verify/$2/03_gb_relax.err"' _ "$CUR" "$RAWP/gbrlx111_510111" "$T"; }
c20() { mk_case c20 gbrlx111 510111; printf '[core]\n\tautocrlf = input\n' > "$CUR/gitconfig"; XENV=(GIT_CONFIG_GLOBAL="$CUR/gitconfig"); run_block "${1:-}"
  chk "c20 양성 (GM P2-a 대조 — core.autocrlf=input 이어도 CRLF 가 없으면 blob = 가린 사본) — 회수" pushed_ok 4; }
c21() { mk_case c21 gbrlx111 510111; local M=$CH/work/Yonghoon-DEM-DFT
  git -C "$M" checkout -q -b foreign && echo foreign > "$M/kb/foreign.txt" && git -C "$M" add kb/foreign.txt && git -C "$M" -c user.name=t -c user.email=t@t commit -qm "foreign (same seal)" \
    && git -C "$M" rev-parse HEAD > "$CUR/mock/foreign_sha" && git -C "$M" checkout -q "$BR" || { echo "      남의 커밋 준비 실패"; return 1; }
  run_block "${1:-}"
  chk "c21 양성 (GM P2-b · Codex race — 다른 세션이 같은 저장소 FETCH_HEAD 를 같은 봉인의 남의 후손 커밋으로 덮음) — 이 세션 전용 ref 로 받은 판 위에만 커밋 · 남의 커밋 안 올라감" pushed_ok 4
  chk "c21 origin 끝 커밋의 부모 = 원래 origin 끝 (받은 판) · kb/foreign.txt 없음" bash -c '[ "$(git --git-dir="$1/origin.git" rev-parse "refs/heads/$2^")" = "$3" ] && ! git --git-dir="$1/origin.git" cat-file -e "refs/heads/$2:kb/foreign.txt" 2>/dev/null' _ "$CUR" "$BR" "$BASE_SHA"; }
c22() { mk_case c22 gbrlx010r1 510113; run_block "${1:-}"
  chk "c22 양성 (GM P3 · 010r1 — 발급한 010_0.25_r1 (봉인 035ad112…) 을 현행 실행기로 돈 잡 · 문서 블록 그대로) — 회수 · 증명 1 줄 · 판독 1/1" pushed_ok 1; }
c23() { mk_case c23 gbrlx111 510111; touch "$CUR/mock/move_head"; run_block "${1:-}"
  SKIP_MAIN_FP=1 chk "c23 양성 (GM P2-a → GT — push 직전 메인 저장소 HEAD 에 다른 커밋이 붙음 (push 블록은 메인 저장소에서 push)) — 대조한 SHA 만 push · 그 커밋은 안 올라감" pushed_ok 4
  chk "c23 origin 끝 = ibb 커밋 · 'sneaky' 커밋 없음" bash -c '[ "$(git --git-dir="$1/origin.git" log -1 --format=%s "refs/heads/$2")" != sneaky ]' _ "$CUR" "$BR"; }
n49() { MB=${1:-} neg n49 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GM P1-1 · IPv6 축약 (문서용 2001:db8::/32)" eval 'echo "btl_tcp: connect to 2001:db8::cd:33 failed" >> "$(JDOF)/03_gb_relax.err"'; }
n50() { MB=${1:-} neg n50 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GM P1-1 · 대괄호 + 포트 IPv6 (Codex ip6 꼴)" eval 'echo "peer [2001:db8::cd:33]:22 closed" >> "$(JDOF)/03_gb_relax.err"'; }
n51() { MB=${1:-} neg n51 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GM P1-1 · 확장형 대문자 IPv6" eval 'echo "addr 2001:0DB8:0000:0000:0000:0000:00CD:0033" >> "$(JDOF)/03_gb_relax.err"'; }
n52() { MB=${1:-} neg n52 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GM P1-1 · 문장 끝 마침표가 붙은 IPv4 (Codex dot_ip 꼴)" eval 'echo "connect to 192.0.2.91." >> "$(JDOF)/03_gb_relax.err"'; }
n53() { MB=${1:-} neg n53 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 2001:db8:33::ac:123.txt(파일 이름))" "GM P1-1 · 파일 이름에 IPv6 (Codex ip6file 꼴)" eval 'echo hello > "$(JDOF)/2001:db8:33::ac:123.txt"'; }
n54() { MB=${1:-} neg n54 gbrlx111 510111 "⑤" "호스트 이름이 남았다 (파일:줄 03_gb_relax.err:" "GM P1-1 · 대문자 로그인 호스트 이름 (Codex upper 꼴)" eval 'echo "connected to IBBTESTLOGIN port 22" >> "$(JDOF)/03_gb_relax.err"'; }
n55() { MB=${1:-} neg n55 gbrlx111 510111 "⑤" "호스트 이름이 남았다 (파일:줄 03_gb_relax.err:" "GM P1-1 · FQDN 호스트 · 대소문자 섞인 짧은 이름" \
  eval 'echo ibbtestlogin.cluster.example > "$CUR/mock/hostname"; echo "connected to IbbTestLogin port 22" >> "$(JDOF)/03_gb_relax.err"'; }
n56() { MB=${1:-} neg n56 gbrlx111 510111 "⑤" "계정 이름이 남았다 (파일:줄 03_gb_relax.err:" "GM P1-1 · 대문자 계정 이름" eval 'echo "scratch /scratch/IBBTESTUSER/run1" >> "$(JDOF)/03_gb_relax.err"'; }
n57() { MB=${1:-} neg n57 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GM P3 · 네 토막 버전이 검증한 칸 밖 (Codex four_part 꼴 — 일반 검사는 그대로)" eval 'echo "Open MPI v4.1.6.0" >> "$(JDOF)/03_gb_relax.err"'; }
n58() { MB=${1:-} neg n58 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GM P1-1 · 앞에 홑 콜론이 붙은 IPv6 (':2001:db8::5')" eval 'echo "peer :2001:db8::5 down" >> "$(JDOF)/03_gb_relax.err"'; }
n58b() { MB=${1:-} neg n58b gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GM P1-1 · 뒤에 홑 콜론 + 글이 붙은 IPv6 ('2001:db8::7:zz')" eval 'echo "addr 2001:db8::7:zz" >> "$(JDOF)/03_gb_relax.err"'; }
n58c() { MB=${1:-} neg n58c gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GM P1-1 · 영문자 뒤 콜론으로 붙은 IPv6 (ifconfig 'inet6 addr:2001:db8::5/64')" eval 'echo "inet6 addr:2001:db8::5/64 Scope:Global" >> "$(JDOF)/03_gb_relax.err"'; }
n59() { MB=${1:-} neg n59 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GM P3 · 버전 칸 꼴이어도 .out 머리 줄 밖 (.err) 이면 멈춤" eval 'echo "     Program PWSCF v.7.4.1.2 starts on  8Dec2026" >> "$(JDOF)/03_gb_relax.err"'; }
n59b() { MB=${1:-} neg n59b gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 01_rigid_d08p00.out:" "GM P3 · .out 의 머리 줄 밖 네 토막 (영수증 맞춤)" \
  eval 'J0=$(JDOF); echo "     note 10.20.30.40" >> "$J0/01_rigid_d08p00.out"; fixrc "$J0/01_rigid_d08p00.receipt"'; }
n60() { MB=${1:-} neg n60 gbrlx110 510110 "⑤" "IP 주소 꼴이 있다 (파일:줄 04_open_relax.err:" "GM P1-1 · 110 잡에도 IPv6 (Codex targets 110)" eval 'echo "peer [2001:db8::cd:33]:22" >> "$(JDOF)/04_open_relax.err"'; }
n61() { MB=${1:-} neg n61 gbrlx010r1 510113 "⑤" "IP 주소 꼴이 있다 (파일:줄 02_open_relax_r1.err:" "GM P1-1 · 010r1 잡에도 IPv6 (Codex targets 010r1 filled)" eval 'echo "peer [2001:db8::cd:33]:22" >> "$(JDOF)/02_open_relax_r1.err"'; }
n60b() { MB=${1:-} neg n60b gbrlx110 510110 "⑤" "IP 주소 꼴이 있다 (파일:줄 04_open_relax.err:" "GM P1-1 · 110 잡에도 문장 끝 점 IPv4" eval 'echo "connect to 192.0.2.91." >> "$(JDOF)/04_open_relax.err"'; }
n61b() { MB=${1:-} neg n61b gbrlx010r1 510113 "⑤" "IP 주소 꼴이 있다 (파일:줄 02_open_relax_r1.err:" "GM P1-1 · 010r1 잡에도 문장 끝 점 IPv4" eval 'echo "connect to 192.0.2.91." >> "$(JDOF)/02_open_relax_r1.err"'; }
n62() { mk_case n62 gbrlx111 510111 fakealias; local J0 A; J0=$(JDOF); A=$T/fa/b/home/work/ibb_jobs/gbrlx111_510111/pseudo_local
  mkupf "$A"; sed -i "s#$CHP/work/ibb_jobs/gbrlx111_510111/pseudo_local/#$A/#" "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"; run_block "${1:-}"
  chk "n62 음성 (GM P1-2 · Codex fakealias — 다른 실제 폴더 base/b/home 의 같은 이름 잡 pseudo_local 에서 읽은 출력 · 전 판은 가린 뒤 같은 글이 되어 push) — ② 에서 멈춤 · push 안 함 · 손대지 않음" \
    stopped_at "②" "출력: 03_gb_relax.out"; }
n63() { mk_case n63 gbrlx111 510111; local J0 A; J0=$(JDOF); A=$T/pwhome2/work/ibb_jobs/gbrlx111_510111/pseudo_local
  echo "$T/pwhome2" > "$CUR/mock/pwhome"; mkupf "$A"; sed -i "s#$J0/pseudo_local/#$A/#" "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"; run_block "${1:-}"
  chk "n63 음성 (GM P1-2 · Codex passwd_other — passwd 홈 ≠ 실제 홈 · 그 홈의 같은 이름 잡 pseudo_local 에서 읽음 · 가리면 같은 글) — ② 가리기 전 PP 신원에서 멈춤" \
    stopped_at "②" "가리기 전 PP 신원이 이 잡의 pseudo_local · 입력 원소 · PP 목록과 안 맞는 출력: 03_gb_relax.out(Cl 폴더)"; }
n63b() { mk_case n63b gbrlx111 510111; local J0 A; J0=$(JDOF); A=$T/pwhome2/work/ibb_jobs/gbrlx111_510111/pseudo_local
  echo "$T/pwhome2" > "$CUR/mock/pwhome"; mkupf "$A"
  python3 -B - "$J0/03_gb_relax.out" "$J0/pseudo_local/" "$A/" <<'PY'
import sys
p, old, new = sys.argv[1:]
s = open(p).read()
open(p, "w").write(s.replace("PseudoPot. #", "PseudoPot.  #", 1).replace(old, new, 1))   # 첫 블록 (Cl) 만 — 머리 빈칸 둘 · 다른 집 경로
PY
  fixrc "$J0/03_gb_relax.receipt"; run_block "${1:-}"
  chk "n63b 음성 (GM P1-2 · n63 꼴을 Cl 블록 하나만 · 그 머리는 'PseudoPot.  #' (빈칸 둘)) — ② 가리기 전 PP 신원에서 멈춤" stopped_at "②" "안 맞는 출력: 03_gb_relax.out(Cl 폴더)"; }
n64() { MB=${1:-} neg n64 gbrlx111 510111 "②" "안 맞는 출력: 03_gb_relax.out(S 파일)" "GM P1-2 · S 블록이 Cl 파일을 읽은 출력 (폴더는 맞음 · 영수증 맞춤)" \
  eval 'J0=$(JDOF); sed -i "s#pseudo_local/s_pbe_v1.4.uspp.F.UPF#pseudo_local/cl_pbe_v1.4.uspp.F.UPF#" "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"'; }
dup_pp() {  # $1 = .out — 첫 PP 블록 (Cl) 을 한 번 더 (머리 수 = 읽은 수 그대로)
  python3 -B - "$1" <<'PY'
import sys
p = sys.argv[1]; s = open(p).read()
i = s.index("     PseudoPot. # 1 for"); j = s.index("     PseudoPot. # 2 for")
open(p, "w").write(s[:j] + s[i:j] + s[j:])
PY
}
n64b() { MB=${1:-} neg n64b gbrlx111 510111 "②" "안 맞는 출력: 03_gb_relax.out(Cl 파일)" "GM P1-2 · 같은 원소 (Cl) 블록 둘 · 같은 파일 (영수증 맞춤)" \
  eval 'J0=$(JDOF); dup_pp "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"'; }
n64c() { MB=${1:-} neg n64c gbrlx111 510111 "②" "안 맞는 출력: 01_rigid_d08p00.out(S 파일)" "GM P1-2 · PP 목록 (PSEUDO_SHA256) 에서 S 줄을 뺌 (영수증 PP_SHA256 은 맞춤)" \
  eval 'J0=$(JDOF); chmod u+w "$J0/PSEUDO_SHA256"; sed -i "/  s_pbe_v1.4.uspp.F.UPF$/d" "$J0/PSEUDO_SHA256"; for x in "$J0"/*.receipt; do fixrc "$x"; done'; }
n65() { MB=${1:-} neg n65 gbrlx111 510111 "②" "가리기 전 PP 신원을 못 정한다 — 잡 폴더에 pseudo_local (보통 폴더) 이 없다" "GM P1-2 · 잡 폴더 pseudo_local 이 없음 (원본 보존 · 자동 인계 보류)" \
  eval 'chmod -R u+w "$(JDOF)/pseudo_local"; rm -rf "$(JDOF)/pseudo_local"'; }
n66() { MB=${1:-} neg n66 gbrlx111 510111 "②" "가리기 전 PP 신원을 못 정한다 — 잡 폴더에 pseudo_local (보통 폴더) 이 없다" "GM P1-2 · pseudo_local 이 다른 곳의 링크" \
  eval 'J0=$(JDOF); mkdir -p "$T/alt"; chmod u+w "$J0/pseudo_local"; mv "$J0/pseudo_local" "$T/alt/pl"; chmod u-w "$T/alt/pl"; ln -s "$T/alt/pl" "$J0/pseudo_local"'; }
n67() { mk_case n67 gbrlx111 510112 sym; local J0; J0=$(JDOF); sed -i "s#$PHY/work/ibb_jobs/gbrlx111_510112/pseudo_local/#$T/symhome/work/ibb_jobs/gbrlx111_510112/pseudo_local/#" "$J0/03_gb_relax.out"
  fixrc "$J0/03_gb_relax.receipt"; run_block "${1:-}"
  chk "n67 음성 (GM P1-2 · 링크 집에서 PP 줄이 실제 경로가 아니라 논리 경로 — 실행기는 실제 경로를 적는다 · 별칭으로 맞추지 않는다) — ② 가리기 전 PP 신원에서 멈춤" \
    stopped_at "②" "안 맞는 출력: 03_gb_relax.out(Cl 폴더)"; }
n68() { MB=${1:-} neg n68 gbrlx111 510111 "②" "안 맞는 출력: 99_extra.out(입력 ATOMIC_SPECIES)" "GM P1-2 · 입력 (.in) 없는 출력에 PP 블록 (원소별 파일을 못 정한다)" \
  eval 'J0=$(JDOF); grep -A1 "PseudoPot. # 1 for" "$J0/03_gb_relax.out" > "$J0/99_extra.out"'; }
n68b() { MB=${1:-} neg n68b gbrlx111 510111 "②" "안 맞는 출력: 99_extra.out(입력 ATOMIC_SPECIES)" "GM P1-2 · 입력 ATOMIC_SPECIES 카드가 둘 (원소별 파일을 못 정한다)" \
  eval 'J0=$(JDOF); cat "$J0/03_gb_relax.in" "$J0/03_gb_relax.in" > "$J0/99_extra.in"; grep -A1 "PseudoPot. #" "$J0/03_gb_relax.out" | grep -v "^--$" > "$J0/99_extra.out"'; }
n68c() { MB=${1:-} neg n68c gbrlx111 510111 "②" "안 맞는 출력: 99_extra.out(입력 ATOMIC_SPECIES)" "GM P1-2 · 입력 ATOMIC_SPECIES 에 같은 원소 (Cl) 가 둘" \
  eval 'J0=$(JDOF); sed "/^  Cl  35.4530  cl_pbe/p" "$J0/03_gb_relax.in" > "$J0/99_extra.in"; grep -A1 "PseudoPot. #" "$J0/03_gb_relax.out" | grep -v "^--$" > "$J0/99_extra.out"'; }
n69() { mk_case n69 gbrlx111 510111; printf '[core]\n\tautocrlf = input\n' > "$CUR/gitconfig"; XENV=(GIT_CONFIG_GLOBAL="$CUR/gitconfig")
  printf 'win line 1\r\nwin line 2\r\n' >> "$(JDOF)/03_gb_relax.err"; run_block "${1:-}"
  chk "n69 음성 (GM P2-a · Codex git_norm — CRLF 줄 + core.autocrlf=input: RAW 는 통과 · git blob 이 바뀜) — ⑥ 'blob ≠ 가린 사본' 로 멈춤 · push 안 함 · 손대지 않음" \
    stopped_at "⑥" "blob ≠ 가린 사본 (03_gb_relax.err)"; }
hook() {  # $1 = 훅 이름 · $2 = 몸 — 메인 저장소 훅 (worktree 도 쓴다)
  printf '#!/bin/bash\n%s\n' "$2" > "$CH/work/Yonghoon-DEM-DFT/.git/hooks/$1" && chmod +x "$CH/work/Yonghoon-DEM-DFT/.git/hooks/$1"; }
n70() { mk_case n70 gbrlx111 510111; hook pre-commit "h=\$(echo tampered | git hash-object -w --stdin) && git update-index --cacheinfo 100644,\$h,$RAWP/gbrlx111_510111/collect_510111.txt"
  run_block "${1:-}"; chk "n70 음성 (GM P2-a — commit 훅이 색인의 blob 하나를 바꿈) — ⑥ 'blob ≠ 가린 사본 (collect_510111.txt)' 로 멈춤 · push 안 함" stopped_at "⑥" "blob ≠ 가린 사본 (collect_510111.txt)"; }
n70b() { mk_case n70b gbrlx111 510111; hook pre-commit "h=\$(echo extra | git hash-object -w --stdin) && git update-index --add --cacheinfo 100644,\$h,kb/extra.txt"
  run_block "${1:-}"; chk "n70b 음성 (GM P2-a — commit 훅이 회수 폴더 밖 파일을 더함) — ⑥ '파일 집합' 로 멈춤 · push 안 함" stopped_at "⑥" "파일 집합 (회수 폴더에 더한 것 = 가린 사본)"; }
n70c() { mk_case n70c gbrlx111 510111; hook pre-commit "h=\$(echo extra | git hash-object -w --stdin) && git update-index --add --cacheinfo 100644,\$h,$RAWP/gbrlx111_510111/extra.txt"
  run_block "${1:-}"; chk "n70c 음성 (GM P2-a — commit 훅이 회수 폴더 안에 파일을 더함) — ⑥ '파일 집합' 로 멈춤 · push 안 함" stopped_at "⑥" "파일 집합 (회수 폴더에 더한 것 = 가린 사본)"; }
n71() { mk_case n71 gbrlx111 510111; hook commit-msg 'echo "appended by hook" >> "$1"'
  run_block "${1:-}"; chk "n71 음성 (GM P2-a — commit-msg 훅이 메시지를 바꿈) — ⑥ '메시지' 로 멈춤 · push 안 함" stopped_at "⑥" "보낼 커밋이 대조한 것과 다르다: 메시지"; }
n72() { mk_case n72 gbrlx111 510111; hook post-commit '[ -n "${IN_HOOK:-}" ] && exit 0; IN_HOOK=1 git commit -q --allow-empty -C HEAD'
  run_block "${1:-}"; chk "n72 음성 (GM P2-a — commit 뒤 같은 메시지 · 작성자 · 트리의 커밋이 하나 더 붙음 (받은 판 + 커밋 둘)) — ⑥ '부모' 하나로 멈춤 · push 안 함" \
    stopped_at "⑥" "보낼 커밋이 대조한 것과 다르다: 부모 (받은 판 + 커밋 하나) — push 안 함"; }
n70d() { mk_case n70d gbrlx111 510111; hook pre-commit "h=\$(git rev-parse :$RAWP/gbrlx111_510111/03_gb_relax.err) && git update-index --force-remove $RAWP/gbrlx111_510111/03_gb_relax.err && git update-index --add --cacheinfo 100644,\$h,$RAWP/gbrlx111_510119/03_gb_relax.err"
  run_block "${1:-}"; chk "n70d 음성 (GM P2-a — commit 훅이 파일 하나를 같은 길이 이름의 옆 폴더로 옮김 (이름 목록만 보면 같다)) — ⑥ '파일 집합' 로 멈춤 · push 안 함" stopped_at "⑥" "보낼 커밋이 대조한 것과 다르다: 파일 집합"; }
n70e() { mk_case n70e gbrlx111 510111; hook pre-commit "h=\$(git rev-parse :$RAWP/gbrlx111_510111/03_gb_relax.err) && git update-index --cacheinfo 120000,\$h,$RAWP/gbrlx111_510111/03_gb_relax.err"
  run_block "${1:-}"; chk "n70e 음성 (GM P2-a — commit 훅이 같은 blob 을 링크 (120000) 로 바꿈) — ⑥ 'blob ≠ 가린 사본 (03_gb_relax.err)' 로 멈춤 · push 안 함" stopped_at "⑥" "blob ≠ 가린 사본 (03_gb_relax.err)"; }

# ── 12-17 리뷰 GN (Codex) — P1-1 주소 (라벨 · 확장자 · 서식 · 머리 줄 칸 · 밑줄) · P2-1 태그 · P2-2 이 세션 ref — 음성은 다 원격 바이트 그대로 (remote_same) · 이 세션 ref 0 (no_sref) ──
sref_struct() {  # $1 = 블록 — 이 세션 ref (12-17 GN · GP P2-2 · 12-18 GQ P2): 이름 = 임시 폴더 이름 ($$ · $RANDOM · 시각 아님) · 서브셸 처음에 FR · FS · FOK 비움 · 받은 SHA = 원격 가지 (ls-remote · 묻지 않음 · 끝 코드 0 · 이름이 같은 줄 하나 · 그 줄이 '<40 자 16 진><탭><ref>' 그대로) 일 때만 FOK ·
  local b=$1      #   끝 정리 (EXIT) 는 FOK 이고 받은 SHA 그대로일 때만 지움 · 실패 알림 · update-ref -d 둘 다 받은 SHA 조건 · BASE = 대조한 SHA
  grep -qF "FR=refs/gbfetch/w\$J-\$(printf '%s' \"\${TMP##*/}\" | tr -c 'A-Za-z0-9' '-')" <<< "$b" && ! grep -E 'FR=refs/gbfetch/[^ ]*(\$\$|\$RANDOM|date)' <<< "$b" > /dev/null \
    && grep -qF '{ ( IFS=$'"'"' \t\n'"'"' && set +f && shopt -u nocasematch nullglob failglob nocaseglob && { unset GLOBIGNORE 2>/dev/null || { echo "⛔ 부른 셸의 GLOBIGNORE 를 못 풀었다 (읽기 전용) — 새 셸에서 다시"; false; }; } && FR= && FS= && FOK= && TMP=$(mktemp -d) && trap '"'"'rm -rf "$TMP"; [ -n "$FR" ] && Y=$(git -C "$MAIN" rev-parse --verify -q "$FR" 2>/dev/null) && if [ -n "$FOK" ] && git -C "$MAIN" update-ref -d "$FR" "$FS" 2>/dev/null; then' <<< "$b" \
    && grep -qF 'else echo "⛔ 이 세션 ref 정리 실패 — $FR 가 남았다' <<< "$b" && [ "$(grep -o 'update-ref -d "$FR" "$FS"' <<< "$b" | wc -l)" = 2 ] && [ "$(grep -o 'update-ref -d' <<< "$b" | wc -l)" = 2 ] \
    && grep -qF 'RS=; LR=$(GIT_TERMINAL_PROMPT=0 git -C "$MAIN" ls-remote origin "refs/heads/$B" 2>/dev/null); LRC=$?; [ "$LRC" = 0 ] && RS=$(printf '"'"'%s\n'"'"' "$LR" | awk -v r="refs/heads/$B" '"'"'$2 == r { n++; s = $1; if ($0 != s "\t" r || length(s) != 40 || s ~ /[^0-9a-f]/) bad = 1 } END { if (n == 1 && !bad) print s }'"'"'); [ -n "$FS" ] && [ "$FS" = "$RS" ] && FOK=1;' <<< "$b" \
    && [ "$(grep -o 'FOK=1' <<< "$b" | wc -l)" = 1 ] && [ "$(grep -o 'git -C "$MAIN" ls-remote' <<< "$b" | wc -l)" = 1 ] && grep -qF ' && BASE=$FS && { git -C "$MAIN" update-ref -d "$FR" "$FS" ||' <<< "$b"
}
s01() { chk "s01 구조 (GN · GP P2-2 · GQ P2): 이 세션 ref 이름 = 임시 폴더 이름 (\$\$ · \$RANDOM · 시각 아님) · 서브셸 처음 FR · FS · FOK 비움 · 받은 SHA = 원격 가지 (ls-remote · 묻지 않음 · 끝 코드 0 · 정확한 이름 하나 · 줄 꼴 그대로) 일 때만 쓰고 지움 · 끝 정리는 그때만 · 실패를 알림 · update-ref -d 둘 다 받은 SHA 조건" sref_struct "${1:-$BLOCK}"; }
n73() { MB=${1:-} neg n73 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GN P1-1 · 라벨 + 확장자 'peer=2001:db8::7.conf' (Codex ip6prefix)" eval 'echo "peer=2001:db8::7.conf" >> "$(JDOF)/03_gb_relax.err"'; }
n73b() { MB=${1:-} neg n73b gbrlx110 510110 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GN P1-1 · 110 잡에도 'peer=2001:db8::7.conf' (Codex ip6prefix110)" eval 'echo "peer=2001:db8::7.conf" >> "$(JDOF)/03_gb_relax.err"'; }
n73c() { MB=${1:-} neg n73c gbrlx010r1 510113 "⑤" "IP 주소 꼴이 있다 (파일:줄 02_open_relax_r1.err:" "GN P1-1 · 010r1 잡에도 'peer=2001:db8::7.conf' (Codex ip6prefixr1)" eval 'echo "peer=2001:db8::7.conf" >> "$(JDOF)/02_open_relax_r1.err"'; }
n74() { MB=${1:-} neg n74 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GN P1-1 · 확장자가 붙은 IPv6 'see 2001:db8::7.conf' (Codex ipv6suffix)" eval 'echo "see 2001:db8::7.conf" >> "$(JDOF)/03_gb_relax.err"'; }
n75() { MB=${1:-} neg n75 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 2001:db8::7.csv(파일 이름))" "GN P1-1 · 파일 이름 '2001:db8::7.csv' (Codex ipv6file — 전 판은 전송 뒤에야 판독이 막았다)" eval 'echo peer > "$(JDOF)/2001:db8::7.csv"'; }
n76() { MB=${1:-} neg n76 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GN P1-1 · ANSI 색으로 갈린 IPv4 (Codex ipv4ansi)" eval 'printf "peer 192.0.\033[1m2.8\033[0m\n" >> "$(JDOF)/03_gb_relax.err"'
  chk "n76 화면 — 서식 벗긴 검사본에서 나온 자리 '(서식 벗김)'" has "(서식 벗김)"; }
n76b() { MB=${1:-} neg n76b gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GN P1-1 · OSC 제목 줄 + 글자판 이스케이프 (ESC ( B · tput sgr0 꼴) 로 갈린 IPv4" eval 'printf "peer 192.0.\033]0;t\a\033(B2.8\n" >> "$(JDOF)/03_gb_relax.err"'; }
n77() { MB=${1:-} neg n77 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GN P1-1 · HTML 태그로 갈린 IPv4 'peer 192.0.<b>2.8</b>' (Codex ipv4html)" eval 'echo "peer 192.0.<b>2.8</b>" >> "$(JDOF)/03_gb_relax.err"'; }
n77b() { MB=${1:-} neg n77b gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GN P1-1 · HTML 주석으로 갈린 IPv4" eval 'echo "peer 192.0.<!-- x -->2.8" >> "$(JDOF)/03_gb_relax.err"'; }
n77c() { MB=${1:-} neg n77c gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GN P1-1 · NUL 로 갈린 IPv4 (제어 글자)" eval 'printf "peer 192.0.\0002.8\n" >> "$(JDOF)/03_gb_relax.err"'; }
n78() { MB=${1:-} neg n78 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.out:" "GN P1-1 · 머리 줄 꼴을 .out 끝에 덧붙임 'Program PWSCF v.<IPv4> starts on' (Codex version_qe — 버전 칸은 파일 맨 앞 머리 줄 하나만 · 영수증 맞춤)" \
  eval 'J0=$(JDOF); printf "     Program PWSCF v.%s starts on 17\n" "192.0.2.8" >> "$J0/03_gb_relax.out"; fixrc "$J0/03_gb_relax.receipt"'; }
n78b() { MB=${1:-} neg n78b gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 01_rigid_d08p00.out:" "GN P1-1 · 맨 앞 머리 줄이 없고 가운데에 머리 줄 꼴 'Program PWSCF v.<IPv4> starts on' (영수증 맞춤)" \
  eval 'J0=$(JDOF); sed -i -e "s/^     Program PWSCF v\.7\.4\.1 starts on .*/     (no header)/" -e "6a\\     Program PWSCF v.192.0.2.8 starts on 17" "$J0/01_rigid_d08p00.out"; fixrc "$J0/01_rigid_d08p00.receipt"'; }
n79() { MB=${1:-} neg n79 gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GN P1-1 · 밑줄 라벨에 붙은 콜론 둘 IPv6 'peer_fe80::7' ('_' 는 라벨 구분자 — 전 판은 C++ 이름으로 뺐다)" eval 'echo "peer_fe80::7 up" >> "$(JDOF)/03_gb_relax.err"'; }
n79b() { MB=${1:-} neg n79b gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GN P1-1 · 밑줄 라벨 + 영역 이름 'peer_fe80::7%eth0'" eval 'echo "peer_fe80::7%eth0 up" >> "$(JDOF)/03_gb_relax.err"'; }
n79c() { MB=${1:-} neg n79c gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GN P1-1 · '<주소>.<포트>' (BSD netstat 꼴 '2001:db8::7.22')" eval 'echo "tcp6 2001:db8::7.22 ESTABLISHED" >> "$(JDOF)/03_gb_relax.err"'; }
n79d() { MB=${1:-} neg n79d gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 03_gb_relax.err:" "GN P1-1 · 라벨 뒤 점 'peer.fe80::7' (점이 오면 앞 글자에 안 붙은 것)" eval 'echo "peer.fe80::7 up" >> "$(JDOF)/03_gb_relax.err"'; }
n80() { MB=${1:-} neg n80 gbrlx111 510111 "⑤" "호스트 이름이 남았다 (파일:줄 03_gb_relax.err:" "GN P1-1 · ANSI 로 갈린 로그인 호스트 이름 (서식 벗긴 검사본은 주소 말고도 다 본다)" eval 'printf "connected to ibbtest\033[0mlogin port 22\n" >> "$(JDOF)/03_gb_relax.err"'; }
n80b() { MB=${1:-} neg n80b gbrlx111 510111 "⑤" "홈 경로가 남았다 (파일:줄 03_gb_relax.err:" "GN P1-1 · 태그로 갈린 홈 경로 ('<윗 폴더>/<b>home</b>/…')" eval 'echo "cp ${CH%/*}/<b>${CH##*/}</b>/notes.txt" >> "$(JDOF)/03_gb_relax.err"'; }
n80c() { MB=${1:-} neg n80c gbrlx111 510111 "⑤" "IP 주소 꼴이 있다 (파일:줄 192.0.<b>2.8.txt(파일 이름)(서식 벗김))" "GN P1-1 · 파일 이름의 태그로 갈린 IPv4" eval 'echo x > "$(JDOF)/192.0.<b>2.8.txt"'; }
c24() { mk_case c24 gbrlx111 510111; local M=$CH/work/Yonghoon-DEM-DFT
  git -C "$M" config push.followTags true && git -C "$M" -c user.name=t -c user.email=t@t tag -a local-audit -m "private test tag" HEAD && git -C "$M" tag light-audit HEAD \
    || { echo "      태그 준비 실패"; return 1; }
  run_block "${1:-}"
  chk "c24 양성 (GN P2-1 · Codex tag — push.followTags=true + 받은 판에 주석 태그 · 가벼운 태그) — 회수 · 원격 ref 변화 = 대상 가지 하나 (태그 안 감)" pushed_ok 4
  chk "c24 원격에 태그 없음" test -z "$(git --git-dir="$CUR/origin.git" tag)"; }
n81() { mk_case n81 gbrlx111 510111; touch "$CUR/mock/urd_fail_once"; run_block "${1:-}"
  chk "n81 음성 (GN P2-2 · ④ 에서 이 세션 ref 지우기가 한 번 실패) — ④ 에서 멈춤 · 끝날 때 받은 SHA 그대로인 그 ref 를 지움 (남은 ref 0) · push 안 함 · 원격 바이트 그대로" \
    stopped_at "④" "✓ 이 세션 ref 지움 (refs/gbfetch/w510111-"; }
n81b() { mk_case n81b gbrlx111 510111; touch "$CUR/mock/urd_fail"; run_block "${1:-}"
  REF_LEFT=1 chk "n81b 음성 (GN P2-2 · 지우기가 늘 실패 — Codex orphan) — ④ 에서 멈춤 · '이 세션 ref 정리 실패' 를 ref 이름과 알림 · push 안 함" \
    stopped_at "④" "⛔ 이 세션 ref 정리 실패 — refs/gbfetch/w510111-"
  chk "n81b 남은 ref 하나 = 받은 SHA (origin 끝)" test "$(sref_list | awk '{print $2}')" = "$BASE_SHA"; }
n81c() { mk_case n81c gbrlx111 510111; local M=$CH/work/Yonghoon-DEM-DFT
  git -C "$M" checkout -q -b other && echo other > "$M/kb/other.txt" && git -C "$M" add kb/other.txt && git -C "$M" -c user.name=t -c user.email=t@t commit -qm other \
    && git -C "$M" rev-parse HEAD > "$CUR/mock/ref_move" && git -C "$M" checkout -q "$BR" || { echo "      다른 커밋 준비 실패"; return 1; }
  run_block "${1:-}"
  REF_LEFT=1 chk "n81c 음성 (GN P2-2 · 받은 SHA 를 읽은 바로 뒤 다른 프로세스가 이 세션 ref 를 옮김) — ④ 에서 멈춤 (받은 SHA 와 다르면 안 지운다) · 정리 실패를 알림 · push 안 함" \
    stopped_at "④" "⛔ 이 세션 ref 정리 실패 — refs/gbfetch/w510111-"
  chk "n81c 남은 ref = 옮긴 SHA 그대로 (안 지웠다)" test "$(sref_list | awk '{print $2}')" = "$(cat "$CUR/mock/ref_move")"; }
n81d() { MB=${1:-} neg n81d gbrlx111 510111 "④" "이 세션 ref 로 못 받았다 (fetch 끝 코드 1)" "GN P2-2 · fetch 가 이 세션 ref 를 쓴 뒤 실패 끝 코드 (끝날 때 받은 SHA 그대로인 ref 를 지움 · 남은 ref 0)" eval 'touch "$CUR/mock/fetch_fail_after"'; }
n82() { mk_case n82 gbrlx111 510111; XENV=(FR="refs/heads/$BR" FS="$BASE_SHA" FOK=1); printf '510111\n' > "$CUR/mock/queue"; run_block "${1:-}"
  chk "n82 음성 (GN P2-2 새 길 · GP P2-2 · 붙여 넣는 셸에 앞 블록의 FR · FS · FOK=1 이 남아 있어도 끝 정리가 그 ref (메인 가지) 를 안 건드림) — ① 에서 멈춤 · 메인 저장소 그대로" \
    stopped_at "①" "이 아직 큐에 있다"
  chk "n82 끝 정리 줄 없음 (FR 을 비워 끝 정리가 아무것도 안 본다 — 남의 ref 이름으로 '정리 실패' 도 안 찍음)" bash -c '! grep -aqF "이 세션 ref" "$1/out.txt"' _ "$CUR"; }

# ── 12-17 리뷰 GP (Codex 한 곳) — P1-1 서식 겹침 · 못 읽은 서식 · 파일 이름 · QE 판 예외 (이 잡 단계 · 확인한 빌드 판) / P2-2 이 세션 ref (원격 가지와 대조) ──
#   음성은 다 ⑤ (P2-2 는 ④) 에서 멈춤 · 원격 바이트 그대로 · 이 세션 ref 0 (원격 가지와 다르면 그 ref 는 남기고 알림 — REF_LEFT)
UNP='못 읽은 서식이 있다 — 안 닫힌 이스케이프 · 여러 줄 주석 · 겹쳐 쓰기 · 안 풀리는 링크 · 안 닫힌 원시 HTML · 검사본 상한 (정보 — 서식 목록에 넣음 · 그 파일은 서식 벗긴 검사본을 안 만든다) (파일:줄 '
IPF='IP 주소 꼴이 있다 (파일:줄 '
n83() { MB=${1:-} neg n83 gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GP P1-1 · 주석 안에서 태그로 갈린 IPv4 (Codex nested_comment — 전 판은 주석을 통째로 지워 검사본에서 주소가 사라졌다)" \
  eval 'echo "<!-- peer 192.0.<b>2.8</b> -->" >> "$(JDOF)/03_gb_relax.err"'; }
n83b() { MB=${1:-} neg n83b gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GP P1-1 · 주석 안에서 ANSI 색으로 갈린 IPv4 (Codex nested_colour)" \
  eval 'printf "<!-- peer 192.0.\033[1m2.8\033[0m -->\n" >> "$(JDOF)/03_gb_relax.err"'; }
n83c() { MB=${1:-} neg n83c gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GP P1-1 · 태그 이름 안의 ANSI 색 '<ESC[33mb ESC[0m>' (Codex ansi_combo — ANSI 를 먼저 벗겨야 태그가 보인다)" \
  eval 'printf "peer 192.0.<\033[33mb\033[0m>2.8</b>\n" >> "$(JDOF)/03_gb_relax.err"'; }
n83d() { MB=${1:-} neg n83d gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GP P1-1 · 따옴표 안 '>' 가 든 태그 (Codex quoted_tag)" \
  eval 'echo "peer 192.0.<span title=\"n > 3\">2.8</span>" >> "$(JDOF)/03_gb_relax.err"'; }
n83e() { MB=${1:-} neg n83e gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GP P1-1 · 강조 '**' 로 갈린 IPv4 (Codex md_style)" eval 'echo "peer 192.0.**2.8**" >> "$(JDOF)/03_gb_relax.err"'; }
n83f() { MB=${1:-} neg n83f gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GP P1-1 · 강조 '_' 로 갈린 IPv4" eval 'echo "peer 192.0._2.8_" >> "$(JDOF)/03_gb_relax.err"'; }
n83g() { MB=${1:-} neg n83g gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GP P1-1 · 지움줄 '~~' 로 갈린 IPv4" eval 'echo "peer 192.0.~~2.8~~" >> "$(JDOF)/03_gb_relax.err"'; }
n83h() { MB=${1:-} neg n83h gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GP P1-1 · 글자 표지 '\`' 로 갈린 IPv4" eval 'echo "peer 192.0.\`2.8\`" >> "$(JDOF)/03_gb_relax.err"'; }
n83i() { MB=${1:-} neg n83i gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GP P1-1 · 8 비트 CSI 바이트 0x9B 로 갈린 IPv4 (Codex ansi8)" eval 'printf "peer 192.0.\23331m2.8\2330m\n" >> "$(JDOF)/03_gb_relax.err"'; }
n83j() { MB=${1:-} neg n83j gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GP P1-1 · UTF-8 로 적은 C1 CSI (U+009B) 로 갈린 IPv4" eval 'printf "peer 192.0.\302\23331m2.8\302\2330m\n" >> "$(JDOF)/03_gb_relax.err"'; }
n83k() { MB=${1:-} neg n83k gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GP P1-1 · DCS 끈 (ESC P … ESC \\) 으로 갈린 IPv4 (전 판은 ESC P 만 지우고 몸을 남겼다)" \
  eval 'printf "peer 192.0.\033P1\$r\033\\\\2.8\n" >> "$(JDOF)/03_gb_relax.err"'; }
n83l() { MB=${1:-} neg n83l gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GP P1-1 · 폭 없는 공백 (U+200B) 으로 갈린 IPv4" eval 'printf "peer 192.0.2\342\200\213.8\n" >> "$(JDOF)/03_gb_relax.err"'; }
n84() { MB=${1:-} gs n84 "${UNP}03_gb_relax.err:" "" "GP P1-1 · 못 읽은 서식 — 백스페이스 겹쳐 쓰기 (화면에는 주소) → GT 정보" eval 'printf "peer 192.0.2.X\b8\n" >> "$(JDOF)/03_gb_relax.err"'; }
n84b() { MB=${1:-} gs n84b "${UNP}03_gb_relax.err:" "" "GP P1-1 · 못 읽은 서식 — 줄 가운데 CR 겹쳐 쓰기 (화면에는 주소) → GT 정보" eval 'printf "peer xxx.0.2.8\rpeer 192\n" >> "$(JDOF)/03_gb_relax.err"'; }
n84c() { MB=${1:-} gs n84c "${UNP}03_gb_relax.err:" "" "GP P1-1 · 못 읽은 서식 — 안 닫힌 OSC (전 판은 줄 끝까지 지워 '없음') → GT 정보" eval 'printf "peer 192.0.\033]8;;x\n2.8\n" >> "$(JDOF)/03_gb_relax.err"'; }
n84d() { MB=${1:-} gs n84d "${UNP}03_gb_relax.err:" "" "GP P1-1 · 못 읽은 서식 — 줄 끝의 안 닫힌 CSI 'ESC [' → GT 정보" eval 'printf "peer 192.0.\033[\n" >> "$(JDOF)/03_gb_relax.err"'; }
n84e() { MB=${1:-} gs n84e "${UNP}03_gb_relax.err:" "" "GP P1-1 · 못 읽은 서식 — 여러 줄 주석 '<!-- … (다음 줄) -->' 이 가른 IPv4 → GT 정보" eval 'printf "peer 192.0.<!-- x\n-->2.8\n" >> "$(JDOF)/03_gb_relax.err"'; }
n84f() { MB=${1:-} neg n84f gbrlx111 510111 "⑤" "${IPF}192.0.**2.8**.txt(파일 이름)(서식 벗김))" "GP P1-1 · 파일 이름의 강조로 갈린 IPv4" eval 'echo x > "$(JDOF)/192.0.**2.8**.txt"'; }
n84g() { MB=${1:-} neg n84g gbrlx111 510111 "⑤" "${IPF}<!-- 192.0.<b>2.8<b> -->.txt(파일 이름)(서식 벗김))" "GP P1-1 · 파일 이름의 주석 안 태그로 갈린 IPv4" eval 'echo x > "$(JDOF)/<!-- 192.0.<b>2.8<b> -->.txt"'; }
n84h() { MB=${1:-} neg n84h gbrlx111 510111 "⑤" "${NMF}peer 192.0.?]0;x2.8.txt(파일 이름))" "GP P1-1 · 파일 이름의 안 닫힌 OSC (이름 꼴로 멈춤 · 못 읽은 서식은 12-21 GT 부터 정보 · 화면엔 제어 글자를 '?' 로)" \
  eval 'echo x > "$(JDOF)/$(printf "peer 192.0.\033]0;x2.8.txt")"'
  chk "n84h 못 읽은 서식 정보 줄 (파일 이름)" has "⚠ ${UNP}peer 192.0.?]0;x2.8.txt(파일 이름))"; }
n84i() { MB=${1:-} neg n84i gbrlx111 510111 "⑤" "${IPF}192.0.?1m2.8.txt(파일 이름)(서식 벗김))" "GP P1-1 · 파일 이름의 8 비트 CSI 바이트" eval 'echo x > "$(JDOF)/$(printf "192.0.\2331m2.8.txt")"'; }
qe_first() {  # $1 = 잡 폴더 · $2 = 단계 — 맨 앞 머리 줄의 판을 주소로 (Codex qe_first*) · 영수증 맞춤
  sed -i -E 's/^([[:space:]]*Program PWSCF v\.)[0-9.]+ starts on /\1192.0.2.8 starts on /' "$1/$2.out" && grep -Fq 'v.192.0.2.8 starts on ' "$1/$2.out" && fixrc "$1/$2.receipt"; }
n85() { MB=${1:-} neg n85 gbrlx111 510111 "⑤" "${IPF}99_sample.out:1" "GP P1-1 · 단계 밖 99_sample.out 맨 앞 'Program PWSCF v.<IPv4> starts on' (Codex qe_madeup · first_stamp — 영수증 그대로)" \
  eval 'printf "Program PWSCF v.192.0.2.8 starts on report\n" > "$(JDOF)/99_sample.out"'; }
n85b() { MB=${1:-} neg n85b gbrlx111 510111 "⑤" "${IPF}03_gb_relax.out:" "GP P1-1 · 단계 출력 맨 앞 머리 줄의 판 = 주소 (Codex qe_first · 영수증 맞춤)" eval 'qe_first "$(JDOF)" 03_gb_relax'; }
n85c() { MB=${1:-} neg n85c gbrlx110 510110 "⑤" "${IPF}03_gb_relax.out:" "GP P1-1 · 110 잡에도 (Codex qe_first_110)" eval 'qe_first "$(JDOF)" 03_gb_relax'; }
n85d() { MB=${1:-} neg n85d gbrlx010r1 510113 "⑤" "${IPF}02_open_relax_r1.out:" "GP P1-1 · 010r1 잡에도 (Codex qe_first_r1)" eval 'qe_first "$(JDOF)" 02_open_relax_r1'; }
n85e() { MB=${1:-} neg n85e gbrlx111 510111 "⑤" "${IPF}99_sample.out:1" "GP P1-1 · 다섯 토막 판 'v.7.<IPv4>' (Codex qe5)" eval 'printf "Program PWSCF v.7.192.0.2.8 starts on 17\n" > "$(JDOF)/99_sample.out"'; }
n85f() { MB=${1:-} neg n85f gbrlx111 510111 "⑤" "${IPF}99_sample.out:1" "GP P1-1 · 태그로 갈린 판 'v.192.0.<b>2.8</b>' (Codex qe_mixedcase — 서식 벗긴 검사본에서 머리 줄 꼴이 된다)" \
  eval 'printf "Program PWSCF v.192.0.<b>2.8</b> starts on report\n" > "$(JDOF)/99_sample.out"'; }
n85g() { MB=${1:-} neg n85g gbrlx111 510111 "⑤" "${IPF}01_rigid_d08p00.out:" "GP P1-1 · 단계 출력 맨 앞 머리 줄의 판이 확인한 빌드 판 (7.4.1) 이 아닌 네 토막 (전 판 c17 양성 · 영수증 맞춤)" \
  eval 'J0=$(JDOF); sed -i "s/Program PWSCF v\.7\.4\.1 starts on/Program PWSCF v.7.4.1.2 starts on/" "$J0/01_rigid_d08p00.out"; fixrc "$J0/01_rigid_d08p00.receipt"'; }
n85h() { MB=$(QV4 "${1:-}") neg n85h gbrlx111 510111 "⑤" "${IPF}99_sample.out:1" "GP P1-1 · 판을 7.4.1.2 로 바꿔 끼운 블록이어도 단계 밖 99_sample.out 의 그 판 머리 줄은 멈춤 (단계 = 봉인 SHA256SUMS 의 .in)" \
  eval 'printf "Program PWSCF v.7.4.1.2 starts on 17\n" > "$(JDOF)/99_sample.out"'; }
n85i() { MB=$(QV4 "${1:-}") neg n85i gbrlx111 510111 "⑤" "${IPF}05_open_relax.out:1" "GP P1-1 · 판을 바꿔 끼운 블록 · 'NN_' 꼴이지만 봉인에 없는 05_open_relax.out (파일 목록이 아니라 봉인 기록으로 단계를 정한다)" \
  eval 'printf "Program PWSCF v.7.4.1.2 starts on 17\n" > "$(JDOF)/05_open_relax.out"'; }
early_move() {  # $1 = 칸 — 이 저장소에 다른 로컬 커밋 (원격에 없음) 을 만들고 fetch 뒤 첫 읽기 전에 이 세션 ref 를 그리로 옮기게 한다 (Codex ref_before_read · ref_before_err)
  local M=$CH/work/Yonghoon-DEM-DFT
  git -C "$M" -c user.name=synthetic -c user.email=synthetic@example.invalid commit -q --allow-empty -m 'local synthetic unrelated' && git -C "$M" rev-parse HEAD > "$CUR/mock/early_ref"; }
kept_ref() {  # $1 = 남아야 할 SHA — 이 세션 ref 하나가 그 SHA 로 남았고 '정리 실패' 를 알렸고 · 옮긴 커밋은 원격에 없다
  [ "$(sref_list | awk '{print $2}')" = "$1" ] && has "⛔ 이 세션 ref 정리 실패 — refs/gbfetch/w510111-" \
    && { [ ! -s "$CUR/mock/early_ref" ] || ! git --git-dir="$CUR/origin.git" cat-file -e "$(cat "$CUR/mock/early_ref")" 2>/dev/null; } || { echo "      남은 ref: $(sref_list | tr '\n' ' ')"; return 1; }; }
n86() { mk_case n86 gbrlx111 510111; early_move || { echo "      다른 커밋 준비 실패"; return 1; }; XENV=(FOK=1); run_block "${1:-}"
  REF_LEFT=1 chk "n86 음성 (GP P2-2 · Codex ref_before_read — fetch 가 쓴 이 세션 ref 를 첫 SHA 읽기 전에 다른 것이 이 저장소의 다른 커밋으로 옮김 · 셸에 앞 블록 FOK=1) — ④ 에서 '원격 가지와 다르다' 로 멈춤 · push 안 함 · 원격 바이트 그대로" \
    stopped_at "④" "와 다르다 — 받은 뒤 다른 것이 그 ref 를 옮겼거나 원격이 움직였다"
  chk "n86 그 ref 는 안 지움 (옮긴 SHA 그대로 · 정리 실패 알림) · 옮긴 커밋은 원격에 없음 (전 판은 받은 판으로 오인해 지우고 부모로 보냈다)" kept_ref "$(cat "$CUR/mock/early_ref")"; }
n86b() { mk_case n86b gbrlx111 510111; early_move || { echo "      다른 커밋 준비 실패"; return 1; }; touch "$CUR/mock/early_ref_err"; run_block "${1:-}"
  REF_LEFT=1 chk "n86b 음성 (GP P2-2 · Codex ref_before_err — 같은 옮김 + fetch 끝 코드 1) — ④ 에서 멈춤 · push 안 함" stopped_at "④" "이 세션 ref 로 못 받았다 (fetch 끝 코드 1)"
  chk "n86b 옮겨진 그 ref 를 안 지움 (원격 가지와 안 맞아 · 정리 실패 알림 — 전 판은 fetch 실패 때도 지웠다)" kept_ref "$(cat "$CUR/mock/early_ref")"; }
n86c() { mk_case n86c gbrlx111 510111; touch "$CUR/mock/lsr_fail"; run_block "${1:-}"
  REF_LEFT=1 chk "n86c 음성 (GP P2-2 · ls-remote 실패 — 원격 가지를 못 읽음 = 대조 불명) — ④ 에서 멈춤 · push 안 함" stopped_at "④" "(ls-remote 못 읽음) 와 다르다"
  chk "n86c 그 ref 를 안 지움 (받은 SHA 그대로 · 정리 실패 알림 — 모르면 남긴다)" kept_ref "$BASE_SHA"; }
c25() { mk_case c25 gbrlx111 510111; echo 1111111111111111111111111111111111111111 > "$CUR/mock/lsr_extra"; run_block "${1:-}"
  chk "c25 양성 (GP P2-2 · ls-remote 가 꼬리가 같은 다른 ref 줄 (refs/heads/x/refs/heads/<가지>) 을 더 줘도 이름이 정확히 같은 줄만 읽음) — 회수 · 이 세션 ref 지움" pushed_ok 4
  chk "c25 이 세션 ref 0 (④ 에서 지움) · 정리 실패 알림 없음" bash -c '[ -z "$(git -C "$1" for-each-ref refs/gbfetch/)" ] && ! grep -aqF "정리 실패" "$2/out.txt"' _ "$CH/work/Yonghoon-DEM-DFT" "$CUR"; }

# ── 12-18 리뷰 GQ (Codex 한 곳) — P1-2 숫자 라벨 + 강조 · 안 보이는 글자 (강조 갈래마다 그대로 · 다 지움 · 낱말 밖만 · 한 갈래만 남김 · 강조 먼저 벗긴 태그 · 낱말 밖 태그) / P2 ls-remote 끝 코드 · 줄 꼴 ──
#   음성은 다 ⑤ (P2 는 ④) 에서 멈춤 · 원격 바이트 그대로 · 이 세션 ref 0 (P2 는 받은 SHA 그대로 남기고 알림 — REF_LEFT · kept_ref) · Codex 입력은 A/focus.json · J/forms.json 그대로
ACF='계정 이름이 남았다 (파일:줄 '
HSF='호스트 이름이 남았다 (파일:줄 '
HMF='홈 경로가 남았다 (파일:줄 '
n87() { MB=${1:-} neg n87 gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GQ P1-2 · 숫자 라벨 + 강조 (Codex markdown_prefix — 전 판은 '_' 와 '*' 를 한 번에 지워 라벨 숫자가 주소 첫 토막에 붙었다)" \
  eval 'echo "job_111_192.0.**2.8**" >> "$(JDOF)/03_gb_relax.err"'; }
n87b() { MB=${1:-} neg n87b gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GQ P1-2 · 강조 뒤 꼬리 라벨 '_111' (Codex markdown_suffix)" eval 'echo "peer 192.0.**2.8**_111" >> "$(JDOF)/03_gb_relax.err"'; }
n87c() { MB=${1:-} neg n87c gbrlx111 510111 "⑤" "${IPF}job_111_192.0.**2.8**.log(파일 이름)(서식 벗김))" "GQ P1-2 · 파일 이름의 숫자 라벨 + 강조 (Codex namesplit)" \
  eval 'echo test > "$(JDOF)/job_111_192.0.**2.8**.log"'; }
n87d() { MB=${1:-} neg n87d gbrlx111 510111 "⑤" "${ACF}03_gb_relax.err:" "GQ P1-2 · 숫자 라벨 + 강조로 갈린 계정 이름 (Codex named_account)" eval 'echo "job_111_IBB**TEST**USER" >> "$(JDOF)/03_gb_relax.err"'; }
n87e() { MB=${1:-} neg n87e gbrlx111 510111 "⑤" "${HSF}03_gb_relax.err:" "GQ P1-2 · 숫자 라벨 + 강조로 갈린 로그인 호스트 이름 (Codex named_host)" eval 'echo "job_111_IBB**TEST**LOGIN" >> "$(JDOF)/03_gb_relax.err"'; }
n87f() { MB=${1:-} neg n87f gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GQ P1-2 · 결합 글자 이음 U+034F 로 갈린 IPv4 (Codex hidden_char)" eval 'printf "peer 192.0.\315\2172.8\n" >> "$(JDOF)/03_gb_relax.err"'; }
n87g() { MB=${1:-} neg n87g gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GQ P1-2 · 변이 선택자 U+FE0F 로 갈린 IPv4 (Codex hidden_selector)" eval 'printf "peer 192.0.\357\270\2172.8\n" >> "$(JDOF)/03_gb_relax.err"'; }
n87h() { MB=${1:-} neg n87h gbrlx010r1 510113 "⑤" "${IPF}02_open_relax_r1.out:" "GQ P1-2 · J/forms md_num 입력을 010r1 단계 출력 끝에 (영수증 맞춤)" \
  eval 'J0=$(JDOF); echo "     job_111_192.0.**2.8**" >> "$J0/02_open_relax_r1.out"; fixrc "$J0/02_open_relax_r1.receipt"'; }
n87i() { MB=${1:-} neg n87i gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GQ P1-2 · 주석 안 숫자 라벨 + 강조 (Codex commented_prefix)" eval 'echo "<!-- job_111_192.0.**2.8** -->" >> "$(JDOF)/03_gb_relax.err"'; }
n87j() { MB=${1:-} neg n87j gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GQ P1-2 · 숫자 라벨 + 지움줄 '~~' (Codex code_prefix)" eval 'echo "rank_4_192.0.~~2.8~~" >> "$(JDOF)/03_gb_relax.err"'; }
n87k() { MB=${1:-} neg n87k gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GQ P1-2 · 강조를 벗겨야 태그가 되는 '<**b**>' (Codex bold_in_tag — 강조를 먼저 벗긴 뒤 태그)" eval 'echo "peer 192.0.<**b**>2.8</b>" >> "$(JDOF)/03_gb_relax.err"'; }
n87l() { MB=${1:-} neg n87l gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GQ P1-2 · '<_b_>' (Codex md_tag)" eval 'echo "peer 192.0.<_b_>2.8</b>" >> "$(JDOF)/03_gb_relax.err"'; }
n87m() { MB=${1:-} neg n87m gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GQ P1-2 · 밑줄 라벨 + 단일 밑줄 강조 (같은 갈래가 두 일 — 낱말 밖 '_' 만 지운 꼴)" eval 'echo "job_111_192.0._2.8_" >> "$(JDOF)/03_gb_relax.err"'; }
n87n() { MB=${1:-} neg n87n gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GQ P1-2 · IPv6 + 숫자 라벨 + 강조 'run_42_<IPv6 + **>'" eval 'echo "run_42_fe80:**:7**" >> "$(JDOF)/03_gb_relax.err"'; }
n87o() { MB=${1:-} neg n87o gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GQ P1-2 · GFM 지움줄 '~' 하나로 갈린 IPv4 (전 판은 '~~' 만 벗겼다)" eval 'echo "peer 192.0.~2.8~" >> "$(JDOF)/03_gb_relax.err"'; }
n87p() { MB=${1:-} neg n87p gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GQ P1-2 · 못 푼 바이트 0xFF 로 갈린 IPv4 (Codex wrong_utf8 — 그 바이트를 버리는 화면)" eval 'printf "peer 192.0.\3772.8\n" >> "$(JDOF)/03_gb_relax.err"'; }
n87q() { MB=${1:-} neg n87q gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GQ P1-2 · 변이 선택자 U+E0100 으로 갈린 IPv4" eval 'printf "peer 192.0.\363\240\204\2002.8\n" >> "$(JDOF)/03_gb_relax.err"'; }
n87r() { MB=${1:-} neg n87r gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GQ P1-2 · 몽골 변이 선택자 U+180B 로 갈린 IPv4" eval 'printf "peer 192.0.\341\240\2132.8\n" >> "$(JDOF)/03_gb_relax.err"'; }
n87s() { MB=${1:-} neg n87s gbrlx111 510111 "⑤" "${IPF}192.0.?2.8.txt(파일 이름)(서식 벗김))" "GQ P1-2 · 파일 이름의 U+034F (화면엔 안 보이는 글자를 '?' 로)" eval 'echo x > "$(JDOF)/$(printf "192.0.\315\2172.8.txt")"'; }
n87t() { MB=${1:-} neg n87t gbrlx111 510111 "⑤" "${ACF}job_111_IBB**TEST**USER.txt(파일 이름)(서식 벗김))" "GQ P1-2 · 파일 이름의 숫자 라벨 + 강조로 갈린 계정 이름" eval 'echo x > "$(JDOF)/job_111_IBB**TEST**USER.txt"'; }
n87u() { MB=${1:-} neg n87u gbrlx111 510111 "⑤" "${HMF}03_gb_relax.err:" "GQ P1-2 · U+034F 로 갈린 홈 경로" eval 'printf "cp %s/ho\315\217me/notes.txt\n" "${CH%/*}" >> "$(JDOF)/03_gb_relax.err"'; }
n87v() { MB=${1:-} neg n87v gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GQ P1-2 · 낱말 사이 '<br>' (경계) + 토막 안 '<b>' (낱말 밖 태그만 지운 꼴)" eval 'echo "111<br>192.0.<b>2.8</b>" >> "$(JDOF)/03_gb_relax.err"'; }
n87w() { MB=${1:-} neg n87w gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GQ P1-2 · '*' 라벨 + '**' 강조 (낱말 밖 '*' 만 지운 꼴)" eval 'echo "job*111*192.0.**2.8**" >> "$(JDOF)/03_gb_relax.err"'; }
n87x() { MB=${1:-} neg n87x gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GQ P1-2 · 밑줄 라벨 + 토막 안 '**' ('_' 만 남기고 '*' 를 다 지운 꼴)" eval 'echo "job_111_192.1**0**0.2.8" >> "$(JDOF)/03_gb_relax.err"'; }
n87y() { mk_case n87y gbrlx111 510111 under; echo "cp ${CH%/*}/ho_**me**/notes.txt" >> "$(JDOF)/03_gb_relax.err"; run_block "${1:-}"
  chk "n87y 음성 (GQ P1-2 · '_' 든 집 (ho_me) 의 홈 경로를 밑줄 라벨 + 강조로 가름 'ho_**me**' — 전 판은 '_' 까지 지워 다른 경로로 봤다) — ⑤ 에서 멈춤 · push 안 함 · 손대지 않음" \
    stopped_at "⑤" "${HMF}03_gb_relax.err:"; }
c26() { mk_case c26 gbrlx111 510111
  printf '%s\n' "rank_0_of_4 · job_111_510111 · tmp_04_open_relax/04_open_relax.save · var__init__ · a_b_c_1.2.3 · v_7.4.1" \
    "std::bad_alloc · std::__cxx11::basic_string<char> · integer :: n" \
    "**bold note** 12 · _under_ 3.14 · ~~old~~ 2.0 · ~new~ 1.5 · \`code\` 1.2.3 · *x* 255.255 · 1_2_3 · 4*5*6 · q~~7.8~~9" \
    "<b>bold</b> 1.2.3 · 10<br>20 · <i>x</i>_7.4.1 · 한글 줄 · 완료 — 잡 510111" \
    "run_1.5_2.0 · 111_0.45 · 010_0.25_r1 · std::<b>bad</b>_alloc" "~1.5 h · 3*0.5 est" "**0.25** · \`1.5\` · <i>x</i> 2.5" >> "$(JDOF)/03_gb_relax.err"   # 12-21 GS 가드 오탐 막기 — 낱말 안 '_' · 짝 없는 '~' · '*' · 조각 끝에만 닿는 강조 · C++ 이름 · 무른 서식이 든 두 토막 수 ('q~~7.8~~9')
  echo x > "$(JDOF)/run_1_of_4_v_7.4.1.log"; run_block "${1:-}"   # 파일 이름은 판독 도구가 받는 꼴 ([A-Za-z0-9_.-]) 안에서
  chk "c26 양성 (GQ P1-2 오탐 막기 — '_' 라벨 · '__init__' · C++ 'std::bad_alloc' · 'std::__cxx11::…<char>' · 강조 · 지움줄 · 태그 · 한글이 든 보통 글 · 파일 이름 'run_1_of_4_v_7.4.1.log' · GS 가드 — 낱말 안 '_' 의 수 · 짝 없는 '~1.5' · '3*0.5' · 끝에만 닿는 '**0.25**' · '\`1.5\`' · 'std::<b>bad</b>_alloc' · 지움줄이 가른 두 토막 'q~~7.8~~9') — 회수" pushed_ok 4
  chk "c26 가드 정보 줄 없음 · 서식 목록 '가드 0' (GT — 가드는 정보라 오탐이 멈춤으로 안 나온다 · 오탐이면 서식 목록 칸만 는다)" no_guard_info; }
c27() { mk_case c27 gbrlx111 510111; touch "$CUR/mock/lsr_noprompt"; run_block "${1:-}"
  chk "c27 양성 (GQ P2 · Codex lsr_ok — ls-remote 를 묻지 않게 (GIT_TERMINAL_PROMPT=0) 부른다 · 아니면 가짜 git 이 끝 코드 47) — 회수" pushed_ok 4; }
c28() { mk_case c28 gbrlx111 510111 under; run_block "${1:-}"
  chk "c28 양성 (GQ P1-2 · '_' 든 집 (ho_me) — 가림 · 누출 검사가 강조 꼴 검사본을 다 봐도 회수 · PP 줄 ~/work/ibb_jobs/…)" pushed_ok 4; }
lsr_neg() {  # $1 = 칸 · $2 = 가짜 git 표지 · $3 = 끝 코드 · $4 = 설명 — ④ 에서 멈춤 · ref 는 받은 SHA 그대로 남기고 알림 (12-18 GQ P2)
  mk_case "$1" gbrlx111 510111; touch "$CUR/mock/$2"; run_block "${MB:-}"
  REF_LEFT=1 chk "$1 음성 (GQ P2 · $4) — ④ 에서 멈춤 · push 안 함 · 원격 바이트 그대로" stopped_at "④" "(ls-remote 못 읽음) 와 다르다"
  chk "$1 그 ref 를 안 지움 (받은 SHA 그대로 · 정리 실패 알림) · 'ls-remote 끝 코드 $3' 을 찍음" eval 'kept_ref "$BASE_SHA" && has "ls-remote 끝 코드 '"$3"'"'; }
n88() { MB=${1:-} lsr_neg n88 lsr_late 128 "Codex lsr_late_err — 맞는 줄을 찍고 끝 코드 128 · 전 판은 파이프 끝 awk 의 종료만 봐 FOK → push"; }
n88b() { MB=${1:-} lsr_neg n88b lsr_broken 0 "Codex lsr_broken_line — 줄 끝에 여분 칸 ' extra' · 전 판은 둘째 칸만 봐 FOK → push"; }
n88c() { MB=${1:-} lsr_neg n88c lsr_twin 0 "Codex lsr_twin — 같은 줄 둘"; }
n88d() { MB=${1:-} lsr_neg n88d lsr_space 0 "탭 대신 빈칸 ('<SHA> refs/heads/…' — 꼴이 다르면 안 읽는다)"; }

# ── 12-18 리뷰 GR (Codex) — P1-1 줄 · 셀 경계 태그 (br · td · th · tr → 빈칸 · 인라인 태그 → 빈 글 검사본) · 강조 CommonMark 꼴 (1,2,1,1) ──
#   Codex A/extra.json · A/render.json 입력 그대로 (03_gb_relax.err 끝 줄) + 같은 갈래 · 음성은 다 ⑤ 에서 멈춤 · 원격 바이트 그대로 · 이 세션 ref 0
GRL() { printf '%s\n' "$1" >> "$(JDOF)/03_gb_relax.err"; }   # 03_gb_relax.err 끝에 한 줄 (Codex gr_extra 꼴)
n89() { MB=${1:-} neg n89 gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 · 줄 경계 '<br>' + 토막 안 '<b>' — 태그를 다 지우면 숫자 라벨이 주소에 붙는다 (Codex break_prefix)" GRL '111<br><b>192.0.</b>2.8'; }
n89b() { MB=${1:-} neg n89b gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 · 표 옆 칸의 주소 (Codex table_bold)" GRL '<table><tr><td>111</td><td>192.0.<b>2.8</b></td></tr></table>'; }
n89c() { MB=${1:-} neg n89c gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 · 인라인 태그 라벨 + '<br>' + '<strong>' (Codex tag_break)" GRL '<span>111</span><br>192.0.<strong>2.8</strong>'; }
n89d() { MB=${1:-} neg n89d gbrlx111 510111 "⑤" "${ACF}03_gb_relax.err:" "GR P1-1 · 표 옆 칸의 시험 계정 (Codex table_user)" GRL '<table><tr><td>111</td><td>IBB<b>TEST</b>USER</td></tr></table>'; }
n89e() { MB=${1:-} neg n89e gbrlx111 510111 "⑤" "${HSF}03_gb_relax.err:" "GR P1-1 · 표 옆 칸의 시험 호스트 이름 (Codex table_host)" GRL '<table><tr><td>111</td><td>IBB<b>TEST</b>LOGIN</td></tr></table>'; }
n89f() { MB=${1:-} neg n89f gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 · 밑줄 라벨 + 토막 안 '**' + 끝 '_7_' — CommonMark 꼴 ('_' 낱말 밖만 · 나머지 다 지움 · EMS (1,2,1,1)) 로만 보인다 (Codex md_full_v6)" \
  GRL 'job_111_2001:d**b**8:0:0:0:0:0:_7_'; }
n89g() { MB=${1:-} neg n89g gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 · 주석 안의 줄 경계 + 토막 안 태그 (주석 본문 남긴 꼴에서 경계 태그 → 빈칸)" GRL '<!-- 111<br><b>192.0.</b>2.8 -->'; }
n89h() { MB=${1:-} neg n89h gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 · 줄 경계와 주소 사이 주석 '<!--9-->' (주석째 지운 꼴에서 경계 태그 → 빈칸 · 본문 남긴 꼴은 '9192…' 로 붙는다)" GRL '111<br><!--9--><b>192.0.</b>2.8'; }
n89i() { MB=${1:-} neg n89i gbrlx111 510111 "⑤" "${IPF}111<br><i>192.0.<b>2.8.txt(파일 이름)(서식 벗김))" "GR P1-1 · 파일 이름의 줄 경계 태그 + 인라인 태그 (이름엔 '/' 가 없어 닫는 태그 없이)" eval 'echo x > "$(JDOF)/111<br><i>192.0.<b>2.8.txt"'; }
n89j() { MB=${1:-} neg n89j gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 · 강조로 만든 칸 태그 '<**td**>' (강조를 먼저 벗긴 뒤 경계 태그 → 빈칸)" GRL '<**td**>111</td><**td**>192.0.<**b**>2.8</td>'; }
n89k() { MB=${1:-} neg n89k gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 · 줄 경계 + 토막 안 '<b>' + 안 보이는 글자 U+034F (경계 검사본도 안 보이는 글자를 벗긴 글에서)" GRL "$(printf '111<br><b>192.0.</b>2\315\217.8')"; }
n89l() { MB=${1:-} neg n89l gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 · 머리 칸 '<TH>' · '<Th class=…>' 만 (대소문자 · 속성) + 확장형 IPv6" GRL '<TH>111</TH><Th class="a">2001:d<b>b</b>8:0:0:0:0:0:7</Th>'; }
n89m() { MB=${1:-} neg n89m gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 · 줄 태그 '</tr><tr>' 만" GRL '111</tr><tr>192.0.<b>2.8</b>'; }
n89n() { MB=${1:-} neg n89n gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 · 대문자 · 스스로 닫는 '<BR/>' + '<i>'" GRL '111<BR/><i>192.0.</i>2.8'; }
n89o() { MB=${1:-} neg n89o gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 · 속성 든 칸 태그 '<td class=…>' 만 (낱말 사이가 아니라 낱말 밖 태그만 지운 꼴로는 안 보인다)" GRL '111<td class="x"><i>192.0.</i>2.8'; }
n89p() { MB=${1:-} neg n89p gbrlx010r1 510113 "⑤" "${IPF}02_open_relax_r1.out:" "GR P1-1 · Codex break_prefix 를 010r1 단계 출력 끝에 (영수증 맞춤)" \
  eval 'J0=$(JDOF); echo "     111<br><b>192.0.</b>2.8" >> "$J0/02_open_relax_r1.out"; fixrc "$J0/02_open_relax_r1.receipt"'; }
n89q() { MB=${1:-} neg n89q gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GQ P1-2 갈래 · 낱말 사이 인라인 태그 '<i>' + 토막 안 '<b>' (낱말 밖 태그만 지운 꼴로만 보인다 — 경계 검사본은 '<i>' 를 지운다)" GRL '111<i>192.0.<b>2.8</b>'; }
n89r() { MB=${1:-} neg n89r gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GQ P1-2 갈래 · '*' 라벨 + 토막 안 '__' ('*' 만 남기고 다 지운 꼴로만 보인다 — CommonMark 꼴 (1,2,1,1) 은 '*' 를 다 지운다)" GRL 'job*111*192.1__0__0.2.8'; }
c29() { mk_case c29 gbrlx111 510111
  printf '%s\n' '<table><tr><td>111</td><td>ready <b>now</b></td></tr></table>' '111<br><b>done</b>' \
    '<TABLE><TR><TH>step</TH><Th class="e">E (Ry)</Th></TR><tr><td>1</td><td>-123.<b>457</b></td></tr></TABLE>' \
    'rank 0<BR/>rank 1<br class="x" />done · job_111_rank_**4**_of_8 · run_7_**ok**_ · a_b**c**_d 1.2.3 · std::<br>vector' >> "$(JDOF)/03_gb_relax.err"
  run_block "${1:-}"
  chk "c29 양성 (GR P1-1 오탐 막기 — Codex table_clean · break_clean · 주소 없는 표 (머리 칸 · 대소문자 · 속성 · 수) · 줄 경계 태그 사이 보통 수 · '<BR/>' · '<br … />' · 밑줄 라벨 + '**' (CommonMark 꼴) · C++ 이름 + '<br>' · GS — 조각에 닿는 '0.25<br/>0.47' 칸은 g02 로) — 회수" pushed_ok 4; }

# ── 12-18 리뷰 GR 둘째 고침 — 블록 태그도 경계 (br · pre + CommonMark 0.31.2 HTML 블록 시작 조건 6 의 이름 62 개 · θ 회수기와 같은 목록) · 이름이 그대로일 때만 · 그 밖은 인라인 ──
#   음성은 라벨과 주소 사이에 그 블록 태그만 (낱말 밖 자리 — 낱말 밖 태그만 지운 꼴로는 안 보인다) · ⑤ 에서 멈춤 · 원격 바이트 그대로 · 이 세션 ref 0
n90() { MB=${1:-} neg n90 gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 둘째 · '<div>' 로 갈린 줄 + 토막 안 '<b>'" GRL '<div>111</div><div>192.0.<b>2.8</b></div>'; }
n90b() { MB=${1:-} neg n90b gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 둘째 · '<p>' 문단" GRL '<p>111</p><p>192.0.<b>2.8</b></p>'; }
n90c() { MB=${1:-} neg n90c gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 둘째 · '<ul>' 안 '<li>' 사이 (라벨과 주소 사이는 '<li>' 만)" GRL '<ul><li>111</li><li>192.0.<b>2.8</b></li></ul>'; }
n90d() { MB=${1:-} neg n90d gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 둘째 · 머리 '<h2>' 뒤" GRL '<h2>111</h2><b>192.0.</b>2.8'; }
n90e() { MB=${1:-} neg n90e gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 둘째 · '<table><tbody>' (칸 태그 없이)" GRL '111<table><tbody><b>192.0.</b>2.8</tbody></table>'; }
n90f() { MB=${1:-} neg n90f gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 둘째 · '<pre>' (시작 조건 1 · 목록에 따로 넣음)" GRL '<pre>111</pre><pre>192.0.<b>2.8</b></pre>'; }
n90g() { MB=${1:-} neg n90g gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 둘째 · '<blockquote>'" GRL '111<blockquote><b>192.0.</b>2.8</blockquote>'; }
n90h() { MB=${1:-} neg n90h gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 둘째 · 스스로 닫는 '<hr/>'" GRL '111<hr/><b>192.0.</b>2.8'; }
n90i() { MB=${1:-} neg n90i gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 둘째 · 대문자 · 속성 '<DIV CLASS=\"row\">' · 따옴표 없는 속성 '<Div class=row>'" GRL '<DIV CLASS="row">111</DIV><Div class=row>192.0.<b>2.8</b></Div>'; }
n90j() { MB=${1:-} neg n90j gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 둘째 · 이름 그대로 — '<param …>' (목록의 'p' 와 다른 이름 · 목록에 있다)" GRL '111<param name="x"><b>192.0.</b>2.8'; }
n90k() { MB=${1:-} neg n90k gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 둘째 · 이름 그대로 — '<colgroup>' (목록의 'col' 과 다른 이름 · 목록에 있다)" GRL '111<colgroup><b>192.0.</b>2.8'; }
n90l() { MB=${1:-} neg n90l gbrlx111 510111 "⑤" "${IPF}03_gb_relax.err:" "GR P1-1 둘째 · 이름 그대로 — 대문자 · 속성 · 스스로 닫는 '<COL span=\"2\"/>'" GRL '111<COL span="2"/><b>192.0.</b>2.8'; }
c30() { mk_case c30 gbrlx111 510111
  printf '%s\n' '<p>1</p><p>2</p><ul><li>3</li></ul><h2>4</h2><hr/>6<pre>7</pre><blockquote>9</blockquote><div>10</div><table><tbody><tr><td>11</td></tr></tbody></table>' \
    '<PARAM name="a"/>12<colgroup><col span="2"/></colgroup>13 · <dl><dt>14</dt><dd>15</dd></dl> · <section>v 7</section><footer>2026.12</footer>' >> "$(JDOF)/03_gb_relax.err"   # 12-21 GS — 조각 (두 토막 수) 에 닿는 칸 · 인라인 붙임 줄은 g03 (가드만) 으로
  run_block "${1:-}"
  chk "c30 양성 (GR P1-1 둘째 오탐 막기 — 목록의 블록 태그 (p · ul · li · h2 · hr · pre · blockquote · div · table · tbody · param · colgroup · col · dl · dt · dd · section · footer) 로 갈린 보통 수 (정수 · GS 가드에 안 닿는 꼴)) — 회수" pushed_ok 4; }


# ── 12-21 리뷰 GS (Codex · agy ⚑보조 · 처분표 claude_GS_reconcile) — 사용자 12-21 '셋 다 권고대로' ──
#   S1 화면 기준 보기 (지금 BRK 보기 유지 + 숨김 상자 · 안 보이는 17 · 화면 블록 57) · S2 강조 차례 ('o' · 짝 '__x__' 'p') · S3 링크 벗김 (괄호 짝 · 제목 · <목적지> · 그림 · 참조 · 줄임 —
#   안 풀리는 '](' · 여러 줄 · LCAP 넘는 제목은 못 읽은 서식) · S8 FF · VT · NEL 띄움 꼴 · S15 원시 HTML · HTML5 속성 꼴 · S16 파일 이름 인계 꼴 · S17 '+ w' · NFKC · 문자 참조 ·
#   S9 부른 셸 IFS (서브셸 머리 되돌림 · 명시 read · h64 · 증명 다시 대조) · 가드 (사용자 ③ — 서식 자리가 주소 꼴 조각 · 이름 조각에 닿으면 멈춤 · 파일:줄만)
#   음성은 다 ⑤ (h64 S/… 는 ③) 에서 멈춤 · 원격 바이트 그대로 · 이 세션 ref 0 — 보기 라벨과 가드 라벨을 따로 본다 (보기를 끈 변이 · 가드를 끈 변이가 다 빨개지게)
GDF='서식이 주소 꼴 · 이름 조각에 닿아 있다 — 다 못 푸는 서식 (정보 — 서식 목록에 넣음 · 사람이 본다) (파일:줄 '
NMF="회수 파일 이름이 인계 규약 꼴 ([A-Za-z0-9_.-] · 앞 '-' · '.' 아님) 이 아니다 — 판독이 거부한다 (회수 안 함 · 원본은 잡 폴더에 그대로) (파일:줄 "
E='03_gb_relax.err:'
gs() {  # $1 칸 · $2 보기 라벨 + 자리 (빈칸 = 보기는 안 멈춤 · '${UNP}…' = 못 읽은 서식 (12-21 GT 정보)) · $3 가드 자리 (빈칸 = 안 봄) · $4 설명 · 나머지 = 손댈 명령
  local id=$1 vf=$2 gf=$3 msg=$4; shift 4   #   12-21 GT — 보기 라벨 (주소 · 이름 · 홈 · 이름 꼴) 은 ⑤ 에서 멈춤 · 가드 · 못 읽은 서식은 멈추지 않고 '⚠' 줄 + 서식 목록 (회수 커밋까지 · push 안 함)
  mk_case "$id" gbrlx111 510111; "$@"; run_block "${MB:-}"
  case $vf in
    "") chk "$id 서식 목록 (GS → GT · $msg) — 멈추지 않고 회수 커밋 (push 안 함) · 그 줄이 서식 목록에 뜸" collected_listed "$gf";;
    "$UNP"*) chk "$id 못 읽은 서식 (GS → GT 정보 · $msg) — 회수 커밋 (push 안 함) · '⚠ 못 읽은 서식' 줄 · 서식 목록에 뜸" info_listed "$vf" "${vf#"$UNP"}";;
    *) chk "$id 음성 (GS · $msg) — ⑤ 에서 '$vf' 로 멈춤 · push 안 함 · 손대지 않음" stopped_at "⑤" "$vf";;
  esac
  [ -z "$gf" ] || chk "$id 가드 (GS → GT 정보 · $msg) — '⚠ 서식이 주소 꼴 · 이름 조각에 닿아 있다 … $gf'" has "⚠ ${GDF}$gf"; }
gonly() {  # 가드만 (12-21 GT 정보) — 멈추지 않고 회수 커밋 · '⚠' 가드 줄 · 서식 목록 · 보기 라벨 (IP · 계정 · 호스트 · 홈) 은 안 나옴 (보기 오탐 없음)
  collected_ok && has "⚠ ${GDF}$1" && listed "$1" || { echo "      가드 정보 줄 · 서식 목록 칸 없음"; return 1; }
  ! has "$IPF" && ! has "$ACF" && ! has "$HSF" && ! has "$HMF" || { echo "      보기 라벨이 같이 나왔다 (보기 오탐)"; return 1; }; }
FW() { printf '%s\n' "$1" > "$(JDOF)/$2"; }   # 파일 하나 더 (이름 칸)
# S1 — 경계 태그 · 화면 기준 보기 (Codex P1-1 둘째 · agy P1-1 — 반례 입력 그대로)
n91() { MB=${1:-} gs n91 "${IPF}$E" "$E" "S1 Codex metadata — '<br>' + 토막 안 '<b>' + 안 보이는 '<link …>' (BRK 보기는 '<link>' 를 띄워 주소를 끊는다 · 화면 기준 보기는 지운다)" GRL '111<br><b>192.0.</b><link rel="preload" href="https://example.invalid/">2.8'; }
n91b() { MB=${1:-} gs n91b "${IPF}$E" "$E" "S1 Codex hgroup (BRK 에 없는 화면 블록)" GRL '<hgroup>111</hgroup><hgroup>192.0.<b>2.8</b></hgroup>'; }
n91c() { MB=${1:-} gs n91c "${IPF}$E" "$E" "S1 agy brk_destroy_link_v4" GRL '<div>111</div><div>192.0.<link>2.8</div>'; }
n91d() { MB=${1:-} gs n91d "${IPF}$E" "$E" "S1 agy brk_destroy_param_v4" GRL '<table><tr><td>111</td><td>192.0.<param name="x">2.8</td></tr></table>'; }
n91e() { MB=${1:-} gs n91e "${IPF}$E" "$E" "S1 agy brk_destroy_base_v4" GRL '<div>111</div><div>192.0.<base>2.8</div>'; }
n91f() { MB=${1:-} gs n91f "${IPF}$E" "$E" "S1 agy brk_destroy_track_v4" GRL '<table><tr><td>111</td><td>192.0.<track>2.8</td></tr></table>'; }
n91g() { MB=${1:-} gs n91g "${IPF}$E" "$E" "S1 agy brk_destroy_col_v4" GRL '<table><tr><td>111</td><td>192.0.<col>2.8</td></tr></table>'; }
n91h() { MB=${1:-} gs n91h "${IPF}$E" "$E" "S1 agy brk_destroy_colgroup_v4" GRL '<table><tr><td>111</td><td>192.0.<colgroup>2.8</td></tr></table>'; }
n91i() { MB=${1:-} gs n91i "${IPF}$E" "$E" "S1 agy brk_destroy_head_v4" GRL '<div>111</div><div>192.0.<head>2.8</div>'; }
n91j() { MB=${1:-} gs n91j "${IPF}$E" "$E" "S1 agy brk_destroy_basefont_v4" GRL '<div>111</div><div>192.0.<basefont>2.8</div>'; }
n91k() { MB=${1:-} gs n91k "${IPF}$E" "$E" "S1 agy brk_destroy_link_v6" GRL '<table><tr><td>111</td><td>2001:db8:0:0:0:0:0:<link>7</td></tr></table>'; }
n91l() { MB=${1:-} gs n91l "${ACF}$E" "$E" "S1 agy brk_destroy_link_user (시험 계정)" GRL '<table><tr><td>111</td><td>IBB<link>TESTUSER</td></tr></table>'; }
n91m() { MB=${1:-} gs n91m "${HSF}$E" "$E" "S1 agy brk_destroy_param_host (시험 호스트 이름)" GRL '<table><tr><td>111</td><td>IBB<param name="a">TESTLOGIN</td></tr></table>'; }
n91n() { MB=${1:-} gs n91n "${IPF}$E" "$E" "S1 agy brk_destroy_br_link" GRL '111<br/><i>192.0.</i><link>2.8'; }
n91o() { MB=${1:-} gs n91o "${IPF}$E" "$E" "S1 agy brk_destroy_opt_v4 ('<select>' 밖 option)" GRL '<div>111</div><div>192.0.<option>2.8</option></div>'; }
n91p() { MB=${1:-} gs n91p "${IPF}$E" "$E" "S1 agy brk_destroy_title_v4 (숨김 상자 title — 빈 글 꼴)" GRL '<div>111</div><div>192.0.<title>x</title>2.8</div>'; }
n91q() { MB=${1:-} gs n91q "${IPF}$E" "$E" "S1 agy cond1_style_v4 (숨김 상자 내용째)" GRL '<style>111</style><b>192.0.</b>2.8'; }
n91r() { MB=${1:-} gs n91r "${IPF}$E" "$E" "S1 agy cond1_script_v4" GRL '<script>111</script><b>192.0.</b>2.8'; }
n91s() { MB=${1:-} gs n91s "${IPF}$E" "$E" "S1 agy cond1_textarea_v4 (화면 블록)" GRL '<textarea>111</textarea><b>192.0.</b>2.8'; }
n91t() { MB=${1:-} gs n91t "${ACF}$E" "$E" "S1 agy cond1_style_user" GRL '<style>111</style>IBB<b>TEST</b>USER'; }
n91u() { MB=${1:-} gs n91u "${HSF}$E" "$E" "S1 agy cond1_script_host" GRL '<script>111</script>IBB<b>TEST</b>LOGIN'; }
n91v() { MB=${1:-} gs n91v "${IPF}$E" "$E" "S1 agy html5_template_v4" GRL '<template>111</template><b>192.0.</b>2.8'; }
n91w() { MB=${1:-} gs n91w "${IPF}$E" "$E" "S1 agy html5_noscript_v4" GRL '<noscript>111</noscript><b>192.0.</b>2.8'; }
n91x() { MB=${1:-} gs n91x "${IPF}$E" "$E" "S1 agy html5_hgroup_v4" GRL '<hgroup>111</hgroup><b>192.0.</b>2.8'; }
n91y() { MB=${1:-} gs n91y "${IPF}$E" "$E" "S1 agy html5_xmp_v4" GRL '<xmp>111</xmp><b>192.0.</b>2.8'; }
n91z() { MB=${1:-} gs n91z "${IPF}$E" "$E" "S1 agy html5_listing_v4" GRL '<listing>111</listing><b>192.0.</b>2.8'; }
n92() { MB=${1:-} gs n92 "${IPF}$E" "$E" "S1 agy html5_select_v4" GRL '<select>111</select><b>192.0.</b>2.8'; }
n92b() { MB=${1:-} gs n92b "${IPF}$E" "$E" "S1 agy html5_button_v4" GRL '<button>111</button><b>192.0.</b>2.8'; }
n92c() { MB=${1:-} gs n92c "${IPF}$E" "$E" "S1 agy html5_img_sep_v4" GRL '<span>111</span><img src="x"><b>192.0.</b>2.8'; }
n92d() { MB=${1:-} gs n92d "${IPF}$E" "$E" "S1 agy html5_input_sep_v4" GRL '<span>111</span><input><b>192.0.</b>2.8'; }
n92e() { MB=${1:-} gs n92e "${IPF}$E" "$E" "S1 agy html5_svg_v4" GRL '<svg>111</svg><b>192.0.</b>2.8'; }
n92f() { MB=${1:-} gs n92f "" "$E" "S1 agy html5_wbr_v4 (줄바꿈 기회 — 보기는 붙여 봐서 못 봄 · 가드만)" GRL '<span>111</span><wbr><b>192.0.</b>2.8'; }
# S2 — 강조 차례 (Codex P1-1 첫째 · agy P2-2)
n93() { MB=${1:-} gs n93 "${IPF}$E" "$E" "S2 Codex code_label — 백틱을 먼저 벗긴 뒤 낱말 안 '_' ('o' 꼴)" GRL 'job_111_`2001:d`b8:0:0:0:0:0:_7_'; }
n93b() { MB=${1:-} gs n93b "${IPF}job_111_\`2001:d\`b8:0:0:0:0:0:_7_.log(파일 이름)(서식 벗김)" "job_111_\`2001:d\`b8:0:0:0:0:0:_7_.log(파일 이름)" "S2 Codex code_filename (파일 이름)" \
  eval 'echo x > "$(JDOF)/job_111_\`2001:d\`b8:0:0:0:0:0:_7_.log"'; }
n93c() { MB=${1:-} gs n93c "${IPF}$E" "$E" "S2 Codex strike_label — '~~' 를 먼저 벗긴 뒤 낱말 안 '_'" GRL 'job_111_~~2001:d~~b8:0:0:0:0:0:_7_'; }
n93d() { MB=${1:-} gs n93d "${IPF}$E" "$E" "S2 agy ems_tag_under_v6 — 태그 안 짝 '__b__' ('p' 꼴)" GRL '<b>111</b>_<i>2001</i>:d<b>__b__</b>8:0:0:0:0:0:7'; }
n93e() { MB=${1:-} gs n93e "${ACF}$E" "$E" "S2 agy ems_tag_under_user — 짝 '__TEST__' + 라벨 '_'" GRL '<b>111</b>_<i>IBB</i><b>__TEST__</b>USER'; }
n93f() { MB=${1:-} gs n93f "${HSF}$E" "$E" "S2 agy ems_tag_under_host" GRL '<b>111</b>_<i>IBB</i><b>__TEST__</b>LOGIN'; }
# S3 — 링크 벗김 (agy P1-3 · Codex P1-1 plain_link · entity) + θ 판 반례 꼴 (Codex P1-2 · agy P1-5–P1-8 — 2 단계도 멈춰야)
n94() { MB=${1:-} gs n94 "${IPF}$E" "$E" "S3 agy md_link_simple" GRL 'peer [192.0.](https://example.invalid)2.8'; }
n94b() { MB=${1:-} gs n94b "${IPF}$E" "$E" "S3 agy md_link_paren (괄호 짝 목적지)" GRL 'peer [192.0.](https://example.invalid/v(1))2.8'; }
n94c() { MB=${1:-} gs n94c "${IPF}$E" "$E" "S3 agy md_link_ref (이름 참조)" eval 'printf "peer [192.0.][r]2.8\n\n[r]: https://example.invalid\n" >> "$(JDOF)/03_gb_relax.err"'; }
n94d() { MB=${1:-} gs n94d "${IPF}$E" "$E" "S3 agy md_link_img (그림)" GRL 'peer ![192.0.](https://example.invalid/a.png)2.8'; }
n94e() { MB=${1:-} gs n94e "${IPF}$E" "$E" "S3 Codex plain_link (줄 경계 + 링크)" GRL '111<br>[192.0.](https://example.invalid)2.8'; }
n94f() { MB=${1:-} gs n94f "${ACF}$E" "$E" "S3 agy md_link_user" GRL 'peer [IBB](https://example.invalid)TESTUSER'; }
n94g() { MB=${1:-} gs n94g "${HSF}$E" "$E" "S3 agy md_link_host" GRL 'peer [IBB](https://example.invalid)TESTLOGIN'; }
n94h() { MB=${1:-} gs n94h "${IPF}$E" "$E" "S3 agy md_link_v6" GRL 'peer [2001:db8:](https://example.invalid)0:0:0:0:0:7'; }
n94i() { MB=${1:-} gs n94i "${IPF}$E" "$E" "S3 agy md_link_short_v6" GRL 'peer [2001:db8:](https://example.invalid):7'; }
n94j() { MB=${1:-} gs n94j "${IPF}peer_[192.0.](x)2.8.txt(파일 이름)(서식 벗김)" "peer_[192.0.](x)2.8.txt(파일 이름)" "S3 agy md_link_filename (파일 이름)" eval 'echo x > "$(JDOF)/peer_[192.0.](x)2.8.txt"'; }
n94k() { MB=${1:-} gs n94k "${IPF}$E" "$E" "S3 줄임 참조 + 정의" eval 'printf "peer [192.0.]2.8\n\n[192.0.]: https://example.invalid\n" >> "$(JDOF)/03_gb_relax.err"'; }
n94l() { MB=${1:-} gs n94l "${IPF}$E" "$E" "S3 접은 참조 '[…][]' + 정의" eval 'printf "peer [192.0.][]2.8\n\n[192.0.]: https://example.invalid\n" >> "$(JDOF)/03_gb_relax.err"'; }
n94m() { MB=${1:-} gs n94m "${IPF}$E" "$E" "S3 Codex 문자 참조 섞인 링크 ('&period;')" GRL '111<br>[192.0.](https://example.invalid)2&period;8'; }
n94n() { MB=${1:-} gs n94n "${IPF}$E" "$E" "Codex entity — 토막 안 '&period;'" GRL '111<br>192.0.<b>2&period;8</b>'; }
n95() { MB=${1:-} gs n95 "${IPF}$E" "$E" "S3 Codex P1-2 — 제목 안 미끼 '[x](' (바깥 링크가 먼저 닫힌다)" GRL 'peer [192.0.](v "[x](a(b)")2.8'; }
n95b() { MB=${1:-} gs n95b "${IPF}$E" "$E" "S3 agy P1-5 교차 구간 (큰따옴표 제목)" GRL 'peer [192.0.](https://example.invalid "a [b]((c")2.8))'; }
n95c() { MB=${1:-} gs n95c "${IPF}$E" "$E" "S3 agy P1-5 (작은따옴표 제목)" GRL "peer [192.0.](https://example.invalid 'a [b]((c')2.8))"; }
n95d() { MB=${1:-} gs n95d "${IPF}$E" "$E" "S3 agy P1-5 ('<' 미끼)" GRL 'peer [192.0.](https://example.invalid "a [b](<c")2.8>))'; }
n95e() { MB=${1:-} gs n95e "${IPF}$E" "$E" "S3 agy P1-5 IPv6" GRL 'peer [2001:db8:](https://example.invalid "a [b]((c"):77))'; }
n95f() { MB=${1:-} gs n95f "${ACF}$E" "$E" "S3 agy P1-5 계정 (가드도 앞 링크 목적지 안 '](' 는 건너뛴다)" GRL 'peer [IBB](https://example.invalid "a [b]((c")TESTUSER))'; }
n95g() { MB=${1:-} gs n95g "${HSF}$E" "$E" "S3 agy P1-5 호스트 이름" GRL 'peer [IBB](https://example.invalid "a [b]((c")TESTLOGIN))'; }
n95h() { MB=${1:-} gs n95h "${IPF}$E" "$E" "S3 LCAP 안 긴 제목 (900 자 · 안에 ')')" GRL "peer [192.0.](https://example.invalid \"$(printf 'a%.0s' $(seq 900)))b\")2.8"; }
n95i() { MB=${1:-} gs n95i "${UNP}$E" "$E" "S3 agy P1-6 · Codex P1-2 — LCAP 넘는 제목 (2,005 자) 은 못 읽은 서식 (대신 읽지 않음)" GRL "peer [192.0.](https://example.invalid \"$(printf 'a%.0s' $(seq 2005)))b\")2.8"; }
n95j() { MB=${1:-} gs n95j "${IPF}$E" "$E" "S3 agy P1-7 — ']' '(' 사이 폭 없는 공백" GRL "$(printf 'peer [192.0.]\342\200\213(https://example.invalid/v(1))2.8')"; }
n95k() { MB=${1:-} gs n95k "${IPF}$E" "$E" "S3 agy P1-7 — 사이 U+034F" GRL "$(printf 'peer [192.0.]\315\217(https://example.invalid/v(1))2.8')"; }
n95l() { MB=${1:-} gs n95l "${IPF}$E" "$E" "S3 Codex P1-2 — 사이 ANSI 색 초기화" GRL "$(printf 'peer [192.0.]\033[0m(https://example.invalid/v(1))2.8')"; }
n95m() { MB=${1:-} gs n95m "" "$E" "S3 agy P1-7 — 사이 '**' (CommonMark 에선 링크 아님 · 가드만 이음)" GRL 'peer [192.0.]**(https://example.invalid/v(1))2.8'; }
n95n() { MB=${1:-} gs n95n "${UNP}$E" "$E" "S3 agy P1-7 — 사이 CR (겹쳐 쓰기)" GRL "$(printf 'peer [192.0.]\r(https://example.invalid/v(1))2.8')"; }
n95o() { MB=${1:-} gs n95o "${UNP}$E" "$E" "S3 agy P1-7 — 전각 '］（' (NFKC 뒤 안 풀리는 '](')" GRL "$(printf 'peer [192.0.]\357\274\275\357\274\210https://example.invalid/v(1))2.8')"; }
n95p() { MB=${1:-} gs n95p "${UNP}$E" "$E" "S3 agy P1-7 — 여러 줄 목적지" eval 'printf "peer [192.0.](\nhttps://example.invalid/v(1))2.8\n" >> "$(JDOF)/03_gb_relax.err"'; }
n95q() { MB=${1:-} gs n95q "${UNP}$E" "$E" "S3 agy P1-7 — 여러 줄 제목" eval 'printf "peer [192.0.](https://example.invalid \"a\nb)c\")2.8\n" >> "$(JDOF)/03_gb_relax.err"'; }
n95r() { MB=${1:-} gs n95r "${IPF}$E" "$E" "S3 agy P1-8 — 대괄호 든 링크 글" GRL 'peer [a [b] 192.0.](https://example.invalid/v(1))2.8'; }
n95s() { MB=${1:-} gs n95s "${IPF}$E" "$E" "S3 agy P1-8 — 역슬래시 대괄호" GRL 'peer [\[x\] 192.0.](https://example.invalid/v(1))2.8'; }
n95t() { MB=${1:-} gs n95t "${UNP}$E" "$E" "S3 agy P1-8 — 글 표지 안 ']' (여는 '[' 없는 '](' 는 못 읽은 서식)" GRL 'peer [`]` 192.0.](https://example.invalid)2.8'; }
n95u() { MB=${1:-} gs n95u "${IPF}$E" "$E" "S3 agy P1-8 — 대괄호 든 글 + 이름 참조" eval 'printf "peer [a [b] 192.0.][r]2.8\n\n[r]: https://example.invalid\n" >> "$(JDOF)/03_gb_relax.err"'; }
n95v() { MB=${1:-} gs n95v "${UNP}$E" "$E" "S3 링크 글 안 링크 (CommonMark — 바깥 '](' 는 링크가 아님 · 못 읽은 서식)" GRL 'peer [x [b](c) 192.0.](e)2.8'; }
# S8 — FF · VT · NEL (agy P1-4) · ANSI 커서 (agy 보조 표 — 보기는 ANSI 를 지워 못 봄 · 가드만)
n96() { MB=${1:-} gs n96 "${IPF}$E" "$E" "S8 agy ctl_ff_tag_v4" GRL "$(printf '111\014192.0.<b>2.8</b>')"; }
n96b() { MB=${1:-} gs n96b "${IPF}$E" "$E" "S8 agy ctl_ff_em_v4" GRL "$(printf '111\014192.0.*2.8*')"; }
n96c() { MB=${1:-} gs n96c "${ACF}$E" "$E" "S8 agy ctl_ff_user" GRL "$(printf '111\014IBB*TEST*USER')"; }
n96d() { MB=${1:-} gs n96d "${HSF}$E" "$E" "S8 agy ctl_ff_host" GRL "$(printf '111\014IBB<b>TEST</b>LOGIN')"; }
n96e() { MB=${1:-} gs n96e "${IPF}$E" "$E" "S8 agy ctl_vt_em_v4" GRL "$(printf '111\013192.0.*2.8*')"; }
n96f() { MB=${1:-} gs n96f "${IPF}$E" "$E" "S8 agy ctl_nel_em_v4" GRL "$(printf '111\302\205192.0.*2.8*')"; }
n96g() { MB=${1:-} gs n96g "${IPF}$E" "$E" "S8 agy ctl_ff_in_tag" GRL "$(printf '192.0.<b\014class="x">2.8</b>')"; }
n96j() { MB=${1:-} gs n96j "${IPF}$E" "$E" "S8 FF 가 주소 토막 안 (지움 꼴 보기 · 가드는 제어 글자 자리만으로)" GRL "$(printf 'peer 192.0.\0142.8')"; }
n96k() { MB=${1:-} gs n96k "${IPF}$E" "$E" "ANSI 색이 주소 토막 안 (가드는 ANSI 자리만으로)" GRL "$(printf 'peer 192.0.\033[1m2.8\033[0m')"; }
n96h() { MB=${1:-} gs n96h "" "$E" "agy ansi_cuf_em_v4 (커서 앞으로)" GRL "$(printf '111\033[1C192.0.*2.8*')"; }
n96i() { MB=${1:-} gs n96i "" "$E" "agy ansi_cud_tag_v4 (커서 아래로)" GRL "$(printf '111\033[1B192.0.<b>2.8</b>')"; }
# S15 — 원시 HTML · HTML5 속성 꼴 (agy P2-1 · P1-8 짧은 주석)
n97() { MB=${1:-} gs n97 "${IPF}$E" "$E" "S15 agy cm_pi_v4" GRL '192.0.<?pi?>2.8'; }
n97b() { MB=${1:-} gs n97b "${IPF}$E" "$E" "S15 agy cm_decl_v4" GRL '192.0.<!DOCTYPE x>2.8'; }
n97c() { MB=${1:-} gs n97c "${IPF}$E" "$E" "S15 agy cm_decl_short_v4" GRL '192.0.<!A x>2.8'; }
n97d() { MB=${1:-} gs n97d "${IPF}$E" "$E" "S15 agy cm_cdata_v4" GRL '192.0.<![CDATA[]]>2.8'; }
n97e() { MB=${1:-} gs n97e "${ACF}$E" "$E" "S15 agy cm_pi_user" GRL 'IBB<?pi?>TESTUSER'; }
n97f() { MB=${1:-} gs n97f "${HSF}$E" "$E" "S15 agy cm_decl_host" GRL 'IBB<!A x>TESTLOGIN'; }
n97g() { MB=${1:-} gs n97g "${IPF}192.0.<?pi?>2.8.txt(파일 이름)(서식 벗김)" "192.0.<?pi?>2.8.txt(파일 이름)" "S15 agy cm_pi_filename" eval 'echo x > "$(JDOF)/192.0.<?pi?>2.8.txt"'; }
n97h() { MB=${1:-} gs n97h "${IPF}$E" "$E" "S15 짧은 주석 '<!-->' (전 판은 못 읽은 서식)" GRL 'peer 192.0.<!-->2.8'; }
n97i() { MB=${1:-} gs n97i "${IPF}$E" "$E" "S15 짧은 주석 '<!--->'" GRL 'peer 192.0.<!--->2.8'; }
n97j() { MB=${1:-} gs n97j "${IPF}$E" "$E" "S15 HTML5 '--!>' 닫음" GRL '111<!-- x --!>192.0.<b>2.8</b>'; }
n97k() { MB=${1:-} gs n97k "${IPF}$E" "$E" "S15 agy html5_attr_nospace" GRL '192.0.<b class="x"id="y">2.8</b>'; }
n97l() { MB=${1:-} gs n97l "${IPF}$E" "$E" "S15 agy html5_slash_attr" GRL '192.0.<b/class=x>2.8</b>'; }
n97m() { MB=${1:-} gs n97m "${IPF}$E" "$E" "S15 agy html5_slash_space" GRL '192.0.<b/ >2.8</b>'; }
n97n() { MB=${1:-} gs n97n "" "$E" "agy tag_multiline_inline (줄을 넘는 태그 — 보기는 못 봄 · 가드는 줄 끝 '<b' 가 조각 끝에 닿음)" eval 'printf "192.0.<b\nclass=x>2.8</b>\n" >> "$(JDOF)/03_gb_relax.err"'; }
n97o() { MB=${1:-} gs n97o "${UNP}$E" "$E" "S15 안 닫힌 처리 지시 '<?' (못 읽은 서식)" GRL 'peer 192.0.<?pi 2.8'; }
# S17 — 기본 목록 경계 '+ w' (Codex P3-1 · agy P3-2 — 변이 'w 뺌' 이 빨개져야)
n98() { MB=${1:-} gs n98 "${IPF}$E" "$E" "S17 agy P3-2 — '<b id=* class=_>'" GRL '<td>111</td><td>192.0.<b id=* class=_>2.8</b></td>'; }
n98b() { MB=${1:-} gs n98b "${IPF}$E" "$E" "S17 Codex P3-1 base_present" GRL 'job_111_<b>192.</b>0._2_.8<br><b>111</b>'; }
# NFKC · 문자 참조 · 역슬래시 (처분표 §4 · agy 보조 표)
n99() { MB=${1:-} gs n99 "${IPF}$E" "$E" "NFKC — 전각 물결 (처분표 §4)" GRL "$(printf 'peer 192.0.\357\275\2362.8\357\275\236')"; }
n99b() { MB=${1:-} gs n99b "${IPF}$E" "$E" "문자 참조 '&#46;' (agy ems_entity_dec)" GRL '192&#46;0.2.8'; }
n99c() { MB=${1:-} gs n99c "" "$E" "역슬래시 이스케이프 (agy ems_backslash — 보기는 안 풂 · 가드만)" GRL '192\.0\.2\.8'; }
# S16 — 파일 이름 인계 꼴 (Codex P2-3 · agy P3-1)
n99d() { MB=${1:-} gs n99d "${NMF}notes(1).log(파일 이름)" "" "S16 Codex clean_filename 'notes(1).log' (push 뒤 판독이 거부하던 이름)" FW x 'notes(1).log'; }
n99e() { MB=${1:-} gs n99e "${NMF}-note.txt(파일 이름)" "" "S16 agy dash_filename '-note.txt' (앞 '-')" FW x '-note.txt'; }
# S9 — 부른 셸 IFS (agy P1-2) · sha256 검사 (h64) · 증명 다시 대조 (proof)
ifs_ok() {  # ① 줄 숫자 칸 (스냅숏 파일 N 개 · 홈 경로 가린 파일 K 개 — 'read -r NF K' 가 IFS 로 안 갈림)
  grep -aqE "스냅숏 파일 [0-9]+ 개 \(홈 경로 가린 파일 [0-9]+ 개\)" "$CUR/out.txt" || { echo "      ① 줄 숫자 칸이 깨졌다"; return 1; }; }
c31() { mk_case c31 gbrlx111 510111; run_block "IFS=\$'\\n\\t'"$'\n'"${1:-$BLOCK}"; PPRE="IFS=\$'\\n\\t'"$'\n'
  chk "c31 양성 (GS S9 · agy P1-2 — 부른 셸 IFS=\$'\\n\\t' · 서브셸 머리에서 되돌림 · 명시 read · 증명 4 줄 · 판독 4/4 (전 판은 'OUT_SHA256  raw= red=' 를 push))" pushed_ok 4
  chk "c31 ① 줄 숫자 칸" ifs_ok; }
c32() { mk_case c32 gbrlx111 510111; run_block "IFS=:"$'\n'"${1:-$BLOCK}"; PPRE="IFS=:"$'\n'
  chk "c32 양성 (GS S9 — 부른 셸 IFS=: (전 판은 ③ 에서 멈춤))" pushed_ok 4; chk "c32 ① 줄 숫자 칸" ifs_ok; }
c33() { mk_case c33 gbrlx111 510111; run_block "IFS="$'\n'"${1:-$BLOCK}"; PPRE="IFS="$'\n'
  chk "c33 양성 (GS S9 — 부른 셸 IFS= (빈 값))" pushed_ok 4; chk "c33 ① 줄 숫자 칸" ifs_ok; }
shaf() { echo "$1" > "$CUR/mock/sha_pat"; printf '%s\n' "$2" > "$CUR/mock/sha_out"; echo "${3:-0}" > "$CUR/mock/sha_rc"; }   # 가짜 sha256sum — 그 경로 꼴 · 찍을 글 · 끝 코드
n99f() { MB=${1:-} gs n99f "가린 회수 증명 (redaction_proof.txt) 이 결속 목록 · 가린 사본과 다르다" "" "S9 — sha256sum 이 가린 사본에 꼴은 맞는 다른 값을 찍음 (증명 다시 대조가 세운다)" \
  shaf '*/g/01_rigid_d08p00.out' "$(printf '%064d' 0)  -"; }
n99g() { mk_case n99g gbrlx111 510111; shaf '*/s/PSEUDO_SHA256' "$(printf '%063d' 0)  -"; run_block "${1:-}"
  chk "n99g 음성 (GS S9 h64 — sha256 63 자 (전 판은 '| cut' 로 받아 비교 쪽으로 넘겼다)) — ③ 에서 멈춤" stopped_at "③" "PSEUDO_SHA256 의 sha256 을 못 셌다"; }
n99h() { MB=${1:-} gs n99h "가린 사본 01_rigid_d08p00.out 의 sha256 을 못 셌다" "" "S9 h64 — sha256sum 끝 코드 1 (값은 맞게 찍음 · 전 판은 '| cut' 가 끝 코드를 삼켰다)" \
  shaf '*/g/01_rigid_d08p00.out' REAL 1; }
n99i() { mk_case n99i gbrlx111 510111; shaf '*/s/01_rigid_d08p00.in' "$(printf '%063d' 0)g  -"; run_block "${1:-}"
  chk "n99i 음성 (GS S9 h64 — 64 자인데 16 진 밖 글자) — ③ 에서 멈춤" stopped_at "③" "01_rigid_d08p00.in · 01_rigid_d08p00.out 의 sha256 을 못 셌다"; }
n99j() { MB=${1:-} gs n99j "가린 사본 01_rigid_d08p00.out 의 sha256 을 못 셌다" "" "S9 h64 — 가린 사본 .out 이 링크 (보통 파일 아님)" eval 'touch "$CUR/mock/g_link"'; }
n99k() { MB=${1:-} gs n99k "${UNP}03_gb_relax.err(검사본 512 넘음)" "" "검사본 상한 — FF · 문자 참조 · 전각 · 링크 · 경계 · 화면 블록 · 숨김 상자 · 주석 · 강조 넷 · 짝 '__' 가 한 파일에 다 (서식 조합 > 512 · 실패로 닫힘)" \
  GRL "$(printf 'x\014y &amp; \357\274\241 [a](b) <!-- k --><div>1</div><td>2</td><style>s</style><b>z</b> *a* _b_ ~c~ `d` __e__ **f**')"; }
# 가드만 (보기 오탐 없음 · 가드는 굳은 서식 (꺾쇠) 이 조각에 닿아 멈춤 — c29 · c30 에서 옮김)
g02() { mk_case g02 gbrlx111 510111; GRL '<table><tr><td>2</td><td>0.25<br/>0.47</td></tr></table>'; run_block "${1:-}"
  chk "g02 가드만 (GS · c29 에서 옮김 — 칸 안 '0.25<br/>0.47' (두 토막 수에 태그가 닿음) · 보기는 주소 꼴 아님)" gonly "$E"; }
g03() { mk_case g03 gbrlx111 510111
  printf '%s\n' '<p>1</p><p>2</p><ul><li>3</li></ul><h2>4.5</h2><hr/>6<pre>7.8</pre><blockquote>9</blockquote><div>10</div><table><tbody><tr><td>11</td></tr></tbody></table>' \
    '<PARAM name="a"/>12<colgroup><col span="2"/></colgroup>13 · <dl><dt>14</dt><dd>15.5</dd></dl> · <section>v 7.4.1</section><footer>2026.12</footer>' \
    '111<span><b>192.0.</b>2.8' '111<pre-x><b>192.0.</b>2.8' '111<para><i>192.0.</i>2.8' '111<colx><b>192.0.</b>2.8' '111<h7><b>192.0.</b>2.8' >> "$(JDOF)/03_gb_relax.err"
  run_block "${1:-}"
  chk "g03 가드만 (GS · c30 에서 옮김 — 블록 태그에 닿은 두 토막 수 · 목록에 없는 인라인 태그로 라벨이 붙은 주소 ('111<span><b>192.0.</b>…') — 보기는 화면처럼 붙여 봐 주소 꼴 아님 · 가드는 멈춤)" gonly "$E"; }
c35() { mk_case c35 gbrlx111 510111; echo node456.example.invalid > "$CUR/mock/hostname"; GRL '4*5*6 · 7*8*9'; run_block "${1:-}"
  chk "c35 양성 (GS 가드 — 호스트 이름에 숫자 셋 (node456) · 그 숫자를 강조로 가른 보통 수 '4*5*6' 은 이름 조각으로 안 봄 (숫자만인 조각 뺌))" pushed_ok 4
  chk "c35 가드 정보 줄 없음 · 서식 목록 '가드 0' (GT — 가드는 정보라 오탐이 멈춤으로 안 나온다)" no_guard_info; }


# ── 12-21 GT (GU-A · 사용자 '셋 다 권고대로' · 처분표 claude_GT_reconcile_…) — 회수 블록은 push 안 함 · push 블록 따로 · U1 일대일 · V1 안 바뀐 출력 · V4 부른 셸 옵션 · V8 이름 · 서식 목록 ──
# U1 — 영수증 · 사후 검사 목록 (find 끝 코드 · 가린 사본 따로 열거 · 결속 목록 = 스냅숏 목록 = 가린 사본 목록 · 같은 이름 둘 없음) — Codex J/proof.json partial · error · zero
u01() { MB=${1:-} neg u01 gbrlx111 510111 "③" "영수증 · 사후 검사 목록을 못 읽었다 (find · sort 끝 코드)" "GT U1 Codex P1-1 partial — 목록 find 가 첫 칸만 내고 끝 코드 1 (전 판은 1 개만 묶고 push · 판독이 나머지 셋을 거부)" eval 'touch "$CUR/mock/find_fail"'; }
u01b() { MB=${1:-} neg u01b gbrlx111 510111 "③" "영수증 · 사후 검사 목록을 못 읽었다 (find · sort 끝 코드)" "GT U1 Codex P1-1 error — 목록 find 가 아무것도 안 내고 끝 코드 1" eval 'touch "$CUR/mock/find_err0"'; }
u02() { MB=${1:-} neg u02 gbrlx111 510111 "③" "영수증 · 사후 검사가 결속 목록 · 스냅숏 · 가린 사본에서 일대일이 아니다 (결속 4 · 목록 4 · 스냅숏 4 · 가린 사본 3)" "GT U1 — 가린 사본에서 영수증 하나가 빠짐 (가린 사본을 따로 연다)" eval 'touch "$CUR/mock/g_drop"'; }
u03() { MB=${1:-} neg u03 gbrlx111 510111 "③" "일대일이 아니다 (결속 4 · 목록 4 · 스냅숏 4 · 가린 사본 5)" "GT U1 — 가린 사본에만 영수증 하나 더" eval 'touch "$CUR/mock/g_extra"'; }
u04() { MB=${1:-} neg u04 gbrlx111 510111 "③" "일대일이 아니다 (결속 8 · 목록 8 · 스냅숏 4 · 가린 사본 4)" "GT U1 — 목록 find 가 칸마다 두 번 (같은 이름 둘 · 끝 코드 0)" eval 'touch "$CUR/mock/find_dup"'; }
u05() { MB=${1:-} neg u05 gbrlx111 510111 "③" "일대일이 아니다 (결속 0 · 목록 0 · 스냅숏 4 · 가린 사본 4)" "GT U1 Codex P1-1 zero — 목록 find 가 아무것도 안 내고 끝 코드 0" eval 'touch "$CUR/mock/find_zero"'; }
u06() { MB=${1:-} neg u06 gbrlx111 510111 "③" "일대일이 아니다 (결속 3 · 목록 4 · 스냅숏 4 · 가린 사본 4)" "GT U1 — 결속 목록에서 끝 칸 하나가 빠짐 (일대일 대조 직전 · 묶는 고리가 칸을 흘린 꼴)" eval 'printf "\$d\n" > "$CUR/mock/bound_sed1"'; }
u07() { mk_case u07 gbrlx110 510110; touch "$CUR/mock/find_fail"; run_block "${1:-}"
  chk "u07 음성 (GT U1 — 110 (영수증 3 + 사후 검사 1) 에도 목록 find 가 첫 칸만 내고 끝 코드 1) — ③ 에서 멈춤" stopped_at "③" "영수증 · 사후 검사 목록을 못 읽었다"; }
# V1 — 가림이 안 바꾼 출력 (agy P2-1 — '$HOME' 을 찍기 전에 죽은 단계 · 판독은 OUT_SHA256 직접 일치로 받는다 · 증명 줄은 바뀐 출력만)
early_crash() {  # $1 = 잡 폴더 · $2 = 단계 — 그 출력에서 PP 블록 (홈 경로가 찍히는 곳) 을 뺀다 (PP 를 읽기 전에 죽은 꼴 · 영수증 · 사후 검사 맞춤)
  python3 -B - "$1/$2.out" <<'PY' || return 1
import re, sys
p = sys.argv[1]; s = open(p).read()
t = re.sub(r"     PseudoPot\. #.*?\n\n", "", s, flags=re.S)
assert t != s and "PseudoPot" not in t and "pseudo_local" not in t
open(p, "w").write(t)
PY
  local x; for x in "$1/$2.receipt" "$1/$2.postcheck"; do [ ! -e "$x" ] || fixrc "$x" || return 1; done; }
v01() { mk_case v01 gbrlx110 510110; early_crash "$(JDOF)" 04_open_relax || { echo "      출력 고치기 실패"; return 1; }; run_block "${1:-}"
  chk "v01 양성 (GT V1 agy P2-1 — 110 의 04 (사후 검사) 출력에 홈 경로가 없음 (PP 전에 죽은 꼴) · 안 바뀐 출력은 증명 줄 없이 직접 일치 · 전 판은 ⑤ 'raw = red' 로 멈췄다) — 회수 · push · 증명 3 줄 · 판독 가림 증명 3 + 직접 일치 1" pushed_ok 4 3
  chk "v01 증명에 04 줄 없음 · collect BOUND 줄 '3 줄'" bash -c '! grep -q "^BOUND 04_open_relax" "$1/verify/$2/redaction_proof.txt" && grep -q "redaction_proof.txt 3 줄 = 가림이 바꾼 출력" "$1/verify/$2/collect_510110.txt"' _ "$CUR" "$RAWP/gbrlx110_510110"; }
v02() { mk_case v02 gbrlx111 510111; local J0 x; J0=$(JDOF); for x in 01_rigid_d08p00 02_rigid_d10p00 03_gb_relax 04_open_relax; do early_crash "$J0" "$x" || { echo "      출력 고치기 실패"; return 1; }; done; run_block "${1:-}"
  chk "v02 양성 (GT V1 — 결속 4 출력 다 가림이 안 바꿈 → 증명 파일 없음 · 판독 직접 일치 4)" pushed_ok 4 0; }
# V4 — 부른 셸 옵션 (agy P2-4 — 두 블록 서브셸 머리에서 set +f · shopt -u nocasematch nullglob failglob nocaseglob · unset GLOBIGNORE)
c37() { mk_case c37 gbrlx111 510111; PPRE="shopt -s nocasematch nullglob failglob nocaseglob"$'\n'; run_block "$PPRE${1:-$BLOCK}"
  chk "c37 양성 (GT V4 — 부른 셸 shopt -s nocasematch nullglob failglob nocaseglob · 회수 · push 두 블록 다)" pushed_ok 4; }
c38() { mk_case c38 gbrlx111 510111; PPRE="set -f"$'\n'; run_block "$PPRE${1:-$BLOCK}"; chk "c38 양성 (GT V4 — 부른 셸 set -f · 두 블록 다)" pushed_ok 4; }
c39() { mk_case c39 gbrlx111 510111; PPRE="GLOBIGNORE='*'"$'\n'; run_block "$PPRE${1:-$BLOCK}"; chk "c39 양성 (GT V4 — 부른 셸 GLOBIGNORE='*' · 두 블록 다)" pushed_ok 4; }
n99m() { mk_case n99m gbrlx111 510111; shaf '*/s/PSEUDO_SHA256' "$(printf 'A%.0s' $(seq 64))  -"; run_block "shopt -s nocasematch"$'\n'"${1:-$BLOCK}"
  chk "n99m 음성 (GT V4 agy h64_nocasematch_upperhex — 부른 셸 nocasematch + sha256sum 이 대문자 64 자 · 전 판 h64 의 '[!0-9a-f]' 는 대소문자를 안 가려 받았다) — ③ 에서 '못 셌다' 로 멈춤" \
    stopped_at "③" "PSEUDO_SHA256 의 sha256 을 못 셌다"; }
n99n() { mk_case n99n gbrlx111 510111; run_block "readonly GLOBIGNORE='*'"$'\n'"${1:-$BLOCK}"
  chk "n99n 음성 (GT V4 — 부른 셸의 GLOBIGNORE 가 읽기 전용이면 못 풀어 멈춤 (실패로 닫힘)) — 처음에 멈춤 · push 0 · 원격 그대로 · 손대지 않음" \
    eval 'has "⛔ 부른 셸의 GLOBIGNORE 를 못 풀었다" && has "⛔ 멈췄다" && ! grep -aq "^== " "$CUR/out.txt" && no_push && no_cref && remote_same && untouched'; }
# V8 — 증명 다시 대조의 결속 이름 (agy P3-1 — 같은 영수증 둘 · 줄기 다름 · 앞 '-') · 점 파일 (agy P3-2)
n99l() { MB=${1:-} gs n99l "${NMF}.env(파일 이름)" "" "GT V8 agy P3-2 — 점 파일 '.env' (전 판 NAMEOK 는 앞 '.' 를 받았다)" FW x '.env'; }
v8a() { MB=${1:-} neg v8a gbrlx111 510111 "⑤" "결속 목록 줄 꼴이 틀렸다" "GT V8 agy P3-1 — 결속 목록의 영수증 · 출력 이름이 '-' 로 시작 (증명 다시 대조 직전에 바꿈 · 판독이 거부하는 꼴)" eval 'printf "1s/^/-/\n1s/ / -/\n" > "$CUR/mock/bound_sed"'; }
v8b() { MB=${1:-} neg v8b gbrlx111 510111 "⑤" "영수증 · 사후 검사 줄기 ≠ 출력 줄기 (01_rigid_d08p00.receipt)" "GT V8 agy P3-1 — 영수증 줄기 ≠ 출력 줄기" eval 'printf "1s/ 01_rigid_d08p00.out / 02_rigid_d10p00.out /\n" > "$CUR/mock/bound_sed"'; }
v8c() { MB=${1:-} neg v8c gbrlx111 510111 "⑤" "결속 목록에 같은 영수증이 둘" "GT V8 agy P3-1 — 같은 영수증 줄 둘" eval 'printf "1p\n" > "$CUR/mock/bound_sed"'; }
# 로컬 회수 ref (refs/gbrlx/collect/<이름>_<번호>) — 있으면 ④ 에서 멈춤 · ⑥ 은 없을 때만 만든다 (update-ref 의 옛 값 빈칸)
n101() { mk_case n101 gbrlx111 510111; git -C "$CH/work/Yonghoon-DEM-DFT" update-ref refs/gbrlx/collect/gbrlx111_510111 "$BASE_SHA"; run_block "${1:-}"
  CREF_LEFT=1 chk "n101 음성 (GT — 앞 회 로컬 회수 ref 가 남아 있음) — ④ 에서 멈춤 · 그 ref 를 안 건드림 · push 0" stopped_at "④" "로컬 회수 ref refs/gbrlx/collect/gbrlx111_510111 가 이미 있다 — 지우지 않는다"
  chk "n101 그 ref = 그대로 (받은 판)" test "$(cref_list)" = "refs/gbrlx/collect/gbrlx111_510111 $BASE_SHA"; }
n100() { mk_case n100 gbrlx111 510111; touch "$CUR/mock/cref_race"; run_block "${1:-}"
  CREF_LEFT=1 chk "n100 음성 (GT — ⑥ 대조 뒤 로컬 회수 ref 가 그사이 생김) — ⑥ 에서 '못 만들었다' 로 멈춤 · 덮지 않음 · push 0" stopped_at "⑥" "로컬 회수 ref refs/gbrlx/collect/gbrlx111_510111 를 못 만들었다"
  chk "n100 그 ref = 그사이 생긴 값 그대로 (덮지 않음)" test "$(cref_list)" = "refs/gbrlx/collect/gbrlx111_510111 $BASE_SHA"; }

# ── push 블록 (12-21 GT) — 로컬 회수 커밋 다시 대조 · 내용 지문 D · origin 이 움직였으면 새 끝 위에 같은 회수 폴더로 다시 · 그 SHA 만 ──
MAINR() { echo "$CH/work/Yonghoon-DEM-DFT"; }
cref_c() { git -C "$(MAINR)" rev-parse "refs/gbrlx/collect/${CN}_$CJ"; }
cref_set() { git -C "$(MAINR)" update-ref "refs/gbrlx/collect/${CN}_$CJ" "$1"; }
cmsg() { git -C "$(MAINR)" cat-file commit "$1" | sed '1,/^$/d'; }
ibbct() {  # $1 = tree · $2 = 메시지 · 나머지 = -p 부모 … — ibb 신원 (AN = 작성자 이름 바꿈) 커밋 (시험이 손댄 꼴)
  local t=$1 m=$2; shift 2
  printf '%s\n' "$m" | GIT_AUTHOR_NAME=${AN:-ibb} GIT_AUTHOR_EMAIL=ibb@localhost GIT_COMMITTER_NAME=ibb GIT_COMMITTER_EMAIL=ibb@localhost git -C "$(MAINR)" commit-tree "$t" "$@"; }
tree_with() {  # $1 = 커밋 · $2 = 경로 · $3 = 글 (빈칸 = 그 경로 지움) → 바꾼 tree
  local I=$CUR/tidx
  rm -f "$I"; GIT_INDEX_FILE=$I git -C "$(MAINR)" read-tree "$1" || return 1
  if [ -n "$3" ]; then GIT_INDEX_FILE=$I git -C "$(MAINR)" update-index --add --cacheinfo "100644,$(printf '%s\n' "$3" | git -C "$(MAINR)" hash-object -w --stdin),$2" || return 1
  else GIT_INDEX_FILE=$I git -C "$(MAINR)" update-index --force-remove "$2" || return 1; fi
  GIT_INDEX_FILE=$I git -C "$(MAINR)" write-tree; }
origin_add() {  # $1 = 경로 · $2 = 글 — 다른 세션이 origin 가지에 커밋 하나를 올린 꼴 (회수 뒤 · push 블록 전)
  local P=$CUR/other; rm -rf "$P"; git clone -q -b "$BR" "$CUR/origin.git" "$P" && mkdir -p "$P/$(dirname "$1")" && printf '%s\n' "$2" > "$P/$1" \
    && git -C "$P" add -A && git -C "$P" -c user.name=other -c user.email=other@example.invalid commit -qm "other session: $1" && git -C "$P" push -q origin "$BR"; }
pblock_stop() {  # $1 = 단계 · $2 = ⛔ 문구 조각 — push 블록이 멈춤: push 0 (git push · 받음) · origin 끝 그대로 · 이 세션 ref 0 (REF_LEFT 면 남아도 됨)
  grep -aqF "⛔ 멈췄다" "$CUR/pout.txt" && phas "$2" || { echo "      push 블록 멈춤 줄 · '$2' 없음"; tail -3 "$CUR/pout.txt" | sed 's/^/      │ /'; return 1; }
  [ "$(grep -a '^== ' "$CUR/pout.txt" | tail -1 | cut -c1-6)" = "== $1" ] && ! phas "✅ 회수 push 끝" || { echo "      멈춘 단계 ≠ $1"; return 1; }
  [ "$(cnt "$CUR/mock/pushlog")" = "$PUSH0" ] && [ "$(cnt "$CUR/mock/received")" = "$RECV0" ] || { echo "      push 를 했다"; return 1; }
  [ "$(origin_sha)" = "$PORG" ] && no_sref; }
pcase() {  # $1 칸 · $2 단계 · $3 문구 · $4 설명 · 나머지 = 회수 뒤 · push 전에 손댈 명령 — 회수 (양성) → 손댐 → push 블록 → 멈춤
  local id=$1 st=$2 frag=$3 msg=$4; shift 4
  mk_case "$id" gbrlx111 510111; run_block; chk "$id 회수 (push 블록 전 · 양성)" collected_ok
  "$@"; PUSH0=$(cnt "$CUR/mock/pushlog"); RECV0=$(cnt "$CUR/mock/received"); PORG=$(origin_sha)
  run_push "${PB:-${MPB:-}}" "${PD:-}"
  chk "$id 음성 (GT push 블록 · $msg) — $st 에서 '$frag' 로 멈춤 · push 0 · origin 그대로" pblock_stop "$st" "$frag"; }
pn01() { pcase pn01 "①" "이 회수 꼴이 아니다" "로컬 회수 커밋의 메시지를 바꿔 ref 를 옮김 (내용 지문은 같다)" eval 'c=$(cref_c); cref_set "$(ibbct "$(git -C "$(MAINR)" rev-parse "$c^{tree}")" "tampered message" -p "$(git -C "$(MAINR)" rev-parse "$c^")")"'; }
pn02() { pcase pn02 "①" "로컬 회수 커밋의 내용 지문이 D 와 다르다" "회수 폴더 파일 하나를 바꾼 커밋으로 ref 를 옮김" \
  eval 'c=$(cref_c); cref_set "$(ibbct "$(tree_with "$c" "$RAWP/${CN}_$CJ/03_gb_relax.err" tampered)" "$(cmsg "$c")" -p "$(git -C "$(MAINR)" rev-parse "$c^")")"'; }
pn03() { pcase pn03 "①" "이 회수 꼴이 아니다" "회수 폴더 밖 파일 하나를 더한 커밋으로 ref 를 옮김 (내용 지문은 같다)" \
  eval 'c=$(cref_c); cref_set "$(ibbct "$(tree_with "$c" kb/extra.txt extra)" "$(cmsg "$c")" -p "$(git -C "$(MAINR)" rev-parse "$c^")")"'; }
pn04() { local PD; PD=$(printf '%064d' 0); pcase pn04 "①" "로컬 회수 커밋의 내용 지문이 D 와 다르다" "다른 D (64 자 16 진 · 회수 블록이 찍은 값 아님)" true; }
pn05() { pcase pn05 "①" "로컬 회수 커밋이 없다" "로컬 회수 ref 가 없음 (회수 블록 전 · 이미 push 함)" eval 'git -C "$(MAINR)" update-ref -d "refs/gbrlx/collect/${CN}_$CJ"'; }
pn06() { pcase pn06 "②" "가 origin 에 이미 있다 — 덮지 않는다" "회수 뒤 다른 세션이 같은 회수 폴더를 origin 에 올림" eval 'origin_add "$RAWP/${CN}_$CJ/old.txt" other'; }
pn07() { local PD=FILL_DIGEST; pcase pn07 "①" "내용 지문 D 가 64 자 16 진이 아니다" "셋째 줄 D 자리표시 그대로" true; }
pn08() { local PB=${MPB:-$PBLOCK}; PB=${PB/"$NJD0"/"N=gbrlx999; J=510111; D=FILL_DIGEST"}; pcase pn08 "①" "잡 이름 'gbrlx999' 은 이 블록 대상이 아니다" "이름이 셋 밖" true; }
pn09() { pcase pn09 "①" "이 회수 꼴이 아니다" "작성자만 바꾼 커밋으로 ref 를 옮김 (트리 · 부모 · 메시지 같음)" \
  eval 'c=$(cref_c); cref_set "$(AN=mallory ibbct "$(git -C "$(MAINR)" rev-parse "$c^{tree}")" "$(cmsg "$c")" -p "$(git -C "$(MAINR)" rev-parse "$c^")")"'; }
pn10() { local REF_LEFT=1; pcase pn10 "②" "(ls-remote 못 읽음) 와 다르다" "push 블록의 ls-remote 실패 (원격 가지를 못 읽음 · 받은 ref 는 남기고 알림)" eval 'touch "$CUR/mock/lsr_fail"'
  chk "pn10 push 블록 이 세션 ref 하나 (refs/gbfetch/p510111-…) = 받은 SHA · 정리 실패 알림" pkept_ref; }
pkept_ref() { [ "$(sref_list | wc -l)" = 1 ] && [ "$(sref_list | awk '{print $2}')" = "$BASE_SHA" ] && sref_list | grep -q "^refs/gbfetch/p510111-" && phas "⛔ 이 세션 ref 정리 실패 — refs/gbfetch/p510111-" || { echo "      남은 ref: $(sref_list | tr '\n' ' ')"; return 1; }; }
pn12() { pcase pn12 "①" "로컬 회수 커밋에 부모가 없다" "회수 폴더만 든 뿌리 커밋 (부모 없음 · 내용 지문 같음) 으로 ref 를 옮김" \
  eval 'c=$(cref_c); rm -f "$CUR/tidx2"; GIT_INDEX_FILE=$CUR/tidx2 git -C "$(MAINR)" read-tree --prefix="$RAWP/${CN}_$CJ/" "$c:$RAWP/${CN}_$CJ" && cref_set "$(ibbct "$(GIT_INDEX_FILE=$CUR/tidx2 git -C "$(MAINR)" write-tree)" "$(cmsg "$c")")"'; }
pn14() { pcase pn14 "①" "이 회수 꼴이 아니다" "부모 둘 (병합 · 둘째 부모 = 이 저장소의 남의 커밋) 커밋으로 ref 를 옮김 (트리 · 메시지 같음)" \
  eval 'c=$(cref_c); x=$(ibbct "$(git -C "$(MAINR)" rev-parse "$c^^{tree}")" "foreign local"); cref_set "$(ibbct "$(git -C "$(MAINR)" rev-parse "$c^{tree}")" "$(cmsg "$c")" -p "$(git -C "$(MAINR)" rev-parse "$c^")" -p "$x")"'; }
pp01() { mk_case pp01 gbrlx111 510111; run_block "${1:-}"; local O
  chk "pp01 회수 (push 블록 전 · 양성)" collected_ok
  origin_add litdb/other_session.txt "litdb note" || { chk "pp01 origin 커밋 준비" false; return; }; O=$(origin_sha); RECV0=$(cnt "$CUR/mock/received")
  PBASE=$O PSKIPC=1 chk "pp01 양성 (GT — 회수 뒤 다른 세션이 origin 가지에 커밋을 올림 → push 블록이 새 끝 위에 같은 회수 폴더로 커밋 하나 다시 (내용 지문 같음) → push 한 번)" pushed_ok 4
  chk "pp01 origin 끝의 부모 = 다른 세션 커밋 · 그 파일 그대로 · 끝 ≠ 로컬 회수 커밋 (다시 만든 커밋) · 작성자 ibb · 회수 폴더 = 내용 지문 D" bash -c '
    [ "$(git --git-dir="$1/origin.git" rev-parse "refs/heads/$2^")" = "$3" ] && git --git-dir="$1/origin.git" cat-file -e "refs/heads/$2:litdb/other_session.txt" &&
    grep -aq "origin 이 움직였다" "$1/pout.txt"' _ "$CUR" "$BR" "$O"; }
pp03() { mk_case pp03 gbrlx111 510111; run_block "${1:-}"; local O
  chk "pp03 회수 (push 블록 전 · 양성)" collected_ok
  origin_add litdb/other_session.txt "litdb note" || { chk "pp03 origin 커밋 준비" false; return; }; O=$(origin_sha); RECV0=$(cnt "$CUR/mock/received")
  printf '[user]\n\tname = Real Person\n\temail = real@example.invalid\n[author]\n\tname = Real Author\n\temail = author@example.invalid\n[committer]\n\tname = Real Committer\n\temail = committer@example.invalid\n' > "$CUR/gitconfig"
  XENV=(GIT_CONFIG_GLOBAL="$CUR/gitconfig" GIT_AUTHOR_NAME="Real Person" GIT_AUTHOR_EMAIL=real@example.invalid GIT_COMMITTER_NAME="Real Person" GIT_COMMITTER_EMAIL=real@example.invalid)
  PBASE=$O PSKIPC=1 chk "pp03 양성 (GT — origin 이 움직였고 부른 셸 GIT_AUTHOR_* · GIT_COMMITTER_* · git 설정 user · author · committer 가 있어도 다시 만든 커밋 작성자 · 커미터 = ibb)" pushed_ok 4; }
p00() {  # push 블록 구조 — 첫 줄 set +H · 둘째 줄 '검사용 · run 아님' · 셋째 줄 자리표시 · bash -n · push 한 번 마지막 줄 · 그 SHA 만 · 태그 안 보냄 · 정리 = push 성공에 && · 그 줄 뒤 없음
  local b=$PBLOCK0
  chk "p00 push 블록 구조: 첫 줄 set +H · 둘째 줄 '# 검사용 · run 아님' · 셋째 줄 = '$NJD0' · bash -n 통과" bash -c '[ "$(head -1 <<< "$1")" = "set +H" ] && sed -n 2p <<< "$1" | grep -q "^# 검사용 · run 아님" && [ "$(sed -n 3p <<< "$1")" = "$2" ] && bash -n <(printf "%s\n" "$1")' _ "$b" "$NJD0"
  chk "p00 push 블록 구조: git push 는 마지막 줄에 한 번 · 다시 대조한 SHA (\$PS) 만 · --no-follow-tags · 정리 (로컬 회수 ref 지움 · ✅) 는 push 성공에 && · 그 줄 뒤 없음" bash -c '
    [ "$(grep -c "git -C \"\$MAIN\" push" <<< "$1")" = 1 ] && tail -1 <<< "$1" | grep -qE "^ && git -C \"\\\$MAIN\" push --no-follow-tags origin \"\\\$PS:refs/heads/\\\$B\" && git -C \"\\\$MAIN\" update-ref -d \"\\\$CR\" \"\\\$C\" && echo \"✅ 회수 push 끝 [^\"]*\" \) \|\| \{ echo \"⛔ 멈췄다 — [^\"]*\"; false; \}; \}$"' _ "$b"
  chk "p00 push 블록 구조: 서브셸 머리 (IFS · set +f · shopt -u nocasematch nullglob failglob nocaseglob · GLOBIGNORE) · 이 세션 ref (refs/gbfetch/p\$J-<임시 폴더>) · 받은 SHA = ls-remote 일 때만 · update-ref -d 셋 (끝 정리 · 받은 뒤 · push 뒤 로컬 회수 ref)" bash -c '
    grep -qF "{ ( IFS=\$'"'"' \t\n'"'"' && set +f && shopt -u nocasematch nullglob failglob nocaseglob && { unset GLOBIGNORE 2>/dev/null ||" <<< "$1" && grep -qF "FR=refs/gbfetch/p\$J-\$(printf '"'"'%s'"'"' \"\${TMP##*/}\" | tr -c '"'"'A-Za-z0-9'"'"' '"'"'-'"'"')" <<< "$1" &&
    [ "$(grep -o "update-ref -d" <<< "$1" | wc -l)" = 3 ] && [ "$(grep -o "FOK=1" <<< "$1" | wc -l)" = 1 ] && grep -qF "GIT_TERMINAL_PROMPT=0 git -C \"\$MAIN\" ls-remote origin \"refs/heads/\$B\"" <<< "$1"' _ "$b"
  chk "p00 push 블록 구조: 내용 지문 = 'git ls-tree -r --full-tree <커밋> -- \$DST' 의 sha256 (h64) — 회수 블록 ⑦ 과 같은 명령 · 같은 가지 · 회수 폴더 · 로컬 ref 이름" bash -c '
    grep -qF "git -C \"\$MAIN\" ls-tree -r --full-tree \"\$C\" -- \"\$DST\" > \"\$TMP/lt\"" <<< "$1" && grep -qF "git -C \"\$MAIN\" ls-tree -r --full-tree \"\$NC\" -- \"\$DST\" > \"\$TMP/lt\" && [ -s \"\$TMP/lt\" ] && DG=\$(h64 \"\$TMP/lt\")" <<< "$2" &&
    grep -qF "B=claude/evac-2026-12-16; MAIN=\$HOME/work/Yonghoon-DEM-DFT; DST=db/raw/dem_req03_gb_relax_stage2_2026_12_15/\${N}_\$J; CR=refs/gbrlx/collect/\${N}_\$J" <<< "$1" && grep -qF "CR=refs/gbrlx/collect/\${N}_\$J" <<< "$2"' _ "$b" "$BLOCK0"; }

# ── 서식 목록 (12-21 GT · 사용자 '셋 다 권고대로' — 서식이 든 줄은 사람이 본다 · 정보일 뿐 멈추지 않는다) ──
listedx() { grep -a '^    파일:줄 ' "$CUR/out.txt" | tr ' ' '\n' | grep -qxF -- "$1"; }
f01_ok() { collected_ok && listedx 03_gb_relax.err:11 && listedx 03_gb_relax.err:12 || { echo "      11 · 12 줄이 서식 목록에 없다"; return 1; }
  local k; for k in 1 2 3 4 5 6 7 8 9 10; do ! listedx "03_gb_relax.err:$k" || { echo "      $k 줄이 서식 목록에 떴다"; return 1; }; done; }
fcase_ok() { if has "⛔ 멈췄다"; then stopped_at "⑤" "(파일:줄 03_gb_relax.err:"; else collected_ok && listedx "03_gb_relax.err:$1"; fi; }   # $1 = 반례 첫 줄 번호
lastline_listed() { listedx "03_gb_relax.err:$(wc -l < "$(JDOF)/03_gb_relax.err")"; }
view_ok() {  # 찍힌 'gbv' 함수 · 줄 명령을 ibb 꼴 셸 (같은 가짜 홈) 에서 돌린 결과 = $1 (한 줄)
  local f g; f=$(grep -a "^      gbv() {" "$CUR/out.txt") && g=$(grep -a "^      gbv 03_gb_relax.err " "$CUR/out.txt") || { echo "      보는 법 줄이 없다"; return 1; }
  ( cd "$CH" && env -i HOME="$CH" PATH="/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 bash --norc --noprofile -c "$f"$'\n'"$g" ) > "$CUR/view.txt" 2>&1
  [ "$(cat "$CUR/view.txt")" = "$1" ] && ! grep -aq $'\033' "$CUR/view.txt" || { echo "      보는 법 결과 다름: $(head -c 200 "$CUR/view.txt")"; return 1; }; }
f01() { mk_case f01 gbrlx111 510111
  printf '%s\n' "     iteration #  7     ecut=    80.00 Ry     beta= 0.50" "     estimated scf accuracy    <          0.00000100 Ry" "     PWSCF        :      2h 0m CPU      2h 3m WALL" \
    "started 2026-12-21T12:34:56" "[gpu03:12345:0]: UCX WARN transport rc_mlx5 not available" "[0000:3b:00.0]: NVIDIA A100-PCIE-40GB initialized" "[2026-12-21 06:30:48]: job step started" \
    "     CASE: energy            _new < energy            _old" "Program PWSCF v.7.4.1 starts on synthetic data" "Epoch [12/20] elapsed=0.312s step=0.08" \
    "     scale = 0.25*0.50 + 1.0*2.0" "<qe_version>7.4.1</qe_version>" >> "$(JDOF)/03_gb_relax.err"
  run_block "${1:-}"
  chk "f01 서식 목록 (GT · agy P2-2 · Codex 깨끗한 줄) — 회수 커밋 (push 안 함) · QE · Slurm · UCX '[gpu03:12345:0]: …' · PCIe '[0000:3b:00.0]: …' · '[시각]: …' · QE BFGS 'energy _new < energy _old' (1–10 줄) 은 안 뜸 · 소수 곱셈 '0.25*0.50 + 1.0*2.0' (11) · '<qe_version>…' (12) 은 뜸" f01_ok
  chk "f01 push 블록까지 (서식 목록은 정보 — push 블록은 목록을 안 본다)" pushed_ok 4; }
fcase() {  # $1 칸 · $2 설명 · $3 줄 (printf %b) — 03_gb_relax.err 끝에 반례 꼴 → 회수 블록 → ⑤ 에서 멈춤 (주소 · 이름 · 홈) 또는 회수 커밋 + 그 줄이 서식 목록에
  local id=$1 msg=$2 n0; mk_case "$id" gbrlx111 510111; n0=$(wc -l < "$(JDOF)/03_gb_relax.err"); printf '%b\n' "$3" >> "$(JDOF)/03_gb_relax.err"; run_block "${MB:-}"
  chk "$id 반례 꼴 (GT · $msg) — 멈춤 또는 서식 목록" fcase_ok $((n0 + 1)); }
f03() { MB=${1:-} fcase f03 "Codex P1-2 코드 구간 양끝 빈칸 'peer 192.0.\` 2.8 \`'" 'peer 192.0.` 2.8 `'; }
f03b() { MB=${1:-} fcase f03b "agy P1-A1 문자 참조로 되살린 폭 없는 공백 'peer 192.0.&#x200b;2.8'" 'peer 192.0.&#x200b;2.8'; }
f03c() { MB=${1:-} fcase f03c "agy P1-A2 여러 줄 태그 '192.<b' + 'class=\"x\">0.2.8' (닫는 태그 없음 · 둘째 줄도 목록)" '192.<b\nclass="x">0.2.8'
  chk "f03c 둘째 줄도 서식 목록 (꺾쇠 서식이 걸친 줄)" lastline_listed; }
f03d() { MB=${1:-} fcase f03d "agy P1-A4 비대칭 백틱 + 역슬래시 '111\`\`192\\.0.2.8\`\`\`999'" '111``192\\.0.2.8```999'; }
f03e() { MB=${1:-} fcase f03e "agy P1-A5 HTML5 따옴표 안 '>' + 빈 속성" '192.<b title="a>b" x=>0.2.8'; }
f03f() { MB=${1:-} fcase f03f "agy P1-A5 bogus 끝 태그 '192.</1<1>0.2.8'" '192.</1<1>0.2.8'; }
f03g() { MB=${1:-} fcase f03g "agy P1-A6 Cf 'peer 192.0.\\\\ufff92.8'" 'peer 192.0.\xef\xbf\xb92.8'; }
f03h() { MB=${1:-} fcase f03h "agy P1-A7 '<link><noscript>' + 숫자 이름" '<div>111</div><div>user12<link><noscript>34</noscript></div>'; }
f03i() { mk_case f03i gbrlx111 510111; local n0; n0=$(wc -l < "$(JDOF)/03_gb_relax.err"); printf '%s\n' '> [192.]: https://example.invalid' '' '[192.]0.2.8' >> "$(JDOF)/03_gb_relax.err"; run_block "${1:-}"
  chk "f03i 반례 꼴 (GT · agy P1-A3 인용 안 1 토막 참조 정의 '> [192.]: …' + '[192.]0.2.8') — 회수 커밋 · 정의 줄 · 쓰는 줄 다 서식 목록" eval 'collected_ok && listedx "03_gb_relax.err:$((n0 + 1))" && listedx "03_gb_relax.err:$((n0 + 3))"'; }
f03j() { MB=${1:-} fcase f03j "Codex P2-1 hidden 속성 'I<span hidden>x</span>BBTESTUSER'" 'user I<span hidden>x</span>BBTESTUSER'; }
f03k() { mk_case f03k gbrlx111 510111; local n0; n0=$(wc -l < "$(JDOF)/03_gb_relax.err"); printf '%s\n' '[192.0.' ']: https://example.invalid' '' '[192.0.]2.8' >> "$(JDOF)/03_gb_relax.err"; run_block "${1:-}"
  chk "f03k 반례 꼴 (GT · agy F1 여러 줄 라벨 참조 정의 '[192.0.' + ']: …' + '[192.0.]2.8') — 회수 커밋 · 라벨 끝 줄 · '[' 든 줄 다 서식 목록" eval 'collected_ok && listedx "03_gb_relax.err:$((n0 + 1))" && listedx "03_gb_relax.err:$((n0 + 2))" && listedx "03_gb_relax.err:$((n0 + 4))"'; }
f08() { mk_case f08 gbrlx111 510111; local n; printf 'note A\342\200\213B \033[1mx\033[0m 한글\n' >> "$(JDOF)/03_gb_relax.err"; n=$(wc -l < "$(JDOF)/03_gb_relax.err"); run_block "${1:-}"
  chk "f08 회수 커밋 · 그 줄이 서식 목록에" eval 'collected_ok && lastline_listed'
  chk "f08 보는 법 (GT) — 찍힌 'gbv' 함수 · 줄 명령을 ibb 꼴 셸에서 돌리면 그 줄만 · 폭 없는 공백 · ESC 는 '\\u{…}' 로 · 한글은 그대로 · 날 ESC 없음" \
    view_ok "$n: note A\\u{200b}B \\u{1b}[1mx\\u{1b}[0m 한글"; }
funit() {  # 서식 목록 단위 (회수 블록의 rd.py 를 문서에서 꺼내 가짜 회수 폴더로 · git 없음) — f02 반례 꼴 다 · f04 정보 칸 더하기 · f05 봉인 입력 · f06 collect 값 칸 · f07 상한 · f09 파일 이름
  local b=${1:-$BLOCK} R=$T/funit rc
  rm -rf "$R"; mkdir -p "$R"; rd_src "$b" > "$R/rd.py"
  python3 -I - "$R/rd.py" "$R" "$REPO" > "$R/out.tsv" 2> "$R/err.txt" <<'PY'
import ast, hashlib, json, os, subprocess, sys
rd, root, repo = sys.argv[1:4]
EV = os.path.join(repo, "kb/reviews")
def run(name, text, u, h, home, extra=None, fx=""):
    d = os.path.join(root, name); g = os.path.join(d, "g"); os.makedirs(g)
    open(os.path.join(g, "03_gb_relax.err"), "w", encoding="utf-8", errors="surrogateescape").write("plain line one\n" + text + ("" if text.endswith("\n") else "\n"))
    for n, t in (extra or {}).items():
        open(os.path.join(g, n), "wb").write(t if isinstance(t, bytes) else t.encode("utf-8"))
    env = dict(PATH=os.environ.get("PATH", "/usr/bin:/bin"), HOME=home, LANG="C.UTF-8")
    r = subprocess.run([sys.executable, "-I", rd, "check", "gbrlx111_510111", g, u, "", h], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = r.stdout.decode("utf-8", "replace")
    if fx:
        open(os.path.join(d, "fx"), "a").write(fx)
    r2 = subprocess.run([sys.executable, "-I", rd, "fmt", g, "gbrlx111_510111", os.path.join(d, "fx"), os.path.join(d, "fmt.txt"), "refs/gbrlx/collect/gbrlx111_510111", "db/raw/x/gbrlx111_510111"], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    f = open(os.path.join(d, "fmt.txt"), encoding="utf-8").read() if r2.returncode == 0 and os.path.exists(os.path.join(d, "fmt.txt")) else ""
    ent = set()
    for ln in f.split("\n"):
        if ln.startswith("    파일:줄 "):
            ent.update(ln[len("    파일:줄 "):].split(" "))
    stop = r.returncode == 1 and "⛔" in out
    lines = [k + 2 for k in range(len(text.rstrip("\n").split("\n")))]
    lst = [k for k in lines if "03_gb_relax.err:%d" % k in ent]
    ok_run = r.returncode in (0, 1) and r2.returncode == 0
    return ("stop" if stop else "listed" if lst else "clean") if ok_run else "error", lst, ent, f
def emit(group, name, res, want):
    print("%s\t%s\t%s\t%s" % (group, name, res, want))
A = ("alice", "login01.example.invalid", "/home/alice")
# agy GT gta — probe_02 (109 · 반례) · probe_06 (extra 12 · e2e 11 · 반례) · probe_03 (가짜 경보 43 · 대조 — UCX · PCIe · 시각 셋은 안 떠야)
p2 = json.load(open(os.path.join(EV, "agy_GT_reply_evidence_2026_12_21/gta/probe_02_redteam_bypasses.json")))
for x in p2["results"]:   # G34 'a_b_c' = 낱말 안 '_' (화면 그대로 · 주소 · 이름 없음 — 대조)
    emit("agy_probe02", x["name"], run("a2_" + x["name"], ast.literal_eval(x["payload_repr"]), *A)[0], "any" if x["name"] == "G34_underscore_word_user" else "hit")
p6 = json.load(open(os.path.join(EV, "agy_GT_reply_evidence_2026_12_21/gta/probe_06_e2e_bypasses.json")))
for x in p6["extra_unit"]:
    emit("agy_probe06", x["name"], run("a6_" + x["name"], ast.literal_eval(x["payload_repr"]), *A)[0], "hit")
for x in p6["e2e_bypasses"]:
    emit("agy_probe06", x["case"], run("a6e_" + x["case"], ast.literal_eval(x["payload_repr"]), *A)[0], "hit")
p3 = json.load(open(os.path.join(EV, "agy_GT_reply_evidence_2026_12_21/gta/probe_03_false_positives.json")))
for x in p3["synthetic_all"]:
    nm = x["name"]
    emit("agy_probe03", nm, run("a3_" + nm, ast.literal_eval(x["payload_repr"]), *A)[0], "clean" if nm in ("fp_openmpi_ucx_colon", "fp_pci_bus_bracket_colon", "fp_bracket_timestamp_colon", "qe_header_step", "sacct_normal") else "any")
# Codex GT — C/gt_cases (48 · clean · plain 은 대조) · A/gt_stage2 cases (내용 칸만 · normal · *_clean · valid 는 대조)
c = json.load(open(os.path.join(EV, "codex_GT_reply_evidence_2026_12_21/C/gt_cases.json")))
for nm, x in c["samples"].items():
    want = "any" if nm.startswith("clean") or nm == "reference_clean" else "stop" if nm.startswith("plain") else "hit"
    emit("codex_gt_cases", nm, run("cc_" + nm, x["source"], "synthetic_acct", "syntheticnode", "/home/synthetic")[0], want)
c2 = json.load(open(os.path.join(EV, "codex_GT_reply_evidence_2026_12_21/A/gt_stage2.json")))
for nm, x in c2["cases"].items():
    if x["target"] == "filename":
        continue
    want = "any" if nm in ("normal_ansi", "table_clean", "break_clean", "marked_time", "visible_spacer") else "clean" if nm.startswith("normal") else "hit"
    emit("codex_gt_stage2", nm, run("cs_" + nm, x["input"], "ibbtestuser", "ibbtestlogin", "/home/ibbtestuser")[0], want)
# 처분표 §4 우리 재현 꼴 (보조 — 두 회신 꼴과 겹침)
for nm, t in (("r_code_pad", "peer 192.0.` 2.8 `"), ("r_ent_zwsp", "peer 192.0.&#x200b;2.8"), ("r_ml_tag", '192.<b\nclass="x">0.2.8'), ("r_bt_bs", "111``192\\.0.2.8```999"),
              ("r_html5_q", '192.<b title="a>b" x=>0.2.8'), ("r_bogus", "192.</1<1>0.2.8"), ("r_cf", "peer 192.0.\ufff92.8"), ("r_noscript", "<div>111</div><div>user12<link><noscript>34</noscript></div>"),
              ("r_refdef1", "> [192.]: https://example.invalid\n\n[192.]0.2.8"), ("r_hidden", "peer 192.0.<span hidden>x</span>2.8"), ("r_hidden_user", "user I<span hidden>x</span>BBTESTUSER"),
              ("r_ml_link", "[192.0.](\nhttps://example.invalid)2.8"), ("r_ml_comment", "192.<!-- x > y\n-->0.2.8"), ("r_ml_quote", '192.<b title="x\na>b\nc" >0.2.8'),
              ("r_em_cross", "foo *bar\n192.0*.2.8"), ("r_hard_bs", "192.0.\\\n2.8")):
    emit("reconcile_s4", nm, run("r_" + nm, t, "ibbtestuser", "ibbtestlogin", "/home/ibbtestuser")[0], "hit")
# f04 정보 칸 더하기 (check 의 fx 가 서식이 없는 줄도 목록에 넣는다)
res, lst, ent, f = run("f04", "nothing special here", "ibbtestuser", "ibbtestlogin", "/home/x", fx="03_gb_relax.err\t2\t가드\n")
emit("f04", "fx_merge", "listed" if "03_gb_relax.err:2" in ent and "가드 1" in f else "clean", "listed")
# f05 봉인 입력 (SHA256SUMS 목록 · 바이트 = sha256) 은 내용을 안 봄 · 바이트가 다르면 봄
man = "{\n \"설명\": \"한글 봉인 입력\"\n}\n".encode("utf-8")
sums = ("%s  manifest.json\n" % hashlib.sha256(man).hexdigest()).encode()
res, lst, ent, f = run("f05a", "x", "u1", "h1", "/home/x", extra={"manifest.json": man, "SHA256SUMS": sums})
emit("f05", "sealed_same", "clean" if not [e for e in ent if e.startswith("manifest.json")] else "listed", "clean")
res, lst, ent, f = run("f05b", "x", "u1", "h1", "/home/x", extra={"manifest.json": man + "\ufff9\n".encode(), "SHA256SUMS": sums})
emit("f05", "sealed_changed", "listed" if [e for e in ent if e.startswith("manifest.json")] else "clean", "listed")
# f06 collect 값 칸 (STOPPED · TAINTED · EXIT_LEFT · SKIPPED · '없음' 은 블록 글) · 그 밖 블록 글 줄은 안 봄
col = "JOB=510111 gbrlx111 · 회수 x\nSTOPPED=없음\nTAINTED=없음\nEXIT_LEFT=없음\nSKIPPED=pseudo_local(d) a<b>(d) \nBOUND=0 (영수증 0 · 한글 블록 글)\n"
res, lst, ent, f = run("f06", "x", "u1", "h1", "/home/x", extra={"collect_510111.txt": col})
cl = sorted(e for e in ent if e.startswith("collect_510111.txt"))
emit("f06", "collect_values", "listed" if cl == ["collect_510111.txt:5"] else "wrong:" + ",".join(cl), "listed")
# f07 상한 (200 칸 · '+N 줄 더' · 파일별 수는 다)
res, lst, ent, f = run("f07", "\n".join("x &amp; %d" % i for i in range(250)), "u1", "h1", "/home/x")
emit("f07", "cap", "listed" if "(+50 줄 더)" in f and "파일별 03_gb_relax.err 250" in f and len([e for e in ent if e.startswith("03_gb_relax.err:")]) == 200 else "wrong", "listed")
# f09 파일 이름 (인계 꼴 안의 짝 '_' 강조 — '(파일 이름)' 칸)
res, lst, ent, f = run("f09", "x", "u1", "h1", "/home/x", extra={"__note__.txt": "x\n"})
emit("f09", "name", "listed" if " __note__.txt(파일 이름)" in f else "clean", "listed")
PY
  rc=$?
  chk "funit rd.py 단위 (반례 꼴 · 정보 칸 · 봉인 · collect · 상한 · 이름) 가 끝까지 돈다 (끝 코드 0 · 'error' 칸 없음)" funit_ran "$rc" "$R"
  local gname
  for gname in agy_probe02 agy_probe06 codex_gt_cases codex_gt_stage2 reconcile_s4; do
    chk "f02 반례 꼴 다 ($gname · $(grep -c "^$gname	" "$R/out.tsv") 꼴) — ⑤ 에서 멈춤 (주소 · 이름 · 홈) 또는 서식 목록 칸" fgrp_ok "$R/out.tsv" "$gname"
  done
  chk "f02 대조 — UCX '[gpu03:12345:0]: …' · PCIe '[0000:3b:00.0]: …' · '[시각]: …' · QE 머리 줄 · sacct · Codex normal_* 는 안 뜸 · Codex plain (날 주소 · 이름) 은 멈춤" fctl_ok "$R/out.tsv"
  chk "f04 check 의 정보 칸 (가드 · 못 읽은 서식) 을 서식 목록에 더한다 (서식이 없는 줄도)" grep -q "^f04	fx_merge	listed	" "$R/out.tsv"
  chk "f05 봉인 입력 (SHA256SUMS 목록 · 바이트 = 그 sha256) 은 내용을 안 봄 · 바이트가 다르면 봄" eval 'grep -q "^f05	sealed_same	clean	" "$R/out.tsv" && grep -q "^f05	sealed_changed	listed	" "$R/out.tsv"'
  chk "f06 collect_<번호>.txt 는 잡 폴더에서 온 값 칸만 ('없음' · 블록 글 줄은 안 봄)" grep -q "^f06	collect_values	listed	" "$R/out.tsv"
  chk "f07 서식 목록 상한 200 칸 · '(+N 줄 더)' · 파일별 수는 다" grep -q "^f07	cap	listed	" "$R/out.tsv"
  chk "f09 파일 이름 (인계 꼴 안 짝 '_') — '(파일 이름)' 칸" grep -q "^f09	name	listed	" "$R/out.tsv"
  true; }
funit_ran() { [ "$1" = 0 ] && [ -s "$2/out.tsv" ] && ! grep -q "	error	" "$2/out.tsv" || { echo "      단위 시험이 깨졌다 (끝 코드 $1): $(tail -3 "$2/err.txt")"; return 1; }; }
fgrp_ok() { ! awk -F'\t' -v g="$2" '$1 == g && $4 == "hit" && $3 != "stop" && $3 != "listed" { print "      " $2 " → " $3; bad = 1 } END { exit !bad }' "$1"; }
fctl_ok() { ! awk -F'\t' '($4 == "clean" && $3 != "clean") || ($4 == "stop" && $3 != "stop") { print "      " $1 " " $2 " → " $3 " (기대 " $4 ")"; bad = 1 } END { exit !bad }' "$1"; }

CASES="c01 c02 c03 c04 c05 c06 c07 c08 c09 c10 c11 c12 c13 c14 c15 c16 n01 n02 n03 n04 n05 n06 n07 n08 n09 n10 n11 n12 n13 n14 n15 n16 n17 n18 n19 n20 n21 n22 n23 n24 n25 n26 n27 n28 n29 n30 n31 n32 n33 n34 n35 n36 n37 n38 n39 n39b n40 n41 n42 n43 n44 n45 n46 n47 n48 c17 c18 c19 c20 c21 c22 c23 n49 n50 n51 n52 n53 n54 n55 n56 n57 n58 n58b n58c n59 n59b n60 n60b n61 n61b n62 n63 n63b n64 n64b n64c n65 n66 n67 n68 n68b n68c n69 n70 n70b n70c n70d n70e n71 n72 n73 n73b n73c n74 n75 n76 n76b n77 n77b n77c n78 n78b n79 n79b n79c n79d n80 n80b n80c c24 n81 n81b n81c n81d n82 s01 n83 n83b n83c n83d n83e n83f n83g n83h n83i n83j n83k n83l n84 n84b n84c n84d n84e n84f n84g n84h n84i n85 n85b n85c n85d n85e n85f n85g n85h n85i n86 n86b n86c c25 n87 n87b n87c n87d n87e n87f n87g n87h n87i n87j n87k n87l n87m n87n n87o n87p n87q n87r n87s n87t n87u n87v n87w n87x n87y c26 c27 c28 n88 n88b n88c n88d n89 n89b n89c n89d n89e n89f n89g n89h n89i n89j n89k n89l n89m n89n n89o n89p n89q n89r c29 n90 n90b n90c n90d n90e n90f n90g n90h n90i n90j n90k n90l c30 n91 n91b n91c n91d n91e n91f n91g n91h n91i n91j n91k n91l n91m n91n n91o n91p n91q n91r n91s n91t n91u n91v n91w n91x n91y n91z n92 n92b n92c n92d n92e n92f n93 n93b n93c n93d n93e n93f n94 n94b n94c n94d n94e n94f n94g n94h n94i n94j n94k n94l n94m n94n n95 n95b n95c n95d n95e n95f n95g n95h n95i n95j n95k n95l n95m n95n n95o n95p n95q n95r n95s n95t n95u n95v n96 n96b n96c n96d n96e n96f n96g n96j n96k n96h n96i n97 n97b n97c n97d n97e n97f n97g n97h n97i n97j n97k n97l n97m n97n n97o n98 n98b n99 n99b n99c n99d n99e c31 c32 c33 n99f n99g n99h n99i n99j n99k g02 g03 c35 u01 u01b u02 u03 u04 u05 u06 u07 v01 v02 c37 c38 c39 n99m n99n n99l v8a v8b v8c n101 n100 p00 pn01 pn02 pn03 pn04 pn05 pn06 pn07 pn08 pn09 pn10 pn12 pn14 pp01 pp03 f01 f03 f03b f03c f03d f03e f03f f03g f03h f03i f03j f03k f08 funit"

if [ "$MODE" = --mutate ]; then
  MT=(); MO=(); MN=(); MO2=(); MN2=(); MO3=(); MN3=(); MK=()
  mut() { MT+=("$1"); MO+=("$2"); MN+=("$3"); MO2+=("${4:-}"); MN2+=("${5:-}"); MO3+=("${6:-}"); MN3+=("${7:-}"); MK+=(c); }
  pmut() { mut "$@"; MK[${#MK[@]}-1]=p; }   # 12-21 GT — push 블록 변이 (칸은 회수 블록 원문 · push 블록만 바꿔 MPB 로)   # 바꿀 글 짝 셋까지 (12-21 GS — 보기가 겹쳐 한 보기만 끈 변이는 다른 보기가 잡는다 · 둘 · 셋을 함께 끈다)
  # ① 이름 · 번호 · 봉인 자리 · 계정/호스트/python3 · 큐 · 잡 폴더
  mut n01 '{ [ -n "$I" ] ||' '{ true ||'
  mut n02 '{ printf '\''%s\n'\'' "$J" | grep -qxE '\''[0-9]+'\'' ||' '{ true ||'
  mut n03 '{ printf '\''%s\n'\'' "$EXP" | grep -qxE '\''[0-9a-f]{64}'\'' ||' '{ true ||'
  mut n46 '{ [ -n "$U" ] && [ -n "$HN" ] && command -v python3 >/dev/null ||' '{ true ||'
  mut n46 '[ -n "$U" ] && [ -n "$HN" ] && command' '[ -n "$U" ] && command'                                     # 호스트 이름 빈칸을 안 보면 (누출 검사가 호스트 이름 없이 돈다)
  mut n04 '큐에서 빠진 뒤 다시"; false;; esac' '큐에서 빠진 뒤 다시"; true;; esac'
  mut n05 '{ SQ=$(squeue -u "$U" -h -o "%i") ||' '{ SQ=$(squeue -u "$U" -h -o "%i"; true) ||'
  mut n06 '{ [ -d "$JD" ] ||' '{ true ||'
  # ① 스냅숏 (R1) — 한 번 복사 · 보통 파일만 · EXIT 빼고
  mut n39 ' && [ -z "$(find "$S" -mindepth 1 ! -type f)" ] ||' ' ||'                                              # 복사본에 링크가 섞여도 지나감
  mut n39b '-exec cp -P -t "$S" -- {} + )' '-exec cp -P -t "$S" -- {} + ; true )'                                 # 복사 실패 코드를 버림
  mut c03 'find . -maxdepth 1 -type f ! -name '\''*.EXIT'\'' -exec cp' 'find . -maxdepth 1 -type f -exec cp'      # EXIT 도 복사 (회수에 섞임)
  mut n25 '[ -z "$BIG" ] ||' 'true ||'
  # ① 가림 (R3) — 별칭 · 경계 · 긴 것부터 · 예약 이름 · 봉인 파일
  mut c01 'o = rx.sub(lambda m: tb[m.group(1)], b)' 'o = b'                                                      # 가림을 끄면 ② PP 검사 · ⑤ 누출 검사가 잡는다
  mut c06 'o = rx.sub(lambda m: tb[m.group(1)], b)' 'o = rx.sub(lambda m: tb[m.group(1)], b) if n.endswith(".out") else b' 'sys.exit(1 if [l for l, _ in hit if l not in (gdl, unp)] else 0)' 'sys.exit(0)'   # .out 만 가리고 누출 검사도 끄면 시험이 잡는다 (exit_stop.log)
  mut c10 'h = os.environ.get("HOME", "").rstrip("/")' 'h = os.environ.get("HOME", "")'                           # 끝 '/' 를 남기면 '~scratch' 꼴
  mut c12 'for _ in range(40):' 'for _ in range(0):'                                                             # 링크 중간 경로를 안 셈
  mut c15 'v = {p, rp}' 'v = {p}'                                                                # realpath 를 안 셈 ('..' 링크는 글자로 풀면 틀림)
  mut c13 'for home in [h] + ([ph.rstrip("/")] if ph.rstrip("/").startswith("/") else []):' 'for home in [h]:'   # passwd 홈을 안 셈
  mut c11 '(("", "~"), ("/work", "~/work"), ("/work/ibb_jobs/" + nj, "~/work/ibb_jobs/" + nj))' '(("", "~"), ("/work/ibb_jobs/" + nj, "~/work/ibb_jobs/" + nj))'   # ~/work 링크를 안 셈
  mut c16 '(("", "~"), ("/work", "~/work"), ("/work/ibb_jobs/" + nj, "~/work/ibb_jobs/" + nj))' '(("", "~"), ("/work", "~/work"))'   # 잡 폴더 링크 (RUN_DIR) 를 안 셈
  mut c16 'return sorted(t, key=lambda k: (-len(k), k))' 'return sorted(t)'                                       # 긴 것부터 끄기 (홈 별칭이 잡 폴더 별칭보다 먼저)
  mut n47 'if t.setdefault(x, rep) != rep:' 'if t.setdefault(x, rep) != rep and False:'                            # 두 자리로 풀리는 별칭을 그냥 둠
  mut n31 '+ rb")(?![" + NC + rb"])")' '+ rb")")'                                                                  # 뒤 경계 끄기 (<홈>_other → ~_other)
  mut n40 'rx = re.compile(rb"(?<![" + NC + rb"])(" +' 'rx = re.compile(rb"(" +'                                  # 앞 경계 끄기 (/mirror<홈> → /mirror~)
  mut n36 'r = [n for n in names if re.fullmatch(' 'r = [n for n in [] if re.fullmatch('                          # 예약 이름을 안 봄
  mut n28 'bad = [n for n in ch if re.search(' 'bad = [n for n in [] if re.search('                               # 봉인 · 영수증 파일이 바뀌어도 지나감
  # ① done · STOPPED · 봉인 · PP 목록 (스냅숏에서)
  mut n07 '{ [ -s "$S/done.txt" ] ||' '{ true ||'
  mut n08 '{ [ "$(grep -c . "$S/done.txt")" = 1 ] && [ -n "$DRC" ] ||' '{ true ||'
  mut n09 '{ [ ! -e "$S/STOPPED.txt" ] ||' '{ true ||'
  mut n10 '{ [ "$(grep -c . "$S/STOPPED.txt" 2>/dev/null)" = 1 ] && grep -q '\''^STOP'\'' "$S/STOPPED.txt" ||' '{ true ||'
  mut n11 '[ "$(grep -c . "$S/STOPPED.txt" 2>/dev/null)" = 1 ] && grep' 'true && grep'
  mut n12 'grep -q '\''^STOP'\'' "$S/STOPPED.txt" ||' 'true ||'
  mut n13 '{ ( cd "$S" && sha256sum -c --quiet SHA256SUMS ) ||' '{ true ||'
  mut n14 '{ [ "$(h64 "$S/SHA256SUMS")" = "$EXP" ] ||' '{ true ||'
  mut n15 '{ [ -s "$S/PSEUDO_SHA256" ] ||' '{ true ||'
  # R1 — 스냅숏 대신 잡 폴더를 다시 읽으면 (가림 직후 바꿔치기 = c08 이 잡는다)
  mut c08 'DRC=$(sed -nE '\''s/^RC=([0-9]+) WALL_S=[0-9]+$/\1/p'\'' "$S/done.txt")' 'DRC=$(sed -nE '\''s/^RC=([0-9]+) WALL_S=[0-9]+$/\1/p'\'' "$JD/done.txt")'
  mut c08 '[ "$(grep -c . "$S/done.txt")" = 1 ]' '[ "$(grep -c . "$JD/done.txt")" = 1 ]'
  mut c08 '{ ( cd "$S" && sha256sum -c --quiet SHA256SUMS ) ||' '{ ( cd "$JD" && sha256sum -c --quiet SHA256SUMS ) ||'
  mut c08 'HI=$(h64 "$S/$n.in")' 'HI=$(h64 "$JD/$n.in")'
  mut c08 'HO=$(h64 "$S/$n.out")' 'HO=$(h64 "$JD/$n.out")'
  # ② PP 줄 (R7 블록 쪽)
  mut n16 'bad.append(n)' 'pass'
  mut n37 'ok = ok and p.startswith(w) and' 'ok = ok and'                                                         # 이 잡 폴더 이름을 안 봄 (다른 잡의 pseudo_local 통과)
  mut n43 ' and "/" not in p[len(w):]' ''                                                                         # 한 단 더 들어간 경로 통과
  mut n42 ' and p[len(w):] not in ("", ".", "..")' ''                                                             # pseudo_local/.. 통과
  mut n41 'ok = len(re.findall(rb"PseudoPot\.\s*#", b)) == len(ps)' 'ok = True'                                    # PP 줄 수 대조 끄기
  mut n38 'ps = re.findall(rb"PseudoPot\.[ \t]*#[ \t]*[0-9]+' 'ps = re.findall(rb"PseudoPot\. #[ \t]*[0-9]+' 'rb"PseudoPot\.\s*#"' 'rb"PseudoPot\. #"'   # 빈칸 하나만 읽으면 (둘 다) 'PseudoPot.  #' 줄을 놓친다
  mut n63b 'bl = re.findall(rb"PseudoPot\.[ \t]*#[ \t]*[0-9]+' 'bl = re.findall(rb"PseudoPot\. #[ \t]*[0-9]+'   # 가리기 전 PP 신원도 빈칸 둘 머리를 읽어야 (12-17 GM P1-2)
  # ③ 결속 (스냅숏)
  mut n17 'cmp -s "$TMP/want" "$S/$r" ||' 'true ||'
  mut n19 '"$n" "$DRC" "$HI" "$HPP" "$HO" "$RT"' '"$n" "$(sed -n '\''s/^RC=//p'\'' "$S/$r")" "$HI" "$HPP" "$HO" "$RT"'   # 사후 검사 RC 를 자기 값으로 (done RC 대조 끄기)
  mut n18 '"$n" "$HI" "$HPP" "$HO" "$RT"' '"$n" "$HI" "$HPP" "$HO" "$(sed -n '\''s/^RUNTIME_SHA256=//p'\'' "$S/$r")"'  # 영수증 RUNTIME 을 자기 값으로 (정본 대조 끄기)
  mut n20 '[ -f "$S/$n.in" ] && [ -f "$S/$n.out" ] ||' 'true ||'
  mut n21 'HPP=$(h64 "$S/PSEUDO_SHA256")' 'HPP=$(sed -n '\''s/^PP_SHA256=//p'\'' "$(ls "$S"/*.receipt | head -1)")'   # PP 목록 대조를 영수증 자기 값으로
  mut c01 'printf '\''%s %s %s\n'\'' "$r" "$n.out" "$HO" >> "$TMP/bound"' ':'                                         # 결속 목록을 안 적으면
  mut c02 '"$n" "$DRC" "$HI" "$HPP" "$HO" "$RT"' '"$n" "0" "$HI" "$HPP" "$HO" "$RT"'                                    # 사후 검사 RC 를 0 으로 만들면 c02 가 ③ 에서 선다
  # ④ worktree (R5) · origin
  mut n22 '{ [ ! -e "$W" ] && [ ! -L "$W" ] ||' '{ true ||'
  mut n30 '{ [ ! -e "$W" ] && [ ! -L "$W" ] ||' '{ true ||'
  mut n30 '{ [ ! -e "$W" ] && [ ! -L "$W" ] || {' '{ [ ! -e "$W" ] && [ ! -L "$W" ] || git -C "$MAIN" worktree remove --force "$W" || {'   # 전 판처럼 지우고 가면 (남은 커밋을 잃는다)
  mut n44 ' && [ ! -L "$W" ] ||' ' ||'                                                                            # 끊어진 링크를 못 봄
  mut n23 '{ git -C "$W" show "$BASE:$I/SHA256SUMS" | cmp -s - "$S/SHA256SUMS" ||' '{ true ||'
  mut n24 '{ ! git -C "$W" cat-file -e "$BASE:$DST" 2>/dev/null ||' '{ true ||'
  mut c01 '&& git -C "$W" read-tree "$BASE"' ''                                                                              # 색인이 비면 블록의 색인 검사가 잡는다
  GUARD=$(grep -F '&& { [ -z "$(git -C "$W" diff --cached --name-status HEAD' <<< "$BLOCK" | sed 's/ \\$//')
  mut c01 '&& git -C "$W" read-tree "$BASE"' '' "$GUARD" ' && true'                                                        # 색인 검사도 끄면 시험이 잡는다
  # ⑤ 증명 · RAW · 누출 (R3) · 잡 폴더 = 스냅숏 (R1)
  mut c01 'if [ "$NP" -gt 0 ]; then' 'if false; then'                                                                     # 증명을 안 쓰면 판독이 거부
  mut c05 'if [ "$NP" -gt 0 ]; then' 'if [ "$NP" -ge 0 ]; then'                                                          # 증명 줄 0 이면 증명 파일을 안 쓴다 (v02 · c05)
  mut c01 '"$o" "$h" "$RH"' '"$o" "$h" "$h"'                                             # red 에 원본 값 (12-21 GS — 이제 증명 다시 대조 (proof) 가 ⑤ 에서 세운다)
  mut c01 '"$o" "$h" "$RH"' '"$o" "$RH" "$RH"'                                           # raw 에 가린 값
  mut c01 'RH=$(h64 "$G/$o")' 'RH=$(h64 "$JD/$o")'                                       # red 를 잡 폴더에서 다시 읽으면 (전 판 R1)
  mut c01 '( cd "$G" && find . -maxdepth 1 -type f -printf' '( cd "$S" && find . -maxdepth 1 -type f -printf'          # RAW 를 가리기 전 사본으로
  mut n26 ', ("계정 이름이 남았다", wd(u))]' ']'
  mut n32 'rb"(?<![A-Za-z0-9])" + re.escape(os.fsencode(x)) + rb"(?![A-Za-z0-9])"' 'rb"(?<![A-Za-z0-9_])" + re.escape(os.fsencode(x)) + rb"(?![A-Za-z0-9_])"'   # '_' 를 글자로 (전 판 grep -w)
  mut n33 'rb"(?<![A-Za-z0-9])" + re.escape(os.fsencode(x)) + rb"(?![A-Za-z0-9])"' 'rb"(?<![A-Za-z0-9_])" + re.escape(os.fsencode(x)) + rb"(?![A-Za-z0-9_])"'
  mut n33 'if x.search(nb):' 'if False:'                                                                          # 파일 이름을 안 봄
  mut n34 'for h in sorted(set([hn, hn.split(".")[0]])' 'for h in sorted(set([])'                                  # 호스트 이름을 안 봄
  mut n48 'set([hn, hn.split(".")[0]])' 'set([hn])'                                                                 # 짧은 호스트 이름을 안 봄
  mut n27 'for at in ip_hits(b, ver_spans(n, b, st))[:3]:' 'for at in []:'                                  # 내용의 주소 꼴을 안 봄
  mut n31 '("홈 경로가 남았다", re.compile(' '("홈 경로가 남았다", re.compile(b"(?!)") or re.compile('            # 누출 검사의 홈 경로를 끄면 (가림 경계와 함께 봐야)
  mut n40 '("홈 경로가 남았다", re.compile(' '("홈 경로가 남았다", re.compile(b"(?!)") or re.compile('
  mut n35 '&& python3 -I "$TMP/rd.py" check "${N}_$J" "$G" "$U" "$PH" "$HN"' '&& { python3 -I "$TMP/rd.py" check "${N}_$J" "$G" "$U" "$PH" "$HN"; [ $? != 1 ]; }'   # 끝 코드 2 (깨짐) 를 '없음' 으로 (전 판 ! grep)
  mut n29 '&& python3 -I "$TMP/rd.py" same "$JD" "$S"' ''                                                          # 회수 끝 대조를 빼면
  mut n29 'd = sorted(set(x) ^ set(y)) + [n for n in x if n in y and open(os.path.join(jd, n), "rb").read() != open(os.path.join(s, n), "rb").read()]' 'd = sorted(set(x) ^ set(y))'   # 이름만 보고 바이트를 안 보면
  mut c03 'and not e.name.endswith(".EXIT")' ''                                                                    # 잡 폴더 쪽 EXIT 를 빼지 않으면 남은 EXIT 가 '바뀜' 으로 보인다
  # ── 12-17 리뷰 GM — P1-1 주소 · 대소문자 · 버전 칸 / P1-2 가리기 전 PP 신원 · 별칭 / P2-a 보낼 커밋 / P2-b 세션 전용 ref / P3 010r1 봉인 ──
  mut n53 'if ip_hits(nb, []):' 'if False:'                                                                      # 파일 이름의 주소를 안 봄
  mut n49 'ipaddress.IPv6Address(c.decode("ascii"))' 'ipaddress.IPv4Address(c.decode("ascii"))'                  # IPv6 를 안 봄
  mut n58 'for i in [0] + [k + 1 for k in cut]:' 'for i in [0]:'                                                 # 앞 홑 콜론 · 라벨 뒤를 떼지 않음 (조각 시작 = 토막 처음뿐)
  mut n58b 'en = cut + [len(t)]' 'en = [len(t)]'                                                                   # 뒤 홑 콜론 + 글 · 확장자 앞을 떼지 않음 (조각 끝 = 토막 끝뿐)
  mut n58c '(t.count(b":") == 2 and WCH.match(' '(WCH.match('                                                      # 영문자 뒤면 콜론 수와 상관없이 뺌
  mut c18 ' or (t.count(b":") == 2 and WCH.match(b[s - 1:s]))' ''                                                 # 'std::bad' 를 주소로 (오탐)
  mut c18 'if c.count(b":") >= 2 and c != b"::" and v6(c):' 'if c.count(b":") >= 2 and v6(c):'                    # ' :: ' 를 주소로 (오탐)
  mut c18 'int(x) <= 255 for x in q' 'int(x) <= 999 for x in q'                                                   # 256 이상 토막을 주소로 (오탐)
  mut n60b 'for m in re.finditer(rb"[0-9.]+", b):' 'for m in re.finditer(rb"(?<![0-9.])[0-9]+(?:\.[0-9]+)*(?![0-9.])", b):'
  mut n61b 'for m in re.finditer(rb"[0-9.]+", b):' 'for m in re.finditer(rb"(?<![0-9.])[0-9]+(?:\.[0-9]+)*(?![0-9.])", b):'
  mut n52 'for m in re.finditer(rb"[0-9.]+", b):' 'for m in re.finditer(rb"(?<![0-9.])[0-9]+(?:\.[0-9]+)*(?![0-9.])", b):'   # 앞뒤 점이 붙으면 안 봄 (전 판 꼴)
  mut n54 'rb"(?![A-Za-z0-9])", re.I)' 'rb"(?![A-Za-z0-9])")'                                                    # 대소문자를 가림
  mut c17 'for at in ip_hits(b, ver_spans(n, b, st))[:3]:' 'for at in ip_hits(b, [])[:3]:'                        # 검증한 버전 칸도 주소로 (오탐 — 판을 바꿔 끼운 c17)
  mut n59 'm = HEAD.match(b) if n in st else None' 'm = HEAD.match(b)' 'return [m.span("v")] if m and m.group("v") == QE_V else []' 'return [m.span("v")] if m else []'   # 버전 칸을 아무 파일 맨 앞에서 · 아무 판이나 뺌 (.err 맨 앞에 붙은 머리 줄)
  mut n59b 'return [m.span("v")] if m and m.group("v") == QE_V else []' 'return [x.span("v") for x in re.finditer(rb"(?m)^.*?(?P<v>[0-9]+(?:\.[0-9]+){1,4})", b)]'   # 버전 칸 = 줄마다 첫 점 수
  mut c19 'and os.path.realpath(x) == rp]' ']'                                                                    # '..' 을 글자로 줄인 다른 폴더를 별칭으로 (전 판)
  mut n63 '&& python3 -I "$TMP/rd.py" ppid "$JD" "$S" && read -r NPI < "$TMP/nppid"' '&& NPI=0'                     # 가리기 전 PP 신원을 안 봄
  mut n65 'if not os.path.isdir(pl) or os.path.realpath(pl) != pl:' 'if False:'
  mut n65 'if not os.path.isdir(pl) or ' 'if '                                                                     # 없는 pseudo_local 을 그냥 둠
  mut n66 ' or os.path.realpath(pl) != pl:' ':'                                                                    # 링크 pseudo_local 을 그냥 둠
  mut n63 'if os.path.dirname(q) != pl:' 'if False:'                                                               # PP 폴더를 안 봄
  mut n64b 'elif el in seen or ' 'elif '                                                                           # 같은 원소 블록 둘
  mut n64 ' or sp.get(el) != os.path.basename(q) or ' ' or '                                                       # 입력 원소별 파일을 안 봄
  mut n64c ' or os.path.basename(q) not in lst:' ':'                                                               # PP 목록을 안 봄
  mut n68 'if sp is None:' 'if False:'
  mut n68b 'if len(ix) != 1:' 'if not ix:'                                                                         # 카드 둘이면 첫 카드
  mut n68c 'if m.group(1) in sp:' 'if False:'                                                                      # 같은 원소 줄 둘
  mut c22 'EXP=035ad11242b22c899ec6e319ca334e3b6ede6a2359d1aa3ff492663605aa0835;;' 'EXP=FILL_AFTER_PREPARE_RERUN;;'   # 010r1 봉인 칸을 비우면
  mut c21 '"+refs/heads/$B:$FR"; FRC=$?; FS=$(git -C "$MAIN" rev-parse --verify -q "$FR^{commit}" 2>/dev/null)' '"$B"; FRC=$?; FS=$(git -C "$MAIN" rev-parse --verify -q "FETCH_HEAD^{commit}" 2>/dev/null)' \
    ' && BASE=$FS && { git -C "$MAIN" update-ref -d "$FR" "$FS" ||' ' && BASE=$FS && { true ||'   # 공용 FETCH_HEAD (전 판 · 이제 원격 가지 대조가 남의 커밋을 막는다)
  pmut c23 'push --no-follow-tags origin "$PS:refs/heads/$B"' 'push --no-follow-tags origin "HEAD:refs/heads/$B"'   # 움직이는 HEAD 를 push (전 판 · 12-21 GT 부터 push 블록)
  mut n69 '&& python3 -I "$TMP/rd.py" final "$W" "$BASE" "$NC" "$DST" "$G" "$MSG"' ''                               # 보낼 커밋 대조를 빼면
  mut n72 'if git("rev-list", "--parents", "-n", "1", nc).split() != [nc.encode(), base.encode()]:' 'if False:'
  mut n71 'if git("cat-file", "commit", nc).partition(b"\n\n")[2] != msg.encode("utf-8") + b"\n":' 'if False:'
  mut n70d 'if any(not x.startswith(pre) for x in d) or ' 'if '                                                     # 회수 폴더 밖 경로를 이름만 보고
  mut n70c ' or sorted(x[len(pre):] for x in d) != want:' ':'                                                       # 더한 파일 목록을 안 봄
  mut n69 '"hash-object", "--no-filters", "--stdin-paths"' '"hash-object", "--stdin-paths"'                        # 거르개 (autocrlf) 를 거친 해시와 비교
  mut n70e 'if tr.get(n) != (b"100644", b"blob", h)]' 'if tr.get(n, (0, 0, 0))[2] != h]'                           # 파일 꼴 (링크) 을 안 봄
  # ── 12-17 리뷰 GN — P1-1 주소 (조각 경계 · 밑줄 · 라벨 뒤 점 · 서식 벗김 · 머리 줄 칸) / P2-1 태그 / P2-2 이 세션 ref ──
  mut n79 'WCH = re.compile(rb"[A-Za-z0-9]")' 'WCH = re.compile(rb"[A-Za-z0-9_]")'                                  # '_' 도 붙은 글자로 (전 판 — 'peer_fe80::7' 을 C++ 이름으로 뺌)
  mut n79b 'WCH = re.compile(rb"[A-Za-z0-9]")' 'WCH = re.compile(rb"[A-Za-z0-9_]")'
  mut n79d 'WCH.match(b[s - 1:s])' 'WCH.match(b[m.start() - 1:m.start()])'                                         # 토막 처음 (앞 점 포함) 의 앞 글자로 (전 판 — 'peer.fe80::7' 의 'r' 에 붙은 것으로 봄)
  mut n73 'cut = [k for k in range(len(t)) if t[k:k + 1] in (b":", b".")]' 'cut = [k for k in range(len(t)) if t[k:k + 1] == b":"]'   # '.' 에서 안 자름 (확장자 · 포트 앞)
  mut n74 'cut = [k for k in range(len(t)) if t[k:k + 1] in (b":", b".")]' 'cut = [k for k in range(len(t)) if t[k:k + 1] == b":"]'
  mut n75 'cut = [k for k in range(len(t)) if t[k:k + 1] in (b":", b".")]' 'cut = [k for k in range(len(t)) if t[k:k + 1] == b":"]'
  mut n79c 'cut = [k for k in range(len(t)) if t[k:k + 1] in (b":", b".")]' 'cut = [k for k in range(len(t)) if t[k:k + 1] == b":"]'
  mut n73b 'if v6_in(t):' 'if v6(t):'                                                                              # 토막 통째로만 (전 판보다 더 무름 — 110 잡 칸)
  mut n73c 'if v6_in(t):' 'if v6(t):'                                                                              # (010r1 잡 칸)
  mut n51 'if j - i > 45 or b":::" in c:' 'if j - i > 38 or b":::" in c:'                                          # 조각 길이 상한을 줄이면 확장형 (39 자) 을 놓친다
  mut n76 'a = CTL.sub("", e)' 'a = CTL.sub("", s)'                                                              # ANSI 를 안 벗김 (제어 글자만 — 'ESC[1m' 이 '[1m' 으로 남는다)
  mut n76 'for sfx, b in vw(b0, fb):' 'for sfx, b in vw(b0, []):'                                               # 내용은 서식 벗긴 검사본을 안 봄
  mut n76 'ESC = re.compile("(?:\x1b\\[|[\x9b\udc9b])[0-?]*[ -/]*[@-~]"' 'ESC = re.compile("(?!)(?:\x1b\\[|[\x9b\udc9b])[0-?]*[ -/]*[@-~]"'   # CSI (색) 를 안 벗김
  mut n76b '"|(?:\x1b[\\]PX^_]|' '"|(?!)(?:\x1b[\\]PX^_]|'                                                       # OSC (제목 줄) · DCS 끈을 안 벗김
  mut n76b '"|\x1b(?:[ -/]+[0-~]|' '"|(?!)\x1b(?:[ -/]+[0-~]|'                                                   # ESC 두세 글자 (ESC ( B) 를 안 벗김
  mut n77 'return [TAG.sub("", k), TAG.sub("", d), outer(TAG, outer(CMT, x))]' 'return [k, d, outer(CMT, x)]'   # 꺾쇠 태그를 안 벗김 (셋 다 · 12-18 GR 새 꼴 — 경계 검사본은 경계 태그가 있을 때만이라 이 칸엔 없다)
  mut n77b 'TAG.sub("", d), outer(TAG, outer(CMT, x))]' 'TAG.sub("", x), outer(TAG, x)]'          # 주석을 통째로 안 벗김 (주석째 · 낱말 밖 둘 다 · 12-18 GR 새 꼴)
  mut n77c 'CTL = re.compile("[\x00-\x08' 'CTL = re.compile("[\x01-\x08'                                         # NUL 을 안 벗김
  mut n80 'for k, m in enumerate(x.finditer(b)):' 'for k, m in enumerate(x.finditer(b) if not sfx else []):'   # 호스트 이름도 서식 벗긴 글에서 (주소만이 아니다)
  mut n80b 'for k, m in enumerate(x.finditer(b)):' 'for k, m in enumerate(x.finditer(b) if not sfx else []):'  # 홈 경로도 서식 벗긴 글에서
  mut n80c 'for sfx, nb in vw(n0, nf):' 'for sfx, nb in vw(n0, []):'                                            # 파일 이름은 서식 벗긴 검사본을 안 봄
  mut n78 'return [m.span("v")] if m and m.group("v") == QE_V else []' 'return [x.span("v") for x in re.finditer(rb"(?m)^[ \t]*Program PWSCF v\.(?P<v>[0-9]+(?:\.[0-9]+){1,4}) starts on ", b)]'   # 머리 줄 꼴이면 파일 어디든 · 아무 판이나 뺌 (GM 판)
  mut n78b 'HEAD = re.compile(rb"(?:[ \t]*\r?\n)*[ \t]*Program PWSCF v\.' 'HEAD = re.compile(rb"(?s).*?Program PWSCF v\.' 'm and m.group("v") == QE_V' 'm'   # 맨 앞 머리 줄이 아니어도 처음 나온 머리 줄 꼴 · 아무 판이나 뺌
  pmut c24 'push --no-follow-tags origin' 'push origin'                                                             # push.followTags 가 켜져 있으면 태그도 감 (전 판)
  mut n81 'rm -rf "$TMP"; [ -n "$FR" ] && Y=' 'rm -rf "$TMP"; false && Y='                                          # 끝 정리 (EXIT) 를 안 함 (전 판 — ref 가 남는다)
  mut n81d 'rm -rf "$TMP"; [ -n "$FR" ] && Y=' 'rm -rf "$TMP"; false && Y='
  mut n81b 'else echo "⛔ 이 세션 ref 정리 실패 — $FR 가 남았다' 'else : "⛔ 이 세션 ref 정리 실패 — $FR 가 남았다'   # 정리 실패를 안 알림
  mut n81c 'git -C "$MAIN" update-ref -d "$FR" "$FS" 2>/dev/null; then' 'git -C "$MAIN" update-ref -d "$FR" 2>/dev/null; then'   # 끝 정리가 받은 SHA 를 안 보고 지움
  mut n81c '{ git -C "$MAIN" update-ref -d "$FR" "$FS" ||' '{ git -C "$MAIN" update-ref -d "$FR" ||'               # ④ 가 받은 SHA 를 안 보고 지움 (옮겨진 ref 를 지우고 계속)
  mut n81d '[ "$FRC" = 0 ] && [ -n "$FS" ] ||' '[ -n "$FS" ] ||'                                                  # fetch 실패 끝 코드를 안 봄
  mut n82 ' && FR= && FS= && FOK= && TMP=' ' && TMP='                                                          # 붙여 넣는 셸의 FR · FS · FOK 를 물려받음
  mut n82 ' && FR= && FS= && FOK= && TMP=' ' && FOK= && TMP='                                                  # FR · FS 만 물려받음 (끝 정리가 남의 ref 이름으로 '정리 실패' 를 찍는다)
  mut s01 "FR=refs/gbfetch/w\$J-\$(printf '%s' \"\${TMP##*/}\" | tr -c 'A-Za-z0-9' '-')" 'FR=refs/gbfetch/w$J-$$-$RANDOM'   # 셸 번호 + 난수 (전 판 · 같은 셸의 동시 서브셸이 같을 수 있다)
  # ── 12-17 리뷰 GP — P1-1 서식 겹침 · 못 읽은 서식 · 파일 이름 · QE 판 예외 (이 잡 단계 · 확인한 빌드 판) / P2-2 원격 가지 대조 ──
  mut n83 'k, d = CMT.sub(lambda m: m.group(1) or "", x), CMT.sub("", x)' 'k, d = CMT.sub("", x), CMT.sub("", x)'   # 주석 본문을 남긴 검사본이 없으면 (전 판 — 주석째 지움 · 12-18 GR 새 꼴 — 경계 검사본의 주석 꼴도 같이)
  mut n83b 'bs = [a]' 'bs = [c]' 'for z in [t, c, o] + w:' 'for z in [o] + w:'                                          # ANSI 만 · 주석 본문 남긴 바탕이 없으면 (주석 안 색)
  mut n83c 't, c, o, *w = strips(a)' 't, c, o, *w = strips(s)' '(strips(x) if any(sp) and "<" in x and x != bs[0] else [])' '[]'   # 태그를 ANSI 보다 먼저 벗김 (태그 이름 안 색 · 강조 먼저 길도 끔)
  mut n83d 'TAG = re.compile("</?[A-Za-z][A-Za-z0-9:._-]*(?:' 'TAG = re.compile("</?[A-Za-z][A-Za-z0-9:._-]*(?:[ \t/][^<>\n]*)?>|(?!)(?:'   # 따옴표를 안 보는 태그 (전 판 — 'title="n > 3"' 에서 끊김)
  mut n83e '"*": re.compile("\\*+")' '"*": re.compile("(?!)")'                                                 # '*' 강조를 안 벗김
  mut n83e 'EMS = [(0, 0, 0, 0), (1, 1, 1, 1), (2, 2, 2, 2)] + [tuple(0 if i == j else 1 for i in range(4)) for j in range(4)] + [(1, 2, 1, 1)]' 'EMS = [(0, 0, 0, 0)]' 'EMX = ["o", "p"]' 'EMX = []'   # 강조 벗긴 검사본이 없으면   (12-21 GS — 'o' · 'p' 도 함께 뺌: 겹치는 보기)
  mut n83f '"_": re.compile("_+")' '"_": re.compile("(?!)")'                                                      # '_' 강조
  mut n83g '"~": re.compile("~+")' '"~": re.compile("(?!)")'                                                      # '~~' 지움줄
  mut n83h '"`": re.compile("`+")' '"`": re.compile("(?!)")'                                                      # '`' 글자 표지
  mut n83i '(?:\x1b\\[|[\x9b\udc9b])' '(?:\x1b\\[|[\x9b])'                                                       # 못 푼 바이트 0x9B 를 CSI 로 안 봄
  mut n83j '(?:\x1b\\[|[\x9b\udc9b])' '(?:\x1b\\[|[\udc9b])'                                                     # U+009B 를 CSI 로 안 봄
  mut n83k '"|(?:\x1b[\\]PX^_]|' '"|(?:\x1b[\\]]|'                                                               # DCS 끈 (ESC P …) 을 안 봄
  mut n83l '\u200b-\u200f' ''                                                                                    # 폭 없는 공백을 안 벗김
  mut n84 'bad = sorted(set(lines3(s, OVER) + ' 'bad = sorted(set('                                              # 겹쳐 쓰기를 안 봄
  mut n84b 'OVER = re.compile("\x08|\r(?!\n|\\Z)")' 'OVER = re.compile("\x08")'                                  # 줄 가운데 CR 을 안 봄
  mut n84c ' + lines3(e, ESC_LEFT)' ''                                                                           # 안 닫힌 이스케이프를 안 봄 (OSC)
  mut n84d ' + lines3(e, ESC_LEFT)' ''                                                                           # (줄 끝 CSI)
  mut n84e ' + lines3(c, CMT_OPEN)' ''                                                                           # 안 닫힌 · 여러 줄 주석을 안 봄
  mut n84f 'for sfx, nb in vw(n0, nf):' 'for sfx, nb in vw(n0, []):'                                            # 파일 이름의 서식 벗긴 검사본을 안 봄 (강조)
  mut n84g 'k, d = CMT.sub(lambda m: m.group(1) or "", x), CMT.sub("", x)' 'k, d = CMT.sub("", x), CMT.sub("", x)'   # (파일 이름 · 주석 본문)
  mut n84h 'if nbad:' 'if False:'                                                                                # 파일 이름의 못 읽은 서식을 안 봄
  mut n84i '(?:\x1b\\[|[\x9b\udc9b])' '(?:\x1b\\[)'                                                              # (파일 이름 · 8 비트 CSI)
  mut n85 'm = HEAD.match(b) if n in st else None' 'm = HEAD.match(b)' 'return [m.span("v")] if m and m.group("v") == QE_V else []' 'return [m.span("v")] if m else []'   # 전 판처럼 아무 'NN_' · 아무 판 (99_sample.out)
  mut n85b 'return [m.span("v")] if m and m.group("v") == QE_V else []' 'return [m.span("v")] if m else []'      # 판 수를 안 봄 (단계 출력 맨 앞 'v.<주소>')
  mut n85c 'return [m.span("v")] if m and m.group("v") == QE_V else []' 'return [m.span("v")] if m else []'
  mut n85d 'return [m.span("v")] if m and m.group("v") == QE_V else []' 'return [m.span("v")] if m else []'
  mut n85e 'm = HEAD.match(b) if n in st else None' 'm = HEAD.match(b)' 'return [m.span("v")] if m and m.group("v") == QE_V else []' 'return [m.span("v")] if m else []'
  mut n85f 'm = HEAD.match(b) if n in st else None' 'm = HEAD.match(b)' 'return [m.span("v")] if m and m.group("v") == QE_V else []' 'return [m.span("v")] if m else []'
  mut n85g 'QE_V = b"7.4.1"' 'QE_V = b"7.4.1.2"'                                                                 # 확인한 판이 아닌 네 토막을 믿음
  mut n85h 'm = HEAD.match(b) if n in st else None' 'm = HEAD.match(b)'                                          # 단계 밖 출력도 예외 (판은 맞음)
  mut n85i 'st = steps(g)' 'st = set(os.listdir(g))'                                                             # 단계를 파일 목록에서 (봉인 기록이 아니라)
  mut n86 '[ -n "$FS" ] && [ "$FS" = "$RS" ] && FOK=1' '[ -n "$FS" ] && FOK=1'                                    # 원격 가지와 안 맞춰 봄 (전 판 — 옮겨진 ref 를 받은 판으로)
  mut n86 ' && FR= && FS= && FOK= && TMP=' ' && FR= && FS= && TMP='                                              # 붙여 넣는 셸의 FOK=1 을 물려받음
  mut n86b 'if [ -n "$FOK" ] && git -C "$MAIN" update-ref -d "$FR" "$FS" 2>/dev/null; then' 'if [ -n "$FS" ] && git -C "$MAIN" update-ref -d "$FR" "$FS" 2>/dev/null; then'   # 끝 정리가 대조 없이 받은 SHA 로 지움 (전 판)
  mut n86c '[ "$FS" = "$RS" ]' '[ "$FS" = "${RS:-$FS}" ]'                                                        # ls-remote 를 못 읽으면 받은 SHA 를 믿음
  mut c25 '$2 == r { n++; s = $1;' '{ n++; s = $1;'                                                              # 이름이 정확히 같은 줄만 세지 않음
  mut s01 'LR=$(GIT_TERMINAL_PROMPT=0 git' 'LR=$(git'                                                            # 인증을 물을 수 있는 ls-remote (구조)
  # ── 12-18 리뷰 GQ — P1-2 강조 갈래마다 그대로 · 다 지움 · 낱말 밖만 · 한 갈래만 남김 · 강조 먼저 벗긴 태그 · 낱말 밖 태그 · 안 보이는 글자 · 못 푼 바이트 / P2 ls-remote 끝 코드 · 줄 꼴 ──
  mut n87 'EMS = [(0, 0, 0, 0), (1, 1, 1, 1), (2, 2, 2, 2)] + [tuple(0 if i == j else 1 for i in range(4)) for j in range(4)] + [(1, 2, 1, 1)]' 'EMS = [(0, 0, 0, 0), (1, 1, 1, 1)]' 'EMX = ["o", "p"]' 'EMX = []'   # 전 판처럼 강조는 다 지운 꼴 하나만   (12-21 GS — 'o' · 'p' 도 함께 뺌: 겹치는 보기)
  mut n87b 'EMS = [(0, 0, 0, 0), (1, 1, 1, 1), (2, 2, 2, 2)] + [tuple(0 if i == j else 1 for i in range(4)) for j in range(4)] + [(1, 2, 1, 1)]' 'EMS = [(0, 0, 0, 0), (1, 1, 1, 1)]' 'EMX = ["o", "p"]' 'EMX = []'   # 전 판처럼 강조는 다 지운 꼴 하나만   (12-21 GS — 'o' · 'p' 도 함께 뺌: 겹치는 보기)
  mut n87c 'EMS = [(0, 0, 0, 0), (1, 1, 1, 1), (2, 2, 2, 2)] + [tuple(0 if i == j else 1 for i in range(4)) for j in range(4)] + [(1, 2, 1, 1)]' 'EMS = [(0, 0, 0, 0), (1, 1, 1, 1)]' 'EMX = ["o", "p"]' 'EMX = []'   # 전 판처럼 강조는 다 지운 꼴 하나만   (12-21 GS — 'o' · 'p' 도 함께 뺌: 겹치는 보기)
  mut n87h 'EMS = [(0, 0, 0, 0), (1, 1, 1, 1), (2, 2, 2, 2)] + [tuple(0 if i == j else 1 for i in range(4)) for j in range(4)] + [(1, 2, 1, 1)]' 'EMS = [(0, 0, 0, 0), (1, 1, 1, 1)]' 'EMX = ["o", "p"]' 'EMX = []'   # 전 판처럼 강조는 다 지운 꼴 하나만   (12-21 GS — 'o' · 'p' 도 함께 뺌: 겹치는 보기)
  mut n87i 'EMS = [(0, 0, 0, 0), (1, 1, 1, 1), (2, 2, 2, 2)] + [tuple(0 if i == j else 1 for i in range(4)) for j in range(4)] + [(1, 2, 1, 1)]' 'EMS = [(0, 0, 0, 0), (1, 1, 1, 1)]' 'EMX = ["o", "p"]' 'EMX = []'   # 전 판처럼 강조는 다 지운 꼴 하나만   (12-21 GS — 'o' · 'p' 도 함께 뺌: 겹치는 보기)
  mut n87j 'EMS = [(0, 0, 0, 0), (1, 1, 1, 1), (2, 2, 2, 2)] + [tuple(0 if i == j else 1 for i in range(4)) for j in range(4)] + [(1, 2, 1, 1)]' 'EMS = [(0, 0, 0, 0), (1, 1, 1, 1)]' 'EMX = ["o", "p"]' 'EMX = []'   # 전 판처럼 강조는 다 지운 꼴 하나만   (12-21 GS — 'o' · 'p' 도 함께 뺌: 겹치는 보기)
  mut n87n 'EMS = [(0, 0, 0, 0), (1, 1, 1, 1), (2, 2, 2, 2)] + [tuple(0 if i == j else 1 for i in range(4)) for j in range(4)] + [(1, 2, 1, 1)]' 'EMS = [(0, 0, 0, 0), (1, 1, 1, 1)]' 'EMX = ["o", "p"]' 'EMX = []'   # 전 판처럼 강조는 다 지운 꼴 하나만   (12-21 GS — 'o' · 'p' 도 함께 뺌: 겹치는 보기)
  mut n87y 'EMS = [(0, 0, 0, 0), (1, 1, 1, 1), (2, 2, 2, 2)] + [tuple(0 if i == j else 1 for i in range(4)) for j in range(4)] + [(1, 2, 1, 1)]' 'EMS = [(0, 0, 0, 0), (1, 1, 1, 1)]' 'EMX = ["o", "p"]' 'EMX = []'   # 전 판처럼 강조는 다 지운 꼴 하나만   (12-21 GS — 'o' · 'p' 도 함께 뺌: 겹치는 보기)
  mut n87d ' + [tuple(0 if i == j else 1 for i in range(4)) for j in range(4)] + [(1, 2, 1, 1)]' '' 'EMX = ["o", "p"]' 'EMX = []'   # 한 갈래만 그대로 두는 꼴 · CommonMark 꼴을 뺌 (둘 다 밑줄 라벨을 남긴다 · 낱말 밖만 지운 꼴은 남음 · 12-18 GR — 한 갈래 꼴 홀로는 n89r)   (12-21 GS — 'o' · 'p' 도 함께 뺌: 겹치는 보기)
  mut n87e ' + [tuple(0 if i == j else 1 for i in range(4)) for j in range(4)] + [(1, 2, 1, 1)]' '' 'EMX = ["o", "p"]' 'EMX = []'   # 한 갈래만 그대로 두는 꼴 · CommonMark 꼴을 뺌 (둘 다 밑줄 라벨을 남긴다 · 낱말 밖만 지운 꼴은 남음 · 12-18 GR — 한 갈래 꼴 홀로는 n89r)   (12-21 GS — 'o' · 'p' 도 함께 뺌: 겹치는 보기)
  mut n87t ' + [tuple(0 if i == j else 1 for i in range(4)) for j in range(4)] + [(1, 2, 1, 1)]' '' 'EMX = ["o", "p"]' 'EMX = []'   # 한 갈래만 그대로 두는 꼴 · CommonMark 꼴을 뺌 (둘 다 밑줄 라벨을 남긴다 · 낱말 밖만 지운 꼴은 남음 · 12-18 GR — 한 갈래 꼴 홀로는 n89r)   (12-21 GS — 'o' · 'p' 도 함께 뺌: 겹치는 보기)
  mut n87x ' + [tuple(0 if i == j else 1 for i in range(4)) for j in range(4)] + [(1, 2, 1, 1)]' '' 'EMX = ["o", "p"]' 'EMX = []'   # 한 갈래만 그대로 두는 꼴 · CommonMark 꼴을 뺌 (둘 다 밑줄 라벨을 남긴다 · 낱말 밖만 지운 꼴은 남음 · 12-18 GR — 한 갈래 꼴 홀로는 n89r)   (12-21 GS — 'o' · 'p' 도 함께 뺌: 겹치는 보기)
  mut n87m '(1, 1, 1, 1), (2, 2, 2, 2)]' '(1, 1, 1, 1)]' ' + [(1, 2, 1, 1)]' '' 'EMX = ["o", "p"]' 'EMX = []'   # 낱말 밖만 지운 꼴 · CommonMark 꼴을 뺌 (둘 다 끝 '_2.8_' 강조를 지운다 · 12-18 GR)
  mut n87w '(1, 1, 1, 1), (2, 2, 2, 2)]' '(1, 1, 1, 1)]' 'EMX = ["o", "p"]' 'EMX = []'   # 낱말 밖만 지운 꼴을 뺌   (12-21 GS — 'o' · 'p' 도 함께 뺌: 겹치는 보기)
  mut n87m 'return 0 < m.start() and m.end() < len(x) and' 'return False and'   # 낱말 사이 자리도 다 지움 (경계를 안 남김)
  mut n89q 'return 0 < m.start() and m.end() < len(x) and' 'return False and'   # 낱말 사이 자리도 다 지움 (경계를 안 남김 · 12-18 GR — n87v 는 이제 경계 검사본도 잡아 n89q 로 옮김)
  mut n89q 'outer(TAG, outer(CMT, x))]' 'TAG.sub("", CMT.sub("", x))]'   # 낱말 밖 태그 · 주석만 지운 바탕을 뺌 (12-18 GR — n87v 에서 옮김)
  mut n87v 'outer(TAG, outer(CMT, x))]' 'TAG.sub("", CMT.sub("", x))]' 'return TAG.sub(lambda m: " " if BRK.match(m.group(0)) else "", x)' 'return TAG.sub("", x)' 'return TAG.sub(lambda m: " " if VIS.match(m.group(0)) else "", HID.sub(h, x))' 'return TAG.sub("", HID.sub(h, x))'   # 낱말 밖 태그만 지운 바탕 · 경계 검사본을 둘 다 뺌 (둘 다 '<br>' 를 경계로 남긴다 · 12-18 GR)
  mut n87k '(strips(x) if any(sp) and "<" in x and x != bs[0] else [])' '[]'   # 강조를 먼저 벗긴 뒤 태그를 안 벗김
  mut n87l '(strips(x) if any(sp) and "<" in x and x != bs[0] else [])' '[]'   # 강조를 먼저 벗긴 뒤 태그를 안 벗김
  mut n87o '"~": re.compile("~+")' '"~": re.compile("~~")'   # 지움줄 '~~' 만 (GFM '~' 하나를 안 봄 · 전 판)
  mut n87f '\u00ad\u034f' '\u00ad'   # U+034F 를 안 벗김
  mut n87s '\u00ad\u034f' '\u00ad'   # U+034F 를 안 벗김
  mut n87u '\u00ad\u034f' '\u00ad'   # U+034F 를 안 벗김
  mut n87g '\ufe00-\ufe0f' ''   # 변이 선택자 U+FE00–FE0F 를 안 벗김
  mut n87q '\U000e0000-\U000e0fff' ''   # U+E0000–E0FFF (변이 선택자 17–256 · 태그 글자) 를 안 벗김
  mut n87r '\u180b-\u180f' '\u180e'   # 몽골 변이 선택자를 안 벗김 (전 판 — U+180E 만)
  mut n87p '\x7f-\x9f\udc80-\udcff\u00ad' '\x7f-\x9f\udc80-\udc9f\u00ad'   # 못 푼 바이트는 0x80–0x9F 만 (전 판)
  mut n87s 'return CTL.sub("?", re.sub("[\t\n\r]", "?", n))' 'return re.sub("[\x00-\x1f\x7f-\x9f\udc80-\udcff]", "?", n)'   # 화면의 파일 이름에 안 보이는 글자를 그대로 (전 판)
  mut n88 '[ "$LRC" = 0 ] && RS=' 'true && RS='   # ls-remote 끝 코드를 안 봄 (전 판 — 파이프 끝 awk 만)
  mut n88b 'if ($0 != s "\t" r || length(s) != 40' 'if (length(s) != 40'   # 줄 꼴 '<SHA><탭><ref>' 를 안 봄
  mut n88d 'if ($0 != s "\t" r || length(s) != 40' 'if (length(s) != 40'   # 줄 꼴 '<SHA><탭><ref>' 를 안 봄
  mut n88c 'if (n == 1 && !bad) print s' 'if (n >= 1 && !bad) print s'   # 같은 줄 둘을 받음
  mut c27 'LR=$(GIT_TERMINAL_PROMPT=0 git' 'LR=$(git'   # 묻지 않게 부르지 않으면 (행동 — 가짜 git 끝 코드 47)
  # ── 12-18 리뷰 GR — P1-1 줄 · 셀 경계 태그 검사본 (br · td · th · tr → 빈칸 · 인라인 → 빈 글 · 주석 두 꼴 · 강조 먼저 길 · 안 보이는 글자 뒤) · 강조 CommonMark 꼴 (1,2,1,1) ──
  mut n89 'return TAG.sub(lambda m: " " if BRK.match(m.group(0)) else "", x)' 'return TAG.sub("", x)' 'return TAG.sub(lambda m: " " if VIS.match(m.group(0)) else "", HID.sub(h, x))' 'return TAG.sub("", HID.sub(h, x))'   # 경계 태그도 빈 글로 (전 판 — 태그를 다 지운 꼴만)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n89b 'return TAG.sub(lambda m: " " if BRK.match(m.group(0)) else "", x)' 'return TAG.sub("", x)' 'return TAG.sub(lambda m: " " if VIS.match(m.group(0)) else "", HID.sub(h, x))' 'return TAG.sub("", HID.sub(h, x))'   # (표 옆 칸 · Codex table_bold)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n89c 'return TAG.sub(lambda m: " " if BRK.match(m.group(0)) else "", x)' 'return TAG.sub("", x)' 'return TAG.sub(lambda m: " " if VIS.match(m.group(0)) else "", HID.sub(h, x))' 'return TAG.sub("", HID.sub(h, x))'   # (Codex tag_break)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n89d 'return TAG.sub(lambda m: " " if BRK.match(m.group(0)) else "", x)' 'return TAG.sub("", x)' 'return TAG.sub(lambda m: " " if VIS.match(m.group(0)) else "", HID.sub(h, x))' 'return TAG.sub("", HID.sub(h, x))'   # (표 옆 칸 계정 · Codex table_user)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n89e 'return TAG.sub(lambda m: " " if BRK.match(m.group(0)) else "", x)' 'return TAG.sub("", x)' 'return TAG.sub(lambda m: " " if VIS.match(m.group(0)) else "", HID.sub(h, x))' 'return TAG.sub("", HID.sub(h, x))'   # (표 옆 칸 호스트 이름 · Codex table_host)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n89i 'return TAG.sub(lambda m: " " if BRK.match(m.group(0)) else "", x)' 'return TAG.sub("", x)' 'return TAG.sub(lambda m: " " if VIS.match(m.group(0)) else "", HID.sub(h, x))' 'return TAG.sub("", HID.sub(h, x))'   # (파일 이름)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n89p 'return TAG.sub(lambda m: " " if BRK.match(m.group(0)) else "", x)' 'return TAG.sub("", x)' 'return TAG.sub(lambda m: " " if VIS.match(m.group(0)) else "", HID.sub(h, x))' 'return TAG.sub("", HID.sub(h, x))'   # (010r1 단계 출력)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n89 '|br|' '|' '|br|button|' '|button|'   # 'br' 를 경계로 안 봄 (12-18 GR 둘째 고침 — 넓힌 목록에서 이름 하나만 뺌)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n89b '|td|' '|' '|td|textarea|' '|textarea|'   # 'td' 를 경계로 안 봄   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n89l '|th|' '|' '|th|' '|'   # 'th' 를 경계로 안 봄   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n89m '|tr|' '|' '|tr|' '|'   # 'tr' 를 경계로 안 봄   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n89n '(?![A-Za-z0-9:._-])", re.I)' '(?![A-Za-z0-9:._-])")' '(?![A-Za-z0-9:._-])", re.I)' '(?![A-Za-z0-9:._-])")'   # 대소문자를 가림 ('<BR/>')   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n89l '(?![A-Za-z0-9:._-])", re.I)' '(?![A-Za-z0-9:._-])")' '(?![A-Za-z0-9:._-])", re.I)' '(?![A-Za-z0-9:._-])")'   # 대소문자를 가림 ('<TH>' · '<Th …>')   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n89n '|ul)(?![A-Za-z0-9:._-])' '|ul)(?=>)' '|xmp)(?![A-Za-z0-9:._-])' '|xmp)(?=>)'   # 스스로 닫는 꼴 · 속성을 안 봄 ('<BR/>')   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n89o '|ul)(?![A-Za-z0-9:._-])' '|ul)(?=>)' '|xmp)(?![A-Za-z0-9:._-])' '|xmp)(?=>)'   # 속성 든 경계 태그를 안 봄 ('<td class=…>')   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n89g 'for z in (k, d) if BRK.search(z)]' 'for z in (d,) if BRK.search(z)]' '[rend(z, h) for z in (k, d) if VIS' '[rend(z, h) for z in (d,) if VIS'   # 주석 본문을 남긴 꼴의 경계 검사본을 뺌   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n89h 'for z in (k, d) if BRK.search(z)]' 'for z in (k,) if BRK.search(z)]' '[rend(z, h) for z in (k, d) if VIS' '[rend(z, h) for z in (k,) if VIS'   # 주석째 지운 꼴의 경계 검사본을 뺌   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n89j '(strips(x) if any(sp) and "<" in x and x != bs[0] else [])' '(strips(x)[:3] if any(sp) and "<" in x and x != bs[0] else [])'   # 강조를 먼저 벗긴 길에는 경계 검사본이 없으면
  mut n89k 't, c, o, *w = strips(a)' 't, c, o, *w = strips(a)[:3] + strips(e)[3:]' '(strips(x) if any(sp) and "<" in x and x != bs[0] else [])' '(strips(x)[:3] if any(sp) and "<" in x and x != bs[0] else [])'   # 경계 검사본을 안 보이는 글자를 벗기기 전 글에서 만들면
  mut n89f ' + [(1, 2, 1, 1)]' '' 'EMX = ["o", "p"]' 'EMX = ["p"]'   # CommonMark 꼴 (1,2,1,1) 을 뺌 (전 판)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n89r ' + [tuple(0 if i == j else 1 for i in range(4)) for j in range(4)]' '' 'EMX = ["o", "p"]' 'EMX = ["o"]'   # 한 갈래만 그대로 두는 꼴만 뺌 (CommonMark 꼴은 남음 — '*' 라벨은 못 본다)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  # ── 12-18 리뷰 GR 둘째 고침 — 경계 태그 목록을 br · pre + CommonMark 0.31.2 HTML 블록 (시작 조건 6) 이름 62 개로 (θ 회수기와 같은 목록) · 이름이 그대로일 때만 · 그 밖은 인라인 ──
  mut n90 '(?:address|article|aside|base|basefont|blockquote|body|br|caption|center|col|colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h1|h2|h3|h4|h5|h6|head|header|hr|html|iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|pre|search|section|summary|table|tbody|td|tfoot|th|thead|title|tr|track|ul)' '(?:br|td|th|tr)' '(?:address|article|aside|blockquote|br|button|caption|center|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|h1|h2|h3|h4|h5|h6|header|hgroup|hr|iframe|img|input|legend|li|listing|main|menu|nav|noscript|ol|p|pre|search|section|select|summary|svg|table|tbody|td|textarea|tfoot|th|thead|tr|ul|xmp)' '(?:br|td|th|tr)'   # 블록 태그 이름을 통째로 뺌 (첫 GR 고침의 넷만)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90b '(?:address|article|aside|base|basefont|blockquote|body|br|caption|center|col|colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h1|h2|h3|h4|h5|h6|head|header|hr|html|iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|pre|search|section|summary|table|tbody|td|tfoot|th|thead|title|tr|track|ul)' '(?:br|td|th|tr)' '(?:address|article|aside|blockquote|br|button|caption|center|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|h1|h2|h3|h4|h5|h6|header|hgroup|hr|iframe|img|input|legend|li|listing|main|menu|nav|noscript|ol|p|pre|search|section|select|summary|svg|table|tbody|td|textarea|tfoot|th|thead|tr|ul|xmp)' '(?:br|td|th|tr)'   # 블록 태그 이름을 통째로 뺌 (첫 GR 고침의 넷만)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90c '(?:address|article|aside|base|basefont|blockquote|body|br|caption|center|col|colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h1|h2|h3|h4|h5|h6|head|header|hr|html|iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|pre|search|section|summary|table|tbody|td|tfoot|th|thead|title|tr|track|ul)' '(?:br|td|th|tr)' '(?:address|article|aside|blockquote|br|button|caption|center|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|h1|h2|h3|h4|h5|h6|header|hgroup|hr|iframe|img|input|legend|li|listing|main|menu|nav|noscript|ol|p|pre|search|section|select|summary|svg|table|tbody|td|textarea|tfoot|th|thead|tr|ul|xmp)' '(?:br|td|th|tr)'   # 블록 태그 이름을 통째로 뺌 (첫 GR 고침의 넷만)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90d '(?:address|article|aside|base|basefont|blockquote|body|br|caption|center|col|colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h1|h2|h3|h4|h5|h6|head|header|hr|html|iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|pre|search|section|summary|table|tbody|td|tfoot|th|thead|title|tr|track|ul)' '(?:br|td|th|tr)' '(?:address|article|aside|blockquote|br|button|caption|center|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|h1|h2|h3|h4|h5|h6|header|hgroup|hr|iframe|img|input|legend|li|listing|main|menu|nav|noscript|ol|p|pre|search|section|select|summary|svg|table|tbody|td|textarea|tfoot|th|thead|tr|ul|xmp)' '(?:br|td|th|tr)'   # 블록 태그 이름을 통째로 뺌 (첫 GR 고침의 넷만)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90e '(?:address|article|aside|base|basefont|blockquote|body|br|caption|center|col|colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h1|h2|h3|h4|h5|h6|head|header|hr|html|iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|pre|search|section|summary|table|tbody|td|tfoot|th|thead|title|tr|track|ul)' '(?:br|td|th|tr)' '(?:address|article|aside|blockquote|br|button|caption|center|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|h1|h2|h3|h4|h5|h6|header|hgroup|hr|iframe|img|input|legend|li|listing|main|menu|nav|noscript|ol|p|pre|search|section|select|summary|svg|table|tbody|td|textarea|tfoot|th|thead|tr|ul|xmp)' '(?:br|td|th|tr)'   # 블록 태그 이름을 통째로 뺌 (첫 GR 고침의 넷만)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90f '(?:address|article|aside|base|basefont|blockquote|body|br|caption|center|col|colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h1|h2|h3|h4|h5|h6|head|header|hr|html|iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|pre|search|section|summary|table|tbody|td|tfoot|th|thead|title|tr|track|ul)' '(?:br|td|th|tr)' '(?:address|article|aside|blockquote|br|button|caption|center|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|h1|h2|h3|h4|h5|h6|header|hgroup|hr|iframe|img|input|legend|li|listing|main|menu|nav|noscript|ol|p|pre|search|section|select|summary|svg|table|tbody|td|textarea|tfoot|th|thead|tr|ul|xmp)' '(?:br|td|th|tr)'   # 블록 태그 이름을 통째로 뺌 (첫 GR 고침의 넷만)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90g '(?:address|article|aside|base|basefont|blockquote|body|br|caption|center|col|colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h1|h2|h3|h4|h5|h6|head|header|hr|html|iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|pre|search|section|summary|table|tbody|td|tfoot|th|thead|title|tr|track|ul)' '(?:br|td|th|tr)' '(?:address|article|aside|blockquote|br|button|caption|center|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|h1|h2|h3|h4|h5|h6|header|hgroup|hr|iframe|img|input|legend|li|listing|main|menu|nav|noscript|ol|p|pre|search|section|select|summary|svg|table|tbody|td|textarea|tfoot|th|thead|tr|ul|xmp)' '(?:br|td|th|tr)'   # 블록 태그 이름을 통째로 뺌 (첫 GR 고침의 넷만)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90h '(?:address|article|aside|base|basefont|blockquote|body|br|caption|center|col|colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h1|h2|h3|h4|h5|h6|head|header|hr|html|iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|pre|search|section|summary|table|tbody|td|tfoot|th|thead|title|tr|track|ul)' '(?:br|td|th|tr)' '(?:address|article|aside|blockquote|br|button|caption|center|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|h1|h2|h3|h4|h5|h6|header|hgroup|hr|iframe|img|input|legend|li|listing|main|menu|nav|noscript|ol|p|pre|search|section|select|summary|svg|table|tbody|td|textarea|tfoot|th|thead|tr|ul|xmp)' '(?:br|td|th|tr)'   # 블록 태그 이름을 통째로 뺌 (첫 GR 고침의 넷만)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90i '(?:address|article|aside|base|basefont|blockquote|body|br|caption|center|col|colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h1|h2|h3|h4|h5|h6|head|header|hr|html|iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|pre|search|section|summary|table|tbody|td|tfoot|th|thead|title|tr|track|ul)' '(?:br|td|th|tr)' '(?:address|article|aside|blockquote|br|button|caption|center|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|h1|h2|h3|h4|h5|h6|header|hgroup|hr|iframe|img|input|legend|li|listing|main|menu|nav|noscript|ol|p|pre|search|section|select|summary|svg|table|tbody|td|textarea|tfoot|th|thead|tr|ul|xmp)' '(?:br|td|th|tr)'   # 블록 태그 이름을 통째로 뺌 (첫 GR 고침의 넷만)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90j '(?:address|article|aside|base|basefont|blockquote|body|br|caption|center|col|colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h1|h2|h3|h4|h5|h6|head|header|hr|html|iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|pre|search|section|summary|table|tbody|td|tfoot|th|thead|title|tr|track|ul)' '(?:br|td|th|tr)' '(?:address|article|aside|blockquote|br|button|caption|center|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|h1|h2|h3|h4|h5|h6|header|hgroup|hr|iframe|img|input|legend|li|listing|main|menu|nav|noscript|ol|p|pre|search|section|select|summary|svg|table|tbody|td|textarea|tfoot|th|thead|tr|ul|xmp)' '(?:br|td|th|tr)'   # 블록 태그 이름을 통째로 뺌 (첫 GR 고침의 넷만)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90k '(?:address|article|aside|base|basefont|blockquote|body|br|caption|center|col|colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h1|h2|h3|h4|h5|h6|head|header|hr|html|iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|pre|search|section|summary|table|tbody|td|tfoot|th|thead|title|tr|track|ul)' '(?:br|td|th|tr)' '(?:address|article|aside|blockquote|br|button|caption|center|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|h1|h2|h3|h4|h5|h6|header|hgroup|hr|iframe|img|input|legend|li|listing|main|menu|nav|noscript|ol|p|pre|search|section|select|summary|svg|table|tbody|td|textarea|tfoot|th|thead|tr|ul|xmp)' '(?:br|td|th|tr)'   # 블록 태그 이름을 통째로 뺌 (첫 GR 고침의 넷만)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90l '(?:address|article|aside|base|basefont|blockquote|body|br|caption|center|col|colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h1|h2|h3|h4|h5|h6|head|header|hr|html|iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|pre|search|section|summary|table|tbody|td|tfoot|th|thead|title|tr|track|ul)' '(?:br|td|th|tr)' '(?:address|article|aside|blockquote|br|button|caption|center|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|h1|h2|h3|h4|h5|h6|header|hgroup|hr|iframe|img|input|legend|li|listing|main|menu|nav|noscript|ol|p|pre|search|section|select|summary|svg|table|tbody|td|textarea|tfoot|th|thead|tr|ul|xmp)' '(?:br|td|th|tr)'   # 블록 태그 이름을 통째로 뺌 (첫 GR 고침의 넷만)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90 '|div|' '|' '|div|' '|'   # 'div' 를 경계로 안 봄   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90i '|div|' '|' '|div|' '|'   # ('<DIV CLASS=…>' · '<Div class=row>')   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90b '|p|' '|' '|p|' '|'   # 'p' 를 경계로 안 봄 ('param' · 'pre' 는 남음)   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90c '|li|' '|' '|li|' '|'   # 'li' 를 경계로 안 봄   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90d '|h2|' '|' '|h2|' '|'   # 'h2' 를 경계로 안 봄   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90e '|table|tbody|' '|' '|table|tbody|' '|'   # 'table' · 'tbody' 를 경계로 안 봄   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90f '|pre|' '|' '|pre|' '|'   # 'pre' 를 경계로 안 봄   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90g '|blockquote|' '|' '|blockquote|' '|'   # 'blockquote' 를 경계로 안 봄   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90h '|hr|' '|' '|hr|' '|'   # 'hr' 를 경계로 안 봄 ('<hr/>')   (12-21 GS — 화면 기준 보기 · 'o' · 'p' 가 겹쳐 같이 끔)
  mut n90j '|param|' '|'   # 'param' 을 경계로 안 봄 ('p' 는 남음 — 이름 그대로)
  mut n90k '|colgroup|' '|'   # 'colgroup' 을 경계로 안 봄 ('col' 은 남음)
  mut n90l '|col|' '|'   # 'col' 을 경계로 안 봄 ('colgroup' 은 남음)
  mut g03 '|track|ul)' '|track|ul|span)'   # 목록에 없는 인라인 태그 'span' 을 경계로 (오탐 — 화면에선 붙어 보이는 글이 멈춤)
  mut g03 '|track|ul)(?![A-Za-z0-9:._-])' '|track|ul)'   # 이름 그대로 규칙을 끔 ('<pre-x>' 를 'pre' · '<para>' 를 'p' · '<colx>' 를 'col' 로)
  # ── 12-21 리뷰 GS — S1 화면 기준 보기 · S2 강조 차례 · S3 링크 · S8 띄움 · S15 원시 HTML · S16 이름 꼴 · S17 '+ w' · NFKC · 문자 참조 · S9 IFS · h64 · 증명 다시 대조 · 검사본 상한 · 가드 ──
  mut n91 'for z in (k, d) if VIS.search(z) or HID.search(z) for h in' 'for z in () if VIS.search(z) or HID.search(z) for h in'   # 화면 기준 보기를 뺌 (BRK 보기만 — '<link>' 를 띄워 주소를 끊는다)
  mut n91q 'if VIS.search(z) or HID.search(z) for h in' 'if VIS.search(z) for h in'   # 숨김 상자만 든 줄엔 화면 기준 보기를 안 만듦
  mut n91b '|header|hgroup|hr|' '|header|hr|'   # 화면 블록에서 hgroup 을 뺌
  mut n91x '|header|hgroup|hr|' '|header|hr|'
  mut n91y '|ul|xmp)' '|ul)'   # xmp
  mut n91z '|li|listing|main|' '|li|main|'   # listing
  mut n91s '|td|textarea|tfoot|' '|td|tfoot|'   # textarea
  mut n92 '|section|select|summary|' '|section|summary|'   # select
  mut n92b '|br|button|caption|' '|br|caption|'   # button
  mut n92c '|iframe|img|input|' '|iframe|input|'   # img
  mut n92d '|img|input|legend|' '|img|legend|'   # input
  mut n92e '|summary|svg|table|' '|summary|table|'   # svg
  mut n91w '|nav|noscript|ol|' '|nav|ol|'   # noscript
  mut n91c '|legend|li|listing|' '|legend|li|link|listing|'   # 안 보이는 '<link>' 를 화면 블록으로 (17 개 빼기를 끔)
  mut n91d '|p|pre|search|' '|p|param|pre|search|'   # param
  mut n91e '|aside|blockquote|' '|aside|base|blockquote|'   # base
  mut n91g '|center|dd|' '|center|col|dd|'   # col
  mut n91o '|ol|p|pre|' '|ol|option|p|pre|'   # option
  mut n91p 'for h in ((" ", "") if HID.search(z) else (" ",))' 'for h in ((" ",) if HID.search(z) else (" ",))'   # 숨김 상자를 빈 글로 지운 꼴을 뺌 ('192.0.<title>x</title>2.8')
  mut n91q 'HID.sub(h, x))' 'x)'   # 숨김 상자 (내용째) 를 안 지움
  mut n91r 'HID.sub(h, x))' 'x)'
  mut n91t 'HID.sub(h, x))' 'x)'
  mut n93 'EMX = ["o", "p"]' 'EMX = ["p"]'   # 'o' 꼴을 뺌 (백틱 · 물결을 먼저 벗긴 뒤 낱말 안 '_')
  mut n93b 'EMX = ["o", "p"]' 'EMX = ["p"]'
  mut n93c 'return outer(EMR["_"], EMR["`"].sub("", EMR["~"].sub("", EMR["*"].sub("", x))))' 'return EMR["`"].sub("", EMR["~"].sub("", EMR["*"].sub("", outer(EMR["_"], x))))'   # 'o' 를 전 판 차례로 ('_' 먼저)
  mut n93d 'EMX = ["o", "p"]' 'EMX = ["o"]'   # 짝 '__x__' 꼴을 뺌
  mut n93e 'EMX = ["o", "p"]' 'EMX = ["o"]'
  mut n93f 'PAIR = re.compile("__([^_\n]+)__")' 'PAIR = re.compile("(?!)")'
  mut n94 'y, k = lnk(z)' 'y, k = z, []'   # 링크 벗김을 뺌
  mut n94e 'y, k = lnk(z)' 'y, k = z, []'
  mut n94f 'y, k = lnk(z)' 'y, k = z, []'
  mut n94b 'elif x[i] == "(":' 'elif False:'   # 목적지 괄호 짝을 안 셈
  mut n94c 'j = e + 1 if e >= 0 and act else -1' 'j = -1'   # 이름 · 접은 참조를 안 풂
  mut n94l 'j = e + 1 if e >= 0 and act else -1' 'j = -1'
  mut n94k 'elif act and norm(t) in refs:' 'elif False:'   # 줄임 참조를 안 풂
  mut n95 'if j > i and x[j:j + 1] in ("\"", "'"'"'", "("):' 'if False:'   # 제목을 안 읽음
  mut n95b 'if j > i and x[j:j + 1] in ("\"", "'"'"'", "("):' 'if False:'
  mut n95h 'LCAP = 1000' 'LCAP = 100'   # 상한을 줄이면 LCAP 안 제목도 못 읽음
  mut n95i 'x = x[:k + LCAP]' 'x = x'   # 상한 없이 읽음 (넘는 제목이 못 읽은 서식이 아님)
  mut n95i ' + sorted(set(odd))[:3]' ''   # 링크 못 읽은 줄을 못 읽은 서식에 안 넣음
  mut n95p 'odd = odd or j < 0' 'odd = odd'   # 안 풀린 '](' (여는 '[' 는 있음) 를 못 읽은 서식으로 안 봄
  mut n95q 'odd = odd or j < 0' 'odd = odd'
  mut n95t 'elif c == "]" and x[i + 1:i + 2] == "(":' 'elif False:'   # 여는 '[' 없는 '](' 를 못 읽은 서식으로 안 봄
  mut n95v 'q[2] = False' 'q[2] = True'   # 링크 글 안 링크를 막지 않음 (바깥 '](' 를 링크로 품)
  mut n96 'if SPC.search(e):' 'if False:'   # FF · VT · NEL 띄움 꼴을 뺌
  mut n96c 'if SPC.search(e):' 'if False:'
  mut n96g 'if SPC.search(e):' 'if False:'
  mut n94n '    for f in (ent, nfk):' '    for f in (nfk,):'   # 문자 참조 보기를 뺌
  mut n99b '    for f in (ent, nfk):' '    for f in (nfk,):'
  mut n99 '    for f in (ent, nfk):' '    for f in (ent,):'   # NFKC 보기를 뺌
  mut n97 'k, d = RAWH.sub("", k), RAWH.sub("", d)' 'k, d = k, d'   # 원시 HTML 을 안 지움
  mut n97e 'k, d = RAWH.sub("", k), RAWH.sub("", d)' 'k, d = k, d'
  mut n97g 'k, d = RAWH.sub("", k), RAWH.sub("", d)' 'k, d = k, d'
  mut n97d '|<!\\[CDATA\\[.*?\\]\\]>|' '|'   # CDATA 를 안 지움
  mut n97b '|<![A-Za-z][^>\n]*>")' '")'   # 선언을 안 지움
  mut n97h 'CMT = re.compile("<!--(?:-?>|(.*?)--!?>)")' 'CMT = re.compile("<!--(?:(.*?)--!?>)")'   # 짧은 주석을 안 봄
  mut n97i 'CMT = re.compile("<!--(?:-?>|(.*?)--!?>)")' 'CMT = re.compile("<!--(?:>|(.*?)--!?>)")'   # '<!--->' 만 안 봄
  mut n97j '(.*?)--!?>)")' '(.*?)-->)")'   # HTML5 '--!>' 닫음을 안 봄
  mut n97k '(?:[ \t/]+|(?<=[\"'"'"']))' '[ \t]+'   # 따옴표 값 뒤 빈칸 없는 속성 · '/' 가름을 안 봄
  mut n97l '(?:[ \t/]+|(?<=[\"'"'"']))' '(?:[ \t]+|(?<=[\"'"'"']))'   # '/' 가름만 뺌
  mut n97m '[ \t/]*>")' '[ \t]*/?>")'   # 끝 '/ >' 를 안 봄
  mut n97o ' + lines3(c, RAWH_OPEN)' ''   # 안 닫힌 원시 HTML 을 못 읽은 서식으로 안 봄
  mut n99d 'if not NAMEOK.match(n):' 'if False:'   # 파일 이름 인계 꼴을 안 봄
  mut n99e 'if not NAMEOK.match(n):' 'if False:'
  mut n99e 'NAMEOK = re.compile("[A-Za-z0-9_][A-Za-z0-9_.-]*\\Z")' 'NAMEOK = re.compile("[A-Za-z0-9_.-]+\\Z")'   # 앞 '-' 를 받음
  mut n98 'for z in [t, c, o] + w:' 'for z in [t, c, o]:'   # 기본 목록 경계 '+ w' 를 뺌 (Codex P3-1 · agy P3-2 — 중복이 아니다)
  mut n98b 'for z in [t, c, o] + w:' 'for z in [t, c, o]:'
  mut c32 '{ ( IFS=$'"'"' \t\n'"'"' && set +f' '{ ( set +f' "IFS=' ' read -r NF K" 'read -r NF K'   # 머리 IFS + NF K read 의 IFS 를 함께 끔 (IFS=: 면 ① 의 NF K 가 안 갈림 · 12-21 GT — 머리만 끈 변이는 같은 꼴: U1 로 'for r in $(…)' 가 없어져 머리 IFS 에 기대는 곳이 없다)
  mut c33 '{ ( IFS=$'"'"' \t\n'"'"' && set +f' '{ ( set +f' "IFS=' ' read -r NF K" 'read -r NF K'   # 같은 꼴 · 부른 셸 IFS= (빈칸)
  mut c31 '{ ( IFS=$'"'"' \t\n'"'"' && set +f' '{ ( set +f' 'while IFS='"'"' '"'"' read -r r o h' 'while read -r r o h'   # 머리 · 증명 read 둘 다 IFS 를 안 정함 (전 판 — 깨진 증명)
  mut c31 '{ ( IFS=$'"'"' \t\n'"'"' && set +f' '{ ( set +f' "IFS=' ' read -r NF K" 'read -r NF K'   # 머리 · NF K read 둘 다 (① 줄 숫자 칸이 깨짐)
  mut c31 '{ ( IFS=$'"'"' \t\n'"'"' && set +f' '{ ( set +f' 'while IFS='"'"' '"'"' read -r r o h' 'while read -r r o h' 'RH=$(h64 "$G/$o") || { echo' 'RH=$(sha256sum < "$G/$o" | cut -c1-64) || { echo'   # 셋 다 (+ h64 · 증명 대조는 남음 — 증명 다시 대조가 세운다)
  mut n99f '&& python3 -I "$TMP/rd.py" proof "$G" "$TMP/bound" "$J" "$N"' '&& true'   # 증명 다시 대조를 뺌
  mut n99f 'if os.path.islink(pf) or not os.path.isfile(pf) or open(pf, "rb").read() != ("\n".join(want) + "\n").encode("utf-8"):' 'if False:'
  mut c05 'if len(want) == 2:' 'if False:'   # 결속 0 인데 증명 파일 없음 길을 끔 (양성 c05 가 멈춘다)
  mut n99g 'h64() { local x; [ -f "$1" ] && [ ! -L "$1" ] && x=$(sha256sum < "$1") && x=${x%% *} && [ ${#x} = 64 ] && case $x in *[!0-9a-f]*) false;; esac && printf '"'"'%s'"'"' "$x"; }' 'h64() { sha256sum < "$1" | cut -c1-64; }'   # 검사 없는 전 판 꼴
  mut n99h 'h64() { local x; [ -f "$1" ] && [ ! -L "$1" ] && x=$(sha256sum < "$1") && x=${x%% *} && [ ${#x} = 64 ] && case $x in *[!0-9a-f]*) false;; esac && printf '"'"'%s'"'"' "$x"; }' 'h64() { sha256sum < "$1" | cut -c1-64; }'
  mut n99i 'h64() { local x; [ -f "$1" ] && [ ! -L "$1" ] && x=$(sha256sum < "$1") && x=${x%% *} && [ ${#x} = 64 ] && case $x in *[!0-9a-f]*) false;; esac && printf '"'"'%s'"'"' "$x"; }' 'h64() { sha256sum < "$1" | cut -c1-64; }'
  mut n99j 'h64() { local x; [ -f "$1" ] && [ ! -L "$1" ] && x=$(sha256sum < "$1") && x=${x%% *} && [ ${#x} = 64 ] && case $x in *[!0-9a-f]*) false;; esac && printf '"'"'%s'"'"' "$x"; }' 'h64() { sha256sum < "$1" | cut -c1-64; }'
  mut n99g '&& [ ${#x} = 64 ]' ''   # 길이를 안 봄
  mut n99i '&& case $x in *[!0-9a-f]*) false;; esac' ''   # 16 진을 안 봄
  mut n99h 'x=$(sha256sum < "$1") &&' 'x=$(sha256sum < "$1"; true) &&'   # 끝 코드를 안 봄
  mut n99j '&& [ ! -L "$1" ]' ''   # 링크를 안 봄
  mut n99k 'VCAP = 512' 'VCAP = 10 ** 9'   # 검사본 상한을 끔
  mut n99k 'if nv > VCAP:' 'if False:'
  mut n91 'for k in guard(b0.decode("utf-8", "surrogateescape"), g3):' 'for k in []:'   # 내용 가드를 끔
  mut n94j 'if guard(n0.decode("utf-8", "surrogateescape"), g3):' 'if False:'   # 파일 이름 가드를 끔
  mut n92f 'for rx in (ESC, ESC_LEFT, CTL, OVER, GH)' 'for rx in (ESC, ESC_LEFT, CTL, OVER)'   # 꺾쇠를 서식 자리로 안 봄
  mut n96k 'for rx in (ESC, ESC_LEFT, CTL, OVER, GH)' 'for rx in (ESC_LEFT, CTL, OVER, GH)'   # ANSI 를 서식 자리로 안 봄
  mut n96j 'for rx in (ESC, ESC_LEFT, CTL, OVER, GH)' 'for rx in (ESC, ESC_LEFT, OVER, GH)'   # 제어 글자를 서식 자리로 안 봄
  mut n99b 'if r != m.group(0):' 'if False:'   # 문자 참조를 서식 자리로 안 봄
  mut n99c 'sp += [(m.start(), m.end(), m.group(0)[1], False) for m in GB.finditer(x)]' 'sp += []'   # 역슬래시를 서식 자리로 안 봄
  mut n93 '        if len(rs) > 1:' '        if False:'   # 강조 묶음을 서식 자리로 안 봄
  mut c26 'if k != "_" or not inner(x, m)]' 'if True]'   # 낱말 안 '_' 도 서식 자리로 (오탐 — 'run_1.5_2.0')
  mut c26 '        if len(rs) > 1:' '        if len(rs) > 0:'   # 짝 없는 묶음도 (오탐 — '3*0.5')
  mut n95m 'for f in (lambda z: [(m.start(1), m.end(1), "", False) for m in GLE.finditer(z)], gtok2):' 'for f in (gtok2,):'   # ']' '(' 사이 강조를 안 이음
  mut n94 'for f in (lambda z: [(m.start(1), m.end(1), "", False) for m in GLE.finditer(z)], gtok2):' 'for f in (lambda z: [(m.start(1), m.end(1), "", False) for m in GLE.finditer(z)],):'   # 가드가 링크 꼴을 안 봄
  mut n95f '        if m.start() < e:' '        if False:'   # 앞 링크 목적지 안 '](' 를 건너뛰지 않음 (θ 교차 구간)
  mut n97n 'return soft != 1 and k < len(hd) and hd[k] <= b' 'return False'   # 굳은 서식의 끝 닿음을 안 봄
  mut n97n 'or (r > 1 and near(m.start(), m.end(), 0)):' 'or (r > 2 and near(m.start(), m.end(), 0)):'   # 굳은 서식도 세 토막 넘게만 (줄 끝 '192.0.<b' 를 놓침)
  mut c26 'if (r > 2 and near(m.start(), m.end(), 1))' 'if (r > 1 and near(m.start(), m.end(), 1))'   # 무른 서식도 두 토막부터 (오탐 — 'q~~7.8~~9')
  mut n97n 'rx is GH) for rx in' 'False) for rx in'   # 꺾쇠를 무른 서식으로
  mut n93 'if soft and k < len(tp) and tp[k] < b:' 'if False:'   # 무른 서식이 조각 안에 든 것을 안 봄
  mut c26 'sp += [(m.start(), m.end(), "", False) for m in rs]' 'sp += [(m.start(), m.end(), "", True) for m in rs]'   # 강조를 굳은 서식으로 (오탐 — '**0.25**')
  mut n94 'if (r > 2 and near(m.start(), m.end(), 1)) or (r > 1 and near(m.start(), m.end(), 0)):' 'if False:'   # IPv4 조각을 안 봄
  mut n93 'if z.count(":") >= 2 and len([y for y in z.split(":") if y]) >= 2 and' 'if False and'   # IPv6 조각을 안 봄
  mut c26 ' and not (z.count(":") == 2 and m.start() and c[m.start() - 1].isalnum())' ''   # C++ 'a::b' 를 조각으로 (오탐 — 'std::<b>bad</b>_alloc')
  mut n91l 'return any(0 < p < len(c) and' 'return False and any(0 < p < len(c) and'   # 이름 조각을 안 봄
  mut n99 '    if re.search("[^\x00-\x7f]", x) and unicodedata.normalize("NFKC", x) != x:' '    if False:'   # 가드가 NFKC 줄을 안 봄
  mut c35 ' and not w.isdigit())' ')'   # 숫자만인 이름 조각도 (오탐 — 'node456' 의 '456')
  mut n95i 'sp, e = [(m.start(), m.end(), "", True) for m in re.finditer("!?\\[|\\]", c)], 0' 'sp, e = [(m.start(), m.end(), "", False) for m in re.finditer("!?\\[|\\]", c)], 0' '            sp.append((m.end() - 1, m.end(), "", True))' '            sp.append((m.end() - 1, m.end(), "", False))'   # 링크 꼴 (대괄호 · 안 풀린 '(') 을 무른 서식으로
  mut n95p 'sp, e = [(m.start(), m.end(), "", True) for m in re.finditer("!?\\[|\\]", c)], 0' 'sp, e = [(m.start(), m.end(), "", False) for m in re.finditer("!?\\[|\\]", c)], 0' '            sp.append((m.end() - 1, m.end(), "", True))' '            sp.append((m.end() - 1, m.end(), "", False))'   # 링크 꼴 (대괄호 · 안 풀린 '(') 을 무른 서식으로
  # ── 12-21 GT (GU-A) — U1 일대일 · V1 안 바뀐 출력 · V4 부른 셸 · V8 이름 · 로컬 ref · 내용 지문 · 서식 목록 · push 블록 (pmut) ──
  mut u01 '-printf '"'"'%f\0'"'"' ) > "$TMP/rl0" && LC_ALL=C sort' '-printf '"'"'%f\0'"'"'; true ) > "$TMP/rl0" && LC_ALL=C sort'   # 목록 find 끝 코드를 버림 (전 판 — 일대일은 잡지만 까닭이 다르다)
  mut u02 '&& python3 -I "$TMP/rd.py" one "$S" "$G" "$TMP/rl" "$TMP/bound" \' '\'   # 일대일 대조를 빼면 (가린 사본 빠짐 · 더함 · 겹침 · 0 · 빠진 결속)
  mut u02 ' or own(s) != own(g):' ':'   # 가린 사본을 따로 안 봄
  mut u03 ' or own(s) != own(g):' ':'
  mut u04 ' or len(set(fl)) != len(fl)' ''   # 같은 이름 둘
  mut u05 ' or set(fl) != set(own(s))' ''   # 목록 = 스냅숏 을 안 봄 (find 가 0 개를 내고 끝 코드 0)
  mut u06 'if fl is None or bl != fl or' 'if fl is None or'   # 결속 목록 = 목록 을 안 봄
  mut v01 '[ "$RH" = "$h" ] || printf '"'"'BOUND' 'printf '"'"'BOUND'   # 안 바뀐 출력도 증명 줄 (전 판 — '"'"'raw = red'"'"')
  mut v01 '        if rd != w[2]:' '        if True:'   # 다시 대조가 안 바뀐 출력에도 줄을 바람
  mut v02 'if len(want) == 2:' 'if False:'   # 증명 줄 0 이면 증명 파일 없음 길을 끔
  mut n99m '&& set +f && shopt -u nocasematch nullglob failglob nocaseglob &&' '&& set +f &&'   # 부른 셸 nocasematch 를 안 되돌림 (h64 가 대문자 16 진을 받음)
  mut n99n '{ unset GLOBIGNORE 2>/dev/null || { echo "⛔ 부른 셸의 GLOBIGNORE 를 못 풀었다 (읽기 전용) — 새 셸에서 다시"; false; }; } && FR=' 'FR='   # 읽기 전용 GLOBIGNORE 를 못 봄
  mut n99l 'NAMEOK = re.compile("[A-Za-z0-9_][A-Za-z0-9_.-]*\\Z")' 'NAMEOK = re.compile("[A-Za-z0-9_.][A-Za-z0-9_.-]*\\Z")'   # 앞 '"'"'.'"'"' 를 받음 (전 판)
  mut v8a 're.fullmatch("[A-Za-z0-9_][A-Za-z0-9_.-]*\\.(receipt|postcheck)", w[0]) or not re.fullmatch("[A-Za-z0-9_][A-Za-z0-9_.-]*\\.out", w[1])' 're.fullmatch("[A-Za-z0-9_.-]+\\.(receipt|postcheck)", w[0]) or not re.fullmatch("[A-Za-z0-9_.-]+\\.out", w[1])'   # 앞 '"'"'-'"'"' 를 받음 (전 판)
  mut v8b 'if w[0].rsplit(".", 1)[0] != w[1][:-4] or w[0] in seen:' 'if w[0] in seen:'   # 줄기를 안 봄
  mut v8c 'if w[0].rsplit(".", 1)[0] != w[1][:-4] or w[0] in seen:' 'if w[0].rsplit(".", 1)[0] != w[1][:-4]:'   # 같은 영수증 둘을 안 봄
  mut n101 ' && { ! git -C "$MAIN" rev-parse --verify -q "$CR" >/dev/null || {' ' && { true || {'   # ④ 로컬 회수 ref 있음을 안 봄 (⑥ 에서야 멈춘다 · 까닭이 다르다)
  mut n100 'update-ref "$CR" "$NC" ""' 'update-ref "$CR" "$NC"'   # 로컬 회수 ref 를 덮음 (그사이 생긴 것)
  mut c01 '&& DG=$(h64 "$TMP/lt") ||' '&& DG=$(sha256sum < "$TMP/lt" | cut -c1-63) ||'   # 내용 지문이 틀림 (collected_ok 가 ls-tree 로 다시 셈)
  mut c01 '&& cat "$TMP/fmt.txt" \' '\'   # 서식 목록을 안 찍음
  mut c01 'echo "  push 블록 셋째 줄: N=$N; J=$J; D=$DG"' 'echo "  push 블록 셋째 줄: N=$N; J=$J; D=$NC"'   # 셋째 줄에 다른 값
  mut g02 'sys.exit(1 if [l for l, _ in hit if l not in (gdl, unp)] else 0)' 'sys.exit(1 if hit else 0)'   # 가드 · 못 읽은 서식에서도 멈춤 (전 판 — 이제 정보)
  mut g02 '"⚠" if lab in (gdl, unp) else "⛔"' '"⛔"'   # 정보 줄을 멈춤 줄 꼴로
  mut g02 '    open(os.path.join(os.path.dirname(g), "fx"), "w", encoding="utf-8", errors="surrogateescape").write("".join(fx))' '    pass'   # 정보 칸 파일을 안 씀 (서식 목록이 깨짐)
  # 서식 목록 규칙 (funit 반례 꼴 · f01 대조 · c01)
  mut funit 'r = set(i for i, x in enumerate(ls) if FXN.search(x) or ' 'r = set(i for i, x in enumerate(ls) if '   # ASCII 밖 글자 (Cf · 폭 없는 공백 · 전각 …)
  mut funit ' or FXT.search(x) or "`" in x' ' or "`" in x'   # '"'"'<'"'"' 뒤 글자
  mut funit ' or "`" in x or FXB.search(x)' ' or FXB.search(x)'   # 백틱
  mut funit ' or FXB.search(x) or FXL.search(x)' ' or FXL.search(x)'   # 역슬래시
  mut funit ' or FXL.search(x) or FXD.search(x)' ' or FXD.search(x)'   # '"'"']('"'"' · '"'"']['"'"' · '"'"'!['"'"'
  mut funit ' or FXD.search(x) or ("&" in x' ' or ("&" in x'   # 참조 정의 꼴
  mut funit ' or ("&" in x and html.unescape(x) != x))' ')'   # 문자 참조
  mut funit '    r |= empair(ls) | hspan(t) | lspan(ls)' '    r |= hspan(t) | lspan(ls)'   # 짝 강조 (여러 줄)
  mut funit '    r |= empair(ls) | hspan(t) | lspan(ls)' '    r |= empair(ls) | lspan(ls)'   # 꺾쇠 서식이 걸친 줄
  mut funit '    r |= empair(ls) | hspan(t) | lspan(ls)' '    r |= empair(ls) | hspan(t)'   # 안 닫힌 '"'"']('"'"' 다음 줄
  mut funit '        r |= set(i for i, x in enumerate(ls) if "[" in x or "]" in x)' '        pass'   # 참조 정의가 있는 파일의 '"'"'['"'"' 든 줄
  mut funit '            ent.add((n, int(k)))' '            pass'   # check 의 정보 칸을 안 더함
  mut funit '        if sl.get(n) == hashlib.sha256(b).hexdigest():' '        if n in sl:'   # 봉인 입력을 바이트 대조 없이 뺌
  mut c01 '        if sl.get(n) == hashlib.sha256(b).hexdigest():' '        if False:'   # 봉인 입력도 봄 (manifest.json 한글)
  mut c01 '        if n == cf:' '        if False:'   # collect 를 다 봄 (블록 글 한글)
  mut c01 '                if v and v.group(1) != "없음" and flines(v.group(1)):' '                if v and flines(v.group(1)):'   # '"'"'없음'"'"' 도 봄
  mut funit 'FCAP = 200 ' 'FCAP = 100000 '   # 상한 없음
  mut funit '        if flines(n):' '        if False:'   # 파일 이름을 안 봄
  mut f01 '                    rs.append((i,) + ((lf and (not rf or cpu(a)), rf and (not lf or cpu(b))) if k == "_" else (lf, rf)))' '                    rs.append((i, True, True))'   # 줄에 묶음 둘이면 짝 (여닫이 규칙 없음 — QE BFGS 줄이 뜬다)
  mut f01 'FXD = re.compile("\\]:[ \t]*(?:$|(?:<[^<>]*>|[^ \t<][^ \t]*)[ \t]*(?:$|' 'FXD = re.compile("\\]:[ \t]*(?:.*|(?:<[^<>]*>|[^ \t<][^ \t]*)[ \t]*(?:$|'   # ']:' 뒤 아무것 (UCX · PCIe · 시각 줄이 뜬다)
  mut f03c '                elif t[k] == ">":' '                elif t[k] == "\n":'   # 태그를 줄 끝에서 닫음 (여러 줄 태그 둘째 줄이 안 뜸)
  mut f03k '        r |= set(i for i, x in enumerate(ls) if "[" in x or "]" in x)' '        r |= set()'
  mut f08 'else "\\\\u{%x}"%ord(c)' 'else c'   # 보는 법이 날 글자를 찍음 (ESC · 폭 없는 공백)
  # push 블록 (pmut — 칸은 회수 블록 원문 · push 블록만 바꿈)
  pmut pn07 '{ printf '"'"'%s\n'"'"' "$D" | grep -qxE '"'"'[0-9a-f]{64}'"'"' ||' '{ true ||'   # D 꼴을 안 봄 (지문 대조에서야 멈춘다 · 까닭이 다르다)
  pmut pn05 '{ C=$(git -C "$MAIN" rev-parse --verify -q "$CR^{commit}") ||' '{ C=$(git -C "$MAIN" rev-parse --verify -q "$CR^{commit}"; true) ||'
  pmut pn02 '&& [ "$(h64 "$TMP/lt")" = "$D" ] ||' '||'   # 내용 지문을 안 봄
  pmut pn04 '&& [ "$(h64 "$TMP/lt")" = "$D" ] ||' '||'
  pmut pn12 '{ P=$(git -C "$MAIN" rev-parse --verify -q "$C^1^{commit}") ||' '{ P=$(git -C "$MAIN" rev-parse --verify -q "$C^1^{commit}"; true) ||'
  pmut pn14 'ck() { [ "$(git -C "$MAIN" rev-list --parents -n 1 "$1")" = "$1 $2" ] &&' 'ck() {'   # 부모 하나를 안 봄 (병합 커밋 · 남의 커밋이 같이 감)
  pmut pn01 ' && git -C "$MAIN" cat-file commit "$1" | sed '"'"'1,/^$/d'"'"' | cmp -s - <(printf '"'"'%s\n'"'"' "$MSG")' ''   # 메시지를 안 봄
  pmut pn09 ' && [ "$(git -C "$MAIN" log -1 --format='"'"'%an <%ae> %cn <%ce>'"'"' "$1")" = "ibb <ibb@localhost> ibb <ibb@localhost>" ]' ''   # 작성자를 안 봄
  pmut pn03 ' && [ -z "$(awk -F'"'"'\t'"'"' -v d="$DST/" '"'"'!($1 == "A" && index($2, d) == 1)'"'"' "$TMP/dt")" ]' '' ' && [ "$(wc -l < "$TMP/dt")" = "$(wc -l < "$TMP/lt")" ]' ''   # 회수 폴더 밖 변경을 안 봄 (awk 대조 + 줄 수 대조 — 부모에 회수 폴더가 없고 회수 폴더 = 내용 지문이라 바깥 변경은 줄 수로도 잡혀 둘을 함께 끈다)
  pmut pn06 '&& { ! git -C "$MAIN" cat-file -e "$T:$DST" 2>/dev/null ||' '&& { true ||'   # origin 의 회수 폴더를 안 봄 (ck 가 '"'"'부모에 회수 폴더 없음'"'"' 으로 잡지만 까닭이 다르다)
  pmut pn10 '[ -n "$FS" ] && [ "$FS" = "$RS" ] && FOK=1;' '[ -n "$FS" ] && FOK=1;'   # 받은 SHA 를 원격 가지와 대조 안 함
  pmut pp01 'if [ "$T" = "$P" ]; then PS=$C' 'if true; then PS=$C'   # origin 이 움직여도 옛 커밋을 보냄 (fast-forward 아님)
  pmut pp01 'GIT_INDEX_FILE=$TMP/idx git -C "$MAIN" read-tree "$T" &&' 'GIT_INDEX_FILE=$TMP/idx git -C "$MAIN" read-tree "$P" &&'   # 새 끝이 아니라 옛 부모 트리 위에 (다른 세션 파일이 지워짐)
  pmut pp03 'env GIT_AUTHOR_NAME=ibb GIT_AUTHOR_EMAIL=ibb@localhost GIT_COMMITTER_NAME=ibb GIT_COMMITTER_EMAIL=ibb@localhost git -C "$MAIN" commit-tree' 'git -C "$MAIN" commit-tree'   # 다시 만든 커밋 신원을 안 정함
  pmut c01 'git -C "$MAIN" push --no-follow-tags origin "$PS:refs/heads/$B" && git -C "$MAIN" update-ref -d "$CR" "$C" && echo' 'git -C "$MAIN" push --no-follow-tags origin "$PS:refs/heads/$B" && echo'   # push 뒤 로컬 회수 ref 를 안 지움
  pmut c01 'NP=$(git -C "$MAIN" show "$C:$DST/redaction_proof.txt" | grep -c '"'"'^BOUND '"'"')' 'NP=0'   # 메시지 재구성이 틀림 (ck 가 메시지로 멈춤)
  # ⑥ 커밋 신원 (R3) · push 뒤 정리
  mut c14 'env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W"' 'git -C "$W"'
  mut c14 ' -c author.name=ibb -c author.email=ibb@localhost -c committer.name=ibb -c committer.email=ibb@localhost commit' ' commit'
  mut n45 '{ [ "$(git -C "$W" log -1 --format='\''%an <%ae> %cn <%ce>'\'' "$NC")" = "ibb <ibb@localhost> ibb <ibb@localhost>" ] ||' '{ true ||'
  mut c01 '&& git -C "$MAIN" worktree remove --force "$W"' ''                                                             # push 뒤 정리
  red=0; tot=0
  for i in "${!MT[@]}"; do
    tgt=${MT[$i]}; old=${MO[$i]}; new=${MN[$i]}
    want "$tgt" || continue
    tot=$((tot+1))
    if [ "${MK[$i]}" = p ]; then BASEB=$PBLOCK; else BASEB=$BLOCK; fi
    MB=${BASEB/"$old"/"$new"}
    o2=${MO2[$i]}; n2=${MN2[$i]}
    if [ -n "$o2" ]; then M1=$MB; MB=${MB/"$o2"/"$n2"}; [ "$MB" != "$M1" ] || { echo "  ⚠ 변이 $tot ($tgt) — 둘째 글이 블록에 없다: $(printf '%s' "$o2" | cut -c1-70)"; continue; }; fi
    o3=${MO3[$i]}; n3=${MN3[$i]}
    if [ -n "$o3" ]; then M1=$MB; MB=${MB/"$o3"/"$n3"}; [ "$MB" != "$M1" ] || { echo "  ⚠ 변이 $tot ($tgt) — 셋째 글이 블록에 없다: $(printf '%s' "$o3" | cut -c1-70)"; continue; }; fi
    if [ "$MB" = "$BASEB" ]; then echo "  ⚠ 변이 $tot ($tgt) — 찾을 글이 블록에 없다: $(printf '%s' "$old" | cut -c1-70)"; continue; fi
    b0=$bad; ok0=$ok; F0=$FAILED
    if [ "${MK[$i]}" = p ]; then MPB=$MB $tgt > "$T/mut_$tot.log" 2>&1; else $tgt "$MB" > "$T/mut_$tot.log" 2>&1; fi
    if [ "$bad" -gt "$b0" ]; then red=$((red+1)); echo "  ✓ 변이 $tot ($tgt) 빨강 — $(printf '%s' "$old" | cut -c1-70)"
    else echo "  ✗ 변이 $tot ($tgt) 초록으로 남음 — $(printf '%s' "$old" | cut -c1-70)"; fi
    bad=$b0; ok=$ok0; FAILED=$F0
  done
  echo "회수 블록 v2 변이 $red/$tot 빨강"; [ "$red" = "$tot" ]; exit $?
fi

CUR=""
RUNNER=$REPO/tools/wad/run_gb_relax_ibb.sbatch
chk "구조: 첫 줄 set +H" test "$(head -1 <<< "$BLOCK0")" = "set +H"
chk "구조: 둘째 줄 '검사용 · run 아님'" bash -c 'sed -n 2p <<< "$1" | grep -q "^# 검사용 · run 아님"' _ "$BLOCK0"
chk "구조: 셋째 줄 = '$NJ0' (잡마다 채우는 자리)" test "$(sed -n 3p <<< "$BLOCK0")" = "$NJ0"
chk "구조: bash -n 통과" bash -n <(printf '%s\n' "$BLOCK0")
chk "구조: 대상 브랜치 · 목적 폴더 · 잡 폴더 · worktree 꼴" bash -c 'grep -q "^B=claude/evac-2026-12-16;" <<< "$1" && grep -qF "DST=$2/\${N}_\$J;" <<< "$1" &&
  grep -qF "JD=\$HOME/work/ibb_jobs/\${N}_\$J;" <<< "$1" && grep -qF "W=\$HOME/work/wt_fetch\$J;" <<< "$1"' _ "$BLOCK0" "$RAWP"
chk "구조 (GT): 회수 블록은 push 하지 않는다 (git … push 없음) · 마지막 줄 = 로컬 회수 ref 를 만든 뒤 내용 지문 · 서식 목록을 찍고 임시 worktree 를 지움 · '✅ 회수 커밋 끝 (push 안 함' · 그 줄 뒤 없음" bash -c '
  ! grep -qE "git -C \"[^\"]*\" push|git push" <<< "$1" && grep -qF "&& { git -C \"\$MAIN\" update-ref \"\$CR\" \"\$NC\" \"\" && [ \"\$(git -C \"\$MAIN\" rev-parse --verify -q \"\$CR^{commit}\")\" = \"\$NC\" ] ||" <<< "$1" &&
  tail -1 <<< "$1" | grep -qE "^ && git -C \"\\\$MAIN\" worktree remove --force \"\\\$W\" && echo \"✅ 회수 커밋 끝 \(push 안 함.*\) \|\| \{ echo \"⛔ 멈췄다 — [^\"]*\"; false; \}; \}$"' _ "$BLOCK0"
chk "구조: 봉인 — gbrlx111 · gbrlx110 · gbrlx010r1 = 저장소 SHA256SUMS sha256 (r1 = 발급 035ad112… · 리뷰 GM P3) + 입력 경로" bash -c '
  h1=$(sha256sum < "$2/111_0.45/SHA256SUMS" | cut -c1-64); h2=$(sha256sum < "$2/110_0.47/SHA256SUMS" | cut -c1-64); h3=$(sha256sum < "$5/$4/SHA256SUMS" | cut -c1-64)
  [ "$h3" = 035ad11242b22c899ec6e319ca334e3b6ede6a2359d1aa3ff492663605aa0835 ] &&
  grep -qF "gbrlx111) I=$3/111_0.45; EXP=$h1;;" <<< "$1" && grep -qF "gbrlx110) I=$3/110_0.47; EXP=$h2;;" <<< "$1" &&
  grep -qF "gbrlx010r1) I=$4; EXP=$h3;;" <<< "$1" && grep -qF "*) I=; EXP=;;" <<< "$1"' _ "$BLOCK0" "$REPO/$INP" "$INP" "$R1P" "$REPO"
chk "구조: RT = 실행기 기본 RUNTIME_SHA256 = gb_rigid_separation.RUNTIME_LIB_SHA256 = 런타임 lib sha256" bash -c '
  rt=$(sed -nE "s/^RUNTIME_SHA256=\\\$\{RUNTIME_SHA256:-([0-9a-f]{64})\}$/\1/p" "$2"); lib=$(sha256sum < "$3/tools/lib/qe_gpu_runtime.sh" | cut -c1-64)
  py=$(sed -nE "s/^RUNTIME_LIB_SHA256 = \"([0-9a-f]{64})\".*/\1/p" "$3/tools/wad/gb_rigid_separation.py")
  [ -n "$rt" ] && [ "$rt" = "$lib" ] && [ "$rt" = "$py" ] && grep -qF "RT=$rt;" <<< "$1"' _ "$BLOCK0" "$RUNNER" "$REPO"
chk "구조: 영수증 · 사후 검사 printf 꼴 = 실행기 write_step_receipt · write_step_postcheck 꼴 (글자 그대로)" bash -c '
  r=$(grep -oF "printf '"'"'STEP=%s\nRC=0\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n'"'"'" "$2" | head -1)
  p=$(grep -oF "printf '"'"'STEP=%s\nRC=%s\nPOSTCHECK=ok\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n'"'"'" "$2" | head -1)
  [ -n "$r" ] && [ -n "$p" ] && grep -qF "$r" <<< "$1" && grep -qF "$p" <<< "$1"' _ "$BLOCK0" "$RUNNER"
chk "구조: 증명 SCHEMA 줄 = gb_relax_parent_proofs.REDACTION_SCHEMA · BOUND 꼴 = 그 모듈의 BOUND_RE" bash -c '
  s=$(sed -nE "s/^REDACTION_SCHEMA = \"(.*)\"$/\1/p" "$2"); [ -n "$s" ] && grep -qF "printf '"'"'SCHEMA=$s\nJOB=%s %s\n'"'"'" <<< "$1" &&
  grep -qF "printf '"'"'BOUND %s OUT_SHA256 %s raw=%s red=%s\n'"'"'" <<< "$1"' _ "$BLOCK0" "$REPO/tools/wad/gb_relax_parent_proofs.py"
chk "구조: ~/work/wt_gbsep 을 git 으로 안 건드린다 (말로만 나온다 · 명령 하나 (&& · || · ; · | 사이) 안에 git 과 wt_gbsep 이 같이 없다)" bash -c '! grep -E "git[^#&|;]*wt_gbsep" <<< "$1" >/dev/null' _ "$BLOCK0"
chk "구조: 블록 · 문서에 홈 경로 · IPv4 · 계정 꼴 없음" bash -c '! grep -nE "/home/[a-z]|/Users/|([0-9]{1,3}\.){3}[0-9]{1,3}|@[0-9]{1,3}\.|ssh " "$1" >/dev/null' _ "$DOC"

# ── 12-16 리뷰 GL 구조 ──
rd_src() { sed -n "/<<'PY' &&\$/,/^PY\$/p" <<< "$1" | sed '1d;$d'; }
py36() {  # 표준입력 python 글이 python 3.6 문법으로 읽히고 f-문자열이 없나 (ibb 의 python3 판을 모른다 · 7 월 conda)
  python3 -I -c '
import ast, io, re, sys, tokenize
s = sys.stdin.read()
ast.parse(s, feature_version=(3, 6))
fs = getattr(tokenize, "FSTRING_START", -1)
bad = [t for t in tokenize.generate_tokens(io.StringIO(s).readline)
       if t.type == fs or (t.type == tokenize.STRING and "f" in re.match(r"[A-Za-z]*", t.string).group(0).lower())]
sys.exit(1 if bad else 0)' 2>/dev/null; }
rd_ok() { local s; s=$(rd_src "$BLOCK0"); [ "$(wc -l <<< "$s")" -gt 50 ] && py36 <<< "$s" \
  && ! py36 <<< "$s"$'\n''z = f"{1}"' && ! py36 <<< "$s"$'\n''if (y := 1): pass'; }
py_calls_ok() { local b=${BLOCK0//'command -v python3 >/dev/null'/}; b=${b//'python3 중'/}; b=${b//'python3 -I "$TMP/rd.py" '/}; b=${b//"| python3 -I -c '%s'"/}   # 12-21 GT — 서식 목록 '보는 법' 글 (ibb 에서 사람이 돌림 · 블록이 부르지 않음)
  ! grep -q python3 <<< "$b" && [ "$(grep -o 'python3 -I "$TMP/rd.py" [a-z]*' <<< "$BLOCK0" | awk '{print $4}' | tr '\n' ' ')" = "redact pp ppid one proof check fmt same final " ]; }
jd_reads_ok() { [ "$(grep -o '"\$JD[^"]*"' <<< "$BLOCK0" | LC_ALL=C sort | uniq -c | awk '{print $1 $2}' | tr '\n' ' ')" = '6"$JD" 3"$JD/pseudo_local" ' ] \
  && [ "$(grep -o '\$JD' <<< "$BLOCK0" | wc -l)" = 9 ]; }
commit_id_ok() { [ "$(grep -c ' commit -q' <<< "$BLOCK0")" = 1 ] && grep -qF 'env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" -c user.name=ibb -c user.email=ibb@localhost -c author.name=ibb -c author.email=ibb@localhost -c committer.name=ibb -c committer.email=ibb@localhost commit -q' <<< "$BLOCK0" \
  && grep -qF '= "ibb <ibb@localhost> ibb <ibb@localhost>" ] ||' <<< "$BLOCK0"; }
no_rm_w_ok() { ! sed '$d' <<< "$BLOCK0" | grep -qE 'worktree remove|rm -rf? +"?\$W' && grep -qF '{ [ ! -e "$W" ] && [ ! -L "$W" ] ||' <<< "$BLOCK0"; }
chk "구조 (R3): 내장 python (rd.py) = python 3.6 문법 · f-문자열 없음 (자기 음성: f-문자열 · := 를 붙이면 잡는다)" rd_ok
chk "구조 (R3): python3 은 'python3 -I \"\$TMP/rd.py\" <redact · pp · ppid · one · proof · check · fmt · same · final>' 로만 부른다 (현재 폴더 · 사용자 site 를 안 읽음)" py_calls_ok
chk "구조 (GT V4 · U1): 회수 블록 서브셸 머리 = IFS · set +f · shopt -u nocasematch nullglob failglob nocaseglob · GLOBIGNORE 풀기 (못 풀면 멈춤) · ③ 목록 = find -printf '%f\\0' (끝 코드) → sort -z → while read -d '' (for \$(…) 없음) → rd.py one" bash -c '
  grep -qF "{ ( IFS=\$'"'"' \t\n'"'"' && set +f && shopt -u nocasematch nullglob failglob nocaseglob && { unset GLOBIGNORE 2>/dev/null ||" <<< "$1" && ! grep -qE "for [a-z]+ in \\\$\(" <<< "$1" &&
  grep -qF -- "-printf '"'"'%f\0'"'"' ) > \"\$TMP/rl0\" && LC_ALL=C sort -z \"\$TMP/rl0\" > \"\$TMP/rl\" ||" <<< "$1" && grep -qF " && while IFS= read -r -d '"'"''"'"' r; do" <<< "$1" &&
  grep -qF "    done < \"\$TMP/rl\" \\" <<< "$1" && grep -qF " && python3 -I \"\$TMP/rd.py\" one \"\$S\" \"\$G\" \"\$TMP/rl\" \"\$TMP/bound\" \\" <<< "$1"' _ "$BLOCK0"
chk "구조 (GT): 로컬 회수 ref = refs/gbrlx/collect/<이름>_<번호> · ④ 에서 있으면 멈춤 · ⑥ 은 없을 때만 만듦 (update-ref 옛 값 빈칸) · ⑦ 내용 지문 = 'git ls-tree -r --full-tree <커밋> -- <회수 폴더>' 의 sha256 · 문서 '블록이 하는 일' 에 같은 명령" bash -c '
  grep -qF "CAP=52428800; CR=refs/gbrlx/collect/\${N}_\$J" <<< "$1" && grep -qF "{ ! git -C \"\$MAIN\" rev-parse --verify -q \"\$CR\" >/dev/null ||" <<< "$1" && [ "$(grep -o "update-ref \"\$CR\" \"\$NC\" \"\"" <<< "$1" | wc -l)" = 1 ] &&
  grep -qF "git -C \"\$MAIN\" ls-tree -r --full-tree \"\$NC\" -- \"\$DST\" > \"\$TMP/lt\" && [ -s \"\$TMP/lt\" ] && DG=\$(h64 \"\$TMP/lt\")" <<< "$1" && grep -qF "git ls-tree -r --full-tree <커밋> -- <회수 폴더> | sha256sum" "$2"' _ "$BLOCK0" "$DOC"
chk "구조 (R1): 잡 폴더 (\$JD) 를 읽는 곳 = 있나 · 목록 둘 · 스냅숏 복사 · pseudo_local 신원 (ppid · 가리기 전) · pseudo_local (정보) · 끝 대조 — 나머지는 다 스냅숏 · 가린 사본" jd_reads_ok
chk "구조 (R3): 커밋 한 번 = env -u GIT_AUTHOR_* · GIT_COMMITTER_* + -c user · author · committer = ibb · 그 뒤 작성자 · 커미터 확인" commit_id_ok
chk "구조 (R5): ~/work/wt_fetch 를 push 전에 지우지 않는다 (worktree remove · rm 은 마지막 줄 push 성공 뒤에만) · 있으면 멈춤" no_rm_w_ok
pin_ok() { ! grep -v '^ && echo "== ' <<< "$BLOCK0" | grep -q FETCH_HEAD && grep -qF '{ git -C "$MAIN" fetch -q origin "+refs/heads/$B:$FR"; FRC=$?; FS=$(git -C "$MAIN" rev-parse --verify -q "$FR^{commit}" 2>/dev/null); RS=' <<< "$BLOCK0" \
  && grep -qF '{ [ "$FRC" = 0 ] && [ -n "$FS" ] ||' <<< "$BLOCK0" && grep -qF '&& { [ -n "$FOK" ] ||' <<< "$BLOCK0" \
  && grep -qF ' && BASE=$FS && { git -C "$MAIN" update-ref -d "$FR" "$FS" ||' <<< "$BLOCK0" \
  && grep -qF 'worktree add -q --no-checkout --detach "$W" "$BASE" && git -C "$W" read-tree "$BASE"' <<< "$BLOCK0" && grep -qF 'python3 -I "$TMP/rd.py" final "$W" "$BASE" "$NC" "$DST" "$G" "$MSG"' <<< "$BLOCK0"; }
qev_ok() {  # 12-17 GP P1-1 — 확인한 빌드 판 (블록 QE_V) = 실행기 기본 PW 경로의 판 (qe-<판>-gpu) = 402147 실물 .out 머리 줄의 판 (판이 바뀌면 빨개진다)
  local v r f n=0
  v=$(sed -nE 's/^QE_V = b"([0-9.]+)".*/\1/p' <<< "$BLOCK0"); r=$(sed -nE 's#^PW=\$\{PW:-\$HOME/apps/qe-([0-9.]+)-gpu/bin/pw\.x\}$#\1#p' "$RUNNER")
  [ -n "$v" ] && [ "$v" = "$r" ] || return 1
  for f in "$REPO/$RAWP/gbrlx010_402147"/*.out; do grep -aqm1 "^     Program PWSCF v\.${v//./\\.} starts on " "$f" || return 1; n=$((n+1)); done
  [ "$n" -ge 2 ]; }
chk "구조 (GP P1-1): 확인한 빌드 판 QE_V = 실행기 기본 PW 경로의 판 (qe-<판>-gpu) = 402147 실물 .out 머리 줄의 판" qev_ok
chk "구조 (GM P2-a · P2-b · GP P2-2): FETCH_HEAD 를 안 쓴다 · 이 세션 전용 ref 로 받아 SHA 고정 · fetch 끝 코드 · 원격 가지 대조 (FOK) 뒤에만 BASE = 그 SHA · worktree = BASE · push 전 final 대조 (BASE · NC · 메시지)" pin_ok

for c in $CASES; do want "$c" && "$c"; done
echo "회수 블록 v2 시험 $ok/$((ok+bad))"
[ "$bad" = 0 ]
