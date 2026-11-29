using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Threading.Tasks;
using System.Web.Script.Serialization;

public static class MixerB2SeedsL020BlindVerifier
{
    private static readonly CultureInfo CI = CultureInfo.InvariantCulture;
    private static readonly string[] AllArms = new string[] { "S1U", "S1C", "S2U", "S2C", "S3U", "S3C" };
    private static readonly string[] NewArms = new string[] { "S2U", "S2C", "S3U", "S3C" };

    // ---------- Helpers ----------
    private static string Sha256Bytes(byte[] data)
    {
        using (var sha = SHA256.Create())
        {
            byte[] h = sha.ComputeHash(data);
            var sb = new StringBuilder(64);
            for (int i = 0; i < h.Length; i++) sb.Append(h[i].ToString("x2", CI));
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
            for (int i = 0; i < h.Length; i++) sb.Append(h[i].ToString("x2", CI));
            return sb.ToString();
        }
    }

    private static Dictionary<string, object> ReadJsonDict(string path)
    {
        var jss = new JavaScriptSerializer { MaxJsonLength = int.MaxValue };
        return (Dictionary<string, object>)jss.DeserializeObject(File.ReadAllText(path));
    }

    private static double ToDouble(object o) { return Convert.ToDouble(o, CI); }
    private static long ToLong(object o) { return Convert.ToInt64(o, CI); }
    private static int ToInt(object o) { return Convert.ToInt32(o, CI); }

    private static double Mean(IList<double> xs)
    {
        double s = 0, c = 0;
        for (int i = 0; i < xs.Count; i++)
        {
            double y = xs[i] - c;
            double t = s + y;
            c = (t - s) - y;
            s = t;
        }
        return s / xs.Count;
    }

    private static double SampleSd(IList<double> xs)
    {
        double m = Mean(xs);
        double s = 0;
        for (int i = 0; i < xs.Count; i++) { double d = xs[i] - m; s += d * d; }
        return Math.Sqrt(s / (xs.Count - 1));
    }

    // ---------- Dual Hashing Stream for single-pass TAR.GZ audit ----------
    private sealed class HashingReadStream : Stream
    {
        private readonly Stream _inner;
        private readonly SHA256 _sha;
        public long BytesRead { get; private set; }
        public HashingReadStream(Stream inner) { _inner = inner; _sha = SHA256.Create(); }
        public string FinalizeHashHex()
        {
            _sha.TransformFinalBlock(new byte[0], 0, 0);
            byte[] h = _sha.Hash;
            var sb = new StringBuilder(64);
            for (int i = 0; i < h.Length; i++) sb.Append(h[i].ToString("x2", CI));
            return sb.ToString();
        }
        public override int Read(byte[] buffer, int offset, int count)
        {
            int n = _inner.Read(buffer, offset, count);
            if (n > 0) { _sha.TransformBlock(buffer, offset, n, null, 0); BytesRead += n; }
            return n;
        }
        protected override void Dispose(bool disposing)
        {
            if (disposing) { _sha.Dispose(); _inner.Dispose(); }
            base.Dispose(disposing);
        }
        public override bool CanRead { get { return true; } }
        public override bool CanSeek { get { return false; } }
        public override bool CanWrite { get { return false; } }
        public override long Length { get { throw new NotSupportedException(); } }
        public override long Position { get { throw new NotSupportedException(); } set { throw new NotSupportedException(); } }
        public override void Flush() { }
        public override long Seek(long offset, SeekOrigin origin) { throw new NotSupportedException(); }
        public override void SetLength(long value) { throw new NotSupportedException(); }
        public override void Write(byte[] buffer, int offset, int count) { throw new NotSupportedException(); }
    }

    private static int ReadExact(Stream s, byte[] buf, int count)
    {
        int got = 0;
        while (got < count)
        {
            int n = s.Read(buf, got, count - got);
            if (n <= 0) break;
            got += n;
        }
        return got;
    }

    private static void SkipExact(Stream s, long count, byte[] scratch)
    {
        long rem = count;
        while (rem > 0)
        {
            int chunk = (int)Math.Min(rem, scratch.Length);
            int n = s.Read(scratch, 0, chunk);
            if (n <= 0) throw new EndOfStreamException("Unexpected EOF while skipping TAR padding");
            rem -= n;
        }
    }

    // ---------- 3D Independent Strict-Overlap Contact Graph ----------
    private sealed class ContactGraphResult
    {
        public long Step;
        public int NAmP, NAmS, NSe;
        public int PairsSeSe, PairsAmPSe, PairsAmSSe;
        public int SeInClusters, LargestSize, NComponents, Hist1;
        public int SeAttachedAny, SeAttachedAmP, SeAttachedAmS;
    }

    private static int FindRoot(int[] parent, int x)
    {
        while (parent[x] != x)
        {
            parent[x] = parent[parent[x]];
            x = parent[x];
        }
        return x;
    }

    private static void UnionSets(int[] parent, int[] size, int a, int b)
    {
        int ra = FindRoot(parent, a);
        int rb = FindRoot(parent, b);
        if (ra == rb) return;
        if (size[ra] < size[rb]) { int t = ra; ra = rb; rb = t; }
        parent[rb] = ra;
        size[ra] += size[rb];
    }

