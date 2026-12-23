#!/bin/bash
# watch_qe_chain_ibb.sh — ibb 의 QE 잡 맞춤 감시 ('서버매니저' ⑤ 화면): 사슬 (01_* → 02_* → 03_* : vc-relax/relax · scf · nscf) 이나 단일 scf (scf.in · 벤치).
#   watch -n 30 'bash ~/work/ibb_jobs/watch_qe_chain_ibb.sh 383558'
#   입계 이완 사슬 (tools/wad/run_gb_relax_ibb.sbatch): watch -n 30 'KIND="입계 이완" VERDICT=gates bash $HOME/work/ibb_jobs/watch_qe_chain_ibb.sh <JOBID>'
#   계산 폴더 = RUN (주면 그것) · 아니면 ~/ahj/runs/*_<JOBID> · ~/work/ibb_jobs/*_<JOBID>. 머리 = '══ <KIND (기본 QE 사슬)> · 잡 <JOBID> · <시각> ══'
#   재현 판정 기준 (결과 전에 정한 값 · 환경변수):
#     띠틈 사슬  GAP_REF eV · GAP_TOL eV · VOL_TOL % (기본 = LZO_gap 3.9345 · 0.005 · 0.1)
#     에너지     E_REF Ry · E_TOL Ry (기본 1e-7) — E_REF 를 주면 이쪽으로 판정 · WALL_REF s · MEM_REF GB 는 나란히 보이기만 (합격선 아님)
#     VERDICT=gates  단계마다 수렴만 센다 (카드 R1 꼴 = 실행기 run_gb_relax_ibb.sbatch 의 ok_out) · 값 · 나머지 게이트는 판독 도구로 · VERDICT=none 은 판정 안 함
# 보는 것: Slurm 상태 · 단계 표 · 이완 (BFGS 스텝 · SCF 수 · 에너지 · 힘 최대 (크기 · 성분 · eV/Å · 마지막 온전한 블록) 와 입력 forc_conv_thr 문턱 ·
#          압력 · σzz · 부피 (vc-relax 만)) · 쌍극자 (dipfield 입력만 · 마지막 Dipole · 장 보정) · scf (반복 · 정확도) · nscf (k 점) · R0 (r0_gate.txt)
#          · GPU 메모리 (장 수 · 지금 / 최대 — 장마다 · R0 문턱을 넘으면 ⚠) · 경고 (QE 오류 · 미수렴 · 최대 스텝 · JOB DONE 인데 bfgs 수렴 없음 · 메모리) · 끝나면 판정.
#   R0 탐침 (실행기 PROBE=1 · r0_gate RESULT=탐침 또는 r0_probe.txt): watch -n 30 'KIND="R0 탐침" bash $HOME/work/ibb_jobs/watch_qe_chain_ibb.sh <JOBID>'
#          단계 [대기|탐침|끝|멈춤] · 지금 단계의 어림 · 대칭 줄 · SCF 반복 수 · 경과 / PROBE_S (에너지 · 정확도 줄은 안 보인다) · 단계마다 R0 줄 ·
#          판정 = r0_probe.txt 끝 줄 (R0.txt 꼴) 대 문턱 (통과 → 그 줄을 R0.txt 에 · 넘음 → 다음 장 수 · 식없음 → 장 수를 다시 정한다).
# 못 하는 것: 계산이 옳은지는 판정하지 않는다 (정해 둔 기준과 대조만) · ETA 없음 · 0N_*.in · scf.in 밖의 입력은 못 본다
#            · 큐를 떠난 잡은 sacct 한 줄만 · 경고 문자열 목록에 없는 고장은 못 잡는다 · nscf 가 k 점 줄을 안 찍으면 0 으로 보인다
#            · 이완의 '끝' 은 BFGS 만 안다 (damp · fire 는 'bfgs converged' 를 안 찍어 미수렴으로 보인다) · 힘은 원자 줄 수 = 'number of atoms/cell' 인 블록만
#            · W 같은 판독값은 안 낸다 (gb_rigid_separation.py read --relax) · R0 줄은 실행기의 시작 전 어림이다 (실측은 GPU 줄).
#   단계 이름 = 두 자리 번호 NN_*.in (00–99) · 9 개 넘으면 한 줄로 센다 · VERDICT=none 이면 끝나도 판정하지 않는다 (값은 판독 도구로) · STOPPED.txt 를 보인다
#   bash watch_qe_chain_ibb.sh --selftest   # 가짜 출력으로 단계 · 판정 · 경고 길 확인 (음성 포함)
set +H

