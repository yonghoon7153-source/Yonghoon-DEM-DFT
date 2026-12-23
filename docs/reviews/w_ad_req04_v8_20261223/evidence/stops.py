#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v8 제안의 두 물음 — 작은 침대 (구 200 개 · 상자 5 µm · 등록하지 않은 시드 · 등록 속도).  등록 침대의 결과가 아니다.

    python3 stops.py <실행본> <폴더> <시드,…>          # 이미 끝난 침대가 그 폴더에 있으면 다시 돌리지 않고 읽는다

① 20 · 100 MPa 에서 멈췄다 250 MPa 로 간 침대 ↔ 곧장 250 MPa 로 누른 침대 · 멈춘 20 MPa ↔ 20 MPa 까지만 누른 침대 (v7.2 의 속도 · 감쇠)
   쌍둥이 = 곧장 누른 침대에서 구 하나만 10⁻⁹ µm 옮긴 것: 셈의 잡음만으로 접촉이 달라지는지 본다
   분포가 같은가 = 면 몫 (전 면) 의 두 누적 분포가 가장 벌어진 만큼 (0 = 같다 · 분포 자체는 찍지 않는다) · 잣대 = 시드가 다른 두 침대 사이의 벌어짐
② 끝에서 끝까지: 누르기 → 입계 면 → 몫 → 표 — 점검만 찍는다 (분포는 찍지 않는다)
"""
import bisect
import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts"))
import req04_f0_runner as R  # noqa: E402
import req04_v8_press as P  # noqa: E402

LMP, OUT = sys.argv[1], Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
say = lambda *x: print(*x, flush=True)  # noqa: E731
s0_pack = R.s0_pack


def nudged(*a, **k):
    start, s0 = s0_pack(*a, **k)
    i = min(start)
    start[i] = (start[i][0] + 1.0e-9,) + tuple(start[i][1:])
    return start, s0


def bed(name, seed, stages, damp_like=400):
    folder, t = OUT / f"s{seed}_{name}", time.time()
    if not (folder / "press.json").exists():
        num = P.small_numbers(200, 5.0)
        ctx = R.Context("f03", "demo", num, R.demo_choices(), LMP, R.new_folder(folder), 2.0, 4.0)
        P.press_bed(ctx, ctx.folder, seed, [], stages, damp_like)
    out = json.loads((folder / "press.json").read_text(encoding="utf-8"))
    say(f"  [{name} · 시드 {seed}] 걸음 {out['steps']} · {max(out['seconds_at_stop'].values()):.0f} 초 · 유지 " + " · ".join(f"{h['P_MPa']:g} MPa {'넘음' if h['in_band'] and h['quiet'] else '못 넘음'} ({h['P_min_MPa'] / h['P_MPa']:.4f}–{h['P_max_MPa'] / h['P_MPa']:.4f})" for h in out["holds"]))
    return folder, {s["P_MPa"]: s for s in out["states"]}


def compare(word, a, b, stop):
    (fa, sa), (fb, sb) = a, b
    x, y = sa[stop], sb[stop]
    (A, ca, _), (B, cb, _) = P.read_state(fa, stop), P.read_state(fb, stop)
    pa, pb = ({(i, j): math.sqrt(q / math.pi) for i, j, _, F, q in c if F > 0.0} for c in (ca, cb))
    both = sorted(pb[k] / pa[k] for k in pa if k in pb and pa[k] > 0.0)
    far = max(R._norm(R.minimum_image(tuple(A[i][k] - B[i][k] for k in range(3)), 5.0, 5.0)) for i in A)
    say(f"  {word} · {stop:g} MPa: 충전율 (질량) {x['density_mass']:.4f} ↔ {y['density_mass']:.4f} · (합집합) {x['density_union']['phi']:.4f} ↔ {y['density_union']['phi']:.4f} · 옆 압력 {x['p_vir_xx_yy_zz_MPa'][0]:.1f} ↔ {y['p_vir_xx_yy_zz_MPa'][0]:.1f} MPa"
        f" · 미는 쌍 {len(pa)} ↔ {len(pb)} · 둘 다 있는 쌍 {len(both) / len(pa):.1%} · 그 반지름 비 중앙 {both[len(both) // 2]:.4f} (p5–p95 {both[len(both) // 20]:.3f}–{both[-len(both) // 20 - 1]:.3f}) · 가장 멀리 어긋난 구 {far:.3f} µm")


def shares(folder, stop):
    return [r["share"] for r in P.faces_of(folder, stop)["rows"]]


def apart(a, b):
    """두 누적 분포의 최대 차이."""
    a, b, worst = sorted(a), sorted(b), 0.0
    for x in set(a) | set(b):
        worst = max(worst, abs(bisect.bisect_right(a, x) / len(a) - bisect.bisect_right(b, x) / len(b)))
    return worst


kept = {}
for seed in (int(x) for x in sys.argv[3].split(",")):
    say(f"■ 시드 {seed}")
    staged = bed("멈추며", seed, [(20, 0.2), (100, 0.5), (250, 0.5)])
    straight = bed("곧장", seed, [(250, 0.5)])
    only = bed("20만", seed, [(20, 0.2)], 10)
    R.s0_pack = nudged
    twin = bed("쌍둥이", seed, [(250, 0.5)])
    R.s0_pack = s0_pack
    compare("멈추며 ↔ 곧장", staged, straight, 250)
    compare("쌍둥이 ↔ 곧장", twin, straight, 250)
    compare("멈추며 ↔ 20 까지만", staged, only, 20)
    kept[seed] = {("멈추며", 250): shares(staged[0], 250), ("곧장", 250): shares(straight[0], 250), ("멈추며", 20): shares(staged[0], 20), ("20만", 20): shares(only[0], 20)}
    say(f"  분포의 벌어짐: 멈추며 ↔ 곧장 · 250 MPa = {apart(kept[seed]['멈추며', 250], kept[seed]['곧장', 250]):.3f} · 멈추며 ↔ 20 까지만 · 20 MPa = {apart(kept[seed]['멈추며', 20], kept[seed]['20만', 20]):.3f}")
    for stop in (20, 100, 250):
        r = P.faces_of(staged[0], stop)
        c = r["check"]
        say(f"  끝까지 {stop} MPa: 면 {c['n_faces']} · 부피 닫힘 {c['volume_closure']:.0e} · 칸 닫힘 {c['cell_closure_max']:.0e} · 판 {c['plate_area_closure']:.0e} · 자름면 {c['cut_plane_worst']:.0e} · 표 {r['n_rows_table']} 줄 · 걸린 점검 {c['failed'] or 0}"
            f" · 접촉 {r['info']['n_contact']} (면 없는 접촉 {r['info']['n_contact_without_face']} · 면적 0 인 쌍 {r['info']['n_force_without_area']}) · a/R > 0.8 인 면 {sum(x['wide'] for x in r['rows'])} · {r['seconds']} 초")
if len(kept) > 1:
    (a, x), (b, y) = list(kept.items())[:2]
    say(f"■ 잣대 — 시드 {a} ↔ {b}: " + " · ".join(f"{name} {stop} MPa = {apart(x[name, stop], y[name, stop]):.3f}" for name, stop in x))
