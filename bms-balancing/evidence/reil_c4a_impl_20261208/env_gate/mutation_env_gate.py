"""RES-IF1 확인 도구의 변이 증명 — 검사 자리를 하나씩 끈 사본마다 합성 자체 시험을 돌려, 시험이 그 변이를 잡는지 본다.

잡힘 = 자체 시험의 실패 사례가 1 개 이상 (rc ≠ 0). 변이 사본은 먼저 컴파일해 본다 (문법 오류로 '잡힌' 것은 무효로 따로 센다).
변이 종류: 판정 함수 전체를 끔 (`return []`) · 사전 조건을 끔 (`return None`) · `# M:<표지>` 가 붙은 줄을 끔 (`pass` · 두 자리는 다른 바꿈).
대조군: 바꾸지 않은 도구는 자체 시험을 모두 통과해야 한다.

usage: /usr/bin/python3.11 -I -B mutation_env_gate.py <gate.py> <selftest.py> <작업 폴더 (새로 만듦)> [--json <out.json>]
rc 0 = 대조군 통과 · 모든 변이가 잡힘 · 무효 0 / 1 = 그 밖
"""
import hashlib
import json
import py_compile
import subprocess
import sys
from pathlib import Path

FUNCS = ["check_pins", "check_interpreter", "check_deb", "check_libc", "check_records", "check_installed", "check_unlisted", "check_seal"]
MARKS = ["interp-link", "interp-sha", "venv-python", "deb", "libc", "dup", "recset", "pres09a", "diskbytes", "collision", "hashless",
         "outside", "link", "missing", "hash", "count", "unlisted-links", "unlisted", "manifest", "sealset", "sealfile", "xmode", "xmode-open"]


def mutate_func(src, fname, ret):
    out, n = [], 0
    for ln in src.split("\n"):
        out.append(ln)
        if ln.startswith(f"def {fname}("):
            out.append(f"    return {ret}")
            n += 1
    if n != 1:
        raise SystemExit(f"함수 {fname} 자리 {n}")
    return "\n".join(out)


def mutate_mark(src, mark):
    lines, n = src.split("\n"), 0
    for i, ln in enumerate(lines):
        if ln.rstrip().endswith(f"# M:{mark}"):
            ind = ln[:len(ln) - len(ln.lstrip())]
            if mark == "unlisted-links":
                lines[i] = ind + "linked_dirs = []"
            elif mark == "xmode-open":
                lines[i] = ln.replace('"x"', '"w"')
            else:
                lines[i] = ind + "pass"
            n += 1
    if n < 1:
        raise SystemExit(f"표지 {mark} 없음")
    return "\n".join(lines), n


def run_selftest(selftest, gate):
    p = subprocess.run(["/usr/bin/python3.11", "-I", "-B", str(selftest), str(gate)], capture_output=True, text=True, timeout=600)
    fails = [ln.split()[1] for ln in p.stdout.splitlines() if ln.startswith("FAIL ")]
    tail = [ln for ln in p.stdout.splitlines() if ln.startswith("== ")]
    return p.returncode, fails, (tail[-1] if tail else p.stderr[-200:])


def main():
    gate, selftest, work = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3])
    out_json = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    work.mkdir(parents=True)
    src = gate.read_text(encoding="utf-8")
    rows = []
    rc0, fails0, tail0 = run_selftest(selftest, gate)
    control_ok = rc0 == 0 and not fails0
    print(("PASS" if control_ok else "FAIL"), "대조군 (바꾸지 않은 도구)", "—", tail0)
    mutants = [(f"F:{f}", mutate_func(src, f, "[]"), 1) for f in FUNCS] + [("F:require_runtime", mutate_func(src, "require_runtime", "None"), 1)]
    for m in MARKS:
        msrc, n = mutate_mark(src, m)
        mutants.append((f"M:{m}", msrc, n))
    for name, msrc, n in mutants:
        mp = work / (name.replace(":", "_") + ".py")
        mp.write_text(msrc, encoding="utf-8")
        try:
            py_compile.compile(str(mp), doraise=True, cfile=str(work / "_compile_check.pyc"))
            valid = True
        except py_compile.PyCompileError:
            valid = False
        rc, fails, tail = run_selftest(selftest, mp) if valid else (None, [], "컴파일 실패")
        caught = valid and rc != 0 and bool(fails)
        rows.append({"mutant": name, "lines_changed": n, "valid": valid, "caught": caught, "failed_cases": fails, "tail": tail,
                     "mutant_sha256": hashlib.sha256(mp.read_bytes()).hexdigest()})
        print(("잡힘" if caught else ("무효" if not valid else "살아남음")), name, f"(바꾼 줄 {n})", "—", fails[:8], tail)
    n_caught = sum(r["caught"] for r in rows)
    n_invalid = sum(not r["valid"] for r in rows)
    summary = {"gate": str(gate), "gate_sha256": hashlib.sha256(gate.read_bytes()).hexdigest(),
               "selftest_sha256": hashlib.sha256(selftest.read_bytes()).hexdigest(),
               "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "control": {"rc": rc0, "failed_cases": fails0, "ok": control_ok}, "mutants": len(rows), "caught": n_caught,
               "invalid": n_invalid, "rows": rows}
    print(f"== 대조군 {'통과' if control_ok else '실패'} · 변이 {n_caught} / {len(rows)} 잡힘 · 무효 {n_invalid}")
    if out_json:
        with open(out_json, "x", encoding="utf-8") as fh:
            json.dump(summary, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
    return 0 if control_ok and n_caught == len(rows) and n_invalid == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
