#!/usr/bin/env python3
"""Independent read-only arithmetic & primary-source audit for MXB2-SUM-1214.

Verifies docs/reviews/mixer_b2_multiseed_20261202/result_summary_20261214.md
against sealed primary records without running any new simulation or readout
and without modifying any sealed asset.
"""

from __future__ import annotations

import hashlib
import json
import math
import pathlib
import re
import statistics
import subprocess
import sys
from fractions import Fraction

REPO = pathlib.Path(__file__).resolve().parents[3]


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_sha256sums(sums_path: pathlib.Path) -> tuple[int, int, list[str]]:
    base = sums_path.parent
    total = 0
    ok = 0
    bad: list[str] = []
    for raw_line in sums_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            bad.append(f"MALFORMED:{line}")
            continue
        want_hash, rel = parts[0], parts[1].lstrip("*").strip()
        total += 1
        target = base / rel
        if not target.is_file():
            bad.append(f"MISSING:{rel}")
            continue
        got_hash = sha256_file(target)
        if got_hash == want_hash:
            ok += 1
        else:
            bad.append(f"MISMATCH:{rel}")
    return ok, total, bad


def main() -> int:
    out: list[str] = []
    emit = out.append

    emit("MXB2-SUM-1214 INDEPENDENT ARITHMETIC & PRIMARY-SOURCE AUDIT (READ-ONLY · NO NEW RUNS)")

    req_path = REPO / "docs/reviews/rebuttal_mixer_b2_summary_request_20261214.md"
    sum_path = REPO / "docs/reviews/mixer_b2_multiseed_20261202/result_summary_20261214.md"
    r_dir = REPO / "docs/data/mixer_b2_readout_400600_20261209"
    m_dir = REPO / "docs/data/mixer_b2_mixing_402170_20261209"
    e0_path = REPO / "docs/data/mixer_e0_pilot_20261116_return/receipt.json"
    dev_path = REPO / "docs/reviews/mixer_b2_pair_return_20261124/b2_u_c_contacts.json"
    ladder_path = REPO / "docs/reviews/mixer_b2_prereg_20261124/ladder.md"
    prereg_path = REPO / "docs/reviews/mixer_b2_multiseed_20261202/preregistration_redecoded_20261208.md"
    thesis_path = REPO / "docs/hetero_thesis.md"
    findings_path = REPO / "docs/reviews/findings.json"

    # ------------------------------------------------------------------
    # [S1] SEALED INTEGRITY CHECKS
    # ------------------------------------------------------------------
    emit("")
    emit("[S1] SEALED RECORD CHECKSUMS & TARGET HASHES")
    for p in (req_path, sum_path, r_dir / "README.md", m_dir / "README.md"):
        rel = p.relative_to(REPO).as_posix()
        emit(f"  {rel}: bytes={p.stat().st_size} sha256={sha256_file(p)}")

    r_ok, r_tot, r_bad = check_sha256sums(r_dir / "out/SHA256SUMS")
    m_ok, m_tot, m_bad = check_sha256sums(m_dir / "out/SHA256SUMS")
    emit(f"  400600 out/SHA256SUMS: verified={r_ok}/{r_tot} bad={r_bad}")
    emit(f"  402170 out/SHA256SUMS: verified={m_ok}/{m_tot} bad={m_bad}")

    # ------------------------------------------------------------------
    # [S2] INDEPENDENT EXACT-FRACTION RECOMPUTATION OF TABLE 1 (n=3) & TABLE 2 (n=4)
    # ------------------------------------------------------------------
    emit("")
    emit("[S2] TABLE 1 (n=3) & TABLE 2 (n=4) INDEPENDENT EXACT RECOMPUTATION FROM 400600 ARMS")
    readout = json.loads((r_dir / "out/readout.json").read_text(encoding="utf-8"))
    pairs_spec = [
        ("B2S2", 15485863, "B2S2U", "B2S2C"),
        ("B2S3", 86028121, "B2S3U", "B2S3C"),
        ("B2S4", 104395301, "B2S4U", "B2S4C"),
    ]
    t_reg_n3 = 4.30265
    # Exact t_{0.975, df=2} = sqrt(2 / (1/0.95^2 - 1))? No: for df=2, CDF(t) = 0.5 + t / (2*sqrt(t^2 + 2))
    # Solve t / sqrt(t^2 + 2) = 0.95 -> t^2 / (t^2 + 2) = 0.9025 -> t = sqrt(2 * 0.9025 / 0.0975)
    t_exact_n3 = math.sqrt(2.0 * (0.95 ** 2) / (1.0 - 0.95 ** 2))
    t_reg_n4 = 3.18245

    clu_diffs: list[float] = []
    con_diffs: list[float] = []
    all_frame_sds: list[float] = []
    has_phase_cols = False
    for pname, seed, u_id, c_id in pairs_spec:
        au = json.loads((r_dir / f"out/arms/{u_id}.json").read_text(encoding="utf-8"))
        ac = json.loads((r_dir / f"out/arms/{c_id}.json").read_text(encoding="utf-8"))
        cols = au["frame_counts"]["columns"]
        if any("am_p" in c.lower() or "am_s" in c.lower() for c in cols):
            has_phase_cols = True
        den = int(au["frame_counts"]["denominator_se"])
        assert den == int(ac["frame_counts"]["denominator_se"]) == 99158
        rows_u = au["frame_counts"]["rows"]
        rows_c = ac["frame_counts"]["rows"]
        assert len(rows_u) == len(rows_c) == 100
        assert [r[0] for r in rows_u] == [r[0] for r in rows_c]

        u_clu_sum = sum(int(r[1]) for r in rows_u)
        c_clu_sum = sum(int(r[1]) for r in rows_c)
        u_con_sum = sum(int(r[2]) for r in rows_u)
        c_con_sum = sum(int(r[2]) for r in rows_c)

        f_clu = Fraction(c_clu_sum - u_clu_sum, 100 * den)
        f_con = Fraction(c_con_sum - u_con_sum, 100 * den)
        u_clu_pct = 100.0 * u_clu_sum / (100 * den)
        c_clu_pct = 100.0 * c_clu_sum / (100 * den)
        d_clu_pp = 100.0 * float(f_clu)
        u_con_pct = 100.0 * u_con_sum / (100 * den)
        c_con_pct = 100.0 * c_con_sum / (100 * den)
        d_con_pp = 100.0 * float(f_con)

        clu_frame_diffs = [100.0 * (int(rc[1]) - int(ru[1])) / den for ru, rc in zip(rows_u, rows_c)]
        con_frame_diffs = [100.0 * (int(rc[2]) - int(ru[2])) / den for ru, rc in zip(rows_u, rows_c)]
        fsd_clu = statistics.stdev(clu_frame_diffs)
        fsd_con = statistics.stdev(con_frame_diffs)
        all_frame_sds.extend([fsd_clu, fsd_con])

        # Precision interval (C_lo - U_hi, C_hi - U_lo)
        prec_clu_lo = 100.0 * sum(int(rc[3]) - int(ru[4]) for ru, rc in zip(rows_u, rows_c)) / (100 * den)
        prec_clu_hi = 100.0 * sum(int(rc[4]) - int(ru[3]) for ru, rc in zip(rows_u, rows_c)) / (100 * den)
        prec_con_lo = 100.0 * sum(int(rc[5]) - int(ru[6]) for ru, rc in zip(rows_u, rows_c)) / (100 * den)
        prec_con_hi = 100.0 * sum(int(rc[6]) - int(ru[5]) for ru, rc in zip(rows_u, rows_c)) / (100 * den)

        p_ref = readout["pairs"][pname]["metrics"]
        assert str(f_clu) == p_ref["se_frac_in_clusters"]["exact_fraction_delta"]
        assert str(f_con) == p_ref["se_attached_any_frac"]["exact_fraction_delta"]
        clu_diffs.append(d_clu_pp)
        con_diffs.append(d_con_pp)
        rel_clu = abs(d_clu_pp) / u_clu_pct * 100.0
        emit(
            f"  {pname} (seed={seed}, {au['kind']}/{ac['kind']}): "
            f"clu={u_clu_pct:.3f}->{c_clu_pct:.3f}% (d={d_clu_pp:+.6f}%p, exact={f_clu}, rel={rel_clu:.2f}%, fsd={fsd_clu:.3f}, prec=[{prec_clu_lo:+.4f},{prec_clu_hi:+.4f}]) | "
            f"con={u_con_pct:.3f}->{c_con_pct:.3f}% (d={d_con_pp:+.6f}%p, exact={f_con}, fsd={fsd_con:.3f}, prec=[{prec_con_lo:+.4f},{prec_con_hi:+.4f}])"
        )

    emit(f"  400600_arm_has_AM_P_AM_S_separate_columns = {has_phase_cols}")
    emit(f"  400600_pair_frame_sd_range_pp = [{min(all_frame_sds):.4f}, {max(all_frame_sds):.4f}]")

    for label, vals, rkey in [
        ("SE_cluster_n3", clu_diffs, "se_frac_in_clusters"),
        ("AM_contact_n3", con_diffs, "se_attached_any_frac"),
    ]:
        mean_v = sum(vals) / 3.0
        sd_v = statistics.stdev(vals)
        hw_reg = t_reg_n3 * sd_v / math.sqrt(3.0)
        hw_ex = t_exact_n3 * sd_v / math.sqrt(3.0)
        ci_reg = (mean_v - hw_reg, mean_v + hw_reg)
        ci_ex = (mean_v - hw_ex, mean_v + hw_ex)
        ref = readout["aggregate"]["metrics"][rkey]
        d_mean = abs(mean_v - ref["seed_mean_pp"])
        d_sd = abs(sd_v - ref["seed_sd_pp"])
        d_ci = max(abs(ci_reg[0] - ref["ci95_pp"][0]), abs(ci_reg[1] - ref["ci95_pp"][1]))
        emit(
            f"  {label}: mean={mean_v:+.6f} sd={sd_v:.6f} hw_reg={hw_reg:.6f} "
            f"CI_reg=[{ci_reg[0]:+.6f}, {ci_reg[1]:+.6f}] CI_exact=[{ci_ex[0]:+.6f}, {ci_ex[1]:+.6f}] "
            f"diff_vs_readout=(mean:{d_mean:.2e}, sd:{d_sd:.2e}, ci:{d_ci:.2e})"
        )

    clu_pass = (sum(clu_diffs) / 3.0 + t_reg_n3 * statistics.stdev(clu_diffs) / math.sqrt(3.0)) <= -2.0
    con_pass = (sum(con_diffs) / 3.0 - t_reg_n3 * statistics.stdev(con_diffs) / math.sqrt(3.0)) >= 2.0
    emit(f"  both_practical_directions = {clu_pass and con_pass} (clu_upper<=-2.0:{clu_pass}, con_lower>=+2.0:{con_pass})")

    # Auxiliary n=4
    dev = json.loads(dev_path.read_text(encoding="utf-8"))
    dev_clu = 100.0 * float(dev["metrics"]["se_frac_in_clusters"]["B2_C_minus_U_mean"])
    dev_con = 100.0 * float(dev["metrics"]["se_attached_any_frac"]["B2_C_minus_U_mean"])
    for label, vals in [
        ("SE_cluster_n4", [dev_clu] + clu_diffs),
        ("AM_contact_n4", [dev_con] + con_diffs),
    ]:
        m4 = sum(vals) / 4.0
        sd4 = statistics.stdev(vals)
        hw4 = t_reg_n4 * sd4 / math.sqrt(4.0)
        emit(
            f"  {label}: vals={[round(v, 4) for v in vals]} mean={m4:+.6f} sd={sd4:.6f} "
            f"CI95=[{m4 - hw4:+.6f}, {m4 + hw4:+.6f}]"
        )

    # ------------------------------------------------------------------
    # [S3] INDEPENDENT RECOMPUTATION OF TABLE 3 (MIXING INDEX M · 1,800 FRAMES)
    # ------------------------------------------------------------------
    emit("")
    emit("[S3] TABLE 3 (MIXING INDEX M) INDEPENDENT RECOMPUTATION FROM 402170 ARMS & E0 RECEIPT")
    e0_rec = json.loads(e0_path.read_text(encoding="utf-8"))
    e0_out = json.loads((m_dir / "out/e0.json").read_text(encoding="utf-8"))
    mixing = json.loads((m_dir / "out/mixing.json").read_text(encoding="utf-8"))

    ref_sr: dict[str, float] = {}
    for g in e0_rec["observation"]["mixing_grids"]:
        gkey = "x".join(str(x) for x in g["grid"])
        ref_sr[gkey] = float(g["raw_variance"])
    sr_diffs = {gk: abs(ref_sr[gk] - float(e0_out["sr"][gk])) for gk in ("16x16x4", "12x12x3", "8x8x2")}
    emit(f"  E0_SR_vs_receipt_max_diff = {max(sr_diffs.values()):.3e} per_grid={sr_diffs}")
    emit(
        f"  E0_receipt_meta: W9={e0_rec['checks']['W9']} "
        f"qualification_accepted={e0_rec['checks']['qualification_accepted']} "
        f"immediate_end_runtime_receipt={e0_rec['monitoring']['immediate_end_runtime_receipt_available']} "
        f"observed_counts={e0_rec['observation']['counts']['observed_by_type']}"
    )

    arm_m: dict[str, dict[str, dict[str, float]]] = {}
    m_gt1_by_grid = {"16x16x4": 0, "12x12x3": 0, "8x8x2": 0}
    max_m_val = -1.0
    max_frame_m_err = 0.0
    all_m_frame_sds: list[float] = []
    s0_over_sr_by_grid: dict[str, list[float]] = {"16x16x4": [], "12x12x3": [], "8x8x2": []}
    qc_pass_count = 0

    for aid in ("B2S2U", "B2S2C", "B2S3U", "B2S3C", "B2S4U", "B2S4C"):
        aobj = json.loads((m_dir / f"out/arms/{aid}.json").read_text(encoding="utf-8"))
        arm_m[aid] = {}
        for gitem in aobj["mixing"]["grids"]:
            gk = gitem["grid"]
            s0 = float(gitem["S0"])
            sr = ref_sr[gk]
            assert abs(sr - float(gitem["SR"])) == 0.0
            frames = gitem["frames"]
            assert len(frames) == 100
            ms: list[float] = []
            s2s: list[float] = []
            for fr in frames:
                s2 = float(fr["s2"])
                s2s.append(s2)
                m_val = (s0 - s2) / (s0 - sr)
                ms.append(m_val)
                max_frame_m_err = max(max_frame_m_err, abs(m_val - float(fr["M"])))
                if m_val > 1.0:
                    m_gt1_by_grid[gk] += 1
                if m_val > max_m_val:
                    max_m_val = m_val
            m_mean = sum(ms) / len(ms)
            m_sd = statistics.stdev(ms)
            all_m_frame_sds.append(m_sd)
            s0_sr = s0 / sr
            s0_over_sr_by_grid[gk].append(s0_sr)
            if gitem["qc"]["pass"] is True:
                qc_pass_count += 1
            arm_m[aid][gk] = {
                "M_mean": m_mean,
                "M_sd": m_sd,
                "S0": s0,
                "s2_mean": sum(s2s) / len(s2s),
                "S0_over_SR": s0_sr,
            }

    emit(
        f"  1800_frames_check: max_frame_M_err={max_frame_m_err:.3e} qc_pass={qc_pass_count}/18 "
        f"M_gt_1_total={sum(m_gt1_by_grid.values())} by_grid={m_gt1_by_grid} max_M={max_m_val:.6f} "
        f"frame_sd_range=[{min(all_m_frame_sds):.4f}, {max(all_m_frame_sds):.4f}]"
    )
    for gk in ("16x16x4", "12x12x3", "8x8x2"):
        vals = s0_over_sr_by_grid[gk]
        emit(f"  S0_over_SR[{gk}]: range=[{min(vals):.2f}, {max(vals):.2f}]")

    for gk in ("16x16x4", "12x12x3", "8x8x2"):
        cus = []
        s0_diffs = []
        s2_diffs = []
        for pname, seed, u_id, c_id in pairs_spec:
            cu = arm_m[c_id][gk]["M_mean"] - arm_m[u_id][gk]["M_mean"]
            cus.append(cu)
            s0_diffs.append(arm_m[c_id][gk]["S0"] - arm_m[u_id][gk]["S0"])
            s2_diffs.append(arm_m[c_id][gk]["s2_mean"] - arm_m[u_id][gk]["s2_mean"])
        m_cu = sum(cus) / 3.0
        sd_cu = statistics.stdev(cus)
        ref_g = mixing["seed_summary"]["metrics"][gk]
        d_m = abs(m_cu - float(ref_g["seed_mean"]))
        d_s = abs(sd_cu - float(ref_g["seed_sd"]))
        emit(
            f"  M_grid[{gk}]: C-U={[round(x, 6) for x in cus]} mean={m_cu:+.6f} sd={sd_cu:.6f} "
            f"diff_vs_mixing=(mean:{d_m:.2e}, sd:{d_s:.2e}) | "
            f"diag_S0(C-U)={[round(x, 5) for x in s0_diffs]} diag_s2mean(C-U)={[round(x, 5) for x in s2_diffs]}"
        )

    # ------------------------------------------------------------------
    # [S4] VERBATIM QUOTE, LINE-NUMBER & FORBIDDEN-TABLE AUDIT (S2, S3, S4)
    # ------------------------------------------------------------------
    emit("")
    emit("[S4] VERBATIM QUOTE, LINE-NUMBER, AND THESIS/FORBIDDEN-TABLE AUDIT")
    sum_txt = sum_path.read_text(encoding="utf-8")
    ladder_txt = ladder_path.read_text(encoding="utf-8")
    prereg_lines = prereg_path.read_text(encoding="utf-8").splitlines()
    m_readme_lines = (m_dir / "README.md").read_text(encoding="utf-8").splitlines()
    r_readme_lines = (r_dir / "README.md").read_text(encoding="utf-8").splitlines()

    q_ladder = "군집 구간 상단 ≤−0.020, AM 접촉 구간 하단 ≥+0.020을 동시에 만족하면 두 방향에서 실질 변화를 뒷받침한다. 부호가 거꾸로면 그대로 표시하고, 구간이 기준에 걸치면 자료가 구분하기 어렵다고 기록한다."
    q_q1 = (
        "E0 기준은 같은 시드 E0 가 아니다 — 기존 E0 (잡 366423 · 시드 32452843) 의 시드 칸만 면제했다. "
        "면제 근거: 등록이 '기존 E0 기준' 을 이름하고 (`docs/reviews/mixer_b2_prereg_20261124/ladder.md` §2) "
        "기존 E0 는 이것 하나뿐이다 · 등록 관측기 (`qualify_reference`) 는 같은 시드를 요구한다 · "
        "나머지 기준 칸 (기하 · 상 · 계획 수 · 밀도 세대 · 축 · NP) 은 등록 함수가 대조했다 · "
        "같은 시드 E0 는 돌리지 않았다 (1저자 12-09)."
    )
    emit(f"  quote_ladder_L25_verbatim_in_summary = {(q_ladder in ladder_txt) and (q_ladder in sum_txt)}")
    emit(f"  quote_Q1_M_L5_verbatim_in_summary    = {(q_q1 in m_readme_lines[4]) and (q_q1 in sum_txt)}")
    emit(f"  prereg_redecoded_L44 = {prereg_lines[43]}")
    emit(f"  prereg_redecoded_L53 = {prereg_lines[52]}")
    emit(f"  readout_README_L4_has_33_42 = {'preregistration_redecoded_20261208.md` 33–42 줄' in r_readme_lines[3]}")

    # Check §5 forbidden table vs hetero_thesis.md L18-21 ('하지 않는 말' 3 items)
    sec5 = sum_txt.split("## 5.", 1)[1].split("## 6.", 1)[0]
    sec5_forbidden = sec5.split("**쓰면 안 되는 문장**", 1)[1]
    thesis_txt = thesis_path.read_text(encoding="utf-8")
    emit(f"  thesis_has_3_do_not_say = {all(k in thesis_txt for k in ('계면 면적 · 보호막 효과', '실제 코팅 효과의 크기', '이종 코팅'))}")
    emit(f"  summary_L115_claims_sec5_blocks_all3 = {'이종 코팅' in sum_txt.splitlines()[114]}")
    emit(f"  sec5_forbidden_table_mentions_hetero_coating = {'이종 코팅' in sec5_forbidden}")
    emit(f"  sec5_forbidden_table_mentions_pop_lt_2pp = {'모집단' in sec5_forbidden}")
    emit(f"  sec5_forbidden_table_mentions_resumed_same = {'재개' in sec5_forbidden}")
    emit(f"  sec5_cand1_tag_is_prereg_despite_past_tense = {('돌렸다' in sum_txt.splitlines()[89]) and ('[등록 문서]' in sum_txt.splitlines()[89])}")

    # ------------------------------------------------------------------
    # [S5] S6 AUDIT: FINDINGS.JSON, COMMIT 67878c1fe, AND 0.954/0.952 ORIGIN
    # ------------------------------------------------------------------
    emit("")
    emit("[S5] S6 AUDIT: FINDINGS.JSON, MXE0-02 OMISSION, AND 0.954/0.952 PRIMARY RESOLUTION")
    fobj = json.loads(findings_path.read_text(encoding="utf-8"))
    items = fobj if isinstance(fobj, list) else fobj.get("findings", fobj.get("items", []))
    fmap = {str(it.get("id")): it for it in items}
    for fid in (
        "MXB2P-01", "MXB2R-P201", "MXB2R-P202", "MXB2R-P203", "MXB2R-P301", "MXB2R-P302",
        "MB2RS-P201", "MB2RS-P202", "MB2RS-P301", "MB2RS-P302", "MB2RS-P303",
        "MB2MX-P201", "MB2MX-P202", "MB2MX-P301", "MB2MX-P302",
        "MXE0-01", "MXE0-02",
        "MGN-01", "MGN-02", "MGN-03", "MGN-04", "MGN-05", "MGN-06", "MGN-07",
    ):
        it = fmap.get(fid, {})
        emit(f"  finding[{fid}]: status={it.get('status')} sev={it.get('severity')} claimed_fixed_sha={it.get('claimed_fixed_sha')}")
    emit(f"  summary_mentions_MXE0_02 = {'MXE0-02' in sum_txt}")
    c_chk = subprocess.run(["git", "cat-file", "-t", "67878c1fe"], cwd=str(REPO), capture_output=True, text=True)
    emit(f"  git_object_67878c1fe = {c_chk.stdout.strip() if c_chk.returncode == 0 else 'MISSING'}")

    devu_lines = (REPO / "docs/data/mixer_highbo_devu_prelim_20261006/README.md").read_text(encoding="utf-8").splitlines()
    refs_lines = (REPO / "docs/data/mixer_contact_reader_refs_20261005/README.md").read_text(encoding="utf-8").splitlines()
    emit(f"  origin_0.954 (devu_prelim L64): {devu_lines[63]}")
    emit(f"  origin_0.952 (devu_prelim L67): {devu_lines[66]}")
    emit(f"  origin_0.952 (contact_refs L42): {refs_lines[41]}")
    emit(
        f"  new_E0_366423_t0_cluster_frac (receipt.json L224): "
        f"{e0_rec['observation']['contact_t0']['s1_se_clusters']['se_frac_in_clusters']:.6f} "
        f"lo={e0_rec['observation']['contact_t0']['resolution']['lo']['se_frac_in_clusters']:.6f} "
        f"hi={e0_rec['observation']['contact_t0']['resolution']['hi']['se_frac_in_clusters']:.6f}"
    )

    # ------------------------------------------------------------------
    # [S6] TARGET SUMMARY HYGIENE AUDIT
    # ------------------------------------------------------------------
    emit("")
    emit("[S6] TARGET SUMMARY HYGIENE AUDIT")
    raw_sum = sum_path.read_bytes()
    priv_pats = [
        r"[A-Za-z]:\\[Uu]sers\\",
        r"/mnt/[a-z]/",
        r"/home/[a-zA-Z0-9_]+/",
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        r"\b\d{1,3}(?:\.\d{1,3}){3}\b",
    ]
    leaks = [pat for pat in priv_pats if re.search(pat, sum_txt)]
    bt64 = re.findall(r"`[0-9a-f]{64}`", sum_txt)
    cr_cnt = raw_sum.count(b"\r")
    bom_flag = raw_sum.startswith(b"\xef\xbb\xbf")
    emit(
        f"  result_summary_20261214.md: CR={cr_cnt} BOM={bom_flag} "
        f"bt64={len(bt64)} priv_leaks={leaks} has_DEV_ONLY={'DEVELOPMENT_DATA_ONLY' in sum_txt}"
    )

    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
