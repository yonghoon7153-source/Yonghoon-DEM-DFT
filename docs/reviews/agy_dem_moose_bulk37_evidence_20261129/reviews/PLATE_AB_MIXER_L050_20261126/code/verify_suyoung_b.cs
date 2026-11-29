using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Web.Script.Serialization;

// Independent blind computation for Suyoung Diagnostic B.
// NEVER reads run/summary.json or compare_last/.
public static class BlindSuyoungB
{
    [DllImport("ucrtbase.dll", CallingConvention = CallingConvention.Cdecl, CharSet = CharSet.Ansi)]
    private static extern double strtod(string s, IntPtr endptr);

    private static readonly string[] ARMS = {
        "R1-G1-PLATE-P-V4-16",
        "R1-G1-PLATE-P-V4-32",
        "R1-G1-PLATE-P-V4-24",
        "R1-G1-PLATE-P-V4-48"
    };

    // Registered displacements from rules/suyoung_B.md line 22 (model length units)
    private static readonly Dictionary<string, Tuple<double, double>> REG_POINTS = new Dictionary<string, Tuple<double, double>>
    {
        { "16_32", Tuple.Create(0.0010483643673264015, 0.00287879734022517) },
        { "24_48", Tuple.Create(0.0010726580157671278, 0.0029750375628941755) }
    };

    private static readonly string[] TERMS = {
        "bottom","lower","upper","grid","delta_py_lower","cut","cut_coarse","other",
        "top","side_y","body_y","reconstructed","reconstructed_coarse","residual","residual_coarse",
        "delta_py_total","whole_residual"
    };

    private static string Sha256Hex(byte[] data)
    {
        using (var sha = SHA256.Create())
        {
            byte[] h = sha.ComputeHash(data);
            var sb = new StringBuilder(64);
            for (int i = 0; i < h.Length; i++) sb.Append(h[i].ToString("x2"));
            return sb.ToString();
        }
    }

    private static string Sha256File(string path)
    {
        using (var sha = SHA256.Create())
        using (var fs = File.OpenRead(path))
        {
            byte[] h = sha.ComputeHash(fs);
            var sb = new StringBuilder(64);
            for (int i = 0; i < h.Length; i++) sb.Append(h[i].ToString("x2"));
            return sb.ToString();
        }
    }

    private static int ReadFull(Stream s, byte[] buf, int off, int cnt)
    {
        int t = 0;
        while (t < cnt) { int n = s.Read(buf, off + t, cnt - t); if (n <= 0) break; t += n; }
        return t;
    }

    private static string CStr(byte[] b, int o, int l)
    {
        int e = o; while (e < o + l && b[e] != 0) e++;
        return Encoding.UTF8.GetString(b, o, e - o);
    }

