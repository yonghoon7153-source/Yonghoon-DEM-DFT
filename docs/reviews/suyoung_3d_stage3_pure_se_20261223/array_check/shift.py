"""Did the balls stay on the lattice?  Centre of every ball against its starting place (cells)."""
import sys, json, glob
import numpy as np
for f in sys.argv[1:]:
    z = np.load(f, allow_pickle=True); cells = int(f.split("/")[-2].split("_")[1][:-1])
    x = z["x"] * 2.0; n = len(x) // 8
    c = np.array([(0.5 + i, 0.5 + j) for k in range(2) for j in range(2) for i in range(2)])
    print(f.split("/")[-2], f.split(".")[-2])
    s = []
    for b in range(8):
        d = x[b * n:(b + 1) * n, :2] - c[b]; d -= 2 * np.round(d / 2); s.append(d.mean(0) * cells)
    s = np.array(s)
    print("   shift of the centres (cells) lower layer:", " ".join("(%+.2f %+.2f)" % tuple(q) for q in s[:4]), "| upper:", " ".join("(%+.2f %+.2f)" % tuple(q) for q in s[4:]))
    # overlap measured against each ball's own centre and the neighbours' centres (midplane between the two centres)
    J = np.linalg.det(z["F"] + np.eye(3)); vol = np.pi / 6 / n * J; past = 0.0; far = 0
    for b in range(8):
        d = x[b * n:(b + 1) * n, :2] - c[b]; d -= 2 * np.round(d / 2); d -= s[b] / cells
        for a, o in ((0, b ^ 1), (1, b ^ 2)):
            for sg in (1, -1):
                half = 0.5 + sg * 0.5 * (s[o][a] - s[b][a]) / cells
                q = sg * d[:, a] - half; past += vol[b * n:(b + 1) * n][q > 0].sum(); far = max(far, q.max() * cells)
    print("   past the middle between the centres, all sides: %.2f %% of the solid, farthest %.2f cells" % (100 * past / (8 * np.pi / 6), far))
