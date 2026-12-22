# how many single defects let the other cell of the run leave although L480 says the run is held
import re
from collections import Counter
L=[x.split() for x in open("out/q1d_single.txt",encoding="utf-8").read().split("== {'whole_run': False}")[0].split("\n") if x.startswith("LEAVES")]
c=Counter(x[1] for x in L); print("placements",len(L),"kinds",len(c),dict(c))
