using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Threading.Tasks;
using System.Web.Script.Serialization;

// Independent blind computation for Mixer L050 directly from raw/mixer/geometry.zip
// PLUS full 101-frame cross-check against native text dumps in b2_full_result.tar.gz!
// NEVER reads compare_last/.
public static class BlindMixerGeom
{
    [DllImport("ucrtbase.dll", CallingConvention = CallingConvention.Cdecl, CharSet = CharSet.Ansi)]
    private static extern double strtod(string s, IntPtr endptr);

    private const int STEP_STRIDE = 32976;
    private const int SIGFIG_FLOOR = 6;
    private const int SIGFIG_MAX_TEST = 12;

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

    private static double[] ReadNpyFloat64(byte[] raw, out int rows, out int cols)
    {
        // NumPy .npy format v1.0 / v2.0
        if (raw.Length < 10 || raw[0] != 0x93 || raw[1] != (byte)'N' || raw[2] != (byte)'U' ||
            raw[3] != (byte)'M' || raw[4] != (byte)'P' || raw[5] != (byte)'Y')
            throw new InvalidOperationException("Invalid NPY magic");
        byte major = raw[6];
        int hdrLen, dataOff;
        if (major == 1)
        {
            hdrLen = BitConverter.ToUInt16(raw, 8);
            dataOff = 10 + hdrLen;
        }
        else if (major == 2)
        {
            hdrLen = BitConverter.ToInt32(raw, 8);
            dataOff = 12 + hdrLen;
        }
        else throw new InvalidOperationException("Unsupported NPY version " + major);

        string hdr = Encoding.ASCII.GetString(raw, dataOff - hdrLen, hdrLen);
        if (!hdr.Contains("'<f8'") && !hdr.Contains("\"<f8\""))
            throw new InvalidOperationException("Expected <f8 dtype, got: " + hdr);
        var m = System.Text.RegularExpressions.Regex.Match(hdr, @"'shape'\s*:\s*\(\s*(\d+)\s*,\s*(\d+)\s*,?\s*\)");
        if (!m.Success) throw new InvalidOperationException("Cannot parse shape: " + hdr);
        rows = int.Parse(m.Groups[1].Value, CultureInfo.InvariantCulture);
        cols = int.Parse(m.Groups[2].Value, CultureInfo.InvariantCulture);
        int expectedBytes = rows * cols * 8;
        if (raw.Length - dataOff != expectedBytes)
            throw new InvalidOperationException("Unexpected NPY payload size");

        double[] arr = new double[rows * cols];
        Buffer.BlockCopy(raw, dataOff, arr, 0, expectedBytes);
        return arr;
    }

    private static int SigfigsEffective(double[] arr)
    {
        for (int S = SIGFIG_FLOOR; S <= SIGFIG_MAX_TEST; S++)
        {
            bool ok = true;
            for (int i = 0; i < arr.Length; i++)
            {
                double v = Math.Abs(arr[i]);
                if (v <= 0.0 || double.IsNaN(v) || double.IsInfinity(v)) continue;
                double e = Math.Floor(Math.Log10(v) + 1e-12);
                double sc = v * Math.Pow(10.0, S - 1 - e);
                if (Math.Abs(sc - Math.Round(sc)) > 1e-3) { ok = false; break; }
            }
            if (ok) return S;
        }
        return SIGFIG_MAX_TEST + 1;
    }

    private static double HalfWidth(double val, int S)
    {
        double v = Math.Abs(val);
        if (v <= 0.0) return 0.0;
        return 0.5 * Math.Pow(10.0, Math.Floor(Math.Log10(v) + 1e-12) - S + 1);
    }

    private static long PackCell(int cx, int cy, int cz)
    {
        long bx = (uint)(cx + 524288);
        long by = (uint)(cy + 524288);
        long bz = (uint)(cz + 524288);
        return (bx << 42) | (by << 21) | bz;
    }

