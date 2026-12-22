#!/usr/bin/env python3
"""F2: an S3 step that is NaN (the mark numpy / pandas put where an integer is missing) switches the check of the first records off -> GO.

Text L482 (G-S4-1, v7.1 C-P202): "구간 시작 = 앞 단계의 끝 걸음 (2.5 는 S3 기준 덤프의 걸음 ...) 이고 첫 기록은 늦어도 그 100 걸음 뒤에 있어야 한다" · L482 "선두가 없으면 (ㄱ) 실패".
The hand example of the last review: S3 ends at 5000, the record of 5100 is already inside the band -> the hold ends at 15100.  The rows 5100-5300 are lost, 5400 is read
as the first entry and matches the dump of 15400.
"""
from atk import *

KEY = KM["0.56"]                                               # a run without a break (nothing else reads the S3 step then)
NAN = float("nan")


def lost_lead(r):
    return hold(r, HOLDS[0], records=r.holds[HOLDS[0]].records[3:])


if __name__ == "__main__":
    for name, fn in (("complete records, S3 step 5000", lambda r: r),
                     ("first three rows lost, S3 step 5000", lost_lead),
                     ("first three rows lost, S3 step None", lambda r: lost_lead(r)._replace(S3_step=None)),
                     ("first three rows lost, S3 step NaN", lambda r: lost_lead(r)._replace(S3_step=NAN)),
                     ("complete records, S3 step NaN", lambda r: r._replace(S3_step=NAN)),
                     ("complete records, S3 step inf", lambda r: r._replace(S3_step=float("inf")))):
        runs = bed()
        runs[KEY] = fn(runs[KEY])
        got = look(runs)
        files = [f for f in pack(runs).files if f.startswith("P100_s311_W0.56_main")]
        print(f"{name:40s} 2.5: {got[KEY, HOLDS[0]][0]:4s} {got[KEY, HOLDS[0]][1]}  3.0: {got[KEY, HOLDS[1]][0]:4s} {got[KEY, HOLDS[1]][1]} · files of this run {len(files)}")