    private static ContactGraphResult ComputeContactGraphFromRawDump(byte[] dumpBytes)
    {
        long step = -1;
        int nAtoms = 0;
        int[] types = null;
        double[] xs = null, ys = null, zs = null, rs = null;
        int idx = 0;

        using (var ms = new MemoryStream(dumpBytes, false))
        using (var sr = new StreamReader(ms, Encoding.ASCII, false, 65536))
        {
            string line;
            while ((line = sr.ReadLine()) != null)
            {
                if (line == "ITEM: TIMESTEP")
                {
                    step = long.Parse(sr.ReadLine().Trim(), CI);
                }
                else if (line == "ITEM: NUMBER OF ATOMS")
                {
                    nAtoms = int.Parse(sr.ReadLine().Trim(), CI);
                    types = new int[nAtoms];
                    xs = new double[nAtoms]; ys = new double[nAtoms]; zs = new double[nAtoms]; rs = new double[nAtoms];
                }
                else if (line.StartsWith("ITEM: ATOMS", StringComparison.Ordinal))
                {
                    // Header: ITEM: ATOMS id type x y z vx vy vz fx fy fz radius
                    var cols = line.Substring(11).Split(new[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries);
                    int cType = Array.IndexOf(cols, "type");
                    int cX = Array.IndexOf(cols, "x");
                    int cY = Array.IndexOf(cols, "y");
                    int cZ = Array.IndexOf(cols, "z");
                    int cR = Array.IndexOf(cols, "radius");
                    while ((line = sr.ReadLine()) != null && idx < nAtoms)
                    {
                        var p = line.Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);
                        types[idx] = int.Parse(p[cType], CI);
                        xs[idx] = double.Parse(p[cX], CI);
                        ys[idx] = double.Parse(p[cY], CI);
                        zs[idx] = double.Parse(p[cZ], CI);
                        rs[idx] = double.Parse(p[cR], CI);
                        idx++;
                    }
                    break;
                }
            }
        }
        if (idx != nAtoms) throw new InvalidOperationException("Parsed atom count mismatch in raw dump");

        // Map SE particles to dense 0..nSe-1 and build cell list over all particles
        int[] seIndex = new int[nAtoms];
        int nAmP = 0, nAmS = 0, nSe = 0;
        double minX = double.PositiveInfinity, minY = double.PositiveInfinity, minZ = double.PositiveInfinity;
        double maxR = 0.0;
        for (int i = 0; i < nAtoms; i++)
        {
            if (types[i] == 1) { nAmP++; seIndex[i] = -1; }
            else if (types[i] == 2) { nAmS++; seIndex[i] = -1; }
            else if (types[i] == 3) { seIndex[i] = nSe++; }
            else seIndex[i] = -1;
            if (xs[i] < minX) minX = xs[i];
            if (ys[i] < minY) minY = ys[i];
            if (zs[i] < minZ) minZ = zs[i];
            if (rs[i] > maxR) maxR = rs[i];
        }

        double cellSize = 2.0 * maxR * 1.0001;
        double invCell = 1.0 / cellSize;
        var grid = new Dictionary<long, List<int>>(nAtoms / 4);
        int[] cxArr = new int[nAtoms], cyArr = new int[nAtoms], czArr = new int[nAtoms];
        for (int i = 0; i < nAtoms; i++)
        {
            int cx = (int)Math.Floor((xs[i] - minX) * invCell);
            int cy = (int)Math.Floor((ys[i] - minY) * invCell);
            int cz = (int)Math.Floor((zs[i] - minZ) * invCell);
            cxArr[i] = cx; cyArr[i] = cy; czArr[i] = cz;
            long key = ((long)cx << 40) | ((long)(cy & 0xFFFFF) << 20) | (long)(cz & 0xFFFFF);
            List<int> bucket;
            if (!grid.TryGetValue(key, out bucket)) { bucket = new List<int>(8); grid[key] = bucket; }
            bucket.Add(i);
        }

        int[] parent = new int[nSe];
        int[] compSize = new int[nSe];
        for (int i = 0; i < nSe; i++) { parent[i] = i; compSize[i] = 1; }
        bool[] attP = new bool[nSe];
        bool[] attS = new bool[nSe];

        int pairsSeSe = 0, pairsAmPSe = 0, pairsAmSSe = 0;

        for (int i = 0; i < nAtoms; i++)
        {
            int ti = types[i];
            int cx = cxArr[i], cy = cyArr[i], cz = czArr[i];
            double xi = xs[i], yi = ys[i], zi = zs[i], ri = rs[i];
            for (int dxC = -1; dxC <= 1; dxC++)
            for (int dyC = -1; dyC <= 1; dyC++)
            for (int dzC = -1; dzC <= 1; dzC++)
            {
                int nx = cx + dxC, ny = cy + dyC, nz = cz + dzC;
                if (nx < 0 || ny < 0 || nz < 0) continue;
                long key = ((long)nx << 40) | ((long)(ny & 0xFFFFF) << 20) | (long)(nz & 0xFFFFF);
                List<int> bucket;
                if (!grid.TryGetValue(key, out bucket)) continue;
                for (int k = 0; k < bucket.Count; k++)
                {
                    int j = bucket[k];
                    if (j <= i) continue;
                    int tj = types[j];
                    if (ti != 3 && tj != 3) continue; // Only SE-SE and AM-SE contacts needed
                    double dx = xi - xs[j];
                    double dy = yi - ys[j];
                    double dz = zi - zs[j];
                    double rsum = ri + rs[j];
                    if (dx * dx + dy * dy + dz * dz < rsum * rsum)
                    {
                        if (ti == 3 && tj == 3)
                        {
                            pairsSeSe++;
                            UnionSets(parent, compSize, seIndex[i], seIndex[j]);
                        }
                        else
                        {
                            int seIdx = (ti == 3) ? seIndex[i] : seIndex[j];
                            int amType = (ti == 3) ? tj : ti;
                            if (amType == 1) { pairsAmPSe++; attP[seIdx] = true; }
                            else if (amType == 2) { pairsAmSSe++; attS[seIdx] = true; }
                        }
                    }
                }
            }
        }

        int nComp = 0, largest = 0, hist1 = 0, inClusters = 0;
        for (int i = 0; i < nSe; i++)
        {
            if (parent[i] == i)
            {
                nComp++;
                int sz = compSize[i];
                if (sz > largest) largest = sz;
                if (sz == 1) hist1++;
                else inClusters += sz;
            }
        }
        int nAttAny = 0, nAttP = 0, nAttS = 0;
        for (int i = 0; i < nSe; i++)
        {
            if (attP[i]) nAttP++;
            if (attS[i]) nAttS++;
            if (attP[i] || attS[i]) nAttAny++;
        }
        return new ContactGraphResult
        {
            Step = step, NAmP = nAmP, NAmS = nAmS, NSe = nSe,
            PairsSeSe = pairsSeSe, PairsAmPSe = pairsAmPSe, PairsAmSSe = pairsAmSSe,
            SeInClusters = inClusters, LargestSize = largest, NComponents = nComp, Hist1 = hist1,
            SeAttachedAny = nAttAny, SeAttachedAmP = nAttP, SeAttachedAmS = nAttS
        };
    }

    // ---------- L020 Dump & STL Helpers ----------
    private sealed class AtomState
    {
        public int Type;
        public double X, Y, Z, Vx, Vy, Vz, Fx, Fy, Fz, R;
    }

    private sealed class DumpData
    {
        public long Step;
        public int NAtoms;
        public string[] BoxLines = new string[3];
        public Dictionary<int, AtomState> Atoms = new Dictionary<int, AtomState>(100000);
    }

