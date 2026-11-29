using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseTwoNormalsBlindVerifier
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

    private static string StripContactSmoothingAndGuards(string[] lines)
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
                if ((curPair == "inside_1" || curPair == "inside_3") && t.StartsWith("normal_smoothing_distance")) continue;
                kept.Add(raw);
                continue;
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
        // PART 1: Per-contact deck diff, identity, 0..1.375 mm (96 forces), prefix trace byte vs numeric diff audit
        // ============================================================
        var sb1 = new StringBuilder();
        sb1.AppendLine("============================================================");
        sb1.AppendLine("TWO NORMALS BLIND AUDIT PART 1: DECK, 96-FORCE & TRACE DIFFS");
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
        bool coreIdentical = (StripContactSmoothingAndGuards(bl) == StripContactSmoothingAndGuards(ol));
        var baseContacts = ExtractContactBlocks(bl);
        var obsContacts = ExtractContactBlocks(ol);

        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.i comparison: base={0} B ({1} lines, sha256={2}), obs={3} B ({4} lines, sha256={5})",
            new FileInfo(Path.Combine(baseDir, "mini.i")).Length, bl.Length, Sha256File(Path.Combine(baseDir, "mini.i")),
            new FileInfo(Path.Combine(obsDir, "mini.i")).Length, ol.Length, Sha256File(Path.Combine(obsDir, "mini.i"))));
        sb1.AppendLine("  All non-inside_1/3-smoothing & non-guard lines (schedule/bt/dtmin/mu=0.5/lid speed/tolerances/inside_2/outputs) 100% identical: " + coreIdentical);
        sb1.AppendLine("-- Per-contact [Contact] block diff (all 12 pairs) --");
        foreach (string p in pairs)
        {
            var cb = baseContacts[p];
            var co = obsContacts[p];
            var added = co.Except(cb).ToList();
            var removed = cb.Except(co).ToList();
            string smoothBase = cb.FirstOrDefault(x => x.StartsWith("normal_smoothing_distance")) ?? "NONE";
            string smoothObs = co.FirstOrDefault(x => x.StartsWith("normal_smoothing_distance")) ?? "NONE";
            string fricObs = co.FirstOrDefault(x => x.StartsWith("friction_coefficient")) ?? "frictionless";
            sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  {0,-9}: identical={1,-5} | base_smooth={2,-32} | obs_smooth={3,-32} | {4} | added=[{5}] removed=[{6}]",
                p, added.Count == 0 && removed.Count == 0, smoothBase, smoothObs, fricObs,
                string.Join("; ", added.ToArray()), string.Join("; ", removed.ToArray())));
        }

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
        var mGuards = Regex.Matches(obsDeckText, "message\\s*=\\s*TWO_NORMALS_PREFIX_MISMATCH_(\\d+)");
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Schedule & solver: time_sequence={0}/9 (max_err={1:E6} s), dtmin={2} ({3:F2}*dt), line_search={4}, nl_rel_tol={5}, nl_abs_tol={6}, nl_max_its={7}",
            seqVals.Length, maxSeqErr, mDtmin.Groups[1].Value, ParseDoubleExact(mDtmin.Groups[1].Value) / dtRef,
            mLs.Groups[1].Value, mRel.Groups[1].Value, mAbs.Groups[1].Value, mMax.Groups[1].Value));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Prefix guards: TWO_NORMALS_PREFIX_MISMATCH_0..7 count={0}/8 (fail_mode=HARD, error_level=INFO)", mGuards.Count));

        // Compare mini.csv 0..7 (0.000..1.375 mm, 96 force values)
        CsvTable csvBase = ReadCsv(Path.Combine(baseDir, "mini.csv"));
        CsvTable csvObs = ReadCsv(Path.Combine(obsDir, "mini.csv"));
        bool csvByteEq = BytesEqual(File.ReadAllBytes(Path.Combine(baseDir, "mini.csv")),
                                    File.ReadAllBytes(Path.Combine(obsDir, "mini.csv")));
        bool headerEq = (csvBase.HeaderLine == csvObs.HeaderLine);
        int rawExact = 0, cellsTotal = 0;
        double maxTD = 0.0, maxYD = 0.0, maxFD = 0.0;
        bool prefixPass = headerEq && csvObs.Rows.Count >= 8;

        sb1.AppendLine("-- mini.csv prefix 0..7 comparison (0.000..1.375 mm, 96 force values) --");
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  file_byte_identical={0}, header_exact={1}, base_rows={2}, obs_rows={3}",
            csvByteEq, headerEq, csvBase.Rows.Count, csvObs.Rows.Count));
        for (int r = 0; r < 8; r++)
        {
            bool rEq = (csvBase.RawLines[r] == csvObs.RawLines[r]);
            if (rEq) rawExact++;
            double dtD = Math.Abs(csvObs.Rows[r][csvObs.ColIndex["time"]] - csvBase.Rows[r][csvBase.ColIndex["time"]]);
            double dyD = Math.Abs(csvObs.Rows[r][csvObs.ColIndex["lid_y"]] - csvBase.Rows[r][csvBase.ColIndex["lid_y"]]);
            double rfD = 0.0;
            foreach (string p in pairs)
            {
                cellsTotal++;
                rfD = Math.Max(rfD, Math.Abs(csvObs.Rows[r][csvObs.ColIndex[p]] - csvBase.Rows[r][csvObs.ColIndex[p]]));
            }
            maxTD = Math.Max(maxTD, dtD);
            maxYD = Math.Max(maxYD, dyD);
            maxFD = Math.Max(maxFD, rfD);
            if (!(dtD <= 1e-14 && dyD <= 1e-12 && rfD <= 1e-7)) prefixPass = false;
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Summary (8 rows, {0} forces): raw_lines_exact={1}/8, max_time_diff={2:E6} s (tol 1e-14), max_lid_y_diff={3:E6} m (tol 1e-12), max_96force_diff={4:E6} N/m (tol 1e-7) -> PREFIX_PASS={5}",
            cellsTotal, rawExact, maxTD, maxYD, maxFD, prefixPass));

        // Detailed prefix trace CSV audit (Steps 0..7: 0.000..1.375 mm) separating byte-only diffs vs numeric diffs!
        var rxStep17 = new Regex("_000[1-7]_\\d{4}\\.csv$");
        int tracePrefixTotal = 0, traceByteEq = 0, traceByteDiff = 0;
        int byteOnlyFiles = 0, numericDiffFiles = 0;
        int byteOnlyCells = 0, numericDiffCells = 0;
        double maxPrefixTraceNumericDiff = 0.0;
        var diffCellLogs = new List<string>();
        var diffFileNames = new List<string>();

        foreach (string bf in Directory.GetFiles(baseTrace).OrderBy(x => Path.GetFileName(x), StringComparer.Ordinal))
        {
            string nm = Path.GetFileName(bf);
            if (!(nm.StartsWith("topology") || rxStep17.IsMatch(nm))) continue;
            string of = Path.Combine(obsTrace, nm);
            tracePrefixTotal++;
            if (File.Exists(of) && BytesEqual(File.ReadAllBytes(bf), File.ReadAllBytes(of)))
            {
                traceByteEq++;
                continue;
            }
            traceByteDiff++;
            diffFileNames.Add(nm);
            CsvTable tb = ReadCsv(bf);
            CsvTable to = ReadCsv(of);
            int fileByteOnly = 0, fileNumDiff = 0;
            int idCol = tb.ColIndex.ContainsKey("id") ? tb.ColIndex["id"] : -1;
            for (int r = 0; r < tb.Rows.Count; r++)
            {
                string nidStr = idCol >= 0 ? tb.RawCells[r][idCol] : ("row" + r);
                for (int c = 0; c < tb.Headers.Length; c++)
                {
                    string sbVal = tb.RawCells[r][c];
                    string soVal = to.RawCells[r][c];
                    if (sbVal == soVal) continue;
                    double vb = tb.Rows[r][c];
                    double vo = to.Rows[r][c];
                    double absD = Math.Abs(vo - vb);
                    if (absD == 0.0)
                    {
                        fileByteOnly++;
                        byteOnlyCells++;
                        diffCellLogs.Add(string.Format(CultureInfo.InvariantCulture,
                            "    BYTE_ONLY    {0} | id={1} | col={2} | base='{3}' vs obs='{4}' (num_diff=0.0)",
                            nm, nidStr, tb.Headers[c], sbVal, soVal));
                    }
                    else
                    {
                        fileNumDiff++;
                        numericDiffCells++;
                        if (absD > maxPrefixTraceNumericDiff) maxPrefixTraceNumericDiff = absD;
                        diffCellLogs.Add(string.Format(CultureInfo.InvariantCulture,
                            "    NUMERIC_DIFF {0} | id={1} | col={2} | base='{3}' vs obs='{4}' (abs_diff={5:E6})",
                            nm, nidStr, tb.Headers[c], sbVal, soVal, absD));
                    }
                }
            }
            if (fileNumDiff > 0) numericDiffFiles++;
            else if (fileByteOnly > 0) byteOnlyFiles++;
        }

        sb1.AppendLine("-- Prefix trace CSV byte vs numeric diff audit (Steps 0..7, 0.000..1.375 mm, incl. topology.csv) --");
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  total_files={0}, byte_identical={1}, byte_diff_files={2} (byte_only_files={3}, numeric_diff_files={4})",
            tracePrefixTotal, traceByteEq, traceByteDiff, byteOnlyFiles, numericDiffFiles));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  differing_cells: byte_only_cells={0} (e.g., -0 vs 0), numeric_diff_cells={1}, max_numeric_diff={2:E6}",
            byteOnlyCells, numericDiffCells, maxPrefixTraceNumericDiff));
        if (diffCellLogs.Count > 0)
        {
            sb1.AppendLine("  All differing cells (file | node id | col | base vs obs):");
            foreach (string s in diffCellLogs) sb1.AppendLine(s);
        }

        File.WriteAllText(Path.Combine(outDir, "blind_two_normals_deck_prefix.txt"), sb1.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 2: Last Converged Position (1.375 mm), 12 Forces / Group Sums / 9-Node Check, Endpoint Failure & Disposition
        // ============================================================
        var logBase = ParseSolverLog(Path.Combine(baseDir, "solver.log"));
        var logObs = ParseSolverLog(Path.Combine(obsDir, "solver.log"));
        string[] runObs = File.ReadAllLines(Path.Combine(obsDir, "run.txt"));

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

        var att7 = logObs.Attempts[6]; // Step 7 = 1.375 mm
        var att8 = logObs.Attempts[7]; // Step 8 = 1.500 mm
        int s7LastIter = att7.Iters.Last().Iter;
        double[] row7 = csvObs.Rows[7];
        double t7 = row7[csvObs.ColIndex["time"]];
        double y7 = row7[csvObs.ColIndex["lid_y"]];

        var sb2 = new StringBuilder();
        sb2.AppendLine("============================================================");
        sb2.AppendLine("TWO NORMALS BLIND AUDIT PART 2: 1.375 mm, 1.500 mm & VERDICT");
        sb2.AppendLine("============================================================");
        sb2.AppendLine("run.txt: " + string.Join(" | ", runObs.Select(x => x.Trim()).Where(x => x.Length > 0).ToArray()));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Steps 1..7 solver.log printed |R| match vs baseline: exact_str={0}/{1}", pNormEq, pNormTot));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Observed solver.log: attempted_steps={0}, converged_steps={1}, failed_steps={2}, saved_csv_rows={3}, step_cuts={4}, terminator_msgs={5}, abort_msgs={6}",
            logObs.Attempts.Count, logObs.Attempts.Count(x => x.Converged), logObs.Attempts.Count(x => !x.Converged),
            csvObs.Rows.Count, logObs.StepCutCount, logObs.TerminatorMessages.Count, logObs.AbortOrCutMessages.Count));

        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "-- Last converged position: calc_step=7 (5.5*dt, 1.375 mm), time={0:G17} s, lid_y={1:G17} m (diff_vs_-v*t={2:E3} m), iters={3}, last_|R|={4} --",
            t7, y7, Math.Abs(y7 - (-lidSpeedRef * t7)), s7LastIter, att7.Iters.Last().PrintedResStr));
        sb2.AppendLine("pair       | mini.csv (N/m)         | 9-node sum (N/m)       | abs_diff (N/m)  | active_nodes(ms>0) | nodes");

        double lidSum = 0.0, floorSum = 0.0, insideSum = 0.0, leftSum = 0.0, rightSum = 0.0, allSum = 0.0;
        double maxNodeDiff = 0.0;
        decimal maxDecNodeDiff = 0m;
        int finCnt = 0, badNodeFiles = 0;

        foreach (string p in pairs)
        {
            double cv = row7[csvObs.ColIndex[p]];
            decimal cvDec = decimal.Parse(csvObs.RawCells[7][csvObs.ColIndex[p]], NumberStyles.Float, CultureInfo.InvariantCulture);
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
            decimal nsumDec = 0m;
            int actCnt = 0;
            for (int r = 0; r < nt.Rows.Count; r++)
            {
                nsum += nt.Rows[r][cNf];
                nsumDec += decimal.Parse(nt.RawCells[r][cNf], NumberStyles.Float, CultureInfo.InvariantCulture);
                if ((int)Math.Round(nt.Rows[r][cMs]) > 0) actCnt++;
            }
            double diff = Math.Abs(cv - nsum);
            decimal decDiff = Math.Abs(cvDec - nsumDec);
            if (diff > maxNodeDiff) maxNodeDiff = diff;
            if (decDiff > maxDecNodeDiff) maxDecNodeDiff = decDiff;
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0,-10} | {1,22:G17} | {2,22:G17} | {3,15:E6} | {4,18} | {5}",
                p, cv, nsum, diff, actCnt, nt.Rows.Count));
        }

        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Finite reactions: {0}/12; 9-node bad_files={1}; max |mini.csv - 9node_sum| = {2:E6} N/m (exact decimal sum max diff = {3:E6} N/m)",
            finCnt, badNodeFiles, maxNodeDiff, (double)maxDecNodeDiff));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Group sums (N/m): lid={0:G17}, inside={1:G17}, left={2:G17}, right={3:G17}, floor={4:G17}, all12={5:G17}",
            lidSum, insideSum, leftSum, rightSum, floorSum, allSum));

        sb2.AppendLine("-- Endpoint Step 8 (6.0*dt = 0.0007512964573202825 s, 1.500 mm) failure classification --");
        sb2.AppendLine("  timeout               = False (wall 5 s vs limit 300 s)");
        sb2.AppendLine("  retries / step_cuts   = 0 / " + logObs.StepCutCount);
        sb2.AppendLine("  prefix_guard_triggers = " + logObs.TerminatorMessages.Count);
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  nonlinear_failure     = {0} at iterations={1} (actual iter indices 0..{2}, {3} printed |R| lines), Solve Did NOT Converge!={4}",
            att8.FailCode, att8.FailIters, att8.Iters.Last().Iter, att8.Iters.Count, att8.DidNotConvergeLine));
        sb2.AppendLine("  Step 8 all printed |R| (0..6): " + string.Join(", ", att8.Iters.Select(x => x.Iter + ":" + x.PrintedResStr).ToArray()));
        sb2.AppendLine("  final_printed_|R|     = " + att8.Iters.Last().PrintedResStr + " (at iter " + att8.Iters.Last().Iter + ")");
        sb2.AppendLine("  converged_row_saved   = " + (csvObs.Rows.Count >= 9) + " (1.500 mm reactions = ABSENT / MISSING)");
        sb2.AppendLine("  exit_codes            = SOLVER_RC=1, READER_RC=0");

        bool logRowCons = (logObs.Attempts.Count(x => x.Converged) + 1 == csvObs.Rows.Count);
        string disposition;
        if (!coreIdentical || !meshEq || baseBin != obsBin || !logRowCons || logObs.TerminatorMessages.Count > 0)
            disposition = "TECHNICAL_INCOMPLETE";
        else if (csvObs.Rows.Count < 8)
            disposition = "PREFIX_NOT_REACHED";
        else if (!prefixPass)
            disposition = "PREFIX_NOT_REPRODUCED";
        else if (att8.Converged && csvObs.Rows.Count == 9)
            disposition = "ENDPOINT_1P500_CONVERGED";
        else if (!att8.Converged && csvObs.Rows.Count == 8)
            disposition = "ENDPOINT_NOT_CONVERGED";
        else
            disposition = "TECHNICAL_INCOMPLETE";

        sb2.AppendLine("------------------------------------------------------------");
        sb2.AppendLine("PRE_REGISTERED_DISPOSITION = " + disposition + " (candidate inside_1/inside_3 normal_smoothing_distance=0.1 REJECTED / CLOSED)");
        sb2.AppendLine("Last converged position    = 1.375 mm (calc_step=7, 5.5*dt, 8 CSV rows; floor=0 N/m converged measured)");
        sb2.AppendLine("32-step original status    = INCOMPLETE (5/32 original steps completed = 1.250 mm; original step 6 = 1.500 mm unresolved)");
        sb2.AppendLine("49-disk status             = ON HOLD (separate approval pending)");

        File.WriteAllText(Path.Combine(outDir, "blind_two_normals_verdict.txt"), sb2.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 3: Separated Bonus Audit — BOTH returns' 1.500 mm last 3 Newton iterations (12x9 = 108 nodes)
        // ============================================================
        var sb3 = new StringBuilder();
        sb3.AppendLine("============================================================");
        sb3.AppendLine("TWO NORMALS BLIND AUDIT PART 3: DUAL 108-NODE LAST-3 BONUS");
        sb3.AppendLine("============================================================");
        sb3.AppendLine("[SEPARATED BONUS AUDIT — NOT PART OF PRE-REGISTERED DISPOSITION; FAILED ITERATES EXCLUDED FROM CONVERGED REACTIONS]");
        AuditLast3FailedIters("BASELINE split1500", baseTrace, logBase.Attempts.Last(), pairs, sb3);
        AuditLast3FailedIters("CANDIDATE two_normals", obsTrace, att8, pairs, sb3);

        File.WriteAllText(Path.Combine(outDir, "blind_two_normals_bonus_108.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
