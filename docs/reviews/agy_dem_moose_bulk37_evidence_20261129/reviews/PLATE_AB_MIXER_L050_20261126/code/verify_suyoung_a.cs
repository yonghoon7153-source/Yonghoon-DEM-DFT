using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using System.Web.Script.Serialization;

public static class CleanSuyoungEvidence
{
    [DllImport("ucrtbase.dll", CallingConvention = CallingConvention.Cdecl, CharSet = CharSet.Ansi)]
    private static extern double strtod(string s, IntPtr endptr);

    private const double D = 0.1;
    private const double THRESHOLD = 0.008;
    private static readonly string[] GROUPS = { "G1-PLATE-P-V4", "G1-PLATE-E-V4", "G1-PLATE-P-V0" };
    private static readonly int[] CELLS = { 8, 16, 24, 32, 48 };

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

    private static double Interp(double u, double[] axis, double[] values)
    {
        int idx = Array.BinarySearch(axis, u);
        if (idx >= 0) return values[idx];
        int ins = ~idx;
        if (ins <= 0 || ins >= axis.Length) throw new InvalidOperationException("Extrapolation at u=" + u);
        double u0 = axis[ins - 1], u1 = axis[ins];
        double v0 = values[ins - 1], v1 = values[ins];
        return v0 + (v1 - v0) * ((u - u0) / (u1 - u0));
    }

    private sealed class ExactJsonStrtod
    {
        private readonly string s;
        private int i;
        public ExactJsonStrtod(string s) { this.s = s; this.i = 0; }
        private void Ws() { while (i < s.Length && (s[i] == ' ' || s[i] == '\t' || s[i] == '\r' || s[i] == '\n')) i++; }
        public object Val()
        {
            Ws();
            char c = s[i];
            if (c == '{') return Obj();
            if (c == '[') return Arr();
            if (c == '"') return Str();
            if (c == 't') { i += 4; return true; }
            if (c == 'f') { i += 5; return false; }
            if (c == 'n') { i += 4; return null; }
            return Num();
        }
        private Dictionary<string, object> Obj()
        {
            var d = new Dictionary<string, object>(StringComparer.Ordinal);
            i++; Ws();
            if (s[i] == '}') { i++; return d; }
            while (true)
            {
                Ws(); string k = Str(); Ws(); i++;
                d[k] = Val(); Ws();
                if (s[i] == '}') { i++; return d; }
                i++;
            }
        }
        private List<object> Arr()
        {
            var a = new List<object>();
            i++; Ws();
            if (s[i] == ']') { i++; return a; }
            while (true)
            {
                a.Add(Val()); Ws();
                if (s[i] == ']') { i++; return a; }
                i++;
            }
        }
        private string Str()
        {
            i++;
            var sb = new StringBuilder();
            while (s[i] != '"')
            {
                if (s[i] == '\\')
                {
                    i++; char e = s[i++];
                    if (e == '"' || e == '\\' || e == '/') sb.Append(e);
                    else if (e == 'b') sb.Append('\b');
                    else if (e == 'f') sb.Append('\f');
                    else if (e == 'n') sb.Append('\n');
                    else if (e == 'r') sb.Append('\r');
                    else if (e == 't') sb.Append('\t');
                    else if (e == 'u') { sb.Append((char)Convert.ToInt32(s.Substring(i, 4), 16)); i += 4; }
                }
                else sb.Append(s[i++]);
            }
            i++;
            return sb.ToString();
        }
        private object Num()
        {
            int st = i; bool fl = false;
            if (s[i] == '-') i++;
            while (i < s.Length && char.IsDigit(s[i])) i++;
            if (i < s.Length && s[i] == '.') { fl = true; i++; while (i < s.Length && char.IsDigit(s[i])) i++; }
            if (i < s.Length && (s[i] == 'e' || s[i] == 'E'))
            {
                fl = true; i++;
                if (i < s.Length && (s[i] == '+' || s[i] == '-')) i++;
                while (i < s.Length && char.IsDigit(s[i])) i++;
            }
            string tok = s.Substring(st, i - st);
            if (!fl) { long lv; if (long.TryParse(tok, NumberStyles.Integer, CultureInfo.InvariantCulture, out lv)) return lv; }
            return strtod(tok, IntPtr.Zero);
        }
    }

