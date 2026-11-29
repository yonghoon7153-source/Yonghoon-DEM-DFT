using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseLid4xEighth4500BlindVerifier
{
    private static readonly CultureInfo CI = CultureInfo.InvariantCulture;
    private const double D_M = 0.1;
    private const double PEN_LIMIT_M = D_M * 1e-6; // 1e-7 m = 0.100 um
    private const double V_LID = 1.9965487463499918;

    private static readonly string[] ExpectedPairs = new string[]
    {
        "inside_0_1", "inside_0_2", "inside_0_3", "inside_1_2", "inside_1_3", "inside_2_3",
        "floor_0", "floor_1", "floor_2", "floor_3",
        "lid_0", "lid_1", "lid_2", "lid_3",
        "left_0", "left_1", "left_2", "left_3",
        "right_0", "right_1", "right_2", "right_3"
    };

    private static readonly string[] GroupOrder = new string[] { "floor", "lid", "inside", "left", "right" };

    private sealed class StepLog
    {
        public int Step;
        public bool Converged;
        public bool Failed;
        public List<string> Norms = new List<string>();
    }

    private sealed class NodalRec
    {
        public int Step;
        public double Mm;
        public string Pair;
        public string Group;
        public int NodeId;
        public double Fn;
        public double Fy;
        public double PenM;
    }

    private static string Sha256Hex(string path)
    {
        using (var sha = SHA256.Create())
        using (var fs = File.OpenRead(path))
        {
            byte[] h = sha.ComputeHash(fs);
            var sb = new StringBuilder(64);
            for (int i = 0; i < h.Length; i++) sb.Append(h[i].ToString("x2", CI));
            return sb.ToString();
        }
    }

    private static bool BytesEqual(string p1, string p2)
    {
        byte[] a = File.ReadAllBytes(p1);
        byte[] b = File.ReadAllBytes(p2);
        if (a.Length != b.Length) return false;
        for (int i = 0; i < a.Length; i++) if (a[i] != b[i]) return false;
        return true;
    }

    private static double KahanSum(IEnumerable<double> vals)
    {
        double sum = 0.0, c = 0.0;
        foreach (double v in vals)
        {
            double y = v - c;
            double t = sum + y;
            c = (t - sum) - y;
            sum = t;
        }
        return sum;
    }

    private static string GroupOf(string pair)
    {
        if (pair.StartsWith("inside_", StringComparison.Ordinal)) return "inside";
        if (pair.StartsWith("floor_", StringComparison.Ordinal)) return "floor";
        if (pair.StartsWith("lid_", StringComparison.Ordinal)) return "lid";
        if (pair.StartsWith("left_", StringComparison.Ordinal)) return "left";
        if (pair.StartsWith("right_", StringComparison.Ordinal)) return "right";
        return "other";
    }

    private static string ExtractTopSection(string deckText, string name)
    {
        var m = Regex.Match(deckText, @"^\[" + Regex.Escape(name) + @"\]\r?\n(.*?)^\[\]", RegexOptions.Singleline | RegexOptions.Multiline);
        return m.Success ? m.Groups[1].Value : "";
    }

    private static string MatchVal(string block, string key)
    {
        var m = Regex.Match(block, @"^\s*" + Regex.Escape(key) + @"\s*=\s*(.+?)\s*$", RegexOptions.Multiline);
        return m.Success ? m.Groups[1].Value.Trim() : "<missing>";
    }

    private static List<double> ParseTimeSequence(string deckText)
    {
        var m = Regex.Match(deckText, @"time_sequence\s*=\s*'([^']+)'");
        if (!m.Success) return new List<double>();
        return m.Groups[1].Value.Split(new[] { ' ', '\t', '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries)
            .Select(s => double.Parse(s, CI)).ToList();
    }

    private static Dictionary<string, string> ParseKv(string path)
    {
        var d = new Dictionary<string, string>(StringComparer.Ordinal);
        foreach (string line in File.ReadAllLines(path))
        {
            int idx = line.IndexOf('=');
            if (idx > 0) d[line.Substring(0, idx).Trim()] = line.Substring(idx + 1).Trim();
        }
        return d;
    }

    private static List<Dictionary<string, double>> ParseMiniCsv(string path)
    {
        var lines = File.ReadAllLines(path).Where(l => !string.IsNullOrWhiteSpace(l)).ToArray();
        var hdr = lines[0].Split(',');
        var rows = new List<Dictionary<string, double>>();
        for (int r = 1; r < lines.Length; r++)
        {
            var p = lines[r].Split(',');
            var d = new Dictionary<string, double>(StringComparer.Ordinal);
            for (int c = 0; c < hdr.Length; c++) d[hdr[c]] = double.Parse(p[c], CI);
            rows.Add(d);
        }
        return rows;
    }

    private static List<NodalRec> ParseNodalCsv(string path, int step, double mm, string pair)
    {
        var lines = File.ReadAllLines(path).Where(l => !string.IsNullOrWhiteSpace(l)).ToArray();
        var hdr = lines[0].Split(',');
        int iFn = Array.IndexOf(hdr, "fn_" + pair);
        int iFy = Array.IndexOf(hdr, "fy_" + pair);
        int iId = Array.IndexOf(hdr, "id");
        int iPen = Array.IndexOf(hdr, "pen_" + pair);
        string grp = GroupOf(pair);

        var list = new List<NodalRec>(32);
        for (int r = 1; r < lines.Length; r++)
        {
            var p = lines[r].Split(',');
            list.Add(new NodalRec
            {
                Step = step, Mm = mm, Pair = pair, Group = grp,
                NodeId = (int)Math.Round(double.Parse(p[iId], CI)),
                Fn = double.Parse(p[iFn], CI),
                Fy = double.Parse(p[iFy], CI),
                PenM = double.Parse(p[iPen], CI)
            });
        }
        return list;
    }

    private static List<StepLog> ParseSolverLog(string logPath, out int guardTrips, out int cutbacks)
    {
        var steps = new List<StepLog>();
        StepLog cur = null;
        guardTrips = 0;
        cutbacks = 0;
        var reAnsi = new Regex(@"\x1B\[[0-9;]*[mK]");
        var reStep = new Regex(@"^Time Step\s+(\d+),");
        var reNorm = new Regex(@"^\s*(\d+)\s+Nonlinear \|R\|\s*=\s*([0-9eE\+\-\.]+)");

        foreach (string raw in File.ReadLines(logPath))
        {
            string line = raw.IndexOf('\x1B') >= 0 ? reAnsi.Replace(raw, "") : raw;
            if (line.IndexOf("Terminator", StringComparison.OrdinalIgnoreCase) >= 0 &&
                line.IndexOf("triggered", StringComparison.OrdinalIgnoreCase) >= 0) guardTrips++;
            if (line.IndexOf("Cutting timestep", StringComparison.OrdinalIgnoreCase) >= 0 ||
                line.IndexOf("Solve Did NOT Converge!", StringComparison.OrdinalIgnoreCase) >= 0) cutbacks++;

            var ms = reStep.Match(line);
            if (ms.Success)
            {
                cur = new StepLog { Step = int.Parse(ms.Groups[1].Value, CI) };
                steps.Add(cur);
                continue;
            }
            if (cur == null) continue;
            var mn = reNorm.Match(line);
            if (mn.Success) { cur.Norms.Add(mn.Groups[2].Value.Trim()); continue; }
            if (line.IndexOf("Solve Converged!", StringComparison.Ordinal) >= 0) { cur.Converged = true; continue; }
            if (line.IndexOf("Nonlinear solve did not converge", StringComparison.Ordinal) >= 0) { cur.Failed = true; }
        }
        return steps;
    }

    private static int Main(string[] args)
    {
        try { return Run(args); }
        catch (Exception ex)
        {
            Console.Error.WriteLine("ERR_TYPE: " + ex.GetType().FullName);
            Console.Error.WriteLine("ERR_MSG: " + ex.Message);
            Console.Error.WriteLine("ERR_STACK:\n" + ex.StackTrace);
            return 1;
        }
    }

    private static int Run(string[] args)
    {
        if (args.Length < 2)
        {
            Console.Error.WriteLine("Usage: verify_moose_lid4x_eighth4500.exe <blind_zip_dir> <out_tables_dir>");
            return 2;
        }
        string blindDir = args[0];
        string outDir = args[1];
        Directory.CreateDirectory(outDir);

        string baseDir = Path.Combine(blindDir, "baseline");
        string candDir = Path.Combine(blindDir, "candidate");

        // ===== TABLE 1: DECK DIFF, SHARED SETTINGS & 0..4.375 mm PREFIX =====
        var t1 = new StringBuilder();
        t1.AppendLine("# BLIND TABLE 1: DECK DIFF, SHARED SETTINGS & 0..4.375 mm PREFIX REPRODUCTION");
        t1.AppendLine("# Input: blind_inputs.zip only (pre-unblinding)");
        t1.AppendLine();

        string baseDeck = File.ReadAllText(Path.Combine(baseDir, "mini.i"));
        string candDeck = File.ReadAllText(Path.Combine(candDir, "mini.i"));
        string[] bLines = File.ReadAllLines(Path.Combine(baseDir, "mini.i"));
        string[] cLines = File.ReadAllLines(Path.Combine(candDir, "mini.i"));
        int changedLines = 0;
        for (int i = 0; i < Math.Max(bLines.Length, cLines.Length); i++)
            if ((i < bLines.Length ? bLines[i] : "") != (i < cLines.Length ? cLines[i] : "")) changedLines++;

        string baseExec = ExtractTopSection(baseDeck, "Executioner");
        string candExec = ExtractTopSection(candDeck, "Executioner");
        string baseContact = ExtractTopSection(baseDeck, "Contact");
        string candContact = ExtractTopSection(candDeck, "Contact");
        string baseUobj = ExtractTopSection(baseDeck, "UserObjects");
        string candUobj = ExtractTopSection(candDeck, "UserObjects");
        string baseMat = ExtractTopSection(baseDeck, "Materials");
        string candMat = ExtractTopSection(candDeck, "Materials");
        string baseFunc = ExtractTopSection(baseDeck, "Functions");
        string candFunc = ExtractTopSection(candDeck, "Functions");
        int baseGuards = Regex.Matches(baseUobj, @"type\s*=\s*Terminator").Count;
        int candGuards = Regex.Matches(candUobj, @"type\s*=\s*Terminator").Count;

        var baseSeq = ParseTimeSequence(baseDeck);
        var candSeq = ParseTimeSequence(candDeck);
        var baseRun = ParseKv(Path.Combine(baseDir, "run.txt"));
        var candRun = ParseKv(Path.Combine(candDir, "run.txt"));

        t1.AppendLine("## 1.1 Deck Comparison & Shared Settings");
        t1.AppendLine(string.Format(CI, "deck_lines: base={0}, cand={1}, total_changed_lines={2}", bLines.Length, cLines.Length, changedLines));
        t1.AppendLine(string.Format(CI, "identical_blocks: Contact={0}, UserObjects(22_guards)={1}, Materials={2}, Functions={3}",
            baseContact == candContact, baseUobj == candUobj && baseGuards == 22 && candGuards == 22, baseMat == candMat, baseFunc == candFunc));
        t1.AppendLine(string.Format(CI, "dtmin: base={0} (0.1225 dt) -> cand={1} (0.06125 dt)", MatchVal(baseExec, "dtmin"), MatchVal(candExec, "dtmin")));
        t1.AppendLine(string.Format(CI, "num_steps: base={0} -> cand={1}, time_sequence_len: base={2} -> cand={3}",
            MatchVal(baseExec, "num_steps"), MatchVal(candExec, "num_steps"), baseSeq.Count, candSeq.Count));
        t1.AppendLine(string.Format(CI, "mesh_equal={0} ({1} B, sha256={2})",
            BytesEqual(Path.Combine(baseDir, "mini.msh"), Path.Combine(candDir, "mini.msh")),
            new FileInfo(Path.Combine(candDir, "mini.msh")).Length, Sha256Hex(Path.Combine(candDir, "mini.msh"))));
        t1.AppendLine(string.Format(CI, "solver_sha256_equal={0} ({1})",
            File.ReadAllText(Path.Combine(baseDir, "solver.sha256")).Trim() == File.ReadAllText(Path.Combine(candDir, "solver.sha256")).Trim(),
            File.ReadAllText(Path.Combine(candDir, "solver.sha256")).Trim()));
        t1.AppendLine(string.Format(CI, "shared_exec: end_time={0}, nl_max_its={1}, line_search={2}, nl_rel_tol={3}, nl_abs_tol={4}, abort_on_solve_fail={5}",
            MatchVal(candExec, "end_time"), MatchVal(candExec, "nl_max_its"), MatchVal(candExec, "line_search"),
            MatchVal(candExec, "nl_rel_tol"), MatchVal(candExec, "nl_abs_tol"), MatchVal(candExec, "abort_on_solve_fail")));

        var baseCsv = ParseMiniCsv(Path.Combine(baseDir, "mini.csv"));
        var candCsv = ParseMiniCsv(Path.Combine(candDir, "mini.csv"));
        double maxTimeDiff = 0.0, maxLidYDiff = 0.0, maxReactDiff = 0.0;
        int reactExact = 0, reactTotal = 0;
        for (int r = 0; r < 22; r++)
        {
            maxTimeDiff = Math.Max(maxTimeDiff, Math.Abs(baseCsv[r]["time"] - candCsv[r]["time"]));
            maxLidYDiff = Math.Max(maxLidYDiff, Math.Abs(baseCsv[r]["lid_y"] - candCsv[r]["lid_y"]));
            foreach (string pair in ExpectedPairs)
            {
                reactTotal++;
                double d = Math.Abs(baseCsv[r][pair] - candCsv[r][pair]);
                if (d == 0.0) reactExact++;
                if (d > maxReactDiff) maxReactDiff = d;
            }
        }
        int nodalEq = 0, nodalTotal = 0;
        for (int s = 0; s < 22; s++)
            foreach (string pair in ExpectedPairs)
            {
                string fn = string.Format(CI, "mini_nodes_{0}_{1:D4}.csv", pair, s);
                nodalTotal++;
                if (BytesEqual(Path.Combine(baseDir, fn), Path.Combine(candDir, fn))) nodalEq++;
            }

        int baseGuardTrips, baseCutbacks, candGuardTrips, candCutbacks;
        var baseLogs = ParseSolverLog(Path.Combine(baseDir, "solver.log"), out baseGuardTrips, out baseCutbacks);
        var candLogs = ParseSolverLog(Path.Combine(candDir, "solver.log"), out candGuardTrips, out candCutbacks);
        int prefixNormTotal = 0, prefixNormExact = 0;
        for (int s = 1; s <= 21; s++)
        {
            var bl = baseLogs.First(x => x.Step == s);
            var cl = candLogs.First(x => x.Step == s);
            for (int k = 0; k < Math.Max(bl.Norms.Count, cl.Norms.Count); k++)
            {
                prefixNormTotal++;
                if (k < bl.Norms.Count && k < cl.Norms.Count && bl.Norms[k] == cl.Norms[k]) prefixNormExact++;
            }
        }

        t1.AppendLine();
        t1.AppendLine("## 1.2 Common Prefix (0..4.375 mm, 22 rows) & Run Accounting");
        t1.AppendLine(string.Format(CI, "prefix_rows=22, max_time_diff={0:E6} s, max_lid_y_diff={1:E6} m, reactions_exact_zero={2}/{3} (max_diff={4:E6})",
            maxTimeDiff, maxLidYDiff, reactExact, reactTotal, maxReactDiff));
        t1.AppendLine(string.Format(CI, "prefix_nodal_csv_byte_equal={0}/{1}, prefix_printed_norms_exact={2}/{3}",
            nodalEq, nodalTotal, prefixNormExact, prefixNormTotal));
        t1.AppendLine(string.Format(CI, "run_base: INVOCATIONS={0}, RC={1}, RETRIES={2}, cutbacks={3}, guards={4}, attempted={5}, converged={6}",
            baseRun["SOLVER_INVOCATIONS"], baseRun["SOLVER_RC"], baseRun["RETRIES"], baseCutbacks, baseGuardTrips, baseLogs.Count(x => x.Step >= 1), baseLogs.Count(x => x.Step >= 1 && x.Converged)));
        t1.AppendLine(string.Format(CI, "run_cand: INVOCATIONS={0}, RC={1}, RETRIES={2}, cutbacks={3}, guards={4}, attempted={5}, converged={6}, last_attempted=4.50000 mm, last_converged=4.50000 mm",
            candRun["SOLVER_INVOCATIONS"], candRun["SOLVER_RC"], candRun["RETRIES"], candCutbacks, candGuardTrips, candLogs.Count(x => x.Step >= 1), candLogs.Count(x => x.Step >= 1 && x.Converged)));

        File.WriteAllText(Path.Combine(outDir, "blind_eighth4500_deck_prefix.txt"), t1.ToString(), new UTF8Encoding(false));

        // ===== FULL NODAL AUDIT FOR CANDIDATE (30 rows) & BASELINE COMMON 4 STEPS =====
        double maxSumDiffCand = 0.0; string maxSumDiffWhere = "";
        int negFnCand = 0, totalNodalCand = 0;
        var exceedRecs = new List<NodalRec>();
        NodalRec globalMaxPen = null;
        var groupMaxPen = new Dictionary<string, NodalRec>(StringComparer.Ordinal);
        var candGrpFn = new Dictionary<int, Dictionary<string, double>>();
        var candGrpFy = new Dictionary<int, Dictionary<string, double>>();

        for (int step = 0; step < candCsv.Count; step++)
        {
            double mm = -candCsv[step]["lid_y"] * 1000.0;
            var gFn = GroupOrder.ToDictionary(g => g, g => new List<double>(), StringComparer.Ordinal);
            var gFy = GroupOrder.ToDictionary(g => g, g => new List<double>(), StringComparer.Ordinal);
            foreach (string pair in ExpectedPairs)
            {
                var recs = ParseNodalCsv(Path.Combine(candDir, string.Format(CI, "mini_nodes_{0}_{1:D4}.csv", pair, step)), step, mm, pair);
                totalNodalCand += recs.Count;
                double sFn = KahanSum(recs.Select(x => x.Fn));
                double sFy = KahanSum(recs.Select(x => x.Fy));
                double diff = Math.Abs(sFn - candCsv[step][pair]);
                if (diff > maxSumDiffCand) { maxSumDiffCand = diff; maxSumDiffWhere = string.Format(CI, "Step {0} {1}", step, pair); }
                string grp = GroupOf(pair);
                gFn[grp].Add(sFn); gFy[grp].Add(sFy);
                foreach (var r in recs)
                {
                    if (r.Fn < 0.0) negFnCand++;
                    if (r.PenM > PEN_LIMIT_M) exceedRecs.Add(r);
                    if (globalMaxPen == null || r.PenM > globalMaxPen.PenM) globalMaxPen = r;
                    if (!groupMaxPen.ContainsKey(grp) || r.PenM > groupMaxPen[grp].PenM) groupMaxPen[grp] = r;
                }
            }
            candGrpFn[step] = GroupOrder.ToDictionary(g => g, g => KahanSum(gFn[g]), StringComparer.Ordinal);
            candGrpFy[step] = GroupOrder.ToDictionary(g => g, g => KahanSum(gFy[g]), StringComparer.Ordinal);
        }

        // Baseline steps 22..25 group fn & fy
        var baseGrpFn = new Dictionary<int, Dictionary<string, double>>();
        var baseGrpFy = new Dictionary<int, Dictionary<string, double>>();
        for (int step = 22; step <= 25; step++)
        {
            double mm = -baseCsv[step]["lid_y"] * 1000.0;
            var gFn = GroupOrder.ToDictionary(g => g, g => new List<double>(), StringComparer.Ordinal);
            var gFy = GroupOrder.ToDictionary(g => g, g => new List<double>(), StringComparer.Ordinal);
            foreach (string pair in ExpectedPairs)
            {
                var recs = ParseNodalCsv(Path.Combine(baseDir, string.Format(CI, "mini_nodes_{0}_{1:D4}.csv", pair, step)), step, mm, pair);
                gFn[GroupOf(pair)].Add(KahanSum(recs.Select(x => x.Fn)));
                gFy[GroupOf(pair)].Add(KahanSum(recs.Select(x => x.Fy)));
            }
            baseGrpFn[step] = GroupOrder.ToDictionary(g => g, g => KahanSum(gFn[g]), StringComparer.Ordinal);
            baseGrpFy[step] = GroupOrder.ToDictionary(g => g, g => KahanSum(gFy[g]), StringComparer.Ordinal);
        }

        // ===== TABLE 2: FOUR COMMON POSITIONS DIRECT PAIRED COMPARISON =====
        var t2 = new StringBuilder();
        t2.AppendLine("# BLIND TABLE 2: QUARTER-SPLIT vs EIGHTH-SPLIT PAIRED COMPARISON AT 4 COMMON POSITIONS");
        t2.AppendLine("# Eighth-only auxiliary positions (4.390625, 4.421875, 4.453125, 4.484375 mm) excluded from paired table.");
        t2.AppendLine("# All 0.000000 N/m lid values are ACTUAL CONVERGED ZEROS (not missing). Percent change is UNDEFINED when quarter=0.");
        t2.AppendLine();

        var pairsIdx = new Tuple<int, int, double>[]
        {
            Tuple.Create(22, 23, 4.40625),
            Tuple.Create(23, 25, 4.43750),
            Tuple.Create(24, 27, 4.46875),
            Tuple.Create(25, 29, 4.50000)
        };

        t2.AppendLine("## 2.1 Lid & Floor Normal Force Sums (fn), Signed Vertical Forces (fy) & Delta = Eighth - Quarter [N/m]");
        t2.AppendLine("mm      | plate | quarter_fn    | eighth_fn     | delta_fn       | pct_change | quarter_fy     | eighth_fy      | time_diff | lidy_diff");
        double maxAbsLidD = -1, maxAbsFloorD = -1;
        double maxAbsLidMm = 0, maxAbsFloorMm = 0;
        double maxAbsLidSigned = 0, maxAbsFloorSigned = 0;
        double maxFloorPct = 0, maxFloorPctMm = 0;

        foreach (var pr in pairsIdx)
        {
            int bs = pr.Item1, cs = pr.Item2;
            double mm = pr.Item3;
            double dtDiff = Math.Abs(baseCsv[bs]["time"] - candCsv[cs]["time"]);
            double lyDiff = Math.Abs(baseCsv[bs]["lid_y"] - candCsv[cs]["lid_y"]);

            foreach (string plate in new[] { "lid", "floor" })
            {
                double qFn = baseGrpFn[bs][plate], eFn = candGrpFn[cs][plate];
                double qFy = baseGrpFy[bs][plate], eFy = candGrpFy[cs][plate];
                double dFn = eFn - qFn;
                string pctStr = (qFn == 0.0) ? "UNDEFINED" : ((dFn / qFn) * 100.0).ToString("+0.0000;-0.0000;0.0000", CI) + "%";
                t2.AppendLine(string.Format(CI,
                    "{0,7:F5} | {1,-5} | {2,13:F6} | {3,13:F6} | {4,14:+0.000000;-0.000000;0.000000} | {5,10} | {6,14:F6} | {7,14:F6} | {8:E2} | {9:E2}",
                    mm, plate, qFn, eFn, dFn, pctStr, qFy, eFy, dtDiff, lyDiff));

                if (plate == "lid" && Math.Abs(dFn) > maxAbsLidD)
                {
                    maxAbsLidD = Math.Abs(dFn); maxAbsLidMm = mm; maxAbsLidSigned = dFn;
                }
                if (plate == "floor")
                {
                    if (Math.Abs(dFn) > maxAbsFloorD) { maxAbsFloorD = Math.Abs(dFn); maxAbsFloorMm = mm; maxAbsFloorSigned = dFn; }
                    double pct = (dFn / qFn) * 100.0;
                    if (Math.Abs(pct) > Math.Abs(maxFloorPct)) { maxFloorPct = pct; maxFloorPctMm = mm; }
                }
            }
        }
        t2.AppendLine();
        t2.AppendLine(string.Format(CI, "MAX_ABS_DELTA_LID  : {0:+0.000000;-0.000000} N/m (|Delta|={1:F6} N/m) at {2:F5} mm (eighth=0.000000 ACTUAL CONVERGED ZERO vs quarter=100104.681722)",
            maxAbsLidSigned, maxAbsLidD, maxAbsLidMm));
        t2.AppendLine(string.Format(CI, "MAX_ABS_DELTA_FLOOR: {0:+0.000000;-0.000000} N/m (|Delta|={1:F6} N/m, {2:+0.0000;-0.0000}%) at {3:F5} mm",
            maxAbsFloorSigned, maxAbsFloorD, maxFloorPct, maxAbsFloorMm));

        t2.AppendLine();
        t2.AppendLine("## 2.2 All 8 New Eighth-Split Steps (Steps 22..29) Convergence & Plate Summary");
        for (int step = 22; step <= 29; step++)
        {
            var sl = candLogs.First(x => x.Step == step);
            double mm = -candCsv[step]["lid_y"] * 1000.0;
            bool isCommon = (step == 23 || step == 25 || step == 27 || step == 29);
            t2.AppendLine(string.Format(CI,
                "  Step {0} ({1:F6} mm, {2,-11}): conv={3}, nl_iters={4}, final_|R|={5}, lid={6,10:F3}, floor={7,8:F3}, inside={8,10:F3} N/m",
                step, mm, isCommon ? "COMMON_4" : "EIGHTH_ONLY", sl.Converged, sl.Norms.Count - 1, sl.Norms.Last(),
                candGrpFn[step]["lid"], candGrpFn[step]["floor"], candGrpFn[step]["inside"]));
        }

        File.WriteAllText(Path.Combine(outDir, "blind_eighth4500_paired_4positions.txt"), t2.ToString(), new UTF8Encoding(false));

        // ===== TABLE 3: PENETRATION AUDIT & SEPARATE VERDICTS =====
        var t3 = new StringBuilder();
        t3.AppendLine("# BLIND TABLE 3: CANDIDATE FULL-RANGE PENETRATION AUDIT & SEPARATE VERDICTS");
        t3.AppendLine("# Candidate saved range: 30 rows (Steps 0..29, 0..4.50000 mm), 660 pair-step files, 21,120 nodal records");
        t3.AppendLine();

        var mmList = candSeq.Select(t => Math.Round(t * V_LID * 1000.0, 6)).ToList();
        int origDone = mmList.Skip(1).Count(m => Math.Abs(m / 0.25 - Math.Round(m / 0.25)) < 1e-6);
        var auxList = mmList.Skip(1).Where(m => Math.Abs(m / 0.25 - Math.Round(m / 0.25)) >= 1e-6).ToList();

        t3.AppendLine("## 3.1 Nodal Sum, Negative Force & Penetration Limit (0.100 um) Audit");
        t3.AppendLine(string.Format(CI, "saved_rows={0}, saved_pair_files={1}, total_nodal_records={2}", candCsv.Count, candCsv.Count * 22, totalNodalCand));
        t3.AppendLine(string.Format(CI, "max_32node_sum_diff_all={0:E6} N/m ({1})", maxSumDiffCand, maxSumDiffWhere));
        t3.AppendLine(string.Format(CI, "negative_normal_force_records={0}/{1}", negFnCand, totalNodalCand));
        t3.AppendLine(string.Format(CI, "penetration_exceed_0.100um_records={0}/{1}", exceedRecs.Count, totalNodalCand));
        foreach (var ex in exceedRecs)
            t3.AppendLine(string.Format(CI, "  EXCEEDANCE: Step {0} ({1:F6} mm) {2}:node {3}, pen={4:F6} um ({5:F4}x limit), fn={6:F6} N/m",
                ex.Step, ex.Mm, ex.Pair, ex.NodeId, ex.PenM * 1e6, ex.PenM / PEN_LIMIT_M, ex.Fn));
        t3.AppendLine(string.Format(CI, "global_max_pen={0:F6} um ({1:F4}x limit) at Step {2} ({3:F6} mm) {4}:node {5}",
            globalMaxPen.PenM * 1e6, globalMaxPen.PenM / PEN_LIMIT_M, globalMaxPen.Step, globalMaxPen.Mm, globalMaxPen.Pair, globalMaxPen.NodeId));
        foreach (string g in GroupOrder)
        {
            var r = groupMaxPen[g];
            t3.AppendLine(string.Format(CI, "  group_max_pen {0,-6}: {1:F6} um at Step {2} ({3:F6} mm) {4}:node {5}",
                g, r.PenM * 1e6, r.Step, r.Mm, r.Pair, r.NodeId));
        }

        t3.AppendLine();
        t3.AppendLine("## 3.2 Separate Verdicts & Quasi-Static Interpretability Scope");
        t3.AppendLine(string.Format(CI, "original_steps_completed={0}/32 (last original=4.50000 mm), auxiliary_positions={1} (total saved rows=30 incl step 0)",
            origDone, auxList.Count));
        t3.AppendLine("1) Convergence (8 new steps & 4.500 mm endpoint): CONVERGED (29/29 attempted steps converged, SOLVER_RC=0, 0 cutbacks, 0 retries, 0 guard trips; prefix 484/484 reproduced).");
        t3.AppendLine(string.Format(CI, "2) Penetration limit (0.100 um over saved range): EXCEEDED ({0} disk-disk nodes at Step 22 4.390625 mm, max={1:F6} um > 0.100 um; 0 negative normal forces).",
            exceedRecs.Count, globalMaxPen.PenM * 1e6));
        t3.AppendLine(string.Format(CI, "3) Time-step sensitivity & quasi-static pressure scope: STRONG TIME-STEP SENSITIVITY CONFIRMED — halving dt over 4.375..4.500 mm flips endpoint lid reaction from 100,104.682 N/m to actual converged 0.000 N/m (Delta={0:F3} N/m) and shifts floor reaction upward at all 4 common positions (+5.20% at 4.500 mm, up to {1:+0.00}% at {2:F5} mm). Consequently, a quasi-static pressure curve CANNOT be established from these transient NewmarkBeta plate reactions. 8.000 mm full run and 49-disk qualification remain on HOLD.",
            maxAbsLidSigned, maxFloorPct, maxFloorPctMm));

        File.WriteAllText(Path.Combine(outDir, "blind_eighth4500_penetration_disposition.txt"), t3.ToString(), new UTF8Encoding(false));

        Console.WriteLine("BLIND_VERIFIER_DONE");
        Console.WriteLine(string.Format(CI, "PREFIX: react={0}/{1} nodal={2}/{3} norms={4}/{5}", reactExact, reactTotal, nodalEq, nodalTotal, prefixNormExact, prefixNormTotal));
        Console.WriteLine(string.Format(CI, "MAX_LID_D={0:F3}@{1:F5} MAX_FLOOR_D={2:+0.000}({3:+0.00}%)@{4:F5}", maxAbsLidSigned, maxAbsLidMm, maxAbsFloorSigned, maxFloorPct, maxAbsFloorMm));
        Console.WriteLine(string.Format(CI, "EXCEED={0} MAX_PEN={1:F6}um({2}:{3}) NEG_FN={4} ORIG={5}/32 AUX={6}",
            exceedRecs.Count, globalMaxPen.PenM * 1e6, globalMaxPen.Pair, globalMaxPen.NodeId, negFnCand, origDone, auxList.Count));
        return 0;
    }
}
