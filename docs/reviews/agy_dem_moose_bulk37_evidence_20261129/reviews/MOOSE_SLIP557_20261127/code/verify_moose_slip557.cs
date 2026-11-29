using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseSlip557BlindVerifier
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
        public string[] Headers;
        public Dictionary<string, int> ColIndex;
        public List<double[]> Rows;
    }

    private static CsvTable ReadCsv(string path)
    {
        string[] lines = File.ReadAllLines(path);
        var nonEmpty = new List<string>();
        foreach (string line in lines)
        {
            if (!string.IsNullOrWhiteSpace(line)) nonEmpty.Add(line.Trim());
        }
        string[] headers = nonEmpty[0].Split(',');
        var colIdx = new Dictionary<string, int>();
        for (int i = 0; i < headers.Length; i++)
        {
            headers[i] = headers[i].Trim();
            colIdx[headers[i]] = i;
        }
        var rows = new List<double[]>();
        for (int r = 1; r < nonEmpty.Count; r++)
        {
            string[] parts = nonEmpty[r].Split(',');
            double[] vals = new double[headers.Length];
            for (int c = 0; c < headers.Length; c++) vals[c] = ParseDoubleExact(parts[c]);
            rows.Add(vals);
        }
        return new CsvTable { Headers = headers, ColIndex = colIdx, Rows = rows };
    }

    private class SolverIterRec
    {
        public int Step;
        public int Iter;
        public string PrintedResStr;
        public double PrintedResVal;
        public Dictionary<long, string> DofStrs = new Dictionary<long, string>();
        public Dictionary<long, double> DofVals = new Dictionary<long, double>();
        public int DupCount;
        public int NonFiniteCount;
        public double ReconstructedNorm;
        public double RelNormDiff;
        public double AbsNormDiff;
    }

    private class SolverLogFull
    {
        public Dictionary<int, List<SolverIterRec>> ByStep = new Dictionary<int, List<SolverIterRec>>();
        public Dictionary<int, bool> StepConverged = new Dictionary<int, bool>();
        public Dictionary<int, string> StepFailCode = new Dictionary<int, string>();
        public Dictionary<int, int> StepFailIters = new Dictionary<int, int>();
    }

    private static SolverLogFull ParseSolverLog(string logPath)
    {
        var res = new SolverLogFull();
        var rxStep = new Regex("^Time Step\\s+(\\d+),\\s+time\\s+=\\s+([^,\\s]+)");
        var rxNl = new Regex("^\\s*(\\d+)\\s+Nonlinear\\s+\\|R\\|\\s+=\\s+([0-9.+\\-eE]+)");
        var rxFail = new Regex("Nonlinear solve did not converge due to\\s+(\\S+)\\s+iterations\\s+(\\d+)");
        var rxDbg = new Regex("^\\[DBG\\]\\[0\\]\\s+([-+0-9.eE]+)\\s+'(disp_[xy])'\\s+in subdomain\\(s\\)\\s+\\{[^}]*\\}\\s+at node\\s+(\\d+):");

        int curStep = -1;
        Dictionary<long, string> pendStr = null;
        Dictionary<long, double> pendVal = null;
        int pendDup = 0, pendNonFin = 0;

        using (var sr = new StreamReader(logPath))
        {
            string rawLine;
            while ((rawLine = sr.ReadLine()) != null)
            {
                string line = rawLine.IndexOf('\x1B') >= 0 ? StripAnsi(rawLine) : rawLine;
                if (line.StartsWith("Time Step "))
                {
                    var ms = rxStep.Match(line);
                    if (ms.Success)
                    {
                        curStep = int.Parse(ms.Groups[1].Value, CultureInfo.InvariantCulture);
                        if (!res.ByStep.ContainsKey(curStep)) res.ByStep[curStep] = new List<SolverIterRec>();
                        pendStr = null; pendVal = null;
                    }
                    continue;
                }
                if (curStep <= 0) continue;

                if (line.StartsWith("[DBG][0]"))
                {
                    if (line.IndexOf("Max ", StringComparison.Ordinal) >= 0 && line.IndexOf(" residuals", StringComparison.Ordinal) >= 0)
                    {
                        pendStr = new Dictionary<long, string>(1688);
                        pendVal = new Dictionary<long, double>(1688);
                        pendDup = 0; pendNonFin = 0;
                        continue;
                    }
                    if (pendVal != null)
                    {
                        var md = rxDbg.Match(line);
                        if (md.Success)
                        {
                            string vs = md.Groups[1].Value;
                            double v = ParseDoubleExact(vs);
                            int varIdx = md.Groups[2].Value == "disp_y" ? 1 : 0;
                            int nid = int.Parse(md.Groups[3].Value, CultureInfo.InvariantCulture);
                            if (double.IsNaN(v) || double.IsInfinity(v)) pendNonFin++;
                            long key = ((long)nid * 2L) + varIdx;
                            if (pendVal.ContainsKey(key)) pendDup++;
                            else { pendStr[key] = vs; pendVal[key] = v; }
                        }
                    }
                    continue;
                }

                if (line.IndexOf("Nonlinear |R|", StringComparison.Ordinal) >= 0)
                {
                    var mn = rxNl.Match(line);
                    if (mn.Success)
                    {
                        var rec = new SolverIterRec();
                        rec.Step = curStep;
                        rec.Iter = int.Parse(mn.Groups[1].Value, CultureInfo.InvariantCulture);
                        rec.PrintedResStr = mn.Groups[2].Value;
                        rec.PrintedResVal = ParseDoubleExact(rec.PrintedResStr);
                        if (pendVal != null)
                        {
                            rec.DofStrs = pendStr;
                            rec.DofVals = pendVal;
                            rec.DupCount = pendDup;
                            rec.NonFiniteCount = pendNonFin;
                            double sumSq = 0.0;
                            foreach (double v in pendVal.Values) sumSq += v * v;
                            rec.ReconstructedNorm = Math.Sqrt(sumSq);
                            rec.AbsNormDiff = Math.Abs(rec.ReconstructedNorm - rec.PrintedResVal);
                            rec.RelNormDiff = rec.PrintedResVal > 0.0 ? rec.AbsNormDiff / rec.PrintedResVal : rec.AbsNormDiff;
                            pendStr = null; pendVal = null;
                        }
                        res.ByStep[curStep].Add(rec);
                    }
                    continue;
                }

                if (line.IndexOf("Solve Converged!", StringComparison.Ordinal) >= 0)
                {
                    res.StepConverged[curStep] = true;
                    continue;
                }
                if (line.IndexOf("Nonlinear solve did not converge due to", StringComparison.Ordinal) >= 0)
                {
                    var mf = rxFail.Match(line);
                    if (mf.Success)
                    {
                        res.StepFailCode[curStep] = mf.Groups[1].Value;
                        res.StepFailIters[curStep] = int.Parse(mf.Groups[2].Value, CultureInfo.InvariantCulture);
                    }
                }
            }
        }
        return res;
    }

    private class SlipRow
    {
        public int Iter;
        public int Ms;
        public int El;
        public int Side;
        public double Nf;
        public double Fx, Fy;
        public double Tx, Ty;
        public double Nx, Ny;
        public double NormLenErr;
        public double Dx, Dy, Dmag;
        public double DvecLen;
        public double DmagAbsErr, DmagRelErr;
        public double SlipT;   // t . ds
        public double SlipN;   // n . ds
        public double ForceT;  // t . f_tan
        public double ForceTTot; // t . f_tot
        public double Px, Py;  // from geometry557
        public double StartYBackcalc; // Py - Dy
        public double RefX, RefY;
        public string ResStr;
        public double ResVal;
    }

    private static int SignWithFloor(double val, double floor)
    {
        if (Math.Abs(val) <= floor) return 0;
        return val > 0.0 ? 1 : -1;
    }

    public static void Run(string blindZipDir, string outDir)
    {
        Directory.CreateDirectory(outDir);
        string baseDir = Path.Combine(blindZipDir, "baseline");
        string obsDir = Path.Combine(blindZipDir, "observed");
        string[] pairs = new string[] {
            "floor_0", "floor_1", "inside_0", "inside_1", "inside_2", "inside_3",
            "left_0", "left_1", "lid_0", "lid_1", "right_0", "right_1"
        };

        // ============================================================
        // PART 1: Integrity, prefix, 0..3 mini.csv, 605 common CSVs, 67,520 DOF residuals
        // ============================================================
        var sb1 = new StringBuilder();
        sb1.AppendLine("============================================================");
        sb1.AppendLine("SLIP 557 BLIND AUDIT PART 1: INTEGRITY, PREFIX & 67520 DOFS");
        sb1.AppendLine("============================================================");

        int bOk = 0, bBad = 0;
        foreach (string rawLine in File.ReadAllLines(Path.Combine(blindZipDir, "SHA256SUMS")))
        {
            string line = rawLine.Trim();
            if (line.Length == 0) continue;
            var m = Regex.Match(line, "^([0-9a-fA-F]{64})\\s+(.+)$");
            if (!m.Success) { bBad++; continue; }
            string exp = m.Groups[1].Value.ToLowerInvariant();
            string rel = m.Groups[2].Value.Trim();
            string full = Path.Combine(blindZipDir, rel.Replace('/', Path.DirectorySeparatorChar));
            if (File.Exists(full) && Sha256File(full) == exp) bOk++; else bBad++;
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "blind_inputs.zip internal SHA256SUMS: ok={0}, bad={1}", bOk, bBad));

        byte[] baseI = File.ReadAllBytes(Path.Combine(baseDir, "mini.i"));
        byte[] obsI = File.ReadAllBytes(Path.Combine(obsDir, "mini.i"));
        bool prefixEq = (obsI.Length >= baseI.Length);
        if (prefixEq) for (int i = 0; i < baseI.Length; i++) if (obsI[i] != baseI[i]) { prefixEq = false; break; }
        string appText = Encoding.UTF8.GetString(obsI, baseI.Length, obsI.Length - baseI.Length);
        var appBlocks = new List<string>();
        foreach (string ln in appText.Split(new char[] { '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries))
            if (ln.StartsWith("[") && ln.EndsWith("]") && ln != "[]") appBlocks.Add(ln);

        bool meshEq = BytesEqual(File.ReadAllBytes(Path.Combine(baseDir, "mini.msh")),
                                 File.ReadAllBytes(Path.Combine(obsDir, "mini.msh")));
        string baseBin = File.ReadAllText(Path.Combine(baseDir, "solver.sha256")).Trim();
        string obsBin = File.ReadAllText(Path.Combine(obsDir, "solver.sha256")).Trim();

        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Input prefix byte-identical: {0} (baseline={1} B, observed={2} B, appended={3} B)",
            prefixEq, baseI.Length, obsI.Length, obsI.Length - baseI.Length));
        sb1.AppendLine("  baseline mini.i sha256 = " + Sha256File(Path.Combine(baseDir, "mini.i")));
        sb1.AppendLine("  observed mini.i sha256 = " + Sha256File(Path.Combine(obsDir, "mini.i")));
        sb1.AppendLine("  appended top-level blocks: " + string.Join(", ", appBlocks.ToArray()));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.msh byte-identical: {0} ({1} B, sha256={2})",
            meshEq, new FileInfo(Path.Combine(obsDir, "mini.msh")).Length, Sha256File(Path.Combine(obsDir, "mini.msh"))));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "solver.sha256 identical: {0} ({1})", baseBin == obsBin, obsBin));

        CsvTable csvBase = ReadCsv(Path.Combine(baseDir, "mini.csv"));
        CsvTable csvObs = ReadCsv(Path.Combine(obsDir, "mini.csv"));
        bool csvByteEq = BytesEqual(File.ReadAllBytes(Path.Combine(baseDir, "mini.csv")),
                                    File.ReadAllBytes(Path.Combine(obsDir, "mini.csv")));
        double maxTD = 0.0, maxYD = 0.0, maxFD = 0.0;
        for (int r = 0; r < csvBase.Rows.Count; r++)
        {
            maxTD = Math.Max(maxTD, Math.Abs(csvObs.Rows[r][csvObs.ColIndex["time"]] - csvBase.Rows[r][csvBase.ColIndex["time"]]));
            maxYD = Math.Max(maxYD, Math.Abs(csvObs.Rows[r][csvObs.ColIndex["lid_y"]] - csvBase.Rows[r][csvBase.ColIndex["lid_y"]]));
            foreach (string p in pairs)
                maxFD = Math.Max(maxFD, Math.Abs(csvObs.Rows[r][csvObs.ColIndex[p]] - csvBase.Rows[r][csvBase.ColIndex[p]]));
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "mini.csv (0..3 steps): rows={0}, byte_identical={1}, max_time_diff={2:E6}, max_lid_y_diff={3:E6}, max_48force_diff={4:E6} N/m",
            csvObs.Rows.Count, csvByteEq, maxTD, maxYD, maxFD));

        // 605 common trace CSVs
        string baseTrace = Path.Combine(baseDir, "trace");
        string obsTrace = Path.Combine(obsDir, "trace");
        string[] baseTraceFiles = Directory.GetFiles(baseTrace);
        int commonTotal = 0, commonByteEq = 0, commonByteDiff = 0;
        foreach (string bf in baseTraceFiles)
        {
            string of = Path.Combine(obsTrace, Path.GetFileName(bf));
            commonTotal++;
            if (File.Exists(of) && BytesEqual(File.ReadAllBytes(bf), File.ReadAllBytes(of))) commonByteEq++;
            else commonByteDiff++;
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Common trace CSVs (baseline vs observed): total={0}, byte_identical={1}, byte_diff={2}",
            commonTotal, commonByteEq, commonByteDiff));

        // Parse BOTH 7.8 MB solver.logs and compare ALL 40 printed norms AND ALL 67,520 signed DOF residuals
        var logBase = ParseSolverLog(Path.Combine(baseDir, "solver.log"));
        var logObs = ParseSolverLog(Path.Combine(obsDir, "solver.log"));

        int normCompared = 0, normExactStr = 0;
        int dofTotal = 0, dofExactStr = 0, dofMissing = 0, dofDup = 0, dofNonFin = 0;
        double maxNormDiff = 0.0, maxDofDiff = 0.0, maxReconRel = 0.0, maxReconAbs = 0.0;
        for (int s = 1; s <= 4; s++)
        {
            var lb = logBase.ByStep[s];
            var lo = logObs.ByStep[s];
            for (int i = 0; i < Math.Min(lb.Count, lo.Count); i++)
            {
                normCompared++;
                if (lb[i].PrintedResStr == lo[i].PrintedResStr) normExactStr++;
                maxNormDiff = Math.Max(maxNormDiff, Math.Abs(lo[i].PrintedResVal - lb[i].PrintedResVal));
                maxReconRel = Math.Max(maxReconRel, lo[i].RelNormDiff);
                maxReconAbs = Math.Max(maxReconAbs, lo[i].AbsNormDiff);
                dofDup += lo[i].DupCount;
                dofNonFin += lo[i].NonFiniteCount;
                if (lo[i].DofVals.Count != 1688) dofMissing += Math.Abs(1688 - lo[i].DofVals.Count);
                foreach (var kv in lb[i].DofVals)
                {
                    dofTotal++;
                    if (!lo[i].DofVals.ContainsKey(kv.Key)) { dofMissing++; continue; }
                    if (lo[i].DofStrs[kv.Key] == lb[i].DofStrs[kv.Key]) dofExactStr++;
                    double dd = Math.Abs(lo[i].DofVals[kv.Key] - kv.Value);
                    if (dd > maxDofDiff) maxDofDiff = dd;
                }
            }
            sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Step {0}: base_iters={1} (conv={2}, fail={3}), obs_iters={4} (conv={5}, fail={6})",
                s, lb.Count, logBase.StepConverged.ContainsKey(s),
                logBase.StepFailCode.ContainsKey(s) ? logBase.StepFailCode[s] + "/" + logBase.StepFailIters[s] : "NONE",
                lo.Count, logObs.StepConverged.ContainsKey(s),
                logObs.StepFailCode.ContainsKey(s) ? logObs.StepFailCode[s] + "/" + logObs.StepFailIters[s] : "NONE"));
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "All 40 printed |R| comparison: exact_str={0}/{1}, max_abs_diff={2:E6}; obs norm recon max_rel={3:E6}, max_abs={4:E6}",
            normExactStr, normCompared, maxNormDiff, maxReconRel, maxReconAbs));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "All 67,520 signed DOF residuals (baseline vs observed): total={0}, exact_str={1}, missing={2}, dup={3}, non_finite={4}, max_abs_diff={5:E6}",
            dofTotal, dofExactStr, dofMissing, dofDup, dofNonFin, maxDofDiff));

        File.WriteAllText(Path.Combine(outDir, "blind_slip557_integrity_repro.txt"), sb1.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 2: Step 4 (0..30) Node 557 direct join (shear + slip + geometry + solver.log)
        // ============================================================
        var step4Obs = logObs.ByStep[4];
        var resMap = new Dictionary<int, SolverIterRec>();
        foreach (var r in step4Obs) resMap[r.Iter] = r;

        var rows = new List<SlipRow>();
        int sMissing = 0, sDup = 0, sNonFin = 0, sVsShearMis = 0, sVsGeomMis = 0;
        var seen = new HashSet<int>();

        for (int it = 0; it <= 30; it++)
        {
            string pSlip = Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture, "contact_slip557_0004_{0:D4}.csv", it));
            string pShear = Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture, "contact_shear_inside_2_0004_{0:D4}.csv", it));
            string pGeom = Path.Combine(obsTrace, string.Format(CultureInfo.InvariantCulture, "contact_geometry557_0004_{0:D4}.csv", it));
            if (!File.Exists(pSlip) || !File.Exists(pShear) || !File.Exists(pGeom)) { sMissing++; continue; }

            CsvTable tSlip = ReadCsv(pSlip);
            CsvTable tShear = ReadCsv(pShear);
            CsvTable tGeom = ReadCsv(pGeom);

            double[] shRow = null, gmRow = null;
            foreach (double[] r in tShear.Rows) if ((int)Math.Round(r[tShear.ColIndex["id"]]) == 557) { shRow = r; break; }
            foreach (double[] r in tGeom.Rows) if ((int)Math.Round(r[tGeom.ColIndex["id"]]) == 557) { gmRow = r; break; }

            int found = 0;
            foreach (double[] r in tSlip.Rows)
            {
                if ((int)Math.Round(r[tSlip.ColIndex["id"]]) != 557) continue;
                found++;
                if (found > 1 || !seen.Add(it)) sDup++;
                foreach (double v in r) if (double.IsNaN(v) || double.IsInfinity(v)) sNonFin++;

                int ms = (int)Math.Round(r[tSlip.ColIndex["ms_inside_2"]]);
                int el = (int)Math.Round(r[tSlip.ColIndex["el_inside_2"]]);
                int side = (int)Math.Round(r[tSlip.ColIndex["side_inside_2"]]);
                double nf = r[tSlip.ColIndex["nf_inside_2"]];
                double fx = r[tSlip.ColIndex["fx_inside_2"]];
                double fy = r[tSlip.ColIndex["fy_inside_2"]];
                double tx = r[tSlip.ColIndex["tx_inside_2"]];
                double ty = r[tSlip.ColIndex["ty_inside_2"]];
                double nx = r[tSlip.ColIndex["nx_inside_2"]];
                double ny = r[tSlip.ColIndex["ny_inside_2"]];
                double dx = r[tSlip.ColIndex["dslip557_x"]];
                double dy = r[tSlip.ColIndex["dslip557_y"]];
                double dmag = r[tSlip.ColIndex["dslip557_magnitude"]];
                double rx = r[tSlip.ColIndex["x"]];
                double ry = r[tSlip.ColIndex["y"]];

                if (shRow == null ||
                    ms != (int)Math.Round(shRow[tShear.ColIndex["ms_inside_2"]]) ||
                    el != (int)Math.Round(shRow[tShear.ColIndex["el_inside_2"]]) ||
                    side != (int)Math.Round(shRow[tShear.ColIndex["side_inside_2"]]) ||
                    nf != shRow[tShear.ColIndex["nf_inside_2"]] ||
                    tx != shRow[tShear.ColIndex["tx_inside_2"]] ||
                    ty != shRow[tShear.ColIndex["ty_inside_2"]] ||
                    fx != shRow[tShear.ColIndex["fx_inside_2"]] ||
                    fy != shRow[tShear.ColIndex["fy_inside_2"]] ||
                    nx != shRow[tShear.ColIndex["nx_inside_2"]] ||
                    ny != shRow[tShear.ColIndex["ny_inside_2"]])
                    sVsShearMis++;

                double px = gmRow[tGeom.ColIndex["p557_x"]];
                double py = gmRow[tGeom.ColIndex["p557_y"]];
                if (gmRow == null ||
                    ms != (int)Math.Round(gmRow[tGeom.ColIndex["ms_inside_2"]]) ||
                    el != (int)Math.Round(gmRow[tGeom.ColIndex["el_inside_2"]]) ||
                    side != (int)Math.Round(gmRow[tGeom.ColIndex["side_inside_2"]]) ||
                    nf != gmRow[tGeom.ColIndex["nf_inside_2"]])
                    sVsGeomMis++;

                double nlen = Math.Sqrt(nx * nx + ny * ny);
                double tanX = -ny, tanY = nx;
                double dvecLen = Math.Sqrt(dx * dx + dy * dy);
                double dmagAbs = Math.Abs(dvecLen - dmag);
                double dmagRel = dmag > 0.0 ? dmagAbs / dmag : dmagAbs;
                double slipT = tanX * dx + tanY * dy;
                double slipN = nx * dx + ny * dy;
                double forceT = tanX * tx + tanY * ty;
                double forceTTot = tanX * fx + tanY * fy;

                rows.Add(new SlipRow {
                    Iter = it, Ms = ms, El = el, Side = side, Nf = nf,
                    Fx = fx, Fy = fy, Tx = tx, Ty = ty, Nx = nx, Ny = ny,
                    NormLenErr = Math.Abs(nlen - 1.0),
                    Dx = dx, Dy = dy, Dmag = dmag, DvecLen = dvecLen,
                    DmagAbsErr = dmagAbs, DmagRelErr = dmagRel,
                    SlipT = slipT, SlipN = slipN,
                    ForceT = forceT, ForceTTot = forceTTot,
                    Px = px, Py = py, StartYBackcalc = py - dy,
                    RefX = rx, RefY = ry,
                    ResStr = resMap[it].PrintedResStr, ResVal = resMap[it].PrintedResVal
                });
            }
            if (found == 0) sMissing++;
        }

        var activeRows = rows.Where(x => x.Ms > 0).ToList();
        var openRows = rows.Where(x => x.Ms == 0).ToList();
        int magTolFails = activeRows.Count(x => !(x.DmagRelErr <= 1e-12 || x.DmagAbsErr <= 1e-15));
        double maxMagAbs = activeRows.Max(x => x.DmagAbsErr);
        double maxMagRel = activeRows.Max(x => x.DmagRelErr);
        double maxNormErr = rows.Max(x => x.NormLenErr);
        double maxFtDiff = rows.Max(x => Math.Abs(x.ForceT - x.ForceTTot));

        var sb2 = new StringBuilder();
        sb2.AppendLine("============================================================");
        sb2.AppendLine("SLIP 557 BLIND AUDIT PART 2: STEP 4 (0..30) DIRECT JOIN");
        sb2.AppendLine("============================================================");
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Rows: total={0}/31 (open={1}, active={2}), missing={3}, dup={4}, non_finite={5}, vs_shear_mis={6}, vs_geom_mis={7}",
            rows.Count, openRows.Count, activeRows.Count, sMissing, sDup, sNonFin, sVsShearMis, sVsGeomMis));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Unit normal max | ||n|| - 1 | = {0:E6}; force_t vs force_total_t max diff = {1:E6} N/m",
            maxNormErr, maxFtDiff));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Active slip magnitude check sqrt(dx^2+dy^2) vs dslip557_magnitude (30 active rows): max_rel={0:E6} (tol 1e-12), max_abs={1:E6} m (tol 1e-15), tol_fails={2}",
            maxMagRel, maxMagAbs, magTolFails));
        sb2.AppendLine("iter | ms | facet | dslip_t (m)            | f_t (N/m)              | dslip_y (m)            | p557_y (m)            | py-dy (m)             | |R|");
        foreach (var r in rows)
        {
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0,4} | {1,2} | {2}/{3} | {4,22:G15} | {5,22:G15} | {6,22:G15} | {7,21:G15} | {8,21:G15} | {9}",
                r.Iter, r.Ms, r.El, r.Side, r.SlipT, r.ForceT, r.Dy, r.Py, r.StartYBackcalc, r.ResStr));
        }
        File.WriteAllText(Path.Combine(outDir, "blind_slip557_step4_table.txt"), sb2.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 3 & 4: Registered 4..30 verdict & Separate fixed-y descriptive statistic
        // ============================================================
        double slipFloor = 1e-12; // m
        var win = rows.Where(x => x.Iter >= 4 && x.Iter <= 30).OrderBy(x => x.Iter).ToList();
        var even = win.Where(x => x.Iter % 2 == 0).ToList();
        var odd = win.Where(x => x.Iter % 2 == 1).ToList();

        int evenSlipNeg = even.Count(x => SignWithFloor(x.SlipT, slipFloor) == -1);
        int evenSlipZero = even.Count(x => SignWithFloor(x.SlipT, slipFloor) == 0);
        int evenSlipPos = even.Count(x => SignWithFloor(x.SlipT, slipFloor) == 1);
        int oddSlipNeg = odd.Count(x => SignWithFloor(x.SlipT, slipFloor) == -1);
        int oddSlipZero = odd.Count(x => SignWithFloor(x.SlipT, slipFloor) == 0);
        int oddSlipPos = odd.Count(x => SignWithFloor(x.SlipT, slipFloor) == 1);

        int evenFNeg = even.Count(x => x.ForceT < 0.0), evenFZero = even.Count(x => x.ForceT == 0.0), evenFPos = even.Count(x => x.ForceT > 0.0);
        int oddFNeg = odd.Count(x => x.ForceT < 0.0), oddFZero = odd.Count(x => x.ForceT == 0.0), oddFPos = odd.Count(x => x.ForceT > 0.0);

        double minAbsSlipT = win.Min(x => Math.Abs(x.SlipT));
        int belowFloorCount = win.Count(x => Math.Abs(x.SlipT) <= slipFloor);

        int sameSign = 0, oppSign = 0, unresolvedCount = 0;
        foreach (var r in win)
        {
            int ss = SignWithFloor(r.SlipT, slipFloor);
            int fs = r.ForceT > 0.0 ? 1 : (r.ForceT < 0.0 ? -1 : 0);
            if (ss == 0 || fs == 0) unresolvedCount++;
            else if (ss == fs) sameSign++;
            else oppSign++;
        }

        int consecPairs = 0, slipFlips = 0, forceFlips = 0, bothFlips = 0, facetAndBothFlips = 0;
        for (int i = 1; i < win.Count; i++)
        {
            consecPairs++;
            int s0 = SignWithFloor(win[i - 1].SlipT, slipFloor);
            int s1 = SignWithFloor(win[i].SlipT, slipFloor);
            int f0 = win[i - 1].ForceT > 0.0 ? 1 : (win[i - 1].ForceT < 0.0 ? -1 : 0);
            int f1 = win[i].ForceT > 0.0 ? 1 : (win[i].ForceT < 0.0 ? -1 : 0);
            bool sf = (s0 != 0 && s1 != 0 && s0 != s1);
            bool ff = (f0 != 0 && f1 != 0 && f0 != f1);
            bool facFlip = (win[i - 1].El != win[i].El || win[i - 1].Side != win[i].Side);
            if (sf) slipFlips++;
            if (ff) forceFlips++;
            if (sf && ff) bothFlips++;
            if (sf && ff && facFlip) facetAndBothFlips++;
        }

        string code;
        if (belowFloorCount > 0 || unresolvedCount > 0) code = "SLIP_DIRECTION_UNRESOLVED";
        else if (evenSlipNeg == even.Count && oddSlipPos == odd.Count) code = "SLIP_AND_FORCE_ALTERNATE";
        else if (evenSlipPos == even.Count && oddSlipNeg == odd.Count) code = "SLIP_AND_FORCE_ALTERNATE";
        else if ((evenSlipNeg + oddSlipNeg == win.Count) || (evenSlipPos + oddSlipPos == win.Count)) code = "FORCE_ALTERNATES_SLIP_ONE_DIRECTION";
        else code = "SLIP_DIRECTION_UNRESOLVED";

        // Part 4: Separate descriptive statistic on fixed y-axis (odd_mean - even_mean)
        double evenPyMean = even.Average(x => x.Py);
        double oddPyMean = odd.Average(x => x.Py);
        double diffPy = oddPyMean - evenPyMean;

        double evenDyMean = even.Average(x => x.Dy);
        double oddDyMean = odd.Average(x => x.Dy);
        double diffDy = oddDyMean - evenDyMean;

        double evenStartYMean = even.Average(x => x.StartYBackcalc);
        double oddStartYMean = odd.Average(x => x.StartYBackcalc);
        double diffStartY = oddStartYMean - evenStartYMean;
        double arithCheckErr = Math.Abs((diffPy - diffDy) - diffStartY);

        var sb3 = new StringBuilder();
        sb3.AppendLine("============================================================");
        sb3.AppendLine("SLIP 557 BLIND AUDIT PART 3 & 4: VERDICT & FIXED-Y STATS");
        sb3.AppendLine("============================================================");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Registered window 4..30: total={0}, even={1} (facet=200/1, ms=3), odd={2} (facet=202/1, ms=3)",
            win.Count, even.Count, odd.Count));
        sb3.AppendLine("-- Signed tangent slip s_t = t . ds [t=(-ny,nx), floor=1e-12 m] --");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  EVEN (n={0}): signs(neg/<=floor/pos)={1}/{2}/{3}, min={4:G17} m, max={5:G17} m, mean={6:G17} m ({7:G17} um)",
            even.Count, evenSlipNeg, evenSlipZero, evenSlipPos,
            even.Min(x => x.SlipT), even.Max(x => x.SlipT), even.Average(x => x.SlipT), even.Average(x => x.SlipT) * 1e6));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  ODD  (n={0}): signs(neg/<=floor/pos)={1}/{2}/{3}, min={4:G17} m, max={5:G17} m, mean={6:G17} m ({7:G17} um)",
            odd.Count, oddSlipNeg, oddSlipZero, oddSlipPos,
            odd.Min(x => x.SlipT), odd.Max(x => x.SlipT), odd.Average(x => x.SlipT), odd.Average(x => x.SlipT) * 1e6));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  min |s_t| across 27 iters = {0:G17} m ({1:G17} um), count(|s_t| <= 1e-12 m) = {2}",
            minAbsSlipT, minAbsSlipT * 1e6, belowFloorCount));
        sb3.AppendLine("-- Signed tangent force f_t = t . f_tan [N/m] --");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  EVEN (n={0}): signs(neg/zero/pos)={1}/{2}/{3}, min={4:G17}, max={5:G17}, mean={6:G17} N/m",
            even.Count, evenFNeg, evenFZero, evenFPos, even.Min(x => x.ForceT), even.Max(x => x.ForceT), even.Average(x => x.ForceT)));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  ODD  (n={0}): signs(neg/zero/pos)={1}/{2}/{3}, min={4:G17}, max={5:G17}, mean={6:G17} N/m",
            odd.Count, oddFNeg, oddFZero, oddFPos, odd.Min(x => x.ForceT), odd.Max(x => x.ForceT), odd.Average(x => x.ForceT)));
        sb3.AppendLine("-- Sign alignment & consecutive reversals (27 samples, 26 consecutive pairs) --");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  same_sign={0}/27, opposite_sign={1}/27, unresolved={2}/27", sameSign, oppSign, unresolvedCount));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  consecutive pairs={0}: slip_flips={1}, force_flips={2}, both_flips={3}, facet_and_both_flips={4}",
            consecPairs, slipFlips, forceFlips, bothFlips, facetAndBothFlips));
        sb3.AppendLine("-- Registered disposition --");
        sb3.AppendLine("  RESULT_CODE = " + code);
        sb3.AppendLine("  Next target = contact facet selection and slip increment update");
        sb3.AppendLine("  Physical 2x2 status = TECHNICAL_INCOMPLETE (3/32 completed, 49-disk on hold); unconverged Newton-iter sign flip != physical time slip reversal; sole causation unconfirmed.");
        sb3.AppendLine("-- [PART 4: SEPARATE DESCRIPTIVE STATISTIC ON FIXED Y-AXIS — NOT USED IN VERDICT] --");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  p557_y (m):       even_mean={0:G17}, odd_mean={1:G17}, odd-even={2:G17} m ({3:G17} um)",
            evenPyMean, oddPyMean, diffPy, diffPy * 1e6));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  dslip557_y (m):   even_mean={0:G17}, odd_mean={1:G17}, odd-even={2:G17} m ({3:G17} um)",
            evenDyMean, oddDyMean, diffDy, diffDy * 1e6));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  backcalc start_y = p557_y - dslip557_y (m): even_mean={0:G17}, odd_mean={1:G17}, odd-even={2:G17} m ({3:G17} um)",
            evenStartYMean, oddStartYMean, diffStartY, diffStartY * 1e6));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  arithmetic identity check |(diff_py - diff_dy) - diff_start_y| = {0:E6} m (Note: arithmetic identity only, NOT independent observation of MOOSE's internal stored starting point!)",
            arithCheckErr));

        File.WriteAllText(Path.Combine(outDir, "blind_slip557_verdict_stats.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
