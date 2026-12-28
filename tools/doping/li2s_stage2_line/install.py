#!/usr/bin/env python3
"""2 단계의 시작 줄을 저장소 (또는 사본) 에 앉힌다 — 틀의 빈칸 (문서 · 계획 · 대상 · 결과 자리 · 지문) 을 채우고 문서의 지문까지 적는다.
   쓰는 법: install_s2.py <나무> <대상 파일 (나무 안 경로)> <계획 해시> <YYYY-MM-DD>"""
import hashlib, os, sys
L = os.path.dirname(os.path.abspath(__file__))
IN = "db/inputs/li2s_cathode_doping_stage0_2026_12_08"
PIN = ["tools/doping/li2s_stage2.py", "tools/doping/li2s_stage1.py", "tools/doping/li2s_stage0_gap.py", "tools/doping/li2s_stage0_refs.py", "tools/doping/li2s_stage0_run.py", "tools/doping/run_li2s_stage0_kgy.sh",
       "tools/doping/watch_li2s_stage0.sh", "tools/doping/li2s_screen.py", "tools/doping/li2s_orbits.py", "tools/cascade/dissolution_energy.py", "tools/cascade/element_effects.py", "tools/sei/build_neb_inputs.py",
       "tools/sei/electronic_class.py", "tools/sei/extract_gap.py", "tools/lib/qe_gpu_runtime.sh", "db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json",
       "db/properties/li2s_cathode_doping_stage2_prereg_2026_12_28.json"]
def install(tree, targets, plan, day):
    sha = lambda p: hashlib.sha256(open(os.path.join(tree, p), "rb").read()).hexdigest()
    us = day.replace("-", "_"); doc = f"kb/projects/li2s_stage2_kgy_line_{us}.md"
    pins = [f'  "{sha(p)}  {p}"' for p in PIN + [targets]] + [f'  "{sha(f"{IN}/{p}")}  $IN/{p}"' for p in ("manifest.json", "pseudo/SHA256SUMS")]
    s = open(L + "/start.tmpl.sh", encoding="utf-8").read()
    for a, b, n in (("@DOC@", doc, 1), ("@PLAN@", plan, 1), ("@TARGETS@", targets, 1), ("@OUTS@", f"db/raw/li2s_cathode_doping_stage2_{us}", 1), ("@PINS@", "\n".join(pins), 1)):
        assert s.count(a) == n, (a, s.count(a)); s = s.replace(a, b)
    open(os.path.join(tree, "tools/doping/li2s_stage2_kgy.sh"), "w", encoding="utf-8").write(s)
    d = open(L + "/doc.tmpl.md", encoding="utf-8").read().replace("@DATE@", day).replace("@TARGETS@", targets).replace("@SHA@", sha("tools/doping/li2s_stage2_kgy.sh"))
    assert "@" not in d.replace("@", "", 0) or all(x not in d for x in ("@DATE@", "@TARGETS@", "@SHA@"))
    os.makedirs(os.path.join(tree, "kb/projects"), exist_ok=True); open(os.path.join(tree, doc), "w", encoding="utf-8").write(d)
    return doc, sha("tools/doping/li2s_stage2_kgy.sh"), len(pins)
if __name__ == "__main__":
    print(*install(*sys.argv[1:5]))
