"""C2a 기록의 표를 tables/ · run/ 에서 뽑아 마크다운 조각으로 만든다 (손으로 옮기지 않는다). 사용: python -B c2a_report.py <조각 이름|all>
README.md 의 <!-- 표:이름 --> … <!-- /표:이름 --> 사이를 이 조각으로 바꿔 넣는다 (--write). 진단 전용 · 인용 금지."""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
T, R = HERE / "tables", HERE / "run"
DTS, SIGS, PANELS = (1e-4, 1e-3, 1e-2, 0.1, 1.0), (1e-4, 1e-3), ("N0", "N1", "N2")


def js(n):
    return json.loads((T / n).read_text(encoding="utf-8"))


def rd(n):
    with open(T / n, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def meta(step):
    p = R / f"{step}.meta.txt"
    return dict(ln.split(": ", 1) for ln in p.read_text(encoding="utf-8").splitlines() if ": " in ln) if p.exists() else {}


def md(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def dt_(x):
    x = float(x)
    return f"{x * 1e3:g} ms" if x < 0.05 else f"{x:g} s"


def sg_(x):
    return f"{float(x) * 1e3:g} mV"


def hhmm(s):
    return s[11:19] + "Z" if s else "—"


def steps():
    rows = []
    for p in sorted(R.glob("*.meta.txt"), key=lambda p: meta(p.name[: -len(".meta.txt")]).get("start_utc", "")):
        s = p.name[: -len(".meta.txt")]
        m = meta(s)
        cut = "rc" not in m                                   # 끝 기록이 없는 단계 = 내가 끊은 것 (같은 이름의 .note.txt 에 까닭)
        rows.append([f"`{s}`", "끊김" if cut else m["rc"], hhmm(m.get("start_utc")), hhmm(m.get("end_utc")), "—" if cut else f"{float(m['elapsed_s']) / 60:.1f} 분", "—" if cut else f"{float(m['mem_peak_B']) / 1e9:.2f}"])
    return md(["단계", "rc", "시작", "끝", "걸린 시간", "트리 RSS 최대 (10⁹ B)"], rows)


def split_map(panel):
    """(Δt · σ_V) 마다 truth 넷의 분리 · 경계 · 비분리 칸 수 (48 가운데)."""
    M = {(r["truth"], float(r["dt"]), float(r["sigma"])): r for r in rd("split_width_map.csv") if r["panel"] == panel}
    S = {(s["dt"], s["sigma"]): [] for s in ()}
    for s in js("summary.json")["sentences"]:
        if s["panel"] == panel:
            S.setdefault((s["dt"], s["sigma"]), []).append({"pure": "순수", "mixed": "섞임"}[s["kind"]])
    rows = []
    for dt in DTS:
        for sg in SIGS:
            c = [f"{M[(t, dt, sg)]['분리']} · {M[(t, dt, sg)]['경계']} · {M[(t, dt, sg)]['비분리']}" for t in ("s0", "s1", "s0.5", "s0.375")]
            lab = " · ".join(M[(t, dt, sg)]["곱도 안 보임"] for t in ("s0", "s1", "s0.5", "s0.375"))
            cov = min(float(M[(t, dt, sg)]["coverage"]) for t in ("s0", "s1", "s0.5"))
            w = " · ".join(f"{float(M[(t, dt, sg)]['W_s 중앙값의 중앙값']):.2g}" for t in ("s0", "s1", "s0.5"))
            rows.append([dt_(dt), sg_(sg), *c, *([] if panel == "N0" else [lab]), w, f"{cov:.3f}", " · ".join(S.get((dt, sg), [])) or "—"])
    return md(["Δt", "σ_V", "순수 `j₀` (s 0)", "순수 면적 (s 1)", "반반 (s 0.5)", "s 0.375 (문장에 안 씀)", *([] if panel == "N0" else ["'곱도 안 보임' 칸 (같은 차례)"]),
               "분할 폭 W_s 중앙값 (s 0 · 1 · 0.5)", "덮음률 최소", "선 문장"], rows)


def predictions():
    p = js("summary.json")["predictions"]
    out = []
    by1, by2 = p["P1"]["by"], p["P2"]["by"]
    rows = []
    for dt in DTS:
        for sg in SIGS:
            for pn in ("N0", "N1"):
                k = [f"{t}|dt{dt:g}|sv{sg:g}|{pn}" for t in ("s0", "s1")]
                rows.append([dt_(dt), sg_(sg), pn, by1[k[0]][0], f"{by1[k[0]][1]} · {by1[k[1]][1]}", by2[k[0]][0], f"{by2[k[0]][1]} · {by2[k[1]][1]}"])
    out.append(md(["Δt", "σ_V", "판", "C1a '가른다' 칸", "그 가운데 C2a 분리가 아닌 칸 (s 0 · s 1)", "C1a z ≥ 5 칸", "그 가운데 C2a 분리 (s 0 · s 1)"], rows))
    return "\n\n".join(out)


def multistart():
    v = js("summary.json")["multistart"]["by_verdict"]
    names = ("unique_min", "flat_valley", "multimodal", "other")
    rows = []
    for k in ("분리", "경계", "비분리"):
        n = sum(v[k].values())
        rows.append([k, n, *(f"{v[k][a]} ({100 * v[k][a] / max(n, 1):.1f} %)" for a in names)])
    return md(["C2a 판정 (N1)", "실현 수", "하나의 최소 (`unique_min`)", "평평한 골짜기 (`flat_valley`)", "여러 골 (`multimodal`)", "그 밖"], rows)


def multistart_map():
    rows = []
    for r in rd("multistart_map.csv"):
        rows.append([r["truth"], dt_(r["dt"]), sg_(r["sigma"]), r["unique_min"], r["flat_valley"], r["multimodal"], r["other"], f"{100 * float(r['reached_frac']):.1f} %", r["n_near_median"], r["nfev_max"]])
    return md(["truth", "Δt", "σ_V", "하나의 최소", "평평한 골짜기", "여러 골", "그 밖", "도달률", "닿은 시작 수 중앙값", "평가 최대"], rows)


def sentences():
    rows = [[i + 1, s["text"].split(" [")[0], " · ".join(str(x) for x in s["n"]) + " / 48", " · ".join(s["conditions"]) or "—"] for i, s in enumerate(js("summary.json")["sentences"])]
    return md(["#", "문장 (§2-8 ④ 의 꼴 그대로)", "'분리' 칸", "더 붙는 조건"], rows) if rows else "(선 문장 없음)"


def cross():
    rows = []
    ks = [f"C1a {a} × C2a {b}" for a in ("가른다", "경계", "못 가른다") for b in ("분리", "경계", "비분리")]
    for r in rd("c1a_cross.csv"):
        rows.append([r["truth"], dt_(r["dt"]), sg_(r["sigma"]), r["panel"], *(r[k] for k in ks)])
    return md(["truth", "Δt", "σ_V", "판", *ks], rows)


def s11():
    j = [r for r in rd("s11.csv") if float(r["dt"]) == 1e-4 and float(r["sigma"]) == 1e-4]
    rows = []
    for v in ("a", "b"):
        for pn in PANELS:
            x = [r for r in j if r["variant"] == v and r["panel"] == pn]
            w = max(x, key=lambda r: abs(float(r["bias"])))
            big = sorted({r["pulse"] for r in x if float(r["chi2_min"]) > 1})
            rows.append([{"a": "(a) 반경 160 · 1e-10", "b": "(b) 두께 160"}[v], pn, f"{abs(float(w['bias'])):.2g} ({w['truth']} · {w['pulse'].replace('|', ' ')})", f"{max(float(r['chi2_min']) for r in x):.3g}",
                         sum(r["flip"] == "True" for r in x), len(big), " · ".join(b.replace("|", " ") for b in big) or "—"])
    return md(["정밀판", "판", "\\|ŝ − s\\| 최대 (어디)", "χ²_min 최대", "배제 판정 뒤집힘 (36 가운데)", "χ²_min > 1 인 펄스 종류 (12 가운데)", "그 종류"], rows)


def mis():
    if not (T / "mis_map.csv").exists():
        return "(하지 않음)"
    rows = []
    for r in rd("mis_map.csv"):
        rows.append([r["arm"], dt_(r["dt"]), sg_(r["sigma"]), r["panel"], f"{float(r['s_hat 중앙값']):.3f} ({float(r['s_hat q25']):.3f} – {float(r['s_hat q75']):.3f})", f"{float(r['P_hat 중앙값']):.3f}",
                     f"{float(r['chi2/N 중앙값']):.3f}", r["chi2/N > 1.1 칸"], r["순수 면적 (s 1) 을 배제한 칸"], r["순수 j0 (s 0) 를 배제한 칸"], r["둘 다 배제한 칸"]])
    return md(["팔", "Δt", "σ_V", "판", "ŝ (칸 중앙값의 중앙값 · 사분위)", "P̂", "χ²_min / N", "χ²_min / N > 1.1 칸", "순수 면적 배제 칸", "순수 `j₀` 배제 칸", "둘 다 배제 칸"], rows)


FRAG = {"steps": steps, "map_N0": lambda: split_map("N0"), "map_N1": lambda: split_map("N1"), "map_N2": lambda: split_map("N2"), "predictions": predictions, "multistart": multistart,
        "multistart_map": multistart_map, "sentences": sentences, "cross": cross, "s11": s11, "mis": mis}


def write(path: Path) -> list:
    s, done = path.read_text(encoding="utf-8"), []
    for m in re.findall(r"<!-- 표:(\w+) -->", s):
        s = re.sub(rf"(<!-- 표:{m} -->\n).*?(<!-- /표:{m} -->)", lambda k: k.group(1) + FRAG[m]() + "\n" + k.group(2), s, flags=re.S)
        done.append(m)
    path.write_text(s, encoding="utf-8")
    return done


if __name__ == "__main__":
    if sys.argv[1] == "--write":
        print(write(Path(sys.argv[2])))
    else:
        for k in (FRAG if sys.argv[1] == "all" else sys.argv[1:]):
            print(f"## {k}\n{FRAG[k]()}\n")
