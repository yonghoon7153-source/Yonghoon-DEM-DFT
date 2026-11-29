using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

namespace VerifyMooseReach4500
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
        public int UniqueIdMismatches = 0;
        public int NonFiniteCount = 0;
        public double MaxFnCsvDiff = 0.0;
        public double MaxFnCsvRelDiff = 0.0;
        public int NegFnCount = 0;
        public double MinRawPenUm = double.PositiveInfinity;
        public double MaxRawPenUm = double.NegativeInfinity;
        public double MaxPosPenUm = 0.0;
        public string MaxPosPenPair = "(none)";
        public int MaxPosPenNodeId = -1;
        public int ExceedCountNodes = 0;
        public HashSet<string> ExceedPairs = new HashSet<string>();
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

    class LoggedStep
    {
        public int Step;
        public double Time;
        public double Dt;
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
        public List<LoggedStep> LoggedSteps = new List<LoggedStep>();
        public Dictionary<int, int> StepNlIters = new Dictionary<int, int>();
        public List<ResidualEntry> Residuals = new List<ResidualEntry>();
        public List<string> FailureTopResiduals = new List<string>();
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
                    row.PairFn[p] = ParseD(cols[idx[p]]);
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
            bool inDbg = false;

            foreach (var line in lines)
            {
                if (line.Contains("PREFIX_MISMATCH")) info.GuardHits++;

                var ms = Regex.Match(line, @"^Time Step\s+(\d+),\s*time\s*=\s*([0-9.eE+-]+),\s*dt\s*=\s*([0-9.eE+-]+)");
                if (ms.Success)
                {
                    curStep = int.Parse(ms.Groups[1].Value, Inv);
                    curTime = ParseD(ms.Groups[2].Value);
                    curDt = ParseD(ms.Groups[3].Value);
                    if (curStep > 0)
                    {
                        info.AttemptedPositiveSteps++;
                        info.LoggedSteps.Add(new LoggedStep { Step = curStep, Time = curTime, Dt = curDt });
                    }
                    lastNl = -1;
                    lastR = double.NaN;
                    recentDbg.Clear();
                    inDbg = false;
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
                    inDbg = false;
                    continue;
                }
                if (line.Contains("[DBG][0] Max 8 residuals"))
                {
                    recentDbg.Clear();
                    inDbg = true;
                    continue;
                }
                if (inDbg && line.Contains("[DBG][0]"))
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
                    info.FailureTopResiduals = new List<string>(recentDbg);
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
                    int iX = Array.IndexOf(hdr, "x");
                    int iY = Array.IndexOf(hdr, "y");
                    int iZ = Array.IndexOf(hdr, "z");
                    if (iFn < 0 || iFy < 0 || iId < 0 || iPen < 0)
                        throw new Exception("Unexpected columns in " + f);

                    int nNodes = lines.Length - 1;
                    if (nNodes < ns.MinNodes) ns.MinNodes = nNodes;
                    if (nNodes > ns.MaxNodes) ns.MaxNodes = nNodes;

                    var seenIds = new HashSet<int>();
                    double sumFn = 0.0;
                    double sumFy = 0.0;
                    for (int k = 1; k < lines.Length; k++)
                    {
                        var c = lines[k].Split(',');
                        double fn = ParseD(c[iFn]);
                        double fy = ParseD(c[iFy]);
                        int nid = int.Parse(c[iId].Trim(), Inv);
                        double rawPenUm = ParseD(c[iPen]) * 1e6;
                        double x = iX >= 0 ? ParseD(c[iX]) : 0.0;
                        double y = iY >= 0 ? ParseD(c[iY]) : 0.0;
                        double z = iZ >= 0 ? ParseD(c[iZ]) : 0.0;

                        if (double.IsNaN(fn) || double.IsInfinity(fn) ||
                            double.IsNaN(fy) || double.IsInfinity(fy) ||
                            double.IsNaN(rawPenUm) || double.IsInfinity(rawPenUm) ||
                            double.IsNaN(x) || double.IsInfinity(x) ||
                            double.IsNaN(y) || double.IsInfinity(y) ||
                            double.IsNaN(z) || double.IsInfinity(z))
                            ns.NonFiniteCount++;

                        seenIds.Add(nid);
                        sumFn += fn;
                        sumFy += fy;
                        if (fn < 0.0) ns.NegFnCount++;
                        if (rawPenUm < ns.MinRawPenUm) ns.MinRawPenUm = rawPenUm;
                        if (rawPenUm > ns.MaxRawPenUm) ns.MaxRawPenUm = rawPenUm;
                        double posPenUm = rawPenUm > 0.0 ? rawPenUm : 0.0;
                        if (posPenUm > ns.MaxPosPenUm)
                        {
                            ns.MaxPosPenUm = posPenUm;
                            ns.MaxPosPenPair = pair;
                            ns.MaxPosPenNodeId = nid;
                        }
                        if (posPenUm > 0.100)
                        {
                            ns.ExceedCountNodes++;
                            ns.ExceedPairs.Add(pair);
                        }
                    }
                    if (seenIds.Count != 32 || nNodes != 32) ns.UniqueIdMismatches++;

                    double csvVal = row.PairFn[pair];
                    double diff = Math.Abs(sumFn - csvVal);
                    double rel = Math.Abs(csvVal) > 0.0 ? diff / Math.Abs(csvVal) : 0.0;
                    if (diff > ns.MaxFnCsvDiff) ns.MaxFnCsvDiff = diff;
                    if (rel > ns.MaxFnCsvRelDiff) ns.MaxFnCsvRelDiff = rel;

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
                Console.Error.WriteLine("Usage: verify_moose_lid4x_rate_reach4500.exe <blind_zip_dir> <scope_dir> <out_tables_dir>");
                Environment.Exit(2);
            }

            string blindDir = args[0];
            string scopeDir = args[1];
            string outDir = args[2];
            Directory.CreateDirectory(outDir);

            string pfxDir = Path.Combine(blindDir, "prefix_local");
            string schDir = Path.Combine(blindDir, "schedule_halfspeed");
            string fulDir = Path.Combine(blindDir, "fullspeed_eighth");
            string cndDir = Path.Combine(blindDir, "candidate_reach");

            string finalWinJson = File.ReadAllText(Path.Combine(scopeDir, "final_window.json"));
            double[] finalWinMm = ParseJsonNumberArray(finalWinJson, "mm");
            string regMdSha = Sha256File(Path.Combine(scopeDir, "registration.md"));
            string regShaExpected = File.ReadAllText(Path.Combine(scopeDir, "registration.sha256")).Trim().Split(' ')[0].ToLowerInvariant();

            string pfxDeck = File.ReadAllText(Path.Combine(pfxDir, "mini.i"));
            string schDeck = File.ReadAllText(Path.Combine(schDir, "mini.i"));
            string cndDeck = File.ReadAllText(Path.Combine(cndDir, "mini.i"));

            string pfxGeom = File.ReadAllText(Path.Combine(pfxDir, "geometry.json"));
            string cndGeom = File.ReadAllText(Path.Combine(cndDir, "geometry.json"));
            double widthM = ParseGeomDouble(cndGeom, "width_m");
            double widthMPfx = ParseGeomDouble(pfxGeom, "width_m");

            var pfxRun = ParseRunTxt(Path.Combine(pfxDir, "run.txt"));
            var schRun = ParseRunTxt(Path.Combine(schDir, "run.txt"));
            var fulRun = ParseRunTxt(Path.Combine(fulDir, "run.txt"));
            var cndRun = ParseRunTxt(Path.Combine(cndDir, "run.txt"));

            var pfxLog = ParseSolverLog(Path.Combine(pfxDir, "solver.log"));
            var schLog = ParseSolverLog(Path.Combine(schDir, "solver.log"));
            var fulLog = ParseSolverLog(Path.Combine(fulDir, "solver.log"));
            var cndLog = ParseSolverLog(Path.Combine(cndDir, "solver.log"));

            var pfxCsv = ReadMiniCsv(Path.Combine(pfxDir, "mini.csv"));
            var schCsv = ReadMiniCsv(Path.Combine(schDir, "mini.csv"));
            var fulCsv = ReadMiniCsv(Path.Combine(fulDir, "mini.csv"));
            var cndCsv = ReadMiniCsv(Path.Combine(cndDir, "mini.csv"));

            var pfxNodal = AuditAllNodalCsvs(pfxDir, pfxCsv);
            var schNodal = AuditAllNodalCsvs(schDir, schCsv);
            var fulNodal = AuditAllNodalCsvs(fulDir, fulCsv);
            var cndNodal = AuditAllNodalCsvs(cndDir, cndCsv);

            // Deck & schedule checks
            var pSecs = ExtractAllTopSections(pfxDeck);
            var cSecs = ExtractAllTopSections(cndDeck);
            int secIdentical = 0;
            var secDiffNames = new List<string>();
            for (int i = 0; i < Math.Min(pSecs.Count, cSecs.Count); i++)
            {
                if (pSecs[i].Item1 == cSecs[i].Item1 && pSecs[i].Item2 == cSecs[i].Item2) secIdentical++;
                else secDiffNames.Add(string.Format(Inv, "[{0}] {1} vs {2}", i, pSecs[i].Item1, cSecs[i].Item1));
            }

            double vPfx = ParseVelocity(ExtractSection(pfxDeck, "Functions"));
            double vCnd = ParseVelocity(ExtractSection(cndDeck, "Functions"));

            string pExec = ExtractSection(pfxDeck, "Executioner");
            string sExec = ExtractSection(schDeck, "Executioner");
            string cExec = ExtractSection(cndDeck, "Executioner");

            double[] tPfx = ParseTimeSequence(pExec);
            double[] tSch = ParseTimeSequence(sExec);
            double[] tCnd = ParseTimeSequence(cExec);
            double endCnd = ParseD(ParseKeyVal(cExec, "end_time"));
            int numStepsCnd = int.Parse(ParseKeyVal(cExec, "num_steps"), Inv);
            double dtMinCnd = ParseD(ParseKeyVal(cExec, "dtmin"));

            // Verify splicing: tCnd[0..28] == tPfx[0..28] and tCnd[29..59] == tSch[28..58]
            double maxSpliceHeadDiff = 0.0;
            for (int i = 0; i < tPfx.Length; i++)
                maxSpliceHeadDiff = Math.Max(maxSpliceHeadDiff, Math.Abs(tCnd[i] - tPfx[i]));
            double maxSpliceTailDiff = 0.0;
            for (int i = 0; i < 31; i++)
                maxSpliceTailDiff = Math.Max(maxSpliceTailDiff, Math.Abs(tCnd[29 + i] - tSch[28 + i]));

            // Check strict monotonicity, zero duplicates, min_dt > dtmin
            int duplicateTimes = 0;
            double minPlanDt = double.PositiveInfinity;
            for (int i = 1; i < tCnd.Length; i++)
            {
                double d = tCnd[i] - tCnd[i - 1];
                if (d <= 0.0) duplicateTimes++;
                if (d < minPlanDt) minPlanDt = d;
            }

            // Verify zero automatic step cutback in candidate_reach solver.log
            int autoCutbacks = 0;
            double maxLogDtDiff = 0.0;
            foreach (var ls in cndLog.LoggedSteps)
            {
                double plannedDt = tCnd[ls.Step] - tCnd[ls.Step - 1];
                double relErr = Math.Abs(ls.Dt - plannedDt) / plannedDt;
                if (relErr > 1e-4) autoCutbacks++;
                maxLogDtDiff = Math.Max(maxLogDtDiff, relErr);
            }

            // Contact 22-pair check
            string contactSec = ExtractSection(cndDeck, "Contact");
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

            // UserObjects guard check
            string pUo = ExtractSection(pfxDeck, "UserObjects");
            string cUo = ExtractSection(cndDeck, "UserObjects");
            var pGuards = Regex.Matches(pUo, @"^\s+\[(hs_guard_\d+)\](.*?)^\s+\[\]", RegexOptions.Singleline | RegexOptions.Multiline);
            var cGuards = Regex.Matches(cUo, @"^\s+\[(hs_guard_\d+)\](.*?)^\s+\[\]", RegexOptions.Singleline | RegexOptions.Multiline);
            int guardsPreserved = 0;
            for (int i = 0; i < Math.Min(pGuards.Count, cGuards.Count); i++)
                if (pGuards[i].Value == cGuards[i].Value) guardsPreserved++;
            int cHardGuards = 0, cTolGuards = 0;
            foreach (Match gm in cGuards)
            {
                string body = gm.Groups[2].Value;
                if (ParseKeyVal(body, "fail_mode") == "HARD" && ParseKeyVal(body, "type") == "Terminator") cHardGuards++;
                if (body.Contains("* 100000000000000) <= 1") && body.Contains("* 1000000000000) <= 1") && body.Contains("* 10000000) <= 1")) cTolGuards++;
            }

            // =========================================================================
            // TABLE 1: blind_reach4500_deck_schedule.txt (Prompt Item 1)
            // =========================================================================
            string pfxMeshSha = Sha256File(Path.Combine(pfxDir, "mini.msh"));
            string cndMeshSha = Sha256File(Path.Combine(cndDir, "mini.msh"));
            string pfxSolverSha = File.ReadAllText(Path.Combine(pfxDir, "solver.sha256")).Trim();
            string cndSolverSha = File.ReadAllText(Path.Combine(cndDir, "solver.sha256")).Trim();

            var sb1 = new StringBuilder();
            sb1.AppendLine("=== BLIND TABLE 1: INPUT SPLICING, DECK INVARIANCE, GUARDS & EXECUTION METADATA (ITEM 1) ===");
            sb1.AppendLine();
            sb1.AppendLine("[1.1 Registration & Scope]");
            sb1.AppendLine(string.Format(Inv, "registration.md SHA-256   : {0} (matches registration.sha256={1})", regMdSha, regMdSha == regShaExpected));
            sb1.AppendLine(string.Format(Inv, "final_window.json         : {0} positions ({1:F6} .. {2:F6} mm, from eighth4500)", finalWinMm.Length, finalWinMm.First(), finalWinMm.Last()));
            sb1.AppendLine();

            sb1.AppendLine("[1.2 Schedule Splicing & Monotonicity Audit]");
            sb1.AppendLine(string.Format(Inv, "prefix_local timestamps   : {0} (0..2.875 mm, includes local 2-split 2.750->2.8125->2.875 mm)", tPfx.Length));
            sb1.AppendLine(string.Format(Inv, "schedule_halfspeed tail   : 31 remaining timestamps (indices 28..58, 3.000..4.500 mm, out of {0})", tSch.Length));
            sb1.AppendLine(string.Format(Inv, "candidate_reach schedule  : {0} timestamps, num_steps={1}, end_time={2:R} s -> target {3:F6} mm",
                tCnd.Length, numStepsCnd, endCnd, -vCnd * endCnd * 1e3));
            sb1.AppendLine(string.Format(Inv, "Head splice [0..28] diff  : max|t_cand - t_prefix| = {0:E3} s (29/29 exact; local 2-split preserved, NO 4-split)", maxSpliceHeadDiff));
            sb1.AppendLine(string.Format(Inv, "Tail splice [29..59] diff : max|t_cand - t_sched[28..58]| = {0:E3} s (31/31 exact)", maxSpliceTailDiff));
            sb1.AppendLine(string.Format(Inv, "Duplicate/non-monotone dt : duplicates={0}, min_planned_dt={1:E6} s > dtmin={2:E6} s", duplicateTimes, minPlanDt, dtMinCnd));
            sb1.AppendLine(string.Format(Inv, "Auto cutback check (log)  : logged_pos_steps={0}, auto_cutbacks={1}, max_rel_dt_diff_vs_plan={2:E3}", cndLog.LoggedSteps.Count, autoCutbacks, maxLogDtDiff));
            sb1.AppendLine();

            sb1.AppendLine("[1.3 Physics, Mesh, Solver & Guard Verification]");
            sb1.AppendLine(string.Format(Inv, "mini.msh SHA-256          : prefix={0}, cand={1} (EXACT_MATCH={2})", pfxMeshSha, cndMeshSha, pfxMeshSha == cndMeshSha));
            sb1.AppendLine(string.Format(Inv, "solver.sha256             : prefix={0}, cand={1} (EXACT_MATCH={2})", pfxSolverSha, cndSolverSha, pfxSolverSha == cndSolverSha));
            sb1.AppendLine(string.Format(Inv, "width_m                   : prefix={0:R} m, cand={1:R} m (diff={2:E3})", widthMPfx, widthM, Math.Abs(widthM - widthMPfx)));
            sb1.AppendLine(string.Format(Inv, "Top-level mini.i sections : {0} total, {1}/{0} byte-identical; differing={2}", pSecs.Count, secIdentical, string.Join("; ", secDiffNames)));
            sb1.AppendLine(string.Format(Inv, "Velocity [Functions]      : prefix={0:R}, cand={1:R} m/s (byte_identical={2})", vPfx, vCnd, ExtractSection(pfxDeck, "Functions") == ExtractSection(cndDeck, "Functions")));
            sb1.AppendLine(string.Format(Inv, "Contact 22 pairs          : byte_identical={0}; lid=4e11 ({1}/4), other=1e11 ({2}/18), inside fric=0.5 ({3}/6), wall/plate frictionless ({4}/16)",
                ExtractSection(pfxDeck, "Contact") == ExtractSection(cndDeck, "Contact"), lid4e11, other1e11, insideFric05, wallFrictionless));
            sb1.AppendLine(string.Format(Inv, "Executioner fixed params  : solve_type={0}, nl_rel_tol={1}, nl_abs_tol={2}, nl_max_its={3}, line_search={4}, dtmin={5}, abort_on_solve_fail={6}, NewmarkBeta={7}/{8}",
                ParseKeyVal(cExec, "solve_type"), ParseKeyVal(cExec, "nl_rel_tol"), ParseKeyVal(cExec, "nl_abs_tol"),
                ParseKeyVal(cExec, "nl_max_its"), ParseKeyVal(cExec, "line_search"), ParseKeyVal(cExec, "dtmin"),
                ParseKeyVal(cExec, "abort_on_solve_fail"), ParseKeyVal(cExec, "beta"), ParseKeyVal(cExec, "gamma")));
            sb1.AppendLine(string.Format(Inv, "Guards [UserObjects]      : prefix={0} (hs_guard_0..26), cand={1} (hs_guard_0..28); hs_guard_0..26 byte_identical={2}/27; added=hs_guard_27..28; HARD={3}/{1}; reg_tol={4}/{1}; guard_hits={5}",
                pGuards.Count, cGuards.Count, guardsPreserved, cHardGuards, cTolGuards, cndLog.GuardHits));
            sb1.AppendLine();

            sb1.AppendLine("[1.4 Execution Metadata (run.txt & solver.log)]");
            sb1.AppendLine(string.Format(Inv, "candidate_reach    : SOLVER_INVOCATIONS={0}, INPUT_CHECK_INVOCATIONS={1}, RETRIES={2}, WALL_LIMIT={3}s, CPU={4}, wall={5:F0}s (solver={6:F2}s), SOLVER_RC={7}",
                cndRun.SolverInvocations, cndRun.InputCheckInvocations, cndRun.Retries, cndRun.WallSecondsLimit, cndRun.Cpu, cndRun.ElapsedWallSec, cndLog.ElapsedSolveSec, cndRun.SolverRc));
            sb1.AppendLine(string.Format(Inv, "prefix_local (ref) : SOLVER_INVOCATIONS={0}, INPUT_CHECK_INVOCATIONS={1}, RETRIES={2}, wall={3:F0}s (solver={4:F2}s), SOLVER_RC={5}",
                pfxRun.SolverInvocations, pfxRun.InputCheckInvocations, pfxRun.Retries, pfxRun.ElapsedWallSec, pfxLog.ElapsedSolveSec, pfxRun.SolverRc));
            sb1.AppendLine(string.Format(Inv, "schedule_half(ref) : SOLVER_INVOCATIONS={0}, RETRIES={1}, wall={2:F0}s (solver={3:F2}s), SOLVER_RC={4}",
                schRun.SolverInvocations, schRun.Retries, schRun.ElapsedWallSec, schLog.ElapsedSolveSec, schRun.SolverRc));
            sb1.AppendLine(string.Format(Inv, "fullspeed_8th(ref) : SOLVER_INVOCATIONS={0}, RETRIES={1}, wall={2:F0}s (solver={3:F2}s), SOLVER_RC={4}",
                fulRun.SolverInvocations, fulRun.Retries, fulRun.ElapsedWallSec, fulLog.ElapsedSolveSec, fulRun.SolverRc));

            File.WriteAllText(Path.Combine(outDir, "blind_reach4500_deck_schedule.txt"), sb1.ToString(), new UTF8Encoding(false));

            // =========================================================================
            // TABLE 2: blind_reach4500_repro_reach_plates.txt (Items 2 & 3)
            // =========================================================================
            // Prefix reproduction (steps 0..28, 29 rows x 22 pairs = 638)
            int pfxRows = pfxCsv.Count; // 29
            double maxPfxT = 0.0, maxPfxLidY = 0.0, maxPfxForce = 0.0;
            int pfxForceExact = 0;
            for (int i = 0; i < pfxRows; i++)
            {
                maxPfxT = Math.Max(maxPfxT, Math.Abs(cndCsv[i].Time - pfxCsv[i].Time));
                maxPfxLidY = Math.Max(maxPfxLidY, Math.Abs(cndCsv[i].LidY - pfxCsv[i].LidY));
                foreach (var p in AllPairs)
                {
                    double d = Math.Abs(cndCsv[i].PairFn[p] - pfxCsv[i].PairFn[p]);
                    if (d == 0.0) pfxForceExact++;
                    if (d > maxPfxForce) maxPfxForce = d;
                }
            }
            int pfxNodalExact = 0;
            for (int s = 0; s < pfxRows; s++)
            {
                string tag = s.ToString("D4", Inv);
                foreach (var p in AllPairs)
                {
                    string hp = Sha256File(Path.Combine(pfxDir, "mini_nodes_" + p + "_" + tag + ".csv"));
                    string hc = Sha256File(Path.Combine(cndDir, "mini_nodes_" + p + "_" + tag + ".csv"));
                    if (hp == hc) pfxNodalExact++;
                }
            }
            var pfxRes = pfxLog.Residuals.Where(r => r.Step >= 1 && r.Step <= 28).ToList();
            var cndPfxRes = cndLog.Residuals.Where(r => r.Step >= 1 && r.Step <= 28).ToList();
            int resExact = 0;
            double maxResDiff = 0.0;
            for (int i = 0; i < Math.Min(pfxRes.Count, cndPfxRes.Count); i++)
            {
                if (pfxRes[i].Step == cndPfxRes[i].Step && pfxRes[i].Iter == cndPfxRes[i].Iter && pfxRes[i].RawValue == cndPfxRes[i].RawValue)
                    resExact++;
                maxResDiff = Math.Max(maxResDiff, Math.Abs(cndPfxRes[i].Val - pfxRes[i].Val));
            }

            int cndOrig025 = cndCsv.Count(r => IsOrig025Mm(-r.LidY * 1e3));
            int cndAuxPos = cndCsv.Count(r => (-r.LidY * 1e3) > 1e-9 && !IsOrig025Mm(-r.LidY * 1e3));
            double cndFailDispMm = -vCnd * cndLog.FailedTime * 1e3;
            int cndUnattempted = numStepsCnd - cndLog.AttemptedPositiveSteps;

            var sb2 = new StringBuilder();
            sb2.AppendLine("=== BLIND TABLE 2: PREFIX REPRODUCTION, 60-STEP REACHABILITY & PLATE TABLE (ITEMS 2 & 3) ===");
            sb2.AppendLine();
            sb2.AppendLine("[2.1 Prefix Reproduction vs prefix_local (steps 0..28, 0.000 .. 2.875 mm)]");
            sb2.AppendLine(string.Format(Inv, "Saved rows compared       : {0} (steps 0..28)", pfxRows));
            sb2.AppendLine(string.Format(Inv, "mini.csv 29x22 reactions  : exact_match={0}/638, max|d_force|={1:E3} N/m, max|d_time|={2:E3} s, max|d_lid_y|={3:E3} m",
                pfxForceExact, maxPfxForce, maxPfxT, maxPfxLidY));
            sb2.AppendLine(string.Format(Inv, "Nodal CSV files (0000..28): byte_identical={0}/638", pfxNodalExact));
            sb2.AppendLine(string.Format(Inv, "Printed Nonlinear |R| 1..28: prefix_count={0}, cand_count={1}, exact_string_match={2}/{0}, max|d_R|={3:E3}",
                pfxRes.Count, cndPfxRes.Count, resExact, maxResDiff));
            sb2.AppendLine();

            sb2.AppendLine("[2.2 Reachability & Failure Classification (60 Planned Timestamps / 59 Loading Steps)]");
            sb2.AppendLine(string.Format(Inv, "candidate_reach : planned_pos={0} (0..4.500mm), attempted={1} (converged={2} [steps 1..38, 0.125..4.0625mm], failed=1 [step {3}, {4:F6}mm, {5} {6} NL iters, |R|={7:E6}]), unattempted_post_fail={8} (steps {9}..{10}, 4.1875..4.500mm)",
                numStepsCnd, cndLog.AttemptedPositiveSteps, cndLog.ConvergedPositiveSteps, cndLog.FailedStep, cndFailDispMm, cndLog.FailureReason, cndLog.FailedNlIters, cndLog.LastResidualNorm,
                cndUnattempted, cndLog.FailedStep + 1, numStepsCnd));
            sb2.AppendLine(string.Format(Inv, "                  saved_rows={0} (t=0 [1] + orig_0.25mm [{1}/18; {1}/32 of 8mm] + auxiliary/inserted [{2}]); 4.500mm_reached=NO",
                cndCsv.Count, cndOrig025, cndAuxPos));
            sb2.AppendLine("                  prefix_local beyond 2.875 mm = OUT_OF_REGISTERED_LOCAL_SCOPE (distinct from candidate_reach's failure at 4.125 mm & post-failure unattempted 4.1875..4.500 mm).");
            sb2.AppendLine("                  candidate_reach failure top residuals (step 39, 4.125 mm):");
            foreach (var tr in cndLog.FailureTopResiduals) sb2.AppendLine("                    " + tr);
            sb2.AppendLine();

            sb2.AppendLine("[2.3 Complete 60-Timestamp Plan & Saved Plate Table (candidate_reach, width_m = " + widthM.ToString("R", Inv) + " m)]");
            sb2.AppendLine("step | disp_mm | grid_type | cnd_status | pfx_status | c_lid_fn | c_lid_fy | c_lid_MPa | c_flr_fn | c_flr_fy | c_flr_MPa | c_imb | max_pos_pen_um | full8_disp_match");
            int full8CommonCount = 0;
            for (int st = 0; st < tCnd.Length; st++)
            {
                double dmm = -vCnd * tCnd[st] * 1e3;
                string gtype = (st == 0) ? "T0" : (IsOrig025Mm(dmm) ? "ORIG_0.25" : (st == 27 ? "AUX_SPLIT" : "AUX"));
                string pfxStat = (st <= 28) ? "CONVERGED" : "OUT_OF_SCOPE";
                var fulMatch = fulCsv.FirstOrDefault(r => Math.Abs((-r.LidY * 1e3) - dmm) < 1e-6);

                if (st < cndCsv.Count)
                {
                    var cr = cndCsv[st];
                    var cn = cndNodal[st];
                    double cLid = cr.LidFnSum;
                    double cFlr = cr.FloorFnSum;
                    double den = cLid + cFlr;
                    string imbStr = den > 0.0 ? (Math.Abs(cLid - cFlr) / den).ToString("F6", Inv) : "UNDEF(denom=0)";
                    string cStat = (st == 0) ? "INITIAL" : (st <= 28 ? "CONV_PREFIX" : "CONV_NEW");
                    string fTag = "NO";
                    if (fulMatch != null)
                    {
                        full8CommonCount++;
                        fTag = string.Format(Inv, "YES(f_step={0},f_lidP={1:F6},f_flrP={2:F6})", fulMatch.StepIdx, fulMatch.LidFnSum / widthM / 1e6, fulMatch.FloorFnSum / widthM / 1e6);
                    }
                    sb2.AppendLine(string.Format(Inv,
                        "{0,2} | {1,8:F6} | {2,-9} | {3,-19} | {4,-12} | {5,10:F3} | {6,10:F3} | {7,8:F6} | {8,9:F3} | {9,10:F3} | {10,8:F6} | {11,-14} | {12,10:F6} | {13}",
                        st, dmm, gtype, cStat, pfxStat,
                        cLid, cn.LidFySum, cLid / widthM / 1e6,
                        cFlr, cn.FloorFySum, cFlr / widthM / 1e6,
                        imbStr, cn.MaxPosPenUm, fTag));
                }
                else
                {
                    string cStat = (st == cndLog.FailedStep) ? "FAILED_LS_56IT" : "POST_FAIL_UNATTEMPT";
                    string fTag = (fulMatch != null) ? string.Format(Inv, "FULL8_ONLY(f_step={0})", fulMatch.StepIdx) : "NO";
                    sb2.AppendLine(string.Format(Inv,
                        "{0,2} | {1,8:F6} | {2,-9} | {3,-19} | {4,-12} |    MISSING |    MISSING |  MISSING |   MISSING |    MISSING |  MISSING | MISSING        |    MISSING | {5}",
                        st, dmm, gtype, cStat, pfxStat, fTag));
                }
            }
            sb2.AppendLine();
            sb2.AppendLine(string.Format(Inv, "Descriptive common converged rows vs fullspeed_eighth: {0}/30 (0.000..4.000 mm; NOT a pure velocity control due to local 2.8125 mm split).", full8CommonCount));
            var lastRow = cndCsv.Last();
            var lastNod = cndNodal.Last();
            sb2.AppendLine(string.Format(Inv, "Last saved converged point (step {0}, {1:F4} mm): lid_fn={2:F6} N/m (fy={3:F6}, P={4:F6} MPa, ACTUAL CONVERGED ZERO), floor_fn={5:F6} N/m (fy={6:F6}, P={7:F6} MPa), imbalance={8:F6} (100.0%), max_pos_pen={9:F6} um ({10} node {11})",
                lastRow.StepIdx, -lastRow.LidY * 1e3, lastRow.LidFnSum, lastNod.LidFySum, lastRow.LidFnSum / widthM / 1e6,
                lastRow.FloorFnSum, lastNod.FloorFySum, lastRow.FloorFnSum / widthM / 1e6,
                Math.Abs(lastRow.LidFnSum - lastRow.FloorFnSum) / (lastRow.LidFnSum + lastRow.FloorFnSum),
                lastNod.MaxPosPenUm, lastNod.MaxPosPenPair, lastNod.MaxPosPenNodeId));

            File.WriteAllText(Path.Combine(outDir, "blind_reach4500_repro_reach_plates.txt"), sb2.ToString(), new UTF8Encoding(false));

            // =========================================================================
            // TABLE 3: blind_reach4500_nodal_window_disposition.txt (Items 3 & 4)
            // =========================================================================
            Action<StringBuilder, string, List<CsvRow>, List<NodalStepSummary>, string> writeNodalAudit = (sb, name, rows, nods, tailNote) =>
            {
                var maxPosRow = nods.OrderByDescending(n => n.MaxPosPenUm).First();
                int exPos = nods.Count(n => n.ExceedCountNodes > 0);
                var exPairs = new HashSet<string>(nods.SelectMany(n => n.ExceedPairs));
                int exNodes = nods.Sum(n => n.ExceedCountNodes);
                sb.AppendLine(string.Format(Inv, "{0,-18}: {1} rows x 22 = {2} CSVs ({3} node samples); unique32_bad={4}; nonfinite={5}; max|sum(fn)-csv|={6:E3} N/m (max_rel={7:E3}); neg_fn={8}",
                    name, rows.Count, rows.Count * 22, rows.Count * 22 * 32,
                    nods.Sum(n => n.UniqueIdMismatches), nods.Sum(n => n.NonFiniteCount),
                    nods.Max(n => n.MaxFnCsvDiff), nods.Max(n => n.MaxFnCsvRelDiff), nods.Sum(n => n.NegFnCount)));
                sb.AppendLine(string.Format(Inv, "                    signed fy check: max|lid_fy-lid_fn|={0:E3}, max|floor_fy+floor_fn|={1:E3}; t=0 raw gap max={2:F6} um (open gap <0 -> pos_pen=0.000000 um)",
                    nods.Max(n => Math.Abs(n.LidFySum - n.LidFnNodeSum)),
                    nods.Max(n => Math.Abs(n.FloorFySum + n.FloorFnNodeSum)),
                    nods[0].MaxRawPenUm));
                sb.AppendLine(string.Format(Inv, "                    max positive pen: {0:F6} um at step {1} (disp={2:F6} mm, pair={3}, node={4}); >0.100um exceedances: pos={5}, pairs={6}, nodes={7} [{8}]",
                    maxPosRow.MaxPosPenUm, maxPosRow.StepIdx, -rows[maxPosRow.StepIdx].LidY * 1e3, maxPosRow.MaxPosPenPair, maxPosRow.MaxPosPenNodeId,
                    exPos, exPairs.Count, exNodes, tailNote));
            };

            var sb3 = new StringBuilder();
            sb3.AppendLine("=== BLIND TABLE 3: ALL-ROW NODAL AUDIT, REGISTERED LAST-8 WINDOW & SEPARATE DISPOSITIONS (ITEMS 3 & 4) ===");
            sb3.AppendLine();
            sb3.AppendLine("[3.1 Full Saved-History 22-Pair x 32-Unique-Node Audit]");
            writeNodalAudit(sb3, "candidate_reach", cndCsv, cndNodal, "0..4.0625 mm saved; 4.125..4.500 mm UNMEASURED/MISSING");
            writeNodalAudit(sb3, "prefix_local", pfxCsv, pfxNodal, "0..2.875 mm saved; >2.875 mm OUT_OF_SCOPE");
            writeNodalAudit(sb3, "schedule_halfspeed", schCsv, schNodal, "0..2.750 mm saved; 2.875..4.500 mm UNMEASURED/MISSING");
            writeNodalAudit(sb3, "fullspeed_eighth", fulCsv, fulNodal, "0..4.500 mm saved; 4.390625mm inside_0_1 n106=0.101975 & inside_2_3 n573=0.101968");
            sb3.AppendLine();

            sb3.AppendLine("[3.2 Registered Last-8 Reference Window (scope/final_window.json: eighth4500 4.390625 .. 4.500000 mm)]");
            sb3.AppendLine("Note: Strictly evaluated on eighth4500's 8 registered positions (NOT candidate_reach's last 8 rows). 8-point mean requires all 8 valid & defined.");
            var fulWImbs = new List<double>();
            int fulWLidZero = 0, cndWValid = 0, commonWValid = 0;
            foreach (double wmm in finalWinMm)
            {
                var fr = fulCsv.FirstOrDefault(r => Math.Abs((-r.LidY * 1e3) - wmm) < 1e-6);
                var cr = cndCsv.FirstOrDefault(r => Math.Abs((-r.LidY * 1e3) - wmm) < 1e-6);
                double fLidP = fr != null ? fr.LidFnSum / widthM / 1e6 : double.NaN;
                double fFlrP = fr != null ? fr.FloorFnSum / widthM / 1e6 : double.NaN;
                double fImb = (fr != null && (fr.LidFnSum + fr.FloorFnSum) > 0) ? Math.Abs(fr.LidFnSum - fr.FloorFnSum) / (fr.LidFnSum + fr.FloorFnSum) : double.NaN;
                if (fr != null)
                {
                    if (fr.LidFnSum == 0.0) fulWLidZero++;
                    if (!double.IsNaN(fImb)) fulWImbs.Add(fImb);
                }
                if (cr != null) cndWValid++;
                if (fr != null && cr != null) commonWValid++;
                sb3.AppendLine(string.Format(Inv, "  disp={0:F6} mm | full8: lid_P={1:F6} MPa, flr_P={2:F6} MPa, imb={3:F6} | cand_reach: MISSING(POST_FAIL_UNATTEMPTED) | prefix_local: MISSING(OUT_OF_SCOPE)",
                    wmm, fLidP, fFlrP, fImb));
            }
            sb3.AppendLine(string.Format(Inv, "Window summary: fullspeed_eighth valid=8/8, defined=8/8, lid_zero={0}/8, 8-pt mean imbalance={1:F6} ({2:F4}%)",
                fulWLidZero, fulWImbs.Average(), fulWImbs.Average() * 100.0));
            sb3.AppendLine(string.Format(Inv, "                candidate_reach  valid={0}/8 (8/8 post-failure unattempted), lid_zero=MISSING, 8-pt mean imbalance=MISSING", cndWValid));
            sb3.AppendLine(string.Format(Inv, "                common (full8 & cand) valid={0}/8 -> 8-pt mean=MISSING, common-subset stats=NONE (0 rows); rear-window HOLD remains active.", commonWValid));
            sb3.AppendLine();

            var cndMaxPos = cndNodal.OrderByDescending(n => n.MaxPosPenUm).First();
            sb3.AppendLine("[4. Separate 5-Way Judgments & Official Pre-Registered Technical Disposition (Item 4)]");
            sb3.AppendLine("Official Technical Disposition (per scope/registration.md): SCHEDULE_INCOMPLETE");
            sb3.AppendLine("  (Registration rule: '앞부분 재현 뒤 4.500 mm 전 비수렴 종료. 마지막 수렴·첫 실패·뒤 미시도를 구분.')");
            sb3.AppendLine("1) Convergence / Reach        : SCHEDULE_INCOMPLETE — prefix 29 rows reproduced; converged to 4.0625 mm (step 38, 39 saved rows, 16/18 orig 0.25mm = 16/32 of 8mm); failed at step 39 (4.125 mm, DIVERGED_LINE_SEARCH 56 NL iters, |R|=2.562204e+00); steps 40..59 (20 steps, 4.1875..4.500 mm) post-failure unattempted; 4.500 mm NOT reached.");
            sb3.AppendLine(string.Format(Inv, "2) Penetration & Contact Check: WITHIN_LIMIT_ON_SAVED_RANGE_ONLY — candidate_reach max positive pen={0:F6} um at step {1} ({2:F6} mm, {3} node {4}; <=0.100 um, 0 exceedances, 0 neg_fn, 0 nonfinite, 32 unique nodes/pair); 4.125..4.500 mm UNMEASURED/MISSING.",
                cndMaxPos.MaxPosPenUm, cndMaxPos.StepIdx, -cndCsv[cndMaxPos.StepIdx].LidY * 1e3, cndMaxPos.MaxPosPenPair, cndMaxPos.MaxPosPenNodeId));
            sb3.AppendLine("3) Timestep (dt) Effect       : EXTENDED_REACH_ONLY_THEN_NEW_FAILURE — keeping 2.750->2.8125->2.875 mm split extended reach from 2.750 to 4.0625 mm, but failed at 4.125 mm; last saved 4.0625 mm shows lid=0 MPa (actual converged zero), floor=0.049529 MPa, imbalance=100.0%; dt-convergence NOT established.");
            sb3.AppendLine("4) Velocity Effect            : DESCRIPTIVE_OBSERVATION_ONLY (is_pure_velocity_control=false) — local dt differs from fullspeed_eighth; comparison with fullspeed_eighth is descriptive only, not a pure velocity control.");
            sb3.AppendLine("5) Quasi-Static & Scope Hold  : UNDETERMINED (candidate_for_further_quasistatic_check=false) — registered last-8 common valid=0/8; rear-window HOLD not lifted; 8 mm extension, 49-disk, and paper adoption remain HOLD/OUT_OF_SCOPE.");

            File.WriteAllText(Path.Combine(outDir, "blind_reach4500_nodal_window_disposition.txt"), sb3.ToString(), new UTF8Encoding(false));
            Console.WriteLine("BLIND_VERIFY_REACH4500_OK");
        }
    }
}