    public static string Run(string tarGz, string codexDiagJson, string outLogPath)
    {
        var sb = new StringBuilder();
        string arcSha = Sha256File(tarGz);
        var arms = new List<string>();
        foreach (var g in GROUPS) foreach (var c in CELLS) arms.Add(string.Format("R1-{0}-{1:D2}", g, c));
        var wanted = new HashSet<string>(StringComparer.Ordinal) { "run/RELEASE", "run/summary.json" };
        foreach (var a in arms)
        {
            wanted.Add("run/arms/" + a + "/result.json");
            wanted.Add("run/arms/" + a + "/receipt.json");
            wanted.Add("run/arms/" + a + "/trace.csv");
        }

        var blobs = new Dictionary<string, byte[]>(StringComparer.Ordinal);
        byte[] hdr = new byte[512], pad = new byte[512];
        using (var fs = File.OpenRead(tarGz))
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
                if ((tf == '\0' || tf == '0') && wanted.Contains(nm))
                {
                    byte[] data = new byte[sz];
                    ReadFull(gz, data, 0, (int)sz);
                    if (padded > sz) ReadFull(gz, pad, 0, (int)(padded - sz));
                    blobs[nm] = data;
                }
                else
                {
                    byte[] skip = new byte[65536]; long left = padded;
                    while (left > 0) { int g = gz.Read(skip, 0, (int)Math.Min(left, skip.Length)); if (g <= 0) break; left -= g; }
                }
            }
        }

        string release = Encoding.UTF8.GetString(blobs["run/RELEASE"]).Trim();
        var summary = (Dictionary<string, object>)new ExactJsonStrtod(Encoding.UTF8.GetString(blobs["run/summary.json"])).Val();
        var codex = (Dictionary<string, object>)new ExactJsonStrtod(File.ReadAllText(codexDiagJson, Encoding.UTF8)).Val();
        var cxArms = (Dictionary<string, object>)codex["arms"];
        var cxPairs = (Dictionary<string, object>)codex["pairs"];

        sb.AppendLine("SUYOUNG_A_INDEPENDENT_CROSSCHECK (IEEE-754 ucrtbase strtod)");
        sb.AppendLine("archive_sha256=" + arcSha);
        sb.AppendLine("release=" + release);
        sb.AppendLine("summary_sha256=" + Sha256Hex(blobs["run/summary.json"]));
        sb.AppendLine("original_decision=" + summary["decision"]);

        var curvesU = new Dictionary<string, double[]>();
        var curvesP = new Dictionary<string, double[]>();
        var botFirstU = new Dictionary<string, double>();
        long totalSteps = 0;
        double gMaxRes = 0, gMaxDis = 0, gMaxFrac = 0;
        string gResArm = "", gDisArm = "", gFracArm = "";
        int gResStep = 0, gDisStep = 0;
        int armExactCount = 0;

        sb.AppendLine("--- 15 ARMS MOMENTUM RESIDUALS ---");
        foreach (var arm in arms)
        {
            string pfx = "run/arms/" + arm + "/";
            byte[] tRaw = blobs[pfx + "trace.csv"];
            byte[] rRaw = blobs[pfx + "result.json"];
            var native = (Dictionary<string, object>)new ExactJsonStrtod(Encoding.UTF8.GetString(rRaw)).Val();
            var receipt = (Dictionary<string, object>)new ExactJsonStrtod(Encoding.UTF8.GetString(blobs[pfx + "receipt.json"])).Val();
            if ((string)receipt["trace_sha256"] != Sha256Hex(tRaw) || (string)receipt["result_sha256"] != Sha256Hex(rRaw))
                throw new InvalidOperationException("Hash mismatch in " + arm);

            double dt = Convert.ToDouble(native["dt"]);
            var uL = new List<double>(); var pbL = new List<double>(); var ptL = new List<double>();
            double maxRes = 0, maxDis = 0, maxFrac = 0, pOld = 0;
            int wStep = 0;
            using (var sr = new StreamReader(new MemoryStream(tRaw), Encoding.ASCII))
            {
                string[] cols = sr.ReadLine().Split(',');
                int iU = Array.IndexOf(cols, "u"), iFb = Array.IndexOf(cols, "bottom_force"), iFt = Array.IndexOf(cols, "top_force");
                int iPb = Array.IndexOf(cols, "bottom_MPa"), iPt = Array.IndexOf(cols, "top_MPa");
                int iPy = Array.IndexOf(cols, "momentum_y"), iRes = Array.IndexOf(cols, "momentum_residual"), iSide = Array.IndexOf(cols, "side_wall_hits");
                string line; int i = 0;
                while ((line = sr.ReadLine()) != null)
                {
                    if (line.Length == 0) continue;
                    string[] p = line.Split(',');
                    double u = strtod(p[iU], IntPtr.Zero);
                    double fb = strtod(p[iFb], IntPtr.Zero);
                    double ft = strtod(p[iFt], IntPtr.Zero);
                    double pb = strtod(p[iPb], IntPtr.Zero);
                    double pt = strtod(p[iPt], IntPtr.Zero);
                    double py = strtod(p[iPy], IntPtr.Zero);
                    double st = strtod(p[iRes], IntPtr.Zero);
                    double side = strtod(p[iSide], IntPtr.Zero);
                    if (side != 0.0) throw new InvalidOperationException("Side hit in " + arm);
                    if (i > 0)
                    {
                        double res = (py - pOld) - dt * (fb - ft);
                        double sc = Math.Max(1.0, Math.Max(Math.Abs(pOld), Math.Max(Math.Abs(py), Math.Max(Math.Abs(dt * fb), Math.Abs(dt * ft)))));
                        double fr = Math.Abs(res) / (2e-12 * sc);
                        double dis = Math.Abs(res - st);
                        if (Math.Abs(res) > maxRes) { maxRes = Math.Abs(res); wStep = i; }
                        if (dis > maxDis) maxDis = dis;
                        if (fr > maxFrac) maxFrac = fr;
                        if (Math.Abs(res) > gMaxRes) { gMaxRes = Math.Abs(res); gResArm = arm; gResStep = i; }
                        if (dis > gMaxDis) { gMaxDis = dis; gDisArm = arm; gDisStep = i; }
                        if (fr > gMaxFrac) { gMaxFrac = fr; gFracArm = arm; }
                    }
                    pOld = py; uL.Add(u); pbL.Add(pb); ptL.Add(pt); i++;
                }
            }
            totalSteps += uL.Count - 1;
            curvesU[arm] = uL.ToArray(); curvesP[arm] = pbL.ToArray();
            int bIdx = pbL.FindIndex(v => v > THRESHOLD);
            botFirstU[arm] = uL[bIdx];

            var cxA = (Dictionary<string, object>)cxArms[arm];
            double dr = Math.Abs(maxRes - Convert.ToDouble(cxA["max_abs_residual"]));
            double dd = Math.Abs(maxDis - Convert.ToDouble(cxA["max_abs_disagreement_with_stored"]));
            double df = Math.Abs(maxFrac - Convert.ToDouble(cxA["max_fraction_of_tolerance"]));
            if (dr == 0 && dd == 0 && df == 0 && wStep == Convert.ToInt32(cxA["max_residual_step"])) armExactCount++;
            sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                "{0}: steps={1} max_res={2:R} (diff={3:E1}) step={4} max_dis={5:R} (diff={6:E1}) tol_frac={7:R} (diff={8:E1})",
                arm, uL.Count - 1, maxRes, dr, wStep, maxDis, dd, maxFrac, df));
        }
        sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
            "ARMS_BIT_EXACT={0}/15 total_steps={1} global_max_res={2:R} ({3} step {4}) global_max_dis={5:R} ({6} step {7}) global_max_frac={8:R} ({9})",
            armExactCount, totalSteps, gMaxRes, gResArm, gResStep, gMaxDis, gDisArm, gDisStep, gMaxFrac, gFracArm));

        sb.AppendLine("--- 6 PAIR COMPARISONS ---");
        int pairExactCount = 0;
        foreach (var g in GROUPS)
        {
            var cxG = (Dictionary<string, object>)cxPairs[g];
            foreach (var pr in new[] { Tuple.Create(16, 32), Tuple.Create(24, 48) })
            {
                string key = pr.Item1 + "_" + pr.Item2;
                string cArm = string.Format("R1-{0}-{1:D2}", g, pr.Item1);
                string fArm = string.Format("R1-{0}-{1:D2}", g, pr.Item2);
                double[] a = curvesU[cArm], p = curvesP[cArm];
                double[] b = curvesU[fArm], q = curvesP[fArm];
                double end = Math.Min(a[a.Length - 1], b[b.Length - 1]);
                var kset = new SortedSet<double>();
                for (int i = 0; i < a.Length; i++) if (a[i] <= end) kset.Add(a[i]);
                for (int i = 0; i < b.Length; i++) if (b[i] <= end) kset.Add(b[i]);
                double[] knots = kset.ToArray();

                double denom = 0;
                double[] fv = new double[knots.Length];
                for (int i = 0; i < knots.Length; i++) { fv[i] = Interp(knots[i], b, q); denom = Math.Max(denom, Math.Abs(fv[i])); }

                double uDet = Math.Max(botFirstU[cArm], botFirstU[fArm]);
                double befMax = 0, aftMax = 0, allMax = 0, allSigned = 0, allFirstU = 0;
                int befN = 0, aftN = 0, tieCount = 0;
                for (int i = 0; i < knots.Length; i++)
                {
                    double d = Interp(knots[i], a, p) - fv[i];
                    double ad = Math.Abs(d);
                    if (ad > allMax) { allMax = ad; allSigned = d; allFirstU = knots[i]; tieCount = 1; }
                    else if (ad == allMax) tieCount++;
                    if (knots[i] < uDet) { befN++; if (ad > befMax) befMax = ad; }
                    else { aftN++; if (ad > aftMax) aftMax = ad; }
                }
                double befPct = 100.0 * (befMax / denom);
                double aftPct = 100.0 * (aftMax / denom);
                double detOverD = uDet / D;
                double maxOverD = allFirstU / D;

                var cxP = (Dictionary<string, object>)cxG[key];
                double cxBefPct = Convert.ToDouble(((Dictionary<string, object>)cxP["before"])["percent"]);
                double cxAftPct = Convert.ToDouble(((Dictionary<string, object>)cxP["after"])["percent"]);
                double cxDetU = Convert.ToDouble(cxP["common_detection_u"]);
                double cxMaxU = Convert.ToDouble(((Dictionary<string, object>)cxP["overall"])["first_u"]);
                double cxMaxMPa = Convert.ToDouble(((Dictionary<string, object>)cxP["overall"])["max_abs_MPa"]);
                double cxDenom = Convert.ToDouble(cxP["fine_peak_MPa"]);

                bool bitExact = (befPct == cxBefPct && aftPct == cxAftPct && uDet == cxDetU && allFirstU == cxMaxU && allMax == cxMaxMPa && denom == cxDenom);
                if (bitExact) pairExactCount++;

                sb.AppendLine(string.Format(CultureInfo.InvariantCulture,
                    "{0} {1}: bit_exact={2} n={3} (bef={4},aft={5}) ties={6} | befPct={7:R} (d={8:E1}) | aftPct={9:R} (d={10:E1}) | det/D={11:R} (d={12:E1}) | max/D={13:R} (d={14:E1}) | maxMPa={15:R} signed={16:R} denom={17:R}",
                    g, key, bitExact, knots.Length, befN, aftN, tieCount,
                    befPct, befPct - cxBefPct, aftPct, aftPct - cxAftPct,
                    detOverD, detOverD - (cxDetU / D), maxOverD, maxOverD - (cxMaxU / D),
                    allMax, allSigned, denom));
            }
        }
        sb.AppendLine("PAIRS_BIT_EXACT=" + pairExactCount + "/6");

        File.WriteAllText(outLogPath, sb.ToString(), new UTF8Encoding(false));
        return sb.ToString();
    }
}
