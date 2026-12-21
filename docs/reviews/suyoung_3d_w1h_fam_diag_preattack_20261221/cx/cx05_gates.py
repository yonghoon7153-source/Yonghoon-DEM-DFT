"""cx05 — §2-2 fingerprint rules and §2-3 gates coded as written; which synthetic inputs end in
TECH_ERROR and which pass silently or fall into an unwritten branch.  No real receipt / state is read."""
import hashlib

CELLS = {10: dict(steps=825, frames=42, rows=4), 12: dict(steps=990, frames=50, rows=5),
         14: dict(steps=1155, frames=58, rows=5)}
SUB = 20
TRACE_EVERY = 15


def trace_rows(frames):
    return [k for k in range(1, frames + 1) if k == 1 or k % TRACE_EVERY == 0 or k == frames]


def gate_receipt_binding(arm, have_sums_on_server, repo_pins):
    """§2-2 rule 3 as written.  Returns PASS / TECH_ERROR / UNWRITTEN(...)."""
    if arm["cells"] == 12:
        return "PASS" if arm["receipt_sha"] in repo_pins else "TECH_ERROR"
    if arm["cells"] == 14:
        if have_sums_on_server:
            return "PASS" if arm["receipt_sha"] == arm["sums_sha"] else "TECH_ERROR"
        return "UNWRITTEN (in-job gate state not defined; session check 'before opening the public summary')"
    return "UNWRITTEN (10c receipts: no binding rule in §2-2 rule 3; G0 pin exists in WAVE1G_G0_PIN)"


def main():
    out = ["[1] TRACE gate arithmetic (producer L4974 row rule, 20 sub-steps per frame)"]
    for c, d in CELLS.items():
        rows = trace_rows(d["frames"])
        last = d["steps"] - SUB * (d["frames"] - 1)
        out.append(f"  {c}c: hold rows at frames {rows} -> {len(rows)} rows (draft {d['rows']}) · last-frame steps {last}")
    zl = 2e-4
    worst = 0.5e-4 + 2 * 0.5e-6 * 20.0
    out.append(f"  z_lid check: trace 4 dp (+-5e-5 um) vs receipt 6 dp box x lx 20 (+-2e-5 um) -> worst {worst:.1e} < tol {zl:.0e}")

    out.append("[2] receipt binding (§2-2 rule 3) on synthetic arms")
    pins = {hashlib.sha256(b"g3-server").hexdigest(), hashlib.sha256(b"g3-repo-masked").hexdigest()}
    arms = [dict(name="G3", cells=12, receipt_sha=hashlib.sha256(b"g3-server").hexdigest()),
            dict(name="G3-other-version", cells=12, receipt_sha=hashlib.sha256(b"g3-rerun").hexdigest()),
            dict(name="H2", cells=14, receipt_sha="aa", sums_sha="aa"),
            dict(name="H2-other-version", cells=14, receipt_sha="aa", sums_sha="bb"),
            dict(name="G2", cells=10, receipt_sha="cc")]
    for have in (True, False):
        for a in arms:
            out.append(f"  sums-on-server={have!s:5} {a['name']:16} -> {gate_receipt_binding(a, have, pins)}")

    out.append("[3] cases and where the draft text leads")
    cases = [
        ("same name, different state content", "state sha != receipt state_npz_sha256 -> TECH_ERROR (rule 2/5)", "견딤"),
        ("state from another producer version, same arm name", "sha differs -> TECH_ERROR; STRUCT name/seed/grid/pack also", "견딤"),
        ("12c receipt read from the repo masked copy (save_state_path masked to the home prefix)", "binding by sha pin set (server or masked copy) -> OK; path only locates the file, sha decides", "견딤"),
        ("14c, no SHA256SUMS copy on the server", "in-job RECEIPT state not written; public summary prints '관문 PASS' before the binding is done", "깨짐 (P2)"),
        ("G2 (10c s202) receipt", "no binding rule (rule 3 names 12c and 14c only)", "깨짐 (P3: report-only arm)"),
        ("G0 receipt 'location [미확인]'", "WAVE1G_G0_PIN carries receipt_sha256 + sealed_receipt_relpath in code (wave1g L140-155)", "틀린 사실 (P2)"),
        ("receipt with NaN / duplicate keys", "strict JSON gate -> TECH_ERROR", "견딤"),
        ("receipt key lid_ramp_cells absent (producer writes it only when the ramp is on, L283-284)", "'칸 없음' is the right test", "견딤"),
        ("gate failure text", "no fixed-code rule (W1H registration A-6 had one); a TRACE/RECEIPT mismatch message could print row values", "깨짐 (P2)"),
        ("band / S denominator 0", "no gate; classification code sees NaN -> '미충족' (cx04 [a])", "깨짐 (P2)"),
    ]
    for c, r, v in cases:
        out.append("  " + v.ljust(12) + f" | {c} | {r}")
    print("\n".join(out))


if __name__ == "__main__":
    main()
