"""REIL C4-A 착수 전 필수 읽기 전용 환경 확인 (RES-IF1 · fail-closed).

근거: `bms-balancing/docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md` 의 덧붙임 (2026-12-07 · 원장 §148 · §149).
C4-A 의 b1 · b2 · c 를 실행하기 직전마다 (세션 기계가 다시 켜진 경우 포함) 한 번 부른다.

- 시스템 `/usr/bin/python3.11 -I -B` 와 stdlib 만으로 읽는다. venv 의 python · pip 실행 0. 쓰기는 `--out` 의 보고서 한 파일 (x 모드) 뿐이다.
- 기대값은 커밋된 기록에서 읽고, 그 기록 파일은 PINS (기록 파일 자체의 sha256) 로 묶는다. 손으로 옮긴 기대값은 없다.
- RECORD 의 식별 · 경로 해석 · 파싱 규칙은 재봉인 대조기 (`scripts/reil_c4_env_reseal_check.py` · PINS 로 고정 · 확인한 바이트를 그대로 실행) 의
  함수를 쓴다 — 요청서 v3 §1-8 · S9a 와 같은 규칙이다.
- 대상: 고정 sha (pins) · interpreter · deb · libc (정정 기록의 1) · RECORD 원문 (2) · 설치 바이트 (3) · RECORD 밖 파일 (4) · 봉인 (5).
  정정 기록보다 엄격한 곳 둘: 해시 없는 행은 pyc · 자기 RECORD 뿐이고 그 파일이 있어야 한다 · RECORD 에 있는 파일이 링크이면 다르다고 본다.
- 하나라도 다르면 rc 1 — C4-A 는 그 단계에 들어가지 않는다 (결속 · 결과 보고서 R4 의 check 인정 무효 · 새 C4-ENV 승인 필요).
  통과시키려고 다시 설치 · 고치기 · 다른 경로로 바꾸는 일은 하지 않는다.

rc: 0 = 모두 같음 · 1 = 다름 · 2 = 사용 오류 (-I · -B · interpreter · 출력 파일이 이미 있음 — 아무것도 읽기 전에 멈춤) ·
    3 = 도구 오류 (검사 안의 TOOL_ERROR 포함 · 보고서에 원문). 0 이 아니면 모두 멈춤이다.
usage: /usr/bin/python3.11 -I -B bms-balancing/scripts/reil_c4a_env_gate.py --out <새 보고서.json>
"""
import argparse
import datetime
import hashlib
import importlib.util
import json
import os
import re
import sys
import time
from pathlib import Path

#: 요청서 v3 §1-3 의 세션 스크래치 (같은 문자열)
SP = "/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad"
INTERP = "/usr/bin/python3.11"
#: 기록 파일 자체의 sha256 — 원장 §146 · §149 의 기록
PINS = {"s0": "c213840f2abe09f2d63c7453b8d07847fcb8a9478a82715ec74cd695997cc05c",        # evidence/reil_c4_env_20261124/00_s0_precheck.json
        "r09a": "73fad19d03d8129cc7fd603461e1812e7c06977e575a8a369cc9dcaa468548c0",      # evidence/reil_c4_env_20261124/09a_records.json
        "checker": "b7458055261fe0f67df9a95957dc30c85264abe73465f7bb027f57e59735e787",   # scripts/reil_c4_env_reseal_check.py (v3)
        "manifest": "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e"}  # reil_c6_rebuild_20261124/MANIFEST.json
MAX_LIST = 50
_PYC = re.compile(r"(?:.*/)?__pycache__/[^/]+\.pyc")


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def add(P, code, msg):
    P.append({"code": code, "msg": msg})