    private sealed class Dsu
    {
        private readonly int[] p, sz;
        public Dsu(int n) { p = new int[n]; sz = new int[n]; for (int i = 0; i < n; i++) { p[i] = i; sz[i] = 1; } }
        public int Find(int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
        public void Union(int a, int b) { int ra = Find(a), rb = Find(b); if (ra == rb) return; if (sz[ra] < sz[rb]) { int t = ra; ra = rb; rb = t; } p[rb] = ra; sz[ra] += sz[rb]; }
        public int CountGe2() { int c = 0; for (int i = 0; i < p.Length; i++) if (p[i] == i && sz[i] >= 2) c += sz[i]; return c; }
    }

    private sealed class FrameMetrics
    {
        public int Ordinal, Step, NSe, NAmP, NAmS, SigXyz, SigR;
        public int ClNumReg, ClNumLo, ClNumHi;
        public int AtNumReg, AtNumLo, AtNumHi;
        public int DsuDiff;
        public double ClReg, ClLo, ClHi, AtReg, AtLo, AtHi;
    }

    private static FrameMetrics EvalFrame(int ord, double[] xyz, int[] types, double[] radii, double[] hr, double hrMax, int sR)
    {
        int n = types.Length;
        int sXyz = SigfigsEffective(xyz);
        double[] hx = new double[n], hy = new double[n], hz = new double[n];
        double hMax = 0.0;
        var seIdxL = new List<int>(99200);
        var amIdxL = new List<int>(900);
        int nAmP = 0, nAmS = 0;
        double rSeMax = 0.0;

        for (int i = 0; i < n; i++)
        {
            double vx = HalfWidth(xyz[3 * i], sXyz);
            double vy = HalfWidth(xyz[3 * i + 1], sXyz);
            double vz = HalfWidth(xyz[3 * i + 2], sXyz);
            hx[i] = vx; hy[i] = vy; hz[i] = vz;
            if (vx > hMax) hMax = vx; if (vy > hMax) hMax = vy; if (vz > hMax) hMax = vz;
            if (types[i] == 3) { seIdxL.Add(i); if (radii[i] > rSeMax) rSeMax = radii[i]; }
            else if (types[i] == 1) { amIdxL.Add(i); nAmP++; }
            else if (types[i] == 2) { amIdxL.Add(i); nAmS++; }
            else throw new InvalidOperationException("Bad type " + types[i]);
        }

        int nSe = seIdxL.Count, nAm = amIdxL.Count;
        int[] seIdx = seIdxL.ToArray(), amIdx = amIdxL.ToArray();
        double[] sx = new double[nSe], sy = new double[nSe], sz = new double[nSe], sr = new double[nSe];
        double[] shx = new double[nSe], shy = new double[nSe], shz = new double[nSe], shr = new double[nSe];
        for (int k = 0; k < nSe; k++)
        {
            int idx = seIdx[k];
            sx[k] = xyz[3 * idx]; sy[k] = xyz[3 * idx + 1]; sz[k] = xyz[3 * idx + 2]; sr[k] = radii[idx];
            shx[k] = hx[idx]; shy[k] = hy[idx]; shz[k] = hz[idx]; shr[k] = hr[idx];
        }

        double pad = (2.0 * hrMax + 2.0 * Math.Sqrt(3.0) * hMax) * (1.0 + 1e-9) + 1e-15;
        double cutSe = 2.0 * rSeMax + pad;
        double cutSeSq = cutSe * cutSe;
        double invCell = 1.0 / cutSe;

        var head = new Dictionary<long, int>(nSe);
        int[] next = new int[nSe];
        int[] cxs = new int[nSe], cys = new int[nSe], czs = new int[nSe];
        for (int i = 0; i < nSe; i++)
        {
            int cx = (int)Math.Floor(sx[i] * invCell);
            int cy = (int)Math.Floor(sy[i] * invCell);
            int cz = (int)Math.Floor(sz[i] * invCell);
            cxs[i] = cx; cys[i] = cy; czs[i] = cz;
            long key = PackCell(cx, cy, cz);
            int prev; next[i] = head.TryGetValue(key, out prev) ? prev : -1;
            head[key] = i;
        }

        bool[] degReg = new bool[nSe], degLo = new bool[nSe], degHi = new bool[nSe];
        var dsu = new Dsu(nSe);

        for (int i = 0; i < nSe; i++)
        {
            double xi = sx[i], yi = sy[i], zi = sz[i], ri = sr[i];
            double hxi = shx[i], hyi = shy[i], hzi = shz[i], hri = shr[i];
            int cx0 = cxs[i], cy0 = cys[i], cz0 = czs[i];
            for (int dx = -1; dx <= 1; dx++)
            for (int dy = -1; dy <= 1; dy++)
            for (int dz = -1; dz <= 1; dz++)
            {
                int j;
                if (!head.TryGetValue(PackCell(cx0 + dx, cy0 + dy, cz0 + dz), out j)) continue;
                while (j >= 0)
                {
                    if (j > i)
                    {
                        double ux = sx[j] - xi, uy = sy[j] - yi, uz = sz[j] - zi;
                        double rsq = ux * ux + uy * uy + uz * uz;
                        if (rsq <= cutSeSq)
                        {
                            double rs = ri + sr[j];
                            bool reg = rsq < rs * rs;
                            double d = Math.Sqrt(rsq);
                            double wx = hxi + shx[j], wy = hyi + shy[j], wz = hzi + shz[j];
                            double wnsq = wx * wx + wy * wy + wz * wz;
                            double upper = d > 0.0 ? d + (Math.Abs(ux) * wx + Math.Abs(uy) * wy + Math.Abs(uz) * wz) / d + wnsq / (2.0 * d) : Math.Sqrt(wnsq);
                            double lower = d > 0.0 ? d - (Math.Abs(ux) * wx + Math.Abs(uy) * wy + Math.Abs(uz) * wz) / d : 0.0;
                            double rr = hri + shr[j];
                            if (reg) { degReg[i] = true; degReg[j] = true; dsu.Union(i, j); }
                            if (reg && upper < rs - rr) { degLo[i] = true; degLo[j] = true; }
                            if (reg || lower < rs + rr) { degHi[i] = true; degHi[j] = true; }
                        }
                    }
                    j = next[j];
                }
            }
        }

        bool[] attReg = new bool[nSe], attLo = new bool[nSe], attHi = new bool[nSe];
        for (int a = 0; a < nAm; a++)
        {
            int idx = amIdx[a];
            double ax0 = xyz[3 * idx], ay0 = xyz[3 * idx + 1], az0 = xyz[3 * idx + 2], ar0 = radii[idx];
            double ahx = hx[idx], ahy = hy[idx], ahz = hz[idx], ahr = hr[idx];
            double cut = ar0 + rSeMax + pad;
            double cutSq = cut * cut;
            int minCx = (int)Math.Floor((ax0 - cut) * invCell), maxCx = (int)Math.Floor((ax0 + cut) * invCell);
            int minCy = (int)Math.Floor((ay0 - cut) * invCell), maxCy = (int)Math.Floor((ay0 + cut) * invCell);
            int minCz = (int)Math.Floor((az0 - cut) * invCell), maxCz = (int)Math.Floor((az0 + cut) * invCell);
            for (int cx = minCx; cx <= maxCx; cx++)
            for (int cy = minCy; cy <= maxCy; cy++)
            for (int cz = minCz; cz <= maxCz; cz++)
            {
                int j;
                if (!head.TryGetValue(PackCell(cx, cy, cz), out j)) continue;
                while (j >= 0)
                {
                    double ux = sx[j] - ax0, uy = sy[j] - ay0, uz = sz[j] - az0;
                    double rsq = ux * ux + uy * uy + uz * uz;
                    if (rsq <= cutSq)
                    {
                        double rs = ar0 + sr[j];
                        bool reg = rsq < rs * rs;
                        double d = Math.Sqrt(rsq);
                        double wx = ahx + shx[j], wy = ahy + shy[j], wz = ahz + shz[j];
                        double wnsq = wx * wx + wy * wy + wz * wz;
                        double upper = d > 0.0 ? d + (Math.Abs(ux) * wx + Math.Abs(uy) * wy + Math.Abs(uz) * wz) / d + wnsq / (2.0 * d) : Math.Sqrt(wnsq);
                        double lower = d > 0.0 ? d - (Math.Abs(ux) * wx + Math.Abs(uy) * wy + Math.Abs(uz) * wz) / d : 0.0;
                        double rr = ahr + shr[j];
                        if (reg) attReg[j] = true;
                        if (reg && upper < rs - rr) attLo[j] = true;
                        if (reg || lower < rs + rr) attHi[j] = true;
                    }
                    j = next[j];
                }
            }
        }

        int cReg = 0, cLo = 0, cHi = 0, aReg = 0, aLo = 0, aHi = 0;
        for (int i = 0; i < nSe; i++)
        {
            if (degReg[i]) cReg++; if (degLo[i]) cLo++; if (degHi[i]) cHi++;
            if (attReg[i]) aReg++; if (attLo[i]) aLo++; if (attHi[i]) aHi++;
        }
        return new FrameMetrics
        {
            Ordinal = ord, Step = ord * STEP_STRIDE, NSe = nSe, NAmP = nAmP, NAmS = nAmS, SigXyz = sXyz, SigR = sR,
            ClNumReg = cReg, ClNumLo = cLo, ClNumHi = cHi,
            AtNumReg = aReg, AtNumLo = aLo, AtNumHi = aHi,
            DsuDiff = dsu.CountGe2() - cReg,
            ClReg = (double)cReg / nSe, ClLo = (double)cLo / nSe, ClHi = (double)cHi / nSe,
            AtReg = (double)aReg / nSe, AtLo = (double)aLo / nSe, AtHi = (double)aHi / nSe
        };
    }

