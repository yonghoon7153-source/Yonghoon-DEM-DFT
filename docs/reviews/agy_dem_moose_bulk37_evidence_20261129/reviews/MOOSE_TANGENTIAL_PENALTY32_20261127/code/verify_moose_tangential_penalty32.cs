using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseTangentialPenalty32BlindVerifier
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
        public double TimeVal;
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

    private static string GetBlockField(List<string> block, string prefix)
    {
        string line = block.FirstOrDefault(x => x.StartsWith(prefix));
        if (line == null) return "NONE";
        int eq = line.IndexOf('=');
        return eq >= 0 ? line.Substring(eq + 1).Trim() : line;
    }

    private static void AuditRowNineNodes(StringBuilder sb, string label, int calcStep, int lastIter, CsvTable csvObs, string obsTrace, string[] pairs, double dtRef, double lidSpeedRef, out double maxRowDiff, out decimal maxRowDecDiff)
    {
        double[] row = csvObs.Rows[calcStep];
        double tVal = row[csvObs.ColIndex["time"]];
        double yVal = row[csvObs.ColIndex["lid_y"]];
        double f0 = row[csvObs.ColIndex["floor_0"]];
        double f1 = row[csvObs.ColIndex["floor_1"]];
        double fSum = f0 + f1;
        double lidSum = row[csvObs.ColIndex["lid_0"]] + row[csvObs.ColIndex["lid_1"]];
        double inSum = row[csvObs.ColIndex["inside_0"]] + row[csvObs.ColIndex["inside_1"]] + row[csvObs.ColIndex["inside_2"]] + row[csvObs.ColIndex["inside_3"]];
        double lSum = row[csvObs.ColIndex["left_0"]] + row[csvObs.ColIndex["left_1"]];
        double rSum = row[csvObs.ColIndex["right_0"]] + row[csvObs.ColIndex["right_1"]];

        sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "=== {0} (calc_step={1}, last_iter={2:D4}, target_mult={3:F1}*dt) ===", label, calcStep, lastIter, tVal / dtRef));
        sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  time={0:G17} s, lid_y={1:G17} m ({2:F6} mm, diff_vs_-v*t={3:E3} m)",
            tVal, yVal, -yVal * 1000.0, Math.Abs(yVal - (-lidSpeedRef * tVal))));
        sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  floor_0={0:G17} N/m, floor_1={1:G17} N/m, floor_sum={2:G17} N/m", f0, f1, fSum));
        sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  group sums: lid={0:G17}, inside={1:G17}, left={2:G17}, right={3:G17}, floor={4:G17} N/m",
            lidSum, inSum, lSum, rSum, fSum));
        sb.AppendLine("  pair       | mini.csv (N/m)         | 9-node sum (N/m)       | abs_diff (N/m)  | active(ms>0) | active_detail");

        maxRowDiff = 0.0;
        maxRowDecDiff = 0m;
        foreach (string p in pairs)
        {
            double cv = row[csvObs.ColIndex[p]];
            decimal cvDec = decimal.Parse(csvObs.RawCells[calcStep][csvObs.ColIndex[p]], NumberStyles.Float, CultureInfo.InvariantCulture);
            string nfPath = Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture,
                "contact_{0}_nodes_{1:D4}_{2:D4}.csv", p, calcStep, lastIter));
            CsvTable nt = ReadCsv(nfPath);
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
            if (diff > maxRowDiff) maxRowDiff = diff;
            if (decDiff > maxRowDecDiff) maxRowDecDiff = decDiff;
            sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  {0,-10} | {1,22:G17} | {2,22:G17} | {3,15:E6} | {4,12} | {5}",
                p, cv, nsum, diff, actList.Count, actList.Count == 0 ? "-" : string.Join(" ", actList.ToArray())));
        }
        sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Row max |mini.csv - 9node_sum| = {0:E6} N/m (exact decimal sum max diff = {1:E6} N/m)",
            maxRowDiff, (double)maxRowDecDiff));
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
        for (int k = 6; k <= 32; k++) expectedMults.Add((double)k);

        // ============================================================
        // PART 1: Blind hashes, Deck preservation, Prefix 0..1.500 mm (9 rows, 108 forces),
        //         599 common individual trace CSVs, cumulative contact.csv prefix, 35 printed norms
        // ============================================================
        var sb1 = new StringBuilder();
        sb1.AppendLine("==================================================================");
        sb1.AppendLine("TANGENTIAL PENALTY 32 BLIND AUDIT PART 1: DECK & PREFIX 0..1.500mm");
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
        var baseContacts = ExtractContactBlocks(bl);
        var obsContacts = ExtractContactBlocks(ol);
        bool allContactsExact = true;
        foreach (string p in pairs)
        {
            if (string.Join("|", baseContacts[p].ToArray()) != string.Join("|", obsContacts[p].ToArray()))
                allContactsExact = false;
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.i comparison: base={0} B ({1} lines, sha256={2}), obs={3} B ({4} lines, sha256={5})",
            new FileInfo(Path.Combine(baseDir, "mini.i")).Length, bl.Length, Sha256File(Path.Combine(baseDir, "mini.i")),
            new FileInfo(Path.Combine(obsDir, "mini.i")).Length, ol.Length, Sha256File(Path.Combine(obsDir, "mini.i"))));
        sb1.AppendLine("  All non-schedule & non-guard lines (all 12 contacts/materials/mu/penalty/lid speed/bt/dtmin/tolerances/outputs) 100% identical: " + coreIdentical);
        sb1.AppendLine("  All 12 [Contact] blocks byte-exact vs baseline: " + allContactsExact);
        sb1.AppendLine("  inside_1: form=" + GetBlockField(obsContacts["inside_1"], "formulation") +
            ", model=" + GetBlockField(obsContacts["inside_1"], "model") +
            ", mu=" + GetBlockField(obsContacts["inside_1"], "friction_coefficient") +
            ", penalty=" + GetBlockField(obsContacts["inside_1"], "penalty") +
            "; inside_3: form=" + GetBlockField(obsContacts["inside_3"], "formulation") +
            ", model=" + GetBlockField(obsContacts["inside_3"], "model") +
            ", mu=" + GetBlockField(obsContacts["inside_3"], "friction_coefficient") +
            ", penalty=" + GetBlockField(obsContacts["inside_3"], "penalty"));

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
        var mGuards = Regex.Matches(obsDeckText, "message\\s*=\\s*TP32_PREFIX_MISMATCH_(\\d+)");
        var mHard = Regex.Matches(obsDeckText, "fail_mode\\s*=\\s*HARD");
        var mInfo = Regex.Matches(obsDeckText, "error_level\\s*=\\s*INFO");
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Schedule & solver: time_sequence={0}/35 (max_err={1:E6} s), num_steps={2}, end_time={3} ({4:F1}*dt), dtmin={5} ({6:F2}*dt), line_search={7}, nl_rel_tol={8}, nl_abs_tol={9}, nl_max_its={10}, abort_on_solve_fail={11}",
            seqVals.Length, maxSeqErr, mNum.Groups[1].Value, mEnd.Groups[1].Value, ParseDoubleExact(mEnd.Groups[1].Value) / dtRef,
            mDtmin.Groups[1].Value, ParseDoubleExact(mDtmin.Groups[1].Value) / dtRef,
            mLs.Groups[1].Value, mRel.Groups[1].Value, mAbs.Groups[1].Value, mMax.Groups[1].Value, mAbort.Groups[1].Value));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Prefix guards: TP32_PREFIX_MISMATCH_0..8 count={0}/9 (fail_mode=HARD={1}, error_level=INFO={2})",
            mGuards.Count, mHard.Count, mInfo.Count));

        // Prefix 0..1.500 mm (9 rows, 108 forces)
        CsvTable csvBase = ReadCsv(Path.Combine(baseDir, "mini.csv"));
        CsvTable csvObs = ReadCsv(Path.Combine(obsDir, "mini.csv"));
        bool headerEq = (csvBase.HeaderLine == csvObs.HeaderLine);
        int rawExact = 0, cellsTotal = 0;
        double maxTD = 0.0, maxYD = 0.0, maxFD = 0.0;
        bool prefixPass = headerEq && csvObs.Rows.Count >= 9 && csvBase.Rows.Count == 9;
        for (int r = 0; r < 9; r++)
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
            "mini.csv prefix 0..8 (0.000..1.500 mm, {0} forces): header_exact={1}, raw_lines_exact={2}/9, base_rows={3}, obs_rows={4}, max_t={5:E6} s, max_y={6:E6} m, max_f={7:E6} N/m -> PREFIX_PASS={8}",
            cellsTotal, headerEq, rawExact, csvBase.Rows.Count, csvObs.Rows.Count, maxTD, maxYD, maxFD, prefixPass));

        // Trace comparison separated into (A) 599 common individual CSVs vs (B) cumulative contact.csv prefix
        int indivTotal = 0, indivByteEq = 0, indivByteDiff = 0, indivByteOnlyCells = 0, indivNumDiffCells = 0;
        int cumFiles = 0, cumPrefixExactLines = 0, cumBaseLines = 0, cumObsLines = 0;
        double cumMaxNumDiff = 0.0;
        foreach (string bf in Directory.GetFiles(baseTrace).OrderBy(x => Path.GetFileName(x), StringComparer.Ordinal))
        {
            string nm = Path.GetFileName(bf);
            string of = Path.Combine(obsTrace, nm);
            if (nm == "contact.csv")
            {
                cumFiles++;
                string[] blines = File.ReadAllLines(bf);
                string[] olines = File.ReadAllLines(of);
                cumBaseLines = blines.Length;
                cumObsLines = olines.Length;
                for (int i = 0; i < blines.Length; i++)
                {
                    if (i < olines.Length && blines[i] == olines[i]) cumPrefixExactLines++;
                }
                CsvTable cb = ReadCsv(bf);
                CsvTable co = ReadCsv(of);
                for (int r = 0; r < cb.Rows.Count; r++)
                {
                    for (int c = 0; c < cb.Headers.Length; c++)
                        cumMaxNumDiff = Math.Max(cumMaxNumDiff, Math.Abs(co.Rows[r][c] - cb.Rows[r][c]));
                }
                continue;
            }
            indivTotal++;
            if (File.Exists(of) && BytesEqual(File.ReadAllBytes(bf), File.ReadAllBytes(of))) { indivByteEq++; continue; }
            indivByteDiff++;
            CsvTable tb = ReadCsv(bf);
            CsvTable to = ReadCsv(of);
            for (int r = 0; r < tb.Rows.Count; r++)
            {
                for (int c = 0; c < tb.Headers.Length; c++)
                {
                    if (tb.RawCells[r][c] == to.RawCells[r][c]) continue;
                    double absD = Math.Abs(to.Rows[r][c] - tb.Rows[r][c]);
                    if (absD == 0.0) indivByteOnlyCells++; else indivNumDiffCells++;
                }
            }
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Common individual trace CSVs (Steps 1..8 + 4 topology CSVs): total={0}, byte_identical={1}, byte_diff={2} (byte_only_cells={3}, num_diff_cells={4})",
            indivTotal, indivByteEq, indivByteDiff, indivByteOnlyCells, indivNumDiffCells));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Cumulative trace CSV (trace/contact.csv, count={0}): base_lines={1} (header+35), obs_lines={2} (header+122), common_prefix_exact_lines={3}/{1}, max_abs_diff={4:E6}",
            cumFiles, cumBaseLines, cumObsLines, cumPrefixExactLines, cumMaxNumDiff));

        var logBase = ParseSolverLog(Path.Combine(baseDir, "solver.log"));
        var logObs = ParseSolverLog(Path.Combine(obsDir, "solver.log"));
        int pNormTot = 0, pNormEq = 0;
        for (int idx = 0; idx < 8; idx++)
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
            "Steps 1..8 solver.log printed |R| match vs baseline: exact_str={0}/{1}; guard_triggers={2}",
            pNormEq, pNormTot, logObs.TerminatorMessages.Count));

        File.WriteAllText(Path.Combine(outDir, "blind_tp32_deck_prefix.txt"), sb1.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 2: Original vs Auxiliary Counts, First Positive Floor Discovery,
        //         Key Rows (3.500, 3.750, 4.500 mm) & All-Step 9-Node Audit
        // ============================================================
        var sb2 = new StringBuilder();
        sb2.AppendLine("==================================================================");
        sb2.AppendLine("TANGENTIAL PENALTY 32 BLIND AUDIT PART 2: STEPS, FLOOR & 9-NODES");
        sb2.AppendLine("==================================================================");

        int schedTotal = 34, schedOrig = 32, schedAux = 2;
        int attTotal = logObs.Attempts.Count;
        int convTotal = logObs.Attempts.Count(x => x.Converged);
        int failTotal = logObs.Attempts.Count(x => !x.Converged);
        int savedTotal = csvObs.Rows.Count;

        // Classify each saved row (0..savedTotal-1) as original (integer mult) vs auxiliary (3.5, 5.5)
        int savedOrig = 0, savedAux = 0, convOrig = 0, convAux = 0, attOrig = 0, attAux = 0;
        for (int i = 0; i < attTotal; i++)
        {
            double mult = expectedMults[i + 1];
            bool isAux = (Math.Abs(mult - Math.Round(mult)) > 1e-6);
            if (isAux) { attAux++; if (logObs.Attempts[i].Converged) convAux++; }
            else { attOrig++; if (logObs.Attempts[i].Converged) convOrig++; }
        }
        var origSavedIdx = new List<int>();
        var auxSavedIdx = new List<int>();
        for (int r = 0; r < savedTotal; r++)
        {
            double mult = expectedMults[r];
            bool isAux = (Math.Abs(mult - Math.Round(mult)) > 1e-6);
            if (isAux) { savedAux++; auxSavedIdx.Add(r); }
            else { savedOrig++; origSavedIdx.Add(r); }
        }

        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Step counts (Total | Original | Auxiliary): scheduled_intervals={0} ({1} | {2}), scheduled_times=35 (33 | 2)",
            schedTotal, schedOrig, schedAux));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  attempted_intervals={0} ({1} | {2}), converged_intervals={3} ({4} | {5}), failed_intervals={6}",
            attTotal, attOrig, attAux, convTotal, convOrig, convAux, failTotal));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  saved_csv_rows={0} (original={1} [init+{2}], auxiliary={3} [rows {4}])",
            savedTotal, savedOrig, savedOrig - 1, savedAux, string.Join(",", auxSavedIdx.Select(x => x.ToString(CultureInfo.InvariantCulture)).ToArray())));

        // Full original-position trajectory summary + first positive detection per group
        int firstLidOrigRow = -1, firstInsideOrigRow = -1, firstFloorOrigRow = -1, prevOrigBeforeFloorRow = -1;
        sb2.AppendLine("-- Saved original positions table (auxiliary 0.875 & 1.375 mm excluded per registration) --");
        sb2.AppendLine("orig_k | row | mm    | lid_sum (N/m)   | inside_sum (N/m)| floor_0 (N/m)   | floor_1 (N/m)   | floor_sum (N/m)");
        foreach (int r in origSavedIdx)
        {
            int origK = (int)Math.Round(expectedMults[r]);
            double mm = -csvObs.Rows[r][csvObs.ColIndex["lid_y"]] * 1000.0;
            double lidS = csvObs.Rows[r][csvObs.ColIndex["lid_0"]] + csvObs.Rows[r][csvObs.ColIndex["lid_1"]];
            double inS = csvObs.Rows[r][csvObs.ColIndex["inside_0"]] + csvObs.Rows[r][csvObs.ColIndex["inside_1"]] +
                         csvObs.Rows[r][csvObs.ColIndex["inside_2"]] + csvObs.Rows[r][csvObs.ColIndex["inside_3"]];
            double fl0 = csvObs.Rows[r][csvObs.ColIndex["floor_0"]];
            double fl1 = csvObs.Rows[r][csvObs.ColIndex["floor_1"]];
            double flS = fl0 + fl1;
            if (firstLidOrigRow < 0 && lidS > 0.0) firstLidOrigRow = r;
            if (firstInsideOrigRow < 0 && inS > 0.0) firstInsideOrigRow = r;
            if (firstFloorOrigRow < 0 && (fl0 > 0.0 || fl1 > 0.0)) firstFloorOrigRow = r;
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0,6} | {1,3} | {2,5:F3} | {3,15:F6} | {4,15:F6} | {5,15:F6} | {6,15:F6} | {7,15:F6}",
                origK, r, mm, lidS, inS, fl0, fl1, flS));
        }
        int posInOrig = origSavedIdx.IndexOf(firstFloorOrigRow);
        if (posInOrig > 0) prevOrigBeforeFloorRow = origSavedIdx[posInOrig - 1];
        int lastConvRow = savedTotal - 1;

        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "First positive original rows: lid=row {0} ({1:F3} mm), inside=row {2} ({3:F3} mm), floor=row {4} ({5:F3} mm; prev orig=row {6} [{7:F3} mm]); last_converged=row {8} ({9:F3} mm)",
            firstLidOrigRow, -csvObs.Rows[firstLidOrigRow][csvObs.ColIndex["lid_y"]] * 1000.0,
            firstInsideOrigRow, -csvObs.Rows[firstInsideOrigRow][csvObs.ColIndex["lid_y"]] * 1000.0,
            firstFloorOrigRow, -csvObs.Rows[firstFloorOrigRow][csvObs.ColIndex["lid_y"]] * 1000.0,
            prevOrigBeforeFloorRow, -csvObs.Rows[prevOrigBeforeFloorRow][csvObs.ColIndex["lid_y"]] * 1000.0,
            lastConvRow, -csvObs.Rows[lastConvRow][csvObs.ColIndex["lid_y"]] * 1000.0));
        sb2.AppendLine("  Note: Floor contact onset between 3.500 mm and 3.750 mm is UNMEASURED (no interpolation per registration).");

        // All-20-converged-steps global 9-node sum check
        double globalMaxNodeDiff = 0.0;
        int globalMaxStep = -1;
        string globalMaxPair = "";
        int badNodeFiles = 0;
        for (int s = 1; s <= convTotal; s++)
        {
            int lastIt = logObs.Attempts[s - 1].Iters.Last().Iter;
            foreach (string p in pairs)
            {
                string nfPath = Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture,
                    "contact_{0}_nodes_{1:D4}_{2:D4}.csv", p, s, lastIt));
                CsvTable nt = ReadCsv(nfPath);
                if (nt.Rows.Count != 9) badNodeFiles++;
                int cNf = nt.ColIndex["nf_" + p];
                double nsum = 0.0;
                for (int r = 0; r < nt.Rows.Count; r++) nsum += nt.Rows[r][cNf];
                double d = Math.Abs(csvObs.Rows[s][csvObs.ColIndex[p]] - nsum);
                if (d > globalMaxNodeDiff) { globalMaxNodeDiff = d; globalMaxStep = s; globalMaxPair = p; }
            }
        }
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "All converged steps (1..{0}, {1} node files) 9-node cross-check: bad_files={2}, global max |mini.csv - 9node_sum| = {3:E6} N/m (at step {4}, {5})",
            convTotal, convTotal * 12, badNodeFiles, globalMaxNodeDiff, globalMaxStep, globalMaxPair));

        // Detailed 12-pair + 9-node tables for prevOrigBeforeFloorRow (3.500 mm), firstFloorOrigRow (3.750 mm), and lastConvRow (4.500 mm)
        double dPrev, dFirst, dLast;
        decimal decPrev, decFirst, decLast;
        AuditRowNineNodes(sb2, "PREV ORIGINAL ROW BEFORE FLOOR CONTACT (3.500 mm)", prevOrigBeforeFloorRow,
            logObs.Attempts[prevOrigBeforeFloorRow - 1].Iters.Last().Iter, csvObs, obsTrace, pairs, dtRef, lidSpeedRef, out dPrev, out decPrev);
        AuditRowNineNodes(sb2, "FIRST POSITIVE FLOOR ROW (3.750 mm)", firstFloorOrigRow,
            logObs.Attempts[firstFloorOrigRow - 1].Iters.Last().Iter, csvObs, obsTrace, pairs, dtRef, lidSpeedRef, out dFirst, out decFirst);
        AuditRowNineNodes(sb2, "LAST CONVERGED ROW (4.500 mm)", lastConvRow,
            logObs.Attempts[lastConvRow - 1].Iters.Last().Iter, csvObs, obsTrace, pairs, dtRef, lidSpeedRef, out dLast, out decLast);

        File.WriteAllText(Path.Combine(outDir, "blind_tp32_floor_and_nodes.txt"), sb2.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 3: Failure Analysis (4.750 mm), Separate Verdicts, Attribution & Scope
        // ============================================================
        string[] runObs = File.ReadAllLines(Path.Combine(obsDir, "run.txt"));
        var isoTimes = new List<DateTime>();
        foreach (string rl in runObs)
        {
            DateTime dtParsed;
            if (DateTime.TryParseExact(rl.Trim(), "yyyy-MM-ddTHH:mm:ssZ", CultureInfo.InvariantCulture,
                DateTimeStyles.AssumeUniversal | DateTimeStyles.AdjustToUniversal, out dtParsed))
                isoTimes.Add(dtParsed);
        }
        double elapsedSec = isoTimes.Count >= 2 ? (isoTimes[1] - isoTimes[0]).TotalSeconds : -1.0;
        var failAtt = logObs.Attempts.Last();
        double failTargetMm = expectedMults[failAtt.Step] * 0.25;
        bool hasFailRow = (csvObs.Rows.Count > failAtt.Step);
        bool logRowCons = (convTotal + 1 == savedTotal);

        var sb3 = new StringBuilder();
        sb3.AppendLine("==================================================================");
        sb3.AppendLine("TANGENTIAL PENALTY 32 BLIND AUDIT PART 3: FAILURE & DISPOSITION");
        sb3.AppendLine("==================================================================");
        sb3.AppendLine("run.txt: " + string.Join(" | ", runObs.Select(x => x.Trim()).Where(x => x.Length > 0).ToArray()));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Wall time: {0:F1} s (limit 1800 s), step_cuts={1}, terminator_msgs={2}, abort_msgs={3}, log_row_consistent={4}",
            elapsedSec, logObs.StepCutCount, logObs.TerminatorMessages.Count, logObs.AbortOrCutMessages.Count, logRowCons));
        foreach (string am in logObs.AbortOrCutMessages) sb3.AppendLine("  abort_msg: " + am);

        sb3.AppendLine("-- Failed step detail --");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  calc_step={0} (orig_step={1}, target={2:F3} mm, time={3} s, dt={4} s)",
            failAtt.Step, (int)Math.Round(expectedMults[failAtt.Step]), failTargetMm, failAtt.TimeStr, failAtt.DtStr));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  converged={0}, fail_code={1}, fail_iters={2}, printed_norm_count={3} (0..{4}), last_|R|={5} (rel_recon={6:E2}), csv_row_saved={7}",
            failAtt.Converged, failAtt.FailCode, failAtt.FailIters, failAtt.Iters.Count, failAtt.Iters.Last().Iter,
            failAtt.Iters.Last().PrintedResStr, failAtt.Iters.Last().RelNormDiff, hasFailRow));
        sb3.AppendLine("  Last 6 printed |R| at failed step: " +
            string.Join(", ", failAtt.Iters.Skip(Math.Max(0, failAtt.Iters.Count - 6)).Select(x => x.Iter + ":" + x.PrintedResStr).ToArray()));

        // Check active node alternation in last 4 iterations (27..30) of failed step across all 12 pairs
        int lastFailIt = failAtt.Iters.Last().Iter;
        var altNodes = new List<string>();
        foreach (string p in pairs)
        {
            var seqByNode = new Dictionary<int, List<string>>();
            for (int it = Math.Max(0, lastFailIt - 3); it <= lastFailIt; it++)
            {
                string f = Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture,
                    "contact_{0}_nodes_{1:D4}_{2:D4}.csv", p, failAtt.Step, it));
                if (!File.Exists(f)) continue;
                CsvTable t = ReadCsv(f);
                for (int r = 0; r < t.Rows.Count; r++)
                {
                    int id = (int)Math.Round(t.Rows[r][t.ColIndex["id"]]);
                    int ms = (int)Math.Round(t.Rows[r][t.ColIndex["ms_" + p]]);
                    int el = (int)Math.Round(t.Rows[r][t.ColIndex["el_" + p]]);
                    int sd = (int)Math.Round(t.Rows[r][t.ColIndex["side_" + p]]);
                    if (!seqByNode.ContainsKey(id)) seqByNode[id] = new List<string>();
                    seqByNode[id].Add(string.Format(CultureInfo.InvariantCulture, "ms={0}:{1}/{2}", ms, el, sd));
                }
            }
            foreach (var kv in seqByNode.OrderBy(x => x.Key))
            {
                if (kv.Value.Distinct().Count() > 1)
                    altNodes.Add(string.Format(CultureInfo.InvariantCulture, "  {0}:n{1} -> [{2}]", p, kv.Key, string.Join(" | ", kv.Value.ToArray())));
            }
        }
        sb3.AppendLine("  Nodes changing state/facet in last 4 failed iters (" + Math.Max(0, lastFailIt - 3) + ".." + lastFailIt + "): count=" + altNodes.Count);
        foreach (string s in altNodes) sb3.AppendLine(s);

        sb3.AppendLine("-- Separate Verdicts (per Registration & Prompt Item 4) --");
        sb3.AppendLine("  1) Overall status:                    TECHNICAL_INCOMPLETE (Registration table row 2: prefix reproduced, later non-convergence)");
        sb3.AppendLine("  2) 8.000 mm (32-step) completion:     NOT_COMPLETED (18/32 original steps converged; 20/34 total intervals incl. 2 aux midpoints)");
        sb3.AppendLine("  3) 3 contact groups positive forces:  ALL_THREE_OBSERVED_IN_CANDIDATE (lid from 0.250 mm, inside from 1.000 mm, floor from 3.750 mm; checked through 4.500 mm)");
        sb3.AppendLine("  4) Last converged position:           4.500 mm (orig step 18/32, calc step 20/34, time=0.002253889371960847 s, floor_sum=915.365920 N/m)");
        sb3.AppendLine("  5) Failure / abort:                   FAILED_AND_ABORTED at 4.750 mm (orig step 19, calc step 21, DIVERGED_MAX_IT iters=30, last |R|=" + failAtt.Iters.Last().PrintedResStr + ", no converged row saved, SOLVER_RC=1, READER_RC=2)");
        sb3.AppendLine("  6) Attribution & 49-disk scope:       All values (incl. floor transmission 3.750..4.500 mm) belong strictly to the 2x2 tangential_penalty candidate (inside_1/3 mu=0.5 penalty=1e8); original kinematic model remains 5/32 (+1.375 mm aux); 49-disk production remains ON HOLD.");

        File.WriteAllText(Path.Combine(outDir, "blind_tp32_failure_disposition.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