def production_plan(repo=None):
    repo = Path(repo) if repo is not None else Path(__file__).resolve().parents[2]
    B = repo / "bms-balancing"
    E = B / "evidence/reil_c4_env_20261124"
    return {"repo": repo, "interp": Path(INTERP), "dpkg_status": Path("/var/lib/dpkg/status"),
            "libc": lambda: os.confstr("CS_GNU_LIBC_VERSION"),
            "venv": Path(SP) / "reil_env18/venv", "target": Path(SP) / "reil_env18/pytest_t",
            "s0_json": E / "00_s0_precheck.json", "s0_sha": PINS["s0"], "r09a": E / "09a_records.json", "r09a_sha": PINS["r09a"],
            "rec_sci": E / "09_records", "rec_test": E / "09_test_tool_records",
            "seal": B / "reil_c6_rebuild_20261124", "manifest_sha": PINS["manifest"],
            "checker": B / "scripts/reil_c4_env_reseal_check.py", "checker_sha": PINS["checker"]}


def runtime_facts():
    return (sys.flags.isolated, sys.dont_write_bytecode, sys.executable)


def require_runtime(isolated, dont_write_bytecode, executable):
    bad = []
    if not isolated:
        bad.append("-I 아님")
    if not dont_write_bytecode:
        bad.append("-B 아님")
    if os.path.realpath(executable or "") != INTERP:
        bad.append(f"interpreter 가 {INTERP} 가 아님 ({executable})")
    return " · ".join(bad) or None


# ── 읽기 (판정 없음) ──

def _load_checker(path, src):
    name = "c4a_gate_reseal_checker"
    spec = importlib.util.spec_from_loader(name, loader=None)
    m = importlib.util.module_from_spec(spec)
    m.__file__ = str(path)
    sys.modules[name] = m
    exec(compile(src, str(path), "exec"), m.__dict__)          # 고정 sha 와 같은 바이트만 실행한다 (읽은 바이트 그대로)
    return m


def parse_dpkg(text):
    out, cur = [], {}
    for line in text.splitlines():
        if not line.strip():
            if cur:
                out.append(cur)
            cur = {}
        elif not line[0].isspace() and ":" in line:
            k, v = line.split(":", 1)
            cur[k.strip()] = v.strip()
    if cur:
        out.append(cur)
    return out


def gather(plan):
    ctx = {"bytes": {}, "s0": None, "r09a": None, "ck": None, "groups": [], "info": {}, "errors": {}}
    for k in ("s0_json", "r09a", "checker"):
        try:
            ctx["bytes"][k] = Path(plan[k]).read_bytes()
        except OSError as exc:
            ctx["errors"][k] = repr(exc)
    for k, dst in (("s0_json", "s0"), ("r09a", "r09a")):
        try:
            ctx[dst] = json.loads(ctx["bytes"][k])
        except Exception as exc:
            ctx["errors"][dst] = repr(exc)
    src = ctx["bytes"].get("checker")
    if src is not None and sha_bytes(src) == plan["checker_sha"]:
        ctx["ck"] = _load_checker(plan["checker"], src)
    ck = ctx["ck"]
    venv, target = Path(plan["venv"]), Path(plan["target"])
    for label, kind, base, root, rec_dir in (("science", "venv", venv / "lib/python3.11/site-packages", venv, Path(plan["rec_sci"])),
                                             ("test_tools", "target", target, target, Path(plan["rec_test"]))):
        g = {"label": label, "kind": kind, "base": base, "root": root, "preserved": {}, "disk": {}, "rows": {}, "errors": []}
        try:
            g["preserved"] = {p.name: p.read_bytes() for p in sorted(rec_dir.iterdir()) if p.name.endswith(".RECORD")}
        except OSError as exc:
            g["errors"].append(f"보존 원문 폴더를 읽지 못함: {exc!r}")
        if ck is not None:
            for d in (sorted(base.glob("*.dist-info")) if base.is_dir() else []):
                try:
                    key = ck.metadata_key(d) if label == "science" else f"{d.name}.RECORD"
                except Exception as exc:
                    g["errors"].append(f"{d.name}: 식별을 읽지 못함 ({exc!r})")
                    continue
                g["disk"].setdefault(key, []).append(d)
            g["rows"] = {key: ck.parse_record(raw) for key, raw in g["preserved"].items()}
        if not base.is_dir():
            g["errors"].append(f"폴더 없음: {base}")
        ctx["groups"].append(g)
    return ctx