cutu() { cut -c1-"$1" | LC_ALL=C sed -E 's/([\xC0-\xDF]|[\xE0-\xEF][\x80-\xBF]?|[\xF0-\xF7][\x80-\xBF]{0,2})$//'; }   # 바이트로 자른 뒤 끝의 반쪽 UTF-8 글자를 뺀다 (cut -c 는 바이트)
calc_of() { local c; c=$(grep -aoE "calculation *= *'[a-z-]+'" "$1" 2>/dev/null | head -1 | grep -oE "'[a-z-]+'" | tr -d "'"); echo "${c:-scf}"; }   # 줄이 없으면 QE 기본값
last_scf_conv_ok() {  # $1 = 출력 · $2 = calculation · [$3 = expected_nat] — 모든 이온 단계 SCF 유한 에너지·수렴 문구·헤더 원자 수·입력 대조·전 주기 힘 블록·BFGS 스텝 상한·경계 좌표/카운터·후행 기록 검사 (FR/FU/FX/GA/GD/GG)
  local out_f="$1" calc_k="${2:-}" exp_nat="${3:-}" in_f="" exp_f=0 exp_nstep=0 in_meta=""
  case "$out_f" in
    *.out) in_f="${out_f%.out}.in" ;;
  esac
  if [ -n "$in_f" ] && [ -s "$in_f" ]; then
    in_meta=$(awk '
      BEGIN { nl = ""; nat_v = 0; nat_n = 0; tprn = 0; nstep_v = 0; nstep_n = 0; sq = sprintf("%c", 39) }
      {
        line = $0; s = ""; q = ""
        for (i = 1; i <= length(line); i++) {
          ch = substr(line, i, 1)
          if (q != "") { s = s ch; if (ch == q) q = "" }
          else if (ch == sq || ch == "\"") { q = ch; s = s ch }
          else if (ch == "!") break
          else s = s ch
        }
        gsub(/^[ \t]+|[ \t]+$/, "", s)
        if (s == "") next
        ls = tolower(s)
        if (ls ~ /^&[a-z_][a-z0-9_]*/) {
          sub(/^&/, "", ls); sub(/[^a-z0-9_].*$/, "", ls); nl = ls; next
        }
        if (s ~ /^\/([ \t]*$|[ \t])/) { nl = ""; next }
        if (ls ~ /^(atomic_species|atomic_positions|cell_parameters|k_points|constraints|occupations|atomic_forces)([ \t(]|$)/) { nl = ""; next }
        if (nl == "system") {
          t = ls
          while (match(t, /(^|[ \t,])nat[ \t]*=[ \t]*[0-9]+([ \t,]|$)/)) {
            tok = substr(t, RSTART, RLENGTH)
            sub(/^.*=[ \t]*/, "", tok); sub(/[ \t,].*$/, "", tok)
            nat_n++; nat_v = tok + 0
            t = substr(t, RSTART + RLENGTH)
          }
        } else if (nl == "control") {
          t = ls
          while (match(t, /(^|[ \t,])tprnfor[ \t]*=[ \t]*\.(true|false|t|f)\.([ \t,]|$)/)) {
            tok = substr(t, RSTART, RLENGTH)
            sub(/^.*=[ \t]*/, "", tok); sub(/[ \t,].*$/, "", tok)
            tprn = (tok == ".true." || tok == ".t.") ? 1 : 0
            t = substr(t, RSTART + RLENGTH)
          }
          t = ls
          while (match(t, /(^|[ \t,])nstep[ \t]*=[ \t]*[0-9]+([ \t,]|$)/)) {
            tok = substr(t, RSTART, RLENGTH)
            sub(/^.*=[ \t]*/, "", tok); sub(/[ \t,].*$/, "", tok)
            nstep_n++; nstep_v = tok + 0
            t = substr(t, RSTART + RLENGTH)
          }
        }
      }
      END {
        printf "%d %d %d\n", (nat_n == 1 && nat_v >= 1 ? nat_v : 0), tprn, (nstep_n == 1 && nstep_v >= 1 ? nstep_v : 0)
      }
    ' "$in_f")
    if [ -n "$in_meta" ]; then
      set -- $in_meta
      [ -z "$exp_nat" ] && [ "${1:-0}" -gt 0 ] && exp_nat="$1"
      [ "${2:-0}" = 1 ] && exp_f=1
      [ "${3:-0}" -gt 0 ] && exp_nstep="$3"
    fi
  fi
  case "$calc_k" in
    relax|vc-relax) exp_f=1 ;;
  esac
  awk -v calc="$calc_k" -v exp_nat="${exp_nat:-0}" -v exp_f="$exp_f" -v exp_nstep="$exp_nstep" '
    function parse3(rest, arr,    k) {
      for (k = 1; k <= 3; k++) {
        sub(/^[ \t]+/, "", rest)
        if (!match(rest, /^-?[0-9]+(\.[0-9]+)?/)) return 0
        arr[k] = substr(rest, RSTART, RLENGTH) + 0
        rest = substr(rest, RSTART + RLENGTH)
      }
      return (rest ~ /^[ \t]*$/)
    }
    function close_tau_blk() {
      if (!in_tau) return
      if (tau_cnt > 0 && nat > 0 && tau_cnt != nat) nat_bad = 1
      in_tau = 0; tau_cnt = 0
    }
    function close_pos_blk() {
      if (!in_pos_blk) return
      if (pos_cnt > 0 && nat > 0 && pos_cnt != nat) nat_bad = 1
      in_pos_blk = 0; pos_cnt = 0
    }
    function close_force_blk() {
      if (!in_f) return
      if (f_tot_in_blk != 1) f_bad = 1
      if (!f_atom_seen || f_last_idx < 1) f_bad = 1
      if (nat > 0 && f_last_idx != nat) f_bad = 1
      if (f_ref_nat == 0 && f_last_idx > 0) f_ref_nat = f_last_idx
      else if (f_ref_nat > 0 && f_last_idx != f_ref_nat) f_bad = 1
      if (f_contrib && f_tot_in_blk == 0) {
        if (!f_c_atom_seen || (nat > 0 && f_c_last_idx != nat) || (nat == 0 && f_c_last_idx != f_last_idx)) f_bad = 1
      }
      in_f = 0; f_contrib = 0; f_tot_in_blk = 0; f_atom_seen = 0; f_gap_after_atom = 0; f_last_idx = 0
      f_c_atom_seen = 0; f_c_gap = 0; f_c_last_idx = 0; f_sumsq = 0
    }
    BEGIN {
      ne=0; n_bad_e=0; n_hdr=0; n_f=0; n_conv_total=0; dup_conv=0
      bfgs_seen=0; bfgs_cyc=0; bfgs_steps=0; bfgs_bad=0; seen_post_bfgs=0; after_post_bfgs=0
      cnum_cnt=0; cnum_bad=0; pre_pos=0; post_fin_e=0; post_fin_f=0; post_fin_conv=0
      pos_since_e=0; cnum_since_e=0; missing_mid_pos=0; missing_mid_cnum=0
      in_f=0; f_contrib=0; f_tot_in_blk=0; f_atom_seen=0; f_gap_after_atom=0; f_last_idx=0
      f_c_atom_seen=0; f_c_gap=0; f_c_last_idx=0; f_bad=0; f_sumsq=0; f_ref_nat=0
      nat=0; nat_seen=0; nat_bad=0
      in_tau=0; tau_cnt=0; in_pos_blk=0; pos_cnt=0
      conv_before=0; last_e_conv=0; after_e_open=0; new_step_after_e=0; missing_prev=0
      in_fin=0; e_in_step=0; f_in_step=0; after_pos=0; missing_e=0
    }
    in_tau {
      if ($0 ~ /^[ \t]*[0-9]+[ \t]+[A-Za-z][A-Za-z]?[ \t]+tau\([ \t]*[0-9]+\)[ \t]*=/) { tau_cnt++; next }
      if ($0 ~ /^[ \t]*$/) { if (tau_cnt > 0) close_tau_blk(); next }
      close_tau_blk()
    }
    in_pos_blk {
      if ($0 ~ /^[ \t]*[A-Z][a-z]?[ \t]+-?[0-9]+\.[0-9]+[ \t]+-?[0-9]+\.[0-9]+[ \t]+-?[0-9]+\.[0-9]+[ \t]*$/) { pos_cnt++; next }
      if ($0 ~ /^[ \t]*$/ && pos_cnt == 0) next
      close_pos_blk()
    }
    /^[ \t]*site n\.[ \t]+atom[ \t]+positions[ \t]*\(/ {
      close_tau_blk()
      in_tau = 1; tau_cnt = 0
      next
    }
    /^[ \t]*number of atoms\/cell[ \t]*=/ {
      nat_seen++
      if (nat_seen > 1) { nat_bad = 1; next }
      if (match($0, /^[ \t]*number of atoms\/cell[ \t]*=[ \t]*[0-9]+[ \t]*$/)) {
        nv = $0
        sub(/^.*=[ \t]*/, "", nv)
        sub(/[ \t]*$/, "", nv)
        nv = nv + 0
        if (nv < 1) nat_bad = 1
        else if (nat > 0 && nat != nv) nat_bad = 1
        else nat = nv
      } else {
        nat_bad = 1
      }
      next
    }
    /Begin final coordinates/ {
      close_force_blk()
      in_fin=1
      if (after_pos && !e_in_step) missing_e = 1
      if (pos_since_e > 0 || cnum_since_e > 0) missing_e = 1
      next
    }
    in_fin {
      if ($0 ~ /^[ \t]*ATOMIC_POSITIONS/) {
        close_pos_blk()
        in_pos_blk = 1; pos_cnt = 0
        next
      }
      if (calc == "relax") {
        if ($0 ~ /^[ \t]*![ \t]+total energy[ \t]*=/) post_fin_e++
        else if ($0 ~ /^[ \t]*Self-consistent Calculation([ \t]|$)/) post_fin_e++
        else if ($0 ~ /^[ \t]*Forces acting on atoms/) post_fin_f++
        else if ($0 ~ /^[ \t]*atom[ \t]+[0-9]+[ \t]+type[ \t]+[0-9]+[ \t]+force[ \t]*=/) post_fin_f++
        else if ($0 ~ /^[ \t]*Total force[ \t]*=/) post_fin_f++
        else if ($0 ~ /^[ \t]*The[ \t]+.*[ \t]+to[ \t]+forces[ \t]*$/) post_fin_f++
        else if ($0 ~ /convergence has been achieved/) post_fin_conv++
        else if (tolower($0) ~ /bfgs[ \t]+(converged|failed)/) bfgs_bad = 1
      }
      next
    }
    tolower($0) ~ /bfgs[ \t]+failed/ {
      close_force_blk()
      bfgs_bad = 1
      next
    }
    tolower($0) ~ /bfgs[ \t]+converged/ {
      close_force_blk()
      bfgs_seen++
      if (match($0, /bfgs converged in[ \t]+[0-9]+[ \t]+scf cycles and[ \t]+[0-9]+[ \t]+bfgs steps/)) {
        s = substr($0, RSTART, RLENGTH)
        sc = s
        sub(/^bfgs converged in[ \t]+/, "", sc)
        sub(/[ \t]+scf cycles.*/, "", sc)
        bs = s
        sub(/^.*scf cycles and[ \t]+/, "", bs)
        sub(/[ \t]+bfgs steps.*$/, "", bs)
        bc = sc + 0
        bsv = bs + 0
        if (bc < 1 || bsv < 0 || bsv > bc || (exp_nstep > 0 && bsv > exp_nstep)) bfgs_bad = 1
        else { bfgs_cyc = bc; bfgs_steps = bsv }
      } else {
        bfgs_bad = 1
      }
      if (after_pos && !e_in_step) missing_e = 1
      if (pos_since_e > 0 || cnum_since_e > 0) missing_e = 1
      seen_post_bfgs = 1
      after_e_open = 0
      conv_before = 0
      next
    }
    /^[ \t]*![ \t]+total energy[ \t]*=/ {
      close_force_blk()
      if (seen_post_bfgs) after_post_bfgs = 1
      if ($0 !~ /^[ \t]*![ \t]+total energy[ \t]+=[ \t]*-?[0-9]+(\.[0-9]+)?[ \t]+Ry([ \t]*$|[ \t])/) { n_bad_e++; next }
      if (ne > 0 && last_e_conv == 0) missing_prev = 1
      if (ne > 0 && (calc == "relax" || calc == "vc-relax")) {
        if (pos_since_e != 1) missing_mid_pos = 1
        if (cnum_since_e != 1) missing_mid_cnum = 1
      }
      ne++
      e_in_step = 1
      f_in_step = 0
      after_pos = 0
      pos_since_e = 0
      cnum_since_e = 0
      new_step_after_e = 0
      last_e_conv = (conv_before == 1 ? 1 : 0)
      if (conv_before > 1) dup_conv = 1
      conv_before = 0
      after_e_open = 1
      next
    }
    /convergence has been achieved/ {
      if (seen_post_bfgs) after_post_bfgs = 1
      n_conv_total++
      if (after_e_open) {
        if (last_e_conv != 0) dup_conv = 1
        last_e_conv = 1
        after_e_open = 0
      } else {
        conv_before++
        if (conv_before > 1) dup_conv = 1
      }
      next
    }
    /^[ \t]*Self-consistent Calculation([ \t]|$)/ {
      close_force_blk()
      if (seen_post_bfgs) after_post_bfgs = 1
      if (n_hdr > 0 && !after_pos && !e_in_step) missing_e = 1
      n_hdr++
      e_in_step = 0
      f_in_step = 0
      after_pos = 0
      after_e_open = 0
      conv_before = 0
      if (ne > 0) new_step_after_e = 1
      next
    }
    /^[ \t]*Forces acting on atoms/ {
      close_force_blk()
      if (seen_post_bfgs) after_post_bfgs = 1
      n_f++
      if (!e_in_step || f_in_step) missing_e = 1
      f_in_step = 1
      in_f = 1; f_contrib = 0; f_tot_in_blk = 0; f_atom_seen = 0; f_gap_after_atom = 0; f_last_idx = 0
      f_c_atom_seen = 0; f_c_gap = 0; f_c_last_idx = 0; f_sumsq = 0
      after_e_open = 0
      conv_before = 0
      next
    }
    /^[ \t]*number of scf cycles[ \t]*=/ {
      close_force_blk()
      if (!e_in_step) missing_e = 1
      cnum_since_e++
      if (cnum_since_e > 1) missing_mid_cnum = 1
      if (match($0, /^[ \t]*number of scf cycles[ \t]*=[ \t]*[0-9]+[ \t]*$/)) {
        v = $0
        sub(/^.*=[ \t]*/, "", v)
        sub(/[ \t]*$/, "", v)
        cnum_cnt++
        if ((v + 0) != cnum_cnt) cnum_bad = 1
      } else {
        cnum_bad = 1
      }
      after_e_open = 0
      conv_before = 0
      next
    }
    /^[ \t]*(ATOMIC_POSITIONS|BFGS Geometry Optimization|Total force[ \t]*=|Computing stress)/ {
      after_e_open = 0
      conv_before = 0
      if ($0 ~ /^[ \t]*Total force[ \t]*=/) {
        if (!in_f) { f_bad = 1; next }
        if (f_contrib) {
          if (!f_c_atom_seen || (nat > 0 && f_c_last_idx != nat) || (nat == 0 && f_c_last_idx != f_last_idx)) f_bad = 1
        }
        if (!f_atom_seen || f_last_idx < 1 || (nat > 0 && f_last_idx != nat)) f_bad = 1
        f_tot_in_blk++
        if (f_tot_in_blk > 1) {
          f_bad = 1
        } else {
          ts = $0
          sub(/^[ \t]*Total force[ \t]*=[ \t]*/, "", ts)
          if (!match(ts, /^[0-9]+(\.[0-9]+)?([eEdD][+-]?[0-9]+)?([ \t]|$)/)) {
            f_bad = 1
          } else {
            tvs = substr(ts, RSTART, RLENGTH)
            sub(/[ \t]+$/, "", tvs)
            gsub(/[dD]/, "e", tvs)
            tv = tvs + 0
            if (f_last_idx >= 1) {
              fnorm = sqrt(f_sumsq)
              ftol = 5e-7 + 5e-9 * sqrt(3 * f_last_idx) + 1e-12
              fdiff = fnorm - tv; if (fdiff < 0) fdiff = -fdiff
              if (fdiff > ftol) f_bad = 1
            }
          }
        }
        next
      }
      if ($0 ~ /^[ \t]*(Computing stress|BFGS Geometry Optimization)/) {
        if (in_f && f_tot_in_blk == 0) {
          if (f_contrib && f_c_atom_seen) f_c_gap = 1
          else if (!f_contrib && f_atom_seen) f_gap_after_atom = 1
        }
        next
      }
      close_force_blk()
      if ($0 ~ /^[ \t]*ATOMIC_POSITIONS/) {
        close_pos_blk()
        in_pos_blk = 1; pos_cnt = 0
        pre_pos++
        pos_since_e++
        if (pos_since_e > 1) missing_mid_pos = 1
        if (!e_in_step) missing_e = 1
        if (ne > 0) new_step_after_e = 1
        e_in_step = 0
        f_in_step = 0
        after_pos = 1
      }
      next
    }
    /^[ \t]*The[ \t]+.*[ \t]+to[ \t]+forces[ \t]*$/ {
      if (!in_f) { f_bad = 1; next }
      if (f_contrib) {
        if (!f_c_atom_seen || (nat > 0 && f_c_last_idx != nat) || (nat == 0 && f_c_last_idx != f_last_idx)) f_bad = 1
      }
      if (f_tot_in_blk > 0 || !f_atom_seen || f_last_idx < 1 || (nat > 0 && f_last_idx != nat)) f_bad = 1
      f_contrib = 1
      f_c_atom_seen = 0; f_c_gap = 0; f_c_last_idx = 0
      next
    }
    /^[ \t]*atom[ \t]+[0-9]+[ \t]+type[ \t]+[0-9]+[ \t]+force[ \t]*=/ {
      if (!in_f || f_tot_in_blk > 0) { f_bad = 1; next }
      frest = $0
      sub(/^.*force[ \t]*=/, "", frest)
      if (!parse3(frest, fv)) { f_bad = 1; next }
      aidx = $2 + 0
      if (f_contrib) {
        if (f_c_gap) f_bad = 1
        f_c_last_idx++
        if (aidx != f_c_last_idx || aidx > f_last_idx || (nat > 0 && f_c_last_idx > nat)) f_bad = 1
        f_c_atom_seen = 1
      } else {
        if (f_gap_after_atom) f_bad = 1
        f_last_idx++
        if (aidx != f_last_idx || (nat > 0 && f_last_idx > nat)) f_bad = 1
        f_sumsq += fv[1] * fv[1] + fv[2] * fv[2] + fv[3] * fv[3]
        f_atom_seen = 1
      }
      next
    }
    in_f && f_tot_in_blk == 0 {
      if (f_contrib) {
        if (f_c_atom_seen) f_c_gap = 1
      } else {
        if (f_atom_seen) f_gap_after_atom = 1
      }
    }
    END {
      close_tau_blk()
      close_pos_blk()
      close_force_blk()
      if (ne == 0 || n_bad_e > 0 || missing_e || new_step_after_e || missing_prev || dup_conv || after_post_bfgs || cnum_bad || f_bad) exit 1
      if (nat_bad || nat < 1) exit 1
      if (exp_nat > 0 && nat != exp_nat) exit 1
      if (n_conv_total != ne) exit 1
      if (n_hdr > 0 && n_hdr != ne) exit 1
      if ((exp_f == 1 || n_f > 0) && n_f != ne) exit 1
      if (calc == "relax" || calc == "vc-relax") {
        if (bfgs_seen != 1 || bfgs_bad || bfgs_cyc < 1 || ne != bfgs_cyc) exit 1
        if (pre_pos != ne - 1 || missing_mid_pos) exit 1
        if (cnum_cnt != ne - 1 || missing_mid_cnum) exit 1
        if (calc == "relax" && (post_fin_e > 0 || post_fin_f > 0 || post_fin_conv > 0)) exit 1
      } else {
        if (bfgs_bad || (bfgs_cyc > 0 && ne != bfgs_cyc)) exit 1
      }
      exit !(last_e_conv == 1)
    }
  ' "$out_f"
}
ok_out() {  # $1 출력 · $2 calculation — 실행기 run_gb_relax_ibb.sbatch 의 ok_out 과 같은 규칙 (카드 R1 꼴)
  [ -s "$1" ] && grep -aq "JOB DONE" "$1" && ! grep -aq "convergence NOT achieved" "$1" && grep -aq "convergence has been achieved" "$1" || return 1
  last_scf_conv_ok "$1" "$2" "${3:-}" || return 1
  case $2 in relax|vc-relax) grep -aq "bfgs converged" "$1" && ! grep -aq "maximum number of steps has been reached" "$1" || return 1;; esac
  return 0
}
receipt_ok() {  # $1 단계 이름 · $2 입력 파일 — 6키 유일 영수증 (STEP · RC=0 · IN/OUT/PP/RUNTIME_SHA256) 현재 파일 대조 (FL P2-8)
  local n=$1 f=$2 rp="$1.receipt" r_st r_rc r_in r_pp r_out r_rt cur_in cur_out cur_pp k
  [ -s "$rp" ] || return 1
  [ "$(grep -c '[^[:space:]]' "$rp")" = 6 ] || return 1
  for k in STEP RC IN_SHA256 PP_SHA256 OUT_SHA256 RUNTIME_SHA256; do
    [ "$(grep -c "^$k=" "$rp")" = 1 ] || return 1
  done
  r_st=$(sed -n 's/^STEP=//p' "$rp" | head -1)
  r_rc=$(sed -n 's/^RC=//p' "$rp" | head -1)
  r_in=$(sed -n 's/^IN_SHA256=//p' "$rp" | head -1)
  r_pp=$(sed -n 's/^PP_SHA256=//p' "$rp" | head -1)
  r_out=$(sed -n 's/^OUT_SHA256=//p' "$rp" | head -1)
  r_rt=$(sed -n 's/^RUNTIME_SHA256=//p' "$rp" | head -1)
  cur_in=$(sha256sum "$f" | awk '{print $1}')
  cur_out=$(sha256sum "$n.out" | awk '{print $1}')
  printf '%s' "$r_pp" | grep -qxE '[0-9a-f]{64}' || return 1
  printf '%s' "$r_rt" | grep -qxE '[0-9a-f]{64}' || return 1
  if [ -s PSEUDO_SHA256 ]; then
    cur_pp=$(sha256sum PSEUDO_SHA256 | awk '{print $1}')
    [ "$r_pp" = "$cur_pp" ] || return 1
  elif [ -s SHA256SUMS ]; then
    return 1
  fi
  [ "$r_st" = "$n" ] && [ "$r_rc" = "0" ] && [ "$r_in" = "$cur_in" ] && [ "$r_out" = "$cur_out" ]
}
relax_bad() {  # $1 출력 · $2 calculation — 이완이 끝났는데 BFGS 수렴이 아니다 (최대 스텝 · JOB DONE 인데 'bfgs converged' 없음)
  case $2 in relax|vc-relax) ;; *) return 1;; esac
  grep -aq "maximum number of steps has been reached" "$1" && return 0
  grep -aq "JOB DONE" "$1" && ! grep -aq "bfgs converged" "$1"
}
force_max() {  # 마지막 온전한 힘 블록 (원자 줄 수 = 'number of atoms/cell' · 뒤에 Total force · 성분 기여 블록은 뺀다) → '<크기 최대> · <성분 최대>' eV/Å
  awk 'function ab(x) { return x < 0 ? -x : x }
    /number of atoms\/cell/ { nat = $NF }
    /Forces acting on atoms/ { inb = 1; st = 0; k = 0; mn = 0; mc = 0; next }
    inb == 1 { if ($0 ~ /atom +[0-9]+ +type +[0-9]+ +force += +/) { fx = $(NF-2); fy = $(NF-1); fz = $NF; n2 = sqrt(fx*fx + fy*fy + fz*fz); if (n2 > mn) mn = n2
                 if (ab(fx) > mc) mc = ab(fx); if (ab(fy) > mc) mc = ab(fy); if (ab(fz) > mc) mc = ab(fz); st = 1; k++; next }
               else if (st || $0 ~ /[^ \t]/) inb = 2 }
    /Total force/ { if (inb && k > 0 && (nat == "" || k == nat + 0)) { N = mn; C = mc; have = 1 }; inb = 0 }
    END { if (have) printf "%.4f · %.4f", N * 25.71104309541616, C * 25.71104309541616 }' "$1"
}
forc_thr() {  # 입력의 forc_conv_thr (Ry/Bohr · 없으면 QE 기본 1.0d-3) → eV/Å (QE 는 성분마다 이 값과 견준다)
  local x; x=$(grep -aoiE "forc_conv_thr *= *[0-9.]+([dDeE][-+]?[0-9]+)?" "$1" 2>/dev/null | head -1 | sed -E 's/.*= *//')
  awk -v x="${x:-1.0d-3}" 'BEGIN { gsub(/[dD]/, "e", x); printf "%.4f", x * 25.71104309541616 }'
}
stress_last() {  # 마지막 stress 블록 → 'P <p> kbar · σzz <zz> kbar' (아래 세 줄이 6 칸이 아니면 σzz —)
  awk '/total +stress/ { s = NR; p = $NF; z = ""; good = 1; next }
       s && NR <= s + 3 { if (NF != 6) good = 0; if (NR == s + 3) z = $6 }
       END { if (s) printf "P %s kbar · σzz %s", p, (good && z != "") ? z " kbar" : "—" }' "$1"
}
probe_view() {  # 탐침 잡 (실행기 PROBE=1 · r0_gate RESULT=탐침) — 단계 · 어림 · 대칭 줄 · SCF 반복 수만 · 에너지 · 정확도 줄은 안 보인다 (결과 전 · 탐침은 메모리만)
  local alive=$1 f n m line="" cur="" ntot=0 nd=0 ps t0 el est sym it
  for f in $(ls [0-9][0-9]_*.in 2>/dev/null); do
    n=${f%.in}; ntot=$((ntot+1))
    if grep -q "^STEP=$n " r0_probe.txt 2>/dev/null; then m="끝"; nd=$((nd+1))
    elif [ -s "$n.out" ]; then cur=$n; if [ "$alive" = 1 ]; then m="탐침"; else m="멈춤"; fi
    else m="대기"; fi
    line="$line  $n[$m]"
  done
  if [ $ntot -gt 8 ]; then echo "단계   탐침 $ntot 개 · 끝 $nd · 지금 ${cur:--}"; else echo "단계 $line"; fi
  [ -n "$cur" ] || return 0
  ps=$(sed -nE "s/.*탐침 시작 $cur \(gpumem 줄 [0-9]+ · ([0-9]+) 초\).*/\1/p" chain.log 2>/dev/null | tail -1)
  t0=$(sed -nE "s/^\[([0-9-]+ [0-9:]+)\] 탐침 시작 $cur .*/\1/p" chain.log 2>/dev/null | tail -1)
  el=""; [ -n "$t0" ] && el=$(( $(date +%s) - $(date -d "$t0" +%s 2>/dev/null || date +%s) ))
  est=$(grep -a "Estimated max dynamical RAM per process" "$cur.out" | tail -1 | awk '{print $(NF-1), $NF}')
  sym=$(grep -aE "Sym\. Ops\.|No symmetry found" "$cur.out" | head -1 | sed -E 's/^ +//; s/ +/ /g')
  it=$(grep -ac "iteration #" "$cur.out")
  echo "탐침   $cur · 경과 ${el:-—} / ${ps:-—} 초 · 어림 ${est:-—} (장마다) · SCF 반복 $it · 대칭 ${sym:-—} (에너지는 안 본다)"
}

