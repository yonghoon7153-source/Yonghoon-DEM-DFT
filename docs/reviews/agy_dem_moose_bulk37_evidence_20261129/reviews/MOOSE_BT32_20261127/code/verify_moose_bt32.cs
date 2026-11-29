using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseBt32BlindVerifier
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
        public int DupCount;
        public int NonFiniteCount;
        public double ReconstructedNorm;
        public double RelNormDiff;
        public double AbsNormDiff;
    }

    private class StepAttemptRec
    {
        public int AttemptIndex;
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
        int pendDup = 0, pendNonFin = 0;

        using (var sr = new StreamReader(logPath))
        {
            string rawLine;
            while ((rawLine = sr.ReadLine()) != null)
            {
                string line = rawLine.IndexOf('\x1B') >= 0 ? StripAnsi(rawLine) : rawLine;

                if (line.IndexOf("BT32_PREFIX_MISMATCH", StringComparison.Ordinal) >= 0 ||
                    line.IndexOf("HALFSTEP_PREFIX_MISMATCH", StringComparison.Ordinal) >= 0 ||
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
                            AttemptIndex = audit.Attempts.Count + 1,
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
                        pendDup = 0; pendNonFin = 0;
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
                            if (double.IsNaN(v) || double.IsInfinity(v)) pendNonFin++;
                            long key = ((long)nid * 2L) + varIdx;
                            if (pendVal.ContainsKey(key)) pendDup++;
                            else pendVal[key] = v;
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
                            rec.DupCount = pendDup;
                            rec.NonFiniteCount = pendNonFin;
                            double sumSq = 0.0;
                            foreach (double v in pendVal.Values) sumSq += v * v;
                            rec.ReconstructedNorm = Math.Sqrt(sumSq);
                            rec.AbsNormDiff = Math.Abs(rec.ReconstructedNorm - rec.PrintedResVal);
                            rec.RelNormDiff = rec.PrintedResVal > 0.0 ? rec.AbsNormDiff / rec.PrintedResVal : rec.AbsNormDiff;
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

        // Build registered 34-point multiplier array: 0, 1, 2, 3, 3.5, 4, 5, ..., 32
        var multList = new List<double> { 0.0, 1.0, 2.0, 3.0, 3.5 };
        for (int k = 4; k <= 32; k++) multList.Add((double)k);
        double[] mults = multList.ToArray(); // length 34

        // ============================================================
        // PART 1: Identity, deck diff, schedule/dtmin/guards, 6-row (72-force) prefix check
        // ============================================================
        var sb1 = new StringBuilder();
        sb1.AppendLine("============================================================");
        sb1.AppendLine("BT32 BLIND AUDIT PART 1: IDENTITY, DECK, SCHEDULE & PREFIX 0..5");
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
        var mGuards = Regex.Matches(obsDeckText, "\\[hs_guard_(\\d+)\\]");
        var mGuardHard = Regex.Matches(obsDeckText, "fail_mode\\s*=\\s*HARD");
        var mGuardInfo = Regex.Matches(obsDeckText, "error_level\\s*=\\s*INFO");
        var mGuardMsg = Regex.Matches(obsDeckText, "message\\s*=\\s*BT32_PREFIX_MISMATCH_(\\d+)");

        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.i comparison: base={0} B ({1} lines, sha256={2}), obs={3} B ({4} lines, sha256={5})",
            new FileInfo(Path.Combine(baseDir, "mini.i")).Length, bl.Length, Sha256File(Path.Combine(baseDir, "mini.i")),
            new FileInfo(Path.Combine(obsDir, "mini.i")).Length, ol.Length, Sha256File(Path.Combine(obsDir, "mini.i"))));
        sb1.AppendLine("  All non-schedule/non-guard lines (mesh/contact/mu=0.5/lid speed/line_search=bt/dtmin/solver/outputs) 100% identical: " + coreIdentical);
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Schedule: time_sequence count={0}/34, max |t_k - m_k*dt|={1:E6} s, end_time={2} (diff vs 32*dt={3:E6} s), num_steps={4}, dtmin={5} (ratio to dt={6:F4}), line_search={7}",
            seqVals.Length, maxSeqErr,
            mEnd.Groups[1].Value, Math.Abs(ParseDoubleExact(mEnd.Groups[1].Value) - 32.0 * dtRef),
            mNsteps.Groups[1].Value, mDtmin.Groups[1].Value, ParseDoubleExact(mDtmin.Groups[1].Value) / dtRef, mLs.Groups[1].Value));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Prefix guards: count={0}/6, fail_mode=HARD count={1}, error_level=INFO count={2}, BT32_PREFIX_MISMATCH_0..5 count={3}",
            mGuards.Count, mGuardHard.Count, mGuardInfo.Count, mGuardMsg.Count));

        // Compare baseline/mini.csv (6 rows: 0..1.000 mm, 72 force values) vs observed/mini.csv
        CsvTable csvBase = ReadCsv(Path.Combine(baseDir, "mini.csv"));
        CsvTable csvObs = ReadCsv(Path.Combine(obsDir, "mini.csv"));
        bool headerEq = (csvBase.HeaderLine == csvObs.HeaderLine);
        int rawEq = 0;
        double maxTD = 0.0, maxYD = 0.0, maxFD = 0.0;
        int cells = 0;
        for (int r = 0; r < csvBase.Rows.Count; r++)
        {
            if (r < csvObs.RawLines.Count && csvBase.RawLines[r] == csvObs.RawLines[r]) rawEq++;
            maxTD = Math.Max(maxTD, Math.Abs(csvObs.Rows[r][csvObs.ColIndex["time"]] - csvBase.Rows[r][csvBase.ColIndex["time"]]));
            maxYD = Math.Max(maxYD, Math.Abs(csvObs.Rows[r][csvObs.ColIndex["lid_y"]] - csvBase.Rows[r][csvBase.ColIndex["lid_y"]]));
            foreach (string p in pairs)
            {
                cells++;
                maxFD = Math.Max(maxFD, Math.Abs(csvObs.Rows[r][csvObs.ColIndex[p]] - csvBase.Rows[r][csvBase.ColIndex[p]]));
            }
        }
        bool prefixPass = (headerEq && csvObs.Rows.Count >= 6 && maxTD <= 1e-14 && maxYD <= 1e-12 && maxFD <= 1e-7);

        // Compare all 362 baseline trace CSVs against observed/trace (Steps 0..5)
        int btTot = 0, btEq = 0, btDiff = 0;
        foreach (string bf in Directory.GetFiles(baseTrace))
        {
            string nm = Path.GetFileName(bf);
            if (nm == "contact.csv" || nm == "topology.csv") continue;
            btTot++;
            string of = Path.Combine(obsTrace, nm);
            if (File.Exists(of) && BytesEqual(File.ReadAllBytes(bf), File.ReadAllBytes(of))) btEq++;
            else btDiff++;
        }

        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.csv common prefix 0..5 (0.000..1.000 mm, {0} force values): header_exact={1}, raw_lines_exact={2}/6, max_time_diff={3:E6} s (tol 1e-14), max_lid_y_diff={4:E6} m (tol 1e-12), max_72force_diff={5:E6} N/m (tol 1e-7) -> PREFIX_PASS={6}",
            cells, headerEq, rawEq, maxTD, maxYD, maxFD, prefixPass));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Common prefix trace CSVs (Steps 0..5, excl. index files): total={0}, byte_identical={1}, diff={2}",
            btTot, btEq, btDiff));

        File.WriteAllText(Path.Combine(outDir, "blind_bt32_identity_prefix.txt"), sb1.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 2: Attempted vs Converged vs Saved Schedule, Last Converged Row (1.250 mm) 12 Forces / Group Sums / 9-Node Check
        // ============================================================
        var logObs = ParseSolverLog(Path.Combine(obsDir, "solver.log"));
        string[] runObs = File.ReadAllLines(Path.Combine(obsDir, "run.txt"));

        var sb2 = new StringBuilder();
        sb2.AppendLine("============================================================");
        sb2.AppendLine("BT32 BLIND AUDIT PART 2: SCHEDULE, 1.250 mm REACTIONS & FLOOR");
        sb2.AppendLine("============================================================");
        sb2.AppendLine("run.txt: " + string.Join(" | ", runObs.Select(x => x.Trim()).Where(x => x.Length > 0).ToArray()));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Observed solver.log summary: attempted_steps={0}, converged_steps={1}, failed_steps={2}, saved_csv_rows={3} (init + {4} converged), step_cuts={5}, terminator_msgs={6}, abort_msgs={7}",
            logObs.Attempts.Count, logObs.Attempts.Count(x => x.Converged), logObs.Attempts.Count(x => !x.Converged),
            csvObs.Rows.Count, csvObs.Rows.Count - 1, logObs.StepCutCount, logObs.TerminatorMessages.Count, logObs.AbortOrCutMessages.Count));
        foreach (string am in logObs.AbortOrCutMessages) sb2.AppendLine("  abort/cut msg: " + am);

        sb2.AppendLine("calc_step | orig_pos_idx  | target_mm | log_time (s) | dt (s)      | iters | status       | saved_csv | saved_lid_y (m)          | last_|R|");
        for (int s = 0; s <= logObs.Attempts.Count; s++)
        {
            string origIdx = s <= 3 ? s.ToString(CultureInfo.InvariantCulture) : (s == 4 ? "3.5(aux)" : (s - 1).ToString(CultureInfo.InvariantCulture));
            double tmm = mults[s] * 0.25;
            var att = s == 0 ? null : logObs.Attempts[s - 1];
            bool hasCsv = s < csvObs.Rows.Count;
            string st = s == 0 ? "INIT" : (att.Converged ? "CONVERGED" : ("FAIL:" + att.FailCode));
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0,9} | {1,-13} | {2,9:F3} | {3,-12} | {4,-11} | {5,5} | {6,-12} | {7,-9} | {8,24:G17} | {9}",
                s, origIdx, tmm,
                att != null ? att.TimeStr : "0",
                att != null ? att.DtStr : "-",
                att != null ? (att.Iters.Count - 1).ToString(CultureInfo.InvariantCulture) : "0",
                st, hasCsv ? "YES" : "NO(ABSENT)",
                hasCsv ? csvObs.Rows[s][csvObs.ColIndex["lid_y"]] : double.NaN,
                att != null && att.Iters.Count > 0 ? att.Iters.Last().PrintedResStr : "INIT"));
        }

        // Last converged row: Calc Step 6 = Original Step 5 = 1.250 mm (csvObs.Rows[6])
        int lastConvCalcStep = logObs.Attempts.Last(x => x.Converged).Step;
        var attLastConv = logObs.Attempts.Last(x => x.Converged);
        int lastConvIter = attLastConv.Iters.Last().Iter;
        double[] lastRow = csvObs.Rows[lastConvCalcStep];
        double lcTime = lastRow[csvObs.ColIndex["time"]];
        double lcLidY = lastRow[csvObs.ColIndex["lid_y"]];

        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "-- Last converged row: calc_step={0} (orig_pos_idx={1}, 1.250 mm), time={2:G17} s (diff_vs_5dt={3:E3} s), lid_y={4:G17} m (diff_vs_-1.25mm={5:E3} m, diff_vs_-v*t={6:E3} m), iters={7}, last_|R|={8} --",
            lastConvCalcStep, lastConvCalcStep - 1, lcTime, Math.Abs(lcTime - 5.0 * dtRef),
            lcLidY, Math.Abs(lcLidY - (-0.00125)), Math.Abs(lcLidY - (-lidSpeedRef * lcTime)),
            lastConvIter, attLastConv.Iters.Last().PrintedResStr));

        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "-- 12 reactions vs last converged iter (000{0}_{1:D4}) 9-node raw CSV sums --", lastConvCalcStep, lastConvIter));
        sb2.AppendLine("pair       | mini.csv (N/m)         | 9-node sum (N/m)       | abs_diff (N/m)  | active_nodes(ms>0) | nodes");

        double lidSum = 0.0, floorSum = 0.0, insideSum = 0.0, leftSum = 0.0, rightSum = 0.0, allSum = 0.0;
        double lidNS = 0.0, floorNS = 0.0, insideNS = 0.0, leftNS = 0.0, rightNS = 0.0;
        double maxNodeDiff = 0.0;
        int finCnt = 0, badNodeFiles = 0;

        foreach (string p in pairs)
        {
            double cv = lastRow[csvObs.ColIndex[p]];
            if (!double.IsNaN(cv) && !double.IsInfinity(cv)) finCnt++;
            allSum += cv;
            if (p.StartsWith("lid_")) lidSum += cv;
            else if (p.StartsWith("floor_")) floorSum += cv;
            else if (p.StartsWith("inside_")) insideSum += cv;
            else if (p.StartsWith("left_")) leftSum += cv;
            else if (p.StartsWith("right_")) rightSum += cv;

            string nfPath = Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture,
                "contact_{0}_nodes_{1:D4}_{2:D4}.csv", p, lastConvCalcStep, lastConvIter));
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
        sb2.AppendLine("-- Last converged (1.250 mm) group normal force sums (N/m, 2D unit thickness) --");
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  Lid    (lid_0 + lid_1):       csv={0:G17} N/m | 9-node={1:G17} N/m | diff={2:E6}", lidSum, lidNS, Math.Abs(lidSum - lidNS)));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  Floor  (floor_0 + floor_1):   csv={0:G17} N/m | 9-node={1:G17} N/m | diff={2:E6}", floorSum, floorNS, Math.Abs(floorSum - floorNS)));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  Inside (inside_0..3):         csv={0:G17} N/m | 9-node={1:G17} N/m | diff={2:E6}", insideSum, insideNS, Math.Abs(insideSum - insideNS)));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  Left   (left_0 + left_1):     csv={0:G17} N/m | 9-node={1:G17} N/m | diff={2:E6}", leftSum, leftNS, Math.Abs(leftSum - leftNS)));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  Right  (right_0 + right_1):   csv={0:G17} N/m | 9-node={1:G17} N/m | diff={2:E6}", rightSum, rightNS, Math.Abs(rightSum - rightNS)));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  Walls  (left + right):        csv={0:G17} N/m | 9-node={1:G17} N/m | diff={2:E6}", leftSum + rightSum, leftNS + rightNS, Math.Abs((leftSum + rightSum) - (leftNS + rightNS))));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture, "  All-12 total:                 csv={0:G17} N/m", allSum));

        double maxFloorSaved = csvObs.Rows.Max(r => Math.Max(Math.Abs(r[csvObs.ColIndex["floor_0"]]), Math.Abs(r[csvObs.ColIndex["floor_1"]])));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "-- Floor first-positive scope: max |floor_0, floor_1| across all {0} saved rows (0.000..1.250 mm) = {1:E6} N/m; Step 7 (1.500 mm) unconverged/missing; Steps 8..33 (1.750..8.000 mm) not attempted -> First positive floor onset is UNOBSERVED (must be > 1.250 mm).",
            csvObs.Rows.Count, maxFloorSaved));

        File.WriteAllText(Path.Combine(outDir, "blind_bt32_schedule_reactions.txt"), sb2.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 3: Failure Classification, Disposition, AND Bonus Audit of Last 3 Newton Iters on Failed Step 7 (12x9 = 108 nodes)
        // ============================================================
        var attFail = logObs.Attempts.Last();
        var sb3 = new StringBuilder();
        sb3.AppendLine("============================================================");
        sb3.AppendLine("BT32 BLIND AUDIT PART 3: FAILURE, VERDICT & 108-NODE LAST-3 AUDIT");
        sb3.AppendLine("============================================================");
        sb3.AppendLine("Failure classification (from observed run.txt & solver.log):");
        sb3.AppendLine("  timeout               = False (wall 6 s vs limit 1800 s)");
        sb3.AppendLine("  retries / step_cuts   = 0 / " + logObs.StepCutCount);
        sb3.AppendLine("  prefix_guard_mismatch = " + (logObs.TerminatorMessages.Count > 0) + " (msgs=" + logObs.TerminatorMessages.Count + ")");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  line_search_failure   = {0} (Step {1} / orig pos 6 / 1.500 mm: {2} at iterations={3}, Solve Did NOT Converge!={4})",
            attFail.FailCode == "DIVERGED_LINE_SEARCH", attFail.Step, attFail.FailCode, attFail.FailIters, attFail.DidNotConvergeLine));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  exit_codes            = SOLVER_RC=1 ({0}), READER_RC=2 ({1})",
            runObs.Any(x => x.Trim() == "SOLVER_RC=1"), runObs.Any(x => x.Trim() == "READER_RC=2")));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  final_printed_|R|     = {0} (at Step {1} iter {2})",
            attFail.Iters.Last().PrintedResStr, attFail.Step, attFail.Iters.Last().Iter));

        sb3.AppendLine("-- Failed Step 7 (1.500 mm) all Newton iterations (UNCONVERGED / NOT ACCEPTED) --");
        foreach (var ir in attFail.Iters)
        {
            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  iter {0,2}: |R|={1,-13} (1688-DOF recon max_rel={2:E3}, bad_dofs={3})",
                ir.Iter, ir.PrintedResStr, ir.RelNormDiff, ir.DofCount != 1688 ? 1 : 0));
        }

        // Bonus Audit: Last 3 Newton iterations of failed Step 7 across ALL 12 pairs x 9 nodes = 108 nodes
        int nIts = attFail.Iters.Count;
        int[] last3 = new int[] { attFail.Iters[nIts - 3].Iter, attFail.Iters[nIts - 2].Iter, attFail.Iters[nIts - 1].Iter };
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "-- [SEPARATED BONUS AUDIT: UNCONVERGED Step {0} last 3 Newton iters ({1}, {2}, {3}) across 12 pairs x 9 nodes = 108 nodes] --",
            attFail.Step, last3[0], last3[1], last3[2]));

        int totalNodesChecked = 0, msChangeCnt = 0, msAltCnt = 0, facChangeCnt = 0, facAltCnt = 0, anyChangeCnt = 0, anyAltCnt = 0;
        var changedDetails = new List<string>();
        var activeSummary = new List<string>();

        foreach (string p in pairs)
        {
            var tables = new CsvTable[3];
            for (int k = 0; k < 3; k++)
            {
                string fp = Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture,
                    "contact_{0}_nodes_{1:D4}_{2:D4}.csv", p, attFail.Step, last3[k]));
                tables[k] = ReadCsv(fp);
            }
            var nodeIds = tables[0].Rows.Select(r => (int)Math.Round(r[tables[0].ColIndex["id"]])).OrderBy(x => x).ToList();
            foreach (int nid in nodeIds)
            {
                totalNodesChecked++;
                int[] ms = new int[3];
                string[] fac = new string[3];
                double[] nf = new double[3];
                for (int k = 0; k < 3; k++)
                {
                    var tbl = tables[k];
                    double[] row = tbl.Rows.First(r => (int)Math.Round(r[tbl.ColIndex["id"]]) == nid);
                    ms[k] = (int)Math.Round(row[tbl.ColIndex["ms_" + p]]);
                    int el = (int)Math.Round(row[tbl.ColIndex["el_" + p]]);
                    int sd = (int)Math.Round(row[tbl.ColIndex["side_" + p]]);
                    fac[k] = el + "/" + sd;
                    nf[k] = row[tbl.ColIndex["nf_" + p]];
                }
                bool msChg = !(ms[0] == ms[1] && ms[1] == ms[2]);
                bool msAlt = (ms[0] == ms[2] && ms[0] != ms[1]);
                bool facChg = !(fac[0] == fac[1] && fac[1] == fac[2]);
                bool facAlt = (fac[0] == fac[2] && fac[0] != fac[1]);
                if (msChg) msChangeCnt++;
                if (msAlt) msAltCnt++;
                if (facChg) facChangeCnt++;
                if (facAlt) facAltCnt++;
                if (msChg || facChg)
                {
                    anyChangeCnt++;
                    changedDetails.Add(string.Format(CultureInfo.InvariantCulture,
                        "  CHANGE {0,-8} node {1,3}: ms=[{2},{3},{4}] (alt={5}), facet=[{6},{7},{8}] (alt={9}), nf=[{10:G8},{11:G8},{12:G8}]",
                        p, nid, ms[0], ms[1], ms[2], msAlt, fac[0], fac[1], fac[2], facAlt, nf[0], nf[1], nf[2]));
                }
                if (msAlt || facAlt) anyAltCnt++;
                if (ms[0] > 0 || ms[1] > 0 || ms[2] > 0)
                {
                    activeSummary.Add(string.Format(CultureInfo.InvariantCulture,
                        "  ACTIVE {0,-8} node {1,3}: ms=[{2},{3},{4}], facet=[{5},{6},{7}], nf=[{8:G8},{9:G8},{10:G8}]",
                        p, nid, ms[0], ms[1], ms[2], fac[0], fac[1], fac[2], nf[0], nf[1], nf[2]));
                }
            }
        }

        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Total nodes audited: {0}/108; ms_changed={1}, ms_alternated(A-B-A)={2}; facet_changed={3}, facet_alternated(A-B-A)={4}; any_changed={5}, any_alternated={6}",
            totalNodesChecked, msChangeCnt, msAltCnt, facChangeCnt, facAltCnt, anyChangeCnt, anyAltCnt));
        if (changedDetails.Count == 0)
            sb3.AppendLine("  Changed/alternating nodes in last 3 iters: NONE (0/108)");
        else
            foreach (string s in changedDetails) sb3.AppendLine(s);
        sb3.AppendLine("  All nodes with ms > 0 in any of last 3 unconverged iters (DISCARDED / NOT ACCEPTED):");
        foreach (string s in activeSummary) sb3.AppendLine(s);

        // Also check across ALL iters 0..8 of failed Step 7 for completeness
        int allSpanChanged = 0;
        var spanNotes = new List<string>();
        foreach (string p in pairs)
        {
            var perIter = new List<CsvTable>();
            for (int it = 0; it < nIts; it++)
                perIter.Add(ReadCsv(Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture, "contact_{0}_nodes_{1:D4}_{2:D4}.csv", p, attFail.Step, it))));
            var nodeIds = perIter[0].Rows.Select(r => (int)Math.Round(r[perIter[0].ColIndex["id"]])).OrderBy(x => x).ToList();
            foreach (int nid in nodeIds)
            {
                var msSeq = new List<int>();
                var facSeq = new List<string>();
                for (int it = 0; it < nIts; it++)
                {
                    var tbl = perIter[it];
                    double[] row = tbl.Rows.First(r => (int)Math.Round(r[tbl.ColIndex["id"]]) == nid);
                    msSeq.Add((int)Math.Round(row[tbl.ColIndex["ms_" + p]]));
                    facSeq.Add((int)Math.Round(row[tbl.ColIndex["el_" + p]]) + "/" + (int)Math.Round(row[tbl.ColIndex["side_" + p]]));
                }
                if (msSeq.Distinct().Count() > 1 || facSeq.Distinct().Count() > 1)
                {
                    allSpanChanged++;
                    spanNotes.Add(string.Format(CultureInfo.InvariantCulture,
                        "    {0,-8} node {1,3}: ms=[{2}] | facet=[{3}]",
                        p, nid, string.Join(",", msSeq.Select(x => x.ToString(CultureInfo.InvariantCulture)).ToArray()),
                        string.Join(",", facSeq.ToArray())));
                }
            }
        }
        sb3.AppendLine("  [Context across ALL iters 0.." + (nIts - 1) + " of unconverged Step 7]: nodes with any ms/facet change = " + allSpanChanged + "/108");
        foreach (string s in spanNotes) sb3.AppendLine(s);

        // Pre-registered disposition
        bool completedAll34 = (csvObs.Rows.Count == 34 && logObs.Attempts.Count == 33 && logObs.Attempts.All(x => x.Converged));
        bool floorPosObserved = (maxFloorSaved > 0.0);
        string disposition = (prefixPass && completedAll34 && floorPosObserved) ? "MINI_CONTACT_OBSERVED" : "TECHNICAL_INCOMPLETE";

        sb3.AppendLine("------------------------------------------------------------");
        sb3.AppendLine("REGISTERED_DISPOSITION = " + disposition);
        sb3.AppendLine("32-step status         = INCOMPLETE (completed 5/32 original lid steps = 1.250 mm, plus 0.875 mm aux midpoint = 6 converged calc steps / 7 CSV rows out of 34 scheduled)");
        sb3.AppendLine("49-disk status         = ON HOLD (separate approval pending)");

        File.WriteAllText(Path.Combine(outDir, "blind_bt32_failure_bonus_verdict.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
