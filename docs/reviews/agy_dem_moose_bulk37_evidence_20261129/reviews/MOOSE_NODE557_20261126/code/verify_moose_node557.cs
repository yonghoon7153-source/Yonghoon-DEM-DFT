using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseNode557BlindVerifier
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
        public int NodeId;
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

    public static void Run(string blindZipDir, string outDir)
    {
        Directory.CreateDirectory(outDir);
        string curDir = Path.Combine(blindZipDir, "current");
        string baseDir = Path.Combine(blindZipDir, "baseline");
        string[] pairs = new string[] {
            "floor_0", "floor_1", "inside_0", "inside_1", "inside_2", "inside_3",
            "left_0", "left_1", "lid_0", "lid_1", "right_0", "right_1"
        };

        // ============================================================
        // PART 1: Blind integrity, deck/mesh/solver, 0..3 steps, Step 4 3,348-row match
        // ============================================================
        var sb1 = new StringBuilder();
        sb1.AppendLine("============================================================");
        sb1.AppendLine("NODE 557 BLIND AUDIT PART 1: INTEGRITY & BASELINE REPRO CHECK");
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

        // Deck prefix, mesh, solver
        byte[] baseI = File.ReadAllBytes(Path.Combine(baseDir, "mini.i"));
        byte[] curI = File.ReadAllBytes(Path.Combine(curDir, "mini.i"));
        bool prefixOk = (curI.Length >= baseI.Length);
        if (prefixOk)
        {
            for (int i = 0; i < baseI.Length; i++) if (curI[i] != baseI[i]) { prefixOk = false; break; }
        }
        string appended = Encoding.UTF8.GetString(curI, baseI.Length, curI.Length - baseI.Length);
        var appBlocks = new List<string>();
        foreach (string ln in appended.Split(new char[] { '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries))
        {
            if (ln.StartsWith("[") && ln.EndsWith("]") && ln != "[]") appBlocks.Add(ln);
        }
        bool meshEq = BytesEqual(File.ReadAllBytes(Path.Combine(baseDir, "mini.msh")),
                                 File.ReadAllBytes(Path.Combine(curDir, "mini.msh")));
        string baseBin = File.ReadAllText(Path.Combine(baseDir, "solver.sha256")).Trim();
        string curBin = File.ReadAllText(Path.Combine(curDir, "solver.sha256")).Trim();

        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Input prefix byte-identical: {0} (baseline={1} B, current={2} B, appended={3} B)",
            prefixOk, baseI.Length, curI.Length, curI.Length - baseI.Length));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  baseline mini.i sha256={0}", Sha256File(Path.Combine(baseDir, "mini.i"))));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  current  mini.i sha256={0}", Sha256File(Path.Combine(curDir, "mini.i"))));
        sb1.AppendLine("  appended top-level blocks: " + string.Join(", ", appBlocks.ToArray()));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Mesh byte-identical: {0} ({1} B, sha256={2})",
            meshEq, new FileInfo(Path.Combine(curDir, "mini.msh")).Length, Sha256File(Path.Combine(curDir, "mini.msh"))));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Solver sha256 identical: {0} ({1})", baseBin == curBin, curBin));

        // 0..3 steps mini.csv
        CsvTable csvBase = ReadCsv(Path.Combine(baseDir, "mini.csv"));
        CsvTable csvCur = ReadCsv(Path.Combine(curDir, "mini.csv"));
        bool csvByteEq = BytesEqual(File.ReadAllBytes(Path.Combine(baseDir, "mini.csv")),
                                    File.ReadAllBytes(Path.Combine(curDir, "mini.csv")));
        double maxTimeD = 0.0, maxLidYD = 0.0, maxForceD = 0.0;
        for (int r = 0; r < csvBase.Rows.Count; r++)
        {
            maxTimeD = Math.Max(maxTimeD, Math.Abs(csvCur.Rows[r][csvCur.ColIndex["time"]] - csvBase.Rows[r][csvBase.ColIndex["time"]]));
            maxLidYD = Math.Max(maxLidYD, Math.Abs(csvCur.Rows[r][csvCur.ColIndex["lid_y"]] - csvBase.Rows[r][csvBase.ColIndex["lid_y"]]));
            foreach (string p in pairs)
                maxForceD = Math.Max(maxForceD, Math.Abs(csvCur.Rows[r][csvCur.ColIndex[p]] - csvBase.Rows[r][csvBase.ColIndex[p]]));
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.csv (steps 0..3): rows={0}, byte_identical={1}, max_time_diff={2:E6}, max_lid_y_diff={3:E6}, max_12force_diff={4:E6} N/m",
            csvCur.Rows.Count, csvByteEq, maxTimeD, maxLidYD, maxForceD));

        // solver.log step 4 residuals
        var logBase = ParseSolverLog(Path.Combine(baseDir, "solver.log"));
        var logCur = ParseSolverLog(Path.Combine(curDir, "solver.log"));
        var baseS4 = logBase.First(s => s.StepNumber == 4);
        var curS4 = logCur.First(s => s.StepNumber == 4);
        int resStrEq = 0;
        double maxResD = 0.0;
        for (int i = 0; i < Math.Min(baseS4.NlResidualVals.Count, curS4.NlResidualVals.Count); i++)
        {
            if (curS4.NlResidualStrs[i] == baseS4.NlResidualStrs[i]) resStrEq++;
            maxResD = Math.Max(maxResD, Math.Abs(curS4.NlResidualVals[i] - baseS4.NlResidualVals[i]));
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "solver.log step 4: base={0}({1}), cur={2}({3}), exact_str_matches={4}/31, max_abs_diff={5:E6} (tol 0.001)",
            baseS4.FailCode, baseS4.FailIterations, curS4.FailCode, curS4.FailIterations, resStrEq, maxResD));

        // Steps 1..3 last iter node sum vs TIMESTEP_END mini.csv
        string curTrace = Path.Combine(curDir, "trace");
        string baseTrace = Path.Combine(baseDir, "trace");
        double maxAnchorD = 0.0;
        string maxAnchorWhere = "NONE";
        for (int s = 1; s <= 3; s++)
        {
            int lastIt = logCur.First(x => x.StepNumber == s).NlIterIndices.Last();
            foreach (string p in pairs)
            {
                string fn = string.Format(CultureInfo.InvariantCulture, "contact_{0}_nodes_{1:D4}_{2:D4}.csv", p, s, lastIt);
                CsvTable tc = ReadCsv(Path.Combine(curTrace, fn));
                double sum = 0.0;
                int iNf = tc.ColIndex["nf_" + p];
                foreach (double[] row in tc.Rows) sum += row[iNf];
                double endV = csvCur.Rows[s][csvCur.ColIndex[p]];
                double d = Math.Abs(sum - endV);
                if (d > maxAnchorD) { maxAnchorD = d; maxAnchorWhere = string.Format("step {0} iter {1} {2}", s, lastIt, p); }
            }
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Steps 1..3 last-iter node sum vs mini.csv: max_abs_diff={0:G17} ({0:E6}) N/m at {1}", maxAnchorD, maxAnchorWhere));

        // Compare ALL 3,348 Step 4 node samples (and 972 steps 1..3 samples) keyed by (step, iter, pair, node_id)
        int s4Rows = 0, s4MsMis = 0, s4ElMis = 0, s4SideMis = 0, s4CoordMis = 0, s4Miss = 0, s4Dup = 0;
        double s4MaxNfDiff = 0.0;
        string s4MaxNfWhere = "NONE";
        var s4Seen = new HashSet<string>();

        foreach (string p in pairs)
        {
            for (int it = 0; it <= 30; it++)
            {
                string fn = string.Format(CultureInfo.InvariantCulture, "contact_{0}_nodes_0004_{1:D4}.csv", p, it);
                string bp = Path.Combine(baseTrace, fn);
                string cp = Path.Combine(curTrace, fn);
                if (!File.Exists(bp) || !File.Exists(cp)) { s4Miss++; continue; }
                CsvTable tb = ReadCsv(bp);
                CsvTable tc = ReadCsv(cp);

                var bMap = new Dictionary<int, double[]>();
                int biId = tb.ColIndex["id"];
                foreach (double[] row in tb.Rows) bMap[(int)Math.Round(row[biId])] = row;

                int ciId = tc.ColIndex["id"];
                int ciEl = tc.ColIndex["el_" + p], biEl = tb.ColIndex["el_" + p];
                int ciSide = tc.ColIndex["side_" + p], biSide = tb.ColIndex["side_" + p];
                int ciMs = tc.ColIndex["ms_" + p], biMs = tb.ColIndex["ms_" + p];
                int ciNf = tc.ColIndex["nf_" + p], biNf = tb.ColIndex["nf_" + p];
                int ciX = tc.ColIndex["x"], biX = tb.ColIndex["x"];
                int ciY = tc.ColIndex["y"], biY = tb.ColIndex["y"];

                foreach (double[] row in tc.Rows)
                {
                    int nid = (int)Math.Round(row[ciId]);
                    string key = "4|" + it + "|" + p + "|" + nid;
                    if (!s4Seen.Add(key)) s4Dup++;
                    s4Rows++;
                    if (!bMap.ContainsKey(nid)) { s4Miss++; continue; }
                    double[] brow = bMap[nid];
                    if ((int)Math.Round(row[ciMs]) != (int)Math.Round(brow[biMs])) s4MsMis++;
                    if ((int)Math.Round(row[ciEl]) != (int)Math.Round(brow[biEl])) s4ElMis++;
                    if ((int)Math.Round(row[ciSide]) != (int)Math.Round(brow[biSide])) s4SideMis++;
                    if (Math.Abs(row[ciX] - brow[biX]) > 0.0 || Math.Abs(row[ciY] - brow[biY]) > 0.0) s4CoordMis++;
                    double nfd = Math.Abs(row[ciNf] - brow[biNf]);
                    if (nfd > s4MaxNfDiff) { s4MaxNfDiff = nfd; s4MaxNfWhere = key; }
                }
            }
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Step 4 3,348-row raw node comparison (key=step|iter|pair|node): rows={0}, missing={1}, dup={2}, ms_mis={3}, el_mis={4}, side_mis={5}, ref_coord_mis={6}, max_nf_diff={7:E6} N/m (tol 1e-7, at {8})",
            s4Rows, s4Miss, s4Dup, s4MsMis, s4ElMis, s4SideMis, s4CoordMis, s4MaxNfDiff, s4MaxNfWhere));

        // Also check steps 1..3 node files (972 rows)
        int s13Rows = 0, s13Mis = 0;
        double s13MaxNfDiff = 0.0;
        for (int s = 1; s <= 3; s++)
        {
            for (int it = 0; it <= 2; it++)
            {
                foreach (string p in pairs)
                {
                    string fn = string.Format(CultureInfo.InvariantCulture, "contact_{0}_nodes_{1:D4}_{2:D4}.csv", p, s, it);
                    CsvTable tb = ReadCsv(Path.Combine(baseTrace, fn));
                    CsvTable tc = ReadCsv(Path.Combine(curTrace, fn));
                    int ciId = tc.ColIndex["id"], biId = tb.ColIndex["id"];
                    int ciEl = tc.ColIndex["el_" + p], biEl = tb.ColIndex["el_" + p];
                    int ciSide = tc.ColIndex["side_" + p], biSide = tb.ColIndex["side_" + p];
                    int ciMs = tc.ColIndex["ms_" + p], biMs = tb.ColIndex["ms_" + p];
                    int ciNf = tc.ColIndex["nf_" + p], biNf = tb.ColIndex["nf_" + p];
                    var bMap = new Dictionary<int, double[]>();
                    foreach (double[] r in tb.Rows) bMap[(int)Math.Round(r[biId])] = r;
                    foreach (double[] r in tc.Rows)
                    {
                        s13Rows++;
                        double[] br = bMap[(int)Math.Round(r[ciId])];
                        if ((int)Math.Round(r[ciMs]) != (int)Math.Round(br[biMs]) ||
                            (int)Math.Round(r[ciEl]) != (int)Math.Round(br[biEl]) ||
                            (int)Math.Round(r[ciSide]) != (int)Math.Round(br[biSide])) s13Mis++;
                        s13MaxNfDiff = Math.Max(s13MaxNfDiff, Math.Abs(r[ciNf] - br[biNf]));
                    }
                }
            }
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Steps 1..3 raw node comparison (key=step|iter|pair|node): rows={0}, state/facet_mis={1}, max_nf_diff={2:E6} N/m",
            s13Rows, s13Mis, s13MaxNfDiff));

        File.WriteAllText(Path.Combine(outDir, "blind_node557_integrity_repro.txt"), sb1.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 2 & 3: Node 557 Step 4 direct join (0..30) & 4..30 separation analysis
        // ============================================================
        var sb2 = new StringBuilder();
        sb2.AppendLine("============================================================");
        sb2.AppendLine("NODE 557 BLIND AUDIT PART 2: STEP 4 (0..30) DIRECT JOIN");
        sb2.AppendLine("============================================================");

        var iterResStr = new Dictionary<int, string>();
        var iterResVal = new Dictionary<int, double>();
        for (int i = 0; i < curS4.NlIterIndices.Count; i++)
        {
            iterResStr[curS4.NlIterIndices[i]] = curS4.NlResidualStrs[i];
            iterResVal[curS4.NlIterIndices[i]] = curS4.NlResidualVals[i];
        }

        var samples557 = new List<Geom557Sample>();
        int gFiles = 0, gMissing = 0, gDup557 = 0, gNonFinite = 0, gZeroProj = 0;
        int gVsInside2Mis = 0;
        double gMaxNormErrAll = 0.0, gMaxNormErr4To30 = 0.0;
        double gMaxNfDiffVsInside2 = 0.0;
        var seenIters = new HashSet<int>();

        for (int it = 0; it <= 30; it++)
        {
            string gFn = string.Format(CultureInfo.InvariantCulture, "contact_geometry557_0004_{0:D4}.csv", it);
            string gPath = Path.Combine(curTrace, gFn);
            if (!File.Exists(gPath)) { gMissing++; continue; }
            gFiles++;
            CsvTable tg = ReadCsv(gPath);

            // Also cross-check against inside_2 node trace for same iter
            string i2Fn = string.Format(CultureInfo.InvariantCulture, "contact_inside_2_nodes_0004_{0:D4}.csv", it);
            CsvTable ti2 = ReadCsv(Path.Combine(curTrace, i2Fn));
            double[] i2Row557 = null;
            foreach (double[] r in ti2.Rows) if ((int)Math.Round(r[ti2.ColIndex["id"]]) == 557) { i2Row557 = r; break; }

            int found557InFile = 0;
            foreach (double[] r in tg.Rows)
            {
                if ((int)Math.Round(r[tg.ColIndex["id"]]) != 557) continue;
                found557InFile++;
                if (found557InFile > 1 || !seenIters.Add(it)) gDup557++;
                foreach (double v in r) if (double.IsNaN(v) || double.IsInfinity(v)) gNonFinite++;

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

                if (el <= 0) gZeroProj++;
                double nlen = Math.Sqrt(nx * nx + ny * ny);
                double nerr = Math.Abs(nlen - 1.0);
                if (nerr > gMaxNormErrAll) gMaxNormErrAll = nerr;
                if (it >= 4 && it <= 30 && nerr > gMaxNormErr4To30) gMaxNormErr4To30 = nerr;

                if (i2Row557 == null ||
                    el != (int)Math.Round(i2Row557[ti2.ColIndex["el_inside_2"]]) ||
                    side != (int)Math.Round(i2Row557[ti2.ColIndex["side_inside_2"]]) ||
                    ms != (int)Math.Round(i2Row557[ti2.ColIndex["ms_inside_2"]]) ||
                    rx != i2Row557[ti2.ColIndex["x"]] || ry != i2Row557[ti2.ColIndex["y"]])
                    gVsInside2Mis++;
                if (i2Row557 != null)
                    gMaxNfDiffVsInside2 = Math.Max(gMaxNfDiffVsInside2, Math.Abs(nf - i2Row557[ti2.ColIndex["nf_inside_2"]]));

                samples557.Add(new Geom557Sample {
                    Iter = it, NodeId = 557, El = el, Side = side, Ms = ms, Nf = nf,
                    Px = px, Py = py, Nx = nx, Ny = ny, NormLenErr = nerr,
                    RefX = rx, RefY = ry, ResStr = iterResStr[it], ResVal = iterResVal[it]
                });
            }
            if (found557InFile == 0) gMissing++;
        }

        // Verify reference coordinate constancy
        bool refCoordConst = samples557.All(s => s.RefX == samples557[0].RefX && s.RefY == samples557[0].RefY);

        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Samples: files={0}/31, rows_node557={1}/31, missing={2}, dup={3}, non_finite={4}, zero_proj={5}",
            gFiles, samples557.Count, gMissing, gDup557, gNonFinite, gZeroProj));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Ref mesh coords (id=557): constant={0}, x={1:G17} m, y={2:G17} m",
            refCoordConst, samples557[0].RefX, samples557[0].RefY));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Consistency geometry557 vs inside_2_nodes (0..30): mismatches={0}, max_nf_diff={1:E6} N/m",
            gVsInside2Mis, gMaxNfDiffVsInside2));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Unit normal length error max | ||n|| - 1 |: all_0_30={0:E6}, window_4_30={1:E6} (registered tol 1e-9 => {2})",
            gMaxNormErrAll, gMaxNormErr4To30, (gMaxNormErrAll <= 1e-9 ? "PASS" : "HOLD")));
        sb2.AppendLine("iter | ms | el+1 | side | nf (N/m)              | p557_x (m)            | p557_y (m)            | n557_x                | n557_y                 | |n|-1      | |R|");
        foreach (var s in samples557)
        {
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0,4} | {1,2} | {2,4} | {3,4} | {4,21:G17} | {5,21:G17} | {6,21:G17} | {7,21:G17} | {8,22:G17} | {9,10:E2} | {10}",
                s.Iter, s.Ms, s.El, s.Side, s.Nf, s.Px, s.Py, s.Nx, s.Ny, s.NormLenErr, s.ResStr));
        }
        File.WriteAllText(Path.Combine(outDir, "blind_node557_step4_table.txt"), sb2.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 3: Even (14) vs Odd (13) all-pairs separation statistics (iters 4..30)
        // ============================================================
        var sb3 = new StringBuilder();
        sb3.AppendLine("============================================================");
        sb3.AppendLine("NODE 557 BLIND AUDIT PART 3: EVEN/ODD SEPARATION (ITERS 4..30)");
        sb3.AppendLine("============================================================");

        var even = samples557.Where(s => s.Iter >= 4 && s.Iter <= 30 && s.Iter % 2 == 0).ToList();
        var odd = samples557.Where(s => s.Iter >= 4 && s.Iter <= 30 && s.Iter % 2 == 1).ToList();

        double weMaxDist = 0.0, weMaxAng = 0.0;
        int wePairs = 0;
        for (int i = 0; i < even.Count; i++)
        {
            for (int j = i + 1; j < even.Count; j++)
            {
                wePairs++;
                double d = Dist2D(even[i], even[j]);
                double a = DirectedAngleRad(even[i], even[j]);
                if (d > weMaxDist) weMaxDist = d;
                if (a > weMaxAng) weMaxAng = a;
            }
        }

        double woMaxDist = 0.0, woMaxAng = 0.0;
        int woPairs = 0;
        for (int i = 0; i < odd.Count; i++)
        {
            for (int j = i + 1; j < odd.Count; j++)
            {
                woPairs++;
                double d = Dist2D(odd[i], odd[j]);
                double a = DirectedAngleRad(odd[i], odd[j]);
                if (d > woMaxDist) woMaxDist = d;
                if (a > woMaxAng) woMaxAng = a;
            }
        }

        double bwMinDist = double.PositiveInfinity, bwMaxDist = 0.0;
        double bwMinAng = double.PositiveInfinity, bwMaxAng = 0.0;
        int bwPairs = 0;
        double bwSumDist = 0.0, bwSumAng = 0.0;
        foreach (var e in even)
        {
            foreach (var o in odd)
            {
                bwPairs++;
                double d = Dist2D(e, o);
                double a = DirectedAngleRad(e, o);
                bwSumDist += d;
                bwSumAng += a;
                if (d < bwMinDist) bwMinDist = d;
                if (d > bwMaxDist) bwMaxDist = d;
                if (a < bwMinAng) bwMinAng = a;
                if (a > bwMaxAng) bwMaxAng = a;
            }
        }

        double rad2deg = 180.0 / Math.PI;
        double distTol = 1e-12; // m
        double angTol = 1e-10;  // rad

        double maxWithinDist = Math.Max(weMaxDist, woMaxDist);
        double maxWithinAng = Math.Max(weMaxAng, woMaxAng);
        double distGap = bwMinDist - maxWithinDist;
        double angGap = bwMinAng - maxWithinAng;
        bool projSeparated = (bwMinDist > maxWithinDist + distTol);
        bool normSeparated = (bwMinAng > maxWithinAng + angTol);

        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Counts: even={0} (within pairs={1}), odd={2} (within pairs={3}), cross pairs={4}",
            even.Count, wePairs, odd.Count, woPairs, bwPairs));

        sb3.AppendLine("-- Projection point p557=(p557_x, p557_y) [units: m and um] --");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  even mean p557 = ({0:G17}, {1:G17}) m", even.Average(s => s.Px), even.Average(s => s.Py)));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  odd  mean p557 = ({0:G17}, {1:G17}) m", odd.Average(s => s.Px), odd.Average(s => s.Py)));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  within_even_max_dist_m  = {0:G17} m  ({1:G17} um)", weMaxDist, weMaxDist * 1e6));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  within_odd_max_dist_m   = {0:G17} m  ({1:G17} um)", woMaxDist, woMaxDist * 1e6));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  max_within_dist_m       = {0:G17} m  ({1:G17} um)", maxWithinDist, maxWithinDist * 1e6));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  between_min_dist_m      = {0:G17} m  ({1:G17} um)", bwMinDist, bwMinDist * 1e6));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  between_max_dist_m      = {0:G17} m  ({1:G17} um)", bwMaxDist, bwMaxDist * 1e6));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  between_mean_dist_m     = {0:G17} m  ({1:G17} um)", bwSumDist / bwPairs, (bwSumDist / bwPairs) * 1e6));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  separation_gap_m        = {0:G17} m  (registered margin = {1:E2} m) => PROJECTION_SEPARATED={2}",
            distGap, distTol, projSeparated));

        sb3.AppendLine("-- Directed unit normal n557=(n557_x, n557_y) [angle = atan2(|cross|, dot) in rad and deg] --");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  even mean n557 = ({0:G17}, {1:G17})", even.Average(s => s.Nx), even.Average(s => s.Ny)));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  odd  mean n557 = ({0:G17}, {1:G17})", odd.Average(s => s.Nx), odd.Average(s => s.Ny)));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  within_even_max_ang_rad = {0:G17} rad ({1:G17} deg)", weMaxAng, weMaxAng * rad2deg));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  within_odd_max_ang_rad  = {0:G17} rad ({1:G17} deg)", woMaxAng, woMaxAng * rad2deg));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  max_within_ang_rad      = {0:G17} rad ({1:G17} deg)", maxWithinAng, maxWithinAng * rad2deg));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  between_min_ang_rad     = {0:G17} rad ({1:G17} deg)", bwMinAng, bwMinAng * rad2deg));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  between_max_ang_rad     = {0:G17} rad ({1:G17} deg)", bwMaxAng, bwMaxAng * rad2deg));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  between_mean_ang_rad    = {0:G17} rad ({1:G17} deg)", bwSumAng / bwPairs, (bwSumAng / bwPairs) * rad2deg));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  separation_gap_rad      = {0:G17} rad (registered margin = {1:E2} rad) => NORMAL_SEPARATED={2}",
            angGap, angTol, normSeparated));

        sb3.AppendLine("-- Normal force & status summary (node 557, iters 4..30) --");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  even (n={0}): ms={1}, el+1/side={2}/{3}, |R|={4}, nf_min={5:G17}, nf_max={6:G17}, nf_mean={7:G17} N/m",
            even.Count,
            string.Join(",", new HashSet<int>(even.Select(s => s.Ms)).ToArray()),
            even[0].El, even[0].Side, even[0].ResStr,
            even.Min(s => s.Nf), even.Max(s => s.Nf), even.Average(s => s.Nf)));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  odd  (n={0}): ms={1}, el+1/side={2}/{3}, |R|={4}, nf_min={5:G17}, nf_max={6:G17}, nf_mean={7:G17} N/m",
            odd.Count,
            string.Join(",", new HashSet<int>(odd.Select(s => s.Ms)).ToArray()),
            odd[0].El, odd[0].Side, odd[0].ResStr,
            odd.Min(s => s.Nf), odd.Max(s => s.Nf), odd.Average(s => s.Nf)));

        sb3.AppendLine("-- Registered diagnostic & physical status --");
        bool diagOk = (samples557.Count == 31) && (gMissing == 0) && (gDup557 == 0) && (gNonFinite == 0)
                      && (gZeroProj == 0) && (gMaxNormErrAll <= 1e-9);
        sb3.AppendLine("  Diagnostic capture status: " + (diagOk ? "PROJECTION_DIAGNOSTIC_CAPTURED" : "HOLD"));
        sb3.AppendLine("  Projection point classification: " + (projSeparated ? "SEPARATED" : "NOT_SEPARATED"));
        sb3.AppendLine("  Normal direction classification: " + (normSeparated ? "SEPARATED" : "NOT_SEPARATED"));
        sb3.AppendLine("  Physical 2x2 status: TECHNICAL_INCOMPLETE (3/32 completed, Step 4 DIVERGED_MAX_IT at 30 iters; 49-disk on hold)");

        File.WriteAllText(Path.Combine(outDir, "blind_node557_separation.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
