#!/bin/bash
# Repeats every finding of REPORT.md, one compute thread, no GPU.  About 2.5 hours in all.
#   TIPY   python with Taichi 1.7.3 and NumPy      SCIPY   python with NumPy and SciPy
#   bash run_all.sh            everything          bash run_all.sh a8 a9      only these
set -u
cd "$(dirname "$0")"
TIPY=${TIPY:-python}; SCIPY=${SCIPY:-python3}
export TI_SKIP_VERSION_CHECK=ON OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p out states
want() { [ ${#ONLY[@]} -eq 0 ] && return 0; for k in "${ONLY[@]}"; do [ "$k" = "$1" ] && return 0; done; return 1; }
ONLY=("$@")
ti() { echo "== $*"; "$TIPY" -W ignore "$@" 2>&1 | grep -v "^\[Taichi\]"; }
sc() { echo "== $*"; "$SCIPY" -W ignore "$@"; }

# lid program, states, receipts (EV2A-01, 03, 06, 07, 11)
want a8  && { ti a8_cli.py; ti a8_steps.py; }
# pure SE through the tool (EV2A-10)
want a13 && ti a13_pure_se.py
# the opening against the locked program (EV2A-02) and the old rule on another bed
want a9  && ti a9_old_hold.py
# colours and lists of the planned beds (EV2A-05)
want a7  && { sc a7_bed_counts.py --seed 101 --height 9.2 --out out/a7_s101_h9.2.json; for s in 202 303; do sc a7_bed_counts.py --seed $s --height 9.2 --cells --colours-at 8 --out out/a7_s${s}_h9.2.json; done
              sc a7_bed_counts.py --seed 202 --height 10.0 --cells --colours-at 8 --out out/a7_s202_h10.0.json; ti a7_check.py; }
# thin SE at a wall (EV2A-04), faces opened and closed (EV2A-14)
want a2  && { for w in mirror local_gap; do ti a2_leak.py --wall $w --stop 0.8 --hold 4000; done; sc a2_lead_direction.py; ti a2_reopen.py; }
want a10 && { ti a10_film.py --cells 8 --wall mirror; ti a10_film.py --cells 8 --wall local_gap; ti a10_film.py --cells 10 --wall mirror; ti a10_film.py --cells 12 --wall mirror; }
# forces against finite elements (EV2A-13)
want a1  && { sc fe_plastic.py --rigid inf --mu 0 --mesh 20 --to 0.12 --step 0.01 --yield-gpa 3 --e 1 --nu 0.25 --pen 1000 --out out/fe_elastic_check.json; sc a1_elastic_check.py
              sc fe_plastic.py --rigid inf --mu 0 --mesh 16 --to 0.40 --out out/fe_flat_m16.json; sc fe_plastic.py --rigid inf --mu 0 --mesh 26 --to 0.40 --out out/fe_flat_m26.json
              sc fe_plastic.py --rigid 6 --mu 0.25 --mesh 16 --to 0.40 --out out/fe_r6_mu25_m16.json; sc fe_plastic.py --rigid 6 --mu 0.25 --mesh 26 --to 0.40 --out out/fe_r6_mu25_m26.json
              ti a1_force.py --kind wall --cells 8; for c in 8 12 14; do ti a1_force.py --kind sese --cells $c; ti a1_force.py --kind amse --cells $c; done; sc a1_table.py; ti a1b_tilt.py --cells 8; }
# lattice pressed until no pore is left: volumes, solid fraction (EV2A-09), energy of the mirror wall (EV2A-12)
want a3  && { for w in mirror local_gap; do for c in 8 12; do ti a3_closure.py --cells $c --wall $w --save; done; done; ti a3_closure.py --cells 8 --wall local_gap --tip 0 --tag _tip0; ti a3_closure.py --cells 16 --to 0.6 --wall mirror
              ti a3_closure.py --cells 8 --layers 3 --to 1.0 --wall mirror; sc a3_table.py; sc a3_overlap.py states/a3_*.npz | tee out/a3_overlap.txt; }
want a4  && ti a4_nodes.py
# held beds (EV2A-08), wall friction (EV2A-15)
want a5  && { ti a5_rest.py --wall mirror --steps 20000; ti a5_rest.py --wall local_gap --steps 20000 --porosity 0.2308; }
want a11 && ti a11_wall_friction.py
want a12 && { ti a12_hold.py mirror; ti a12_hold.py local_gap; }
exit 0
