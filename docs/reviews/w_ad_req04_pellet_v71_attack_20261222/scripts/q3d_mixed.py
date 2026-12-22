import recalc
from atk import *
rows=list(t.mixed_campaign().values()); f=pack(rows).files
bad,go,ex,al=recalc.check_package(rows,f,t.SEEDS)
print("mixed campaign: GO cells",go,"files",len(f),"disagreements",len(bad),bad[:4],"letters correctly rounded",ex,"of",al)
import collections
v=recalc.csv_rows(f["verdicts.csv"])[1]; print(collections.Counter((x["verdict"],x["reasons"]) for x in v))
