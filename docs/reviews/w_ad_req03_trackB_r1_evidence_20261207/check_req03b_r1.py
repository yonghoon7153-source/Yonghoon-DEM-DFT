#!/usr/bin/env python3
"""REQ03B r1 확인 스크립트 — 요청문_03 트랙 B 사전등록 초안 r1 (결과 0 건 · 시뮬레이션 0 걸음).

읽기만 한다 (파일 쓰기 · 하위 프로세스 · 네트워크 없음 · 표준 라이브러리만):
  - docs/reviews/agy_req03_trackB_evidence_20261206/canepa_li6ps5cl_snapshot.json  (agy 스냅숏 · 고치지 않음)
  - docs/reviews/dft_carbon_peel_front_20261130/stepB3_lammps_bpm_summary.json      (B3 실측)
  - docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md                         (r1 초안)

명령 (리포 맨 위에서):
  python3 -I -B docs/reviews/w_ad_req03_trackB_r1_evidence_20261207/check_req03b_r1.py

절:
  §0 입력 sha256
  §1 입방 대칭 산술 — 법선 축 180° 회전의 Σ · 최소 방위차 · O / T(Td 회전) 소속 · 이상 PS4 무늬
  §2 agy 스냅숏 Table S3 11 행 — θ_GB 거름 + PS4 무늬로 고른 입방 면 = agy 판별 면인지 · 경계 종류
  §3 개수 · 범위 · I5 비 · ISIF 면적 차 · 표에 없는 종결
  §4 r1 초안 §2-0 표 ↔ 스냅숏 대조 (행마다)
  §5 사상 식 (a 0.10 · 0.25 · 0.40) · a < R · r0 · K_BPM/K_punch 비
  §6 T8 주기 (두 입자 자유 ↔ 입자 1 고정) · T3/T7 조건
  §7 운동학 모형 (u_s = |r| α) 을 B3_3 · B3_4 실측으로 확인 → T5 (r1 기하) 참고 예측
  §8 T4 정확값 · A2 3 등분 · Jensen
  §9 집합체 dt 어림
  §10 r1 초안 글자 대조 (값 · 옛 문장 표지)
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import re
import sys
from pathlib import Path

EV_A2_TO_JM2 = 16.02176634

N_OK = 0
N_FAIL = 0


def chk(label: str, cond: bool, extra: str = "") -> None:
    global N_OK, N_FAIL
    if cond:
        N_OK += 1
        print(f"[OK]   {label}" + (f" — {extra}" if extra else ""))
    else:
        N_FAIL += 1
        print(f"[FAIL] {label}" + (f" — {extra}" if extra else ""))


# ---------------------------------------------------------------- 입방 대칭 도구
def matmul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def det3(m):
    return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
            - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
            + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))


def cube_rotations():
    out = []
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product([1, -1], repeat=3):
            m = [[0] * 3 for _ in range(3)]
            for i in range(3):
                m[i][perm[i]] = signs[i]
            if det3(m) == 1:
                out.append(m)
    return out


TET = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]   # PS4 P–S 방향 (F-43m 한 방위)


def apply(m, v):
    return tuple(sum(m[i][j] * v[j] for j in range(3)) for i in range(3))


O_GROUP = cube_rotations()
T_GROUP = [m for m in O_GROUP if set(apply(m, v) for v in TET) == set(TET)]


def c2(n):
    nn = sum(x * x for x in n)
    return [[(2.0 * n[i] * n[j] / nn - (1.0 if i == j else 0.0)) for j in range(3)] for i in range(3)]


def rot_angle(m):
    tr = m[0][0] + m[1][1] + m[2][2]
    return math.degrees(math.acos(max(-1.0, min(1.0, (tr - 1.0) / 2.0))))


def in_group(m, group, tol=1e-9):
    return any(all(abs(m[i][j] - s[i][j]) < tol for i in range(3) for j in range(3)) for s in group)


def sigma_csl(n):
    s = sum(x * x for x in n)
    while s % 2 == 0:
        s //= 2
    return s


def disorientation_c2(n):
    r = c2(n)
    return min(rot_angle(matmul(s, r)) for s in O_GROUP)


def ps4_patterns(fam):
    """한 입방 면 무리 {hkl} 의 모든 동치 법선에 대한 PS4 |cos| 정렬 무늬 집합."""
    out = set()
    for perm in itertools.permutations(fam):
        for s in itertools.product([1, -1], repeat=3):
            n = tuple(perm[i] * s[i] for i in range(3))
            nn = math.sqrt(sum(x * x for x in n))
            if nn == 0:
                continue
            p = tuple(sorted(round(abs(sum(n[i] * b[i] for i in range(3))) / (nn * math.sqrt(3.0)), 9) for b in TET))
            out.add(p)
    return out


def families(maxi=5):
    fams = []
    for h in range(0, maxi + 1):
        for k in range(0, h + 1):
            for l in range(0, k + 1):
                if (h, k, l) == (0, 0, 0):
                    continue
                if math.gcd(math.gcd(h, k), l) != 1:
                    continue
                fams.append((h, k, l))
    return fams


def fam_str(f):
    return "{" + "".join(str(x) for x in f) + "}"


def main() -> int:
    here = Path(__file__).resolve().parent
    repo = here.parents[2]
    snap_p = repo / "docs" / "reviews" / "agy_req03_trackB_evidence_20261206" / "canepa_li6ps5cl_snapshot.json"
    b3_p = repo / "docs" / "reviews" / "dft_carbon_peel_front_20261130" / "stepB3_lammps_bpm_summary.json"
    doc_p = repo / "docs" / "reviews" / "w_ad_req03_trackB_prereg_draft_20261206.md"

    print("=" * 78)
    print("REQ03B r1 확인 스크립트 (트랙 B 사전등록 초안 r1 · 시뮬레이션 0 걸음)")
    print("=" * 78)

    # ------------------------------------------------------------ §0
    print("\n§0 입력")
    for p in (snap_p, b3_p, doc_p):
        b = p.read_bytes()
        print(f"  {p.relative_to(repo).as_posix()}  sha256 {hashlib.sha256(b).hexdigest()}  bytes {len(b)}")
    snap = json.loads(snap_p.read_text(encoding="utf-8"))
    b3 = {x["case_id"]: x for x in json.loads(b3_p.read_text(encoding="utf-8"))}
    doc = doc_p.read_text(encoding="utf-8")
    print(f"  스냅숏 원천 = {snap['source_repo']} 판 {snap['source_commit_sha'][:12]} · 입계 JSON {snap['n_gb_json']} · 입계 CIF {snap['n_gb_cif_present']} · 빠진 CIF {snap['missing_gb_cif']}")

    # ------------------------------------------------------------ §1
    print("\n§1 입방 대칭 산술 (회전 24 · Td 회전 부분군 12)")
    chk("입방 회전군 O = 24 · Td 회전 부분군 T = 12", len(O_GROUP) == 24 and len(T_GROUP) == 12,
        f"O {len(O_GROUP)} · T {len(T_GROUP)}")
    expect = {(1, 0, 0): (1, 0.0, True, True), (1, 1, 0): (1, 0.0, True, False),
              (1, 1, 1): (3, 60.0, False, False), (2, 1, 0): (5, 36.8699, False, False),
              (5, 1, 0): (13, 22.6199, False, False), (3, 1, 0): (5, 36.8699, False, False),
              (4, 1, 0): (17, 28.0725, False, False)}
    for n, (s_e, th_e, in_o, in_t) in expect.items():
        r = c2(n)
        s = sigma_csl(n)
        th = disorientation_c2(n)
        io, it = in_group(r, O_GROUP), in_group(r, T_GROUP)
        nn = math.sqrt(sum(x * x for x in n))
        pat = sorted(abs(sum(n[i] * b[i] for i in range(3))) / (nn * math.sqrt(3.0)) for b in TET)
        kind = ("병진 (C2 ∈ Td)" if it else "극성 반전 (C2 ∈ O · ∉ Td)") if io else "CSL 비틀림"
        chk(f"180° about {fam_str(n)}: Σ{s} · θ {th:.4f}° · {kind}",
            s == s_e and abs(th - th_e) < 1e-3 and io == in_o and it == in_t,
            "PS4 |cos| " + str([round(x, 4) for x in pat]))

    # ------------------------------------------------------------ §2
    print("\n§2 agy 스냅숏 Table S3 11 행 — θ_GB (±3°) 거름 + PS4 무늬 최근접 (h,k,l ≤ 5 전수)")
    fams = families(5)
    fpat = {f: ps4_patterns(f) for f in fams}
    fth = {f: disorientation_c2(f) for f in fams}
    rows = [e for e in snap["entries"] if e["table_s3"] is not None]
    chk("Table S3 행 수 = 11", len(rows) == 11, str(len(rows)))
    derived = {}
    min_margin = 1e9
    for e in rows:
        meas = sorted(e["ps4_abs_cos_theta_z"])
        tg = e["gb_P_misorientation_deg"]

        def dist(f):
            return min(math.sqrt(sum((a - b) ** 2 for a, b in zip(meas, p))) for p in fpat[f])

        cands = sorted((dist(f), f) for f in fams if abs(fth[f] - tg) <= 3.0)
        best = cands[0][1]
        margin = cands[1][0] / cands[0][0] if len(cands) > 1 else float("inf")
        min_margin = min(min_margin, margin)
        ps4_only = sorted((dist(f), f) for f in fams)[0][1]
        agy_f = tuple(sorted(e["true_cubic_family"], reverse=True))
        r = e["ps4_lo_hi_rmsd"]
        s = sigma_csl(best)
        if s == 1:
            kind = "병진" if r["Identity"] < r["Inversion"] else "극성 반전"
        else:
            kind = "CSL 비틀림"
        derived[(e["xie_miller"], e["table_s3"]["env"])] = dict(
            fam=best, kind=kind, sigma=s, th=round(fth[best], 2), thgb=tg,
            sig=e["table_s3"]["sigma_tab"], gam=e["table_s3"]["gamma_tab"], w=e["table_s3"]["W_ad_tab"],
            name=e["name"])
        chk(f"{e['name']:10s} {e['table_s3']['env']:6s} → {fam_str(best)} Σ{s} θ {fth[best]:.2f}° · θ_GB {tg:.2f}° · {kind}",
            best == agy_f and s == e["true_cubic_sigma_csl"] and abs(fth[best] - e["true_cubic_theta_deg"]) < 0.01,
            f"agy {fam_str(agy_f)} · 둘째 후보 거리비 {margin:.2f} · PS4 무늬만 = {fam_str(ps4_only)}")
    chk("θ_GB 거름 뒤 둘째 후보와 거리비 ≥ 2.3 (11 행 모두)", min_margin >= 2.3, f"최소 {min_margin:.2f}")
    e230 = next(e for e in rows if e["name"] == "230_0.05")
    meas = sorted(e230["ps4_abs_cos_theta_z"])
    d230 = sorted((min(math.sqrt(sum((a - b) ** 2 for a, b in zip(meas, p))) for p in fpat[f]), f) for f in fams)
    chk("PS4 무늬만으로는 (230) 을 {510} 으로 못 고른다 (θ_GB 거름이 필요)", d230[0][1] != (5, 1, 0),
        "최근접 " + ", ".join(f"{fam_str(f)} {d:.4f}" for d, f in d230[:3])
        + f" · {{510}} {next(d for d, f in d230 if f == (5, 1, 0)):.4f}")

    # ------------------------------------------------------------ §3
    print("\n§3 개수 · 범위 · I5 · ISIF 면적 · 표에 없는 종결")
    stoich = [v for k, v in derived.items() if k[1] == "stoich"]
    high = [v for v in derived.values() if v["sigma"] > 1]
    chk("화학량론 셋 = 모두 Σ1 (고각 0/3)", len(stoich) == 3 and all(v["sigma"] == 1 for v in stoich),
        ", ".join(f"{v['name']} Σ{v['sigma']}" for v in stoich))
    chk("고각 (Σ > 1) = 4 행 · 모두 비화학량론", len(high) == 4 and all(k[1] != "stoich" for k, v in derived.items() if v["sigma"] > 1),
        ", ".join(f"{v['name']} Σ{v['sigma']}" for v in high))
    w_s1 = [v["w"] for v in derived.values() if v["sigma"] == 1]
    chk("Σ1 안의 W_ad 범위 = 0.11–1.02", (min(w_s1), max(w_s1)) == (0.11, 1.02), f"{min(w_s1)}–{max(w_s1)} · {len(w_s1)} 행")
    w_all = [v["w"] for v in derived.values()]
    print(f"  A1 평균 {sum(v['w'] for v in stoich) / 3:.6f} · A3 평균 {sum(w_all) / len(w_all):.6f}")
    e111 = next(e for e in rows if e["name"] == "111_0.45")
    e110 = next(e for e in rows if e["name"] == "110_0.47")
    g110 = 2 * e111["gamma_eV_A2"] * EV_A2_TO_JM2
    g100 = 2 * e110["gamma_eV_A2"] * EV_A2_TO_JM2
    r_lo, r_hi = min(g110, 0.44) / 0.37, max(g110, 0.44) / 0.37
    r2_lo, r2_hi = min(g100, 0.74) / 0.53, max(g100, 0.74) / 0.47
    chk("I5 입방 {110}: Xie 2γ (0.44 · 저장소) ↔ Pustorino 0.37 = 1.16–1.19 배",
        abs(r_lo - 1.16) < 0.006 and abs(r_hi - 1.19) < 0.006, f"저장소 2γ {g110:.3f} · {r_lo:.3f}–{r_hi:.3f}")
    chk("I5 입방 {100}: Xie 2γ (0.74 · 저장소) ↔ Pustorino 쌍 0.47 (외삽 0.53) = 1.40–1.58 배",
        abs(r2_lo - 1.40) < 0.006 and abs(r2_hi - 1.58) < 0.006, f"저장소 2γ {g100:.3f} · {r2_lo:.3f}–{r2_hi:.3f}")
    for nm, exp_da, exp_w in [("02-1_0.22", -1.3, 0.492), ("11-1_0.35", -6.4, 0.780),
                              ("11-1_0.48", -5.8, 0.723), ("20-1_0.13", -3.7, 1.071)]:
        e = next(x for x in rows if x["name"] == nm)
        da = (e["area_gb_A2"] - e["area_slab_A2"]) / e["area_slab_A2"] * 100.0
        wa = (2 * e["final_energy_slab_eV"] - e["final_energy_gb_eV"]) / (2 * e["area_gb_A2"]) * EV_A2_TO_JM2
        w_dup = (2 * e["gamma_eV_A2"] - e["sigma_eV_A2"]) * EV_A2_TO_JM2
        chk(f"ISIF 면적 {nm}: dA {da:+.1f} % · W(입계 면적) {wa:.3f} · 표 {e['table_s3']['W_ad_tab']} · 2γ−σ {w_dup:.3f}",
            abs(da - exp_da) < 0.05 and abs(wa - exp_w) < 0.0005, f"비 {wa / w_dup:.4f}")
    others = [e for e in rows if e["name"] not in ("02-1_0.22", "11-1_0.35", "11-1_0.48", "20-1_0.13")]
    chk("나머지 7 행 dA = 0.0 %", all(abs(e["area_gb_A2"] - e["area_slab_A2"]) < 1e-9 for e in others), str(len(others)))
    e13004 = next(e for e in snap["entries"] if e["name"] == "130_0.04")
    w13004 = (2 * e13004["gamma_eV_A2"] - e13004["sigma_eV_A2"]) * EV_A2_TO_JM2
    chk("표에 없는 (130) 종결 0.04 W_ad = 0.076 (< 표 최소 0.11)", abs(w13004 - 0.076) < 0.0005 and e13004["table_s3"] is None, f"{w13004:.4f}")
    fit = [e["cubic_normal_fit_err_deg"] for e in rows]
    chk("입방 면 맞춤 오차 0.0–2.43° (11 행)", min(fit) == 0.0 and max(fit) == 2.43, f"{min(fit)}–{max(fit)}")

    # ------------------------------------------------------------ §4
    print("\n§4 r1 초안 §2-0 표 ↔ 스냅숏 (행마다)")
    env_map = {"화학량론": "stoich", "S-결핍": "S_poor", "S-과잉": "S_rich"}
    kind_ok = {"극성 반전", "병진", "CSL 비틀림"}
    parsed = []
    for ln in doc.splitlines():
        m = re.match(r"^\| \(([0-9̄]+)\) \| (화학량론|S-결핍|S-과잉) \|(.*)$", ln)
        if not m:
            continue
        raw = m.group(1)
        xie = ""
        for ch in raw:
            if ch == "̄":
                xie = xie[:-1] + "-" + xie[-1]
            else:
                xie += ch
        cells = [c.strip() for c in m.group(3).split("|")]
        parsed.append((xie, env_map[m.group(2)], cells))
    chk("표 행 수 = 11", len(parsed) == 11, str(len(parsed)))
    seen = set()
    for xie, env, cells in parsed:
        key = (xie, env)
        seen.add(key)
        d = derived.get(key)
        if d is None:
            chk(f"표 행 ({xie}, {env}) 이 스냅숏에 있다", False)
            continue

        def num(s):
            mm = re.search(r"-?\d+\.\d+", s)
            return float(mm.group(0)) if mm else None

        sig, gam, w = num(cells[0]), num(cells[1]), num(cells[2].replace("**", ""))
        fam = cells[3]
        kind = cells[4]
        ms = re.match(r"Σ(\d+) · ([\d.]+)°", cells[5])
        thgb = num(cells[6])
        ok = (sig == d["sig"] and gam == d["gam"] and w == d["w"]
              and fam == fam_str(d["fam"]) and kind == d["kind"] and kind in kind_ok
              and ms is not None and int(ms.group(1)) == d["sigma"] and abs(float(ms.group(2)) - d["th"]) < 0.006
              and thgb is not None and abs(thgb - d["thgb"]) < 0.006)
        chk(f"표 ({xie}) {env}: σ {sig} γ {gam} W {w} · {fam} · {kind} · {cells[5]} · θ_GB {cells[6]}", ok,
            f"스냅숏 {d['name']} {fam_str(d['fam'])} {d['kind']} Σ{d['sigma']} θ {d['th']} θ_GB {d['thgb']}")
    chk("표가 Table S3 11 행을 빠짐 · 겹침 없이 덮는다", seen == set(derived.keys()), f"{len(seen)}")

    # ------------------------------------------------------------ §5
    print("\n§5 사상 식 · a < R · r0 · K_BPM/K_punch")
    e_mpa, nu, r_um = 22.06e3, 0.356, 0.5
    es = e_mpa / (2 * (1 - nu * nu))
    print(f"  E* = {es:.4f} MPa")
    wl = [0.11, 0.28, 0.43, 0.56, 1.02]
    for a in (0.10, 0.25, 0.40):
        kn = 2 * es / (math.pi * a * 1e3)
        ab = math.pi * a * a
        cells = []
        for wv in wl:
            t = math.sqrt(2 * kn * wv * 1000.0)
            cells.append(f"{t:.1f} · {t / kn:.2f}")
        if a == 0.10:
            cells[0] = cells[0].replace(" · ", " MPa · ") + " nm"
        row = f"| {a:.2f} | {ab:.4f} | {kn:.2f} | " + " | ".join(cells) + " |"
        r0 = 2 * math.sqrt(r_um ** 2 - a ** 2)
        print(f"  a {a:.2f}: r0 {r0:.4f} µm · {row}")
        if a == 0.40:
            chk("§2-3 a 0.40 행 글자 = 계산", row in doc, row)
        if a == 0.10:
            chk("§2-3 a 0.10 행 글자 = 계산 (r0 와 같음)", row in doc, row)
    chk("a 0.25 행 (굵은 글씨) 값 = 계산", "| **0.25** | 0.1963 | **32.16** | **84.1 · 2.62** | 134.2 · 4.17 | **166.3 · 5.17** | 189.8 · 5.90 | 256.2 · 7.96 |" in doc)
    chk("a = R = 0.5 → r0 = 0 (두 구 기하 없음 · T7 거부 대상)", 2 * math.sqrt(max(0.0, r_um ** 2 - 0.5 ** 2)) == 0.0)

    def kratio(ar):
        a = ar * r_um
        return math.pi * a * (1 - nu * nu) / (2 * math.sqrt(r_um ** 2 - a ** 2))

    rr = {ar: kratio(ar) for ar in (0.2, 0.494, 0.5, 0.553, 0.6)}
    lo, hi = 0.3, 0.9
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if kratio(mid) < 1.0:
            lo = mid
        else:
            hi = mid
    chk("K_BPM/K_punch = 0.28 · 0.78 · 0.79 · 0.91 · 1.03 (a/R 0.2 · 0.494 · 0.5 · 0.553 · 0.6) · 1 이 되는 a/R ≈ 0.589",
        [round(v, 2) for v in rr.values()] == [0.28, 0.78, 0.79, 0.91, 1.03] and abs(lo - 0.589) < 0.0005,
        ", ".join(f"{k} → {v:.4f}" for k, v in rr.items()) + f" · 교차 a/R {lo:.4f}")

    # ------------------------------------------------------------ §6
    print("\n§6 T8 주기 · T3 / T7")
    rho = 1.64
    m = 4.0 / 3.0 * math.pi * r_um ** 3 * rho
    mred = m / 2.0
    kr = 2 * es * 1e3 * 0.25          # pg/µs² (E* kPa × a µm)
    t_free = 2 * math.pi * math.sqrt(mred / kr) * 1e3
    t_fix = 2 * math.pi * math.sqrt(m / kr) * 1e3
    print(f"  m {m:.6f} pg · m_red {mred:.6f} pg · k_r {kr:.6e} pg/µs²")
    chk("T8 두 입자 자유 = 2π√(m_red/k_r) = 1.6383 ns · 입자 1 고정 = 2.3169 ns (√2 배 · +41.42 %)",
        f"{t_free:.4f}" == "1.6383" and f"{t_fix:.4f}" == "2.3169" and abs(t_fix / t_free - math.sqrt(2)) < 1e-12,
        f"{t_free:.6f} · {t_fix:.6f} ns · dt = T/200 = {t_free / 200 * 1e3:.3f} ps")
    for a in (0.10, 0.25, 0.40):
        print(f"  T3/T1 a {a:.2f}: a < R = {a < r_um} · z0 = r0 = {2 * math.sqrt(r_um ** 2 - a ** 2):.4f} µm")
    chk("T3 새 a (0.10 · 0.40) 모두 a < R → T7 (a ≥ R 거부) 와 모순 없음", all(a < r_um for a in (0.10, 0.40)))

    # ------------------------------------------------------------ §7
    print("\n§7 운동학 모형 (f_r = k_r(|r| − r0) · u_s = |r| α) — B3 실측 재현 → T5 참고 예측")

    def sim(z0, k_r, k_s, f_rc, f_sc, step_x, step_z, nmax, us_model="r_alpha"):
        last = None
        for n in range(nmax + 1):
            x = n * step_x
            z = z0 + n * step_z
            rr_ = math.hypot(x, z)
            sa, ca = x / rr_, z / rr_
            al = math.atan2(x, z)
            fr = k_r * (rr_ - z0)
            us = {"r_alpha": rr_ * al, "x": x, "r0_alpha": z0 * al, "r0_sin": z0 * sa}[us_model]
            fs = k_s * us
            b = fr / f_rc + abs(fs) / f_sc
            if b > 1.0:
                return last
            frg = fr * ca - fs * sa
            fsg = fr * sa + fs * ca
            last = dict(n=n, x=x, z=z, fr_loc=fr / f_rc, fs_loc=fs / f_sc, b_loc=b,
                        fr_g=frg / f_rc, fs_g=fsg / f_sc, b_g=frg / f_rc + abs(fsg) / f_sc)
        return last

    # B3 (스크립트 머리 값 · micro 단위)
    rb, k_r, k_s, f_rc, f_sc, u_c = 0.1, 1e5, 5e4, 100.0, 50.0, 1e-3
    step = 1.5 * u_c / 1000
    l4 = sim(2 * rb, k_r, k_s, f_rc, f_sc, step, step, 2000)
    m4 = b3["B3_4_combined_tension_shear"]
    fr4_meas = m4["W_break_ratio"] * 0.5
    chk("B3_4 전역 B = 실측 1.001489294… (차 < 1e-10) · 전역 f_r/f_rc = 실측 (차 < 1e-10)",
        abs(l4["b_g"] - m4["F_max_ratio"]) < 1e-10 and abs(l4["fr_g"] - fr4_meas) < 1e-10,
        f"모형 B {l4['b_g']:.12f} · 실측 {m4['F_max_ratio']:.12f} · n_b {l4['n']}")
    chk("B3_4 국소 (r̂, t̂) B = 0.99962 (< 1) · 전역 B > 1 은 투영 인공물",
        abs(l4["b_loc"] - 0.99962) < 5e-6 and l4["b_loc"] < 1.0 < l4["b_g"],
        f"국소 B {l4['b_loc']:.6f} · f_r {l4['fr_loc']:.6f} · f_s {l4['fs_loc']:.6f}")
    l3 = sim(2 * rb, k_r, k_s, f_rc, f_sc, step, 0.0, 2000)
    m3 = b3["B3_3_shear_nosmooth"]
    chk("B3_3 전역 전단 최대 = 실측 0.997516541… (차 < 1e-10)", abs(l3["fs_g"] - m3["F_max_ratio"]) < 1e-10,
        f"모형 {l3['fs_g']:.12f} · 실측 {m3['F_max_ratio']:.12f}")
    alt = {}
    for um in ("x", "r0_alpha", "r0_sin"):
        a4 = sim(2 * rb, k_r, k_s, f_rc, f_sc, step, step, 2000, um)
        a3 = sim(2 * rb, k_r, k_s, f_rc, f_sc, step, 0.0, 2000, um)
        alt[um] = (abs(a4["b_g"] - m4["F_max_ratio"]), abs(a3["fs_g"] - m3["F_max_ratio"]))
        print(f"  다른 후보 u_s = {um:8s}: B3_4 전역 B 차 {alt[um][0]:.3e} · B3_3 전역 전단 차 {alt[um][1]:.3e}")
    chk("다른 u_s 후보 (x · r0 α · r0 sin α) 는 B3_3 · B3_4 를 1e-10 안에서 함께 재현하지 못한다",
        all(max(v) > 1e-10 for v in alt.values()))
    # T5 (r1 기하)
    a, wv = 0.25, 430.0
    z0 = 2 * math.sqrt(r_um ** 2 - a ** 2)
    kr5 = 2 * es * 1e3 * a
    ab = math.pi * a * a
    frc5 = math.sqrt(2 * (kr5 / ab) * wv) * ab
    uc5 = frc5 / kr5
    ks5 = 2 * (1 - nu) / (2 - nu) * kr5
    fsc5 = frc5 * 1.0
    usc5 = fsc5 / ks5
    l5 = sim(z0, kr5, ks5, frc5, fsc5, 1.5 * usc5 / 2000, 1.5 * uc5 / 2000, 2000)
    print(f"  T5: z0 {z0:.6f} µm · u_c {uc5:.6e} µm · u_sc {usc5:.6e} µm · u_sc/u_c {usc5 / uc5:.6f}")
    chk("T5 참고 예측 = n_b 665 · B_local 0.998707 · f_r 0.499956 · f_s 0.498751",
        l5["n"] == 665 and abs(l5["b_loc"] - 0.998707) < 5e-7 and abs(l5["fr_loc"] - 0.499956) < 5e-7 and abs(l5["fs_loc"] - 0.498751) < 5e-7,
        f"B_local {l5['b_loc']:.9f} · f_r {l5['fr_loc']:.9f} · f_s {l5['fs_loc']:.9f} · 전역 B {l5['b_g']:.9f}")
    chk("T5 참고 예측이 r1 판정선 (1 − 2e-3 ≤ B_local ≤ 1 · |f − ½| ≤ 2e-3) 안",
        1 - 2e-3 <= l5["b_loc"] <= 1.0 and abs(l5["fr_loc"] - 0.5) <= 2e-3 and abs(l5["fs_loc"] - 0.5) <= 2e-3)
    quad = l5["x"] ** 2 / (2 * z0 * uc5)
    proj = l5["fr_loc"] * frc5 * (l5["x"] / math.hypot(l5["x"], l5["z"])) / fsc5
    print(f"  T5 기하 비선형 x²/(2 r0 u_c) = {quad:.4e} · 전역 투영 f_r sinα / f_sc = {proj:.4e}")

    # ------------------------------------------------------------ §8
    print("\n§8 T4 정확값 · A2 3 등분 · Jensen")
    for nsteps, nb_e in ((2000, 1333), (3001, 2000)):
        dlt = 1.5 / nsteps
        nb = math.floor(1.0 / dlt)
        f = nb * dlt
        print(f"  N {nsteps}: n_b {nb} · F {f:.12f} · W {f * f:.12f}")
        chk(f"N {nsteps} → n_b {nb_e}", nb == nb_e)
    f4 = 3000 / 3001
    chk("T4 반올림 숫자 (0.999667 · 0.999334) 는 정확값과 1e-9 넘게 다르다",
        abs(f4 - 0.999667) > 1e-9 and abs(f4 * f4 - 0.999334) > 1e-9,
        f"{abs(f4 - 0.999667):.2e} · {abs(f4 * f4 - 0.999334):.2e}")
    c30 = 1 - math.cos(math.radians(30))
    t_hi = math.degrees(math.acos(2 / 3))
    t_lo = math.degrees(math.acos(1 / 3))
    chk("등방 결합 법선: 30° 원뿔 = 13.4 % · 3 등분 각 = 48.19° · 70.53°",
        f"{c30 * 100:.1f}" == "13.4" and f"{t_hi:.2f}" == "48.19" and f"{t_lo:.2f}" == "70.53")
    for nm, lst, exp in (("A1", [0.56, 0.11, 0.28], 4.91),
                         ("A3", [v["w"] for v in derived.values()], 3.80)):
        mw = sum(lst) / len(lst)
        msq = sum(math.sqrt(x) for x in lst) / len(lst)
        gap = (math.sqrt(mw) / msq - 1) * 100
        chk(f"Jensen {nm}: √E[W] / E[√W] − 1 = {gap:.2f} %", abs(gap - exp) < 0.005, f"E[W] {mw:.4f} · E[√W] {msq:.4f}")

    # ------------------------------------------------------------ §9
    print("\n§9 집합체 dt 어림 (ρ 1.64 · R 0.5 · 결합 주기 T_b = 2π√(m_red/k_r))")
    tb = {}
    for a in (0.10, 0.25, 0.30, 0.40):
        k = 2 * es * 1e3 * a
        tb[a] = 2 * math.pi * math.sqrt(mred / k) * 1e3
        print(f"  a {a:.2f}: T_b {tb[a]:.4f} ns · /50 {tb[a] / 50 * 1e3:.1f} ps · /100 {tb[a] / 100 * 1e3:.1f} ps · /200 {tb[a] / 200 * 1e3:.1f} ps")
    chk("T_b/100: a 0.30 → 15.0 ps · a 0.25 → 16.4 ps · a 0.10 → 25.9 ps",
        [f"{tb[a] / 100 * 1e3:.1f}" for a in (0.30, 0.25, 0.10)] == ["15.0", "16.4", "25.9"] and f"{tb[0.30]:.4f}" == "1.4955")
    print("  √(Z/2): Z 8 → %.3f · Z 10 → %.3f" % (math.sqrt(4), math.sqrt(5)))

    # ------------------------------------------------------------ §10
    print("\n§10 r1 초안 글자 대조")
    must = ["litdb/papers/xie2024_grain_boundaries_surfaces_electronic_mechanical_solid_electrolytes.md",
            "1.6383 ns", "2.3169 ns", "0.8660 µm", "3000/3001", "48.19°", "70.53°", "4.91 %", "3.80 %",
            "0.998707", "1.16–1.19 배", "1.40–1.58 배", "a/R ≈ 0.589", "0.076"]
    for s in must:
        chk(f"초안에 '{s}' 가 있다", s in doc)
    # 옛 (틀린) 문장은 '옛' 표지가 있는 줄에만
    banned = ["정본 카드가 아직 없다", "(11̄1)", "Σ3 (60°)", "ICSD 표기", "(모형 안 입계 둘)",
              "mirror_twin_180_twist", "lowangle_limit", "**Σ 는 원문에 없다**", "저각 극한 (2γ 0.44)",
              "≈ {111} 저각 극한", "a 0.1 · 0.5", "0.999667 · 0.999334"]
    for s in banned:
        lines = [ln for ln in doc.splitlines() if s in ln]
        bad = [ln for ln in lines if "옛" not in ln]
        chk(f"옛 문장 '{s}' = '옛' 표지 줄에만 ({len(lines)} 줄)", not bad,
            "" if not bad else bad[0][:120])
    n_mark = len(re.findall(r"\[정정 12-07 · (?:RQ3B-P\d{3}|카드 대조 \d)", doc))
    ids = sorted(set(re.findall(r"RQ3B-P\d{3}", doc)))
    chk("정정 표지가 RQ3B 11 개 ID 를 모두 덮는다",
        ids == ["RQ3B-P101", "RQ3B-P102", "RQ3B-P103", "RQ3B-P201", "RQ3B-P202", "RQ3B-P203",
                "RQ3B-P204", "RQ3B-P205", "RQ3B-P301", "RQ3B-P302", "RQ3B-P303"],
        f"표지 {n_mark} · ID {len(ids)}")
    cards = sorted(set(re.findall(r"카드 대조 (\d)", doc)))
    chk("카드 대조 1–5 표지가 모두 있다", cards == ["1", "2", "3", "4", "5"], str(cards))

    print("\n" + "=" * 78)
    print(f"[OK] {N_OK} · [FAIL] {N_FAIL}")
    print("ALL CHECKS PASS" if N_FAIL == 0 else "SOME CHECKS FAILED")
    return 0 if N_FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