    private static int ReadFull(Stream s, byte[] buf, int off, int cnt)
    {
        int t = 0; while (t < cnt) { int n = s.Read(buf, off + t, cnt - t); if (n <= 0) break; t += n; } return t;
    }

    private static string CStr(byte[] b, int o, int l)
    {
        int e = o; while (e < o + l && b[e] != 0) e++; return Encoding.UTF8.GetString(b, o, e - o);
    }

    private static bool VerifyDumpMatchesArrays(byte[] dumpRaw, int expectedStep, long[] expIds, int[] expTypes, double[] expR, double[] expXyz, out double maxAbsDiff)
    {
        maxAbsDiff = 0.0;
        int n = expIds.Length;
        using (var sr = new StreamReader(new MemoryStream(dumpRaw), Encoding.UTF8))
        {
            if (sr.ReadLine() != "ITEM: TIMESTEP") return false;
            if (int.Parse(sr.ReadLine().Trim(), CultureInfo.InvariantCulture) != expectedStep) return false;
            if (sr.ReadLine() != "ITEM: NUMBER OF ATOMS") return false;
            if (int.Parse(sr.ReadLine().Trim(), CultureInfo.InvariantCulture) != n) return false;
            sr.ReadLine(); sr.ReadLine(); sr.ReadLine(); sr.ReadLine();
            string ah = sr.ReadLine();
            string[] cols = ah.Split((char[])null, StringSplitOptions.RemoveEmptyEntries).Skip(2).ToArray();
            int iId = Array.IndexOf(cols, "id"), iT = Array.IndexOf(cols, "type"), iX = Array.IndexOf(cols, "x");
            int iY = Array.IndexOf(cols, "y"), iZ = Array.IndexOf(cols, "z"), iR = Array.IndexOf(cols, "radius");

            int seen = 0;
            string ln;
            while ((ln = sr.ReadLine()) != null)
            {
                if (string.IsNullOrWhiteSpace(ln)) continue;
                string[] tok = ln.Split((char[])null, StringSplitOptions.RemoveEmptyEntries);
                long id = long.Parse(tok[iId], CultureInfo.InvariantCulture);
                int idx = (int)(id - 1);
                if (idx < 0 || idx >= n || expIds[idx] != id) return false;
                int tp = int.Parse(tok[iT], CultureInfo.InvariantCulture);
                if (tp != expTypes[idx]) return false;
                double x = strtod(tok[iX], IntPtr.Zero);
                double y = strtod(tok[iY], IntPtr.Zero);
                double z = strtod(tok[iZ], IntPtr.Zero);
                double r = strtod(tok[iR], IntPtr.Zero);
                double d = Math.Max(Math.Max(Math.Abs(x - expXyz[3 * idx]), Math.Abs(y - expXyz[3 * idx + 1])),
                                    Math.Max(Math.Abs(z - expXyz[3 * idx + 2]), Math.Abs(r - expR[idx])));
                if (d > maxAbsDiff) maxAbsDiff = d;
                seen++;
            }
            return seen == n && maxAbsDiff == 0.0;
        }
    }

