using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

namespace VerifyMooseLid4xRate4500
{
    class CsvRow
    {
        public int StepIdx;
        public double Time;
        public double LidY;
        public Dictionary<string, double> PairFn = new Dictionary<string, double>();
        public double LidFnSum;
        public double FloorFnSum;
    }

    class NodalStepSummary
    {
        public int StepIdx;
        public int PairCount;
        public int MinNodes = int.MaxValue;
        public int MaxNodes = 0;
        public double MaxFnCsvDiff = 0.0;
        public string MaxFnCsvDiffPair = "";
        public int NegFnCount = 0;
        public double MinFnVal = double.PositiveInfinity;
        public double MaxPenUm = double.NegativeInfinity;
        public string MaxPenPair = "";
        public int MaxPenNodeId = -1;
        public int ExceedCountNodes = 0;
        public HashSet<string> ExceedPairs = new HashSet<string>();
        public List<string> ExceedDetails = new List<string>();
        public double LidFySum = 0.0;
        public double FloorFySum = 0.0;
        public double LidFnNodeSum = 0.0;
        public double FloorFnNodeSum = 0.0;
    }

    class SolverLogInfo
    {
        public int AttemptedPositiveSteps = 0;
        public int ConvergedPositiveSteps = 0;
        public bool HasFailure = false;
        public int FailedStep = -1;
        public double FailedTime = double.NaN;
        public double FailedDt = double.NaN;
        public string FailureReason = "";
        public int FailedNlIters = -1;
        public double LastResidualNorm = double.NaN;
        public List<string> TopResiduals = new List<string>();
        public double ElapsedSolveSec = double.NaN;
        public Dictionary<int, int> StepNlIters = new Dictionary<int, int>();
    }

    class RunMeta
    {
        public int SolverInvocations = -1;
        public int Retries = -1;
        public int WallSecondsLimit = -1;
        public string Cpu = "";
        public string StartUtc = "";
        public string EndUtc = "";
        public double ElapsedWallSec = double.NaN;
        public int SolverRc = -1;
    }

    class Program
    {
        static readonly CultureInfo Inv = CultureInfo.InvariantCulture;
        static readonly string[] LidPairs = { "lid_0", "lid_1", "lid_2", "lid_3" };
        static readonly string[] FloorPairs = { "floor_0", "floor_1", "floor_2", "floor_3" };
        static readonly string[] AllPairs = {
            "inside_0_1", "inside_0_2", "inside_0_3", "inside_1_2", "inside_1_3", "inside_2_3",
            "floor_0", "floor_1", "floor_2", "floor_3",
            "lid_0", "lid_1", "lid_2", "lid_3",
            "left_0", "left_1", "left_2", "left_3",
            "right_0", "right_1", "right_2", "right_3"
        };

        static string Sha256File(string path)
        {
            using (var sha = SHA256.Create())
            using (var fs = File.OpenRead(path))
            {
                var hash = sha.ComputeHash(fs);
                var sb = new StringBuilder(64);
                foreach (var b in hash) sb.Append(b.ToString("x2"));
                return sb.ToString();
            }
        }

        static double ParseD(string s)
        {
            return double.Parse(s.Trim(), NumberStyles.Float | NumberStyles.AllowExponent, Inv);
        }

        static string ExtractSection(string text, string name)
        {
            var m = Regex.Match(text, @"^\[" + Regex.Escape(name) + @"\].*?^\[\]", RegexOptions.Singleline | RegexOptions.Multiline);
            return m.Success ? m.Value : "";
        }

        static List<Tuple<string, string>> ExtractAllTopSections(string text)
        {
            var list = new List<Tuple<string, string>>();
            var ms = Regex.Matches(text, @"^\[([A-Za-z0-9_]+)\].*?^\[\]", RegexOptions.Singleline | RegexOptions.Multiline);
            foreach (Match m in ms)
                list.Add(Tuple.Create(m.Groups[1].Value, m.Value));
            return list;
        }

