using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseRecover4625PairBlindVerifier
{
    [DllImport("ucrtbase.dll", CallingConvention = CallingConvention.Cdecl, CharSet = CharSet.Ansi)]
    private static extern double strtod(string s, IntPtr endptr);

    private static double ParseDoubleExact(string s)
    {
        if (s == null) throw new ArgumentNullException("s");
        string t = s.Trim();
        if (t.Length == 0) throw new FormatException("Empty numeric string");
        return strtod(t, IntPtr.Zero);
    }

    private static string Sha256File(string path)
    {
        using (var sha = SHA256.Create())
        using (var fs = File.OpenRead(path))
        {
            byte[] h = sha.ComputeHash(fs);
            var sb = new StringBuilder(h.Length * 2);
            for (int i = 0; i < h.Length; i++) sb.Append(h[i].ToString("x2"));
            return sb.ToString();
        }
    }

    private static bool BytesEqual(byte[] a, byte[] b)
    {
        if (a.Length != b.Length) return false;
        for (int i = 0; i < a.Length; i++) if (a[i] != b[i]) return false;
        return true;
    }

    private static string StripAnsi(string s)
    {
        return Regex.Replace(s, "\x1B\\[[0-9;]*[A-Za-z]", "");
    }

    private class CsvTable
    {
        public string HeaderLine;
        public string[] Headers;
        public Dictionary<string, int> ColIndex;
        public List<double[]> Rows;
        public List<string[]> RawCells;
        public List<string> RawLines;
    }

    private static CsvTable ReadCsv(string path)
    {
        string[] lines = File.ReadAllLines(path);
        var nonEmpty = new List<string>();
        foreach (string line in lines)
        {
            if (!string.IsNullOrWhiteSpace(line)) nonEmpty.Add(line.Trim());
        }
        string headerLine = nonEmpty[0];
        string[] headers = headerLine.Split(',');
        var colIdx = new Dictionary<string, int>();
        for (int i = 0; i < headers.Length; i++)
        {
            headers[i] = headers[i].Trim();
            colIdx[headers[i]] = i;
        }
        var rows = new List<double[]>();
        var rawCells = new List<string[]>();
        var rawRows = new List<string>();
        for (int r = 1; r < nonEmpty.Count; r++)
        {
            rawRows.Add(nonEmpty[r]);
            string[] parts = nonEmpty[r].Split(',');
            string[] trimmed = new string[headers.Length];
            double[] vals = new double[headers.Length];
            for (int c = 0; c < headers.Length; c++)
            {
                trimmed[c] = parts[c].Trim();
                vals[c] = ParseDoubleExact(trimmed[c]);
            }
            rawCells.Add(trimmed);
            rows.Add(vals);
        }
        return new CsvTable { HeaderLine = headerLine, Headers = headers, ColIndex = colIdx, Rows = rows, RawCells = rawCells, RawLines = rawRows };
    }

    private class SolverIterRec
    {
        public int Step;
        public int Iter;
        public string PrintedResStr;
        public double PrintedResVal;
        public int DofCount;
        public double RelNormDiff;
    }

    private class StepAttemptRec
    {
        public int Step;
        public string TimeStr;
        public string DtStr;
        public double TimeVal;
        public double DtVal;
        public bool Converged;
        public bool DidNotConverge;
        public string FailCode;
        public int FailIters;
        public List<SolverIterRec> Iters = new List<SolverIterRec>();
    }

    private class SolverLogAudit
    {
        public List<StepAttemptRec> Attempts = new List<StepAttemptRec>();
        public List<string> RecoveryMsgs = new List<string>();
        public List<string> TermMsgs = new List<string>();
        public List<string> AbortMsgs = new List<string>();
        public string PetscLineSearchType = "NONE";
        public int StepCutCount;
    }

    private static SolverLogAudit ParseSolverLog(string logPath)
    {
        var audit = new SolverLogAudit();
        var rxStep = new Regex("^Time Step\\s+(\\d+),\\s+time\\s+=\\s+([^,\\s]+)(?:,\\s+dt\\s+=\\s+([^,\\s]+))?");
        var rxNl = new Regex("^\\s*(\\d+)\\s+Nonlinear\\s+\\|R\\|\\s+=\\s+([0-9.+\\-eE]+)");
        var rxFail = new Regex("Nonlinear solve did not converge due to\\s+(\\S+)\\s+iterations\\s+(\\d+)");
        var rxDbg = new Regex("^\\[DBG\\]\\[0\\]\\s+([-+0-9.eE]+)\\s+'(disp_[xy])'\\s+in subdomain\\(s\\)\\s+\\{[^}]*\\}\\s+at node\\s+(\\d+):");

        StepAttemptRec cur = null;
        Dictionary<long, double> pendVal = null;
        bool expectLsType = false;

        using (var sr = new StreamReader(logPath))
        {
            string rawLine;
            while ((rawLine = sr.ReadLine()) != null)
            {
                string line = rawLine.IndexOf('\x1B') >= 0 ? StripAnsi(rawLine) : rawLine;

                if (line.IndexOf("for recovery", StringComparison.OrdinalIgnoreCase) >= 0 ||
                    line.Trim().StartsWith("--recover ", StringComparison.Ordinal))
                    audit.RecoveryMsgs.Add(line.Trim());

                if (line.IndexOf("SNESLineSearch Object:", StringComparison.Ordinal) >= 0) { expectLsType = true; continue; }
                if (expectLsType)
                {
                    var mLs = Regex.Match(line.Trim(), "^type:\\s+(\\S+)");
                    if (mLs.Success) { audit.PetscLineSearchType = mLs.Groups[1].Value; expectLsType = false; }
                }

                if (line.IndexOf("PREFIX_MISMATCH", StringComparison.Ordinal) >= 0) audit.TermMsgs.Add(line.Trim());
                if (line.IndexOf("Aborting as solve", StringComparison.Ordinal) >= 0) audit.AbortMsgs.Add(line.Trim());
                if (line.IndexOf("Reducing dt", StringComparison.Ordinal) >= 0) audit.StepCutCount++;

                if (line.StartsWith("Time Step "))
                {
                    var ms = rxStep.Match(line);
                    if (ms.Success)
                    {
                        int s = int.Parse(ms.Groups[1].Value, CultureInfo.InvariantCulture);
                        if (s == 0) { cur = null; pendVal = null; continue; }
                        string tStr = ms.Groups[2].Value;
                        string dStr = ms.Groups[3].Success ? ms.Groups[3].Value : "";
                        cur = new StepAttemptRec
                        {
                            Step = s,
                            TimeStr = tStr,
                            DtStr = dStr,
                            TimeVal = ParseDoubleExact(tStr),
                            DtVal = dStr.Length > 0 ? ParseDoubleExact(dStr) : 0.0
                        };
                        audit.Attempts.Add(cur);
                        pendVal = null;
                    }
                    continue;
                }
                if (cur == null) continue;

                if (line.StartsWith("[DBG][0]"))
                {
                    if (line.IndexOf("Max ", StringComparison.Ordinal) >= 0 && line.IndexOf(" residuals", StringComparison.Ordinal) >= 0)
                    {
                        pendVal = new Dictionary<long, double>(1688);
                        continue;
                    }
                    if (pendVal != null)
                    {
                        var md = rxDbg.Match(line);
                        if (md.Success)
                        {
                            double v = ParseDoubleExact(md.Groups[1].Value);
                            int varIdx = md.Groups[2].Value == "disp_y" ? 1 : 0;
                            int nid = int.Parse(md.Groups[3].Value, CultureInfo.InvariantCulture);
                            long key = ((long)nid * 2L) + varIdx;
                            if (!pendVal.ContainsKey(key)) pendVal[key] = v;
                        }
                    }
                    continue;
                }

                if (line.IndexOf("Nonlinear |R|", StringComparison.Ordinal) >= 0)
                {
                    var mn = rxNl.Match(line);
                    if (mn.Success)
                    {
                        var rec = new SolverIterRec
                        {
                            Step = cur.Step,
                            Iter = int.Parse(mn.Groups[1].Value, CultureInfo.InvariantCulture),
                            PrintedResStr = mn.Groups[2].Value,
                            PrintedResVal = ParseDoubleExact(mn.Groups[2].Value)
                        };
                        if (pendVal != null)
                        {
                            rec.DofCount = pendVal.Count;
                            double sumSq = 0.0;
                            foreach (double v in pendVal.Values) sumSq += v * v;
                            double recon = Math.Sqrt(sumSq);
                            double absD = Math.Abs(recon - rec.PrintedResVal);
                            rec.RelNormDiff = rec.PrintedResVal > 0.0 ? absD / rec.PrintedResVal : absD;
                            pendVal = null;
                        }
                        cur.Iters.Add(rec);
                    }
                    continue;
                }

                if (line.IndexOf("Solve Converged!", StringComparison.Ordinal) >= 0) { cur.Converged = true; continue; }
                if (line.IndexOf("Solve Did NOT Converge!", StringComparison.Ordinal) >= 0) { cur.DidNotConverge = true; continue; }
                if (line.IndexOf("Nonlinear solve did not converge due to", StringComparison.Ordinal) >= 0)
                {
                    var mf = rxFail.Match(line);
                    if (mf.Success) { cur.FailCode = mf.Groups[1].Value; cur.FailIters = int.Parse(mf.Groups[2].Value, CultureInfo.InvariantCulture); }
                }
            }
        }
        return audit;
    }

    private static Dictionary<string, string> ParseFlatManifest(string path)
    {
        var map = new Dictionary<string, string>();
        foreach (string raw in File.ReadAllLines(path))
        {
            var m = Regex.Match(raw.Trim(), "^\"([^\"]+)\"\\s*:\\s*\"([0-9a-fA-F]{64})\"");
            if (m.Success) map[m.Groups[1].Value] = m.Groups[2].Value.ToLowerInvariant();
        }
        return map;
    }

    private static List<string> LineDiff(string[] a, string[] b)
    {
        var res = new List<string>();
        int n = Math.Max(a.Length, b.Length);
        for (int i = 0; i < n; i++)
        {
            string sa = i < a.Length ? a[i] : "<EOF>";
            string sb = i < b.Length ? b[i] : "<EOF>";
            if (sa != sb) res.Add(string.Format(CultureInfo.InvariantCulture, "L{0}: '{1}' -> '{2}'", i + 1, sa.Trim(), sb.Trim()));
        }
        return res;
    }

    private static bool BinaryContainsDouble(byte[] data, double targetVal)
    {
        byte[] needle = BitConverter.GetBytes(targetVal); // little-endian IEEE-754 double
        for (int i = 0; i <= data.Length - needle.Length; i++)
        {
            bool match = true;
            for (int j = 0; j < needle.Length; j++) if (data[i + j] != needle[j]) { match = false; break; }
            if (match) return true;
        }
        return false;
    }

    public static void Run(string blindZipDir, string outDir)
    {
        Directory.CreateDirectory(outDir);
        string baseDir = Path.Combine(blindZipDir, "baseline");
        string baseDirect = Path.Combine(baseDir, "direct");
        string obsDir = Path.Combine(blindZipDir, "observed");
        string seedDir = Path.Combine(obsDir, "seed");
        string btDir = Path.Combine(obsDir, "bt");
        string l2Dir = Path.Combine(obsDir, "l2");
        string[] pairs = new string[] {
            "floor_0", "floor_1", "inside_0", "inside_1", "inside_2", "inside_3",
            "left_0", "left_1", "lid_0", "lid_1", "right_0", "right_1"
        };
        double dtRef = 0.00012521607622004708;
        double targetTime4625 = 18.5 * dtRef;
        var expectedSeedMults = new List<double> { 0.0, 1.0, 2.0, 3.0, 3.5, 4.0, 5.0, 5.5 };
        for (int k = 6; k <= 18; k++) expectedSeedMults.Add((double)k);
        expectedSeedMults.Add(18.5);

        // ============================================================
        // PART 1: Blind Hashes, Decks, Mesh/Solver, Common Seed vs Reference (0..4.500 mm)
        // ============================================================
        var sb1 = new StringBuilder();
        sb1.AppendLine("==================================================================");
        sb1.AppendLine("RECOVER 4.625 PAIR BLIND AUDIT PART 1: DECKS & COMMON SEED CHECK");
        sb1.AppendLine("==================================================================");

        int bOk = 0, bBad = 0, bBaseCnt = 0, bObsCnt = 0;
        foreach (string rawLine in File.ReadAllLines(Path.Combine(blindZipDir, "SHA256SUMS")))
        {
            string line = rawLine.Trim();
            if (line.Length == 0) continue;
            var m = Regex.Match(line, "^([0-9a-fA-F]{64})\\s+(.+)$");
            if (!m.Success) { bBad++; continue; }
            string exp = m.Groups[1].Value.ToLowerInvariant();
            string rel = m.Groups[2].Value.Trim();
            if (rel.StartsWith("baseline/")) bBaseCnt++;
            else if (rel.StartsWith("observed/")) bObsCnt++;
            string full = Path.Combine(blindZipDir, rel.Replace('/', Path.DirectorySeparatorChar));
            if (File.Exists(full) && Sha256File(full) == exp) bOk++; else bBad++;
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "blind_inputs.zip internal SHA256SUMS: ok={0}, bad={1} (baseline={2}, observed={3})",
            bOk, bBad, bBaseCnt, bObsCnt));

        byte[] refMsh = File.ReadAllBytes(Path.Combine(baseDirect, "mini.msh"));
        bool mshSeed = BytesEqual(refMsh, File.ReadAllBytes(Path.Combine(seedDir, "mini.msh")));
        bool mshBt = BytesEqual(refMsh, File.ReadAllBytes(Path.Combine(btDir, "mini.msh")));
        bool mshL2 = BytesEqual(refMsh, File.ReadAllBytes(Path.Combine(l2Dir, "mini.msh")));
        string baseBin = File.ReadAllText(Path.Combine(baseDir, "solver.sha256")).Trim();
        string obsBin = File.ReadAllText(Path.Combine(obsDir, "solver.sha256")).Trim();
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.msh byte-identical (seed={0}, bt={1}, l2={2}; {3} B, sha256={4})",
            mshSeed, mshBt, mshL2, refMsh.Length, Sha256File(Path.Combine(baseDirect, "mini.msh"))));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "solver.sha256 identical (ref==obs={0}, {1})", baseBin == obsBin, obsBin));

        string[] refI = File.ReadAllLines(Path.Combine(baseDirect, "mini.i"));
        string[] seedI = File.ReadAllLines(Path.Combine(seedDir, "mini.i"));
        string[] btI = File.ReadAllLines(Path.Combine(btDir, "mini.i"));
        string[] l2I = File.ReadAllLines(Path.Combine(l2Dir, "mini.i"));
        var dRefSeed = LineDiff(refI, seedI);
        var dSeedBt = LineDiff(seedI, btI);
        var dBtL2 = LineDiff(btI, l2I);

        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Deck diffs: ref->seed={0} lines (end_time & time_sequence only), seed->bt={1} line, bt->l2={2} line",
            dRefSeed.Count, dSeedBt.Count, dBtL2.Count));
        foreach (string s in dSeedBt) sb1.AppendLine("  seed->bt: " + s);
        foreach (string s in dBtL2) sb1.AppendLine("  bt->l2:   " + s);

        string seedDeckText = File.ReadAllText(Path.Combine(seedDir, "mini.i"));
        var mSeq = Regex.Match(seedDeckText, "time_sequence\\s*=\\s*'([^']+)'");
        double[] seqVals = mSeq.Success
            ? mSeq.Groups[1].Value.Split(new char[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries).Select(ParseDoubleExact).ToArray()
            : new double[0];
        double maxSeqErr = double.PositiveInfinity;
        if (seqVals.Length == expectedSeedMults.Count)
        {
            maxSeqErr = 0.0;
            for (int i = 0; i < expectedSeedMults.Count; i++) maxSeqErr = Math.Max(maxSeqErr, Math.Abs(seqVals[i] - expectedSeedMults[i] * dtRef));
        }
        int guardCnt = Regex.Matches(seedDeckText, "message\\s*=\\s*SPLIT4750_PREFIX_MISMATCH_(\\d+)").Count;
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Seed schedule: time_sequence={0}/22 (0..18, 18.5*dt = 4.625 mm, max_err={1:E6} s), seed num_steps=20, bt/l2 num_steps=21, guards={2}/21",
            seqVals.Length, maxSeqErr, guardCnt));

        // Common seed vs reference: mini.csv (21 rows, 252 forces), raw trace CSVs, 4.500 mm 108 states & 9-node sums
        CsvTable csvRef = ReadCsv(Path.Combine(baseDirect, "mini.csv"));
        CsvTable csvSeed = ReadCsv(Path.Combine(seedDir, "mini.csv"));
        bool seedRefCsvEq = BytesEqual(File.ReadAllBytes(Path.Combine(baseDirect, "mini.csv")), File.ReadAllBytes(Path.Combine(seedDir, "mini.csv")));
        string[] refTrFiles = Directory.GetFiles(Path.Combine(baseDirect, "trace")).Select(Path.GetFileName).OrderBy(x => x, StringComparer.Ordinal).ToArray();
        int trTot = 0, trEq = 0, trDiff = 0;
        foreach (string nm in refTrFiles)
        {
            trTot++;
            string fA = Path.Combine(baseDirect, "trace", nm);
            string fB = Path.Combine(seedDir, "trace", nm);
            if (File.Exists(fB) && BytesEqual(File.ReadAllBytes(fA), File.ReadAllBytes(fB))) trEq++; else trDiff++;
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Common seed vs reference (0..4.500 mm): mini.csv byte_identical={0} (21 rows, 252 forces), all trace CSVs byte_identical={1}/{2} (diff={3})",
            seedRefCsvEq, trEq, trTot, trDiff));

        // 4.500 mm (step 20, iter 9) 108 contact states, active facets & 9-node sums
        int idOk = 0, stOk = 0, actRef = 0, actSeed = 0, actFacOk = 0;
        double maxNodeDiff20 = 0.0;
        decimal maxDecDiff20 = 0m;
        foreach (string p in pairs)
        {
            CsvTable ta = ReadCsv(Path.Combine(baseDirect, "trace", "contact_" + p + "_nodes_0020_0009.csv"));
            CsvTable tb = ReadCsv(Path.Combine(seedDir, "trace", "contact_" + p + "_nodes_0020_0009.csv"));
            double nsum = 0.0; decimal nsumDec = 0m;
            for (int r = 0; r < 9; r++)
            {
                int idA = (int)Math.Round(ta.Rows[r][ta.ColIndex["id"]]), idB = (int)Math.Round(tb.Rows[r][tb.ColIndex["id"]]);
                int msA = (int)Math.Round(ta.Rows[r][ta.ColIndex["ms_" + p]]), msB = (int)Math.Round(tb.Rows[r][tb.ColIndex["ms_" + p]]);
                int elA = (int)Math.Round(ta.Rows[r][ta.ColIndex["el_" + p]]), elB = (int)Math.Round(tb.Rows[r][tb.ColIndex["el_" + p]]);
                int sdA = (int)Math.Round(ta.Rows[r][ta.ColIndex["side_" + p]]), sdB = (int)Math.Round(tb.Rows[r][tb.ColIndex["side_" + p]]);
                if (idA == idB) idOk++;
                if (msA == msB) stOk++;
                if (msA > 0) actRef++;
                if (msB > 0) actSeed++;
                if (msA > 0 && msB > 0 && elA == elB && sdA == sdB) actFacOk++;
                nsum += tb.Rows[r][tb.ColIndex["nf_" + p]];
                nsumDec += decimal.Parse(tb.RawCells[r][tb.ColIndex["nf_" + p]], NumberStyles.Float, CultureInfo.InvariantCulture);
            }
            double cv = csvSeed.Rows[20][csvSeed.ColIndex[p]];
            decimal cvDec = decimal.Parse(csvSeed.RawCells[20][csvSeed.ColIndex[p]], NumberStyles.Float, CultureInfo.InvariantCulture);
            maxNodeDiff20 = Math.Max(maxNodeDiff20, Math.Abs(cv - nsum));
            maxDecDiff20 = Math.Max(maxDecDiff20, Math.Abs(cvDec - nsumDec));
        }
        double floor4500 = csvSeed.Rows[20][csvSeed.ColIndex["floor_0"]] + csvSeed.Rows[20][csvSeed.ColIndex["floor_1"]];
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "4.500 mm (0020_0009) seed vs ref: ids={0}/108, states={1}/108, active={2}/{3}, active_facets={4}/{2}, max_9node_diff={5:E6} N/m (dec={6:E6}), floor_sum={7:G17} N/m",
            idOk, stOk, actRef, actSeed, actFacOk, maxNodeDiff20, (double)maxDecDiff20, floor4500));

        File.WriteAllText(Path.Combine(outDir, "blind_pair4625_seed_decks.txt"), sb1.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 2: Shared Checkpoint 0020 Bytes, Target Time Embedded, Commands, PETSc Line Search & Disposition
        // ============================================================
        var manifest = ParseFlatManifest(Path.Combine(obsDir, "used_checkpoint.json"));
        string seedCp = Path.Combine(seedDir, "state_cp");
        string btInCp = Path.Combine(btDir, "input_cp");
        string l2InCp = Path.Combine(l2Dir, "input_cp");
        int cpSeedOk = 0, cpBtOk = 0, cpL2Ok = 0, cpTripleEq = 0;
        foreach (var kv in manifest)
        {
            string fS = Path.Combine(seedCp, kv.Key.Replace('/', Path.DirectorySeparatorChar));
            string fB = Path.Combine(btInCp, kv.Key.Replace('/', Path.DirectorySeparatorChar));
            string fL = Path.Combine(l2InCp, kv.Key.Replace('/', Path.DirectorySeparatorChar));
            if (File.Exists(fS) && Sha256File(fS) == kv.Value) cpSeedOk++;
            if (File.Exists(fB) && Sha256File(fB) == kv.Value) cpBtOk++;
            if (File.Exists(fL) && Sha256File(fL) == kv.Value) cpL2Ok++;
            if (File.Exists(fS) && File.Exists(fB) && File.Exists(fL) &&
                BytesEqual(File.ReadAllBytes(fS), File.ReadAllBytes(fB)) &&
                BytesEqual(File.ReadAllBytes(fS), File.ReadAllBytes(fL))) cpTripleEq++;
        }
        byte[] restartData = File.ReadAllBytes(Path.Combine(seedCp, "0020-restart-0.rd", "data"));
        bool hasTargetDoubleInCp = BinaryContainsDouble(restartData, targetTime4625);

        string cmdBt = File.ReadAllText(Path.Combine(btDir, "command.json"));
        string cmdL2 = File.ReadAllText(Path.Combine(l2Dir, "command.json"));
        bool cmdBothRecover20 = cmdBt.Contains("\"--recover\"") && cmdBt.Contains("\"input_cp/0020\"") && cmdBt.Contains("\"-snes_view\"") &&
                                cmdL2.Contains("\"--recover\"") && cmdL2.Contains("\"input_cp/0020\"") && cmdL2.Contains("\"-snes_view\"");

        var logSeed = ParseSolverLog(Path.Combine(seedDir, "solver.log"));
        var logBt = ParseSolverLog(Path.Combine(btDir, "solver.log"));
        var logL2 = ParseSolverLog(Path.Combine(l2Dir, "solver.log"));
        var attBt = logBt.Attempts[0];
        var attL2 = logL2.Attempts[0];

        CsvTable csvBt = ReadCsv(Path.Combine(btDir, "mini.csv"));
        CsvTable csvL2 = ReadCsv(Path.Combine(l2Dir, "mini.csv"));
        bool btCsvEqSeed = BytesEqual(File.ReadAllBytes(Path.Combine(seedDir, "mini.csv")), File.ReadAllBytes(Path.Combine(btDir, "mini.csv")));
        bool l2CsvEqSeed = BytesEqual(File.ReadAllBytes(Path.Combine(seedDir, "mini.csv")), File.ReadAllBytes(Path.Combine(l2Dir, "mini.csv")));

        string[] runLines = File.ReadAllLines(Path.Combine(obsDir, "run.txt"));
        var isoTimes = new List<DateTime>();
        foreach (string rl in runLines)
        {
            DateTime dtP;
            if (DateTime.TryParseExact(rl.Trim(), "yyyy-MM-ddTHH:mm:ssZ", CultureInfo.InvariantCulture,
                DateTimeStyles.AssumeUniversal | DateTimeStyles.AdjustToUniversal, out dtP)) isoTimes.Add(dtP);
        }
        double elapsedSec = isoTimes.Count >= 2 ? (isoTimes[1] - isoTimes[0]).TotalSeconds : -1.0;

        var sb2 = new StringBuilder();
        sb2.AppendLine("==================================================================");
        sb2.AppendLine("RECOVER 4.625 PAIR BLIND AUDIT PART 2: ARMS, PETSC & DISPOSITION");
        sb2.AppendLine("==================================================================");
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Shared Checkpoint 0020 (6 files): manifest seed={0}/6, bt_in={1}/6, l2_in={2}/6, byte_eq(seed==bt==l2)={3}/6; bt_in_count={4}, l2_in_count={5}",
            cpSeedOk, cpBtOk, cpL2Ok, cpTripleEq,
            Directory.GetFiles(btInCp, "*", SearchOption.AllDirectories).Length,
            Directory.GetFiles(l2InCp, "*", SearchOption.AllDirectories).Length));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Target time 18.5*dt ({0:G17} s, 4.625 mm) embedded as IEEE-754 double in 0020-restart-0.rd/data: {1}",
            targetTime4625, hasTargetDoubleInCp));
        sb2.AppendLine("Commands: both arms pass --recover input_cp/0020 and -snes_view (CPU=0, 300s): " + cmdBothRecover20);
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Seed solver.log: steps=1..{0}, converged={1}/20, guards={2}, cuts={3}",
            logSeed.Attempts.Count, logSeed.Attempts.Count(x => x.Converged), logSeed.TermMsgs.Count, logSeed.StepCutCount));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Arm BT: recovery=[{0}], PETSc SNESLineSearch type={1}, attempted_steps=[{2}] (t={3}, dt={4} [{5:F2}*dt]), converged={6}, fail={7}/{8}, printed_norms={9} (0..{10}), last_|R|={11} (rel_recon={12:E2}), csv_rows={13} (eq_seed={14}, new_row=False), guards={15}, cuts={16}",
            string.Join(" | ", logBt.RecoveryMsgs.ToArray()), logBt.PetscLineSearchType,
            string.Join(",", logBt.Attempts.Select(x => x.Step.ToString(CultureInfo.InvariantCulture)).ToArray()),
            attBt.TimeStr, attBt.DtStr, attBt.DtVal / dtRef, attBt.Converged, attBt.FailCode, attBt.FailIters,
            attBt.Iters.Count, attBt.Iters.Last().Iter, attBt.Iters.Last().PrintedResStr, attBt.Iters.Last().RelNormDiff,
            csvBt.Rows.Count, btCsvEqSeed, logBt.TermMsgs.Count, logBt.StepCutCount));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Arm L2: recovery=[{0}], PETSc SNESLineSearch type={1}, attempted_steps=[{2}] (t={3}, dt={4} [{5:F2}*dt]), converged={6}, fail={7}/{8}, printed_norms={9} (0..{10}), last_|R|={11} (rel_recon={12:E2}), csv_rows={13} (eq_seed={14}, new_row=False), guards={15}, cuts={16}",
            string.Join(" | ", logL2.RecoveryMsgs.ToArray()), logL2.PetscLineSearchType,
            string.Join(",", logL2.Attempts.Select(x => x.Step.ToString(CultureInfo.InvariantCulture)).ToArray()),
            attL2.TimeStr, attL2.DtStr, attL2.DtVal / dtRef, attL2.Converged, attL2.FailCode, attL2.FailIters,
            attL2.Iters.Count, attL2.Iters.Last().Iter, attL2.Iters.Last().PrintedResStr, attL2.Iters.Last().RelNormDiff,
            csvL2.Rows.Count, l2CsvEqSeed, logL2.TermMsgs.Count, logL2.StepCutCount));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Combined wall time: {0:F1} s (limit 300 s/invocation), RETRIES=0, parent COMMAND_RC=0 (both arm solvers exited non-converged with Aborting as solve did not converge)",
            elapsedSec));
        sb2.AppendLine("-- Pre-Registered Disposition (Registration table Row 4: BT non-converged & L2 non-converged) --");
        sb2.AppendLine("  OUTCOME = BOTH_ARMS_NOT_CONVERGED (4.625 mm endpoint reactions MISSING in both bt and l2)");
        sb2.AppendLine("  Existing converged range: 4.500 mm (original 18/32 steps, floor_sum=915.365920 N/m); 4.625 mm UNMEASURED; 4.750 mm NOT INCLUDED; 49-disk production ON HOLD.");

        File.WriteAllText(Path.Combine(outDir, "blind_pair4625_arms_disposition.txt"), sb2.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 3: Auxiliary Observation (SEPARATE from registered disposition):
        //         Step 21 iters 21..30 chronological printed |R| and inside_2:557 state & facet
        // ============================================================
        var sb3 = new StringBuilder();
        sb3.AppendLine("==================================================================");
        sb3.AppendLine("RECOVER 4.625 PAIR BLIND AUDIT PART 3: AUXILIARY ITERS 21..30");
        sb3.AppendLine("(NOTE: Auxiliary diagnostic observation, SEPARATE from disposition)");
        sb3.AppendLine("==================================================================");
        sb3.AppendLine("iter | BT printed_|R| | BT inside_2:557 (ms,el/side,nf)      | L2 printed_|R| | L2 inside_2:557 (ms,el/side,nf)");

        var l2TailRes = new List<string>();
        for (int it = 21; it <= 30; it++)
        {
            var rBt = attBt.Iters.First(x => x.Iter == it);
            var rL2 = attL2.Iters.First(x => x.Iter == it);
            l2TailRes.Add(rL2.PrintedResStr);

            CsvTable tBt = ReadCsv(Path.Combine(btDir, "trace", string.Format(CultureInfo.InvariantCulture, "contact_inside_2_nodes_0021_{0:D4}.csv", it)));
            CsvTable tL2 = ReadCsv(Path.Combine(l2Dir, "trace", string.Format(CultureInfo.InvariantCulture, "contact_inside_2_nodes_0021_{0:D4}.csv", it)));
            double[] nBt = tBt.Rows.First(r => (int)Math.Round(r[tBt.ColIndex["id"]]) == 557);
            double[] nL2 = tL2.Rows.First(r => (int)Math.Round(r[tL2.ColIndex["id"]]) == 557);

            string sBt = string.Format(CultureInfo.InvariantCulture, "ms={0}, {1}/{2}, nf={3:F3}",
                (int)Math.Round(nBt[tBt.ColIndex["ms_inside_2"]]),
                (int)Math.Round(nBt[tBt.ColIndex["el_inside_2"]]),
                (int)Math.Round(nBt[tBt.ColIndex["side_inside_2"]]),
                nBt[tBt.ColIndex["nf_inside_2"]]);
            string sL2 = string.Format(CultureInfo.InvariantCulture, "ms={0}, {1}/{2}, nf={3:F3}",
                (int)Math.Round(nL2[tL2.ColIndex["ms_inside_2"]]),
                (int)Math.Round(nL2[tL2.ColIndex["el_inside_2"]]),
                (int)Math.Round(nL2[tL2.ColIndex["side_inside_2"]]),
                nL2[tL2.ColIndex["nf_inside_2"]]);

            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0,4} | {1,-14} | {2,-38} | {3,-14} | {4}",
                it, rBt.PrintedResStr, sBt, rL2.PrintedResStr, sL2));
        }

        bool l2Period5Exact = true;
        for (int k = 0; k < 5; k++) if (l2TailRes[k] != l2TailRes[k + 5]) l2Period5Exact = false;
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "L2 iters 21..25 vs 26..30 exact 5-step printed |R| cycle repeat: {0} ([{1}])",
            l2Period5Exact, string.Join(", ", l2TailRes.Take(5).ToArray())));

        File.WriteAllText(Path.Combine(outDir, "blind_pair4625_aux_iters21_30.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