    public static string Run(string geomZipPath, string fullTarGzPath, string outJsonPath, string outTxtPath)
    {
        var jss = new JavaScriptSerializer { MaxJsonLength = int.MaxValue };
        var sb = new StringBuilder();
        var xyzByOrd = new Dictionary<int, double[]>();
        var xyzShaByOrd = new Dictionary<int, string>();
        byte[] idTypeRBytes = null, manifestBytes = null, ex134Bytes = null;

        using (var z = ZipFile.OpenRead(geomZipPath))
        {
            foreach (var e in z.Entries)
            {
                using (var ms = new MemoryStream())
                using (var es = e.Open())
                {
                    es.CopyTo(ms);
                    byte[] raw = ms.ToArray();
                    if (e.FullName == "mixer/geometry/id_type_radius.npy") idTypeRBytes = raw;
                    else if (e.FullName == "mixer/geometry/frame_manifest.json") manifestBytes = raw;
                    else if (e.FullName == "mixer/native_example/mix_4418784.liggghts") ex134Bytes = raw;
                    else if (e.FullName.StartsWith("mixer/geometry/xyz_") && e.FullName.EndsWith(".npy"))
                    {
                        int ord = int.Parse(e.FullName.Substring("mixer/geometry/xyz_".Length, 3), CultureInfo.InvariantCulture);
                        int r0, c0;
                        xyzByOrd[ord] = ReadNpyFloat64(raw, out r0, out c0);
                        if (r0 != 100000 || c0 != 3) throw new InvalidOperationException("Unexpected shape for xyz_" + ord);
                        xyzShaByOrd[ord] = Sha256Hex(raw);
                    }
                }
            }
        }

        int nRows, nCols;
        double[] itr = ReadNpyFloat64(idTypeRBytes, out nRows, out nCols);
        if (nRows != 100000 || nCols != 3) throw new InvalidOperationException("Unexpected id_type_radius shape");
        long[] ids = new long[nRows];
        int[] types = new int[nRows];
        double[] radii = new double[nRows];
        for (int i = 0; i < nRows; i++)
        {
            ids[i] = (long)itr[3 * i];
            types[i] = (int)itr[3 * i + 1];
            radii[i] = itr[3 * i + 2];
            if (ids[i] != i + 1) throw new InvalidOperationException("Non-contiguous ID in id_type_radius.npy");
        }

        int sR = SigfigsEffective(radii);
        double[] hr = new double[nRows];
        double hrMax = 0.0;
        for (int i = 0; i < nRows; i++) { hr[i] = HalfWidth(radii[i], sR); if (hr[i] > hrMax) hrMax = hr[i]; }

        // Check manifest hashes inside geometry.zip
        var manifestList = (object[])jss.DeserializeObject(Encoding.UTF8.GetString(manifestBytes));
        int manOk = 0, manBad = 0;
        var expectedNativeSha = new Dictionary<int, string>();
        foreach (Dictionary<string, object> rec in manifestList)
        {
            int ord = Convert.ToInt32(rec["ordinal"], CultureInfo.InvariantCulture);
            string expXyzSha = (string)rec["xyz_sha256"];
            expectedNativeSha[ord] = (string)rec["native_sha256"];
            if (xyzShaByOrd.ContainsKey(ord) && xyzShaByOrd[ord] == expXyzSha) manOk++; else manBad++;
        }

        // Verify bundled frame 134 native example against NPY bit-for-bit
        double ex134MaxDiff;
        bool ex134Ok = VerifyDumpMatchesArrays(ex134Bytes, 134 * STEP_STRIDE, ids, types, radii, xyzByOrd[134], out ex134MaxDiff);
        bool ex134ShaOk = (Sha256Hex(ex134Bytes) == expectedNativeSha[134]);

        // Evaluate all 100 observation frames (134..233) in parallel directly from geometry.zip
        var results = new FrameMetrics[100];
        Parallel.For(0, 100, new ParallelOptions { MaxDegreeOfParallelism = 4 }, idx =>
        {
            int ord = 134 + idx;
            results[idx] = EvalFrame(ord, xyzByOrd[ord], types, radii, hr, hrMax, sR);
        });

        // Cross-check ALL 101 NPY frames against full native b2_full_result.tar.gz!
        int fullNativeMatched = 0, fullNativeFailed = 0, fullNativeHashMatched = 0;
        double fullNativeMaxAbsDiff = 0.0;
        if (!string.IsNullOrEmpty(fullTarGzPath) && File.Exists(fullTarGzPath))
        {
            var wantedOrds = new HashSet<int>(xyzByOrd.Keys);
            byte[] hdr = new byte[512], pad = new byte[512];
            object lck = new object();
            var tasks = new List<Task>();
            using (var fs = new FileStream(fullTarGzPath, FileMode.Open, FileAccess.Read, FileShare.Read, 1 << 20))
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
                    long padded = ((sz + 511) / 512) * 512;
                    long rem = padded - sz;
                    if ((tf == '\0' || tf == '0') && nm.StartsWith("MIXER_B2_L050/post/mix_") && nm.EndsWith(".liggghts"))
                    {
                        string numS = nm.Substring("MIXER_B2_L050/post/mix_".Length, nm.Length - "MIXER_B2_L050/post/mix_".Length - ".liggghts".Length);
                        int step = int.Parse(numS, CultureInfo.InvariantCulture);
                        int ord = step / STEP_STRIDE;
                        if (step % STEP_STRIDE == 0 && wantedOrds.Contains(ord))
                        {
                            byte[] raw = new byte[sz];
                            ReadFull(gz, raw, 0, (int)sz);
                            if (rem > 0) ReadFull(gz, pad, 0, (int)rem);
                            if (tasks.Count >= 4) { Task.WaitAny(tasks.ToArray()); tasks.RemoveAll(t => t.IsCompleted); }
                            int capOrd = ord; int capStep = step; byte[] capRaw = raw;
                            tasks.Add(Task.Run(() =>
                            {
                                bool hOk = (Sha256Hex(capRaw) == expectedNativeSha[capOrd]);
                                double md;
                                bool vOk = VerifyDumpMatchesArrays(capRaw, capStep, ids, types, radii, xyzByOrd[capOrd], out md);
                                lock (lck)
                                {
                                    if (hOk) fullNativeHashMatched++;
                                    if (vOk) fullNativeMatched++; else fullNativeFailed++;
                                    if (md > fullNativeMaxAbsDiff) fullNativeMaxAbsDiff = md;
                                }
                            }));
                            continue;
                        }
                    }
                    byte[] skip = new byte[65536]; long left = padded;
                    while (left > 0) { int g = gz.Read(skip, 0, (int)Math.Min(left, skip.Length)); if (g <= 0) break; left -= g; }
                }
            }
            Task.WaitAll(tasks.ToArray());
        }