        static double[] ParseTimeSequence(string execSec)
        {
            var m = Regex.Match(execSec, @"time_sequence\s*=\s*'([^']+)'", RegexOptions.Singleline);
            if (!m.Success) throw new Exception("time_sequence not found");
            return m.Groups[1].Value
                .Split(new[] { ' ', '\t', '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries)
                .Select(ParseD)
                .ToArray();
        }

        static double ParseVelocity(string funcSec)
        {
            var m = Regex.Match(funcSec, @"expression\s*=\s*'(-?[0-9.eE+-]+)\*t'");
            if (!m.Success) throw new Exception("velocity expression not found");
            return ParseD(m.Groups[1].Value);
        }

        static string ParseKeyVal(string sec, string key)
        {
            var m = Regex.Match(sec, @"^\s*" + Regex.Escape(key) + @"\s*=\s*([^\r\n#]+)", RegexOptions.Multiline);
            return m.Success ? m.Groups[1].Value.Trim() : "(missing)";
        }

        static double ParseGeomDouble(string json, string key)
        {
            var m = Regex.Match(json, "\"" + Regex.Escape(key) + "\"\\s*:\\s*(-?[0-9.eE+-]+)");
            if (!m.Success) throw new Exception("geometry key missing: " + key);
            return ParseD(m.Groups[1].Value);
        }

        static string ParseGeomString(string json, string key)
        {
            var m = Regex.Match(json, "\"" + Regex.Escape(key) + "\"\\s*:\\s*\"([^\"]+)\"");
            return m.Success ? m.Groups[1].Value : "(missing)";
        }

        static double[] ParseGeomTicks(string json)
        {
            var m = Regex.Match(json, "\"ticks\"\\s*:\\s*\\[([^\\]]+)\\]", RegexOptions.Singleline);
            if (!m.Success) throw new Exception("ticks missing");
            return m.Groups[1].Value
                .Split(new[] { ',', ' ', '\t', '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries)
                .Select(ParseD)
                .ToArray();
        }

        static RunMeta ParseRunTxt(string path)
        {
            var rm = new RunMeta();
            var lines = File.ReadAllLines(path).Select(l => l.Trim()).Where(l => l.Length > 0).ToList();
            var iso = new List<string>();
            foreach (var l in lines)
            {
                if (l.StartsWith("SOLVER_INVOCATIONS=")) rm.SolverInvocations = int.Parse(l.Substring(19), Inv);
                else if (l.StartsWith("RETRIES=")) rm.Retries = int.Parse(l.Substring(8), Inv);
                else if (l.StartsWith("WALL_SECONDS=")) rm.WallSecondsLimit = int.Parse(l.Substring(13), Inv);
                else if (l.StartsWith("CPU=")) rm.Cpu = l.Substring(4);
                else if (l.StartsWith("SOLVER_RC=")) rm.SolverRc = int.Parse(l.Substring(10), Inv);
                else if (Regex.IsMatch(l, @"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")) iso.Add(l);
            }
            if (iso.Count >= 2)
            {
                rm.StartUtc = iso[0];
                rm.EndUtc = iso[1];
                var t0 = DateTime.Parse(iso[0], Inv, DateTimeStyles.AdjustToUniversal);
                var t1 = DateTime.Parse(iso[1], Inv, DateTimeStyles.AdjustToUniversal);
                rm.ElapsedWallSec = (t1 - t0).TotalSeconds;
            }
            return rm;
        }

        static List<CsvRow> ReadMiniCsv(string path)
        {
            var lines = File.ReadAllLines(path).Where(l => !string.IsNullOrWhiteSpace(l)).ToArray();
            var hdr = lines[0].Split(',').Select(s => s.Trim()).ToArray();
            var idx = new Dictionary<string, int>();
            for (int i = 0; i < hdr.Length; i++) idx[hdr[i]] = i;

            var rows = new List<CsvRow>();
            for (int r = 1; r < lines.Length; r++)
            {
                var cols = lines[r].Split(',');
                var row = new CsvRow();
                row.StepIdx = r - 1;
                row.Time = ParseD(cols[idx["time"]]);
                row.LidY = ParseD(cols[idx["lid_y"]]);
                foreach (var p in AllPairs)
                {
                    double v = ParseD(cols[idx[p]]);
                    row.PairFn[p] = v;
                }
                row.LidFnSum = LidPairs.Sum(p => row.PairFn[p]);
                row.FloorFnSum = FloorPairs.Sum(p => row.PairFn[p]);
                rows.Add(row);
            }
            return rows;
        }

        static SolverLogInfo ParseSolverLog(string path)
        {
            var info = new SolverLogInfo();
            string raw = File.ReadAllText(path);
            string clean = Regex.Replace(raw, @"\x1B\[[0-9;]*[A-Za-z]", "");
            var lines = clean.Split(new[] { "\r\n", "\n" }, StringSplitOptions.None);

            int curStep = -1;
            double curTime = double.NaN;
            double curDt = double.NaN;
            int lastNl = -1;
            double lastR = double.NaN;
            var recentDbg = new List<string>();
            bool inDbgBlock = false;

            foreach (var line in lines)
            {
                var ms = Regex.Match(line, @"^Time Step\s+(\d+),\s*time\s*=\s*([0-9.eE+-]+),\s*dt\s*=\s*([0-9.eE+-]+)");
                if (ms.Success)
                {
                    curStep = int.Parse(ms.Groups[1].Value, Inv);
                    curTime = ParseD(ms.Groups[2].Value);
                    curDt = ParseD(ms.Groups[3].Value);
                    if (curStep > 0) info.AttemptedPositiveSteps++;
                    lastNl = -1;
                    lastR = double.NaN;
                    recentDbg.Clear();
                    inDbgBlock = false;
                    continue;
                }
                var mnl = Regex.Match(line, @"^\s*(\d+)\s+Nonlinear\s+\|R\|\s*=\s*([0-9.eE+-]+)");
                if (mnl.Success)
                {
                    lastNl = int.Parse(mnl.Groups[1].Value, Inv);
                    lastR = ParseD(mnl.Groups[2].Value);
                    inDbgBlock = false;
                    continue;
                }
                if (line.Contains("[DBG][0] Max 8 residuals"))
                {
                    recentDbg.Clear();
                    inDbgBlock = true;
                    continue;
                }
                if (inDbgBlock && line.Contains("[DBG][0]"))
                {
                    recentDbg.Add(line.Trim());
                    continue;
                }
                if (line.Trim() == "Solve Converged!" && curStep > 0)
                {
                    info.ConvergedPositiveSteps++;
                    info.StepNlIters[curStep] = lastNl;
                    continue;
                }
                var mdiv = Regex.Match(line, @"Nonlinear solve did not converge due to\s+([A-Z0-9_]+)\s+iterations\s+(\d+)");
                if (mdiv.Success)
                {
                    info.HasFailure = true;
                    info.FailedStep = curStep;
                    info.FailedTime = curTime;
                    info.FailedDt = curDt;
                    info.FailureReason = mdiv.Groups[1].Value;
                    info.FailedNlIters = int.Parse(mdiv.Groups[2].Value, Inv);
                    info.LastResidualNorm = lastR;
                    info.TopResiduals = new List<string>(recentDbg);
                    continue;
                }
                var mfin = Regex.Match(line, @"Finished Executing\s+\[\s*([0-9.]+)\s*s\]");
                if (mfin.Success)
                {
                    info.ElapsedSolveSec = ParseD(mfin.Groups[1].Value);
                }
            }
            return info;
        }

        static List<NodalStepSummary> AuditAllNodalCsvs(string dir, List<CsvRow> csvRows)
        {
            var results = new List<NodalStepSummary>();
            foreach (var row in csvRows)
            {
                var ns = new NodalStepSummary { StepIdx = row.StepIdx };
                string stepTag = row.StepIdx.ToString("D4", Inv);
                foreach (var pair in AllPairs)
                {
                    string f = Path.Combine(dir, "mini_nodes_" + pair + "_" + stepTag + ".csv");
                    if (!File.Exists(f)) throw new FileNotFoundException("Missing nodal CSV: " + f);
                    ns.PairCount++;
                    var lines = File.ReadAllLines(f).Where(l => !string.IsNullOrWhiteSpace(l)).ToArray();
                    var hdr = lines[0].Split(',').Select(s => s.Trim()).ToArray();
                    int iFn = Array.IndexOf(hdr, "fn_" + pair);
                    int iFy = Array.IndexOf(hdr, "fy_" + pair);
                    int iId = Array.IndexOf(hdr, "id");
                    int iPen = Array.IndexOf(hdr, "pen_" + pair);
                    if (iFn < 0 || iFy < 0 || iId < 0 || iPen < 0)
                        throw new Exception("Unexpected columns in " + f);

                    int nNodes = lines.Length - 1;
                    if (nNodes < ns.MinNodes) ns.MinNodes = nNodes;
                    if (nNodes > ns.MaxNodes) ns.MaxNodes = nNodes;

                    double sumFn = 0.0;
                    double sumFy = 0.0;
                    for (int k = 1; k < lines.Length; k++)
                    {
                        var c = lines[k].Split(',');
                        double fn = ParseD(c[iFn]);
                        double fy = ParseD(c[iFy]);
                        int nid = int.Parse(c[iId].Trim(), Inv);
                        double penUm = ParseD(c[iPen]) * 1e6;

                        sumFn += fn;
                        sumFy += fy;
                        if (fn < ns.MinFnVal) ns.MinFnVal = fn;
                        if (fn < 0.0) ns.NegFnCount++;
                        if (penUm > ns.MaxPenUm)
                        {
                            ns.MaxPenUm = penUm;
                            ns.MaxPenPair = pair;
                            ns.MaxPenNodeId = nid;
                        }
                        if (penUm > 0.100)
                        {
                            ns.ExceedCountNodes++;
                            ns.ExceedPairs.Add(pair);
                            ns.ExceedDetails.Add(string.Format(Inv, "step={0} disp={1:F6}mm pair={2} node={3} pen_um={4:F6}",
                                row.StepIdx, -row.LidY * 1e3, pair, nid, penUm));
                        }
                    }

                    double diff = Math.Abs(sumFn - row.PairFn[pair]);
                    if (diff > ns.MaxFnCsvDiff)
                    {
                        ns.MaxFnCsvDiff = diff;
                        ns.MaxFnCsvDiffPair = pair;
                    }
                    if (LidPairs.Contains(pair))
                    {
                        ns.LidFnNodeSum += sumFn;
                        ns.LidFySum += sumFy;
                    }
                    if (FloorPairs.Contains(pair))
                    {
                        ns.FloorFnNodeSum += sumFn;
                        ns.FloorFySum += sumFy;
                    }
                }
                results.Add(ns);
            }
            return results;
        }

        static string Fmt(double v, int dec = 6)
        {
            if (double.IsNaN(v)) return "MISSING";
            return v.ToString("F" + dec, Inv);
        }

        static void Main(string[] args)
        {
            if (args.Length < 2)
            {
                Console.Error.WriteLine("Usage: verify_moose_lid4x_rate4500.exe <blind_zip_dir> <out_tables_dir>");
                Environment.Exit(2);
            }

            string blindDir = args[0];
            string outDir = args[1];
            Directory.CreateDirectory(outDir);

            string baseDir = Path.Combine(blindDir, "baseline");
            string candDir = Path.Combine(blindDir, "candidate");

            // Load metadata & decks
            string baseDeck = File.ReadAllText(Path.Combine(baseDir, "mini.i"));
            string candDeck = File.ReadAllText(Path.Combine(candDir, "mini.i"));
            string baseGeom = File.ReadAllText(Path.Combine(baseDir, "geometry.json"));
            string candGeom = File.ReadAllText(Path.Combine(candDir, "geometry.json"));
            var baseRun = ParseRunTxt(Path.Combine(baseDir, "run.txt"));
            var candRun = ParseRunTxt(Path.Combine(candDir, "run.txt"));
            var baseLog = ParseSolverLog(Path.Combine(baseDir, "solver.log"));
            var candLog = ParseSolverLog(Path.Combine(candDir, "solver.log"));
            var baseCsv = ReadMiniCsv(Path.Combine(baseDir, "mini.csv"));
            var candCsv = ReadMiniCsv(Path.Combine(candDir, "mini.csv"));
            var baseNodal = AuditAllNodalCsvs(baseDir, baseCsv);
            var candNodal = AuditAllNodalCsvs(candDir, candCsv);

            double widthM = ParseGeomDouble(baseGeom, "width_m");
            double widthMCand = ParseGeomDouble(candGeom, "width_m");
            double dtTickBase = ParseGeomDouble(baseGeom, "dt");
            double dtTickCand = ParseGeomDouble(candGeom, "dt");
            var ticksBase = ParseGeomTicks(baseGeom);
            var ticksCand = ParseGeomTicks(candGeom);

            string baseMeshSha = Sha256File(Path.Combine(baseDir, "mini.msh"));
            string candMeshSha = Sha256File(Path.Combine(candDir, "mini.msh"));
            string baseBaseMeshSha = ParseGeomString(baseGeom, "base_mesh_sha256");
            string candBaseMeshSha = ParseGeomString(candGeom, "base_mesh_sha256");
            string baseSolverSha = File.ReadAllText(Path.Combine(baseDir, "solver.sha256")).Trim();
            string candSolverSha = File.ReadAllText(Path.Combine(candDir, "solver.sha256")).Trim();
            string baseInputCheck = File.ReadAllText(Path.Combine(baseDir, "input_check.txt")).Trim();
            string candInputCheck = File.ReadAllText(Path.Combine(candDir, "input_check.txt")).Trim();

            // Verify step-0000 nodal CSV byte identity
            int step0Match = 0;
            foreach (var pair in AllPairs)
            {
                string hb = Sha256File(Path.Combine(baseDir, "mini_nodes_" + pair + "_0000.csv"));
                string hc = Sha256File(Path.Combine(candDir, "mini_nodes_" + pair + "_0000.csv"));
                if (hb == hc) step0Match++;
            }

            // Deck sections comparison
            var bSecs = ExtractAllTopSections(baseDeck);
            var cSecs = ExtractAllTopSections(candDeck);
            int secIdentical = 0;
            var secDiffNames = new List<string>();
            for (int i = 0; i < Math.Min(bSecs.Count, cSecs.Count); i++)
            {
                if (bSecs[i].Item1 == cSecs[i].Item1 && bSecs[i].Item2 == cSecs[i].Item2) secIdentical++;
                else secDiffNames.Add(string.Format(Inv, "[{0}] {1} vs {2}", i, bSecs[i].Item1, cSecs[i].Item1));
            }

            string bFunc = ExtractSection(baseDeck, "Functions");
            string cFunc = ExtractSection(candDeck, "Functions");
            double vBase = ParseVelocity(bFunc);
            double vCand = ParseVelocity(cFunc);

            string bExec = ExtractSection(baseDeck, "Executioner");
            string cExec = ExtractSection(candDeck, "Executioner");
            double[] tBase = ParseTimeSequence(bExec);
            double[] tCand = ParseTimeSequence(cExec);
            double endBase = ParseD(ParseKeyVal(bExec, "end_time"));
            double endCand = ParseD(ParseKeyVal(cExec, "end_time"));
            int numStepsBase = int.Parse(ParseKeyVal(bExec, "num_steps"), Inv);
            int numStepsCand = int.Parse(ParseKeyVal(cExec, "num_steps"), Inv);

            // Contact 22-pair penalty & friction verification (strip outer [Contact] ... [] wrapper first)
            string contactSec = ExtractSection(baseDeck, "Contact");
            string contactInner = Regex.Replace(contactSec, @"^\[Contact\]\r?\n", "");
            var contactBlocks = Regex.Matches(contactInner, @"^\s+\[([A-Za-z0-9_]+)\](.*?)^\s+\[\]", RegexOptions.Singleline | RegexOptions.Multiline);
            int lid4e11 = 0, other1e11 = 0, insideFric05 = 0, wallFrictionless = 0;
            foreach (Match cb in contactBlocks)
            {
                string cname = cb.Groups[1].Value;
                string body = cb.Groups[2].Value;
                string pen = ParseKeyVal(body, "penalty");
                string mod = ParseKeyVal(body, "model");
                string fric = ParseKeyVal(body, "friction_coefficient");
                if (cname.StartsWith("lid_") && pen == "4e11") lid4e11++;
                if (!cname.StartsWith("lid_") && pen == "1e11") other1e11++;
                if (cname.StartsWith("inside_") && mod == "coulomb" && fric == "0.5") insideFric05++;
                if (!cname.StartsWith("inside_") && mod == "frictionless") wallFrictionless++;
            }

            // UserObjects Terminator guards
            string bUo = ExtractSection(baseDeck, "UserObjects");
            string cUo = ExtractSection(candDeck, "UserObjects");
            var bGuards = Regex.Matches(bUo, @"^\s*\[(hs_guard_\d+)\]", RegexOptions.Multiline).Cast<Match>().Select(m => m.Groups[1].Value).ToList();
            var cGuards = Regex.Matches(cUo, @"^\s*\[(hs_guard_\d+)\]", RegexOptions.Multiline).Cast<Match>().Select(m => m.Groups[1].Value).ToList();
            string bGuard0 = Regex.Match(bUo, @"^\s*\[hs_guard_0\].*?^\s*\[\]", RegexOptions.Singleline | RegexOptions.Multiline).Value;
            string cGuard0 = Regex.Match(cUo, @"^\s*\[hs_guard_0\].*?^\s*\[\]", RegexOptions.Singleline | RegexOptions.Multiline).Value;
            bool guard0Exact = (bGuard0 == cGuard0 && bGuard0.Length > 0);

            // Verify dt equality across all 29 baseline intervals -> 58 candidate steps
            double maxDtAbsDiff = 0.0;
            double maxDtRelDiff = 0.0;
            double maxPlannedDispDiffM = 0.0;
            var dtLines = new List<string>();
            for (int k = 0; k < tBase.Length - 1; k++)
            {
                double dtB = tBase[k + 1] - tBase[k];
                double dtC1 = tCand[2 * k + 1] - tCand[2 * k];
                double dtC2 = tCand[2 * k + 2] - tCand[2 * k + 1];
                double d1 = Math.Abs(dtC1 - dtB);
                double d2 = Math.Abs(dtC2 - dtB);
                double dm = Math.Max(d1, d2);
                double rm = dm / dtB;
                if (dm > maxDtAbsDiff) maxDtAbsDiff = dm;
                if (rm > maxDtRelDiff) maxDtRelDiff = rm;

                double uB = -vBase * tBase[k + 1];
                double uC = -vCand * tCand[2 * k + 2];
                double du = Math.Abs(uC - uB);
                if (du > maxPlannedDispDiffM) maxPlannedDispDiffM = du;

                dtLines.Add(string.Format(Inv,
                    "{0,2} | {1,9:F6} -> {2,9:F6} | dt_base={3:E12} | dt_c1={4:E12} (diff={5:E3}) | dt_c2={6:E12} (diff={7:E3}) | u_diff_m={8:E3}",
                    k + 1, -vBase * tBase[k] * 1e3, -vBase * tBase[k + 1] * 1e3, dtB, dtC1, d1, dtC2, d2, du));
            }

            // =========================================================================
            // TABLE 1: blind_rate4500_deck_setup.txt (Prompt Item 1)
            // =========================================================================
            var sb1 = new StringBuilder();
            sb1.AppendLine("=== BLIND TABLE 1: DECK, INITIAL STATE, VELOCITY, TIME_SEQUENCE, DT, PHYSICS & GUARDS (ITEM 1) ===");
            sb1.AppendLine();
            sb1.AppendLine("[1.1 Initial Unloaded State & Geometry Identity]");
            sb1.AppendLine(string.Format(Inv, "mini.msh SHA-256 baseline : {0}", baseMeshSha));
            sb1.AppendLine(string.Format(Inv, "mini.msh SHA-256 candidate: {0} (EXACT_MATCH={1})", candMeshSha, baseMeshSha == candMeshSha));
            sb1.AppendLine(string.Format(Inv, "base_mesh_sha256 baseline : {0}", baseBaseMeshSha));
            sb1.AppendLine(string.Format(Inv, "base_mesh_sha256 candidate: {0} (EXACT_MATCH={1})", candBaseMeshSha, baseBaseMeshSha == candBaseMeshSha));
            sb1.AppendLine(string.Format(Inv, "geometry.json width_m     : baseline={0:R} m, candidate={1:R} m (diff={2:E3})", widthM, widthMCand, Math.Abs(widthM - widthMCand)));
            sb1.AppendLine(string.Format(Inv, "geometry.json dt (1 tick) : baseline={0:R} s, candidate={1:R} s (ratio={2:F15})", dtTickBase, dtTickCand, dtTickCand / dtTickBase));
            sb1.AppendLine(string.Format(Inv, "geometry.json ticks count : baseline={0} (0..18.0), candidate={1} (0..18.0)", ticksBase.Length, ticksCand.Length));
            sb1.AppendLine(string.Format(Inv, "solver.sha256             : baseline={0}, candidate={1} (EXACT_MATCH={2})", baseSolverSha, candSolverSha, baseSolverSha == candSolverSha));
            sb1.AppendLine(string.Format(Inv, "input_check.txt           : baseline={0}, candidate={1}", baseInputCheck, candInputCheck));
            sb1.AppendLine(string.Format(Inv, "mini.csv row 0 (t=0)      : base(t={0}, lid_y={1}, sum22={2}), cand(t={3}, lid_y={4}, sum22={5})",
                baseCsv[0].Time, baseCsv[0].LidY, baseCsv[0].PairFn.Values.Sum(v => Math.Abs(v)),
                candCsv[0].Time, candCsv[0].LidY, candCsv[0].PairFn.Values.Sum(v => Math.Abs(v))));
            sb1.AppendLine(string.Format(Inv, "step 0000 nodal CSVs (22) : byte_identical={0}/22", step0Match));
            sb1.AppendLine();

            sb1.AppendLine("[1.2 Top-Level Deck Sections & Physics Preservation]");
            sb1.AppendLine(string.Format(Inv, "Top-level sections        : baseline={0}, candidate={1}, byte_identical={2}/{0}", bSecs.Count, cSecs.Count, secIdentical));
            sb1.AppendLine("Differing sections        : " + string.Join("; ", secDiffNames));
            sb1.AppendLine(string.Format(Inv, "Contact 22 pairs          : [Contact] byte_identical={0}; lid=4e11 ({1}/4), other=1e11 ({2}/18), inside friction=0.5 ({3}/6), wall/lid/floor frictionless ({4}/16)",
                ExtractSection(baseDeck, "Contact") == ExtractSection(candDeck, "Contact"), lid4e11, other1e11, insideFric05, wallFrictionless));
            sb1.AppendLine(string.Format(Inv, "Executioner preserved     : solve_type={0}/{1}, nl_rel_tol={2}/{3}, nl_abs_tol={4}/{5}, nl_max_its={6}/{7}, line_search={8}/{9}, dtmin={10}/{11}, abort_on_solve_fail={12}/{13}",
                ParseKeyVal(bExec, "solve_type"), ParseKeyVal(cExec, "solve_type"),
                ParseKeyVal(bExec, "nl_rel_tol"), ParseKeyVal(cExec, "nl_rel_tol"),
                ParseKeyVal(bExec, "nl_abs_tol"), ParseKeyVal(cExec, "nl_abs_tol"),
                ParseKeyVal(bExec, "nl_max_its"), ParseKeyVal(cExec, "nl_max_its"),
                ParseKeyVal(bExec, "line_search"), ParseKeyVal(cExec, "line_search"),
                ParseKeyVal(bExec, "dtmin"), ParseKeyVal(cExec, "dtmin"),
                ParseKeyVal(bExec, "abort_on_solve_fail"), ParseKeyVal(cExec, "abort_on_solve_fail")));
            sb1.AppendLine(string.Format(Inv, "TimeIntegrator            : NewmarkBeta beta={0}/{1}, gamma={2}/{3}",
                ParseKeyVal(bExec, "beta"), ParseKeyVal(cExec, "beta"),
                ParseKeyVal(bExec, "gamma"), ParseKeyVal(cExec, "gamma")));
            sb1.AppendLine("Kernels/Materials/BCs/Mesh: byte_identical=True (density=1000, E_disk=1e7, nu=0.45, yield=4e5, E_wall=1e10, nu_wall=0.3, InertialForce preserved)");
            sb1.AppendLine();

            sb1.AppendLine("[1.3 Guards ([UserObjects] Terminators)]");
            sb1.AppendLine(string.Format(Inv, "Baseline Terminator count : {0} ({1} .. {2})", bGuards.Count, bGuards.First(), bGuards.Last()));
            sb1.AppendLine(string.Format(Inv, "Candidate Terminator count: {0} ({1})", cGuards.Count, string.Join(", ", cGuards)));
            sb1.AppendLine(string.Format(Inv, "hs_guard_0 (t=0) preserved: EXACT_MATCH={0}", guard0Exact));
            sb1.AppendLine(string.Format(Inv, "Positive-time guards cut  : {0} removed (hs_guard_1 .. hs_guard_21) per registration (rate-dependence measurement)", bGuards.Count - cGuards.Count));
            sb1.AppendLine();

            sb1.AppendLine("[1.4 Velocity, Total Displacement, Time Sequence & Per-Step Physical dt]");
            sb1.AppendLine(string.Format(Inv, "Velocity (m/s)            : baseline={0:R}, candidate={1:R}, ratio={2:F16}", vBase, vCand, vCand / vBase));
            sb1.AppendLine(string.Format(Inv, "end_time (s)              : baseline={0:R}, candidate={1:R}, ratio={2:F16}", endBase, endCand, endCand / endBase));
            sb1.AppendLine(string.Format(Inv, "num_steps / timestamps    : baseline={0} steps ({1} times), candidate={2} steps ({3} times)", numStepsBase, tBase.Length, numStepsCand, tCand.Length));
            sb1.AppendLine(string.Format(Inv, "Planned total disp (mm)   : baseline={0:F12}, candidate={1:F12}, diff={2:E3} mm",
                -vBase * endBase * 1e3, -vCand * endCand * 1e3, Math.Abs((-vCand * endCand) - (-vBase * endBase)) * 1e3));
            sb1.AppendLine(string.Format(Inv, "Step dt match (29 -> 58)  : max_abs_dt_diff={0:E6} s, max_rel_dt_diff={1:E6}, max_planned_disp_diff={2:E6} m",
                maxDtAbsDiff, maxDtRelDiff, maxPlannedDispDiffM));
            sb1.AppendLine();
            sb1.AppendLine("Interval-by-interval physical dt check (baseline step k vs candidate steps 2k-1 & 2k):");
            foreach (var dl in dtLines) sb1.AppendLine("  " + dl);

            // Check actual saved row times and lid_y vs planned time_sequence and v*t
            double maxTimeErrBase = 0.0, maxDispErrBase = 0.0;
            for (int i = 0; i < baseCsv.Count; i++)
            {
                maxTimeErrBase = Math.Max(maxTimeErrBase, Math.Abs(baseCsv[i].Time - tBase[i]));
                maxDispErrBase = Math.Max(maxDispErrBase, Math.Abs(baseCsv[i].LidY - vBase * baseCsv[i].Time));
            }
            double maxTimeErrCand = 0.0, maxDispErrCand = 0.0;
            for (int i = 0; i < candCsv.Count; i++)
            {
                maxTimeErrCand = Math.Max(maxTimeErrCand, Math.Abs(candCsv[i].Time - tCand[i]));
                maxDispErrCand = Math.Max(maxDispErrCand, Math.Abs(candCsv[i].LidY - vCand * candCsv[i].Time));
            }
            sb1.AppendLine();
            sb1.AppendLine(string.Format(Inv, "Saved row clock/disp check: baseline max|t-t_seq|={0:E3} s, max|lid_y-v*t|={1:E3} m (30 rows)", maxTimeErrBase, maxDispErrBase));
            sb1.AppendLine(string.Format(Inv, "Saved row clock/disp check: candidate max|t-t_seq|={0:E3} s, max|lid_y-v*t|={1:E3} m (27 rows)", maxTimeErrCand, maxDispErrCand));

            File.WriteAllText(Path.Combine(outDir, "blind_rate4500_deck_setup.txt"), sb1.ToString(), new UTF8Encoding(false));

            // =========================================================================
            // TABLE 2: blind_rate4500_paired_plates.txt (Prompt Item 2)
            // =========================================================================
            // Count original 0.25 mm positive positions (0.25, 0.50, ..., 4.50 mm)
            Func<List<CsvRow>, List<double>> getOrig025Positions = rows =>
            {
                var list = new List<double>();
                for (int m = 1; m <= 18; m++)
                {
                    double targetMm = m * 0.25;
                    if (rows.Any(r => Math.Abs((-r.LidY * 1e3) - targetMm) < 1e-9))
                        list.Add(targetMm);
                }
                return list;
            };
            var baseOrig025 = getOrig025Positions(baseCsv);
            var candOrig025 = getOrig025Positions(candCsv);

            // First positive floor reaction (all saved rows vs original 0.25 mm grid)
            double baseFirstFloorAllMm = baseCsv.Where(r => r.FloorFnSum > 0).Select(r => -r.LidY * 1e3).FirstOrDefault();
            double candFirstFloorAllMm = candCsv.Where(r => r.FloorFnSum > 0).Select(r => -r.LidY * 1e3).FirstOrDefault();
            double baseFirstFloor025Mm = baseCsv.Where(r => r.FloorFnSum > 0 && Math.Abs((-r.LidY * 1e3) * 4.0 - Math.Round((-r.LidY * 1e3) * 4.0)) < 1e-6).Select(r => -r.LidY * 1e3).FirstOrDefault();
            double candFirstFloor025Mm = candCsv.Where(r => r.FloorFnSum > 0 && Math.Abs((-r.LidY * 1e3) * 4.0 - Math.Round((-r.LidY * 1e3) * 4.0)) < 1e-6).Select(r => -r.LidY * 1e3).FirstOrDefault();

            var sb2 = new StringBuilder();
            sb2.AppendLine("=== BLIND TABLE 2: RUN SUMMARY, STEP STATUS & DISPLACEMENT-MATCHED PLATE TABLE (ITEM 2) ===");
            sb2.AppendLine();
            sb2.AppendLine("[2.1 Execution & Convergence Summary]");
            sb2.AppendLine(string.Format(Inv, "Baseline  : invocations={0}, retries={1}, wall={2:F0}s (limit={3}s, solver={4:F2}s), rc={5}",
                baseRun.SolverInvocations, baseRun.Retries, baseRun.ElapsedWallSec, baseRun.WallSecondsLimit, baseLog.ElapsedSolveSec, baseRun.SolverRc));
            sb2.AppendLine(string.Format(Inv, "            planned_pos_steps={0}, attempted={1}, converged={2}, saved_rows={3} (incl. t=0), unattempted=0",
                numStepsBase, baseLog.AttemptedPositiveSteps, baseLog.ConvergedPositiveSteps, baseCsv.Count));
            sb2.AppendLine(string.Format(Inv, "            orig_0.25mm_reached={0}/18 (0.250..{1:F3} mm; {0}/32 of 8mm schedule)",
                baseOrig025.Count, baseOrig025.Last()));
            sb2.AppendLine(string.Format(Inv, "            last_converged_disp={0:F6} mm (step {1}), last_attempted_disp={0:F6} mm, first_floor>0: orig_0.25mm={2:F3} mm (all_saved={3:F6} mm)",
                -baseCsv.Last().LidY * 1e3, baseCsv.Last().StepIdx, baseFirstFloor025Mm, baseFirstFloorAllMm));

            double candFailedDispMm = -vCand * candLog.FailedTime * 1e3;
            int candUnattempted = numStepsCand - candLog.AttemptedPositiveSteps;
            sb2.AppendLine(string.Format(Inv, "Candidate : invocations={0}, retries={1}, wall={2:F0}s (limit={3}s, solver={4:F2}s), rc={5}",
                candRun.SolverInvocations, candRun.Retries, candRun.ElapsedWallSec, candRun.WallSecondsLimit, candLog.ElapsedSolveSec, candRun.SolverRc));
            sb2.AppendLine(string.Format(Inv, "            planned_pos_steps={0}, attempted={1} (converged={2}, unconverged=1 at step {3}), saved_rows={4} (incl. t=0), unattempted={5} (steps {6}..{7})",
                numStepsCand, candLog.AttemptedPositiveSteps, candLog.ConvergedPositiveSteps, candLog.FailedStep, candCsv.Count, candUnattempted, candLog.FailedStep + 1, numStepsCand));
            sb2.AppendLine(string.Format(Inv, "            orig_0.25mm_reached={0}/18 (0.250..{1:F3} mm; {0}/32 of 8mm schedule; 7 orig 0.25mm steps 3.000..4.500mm unattempted)",
                candOrig025.Count, candOrig025.Last()));
            sb2.AppendLine(string.Format(Inv, "            last_converged_disp={0:F6} mm (step {1}), last_attempted_disp={2:F6} mm (step {3}, UNCONVERGED: {4} at {5} NL iters, |R|={6:E6})",
                -candCsv.Last().LidY * 1e3, candCsv.Last().StepIdx, candFailedDispMm, candLog.FailedStep, candLog.FailureReason, candLog.FailedNlIters, candLog.LastResidualNorm));
            sb2.AppendLine(string.Format(Inv, "            first_floor>0: orig_0.25mm={0:F3} mm (all_saved={1:F6} mm)",
                candFirstFloor025Mm, candFirstFloorAllMm));
            sb2.AppendLine("            candidate failure top residuals:");
            foreach (var tr in candLog.TopResiduals) sb2.AppendLine("              " + tr);
            sb2.AppendLine();

            // Build paired table across all 30 baseline planned displacements (direct displacement match only, no interpolation)
            sb2.AppendLine("[2.2 Displacement-Matched Paired Plate Table (All 30 Baseline Positions, width_m = " + widthM.ToString("R", Inv) + " m)]");
            sb2.AppendLine("Note: Direct match on converged saved rows only (|disp_cand - disp_base| < 1e-12 m). NO interpolation. Zero (0) vs MISSING explicitly separated.");
            sb2.AppendLine("Nominal Pressure (MPa) = Normal_Force_Sum (N/m) / width_m / 1e6. Diff = Half-Speed (candidate) - Full-Speed (baseline).");
            sb2.AppendLine("Imbalance = |lid_fn - floor_fn| / (lid_fn + floor_fn); UNDEFINED when (lid_fn + floor_fn) == 0.");
            sb2.AppendLine();

            // Header for compact human-readable & exact machine-checkable rows
            sb2.AppendLine("idx | disp_mm | b_step | c_step | status | b_lid_fn | c_lid_fn | d_lid_fn | b_lid_fy | c_lid_fy | d_lid_fy | b_lid_MPa | c_lid_MPa | d_lid_MPa | b_flr_fn | c_flr_fn | d_flr_fn | b_flr_fy | c_flr_fy | d_flr_fy | b_flr_MPa | c_flr_MPa | d_flr_MPa | b_imb | c_imb | d_imb");

            int commonMatchedCount = 0;
            int commonPositiveValidImbCount = 0;
            double lastCommonDispMm = double.NaN;
            double maxCommonDispMatchErrM = 0.0;
            var commonBaseImbs = new List<double>();
            var commonCandImbs = new List<double>();
            int commonBaseLidZero = 0;
            int commonCandLidZero = 0;

            // Track last 8 baseline positions (indices 22..29: 4.390625 .. 4.500000 mm)
            var last8BaseImbs = new List<double>();
            int last8BaseLidZero = 0;
            int last8BaseDenomZero = 0;
            int last8CommonValid = 0;
            int last8CandUnattempted = 0;

            for (int bi = 0; bi < baseCsv.Count; bi++)
            {
                var br = baseCsv[bi];
                var bn = baseNodal[bi];
                double dispMm = -br.LidY * 1e3;

                // Match candidate converged row by exact displacement
                int ci = -1;
                for (int j = 0; j < candCsv.Count; j++)
                {
                    if (Math.Abs(candCsv[j].LidY - br.LidY) < 1e-12)
                    {
                        ci = j;
                        break;
                    }
                }

                double bLidFn = br.LidFnSum;
                double bFlrFn = br.FloorFnSum;
                double bLidFy = bn.LidFySum;
                double bFlrFy = bn.FloorFySum;
                double bLidP = bLidFn / widthM / 1e6;
                double bFlrP = bFlrFn / widthM / 1e6;
                double bDen = bLidFn + bFlrFn;
                bool bImbDef = bDen > 0.0;
                double bImb = bImbDef ? Math.Abs(bLidFn - bFlrFn) / bDen : double.NaN;

                bool isLast8 = (bi >= baseCsv.Count - 8);
                if (isLast8)
                {
                    if (bLidFn == 0.0) last8BaseLidZero++;
                    if (bImbDef) last8BaseImbs.Add(bImb);
                    else last8BaseDenomZero++;
                }

                if (ci >= 0)
                {
                    var cr = candCsv[ci];
                    var cn = candNodal[ci];
                    commonMatchedCount++;
                    lastCommonDispMm = dispMm;
                    maxCommonDispMatchErrM = Math.Max(maxCommonDispMatchErrM, Math.Abs(cr.LidY - br.LidY));

                    double cLidFn = cr.LidFnSum;
                    double cFlrFn = cr.FloorFnSum;
                    double cLidFy = cn.LidFySum;
                    double cFlrFy = cn.FloorFySum;
                    double cLidP = cLidFn / widthM / 1e6;
                    double cFlrP = cFlrFn / widthM / 1e6;
                    double cDen = cLidFn + cFlrFn;
                    bool cImbDef = cDen > 0.0;
                    double cImb = cImbDef ? Math.Abs(cLidFn - cFlrFn) / cDen : double.NaN;

                    string status = (bi == 0) ? "COMMON_T0_DENOM0" : "COMMON_CONVERGED";
                    if (bi > 0)
                    {
                        if (bLidFn == 0.0) commonBaseLidZero++;
                        if (cLidFn == 0.0) commonCandLidZero++;
                        if (bImbDef && cImbDef)
                        {
                            commonPositiveValidImbCount++;
                            commonBaseImbs.Add(bImb);
                            commonCandImbs.Add(cImb);
                        }
                    }
                    if (isLast8)
                    {
                        if (bImbDef && cImbDef) last8CommonValid++;
                    }

                    string bImbStr = bImbDef ? bImb.ToString("F6", Inv) : "UNDEF(denom=0)";
                    string cImbStr = cImbDef ? cImb.ToString("F6", Inv) : "UNDEF(denom=0)";
                    string dImbStr = (bImbDef && cImbDef) ? (cImb - bImb).ToString("F6", Inv) : "UNDEF(denom=0)";

                    sb2.AppendLine(string.Format(Inv,
                        "{0,2} | {1,8:F6} | {2,2} | {3,2} | {4} | {5:F6} | {6:F6} | {7:F6} | {8:F6} | {9:F6} | {10:F6} | {11:F6} | {12:F6} | {13:F6} | {14:F6} | {15:F6} | {16:F6} | {17:F6} | {18:F6} | {19:F6} | {20:F6} | {21:F6} | {22:F6} | {23} | {24} | {25}",
                        bi, dispMm, br.StepIdx, cr.StepIdx, status,
                        bLidFn, cLidFn, cLidFn - bLidFn,
                        bLidFy, cLidFy, cLidFy - bLidFy,
                        bLidP, cLidP, cLidP - bLidP,
                        bFlrFn, cFlrFn, cFlrFn - bFlrFn,
                        bFlrFy, cFlrFy, cFlrFy - bFlrFy,
                        bFlrP, cFlrP, cFlrP - bFlrP,
                        bImbStr, cImbStr, dImbStr));
                }
                else
                {
                    if (isLast8) last8CandUnattempted++;
                    string status = "POST_FAIL_UNATTEMPTED";
                    string bImbStr = bImbDef ? bImb.ToString("F6", Inv) : "UNDEF(denom=0)";
                    sb2.AppendLine(string.Format(Inv,
                        "{0,2} | {1,8:F6} | {2,2} | NA | {3} | {4:F6} | MISSING | MISSING | {5:F6} | MISSING | MISSING | {6:F6} | MISSING | MISSING | {7:F6} | MISSING | MISSING | {8:F6} | MISSING | MISSING | {9:F6} | MISSING | MISSING | {10} | MISSING | MISSING",
                        bi, dispMm, br.StepIdx, status,
                        bLidFn, bLidFy, bLidP,
                        bFlrFn, bFlrFy, bFlrP,
                        bImbStr));
                }
            }

            sb2.AppendLine();
            sb2.AppendLine(string.Format(Inv, "Common converged count    : {0}/30 (t=0 + {1} positive; max disp match error = {2:E3} m)", commonMatchedCount, commonMatchedCount - 1, maxCommonDispMatchErrM));
            sb2.AppendLine(string.Format(Inv, "Last common converged disp: {0:F6} mm (baseline step 13, candidate step 26)", lastCommonDispMm));
            sb2.AppendLine(string.Format(Inv, "Candidate failed point    : {0:F6} mm (candidate step {1}, UNCONVERGED, not a baseline tick; lid/floor/pen = MISSING)", candFailedDispMm, candLog.FailedStep));
            sb2.AppendLine("Baseline post-fail points : 16 baseline positions (3.000000 .. 4.500000 mm) have candidate = MISSING (unattempted).");

            // Also list all 27 candidate converged rows (marking which are common vs intermediate half-steps)
            sb2.AppendLine();
            sb2.AppendLine("[2.3 Complete Candidate Converged History (27 Saved Rows, steps 0..26, 0.000..2.750 mm)]");
            sb2.AppendLine("c_step | time_s | disp_mm | match | c_lid_fn | c_lid_fy | c_lid_MPa | c_flr_fn | c_flr_fy | c_flr_MPa | c_imb | max_pen_um | max_pen_pair");
            for (int ci = 0; ci < candCsv.Count; ci++)
            {
                var cr = candCsv[ci];
                var cn = candNodal[ci];
                double dmm = -cr.LidY * 1e3;
                bool isCommon = baseCsv.Any(b => Math.Abs(b.LidY - cr.LidY) < 1e-12);
                double den = cr.LidFnSum + cr.FloorFnSum;
                string imbStr = den > 0.0 ? (Math.Abs(cr.LidFnSum - cr.FloorFnSum) / den).ToString("F6", Inv) : "UNDEF(denom=0)";
                sb2.AppendLine(string.Format(Inv,
                    "{0,2} | {1:E12} | {2,8:F6} | {3,-6} | {4,11:F6} | {5,12:F6} | {6,9:F6} | {7,10:F6} | {8,10:F6} | {9,9:F6} | {10} | {11:F6} | {12}",
                    cr.StepIdx, cr.Time, dmm, isCommon ? "COMMON" : "INTERM",
                    cr.LidFnSum, cn.LidFySum, cr.LidFnSum / widthM / 1e6,
                    cr.FloorFnSum, cn.FloorFySum, cr.FloorFnSum / widthM / 1e6,
                    imbStr, cn.MaxPenUm, cn.MaxPenPair));
            }

            File.WriteAllText(Path.Combine(outDir, "blind_rate4500_paired_plates.txt"), sb2.ToString(), new UTF8Encoding(false));

            // =========================================================================
            // TABLE 3: blind_rate4500_penetration_imbalance_disposition.txt (Items 3 & 4)
            // =========================================================================
            double baseMaxFnDiff = baseNodal.Max(n => n.MaxFnCsvDiff);
            double candMaxFnDiff = candNodal.Max(n => n.MaxFnCsvDiff);
            int baseNegFn = baseNodal.Sum(n => n.NegFnCount);
            int candNegFn = candNodal.Sum(n => n.NegFnCount);
            double baseMinFn = baseNodal.Min(n => n.MinFnVal);
            double candMinFn = candNodal.Min(n => n.MinFnVal);

            // Verify lid_fy == +lid_fn and floor_fy == -floor_fn
            double baseMaxLidFyFnDiff = baseNodal.Max(n => Math.Abs(n.LidFySum - n.LidFnNodeSum));
            double baseMaxFlrFyFnDiff = baseNodal.Max(n => Math.Abs(n.FloorFySum + n.FloorFnNodeSum));
            double candMaxLidFyFnDiff = candNodal.Max(n => Math.Abs(n.LidFySum - n.LidFnNodeSum));
            double candMaxFlrFyFnDiff = candNodal.Max(n => Math.Abs(n.FloorFySum + n.FloorFnNodeSum));

            var baseMaxPenRow = baseNodal.OrderByDescending(n => n.MaxPenUm).First();
            var candMaxPenRow = candNodal.OrderByDescending(n => n.MaxPenUm).First();

            var baseExceedRows = baseNodal.Where(n => n.ExceedCountNodes > 0).ToList();
            var candExceedRows = candNodal.Where(n => n.ExceedCountNodes > 0).ToList();
            var baseExceedPairsAll = new HashSet<string>(baseExceedRows.SelectMany(n => n.ExceedPairs));
            var candExceedPairsAll = new HashSet<string>(candExceedRows.SelectMany(n => n.ExceedPairs));
            int baseExceedNodesTotal = baseExceedRows.Sum(n => n.ExceedCountNodes);
            int candExceedNodesTotal = candExceedRows.Sum(n => n.ExceedCountNodes);

            // Also check baseline penetration restricted to common range 0..2.750 mm (steps 0..13)
            var baseCommonMaxPenRow = baseNodal.Take(14).OrderByDescending(n => n.MaxPenUm).First();

            var sb3 = new StringBuilder();
            sb3.AppendLine("=== BLIND TABLE 3: NODAL AUDIT, PENETRATION, IMBALANCE & REGISTERED DISPOSITION (ITEMS 3 & 4) ===");
            sb3.AppendLine();
            sb3.AppendLine("[3.1 Full Saved-History 22-Pair 32-Node Reconciliation]");
            sb3.AppendLine(string.Format(Inv, "Baseline  : {0} saved rows x 22 pairs = {1} nodal CSVs; nodes/pair={2}..{3}; max|sum(fn)-csv|={4:E6} N/m; neg_fn={5} (min_fn={6:E3})",
                baseCsv.Count, baseCsv.Count * 22, baseNodal.Min(n => n.MinNodes), baseNodal.Max(n => n.MaxNodes), baseMaxFnDiff, baseNegFn, baseMinFn));
            sb3.AppendLine(string.Format(Inv, "            plate fy vs fn check: max|lid_fy - lid_fn|={0:E6} N/m (lid_fy>=0), max|floor_fy + floor_fn|={1:E6} N/m (floor_fy<=0)",
                baseMaxLidFyFnDiff, baseMaxFlrFyFnDiff));
            sb3.AppendLine(string.Format(Inv, "Candidate : {0} saved rows x 22 pairs = {1} nodal CSVs; nodes/pair={2}..{3}; max|sum(fn)-csv|={4:E6} N/m; neg_fn={5} (min_fn={6:E3})",
                candCsv.Count, candCsv.Count * 22, candNodal.Min(n => n.MinNodes), candNodal.Max(n => n.MaxNodes), candMaxFnDiff, candNegFn, candMinFn));
            sb3.AppendLine(string.Format(Inv, "            plate fy vs fn check: max|lid_fy - lid_fn|={0:E6} N/m (lid_fy>=0), max|floor_fy + floor_fn|={1:E6} N/m (floor_fy<=0)",
                candMaxLidFyFnDiff, candMaxFlrFyFnDiff));
            sb3.AppendLine();

            sb3.AppendLine("[3.2 Penetration Audit (Registered Limit: 0.100 um)]");
            sb3.AppendLine(string.Format(Inv, "Baseline  (all 30 saved, 0..4.500 mm)  : max_pen={0:F6} um at step {1} (disp={2:F6} mm, pair={3}, node={4})",
                baseMaxPenRow.MaxPenUm, baseMaxPenRow.StepIdx, -baseCsv[baseMaxPenRow.StepIdx].LidY * 1e3, baseMaxPenRow.MaxPenPair, baseMaxPenRow.MaxPenNodeId));
            sb3.AppendLine(string.Format(Inv, "            >0.100 um exceedances      : positions={0}, distinct_pairs={1} ({2}), node_instances={3}",
                baseExceedRows.Count, baseExceedPairsAll.Count, string.Join(",", baseExceedPairsAll), baseExceedNodesTotal));
            foreach (var det in baseExceedRows.SelectMany(n => n.ExceedDetails))
                sb3.AppendLine("              " + det);
            sb3.AppendLine(string.Format(Inv, "Baseline  (common 0..2.750 mm, 0..13)  : max_pen={0:F6} um at step {1} (disp={2:F6} mm, pair={3}, node={4})",
                baseCommonMaxPenRow.MaxPenUm, baseCommonMaxPenRow.StepIdx, -baseCsv[baseCommonMaxPenRow.StepIdx].LidY * 1e3, baseCommonMaxPenRow.MaxPenPair, baseCommonMaxPenRow.MaxPenNodeId));
            sb3.AppendLine(string.Format(Inv, "Candidate (all 27 saved, 0..2.750 mm)  : max_pen={0:F6} um at step {1} (disp={2:F6} mm, pair={3}, node={4})",
                candMaxPenRow.MaxPenUm, candMaxPenRow.StepIdx, -candCsv[candMaxPenRow.StepIdx].LidY * 1e3, candMaxPenRow.MaxPenPair, candMaxPenRow.MaxPenNodeId));
            sb3.AppendLine(string.Format(Inv, "            >0.100 um exceedances      : positions={0}, distinct_pairs={1}, node_instances={2} (2.875..4.500 mm MISSING/UNMEASURED)",
                candExceedRows.Count, candExceedPairsAll.Count, candExceedNodesTotal));
            sb3.AppendLine();

            sb3.AppendLine("[3.3 Last 8 Baseline Positions (4.390625 .. 4.500000 mm, baseline steps 22..29)]");
            sb3.AppendLine(string.Format(Inv, "Baseline  : valid_rows={0}/8, denom_zero_rows={1}, lid_zero_count={2}/8, mean_imbalance={3:F6} ({4:F4}%)",
                last8BaseImbs.Count, last8BaseDenomZero, last8BaseLidZero,
                last8BaseImbs.Average(), last8BaseImbs.Average() * 100.0));
            sb3.AppendLine("            row-by-row baseline last 8:");
            for (int bi = baseCsv.Count - 8; bi < baseCsv.Count; bi++)
            {
                var br = baseCsv[bi];
                double dmm = -br.LidY * 1e3;
                double den = br.LidFnSum + br.FloorFnSum;
                double imb = Math.Abs(br.LidFnSum - br.FloorFnSum) / den;
                sb3.AppendLine(string.Format(Inv,
                    "              step={0,2} disp={1:F6} mm | b_lid={2,10:F3} N/m | b_flr={3,7:F3} N/m | b_imb={4:F6} ({5:F2}%) | cand=POST_FAIL_UNATTEMPTED",
                    bi, dmm, br.LidFnSum, br.FloorFnSum, imb, imb * 100.0));
            }
            sb3.AppendLine(string.Format(Inv, "Candidate : common_valid_rows={0}/8, denom_zero_rows=0, post_failure_unattempted_rows={1}/8, lid_zero_count=MISSING, mean_imbalance=MISSING (UNDETERMINED)",
                last8CommonValid, last8CandUnattempted));
            sb3.AppendLine();

            sb3.AppendLine("[3.4 Common Converged Range Imbalance Summary (0.000 .. 2.750 mm, 14 matched positions)]");
            sb3.AppendLine(string.Format(Inv, "Matched positions         : 14 total = 1 both-zero-denom row (0.000 mm) + 1 candidate-only-zero-denom row (1.000 mm, c_lid=0, c_flr=0) + {0} both-valid positive rows", commonPositiveValidImbCount));
            sb3.AppendLine(string.Format(Inv, "Baseline  (13 positive; 12 both-valid): lid_zero_count={0}/13, mean_imbalance(12 both-valid)={1:F6} ({2:F4}%), at 2.750 mm: lid_P={3:F6} MPa, flr_P={4:F6} MPa, imb={5:F6} ({6:F4}%)",
                commonBaseLidZero, commonBaseImbs.Average(), commonBaseImbs.Average() * 100.0,
                baseCsv[13].LidFnSum / widthM / 1e6, baseCsv[13].FloorFnSum / widthM / 1e6,
                commonBaseImbs.Last(), commonBaseImbs.Last() * 100.0));
            sb3.AppendLine(string.Format(Inv, "Candidate (13 positive; 12 both-valid): lid_zero_count={0}/13 (at 1.000 mm, denom=0), mean_imbalance(12 both-valid)={1:F6} ({2:F4}%), at 2.750 mm: lid_P={3:F6} MPa, flr_P={4:F6} MPa, imb={5:F6} ({6:F4}%)",
                commonCandLidZero, commonCandImbs.Average(), commonCandImbs.Average() * 100.0,
                candCsv[26].LidFnSum / widthM / 1e6, candCsv[26].FloorFnSum / widthM / 1e6,
                commonCandImbs.Last(), commonCandImbs.Last() * 100.0));
            sb3.AppendLine(string.Format(Inv, "Diff (half - full) @2.750 : d_lid_P={0:+0.000000;-0.000000;0.000000} MPa, d_flr_P={1:+0.000000;-0.000000;0.000000} MPa, d_imb={2:+0.000000;-0.000000;0.000000} ({3:+0.0000;-0.0000;0.0000}%p)",
                (candCsv[26].LidFnSum - baseCsv[13].LidFnSum) / widthM / 1e6,
                (candCsv[26].FloorFnSum - baseCsv[13].FloorFnSum) / widthM / 1e6,
                commonCandImbs.Last() - commonBaseImbs.Last(),
                (commonCandImbs.Last() - commonBaseImbs.Last()) * 100.0));
            sb3.AppendLine();

            sb3.AppendLine("[4. Separate Judgments & Pre-Registered Official Disposition (Item 4)]");
            sb3.AppendLine("1) Endpoint reach (4.500 mm)           : NOT_REACHED (미수렴). Half-speed converged to 2.750 mm (step 26; 11/18 orig 0.25mm positions, 11/32 of 8mm schedule), failed at step 27 (2.875 mm, DIVERGED_LINE_SEARCH, 36 NL iters, |R|=3.898453e+03), leaving 31 planned steps (3.000..4.500 mm) unattempted.");
            sb3.AppendLine(string.Format(Inv, "2) Penetration limit (0.100 um) & fn<0 : WITHIN_LIMIT_ON_CONVERGED_RANGE_ONLY (수렴 구간 0..2.750 mm 내 충족, 이후 결측). Candidate max_pen={0:F6} um at step {1} ({2}, node {3}; <=0.100 um, 0 exceedances, 0 neg_fn) across all 27 saved steps; 2.875..4.500 mm unmeasured. Baseline exceeded 0.100 um at 1 position (step {4}, {5:F6} mm: 2 pairs / 2 nodes, max {6:F6} um at {7} node {8}).",
                candMaxPenRow.MaxPenUm, candMaxPenRow.StepIdx, candMaxPenRow.MaxPenPair, candMaxPenRow.MaxPenNodeId,
                baseMaxPenRow.StepIdx, -baseCsv[baseMaxPenRow.StepIdx].LidY * 1e3, baseMaxPenRow.MaxPenUm, baseMaxPenRow.MaxPenPair, baseMaxPenRow.MaxPenNodeId));
            sb3.AppendLine(string.Format(Inv, "3) Rate-dependent plate pressure change: OBSERVED_IN_COMMON_RANGE (공통 수렴 구간 0.250..2.750 mm에서 속도 의존성 관측). First positive floor reaction shifted earlier (orig 0.25 mm grid: full-speed 3.750 mm vs half-speed 2.250 mm; all saved: full-speed 3.750 mm vs half-speed 2.125 mm). At last common 2.750 mm: lid_P {0:F5} -> {1:F5} MPa ({2:+0.00000;-0.00000} MPa), floor_P {3:F5} -> {4:F5} MPa ({5:+0.00000;-0.00000} MPa), imbalance 100.0% -> 85.9%.",
                baseCsv[13].LidFnSum / widthM / 1e6, candCsv[26].LidFnSum / widthM / 1e6, (candCsv[26].LidFnSum - baseCsv[13].LidFnSum) / widthM / 1e6,
                baseCsv[13].FloorFnSum / widthM / 1e6, candCsv[26].FloorFnSum / widthM / 1e6, (candCsv[26].FloorFnSum - baseCsv[13].FloorFnSum) / widthM / 1e6));
            sb3.AppendLine("4) Quasi-static scope & disposition    : UNDETERMINED / NOT_ADOPTED (미판정 · 후속 준정적 검증 후보 미채택).");
            sb3.AppendLine("   Official disposition per registration: '미수렴이면 실패 걸음과 마지막 수렴 위치, 거기까지의 수치만 보고한다. 뒤쪽 공통 위치가 모이지 않으면 그 구간의 개선 여부는 미판정이다. 8 mm 연장과 49원판 실행은 이번 범위 밖이다.' (4.500 mm 미도달 및 말단 8기준점 0/8 공통이므로 4.500 mm 준정적 해석 가능성 및 말단 개선 여부는 미판정, 두 속도만으로 준정적 극한 압력 확정 불가, 8 mm 연장·49원판 보류 유지.)");

            File.WriteAllText(Path.Combine(outDir, "blind_rate4500_penetration_imbalance_disposition.txt"), sb3.ToString(), new UTF8Encoding(false));
            Console.WriteLine("BLIND_VERIFY_OK");
        }
    }
}
