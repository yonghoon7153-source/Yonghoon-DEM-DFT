using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseStep4BlindVerifier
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

    private class SolverStepInfo
    {
        public int StepNumber;
        public string TimeStr;
        public List<int> NlIterIndices = new List<int>();
        public List<string> NlResidualStrs = new List<string>();
        public List<double> NlResidualVals = new List<double>();
        public bool Converged;
        public bool Failed;
        public string FailCode;
        public int FailIterations;
    }

    private static List<SolverStepInfo> ParseSolverLog(string logPath)
    {
        var steps = new List<SolverStepInfo>();
        SolverStepInfo cur = null;
        var rxStep = new Regex("^Time Step\\s+(\\d+),\\s+time\\s+=\\s+([^,\\s]+)");
        var rxNl = new Regex("^\\s*(\\d+)\\s+Nonlinear\\s+\\|R\\|\\s+=\\s+([0-9.+\\-eE]+)");
        var rxFail = new Regex("Nonlinear solve did not converge due to\\s+(\\S+)\\s+iterations\\s+(\\d+)");

        foreach (string rawLine in File.ReadAllLines(logPath))
        {
            string line = StripAnsi(rawLine);
            var ms = rxStep.Match(line);
            if (ms.Success)
            {
                cur = new SolverStepInfo();
                cur.StepNumber = int.Parse(ms.Groups[1].Value, CultureInfo.InvariantCulture);
                cur.TimeStr = ms.Groups[2].Value;
                steps.Add(cur);
                continue;
            }
            if (cur == null) continue;
            var mn = rxNl.Match(line);
            if (mn.Success)
            {
                cur.NlIterIndices.Add(int.Parse(mn.Groups[1].Value, CultureInfo.InvariantCulture));
                cur.NlResidualStrs.Add(mn.Groups[2].Value);
                cur.NlResidualVals.Add(ParseDoubleExact(mn.Groups[2].Value));
                continue;
            }
            if (line.IndexOf("Solve Converged!", StringComparison.Ordinal) >= 0) { cur.Converged = true; continue; }
            var mf = rxFail.Match(line);
            if (mf.Success)
            {
                cur.Failed = true;
                cur.FailCode = mf.Groups[1].Value;
                cur.FailIterations = int.Parse(mf.Groups[2].Value, CultureInfo.InvariantCulture);
            }
        }
        return steps;
    }

    private class NodeSample
    {
        public string Pair;
        public int Iter;
        public int NodeId;
        public int El;
        public int Side;
        public int Ms;
        public double Nf;
        public double X;
        public double Y;
        public string ResStr;
        public double ResVal;
    }

    private static bool BytesEqual(byte[] a, byte[] b)
    {
        if (a.Length != b.Length) return false;
        for (int i = 0; i < a.Length; i++) if (a[i] != b[i]) return false;
        return true;
    }

    public static void Run(string blindZipDir, string rawCurrentDir, string rawPriorDir, string outDir)
    {
        Directory.CreateDirectory(outDir);

        string curDir = Path.Combine(blindZipDir, "current");
        string baseDir = Path.Combine(blindZipDir, "baseline");
        string[] pairs = new string[] {
            "floor_0", "floor_1", "inside_0", "inside_1", "inside_2", "inside_3",
            "left_0", "left_1", "lid_0", "lid_1", "right_0", "right_1"
        };

        // ============================================================
        // PART 1: Integrity, blind_zip vs originals byte equality, baseline vs current
        // ============================================================
        var sb1 = new StringBuilder();
        sb1.AppendLine("============================================================");
        sb1.AppendLine("STEP 4 CONTACT DIAGNOSTIC: INTEGRITY & BASELINE COMPARISON");
        sb1.AppendLine("============================================================");

        // Verify blind_zip/SHA256SUMS
        int bOk = 0, bBad = 0;
        var blindFiles = new List<string>();
        foreach (string rawLine in File.ReadAllLines(Path.Combine(blindZipDir, "SHA256SUMS")))
        {
            string line = rawLine.Trim();
            if (line.Length == 0) continue;
            var m = Regex.Match(line, "^([0-9a-fA-F]{64})\\s+(.+)$");
            if (!m.Success) { bBad++; continue; }
            string exp = m.Groups[1].Value.ToLowerInvariant();
            string rel = m.Groups[2].Value.Trim();
            string full = Path.Combine(blindZipDir, rel.Replace('/', Path.DirectorySeparatorChar));
            string act = File.Exists(full) ? Sha256File(full) : "MISSING";
            if (act == exp) bOk++; else bBad++;
            blindFiles.Add(rel);
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "blind_inputs.zip internal SHA256SUMS: ok={0}, bad={1}", bOk, bBad));

        // Verify blind_inputs.zip files are byte-identical to originals TARs
        int origCurOk = 0, origCurBad = 0, origPriorOk = 0, origPriorBad = 0;
        foreach (string rel in blindFiles)
        {
            string bFull = Path.Combine(blindZipDir, rel.Replace('/', Path.DirectorySeparatorChar));
            if (rel.StartsWith("current/"))
            {
                string sub = rel.Substring("current/".Length);
                string oFull = Path.Combine(rawCurrentDir, sub.Replace('/', Path.DirectorySeparatorChar));
                if (File.Exists(oFull) && BytesEqual(File.ReadAllBytes(bFull), File.ReadAllBytes(oFull))) origCurOk++;
                else { origCurBad++; sb1.AppendLine("  MISMATCH current: " + sub); }
            }
            else if (rel.StartsWith("baseline/"))
            {
                string sub = rel.Substring("baseline/".Length);
                string oFull = Path.Combine(rawPriorDir, sub.Replace('/', Path.DirectorySeparatorChar));
                if (File.Exists(oFull) && BytesEqual(File.ReadAllBytes(bFull), File.ReadAllBytes(oFull))) origPriorOk++;
                else { origPriorBad++; sb1.AppendLine("  MISMATCH baseline: " + sub); }
            }
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "blind_zip vs originals byte match: current ok={0}/bad={1}, baseline ok={2}/bad={3}",
            origCurOk, origCurBad, origPriorOk, origPriorBad));

        // Input prefix, mesh, solver binary hash
        byte[] baseI = File.ReadAllBytes(Path.Combine(baseDir, "mini.i"));
        byte[] curI = File.ReadAllBytes(Path.Combine(curDir, "mini.i"));
        bool prefixMatch = (curI.Length >= baseI.Length);
        if (prefixMatch)
        {
            for (int i = 0; i < baseI.Length; i++)
            {
                if (curI[i] != baseI[i]) { prefixMatch = false; break; }
            }
        }
        bool meshMatch = BytesEqual(File.ReadAllBytes(Path.Combine(baseDir, "mini.msh")),
                                    File.ReadAllBytes(Path.Combine(curDir, "mini.msh")));
        string baseBinHash = File.ReadAllText(Path.Combine(baseDir, "moose_binary_sha256.txt")).Trim();
        string curBinHash = File.ReadAllText(Path.Combine(curDir, "solver.sha256")).Trim();
        bool binMatch = (baseBinHash == curBinHash);

        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Input prefix byte-identical: {0} (baseline mini.i={1} B, current mini.i={2} B, appended={3} B)",
            prefixMatch, baseI.Length, curI.Length, curI.Length - baseI.Length));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  baseline mini.i sha256 = {0}", Sha256File(Path.Combine(baseDir, "mini.i"))));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  current  mini.i sha256 = {0}", Sha256File(Path.Combine(curDir, "mini.i"))));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Mesh mini.msh byte-identical: {0} ({1} B, sha256={2})",
            meshMatch, new FileInfo(Path.Combine(curDir, "mini.msh")).Length, Sha256File(Path.Combine(curDir, "mini.msh"))));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Solver binary sha256 match: {0} (baseline={1}, current={2})", binMatch, baseBinHash, curBinHash));

        // Inspect appended lines of current/mini.i for top-level block names
        string appendedText = Encoding.UTF8.GetString(curI, baseI.Length, curI.Length - baseI.Length);
        var topBlocks = new List<string>();
        foreach (string ln in appendedText.Split(new char[] { '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries))
        {
            if (ln.StartsWith("[") && ln.EndsWith("]") && ln != "[]") topBlocks.Add(ln);
        }
        sb1.AppendLine("Appended top-level MOOSE blocks in current/mini.i: " + string.Join(", ", topBlocks.ToArray()));

        // Compare mini.csv (steps 0..3)
        CsvTable csvBase = ReadCsv(Path.Combine(baseDir, "mini.csv"));
        CsvTable csvCur = ReadCsv(Path.Combine(curDir, "mini.csv"));
        bool csvByteIdentical = BytesEqual(File.ReadAllBytes(Path.Combine(baseDir, "mini.csv")),
                                           File.ReadAllBytes(Path.Combine(curDir, "mini.csv")));
        double maxTimeDiff = 0.0, maxLidYDiff = 0.0, maxForceDiff = 0.0;
        string maxForceWhere = "NONE";
        int nRows = Math.Min(csvBase.Rows.Count, csvCur.Rows.Count);
        for (int r = 0; r < nRows; r++)
        {
            double td = Math.Abs(csvCur.Rows[r][csvCur.ColIndex["time"]] - csvBase.Rows[r][csvBase.ColIndex["time"]]);
            double yd = Math.Abs(csvCur.Rows[r][csvCur.ColIndex["lid_y"]] - csvBase.Rows[r][csvBase.ColIndex["lid_y"]]);
            if (td > maxTimeDiff) maxTimeDiff = td;
            if (yd > maxLidYDiff) maxLidYDiff = yd;
            foreach (string p in pairs)
            {
                double fd = Math.Abs(csvCur.Rows[r][csvCur.ColIndex[p]] - csvBase.Rows[r][csvBase.ColIndex[p]]);
                if (fd > maxForceDiff) { maxForceDiff = fd; maxForceWhere = string.Format("step {0} {1}", r, p); }
            }
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.csv (steps 0..3): base_rows={0}, cur_rows={1}, byte_identical={2}",
            csvBase.Rows.Count, csvCur.Rows.Count, csvByteIdentical));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  max_time_diff={0:E6} (tol 1e-14), max_lid_y_diff={1:E6} (tol 1e-14), max_12force_diff={2:E6} N/m (tol 1e-7, at {3})",
            maxTimeDiff, maxLidYDiff, maxForceDiff, maxForceWhere));

        // Compare solver.log
        var logBase = ParseSolverLog(Path.Combine(baseDir, "solver.log"));
        var logCur = ParseSolverLog(Path.Combine(curDir, "solver.log"));
        var baseS4 = logBase.First(s => s.StepNumber == 4);
        var curS4 = logCur.First(s => s.StepNumber == 4);
        double maxResDiffAll = 0.0, maxResDiff4To30 = 0.0;
        int exactResStrMatches = 0;
        for (int i = 0; i < Math.Min(baseS4.NlResidualVals.Count, curS4.NlResidualVals.Count); i++)
        {
            double d = Math.Abs(curS4.NlResidualVals[i] - baseS4.NlResidualVals[i]);
            if (d > maxResDiffAll) maxResDiffAll = d;
            if (i >= 4 && i <= 30 && d > maxResDiff4To30) maxResDiff4To30 = d;
            if (curS4.NlResidualStrs[i] == baseS4.NlResidualStrs[i]) exactResStrMatches++;
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "solver.log step 4: base_fail={0} ({1} iters), cur_fail={2} ({3} iters)",
            baseS4.FailCode, baseS4.FailIterations, curS4.FailCode, curS4.FailIterations));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  step 4 residual comparison (0..30, 31 pts): exact_str_matches={0}/31, max_abs_diff_0_30={1:E6}, max_abs_diff_4_30={2:E6} (tol 0.001)",
            exactResStrMatches, maxResDiffAll, maxResDiff4To30));

        // Step 1-3 last-iteration node sum vs TIMESTEP_END mini.csv
        sb1.AppendLine("-- Steps 1..3 last-iteration node force sum vs TIMESTEP_END mini.csv --");
        double maxSumVsEndDiff = 0.0;
        string maxSumWhere = "NONE";
        string traceDir = Path.Combine(curDir, "trace");
        for (int s = 1; s <= 3; s++)
        {
            var stInfo = logCur.First(x => x.StepNumber == s);
            int lastIt = stInfo.NlIterIndices[stInfo.NlIterIndices.Count - 1];
            foreach (string p in pairs)
            {
                string fn = string.Format(CultureInfo.InvariantCulture, "contact_{0}_nodes_{1:D4}_{2:D4}.csv", p, s, lastIt);
                CsvTable tcsv = ReadCsv(Path.Combine(traceDir, fn));
                int iNf = tcsv.ColIndex["nf_" + p];
                double nodeSum = 0.0;
                foreach (double[] row in tcsv.Rows) nodeSum += row[iNf];
                double endVal = csvCur.Rows[s][csvCur.ColIndex[p]];
                double d = Math.Abs(nodeSum - endVal);
                if (d > maxSumVsEndDiff) { maxSumVsEndDiff = d; maxSumWhere = string.Format("step {0} iter {1} {2}", s, lastIt, p); }
                if (endVal > 0.0 || nodeSum > 0.0 || d > 0.0)
                {
                    sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                        "  step {0} iter {1} {2,-9}: node_sum={3:G17}  mini.csv={4:G17}  abs_diff={5:E6} N/m",
                        s, lastIt, p, nodeSum, endVal, d));
                }
            }
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "MAX_STEP1_3_NODESUM_VS_MINI_CSV_DIFF = {0:G17} ({0:E6}) N/m at {1}", maxSumVsEndDiff, maxSumWhere));

        File.WriteAllText(Path.Combine(outDir, "blind_step4_integrity_baseline.txt"), sb1.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 2: Step 4 direct join (PETSc iter + solver |R| + 12 pairs x 31 iters x 9 nodes)
        // ============================================================
        var sb2 = new StringBuilder();
        sb2.AppendLine("============================================================");
        sb2.AppendLine("STEP 4 DIRECT JOIN AUDIT & 108-NODE CLASSIFICATION (ITERS 4..30)");
        sb2.AppendLine("============================================================");

        // Map iter -> printed residual
        var iterResStr = new Dictionary<int, string>();
        var iterResVal = new Dictionary<int, double>();
        for (int i = 0; i < curS4.NlIterIndices.Count; i++)
        {
            iterResStr[curS4.NlIterIndices[i]] = curS4.NlResidualStrs[i];
            iterResVal[curS4.NlIterIndices[i]] = curS4.NlResidualVals[i];
        }

        // Check all trace files for step 4
        var samplesByContact = new Dictionary<string, List<NodeSample>>();
        var nodeSetByPair = new Dictionary<string, HashSet<int>>();
        int totalFilesRead = 0, missingFiles = 0, totalRowsStep4 = 0, dupKeys = 0, nonFinite = 0;
        var seenKeys = new HashSet<string>();

        foreach (string p in pairs)
        {
            var iterFound = new List<int>();
            HashSet<int> refNodes = null;
            bool nodeSetConsistent = true;
            for (int it = 0; it <= 30; it++)
            {
                string fn = string.Format(CultureInfo.InvariantCulture, "contact_{0}_nodes_0004_{1:D4}.csv", p, it);
                string fp = Path.Combine(traceDir, fn);
                if (!File.Exists(fp)) { missingFiles++; continue; }
                totalFilesRead++;
                iterFound.Add(it);
                CsvTable tcsv = ReadCsv(fp);
                int iEl = tcsv.ColIndex["el_" + p];
                int iId = tcsv.ColIndex["id"];
                int iMs = tcsv.ColIndex["ms_" + p];
                int iNf = tcsv.ColIndex["nf_" + p];
                int iSide = tcsv.ColIndex["side_" + p];
                int iX = tcsv.ColIndex["x"];
                int iY = tcsv.ColIndex["y"];

                var curNodes = new HashSet<int>();
                foreach (double[] row in tcsv.Rows)
                {
                    foreach (double v in row) if (double.IsNaN(v) || double.IsInfinity(v)) nonFinite++;
                    int nid = (int)Math.Round(row[iId]);
                    curNodes.Add(nid);
                    string key = p + "|" + it.ToString(CultureInfo.InvariantCulture) + "|" + nid.ToString(CultureInfo.InvariantCulture);
                    if (!seenKeys.Add(key)) dupKeys++;
                    totalRowsStep4++;

                    var samp = new NodeSample {
                        Pair = p,
                        Iter = it,
                        NodeId = nid,
                        El = (int)Math.Round(row[iEl]),
                        Side = (int)Math.Round(row[iSide]),
                        Ms = (int)Math.Round(row[iMs]),
                        Nf = row[iNf],
                        X = row[iX],
                        Y = row[iY],
                        ResStr = iterResStr[it],
                        ResVal = iterResVal[it]
                    };
                    string ckey = p + ":" + nid.ToString(CultureInfo.InvariantCulture);
                    if (!samplesByContact.ContainsKey(ckey)) samplesByContact[ckey] = new List<NodeSample>();
                    samplesByContact[ckey].Add(samp);
                }
                if (refNodes == null) refNodes = curNodes;
                else if (!refNodes.SetEquals(curNodes)) nodeSetConsistent = false;
            }
            nodeSetByPair[p] = refNodes;
            var sortedIds = refNodes.OrderBy(x => x).ToArray();
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  pair={0,-9} files={1}/31 iter_range=[{2}..{3}] nodes={4} consistent={5} ids=[{6}]",
                p, iterFound.Count, iterFound.Min(), iterFound.Max(), refNodes.Count, nodeSetConsistent,
                string.Join(",", sortedIds.Select(x => x.ToString(CultureInfo.InvariantCulture)).ToArray())));
        }

        // Check if any unexpected step-4 files exist beyond 0..30
        var allStep4Files = Directory.GetFiles(traceDir, "contact_*_nodes_0004_*.csv");
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Completeness: pairs={0}, contacts={1}, step4_files_on_disk={2}, read={3}, missing={4}, total_rows={5}, duplicates={6}, non_finite={7}",
            pairs.Length, samplesByContact.Count, allStep4Files.Length, totalFilesRead, missingFiles, totalRowsStep4, dupKeys, nonFinite));

        // Classify all 108 contacts over re-read window iter 4..30 (27 iters: 14 even, 13 odd)
        int cntConstOpen = 0, cntConstActive = 0, cntAltStatus = 0, cntMixedStatus = 0;
        int cntActiveConstSurf = 0, cntActiveAltSurf = 0, cntActiveMixedSurf = 0;
        int cntOpenSurfChanged = 0;

        var activeContacts = new List<string>();
        var altSurfContacts = new List<string>();
        var openSurfChangedContacts = new List<string>();

        var sortedContactKeys = samplesByContact.Keys.OrderBy(k => k, StringComparer.Ordinal).ToList();
        foreach (string ckey in sortedContactKeys)
        {
            var win = samplesByContact[ckey].Where(s => s.Iter >= 4 && s.Iter <= 30).OrderBy(s => s.Iter).ToList();
            var winEven = win.Where(s => s.Iter % 2 == 0).ToList();
            var winOdd = win.Where(s => s.Iter % 2 == 1).ToList();

            var msAll = new HashSet<int>(win.Select(s => s.Ms));
            var msEven = new HashSet<int>(winEven.Select(s => s.Ms));
            var msOdd = new HashSet<int>(winOdd.Select(s => s.Ms));

            string msClass;
            if (msAll.Count == 1)
            {
                int singleMs = msAll.First();
                if (singleMs == 0) { cntConstOpen++; msClass = "CONST_OPEN(0)"; }
                else { cntConstActive++; msClass = "CONST_ACTIVE(" + singleMs + ")"; }
            }
            else if (msEven.Count == 1 && msOdd.Count == 1 && msEven.First() != msOdd.First())
            {
                cntAltStatus++;
                msClass = string.Format("ALT_2CYCLE(even={0},odd={1})", msEven.First(), msOdd.First());
            }
            else
            {
                cntMixedStatus++;
                msClass = "MIXED_STATUS";
            }

            // Surface classification: active samples only (ms > 0)
            var activeWin = win.Where(s => s.Ms > 0).ToList();
            var surfAll = new HashSet<string>(win.Select(s => s.El + "/" + s.Side));
            if (activeWin.Count == 0)
            {
                // Open node: excluded from active-surface alternation, but audit if its paired surface moved
                if (surfAll.Count > 1)
                {
                    cntOpenSurfChanged++;
                    openSurfChangedContacts.Add(string.Format("{0} (open ms=0, surfaces=[{1}])", ckey, string.Join(",", surfAll.OrderBy(x => x).ToArray())));
                }
            }
            else
            {
                activeContacts.Add(ckey);
                var actSurfAll = new HashSet<string>(activeWin.Select(s => s.El + "/" + s.Side));
                var actEvenSurf = new HashSet<string>(winEven.Where(s => s.Ms > 0).Select(s => s.El + "/" + s.Side));
                var actOddSurf = new HashSet<string>(winOdd.Where(s => s.Ms > 0).Select(s => s.El + "/" + s.Side));

                string surfClass;
                if (actSurfAll.Count == 1)
                {
                    cntActiveConstSurf++;
                    surfClass = "CONST_SURF(" + actSurfAll.First() + ")";
                }
                else if (actEvenSurf.Count == 1 && actOddSurf.Count == 1 && actEvenSurf.First() != actOddSurf.First()
                         && winEven.All(s => s.Ms > 0) && winOdd.All(s => s.Ms > 0))
                {
                    cntActiveAltSurf++;
                    surfClass = string.Format("ALT_ACTIVE_SURF(even={0},odd={1})", actEvenSurf.First(), actOddSurf.First());
                    altSurfContacts.Add(ckey);
                }
                else
                {
                    cntActiveMixedSurf++;
                    surfClass = "MIXED_ACTIVE_SURF";
                }

                double eMin = winEven.Min(s => s.Nf), eMax = winEven.Max(s => s.Nf), eMean = winEven.Average(s => s.Nf);
                double oMin = winOdd.Min(s => s.Nf), oMax = winOdd.Max(s => s.Nf), oMean = winOdd.Average(s => s.Nf);
                sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                    "  ACTIVE {0,-15} status={1,-18} surf={2,-32} | even_nf=[{3:F6},{4:F6}] mean={5:F6} | odd_nf=[{6:F6},{7:F6}] mean={8:F6}",
                    ckey, msClass, surfClass, eMin, eMax, eMean, oMin, oMax, oMean));
            }
        }

        sb2.AppendLine("-- Classification summary across all 108 contacts (iters 4..30) --");
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Status: const_open={0}, const_active={1}, alt_2cycle_status={2}, mixed_status={3} (sum={4})",
            cntConstOpen, cntConstActive, cntAltStatus, cntMixedStatus,
            cntConstOpen + cntConstActive + cntAltStatus + cntMixedStatus));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Active paired surface (excluding ms=0 open nodes): const={0}, alt_2cycle={1}, mixed={2} (sum={3})",
            cntActiveConstSurf, cntActiveAltSurf, cntActiveMixedSurf,
            cntActiveConstSurf + cntActiveAltSurf + cntActiveMixedSurf));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Open nodes (ms=0 throughout 4..30) whose projected (el/side) changed (excluded from active-surface alternation): {0}",
            cntOpenSurfChanged));
        foreach (string s in openSurfChangedContacts) sb2.AppendLine("    " + s);

        File.WriteAllText(Path.Combine(outDir, "blind_step4_classification.txt"), sb2.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 3: Detailed table for alternating contact(s) + full iter 0..30 trace
        // ============================================================
        var sb3 = new StringBuilder();
        sb3.AppendLine("============================================================");
        sb3.AppendLine("STEP 4 ALTERNATING CONTACT DETAILED AUDIT (FULL PRECISION)");
        sb3.AppendLine("============================================================");
        sb3.AppendLine("Count of active-surface alternating contacts (iters 4..30): " + altSurfContacts.Count);

        foreach (string ckey in altSurfContacts)
        {
            var all = samplesByContact[ckey].OrderBy(s => s.Iter).ToList();
            var win = all.Where(s => s.Iter >= 4 && s.Iter <= 30).ToList();
            var even = win.Where(s => s.Iter % 2 == 0).ToList();
            var odd = win.Where(s => s.Iter % 2 == 1).ToList();

            sb3.AppendLine("------------------------------------------------------------");
            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "Contact: {0} (pair={1}, node_id={2}, x={3:G17}, y={4:G17})",
                ckey, all[0].Pair, all[0].NodeId, all[0].X, all[0].Y));

            var evenResDistinct = new HashSet<string>(even.Select(s => s.ResStr));
            var oddResDistinct = new HashSet<string>(odd.Select(s => s.ResStr));
            var evenMsDistinct = new HashSet<int>(even.Select(s => s.Ms));
            var oddMsDistinct = new HashSet<int>(odd.Select(s => s.Ms));
            var evenSurfDistinct = new HashSet<string>(even.Select(s => s.El + " / side " + s.Side));
            var oddSurfDistinct = new HashSet<string>(odd.Select(s => s.El + " / side " + s.Side));

            double eMin = even.Min(s => s.Nf), eMax = even.Max(s => s.Nf), eMean = even.Average(s => s.Nf);
            double oMin = odd.Min(s => s.Nf), oMax = odd.Max(s => s.Nf), oMean = odd.Average(s => s.Nf);

            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  EVEN (iters 4,6..30; n={0}): status=[{1}], target_el+1/side=[{2}], global_|R|=[{3}]",
                even.Count,
                string.Join(",", evenMsDistinct.Select(x => x.ToString(CultureInfo.InvariantCulture)).ToArray()),
                string.Join(",", evenSurfDistinct.ToArray()),
                string.Join(",", evenResDistinct.ToArray())));
            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "    node_nf (N/m): min={0:G17}, max={1:G17}, spread={2:E6}, mean={3:G17}",
                eMin, eMax, eMax - eMin, eMean));

            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  ODD  (iters 5,7..29; n={0}): status=[{1}], target_el+1/side=[{2}], global_|R|=[{3}]",
                odd.Count,
                string.Join(",", oddMsDistinct.Select(x => x.ToString(CultureInfo.InvariantCulture)).ToArray()),
                string.Join(",", oddSurfDistinct.ToArray()),
                string.Join(",", oddResDistinct.ToArray())));
            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "    node_nf (N/m): min={0:G17}, max={1:G17}, spread={2:E6}, mean={3:G17}",
                oMin, oMax, oMax - oMin, oMean));

            sb3.AppendLine("  Full Step 4 trajectory (iters 0..30):");
            sb3.AppendLine("  iter | parity | ms | el+1 | side | node_nf (N/m)          | global_solver_|R|");
            foreach (var s in all)
            {
                string par = (s.Iter < 4) ? "pre " : ((s.Iter % 2 == 0) ? "even" : "odd ");
                sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                    "  {0,4} | {1}   | {2,2} | {3,4} | {4,4} | {5,22:G17} | {6}",
                    s.Iter, par, s.Ms, s.El, s.Side, s.Nf, s.ResStr));
            }
        }

        // Also summarize ALL other active contacts' even vs odd normal force spread
        sb3.AppendLine("------------------------------------------------------------");
        sb3.AppendLine("All active contacts on Step 4 (iters 4..30) — even vs odd normal force detail:");
        foreach (string ckey in activeContacts)
        {
            var win = samplesByContact[ckey].Where(s => s.Iter >= 4 && s.Iter <= 30).ToList();
            var even = win.Where(s => s.Iter % 2 == 0).ToList();
            var odd = win.Where(s => s.Iter % 2 == 1).ToList();
            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  {0,-15} ms={1} el+1/side={2}..{3} | even_mean={4:G17} (min={5:G17}, max={6:G17}) | odd_mean={7:G17} (min={8:G17}, max={9:G17})",
                ckey,
                string.Join("/", new HashSet<int>(win.Select(s => s.Ms)).OrderBy(x => x).Select(x => x.ToString(CultureInfo.InvariantCulture)).ToArray()),
                even[0].El + "/" + even[0].Side, odd[0].El + "/" + odd[0].Side,
                even.Average(s => s.Nf), even.Min(s => s.Nf), even.Max(s => s.Nf),
                odd.Average(s => s.Nf), odd.Min(s => s.Nf), odd.Max(s => s.Nf)));
        }

        File.WriteAllText(Path.Combine(outDir, "blind_step4_alternating_detail.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