# ── 판정 ──

def check_pins(plan, ctx):
    P = []
    for k, pin, code in (("s0_json", "s0_sha", "PIN_S0"), ("r09a", "r09a_sha", "PIN_09A"), ("checker", "checker_sha", "PIN_CHECKER")):
        b = ctx["bytes"].get(k)
        if b is None or sha_bytes(b) != plan[pin]:
            add(P, code, f"{plan[k]}: sha {sha_bytes(b) if b is not None else '읽지 못함'} ≠ 고정 {plan[pin]}")  # M:pins
    return P


def check_interpreter(plan, ctx):
    P = []
    s0 = ctx["s0"]
    if not s0:
        add(P, "NO_RECORD", f"S0 기록을 읽지 못함 ({ctx['errors'].get('s0')})")
        return P
    it, interp = s0["interpreter"], Path(plan["interp"])
    if str(interp) != it["path"]:
        add(P, "INTERP_PATH", f"확인 대상 {interp} ≠ 기록 {it['path']}")
    if os.path.islink(interp) != bool(it.get("is_symlink")):
        add(P, "INTERP_LINK", f"{interp}: 링크 여부 {os.path.islink(interp)} ≠ 기록 {it.get('is_symlink')}")  # M:interp-link
    if not interp.is_file():
        add(P, "INTERP_MISSING", f"{interp} 없음")
        return P
    b = interp.read_bytes()
    if len(b) != it["size"] or sha_bytes(b) != it["sha256"]:
        add(P, "INTERP_SHA", f"{interp}: {len(b):,} B · {sha_bytes(b)} ≠ 기록 {it['size']:,} B · {it['sha256']}")  # M:interp-sha
    vp = Path(plan["venv"]) / "bin/python"
    if os.path.realpath(vp) != it["path"]:
        add(P, "VENV_PYTHON", f"{vp} → {os.path.realpath(vp)} ≠ {it['path']}")  # M:venv-python
    ctx["info"]["interpreter"] = {"path": str(interp), "size": len(b), "sha256": sha_bytes(b), "venv_python_realpath": os.path.realpath(vp)}
    return P


def check_deb(plan, ctx):
    P = []
    s0 = ctx["s0"]
    if not s0:
        add(P, "NO_RECORD", "S0 기록을 읽지 못함")
        return P
    stanzas = parse_dpkg(Path(plan["dpkg_status"]).read_text(encoding="utf-8", errors="replace"))
    seen = {}
    for pkg, ver in sorted(s0["deb"].items()):
        inst = [s for s in stanzas if s.get("Package") == pkg and len(s.get("Status", "").split()) == 3
                and s["Status"].split()[2] == "installed"]
        seen[pkg] = [s.get("Version") for s in inst]
        if not inst:
            add(P, "DEB_NOT_INSTALLED", f"{pkg}: 설치된 꾸러미 없음")  # M:deb
        elif len(inst) > 1:
            add(P, "DEB_MULTI", f"{pkg}: 설치된 꾸러미가 {len(inst)} 개")
        elif inst[0].get("Version") != ver:
            add(P, "DEB_VERSION", f"{pkg}: {inst[0].get('Version')} ≠ 기록 {ver}")  # M:deb
    ctx["info"]["deb"] = seen
    return P


def check_libc(plan, ctx):
    P = []
    s0 = ctx["s0"]
    if not s0:
        add(P, "NO_RECORD", "S0 기록을 읽지 못함")
        return P
    v = plan["libc"]()
    if v != s0["interpreter"]["libc"]:
        add(P, "LIBC", f"{v} ≠ 기록 {s0['interpreter']['libc']}")  # M:libc
    ctx["info"]["libc"] = {"observed": v}
    return P


