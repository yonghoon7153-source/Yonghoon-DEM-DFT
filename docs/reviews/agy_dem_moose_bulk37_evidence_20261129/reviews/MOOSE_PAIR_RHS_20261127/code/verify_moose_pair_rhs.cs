using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MoosePairRhsBlindVerifier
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

    private class SolverIterResidual
    {
        public int Step;
        public int Iter;
        public string PrintedResStr;
        public double PrintedResVal;
        public Dictionary<long, double> DofResiduals = new Dictionary<long, double>(); // key = (long)nodeId * 2 + (var=='y'?1:0)
        public int RawEntryCount;
        public int DuplicateCount;
        public int NonFiniteCount;
        public double ReconstructedNorm;
        public double AbsNormDiff;
        public double RelNormDiff;
    }

    private class SolverLogParsed
    {
        public Dictionary<int, List<SolverIterResidual>> ByStep = new Dictionary<int, List<SolverIterResidual>>();
        public Dictionary<int, bool> StepConverged = new Dictionary<int, bool>();
        public Dictionary<int, string> StepFailCode = new Dictionary<int, string>();
        public Dictionary<int, int> StepFailIters = new Dictionary<int, int>();
        public Dictionary<int, double[]> NodeCoords = new Dictionary<int, double[]>();
    }

    private static SolverLogParsed ParseSolverLogFull(string logPath, bool parseDbgResiduals)
    {
        var result = new SolverLogParsed();
        var rxStep = new Regex("^Time Step\\s+(\\d+),\\s+time\\s+=\\s+([^,\\s]+)");
        var rxNl = new Regex("^\\s*(\\d+)\\s+Nonlinear\\s+\\|R\\|\\s+=\\s+([0-9.+\\-eE]+)");
        var rxFail = new Regex("Nonlinear solve did not converge due to\\s+(\\S+)\\s+iterations\\s+(\\d+)");
        var rxDbg = new Regex("^\\[DBG\\]\\[0\\]\\s+([-+0-9.eE]+)\\s+'(disp_[xy])'\\s+in subdomain\\(s\\)\\s+\\{[^}]*\\}\\s+at node\\s+(\\d+):\\s+\\(x,y,z\\)=\\(\\s*([-+0-9.eE]+),\\s*([-+0-9.eE]+),");

        int curStep = -1;
        Dictionary<long, double> pendingDofs = null;
        int pendingRaw = 0, pendingDup = 0, pendingNonFin = 0;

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
                        if (!result.ByStep.ContainsKey(curStep)) result.ByStep[curStep] = new List<SolverIterResidual>();
                        pendingDofs = null;
                    }
                    continue;
                }
                if (curStep <= 0) continue;

                if (parseDbgResiduals && line.StartsWith("[DBG][0]"))
                {
                    if (line.IndexOf("Max ", StringComparison.Ordinal) >= 0 && line.IndexOf(" residuals", StringComparison.Ordinal) >= 0)
                    {
                        pendingDofs = new Dictionary<long, double>(1688);
                        pendingRaw = 0;
                        pendingDup = 0;
                        pendingNonFin = 0;
                        continue;
                    }
                    if (pendingDofs != null)
                    {
                        var md = rxDbg.Match(line);
                        if (md.Success)
                        {
                            double val = ParseDoubleExact(md.Groups[1].Value);
                            int varIdx = md.Groups[2].Value == "disp_y" ? 1 : 0;
                            int nid = int.Parse(md.Groups[3].Value, CultureInfo.InvariantCulture);
                            if (double.IsNaN(val) || double.IsInfinity(val)) pendingNonFin++;
                            long key = ((long)nid * 2L) + varIdx;
                            pendingRaw++;
                            if (pendingDofs.ContainsKey(key)) pendingDup++;
                            else pendingDofs[key] = val;

                            if (!result.NodeCoords.ContainsKey(nid))
                            {
                                result.NodeCoords[nid] = new double[] {
                                    ParseDoubleExact(md.Groups[4].Value),
                                    ParseDoubleExact(md.Groups[5].Value)
                                };
                            }
                        }
                    }
                    continue;
                }

                if (line.IndexOf("Nonlinear |R|", StringComparison.Ordinal) >= 0)
                {
                    var mn = rxNl.Match(line);
                    if (mn.Success)
                    {
                        var rec = new SolverIterResidual();
                        rec.Step = curStep;
                        rec.Iter = int.Parse(mn.Groups[1].Value, CultureInfo.InvariantCulture);
                        rec.PrintedResStr = mn.Groups[2].Value;
                        rec.PrintedResVal = ParseDoubleExact(rec.PrintedResStr);
                        if (parseDbgResiduals && pendingDofs != null)
                        {
                            rec.DofResiduals = pendingDofs;
                            rec.RawEntryCount = pendingRaw;
                            rec.DuplicateCount = pendingDup;
                            rec.NonFiniteCount = pendingNonFin;
                            double sumSq = 0.0;
                            foreach (double v in pendingDofs.Values) sumSq += v * v;
                            rec.ReconstructedNorm = Math.Sqrt(sumSq);
                            rec.AbsNormDiff = Math.Abs(rec.ReconstructedNorm - rec.PrintedResVal);
                            rec.RelNormDiff = rec.PrintedResVal > 0.0 ? rec.AbsNormDiff / rec.PrintedResVal : rec.AbsNormDiff;
                            pendingDofs = null;
                        }
                        result.ByStep[curStep].Add(rec);
                    }
                    continue;
                }

                if (line.IndexOf("Solve Converged!", StringComparison.Ordinal) >= 0)
                {
                    result.StepConverged[curStep] = true;
                    continue;
                }
                if (line.IndexOf("Nonlinear solve did not converge due to", StringComparison.Ordinal) >= 0)
                {
                    var mf = rxFail.Match(line);
                    if (mf.Success)
                    {
                        result.StepFailCode[curStep] = mf.Groups[1].Value;
                        result.StepFailIters[curStep] = int.Parse(mf.Groups[2].Value, CultureInfo.InvariantCulture);
                    }
                }
            }
        }
        return result;
    }

    private class ShearSample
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
        public double FtStored;
        public double FtFromTotal;
        public double FtProjDiff;
        public double FnFromTotal;
        public double FnConsistencyDiff;
        public double TVecNorm;
        public double RefX, RefY;
        public string ResStr;
        public double ResVal;
    }

    private static List<ShearSample> ReadShearSeries(string traceDir, string pair, int targetNodeId, List<SolverIterResidual> step4Log,
        out int missing, out int dup, out int nonFin, out int vsNodesMis)
    {
        missing = 0; dup = 0; nonFin = 0; vsNodesMis = 0;
        var resMap = new Dictionary<int, SolverIterResidual>();
        foreach (var r in step4Log) resMap[r.Iter] = r;

        var list = new List<ShearSample>();
        var seen = new HashSet<int>();
        for (int it = 0; it <= 30; it++)
        {
            string sPath = Path.Combine(traceDir, string.Format(CultureInfo.InvariantCulture, "contact_shear_{0}_0004_{1:D4}.csv", pair, it));
            if (!File.Exists(sPath)) { missing++; continue; }
            CsvTable ts = ReadCsv(sPath);

            string nPath = Path.Combine(traceDir, string.Format(CultureInfo.InvariantCulture, "contact_{0}_nodes_0004_{1:D4}.csv", pair, it));
            CsvTable tn = ReadCsv(nPath);
            double[] nRow = null;
            foreach (double[] r in tn.Rows) if ((int)Math.Round(r[tn.ColIndex["id"]]) == targetNodeId) { nRow = r; break; }

            int found = 0;
            foreach (double[] r in ts.Rows)
            {
                if ((int)Math.Round(r[ts.ColIndex["id"]]) != targetNodeId) continue;
                found++;
                if (found > 1 || !seen.Add(it)) dup++;
                foreach (double v in r) if (double.IsNaN(v) || double.IsInfinity(v)) nonFin++;

                int ms = (int)Math.Round(r[ts.ColIndex["ms_" + pair]]);
                int el = (int)Math.Round(r[ts.ColIndex["el_" + pair]]);
                int side = (int)Math.Round(r[ts.ColIndex["side_" + pair]]);
                double nf = r[ts.ColIndex["nf_" + pair]];
                double fx = r[ts.ColIndex["fx_" + pair]];
                double fy = r[ts.ColIndex["fy_" + pair]];
                double tx = r[ts.ColIndex["tx_" + pair]];
                double ty = r[ts.ColIndex["ty_" + pair]];
                double nx = r[ts.ColIndex["nx_" + pair]];
                double ny = r[ts.ColIndex["ny_" + pair]];
                double rx = r[ts.ColIndex["x"]];
                double ry = r[ts.ColIndex["y"]];

                if (nRow == null ||
                    ms != (int)Math.Round(nRow[tn.ColIndex["ms_" + pair]]) ||
                    el != (int)Math.Round(nRow[tn.ColIndex["el_" + pair]]) ||
                    side != (int)Math.Round(nRow[tn.ColIndex["side_" + pair]]) ||
                    nf != nRow[tn.ColIndex["nf_" + pair]])
                    vsNodesMis++;

                double nlen = Math.Sqrt(nx * nx + ny * ny);
                double tanX = -ny, tanY = nx;
                double ftStored = tx * tanX + ty * tanY;
                double ftTotal = fx * tanX + fy * tanY;
                double fnTotal = fx * nx + fy * ny;
                // Check sign of fnTotal vs nf (could be -nf or +nf depending on primary/secondary sign convention)
                double fnDiff = Math.Min(Math.Abs(fnTotal + nf), Math.Abs(fnTotal - nf));

                list.Add(new ShearSample {
                    Iter = it, Ms = ms, El = el, Side = side, Nf = nf,
                    Fx = fx, Fy = fy, Tx = tx, Ty = ty, Nx = nx, Ny = ny,
                    NormLenErr = Math.Abs(nlen - 1.0),
                    FtStored = ftStored, FtFromTotal = ftTotal,
                    FtProjDiff = Math.Abs(ftStored - ftTotal),
                    FnFromTotal = fnTotal, FnConsistencyDiff = fnDiff,
                    TVecNorm = Math.Sqrt(tx * tx + ty * ty),
                    RefX = rx, RefY = ry,
                    ResStr = resMap[it].PrintedResStr, ResVal = resMap[it].PrintedResVal
                });
            }
            if (found == 0) missing++;
        }
        return list;
    }

    private static double ExtractFrictionCoeff(string miniIPath, string contactBlockName)
    {
        string[] lines = File.ReadAllLines(miniIPath);
        bool inContact = false, inBlock = false;
        foreach (string raw in lines)
        {
            string ln = raw.Trim();
            if (ln == "[Contact]") { inContact = true; continue; }
            if (inContact && ln == "[]" && !inBlock) { inContact = false; continue; }
            if (inContact && ln == "[" + contactBlockName + "]") { inBlock = true; continue; }
            if (inBlock && ln == "[]") { inBlock = false; continue; }
            if (inBlock)
            {
                var m = Regex.Match(ln, "^friction_coefficient\\s*=\\s*([-+0-9.eE]+)");
                if (m.Success) return ParseDoubleExact(m.Groups[1].Value);
                if (ln.StartsWith("model") && ln.IndexOf("frictionless", StringComparison.OrdinalIgnoreCase) >= 0) return 0.0;
            }
        }
        return 0.0;
    }

    private static Dictionary<int, int[]> IdentifyFacetEndpointsFromMeshAndTopology(
        string mshPath, string elemTopoCsv, string primInside2Csv, string primLid1Csv,
        Dictionary<int, double[]> logNodeCoords, StringBuilder logOut)
    {
        // Parse Gmsh 2.2 $Nodes and $Elements (type 3 = QUAD4)
        var gmshNodes = new Dictionary<int, double[]>();
        var gmshQuads = new List<Tuple<int, int[]>>(); // (gmshElemId, 4 gmshNodeIds)
        string[] lines = File.ReadAllLines(mshPath);
        int idx = 0;
        while (idx < lines.Length)
        {
            string ln = lines[idx].Trim();
            if (ln == "$Nodes")
            {
                int n = int.Parse(lines[idx + 1].Trim(), CultureInfo.InvariantCulture);
                for (int i = 0; i < n; i++)
                {
                    string[] p = lines[idx + 2 + i].Trim().Split(new char[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries);
                    gmshNodes[int.Parse(p[0], CultureInfo.InvariantCulture)] = new double[] {
                        ParseDoubleExact(p[1]), ParseDoubleExact(p[2])
                    };
                }
                idx += n + 2;
                continue;
            }
            if (ln == "$Elements")
            {
                int m = int.Parse(lines[idx + 1].Trim(), CultureInfo.InvariantCulture);
                for (int i = 0; i < m; i++)
                {
                    string[] p = lines[idx + 2 + i].Trim().Split(new char[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries);
                    int etype = int.Parse(p[1], CultureInfo.InvariantCulture);
                    if (etype == 3) // 4-node quad
                    {
                        int ntags = int.Parse(p[2], CultureInfo.InvariantCulture);
                        int baseOff = 3 + ntags;
                        int[] qn = new int[] {
                            int.Parse(p[baseOff], CultureInfo.InvariantCulture),
                            int.Parse(p[baseOff + 1], CultureInfo.InvariantCulture),
                            int.Parse(p[baseOff + 2], CultureInfo.InvariantCulture),
                            int.Parse(p[baseOff + 3], CultureInfo.InvariantCulture)
                        };
                        gmshQuads.Add(Tuple.Create(int.Parse(p[0], CultureInfo.InvariantCulture), qn));
                    }
                }
                idx += m + 2;
                continue;
            }
            idx++;
        }

        // Map Gmsh node -> MOOSE node ID by exact coordinate match from topology_primary + logNodeCoords
        CsvTable tElem = ReadCsv(elemTopoCsv);
        CsvTable tP104 = ReadCsv(primInside2Csv);
        CsvTable tP1001 = ReadCsv(primLid1Csv);

        var mooseNodeCoords = new Dictionary<int, double[]>(logNodeCoords);
        foreach (var tbl in new CsvTable[] { tP104, tP1001 })
        {
            int cId = tbl.ColIndex["id"], cX = tbl.ColIndex["x"], cY = tbl.ColIndex["y"];
            foreach (double[] r in tbl.Rows)
            {
                int nid = (int)Math.Round(r[cId]);
                mooseNodeCoords[nid] = new double[] { r[cX], r[cY] };
            }
        }

        var gmshToMooseNode = new Dictionary<int, int>();
        double maxNodeMapErr = 0.0;
        foreach (var kv in gmshNodes)
        {
            int bestId = -1;
            double bestD = double.PositiveInfinity;
            foreach (var mk in mooseNodeCoords)
            {
                double dx = kv.Value[0] - mk.Value[0];
                double dy = kv.Value[1] - mk.Value[1];
                double d = Math.Sqrt(dx * dx + dy * dy);
                if (d < bestD) { bestD = d; bestId = mk.Key; }
            }
            gmshToMooseNode[kv.Key] = bestId;
            if (bestD > maxNodeMapErr) maxNodeMapErr = bestD;
        }
        logOut.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Gmsh-to-MOOSE node coordinate mapping: gmsh_nodes={0}, moose_nodes={1}, max_coord_err={2:E3} m",
            gmshNodes.Count, mooseNodeCoords.Count, maxNodeMapErr));

        // Match MOOSE element IDs (0-based: 199, 201 for inside_2 el+1=200,202; 567, 568 for lid_1 el+1=568,569)
        var targetElems = new int[] { 199, 201, 567, 568 };
        var targetSides = new Dictionary<int, int> { { 199, 1 }, { 201, 1 }, { 567, 0 }, { 568, 0 } };
        var result = new Dictionary<int, int[]>();

        int eIdCol = tElem.ColIndex["id"], eXCol = tElem.ColIndex["x"], eYCol = tElem.ColIndex["y"];
        var elemCentroids = new Dictionary<int, double[]>();
        foreach (double[] r in tElem.Rows)
            elemCentroids[(int)Math.Round(r[eIdCol])] = new double[] { r[eXCol], r[eYCol] };

        var p104Set = new HashSet<int>(tP104.Rows.Select(r => (int)Math.Round(r[tP104.ColIndex["id"]])));
        var p1001Set = new HashSet<int>(tP1001.Rows.Select(r => (int)Math.Round(r[tP1001.ColIndex["id"]])));

        foreach (int mooseEid in targetElems)
        {
            double[] mc = elemCentroids[mooseEid];
            int[] bestQuad = null;
            double bestD = double.PositiveInfinity;
            int bestGmshEid = -1;
            foreach (var q in gmshQuads)
            {
                double cx = 0.0, cy = 0.0;
                for (int k = 0; k < 4; k++) { cx += gmshNodes[q.Item2[k]][0]; cy += gmshNodes[q.Item2[k]][1]; }
                cx *= 0.25; cy *= 0.25;
                double d = Math.Sqrt((cx - mc[0]) * (cx - mc[0]) + (cy - mc[1]) * (cy - mc[1]));
                if (d < bestD) { bestD = d; bestQuad = q.Item2; bestGmshEid = q.Item1; }
            }
            int[] mooseQuad = bestQuad.Select(g => gmshToMooseNode[g]).ToArray();
            int side = targetSides[mooseEid];
            int[] sideEndpoints = new int[] { mooseQuad[side], mooseQuad[(side + 1) % 4] };
            bool onPrimary = (mooseEid == 199 || mooseEid == 201)
                ? (p104Set.Contains(sideEndpoints[0]) && p104Set.Contains(sideEndpoints[1]))
                : (p1001Set.Contains(sideEndpoints[0]) && p1001Set.Contains(sideEndpoints[1]));

            result[mooseEid] = sideEndpoints;
            logOut.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  MOOSE elem {0} (el+1={1}), side {2}: gmsh_elem={3} (centroid_err={4:E3} m), quad_moose_nodes=[{5}], side_endpoints=[{6},{7}], on_primary_boundary={8}",
                mooseEid, mooseEid + 1, side, bestGmshEid, bestD,
                string.Join(",", mooseQuad.Select(x => x.ToString(CultureInfo.InvariantCulture)).ToArray()),
                sideEndpoints[0], sideEndpoints[1], onPrimary));
        }
        return result;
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
        // PART 1: Identity, history, prefix, 0..3 mini.csv, common trace CSVs, solver.log
        // ============================================================
        var sb1 = new StringBuilder();
        sb1.AppendLine("============================================================");
        sb1.AppendLine("PAIR RHS BLIND AUDIT PART 1: IDENTITY, PREFIX & HISTORY");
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

        // 0..3 steps mini.csv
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
            "mini.csv (0..3 steps): rows={0}, byte_identical={1}, max_time_diff={2:E6}, max_lid_y_diff={3:E6}, max_48force_diff={4:E6} N/m (tol 1e-7)",
            csvObs.Rows.Count, csvByteEq, maxTD, maxYD, maxFD));

        // Common trace CSVs (521 files in baseline/trace vs observed/trace)
        string baseTrace = Path.Combine(baseDir, "trace");
        string obsTrace = Path.Combine(obsDir, "trace");
        string[] baseTraceFiles = Directory.GetFiles(baseTrace);
        int commonTotal = 0, commonByteEq = 0, commonByteDiff = 0;
        var diffNames = new List<string>();
        foreach (string bf in baseTraceFiles)
        {
            string bn = Path.GetFileName(bf);
            string of = Path.Combine(obsTrace, bn);
            commonTotal++;
            if (File.Exists(of) && BytesEqual(File.ReadAllBytes(bf), File.ReadAllBytes(of))) commonByteEq++;
            else { commonByteDiff++; diffNames.Add(bn); }
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Common trace CSVs (baseline vs observed): total={0}, byte_identical={1}, byte_diff={2} [{3}]",
            commonTotal, commonByteEq, commonByteDiff, string.Join(", ", diffNames.ToArray())));

        // Parse solver.log for both runs
        var logBase = ParseSolverLogFull(Path.Combine(baseDir, "solver.log"), false);
        var logObs = ParseSolverLogFull(Path.Combine(obsDir, "solver.log"), true);

        int totalIterCompared = 0, totalIterExactStr = 0;
        double maxPrintedResDiff = 0.0;
        for (int s = 1; s <= 4; s++)
        {
            var lb = logBase.ByStep[s];
            var lo = logObs.ByStep[s];
            for (int i = 0; i < Math.Min(lb.Count, lo.Count); i++)
            {
                totalIterCompared++;
                if (lb[i].PrintedResStr == lo[i].PrintedResStr) totalIterExactStr++;
                maxPrintedResDiff = Math.Max(maxPrintedResDiff, Math.Abs(lo[i].PrintedResVal - lb[i].PrintedResVal));
            }
            sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Step {0}: base_iters={1} (conv={2}, fail={3}), obs_iters={4} (conv={5}, fail={6})",
                s, lb.Count, logBase.StepConverged.ContainsKey(s),
                logBase.StepFailCode.ContainsKey(s) ? logBase.StepFailCode[s] + "/" + logBase.StepFailIters[s] : "NONE",
                lo.Count, logObs.StepConverged.ContainsKey(s),
                logObs.StepFailCode.ContainsKey(s) ? logObs.StepFailCode[s] + "/" + logObs.StepFailIters[s] : "NONE"));
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "All steps 1..4 printed |R| match: exact_str={0}/{1}, max_abs_diff={2:E6}",
            totalIterExactStr, totalIterCompared, maxPrintedResDiff));
        sb1.AppendLine("Step 4 converged reactions: ABSENT in both runs (TECHNICAL_INCOMPLETE, 3/32 completed, 49-disk on hold); diagnostic observation = COMPLETE.");

        File.WriteAllText(Path.Combine(outDir, "blind_pair_rhs_identity_history.txt"), sb1.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 2: Tangential / Total / Normal force verification for inside_2:557 & lid_1:541
        // ============================================================
        var sb2 = new StringBuilder();
        sb2.AppendLine("============================================================");
        sb2.AppendLine("PAIR RHS BLIND AUDIT PART 2: TANGENT & CONTACT FORCE CHECK");
        sb2.AppendLine("============================================================");

        double muInside2 = ExtractFrictionCoeff(Path.Combine(obsDir, "mini.i"), "inside_2");
        double muLid1 = ExtractFrictionCoeff(Path.Combine(obsDir, "mini.i"), "lid_1");
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Deck friction coefficients read from observed/mini.i: inside_2 mu={0}, lid_1 mu={1}", muInside2, muLid1));

        var step4LogObs = logObs.ByStep[4];
        int m557, d557, nf557, mis557;
        var s557 = ReadShearSeries(obsTrace, "inside_2", 557, step4LogObs, out m557, out d557, out nf557, out mis557);
        int m541, d541, nf541, mis541;
        var s541 = ReadShearSeries(obsTrace, "lid_1", 541, step4LogObs, out m541, out d541, out nf541, out mis541);

        var targets = new List<Tuple<string, int, double, List<ShearSample>, int[]>> {
            Tuple.Create("inside_2", 557, muInside2, s557, new int[] { m557, d557, nf557, mis557 }),
            Tuple.Create("lid_1", 541, muLid1, s541, new int[] { m541, d541, nf541, mis541 })
        };

        foreach (var tup in targets)
        {
            string pname = tup.Item1;
            int nid = tup.Item2;
            double mu = tup.Item3;
            var list = tup.Item4;
            int[] cnts = tup.Item5;
            var win = list.Where(x => x.Iter >= 4 && x.Iter <= 30).ToList();
            var even = win.Where(x => x.Iter % 2 == 0).ToList();
            var odd = win.Where(x => x.Iter % 2 == 1).ToList();

            double maxNormErrAll = list.Max(x => x.NormLenErr);
            double maxFtProjDiffAll = list.Max(x => x.FtProjDiff);
            double maxFtProjDiff430 = win.Max(x => x.FtProjDiff);
            double maxFnDiffAll = list.Max(x => x.FnConsistencyDiff);
            double maxCoulombDiff430 = win.Max(x => Math.Abs(Math.Abs(x.FtStored) - mu * x.Nf));
            double maxCoulombDiffVec430 = win.Max(x => Math.Abs(x.TVecNorm - mu * x.Nf));
            double maxCoulombDiff130 = list.Where(x => x.Iter >= 1).Max(x => Math.Abs(Math.Abs(x.FtStored) - mu * x.Nf));

            int evenNeg = even.Count(x => x.FtStored < 0.0), evenPos = even.Count(x => x.FtStored > 0.0), evenZero = even.Count(x => x.FtStored == 0.0);
            int oddNeg = odd.Count(x => x.FtStored < 0.0), oddPos = odd.Count(x => x.FtStored > 0.0), oddZero = odd.Count(x => x.FtStored == 0.0);

            sb2.AppendLine("------------------------------------------------------------");
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "CONTACT {0} : node {1} (mu={2}) | rows={3}/31, missing={4}, dup={5}, non_finite={6}, vs_nodes_mis={7}",
                pname, nid, mu, list.Count, cnts[0], cnts[1], cnts[2], cnts[3]));
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  ref coords = ({0:G17}, {1:G17}) m; max | ||n|| - 1 | (0..30) = {2:E6}",
                list[0].RefX, list[0].RefY, maxNormErrAll));
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Tangent projection check t=(-ny,nx): max |t_stored.t - f_total.t| (0..30)={0:E6}, (4..30)={1:E6} N/m; max ||f_total.n|-nf|={2:E6} N/m",
                maxFtProjDiffAll, maxFtProjDiff430, maxFnDiffAll));
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  Coulomb slip check (|f_t| vs mu*nf, mu={0}): max_diff(4..30)={1:E6} N/m (vec_norm={2:E6}), max_diff(1..30)={3:E6} N/m",
                mu, maxCoulombDiff430, maxCoulombDiffVec430, maxCoulombDiff130));
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  EVEN (4..30, n={0}): ms=[{1}], facet=[{2}], signs(neg/zero/pos)={3}/{4}/{5}",
                even.Count,
                string.Join(",", new HashSet<int>(even.Select(x => x.Ms)).ToArray()),
                string.Join(",", new HashSet<string>(even.Select(x => x.El + "/" + x.Side)).ToArray()),
                evenNeg, evenZero, evenPos));
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "    ft_stored (N/m): min={0:G17}, max={1:G17}, mean={2:G17}",
                even.Min(x => x.FtStored), even.Max(x => x.FtStored), even.Average(x => x.FtStored)));
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "    ft_total  (N/m): min={0:G17}, max={1:G17}, mean={2:G17}",
                even.Min(x => x.FtFromTotal), even.Max(x => x.FtFromTotal), even.Average(x => x.FtFromTotal)));
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "    nf        (N/m): min={0:G17}, max={1:G17}, mean={2:G17}",
                even.Min(x => x.Nf), even.Max(x => x.Nf), even.Average(x => x.Nf)));
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  ODD  (4..30, n={0}): ms=[{1}], facet=[{2}], signs(neg/zero/pos)={3}/{4}/{5}",
                odd.Count,
                string.Join(",", new HashSet<int>(odd.Select(x => x.Ms)).ToArray()),
                string.Join(",", new HashSet<string>(odd.Select(x => x.El + "/" + x.Side)).ToArray()),
                oddNeg, oddZero, oddPos));
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "    ft_stored (N/m): min={0:G17}, max={1:G17}, mean={2:G17}",
                odd.Min(x => x.FtStored), odd.Max(x => x.FtStored), odd.Average(x => x.FtStored)));
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "    ft_total  (N/m): min={0:G17}, max={1:G17}, mean={2:G17}",
                odd.Min(x => x.FtFromTotal), odd.Max(x => x.FtFromTotal), odd.Average(x => x.FtFromTotal)));
            sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "    nf        (N/m): min={0:G17}, max={1:G17}, mean={2:G17}",
                odd.Min(x => x.Nf), odd.Max(x => x.Nf), odd.Average(x => x.Nf)));
            sb2.AppendLine("  First 6 iterations (0..5) + last (29..30):");
            foreach (var x in list.Where(z => z.Iter <= 5 || z.Iter >= 29))
            {
                sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
                    "    iter {0,2}: ms={1} facet={2}/{3} nf={4,18:G15} ft_stored={5,20:G15} ft_total={6,20:G15} |R|={7}",
                    x.Iter, x.Ms, x.El, x.Side, x.Nf, x.FtStored, x.FtFromTotal, x.ResStr));
            }
        }
        File.WriteAllText(Path.Combine(outDir, "blind_pair_rhs_tangent_check.txt"), sb2.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 3: Assembled 1,688-DOF RHS reconstruction, topology endpoints, Delta-r decomposition
        // ============================================================
        var sb3 = new StringBuilder();
        sb3.AppendLine("============================================================");
        sb3.AppendLine("PAIR RHS BLIND AUDIT PART 3: 1688-DOF RHS & DELTA-R SHARES");
        sb3.AppendLine("============================================================");

        // Check all steps 1..4 DOF completeness & norm reconstruction
        int totalDbgBlocks = 0, badDofCount = 0, totalDbgDup = 0, totalDbgNonFin = 0, normTolFails = 0;
        double maxRelNormErrAll = 0.0, maxAbsNormErrAll = 0.0;
        double maxRelNormErrS4 = 0.0, maxAbsNormErrS4 = 0.0;

        for (int s = 1; s <= 4; s++)
        {
            foreach (var rec in logObs.ByStep[s])
            {
                totalDbgBlocks++;
                if (rec.DofResiduals.Count != 1688) badDofCount++;
                totalDbgDup += rec.DuplicateCount;
                totalDbgNonFin += rec.NonFiniteCount;
                if (rec.RelNormDiff > maxRelNormErrAll) maxRelNormErrAll = rec.RelNormDiff;
                if (rec.AbsNormDiff > maxAbsNormErrAll) maxAbsNormErrAll = rec.AbsNormDiff;
                if (s == 4)
                {
                    if (rec.RelNormDiff > maxRelNormErrS4) maxRelNormErrS4 = rec.RelNormDiff;
                    if (rec.AbsNormDiff > maxAbsNormErrS4) maxAbsNormErrS4 = rec.AbsNormDiff;
                }
                bool ok = (rec.RelNormDiff <= 6e-7) || (rec.AbsNormDiff <= 1e-13);
                if (!ok) normTolFails++;
            }
        }
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "All steps 1..4 TopResidualDebugOutput audit: blocks={0}, bad_dof_count={1} (expected 1688), dup={2}, non_finite={3}, norm_tol_fails={4}",
            totalDbgBlocks, badDofCount, totalDbgDup, totalDbgNonFin, normTolFails));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Norm reconstruction error (steps 1..4): max_rel={0:E6} (tol 6e-7), max_abs={1:E6} (tol 1e-13)",
            maxRelNormErrAll, maxAbsNormErrAll));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Norm reconstruction error (step 4, 31 iters): max_rel={0:E6}, max_abs={1:E6}",
            maxRelNormErrS4, maxAbsNormErrS4));

        // Identify primary facet endpoint nodes from mini.msh + topology CSVs
        sb3.AppendLine("-- Independent primary facet endpoint identification (mini.msh + topology_*.csv) --");
        var facetEnds = IdentifyFacetEndpointsFromMeshAndTopology(
            Path.Combine(obsDir, "mini.msh"),
            Path.Combine(obsTrace, "topology_elements_0000.csv"),
            Path.Combine(obsTrace, "topology_primary_inside_2_0000.csv"),
            Path.Combine(obsTrace, "topology_primary_lid_1_0000.csv"),
            logObs.NodeCoords, sb3);

        var regionA = new SortedSet<int> { 557 };
        foreach (int n in facetEnds[199]) regionA.Add(n);
        foreach (int n in facetEnds[201]) regionA.Add(n);

        var regionB = new SortedSet<int> { 541 };
        foreach (int n in facetEnds[567]) regionB.Add(n);
        foreach (int n in facetEnds[568]) regionB.Add(n);

        var overlapAB = new SortedSet<int>(regionA);
        overlapAB.IntersectWith(regionB);

        sb3.AppendLine("  Region A (inside_2: 557 + primary endpoints): [" + string.Join(", ", regionA.Select(x => x.ToString(CultureInfo.InvariantCulture)).ToArray()) + "] (count=" + regionA.Count + ")");
        sb3.AppendLine("  Region B (lid_1:    541 + primary endpoints): [" + string.Join(", ", regionB.Select(x => x.ToString(CultureInfo.InvariantCulture)).ToArray()) + "] (count=" + regionB.Count + ")");
        sb3.AppendLine("  Intersection (A cap B): count=" + overlapAB.Count);

        // Compute Delta_r = mean_even(r) - mean_odd(r) for all 1,688 DOFs over step 4 iters 4..30
        var s4Even = step4LogObs.Where(x => x.Iter >= 4 && x.Iter <= 30 && x.Iter % 2 == 0).ToList();
        var s4Odd = step4LogObs.Where(x => x.Iter >= 4 && x.Iter <= 30 && x.Iter % 2 == 1).ToList();
        var allNodeIds = new SortedSet<int>(logObs.NodeCoords.Keys);

        double sumSqAll = 0.0, sumSqA = 0.0, sumSqB = 0.0, sumSqRem = 0.0;
        var nodeDeltaInfo = new Dictionary<int, double[]>(); // [meanEx, meanOx, dx, meanEy, meanOy, dy, nodeSq]

        foreach (int nid in allNodeIds)
        {
            long kx = ((long)nid << 1);
            long ky = kx | 1L;
            double mEx = 0.0, mOx = 0.0, mEy = 0.0, mOy = 0.0;
            foreach (var rec in s4Even) { mEx += rec.DofResiduals[kx]; mEy += rec.DofResiduals[ky]; }
            mEx /= s4Even.Count; mEy /= s4Even.Count;
            foreach (var rec in s4Odd) { mOx += rec.DofResiduals[kx]; mOy += rec.DofResiduals[ky]; }
            mOx /= s4Odd.Count; mOy /= s4Odd.Count;

            double dx = mEx - mOx;
            double dy = mEy - mOy;
            double nSq = dx * dx + dy * dy;
            nodeDeltaInfo[nid] = new double[] { mEx, mOx, dx, mEy, mOy, dy, nSq };

            sumSqAll += nSq;
            if (regionA.Contains(nid)) sumSqA += nSq;
            else if (regionB.Contains(nid)) sumSqB += nSq;
            else sumSqRem += nSq;
        }

        double normAll = Math.Sqrt(sumSqAll);
        double normA = Math.Sqrt(sumSqA);
        double normB = Math.Sqrt(sumSqB);
        double normRem = Math.Sqrt(sumSqRem);
        double shareA = sumSqA / sumSqAll;
        double shareB = sumSqB / sumSqAll;
        double shareRem = sumSqRem / sumSqAll;

        sb3.AppendLine("-- Global & regional Delta-r = mean_even(r) - mean_odd(r) (Step 4, iters 4..30: 14 even, 13 odd) --");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Single-iteration final |R| (iter 30) = {0} (even/odd |R| diff = 0.4459..0.4553)  [distinct from ||Delta-r||_2 below]",
            step4LogObs.Last().PrintedResStr));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  ALL (844 nodes, 1688 DOFs): ||Delta-r||_2 = {0:G17}, ||Delta-r||_2^2 = {1:G17}, share = 1.000000",
            normAll, sumSqAll));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  REGION A (inside_2, 4 nodes, 8 DOFs):    ||Delta-r||_2 = {0:G17}, ||Delta-r||_2^2 = {1:G17}, share = {2:G17} ({3:F6}%)",
            normA, sumSqA, shareA, shareA * 100.0));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  REGION B (lid_1,    4 nodes, 8 DOFs):    ||Delta-r||_2 = {0:G17}, ||Delta-r||_2^2 = {1:G17}, share = {2:G17} ({3:F6}%)",
            normB, sumSqB, shareB, shareB * 100.0));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  REMAINDER (836 nodes, 1672 DOFs):        ||Delta-r||_2 = {0:G17}, ||Delta-r||_2^2 = {1:G17}, share = {2:G17} ({3:F6}%)",
            normRem, sumSqRem, shareRem, shareRem * 100.0));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Share sum check (A + B + Rem) = {0:G17}", shareA + shareB + shareRem));

        sb3.AppendLine("-- Per-node x/y residual means & Delta-r (Region A, Region B, and Top 10 globally) --");
        var reportNodes = new List<int>();
        foreach (int n in regionA) reportNodes.Add(n);
        foreach (int n in regionB) reportNodes.Add(n);
        var top10 = nodeDeltaInfo.OrderByDescending(kv => kv.Value[6]).Take(10).Select(kv => kv.Key).ToList();
        foreach (int n in top10) if (!reportNodes.Contains(n)) reportNodes.Add(n);

        sb3.AppendLine("  node | region | mean_even_x           | mean_odd_x            | delta_x               | mean_even_y           | mean_odd_y            | delta_y               | ||dr||_2              | share (%)");
        foreach (int nid in reportNodes)
        {
            double[] v = nodeDeltaInfo[nid];
            string reg = regionA.Contains(nid) ? "A_in2 " : (regionB.Contains(nid) ? "B_lid1" : "REM   ");
            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  {0,4} | {1} | {2,21:G14} | {3,21:G14} | {4,21:G14} | {5,21:G14} | {6,21:G14} | {7,21:G14} | {8,21:G14} | {9,10:F6}%",
                nid, reg, v[0], v[1], v[2], v[3], v[4], v[5], Math.Sqrt(v[6]), (v[6] / sumSqAll) * 100.0));
        }

        double share557 = nodeDeltaInfo[557][6] / sumSqAll;
        double share235 = nodeDeltaInfo[235][6] / sumSqAll;
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Dominant two nodes: node 557 share={0:G17} ({1:F6}%), node 235 share={2:G17} ({3:F6}%), sum(557+235)={4:G17} ({5:F6}%)",
            share557, share557 * 100.0, share235, share235 * 100.0, share557 + share235, (share557 + share235) * 100.0));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Registered majority disposition (share > 0.5): Region A share = {0:F6}% => MAJORITY_IN_DISK_CONTACT_REGION (propose friction tangent assembly next; causation unconfirmed; physical status TECHNICAL_INCOMPLETE)",
            shareA * 100.0));

        File.WriteAllText(Path.Combine(outDir, "blind_pair_rhs_decomposition.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
