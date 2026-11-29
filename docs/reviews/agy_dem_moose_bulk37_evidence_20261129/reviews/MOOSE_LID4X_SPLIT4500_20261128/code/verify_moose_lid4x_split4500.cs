using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseLid4xSplit4500BlindVerifier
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

    private static readonly string[] GroupOrder = new string[] { "floor", "lid", "inside", "left", "right" };

    private sealed class PairSpec
    {
        public string Name;
        public string Group;
        public string Formulation;
        public string Penalty;
        public string NormalizePenalty;
        public string Model;
        public string Friction;
    }

    private sealed class DbgResidual
    {
        public double Value;
        public string VarName;
        public int NodeId;
        public double X;
        public double Y;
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
        public List<List<DbgResidual>> DbgBlocks = new List<List<DbgResidual>>();
    }

    private sealed class NodalRec
    {
        public int Step;
        public double Tick;
        public double Mm;
        public string Pair;
        public string Group;
        public int NodeId;
        public double Fn;
        public double Fy;
        public double Ms;
        public double PenM;
        public double X;
        public double Y;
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

    private static string MatchVal(string block, string key)
    {
        var m = Regex.Match(block, @"^\s*" + Regex.Escape(key) + @"\s*=\s*(.+?)\s*$", RegexOptions.Multiline);
        return m.Success ? m.Groups[1].Value.Trim() : "<missing>";
    }

    private static string ExtractTopSection(string deckText, string name)
    {
        var m = Regex.Match(deckText, @"^\[" + Regex.Escape(name) + @"\]\r?\n(.*?)^\[\]", RegexOptions.Singleline | RegexOptions.Multiline);
        return m.Success ? m.Groups[1].Value : "";
    }

    private static List<PairSpec> ParseContacts(string deckText)
    {
        var specs = new List<PairSpec>();
        string sec = ExtractTopSection(deckText, "Contact");
        if (string.IsNullOrEmpty(sec)) return specs;
        foreach (Match mb in Regex.Matches(sec, @"^  \[([^\]]+)\]\r?\n(.*?)^  \[\]", RegexOptions.Singleline | RegexOptions.Multiline))
        {
            string name = mb.Groups[1].Value.Trim();
            string body = mb.Groups[2].Value;
            specs.Add(new PairSpec
            {
                Name = name,
                Group = GroupOf(name),
                Formulation = MatchVal(body, "formulation"),
                Penalty = MatchVal(body, "penalty"),
                NormalizePenalty = MatchVal(body, "normalize_penalty"),
                Model = MatchVal(body, "model"),
                Friction = MatchVal(body, "friction_coefficient")
            });
        }
        return specs;
    }

    private static List<double> ParseTimeSequence(string deckText)
    {
        var m = Regex.Match(deckText, @"time_sequence\s*=\s*'([^']+)'");
        if (!m.Success) return new List<double>();
        return m.Groups[1].Value
            .Split(new[] { ' ', '\t', '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries)
            .Select(s => double.Parse(s, CI))
            .ToList();
    }

    private static List<StepLog> ParseSolverLog(string logPath, out int guardTrips)
    {
        var steps = new List<StepLog>();
        StepLog cur = null;
        List<DbgResidual> curDbg = null;
        guardTrips = 0;

        var reStep = new Regex(@"^Time Step\s+(\d+),\s+time\s*=\s*([0-9eE\+\-\.]+)(?:,\s*dt\s*=\s*([0-9eE\+\-\.]+))?");
        var reNorm = new Regex(@"^\s*(\d+)\s+Nonlinear \|R\|\s*=\s*([0-9eE\+\-\.]+)");
        var reConv = new Regex(@"Solve Converged!");
        var reFail = new Regex(@"Nonlinear solve did not converge due to\s+(\S+)\s+iterations\s+(\d+)");
        var reDbgHdr = new Regex(@"^\[DBG\]\[0\]\s+Max\s+\d+\s+residuals");
        var reDbgRow = new Regex(@"^\[DBG\]\[0\]\s+([0-9eE\+\-\.]+)\s+'([^']+)'\s+in subdomain\(s\)\s+\{[^}]*\}\s+at node\s+(\d+):\s+\(x,y,z\)=\(\s*([0-9eE\+\-\.]+),\s*([0-9eE\+\-\.]+),");

        var reAnsi = new Regex(@"\x1B\[[0-9;]*[mK]");
        foreach (string rawLine in File.ReadLines(logPath))
        {
            string line = reAnsi.Replace(rawLine, "");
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
                    Time = double.Parse(ms.Groups[2].Value, CI),
                    Dt = ms.Groups[3].Success ? (double?)double.Parse(ms.Groups[3].Value, CI) : null
                };
                steps.Add(cur);
                curDbg = null;
                continue;
            }
            if (cur == null) continue;

            if (reDbgHdr.IsMatch(line))
            {
                curDbg = new List<DbgResidual>();
                cur.DbgBlocks.Add(curDbg);
                continue;
            }
            if (curDbg != null)
            {
                var md = reDbgRow.Match(line);
                if (md.Success)
                {
                    curDbg.Add(new DbgResidual
                    {
                        Value = double.Parse(md.Groups[1].Value, CI),
                        VarName = md.Groups[2].Value,
                        NodeId = int.Parse(md.Groups[3].Value, CI),
                        X = double.Parse(md.Groups[4].Value, CI),
                        Y = double.Parse(md.Groups[5].Value, CI)
                    });
                    continue;
                }
                else
                {
                    curDbg = null;
                }
            }

            var mn = reNorm.Match(line);
            if (mn.Success)
            {
                cur.Norms.Add(mn.Groups[2].Value.Trim());
                continue;
            }
            if (reConv.IsMatch(line))
            {
                cur.Converged = true;
                continue;
            }
            var mf = reFail.Match(line);
            if (mf.Success)
            {
                cur.Failed = true;
                cur.FailReason = mf.Groups[1].Value;
                cur.FailIters = int.Parse(mf.Groups[2].Value, CI);
                continue;
            }
        }
        return steps;
    }

    private static List<Dictionary<string, double>> ParseMiniCsv(string path, out string[] headers)
    {
        var lines = File.ReadAllLines(path).Where(l => !string.IsNullOrWhiteSpace(l)).ToArray();
        headers = lines[0].Split(',');
        var rows = new List<Dictionary<string, double>>();
        for (int r = 1; r < lines.Length; r++)
        {
            var parts = lines[r].Split(',');
            var dict = new Dictionary<string, double>(StringComparer.Ordinal);
            for (int c = 0; c < headers.Length; c++)
                dict[headers[c]] = double.Parse(parts[c], CI);
            rows.Add(dict);
        }
        return rows;
    }

    private static List<NodalRec> ParseNodalCsv(string path, int step, double tick, double mm, string pair)
    {
        var lines = File.ReadAllLines(path).Where(l => !string.IsNullOrWhiteSpace(l)).ToArray();
        var hdr = lines[0].Split(',');
        int iFn = Array.IndexOf(hdr, "fn_" + pair);
        int iFy = Array.IndexOf(hdr, "fy_" + pair);
        int iId = Array.IndexOf(hdr, "id");
        int iMs = Array.IndexOf(hdr, "ms_" + pair);
        int iPen = Array.IndexOf(hdr, "pen_" + pair);
        int iX = Array.IndexOf(hdr, "x");
        int iY = Array.IndexOf(hdr, "y");
        string grp = GroupOf(pair);

        var list = new List<NodalRec>();
        for (int r = 1; r < lines.Length; r++)
        {
            var p = lines[r].Split(',');
            list.Add(new NodalRec
            {
                Step = step,
                Tick = tick,
                Mm = mm,
                Pair = pair,
                Group = grp,
                NodeId = (int)Math.Round(double.Parse(p[iId], CI)),
                Fn = double.Parse(p[iFn], CI),
                Fy = double.Parse(p[iFy], CI),
                Ms = double.Parse(p[iMs], CI),
                PenM = double.Parse(p[iPen], CI),
                X = double.Parse(p[iX], CI),
                Y = double.Parse(p[iY], CI)
            });
        }
        return list;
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
            Console.Error.WriteLine("Usage: verify_moose_lid4x_split4500.exe <blind_zip_dir> <out_tables_dir>");
            return 2;
        }
        string blindDir = args[0];
        string outDir = args[1];
        Directory.CreateDirectory(outDir);

        string baseDir = Path.Combine(blindDir, "baseline");
        string candDir = Path.Combine(blindDir, "candidate");

        // ===== TABLE 1: DECK, SCHEDULE & PREFIX COMPARISON =====
        var t1 = new StringBuilder();
        t1.AppendLine("# BLIND TABLE 1: DECK DIFF, SHARED SETTINGS, TIME SCHEDULE & PREFIX REPRODUCTION");
        t1.AppendLine("# Input: blind_inputs.zip only (pre-unblinding)");
        t1.AppendLine();

        string baseDeckText = File.ReadAllText(Path.Combine(baseDir, "mini.i"));
        string candDeckText = File.ReadAllText(Path.Combine(candDir, "mini.i"));
        string[] baseDeckLines = File.ReadAllLines(Path.Combine(baseDir, "mini.i"));
        string[] candDeckLines = File.ReadAllLines(Path.Combine(candDir, "mini.i"));

        t1.AppendLine("## 1.1 Input Deck Diff (baseline/mini.i vs candidate/mini.i)");
        t1.AppendLine(string.Format(CI, "baseline_lines={0}, candidate_lines={1}", baseDeckLines.Length, candDeckLines.Length));
        int diffLines = 0;
        int maxLines = Math.Max(baseDeckLines.Length, candDeckLines.Length);
        for (int i = 0; i < maxLines; i++)
        {
            string a = i < baseDeckLines.Length ? baseDeckLines[i] : "<EOF>";
            string b = i < candDeckLines.Length ? candDeckLines[i] : "<EOF>";
            if (a != b)
            {
                diffLines++;
                t1.AppendLine(string.Format(CI, "DIFF L{0}:", i + 1));
                t1.AppendLine("  BASE: " + a);
                t1.AppendLine("  CAND: " + b);
            }
        }
        t1.AppendLine(string.Format(CI, "total_changed_lines={0}", diffLines));

        // Executioner & Terminator check
        string baseExec = ExtractTopSection(baseDeckText, "Executioner");
        string candExec = ExtractTopSection(candDeckText, "Executioner");
        string baseUobjs = Regex.Match(baseDeckText, @"\[UserObjects\]\r?\n(.*?)\r?\n\[\]", RegexOptions.Singleline).Value;
        string candUobjs = Regex.Match(candDeckText, @"\[UserObjects\]\r?\n(.*?)\r?\n\[\]", RegexOptions.Singleline).Value;
        int baseGuards = Regex.Matches(baseUobjs, @"type\s*=\s*Terminator").Count;
        int candGuards = Regex.Matches(candUobjs, @"type\s*=\s*Terminator").Count;

        t1.AppendLine();
        t1.AppendLine("## 1.2 Shared Settings (Mesh, Solver, Physics, Contact, Tolerances, Guards)");
        string baseMeshSha = Sha256Hex(Path.Combine(baseDir, "mini.msh"));
        string candMeshSha = Sha256Hex(Path.Combine(candDir, "mini.msh"));
        string baseSolverSha = File.ReadAllText(Path.Combine(baseDir, "solver.sha256")).Trim();
        string candSolverSha = File.ReadAllText(Path.Combine(candDir, "solver.sha256")).Trim();
        string baseInputChk = File.ReadAllText(Path.Combine(baseDir, "input_check.txt")).Trim();
        string candInputChk = File.ReadAllText(Path.Combine(candDir, "input_check.txt")).Trim();
        var baseRun = ParseKv(Path.Combine(baseDir, "run.txt"));
        var candRun = ParseKv(Path.Combine(candDir, "run.txt"));

        t1.AppendLine(string.Format(CI, "mesh_sha256_equal={0} ({1})", baseMeshSha == candMeshSha, candMeshSha));
        t1.AppendLine(string.Format(CI, "mesh_bytes_equal={0} ({1} B)", BytesEqual(Path.Combine(baseDir, "mini.msh"), Path.Combine(candDir, "mini.msh")), new FileInfo(Path.Combine(candDir, "mini.msh")).Length));
        t1.AppendLine(string.Format(CI, "solver_sha256_equal={0} ({1})", baseSolverSha == candSolverSha, candSolverSha));
        t1.AppendLine(string.Format(CI, "input_check_base={0}, input_check_cand={1}", baseInputChk, candInputChk));
        t1.AppendLine(string.Format(CI, "nl_max_its: base={0}, cand={1}", MatchVal(baseExec, "nl_max_its"), MatchVal(candExec, "nl_max_its")));
        t1.AppendLine(string.Format(CI, "end_time: base={0}, cand={1}", MatchVal(baseExec, "end_time"), MatchVal(candExec, "end_time")));
        t1.AppendLine(string.Format(CI, "num_steps: base={0}, cand={1}", MatchVal(baseExec, "num_steps"), MatchVal(candExec, "num_steps")));
        t1.AppendLine(string.Format(CI, "nl_rel_tol: base={0}, cand={1}", MatchVal(baseExec, "nl_rel_tol"), MatchVal(candExec, "nl_rel_tol")));
        t1.AppendLine(string.Format(CI, "nl_abs_tol: base={0}, cand={1}", MatchVal(baseExec, "nl_abs_tol"), MatchVal(candExec, "nl_abs_tol")));
        t1.AppendLine(string.Format(CI, "line_search: base={0}, cand={1}", MatchVal(baseExec, "line_search"), MatchVal(candExec, "line_search")));
        t1.AppendLine(string.Format(CI, "abort_on_solve_fail: base={0}, cand={1}", MatchVal(baseExec, "abort_on_solve_fail"), MatchVal(candExec, "abort_on_solve_fail")));
        t1.AppendLine(string.Format(CI, "terminator_guards: base={0}, cand={1}, block_identical={2}", baseGuards, candGuards, baseUobjs == candUobjs));
        t1.AppendLine(string.Format(CI, "run_meta_base: CPU={0}, WALL_SECONDS={1}, SOLVER_INVOCATIONS={2}, RETRIES={3}, SOLVER_RC={4}, READER_RC={5}",
            baseRun["CPU"], baseRun["WALL_SECONDS"], baseRun["SOLVER_INVOCATIONS"], baseRun["RETRIES"], baseRun["SOLVER_RC"], baseRun["READER_RC"]));
        t1.AppendLine(string.Format(CI, "run_meta_cand: CPU={0}, WALL_SECONDS={1}, SOLVER_INVOCATIONS={2}, RETRIES={3}, SOLVER_RC={4}, READER_RC={5}",
            candRun["CPU"], candRun["WALL_SECONDS"], candRun["SOLVER_INVOCATIONS"], candRun["RETRIES"], candRun["SOLVER_RC"], candRun["READER_RC"]));

        var baseContacts = ParseContacts(baseDeckText);
        var candContacts = ParseContacts(candDeckText);
        bool allContactsIdentical = baseContacts.Count == candContacts.Count;
        int lid4e11 = 0, other1e11 = 0, penaltyForm = 0, normFalse = 0;
        for (int i = 0; i < candContacts.Count; i++)
        {
            var bc = baseContacts[i];
            var cc = candContacts[i];
            if (bc.Name != cc.Name || bc.Formulation != cc.Formulation || bc.Penalty != cc.Penalty ||
                bc.NormalizePenalty != cc.NormalizePenalty || bc.Model != cc.Model || bc.Friction != cc.Friction)
                allContactsIdentical = false;
            if (cc.Formulation == "penalty") penaltyForm++;
            if (cc.NormalizePenalty == "false") normFalse++;
            if (cc.Group == "lid" && cc.Penalty == "4e11") lid4e11++;
            if (cc.Group != "lid" && cc.Penalty == "1e11") other1e11++;
        }
        t1.AppendLine(string.Format(CI, "contacts_count: base={0}, cand={1}, all_22_identical={2}", baseContacts.Count, candContacts.Count, allContactsIdentical));
        t1.AppendLine(string.Format(CI, "contacts_audit: penalty_form={0}/22, normalize_penalty_false={1}/22, lid_4e11={2}/4, other_1e11={3}/18",
            penaltyForm, normFalse, lid4e11, other1e11));
        t1.AppendLine(string.Format(CI, "contact_model_set={0}, friction_set={1}",
            string.Join(",", candContacts.Select(c => c.Model).Distinct()),
            string.Join(",", candContacts.Select(c => c.Friction).Distinct())));

        // Time sequence & schedules
        var baseSeq = ParseTimeSequence(baseDeckText);
        var candSeq = ParseTimeSequence(candDeckText);
        int baseGuardTrips, candGuardTrips;
        var baseLogs = ParseSolverLog(Path.Combine(baseDir, "solver.log"), out baseGuardTrips);
        var candLogs = ParseSolverLog(Path.Combine(candDir, "solver.log"), out candGuardTrips);

        string[] baseHdr, candHdr;
        var baseCsv = ParseMiniCsv(Path.Combine(baseDir, "mini.csv"), out baseHdr);
        var candCsv = ParseMiniCsv(Path.Combine(candDir, "mini.csv"), out candHdr);

        t1.AppendLine();
        t1.AppendLine("## 1.3 Time Schedule, Auxiliary Positions, Attempted / Converged / Saved Counts");
        t1.AppendLine(string.Format(CI, "baseline_time_sequence_len={0} (intervals={1})", baseSeq.Count, baseSeq.Count - 1));
        t1.AppendLine(string.Format(CI, "candidate_time_sequence_len={0} (intervals={1})", candSeq.Count, candSeq.Count - 1));
        int commonPrefixTimes = 0;
        for (int i = 0; i < Math.Min(baseSeq.Count, candSeq.Count); i++)
        {
            if (Math.Abs(baseSeq[i] - candSeq[i]) == 0.0) commonPrefixTimes++;
            else break;
        }
        var baseMmList = baseSeq.Select(t => Math.Round(t * V_LID * 1000.0, 6)).ToList();
        var candMmList = candSeq.Select(t => Math.Round(t * V_LID * 1000.0, 6)).ToList();
        var candAuxMm = candMmList.Where(mm => Math.Abs(mm / 0.25 - Math.Round(mm / 0.25)) > 1e-6).ToList();
        var baseAuxMm = baseMmList.Where(mm => Math.Abs(mm / 0.25 - Math.Round(mm / 0.25)) > 1e-6).ToList();

        t1.AppendLine(string.Format(CI, "common_prefix_positions={0} (0.000 .. {1:F3} mm)", commonPrefixTimes, baseMmList[commonPrefixTimes - 1]));
        t1.AppendLine(string.Format(CI, "baseline_aux_positions={0} [{1}]", baseAuxMm.Count, string.Join(", ", baseAuxMm.Select(m => m.ToString("F3", CI) + " mm"))));
        t1.AppendLine(string.Format(CI, "candidate_aux_positions={0} [{1}]", candAuxMm.Count, string.Join(", ", candAuxMm.Select(m => m.ToString("F3", CI) + " mm"))));
        t1.AppendLine(string.Format(CI, "candidate_added_midpoint=Step 21, t={0:R} s, lid_drop={1:F3} mm (tick 17.5)", candSeq[21], candMmList[21]));
        t1.AppendLine(string.Format(CI, "shared_endpoint_target=t={0:R} s, lid_drop={1:F3} mm (tick 18; base Step 21, cand Step 22)", candSeq[22], candMmList[22]));

        int baseAttempted = baseLogs.Count(s => s.Step >= 1);
        int baseConverged = baseLogs.Count(s => s.Step >= 1 && s.Converged);
        int candAttempted = candLogs.Count(s => s.Step >= 1);
        int candConverged = candLogs.Count(s => s.Step >= 1 && s.Converged);
        t1.AppendLine(string.Format(CI, "baseline_steps: attempted={0}, converged={1}, saved_csv_rows={2} (incl step 0), saved_nodal_csvs={3}, guard_trips={4}",
            baseAttempted, baseConverged, baseCsv.Count, Directory.GetFiles(baseDir, "mini_nodes_*.csv").Length, baseGuardTrips));
        t1.AppendLine(string.Format(CI, "candidate_steps: attempted={0}, converged={1}, saved_csv_rows={2} (incl step 0), saved_nodal_csvs={3}, guard_trips={4}",
            candAttempted, candConverged, candCsv.Count, Directory.GetFiles(candDir, "mini_nodes_*.csv").Length, candGuardTrips));

        // Common prefix reconciliation
        double maxTimeDiff = 0.0, maxLidYDiff = 0.0, maxReactDiff = 0.0;
        int exactReactMatches = 0, totalCommonReacts = 0;
        for (int r = 0; r < baseCsv.Count; r++)
        {
            maxTimeDiff = Math.Max(maxTimeDiff, Math.Abs(baseCsv[r]["time"] - candCsv[r]["time"]));
            maxLidYDiff = Math.Max(maxLidYDiff, Math.Abs(baseCsv[r]["lid_y"] - candCsv[r]["lid_y"]));
            foreach (string pair in ExpectedPairs)
            {
                totalCommonReacts++;
                double d = Math.Abs(baseCsv[r][pair] - candCsv[r][pair]);
                if (d == 0.0) exactReactMatches++;
                if (d > maxReactDiff) maxReactDiff = d;
            }
        }
        int nodalByteEq = 0, nodalChecked = 0;
        for (int step = 0; step < baseCsv.Count; step++)
        {
            foreach (string pair in ExpectedPairs)
            {
                string fn = string.Format(CI, "mini_nodes_{0}_{1:D4}.csv", pair, step);
                nodalChecked++;
                if (BytesEqual(Path.Combine(baseDir, fn), Path.Combine(candDir, fn))) nodalByteEq++;
            }
        }
        int prefixNormTotal = 0, prefixNormExact = 0;
        for (int s = 1; s <= baseConverged; s++)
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
        t1.AppendLine("## 1.4 Common Prefix Reconciliation (Steps 0..20, 0.000 .. 4.250 mm)");
        t1.AppendLine(string.Format(CI, "common_rows={0}, max_time_diff={1:E6} s (tol 1e-14)", baseCsv.Count, maxTimeDiff));
        t1.AppendLine(string.Format(CI, "max_lid_y_diff={0:E6} m (tol 1e-12)", maxLidYDiff));
        t1.AppendLine(string.Format(CI, "common_reactions_exact_zero_diff={0}/{1}, max_reaction_diff={2:E6} N/m (tol 1e-7)", exactReactMatches, totalCommonReacts, maxReactDiff));
        t1.AppendLine(string.Format(CI, "common_nodal_csv_byte_identical={0}/{1}", nodalByteEq, nodalChecked));
        t1.AppendLine(string.Format(CI, "common_prefix_printed_norms_exact={0}/{1} (Steps 1..{2})", prefixNormExact, prefixNormTotal, baseConverged));

        string t1Path = Path.Combine(outDir, "blind_split4500_deck_prefix.txt");
        File.WriteAllText(t1Path, t1.ToString(), new UTF8Encoding(false));

        // ===== TABLE 2: PHYSICAL STATE (32-NODE SUMS, 5 GROUPS, NEGATIVE FN, PENETRATION) =====
        var t2 = new StringBuilder();
        t2.AppendLine("# BLIND TABLE 2: SAVED PHYSICAL STATE (CANDIDATE 0..4.375 mm vs MISSING 4.500 mm)");
        t2.AppendLine("# Input: blind_inputs.zip only (pre-unblinding)");
        t2.AppendLine();

        double maxNodeSumDiffAll = 0.0;
        string maxNodeSumDiffWhere = "";
        double maxNodeSumDiffStep21 = 0.0;
        string maxNodeSumDiffStep21Where = "";
        int negFnCount = 0;
        int penExceedCount = 0;
        int totalNodalRecords = 0;

        NodalRec globalMaxPen = null;
        NodalRec lidMaxPen = null;
        NodalRec step21MaxPen = null;
        NodalRec step21LidMaxPen = null;
        var groupMaxPen = new Dictionary<string, NodalRec>(StringComparer.Ordinal);
        var step20LidNodes = new Dictionary<string, List<NodalRec>>(StringComparer.Ordinal);
        var step21LidNodes = new Dictionary<string, List<NodalRec>>(StringComparer.Ordinal);

        t2.AppendLine("## 2.1 Step-by-Step Candidate Group Normal Sums (fn) and Signed Vertical Force Sums (fy) [N/m]");
        t2.AppendLine("step | tick | mm    | floor_fn | floor_fy | lid_fn | lid_fy | inside_fn | inside_fy | left_fn | right_fn | max_pen_um | max_sum_diff");

        for (int step = 0; step < candCsv.Count; step++)
        {
            double tSec = candCsv[step]["time"];
            double lidY = candCsv[step]["lid_y"];
            double mm = -lidY * 1000.0;
            double tick = Math.Round(tSec / DT_NOMINAL * 2.0) / 2.0;

            var grpFn = GroupOrder.ToDictionary(g => g, g => new List<double>(), StringComparer.Ordinal);
            var grpFy = GroupOrder.ToDictionary(g => g, g => new List<double>(), StringComparer.Ordinal);
            double stepMaxPenM = double.NegativeInfinity;
            double stepMaxSumDiff = 0.0;

            foreach (string pair in ExpectedPairs)
            {
                string fnPath = Path.Combine(candDir, string.Format(CI, "mini_nodes_{0}_{1:D4}.csv", pair, step));
                var recs = ParseNodalCsv(fnPath, step, tick, mm, pair);
                if (recs.Count != 32) throw new InvalidOperationException("Expected 32 ring nodes in " + fnPath);
                totalNodalRecords += recs.Count;

                if (step == 20 && (pair == "lid_1" || pair == "lid_3")) step20LidNodes[pair] = recs;
                if (step == 21 && (pair == "lid_1" || pair == "lid_3")) step21LidNodes[pair] = recs;

                double sumFn = KahanSum(recs.Select(x => x.Fn));
                double sumFy = KahanSum(recs.Select(x => x.Fy));
                double csvVal = candCsv[step][pair];
                double diff = Math.Abs(sumFn - csvVal);
                if (diff > stepMaxSumDiff) stepMaxSumDiff = diff;
                if (diff > maxNodeSumDiffAll) { maxNodeSumDiffAll = diff; maxNodeSumDiffWhere = string.Format(CI, "Step {0} {1}", step, pair); }
                if (step == 21 && diff > maxNodeSumDiffStep21) { maxNodeSumDiffStep21 = diff; maxNodeSumDiffStep21Where = pair; }

                string grp = GroupOf(pair);
                grpFn[grp].Add(sumFn);
                grpFy[grp].Add(sumFy);

                foreach (var rec in recs)
                {
                    if (rec.Fn < 0.0) negFnCount++;
                    if (rec.PenM > PEN_LIMIT_M) penExceedCount++;
                    if (rec.PenM > stepMaxPenM) stepMaxPenM = rec.PenM;
                    if (globalMaxPen == null || rec.PenM > globalMaxPen.PenM) globalMaxPen = rec;
                    if (grp == "lid" && (lidMaxPen == null || rec.PenM > lidMaxPen.PenM)) lidMaxPen = rec;
                    if (!groupMaxPen.ContainsKey(grp) || rec.PenM > groupMaxPen[grp].PenM) groupMaxPen[grp] = rec;
                    if (step == 21)
                    {
                        if (step21MaxPen == null || rec.PenM > step21MaxPen.PenM) step21MaxPen = rec;
                        if (grp == "lid" && (step21LidMaxPen == null || rec.PenM > step21LidMaxPen.PenM)) step21LidMaxPen = rec;
                    }
                }
            }

            t2.AppendLine(string.Format(CI,
                "{0,4} | {1,4:0.#} | {2,5:F3} | {3,10:F6} | {4,11:F6} | {5,12:F6} | {6,12:F6} | {7,12:F6} | {8,10:F6} | {9,10:F6} | {10,10:F6} | {11,9:F6} | {12:E3}",
                step, tick, mm,
                KahanSum(grpFn["floor"]), KahanSum(grpFy["floor"]),
                KahanSum(grpFn["lid"]), KahanSum(grpFy["lid"]),
                KahanSum(grpFn["inside"]), KahanSum(grpFy["inside"]),
                KahanSum(grpFn["left"]), KahanSum(grpFn["right"]),
                stepMaxPenM * 1e6, stepMaxSumDiff));
        }

        t2.AppendLine();
        t2.AppendLine("## 2.2 Added Converged Row (Step 21, 4.375 mm, tick 17.5) — 22-Pair Breakdown & 5-Group Summary");
        t2.AppendLine(string.Format(CI, "time={0:R} s, lid_y={1:R} m (drop={2:F6} mm)", candCsv[21]["time"], candCsv[21]["lid_y"], -candCsv[21]["lid_y"] * 1000.0));
        var s21GrpFn = GroupOrder.ToDictionary(g => g, g => 0.0, StringComparer.Ordinal);
        var s21GrpFy = GroupOrder.ToDictionary(g => g, g => 0.0, StringComparer.Ordinal);
        foreach (string pair in ExpectedPairs)
        {
            string fnPath = Path.Combine(candDir, string.Format(CI, "mini_nodes_{0}_0021.csv", pair));
            var recs = ParseNodalCsv(fnPath, 21, 17.5, 4.375, pair);
            double sFn = KahanSum(recs.Select(x => x.Fn));
            double sFy = KahanSum(recs.Select(x => x.Fy));
            double csvV = candCsv[21][pair];
            double maxP = recs.Max(x => x.PenM) * 1e6;
            int activeN = recs.Count(x => x.Fn > 0.0);
            s21GrpFn[GroupOf(pair)] += sFn;
            s21GrpFy[GroupOf(pair)] += sFy;
            if (csvV != 0.0 || sFn != 0.0)
            {
                t2.AppendLine(string.Format(CI, "  {0,-11}: csv={1,13:F6}, sum32_fn={2,13:F6}, diff={3:E3}, sum32_fy={4,13:F6}, active_nodes={5}, max_pen_um={6:F6}",
                    pair, csvV, sFn, Math.Abs(sFn - csvV), sFy, activeN, maxP));
            }
        }
        t2.AppendLine("Step 21 (4.375 mm) 5-group sums:");
        foreach (string g in GroupOrder)
            t2.AppendLine(string.Format(CI, "  group {0,-6}: sum_fn={1,13:F6} N/m, sum_fy={2,14:F6} N/m", g, s21GrpFn[g], s21GrpFy[g]));

        // Check Step 22 missing items explicitly
        int step22NodalFiles = Directory.GetFiles(candDir, "mini_nodes_*_0022.csv").Length;
        t2.AppendLine();
        t2.AppendLine("## 2.3 Saved Range Aggregates & Last Attempt (Step 22, 4.500 mm) Missing-Data Separation");
        t2.AppendLine(string.Format(CI, "candidate_saved_rows={0} (Steps 0..21, 0.000 .. 4.375 mm), total_nodal_records={1} (22*22*32)", candCsv.Count, totalNodalRecords));
        t2.AppendLine(string.Format(CI, "max_32node_sum_diff_all={0:E6} N/m ({1})", maxNodeSumDiffAll, maxNodeSumDiffWhere));
        t2.AppendLine(string.Format(CI, "max_32node_sum_diff_step21={0:E6} N/m ({1})", maxNodeSumDiffStep21, maxNodeSumDiffStep21Where));
        t2.AppendLine(string.Format(CI, "negative_normal_force_records={0}/{1}", negFnCount, totalNodalRecords));
        t2.AppendLine(string.Format(CI, "penetration_exceed_0.100um_records={0}/{1}", penExceedCount, totalNodalRecords));
        t2.AppendLine(string.Format(CI, "global_max_pen: {0:F6} um ({1:F4}x limit) at Step {2} ({3:F3} mm) {4}:node {5}",
            globalMaxPen.PenM * 1e6, globalMaxPen.PenM / PEN_LIMIT_M, globalMaxPen.Step, globalMaxPen.Mm, globalMaxPen.Pair, globalMaxPen.NodeId));
        t2.AppendLine(string.Format(CI, "lid_max_pen_all: {0:F6} um ({1:F4}x limit) at Step {2} ({3:F3} mm) {4}:node {5}",
            lidMaxPen.PenM * 1e6, lidMaxPen.PenM / PEN_LIMIT_M, lidMaxPen.Step, lidMaxPen.Mm, lidMaxPen.Pair, lidMaxPen.NodeId));
        t2.AppendLine(string.Format(CI, "step21_max_pen_all: {0:F6} um ({1:F4}x limit) at {2}:node {3}",
            step21MaxPen.PenM * 1e6, step21MaxPen.PenM / PEN_LIMIT_M, step21MaxPen.Pair, step21MaxPen.NodeId));
        t2.AppendLine(string.Format(CI, "step21_lid_max_pen: {0:F6} um ({1:F4}x limit) at {2}:node {3}",
            step21LidMaxPen.PenM * 1e6, step21LidMaxPen.PenM / PEN_LIMIT_M, step21LidMaxPen.Pair, step21LidMaxPen.NodeId));
        foreach (string g in GroupOrder)
        {
            var r = groupMaxPen[g];
            t2.AppendLine(string.Format(CI, "  group_max_pen {0,-6}: {1:F6} um at Step {2} ({3:F3} mm) {4}:node {5}",
                g, r.PenM * 1e6, r.Step, r.Mm, r.Pair, r.NodeId));
        }
        t2.AppendLine(string.Format(CI, "candidate_step22_4500mm_saved_csv_row={0}, saved_nodal_csv_files={1}/22 -> REACTIONS_AND_PENETRATION_MISSING",
            candCsv.Count > 22 ? "YES" : "NO", step22NodalFiles));

        string t2Path = Path.Combine(outDir, "blind_split4500_physical_state.txt");
        File.WriteAllText(t2Path, t2.ToString(), new UTF8Encoding(false));

        // ===== TABLE 3: ENDPOINT FAILURES, PLATEAU, TOP-4 SHARE, PRIOR LID CONTACT & DISPOSITION =====
        var t3 = new StringBuilder();
        t3.AppendLine("# BLIND TABLE 3: ENDPOINT ATTEMPTS, CANDIDATE PLATEAU/TOP-4 DIAGNOSTIC & REGISTERED DISPOSITION");
        t3.AppendLine("# NOTE: Non-converged Step 21 (baseline) / Step 22 (candidate) diagnostics are strictly separate from physical reactions.");
        t3.AppendLine();

        var baseEnd = baseLogs.Last();
        var candMid = candLogs.First(s => s.Step == 21);
        var candEnd = candLogs.Last();

        t3.AppendLine("## 3.1 Baseline Endpoint Attempt (Step 21, 4.500 mm)");
        t3.AppendLine(string.Format(CI, "step={0}, time={1:R}, dt={2:R}, converged={3}, failed={4}, reason={5}, fail_iters={6}, printed_norms={7}",
            baseEnd.Step, baseEnd.Time, baseEnd.Dt ?? 0.0, baseEnd.Converged, baseEnd.Failed, baseEnd.FailReason, baseEnd.FailIters, baseEnd.Norms.Count));
        t3.AppendLine(string.Format(CI, "norm_iter0={0}, norm_iter30={1}, norm_iter60={2}",
            baseEnd.Norms[0], baseEnd.Norms[30], baseEnd.Norms[baseEnd.Norms.Count - 1]));
        int baseStep21Nodal = Directory.GetFiles(baseDir, "mini_nodes_*_0021.csv").Length;
        t3.AppendLine(string.Format(CI, "baseline_step21_csv_row={0}, nodal_csv_files={1}/22", baseCsv.Count > 21 ? "YES" : "NO", baseStep21Nodal));

        t3.AppendLine();
        t3.AppendLine("## 3.2 Candidate Added Midpoint (Step 21, 4.375 mm) — Converged");
        t3.AppendLine(string.Format(CI, "step={0}, time={1:R}, dt={2:R}, converged={3}, nonlinear_iters={4}, norms=[{5}]",
            candMid.Step, candMid.Time, candMid.Dt ?? 0.0, candMid.Converged, candMid.Norms.Count - 1, string.Join(", ", candMid.Norms)));

        t3.AppendLine();
        t3.AppendLine("## 3.3 Candidate Endpoint Attempt (Step 22, 4.500 mm) — Non-Converged Diagnostic");
        t3.AppendLine(string.Format(CI, "step={0}, time={1:R}, dt={2:R}, converged={3}, failed={4}, reason={5}, fail_iters={6}, printed_norms={7}",
            candEnd.Step, candEnd.Time, candEnd.Dt ?? 0.0, candEnd.Converged, candEnd.Failed, candEnd.FailReason, candEnd.FailIters, candEnd.Norms.Count));
        t3.AppendLine("Printed nonlinear |R| sequence (iter 0 .. 21):");
        for (int k = 0; k < candEnd.Norms.Count; k++)
            t3.AppendLine(string.Format(CI, "  iter {0,2}: |R| = {1}", k, candEnd.Norms[k]));

        // Find exact identical printed norm plateau range ending at last iter
        string lastNormStr = candEnd.Norms[candEnd.Norms.Count - 1];
        int plateauStart = candEnd.Norms.Count - 1;
        while (plateauStart > 0 && candEnd.Norms[plateauStart - 1] == lastNormStr) plateauStart--;
        int plateauEnd = candEnd.Norms.Count - 1;
        t3.AppendLine(string.Format(CI, "identical_printed_norm_plateau: iter {0}..{1} ({2} consecutive printed norms, value={3})",
            plateauStart, plateauEnd, plateauEnd - plateauStart + 1, lastNormStr));

        // Terminal max-8 residuals and top-4 share of |R|^2
        double lastNormVal = double.Parse(lastNormStr, CI);
        double lastNormSq = lastNormVal * lastNormVal;
        var lastDbg = candEnd.DbgBlocks.Last();
        double top4Sq = 0.0, top8Sq = 0.0;
        t3.AppendLine();
        t3.AppendLine(string.Format(CI, "Terminal [DBG] Max {0} residuals (preceding iter {1}, |R|={2}, |R|^2={3:E9}):",
            lastDbg.Count, plateauEnd, lastNormStr, lastNormSq));
        for (int i = 0; i < lastDbg.Count; i++)
        {
            var d = lastDbg[i];
            double sq = d.Value * d.Value;
            top8Sq += sq;
            if (i < 4) top4Sq += sq;
            t3.AppendLine(string.Format(CI, "  rank {0}: node {1,3} {2,-6} = {3,18:F11} (sq_share={4:F6}%, x={5:F9}, y={6:F9})",
                i + 1, d.NodeId, d.VarName, d.Value, 100.0 * sq / lastNormSq, d.X, d.Y));
        }
        t3.AppendLine(string.Format(CI, "top4_sum_sq={0:F6}, total_R_sq={1:F6}, top4_share={2:F6}% (ratio={3:F8})",
            top4Sq, lastNormSq, 100.0 * top4Sq / lastNormSq, top4Sq / lastNormSq));
        t3.AppendLine(string.Format(CI, "top8_sum_sq={0:F6}, top8_share={1:F6}% (ratio={2:F8})",
            top8Sq, 100.0 * top8Sq / lastNormSq, top8Sq / lastNormSq));

        // Check subtle drift across plateau [DBG] blocks (iter 8..21)
        if (candEnd.DbgBlocks.Count >= 21)
        {
            var dbg8 = candEnd.DbgBlocks[7];  // precedes iter 8
            var dbg21 = candEnd.DbgBlocks.Last(); // precedes iter 21
            t3.AppendLine(string.Format(CI, "plateau_dbg_drift_node249: block_before_iter8={0:F11} -> block_before_iter21={1:F11} (delta={2:E6})",
                dbg8[0].Value, dbg21[0].Value, dbg21[0].Value - dbg8[0].Value));
        }

        // Prior converged step (Step 21 = 4.375 mm) and Step 20 (4.250 mm) lid contact state of top-4 nodes + crowns
        t3.AppendLine();
        t3.AppendLine("## 3.4 Prior Converged Lid Contact State of Top-4 Residual Nodes (and Adjacent Crowns)");
        int[] checkNodes = new int[] { 249, 251, 253, 539, 541, 543 };
        t3.AppendLine("node | pair  | role     | Step20(4.250mm) ms, fn [N/m], pen [um]          | Step21(4.375mm) ms, fn [N/m], pen [um]");
        foreach (int nid in checkNodes)
        {
            string pair = nid < 300 ? "lid_1" : "lid_3";
            string role = (nid == 251 || nid == 541) ? "crown" : "top4_shd";
            var r20 = step20LidNodes[pair].First(x => x.NodeId == nid);
            var r21 = step21LidNodes[pair].First(x => x.NodeId == nid);
            t3.AppendLine(string.Format(CI,
                "{0,4} | {1,-5} | {2,-8} | ms={3:0}, fn={4,12:F6}, pen={5,11:F6} | ms={6:0}, fn={7,12:F6}, pen={8,11:F6}",
                nid, pair, role,
                r20.Ms, r20.Fn, r20.PenM * 1e6,
                r21.Ms, r21.Fn, r21.PenM * 1e6));
        }
        int top4ActiveAt4250 = new[] { 249, 253, 539, 543 }.Count(nid =>
            step20LidNodes[nid < 300 ? "lid_1" : "lid_3"].First(x => x.NodeId == nid).Fn > 0.0);
        int top4ActiveAt4375 = new[] { 249, 253, 539, 543 }.Count(nid =>
            step21LidNodes[nid < 300 ? "lid_1" : "lid_3"].First(x => x.NodeId == nid).Fn > 0.0);
        t3.AppendLine(string.Format(CI, "top4_nodes_in_lid_contact: at_4.250mm={0}/4, at_4.375mm={1}/4 (all 4 newly entered lid contact at 4.375 mm)",
            top4ActiveAt4250, top4ActiveAt4375));

        t3.AppendLine();
        t3.AppendLine("## 3.5 Independent Pre-Registered Disposition (per scope/lid4x_split4500_registration.md)");
        bool prefixOk = (maxTimeDiff <= 1e-14) && (maxLidYDiff <= 1e-12) && (maxReactDiff <= 1e-7) && (nodalByteEq == nodalChecked);
        bool midOk = candMid.Converged && (candCsv.Count == 22) && (maxNodeSumDiffStep21 <= 1e-7);
        bool endOk = candEnd.Converged;
        string disposition = (!prefixOk) ? "PREFIX_MISMATCH"
            : (midOk && endOk) ? "ENDPOINT_CONVERGED"
            : (midOk && !endOk) ? "MIDPOINT_ONLY"
            : "FIRST_HALF_NOT_CONVERGED";
        t3.AppendLine(string.Format(CI, "prefix_21rows_reproduced={0}", prefixOk));
        t3.AppendLine(string.Format(CI, "midpoint_4.375mm_converged={0}", midOk));
        t3.AppendLine(string.Format(CI, "endpoint_4.500mm_converged={0}", endOk));
        t3.AppendLine(string.Format(CI, "registered_disposition={0}", disposition));
        t3.AppendLine("original_schedule_completed=17/32 (last original converged=4.250 mm; 4.375 mm is auxiliary midpoint)");
        t3.AppendLine(string.Format(CI, "penetration_limit_0.100um_over_saved_range_0_to_4.375mm={0} (max={1:F6} um)",
            penExceedCount == 0 ? "PASS" : "FAIL", globalMaxPen.PenM * 1e6));
        t3.AppendLine("disk49_status=HOLD");

        string t3Path = Path.Combine(outDir, "blind_split4500_endpoints_disposition.txt");
        File.WriteAllText(t3Path, t3.ToString(), new UTF8Encoding(false));

        Console.WriteLine("BLIND_VERIFIER_DONE");
        Console.WriteLine("DISPOSITION=" + disposition);
        Console.WriteLine("PREFIX_EXACT=" + exactReactMatches + "/" + totalCommonReacts);
        Console.WriteLine("NODAL_BYTE_EQ=" + nodalByteEq + "/" + nodalChecked);
        Console.WriteLine("STEP21_FLOOR=" + s21GrpFn["floor"].ToString("F6", CI) + " LID=" + s21GrpFn["lid"].ToString("F6", CI));
        Console.WriteLine("MAX_PEN_UM=" + (globalMaxPen.PenM * 1e6).ToString("F6", CI));
        Console.WriteLine("PLATEAU=" + plateauStart + ".." + plateauEnd + " VAL=" + lastNormStr);
        Console.WriteLine("TOP4_SHARE_PCT=" + (100.0 * top4Sq / lastNormSq).ToString("F6", CI));
        return 0;
    }
}