    private static Dictionary<string, byte[]> ReadTarMembers(string tarGzPath, Func<string, bool> predicate)
    {
        var map = new Dictionary<string, byte[]>(StringComparer.Ordinal);
        byte[] hdr = new byte[512], pad = new byte[512];
        string paxPath = null, gnuLong = null;
        using (var fs = File.OpenRead(tarGzPath))
        using (var gz = new GZipStream(fs, CompressionMode.Decompress))
        {
            while (ReadFull(gz, hdr, 0, 512) == 512)
            {
                bool z = true; for (int k = 0; k < 512; k++) if (hdr[k] != 0) { z = false; break; }
                if (z) break;
                char tf = (char)hdr[156];
                string szs = Encoding.ASCII.GetString(hdr, 124, 12).Trim('\0', ' ');
                long sz = szs.Length == 0 ? 0 : Convert.ToInt64(szs, 8);
                string nm = CStr(hdr, 0, 100);
                string pfx = CStr(hdr, 345, 155);
                if (pfx.Length > 0) nm = pfx + "/" + nm;
                long padded = ((sz + 511) / 512) * 512;
                long rem = padded - sz;

                if (tf == 'L')
                {
                    byte[] d = new byte[sz]; ReadFull(gz, d, 0, (int)sz); if (rem > 0) ReadFull(gz, pad, 0, (int)rem);
                    gnuLong = Encoding.UTF8.GetString(d).TrimEnd('\0'); continue;
                }
                if (tf == 'x' || tf == 'g')
                {
                    byte[] d = new byte[sz]; ReadFull(gz, d, 0, (int)sz); if (rem > 0) ReadFull(gz, pad, 0, (int)rem);
                    if (tf == 'x')
                    {
                        string text = Encoding.UTF8.GetString(d); int pos = 0;
                        while (pos < text.Length)
                        {
                            int sp = text.IndexOf(' ', pos); if (sp < 0) break;
                            int rl = int.Parse(text.Substring(pos, sp - pos), CultureInfo.InvariantCulture);
                            string rec = text.Substring(sp + 1, rl - (sp - pos) - 1).TrimEnd('\n');
                            if (rec.StartsWith("path=")) paxPath = rec.Substring(5);
                            pos += rl;
                        }
                    }
                    continue;
                }
                if (paxPath != null) { nm = paxPath; paxPath = null; }
                if (gnuLong != null) { nm = gnuLong; gnuLong = null; }

                if ((tf == '\0' || tf == '0') && predicate(nm))
                {
                    byte[] d = new byte[sz]; ReadFull(gz, d, 0, (int)sz);
                    if (rem > 0) ReadFull(gz, pad, 0, (int)rem);
                    map[nm] = d;
                }
                else
                {
                    byte[] skip = new byte[65536]; long left = padded;
                    while (left > 0) { int g = gz.Read(skip, 0, (int)Math.Min(left, skip.Length)); if (g <= 0) break; left -= g; }
                }
            }
        }
        return map;
    }

    private sealed class ExactJsonStrtod
    {
        private readonly string s; private int i;
        public ExactJsonStrtod(string s) { this.s = s; this.i = 0; }
        private void Ws() { while (i < s.Length && (s[i] == ' ' || s[i] == '\t' || s[i] == '\r' || s[i] == '\n')) i++; }
        public object Val()
        {
            Ws(); char c = s[i];
            if (c == '{') return Obj(); if (c == '[') return Arr(); if (c == '"') return Str();
            if (c == 't') { i += 4; return true; } if (c == 'f') { i += 5; return false; } if (c == 'n') { i += 4; return null; }
            return Num();
        }
        private Dictionary<string, object> Obj()
        {
            var d = new Dictionary<string, object>(StringComparer.Ordinal); i++; Ws();
            if (s[i] == '}') { i++; return d; }
            while (true) { Ws(); string k = Str(); Ws(); i++; d[k] = Val(); Ws(); if (s[i] == '}') { i++; return d; } i++; }
        }
        private List<object> Arr()
        {
            var a = new List<object>(); i++; Ws(); if (s[i] == ']') { i++; return a; }
            while (true) { a.Add(Val()); Ws(); if (s[i] == ']') { i++; return a; } i++; }
        }
        private string Str()
        {
            i++; var sb = new StringBuilder();
            while (s[i] != '"')
            {
                if (s[i] == '\\')
                {
                    i++; char e = s[i++];
                    if (e == '"' || e == '\\' || e == '/') sb.Append(e);
                    else if (e == 'b') sb.Append('\b'); else if (e == 'f') sb.Append('\f');
                    else if (e == 'n') sb.Append('\n'); else if (e == 'r') sb.Append('\r');
                    else if (e == 't') sb.Append('\t'); else if (e == 'u') { sb.Append((char)Convert.ToInt32(s.Substring(i, 4), 16)); i += 4; }
                }
                else sb.Append(s[i++]);
            }
            i++; return sb.ToString();
        }
        private object Num()
        {
            int st = i; bool fl = false; if (s[i] == '-') i++;
            while (i < s.Length && char.IsDigit(s[i])) i++;
            if (i < s.Length && s[i] == '.') { fl = true; i++; while (i < s.Length && char.IsDigit(s[i])) i++; }
            if (i < s.Length && (s[i] == 'e' || s[i] == 'E')) { fl = true; i++; if (i < s.Length && (s[i] == '+' || s[i] == '-')) i++; while (i < s.Length && char.IsDigit(s[i])) i++; }
            string tok = s.Substring(st, i - st);
            if (!fl) { long lv; if (long.TryParse(tok, NumberStyles.Integer, CultureInfo.InvariantCulture, out lv)) return lv; }
            return strtod(tok, IntPtr.Zero);
        }
    }

