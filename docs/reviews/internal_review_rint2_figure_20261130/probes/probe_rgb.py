import sys, os
import numpy as np
WT = sys.argv[1]
sys.path.insert(0, os.path.join(WT, 'scripts'))
import rint2_current_density_figure as M
ceil = 3.7
t = np.concatenate([np.linspace(0, 1.3, 20001), [0.5, 0.25, 0.75, 1/3, 2/3]])
J = (t * ceil).reshape(-1, 1)
img = M._rgb_image(J, np.ones_like(J, bool), np.ones_like(J, np.int8), ceil)[:, 0, :]
bad = 0
for ti, px in zip(t, img):
    c = M.jet_rgb(min(1.0, ti) ** M.GAMMA)
    want = np.array([((c >> 16) & 255) / 255.0, ((c >> 8) & 255) / 255.0, (c & 255) / 255.0])
    if not np.array_equal(px, want):
        bad += 1
print('pixels', len(t), 'mismatch vs jet_rgb(t^GAMMA):', bad)
# NaN / inf / zero ceiling behaviour of _rgb_image and render path
with np.errstate(all='ignore'):
    try:
        im0 = M._rgb_image(np.array([[0.0, 1.0]]), np.ones((1, 2), bool), np.ones((1, 2), np.int8), 0.0)
        print('ceiling 0 ->', im0.tolist())
    except Exception as e:
        print('ceiling 0 raises', type(e).__name__, e)
print('focus_ticks(0)=', M.focus_ticks(0.0), ' focus_ticks(nan)=', M.focus_ticks(float('nan')), ' focus_ticks(1e-5)=', M.focus_ticks(1e-5)[:3])
