using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

public static class MooseAnchor557BlindVerifier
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
        public Dictionary<int, string> StepTimeStr = new Dictionary<int, string>();
        public Dictionary<int, double> StepTimeVal = new Dictionary<int, double>();
        public Dictionary<int, List<SolverIterRec>> ByStep = new Dictionary<int, List<SolverIterRec>>();
        public Dictionary<int, bool> StepConverged = new Dictionary<int, bool>();
        public Dictionary<int, string> StepFailCode = new Dictionary<int, string>();
        public Dictionary<int, int> StepFailIters = new Dictionary<int, int>();
        public Dictionary<int, double[]> NodeCoords = new Dictionary<int, double[]>();
    }

    private static SolverLogFull ParseSolverLog(string logPath)
    {
        var res = new SolverLogFull();
        var rxStep = new Regex("^Time Step\\s+(\\d+),\\s+time\\s+=\\s+([^,\\s]+)");
        var rxNl = new Regex("^\\s*(\\d+)\\s+Nonlinear\\s+\\|R\\|\\s+=\\s+([0-9.+\\-eE]+)");
        var rxFail = new Regex("Nonlinear solve did not converge due to\\s+(\\S+)\\s+iterations\\s+(\\d+)");
        var rxDbg = new Regex("^\\[DBG\\]\\[0\\]\\s+([-+0-9.eE]+)\\s+'(disp_[xy])'\\s+in subdomain\\(s\\)\\s+\\{[^}]*\\}\\s+at node\\s+(\\d+):\\s+\\(x,y,z\\)=\\(\\s*([-+0-9.eE]+),\\s*([-+0-9.eE]+),");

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
                        res.StepTimeStr[curStep] = ms.Groups[2].Value;
                        res.StepTimeVal[curStep] = ParseDoubleExact(ms.Groups[2].Value);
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

                            if (!res.NodeCoords.ContainsKey(nid))
                            {
                                res.NodeCoords[nid] = new double[] {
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

    private class PrimaryMotionRec
    {
        public int NodeId;
        public double RefX, RefY;
        public double DispX, DispY;
        public double DefX { get { return RefX + DispX; } }
        public double DefY { get { return RefY + DispY; } }
    }

    private static Dictionary<int, PrimaryMotionRec> ReadPrimaryMotion(string csvPath, out int dup, out int nonFin)
    {
        dup = 0; nonFin = 0;
        CsvTable tbl = ReadCsv(csvPath);
        int cId = tbl.ColIndex["id"];
        int cX = tbl.ColIndex["x"], cY = tbl.ColIndex["y"];
        int cDx = tbl.ColIndex["disp_x"], cDy = tbl.ColIndex["disp_y"];
        var map = new Dictionary<int, PrimaryMotionRec>();
        foreach (double[] r in tbl.Rows)
        {
            foreach (double v in r) if (double.IsNaN(v) || double.IsInfinity(v)) nonFin++;
            int nid = (int)Math.Round(r[cId]);
            if (map.ContainsKey(nid)) dup++;
            map[nid] = new PrimaryMotionRec
            {
                NodeId = nid,
                RefX = r[cX],
                RefY = r[cY],
                DispX = r[cDx],
                DispY = r[cDy]
            };
        }
        return map;
    }

    private class FacetInfo
    {
        public int MooseElemId; // 0-based
        public int ElPlus1;     // MOOSE PenetrationAux element_id + 1
        public int Side;
        public int GmshElemId;
        public double CentroidErr;
        public double[] ElemCentroid;
        public int[] QuadMooseNodes;
        public int[] SideEndpoints; // [A, B]
        public bool OnBoundary104;
    }

    private static Dictionary<int, FacetInfo> VerifyMeshTopologyBoundary104(
        string mshPath, string elemTopoCsv, string prim104Csv,
        Dictionary<int, double[]> logNodeCoords, StringBuilder sbOut,
        out Dictionary<int, double[]> b104RefCoords)
    {
        var gmshNodes = new Dictionary<int, double[]>();
        var gmshQuads = new List<Tuple<int, int[]>>();
        var gmshLinesB104 = new List<Tuple<int, int[]>>();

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
                    int gid = int.Parse(p[0], CultureInfo.InvariantCulture);
                    int etype = int.Parse(p[1], CultureInfo.InvariantCulture);
                    int ntags = int.Parse(p[2], CultureInfo.InvariantCulture);
                    int physTag = ntags >= 1 ? int.Parse(p[3], CultureInfo.InvariantCulture) : -1;
                    int baseOff = 3 + ntags;
                    if (etype == 1 && physTag == 104) // 2-node line on physical boundary 104
                    {
                        gmshLinesB104.Add(Tuple.Create(gid, new int[] {
                            int.Parse(p[baseOff], CultureInfo.InvariantCulture),
                            int.Parse(p[baseOff + 1], CultureInfo.InvariantCulture)
                        }));
                    }
                    else if (etype == 3) // 4-node quad
                    {
                        int[] qn = new int[] {
                            int.Parse(p[baseOff], CultureInfo.InvariantCulture),
                            int.Parse(p[baseOff + 1], CultureInfo.InvariantCulture),
                            int.Parse(p[baseOff + 2], CultureInfo.InvariantCulture),
                            int.Parse(p[baseOff + 3], CultureInfo.InvariantCulture)
                        };
                        gmshQuads.Add(Tuple.Create(gid, qn));
                    }
                }
                idx += m + 2;
                continue;
            }
            idx++;
        }

        CsvTable tElem = ReadCsv(elemTopoCsv);
        CsvTable tP104 = ReadCsv(prim104Csv);

        var mooseNodeCoords = new Dictionary<int, double[]>(logNodeCoords);
        b104RefCoords = new Dictionary<int, double[]>();
        int cPId = tP104.ColIndex["id"], cPX = tP104.ColIndex["x"], cPY = tP104.ColIndex["y"];
        foreach (double[] r in tP104.Rows)
        {
            int nid = (int)Math.Round(r[cPId]);
            var xy = new double[] { r[cPX], r[cPY] };
            b104RefCoords[nid] = xy;
            mooseNodeCoords[nid] = xy;
        }

        // Map Gmsh node ID -> MOOSE node ID by exact Euclidean coordinate match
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

        // Check Gmsh physical boundary 104 nodes vs topology_primary_inside_2_0000.csv
        var gmshB104MooseNodes = new SortedSet<int>();
        var gmshB104EdgeKeys = new HashSet<string>();
        foreach (var seg in gmshLinesB104)
        {
            int a = gmshToMooseNode[seg.Item2[0]];
            int b = gmshToMooseNode[seg.Item2[1]];
            gmshB104MooseNodes.Add(a);
            gmshB104MooseNodes.Add(b);
            gmshB104EdgeKeys.Add(Math.Min(a, b) + "-" + Math.Max(a, b));
        }
        var topoB104Nodes = new SortedSet<int>(b104RefCoords.Keys);
        bool b104SetEq = gmshB104MooseNodes.SetEquals(topoB104Nodes);

        sbOut.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Gmsh MSH 2.2 mesh parse: gmsh_nodes={0}, gmsh_quads={1}, gmsh_b104_line_elems={2}",
            gmshNodes.Count, gmshQuads.Count, gmshLinesB104.Count));
        sbOut.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Gmsh-to-MOOSE node mapping: mapped={0}/{1}, max_coord_err={2:E3} m",
            gmshToMooseNode.Count, mooseNodeCoords.Count, maxNodeMapErr));
        sbOut.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Boundary 104 node set match (mini.msh vs topology_primary_inside_2_0000.csv): exact={0}, count={1}",
            b104SetEq, topoB104Nodes.Count));
        sbOut.AppendLine("  Boundary 104 MOOSE node IDs: [" +
            string.Join(", ", topoB104Nodes.Select(x => x.ToString(CultureInfo.InvariantCulture)).ToArray()) + "]");

        // Match ALL QUAD4 elements touching boundary 104 edges via element centroid against topology_elements_0000.csv
        int eIdCol = tElem.ColIndex["id"], eXCol = tElem.ColIndex["x"], eYCol = tElem.ColIndex["y"];
        var elemCentroids = new Dictionary<int, double[]>();
        foreach (double[] r in tElem.Rows)
            elemCentroids[(int)Math.Round(r[eIdCol])] = new double[] { r[eXCol], r[eYCol] };

        var facetsByElPlus1 = new Dictionary<int, FacetInfo>();
        double maxAllCentroidErr = 0.0;
        int matchedB104Quads = 0;

        foreach (var q in gmshQuads)
        {
            int[] mq = q.Item2.Select(g => gmshToMooseNode[g]).ToArray();
            int b104Side = -1;
            for (int s = 0; s < 4; s++)
            {
                int na = mq[s], nb = mq[(s + 1) % 4];
                if (gmshB104EdgeKeys.Contains(Math.Min(na, nb) + "-" + Math.Max(na, nb)))
                {
                    b104Side = s;
                    break;
                }
            }
            if (b104Side < 0) continue;

            double cx = 0.0, cy = 0.0;
            for (int k = 0; k < 4; k++) { cx += gmshNodes[q.Item2[k]][0]; cy += gmshNodes[q.Item2[k]][1]; }
            cx *= 0.25; cy *= 0.25;

            int bestMooseEid = -1;
            double bestD = double.PositiveInfinity;
            foreach (var ec in elemCentroids)
            {
                double d = Math.Sqrt((cx - ec.Value[0]) * (cx - ec.Value[0]) + (cy - ec.Value[1]) * (cy - ec.Value[1]));
                if (d < bestD) { bestD = d; bestMooseEid = ec.Key; }
            }
            if (bestD > maxAllCentroidErr) maxAllCentroidErr = bestD;
            matchedB104Quads++;

            int[] ends = new int[] { mq[b104Side], mq[(b104Side + 1) % 4] };
            var fi = new FacetInfo
            {
                MooseElemId = bestMooseEid,
                ElPlus1 = bestMooseEid + 1,
                Side = b104Side,
                GmshElemId = q.Item1,
                CentroidErr = bestD,
                ElemCentroid = elemCentroids[bestMooseEid],
                QuadMooseNodes = mq,
                SideEndpoints = ends,
                OnBoundary104 = topoB104Nodes.Contains(ends[0]) && topoB104Nodes.Contains(ends[1])
            };
            facetsByElPlus1[fi.ElPlus1] = fi;
        }

        sbOut.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Boundary 104 QUAD4 elements matched to topology_elements_0000.csv: count={0}/8, max_centroid_err={1:E3} m",
            matchedB104Quads, maxAllCentroidErr));
        foreach (int elp1 in facetsByElPlus1.Keys.OrderBy(x => x))
        {
            var fi = facetsByElPlus1[elp1];
            sbOut.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  MOOSE elem {0,3} (el+1={1,3}) side {2}: gmsh_elem={3,3}, centroid=({4:G15},{5:G15}), centroid_err={6:E3} m, quad=[{7}], endpoints=[{8},{9}], on_b104={10}",
                fi.MooseElemId, fi.ElPlus1, fi.Side, fi.GmshElemId,
                fi.ElemCentroid[0], fi.ElemCentroid[1], fi.CentroidErr,
                string.Join(",", fi.QuadMooseNodes.Select(x => x.ToString(CultureInfo.InvariantCulture)).ToArray()),
                fi.SideEndpoints[0], fi.SideEndpoints[1], fi.OnBoundary104));
        }

        return facetsByElPlus1;
    }

    private class Step4PredRow
    {
        public int Iter;
        public int Ms;
        public int El;
        public int Side;
        public double Nf;
        public double P557X, P557Y;
        public double AnchorX, AnchorY;
        public double Node235X, Node235Y;
        public double Node235DispX, Node235DispY;
        public double PredSlipX, PredSlipY;
        public double SolSlipX, SolSlipY;
        public double ErrX, ErrY, VecErr;
        public string ResStr;
    }

    public static void Run(string blindZipDir, string outDir)
    {
        Directory.CreateDirectory(outDir);
        string baseDir = Path.Combine(blindZipDir, "baseline");
        string obsDir = Path.Combine(blindZipDir, "observed");
        string baseTrace = Path.Combine(baseDir, "trace");
        string obsTrace = Path.Combine(obsDir, "trace");
        string[] pairs = new string[] {
            "floor_0", "floor_1", "inside_0", "inside_1", "inside_2", "inside_3",
            "left_0", "left_1", "lid_0", "lid_1", "right_0", "right_1"
        };

        // ============================================================
        // PART 1: Integrity, prefix, new observation, mesh/solver, 0..3 mini.csv, 645 common CSVs, 67,520 DOFs
        // ============================================================
        var sb1 = new StringBuilder();
        sb1.AppendLine("============================================================");
        sb1.AppendLine("ANCHOR 557 BLIND AUDIT PART 1: INTEGRITY, PREFIX & 67520 DOFS");
        sb1.AppendLine("============================================================");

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

        byte[] baseI = File.ReadAllBytes(Path.Combine(baseDir, "mini.i"));
        byte[] obsI = File.ReadAllBytes(Path.Combine(obsDir, "mini.i"));
        bool prefixEq = (obsI.Length >= baseI.Length);
        if (prefixEq) for (int i = 0; i < baseI.Length; i++) if (obsI[i] != baseI[i]) { prefixEq = false; break; }
        string appText = Encoding.UTF8.GetString(obsI, baseI.Length, obsI.Length - baseI.Length);
        var appBlocks = new List<string>();
        foreach (string ln in appText.Split(new char[] { '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries))
            if (ln.Trim().StartsWith("[") && ln.Trim().EndsWith("]") && ln.Trim() != "[]") appBlocks.Add(ln.Trim());

        bool meshEq = BytesEqual(File.ReadAllBytes(Path.Combine(baseDir, "mini.msh")),
                                 File.ReadAllBytes(Path.Combine(obsDir, "mini.msh")));
        string baseBin = File.ReadAllText(Path.Combine(baseDir, "solver.sha256")).Trim();
        string obsBin = File.ReadAllText(Path.Combine(obsDir, "solver.sha256")).Trim();

        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Input prefix byte-identical: {0} (baseline={1} B, observed={2} B, appended={3} B)",
            prefixEq, baseI.Length, obsI.Length, obsI.Length - baseI.Length));
        sb1.AppendLine("  baseline mini.i sha256 = " + Sha256File(Path.Combine(baseDir, "mini.i")));
        sb1.AppendLine("  observed mini.i sha256 = " + Sha256File(Path.Combine(obsDir, "mini.i")));
        sb1.AppendLine("  appended blocks = " + string.Join(", ", appBlocks.ToArray()));
        sb1.AppendLine("  appended text (verbatim):");
        foreach (string ln in appText.Replace("\r\n", "\n").Split('\n'))
            if (ln.Length > 0) sb1.AppendLine("    | " + ln);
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

        // 645 common trace CSVs & 40 new contact_primary_motion557 CSVs
        string[] baseTraceFiles = Directory.GetFiles(baseTrace);
        string[] obsTraceFiles = Directory.GetFiles(obsTrace);
        var baseNames = new HashSet<string>(baseTraceFiles.Select(Path.GetFileName));
        var extraObsNames = new List<string>();
        foreach (string of in obsTraceFiles)
        {
            string nm = Path.GetFileName(of);
            if (!baseNames.Contains(nm)) extraObsNames.Add(nm);
        }
        extraObsNames.Sort(StringComparer.Ordinal);

        int commonTotal = 0, commonByteEq = 0, commonByteDiff = 0;
        foreach (string bf in baseTraceFiles)
        {
            string of = Path.Combine(obsTrace, Path.GetFileName(bf));
            commonTotal++;
            if (File.Exists(of) && BytesEqual(File.ReadAllBytes(bf), File.ReadAllBytes(of))) commonByteEq++;
            else commonByteDiff++;
        }
        int newMotionAllValid = 0, newMotionBadRows = 0, newMotionDup = 0, newMotionNonFin = 0;
        foreach (string nm in extraObsNames)
        {
            int d, nf;
            var pm = ReadPrimaryMotion(Path.Combine(obsTrace, nm), out d, out nf);
            newMotionDup += d;
            newMotionNonFin += nf;
            if (pm.Count == 9) newMotionAllValid++; else newMotionBadRows++;
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Common trace CSVs (baseline vs observed): total={0}, byte_identical={1}, byte_diff={2}",
            commonTotal, commonByteEq, commonByteDiff));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "New observed trace CSVs: count={0} (all 9-node valid={1}, bad_row_files={2}, dup={3}, non_finite={4})",
            extraObsNames.Count, newMotionAllValid, newMotionBadRows, newMotionDup, newMotionNonFin));

        // Parse BOTH 7.8 MB solver.logs and compare time schedule, exit state, all 40 norms, and all 67,520 signed DOFs
        var logBase = ParseSolverLog(Path.Combine(baseDir, "solver.log"));
        var logObs = ParseSolverLog(Path.Combine(obsDir, "solver.log"));

        int normCompared = 0, normExactStr = 0, timeExactStr = 0;
        int dofTotal = 0, dofExactStr = 0, dofMissing = 0, dofDup = 0, dofNonFin = 0;
        double maxNormDiff = 0.0, maxDofDiff = 0.0, maxReconRel = 0.0, maxReconAbs = 0.0;
        for (int s = 1; s <= 4; s++)
        {
            string tb = logBase.StepTimeStr.ContainsKey(s) ? logBase.StepTimeStr[s] : "MISSING";
            string to = logObs.StepTimeStr.ContainsKey(s) ? logObs.StepTimeStr[s] : "MISSING";
            if (tb == to) timeExactStr++;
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
                "  Step {0} (time base={1}, obs={2}): base_iters={3} (conv={4}, fail={5}), obs_iters={6} (conv={7}, fail={8})",
                s, tb, to,
                lb.Count, logBase.StepConverged.ContainsKey(s),
                logBase.StepFailCode.ContainsKey(s) ? logBase.StepFailCode[s] + "/" + logBase.StepFailIters[s] : "NONE",
                lo.Count, logObs.StepConverged.ContainsKey(s),
                logObs.StepFailCode.ContainsKey(s) ? logObs.StepFailCode[s] + "/" + logObs.StepFailIters[s] : "NONE"));
        }
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Step time strings match: {0}/4; All 40 printed |R| comparison: exact_str={1}/{2}, max_abs_diff={3:E6}; obs norm recon max_rel={4:E6}, max_abs={5:E6}",
            timeExactStr, normExactStr, normCompared, maxNormDiff, maxReconRel, maxReconAbs));
        sb1.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "All 67,520 signed DOF residuals (baseline vs observed): total={0}, exact_str={1}, missing={2}, dup={3}, non_finite={4}, max_abs_diff={5:E6}",
            dofTotal, dofExactStr, dofMissing, dofDup, dofNonFin, maxDofDiff));

        File.WriteAllText(Path.Combine(outDir, "blind_anchor557_integrity_repro.txt"), sb1.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 2: Mesh/topology identity, Step 3 last converged anchor fixing (NO Step 4 slip), Step 3->Step 4 iter 0 continuity
        // ============================================================
        var sb2 = new StringBuilder();
        sb2.AppendLine("============================================================");
        sb2.AppendLine("ANCHOR 557 BLIND AUDIT PART 2: MESH, STEP 3 ANCHOR & CONTINUITY");
        sb2.AppendLine("============================================================");

        Dictionary<int, double[]> b104RefCoords;
        var facetsByElPlus1 = VerifyMeshTopologyBoundary104(
            Path.Combine(obsDir, "mini.msh"),
            Path.Combine(obsTrace, "topology_elements_0000.csv"),
            Path.Combine(obsTrace, "topology_primary_inside_2_0000.csv"),
            logObs.NodeCoords, sb2, out b104RefCoords);

        // Determine Step 3 last converged iteration from solver.log
        int step3LastIter = logObs.ByStep[3].Last().Iter;
        string s3Tag = string.Format(CultureInfo.InvariantCulture, "0003_{0:D4}", step3LastIter);
        string s4ZeroTag = "0004_0000";

        // Read ONLY Step 3 last converged geometry & primary_motion (NO Step 4 slip used!)
        CsvTable g3 = ReadCsv(Path.Combine(obsTrace, "contact_geometry557_" + s3Tag + ".csv"));
        double[] g3Row557 = null;
        foreach (double[] r in g3.Rows) if ((int)Math.Round(r[g3.ColIndex["id"]]) == 557) { g3Row557 = r; break; }

        int s3El = (int)Math.Round(g3Row557[g3.ColIndex["el_inside_2"]]);
        int s3Side = (int)Math.Round(g3Row557[g3.ColIndex["side_inside_2"]]);
        int s3Ms = (int)Math.Round(g3Row557[g3.ColIndex["ms_inside_2"]]);
        double s3Nf = g3Row557[g3.ColIndex["nf_inside_2"]];
        double s3Px = g3Row557[g3.ColIndex["p557_x"]];
        double s3Py = g3Row557[g3.ColIndex["p557_y"]];
        double s3Nx = g3Row557[g3.ColIndex["n557_x"]];
        double s3Ny = g3Row557[g3.ColIndex["n557_y"]];

        int d3, nf3;
        var pm3 = ReadPrimaryMotion(Path.Combine(obsTrace, "contact_primary_motion557_" + s3Tag + ".csv"), out d3, out nf3);

        // Verify primary_motion557 ref coords against topology_primary_inside_2_0000.csv
        double maxB104RefErr = 0.0;
        foreach (var kv in b104RefCoords)
        {
            var p = pm3[kv.Key];
            double err = Math.Sqrt((p.RefX - kv.Value[0]) * (p.RefX - kv.Value[0]) + (p.RefY - kv.Value[1]) * (p.RefY - kv.Value[1]));
            if (err > maxB104RefErr) maxB104RefErr = err;
        }

        FacetInfo refFacet = facetsByElPlus1[s3El];
        int nodeA = refFacet.SideEndpoints[0];
        int nodeB = refFacet.SideEndpoints[1];
        PrimaryMotionRec recA3 = pm3[nodeA];
        PrimaryMotionRec recB3 = pm3[nodeB];

        double vx = recB3.DefX - recA3.DefX;
        double vy = recB3.DefY - recA3.DefY;
        double segLenSq = vx * vx + vy * vy;
        double segLen = Math.Sqrt(segLenSq);
        double ux = s3Px - recA3.DefX;
        double uy = s3Py - recA3.DefY;
        double xi = (ux * vx + uy * vy) / segLenSq;
        double wA = 1.0 - xi;
        double wB = xi;
        double reconX = wA * recA3.DefX + wB * recB3.DefX;
        double reconY = wA * recA3.DefY + wB * recB3.DefY;
        double perpDist = Math.Sqrt((s3Px - reconX) * (s3Px - reconX) + (s3Py - reconY) * (s3Py - reconY));
        double distToA = Math.Sqrt((s3Px - recA3.DefX) * (s3Px - recA3.DefX) + (s3Py - recA3.DefY) * (s3Py - recA3.DefY));
        double distToB = Math.Sqrt((s3Px - recB3.DefX) * (s3Px - recB3.DefX) + (s3Py - recB3.DefY) * (s3Py - recB3.DefY));

        // Check shared vertex status between facet 200/1 and 202/1
        FacetInfo f200 = facetsByElPlus1[200];
        FacetInfo f202 = facetsByElPlus1[202];
        var sharedNodes = f200.SideEndpoints.Intersect(f202.SideEndpoints).ToArray();
        int sharedVertex = sharedNodes[0];
        PrimaryMotionRec recShared3 = pm3[sharedVertex];
        double distToShared = Math.Sqrt((s3Px - recShared3.DefX) * (s3Px - recShared3.DefX) + (s3Py - recShared3.DefY) * (s3Py - recShared3.DefY));
        bool onSegment = (xi >= -1e-10 / segLen && xi <= 1.0 + 1e-10 / segLen && perpDist <= 1e-10);
        bool isSharedVertex = (distToShared <= 1e-10);

        // Cross-check on adjacent facet 200/1 [233, 235] at 0003_0002
        PrimaryMotionRec rec200A = pm3[f200.SideEndpoints[0]];
        PrimaryMotionRec rec200B = pm3[f200.SideEndpoints[1]];
        double v200x = rec200B.DefX - rec200A.DefX, v200y = rec200B.DefY - rec200A.DefY;
        double xi200 = ((s3Px - rec200A.DefX) * v200x + (s3Py - rec200A.DefY) * v200y) / (v200x * v200x + v200y * v200y);
        double r200x = (1.0 - xi200) * rec200A.DefX + xi200 * rec200B.DefX;
        double r200y = (1.0 - xi200) * rec200A.DefY + xi200 * rec200B.DefY;
        double perpDist200 = Math.Sqrt((s3Px - r200x) * (s3Px - r200x) + (s3Py - r200y) * (s3Py - r200y));

        sb2.AppendLine("------------------------------------------------------------");
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Step 3 last converged iteration: step=3, iter={0} (time={1}), contact_primary_motion557 vs topology ref coord max_err={2:E3} m",
            step3LastIter, logObs.StepTimeStr[3], maxB104RefErr));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Node 557 at {0} (NO Step 4 slip used): el_inside_2={1} (MOOSE elem {2}), side={3}, ms={4}, nf={5}",
            s3Tag, s3El, s3El - 1, s3Side, s3Ms, s3Nf));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  p557(0003_0002)   = ({0:G17}, {1:G17}) m", s3Px, s3Py));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  n557(0003_0002)   = ({0:G17}, {1:G17})", s3Nx, s3Ny));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Reference facet   = el+1={0} / side={1} (MOOSE elem {2}), endpoints=[{3}, {4}], seg_len={5:G17} m",
            s3El, s3Side, refFacet.MooseElemId, nodeA, nodeB, segLen));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Endpoint A ({0}) deformed = ({1:G17}, {2:G17}) m [ref=({3:G17},{4:G17}), disp=({5:G17},{6:G17})]",
            nodeA, recA3.DefX, recA3.DefY, recA3.RefX, recA3.RefY, recA3.DispX, recA3.DispY));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Endpoint B ({0}) deformed = ({1:G17}, {2:G17}) m [ref=({3:G17},{4:G17}), disp=({5:G17},{6:G17})]",
            nodeB, recB3.DefX, recB3.DefY, recB3.RefX, recB3.RefY, recB3.DispX, recB3.DispY));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Fixed linear interpolation param xi (A->B) = {0:G17} (w_{1}={2:G17}, w_{3}={4:G17})",
            xi, nodeA, wA, nodeB, wB));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  On-segment check (tol 1e-10 m): perp_dist={0:E6} m, on_segment={1}", perpDist, onSegment));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Distances to endpoints: dist(p557, node {0})={1:E6} m, dist(p557, node {2})={3:E6} m",
            nodeA, distToA, nodeB, distToB));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Shared vertex of 200/1 [{0},{1}] and 202/1 [{2},{3}]: node {4}; dist(p557, shared_node_{4})={5:E6} m -> ON_SHARED_VERTEX={6}",
            f200.SideEndpoints[0], f200.SideEndpoints[1], f202.SideEndpoints[0], f202.SideEndpoints[1],
            sharedVertex, distToShared, isSharedVertex));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Adjacent facet 200/1 [{0},{1}] cross-check at {2}: xi_200={3:G17} (1-xi_200={4:E6}), perp_dist_200={5:E6} m",
            f200.SideEndpoints[0], f200.SideEndpoints[1], s3Tag, xi200, 1.0 - xi200, perpDist200));

        // Step 3 iter 2 vs Step 4 iter 0 continuity check
        int d40, nf40;
        var pm40 = ReadPrimaryMotion(Path.Combine(obsTrace, "contact_primary_motion557_" + s4ZeroTag + ".csv"), out d40, out nf40);
        CsvTable g40 = ReadCsv(Path.Combine(obsTrace, "contact_geometry557_" + s4ZeroTag + ".csv"));
        double[] g40Row557 = null;
        foreach (double[] r in g40.Rows) if ((int)Math.Round(r[g40.ColIndex["id"]]) == 557) { g40Row557 = r; break; }
        CsvTable sl3 = ReadCsv(Path.Combine(obsTrace, "contact_slip557_" + s3Tag + ".csv"));
        double[] sl3Row557 = null;
        foreach (double[] r in sl3.Rows) if ((int)Math.Round(r[sl3.ColIndex["id"]]) == 557) { sl3Row557 = r; break; }
        CsvTable sl40 = ReadCsv(Path.Combine(obsTrace, "contact_slip557_" + s4ZeroTag + ".csv"));
        double[] sl40Row557 = null;
        foreach (double[] r in sl40.Rows) if ((int)Math.Round(r[sl40.ColIndex["id"]]) == 557) { sl40Row557 = r; break; }

        double maxB104DispDiff = 0.0, maxB104DefDiff = 0.0;
        foreach (int nid in pm3.Keys)
        {
            var a = pm3[nid];
            var b = pm40[nid];
            double dd = Math.Sqrt((a.DispX - b.DispX) * (a.DispX - b.DispX) + (a.DispY - b.DispY) * (a.DispY - b.DispY));
            double df = Math.Sqrt((a.DefX - b.DefX) * (a.DefX - b.DefX) + (a.DefY - b.DefY) * (a.DefY - b.DefY));
            if (dd > maxB104DispDiff) maxB104DispDiff = dd;
            if (df > maxB104DefDiff) maxB104DefDiff = df;
        }
        int s40El = (int)Math.Round(g40Row557[g40.ColIndex["el_inside_2"]]);
        int s40Side = (int)Math.Round(g40Row557[g40.ColIndex["side_inside_2"]]);
        int s40Ms = (int)Math.Round(g40Row557[g40.ColIndex["ms_inside_2"]]);
        double s40Px = g40Row557[g40.ColIndex["p557_x"]];
        double s40Py = g40Row557[g40.ColIndex["p557_y"]];
        double s40Nx = g40Row557[g40.ColIndex["n557_x"]];
        double s40Ny = g40Row557[g40.ColIndex["n557_y"]];
        double pDiff340 = Math.Sqrt((s40Px - s3Px) * (s40Px - s3Px) + (s40Py - s3Py) * (s40Py - s3Py));
        double nDiff340 = Math.Sqrt((s40Nx - s3Nx) * (s40Nx - s3Nx) + (s40Ny - s3Ny) * (s40Ny - s3Ny));

        double s3SlipMag = sl3Row557[sl3.ColIndex["dslip557_magnitude"]];
        double s40SlipX = sl40Row557[sl40.ColIndex["dslip557_x"]];
        double s40SlipY = sl40Row557[sl40.ColIndex["dslip557_y"]];
        double s40SlipMag = sl40Row557[sl40.ColIndex["dslip557_magnitude"]];

        bool pm340ByteEq = BytesEqual(
            File.ReadAllBytes(Path.Combine(obsTrace, "contact_primary_motion557_" + s3Tag + ".csv")),
            File.ReadAllBytes(Path.Combine(obsTrace, "contact_primary_motion557_" + s4ZeroTag + ".csv")));
        bool gm340ByteEq = BytesEqual(
            File.ReadAllBytes(Path.Combine(obsTrace, "contact_geometry557_" + s3Tag + ".csv")),
            File.ReadAllBytes(Path.Combine(obsTrace, "contact_geometry557_" + s4ZeroTag + ".csv")));

        sb2.AppendLine("------------------------------------------------------------");
        sb2.AppendLine("Step 3 iter 2 (0003_0002) vs Step 4 iter 0 (0004_0000) clock & geometry continuity (tol 1e-10 m):");
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Clock: Step 3 time={0}, Step 4 time={1}, dt={2:G15} (Step 4 iter 0 evaluates initial trial from converged Step 3 state)",
            logObs.StepTimeStr[3], logObs.StepTimeStr[4], logObs.StepTimeVal[4] - logObs.StepTimeVal[3]));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  CSV byte equality: primary_motion557={0}, geometry557={1}", pm340ByteEq, gm340ByteEq));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Boundary 104 (all 9 nodes): max_disp_diff={0:E6} m, max_deformed_pos_diff={1:E6} m",
            maxB104DispDiff, maxB104DefDiff));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Node 557 geometry: facet 0003_0002={0}/{1} (ms={2}) vs 0004_0000={3}/{4} (ms={5}), ||dp557||={6:E6} m, ||dn557||={7:E6}",
            s3El, s3Side, s3Ms, s40El, s40Side, s40Ms, pDiff340, nDiff340));
        sb2.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Node 557 slip at start: dslip_mag(0003_0002)={0:E6} m; dslip(0004_0000)=({1:E6}, {2:E6}), mag={3:E6} m",
            s3SlipMag, s40SlipX, s40SlipY, s40SlipMag));
        bool contPass = (maxB104DefDiff <= 1e-10 && pDiff340 <= 1e-10 && s3El == s40El && s3Side == s40Side && s3Ms == s40Ms && s40SlipMag <= 1e-10);
        sb2.AppendLine("  Step 3 -> Step 4 iter 0 continuity check (tol 1e-10 m): " + (contPass ? "PASS" : "FAIL"));

        File.WriteAllText(Path.Combine(outDir, "blind_anchor557_step3_anchor.txt"), sb2.ToString(), new UTF8Encoding(false));

        // ============================================================
        // PART 3: Step 4 (0..30) fixed material-point transport & 2D slip vector comparison + anchor y-diff
        // ============================================================
        var step4Log = logObs.ByStep[4];
        var resMap = new Dictionary<int, SolverIterRec>();
        foreach (var r in step4Log) resMap[r.Iter] = r;

        var predRows = new List<Step4PredRow>();
        int pMissing = 0, pDup = 0, pNonFin = 0, pCrossMis = 0;
        double maxAnchorVsNode235Diff = 0.0;

        for (int it = 0; it <= 30; it++)
        {
            string tag = string.Format(CultureInfo.InvariantCulture, "0004_{0:D4}", it);
            string pPm = Path.Combine(obsTrace, "contact_primary_motion557_" + tag + ".csv");
            string pGm = Path.Combine(obsTrace, "contact_geometry557_" + tag + ".csv");
            string pSl = Path.Combine(obsTrace, "contact_slip557_" + tag + ".csv");
            if (!File.Exists(pPm) || !File.Exists(pGm) || !File.Exists(pSl)) { pMissing++; continue; }

            int dm, nfm;
            var pm = ReadPrimaryMotion(pPm, out dm, out nfm);
            pDup += dm; pNonFin += nfm;

            CsvTable tg = ReadCsv(pGm);
            CsvTable ts = ReadCsv(pSl);
            double[] gr = null, sr = null;
            int gFound = 0, sFound = 0;
            foreach (double[] r in tg.Rows) if ((int)Math.Round(r[tg.ColIndex["id"]]) == 557) { gr = r; gFound++; }
            foreach (double[] r in ts.Rows) if ((int)Math.Round(r[ts.ColIndex["id"]]) == 557) { sr = r; sFound++; }
            if (gFound != 1 || sFound != 1) { if (gFound == 0 || sFound == 0) pMissing++; else pDup++; continue; }

            foreach (double v in gr) if (double.IsNaN(v) || double.IsInfinity(v)) pNonFin++;
            foreach (double v in sr) if (double.IsNaN(v) || double.IsInfinity(v)) pNonFin++;

            int elG = (int)Math.Round(gr[tg.ColIndex["el_inside_2"]]);
            int sideG = (int)Math.Round(gr[tg.ColIndex["side_inside_2"]]);
            int msG = (int)Math.Round(gr[tg.ColIndex["ms_inside_2"]]);
            double nfG = gr[tg.ColIndex["nf_inside_2"]];

            int elS = (int)Math.Round(sr[ts.ColIndex["el_inside_2"]]);
            int sideS = (int)Math.Round(sr[ts.ColIndex["side_inside_2"]]);
            int msS = (int)Math.Round(sr[ts.ColIndex["ms_inside_2"]]);
            double nfS = sr[ts.ColIndex["nf_inside_2"]];
            if (elG != elS || sideG != sideS || msG != msS || nfG != nfS) pCrossMis++;

            double px = gr[tg.ColIndex["p557_x"]];
            double py = gr[tg.ColIndex["p557_y"]];
            double sx = sr[ts.ColIndex["dslip557_x"]];
            double sy = sr[ts.ColIndex["dslip557_y"]];

            // Transport the FIXED Step-3 material point using ONLY nodeA and nodeB displacements and fixed xi
            var aCur = pm[nodeA];
            var bCur = pm[nodeB];
            double ancX = wA * aCur.DefX + wB * bCur.DefX;
            double ancY = wA * aCur.DefY + wB * bCur.DefY;

            var n235 = pm[sharedVertex];
            double dAnc235 = Math.Sqrt((ancX - n235.DefX) * (ancX - n235.DefX) + (ancY - n235.DefY) * (ancY - n235.DefY));
            if (dAnc235 > maxAnchorVsNode235Diff) maxAnchorVsNode235Diff = dAnc235;

            double predX = px - ancX;
            double predY = py - ancY;
            double ex = predX - sx;
            double ey = predY - sy;
            double verr = Math.Sqrt(ex * ex + ey * ey);

            predRows.Add(new Step4PredRow
            {
                Iter = it, Ms = msG, El = elG, Side = sideG, Nf = nfG,
                P557X = px, P557Y = py,
                AnchorX = ancX, AnchorY = ancY,
                Node235X = n235.DefX, Node235Y = n235.DefY,
                Node235DispX = n235.DispX, Node235DispY = n235.DispY,
                PredSlipX = predX, PredSlipY = predY,
                SolSlipX = sx, SolSlipY = sy,
                ErrX = ex, ErrY = ey, VecErr = verr,
                ResStr = resMap[it].PrintedResStr
            });
        }

        var win = predRows.Where(x => x.Iter >= 4 && x.Iter <= 30).OrderBy(x => x.Iter).ToList();
        var even = win.Where(x => x.Iter % 2 == 0).ToList();
        var odd = win.Where(x => x.Iter % 2 == 1).ToList();

        double tol = 1e-10;
        double maxVecAll = predRows.Max(x => x.VecErr);
        double maxErrXAll = predRows.Max(x => Math.Abs(x.ErrX));
        double maxErrYAll = predRows.Max(x => Math.Abs(x.ErrY));

        double maxVecWin = win.Max(x => x.VecErr);
        double minVecWin = win.Min(x => x.VecErr);
        double maxErrXWin = win.Max(x => Math.Abs(x.ErrX));
        double maxErrYWin = win.Max(x => Math.Abs(x.ErrY));
        int winOverTol = win.Count(x => x.VecErr > tol);
        int allOverTol = predRows.Count(x => x.VecErr > tol);

        string verdict;
        if (!onSegment || !contPass || pMissing > 0 || pDup > 0 || pNonFin > 0 || pCrossMis > 0 || win.Count != 27)
            verdict = "READBACK_INCOMPLETE";
        else if (maxVecWin <= tol && winOverTol == 0)
            verdict = "FIXED_ANCHOR_COMPATIBLE";
        else
            verdict = "FIXED_ANCHOR_MISMATCH";

        // Separate descriptive stats: transported anchor y (and x), p557_y, solver dslip_y
        double evenAncY = even.Average(x => x.AnchorY);
        double oddAncY = odd.Average(x => x.AnchorY);
        double diffAncY = oddAncY - evenAncY;

        double evenAncX = even.Average(x => x.AnchorX);
        double oddAncX = odd.Average(x => x.AnchorX);
        double diffAncX = oddAncX - evenAncX;

        double evenPy = even.Average(x => x.P557Y);
        double oddPy = odd.Average(x => x.P557Y);
        double diffPy = oddPy - evenPy;

        double evenSy = even.Average(x => x.SolSlipY);
        double oddSy = odd.Average(x => x.SolSlipY);
        double diffSy = oddSy - evenSy;

        double even235DispY = even.Average(x => x.Node235DispY);
        double odd235DispY = odd.Average(x => x.Node235DispY);
        double diff235DispY = odd235DispY - even235DispY;

        var sb3 = new StringBuilder();
        sb3.AppendLine("============================================================");
        sb3.AppendLine("ANCHOR 557 BLIND AUDIT PART 3: STEP 4 TRANSPORT & VERDICT");
        sb3.AppendLine("============================================================");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Step 4 (0..30) rows={0}/31, missing={1}, dup={2}, non_finite={3}, geom_vs_slip_mis={4}",
            predRows.Count, pMissing, pDup, pNonFin, pCrossMis));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "Fixed Step-3 anchor: ref_facet={0}/{1}, endpoints=[{2},{3}], xi={4:G17}, max_dist(anchor, deformed_node_{5}) across 0..30 = {6:E6} m",
            s3El, s3Side, nodeA, nodeB, xi, sharedVertex, maxAnchorVsNode235Diff));
        sb3.AppendLine("-- Vector error summary (pred_slip = p557 - p_anchor vs solver dslip557) --");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Registered window 4..30 (n={0}: even={1}, odd={2}; tol={3:E1} m):",
            win.Count, even.Count, odd.Count, tol));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "    max ||pred - solver||_2 = {0:E12} m (min={1:E12} m), max |err_x| = {2:E12} m, max |err_y| = {3:E12} m, count(>tol) = {4}/{5}",
            maxVecWin, minVecWin, maxErrXWin, maxErrYWin, winOverTol, win.Count));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Full Step 4 window 0..30 (n={0}): max ||pred - solver||_2 = {1:E12} m, max |err_x| = {2:E12} m, max |err_y| = {3:E12} m, count(>tol) = {4}/{5}",
            predRows.Count, maxVecAll, maxErrXAll, maxErrYAll, allOverTol, predRows.Count));
        sb3.AppendLine("-- Registered verdict --");
        sb3.AppendLine("  RESULT_CODE = " + verdict);
        sb3.AppendLine("  Internal starting facet ID / local coord direct CSV observation: NOT DIRECTLY PRINTED by PenetrationAux (unique facet ownership at shared vertex 235 cannot be directly asserted from CSV alone).");
        sb3.AppendLine("  Physical 2x2 status: TECHNICAL_INCOMPLETE (3/32 completed, Step 4 DIVERGED_MAX_IT at 30 iters; 49-disk on hold).");
        sb3.AppendLine("-- Separate transported anchor statistics on 4..30 (odd_mean - even_mean) --");
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  p_anchor_y (m): even_mean={0:G17}, odd_mean={1:G17}, odd-even={2:G17} m ({3:G17} um)",
            evenAncY, oddAncY, diffAncY, diffAncY * 1e6));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  node235_disp_y: even_mean={0:G17}, odd_mean={1:G17}, odd-even={2:G17} m ({3:G17} um)",
            even235DispY, odd235DispY, diff235DispY, diff235DispY * 1e6));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  p_anchor_x (m): even_mean={0:G17}, odd_mean={1:G17}, odd-even={2:G17} m ({3:G17} um)",
            evenAncX, oddAncX, diffAncX, diffAncX * 1e6));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  p557_y (m):     even_mean={0:G17}, odd_mean={1:G17}, odd-even={2:G17} m ({3:G17} um)",
            evenPy, oddPy, diffPy, diffPy * 1e6));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  dslip557_y (m): even_mean={0:G17}, odd_mean={1:G17}, odd-even={2:G17} m ({3:G17} um)",
            evenSy, oddSy, diffSy, diffSy * 1e6));
        sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "  Check |(diff_p557_y - diff_dslip_y) - diff_p_anchor_y| = {0:E12} m",
            Math.Abs((diffPy - diffSy) - diffAncY)));
        sb3.AppendLine("-- Per-iteration table (Step 4, iter 0..30) --");
        sb3.AppendLine("iter | ms | facet | p_anchor_x (m)        | p_anchor_y (m)        | pred_x (m)             | sol_x (m)              | pred_y (m)             | sol_y (m)              | vec_err (m)");
        foreach (var r in predRows)
        {
            sb3.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0,4} | {1,2} | {2}/{3} | {4,21:G15} | {5,21:G15} | {6,22:G15} | {7,22:G15} | {8,22:G15} | {9,22:G15} | {10:E6}",
                r.Iter, r.Ms, r.El, r.Side,
                r.AnchorX, r.AnchorY, r.PredSlipX, r.SolSlipX, r.PredSlipY, r.SolSlipY, r.VecErr));
        }

        File.WriteAllText(Path.Combine(outDir, "blind_anchor557_step4_prediction.txt"), sb3.ToString(), new UTF8Encoding(false));
    }
}
