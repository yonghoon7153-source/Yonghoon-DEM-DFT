Attack review of preregistration_draft_v2.md (Wave 1H s202 f_AM cause diagnosis) - synthetic inputs only.
ref/   copy of the reviewed folder (claude/stoic-knuth-NObVQ ffd9a3ad8)
logic/ text_vs_code.py (tables read from the document vs the reference rules) · hand.py (hand-solvable inputs) · joint_knife.py (both rules, both seeds near thresholds)
beds/  mybeds.py (my weights and AM point layers) · b2 phase sweep · b3 scale and shift sensitivity · b4 planted-cause power · b5 / b10 class (iii) best case and sweep · b6 class (i) · b7 the phase tag · b8 false contact signals · b9 rep + geo = total and three pure changes
mut/   mutants.py (87) · run_mut.py · mut_log.txt
toy/   toy2d.py (my 2D solver with the producer's lid rule) · t2_bed.py runs · t7_named.py -> t7.txt (only the grid differs) · t4_shift.py -> shift_c12_s1.txt (only the lid phase differs) · repeat.txt
light re-run: bash rerun.sh   (toy needs numba: venv/)