def check_records(plan, ctx):
    P = []
    if ctx["ck"] is None:
        add(P, "NO_CHECKER", "대조기 sha 가 고정값과 달라 쓰지 않는다")
        return P
    r09a = ctx["r09a"]
    if not r09a:
        add(P, "NO_RECORD", f"09a 를 읽지 못함 ({ctx['errors'].get('r09a')})")
        return P
    have = {f"{g['label']}/{k}" for g in ctx["groups"] for k in g["preserved"]}
    if have != set(r09a["dists"]):
        add(P, "REC_09A_SET", f"보존 원문 {len(have)} ≠ 09a {len(r09a['dists'])}")
    info = {}
    for g in ctx["groups"]:
        label = g["label"]
        for e in g["errors"]:
            add(P, "REC_METADATA", f"{label}: {e}")
        for key, dirs in sorted(g["disk"].items()):
            if len(dirs) > 1:
                add(P, "REC_DUP", f"{label}: 같은 식별 {key} 를 내는 dist-info {[d.name for d in dirs]}")  # M:dup
        only_p, only_d = sorted(set(g["preserved"]) - set(g["disk"])), sorted(set(g["disk"]) - set(g["preserved"]))
        if only_p or only_d:
            add(P, "REC_SET", f"{label}: 보존에만 {only_p} · 디스크에만 {only_d}")  # M:recset
        for key, raw in sorted(g["preserved"].items()):
            ent = r09a["dists"].get(f"{label}/{key}")
            if not ent or sha_bytes(raw) != ent["new_raw_sha256"]:
                add(P, "REC_PRESERVED_SHA", f"{label}/{key}: 보존 원문 sha ≠ 09a")  # M:pres09a
            if g["rows"].get(key, ([], [], []))[2]:
                add(P, "REC_PARSE", f"{label}/{key}: {g['rows'][key][2][:3]}")
            dirs = g["disk"].get(key)
            if dirs:
                try:
                    db = (dirs[0] / "RECORD").read_bytes()
                except OSError:
                    db = None
                if db != raw:
                    add(P, "REC_DISK_BYTES", f"{label}/{key}: 디스크 RECORD ≠ 보존 원문 ({dirs[0] / 'RECORD'})")  # M:diskbytes
        info[label] = {"preserved": len(g["preserved"]), "disk": len(g["disk"])}
    ctx["info"]["records"] = info
    return P


def check_installed(plan, ctx):
    P = []
    ck, r09a = ctx["ck"], ctx["r09a"]
    if ck is None or not r09a:
        add(P, "NO_CHECKER" if ck is None else "NO_RECORD", "대조기 또는 09a 없음")
        return P
    total = hashless = nbytes = 0
    used = set()
    for g in ctx["groups"]:
        label, kind, base, root = g["label"], g["kind"], g["base"], g["root"]
        rows_by_key = {k: v[0] for k, v in g["rows"].items()}
        coll = {}
        if label == "science":
            for (key, path), owner in ck.COLLISIONS.items():
                hit = [r for r in rows_by_key.get(owner, []) if r[0] == path]
                if key in rows_by_key and len(hit) == 1:
                    coll[(key, path)] = tuple(hit[0][1:])  # M:collision
        for key, rows in sorted(rows_by_key.items()):
            own = ck.own_distinfo(rows)
            for rel, hsh, size in rows:
                if not hsh:
                    if own and rel == f"{own}/RECORD":
                        continue
                    if not _PYC.fullmatch(rel):
                        add(P, "INST_HASHLESS_KIND", f"{label}/{key}: 해시 없는 행이 pyc · 자기 RECORD 가 아님 — {rel}")  # M:hashless
                        continue
                    p = ck.resolve(kind, base, root, rel)
                    if p is None or not os.path.lexists(p):
                        add(P, "INST_HASHLESS_MISSING", f"{label}/{key}: 해시 없는 행의 파일 없음 — {rel}")  # M:hashless
                    hashless += 1
                    continue
                total += 1
                p = ck.resolve(kind, base, root, rel)
                if p is None:
                    add(P, "INST_OUTSIDE", f"{label}/{key}: 뿌리 밖 — {rel}")  # M:outside
                    continue
                if os.path.islink(p):
                    add(P, "INST_LINK", f"{label}/{key}: 링크 — {rel}")  # M:link
                    continue
                if not p.is_file():
                    add(P, "INST_MISSING", f"{label}/{key}: 없음 — {rel}")  # M:missing
                    continue
                data = p.read_bytes()
                nbytes += len(data)
                want = coll.get((key, rel), (hsh, size))
                if (key, rel) in coll:
                    used.add((key, rel))
                if (ck.record_hash(data), str(len(data))) != tuple(want):
                    add(P, "INST_HASH", f"{label}/{key}: {rel} — 디스크 {ck.record_hash(data)} · {len(data)} ≠ 행 {want[0]} · {want[1]}")  # M:hash
    want_total = sum(d["hashed_rows_checked"] for d in r09a["dists"].values())
    if total != want_total:
        add(P, "INST_COUNT", f"해시 행 {total:,} ≠ 09a {want_total:,}")  # M:count
    if used != set(ck.COLLISIONS):
        add(P, "INST_COLLISION", f"설명된 충돌 쓰임 {sorted(used)} ≠ 선언 {sorted(ck.COLLISIONS)}")
    ctx["info"]["installed"] = {"hashed_rows_checked": total, "expected_from_09a": want_total, "hashless_rows": hashless,
                                "bytes_read": nbytes, "explained_collisions_used": sorted(f"{k} {p}" for k, p in used)}
    return P


