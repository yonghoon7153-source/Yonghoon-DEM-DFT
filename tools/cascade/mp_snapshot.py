#!/usr/bin/env python3
"""mp_snapshot.py — Materials Project 의 공개 자료 (AWS Open Data · 키 없음) 에서 필요한 화학계만 받아 저장소에 두고, 그 뒤의 셈은 접속 없이 한다.

  fetch   --cells ROSTER.json --version 2026-09-28 --out DIR     받기 (pyarrow 가 있는 파이썬 · 표에서 필요한 열만 읽는다 · 1–2 분)
  check   --dir DIR                                              지문 · 판 · 화학계 · 겹침을 본다
  offline --dir DIR -- <명령 …>                                  mp_api 를 쓰는 옛 도구 (interface_reactivity_v2 · esw_grand_potential · sei_product_gaps) 를 이 자료로 돌린다
  --selftest
모듈: Snapshot(DIR).phases('GGA_GGA+U' | 'r2SCAN') → [(조성, 원자당 에너지, 화학식, 껍질 거리)] · .entries(원소들) → pymatgen 엔트리 목록.

왜: 같은 자료를 API 로 받으면 사용자의 MP 키와 gabia 가 있어야 하고, 판이 바뀌면 옛 값과 못 견준다. 공개 저장소에는 판마다의 표가 그대로 있다 (11 월 값과 같은 2026-09-28 판).
에너지는 표의 energy_per_atom = MP 의 혼합 · 음이온 보정이 든 값 (API 의 엔트리 에너지와 같다 — 11 월 기록 432 상과 견준다: neutral_recalc.py --selftest).
자료의 허락: Materials Project · CC BY 4.0 (manifest 에 적는다).

⛔ 못 하는 것: 받지 않은 화학계를 물으면 답하지 않고 멈춘다 (빠진 상을 '없다' 로 읽지 않게) · 원자 좌표는 안 받는다 (부피 · 공간군만) · 값을 판정하지 않는다.
"""
import argparse
import hashlib
import io
import itertools
import json
import lzma
import os
import shlex
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request

BUCKET = "materialsproject-build"
THERMO = {"GGA_GGA+U": "GGA_GGA%2BU", "r2SCAN": "r2SCAN"}
COLS = ["material_id", "formula_pretty", "composition", "chemsys", "nsites", "volume", "energy_per_atom", "energy_above_hull", "is_stable", "symmetry"]
GAPS = ["material_id", "formula_pretty", "chemsys", "band_gap", "is_metal", "energy_above_hull", "is_stable", "symmetry", "theoretical"]
LICENSE = "Materials Project (materialsproject.org) · CC BY 4.0 · A. Jain et al., APL Mater. 1, 011002 (2013)"


class RangeFile(io.RawIOBase):
    """공개 S3 파일을 필요한 자리만 읽는다. 읽는 동안 파일이 바뀌면 (ETag 가 다르면) 멈춘다."""

    def __init__(self, key, opener=urllib.request.urlopen):
        self.url, self.open_, self.pos, self.got = f"https://{BUCKET}.s3.amazonaws.com/{urllib.parse.quote(key)}", opener, 0, 0
        h = opener(urllib.request.Request(self.url, method="HEAD"), timeout=60).headers
        self.size, self.etag = int(h["Content-Length"]), h["ETag"]

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, o, w=0):
        self.pos = o if w == 0 else self.pos + o if w == 1 else self.size + o
        return self.pos

    def read(self, n=-1):
        n = min(self.size - self.pos if n is None or n < 0 else n, self.size - self.pos)
        if n <= 0:
            return b""
        q = urllib.request.Request(self.url, headers={"Range": f"bytes={self.pos}-{self.pos + n - 1}", "If-Match": self.etag})
        for left in (2, 1, 0):
            try:
                d = self.open_(q, timeout=120).read()
                break
            except (OSError, ValueError):
                if not left:
                    raise
        if len(d) != n:
            raise OSError(f"받은 길이가 다르다 ({len(d)} ≠ {n})")
        self.pos += n; self.got += n
        return d

    def readinto(self, b):
        d = self.read(len(b)); b[:len(d)] = d
        return len(d)


def keys_under(prefix, opener=urllib.request.urlopen):
    import re
    t = opener(f"https://{BUCKET}.s3.amazonaws.com/?" + urllib.parse.urlencode({"list-type": "2", "prefix": prefix, "max-keys": "1000"}), timeout=60).read().decode()
    if "<IsTruncated>true" in t:
        raise ValueError("파일 목록이 너무 길다")
    return [k for k in re.findall(r"<Key>([^<]*)</Key>", t) if k.endswith(".parquet")]


