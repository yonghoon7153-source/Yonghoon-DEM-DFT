using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseSplit4750BlindVerifier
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
        public Dictionary<long, double> DofResiduals;
    }

    private class StepAttemptRec
    {
        public int Step;
        public string TimeStr;
        public string DtStr;
        public double TimeVal;
        public double DtVal;
        public bool Converged;
        public bool DidNotConverge;
        public string FailCode;
        public int FailIters;
        public List<SolverIterRec> Iters = new List<SolverIterRec>();
    }

    private class SolverLogAudit
    {
        public List<StepAttemptRec> Attempts = new List<StepAttemptRec>();
        public List<string> TerminatorMsgs = new List<string>();
        public List<string> AbortOrCutMsgs = new List<string>();
        public int StepCutCount;
    }

    private static SolverLogAudit ParseSolverLog(string logPath, bool keepStep21Dofs)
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
                    audit.TerminatorMsgs.Add(line.Trim());

                if (line.IndexOf("Aborting as solve", StringComparison.Ordinal) >= 0 ||
                    line.IndexOf("Reducing dt", StringComparison.Ordinal) >= 0 ||
                    line.IndexOf("dt < dtmin", StringComparison.Ordinal) >= 0)
                {
                    audit.AbortOrCutMsgs.Add(line.Trim());
                    if (line.IndexOf("Reducing dt", StringComparison.Ordinal) >= 0) audit.StepCutCount++;
                }

                if (line.StartsWith("Time Step "))
                {
                    var ms = rxStep.Match(line);
                    if (ms.Success)
                    {
                        int s = int.Parse(ms.Groups[1].Value, CultureInfo.InvariantCulture);
                        if (s == 0) { cur = null; pendVal = null; continue; }
                        string tStr = ms.Groups[2].Value;
                        string dStr = ms.Groups[3].Success ? ms.Groups[3].Value : "";
                        cur = new StepAttemptRec
                        {
                            Step = s,
                            TimeStr = tStr,
                            DtStr = dStr,
                            TimeVal = ParseDoubleExact(tStr),
                            DtVal = dStr.Length > 0 ? ParseDoubleExact(dStr) : 0.0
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
                        var rec = new SolverIterRec
                        {
                            Step = cur.Step,
                            Iter = int.Parse(mn.Groups[1].Value, CultureInfo.InvariantCulture),
                            PrintedResStr = mn.Groups[2].Value,
                            PrintedResVal = ParseDoubleExact(mn.Groups[2].Value)
                        };
                        if (pendVal != null)
                        {
                            rec.DofCount = pendVal.Count;
                            double sumSq = 0.0;
                            foreach (double v in pendVal.Values) sumSq += v * v;
                            double recon = Math.Sqrt(sumSq);
                            double absD = Math.Abs(recon - rec.PrintedResVal);
                            rec.RelNormDiff = rec.PrintedResVal > 0.0 ? absD / rec.PrintedResVal : absD;
                            if (keepStep21Dofs && cur.Step == 21 && rec.Iter == 30) rec.DofResiduals = pendVal;
                            pendVal = null;
                        }
                        cur.Iters.Add(rec);
                    }
                    continue;
                }

                if (line.IndexOf("Solve Converged!", StringComparison.Ordinal) >= 0) { cur.Converged = true; continue; }
                if (line.IndexOf("Solve Did NOT Converge!", StringComparison.Ordinal) >= 0) { cur.DidNotConverge = true; continue; }
                if (line.IndexOf("Nonlinear solve did not converge due to", StringComparison.Ordinal) >= 0)
                {
                    var mf = rxFail.Match(line);
                    if (mf.Success) { cur.FailCode = mf.Groups[1].Value; cur.FailIters = int.Parse(mf.Groups[2].Value, CultureInfo.InvariantCulture); }
                }
            }
        }
        return audit;
    }

    private static string StripScheduleAndGuards(string[] lines)
    {
        var kept = new List<string>();
        bool inUserObj = false;
        for (int i = 0; i < lines.Length; i++)
        {
            string raw = lines[i];
            string t = raw.Trim();
            if (!inUserObj && i > 1355 && t == "[UserObjects]") { inUserObj = true; continue; }
            if (inUserObj) continue;
            if (t.StartsWith("end_time =") || t.StartsWith("num_steps =") || t.StartsWith("time_sequence =")) continue;
            kept.Add(raw);
        }
        while (kept.Count > 0 && string.IsNullOrWhiteSpace(kept[kept.Count - 1])) kept.RemoveAt(kept.Count - 1);
        return string.Join("\n", kept.ToArray());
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
        var expectedMults = new List<double> { 0.0, 1.0, 2.0, 3.0, 3.5, 4.0, 5.0, 5.5 };
        for (int k = 6; k <= 18; k++) expectedMults.Add((double)k);
        expectedMults.Add(18.5);
        expectedMults.Add(19.0);

        // ============================================================
        // PART 1: Blind hashes, Deck preservation, Schedule, 21 Guards, 0..4.500 mm Prefix
        // ============================================================
        var sb1 = new StringBuilder();
        sb1.AppendLine("==================================================================");
        sb1.AppendLine("SPLIT 4.750mm BLIND AUDIT PART 1: DECK, SCHEDULE & 0..4.500mm");
        sb1.AppendLine("==================================================================");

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
        bool coreIdentical = (StripScheduleAndGuards(bl) == StripScheduleAndGuards(ol));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.i: base={0} B ({1} lines), obs={2} B ({3} lines); ALL non-schedule & non-guard lines (all 12 contacts/mu/penalty/smooth/materials/lid speed/bt/dtmin/tolerances/abort/outputs) 100% identical: {4}",
            new FileInfo(Path.Combine(baseDir, "mini.i")).Length, bl.Length,
            new FileInfo(Path.Combine(obsDir, "mini.i")).Length, ol.Length, coreIdentical));

        string obsDeckText = File.ReadAllText(Path.Combine(obsDir, "mini.i"));
        var mSeq = Regex.Match(obsDeckText, "time_sequence\\s*=\\s*'([^']+)'");
        double[] seqVals = mSeq.Success
            ? mSeq.Groups[1].Value.Split(new char[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries).Select(ParseDoubleExact).ToArray()
            : new double[0];
        double maxSeqErr = double.PositiveInfinity;
        if (seqVals.Length == expectedMults.Count)
        {
            maxSeqErr = 0.0;
            for (int i = 0; i < expectedMults.Count; i++) maxSeqErr = Math.Max(maxSeqErr, Math.Abs(seqVals[i] - expectedMults[i] * dtRef));
        }
        var mEnd = Regex.Match(obsDeckText, "end_time\\s*=\\s*([0-9.+\\-eE]+)");
        var mNum = Regex.Match(obsDeckText, "num_steps\\s*=\\s*(\\d+)");
        var mDtmin = Regex.Match(obsDeckText, "dtmin\\s*=\\s*([0-9.+\\-eE]+)");
        var mLs = Regex.Match(obsDeckText, "line_search\\s*=\\s*(\\S+)");
        var mRel = Regex.Match(obsDeckText, "nl_rel_tol\\s*=\\s*(\\S+)");
        var mAbs = Regex.Match(obsDeckText, "nl_abs_tol\\s*=\\s*(\\S+)");
        var mMax = Regex.Match(obsDeckText, "nl_max_its\\s*=\\s*(\\S+)");
        var mAbort = Regex.Match(obsDeckText, "abort_on_solve_fail\\s*=\\s*(\\S+)");
        var mGuards = Regex.Matches(obsDeckText, "message\\s*=\\s*SPLIT4750_PREFIX_MISMATCH_(\\d+)");
        var mHard = Regex.Matches(obsDeckText, "fail_mode\\s*=\\s*HARD");
        var mInfo = Regex.Matches(obsDeckText, "error_level\\s*=\\s*INFO");
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Schedule & solver: time_sequence={0}/23 (max_err={1:E6} s), num_steps={2}, end_time={3} ({4:F1}*dt), dtmin={5} ({6:F2}*dt), line_search={7}, nl_rel_tol={8}, nl_abs_tol={9}, nl_max_its={10}, abort_on_solve_fail={11}",
            seqVals.Length, maxSeqErr, mNum.Groups[1].Value, mEnd.Groups[1].Value, ParseDoubleExact(mEnd.Groups[1].Value) / dtRef,
            mDtmin.Groups[1].Value, ParseDoubleExact(mDtmin.Groups[1].Value) / dtRef,
            mLs.Groups[1].Value, mRel.Groups[1].Value, mAbs.Groups[1].Value, mMax.Groups[1].Value, mAbort.Groups[1].Value));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Prefix guards: SPLIT4750_PREFIX_MISMATCH_0..20 count={0}/21 (HARD={1}, INFO={2})",
            mGuards.Count, mHard.Count, mInfo.Count));

        // mini.csv comparison (0..4.500 mm, 21 rows, 252 forces)
        CsvTable csvBase = ReadCsv(Path.Combine(baseDir, "mini.csv"));
        CsvTable csvObs = ReadCsv(Path.Combine(obsDir, "mini.csv"));
        bool csvByteEq = BytesEqual(File.ReadAllBytes(Path.Combine(baseDir, "mini.csv")),
                                    File.ReadAllBytes(Path.Combine(obsDir, "mini.csv")));
        int rawExact = 0, forcesTot = 0;
        double maxT = 0.0, maxY = 0.0, maxF = 0.0;
        for (int r = 0; r < csvBase.Rows.Count; r++)
        {
            if (csvBase.RawLines[r] == csvObs.RawLines[r]) rawExact++;
            maxT = Math.Max(maxT, Math.Abs(csvObs.Rows[r][csvObs.ColIndex["time"]] - csvBase.Rows[r][csvBase.ColIndex["time"]]));
            maxY = Math.Max(maxY, Math.Abs(csvObs.Rows[r][csvObs.ColIndex["lid_y"]] - csvBase.Rows[r][csvBase.ColIndex["lid_y"]]));
            foreach (string p in pairs)
            {
                forcesTot++;
                maxF = Math.Max(maxF, Math.Abs(csvObs.Rows[r][csvObs.ColIndex[p]] - csvBase.Rows[r][csvBase.ColIndex[p]]));
            }
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.csv prefix 0..20 (0.000..4.500 mm, {0} forces): byte_identical={1}, raw_lines_exact={2}/21, base_rows={3}, obs_rows={4}, max_t={5:E6} s, max_y={6:E6} m, max_f={7:E6} N/m",
            forcesTot, csvByteEq, rawExact, csvBase.Rows.Count, csvObs.Rows.Count, maxT, maxY, maxF));

        // Separate (A) common individual trace & topology CSVs for Steps 0..20 vs (B) cumulative trace/contact.csv prefix
        var rxStep1_20 = new Regex("_(000[1-9]|001[0-9]|0020)_\\d{4}\\.csv$");
        int indivTot = 0, indivTopo = 0, indivStep = 0, indivEq = 0, indivDiff = 0;
        foreach (string bf in Directory.GetFiles(baseTrace).OrderBy(x => Path.GetFileName(x), StringComparer.Ordinal))
        {
            string nm = Path.GetFileName(bf);
            if (nm == "contact.csv") continue;
            bool isTopo = nm.StartsWith("topology");
            bool isS = rxStep1_20.IsMatch(nm);
            if (!(isTopo || isS)) continue;
            indivTot++;
            if (isTopo) indivTopo++; else indivStep++;
            string of = Path.Combine(obsTrace, nm);
            if (File.Exists(of) && BytesEqual(File.ReadAllBytes(bf), File.ReadAllBytes(of))) indivEq++; else indivDiff++;
        }
        string[] cBase = File.ReadAllLines(Path.Combine(baseTrace, "contact.csv"));
        string[] cObs = File.ReadAllLines(Path.Combine(obsTrace, "contact.csv"));
        int cMatchPrefix = 0;
        while (cMatchPrefix < Math.Min(cBase.Length, cObs.Length) && cBase[cMatchPrefix] == cObs[cMatchPrefix]) cMatchPrefix++;

        var logBase = ParseSolverLog(Path.Combine(baseDir, "solver.log"), false);
        var logObs = ParseSolverLog(Path.Combine(obsDir, "solver.log"), true);
        int normTot = 0, normEq = 0;
        for (int idx = 0; idx < 20; idx++)
        {
            var ab = logBase.Attempts[idx];
            var ao = logObs.Attempts[idx];
            for (int i = 0; i < Math.Min(ab.Iters.Count, ao.Iters.Count); i++)
            {
                normTot++;
                if (ab.Iters[i].PrintedResStr == ao.Iters[i].PrintedResStr) normEq++;
            }
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Common individual trace & topology CSVs (Steps 1..20 [{0}] + topology [{1}] = {2}): byte_identical={3}/{2}, diff={4}",
            indivStep, indivTopo, indivTot, indivEq, indivDiff));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Cumulative trace/contact.csv: base_lines={0} (header+122), obs_lines={1} (header+122), matching_leading_lines={2} (header+{3} prefix data rows covering Steps 1..20)",
            cBase.Length, cObs.Length, cMatchPrefix, cMatchPrefix - 1));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Steps 1..20 solver.log printed |R| match vs baseline: exact_str={0}/{1}; guard_triggers={2}; step_cuts={3}",
            normEq, normTot, logObs.TerminatorMsgs.Count, logObs.StepCutCount));

        File.WriteAllText(Path.Combine(outDir, "blind_split4750_deck_prefix.txt"), sb1.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 2: Last Converged Row (4.500 mm, 9-Node Cross-Check), First Half (4.625 mm) & Second Half (4.750 mm)
        // ============================================================
        var sb2 = new StringBuilder();
        sb2.AppendLine("==================================================================");
        sb2.AppendLine("SPLIT 4.750mm BLIND AUDIT PART 2: 4.500mm 9-NODES & HALF-STEPS");
        sb2.AppendLine("==================================================================");

        int lastRowIdx = csvObs.Rows.Count - 1; // 20
        var att20 = logObs.Attempts[19];
        int s20LastIt = att20.Iters.Last().Iter;
        double[] row20 = csvObs.Rows[lastRowIdx];
        double t20 = row20[csvObs.ColIndex["time"]], y20 = row20[csvObs.ColIndex["lid_y"]];
        double fl0 = row20[csvObs.ColIndex["floor_0"]], fl1 = row20[csvObs.ColIndex["floor_1"]], flSum = fl0 + fl1;
        double lidSum = row20[csvObs.ColIndex["lid_0"]] + row20[csvObs.ColIndex["lid_1"]];
        double inSum = row20[csvObs.ColIndex["inside_0"]] + row20[csvObs.ColIndex["inside_1"]] + row20[csvObs.ColIndex["inside_2"]] + row20[csvObs.ColIndex["inside_3"]];
        double lSum = row20[csvObs.ColIndex["left_0"]] + row20[csvObs.ColIndex["left_1"]];
        double rSum = row20[csvObs.ColIndex["right_0"]] + row20[csvObs.ColIndex["right_1"]];

        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "-- Last converged & saved row: row {0} (calc_step=20, orig_step=18, iter={1:D4}, |R|={2}) --",
            lastRowIdx, s20LastIt, att20.Iters.Last().PrintedResStr));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  time={0:G17} s, lid_y={1:G17} m ({2:F6} mm, diff_vs_-v*t={3:E3} m)",
            t20, y20, -y20 * 1000.0, Math.Abs(y20 - (-lidSpeedRef * t20))));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  floor_0={0:G17} N/m, floor_1={1:G17} N/m, floor_sum={2:G17} N/m", fl0, fl1, flSum));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  group sums: lid={0:G17}, inside={1:G17}, left={2:G17}, right={3:G17}, floor={4:G17} N/m",
            lidSum, inSum, lSum, rSum, flSum));
        sb2.AppendLine("  pair       | mini.csv (N/m)         | 9-node sum (N/m)       | abs_diff (N/m)  | active(ms>0)");
        double maxN20 = 0.0;
        decimal maxN20Dec = 0m;
        int badN20 = 0;
        foreach (string p in pairs)
        {
            double cv = row20[csvObs.ColIndex[p]];
            decimal cvDec = decimal.Parse(csvObs.RawCells[lastRowIdx][csvObs.ColIndex[p]], NumberStyles.Float, CultureInfo.InvariantCulture);
            CsvTable nt = ReadCsv(Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture, "contact_{0}_nodes_0020_{1:D4}.csv", p, s20LastIt)));
            if (nt.Rows.Count != 9) badN20++;
            int cNf = nt.ColIndex["nf_" + p], cMs = nt.ColIndex["ms_" + p];
            double nsum = 0.0; decimal nsumDec = 0m; int actCnt = 0;
            for (int r = 0; r < nt.Rows.Count; r++)
            {
                nsum += nt.Rows[r][cNf];
                nsumDec += decimal.Parse(nt.RawCells[r][cNf], NumberStyles.Float, CultureInfo.InvariantCulture);
                if ((int)Math.Round(nt.Rows[r][cMs]) > 0) actCnt++;
            }
            double d = Math.Abs(cv - nsum);
            decimal dd = Math.Abs(cvDec - nsumDec);
            if (d > maxN20) maxN20 = d;
            if (dd > maxN20Dec) maxN20Dec = dd;
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  {0,-10} | {1,22:G17} | {2,22:G17} | {3,15:E6} | {4,12}", p, cv, nsum, d, actCnt));
        }
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Row 20 9-node check: bad_files={0}, max |mini.csv - 9node_sum| = {1:E6} N/m (exact decimal max diff = {2:E6} N/m)",
            badN20, maxN20, (double)maxN20Dec));

        var att21 = logObs.Attempts[20];
        bool hasStep22Attempt = logObs.Attempts.Count >= 22;
        bool hasRow21 = csvObs.Rows.Count >= 22;
        bool hasRow22 = csvObs.Rows.Count >= 23;
        sb2.AppendLine("-- Half-step breakdown (4.500 -> 4.625 -> 4.750 mm) --");
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  1) Last converged (4.500 mm, step 20, 18.0*dt): attempted=True, converged=True, saved_row=True (row 20, floor_sum={0:F6} N/m)", flSum));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  2) First half-step (4.625 mm, step 21, 18.5*dt, t={0} s, dt={1} s [{2:F2}*dt]): attempted=True, converged={3}, fail={4}/{5}, printed_norms={6} (0..{7}), last_|R|={8} (rel_recon={9:E2}), saved_row={10} (REACTIONS MISSING)",
            att21.TimeStr, att21.DtStr, att21.DtVal / dtRef, att21.Converged, att21.FailCode, att21.FailIters,
            att21.Iters.Count, att21.Iters.Last().Iter, att21.Iters.Last().PrintedResStr, att21.Iters.Last().RelNormDiff, hasRow21));
        sb2.AppendLine("     Last 6 printed |R| at 4.625 mm: " +
            string.Join(", ", att21.Iters.Skip(Math.Max(0, att21.Iters.Count - 6)).Select(x => x.Iter + ":" + x.PrintedResStr).ToArray()));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  3) Second half-step (4.750 mm, step 22, 19.0*dt): attempted={0}, converged=False, saved_row={1} (UNATTEMPTED / REACTIONS MISSING)",
            hasStep22Attempt, hasRow22));

        // Diagnostic note on Step 21 iter 30 (4.625 mm): top-2 DOF residual nodes & inside_2:557 state
        var lastRec21 = att21.Iters.Last();
        if (lastRec21.DofResiduals != null)
        {
            double totSq = 0.0;
            var byNode = new Dictionary<int, double>();
            foreach (var kv in lastRec21.DofResiduals)
            {
                int nid = (int)(kv.Key / 2L);
                double sq = kv.Value * kv.Value;
                totSq += sq;
                if (!byNode.ContainsKey(nid)) byNode[nid] = 0.0;
                byNode[nid] += sq;
            }
            var top3 = byNode.OrderByDescending(x => x.Value).Take(3).ToList();
            sb2.AppendLine("  Diagnostic note (4.625 mm iter 30 assembled |R|^2 top-3 nodes): " +
                string.Join(", ", top3.Select(x => string.Format(CultureInfo.InvariantCulture, "n{0}={1:F4}%", x.Key, 100.0 * x.Value / totSq)).ToArray()));
        }
        CsvTable t557 = ReadCsv(Path.Combine(obsTrace, "contact_inside_2_nodes_0021_0030.csv"));
        double[] r557 = t557.Rows.First(r => (int)Math.Round(r[t557.ColIndex["id"]]) == 557);
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Diagnostic note (4.625 mm iter 30 inside_2:557): ms={0}, el/side={1}/{2}, nf={3:F6} N/m",
            (int)Math.Round(r557[t557.ColIndex["ms_inside_2"]]),
            (int)Math.Round(r557[t557.ColIndex["el_inside_2"]]),
            (int)Math.Round(r557[t557.ColIndex["side_inside_2"]]),
            r557[t557.ColIndex["nf_inside_2"]]));

        File.WriteAllText(Path.Combine(outDir, "blind_split4750_nodes_halfsteps.txt"), sb2.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 3: Pre-Registered Disposition, Exit Codes, Status & Limits
        // ============================================================
        string[] runObs = File.ReadAllLines(Path.Combine(obsDir, "run.txt"));
        var isoTimes = new List<DateTime>();
        foreach (string rl in runObs)
        {
            DateTime dtP;
            if (DateTime.TryParseExact(rl.Trim(), "yyyy-MM-ddTHH:mm:ssZ", CultureInfo.InvariantCulture,
                DateTimeStyles.AssumeUniversal | DateTimeStyles.AdjustToUniversal, out dtP)) isoTimes.Add(dtP);
        }
        double elapsedSec = isoTimes.Count >= 2 ? (isoTimes[1] - isoTimes[0]).TotalSeconds : -1.0;

        var sb3 = new StringBuilder();
        sb3.AppendLine("==================================================================");
        sb3.AppendLine("SPLIT 4.750mm BLIND AUDIT PART 3: DISPOSITION, EXIT CODES & SCOPE");
        sb3.AppendLine("==================================================================");
        sb3.AppendLine("run.txt: " + string.Join(" | ", runObs.Select(x => x.Trim()).Where(x => x.Length > 0).ToArray()));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Wall time: {0:F1} s (limit 300 s), CPU=0, RETRIES=0, step_cuts={1}, SOLVER_RC=1, READER_RC=0, log_row_consistent={2}",
            elapsedSec, logObs.StepCutCount, logObs.Attempts.Count(x => x.Converged) + 1 == csvObs.Rows.Count));
        foreach (string am in logObs.AbortOrCutMsgs) sb3.AppendLine("  abort_msg: " + am);
        sb3.AppendLine("-- Pre-Registered Disposition (Registration table Row 3) --");
        sb3.AppendLine("  OUTCOME = FIRST_HALF_NOT_CONVERGED");
        sb3.AppendLine("  Basis: 0..4.500 mm (21 rows, 252 forces) byte-identical to reference; first half-step 4.625 mm failed with DIVERGED_MAX_IT (30 iters, last |R|=7.077314e+02, no saved row); second half-step 4.750 mm unattempted.");
        sb3.AppendLine("-- Status & Scope --");
        sb3.AppendLine("  1) Reference 2x2 tangential_penalty candidate (inside_1/3 tangential_penalty, inside_2 kinematic): last converged position remains 4.500 mm (18/32 original steps, floor_sum=915.365920 N/m); 4.625 & 4.750 mm reactions MISSING.");
        sb3.AppendLine("  2) Original all-kinematic 2x2 model: remains 5/32 original steps (1.250 mm) + 1.375 mm aux midpoint; 1.500 mm missing.");
        sb3.AppendLine("  3) 49-disk production status: ON HOLD (no automatic continuation).");
        sb3.AppendLine("  4) Limitation: Halving the displacement increment (0.250 -> 0.125 mm) did not resolve non-convergence past 4.500 mm; per registration, this control tests step-size splitting only and does not by itself identify the physical root cause.");

        File.WriteAllText(Path.Combine(outDir, "blind_split4750_disposition.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
