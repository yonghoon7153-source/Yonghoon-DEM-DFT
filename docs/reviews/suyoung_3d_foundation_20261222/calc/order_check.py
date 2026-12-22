# Node arithmetic only: call the repository's NumPy reference of the 3D node contact (which the producer kernel mirrors) with three bodies on one node,
# (mass gradient at the node points toward each body = +position; bodies move toward the node = -position)
# renumber the bodies in all six ways, and compare the outgoing velocity of the same body. No bed, no time stepping.
import sys, itertools, json
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1] + "/scripts")
import numpy as np
import suyoung_3d_stage4_dev as s3d

def spread(m, v, g, mu, sweeps):
    outs = []
    for p in itertools.permutations(range(3)):
        p = list(p)
        vo, n = s3d.multifield_contact_node_3d(np.array(m)[p], np.array(v)[p], np.array(g)[p], mu=mu, m_cut=1e-12, max_sweeps=sweeps)
        back = np.empty_like(vo); back[p] = vo
        outs.append(back)
    outs = np.array(outs)
    return float(np.max(np.linalg.norm(outs[:, None] - outs[None], axis=-1))), outs

a = np.deg2rad([90, 210, 330])
pos = np.column_stack([np.cos(a), np.sin(a), 0*a])
cases = {
 "symmetric_triangle": ([1., 1., 1.], (-pos).tolist(), (pos).tolist()),
 "asymmetric_triangle": ([1., .5, 2.], (-pos*np.array([[1.], [.7], [1.3]])).tolist(), (pos*np.array([[1.], [.5], [2.]])).tolist()),
}
res = {}
for nm, (m, v, g) in cases.items():
    for mu in (0.0, 0.25):
        for sw in (8, 64):
            s, o = spread(m, v, g, mu, sw)
            moved = float(np.max(np.linalg.norm(o[0] - np.array(v), axis=1)))
            res[f"{nm}|mu={mu}|sweeps={sw}"] = dict(max_velocity_difference_between_numberings=round(s, 6), contact_changed_velocity_by=round(moved, 6))
print(json.dumps(res, indent=1))