def subsets(cells):
    """화학계 (원소 묶음) 들의 모든 부분 — 이름은 MP 와 같게 ('Cl-Li-P-S')."""
    return {"-".join(t) for c in cells for i in range(1, len(set(c)) + 1) for t in itertools.combinations(sorted(set(c)), i)}


def rows_of(table, want):
    """열 묶음 (사전) → 우리 화학계의 줄. 부피 · 에너지가 비면 버리지 않고 멈춘다."""
    out = []
    for i, cs in enumerate(table["chemsys"]):
        if cs not in want:
            continue
        r = {k: table[k][i] for k in table}
        comp = {str(k): float(v) for k, v in (r["composition"].items() if isinstance(r["composition"], dict) else r["composition"])}
        if r["energy_per_atom"] is None or not comp or abs(sum(comp.values()) - r["nsites"]) > 1e-6:
            raise ValueError(f"{r['material_id']}: 조성 · 원자 수 · 에너지가 이상하다")
        out.append([r["material_id"], r["formula_pretty"], comp, r["nsites"], r["volume"], r["energy_per_atom"], r["energy_above_hull"], bool(r["is_stable"]), (r["symmetry"] or {}).get("symbol")])
    return sorted(out, key=lambda t: (t[1], t[5], t[0]))


def pack(rows):
    return lzma.compress("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode(), preset=9)


def load(path):
    return [json.loads(x) for x in lzma.decompress(open(path, "rb").read()).decode().splitlines()]


def sums(d):
    return "".join(f"{hashlib.sha256(open(os.path.join(d, n), 'rb').read()).hexdigest()}  {n}\n" for n in sorted(os.listdir(d)) if n != "SHA256SUMS")


def fetch(a):
    import pyarrow.parquet as pq
    if os.path.exists(a.out):
        print(f"⛔ {a.out} 가 이미 있다 — 덮지 않는다")
        return 1
    cells = [sorted(set(c)) for c in json.load(open(a.cells, encoding="utf-8"))["cells"]]
    want = subsets(cells)
    man = {"schema": "mp_snapshot/v1", "database_version": a.version, "bucket": BUCKET, "license": LICENSE, "cells": cells, "n_chemsys": len(want), "files": {}}
    tmp = tempfile.mkdtemp(prefix=".mp_", dir=os.path.dirname(os.path.abspath(a.out)))
    print(f"화학계 {len(cells)} (부분까지 {len(want)}) · 판 {a.version}", flush=True)

    def grab(prefix, cols, name, build):
        ks = keys_under(prefix)
        if not ks:
            raise SystemExit(f"⛔ {prefix} 에 자료가 없다 — 판 이름을 본다")
        rows, src = [], []
        for k in ks:
            f = RangeFile(k); p = pq.ParquetFile(io.BufferedReader(f, 1 << 20)); n = 0
            for g in range(p.metadata.num_row_groups):
                t = p.read_row_group(g, columns=cols).to_pydict(); n += len(t["chemsys"])
                rows += build(t)
            src.append({"key": k, "etag": f.etag, "size": f.size, "rows": n, "read_MB": round(f.got / 1e6, 1)})
        open(os.path.join(tmp, name), "wb").write(pack(rows))
        man["files"][name] = {"rows": len(rows), "source": src}
        print(f"  {name}: {len(rows)} 줄 · 읽은 {sum(s['read_MB'] for s in src)} MB", flush=True)
    for t, enc in THERMO.items():
        grab(f"collections/thermo/version={a.version}/thermo_type={enc}/", COLS, f"thermo_{t}.jsonl.xz", lambda c: rows_of(c, want))
    grab(f"collections/summary/version={a.version}/", GAPS, "gaps.jsonl.xz",
         lambda c: [[c["material_id"][i], c["formula_pretty"][i], c["band_gap"][i], c["is_metal"][i], c["energy_above_hull"][i], c["is_stable"][i], c["symmetry"][i], c["theoretical"][i]]
                    for i, s in enumerate(c["chemsys"]) if s in want])
    open(os.path.join(tmp, "manifest.json"), "w", encoding="utf-8").write(json.dumps(man, ensure_ascii=False, indent=1) + "\n")
    open(os.path.join(tmp, "SHA256SUMS"), "w", encoding="utf-8").write(sums(tmp))
    os.chmod(tmp, 0o755); os.rename(tmp, a.out)
    print("✅ 받았다 —", a.out)
    return 0


class Snapshot:
    def __init__(self, d):
        if open(os.path.join(d, "SHA256SUMS"), encoding="utf-8").read() != sums(d):
            raise ValueError("받아 둔 자료의 지문이 다르다")
        self.d, self.man, self._t = d, json.load(open(os.path.join(d, "manifest.json"), encoding="utf-8")), {}
        self.cells = [frozenset(c) for c in self.man["cells"]]

    def rows(self, thermo):
        if thermo not in self._t:
            p = os.path.join(self.d, f"thermo_{thermo}.jsonl.xz")
            if not os.path.exists(p):
                raise ValueError(f"{thermo} 자료를 안 받았다")
            self._t[thermo] = load(p)
        return self._t[thermo]

    def covered(self, els):
        return any(set(els) <= c for c in self.cells)

    def phases(self, thermo="GGA_GGA+U"):
        return [(r[2], r[5], r[1], r[6]) for r in self.rows(thermo)]

    def entries(self, els, thermo="GGA_GGA+U"):
        """pymatgen 엔트리 — 부피 · 원자 수를 읽는 옛 도구를 위해 좌표 없는 셀 (Cell) 을 붙인다."""
        from pymatgen.core import Composition
        from pymatgen.entries.computed_entries import ComputedEntry
        els = {str(e) for e in els}
        if not self.covered(els):
            raise ValueError(f"받지 않은 화학계다: {'-'.join(sorted(els))}")
        out = []
        for mid, _, comp, n, vol, e, _h, _s, _sg in self.rows(thermo):
            if set(comp) <= els:
                x = ComputedEntry(Composition(comp), e * n, entry_id=f"{mid}-{thermo}", data={"material_id": mid})
                x.structure = Cell(Composition(comp), n, vol)
                out.append(x)
        return out


class Cell:
    """부피와 원자 수만 아는 셀 (좌표 없음 → 공간군은 못 낸다)."""

    def __init__(self, comp, n, vol):
        self.composition, self.num_sites, self.volume = comp, n, vol


class Rester:
    """mp_api.client.MPRester 의 대역 — 받아 둔 자료에서만 답한다."""

    def __init__(self, *_, **__):
        self.S = Snapshot(os.environ["MP_SNAPSHOT_DIR"])
        self.materials = self; self.summary = self

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def get_database_version(self):
        return self.S.man["database_version"].replace("-", ".")            # API 가 답하는 꼴 (2026.09.28)

    def get_entries_in_chemsys(self, elements, additional_criteria=None, **kw):
        if kw or additional_criteria != {"thermo_types": ["GGA_GGA+U"]}:
            raise ValueError("이 대역은 GGA_GGA+U 엔트리만 준다")
        return self.S.entries(elements.split("-") if isinstance(elements, str) else elements)

    def search(self, formula=None, fields=None, **kw):
        import types
        from pymatgen.core import Composition
        if kw or not isinstance(formula, str):
            raise ValueError("이 대역은 화학식 하나의 띠틈만 준다")
        c = Composition(formula)
        if not self.S.covered({e.symbol for e in c.elements}):
            raise ValueError(f"받지 않은 화학계다: {formula}")
        if not hasattr(self, "_g"):
            self._g = {}
            for r in load(os.path.join(self.S.d, "gaps.jsonl.xz")):
                self._g.setdefault(Composition(r[1]).reduced_formula, []).append(r)
        return [types.SimpleNamespace(material_id=r[0], formula_pretty=r[1], band_gap=r[2], is_metal=r[3], energy_above_hull=r[4], is_stable=r[5], symmetry=types.SimpleNamespace(**(r[6] or {})), theoretical=r[7])
                for r in self._g.get(c.reduced_formula, [])]


def offline_env(d, t):
    """mp_api 자리에 대역을 끼운 폴더를 t 아래 만들고, 그것을 앞에 둔 환경을 준다."""
    os.makedirs(os.path.join(t, "stand_in", "mp_api", "client"))
    open(os.path.join(t, "stand_in", "mp_api", "__init__.py"), "w").write("")
    open(os.path.join(t, "stand_in", "mp_api", "client", "__init__.py"), "w", encoding="utf-8").write("from mp_snapshot import Rester as MPRester\n")
    return {**os.environ, "MP_SNAPSHOT_DIR": os.path.abspath(d), "MP_API_KEY": "offline", "PYTHONPATH": os.pathsep.join([os.path.join(t, "stand_in"), os.path.dirname(os.path.abspath(__file__)), os.environ.get("PYTHONPATH", "")])}


def offline(d, cmd):
    """옛 도구를 그대로 부른다 (접속 없음)."""
    with tempfile.TemporaryDirectory() as t:
        return subprocess.run(cmd, env=offline_env(d, t)).returncode


def check(d):
    try:
        S = Snapshot(d)
    except (OSError, ValueError) as e:
        print("⛔", e)
        return 1
    bad = []
    for t in THERMO:
        R = S.rows(t); ids = [r[0] for r in R]
        if len(ids) != len(set(ids)):
            bad.append(f"{t}: 같은 물질이 두 번 있다")
        el = {e for r in R for e in r[2] if len(r[2]) == 1}
        miss = {e for c in S.cells for e in c} - el
        if miss:
            bad.append(f"{t}: 원소 상태가 없는 원소 {sorted(miss)}")
        print(f"  {t}: 물질 {len(R)} · 화학식 {len({r[1] for r in R})} · 껍질 위 {sum(r[7] for r in R)}")
    print(f"  판 {S.man['database_version']} · 화학계 {len(S.cells)} (부분까지 {S.man['n_chemsys']})")
    for b in bad:
        print("⛔", b)
    print("✅ 자료가 성하다" if not bad else "⛔ 빠진 것이 있다")
    return 1 if bad else 0


def selftest():
    bad = []

    def ck(ok, why):
        print(("  ✅ " if ok else "  ⛔ ") + why)
        bad.extend([] if ok else [why])

    def raises(f, *e):
        try:
            f()
        except e or (ValueError, OSError):
            return True
        return False
    ck(subsets([["Li", "S"], ["S", "O"]]) == {"Li", "S", "O", "Li-S", "O-S"}, "부분 화학계 이름이 MP 와 같다 (이름 순)")
    body = bytes(range(256)) * 8

    class Resp:
        def __init__(self, b, h=None):
            self.b, self.headers = b, h or {}

        def read(self):
            return self.b
    calls = []

    def opener(q, timeout=0, cut=False, flaky=[0]):
        if q.get_method() == "HEAD":
            return Resp(b"", {"Content-Length": str(len(body)), "ETag": '"e1"'})
        calls.append((q.get_header("Range"), q.get_header("If-match")))
        a, b = map(int, q.get_header("Range")[6:].split("-"))
        if a == 100 and flaky[0] < 1:
            flaky[0] += 1
            raise OSError("끊김")
        return Resp(body[a:b + 1] if a != 200 else body[a:b])
    f = RangeFile("x/y=1%2B/z", opener)
    ck("%252B" in f.url and f.read(4) == body[:4] and calls[-1] == ("bytes=0-3", '"e1"'), "필요한 자리만 · 같은 판 (ETag) 일 때만 읽는다")
    f.seek(-3, 2); ck(f.read(10) == body[-3:] and f.read() == b"", "끝에서부터 읽기 · 끝을 넘지 않는다")
    f.seek(100); ck(f.read(5) == body[100:105], "한 번 끊겨도 다시 받는다")
    f.seek(200); ck(raises(lambda: f.read(10), OSError), "짧게 오면 멈춘다")
    T = {"material_id": ["a", "b", "c"], "formula_pretty": ["Li2S", "NaCl", "Li"], "composition": [[("Li", 2.0), ("S", 1.0)], [("Na", 1.0), ("Cl", 1.0)], {"Li": 1.0}], "chemsys": ["Li-S", "Cl-Na", "Li"], "nsites": [3, 2, 1],
         "volume": [46.8, 44.0, 20.0], "energy_per_atom": [-4.1, -3.0, -1.9], "energy_above_hull": [0.0, 0.0, 0.0], "is_stable": [True, True, True], "symmetry": [{"symbol": "Fm-3m"}, None, None]}
    R = rows_of(T, {"Li", "S", "Li-S"})
    ck([r[0] for r in R] == ["c", "a"] and R[1][2] == {"Li": 2.0, "S": 1.0} and R[1][8] == "Fm-3m", "우리 화학계의 줄만 고른다")
    ck(raises(lambda: rows_of({**T, "nsites": [4, 2, 1]}, {"Li-S"})) and raises(lambda: rows_of({**T, "energy_per_atom": [None, 1, 1]}, {"Li-S"})), "원자 수가 안 맞거나 에너지가 비면 멈춘다")
    with tempfile.TemporaryDirectory() as t:
        d = os.path.join(t, "s"); os.makedirs(d)
        S0 = ["d", "S", {"S": 1.0}, 1, 25.0, -4.0, 0.0, True, None]
        for n in THERMO:
            open(os.path.join(d, f"thermo_{n}.jsonl.xz"), "wb").write(pack(R + [S0]))
        open(os.path.join(d, "gaps.jsonl.xz"), "wb").write(pack([["a", "Li2S", 3.4, False, 0.0, True, {"symbol": "Fm-3m", "number": 225}, False]]))
        open(os.path.join(d, "manifest.json"), "w", encoding="utf-8").write(json.dumps({"database_version": "2026-09-28", "cells": [["Li", "S"]], "n_chemsys": 3}))
        open(os.path.join(d, "SHA256SUMS"), "w", encoding="utf-8").write(sums(d))
        S = Snapshot(d)
        ck(len(S.phases()) == 3 and S.covered({"Li"}) and not S.covered({"Li", "O"}) and check(d) == 0, "읽기 · 받은 화학계인지 안다")
        ck(raises(lambda: S.phases("HSE")), "안 받은 종류를 물으면 멈춘다")
        try:
            import pymatgen  # noqa: F401
            E = S.entries(["Li", "S"])
            ck(len(E) == 3 and abs(E[1].energy_per_atom + 4.1) < 1e-12 and E[1].structure.volume == 46.8 and raises(lambda: S.entries(["Li", "O"])), "엔트리로 바꿔도 에너지 · 부피가 같다 · 안 받은 화학계는 멈춘다")
            code = ("from mp_api.client import MPRester as M\nwith M('k') as m:\n e=m.get_entries_in_chemsys(['Li','S'],additional_criteria={'thermo_types':['GGA_GGA+U']}); g=m.materials.summary.search(formula='Li2S',fields=['band_gap'])\n"
                    " assert len(e)==3 and g[0].band_gap==3.4 and m.get_database_version()=='2026.09.28'\n"
                    " for bad in (lambda: m.get_entries_in_chemsys(['Li','S']), lambda: m.materials.summary.search(formula='Li2O')):\n"
                    "  try: bad()\n  except ValueError: continue\n  raise SystemExit(9)\n")
            ck(offline(d, [sys.executable, "-B", "-c", code]) == 0, "옛 도구는 mp_api 를 부르는 그대로 이 자료를 받는다 (다른 종류 · 안 받은 화학계는 거부)")
        except ImportError:
            print("  · pymatgen 이 없는 파이썬이라 엔트리 부분은 건너뛴다")
        open(os.path.join(d, "gaps.jsonl.xz"), "ab").write(b"x")
        ck(raises(lambda: Snapshot(d)) and check(d) == 1, "한 글자라도 바뀌면 안 읽는다")
        for name, rows, why in (("겹침", R + [S0, S0], "같은 물질이 겹치면 불통과"), ("빠짐", R, "원소 상태가 빠지면 불통과")):
            q = os.path.join(t, name); os.makedirs(q)
            for n in THERMO:
                open(os.path.join(q, f"thermo_{n}.jsonl.xz"), "wb").write(pack(rows))
            open(os.path.join(q, "manifest.json"), "w").write(json.dumps({"database_version": "v", "cells": [["Li", "S"]], "n_chemsys": 3})); open(os.path.join(q, "SHA256SUMS"), "w").write(sums(q))
            ck(check(q) == 1, why)
    print(f"mp_snapshot 셀프테스트: {'✅ PASS' if not bad else '⛔ ' + str(len(bad)) + ' 건 실패'}")
    return 1 if bad else 0


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "offline":
        if len(sys.argv) < 6 or sys.argv[2] != "--dir" or sys.argv[4] != "--":
            print("쓰는 법: mp_snapshot.py offline --dir DIR -- <명령 …>")
            return 2
        print("+", shlex.join(sys.argv[5:]), file=sys.stderr)
        return offline(sys.argv[3], sys.argv[5:])
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--selftest", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("fetch"); p.add_argument("--cells", required=True); p.add_argument("--version", required=True); p.add_argument("--out", required=True)
    p = sub.add_parser("check"); p.add_argument("--dir", required=True)
    a = ap.parse_args()
    return selftest() if a.selftest else fetch(a) if a.cmd == "fetch" else check(a.dir) if a.cmd == "check" else ap.print_help() or 2


if __name__ == "__main__":
    sys.exit(main())