main() {
  local J=$1 q alive R f n m line="" cur="" o calc
  GAP_REF=${GAP_REF:-3.9345}; GAP_TOL=${GAP_TOL:-0.005}; VOL_TOL=${VOL_TOL:-0.1}
  echo "══ ${KIND:-QE 사슬} · 잡 $J · $(date '+%m-%d %H:%M:%S') ══"
  q=$(squeue -j "$J" -h -o "%j %T · 경과 %M / 한도 %l · %R" 2>/dev/null)
  if [ -n "$q" ]; then echo "Slurm  $q"
  else echo "Slurm  큐에 없음 · sacct: $(sacct -j "$J" -X -n -o State,Elapsed,ExitCode 2>/dev/null | head -1 | xargs)"; fi
  case $q in *RUNNING*) alive=1;; *) alive=0;; esac
  R=${RUN:-$(ls -d "$HOME"/ahj/runs/*_"$J" "$HOME"/work/ibb_jobs/*_"$J" 2>/dev/null | head -1)}
  [ -d "$R" ] || { echo "폴더   아직 없음 — 잡이 시작하면 생긴다"; return 0; }
  case $R in "$HOME"/*) echo "폴더   ~${R#$HOME}";; *) echo "폴더   $R";; esac
  cd "$R" || return 0
  local ntot=0 nd=0 nw=0 nbad=0 run_n="" bad_n="" nobfgs="" probe=0
  { [ -e r0_probe.txt ] || grep -q "RESULT=탐침" r0_gate.txt 2>/dev/null; } && probe=1
  if [ $probe = 1 ]; then probe_view "$alive"; else   # 탐침이 아닌 사슬 — 단계 표 · 지금 단계 자세히 (아래 fi 까지)
  for f in $(ls [0-9][0-9]_*.in scf.in 2>/dev/null); do
    n=${f%.in}; ntot=$((ntot+1))
    if [ ! -s "$n.out" ]; then m="대기"; nw=$((nw+1))
    elif grep -aq "convergence NOT achieved" "$n.out"; then m="미수렴"; nbad=$((nbad+1)); bad_n=$n; cur=$n   # QE 는 미수렴에도 JOB DONE 을 찍는다
    elif relax_bad "$n.out" "$(calc_of "$f")"; then m="미수렴"; nbad=$((nbad+1)); bad_n=$n; cur=$n; nobfgs="$nobfgs $n"   # 이완은 JOB DONE 만으로 끝이 아니다
    elif grep -aq "JOB DONE" "$n.out"; then m="끝"; nd=$((nd+1))
    elif [ $alive = 1 ]; then m="진행"; cur=$n; run_n=$n
    else m="멈춤"; cur=$n; nbad=$((nbad+1)); bad_n=$n; fi
    line="$line  $n[$m]"
  done
  if [ $ntot -gt 8 ]; then echo "단계   $ntot 개 · 끝 $nd · 진행 ${run_n:--} · 대기 $nw · 멈춤/미수렴 $nbad${bad_n:+ ($bad_n)}"   # 긴 사슬은 한 줄로 센다 (watch 폭)
  else echo "단계 $line"; fi
  if [ -n "$cur" ]; then
    o=$cur.out
    calc=$(calc_of "$cur.in")
    case $calc in
      vc-relax|relax)
        local fm ps v=""
        fm=$(force_max "$o"); ps=$(stress_last "$o")
        [ "$calc" = vc-relax ] && v=" · V $(grep -a 'new unit-cell volume' "$o" | tail -1 | sed -E 's/.*\( *([0-9.]+) Ang.*/\1/') Å³"
        local bs e1; bs=$(grep -a 'number of bfgs steps' "$o" | tail -1 | awk '{print $NF}'); e1=$(grep -a '^!' "$o" | tail -1 | awk '{print $(NF-1)}')
        echo "이완   $calc · BFGS ${bs:-—} 스텝 · SCF $(grep -ac '^!' "$o") 번 · E ${e1:-—} Ry"
        echo "       힘 최대 ${fm:-— · —} eV/Å (크기 · 성분 · 문턱 성분 $(forc_thr "$cur.in")) · Total force $(grep -a 'Total force' "$o" | tail -1 | awk '{print $4}') · ${ps:-P —}$v · 정확도 $(grep -a 'estimated scf accuracy' "$o" | tail -1 | awk '{print $(NF-1)}')"
        if grep -aqiE "dipfield *= *\.true\." "$cur.in"; then
          echo "쌍극자 Dipole $(grep -aE '^ +Dipole +-?[0-9]' "$o" | tail -1 | awk '{print $2 " Ry au · " $5 " Debye"}') · 장 보정 $(grep -a 'electric field correction' "$o" | tail -1 | awk '{print $(NF-1)}') Ry (마지막 · dipfield)"
        fi
        if grep -aq "bfgs converged" "$o"; then
          if [ "$calc" = vc-relax ]; then echo "       ✅ bfgs converged — 마지막 scf 중"
          else echo "       ✅ $(grep -a 'bfgs converged' "$o" | tail -1 | sed -E 's/^ +//')"; fi
        fi;;
      scf)
        echo "scf    반복 $(grep -ac 'iteration #' "$o") · 정확도 $(grep -a 'estimated scf accuracy' "$o" | tail -1 | awk '{print $(NF-1)}') Ry";;
      nscf)
        echo "nscf   k 점 $(grep -ac 'Computing kpt #' "$o") / $(grep -a 'number of k points=' "$o" | head -1 | awk '{print $5}')";;
      *) echo "계산   ${calc:-?} · 줄 $(wc -l < "$o")";;
    esac
  fi
  fi   # 탐침이 아닌 사슬 끝
  local r0lim=""
  if [ -s r0_gate.txt ]; then
    r0lim=$(sed -nE 's/.*LIMIT_GB=([0-9]+(\.[0-9]+)?).*/\1/p' r0_gate.txt | head -1)
    if [ $probe = 1 ]; then
      echo "R0     탐침 모드 — 문턱을 걸지 않고 단계마다 짧게 돈다 · 장마다 max(E_pw + 1.7, 실측 + 1.1) GB · 문턱 ${r0lim:-?} GB"
      [ -s r0_probe.txt ] && awk '/^STEP=/ { for (i = 1; i <= NF; i++) { j = index($i, "="); if (j) v[substr($i, 1, j - 1)] = substr($i, j + 1) }
          printf "R0     %s · E %s + 1.7 · 실측 %.1f + 1.1 → %s GB · %s · %s\n", v["STEP"], v["EST_GB"], v["SMI_MAX_MIB"] / 1024, v["R0_GB"], v["RESULT"], v["END"] }' r0_probe.txt
    else echo "R0     $(cut -d' ' -f1-4 r0_gate.txt) (실행기 · 시작 전 어림 · 힘 할당까지 · 장마다)"; fi
  fi
  if [ -s gpumem.csv ]; then
    local ng mx; ng=$(awk -F, '{print $1}' gpumem.csv | sort -u | wc -l)
    mx=$(sort -t, -k2 -n gpumem.csv | tail -1 | awk -F, '{print $2 + 0}')
    local now=""; [ -s done.txt ] || now=" · 지금 $(tail -n "$ng" gpumem.csv | sort -t, -k2 -n | tail -1 | awk -F, '{printf "%.1f", $2/1024}') GB"   # 끝난 잡엔 '지금' 이 없다
    echo "GPU    ${ng} 장${now} · 최대 $(awk -v m="$mx" 'BEGIN{printf "%.1f", m/1024}') GB / 24 (장마다)${MEM_REF:+ · 기준 $MEM_REF GB}${r0lim:+ · R0 문턱 $r0lim GB}"
    [ -n "$r0lim" ] && awk -v m="$mx" -v l="$r0lim" 'BEGIN{exit !(m/1024 > l)}' &&
      echo "⚠ 경고 GPU 장마다 최대 $(awk -v m="$mx" 'BEGIN{printf "%.2f", m/1024}') GB > R0 문턱 $r0lim GB (정상으로 끝나면 기록만 · 아니면 판독의 R0 가 걸린다)"
  fi
  grep -aiE "Error in routine|convergence NOT achieved|maximum number of steps|cannot allocate|out of memory|CUDA error" [0-9][0-9]_*.out scf.out 2>/dev/null | head -3 | cutu 110 | sed 's/^/⚠ 경고 /'
  for n in $nobfgs; do grep -aq "maximum number of steps has been reached" "$n.out" || echo "⚠ 경고 $n: JOB DONE 인데 'bfgs converged' 없음 (이완 미수렴 · 카드 R1)"; done
  # 정상 종료에도 stderr 에 찍히는 줄은 거른다: IEEE 예외 알림 · NVHPC 의 'FORTRAN STOP' (코드 없는 것만)
  local BENIGN='IEEE|ieee_|floating-point|^ *FORTRAN STOP *$|^ *$'
  [ $probe = 1 ] && BENIGN="$BENIGN|signal 15|Forwarding signal|Terminated|mpirun noticed that|^-+$"   # 탐침은 끊는 게 정상 — 끊김 알림은 거른다
  for f in [0-9][0-9]_*.err scf.err; do [ -s "$f" ] && grep -avqE "$BENIGN" "$f" && echo "err    $f: $(grep -avE "$BENIGN" "$f" | tail -1 | cutu 90)"; done
  [ -s volume.txt ] && echo "부피   $(cat volume.txt)"
  [ -e STOPPED.txt ] && echo "⚠ 멈춤 $(head -1 STOPPED.txt | cutu 160)"
  local VERDICT="${VERDICT:-}"
  [ -z "$VERDICT" ] && [ -z "${E_REF:-}" ] && [ -s r0_gate.txt ] && VERDICT=gates
  if [ -s done.txt ]; then
    echo "끝     $(cat done.txt)"
    local g dv e w
    if [ $probe = 1 ]; then   # 탐침 판정 = 단계 기록과 끝 줄 (R0.txt 꼴) 대조 + 문턱 판정 — 0/N 통과 · 누락 단계 · NGPU 불일치 · 중복키 · 복수요약 · 비정상종료 통과 금지
      local sl per fngpu kp kt2 kover kbad badstep ngbad smax lim j exp_steps got_steps step_mismatch=0
      local p_drc="" p_bad_done=0 p_tf="" nsum=0 badline=0 last_nb="" p_man_steps=""
      if [ "$(grep -c '[^[:space:]]' done.txt)" = 1 ] && [ "$(grep -oE '(^|[[:space:]])RC=' done.txt | wc -l)" = 1 ]; then
        p_drc=$(awk 'NF > 0 { bad=0; rc=""; for (i=1; i<=NF; i++) { p=index($i, "="); if (p <= 1) { bad=1; break } k=substr($i,1,p-1); v=substr($i,p+1); if (k in seen || v == "") { bad=1; break } seen[k]=1; if (k == "RC") rc=v } if (!bad && rc ~ /^[0-9]+$/) print rc }' done.txt)
      fi
      for p_tf in *.tainted; do [ -e "$p_tf" ] && p_bad_done=1; done
      if [ "$p_drc" != "0" ] || [ -e STOPPED.txt ]; then p_bad_done=1; fi
      lim=${r0lim:-23}
      nsum=$(grep -ac '^NGPU=' r0_probe.txt 2>/dev/null)
      last_nb=$(grep -a '[^[:space:]]' r0_probe.txt 2>/dev/null | tail -1)
      sl=$(grep -a '^NGPU=' r0_probe.txt 2>/dev/null | tail -1)
      if [ "${nsum:-0}" -ne 1 ] || [ "$sl" != "$last_nb" ]; then badline=1; fi
      if awk 'NF > 0 && $0 !~ /^STEP=/ && $0 !~ /^NGPU=/ { found=1 } END { exit !found }' r0_probe.txt 2>/dev/null; then badline=1; fi
      fngpu=$(echo "$sl" | sed -nE 's/^NGPU=([0-9]+) .*/\1/p')
      per=$(echo "$sl" | sed -nE 's/^NGPU=[0-9]+ PER_CARD_GB=([^ ]+).*/\1/p')
      if [ -s SHA256SUMS ]; then
        exp_steps=$(awk '{print $2}' SHA256SUMS | grep -E '^[0-9][0-9]_.+\.in$' | sed 's/\.in$//' | sort | tr '\n' ' ')
      else
        exp_steps=$(ls [0-9][0-9]_*.in 2>/dev/null | sed 's/\.in$//' | sort | tr '\n' ' ')
      fi
      if [ -e manifest.json ]; then
        p_man_steps=$(python3 -c '
import json, sys
try:
    m = json.load(open("manifest.json", encoding="utf-8"))
    st = m.get("states")
    if not isinstance(m, dict) or not isinstance(st, list) or not st:
        sys.exit(2)
    tags = []
    for s in st:
        if not isinstance(s, dict) or not isinstance(s.get("tag"), str) or not s["tag"]:
            sys.exit(2)
        if s.get("run", "here") == "here":
            tags.append(s["tag"])
    if not tags:
        sys.exit(2)
    print(" ".join(sorted(tags)) + " ")
except Exception:
    sys.exit(2)
' 2>/dev/null) || step_mismatch=1
        [ "$p_man_steps" = "$exp_steps" ] || step_mismatch=1
      fi
      got_steps=$(awk '/^STEP=/ { sub(/^STEP=/, "", $1); print $1 }' r0_probe.txt 2>/dev/null | sort | tr '\n' ' ')
      [ -n "$exp_steps" ] && [ "$got_steps" = "$exp_steps" ] || step_mismatch=1
      read -r kp kt2 kover kbad badstep ngbad smax <<EOF
$(awk -v l="$lim" -v ng="$fngpu" '
  BEGIN { kp=0; kt=0; kover=0; kbad=0; bads=0; ngb=0; smax=-1 }
  /^STEP=/ {
    kt++
    split("", v); dupk = 0
    head = $0; sym_pos = index(head, " SYM=")
    if (sym_pos > 0) {
      if (index(substr(head, sym_pos + 5), " SYM=") > 0) dupk = 1
      head = substr(head, 1, sym_pos - 1)
    }
    ntok = split(head, tok, /[ \t]+/)
    for (i = 1; i <= ntok; i++) {
      j = index(tok[i], "=")
      if (j <= 1) { dupk = 1; break }
      kk = substr(tok[i], 1, j - 1)
      if (kk in v) { dupk = 1; break }
      v[kk] = substr(tok[i], j + 1)
    }
    if (dupk) { bads++; next }
    if (ng == "" || v["NGPU"] != ng) ngb++
    res = v["RESULT"]
    if (res == "멈춤" || res == "못읽음") { kbad++; next }
    if (res != "통과" && res != "넘음") { bads++; next }
    if (v["NGPU"] !~ /^[0-9]+$/ || v["ITER"] !~ /^[0-9]+$/ || v["SMI_MAX_MIB"] !~ /^[0-9]+(\.[0-9]+)?$/ || v["EST_GB"] !~ /^[0-9]+(\.[0-9]+)?$/ || v["R0_GB"] !~ /^[0-9]+(\.[0-9]+)?$/ || v["LIMIT_GB"] !~ /^[0-9]+(\.[0-9]+)?$/) { bads++; next }
    it = v["ITER"] + 0; smi = v["SMI_MAX_MIB"] + 0; est = v["EST_GB"] + 0; r0 = v["R0_GB"] + 0; lstep = v["LIMIT_GB"] + 0
    ldiff = lstep - l; if (ldiff < 0) ldiff = -ldiff
    if (v["ERR"] != "" || (v["END"] != "시간끝" && v["END"] != "스스로끝") || ldiff > 1e-6 || it < 1 || smi <= 0 || est <= 0 || r0 <= 0) { bads++; next }
    x = est + 1.7; y = smi / 1024 + 1.1; calc = (x > y ? x : y)
    diff = r0 - calc; if (diff < 0) diff = -diff
    if (diff > 0.005001) { bads++; next }
    want = (r0 <= l + 1e-9 ? "통과" : "넘음")
    if (res != want) { bads++; next }
    if (res == "통과") kp++
    else kover++
    if (r0 > smax) smax = r0
  }
  END { printf "%d %d %d %d %d %d %.2f\n", kp, kt, kover, kbad, bads, ngb, smax }
' r0_probe.txt 2>/dev/null)
EOF
      if [ "$p_bad_done" -ne 0 ]; then
        j="불일치/보류 (탐침 비정상 종료 done RC=${p_drc:-없음}$([ -e STOPPED.txt ] && echo ' · STOPPED.txt') — R0.txt 에 쓰지 않는다)"
      elif [ "$badline" -ne 0 ]; then
        j="불일치/보류 (r0_probe.txt 요약 줄(NGPU=) 중복/위치 오류 또는 비정상 줄 — R0.txt 에 쓰지 않는다)"
      elif [ -z "$per" ] || [ "$per" = none ]; then
        if [ "$step_mismatch" -eq 0 ] && [ "${ngbad:-0}" -eq 0 ] && [ "${kt2:-0}" -gt 0 ] && [ "${kbad:-0}" -eq 0 ] && [ "${badstep:-0}" -eq 0 ]; then
          j="불일치/보류 (모든 단계 수치인데 끝 줄 none — R0.txt 에 쓰지 않는다)"
        else
          j="식없음 (못읽음 · 멈춤 단계가 있다 — 장 수를 다시 정한다)"
        fi
      elif [ "$step_mismatch" -ne 0 ]; then
        j="불일치/보류 (기대 단계 집합과 STEP 기록 불일치 — R0.txt 에 쓰지 않는다)"
      elif [ -z "$fngpu" ] || [ "${ngbad:-0}" -gt 0 ]; then
        j="불일치/보류 (단계 NGPU 와 끝 줄 NGPU 불일치 — R0.txt 에 쓰지 않는다)"
      elif [ "${kt2:-0}" -eq 0 ] || [ "${kbad:-0}" -gt 0 ] || [ "${badstep:-0}" -gt 0 ]; then
        j="불일치/보류 (단계 기록 오류·누락 또는 표본/반복 0 — R0.txt 에 쓰지 않는다)"
      elif ! printf '%s\n' "$per" | grep -qxE '[0-9]+(\.[0-9]+)?' || ! awk -v p="$per" -v s="$smax" 'BEGIN { d = p - s; if (d < 0) d = -d; exit !(d <= 0.005001) }'; then
        j="불일치/보류 (끝 줄 ${per} ≠ 단계 최대 ${smax} — R0.txt 에 쓰지 않는다)"
      elif awk -v p="$per" -v l="$lim" 'BEGIN { exit !(p <= l) }'; then
        if [ "${kp:-0}" = "${kt2:-0}" ] && [ "${kover:-0}" -eq 0 ]; then
          j="통과 (문턱 ${lim} GB · 이 줄을 R0.txt 에)"
        else
          j="불일치/보류 (단계 통과 ${kp:-0}/${kt2:-0} 와 끝 줄 통과 모순 — R0.txt 에 쓰지 않는다)"
        fi
      else
        if [ "${kover:-0}" -gt 0 ]; then
          j="넘음 (문턱 ${lim} GB · 다음 장 수로 — 4 장에서도 넘으면 멈추고 묻는다)"
        else
          j="불일치/보류 (단계 넘음 0 인데 끝 줄 넘음 — R0.txt 에 쓰지 않는다)"
        fi
      fi
      echo "판정   탐침 통과 ${kp:-0}/${kt2:-0} 단계 · $(echo "$sl" | cut -d' ' -f1-2) → $j · 값 (에너지) 은 안 본다"
    elif [ "${VERDICT:-}" = none ]; then
      echo "판정   없음 — 이 사슬의 값은 판독 도구로 본다 (사용자가 판독을 부를 때)"
    elif [ "${VERDICT:-}" = gates ]; then
      local k=0 kt=0 badl="" nol="" rcpbad="" hold_why="" drc="" step_files="" ef="" tf=""
      if [ "$(grep -c '[^[:space:]]' done.txt)" = 1 ] && [ "$(grep -oE '(^|[[:space:]])RC=' done.txt | wc -l)" = 1 ]; then
        drc=$(awk 'NF > 0 { bad=0; rc=""; for (i=1; i<=NF; i++) { p=index($i, "="); if (p <= 1) { bad=1; break } k=substr($i,1,p-1); v=substr($i,p+1); if (k in seen || v == "") { bad=1; break } seen[k]=1; if (k == "RC") rc=v } if (!bad && rc ~ /^[0-9]+$/) print rc }' done.txt)
      fi
      [ -e STOPPED.txt ] && hold_why="${hold_why:+$hold_why · }STOPPED.txt"
      for tf in *.tainted; do
        [ -e "$tf" ] || continue
        hold_why="${hold_why:+$hold_why · }PP/입력 변조 이력:$tf"
      done
      [ "$drc" = "0" ] || hold_why="${hold_why:+$hold_why · }done RC=${drc:-없음}"
      if [ -e SHA256SUMS ] || [ -e r0_gate.txt ] || [ -e manifest.json ]; then
        if [ -s SHA256SUMS ]; then
          step_files=$(awk '{print $2}' SHA256SUMS | grep -E '^[0-9][0-9]_.+\.in$' | sort)
          [ -n "$step_files" ] || hold_why="${hold_why:+$hold_why · }SHA256SUMS 단계 없음"
          sha256sum -c --quiet SHA256SUMS >/dev/null 2>&1 || hold_why="${hold_why:+$hold_why · }SHA256SUMS 불일치/누락"
          [ ! -e manifest.json ] || awk '{print $2}' SHA256SUMS | grep -qxF manifest.json || hold_why="${hold_why:+$hold_why · }SHA256SUMS manifest.json 누락"
          [ ! -e R0.txt ] || awk '{print $2}' SHA256SUMS | grep -qxF R0.txt || hold_why="${hold_why:+$hold_why · }SHA256SUMS R0.txt 누락"
          for ef in [0-9][0-9]_*.in; do
            [ -e "$ef" ] || continue
            printf '%s\n' "$step_files" | grep -qxF "$ef" || hold_why="${hold_why:+$hold_why · }봉인 밖 입력:$ef"
          done
          if [ -e manifest.json ]; then
            local man_steps=""
            man_steps=$(python3 -c '
import json, sys
try:
    m = json.load(open("manifest.json", encoding="utf-8"))
    st = m.get("states")
    if not isinstance(m, dict) or not isinstance(st, list) or not st:
        sys.exit(2)
    tags = []
    for s in st:
        if not isinstance(s, dict) or not isinstance(s.get("tag"), str) or not s["tag"]:
            sys.exit(2)
        if s.get("run", "here") == "here":
            tags.append(s["tag"] + ".in")
    if not tags:
        sys.exit(2)
    print("\n".join(sorted(tags)))
except Exception:
    sys.exit(2)
' 2>/dev/null)
            if [ $? -ne 0 ] || [ -z "$man_steps" ]; then
              hold_why="${hold_why:+$hold_why · }manifest.json 해석 실패"
            elif [ "$man_steps" != "$step_files" ]; then
              hold_why="${hold_why:+$hold_why · }manifest 기대 단계 불일치"
            fi
          fi
        else
          hold_why="${hold_why:+$hold_why · }SHA256SUMS 없음/비어 있음"
          step_files=$(ls [0-9][0-9]_*.in scf.in 2>/dev/null | sort)
        fi
      else
        step_files=$(ls [0-9][0-9]_*.in scf.in 2>/dev/null | sort)
      fi
      for f in $step_files; do
        n=${f%.in}; kt=$((kt+1))
        if [ ! -s "$f" ]; then nol="$nol $n"; hold_why="${hold_why:+$hold_why · }입력 누락:$n"
        elif [ ! -s "$n.out" ]; then nol="$nol $n"
        elif ok_out "$n.out" "$(calc_of "$f")"; then k=$((k+1)); receipt_ok "$n" "$f" || rcpbad="$rcpbad $n"; else badl="$badl $n"; fi
      done
      [ "$kt" -gt 0 ] || hold_why="${hold_why:+$hold_why · }기대 단계 없음"
      [ -n "$rcpbad" ] && hold_why="${hold_why:+$hold_why · }영수증 누락/불일치:$rcpbad"
      if [ -n "$hold_why" ]; then
        echo "판정   단계 수렴 (카드 R1 꼴) $k/$kt${badl:+ ⚠ 걸림:$badl}${nol:+ · 안 돎:$nol} · ⚠ 보류/중단 ($hold_why)$([ -s r0_gate.txt ] && echo " · R0 $(sed -nE 's/.*RESULT=([^ ]+).*/\1/p' r0_gate.txt)") · 완주 판정 보류 (gb_rigid_separation.py read --relax)"
      else
        echo "판정   단계 수렴 (카드 R1 꼴) $k/$kt$([ "$k" = "$kt" ] && echo " ✅")${badl:+ ⚠ 걸림:$badl}${nol:+ · 안 돎:$nol}$([ -s r0_gate.txt ] && echo " · R0 $(sed -nE 's/.*RESULT=([^ ]+).*/\1/p' r0_gate.txt)") · 값 · 나머지 게이트는 판독 도구로 (gb_rigid_separation.py read --relax)"
      fi
    elif [ -e STOPPED.txt ] || [ "$(sed -nE 's/^RC=([0-9]+).*/\1/p' done.txt | head -1)" != "0" ]; then
      echo "판정   ⚠ 보류/중단 ($([ -e STOPPED.txt ] && echo "STOPPED.txt · ")done $(head -1 done.txt)) · 완주/재현 판정 보류"
    elif [ -n "${E_REF:-}" ]; then
      e=$(grep -ah '^!' [0-9][0-9]_*.out scf.out 2>/dev/null | tail -1 | awk '{print $(NF-1)}')
      w=$(sed -nE 's/.*WALL_S=([0-9]+).*/\1/p' done.txt)
      if [ -n "$e" ]; then
        awk -v e="$e" -v r="$E_REF" -v t="${E_TOL:-1e-7}" -v w="$w" -v wr="${WALL_REF:-}" 'BEGIN{d=e-r; a=(d<0?-d:d); s=(wr!="" && w>0) ? sprintf(" · 시간 %d s (기준 %d s · 빠르기 ×%.2f)", w, wr, wr/w) : ""; printf "판정   E %s Ry (기준 %s · 차 %+.1e)%s → %s\n", e, r, d, s, (a<=t) ? "재현 ✅" : "기준 넘음 ⚠ (원인 보고 · 실패 아님)"}'
      else echo "판정   — 에너지 줄이 없다 (RC 확인)"; fi
    else
      g=$(grep -a "highest occupied, lowest unoccupied" [0-9][0-9]_*.out 2>/dev/null | tail -1 | awk '{printf "%.4f", $NF-$(NF-1)}')
      dv=$(sed -nE 's/.*diff_percent=(-?[0-9.]+).*/\1/p' volume.txt 2>/dev/null)
      if [ -n "$g" ] && [ -n "$dv" ]; then
        awk -v g="$g" -v r="$GAP_REF" -v gt="$GAP_TOL" -v dv="$dv" -v vt="$VOL_TOL" 'BEGIN{dg=g-r; a=(dg<0?-dg:dg); b=(dv<0?-dv:dv); printf "판정   띠틈 %.4f eV (기준 %s · 차 %+.4f) · 부피 차 %+.3f %% → %s\n", g, r, dg, dv, (a<=gt && b<=vt) ? "재현 ✅" : "기준 넘음 ⚠ (원인 보고 · 실패 아님)"}'
      else echo "판정   — 띠틈 또는 부피 줄이 없다 (RC 확인)"; fi
    fi
  elif [ "$alive" = 0 ] && { [ "${VERDICT:-}" = gates ] || [ -e STOPPED.txt ]; }; then
    echo "판정   ⚠ 보류/중단 (done.txt 없음$([ -e STOPPED.txt ] && echo " · STOPPED.txt")) · 완주 판정 보류"
  fi
}

selftest() {
  local T ok=0 bad=0 out
  T=$(mktemp -d)
  squeue() { [ -n "$FAKE_Q" ] && echo "$FAKE_Q"; }
  sacct() { echo "FAILED 00:10:00 2:0"; }
  mk() { mkdir -p "$T/$1"; for s in 01_vcrelax:vc-relax 02_scf:scf 03_nscf_gap:nscf; do echo "  calculation = '${s#*:}'" > "$T/$1/${s%%:*}.in"; done; }
  chk() { if echo "$out" | grep -q -- "$2"; then ok=$((ok+1)); else bad=$((bad+1)); echo "FAIL [$1] '$2' 없음"; echo "$out" | sed 's/^/    /'; fi; }
  nchk() { if echo "$out" | grep -q -- "$2"; then bad=$((bad+1)); echo "FAIL [$1] '$2' 가 있으면 안 됨"; else ok=$((ok+1)); fi; }
  done_case() {  # $1 폴더 · $2 VBM · $3 CBM · $4 부피 차
    mk "$1"; printf 'bfgs converged in   5 scf cycles and   4 bfgs steps\nJOB DONE\n' > "$T/$1/01_vcrelax.out"; echo "JOB DONE" > "$T/$1/02_scf.out"
    printf "highest occupied, lowest unoccupied level (ev):     %s   %s\nJOB DONE\n" "$2" "$3" > "$T/$1/03_nscf_gap.out"
    echo "volume_A3 new=120.1 ref=120.0 diff_percent=$4" > "$T/$1/volume.txt"; echo "RC=0 WALL_S=900" > "$T/$1/done.txt"; }
  # A 이완 진행 중
  mk A; printf '!    total energy              =    -500.12345678 Ry\n     number of bfgs steps   =    3\n          total   stress  (Ry/bohr**3)    (kbar)     P=       -1.23\n     new unit-cell volume =    810.0 a.u.^3 (   120.06965 Ang^3 )\n     Total force =     0.012300     Total SCF correction =     0.000010\n     estimated scf accuracy    <       0.00001234 Ry\n' > "$T/A/01_vcrelax.out"
  printf '0, 10240\n0, 15360\n0, 12288\n' > "$T/A/gpumem.csv"
  out=$(FAKE_Q="LZO_gap RUNNING · 경과 5:00 / 한도 4:00:00 · gpu03" RUN=$T/A main 1); chk A "01_vcrelax\[진행\]"; chk A "BFGS 3 스텝"; chk A "P -1.23 kbar"; chk A "V 120.06965"; chk A "최대 15.0 GB"; nchk A "판정"
  # B 끝 · 기준 안 (양성)
  done_case B 6.7420 10.6765 0.010; out=$(FAKE_Q="" RUN=$T/B main 1); chk B "03_nscf_gap\[끝\]"; chk B "01_vcrelax\[끝\]"; chk B "재현 ✅"; chk B "══ QE 사슬 · 잡 1"; nchk B "R0 "
  # C 띠틈 0.01 eV 어긋남 (음성)
  done_case C 6.7420 10.6865 0.010; out=$(FAKE_Q="" RUN=$T/C main 1); chk C "기준 넘음"
  # D 부피 0.2 % 어긋남 (음성)
  done_case D 6.7420 10.6765 -0.200; out=$(FAKE_Q="" RUN=$T/D main 1); chk D "기준 넘음"
  # E QE 오류 줄 · 큐에 없음 → 멈춤 (음성)
  mk E; printf ' Error in routine cdiaghg (12):\n problems computing cholesky\n' > "$T/E/01_vcrelax.out"; echo "Note: The following floating-point exceptions are signalling: IEEE_UNDERFLOW_FLAG" > "$T/E/01_vcrelax.err"
  out=$(FAKE_Q="" RUN=$T/E main 1); chk E "01_vcrelax\[멈춤\]"; chk E "⚠ 경고"; nchk E "err "
  # E2 긴 오류 줄 → 경고 줄은 110 글자에서 자른다 (watch 폭 · 끝 표지가 안 보여야 한다 · 음성)
  printf '     Error in routine c_bands (1): %s ENDMARK\n' "$(printf 'x%.0s' $(seq 1 120))" >> "$T/E/01_vcrelax.out"
  out=$(FAKE_Q="" RUN=$T/E main 1); chk E2 "⚠ 경고 01_vcrelax.out:     Error in routine c_bands (1): xxx"; nchk E2 "ENDMARK"
  # G 진짜 오류 줄은 err 로 보인다 · B 의 FORTRAN STOP 은 안 보인다 (음성 · 양성)
  mk G; echo "MPI_ABORT was invoked on rank 0" > "$T/G/01_vcrelax.err"; out=$(FAKE_Q="" RUN=$T/G main 1); chk G "err    01_vcrelax.err: MPI_ABORT"
  echo "FORTRAN STOP" > "$T/B/01_vcrelax.err"; out=$(FAKE_Q="" RUN=$T/B main 1); nchk B2 "err "; chk B2 "재현 ✅"
  # H 이완 끝 · scf 진행 중 → 부피 줄은 보이고 판정은 아직 없다
  mk H; printf 'bfgs converged in   5 scf cycles and   4 bfgs steps\nJOB DONE\n' > "$T/H/01_vcrelax.out"; echo "iteration #  3" > "$T/H/02_scf.out"; echo "volume_A3 new=123.844 ref=123.869 diff_percent=-0.020" > "$T/H/volume.txt"
  out=$(FAKE_Q="LZO_gap RUNNING · 경과 9:00 / 한도 4:00:00 · gpu02" RUN=$T/H main 1); chk H "부피   volume_A3"; chk H "02_scf\[진행\]"; chk H "01_vcrelax\[끝\]"; nchk H "판정"
  # I 단일 scf 벤치 · 4 장 · 에너지 기준 안 (양성)
  mkdir -p "$T/I"; echo "  calculation = 'scf'" > "$T/I/scf.in"; printf '!    total energy              =   -2428.95718261 Ry\nJOB DONE\n' > "$T/I/scf.out"; echo "RC=0 WALL_S=900" > "$T/I/done.txt"
  printf '0, 15000\n1, 14000\n2, 14500\n3, 13000\n0, 12000\n1, 11000\n2, 10000\n3, 9000\n' > "$T/I/gpumem.csv"
  out=$(FAKE_Q="" E_REF=-2428.95718263 WALL_REF=1234 MEM_REF=14.4 RUN=$T/I main 1); chk I "scf\[끝\]"; chk I "재현 ✅"; chk I "빠르기 ×1.37"; chk I "4 장 · 최대 14.6 GB"; nchk I "지금"; chk I "기준 14.4 GB"
  nchk I "⚠ 경고 GPU"; nchk I "R0 문턱"   # r0_gate.txt 가 없으면 문턱과 비교하지 않는다 (빈 문턱과 견주면 늘 '넘음' 이 된다)
  # J 에너지 1e-6 Ry 어긋남 (음성) · 에너지 모드에선 띠틈 줄을 안 찾는다
  mkdir -p "$T/J"; cp "$T/I/scf.in" "$T/I/done.txt" "$T/J/"; printf '!    total energy              =   -2428.95718163 Ry\nJOB DONE\n' > "$T/J/scf.out"
  out=$(FAKE_Q="" E_REF=-2428.95718263 RUN=$T/J main 1); chk J "기준 넘음"; nchk J "띠틈"
  # K 단일 scf · calculation 줄 없음 · 진행 중 → scf 로 읽는다
  mkdir -p "$T/K"; echo "  ecutwfc = 52" > "$T/K/scf.in"; printf ' iteration #  4\n     estimated scf accuracy    <       0.00031 Ry\n' > "$T/K/scf.out"; printf '0, 8000\n1, 9000\n2, 8500\n3, 7000\n' > "$T/K/gpumem.csv"
  out=$(FAKE_Q="K_G4p RUNNING · 경과 3:00 / 한도 1:30:00 · gpu02" RUN=$T/K main 1); chk K "scf\[진행\]"; chk K "scf    반복 1"; chk K "4 장 · 지금 8.8 GB · 최대 8.8 GB"
  # L 긴 사슬 (12 단계 · 두 자리) · 5 끝 · 06 진행 → 한 줄 셈 (양성)
  mkdir -p "$T/L"; for i in 01 02 03 04 05 06 07 08 09 10 11 12; do echo "  calculation = 'scf'" > "$T/L/${i}_d.in"; done
  for i in 01 02 03 04 05; do printf 'convergence has been achieved\nJOB DONE.\n' > "$T/L/${i}_d.out"; done; printf ' iteration #  7\n' > "$T/L/06_d.out"
  out=$(FAKE_Q="gbsep010 RUNNING · 경과 9:00:00 / 한도 6-00:00:00 · gpu02" RUN=$T/L main 1); chk L "단계   12 개 · 끝 5 · 진행 06_d · 대기 6"; chk L "scf    반복 1"; nchk L "01_d\["
  # M 미수렴인데 JOB DONE → '끝' 이 아니라 미수렴 · 멈춤 파일 · VERDICT=none 은 판정 안 함 (음성)
  printf 'convergence NOT achieved after 300 iterations\nJOB DONE.\n' > "$T/L/06_d.out"; echo "STOP 06_d rc=4 (수렴 실패)" > "$T/L/STOPPED.txt"; echo "RC=4 WALL_S=100" > "$T/L/done.txt"
  out=$(FAKE_Q="" VERDICT=none RUN=$T/L main 1); chk M "멈춤/미수렴 1 (06_d)"; chk M "⚠ 멈춤 STOP 06_d"; chk M "판정   없음"; nchk M "띠틈"; nchk M "끝 6"
  # N 짧은 사슬에서 미수렴 칸 (음성 · 옛 화면 꼴)
  mk N; printf 'bfgs converged in   2 scf cycles and   1 bfgs steps\nJOB DONE\n' > "$T/N/01_vcrelax.out"; printf 'convergence NOT achieved\nJOB DONE\n' > "$T/N/02_scf.out"
  out=$(FAKE_Q="" RUN=$T/N main 1); chk N "02_scf\[미수렴\]"; nchk N "02_scf\[끝\]"; chk N "01_vcrelax\[끝\]"
  # O 입계 이완 사슬 — 01 끝 · 02 (열림 · dipfield · forc_conv_thr 5.0d-4) 진행: 힘 = 마지막 온전한 블록 (성분 기여 줄 · 덜 쓴 블록은 뺀다) · σzz · 쌍극자 · R0 · KIND
  mkdir -p "$T/O"; printf "  calculation = 'relax'\n" > "$T/O/01_gb_relax.in"; printf "  calculation = 'relax'\n  forc_conv_thr = 5.0d-4\n  dipfield    = .true.\n" > "$T/O/02_open_relax.in"
  printf '     number of atoms/cell      =            1\n!    total energy              =   -500.00000000 Ry\n     convergence has been achieved in  14 iterations\n     Forces acting on atoms\n     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000\n     Total force =     0.000100\n     bfgs converged in   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n' > "$T/O/01_gb_relax.out"
  local FB='     Forces acting on atoms (cartesian axes, Ry/au):\n\n'
  printf "     number of atoms/cell      =            2\n${FB}     atom    1 type  1   force =     0.00300000    0.00000000    0.00000000\n     atom    2 type  2   force =     0.00000000    0.00000000   -0.00300000\n\n     Total force =     0.004243     Total SCF correction =     0.000001\n     convergence has been achieved in  14 iterations\n!    total energy              =    -500.12345678 Ry\n        Dipole          -0.0030 Ry au,         -0.0076 Debye\n        Dipole field     0.0000 Ry au,\n     electric field correction =      -0.00002000 Ry\n${FB}     atom    1 type  1   force =     0.00097240    0.00000000    0.00000000\n     atom    2 type  2   force =     0.00000000    0.00090000   -0.00099000\n\n     The non-local contrib.  to forces\n     atom    1 type  1   force =     0.05000000    0.00000000    0.00000000\n     atom    2 type  2   force =     0.00000000    0.00000000    0.00000000\n\n     Total force =     0.001200     Total SCF correction =     0.000001\n\n          total   stress  (Ry/bohr**3)                   (kbar)     P=       -0.33\n  -0.00000680   0.00000000   0.00000000         -1.00        0.00        0.00\n   0.00000000  -0.00000680   0.00000000          0.00       -1.00        0.00\n   0.00000000   0.00000000   0.00000068          0.00        0.00        1.00\n\n     number of bfgs steps   =    2\n${FB}     atom    1 type  1   force =     0.90000000    0.00000000    0.00000000\n" > "$T/O/02_open_relax.out"
  echo "NGPU=1 PER_CARD_GB=10.00 LIMIT_GB=23 RESULT=통과 BASIS=시험" > "$T/O/r0_gate.txt"; printf '0, 20000\n' > "$T/O/gpumem.csv"
  out=$(FAKE_Q="gbrlx010 RUNNING · 경과 9:00:00 / 한도 6-00:00:00 · gpu02" KIND="입계 이완" RUN=$T/O main 1)
  chk O "══ 입계 이완 · 잡 1 · "; chk O "01_gb_relax\[끝\]  02_open_relax\[진행\]"; chk O "이완   relax · BFGS 2 스텝 · SCF 1 번 · E -500.12345678 Ry"
  chk O "힘 최대 0.0344 · 0.0255 eV/Å (크기 · 성분 · 문턱 성분 0.0129)"; chk O "P -0.33 kbar · σzz 1.00 kbar"; nchk O "Å³"
  chk O "쌍극자 Dipole -0.0030 Ry au · -0.0076 Debye · 장 보정 -0.00002000 Ry"; chk O "R0     NGPU=1 PER_CARD_GB=10.00 LIMIT_GB=23 RESULT=통과"
  chk O "최대 19.5 GB / 24 (장마다) · R0 문턱 23 GB"; nchk O "⚠"; nchk O "판정"
  # O2 원자 줄 수 ≠ 'number of atoms/cell' 이면 그 블록을 안 쓴다 · 문턱 기본 (forc_conv_thr 없음) · stress 아래 줄이 6 칸이 아니면 σzz — (음성)
  sed -i 's/number of atoms\/cell      =            2/number of atoms\/cell      =            3/; s/^   0.00000000  -0.00000680   0.00000000.*/   0.0   0.0/' "$T/O/02_open_relax.out"
  printf "  calculation = 'relax'\n" > "$T/O/02_open_relax.in"
  out=$(FAKE_Q="gbrlx010 RUNNING · 경과 9:00:00 / 한도 6-00:00:00 · gpu02" RUN=$T/O main 1); chk O2 "힘 최대 — · — eV/Å (크기 · 성분 · 문턱 성분 0.0257)"; chk O2 "σzz —"; nchk O2 "쌍극자"
  # V 이완 진행 · 'bfgs converged' 는 찍혔고 JOB DONE 전 (끝 좌표 쓰는 중) · bfgs 스텝 줄 없음 → ✅ 줄 · 'BFGS — 스텝'
  mkdir -p "$T/V"; printf "  calculation = 'relax'\n" > "$T/V/01_gb_relax.in"; printf '     convergence has been achieved in  14 iterations\n     bfgs converged in   3 scf cycles and   2 bfgs steps\n' > "$T/V/01_gb_relax.out"
  out=$(FAKE_Q="gbrlx010 RUNNING · 경과 1:00:00 / 한도 6-00:00:00 · gpu02" RUN=$T/V main 1); chk V "01_gb_relax\[진행\]"; chk V "       ✅ bfgs converged in   3 scf cycles and   2 bfgs steps"; chk V "BFGS — 스텝 · SCF 0 번 · E — Ry"
  # X 이완 진행 · SCF 둘 · BFGS 스텝 둘 → 스텝 · 에너지는 마지막 값 (처음 값이 아니다 · 음성)
  mkdir -p "$T/X"; printf "  calculation = 'relax'\n" > "$T/X/01_gb_relax.in"
  printf '!    total energy              =    -500.10000000 Ry\n     number of bfgs steps   =    1\n!    total energy              =    -500.20000000 Ry\n     number of bfgs steps   =    2\n' > "$T/X/01_gb_relax.out"
  out=$(FAKE_Q="gbrlx010 RUNNING · 경과 1:00:00 / 한도 6-00:00:00 · gpu02" RUN=$T/X main 1); chk X "이완   relax · BFGS 2 스텝 · SCF 2 번 · E -500.20000000 Ry"
  # P 이완이 JOB DONE 인데 'bfgs converged' 없음 → 끝이 아니라 미수렴 · 경고 (음성)
  mkdir -p "$T/P"; cp "$T/O/01_gb_relax.in" "$T/O/02_open_relax.in" "$T/P/"; printf '     convergence has been achieved in  14 iterations\n     JOB DONE.\n' > "$T/P/01_gb_relax.out"
  out=$(FAKE_Q="" RUN=$T/P main 1); chk P "01_gb_relax\[미수렴\]"; nchk P "01_gb_relax\[끝\]"; chk P "⚠ 경고 01_gb_relax: JOB DONE 인데 'bfgs converged' 없음"
  # Q 최대 스텝 (JOB DONE 있음 · bfgs 줄이 같이 있어도) → 미수렴 · 경고는 한 번 (음성)
  printf '     bfgs converged in  50 scf cycles and  49 bfgs steps\n     The maximum number of steps has been reached.\n     JOB DONE.\n' > "$T/P/01_gb_relax.out"
  out=$(FAKE_Q="" RUN=$T/P main 1); chk Q "01_gb_relax\[미수렴\]"; chk Q "⚠ 경고 01_gb_relax.out:     The maximum number of steps"; nchk Q "JOB DONE 인데"
  mk_rcp() { local d=$1 n=$2 psh; psh=$(sha256sum "$d/PSEUDO_SHA256" | awk '{print $1}'); printf 'STEP=%s\nRC=0\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53\n' "$n" "$(sha256sum "$d/$n.in" | awk '{print $1}')" "$psh" "$(sha256sum "$d/$n.out" | awk '{print $1}')" > "$d/$n.receipt"; }
  # R VERDICT=gates — 다 수렴 + 영수증 일치 + RC=0 → 2/2 ✅ · R0 통과 / 하나가 bfgs 없음 → 1/2 걸림 · 값 (J/m²) 은 안 낸다 (양성 · 음성)
  mkdir -p "$T/R"; cp "$T/O/01_gb_relax.in" "$T/O/01_gb_relax.out" "$T/O/r0_gate.txt" "$T/R/"; cp "$T/O/01_gb_relax.in" "$T/R/02_open_relax.in"; cp "$T/O/01_gb_relax.out" "$T/R/02_open_relax.out"
  printf '02cc4b3810e28a43b570277840d9631ca24f634d922928200c047b72c0a86bf5  li_pbe_v1.4.uspp.F.UPF\n' > "$T/R/PSEUDO_SHA256"
  (cd "$T/R" && sha256sum 01_gb_relax.in 02_open_relax.in > SHA256SUMS)
  mk_rcp "$T/R" 01_gb_relax; mk_rcp "$T/R" 02_open_relax
  echo "RC=0 WALL_S=900" > "$T/R/done.txt"; printf '0, 23700\n' > "$T/R/gpumem.csv"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/R main 1); chk R "판정   단계 수렴 (카드 R1 꼴) 2/2 ✅ · R0 통과"; nchk R "J/m"; nchk R "띠틈"
  # R4–R12 (음성 FI P1-6 + FL P2-8): STOPPED(비어 있어도) / done RC=7 / 중복 RC / 6키 누락 / 기대 입력 누락 / 기본 실행 R1 판정
  echo "RC=7 WALL_S=900" > "$T/R/done.txt"; echo "STOP 02_open_relax rc=7" > "$T/R/STOPPED.txt"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/R main 1); chk R4 "⚠ 보류/중단"; chk R4 "done RC=7"; nchk R4 "2/2 ✅"
  rm -f "$T/R/STOPPED.txt"; echo "RC=0 WALL_S=900" > "$T/R/done.txt"; rm -f "$T/R/02_open_relax.receipt"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/R main 1); chk R5 "⚠ 보류/중단"; chk R5 "영수증 누락/불일치: 02_open_relax"; nchk R5 "2/2 ✅"
  mk_rcp "$T/R" 02_open_relax; sed -i 's/^OUT_SHA256=.*/OUT_SHA256=deadbeef/' "$T/R/02_open_relax.receipt"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/R main 1); chk R6 "⚠ 보류/중단"; chk R6 "영수증 누락/불일치: 02_open_relax"; nchk R6 "2/2 ✅"
  mk_rcp "$T/R" 02_open_relax; rm -f "$T/R/done.txt"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/R main 1); chk R7 "⚠ 보류/중단"; chk R7 "done.txt 없음"; nchk R7 "2/2 ✅"
  echo "RC=0 WALL_S=900" > "$T/R/done.txt"
  grep -vE '^(PP|RUNTIME)_SHA256=' "$T/R/01_gb_relax.receipt" > "$T/R/01_gb_relax.receipt.tmp" && mv "$T/R/01_gb_relax.receipt.tmp" "$T/R/01_gb_relax.receipt"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/R main 1); chk R8 "⚠ 보류/중단"; chk R8 "영수증 누락/불일치: 01_gb_relax"; nchk R8 "2/2 ✅"
  mk_rcp "$T/R" 01_gb_relax
  mkdir -p "$T/R_no_pp"; cp "$T/R/01_gb_relax.in" "$T/R/01_gb_relax.out" "$T/R/01_gb_relax.receipt" "$T/R/done.txt" "$T/R/r0_gate.txt" "$T/R_no_pp/"
  sed -i 's/^PP_SHA256=.*/PP_SHA256=not_a_64hex/' "$T/R_no_pp/01_gb_relax.receipt"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/R_no_pp main 1); chk R8b "⚠ 보류/중단"; chk R8b "영수증 누락/불일치: 01_gb_relax"; nchk R8b "1/1 ✅"
  mv "$T/R/02_open_relax.in" "$T/R_saved_02.in"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/R main 1); chk R9 "⚠ 보류/중단"; chk R9 "입력 누락:02_open_relax"; nchk R9 "1/1 ✅"
  mv "$T/R_saved_02.in" "$T/R/02_open_relax.in"
  : > "$T/R/STOPPED.txt"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/R main 1); chk R10 "⚠ 보류/중단"; chk R10 "STOPPED.txt"; nchk R10 "2/2 ✅"
  rm -f "$T/R/STOPPED.txt"
  printf 'RC=0 WALL_S=900\nRC=7 WALL_S=30\n' > "$T/R/done.txt"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/R main 1); chk R11 "⚠ 보류/중단"; nchk R11 "2/2 ✅"
  echo "RC=0 WALL_S=900" > "$T/R/done.txt"
  out=$(FAKE_Q="" RUN=$T/R main 1); chk R12 "판정   단계 수렴 (카드 R1 꼴) 2/2 ✅"
  # R13-R15 (음성 FO P2 + P1-3): 한 줄 중복 RC=failed · 빈 SHA256SUMS + 입력 누락 · tainted 오염 표지 → 절대 통과 금지
  printf 'RC=0 WALL_S=900 RC=failed\n' > "$T/R/done.txt"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/R main 1); chk R13 "⚠ 보류/중단"; nchk R13 "2/2 ✅"
  echo "RC=0 WALL_S=900" > "$T/R/done.txt"
  cp "$T/R/SHA256SUMS" "$T/R_saved_sums"
  mv "$T/R/02_open_relax.in" "$T/R_saved_02.in"
  : > "$T/R/SHA256SUMS"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/R main 1); chk R14 "⚠ 보류/중단"; chk R14 "SHA256SUMS 없음/비어 있음"; nchk R14 "1/1 ✅"
  mv "$T/R_saved_02.in" "$T/R/02_open_relax.in"
  mv "$T/R_saved_sums" "$T/R/SHA256SUMS"
  echo "TAINTED 01_gb_relax" > "$T/R/01_gb_relax.tainted"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/R main 1); chk R15 "⚠ 보류/중단"; chk R15 "변조 이력"; nchk R15 "2/2 ✅"
  rm -f "$T/R/01_gb_relax.tainted"
  chk R "⚠ 경고 GPU 장마다 최대 23.14 GB > R0 문턱 23 GB (정상으로 끝나면 기록만"
  printf '     convergence has been achieved in  14 iterations\n     JOB DONE.\n' > "$T/R/02_open_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/R main 1); chk R2 "2 ⚠ 걸림: 02_open_relax"; nchk R2 "✅"
  # R3 수렴 줄 · bfgs converged 는 있고 JOB DONE 이 없다 (끝 좌표 쓰다 끊김) → 걸림 (음성 · 실행기 ok_out 과 같다)
  printf '     convergence has been achieved in  14 iterations\n     bfgs converged in   3 scf cycles and   2 bfgs steps\n' > "$T/R/02_open_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/R main 1); chk R3 "1/2 ⚠ 걸림: 02_open_relax"; nchk R3 "2/2"; chk R3 "02_open_relax\[멈춤\]"
  # S GPU 최대가 R0 문턱 그 자리 (23 GB = 23552 MiB) → 경고 없음 (문턱은 '넘음' 만)
  printf '0, 23552\n' > "$T/R/gpumem.csv"; out=$(FAKE_Q="" VERDICT=gates RUN=$T/R main 1); nchk S "> R0 문턱"
  # U 긴 한국어 멈춤 줄 · 경고 줄 → 잘라도 UTF-8 이 온전하다 (cut -c 는 바이트라 반쪽 글자가 남았다 · 음성) · 안 돈 단계는 '걸림' 이 아니다
  mkdir -p "$T/U"; cp "$T/O/01_gb_relax.in" "$T/O/02_open_relax.in" "$T/U/"; echo "RC=5 WALL_S=0" > "$T/U/done.txt"
  echo "STOP: R0 식없음 — NGPU=3 장마다 어림이 없다 (R0.txt — 이 장 수의 식을 1저자가 정한다) · 카드: 넘으면 멈추고 장 수를 묻는다 (r0_gate.txt)" > "$T/U/STOPPED.txt"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/U main 1); chk U "⚠ 멈춤 STOP: R0 식없음"; chk U "0/2 · 안 돎: 01_gb_relax 02_open_relax"; nchk U "걸림"
  if command -v iconv >/dev/null 2>&1; then
    for w in 100 101 102 160 161 162; do x=$(echo "$out" | grep -a "^⚠ 멈춤" | cutu $w); echo "$x" | iconv -f UTF-8 -t UTF-8 >/dev/null 2>&1 && ok=$((ok+1)) || { bad=$((bad+1)); echo "FAIL [U] cutu $w 가 UTF-8 을 깬다"; }; done
    x=$(echo "가나다라" | cut -c1-4); if echo "$x" | iconv -f UTF-8 -t UTF-8 >/dev/null 2>&1; then bad=$((bad+1)); echo "FAIL [U] 음성 — cut -c 가 반쪽 글자를 안 만든다 (시험이 헛것)"; else ok=$((ok+1)); fi
    x=$(echo "$out" | grep -a "^⚠ 멈춤"); [ -n "$x" ] && echo "$x" | iconv -f UTF-8 -t UTF-8 >/dev/null 2>&1 && ok=$((ok+1)) || { bad=$((bad+1)); echo "FAIL [U] 멈춤 줄이 UTF-8 이 아니다"; }
  fi
  # W 탐침 (실행기 PROBE=1) — 진행: 어림 · 대칭 · SCF 반복 수만 · 에너지 · 정확도 줄은 안 보인다 / 끝: 단계마다 R0 · 판정 = 끝 줄 (R0.txt 꼴) 대 문턱 (양성 · 음성)
  mkdir -p "$T/W"; for s in 01_gb_relax 02_open_relax; do echo "    calculation = 'relax'" > "$T/W/$s.in"; done
  echo "NGPU=3 PER_CARD_GB=none LIMIT_GB=23 RESULT=탐침 BASIS=탐침 모드" > "$T/W/r0_gate.txt"; printf '0, 9000\n1, 9100\n2, 8900\n' > "$T/W/gpumem.csv"
  echo "[$(date '+%F %T')] 탐침 시작 01_gb_relax (gpumem 줄 0 · 360 초)" > "$T/W/chain.log"
  printf '     48 Sym. Ops., with inversion, found\n     Estimated max dynamical RAM per process >      18.66 GB\n     Self-consistent Calculation\n     iteration #  1     ecut=    60.00 Ry\n     total energy              =   -5000.12345678 Ry\n     estimated scf accuracy    <       1.23456789 Ry\n' > "$T/W/01_gb_relax.out"
  out=$(FAKE_Q="gbprb RUNNING · 경과 0:03:00 / 한도 1:00:00 · gpu02" KIND="R0 탐침" RUN=$T/W main 1)
  chk W "══ R0 탐침 · 잡 1"; chk W "01_gb_relax\[탐침\]  02_open_relax\[대기\]"
  chk W "탐침   01_gb_relax · 경과 [0-9]* / 360 초 · 어림 18.66 GB (장마다) · SCF 반복 1 · 대칭 48 Sym. Ops., with inversion, found (에너지는 안 본다)"
  chk W "R0     탐침 모드"; chk W "GPU    3 장 · 지금 8.9 GB · 최대 8.9 GB / 24 (장마다) · R0 문턱 23 GB"
  nchk W "5000"; nchk W "정확도"; nchk W "이완   "; nchk W "판정"; nchk W "RESULT=탐침"
  rm -f "$T/W/01_gb_relax.out"; printf '     48 Sym. Ops., with inversion, found\n' > "$T/W/01_gb_relax.probe.out"; echo "RC=0 WALL_S=760" > "$T/W/done.txt"
  { echo "STEP=01_gb_relax NGPU=3 EST_GB=18.66 TOTAL_GB=55.98 SMI_MAX_MIB=9100 ITER=4 R0_GB=20.36 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=361 SYM=48 Sym. Ops., with inversion, found"
    echo "STEP=02_open_relax NGPU=3 EST_GB=19.10 TOTAL_GB=57.30 SMI_MAX_MIB=9500 ITER=3 R0_GB=20.80 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=360 SYM=No symmetry found"
    echo "NGPU=3 PER_CARD_GB=20.80 BASIS=탐침 잡 1 — 시험"; } > "$T/W/r0_probe.txt"
  out=$(FAKE_Q="" KIND="R0 탐침" RUN=$T/W main 1)
  chk W2 "01_gb_relax\[끝\]  02_open_relax\[끝\]"; chk W2 "R0     01_gb_relax · E 18.66 + 1.7 · 실측 8.9 + 1.1 → 20.36 GB · 통과 · 시간끝"
  chk W2 "판정   탐침 통과 2/2 단계 · NGPU=3 PER_CARD_GB=20.80 → 통과 (문턱 23 GB · 이 줄을 R0.txt 에)"; nchk W2 "탐침   "; nchk W2 "⚠"
  # W3: 실제 넘음 (단계 02 가 23.56 넘음 + 끝 줄 23.56)
  { echo "STEP=01_gb_relax NGPU=3 EST_GB=18.66 TOTAL_GB=55.98 SMI_MAX_MIB=9100 ITER=4 R0_GB=20.36 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=361 SYM=48 Sym. Ops., with inversion, found"
    echo "STEP=02_open_relax NGPU=3 EST_GB=21.86 TOTAL_GB=65.58 SMI_MAX_MIB=23000 ITER=3 R0_GB=23.56 LIMIT_GB=23 RESULT=넘음 END=시간끝 WALL_S=360 SYM=No symmetry found"
    echo "NGPU=3 PER_CARD_GB=23.56 BASIS=탐침 잡 1 — 시험"; } > "$T/W/r0_probe.txt"
  out=$(FAKE_Q="" RUN=$T/W main 1); chk W3 "→ 넘음 (문턱 23 GB · 다음 장 수로 — 4 장에서도 넘으면 멈추고 묻는다)"; nchk W3 "→ 통과"
  # W4: 문턱 그 자리 (23.00 = 21.30 + 1.7 · 두 단계 다 통과)
  { echo "STEP=01_gb_relax NGPU=3 EST_GB=18.66 TOTAL_GB=55.98 SMI_MAX_MIB=9100 ITER=4 R0_GB=20.36 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=361 SYM=48 Sym. Ops., with inversion, found"
    echo "STEP=02_open_relax NGPU=3 EST_GB=21.30 TOTAL_GB=63.90 SMI_MAX_MIB=9500 ITER=3 R0_GB=23.00 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=360 SYM=No symmetry found"
    echo "NGPU=3 PER_CARD_GB=23.00 BASIS=탐침 잡 1 — 시험"; } > "$T/W/r0_probe.txt"
  out=$(FAKE_Q="" RUN=$T/W main 1); chk W4 "→ 통과 (문턱 23 GB"
  # W5: 못읽음/멈춤 단계 + 끝 줄 none → 식없음
  { echo "STEP=01_gb_relax NGPU=3 EST_GB=18.66 TOTAL_GB=55.98 SMI_MAX_MIB=9100 ITER=4 R0_GB=20.36 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=361 SYM=48 Sym. Ops., with inversion, found"
    echo "STEP=02_open_relax NGPU=3 EST_GB=none TOTAL_GB=none SMI_MAX_MIB=0 ITER=0 R0_GB=none LIMIT_GB=23 RESULT=못읽음 END=rc=1 WALL_S=5 SYM=—"
    echo "NGPU=3 PER_CARD_GB=none BASIS=탐침 잡 1 — 못읽음"; } > "$T/W/r0_probe.txt"
  out=$(FAKE_Q="" RUN=$T/W main 1); chk W5 "→ 식없음"; nchk W5 "→ 통과"; nchk W5 "→ 넘음"
  # W6 (음성 P0-4): 0/2 통과 (둘 다 넘음) + 끝 줄 19.00 위조 → 절대 통과 표시 금지 (불일치/보류)
  { echo "STEP=01_gb_relax NGPU=3 EST_GB=23.10 TOTAL_GB=69.30 SMI_MAX_MIB=21812 ITER=3 R0_GB=24.80 LIMIT_GB=23 RESULT=넘음 END=시간끝 WALL_S=360 SYM=No symmetry found"
    echo "STEP=02_open_relax NGPU=3 EST_GB=24.08 TOTAL_GB=72.24 SMI_MAX_MIB=22628 ITER=3 R0_GB=25.78 LIMIT_GB=23 RESULT=넘음 END=시간끝 WALL_S=360 SYM=No symmetry found"
    echo "NGPU=3 PER_CARD_GB=19.00 BASIS=탐침 잡 1 — 위조"; } > "$T/W/r0_probe.txt"
  out=$(FAKE_Q="" RUN=$T/W main 1); chk W6 "탐침 통과 0/2 단계"; chk W6 "→ 불일치/보류"; nchk W6 "→ 통과"
  # W7 (음성 P0-4): 0/2 통과 (멈춤) + 끝 줄 20.36 → 절대 통과 표시 금지
  { echo "STEP=01_gb_relax NGPU=3 EST_GB=18.66 TOTAL_GB=55.98 SMI_MAX_MIB=9100 ITER=4 R0_GB=20.36 LIMIT_GB=23 RESULT=멈춤 END=rc=1 WALL_S=5 ERR=있음 SYM=No symmetry found"
    echo "STEP=02_open_relax NGPU=3 EST_GB=18.66 TOTAL_GB=55.98 SMI_MAX_MIB=9100 ITER=4 R0_GB=20.36 LIMIT_GB=23 RESULT=멈춤 END=rc=1 WALL_S=5 ERR=있음 SYM=No symmetry found"
    echo "NGPU=3 PER_CARD_GB=20.36 BASIS=탐침 잡 1 — 위조"; } > "$T/W/r0_probe.txt"
  out=$(FAKE_Q="" RUN=$T/W main 1); chk W7 "탐침 통과 0/2 단계"; chk W7 "→ 불일치/보류"; nchk W7 "→ 통과"
  # W8 (음성 P0-4): ITER=0 또는 SMI_MAX_MIB=0 인데 RESULT=통과 → 절대 통과 표시 금지
  { echo "STEP=01_gb_relax NGPU=3 EST_GB=18.66 TOTAL_GB=55.98 SMI_MAX_MIB=0 ITER=0 R0_GB=20.36 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=360 SYM=No symmetry found"
    echo "STEP=02_open_relax NGPU=3 EST_GB=18.66 TOTAL_GB=55.98 SMI_MAX_MIB=9100 ITER=3 R0_GB=20.36 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=360 SYM=No symmetry found"
    echo "NGPU=3 PER_CARD_GB=20.36 BASIS=탐침 잡 1 — 표본0"; } > "$T/W/r0_probe.txt"
  out=$(FAKE_Q="" RUN=$T/W main 1); chk W8 "→ 불일치/보류"; nchk W8 "→ 통과"
  # W9 (음성 P0-4): 두 단계 다 통과(20.36 · 20.80)인데 끝 줄이 최댓값 20.80 대신 20.36 → 불일치/보류
  { echo "STEP=01_gb_relax NGPU=3 EST_GB=18.66 TOTAL_GB=55.98 SMI_MAX_MIB=9100 ITER=4 R0_GB=20.36 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=361 SYM=No symmetry found"
    echo "STEP=02_open_relax NGPU=3 EST_GB=19.10 TOTAL_GB=57.30 SMI_MAX_MIB=9500 ITER=3 R0_GB=20.80 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=360 SYM=No symmetry found"
    echo "NGPU=3 PER_CARD_GB=20.36 BASIS=탐침 잡 1 — 최댓값불일치"; } > "$T/W/r0_probe.txt"
  out=$(FAKE_Q="" RUN=$T/W main 1); chk W9 "→ 불일치/보류"; nchk W9 "→ 통과"
  # W10 (음성 P0-4): 한 단계 넘음(25.78) + 한 단계 멈춤인데 끝 줄이 none 대신 25.78 → 불일치/보류
  { echo "STEP=01_gb_relax NGPU=3 EST_GB=24.08 TOTAL_GB=72.24 SMI_MAX_MIB=22628 ITER=3 R0_GB=25.78 LIMIT_GB=23 RESULT=넘음 END=시간끝 WALL_S=360 SYM=No symmetry found"
    echo "STEP=02_open_relax NGPU=3 EST_GB=none TOTAL_GB=none SMI_MAX_MIB=0 ITER=0 R0_GB=none LIMIT_GB=23 RESULT=멈춤 END=rc=1 WALL_S=5 ERR=있음 SYM=—"
    echo "NGPU=3 PER_CARD_GB=25.78 BASIS=탐침 잡 1 — 멈춤무시"; } > "$T/W/r0_probe.txt"
  out=$(FAKE_Q="" RUN=$T/W main 1); chk W10 "→ 불일치/보류"; nchk W10 "→ 넘음"
  # W11 (음성 P0-4): EST_GB=24.08 인데 R0_GB=19.00 계산식 조작 + RESULT=통과 + 끝 줄 19.00 → 불일치/보류
  { echo "STEP=01_gb_relax NGPU=3 EST_GB=24.08 TOTAL_GB=72.24 SMI_MAX_MIB=9100 ITER=4 R0_GB=19.00 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=361 SYM=No symmetry found"
    echo "STEP=02_open_relax NGPU=3 EST_GB=17.30 TOTAL_GB=51.90 SMI_MAX_MIB=9100 ITER=4 R0_GB=19.00 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=360 SYM=No symmetry found"
    echo "NGPU=3 PER_CARD_GB=19.00 BASIS=탐침 잡 1 — 식위조"; } > "$T/W/r0_probe.txt"
  out=$(FAKE_Q="" RUN=$T/W main 1); chk W11 "→ 불일치/보류"; nchk W11 "→ 통과"
  # W12–W15 (음성 FI P1-6): 기대 단계 누락 · 중복 STEP · 끝 줄 NGPU 불일치 · SHA256SUMS 기대 단계 누락 → 절대 통과 금지
  (cd "$T/W" && sha256sum 01_gb_relax.in 02_open_relax.in > SHA256SUMS)
  { echo "STEP=01_gb_relax NGPU=3 EST_GB=18.66 TOTAL_GB=55.98 SMI_MAX_MIB=9100 ITER=4 R0_GB=20.36 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=361 SYM=No symmetry found"
    echo "NGPU=3 PER_CARD_GB=20.36 BASIS=탐침 잡 1 — 02누락"; } > "$T/W/r0_probe.txt"
  out=$(FAKE_Q="" RUN=$T/W main 1); chk W12 "→ 불일치/보류"; chk W12 "기대 단계 집합"; nchk W12 "→ 통과"
  { echo "STEP=01_gb_relax NGPU=3 EST_GB=18.66 TOTAL_GB=55.98 SMI_MAX_MIB=9100 ITER=4 R0_GB=20.36 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=361 SYM=No symmetry found"
    echo "STEP=01_gb_relax NGPU=3 EST_GB=18.66 TOTAL_GB=55.98 SMI_MAX_MIB=9100 ITER=4 R0_GB=20.36 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=361 SYM=No symmetry found"
    echo "NGPU=3 PER_CARD_GB=20.36 BASIS=탐침 잡 1 — 중복"; } > "$T/W/r0_probe.txt"
  out=$(FAKE_Q="" RUN=$T/W main 1); chk W13 "→ 불일치/보류"; nchk W13 "→ 통과"
  { echo "STEP=01_gb_relax NGPU=3 EST_GB=18.66 TOTAL_GB=55.98 SMI_MAX_MIB=9100 ITER=4 R0_GB=20.36 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=361 SYM=No symmetry found"
    echo "STEP=02_open_relax NGPU=3 EST_GB=19.10 TOTAL_GB=57.30 SMI_MAX_MIB=9500 ITER=3 R0_GB=20.80 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=360 SYM=No symmetry found"
    echo "NGPU=4 PER_CARD_GB=20.80 BASIS=탐침 잡 1 — NGPU불일치"; } > "$T/W/r0_probe.txt"
  out=$(FAKE_Q="" RUN=$T/W main 1); chk W14 "→ 불일치/보류"; chk W14 "NGPU 불일치"; nchk W14 "→ 통과"
  printf '0000000000000000000000000000000000000000000000000000000000000000  03_extra.in\n' >> "$T/W/SHA256SUMS"
  { echo "STEP=01_gb_relax NGPU=3 EST_GB=18.66 TOTAL_GB=55.98 SMI_MAX_MIB=9100 ITER=4 R0_GB=20.36 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=361 SYM=No symmetry found"
    echo "STEP=02_open_relax NGPU=3 EST_GB=19.10 TOTAL_GB=57.30 SMI_MAX_MIB=9500 ITER=3 R0_GB=20.80 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=360 SYM=No symmetry found"
    echo "NGPU=3 PER_CARD_GB=20.80 BASIS=탐침 잡 1 — SHA누락"; } > "$T/W/r0_probe.txt"
  out=$(FAKE_Q="" RUN=$T/W main 1); chk W15 "→ 불일치/보류"; chk W15 "기대 단계 집합"; nchk W15 "→ 통과"
  # W16–W19 (음성 FR P2): 탐침 중복 ITER · 중복 요약 줄 · 실패 done RC!=0 → 절대 R0.txt 권고 금지 + 본계산 manifest 기대 단계 누락 시 보류
  (cd "$T/W" && sha256sum 01_gb_relax.in 02_open_relax.in > SHA256SUMS)
  { echo "STEP=01_gb_relax NGPU=3 EST_GB=18.66 TOTAL_GB=55.98 SMI_MAX_MIB=9100 ITER=0 ITER=4 R0_GB=20.36 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=361 SYM=No symmetry found"
    echo "STEP=02_open_relax NGPU=3 EST_GB=19.10 TOTAL_GB=57.30 SMI_MAX_MIB=9500 ITER=3 R0_GB=20.80 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=360 SYM=No symmetry found"
    echo "NGPU=3 PER_CARD_GB=20.80 BASIS=탐침 잡 1 — 중복ITER"; } > "$T/W/r0_probe.txt"
  out=$(FAKE_Q="" RUN=$T/W main 1); chk W16 "→ 불일치/보류"; nchk W16 "이 줄을 R0.txt 에"
  { echo "STEP=01_gb_relax NGPU=3 EST_GB=18.66 TOTAL_GB=55.98 SMI_MAX_MIB=9100 ITER=4 R0_GB=20.36 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=361 SYM=No symmetry found"
    echo "STEP=02_open_relax NGPU=3 EST_GB=19.10 TOTAL_GB=57.30 SMI_MAX_MIB=9500 ITER=3 R0_GB=20.80 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=360 SYM=No symmetry found"
    echo "NGPU=3 PER_CARD_GB=none BASIS=탐침 잡 1 — 첫요약"
    echo "NGPU=3 PER_CARD_GB=20.80 BASIS=탐침 잡 1 — 둘째요약"; } > "$T/W/r0_probe.txt"
  out=$(FAKE_Q="" RUN=$T/W main 1); chk W17 "→ 불일치/보류"; nchk W17 "이 줄을 R0.txt 에"
  { echo "STEP=01_gb_relax NGPU=3 EST_GB=18.66 TOTAL_GB=55.98 SMI_MAX_MIB=9100 ITER=4 R0_GB=20.36 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=361 SYM=No symmetry found"
    echo "STEP=02_open_relax NGPU=3 EST_GB=19.10 TOTAL_GB=57.30 SMI_MAX_MIB=9500 ITER=3 R0_GB=20.80 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=360 SYM=No symmetry found"
    echo "NGPU=3 PER_CARD_GB=20.80 BASIS=탐침 잡 1 — 실패종료"; } > "$T/W/r0_probe.txt"
  echo "RC=7 WALL_S=10" > "$T/W/done.txt"
  out=$(FAKE_Q="" RUN=$T/W main 1); chk W18 "→ 불일치/보류"; nchk W18 "이 줄을 R0.txt 에"
  echo "RC=0 WALL_S=760" > "$T/W/done.txt"
  # W19 (음성 FR P2): 본계산 manifest.json 기대 단계 2개인데 SHA256SUMS + 입력 1개를 함께 빼면 1/1 ✅ 금지 → 보류
  mkdir -p "$T/M19"; cp "$T/O/01_gb_relax.in" "$T/M19/"
  printf '{"mode":"relax","states":[{"tag":"01_gb_relax","run":"here"},{"tag":"02_open_relax","run":"here"}]}
