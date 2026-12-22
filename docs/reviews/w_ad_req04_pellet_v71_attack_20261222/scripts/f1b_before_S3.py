from atk import *
runs=bed(); r=runs[KM["0.28"]]; runs[KM["0.28"]]=fset(r,HOLDS[0],36,1,"1.9")._replace(breaks=((37,4000),)+r.breaks)
got=look(runs); print("excess at 2.5 + an event of bond 37 dated before S3 (4000 < 5000): GO",sum(v[0]=="GO" for v in got.values()),"of 8")
