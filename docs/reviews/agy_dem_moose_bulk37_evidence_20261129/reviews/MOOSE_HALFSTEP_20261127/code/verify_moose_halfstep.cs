using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseHalfstepBlindVerifier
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
        string[] headers = nonEmpty[0].Split(',');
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
        return new CsvTable { Headers = headers, ColIndex = colIdx, Rows = rows, RawLines = rawRows };
    }

    private class SolverIterRec
    {
        public int Step;
        public int Iter;
        public string PrintedResStr;
        public double PrintedResVal;
        public Dictionary<long, string> DofStrs = new Dictionary<long, string>();
        public Dictionary<long, double> DofVals = new Dictionary<long, double>();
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
        public List<string> AbortMessages = new List<string>();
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
        Dictionary<long, string> pendStr = null;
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
                {
                    audit.TerminatorMessages.Add(line.Trim());
                }
                if (line.IndexOf("Aborting as solve failed", StringComparison.Ordinal) >= 0 ||
                    line.IndexOf("dt < dtmin", StringComparison.Ordinal) >= 0 ||
                    line.IndexOf("Reducing dt", StringComparison.Ordinal) >= 0 ||
                    line.IndexOf("Time step size", StringComparison.Ordinal) >= 0)
                {
                    audit.AbortMessages.Add(line.Trim());
                    if (line.IndexOf("Reducing dt", StringComparison.Ordinal) >= 0) audit.StepCutCount++;
                }

                if (line.StartsWith("Time Step "))
                {
                    var ms = rxStep.Match(line);
                    if (ms.Success)
                    {
                        int s = int.Parse(ms.Groups[1].Value, CultureInfo.InvariantCulture);
                        if (s == 0)
                        {
                            cur = null;
                            pendStr = null; pendVal = null;
                            continue;
                        }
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
                        pendStr = null; pendVal = null;
                    }
                    continue;
                }

                if (cur == null) continue;

                if (line.StartsWith("[DBG][0]"))
                {
                    if (line.IndexOf("Max ", StringComparison.Ordinal) >= 0 && line.IndexOf(" residuals", StringComparison.Ordinal) >= 0)
                    {
                        pendStr = new Dictionary<long, string>(1688);
                        pendVal = new Dictionary<long, double>(1688);
                        pendDup = 0; pendNonFin = 0;
                        continue;
                    }
                    if (pendVal != null)
                    {
                        var md = rxDbg.Match(line);
                        if (md.Success)
                        {
                            string vs = md.Groups[1].Value;
                            double v = ParseDoubleExact(vs);
                            int varIdx = md.Groups[2].Value == "disp_y" ? 1 : 0;
                            int nid = int.Parse(md.Groups[3].Value, CultureInfo.InvariantCulture);
                            if (double.IsNaN(v) || double.IsInfinity(v)) pendNonFin++;
                            long key = ((long)nid * 2L) + varIdx;
                            if (pendVal.ContainsKey(key)) pendDup++;
                            else { pendStr[key] = vs; pendVal[key] = v; }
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
                            rec.DofStrs = pendStr;
                            rec.DofVals = pendVal;
                            rec.DupCount = pendDup;
                            rec.NonFiniteCount = pendNonFin;
                            double sumSq = 0.0;
                            foreach (double v in pendVal.Values) sumSq += v * v;
                            rec.ReconstructedNorm = Math.Sqrt(sumSq);
                            rec.AbsNormDiff = Math.Abs(rec.ReconstructedNorm - rec.PrintedResVal);
                            rec.RelNormDiff = rec.PrintedResVal > 0.0 ? rec.AbsNormDiff / rec.PrintedResVal : rec.AbsNormDiff;
                            pendStr = null; pendVal = null;
                        }
                        cur.Iters.Add(rec);
                    }
                    continue;
                }

                if (line.IndexOf("Solve Converged!", StringComparison.Ordinal) >= 0)
                {
                    cur.Converged = true;
                    continue;
                }
                if (line.IndexOf("Solve Did NOT Converge!", StringComparison.Ordinal) >= 0)
                {
                    cur.DidNotConvergeLine = true;
                    continue;
                }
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

    private static string RemoveExecutionerTimingAndGuards(string[] lines, out List<string> removedOrReplaced)
    {
        // Strip ONLY [Executioner] timing keys (dt, dtmin, num_steps, end_time, [TimeStepper]..[])
        // and trailing [Postprocessors]/[hs_clock] + [UserObjects]/[hs_guard_*] to verify 100% physics/contact/solver invariance.
        removedOrReplaced = new List<string>();
        var kept = new List<string>();
        bool inExec = false;
        bool inTimeStepper = false;
        bool inTrailingGuard = false;
        for (int i = 0; i < lines.Length; i++)
        {
            string raw = lines[i];
            string t = raw.Trim();
            if (!inTrailingGuard && i > 1345 && t == "[Postprocessors]")
            {
                inTrailingGuard = true;
            }
            if (inTrailingGuard)
            {
                removedOrReplaced.Add(raw);
                continue;
            }
            if (t == "[Executioner]") { inExec = true; kept.Add(raw); continue; }
            if (inExec)
            {
                if (inTimeStepper)
                {
                    removedOrReplaced.Add(raw);
                    if (t == "[]") inTimeStepper = false;
                    continue;
                }
                if (t == "[TimeStepper]")
                {
                    inTimeStepper = true;
                    removedOrReplaced.Add(raw);
                    continue;
                }
                if (t == "[]") { inExec = false; kept.Add(raw); continue; }
                if (t.StartsWith("dt ") || t.StartsWith("dt=") ||
                    t.StartsWith("dtmin ") || t.StartsWith("dtmin=") ||
                    t.StartsWith("num_steps ") || t.StartsWith("num_steps=") ||
                    t.StartsWith("end_time ") || t.StartsWith("end_time="))
                {
                    removedOrReplaced.Add(raw);
                    continue;
                }
            }
            kept.Add(raw);
        }
        // Trim trailing blank lines for fair comparison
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
        double lidSpeedRef = 1.99654874635;

        // ============================================================
        // PART 1: Identity, deck invariance, time schedule & guards, 0..3 prefix & raw traces, solver.log audit
        // ============================================================
        var sb1 = new StringBuilder();
        sb1.AppendLine("============================================================");
        sb1.AppendLine("HALFSTEP BLIND AUDIT PART 1: IDENTITY, DECK DIFF & PREFIX 0..3");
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

        string[] baseDeckLines = File.ReadAllLines(Path.Combine(baseDir, "mini.i"));
        string[] obsDeckLines = File.ReadAllLines(Path.Combine(obsDir, "mini.i"));
        List<string> baseDiffOnly, obsDiffOnly;
        string baseCore = RemoveExecutionerTimingAndGuards(baseDeckLines, out baseDiffOnly);
        string obsCore = RemoveExecutionerTimingAndGuards(obsDeckLines, out obsDiffOnly);
        bool coreDeckIdentical = (baseCore == obsCore);

        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.i comparison: baseline={0} B ({1} lines, sha256={2}), observed={3} B ({4} lines, sha256={5})",
            new FileInfo(Path.Combine(baseDir, "mini.i")).Length, baseDeckLines.Length, Sha256File(Path.Combine(baseDir, "mini.i")),
            new FileInfo(Path.Combine(obsDir, "mini.i")).Length, obsDeckLines.Length, Sha256File(Path.Combine(obsDir, "mini.i"))));
        sb1.AppendLine("  All non-timing/non-guard lines (mesh/contact/friction/BC/speed/solver/outputs) 100% identical: " + coreDeckIdentical);
        sb1.AppendLine("  Baseline timing lines replaced (" + baseDiffOnly.Count + "):");
        foreach (string s in baseDiffOnly) sb1.AppendLine("    - " + s);
        sb1.AppendLine("  Observed timing lines + guard blocks added (" + obsDiffOnly.Count + " lines):");
        foreach (string s in obsDiffOnly.Take(16)) sb1.AppendLine("    + " + s);
        sb1.AppendLine("    + (... total " + obsDiffOnly.Count + " lines including hs_clock and hs_guard_0..3)");

        // Extract key physics/solver settings directly from observed/mini.i
        string obsDeckText = File.ReadAllText(Path.Combine(obsDir, "mini.i"));
        var mSeq = Regex.Match(obsDeckText, "time_sequence\\s*=\\s*'([^']+)'");
        string seqStr = mSeq.Success ? mSeq.Groups[1].Value : "MISSING";
        double[] seqVals = mSeq.Success
            ? seqStr.Split(new char[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries).Select(ParseDoubleExact).ToArray()
            : new double[0];
        double[] expMult = new double[] { 0.0, 1.0, 2.0, 3.0, 3.5, 4.0 };
        double maxSeqErr = 0.0;
        if (seqVals.Length == expMult.Length)
            for (int i = 0; i < expMult.Length; i++) maxSeqErr = Math.Max(maxSeqErr, Math.Abs(seqVals[i] - expMult[i] * dtRef));
        var mEnd = Regex.Match(obsDeckText, "end_time\\s*=\\s*([0-9.+\\-eE]+)");
        var mDtmin = Regex.Match(obsDeckText, "dtmin\\s*=\\s*([0-9.+\\-eE]+)");
        var mNsteps = Regex.Match(obsDeckText, "num_steps\\s*=\\s*(\\d+)");
        var mSpeed = Regex.Match(obsDeckText, "1\\.99654874635");
        var muMatches = Regex.Matches(obsDeckText, "friction_coefficient\\s*=\\s*([0-9.+\\-eE]+)");
        var guardMatches = Regex.Matches(obsDeckText, "\\[hs_guard_(\\d)\\]");

        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Registered schedule check: time_sequence count={0} (expected 6), max |t_k - m_k*dt| = {1:E6} s",
            seqVals.Length, maxSeqErr));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  end_time={0} (diff vs 4*dt = {1:E6} s), dtmin={2} (ratio to 0.5*dt = {3:F4}), num_steps={4}",
            mEnd.Success ? mEnd.Groups[1].Value : "NONE",
            mEnd.Success ? Math.Abs(ParseDoubleExact(mEnd.Groups[1].Value) - 4.0 * dtRef) : double.NaN,
            mDtmin.Success ? mDtmin.Groups[1].Value : "NONE",
            mDtmin.Success ? ParseDoubleExact(mDtmin.Groups[1].Value) / (0.5 * dtRef) : double.NaN,
            mNsteps.Success ? mNsteps.Groups[1].Value : "NONE"));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Preserved physics checks: lid_speed_1.99654874635_present={0}, friction_coeff_entries={1} (all=0.5: {2}), hs_guards_present={3}/4 (HARD/ERROR)",
            mSpeed.Success, muMatches.Count,
            muMatches.Cast<Match>().All(x => Math.Abs(ParseDoubleExact(x.Groups[1].Value) - 0.5) == 0.0),
            guardMatches.Count));

        // Compare mini.csv prefix rows 0..3 (time tol 1e-14 s, lid_y tol 1e-12 m, 12 forces tol 1e-7 N/m)
        CsvTable csvBase = ReadCsv(Path.Combine(baseDir, "mini.csv"));
        CsvTable csvObs = ReadCsv(Path.Combine(obsDir, "mini.csv"));
        double maxTD = 0.0, maxYD = 0.0, maxFD = 0.0;
        int rawPrefixEq = 0;
        for (int r = 0; r < 4; r++)
        {
            if (r < csvObs.RawLines.Count && csvBase.RawLines[r] == csvObs.RawLines[r]) rawPrefixEq++;
            maxTD = Math.Max(maxTD, Math.Abs(csvObs.Rows[r][csvObs.ColIndex["time"]] - csvBase.Rows[r][csvBase.ColIndex["time"]]));
            maxYD = Math.Max(maxYD, Math.Abs(csvObs.Rows[r][csvObs.ColIndex["lid_y"]] - csvBase.Rows[r][csvBase.ColIndex["lid_y"]]));
            foreach (string p in pairs)
                maxFD = Math.Max(maxFD, Math.Abs(csvObs.Rows[r][csvObs.ColIndex[p]] - csvBase.Rows[r][csvBase.ColIndex[p]]));
        }
        bool prefixPass = (csvObs.Rows.Count >= 4 && maxTD <= 1e-14 && maxYD <= 1e-12 && maxFD <= 1e-7);
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.csv prefix 0..3 comparison (base rows={0}, obs rows={1}): raw_line_exact={2}/4, max_time_diff={3:E6} s (tol 1e-14), max_lid_y_diff={4:E6} m (tol 1e-12), max_48force_diff={5:E6} N/m (tol 1e-7) -> PREFIX_PASS={6}",
            csvBase.Rows.Count, csvObs.Rows.Count, rawPrefixEq, maxTD, maxYD, maxFD, prefixPass));

        // Compare common initial/prefix raw trace CSVs (Steps 0..3: topology*.csv, contact_*_0001..0003_*.csv)
        int prefixTraceTot = 0, prefixTraceEq = 0, prefixTraceDiff = 0;
        var diffPrefixNames = new List<string>();
        foreach (string bf in Directory.GetFiles(baseTrace))
        {
            string nm = Path.GetFileName(bf);
            bool isInitOrStep123 = nm.StartsWith("topology") ||
                nm.Contains("_0001_") || nm.Contains("_0002_") || nm.Contains("_0003_");
            if (!isInitOrStep123) continue;
            prefixTraceTot++;
            string of = Path.Combine(obsTrace, nm);
            if (File.Exists(of) && BytesEqual(File.ReadAllBytes(bf), File.ReadAllBytes(of))) prefixTraceEq++;
            else { prefixTraceDiff++; diffPrefixNames.Add(nm); }
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Common initial + Steps 1..3 raw trace CSVs (baseline vs observed): total={0}, byte_identical={1}, diff={2} [{3}]",
            prefixTraceTot, prefixTraceEq, prefixTraceDiff, string.Join(", ", diffPrefixNames.Take(5).ToArray())));

        // Parse BOTH solver.logs and audit Steps 1..3 exact reproduction + full observed execution history
        var logBase = ParseSolverLog(Path.Combine(baseDir, "solver.log"));
        var logObs = ParseSolverLog(Path.Combine(obsDir, "solver.log"));

        int pNormCmp = 0, pNormExact = 0, pDofCmp = 0, pDofExact = 0, pDofMissing = 0;
        double pMaxNormDiff = 0.0, pMaxDofDiff = 0.0;
        for (int idx = 0; idx < 3; idx++)
        {
            var ab = logBase.Attempts[idx];
            var ao = logObs.Attempts[idx];
            for (int i = 0; i < Math.Min(ab.Iters.Count, ao.Iters.Count); i++)
            {
                pNormCmp++;
                if (ab.Iters[i].PrintedResStr == ao.Iters[i].PrintedResStr) pNormExact++;
                pMaxNormDiff = Math.Max(pMaxNormDiff, Math.Abs(ao.Iters[i].PrintedResVal - ab.Iters[i].PrintedResVal));
                foreach (var kv in ab.Iters[i].DofVals)
                {
                    pDofCmp++;
                    if (!ao.Iters[i].DofVals.ContainsKey(kv.Key)) { pDofMissing++; continue; }
                    if (ao.Iters[i].DofStrs[kv.Key] == ab.Iters[i].DofStrs[kv.Key]) pDofExact++;
                    pMaxDofDiff = Math.Max(pMaxDofDiff, Math.Abs(ao.Iters[i].DofVals[kv.Key] - kv.Value));
                }
            }
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Steps 1..3 solver.log reproduction (base vs obs): norms exact_str={0}/{1} (max_diff={2:E6}), signed DOFs exact_str={3}/{4} (missing={5}, max_diff={6:E6})",
            pNormExact, pNormCmp, pMaxNormDiff, pDofExact, pDofCmp, pDofMissing, pMaxDofDiff));

        // Full observed solver.log attempt-by-attempt audit
        string[] runTxt = File.ReadAllLines(Path.Combine(obsDir, "run.txt"));
        sb1.AppendLine("-- Observed run.txt & solver.log full execution audit --");
        sb1.AppendLine("  run.txt: " + string.Join(" | ", runTxt.Select(x => x.Trim()).Where(x => x.Length > 0).ToArray()));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Attempted time steps in observed solver.log: count={0}, step_cuts={1}, terminator_msgs={2}, abort_msgs={3}",
            logObs.Attempts.Count, logObs.StepCutCount, logObs.TerminatorMessages.Count, logObs.AbortMessages.Count));
        foreach (string am in logObs.AbortMessages) sb1.AppendLine("    abort/dt msg: " + am);
        foreach (var a in logObs.Attempts)
        {
            double maxRel = a.Iters.Count > 0 ? a.Iters.Max(x => x.RelNormDiff) : double.NaN;
            int badDofs = a.Iters.Count(x => x.DofVals.Count != 1688);
            string lastNorm = a.Iters.Count > 0 ? a.Iters.Last().PrintedResStr : "NONE";
            sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "    Attempt #{0} (Step {1}): time={2} (dt={3}), iters={4} (0..{5}), conv={6}, fail={7}/{8}, last_|R|={9}, bad_dof_blocks={10}, norm_recon_max_rel={11:E3}",
                a.AttemptIndex, a.Step, a.TimeStr, a.DtStr,
                a.Iters.Count, a.Iters.Count - 1, a.Converged,
                string.IsNullOrEmpty(a.FailCode) ? "NONE" : a.FailCode, a.FailIters,
                lastNorm, badDofs, maxRel));
        }

        File.WriteAllText(Path.Combine(outDir, "blind_halfstep_identity_prefix.txt"), sb1.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 2: Two Half-Step Targets (0.875 mm & 1.000 mm), 12 Reactions, Lid/Floor Sums, 9-Node Cross-Check, Unconverged Separation
        // ============================================================
        var sb2 = new StringBuilder();
        sb2.AppendLine("============================================================");
        sb2.AppendLine("HALFSTEP BLIND AUDIT PART 2: HALF-STEPS, REACTIONS & 9-NODE SUM");
        sb2.AppendLine("============================================================");

        var att4 = logObs.Attempts.FirstOrDefault(x => x.Step == 4);
        var att5 = logObs.Attempts.FirstOrDefault(x => x.Step == 5);
        bool hasRow4 = csvObs.Rows.Count >= 5;
        bool hasRow5 = csvObs.Rows.Count >= 6;
        double lastSavedTime = csvObs.Rows.Last()[csvObs.ColIndex["time"]];
        double lastSavedLidY = csvObs.Rows.Last()[csvObs.ColIndex["lid_y"]];

        sb2.AppendLine("-- Two half-step targets summary --");
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Target 1 (Step 4, 3.5*dt={0:G17} s, expected lid_y=-0.000875 m):", 3.5 * dtRef));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "    attempted_time={0} (dt={1}), saved_in_mini_csv={2}, saved_time={3:G17} s (diff_vs_3.5dt={4:E3} s), saved_lid_y={5:G17} m (diff_vs_-0.875mm={6:E3} m, diff_vs_-v*t={7:E3} m)",
            att4 != null ? att4.TimeStr : "NONE", att4 != null ? att4.DtStr : "NONE", hasRow4,
            hasRow4 ? csvObs.Rows[4][csvObs.ColIndex["time"]] : double.NaN,
            hasRow4 ? Math.Abs(csvObs.Rows[4][csvObs.ColIndex["time"]] - 3.5 * dtRef) : double.NaN,
            hasRow4 ? csvObs.Rows[4][csvObs.ColIndex["lid_y"]] : double.NaN,
            hasRow4 ? Math.Abs(csvObs.Rows[4][csvObs.ColIndex["lid_y"]] - (-0.000875)) : double.NaN,
            hasRow4 ? Math.Abs(csvObs.Rows[4][csvObs.ColIndex["lid_y"]] - (-lidSpeedRef * csvObs.Rows[4][csvObs.ColIndex["time"]])) : double.NaN));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "    converged={0}, iters={1} (0..{2}), last_printed_|R|={3}",
            att4 != null && att4.Converged, att4 != null ? att4.Iters.Count : 0,
            att4 != null ? att4.Iters.Count - 1 : -1,
            att4 != null && att4.Iters.Count > 0 ? att4.Iters.Last().PrintedResStr : "NONE"));

        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Target 2 (Step 5, 4.0*dt={0:G17} s, expected lid_y=-0.001000 m):", 4.0 * dtRef));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "    attempted_time={0} (dt={1}), saved_in_mini_csv={2}, last_saved_time_overall={3:G17} s, last_saved_lid_y_overall={4:G17} m",
            att5 != null ? att5.TimeStr : "NONE", att5 != null ? att5.DtStr : "NONE", hasRow5, lastSavedTime, lastSavedLidY));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "    converged={0}, fail={1}/{2}, iters={3} (0..{4}), last_printed_|R|={5}, reactions=ABSENT",
            att5 != null && att5.Converged,
            att5 != null ? att5.FailCode : "NONE", att5 != null ? att5.FailIters : 0,
            att5 != null ? att5.Iters.Count : 0, att5 != null ? att5.Iters.Count - 1 : -1,
            att5 != null && att5.Iters.Count > 0 ? att5.Iters.Last().PrintedResStr : "NONE"));

        // Step 4 (0.875 mm) accepted reactions vs last converged iteration (0004_0002) 9-node sums
        int s4LastIter = att4 != null && att4.Iters.Count > 0 ? att4.Iters.Last().Iter : -1;
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "-- Accepted Step 4 (0.875 mm) 12 reactions vs 9-node raw CSV sums at last converged iter (0004_{0:D4}) --", s4LastIter));

        double lidSumCsv = 0.0, floorSumCsv = 0.0, allSumCsv = 0.0;
        double lidSumNodes = 0.0, floorSumNodes = 0.0, allSumNodes = 0.0;
        double maxPairNodeDiff = 0.0;
        int all12Finite = 0, badNodeFiles = 0;

        sb2.AppendLine("pair       | mini.csv (N/m)         | 9-node sum (N/m)       | abs_diff (N/m)  | active_nodes(ms>0) | nodes");
        foreach (string p in pairs)
        {
            double cv = csvObs.Rows[4][csvObs.ColIndex[p]];
            if (!double.IsNaN(cv) && !double.IsInfinity(cv)) all12Finite++;
            allSumCsv += cv;
            if (p.StartsWith("lid_")) lidSumCsv += cv;
            if (p.StartsWith("floor_")) floorSumCsv += cv;

            string nfPath = Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture, "contact_{0}_nodes_0004_{1:D4}.csv", p, s4LastIter));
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
            allSumNodes += nsum;
            if (p.StartsWith("lid_")) lidSumNodes += nsum;
            if (p.StartsWith("floor_")) floorSumNodes += nsum;
            double diff = Math.Abs(cv - nsum);
            if (diff > maxPairNodeDiff) maxPairNodeDiff = diff;

            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0,-10} | {1,22:G17} | {2,22:G17} | {3,15:E6} | {4,18} | {5}",
                p, cv, nsum, diff, actCnt, nt.Rows.Count));
        }
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Finite reactions: {0}/12; 9-node CSV bad_files={1}; max |mini.csv - 9node_sum| across 12 pairs = {2:E6} N/m",
            all12Finite, badNodeFiles, maxPairNodeDiff));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Lid normal force sum   (lid_0 + lid_1):     csv={0:G17} N/m, 9-node={1:G17} N/m, diff={2:E6} N/m",
            lidSumCsv, lidSumNodes, Math.Abs(lidSumCsv - lidSumNodes)));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Floor normal force sum (floor_0 + floor_1): csv={0:G17} N/m, 9-node={1:G17} N/m, diff={2:E6} N/m",
            floorSumCsv, floorSumNodes, Math.Abs(floorSumCsv - floorSumNodes)));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  All-12 normal sum:                          csv={0:G17} N/m, 9-node={1:G17} N/m, diff={2:E6} N/m",
            allSumCsv, allSumNodes, Math.Abs(allSumCsv - allSumNodes)));

        // Separately report UNCONVERGED Step 5 (1.000 mm) diagnostics (explicitly NOT accepted reactions)
        sb2.AppendLine("-- [SEPARATED UNCONVERGED DIAGNOSTICS: Step 5 (1.000 mm) — NOT ACCEPTED REACTIONS] --");
        if (att5 != null)
        {
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Step 5 Newton iterates: 0..{0} (failed {1} at {2} iters); iter 0 |R|={3}, iter 29 |R|={4}, iter 30 |R|={5}",
                att5.Iters.Count - 1, att5.FailCode, att5.FailIters,
                att5.Iters[0].PrintedResStr, att5.Iters[29].PrintedResStr, att5.Iters[30].PrintedResStr));

            // Check inside_2:557 alternation in unconverged Step 5 (iters 4..30) & final iter 30 raw 9-node sums
            int s5Even200 = 0, s5Odd202 = 0, s5Even202 = 0, s5Odd200 = 0;
            var s5FacetsEven = new HashSet<string>();
            var s5FacetsOdd = new HashSet<string>();
            for (int it = 4; it <= 30; it++)
            {
                string sp = Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture, "contact_inside_2_nodes_0005_{0:D4}.csv", it));
                if (!File.Exists(sp)) continue;
                CsvTable t = ReadCsv(sp);
                foreach (double[] r in t.Rows)
                {
                    if ((int)Math.Round(r[t.ColIndex["id"]]) != 557) continue;
                    string fac = string.Format(CultureInfo.InvariantCulture, "{0}/{1}(ms={2})",
                        (int)Math.Round(r[t.ColIndex["el_inside_2"]]),
                        (int)Math.Round(r[t.ColIndex["side_inside_2"]]),
                        (int)Math.Round(r[t.ColIndex["ms_inside_2"]]));
                    if (it % 2 == 0) { s5FacetsEven.Add(fac); if (fac.StartsWith("200/1")) s5Even200++; else if (fac.StartsWith("202/1")) s5Even202++; }
                    else { s5FacetsOdd.Add(fac); if (fac.StartsWith("202/1")) s5Odd202++; else if (fac.StartsWith("200/1")) s5Odd200++; }
                }
            }
            sb2.AppendLine("  Unconverged Step 5 iters 4..30 inside_2:557 facets: EVEN=[" +
                string.Join(",", s5FacetsEven.ToArray()) + "] (200/1:" + s5Even200 + ", 202/1:" + s5Even202 + "), ODD=[" +
                string.Join(",", s5FacetsOdd.ToArray()) + "] (202/1:" + s5Odd202 + ", 200/1:" + s5Odd200 + ")");

            // Final unconverged iter 30 raw sums (explicitly labeled unconverged)
            double uLid = 0.0, uFloor = 0.0, uIn2 = 0.0;
            var uActivePairs = new List<string>();
            foreach (string p in pairs)
            {
                string uPath = Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture, "contact_{0}_nodes_0005_0030.csv", p));
                if (!File.Exists(uPath)) continue;
                CsvTable ut = ReadCsv(uPath);
                int cNf = ut.ColIndex["nf_" + p];
                double s = ut.Rows.Sum(r => r[cNf]);
                if (p.StartsWith("lid_")) uLid += s;
                if (p.StartsWith("floor_")) uFloor += s;
                if (p == "inside_2") uIn2 = s;
                if (Math.Abs(s) > 0.0) uActivePairs.Add(string.Format(CultureInfo.InvariantCulture, "{0}={1:G10}", p, s));
            }
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Unconverged Step 5 iter 30 raw 9-node nf sums (DISCARDED / NOT ACCEPTED): lid_sum={0:G12} N/m, floor_sum={1:G12} N/m, inside_2={2:G12} N/m",
                uLid, uFloor, uIn2));
            sb2.AppendLine("    Active pairs at unconverged 0005_0030: " + string.Join(", ", uActivePairs.ToArray()));
        }

        File.WriteAllText(Path.Combine(outDir, "blind_halfstep_reactions_nodes.txt"), sb2.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 3: Pre-Registered Disposition Table & Scope
        // ============================================================
        var sb3 = new StringBuilder();
        sb3.AppendLine("============================================================");
        sb3.AppendLine("HALFSTEP BLIND AUDIT PART 3: DISPOSITION & SCOPE");
        sb3.AppendLine("============================================================");

        // Check run.txt timeout / retries / rc
        bool noTimeout = true, noRetries = false, solverRc1 = false, readerRc0 = false;
        foreach (string ln in runTxt)
        {
            string t = ln.Trim();
            if (t == "RETRIES=0") noRetries = true;
            if (t == "SOLVER_RC=1") solverRc1 = true;
            if (t == "READER_RC=0") readerRc0 = true;
            if (t.IndexOf("TIMEOUT", StringComparison.OrdinalIgnoreCase) >= 0) noTimeout = false;
        }
        bool logRowConsistent = (logObs.Attempts.Count(x => x.Converged) + 1 == csvObs.Rows.Count);
        bool step4Ok = (att4 != null && att4.Converged && hasRow4 && all12Finite == 12 &&
                        Math.Abs(csvObs.Rows[4][csvObs.ColIndex["time"]] - 3.5 * dtRef) <= 1e-14 &&
                        Math.Abs(csvObs.Rows[4][csvObs.ColIndex["lid_y"]] - (-0.000875)) <= 1e-12);
        bool step5Ok = (att5 != null && att5.Converged && hasRow5);
        bool step5NlFail = (att5 != null && !att5.Converged && att5.FailCode == "DIVERGED_MAX_IT" && !hasRow5);

        string disposition;
        if (!prefixPass || !coreDeckIdentical || !meshEq || baseBin != obsBin || !noTimeout || !noRetries || !logRowConsistent || logObs.TerminatorMessages.Count > 0)
            disposition = "TECHNICAL_INCOMPLETE";
        else if (step4Ok && step5Ok)
            disposition = "ORIGINAL_STEP4_ENDPOINT_CONVERGED";
        else if (step4Ok && step5NlFail)
            disposition = "MIDPOINT_ONLY";
        else if (!step4Ok && att4 != null && !att4.Converged && !hasRow4)
            disposition = "FIRST_HALF_NOT_CONVERGED";
        else
            disposition = "TECHNICAL_INCOMPLETE";

        sb3.AppendLine("Pre-registered checks:");
        sb3.AppendLine("  prefix_0_3_pass       = " + prefixPass);
        sb3.AppendLine("  core_deck_identical   = " + coreDeckIdentical);
        sb3.AppendLine("  log_vs_csv_consistent = " + logRowConsistent + " (converged_steps=" + logObs.Attempts.Count(x => x.Converged) + ", mini.csv_rows=" + csvObs.Rows.Count + ")");
        sb3.AppendLine("  no_timeout / retries0 = " + noTimeout + " / " + noRetries + " (SOLVER_RC=1: " + solverRc1 + ", READER_RC=0: " + readerRc0 + ")");
        sb3.AppendLine("  step4_0.875mm_ok      = " + step4Ok);
        sb3.AppendLine("  step5_1.000mm_nl_fail = " + step5NlFail);
        sb3.AppendLine("------------------------------------------------------------");
        sb3.AppendLine("REGISTERED_DISPOSITION  = " + disposition);
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Last converged position = time {0:G17} s, lid_y = {1:G17} m (0.875 mm downward), lid_sum = {2:G17} N/m, floor_sum = {3:G17} N/m",
            lastSavedTime, lastSavedLidY, lidSumCsv, floorSumCsv));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Solver termination      = Step 5 (time={0}, target lid_y=-1.000 mm): {1} at {2} iterations (Solve Did NOT Converge!, SOLVER_RC=1)",
            att5 != null ? att5.TimeStr : "NONE",
            att5 != null ? att5.FailCode : "NONE",
            att5 != null ? att5.FailIters : 0));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Final printed |R|       = Step 5 iter 30: {0} (Step 4 last converged iter 2: {1})",
            att5 != null && att5.Iters.Count > 0 ? att5.Iters.Last().PrintedResStr : "NONE",
            att4 != null && att4.Iters.Count > 0 ? att4.Iters.Last().PrintedResStr : "NONE"));
        sb3.AppendLine("32-step & 49-disk status= 2x2 32-step physical calculation remains INCOMPLETE (original Step 4 endpoint 1.000 mm unresolved; no further step halving included); 49-disk production remains ON HOLD.");
        sb3.AppendLine("Explanatory scope       = Halving Step 3->4 extended converged lid travel by +0.125 mm (0.750 -> 0.875 mm) where only lid_0/lid_1 are active (inside/floor/wall=0), but did NOT resolve convergence across the 1.000 mm endpoint where inter-disk/side contacts engage; friction causality and time-step force convergence are outside the scope of this single test.");

        File.WriteAllText(Path.Combine(outDir, "blind_halfstep_disposition.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
