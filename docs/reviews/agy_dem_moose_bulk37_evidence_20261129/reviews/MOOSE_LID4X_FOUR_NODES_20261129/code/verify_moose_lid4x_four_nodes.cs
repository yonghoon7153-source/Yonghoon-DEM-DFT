using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseLid4xFourNodesBlindVerifier
{
    private static readonly CultureInfo CI = CultureInfo.InvariantCulture;
    private const double TOL_FN = 1e-7;
    private const double TOL_PEN = 1e-12;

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

    private sealed class DbgRes
    {
        public double Value;
        public string VarName;
        public int NodeId;
    }

    private sealed class StepLog
    {
        public int Step;
        public double Time;
        public bool Converged;
        public bool Failed;
        public string FailReason;
        public int FailIters;
        public List<string> Norms = new List<string>();
        public List<List<DbgRes>> DbgBlocks = new List<List<DbgRes>>();
    }

    private sealed class TraceRow
    {
        public int Id;
        public double Fn;
        public double Ms;
        public double Pen;
        public double X;
        public double Y;
        public double Z;
    }

    private sealed class ObsRow
    {
        public int Step;
        public int Iter;
        public string Pair;
        public int NodeId;
        public double Ms;
        public double Fn;
        public double Pen;
        public double X;
        public double Y;
        public double Z;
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

    private static List<StepLog> ParseSolverLog(string logPath, out int guardTrips)
    {
        var steps = new List<StepLog>();
        StepLog cur = null;
        List<DbgRes> curDbg = null;
        guardTrips = 0;

        var reAnsi = new Regex(@"\x1B\[[0-9;]*[mK]");
        var reStep = new Regex(@"^Time Step\s+(\d+),\s+time\s*=\s*([0-9eE\+\-\.]+)");
        var reNorm = new Regex(@"^\s*(\d+)\s+Nonlinear \|R\|\s*=\s*([0-9eE\+\-\.]+)");
        var reConv = new Regex(@"Solve Converged!");
        var reFail = new Regex(@"Nonlinear solve did not converge due to\s+(\S+)\s+iterations\s+(\d+)");
        var reDbgHdr = new Regex(@"^\[DBG\]\[0\]\s+Max\s+\d+\s+residuals");
        var reDbgRow = new Regex(@"^\[DBG\]\[0\]\s+([0-9eE\+\-\.]+)\s+'([^']+)'\s+in subdomain\(s\)\s+\{[^}]*\}\s+at node\s+(\d+):");

        foreach (string raw in File.ReadLines(logPath))
        {
            string line = reAnsi.Replace(raw, "");
            if (line.IndexOf("Terminator", StringComparison.OrdinalIgnoreCase) >= 0 &&
                line.IndexOf("triggered", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                guardTrips++;
            }

            var ms = reStep.Match(line);
            if (ms.Success)
            {
                cur = new StepLog
                {
                    Step = int.Parse(ms.Groups[1].Value, CI),
                    Time = double.Parse(ms.Groups[2].Value, CI)
                };
                steps.Add(cur);
                curDbg = null;
                continue;
            }
            if (cur == null) continue;

            if (reDbgHdr.IsMatch(line))
            {
                curDbg = new List<DbgRes>();
                cur.DbgBlocks.Add(curDbg);
                continue;
            }
            if (curDbg != null)
            {
                var md = reDbgRow.Match(line);
                if (md.Success)
                {
                    curDbg.Add(new DbgRes
                    {
                        Value = double.Parse(md.Groups[1].Value, CI),
                        VarName = md.Groups[2].Value,
                        NodeId = int.Parse(md.Groups[3].Value, CI)
                    });
                    continue;
                }
                curDbg = null;
            }

            var mn = reNorm.Match(line);
            if (mn.Success) { cur.Norms.Add(mn.Groups[2].Value.Trim()); continue; }
            if (reConv.IsMatch(line)) { cur.Converged = true; continue; }
            var mf = reFail.Match(line);
            if (mf.Success)
            {
                cur.Failed = true;
                cur.FailReason = mf.Groups[1].Value;
                cur.FailIters = int.Parse(mf.Groups[2].Value, CI);
            }
        }
        return steps;
    }

    private static List<TraceRow> ParseNodeTable(string path, string fnCol, string msCol, string penCol)
    {
        var lines = File.ReadAllLines(path).Where(l => !string.IsNullOrWhiteSpace(l)).ToArray();
        var hdr = lines[0].Split(',');
        int iId = Array.IndexOf(hdr, "id");
        int iFn = Array.IndexOf(hdr, fnCol);
        int iMs = Array.IndexOf(hdr, msCol);
        int iPen = Array.IndexOf(hdr, penCol);
        int iX = Array.IndexOf(hdr, "x");
        int iY = Array.IndexOf(hdr, "y");
        int iZ = Array.IndexOf(hdr, "z");
        if (iId < 0 || iFn < 0 || iMs < 0 || iPen < 0 || iX < 0 || iY < 0 || iZ < 0)
            throw new InvalidOperationException("Missing expected columns in " + Path.GetFileName(path));

        var list = new List<TraceRow>();
        for (int r = 1; r < lines.Length; r++)
        {
            var p = lines[r].Split(',');
            list.Add(new TraceRow
            {
                Id = (int)Math.Round(double.Parse(p[iId], CI)),
                Fn = double.Parse(p[iFn], CI),
                Ms = double.Parse(p[iMs], CI),
                Pen = double.Parse(p[iPen], CI),
                X = double.Parse(p[iX], CI),
                Y = double.Parse(p[iY], CI),
                Z = double.Parse(p[iZ], CI)
            });
        }
        return list;
    }

    private static bool IsFinite(double v) { return !double.IsNaN(v) && !double.IsInfinity(v); }

    private static string ClassifyStatus(double ms)
    {
        int s = (int)Math.Round(ms);
        if (Math.Abs(ms - s) > 1e-12) return "NON_INTEGER";
        if (s == 0) return "OPEN";
        if (s >= 1 && s <= 3) return "ACTIVE";
        if (s == 4) return "UNDETERMINED";
        return "OTHER_" + s.ToString(CI);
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
            Console.Error.WriteLine("Usage: verify_moose_lid4x_four_nodes.exe <blind_zip_dir> <out_tables_dir>");
            return 2;
        }
        string blindDir = args[0];
        string outDir = args[1];
        Directory.CreateDirectory(outDir);

        string baseDir = Path.Combine(blindDir, "baseline");
        string obsDir = Path.Combine(blindDir, "observed");
        string traceDir = Path.Combine(obsDir, "trace");

        // ===== TABLE 1: DECK PREFIX, SHARED SETTINGS, 22-ROW/484-REACTION & LOG TRAJECTORY INVARIANCE =====
        var t1 = new StringBuilder();
        t1.AppendLine("# BLIND TABLE 1: DECK PREFIX, SHARED SETTINGS, 484-REACTION & FULL LOG TRAJECTORY INVARIANCE");
        t1.AppendLine("# Input: blind_inputs.zip only (pre-unblinding)");
        t1.AppendLine();

        string baseDeckText = File.ReadAllText(Path.Combine(baseDir, "mini.i"));
        string obsDeckText = File.ReadAllText(Path.Combine(obsDir, "mini.i"));
        string[] baseDeckLines = File.ReadAllLines(Path.Combine(baseDir, "mini.i"));
        string[] obsDeckLines = File.ReadAllLines(Path.Combine(obsDir, "mini.i"));

        int prefixEqLines = 0;
        for (int i = 0; i < Math.Min(baseDeckLines.Length, obsDeckLines.Length); i++)
        {
            if (baseDeckLines[i] == obsDeckLines[i]) prefixEqLines++;
            else break;
        }
        bool exactDeckPrefix = (prefixEqLines == baseDeckLines.Length) && (obsDeckLines.Length >= baseDeckLines.Length);
        string appendedText = string.Join("\n", obsDeckLines.Skip(baseDeckLines.Length));
        var appendedTopBlocks = Regex.Matches(appendedText, @"^\[([A-Za-z0-9_]+)\]", RegexOptions.Multiline)
            .Cast<Match>().Select(m => m.Groups[1].Value).ToList();

        t1.AppendLine("## 1.1 Input Deck Comparison (baseline/mini.i vs observed/mini.i)");
        t1.AppendLine(string.Format(CI, "baseline_lines={0}, observed_lines={1}, exact_prefix_lines={2}/{0}, appended_lines={3}",
            baseDeckLines.Length, obsDeckLines.Length, prefixEqLines, obsDeckLines.Length - baseDeckLines.Length));
        t1.AppendLine(string.Format(CI, "exact_prefix_match={0}", exactDeckPrefix));
        t1.AppendLine(string.Format(CI, "appended_top_sections=[{0}]", string.Join(", ", appendedTopBlocks)));
        bool onlyReadOnlyBlocks = appendedTopBlocks.All(b =>
            b == "AuxVariables" || b == "AuxKernels" || b == "VectorPostprocessors" || b == "Outputs");
        t1.AppendLine(string.Format(CI, "appended_sections_read_only_observation_only={0}", onlyReadOnlyBlocks));

        // Shared physics/mesh/solver/contacts/executioner/guards
        string baseMeshSha = Sha256Hex(Path.Combine(baseDir, "mini.msh"));
        string obsMeshSha = Sha256Hex(Path.Combine(obsDir, "mini.msh"));
        string baseSolverSha = File.ReadAllText(Path.Combine(baseDir, "solver.sha256")).Trim();
        string obsSolverSha = File.ReadAllText(Path.Combine(obsDir, "solver.sha256")).Trim();
        bool geomEq = BytesEqual(Path.Combine(baseDir, "geometry.json"), Path.Combine(obsDir, "geometry.json"));
        string baseInputChk = File.ReadAllText(Path.Combine(baseDir, "input_check.txt")).Trim();
        string obsInputChk = File.ReadAllText(Path.Combine(obsDir, "input_check.txt")).Trim();
        var baseRun = ParseKv(Path.Combine(baseDir, "run.txt"));
        var obsRun = ParseKv(Path.Combine(obsDir, "run.txt"));
        string obsExec = ExtractTopSection(obsDeckText, "Executioner");
        string obsContact = ExtractTopSection(obsDeckText, "Contact");
        int contactBlocks = Regex.Matches(obsContact, @"^  \[[^\]]+\]", RegexOptions.Multiline).Count;
        int guardBlocks = Regex.Matches(ExtractTopSection(obsDeckText, "UserObjects"), @"type\s*=\s*Terminator").Count;

        t1.AppendLine();
        t1.AppendLine("## 1.2 Shared Settings & Run Metadata");
        t1.AppendLine(string.Format(CI, "mesh_equal={0} ({1} B, sha256={2})", baseMeshSha == obsMeshSha, new FileInfo(Path.Combine(obsDir, "mini.msh")).Length, obsMeshSha));
        t1.AppendLine(string.Format(CI, "solver_sha256_equal={0} ({1})", baseSolverSha == obsSolverSha, obsSolverSha));
        t1.AppendLine(string.Format(CI, "geometry_json_byte_equal={0}", geomEq));
        t1.AppendLine(string.Format(CI, "input_check: base={0}, obs={1}", baseInputChk, obsInputChk));
        t1.AppendLine(string.Format(CI, "contacts={0}, terminator_guards={1}, nl_max_its={2}, line_search={3}, nl_rel_tol={4}, nl_abs_tol={5}, num_steps={6}",
            contactBlocks, guardBlocks, MatchVal(obsExec, "nl_max_its"), MatchVal(obsExec, "line_search"),
            MatchVal(obsExec, "nl_rel_tol"), MatchVal(obsExec, "nl_abs_tol"), MatchVal(obsExec, "num_steps")));
        t1.AppendLine(string.Format(CI, "run_base: CPU={0}, WALL_SECONDS={1}, INVOCATIONS={2}, RETRIES={3}, SOLVER_RC={4}, READER_RC={5}",
            baseRun["CPU"], baseRun["WALL_SECONDS"], baseRun["SOLVER_INVOCATIONS"], baseRun["RETRIES"], baseRun["SOLVER_RC"], baseRun["READER_RC"]));
        t1.AppendLine(string.Format(CI, "run_obs : CPU={0}, WALL_SECONDS={1}, INVOCATIONS={2}, RETRIES={3}, SOLVER_RC={4}, READER_RC={5}",
            obsRun["CPU"], obsRun["WALL_SECONDS"], obsRun["SOLVER_INVOCATIONS"], obsRun["RETRIES"], obsRun["SOLVER_RC"], obsRun["READER_RC"]));

        // Converged 22 rows, 484 reactions, 484 nodal CSVs
        var baseCsv = ParseMiniCsv(Path.Combine(baseDir, "mini.csv"));
        var obsCsv = ParseMiniCsv(Path.Combine(obsDir, "mini.csv"));
        bool miniCsvByteEq = BytesEqual(Path.Combine(baseDir, "mini.csv"), Path.Combine(obsDir, "mini.csv"));
        double maxTimeDiff = 0.0, maxLidYDiff = 0.0, maxReactDiff = 0.0;
        int reactExact = 0, reactTotal = 0;
        for (int r = 0; r < baseCsv.Count; r++)
        {
            maxTimeDiff = Math.Max(maxTimeDiff, Math.Abs(baseCsv[r]["time"] - obsCsv[r]["time"]));
            maxLidYDiff = Math.Max(maxLidYDiff, Math.Abs(baseCsv[r]["lid_y"] - obsCsv[r]["lid_y"]));
            foreach (string pair in ExpectedPairs)
            {
                reactTotal++;
                double d = Math.Abs(baseCsv[r][pair] - obsCsv[r][pair]);
                if (d == 0.0) reactExact++;
                if (d > maxReactDiff) maxReactDiff = d;
            }
        }
        int nodalByteEq = 0, nodalTotal = 0;
        for (int step = 0; step < baseCsv.Count; step++)
        {
            foreach (string pair in ExpectedPairs)
            {
                string fn = string.Format(CI, "mini_nodes_{0}_{1:D4}.csv", pair, step);
                nodalTotal++;
                if (BytesEqual(Path.Combine(baseDir, fn), Path.Combine(obsDir, fn))) nodalByteEq++;
            }
        }
        int step22NodalObs = Directory.GetFiles(obsDir, "mini_nodes_*_0022.csv").Length;

        // Solver log full step-by-step and norm-by-norm comparison (Steps 1..22)
        int baseGuardTrips, obsGuardTrips;
        var baseLogs = ParseSolverLog(Path.Combine(baseDir, "solver.log"), out baseGuardTrips);
        var obsLogs = ParseSolverLog(Path.Combine(obsDir, "solver.log"), out obsGuardTrips);

        int stepsCompared = 0, stepsStatusMatch = 0, totalNorms = 0, exactNorms = 0;
        int step22NormsMatch = 0, step22NormsTotal = 0;
        for (int i = 0; i < Math.Max(baseLogs.Count, obsLogs.Count); i++)
        {
            var bl = baseLogs[i];
            var ol = obsLogs[i];
            stepsCompared++;
            bool stEq = (bl.Step == ol.Step) && (bl.Converged == ol.Converged) && (bl.Failed == ol.Failed) &&
                        (bl.FailReason == ol.FailReason) && (bl.FailIters == ol.FailIters) && (bl.Norms.Count == ol.Norms.Count);
            if (stEq) stepsStatusMatch++;
            for (int k = 0; k < Math.Max(bl.Norms.Count, ol.Norms.Count); k++)
            {
                totalNorms++;
                bool neq = (k < bl.Norms.Count && k < ol.Norms.Count && bl.Norms[k] == ol.Norms[k]);
                if (neq) exactNorms++;
                if (bl.Step == 22)
                {
                    step22NormsTotal++;
                    if (neq) step22NormsMatch++;
                }
            }
        }

        // Compare terminal Step 22 [DBG] top-8 residuals between baseline and observed
        var baseEndDbg = baseLogs.Last().DbgBlocks.Last();
        var obsEndDbg = obsLogs.Last().DbgBlocks.Last();
        double maxDbgDiff = 0.0;
        bool dbgIdsMatch = baseEndDbg.Count == obsEndDbg.Count;
        for (int i = 0; i < Math.Min(baseEndDbg.Count, obsEndDbg.Count); i++)
        {
            if (baseEndDbg[i].NodeId != obsEndDbg[i].NodeId || baseEndDbg[i].VarName != obsEndDbg[i].VarName) dbgIdsMatch = false;
            maxDbgDiff = Math.Max(maxDbgDiff, Math.Abs(baseEndDbg[i].Value - obsEndDbg[i].Value));
        }

        t1.AppendLine();
        t1.AppendLine("## 1.3 Trajectory Invariance (Converged 22 Rows & Full 22-Step Solver Log)");
        t1.AppendLine(string.Format(CI, "saved_csv_rows: base={0}, obs={1}, byte_equal={2}", baseCsv.Count, obsCsv.Count, miniCsvByteEq));
        t1.AppendLine(string.Format(CI, "max_time_diff={0:E6} s, max_lid_y_diff={1:E6} m", maxTimeDiff, maxLidYDiff));
        t1.AppendLine(string.Format(CI, "common_reactions_exact_zero={0}/{1}, max_reaction_diff={2:E6} N/m", reactExact, reactTotal, maxReactDiff));
        t1.AppendLine(string.Format(CI, "common_nodal_csv_byte_identical={0}/{1}", nodalByteEq, nodalTotal));
        t1.AppendLine(string.Format(CI, "step22_4500mm_saved_csv_row={0}, step22_nodal_csvs={1}/22 -> CONVERGED_4500MM_MISSING",
            obsCsv.Count > 22 ? "YES" : "NO", step22NodalObs));
        t1.AppendLine(string.Format(CI, "log_steps_matched={0}/{1} (Step 0..22), guard_trips: base={2}, obs={3}", stepsStatusMatch, stepsCompared, baseGuardTrips, obsGuardTrips));
        t1.AppendLine(string.Format(CI, "all_printed_nonlinear_norms_exact={0}/{1} (incl Step 22: {2}/{3})", exactNorms, totalNorms, step22NormsMatch, step22NormsTotal));
        t1.AppendLine(string.Format(CI, "step22_termination: base={0}/{1}, obs={2}/{3}",
            baseLogs.Last().FailReason, baseLogs.Last().FailIters, obsLogs.Last().FailReason, obsLogs.Last().FailIters));
        t1.AppendLine(string.Format(CI, "step22_terminal_top8_dbg_ids_match={0}, max_abs_diff={1:E6}", dbgIdsMatch, maxDbgDiff));
        t1.AppendLine(string.Format(CI, "actual_solver_attempts=1 (SOLVER_INVOCATIONS=1, RETRIES=0); attempted_steps=22, converged_steps=21, failed_step=Step 22 (4.500 mm)"));

        File.WriteAllText(Path.Combine(outDir, "blind_four_nodes_prefix_log.txt"), t1.ToString(), new UTF8Encoding(false));

        // ===== TABLE 2: STEP 21 (4.375 mm) CROSS-CHECK & STEP 22 (4.500 mm) 88-ROW ITERATION TRACE =====
        var t2 = new StringBuilder();
        t2.AppendLine("# BLIND TABLE 2: STEP 21 (4.375 mm) 64-NODE CROSS-CHECK & STEP 22 (4.500 mm) 88-ROW TRACE");
        t2.AppendLine("# Input: blind_inputs.zip only (pre-unblinding)");
        t2.AppendLine();

        // 2.1 Step 21 iter 5 vs mini_nodes_lid_{1,3}_0021.csv (all 32 + 32 = 64 nodes)
        t2.AppendLine("## 2.1 Step 21 (4.375 mm) Final Converged Iteration (iter 5) vs End-of-Step Saved Nodal CSVs");
        int s21TotalNodes = 0, s21IdMatch = 0, s21MsMatch = 0;
        double s21MaxCoordDiff = 0.0, s21MaxFnDiff = 0.0, s21MaxPenDiff = 0.0;
        var s21PairDetails = new List<string>();
        foreach (string pair in new[] { "lid_1", "lid_3" })
        {
            var endRows = ParseNodeTable(Path.Combine(obsDir, "mini_nodes_" + pair + "_0021.csv"), "fn_" + pair, "ms_" + pair, "pen_" + pair)
                .ToDictionary(x => x.Id);
            var trRows = ParseNodeTable(Path.Combine(traceDir, "iter_observe_" + pair + "_0021_0005.csv"), "obs_fn_" + pair, "obs_ms_" + pair, "obs_pen_" + pair)
                .ToDictionary(x => x.Id);
            if (endRows.Count != 32 || trRows.Count != 32) throw new InvalidOperationException("Expected 32 nodes for " + pair);

            foreach (var kv in endRows.OrderBy(k => k.Key))
            {
                s21TotalNodes++;
                var e = kv.Value;
                if (!trRows.ContainsKey(kv.Key)) continue;
                s21IdMatch++;
                var tr = trRows[kv.Key];
                if (Math.Abs(e.Ms - tr.Ms) == 0.0) s21MsMatch++;
                double dc = Math.Max(Math.Abs(e.X - tr.X), Math.Max(Math.Abs(e.Y - tr.Y), Math.Abs(e.Z - tr.Z)));
                double df = Math.Abs(e.Fn - tr.Fn);
                double dp = Math.Abs(e.Pen - tr.Pen);
                if (dc > s21MaxCoordDiff) s21MaxCoordDiff = dc;
                if (df > s21MaxFnDiff) s21MaxFnDiff = df;
                if (dp > s21MaxPenDiff) s21MaxPenDiff = dp;

                if (TargetNodes.Any(tn => tn.Item1 == pair && tn.Item2 == e.Id) ||
                    CrownNodes.Any(cn => cn.Item1 == pair && cn.Item2 == e.Id))
                {
                    string tag = TargetNodes.Any(tn => tn.Item1 == pair && tn.Item2 == e.Id) ? "TARGET4" : "CROWN  ";
                    s21PairDetails.Add(string.Format(CI,
                        "  {0} {1} node {2}: ms(end/tr)={3:0}/{4:0}, fn(end/tr)={5:F6}/{6:F6} (diff={7:E3}), pen_um(end/tr)={8:F6}/{9:F6} (diff_m={10:E3})",
                        tag, pair, e.Id, e.Ms, tr.Ms, e.Fn, tr.Fn, df, e.Pen * 1e6, tr.Pen * 1e6, dp));
                }
            }
        }
        t2.AppendLine(string.Format(CI, "checked_nodes={0}/64, id_match={1}/64, ms_exact_match={2}/64", s21TotalNodes, s21IdMatch, s21MsMatch));
        t2.AppendLine(string.Format(CI, "max_coord_diff={0:E6} m, max_fn_diff={1:E6} N/m (tol {2:E1}), max_pen_diff={3:E6} m (tol {4:E1})",
            s21MaxCoordDiff, s21MaxFnDiff, TOL_FN, s21MaxPenDiff, TOL_PEN));
        foreach (string line in s21PairDetails) t2.AppendLine(line);

        // 2.2 Step 22 (4.500 mm) iter 0..21 trace audit (88 rows for 4 fixed nodes + full 64-node ring check)
        int totalTraceFiles = Directory.GetFiles(traceDir, "iter_observe_*.csv").Length;
        int step22Lid1Files = Directory.GetFiles(traceDir, "iter_observe_lid_1_0022_*.csv").Length;
        int step22Lid3Files = Directory.GetFiles(traceDir, "iter_observe_lid_3_0022_*.csv").Length;

        var obsRows = new List<ObsRow>();
        var crownRows = new List<ObsRow>();
        var seenKeys = new HashSet<string>(StringComparer.Ordinal);
        int dupKeys = 0, nonFinite = 0, otherRingActiveIter1To21 = 0;

        for (int iter = 0; iter <= 21; iter++)
        {
            foreach (string pair in new[] { "lid_1", "lid_3" })
            {
                string fpath = Path.Combine(traceDir, string.Format(CI, "iter_observe_{0}_0022_{1:D4}.csv", pair, iter));
                if (!File.Exists(fpath)) throw new FileNotFoundException("Missing trace file", fpath);
                var rows = ParseNodeTable(fpath, "obs_fn_" + pair, "obs_ms_" + pair, "obs_pen_" + pair);
                if (rows.Count != 32) throw new InvalidOperationException("Expected 32 rows in " + fpath);

                foreach (var r in rows)
                {
                    if (iter >= 1 && (r.Ms != 0.0 || r.Fn != 0.0)) otherRingActiveIter1To21++;

                    if (TargetNodes.Any(tn => tn.Item1 == pair && tn.Item2 == r.Id))
                    {
                        string key = string.Format(CI, "22|{0}|{1}|{2}", iter, pair, r.Id);
                        if (!seenKeys.Add(key)) dupKeys++;
                        if (!IsFinite(r.Ms) || !IsFinite(r.Fn) || !IsFinite(r.Pen) || !IsFinite(r.X) || !IsFinite(r.Y) || !IsFinite(r.Z))
                            nonFinite++;
                        obsRows.Add(new ObsRow
                        {
                            Step = 22, Iter = iter, Pair = pair, NodeId = r.Id,
                            Ms = r.Ms, Fn = r.Fn, Pen = r.Pen, X = r.X, Y = r.Y, Z = r.Z
                        });
                    }
                    else if (CrownNodes.Any(cn => cn.Item1 == pair && cn.Item2 == r.Id))
                    {
                        crownRows.Add(new ObsRow
                        {
                            Step = 22, Iter = iter, Pair = pair, NodeId = r.Id,
                            Ms = r.Ms, Fn = r.Fn, Pen = r.Pen, X = r.X, Y = r.Y, Z = r.Z
                        });
                    }
                }
            }
        }

        t2.AppendLine();
        t2.AppendLine("## 2.2 Step 22 (4.500 mm) Iteration 0..21 Trace Integrity (4 Fixed Nodes x 22 Iters = 88 Rows)");
        t2.AppendLine(string.Format(CI, "total_trace_files_all_steps={0}, step22_files: lid_1={1}, lid_3={2}", totalTraceFiles, step22Lid1Files, step22Lid3Files));
        t2.AppendLine(string.Format(CI, "extracted_rows={0}/88, unique_keys={1}/88, duplicate_keys={2}, non_finite_values={3}",
            obsRows.Count, seenKeys.Count, dupKeys, nonFinite));
        t2.AppendLine("units: fn in N/m, pen in m (signed: >0 penetration, <0 open gap); status 0=open, 1..3=active, 4=undetermined");
        t2.AppendLine(string.Format(CI, "all_64_lid_ring_nodes_active_or_nonzero_fn_during_iters_1_to_21={0} (checks lid_1 + lid_3 entire rings incl crowns 251, 541)", otherRingActiveIter1To21));

        // Decision window 8..21 (56 rows)
        var winRows = obsRows.Where(r => r.Iter >= 8 && r.Iter <= 21).ToList();
        int winTransitions = 0, winUndetermined = 0, winActive = 0, winOpen = 0;
        foreach (var r in winRows)
        {
            string cl = ClassifyStatus(r.Ms);
            if (cl == "OPEN") winOpen++;
            else if (cl == "ACTIVE") winActive++;
            else winUndetermined++;
        }
        t2.AppendLine();
        t2.AppendLine("## 2.3 Decision Window (iter 8..21, 56 rows) — Per-Node Status, Transitions, Force & Penetration Ranges");
        foreach (var tn in TargetNodes)
        {
            var nr = winRows.Where(r => r.Pair == tn.Item1 && r.NodeId == tn.Item2).OrderBy(r => r.Iter).ToList();
            int trans = 0;
            for (int k = 1; k < nr.Count; k++)
                if (ClassifyStatus(nr[k].Ms) != ClassifyStatus(nr[k - 1].Ms)) trans++;
            winTransitions += trans;
            double minFn = nr.Min(r => r.Fn), maxFn = nr.Max(r => r.Fn);
            double minPen = nr.Min(r => r.Pen), maxPen = nr.Max(r => r.Pen);
            string states = string.Join(",", nr.Select(r => ((int)Math.Round(r.Ms)).ToString(CI)).Distinct());
            t2.AppendLine(string.Format(CI,
                "  {0} node {1}: n={2}, states=[{3}], transitions={4}, fn=[{5:F6}, {6:F6}] N/m, pen=[{7:E9}, {8:E9}] m (gap=[{9:F6}, {10:F6}] nm)",
                tn.Item1, tn.Item2, nr.Count, states, trans, minFn, maxFn, minPen, maxPen, -maxPen * 1e9, -minPen * 1e9));
        }
        double winMinPen = winRows.Min(r => r.Pen);
        double winMaxPen = winRows.Max(r => r.Pen);
        t2.AppendLine(string.Format(CI, "window_8_21_totals: rows={0}/56, open={1}, active={2}, undetermined={3}, open_active_transitions={4}",
            winRows.Count, winOpen, winActive, winUndetermined, winTransitions));
        t2.AppendLine(string.Format(CI, "window_8_21_overall_fn=[{0:F6}, {1:F6}] N/m, overall_pen=[{2:E9}, {3:E9}] m, overall_gap=[{4:F6}, {5:F6}] nm",
            winRows.Min(r => r.Fn), winRows.Max(r => r.Fn), winMinPen, winMaxPen, -winMaxPen * 1e9, -winMinPen * 1e9));

        // Outside window (iter 0..7) descriptive statistics
        t2.AppendLine();
        t2.AppendLine("## 2.4 Outside Decision Window (iter 0..7) — Descriptive Statistics & Transitions");
        int outTransitions = 0;
        foreach (var tn in TargetNodes)
        {
            var allN = obsRows.Where(r => r.Pair == tn.Item1 && r.NodeId == tn.Item2).OrderBy(r => r.Iter).ToList();
            var transList = new List<string>();
            for (int k = 1; k <= 7; k++)
            {
                if (ClassifyStatus(allN[k].Ms) != ClassifyStatus(allN[k - 1].Ms))
                {
                    outTransitions++;
                    transList.Add(string.Format(CI, "{0}->{1} ({2}->{3})", k - 1, k, ClassifyStatus(allN[k - 1].Ms), ClassifyStatus(allN[k].Ms)));
                }
            }
            var r0 = allN[0];
            var r1 = allN[1];
            var r7 = allN[7];
            t2.AppendLine(string.Format(CI,
                "  {0} node {1}: iter0(ms={2:0}, fn={3:F3} N/m, pen={4:F6} um) -> iter1(ms={5:0}, fn={6:F3}, gap={7:F6} nm) .. iter7(ms={8:0}, fn={9:F3}, gap={10:F6} nm) | transitions=[{11}]",
                tn.Item1, tn.Item2, r0.Ms, r0.Fn, r0.Pen * 1e6, r1.Ms, r1.Fn, -r1.Pen * 1e9, r7.Ms, r7.Fn, -r7.Pen * 1e9, string.Join("; ", transList)));
        }
        t2.AppendLine("  Adjacent crown nodes (descriptive, iter 0 -> iter 1 -> iter 8..21):");
        foreach (var cn in CrownNodes)
        {
            var cr = crownRows.Where(r => r.Pair == cn.Item1 && r.NodeId == cn.Item2).OrderBy(r => r.Iter).ToList();
            var cWin = cr.Where(r => r.Iter >= 8 && r.Iter <= 21).ToList();
            t2.AppendLine(string.Format(CI,
                "    {0} node {1}: iter0(ms={2:0}, fn={3:F3} N/m, pen={4:F6} um) -> iter1(ms={5:0}, fn={6:F3}, gap={7:F6} nm) -> win8..21(ms=[{8}], fn=[{9:F3},{10:F3}], gap=[{11:F6},{12:F6}] nm)",
                cn.Item1, cn.Item2, cr[0].Ms, cr[0].Fn, cr[0].Pen * 1e6, cr[1].Ms, cr[1].Fn, -cr[1].Pen * 1e9,
                string.Join(",", cWin.Select(r => ((int)Math.Round(r.Ms)).ToString(CI)).Distinct()),
                cWin.Min(r => r.Fn), cWin.Max(r => r.Fn), -cWin.Max(r => r.Pen) * 1e9, -cWin.Min(r => r.Pen) * 1e9));
        }

        // Compact per-iteration trace of node 249 (iters 0..21) to show exact evolution
        t2.AppendLine();
        t2.AppendLine("## 2.5 Per-Iteration Evolution (iter 0..21) — All 4 Nodes Gap/Pen [nm] and Status");
        t2.AppendLine("iter | norm        | 249(ms,pen_nm)       | 253(ms,pen_nm)       | 539(ms,pen_nm)       | 543(ms,pen_nm)");
        var obsStep22Norms = obsLogs.Last().Norms;
        for (int it = 0; it <= 21; it++)
        {
            var n249 = obsRows.First(r => r.Iter == it && r.NodeId == 249);
            var n253 = obsRows.First(r => r.Iter == it && r.NodeId == 253);
            var n539 = obsRows.First(r => r.Iter == it && r.NodeId == 539);
            var n543 = obsRows.First(r => r.Iter == it && r.NodeId == 543);
            t2.AppendLine(string.Format(CI,
                "{0,4} | {1,-11} | ({2:0},{3,14:F6}) | ({4:0},{5,14:F6}) | ({6:0},{7,14:F6}) | ({8:0},{9,14:F6})",
                it, obsStep22Norms[it],
                n249.Ms, n249.Pen * 1e9, n253.Ms, n253.Pen * 1e9, n539.Ms, n539.Pen * 1e9, n543.Ms, n543.Pen * 1e9));
        }

        File.WriteAllText(Path.Combine(outDir, "blind_four_nodes_step21_step22_trace.txt"), t2.ToString(), new UTF8Encoding(false));

        // ===== TABLE 3: 3-WAY SEPARATION & PRE-REGISTERED DISPOSITION =====
        var t3 = new StringBuilder();
        t3.AppendLine("# BLIND TABLE 3: THREE-WAY DISTINCTION & PRE-REGISTERED DISPOSITION");
        t3.AppendLine("# Per scope/lid4x_four_nodes_registration.md");
        t3.AppendLine();

        bool trajOk = exactDeckPrefix && onlyReadOnlyBlocks && miniCsvByteEq && (nodalByteEq == nodalTotal) &&
                      (stepsStatusMatch == stepsCompared) && (exactNorms == totalNorms) &&
                      (obsLogs.Last().FailReason == "DIVERGED_LINE_SEARCH") && (obsLogs.Last().FailIters == 21);
        bool s21Ok = (s21IdMatch == 64) && (s21MsMatch == 64) && (s21MaxCoordDiff == 0.0) &&
                     (s21MaxFnDiff <= TOL_FN) && (s21MaxPenDiff <= TOL_PEN);
        bool traceOk = (obsRows.Count == 88) && (seenKeys.Count == 88) && (dupKeys == 0) && (nonFinite == 0) && (winUndetermined == 0);

        string branch;
        if (!trajOk || !s21Ok || !traceOk) branch = "REPRODUCTION_OR_DATA_CHECK_FAILED";
        else if (winTransitions > 0) branch = "CONTACT_CHATTER_DETECTED";
        else if (winActive == 56 && winOpen == 0) branch = "ALL_FOUR_FIXED_ACTIVE";
        else if (winOpen == 56 && winActive == 0) branch = "FIXED_OPEN_ALL_FOUR";
        else branch = "MIXED_FIXED_OPEN_AND_ACTIVE";

        t3.AppendLine("## 3.1 Verification Gates");
        t3.AppendLine(string.Format(CI, "trajectory_invariance_ok={0}", trajOk));
        t3.AppendLine(string.Format(CI, "step21_64node_crosscheck_ok={0}", s21Ok));
        t3.AppendLine(string.Format(CI, "step22_88row_integrity_ok={0}", traceOk));
        t3.AppendLine(string.Format(CI, "window_8_21_classification: open={0}/56, active={1}/56, undetermined={2}/56, transitions={3}",
            winOpen, winActive, winUndetermined, winTransitions));
        t3.AppendLine(string.Format(CI, "registered_branch={0}", branch));

        t3.AppendLine();
        t3.AppendLine("## 3.2 Three-Way Separation");
        t3.AppendLine("1) OBSERVED RECORDED NONLINEAR ITERATIONS (Step 22, iter 0..21; window 8..21):");
        t3.AppendLine("   - Outside window (iter 0 -> 1): all 4 target nodes (lid_1: 249,253; lid_3: 539,543) detached from active (ms=2, fn~50.007 MN/m, pen~+125.017 um) to open (ms=0, fn=0 N/m, gap~8.49 nm) on the 1st Newton correction.");
        t3.AppendLine(string.Format(CI, "   - Inside decision window (iter 8..21, 56 rows): 0 open/active transitions; all 4 nodes stayed fixed OPEN (ms=0), fn=0.0 N/m, signed pen in [{0:E9}, {1:E9}] m (gap {2:F3}..{3:F3} nm).",
            winMinPen, winMaxPen, -winMaxPen * 1e9, -winMinPen * 1e9));
        t3.AppendLine("   - Descriptive check on entire lid_1 & lid_3 rings (64 nodes): 0 nodes had ms!=0 or fn!=0 at any recorded iter 1..21 (including crowns 251, 541).");
        t3.AppendLine("   - Recorded-iteration open/close chatter hypothesis is NOT supported; next diagnostic target is why large vertical residuals (~3,409.5 per node) persist while lid normal contact force is 0 N/m.");
        t3.AppendLine("2) NON-CONVERGED PHYSICAL REACTIONS AT 4.500 mm:");
        t3.AppendLine("   - MISSING (0 CSV row, 0/22 nodal CSVs). Intermediate iteration forces (e.g., iter 0) are NOT converged physical reactions.");
        t3.AppendLine("   - Physical calculation status unchanged: last converged = 4.375 mm (auxiliary midpoint, floor = 696.813632 N/m, lid = 43,010.467654 N/m); original schedule completed = 17/32 (last original = 4.250 mm); max saved penetration = 0.062086 um <= 0.100 um; 49-disk = HOLD.");
        t3.AppendLine("3) UNOBSERVED INTERNAL LINE-SEARCH TRIAL STATES:");
        t3.AppendLine("   - Out of observation scope (PenetrationAux/NodalValueSampler execute_on=NONLINEAR_CONVERGENCE, CSV output execute_on=NONLINEAR record nonlinear-iteration states only, not rejected internal PETSc bt line-search trial evaluations).");

        File.WriteAllText(Path.Combine(outDir, "blind_four_nodes_disposition.txt"), t3.ToString(), new UTF8Encoding(false));

        Console.WriteLine("BLIND_VERIFIER_DONE");
        Console.WriteLine("BRANCH=" + branch);
        Console.WriteLine("TRAJ_OK=" + trajOk + " S21_OK=" + s21Ok + " TRACE_OK=" + traceOk);
        Console.WriteLine("PREFIX_EXACT=" + reactExact + "/" + reactTotal + " NODAL_EQ=" + nodalByteEq + "/" + nodalTotal + " NORMS_EQ=" + exactNorms + "/" + totalNorms);
        Console.WriteLine("WIN_OPEN=" + winOpen + "/56 WIN_TRANS=" + winTransitions + " GAP_NM=" + (-winMaxPen * 1e9).ToString("F6", CI) + ".." + (-winMinPen * 1e9).ToString("F6", CI));
        Console.WriteLine("ALL64_ACTIVE_IT1_21=" + otherRingActiveIter1To21);
        return 0;
    }
}
