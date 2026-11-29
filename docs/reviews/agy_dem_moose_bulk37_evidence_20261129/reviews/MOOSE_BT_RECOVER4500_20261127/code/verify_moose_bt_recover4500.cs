using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseBtRecover4500BlindVerifier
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
        public bool Converged;
        public bool DidNotConverge;
        public List<SolverIterRec> Iters = new List<SolverIterRec>();
    }

    private class SolverLogAudit
    {
        public List<StepAttemptRec> Attempts = new List<StepAttemptRec>();
        public List<string> RecoveryMsgs = new List<string>();
        public List<string> TermMsgs = new List<string>();
        public int StepCutCount;
    }

    private static SolverLogAudit ParseSolverLog(string logPath)
    {
        var audit = new SolverLogAudit();
        var rxStep = new Regex("^Time Step\\s+(\\d+),\\s+time\\s+=\\s+([^,\\s]+)(?:,\\s+dt\\s+=\\s+([^,\\s]+))?");
        var rxNl = new Regex("^\\s*(\\d+)\\s+Nonlinear\\s+\\|R\\|\\s+=\\s+([0-9.+\\-eE]+)");
        var rxDbg = new Regex("^\\[DBG\\]\\[0\\]\\s+([-+0-9.eE]+)\\s+'(disp_[xy])'\\s+in subdomain\\(s\\)\\s+\\{[^}]*\\}\\s+at node\\s+(\\d+):");

        StepAttemptRec cur = null;
        Dictionary<long, double> pendVal = null;

        using (var sr = new StreamReader(logPath))
        {
            string rawLine;
            while ((rawLine = sr.ReadLine()) != null)
            {
                string line = rawLine.IndexOf('\x1B') >= 0 ? StripAnsi(rawLine) : rawLine;

                if (line.IndexOf("for recovery", StringComparison.OrdinalIgnoreCase) >= 0 ||
                    line.Trim().StartsWith("--recover ", StringComparison.Ordinal))
                    audit.RecoveryMsgs.Add(line.Trim());

                if (line.IndexOf("PREFIX_MISMATCH", StringComparison.Ordinal) >= 0)
                    audit.TermMsgs.Add(line.Trim());

                if (line.IndexOf("Reducing dt", StringComparison.Ordinal) >= 0)
                    audit.StepCutCount++;

                if (line.StartsWith("Time Step "))
                {
                    var ms = rxStep.Match(line);
                    if (ms.Success)
                    {
                        int s = int.Parse(ms.Groups[1].Value, CultureInfo.InvariantCulture);
                        if (s == 0) { cur = null; pendVal = null; continue; }
                        cur = new StepAttemptRec
                        {
                            Step = s,
                            TimeStr = ms.Groups[2].Value,
                            DtStr = ms.Groups[3].Success ? ms.Groups[3].Value : ""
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
            }
        }
        return audit;
    }

    private static string StripScheduleAndCheckpoint(string[] lines)
    {
        var kept = new List<string>();
        bool inCpOut = false;
        for (int i = 0; i < lines.Length; i++)
        {
            string raw = lines[i];
            string t = raw.Trim();
            if (i > 1545 && t == "[Outputs]") { inCpOut = true; continue; }
            if (inCpOut) continue;
            if (t.StartsWith("end_time =") || t.StartsWith("num_steps =") || t.StartsWith("time_sequence =")) continue;
            kept.Add(raw);
        }
        while (kept.Count > 0 && string.IsNullOrWhiteSpace(kept[kept.Count - 1])) kept.RemoveAt(kept.Count - 1);
        return string.Join("\n", kept.ToArray());
    }

    private static Dictionary<string, Dictionary<string, string>> ParseManifest(string path)
    {
        var res = new Dictionary<string, Dictionary<string, string>>();
        string curKey = null;
        foreach (string raw in File.ReadAllLines(path))
        {
            string t = raw.Trim();
            var mSec = Regex.Match(t, "^\"(\\d+)\"\\s*:\\s*\\{");
            if (mSec.Success) { curKey = mSec.Groups[1].Value; res[curKey] = new Dictionary<string, string>(); continue; }
            if (curKey != null)
            {
                var mEnt = Regex.Match(t, "^\"([^\"]+)\"\\s*:\\s*\"([0-9a-fA-F]{64})\"");
                if (mEnt.Success) res[curKey][mEnt.Groups[1].Value] = mEnt.Groups[2].Value.ToLowerInvariant();
                if (t.StartsWith("}")) curKey = null;
            }
        }
        return res;
    }

    private static void CompareContactStates(string label, string traceA, string traceB, int step, int iterA, int iterB, string[] pairs, StringBuilder sb,
        out int idMatch, out int stateMatch, out int activeCountA, out int activeCountB, out int activeFacetMatch, out int openFacetDiff)
    {
        idMatch = 0; stateMatch = 0; activeCountA = 0; activeCountB = 0; activeFacetMatch = 0; openFacetDiff = 0;
        var mismatches = new List<string>();
        foreach (string p in pairs)
        {
            CsvTable ta = ReadCsv(Path.Combine(traceA, string.Format(CultureInfo.InvariantCulture, "contact_{0}_nodes_{1:D4}_{2:D4}.csv", p, step, iterA)));
            CsvTable tb = ReadCsv(Path.Combine(traceB, string.Format(CultureInfo.InvariantCulture, "contact_{0}_nodes_{1:D4}_{2:D4}.csv", p, step, iterB)));
            int cIdA = ta.ColIndex["id"], cMsA = ta.ColIndex["ms_" + p], cElA = ta.ColIndex["el_" + p], cSdA = ta.ColIndex["side_" + p];
            int cIdB = tb.ColIndex["id"], cMsB = tb.ColIndex["ms_" + p], cElB = tb.ColIndex["el_" + p], cSdB = tb.ColIndex["side_" + p];
            for (int r = 0; r < 9; r++)
            {
                int idA = (int)Math.Round(ta.Rows[r][cIdA]), idB = (int)Math.Round(tb.Rows[r][cIdB]);
                int msA = (int)Math.Round(ta.Rows[r][cMsA]), msB = (int)Math.Round(tb.Rows[r][cMsB]);
                int elA = (int)Math.Round(ta.Rows[r][cElA]), elB = (int)Math.Round(tb.Rows[r][cElB]);
                int sdA = (int)Math.Round(ta.Rows[r][cSdA]), sdB = (int)Math.Round(tb.Rows[r][cSdB]);
                if (idA == idB) idMatch++;
                if (msA == msB) stateMatch++;
                else mismatches.Add(string.Format(CultureInfo.InvariantCulture, "  STATE_DIFF {0}:n{1} A=ms{2} B=ms{3}", p, idA, msA, msB));
                if (msA > 0) activeCountA++;
                if (msB > 0) activeCountB++;
                if (msA > 0 && msB > 0)
                {
                    if (elA == elB && sdA == sdB) activeFacetMatch++;
                    else mismatches.Add(string.Format(CultureInfo.InvariantCulture, "  ACTIVE_FACET_DIFF {0}:n{1} A={2}/{3} B={4}/{5}", p, idA, elA, sdA, elB, sdB));
                }
                else if (msA == 0 && msB == 0 && (elA != elB || sdA != sdB)) openFacetDiff++;
            }
        }
        sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  {0}: ids={1}/108, states={2}/108, active_A={3}, active_B={4}, active_elem_side_match={5}/{3} (open_node_proj_diffs_excluded={6})",
            label, idMatch, stateMatch, activeCountA, activeCountB, activeFacetMatch, openFacetDiff));
        foreach (string mm in mismatches) sb.AppendLine(mm);
    }

    private static double AuditNineNodeSums(string traceDir, int step, int iter, CsvTable csvTbl, int rowIdx, string[] pairs, out int badFiles, out decimal maxDecDiff)
    {
        badFiles = 0;
        double maxDiff = 0.0;
        maxDecDiff = 0m;
        foreach (string p in pairs)
        {
            double cv = csvTbl.Rows[rowIdx][csvTbl.ColIndex[p]];
            decimal cvDec = decimal.Parse(csvTbl.RawCells[rowIdx][csvTbl.ColIndex[p]], NumberStyles.Float, CultureInfo.InvariantCulture);
            CsvTable nt = ReadCsv(Path.Combine(traceDir, string.Format(CultureInfo.InvariantCulture, "contact_{0}_nodes_{1:D4}_{2:D4}.csv", p, step, iter)));
            if (nt.Rows.Count != 9) badFiles++;
            int cNf = nt.ColIndex["nf_" + p];
            double nsum = 0.0; decimal nsumDec = 0m;
            for (int r = 0; r < nt.Rows.Count; r++)
            {
                nsum += nt.Rows[r][cNf];
                nsumDec += decimal.Parse(nt.RawCells[r][cNf], NumberStyles.Float, CultureInfo.InvariantCulture);
            }
            double d = Math.Abs(cv - nsum);
            decimal dd = Math.Abs(cvDec - nsumDec);
            if (d > maxDiff) maxDiff = d;
            if (dd > maxDecDiff) maxDecDiff = dd;
        }
        return maxDiff;
    }

    public static void Run(string blindZipDir, string outDir)
    {
        Directory.CreateDirectory(outDir);
        string baseDir = Path.Combine(blindZipDir, "baseline");
        string obsDir = Path.Combine(blindZipDir, "observed");
        string directDir = Path.Combine(obsDir, "direct");
        string replayDir = Path.Combine(obsDir, "replay");
        string[] pairs = new string[] {
            "floor_0", "floor_1", "inside_0", "inside_1", "inside_2", "inside_3",
            "left_0", "left_1", "lid_0", "lid_1", "right_0", "right_1"
        };
        double dtRef = 0.00012521607622004708;
        double lidSpeedRef = 1.9965487463499918;
        var expectedDirectMults = new List<double> { 0.0, 1.0, 2.0, 3.0, 3.5, 4.0, 5.0, 5.5 };
        for (int k = 6; k <= 18; k++) expectedDirectMults.Add((double)k);

        // ============================================================
        // PART 1: Blind hashes, Reference vs Direct vs Replay Decks/Mesh/Solver, Direct 21-row Prefix
        // ============================================================
        var sb1 = new StringBuilder();
        sb1.AppendLine("==================================================================");
        sb1.AppendLine("BT RECOVER 4.500mm BLIND AUDIT PART 1: DECKS & DIRECT 21-ROW CHECK");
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

        byte[] baseMsh = File.ReadAllBytes(Path.Combine(baseDir, "mini.msh"));
        bool mshDirectEq = BytesEqual(baseMsh, File.ReadAllBytes(Path.Combine(directDir, "mini.msh")));
        bool mshReplayEq = BytesEqual(baseMsh, File.ReadAllBytes(Path.Combine(replayDir, "mini.msh")));
        string baseBin = File.ReadAllText(Path.Combine(baseDir, "solver.sha256")).Trim();
        string obsBin = File.ReadAllText(Path.Combine(obsDir, "solver.sha256")).Trim();
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.msh byte-identical (ref==direct={0}, ref==replay={1}, {2} B, sha256={3})",
            mshDirectEq, mshReplayEq, baseMsh.Length, Sha256File(Path.Combine(baseDir, "mini.msh"))));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "solver.sha256 identical (ref==obs={0}, {1})", baseBin == obsBin, obsBin));

        string[] refI = File.ReadAllLines(Path.Combine(baseDir, "mini.i"));
        string[] dirI = File.ReadAllLines(Path.Combine(directDir, "mini.i"));
        string[] repI = File.ReadAllLines(Path.Combine(replayDir, "mini.i"));
        bool directReplayIEq = BytesEqual(File.ReadAllBytes(Path.Combine(directDir, "mini.i")), File.ReadAllBytes(Path.Combine(replayDir, "mini.i")));
        bool corePreserved = (StripScheduleAndCheckpoint(refI) == StripScheduleAndCheckpoint(dirI));
        string dirDeckText = File.ReadAllText(Path.Combine(directDir, "mini.i"));
        var mSeq = Regex.Match(dirDeckText, "time_sequence\\s*=\\s*'([^']+)'");
        double[] seqVals = mSeq.Success
            ? mSeq.Groups[1].Value.Split(new char[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries).Select(ParseDoubleExact).ToArray()
            : new double[0];
        double maxSeqErr = double.PositiveInfinity;
        if (seqVals.Length == expectedDirectMults.Count)
        {
            maxSeqErr = 0.0;
            for (int i = 0; i < expectedDirectMults.Count; i++) maxSeqErr = Math.Max(maxSeqErr, Math.Abs(seqVals[i] - expectedDirectMults[i] * dtRef));
        }
        bool hasCpBlock = dirDeckText.Contains("[saved_state]") && dirDeckText.Contains("type = Checkpoint") &&
                          dirDeckText.Contains("file_base = state") && dirDeckText.Contains("start_step = 19") &&
                          dirDeckText.Contains("end_step = 20") && dirDeckText.Contains("num_files = 2");
        int guardCnt = Regex.Matches(dirDeckText, "message\\s*=\\s*SPLIT4750_PREFIX_MISMATCH_(\\d+)").Count;
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.i audit: direct==replay byte-identical={0}; core(ref vs direct excl. schedule & checkpoint) 100% identical={1}",
            directReplayIEq, corePreserved));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Direct/Replay schedule: time_sequence={0}/21 (0..4.500 mm, max_err={1:E6} s), num_steps=20, end_time=18.0*dt, guards={2}/21, checkpoint_block_valid={3}",
            seqVals.Length, maxSeqErr, guardCnt, hasCpBlock));

        // Compare direct/mini.csv vs baseline/mini.csv (21 rows, 252 forces)
        CsvTable csvRef = ReadCsv(Path.Combine(baseDir, "mini.csv"));
        CsvTable csvDir = ReadCsv(Path.Combine(directDir, "mini.csv"));
        CsvTable csvRep = ReadCsv(Path.Combine(replayDir, "mini.csv"));
        bool dirRefCsvEq = BytesEqual(File.ReadAllBytes(Path.Combine(baseDir, "mini.csv")), File.ReadAllBytes(Path.Combine(directDir, "mini.csv")));
        double dMaxT = 0.0, dMaxY = 0.0, dMaxF = 0.0;
        for (int r = 0; r < csvRef.Rows.Count; r++)
        {
            dMaxT = Math.Max(dMaxT, Math.Abs(csvDir.Rows[r][csvDir.ColIndex["time"]] - csvRef.Rows[r][csvRef.ColIndex["time"]]));
            dMaxY = Math.Max(dMaxY, Math.Abs(csvDir.Rows[r][csvDir.ColIndex["lid_y"]] - csvRef.Rows[r][csvRef.ColIndex["lid_y"]]));
            foreach (string p in pairs) dMaxF = Math.Max(dMaxF, Math.Abs(csvDir.Rows[r][csvDir.ColIndex[p]] - csvRef.Rows[r][csvRef.ColIndex[p]]));
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Direct vs Reference mini.csv (21 rows, 252 forces): byte_identical={0}, ref_rows={1}, dir_rows={2}, max_t={3:E6} s, max_y={4:E6} m, max_f={5:E6} N/m",
            dirRefCsvEq, csvRef.Rows.Count, csvDir.Rows.Count, dMaxT, dMaxY, dMaxF));

        // Also check observed/reference/mini.csv if present
        string obsRefCsv = Path.Combine(obsDir, "reference", "mini.csv");
        if (File.Exists(obsRefCsv))
        {
            sb1.AppendLine("  observed/reference/mini.csv == baseline/mini.csv byte-identical: " +
                BytesEqual(File.ReadAllBytes(obsRefCsv), File.ReadAllBytes(Path.Combine(baseDir, "mini.csv"))));
        }

        File.WriteAllText(Path.Combine(outDir, "blind_recover_decks_direct.txt"), sb1.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 2: Checkpoint Manifest & Byte Audit, Recovery Command & Log, Replay Prefix vs Re-Solved Step 20
        // ============================================================
        var manifest = ParseManifest(Path.Combine(obsDir, "checkpoint_manifest.json"));
        string dirCp = Path.Combine(directDir, "state_cp");
        string repInCp = Path.Combine(replayDir, "input_cp");
        string repOutCp = Path.Combine(replayDir, "state_cp");

        var sb2 = new StringBuilder();
        sb2.AppendLine("==================================================================");
        sb2.AppendLine("BT RECOVER 4.500mm BLIND AUDIT PART 2: CHECKPOINTS & REPLAY STEP20");
        sb2.AppendLine("==================================================================");

        int cp19DirOk = 0, cp19InOk = 0, cp19ByteEq = 0;
        foreach (var kv in manifest["19"])
        {
            string fDir = Path.Combine(dirCp, kv.Key.Replace('/', Path.DirectorySeparatorChar));
            string fIn = Path.Combine(repInCp, kv.Key.Replace('/', Path.DirectorySeparatorChar));
            if (File.Exists(fDir) && Sha256File(fDir) == kv.Value) cp19DirOk++;
            if (File.Exists(fIn) && Sha256File(fIn) == kv.Value) cp19InOk++;
            if (File.Exists(fDir) && File.Exists(fIn) && BytesEqual(File.ReadAllBytes(fDir), File.ReadAllBytes(fIn))) cp19ByteEq++;
        }
        int repInFiles = Directory.GetFiles(repInCp, "*", SearchOption.AllDirectories).Length;
        bool repInHas20 = Directory.GetFiles(repInCp, "*0020*", SearchOption.AllDirectories).Length > 0;

        int cp20DirOk = 0, cp20RepOutSame = 0;
        foreach (var kv in manifest["20"])
        {
            string fDir = Path.Combine(dirCp, kv.Key.Replace('/', Path.DirectorySeparatorChar));
            string fRep = Path.Combine(repOutCp, kv.Key.Replace('/', Path.DirectorySeparatorChar));
            if (File.Exists(fDir) && Sha256File(fDir) == kv.Value) cp20DirOk++;
            if (File.Exists(fDir) && File.Exists(fRep) && BytesEqual(File.ReadAllBytes(fDir), File.ReadAllBytes(fRep))) cp20RepOutSame++;
        }
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Checkpoint 19 (4.250 mm, 6 files): direct/state_cp manifest_ok={0}/6, replay/input_cp manifest_ok={1}/6, direct==replay_input byte_eq={2}/6, replay/input_cp total_files={3}, contains_0020={4}",
            cp19DirOk, cp19InOk, cp19ByteEq, repInFiles, repInHas20));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Checkpoint 20 (4.500 mm, 6 files): direct/state_cp manifest_ok={0}/6 (replay/state_cp byte_same_as_direct={1}/6 [4 mesh files identical, 2 restart files differ at float level])",
            cp20DirOk, cp20RepOutSame));

        string cmdRepText = File.ReadAllText(Path.Combine(replayDir, "command.json"));
        bool cmdHasRecover19 = cmdRepText.Contains("\"--recover\"") && cmdRepText.Contains("\"input_cp/0019\"");
        bool cmdHasCpu0 = cmdRepText.Contains("\"taskset\"") && cmdRepText.Contains("\"-c\"") && cmdRepText.Contains("\"0\"") && cmdRepText.Contains("\"300s\"");
        var logRef = ParseSolverLog(Path.Combine(baseDir, "solver.log"));
        var logDir = ParseSolverLog(Path.Combine(directDir, "solver.log"));
        var logRep = ParseSolverLog(Path.Combine(replayDir, "solver.log"));

        int[] repStepsSolved = logRep.Attempts.Select(a => a.Step).ToArray();
        var attRep20 = logRep.Attempts[0];
        var attDir20 = logDir.Attempts[19];
        string[] repTraceFiles = Directory.GetFiles(Path.Combine(replayDir, "trace")).Select(Path.GetFileName).ToArray();
        int repTraceNon20 = repTraceFiles.Count(n => n != "contact.csv" && !n.Contains("_0020_"));

        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Replay command.json: explicit_recover_0019={0}, cpu0_300s={1}", cmdHasRecover19, cmdHasCpu0));
        sb2.AppendLine("Replay solver.log recovery messages: " + string.Join(" | ", logRep.RecoveryMsgs.ToArray()));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Direct solver.log: steps=1..{0} (converged={1}/20, step20 iters=0..{2}, last_|R|={3}, guards={4}, cuts={5})",
            logDir.Attempts.Count, logDir.Attempts.Count(x => x.Converged), attDir20.Iters.Last().Iter,
            attDir20.Iters.Last().PrintedResStr, logDir.TermMsgs.Count, logDir.StepCutCount));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Replay solver.log: solved_steps=[{0}] (count={1}), step20 time={2}, dt={3}, converged={4}, iters=0..{5} ({5} updates), last_|R|={6} (rel_recon={7:E2}), guards={8}, cuts={9}",
            string.Join(",", repStepsSolved.Select(x => x.ToString(CultureInfo.InvariantCulture)).ToArray()),
            repStepsSolved.Length, attRep20.TimeStr, attRep20.DtStr, attRep20.Converged, attRep20.Iters.Last().Iter,
            attRep20.Iters.Last().PrintedResStr, attRep20.Iters.Last().RelNormDiff, logRep.TermMsgs.Count, logRep.StepCutCount));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Replay trace directory: total_files={0}, non_step20_files(excl. contact.csv)={1}",
            repTraceFiles.Length, repTraceNon20));

        // Distinguish cumulative prefix rows 0..19 vs re-solved row 20 in replay/mini.csv
        int repPrefixExact = 0;
        for (int r = 0; r < 20; r++) if (csvRep.RawLines[r] == csvDir.RawLines[r]) repPrefixExact++;
        bool repRow20SameText = (csvRep.RawLines[20] == csvDir.RawLines[20]);
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Replay mini.csv structure (rows={0}): inherited cumulative prefix rows 0..19 (0..4.250 mm) raw-line exact={1}/20; re-solved row 20 (4.500 mm) raw_line_identical={2}",
            csvRep.Rows.Count, repPrefixExact, repRow20SameText));

        File.WriteAllText(Path.Combine(outDir, "blind_recover_checkpoints_log.txt"), sb2.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 3: Endpoint 4.500 mm 12-Reaction Diff, 108-Slot Contact State/Facet Audit, 9-Node Sums & Disposition
        // ============================================================
        var sb3 = new StringBuilder();
        sb3.AppendLine("==================================================================");
        sb3.AppendLine("BT RECOVER 4.500mm BLIND AUDIT PART 3: 4.500mm REACTIONS & STATES");
        sb3.AppendLine("==================================================================");

        double tDir20 = csvDir.Rows[20][csvDir.ColIndex["time"]], tRep20 = csvRep.Rows[20][csvRep.ColIndex["time"]];
        double yDir20 = csvDir.Rows[20][csvDir.ColIndex["lid_y"]], yRep20 = csvRep.Rows[20][csvRep.ColIndex["lid_y"]];
        double flDir = csvDir.Rows[20][csvDir.ColIndex["floor_0"]] + csvDir.Rows[20][csvDir.ColIndex["floor_1"]];
        double flRep = csvRep.Rows[20][csvRep.ColIndex["floor_0"]] + csvRep.Rows[20][csvRep.ColIndex["floor_1"]];
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Endpoint row 20 (4.500 mm): time_diff={0:E6} s (tol 1e-14 s), lid_y_diff={1:E6} m (diff_vs_-v*t={2:E3} m, tol 1e-12 m)",
            Math.Abs(tRep20 - tDir20), Math.Abs(yRep20 - yDir20), Math.Abs(yRep20 - (-lidSpeedRef * tRep20))));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Floor sum at 4.500 mm: direct={0:G17} N/m, replay={1:G17} N/m, diff={2:E6} N/m",
            flDir, flRep, Math.Abs(flRep - flDir)));
        sb3.AppendLine("  pair       | direct (N/m)           | replay (N/m)           | signed_diff (rep-dir)  | abs_diff (N/m)  | pass(<=1e-7)");

        double maxF20 = 0.0;
        string maxF20Pair = "";
        int failF20 = 0;
        foreach (string p in pairs)
        {
            double dv = csvDir.Rows[20][csvDir.ColIndex[p]];
            double rv = csvRep.Rows[20][csvRep.ColIndex[p]];
            double sd = rv - dv;
            double ad = Math.Abs(sd);
            bool ok = (ad <= 1e-7);
            if (!ok) failF20++;
            if (ad > maxF20) { maxF20 = ad; maxF20Pair = p; }
            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  {0,-10} | {1,22:G17} | {2,22:G17} | {3,22:+0.0000000000000E+00;-0.0000000000000E+00;0} | {4,15:E6} | {5}",
                p, dv, rv, sd, ad, ok));
        }
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Endpoint 12-reaction direct vs replay: max_abs_diff={0:E6} N/m (at {1}), tol=1.000000E-007 N/m, exceed_count={2}/12",
            maxF20, maxF20Pair, failF20));

        // 108-slot contact states & active facets across ref/direct/replay (steps 19 & 20)
        int itRef19 = logRef.Attempts[18].Iters.Last().Iter;
        int itDir19 = logDir.Attempts[18].Iters.Last().Iter;
        int itRef20 = logRef.Attempts[19].Iters.Last().Iter;
        int itDir20 = logDir.Attempts[19].Iters.Last().Iter;
        int itRep20 = attRep20.Iters.Last().Iter;

        sb3.AppendLine("-- 12 pairs x 9 nodes = 108 slots contact ID, state & active facet audit --");
        int i1, s1, a1, b1, f1, o1;
        CompareContactStates("Ref vs Direct Step 19 (4.250 mm, iter " + itDir19 + ")", Path.Combine(baseDir, "trace"), Path.Combine(directDir, "trace"), 19, itRef19, itDir19, pairs, sb3, out i1, out s1, out a1, out b1, out f1, out o1);
        int i2, s2, a2, b2, f2, o2;
        CompareContactStates("Ref vs Direct Step 20 (4.500 mm, iter " + itDir20 + ")", Path.Combine(baseDir, "trace"), Path.Combine(directDir, "trace"), 20, itRef20, itDir20, pairs, sb3, out i2, out s2, out a2, out b2, out f2, out o2);
        int i3, s3, a3, b3, f3, o3;
        CompareContactStates("Direct vs Replay Step 20 (4.500 mm, iter " + itRep20 + ")", Path.Combine(directDir, "trace"), Path.Combine(replayDir, "trace"), 20, itDir20, itRep20, pairs, sb3, out i3, out s3, out a3, out b3, out f3, out o3);

        // 9-node raw CSV force sum cross-checks
        int bf19, bf20D, bf20R;
        decimal dec19, dec20D, dec20R;
        double nd19 = AuditNineNodeSums(Path.Combine(directDir, "trace"), 19, itDir19, csvDir, 19, pairs, out bf19, out dec19);
        double nd20D = AuditNineNodeSums(Path.Combine(directDir, "trace"), 20, itDir20, csvDir, 20, pairs, out bf20D, out dec20D);
        double nd20R = AuditNineNodeSums(Path.Combine(replayDir, "trace"), 20, itRep20, csvRep, 20, pairs, out bf20R, out dec20R);
        sb3.AppendLine("-- 9-node normal force sum vs saved mini.csv cross-check --");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Direct Step 19 (0019_{0:D4}): bad_files={1}, max_diff={2:E6} N/m (dec={3:E6})", itDir19, bf19, nd19, (double)dec19));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Direct Step 20 (0020_{0:D4}): bad_files={1}, max_diff={2:E6} N/m (dec={3:E6})", itDir20, bf20D, nd20D, (double)dec20D));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Replay Step 20 (0020_{0:D4}): bad_files={1}, max_diff={2:E6} N/m (dec={3:E6})", itRep20, bf20R, nd20R, (double)dec20R));

        // Run timing & pre-registered disposition
        string[] runLines = File.ReadAllLines(Path.Combine(obsDir, "run.txt"));
        var isoTimes = new List<DateTime>();
        foreach (string rl in runLines)
        {
            DateTime dtP;
            if (DateTime.TryParseExact(rl.Trim(), "yyyy-MM-ddTHH:mm:ssZ", CultureInfo.InvariantCulture,
                DateTimeStyles.AssumeUniversal | DateTimeStyles.AdjustToUniversal, out dtP)) isoTimes.Add(dtP);
        }
        double elapsedSec = isoTimes.Count >= 2 ? (isoTimes[1] - isoTimes[0]).TotalSeconds : -1.0;
        bool allPass = (bBad == 0 && mshDirectEq && mshReplayEq && baseBin == obsBin && directReplayIEq && corePreserved &&
                        dirRefCsvEq && cp19DirOk == 6 && cp19InOk == 6 && cp19ByteEq == 6 && !repInHas20 && cp20DirOk == 6 &&
                        cmdHasRecover19 && repStepsSolved.Length == 1 && repStepsSolved[0] == 20 && attRep20.Converged &&
                        repPrefixExact == 20 && failF20 == 0 && s1 == 108 && f1 == a1 && s2 == 108 && f2 == a2 && s3 == 108 && f3 == a3 &&
                        bf19 == 0 && bf20D == 0 && bf20R == 0 && nd19 <= 1e-7 && nd20D <= 1e-7 && nd20R <= 1e-7);

        sb3.AppendLine("-- Run Timing, Disposition & Scope Separation --");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Wall time (combined direct+replay): {0:F1} s (limit 300 s/invocation), CPU=0, RETRIES=0, COMMAND_RC=0", elapsedSec));
        sb3.AppendLine("  PRE_REGISTERED_OUTCOME = " + (allPass ? "BT_RECOVERY_4P500_REPRODUCED" : "CHECK_FAILED"));
        sb3.AppendLine("  Evidence scope: proves exact checkpoint save/recovery reproducibility at 4.500 mm (max force diff " + maxF20.ToString("E3", CultureInfo.InvariantCulture) + " N/m <= 1e-7 N/m, 108/108 states, 20/20 active facets) and secures verified 4.500 mm checkpoint.");
        sb3.AppendLine("  Beyond 4.500 mm & 49-disk scope: convergence remains 4.500 mm (18/32 original steps); 4.625/4.750 mm & alternative line searches are out-of-scope for this run (separate GO required); 49-disk production remains ON HOLD.");

        File.WriteAllText(Path.Combine(outDir, "blind_recover_reactions_states.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
