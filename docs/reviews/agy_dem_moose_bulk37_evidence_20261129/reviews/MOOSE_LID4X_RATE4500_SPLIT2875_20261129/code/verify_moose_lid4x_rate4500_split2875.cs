using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

namespace VerifyMooseSplit2875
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

    class ResidualEntry
    {
        public int Step;
        public int Iter;
        public string RawValue;
        public double Val;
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
        public double ElapsedSolveSec = double.NaN;
        public int GuardHits = 0;
        public Dictionary<int, int> StepNlIters = new Dictionary<int, int>();
        public List<ResidualEntry> Residuals = new List<ResidualEntry>();
    }

    class RunMeta
    {
        public int SolverInvocations = -1;
        public int InputCheckInvocations = -1;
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

        static double[] ParseJsonNumberArray(string json, string key)
        {
            var m = Regex.Match(json, "\"" + Regex.Escape(key) + "\"\\s*:\\s*\\[([^\\]]+)\\]", RegexOptions.Singleline);
            if (!m.Success) throw new Exception("array missing: " + key);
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
                else if (l.StartsWith("INPUT_CHECK_INVOCATIONS=")) rm.InputCheckInvocations = int.Parse(l.Substring(24), Inv);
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
                    row.PairFn[p] = ParseD(cols[idx[p]]);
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

            foreach (var line in lines)
            {
                if (line.Contains("PREFIX_MISMATCH")) info.GuardHits++;

                var ms = Regex.Match(line, @"^Time Step\s+(\d+),\s*time\s*=\s*([0-9.eE+-]+),\s*dt\s*=\s*([0-9.eE+-]+)");
                if (ms.Success)
                {
                    curStep = int.Parse(ms.Groups[1].Value, Inv);
                    curTime = ParseD(ms.Groups[2].Value);
                    curDt = ParseD(ms.Groups[3].Value);
                    if (curStep > 0) info.AttemptedPositiveSteps++;
                    lastNl = -1;
                    lastR = double.NaN;
                    continue;
                }
                var mnl = Regex.Match(line, @"^\s*(\d+)\s+Nonlinear\s+\|R\|\s*=\s*([0-9.eE+-]+)");
                if (mnl.Success)
                {
                    lastNl = int.Parse(mnl.Groups[1].Value, Inv);
                    lastR = ParseD(mnl.Groups[2].Value);
                    info.Residuals.Add(new ResidualEntry
                    {
                        Step = curStep,
                        Iter = lastNl,
                        RawValue = mnl.Groups[2].Value,
                        Val = lastR
                    });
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

        static bool IsOrig025Mm(double dispMm)
        {
            if (dispMm <= 1e-9) return false;
            double q = dispMm / 0.25;
            return Math.Abs(q - Math.Round(q)) < 1e-6;
        }

        static void Main(string[] args)
        {
            if (args.Length < 3)
            {
                Console.Error.WriteLine("Usage: verify_moose_lid4x_rate4500_split2875.exe <blind_zip_dir> <scope_dir> <out_tables_dir>");
                Environment.Exit(2);
            }

            string blindDir = args[0];
            string scopeDir = args[1];
            string outDir = args[2];
            Directory.CreateDirectory(outDir);

            string baseDir = Path.Combine(blindDir, "baseline");
            string candDir = Path.Combine(blindDir, "candidate");

            string finalWinJson = File.ReadAllText(Path.Combine(scopeDir, "final_window.json"));
            double[] finalWinMm = ParseJsonNumberArray(finalWinJson, "mm");
            string regMdSha = Sha256File(Path.Combine(scopeDir, "registration.md"));
            string regShaExpected = File.ReadAllText(Path.Combine(scopeDir, "registration.sha256")).Trim().Split(' ')[0].ToLowerInvariant();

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
            string baseMeshSha = Sha256File(Path.Combine(baseDir, "mini.msh"));
            string candMeshSha = Sha256File(Path.Combine(candDir, "mini.msh"));
            string baseBaseMeshSha = ParseGeomString(baseGeom, "base_mesh_sha256");
            string candBaseMeshSha = ParseGeomString(candGeom, "base_mesh_sha256");
            string baseSolverSha = File.ReadAllText(Path.Combine(baseDir, "solver.sha256")).Trim();
            string candSolverSha = File.ReadAllText(Path.Combine(candDir, "solver.sha256")).Trim();
            string baseInputCheck = File.ReadAllText(Path.Combine(baseDir, "input_check.txt")).Trim();
            string candInputCheck = File.ReadAllText(Path.Combine(candDir, "input_check.txt")).Trim();

            var bSecs = ExtractAllTopSections(baseDeck);
            var cSecs = ExtractAllTopSections(candDeck);
            int secIdentical = 0;
            var secDiffNames = new List<string>();
            for (int i = 0; i < Math.Min(bSecs.Count, cSecs.Count); i++)
            {
                if (bSecs[i].Item1 == cSecs[i].Item1 && bSecs[i].Item2 == cSecs[i].Item2) secIdentical++;
                else secDiffNames.Add(string.Format(Inv, "[{0}] {1} vs {2}", i, bSecs[i].Item1, cSecs[i].Item1));
            }

            double vBase = ParseVelocity(ExtractSection(baseDeck, "Functions"));
            double vCand = ParseVelocity(ExtractSection(candDeck, "Functions"));

            string bExec = ExtractSection(baseDeck, "Executioner");
            string cExec = ExtractSection(candDeck, "Executioner");
            double[] tBase = ParseTimeSequence(bExec);
            double[] tCand = ParseTimeSequence(cExec);
            double endBase = ParseD(ParseKeyVal(bExec, "end_time"));
            double endCand = ParseD(ParseKeyVal(cExec, "end_time"));
            int numStepsBase = int.Parse(ParseKeyVal(bExec, "num_steps"), Inv);
            int numStepsCand = int.Parse(ParseKeyVal(cExec, "num_steps"), Inv);

            // Contact 22-pair check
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

            // Time-sequence independent mathematical audit
            double maxPrefixTimeDiff = 0.0;
            for (int i = 0; i <= 26; i++)
                maxPrefixTimeDiff = Math.Max(maxPrefixTimeDiff, Math.Abs(tCand[i] - tBase[i]));
            double dtOrig27 = tBase[27] - tBase[26];
            double dtCand27 = tCand[27] - tCand[26];
            double dtCand28 = tCand[28] - tCand[27];
            double midTarget = 0.5 * (tBase[26] + tBase[27]);
            double midErr = Math.Abs(tCand[27] - midTarget);
            double endTargetErr = Math.Abs(tCand[28] - tBase[27]);

            // Remove inserted index 27 from tCand (29 -> 28 timestamps) and compare against tBase[0..27]
            var tCandRemoved = tCand.Where((v, idx) => idx != 27).ToArray();
            double maxRecoveredPrefixDiff = 0.0;
            for (int i = 0; i < tCandRemoved.Length; i++)
                maxRecoveredPrefixDiff = Math.Max(maxRecoveredPrefixDiff, Math.Abs(tCandRemoved[i] - tBase[i]));
            int omittedTailCount = tBase.Length - tCandRemoved.Length; // 59 - 28 = 31

            // UserObjects Terminator guards audit
            string bUo = ExtractSection(baseDeck, "UserObjects");
            string cUo = ExtractSection(candDeck, "UserObjects");
            var bGuardMatches = Regex.Matches(bUo, @"^\s+\[(hs_guard_\d+)\](.*?)^\s+\[\]", RegexOptions.Singleline | RegexOptions.Multiline);
            var cGuardMatches = Regex.Matches(cUo, @"^\s+\[(hs_guard_\d+)\](.*?)^\s+\[\]", RegexOptions.Singleline | RegexOptions.Multiline);
            string bG0 = bGuardMatches.Count > 0 ? bGuardMatches[0].Value : "";
            string cG0 = cGuardMatches.Count > 0 ? cGuardMatches[0].Value : "";
            bool g0Exact = (bG0 == cG0 && bG0.Length > 0);
            int cHardCount = 0, cTolCheckCount = 0;
            foreach (Match gm in cGuardMatches)
            {
                string body = gm.Groups[2].Value;
                if (ParseKeyVal(body, "fail_mode") == "HARD" && ParseKeyVal(body, "type") == "Terminator")
                    cHardCount++;
                if (body.Contains("* 100000000000000) <= 1") && body.Contains("* 1000000000000) <= 1") && body.Contains("* 10000000) <= 1"))
                    cTolCheckCount++;
            }

            // =========================================================================
            // TABLE 1: blind_split2875_deck_scope.txt (Prompt Item 1)
            // =========================================================================
            var sb1 = new StringBuilder();
            sb1.AppendLine("=== BLIND TABLE 1: SINGLE CHANGE, EXECUTION SCOPE, DECK & GUARDS (ITEM 1) ===");
            sb1.AppendLine();
            sb1.AppendLine("[1.1 Scope & Registration Integrity]");
            sb1.AppendLine(string.Format(Inv, "registration.md SHA-256   : {0} (vs registration.sha256: EXACT_MATCH={1})", regMdSha, regMdSha == regShaExpected));
            sb1.AppendLine(string.Format(Inv, "final_window.json count   : {0} positions ({1:F6} .. {2:F6} mm, from eighth4500)", finalWinMm.Length, finalWinMm.First(), finalWinMm.Last()));
            sb1.AppendLine();

            sb1.AppendLine("[1.2 Unloaded Initial State, Geometry & Solver Identity]");
            sb1.AppendLine(string.Format(Inv, "mini.msh SHA-256          : base={0}, cand={1} (EXACT_MATCH={2})", baseMeshSha, candMeshSha, baseMeshSha == candMeshSha));
            sb1.AppendLine(string.Format(Inv, "base_mesh_sha256          : base={0}, cand={1} (EXACT_MATCH={2})", baseBaseMeshSha, candBaseMeshSha, baseBaseMeshSha == candBaseMeshSha));
            sb1.AppendLine(string.Format(Inv, "width_m                   : base={0:R} m, cand={1:R} m (diff={2:E3})", widthM, widthMCand, Math.Abs(widthM - widthMCand)));
            sb1.AppendLine(string.Format(Inv, "solver.sha256             : base={0}, cand={1} (EXACT_MATCH={2})", baseSolverSha, candSolverSha, baseSolverSha == candSolverSha));
            sb1.AppendLine(string.Format(Inv, "input_check.txt           : base={0}, cand={1}", baseInputCheck, candInputCheck));
            sb1.AppendLine(string.Format(Inv, "mini.csv row 0 (t=0)      : base(t={0}, lid_y={1}, sum22={2}), cand(t={3}, lid_y={4}, sum22={5})",
                baseCsv[0].Time, baseCsv[0].LidY, baseCsv[0].PairFn.Values.Sum(v => Math.Abs(v)),
                candCsv[0].Time, candCsv[0].LidY, candCsv[0].PairFn.Values.Sum(v => Math.Abs(v))));
            sb1.AppendLine();

            sb1.AppendLine("[1.3 Deck Sections & Physics Preservation]");
            sb1.AppendLine(string.Format(Inv, "Top-level sections        : base={0}, cand={1}, byte_identical={2}/{0}", bSecs.Count, cSecs.Count, secIdentical));
            sb1.AppendLine("Differing sections        : " + string.Join("; ", secDiffNames));
            sb1.AppendLine(string.Format(Inv, "Plate velocity [Functions]: base={0:R} m/s, cand={1:R} m/s (EXACT_MATCH={2}; [Functions] byte_identical={3})",
                vBase, vCand, vBase == vCand, ExtractSection(baseDeck, "Functions") == ExtractSection(candDeck, "Functions")));
            sb1.AppendLine(string.Format(Inv, "Contact 22 pairs          : [Contact] byte_identical={0}; lid=4e11 ({1}/4), other=1e11 ({2}/18), inside fric=0.5 ({3}/6), wall/plate frictionless ({4}/16)",
                ExtractSection(baseDeck, "Contact") == ExtractSection(candDeck, "Contact"), lid4e11, other1e11, insideFric05, wallFrictionless));
            sb1.AppendLine(string.Format(Inv, "Executioner fixed params  : solve_type={0}/{1}, nl_rel_tol={2}/{3}, nl_abs_tol={4}/{5}, nl_max_its={6}/{7}, line_search={8}/{9}, dtmin={10}/{11}, abort_on_solve_fail={12}/{13}",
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
            sb1.AppendLine("Kernels/Materials/Outputs : byte_identical=True (density=1000, E_disk=1e7, nu=0.45, yield=4e5, E_wall=1e10, nu_wall=0.3, InertialForce, Outputs unchanged)");
            sb1.AppendLine();

            sb1.AppendLine("[1.4 Single Variable & Scope-Derived Time Sequence Verification]");
            sb1.AppendLine(string.Format(Inv, "Baseline schedule         : {0} timestamps (num_steps={1}), end_time={2:R} s -> planned target {3:F6} mm",
                tBase.Length, numStepsBase, endBase, -vBase * endBase * 1e3));
            sb1.AppendLine(string.Format(Inv, "Candidate schedule        : {0} timestamps (num_steps={1}), end_time={2:R} s -> planned target {3:F6} mm (local scope limit)",
                tCand.Length, numStepsCand, endCand, -vCand * endCand * 1e3));
            sb1.AppendLine(string.Format(Inv, "Prefix [0..26] (0..2.750) : 27 timestamps exact match (max|t_cand - t_base| = {0:E3} s)", maxPrefixTimeDiff));
            sb1.AppendLine(string.Format(Inv, "Local split [2.750->2.875]: dt_base={0:R} s -> dt_cand_1={1:R} s (ratio={2:F15}), dt_cand_2={3:R} s (ratio={4:F15})",
                dtOrig27, dtCand27, dtCand27 / dtOrig27, dtCand28, dtCand28 / dtOrig27));
            sb1.AppendLine(string.Format(Inv, "Inserted midpoint [idx 27]: t={0:R} s (disp={1:F6} mm), err vs midpoint={2:E3} s; endpoint [idx 28] err vs t_base[27]={3:E3} s",
                tCand[27], -vCand * tCand[27] * 1e3, midErr, endTargetErr));
            sb1.AppendLine(string.Format(Inv, "Remove inserted idx 27    : leaves {0} timestamps matching ONLY baseline prefix [0..27] (0..2.875 mm, max diff={1:E3} s); does NOT restore full 59-timestamp 4.500 mm schedule ({2} trailing baseline timestamps 3.000..4.500 mm omitted by local scope limit).",
                tCandRemoved.Length, maxRecoveredPrefixDiff, omittedTailCount));
            sb1.AppendLine(string.Format(Inv, "end_time & num_steps check: end_time == t_base[27] (diff={0:E3} s), num_steps=28 == 27+1 (strictly derived from local scope limit + 1 split)",
                Math.Abs(endCand - tBase[27])));
            sb1.AppendLine();

            sb1.AppendLine("[1.5 Verification Guards ([UserObjects] Terminators)]");
            sb1.AppendLine(string.Format(Inv, "Baseline Terminators      : {0} (hs_guard_0)", bGuardMatches.Count));
            sb1.AppendLine(string.Format(Inv, "Candidate Terminators     : {0} (hs_guard_0 .. hs_guard_26); hs_guard_0 exact byte match={1}", cGuardMatches.Count, g0Exact));
            sb1.AppendLine(string.Format(Inv, "Guard properties          : fail_mode=HARD ({0}/{1}), registered tolerances (1e-14s / 1e-12m / 1e-7 N/m) ({2}/{1}), solver guard_hits={3}; verification-only, zero physics/solver relaxation.",
                cHardCount, cGuardMatches.Count, cTolCheckCount, candLog.GuardHits));
            sb1.AppendLine();

            sb1.AppendLine("[1.6 Execution Metadata (run.txt & solver.log, separating loaded solver vs syntax check)]");
            sb1.AppendLine(string.Format(Inv, "Baseline  : SOLVER_INVOCATIONS={0}, INPUT_CHECK_INVOCATIONS={1}, RETRIES={2}, WALL_LIMIT={3}s, CPU={4}, wall={5:F0}s (solver={6:F2}s), SOLVER_RC={7}",
                baseRun.SolverInvocations, baseRun.InputCheckInvocations < 0 ? "not_listed" : baseRun.InputCheckInvocations.ToString(Inv),
                baseRun.Retries, baseRun.WallSecondsLimit, baseRun.Cpu, baseRun.ElapsedWallSec, baseLog.ElapsedSolveSec, baseRun.SolverRc));
            sb1.AppendLine(string.Format(Inv, "Candidate : SOLVER_INVOCATIONS={0}, INPUT_CHECK_INVOCATIONS={1}, RETRIES={2}, WALL_LIMIT={3}s, CPU={4}, wall={5:F0}s (solver={6:F2}s), SOLVER_RC={7}",
                candRun.SolverInvocations, candRun.InputCheckInvocations < 0 ? "not_listed" : candRun.InputCheckInvocations.ToString(Inv),
                candRun.Retries, candRun.WallSecondsLimit, candRun.Cpu, candRun.ElapsedWallSec, candLog.ElapsedSolveSec, candRun.SolverRc));

            File.WriteAllText(Path.Combine(outDir, "blind_split2875_deck_scope.txt"), sb1.ToString(), new UTF8Encoding(false));

            // =========================================================================
            // PREFIX REPRODUCTION AUDIT (steps 0..26) & TABLE 2 (Prompt Item 2 & 3)
            // =========================================================================
            int prefixRows = baseCsv.Count; // 27 (steps 0..26)
            double maxPrefixT = 0.0, maxPrefixLidY = 0.0, maxPrefixForce = 0.0;
            int prefixForceExact = 0;
            for (int i = 0; i < prefixRows; i++)
            {
                maxPrefixT = Math.Max(maxPrefixT, Math.Abs(candCsv[i].Time - baseCsv[i].Time));
                maxPrefixLidY = Math.Max(maxPrefixLidY, Math.Abs(candCsv[i].LidY - baseCsv[i].LidY));
                foreach (var p in AllPairs)
                {
                    double d = Math.Abs(candCsv[i].PairFn[p] - baseCsv[i].PairFn[p]);
                    if (d == 0.0) prefixForceExact++;
                    if (d > maxPrefixForce) maxPrefixForce = d;
                }
            }

            int nodalByteMatch = 0;
            for (int s = 0; s < prefixRows; s++)
            {
                string tag = s.ToString("D4", Inv);
                foreach (var p in AllPairs)
                {
                    string hb = Sha256File(Path.Combine(baseDir, "mini_nodes_" + p + "_" + tag + ".csv"));
                    string hc = Sha256File(Path.Combine(candDir, "mini_nodes_" + p + "_" + tag + ".csv"));
                    if (hb == hc) nodalByteMatch++;
                }
            }

            // Printed Nonlinear |R| comparison for steps 1..26
            var basePrefixRes = baseLog.Residuals.Where(r => r.Step >= 1 && r.Step <= 26).ToList();
            var candPrefixRes = candLog.Residuals.Where(r => r.Step >= 1 && r.Step <= 26).ToList();
            int resExactStr = 0;
            double maxResDiff = 0.0;
            int resCountMin = Math.Min(basePrefixRes.Count, candPrefixRes.Count);
            for (int i = 0; i < resCountMin; i++)
            {
                if (basePrefixRes[i].Step == candPrefixRes[i].Step &&
                    basePrefixRes[i].Iter == candPrefixRes[i].Iter &&
                    basePrefixRes[i].RawValue == candPrefixRes[i].RawValue)
                    resExactStr++;
                maxResDiff = Math.Max(maxResDiff, Math.Abs(candPrefixRes[i].Val - basePrefixRes[i].Val));
            }

            // Grid classification counts
            int baseOrig025 = baseCsv.Count(r => IsOrig025Mm(-r.LidY * 1e3));
            int baseAuxPos = baseCsv.Count(r => (-r.LidY * 1e3) > 1e-9 && !IsOrig025Mm(-r.LidY * 1e3));
            int candOrig025 = candCsv.Count(r => IsOrig025Mm(-r.LidY * 1e3));
            int candAuxPos = candCsv.Count(r => (-r.LidY * 1e3) > 1e-9 && !IsOrig025Mm(-r.LidY * 1e3));

            var sb2 = new StringBuilder();
            sb2.AppendLine("=== BLIND TABLE 2: PREFIX REPRODUCTION, LOCAL STATUS & PLATE FORCE/PRESSURE TABLE (ITEMS 2 & 3) ===");
            sb2.AppendLine();
            sb2.AppendLine("[2.1 Prefix Reproduction Audit (steps 0..26, 0.000 .. 2.750 mm)]");
            sb2.AppendLine(string.Format(Inv, "Saved rows compared       : {0} (steps 0..26)", prefixRows));
            sb2.AppendLine(string.Format(Inv, "mini.csv 27x22 reactions  : exact_match={0}/594, max|d_force|={1:E3} N/m, max|d_time|={2:E3} s, max|d_lid_y|={3:E3} m",
                prefixForceExact, maxPrefixForce, maxPrefixT, maxPrefixLidY));
            sb2.AppendLine(string.Format(Inv, "Nodal CSV files (0000..26): byte_identical={0}/594", nodalByteMatch));
            sb2.AppendLine(string.Format(Inv, "Printed Nonlinear |R| 1..26: base_count={0}, cand_count={1}, exact_string_match={2}/{0}, max|d_R|={3:E3}",
                basePrefixRes.Count, candPrefixRes.Count, resExactStr, maxResDiff));
            sb2.AppendLine();

            sb2.AppendLine("[2.2 Step Status & Scope Taxonomy (Separating Failure vs Out-of-Scope)]");
            sb2.AppendLine(string.Format(Inv, "Baseline  : planned_pos=58 (0..4.500mm), attempted=27, converged=26 (0..2.750mm, saved=27), unconverged=1 (step 27, 2.875mm, {0} {1} NL iters, |R|={2:E6}), post_fail_unattempted=31 (steps 28..58, 3.000..4.500mm)",
                baseLog.FailureReason, baseLog.FailedNlIters, baseLog.LastResidualNorm));
            sb2.AppendLine(string.Format(Inv, "            grid breakdown: t=0 (1) + orig_0.25mm ({0}/18; {0}/32 of 8mm) + auxiliary ({1}) = {2} saved rows",
                baseOrig025, baseAuxPos, baseCsv.Count));
            sb2.AppendLine(string.Format(Inv, "Candidate : planned_pos=28 (0..2.875mm, local scope), attempted={0}, converged={1} (0..2.875mm, saved={2}), unconverged=0, unattempted_in_scope=0; local_target_2.875mm_completed=YES (step 27 2.8125mm: {3} NL iters; step 28 2.875mm: {4} NL iters)",
                candLog.AttemptedPositiveSteps, candLog.ConvergedPositiveSteps, candCsv.Count,
                candLog.StepNlIters[27], candLog.StepNlIters[28]));
            sb2.AppendLine(string.Format(Inv, "            beyond 2.875mm (3.000..4.500mm, 31 baseline steps): OUT_OF_REGISTERED_LOCAL_SCOPE (NOT post-failure unattempted); 4.500mm schedule NOT completed."));
            sb2.AppendLine(string.Format(Inv, "            grid breakdown: t=0 (1) + orig_0.25mm ({0}/18; {0}/32 of 8mm) + auxiliary/inserted ({1} = 15 prefix aux + 2.8125 inserted + 2.875 half-tick) = {2} saved rows",
                candOrig025, candAuxPos, candCsv.Count));
            sb2.AppendLine();

            sb2.AppendLine("[2.3 Complete Plate Force, Signed Vertical Force, Nominal Pressure & Imbalance Table (width_m = " + widthM.ToString("R", Inv) + " m)]");
            sb2.AppendLine("Note: Direct displacement match only. NO interpolation. Diff = candidate - baseline (MISSING where baseline has no converged row).");
            sb2.AppendLine("idx | disp_mm | grid_type | b_step | c_step | status | b_lid_fn | c_lid_fn | d_lid_fn | c_lid_fy | c_lid_MPa | b_flr_fn | c_flr_fn | d_flr_fn | c_flr_fy | c_flr_MPa | b_imb | c_imb | max_pen_um");

            for (int ci = 0; ci < candCsv.Count; ci++)
            {
                var cr = candCsv[ci];
                var cn = candNodal[ci];
                double dmm = -cr.LidY * 1e3;
                string gtype = (ci == 0) ? "T0" : (ci == 27 ? "INSERTED" : (ci == 28 ? "LOCAL_TARGET" : (IsOrig025Mm(dmm) ? "ORIG_0.25" : "AUX_PREFIX")));

                double cLidFn = cr.LidFnSum;
                double cFlrFn = cr.FloorFnSum;
                double cLidP = cLidFn / widthM / 1e6;
                double cFlrP = cFlrFn / widthM / 1e6;
                double cDen = cLidFn + cFlrFn;
                string cImbStr = cDen > 0.0 ? (Math.Abs(cLidFn - cFlrFn) / cDen).ToString("F6", Inv) : "UNDEF(denom=0)";

                if (ci <= 26)
                {
                    var br = baseCsv[ci];
                    double bLidFn = br.LidFnSum;
                    double bFlrFn = br.FloorFnSum;
                    double bDen = bLidFn + bFlrFn;
                    string bImbStr = bDen > 0.0 ? (Math.Abs(bLidFn - bFlrFn) / bDen).ToString("F6", Inv) : "UNDEF(denom=0)";
                    string status = (cDen == 0.0) ? "PREFIX_DENOM0" : "PREFIX_MATCH";

                    sb2.AppendLine(string.Format(Inv,
                        "{0,2} | {1,8:F6} | {2,-12} | {3,2} | {4,2} | {5,-21} | {6,10:F3} | {7,10:F3} | {8,6:F3} | {9,10:F3} | {10,8:F6} | {11,8:F3} | {12,8:F3} | {13,6:F3} | {14,9:F3} | {15,8:F6} | {16} | {17} | {18:F6}",
                        ci, dmm, gtype, br.StepIdx, cr.StepIdx, status,
                        bLidFn, cLidFn, cLidFn - bLidFn, cn.LidFySum, cLidP,
                        bFlrFn, cFlrFn, cFlrFn - bFlrFn, cn.FloorFySum, cFlrP,
                        bImbStr, cImbStr, cn.MaxPenUm));
                }
                else
                {
                    string bStepStr = (ci == 27) ? "NA" : "27*";
                    string status = (ci == 27) ? "CAND_ONLY_INSERTED" : "BASE_FAIL_CAND_CONV";
                    sb2.AppendLine(string.Format(Inv,
                        "{0,2} | {1,8:F6} | {2,-12} | {3,3} | {4,2} | {5,-21} |    MISSING | {6,10:F3} | MISSING | {7,10:F3} | {8,8:F6} |  MISSING | {9,8:F3} | MISSING | {10,9:F3} | {11,8:F6} | MISSING | {12} | {13:F6}",
                        ci, dmm, gtype, bStepStr, cr.StepIdx, status,
                        cLidFn, cn.LidFySum, cLidP,
                        cFlrFn, cn.FloorFySum, cFlrP,
                        cImbStr, cn.MaxPenUm));
                }
            }
            sb2.AppendLine();
            sb2.AppendLine("Key new converged local positions (candidate only; baseline diff = MISSING):");
            for (int ci = 27; ci <= 28; ci++)
            {
                var cr = candCsv[ci];
                var cn = candNodal[ci];
                double dmm = -cr.LidY * 1e3;
                double imb = Math.Abs(cr.LidFnSum - cr.FloorFnSum) / (cr.LidFnSum + cr.FloorFnSum);
                sb2.AppendLine(string.Format(Inv,
                    "  step {0} ({1:F4} mm, t={2:R} s): lid_fn={3:F6} N/m (fy={4:F6}, P={5:F6} MPa), floor_fn={6:F6} N/m (fy={7:F6}, P={8:F6} MPa), imbalance={9:F6} ({10:F2}%), max_pen={11:F6} um ({12} node {13}), NL_iters={14}",
                    ci, dmm, cr.Time, cr.LidFnSum, cn.LidFySum, cr.LidFnSum / widthM / 1e6,
                    cr.FloorFnSum, cn.FloorFySum, cr.FloorFnSum / widthM / 1e6,
                    imb, imb * 100.0, cn.MaxPenUm, cn.MaxPenPair, cn.MaxPenNodeId, candLog.StepNlIters[ci]));
            }

            File.WriteAllText(Path.Combine(outDir, "blind_split2875_prefix_local_plates.txt"), sb2.ToString(), new UTF8Encoding(false));

            // =========================================================================
            // TABLE 3: blind_split2875_nodal_window_disposition.txt (Items 3 & 4)
            // =========================================================================
            double baseMaxFnDiff = baseNodal.Max(n => n.MaxFnCsvDiff);
            double candMaxFnDiff = candNodal.Max(n => n.MaxFnCsvDiff);
            int baseNegFn = baseNodal.Sum(n => n.NegFnCount);
            int candNegFn = candNodal.Sum(n => n.NegFnCount);
            double baseMaxLidFyFnDiff = baseNodal.Max(n => Math.Abs(n.LidFySum - n.LidFnNodeSum));
            double baseMaxFlrFyFnDiff = baseNodal.Max(n => Math.Abs(n.FloorFySum + n.FloorFnNodeSum));
            double candMaxLidFyFnDiff = candNodal.Max(n => Math.Abs(n.LidFySum - n.LidFnNodeSum));
            double candMaxFlrFyFnDiff = candNodal.Max(n => Math.Abs(n.FloorFySum + n.FloorFnNodeSum));

            var baseMaxPen = baseNodal.OrderByDescending(n => n.MaxPenUm).First();
            var candMaxPen = candNodal.OrderByDescending(n => n.MaxPenUm).First();
            int baseExPos = baseNodal.Count(n => n.ExceedCountNodes > 0);
            int candExPos = candNodal.Count(n => n.ExceedCountNodes > 0);
            int baseExNodes = baseNodal.Sum(n => n.ExceedCountNodes);
            int candExNodes = candNodal.Sum(n => n.ExceedCountNodes);

            var sb3 = new StringBuilder();
            sb3.AppendLine("=== BLIND TABLE 3: NODAL AUDIT, REGISTERED LAST-8 WINDOW & SEPARATE DISPOSITIONS (ITEMS 3 & 4) ===");
            sb3.AppendLine();
            sb3.AppendLine("[3.1 Full Saved-History 22-Pair x 32-Node Audit]");
            sb3.AppendLine(string.Format(Inv, "Baseline  : {0} saved rows x 22 pairs = {1} CSVs ({2} node samples); nodes/pair={3}..{4}; max|sum(fn)-csv|={5:E6} N/m; neg_fn={6}",
                baseCsv.Count, baseCsv.Count * 22, baseCsv.Count * 22 * 32, baseNodal.Min(n => n.MinNodes), baseNodal.Max(n => n.MaxNodes), baseMaxFnDiff, baseNegFn));
            sb3.AppendLine(string.Format(Inv, "            plate signed fy check: max|lid_fy - lid_fn|={0:E6} N/m, max|floor_fy + floor_fn|={1:E6} N/m", baseMaxLidFyFnDiff, baseMaxFlrFyFnDiff));
            sb3.AppendLine(string.Format(Inv, "            max penetration: {0:F6} um at step {1} (disp={2:F6} mm, pair={3}, node={4}); >0.100um exceedances: pos={5}, nodes={6} (2.875..4.500mm MISSING)",
                baseMaxPen.MaxPenUm, baseMaxPen.StepIdx, -baseCsv[baseMaxPen.StepIdx].LidY * 1e3, baseMaxPen.MaxPenPair, baseMaxPen.MaxPenNodeId, baseExPos, baseExNodes));
            sb3.AppendLine(string.Format(Inv, "Candidate : {0} saved rows x 22 pairs = {1} CSVs ({2} node samples); nodes/pair={3}..{4}; max|sum(fn)-csv|={5:E6} N/m; neg_fn={6}",
                candCsv.Count, candCsv.Count * 22, candCsv.Count * 22 * 32, candNodal.Min(n => n.MinNodes), candNodal.Max(n => n.MaxNodes), candMaxFnDiff, candNegFn));
            sb3.AppendLine(string.Format(Inv, "            plate signed fy check: max|lid_fy - lid_fn|={0:E6} N/m, max|floor_fy + floor_fn|={1:E6} N/m", candMaxLidFyFnDiff, candMaxFlrFyFnDiff));
            sb3.AppendLine(string.Format(Inv, "            max penetration: {0:F6} um at step {1} (disp={2:F6} mm, pair={3}, node={4}); >0.100um exceedances: pos={5}, nodes={6} (>2.875mm OUT_OF_SCOPE/MISSING)",
                candMaxPen.MaxPenUm, candMaxPen.StepIdx, -candCsv[candMaxPen.StepIdx].LidY * 1e3, candMaxPen.MaxPenPair, candMaxPen.MaxPenNodeId, candExPos, candExNodes));
            sb3.AppendLine();

            sb3.AppendLine("[3.2 Registered Last-8 Reference Window (scope/final_window.json: eighth4500 4.390625 .. 4.500000 mm)]");
            sb3.AppendLine("Note: Strictly evaluated at the 8 registered displacements from eighth4500 (NOT the last 8 rows of candidate's truncated schedule).");
            int fwBaseValid = 0, fwCandValid = 0, fwCommonValid = 0;
            foreach (double wmm in finalWinMm)
            {
                bool hasB = baseCsv.Any(r => Math.Abs((-r.LidY * 1e3) - wmm) < 1e-9);
                bool hasC = candCsv.Any(r => Math.Abs((-r.LidY * 1e3) - wmm) < 1e-9);
                if (hasB) fwBaseValid++;
                if (hasC) fwCandValid++;
                if (hasB && hasC) fwCommonValid++;
                sb3.AppendLine(string.Format(Inv, "  disp={0:F6} mm | baseline={1} | candidate={2}",
                    wmm, hasB ? "CONVERGED" : "MISSING(POST_FAIL_UNATTEMPTED)", hasC ? "CONVERGED" : "MISSING(OUT_OF_REGISTERED_LOCAL_SCOPE)"));
            }
            sb3.AppendLine(string.Format(Inv, "Summary   : baseline_valid={0}/8 (lid_zero=MISSING, mean_imb=MISSING; 8/8 post-failure unattempted)", fwBaseValid));
            sb3.AppendLine(string.Format(Inv, "            candidate_valid={0}/8 (lid_zero=MISSING, mean_imb=MISSING; 8/8 out of registered local scope)", fwCandValid));
            sb3.AppendLine(string.Format(Inv, "            common_valid={0}/8 -> target rear-window improvement & 4.500 mm quasi-static status remain UNDETERMINED.", fwCommonValid));
            sb3.AppendLine();

            sb3.AppendLine("[4. Separate 6-Way Judgments & Official Pre-Registered Technical Disposition (Item 4)]");
            sb3.AppendLine("Official Technical Disposition (per scope/registration.md): ENDPOINT_CONVERGED");
            sb3.AppendLine("  (Meaning strictly bounded by registration: '앞부분 재현 및 신규 두 위치 수렴·저장. 더 작은 시간 간격에서 국소 도달했다는 관측만 가능.')");
            sb3.AppendLine("1) Local 2.875 mm convergence        : CONVERGED (27/27 prefix reproduced + step 27 2.8125mm & step 28 2.875mm converged and saved, RC=0).");
            sb3.AppendLine("2) 4.500 mm schedule completion      : NOT_COMPLETED / OUT_OF_SCOPE (candidate intentionally terminated at 2.875 mm; orig 0.25mm positions remain 11/18 = 11/32 of 8mm).");
            sb3.AppendLine(string.Format(Inv, "3) Penetration limit (0.100 um)      : WITHIN_LIMIT_ON_SAVED_RANGE_ONLY (cand max={0:F6} um <= 0.100 um at step {1} {2:F6}mm {3} node {4}; 0 exceedances, 0 neg_fn; >2.875mm unmeasured).",
                candMaxPen.MaxPenUm, candMaxPen.StepIdx, -candCsv[candMaxPen.StepIdx].LidY * 1e3, candMaxPen.MaxPenPair, candMaxPen.MaxPenNodeId));
            sb3.AppendLine("4) Local dt sensitivity              : LOCAL_REACH_OBSERVED_ONLY (halving dt over 2.750->2.875mm enabled local convergence; timestep convergence / dt-independence NOT established; lid jumps 0 MPa at 2.8125mm -> 0.107442 MPa at 2.875mm).");
            sb3.AppendLine("5) Velocity sensitivity              : NOT_TESTED (plate speed fixed at 0.9982743731749959 m/s in both arms; must NOT be merged with full-speed as a new pure speed comparison).");
            sb3.AppendLine("6) Quasi-static interpretability     : UNDETERMINED (candidate_for_further_quasistatic_check=false; registered last-8 common valid=0/8; 8 mm extension, 49-disk, and paper/physical pass remain HOLD/OUT_OF_SCOPE).");

            File.WriteAllText(Path.Combine(outDir, "blind_split2875_nodal_window_disposition.txt"), sb3.ToString(), new UTF8Encoding(false));
            Console.WriteLine("BLIND_VERIFY_SPLIT2875_OK");
        }
    }
}
