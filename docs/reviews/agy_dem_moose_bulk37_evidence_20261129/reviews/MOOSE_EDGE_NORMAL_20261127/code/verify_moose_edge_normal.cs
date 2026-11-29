using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseEdgeNormalBlindVerifier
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

    private class Geom557Sample
    {
        public int Iter;
        public int El;
        public int Side;
        public int Ms;
        public double Nf;
        public double Px;
        public double Py;
        public double Nx;
        public double Ny;
        public double NormLenErr;
        public double RefX;
        public double RefY;
        public string ResStr;
        public double ResVal;
    }

    private class RunGeomStats
    {
        public string Label;
        public List<Geom557Sample> Samples;
        public int Missing;
        public int Dup;
        public int NonFinite;
        public int ZeroProj;
        public int VsInside2Mis;
        public double MaxNormErrAll;
        public double MaxNormErr4To30;

        public int EvenCount;
        public int OddCount;
        public int WithinEvenPairs;
        public int WithinOddPairs;
        public int CrossPairs;

        public double WithinEvenMaxDist;
        public double WithinOddMaxDist;
        public double CrossMinDist;
        public double CrossMaxDist;
        public bool DistSeparated;

        public double WithinEvenMaxAng;
        public double WithinOddMaxAng;
        public double CrossMinAng;
        public double CrossMaxAng;
        public bool AngSeparated;

        public double EvenNfMin, EvenNfMax, EvenNfMean;
        public double OddNfMin, OddNfMax, OddNfMean;
        public double MeanNfAbsDiff;

        public double EvenResMin, EvenResMax;
        public double OddResMin, OddResMax;
        public double CrossResDiffMin, CrossResDiffMax;
        public double ConsecResDiffMin, ConsecResDiffMax;
        public string LastResStr;
        public double LastResVal;
        public List<string> EvenResDistinct;
        public List<string> OddResDistinct;
    }

    private static double Dist2D(Geom557Sample a, Geom557Sample b)
    {
        double dx = a.Px - b.Px;
        double dy = a.Py - b.Py;
        return Math.Sqrt(dx * dx + dy * dy);
    }

    private static double DirectedAngleRad(Geom557Sample a, Geom557Sample b)
    {
        double crossAbs = Math.Abs(a.Nx * b.Ny - a.Ny * b.Nx);
        double dot = a.Nx * b.Nx + a.Ny * b.Ny;
        return Math.Atan2(crossAbs, dot);
    }

    private static RunGeomStats AnalyzeRun557(string label, string runDir, SolverStepInfo step4Log)
    {
        var st = new RunGeomStats();
        st.Label = label;
        st.Samples = new List<Geom557Sample>();
        string traceDir = Path.Combine(runDir, "trace");

        var iterResStr = new Dictionary<int, string>();
        var iterResVal = new Dictionary<int, double>();
        for (int i = 0; i < step4Log.NlIterIndices.Count; i++)
        {
            iterResStr[step4Log.NlIterIndices[i]] = step4Log.NlResidualStrs[i];
            iterResVal[step4Log.NlIterIndices[i]] = step4Log.NlResidualVals[i];
        }

        var seen = new HashSet<int>();
        for (int it = 0; it <= 30; it++)
        {
            string gPath = Path.Combine(traceDir, string.Format(CultureInfo.InvariantCulture, "contact_geometry557_0004_{0:D4}.csv", it));
            if (!File.Exists(gPath)) { st.Missing++; continue; }
            CsvTable tg = ReadCsv(gPath);

            string i2Path = Path.Combine(traceDir, string.Format(CultureInfo.InvariantCulture, "contact_inside_2_nodes_0004_{0:D4}.csv", it));
            CsvTable ti2 = ReadCsv(i2Path);
            double[] i2Row = null;
            foreach (double[] r in ti2.Rows) if ((int)Math.Round(r[ti2.ColIndex["id"]]) == 557) { i2Row = r; break; }

            int found = 0;
            foreach (double[] r in tg.Rows)
            {
                if ((int)Math.Round(r[tg.ColIndex["id"]]) != 557) continue;
                found++;
                if (found > 1 || !seen.Add(it)) st.Dup++;
                foreach (double v in r) if (double.IsNaN(v) || double.IsInfinity(v)) st.NonFinite++;

                int el = (int)Math.Round(r[tg.ColIndex["el_inside_2"]]);
                int side = (int)Math.Round(r[tg.ColIndex["side_inside_2"]]);
                int ms = (int)Math.Round(r[tg.ColIndex["ms_inside_2"]]);
                double nf = r[tg.ColIndex["nf_inside_2"]];
                double px = r[tg.ColIndex["p557_x"]];
                double py = r[tg.ColIndex["p557_y"]];
                double nx = r[tg.ColIndex["n557_x"]];
                double ny = r[tg.ColIndex["n557_y"]];
                double rx = r[tg.ColIndex["x"]];
                double ry = r[tg.ColIndex["y"]];

                if (el <= 0) st.ZeroProj++;
                double nerr = Math.Abs(Math.Sqrt(nx * nx + ny * ny) - 1.0);
                if (nerr > st.MaxNormErrAll) st.MaxNormErrAll = nerr;
                if (it >= 4 && it <= 30 && nerr > st.MaxNormErr4To30) st.MaxNormErr4To30 = nerr;

                if (i2Row == null ||
                    el != (int)Math.Round(i2Row[ti2.ColIndex["el_inside_2"]]) ||
                    side != (int)Math.Round(i2Row[ti2.ColIndex["side_inside_2"]]) ||
                    ms != (int)Math.Round(i2Row[ti2.ColIndex["ms_inside_2"]]) ||
                    nf != i2Row[ti2.ColIndex["nf_inside_2"]])
                    st.VsInside2Mis++;

                st.Samples.Add(new Geom557Sample {
                    Iter = it, El = el, Side = side, Ms = ms, Nf = nf,
                    Px = px, Py = py, Nx = nx, Ny = ny, NormLenErr = nerr,
                    RefX = rx, RefY = ry, ResStr = iterResStr[it], ResVal = iterResVal[it]
                });
            }
            if (found == 0) st.Missing++;
        }

        var win = st.Samples.Where(s => s.Iter >= 4 && s.Iter <= 30).OrderBy(s => s.Iter).ToList();
        var even = win.Where(s => s.Iter % 2 == 0).ToList();
        var odd = win.Where(s => s.Iter % 2 == 1).ToList();
        st.EvenCount = even.Count;
        st.OddCount = odd.Count;

        for (int i = 0; i < even.Count; i++)
        {
            for (int j = i + 1; j < even.Count; j++)
            {
                st.WithinEvenPairs++;
                st.WithinEvenMaxDist = Math.Max(st.WithinEvenMaxDist, Dist2D(even[i], even[j]));
                st.WithinEvenMaxAng = Math.Max(st.WithinEvenMaxAng, DirectedAngleRad(even[i], even[j]));
            }
        }
        for (int i = 0; i < odd.Count; i++)
        {
            for (int j = i + 1; j < odd.Count; j++)
            {
                st.WithinOddPairs++;
                st.WithinOddMaxDist = Math.Max(st.WithinOddMaxDist, Dist2D(odd[i], odd[j]));
                st.WithinOddMaxAng = Math.Max(st.WithinOddMaxAng, DirectedAngleRad(odd[i], odd[j]));
            }
        }
        st.CrossMinDist = double.PositiveInfinity;
        st.CrossMinAng = double.PositiveInfinity;
        st.CrossResDiffMin = double.PositiveInfinity;
        foreach (var e in even)
        {
            foreach (var o in odd)
            {
                st.CrossPairs++;
                double d = Dist2D(e, o);
                double a = DirectedAngleRad(e, o);
                double rd = Math.Abs(e.ResVal - o.ResVal);
                if (d < st.CrossMinDist) st.CrossMinDist = d;
                if (d > st.CrossMaxDist) st.CrossMaxDist = d;
                if (a < st.CrossMinAng) st.CrossMinAng = a;
                if (a > st.CrossMaxAng) st.CrossMaxAng = a;
                if (rd < st.CrossResDiffMin) st.CrossResDiffMin = rd;
                if (rd > st.CrossResDiffMax) st.CrossResDiffMax = rd;
            }
        }
        st.ConsecResDiffMin = double.PositiveInfinity;
        for (int i = 1; i < win.Count; i++)
        {
            double cd = Math.Abs(win[i].ResVal - win[i - 1].ResVal);
            if (cd < st.ConsecResDiffMin) st.ConsecResDiffMin = cd;
            if (cd > st.ConsecResDiffMax) st.ConsecResDiffMax = cd;
        }

        st.DistSeparated = (st.CrossMinDist > Math.Max(st.WithinEvenMaxDist, st.WithinOddMaxDist) + 1e-12);
        st.AngSeparated = (st.CrossMinAng > Math.Max(st.WithinEvenMaxAng, st.WithinOddMaxAng) + 1e-10);

        st.EvenNfMin = even.Min(s => s.Nf);
        st.EvenNfMax = even.Max(s => s.Nf);
        st.EvenNfMean = even.Average(s => s.Nf);
        st.OddNfMin = odd.Min(s => s.Nf);
        st.OddNfMax = odd.Max(s => s.Nf);
        st.OddNfMean = odd.Average(s => s.Nf);
        st.MeanNfAbsDiff = Math.Abs(st.OddNfMean - st.EvenNfMean);

        st.EvenResMin = even.Min(s => s.ResVal);
        st.EvenResMax = even.Max(s => s.ResVal);
        st.OddResMin = odd.Min(s => s.ResVal);
        st.OddResMax = odd.Max(s => s.ResVal);
        st.EvenResDistinct = new HashSet<string>(even.Select(s => s.ResStr)).OrderBy(x => x, StringComparer.Ordinal).ToList();
        st.OddResDistinct = new HashSet<string>(odd.Select(s => s.ResStr)).OrderBy(x => x, StringComparer.Ordinal).ToList();
        st.LastResStr = win[win.Count - 1].ResStr;
        st.LastResVal = win[win.Count - 1].ResVal;

        return st;
    }

    public static void Run(string blindZipDir, string outDir)
    {
        Directory.CreateDirectory(outDir);
        string baseDir = Path.Combine(blindZipDir, "baseline");
        string candDir = Path.Combine(blindZipDir, "candidate");
        string[] pairs = new string[] {
            "floor_0", "floor_1", "inside_0", "inside_1", "inside_2", "inside_3",
            "left_0", "left_1", "lid_0", "lid_1", "right_0", "right_1"
        };

        // ============================================================
        // PART 1: Integrity, deck diff, mesh/solver, exit status, 0..3 mini.csv
        // ============================================================
        var sb1 = new StringBuilder();
        sb1.AppendLine("============================================================");
        sb1.AppendLine("EDGE NORMAL BLIND AUDIT PART 1: INTEGRITY, DECK & STEPS 0..3");
        sb1.AppendLine("============================================================");

        int bOk = 0, bBad = 0;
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
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "blind_inputs.zip internal SHA256SUMS: ok={0}, bad={1}", bOk, bBad));

        // Exact line-by-line deck diff
        string[] baseLines = File.ReadAllLines(Path.Combine(baseDir, "mini.i"));
        string[] candLines = File.ReadAllLines(Path.Combine(candDir, "mini.i"));
        int pref = 0;
        while (pref < baseLines.Length && pref < candLines.Length && baseLines[pref] == candLines[pref]) pref++;
        int endB = baseLines.Length - 1, endC = candLines.Length - 1;
        while (endB >= pref && endC >= pref && baseLines[endB] == candLines[endC]) { endB--; endC--; }

        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.i baseline: {0} B ({1} lines), sha256={2}",
            new FileInfo(Path.Combine(baseDir, "mini.i")).Length, baseLines.Length, Sha256File(Path.Combine(baseDir, "mini.i"))));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.i candidate: {0} B ({1} lines), sha256={2}",
            new FileInfo(Path.Combine(candDir, "mini.i")).Length, candLines.Length, Sha256File(Path.Combine(candDir, "mini.i"))));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Deck exact diff: baseline lines [{0}..{1}], candidate lines [{2}..{3}] (context above: {4} / {5})",
            pref + 1, endB + 1, pref + 1, endC + 1,
            pref >= 2 ? baseLines[pref - 2].Trim() : "", pref >= 1 ? baseLines[pref - 1].Trim() : ""));
        for (int k = pref; k <= endB; k++) sb1.AppendLine("  - base[" + (k + 1) + "]: " + baseLines[k]);
        for (int k = pref; k <= endC; k++) sb1.AppendLine("  + cand[" + (k + 1) + "]: " + candLines[k]);

        // Verify enclosing block of added line
        string curTop = "", curSub = "";
        for (int k = 0; k <= pref; k++)
        {
            string ln = candLines[k];
            if (ln.StartsWith("[") && ln.EndsWith("]") && ln != "[]") curTop = ln;
            else if (ln.StartsWith("  [") && ln.EndsWith("]") && ln.Trim() != "[]") curSub = ln.Trim();
        }
        sb1.AppendLine("  Enclosing block of added line: " + curTop + " -> " + curSub);

        bool meshEq = BytesEqual(File.ReadAllBytes(Path.Combine(baseDir, "mini.msh")),
                                 File.ReadAllBytes(Path.Combine(candDir, "mini.msh")));
        string baseBin = File.ReadAllText(Path.Combine(baseDir, "solver.sha256")).Trim();
        string candBin = File.ReadAllText(Path.Combine(candDir, "solver.sha256")).Trim();
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.msh byte-identical: {0} ({1} B, sha256={2})",
            meshEq, new FileInfo(Path.Combine(candDir, "mini.msh")).Length, Sha256File(Path.Combine(candDir, "mini.msh"))));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "solver.sha256 identical: {0} ({1})", baseBin == candBin, candBin));

        // 0..3 steps mini.csv (4 rows x 12 contact pairs = 48 reaction cells)
        CsvTable csvBase = ReadCsv(Path.Combine(baseDir, "mini.csv"));
        CsvTable csvCand = ReadCsv(Path.Combine(candDir, "mini.csv"));
        bool csvByteEq = BytesEqual(File.ReadAllBytes(Path.Combine(baseDir, "mini.csv")),
                                    File.ReadAllBytes(Path.Combine(candDir, "mini.csv")));
        int totalForceCells = 0, exactZeroCells = 0;
        double maxTimeD = 0.0, maxLidYD = 0.0, maxForceD = 0.0, minSignedD = 0.0, maxSignedD = 0.0;
        for (int r = 0; r < csvBase.Rows.Count; r++)
        {
            maxTimeD = Math.Max(maxTimeD, Math.Abs(csvCand.Rows[r][csvCand.ColIndex["time"]] - csvBase.Rows[r][csvBase.ColIndex["time"]]));
            maxLidYD = Math.Max(maxLidYD, Math.Abs(csvCand.Rows[r][csvCand.ColIndex["lid_y"]] - csvBase.Rows[r][csvBase.ColIndex["lid_y"]]));
            foreach (string p in pairs)
            {
                totalForceCells++;
                double sd = csvCand.Rows[r][csvCand.ColIndex[p]] - csvBase.Rows[r][csvBase.ColIndex[p]];
                if (sd == 0.0) exactZeroCells++;
                if (sd < minSignedD) minSignedD = sd;
                if (sd > maxSignedD) maxSignedD = sd;
                if (Math.Abs(sd) > maxForceD) maxForceD = Math.Abs(sd);
            }
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.csv (converged steps 0..3): rows={0}, byte_identical={1}, force_cells={2} (exact_zero_delta={3})",
            csvCand.Rows.Count, csvByteEq, totalForceCells, exactZeroCells));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  max_time_diff={0:E6}, max_lid_y_diff={1:E6}, signed_force_delta_range=[{2:E6}, {3:E6}], max_abs_force_diff={4:E6} N/m",
            maxTimeD, maxLidYD, minSignedD, maxSignedD, maxForceD));

        // Solver exit summary
        var logBase = ParseSolverLog(Path.Combine(baseDir, "solver.log"));
        var logCand = ParseSolverLog(Path.Combine(candDir, "solver.log"));
        int baseLastConv = logBase.Where(s => s.Converged).Max(s => s.StepNumber);
        int candLastConv = logCand.Where(s => s.Converged).Max(s => s.StepNumber);
        var baseS4 = logBase.First(s => s.StepNumber == 4);
        var candS4 = logCand.First(s => s.StepNumber == 4);
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Baseline  exit: last_completed={0}/32, failed_step={1}, code={2}, iters={3}, last_|R|={4}",
            baseLastConv, baseS4.StepNumber, baseS4.FailCode, baseS4.FailIterations, baseS4.NlResidualStrs.Last()));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Candidate exit: last_completed={0}/32, failed_step={1}, code={2}, iters={3}, last_|R|={4}",
            candLastConv, candS4.StepNumber, candS4.FailCode, candS4.FailIterations, candS4.NlResidualStrs.Last()));

        // Audit all 108 tracked contacts on candidate Step 4 iters 4..30 to check if any other contact alternates
        int cOpen = 0, cConstAct = 0, cAltMs = 0, cMixMs = 0, cActConstSurf = 0, cActAltSurf = 0, cActMixSurf = 0;
        var candAltList = new List<string>();
        string candTraceDir = Path.Combine(candDir, "trace");
        foreach (string p in pairs)
        {
            var byNode = new Dictionary<int, List<Tuple<int, int, int, int>>>();
            for (int it = 4; it <= 30; it++)
            {
                string fn = Path.Combine(candTraceDir, string.Format(CultureInfo.InvariantCulture, "contact_{0}_nodes_0004_{1:D4}.csv", p, it));
                CsvTable t = ReadCsv(fn);
                int iId = t.ColIndex["id"], iMs = t.ColIndex["ms_" + p], iEl = t.ColIndex["el_" + p], iSide = t.ColIndex["side_" + p];
                foreach (double[] row in t.Rows)
                {
                    int nid = (int)Math.Round(row[iId]);
                    if (!byNode.ContainsKey(nid)) byNode[nid] = new List<Tuple<int, int, int, int>>();
                    byNode[nid].Add(Tuple.Create(it, (int)Math.Round(row[iMs]), (int)Math.Round(row[iEl]), (int)Math.Round(row[iSide])));
                }
            }
            foreach (var kv in byNode)
            {
                var msSet = new HashSet<int>(kv.Value.Select(x => x.Item2));
                if (msSet.Count == 1)
                {
                    if (msSet.First() == 0) cOpen++; else cConstAct++;
                }
                else
                {
                    var eMs = new HashSet<int>(kv.Value.Where(x => x.Item1 % 2 == 0).Select(x => x.Item2));
                    var oMs = new HashSet<int>(kv.Value.Where(x => x.Item1 % 2 == 1).Select(x => x.Item2));
                    if (eMs.Count == 1 && oMs.Count == 1) cAltMs++; else cMixMs++;
                }
                var act = kv.Value.Where(x => x.Item2 > 0).ToList();
                if (act.Count > 0)
                {
                    var sAll = new HashSet<string>(act.Select(x => x.Item3 + "/" + x.Item4));
                    if (sAll.Count == 1) cActConstSurf++;
                    else
                    {
                        var eS = new HashSet<string>(kv.Value.Where(x => x.Item1 % 2 == 0 && x.Item2 > 0).Select(x => x.Item3 + "/" + x.Item4));
                        var oS = new HashSet<string>(kv.Value.Where(x => x.Item1 % 2 == 1 && x.Item2 > 0).Select(x => x.Item3 + "/" + x.Item4));
                        if (eS.Count == 1 && oS.Count == 1 && eS.First() != oS.First())
                        {
                            cActAltSurf++;
                            candAltList.Add(string.Format("{0}:{1} (even={2}, odd={3})", p, kv.Key, eS.First(), oS.First()));
                        }
                        else cActMixSurf++;
                    }
                }
            }
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Candidate 108-contact Step 4 (4..30) audit: status(open={0}, const_act={1}, alt={2}, mix={3}); active_surf(const={4}, alt={5}, mix={6})",
            cOpen, cConstAct, cAltMs, cMixMs, cActConstSurf, cActAltSurf, cActMixSurf));
        foreach (string s in candAltList) sb1.AppendLine("  Candidate alternating active surface: " + s);

        File.WriteAllText(Path.Combine(outDir, "blind_edge_integrity_steps03.txt"), sb1.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 2 & 3: Node 557 full Step 4 trace (0..30) & 4..30 comparison
        // ============================================================
        RunGeomStats bStats = AnalyzeRun557("BASELINE", baseDir, baseS4);
        RunGeomStats cStats = AnalyzeRun557("CANDIDATE", candDir, candS4);

        var sb2 = new StringBuilder();
        sb2.AppendLine("============================================================");
        sb2.AppendLine("EDGE NORMAL BLIND AUDIT PART 2: NODE 557 STEP 4 (0..30) TABLE");
        sb2.AppendLine("============================================================");

        int msMatchAll = 0, msMatch4To30 = 0, facetMatchAll = 0, facetMatch4To30 = 0;
        var msDiffIters = new List<int>();
        for (int i = 0; i < 31; i++)
        {
            var bs = bStats.Samples[i];
            var cs = cStats.Samples[i];
            if (bs.Ms == cs.Ms)
            {
                msMatchAll++;
                if (bs.Iter >= 4) msMatch4To30++;
            }
            else msDiffIters.Add(bs.Iter);
            if (bs.El == cs.El && bs.Side == cs.Side)
            {
                facetMatchAll++;
                if (bs.Iter >= 4) facetMatch4To30++;
            }
        }
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Baseline  node 557: rows={0}/31, missing={1}, dup={2}, non_finite={3}, zero_proj={4}, vs_inside2_mis={5}, max_norm_err(0..30)={6:E6}, (4..30)={7:E6}",
            bStats.Samples.Count, bStats.Missing, bStats.Dup, bStats.NonFinite, bStats.ZeroProj, bStats.VsInside2Mis, bStats.MaxNormErrAll, bStats.MaxNormErr4To30));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Candidate node 557: rows={0}/31, missing={1}, dup={2}, non_finite={3}, zero_proj={4}, vs_inside2_mis={5}, max_norm_err(0..30)={6:E6}, (4..30)={7:E6}",
            cStats.Samples.Count, cStats.Missing, cStats.Dup, cStats.NonFinite, cStats.ZeroProj, cStats.VsInside2Mis, cStats.MaxNormErrAll, cStats.MaxNormErr4To30));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Baseline vs Candidate node 557 agreement: status_match(0..30)={0}/31, status_match(4..30)={1}/27, facet_match(0..30)={2}/31, facet_match(4..30)={3}/27, status_diff_iters=[{4}]",
            msMatchAll, msMatch4To30, facetMatchAll, facetMatch4To30,
            string.Join(",", msDiffIters.Select(x => x.ToString(CultureInfo.InvariantCulture)).ToArray())));
        sb2.AppendLine("CANDIDATE Step 4 (0..30) node 557 direct join:");
        sb2.AppendLine("iter | ms | el+1 | side | nf (N/m)              | p557_x (m)            | p557_y (m)            | n557_x                | n557_y                 | |n|-1      | |R|");
        foreach (var s in cStats.Samples)
        {
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0,4} | {1,2} | {2,4} | {3,4} | {4,21:G17} | {5,21:G17} | {6,21:G17} | {7,21:G17} | {8,22:G17} | {9,10:E2} | {10}",
                s.Iter, s.Ms, s.El, s.Side, s.Nf, s.Px, s.Py, s.Nx, s.Ny, s.NormLenErr, s.ResStr));
        }
        File.WriteAllText(Path.Combine(outDir, "blind_edge_node557_table.txt"), sb2.ToString(), new UTF8Encoding(false));

        // PART 3: Side-by-side 4..30 statistics
        double rad2deg = 180.0 / Math.PI;
        var sb3 = new StringBuilder();
        sb3.AppendLine("============================================================");
        sb3.AppendLine("EDGE NORMAL BLIND AUDIT PART 3: 4..30 SEPARATION & RESIDUALS");
        sb3.AppendLine("============================================================");

        foreach (var st in new RunGeomStats[] { bStats, cStats })
        {
            sb3.AppendLine("------------------------------------------------------------");
            sb3.AppendLine("RUN: " + st.Label);
            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Counts: even={0} (within={1}), odd={2} (within={3}), cross={4}",
                st.EvenCount, st.WithinEvenPairs, st.OddCount, st.WithinOddPairs, st.CrossPairs));
            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Projection distance (m): within_even_max={0:G17}, within_odd_max={1:G17}, cross_min={2:G17} ({3:G17} um), cross_max={4:G17} ({5:G17} um), separated(1e-12 m)={6}",
                st.WithinEvenMaxDist, st.WithinOddMaxDist, st.CrossMinDist, st.CrossMinDist * 1e6, st.CrossMaxDist, st.CrossMaxDist * 1e6, st.DistSeparated));
            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Directed normal angle (atan2): within_even_max={0:G17} rad ({1:G17} deg), within_odd_max={2:G17} rad ({3:G17} deg)",
                st.WithinEvenMaxAng, st.WithinEvenMaxAng * rad2deg, st.WithinOddMaxAng, st.WithinOddMaxAng * rad2deg));
            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Directed normal angle cross:   min={0:G17} rad ({1:G17} deg), max={2:G17} rad ({3:G17} deg), separated(1e-10 rad)={4}",
                st.CrossMinAng, st.CrossMinAng * rad2deg, st.CrossMaxAng, st.CrossMaxAng * rad2deg, st.AngSeparated));
            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Node 557 normal force (N/m): even=[{0:G17}, {1:G17}] mean={2:G17} | odd=[{3:G17}, {4:G17}] mean={5:G17} | |odd_mean - even_mean|={6:G17}",
                st.EvenNfMin, st.EvenNfMax, st.EvenNfMean, st.OddNfMin, st.OddNfMax, st.OddNfMean, st.MeanNfAbsDiff));
            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Global printed |R| (4..30): even=[{0:G17}, {1:G17}] distinct=[{2}] | odd=[{3:G17}, {4:G17}] distinct=[{5}]",
                st.EvenResMin, st.EvenResMax, string.Join(",", st.EvenResDistinct.ToArray()),
                st.OddResMin, st.OddResMax, string.Join(",", st.OddResDistinct.ToArray())));
            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Global |R| cross diff (182 pairs)=[{0:G17}, {1:G17}] | consec diff (26 steps)=[{2:G17}, {3:G17}] | last |R| (iter 30)={4} ({5:G17})",
                st.CrossResDiffMin, st.CrossResDiffMax, st.ConsecResDiffMin, st.ConsecResDiffMax, st.LastResStr, st.LastResVal));
        }

        sb3.AppendLine("------------------------------------------------------------");
        sb3.AppendLine("COMPARISON RATIOS (CANDIDATE vs BASELINE, ITERS 4..30):");
        double angRedPct = (1.0 - cStats.CrossMinAng / bStats.CrossMinAng) * 100.0;
        double angMaxRedPct = (1.0 - cStats.CrossMaxAng / bStats.CrossMaxAng) * 100.0;
        double nfDiffRedPct = (1.0 - cStats.MeanNfAbsDiff / bStats.MeanNfAbsDiff) * 100.0;
        double lastResRatio = cStats.LastResVal / bStats.LastResVal;
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Cross-min normal angle reduction: {0:F6}% (from {1:F6} deg to {2:F6} deg); cross-max reduction: {3:F6}%",
            angRedPct, bStats.CrossMinAng * rad2deg, cStats.CrossMinAng * rad2deg, angMaxRedPct));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Mean normal-force delta reduction: {0:F6}% (from {1:G17} to {2:G17} N/m)",
            nfDiffRedPct, bStats.MeanNfAbsDiff, cStats.MeanNfAbsDiff));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Global residual oscillation width: baseline={0:G17} vs candidate cross=[{1:G17}, {2:G17}] (consec=[{3:G17}, {4:G17}])",
            bStats.CrossResDiffMax, cStats.CrossResDiffMin, cStats.CrossResDiffMax, cStats.ConsecResDiffMin, cStats.ConsecResDiffMax));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Global residual magnitude (iter 30): baseline={0} -> candidate={1} (ratio={2:F6}x, +{3:F4}%)",
            bStats.LastResStr, cStats.LastResStr, lastResRatio, (lastResRatio - 1.0) * 100.0));

        File.WriteAllText(Path.Combine(outDir, "blind_edge_separation_compare.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