' > "$T/M19/manifest.json"
  printf '     convergence has been achieved in  14 iterations
!    total energy = -10.0 Ry
     bfgs converged in   1 scf cycles and   0 bfgs steps
     JOB DONE.
' > "$T/M19/01_gb_relax.out"
  (cd "$T/M19" && sha256sum 01_gb_relax.in manifest.json > SHA256SUMS)
  local m_in m_out m_pp m_rt
  m_in=$(sha256sum "$T/M19/01_gb_relax.in" | awk '{print $1}'); m_out=$(sha256sum "$T/M19/01_gb_relax.out" | awk '{print $1}')
  m_pp=$(printf 'x' | sha256sum | awk '{print $1}'); m_rt=$(printf 'y' | sha256sum | awk '{print $1}')
  printf 'STEP=01_gb_relax
RC=0
IN_SHA256=%s
PP_SHA256=%s
OUT_SHA256=%s
RUNTIME_SHA256=%s
' "$m_in" "$m_pp" "$m_out" "$m_rt" > "$T/M19/01_gb_relax.receipt"
  echo "RC=0 WALL_S=10" > "$T/M19/done.txt"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W19 "⚠ 보류/중단"; chk W19 "manifest 기대 단계 불일치"; nchk W19 "1/1 ✅"
  # W20 (음성 FR P0): 두 SCF 중 마지막 수렴 문구만 빠짐 → ok_out 거부 (걸림)
  printf '     convergence has been achieved in  14 iterations
