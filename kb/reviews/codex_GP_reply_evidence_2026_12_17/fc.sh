#!/usr/bin/env bash
set -euo pipefail
base=$PWD
d=$(mktemp -d); echo "$d" > harness_path
v=$VIRTUAL_ENV
echo "py=$(python -V)"
s=$base/source/tools/wad
h=$base/refdocs/kb/reviews/codex_GL_evidence_2026_12_16/harness
U=$d/umafix
V=$d/umafix2
C=$d/cfg
mkdir -p "$U/ckpt/small" "$U/ckpt/small_jd32" "$V/ckpt/"{lmax3,nonjd64,omegacfg} "$C"
py=$(python -c 'import sys;print("python%d.%d"%sys.version_info[:2])')
for x in "$h"/{v1,v2,fairchem_configs_2.21.0}/*.txt; do
 case "$x" in */v1/*) q=$U;; */v2/*) q=$V;; *) q=$C;; esac
 sed -e "s|@U1@|$U|g;s|@U2@|$V|g;s|@VENV@|$v|g;s|@CFGDIR@|$C|g;s|lib/python3.11/|lib/$py/|g" "$x" > "$q/$(basename "$x" .txt)"
done
cd "$d"
S=$U/ckpt/small/uma-s-1p1.pt
python "$U/build_synth_ckpt.py" --cfgdir "$C" --size small --out "$S"
python "$U/mk_jd32_variant.py" "$S" "$U/ckpt/small_jd32/uma-s-1p1.pt"
python "$V/build_variants.py" lmax3 --out "$V/ckpt/lmax3/uma-s-1p1.pt"
python "$V/build_variants.py" nonjd64 --src "$S" --out "$V/ckpt/nonjd64/uma-s-1p1.pt"
python "$V/build_dcp_ckpt.py" "$S" "$V/ckpt/omegacfg/uma-s-1p1.pt"
cases="a_jd_outside,aux_sha_mismatch,b_pkg_other,bound_positive_preseal,c_ckpt_in_pkg,d2_aux_swap_between,d3_wigner_tamper,d_aux_tamper,e_second_ckpt,ema_model_ambiguity,f1_sym_out_to_pkg_other,f1b_sym_out_to_pkg_jd,f2_pkg_jd_to_out,g_raw_open_other_pt,jd3,jd_bind_jd32,jd_ulp_bind,jd_ulp_preseal,lookalike,nonjd64,nonjd_upcast_preseal,noquat,omegacfg_preseal,plain_dict_top,positive,positive_preseal,version_other"
bash "$V/run_all2.sh" GL "$s" "$cases"
python "$V/check_cases2.py" "$V/runs/GL"