    private static double Interp(double[] uAxis, double[] vals, double u)
    {
        int idx = Array.BinarySearch(uAxis, u);
        if (idx >= 0) return vals[idx];
        int ins = ~idx;
        if (ins <= 0 || ins >= uAxis.Length) throw new InvalidOperationException("Extrapolation at u=" + u);
        double u0 = uAxis[ins - 1], u1 = uAxis[ins];
        return vals[ins - 1] + (vals[ins] - vals[ins - 1]) * ((u - u0) / (u1 - u0));
    }

    public static string Run(string tarA, string tarB, string outJsonPath, string outTxtPath)
    {
        var jss = new JavaScriptSerializer { MaxJsonLength = int.MaxValue };
        string shaA = Sha256File(tarA);
        string shaB = Sha256File(tarB);

        var aWanted = new HashSet<string>(StringComparer.Ordinal);
        foreach (var a in ARMS) aWanted.Add("run/arms/" + a + "/trace.csv");
        var aBlobs = ReadTarMembers(tarA, nm => aWanted.Contains(nm));

        // Explicitly exclude run/summary.json during blind computation!
        var bBlobs = ReadTarMembers(tarB, nm => nm != "run/summary.json");

        var sb = new StringBuilder();
        sb.AppendLine("SUYOUNG_B_BLIND_INDEPENDENT_TABLE (no run/summary.json, no compare_last)");
        sb.AppendLine("tarA_sha256=" + shaA);
        sb.AppendLine("tarB_sha256=" + shaB);

        // Verify internal run/SHA256SUMS for all non-summary members
        int internalShaOk = 0, internalShaBad = 0;
        if (bBlobs.ContainsKey("run/SHA256SUMS"))
        {
            foreach (string line in Encoding.UTF8.GetString(bBlobs["run/SHA256SUMS"]).Split('\n'))
            {
                string tr = line.Trim();
                if (tr.Length == 0) continue;
                int sp = tr.IndexOf(' ');
                string exp = tr.Substring(0, sp).Trim().ToLowerInvariant();
                string rel = tr.Substring(sp).Trim();
                string key = "run/" + rel;
                if (key == "run/summary.json") continue; // keep blind
                if (bBlobs.ContainsKey(key) && Sha256Hex(bBlobs[key]) == exp) internalShaOk++;
                else { internalShaBad++; sb.AppendLine("INTERNAL_SHA_MISMATCH: " + rel); }
            }
        }
        sb.AppendLine("internal_sha256sums_non_summary: ok=" + internalShaOk + " bad=" + internalShaBad);

        var plan = (Dictionary<string, object>)new ExactJsonStrtod(Encoding.UTF8.GetString(bBlobs["run/plan.json"])).Val();
        var exec = (Dictionary<string, object>)new ExactJsonStrtod(Encoding.UTF8.GetString(bBlobs["run/execution.json"])).Val();

        var armPressureSeries = new Dictionary<string, Dictionary<string, double[]>>();
        var armUAxis = new Dictionary<string, double[]>();
        var armReports = new Dictionary<string, object>();

        sb.AppendLine("=== 4 ARMS PREFIX, EVENTS & BALANCE VERIFICATION ===");
        foreach (var arm in ARMS)
        {
            byte[] aTrace = aBlobs["run/arms/" + arm + "/trace.csv"];
            byte[] bNative = bBlobs["run/arms/" + arm + "/native.csv"];
            byte[] bObs = bBlobs["run/arms/" + arm + "/observations.csv"];
            var receipt = (Dictionary<string, object>)new ExactJsonStrtod(Encoding.UTF8.GetString(bBlobs["run/arms/" + arm + "/receipt.json"])).Val();
            var armPlan = (Dictionary<string, object>)plan[arm];
            var armExec = (Dictionary<string, object>)((Dictionary<string, object>)exec["arms"])[arm];

            // 1. Byte-for-byte prefix match against A trace.csv
            bool prefixMatch = (bNative.Length <= aTrace.Length);
            if (prefixMatch)
            {
                for (int k = 0; k < bNative.Length; k++)
                    if (bNative[k] != aTrace[k]) { prefixMatch = false; break; }
            }
            string natSha = Sha256Hex(bNative);
            string obsSha = Sha256Hex(bObs);
            bool receiptHashOk = (natSha == (string)receipt["prefix_sha256"] && natSha == (string)armPlan["prefix_sha256"] && obsSha == (string)receipt["observations_sha256"]);

            // Parse native.csv for independent cross-check of bottom_force, top_force, momentum_y, u, bottom_MPa
            var natFb = new List<double>(); var natFt = new List<double>();
            var natPy = new List<double>(); var natU = new List<double>(); var natPb = new List<double>();
            using (var sr = new StreamReader(new MemoryStream(bNative), Encoding.ASCII))
            {
                string[] cols = sr.ReadLine().Split(',');
                int iU = Array.IndexOf(cols, "u"), iFb = Array.IndexOf(cols, "bottom_force"), iFt = Array.IndexOf(cols, "top_force");
                int iPb = Array.IndexOf(cols, "bottom_MPa"), iPy = Array.IndexOf(cols, "momentum_y");
                string ln;
                while ((ln = sr.ReadLine()) != null)
                {
                    if (ln.Length == 0) continue;
                    string[] p = ln.Split(',');
                    natU.Add(strtod(p[iU], IntPtr.Zero));
                    natFb.Add(strtod(p[iFb], IntPtr.Zero));
                    natFt.Add(strtod(p[iFt], IntPtr.Zero));
                    natPb.Add(strtod(p[iPb], IntPtr.Zero));
                    natPy.Add(strtod(p[iPy], IntPtr.Zero));
                }
            }

            // Parse observations.csv
            double dtPlan = Convert.ToDouble(armPlan["dt"]);
            double initGap = Convert.ToDouble(receipt["initial_gap"]);
            int nStepsPlan = Convert.ToInt32(armPlan["steps"]);

            var uList = new List<double>(nStepsPlan);
            var mpaSeries = new Dictionary<string, List<double>>();
            foreach (var k in TERMS) mpaSeries[k] = new List<double>(nStepsPlan);

            // Balance maxima
            double maxProj1WallGrid = 0, maxProj1Split = 0, maxProj1Frac = 0;
            double maxProj2WallGrid = 0, maxProj2Split = 0, maxProj2Frac = 0;
            double maxSumBottomErr = 0, maxSumLowerUpperErr = 0, maxBotNativeErr = 0, maxTopNativeErr = 0;
            double maxWholeRes = 0, maxWholeResFrac = 0, maxWholeResStoredDiff = 0;
            double maxReconStoredDiff = 0, maxReconCoarseStoredDiff = 0;
            double maxResStoredDiff = 0, maxResCoarseStoredDiff = 0;
            double maxSideBody = 0;
            int negGapBeforeStep = -1;

            // Events
            Dictionary<string, object> evGeo = null, evMult = null, evPress = null;
            var prevRow = new Dictionary<string, object>
            {
                { "step", 0 }, { "time", 0.0 }, { "u", 0.0 }, { "gap_after", initGap },
                { "bottom_MPa", 0.0 }, { "wall1", 0.0 }, { "wall2", 0.0 }
            };
            if (initGap <= 0.0)
            {
                evGeo = new Dictionary<string, object> { { "previous", null }, { "current", new Dictionary<string, object>(prevRow) } };
            }

            using (var sr = new StreamReader(new MemoryStream(bObs), Encoding.ASCII))
            {
                string[] cols = sr.ReadLine().Split(',');
                var ci = new Dictionary<string, int>();
                for (int c = 0; c < cols.Length; c++) ci[cols[c].Trim()] = c;

                string ln; int rowNum = 0;
                while ((ln = sr.ReadLine()) != null)
                {
                    if (ln.Length == 0) continue;
                    rowNum++;
                    string[] p = ln.Split(',');
                    int step = int.Parse(p[ci["step"]], CultureInfo.InvariantCulture);
                    if (step != rowNum) throw new InvalidOperationException("Step mismatch in " + arm);
                    double u = strtod(p[ci["u"]], IntPtr.Zero);
                    double time = strtod(p[ci["time"]], IntPtr.Zero);
                    double dt = strtod(p[ci["dt"]], IntPtr.Zero);
                    if (dt != dtPlan) throw new InvalidOperationException("dt mismatch in " + arm);
                    double g0 = strtod(p[ci["gap_before"]], IntPtr.Zero);
                    double g1 = strtod(p[ci["gap_after"]], IntPtr.Zero);
                    if (g0 <= 0.0 && negGapBeforeStep < 0) negGapBeforeStep = step;
                    double bMPa = strtod(p[ci["bottom_MPa"]], IntPtr.Zero);

                    double bottom = strtod(p[ci["bottom"]], IntPtr.Zero);
                    double lower = strtod(p[ci["lower"]], IntPtr.Zero);
                    double upper = strtod(p[ci["upper"]], IntPtr.Zero);
                    double grid = strtod(p[ci["grid"]], IntPtr.Zero);
                    double dpyL = strtod(p[ci["delta_py_lower"]], IntPtr.Zero);
                    double cut = strtod(p[ci["cut"]], IntPtr.Zero);
                    double cutC = strtod(p[ci["cut_coarse"]], IntPtr.Zero);
                    double other = strtod(p[ci["other"]], IntPtr.Zero);
                    double sideY = strtod(p[ci["side_y"]], IntPtr.Zero);
                    double bodyY = strtod(p[ci["body_y"]], IntPtr.Zero);
                    double top = strtod(p[ci["top"]], IntPtr.Zero);
                    double dpyTot = strtod(p[ci["delta_py_total"]], IntPtr.Zero);
                    double wholeResStored = strtod(p[ci["whole_residual"]], IntPtr.Zero);
                    double reconStored = strtod(p[ci["reconstructed"]], IntPtr.Zero);
                    double reconCStored = strtod(p[ci["reconstructed_coarse"]], IntPtr.Zero);
                    double resStored = strtod(p[ci["residual"]], IntPtr.Zero);
                    double resCStored = strtod(p[ci["residual_coarse"]], IntPtr.Zero);

                    double wall1 = strtod(p[ci["wall1"]], IntPtr.Zero);
                    double grid1 = strtod(p[ci["grid1"]], IntPtr.Zero);
                    double lower1 = strtod(p[ci["lower1"]], IntPtr.Zero);
                    double upper1 = strtod(p[ci["upper1"]], IntPtr.Zero);
                    double wall2 = strtod(p[ci["wall2"]], IntPtr.Zero);
                    double grid2 = strtod(p[ci["grid2"]], IntPtr.Zero);
                    double lower2 = strtod(p[ci["lower2"]], IntPtr.Zero);
                    double upper2 = strtod(p[ci["upper2"]], IntPtr.Zero);

                    // Projection checks (tighter lower bound on tol since sum m|vy| >= 0)
                    double tol1Lower = 2e-12 * Math.Max(1.0, Math.Abs(wall1));
                    double tol2Lower = 2e-12 * Math.Max(1.0, Math.Abs(wall2));
                    double e1wg = Math.Abs(grid1 - wall1);
                    double e1sp = Math.Abs((lower1 + upper1) - grid1);
                    double e2wg = Math.Abs(grid2 - wall2);
                    double e2sp = Math.Abs((lower2 + upper2) - grid2);
                    maxProj1WallGrid = Math.Max(maxProj1WallGrid, e1wg);
                    maxProj1Split = Math.Max(maxProj1Split, e1sp);
                    maxProj1Frac = Math.Max(maxProj1Frac, Math.Max(e1wg, e1sp) / tol1Lower);
                    maxProj2WallGrid = Math.Max(maxProj2WallGrid, e2wg);
                    maxProj2Split = Math.Max(maxProj2Split, e2sp);
                    maxProj2Frac = Math.Max(maxProj2Frac, Math.Max(e2wg, e2sp) / tol2Lower);

                    maxSumBottomErr = Math.Max(maxSumBottomErr, Math.Abs(bottom - (wall1 + wall2)));
                    maxSumLowerUpperErr = Math.Max(maxSumLowerUpperErr, Math.Abs((lower + upper) - bottom));
                    maxBotNativeErr = Math.Max(maxBotNativeErr, Math.Abs(bottom - dt * natFb[step]));
                    maxTopNativeErr = Math.Max(maxTopNativeErr, Math.Abs(top + dt * natFt[step]));

                    double py0 = natPy[step - 1], py1 = natPy[step];
                    double wholeRes = (py1 - py0) - (bottom + top);
                    double wholeTol = 2e-12 * Math.Max(1.0, Math.Max(Math.Abs(py0), Math.Max(Math.Abs(py1), Math.Max(Math.Abs(bottom), Math.Abs(top)))));
                    maxWholeRes = Math.Max(maxWholeRes, Math.Abs(wholeRes));
                    maxWholeResFrac = Math.Max(maxWholeResFrac, Math.Abs(wholeRes) / wholeTol);
                    maxWholeResStoredDiff = Math.Max(maxWholeResStoredDiff, Math.Abs(wholeRes - wholeResStored));

                    // Independent reconstruction
                    double recon = dpyL - other - cut;
                    double reconC = dpyL - other - cutC;
                    double res = recon - lower;
                    double resC = reconC - lower;
                    maxReconStoredDiff = Math.Max(maxReconStoredDiff, Math.Abs(recon - reconStored));
                    maxReconCoarseStoredDiff = Math.Max(maxReconCoarseStoredDiff, Math.Abs(reconC - reconCStored));
                    maxResStoredDiff = Math.Max(maxResStoredDiff, Math.Abs(res - resStored));
                    maxResCoarseStoredDiff = Math.Max(maxResCoarseStoredDiff, Math.Abs(resC - resCStored));
                    maxSideBody = Math.Max(maxSideBody, Math.Max(Math.Abs(sideY), Math.Abs(bodyY)));

                    // First events
                    var curRow = new Dictionary<string, object>
                    {
                        { "step", step }, { "time", time }, { "u", u }, { "gap_after", g1 },
                        { "bottom_MPa", bMPa }, { "wall1", wall1 }, { "wall2", wall2 }
                    };
                    if (evGeo == null && g1 <= 0.0)
                        evGeo = new Dictionary<string, object> { { "previous", new Dictionary<string, object>(prevRow) }, { "current", new Dictionary<string, object>(curRow) } };
                    if (evMult == null && Math.Max(wall1, wall2) > 0.0)
                        evMult = new Dictionary<string, object> { { "projection", wall1 > 0.0 ? 1 : 2 }, { "previous", new Dictionary<string, object>(prevRow) }, { "current", new Dictionary<string, object>(curRow) } };
                    if (evPress == null && bMPa > 0.008)
                        evPress = new Dictionary<string, object> { { "previous", new Dictionary<string, object>(prevRow) }, { "current", new Dictionary<string, object>(curRow) } };
                    prevRow = curRow;

                    // Convert impulses to MPa FIRST on native step: * 10.0 / (0.1 * dt)
                    double scale = 10.0 / (0.1 * dt);
                    uList.Add(u);
                    mpaSeries["bottom"].Add(bottom * scale);
                    mpaSeries["lower"].Add(lower * scale);
                    mpaSeries["upper"].Add(upper * scale);
                    mpaSeries["grid"].Add(grid * scale);
                    mpaSeries["delta_py_lower"].Add(dpyL * scale);
                    mpaSeries["cut"].Add(cut * scale);
                    mpaSeries["cut_coarse"].Add(cutC * scale);
                    mpaSeries["other"].Add(other * scale);
                    mpaSeries["top"].Add(top * scale);
                    mpaSeries["side_y"].Add(sideY * scale);
                    mpaSeries["body_y"].Add(bodyY * scale);
                    mpaSeries["reconstructed"].Add(recon * scale);
                    mpaSeries["reconstructed_coarse"].Add(reconC * scale);
                    mpaSeries["residual"].Add(res * scale);
                    mpaSeries["residual_coarse"].Add(resC * scale);
                    mpaSeries["delta_py_total"].Add(dpyTot * scale);
                    mpaSeries["whole_residual"].Add(wholeRes * scale);
                }
                if (rowNum != nStepsPlan) throw new InvalidOperationException("Row count mismatch in " + arm);
            }

            armUAxis[arm] = uList.ToArray();
            var arrMap = new Dictionary<string, double[]>();
            foreach (var k in TERMS) arrMap[k] = mpaSeries[k].ToArray();
            armPressureSeries[arm] = arrMap;

            var armRep = new Dictionary<string, object>
            {
                { "status", receipt["status"] },
                { "rc", armExec["rc"] },
                { "steps", nStepsPlan },
                { "dt", dtPlan },
                { "initial_gap", initGap },
                { "prefix_bytes", bNative.Length },
                { "prefix_byte_match_A", prefixMatch },
                { "receipt_hashes_ok", receiptHashOk },
                { "section_issue", receipt["section_issue"] },
                { "first_gap_before_le0_step", negGapBeforeStep },
                { "events", new Dictionary<string, object>
                    {
                        { "geometry", evGeo },
                        { "positive_multiplier", evMult },
                        { "pressure_above_threshold", evPress }
                    }
                },
                { "balance_checks", new Dictionary<string, object>
                    {
                        { "max_proj1_wall_grid_diff", maxProj1WallGrid },
                        { "max_proj1_split_diff", maxProj1Split },
                        { "max_proj1_tol_frac_tight", maxProj1Frac },
                        { "max_proj2_wall_grid_diff", maxProj2WallGrid },
                        { "max_proj2_split_diff", maxProj2Split },
                        { "max_proj2_tol_frac_tight", maxProj2Frac },
                        { "max_bottom_vs_w1_plus_w2", maxSumBottomErr },
                        { "max_lower_plus_upper_vs_bottom", maxSumLowerUpperErr },
                        { "max_bottom_vs_dt_fb_native", maxBotNativeErr },
                        { "max_top_vs_minus_dt_ft_native", maxTopNativeErr },
                        { "max_whole_residual", maxWholeRes },
                        { "max_whole_residual_tol_frac", maxWholeResFrac },
                        { "max_whole_residual_vs_stored", maxWholeResStoredDiff },
                        { "max_reconstructed_vs_stored", maxReconStoredDiff },
                        { "max_reconstructed_coarse_vs_stored", maxReconCoarseStoredDiff },
                        { "max_residual_vs_stored", maxResStoredDiff },
                        { "max_residual_coarse_vs_stored", maxResCoarseStoredDiff },
                        { "max_side_or_body", maxSideBody }
                    }
                }
            };
            armReports[arm] = armRep;

            sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0}: steps={1} prefix_match={2} hashes_ok={3} section_issue={4} | evGeo={5} evMult=step{6}(proj{7}) evPress=step{8}",
                arm, nStepsPlan, prefixMatch, receiptHashOk, receipt["section_issue"] == null ? "null" : receipt["section_issue"].ToString(),
                evGeo == null ? "NONE" : ("step" + ((Dictionary<string, object>)evGeo["current"])["step"]),
                evMult == null ? -1 : ((Dictionary<string, object>)evMult["current"])["step"],
                evMult == null ? -1 : evMult["projection"],
                evPress == null ? -1 : ((Dictionary<string, object>)evPress["current"])["step"]));
            sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "  balances: proj1_wg={0:E2} proj1_sp={1:E2} proj2_wg={2:E2} proj2_sp={3:E2} bot_nat={4:E2} top_nat={5:E2} whole_res={6:E2} (frac={7:E2}) recon_diff={8:E2}/{9:E2}",
                maxProj1WallGrid, maxProj1Split, maxProj2WallGrid, maxProj2Split, maxBotNativeErr, maxTopNativeErr,
                maxWholeRes, maxWholeResFrac, maxReconStoredDiff, maxReconCoarseStoredDiff));
        }

        // Pairwise interpolation & disposition
        var pairReports = new Dictionary<string, object>();
        sb.AppendLine("=== PAIR COMPARISONS AT REGISTERED DISPLACEMENTS (MPa, coarse - fine) ===");
        foreach (var kv in REG_POINTS)
        {
            string pairKey = kv.Key;
            string[] nums = pairKey.Split('_');
            string cArm = "R1-G1-PLATE-P-V4-" + nums[0];
            string fArm = "R1-G1-PLATE-P-V4-" + nums[1];
            bool secIssue = (((Dictionary<string, object>)armReports[cArm])["section_issue"] != null) ||
                            (((Dictionary<string, object>)armReports[fArm])["section_issue"] != null);

            var ptsOut = new Dictionary<string, object>();
            var locations = new[] {
                Tuple.Create("common_detection", kv.Value.Item1),
                Tuple.Create("endpoint", kv.Value.Item2)
            };
            foreach (var loc in locations)
            {
                string where = loc.Item1;
                double u = loc.Item2;
                var cVals = new Dictionary<string, object>();
                var fVals = new Dictionary<string, object>();
                var dVals = new Dictionary<string, object>();
                foreach (var term in TERMS)
                {
                    double cv = Interp(armUAxis[cArm], armPressureSeries[cArm][term], u);
                    double fv = Interp(armUAxis[fArm], armPressureSeries[fArm][term], u);
                    cVals[term] = cv; fVals[term] = fv; dVals[term] = cv - fv;
                }
                ptsOut[where] = new Dictionary<string, object>
                {
                    { "u", u }, { "u_over_D", u / 0.1 },
                    { "coarse_MPa", cVals }, { "fine_MPa", fVals }, { "coarse_minus_fine_MPa", dVals }
                };
                sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                    "{0} {1} (u={2:R}, u/D={3:R}): bottom={4:R} lower={5:R} upper={6:R} recon_fine={7:R} recon_coarse={8:R} res_fine={9:R} res_coarse={10:R} | dpyL={11:R} cut={12:R} cutC={13:R} other={14:R}",
                    pairKey, where, u, u / 0.1,
                    dVals["bottom"], dVals["lower"], dVals["upper"],
                    dVals["reconstructed"], dVals["reconstructed_coarse"],
                    dVals["residual"], dVals["residual_coarse"],
                    dVals["delta_py_lower"], dVals["cut"], dVals["cut_coarse"], dVals["other"]));
            }

            // Apply disposition table from rules/suyoung_B.md §3 at endpoint
            var epDelta = (Dictionary<string, object>)((Dictionary<string, object>)ptsOut["endpoint"])["coarse_minus_fine_MPa"];
            double wallLo = (double)epDelta["lower"];
            double recF = (double)epDelta["reconstructed"];
            double recC = (double)epDelta["reconstructed_coarse"];
            string disp;
            if (secIssue) disp = "INTERNAL_UNRESOLVED";
            else if (Math.Min(recF, recC) <= 0.0 && 0.0 <= Math.Max(recF, recC)) disp = "INTERNAL_UNRESOLVED";
            else if (wallLo * recF > 0.0) disp = "SAME_DIRECTION";
            else disp = "DIFFERENT_DIRECTION";

            sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0} ENDPOINT DISPOSITION = {1} (lower={2:R}, recon_fine={3:R}, recon_coarse={4:R})",
                pairKey, disp, wallLo, recF, recC));

            pairReports[pairKey] = new Dictionary<string, object>
            {
                { "disposition", disp },
                { "points", ptsOut }
            };
        }

        var fullOut = new Dictionary<string, object>
        {
            { "tarA_sha256", shaA },
            { "tarB_sha256", shaB },
            { "arms", armReports },
            { "pairs", pairReports }
        };
        File.WriteAllText(outJsonPath, jss.Serialize(fullOut), new UTF8Encoding(false));
        File.WriteAllText(outTxtPath, sb.ToString(), new UTF8Encoding(false));
        return sb.ToString();
    }
}
