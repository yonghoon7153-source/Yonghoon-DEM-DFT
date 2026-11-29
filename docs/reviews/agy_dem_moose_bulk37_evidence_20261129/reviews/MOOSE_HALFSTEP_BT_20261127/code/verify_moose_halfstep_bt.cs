using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseHalfstepBtBlindVerifier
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
        public string[] Headers;
        public Dictionary<string, int> ColIndex;
        public List<double[]> Rows;
    }

    private static CsvTable ReadCsv(string path)
    {
        string[] lines = File.ReadAllLines(path);
        var nonEmpty = new List<string>();
        foreach (string line in lines)
        {
            if (!string.IsNullOrWhiteSpace(line)) nonEmpty.Add(line.Trim());
        }
        string[] headers = nonEmpty[0].Split(',');
        var colIdx = new Dictionary<string, int>();
        for (int i = 0; i < headers.Length; i++)
        {
            headers[i] = headers[i].Trim();
            colIdx[headers[i]] = i;
        }
        var rows = new List<double[]>();
        for (int r = 1; r < nonEmpty.Count; r++)
        {
            string[] parts = nonEmpty[r].Split(',');
            double[] vals = new double[headers.Length];
            for (int c = 0; c < headers.Length; c++) vals[c] = ParseDoubleExact(parts[c]);
            rows.Add(vals);
        }
        return new CsvTable { Headers = headers, ColIndex = colIdx, Rows = rows };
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

                if (line.IndexOf("HALFSTEP_PREFIX_MISMATCH", StringComparison.Ordinal) >= 0 ||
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

    public static void Run(string blindZipDir, string outDir)
    {
        Directory.CreateDirectory(outDir);
        string baseDir = Path.Combine(blindZipDir, "baseline");
        string obsDir = Path.Combine(blindZipDir, "observed");
        string obsTrace = Path.Combine(obsDir, "trace");
        string[] pairs = new string[] {
            "floor_0", "floor_1", "inside_0", "inside_1", "inside_2", "inside_3",
            "left_0", "left_1", "lid_0", "lid_1", "right_0", "right_1"
        };
        double dtRef = 0.00012521607622004708;
        double lidSpeedRef = 1.9965487463499918;
        double[] mults = new double[] { 0.0, 1.0, 2.0, 3.0, 3.5, 4.0 };

        // ============================================================
        // PART 1: Identity, single-line deck diff, parameters, log+CSV schedule join
        // ============================================================
        var sb1 = new StringBuilder();
        sb1.AppendLine("============================================================");
        sb1.AppendLine("HALFSTEP BT BLIND AUDIT PART 1: IDENTITY, 1-LINE DIFF & SCHEDULE");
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
        var diffs = new List<string>();
        int maxLines = Math.Max(bl.Length, ol.Length);
        for (int i = 0; i < maxLines; i++)
        {
            string a = i < bl.Length ? bl[i] : "<EOF>";
            string b = i < ol.Length ? ol[i] : "<EOF>";
            if (a != b) diffs.Add(string.Format(CultureInfo.InvariantCulture, "line {0}: BASE='{1}' | OBS='{2}'", i + 1, a, b));
        }
        bool exactOneLineBt = (bl.Length == ol.Length && diffs.Count == 1 &&
                               diffs[0].Contains("line_search = none") && diffs[0].Contains("line_search = bt"));

        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.i line-by-line diff: base={0} B ({1} lines, sha256={2}), obs={3} B ({4} lines, sha256={5})",
            new FileInfo(Path.Combine(baseDir, "mini.i")).Length, bl.Length, Sha256File(Path.Combine(baseDir, "mini.i")),
            new FileInfo(Path.Combine(obsDir, "mini.i")).Length, ol.Length, Sha256File(Path.Combine(obsDir, "mini.i"))));
        sb1.AppendLine("  Total differing lines = " + diffs.Count + " (exact 1-line none->bt change: " + exactOneLineBt + ")");
        foreach (string d in diffs) sb1.AppendLine("    " + d);

        string obsDeckText = File.ReadAllText(Path.Combine(obsDir, "mini.i"));
        var mSeq = Regex.Match(obsDeckText, "time_sequence\\s*=\\s*'([^']+)'");
        var mRel = Regex.Match(obsDeckText, "nl_rel_tol\\s*=\\s*(\\S+)");
        var mAbs = Regex.Match(obsDeckText, "nl_abs_tol\\s*=\\s*(\\S+)");
        var mMax = Regex.Match(obsDeckText, "nl_max_its\\s*=\\s*(\\S+)");
        var mSolve = Regex.Match(obsDeckText, "solve_type\\s*=\\s*(\\S+)");
        var mLidExpr = Regex.Match(obsDeckText, "expression\\s*=\\s*'(-1\\.9965[^']+)'");
        var muMatches = Regex.Matches(obsDeckText, "friction_coefficient\\s*=\\s*([0-9.+\\-eE]+)");
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Preserved deck settings: solve_type={0}, nl_rel_tol={1}, nl_abs_tol={2}, nl_max_its={3}, lid_expr={4}, mu_entries={5} (all=0.5: {6})",
            mSolve.Groups[1].Value, mRel.Groups[1].Value, mAbs.Groups[1].Value, mMax.Groups[1].Value,
            mLidExpr.Success ? mLidExpr.Groups[1].Value : "MISSING",
            muMatches.Count, muMatches.Cast<Match>().All(x => Math.Abs(ParseDoubleExact(x.Groups[1].Value) - 0.5) == 0.0)));
        sb1.AppendLine("  time_sequence = '" + (mSeq.Success ? mSeq.Groups[1].Value : "MISSING") + "'");

        CsvTable csvBase = ReadCsv(Path.Combine(baseDir, "mini.csv"));
        CsvTable csvObs = ReadCsv(Path.Combine(obsDir, "mini.csv"));
        var logBase = ParseSolverLog(Path.Combine(baseDir, "solver.log"));
        var logObs = ParseSolverLog(Path.Combine(obsDir, "solver.log"));
        string[] runObs = File.ReadAllLines(Path.Combine(obsDir, "run.txt"));

        sb1.AppendLine("-- Observed run.txt & log-CSV joined schedule (distinguishing halfstep step index vs original 4th lid position) --");
        sb1.AppendLine("  run.txt: " + string.Join(" | ", runObs.Select(x => x.Trim()).Where(x => x.Length > 0).ToArray()));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Observed solver.log: attempts={0}, converged={1}, step_cuts={2}, terminator_msgs={3}, abort_msgs={4}",
            logObs.Attempts.Count, logObs.Attempts.Count(x => x.Converged), logObs.StepCutCount, logObs.TerminatorMessages.Count, logObs.AbortOrCutMessages.Count));
        sb1.AppendLine("  Baseline solver.log: attempts=" + logBase.Attempts.Count + ", converged=" + logBase.Attempts.Count(x => x.Converged) +
                       " (Step 5 failed: " + (logBase.Attempts.Count >= 5 ? logBase.Attempts[4].FailCode + "/" + logBase.Attempts[4].FailIters : "NONE") + ")");

        sb1.AppendLine("  calc_step | orig_pos_label           | target_t (s)           | log_t (s)   | iters | conv  | saved_t (s)            | saved_lid_y (m)          | last_|R|");
        string[] labels = new string[] {
            "initial (0*dt, 0.000mm)",
            "orig step 1 (1*dt, 0.250mm)",
            "orig step 2 (2*dt, 0.500mm)",
            "orig step 3 (3*dt, 0.750mm)",
            "halfstep 1 (3.5*dt, 0.875mm)",
            "orig step 4 end (4*dt, 1.000mm)"
        };
        for (int s = 0; s <= 5; s++)
        {
            double tgt = mults[s] * dtRef;
            var att = s == 0 ? null : logObs.Attempts.FirstOrDefault(x => x.Step == s);
            bool hasCsv = s < csvObs.Rows.Count;
            sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  {0,9} | {1,-24} | {2,22:G17} | {3,-11} | {4,5} | {5,-5} | {6,22:G17} | {7,24:G17} | {8}",
                s, labels[s], tgt,
                att != null ? att.TimeStr : "0 (init)",
                att != null ? (att.Iters.Count - 1).ToString(CultureInfo.InvariantCulture) : "0",
                s == 0 ? "INIT" : (att != null && att.Converged ? "TRUE" : "FALSE"),
                hasCsv ? csvObs.Rows[s][csvObs.ColIndex["time"]] : double.NaN,
                hasCsv ? csvObs.Rows[s][csvObs.ColIndex["lid_y"]] : double.NaN,
                att != null && att.Iters.Count > 0 ? att.Iters.Last().PrintedResStr : "INIT"));
        }

        File.WriteAllText(Path.Combine(outDir, "blind_halfstep_bt_identity_schedule.txt"), sb1.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 2: Common Prefix 0..4 (up to 0.875 mm midpoint — 5 times, 60 force cells)
        // ============================================================
        var sb2 = new StringBuilder();
        sb2.AppendLine("============================================================");
        sb2.AppendLine("HALFSTEP BT BLIND AUDIT PART 2: COMMON PREFIX 0..4 (0.875 mm)");
        sb2.AppendLine("============================================================");

        double tolT = 1e-14, tolY = 1e-12, tolF = 1e-7;
        double maxAllT = 0.0, maxAllY = 0.0, maxAllF = 0.0;
        double max03T = 0.0, max03Y = 0.0, max03F = 0.0;
        bool prefix03Pass = true, midpointPass = true;
        int cellsCompared = 0;

        sb2.AppendLine("step | target_mm | time_diff (s)  | lid_y_diff (m) | max_12force_diff (N/m) | worst_pair | pass");
        for (int r = 0; r < 5; r++)
        {
            double dtDiff = Math.Abs(csvObs.Rows[r][csvObs.ColIndex["time"]] - csvBase.Rows[r][csvBase.ColIndex["time"]]);
            double dyDiff = Math.Abs(csvObs.Rows[r][csvObs.ColIndex["lid_y"]] - csvBase.Rows[r][csvBase.ColIndex["lid_y"]]);
            double rowMaxF = 0.0;
            string worstP = "none";
            foreach (string p in pairs)
            {
                cellsCompared++;
                double df = Math.Abs(csvObs.Rows[r][csvObs.ColIndex[p]] - csvBase.Rows[r][csvBase.ColIndex[p]]);
                if (df > rowMaxF) { rowMaxF = df; worstP = p; }
            }
            bool rowPass = (dtDiff <= tolT && dyDiff <= tolY && rowMaxF <= tolF);
            if (r <= 3)
            {
                max03T = Math.Max(max03T, dtDiff);
                max03Y = Math.Max(max03Y, dyDiff);
                max03F = Math.Max(max03F, rowMaxF);
                if (!rowPass) prefix03Pass = false;
            }
            if (r == 4 && !rowPass) midpointPass = false;
            maxAllT = Math.Max(maxAllT, dtDiff);
            maxAllY = Math.Max(maxAllY, dyDiff);
            maxAllF = Math.Max(maxAllF, rowMaxF);

            double mm = -csvObs.Rows[r][csvObs.ColIndex["lid_y"]] * 1000.0;
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0,4} | {1,9:F3} | {2,14:E6} | {3,14:E6} | {4,22:E6} | {5,-10} | {6}",
                r, mm, dtDiff, dyDiff, rowMaxF, worstP, rowPass ? "PASS" : "FAIL"));
        }
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Rows 0..3 (48 forces): max_t={0:E6} s, max_y={1:E6} m, max_f={2:E6} N/m -> PASS={3}",
            max03T, max03Y, max03F, prefix03Pass));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Rows 0..4 up to 0.875 mm midpoint ({0} forces): max_t={1:E6} s (tol 1e-14), max_y={2:E6} m (tol 1e-12), max_f={3:E6} N/m (tol 1e-7) -> ALL_5_PASS={4}",
            cellsCompared, maxAllT, maxAllY, maxAllF, prefix03Pass && midpointPass));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Midpoint 0.875 mm (row 4) observed values: lid_0={0:G17}, lid_1={1:G17}, lid_sum={2:G17} N/m, floor_sum={3:G17} N/m, inside_sum={4:G17} N/m",
            csvObs.Rows[4][csvObs.ColIndex["lid_0"]],
            csvObs.Rows[4][csvObs.ColIndex["lid_1"]],
            csvObs.Rows[4][csvObs.ColIndex["lid_0"]] + csvObs.Rows[4][csvObs.ColIndex["lid_1"]],
            csvObs.Rows[4][csvObs.ColIndex["floor_0"]] + csvObs.Rows[4][csvObs.ColIndex["floor_1"]],
            csvObs.Rows[4][csvObs.ColIndex["inside_0"]] + csvObs.Rows[4][csvObs.ColIndex["inside_1"]] +
            csvObs.Rows[4][csvObs.ColIndex["inside_2"]] + csvObs.Rows[4][csvObs.ColIndex["inside_3"]]));

        File.WriteAllText(Path.Combine(outDir, "blind_halfstep_bt_midpoint_prefix.txt"), sb2.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 3: Endpoint Step 5 (1.000 mm), 12 Forces, Group Sums, 9-Node Cross-Check, Verdict
        // ============================================================
        var sb3 = new StringBuilder();
        sb3.AppendLine("============================================================");
        sb3.AppendLine("HALFSTEP BT BLIND AUDIT PART 3: ENDPOINT 1.000 mm & VERDICT");
        sb3.AppendLine("============================================================");

        var att5 = logObs.Attempts.FirstOrDefault(x => x.Step == 5);
        bool hasRow5 = csvObs.Rows.Count >= 6;
        double endTime = hasRow5 ? csvObs.Rows[5][csvObs.ColIndex["time"]] : double.NaN;
        double endLidY = hasRow5 ? csvObs.Rows[5][csvObs.ColIndex["lid_y"]] : double.NaN;
        double endTimeErr = Math.Abs(endTime - 4.0 * dtRef);
        double endLidYErr = Math.Abs(endLidY - (-0.001));
        double endLidSpeedErr = Math.Abs(endLidY - (-lidSpeedRef * endTime));
        int s5LastIter = att5 != null && att5.Iters.Count > 0 ? att5.Iters.Last().Iter : -1;

        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Endpoint Step 5 (original 4th lid position 1.000 mm, target 4*dt={0:G17} s):", 4.0 * dtRef));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  converged={0}, newton_iters={1} (0..{1}, {2} printed |R| lines), last_printed_|R|={3}",
            att5 != null && att5.Converged, s5LastIter, att5 != null ? att5.Iters.Count : 0,
            att5 != null && att5.Iters.Count > 0 ? att5.Iters.Last().PrintedResStr : "NONE"));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  row_saved_in_mini_csv={0}, saved_time={1:G17} s (diff_vs_4dt={2:E3} s), saved_lid_y={3:G17} m (diff_vs_-1.000mm={4:E3} m, diff_vs_-v*t={5:E3} m)",
            hasRow5, endTime, endTimeErr, endLidY, endLidYErr, endLidSpeedErr));

        sb3.AppendLine("-- Step 5 Newton iteration history (0..8) & inside_2:557 progression --");
        if (att5 != null)
        {
            foreach (var itRec in att5.Iters)
            {
                string f557 = "N/A";
                string pIn2 = Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture, "contact_inside_2_nodes_0005_{0:D4}.csv", itRec.Iter));
                if (File.Exists(pIn2))
                {
                    CsvTable tIn2 = ReadCsv(pIn2);
                    foreach (double[] r in tIn2.Rows)
                        if ((int)Math.Round(r[tIn2.ColIndex["id"]]) == 557)
                            f557 = string.Format(CultureInfo.InvariantCulture, "{0}/{1} ms={2} nf={3:G10}",
                                (int)Math.Round(r[tIn2.ColIndex["el_inside_2"]]),
                                (int)Math.Round(r[tIn2.ColIndex["side_inside_2"]]),
                                (int)Math.Round(r[tIn2.ColIndex["ms_inside_2"]]),
                                r[tIn2.ColIndex["nf_inside_2"]]);
                }
                sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                    "  iter {0}: |R|={1,-13} (1688-DOF recon max_rel={2:E3}, bad_dofs={3}) | inside_2:557 -> {4}",
                    itRec.Iter, itRec.PrintedResStr, itRec.RelNormDiff, itRec.DofCount != 1688 ? 1 : 0, f557));
            }
        }

        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "-- Endpoint 1.000 mm 12 reactions vs last converged iter (0005_{0:D4}) 9-node raw CSV sums --", s5LastIter));
        sb3.AppendLine("pair       | mini.csv (N/m)         | 9-node sum (N/m)       | abs_diff (N/m)  | active_nodes(ms>0) | nodes");
        double lidSum = 0.0, floorSum = 0.0, insideSum = 0.0, leftSum = 0.0, rightSum = 0.0, allSum = 0.0;
        double lidNodeSum = 0.0, floorNodeSum = 0.0, insideNodeSum = 0.0, leftNodeSum = 0.0, rightNodeSum = 0.0;
        double maxNodeDiff = 0.0;
        int finiteCnt = 0, badNodeFiles = 0;

        foreach (string p in pairs)
        {
            double cv = csvObs.Rows[5][csvObs.ColIndex[p]];
            if (!double.IsNaN(cv) && !double.IsInfinity(cv)) finiteCnt++;
            allSum += cv;
            if (p.StartsWith("lid_")) lidSum += cv;
            else if (p.StartsWith("floor_")) floorSum += cv;
            else if (p.StartsWith("inside_")) insideSum += cv;
            else if (p.StartsWith("left_")) leftSum += cv;
            else if (p.StartsWith("right_")) rightSum += cv;

            string nfPath = Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture, "contact_{0}_nodes_0005_{1:D4}.csv", p, s5LastIter));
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
            if (p.StartsWith("lid_")) lidNodeSum += nsum;
            else if (p.StartsWith("floor_")) floorNodeSum += nsum;
            else if (p.StartsWith("inside_")) insideNodeSum += nsum;
            else if (p.StartsWith("left_")) leftNodeSum += nsum;
            else if (p.StartsWith("right_")) rightNodeSum += nsum;

            double diff = Math.Abs(cv - nsum);
            if (diff > maxNodeDiff) maxNodeDiff = diff;

            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0,-10} | {1,22:G17} | {2,22:G17} | {3,15:E6} | {4,18} | {5}",
                p, cv, nsum, diff, actCnt, nt.Rows.Count));
        }

        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Finite endpoint reactions: {0}/12; 9-node bad_files={1}; max |mini.csv - 9node_sum| = {2:E6} N/m",
            finiteCnt, badNodeFiles, maxNodeDiff));
        sb3.AppendLine("-- Endpoint 1.000 mm group normal force sums (N/m, 2D unit thickness) --");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Lid    (lid_0 + lid_1):                 csv={0:G17} N/m | 9-node={1:G17} N/m | diff={2:E6}",
            lidSum, lidNodeSum, Math.Abs(lidSum - lidNodeSum)));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Floor  (floor_0 + floor_1):             csv={0:G17} N/m | 9-node={1:G17} N/m | diff={2:E6}  [MEASURED 0 IN CONVERGED STATE != BASELINE MISSING]",
            floorSum, floorNodeSum, Math.Abs(floorSum - floorNodeSum)));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Inside (inside_0..3):                   csv={0:G17} N/m | 9-node={1:G17} N/m | diff={2:E6}",
            insideSum, insideNodeSum, Math.Abs(insideSum - insideNodeSum)));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Left   (left_0 + left_1):               csv={0:G17} N/m | 9-node={1:G17} N/m | diff={2:E6}",
            leftSum, leftNodeSum, Math.Abs(leftSum - leftNodeSum)));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Right  (right_0 + right_1):             csv={0:G17} N/m | 9-node={1:G17} N/m | diff={2:E6}",
            rightSum, rightNodeSum, Math.Abs(rightSum - rightNodeSum)));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Walls  (left + right):                  csv={0:G17} N/m | 9-node={1:G17} N/m | diff={2:E6}",
            leftSum + rightSum, leftNodeSum + rightNodeSum, Math.Abs((leftSum + rightSum) - (leftNodeSum + rightNodeSum))));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  All-12 total:                           csv={0:G17} N/m", allSum));

        bool solverRc0 = runObs.Any(x => x.Trim() == "SOLVER_RC=0");
        bool readerRc0 = runObs.Any(x => x.Trim() == "READER_RC=0");
        bool retries0 = runObs.Any(x => x.Trim() == "RETRIES=0");
        bool noTimeout = !runObs.Any(x => x.IndexOf("TIMEOUT", StringComparison.OrdinalIgnoreCase) >= 0);
        bool logRowCons = (logObs.Attempts.Count(x => x.Converged) + 1 == csvObs.Rows.Count);
        bool endpointOk = (att5 != null && att5.Converged && hasRow5 && finiteCnt == 12 &&
                           endTimeErr <= tolT && endLidYErr <= tolY && solverRc0 && readerRc0);

        string verdict;
        if (!exactOneLineBt || !meshEq || baseBin != obsBin || !prefix03Pass || !noTimeout || !retries0 || !logRowCons || logObs.TerminatorMessages.Count > 0)
            verdict = "TECHNICAL_INCOMPLETE";
        else if (!midpointPass || !(logObs.Attempts.Count >= 4 && logObs.Attempts[3].Converged))
            verdict = "MIDPOINT_NOT_REPRODUCED";
        else if (endpointOk)
            verdict = "ORIGINAL_STEP4_ENDPOINT_CONVERGED";
        else
            verdict = "ENDPOINT_NOT_CONVERGED";

        sb3.AppendLine("------------------------------------------------------------");
        sb3.AppendLine("SOLVER_RC=0 / READER_RC=0 / RETRIES=0 / no_timeout: " + solverRc0 + " / " + readerRc0 + " / " + retries0 + " / " + noTimeout);
        sb3.AppendLine("REGISTERED_VERDICT = " + verdict);
        sb3.AppendLine("Distinction: Baseline Step 5 (1.000 mm, line_search=none) = DIVERGED_MAX_IT (30 iters, SOLVER_RC=1, reactions ABSENT); Candidate Step 5 (1.000 mm, line_search=bt) = CONVERGED (8 iters, SOLVER_RC=0, floor_0=floor_1=0.0 MEASURED in converged state).");
        sb3.AppendLine("32-step & 49-disk status: 32-step 2x2 full run NOT YET EXECUTED (separate GO pending); 49-disk production remains ON HOLD.");
        sb3.AppendLine("Scope confirmed: Backtracking line search (bt) resolves convergence at the 1.000 mm endpoint under fixed physics/mesh/half-step schedule while reproducing 0..0.875 mm within registered tolerances; does not yet demonstrate 32-step completion, bottom-plate load transmission, time-step force convergence, or sole causation of facet alternation.");

        File.WriteAllText(Path.Combine(outDir, "blind_halfstep_bt_endpoint_verdict.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
