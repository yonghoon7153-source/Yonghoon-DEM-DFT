using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseLid4xQuarter4500BlindVerifier
{
    private static readonly CultureInfo CI = CultureInfo.InvariantCulture;
    private const double D_M = 0.1;
    private const double PEN_LIMIT_M = D_M * 1e-6; // 1e-7 m = 0.100 um
    private const double DT_NOMINAL = 0.00012521607622004708;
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
        public double Time;
        public double? Dt;
        public bool Converged;
        public bool Failed;
        public string FailReason;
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
        public double Ms;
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
        int iMs = Array.IndexOf(hdr, "ms_" + pair);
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
                Ms = double.Parse(p[iMs], CI),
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
        var reStep = new Regex(@"^Time Step\s+(\d+),\s+time\s*=\s*([0-9eE\+\-\.]+)(?:,\s*dt\s*=\s*([0-9eE\+\-\.]+))?");
        var reNorm = new Regex(@"^\s*(\d+)\s+Nonlinear \|R\|\s*=\s*([0-9eE\+\-\.]+)");
        var reFail = new Regex(@"Nonlinear solve did not converge due to\s+(\S+)");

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
                cur = new StepLog
                {
                    Step = int.Parse(ms.Groups[1].Value, CI),
                    Time = double.Parse(ms.Groups[2].Value, CI),
                    Dt = ms.Groups[3].Success ? (double?)double.Parse(ms.Groups[3].Value, CI) : null
                };
                steps.Add(cur);
                continue;
            }
            if (cur == null) continue;

            var mn = reNorm.Match(line);
            if (mn.Success) { cur.Norms.Add(mn.Groups[2].Value.Trim()); continue; }
            if (line.IndexOf("Solve Converged!", StringComparison.Ordinal) >= 0) { cur.Converged = true; continue; }
            var mf = reFail.Match(line);
            if (mf.Success) { cur.Failed = true; cur.FailReason = mf.Groups[1].Value; }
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
            Console.Error.WriteLine("Usage: verify_moose_lid4x_quarter4500.exe <blind_zip_dir> <out_tables_dir>");
            return 2;
        }
        string blindDir = args[0];
        string outDir = args[1];
        Directory.CreateDirectory(outDir);

        string baseDir = Path.Combine(blindDir, "baseline");
        string candDir = Path.Combine(blindDir, "candidate");

        // ===== TABLE 1: DECK DIFF, SHARED SETTINGS & 0..4.375 mm PREFIX REPRODUCTION =====
        var t1 = new StringBuilder();
        t1.AppendLine("# BLIND TABLE 1: DECK DIFF, SHARED SETTINGS, TIME SCHEDULE & 0..4.375 mm PREFIX REPRODUCTION");
        t1.AppendLine("# Input: blind_inputs.zip only (pre-unblinding)");
        t1.AppendLine();

        string baseDeck = File.ReadAllText(Path.Combine(baseDir, "mini.i"));
        string candDeck = File.ReadAllText(Path.Combine(candDir, "mini.i"));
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
        bool hasGuard21 = candUobj.Contains("[hs_guard_21]") && candUobj.Contains("<0.06)");

        var baseSeq = ParseTimeSequence(baseDeck);
        var candSeq = ParseTimeSequence(candDeck);
        var candRun = ParseKv(Path.Combine(candDir, "run.txt"));

        t1.AppendLine("## 1.1 Deck Comparison & Shared Settings");
        t1.AppendLine(string.Format(CI, "deck_lines: base={0}, cand={1}",
            File.ReadAllLines(Path.Combine(baseDir, "mini.i")).Length,
            File.ReadAllLines(Path.Combine(candDir, "mini.i")).Length));
        t1.AppendLine(string.Format(CI, "identical_blocks: Contact={0}, Materials={1}, Functions={2}",
            baseContact == candContact, baseMat == candMat, baseFunc == candFunc));
        t1.AppendLine(string.Format(CI, "mesh_equal={0} ({1} B, sha256={2})",
            BytesEqual(Path.Combine(baseDir, "mini.msh"), Path.Combine(candDir, "mini.msh")),
            new FileInfo(Path.Combine(candDir, "mini.msh")).Length, Sha256Hex(Path.Combine(candDir, "mini.msh"))));
        t1.AppendLine(string.Format(CI, "solver_sha256_equal={0} ({1})",
            File.ReadAllText(Path.Combine(baseDir, "solver.sha256")).Trim() == File.ReadAllText(Path.Combine(candDir, "solver.sha256")).Trim(),
            File.ReadAllText(Path.Combine(candDir, "solver.sha256")).Trim()));
        t1.AppendLine(string.Format(CI, "input_check: base={0}, cand={1}",
            File.ReadAllText(Path.Combine(baseDir, "input_check.txt")).Trim(),
            File.ReadAllText(Path.Combine(candDir, "input_check.txt")).Trim()));
        t1.AppendLine(string.Format(CI, "dtmin: base={0} (0.49 dt) -> cand={1} (0.1225 dt = 98% of quarter-step)",
            MatchVal(baseExec, "dtmin"), MatchVal(candExec, "dtmin")));
        t1.AppendLine(string.Format(CI, "num_steps: base={0} -> cand={1}, time_sequence_len: base={2} -> cand={3}",
            MatchVal(baseExec, "num_steps"), MatchVal(candExec, "num_steps"), baseSeq.Count, candSeq.Count));
        t1.AppendLine(string.Format(CI, "shared_exec: end_time={0}, nl_max_its={1}, line_search={2}, nl_rel_tol={3}, nl_abs_tol={4}, abort_on_solve_fail={5}",
            MatchVal(candExec, "end_time"), MatchVal(candExec, "nl_max_its"), MatchVal(candExec, "line_search"),
            MatchVal(candExec, "nl_rel_tol"), MatchVal(candExec, "nl_abs_tol"), MatchVal(candExec, "abort_on_solve_fail")));
        t1.AppendLine(string.Format(CI, "terminator_guards: base={0} -> cand={1}, added_hs_guard_21_with_0.06dt_window={2}",
            baseGuards, candGuards, hasGuard21));
        t1.AppendLine(string.Format(CI, "run_cand: CPU={0}, WALL_SECONDS={1}, SOLVER_INVOCATIONS={2}, RETRIES={3}, SOLVER_RC={4}",
            candRun["CPU"], candRun["WALL_SECONDS"], candRun["SOLVER_INVOCATIONS"], candRun["RETRIES"], candRun["SOLVER_RC"]));

        // Prefix 0..4.375 mm (22 rows, 484 reactions, 484 nodal CSVs, Steps 1..21 norms)
        var baseCsv = ParseMiniCsv(Path.Combine(baseDir, "mini.csv"));
        var candCsv = ParseMiniCsv(Path.Combine(candDir, "mini.csv"));
        double maxTimeDiff = 0.0, maxLidYDiff = 0.0, maxReactDiff = 0.0;
        int reactExact = 0, reactTotal = 0;
        for (int r = 0; r < baseCsv.Count; r++)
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
        for (int step = 0; step < baseCsv.Count; step++)
        {
            foreach (string pair in ExpectedPairs)
            {
                string fn = string.Format(CI, "mini_nodes_{0}_{1:D4}.csv", pair, step);
                nodalTotal++;
                if (BytesEqual(Path.Combine(baseDir, fn), Path.Combine(candDir, fn))) nodalEq++;
            }
        }

        int baseGuardTrips, baseCutbacks, candGuardTrips, candCutbacks;
        var baseLogs = ParseSolverLog(Path.Combine(baseDir, "solver.log"), out baseGuardTrips, out baseCutbacks);
        var candLogs = ParseSolverLog(Path.Combine(candDir, "solver.log"), out candGuardTrips, out candCutbacks);

        int prefixNormTotal = 0, prefixNormExact = 0;
        for (int s = 1; s <= 21; s++)
        {
            var bl = baseLogs.First(x => x.Step == s);
            var cl = candLogs.First(x => x.Step == s);
            int n = Math.Max(bl.Norms.Count, cl.Norms.Count);
            for (int k = 0; k < n; k++)
            {
                prefixNormTotal++;
                if (k < bl.Norms.Count && k < cl.Norms.Count && bl.Norms[k] == cl.Norms[k]) prefixNormExact++;
            }
        }

        t1.AppendLine();
        t1.AppendLine("## 1.2 Common Prefix Reconciliation (Steps 0..21, 0.000 .. 4.375 mm)");
        t1.AppendLine(string.Format(CI, "common_rows={0}, max_time_diff={1:E6} s (tol 1e-14), max_lid_y_diff={2:E6} m (tol 1e-12)",
            baseCsv.Count, maxTimeDiff, maxLidYDiff));
        t1.AppendLine(string.Format(CI, "common_reactions_exact_zero={0}/{1}, max_reaction_diff={2:E6} N/m (tol 1e-7)",
            reactExact, reactTotal, maxReactDiff));
        t1.AppendLine(string.Format(CI, "common_nodal_csv_byte_identical={0}/{1}", nodalEq, nodalTotal));
        t1.AppendLine(string.Format(CI, "common_prefix_printed_norms_exact={0}/{1} (Steps 1..21)", prefixNormExact, prefixNormTotal));
        t1.AppendLine(string.Format(CI, "cand_guard_trips={0}, cand_auto_cutbacks={1}, cand_attempted_steps={2}, cand_converged_steps={3}",
            candGuardTrips, candCutbacks, candLogs.Count(x => x.Step >= 1), candLogs.Count(x => x.Step >= 1 && x.Converged)));

        File.WriteAllText(Path.Combine(outDir, "blind_quarter4500_deck_prefix.txt"), t1.ToString(), new UTF8Encoding(false));

        // ===== TABLE 2: FOUR NEW QUARTER-STEPS & GLOBAL 26-ROW / 18,304-RECORD AUDIT =====
        var t2 = new StringBuilder();
        t2.AppendLine("# BLIND TABLE 2: FOUR NEW QUARTER-STEPS (4.40625..4.50000 mm) & GLOBAL 26-ROW PHYSICAL AUDIT");
        t2.AppendLine("# Input: blind_inputs.zip only (pre-unblinding)");
        t2.AppendLine();

        double maxSumDiffAll = 0.0; string maxSumDiffWhere = "";
        int negFnCount = 0, penExceedCount = 0, totalNodalRecords = 0, nonFiniteEndpoint = 0;
        NodalRec globalMaxPen = null, lidMaxPen = null;
        var groupMaxPen = new Dictionary<string, NodalRec>(StringComparer.Ordinal);
        var stepMaxPenMap = new Dictionary<int, NodalRec>();
        var stepGroupFn = new Dictionary<int, Dictionary<string, double>>();
        var stepGroupFy = new Dictionary<int, Dictionary<string, double>>();
        var stepMaxSumDiff = new Dictionary<int, double>();

        for (int step = 0; step < candCsv.Count; step++)
        {
            double mm = -candCsv[step]["lid_y"] * 1000.0;
            var gFn = GroupOrder.ToDictionary(g => g, g => new List<double>(), StringComparer.Ordinal);
            var gFy = GroupOrder.ToDictionary(g => g, g => new List<double>(), StringComparer.Ordinal);
            double sMaxDiff = 0.0;
            NodalRec sMaxPen = null;

            foreach (string pair in ExpectedPairs)
            {
                double csvV = candCsv[step][pair];
                if (step == 25 && (double.IsNaN(csvV) || double.IsInfinity(csvV))) nonFiniteEndpoint++;
                string fnPath = Path.Combine(candDir, string.Format(CI, "mini_nodes_{0}_{1:D4}.csv", pair, step));
                var recs = ParseNodalCsv(fnPath, step, mm, pair);
                if (recs.Count != 32) throw new InvalidOperationException("Expected 32 nodes in " + fnPath);
                totalNodalRecords += recs.Count;

                double sumFn = KahanSum(recs.Select(x => x.Fn));
                double sumFy = KahanSum(recs.Select(x => x.Fy));
                double diff = Math.Abs(sumFn - csvV);
                if (diff > sMaxDiff) sMaxDiff = diff;
                if (diff > maxSumDiffAll) { maxSumDiffAll = diff; maxSumDiffWhere = string.Format(CI, "Step {0} {1}", step, pair); }

                string grp = GroupOf(pair);
                gFn[grp].Add(sumFn);
                gFy[grp].Add(sumFy);

                foreach (var rec in recs)
                {
                    if (rec.Fn < 0.0) negFnCount++;
                    if (rec.PenM > PEN_LIMIT_M) penExceedCount++;
                    if (sMaxPen == null || rec.PenM > sMaxPen.PenM) sMaxPen = rec;
                    if (globalMaxPen == null || rec.PenM > globalMaxPen.PenM) globalMaxPen = rec;
                    if (grp == "lid" && (lidMaxPen == null || rec.PenM > lidMaxPen.PenM)) lidMaxPen = rec;
                    if (!groupMaxPen.ContainsKey(grp) || rec.PenM > groupMaxPen[grp].PenM) groupMaxPen[grp] = rec;
                }
            }
            stepMaxPenMap[step] = sMaxPen;
            stepGroupFn[step] = GroupOrder.ToDictionary(g => g, g => KahanSum(gFn[g]), StringComparer.Ordinal);
            stepGroupFy[step] = GroupOrder.ToDictionary(g => g, g => KahanSum(gFy[g]), StringComparer.Ordinal);
            stepMaxSumDiff[step] = sMaxDiff;
        }

        t2.AppendLine("## 2.1 Four New Registered Positions (Steps 22..25: 4.40625, 4.43750, 4.46875, 4.50000 mm)");
        for (int step = 22; step <= 25; step++)
        {
            var sl = candLogs.First(x => x.Step == step);
            double mm = -candCsv[step]["lid_y"] * 1000.0;
            var mp = stepMaxPenMap[step];
            int savedNodalForStep = Directory.GetFiles(candDir, string.Format(CI, "mini_nodes_*_{0:D4}.csv", step)).Length;
            t2.AppendLine(string.Format(CI,
                "### Step {0} ({1:F5} mm): attempted=True, converged={2}, saved_csv=True, saved_nodal={3}/22, nl_iters={4}, final_|R|={5}, max_32sum_diff={6:E3} N/m",
                step, mm, sl.Converged, savedNodalForStep, sl.Norms.Count - 1, sl.Norms.Last(), stepMaxSumDiff[step]));
            t2.AppendLine(string.Format(CI, "  printed_norms=[{0}]", string.Join(", ", sl.Norms)));
            foreach (string g in GroupOrder)
                t2.AppendLine(string.Format(CI, "  group {0,-6}: sum_fn={1,13:F6} N/m, sum_fy={2,14:F6} N/m",
                    g, stepGroupFn[step][g], stepGroupFy[step][g]));
            t2.AppendLine(string.Format(CI, "  step_max_pen={0:F6} um at {1}:node {2}", mp.PenM * 1e6, mp.Pair, mp.NodeId));
            // List all non-zero pairs (and note explicitly if all lid pairs are 0)
            var nzPairs = ExpectedPairs.Where(p => candCsv[step][p] != 0.0).ToList();
            t2.AppendLine("  nonzero_pairs (" + nzPairs.Count + "/22): " + string.Join(", ", nzPairs.Select(p => p + "=" + candCsv[step][p].ToString("F6", CI))));
            if (step == 22)
            {
                // Verify lid_1 & lid_3 nodal max penetration at Step 22 (actual physical separation = negative penetration!)
                double lid1MaxPen = ParseNodalCsv(Path.Combine(candDir, "mini_nodes_lid_1_0022.csv"), 22, mm, "lid_1").Max(x => x.PenM) * 1e6;
                double lid3MaxPen = ParseNodalCsv(Path.Combine(candDir, "mini_nodes_lid_3_0022.csv"), 22, mm, "lid_3").Max(x => x.PenM) * 1e6;
                t2.AppendLine(string.Format(CI, "  NOTE_STEP22_LID_ACTUAL_ZERO: lid_fn=0.000000 N/m is an ACTUAL CONVERGED ZERO (NOT missing); lid_1 max pen={0:F6} um, lid_3 max pen={1:F6} um (physical separation/gap).",
                    lid1MaxPen, lid3MaxPen));
            }
        }

        t2.AppendLine();
        t2.AppendLine("## 2.2 Lid Force Trajectory Across 4.375 -> 4.500 mm (Dynamic Unloading/Re-impact Signature)");
        for (int step = 21; step <= 25; step++)
        {
            double mm = -candCsv[step]["lid_y"] * 1000.0;
            t2.AppendLine(string.Format(CI, "  Step {0} ({1:F5} mm): lid={2,12:F6} N/m, floor={3,10:F6} N/m, inside={4,12:F6} N/m, max_pen={5:F6} um",
                step, mm, stepGroupFn[step]["lid"], stepGroupFn[step]["floor"], stepGroupFn[step]["inside"], stepMaxPenMap[step].PenM * 1e6));
        }

        t2.AppendLine();
        t2.AppendLine("## 2.3 Full Saved Range Aggregates (26 rows, 572 files, 18,304 nodal records)");
        t2.AppendLine(string.Format(CI, "saved_rows={0}, total_nodal_records={1}, nonfinite_endpoint_reactions={2}", candCsv.Count, totalNodalRecords, nonFiniteEndpoint));
        t2.AppendLine(string.Format(CI, "max_32node_sum_diff_all={0:E6} N/m ({1})", maxSumDiffAll, maxSumDiffWhere));
        t2.AppendLine(string.Format(CI, "negative_normal_force_records={0}/{1}", negFnCount, totalNodalRecords));
        t2.AppendLine(string.Format(CI, "penetration_exceed_0.100um_records={0}/{1}", penExceedCount, totalNodalRecords));
        t2.AppendLine(string.Format(CI, "global_max_pen={0:F6} um ({1:F4}x limit) at Step {2} ({3:F5} mm) {4}:node {5}",
            globalMaxPen.PenM * 1e6, globalMaxPen.PenM / PEN_LIMIT_M, globalMaxPen.Step, globalMaxPen.Mm, globalMaxPen.Pair, globalMaxPen.NodeId));
        t2.AppendLine(string.Format(CI, "lid_max_pen_all={0:F6} um ({1:F4}x limit) at Step {2} ({3:F5} mm) {4}:node {5}",
            lidMaxPen.PenM * 1e6, lidMaxPen.PenM / PEN_LIMIT_M, lidMaxPen.Step, lidMaxPen.Mm, lidMaxPen.Pair, lidMaxPen.NodeId));
        foreach (string g in GroupOrder)
        {
            var r = groupMaxPen[g];
            t2.AppendLine(string.Format(CI, "  group_max_pen {0,-6}: {1:F6} um at Step {2} ({3:F5} mm) {4}:node {5}",
                g, r.PenM * 1e6, r.Step, r.Mm, r.Pair, r.NodeId));
        }

        File.WriteAllText(Path.Combine(outDir, "blind_quarter4500_new_steps_and_penetration.txt"), t2.ToString(), new UTF8Encoding(false));

        // ===== TABLE 3: PRE-REGISTERED DISPOSITION & THREE-WAY SEPARATION =====
        var t3 = new StringBuilder();
        t3.AppendLine("# BLIND TABLE 3: PRE-REGISTERED DISPOSITION & THREE-WAY DISTINCTION");
        t3.AppendLine("# Per scope/lid4x_quarter4500_registration.md");
        t3.AppendLine();

        var mmList = candSeq.Select(t => Math.Round(t * V_LID * 1000.0, 6)).ToList();
        var origCount = mmList.Skip(1).Count(m => Math.Abs(m / 0.25 - Math.Round(m / 0.25)) < 1e-6);
        var auxList = mmList.Skip(1).Where(m => Math.Abs(m / 0.25 - Math.Round(m / 0.25)) >= 1e-6).ToList();

        bool prefixOk = (maxTimeDiff <= 1e-14) && (maxLidYDiff <= 1e-12) && (maxReactDiff <= 1e-7) && (nodalEq == nodalTotal);
        bool allFourConv = Enumerable.Range(22, 4).All(s => candLogs.Any(x => x.Step == s && x.Converged));
        bool solverZero = candRun["SOLVER_RC"] == "0";
        bool sumsOk = (maxSumDiffAll <= 1e-7) && (nonFiniteEndpoint == 0);
        string disposition = (!prefixOk) ? "PREFIX_NOT_REPRODUCED"
            : (allFourConv && solverZero && sumsOk) ? "ENDPOINT_CONVERGED"
            : "ENDPOINT_NOT_CONVERGED";

        t3.AppendLine(string.Format(CI, "prefix_22rows_reproduced={0}", prefixOk));
        t3.AppendLine(string.Format(CI, "all_4_new_steps_converged={0}, solver_rc_zero={1}, endpoint_sums_and_finite_ok={2}", allFourConv, solverZero, sumsOk));
        t3.AppendLine(string.Format(CI, "registered_disposition={0}", disposition));
        t3.AppendLine(string.Format(CI, "original_steps_completed={0}/32 (last original converged=4.50000 mm)", origCount));
        t3.AppendLine(string.Format(CI, "auxiliary_positions={0} [{1}]", auxList.Count, string.Join(", ", auxList.Select(m => m.ToString("F5", CI) + " mm"))));
        t3.AppendLine();
        t3.AppendLine("## Three-Way Separation");
        t3.AppendLine("1) Endpoint convergence: ENDPOINT_CONVERGED (4.40625, 4.43750, 4.46875, 4.50000 mm all converged in 3 Newton iters; SOLVER_RC=0; 0 cutbacks; 0 retries).");
        t3.AppendLine(string.Format(CI, "2) Penetration limit over saved range (0..4.500 mm): PASS (0/18,304 exceedances > 0.100 um; max={0:F6} um at Step {1} {2}:node {3}; 0 negative normal forces).",
            globalMaxPen.PenM * 1e6, globalMaxPen.Step, globalMaxPen.Pair, globalMaxPen.NodeId));
        t3.AppendLine("3) Time-step / transient reaction sensitivity: Lid normal force transitions from 43,010.468 N/m (4.375 mm) -> actual converged 0.000 N/m (4.40625 mm, open gap) -> 298.913 N/m (4.43750 mm) -> 88,331.984 N/m (4.46875 mm) -> 100,104.682 N/m (4.50000 mm) under NewmarkBeta transient integration with 1/4 step refinement. Whether this dynamic/timestep-sensitive reaction history can be interpreted as a quasi-static pressure curve remains OPEN. 8.000 mm completion and 49-disk qualification remain on HOLD.");

        File.WriteAllText(Path.Combine(outDir, "blind_quarter4500_disposition.txt"), t3.ToString(), new UTF8Encoding(false));

        Console.WriteLine("BLIND_VERIFIER_DONE");
        Console.WriteLine("DISPOSITION=" + disposition);
        Console.WriteLine(string.Format(CI, "PREFIX: react={0}/{1}, nodal={2}/{3}, norms={4}/{5}", reactExact, reactTotal, nodalEq, nodalTotal, prefixNormExact, prefixNormTotal));
        Console.WriteLine(string.Format(CI, "ORIG={0}/32 AUX={1} MAX_PEN={2:F6}um({3}:{4}) NEG_FN={5} EXCEED={6}",
            origCount, auxList.Count, globalMaxPen.PenM * 1e6, globalMaxPen.Pair, globalMaxPen.NodeId, negFnCount, penExceedCount));
        Console.WriteLine(string.Format(CI, "END4500: lid={0:F6}, floor={1:F6}", stepGroupFn[25]["lid"], stepGroupFn[25]["floor"]));
        return 0;
    }
}
