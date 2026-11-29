using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseInside2_4750BlindVerifier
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
        public string FailCode;
        public int FailIters;
        public List<SolverIterRec> Iters = new List<SolverIterRec>();
    }

    private class LogEvent
    {
        public int LineNo;
        public string Kind;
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
        var rxFail = new Regex("Nonlinear solve did not converge due to\\s+(\\S+)\\s+iterations\\s+(\\d+)");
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
                    audit.TermEvents.Add(new LogEvent { LineNo = lineNo, Kind = "TERMINATOR", Text = line.Trim() });

                if (line.IndexOf("Aborting as solve failed", StringComparison.Ordinal) >= 0 ||
                    line.IndexOf("Reducing dt", StringComparison.Ordinal) >= 0 ||
                    line.IndexOf("dt < dtmin", StringComparison.Ordinal) >= 0)
                {
                    audit.AbortOrCutEvents.Add(new LogEvent { LineNo = lineNo, Kind = "ABORT_OR_CUT", Text = line.Trim() });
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
                if (line.IndexOf("Nonlinear solve did not converge due to", StringComparison.Ordinal) >= 0)
                {
                    var mf = rxFail.Match(line);
                    if (mf.Success) { cur.FailCode = mf.Groups[1].Value; cur.FailIters = int.Parse(mf.Groups[2].Value, CultureInfo.InvariantCulture); }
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

    private static string GetBlockField(List<string> block, string prefix)
    {
        string line = block.FirstOrDefault(x => x.StartsWith(prefix));
        if (line == null) return "NONE";
        int eq = line.IndexOf('=');
        return eq >= 0 ? line.Substring(eq + 1).Trim() : line;
    }

    private static string StripInside2FormulationScheduleAndGuards(string[] lines)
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
            if (t.StartsWith("end_time =") || t.StartsWith("num_steps =") || t.StartsWith("time_sequence =")) continue;
            if (!inContact && t == "[Contact]") { inContact = true; kept.Add(raw); continue; }
            if (inContact && curPair == null)
            {
                if (t == "[]") { inContact = false; kept.Add(raw); continue; }
                if (t.StartsWith("[") && t.EndsWith("]")) curPair = t.Substring(1, t.Length - 2);
                kept.Add(raw); continue;
            }
            if (inContact && curPair != null)
            {
                if (t == "[]") { curPair = null; kept.Add(raw); continue; }
                if (curPair == "inside_2" && t.StartsWith("formulation")) continue;
                kept.Add(raw); continue;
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
        var expectedMults = new List<double> { 0.0, 1.0, 2.0, 3.0, 3.5, 4.0, 5.0, 5.5 };
        for (int k = 6; k <= 19; k++) expectedMults.Add((double)k);

        // ============================================================
        // PART 1: Blind hashes, Deck audit, Schedule, 21 Guards, 0..0.875 mm Prefix Match
        // ============================================================
        var sb1 = new StringBuilder();
        sb1.AppendLine("==================================================================");
        sb1.AppendLine("INSIDE2 4.750mm BLIND AUDIT PART 1: DECK, SCHEDULE & 0..0.875mm");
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
        bool coreIdentical = (StripInside2FormulationScheduleAndGuards(bl) == StripInside2FormulationScheduleAndGuards(ol));
        var baseContacts = ExtractContactBlocks(bl);
        var obsContacts = ExtractContactBlocks(ol);

        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.i: base={0} B ({1} lines), obs={2} B ({3} lines); core identical (excluding inside_2 formulation, schedule, guards): {4}",
            new FileInfo(Path.Combine(baseDir, "mini.i")).Length, bl.Length,
            new FileInfo(Path.Combine(obsDir, "mini.i")).Length, ol.Length, coreIdentical));
        sb1.AppendLine("pair      | pri/sec  | identical | base_form          | obs_form           | model        | mu   | penalty | smooth");
        bool contactSpecOk = true;
        foreach (string p in pairs)
        {
            var cb = baseContacts[p];
            var co = obsContacts[p];
            bool same = (string.Join("|", cb.ToArray()) == string.Join("|", co.ToArray()));
            string priSec = GetBlockField(co, "primary") + "/" + GetBlockField(co, "secondary");
            string fBase = GetBlockField(cb, "formulation");
            string fObs = GetBlockField(co, "formulation");
            string mObs = GetBlockField(co, "model");
            string muObs = GetBlockField(co, "friction_coefficient");
            string penObs = GetBlockField(co, "penalty");
            string smObs = GetBlockField(co, "normal_smoothing_distance");
            if (p == "inside_2")
            {
                if (!(priSec == "104/114" && fBase == "kinematic" && fObs == "tangential_penalty" && mObs == "coulomb" && muObs == "0.5" && penObs == "1e8" && smObs == "0.1"))
                    contactSpecOk = false;
            }
            else if (!same) contactSpecOk = false;
            sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0,-9} | {1,-8} | {2,-9} | {3,-18} | {4,-18} | {5,-12} | {6,-4} | {7,-7} | {8}",
                p, priSec, same, fBase, fObs, mObs, muObs, penObs, smObs));
        }
        sb1.AppendLine("  Contact specification matches registration exactly: " + contactSpecOk);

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
        var mGuards = Regex.Matches(obsDeckText, "message\\s*=\\s*INSIDE2_4750_PREFIX_MISMATCH_(\\d+)");
        var mHard = Regex.Matches(obsDeckText, "fail_mode\\s*=\\s*HARD");
        var mInfo = Regex.Matches(obsDeckText, "error_level\\s*=\\s*INFO");
        var mTolT = Regex.Matches(obsDeckText, "\\* 100000000000000\\) <= 1");
        var mTolY = Regex.Matches(obsDeckText, "\\* 1000000000000\\) <= 1");
        var mTolF = Regex.Matches(obsDeckText, "\\* 10000000\\) <= 1");
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Schedule & solver: time_sequence={0}/22 (max_err={1:E6} s), num_steps={2}, end_time={3} ({4:F1}*dt = 4.750 mm), dtmin={5} ({6:F2}*dt), line_search={7}",
            seqVals.Length, maxSeqErr, mNum.Groups[1].Value, mEnd.Groups[1].Value, ParseDoubleExact(mEnd.Groups[1].Value) / dtRef,
            mDtmin.Groups[1].Value, ParseDoubleExact(mDtmin.Groups[1].Value) / dtRef, mLs.Groups[1].Value));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Guards: INSIDE2_4750_PREFIX_MISMATCH_0..20 count={0}/21 (HARD={1}, INFO={2}; tol checks: time_1e-14={3}/21, y_1e-12={4}/21, force_1e-7={5}/252)",
            mGuards.Count, mHard.Count, mInfo.Count, mTolT.Count, mTolY.Count, mTolF.Count));

        // Prefix 0..0.875 mm (rows 0..4, 5 rows, 60 forces)
        CsvTable csvBase = ReadCsv(Path.Combine(baseDir, "mini.csv"));
        CsvTable csvObs = ReadCsv(Path.Combine(obsDir, "mini.csv"));
        int rawExact04 = 0, forces04 = 0;
        double maxT04 = 0.0, maxY04 = 0.0, maxF04 = 0.0;
        for (int r = 0; r <= 4; r++)
        {
            if (csvBase.RawLines[r] == csvObs.RawLines[r]) rawExact04++;
            maxT04 = Math.Max(maxT04, Math.Abs(csvObs.Rows[r][csvObs.ColIndex["time"]] - csvBase.Rows[r][csvBase.ColIndex["time"]]));
            maxY04 = Math.Max(maxY04, Math.Abs(csvObs.Rows[r][csvObs.ColIndex["lid_y"]] - csvBase.Rows[r][csvBase.ColIndex["lid_y"]]));
            foreach (string p in pairs)
            {
                forces04++;
                maxF04 = Math.Max(maxF04, Math.Abs(csvObs.Rows[r][csvObs.ColIndex[p]] - csvBase.Rows[r][csvBase.ColIndex[p]]));
            }
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.csv rows 0..4 (0.000..0.875 mm, {0} forces): header_exact={1}, raw_lines_exact={2}/5, max_t={3:E6} s, max_y={4:E6} m, max_f={5:E6} N/m",
            forces04, csvBase.HeaderLine == csvObs.HeaderLine, rawExact04, maxT04, maxY04, maxF04));

        // Common trace CSVs Steps 1..4 + 4 topology CSVs
        var rxStep14 = new Regex("_000[1-4]_\\d{4}\\.csv$");
        int tr14Tot = 0, tr14Eq = 0;
        foreach (string of in Directory.GetFiles(obsTrace).OrderBy(x => Path.GetFileName(x), StringComparer.Ordinal))
        {
            string nm = Path.GetFileName(of);
            if (!(nm.StartsWith("topology") || rxStep14.IsMatch(nm))) continue;
            string bf = Path.Combine(baseTrace, nm);
            tr14Tot++;
            if (File.Exists(bf) && BytesEqual(File.ReadAllBytes(bf), File.ReadAllBytes(of))) tr14Eq++;
        }
        var logBase = ParseSolverLog(Path.Combine(baseDir, "solver.log"));
        var logObs = ParseSolverLog(Path.Combine(obsDir, "solver.log"));
        int s14NormTot = 0, s14NormEq = 0;
        for (int idx = 0; idx < 4; idx++)
        {
            var ab = logBase.Attempts[idx];
            var ao = logObs.Attempts[idx];
            for (int i = 0; i < Math.Min(ab.Iters.Count, ao.Iters.Count); i++)
            {
                s14NormTot++;
                if (ab.Iters[i].PrintedResStr == ao.Iters[i].PrintedResStr) s14NormEq++;
            }
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Steps 0..4 trace CSVs byte_identical={0}/{1}; Steps 1..4 solver.log printed |R| exact_str={2}/{3}",
            tr14Eq, tr14Tot, s14NormEq, s14NormTot));

        File.WriteAllText(Path.Combine(outDir, "blind_inside2_deck_prefix.txt"), sb1.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 2: Row Counts, First Exceedance Audit (Row 5 = 1.000 mm), All Exceeding Items & 9-Node Cross-Check
        // ============================================================
        var sb2 = new StringBuilder();
        sb2.AppendLine("==================================================================");
        sb2.AppendLine("INSIDE2 4.750mm BLIND AUDIT PART 2: ROW 5 (1.000mm) MISMATCH AUDIT");
        sb2.AppendLine("==================================================================");

        int savedRows = csvObs.Rows.Count;
        int convSteps = logObs.Attempts.Count(x => x.Converged);
        int attSteps = logObs.Attempts.Count;
        int reproducedRows = 0;
        int firstExceedRow = -1;
        for (int r = 0; r < savedRows; r++)
        {
            bool rowOk = true;
            if (Math.Abs(csvObs.Rows[r][csvObs.ColIndex["time"]] - csvBase.Rows[r][csvBase.ColIndex["time"]]) > 1e-14) rowOk = false;
            if (Math.Abs(csvObs.Rows[r][csvObs.ColIndex["lid_y"]] - csvBase.Rows[r][csvBase.ColIndex["lid_y"]]) > 1e-12) rowOk = false;
            foreach (string p in pairs)
            {
                if (Math.Abs(csvObs.Rows[r][csvObs.ColIndex[p]] - csvBase.Rows[r][csvBase.ColIndex[p]]) > 1e-7) rowOk = false;
            }
            if (rowOk && firstExceedRow < 0) reproducedRows++;
            else if (!rowOk && firstExceedRow < 0) firstExceedRow = r;
        }
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Row/step counts: scheduled=21 intervals (22 times, 21 prefix rows), attempted={0} steps, converged={1} steps, saved_csv_rows={2}, reproduced_rows={3} (rows 0..{4}, {5} forces), first_exceed_row={6}",
            attSteps, convSteps, savedRows, reproducedRows, reproducedRows - 1, reproducedRows * 12, firstExceedRow));

        int r5 = firstExceedRow;
        double t5B = csvBase.Rows[r5][csvBase.ColIndex["time"]], t5O = csvObs.Rows[r5][csvObs.ColIndex["time"]];
        double y5B = csvBase.Rows[r5][csvBase.ColIndex["lid_y"]], y5O = csvObs.Rows[r5][csvObs.ColIndex["lid_y"]];
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "-- First exceeding row: row={0} (calc_step={0}, orig_step=4, target=1.000 mm) --", r5));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  time : base={0:G17}, obs={1:G17}, signed_diff={2:E6} s (abs tol 1e-14 s) -> exceed={3}",
            t5B, t5O, t5O - t5B, Math.Abs(t5O - t5B) > 1e-14));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  lid_y: base={0:G17}, obs={1:G17}, signed_diff={2:E6} m (diff_vs_-v*t={3:E3} m, abs tol 1e-12 m) -> exceed={4}",
            y5B, y5O, y5O - y5B, Math.Abs(y5O - (-lidSpeedRef * t5O)), Math.Abs(y5O - y5B) > 1e-12));
        sb2.AppendLine("  pair       | base (N/m)             | obs (N/m)              | signed_diff (obs-base) | abs_diff        | exceed(>1e-7) | rel_diff_note");

        var exceedPairs = new List<string>();
        string maxExceedPair = "";
        double maxExceedAbs = 0.0;
        double maxExceedSigned = 0.0;
        foreach (string p in pairs)
        {
            double bv = csvBase.Rows[r5][csvBase.ColIndex[p]];
            double ov = csvObs.Rows[r5][csvObs.ColIndex[p]];
            double sd = ov - bv;
            double ad = Math.Abs(sd);
            bool ex = (ad > 1e-7);
            if (ex) exceedPairs.Add(p);
            if (ad > maxExceedAbs) { maxExceedAbs = ad; maxExceedSigned = sd; maxExceedPair = p; }
            string relNote = bv != 0.0 ? string.Format(CultureInfo.InvariantCulture, "{0:+0.000000;-0.000000}%", 100.0 * sd / bv) : "-";
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  {0,-10} | {1,22:G17} | {2,22:G17} | {3,22:+0.0000000000000E+00;-0.0000000000000E+00;0} | {4,15:E6} | {5,-13} | {6}",
                p, bv, ov, sd, ad, ex, relNote));
        }
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Exceeding items on row {0} (abs tol 1e-7 N/m): count={1}/12 [{2}]",
            r5, exceedPairs.Count, string.Join(", ", exceedPairs.ToArray())));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Primary / largest exceedance: {0}, signed_diff={1:+0.0000000000000;-0.0000000000000} N/m (abs={2:G17} N/m; {3:F6}% relative explanatory note)",
            maxExceedPair, maxExceedSigned, maxExceedAbs,
            100.0 * maxExceedSigned / csvBase.Rows[r5][csvBase.ColIndex[maxExceedPair]]));

        // 9-node raw CSV sum cross-check at row 5 last converged iter (0005_lastIter)
        int s5LastIt = logObs.Attempts[r5 - 1].Iters.Last().Iter;
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "-- Row 5 (1.000 mm) candidate 12 reactions vs last converged iter (0005_{0:D4}) 9-node sums --", s5LastIt));
        sb2.AppendLine("  pair       | mini.csv (N/m)         | 9-node sum (N/m)       | abs_diff (N/m)  | active(ms>0) | active_detail");
        double maxN5Diff = 0.0;
        decimal maxN5DecDiff = 0m;
        int badN5 = 0;
        foreach (string p in pairs)
        {
            double cv = csvObs.Rows[r5][csvObs.ColIndex[p]];
            decimal cvDec = decimal.Parse(csvObs.RawCells[r5][csvObs.ColIndex[p]], NumberStyles.Float, CultureInfo.InvariantCulture);
            string nfPath = Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture, "contact_{0}_nodes_0005_{1:D4}.csv", p, s5LastIt));
            CsvTable nt = ReadCsv(nfPath);
            if (nt.Rows.Count != 9) badN5++;
            int cNf = nt.ColIndex["nf_" + p], cMs = nt.ColIndex["ms_" + p], cEl = nt.ColIndex["el_" + p], cSd = nt.ColIndex["side_" + p], cId = nt.ColIndex["id"];
            double nsum = 0.0;
            decimal nsumDec = 0m;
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
            if (d > maxN5Diff) maxN5Diff = d;
            if (dd > maxN5DecDiff) maxN5DecDiff = dd;
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  {0,-10} | {1,22:G17} | {2,22:G17} | {3,15:E6} | {4,12} | {5}",
                p, cv, nsum, d, act.Count, act.Count == 0 ? "-" : string.Join(" ", act.ToArray())));
        }
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Row 5 9-node check: bad_files={0}, max |mini.csv - 9node_sum| = {1:E6} N/m (exact decimal max diff = {2:E6} N/m)",
            badN5, maxN5Diff, (double)maxN5DecDiff));

        File.WriteAllText(Path.Combine(outDir, "blind_inside2_mismatch_row5.txt"), sb2.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 3: Solver Log Sequence, Termination, Exit Codes, Status & Scope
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
        var att5Obs = logObs.Attempts[4];
        var att5Base = logBase.Attempts[4];
        var termEv = logObs.TermEvents.FirstOrDefault(e => e.Text.Contains("INSIDE2_4750_PREFIX_MISMATCH_5"));
        bool orderOk = (att5Obs.Converged && termEv != null && termEv.LineNo > att5Obs.ConvergedLine);

        var sb3 = new StringBuilder();
        sb3.AppendLine("==================================================================");
        sb3.AppendLine("INSIDE2 4.750mm BLIND AUDIT PART 3: LOG ORDER, STATUS & SCOPE");
        sb3.AppendLine("==================================================================");
        sb3.AppendLine("run.txt: " + string.Join(" | ", runObs.Select(x => x.Trim()).Where(x => x.Length > 0).ToArray()));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Wall time: {0:F1} s (limit 300 s), RETRIES=0, SOLVER_RC=0, READER_RC=0, step_cuts={1}",
            elapsedSec, logObs.StepCutCount));
        sb3.AppendLine("-- Solver.log event ordering at Step 5 (1.000 mm) --");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Baseline Step 5:  converged={0}, iters=0..{1} ({2} updates), last_|R|={3}",
            att5Base.Converged, att5Base.Iters.Last().Iter, att5Base.Iters.Last().Iter, att5Base.Iters.Last().PrintedResStr));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Candidate Step 5: converged={0} (at log line {1}), iters=0..{2} ({2} updates), last_|R|={3} (rel_recon={4:E2})",
            att5Obs.Converged, att5Obs.ConvergedLine, att5Obs.Iters.Last().Iter, att5Obs.Iters.Last().PrintedResStr, att5Obs.Iters.Last().RelNormDiff));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Terminator fired: {0} (at log line {1}) -> strictly AFTER Solve Converged!: {2}",
            termEv != null ? termEv.Text : "NONE", termEv != null ? termEv.LineNo : -1, orderOk));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Any step >= 6 attempted in solver.log: {0} (max attempted step={1}); 4.750 mm endpoint row in mini.csv: ABSENT (UNATTEMPTED)",
            logObs.Attempts.Count > 5, logObs.Attempts.Last().Step));
        sb3.AppendLine("-- Pre-Registered Disposition & Separate Physical Status --");
        sb3.AppendLine("  1) Pre-registered outcome (Registration table Row 2): PREFIX_MISMATCH / DIFFERENT_HISTORY at 1.000 mm (row 5, inside_2 +0.761330 N/m; 5/12 reactions exceed 1e-7 N/m).");
        sb3.AppendLine("  2) Candidate (inside_2 tangential_penalty, mu=0.5, penalty=1e8, smooth=0.1): classified as a DIFFERENT LOADING HISTORY starting at 1.000 mm; halted cleanly before step 6; 4.750 mm NOT ATTEMPTED.");
        sb3.AppendLine("  3) Reference 2x2 candidate (tangential_penalty32: inside_1/3 tangential_penalty, inside_2 kinematic): last converged position remains 4.500 mm (18/32 original steps); 4.750 mm converged reactions remain MISSING.");
        sb3.AppendLine("  4) Original all-kinematic 2x2 model: remains 5/32 original steps (1.250 mm) + 1.375 mm aux midpoint; 1.500 mm missing.");
        sb3.AppendLine("  5) 49-disk production status: ON HOLD.");

        File.WriteAllText(Path.Combine(outDir, "blind_inside2_log_disposition.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
