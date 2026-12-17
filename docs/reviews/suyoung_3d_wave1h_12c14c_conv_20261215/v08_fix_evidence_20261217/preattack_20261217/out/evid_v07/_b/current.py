"""Re-run v0.4 synthetic-only controls. Input programs are left untouched."""
import sys
from pathlib import Path
old = Path("docs/reviews/codex_w1h_v04_recheck_evidence_20261216")
mode, = sys.argv[1:]
assert mode in ("probe","boundary")
file=old/(mode+".py")
src=file.read_text(encoding="utf-8")
if mode=="probe":
    before=src.index('                assert rc==0 and pub["check_scope"]')
    after=src.index('        src.write_bytes(orig)',before)
    assert src[before:after].count("assert ")==3
    src=src[:before]+'''                if rc==0:
                    assert pub["check_scope"]=="FULL" and pub["run_stamp_scope"]=="THIS_RUN"
                    assert pub["transport_verdict"]=="GO" and pub["both_go"]==expected==approx
                    assert not pub["tech_reasons"]
                else:
                    assert rc==2 and pub["check_scope"]=="PARTIAL_NPZ_NOT_CHECKED"
'''+src[after:]
else:
    assert src.count('"v0.4"')==1
    src=src.replace('"v0.4"', '"v0.7"')
exec(compile(src, str(file), "exec"),{"__name__":"__main__","__file__":str(file)})
