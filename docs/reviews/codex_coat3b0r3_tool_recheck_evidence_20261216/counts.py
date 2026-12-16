"""Read only the short local test logs designated in the review. Print no trace paths."""
import sys,re
from pathlib import Path
logs=Path(sys.argv[1])
for name in ["red","light","heavy"]:
    text=(logs/(name+".log")).read_text()
    print(name,"rc",(logs/(name+".rc")).read_text().strip(),"count",re.findall(r'Ran (\d+) test',text),
          "outcome",re.findall(r'^(?:OK|FAILED).*',text,re.M),
          "warnings",re.findall(r'([a-zA-Z]+Warning):',text))
    if name=="red":
        for module in ("coating_mpm_stage3b0_r3","make_coating_stage3b0_r3_block"):
            print(module,text.count("No module named '"+module+"'"))
        print("README missing",len(re.findall("FileNotFoundError:.*README.md",text)))
        print("runner missing",text.count("AssertionError: 127 != 0"))
    if name=="light":
        print("tiny verification rejected s404 shortened schedules",len(re.findall(r'S404:attempt_1:ARM_BLOCK:planned_steps',text)))
