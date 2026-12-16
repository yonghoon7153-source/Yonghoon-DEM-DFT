"""No workers. Early R7 and a synthetic outside-repository deny token."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from q5_runner import t, r, runner, env_for

spec=r.spec_by_tag()["R7"]
for end,step in ((55000,55000),(55000,55001)):
    info={"exit_phase":"DWELL","exit_step":step,"exit_disks":[2]}
    mc=t.early_stop_mut(r,spec,"DOMAIN_EXIT_DWELL",end,info)
    rec=t.make_receipt(r,"R7",core_mut=mc)
    result=t.classify(r,"R7",rec)
    print("DWELL",end,step,result["class"],result["fail_gate"],result["tech_reasons"])
for content in ("unrelatedword","syntheticword"):
    with TemporaryDirectory() as td:
        rd,fake,env=env_for(td)
        deny=Path(td)/"policy.txt"
        deny.write_text(content+"\n")
        env["S3R3_DENYLIST_FILE"]=str(deny)
        (rd/"launched.txt").write_text("all\n")
        p=rd/"out"/spec["arm_id"]/"attempt_1"
        p.mkdir(parents=True)
        rec=t.make_receipt(r,"R7")
        rec["note_extra"]="syntheticword"
        (p/r.RECEIPT_NAME).write_text(json.dumps(rec))
        (p/r.RUN_RECORD_NAME).write_text(json.dumps(t.run_record(r,"R7")))
        a=runner._sh(env,"bundle-partial")
        print("outside match",content==rec["note_extra"],"rc",a.returncode,"hygiene","HYGIENE" in a.stdout,"calls",fake.calls())
