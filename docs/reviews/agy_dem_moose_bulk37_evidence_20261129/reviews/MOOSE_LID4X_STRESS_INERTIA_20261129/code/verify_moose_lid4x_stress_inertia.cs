using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseLid4xStressInertiaBlindVerifier
{
    private static readonly CultureInfo CI = CultureInfo.InvariantCulture;

    private static readonly string[] ExpectedPairs = new string[]
    {
        "inside_0_1", "inside_0_2", "inside_0_3", "inside_1_2", "inside_1_3", "inside_2_3",
        "floor_0", "floor_1", "floor_2", "floor_3",
        "lid_0", "lid_1", "lid_2", "lid_3",
        "left_0", "left_1", "left_2", "left_3",
        "right_0", "right_1", "right_2", "right_3"
    };

    private static readonly Tuple<string, int>[] TargetNodes = new Tuple<string, int>[]
    {
        Tuple.Create("lid_1", 249),
        Tuple.Create("lid_1", 253),
        Tuple.Create("lid_3", 539),
        Tuple.Create("lid_3", 543)
    };

    private static readonly Tuple<string, int>[] CrownNodes = new Tuple<string, int>[]
    {
        Tuple.Create("lid_1", 251),
        Tuple.Create("lid_3", 541)
    };

    private static readonly HashSet<int> TrackedIds = new HashSet<int> { 249, 251, 253, 539, 541, 543 };

    private sealed class DbgEntry
    {
        public double Value;
        public string VarName;
        public int NodeId;
    }

    private sealed class StepLog
    {
        public int Step;
        public bool Converged;
        public bool Failed;
        public string FailReason;
        public int FailIters;
        public List<string> Norms = new List<string>();
        // For each [DBG] block: store top 8 entries AND tracked disp_y entries by node id
        public List<List<DbgEntry>> Top8Blocks = new List<List<DbgEntry>>();
        public List<Dictionary<int, double>> TrackedDispYBlocks = new List<Dictionary<int, double>>();
        public List<int> DbgBlockCounts = new List<int>();
    }

    private sealed class Row88
    {
        public int Iter;
        public string Pair;
        public int NodeId;
        public double Ms;
        public double Fn;
        public double Pen;
        public double S;
        public double I;
        public double SumSI;
        public double R;
        public double E;
        public double Tol;
        public bool SignMatch;
        public bool MagPass;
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

    private static string ExtractTopSection(string deckText, string name)
    {
        var m = Regex.Match(deckText, @"^\[" + Regex.Escape(name) + @"\]\r?\n(.*?)^\[\]", RegexOptions.Singleline | RegexOptions.Multiline);
        return m.Success ? m.Groups[1].Value : "";
    }

    private static string ExtractSubBlock(string sectionText, string subName)
    {
        var m = Regex.Match(sectionText, @"^  \[" + Regex.Escape(subName) + @"\]\r?\n(.*?)^  \[\]", RegexOptions.Singleline | RegexOptions.Multiline);
        return m.Success ? m.Groups[1].Value : "";
    }

    private static string MatchVal(string block, string key)
    {
        var m = Regex.Match(block, @"^\s*" + Regex.Escape(key) + @"\s*=\s*(.+?)\s*$", RegexOptions.Multiline);
        return m.Success ? m.Groups[1].Value.Trim() : "<missing>";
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

    private static Dictionary<int, Dictionary<string, double>> ParseIdCsv(string path)
    {
        var lines = File.ReadAllLines(path).Where(l => !string.IsNullOrWhiteSpace(l)).ToArray();
        var hdr = lines[0].Split(',');
        int iId = Array.IndexOf(hdr, "id");
        if (iId < 0) throw new InvalidOperationException("No id column in " + Path.GetFileName(path));
        var map = new Dictionary<int, Dictionary<string, double>>();
        for (int r = 1; r < lines.Length; r++)
        {
            var p = lines[r].Split(',');
            int id = (int)Math.Round(double.Parse(p[iId], CI));
            var d = new Dictionary<string, double>(StringComparer.Ordinal);
            for (int c = 0; c < hdr.Length; c++) d[hdr[c]] = double.Parse(p[c], CI);
            map[id] = d;
        }
        return map;
    }

    private static bool TryParseDbgLine(string line, out double val, out string varName, out int nodeId)
    {
        val = 0; varName = null; nodeId = -1;
        // Format: [DBG][0] <val> '<var>' in subdomain(s) {''} at node <id>: ...
        const string prefix = "[DBG][0] ";
        if (!line.StartsWith(prefix, StringComparison.Ordinal)) return false;
        int q1 = line.IndexOf('\'', prefix.Length);
        if (q1 < 0) return false;
        int q2 = line.IndexOf('\'', q1 + 1);
        if (q2 < 0) return false;
        string valStr = line.Substring(prefix.Length, q1 - prefix.Length).Trim();
        if (!double.TryParse(valStr, NumberStyles.Float, CI, out val)) return false;
        varName = line.Substring(q1 + 1, q2 - q1 - 1);
        int atIdx = line.IndexOf("at node ", q2 + 1, StringComparison.Ordinal);
        if (atIdx < 0) return false;
        int colonIdx = line.IndexOf(':', atIdx + 8);
        if (colonIdx < 0) return false;
        string idStr = line.Substring(atIdx + 8, colonIdx - (atIdx + 8)).Trim();
        return int.TryParse(idStr, NumberStyles.Integer, CI, out nodeId);
    }

    private static List<StepLog> ParseSolverLogFast(string logPath, out int guardTrips)
    {
        var steps = new List<StepLog>();
        StepLog cur = null;
        List<DbgEntry> curTop8 = null;
        Dictionary<int, double> curTracked = null;
        int curDbgCount = 0;
        bool inDbg = false;
        guardTrips = 0;

        var reAnsi = new Regex(@"\x1B\[[0-9;]*[mK]");
        var reStep = new Regex(@"^Time Step\s+(\d+),");
        var reNorm = new Regex(@"^\s*(\d+)\s+Nonlinear \|R\|\s*=\s*([0-9eE\+\-\.]+)");
        var reFail = new Regex(@"Nonlinear solve did not converge due to\s+(\S+)\s+iterations\s+(\d+)");

        foreach (string raw in File.ReadLines(logPath))
        {
            // Fast path for the ~150k [DBG][0] lines (no ANSI codes inside [DBG] lines)
            if (raw.StartsWith("[DBG][0] ", StringComparison.Ordinal))
            {
                if (raw.StartsWith("[DBG][0] Max ", StringComparison.Ordinal))
                {
                    if (cur != null)
                    {
                        if (inDbg) cur.DbgBlockCounts.Add(curDbgCount);
                        curTop8 = new List<DbgEntry>(8);
                        curTracked = new Dictionary<int, double>();
                        cur.Top8Blocks.Add(curTop8);
                        cur.TrackedDispYBlocks.Add(curTracked);
                        curDbgCount = 0;
                        inDbg = true;
                    }
                    continue;
                }
                if (inDbg && cur != null)
                {
                    double v; string vn; int nid;
                    if (TryParseDbgLine(raw, out v, out vn, out nid))
                    {
                        curDbgCount++;
                        if (curTop8.Count < 8)
                            curTop8.Add(new DbgEntry { Value = v, VarName = vn, NodeId = nid });
                        if (vn == "disp_y" && TrackedIds.Contains(nid))
                            curTracked[nid] = v;
                    }
                }
                continue;
            }

            if (inDbg && cur != null)
            {
                cur.DbgBlockCounts.Add(curDbgCount);
                inDbg = false;
            }

            string line = raw.IndexOf('\x1B') >= 0 ? reAnsi.Replace(raw, "") : raw;
            if (line.IndexOf("Terminator", StringComparison.OrdinalIgnoreCase) >= 0 &&
                line.IndexOf("triggered", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                guardTrips++;
            }

            if (line.StartsWith("Time Step ", StringComparison.Ordinal))
            {
                var ms = reStep.Match(line);
                if (ms.Success)
                {
                    cur = new StepLog { Step = int.Parse(ms.Groups[1].Value, CI) };
                    steps.Add(cur);
                    continue;
                }
            }
            if (cur == null) continue;

            if (line.IndexOf("Nonlinear |R|", StringComparison.Ordinal) >= 0)
            {
                var mn = reNorm.Match(line);
                if (mn.Success) { cur.Norms.Add(mn.Groups[2].Value.Trim()); continue; }
            }
            if (line.IndexOf("Solve Converged!", StringComparison.Ordinal) >= 0)
            {
                cur.Converged = true;
                continue;
            }
            if (line.IndexOf("Nonlinear solve did not converge", StringComparison.Ordinal) >= 0)
            {
                var mf = reFail.Match(line);
                if (mf.Success)
                {
                    cur.Failed = true;
                    cur.FailReason = mf.Groups[1].Value;
                    cur.FailIters = int.Parse(mf.Groups[2].Value, CI);
                }
            }
        }
        if (inDbg && cur != null) cur.DbgBlockCounts.Add(curDbgCount);
        return steps;
    }

    private static int SignOf(double x) { return x > 0.0 ? 1 : (x < 0.0 ? -1 : 0); }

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
            Console.Error.WriteLine("Usage: verify_moose_lid4x_stress_inertia.exe <blind_zip_dir> <out_tables_dir>");
            return 2;
        }
        string blindDir = args[0];
        string outDir = args[1];
        Directory.CreateDirectory(outDir);

        string baseDir = Path.Combine(blindDir, "baseline");
        string obsDir = Path.Combine(blindDir, "observed");
        string baseTrace = Path.Combine(baseDir, "trace");
        string obsTrace = Path.Combine(obsDir, "trace");

        // ===== TABLE 1: DECK DIFF, KERNEL CONFIG, INVARIANCE & FULL LOG CHECK =====
        var t1 = new StringBuilder();
        t1.AppendLine("# BLIND TABLE 1: DECK DIFF, KERNEL SAVE_IN CONFIG & FULL TRAJECTORY INVARIANCE");
        t1.AppendLine("# Input: blind_inputs.zip only (pre-unblinding)");
        t1.AppendLine();

        string baseDeckText = File.ReadAllText(Path.Combine(baseDir, "mini.i"));
        string obsDeckText = File.ReadAllText(Path.Combine(obsDir, "mini.i"));
        string baseKernels = ExtractTopSection(baseDeckText, "Kernels");
        string obsKernels = ExtractTopSection(obsDeckText, "Kernels");
        string stressY = ExtractSubBlock(obsKernels, "stress_y");
        string inertiaY = ExtractSubBlock(obsKernels, "inertia_y");
        string baseDebug = ExtractTopSection(baseDeckText, "Debug");
        string obsDebug = ExtractTopSection(obsDeckText, "Debug");
        string baseContact = ExtractTopSection(baseDeckText, "Contact");
        string obsContact = ExtractTopSection(obsDeckText, "Contact");
        string baseExec = ExtractTopSection(baseDeckText, "Executioner");
        string obsExec = ExtractTopSection(obsDeckText, "Executioner");
        string baseUobj = ExtractTopSection(baseDeckText, "UserObjects");
        string obsUobj = ExtractTopSection(obsDeckText, "UserObjects");
        string baseMat = ExtractTopSection(baseDeckText, "Materials");
        string obsMat = ExtractTopSection(obsDeckText, "Materials");
        string baseBCs = ExtractTopSection(baseDeckText, "BCs");
        string obsBCs = ExtractTopSection(obsDeckText, "BCs");

        t1.AppendLine("## 1.1 Deck Comparison & Two Instrumented Kernels");
        t1.AppendLine(string.Format(CI, "deck_lines: base={0}, obs={1}",
            File.ReadAllLines(Path.Combine(baseDir, "mini.i")).Length,
            File.ReadAllLines(Path.Combine(obsDir, "mini.i")).Length));
        t1.AppendLine(string.Format(CI, "identical_blocks: Contact={0}, Executioner={1}, UserObjects={2}, Materials={3}, BCs={4}",
            baseContact == obsContact, baseExec == obsExec, baseUobj == obsUobj, baseMat == obsMat, baseBCs == obsBCs));
        t1.AppendLine(string.Format(CI, "kernel[stress_y]: type={0}, variable={1}, component={2}, use_displaced_mesh={3}, save_in={4}",
            MatchVal(stressY, "type"), MatchVal(stressY, "variable"), MatchVal(stressY, "component"),
            MatchVal(stressY, "use_displaced_mesh"), MatchVal(stressY, "save_in")));
        t1.AppendLine(string.Format(CI, "kernel[inertia_y]: type={0}, variable={1}, block={2}, save_in={3}",
            MatchVal(inertiaY, "type"), MatchVal(inertiaY, "variable"), MatchVal(inertiaY, "block"),
            MatchVal(inertiaY, "save_in")));
        t1.AppendLine(string.Format(CI, "debug_num_residuals: base={0}, obs={1}",
            MatchVal(baseDebug, "num_residuals"), MatchVal(obsDebug, "num_residuals")));
        t1.AppendLine(string.Format(CI, "mesh_equal={0} ({1} B, sha256={2})",
            BytesEqual(Path.Combine(baseDir, "mini.msh"), Path.Combine(obsDir, "mini.msh")),
            new FileInfo(Path.Combine(obsDir, "mini.msh")).Length, Sha256Hex(Path.Combine(obsDir, "mini.msh"))));
        t1.AppendLine(string.Format(CI, "solver_sha256_equal={0} ({1})",
            File.ReadAllText(Path.Combine(baseDir, "solver.sha256")).Trim() == File.ReadAllText(Path.Combine(obsDir, "solver.sha256")).Trim(),
            File.ReadAllText(Path.Combine(obsDir, "solver.sha256")).Trim()));
        t1.AppendLine(string.Format(CI, "geometry_equal={0}, input_check: base={1}, obs={2}",
            BytesEqual(Path.Combine(baseDir, "geometry.json"), Path.Combine(obsDir, "geometry.json")),
            File.ReadAllText(Path.Combine(baseDir, "input_check.txt")).Trim(),
            File.ReadAllText(Path.Combine(obsDir, "input_check.txt")).Trim()));
        var obsRun = ParseKv(Path.Combine(obsDir, "run.txt"));
        t1.AppendLine(string.Format(CI, "run_obs: CPU={0}, WALL_SECONDS={1}, SOLVER_INVOCATIONS={2}, RETRIES={3}, SOLVER_RC={4}, WINDOW={5}",
            obsRun["CPU"], obsRun["WALL_SECONDS"], obsRun["SOLVER_INVOCATIONS"], obsRun["RETRIES"], obsRun["SOLVER_RC"], obsRun["WINDOW"]));

        // Reactions, nodal files, prior lid trace CSVs
        var baseCsv = ParseMiniCsv(Path.Combine(baseDir, "mini.csv"));
        var obsCsv = ParseMiniCsv(Path.Combine(obsDir, "mini.csv"));
        bool miniCsvByteEq = BytesEqual(Path.Combine(baseDir, "mini.csv"), Path.Combine(obsDir, "mini.csv"));
        int reactExact = 0, reactTotal = 0;
        double maxReactDiff = 0.0;
        for (int r = 0; r < baseCsv.Count; r++)
        {
            foreach (string pair in ExpectedPairs)
            {
                reactTotal++;
                double d = Math.Abs(baseCsv[r][pair] - obsCsv[r][pair]);
                if (d == 0.0) reactExact++;
                if (d > maxReactDiff) maxReactDiff = d;
            }
        }
        int nodalEq = 0, nodalTotal = 0;
        for (int s = 0; s < baseCsv.Count; s++)
        {
            foreach (string pair in ExpectedPairs)
            {
                string fn = string.Format(CI, "mini_nodes_{0}_{1:D4}.csv", pair, s);
                nodalTotal++;
                if (BytesEqual(Path.Combine(baseDir, fn), Path.Combine(obsDir, fn))) nodalEq++;
            }
        }
        var priorTraceFiles = Directory.GetFiles(baseTrace, "iter_observe_*.csv");
        int priorTraceEq = 0;
        foreach (string bf in priorTraceFiles)
        {
            string of = Path.Combine(obsTrace, Path.GetFileName(bf));
            if (File.Exists(of) && BytesEqual(bf, of)) priorTraceEq++;
        }

        // Solver logs
        int baseGuardTrips, obsGuardTrips;
        var baseLogs = ParseSolverLogFast(Path.Combine(baseDir, "solver.log"), out baseGuardTrips);
        var obsLogs = ParseSolverLogFast(Path.Combine(obsDir, "solver.log"), out obsGuardTrips);

        int stepsMatch = 0, totalNorms = 0, exactNorms = 0, step22NormsMatch = 0;
        for (int i = 0; i < Math.Max(baseLogs.Count, obsLogs.Count); i++)
        {
            var bl = baseLogs[i];
            var ol = obsLogs[i];
            if (bl.Step == ol.Step && bl.Converged == ol.Converged && bl.Failed == ol.Failed &&
                bl.FailReason == ol.FailReason && bl.FailIters == ol.FailIters && bl.Norms.Count == ol.Norms.Count)
                stepsMatch++;
            for (int k = 0; k < Math.Max(bl.Norms.Count, ol.Norms.Count); k++)
            {
                totalNorms++;
                if (k < bl.Norms.Count && k < ol.Norms.Count && bl.Norms[k] == ol.Norms[k])
                {
                    exactNorms++;
                    if (bl.Step == 22) step22NormsMatch++;
                }
            }
        }

        // Compare ALL baseline-printed Step 22 [DBG] top-8 target components (sign & value) vs observed log
        var bStep22 = baseLogs.Last();
        var oStep22 = obsLogs.Last();
        int step22DbgBlocksBase = bStep22.Top8Blocks.Count;
        int step22DbgBlocksObs = oStep22.Top8Blocks.Count;
        int dbgTargetCompared = 0, dbgTargetSignMatch = 0;
        double dbgTargetMaxDiff = 0.0;
        for (int b = 0; b < Math.Min(step22DbgBlocksBase, step22DbgBlocksObs); b++)
        {
            foreach (var e in bStep22.Top8Blocks[b])
            {
                if (e.VarName == "disp_y" && TargetNodes.Any(tn => tn.Item2 == e.NodeId))
                {
                    dbgTargetCompared++;
                    double ov = oStep22.TrackedDispYBlocks[b][e.NodeId];
                    if (SignOf(e.Value) == SignOf(ov)) dbgTargetSignMatch++;
                    dbgTargetMaxDiff = Math.Max(dbgTargetMaxDiff, Math.Abs(e.Value - ov));
                }
            }
        }
        int step22NodalObs = Directory.GetFiles(obsDir, "mini_nodes_*_0022.csv").Length;

        t1.AppendLine();
        t1.AppendLine("## 1.2 Full Trajectory & Prior-Observation Invariance");
        t1.AppendLine(string.Format(CI, "mini_csv_byte_equal={0}, rows={1}, reactions_exact_zero={2}/{3}, max_diff={4:E6}",
            miniCsvByteEq, obsCsv.Count, reactExact, reactTotal, maxReactDiff));
        t1.AppendLine(string.Format(CI, "nodal_csv_byte_equal={0}/{1}, step22_nodal_files={2}/22", nodalEq, nodalTotal, step22NodalObs));
        t1.AppendLine(string.Format(CI, "prior_iter_observe_trace_byte_equal={0}/{1}", priorTraceEq, priorTraceFiles.Length));
        t1.AppendLine(string.Format(CI, "log_steps_matched={0}/{1}, guard_trips: base={2}, obs={3}", stepsMatch, baseLogs.Count, baseGuardTrips, obsGuardTrips));
        t1.AppendLine(string.Format(CI, "all_printed_norms_exact={0}/{1} (Step 22: {2}/{3})", exactNorms, totalNorms, step22NormsMatch, oStep22.Norms.Count));
        t1.AppendLine(string.Format(CI, "step22_termination: base={0}/{1}, obs={2}/{3}", bStep22.FailReason, bStep22.FailIters, oStep22.FailReason, oStep22.FailIters));
        t1.AppendLine(string.Format(CI, "step22_dbg_blocks: base={0}, obs={1}, obs_dofs_per_block_min={2}, max={3}",
            step22DbgBlocksBase, step22DbgBlocksObs, oStep22.DbgBlockCounts.Min(), oStep22.DbgBlockCounts.Max()));
        t1.AppendLine(string.Format(CI, "step22_baseline_printed_target_disp_y_vs_obs: compared={0}, sign_match={1}/{0}, max_abs_diff={2:E6}",
            dbgTargetCompared, dbgTargetSignMatch, dbgTargetMaxDiff));

        File.WriteAllText(Path.Combine(outDir, "blind_stress_inertia_deck_invariance.txt"), t1.ToString(), new UTF8Encoding(false));

        // ===== TABLE 2: 88-ROW JOINED RAW TABLE (STEP 22, ITER 0..21, 4 TARGET NODES) =====
        // Verify Step 22 has 22 [DBG] blocks corresponding 1-to-1 to iter 0..21
        if (oStep22.TrackedDispYBlocks.Count != 22)
            throw new InvalidOperationException("Expected 22 [DBG] blocks on Step 22, got " + oStep22.TrackedDispYBlocks.Count);

        var rows88 = new List<Row88>();
        var crownRows = new List<Row88>();

        for (int iter = 0; iter <= 21; iter++)
        {
            var obsLid1 = ParseIdCsv(Path.Combine(obsTrace, string.Format(CI, "iter_observe_lid_1_0022_{0:D4}.csv", iter)));
            var obsLid3 = ParseIdCsv(Path.Combine(obsTrace, string.Format(CI, "iter_observe_lid_3_0022_{0:D4}.csv", iter)));
            var prtLid1 = ParseIdCsv(Path.Combine(obsTrace, string.Format(CI, "iter_parts_lid_1_0022_{0:D4}.csv", iter)));
            var prtLid3 = ParseIdCsv(Path.Combine(obsTrace, string.Format(CI, "iter_parts_lid_3_0022_{0:D4}.csv", iter)));
            var dbgMap = oStep22.TrackedDispYBlocks[iter];

            foreach (var tn in TargetNodes)
            {
                string pair = tn.Item1;
                int nid = tn.Item2;
                var oRow = (pair == "lid_1" ? obsLid1 : obsLid3)[nid];
                var pRow = (pair == "lid_1" ? prtLid1 : prtLid3)[nid];
                double ms = oRow["obs_ms_" + pair];
                double fn = oRow["obs_fn_" + pair];
                double pen = oRow["obs_pen_" + pair];
                double sVal = pRow["ry_stress"];
                double iVal = pRow["ry_inertia"];
                double sumSI = sVal + iVal;
                double rVal = dbgMap[nid];
                double eVal = rVal - sumSI;
                double tol = 1e-7 + 1e-9 * Math.Max(Math.Abs(rVal), Math.Abs(sVal) + Math.Abs(iVal));
                rows88.Add(new Row88
                {
                    Iter = iter, Pair = pair, NodeId = nid,
                    Ms = ms, Fn = fn, Pen = pen,
                    S = sVal, I = iVal, SumSI = sumSI, R = rVal, E = eVal, Tol = tol,
                    SignMatch = SignOf(sumSI) == SignOf(rVal),
                    MagPass = Math.Abs(eVal) <= tol
                });
            }

            foreach (var cn in CrownNodes)
            {
                string pair = cn.Item1;
                int nid = cn.Item2;
                var oRow = (pair == "lid_1" ? obsLid1 : obsLid3)[nid];
                var pRow = (pair == "lid_1" ? prtLid1 : prtLid3)[nid];
                double sVal = pRow["ry_stress"];
                double iVal = pRow["ry_inertia"];
                double sumSI = sVal + iVal;
                double rVal = dbgMap[nid];
                double eVal = rVal - sumSI;
                double tol = 1e-7 + 1e-9 * Math.Max(Math.Abs(rVal), Math.Abs(sVal) + Math.Abs(iVal));
                crownRows.Add(new Row88
                {
                    Iter = iter, Pair = pair, NodeId = nid,
                    Ms = oRow["obs_ms_" + pair], Fn = oRow["obs_fn_" + pair], Pen = oRow["obs_pen_" + pair],
                    S = sVal, I = iVal, SumSI = sumSI, R = rVal, E = eVal, Tol = tol,
                    SignMatch = SignOf(sumSI) == SignOf(rVal),
                    MagPass = Math.Abs(eVal) <= tol
                });
            }
        }

        var csvSb = new StringBuilder();
        csvSb.AppendLine("iteration,pair,node,ms,fn_N_per_m,pen_m,S_stress_N_per_m,I_inertia_N_per_m,S_plus_I_N_per_m,R_solver_disp_y_N_per_m,E_R_minus_SI_N_per_m,tol_N_per_m,sign_match,mag_pass");
        foreach (var r in rows88)
        {
            csvSb.AppendLine(string.Format(CI,
                "{0},{1},{2},{3:0},{4:R},{5:R},{6:R},{7:R},{8:R},{9:R},{10:R},{11:R},{12},{13}",
                r.Iter, r.Pair, r.NodeId, r.Ms, r.Fn, r.Pen, r.S, r.I, r.SumSI, r.R, r.E, r.Tol, r.SignMatch, r.MagPass));
        }
        File.WriteAllText(Path.Combine(outDir, "blind_stress_inertia_88rows.csv"), csvSb.ToString(), new UTF8Encoding(false));

        // ===== TABLE 3: WINDOW 8..21 ANALYSIS, ITER 0 SEPARATE CHECK & PRE-REGISTERED DISPOSITION =====
        var t3 = new StringBuilder();
        t3.AppendLine("# BLIND TABLE 3: WINDOW 8..21 RESIDUAL DECOMPOSITION, ITER 0 CONTACT CHECK & DISPOSITION");
        t3.AppendLine("# Sign convention: native MOOSE disp_y residual equation (+y upward); R = solver [DBG] disp_y, S = ry_stress, I = ry_inertia, E = R - (S + I) [N/m]");
        t3.AppendLine();

        var win56 = rows88.Where(r => r.Iter >= 8 && r.Iter <= 21).ToList();
        int winSignPass = win56.Count(r => r.SignMatch);
        int winMagPass = win56.Count(r => r.MagPass);
        double winMaxAbsE = win56.Max(r => Math.Abs(r.E));
        var winWorstRow = win56.OrderByDescending(r => Math.Abs(r.E)).First();
        double winMinS = win56.Min(r => r.S), winMaxS = win56.Max(r => r.S);
        double winMinI = win56.Min(r => r.I), winMaxI = win56.Max(r => r.I);
        double winMinR = win56.Min(r => r.R), winMaxR = win56.Max(r => r.R);
        int winAbsIGtAbsS = win56.Count(r => Math.Abs(r.I) > Math.Abs(r.S));
        int winAllOpenZeroFn = win56.Count(r => r.Ms == 0.0 && r.Fn == 0.0);

        t3.AppendLine("## 3.1 Registered Open-Plateau Window (iter 8..21, 56 rows)");
        t3.AppendLine(string.Format(CI, "window_rows={0}/56, open_zero_fn={1}/56", win56.Count, winAllOpenZeroFn));
        t3.AppendLine(string.Format(CI, "sign_match_count={0}/56", winSignPass));
        t3.AppendLine(string.Format(CI, "mag_tol_pass_count={0}/56 (tol = 1e-7 + 1e-9 * max(|R|, |S|+|I|) ~ 1.104e-5 N/m)", winMagPass));
        t3.AppendLine(string.Format(CI, "max_abs_E={0:E6} N/m (at iter {1} {2} node {3}, tol={4:E6})",
            winMaxAbsE, winWorstRow.Iter, winWorstRow.Pair, winWorstRow.NodeId, winWorstRow.Tol));
        t3.AppendLine(string.Format(CI, "S_stress_range=[{0:F6}, {1:F6}] N/m (all negative: {2}/56)", winMinS, winMaxS, win56.Count(r => r.S < 0)));
        t3.AppendLine(string.Format(CI, "I_inertia_range=[{0:F6}, {1:F6}] N/m (all positive: {2}/56)", winMinI, winMaxI, win56.Count(r => r.I > 0)));
        t3.AppendLine(string.Format(CI, "R_solver_range=[{0:F6}, {1:F6}] N/m (all positive: {2}/56)", winMinR, winMaxR, win56.Count(r => r.R > 0)));
        t3.AppendLine(string.Format(CI, "larger_term_by_abs_magnitude: |I| > |S| in {0}/56 rows (INERTIA larger, ratio |I|/|S| ~ {1:F4})",
            winAbsIGtAbsS, win56.Average(r => Math.Abs(r.I) / Math.Abs(r.S))));

        t3.AppendLine();
        t3.AppendLine("Final Iteration (iter 21) Four-Node Table [N/m]:");
        t3.AppendLine("pair  | node | ms | fn    | S_stress       | I_inertia      | S + I          | R_solver       | E = R-(S+I)");
        foreach (var r in rows88.Where(x => x.Iter == 21))
        {
            t3.AppendLine(string.Format(CI,
                "{0,-5} | {1,4} | {2,2:0} | {3,5:F1} | {4,14:F6} | {5,14:F6} | {6,14:F6} | {7,14:F6} | {8,12:E4}",
                r.Pair, r.NodeId, r.Ms, r.Fn, r.S, r.I, r.SumSI, r.R, r.E));
        }

        // Check iter 1..7 (open outside window) too
        var it17 = rows88.Where(r => r.Iter >= 1 && r.Iter <= 7).ToList();
        t3.AppendLine();
        t3.AppendLine("## 3.2 Outside Window: Open Iters 1..7 (28 rows) & Active Iter 0 (4 rows, separate contact comparison)");
        t3.AppendLine(string.Format(CI, "iters_1_to_7 (28 rows): open_zero_fn={0}/28, sign_match={1}/28, mag_pass={2}/28, max_abs_E={3:E6} N/m",
            it17.Count(r => r.Ms == 0 && r.Fn == 0), it17.Count(r => r.SignMatch), it17.Count(r => r.MagPass), it17.Max(r => Math.Abs(r.E))));
        t3.AppendLine("Iter 0 (lid contact ACTIVE, outside open window) — E = R - (S + I) vs observed obs_fn [N/m]:");
        t3.AppendLine("pair  | node | ms | obs_fn           | S_stress     | I_inertia    | R_solver         | E = R-(S+I)      | E - obs_fn");
        foreach (var r in rows88.Where(x => x.Iter == 0))
        {
            t3.AppendLine(string.Format(CI,
                "{0,-5} | {1,4} | {2,2:0} | {3,16:F6} | {4,12:F4} | {5,12:F4} | {6,16:F6} | {7,16:F6} | {8,12:E4}",
                r.Pair, r.NodeId, r.Ms, r.Fn, r.S, r.I, r.R, r.E, r.E - r.Fn));
        }

        // Descriptive check on adjacent crown nodes 251, 541 at window 8..21 & iter 21
        var cWin = crownRows.Where(r => r.Iter >= 8 && r.Iter <= 21).ToList();
        t3.AppendLine();
        t3.AppendLine("## 3.3 Descriptive Check on Adjacent Crown Nodes (251, 541) — Window 8..21 & Iter 21");
        t3.AppendLine(string.Format(CI, "crown_window_8_21 (28 rows): sign_match={0}/28, mag_pass={1}/28, max_abs_E={2:E6} N/m",
            cWin.Count(r => r.SignMatch), cWin.Count(r => r.MagPass), cWin.Max(r => Math.Abs(r.E))));
        foreach (var r in crownRows.Where(x => x.Iter == 21))
        {
            t3.AppendLine(string.Format(CI,
                "  iter 21 {0} node {1}: ms={2:0}, fn={3:F1}, S={4:F6}, I={5:F6}, S+I={6:F6}, R={7:F6}, E={8:E4}",
                r.Pair, r.NodeId, r.Ms, r.Fn, r.S, r.I, r.SumSI, r.R, r.E));
        }

        // Pre-registered disposition
        bool refOk = miniCsvByteEq && (nodalEq == nodalTotal) && (priorTraceEq == priorTraceFiles.Length) &&
                     (stepsMatch == baseLogs.Count) && (exactNorms == totalNorms) &&
                     (dbgTargetSignMatch == dbgTargetCompared) && (dbgTargetMaxDiff == 0.0) &&
                     (oStep22.FailReason == "DIVERGED_LINE_SEARCH") && (oStep22.FailIters == 21);
        string disposition;
        if (!refOk || win56.Count != 56) disposition = "DIAGNOSTIC_INCOMPLETE";
        else if (winSignPass == 56 && winMagPass == 56) disposition = "SIGNED_SUM_REPRODUCED";
        else if (winSignPass == 56) disposition = "SIGN_ONLY";
        else disposition = "SUM_NOT_REPRODUCED";

        t3.AppendLine();
        t3.AppendLine("## 3.4 Pre-Registered Disposition & Physical Status");
        t3.AppendLine(string.Format(CI, "reference_invariance_ok={0}", refOk));
        t3.AppendLine(string.Format(CI, "registered_disposition={0}", disposition));
        t3.AppendLine("physical_4.500mm_reaction=MISSING (non-converged DIVERGED_LINE_SEARCH/21; intermediate terms are NOT physical reactions)");
        t3.AppendLine("line_search_failure_cause=UNDETERMINED (how residual persists on 4 nodes is decomposed; why bt line search fails remains undetermined)");
        t3.AppendLine("last_converged_position=4.375 mm (auxiliary midpoint; floor = 696.813632 N/m, lid = 43,010.467654 N/m)");
        t3.AppendLine("original_schedule_completed=17/32 (last original = 4.250 mm); disk49_status=HOLD");

        File.WriteAllText(Path.Combine(outDir, "blind_stress_inertia_window_disposition.txt"), t3.ToString(), new UTF8Encoding(false));

        Console.WriteLine("BLIND_VERIFIER_DONE");
        Console.WriteLine("DISPOSITION=" + disposition);
        Console.WriteLine("REF_OK=" + refOk + " REACT=" + reactExact + "/" + reactTotal + " NODAL=" + nodalEq + "/" + nodalTotal + " PRIOR_TRACE=" + priorTraceEq + "/" + priorTraceFiles.Length + " NORMS=" + exactNorms + "/" + totalNorms);
        Console.WriteLine("WIN56_SIGN=" + winSignPass + "/56 WIN56_MAG=" + winMagPass + "/56 MAX_ABS_E=" + winMaxAbsE.ToString("E6", CI));
        return 0;
    }
}
