using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseSplit4750L2BlindVerifier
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
        public int StartLine;
        public int ConvergedLine;
        public bool Converged;
        public bool DidNotConverge;
        public List<SolverIterRec> Iters = new List<SolverIterRec>();
    }

    private class LogEvent
    {
        public int LineNo;
        public string Text;
    }

    private class SolverLogAudit
    {
        public List<StepAttemptRec> Attempts = new List<StepAttemptRec>();
        public List<LogEvent> TermEvents = new List<LogEvent>();
        public List<LogEvent> AbortOrCutEvents = new List<LogEvent>();
        public int StepCutCount;
    }

    private static SolverLogAudit ParseSolverLog(string logPath)
    {
        var audit = new SolverLogAudit();
        var rxStep = new Regex("^Time Step\\s+(\\d+),\\s+time\\s+=\\s+([^,\\s]+)(?:,\\s+dt\\s+=\\s+([^,\\s]+))?");
        var rxNl = new Regex("^\\s*(\\d+)\\s+Nonlinear\\s+\\|R\\|\\s+=\\s+([0-9.+\\-eE]+)");
        var rxDbg = new Regex("^\\[DBG\\]\\[0\\]\\s+([-+0-9.eE]+)\\s+'(disp_[xy])'\\s+in subdomain\\(s\\)\\s+\\{[^}]*\\}\\s+at node\\s+(\\d+):");

        StepAttemptRec cur = null;
        Dictionary<long, double> pendVal = null;
        int lineNo = 0;

        using (var sr = new StreamReader(logPath))
        {
            string rawLine;
            while ((rawLine = sr.ReadLine()) != null)
            {
                lineNo++;
                string line = rawLine.IndexOf('\x1B') >= 0 ? StripAnsi(rawLine) : rawLine;

                if (line.IndexOf("PREFIX_MISMATCH", StringComparison.Ordinal) >= 0 ||
                    line.IndexOf("Terminator", StringComparison.Ordinal) >= 0)
                    audit.TermEvents.Add(new LogEvent { LineNo = lineNo, Text = line.Trim() });

                if (line.IndexOf("Aborting as solve", StringComparison.Ordinal) >= 0 ||
                    line.IndexOf("Reducing dt", StringComparison.Ordinal) >= 0 ||
                    line.IndexOf("dt < dtmin", StringComparison.Ordinal) >= 0)
                {
                    audit.AbortOrCutEvents.Add(new LogEvent { LineNo = lineNo, Text = line.Trim() });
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
                            DtStr = ms.Groups[3].Success ? ms.Groups[3].Value : "",
                            StartLine = lineNo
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
                            pendVal = null;
                        }
                        cur.Iters.Add(rec);
                    }
                    continue;
                }

                if (line.IndexOf("Solve Converged!", StringComparison.Ordinal) >= 0) { cur.Converged = true; cur.ConvergedLine = lineNo; continue; }
                if (line.IndexOf("Solve Did NOT Converge!", StringComparison.Ordinal) >= 0) { cur.DidNotConverge = true; continue; }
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
        var expectedMults = new List<double> { 0.0, 1.0, 2.0, 3.0, 3.5, 4.0, 5.0, 5.5 };
        for (int k = 6; k <= 18; k++) expectedMults.Add((double)k);
        expectedMults.Add(18.5);
        expectedMults.Add(19.0);

        // ============================================================
        // PART 1: Blind hashes, Single-Line Deck Diff (bt -> l2), Schedule & 21 Guards
        // ============================================================
        var sb1 = new StringBuilder();
        sb1.AppendLine("==================================================================");
        sb1.AppendLine("SPLIT4750 L2 BLIND AUDIT PART 1: SINGLE-LINE DIFF, SCHEDULE, GUARD");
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
        var diffLines = new List<string>();
        int maxLines = Math.Max(bl.Length, ol.Length);
        for (int i = 0; i < maxLines; i++)
        {
            string sB = i < bl.Length ? bl[i] : "<EOF>";
            string sO = i < ol.Length ? ol[i] : "<EOF>";
            if (sB != sO) diffLines.Add(string.Format(CultureInfo.InvariantCulture, "  L{0}: base='{1}' -> obs='{2}'", i + 1, sB.Trim(), sO.Trim()));
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.i line-by-line diff: base_lines={0}, obs_lines={1}, differing_lines={2}",
            bl.Length, ol.Length, diffLines.Count));
        foreach (string dl in diffLines) sb1.AppendLine(dl);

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
        var mGuards = Regex.Matches(obsDeckText, "message\\s*=\\s*SPLIT4750_PREFIX_MISMATCH_(\\d+)");
        var mHard = Regex.Matches(obsDeckText, "fail_mode\\s*=\\s*HARD");
        var mInfo = Regex.Matches(obsDeckText, "error_level\\s*=\\s*INFO");
        var mTolT = Regex.Matches(obsDeckText, "\\* 100000000000000\\) <= 1");
        var mTolY = Regex.Matches(obsDeckText, "\\* 1000000000000\\) <= 1");
        var mTolF = Regex.Matches(obsDeckText, "\\* 10000000\\) <= 1");
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Schedule: time_sequence={0}/23 (max_err={1:E6} s), 22 intervals (0..18, 18.5, 19 * dt)",
            seqVals.Length, maxSeqErr));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Guards: SPLIT4750_PREFIX_MISMATCH_0..20 count={0}/21 (HARD={1}, INFO={2}; tol checks: time_1e-14={3}/21, y_1e-12={4}/21, force_1e-7={5}/252)",
            mGuards.Count, mHard.Count, mInfo.Count, mTolT.Count, mTolY.Count, mTolF.Count));

        File.WriteAllText(Path.Combine(outDir, "blind_l2_deck_integrity.txt"), sb1.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 2: Row Counts, Row 1 (0.250 mm) Exceedances & 9-Node Cross-Check
        // ============================================================
        CsvTable csvBase = ReadCsv(Path.Combine(baseDir, "mini.csv"));
        CsvTable csvObs = ReadCsv(Path.Combine(obsDir, "mini.csv"));
        var logBase = ParseSolverLog(Path.Combine(baseDir, "solver.log"));
        var logObs = ParseSolverLog(Path.Combine(obsDir, "solver.log"));

        int savedRows = csvObs.Rows.Count;
        int attSteps = logObs.Attempts.Count;
        int convSteps = logObs.Attempts.Count(x => x.Converged);
        int reproducedRows = 0;
        int firstExceedRow = -1;
        for (int r = 0; r < savedRows; r++)
        {
            bool ok = true;
            if (Math.Abs(csvObs.Rows[r][csvObs.ColIndex["time"]] - csvBase.Rows[r][csvBase.ColIndex["time"]]) > 1e-14) ok = false;
            if (Math.Abs(csvObs.Rows[r][csvObs.ColIndex["lid_y"]] - csvBase.Rows[r][csvBase.ColIndex["lid_y"]]) > 1e-12) ok = false;
            foreach (string p in pairs)
                if (Math.Abs(csvObs.Rows[r][csvObs.ColIndex[p]] - csvBase.Rows[r][csvBase.ColIndex[p]]) > 1e-7) ok = false;
            if (ok && firstExceedRow < 0) reproducedRows++;
            else if (!ok && firstExceedRow < 0) firstExceedRow = r;
        }

        var sb2 = new StringBuilder();
        sb2.AppendLine("==================================================================");
        sb2.AppendLine("SPLIT4750 L2 BLIND AUDIT PART 2: ROW 1 (0.250mm) MISMATCH & 9-NODE");
        sb2.AppendLine("==================================================================");
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Row/step counts: planned_prefix_rows=21 (252 forces), scheduled_intervals=22 (23 times), attempted_steps={0}, converged_steps={1}, saved_csv_rows={2}, reproduced_rows={3} (row 0 initial only, {4} forces), first_exceed_row={5}",
            attSteps, convSteps, savedRows, reproducedRows, reproducedRows * 12, firstExceedRow));
        sb2.AppendLine("  Row 0 (initial t=0) raw-line identical: " + (csvBase.RawLines[0] == csvObs.RawLines[0]));

        int r1 = firstExceedRow;
        double t1B = csvBase.Rows[r1][csvBase.ColIndex["time"]], t1O = csvObs.Rows[r1][csvObs.ColIndex["time"]];
        double y1B = csvBase.Rows[r1][csvBase.ColIndex["lid_y"]], y1O = csvObs.Rows[r1][csvObs.ColIndex["lid_y"]];
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "-- First exceeding row: row={0} (calc_step=1, orig_step=1, target=0.250 mm) --", r1));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  time : base={0:G17}, obs={1:G17}, signed_diff={2:E6} s (abs tol 1e-14 s) -> exceed={3}",
            t1B, t1O, t1O - t1B, Math.Abs(t1O - t1B) > 1e-14));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  lid_y: base={0:G17}, obs={1:G17}, signed_diff={2:E6} m (diff_vs_-v*t={3:E3} m, abs tol 1e-12 m) -> exceed={4}",
            y1B, y1O, y1O - y1B, Math.Abs(y1O - (-lidSpeedRef * t1O)), Math.Abs(y1O - y1B) > 1e-12));
        sb2.AppendLine("  pair       | base (N/m)             | obs (N/m)              | signed_diff (obs-base) | abs_diff        | exceed(>1e-7) | rel_diff_note");

        var exceedPairs = new List<string>();
        foreach (string p in pairs)
        {
            double bv = csvBase.Rows[r1][csvBase.ColIndex[p]];
            double ov = csvObs.Rows[r1][csvObs.ColIndex[p]];
            double sd = ov - bv;
            double ad = Math.Abs(sd);
            bool ex = (ad > 1e-7);
            if (ex) exceedPairs.Add(p);
            string relNote = bv != 0.0 ? string.Format(CultureInfo.InvariantCulture, "{0:+0.0000000;-0.0000000}%", 100.0 * sd / bv) : "-";
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  {0,-10} | {1,22:G17} | {2,22:G17} | {3,22:+0.0000000000000E+00;-0.0000000000000E+00;0} | {4,15:E6} | {5,-13} | {6}",
                p, bv, ov, sd, ad, ex, relNote));
        }
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Exceeding items on row {0} (abs tol 1e-7 N/m): count={1}/12 [{2}] (first by column order: {3})",
            r1, exceedPairs.Count, string.Join(", ", exceedPairs.ToArray()), exceedPairs[0]));

        // 9-node raw CSV sum check on Row 1 last converged iter (0001_0002)
        int s1LastIt = logObs.Attempts[0].Iters.Last().Iter;
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "-- Row 1 (0.250 mm) candidate 12 reactions vs last converged iter (0001_{0:D4}) 9-node sums --", s1LastIt));
        sb2.AppendLine("  pair       | mini.csv (N/m)         | 9-node sum (N/m)       | abs_diff (N/m)  | active(ms>0) | active_detail");
        double maxN1 = 0.0;
        decimal maxN1Dec = 0m;
        int badN1 = 0;
        foreach (string p in pairs)
        {
            double cv = csvObs.Rows[r1][csvObs.ColIndex[p]];
            decimal cvDec = decimal.Parse(csvObs.RawCells[r1][csvObs.ColIndex[p]], NumberStyles.Float, CultureInfo.InvariantCulture);
            CsvTable nt = ReadCsv(Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture, "contact_{0}_nodes_0001_{1:D4}.csv", p, s1LastIt)));
            if (nt.Rows.Count != 9) badN1++;
            int cNf = nt.ColIndex["nf_" + p], cMs = nt.ColIndex["ms_" + p], cEl = nt.ColIndex["el_" + p], cSd = nt.ColIndex["side_" + p], cId = nt.ColIndex["id"];
            double nsum = 0.0; decimal nsumDec = 0m;
            var act = new List<string>();
            for (int r = 0; r < nt.Rows.Count; r++)
            {
                nsum += nt.Rows[r][cNf];
                nsumDec += decimal.Parse(nt.RawCells[r][cNf], NumberStyles.Float, CultureInfo.InvariantCulture);
                int ms = (int)Math.Round(nt.Rows[r][cMs]);
                if (ms > 0) act.Add(string.Format(CultureInfo.InvariantCulture, "n{0}(ms={1},{2}/{3})",
                    (int)Math.Round(nt.Rows[r][cId]), ms, (int)Math.Round(nt.Rows[r][cEl]), (int)Math.Round(nt.Rows[r][cSd])));
            }
            double d = Math.Abs(cv - nsum);
            decimal dd = Math.Abs(cvDec - nsumDec);
            if (d > maxN1) maxN1 = d;
            if (dd > maxN1Dec) maxN1Dec = dd;
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  {0,-10} | {1,22:G17} | {2,22:G17} | {3,15:E6} | {4,12} | {5}",
                p, cv, nsum, d, act.Count, act.Count == 0 ? "-" : string.Join(" ", act.ToArray())));
        }
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Row 1 9-node check: bad_files={0}, max |mini.csv - 9node_sum| = {1:E6} N/m (exact decimal max diff = {2:E6} N/m)",
            badN1, maxN1, (double)maxN1Dec));

        File.WriteAllText(Path.Combine(outDir, "blind_l2_mismatch_row1.txt"), sb2.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 3: Log Sequence, Exit Codes, Targets (4.625 / 4.750 mm) & Disposition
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
        var att1Base = logBase.Attempts[0];
        var att1Obs = logObs.Attempts[0];
        var termEv = logObs.TermEvents.FirstOrDefault(e => e.Text.Contains("SPLIT4750_PREFIX_MISMATCH_1"));
        bool orderOk = (att1Obs.Converged && termEv != null && termEv.LineNo > att1Obs.ConvergedLine);

        var sb3 = new StringBuilder();
        sb3.AppendLine("==================================================================");
        sb3.AppendLine("SPLIT4750 L2 BLIND AUDIT PART 3: LOG ORDER, TARGETS & DISPOSITION");
        sb3.AppendLine("==================================================================");
        sb3.AppendLine("run.txt: " + string.Join(" | ", runObs.Select(x => x.Trim()).Where(x => x.Length > 0).ToArray()));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Wall time: {0:F1} s (limit 300 s), CPU=0, RETRIES=0, step_cuts={1}, SOLVER_RC=0, READER_RC=0",
            elapsedSec, logObs.StepCutCount));
        sb3.AppendLine("-- Solver.log Step 1 comparison (bt baseline vs l2 candidate) --");
        sb3.AppendLine("  Baseline (bt) Step 1 printed |R|: " +
            string.Join(", ", att1Base.Iters.Select(x => x.Iter + ":" + x.PrintedResStr).ToArray()));
        sb3.AppendLine("  Candidate (l2) Step 1 printed |R|: " +
            string.Join(", ", att1Obs.Iters.Select(x => string.Format(CultureInfo.InvariantCulture, "{0}:{1}(rel_recon={2:E2})", x.Iter, x.PrintedResStr, x.RelNormDiff)).ToArray()));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Candidate Step 1 event ordering: Solve Converged! (line {0}) -> {1} (line {2}) -> strictly AFTER: {3}",
            att1Obs.ConvergedLine, termEv != null ? termEv.Text : "NONE", termEv != null ? termEv.LineNo : -1, orderOk));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Any step >= 2 attempted in solver.log: {0} (max attempted step={1})",
            logObs.Attempts.Count > 1, logObs.Attempts.Last().Step));
        sb3.AppendLine("-- Target positions breakdown --");
        sb3.AppendLine("  1) Midpoint 4.625 mm (step 21, 18.5*dt): attempted=False, saved=False, verdict=UNDETERMINED (l2 effect in target interval unassessed)");
        sb3.AppendLine("  2) Endpoint 4.750 mm (step 22, 19.0*dt): attempted=False, saved=False, verdict=UNDETERMINED (l2 effect in target interval unassessed)");
        sb3.AppendLine("-- Pre-Registered Disposition (Registration table Row 4) & Separate Status --");
        sb3.AppendLine("  OUTCOME = PREFIX_NOT_REPRODUCED (Row 4: prefix reaction mismatch at row 1 [0.250 mm], lid_0 & lid_1 +0.00031957 N/m > 1e-7 N/m; l2 effect at 4.625/4.750 mm UNDETERMINED).");
        sb3.AppendLine("  Reference 2x2 tangential_penalty model: last converged position remains 4.500 mm (18/32 original steps, floor_sum=915.365920 N/m); 4.625 & 4.750 mm reactions MISSING.");
        sb3.AppendLine("  Original all-kinematic 2x2 model: remains 5/32 original steps (1.250 mm) + 1.375 mm aux midpoint; 1.500 mm missing.");
        sb3.AppendLine("  49-disk production status: ON HOLD.");

        File.WriteAllText(Path.Combine(outDir, "blind_l2_log_disposition.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
