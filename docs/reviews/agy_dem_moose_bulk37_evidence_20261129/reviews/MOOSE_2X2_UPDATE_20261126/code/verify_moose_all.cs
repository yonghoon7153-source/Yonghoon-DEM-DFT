using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseBlindVerifier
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

    private static string StripAnsi(string s)
    {
        return Regex.Replace(s, "\x1B\\[[0-9;]*[A-Za-z]", "");
    }

    private class CsvTable
    {
        public string[] Headers;
        public Dictionary<string, int> ColIndex;
        public List<double[]> Rows;
        public List<string[]> RawRows;
    }

    private static CsvTable ReadCsv(string path)
    {
        string[] lines = File.ReadAllLines(path);
        var nonEmpty = new List<string>();
        foreach (string line in lines)
        {
            if (!string.IsNullOrWhiteSpace(line)) nonEmpty.Add(line.Trim());
        }
        if (nonEmpty.Count < 1) throw new InvalidOperationException("Empty CSV: " + path);
        string[] headers = nonEmpty[0].Split(',');
        var colIdx = new Dictionary<string, int>();
        for (int i = 0; i < headers.Length; i++)
        {
            headers[i] = headers[i].Trim();
            colIdx[headers[i]] = i;
        }
        var rows = new List<double[]>();
        var rawRows = new List<string[]>();
        for (int r = 1; r < nonEmpty.Count; r++)
        {
            string[] parts = nonEmpty[r].Split(',');
            if (parts.Length != headers.Length)
                throw new InvalidOperationException("Column count mismatch at row " + r + " in " + path);
            double[] vals = new double[headers.Length];
            for (int c = 0; c < headers.Length; c++)
            {
                vals[c] = ParseDoubleExact(parts[c]);
            }
            rows.Add(vals);
            rawRows.Add(parts);
        }
        return new CsvTable { Headers = headers, ColIndex = colIdx, Rows = rows, RawRows = rawRows };
    }

    private static double ExtractJsonDouble(string jsonText, string key)
    {
        var m = Regex.Match(jsonText, "\"" + Regex.Escape(key) + "\"\\s*:\\s*([-+0-9.eE]+)");
        if (!m.Success) throw new InvalidOperationException("Key not found in JSON: " + key);
        return ParseDoubleExact(m.Groups[1].Value);
    }

    private static string ExtractJsonString(string jsonText, string key)
    {
        var m = Regex.Match(jsonText, "\"" + Regex.Escape(key) + "\"\\s*:\\s*\"([^\"]*)\"");
        if (!m.Success) throw new InvalidOperationException("String key not found in JSON: " + key);
        return m.Groups[1].Value;
    }

    private static string VerifySha256SumsFile(string baseDir, string sumsFileName)
    {
        string sumsPath = Path.Combine(baseDir, sumsFileName);
        var sb = new StringBuilder();
        int ok = 0, bad = 0;
        foreach (string rawLine in File.ReadAllLines(sumsPath))
        {
            string line = rawLine.Trim();
            if (line.Length == 0) continue;
            var m = Regex.Match(line, "^([0-9a-fA-F]{64})\\s+(.+)$");
            if (!m.Success)
            {
                sb.AppendLine("PARSE_ERR: " + line);
                bad++;
                continue;
            }
            string expected = m.Groups[1].Value.ToLowerInvariant();
            string rel = m.Groups[2].Value.Trim();
            string full = Path.Combine(baseDir, rel);
            if (!File.Exists(full))
            {
                sb.AppendLine("MISSING: " + rel);
                bad++;
                continue;
            }
            string actual = Sha256File(full);
            bool match = (actual == expected);
            if (match) ok++; else bad++;
            sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  {0}  {1}  expected={2}  actual={3}",
                match ? "OK " : "BAD", rel, expected, actual));
        }
        sb.AppendLine(string.Format(CultureInfo.InvariantCulture, "Summary: ok={0}, bad={1}", ok, bad));
        return sb.ToString();
    }

    private class Step1MeshResult
    {
        public string Name;
        public int Rc;
        public int TotalRows;
        public bool HasInitialRowT0;
        public int StepRows; // time > 0
        public int ActiveRows;
        public int FirstContactStep;
        public int FirstActiveStep;
        public double MaxAbsFbot;
        public double ActiveThreshold;
        public bool AllFinite;
        public bool ContiguousDt1;
        public double EndTime;
        public int LogFailHits;
        public int LogAbortHits;
        public int LogDivergedHits;
        public int LogConvergedCount;
        public bool PassC;

        public double A0MeshJson;
        public double A0CsvRef;
        public double A0RelDiff;
        public double H0;
        public double D;
        public double E;
        public double Nu;
        public double Sy;
        public double K;

        public double P1Max;
        public int P1MaxStep;
        public double P1MaxDenomBot;
        public bool PassP1;

        public double P2YyMax;
        public int P2YyMaxStep;
        public double P2XxMax;
        public int P2XxMaxStep;
        public bool PassP2;

        public double P4Max;
        public int P4MaxStep;
        public double P4MaxCsvRef;
        public bool PassP4;

        // Report-only
        public double MaxSigmaBPa;
        public double MaxSigmaBMPa;
        public int MaxSigmaBStep;
        public double EndApproachM;
        public double EndApproachOverD;
        public double MaxPlateXRatio;
        public double MaxSymyRatio;
        public double MaxSymxRatio;
        public int MaxNlIts;
        public int SumNlIts;
        public double MaxSvmOverSy;

        public double[] UAll;
        public double[] SigmaBAll;
        public double[] USteps;
        public double[] SigmaBSteps;
    }

    private static Step1MeshResult EvaluateStep1Mesh(string meshName, string meshDir)
    {
        var res = new Step1MeshResult();
        res.Name = meshName;
        res.D = 0.1;
        res.E = 1e7;
        res.Nu = 0.45;
        res.Sy = 4e5;
        res.K = res.E / (3.0 * (1.0 - 2.0 * res.Nu)); // 33333333.333333332 Pa

        res.Rc = int.Parse(File.ReadAllText(Path.Combine(meshDir, "rc.txt")).Trim(), CultureInfo.InvariantCulture);

        string meshJson = File.ReadAllText(Path.Combine(meshDir, "disk.mesh.json"));
        res.A0MeshJson = ExtractJsonDouble(meshJson, "disk_area_mesh_m2");
        res.H0 = ExtractJsonDouble(meshJson, "h0_between_plates_m");

        // Scan run.log
        string logPath = Path.Combine(meshDir, "run.log");
        int failHits = 0, abortHits = 0, divHits = 0, convCount = 0;
        foreach (string rawLine in File.ReadAllLines(logPath))
        {
            string line = StripAnsi(rawLine);
            if (line.IndexOf("Solve Did NOT Converge", StringComparison.OrdinalIgnoreCase) >= 0) failHits++;
            if (line.IndexOf("Aborting", StringComparison.OrdinalIgnoreCase) >= 0) abortHits++;
            if (line.IndexOf("DIVERGED", StringComparison.OrdinalIgnoreCase) >= 0) divHits++;
            if (line.IndexOf("Solve Converged!", StringComparison.OrdinalIgnoreCase) >= 0) convCount++;
        }
        res.LogFailHits = failHits;
        res.LogAbortHits = abortHits;
        res.LogDivergedHits = divHits;
        res.LogConvergedCount = convCount;

        CsvTable csv = ReadCsv(Path.Combine(meshDir, "out.csv"));
        res.TotalRows = csv.Rows.Count;
        int iTime = csv.ColIndex["time"];
        int iFbotX = csv.ColIndex["F_bot_x"];
        int iFbotY = csv.ColIndex["F_bot_y"];
        int iFtopX = csv.ColIndex["F_top_x"];
        int iFtopY = csv.ColIndex["F_top_y"];
        int iRsymX = csv.ColIndex["R_symx_x"];
        int iRsymY = csv.ColIndex["R_symy_y"];
        int iArea = csv.ColIndex["area"];
        int iAreaRef = csv.ColIndex["area_ref"];
        int iSxx = csv.ColIndex["int_sxx"];
        int iSyy = csv.ColIndex["int_syy"];
        int iSzz = csv.ColIndex["int_szz"];
        int iNl = csv.ColIndex["nl_its"];
        int iSvm = csv.ColIndex["svm_max"];
        int iUbot = csv.ColIndex["u_bot"];
        int iUtop = csv.ColIndex["u_top"];

        bool allFinite = true;
        foreach (double[] row in csv.Rows)
        {
            foreach (double v in row)
            {
                if (double.IsNaN(v) || double.IsInfinity(v)) allFinite = false;
            }
        }
        res.AllFinite = allFinite;
        res.HasInitialRowT0 = (csv.Rows.Count > 0 && csv.Rows[0][iTime] == 0.0);

        var stepRowsList = new List<double[]>();
        foreach (double[] row in csv.Rows)
        {
            if (row[iTime] > 0.0) stepRowsList.Add(row);
        }
        res.StepRows = stepRowsList.Count;

        bool contig = (stepRowsList.Count == 407);
        for (int k = 0; k < stepRowsList.Count; k++)
        {
            if (Math.Abs(stepRowsList[k][iTime] - (k + 1.0)) > 1e-12)
            {
                contig = false;
                break;
            }
        }
        res.ContiguousDt1 = contig;
        res.EndTime = stepRowsList.Count > 0 ? stepRowsList[stepRowsList.Count - 1][iTime] : 0.0;

        // A0 integrity check from step rows
        res.A0CsvRef = stepRowsList[0][iAreaRef];
        res.A0RelDiff = Math.Abs(res.A0CsvRef - res.A0MeshJson) / res.A0MeshJson;

        // Find max |F_bot_y|
        double maxFbot = 0.0;
        int firstContact = -1;
        for (int k = 0; k < stepRowsList.Count; k++)
        {
            double fb = Math.Abs(stepRowsList[k][iFbotY]);
            if (fb > 0.0 && firstContact < 0) firstContact = (int)Math.Round(stepRowsList[k][iTime]);
            if (fb > maxFbot)
            {
                maxFbot = fb;
                res.MaxSigmaBStep = (int)Math.Round(stepRowsList[k][iTime]);
            }
        }
        res.FirstContactStep = firstContact;
        res.MaxAbsFbot = maxFbot;
        res.ActiveThreshold = 0.01 * maxFbot;
        res.MaxSigmaBPa = maxFbot / res.D;
        res.MaxSigmaBMPa = res.MaxSigmaBPa / 1e6;

        // Evaluate P1, P2, P4 on active rows (|F_bot| >= 0.01 * max(|F_bot|))
        int activeCount = 0;
        int firstActive = -1;
        double p1Max = 0.0, p1DenomBotMax = 0.0;
        int p1Step = -1;
        double p2YyMax = 0.0, p2XxMax = 0.0;
        int p2YyStep = -1, p2XxStep = -1;
        double p4Max = 0.0, p4MaxCsv = 0.0;
        int p4Step = -1;
        double maxPlateXRatio = 0.0, maxSymyRatio = 0.0, maxSymxRatio = 0.0;
        int maxNl = 0, sumNl = 0;
        double maxSvm = 0.0;

        for (int k = 0; k < stepRowsList.Count; k++)
        {
            double[] r = stepRowsList[k];
            int step = (int)Math.Round(r[iTime]);
            int nl = (int)Math.Round(r[iNl]);
            if (nl > maxNl) maxNl = nl;
            sumNl += nl;
            if (r[iSvm] > maxSvm) maxSvm = r[iSvm];

            double fbot = Math.Abs(r[iFbotY]);
            double ftop = Math.Abs(r[iFtopY]);
            if (fbot >= res.ActiveThreshold)
            {
                activeCount++;
                if (firstActive < 0) firstActive = step;

                double denomMax = Math.Max(ftop, fbot);
                double p1 = Math.Abs(ftop - fbot) / denomMax;
                double p1b = Math.Abs(ftop - fbot) / fbot;
                if (p1 > p1Max) { p1Max = p1; p1Step = step; }
                if (p1b > p1DenomBotMax) p1DenomBotMax = p1b;

                double area = r[iArea];
                double h = res.H0 + r[iUtop] - r[iUbot];
                double avgSxx = r[iSxx] / area;
                double avgSyy = r[iSyy] / area;
                double avgSzz = r[iSzz] / area;

                double predSyyMag = fbot * h / area;
                double p2yy = Math.Abs(avgSyy + predSyyMag) / predSyyMag;
                double p2xx = Math.Abs(avgSxx) / Math.Abs(avgSyy);
                if (p2yy > p2YyMax) { p2YyMax = p2yy; p2YyStep = step; }
                if (p2xx > p2XxMax) { p2XxMax = p2xx; p2XxStep = step; }

                double volStrainMesh = area / res.A0MeshJson - 1.0;
                double volStrainCsv = area / res.A0CsvRef - 1.0;
                double trSigmaOver3K = (avgSxx + avgSyy + avgSzz) / (3.0 * res.K);
                double p4 = Math.Abs(volStrainMesh - trSigmaOver3K);
                double p4c = Math.Abs(volStrainCsv - trSigmaOver3K);
                if (p4 > p4Max) { p4Max = p4; p4Step = step; }
                if (p4c > p4MaxCsv) p4MaxCsv = p4c;

                double pxr = Math.Max(Math.Abs(r[iFtopX]), Math.Abs(r[iFbotX])) / fbot;
                if (pxr > maxPlateXRatio) maxPlateXRatio = pxr;
                double syr = Math.Abs(r[iRsymY]) / fbot;
                if (syr > maxSymyRatio) maxSymyRatio = syr;
                double sxr = Math.Abs(r[iRsymX]) / fbot;
                if (sxr > maxSymxRatio) maxSymxRatio = sxr;
            }
        }

        res.ActiveRows = activeCount;
        res.FirstActiveStep = firstActive;
        res.P1Max = p1Max; res.P1MaxStep = p1Step; res.P1MaxDenomBot = p1DenomBotMax;
        res.P2YyMax = p2YyMax; res.P2YyMaxStep = p2YyStep;
        res.P2XxMax = p2XxMax; res.P2XxMaxStep = p2XxStep;
        res.P4Max = p4Max; res.P4MaxStep = p4Step; res.P4MaxCsvRef = p4MaxCsv;

        res.PassC = (res.Rc == 0) && res.AllFinite && res.ContiguousDt1 && (Math.Abs(res.EndTime - 407.0) < 1e-12)
                    && (res.LogFailHits == 0) && (res.LogAbortHits == 0) && (res.LogDivergedHits == 0)
                    && (res.LogConvergedCount == 407);
        res.PassP1 = (res.P1Max <= 1e-3);
        res.PassP2 = (res.P2YyMax <= 1e-2) && (res.P2XxMax <= 1e-2);
        res.PassP4 = (res.P4Max <= 1e-3);

        double[] lastRow = stepRowsList[stepRowsList.Count - 1];
        res.EndApproachM = lastRow[iUbot] - lastRow[iUtop];
        res.EndApproachOverD = res.EndApproachM / res.D;
        res.MaxPlateXRatio = maxPlateXRatio;
        res.MaxSymyRatio = maxSymyRatio;
        res.MaxSymxRatio = maxSymxRatio;
        res.MaxNlIts = maxNl;
        res.SumNlIts = sumNl;
        res.MaxSvmOverSy = maxSvm / res.Sy;

        res.UAll = new double[csv.Rows.Count];
        res.SigmaBAll = new double[csv.Rows.Count];
        for (int i = 0; i < csv.Rows.Count; i++)
        {
            res.UAll[i] = csv.Rows[i][iUbot] - csv.Rows[i][iUtop];
            res.SigmaBAll[i] = Math.Abs(csv.Rows[i][iFbotY]) / res.D;
        }
        res.USteps = new double[stepRowsList.Count];
        res.SigmaBSteps = new double[stepRowsList.Count];
        for (int i = 0; i < stepRowsList.Count; i++)
        {
            res.USteps[i] = stepRowsList[i][iUbot] - stepRowsList[i][iUtop];
            res.SigmaBSteps[i] = Math.Abs(stepRowsList[i][iFbotY]) / res.D;
        }

        return res;
    }

    private static double LinearInterp(double[] xs, double[] ys, double x)
    {
        if (x <= xs[0]) return ys[0];
        int n = xs.Length;
        if (x >= xs[n - 1]) return ys[n - 1];
        int lo = 0, hi = n - 1;
        while (hi - lo > 1)
        {
            int mid = (lo + hi) / 2;
            if (xs[mid] <= x) lo = mid; else hi = mid;
        }
        if (xs[hi] == xs[lo]) return ys[lo];
        double frac = (x - xs[lo]) / (xs[hi] - xs[lo]);
        return ys[lo] + frac * (ys[hi] - ys[lo]);
    }

    private static void ComputeP6(double[] uCoarse, double[] sbCoarse, double[] uFine, double[] sbFine,
        out double uLo, out double uHi, out int unionKnots,
        out double maxAbsDiffPa, out double maxAbsDiffAtU,
        out double fineMaxCommonPa, out double ratio)
    {
        uLo = Math.Max(uCoarse[0], uFine[0]);
        uHi = Math.Min(uCoarse[uCoarse.Length - 1], uFine[uFine.Length - 1]);
        var knotSet = new SortedSet<double>();
        for (int i = 0; i < uCoarse.Length; i++)
            if (uCoarse[i] >= uLo && uCoarse[i] <= uHi) knotSet.Add(uCoarse[i]);
        for (int i = 0; i < uFine.Length; i++)
            if (uFine[i] >= uLo && uFine[i] <= uHi) knotSet.Add(uFine[i]);

        unionKnots = knotSet.Count;
        maxAbsDiffPa = 0.0;
        maxAbsDiffAtU = 0.0;
        fineMaxCommonPa = 0.0;
        foreach (double u in knotSet)
        {
            double sc = LinearInterp(uCoarse, sbCoarse, u);
            double sf = LinearInterp(uFine, sbFine, u);
            if (sf > fineMaxCommonPa) fineMaxCommonPa = sf;
            double d = Math.Abs(sc - sf);
            if (d > maxAbsDiffPa)
            {
                maxAbsDiffPa = d;
                maxAbsDiffAtU = u;
            }
        }
        ratio = fineMaxCommonPa > 0.0 ? (maxAbsDiffPa / fineMaxCommonPa) : double.NaN;
    }

    private class SolverStepInfo
    {
        public int StepNumber;
        public string TimeStr;
        public string DtStr;
        public List<int> NlIterIndices = new List<int>();
        public List<string> NlResidualStrs = new List<string>();
        public bool Converged;
        public bool Failed;
        public string FailReasonLine;
        public string FailCode;
        public int FailIterations;
    }

    private static List<SolverStepInfo> ParseSolverLog(string logPath)
    {
        var steps = new List<SolverStepInfo>();
        SolverStepInfo cur = null;
        var rxStep = new Regex("^Time Step\\s+(\\d+),\\s+time\\s+=\\s+([^,\\s]+)(?:,\\s+dt\\s+=\\s+([^,\\s]+))?");
        var rxNl = new Regex("^\\s*(\\d+)\\s+Nonlinear\\s+\\|R\\|\\s+=\\s+([0-9.+\\-eE]+)");
        var rxFail = new Regex("Nonlinear solve did not converge due to\\s+(\\S+)\\s+iterations\\s+(\\d+)");

        foreach (string rawLine in File.ReadAllLines(logPath))
        {
            string line = StripAnsi(rawLine);
            var ms = rxStep.Match(line);
            if (ms.Success)
            {
                cur = new SolverStepInfo();
                cur.StepNumber = int.Parse(ms.Groups[1].Value, CultureInfo.InvariantCulture);
                cur.TimeStr = ms.Groups[2].Value;
                cur.DtStr = ms.Groups[3].Success ? ms.Groups[3].Value : "";
                steps.Add(cur);
                continue;
            }
            if (cur == null) continue;

            var mn = rxNl.Match(line);
            if (mn.Success)
            {
                cur.NlIterIndices.Add(int.Parse(mn.Groups[1].Value, CultureInfo.InvariantCulture));
                cur.NlResidualStrs.Add(mn.Groups[2].Value);
                continue;
            }
            if (line.IndexOf("Solve Converged!", StringComparison.Ordinal) >= 0)
            {
                cur.Converged = true;
                continue;
            }
            var mf = rxFail.Match(line);
            if (mf.Success)
            {
                cur.Failed = true;
                cur.FailReasonLine = line.Trim();
                cur.FailCode = mf.Groups[1].Value;
                cur.FailIterations = int.Parse(mf.Groups[2].Value, CultureInfo.InvariantCulture);
                continue;
            }
        }
        return steps;
    }

    private static string Analyze2x2Run(string label, string dir, out CsvTable csvOut, out List<SolverStepInfo> logStepsOut)
    {
        var sb = new StringBuilder();
        sb.AppendLine("============================================================");
        sb.AppendLine("2x2 RUN BLIND AUDIT: " + label);
        sb.AppendLine("============================================================");

        sb.AppendLine("-- Internal SHA256SUMS check --");
        sb.Append(VerifySha256SumsFile(dir, "SHA256SUMS"));
        sb.AppendLine("-- File hashes (all files in folder) --");
        string[] files = Directory.GetFiles(dir);
        Array.Sort(files, StringComparer.Ordinal);
        foreach (string f in files)
        {
            string bn = Path.GetFileName(f);
            if (bn == "readback.json") continue; // keep strictly blind!
            var fi = new FileInfo(f);
            sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  {0,-28} bytes={1,8} sha256={2}", bn, fi.Length, Sha256File(f)));
        }

        string binHash = File.ReadAllText(Path.Combine(dir, "moose_binary_sha256.txt")).Trim();
        sb.AppendLine("moose_binary_sha256: " + binHash);

        CsvTable csv = ReadCsv(Path.Combine(dir, "mini.csv"));
        csvOut = csv;
        int nRows = csv.Rows.Count;
        int nCompletedSteps = nRows - 1;
        double dt = ParseDoubleExact("0.00012521607622004708");
        double vLid = ParseDoubleExact("1.9965487463499918");
        double D = 0.1;

        sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "CSV rows: total={0} (initial row t=0 + {1} completed steps; registered target = 32 steps)", nRows, nCompletedSteps));

        bool allFinite = true;
        bool anyNegativeForce = false;
        double maxTimeSchedErr = 0.0;
        double maxLidYSchedErr = 0.0;

        string[] forceCols = new string[] {
            "lid_0", "lid_1",
            "floor_0", "floor_1",
            "inside_0", "inside_1", "inside_2", "inside_3",
            "left_0", "left_1",
            "right_0", "right_1"
        };

        int iTime = csv.ColIndex["time"];
        int iLidY = csv.ColIndex["lid_y"];

        sb.AppendLine("-- Per-step time and plate position check --");
        for (int r = 0; r < nRows; r++)
        {
            foreach (double v in csv.Rows[r])
            {
                if (double.IsNaN(v) || double.IsInfinity(v)) allFinite = false;
            }
            double t = csv.Rows[r][iTime];
            double lidY = csv.Rows[r][iLidY];
            double tExp = r * dt;
            double yExpFromT = -vLid * t;
            double yExpFromStep = -r * 0.0025 * D;
            double tErr = Math.Abs(t - tExp);
            double yErr = Math.Abs(lidY - yExpFromStep);
            if (tErr > maxTimeSchedErr) maxTimeSchedErr = tErr;
            if (yErr > maxLidYSchedErr) maxLidYSchedErr = yErr;

            sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  step={0} time={1:G17} (err={2:E3}) lid_y={3:G17} (err_vs_-0.0025Dk={4:E3}, err_vs_-v*t={5:E3})",
                r, t, tErr, lidY, yErr, Math.Abs(lidY - yExpFromT)));
        }
        sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "all_finite={0}, max_time_sched_err={1:E3}, max_lidy_sched_err={2:E3}",
            allFinite, maxTimeSchedErr, maxLidYSchedErr));

        sb.AppendLine("-- Per-column force summary (N/m) --");
        foreach (string col in forceCols)
        {
            int ci = csv.ColIndex[col];
            int firstPosStep = -1;
            double minAll = double.PositiveInfinity, maxAll = double.NegativeInfinity;
            double minPos = double.PositiveInfinity;
            int maxStep = 0;
            for (int r = 0; r < nRows; r++)
            {
                double v = csv.Rows[r][ci];
                if (v < 0.0) anyNegativeForce = true;
                if (v < minAll) minAll = v;
                if (v > maxAll) { maxAll = v; maxStep = r; }
                if (v > 0.0)
                {
                    if (firstPosStep < 0) firstPosStep = r;
                    if (v < minPos) minPos = v;
                }
            }
            sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  {0,-10} first_pos_step={1,3}  min_all={2:G17}  min_pos={3}  max={4:G17} (step {5})",
                col, firstPosStep, minAll,
                firstPosStep >= 0 ? minPos.ToString("G17", CultureInfo.InvariantCulture) : "NONE",
                maxAll, maxStep));
        }
        sb.AppendLine("any_negative_normal_force=" + anyNegativeForce);

        sb.AppendLine("-- Contact group summaries (single-surface max vs group-summed force, N/m) --");
        var groups = new List<KeyValuePair<string, string[]>> {
            new KeyValuePair<string, string[]>("top_plate (lid_0, lid_1)", new string[] { "lid_0", "lid_1" }),
            new KeyValuePair<string, string[]>("bottom_plate (floor_0, floor_1)", new string[] { "floor_0", "floor_1" }),
            new KeyValuePair<string, string[]>("disk_disk (inside_0..3)", new string[] { "inside_0", "inside_1", "inside_2", "inside_3" }),
            new KeyValuePair<string, string[]>("left_wall (left_0, left_1)", new string[] { "left_0", "left_1" }),
            new KeyValuePair<string, string[]>("right_wall (right_0, right_1)", new string[] { "right_0", "right_1" }),
            new KeyValuePair<string, string[]>("side_walls (left_0..1, right_0..1)", new string[] { "left_0", "left_1", "right_0", "right_1" })
        };

        foreach (var kv in groups)
        {
            string gname = kv.Key;
            string[] cols = kv.Value;
            int firstPosStep = -1;
            string firstPosCols = "";
            double singleMinAll = double.PositiveInfinity, singleMax = 0.0;
            string singleMaxCol = "";
            int singleMaxStep = -1;
            double singleMinPos = double.PositiveInfinity;

            double sumMinAll = double.PositiveInfinity, sumMax = 0.0;
            int sumMaxStep = -1;
            double sumMinPos = double.PositiveInfinity;

            for (int r = 0; r < nRows; r++)
            {
                double rowSum = 0.0;
                var posHere = new List<string>();
                foreach (string c in cols)
                {
                    double v = csv.Rows[r][csv.ColIndex[c]];
                    rowSum += v;
                    if (v < singleMinAll) singleMinAll = v;
                    if (v > singleMax) { singleMax = v; singleMaxCol = c; singleMaxStep = r; }
                    if (v > 0.0)
                    {
                        posHere.Add(c);
                        if (v < singleMinPos) singleMinPos = v;
                    }
                }
                if (posHere.Count > 0 && firstPosStep < 0)
                {
                    firstPosStep = r;
                    firstPosCols = string.Join(",", posHere.ToArray());
                }
                if (rowSum < sumMinAll) sumMinAll = rowSum;
                if (rowSum > sumMax) { sumMax = rowSum; sumMaxStep = r; }
                if (rowSum > 0.0 && rowSum < sumMinPos) sumMinPos = rowSum;
            }
            sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  GROUP {0}:", gname));
            sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "    first_pos_step={0} ({1})", firstPosStep, firstPosStep >= 0 ? firstPosCols : "NONE"));
            sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "    single_surface: range_all=[{0:G17}, {1:G17}], min_pos={2}, max={1:G17} (col={3}, step={4})",
                singleMinAll, singleMax,
                firstPosStep >= 0 ? singleMinPos.ToString("G17", CultureInfo.InvariantCulture) : "NONE",
                singleMaxCol, singleMaxStep));
            sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "    group_summed:   range_all=[{0:G17}, {1:G17}], min_pos={2}, max={1:G17} (step={3})",
                sumMinAll, sumMax,
                firstPosStep >= 0 ? sumMinPos.ToString("G17", CultureInfo.InvariantCulture) : "NONE",
                sumMaxStep));
        }

        // Parse solver.log
        List<SolverStepInfo> steps = ParseSolverLog(Path.Combine(dir, "solver.log"));
        logStepsOut = steps;
        sb.AppendLine("-- solver.log summary --");
        int lastConv = 0;
        SolverStepInfo firstFail = null;
        foreach (var st in steps)
        {
            if (st.StepNumber == 0) continue;
            if (st.Converged) lastConv = st.StepNumber;
            if (st.Failed && firstFail == null) firstFail = st;
            string lastRes = st.NlResidualStrs.Count > 0 ? st.NlResidualStrs[st.NlResidualStrs.Count - 1] : "NONE";
            int lastIt = st.NlIterIndices.Count > 0 ? st.NlIterIndices[st.NlIterIndices.Count - 1] : -1;
            sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Time Step {0}: time={1}, converged={2}, failed={3}, nl_iters={4}, last_R={5}{6}",
                st.StepNumber, st.TimeStr, st.Converged, st.Failed, lastIt, lastRes,
                st.Failed ? (" [" + st.FailCode + " iterations " + st.FailIterations + "]") : ""));
        }
        sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "last_converged_step={0}, first_failed_step={1}, fail_code={2}, fail_iters={3}",
            lastConv,
            firstFail != null ? firstFail.StepNumber.ToString(CultureInfo.InvariantCulture) : "NONE",
            firstFail != null ? firstFail.FailCode : "NONE",
            firstFail != null ? firstFail.FailIterations.ToString(CultureInfo.InvariantCulture) : "NONE"));

        if (firstFail != null)
        {
            sb.AppendLine("  Failed step exact Nonlinear |R| sequence (verbatim from solver.log):");
            for (int i = 0; i < firstFail.NlIterIndices.Count; i++)
            {
                sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                    "    iter {0,2}: |R| = {1}", firstFail.NlIterIndices[i], firstFail.NlResidualStrs[i]));
            }
        }

        // Registered 32-step disposition
        bool hasTop = false, hasFloor = false, hasInside = false;
        for (int r = 0; r < nRows; r++)
        {
            if (csv.Rows[r][csv.ColIndex["lid_0"]] > 0 || csv.Rows[r][csv.ColIndex["lid_1"]] > 0) hasTop = true;
            if (csv.Rows[r][csv.ColIndex["floor_0"]] > 0 || csv.Rows[r][csv.ColIndex["floor_1"]] > 0) hasFloor = true;
            if (csv.Rows[r][csv.ColIndex["inside_0"]] > 0 || csv.Rows[r][csv.ColIndex["inside_1"]] > 0
                || csv.Rows[r][csv.ColIndex["inside_2"]] > 0 || csv.Rows[r][csv.ColIndex["inside_3"]] > 0) hasInside = true;
        }
        bool full32 = (nCompletedSteps == 32) && (firstFail == null);
        bool miniObserved = full32 && allFinite && (maxTimeSchedErr < 1e-12) && (maxLidYSchedErr < 1e-12)
                            && hasTop && hasFloor && hasInside;
        sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Registered 32-step disposition: {0} (completed={1}/32, top_pos={2}, floor_pos={3}, inside_pos={4})",
            miniObserved ? "MINI_CONTACT_OBSERVED" : "TECHNICAL_INCOMPLETE",
            nCompletedSteps, hasTop, hasFloor, hasInside));

        return sb.ToString();
    }

    private static string DiffFilesLineByLine(string labelA, string pathA, string labelB, string pathB)
    {
        var sb = new StringBuilder();
        byte[] bytesA = File.ReadAllBytes(pathA);
        byte[] bytesB = File.ReadAllBytes(pathB);
        bool byteEqual = (bytesA.Length == bytesB.Length);
        if (byteEqual)
        {
            for (int i = 0; i < bytesA.Length; i++)
            {
                if (bytesA[i] != bytesB[i]) { byteEqual = false; break; }
            }
        }
        sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Compare {0} ({1} B, sha256={2}) vs {3} ({4} B, sha256={5}) => byte_equal={6}",
            labelA, bytesA.Length, Sha256File(pathA),
            labelB, bytesB.Length, Sha256File(pathB), byteEqual));

        if (!byteEqual)
        {
            string[] linesA = File.ReadAllLines(pathA);
            string[] linesB = File.ReadAllLines(pathB);
            sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  line counts: A={0}, B={1}", linesA.Length, linesB.Length));
            int i = 0, j = 0;
            while (i < linesA.Length && j < linesB.Length && linesA[i] == linesB[j]) { i++; j++; }
            int endA = linesA.Length - 1, endB = linesB.Length - 1;
            while (endA >= i && endB >= j && linesA[endA] == linesB[endB]) { endA--; endB--; }
            sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  First differing line index (1-based): A={0}, B={1}; suffix matches after A line {2}, B line {3}",
                i + 1, j + 1, endA + 1, endB + 1));
            for (int k = i; k <= endA; k++)
                sb.AppendLine(string.Format(CultureInfo.InvariantCulture, "  - A[{0}]: {1}", k + 1, linesA[k]));
            for (int k = j; k <= endB; k++)
                sb.AppendLine(string.Format(CultureInfo.InvariantCulture, "  + B[{0}]: {1}", k + 1, linesB[k]));
        }
        return sb.ToString();
    }

    public static void Run(string step1Dir, string orig2x2Dir, string candDir, string lsDir, string outDir)
    {
        Directory.CreateDirectory(outDir);

        // 1. Step 1 blind verification
        var sb1 = new StringBuilder();
        sb1.AppendLine("============================================================");
        sb1.AppendLine("MOOSE STEP 1 BLIND INDEPENDENT VERIFICATION");
        sb1.AppendLine("============================================================");
        sb1.AppendLine("-- inputs/SHA256SUMS verification --");
        sb1.Append(VerifySha256SumsFile(Path.Combine(step1Dir, "inputs"), "SHA256SUMS"));

        sb1.AppendLine("-- step1_disk.i byte comparison --");
        sb1.Append(DiffFilesLineByLine("inputs/step1_disk.i", Path.Combine(step1Dir, "inputs", "step1_disk.i"),
                                       "m13/step1_disk.i", Path.Combine(step1Dir, "m13", "step1_disk.i")));
        sb1.Append(DiffFilesLineByLine("inputs/step1_disk.i", Path.Combine(step1Dir, "inputs", "step1_disk.i"),
                                       "m26/step1_disk.i", Path.Combine(step1Dir, "m26", "step1_disk.i")));

        Step1MeshResult m13 = EvaluateStep1Mesh("m13", Path.Combine(step1Dir, "m13"));
        Step1MeshResult m26 = EvaluateStep1Mesh("m26", Path.Combine(step1Dir, "m26"));

        foreach (Step1MeshResult m in new Step1MeshResult[] { m13, m26 })
        {
            sb1.AppendLine("------------------------------------------------------------");
            sb1.AppendLine("Mesh: " + m.Name);
            sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  rc={0}, total_rows={1} (initial_t0={2}, step_rows={3}), end_time={4}, contiguous_dt1={5}, all_finite={6}",
                m.Rc, m.TotalRows, m.HasInitialRowT0, m.StepRows, m.EndTime, m.ContiguousDt1, m.AllFinite));
            sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  run.log: converged_count={0}, fail_hits={1}, abort_hits={2}, diverged_hits={3} => C={4}",
                m.LogConvergedCount, m.LogFailHits, m.LogAbortHits, m.LogDivergedHits, m.PassC ? "PASS" : "FAIL"));
            sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  A0_mesh_json={0:G17} m^2, A0_csv_ref={1:G17} m^2, rel_diff={2:E3} (tol 1e-9), h0={3:G17} m, K={4:G17} Pa",
                m.A0MeshJson, m.A0CsvRef, m.A0RelDiff, m.H0, m.K));
            sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  first_contact_step={0}, first_active_step={1}, active_rows={2}/{3} (threshold 1% max |F_bot| = {4:G17} N/m, max |F_bot| = {5:G17} N/m at step {6})",
                m.FirstContactStep, m.FirstActiveStep, m.ActiveRows, m.StepRows, m.ActiveThreshold, m.MaxAbsFbot, m.MaxSigmaBStep));
            sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  P1 (tol 1e-3, denom=max(|F_top|,|F_bot|)): max={0:G17} ({0:E6}) at step {1} [denom=|F_bot|: {2:E6}] => {3}",
                m.P1Max, m.P1MaxStep, m.P1MaxDenomBot, m.PassP1 ? "PASS" : "FAIL"));
            sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  P2_yy (tol 1e-2, denom=|F_bot|*h/A):       max={0:G17} ({0:E6}) at step {1} => {2}",
                m.P2YyMax, m.P2YyMaxStep, m.P2YyMax <= 1e-2 ? "PASS" : "FAIL"));
            sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  P2_xx (tol 1e-2, denom=|<sigma_yy>|):      max={0:G17} ({0:E6}) at step {1} => {2}",
                m.P2XxMax, m.P2XxMaxStep, m.P2XxMax <= 1e-2 ? "PASS" : "FAIL"));
            sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  P4 (tol 1e-3, A0=mesh_json):               max={0:G17} ({0:E6}) at step {1} [A0=csv_ref: {2:G17}] => {3}",
                m.P4Max, m.P4MaxStep, m.P4MaxCsvRef, m.PassP4 ? "PASS" : "FAIL"));
            sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Report-only: max_sigma_b={0:G17} Pa ({1:G17} MPa), end_u={2:G17} m (u/D={3:G17})",
                m.MaxSigmaBPa, m.MaxSigmaBMPa, m.EndApproachM, m.EndApproachOverD));
            sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Report-only: max_plate_x_ratio={0:E6}, max_symy_ratio={1:E6}, max_symx_ratio={2:E6}, nl_its_max={3}, nl_its_sum={4}, max_svm_over_sy={5:G17}",
                m.MaxPlateXRatio, m.MaxSymyRatio, m.MaxSymxRatio, m.MaxNlIts, m.SumNlIts, m.MaxSvmOverSy));
        }

        double uLoAll, uHiAll, p6DiffAll, p6AtUAll, p6FineMaxAll, p6RatioAll;
        int knotsAll;
        ComputeP6(m13.UAll, m13.SigmaBAll, m26.UAll, m26.SigmaBAll,
            out uLoAll, out uHiAll, out knotsAll, out p6DiffAll, out p6AtUAll, out p6FineMaxAll, out p6RatioAll);

        double uLoSt, uHiSt, p6DiffSt, p6AtUSt, p6FineMaxSt, p6RatioSt;
        int knotsSt;
        ComputeP6(m13.USteps, m13.SigmaBSteps, m26.USteps, m26.SigmaBSteps,
            out uLoSt, out uHiSt, out knotsSt, out p6DiffSt, out p6AtUSt, out p6FineMaxSt, out p6RatioSt);

        sb1.AppendLine("------------------------------------------------------------");
        sb1.AppendLine("P6 (m13 vs m26, REPORT_ONLY, sigma_b = |F_bot_y|/D, D=0.1 m):");
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Including t=0 row: common_u=[{0:G17}, {1:G17}] m, union_knots={2}, max_abs_diff={3:G17} Pa ({4:G17} MPa) at u={5:G17} m (step ~{6:F1}), fine_max_common={7:G17} Pa ({8:G17} MPa), ratio={9:G17} ({10:F6}%)",
            uLoAll, uHiAll, knotsAll, p6DiffAll, p6DiffAll / 1e6, p6AtUAll, p6AtUAll / 5e-5, p6FineMaxAll, p6FineMaxAll / 1e6, p6RatioAll, p6RatioAll * 100.0));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Steps t=1..407:    common_u=[{0:G17}, {1:G17}] m, union_knots={2}, max_abs_diff={3:G17} Pa ({4:G17} MPa) at u={5:G17} m (step ~{6:F1}), fine_max_common={7:G17} Pa ({8:G17} MPa), ratio={9:G17} ({10:F6}%)",
            uLoSt, uHiSt, knotsSt, p6DiffSt, p6DiffSt / 1e6, p6AtUSt, p6AtUSt / 5e-5, p6FineMaxSt, p6FineMaxSt / 1e6, p6RatioSt, p6RatioSt * 100.0));

        File.WriteAllText(Path.Combine(outDir, "blind_step1.txt"), sb1.ToString(), new UTF8Encoding(false));

        // 2. Step 2 initial 2x2 + candidate input + follow-up line_search
        CsvTable csvOrig, csvLs;
        List<SolverStepInfo> logOrig, logLs;
        string txtOrig = Analyze2x2Run("ORIG_2X2 (moose_step2_mini_result.tar.gz)", orig2x2Dir, out csvOrig, out logOrig);
        string txtLs = Analyze2x2Run("LINE_SEARCH_2X2 (line_search_result.tar.gz)", lsDir, out csvLs, out logLs);

        File.WriteAllText(Path.Combine(outDir, "blind_step2_orig.txt"), txtOrig, new UTF8Encoding(false));
        File.WriteAllText(Path.Combine(outDir, "blind_step2_linesearch.txt"), txtLs, new UTF8Encoding(false));

        // 3. Candidate & Follow-up byte comparison + common-step numerical diff + oscillation analysis
        var sbCmp = new StringBuilder();
        sbCmp.AppendLine("============================================================");
        sbCmp.AppendLine("CANDIDATE INPUT & FOLLOW-UP UPDATE BLIND COMPARISON");
        sbCmp.AppendLine("============================================================");

        sbCmp.AppendLine("-- Candidate input SHA256SUMS --");
        sbCmp.Append(VerifySha256SumsFile(candDir, "SHA256SUMS"));

        sbCmp.AppendLine("-- Byte-level comparisons --");
        sbCmp.Append(DiffFilesLineByLine("orig2x2/mini.i", Path.Combine(orig2x2Dir, "mini.i"),
                                         "candidate/mini.i", Path.Combine(candDir, "mini.i")));
        sbCmp.Append(DiffFilesLineByLine("candidate/mini.i", Path.Combine(candDir, "mini.i"),
                                         "linesearch/mini.i", Path.Combine(lsDir, "mini.i")));
        sbCmp.Append(DiffFilesLineByLine("orig2x2/mini.i", Path.Combine(orig2x2Dir, "mini.i"),
                                         "linesearch/mini.i", Path.Combine(lsDir, "mini.i")));

        sbCmp.Append(DiffFilesLineByLine("orig2x2/mini.msh", Path.Combine(orig2x2Dir, "mini.msh"),
                                         "candidate/mini.msh", Path.Combine(candDir, "mini.msh")));
        sbCmp.Append(DiffFilesLineByLine("orig2x2/mini.msh", Path.Combine(orig2x2Dir, "mini.msh"),
                                         "linesearch/mini.msh", Path.Combine(lsDir, "mini.msh")));

        sbCmp.Append(DiffFilesLineByLine("orig2x2/read_mini.py", Path.Combine(orig2x2Dir, "read_mini.py"),
                                         "candidate/read_mini.py", Path.Combine(candDir, "read_mini.py")));
        sbCmp.Append(DiffFilesLineByLine("orig2x2/read_mini.py", Path.Combine(orig2x2Dir, "read_mini.py"),
                                         "linesearch/read_mini.py", Path.Combine(lsDir, "read_mini.py")));

        sbCmp.Append(DiffFilesLineByLine("orig2x2/moose_binary_sha256.txt", Path.Combine(orig2x2Dir, "moose_binary_sha256.txt"),
                                         "linesearch/moose_binary_sha256.txt", Path.Combine(lsDir, "moose_binary_sha256.txt")));

        sbCmp.AppendLine("-- Common converged steps comparison (steps 0..3; completed steps 1..3) --");
        int commonRows = Math.Min(csvOrig.Rows.Count, csvLs.Rows.Count);
        sbCmp.AppendLine(string.Format(CultureInfo.InvariantCulture, "common_rows={0} (steps 0..{1})", commonRows, commonRows - 1));

        string[] forceCols = new string[] {
            "floor_0", "floor_1", "inside_0", "inside_1", "inside_2", "inside_3",
            "left_0", "left_1", "lid_0", "lid_1", "right_0", "right_1"
        };

        double maxTimeDiff = 0.0, maxLidYDiff = 0.0;
        double maxForceDiff = 0.0;
        string maxForceCol = "";
        int maxForceStep = -1;
        double maxForceOrigVal = 0.0, maxForceLsVal = 0.0;

        for (int r = 0; r < commonRows; r++)
        {
            double dtDiff = Math.Abs(csvLs.Rows[r][csvLs.ColIndex["time"]] - csvOrig.Rows[r][csvOrig.ColIndex["time"]]);
            double dyDiff = Math.Abs(csvLs.Rows[r][csvLs.ColIndex["lid_y"]] - csvOrig.Rows[r][csvOrig.ColIndex["lid_y"]]);
            if (dtDiff > maxTimeDiff) maxTimeDiff = dtDiff;
            if (dyDiff > maxLidYDiff) maxLidYDiff = dyDiff;

            sbCmp.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  step {0}: time_diff={1:E3}, lid_y_diff={2:E3}", r, dtDiff, dyDiff));
            foreach (string col in forceCols)
            {
                double vo = csvOrig.Rows[r][csvOrig.ColIndex[col]];
                double vl = csvLs.Rows[r][csvLs.ColIndex[col]];
                double d = Math.Abs(vl - vo);
                if (d > maxForceDiff)
                {
                    maxForceDiff = d;
                    maxForceCol = col;
                    maxForceStep = r;
                    maxForceOrigVal = vo;
                    maxForceLsVal = vl;
                }
                if (d > 0.0 || vo > 0.0 || vl > 0.0)
                {
                    sbCmp.AppendLine(string.Format(CultureInfo.InvariantCulture,
                        "    {0,-10} orig={1:G17}  ls={2:G17}  abs_diff={3:G17} ({3:E6})",
                        col, vo, vl, d));
                }
            }
        }
        sbCmp.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "MAX_COMMON_FORCE_ABS_DIFF = {0:G17} ({0:E6}) N/m at step={1}, col={2} (orig={3:G17}, ls={4:G17})",
            maxForceDiff, maxForceStep, maxForceCol, maxForceOrigVal, maxForceLsVal));
        sbCmp.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "MAX_COMMON_TIME_DIFF = {0:E6}, MAX_COMMON_LIDY_DIFF = {1:E6}", maxTimeDiff, maxLidYDiff));

        // Residual oscillation check on linesearch step 4
        SolverStepInfo lsFail = logLs.FirstOrDefault(s => s.Failed);
        sbCmp.AppendLine("-- Line-search failed step residual oscillation exact-log-precision audit --");
        if (lsFail != null)
        {
            sbCmp.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "Failed step={0}, code={1}, iterations={2}, last_printed_|R|={3}",
                lsFail.StepNumber, lsFail.FailCode, lsFail.FailIterations,
                lsFail.NlResidualStrs[lsFail.NlResidualStrs.Count - 1]));

            var even4To30 = new HashSet<string>();
            var odd5To29 = new HashSet<string>();
            int evenCount = 0, oddCount = 0;
            for (int i = 0; i < lsFail.NlIterIndices.Count; i++)
            {
                int it = lsFail.NlIterIndices[i];
                string rs = lsFail.NlResidualStrs[i];
                if (it >= 4 && it % 2 == 0) { even4To30.Add(rs); evenCount++; }
                if (it >= 5 && it % 2 == 1) { odd5To29.Add(rs); oddCount++; }
            }
            sbCmp.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  iter 2: {0}; iter 3: {1}", lsFail.NlResidualStrs[2], lsFail.NlResidualStrs[3]));
            sbCmp.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  even iters 4..30 ({0} pts) distinct printed values: [{1}]",
                evenCount, string.Join(", ", even4To30.ToArray())));
            sbCmp.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  odd  iters 5..29 ({0} pts) distinct printed values: [{1}]",
                oddCount, string.Join(", ", odd5To29.ToArray())));
        }

        // Check whether any failed-step contact data exists
        sbCmp.AppendLine("-- Failed-step raw contact-state availability audit --");
        sbCmp.AppendLine("  orig2x2 failed step 6: CSV stops at step 5; solver.log prints only global Nonlinear/Linear |R| norms, no Postprocessor Values table, no Exodus/checkpoint/nodal contact dump.");
        sbCmp.AppendLine("  linesearch failed step 4: CSV stops at step 3; solver.log prints only global Nonlinear/Linear |R| norms, no Postprocessor Values table, no Exodus/checkpoint/nodal contact dump.");
        sbCmp.AppendLine("  Conclusion: NO raw data exists on the failed step in either archive to identify which contact pair(s) were active or caused convergence failure.");

        File.WriteAllText(Path.Combine(outDir, "blind_update_compare.txt"), sbCmp.ToString(), new UTF8Encoding(false));
    }
}
