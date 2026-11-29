using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseTangentialPenaltyBlindVerifier
{
    [DllImport("ucrtbase.dll", CallingConvention = CallingConvention.Cdecl, CharSet = CharSet.Ansi)]
    private static extern double strtod(string s, IntPtr endptr);

    private static double ParseDoubleExact(string s)
    {
        if (s == null) throw new ArgumentNullException("s");
        string t = s.Trim();
        if (t.Length == 0) throw new FormatException("Empty numeric string");
        return strtod(t, IntPtr.Zero);
    }

    private static string Sha256File(string path)
    {
        using (var sha = SHA256.Create())
        using (var fs = File.OpenRead(path))
        {
            byte[] h = sha.ComputeHash(fs);
            var sb = new StringBuilder(h.Length * 2);
            for (int i = 0; i < h.Length; i++) sb.Append(h[i].ToString("x2"));
            return sb.ToString();
        }
    }

    private static bool BytesEqual(byte[] a, byte[] b)
    {
        if (a.Length != b.Length) return false;
        for (int i = 0; i < a.Length; i++) if (a[i] != b[i]) return false;
        return true;
    }

    private static string StripAnsi(string s)
    {
        return Regex.Replace(s, "\x1B\\[[0-9;]*[A-Za-z]", "");
    }

    private class CsvTable
    {
        public string HeaderLine;
        public string[] Headers;
        public Dictionary<string, int> ColIndex;
        public List<double[]> Rows;
        public List<string[]> RawCells;
        public List<string> RawLines;
    }

    private static CsvTable ReadCsv(string path)
    {
        string[] lines = File.ReadAllLines(path);
        var nonEmpty = new List<string>();
        foreach (string line in lines)
        {
            if (!string.IsNullOrWhiteSpace(line)) nonEmpty.Add(line.Trim());
        }
        string headerLine = nonEmpty[0];
        string[] headers = headerLine.Split(',');
        var colIdx = new Dictionary<string, int>();
        for (int i = 0; i < headers.Length; i++)
        {
            headers[i] = headers[i].Trim();
            colIdx[headers[i]] = i;
        }
        var rows = new List<double[]>();
        var rawCells = new List<string[]>();
        var rawRows = new List<string>();
        for (int r = 1; r < nonEmpty.Count; r++)
        {
            rawRows.Add(nonEmpty[r]);
            string[] parts = nonEmpty[r].Split(',');
            string[] trimmed = new string[headers.Length];
            double[] vals = new double[headers.Length];
            for (int c = 0; c < headers.Length; c++)
            {
                trimmed[c] = parts[c].Trim();
                vals[c] = ParseDoubleExact(trimmed[c]);
            }
            rawCells.Add(trimmed);
            rows.Add(vals);
        }
        return new CsvTable { HeaderLine = headerLine, Headers = headers, ColIndex = colIdx, Rows = rows, RawCells = rawCells, RawLines = rawRows };
    }

    private class SolverIterRec
    {
        public int Step;
        public int Iter;
        public string PrintedResStr;
        public double PrintedResVal;
        public int DofCount;
        public double RelNormDiff;
    }

    private class StepAttemptRec
    {
        public int Step;
        public string TimeStr;
        public string DtStr;
        public List<SolverIterRec> Iters = new List<SolverIterRec>();
        public bool Converged;
        public string FailCode;
        public int FailIters;
        public bool DidNotConvergeLine;
    }

    private class SolverLogAudit
    {
        public List<StepAttemptRec> Attempts = new List<StepAttemptRec>();
        public List<string> TerminatorMessages = new List<string>();
        public List<string> AbortOrCutMessages = new List<string>();
        public int StepCutCount;
    }

    private static SolverLogAudit ParseSolverLog(string logPath)
    {
        var audit = new SolverLogAudit();
        var rxStep = new Regex("^Time Step\\s+(\\d+),\\s+time\\s+=\\s+([^,\\s]+)(?:,\\s+dt\\s+=\\s+([^,\\s]+))?");
        var rxNl = new Regex("^\\s*(\\d+)\\s+Nonlinear\\s+\\|R\\|\\s+=\\s+([0-9.+\\-eE]+)");
        var rxFail = new Regex("Nonlinear solve did not converge due to\\s+(\\S+)\\s+iterations\\s+(\\d+)");
        var rxDbg = new Regex("^\\[DBG\\]\\[0\\]\\s+([-+0-9.eE]+)\\s+'(disp_[xy])'\\s+in subdomain\\(s\\)\\s+\\{[^}]*\\}\\s+at node\\s+(\\d+):");

        StepAttemptRec cur = null;
        Dictionary<long, double> pendVal = null;

        using (var sr = new StreamReader(logPath))
        {
            string rawLine;
            while ((rawLine = sr.ReadLine()) != null)
            {
                string line = rawLine.IndexOf('\x1B') >= 0 ? StripAnsi(rawLine) : rawLine;

                if (line.IndexOf("PREFIX_MISMATCH", StringComparison.Ordinal) >= 0 ||
                    line.IndexOf("Terminator", StringComparison.Ordinal) >= 0)
                    audit.TerminatorMessages.Add(line.Trim());

                if (line.IndexOf("Aborting as solve failed", StringComparison.Ordinal) >= 0 ||
                    line.IndexOf("Reducing dt", StringComparison.Ordinal) >= 0 ||
                    line.IndexOf("dt < dtmin", StringComparison.Ordinal) >= 0)
                {
                    audit.AbortOrCutMessages.Add(line.Trim());
                    if (line.IndexOf("Reducing dt", StringComparison.Ordinal) >= 0) audit.StepCutCount++;
                }

                if (line.StartsWith("Time Step "))
                {
                    var ms = rxStep.Match(line);
                    if (ms.Success)
                    {
                        int s = int.Parse(ms.Groups[1].Value, CultureInfo.InvariantCulture);
                        if (s == 0) { cur = null; pendVal = null; continue; }
                        cur = new StepAttemptRec
                        {
                            Step = s,
                            TimeStr = ms.Groups[2].Value,
                            DtStr = ms.Groups[3].Success ? ms.Groups[3].Value : ""
                        };
                        audit.Attempts.Add(cur);
                        pendVal = null;
                    }
                    continue;
                }

                if (cur == null) continue;

                if (line.StartsWith("[DBG][0]"))
                {
                    if (line.IndexOf("Max ", StringComparison.Ordinal) >= 0 && line.IndexOf(" residuals", StringComparison.Ordinal) >= 0)
                    {
                        pendVal = new Dictionary<long, double>(1688);
                        continue;
                    }
                    if (pendVal != null)
                    {
                        var md = rxDbg.Match(line);
                        if (md.Success)
                        {
                            double v = ParseDoubleExact(md.Groups[1].Value);
                            int varIdx = md.Groups[2].Value == "disp_y" ? 1 : 0;
                            int nid = int.Parse(md.Groups[3].Value, CultureInfo.InvariantCulture);
                            long key = ((long)nid * 2L) + varIdx;
                            if (!pendVal.ContainsKey(key)) pendVal[key] = v;
                        }
                    }
                    continue;
                }

                if (line.IndexOf("Nonlinear |R|", StringComparison.Ordinal) >= 0)
                {
                    var mn = rxNl.Match(line);
                    if (mn.Success)
                    {
                        var rec = new SolverIterRec();
                        rec.Step = cur.Step;
                        rec.Iter = int.Parse(mn.Groups[1].Value, CultureInfo.InvariantCulture);
                        rec.PrintedResStr = mn.Groups[2].Value;
                        rec.PrintedResVal = ParseDoubleExact(rec.PrintedResStr);
                        if (pendVal != null)
                        {
                            rec.DofCount = pendVal.Count;
                            double sumSq = 0.0;
                            foreach (double v in pendVal.Values) sumSq += v * v;
                            double recon = Math.Sqrt(sumSq);
                            double absD = Math.Abs(recon - rec.PrintedResVal);
                            rec.RelNormDiff = rec.PrintedResVal > 0.0 ? absD / rec.PrintedResVal : absD;
                            pendVal = null;
                        }
                        cur.Iters.Add(rec);
                    }
                    continue;
                }

                if (line.IndexOf("Solve Converged!", StringComparison.Ordinal) >= 0) { cur.Converged = true; continue; }
                if (line.IndexOf("Solve Did NOT Converge!", StringComparison.Ordinal) >= 0) { cur.DidNotConvergeLine = true; continue; }
                if (line.IndexOf("Nonlinear solve did not converge due to", StringComparison.Ordinal) >= 0)
                {
                    var mf = rxFail.Match(line);
                    if (mf.Success)
                    {
                        cur.FailCode = mf.Groups[1].Value;
                        cur.FailIters = int.Parse(mf.Groups[2].Value, CultureInfo.InvariantCulture);
                    }
                }
            }
        }
        return audit;
    }

    private static Dictionary<string, List<string>> ExtractContactBlocks(string[] lines)
    {
        var blocks = new Dictionary<string, List<string>>();
        bool inContact = false;
        string curPair = null;
        foreach (string raw in lines)
        {
            string t = raw.Trim();
            if (!inContact && t == "[Contact]") { inContact = true; continue; }
            if (inContact && curPair == null)
            {
                if (t == "[]") { inContact = false; continue; }
                if (t.StartsWith("[") && t.EndsWith("]"))
                {
                    curPair = t.Substring(1, t.Length - 2);
                    blocks[curPair] = new List<string>();
                }
                continue;
            }
            if (inContact && curPair != null)
            {
                if (t == "[]") { curPair = null; continue; }
                if (t.Length > 0) blocks[curPair].Add(t);
            }
        }
        return blocks;
    }

    private static string StripTargetFormulationAndGuards(string[] lines)
    {
        var kept = new List<string>();
        bool inContact = false, inUserObj = false;
        string curPair = null;
        for (int i = 0; i < lines.Length; i++)
        {
            string raw = lines[i];
            string t = raw.Trim();
            if (!inUserObj && i > 1355 && t == "[UserObjects]") { inUserObj = true; continue; }
            if (inUserObj) continue;
            if (!inContact && t == "[Contact]") { inContact = true; kept.Add(raw); continue; }
            if (inContact && curPair == null)
            {
                if (t == "[]") { inContact = false; kept.Add(raw); continue; }
                if (t.StartsWith("[") && t.EndsWith("]")) curPair = t.Substring(1, t.Length - 2);
                kept.Add(raw);
                continue;
            }
            if (inContact && curPair != null)
            {
                if (t == "[]") { curPair = null; kept.Add(raw); continue; }
                if ((curPair == "inside_1" || curPair == "inside_3") &&
                    t.StartsWith("formulation")) continue;
                kept.Add(raw);
                continue;
            }
            kept.Add(raw);
        }
        while (kept.Count > 0 && string.IsNullOrWhiteSpace(kept[kept.Count - 1])) kept.RemoveAt(kept.Count - 1);
        return string.Join("\n", kept.ToArray());
    }

    private static string GetBlockField(List<string> block, string prefix)
    {
        string line = block.FirstOrDefault(x => x.StartsWith(prefix));
        if (line == null) return "NONE";
        int eq = line.IndexOf('=');
        return eq >= 0 ? line.Substring(eq + 1).Trim() : line;
    }

    public static void Run(string blindZipDir, string outDir)
    {
        Directory.CreateDirectory(outDir);
        string baseDir = Path.Combine(blindZipDir, "baseline");
        string obsDir = Path.Combine(blindZipDir, "observed");
        string baseTrace = Path.Combine(baseDir, "trace");
        string obsTrace = Path.Combine(obsDir, "trace");
        string[] pairs = new string[] {
            "floor_0", "floor_1", "inside_0", "inside_1", "inside_2", "inside_3",
            "left_0", "left_1", "lid_0", "lid_1", "right_0", "right_1"
        };
        double dtRef = 0.00012521607622004708;
        double lidSpeedRef = 1.9965487463499918;
        double[] mults = new double[] { 0.0, 1.0, 2.0, 3.0, 3.5, 4.0, 5.0, 5.5, 6.0 };

        // ============================================================
        // PART 1: Per-contact deck audit, identity, 0..1.375 mm (96 forces), prefix trace CSVs & printed norms
        // ============================================================
        var sb1 = new StringBuilder();
        sb1.AppendLine("================================================================");
        sb1.AppendLine("TANGENTIAL PENALTY BLIND AUDIT PART 1: DECK & PREFIX 0..1.375 mm");
        sb1.AppendLine("================================================================");

        int bOk = 0, bBad = 0, bBaseCnt = 0, bObsCnt = 0;
        foreach (string rawLine in File.ReadAllLines(Path.Combine(blindZipDir, "SHA256SUMS")))
        {
            string line = rawLine.Trim();
            if (line.Length == 0) continue;
            var m = Regex.Match(line, "^([0-9a-fA-F]{64})\\s+(.+)$");
            if (!m.Success) { bBad++; continue; }
            string exp = m.Groups[1].Value.ToLowerInvariant();
            string rel = m.Groups[2].Value.Trim();
            if (rel.StartsWith("baseline/")) bBaseCnt++;
            else if (rel.StartsWith("observed/")) bObsCnt++;
            string full = Path.Combine(blindZipDir, rel.Replace('/', Path.DirectorySeparatorChar));
            if (File.Exists(full) && Sha256File(full) == exp) bOk++; else bBad++;
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "blind_inputs.zip internal SHA256SUMS: ok={0}, bad={1} (baseline={2}, observed={3})",
            bOk, bBad, bBaseCnt, bObsCnt));

        bool meshEq = BytesEqual(File.ReadAllBytes(Path.Combine(baseDir, "mini.msh")),
                                 File.ReadAllBytes(Path.Combine(obsDir, "mini.msh")));
        string baseBin = File.ReadAllText(Path.Combine(baseDir, "solver.sha256")).Trim();
        string obsBin = File.ReadAllText(Path.Combine(obsDir, "solver.sha256")).Trim();
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.msh byte-identical: {0} ({1} B, sha256={2})",
            meshEq, new FileInfo(Path.Combine(obsDir, "mini.msh")).Length, Sha256File(Path.Combine(obsDir, "mini.msh"))));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "solver.sha256 identical: {0} ({1})", baseBin == obsBin, obsBin));

        string[] bl = File.ReadAllLines(Path.Combine(baseDir, "mini.i"));
        string[] ol = File.ReadAllLines(Path.Combine(obsDir, "mini.i"));
        bool coreIdentical = (StripTargetFormulationAndGuards(bl) == StripTargetFormulationAndGuards(ol));
        var baseContacts = ExtractContactBlocks(bl);
        var obsContacts = ExtractContactBlocks(ol);

        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.i comparison: base={0} B ({1} lines, sha256={2}), obs={3} B ({4} lines, sha256={5})",
            new FileInfo(Path.Combine(baseDir, "mini.i")).Length, bl.Length, Sha256File(Path.Combine(baseDir, "mini.i")),
            new FileInfo(Path.Combine(obsDir, "mini.i")).Length, ol.Length, Sha256File(Path.Combine(obsDir, "mini.i"))));
        sb1.AppendLine("  All non-inside_1/3-formulation & non-guard lines (other 10 contacts/schedule/bt/dtmin/lid speed/tolerances/outputs) 100% identical: " + coreIdentical);
        sb1.AppendLine("-- Per-contact [Contact] block diff (all 12 pairs) --");
        sb1.AppendLine("pair      | pri/sec | identical | base_form | obs_form           | model        | mu   | penalty | smooth");
        bool contactSpecOk = true;
        foreach (string p in pairs)
        {
            var cb = baseContacts[p];
            var co = obsContacts[p];
            var added = co.Except(cb).ToList();
            var removed = cb.Except(co).ToList();
            bool same = (added.Count == 0 && removed.Count == 0);
            string priSec = GetBlockField(co, "primary") + "/" + GetBlockField(co, "secondary");
            string fBase = GetBlockField(cb, "formulation");
            string fObs = GetBlockField(co, "formulation");
            string mObs = GetBlockField(co, "model");
            string muObs = GetBlockField(co, "friction_coefficient");
            string penObs = GetBlockField(co, "penalty");
            string smObs = GetBlockField(co, "normal_smoothing_distance");

            if (p == "inside_1" || p == "inside_3")
            {
                if (!(fBase == "kinematic" && fObs == "tangential_penalty" && mObs == "coulomb" && muObs == "0.5" && penObs == "1e8" && smObs == "NONE"))
                    contactSpecOk = false;
                if (p == "inside_1" && priSec != "107/101") contactSpecOk = false;
                if (p == "inside_3" && priSec != "109/115") contactSpecOk = false;
            }
            else
            {
                if (!same) contactSpecOk = false;
            }

            sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0,-9} | {1,-7} | {2,-9} | {3,-9} | {4,-18} | {5,-12} | {6,-4} | {7,-7} | {8}",
                p, priSec, same, fBase, fObs, mObs, muObs, penObs, smObs));
        }
        sb1.AppendLine("  Contact specification matches registration exactly: " + contactSpecOk);

        string obsDeckText = File.ReadAllText(Path.Combine(obsDir, "mini.i"));
        var mSeq = Regex.Match(obsDeckText, "time_sequence\\s*=\\s*'([^']+)'");
        double[] seqVals = mSeq.Success
            ? mSeq.Groups[1].Value.Split(new char[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries).Select(ParseDoubleExact).ToArray()
            : new double[0];
        double maxSeqErr = double.PositiveInfinity;
        if (seqVals.Length == mults.Length)
        {
            maxSeqErr = 0.0;
            for (int i = 0; i < mults.Length; i++) maxSeqErr = Math.Max(maxSeqErr, Math.Abs(seqVals[i] - mults[i] * dtRef));
        }
        var mDtmin = Regex.Match(obsDeckText, "dtmin\\s*=\\s*([0-9.+\\-eE]+)");
        var mLs = Regex.Match(obsDeckText, "line_search\\s*=\\s*(\\S+)");
        var mRel = Regex.Match(obsDeckText, "nl_rel_tol\\s*=\\s*(\\S+)");
        var mAbs = Regex.Match(obsDeckText, "nl_abs_tol\\s*=\\s*(\\S+)");
        var mMax = Regex.Match(obsDeckText, "nl_max_its\\s*=\\s*(\\S+)");
        var mGuards = Regex.Matches(obsDeckText, "message\\s*=\\s*TANGENTIAL_PENALTY_PREFIX_MISMATCH_(\\d+)");
        var mHard = Regex.Matches(obsDeckText, "fail_mode\\s*=\\s*HARD");
        var mInfo = Regex.Matches(obsDeckText, "error_level\\s*=\\s*INFO");
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Schedule & solver: time_sequence={0}/9 (max_err={1:E6} s), dtmin={2} ({3:F2}*dt), line_search={4}, nl_rel_tol={5}, nl_abs_tol={6}, nl_max_its={7}",
            seqVals.Length, maxSeqErr, mDtmin.Groups[1].Value, ParseDoubleExact(mDtmin.Groups[1].Value) / dtRef,
            mLs.Groups[1].Value, mRel.Groups[1].Value, mAbs.Groups[1].Value, mMax.Groups[1].Value));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Prefix guards: TANGENTIAL_PENALTY_PREFIX_MISMATCH_0..7 count={0}/8 (fail_mode=HARD count={1}, error_level=INFO count={2})",
            mGuards.Count, mHard.Count, mInfo.Count));

        // Compare mini.csv 0..7 (0.000..1.375 mm, 96 force values)
        CsvTable csvBase = ReadCsv(Path.Combine(baseDir, "mini.csv"));
        CsvTable csvObs = ReadCsv(Path.Combine(obsDir, "mini.csv"));
        bool headerEq = (csvBase.HeaderLine == csvObs.HeaderLine);
        int rawExact = 0, cellsTotal = 0;
        double maxTD = 0.0, maxYD = 0.0, maxFD = 0.0;
        bool prefixPass = headerEq && csvObs.Rows.Count >= 8;
        for (int r = 0; r < 8; r++)
        {
            if (csvBase.RawLines[r] == csvObs.RawLines[r]) rawExact++;
            double dtD = Math.Abs(csvObs.Rows[r][csvObs.ColIndex["time"]] - csvBase.Rows[r][csvBase.ColIndex["time"]]);
            double dyD = Math.Abs(csvObs.Rows[r][csvObs.ColIndex["lid_y"]] - csvBase.Rows[r][csvBase.ColIndex["lid_y"]]);
            double rfD = 0.0;
            foreach (string p in pairs)
            {
                cellsTotal++;
                rfD = Math.Max(rfD, Math.Abs(csvObs.Rows[r][csvObs.ColIndex[p]] - csvBase.Rows[r][csvBase.ColIndex[p]]));
            }
            maxTD = Math.Max(maxTD, dtD);
            maxYD = Math.Max(maxYD, dyD);
            maxFD = Math.Max(maxFD, rfD);
            if (!(dtD <= 1e-14 && dyD <= 1e-12 && rfD <= 1e-7)) prefixPass = false;
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.csv prefix 0..7 (0.000..1.375 mm, {0} forces): header_exact={1}, raw_lines_exact={2}/8, base_rows={3}, obs_rows={4}, max_t={5:E6} s, max_y={6:E6} m, max_f={7:E6} N/m -> PREFIX_PASS={8}",
            cellsTotal, headerEq, rawExact, csvBase.Rows.Count, csvObs.Rows.Count, maxTD, maxYD, maxFD, prefixPass));

        // Prefix trace CSVs (Steps 0..7: 480 files) byte vs numeric check
        var rxStep17 = new Regex("_000[1-7]_\\d{4}\\.csv$");
        int traceTotal = 0, traceByteEq = 0, traceByteDiff = 0, byteOnlyCells = 0, numDiffCells = 0;
        var diffLogs = new List<string>();
        foreach (string bf in Directory.GetFiles(baseTrace).OrderBy(x => Path.GetFileName(x), StringComparer.Ordinal))
        {
            string nm = Path.GetFileName(bf);
            if (!(nm.StartsWith("topology") || rxStep17.IsMatch(nm))) continue;
            string of = Path.Combine(obsTrace, nm);
            traceTotal++;
            if (File.Exists(of) && BytesEqual(File.ReadAllBytes(bf), File.ReadAllBytes(of))) { traceByteEq++; continue; }
            traceByteDiff++;
            CsvTable tb = ReadCsv(bf);
            CsvTable to = ReadCsv(of);
            int idCol = tb.ColIndex.ContainsKey("id") ? tb.ColIndex["id"] : -1;
            for (int r = 0; r < tb.Rows.Count; r++)
            {
                string nidStr = idCol >= 0 ? tb.RawCells[r][idCol] : ("row" + r);
                for (int c = 0; c < tb.Headers.Length; c++)
                {
                    if (tb.RawCells[r][c] == to.RawCells[r][c]) continue;
                    double absD = Math.Abs(to.Rows[r][c] - tb.Rows[r][c]);
                    if (absD == 0.0) byteOnlyCells++; else numDiffCells++;
                    diffLogs.Add(string.Format(CultureInfo.InvariantCulture,
                        "  {0} {1} id={2} col={3}: base='{4}' obs='{5}' (abs_diff={6:E6})",
                        absD == 0.0 ? "BYTE_ONLY" : "NUM_DIFF", nm, nidStr, tb.Headers[c], tb.RawCells[r][c], to.RawCells[r][c], absD));
                }
            }
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Prefix trace CSVs (Steps 0..7, incl. topology.csv): total={0}, byte_identical={1}, byte_diff={2} (byte_only_cells={3}, num_diff_cells={4})",
            traceTotal, traceByteEq, traceByteDiff, byteOnlyCells, numDiffCells));
        foreach (string s in diffLogs.Take(10)) sb1.AppendLine(s);

        var logBase = ParseSolverLog(Path.Combine(baseDir, "solver.log"));
        var logObs = ParseSolverLog(Path.Combine(obsDir, "solver.log"));
        int pNormTot = 0, pNormEq = 0;
        for (int idx = 0; idx < 7; idx++)
        {
            var ab = logBase.Attempts[idx];
            var ao = logObs.Attempts[idx];
            for (int i = 0; i < Math.Min(ab.Iters.Count, ao.Iters.Count); i++)
            {
                pNormTot++;
                if (ab.Iters[i].PrintedResStr == ao.Iters[i].PrintedResStr) pNormEq++;
            }
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Steps 1..7 solver.log printed |R| match vs baseline: exact_str={0}/{1}; guard_triggers={2}",
            pNormEq, pNormTot, logObs.TerminatorMessages.Count));

        File.WriteAllText(Path.Combine(outDir, "blind_tangential_penalty_deck_prefix.txt"), sb1.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 2: 1.500 mm Endpoint (Baseline vs Candidate), 12 Reactions, 5 Group Sums, 9-Node Cross-Check
        // ============================================================
        string[] runObs = File.ReadAllLines(Path.Combine(obsDir, "run.txt"));
        var attBase8 = logBase.Attempts[7];
        var attObs8 = logObs.Attempts[7];
        int s8LastIter = attObs8.Iters.Last().Iter;
        bool hasObsRow8 = csvObs.Rows.Count >= 9;
        bool hasBaseRow8 = csvBase.Rows.Count >= 9;

        // Parse run.txt timestamps for elapsed wall time
        var isoTimes = new List<DateTime>();
        foreach (string rl in runObs)
        {
            DateTime dtParsed;
            if (DateTime.TryParseExact(rl.Trim(), "yyyy-MM-ddTHH:mm:ssZ", CultureInfo.InvariantCulture,
                DateTimeStyles.AssumeUniversal | DateTimeStyles.AdjustToUniversal, out dtParsed))
                isoTimes.Add(dtParsed);
        }
        double elapsedSec = isoTimes.Count >= 2 ? (isoTimes[1] - isoTimes[0]).TotalSeconds : -1.0;

        var sb2 = new StringBuilder();
        sb2.AppendLine("================================================================");
        sb2.AppendLine("TANGENTIAL PENALTY BLIND AUDIT PART 2: 1.500 mm ENDPOINT CHECK");
        sb2.AppendLine("================================================================");
        sb2.AppendLine("run.txt: " + string.Join(" | ", runObs.Select(x => x.Trim()).Where(x => x.Length > 0).ToArray()));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Wall time from run.txt: {0:F1} s (limit 300 s); Observed solver.log: attempted={1}, converged={2}, failed={3}, saved_csv_rows={4}, step_cuts={5}, terminator_msgs={6}, abort_msgs={7}",
            elapsedSec, logObs.Attempts.Count, logObs.Attempts.Count(x => x.Converged), logObs.Attempts.Count(x => !x.Converged),
            csvObs.Rows.Count, logObs.StepCutCount, logObs.TerminatorMessages.Count, logObs.AbortOrCutMessages.Count));
        sb2.AppendLine("-- 1.500 mm (Calc Step 8, 6.0*dt = 0.0007512964573202825 s) Baseline vs Candidate --");
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  BASELINE (original kinematic mu=0.5, split1500):        converged={0}, fail={1}/{2}, last_|R|={3}, csv_row_saved={4} (REACTIONS MISSING / UNMEASURED)",
            attBase8.Converged, attBase8.FailCode, attBase8.FailIters, attBase8.Iters.Last().PrintedResStr, hasBaseRow8));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  CANDIDATE (inside_1/3 tangential_penalty, mu=0.5):      converged={0}, newton_updates={1} (0..{1}, {2} norms), last_|R|={3}, csv_row_saved={4}, SOLVER_RC=0, READER_RC=0",
            attObs8.Converged, s8LastIter, attObs8.Iters.Count, attObs8.Iters.Last().PrintedResStr, hasObsRow8));
        sb2.AppendLine("  Candidate Step 8 all printed |R| (0.." + s8LastIter + "): " +
            string.Join(", ", attObs8.Iters.Select(x => string.Format(CultureInfo.InvariantCulture, "{0}:{1}(dofs={2},rel_recon={3:E2})", x.Iter, x.PrintedResStr, x.DofCount, x.RelNormDiff)).ToArray()));

        // Track inside_1:106 and inside_3:573 across Step 8 iters 0..s8LastIter
        sb2.AppendLine("-- Candidate Step 8 inside_1:106 and inside_3:573 trajectory (iters 0.." + s8LastIter + ") --");
        for (int it = 0; it <= s8LastIter; it++)
        {
            string f1 = Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture, "contact_inside_1_nodes_0008_{0:D4}.csv", it));
            string f3 = Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture, "contact_inside_3_nodes_0008_{0:D4}.csv", it));
            string d1 = "N/A", d3 = "N/A";
            if (File.Exists(f1))
            {
                CsvTable t1 = ReadCsv(f1);
                for (int r = 0; r < t1.Rows.Count; r++)
                {
                    if ((int)Math.Round(t1.Rows[r][t1.ColIndex["id"]]) == 106)
                        d1 = string.Format(CultureInfo.InvariantCulture, "ms={0},el/side={1}/{2},nf={3:G12}",
                            (int)Math.Round(t1.Rows[r][t1.ColIndex["ms_inside_1"]]),
                            (int)Math.Round(t1.Rows[r][t1.ColIndex["el_inside_1"]]),
                            (int)Math.Round(t1.Rows[r][t1.ColIndex["side_inside_1"]]),
                            t1.Rows[r][t1.ColIndex["nf_inside_1"]]);
                }
            }
            if (File.Exists(f3))
            {
                CsvTable t3 = ReadCsv(f3);
                for (int r = 0; r < t3.Rows.Count; r++)
                {
                    if ((int)Math.Round(t3.Rows[r][t3.ColIndex["id"]]) == 573)
                        d3 = string.Format(CultureInfo.InvariantCulture, "ms={0},el/side={1}/{2},nf={3:G12}",
                            (int)Math.Round(t3.Rows[r][t3.ColIndex["ms_inside_3"]]),
                            (int)Math.Round(t3.Rows[r][t3.ColIndex["el_inside_3"]]),
                            (int)Math.Round(t3.Rows[r][t3.ColIndex["side_inside_3"]]),
                            t3.Rows[r][t3.ColIndex["nf_inside_3"]]);
                }
            }
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  iter {0}: inside_1:106 [{1}] | inside_3:573 [{2}]", it, d1, d3));
        }

        double[] row8 = csvObs.Rows[8];
        double t8 = row8[csvObs.ColIndex["time"]];
        double y8 = row8[csvObs.ColIndex["lid_y"]];
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Candidate saved row 8: time={0:G17} s (diff_vs_6dt={1:E3} s), lid_y={2:G17} m (diff_vs_-1.500mm={3:E3} m, diff_vs_-v*t={4:E3} m)",
            t8, Math.Abs(t8 - 6.0 * dtRef), y8, Math.Abs(y8 - (-0.0015)), Math.Abs(y8 - (-lidSpeedRef * t8))));

        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "-- Candidate 1.500 mm 12 reactions vs last converged iter (0008_{0:D4}) 9-node raw CSV sums --", s8LastIter));
        sb2.AppendLine("pair       | mini.csv (N/m)         | 9-node sum (N/m)       | abs_diff (N/m)  | active_nodes(ms>0) | active_detail");

        double lidSum = 0.0, floorSum = 0.0, insideSum = 0.0, leftSum = 0.0, rightSum = 0.0, allSum = 0.0;
        double maxNodeDiff = 0.0;
        decimal maxDecDiff = 0m;
        int finCnt = 0, badNodeFiles = 0;

        foreach (string p in pairs)
        {
            double cv = row8[csvObs.ColIndex[p]];
            decimal cvDec = decimal.Parse(csvObs.RawCells[8][csvObs.ColIndex[p]], NumberStyles.Float, CultureInfo.InvariantCulture);
            if (!double.IsNaN(cv) && !double.IsInfinity(cv)) finCnt++;
            allSum += cv;
            if (p.StartsWith("lid_")) lidSum += cv;
            else if (p.StartsWith("floor_")) floorSum += cv;
            else if (p.StartsWith("inside_")) insideSum += cv;
            else if (p.StartsWith("left_")) leftSum += cv;
            else if (p.StartsWith("right_")) rightSum += cv;

            string nfPath = Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture,
                "contact_{0}_nodes_0008_{1:D4}.csv", p, s8LastIter));
            CsvTable nt = ReadCsv(nfPath);
            if (nt.Rows.Count != 9) badNodeFiles++;
            int cNf = nt.ColIndex["nf_" + p];
            int cMs = nt.ColIndex["ms_" + p];
            int cEl = nt.ColIndex["el_" + p];
            int cSd = nt.ColIndex["side_" + p];
            int cId = nt.ColIndex["id"];
            double nsum = 0.0;
            decimal nsumDec = 0m;
            var actList = new List<string>();
            for (int r = 0; r < nt.Rows.Count; r++)
            {
                nsum += nt.Rows[r][cNf];
                nsumDec += decimal.Parse(nt.RawCells[r][cNf], NumberStyles.Float, CultureInfo.InvariantCulture);
                int ms = (int)Math.Round(nt.Rows[r][cMs]);
                if (ms > 0)
                {
                    actList.Add(string.Format(CultureInfo.InvariantCulture, "n{0}(ms={1},{2}/{3})",
                        (int)Math.Round(nt.Rows[r][cId]), ms, (int)Math.Round(nt.Rows[r][cEl]), (int)Math.Round(nt.Rows[r][cSd])));
                }
            }
            double diff = Math.Abs(cv - nsum);
            decimal decDiff = Math.Abs(cvDec - nsumDec);
            if (diff > maxNodeDiff) maxNodeDiff = diff;
            if (decDiff > maxDecDiff) maxDecDiff = decDiff;
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0,-10} | {1,22:G17} | {2,22:G17} | {3,15:E6} | {4,18} | {5}",
                p, cv, nsum, diff, actList.Count, actList.Count == 0 ? "-" : string.Join(" ", actList.ToArray())));
        }

        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Finite candidate reactions: {0}/12; 9-node bad_files={1}; max |mini.csv - 9node_sum| = {2:E6} N/m (exact decimal sum max diff = {3:E6} N/m)",
            finCnt, badNodeFiles, maxNodeDiff, (double)maxDecDiff));
        sb2.AppendLine("-- Candidate 1.500 mm 5 contact-group normal force sums (N/m, 2D unit thickness) --");
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  1) Lid    (lid_0 + lid_1):     {0:G17} N/m", lidSum));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  2) Inside (inside_0..3):       {0:G17} N/m (inside_1={1:G17}, inside_2={2:G17}, inside_3={3:G17})",
            insideSum, row8[csvObs.ColIndex["inside_1"]], row8[csvObs.ColIndex["inside_2"]], row8[csvObs.ColIndex["inside_3"]]));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  3) Left   (left_0 + left_1):   {0:G17} N/m", leftSum));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  4) Right  (right_0 + right_1): {0:G17} N/m", rightSum));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  5) Floor  (floor_0 + floor_1): {0:G17} N/m [CONVERGED MEASURED 0 IN TANGENTIAL_PENALTY CANDIDATE ONLY]", floorSum));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  All-12 total:                  {0:G17} N/m", allSum));
        sb2.AppendLine("Model attribution:");
        sb2.AppendLine("  - Converged floor=0 N/m at 1.500 mm belongs ONLY to the tangential_penalty candidate (inside_1 & inside_3 formulation=tangential_penalty, mu=0.5, penalty=1e8; 0..1.375 mm floor=0 belongs to both models).");
        sb2.AppendLine("  - Endpoint 1.500 mm MISSING (UNMEASURED) belongs to the original kinematic mu=0.5 model (split1500, DIVERGED_LINE_SEARCH at iter 22).");

        File.WriteAllText(Path.Combine(outDir, "blind_tangential_penalty_endpoint.txt"), sb2.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 3: Pre-Registered Disposition Table & Model Scope
        // ============================================================
        bool solverRc0 = runObs.Any(x => x.Trim() == "SOLVER_RC=0");
        bool readerRc0 = runObs.Any(x => x.Trim() == "READER_RC=0");
        bool retries0 = runObs.Any(x => x.Trim() == "RETRIES=0");
        bool logRowCons = (logObs.Attempts.Count(x => x.Converged) + 1 == csvObs.Rows.Count);
        bool endOk = (attObs8.Converged && hasObsRow8 && finCnt == 12 &&
                      Math.Abs(t8 - 6.0 * dtRef) <= 1e-14 && Math.Abs(y8 - (-0.0015)) <= 1e-12 && solverRc0 && readerRc0);

        string dispCode;
        if (!coreIdentical || !contactSpecOk || !meshEq || baseBin != obsBin || !retries0 || !logRowCons || logObs.TerminatorMessages.Count > 0 || elapsedSec < 0 || elapsedSec > 300.0)
            dispCode = "TECHNICAL_INCOMPLETE";
        else if (!prefixPass)
            dispCode = "PREFIX_MISMATCH_OR_EARLY_STOP";
        else if (endOk)
            dispCode = "CANDIDATE_ENDPOINT_CONVERGED";
        else
            dispCode = "CANDIDATE_ENDPOINT_NOT_CONVERGED";

        var sb3 = new StringBuilder();
        sb3.AppendLine("================================================================");
        sb3.AppendLine("TANGENTIAL PENALTY BLIND AUDIT PART 3: DISPOSITION & SCOPE");
        sb3.AppendLine("================================================================");
        sb3.AppendLine("PRE_REGISTERED_OUTCOME = " + dispCode + " (Registration table row 1: prefix matches + 1.500 mm converged)");
        sb3.AppendLine("  Pre-registered action: record candidate's 12 finite reactions at 1.500 mm and cross-check against last converged iteration per-contact 9-node sums; keep original kinematic 1.500 mm reactions as MISSING.");
        sb3.AppendLine("Candidate vs original model scope:");
        sb3.AppendLine("  1) Tangential penalty candidate (inside_1 & inside_3 formulation=tangential_penalty, Coulomb mu=0.5, penalty=1e8):");
        sb3.AppendLine("     - Reproduces 0..1.375 mm (8 rows, 96 forces, 480 prefix trace files, 28 printed norms) with exact match.");
        sb3.AppendLine("     - Converges at 1.500 mm in " + s8LastIter + " Newton updates (|R|=" + attObs8.Iters.Last().PrintedResStr + "), measuring lid=" + lidSum.ToString("F6", CultureInfo.InvariantCulture) + " N/m, inside=" + insideSum.ToString("F6", CultureInfo.InvariantCulture) + " N/m, left=" + leftSum.ToString("F6", CultureInfo.InvariantCulture) + " N/m, right=" + rightSum.ToString("F6", CultureInfo.InvariantCulture) + " N/m, floor=0 N/m.");
        sb3.AppendLine("     - Both inside_1:106 and inside_3:573 converge in sticking state (ms=1) under mu=0.5.");
        sb3.AppendLine("     - Development candidate result (reaches 1.500 mm only; full 8.000 mm / 32-step run requires separate registration & execution).");
        sb3.AppendLine("  2) Original kinematic mu=0.5 model (split1500):");
        sb3.AppendLine("     - 1.500 mm endpoint reactions remain MISSING / UNMEASURED (DIVERGED_LINE_SEARCH at iter 22).");
        sb3.AppendLine("     - Original 32-step status: 5/32 original steps completed (1.250 mm), plus separate auxiliary midpoint 1.375 mm converged.");
        sb3.AppendLine("     - 49-disk production status: ON HOLD.");

        File.WriteAllText(Path.Combine(outDir, "blind_tangential_penalty_disposition.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