!    total energy              =   -10.00000000 Ry
     Forces acting on atoms
!    total energy              =   -10.00100000 Ry
     Forces acting on atoms
     bfgs converged in   2 scf cycles and   1 bfgs steps
     JOB DONE.
' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W20 "걸림: 01_gb_relax"; nchk W20 "1/1 ✅"
  # W21–W23 (음성 FU P2-1 · P0 · P2-4): 에너지 줄 0개 · BFGS SCF cycles 수 불일치 · 탐침 ITER 숫자+문자 혼합 거부
  printf '     convergence has been achieved in  14 iterations
     bfgs converged in   1 scf cycles and   0 bfgs steps
     JOB DONE.
' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W21 "걸림: 01_gb_relax"; nchk W21 "1/1 ✅"
  printf '     Self-consistent Calculation
!    total energy              =   -10.00000000 Ry
     convergence has been achieved in  14 iterations
     Forces acting on atoms
     bfgs converged in   3 scf cycles and   2 bfgs steps
     JOB DONE.
' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W22 "걸림: 01_gb_relax"; nchk W22 "1/1 ✅"
  { echo "STEP=01_gb_relax NGPU=3 EST_GB=18.66 TOTAL_GB=55.98 SMI_MAX_MIB=9100 ITER=4oops R0_GB=20.36 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=361 SYM=No symmetry found"
    echo "STEP=02_open_relax NGPU=3 EST_GB=19.10 TOTAL_GB=57.30 SMI_MAX_MIB=9500 ITER=3 R0_GB=20.80 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=360 SYM=No symmetry found"
    echo "NGPU=3 PER_CARD_GB=20.80 BASIS=탐침 잡 1 — 비정수ITER"; } > "$T/W/r0_probe.txt"
  out=$(FAKE_Q="" RUN=$T/W main 1); chk W23 "→ 불일치/보류"; nchk W23 "이 줄을 R0.txt 에"
  # W24 (양성 FU P0): BFGS step rejection (4 scf cycles, 2 bfgs steps) → SCF cycles=4 + 경계 3회 일치로 ok_out 통과
  printf '     number of atoms/cell      =            1
