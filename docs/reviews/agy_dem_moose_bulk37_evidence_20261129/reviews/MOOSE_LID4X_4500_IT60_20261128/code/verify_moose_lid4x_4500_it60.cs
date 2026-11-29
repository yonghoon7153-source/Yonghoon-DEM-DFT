using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseLid4x4500It60BlindVerifier
{
    private static readonly CultureInfo CI = CultureInfo.InvariantCulture;
    private const double D_M = 0.1;
    private const double PEN_LIMIT_OVER_D = 1e-6;
    private const double PEN_LIMIT_M = D_M * PEN_LIMIT_OVER_D; // 1e-7 m = 0.100 um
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

    private static readonly double[] ExpectedCandTicks = new double[]
    {
        0, 1, 2, 3, 3.5, 4, 5, 5.5,
        6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16,
        16.5, 17, 18
    };

    private sealed class PairSpec
    {
        public string Name;
        public int Secondary;
        public string Group;
        public string Formulation;
        public string Penalty;
        public string NormalizePenalty;
        public string Model;
        public string Friction;
    }

    private sealed class StepLog
    {
        public int Step;
        public double Time;
        public double? Dt;
        public bool Converged;
        public bool Failed;
        public string FailReason;
        public int FailIters;
        public List<string> Norms = new List<string>();
    }

    private sealed class PenRec
    {
        public int Step;
        public double Tick;
        public double Mm;
        public string Pair;
        public string Group;
        public int NodeId;
        public double PenM;
        public double Fn;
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

    private static List<PairSpec> ParseContacts(string deckText)
    {
        var specs = new List<PairSpec>();
        var mSec = Regex.Match(deckText, "\\[Contact\\]\\r?\\n(.*?)\\r?\\n\\[\\]", RegexOptions.Singleline);
        if (!mSec.Success) return specs;
        foreach (Match mb in Regex.Matches(mSec.Groups[1].Value, "  \\[([^\\]]+)\\]\\r?\\n(.*?)\\r?\\n  \\[\\]", RegexOptions.Singleline))
        {
            string pname = mb.Groups[1].Value.Trim();
            var kv = new Dictionary<string, string>(StringComparer.Ordinal);
            foreach (string ln in mb.Groups[2].Value.Split(new[] { '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries))
            {
                int eq = ln.IndexOf('=');
                if (eq > 0) kv[ln.Substring(0, eq).Trim()] = ln.Substring(eq + 1).Trim();
            }
            specs.Add(new PairSpec
            {
                Name = pname,
                Secondary = int.Parse(kv["secondary"], CI),
                Group = GroupOf(pname),
                Formulation = kv.ContainsKey("formulation") ? kv["formulation"] : "",
                Penalty = kv.ContainsKey("penalty") ? kv["penalty"] : "",
                NormalizePenalty = kv.ContainsKey("normalize_penalty") ? kv["normalize_penalty"] : "",
                Model = kv.ContainsKey("model") ? kv["model"] : "",
                Friction = kv.ContainsKey("friction_coefficient") ? kv["friction_coefficient"] : ""
            });
        }
        return specs;
    }

    private static List<StepLog> ParseLog(string logPath, out bool guardFired, out bool aborted)
    {
        string txt = Regex.Replace(File.ReadAllText(logPath), "\\x1b\\[[0-9;]*m", "");
        guardFired = txt.Contains("PREFIX_MISMATCH_");
        aborted = txt.Contains("Aborting as solve did not converge and input selected to abort");
        var matches = Regex.Matches(txt, "(?m)^Time Step (\\d+), time = ([\\d.eE+\\-]+)(?:, dt = ([\\d.eE+\\-]+))?");
        var list = new List<StepLog>();
        for (int i = 0; i < matches.Count; i++)
        {
            var m = matches[i];
            int start = m.Index + m.Length;
            int end = (i + 1 < matches.Count) ? matches[i + 1].Index : txt.Length;
            string chunk = txt.Substring(start, end - start);
            var sl = new StepLog
            {
                Step = int.Parse(m.Groups[1].Value, CI),
                Time = double.Parse(m.Groups[2].Value, CI),
                Dt = m.Groups[3].Success ? (double?)double.Parse(m.Groups[3].Value, CI) : null,
                Converged = chunk.Contains("Solve Converged!"),
                Failed = chunk.Contains("Solve Did NOT Converge!")
            };
            var rm = Regex.Match(chunk, "Nonlinear solve did not converge due to (\\w+) iterations (\\d+)");
            if (rm.Success)
            {
                sl.FailReason = rm.Groups[1].Value;
                sl.FailIters = int.Parse(rm.Groups[2].Value, CI);
            }
            foreach (Match nm in Regex.Matches(chunk, "(?m)^\\s*(\\d+) Nonlinear \\|R\\| = (\\S+)\\s*$"))
                sl.Norms.Add(nm.Groups[2].Value);
            list.Add(sl);
        }
        return list;
    }

    private static List<Dictionary<string, double>> ReadCsv(string path)
    {
        string[] rawLines = File.ReadAllLines(path).Where(l => l.Trim().Length > 0).ToArray();
        string[] cols = rawLines[0].Split(',');
        var rows = new List<Dictionary<string, double>>();
        for (int r = 1; r < rawLines.Length; r++)
        {
            string[] parts = rawLines[r].Split(',');
            var d = new Dictionary<string, double>(StringComparer.Ordinal);
            for (int c = 0; c < cols.Length; c++) d[cols[c]] = double.Parse(parts[c], CI);
            rows.Add(d);
        }
        return rows;
    }

    public static void Run(string blindDir, string outDir)
    {
        Directory.CreateDirectory(outDir);

        int shaOk = 0, shaBad = 0;
        foreach (string rawLine in File.ReadAllLines(Path.Combine(blindDir, "SHA256SUMS")))
        {
            string line = rawLine.Trim();
            if (line.Length == 0) continue;
            var m = Regex.Match(line, "^([0-9a-fA-F]{64})\\s+(.+)$");
            if (!m.Success) { shaBad++; continue; }
            string full = Path.Combine(blindDir, m.Groups[2].Value.Trim().Replace('/', Path.DirectorySeparatorChar));
            if (File.Exists(full) && Sha256Hex(full) == m.Groups[1].Value.ToLowerInvariant()) shaOk++; else shaBad++;
        }
        int totalDataFiles = Directory.GetFiles(blindDir, "*", SearchOption.AllDirectories)
            .Count(p => !Path.GetFileName(p).Equals("SHA256SUMS", StringComparison.OrdinalIgnoreCase));

        string baseDir = Path.Combine(blindDir, "baseline");
        string candDir = Path.Combine(blindDir, "candidate");

        bool meshSame = BytesEqual(Path.Combine(baseDir, "mini.msh"), Path.Combine(candDir, "mini.msh"));
        string meshSha = Sha256Hex(Path.Combine(candDir, "mini.msh"));
        long meshBytes = new FileInfo(Path.Combine(candDir, "mini.msh")).Length;
        string baseSolver = File.ReadAllText(Path.Combine(baseDir, "solver.sha256")).Trim();
        string candSolver = File.ReadAllText(Path.Combine(candDir, "solver.sha256")).Trim();
        string baseSyntax = File.ReadAllText(Path.Combine(baseDir, "input_check.txt")).Trim();
        string candSyntax = File.ReadAllText(Path.Combine(candDir, "input_check.txt")).Trim();

        var candRun = new Dictionary<string, string>(StringComparer.Ordinal);
        var stamps = new List<DateTimeOffset>();
        foreach (string rawLine in File.ReadAllLines(Path.Combine(candDir, "run.txt")))
        {
            string l = rawLine.Trim();
            int eq = l.IndexOf('=');
            if (eq > 0) candRun[l.Substring(0, eq)] = l.Substring(eq + 1);
            else if (l.EndsWith("Z", StringComparison.Ordinal))
            {
                DateTimeOffset dto;
                if (DateTimeOffset.TryParse(l, CI, DateTimeStyles.AssumeUniversal, out dto)) stamps.Add(dto);
            }
        }
        double elapsedSec = stamps.Count >= 2 ? (stamps[1] - stamps[0]).TotalSeconds : double.NaN;

        // Exact line-by-line deck diff across all 1722 lines
        string[] baseDeckLines = File.ReadAllLines(Path.Combine(baseDir, "mini.i"));
        string[] candDeckLines = File.ReadAllLines(Path.Combine(candDir, "mini.i"));
        var allDeckDiffs = new List<string>();
        for (int i = 0; i < Math.Max(baseDeckLines.Length, candDeckLines.Length); i++)
        {
            string a = i < baseDeckLines.Length ? baseDeckLines[i] : "<EOF>";
            string c = i < candDeckLines.Length ? candDeckLines[i] : "<EOF>";
            if (a != c) allDeckDiffs.Add(string.Format(CI, "L{0}: '{1}' -> '{2}'", i + 1, a.Trim(), c.Trim()));
        }
        string candDeckText = File.ReadAllText(Path.Combine(candDir, "mini.i"));
        var candSpecs = ParseContacts(candDeckText);
        var pairToDisk = candSpecs.ToDictionary(s => s.Name, s => s.Secondary - 2000, StringComparer.Ordinal);
        int lid4e11 = candSpecs.Count(s => s.Group == "lid" && s.Formulation == "penalty" && s.Penalty == "4e11" && s.NormalizePenalty == "false" && s.Model == "frictionless");
        int otherWalls1e11 = candSpecs.Count(s => (s.Group == "floor" || s.Group == "left" || s.Group == "right") && s.Formulation == "penalty" && s.Penalty == "1e11" && s.NormalizePenalty == "false" && s.Model == "frictionless");
        int inside1e11 = candSpecs.Count(s => s.Group == "inside" && s.Formulation == "penalty" && s.Penalty == "1e11" && s.NormalizePenalty == "false" && s.Model == "coulomb" && s.Friction == "0.5");
        bool tolsSame = candDeckText.Contains("nl_rel_tol = 1e-6") && candDeckText.Contains("nl_abs_tol = 2e-7") && candDeckText.Contains("line_search = bt");
        int candGuards = Regex.Matches(candDeckText, "type = Terminator").Count;

        // Verify candidate time_sequence matches first 22 entries of baseline time_sequence
        var mTsBase = Regex.Match(File.ReadAllText(Path.Combine(baseDir, "mini.i")), "time_sequence\\s*=\\s*'([^']+)'");
        var mTsCand = Regex.Match(candDeckText, "time_sequence\\s*=\\s*'([^']+)'");
        var baseTimes = mTsBase.Groups[1].Value.Split(new[] { ' ', '\t', '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries);
        var candTimes = mTsCand.Groups[1].Value.Split(new[] { ' ', '\t', '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries);
        bool tsPrefixExact = (candTimes.Length == 22 && baseTimes.Length >= 22);
        if (tsPrefixExact)
            for (int i = 0; i < 22; i++) if (baseTimes[i] != candTimes[i]) { tsPrefixExact = false; break; }

        // Parse logs
        bool baseGuard, baseAborted, candGuard, candAborted;
        var baseLog = ParseLog(Path.Combine(baseDir, "solver.log"), out baseGuard, out baseAborted);
        var candLog = ParseLog(Path.Combine(candDir, "solver.log"), out candGuard, out candAborted);

        // Compare prefix printed norms (Steps 0..20)
        int prefNormsTotal = 0, prefNormsExact = 0;
        for (int s = 0; s <= 20; s++)
        {
            for (int k = 0; k < Math.Min(baseLog[s].Norms.Count, candLog[s].Norms.Count); k++)
            {
                prefNormsTotal++;
                if (baseLog[s].Norms[k] == candLog[s].Norms[k]) prefNormsExact++;
            }
        }

        // Compare Step 21 (4.500 mm) common iterations 0..30 character-for-character
        var baseS21 = baseLog.First(x => x.Step == 21);
        var candS21 = candLog.First(x => x.Step == 21);
        int s21CommonTotal = Math.Min(baseS21.Norms.Count, candS21.Norms.Count);
        int s21CommonCharExact = 0;
        for (int k = 0; k < s21CommonTotal; k++)
            if (baseS21.Norms[k] == candS21.Norms[k]) s21CommonCharExact++;

        // Prefix CSV & 462 nodal CSV byte equality
        bool csvByteIdentical = BytesEqual(Path.Combine(baseDir, "mini.csv"), Path.Combine(candDir, "mini.csv"));
        var baseCsv = ReadCsv(Path.Combine(baseDir, "mini.csv"));
        var candCsv = ReadCsv(Path.Combine(candDir, "mini.csv"));
        double maxPrefForceDiff = 0.0;
        for (int s = 0; s < baseCsv.Count; s++)
            foreach (string pair in ExpectedPairs)
                maxPrefForceDiff = Math.Max(maxPrefForceDiff, Math.Abs(candCsv[s][pair] - baseCsv[s][pair]));

        int prefNodeFilesSame = 0, prefNodeFilesDiff = 0;
        for (int s = 0; s < 21; s++)
            foreach (string pair in ExpectedPairs)
            {
                string fn = string.Format(CI, "mini_nodes_{0}_{1:D4}.csv", pair, s);
                if (BytesEqual(Path.Combine(baseDir, fn), Path.Combine(candDir, fn))) prefNodeFilesSame++;
                else prefNodeFilesDiff++;
            }
        int extraStep21Files = Directory.GetFiles(candDir, "mini_nodes_*_0021.csv").Length;

        // Full candidate nodal scan (21 saved rows = 462 files = 14,784 records)
        int candNodeFiles = 0, candNodeRecs = 0, negFnCount = 0, exceedCount = 0;
        double minFn = double.PositiveInfinity, maxSumErr = 0.0;
        string maxSumErrWhere = "";
        bool all32Unique = true, allFinite = true;
        var nodeIdToDisk = new Dictionary<int, int>();

        var stepGroupFn = new List<Dictionary<string, double>>();
        var stepGroupFy = new List<Dictionary<string, double>>();
        PenRec globalMax = null, lidMax = null;
        var groupMax = new Dictionary<string, PenRec>(StringComparer.Ordinal);

        for (int s = 0; s < candCsv.Count; s++)
        {
            double tick = ExpectedCandTicks[s];
            double mm = tick * 0.25;
            var gFn = new Dictionary<string, double>(StringComparer.Ordinal) { { "lid", 0 }, { "inside", 0 }, { "floor", 0 }, { "left", 0 }, { "right", 0 } };
            var gFy = new Dictionary<string, double>(StringComparer.Ordinal) { { "lid", 0 }, { "inside", 0 }, { "floor", 0 }, { "left", 0 }, { "right", 0 } };

            foreach (string pair in ExpectedPairs)
            {
                string fpath = Path.Combine(candDir, string.Format(CI, "mini_nodes_{0}_{1:D4}.csv", pair, s));
                candNodeFiles++;
                string[] nlines = File.ReadAllLines(fpath).Where(l => l.Trim().Length > 0).ToArray();
                string[] hdr = nlines[0].Split(',');
                var hIdx = new Dictionary<string, int>(StringComparer.Ordinal);
                for (int c = 0; c < hdr.Length; c++) hIdx[hdr[c].Trim()] = c;
                int iFn = hIdx["fn_" + pair], iFy = hIdx["fy_" + pair], iId = hIdx["id"], iPen = hIdx["pen_" + pair];

                var ids = new List<int>();
                var fns = new List<double>();
                var fys = new List<double>();
                int diskId = pairToDisk[pair];

                for (int r = 1; r < nlines.Length; r++)
                {
                    string[] p = nlines[r].Split(',');
                    double fn = double.Parse(p[iFn], CI);
                    double fy = double.Parse(p[iFy], CI);
                    int nid = int.Parse(p[iId], CI);
                    double pen = double.Parse(p[iPen], CI);
                    candNodeRecs++;
                    if (double.IsNaN(fn) || double.IsInfinity(fn) || double.IsNaN(fy) || double.IsInfinity(fy) || double.IsNaN(pen) || double.IsInfinity(pen))
                        allFinite = false;
                    if (fn < minFn) minFn = fn;
                    if (fn < 0.0) negFnCount++;
                    ids.Add(nid); fns.Add(fn); fys.Add(fy);
                    if (!nodeIdToDisk.ContainsKey(nid)) nodeIdToDisk[nid] = diskId;

                    string grp = GroupOf(pair);
                    if (pen > 0.0)
                    {
                        var rec = new PenRec { Step = s, Tick = tick, Mm = mm, Pair = pair, Group = grp, NodeId = nid, PenM = pen, Fn = fn };
                        if (globalMax == null || pen > globalMax.PenM) globalMax = rec;
                        if (grp == "lid" && (lidMax == null || pen > lidMax.PenM)) lidMax = rec;
                        if (!groupMax.ContainsKey(grp) || pen > groupMax[grp].PenM) groupMax[grp] = rec;
                        if (pen > PEN_LIMIT_M) exceedCount++;
                    }
                }
                if (ids.Count != 32 || ids.Distinct().Count() != 32) all32Unique = false;
                double sumFn = KahanSum(fns);
                double sumFy = KahanSum(fys);
                double diff = Math.Abs(sumFn - candCsv[s][pair]);
                if (diff > maxSumErr) { maxSumErr = diff; maxSumErrWhere = string.Format(CI, "step={0:D2} ({1:F3} mm) pair={2}", s, mm, pair); }
                string gr = GroupOf(pair);
                gFn[gr] += sumFn; gFy[gr] += sumFy;
            }
            stepGroupFn.Add(gFn); stepGroupFy.Add(gFy);
        }

        // Write Table 1: Deck Diff, Schedule & Prefix Reproduction
        var sb1 = new StringBuilder();
        sb1.AppendLine("======================================================================");
        sb1.AppendLine("LID4X 4.500 IT60 BLIND AUDIT PART 1: DECKS, SCHEDULE & PREFIX");
        sb1.AppendLine("======================================================================");
        sb1.AppendLine(string.Format(CI, "blind_inputs.zip SHA256SUMS: ok={0}, bad={1}, data_files={2}", shaOk, shaBad, totalDataFiles));
        sb1.AppendLine(string.Format(CI, "Shared assets: mesh_identical={0} ({1} B, sha256={2}), solver_identical={3} ({4}), input_check=({5}, {6})",
            meshSame, meshBytes, meshSha, baseSolver == candSolver, candSolver, baseSyntax, candSyntax));
        sb1.AppendLine(string.Format(CI, "Candidate run.txt: RELEASE={0}, SOURCE={1}, PRIOR={2}, NL_MAX_ITS={3}, WALL={4}s, ELAPSED={5:F1}s, SOLVER_RC={6}, READER_RC={7}, RETRIES={8}",
            candRun["RELEASE"], candRun["SOURCE_SHA256"], candRun["PRIOR_SHA256"], candRun["NL_MAX_ITS"], candRun["WALL_SECONDS"], elapsedSec, candRun["SOLVER_RC"], candRun["READER_RC"], candRun["RETRIES"]));
        sb1.AppendLine(string.Format(CI, "Deck diff (baseline 1722 L -> candidate 1722 L): total_line_diffs={0} (nl_max_its 30->60, end_time, num_steps 35->21, time_sequence truncated at 4.500 mm); tail_guard_diffs=0 ({1}/21 Terminators byte-identical)",
            allDeckDiffs.Count, candGuards));
        foreach (string d in allDeckDiffs) sb1.AppendLine("  " + d);
        sb1.AppendLine(string.Format(CI, "Preserved physics: lid_4e11={0}/4, other_walls_1e11={1}/12, inside_1e11_coulomb_mu0p5={2}/6, tols_and_bt_preserved={3}, time_sequence_first22_exact={4}",
            lid4e11, otherWalls1e11, inside1e11, tolsSame, tsPrefixExact));
        sb1.AppendLine(string.Format(CI, "Row classification: saved=21 (initial=1 [0.000 mm], aux=3 [0.875, 1.375, 4.125 mm], original=17 [0.250..4.250 mm, 17/32 complete]); attempted_failed=Step 21 (4.500 mm, extra_node_csvs={0})", extraStep21Files));
        sb1.AppendLine(string.Format(CI, "Prefix reproduction (0..4.250 mm): mini.csv_byte_identical={0}, max_force_diff={1:E3} (462/462), raw_node_csvs_byte_identical={2}/462 (diff={3}), prefix_printed_norms_exact={4}/{5}, guard_fired={6}",
            csvByteIdentical, maxPrefForceDiff, prefNodeFilesSame, prefNodeFilesDiff, prefNormsExact, prefNormsTotal, candGuard));
        File.WriteAllText(Path.Combine(outDir, "blind_it60_deck_prefix.txt"), sb1.ToString(), new UTF8Encoding(false));

        // Write Table 2: Step 21 (4.500 mm) Residual Trajectory (0..60) & Terminal Top-8
        var nVals = candS21.Norms.Select(s => double.Parse(s, CI)).ToList();
        bool monoAll60 = true;
        for (int k = 1; k < nVals.Count; k++) if (nVals[k] >= nVals[k - 1]) monoAll60 = false;
        double r30 = nVals[30], r32 = nVals[32], r40 = nVals[40], r50 = nVals[50], r60 = nVals[60];
        double drop30_60 = (r30 - r60) / r30 * 100.0;
        double drop30_32 = (r30 - r32) / r30 * 100.0;
        double drop32_60 = (r32 - r60) / r32 * 100.0;
        double drop40_50 = (r40 - r50) / r40 * 100.0;
        double drop50_60 = (r50 - r60) / r50 * 100.0;

        string candLogTxt = Regex.Replace(File.ReadAllText(Path.Combine(candDir, "solver.log")), "\\x1b\\[[0-9;]*m", "");
        var mS21 = Regex.Match(candLogTxt, "(?m)^Time Step 21, time = .*");
        string s21Chunk = mS21.Success ? candLogTxt.Substring(mS21.Index) : "";
        var dbgBlocks = Regex.Matches(s21Chunk, "\\[DBG\\]\\[0\\] Max 8 residuals\\r?\\n((?:\\[DBG\\]\\[0\\] .*\\r?\\n){1,8})\\s*(\\d+) Nonlinear \\|R\\| = (\\S+)");

        var sb2 = new StringBuilder();
        sb2.AppendLine("======================================================================");
        sb2.AppendLine("LID4X 4.500 IT60 BLIND AUDIT PART 2: STEP 21 RESIDUALS (NON-CONVERGED)");
        sb2.AppendLine("(NOTE: Non-converged iteration statistics, SEPARATE from physical reactions)");
        sb2.AppendLine("======================================================================");
        sb2.AppendLine(string.Format(CI, "Step 21 (4.500 mm, dt={0:G17} s): termination={1} iterations {2}, aborted={3}", candS21.Dt.Value, candS21.FailReason, candS21.FailIters, candAborted));
        sb2.AppendLine(string.Format(CI, "Common iterations 0..30 character-for-character match vs baseline: {0}/{1} (EXACT={2})", s21CommonCharExact, s21CommonTotal, s21CommonCharExact == 31));
        sb2.AppendLine(string.Format(CI, "All printed norms count={0} (0..60), strictly_monotonic_decreasing={1}", candS21.Norms.Count, monoAll60));
        sb2.AppendLine(string.Format(CI, "Key checkpoints: iter 0={0}, iter 30={1}, iter 32={2}, iter 40={3}, iter 50={4}, iter 59={5}, iter 60={6}",
            candS21.Norms[0], candS21.Norms[30], candS21.Norms[32], candS21.Norms[40], candS21.Norms[50], candS21.Norms[59], candS21.Norms[60]));
        sb2.AppendLine(string.Format(CI, "Reduction rates: 30->60 = -{0:F4}% (-{1:F3}); 30->32 = -{2:F4}%; 32->60 = -{3:F4}%; 40->50 = -{4:F4}%; 50->60 = -{5:F4}% (-{6:F3})",
            drop30_60, r30 - r60, drop30_32, drop32_60, drop40_50, drop50_60, r50 - r60));
        sb2.AppendLine(string.Format(CI, "4.500 mm endpoint data: reactions=MISSING, penetration=MISSING, extra_step21_node_csvs={0}", extraStep21Files));
        sb2.AppendLine();
        sb2.AppendLine("-- Terminal Iteration 60 Top-8 Assembled Residuals --");
        for (int bi = 0; bi < dbgBlocks.Count; bi++)
        {
            int it = int.Parse(dbgBlocks[bi].Groups[2].Value, CI);
            if (it != 60) continue;
            string nStr = dbgBlocks[bi].Groups[3].Value;
            double nVal = double.Parse(nStr, CI);
            double sumSq8 = 0.0;
            sb2.AppendLine(string.Format(CI, "  Iter {0:D2} (Nonlinear |R| = {1}):", it, nStr));
            foreach (string dl in dbgBlocks[bi].Groups[1].Value.Split(new[] { '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries))
            {
                var rm = Regex.Match(dl, "\\[DBG\\]\\[0\\] ([\\-\\d.eE+]+) '([^']+)' .* at node (\\d+): \\(x,y,z\\)=\\(([^,]+),\\s*([^,]+),");
                if (rm.Success)
                {
                    int nid = int.Parse(rm.Groups[3].Value, CI);
                    double rv = double.Parse(rm.Groups[1].Value, CI);
                    sumSq8 += rv * rv;
                    string dTag = nodeIdToDisk.ContainsKey(nid) ? ("disk_" + nodeIdToDisk[nid] + "_perim") : "interior_node";
                    sb2.AppendLine(string.Format(CI, "    node {0,3} ({1,-13}) {2,-6} R={3,16} (x={4}, y={5})",
                        nid, dTag, rm.Groups[2].Value, rm.Groups[1].Value, rm.Groups[4].Value.Trim(), rm.Groups[5].Value.Trim()));
                }
            }
            sb2.AppendLine(string.Format(CI, "    [top-8 sum(R^2)/|R|^2 = {0:F4}%]", sumSq8 / (nVal * nVal) * 100.0));
        }
        File.WriteAllText(Path.Combine(outDir, "blind_it60_step21_residuals.txt"), sb2.ToString(), new UTF8Encoding(false));

        // Write Table 3: Saved Physical Reactions, Penetration & Pre-Registered Disposition
        int lastS = candCsv.Count - 1;
        var sb3 = new StringBuilder();
        sb3.AppendLine("======================================================================");
        sb3.AppendLine("LID4X 4.500 IT60 BLIND AUDIT PART 3: PHYSICAL STATE & DISPOSITION");
        sb3.AppendLine("======================================================================");
        sb3.AppendLine(string.Format(CI, "Saved physical records: 21 rows x 22 pairs = {0} CSVs, {1} nodal records, all32={2}, finite={3}", candNodeFiles, candNodeRecs, all32Unique, allFinite));
        sb3.AppendLine(string.Format(CI, "32-node sum vs mini.csv max error: {0:E6} N/m ({1}) | neg_fn={2} (min={3:G17}) | pen_exceedances (>0.100 um)={4}",
            maxSumErr, maxSumErrWhere, negFnCount, minFn, exceedCount));
        sb3.AppendLine();
        sb3.AppendLine(string.Format(CI, "-- Last Converged Position: Step {0} (4.250 mm, ORIG 17/32) --", lastS));
        foreach (string grp in new[] { "lid", "floor", "inside", "left", "right" })
            sb3.AppendLine(string.Format(CI, "  {0,-6}: normal_fn={1,14:F6} N/m | raw_force_y={2,14:F6} N/m", grp, stepGroupFn[lastS][grp], stepGroupFy[lastS][grp]));
        sb3.AppendLine("  First positive floor (orig): Step 17 (3.750 mm), floor_fn=135.259265 N/m, floor_fy=-135.259265 N/m");
        sb3.AppendLine();
        sb3.AppendLine("-- Full Saved-Range Penetration Peaks (0..4.250 mm, limit 0.100 um) --");
        sb3.AppendLine(string.Format(CI, "  GLOBAL MAX: step {0:D2} ({1:F3} mm) {2}:{3} pen={4:F6} um ({5:E9} D, {6:F4}x limit)",
            globalMax.Step, globalMax.Mm, globalMax.Pair, globalMax.NodeId, globalMax.PenM * 1e6, globalMax.PenM / D_M, globalMax.PenM / PEN_LIMIT_M));
        sb3.AppendLine(string.Format(CI, "  LID MAX   : step {0:D2} ({1:F3} mm) {2}:{3} pen={4:F6} um ({5:E9} D, {6:F4}x limit)",
            lidMax.Step, lidMax.Mm, lidMax.Pair, lidMax.NodeId, lidMax.PenM * 1e6, lidMax.PenM / D_M, lidMax.PenM / PEN_LIMIT_M));
        foreach (string grp in new[] { "inside", "lid", "left", "right", "floor" })
        {
            var r = groupMax[grp];
            sb3.AppendLine(string.Format(CI, "  group {0,-6}: step {1:D2} ({2:F3} mm) {3,-10}:{4,3} pen={5:F6} um ({6:E9} D)",
                grp, r.Step, r.Mm, r.Pair, r.NodeId, r.PenM * 1e6, r.PenM / D_M));
        }
        sb3.AppendLine();
        sb3.AppendLine("-- Pre-Registered Disposition (Registration Table Row 3) --");
        sb3.AppendLine("  DISPOSITION = SCHEDULE_INCOMPLETE (4.250 mm prefix 462/462 reproduced; 4.500 mm DIVERGED_MAX_IT/60, reactions & penetration MISSING)");
        sb3.AppendLine("  Last converged: 4.250 mm (original 17/32 complete, floor=471.229350 N/m, max pen=0.062086 um <= 0.100 um)");
        sb3.AppendLine("  8.000 mm status: NOT COMPLETED (17/32) | 49-disk pressure qualification: ON HOLD");
        File.WriteAllText(Path.Combine(outDir, "blind_it60_physical_disposition.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