        double mClReg = results.Average(r => r.ClReg);
        double mClLo = results.Average(r => r.ClLo);
        double mClHi = results.Average(r => r.ClHi);
        double mAtReg = results.Average(r => r.AtReg);
        double mAtLo = results.Average(r => r.AtLo);
        double mAtHi = results.Average(r => r.AtHi);
        long sumClNum = results.Sum(r => (long)r.ClNumReg);
        long sumAtNum = results.Sum(r => (long)r.AtNumReg);
        int dsuBad = results.Count(r => r.DsuDiff != 0);

        sb.AppendLine("MIXER_L050_BLIND_GEOMETRY_ZIP_TABLE (no compare_last)");
        sb.AppendLine("manifest_npy_hashes: ok=" + manOk + " bad=" + manBad);
        sb.AppendLine("bundled_example_134: sha_ok=" + ex134ShaOk + " bit_exact_vs_npy=" + ex134Ok + " max_diff=" + ex134MaxDiff.ToString("E3", CultureInfo.InvariantCulture));
        sb.AppendLine("full_native_tar_101_frames: hash_ok=" + fullNativeHashMatched + "/101 bit_exact_vs_npy=" + fullNativeMatched + "/101 failed=" + fullNativeFailed + " max_diff=" + fullNativeMaxAbsDiff.ToString("E3", CultureInfo.InvariantCulture));
        sb.AppendLine("atoms_per_frame: AM_P=" + results[0].NAmP + " AM_S=" + results[0].NAmS + " SE=" + results[0].NSe + " dsu_diff_frames=" + dsuBad);
        sb.AppendLine("sigfigs_xyz_unique=" + string.Join(",", results.Select(r => r.SigXyz).Distinct()) + " sigfigs_r=" + sR);
        sb.AppendLine(string.Format(CultureInfo.InvariantCulture, "100_FRAME_NUMERATOR_SUMS: se_clusters={0} / {1} | se_attached={2} / {1}", sumClNum, 100L * results[0].NSe, sumAtNum));
        sb.AppendLine(string.Format(CultureInfo.InvariantCulture, "MEAN se_frac_in_clusters   = {0:R} ({1:F4}%)", mClReg, mClReg * 100.0));
        sb.AppendLine(string.Format(CultureInfo.InvariantCulture, "MEAN se_attached_any_frac  = {0:R} ({1:F4}%)", mAtReg, mAtReg * 100.0));
        sb.AppendLine(string.Format(CultureInfo.InvariantCulture, "MEAN lo..hi se_clusters    = [{0:R}, {1:R}] ({2:F4}%–{3:F4}%)", mClLo, mClHi, mClLo * 100.0, mClHi * 100.0));
        sb.AppendLine(string.Format(CultureInfo.InvariantCulture, "MEAN lo..hi se_attached    = [{0:R}, {1:R}] ({2:F4}%–{3:F4}%)", mAtLo, mAtHi, mAtLo * 100.0, mAtHi * 100.0));

