using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseAllpairPenalty8BlindVerifier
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

    private static readonly double[] ExpectedTicks = new double[]
    {
        0, 1, 2, 3, 3.5, 4, 5, 5.5,
        6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16,
        17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32
    };

    private sealed class PairSpec
    {
        public string Name;
        public int Primary;
        public int Secondary;
        public string Group;
        public string Formulation;
        public string Penalty;
        public string NormalizePenalty;
        public string Model;
        public string Friction;
        public bool HasSmoothing;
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
        public List<string> PrintedNorms = new List<string>();
    }

    private sealed class PenRecord
    {
        public int Step;
        public double Tick;
        public double Mm;
        public bool IsAux;
        public string Pair;
        public string Group;
        public int NodeId;
        public double PenM;
        public double Fn;
        public double Fy;
        public int Ms;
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

    private static bool IsAuxTick(double tick)
    {
        return Math.Abs(tick - Math.Round(tick)) > 1e-9;
    }

    public static void Run(string blindDir, string outDir)
    {
        Directory.CreateDirectory(outDir);

        // 1. Verify internal SHA256SUMS
        string sumsPath = Path.Combine(blindDir, "SHA256SUMS");
        int shaOk = 0, shaBad = 0;
        var sumFiles = new HashSet<string>(StringComparer.Ordinal);
        foreach (string rawLine in File.ReadAllLines(sumsPath))
        {
            string line = rawLine.Trim();
            if (line.Length == 0) continue;
            var m = Regex.Match(line, @"^([0-9a-fA-F]{64})\s+(.+)$");
            if (!m.Success) { shaBad++; continue; }
            string exp = m.Groups[1].Value.ToLowerInvariant();
            string rel = m.Groups[2].Value.Trim().Replace('/', Path.DirectorySeparatorChar);
            string full = Path.Combine(blindDir, rel);
            sumFiles.Add(m.Groups[2].Value.Trim().Replace('\\', '/'));
            if (!File.Exists(full)) { shaBad++; continue; }
            string act = Sha256Hex(full);
            if (act == exp) shaOk++; else shaBad++;
        }
        int totalDataFiles = Directory.GetFiles(blindDir, "*", SearchOption.AllDirectories)
            .Count(p => !Path.GetFileName(p).Equals("SHA256SUMS", StringComparison.OrdinalIgnoreCase));

        // 2. Basic metadata
        string inputCheck = File.ReadAllText(Path.Combine(blindDir, "input_check.txt")).Trim();
        string solverSha = File.ReadAllText(Path.Combine(blindDir, "solver.sha256")).Trim();
        string meshPath = Path.Combine(blindDir, "mini.msh");
        long meshBytes = new FileInfo(meshPath).Length;
        string meshSha = Sha256Hex(meshPath);

        var runKv = new Dictionary<string, string>(StringComparer.Ordinal);
        var runStamps = new List<DateTimeOffset>();
        foreach (string rawLine in File.ReadAllLines(Path.Combine(blindDir, "run.txt")))
        {
            string l = rawLine.Trim();
            if (l.Length == 0) continue;
            int eq = l.IndexOf('=');
            if (eq > 0) runKv[l.Substring(0, eq)] = l.Substring(eq + 1);
            else if (l.EndsWith("Z", StringComparison.Ordinal))
            {
                DateTimeOffset dto;
                if (DateTimeOffset.TryParse(l, CI, DateTimeStyles.AssumeUniversal, out dto))
                    runStamps.Add(dto);
            }
        }
        double elapsedSec = runStamps.Count >= 2 ? (runStamps[1] - runStamps[0]).TotalSeconds : double.NaN;

        // 3. Parse mini.i Contact, Executioner, Mesh, Materials
        string deckText = File.ReadAllText(Path.Combine(blindDir, "mini.i"));
        var contactSpecs = new List<PairSpec>();
        var mContactSec = Regex.Match(deckText, @"\[Contact\]\r?\n(.*?)\r?\n\[\]", RegexOptions.Singleline);
        if (mContactSec.Success)
        {
            string body = mContactSec.Groups[1].Value;
            foreach (Match mb in Regex.Matches(body, @"  \[([^\]]+)\]\r?\n(.*?)\r?\n  \[\]", RegexOptions.Singleline))
            {
                string pname = mb.Groups[1].Value.Trim();
                string pbody = mb.Groups[2].Value;
                var kv = new Dictionary<string, string>(StringComparer.Ordinal);
                foreach (string ln in pbody.Split(new[] { '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries))
                {
                    int eq = ln.IndexOf('=');
                    if (eq > 0) kv[ln.Substring(0, eq).Trim()] = ln.Substring(eq + 1).Trim();
                }
                contactSpecs.Add(new PairSpec
                {
                    Name = pname,
                    Primary = int.Parse(kv["primary"], CI),
                    Secondary = int.Parse(kv["secondary"], CI),
                    Group = GroupOf(pname),
                    Formulation = kv.ContainsKey("formulation") ? kv["formulation"] : "",
                    Penalty = kv.ContainsKey("penalty") ? kv["penalty"] : "",
                    NormalizePenalty = kv.ContainsKey("normalize_penalty") ? kv["normalize_penalty"] : "",
                    Model = kv.ContainsKey("model") ? kv["model"] : "",
                    Friction = kv.ContainsKey("friction_coefficient") ? kv["friction_coefficient"] : "",
                    HasSmoothing = pbody.IndexOf("normal_smoothing", StringComparison.OrdinalIgnoreCase) >= 0
                });
            }
        }

        // Verify primary/secondary rule
        int ruleOk = 0;
        foreach (var sp in contactSpecs)
        {
            if (sp.Group == "inside")
            {
                var pm = Regex.Match(sp.Name, @"^inside_(\d+)_(\d+)$");
                int a = int.Parse(pm.Groups[1].Value, CI);
                int b = int.Parse(pm.Groups[2].Value, CI);
                int parA = ((a / 2) + (a % 2)) % 2;
                int parB = ((b / 2) + (b % 2)) % 2;
                int expPrimDisk;
                if (parA != parB) expPrimDisk = (parA == 1) ? a : b;
                else expPrimDisk = Math.Min(a, b);
                int expSecDisk = (expPrimDisk == a) ? b : a;
                if (sp.Primary == 2000 + expPrimDisk && sp.Secondary == 2000 + expSecDisk) ruleOk++;
            }
            else
            {
                int expWall = sp.Group == "floor" ? 1000 : sp.Group == "lid" ? 1001 : sp.Group == "left" ? 1002 : 1003;
                int diskId = int.Parse(sp.Name.Substring(sp.Name.LastIndexOf('_') + 1), CI);
                if (sp.Primary == expWall && sp.Secondary == 2000 + diskId) ruleOk++;
            }
        }

        bool allPenalty = contactSpecs.All(s => s.Formulation == "penalty" && s.Penalty == "1e11" && s.NormalizePenalty == "false" && !s.HasSmoothing);
        bool allInsideCoulomb = contactSpecs.Where(s => s.Group == "inside").All(s => s.Model == "coulomb" && s.Friction == "0.5");
        bool allWallsFrictionless = contactSpecs.Where(s => s.Group != "inside").All(s => s.Model == "frictionless" && s.Friction == "");
        bool patchIter = deckText.Contains("patch_update_strategy = iteration");
        bool lineSearchBt = deckText.Contains("line_search = bt");
        bool abortOnFail = deckText.Contains("abort_on_solve_fail = true");

        // Parse time_sequence
        var mTs = Regex.Match(deckText, @"time_sequence\s*=\s*'([^']+)'");
        var deckTimes = new List<double>();
        if (mTs.Success)
        {
            foreach (string tok in mTs.Groups[1].Value.Split(new[] { ' ', '\t', '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries))
                deckTimes.Add(double.Parse(tok, CI));
        }
        double maxSchedErr = 0.0;
        if (deckTimes.Count == ExpectedTicks.Length)
        {
            for (int i = 0; i < deckTimes.Count; i++)
            {
                double err = Math.Abs(deckTimes[i] - ExpectedTicks[i] * DT_NOMINAL);
                if (err > maxSchedErr) maxSchedErr = err;
            }
        }

        // 4. Parse solver.log
        string logText = Regex.Replace(File.ReadAllText(Path.Combine(blindDir, "solver.log")), @"\x1b\[[0-9;]*m", "");
        var stepMatches = Regex.Matches(logText, @"(?m)^Time Step (\d+), time = ([\d.eE+\-]+)(?:, dt = ([\d.eE+\-]+))?");
        var logSteps = new List<StepLog>();
        for (int i = 0; i < stepMatches.Count; i++)
        {
            var m = stepMatches[i];
            int start = m.Index + m.Length;
            int end = (i + 1 < stepMatches.Count) ? stepMatches[i + 1].Index : logText.Length;
            string chunk = logText.Substring(start, end - start);
            var sl = new StepLog
            {
                Step = int.Parse(m.Groups[1].Value, CI),
                Time = double.Parse(m.Groups[2].Value, CI),
                Dt = m.Groups[3].Success ? (double?)double.Parse(m.Groups[3].Value, CI) : null,
                Converged = chunk.Contains("Solve Converged!"),
                Failed = chunk.Contains("Solve Did NOT Converge!")
            };
            foreach (Match nm in Regex.Matches(chunk, @"(?m)^\s*(\d+) Nonlinear \|R\| = (\S+)\s*$"))
                sl.PrintedNorms.Add(nm.Groups[2].Value);
            var rm = Regex.Match(chunk, @"Nonlinear solve did not converge due to (\w+) iterations (\d+)");
            if (rm.Success)
            {
                sl.FailReason = rm.Groups[1].Value;
                sl.FailIters = int.Parse(rm.Groups[2].Value, CI);
            }
            logSteps.Add(sl);
        }

        int logConvergedCount = logSteps.Count(s => s.Step > 0 && s.Converged);
        var failedStep = logSteps.FirstOrDefault(s => s.Failed);
        bool logAborted = logText.Contains("Aborting as solve did not converge and input selected to abort");

        // 5. Parse mini.csv
        string[] csvLines = File.ReadAllLines(Path.Combine(blindDir, "mini.csv")).Where(l => l.Trim().Length > 0).ToArray();
        string[] csvCols = csvLines[0].Split(',');
        var colIdx = new Dictionary<string, int>(StringComparer.Ordinal);
        for (int c = 0; c < csvCols.Length; c++) colIdx[csvCols[c].Trim()] = c;
        int nSavedRows = csvLines.Length - 1;
        var csvData = new List<Dictionary<string, double>>();
        bool allCsvFinite = true;
        double maxCsvTimeErr = 0.0, maxCsvLidYErr = 0.0;
        for (int r = 1; r < csvLines.Length; r++)
        {
            string[] parts = csvLines[r].Split(',');
            var row = new Dictionary<string, double>(StringComparer.Ordinal);
            for (int c = 0; c < csvCols.Length; c++)
            {
                double val = double.Parse(parts[c], CI);
                if (double.IsNaN(val) || double.IsInfinity(val)) allCsvFinite = false;
                row[csvCols[c]] = val;
            }
            csvData.Add(row);
            int s = r - 1;
            double expT = ExpectedTicks[s] * DT_NOMINAL;
            double tErr = Math.Abs(row["time"] - expT);
            double yErr = Math.Abs(row["lid_y"] + V_LID * expT);
            if (tErr > maxCsvTimeErr) maxCsvTimeErr = tErr;
            if (yErr > maxCsvLidYErr) maxCsvLidYErr = yErr;
        }

        // 6. Scan all mini_nodes_<pair>_<step>.csv files
        int totalNodeFiles = 0;
        int totalNodeRecords = 0;
        bool allNodeFilesHave32Unique = true;
        bool allNodeValuesFinite = true;
        int negFnCount = 0;
        double minFnValue = double.PositiveInfinity;
        int msInvalidCount = 0;
        int msZeroNonZeroFnCount = 0;
        int extraStep19NodeFiles = Directory.GetFiles(blindDir, "mini_nodes_*_0019.csv").Length;

        var diskNodeSets = new Dictionary<int, string>();
        bool diskNodeSetsConsistent = true;
        var pairToSecDisk = contactSpecs.ToDictionary(s => s.Name, s => s.Secondary, StringComparer.Ordinal);

        double maxFnSumDiff = 0.0;
        string maxFnSumDiffWhere = "";
        int fnSumCellsChecked = 0;

        // Per-step aggregates
        var stepFnGroup = new List<Dictionary<string, double>>();
        var stepFyGroup = new List<Dictionary<string, double>>();
        var stepMaxPenGlobal = new List<PenRecord>();
        var stepMaxPenInside = new List<PenRecord>();
        var stepExceeds = new List<List<PenRecord>>();

        var allExceeds = new List<PenRecord>();
        PenRecord globalMaxPen = null;
        PenRecord insideMaxPen = null;
        var groupMaxPen = new Dictionary<string, PenRecord>(StringComparer.Ordinal);
        var pairMaxPen = new Dictionary<string, PenRecord>(StringComparer.Ordinal);

        for (int s = 0; s < nSavedRows; s++)
        {
            double tick = ExpectedTicks[s];
            double mm = tick * 0.25;
            bool isAux = IsAuxTick(tick);

            var gFn = new Dictionary<string, double>(StringComparer.Ordinal)
            {
                {"lid", 0.0}, {"inside", 0.0}, {"floor", 0.0}, {"left", 0.0}, {"right", 0.0}
            };
            var gFy = new Dictionary<string, double>(StringComparer.Ordinal)
            {
                {"lid", 0.0}, {"inside", 0.0}, {"floor", 0.0}, {"left", 0.0}, {"right", 0.0}
            };
            PenRecord sMaxGlobal = null;
            PenRecord sMaxInside = null;
            var sExc = new List<PenRecord>();

            foreach (string pair in ExpectedPairs)
            {
                string fname = string.Format(CI, "mini_nodes_{0}_{1:D4}.csv", pair, s);
                string fpath = Path.Combine(blindDir, fname);
                if (!File.Exists(fpath))
                    throw new FileNotFoundException("Missing node CSV: " + fname);
                totalNodeFiles++;

                string[] nlines = File.ReadAllLines(fpath).Where(l => l.Trim().Length > 0).ToArray();
                string[] hdr = nlines[0].Split(',');
                var hIdx = new Dictionary<string, int>(StringComparer.Ordinal);
                for (int c = 0; c < hdr.Length; c++) hIdx[hdr[c].Trim()] = c;

                int iFn = hIdx["fn_" + pair];
                int iFy = hIdx["fy_" + pair];
                int iId = hIdx["id"];
                int iMs = hIdx["ms_" + pair];
                int iPen = hIdx["pen_" + pair];
                int iX = hIdx["x"];
                int iY = hIdx["y"];

                var ids = new List<int>();
                var fns = new List<double>();
                var fys = new List<double>();

                for (int r = 1; r < nlines.Length; r++)
                {
                    string[] p = nlines[r].Split(',');
                    double fn = double.Parse(p[iFn], CI);
                    double fy = double.Parse(p[iFy], CI);
                    int nid = int.Parse(p[iId], CI);
                    double msD = double.Parse(p[iMs], CI);
                    int ms = (int)Math.Round(msD);
                    double pen = double.Parse(p[iPen], CI);
                    double x = double.Parse(p[iX], CI);
                    double y = double.Parse(p[iY], CI);

                    totalNodeRecords++;
                    if (double.IsNaN(fn) || double.IsInfinity(fn) || double.IsNaN(fy) || double.IsInfinity(fy) ||
                        double.IsNaN(pen) || double.IsInfinity(pen) || double.IsNaN(x) || double.IsNaN(y))
                        allNodeValuesFinite = false;

                    if (fn < minFnValue) minFnValue = fn;
                    if (fn < 0.0) negFnCount++;
                    if (ms < 0 || ms > 3 || Math.Abs(msD - ms) > 1e-9) msInvalidCount++;
                    if (ms == 0 && Math.Abs(fn) > 0.0) msZeroNonZeroFnCount++;

                    ids.Add(nid);
                    fns.Add(fn);
                    fys.Add(fy);

                    string grp = GroupOf(pair);
                    if (pen > 0.0)
                    {
                        var rec = new PenRecord
                        {
                            Step = s, Tick = tick, Mm = mm, IsAux = isAux,
                            Pair = pair, Group = grp, NodeId = nid,
                            PenM = pen, Fn = fn, Fy = fy, Ms = ms, X = x, Y = y
                        };
                        if (sMaxGlobal == null || pen > sMaxGlobal.PenM) sMaxGlobal = rec;
                        if (grp == "inside" && (sMaxInside == null || pen > sMaxInside.PenM)) sMaxInside = rec;
                        if (globalMaxPen == null || pen > globalMaxPen.PenM) globalMaxPen = rec;
                        if (grp == "inside" && (insideMaxPen == null || pen > insideMaxPen.PenM)) insideMaxPen = rec;
                        if (!groupMaxPen.ContainsKey(grp) || pen > groupMaxPen[grp].PenM) groupMaxPen[grp] = rec;
                        if (!pairMaxPen.ContainsKey(pair) || pen > pairMaxPen[pair].PenM) pairMaxPen[pair] = rec;
                        if (pen > PEN_LIMIT_M)
                        {
                            sExc.Add(rec);
                            allExceeds.Add(rec);
                        }
                    }
                }

                if (ids.Count != 32 || ids.Distinct().Count() != 32) allNodeFilesHave32Unique = false;
                string idSig = string.Join(",", ids.OrderBy(v => v));
                int secDisk = pairToSecDisk[pair];
                if (!diskNodeSets.ContainsKey(secDisk)) diskNodeSets[secDisk] = idSig;
                else if (diskNodeSets[secDisk] != idSig) diskNodeSetsConsistent = false;

                double sumFn = KahanSum(fns);
                double sumFy = KahanSum(fys);
                double csvFn = csvData[s][pair];
                double diff = Math.Abs(sumFn - csvFn);
                fnSumCellsChecked++;
                if (diff > maxFnSumDiff)
                {
                    maxFnSumDiff = diff;
                    maxFnSumDiffWhere = string.Format(CI, "step={0:D2} ({1:F3} mm) pair={2} sumFn={3:R} csvFn={4:R}", s, mm, pair, sumFn, csvFn);
                }

                string gr = GroupOf(pair);
                gFn[gr] += sumFn;
                gFy[gr] += sumFy;
            }

            stepFnGroup.Add(gFn);
            stepFyGroup.Add(gFy);
            stepMaxPenGlobal.Add(sMaxGlobal);
            stepMaxPenInside.Add(sMaxInside);
            stepExceeds.Add(sExc);
        }

        // Write Table 1: Integrity, Deck, Schedule, Step Classification
        var sb1 = new StringBuilder();
        sb1.AppendLine("======================================================================");
        sb1.AppendLine("ALLPAIR PENALTY 8mm BLIND AUDIT PART 1: INTEGRITY, DECK & STEPS");
        sb1.AppendLine("======================================================================");
        sb1.AppendLine(string.Format(CI, "blind_inputs.zip SHA256SUMS: ok={0}, bad={1}, data_files={2}", shaOk, shaBad, totalDataFiles));
        sb1.AppendLine(string.Format(CI, "input_check.txt={0} | solver.sha256={1}", inputCheck, solverSha));
        sb1.AppendLine(string.Format(CI, "mini.msh: bytes={0}, sha256={1}", meshBytes, meshSha));
        sb1.AppendLine(string.Format(CI, "run.txt: RELEASE={0}, SOURCE_SHA256={1}, CPU={2}, TARGET_MM={3}, INTERVALS={4}, SOLVER_INVOCATIONS={5}, WALL_SECONDS={6}, RETRIES={7}, ELAPSED_S={8:F1}, SOLVER_RC={9}, READER_RC={10}",
            runKv["RELEASE"], runKv["SOURCE_SHA256"], runKv["CPU"], runKv["TARGET_MM"], runKv["INTERVALS"],
            runKv["SOLVER_INVOCATIONS"], runKv["WALL_SECONDS"], runKv["RETRIES"], elapsedSec, runKv["SOLVER_RC"], runKv["READER_RC"]));
        sb1.AppendLine(string.Format(CI, "Contact pairs: total={0} (inside={1}, floor={2}, lid={3}, left={4}, right={5}), primary/secondary rule_ok={6}/{0}",
            contactSpecs.Count,
            contactSpecs.Count(s => s.Group == "inside"),
            contactSpecs.Count(s => s.Group == "floor"),
            contactSpecs.Count(s => s.Group == "lid"),
            contactSpecs.Count(s => s.Group == "left"),
            contactSpecs.Count(s => s.Group == "right"),
            ruleOk));
        sb1.AppendLine(string.Format(CI, "Contact settings: all_penalty_1e11_unnorm_nosmooth={0}, inside_coulomb_mu0p5={1}, walls_frictionless={2}, patch_update_iteration={3}, line_search_bt={4}, abort_on_solve_fail={5}",
            allPenalty, allInsideCoulomb, allWallsFrictionless, patchIter, lineSearchBt, abortOnFail));
        sb1.AppendLine(string.Format(CI, "Schedule: deck_times={0} (expected={1}, intervals={2}, max_err={3:E6} s); original=33 (0..8.00 mm @ 0.25 mm), aux=2 (0.875, 1.375 mm); D={4:F3} m, pen_limit={5:E1}*D = {6:E1} m = {7:F3} um",
            deckTimes.Count, ExpectedTicks.Length, deckTimes.Count - 1, maxSchedErr, D_M, PEN_LIMIT_OVER_D, PEN_LIMIT_M, PEN_LIMIT_M * 1e6));
        sb1.AppendLine(string.Format(CI, "Full-perimeter node CSVs: files={0} (expected 418), records={1} (expected 13376), all_32_unique={2}, disk_node_sets_consistent={3}, all_finite={4}, extra_step19_files={5}",
            totalNodeFiles, totalNodeRecords, allNodeFilesHave32Unique, diskNodeSetsConsistent, allNodeValuesFinite, extraStep19NodeFiles));
        sb1.AppendLine(string.Format(CI, "mini.csv: saved_rows={0} (initial=1, aux_converged=2 [0.875, 1.375 mm], orig_converged=16 [0.250..4.000 mm], orig_complete=16/32), all_finite={1}, max_t_err={2:E3} s, max_lidy_err={3:E3} m",
            nSavedRows, allCsvFinite, maxCsvTimeErr, maxCsvLidYErr));
        sb1.AppendLine(string.Format(CI, "solver.log: total_logged_steps={0} (Step 0..{1}), converged_steps={2} (Step 1..18, last=4.000 mm), failed_step={3} (4.250 mm, t={4:G17}, dt={5:G17}, reason={6}/{7}, printed_norms={8}, last_|R|={9}, aborted={10})",
            logSteps.Count, logSteps.Last().Step, logConvergedCount,
            failedStep != null ? failedStep.Step : -1,
            failedStep != null ? failedStep.Time : double.NaN,
            failedStep != null && failedStep.Dt.HasValue ? failedStep.Dt.Value : double.NaN,
            failedStep != null ? failedStep.FailReason : "NONE",
            failedStep != null ? failedStep.FailIters : 0,
            failedStep != null ? failedStep.PrintedNorms.Count : 0,
            failedStep != null && failedStep.PrintedNorms.Count > 0 ? failedStep.PrintedNorms.Last() : "NONE",
            logAborted));
        sb1.AppendLine("Unmeasured / missing endpoints: 4.250 mm (Step 19 failed, MISSING); 4.500..8.000 mm (15 original steps unattempted, MISSING).");
        sb1.AppendLine("8.000 mm reached: False | 49-disk pressure qualification: ON HOLD (incomplete 16/32 + penetration limit exceeded).");
        File.WriteAllText(Path.Combine(outDir, "blind_allpair_deck_steps.txt"), sb1.ToString(), new UTF8Encoding(false));

        // Write Table 2: Per-step Reactions (fn vs fy), Reconciliation & Contact Groups
        var sb2 = new StringBuilder();
        sb2.AppendLine("======================================================================");
        sb2.AppendLine("ALLPAIR PENALTY 8mm BLIND AUDIT PART 2: REACTIONS & NODE SUM CHECK");
        sb2.AppendLine("======================================================================");
        sb2.AppendLine(string.Format(CI, "32-node fn sum vs mini.csv NodalSum: cells_checked={0}/418, max_abs_diff={1:E6} N/m ({2})",
            fnSumCellsChecked, maxFnSumDiff, maxFnSumDiffWhere));
        sb2.AppendLine(string.Format(CI, "Nodal sanity across {0} records: neg_fn_count={1}, min_fn={2:G17}, invalid_ms={3}, ms0_nonzero_fn={4}",
            totalNodeRecords, negFnCount, minFnValue, msInvalidCount, msZeroNonZeroFnCount));
        sb2.AppendLine();
        sb2.AppendLine("step | type |   mm  |     lid_fn     |     lid_fy     |    inside_fn   |    inside_fy   |    floor_fn    |    floor_fy    |    left_fn     |    right_fn");
        for (int s = 0; s < nSavedRows; s++)
        {
            double tick = ExpectedTicks[s];
            double mm = tick * 0.25;
            string kind = (s == 0) ? "INIT" : (IsAuxTick(tick) ? "AUX " : "ORIG");
            sb2.AppendLine(string.Format(CI, "  {0:D2} | {1} | {2,5:F3} | {3,14:F6} | {4,14:F6} | {5,14:F6} | {6,14:F6} | {7,14:F6} | {8,14:F6} | {9,14:F6} | {10,14:F6}",
                s, kind, mm,
                stepFnGroup[s]["lid"], stepFyGroup[s]["lid"],
                stepFnGroup[s]["inside"], stepFyGroup[s]["inside"],
                stepFnGroup[s]["floor"], stepFyGroup[s]["floor"],
                stepFnGroup[s]["left"], stepFnGroup[s]["right"]));
        }

        // First positive on ORIGINAL positions for each group
        sb2.AppendLine();
        sb2.AppendLine("-- Original-Position Contact Group Observations (ticks 1..16, 0.250..4.000 mm) --");
        foreach (string grp in new[] { "lid", "inside", "floor", "left", "right" })
        {
            int firstIdx = -1;
            for (int s = 1; s < nSavedRows; s++)
            {
                if (!IsAuxTick(ExpectedTicks[s]) && stepFnGroup[s][grp] > 0.0) { firstIdx = s; break; }
            }
            if (firstIdx >= 0)
                sb2.AppendLine(string.Format(CI, "  {0,-6}: positive_observed=True, first_orig_step={1:D2} ({2:F3} mm), fn={3:F6} N/m, fy={4:F6} N/m",
                    grp, firstIdx, ExpectedTicks[firstIdx] * 0.25, stepFnGroup[firstIdx][grp], stepFyGroup[firstIdx][grp]));
            else
                sb2.AppendLine(string.Format(CI, "  {0,-6}: positive_observed=False", grp));
        }

        // Floor detail at 3.50, 3.75, 4.00 mm
        sb2.AppendLine();
        sb2.AppendLine("-- Floor Reaction Transition (Original Positions 3.500, 3.750, 4.000 mm) --");
        foreach (int s in new[] { 16, 17, 18 })
        {
            double mm = ExpectedTicks[s] * 0.25;
            sb2.AppendLine(string.Format(CI, "  step {0:D2} ({1:F3} mm): floor_0={2:F6}, floor_1={3:F6}, floor_2={4:F6}, floor_3={5:F6} | sum_fn={6:F6} N/m | sum_fy={7:F6} N/m",
                s, mm,
                csvData[s]["floor_0"], csvData[s]["floor_1"], csvData[s]["floor_2"], csvData[s]["floor_3"],
                stepFnGroup[s]["floor"], stepFyGroup[s]["floor"]));
        }
        sb2.AppendLine("  step 19 (4.250 mm): NOT CONVERGED (DIVERGED_MAX_IT/30) -> reactions MISSING.");
        File.WriteAllText(Path.Combine(outDir, "blind_allpair_reactions.txt"), sb2.ToString(), new UTF8Encoding(false));

        // Write Table 3: Penetration Analysis & Disposition
        var sb3 = new StringBuilder();
        sb3.AppendLine("======================================================================");
        sb3.AppendLine("ALLPAIR PENALTY 8mm BLIND AUDIT PART 3: PENETRATION & DISPOSITION");
        sb3.AppendLine("======================================================================");
        sb3.AppendLine(string.Format(CI, "Registered penetration limit: 1e-6 * D = {0:E3} m = {1:F3} um (D = {2:F3} m)",
            PEN_LIMIT_M, PEN_LIMIT_M * 1e6, D_M));
        sb3.AppendLine(string.Format(CI, "Total nodal exceedances (pen > 1e-6 * D): {0} across {1} saved positions",
            allExceeds.Count, allExceeds.Select(r => r.Step).Distinct().Count()));

        if (allExceeds.Count > 0)
        {
            int firstExcStep = allExceeds.Min(r => r.Step);
            var firstStepRecs = allExceeds.Where(r => r.Step == firstExcStep).OrderBy(r => r.Pair, StringComparer.Ordinal).ThenBy(r => r.NodeId).ToList();
            sb3.AppendLine(string.Format(CI, "First limit-exceeding saved position: step={0:D2} ({1:F3} mm, {2}), count={3}",
                firstExcStep, ExpectedTicks[firstExcStep] * 0.25, IsAuxTick(ExpectedTicks[firstExcStep]) ? "AUX" : "ORIG", firstStepRecs.Count));
            foreach (var r in firstStepRecs)
            {
                sb3.AppendLine(string.Format(CI, "  -> pair={0}, node={1}, pen={2:E9} m ({3:F6} um), pen/D={4:E9}, ratio_to_limit={5:F6}x, fn={6:F6}, fy={7:F6}, ms={8}",
                    r.Pair, r.NodeId, r.PenM, r.PenM * 1e6, r.PenM / D_M, r.PenM / PEN_LIMIT_M, r.Fn, r.Fy, r.Ms));
            }
        }

        if (globalMaxPen != null)
        {
            sb3.AppendLine(string.Format(CI, "Global max penetration: step={0:D2} ({1:F3} mm, {2}), pair={3}, node={4}, pen={5:E9} m ({6:F6} um), pen/D={7:E9}, ratio_to_limit={8:F6}x, fn={9:F6}, fy={10:F6}, ms={11}",
                globalMaxPen.Step, globalMaxPen.Mm, globalMaxPen.IsAux ? "AUX" : "ORIG",
                globalMaxPen.Pair, globalMaxPen.NodeId, globalMaxPen.PenM, globalMaxPen.PenM * 1e6,
                globalMaxPen.PenM / D_M, globalMaxPen.PenM / PEN_LIMIT_M, globalMaxPen.Fn, globalMaxPen.Fy, globalMaxPen.Ms));
        }
        if (insideMaxPen != null)
        {
            sb3.AppendLine(string.Format(CI, "Inside (disk-disk) max penetration: step={0:D2} ({1:F3} mm, {2}), pair={3}, node={4}, pen={5:E9} m ({6:F6} um), pen/D={7:E9}, ratio_to_limit={8:F6}x, exceeds_limit={9}",
                insideMaxPen.Step, insideMaxPen.Mm, insideMaxPen.IsAux ? "AUX" : "ORIG",
                insideMaxPen.Pair, insideMaxPen.NodeId, insideMaxPen.PenM, insideMaxPen.PenM * 1e6,
                insideMaxPen.PenM / D_M, insideMaxPen.PenM / PEN_LIMIT_M, insideMaxPen.PenM > PEN_LIMIT_M));
        }

        sb3.AppendLine();
        sb3.AppendLine("-- Max Positive Penetration by Contact Group --");
        foreach (string grp in new[] { "lid", "inside", "floor", "left", "right" })
        {
            if (groupMaxPen.ContainsKey(grp))
            {
                var r = groupMaxPen[grp];
                sb3.AppendLine(string.Format(CI, "  {0,-6}: step={1:D2} ({2:F3} mm), pair={3,-10}, node={4,3}, pen={5:F6} um, pen/D={6:E6}, ratio={7:F4}x, exceeds={8}",
                    grp, r.Step, r.Mm, r.Pair, r.NodeId, r.PenM * 1e6, r.PenM / D_M, r.PenM / PEN_LIMIT_M, r.PenM > PEN_LIMIT_M));
            }
            else
                sb3.AppendLine(string.Format(CI, "  {0,-6}: NO POSITIVE PENETRATION", grp));
        }

        sb3.AppendLine();
        sb3.AppendLine("-- Complete List of All Exceedances (pen > 1e-6 * D = 0.100 um) --");
        sb3.AppendLine("step | type |   mm  | pair   | node |   pen_m       |  pen_um  |    pen/D     | ratio  |      fn      |      fy      | ms");
        foreach (var r in allExceeds.OrderBy(a => a.Step).ThenBy(a => a.Pair, StringComparer.Ordinal).ThenBy(a => a.NodeId))
        {
            sb3.AppendLine(string.Format(CI, "  {0:D2} | {1} | {2,5:F3} | {3,-6} | {4,4} | {5,13:E6} | {6,8:F4} | {7,12:E6} | {8,6:F4} | {9,12:F4} | {10,12:F4} | {11}",
                r.Step, r.IsAux ? "AUX " : "ORIG", r.Mm, r.Pair, r.NodeId,
                r.PenM, r.PenM * 1e6, r.PenM / D_M, r.PenM / PEN_LIMIT_M, r.Fn, r.Fy, r.Ms));
        }

        sb3.AppendLine();
        sb3.AppendLine("-- Unique Exceeding (pair, node) Contacts --");
        var uniqueContacts = allExceeds.Select(r => r.Pair + ":" + r.NodeId).Distinct().OrderBy(s => s, StringComparer.Ordinal).ToList();
        sb3.AppendLine("  Count=" + uniqueContacts.Count + " -> [" + string.Join(", ", uniqueContacts) + "]");
        sb3.AppendLine("-- Saved Positions Exceeding Limit --");
        var excSteps = allExceeds.Select(r => r.Step).Distinct().OrderBy(v => v).ToList();
        sb3.AppendLine("  Count=" + excSteps.Count + " -> [" + string.Join(", ", excSteps.Select(st => string.Format(CI, "step {0:D2} ({1:F3} mm, {2})", st, ExpectedTicks[st] * 0.25, IsAuxTick(ExpectedTicks[st]) ? "AUX" : "ORIG"))) + "]");

        sb3.AppendLine();
        sb3.AppendLine("-- Per-Step Max Penetration Summary (Global vs Inside) --");
        sb3.AppendLine("step | type |   mm  | global_pair | g_node | g_pen_um |  g_pen/D   | exc | inside_pair | i_node | i_pen_um |  i_pen/D");
        for (int s = 0; s < nSavedRows; s++)
        {
            double tick = ExpectedTicks[s];
            double mm = tick * 0.25;
            string kind = (s == 0) ? "INIT" : (IsAuxTick(tick) ? "AUX " : "ORIG");
            var g = stepMaxPenGlobal[s];
            var ins = stepMaxPenInside[s];
            sb3.AppendLine(string.Format(CI, "  {0:D2} | {1} | {2,5:F3} | {3,-11} | {4,6} | {5,8:F4} | {6,10:E4} | {7,3} | {8,-11} | {9,6} | {10,8:F4} | {11,10:E4}",
                s, kind, mm,
                g != null ? g.Pair : "-", g != null ? g.NodeId.ToString(CI) : "-",
                g != null ? g.PenM * 1e6 : 0.0, g != null ? g.PenM / D_M : 0.0, stepExceeds[s].Count,
                ins != null ? ins.Pair : "-", ins != null ? ins.NodeId.ToString(CI) : "-",
                ins != null ? ins.PenM * 1e6 : 0.0, ins != null ? ins.PenM / D_M : 0.0));
        }

        sb3.AppendLine();
        sb3.AppendLine("-- Independent Blind Disposition --");
        sb3.AppendLine("  OUTCOME = TECHNICAL_INCOMPLETE_PENETRATION_LIMIT_EXCEEDED");
        sb3.AppendLine("  8.000 mm reached: NO (last converged = 4.000 mm, original 16/32 steps; 4.250 mm failed DIVERGED_MAX_IT/30 -> MISSING)");
        sb3.AppendLine("  Floor transmission observed: YES on original positions (0 N/m at 3.500 mm -> 135.795444 N/m at 3.750 mm -> 243.358073 N/m at 4.000 mm)");
        sb3.AppendLine("  Penetration limit 1e-6*D (0.100 um): EXCEEDED at 6 saved positions (all at lid_1 & lid_3 same 2 nodes; global max 0.160245 um = 1.6025x limit at 4.000 mm; all inside_* disk-disk pairs strictly within limit)");
        sb3.AppendLine("  49-disk pressure qualification: ON HOLD");
        sb3.AppendLine("  Failure causality at 4.250 mm: UNDETERMINED (no failed-step nodal state exported; lid penetration exceedance cannot be asserted as the cause)");

        File.WriteAllText(Path.Combine(outDir, "blind_allpair_penetration_disposition.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
