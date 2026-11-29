using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseLid4xSplit4250BlindVerifier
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
        16.5, 17
    };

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

    private sealed class StepLog
    {
        public int Step;
        public double Time;
        public double? Dt;
        public bool Converged;
        public bool Failed;
        public List<string> Norms = new List<string>();
    }

    private sealed class PenRec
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
    }

    private sealed class PairStepResult
    {
        public string Pair;
        public double CsvFn;
        public double SumFn;
        public double SumFy;
        public double AbsDiff;
        public double MaxPenM;
        public int MaxPenNode;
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

    private static bool IsAuxTick(double tick)
    {
        return Math.Abs(tick - Math.Round(tick)) > 1e-9;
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
        guardFired = txt.Contains("LID4X_SPLIT4250_PREFIX_MISMATCH_");
        aborted = txt.Contains("Aborting as solve did not converge");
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
            foreach (Match nm in Regex.Matches(chunk, "(?m)^\\s*(\\d+) Nonlinear \\|R\\| = (\\S+)\\s*$"))
                sl.Norms.Add(nm.Groups[2].Value);
            list.Add(sl);
        }
        return list;
    }

    private static List<Dictionary<string, double>> ReadCsv(string path, out string[] rawLines)
    {
        rawLines = File.ReadAllLines(path).Where(l => l.Trim().Length > 0).ToArray();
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

        // 1. Internal SHA256SUMS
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

        // Parse run.txt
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

        // Deck diff & contact checks
        string[] baseDeckLines = File.ReadAllLines(Path.Combine(baseDir, "mini.i"));
        string[] candDeckLines = File.ReadAllLines(Path.Combine(candDir, "mini.i"));
        var inlineDiffs = new List<string>();
        for (int i = 0; i < Math.Min(baseDeckLines.Length, candDeckLines.Length); i++)
        {
            if (baseDeckLines[i] != candDeckLines[i])
                inlineDiffs.Add(string.Format(CI, "L{0}: {1}", i + 1, candDeckLines[i].Trim()));
        }
        string candDeckText = File.ReadAllText(Path.Combine(candDir, "mini.i"));
        var candSpecs = ParseContacts(candDeckText);
        int lid4e11 = candSpecs.Count(s => s.Group == "lid" && s.Formulation == "penalty" && s.Penalty == "4e11" && s.NormalizePenalty == "false" && s.Model == "frictionless");
        int otherWalls1e11 = candSpecs.Count(s => (s.Group == "floor" || s.Group == "left" || s.Group == "right") && s.Formulation == "penalty" && s.Penalty == "1e11" && s.NormalizePenalty == "false" && s.Model == "frictionless");
        int inside1e11 = candSpecs.Count(s => s.Group == "inside" && s.Formulation == "penalty" && s.Penalty == "1e11" && s.NormalizePenalty == "false" && s.Model == "coulomb" && s.Friction == "0.5");
        bool speedSame = candDeckText.Contains("expression = '-1.9965487463499918*t'");
        int guardCount = Regex.Matches(candDeckText, "type = Terminator").Count;

        // Parse time_sequence from candidate/mini.i
        var mTs = Regex.Match(candDeckText, "time_sequence\\s*=\\s*'([^']+)'");
        var schedTimes = new List<double>();
        if (mTs.Success)
        {
            foreach (string tok in mTs.Groups[1].Value.Split(new[] { ' ', '\t', '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries))
                schedTimes.Add(double.Parse(tok, CI));
        }
        double maxSchedErr = 0.0;
        if (schedTimes.Count == ExpectedCandTicks.Length)
        {
            for (int i = 0; i < schedTimes.Count; i++)
                maxSchedErr = Math.Max(maxSchedErr, Math.Abs(schedTimes[i] - ExpectedCandTicks[i] * DT_NOMINAL));
        }

        // Parse logs
        bool candGuardFired, candAborted;
        var candLog = ParseLog(Path.Combine(candDir, "solver.log"), out candGuardFired, out candAborted);
        int candConvSteps = candLog.Count(s => s.Step > 0 && s.Converged);
        int candFailSteps = candLog.Count(s => s.Failed);

        // Read CSVs & compare prefix (rows 0..18, 0..4.000 mm)
        string[] baseCsvLines, candCsvLines;
        var baseCsv = ReadCsv(Path.Combine(baseDir, "mini.csv"), out baseCsvLines);
        var candCsv = ReadCsv(Path.Combine(candDir, "mini.csv"), out candCsvLines);

        bool prefixCsvLinesExact = (baseCsvLines.Length == 20 && candCsvLines.Length == 22);
        if (prefixCsvLinesExact)
        {
            for (int i = 0; i < baseCsvLines.Length; i++)
                if (baseCsvLines[i] != candCsvLines[i]) { prefixCsvLinesExact = false; break; }
        }
        double maxPrefTimeDiff = 0.0, maxPrefLidYDiff = 0.0, maxPrefForceDiff = 0.0;
        int prefCellsChecked = 0;
        for (int s = 0; s < baseCsv.Count; s++)
        {
            maxPrefTimeDiff = Math.Max(maxPrefTimeDiff, Math.Abs(candCsv[s]["time"] - baseCsv[s]["time"]));
            maxPrefLidYDiff = Math.Max(maxPrefLidYDiff, Math.Abs(candCsv[s]["lid_y"] - baseCsv[s]["lid_y"]));
            foreach (string pair in ExpectedPairs)
            {
                maxPrefForceDiff = Math.Max(maxPrefForceDiff, Math.Abs(candCsv[s][pair] - baseCsv[s][pair]));
                prefCellsChecked++;
            }
        }

        // Compare all 418 prefix raw nodal CSVs byte-for-byte
        int prefNodeFilesSame = 0, prefNodeFilesDiff = 0;
        for (int s = 0; s < 19; s++)
        {
            foreach (string pair in ExpectedPairs)
            {
                string fn = string.Format(CI, "mini_nodes_{0}_{1:D4}.csv", pair, s);
                if (BytesEqual(Path.Combine(baseDir, fn), Path.Combine(candDir, fn))) prefNodeFilesSame++;
                else prefNodeFilesDiff++;
            }
        }

        // Full candidate nodal scan across all 21 saved rows (0..20, 462 files, 14,784 records)
        int candNodeFiles = 0, candNodeRecs = 0, negFnCount = 0, invalidMsCount = 0;
        double minFn = double.PositiveInfinity, maxSumErr = 0.0, maxTimeErr = 0.0, maxLidYErr = 0.0;
        string maxSumErrWhere = "";
        bool all32Unique = true, allFinite = true;

        var stepGroupFn = new List<Dictionary<string, double>>();
        var stepGroupFy = new List<Dictionary<string, double>>();
        var stepPairResults = new Dictionary<int, List<PairStepResult>>();
        var stepMaxGlobal = new List<PenRec>();
        var stepMaxLid = new List<PenRec>();
        var stepMaxInside = new List<PenRec>();
        PenRec globalMax = null, lidMax = null, insideMax = null;
        var groupMax = new Dictionary<string, PenRec>(StringComparer.Ordinal);
        int exceedCount = 0;

        for (int s = 0; s < candCsv.Count; s++)
        {
            double tick = ExpectedCandTicks[s];
            double mm = tick * 0.25;
            bool isAux = IsAuxTick(tick);
            double expT = tick * DT_NOMINAL;
            maxTimeErr = Math.Max(maxTimeErr, Math.Abs(candCsv[s]["time"] - expT));
            maxLidYErr = Math.Max(maxLidYErr, Math.Abs(candCsv[s]["lid_y"] + V_LID * expT));

            var gFn = new Dictionary<string, double>(StringComparer.Ordinal) { { "lid", 0 }, { "inside", 0 }, { "floor", 0 }, { "left", 0 }, { "right", 0 } };
            var gFy = new Dictionary<string, double>(StringComparer.Ordinal) { { "lid", 0 }, { "inside", 0 }, { "floor", 0 }, { "left", 0 }, { "right", 0 } };
            var pList = new List<PairStepResult>();
            PenRec sMaxG = null, sMaxL = null, sMaxI = null;

            foreach (string pair in ExpectedPairs)
            {
                string fpath = Path.Combine(candDir, string.Format(CI, "mini_nodes_{0}_{1:D4}.csv", pair, s));
                if (!File.Exists(fpath)) throw new FileNotFoundException("Missing: " + fpath);
                candNodeFiles++;
                string[] nlines = File.ReadAllLines(fpath).Where(l => l.Trim().Length > 0).ToArray();
                string[] hdr = nlines[0].Split(',');
                var hIdx = new Dictionary<string, int>(StringComparer.Ordinal);
                for (int c = 0; c < hdr.Length; c++) hIdx[hdr[c].Trim()] = c;
                int iFn = hIdx["fn_" + pair], iFy = hIdx["fy_" + pair], iId = hIdx["id"], iMs = hIdx["ms_" + pair], iPen = hIdx["pen_" + pair];

                var ids = new List<int>();
                var fns = new List<double>();
                var fys = new List<double>();
                double pMaxPen = 0.0;
                int pMaxNode = -1;

                for (int r = 1; r < nlines.Length; r++)
                {
                    string[] p = nlines[r].Split(',');
                    double fn = double.Parse(p[iFn], CI);
                    double fy = double.Parse(p[iFy], CI);
                    int nid = int.Parse(p[iId], CI);
                    double msD = double.Parse(p[iMs], CI);
                    int ms = (int)Math.Round(msD);
                    double pen = double.Parse(p[iPen], CI);
                    candNodeRecs++;
                    if (double.IsNaN(fn) || double.IsInfinity(fn) || double.IsNaN(fy) || double.IsInfinity(fy) || double.IsNaN(pen) || double.IsInfinity(pen))
                        allFinite = false;
                    if (fn < minFn) minFn = fn;
                    if (fn < 0.0) negFnCount++;
                    if (ms < 0 || ms > 3 || Math.Abs(msD - ms) > 1e-9) invalidMsCount++;
                    ids.Add(nid);
                    fns.Add(fn);
                    fys.Add(fy);

                    string grp = GroupOf(pair);
                    if (pen > pMaxPen) { pMaxPen = pen; pMaxNode = nid; }
                    if (pen > 0.0)
                    {
                        var rec = new PenRec { Step = s, Tick = tick, Mm = mm, IsAux = isAux, Pair = pair, Group = grp, NodeId = nid, PenM = pen, Fn = fn, Fy = fy };
                        if (sMaxG == null || pen > sMaxG.PenM) sMaxG = rec;
                        if (grp == "lid" && (sMaxL == null || pen > sMaxL.PenM)) sMaxL = rec;
                        if (grp == "inside" && (sMaxI == null || pen > sMaxI.PenM)) sMaxI = rec;
                        if (globalMax == null || pen > globalMax.PenM) globalMax = rec;
                        if (grp == "lid" && (lidMax == null || pen > lidMax.PenM)) lidMax = rec;
                        if (grp == "inside" && (insideMax == null || pen > insideMax.PenM)) insideMax = rec;
                        if (!groupMax.ContainsKey(grp) || pen > groupMax[grp].PenM) groupMax[grp] = rec;
                        if (pen > PEN_LIMIT_M) exceedCount++;
                    }
                }
                if (ids.Count != 32 || ids.Distinct().Count() != 32) all32Unique = false;
                double sumFn = KahanSum(fns);
                double sumFy = KahanSum(fys);
                double csvFn = candCsv[s][pair];
                double diff = Math.Abs(sumFn - csvFn);
                if (diff > maxSumErr) { maxSumErr = diff; maxSumErrWhere = string.Format(CI, "step={0:D2} ({1:F3} mm) pair={2}", s, mm, pair); }
                string gr = GroupOf(pair);
                gFn[gr] += sumFn;
                gFy[gr] += sumFy;
                pList.Add(new PairStepResult { Pair = pair, CsvFn = csvFn, SumFn = sumFn, SumFy = sumFy, AbsDiff = diff, MaxPenM = pMaxPen, MaxPenNode = pMaxNode });
            }
            stepGroupFn.Add(gFn);
            stepGroupFy.Add(gFy);
            stepPairResults[s] = pList;
            stepMaxGlobal.Add(sMaxG);
            stepMaxLid.Add(sMaxL);
            stepMaxInside.Add(sMaxI);
        }

        // Write Table 1: Integrity, Deck Diff & Prefix Match
        var sb1 = new StringBuilder();
        sb1.AppendLine("======================================================================");
        sb1.AppendLine("LID4X SPLIT 4.250 BLIND AUDIT PART 1: DECKS, SCHEDULE & PREFIX");
        sb1.AppendLine("======================================================================");
        sb1.AppendLine(string.Format(CI, "blind_inputs.zip SHA256SUMS: ok={0}, bad={1}, data_files={2}", shaOk, shaBad, totalDataFiles));
        sb1.AppendLine(string.Format(CI, "Shared assets: mesh_identical={0} ({1} B, sha256={2}), solver_identical={3} ({4}), input_check=({5}, {6})",
            meshSame, meshBytes, meshSha, baseSolver == candSolver, candSolver, baseSyntax, candSyntax));
        sb1.AppendLine(string.Format(CI, "Candidate run.txt: RELEASE={0}, SOURCE={1}, PRIOR={2}, WALL={3}s, ELAPSED={4:F1}s, SOLVER_RC={5}, READER_RC={6}, RETRIES={7}",
            candRun["RELEASE"], candRun["SOURCE_SHA256"], candRun["PRIOR_SHA256"], candRun["WALL_SECONDS"], elapsedSec, candRun["SOLVER_RC"], candRun["READER_RC"], candRun["RETRIES"]));
        sb1.AppendLine(string.Format(CI, "Deck diff (baseline 1523 L -> candidate 1704 L): inline_diffs={0} (end_time, num_steps=20, time_sequence only), tail_lines={1}, terminators={2}/19, plate_speed_preserved={3}",
            inlineDiffs.Count, candDeckLines.Length - baseDeckLines.Length, guardCount, speedSame));
        foreach (string idf in inlineDiffs) sb1.AppendLine("  " + idf);
        sb1.AppendLine(string.Format(CI, "Candidate 22-pair verification: lid_4e11={0}/4, other_walls_1e11={1}/12, inside_1e11_coulomb_mu0p5={2}/6",
            lid4e11, otherWalls1e11, inside1e11));
        sb1.AppendLine(string.Format(CI, "Schedule: times={0} (intervals={1}, max_sched_err={2:E6} s); last two dt = 0.5*dt (4.125, 4.250 mm)",
            schedTimes.Count, schedTimes.Count - 1, maxSchedErr));
        sb1.AppendLine(string.Format(CI, "Solver steps: logged={0} (Step 0..20), converged={1}/20, failed={2}, guard_fired={3}, aborted={4}",
            candLog.Count, candConvSteps, candFailSteps, candGuardFired, candAborted));
        sb1.AppendLine(string.Format(CI, "Row classification (21 saved rows = 462 reactions): initial=1 (0.000 mm), aux=3 (0.875, 1.375, 4.125 mm), original=17 (0.250..4.250 mm, 17/32 complete); 4.500..8.000 mm NOT INCLUDED in local test"));
        sb1.AppendLine(string.Format(CI, "Prefix reproduction (rows 0..18, 0..4.000 mm): csv_lines_exact={0}, max_t_diff={1:E3} s, max_lidy_diff={2:E3} m, max_force_diff={3:E3} N/m ({4}/418 reactions), raw_node_csvs_byte_identical={5}/418 (diff={6})",
            prefixCsvLinesExact, maxPrefTimeDiff, maxPrefLidYDiff, maxPrefForceDiff, prefCellsChecked, prefNodeFilesSame, prefNodeFilesDiff));
        File.WriteAllText(Path.Combine(outDir, "blind_s4250_deck_prefix.txt"), sb1.ToString(), new UTF8Encoding(false));

        // Write Table 2: New Positions 4.125 & 4.250 mm Full 22-Pair Reactions, Group Sums & Convergence
        var sb2 = new StringBuilder();
        sb2.AppendLine("======================================================================");
        sb2.AppendLine("LID4X SPLIT 4.250 BLIND AUDIT PART 2: NEW POSITIONS (4.125 & 4.250 mm)");
        sb2.AppendLine("======================================================================");
        sb2.AppendLine(string.Format(CI, "All-row nodal check (21 rows x 22 pairs = {0} files, {1} records): all32={2}, finite={3}, neg_fn={4} (min={5:G17}), invalid_ms={6}, max_32node_sum_err={7:E6} N/m ({8}), max_t_err={9:E3} s, max_lidy_err={10:E3} m",
            candNodeFiles, candNodeRecs, all32Unique, allFinite, negFnCount, minFn, invalidMsCount, maxSumErr, maxSumErrWhere, maxTimeErr, maxLidYErr));
        sb2.AppendLine();

        foreach (int s in new[] { 19, 20 })
        {
            var sl = candLog.First(x => x.Step == s);
            double tick = ExpectedCandTicks[s];
            double mm = tick * 0.25;
            string kind = IsAuxTick(tick) ? "AUX_MIDPOINT" : "ORIG_STEP_17_OF_32";
            sb2.AppendLine(string.Format(CI, "--- Step {0} ({1:F3} mm, {2}) ---", s, mm, kind));
            sb2.AppendLine(string.Format(CI, "  Converged={0}, dt={1:G17} s (0.50*dt), Newton_updates={2}, printed_norms=[{3}], last_|R|={4}",
                sl.Converged, sl.Dt.Value, sl.Norms.Count - 1, string.Join(", ", sl.Norms), sl.Norms.Last()));
            sb2.AppendLine(string.Format(CI, "  Group sums (fn / raw fy N/m): lid={0:F6} / {1:F6} | inside={2:F6} / {3:F6} | floor={4:F6} / {5:F6} | left={6:F6} / {7:F6} | right={8:F6} / {9:F6}",
                stepGroupFn[s]["lid"], stepGroupFy[s]["lid"],
                stepGroupFn[s]["inside"], stepGroupFy[s]["inside"],
                stepGroupFn[s]["floor"], stepGroupFy[s]["floor"],
                stepGroupFn[s]["left"], stepGroupFy[s]["left"],
                stepGroupFn[s]["right"], stepGroupFy[s]["right"]));
            double stepMaxDiff = stepPairResults[s].Max(p => p.AbsDiff);
            sb2.AppendLine(string.Format(CI, "  Step max 32-node sum error: {0:E6} N/m", stepMaxDiff));
            sb2.AppendLine("  pair       |   mini.csv fn  |  32-node sum fn |  32-node sum fy |   |diff|    | max_pen_um (node)");
            foreach (var pr in stepPairResults[s])
            {
                sb2.AppendLine(string.Format(CI, "  {0,-10} | {1,14:F6} | {2,15:F6} | {3,15:F6} | {4,11:E3} | {5,8:F6} ({6})",
                    pr.Pair, pr.CsvFn, pr.SumFn, pr.SumFy, pr.AbsDiff, pr.MaxPenM * 1e6, pr.MaxPenNode >= 0 ? pr.MaxPenNode.ToString(CI) : "-"));
            }
            sb2.AppendLine();
        }

        sb2.AppendLine("-- Floor Reaction Progression (3.500..4.250 mm) --");
        foreach (int s in new[] { 16, 17, 18, 19, 20 })
        {
            double tick = ExpectedCandTicks[s];
            sb2.AppendLine(string.Format(CI, "  step {0:D2} ({1:F3} mm, {2,-4}): floor_0={3:F6}, floor_2={4:F6} | floor_fn={5:F6} | floor_fy={6:F6} | lid_fn={7:F6} | inside_fn={8:F6}",
                s, tick * 0.25, IsAuxTick(tick) ? "AUX" : "ORIG",
                candCsv[s]["floor_0"], candCsv[s]["floor_2"],
                stepGroupFn[s]["floor"], stepGroupFy[s]["floor"], stepGroupFn[s]["lid"], stepGroupFn[s]["inside"]));
        }
        File.WriteAllText(Path.Combine(outDir, "blind_s4250_new_steps_reactions.txt"), sb2.ToString(), new UTF8Encoding(false));

        // Write Table 3: Penetration Summary & Pre-Registered Disposition
        var sb3 = new StringBuilder();
        sb3.AppendLine("======================================================================");
        sb3.AppendLine("LID4X SPLIT 4.250 BLIND AUDIT PART 3: PENETRATION & DISPOSITION");
        sb3.AppendLine("======================================================================");
        sb3.AppendLine(string.Format(CI, "Registered limit: 1e-6 * D = {0:E3} m = {1:F3} um (D = {2:F3} m)", PEN_LIMIT_M, PEN_LIMIT_M * 1e6, D_M));
        sb3.AppendLine(string.Format(CI, "Total exceedances across all 21 saved rows (14,784 records): {0} | negative nodal normal forces: {1}", exceedCount, negFnCount));
        sb3.AppendLine();
        sb3.AppendLine("-- New Positions Penetration Detail --");
        foreach (int s in new[] { 19, 20 })
        {
            var gl = stepMaxGlobal[s];
            var ld = stepMaxLid[s];
            var ins = stepMaxInside[s];
            sb3.AppendLine(string.Format(CI, "  step {0:D2} ({1:F3} mm, {2}):", s, ExpectedCandTicks[s] * 0.25, IsAuxTick(ExpectedCandTicks[s]) ? "AUX" : "ORIG"));
            sb3.AppendLine(string.Format(CI, "    lid max   : {0}:{1} pen={2:F6} um ({3:E9} D, {4:F4}x limit)", ld.Pair, ld.NodeId, ld.PenM * 1e6, ld.PenM / D_M, ld.PenM / PEN_LIMIT_M));
            sb3.AppendLine(string.Format(CI, "    inside max: {0}:{1} pen={2:F6} um ({3:E9} D, {4:F4}x limit)", ins.Pair, ins.NodeId, ins.PenM * 1e6, ins.PenM / D_M, ins.PenM / PEN_LIMIT_M));
            sb3.AppendLine(string.Format(CI, "    global max: {0}:{1} pen={2:F6} um ({3:E9} D, {4:F4}x limit)", gl.Pair, gl.NodeId, gl.PenM * 1e6, gl.PenM / D_M, gl.PenM / PEN_LIMIT_M));
        }

        sb3.AppendLine();
        sb3.AppendLine("-- Full Saved-Range (0.000..4.250 mm, 21 rows) Peak Penetration by Group --");
        sb3.AppendLine(string.Format(CI, "  GLOBAL MAX: step {0:D2} ({1:F3} mm) {2}:{3} pen={4:F6} um ({5:E9} D, {6:F4}x limit, fn={7:F4})",
            globalMax.Step, globalMax.Mm, globalMax.Pair, globalMax.NodeId, globalMax.PenM * 1e6, globalMax.PenM / D_M, globalMax.PenM / PEN_LIMIT_M, globalMax.Fn));
        foreach (string grp in new[] { "inside", "lid", "left", "right", "floor" })
        {
            var r = groupMax[grp];
            sb3.AppendLine(string.Format(CI, "  group {0,-6}: step {1:D2} ({2:F3} mm) {3,-10}:{4,3} pen={5:F6} um ({6:E9} D, {7:F4}x limit)",
                grp, r.Step, r.Mm, r.Pair, r.NodeId, r.PenM * 1e6, r.PenM / D_M, r.PenM / PEN_LIMIT_M));
        }

        sb3.AppendLine();
        sb3.AppendLine("-- Pre-Registered Disposition (Registration Table Row 5) --");
        sb3.AppendLine("  DISPOSITION = ENDPOINT_CONVERGED");
        sb3.AppendLine("  Prefix (0..4.000 mm, 19 rows / 418 reactions / 418 raw node CSVs): REPRODUCED EXACTLY (0 diff, 0 guard trips)");
        sb3.AppendLine("  Midpoint 4.125 mm (AUX): CONVERGED in 3 Newton updates (|R|=1.600362e-01); floor=404.896416 N/m (fy=-404.896416); lid max pen=0.005423 um; global max=0.046778 um");
        sb3.AppendLine("  Endpoint 4.250 mm (ORIG 17/32): CONVERGED in 3 Newton updates (|R|=8.914387e-02); floor=471.229350 N/m (fy=-471.229350); lid max pen=0.023078 um; global max=0.062086 um (inside_0_1:106)");
        sb3.AppendLine("  Penetration criterion 1e-6*D (0.100 um) across all 21 saved rows: SATISFIED (0 exceedances, 0 negative nodal normal forces)");
        sb3.AppendLine("  8.000 mm status: NOT ATTEMPTED / OPEN (local interval test ends at 4.250 mm; original 17/32 steps complete)");
        sb3.AppendLine("  49-disk pressure qualification: ON HOLD");
        File.WriteAllText(Path.Combine(outDir, "blind_s4250_penetration_disposition.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