        var frameList = results.Select(r => new Dictionary<string, object>
        {
            { "ordinal", r.Ordinal }, { "step", r.Step }, { "n_se", r.NSe },
            { "cl_num", r.ClNumReg }, { "at_num", r.AtNumReg },
            { "se_frac_in_clusters", r.ClReg }, { "se_attached_any_frac", r.AtReg },
            { "lo_cl", r.ClLo }, { "hi_cl", r.ClHi }, { "lo_at", r.AtLo }, { "hi_at", r.AtHi }
        }).ToList();

        var outObj = new Dictionary<string, object>
        {
            { "manifest_npy_ok", manOk }, { "manifest_npy_bad", manBad },
            { "example_134_sha_ok", ex134ShaOk }, { "example_134_bit_exact", ex134Ok },
            { "full_native_101_hash_ok", fullNativeHashMatched }, { "full_native_101_bit_exact", fullNativeMatched },
            { "full_native_101_max_diff", fullNativeMaxAbsDiff },
            { "n_se", results[0].NSe }, { "n_am_p", results[0].NAmP }, { "n_am_s", results[0].NAmS },
            { "mean_se_frac_in_clusters", mClReg }, { "mean_se_attached_any_frac", mAtReg },
            { "mean_lo_cl", mClLo }, { "mean_hi_cl", mClHi }, { "mean_lo_at", mAtLo }, { "mean_hi_at", mAtHi },
            { "frames", frameList }
        };
        File.WriteAllText(outJsonPath, jss.Serialize(outObj), new UTF8Encoding(false));
        File.WriteAllText(outTxtPath, sb.ToString(), new UTF8Encoding(false));
        return sb.ToString();
    }
}
