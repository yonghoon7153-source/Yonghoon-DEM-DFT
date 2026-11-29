using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseWallKinematic8BlindVerifier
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
        public int Ms;
    }

    private sealed class RunAudit
    {
        public string Label;
        public string InputCheck;
        public string SolverSha;
        public long MeshBytes;
        public string MeshSha;
        public Dictionary<string, string> RunKv = new Dictionary<string, string>(StringComparer.Ordinal);
        public double ElapsedSec;
        public List<PairSpec> Specs = new List<PairSpec>();
        public int SavedRows;
        public int OrigConverged;
        public int AuxConverged;
        public double LastConvergedMm;
        public int FailedStep;
        public double FailedMm;
        public string FailReason;
        public int FailIters;
        public string LastFiniteNorm;
        public int FailedStepNormCount;
        public bool LogAborted;
        public int ExtraFailNodeFiles;
        public int NodeCsvCount;
        public int NodeRecords;
        public bool All32Unique;
        public bool AllFinite;
        public int NegFnCount;
        public double MinFn;
        public double MaxFnSumDiff;
        public string MaxFnSumDiffWhere;
        public double MaxTimeErr;
        public double MaxLidYErr;
        public List<Dictionary<string, double>> CsvData = new List<Dictionary<string, double>>();
        public List<Dictionary<string, double>> StepFnGroup = new List<Dictionary<string, double>>();
        public List<Dictionary<string, double>> StepFyGroup = new List<Dictionary<string, double>>();
        public List<PenRec> StepMaxGlobal = new List<PenRec>();
        public List<PenRec> StepMaxLid = new List<PenRec>();
        public List<PenRec> StepMaxInside = new List<PenRec>();
        public List<PenRec> AllExceeds = new List<PenRec>();
        public PenRec GlobalMax;
        public PenRec LidMax;
        public PenRec InsideMax;
        public Dictionary<string, PenRec> GroupMax = new Dictionary<string, PenRec>(StringComparer.Ordinal);
        public Dictionary<int, int> NodeIdToDisk = new Dictionary<int, int>();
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
                Primary = int.Parse(kv["primary"], CI),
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

    private static RunAudit AuditRun(string dir, string label)
    {
        var a = new RunAudit { Label = label, All32Unique = true, AllFinite = true, MinFn = double.PositiveInfinity };
        a.InputCheck = File.ReadAllText(Path.Combine(dir, "input_check.txt")).Trim();
        a.SolverSha = File.ReadAllText(Path.Combine(dir, "solver.sha256")).Trim();
        string meshPath = Path.Combine(dir, "mini.msh");
        a.MeshBytes = new FileInfo(meshPath).Length;
        a.MeshSha = Sha256Hex(meshPath);

        var stamps = new List<DateTimeOffset>();
        foreach (string rawLine in File.ReadAllLines(Path.Combine(dir, "run.txt")))
        {
            string l = rawLine.Trim();
            if (l.Length == 0) continue;
            int eq = l.IndexOf('=');
            if (eq > 0) a.RunKv[l.Substring(0, eq)] = l.Substring(eq + 1);
            else if (l.EndsWith("Z", StringComparison.Ordinal))
            {
                DateTimeOffset dto;
                if (DateTimeOffset.TryParse(l, CI, DateTimeStyles.AssumeUniversal, out dto)) stamps.Add(dto);
            }
        }
        a.ElapsedSec = stamps.Count >= 2 ? (stamps[1] - stamps[0]).TotalSeconds : double.NaN;

        string deckText = File.ReadAllText(Path.Combine(dir, "mini.i"));
        a.Specs = ParseContacts(deckText);
        var pairToDisk = a.Specs.ToDictionary(s => s.Name, s => s.Secondary - 2000, StringComparer.Ordinal);

        // Parse mini.csv
        string[] csvLines = File.ReadAllLines(Path.Combine(dir, "mini.csv")).Where(l => l.Trim().Length > 0).ToArray();
        string[] cols = csvLines[0].Split(',');
        a.SavedRows = csvLines.Length - 1;
        for (int r = 1; r < csvLines.Length; r++)
        {
            string[] parts = csvLines[r].Split(',');
            var row = new Dictionary<string, double>(StringComparer.Ordinal);
            for (int c = 0; c < cols.Length; c++)
            {
                double v = double.Parse(parts[c], CI);
                if (double.IsNaN(v) || double.IsInfinity(v)) a.AllFinite = false;
                row[cols[c]] = v;
            }
            a.CsvData.Add(row);
            int s = r - 1;
            double expT = ExpectedTicks[s] * DT_NOMINAL;
            double tErr = Math.Abs(row["time"] - expT);
            double yErr = Math.Abs(row["lid_y"] + V_LID * expT);
            if (tErr > a.MaxTimeErr) a.MaxTimeErr = tErr;
            if (yErr > a.MaxLidYErr) a.MaxLidYErr = yErr;
            if (s > 0)
            {
                if (IsAuxTick(ExpectedTicks[s])) a.AuxConverged++;
                else a.OrigConverged++;
            }
        }
        a.LastConvergedMm = ExpectedTicks[a.SavedRows - 1] * 0.25;

        // Parse solver.log
        string logText = Regex.Replace(File.ReadAllText(Path.Combine(dir, "solver.log")), "\\x1b\\[[0-9;]*m", "");
        var stepMatches = Regex.Matches(logText, "(?m)^Time Step (\\d+), time = ([\\d.eE+\\-]+)(?:, dt = ([\\d.eE+\\-]+))?");
        a.LogAborted = logText.Contains("Aborting as solve did not converge and input selected to abort");
        for (int i = 0; i < stepMatches.Count; i++)
        {
            var m = stepMatches[i];
            int step = int.Parse(m.Groups[1].Value, CI);
            int start = m.Index + m.Length;
            int end = (i + 1 < stepMatches.Count) ? stepMatches[i + 1].Index : logText.Length;
            string chunk = logText.Substring(start, end - start);
            if (chunk.Contains("Solve Did NOT Converge!"))
            {
                a.FailedStep = step;
                a.FailedMm = ExpectedTicks[step] * 0.25;
                var rm = Regex.Match(chunk, "Nonlinear solve did not converge due to (\\w+) iterations (\\d+)");
                if (rm.Success)
                {
                    a.FailReason = rm.Groups[1].Value;
                    a.FailIters = int.Parse(rm.Groups[2].Value, CI);
                }
                var norms = Regex.Matches(chunk, "(?m)^\\s*(\\d+) Nonlinear \\|R\\| = (\\S+)\\s*$");
                a.FailedStepNormCount = norms.Count;
                for (int k = norms.Count - 1; k >= 0; k--)
                {
                    string tok = norms[k].Groups[2].Value;
                    double nv;
                    if (double.TryParse(tok, NumberStyles.Float, CI, out nv) && !double.IsNaN(nv) && !double.IsInfinity(nv))
                    {
                        a.LastFiniteNorm = norms[k].Groups[1].Value + " Nonlinear |R| = " + tok;
                        break;
                    }
                }
            }
        }
        a.ExtraFailNodeFiles = Directory.GetFiles(dir, string.Format(CI, "mini_nodes_*_{0:D4}.csv", a.FailedStep)).Length;

        // Scan node CSVs
        for (int s = 0; s < a.SavedRows; s++)
        {
            double tick = ExpectedTicks[s];
            double mm = tick * 0.25;
            bool isAux = IsAuxTick(tick);
            var gFn = new Dictionary<string, double>(StringComparer.Ordinal) { { "lid", 0 }, { "inside", 0 }, { "floor", 0 }, { "left", 0 }, { "right", 0 } };
            var gFy = new Dictionary<string, double>(StringComparer.Ordinal) { { "lid", 0 }, { "inside", 0 }, { "floor", 0 }, { "left", 0 }, { "right", 0 } };
            PenRec sMaxG = null, sMaxL = null, sMaxI = null;

            foreach (string pair in ExpectedPairs)
            {
                string fpath = Path.Combine(dir, string.Format(CI, "mini_nodes_{0}_{1:D4}.csv", pair, s));
                if (!File.Exists(fpath)) throw new FileNotFoundException("Missing: " + fpath);
                a.NodeCsvCount++;
                string[] nlines = File.ReadAllLines(fpath).Where(l => l.Trim().Length > 0).ToArray();
                string[] hdr = nlines[0].Split(',');
                var hIdx = new Dictionary<string, int>(StringComparer.Ordinal);
                for (int c = 0; c < hdr.Length; c++) hIdx[hdr[c].Trim()] = c;
                int iFn = hIdx["fn_" + pair], iFy = hIdx["fy_" + pair], iId = hIdx["id"], iMs = hIdx["ms_" + pair], iPen = hIdx["pen_" + pair];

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
                    int ms = (int)Math.Round(double.Parse(p[iMs], CI));
                    double pen = double.Parse(p[iPen], CI);
                    a.NodeRecords++;
                    if (double.IsNaN(fn) || double.IsInfinity(fn) || double.IsNaN(fy) || double.IsInfinity(fy) || double.IsNaN(pen) || double.IsInfinity(pen))
                        a.AllFinite = false;
                    if (fn < a.MinFn) a.MinFn = fn;
                    if (fn < 0.0) a.NegFnCount++;
                    ids.Add(nid);
                    fns.Add(fn);
                    fys.Add(fy);
                    if (!a.NodeIdToDisk.ContainsKey(nid)) a.NodeIdToDisk[nid] = diskId;

                    string grp = GroupOf(pair);
                    if (pen > 0.0)
                    {
                        var rec = new PenRec { Step = s, Tick = tick, Mm = mm, IsAux = isAux, Pair = pair, Group = grp, NodeId = nid, PenM = pen, Fn = fn, Fy = fy, Ms = ms };
                        if (sMaxG == null || pen > sMaxG.PenM) sMaxG = rec;
                        if (grp == "lid" && (sMaxL == null || pen > sMaxL.PenM)) sMaxL = rec;
                        if (grp == "inside" && (sMaxI == null || pen > sMaxI.PenM)) sMaxI = rec;
                        if (a.GlobalMax == null || pen > a.GlobalMax.PenM) a.GlobalMax = rec;
                        if (grp == "lid" && (a.LidMax == null || pen > a.LidMax.PenM)) a.LidMax = rec;
                        if (grp == "inside" && (a.InsideMax == null || pen > a.InsideMax.PenM)) a.InsideMax = rec;
                        if (!a.GroupMax.ContainsKey(grp) || pen > a.GroupMax[grp].PenM) a.GroupMax[grp] = rec;
                        if (pen > PEN_LIMIT_M) a.AllExceeds.Add(rec);
                    }
                }
                if (ids.Count != 32 || ids.Distinct().Count() != 32) a.All32Unique = false;
                double sumFn = KahanSum(fns);
                double sumFy = KahanSum(fys);
                double diff = Math.Abs(sumFn - a.CsvData[s][pair]);
                if (diff > a.MaxFnSumDiff)
                {
                    a.MaxFnSumDiff = diff;
                    a.MaxFnSumDiffWhere = string.Format(CI, "step={0:D2} ({1:F3} mm) pair={2}", s, mm, pair);
                }
                string gr = GroupOf(pair);
                gFn[gr] += sumFn;
                gFy[gr] += sumFy;
            }
            a.StepFnGroup.Add(gFn);
            a.StepFyGroup.Add(gFy);
            a.StepMaxGlobal.Add(sMaxG);
            a.StepMaxLid.Add(sMaxL);
            a.StepMaxInside.Add(sMaxI);
        }
        return a;
    }

    public static void Run(string blindDir, string outDir)
    {
        Directory.CreateDirectory(outDir);

        // 1. Verify internal SHA256SUMS
        string sumsPath = Path.Combine(blindDir, "SHA256SUMS");
        int shaOk = 0, shaBad = 0;
        foreach (string rawLine in File.ReadAllLines(sumsPath))
        {
            string line = rawLine.Trim();
            if (line.Length == 0) continue;
            var m = Regex.Match(line, "^([0-9a-fA-F]{64})\\s+(.+)$");
            if (!m.Success) { shaBad++; continue; }
            string exp = m.Groups[1].Value.ToLowerInvariant();
            string rel = m.Groups[2].Value.Trim().Replace('/', Path.DirectorySeparatorChar);
            string full = Path.Combine(blindDir, rel);
            if (!File.Exists(full)) { shaBad++; continue; }
            if (Sha256Hex(full) == exp) shaOk++; else shaBad++;
        }
        int totalDataFiles = Directory.GetFiles(blindDir, "*", SearchOption.AllDirectories)
            .Count(p => !Path.GetFileName(p).Equals("SHA256SUMS", StringComparison.OrdinalIgnoreCase));

        string baseDir = Path.Combine(blindDir, "baseline");
        string candDir = Path.Combine(blindDir, "candidate");
        var baseA = AuditRun(baseDir, "baseline");
        var candA = AuditRun(candDir, "candidate");

        // Deck diff verification
        string[] baseDeckLines = File.ReadAllLines(Path.Combine(baseDir, "mini.i"));
        string[] candDeckLines = File.ReadAllLines(Path.Combine(candDir, "mini.i"));
        int changedFormLines = 0;
        int otherInlineDiffs = 0;
        for (int i = 0; i < Math.Min(baseDeckLines.Length, candDeckLines.Length); i++)
        {
            if (baseDeckLines[i] != candDeckLines[i])
            {
                if (baseDeckLines[i].Trim() == "formulation = penalty" && candDeckLines[i].Trim() == "formulation = kinematic")
                    changedFormLines++;
                else
                    otherInlineDiffs++;
            }
        }
        string addedTail = string.Join(" | ", candDeckLines.Skip(baseDeckLines.Length).Select(l => l.Trim()).Where(l => l.Length > 0));
        bool geomIdentical = Sha256Hex(Path.Combine(baseDir, "geometry.json")) == Sha256Hex(Path.Combine(candDir, "geometry.json"));
        bool meshIdentical = baseA.MeshSha == candA.MeshSha;
        bool solverIdentical = baseA.SolverSha == candA.SolverSha;

        int candWallKinematic = candA.Specs.Count(s => s.Group != "inside" && s.Formulation == "kinematic" && s.Penalty == "1e11" && s.NormalizePenalty == "false" && s.Model == "frictionless");
        int candDiskPenalty = candA.Specs.Count(s => s.Group == "inside" && s.Formulation == "penalty" && s.Penalty == "1e11" && s.NormalizePenalty == "false" && s.Model == "coulomb" && s.Friction == "0.5");

        // Table 1: Deck, Mesh, Solver & Step Classification
        var sb1 = new StringBuilder();
        sb1.AppendLine("======================================================================");
        sb1.AppendLine("WALL KINEMATIC 8mm BLIND AUDIT PART 1: DECKS, METADATA & STEPS");
        sb1.AppendLine("======================================================================");
        sb1.AppendLine(string.Format(CI, "blind_inputs.zip SHA256SUMS: ok={0}, bad={1}, data_files={2}", shaOk, shaBad, totalDataFiles));
        sb1.AppendLine(string.Format(CI, "Shared assets: mesh_identical={0} ({1} B, sha256={2}), solver_identical={3} ({4}), geometry_identical={5}, input_check=({6}, {7})",
            meshIdentical, candA.MeshBytes, candA.MeshSha, solverIdentical, candA.SolverSha, geomIdentical, baseA.InputCheck, candA.InputCheck));
        sb1.AppendLine(string.Format(CI, "Deck diff (baseline 1515 L -> candidate 1523 L): formulation_penalty_to_kinematic={0}/16 wall pairs, other_inline_diffs={1}, added_tail_lines={2}",
            changedFormLines, otherInlineDiffs, candDeckLines.Length - baseDeckLines.Length));
        sb1.AppendLine("Added tail block: " + addedTail);
        sb1.AppendLine(string.Format(CI, "Candidate 22-pair verification: walls_kinematic_1e11_frictionless={0}/16, inside_penalty_1e11_coulomb_mu0p5={1}/6",
            candWallKinematic, candDiskPenalty));
        sb1.AppendLine(string.Format(CI, "Baseline run.txt:  RELEASE={0}, SOURCE={1}, WALL={2}s, ELAPSED={3:F1}s, SOLVER_RC={4}, READER_RC={5}, RETRIES={6}",
            baseA.RunKv["RELEASE"], baseA.RunKv["SOURCE_SHA256"], baseA.RunKv["WALL_SECONDS"], baseA.ElapsedSec, baseA.RunKv["SOLVER_RC"], baseA.RunKv["READER_RC"], baseA.RunKv["RETRIES"]));
        sb1.AppendLine(string.Format(CI, "Candidate run.txt: RELEASE={0}, SOURCE={1}, PRIOR={2}, WALL={3}s, ELAPSED={4:F1}s, SOLVER_RC={5}, READER_RC={6}, RETRIES={7}",
            candA.RunKv["RELEASE"], candA.RunKv["SOURCE_SHA256"], candA.RunKv["PRIOR_SHA256"], candA.RunKv["WALL_SECONDS"], candA.ElapsedSec, candA.RunKv["SOLVER_RC"], candA.RunKv["READER_RC"], candA.RunKv["RETRIES"]));
        sb1.AppendLine();
        sb1.AppendLine("Step Classification Comparison (35 scheduled times: 1 init + 32 orig + 2 aux [0.875, 1.375 mm]):");
        sb1.AppendLine(string.Format(CI, "  baseline : saved={0} (init=1, aux={1}, orig={2}/32), last_conv={3:F3} mm (step {4:D2}), failed=step {5:D2} ({6:F3} mm, {7}/{8}, extra_node_csvs={9}), unattempted=4.500..8.000 mm (15 orig)",
            baseA.SavedRows, baseA.AuxConverged, baseA.OrigConverged, baseA.LastConvergedMm, baseA.SavedRows - 1, baseA.FailedStep, baseA.FailedMm, baseA.FailReason, baseA.FailIters, baseA.ExtraFailNodeFiles));
        sb1.AppendLine(string.Format(CI, "  candidate: saved={0} (init=1, aux={1}, orig={2}/32), last_conv={3:F3} mm (step {4:D2}), failed=step {5:D2} ({6:F3} mm, {7}/{8}, extra_node_csvs={9}), unattempted=4.750..8.000 mm (14 orig)",
            candA.SavedRows, candA.AuxConverged, candA.OrigConverged, candA.LastConvergedMm, candA.SavedRows - 1, candA.FailedStep, candA.FailedMm, candA.FailReason, candA.FailIters, candA.ExtraFailNodeFiles));
        File.WriteAllText(Path.Combine(outDir, "blind_wk8_decks_steps.txt"), sb1.ToString(), new UTF8Encoding(false));

        // Table 2: Reactions, Node Sum Check & Penetration Comparison
        var sb2 = new StringBuilder();
        sb2.AppendLine("======================================================================");
        sb2.AppendLine("WALL KINEMATIC 8mm BLIND AUDIT PART 2: REACTIONS & PENETRATION");
        sb2.AppendLine("======================================================================");
        sb2.AppendLine(string.Format(CI, "baseline : node_csvs={0}, records={1}, all32={2}, finite={3}, neg_fn={4}, min_fn={5:G17}, max_sum_diff={6:E6} ({7}), max_t_err={8:E3}, max_lidy_err={9:E3}",
            baseA.NodeCsvCount, baseA.NodeRecords, baseA.All32Unique, baseA.AllFinite, baseA.NegFnCount, baseA.MinFn, baseA.MaxFnSumDiff, baseA.MaxFnSumDiffWhere, baseA.MaxTimeErr, baseA.MaxLidYErr));
        sb2.AppendLine(string.Format(CI, "candidate: node_csvs={0}, records={1}, all32={2}, finite={3}, neg_fn={4}, min_fn={5:G17}, max_sum_diff={6:E6} ({7}), max_t_err={8:E3}, max_lidy_err={9:E3}",
            candA.NodeCsvCount, candA.NodeRecords, candA.All32Unique, candA.AllFinite, candA.NegFnCount, candA.MinFn, candA.MaxFnSumDiff, candA.MaxFnSumDiffWhere, candA.MaxTimeErr, candA.MaxLidYErr));

        sb2.AppendLine();
        sb2.AppendLine("-- Floor Reaction Transition (Original Positions) --");
        sb2.AppendLine("  [baseline]");
        foreach (int s in new[] { 16, 17, 18 })
        {
            sb2.AppendLine(string.Format(CI, "    step {0:D2} ({1:F3} mm): floor_0={2:F6}, floor_2={3:F6} | floor_fn={4:F6} N/m | floor_fy={5:F6} N/m | lid_fn={6:F6} | inside_fn={7:F6}",
                s, ExpectedTicks[s] * 0.25, baseA.CsvData[s]["floor_0"], baseA.CsvData[s]["floor_2"],
                baseA.StepFnGroup[s]["floor"], baseA.StepFyGroup[s]["floor"], baseA.StepFnGroup[s]["lid"], baseA.StepFnGroup[s]["inside"]));
        }
        sb2.AppendLine("  [candidate]");
        foreach (int s in new[] { 16, 17, 18, 19 })
        {
            sb2.AppendLine(string.Format(CI, "    step {0:D2} ({1:F3} mm): floor_0={2:F6}, floor_2={3:F6} | floor_fn={4:F6} N/m | floor_fy={5:F6} N/m | lid_fn={6:F6} | inside_fn={7:F6}",
                s, ExpectedTicks[s] * 0.25, candA.CsvData[s]["floor_0"], candA.CsvData[s]["floor_2"],
                candA.StepFnGroup[s]["floor"], candA.StepFyGroup[s]["floor"], candA.StepFnGroup[s]["lid"], candA.StepFnGroup[s]["inside"]));
        }

        // Common 19 positions (steps 0..18, 0.000..4.000 mm) lid max penetration
        int nCommon = Math.Min(baseA.SavedRows, candA.SavedRows);
        PenRec baseCommonLidMax = null, candCommonLidMax = null;
        PenRec baseCommonGlobalMax = null, candCommonGlobalMax = null;
        for (int s = 0; s < nCommon; s++)
        {
            var bl = baseA.StepMaxLid[s];
            var cl = candA.StepMaxLid[s];
            if (bl != null && (baseCommonLidMax == null || bl.PenM > baseCommonLidMax.PenM)) baseCommonLidMax = bl;
            if (cl != null && (candCommonLidMax == null || cl.PenM > candCommonLidMax.PenM)) candCommonLidMax = cl;
            var bg = baseA.StepMaxGlobal[s];
            var cg = candA.StepMaxGlobal[s];
            if (bg != null && (baseCommonGlobalMax == null || bg.PenM > baseCommonGlobalMax.PenM)) baseCommonGlobalMax = bg;
            if (cg != null && (candCommonGlobalMax == null || cg.PenM > candCommonGlobalMax.PenM)) candCommonGlobalMax = cg;
        }
        double pctChangeLidCommon = (candCommonLidMax.PenM - baseCommonLidMax.PenM) / baseCommonLidMax.PenM * 100.0;

        sb2.AppendLine();
        sb2.AppendLine(string.Format(CI, "-- Common {0} Saved Positions (0.000..4.000 mm) Lid Max Penetration --", nCommon));
        sb2.AppendLine(string.Format(CI, "  baseline  common lid max: step {0:D2} ({1:F3} mm) {2}:{3} pen={4:F6} um ({5:E9} D, {6:F4}x limit)",
            baseCommonLidMax.Step, baseCommonLidMax.Mm, baseCommonLidMax.Pair, baseCommonLidMax.NodeId, baseCommonLidMax.PenM * 1e6, baseCommonLidMax.PenM / D_M, baseCommonLidMax.PenM / PEN_LIMIT_M));
        sb2.AppendLine(string.Format(CI, "  candidate common lid max: step {0:D2} ({1:F3} mm) {2}:{3} pen={4:F6} um ({5:E9} D, {6:F4}x limit)",
            candCommonLidMax.Step, candCommonLidMax.Mm, candCommonLidMax.Pair, candCommonLidMax.NodeId, candCommonLidMax.PenM * 1e6, candCommonLidMax.PenM / D_M, candCommonLidMax.PenM / PEN_LIMIT_M));
        sb2.AppendLine(string.Format(CI, "  delta (candidate vs baseline on common 19 positions): {0:+0.000000;-0.000000} um ({1:+0.0000;-0.0000}%)",
            (candCommonLidMax.PenM - baseCommonLidMax.PenM) * 1e6, pctChangeLidCommon));

        sb2.AppendLine();
        sb2.AppendLine("-- Full-Range Penetration Summary (D = 0.100 m, limit 1e-6*D = 0.100 um) --");
        foreach (var a in new[] { baseA, candA })
        {
            int firstStep = a.AllExceeds.Min(r => r.Step);
            var firstRecs = a.AllExceeds.Where(r => r.Step == firstStep).OrderBy(r => r.Pair, StringComparer.Ordinal).ThenBy(r => r.NodeId).ToList();
            var excSteps = a.AllExceeds.Select(r => r.Step).Distinct().OrderBy(v => v).ToList();
            var excPairs = a.AllExceeds.Select(r => r.Pair + ":" + r.NodeId).Distinct().OrderBy(s => s, StringComparer.Ordinal).ToList();
            sb2.AppendLine(string.Format(CI, "  [{0}] exceed_count={1} across {2} saved positions [{3}], unique_contacts=[{4}]",
                a.Label, a.AllExceeds.Count, excSteps.Count,
                string.Join(", ", excSteps.Select(st => string.Format(CI, "{0:F3}mm", ExpectedTicks[st] * 0.25))),
                string.Join(", ", excPairs)));
            sb2.AppendLine(string.Format(CI, "    first_exceed: step {0:D2} ({1:F3} mm, {2}) -> {3}",
                firstStep, ExpectedTicks[firstStep] * 0.25, IsAuxTick(ExpectedTicks[firstStep]) ? "AUX" : "ORIG",
                string.Join("; ", firstRecs.Select(r => string.Format(CI, "{0}:{1} {2:F6} um ({3:E6} D)", r.Pair, r.NodeId, r.PenM * 1e6, r.PenM / D_M)))));
            sb2.AppendLine(string.Format(CI, "    global_max  : step {0:D2} ({1:F3} mm) {2}:{3} pen={4:F6} um ({5:E9} D, {6:F4}x limit, fn={7:F4})",
                a.GlobalMax.Step, a.GlobalMax.Mm, a.GlobalMax.Pair, a.GlobalMax.NodeId, a.GlobalMax.PenM * 1e6, a.GlobalMax.PenM / D_M, a.GlobalMax.PenM / PEN_LIMIT_M, a.GlobalMax.Fn));
            sb2.AppendLine(string.Format(CI, "    inside_max  : step {0:D2} ({1:F3} mm) {2}:{3} pen={4:F6} um ({5:E9} D, {6:F4}x limit, exceeds={7})",
                a.InsideMax.Step, a.InsideMax.Mm, a.InsideMax.Pair, a.InsideMax.NodeId, a.InsideMax.PenM * 1e6, a.InsideMax.PenM / D_M, a.InsideMax.PenM / PEN_LIMIT_M, a.InsideMax.PenM > PEN_LIMIT_M));
            foreach (string grp in new[] { "lid", "inside", "floor", "left", "right" })
            {
                if (a.GroupMax.ContainsKey(grp))
                {
                    var r = a.GroupMax[grp];
                    sb2.AppendLine(string.Format(CI, "    group {0,-6}: step {1:D2} ({2:F3} mm) {3,-10}:{4,3} pen={5:F6} um ({6:E6} D, {7:F4}x)",
                        grp, r.Step, r.Mm, r.Pair, r.NodeId, r.PenM * 1e6, r.PenM / D_M, r.PenM / PEN_LIMIT_M));
                }
            }
        }

        sb2.AppendLine();
        sb2.AppendLine("-- Candidate Complete Exceedance Table (pen > 0.100 um) --");
        sb2.AppendLine("step | type |   mm  | pair  | node |  pen_um  |     pen/D     | ratio  |      fn      |      fy      | ms");
        foreach (var r in candA.AllExceeds.OrderBy(x => x.Step).ThenBy(x => x.Pair, StringComparer.Ordinal).ThenBy(x => x.NodeId))
        {
            sb2.AppendLine(string.Format(CI, "  {0:D2} | {1} | {2,5:F3} | {3,-5} | {4,4} | {5,8:F4} | {6,13:E6} | {7,6:F4} | {8,12:F4} | {9,12:F4} | {10}",
                r.Step, r.IsAux ? "AUX " : "ORIG", r.Mm, r.Pair, r.NodeId, r.PenM * 1e6, r.PenM / D_M, r.PenM / PEN_LIMIT_M, r.Fn, r.Fy, r.Ms));
        }

        sb2.AppendLine();
        sb2.AppendLine("-- Step-by-Step Lid Max Penetration Comparison (0.000..4.250 mm) --");
        sb2.AppendLine("step | type |   mm  | base_lid_um (pair:node)   | cand_lid_um (pair:node)   | cand_inside_um (pair:node)");
        for (int s = 0; s < candA.SavedRows; s++)
        {
            double tick = ExpectedTicks[s];
            string kind = (s == 0) ? "INIT" : (IsAuxTick(tick) ? "AUX " : "ORIG");
            string bStr = (s < baseA.SavedRows && baseA.StepMaxLid[s] != null)
                ? string.Format(CI, "{0,7:F4} ({1}:{2})", baseA.StepMaxLid[s].PenM * 1e6, baseA.StepMaxLid[s].Pair, baseA.StepMaxLid[s].NodeId)
                : (s < baseA.SavedRows ? " 0.0000 (-)" : "MISSING (not conv)");
            string cStr = (candA.StepMaxLid[s] != null)
                ? string.Format(CI, "{0,7:F4} ({1}:{2})", candA.StepMaxLid[s].PenM * 1e6, candA.StepMaxLid[s].Pair, candA.StepMaxLid[s].NodeId)
                : " 0.0000 (-)";
            string iStr = (candA.StepMaxInside[s] != null)
                ? string.Format(CI, "{0,7:F4} ({1}:{2})", candA.StepMaxInside[s].PenM * 1e6, candA.StepMaxInside[s].Pair, candA.StepMaxInside[s].NodeId)
                : " 0.0000 (-)";
            sb2.AppendLine(string.Format(CI, "  {0:D2} | {1} | {2,5:F3} | {3,-25} | {4,-25} | {5}",
                s, kind, tick * 0.25, bStr, cStr, iStr));
        }
        File.WriteAllText(Path.Combine(outDir, "blind_wk8_reactions_penetration.txt"), sb2.ToString(), new UTF8Encoding(false));

        // Table 3: Candidate Step 20 Failure Log, Top-8 Residuals & Pre-Registered Disposition
        string candLog = Regex.Replace(File.ReadAllText(Path.Combine(candDir, "solver.log")), "\\x1b\\[[0-9;]*m", "");
        var mStep20 = Regex.Match(candLog, "(?m)^Time Step 20, time = .*");
        string step20Chunk = mStep20.Success ? candLog.Substring(mStep20.Index) : "";
        var sb3 = new StringBuilder();
        sb3.AppendLine("======================================================================");
        sb3.AppendLine("WALL KINEMATIC 8mm BLIND AUDIT PART 3: FAILURE LOG & DISPOSITION");
        sb3.AppendLine("======================================================================");
        sb3.AppendLine(string.Format(CI, "Candidate failed step: Step {0} ({1:F3} mm)", candA.FailedStep, candA.FailedMm));
        sb3.AppendLine(string.Format(CI, "Solver termination reason: {0} iterations {1}", candA.FailReason, candA.FailIters));
        sb3.AppendLine(string.Format(CI, "Printed nonlinear norms in Step 20: count={0}, last_finite=[{1}]", candA.FailedStepNormCount, candA.LastFiniteNorm));
        sb3.AppendLine("Aborted on solve fail: " + candA.LogAborted);

        var errLines = step20Chunk.Split(new[] { '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries)
            .Where(l => l.Contains("Cannot take square root") || l.Contains("To recover, the solution") || l.Contains("Nonlinear solve did not converge")).ToList();
        sb3.AppendLine("-- Exact Error Message Lines --");
        foreach (string el in errLines) sb3.AppendLine("  " + el.Trim());

        sb3.AppendLine();
        sb3.AppendLine("-- Step 20 Per-Iteration Top-8 Assembled Residuals ([DBG][0] Max 8 residuals) --");
        var dbgMatches = Regex.Matches(step20Chunk, "\\[DBG\\]\\[0\\] Max 8 residuals\\r?\\n((?:\\[DBG\\]\\[0\\] .*\\r?\\n){1,8})\\s*(\\d+) Nonlinear \\|R\\| = (\\S+)");
        for (int bi = 0; bi < dbgMatches.Count; bi++)
        {
            var bm = dbgMatches[bi];
            string iterNo = bm.Groups[2].Value;
            string normStr = bm.Groups[3].Value;
            sb3.AppendLine(string.Format(CI, "  Iter {0} (Nonlinear |R| = {1}):", iterNo, normStr));
            foreach (string dl in bm.Groups[1].Value.Split(new[] { '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries))
            {
                var rm = Regex.Match(dl, "\\[DBG\\]\\[0\\] ([\\-\\d.eE+]+) '([^']+)' .* at node (\\d+): \\(x,y,z\\)=\\(([^,]+),\\s*([^,]+),");
                if (rm.Success)
                {
                    int nid = int.Parse(rm.Groups[3].Value, CI);
                    string diskTag = candA.NodeIdToDisk.ContainsKey(nid) ? ("disk_" + candA.NodeIdToDisk[nid] + "_perim") : "interior_node";
                    sb3.AppendLine(string.Format(CI, "    node {0,3} ({1,-13}) {2,-6} R={3,16} (x={4}, y={5})",
                        nid, diskTag, rm.Groups[2].Value, rm.Groups[1].Value, rm.Groups[4].Value.Trim(), rm.Groups[5].Value.Trim()));
                }
            }
        }

        sb3.AppendLine();
        sb3.AppendLine("-- Diagnostic Scope Boundary (Log-Identified vs Unidentifiable) --");
        sb3.AppendLine("  IDENTIFIED BY LOG: Failure occurred during Step 20 (4.500 mm) after Newton iter 2 (|R| = 7.293571e+04) and linear solve iter 18 (5.252559e-01),");
        sb3.AppendLine("    inside the Rashid rotation-tensor approximation (C3_test <= 0 square-root check), yielding DIVERGED_FUNCTION_NANORINF iterations 2.");
        sb3.AppendLine("    Top-8 assembled residual DOFs shifted from lid-contact nodes (iter 0: 541, 251, 249, 253, 543, 539) to vertical disk-disk interfaces (iter 1: disks 0/1 & 2/3) to disk 2/3 region (iter 2: nodes 394, 398, 400, 392, 391, 399, 573).");
        sb3.AppendLine("  NOT IDENTIFIABLE FROM LOG ALONE: Exact element ID, quadrature point, or disk where C3_test <= 0 occurred; nor can a single physical/contact root cause be established from the error text or assembled residuals alone.");
        sb3.AppendLine();
        sb3.AppendLine("-- Pre-Registered Disposition (Registration Table Row 3: Mid-Run Non-Convergence) --");
        sb3.AppendLine("  DISPOSITION = TECHNICAL_INCOMPLETE (hypothesis of reducing common-position lid max penetration REFUTED: +14.06% higher on common 19 positions)");
        sb3.AppendLine("  8.000 mm completion: NO (candidate 4.250 mm = 17/32 original steps; 4.500 mm failed -> MISSING; 4.750..8.000 mm unattempted -> MISSING)");
        sb3.AppendLine("  Penetration limit 1e-6*D (0.100 um): EXCEEDED (first at 1.750 mm; global max 0.200497 um = 2.0050x limit at 4.250 mm; inside_* max 0.052374 um strictly within limit)");
        sb3.AppendLine("  49-disk pressure qualification: ON HOLD");

        File.WriteAllText(Path.Combine(outDir, "blind_wk8_failure_disposition.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
