"""RES-IF1 확인 도구 (`bms-balancing/scripts/reil_c4a_env_gate.py`) 의 합성 자체 시험 — 실환경 (venv · pytest_t · /usr/bin/python3.11 · dpkg) 은 읽지 않는다.

합성 사본 (임시 폴더) 에서 다섯 대상을 하나씩 어긋나게 만들고, 도구가 그 대상을 그 문제 코드로 잡는지 본다 (도구 오류로 걸린 것은 통과로 치지 않는다).
저장소에서는 대조기 · 고정할 기록 파일의 sha 와 요청서 v3 의 SP 문자열만 읽는다 (P 사례).
CLI 의 사전 조건 · x 모드는 모듈의 main() 을 같은 프로세스에서 부르고 production_plan · runtime_facts 를 합성 값으로 바꿔 본다 (실환경을 읽지 않게).

usage: /usr/bin/python3.11 -I -B selftest_env_gate.py <gate.py> [--json <out.json>]   rc 0 = 모든 사례 통과 · 1 = 실패 사례 있음
"""
import base64
import csv
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import sys
import tempfile
import traceback
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]
B = REPO / "bms-balancing"
CHECKER = B / "scripts/reil_c4_env_reseal_check.py"
REQ_V3 = B / "docs/REIL_C4_ENV_RESEAL_REQUEST_v3_20261130.md"
INTERP_BYTES = b"\x7fELF fake interpreter for the synthetic world\n" * 7


def sha(b):
    return hashlib.sha256(b).hexdigest()


def rh(b):
    return "sha256=" + base64.urlsafe_b64encode(hashlib.sha256(b).digest()).rstrip(b"=").decode()


def write(p, b):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b)


def rec_bytes(rows, nl="\n"):
    out = []
    for r in rows:
        buf = io.StringIO()
        csv.writer(buf, lineterminator="").writerow(r)
        out.append(buf.getvalue() + nl)
    return "".join(out).encode("utf-8")