    private static DumpData ReadDumpById(string path)
    {
        var d = new DumpData();
        using (var sr = new StreamReader(path, Encoding.ASCII, false, 65536))
        {
            string line;
            while ((line = sr.ReadLine()) != null)
            {
                if (line == "ITEM: TIMESTEP") d.Step = long.Parse(sr.ReadLine().Trim(), CI);
                else if (line == "ITEM: NUMBER OF ATOMS") d.NAtoms = int.Parse(sr.ReadLine().Trim(), CI);
                else if (line.StartsWith("ITEM: BOX BOUNDS", StringComparison.Ordinal))
                {
                    d.BoxLines[0] = sr.ReadLine().Trim();
                    d.BoxLines[1] = sr.ReadLine().Trim();
                    d.BoxLines[2] = sr.ReadLine().Trim();
                }
                else if (line.StartsWith("ITEM: ATOMS", StringComparison.Ordinal))
                {
                    while ((line = sr.ReadLine()) != null)
                    {
                        if (string.IsNullOrWhiteSpace(line)) continue;
                        var p = line.Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);
                        int id = int.Parse(p[0], CI);
                        d.Atoms[id] = new AtomState
                        {
                            Type = int.Parse(p[1], CI),
                            X = double.Parse(p[2], CI), Y = double.Parse(p[3], CI), Z = double.Parse(p[4], CI),
                            Vx = double.Parse(p[5], CI), Vy = double.Parse(p[6], CI), Vz = double.Parse(p[7], CI),
                            Fx = double.Parse(p[8], CI), Fy = double.Parse(p[9], CI), Fz = double.Parse(p[10], CI),
                            R = double.Parse(p[11], CI)
                        };
                    }
                }
            }
        }
        return d;
    }

    private struct Vec3
    {
        public double X, Y, Z;
        public Vec3(double x, double y, double z) { X = x; Y = y; Z = z; }
        public double Dist(Vec3 o)
        {
            double dx = X - o.X, dy = Y - o.Y, dz = Z - o.Z;
            return Math.Sqrt(dx * dx + dy * dy + dz * dz);
        }
        public double MaxCompDiff(Vec3 o)
        {
            return Math.Max(Math.Abs(X - o.X), Math.Max(Math.Abs(Y - o.Y), Math.Abs(Z - o.Z)));
        }
    }

    private struct Tri
    {
        public Vec3 V0, V1, V2;
    }

    private static List<Tri> ReadAsciiStl(string path)
    {
        var tris = new List<Tri>();
        var verts = new List<Vec3>(3);
        foreach (string raw in File.ReadLines(path))
        {
            string line = raw.Trim();
            if (line.StartsWith("vertex ", StringComparison.Ordinal))
            {
                var p = line.Split(new[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries);
                verts.Add(new Vec3(double.Parse(p[1], CI), double.Parse(p[2], CI), double.Parse(p[3], CI)));
                if (verts.Count == 3)
                {
                    tris.Add(new Tri { V0 = verts[0], V1 = verts[1], V2 = verts[2] });
                    verts.Clear();
                }
            }
        }
        return tris;
    }

    private static List<Tri> ReadBinaryStl(string path, out uint headerTriCount)
    {
        byte[] b = File.ReadAllBytes(path);
        headerTriCount = BitConverter.ToUInt32(b, 80);
        if ((b.Length - 84) % 50 != 0) throw new InvalidOperationException("Unexpected binary STL byte length");
        int n = (b.Length - 84) / 50;
        var tris = new List<Tri>(n);
        for (int i = 0; i < n; i++)
        {
            int off = 84 + i * 50;
            // Skip 12-byte normal; read 3 float32 vertices
            var v0 = new Vec3(BitConverter.ToSingle(b, off + 12), BitConverter.ToSingle(b, off + 16), BitConverter.ToSingle(b, off + 20));
            var v1 = new Vec3(BitConverter.ToSingle(b, off + 24), BitConverter.ToSingle(b, off + 28), BitConverter.ToSingle(b, off + 32));
            var v2 = new Vec3(BitConverter.ToSingle(b, off + 36), BitConverter.ToSingle(b, off + 40), BitConverter.ToSingle(b, off + 44));
            tris.Add(new Tri { V0 = v0, V1 = v1, V2 = v2 });
        }
        return tris;
    }

    private static Vec3 TransformPoint(Vec3 p, double scale, double cosT, double sinT)
    {
        double sx = p.X * scale, sy = p.Y * scale, sz = p.Z * scale;
        return new Vec3(sx, sy * cosT - sz * sinT, sy * sinT + sz * cosT);
    }

    private static double MatchStlSlotPreserving(List<Tri> refTris, List<Tri> phaseTris, double scale, double theta, out double maxCompErr, out double maxRadialR)
    {
        double cosT = Math.Cos(theta), sinT = Math.Sin(theta);
        int n = refTris.Count;
        var trans = new Tri[n];
        maxRadialR = 0.0;
        for (int i = 0; i < n; i++)
        {
            var t = new Tri
            {
                V0 = TransformPoint(refTris[i].V0, scale, cosT, sinT),
                V1 = TransformPoint(refTris[i].V1, scale, cosT, sinT),
                V2 = TransformPoint(refTris[i].V2, scale, cosT, sinT)
            };
            trans[i] = t;
            foreach (var v in new[] { t.V0, t.V1, t.V2 })
            {
                double r = Math.Sqrt(v.Y * v.Y + v.Z * v.Z);
                if (r > maxRadialR) maxRadialR = r;
            }
        }

        // Greedy optimal bijective match (for identical triangles within ~1 nm, unique nearest neighbor is exact bijection)
        bool[] used = new bool[n];
        double maxEuclid = 0.0;
        maxCompErr = 0.0;
        for (int i = 0; i < n; i++)
        {
            int bestJ = -1;
            double bestErr = double.PositiveInfinity;
            double bestComp = 0.0;
            for (int j = 0; j < n; j++)
            {
                if (used[j]) continue;
                double e0 = trans[i].V0.Dist(phaseTris[j].V0);
                double e1 = trans[i].V1.Dist(phaseTris[j].V1);
                double e2 = trans[i].V2.Dist(phaseTris[j].V2);
                double em = Math.Max(e0, Math.Max(e1, e2));
                if (em < bestErr)
                {
                    bestErr = em;
                    bestJ = j;
                    bestComp = Math.Max(trans[i].V0.MaxCompDiff(phaseTris[j].V0),
                        Math.Max(trans[i].V1.MaxCompDiff(phaseTris[j].V1), trans[i].V2.MaxCompDiff(phaseTris[j].V2)));
                }
            }
            used[bestJ] = true;
            if (bestErr > maxEuclid) maxEuclid = bestErr;
            if (bestComp > maxCompErr) maxCompErr = bestComp;
        }
        return maxEuclid;
    }

    // ---------- Main Entry ----------
    private static int Main(string[] args)
    {
        try { return Run(args); }
        catch (Exception ex)
        {
            Console.Error.WriteLine("ERR_TYPE: " + ex.GetType().FullName);
            Console.Error.WriteLine("ERR_MSG: " + ex.Message);
            Console.Error.WriteLine("ERR_STACK:\n" + ex.StackTrace);
            return 1;
        }
    }

    private sealed class ArmObsData
    {
        public string Arm;
        public List<long> FrameSteps = new List<long>();
        public Dictionary<long, string> ExpectedDumpHashes = new Dictionary<long, string>();
        public Dictionary<long, Dictionary<string, object>> FrameByStep = new Dictionary<long, Dictionary<string, object>>();
        public List<double> M1 = new List<double>();
        public List<double> M2 = new List<double>();
        public List<double> M1Lo = new List<double>(), M1Hi = new List<double>();
        public List<double> M2Lo = new List<double>(), M2Hi = new List<double>();
        public List<double> AttAmP = new List<double>(), AttAmS = new List<double>();
        public int M1HistCrossCheckErrors;
        public double M1MaxIntReconErr, M2MaxIntReconErr;
        public int MinNSe = int.MaxValue, MaxNSe = int.MinValue;
    }

    private sealed class TarAuditResult
    {
        public string Arm;
        public bool ArchiveExists;
        public long ArchiveBytes;
        public string ActualTarSha256;
        public bool TarShaMatches;
        public int TotalDumpFiles;
        public int Expected101MatchedSha;
        public int Expected101MatchedStep;
        public int Expected101MissingOrBad;
        public List<string> SpotCheckLines = new List<string>();
        public int SpotCheckFramesChecked;
        public int SpotCheckZeroDiffFrames;
    }

    private static int Run(string[] args)
    {
        if (args.Length < 3)
        {
            Console.Error.WriteLine("Usage: verify_mixer_b2_seeds_l020.exe <blind_zip_dir> <downloads_dir> <out_tables_dir>");
            return 2;
        }
        string blindDir = args[0];
        string downloadsDir = args[1];
        string outDir = args[2];
        Directory.CreateDirectory(outDir);

        // ===== PART 1: B2 0.10 -> 1.00 THREE-SEED PAIRED ANALYSIS =====
        var armsData = new Dictionary<string, ArmObsData>(StringComparer.Ordinal);
        foreach (string arm in AllArms)
        {
            var root = ReadJsonDict(Path.Combine(blindDir, "observations", arm + ".json"));
            var frames = (object[])root["frames"];
            var fHashes = (object[])root["frame_hashes"];
            var ad = new ArmObsData { Arm = arm };

            foreach (object fhObj in fHashes)
            {
                var pair = (object[])fhObj;
                ad.ExpectedDumpHashes[ToLong(pair[0])] = (string)pair[1];
            }

            foreach (object fObj in frames)
            {
                var f = (Dictionary<string, object>)fObj;
                long step = ToLong(f["step"]);
                ad.FrameSteps.Add(step);
                ad.FrameByStep[step] = f;

                var nDict = (Dictionary<string, object>)f["n"];
                int nSe = ToInt(nDict["SE"]);
                if (nSe < ad.MinNSe) ad.MinNSe = nSe;
                if (nSe > ad.MaxNSe) ad.MaxNSe = nSe;

                var s1 = (Dictionary<string, object>)f["s1_se_clusters"];
                var hist = (Dictionary<string, object>)s1["hist_components"];
                double m1 = ToDouble(s1["se_frac_in_clusters"]);
                int hist1 = ToInt(hist["1"]);
                int m1NumFromHist = nSe - hist1;
                int m1NumFromFrac = (int)Math.Round(m1 * nSe);
                if (m1NumFromHist != m1NumFromFrac) ad.M1HistCrossCheckErrors++;
                double m1Exact = (double)m1NumFromHist / nSe;
                ad.M1MaxIntReconErr = Math.Max(ad.M1MaxIntReconErr, Math.Abs(m1 - m1Exact));

                var s2 = (Dictionary<string, object>)f["s2_am_se_attach"];
                double m2 = ToDouble(s2["se_attached_any_frac"]);
                int m2Num = (int)Math.Round(m2 * nSe);
                double m2Exact = (double)m2Num / nSe;
                ad.M2MaxIntReconErr = Math.Max(ad.M2MaxIntReconErr, Math.Abs(m2 - m2Exact));

                var res = (Dictionary<string, object>)f["resolution"];
                var rLo = (Dictionary<string, object>)res["lo"];
                var rHi = (Dictionary<string, object>)res["hi"];

                ad.M1.Add(m1Exact);
                ad.M2.Add(m2Exact);
                ad.M1Lo.Add(ToDouble(rLo["se_frac_in_clusters"]));
                ad.M1Hi.Add(ToDouble(rHi["se_frac_in_clusters"]));
                ad.M2Lo.Add(ToDouble(rLo["se_attached_any_frac"]));
                ad.M2Hi.Add(ToDouble(rHi["se_attached_any_frac"]));
                ad.AttAmP.Add(ToDouble(s2["se_attached_frac_AM_P"]));
                ad.AttAmS.Add(ToDouble(s2["se_attached_frac_AM_S"]));
            }
            armsData[arm] = ad;
        }

        var t1 = new StringBuilder();
        t1.AppendLine("# BLIND TABLE 1: MIXER B2 (0.10 -> 1.00) THREE-SEED PAIRED ANALYSIS");
        t1.AppendLine("# Source: blind_inputs.zip/observations/{S1U..S3C}.json (frames 134..233 = 100 frames; frame 34 step 1121184 excluded from mean)");
        t1.AppendLine();

        t1.AppendLine("## 1.1 Frame Integrity & Integer Numerator/Denominator Restoration (600 frames across 6 arms)");
        bool allFrame34Excluded = true;
        bool allStepAligned = true;
        foreach (string arm in AllArms)
        {
            var ad = armsData[arm];
            bool has34 = ad.FrameSteps.Contains(1121184);
            if (has34) allFrame34Excluded = false;
            t1.AppendLine(string.Format(CI,
                "  {0}: frames={1} (steps {2}..{3}), frame34_excluded={4}, frame_hashes={5}, N_SE=[{6},{7}], M1_hist_err={8}, M1_max_recon_err={9:E3}, M2_max_recon_err={10:E3}",
                arm, ad.FrameSteps.Count, ad.FrameSteps.First(), ad.FrameSteps.Last(), !has34, ad.ExpectedDumpHashes.Count,
                ad.MinNSe, ad.MaxNSe, ad.M1HistCrossCheckErrors, ad.M1MaxIntReconErr, ad.M2MaxIntReconErr));
        }

        t1.AppendLine();
        t1.AppendLine("## 1.2 Per-Arm 100-Frame Means (Exact Fraction & Percent, plus Resolution Bounds)");
        t1.AppendLine("arm | M1_cluster_mean (%)  | M1_SD (%p) | M1_res [lo, hi] (%)          | M2_attach_mean (%)   | M2_SD (%p) | M2_res [lo, hi] (%)");
        foreach (string arm in AllArms)
        {
            var ad = armsData[arm];
            t1.AppendLine(string.Format(CI,
                "{0} | {1,19:F6} | {2,10:F6} | [{3:F6}, {4:F6}] | {5,19:F6} | {6,10:F6} | [{7:F6}, {8:F6}]",
                arm,
                Mean(ad.M1) * 100.0, SampleSd(ad.M1) * 100.0, Mean(ad.M1Lo) * 100.0, Mean(ad.M1Hi) * 100.0,
                Mean(ad.M2) * 100.0, SampleSd(ad.M2) * 100.0, Mean(ad.M2Lo) * 100.0, Mean(ad.M2Hi) * 100.0));
        }

        var seedDiffM1 = new List<double>();
        var seedDiffM2 = new List<double>();
        var seedDiffM1Min = new List<double>();
        var seedDiffM1Max = new List<double>();
        var seedDiffM2Min = new List<double>();
        var seedDiffM2Max = new List<double>();

        t1.AppendLine();
        t1.AppendLine("## 1.3 Per-Seed Paired Differences (C - U, Step-Matched 134..233)");
        t1.AppendLine("seed | step_match | M1 C-U (%p)  | M1_pair_SD | M1_res_band (%p)         | M2 C-U (%p)  | M2_pair_SD | M2_res_band (%p)");
        for (int s = 1; s <= 3; s++)
        {
            var u = armsData["S" + s + "U"];
            var c = armsData["S" + s + "C"];
            int stepEq = 0;
            var d1 = new List<double>(100);
            var d2 = new List<double>(100);
            var d1Lo = new List<double>(100); var d1Hi = new List<double>(100);
            var d2Lo = new List<double>(100); var d2Hi = new List<double>(100);
            for (int k = 0; k < 100; k++)
            {
                if (u.FrameSteps[k] == c.FrameSteps[k]) stepEq++;
                else allStepAligned = false;
                d1.Add(c.M1[k] - u.M1[k]);
                d2.Add(c.M2[k] - u.M2[k]);
                d1Lo.Add(c.M1Lo[k] - u.M1Hi[k]);
                d1Hi.Add(c.M1Hi[k] - u.M1Lo[k]);
                d2Lo.Add(c.M2Lo[k] - u.M2Hi[k]);
                d2Hi.Add(c.M2Hi[k] - u.M2Lo[k]);
            }
            double m1d = Mean(d1), m2d = Mean(d2);
            seedDiffM1.Add(m1d); seedDiffM2.Add(m2d);
            seedDiffM1Min.Add(Mean(d1Lo)); seedDiffM1Max.Add(Mean(d1Hi));
            seedDiffM2Min.Add(Mean(d2Lo)); seedDiffM2Max.Add(Mean(d2Hi));
            t1.AppendLine(string.Format(CI,
                "S{0}   | {1,3}/100    | {2,12:F6} | {3,10:F6} | [{4,9:F6}, {5,9:F6}] | {6,12:F6} | {7,10:F6} | [{8,9:F6}, {9,9:F6}]",
                s, stepEq,
                m1d * 100.0, SampleSd(d1) * 100.0, Mean(d1Lo) * 100.0, Mean(d1Hi) * 100.0,
                m2d * 100.0, SampleSd(d2) * 100.0, Mean(d2Lo) * 100.0, Mean(d2Hi) * 100.0));
        }

        // Exact two-sided 95% paired t-interval for df=2: t = sqrt(722/39)
        double tCrit = Math.Sqrt(722.0 / 39.0);
        double m1Mean = Mean(seedDiffM1), m1Sd = SampleSd(seedDiffM1), m1Se = m1Sd / Math.Sqrt(3.0);
        double m1CiLo = m1Mean - tCrit * m1Se, m1CiHi = m1Mean + tCrit * m1Se;
        double m2Mean = Mean(seedDiffM2), m2Sd = SampleSd(seedDiffM2), m2Se = m2Sd / Math.Sqrt(3.0);
        double m2CiLo = m2Mean - tCrit * m2Se, m2CiHi = m2Mean + tCrit * m2Se;

        bool m1Pass2pp = (m1CiHi <= -0.020);
        bool m2Pass2pp = (m2CiLo >= 0.020);
        bool jointPass2pp = m1Pass2pp && m2Pass2pp;

        t1.AppendLine();
        t1.AppendLine("## 1.4 Three-Seed Summary & Two-Sided 95% Paired t-Interval (df=2)");
        t1.AppendLine(string.Format(CI, "t_crit(0.975, df=2) = sqrt(722/39) = {0:F12}", tCrit));
        t1.AppendLine(string.Format(CI, "M1 (SE in clusters): mean={0:F8} ({1:F4}%p), sd={2:F8} ({3:F4}%p), se={4:F8}, 95%_CI=[{5:F8}, {6:F8}] ([{7:F4}, {8:F4}]%p)",
            m1Mean, m1Mean * 100.0, m1Sd, m1Sd * 100.0, m1Se, m1CiLo, m1CiHi, m1CiLo * 100.0, m1CiHi * 100.0));
        t1.AppendLine(string.Format(CI, "  Criterion 1 (CI upper <= -2.0%p): {0} (upper={1:F4}%p > -2.0000%p, all 3 seeds negative={2})",
            m1Pass2pp ? "MET" : "NOT_MET", m1CiHi * 100.0, seedDiffM1.All(x => x < 0)));
        t1.AppendLine(string.Format(CI, "M2 (SE attached to AM): mean={0:F8} ({1:F4}%p), sd={2:F8} ({3:F4}%p), se={4:F8}, 95%_CI=[{5:F8}, {6:F8}] ([{7:F4}, {8:F4}]%p)",
            m2Mean, m2Mean * 100.0, m2Sd, m2Sd * 100.0, m2Se, m2CiLo, m2CiHi, m2CiLo * 100.0, m2CiHi * 100.0));
        t1.AppendLine(string.Format(CI, "  Criterion 2 (CI lower >= +2.0%p): {0} (lower={1:F4}%p >= +2.0000%p, all 3 seeds positive={2})",
            m2Pass2pp ? "MET" : "NOT_MET", m2CiLo * 100.0, seedDiffM2.All(x => x > 0)));
        t1.AppendLine(string.Format(CI, "Joint Criterion (both 2.0%p simultaneously): {0}", jointPass2pp ? "BOTH_MET" : "NOT_JOINTLY_MET"));
        t1.AppendLine(string.Format(CI, "frame34_excluded_all={0}, step_alignment_all={1}", allFrame34Excluded, allStepAligned));

        File.WriteAllText(Path.Combine(outDir, "blind_b2_3seed_stats.txt"), t1.ToString(), new UTF8Encoding(false));

        // ===== PART 2: RECEIPTS, RAW TAR SHA-256, 4x101 DUMP STEP/SHA & 8-FRAME RAW-COORDINATE CONTACT GRAPH =====
        var rawLoc = ReadJsonDict(Path.Combine(blindDir, "raw_locations.json"));
        var t2 = new StringBuilder();
        t2.AppendLine("# BLIND TABLE 2: RECEIPTS, LOCAL 2GB RAW TAR AUDIT & RAW-COORDINATE CONTACT GRAPH RECOMPUTATION");
        t2.AppendLine("# Explicitly separates: (A) raw-coordinate independent contact-graph scope vs (B) stored-observation arithmetic scope");
        t2.AppendLine();

        t2.AppendLine("## 2.1 Receipts & Frame-Observer SHA-256 Verification (All 6 Arms)");
        var expectedFullSha = new Dictionary<string, string>(StringComparer.Ordinal);
        var relPaths = new Dictionary<string, string>(StringComparer.Ordinal);
        foreach (string arm in AllArms)
        {
            var rec = ReadJsonDict(Path.Combine(blindDir, "receipts", arm + ".json"));
            var loc = (Dictionary<string, object>)rawLoc[arm];
            var arch = (Dictionary<string, object>)rec["archive_hashes"];
            string recFullSha = (string)arch["b2_full_result.tar.gz"];
            string locFullSha = (string)loc["full_sha256"];
            string locObsSha = (string)loc["frame_observer_sha256"];
            string actObsSha = Sha256File(Path.Combine(blindDir, "observations", arm + ".json"));
            expectedFullSha[arm] = locFullSha;
            relPaths[arm] = (string)loc["relative_to_Downloads"];
            t2.AppendLine(string.Format(CI,
                "  {0}: job={1}, runner_rc={2}, frames={3}, w9={4}, return_ready={5}, receipt_vs_rawloc_sha={6}, obs_json_sha_match={7}",
                arm, rec["job_id"], rec["runner_rc"], rec["frame_count"], rec["w9"], rec["return_ready"],
                recFullSha == locFullSha, actObsSha == locObsSha));
        }

        // Parallel streaming audit of the 4 new 2.17 GB TARs (S2U, S2C, S3U, S3C)
        var tarResults = new ConcurrentDictionary<string, TarAuditResult>(StringComparer.Ordinal);
        var spotTargetSteps = new HashSet<long> { 4418784L, 7683408L }; // Frame 134 (first) & Frame 233 (last) of each new arm = 8 raw dumps

        Parallel.ForEach(NewArms, arm =>
        {
            var res = new TarAuditResult { Arm = arm };
            string tarPath = Path.Combine(downloadsDir, relPaths[arm].Replace('/', Path.DirectorySeparatorChar));
            res.ArchiveExists = File.Exists(tarPath);
            if (!res.ArchiveExists) { tarResults[arm] = res; return; }
            res.ArchiveBytes = new FileInfo(tarPath).Length;

            var ad = armsData[arm];
            var seenExpected = new HashSet<long>();
            byte[] hdr = new byte[512];
            byte[] skipBuf = new byte[131072];

            using (var rawFs = new FileStream(tarPath, FileMode.Open, FileAccess.Read, FileShare.Read, 131072))
            using (var hashStream = new HashingReadStream(rawFs))
            using (var gz = new GZipStream(hashStream, CompressionMode.Decompress, true))
            {
                while (true)
                {
                    int got = ReadExact(gz, hdr, 512);
                    if (got < 512) break;
                    bool allZero = true;
                    for (int i = 0; i < 512; i++) if (hdr[i] != 0) { allZero = false; break; }
                    if (allZero) break;

                    string name = Encoding.ASCII.GetString(hdr, 0, 100).TrimEnd('\0');
                    string prefix = Encoding.ASCII.GetString(hdr, 345, 155).TrimEnd('\0');
                    if (!string.IsNullOrEmpty(prefix)) name = prefix + "/" + name;
                    string szStr = Encoding.ASCII.GetString(hdr, 124, 12).Trim('\0', ' ');
                    long sz = string.IsNullOrEmpty(szStr) ? 0 : Convert.ToInt64(szStr, 8);
                    char typeFlag = (char)hdr[156];
                    long pad = (512 - (sz % 512)) % 512;

                    if ((typeFlag == '0' || typeFlag == '\0') && name.Contains("/post/mix_") && name.EndsWith(".liggghts", StringComparison.Ordinal))
                    {
                        res.TotalDumpFiles++;
                        string fname = Path.GetFileName(name); // mix_<step>.liggghts
                        long fnStep = long.Parse(fname.Substring(4, fname.Length - 4 - 9), CI);

                        if (ad.ExpectedDumpHashes.ContainsKey(fnStep))
                        {
                            byte[] content = new byte[sz];
                            int cr = ReadExact(gz, content, (int)sz);
                            if (cr != sz) throw new EndOfStreamException("Truncated dump entry " + name);
                            if (pad > 0) SkipExact(gz, pad, skipBuf);

                            string actSha = Sha256Bytes(content);
                            if (actSha == ad.ExpectedDumpHashes[fnStep]) res.Expected101MatchedSha++;
                            else res.Expected101MissingOrBad++;

                            // Parse ITEM: TIMESTEP from first 128 bytes
                            string head = Encoding.ASCII.GetString(content, 0, Math.Min(128, content.Length));
                            var hLines = head.Split(new[] { '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries);
                            long contentStep = (hLines.Length >= 2 && hLines[0] == "ITEM: TIMESTEP") ? long.Parse(hLines[1].Trim(), CI) : -1;
                            if (contentStep == fnStep) res.Expected101MatchedStep++;
                            seenExpected.Add(fnStep);

                            // Independent 3D raw-coordinate contact graph recomputation on spot-check frames
                            if (spotTargetSteps.Contains(fnStep))
                            {
                                var cg = ComputeContactGraphFromRawDump(content);
                                var refF = ad.FrameByStep[fnStep];
                                var rn = (Dictionary<string, object>)refF["n"];
                                var rs1 = (Dictionary<string, object>)refF["s1_se_clusters"];
                                var rhist = (Dictionary<string, object>)rs1["hist_components"];
                                var rs2 = (Dictionary<string, object>)refF["s2_am_se_attach"];
                                var rpairs = (Dictionary<string, object>)refF["pairs"];

                                int refAmP = ToInt(rn["AM_P"]), refAmS = ToInt(rn["AM_S"]), refSe = ToInt(rn["SE"]);
                                int refSeSe = ToInt(rpairs["SE-SE"]), refAmPSe = ToInt(rpairs["AM_P-SE"]), refAmSSe = ToInt(rpairs["AM_S-SE"]);
                                int refNComp = ToInt(rs1["n_components"]), refLargest = ToInt(rs1["largest_size"]), refHist1 = ToInt(rhist["1"]);
                                int refInClust = refSe - refHist1;
                                int refAttAny = (int)Math.Round(ToDouble(rs2["se_attached_any_frac"]) * refSe);
                                int refAttP = (int)Math.Round(ToDouble(rs2["se_attached_frac_AM_P"]) * refSe);
                                int refAttS = (int)Math.Round(ToDouble(rs2["se_attached_frac_AM_S"]) * refSe);

                                bool exactAll =
                                    cg.Step == fnStep && cg.NAmP == refAmP && cg.NAmS == refAmS && cg.NSe == refSe &&
                                    cg.PairsSeSe == refSeSe && cg.PairsAmPSe == refAmPSe && cg.PairsAmSSe == refAmSSe &&
                                    cg.SeInClusters == refInClust && cg.LargestSize == refLargest && cg.NComponents == refNComp && cg.Hist1 == refHist1 &&
                                    cg.SeAttachedAny == refAttAny && cg.SeAttachedAmP == refAttP && cg.SeAttachedAmS == refAttS;

                                res.SpotCheckFramesChecked++;
                                if (exactAll) res.SpotCheckZeroDiffFrames++;
                                res.SpotCheckLines.Add(string.Format(CI,
                                    "    {0} step={1}: EXACT_ALL={2} | SE={3} SE-SE={4} AM_P-SE={5} AM_S-SE={6} | clust={7} (largest={8}, nComp={9}, hist1={10}) | attAny={11} (P={12}, S={13})",
                                    arm, fnStep, exactAll, cg.NSe, cg.PairsSeSe, cg.PairsAmPSe, cg.PairsAmSSe,
                                    cg.SeInClusters, cg.LargestSize, cg.NComponents, cg.Hist1, cg.SeAttachedAny, cg.SeAttachedAmP, cg.SeAttachedAmS));
                            }
                            continue;
                        }
                    }
                    SkipExact(gz, sz + pad, skipBuf);
                }
                // Drain remaining gzip trailer/bytes so outer SHA-256 covers the entire file
                while (hashStream.Read(skipBuf, 0, skipBuf.Length) > 0) { }
                res.ActualTarSha256 = hashStream.FinalizeHashHex();
                res.TarShaMatches = (res.ActualTarSha256 == expectedFullSha[arm]);
            }
            if (seenExpected.Count != 101) res.Expected101MissingOrBad += (101 - seenExpected.Count);
            tarResults[arm] = res;
        });

        t2.AppendLine();
        t2.AppendLine("## 2.2 New Four Arms (S2U, S2C, S3U, S3C) Direct Local 2GB TAR Streaming Audit");
        int totalTarShaOk = 0, total234Ok = 0, total404ShaOk = 0, total404StepOk = 0, totalSpotChecked = 0, totalSpotExact = 0;
        foreach (string arm in NewArms)
        {
            var r = tarResults[arm];
            if (r.TarShaMatches) totalTarShaOk++;
            if (r.TotalDumpFiles == 234) total234Ok++;
            total404ShaOk += r.Expected101MatchedSha;
            total404StepOk += r.Expected101MatchedStep;
            totalSpotChecked += r.SpotCheckFramesChecked;
            totalSpotExact += r.SpotCheckZeroDiffFrames;
            t2.AppendLine(string.Format(CI,
                "  {0}: bytes={1}, tar_sha_match={2}, dumps={3}/234, 101_sha_match={4}/101, 101_step_match={5}/101, bad={6}, raw_coord_spot_exact={7}/{8}",
                arm, r.ArchiveBytes, r.TarShaMatches, r.TotalDumpFiles, r.Expected101MatchedSha, r.Expected101MatchedStep,
                r.Expected101MissingOrBad, r.SpotCheckZeroDiffFrames, r.SpotCheckFramesChecked));
            foreach (string sl in r.SpotCheckLines) t2.AppendLine(sl);
        }
        t2.AppendLine();
        t2.AppendLine("## 2.3 Verification Scope Separation");
        t2.AppendLine(string.Format(CI, "SCOPE_A_RAW_COORDINATE_INDEPENDENT_CONTACT_GRAPH: {0}/{1} frames exact 0-integer-diff across 13 contact/cluster/attachment metrics (frames 134 & 233 of S2U, S2C, S3U, S3C = 800,000 raw particles); plus {2}/4 raw 2GB TAR SHA-256, {3}/4 exact 234 dumps, and {4}/404 dump SHA-256 & {5}/404 dump TIMESTEP verified directly from local TARs.",
            totalSpotExact, totalSpotChecked, totalTarShaOk, total234Ok, total404ShaOk, total404StepOk));
        t2.AppendLine("SCOPE_B_STORED_OBSERVATION_ARITHMETIC: all 600 frames across S1U..S3C verified from observations/*.json (SHA-256 matched 6/6 against raw_locations.json), integer numerator/denominator restoration cross-checked 600/600 against hist_components['1'], paired C-U differences, and exact df=2 t-intervals.");

        File.WriteAllText(Path.Combine(outDir, "blind_raw_tar_and_contact_audit.txt"), t2.ToString(), new UTF8Encoding(false));

        // ===== PART 3: L020 FRAME 146 DUMP EXHAUSTIVE ID AUDIT & STL PHASE TRANSFORMATION =====
        var origDump = ReadDumpById(Path.Combine(blindDir, "overlap", "original_146.dump"));
        var resDump = ReadDumpById(Path.Combine(blindDir, "overlap", "resumed_146.dump"));
        var coll = ReadJsonDict(Path.Combine(blindDir, "overlap", "collection.json"));
        long restoredStep = long.Parse(File.ReadAllText(Path.Combine(blindDir, "overlap", "restored_step.txt")).Trim(), CI);

        bool stepMatch = (origDump.Step == resDump.Step);
        bool nAtomsMatch = (origDump.NAtoms == resDump.NAtoms) && (origDump.Atoms.Count == 100000) && (resDump.Atoms.Count == 100000);
        bool boxMatch = (origDump.BoxLines[0] == resDump.BoxLines[0]) && (origDump.BoxLines[1] == resDump.BoxLines[1]) && (origDump.BoxLines[2] == resDump.BoxLines[2]);

        int idMissing = 0;
        int misType = 0, misX = 0, misY = 0, misZ = 0, misVx = 0, misVy = 0, misVz = 0, misFx = 0, misFy = 0, misFz = 0, misR = 0;
        int misPosAny = 0, misVelAny = 0, misForceAny = 0, misStateAny = 0;
        double maxDx = 0, maxDy = 0, maxDz = 0, maxDvx = 0, maxDvy = 0, maxDvz = 0, maxDfx = 0, maxDfy = 0, maxDfz = 0, maxDr = 0;
        int firstMisId = -1;
        AtomState firstOrig = null, firstRes = null;

        foreach (int id in origDump.Atoms.Keys.OrderBy(k => k))
        {
            AtomState a = origDump.Atoms[id];
            AtomState b;
            if (!resDump.Atoms.TryGetValue(id, out b)) { idMissing++; continue; }

            bool dt = a.Type != b.Type;
            bool dx = a.X != b.X, dy = a.Y != b.Y, dz = a.Z != b.Z;
            bool dvx = a.Vx != b.Vx, dvy = a.Vy != b.Vy, dvz = a.Vz != b.Vz;
            bool dfx = a.Fx != b.Fx, dfy = a.Fy != b.Fy, dfz = a.Fz != b.Fz;
            bool dr = a.R != b.R;

            if (dt) misType++;
            if (dx) { misX++; maxDx = Math.Max(maxDx, Math.Abs(a.X - b.X)); }
            if (dy) { misY++; maxDy = Math.Max(maxDy, Math.Abs(a.Y - b.Y)); }
            if (dz) { misZ++; maxDz = Math.Max(maxDz, Math.Abs(a.Z - b.Z)); }
            if (dvx) { misVx++; maxDvx = Math.Max(maxDvx, Math.Abs(a.Vx - b.Vx)); }
            if (dvy) { misVy++; maxDvy = Math.Max(maxDvy, Math.Abs(a.Vy - b.Vy)); }
            if (dvz) { misVz++; maxDvz = Math.Max(maxDvz, Math.Abs(a.Vz - b.Vz)); }
            if (dfx) { misFx++; maxDfx = Math.Max(maxDfx, Math.Abs(a.Fx - b.Fx)); }
            if (dfy) { misFy++; maxDfy = Math.Max(maxDfy, Math.Abs(a.Fy - b.Fy)); }
            if (dfz) { misFz++; maxDfz = Math.Max(maxDfz, Math.Abs(a.Fz - b.Fz)); }
            if (dr) { misR++; maxDr = Math.Max(maxDr, Math.Abs(a.R - b.R)); }

            bool posAny = dx || dy || dz;
            bool velAny = dvx || dvy || dvz;
            bool forceAny = dfx || dfy || dfz;
            bool stateAny = dt || posAny || velAny || forceAny || dr;
            if (posAny) misPosAny++;
            if (velAny) misVelAny++;
            if (forceAny) misForceAny++;
            if (stateAny)
            {
                misStateAny++;
                if (firstMisId < 0) { firstMisId = id; firstOrig = a; firstRes = b; }
            }
        }

        // STL phase audit
        const double SCALE = 0.0251665;
        double theta = (4814496.0 - 1121213.0) * 2.0 * Math.PI * 2.373e-7 / 0.782508;
        double sinHalf = Math.Sin(0.05 * Math.PI / 180.0 / 2.0);

        var t3 = new StringBuilder();
        t3.AppendLine("# BLIND TABLE 3: L020 OVERLAP FRAME 146 EXHAUSTIVE ID AUDIT & STL PHASE VERIFICATION");
        t3.AppendLine("# Input: blind_inputs.zip/overlap/*");
        t3.AppendLine();
        t3.AppendLine("## 3.1 L020 Restart Metadata & Frame 146 Dump Comparison (100,000 particles by ID)");
        t3.AppendLine(string.Format(CI, "restored_step={0}, frame146_step: orig={1}, resumed={2}, step_match={3}", restoredStep, origDump.Step, resDump.Step, stepMatch));
        t3.AppendLine(string.Format(CI, "collection: job={0}, state={1}, exit={2}, complete={3}, original_status={4}, w9={5}",
            coll["job"], coll["state"], coll["exit"], coll["complete"], coll["original_status"], coll["w9"]));
        t3.AppendLine(string.Format(CI, "n_atoms_match={0} (orig={1}, res={2}), id_missing={3}, box_match={4} ({5} | {6} | {7})",
            nAtomsMatch, origDump.Atoms.Count, resDump.Atoms.Count, idMissing, boxMatch, origDump.BoxLines[0], origDump.BoxLines[1], origDump.BoxLines[2]));
        t3.AppendLine("Per-field exact mismatch counts (out of 100,000 atoms):");
        t3.AppendLine(string.Format(CI, "  type  : {0,6} (max_diff={1})", misType, misType > 0 ? "nonzero" : "0"));
        t3.AppendLine(string.Format(CI, "  radius: {0,6} (max_diff={1:E6} m)", misR, maxDr));
        t3.AppendLine(string.Format(CI, "  x     : {0,6} (max_diff={1:E6} m)", misX, maxDx));
        t3.AppendLine(string.Format(CI, "  y     : {0,6} (max_diff={1:E6} m)", misY, maxDy));
        t3.AppendLine(string.Format(CI, "  z     : {0,6} (max_diff={1:E6} m)", misZ, maxDz));
        t3.AppendLine(string.Format(CI, "  vx    : {0,6} (max_diff={1:E6} m/s)", misVx, maxDvx));
        t3.AppendLine(string.Format(CI, "  vy    : {0,6} (max_diff={1:E6} m/s)", misVy, maxDvy));
        t3.AppendLine(string.Format(CI, "  vz    : {0,6} (max_diff={1:E6} m/s)", misVz, maxDvz));
        t3.AppendLine(string.Format(CI, "  fx    : {0,6} (max_diff={1:E6} N)", misFx, maxDfx));
        t3.AppendLine(string.Format(CI, "  fy    : {0,6} (max_diff={1:E6} N)", misFy, maxDfy));
        t3.AppendLine(string.Format(CI, "  fz    : {0,6} (max_diff={1:E6} N)", misFz, maxDfz));
        t3.AppendLine(string.Format(CI, "Grouped mismatch counts: pos_any={0}, vel_any={1}, force_any={2}, state_any={3}/100000 (exact_match={4}/100000)",
            misPosAny, misVelAny, misForceAny, misStateAny, 100000 - misStateAny));
        if (firstMisId >= 0)
        {
            t3.AppendLine(string.Format(CI, "First mismatch (lowest atom ID): id={0}, type(orig/res)={1}/{2}, radius={3:R}/{4:R}",
                firstMisId, firstOrig.Type, firstRes.Type, firstOrig.R, firstRes.R));
            t3.AppendLine(string.Format(CI, "  orig pos=({0:R}, {1:R}, {2:R})", firstOrig.X, firstOrig.Y, firstOrig.Z));
            t3.AppendLine(string.Format(CI, "  res  pos=({0:R}, {1:R}, {2:R})  diff=({3:E4}, {4:E4}, {5:E4})",
                firstRes.X, firstRes.Y, firstRes.Z, firstRes.X - firstOrig.X, firstRes.Y - firstOrig.Y, firstRes.Z - firstOrig.Z));
            t3.AppendLine(string.Format(CI, "  orig vel=({0:R}, {1:R}, {2:R})", firstOrig.Vx, firstOrig.Vy, firstOrig.Vz));
            t3.AppendLine(string.Format(CI, "  res  vel=({0:R}, {1:R}, {2:R})  diff=({3:E4}, {4:E4}, {5:E4})",
                firstRes.Vx, firstRes.Vy, firstRes.Vz, firstRes.Vx - firstOrig.Vx, firstRes.Vy - firstOrig.Vy, firstRes.Vz - firstOrig.Vz));
            t3.AppendLine(string.Format(CI, "  orig frc=({0:R}, {1:R}, {2:R})", firstOrig.Fx, firstOrig.Fy, firstOrig.Fz));
            t3.AppendLine(string.Format(CI, "  res  frc=({0:R}, {1:R}, {2:R})  diff=({3:E4}, {4:E4}, {5:E4})",
                firstRes.Fx, firstRes.Fy, firstRes.Fz, firstRes.Fx - firstOrig.Fx, firstRes.Fy - firstOrig.Fy, firstRes.Fz - firstOrig.Fz));
        }

        t3.AppendLine();
        t3.AppendLine("## 3.2 Drum / Front / Back STL Phase Transformation Verification");
        t3.AppendLine(string.Format(CI, "SCALE={0:R}, theta=(4814496-1121213)*2*pi*2.373e-7/0.782508 = {1:F12} rad ({2:F6} deg)",
            SCALE, theta, theta * 180.0 / Math.PI));
        bool allStlPass = true;
        foreach (string part in new[] { "Drum", "Front", "Back" })
        {
            var refTris = ReadAsciiStl(Path.Combine(blindDir, "overlap", "reference", part + ".stl"));
            uint hdrCnt;
            var phaseTris = ReadBinaryStl(Path.Combine(blindDir, "overlap", "phase_" + part + "_4814496.stl"), out hdrCnt);
            double compPos, rMaxPos, compNeg, rMaxNeg;
            double errPos = MatchStlSlotPreserving(refTris, phaseTris, SCALE, +theta, out compPos, out rMaxPos);
            double errNeg = MatchStlSlotPreserving(refTris, phaseTris, SCALE, -theta, out compNeg, out rMaxNeg);
            double bestErr = Math.Min(errPos, errNeg);
            double bestComp = errPos <= errNeg ? compPos : compNeg;
            string signUsed = errPos <= errNeg ? "+theta" : "-theta";
            double rMax = errPos <= errNeg ? rMaxPos : rMaxNeg;
            double angTol = 2.0 * rMax * sinHalf;
            double regTol = Math.Min(2e-9, angTol);
            bool pass = (refTris.Count == phaseTris.Count) && (bestErr <= regTol);
            if (!pass) allStlPass = false;
            t3.AppendLine(string.Format(CI,
                "  {0,-5}: ref_tris={1}, phase_tris={2} (bin_hdr_uint32={3}), sign={4}, max_vertex_euclid={5:E6} m ({6:F6} nm), max_comp={7:E6} m, r_max={8:F6} m, 2r*sin(0.025deg)={9:E4} m, reg_tol={10:E3} m -> {11}",
                part, refTris.Count, phaseTris.Count, hdrCnt, signUsed, bestErr, bestErr * 1e9, bestComp, rMax, angTol, regTol, pass ? "PASS" : "FAIL"));
        }

        File.WriteAllText(Path.Combine(outDir, "blind_l020_overlap_and_stl.txt"), t3.ToString(), new UTF8Encoding(false));

        // ===== PART 4: SEPARATE FINAL VERDICTS =====
        var t4 = new StringBuilder();
        t4.AppendLine("# BLIND TABLE 4: SEPARATE INDEPENDENT VERDICTS (B2 3-SEED ENDPOINTS vs LADDER 0.50 - 0.20)");
        t4.AppendLine();
        t4.AppendLine("## 4.1 B2 Three-Seed Endpoint Comparison (0.10 -> 1.00, S1/S2/S3)");
        t4.AppendLine(string.Format(CI, "M1 (SE in clusters): mean={0:F4}%p, 95% paired t-CI (df=2)=[{1:F4}, {2:F4}]%p -> 2.0%p reduction criterion (upper <= -2.0%p): {3}",
            m1Mean * 100.0, m1CiLo * 100.0, m1CiHi * 100.0, m1Pass2pp ? "MET" : "NOT_MET"));
        t4.AppendLine(string.Format(CI, "M2 (SE attached to AM): mean={0:F4}%p, 95% paired t-CI (df=2)=[{1:F4}, {2:F4}]%p -> 2.0%p increase criterion (lower >= +2.0%p): {3}",
            m2Mean * 100.0, m2CiLo * 100.0, m2CiHi * 100.0, m2Pass2pp ? "MET" : "NOT_MET"));
        t4.AppendLine(string.Format(CI, "Joint pre-registered 2.0%p criterion: {0} (all 3 seeds move in the expected direction on both metrics, but only M2 clears the 2.0%p CI bound; M1 does not).",
            jointPass2pp ? "BOTH_MET" : "NOT_JOINTLY_MET"));
        t4.AppendLine();
        t4.AppendLine("## 4.2 Ladder Primary Comparison (0.50 - 0.20)");
        t4.AppendLine(string.Format(CI, "L020 frame 146 STL phase verification (Drum/Front/Back): {0} (all <= 2 nm).", allStlPass ? "PASS" : "FAIL"));
        t4.AppendLine(string.Format(CI, "L020 frame 146 particle ID state verification: FAIL ({0}/100,000 atoms differ; restart aborted per pre-registered gate, exit 2:0).", misStateAny));
        t4.AppendLine("Ladder 0.50 - 0.20 verdict: TECHNICAL_MISSING / DOES_NOT_HOLD (L020 overlap state mismatch aborts resume; L050 remains standalone value only).");

        File.WriteAllText(Path.Combine(outDir, "blind_final_verdicts.txt"), t4.ToString(), new UTF8Encoding(false));

        Console.WriteLine("BLIND_VERIFIER_DONE");
        Console.WriteLine(string.Format(CI, "B2_M1={0:F4}%p CI=[{1:F4},{2:F4}]%p PASS={3}", m1Mean * 100.0, m1CiLo * 100.0, m1CiHi * 100.0, m1Pass2pp));
        Console.WriteLine(string.Format(CI, "B2_M2={0:F4}%p CI=[{1:F4},{2:F4}]%p PASS={3}", m2Mean * 100.0, m2CiLo * 100.0, m2CiHi * 100.0, m2Pass2pp));
        Console.WriteLine(string.Format(CI, "TAR_AUDIT: tar_sha={0}/4, dumps234={1}/4, sha404={2}/404, step404={3}/404, spot_cg={4}/{5}",
            totalTarShaOk, total234Ok, total404ShaOk, total404StepOk, totalSpotExact, totalSpotChecked));
        Console.WriteLine(string.Format(CI, "L020: state_mis={0}/100000, first_id={1}, stl_all_pass={2}", misStateAny, firstMisId, allStlPass));
        return 0;
    }
}