def check_unlisted(plan, ctx):
    P = []
    ck = ctx["ck"]
    if ck is None:
        add(P, "NO_CHECKER", "대조기 없음")
        return P
    info = {}
    for g in ctx["groups"]:
        label, kind, base, root = g["label"], g["kind"], g["base"], g["root"]
        cov = {os.path.normpath(x) for x in ck.covered_files(kind, base, root, {k: v[0] for k, v in g["rows"].items()})}
        scan = base if kind == "venv" else root
        unl = []
        for dirpath, dirnames, filenames in os.walk(scan, followlinks=False):
            linked_dirs = [d for d in dirnames if os.path.islink(os.path.join(dirpath, d))]  # M:unlisted-links
            for n in list(filenames) + linked_dirs:
                p = os.path.normpath(os.path.join(dirpath, n))
                if p not in cov:
                    unl.append(os.path.relpath(p, scan))
        if unl:
            add(P, "UNLISTED", f"{label}: RECORD 밖 {len(unl)} — {sorted(unl)[:MAX_LIST]}")  # M:unlisted
        info[label] = {"scanned": str(scan), "count": len(unl), "unlisted": sorted(unl)[:MAX_LIST]}
    ctx["info"]["unlisted"] = info
    return P


def check_seal(plan, ctx):
    P = []
    N = Path(plan["seal"])
    try:
        entries = sorted(os.listdir(N))
    except OSError as exc:
        add(P, "SEAL_SET", f"봉인 폴더를 읽지 못함 ({exc!r})")
        return P
    for e in entries:
        if os.path.islink(N / e) or not (N / e).is_file():
            add(P, "SEAL_NONFILE", f"{e}: 보통 파일이 아님")
    mb = (N / "MANIFEST.json").read_bytes() if (N / "MANIFEST.json").is_file() else None
    if mb is None or sha_bytes(mb) != plan["manifest_sha"]:
        add(P, "SEAL_MANIFEST_SHA", f"MANIFEST sha {sha_bytes(mb) if mb else '없음'} ≠ 고정 {plan['manifest_sha']}")  # M:manifest
    try:
        man = json.loads(mb)
    except Exception as exc:
        add(P, "SEAL_MANIFEST_PARSE", f"MANIFEST 를 읽지 못함 ({exc!r})")
        return P
    if set(entries) != set(man) | {"MANIFEST.json"}:
        add(P, "SEAL_SET", f"봉인 파일 집합 {entries} ≠ MANIFEST 의 {sorted(man)} + MANIFEST.json")  # M:sealset
    for name, v in sorted(man.items()):
        p = N / name
        if not isinstance(v, str) or not p.is_file() or os.path.islink(p) or sha_bytes(p.read_bytes()) != v:
            add(P, "SEAL_FILE_SHA", f"{name}: sha ≠ MANIFEST")  # M:sealfile
    ctx["info"]["seal"] = {"files": len(entries), "manifest_sha256": sha_bytes(mb) if mb else None}
    return P


