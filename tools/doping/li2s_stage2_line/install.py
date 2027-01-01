#!/usr/bin/env python3
"""2 단계의 시작 줄을 저장소 (또는 사본) 에 앉힌다 — 틀의 빈칸 (기계 · 묶음 · 계획 · 대상 · 지문) 을 채우고 문서의 지문까지 적는다.
   쓰는 법: install.py <나무> <대상 파일 (나무 안 경로)> <A|B|C> <계획 해시> <YYYY-MM-DD>
   C (장벽) 의 대상 파일은 A · B 를 읽은 뒤에 만든다 (li2s_stage2.py barriers)."""
import hashlib, os, re, sys
L = os.path.dirname(os.path.abspath(__file__))
PIN = [f"tools/doping/{x}" for x in ("li2s_stage2.py", "li2s_stage1.py", "li2s_stage0_gap.py", "li2s_stage0_refs.py", "li2s_stage0_run.py", "run_li2s_stage0_kgy.sh", "watch_li2s_stage0.sh", "li2s_screen.py", "li2s_orbits.py")] + \
      ["tools/cascade/dissolution_energy.py", "tools/cascade/element_effects.py", "tools/sei/build_neb_inputs.py", "tools/sei/electronic_class.py", "tools/sei/extract_gap.py", "tools/lib/qe_gpu_runtime.sh", "tools/zn/zn_collect.py",
       "db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json"]
LAST = [f"db/inputs/li2s_cathode_doping_stage0_2026_12_08/{p}" for p in ("manifest.json", "pseudo/SHA256SUMS")]
MACH = {
    "A": {"MACH": "kgy", "NAME": "li2s_stage2a_kgy.sh", "WHAT": "작은 셀", "TMUX": "li2s_s2a", "RUN": "li2s_s2a_kgy", "CAP": "30", "FREE": "30", "HOURS": "6 – 24",
          "MACHINE": "M=$HOME/lldvar; K=$HOME/work; A=$HOME/apps        # kgy 의 저장소 · 작업 자리 · 프로그램 자리\n"
                     "PY=$A/miniforge3/envs/uma/bin/python; PWX=$A/qe-7.4.1-gpu/bin/pw.x; TAR=$K/gbrv/all_pbe_UPF_v1.5.tar.gz\n"
                     "OTHERS=\"li2s_big li2s_s1 li2s_s2\"; WAIT_FOR=      # 살아 있으면 시작하지 않는 것 (같은 GPU 를 쓰던 우리 줄) · 끝나기를 기다릴 것",
          "PASTE": ("$HOME/lldvar", "$HOME/work")},
    "B": {"MACH": "gabia", "NAME": "li2s_stage2b_gabia.sh", "WHAT": "큰 셀", "TMUX": "li2s_s2b", "RUN": "li2s_s2b_gabia", "CAP": "12", "FREE": "60", "HOURS": "3 – 9",
          "MACHINE": "M=/data/work/repo; K=/data/work; A=/data/apps        # gabia 의 저장소 · 작업 자리 · 프로그램 자리\n"
                     "PY=$A/miniforge3/envs/uma/bin/python; PWX=$A/qe-7.4.1-gpu/bin/pw.x; TAR=$K/pseudo_gbrv/all_pbe_UPF_v1.5.tar.gz\n"
                     "OTHERS=metal; WAIT_FOR=ocheck      # 살아 있으면 시작하지 않는 것 · 끝나기를 기다릴 것 (B2O3 산소 자리의 확인 — GPU 를 비웠다 채웠다 해서 틈에 끼어들면 안 된다)",
          "PASTE": ("/data/work/repo", "/data/work")},
    "C": {"MACH": "kgy", "NAME": "li2s_stage2c_kgy.sh", "WHAT": "장벽", "TMUX": "li2s_s2c", "RUN": "li2s_s2c_kgy", "CAP": "14", "FREE": "30", "HOURS": "4 – 12",
          "MACHINE": "M=$HOME/lldvar; K=$HOME/work; A=$HOME/apps        # kgy 의 저장소 · 작업 자리 · 프로그램 자리\n"
                     "PY=$A/miniforge3/envs/uma/bin/python; PWX=$A/qe-7.4.1-gpu/bin/pw.x; TAR=$K/gbrv/all_pbe_UPF_v1.5.tar.gz\n"
                     "OTHERS=\"li2s_big li2s_s1 li2s_s2 li2s_s2a\"; WAIT_FOR=      # 살아 있으면 시작하지 않는 것 (같은 GPU 를 쓰던 우리 줄) · 끝나기를 기다릴 것",
          "PASTE": ("$HOME/lldvar", "$HOME/work")},
}


def install(tree, targets, bundle, plan, day):
    sha = lambda p: hashlib.sha256(open(os.path.join(tree, p), "rb").read()).hexdigest()
    m, us = MACH[bundle], day.replace("-", "_")
    doc, sh = f"kb/projects/li2s_stage2{bundle.lower()}_{m['MACH']}_line_{us}.md", "tools/doping/" + m["NAME"]
    v = dict({k: x for k, x in m.items() if k != "PASTE"}, BUNDLE=bundle, PLAN=plan, TARGETS=targets, DOC=doc, DATE=day, REPO=m["PASTE"][0], WORK=m["PASTE"][1], PINS="\n".join(f"{sha(p)}  {p}" for p in PIN + [targets] + LAST))

    def fill(name, out):
        s = open(f"{L}/{name}", encoding="utf-8").read()
        for k, x in v.items():
            s = s.replace(f"@{k}@", x)
        left = re.findall(r"@[A-Z_]+@", s)
        assert not left, (name, left)
        os.makedirs(os.path.dirname(os.path.join(tree, out)), exist_ok=True)
        with open(os.path.join(tree, out), "w", encoding="utf-8") as fh:
            fh.write(s)
    fill("start.tmpl.sh", sh)
    v["SHA"] = sha(sh)
    fill(f"doc_{bundle.lower()}.tmpl.md", doc)
    return doc, v["SHA"], len(v["PINS"].split("\n"))


if __name__ == "__main__":
    print(*install(*sys.argv[1:6]))