def normalize(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def load_gate(path):
    spec = importlib.util.spec_from_file_location("c4a_env_gate_under_test", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class World:
    """합성 세계 — 저장소 기록 (E · 봉인) · venv · pytest_t · interpreter · dpkg status · libc 값."""

    def __init__(self, tmp):
        self.t = tmp
        self.repo = tmp / "repo"
        self.E = self.repo / "bms-balancing/evidence/reil_c4_env_20261124"
        self.N = self.repo / "bms-balancing/reil_c6_rebuild_20261124"
        self.venv = tmp / "sp/reil_env18/venv"
        self.site = self.venv / "lib/python3.11/site-packages"
        self.tgt = tmp / "sp/reil_env18/pytest_t"
        self.interp = tmp / "usr/bin/python3.11"
        self.dpkg = tmp / "var/lib/dpkg/status"
        self.libc = "glibc 9.99"
        self.deb = {"fake-minimal": "1.0-1", "libfake-stdlib": "1.0-1", "fake-venv": "1.0-1"}
        self.recs = {}
        self.patch = {}
        self.pins = {}
        self._build()

    # ── 만들기 ──
    def _dist(self, label, base, di, name, ver, files, nl="\n"):
        meta = f"Metadata-Version: 2.1\nName: {name}\nVersion: {ver}\n\n".encode()
        inst = b"pip\n"
        write(base / di / "METADATA", meta)
        write(base / di / "INSTALLER", inst)
        rows = [(f"{di}/INSTALLER", rh(inst), str(len(inst))), (f"{di}/METADATA", rh(meta), str(len(meta)))]
        for row_path, disk, data, hashed in files:
            write(disk, data)
            rows.append((row_path, rh(data), str(len(data))) if hashed else (row_path, "", ""))
        rows.append((f"{di}/RECORD", "", ""))
        key = f"{normalize(name)}-{ver}.RECORD" if label == "science" else f"{di}.RECORD"
        self.recs[(label, key)] = [rows, nl, base / di]
        self.write_record(label, key)

    def pres(self, label, key):
        return self.E / ("09_records" if label == "science" else "09_test_tool_records") / key

    def write_record(self, label, key, disk=True, preserved=True):
        rows, nl, di = self.recs[(label, key)]
        raw = rec_bytes(rows, nl)
        if disk:
            write(di / "RECORD", raw)
        if preserved:
            write(self.pres(label, key), raw)

    def write_09a(self):
        dists = {}
        for (label, key), (rows, nl, _di) in sorted(self.recs.items()):
            dists[f"{label}/{key}"] = {"new_raw_sha256": sha(rec_bytes(rows, nl)), "hashed_rows_checked": sum(1 for r in rows if r[1])}
        b = (json.dumps({"dists": dists}, sort_keys=True, indent=1) + "\n").encode()
        write(self.E / "09a_records.json", b)
        self.pins["r09a"] = sha(b)

    def _build(self):
        write(self.interp, INTERP_BYTES)
        (self.venv / "bin").mkdir(parents=True)
        os.symlink(self.interp, self.venv / "bin/python")
        s, v, t = self.site, self.venv, self.tgt
        self._dist("science", s, "alpha-1.0.dist-info", "alpha", "1.0", [
            ("alpha/__init__.py", s / "alpha/__init__.py", b"A = 1\n", True),
            ("alpha/__pycache__/__init__.cpython-311.pyc", s / "alpha/__pycache__/__init__.cpython-311.pyc", b"\x00pyc-a", False),
            ("../../../bin/alpha", v / "bin/alpha", b"#!/x/venv/bin/python\nimport alpha\n", True)])
        self._dist("science", s, "about_time-4.2.1.dist-info", "about-time", "4.2.1", [
            ("about_time/__init__.py", s / "about_time/__init__.py", b"T = 1\n", True),
            ("../../../LICENSE", v / "LICENSE", b"about-time LICENSE\n", True)])
        self._dist("science", s, "alive_progress-3.3.0.dist-info", "alive-progress", "3.3.0", [
            ("alive_progress/__init__.py", s / "alive_progress/__init__.py", b"P = 1\n", True),
            ("../../../LICENSE", v / "LICENSE", b"alive-progress LICENSE (owner)\n", True)], nl="\r\n")
        self._dist("test_tools", t, "tool-1.0.dist-info", "tool", "1.0", [
            ("tool/__init__.py", t / "tool/__init__.py", b"X = 1\n", True),
            ("tool/__pycache__/__init__.cpython-311.pyc", t / "tool/__pycache__/__init__.cpython-311.pyc", b"\x00pyc-t", False),
            ("../../bin/tool", t / "bin/tool", b"#!/x/python\nimport tool\n", True)])
        self.write_09a()
        s0 = {"interpreter": {"path": str(self.interp), "sha256": sha(INTERP_BYTES), "size": len(INTERP_BYTES), "libc": self.libc,
                              "is_symlink": False}, "deb": self.deb}
        b = (json.dumps(s0, sort_keys=True, indent=1) + "\n").encode()
        write(self.E / "00_s0_precheck.json", b)
        self.pins["s0"] = sha(b)
        st = []
        for pkg, ver in sorted(self.deb.items()):
            st.append(f"Package: {pkg}\nStatus: install ok installed\nArchitecture: amd64\nVersion: {ver}\n")
        st.append("Package: unrelated\nStatus: install ok installed\nVersion: 9\n")
        write(self.dpkg, "\n".join(st).encode())
        seal = {"a.json": b'{"a": 1}\n', "b.npy": b"\x93NUMPY fake\n", "c.txt": b"c\n"}
        for n, d in seal.items():
            write(self.N / n, d)
        mb = (json.dumps({n: sha(d) for n, d in seal.items()}, sort_keys=True, indent=1) + "\n").encode()
        write(self.N / "MANIFEST.json", mb)
        self.pins["manifest"] = sha(mb)

    # ── 바꾸기 도우미 ──
    def rows(self, label, key):
        return self.recs[(label, key)][0]

    def consistent(self, label, key):
        """디스크 RECORD · 보존 원문 · 09a · 고정 sha 를 함께 맞춘다 (일관된 변조 — 다른 대상이 잡아야 한다)."""
        self.write_record(label, key)
        self.write_09a()

    def plan(self):
        p = {"repo": self.repo, "interp": self.interp, "dpkg_status": self.dpkg, "libc": (lambda v=self.libc: v),
             "venv": self.venv, "target": self.tgt,
             "s0_json": self.E / "00_s0_precheck.json", "s0_sha": self.pins["s0"],
             "r09a": self.E / "09a_records.json", "r09a_sha": self.pins["r09a"],
             "rec_sci": self.E / "09_records", "rec_test": self.E / "09_test_tool_records",
             "seal": self.N, "manifest_sha": self.pins["manifest"],
             "checker": CHECKER, "checker_sha": sha(CHECKER.read_bytes())}
        p.update(self.patch)
        return p


# ── 사례 (세계를 바꾸고 기대를 돌려준다: "OK" 또는 (대상, 문제 코드)) ──

def g_append(p, b):
    with open(p, "ab") as f:
        f.write(b)


def c_intact(w):
    return "OK"


def c_interp_bytes(w):
    g_append(w.interp, b"x")
    return ("interpreter", "INTERP_SHA")


def c_interp_link(w):
    real = w.t / "usr/lib/real-python"
    write(real, INTERP_BYTES)
    w.interp.unlink()
    os.symlink(real, w.interp)
    return ("interpreter", "INTERP_LINK")


def c_venv_python(w):
    other = w.t / "usr/bin/other-python"
    write(other, INTERP_BYTES)
    (w.venv / "bin/python").unlink()
    os.symlink(other, w.venv / "bin/python")
    return ("interpreter", "VENV_PYTHON")


def c_deb_version(w):
    w.dpkg.write_text(w.dpkg.read_text().replace("Version: 1.0-1", "Version: 1.0-2", 1))
    return ("deb", "DEB_VERSION")


def c_deb_not_installed(w):
    t = w.dpkg.read_text()
    w.dpkg.write_text(t.replace("Package: fake-venv\nStatus: install ok installed", "Package: fake-venv\nStatus: deinstall ok config-files"))
    return ("deb", "DEB_NOT_INSTALLED")


def c_deb_missing(w):
    t = w.dpkg.read_text()
    w.dpkg.write_text(re.sub(r"Package: libfake-stdlib\n[^\n]*\n[^\n]*\n[^\n]*\n\n?", "", t))
    return ("deb", "DEB_NOT_INSTALLED")


def c_libc(w):
    w.patch["libc"] = lambda: "glibc 2.40"
    return ("libc", "LIBC")


def c_pin_s0(w):
    g_append(w.E / "00_s0_precheck.json", b" ")
    return ("pins", "PIN_S0")


def c_pin_09a(w):
    g_append(w.E / "09a_records.json", b" ")
    return ("pins", "PIN_09A")


def c_pin_checker(w):
    w.patch["checker_sha"] = "0" * 64
    return ("pins", "PIN_CHECKER")


def c_disk_record(w):
    di = w.recs[("science", "alpha-1.0.RECORD")][2]
    g_append(di / "RECORD", b"alpha/extra.py,sha256=AAAA,1\n")
    return ("records", "REC_DISK_BYTES")


def c_dist_removed(w):
    shutil.rmtree(w.recs[("science", "alpha-1.0.RECORD")][2])
    return ("records", "REC_SET")


def c_dist_extra(w):
    di = w.site / "beta-2.0.dist-info"
    write(di / "METADATA", b"Metadata-Version: 2.1\nName: beta\nVersion: 2.0\n\n")
    write(di / "RECORD", b"beta-2.0.dist-info/METADATA,,\nbeta-2.0.dist-info/RECORD,,\n")
    return ("records", "REC_SET")


def c_dup_identity(w):
    src = w.recs[("science", "alpha-1.0.RECORD")][2]
    shutil.copytree(src, w.site / "Alpha-1.0.dist-info")
    return ("records", "REC_DUP")


def c_preserved_tamper(w):
    g_append(w.pres("science", "alpha-1.0.RECORD"), b"\n")
    return ("records", "REC_PRESERVED_SHA")


def c_test_record_removed(w):
    (w.recs[("test_tools", "tool-1.0.dist-info.RECORD")][2] / "RECORD").unlink()
    return ("records", "REC_DISK_BYTES")


def c_file_changed(w):
    g_append(w.site / "alpha/__init__.py", b"# changed\n")
    return ("installed", "INST_HASH")


def c_file_missing(w):
    (w.site / "about_time/__init__.py").unlink()
    return ("installed", "INST_MISSING")


def c_license(w):
    write(w.venv / "LICENSE", b"about-time LICENSE\n")      # 주인 (alive-progress) 이 아니라 덮인 쪽의 바이트로 돌림
    return ("installed", "INST_HASH")


def c_target_bin(w):
    g_append(w.tgt / "bin/tool", b"# changed\n")
    return ("installed", "INST_HASH")


def c_venv_bin(w):
    g_append(w.venv / "bin/alpha", b"# changed\n")
    return ("installed", "INST_HASH")


def c_pyc_missing(w):
    (w.site / "alpha/__pycache__/__init__.cpython-311.pyc").unlink()
    return ("installed", "INST_HASHLESS_MISSING")


def c_hashless_kind(w):
    write(w.site / "alpha/data.bin", b"data")
    rows = w.rows("science", "alpha-1.0.RECORD")
    rows.insert(-1, ("alpha/data.bin", "", ""))
    w.consistent("science", "alpha-1.0.RECORD")
    return ("installed", "INST_HASHLESS_KIND")


def c_outside_row(w):
    data = b"outside\n"
    write(w.t / "sp/outside.txt", data)
    rows = w.rows("science", "alpha-1.0.RECORD")
    rows.insert(-1, ("../../../../../outside.txt", rh(data), str(len(data))))
    w.consistent("science", "alpha-1.0.RECORD")
    return ("installed", "INST_OUTSIDE")


def c_count(w):
    p = w.E / "09a_records.json"
    j = json.loads(p.read_text())
    j["dists"]["science/alpha-1.0.RECORD"]["hashed_rows_checked"] += 1
    b = (json.dumps(j, sort_keys=True, indent=1) + "\n").encode()
    p.write_bytes(b)
    w.pins["r09a"] = sha(b)
    return ("installed", "INST_COUNT")


def c_listed_symlink(w):
    p = w.site / "alpha/__init__.py"
    real = w.t / "elsewhere/__init__.py"
    write(real, p.read_bytes())
    p.unlink()
    os.symlink(real, p)
    return ("installed", "INST_LINK")


def c_unlisted_site(w):
    write(w.site / "evil.pth", b"import os\n")
    return ("unlisted", "UNLISTED")


def c_unlisted_target(w):
    write(w.tgt / "tool/extra.txt", b"x")
    return ("unlisted", "UNLISTED")


def c_unlisted_link(w):
    os.symlink(w.t / "nowhere", w.site / "dangling.py")
    return ("unlisted", "UNLISTED")


def c_unlisted_dirlink(w):
    real = w.t / "elsewhere/pkgdir"
    write(real / "mod.py", b"x = 1\n")
    os.symlink(real, w.site / "linkedpkg")                  # 디렉터리 링크 — os.walk 가 내려가지 않으므로 그 자체를 RECORD 밖으로 센다
    return ("unlisted", "UNLISTED")


def c_seal_file(w):
    g_append(w.N / "c.txt", b"x")
    return ("seal", "SEAL_FILE_SHA")


def c_seal_manifest(w):
    g_append(w.N / "MANIFEST.json", b" ")
    return ("seal", "SEAL_MANIFEST_SHA")


def c_seal_extra(w):
    write(w.N / "d.txt", b"d")
    return ("seal", "SEAL_SET")


def c_seal_missing(w):
    (w.N / "b.npy").unlink()
    return ("seal", "SEAL_SET")


CASES = [("T00", "그대로 (CRLF RECORD · 설명된 충돌 · target bin 포함)", c_intact),
         ("G01", "interpreter 바이트 변경", c_interp_bytes), ("G02", "interpreter 가 링크", c_interp_link),
         ("G03", "venv python 이 다른 파일", c_venv_python), ("G04", "deb 판 다름", c_deb_version),
         ("G05", "deb 설치 상태 아님", c_deb_not_installed), ("G06", "deb 꾸러미 없음", c_deb_missing),
         ("G07", "libc 다름", c_libc), ("G08", "S0 기록 변조", c_pin_s0), ("G09", "09a 변조", c_pin_09a),
         ("G10", "대조기 sha 다름", c_pin_checker), ("G11", "디스크 RECORD 변경", c_disk_record),
         ("G12", "dist-info 사라짐", c_dist_removed), ("G13", "dist-info 더해짐", c_dist_extra),
         ("G14", "같은 식별의 dist-info 둘", c_dup_identity), ("G15", "보존 원문 변조 (09a 와 다름)", c_preserved_tamper),
         ("G16", "시험 도구 RECORD 없음", c_test_record_removed), ("G17", "설치 파일 바이트 변경", c_file_changed),
         ("G18", "설치 파일 없음", c_file_missing), ("G19", "설명된 충돌 파일이 주인 행과 다름", c_license),
         ("G20", "target bin 변경 (../../bin 대응)", c_target_bin), ("G21", "venv bin wrapper 변경", c_venv_bin),
         ("G22", "해시 없는 pyc 없음", c_pyc_missing), ("G23", "해시 없는 행이 pyc · RECORD 가 아님 (일관 변조)", c_hashless_kind),
         ("G24", "뿌리 밖 행 (일관 변조)", c_outside_row), ("G25", "해시 행 수가 09a 와 다름 (일관 변조)", c_count),
         ("G26", "RECORD 에 있는 파일이 링크", c_listed_symlink), ("G27", "site-packages 에 RECORD 밖 파일", c_unlisted_site),
         ("G28", "pytest_t 에 RECORD 밖 파일", c_unlisted_target), ("G29", "site-packages 에 끊긴 링크", c_unlisted_link),
         ("G30", "봉인 파일 바이트 변경", c_seal_file), ("G31", "MANIFEST 변경", c_seal_manifest),
         ("G32", "봉인 폴더에 더한 파일", c_seal_extra), ("G33", "봉인 파일 없음", c_seal_missing),
         ("G34", "site-packages 에 디렉터리 링크 (dev1 변이 증명이 찾은 빈 곳)", c_unlisted_dirlink)]


def judge(rep, exp):
    checks = rep.get("checks", {}) if isinstance(rep, dict) else {}
    tool_err = sorted(n for n, c in checks.items() for p in c.get("problems", []) if p.get("code") == "TOOL_ERROR")
    if tool_err:
        return False, f"도구 오류: {tool_err}"
    if exp == "OK":
        ok = rep.get("ok") is True and checks and all(c.get("ok") is True for c in checks.values())
        return bool(ok), "ok" if ok else f"ok={rep.get('ok')} · 실패 {[n for n, c in checks.items() if not c.get('ok')]}"
    chk, code = exp
    codes = {p.get("code") for p in checks.get(chk, {}).get("problems", [])}
    ok = rep.get("ok") is False and checks.get(chk, {}).get("ok") is False and code in codes
    return ok, f"{chk}: {sorted(c for c in codes if c)}"


def main():
    gate_path = Path(sys.argv[1]).resolve()
    out_json = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    root = Path(tempfile.mkdtemp(prefix="c4a_gate_selftest_"))
    results = []
    try:
        g = load_gate(gate_path)
        load_err = None
    except Exception:
        g, load_err = None, traceback.format_exc(limit=2)

    def record(cid, desc, ok, note):
        results.append({"id": cid, "desc": desc, "pass": bool(ok), "note": note})
        print(("PASS" if ok else "FAIL"), cid, desc, "—", note)

    for cid, desc, fn in CASES:
        tmp = root / cid
        tmp.mkdir()
        try:
            if g is None:
                raise RuntimeError(f"도구를 불러오지 못함: {load_err}")
            w = World(tmp)
            exp = fn(w)
            rep = g.run(w.plan())
            ok, note = judge(rep, exp)
        except Exception as exc:
            ok, note = False, f"예외 {type(exc).__name__}: {str(exc)[:160]}"
        record(cid, desc, ok, note)

    # ── CLI · 사전 조건 · x 모드 (같은 프로세스 · 실환경 대신 합성 계획) ──
    def cli_case(cid, desc, facts, prepare):
        tmp = root / cid
        tmp.mkdir()
        try:
            if g is None:
                raise RuntimeError("도구를 불러오지 못함")
            w = World(tmp)
            calls = []                                      # rc 2 사례에서는 계획을 만들지도 않아야 한다 (읽기 전에 멈춤 — dev1 변이 증명)
            g.production_plan = lambda repo=None, _w=w: (calls.append(1), _w.plan())[1]
            g.runtime_facts = (lambda f=facts: f)
            out, expect_rc, before = prepare(tmp)
            rc = g.main(["--out", str(out)])
            after = out.read_bytes() if out.exists() else None
            ok = rc == expect_rc and after == before and (expect_rc != 2 or not calls)
            note = f"rc {rc} (기대 {expect_rc}) · 출력 {'그대로' if after == before else '바뀜/생김'} · 계획 호출 {len(calls)}"
        except SystemExit as exc:
            ok, note = False, f"SystemExit {exc.code}"
        except Exception as exc:
            ok, note = False, f"예외 {type(exc).__name__}: {str(exc)[:160]}"
        record(cid, desc, ok, note)

    real_py = "/usr/bin/python3.11"
    cli_case("C01", "-I 없이 부르면 rc 2 · 출력 없음", (0, True, real_py), lambda t: (t / "o.json", 2, None))
    cli_case("C02", "-B 없이 부르면 rc 2 · 출력 없음", (1, False, real_py), lambda t: (t / "o.json", 2, None))
    cli_case("C03", "다른 interpreter 면 rc 2 · 출력 없음", (1, True, "/usr/bin/python3"), lambda t: (t / "o.json", 2, None))

    def existing(t):
        p = t / "exists.json"
        p.write_bytes(b"keep")
        return p, 2, b"keep"
    cli_case("C04", "출력 파일이 이미 있으면 rc 2 · 덮어쓰지 않음", (1, True, real_py), existing)

    tmp = root / "C05"
    tmp.mkdir()
    try:
        w = World(tmp)
        g.production_plan = lambda repo=None, _w=w: _w.plan()
        g.runtime_facts = lambda: (1, True, real_py)
        out = tmp / "new.json"
        rc = g.main(["--out", str(out)])
        rep = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
        ok = rc == 0 and rep.get("ok") is True and rep.get("kind") == "C4A_ENV_GATE"
        note = f"rc {rc} · 보고서 {'있음' if out.exists() else '없음'} · ok={rep.get('ok')}"
    except Exception as exc:
        ok, note = False, f"예외 {type(exc).__name__}: {str(exc)[:160]}"
    record("C05", "합성 계획 · 사전 조건 통과 → rc 0 · 보고서 (x 모드 새 파일)", ok, note)

    tmp = root / "C06"
    tmp.mkdir()
    try:
        w = World(tmp)
        g_append(w.site / "alpha/__init__.py", b"#")
        g.production_plan = lambda repo=None, _w=w: _w.plan()
        g.runtime_facts = lambda: (1, True, real_py)
        out = tmp / "new.json"
        rc = g.main(["--out", str(out)])
        rep = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
        ok = rc == 1 and rep.get("ok") is False
        note = f"rc {rc} · ok={rep.get('ok')}"
    except Exception as exc:
        ok, note = False, f"예외 {type(exc).__name__}: {str(exc)[:160]}"
    record("C06", "어긋남 → rc 1 · 보고서 ok false", ok, note)

    tmp = root / "C07"
    tmp.mkdir()
    try:
        p = tmp / "exists.json"
        p.write_bytes(b"keep")
        try:
            g.write_report(p, {"ok": True})
            ok, note = False, "있는 파일에 썼다"
        except FileExistsError:
            ok = p.read_bytes() == b"keep"
            note = "FileExistsError · 그대로" if ok else "예외는 났으나 내용이 바뀜"
    except Exception as exc:
        ok, note = False, f"예외 {type(exc).__name__}: {str(exc)[:160]}"
    record("C07", "보고서 쓰기는 x 모드 — 있는 파일이면 FileExistsError · 그대로 (dev1 변이 증명이 찾은 빈 곳)", ok, note)

    # ── 실제 고정값 (저장소 기록 · 요청서 문자열 · 이 프로세스의 사실) ──
    try:
        g2 = load_gate(gate_path)                         # 위에서 바꾼 함수가 없는 새 사본
        E = B / "evidence/reil_c4_env_20261124"
        real = {"s0": sha((E / "00_s0_precheck.json").read_bytes()), "r09a": sha((E / "09a_records.json").read_bytes()),
                "checker": sha(CHECKER.read_bytes()), "manifest": sha((B / "reil_c6_rebuild_20261124/MANIFEST.json").read_bytes())}
        ok = g2.PINS == real
        note = "PINS = 기록 파일 sha" if ok else f"PINS {g2.PINS} ≠ {real}"
    except Exception as exc:
        ok, note = False, f"예외 {type(exc).__name__}: {str(exc)[:160]}"
    record("P01", "고정 sha 넷이 지금 저장소 기록과 같음", ok, note)
    try:
        p = g2.production_plan(REPO)
        sp = g2.SP
        want = {"interp": "/usr/bin/python3.11", "dpkg_status": "/var/lib/dpkg/status", "venv": sp + "/reil_env18/venv",
                "target": sp + "/reil_env18/pytest_t", "s0_json": str(E / "00_s0_precheck.json"), "r09a": str(E / "09a_records.json"),
                "rec_sci": str(E / "09_records"), "rec_test": str(E / "09_test_tool_records"),
                "seal": str(B / "reil_c6_rebuild_20261124"), "checker": str(CHECKER)}
        bad = {k: str(p.get(k)) for k, v in want.items() if str(p.get(k)) != v}
        pins_ok = (p["s0_sha"], p["r09a_sha"], p["checker_sha"], p["manifest_sha"]) == (real["s0"], real["r09a"], real["checker"], real["manifest"])
        libc_ok = p["libc"]() == os.confstr("CS_GNU_LIBC_VERSION")
        sp_ok = f"`{sp}`" in REQ_V3.read_text(encoding="utf-8")
        ok = not bad and pins_ok and libc_ok and sp_ok
        note = f"다른 경로 {bad} · pins {pins_ok} · libc {libc_ok} · SP = 요청서 v3 §1-3 {sp_ok}"
    except Exception as exc:
        ok, note = False, f"예외 {type(exc).__name__}: {str(exc)[:160]}"
    record("P02", "실제 계획의 경로 · 고정값 · libc 출처 · SP 문자열", ok, note)
    try:
        f = g2.runtime_facts()
        ok = tuple(f) == (sys.flags.isolated, sys.dont_write_bytecode, sys.executable)
        note = f"{f}"
    except Exception as exc:
        ok, note = False, f"예외 {type(exc).__name__}: {str(exc)[:160]}"
    record("P03", "runtime_facts 는 이 프로세스의 실제 값", ok, note)

    n_pass = sum(r["pass"] for r in results)
    summary = {"gate": str(gate_path), "gate_sha256": sha(gate_path.read_bytes()) if gate_path.exists() else None,
               "selftest_sha256": sha(HERE.read_bytes()), "cases": len(results), "pass": n_pass, "results": results}
    print(f"== {n_pass} / {len(results)} 통과")
    if out_json:
        with open(out_json, "x", encoding="utf-8") as fh:
            json.dump(summary, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
    shutil.rmtree(root, ignore_errors=True)
    return 0 if n_pass == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
