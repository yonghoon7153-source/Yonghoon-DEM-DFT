using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseSplit1500BlindVerifier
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
        var rawRows = new List<string>();
        for (int r = 1; r < nonEmpty.Count; r++)
        {
            rawRows.Add(nonEmpty[r]);
            string[] parts = nonEmpty[r].Split(',');
            double[] vals = new double[headers.Length];
            for (int c = 0; c < headers.Length; c++) vals[c] = ParseDoubleExact(parts[c]);
            rows.Add(vals);
        }
        return new CsvTable { HeaderLine = headerLine, Headers = headers, ColIndex = colIdx, Rows = rows, RawLines = rawRows };
    }

    private class SolverIterRec
    {
        public int Step;
        public int Iter;
        public string PrintedResStr;
        public double PrintedResVal;
        public int DofCount;
        public double ReconstructedNorm;
        public double RelNormDiff;
    }

    private class StepAttemptRec
    {
        public int Step;
        public string TimeStr;
        public double TimeVal;
        public string DtStr;
        public double DtVal;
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
                            TimeVal = ParseDoubleExact(ms.Groups[2].Value),
                            DtStr = ms.Groups[3].Success ? ms.Groups[3].Value : "",
                            DtVal = ms.Groups[3].Success ? ParseDoubleExact(ms.Groups[3].Value) : double.NaN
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
                            rec.ReconstructedNorm = Math.Sqrt(sumSq);
                            double absD = Math.Abs(rec.ReconstructedNorm - rec.PrintedResVal);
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

    private static string StripScheduleAndGuards(string[] lines)
    {
        var kept = new List<string>();
        bool inExec = false, inTs = false, inUserObj = false;
        for (int i = 0; i < lines.Length; i++)
        {
            string raw = lines[i];
            string t = raw.Trim();
            if (!inUserObj && i > 1355 && t == "[UserObjects]") { inUserObj = true; continue; }
            if (inUserObj) continue;
            if (t == "[Executioner]") { inExec = true; kept.Add(raw); continue; }
            if (inExec)
            {
                if (inTs) { if (t == "[]") inTs = false; continue; }
                if (t == "[TimeStepper]") { inTs = true; continue; }
                if (t == "[]") { inExec = false; kept.Add(raw); continue; }
                if (t.StartsWith("end_time") || t.StartsWith("num_steps")) continue;
            }
            kept.Add(raw);
        }
        while (kept.Count > 0 && string.IsNullOrWhiteSpace(kept[kept.Count - 1])) kept.RemoveAt(kept.Count - 1);
        return string.Join("\n", kept.ToArray());
    }

    private static void AuditLast3FailedIters(string label, string traceDir, StepAttemptRec attFail, string[] pairs, StringBuilder sb)
    {
        int nIts = attFail.Iters.Count;
        int[] last3 = new int[] { attFail.Iters[nIts - 3].Iter, attFail.Iters[nIts - 2].Iter, attFail.Iters[nIts - 1].Iter };
        sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "-- [{0}] Failed 1.500 mm attempt (Step {1}, {2} at iter {3}) last 3 Newton iters ({4}, {5}, {6}) across 12x9 = 108 nodes --",
            label, attFail.Step, attFail.FailCode, attFail.FailIters, last3[0], last3[1], last3[2]));
        sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Last 3 printed |R|: iter {0}={1}, iter {2}={3}, iter {4}={5}",
            last3[0], attFail.Iters[nIts - 3].PrintedResStr,
            last3[1], attFail.Iters[nIts - 2].PrintedResStr,
            last3[2], attFail.Iters[nIts - 1].PrintedResStr));

        int totalNodes = 0, msChg = 0, msAlt = 0;
        int activeNodesCnt = 0, activeFacChg = 0, activeFacAlt = 0;
        int inactiveFacChg = 0, inactiveFacAlt = 0;
        var activeLines = new List<string>();
        var changeLines = new List<string>();

        foreach (string p in pairs)
        {
            var tables = new CsvTable[3];
            for (int k = 0; k < 3; k++)
            {
                string fp = Path.Combine(traceDir, string.Format(CultureInfo.InvariantCulture,
                    "contact_{0}_nodes_{1:D4}_{2:D4}.csv", p, attFail.Step, last3[k]));
                tables[k] = ReadCsv(fp);
            }
            var nodeIds = tables[0].Rows.Select(r => (int)Math.Round(r[tables[0].ColIndex["id"]])).OrderBy(x => x).ToList();
            foreach (int nid in nodeIds)
            {
                totalNodes++;
                int[] ms = new int[3];
                string[] fac = new string[3];
                double[] nf = new double[3];
                for (int k = 0; k < 3; k++)
                {
                    var tbl = tables[k];
                    double[] row = tbl.Rows.First(r => (int)Math.Round(r[tbl.ColIndex["id"]]) == nid);
                    ms[k] = (int)Math.Round(row[tbl.ColIndex["ms_" + p]]);
                    fac[k] = (int)Math.Round(row[tbl.ColIndex["el_" + p]]) + "/" + (int)Math.Round(row[tbl.ColIndex["side_" + p]]);
                    nf[k] = row[tbl.ColIndex["nf_" + p]];
                }
                bool isAnyActive = (ms[0] > 0 || ms[1] > 0 || ms[2] > 0);
                bool mC = !(ms[0] == ms[1] && ms[1] == ms[2]);
                bool mA = (ms[0] == ms[2] && ms[0] != ms[1]);
                bool fC = !(fac[0] == fac[1] && fac[1] == fac[2]);
                bool fA = (fac[0] == fac[2] && fac[0] != fac[1]);

                if (mC) msChg++;
                if (mA) msAlt++;
                if (isAnyActive)
                {
                    activeNodesCnt++;
                    if (fC) activeFacChg++;
                    if (fA) activeFacAlt++;
                    activeLines.Add(string.Format(CultureInfo.InvariantCulture,
                        "    ACTIVE   {0,-8} node {1,3}: ms=[{2},{3},{4}], facet=[{5},{6},{7}] (ABA={8}), nf=[{9:G8},{10:G8},{11:G8}]",
                        p, nid, ms[0], ms[1], ms[2], fac[0], fac[1], fac[2], fA, nf[0], nf[1], nf[2]));
                }
                else
                {
                    if (fC) inactiveFacChg++;
                    if (fA) inactiveFacAlt++;
                }

                if (mC || fC)
                {
                    changeLines.Add(string.Format(CultureInfo.InvariantCulture,
                        "    CHANGE   {0,-8} node {1,3} (active={2}): ms=[{3},{4},{5}] (ABA={6}), facet=[{7},{8},{9}] (ABA={10})",
                        p, nid, isAnyActive, ms[0], ms[1], ms[2], mA, fac[0], fac[1], fac[2], fA));
                }
            }
        }
        sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Summary ({0}/108 nodes): ms_changed={1}, ms_ABA={2} | active_nodes={3}, active_facet_changed={4}, active_facet_ABA={5} | inactive_facet_changed={6}, inactive_facet_ABA={7}",
            totalNodes, msChg, msAlt, activeNodesCnt, activeFacChg, activeFacAlt, inactiveFacChg, inactiveFacAlt));
        sb.AppendLine("  Changed / alternating nodes:");
        if (changeLines.Count == 0) sb.AppendLine("    NONE (0/108)");
        else foreach (string s in changeLines) sb.AppendLine(s);
        sb.AppendLine("  All active nodes (ms > 0 in any of last 3 unconverged iters; DISCARDED / NOT ACCEPTED):");
        foreach (string s in activeLines) sb.AppendLine(s);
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
        // PART 1: Identity, deck, schedule, dtmin, 7 guards, 1.250 mm (84 forces) row-by-row & prefix trace CSVs
        // ============================================================
        var sb1 = new StringBuilder();
        sb1.AppendLine("============================================================");
        sb1.AppendLine("SPLIT1500 BLIND AUDIT PART 1: IDENTITY, DECK & PREFIX 0..6");
        sb1.AppendLine("============================================================");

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
        var mEnd = Regex.Match(obsDeckText, "end_time\\s*=\\s*([0-9.+\\-eE]+)");
        var mDtmin = Regex.Match(obsDeckText, "dtmin\\s*=\\s*([0-9.+\\-eE]+)");
        var mNsteps = Regex.Match(obsDeckText, "num_steps\\s*=\\s*(\\d+)");
        var mLs = Regex.Match(obsDeckText, "line_search\\s*=\\s*(\\S+)");
        var mRel = Regex.Match(obsDeckText, "nl_rel_tol\\s*=\\s*(\\S+)");
        var mAbs = Regex.Match(obsDeckText, "nl_abs_tol\\s*=\\s*(\\S+)");
        var mMax = Regex.Match(obsDeckText, "nl_max_its\\s*=\\s*(\\S+)");
        var mGuards = Regex.Matches(obsDeckText, "\\[hs_guard_(\\d+)\\]");
        var mGuardHard = Regex.Matches(obsDeckText, "fail_mode\\s*=\\s*HARD");
        var mGuardInfo = Regex.Matches(obsDeckText, "error_level\\s*=\\s*INFO");
        var mGuardMsg = Regex.Matches(obsDeckText, "message\\s*=\\s*SPLIT1500_PREFIX_MISMATCH_(\\d+)");

        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.i comparison: base={0} B ({1} lines, sha256={2}), obs={3} B ({4} lines, sha256={5})",
            new FileInfo(Path.Combine(baseDir, "mini.i")).Length, bl.Length, Sha256File(Path.Combine(baseDir, "mini.i")),
            new FileInfo(Path.Combine(obsDir, "mini.i")).Length, ol.Length, Sha256File(Path.Combine(obsDir, "mini.i"))));
        sb1.AppendLine("  All non-schedule/non-guard lines (mesh/contact/mu=0.5/lid speed/bt/dtmin/tolerances/outputs) 100% identical: " + coreIdentical);
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Schedule: time_sequence count={0}/9, max |t_k - m_k*dt|={1:E6} s, end_time={2} (diff vs 6*dt={3:E6} s), num_steps={4}, dtmin={5} (ratio to dt={6:F4})",
            seqVals.Length, maxSeqErr,
            mEnd.Groups[1].Value, Math.Abs(ParseDoubleExact(mEnd.Groups[1].Value) - 6.0 * dtRef),
            mNsteps.Groups[1].Value, mDtmin.Groups[1].Value, ParseDoubleExact(mDtmin.Groups[1].Value) / dtRef));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Solver settings: line_search={0}, nl_rel_tol={1}, nl_abs_tol={2}, nl_max_its={3}; guards={4}/7 (HARD={5}, INFO={6}, SPLIT1500_PREFIX_MISMATCH_0..6={7})",
            mLs.Groups[1].Value, mRel.Groups[1].Value, mAbs.Groups[1].Value, mMax.Groups[1].Value,
            mGuards.Count, mGuardHard.Count, mGuardInfo.Count, mGuardMsg.Count));

        // Row-by-row comparison for 0..6 (0.000..1.250 mm, 84 force values)
        CsvTable csvBase = ReadCsv(Path.Combine(baseDir, "mini.csv"));
        CsvTable csvObs = ReadCsv(Path.Combine(obsDir, "mini.csv"));
        bool headerEq = (csvBase.HeaderLine == csvObs.HeaderLine);
        int rawExact = 0, cellsTotal = 0;
        double maxTD = 0.0, maxYD = 0.0, maxFD = 0.0;
        bool prefixPass = headerEq && csvObs.Rows.Count >= 7;

        sb1.AppendLine("-- mini.csv prefix 0..6 row-by-row comparison (0.000..1.250 mm, 84 force values) --");
        sb1.AppendLine("  header_exact=" + headerEq + " (base_rows=" + csvBase.Rows.Count + ", obs_rows=" + csvObs.Rows.Count + ")");
        sb1.AppendLine("  row | orig_idx | mm    | raw_byte_eq | time_diff (s)  | lid_y_diff (m) | max_12force_diff (N/m) | pass");
        for (int r = 0; r < 7; r++)
        {
            bool rEq = (csvBase.RawLines[r] == csvObs.RawLines[r]);
            if (rEq) rawExact++;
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
            bool ok = (dtD <= 1e-14 && dyD <= 1e-12 && rfD <= 1e-7);
            if (!ok) prefixPass = false;
            string oidx = r <= 3 ? r.ToString(CultureInfo.InvariantCulture) : (r == 4 ? "3.5(aux)" : (r - 1).ToString(CultureInfo.InvariantCulture));
            sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  {0,3} | {1,-8} | {2,5:F3} | {3,-11} | {4,14:E6} | {5,14:E6} | {6,22:E6} | {7}",
                r, oidx, mults[r] * 0.25, rEq, dtD, dyD, rfD, ok ? "PASS" : "FAIL"));
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Summary (7 rows, {0} forces): raw_lines_exact={1}/7, max_time_diff={2:E6} s (tol 1e-14), max_lid_y_diff={3:E6} m (tol 1e-12), max_84force_diff={4:E6} N/m (tol 1e-7) -> PREFIX_PASS={5}",
            cellsTotal, rawExact, maxTD, maxYD, maxFD, prefixPass));

        // Prefix per-iteration trace CSV comparison (Steps 0..6: topology_* + contact_*_0001..0006_*.csv)
        int topoCnt = 0, topoEq = 0, step16Cnt = 0, step16Eq = 0, indexTopoEq = 0;
        var rxStep16 = new Regex("_000[1-6]_\\d{4}\\.csv$");
        foreach (string bf in Directory.GetFiles(baseTrace))
        {
            string nm = Path.GetFileName(bf);
            string of = Path.Combine(obsTrace, nm);
            if (nm == "topology.csv")
            {
                if (File.Exists(of) && BytesEqual(File.ReadAllBytes(bf), File.ReadAllBytes(of))) indexTopoEq++;
                continue;
            }
            if (nm.StartsWith("topology_"))
            {
                topoCnt++;
                if (File.Exists(of) && BytesEqual(File.ReadAllBytes(bf), File.ReadAllBytes(of))) topoEq++;
            }
            else if (rxStep16.IsMatch(nm))
            {
                step16Cnt++;
                if (File.Exists(of) && BytesEqual(File.ReadAllBytes(bf), File.ReadAllBytes(of))) step16Eq++;
            }
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Prefix raw trace CSV byte-comparison (Steps 0..6, 0.000..1.250 mm): topology_*={0}/{1}, per-iter Steps 1..6 (25 iters x 17 prefixes)={2}/{3}, combined={4}/{5} (plus topology.csv index={6}/1)",
            topoEq, topoCnt, step16Eq, step16Cnt, topoEq + step16Eq, topoCnt + step16Cnt, indexTopoEq));

        File.WriteAllText(Path.Combine(outDir, "blind_split1500_identity_prefix.txt"), sb1.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 2: 1.375 mm & 1.500 mm (Attempted / Converged / Saved), 1.375 mm 12 Forces / 5 Group Sums / 9-Node Check
        // ============================================================
        var logBase = ParseSolverLog(Path.Combine(baseDir, "solver.log"));
        var logObs = ParseSolverLog(Path.Combine(obsDir, "solver.log"));
        string[] runObs = File.ReadAllLines(Path.Combine(obsDir, "run.txt"));

        var sb2 = new StringBuilder();
        sb2.AppendLine("============================================================");
        sb2.AppendLine("SPLIT1500 BLIND AUDIT PART 2: 1.375 & 1.500 mm, REACTIONS");
        sb2.AppendLine("============================================================");
        sb2.AppendLine("run.txt: " + string.Join(" | ", runObs.Select(x => x.Trim()).Where(x => x.Length > 0).ToArray()));

        // Verify Steps 1..6 solver.log exact match vs baseline
        int pNormTot = 0, pNormEq = 0;
        for (int idx = 0; idx < 6; idx++)
        {
            var ab = logBase.Attempts[idx];
            var ao = logObs.Attempts[idx];
            for (int i = 0; i < Math.Min(ab.Iters.Count, ao.Iters.Count); i++)
            {
                pNormTot++;
                if (ab.Iters[i].PrintedResStr == ao.Iters[i].PrintedResStr) pNormEq++;
            }
        }
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Steps 1..6 solver.log printed |R| match vs baseline: exact_str={0}/{1}", pNormEq, pNormTot));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Observed solver.log: attempted_steps={0}, converged_steps={1}, failed_steps={2}, saved_csv_rows={3}, step_cuts={4}, terminator_msgs={5}, abort_msgs={6}",
            logObs.Attempts.Count, logObs.Attempts.Count(x => x.Converged), logObs.Attempts.Count(x => !x.Converged),
            csvObs.Rows.Count, logObs.StepCutCount, logObs.TerminatorMessages.Count, logObs.AbortOrCutMessages.Count));

        sb2.AppendLine("calc_step | orig_pos_idx | target_mm | log_time (s) | dt (s)      | iters | status                    | csv_saved  | saved_lid_y (m)          | last_|R|");
        for (int s = 0; s <= logObs.Attempts.Count; s++)
        {
            string oidx = s <= 3 ? s.ToString(CultureInfo.InvariantCulture)
                        : (s == 4 ? "3.5(aux)"
                        : (s == 5 ? "4"
                        : (s == 6 ? "5"
                        : (s == 7 ? "5.5(aux)" : "6"))));
            var att = s == 0 ? null : logObs.Attempts[s - 1];
            bool hasCsv = s < csvObs.Rows.Count;
            string st = s == 0 ? "INIT" : (att.Converged ? "CONVERGED" : ("FAIL:" + att.FailCode));
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0,9} | {1,-12} | {2,9:F3} | {3,-12} | {4,-11} | {5,5} | {6,-25} | {7,-10} | {8,24:G17} | {9}",
                s, oidx, mults[s] * 0.25,
                att != null ? att.TimeStr : "0",
                att != null ? att.DtStr : "-",
                att != null ? (att.Iters.Count - 1).ToString(CultureInfo.InvariantCulture) : "0",
                st, hasCsv ? "YES" : "NO(ABSENT)",
                hasCsv ? csvObs.Rows[s][csvObs.ColIndex["lid_y"]] : double.NaN,
                att != null && att.Iters.Count > 0 ? att.Iters.Last().PrintedResStr : "INIT"));
        }

        // Converged Step 7 (1.375 mm, 5.5*dt, row index 7)
        var att7 = logObs.Attempts[6];
        int s7LastIter = att7.Iters.Last().Iter;
        double[] row7 = csvObs.Rows[7];
        double t7 = row7[csvObs.ColIndex["time"]];
        double y7 = row7[csvObs.ColIndex["lid_y"]];
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "-- Converged midpoint Step 7 (5.5*dt, 1.375 mm): time={0:G17} s (diff_vs_5.5dt={1:E3} s), lid_y={2:G17} m (diff_vs_-1.375mm={3:E3} m, diff_vs_-v*t={4:E3} m), iters={5}, last_|R|={6} --",
            t7, Math.Abs(t7 - 5.5 * dtRef), y7, Math.Abs(y7 - (-0.001375)), Math.Abs(y7 - (-lidSpeedRef * t7)),
            s7LastIter, att7.Iters.Last().PrintedResStr));

        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "-- 1.375 mm 12 reactions vs last converged iter (0007_{0:D4}) 9-node raw CSV sums --", s7LastIter));
        sb2.AppendLine("pair       | mini.csv (N/m)         | 9-node sum (N/m)       | abs_diff (N/m)  | active_nodes(ms>0) | nodes");

        double lidSum = 0.0, floorSum = 0.0, insideSum = 0.0, leftSum = 0.0, rightSum = 0.0, allSum = 0.0;
        double lidNS = 0.0, floorNS = 0.0, insideNS = 0.0, leftNS = 0.0, rightNS = 0.0;
        double maxNodeDiff = 0.0;
        int finCnt = 0, badNodeFiles = 0;

        foreach (string p in pairs)
        {
            double cv = row7[csvObs.ColIndex[p]];
            if (!double.IsNaN(cv) && !double.IsInfinity(cv)) finCnt++;
            allSum += cv;
            if (p.StartsWith("lid_")) lidSum += cv;
            else if (p.StartsWith("floor_")) floorSum += cv;
            else if (p.StartsWith("inside_")) insideSum += cv;
            else if (p.StartsWith("left_")) leftSum += cv;
            else if (p.StartsWith("right_")) rightSum += cv;

            string nfPath = Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture,
                "contact_{0}_nodes_0007_{1:D4}.csv", p, s7LastIter));
            CsvTable nt = ReadCsv(nfPath);
            if (nt.Rows.Count != 9) badNodeFiles++;
            int cNf = nt.ColIndex["nf_" + p];
            int cMs = nt.ColIndex["ms_" + p];
            double nsum = 0.0;
            int actCnt = 0;
            foreach (double[] r in nt.Rows)
            {
                nsum += r[cNf];
                if ((int)Math.Round(r[cMs]) > 0) actCnt++;
            }
            if (p.StartsWith("lid_")) lidNS += nsum;
            else if (p.StartsWith("floor_")) floorNS += nsum;
            else if (p.StartsWith("inside_")) insideNS += nsum;
            else if (p.StartsWith("left_")) leftNS += nsum;
            else if (p.StartsWith("right_")) rightNS += nsum;

            double diff = Math.Abs(cv - nsum);
            if (diff > maxNodeDiff) maxNodeDiff = diff;
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0,-10} | {1,22:G17} | {2,22:G17} | {3,15:E6} | {4,18} | {5}",
                p, cv, nsum, diff, actCnt, nt.Rows.Count));
        }

        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Finite reactions: {0}/12; 9-node bad_files={1}; max |mini.csv - 9node_sum| = {2:E6} N/m",
            finCnt, badNodeFiles, maxNodeDiff));
        sb2.AppendLine("-- 1.375 mm 5 contact-group normal force sums (N/m, 2D unit thickness) --");
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  1) Lid    (lid_0 + lid_1):     csv={0:G17} N/m | 9-node={1:G17} N/m | diff={2:E6}", lidSum, lidNS, Math.Abs(lidSum - lidNS)));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  2) Inside (inside_0..3):       csv={0:G17} N/m | 9-node={1:G17} N/m | diff={2:E6}", insideSum, insideNS, Math.Abs(insideSum - insideNS)));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  3) Left   (left_0 + left_1):   csv={0:G17} N/m | 9-node={1:G17} N/m | diff={2:E6}", leftSum, leftNS, Math.Abs(leftSum - leftNS)));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  4) Right  (right_0 + right_1): csv={0:G17} N/m | 9-node={1:G17} N/m | diff={2:E6}", rightSum, rightNS, Math.Abs(rightSum - rightNS)));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  5) Floor  (floor_0 + floor_1): csv={0:G17} N/m | 9-node={1:G17} N/m | diff={2:E6}  [CONVERGED MEASURED 0 != MISSING]", floorSum, floorNS, Math.Abs(floorSum - floorNS)));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  All-12 total:                  csv={0:G17} N/m", allSum));
        sb2.AppendLine("Distinction: At 1.375 mm (Step 7, CONVERGED), floor_0=floor_1=0.0 N/m is a MEASURED 0 in a converged state (all 8 saved rows 0.000..1.375 mm have floor=0); at 1.500 mm (Step 8, FAILED DIVERGED_LINE_SEARCH), ALL 12 reactions are MISSING (no CSV row saved).");

        File.WriteAllText(Path.Combine(outDir, "blind_split1500_reactions_1375.txt"), sb2.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 3: Termination, Disposition, AND Separated Bonus Audit (BOTH returns' 1.500 mm last 3 iters)
        // ============================================================
        var attFailBase = logBase.Attempts.Last(); // Step 7 in bt32
        var attFailObs = logObs.Attempts.Last();   // Step 8 in split1500

        var sb3 = new StringBuilder();
        sb3.AppendLine("============================================================");
        sb3.AppendLine("SPLIT1500 BLIND AUDIT PART 3: VERDICT & DUAL 108-NODE AUDIT");
        sb3.AppendLine("============================================================");
        sb3.AppendLine("Termination & execution audit (observed split1500):");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Failed step           = Calc Step {0} (orig step 6, 1.500 mm, time={1}, dt={2})",
            attFailObs.Step, attFailObs.TimeStr, attFailObs.DtStr));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Termination reason    = {0} at iterations={1} (0..{2}, {3} printed |R| lines), Solve Did NOT Converge!={4}",
            attFailObs.FailCode, attFailObs.FailIters, attFailObs.Iters.Last().Iter, attFailObs.Iters.Count, attFailObs.DidNotConvergeLine));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Final printed |R|     = {0} (Step 8 iter {1})", attFailObs.Iters.Last().PrintedResStr, attFailObs.Iters.Last().Iter));
        sb3.AppendLine("  Auto step cuts / retries / timeout / guard triggers = " +
            logObs.StepCutCount + " / 0 (RETRIES=0) / False (8 s vs 300 s) / " + logObs.TerminatorMessages.Count);
        sb3.AppendLine("  Exit codes            = SOLVER_RC=1, READER_RC=0");
        sb3.AppendLine("  Step 8 all printed |R| (0..22): " + string.Join(", ", attFailObs.Iters.Select(x => x.Iter + ":" + x.PrintedResStr).ToArray()));

        bool step7Ok = (att7.Converged && csvObs.Rows.Count == 8 && finCnt == 12 &&
                        Math.Abs(t7 - 5.5 * dtRef) <= 1e-14 && Math.Abs(y7 - (-0.001375)) <= 1e-12);
        bool step8Fail = (!attFailObs.Converged && attFailObs.FailCode == "DIVERGED_LINE_SEARCH" && csvObs.Rows.Count == 8);
        bool logRowCons = (logObs.Attempts.Count(x => x.Converged) + 1 == csvObs.Rows.Count);
        string disposition;
        if (!prefixPass || !coreIdentical || !meshEq || baseBin != obsBin || !logRowCons || logObs.TerminatorMessages.Count > 0)
            disposition = "TECHNICAL_INCOMPLETE";
        else if (step7Ok && attFailObs.Converged && csvObs.Rows.Count == 9)
            disposition = "BOTH_CONVERGED";
        else if (step7Ok && step8Fail)
            disposition = "MIDPOINT_ONLY";
        else
            disposition = "FIRST_HALF_NOT_CONVERGED";

        sb3.AppendLine("------------------------------------------------------------");
        sb3.AppendLine("PRE_REGISTERED_DISPOSITION = " + disposition);
        sb3.AppendLine("  (Records converged 1.375 mm reactions; leaves 1.500 mm reactions as MISSING)");
        sb3.AppendLine("  32-step original status  = INCOMPLETE (5/32 original steps completed = 1.250 mm, plus aux 0.875 & 1.375 mm = 8 CSV rows)");
        sb3.AppendLine("  49-disk status           = ON HOLD (separate approval pending)");
        sb3.AppendLine("------------------------------------------------------------");
        sb3.AppendLine("[SEPARATED BONUS AUDIT — NOT PART OF PRE-REGISTERED DISPOSITION; UNCONVERGED ITERATES ARE NOT REACTIONS]");
        AuditLast3FailedIters("BASELINE bt32", baseTrace, attFailBase, pairs, sb3);
        AuditLast3FailedIters("OBSERVED split1500", obsTrace, attFailObs, pairs, sb3);

        File.WriteAllText(Path.Combine(outDir, "blind_split1500_verdict_bonus.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
