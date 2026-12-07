"""agy W23B-1207 조건 1 (c) · W23B-P204 — 재확정 요약에서 범주 칸만 뽑는다 (판정 지표 · 수치 차이 값은 출력하지 않음).
사용: python3 -I w23_cond1c.py <새 출력 폴더>/wad_followup_refinalized_summary.json"""
import json, sys
d = json.load(open(sys.argv[1], encoding='utf-8'))
print("status =", d.get("status"), "· n_verified_arms =", d.get("n_verified_arms"), "· lammps_runs =", d.get("lammps_runs"))
sr = d.get("source_run") or {}
print("source_run.tree_unchanged =", sr.get("tree_unchanged"), "· source_run.status =", sr.get("status"))
print("8B1 regeneration_crosscheck_copied_arms =", json.dumps(d.get("regeneration_crosscheck_copied_arms"), ensure_ascii=False, sort_keys=True))
pa = ((d.get("w23_02b_sensitivity") or {}).get("per_arm")) or {}
bad = 0
for cid, v in sorted(pa.items()):
    cs = v.get("categorical_same") or {}
    lv = v.get("last_variant_early_stop_replay") or {}
    pcm = cs.get("peel_completion_mode")
    ok = (v.get("computed") is True) and pcm is True and all(cs.get(k) is True for k in cs)
    bad += (not ok)
    print(f"{cid:34s} computed={v.get('computed')} dups={v.get('n_boundary_dups')}/{v.get('n_boundary_dups_with_difference')} peel_mode_same={pcm} all_cat_same={all(cs.get(k) is True for k in cs) if cs else None} last_mode={lv.get('mode')} {'' if ok else '◀ 확인'}")
print(f"per_arm = {len(pa)} · 확인 필요 = {bad}")
