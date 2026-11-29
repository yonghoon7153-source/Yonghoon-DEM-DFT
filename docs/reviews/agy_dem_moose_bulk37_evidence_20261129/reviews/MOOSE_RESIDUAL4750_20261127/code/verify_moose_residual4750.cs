using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseResidual4750BlindVerifier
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

    private class SolverIterResidual
    {
        public int Step;
        public int Iter;
        public string PrintedResStr;
        public double PrintedResVal;
        public Dictionary<long, double> DofResiduals = new Dictionary<long, double>();
        public int RawEntryCount;
        public int DuplicateCount;
        public int NonFiniteCount;
        public double SumSq;
        public double ReconstructedNorm;
        public double AbsNormDiff;
        public double RelNormDiff;
    }

    private class StepInfo
    {
        public int Step;
        public string TimeStr;
        public string DtStr;
        public bool Converged;
        public string FailCode;
        public int FailIters;
        public List<SolverIterResidual> Iters = new List<SolverIterResidual>();
    }

    private class SolverLogParsed
    {
        public Dictionary<int, StepInfo> Steps = new Dictionary<int, StepInfo>();
        public Dictionary<int, double[]> NodeCoords = new Dictionary<int, double[]>();
    }

    private static SolverLogParsed ParseSolverLogTargetSteps(string logPath, HashSet<int> captureSteps)
    {
        var result = new SolverLogParsed();
        var rxStep = new Regex("^Time Step\\s+(\\d+),\\s+time\\s+=\\s+([^,\\s]+)(?:,\\s+dt\\s+=\\s+([^,\\s]+))?");
        var rxNl = new Regex("^\\s*(\\d+)\\s+Nonlinear\\s+\\|R\\|\\s+=\\s+([0-9.+\\-eE]+)");
        var rxFail = new Regex("Nonlinear solve did not converge due to\\s+(\\S+)\\s+iterations\\s+(\\d+)");
        var rxDbg = new Regex("^\\[DBG\\]\\[0\\]\\s+([-+0-9.eE]+)\\s+'(disp_[xy])'\\s+in subdomain\\(s\\)\\s+\\{[^}]*\\}\\s+at node\\s+(\\d+):\\s+\\(x,y,z\\)=\\(\\s*([-+0-9.eE]+),\\s*([-+0-9.eE]+),");

        StepInfo cur = null;
        bool captureDbg = false;
        Dictionary<long, double> pendingDofs = null;
        int pendingRaw = 0, pendingDup = 0, pendingNonFin = 0;

        using (var sr = new StreamReader(logPath))
        {
            string rawLine;
            while ((rawLine = sr.ReadLine()) != null)
            {
                string line = rawLine.IndexOf('\x1B') >= 0 ? StripAnsi(rawLine) : rawLine;
                if (line.StartsWith("Time Step "))
                {
                    var ms = rxStep.Match(line);
                    if (ms.Success)
                    {
                        int s = int.Parse(ms.Groups[1].Value, CultureInfo.InvariantCulture);
                        cur = new StepInfo
                        {
                            Step = s,
                            TimeStr = ms.Groups[2].Value,
                            DtStr = ms.Groups[3].Success ? ms.Groups[3].Value : ""
                        };
                        result.Steps[s] = cur;
                        captureDbg = captureSteps.Contains(s);
                        pendingDofs = null;
                    }
                    continue;
                }
                if (cur == null || cur.Step == 0) continue;

                if (captureDbg && line.StartsWith("[DBG][0]"))
                {
                    if (line.IndexOf("Max ", StringComparison.Ordinal) >= 0 && line.IndexOf(" residuals", StringComparison.Ordinal) >= 0)
                    {
                        pendingDofs = new Dictionary<long, double>(1688);
                        pendingRaw = 0; pendingDup = 0; pendingNonFin = 0;
                        continue;
                    }
                    if (pendingDofs != null)
                    {
                        var md = rxDbg.Match(line);
                        if (md.Success)
                        {
                            double val = ParseDoubleExact(md.Groups[1].Value);
                            int varIdx = md.Groups[2].Value == "disp_y" ? 1 : 0;
                            int nid = int.Parse(md.Groups[3].Value, CultureInfo.InvariantCulture);
                            if (double.IsNaN(val) || double.IsInfinity(val)) pendingNonFin++;
                            long key = ((long)nid * 2L) + varIdx;
                            pendingRaw++;
                            if (pendingDofs.ContainsKey(key)) pendingDup++;
                            else pendingDofs[key] = val;

                            if (!result.NodeCoords.ContainsKey(nid))
                            {
                                result.NodeCoords[nid] = new double[] {
                                    ParseDoubleExact(md.Groups[4].Value),
                                    ParseDoubleExact(md.Groups[5].Value)
                                };
                            }
                        }
                    }
                    continue;
                }

                if (line.IndexOf("Nonlinear |R|", StringComparison.Ordinal) >= 0)
                {
                    var mn = rxNl.Match(line);
                    if (mn.Success)
                    {
                        var rec = new SolverIterResidual
                        {
                            Step = cur.Step,
                            Iter = int.Parse(mn.Groups[1].Value, CultureInfo.InvariantCulture),
                            PrintedResStr = mn.Groups[2].Value,
                            PrintedResVal = ParseDoubleExact(mn.Groups[2].Value)
                        };
                        if (captureDbg && pendingDofs != null)
                        {
                            rec.DofResiduals = pendingDofs;
                            rec.RawEntryCount = pendingRaw;
                            rec.DuplicateCount = pendingDup;
                            rec.NonFiniteCount = pendingNonFin;
                            double sumSq = 0.0;
                            foreach (double v in pendingDofs.Values) sumSq += v * v;
                            rec.SumSq = sumSq;
                            rec.ReconstructedNorm = Math.Sqrt(sumSq);
                            rec.AbsNormDiff = Math.Abs(rec.ReconstructedNorm - rec.PrintedResVal);
                            rec.RelNormDiff = rec.PrintedResVal > 0.0 ? rec.AbsNormDiff / rec.PrintedResVal : rec.AbsNormDiff;
                            pendingDofs = null;
                        }
                        cur.Iters.Add(rec);
                    }
                    continue;
                }

                if (line.IndexOf("Solve Converged!", StringComparison.Ordinal) >= 0) { cur.Converged = true; continue; }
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
        return result;
    }

    private static double VectorDiffNorm(SolverIterResidual a, SolverIterResidual b, SortedSet<int> nodeIds, out double maxAbsDofDiff, out int maxDiffNode, out string maxDiffVar)
    {
        double sumSq = 0.0;
        maxAbsDofDiff = 0.0;
        maxDiffNode = -1;
        maxDiffVar = "";
        foreach (int nid in nodeIds)
        {
            long kx = (long)nid * 2L;
            long ky = kx + 1L;
            double dx = b.DofResiduals[kx] - a.DofResiduals[kx];
            double dy = b.DofResiduals[ky] - a.DofResiduals[ky];
            sumSq += dx * dx + dy * dy;
            if (Math.Abs(dx) > maxAbsDofDiff) { maxAbsDofDiff = Math.Abs(dx); maxDiffNode = nid; maxDiffVar = "disp_x"; }
            if (Math.Abs(dy) > maxAbsDofDiff) { maxAbsDofDiff = Math.Abs(dy); maxDiffNode = nid; maxDiffVar = "disp_y"; }
        }
        return Math.Sqrt(sumSq);
    }

    public static void Run(string blindZipDir, string outDir)
    {
        Directory.CreateDirectory(outDir);
        string traceDir = Path.Combine(blindZipDir, "trace");
        string[] pairs = new string[] {
            "floor_0", "floor_1", "inside_0", "inside_1", "inside_2", "inside_3",
            "left_0", "left_1", "lid_0", "lid_1", "right_0", "right_1"
        };

        // ============================================================
        // PART 1: Blind hashes, run metadata, log timeline, 1,688-DOF norm reconstruction (20/9 & 21/25..30)
        // ============================================================
        var sb1 = new StringBuilder();
        sb1.AppendLine("==================================================================");
        sb1.AppendLine("RESIDUAL 4.750mm BLIND AUDIT PART 1: INTEGRITY & 1688-DOF NORMS");
        sb1.AppendLine("==================================================================");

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
            if (File.Exists(full) && Sha256File(full) == exp) bOk++; else bBad++;
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "blind_inputs.zip internal SHA256SUMS: ok={0}, bad={1}", bOk, bBad));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.msh: {0} B, sha256={1}",
            new FileInfo(Path.Combine(blindZipDir, "mini.msh")).Length, Sha256File(Path.Combine(blindZipDir, "mini.msh"))));
        sb1.AppendLine("solver.sha256: " + File.ReadAllText(Path.Combine(blindZipDir, "solver.sha256")).Trim());
        string[] runLines = File.ReadAllLines(Path.Combine(blindZipDir, "run.txt"));
        sb1.AppendLine("run.txt: " + string.Join(" | ", runLines.Select(x => x.Trim()).Where(x => x.Length > 0).ToArray()));

        CsvTable miniCsv = ReadCsv(Path.Combine(blindZipDir, "mini.csv"));
        double lastSavedMm = -miniCsv.Rows.Last()[miniCsv.ColIndex["lid_y"]] * 1000.0;
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.csv: data_rows={0} (last time={1:G17} s, last lid_y={2:F6} mm; 4.750 mm row ABSENT)",
            miniCsv.Rows.Count, miniCsv.Rows.Last()[miniCsv.ColIndex["time"]], lastSavedMm));

        var log = ParseSolverLogTargetSteps(Path.Combine(blindZipDir, "solver.log"), new HashSet<int> { 20, 21 });
        var st20 = log.Steps[20];
        var st21 = log.Steps[21];
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "solver.log timeline: steps=0..{0}, step20(time={1}, dt={2}, converged={3}, iters=0..{4}), step21(time={5}, dt={6}, converged={7}, fail={8}/{9}, iters=0..{10})",
            log.Steps.Keys.Max(), st20.TimeStr, st20.DtStr, st20.Converged, st20.Iters.Last().Iter,
            st21.TimeStr, st21.DtStr, st21.Converged, st21.FailCode, st21.FailIters, st21.Iters.Last().Iter));

        var targetRecs = new List<SolverIterResidual>();
        targetRecs.Add(st20.Iters.First(x => x.Iter == 9));
        for (int it = 25; it <= 30; it++) targetRecs.Add(st21.Iters.First(x => x.Iter == it));

        sb1.AppendLine("-- 1,688-DOF signed residual reconstruction vs printed |R| (rel tol 6e-7) --");
        sb1.AppendLine("step/iter | dofs | dup | nonfin | printed_|R|    | recon_|R| (G17)        | abs_diff      | rel_diff      | pass");
        int normFails = 0;
        double maxRelErr = 0.0;
        foreach (var rec in targetRecs)
        {
            bool ok = (rec.DofResiduals.Count == 1688 && rec.DuplicateCount == 0 && rec.NonFiniteCount == 0 && rec.RelNormDiff <= 6e-7);
            if (!ok) normFails++;
            if (rec.RelNormDiff > maxRelErr) maxRelErr = rec.RelNormDiff;
            sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0,4}/{1,-4} | {2,4} | {3,3} | {4,6} | {5,-14} | {6,22:G17} | {7,13:E6} | {8,13:E6} | {9}",
                rec.Step, rec.Iter, rec.DofResiduals.Count, rec.DuplicateCount, rec.NonFiniteCount,
                rec.PrintedResStr, rec.ReconstructedNorm, rec.AbsNormDiff, rec.RelNormDiff, ok));
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Norm reconstruction summary (7 snapshots: 20/9 + 21/25..30): fails={0}, max_rel_err={1:E6} (tol 6.000000E-007)",
            normFails, maxRelErr));

        File.WriteAllText(Path.Combine(outDir, "blind_res4750_integrity_norms.txt"), sb1.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 2: Per-node top-5, x/y shares, max DOF, adjacent signed vector diffs
        // ============================================================
        var allNodeIds = new SortedSet<int>(log.NodeCoords.Keys);
        var sb2 = new StringBuilder();
        sb2.AppendLine("==================================================================");
        sb2.AppendLine("RESIDUAL 4.750mm BLIND AUDIT PART 2: TOP-5 NODES, SHARES & DIFFS");
        sb2.AppendLine("==================================================================");

        foreach (var rec in targetRecs)
        {
            double sumX2 = 0.0, sumY2 = 0.0;
            double maxAbsVal = -1.0;
            int maxAbsNode = -1;
            string maxAbsVar = "";
            double maxAbsSigned = 0.0;
            var nodeList = new List<Tuple<int, double, double, double>>(); // (nid, rx, ry, sq)

            foreach (int nid in allNodeIds)
            {
                double rx = rec.DofResiduals[(long)nid * 2L];
                double ry = rec.DofResiduals[(long)nid * 2L + 1L];
                sumX2 += rx * rx;
                sumY2 += ry * ry;
                if (Math.Abs(rx) > maxAbsVal) { maxAbsVal = Math.Abs(rx); maxAbsSigned = rx; maxAbsNode = nid; maxAbsVar = "disp_x"; }
                if (Math.Abs(ry) > maxAbsVal) { maxAbsVal = Math.Abs(ry); maxAbsSigned = ry; maxAbsNode = nid; maxAbsVar = "disp_y"; }
                nodeList.Add(Tuple.Create(nid, rx, ry, rx * rx + ry * ry));
            }
            var top5 = nodeList.OrderByDescending(t => t.Item4).Take(5).ToList();
            double sumSq = rec.SumSq;

            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "=== Step {0} Iter {1} | printed |R|={2} | recon |R|={3:G17} | sum_sq={4:G17} ===",
                rec.Step, rec.Iter, rec.PrintedResStr, rec.ReconstructedNorm, sumSq));
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Global direction shares: x_share={0:F6}% ({1:G15}), y_share={2:F6}% ({3:G15})",
                100.0 * sumX2 / sumSq, sumX2, 100.0 * sumY2 / sumSq, sumY2));
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Max |DOF|: node {0} {1} = {2:G17} (|v|^2/sum_sq = {3:F6}%)",
                maxAbsNode, maxAbsVar, maxAbsSigned, 100.0 * (maxAbsVal * maxAbsVal) / sumSq));
            sb2.AppendLine("  rank | node | rx (G15)            | ry (G15)            | node_sq (G15)       | total_%  | x_%      | y_%");
            double top2Share = 0.0, top5Share = 0.0;
            for (int i = 0; i < top5.Count; i++)
            {
                var t = top5[i];
                double totP = 100.0 * t.Item4 / sumSq;
                double xP = 100.0 * (t.Item2 * t.Item2) / sumSq;
                double yP = 100.0 * (t.Item3 * t.Item3) / sumSq;
                if (i < 2) top2Share += totP;
                top5Share += totP;
                sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                    "  {0,4} | {1,4} | {2,19:G15} | {3,19:G15} | {4,19:G15} | {5,8:F4} | {6,8:F4} | {7,8:F4}",
                    i + 1, t.Item1, t.Item2, t.Item3, t.Item4, totP, xP, yP));
            }
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Cumulative shares: top-2 = {0:F6}%, top-5 = {1:F6}%", top2Share, top5Share));
        }

        sb2.AppendLine("------------------------------------------------------------------");
        sb2.AppendLine("-- Adjacent & span signed 1,688-DOF residual vector difference norms --");
        for (int i = 1; i < targetRecs.Count; i++)
        {
            double maxD; int maxN; string maxV;
            double dNorm = VectorDiffNorm(targetRecs[i - 1], targetRecs[i], allNodeIds, out maxD, out maxN, out maxV);
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  ({0}/{1} -> {2}/{3}): ||Delta_r||_2 = {4:G17}, max_abs_dof_diff = {5:G15} (node {6} {7})",
                targetRecs[i - 1].Step, targetRecs[i - 1].Iter, targetRecs[i].Step, targetRecs[i].Iter,
                dNorm, maxD, maxN, maxV));
        }
        {
            double maxD; int maxN; string maxV;
            double dNorm = VectorDiffNorm(targetRecs[1], targetRecs[targetRecs.Count - 1], allNodeIds, out maxD, out maxN, out maxV);
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Span (21/25 -> 21/30): ||Delta_r||_2 = {0:G17}, max_abs_dof_diff = {1:G15} (node {2} {3})",
                dNorm, maxD, maxN, maxV));
        }

        File.WriteAllText(Path.Combine(outDir, "blind_res4750_nodes_vectors.txt"), sb2.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 3: 12x9 Contact State/Facet Audit, Mesh/Topology Endpoint Proof, Scope & Attribution
        // ============================================================
        var sb3 = new StringBuilder();
        sb3.AppendLine("==================================================================");
        sb3.AppendLine("RESIDUAL 4.750mm BLIND AUDIT PART 3: CONTACTS, MESH & ATTRIBUTION");
        sb3.AppendLine("==================================================================");

        // Map all 12 pairs x 9 secondary nodes across 20/9 and 21/25..30
        var secNodeToPair = new Dictionary<int, List<string>>();
        var state20_9 = new Dictionary<string, string>();
        var states21 = new Dictionary<string, List<string>>();
        var activeAt20_9 = new List<string>();
        var activeAt21_30 = new List<string>();
        int totalSlots = 0;

        foreach (string p in pairs)
        {
            string f20 = Path.Combine(traceDir, string.Format(CultureInfo.InvariantCulture, "contact_{0}_nodes_0020_0009.csv", p));
            CsvTable t20 = ReadCsv(f20);
            for (int r = 0; r < t20.Rows.Count; r++)
            {
                totalSlots++;
                int nid = (int)Math.Round(t20.Rows[r][t20.ColIndex["id"]]);
                int ms = (int)Math.Round(t20.Rows[r][t20.ColIndex["ms_" + p]]);
                int el = (int)Math.Round(t20.Rows[r][t20.ColIndex["el_" + p]]);
                int sd = (int)Math.Round(t20.Rows[r][t20.ColIndex["side_" + p]]);
                double nf = t20.Rows[r][t20.ColIndex["nf_" + p]];
                if (!secNodeToPair.ContainsKey(nid)) secNodeToPair[nid] = new List<string>();
                secNodeToPair[nid].Add(p);
                string key = p + ":" + nid;
                state20_9[key] = string.Format(CultureInfo.InvariantCulture, "ms={0}:{1}/{2}", ms, el, sd);
                states21[key] = new List<string>();
                if (ms > 0) activeAt20_9.Add(string.Format(CultureInfo.InvariantCulture, "{0}:n{1}(ms={2},{3}/{4},nf={5:F3})", p, nid, ms, el, sd, nf));
            }
            for (int it = 25; it <= 30; it++)
            {
                string f21 = Path.Combine(traceDir, string.Format(CultureInfo.InvariantCulture, "contact_{0}_nodes_0021_{1:D4}.csv", p, it));
                CsvTable t21 = ReadCsv(f21);
                for (int r = 0; r < t21.Rows.Count; r++)
                {
                    int nid = (int)Math.Round(t21.Rows[r][t21.ColIndex["id"]]);
                    int ms = (int)Math.Round(t21.Rows[r][t21.ColIndex["ms_" + p]]);
                    int el = (int)Math.Round(t21.Rows[r][t21.ColIndex["el_" + p]]);
                    int sd = (int)Math.Round(t21.Rows[r][t21.ColIndex["side_" + p]]);
                    double nf = t21.Rows[r][t21.ColIndex["nf_" + p]];
                    string key = p + ":" + nid;
                    states21[key].Add(string.Format(CultureInfo.InvariantCulture, "ms={0}:{1}/{2}", ms, el, sd));
                    if (it == 30 && ms > 0)
                        activeAt21_30.Add(string.Format(CultureInfo.InvariantCulture, "{0}:n{1}(ms={2},{3}/{4},nf={5:F3})", p, nid, ms, el, sd, nf));
                }
            }
        }

        int changed20to21_25 = 0, changedWithin25_30 = 0;
        var list20to21 = new List<string>();
        var listWithin = new List<string>();
        foreach (string key in state20_9.Keys.OrderBy(k => k, StringComparer.Ordinal))
        {
            string s20 = state20_9[key];
            var s21List = states21[key];
            if (s20 != s21List[0]) { changed20to21_25++; list20to21.Add(string.Format(CultureInfo.InvariantCulture, "  {0}: 20/9 [{1}] -> 21/25 [{2}]", key, s20, s21List[0])); }
            if (s21List.Distinct().Count() > 1) { changedWithin25_30++; listWithin.Add(string.Format(CultureInfo.InvariantCulture, "  {0}: 21/25..30 [{1}]", key, string.Join(" | ", s21List.ToArray()))); }
        }
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "12 pairs x 9 nodes = {0} slots contact state/facet audit:", totalSlots));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Changes from 4.500mm (20/9) to 4.750mm (21/25): {0}/{1}", changed20to21_25, totalSlots));
        foreach (string s in list20to21) sb3.AppendLine(s);
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Changes across 4.750mm iters 25..30 (25->26->27->28->29->30): {0}/{1}", changedWithin25_30, totalSlots));
        foreach (string s in listWithin) sb3.AppendLine(s);
        sb3.AppendLine("  Active nodes at 20/9  (" + activeAt20_9.Count + "): " + string.Join(", ", activeAt20_9.ToArray()));
        sb3.AppendLine("  Active nodes at 21/30 (" + activeAt21_30.Count + "): " + string.Join(", ", activeAt21_30.ToArray()));

        // inside_2:557 shear & slip trajectory across 21/25..30
        sb3.AppendLine("-- inside_2:557 shear & slip across Step 21 iters 25..30 --");
        for (int it = 25; it <= 30; it++)
        {
            CsvTable ts = ReadCsv(Path.Combine(traceDir, string.Format(CultureInfo.InvariantCulture, "contact_slip557_0021_{0:D4}.csv", it)));
            double[] r557 = ts.Rows.First(r => (int)Math.Round(r[ts.ColIndex["id"]]) == 557);
            double nf = r557[ts.ColIndex["nf_inside_2"]];
            double tx = r557[ts.ColIndex["tx_inside_2"]];
            double ty = r557[ts.ColIndex["ty_inside_2"]];
            double tmag = Math.Sqrt(tx * tx + ty * ty);
            double dslip = r557[ts.ColIndex["dslip557_magnitude"]];
            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  21/{0}: ms={1}, el/side={2}/{3}, nf={4:F6}, |t|={5:F6} (0.5*nf={6:F6}, diff={7:E3}), dslip={8:E6} m",
                it, (int)Math.Round(r557[ts.ColIndex["ms_inside_2"]]),
                (int)Math.Round(r557[ts.ColIndex["el_inside_2"]]), (int)Math.Round(r557[ts.ColIndex["side_inside_2"]]),
                nf, tmag, 0.5 * nf, Math.Abs(tmag - 0.5 * nf), dslip));
        }

        // Independent Gmsh mini.msh + topology verification for top-5 nodes at 21/30 & inside_2 facet endpoints
        var gmshNodes = new Dictionary<int, double[]>();
        var gmshQuads = new List<Tuple<int, int[]>>();
        string[] mshLines = File.ReadAllLines(Path.Combine(blindZipDir, "mini.msh"));
        int idx = 0;
        while (idx < mshLines.Length)
        {
            string ln = mshLines[idx].Trim();
            if (ln == "$Nodes")
            {
                int n = int.Parse(mshLines[idx + 1].Trim(), CultureInfo.InvariantCulture);
                for (int i = 0; i < n; i++)
                {
                    string[] p = mshLines[idx + 2 + i].Trim().Split(new char[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries);
                    gmshNodes[int.Parse(p[0], CultureInfo.InvariantCulture)] = new double[] { ParseDoubleExact(p[1]), ParseDoubleExact(p[2]) };
                }
                idx += n + 2; continue;
            }
            if (ln == "$Elements")
            {
                int m = int.Parse(mshLines[idx + 1].Trim(), CultureInfo.InvariantCulture);
                for (int i = 0; i < m; i++)
                {
                    string[] p = mshLines[idx + 2 + i].Trim().Split(new char[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries);
                    if (int.Parse(p[1], CultureInfo.InvariantCulture) == 3)
                    {
                        int off = 3 + int.Parse(p[2], CultureInfo.InvariantCulture);
                        gmshQuads.Add(Tuple.Create(int.Parse(p[0], CultureInfo.InvariantCulture), new int[] {
                            int.Parse(p[off], CultureInfo.InvariantCulture), int.Parse(p[off + 1], CultureInfo.InvariantCulture),
                            int.Parse(p[off + 2], CultureInfo.InvariantCulture), int.Parse(p[off + 3], CultureInfo.InvariantCulture)
                        }));
                    }
                }
                idx += m + 2; continue;
            }
            idx++;
        }

        CsvTable tElem = ReadCsv(Path.Combine(traceDir, "topology_elements_0000.csv"));
        CsvTable tP104 = ReadCsv(Path.Combine(traceDir, "topology_primary_inside_2_0000.csv"));
        CsvTable tP1001 = ReadCsv(Path.Combine(traceDir, "topology_primary_lid_1_0000.csv"));
        var p104Set = new HashSet<int>(tP104.Rows.Select(r => (int)Math.Round(r[tP104.ColIndex["id"]])));
        var p1001Set = new HashSet<int>(tP1001.Rows.Select(r => (int)Math.Round(r[tP1001.ColIndex["id"]])));

        var mooseNodeCoords = new Dictionary<int, double[]>(log.NodeCoords);
        var gmshToMooseNode = new Dictionary<int, int>();
        double maxNodeMapErr = 0.0;
        foreach (var kv in gmshNodes)
        {
            int bestId = -1; double bestD = double.PositiveInfinity;
            foreach (var mk in mooseNodeCoords)
            {
                double d = Math.Sqrt((kv.Value[0] - mk.Value[0]) * (kv.Value[0] - mk.Value[0]) + (kv.Value[1] - mk.Value[1]) * (kv.Value[1] - mk.Value[1]));
                if (d < bestD) { bestD = d; bestId = mk.Key; }
            }
            gmshToMooseNode[kv.Key] = bestId;
            if (bestD > maxNodeMapErr) maxNodeMapErr = bestD;
        }

        var elemCentroids = new Dictionary<int, double[]>();
        foreach (double[] r in tElem.Rows)
            elemCentroids[(int)Math.Round(r[tElem.ColIndex["id"]])] = new double[] { r[tElem.ColIndex["x"]], r[tElem.ColIndex["y"]] };

        sb3.AppendLine("-- Independent Gmsh mini.msh & topology facet endpoint verification --");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Gmsh-to-MOOSE node map: gmsh={0}, moose={1}, max_coord_err={2:E3} m", gmshNodes.Count, mooseNodeCoords.Count, maxNodeMapErr));
        foreach (int mooseEid in new int[] { 199, 201 })
        {
            double[] mc = elemCentroids[mooseEid];
            int[] bestQuad = null; double bestD = double.PositiveInfinity; int bestGeid = -1;
            foreach (var q in gmshQuads)
            {
                double cx = 0.0, cy = 0.0;
                for (int k = 0; k < 4; k++) { cx += gmshNodes[q.Item2[k]][0]; cy += gmshNodes[q.Item2[k]][1]; }
                cx *= 0.25; cy *= 0.25;
                double d = Math.Sqrt((cx - mc[0]) * (cx - mc[0]) + (cy - mc[1]) * (cy - mc[1]));
                if (d < bestD) { bestD = d; bestQuad = q.Item2; bestGeid = q.Item1; }
            }
            int[] mq = bestQuad.Select(g => gmshToMooseNode[g]).ToArray();
            int e0 = mq[1], e1 = mq[2]; // side 1
            bool onP104 = p104Set.Contains(e0) && p104Set.Contains(e1);
            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  MOOSE elem {0} (el+1={1}), side 1: gmsh_elem={2} (centroid_err={3:E3} m), quad=[{4}], side1_endpoints=[{5},{6}], on_primary_104={7}",
                mooseEid, mooseEid + 1, bestGeid, bestD,
                string.Join(",", mq.Select(x => x.ToString(CultureInfo.InvariantCulture)).ToArray()), e0, e1, onP104));
        }

        // Check contact membership for top-5 nodes at 21/30
        var lastRec = targetRecs.Last();
        var top5Last = allNodeIds.Select(nid => Tuple.Create(nid,
            lastRec.DofResiduals[(long)nid * 2L] * lastRec.DofResiduals[(long)nid * 2L] +
            lastRec.DofResiduals[(long)nid * 2L + 1L] * lastRec.DofResiduals[(long)nid * 2L + 1L]))
            .OrderByDescending(t => t.Item2).Take(5).ToList();
        sb3.AppendLine("-- Top-5 residual nodes at 21/30 contact boundary membership --");
        foreach (var t in top5Last)
        {
            int nid = t.Item1;
            string secInfo = secNodeToPair.ContainsKey(nid) ? ("secondary:" + string.Join(",", secNodeToPair[nid].ToArray())) : "not_in_12x9_secondary";
            string priInfo = p104Set.Contains(nid) ? "primary:inside_2(104)" : (p1001Set.Contains(nid) ? "primary:lid_1(1001)" : "not_in_saved_primary_csv");
            double[] xy = mooseNodeCoords[nid];
            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  node {0}: share={1:F4}%, ref_xy=({2:F6},{3:F6}), {4} | {5}",
                nid, 100.0 * t.Item2 / lastRec.SumSq, xy[0], xy[1], secInfo, priInfo));
        }

        sb3.AppendLine("-- Scope, Global-vs-Assembly Distinction & Attribution --");
        sb3.AppendLine("  1) Global residual vs assembly terms: TopResidualDebugOutput records total assembled nodal residuals (elastic + contact + friction combined); individual assembly-term shares are NOT separated in this log.");
        sb3.AppendLine("  2) Attribution: Applies strictly to the 2x2 tangential_penalty candidate (inside_1/3 tangential_penalty, inside_2 remains kinematic with mu=0.5 and normal_smoothing_distance=0.1).");
        sb3.AppendLine("  3) Failed step 4.750 mm converged reactions: MISSING (DIVERGED_MAX_IT 30 iters); 18/32 original steps completed (4.500 mm); 49-disk production remains ON HOLD.");
        sb3.AppendLine("  4) Whether friction alone caused non-convergence at 4.750 mm remains UNCONFIRMED; this residual localization narrows the next inspection target to inside_2 (nodes 235 & 557).");

        File.WriteAllText(Path.Combine(outDir, "blind_res4750_contacts_mesh_scope.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