!    total energy = -10.0 Ry
     convergence has been achieved in 10 iterations
     Forces acting on atoms
     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000
     Total force =     0.000100
     number of scf cycles    =   1
ATOMIC_POSITIONS (angstrom)
!    total energy = -10.1 Ry
     convergence has been achieved in 10 iterations
     Forces acting on atoms
     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000
     Total force =     0.000100
     number of scf cycles    =   2
ATOMIC_POSITIONS (angstrom)
!    total energy = -10.2 Ry
     convergence has been achieved in 10 iterations
     Forces acting on atoms
     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000
     Total force =     0.000100
     number of scf cycles    =   3
ATOMIC_POSITIONS (angstrom)
!    total energy = -10.3 Ry
     convergence has been achieved in 10 iterations
     Forces acting on atoms
     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000
     Total force =     0.000100
     bfgs converged in   4 scf cycles and   2 bfgs steps
     JOB DONE.
' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); nchk W24 "걸림: 01_gb_relax"
  # W25–W31 (FX P1-1 · P2-4): 최종좌표 뒤 에너지/힘 · BFGS 총계 누락/0 · 중복 수렴문 · 중간 카운터 불일치 차단 + 단일 SCF 배너 양성
  local F1='     Forces acting on atoms\n     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000\n     Total force =     0.000100\n'
  printf "     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n${F1}     bfgs converged in   1 scf cycles and   0 bfgs steps\nBegin final coordinates\nEnd final coordinates\n!    total energy = -10.0 Ry\n     JOB DONE.\n" > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W25 "걸림: 01_gb_relax"
  printf "     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n${F1}     bfgs converged in   1 scf cycles and   0 bfgs steps\nBegin final coordinates\nEnd final coordinates\n     Forces acting on atoms\n     JOB DONE.\n" > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W26 "걸림: 01_gb_relax"
  printf "     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n${F1}     bfgs converged\n     JOB DONE.\n" > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W27 "걸림: 01_gb_relax"
  printf "     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n${F1}     bfgs converged in   0 scf cycles and   0 bfgs steps\n     JOB DONE.\n" > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W28 "걸림: 01_gb_relax"
  printf "     number of atoms/cell      =            1\n     Self-consistent Calculation\n     convergence has been achieved in 10 iterations\n     convergence has been achieved in 10 iterations\n!    total energy = -10.0 Ry\n${F1}     bfgs converged in   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n" > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W29 "걸림: 01_gb_relax"
  printf "     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n     convergence has been achieved in 10 iterations\n${F1}     bfgs converged in   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n" > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W29b "걸림: 01_gb_relax"
  printf "     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n${F1}     number of scf cycles    =   2\nATOMIC_POSITIONS (angstrom)\n     Self-consistent Calculation\n!    total energy = -10.1 Ry\n     convergence has been achieved in 10 iterations\n${F1}     bfgs converged in   2 scf cycles and   1 bfgs steps\n     JOB DONE.\n" > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W30 "걸림: 01_gb_relax"
  printf '     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n     Forces acting on atoms\n     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000\n     Total force =     0.000100\n     BFGS Geometry Optimization\n     Energy error            =      1.0E-08 Ry\n     bfgs converged in   1 scf cycles and   0 bfgs steps\nBegin final coordinates\nEnd final coordinates\n     JOB DONE.\n' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); nchk W31 "걸림: 01_gb_relax"
  # W31b · W31c (음성): W31 과 같은 출력에서 'bfgs converged' 줄만 빠짐 (.EXIT 로 세운 이완도 JOB DONE 을 찍는다) · 미수렴 문구만 더해짐 → 걸림
  cp "$T/M19/01_gb_relax.out" "$T/w31.out"; sed '/bfgs converged/d' "$T/w31.out" > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W31b "걸림: 01_gb_relax"
  { echo "     convergence NOT achieved after 300 iterations: stopping"; cat "$T/w31.out"; } > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W31c "걸림: 01_gb_relax"
  # W32–W38 (GA P1-1 · P0-1 · P1-2): 중간좌표/카운터 누락 · 단일 헤더 중복 원자힘행/이중 합계/무공백 · 명명 성분 기여 양성 · 최종좌표 뒤 수렴문
  printf "     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n${F1}     number of scf cycles    =   1\n     Self-consistent Calculation\n!    total energy = -10.1 Ry\n     convergence has been achieved in 10 iterations\n${F1}     bfgs converged in   2 scf cycles and   1 bfgs steps\n     JOB DONE.\n" > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W32 "걸림: 01_gb_relax"
  printf "     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n${F1}     BFGS Geometry Optimization\n     Self-consistent Calculation\n!    total energy = -10.1 Ry\n     convergence has been achieved in 10 iterations\n${F1}     bfgs converged in   2 scf cycles and   1 bfgs steps\n     JOB DONE.\n" > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W33 "걸림: 01_gb_relax"
  printf "     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n${F1}     BFGS Geometry Optimization\nATOMIC_POSITIONS (angstrom)\n     Self-consistent Calculation\n!    total energy = -10.1 Ry\n     convergence has been achieved in 10 iterations\n${F1}     bfgs converged in   2 scf cycles and   1 bfgs steps\n     JOB DONE.\n" > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W33b "걸림: 01_gb_relax"
  printf '     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n     Forces acting on atoms\n     atom    1 type  1   force = 0.0001 0.0 0.0\n\n     atom    1 type  1   force = 0.0050 0.0 0.0\n     Total force = 0.0050\n     bfgs converged in   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W34 "걸림: 01_gb_relax"
  printf '     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n     Forces acting on atoms\n     atom    1 type  1   force = 0.0001 0.0 0.0\n     Total force = 0.0001\n     atom    1 type  1   force = 0.0050 0.0 0.0\n     Total force = 0.0050\n     bfgs converged in   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W35 "걸림: 01_gb_relax"
  printf '     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n     Forces acting on atoms\n     atom    1 type  1   force = 0.0001 0.0 0.0\n     atom    1 type  1   force = 0.0050 0.0 0.0\n     Total force = 0.0050\n     bfgs converged in   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W36 "걸림: 01_gb_relax"
  printf '     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n     Forces acting on atoms\n     atom    1 type  1   force = 0.0001 0.0 0.0\n\n     The non-local contrib.  to forces\n     atom    1 type  1   force = 0.0500 0.0 0.0\n     Total force = 0.0001\n     bfgs converged in   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); nchk W37 "걸림: 01_gb_relax"
  printf "     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n${F1}     bfgs converged in   1 scf cycles and   0 bfgs steps\nBegin final coordinates\nEnd final coordinates\n     convergence has been achieved in 10 iterations\n     JOB DONE.\n" > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W38 "걸림: 01_gb_relax"
  # W39–W48 (GD P0-1 · P1-1): Writing/BFGS 뒤 여분 힘행 · nat+1 · 기여도 전 주힘 누락 · 주힘 누락 · Total force 누락/NaN/노름 불일치 · 이중 bfgs failed 차단 + 2원자 기여도 양성
  printf '     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n     Forces acting on atoms\n     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000\n     Total force =     0.000100\n     Writing all to output data dir ./tmp/\n     atom    1 type  1   force =     0.00500000    0.00000000    0.00000000\n     Total force =     0.005000\n     bfgs converged in   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W39 "걸림: 01_gb_relax"
  printf '     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n     Forces acting on atoms\n     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000\n     Total force =     0.000100\n     BFGS Geometry Optimization\n     atom    1 type  1   force =     0.00500000    0.00000000    0.00000000\n     Total force =     0.005000\n     bfgs converged in   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W40 "걸림: 01_gb_relax"
  printf '     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n     Forces acting on atoms\n     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000\n     atom    2 type  1   force =     0.00000000    0.00000000    0.00000000\n     Total force =     0.000100\n     bfgs converged in   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W41 "걸림: 01_gb_relax"
  printf '     number of atoms/cell      =            2\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n     Forces acting on atoms\n     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000\n     The non-local contrib.  to forces\n     atom    1 type  1   force =     0.05000000    0.00000000    0.00000000\n     atom    2 type  1   force =     0.00000000    0.00000000    0.00000000\n     Total force =     0.000100\n     bfgs converged in   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W42 "걸림: 01_gb_relax"
  printf '     number of atoms/cell      =            2\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n     Forces acting on atoms\n     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000\n     Total force =     0.000100\n     bfgs converged in   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W43 "걸림: 01_gb_relax"
  printf '     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n     Forces acting on atoms\n     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000\n     bfgs converged in   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W44 "걸림: 01_gb_relax"
  printf '     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n     Forces acting on atoms\n     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000\n     Total force =     NaN\n     bfgs converged in   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W45 "걸림: 01_gb_relax"
  printf '     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n     Forces acting on atoms\n     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000\n     Total force =     0.003100\n     bfgs converged in   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W46 "걸림: 01_gb_relax"
  printf '     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n     Forces acting on atoms\n     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000\n     Total force =     0.000100\n     bfgs converged in   1 scf cycles and   0 bfgs steps\n     bfgs failed after   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W47 "걸림: 01_gb_relax"
  printf '     number of atoms/cell      =            2\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n     Forces acting on atoms\n     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000\n     atom    2 type  1   force =     0.00000000    0.00000000    0.00000000\n     The non-local contrib.  to forces\n     atom    1 type  1   force =     0.05000000    0.00000000    0.00000000\n     atom    2 type  1   force =     0.00000000    0.00000000    0.00000000\n     The ionic contribution  to forces\n     atom    1 type  1   force =    -0.04990000    0.00000000    0.00000000\n     atom    2 type  1   force =     0.00000000    0.00000000    0.00000000\n     Total force =     0.000100\n     bfgs converged in   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); nchk W48 "걸림: 01_gb_relax"
  # W49–W57 (GG P1-1 · P2): 힘 블록 전체 누락(relax/tprnfor scf) · 헤더 nat 누락/입력 nat 불일치 · V3b(tprnfor 미선언) 양성 · 이중공백/대문자 bfgs failed · bfgs steps>scf/nstep 차단
  printf '     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n     bfgs converged in   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n' > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W49 "걸림: 01_gb_relax"
  printf "     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n${F1}     bfgs converged in   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n" > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W50 "걸림: 01_gb_relax"
  mkdir -p "$T/GGW"
  printf "&CONTROL\n    calculation = 'relax'\n    tprnfor     = .true.\n    nstep       = 1\n/\n&SYSTEM\n    nat         = 2\n/\n" > "$T/GGW/01_gb_relax.in"
  echo "RC=0 WALL_S=10" > "$T/GGW/done.txt"
  printf "     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n${F1}     bfgs converged in   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n" > "$T/GGW/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/GGW main 1); chk W51 "걸림: 01_gb_relax"
  printf "     number of atoms/cell      =            2\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n     Forces acting on atoms\n     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000\n     atom    2 type  1   force =     0.00000000    0.00000000    0.00000000\n     Total force =     0.000100\n     number of scf cycles    =   1\nATOMIC_POSITIONS (angstrom)\n     Self-consistent Calculation\n!    total energy = -10.1 Ry\n     convergence has been achieved in 10 iterations\n     Forces acting on atoms\n     atom    1 type  1   force =     0.00010000    0.00000000    0.00000000\n     atom    2 type  1   force =     0.00000000    0.00000000    0.00000000\n     Total force =     0.000100\n     bfgs converged in   2 scf cycles and   2 bfgs steps\n     JOB DONE.\n" > "$T/GGW/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/GGW main 1); chk W57 "걸림: 01_gb_relax"
  mkdir -p "$T/GGS"
  printf "&CONTROL\n    calculation = 'scf'\n    tprnfor     = .true.\n/\n&SYSTEM\n    nat         = 1\n/\n" > "$T/GGS/01_scf.in"
  echo "RC=0 WALL_S=10" > "$T/GGS/done.txt"
  printf '     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n     JOB DONE.\n' > "$T/GGS/01_scf.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/GGS main 1); chk W52 "걸림: 01_scf"
  printf "&CONTROL\n    calculation = 'scf'\n/\n&SYSTEM\n    nat         = 1\n/\n" > "$T/GGS/01_scf.in"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/GGS main 1); nchk W53 "걸림: 01_scf"
  printf "     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n${F1}     bfgs converged in   1 scf cycles and   0 bfgs steps\n     bfgs  failed after   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n" > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W54 "걸림: 01_gb_relax"
  printf "     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n${F1}     bfgs converged in   1 scf cycles and   0 bfgs steps\n     BFGS failed after   1 scf cycles and   0 bfgs steps\n     JOB DONE.\n" > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W55 "걸림: 01_gb_relax"
  printf "     number of atoms/cell      =            1\n     Self-consistent Calculation\n!    total energy = -10.0 Ry\n     convergence has been achieved in 10 iterations\n${F1}     bfgs converged in   1 scf cycles and 999 bfgs steps\n     JOB DONE.\n" > "$T/M19/01_gb_relax.out"
  out=$(FAKE_Q="" VERDICT=gates RUN=$T/M19 main 1); chk W56 "걸림: 01_gb_relax"
  # F 폴더 없음
  out=$(FAKE_Q="LZO_gap PENDING · 경과 0:00 / 한도 4:00:00 · (Resources)" RUN=$T/none main 1); chk F "아직 없음"
  rm -rf "$T"; echo "selftest ${ok}/$((ok+bad))"; [ $bad = 0 ]
}

case ${1:-} in
  --selftest) selftest;;
  ''|-h|--help) sed -n '2,15p' "$0";;
  *) main "$1";;
esac
