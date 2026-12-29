#!/usr/bin/env python3
"""
Programmatic verification of all 27 inline quotes in 근거_논문.표 and
comprehensive site-evidence / host / spectroscopy / diffraction extraction across
all 37 extracted litdb/papers/*.md notes.
"""
import json
import os
import re

CARD_PATH = os.path.join(os.environ.get("HA_REPO_DIR", "."), "db/properties/cascade_metal_site_dft_estimand_2026_12_29.json")
LIT_DIR = os.environ.get("HA_LIT_DIR", "litdb/papers")
OUT_JSON = os.path.join(os.environ.get("HA_OUT_DIR", "."), "probe_lit_audit_results.json")
OUT_DIGEST = os.path.join(os.environ.get("HA_OUT_DIR", "."), "lit_37_evidence_extract.txt")


def main():
    with open(CARD_PATH) as f:
        card = json.load(f)

    # 1. Verify all 37 files vs slugs referenced in card
    md_files = sorted(fn[:-3] for fn in os.listdir(LIT_DIR) if fn.endswith(".md"))
    print(f"=== 1. INVENTORY: {len(md_files)} .md files in {LIT_DIR} ===")

    table = card["근거_논문"]["표"]
    cited_slugs = set()
    quotes = []
    for row_idx, row in enumerate(table):
        for s in row.get("논문", []):
            cited_slugs.add(s)
        for q in row.get("인용", []):
            cited_slugs.add(q["slug"])
            quotes.append((row_idx, row["고른_것"], q["slug"], q["줄"], q["글"]))

    li_group = card["출처"]["자리와_식을_견준_논문_묶음"]["Li_자리_식"]
    p_group = card["출처"]["자리와_식을_견준_논문_묶음"]["P_자리_식"]
    for s in li_group + p_group:
        cited_slugs.add(s)

    missing_files = sorted(cited_slugs - set(md_files))
    extra_files = sorted(set(md_files) - cited_slugs)
    print(f"  Cited slugs in table+groups: {len(cited_slugs)} | missing from litdb dir: {missing_files} | extra in dir (e.g., 어긋나는_논문/other): {extra_files}")
    print(f"  Total inline quotes in 근거_논문.표: {len(quotes)}")
    print(f"  24 exp site papers: {len(li_group)} Li_자리_식 + {len(p_group)} P_자리_식 = {len(li_group)+len(p_group)}")

    # 2. Verify ALL 27 inline quotes!
    print("\n=== 2. INLINE QUOTE VERIFICATION (ALL 27 QUOTES) ===")
    quote_results = []
    exact_line_matches = 0
    drift_matches = 0
    mismatches = 0

    for idx, (row_idx, topic, slug, line_no, text) in enumerate(quotes, 1):
        fp = os.path.join(LIT_DIR, slug + ".md")
        with open(fp) as f:
            lines = [l.rstrip("\n") for l in f]
        exact_ok = False
        actual_line = lines[line_no - 1] if 1 <= line_no <= len(lines) else "<OUT OF RANGE>"
        if text in actual_line:
            exact_ok = True
            exact_line_matches += 1
            found_lines = [line_no]
            status = "EXACT_LINE_MATCH"
        else:
            found_lines = [i + 1 for i, l in enumerate(lines) if text in l]
            if found_lines:
                drift_matches += 1
                status = f"LINE_DRIFT(found at {found_lines}, cited {line_no})"
            else:
                # Try whitespace/markdown normalized search
                norm_q = re.sub(r"[*_`\s]+", "", text)
                found_norm = [i + 1 for i, l in enumerate(lines) if norm_q and norm_q in re.sub(r"[*_`\s]+", "", l)]
                if found_norm:
                    mismatches += 1
                    status = f"NORM_ONLY_MATCH(at {found_norm}, cited {line_no})"
                else:
                    mismatches += 1
                    status = "NOT_FOUND"
        print(f"  [{idx:2d}] {status:32s} | {slug}:L{line_no} ({topic})")
        if not exact_ok:
            print(f"       QUOTED: {text}")
            print(f"       ACTUAL L{line_no}: {actual_line[:180]}")
            if found_lines:
                print(f"       FOUND  L{found_lines[0]}: {lines[found_lines[0]-1][:180]}")
        quote_results.append({
            "idx": idx, "row": row_idx, "topic": topic, "slug": slug,
            "cited_line": line_no, "quoted_text": text, "status": status,
            "found_lines": found_lines,
            "actual_line_text": actual_line,
            "context_minus1": lines[line_no - 2] if line_no >= 2 and line_no <= len(lines) else "",
            "context_plus1": lines[line_no] if 1 <= line_no < len(lines) else "",
        })

    print(f"\n  QUOTE SUMMARY: exact_line={exact_line_matches}/{len(quotes)}, line_drift={drift_matches}/{len(quotes)}, mismatch={mismatches}/{len(quotes)}")

    # 3. Scan ALL 37 notes for characterization methods, site claims, host composition, and key verdict lines!
    tech_patterns = {
        "NMR": r"\b(NMR|MAS|³¹P|31P|²⁹Si|29Si|¹¹⁹Sn|119Sn|²⁷Al|27Al|⁷¹Ga|71Ga|⁶Li|6Li|⁷Li|7Li|¹²¹Sb|121Sb)\b",
        "Raman": r"\b(Raman|라만|SnS4|SbS4|GaS4|GeS4|SiS4|AlS4|InS4|TaS4|ZnS4|MS4|PS4)\b",
        "XAS_EXAFS_XANES": r"\b(XANES|EXAFS|XAS|K-edge|L-edge|L3-edge|흡수\s*분광)\b",
        "Neutron_Synch_Rietveld": r"\b(neutron|중성자|synchrotron|방사광|Rietveld|리트벨트|GSAS|FullProf|TOPAS|PDF|쌍분포)\b",
        "XPS": r"\b(XPS)\b",
        "DFT_calc": r"\b(DFT|VASP|QE|형성에너지|formation energy|E_f|ΔE|ab initio|AIMD)\b",
    }

    paper_summary = {}
    with open(OUT_DIGEST, "w") as out_f:
        for slug in md_files:
            fp = os.path.join(LIT_DIR, slug + ".md")
            with open(fp) as f:
                lines = [l.rstrip("\n") for l in f]
            full_txt = "\n".join(lines)
            role = []
            if slug in li_group:
                role.append("EXP_24:Li_자리_식")
            if slug in p_group:
                role.append("EXP_24:P_자리_식")
            if slug in extra_files:
                role.append("NOT_IN_TABLE_OR_24")
            # Check which table rows cite it
            rows_citing = [r["고른_것"] for r in table if slug in r.get("논문", [])]

            tech_counts = {}
            for k, pat in tech_patterns.items():
                tech_counts[k] = len(re.findall(pat, full_txt, flags=re.IGNORECASE))

            # Extract top metadata (first 30 lines) + all headings + lines matching site/NMR/Raman/XAS/Rietveld/정련/자리/조성/결론
            out_f.write("=" * 100 + "\n")
            out_f.write(f"SLUG: {slug}  (lines={len(lines)})  ROLE={role}  TABLE_ROWS={rows_citing}\n")
            out_f.write(f"TECH_HITS: {tech_counts}\n")
            out_f.write("--- HEADER (L1-35) ---\n")
            for i in range(min(35, len(lines))):
                out_f.write(f"  L{i+1:4d}: {lines[i]}\n")
            out_f.write("--- KEY EVIDENCE LINES (site / NMR / Raman / XANES / EXAFS / Rietveld / neutron / 4b / 48h / 24g / P 자리 / Li 자리) ---\n")
            ev_pat = re.compile(
                r"(NMR|31P|³¹P|29Si|²⁹Si|119Sn|¹¹⁹Sn|27Al|²⁷Al|71Ga|⁷¹Ga|Raman|라만|XANES|EXAFS|XAS|Rietveld|리트벨트|중성자|neutron|synchrotron|방사광|4b|48h|24g|T5|P\s*자리|Li\s*자리|치환\s*자리|자리\s*결정|자리\s*가정|소거법|정련|점유율|SnS4|SbS4|GaS4|SiS4|GeS4|TaS4|AlS4|InS4|MS4|단상|다상|고용|격자 밖|입계|hull|meV/atom|SCAN|HSE|62\s*%|Li7PS6|x_DFT|10 meV|적용\s*범위|vc-relax|EOS|부풀|깨지)",
                re.IGNORECASE
            )
            hit_lines = []
            for i, l in enumerate(lines, 1):
                if i <= 35:
                    continue
                if l.startswith("#") or ev_pat.search(l):
                    hit_lines.append((i, l))
            # Cap per-file dump at ~90 key lines while keeping all headings & strong hits
            for i, l in hit_lines[:110]:
                out_f.write(f"  L{i:4d}: {l[:220]}\n")
            if len(hit_lines) > 110:
                out_f.write(f"  ... ({len(hit_lines) - 110} more matching lines)\n")

            paper_summary[slug] = {
                "lines": len(lines),
                "role": role,
                "table_rows": rows_citing,
                "tech_counts": tech_counts,
            }

    print(f"\n=== 3. TECH SIGNAL MATRIX ACROSS THE 24 EXP SITE-CLAIM PAPERS ===")
    print(f"  {'Group':6s} {'Slug':48s} | {'NMR':>4s} {'Ram':>4s} {'XAS':>4s} {'Riet':>4s} {'XPS':>4s} {'DFT':>4s}")
    for grp_name, grp_list in [("Li_식", li_group), ("P_식", p_group)]:
        for s in grp_list:
            tc = paper_summary[s]["tech_counts"]
            print(f"  {grp_name:6s} {s[:48]:48s} | {tc['NMR']:4d} {tc['Raman']:4d} {tc['XAS_EXAFS_XANES']:4d} {tc['Neutron_Synch_Rietveld']:4d} {tc['XPS']:4d} {tc['DFT_calc']:4d}")

    out = {
        "n_files": len(md_files),
        "missing_files": missing_files,
        "extra_files": extra_files,
        "quote_summary": {
            "total": len(quotes),
            "exact_line": exact_line_matches,
            "line_drift": drift_matches,
            "mismatch": mismatches,
        },
        "quotes": quote_results,
        "paper_summary": paper_summary,
    }
    with open(OUT_JSON, "w") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"\nSaved JSON to {OUT_JSON} and detailed evidence extract to {OUT_DIGEST}")


if __name__ == "__main__":
    main()