CHECKS = (("pins", check_pins), ("interpreter", check_interpreter), ("deb", check_deb), ("libc", check_libc),
          ("records", check_records), ("installed", check_installed), ("unlisted", check_unlisted), ("seal", check_seal))


def _utc(ts=None):
    return datetime.datetime.fromtimestamp(time.time() if ts is None else ts, datetime.timezone.utc).isoformat(timespec="milliseconds")


def _boot_utc():
    try:
        for line in Path("/proc/stat").read_text().splitlines():
            if line.startswith("btime "):
                return _utc(int(line.split()[1]))
    except OSError:
        pass
    return None


def run(plan):
    t0, started = time.monotonic(), _utc()
    try:
        ctx = gather(plan)
    except Exception as exc:
        ctx = None
        fatal = f"{type(exc).__name__}: {exc}"
    checks = {}
    for name, fn in CHECKS:
        try:
            if ctx is None:
                raise RuntimeError(f"읽기 단계 실패 — {fatal}")
            P = fn(plan, ctx)
        except Exception as exc:
            P = [{"code": "TOOL_ERROR", "msg": f"{type(exc).__name__}: {exc}"}]
        checks[name] = {"ok": not P, "n_problems": len(P), "problems": P[:MAX_LIST], "info": (ctx or {}).get("info", {}).get(name, {})}
    facts = runtime_facts()
    return {"kind": "C4A_ENV_GATE",
            "basis": "docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md 덧붙임 (RES-IF1 · 원장 §148 · §149)",
            "tool_sha256": sha_bytes(Path(__file__).read_bytes()),
            "started_utc": started, "ended_utc": _utc(), "elapsed_s": round(time.monotonic() - t0, 3),
            "plan": {k: str(v) for k, v in plan.items() if k != "libc"},
            "observed": {"uname_release": os.uname().release, "boot_utc": _boot_utc(),
                         "python": {"isolated": facts[0], "dont_write_bytecode": facts[1], "executable": facts[2]}},
            "checks": checks, "ok": all(c["ok"] for c in checks.values())}


def write_report(out, rep):
    with open(out, "x", encoding="utf-8") as fh:  # M:xmode-open
        json.dump(rep, fh, ensure_ascii=False, sort_keys=True, indent=1)
        fh.write("\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description="REIL C4-A 착수 전 필수 읽기 전용 환경 확인 (RES-IF1)")
    ap.add_argument("--out", required=True, help="새 보고서 경로 (이미 있으면 rc 2)")
    a = ap.parse_args(argv)
    err = require_runtime(*runtime_facts())
    if err:
        print(f"사용 오류: {err}", file=sys.stderr)
        return 2
    out = Path(a.out)
    if os.path.lexists(out):
        print(f"사용 오류: 출력 파일이 이미 있음 — {out}", file=sys.stderr)  # M:xmode
        return 2  # M:xmode
    try:
        rep = run(production_plan())
        tool_err = any(p["code"] == "TOOL_ERROR" for c in rep["checks"].values() for p in c["problems"])
        rc = 0 if rep["ok"] else (3 if tool_err else 1)
    except Exception as exc:
        rep, rc = {"kind": "C4A_ENV_GATE", "ok": False, "tool_error": f"{type(exc).__name__}: {exc}"}, 3
    try:
        write_report(out, rep)
    except FileExistsError:
        print(f"사용 오류: 출력 파일이 이미 있음 — {out}", file=sys.stderr)
        return 2
    for name, c in rep.get("checks", {}).items():
        print(f"{'같음' if c['ok'] else '다름'} {name} · 문제 {c['n_problems']}")
    print(f"== {'통과' if rc == 0 else '멈춤'} (rc {rc}) · 보고서 {out}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
