"""Run only in a temporary mirror of the four inputs, beside the reference checkout."""
import hashlib
import platform
import runpy
import sys
from pathlib import Path
import matplotlib as mpl
import matplotlib.font_manager as fm
import numpy as np
import PIL
from PIL import Image

font, ref = Path(sys.argv[1]), Path(sys.argv[2]).resolve()
folder = Path('docs/reviews/mixer_d3_experiment_request_20261223')
assert (ref / folder).resolve() != folder.resolve()
assert (ref / folder / 'make_fig.py').read_bytes() == (folder / 'make_fig.py').read_bytes()
print('Python',platform.python_version(),'NumPy',np.__version__,'Matplotlib',mpl.__version__,'Pillow',PIL.__version__)
fm.fontManager.addfont(str(font))
print('font digest',hashlib.sha256(font.read_bytes()).hexdigest())
runpy.run_path(str(folder / 'make_fig.py'),run_name='__main__')
for ext in ('csv','png'):
    file = folder / ('fig_request.'+ext)
    src = ref / file
    print(ext, 'byte_equal', file.read_bytes()==src.read_bytes())
    for t in (src,file):
        print(hashlib.sha256(t.read_bytes()).hexdigest())
    if ext == 'png':
        a,b = [np.array(Image.open(t).convert('RGB')) for t in (src,file)]
        print('RGB unequal pixels',int((a!=b).any(axis=-1).sum()))
        for color in ([37,125,224],[244,114,48]):
            print('bar color',color,'different pixels',int(((a==color).all(-1)^(b==color).all(-1)).sum()))
