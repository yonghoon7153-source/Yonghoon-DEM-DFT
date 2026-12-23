#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DEM 03 2 단계 010 — SCF 가 안 풀려 멈춘 이완 (gbrlx010r1) 을 **멈춘 그 구조에서** 한 번 더 잇는 입력과 이어받기 자리를 만든다.

왜 (2026-12-23): gbrlx010r1 은 48 스텝을 풀고 49 번째 구조의 SCF 가 300 번 안에 안 풀려 멈췄다. 전하밀도는 카드 기준 (1e-8 Ry) 까지
이미 풀려 있었는데, QE 가 이완이 진행될수록 SCF 기준을 스스로 더 조인다 (upscale 기본 100 · 끝에는 1–2e-10 Ry) — 거기서 막혔다.
그래서 (1) 기준을 카드 값에 묶고 (upscale 1) (2) BFGS 이력과 전하밀도를 이어받아 멈춘 구조에서 다시 푼다.

  prepare  --r1 <r1 잡 폴더> --input <새 봉인 입력 폴더> --state <이어받기 자리> --expect-sums <sha256> --expect-pp <sha256>
           r1 이 '미리 아는 그 꼴로' 멈췄는지 다 본 뒤 두 폴더를 만든다 (있으면 check 로 같은지 보고 그대로 쓴다)
  check    (같은 인자) — 만들어 둔 두 폴더가 지금도 r1 에서 나온 그대로인지 (제출 직전 · 두 번째 붙여넣기)
  input    --r1 <r1 폴더 (회수본도 됨)> — 새 입력 글만 표준 출력으로 (회수 뒤 다시 만들어 글자까지 같은지 볼 때 · 이어받기 자리는 안 본다)
  --selftest

바뀌는 입력 줄은 여섯뿐이다 — prefix · outdir · restart_mode (새 줄) · electron_maxstep 300 → 500 · mixing_beta 0.1 → 0.2 (카드 원래 값) ·
upscale (새 줄 · 1.0d0). 좌표는 r1 의 마지막 ATOMIC_POSITIONS (= 멈춘 구조). 나머지 줄은 r1 과 글자까지 같다.

이어받기 자리 (outdir) 에 옮기는 것은 셋뿐이다 — .save/data-file-schema.xml · .save/charge-density.* · .bfgs.
  · .bfgs 는 두 줄만 고친다: scf_iter → 0 · bfgs_iter → 1. 실행기와 판독이 'number of scf cycles' 가 1 부터 하나씩 오르는지를 보기 때문이다.
    bfgs_iter 가 0 이 아니어야 QE 가 이력 (직전 좌표 · 기울기 · 역헤시안) 을 버리지 않는다. 좌표 · 기울기 · 역헤시안 숫자는 그대로다.
  · 파동함수 (.wfc) · 섞기 이력 (.mix) · .update · UPF 는 옮기지 않는다 — 파동함수는 원자 궤도에서 새로 시작하고, UPF 는 실행기가 검증한 것을 쓴다.

이 도구가 못 하는 것: 이어 돌린 이완이 끝까지 풀린다는 보장 · 계산값의 옳고 그름 · 결정이 비준됐는지 (원장은 제출 블록이 찍는다) ·
  제출한 뒤 대기하는 동안 이어받기 자리가 바뀌는 것 (check 는 부를 때만 본다 — 시작 좌표가 바뀌면 판독이 봉인 입력과 달라서 안다) ·
  r1 로그의 전하밀도가 물리적으로 옳은지 (크기와 자리만 본다) · 다른 입계 · 다른 단계 (이름과 스텝 꼴이 010 r1 에 맞춰져 있다).
표준 라이브러리만 쓴다 · Python 3.6 에서 돈다 (ibb 로그인 노드).
"""
import argparse
import hashlib
import io
import json
import math
import os
import re
import shutil
import sys
import tempfile
import xml.etree.ElementTree as ET

TAG_OLD, TAG_NEW = "02_open_relax_r1", "02_open_relax_r2"
STATE_NAME = "state_gbrlx010r2"              # 잡 폴더 (~/work/ibb_jobs/<잡>_<JOBID>) 옆 · 입력의 outdir = ../<이 이름>
R1_REPO_DIR = "db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010r1_433743"   # r1 을 회수하면 들어갈 자리 (manifest 가 가리킨다)
DECISION = "D-2026-12-23-dem-req03-gbrlx010-rerun-r1-amend3-second-continuation"
SETTINGS = {"restart_mode": "'restart'", "electron_maxstep": "500", "mixing_beta": "0.2", "upscale": "1.0d0"}
OLD_LINES = {"prefix": f"    prefix      = '{TAG_OLD}'", "outdir": f"    outdir      = './tmp_{TAG_OLD}'",
             "electron_maxstep": "    electron_maxstep = 300", "mixing_beta": "    mixing_beta  = 0.1", "ion_dynamics": "    ion_dynamics = 'bfgs'"}
NEW_LINES = {"prefix": [f"    prefix      = '{TAG_NEW}'"],
             "outdir": [f"    outdir      = '../{STATE_NAME}'", f"    restart_mode = {SETTINGS['restart_mode']}"],
             "electron_maxstep": [f"    electron_maxstep = {SETTINGS['electron_maxstep']}"],
             "mixing_beta": [f"    mixing_beta  = {SETTINGS['mixing_beta']}"],
             "ion_dynamics": ["    ion_dynamics = 'bfgs'", f"    upscale      = {SETTINGS['upscale']}"]}
BOHR_A = 0.529177210903          # QE 7.4 (CODATA 2018)
NADD = 10                        # QE bfgs 벡터 = 3 N + 셀 9 + 하나
TOL_A = 2e-6                     # 같은 구조로 볼 좌표 차 (출력은 소수 10 자리 · XML 은 전 자리)
OLD_MAXSTEP = 300
MIN_FREE_GB = 10.0               # r1 의 임시 폴더가 6 GB 남짓이었다


class Stop(Exception):
    """멈춰야 하는 까닭 (사람이 읽는 한 줄)."""


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sha_text(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def _need(cond, msg):
    if not cond:
        raise Stop(msg)


def _read(path, what):
    _need(os.path.isfile(path) and not os.path.islink(path), f"{what} 이 없다 (또는 링크) — {os.path.basename(path)}")
    with open(path, encoding="utf-8", errors="strict") as fh:
        return fh.read()


# ── r1 읽기 ───────────────────────────────────────────────────────────────────────────────────────

def read_seal(d, expect_sums=None, expect_pp=None):
    """r1 폴더의 봉인 (SHA256SUMS 에 적힌 세 파일 · PP 목록) 을 다시 재서 확인한다."""
    sums = _read(os.path.join(d, "SHA256SUMS"), "r1 봉인표")
    rows = {}
    for ln in sums.splitlines():
        m = re.fullmatch(r"([0-9a-f]{64})  ([^/\s]+)", ln)
        _need(m, f"r1 SHA256SUMS 줄 형식 ({ln[:50]!r})")
        _need(m.group(2) not in rows, f"r1 SHA256SUMS 에 {m.group(2)} 가 두 번")
        rows[m.group(2)] = m.group(1)
    _need(sorted(rows) == sorted([f"{TAG_OLD}.in", "manifest.json", "R0.txt"]), f"r1 봉인 파일이 셋이 아니다 ({', '.join(sorted(rows))})")
    for fn, h in rows.items():
        _read(os.path.join(d, fn), f"r1 {fn}")
        _need(sha_file(os.path.join(d, fn)) == h, f"r1 {fn} 이 봉인과 다르다")
    pp = _read(os.path.join(d, "PSEUDO_SHA256"), "r1 PSEUDO_SHA256")
    if expect_sums is not None:
        _need(sha_text(sums) == expect_sums, "r1 봉인표 (SHA256SUMS) 가 제출 때 것과 다르다")
    if expect_pp is not None:
        _need(sha_text(pp) == expect_pp, "r1 PSEUDO_SHA256 가 정본 목록과 다르다")
    return sums, pp


def input_rows(txt):
    _need(txt.count("ATOMIC_POSITIONS angstrom\n") == 1 and txt.count("K_POINTS") == 1, "입력의 ATOMIC_POSITIONS · K_POINTS 자리가 하나가 아니다")
    out = []
    for ln in txt.split("ATOMIC_POSITIONS angstrom\n")[1].split("K_POINTS")[0].split("\n"):
        if ln.strip():
            row = _pos_line(ln)
            _need(row, f"입력 좌표 줄 형식 ({ln.strip()[:40]!r})")
            out.append(row)
    return out


def input_cell(txt):
    _need(txt.count("CELL_PARAMETERS angstrom\n") == 1, "입력의 CELL_PARAMETERS 자리가 하나가 아니다")
    cell = [[float(x) for x in ln.split()] for ln in txt.split("CELL_PARAMETERS angstrom\n")[1].split("\n")[:3]]
    _need(all(len(v) == 3 and all(math.isfinite(x) for x in v) for v in cell), "입력 셀을 못 읽는다")
    return cell


def _pos_line(ln):
    t = ln.split()
    if len(t) != 4 or not re.fullmatch(r"[A-Z][a-z]?", t[0]) or not all(re.fullmatch(r"[+-]?\d+\.\d+", x) for x in t[1:]):
        return None
    return t[0], [float(x) for x in t[1:]]


def pos_blocks(text):
    """출력의 ATOMIC_POSITIONS (angstrom) 블록 전부 → [좌표 줄 목록] (블록 뒤에 줄이 더 있어야 끝까지 쓴 블록)."""
    lines, out = text.split("\n"), []
    for i, ln in enumerate(lines):
        if not ln.strip().startswith("ATOMIC_POSITIONS"):
            continue
        _need(re.fullmatch(r"\s*ATOMIC_POSITIONS \(angstrom\)\s*", ln), f"출력 좌표 블록의 단위 ({ln.strip()[:40]!r})")
        rows, j = [], i + 1
        while j < len(lines) and _pos_line(lines[j]):
            rows.append(_pos_line(lines[j]))
            j += 1
        out.append(rows if j < len(lines) - 1 else None)
    return out


def parse_out(text, elements):
    """r1 출력 → 스텝 수 · 마지막 좌표 · BFGS 이력 파일에 들어 있어야 하는 두 수 — 꼴이 다르면 Stop."""
    _need(text.count("Program PWSCF") == 1, f"r1 출력에 'Program PWSCF' 가 {text.count('Program PWSCF')} 번 (한 번이어야)")
    ok = re.findall(r"^ {5}convergence has been achieved in +(\d+) iterations *$", text, re.M)
    bad = re.findall(r"^ {5}convergence NOT achieved after +(\d+) iterations: stopping *$", text, re.M)
    _need(text.count("convergence NOT achieved") == 1 and bad == [str(OLD_MAXSTEP)], f"r1 이 'SCF 가 {OLD_MAXSTEP} 번 안에 안 풀림' 하나로 멈춘 꼴이 아니다")
    end = text.index("convergence NOT achieved")
    tail = text[end:]
    _need("convergence has been achieved" not in tail and "iteration #" not in tail, "r1 출력에 멈춘 뒤의 SCF 가 더 있다")
    _need("bfgs converged" not in text and "bfgs failed" not in text, "r1 출력에 BFGS 끝 줄이 있다")
    n = len(ok)
    _need(n >= 2 and text.count("convergence has been achieved") == n, f"r1 의 수렴한 SCF 수를 못 센다 ({n})")
    cyc = [int(x) for x in re.findall(r"^ {5}number of scf cycles +=\s*(\d+)\s*$", text, re.M)]
    stp = [int(x) for x in re.findall(r"^ {5}number of bfgs steps +=\s*(\d+)\s*$", text, re.M)]
    _need(cyc == list(range(1, n + 1)), "r1 의 'number of scf cycles' 가 1 부터 하나씩 오르지 않는다 (또는 수렴한 SCF 수와 다르다)")
    _need(len(stp) == n, "r1 의 'number of bfgs steps' 줄 수가 스텝 수와 다르다")
    last = text[[m.start() for m in re.finditer(r"^ {5}number of bfgs steps", text, re.M)][-1]:end]
    case = re.findall(r"^ {5}CASE: energy *_new ([<>]) energy *_old\s*$", last, re.M)
    _need(len(case) == 1, f"r1 마지막 스텝의 CASE 줄이 하나가 아니다 ({len(case)})")
    blocks = pos_blocks(text)
    _need(len(blocks) == n, f"r1 좌표 블록 {len(blocks)} 개 ≠ 수렴한 SCF {n}")
    for k, b in enumerate(blocks, 1):
        _need(b is not None and [e for e, _ in b] == elements, f"r1 좌표 블록 {k} 이 덜 쓰였거나 원소 차례가 입력과 다르다")
    ev = re.findall(r"^! +total energy +=\s*(-?\d+\.\d+) Ry\s*$", text, re.M)
    _need(len(ev) == n, f"r1 의 '!  total energy' 줄 {len(ev)} 개 ≠ 수렴한 SCF {n}")
    ngm = re.findall(r"^ {5}Dense +grid: +(\d+) G-vectors", text, re.M)
    _need(len(ngm) == 1, "r1 출력의 'Dense grid … G-vectors' 줄이 하나가 아니다")
    accepted = case[0] == "<"          # QE bfgs: 받아들인 스텝이면 파일을 쓰기 전에 bfgs_iter 를 하나 올린다
    return {"n_scf": n, "last_iters": int(ok[-1]), "printed_bfgs": stp[-1], "accepted": accepted, "file_scf_iter": n,
            "file_bfgs_iter": stp[-1] + (1 if accepted else 0), "blocks": blocks, "last_energy": float(ev[-1]), "ngm": int(ngm[0])}


# ── QE 가 남긴 자리 ───────────────────────────────────────────────────────────────────────────────

def _expand(tok):
    m = re.fullmatch(r"(\d+)\*(\S+)", tok)
    return (int(m.group(1)), m.group(2)) if m else (1, tok)


def load_bfgs(text, nat):
    """QE 7.4 .bfgs (list-directed · 기록 11 개) → 값과 '두 카운터가 있는 줄 번호'. 값 수 = 5 n + n² + 6 − n (n = 3 N + 10)."""
    n = 3 * nat + NADD
    want = 4 * n + n * n + 6
    vals, where = [], {}
    for i, ln in enumerate(text.split("\n")):
        toks = ln.split()
        for t in toks:
            r, v = _expand(t)
            if len(vals) in (2 * n, 2 * n + 1, 2 * n + 2):
                where[len(vals)] = (i, len(toks) == 1 and r == 1)
            vals.extend([v] * r)
    _need(len(vals) == want, f".bfgs 값 {len(vals)} 개 ≠ {want} (원자 {nat} 개 꼴이 아니거나 잘렸다)")
    out = []
    for k, v in enumerate(vals):
        try:
            x = float(v.replace("D", "E").replace("d", "e"))
        except ValueError:
            raise Stop(f".bfgs {k + 1} 번째 값을 못 읽는다 ({v[:30]!r})")
        _need(math.isfinite(x), f".bfgs {k + 1} 번째 값이 유한하지 않다")
        out.append(x)
    ints = {}
    for name, k in (("scf_iter", 2 * n), ("bfgs_iter", 2 * n + 1), ("gdiis_iter", 2 * n + 2), ("tr_min_hit", want - 2)):
        _need(re.fullmatch(r"\d+", vals[k]), f".bfgs {name} 자리가 정수가 아니다 ({vals[k][:20]!r})")
        ints[name] = int(vals[k])
    for k in (2 * n, 2 * n + 1):
        _need(where[k][1], ".bfgs 카운터가 한 줄에 하나씩 있지 않다")
    return {"n": n, "pos": out[:n], "energy": out[2 * n + 3], "nr_step": out[-1], "ints": ints,
            "line_scf": where[2 * n][0], "line_bfgs": where[2 * n + 1][0], "vals": vals}


def reset_bfgs(text, nat):
    """scf_iter → 0 · bfgs_iter → 1 두 줄만 바꾼 글 (줄 길이는 그대로 · 다른 값은 한 글자도 안 바뀐다)."""
    b = load_bfgs(text, nat)
    lines = text.split("\n")
    for i, new in ((b["line_scf"], "0"), (b["line_bfgs"], "1")):
        lines[i] = new.rjust(len(lines[i].rstrip("\r")))
    out = "\n".join(lines)
    c = load_bfgs(out, nat)
    k = {2 * b["n"], 2 * b["n"] + 1}
    _need(c["ints"]["scf_iter"] == 0 and c["ints"]["bfgs_iter"] == 1 and
          all(x == y for i, (x, y) in enumerate(zip(b["vals"], c["vals"])) if i not in k), ".bfgs 카운터 두 줄 밖이 바뀌었다")
    return out


def xml_structure(path):
    """data-file-schema.xml 의 output/atomic_structure → [(원소, Å 좌표)] · 수렴 표시."""
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        raise Stop(f"data-file-schema.xml 을 못 읽는다 ({e})")
    out = root.find("output")
    _need(out is not None, "data-file-schema.xml 에 output 이 없다")
    st = out.findall("atomic_structure")
    _need(len(st) == 1, "data-file-schema.xml 의 output 구조가 하나가 아니다")
    rows = []
    for k, a in enumerate(st[0].findall("atomic_positions/atom"), 1):
        v = [float(x) * BOHR_A for x in (a.text or "").split()]
        _need(a.get("index") == str(k) and len(v) == 3 and all(math.isfinite(x) for x in v), f"data-file-schema.xml 원자 {k} 줄")
        rows.append((re.sub(r"\d+$", "", a.get("name") or ""), v))
    conv = [e.text.strip() for e in out.iter("convergence_achieved") if e.text]
    return rows, conv


def max_dev(a, b):
    return max(abs(x - y) for (_, p), (_, q) in zip(a, b) for x, y in zip(p, q))


def cart(pos, nat, cell):
    return [("X", [sum(pos[3 * i + j] * cell[j][k] for j in range(3)) for k in range(3)]) for i in range(nat)]


def read_state(r1, src):
    """r1 의 임시 폴더 → 옮길 세 파일 (있고 · 온전하고 · 멈춘 구조와 맞는지)."""
    t = os.path.join(r1, f"tmp_{TAG_OLD}")
    _need(os.path.isdir(t), f"r1 의 임시 폴더 tmp_{TAG_OLD} 이 없다 (지웠으면 이 길로 못 잇는다)")
    save = os.path.join(t, f"{TAG_OLD}.save")
    _need(os.path.isdir(save), "r1 의 .save 폴더가 없다")
    rho = sorted(fn for fn in os.listdir(save) if fn.startswith("charge-density."))
    _need(len(rho) == 1 and rho[0] in ("charge-density.dat", "charge-density.hdf5"), f"r1 의 전하밀도 파일이 하나가 아니다 ({', '.join(rho) or '없음'})")
    sz, base = os.path.getsize(os.path.join(save, rho[0])), 28 * src["ngm"]
    _need(base <= sz <= base + 65536, f"r1 의 전하밀도 크기 {sz} B 가 G-벡터 {src['ngm']} 개 꼴 (≈ {base} B) 이 아니다 — 잘렸거나 다른 계산")
    xml = os.path.join(save, "data-file-schema.xml")
    _read(xml, "r1 data-file-schema.xml")
    rows, conv = xml_structure(xml)
    _need([e for e, _ in rows] == src["elements"], "data-file-schema.xml 의 원자 수 · 원소 차례가 입력과 다르다")
    dev_xml = max_dev(rows, src["rows"])
    _need(dev_xml <= TOL_A, f"data-file-schema.xml 의 구조가 멈춘 구조와 {dev_xml:.1e} Å 다르다")
    btxt = _read(os.path.join(t, f"{TAG_OLD}.bfgs"), "r1 BFGS 이력 (.bfgs)")
    b = load_bfgs(btxt, src["nat"])
    _need(b["ints"]["scf_iter"] == src["file_scf_iter"] and b["ints"]["bfgs_iter"] == src["file_bfgs_iter"],
          f".bfgs 카운터 (scf_iter {b['ints']['scf_iter']} · bfgs_iter {b['ints']['bfgs_iter']}) 가 r1 출력에서 나오는 값 "
          f"({src['file_scf_iter']} · {src['file_bfgs_iter']}) 과 다르다 — 다른 때의 이력이다")
    _need(b["ints"]["tr_min_hit"] <= 1, ".bfgs tr_min_hit 가 2 — QE 가 다음 스텝에서 바로 멈추는 이력이다")
    _need(b["nr_step"] > 0, ".bfgs 의 마지막 스텝 길이가 0 이하다")
    ref = [src["start_rows"]] + src["blocks"]                  # 구조 1 … n + 1
    p = cart(b["pos"], src["nat"], src["cell"])
    k = src["n_scf"] - 1
    if src["accepted"]:
        dev_b = max_dev(p, ref[k])
        _need(dev_b <= TOL_A, f".bfgs 의 직전 좌표가 r1 의 {k + 1} 번째 구조와 {dev_b:.1e} Å 다르다")
        _need(abs(b["energy"] - src["last_energy"]) <= 1e-7, ".bfgs 의 직전 에너지가 r1 의 마지막 수렴 SCF 와 다르다")
    else:
        dev_b, k = min((max_dev(p, r), i) for i, r in enumerate(ref[:-1]))
        _need(dev_b <= TOL_A, f".bfgs 의 직전 좌표가 r1 의 어느 구조와도 안 맞는다 (가장 가까운 것 {dev_b:.1e} Å)")
    return {"dir": t, "xml": xml, "rho": os.path.join(save, rho[0]), "rho_name": rho[0], "bfgs_text": btxt, "bfgs": b, "dev_xml": dev_xml,
            "dev_bfgs": dev_b, "bfgs_structure": k + 1, "xml_converged": conv[-1] if conv else "?"}


def read_r1(r1, expect_sums=None, expect_pp=None, need_stop=True):
    """r1 폴더 → 입력 · 출력 · 봉인 (멈춘 꼴 확인까지)."""
    _need(os.path.isdir(r1), f"r1 폴더가 없다 — {os.path.basename(os.path.normpath(r1))}")
    sums, pp = read_seal(r1, expect_sums, expect_pp)
    in_txt = _read(os.path.join(r1, f"{TAG_OLD}.in"), "r1 입력")
    rows0 = input_rows(in_txt)
    nat = re.findall(r"^    nat         = (\d+)$", in_txt, re.M)
    _need(nat == [str(len(rows0))], "r1 입력의 nat 과 좌표 줄 수가 다르다")
    if need_stop:
        _need(not os.path.exists(os.path.join(r1, "running.txt")), "r1 이 아직 도는 표시 (running.txt) 가 있다")
        done = _read(os.path.join(r1, "done.txt"), "r1 done.txt")
        _need(re.match(r"RC=4( |$)", done), f"r1 끝 기록이 RC=4 가 아니다 ({done.strip()[:40]!r})")
        stop = _read(os.path.join(r1, "STOPPED.txt"), "r1 STOPPED.txt")
        _need(stop.startswith(f"STOP {TAG_OLD} rc=4 ") and "SCF 미수렴" in stop, "r1 멈춤 기록이 'SCF 미수렴 (rc 4)' 이 아니다")
        left = [fn for fn in os.listdir(r1) if fn.endswith(".tainted") or fn == f"{TAG_OLD}.receipt"]
        _need(not left, f"r1 폴더에 오염 · 성공 표시가 있다 ({', '.join(left)})")
    outp = os.path.join(r1, f"{TAG_OLD}.out")
    _need(os.path.isfile(outp), "r1 출력이 없다")
    with open(outp, encoding="utf-8", errors="replace") as fh:
        o = parse_out(fh.read(), [e for e, _ in rows0])
    o.update({"in_txt": in_txt, "nat": len(rows0), "elements": [e for e, _ in rows0], "start_rows": rows0, "cell": input_cell(in_txt),
              "rows": o["blocks"][-1], "sums": sums, "pp": pp, "out_sha": sha_file(outp)})
    return o


# ── 만들기 ────────────────────────────────────────────────────────────────────────────────────────

def new_input(src):
    """r1 입력 → 새 입력 (여섯 줄 + 좌표) — 바꾼 자리를 되돌리면 r1 글자 그대로인지까지 본다."""
    out, hit = [], {k: 0 for k in OLD_LINES}
    for ln in src["in_txt"].split("\n"):
        k = [k for k, v in OLD_LINES.items() if v == ln]
        if k:
            hit[k[0]] += 1
            out += NEW_LINES[k[0]]
        else:
            out.append(ln)
    _need(all(v == 1 for v in hit.values()), f"r1 입력에서 바꿀 줄이 한 번씩 있지 않다 ({', '.join(k for k, v in hit.items() if v != 1)})")
    low = src["in_txt"].lower()
    _need("restart_mode" not in low and "upscale" not in low and "startingpot" not in low and "startingwfc" not in low, "r1 입력에 이미 restart · upscale · starting 줄이 있다")
    txt = "\n".join(out)
    head, rest = txt.split("ATOMIC_POSITIONS angstrom\n")
    body = "".join(f"  {e}  {p[0]:.10f}  {p[1]:.10f}  {p[2]:.10f}\n" for e, p in src["rows"])
    txt = head + "ATOMIC_POSITIONS angstrom\n" + body + "K_POINTS" + rest.split("K_POINTS")[1]
    back = txt
    for k, v in OLD_LINES.items():
        back = back.replace("\n".join(NEW_LINES[k]) + "\n", v + "\n")
    h2, r2 = back.split("ATOMIC_POSITIONS angstrom\n")
    h1, r1 = src["in_txt"].split("ATOMIC_POSITIONS angstrom\n")
    _need(h1 == h2 and r1.split("K_POINTS")[1] == r2.split("K_POINTS")[1], "새 입력이 정한 여섯 줄 · 좌표 밖에서 r1 과 다르다")
    _need(max_dev(input_rows(txt), src["rows"]) <= 5.1e-11, "새 입력 좌표가 멈춘 구조와 다르다")
    return txt


def new_manifest(man, src, st, new_in, files):
    """r1 manifest → r2 manifest (상태 하나의 이름 · 부모 · 이어받기 기록 · 두 번째 다시 돌리기)."""
    m = json.loads(json.dumps(man))
    ss = [s for s in m["states"] if s["tag"] == TAG_OLD]
    _need(len(ss) == 1 and ss[0].get("run") == "here" and ss[0]["calc"] == "relax", f"r1 manifest 의 {TAG_OLD} 상태가 하나가 아니다")
    _need((m.get("rerun") or {}).get("count") == 1 and m["rerun"].get("new_tag") == TAG_OLD, "r1 manifest 가 첫 번째 다시 돌리기가 아니다")
    s = ss[0]
    s["tag"] = TAG_NEW
    s["rerun_of"] = {
        "tag": TAG_OLD, "from": R1_REPO_DIR, "in": f"{R1_REPO_DIR}/{TAG_OLD}.in", "in_sha256": sha_text(src["in_txt"]),
        "out": f"{R1_REPO_DIR}/{TAG_OLD}.out", "out_raw_sha256": src["out_sha"],
        "out_note": "ibb 원본의 sha256 — 저장소 회수본은 가린 줄이 있어 redaction_proof.txt 로 잇는다",
        "why": [f"SCF {src['n_scf'] + 1} 번째가 {OLD_MAXSTEP} 번 안에 안 풀림 (rc 4)"],
        "carry": {"carried_block": src["n_scf"], "n_blocks": src["n_scf"], "structure": src["n_scf"] + 1, "source": "마지막 다 쓰인 ATOMIC_POSITIONS = 멈춘 구조",
                  "checks": "Program PWSCF 하나 · 블록마다 원자 수 · 원소 차례 · 단위 angstrom · 유한 · data-file-schema.xml 구조와 2e-6 Å"},
        "mixing_beta": float(SETTINGS["mixing_beta"])}
    s["restart"] = {
        "tool": "tools/wad/gb_relax_rerun2.py", "outdir": f"../{STATE_NAME}",
        "settings": {"restart_mode": "restart", "electron_maxstep": int(SETTINGS["electron_maxstep"]), "mixing_beta": float(SETTINGS["mixing_beta"]), "upscale": 1.0},
        "files": files,
        "bfgs_counters": {"from": {"scf_iter": st["bfgs"]["ints"]["scf_iter"], "bfgs_iter": st["bfgs"]["ints"]["bfgs_iter"]}, "to": {"scf_iter": 0, "bfgs_iter": 1},
                          "why": "출력의 'number of scf cycles' 가 1 부터 오르게 (실행기 · 판독의 확인 줄) · bfgs_iter 1 = 이력을 버리지 않는다 · 좌표 · 기울기 · 역헤시안은 그대로"},
        "bfgs_previous_structure": st["bfgs_structure"], "not_carried": "파동함수 (.wfc) · 섞기 이력 (.mix) · .update · UPF"}
    for p in (m.get("control") or {}).get("pairs", []):
        if p.get("tag") == TAG_OLD:
            p["tag"] = TAG_NEW
    m["rerun"] = {"count": 2, "max": 2, "of": {"dir": R1_REPO_DIR, "manifest_sha256": src["man_sha"], "tag": TAG_OLD},
                  "new_tag": TAG_NEW, "amendment": DECISION, "first": man["rerun"],
                  "rule": "결과 전 개정 3 (12-23) — 010 한 번 더 · 멈춘 구조에서 전하밀도 · BFGS 이력을 이어받는다 · 바꾸는 설정 넷 (restart_mode · upscale 1 · mixing_beta 0.2 · electron_maxstep 500) · "
                          "또 막히면 그 입계 값 없음"}
    m["settings"] = dict(m["settings"], rerun2=f"{TAG_NEW}: restart_mode restart · upscale 1.0 (SCF 기준을 conv_thr 1.0d-8 에 묶음) · mixing_beta 0.2 · electron_maxstep 500 (나머지 줄 그대로)")
    m["decisions"] = list(m["decisions"]) + [DECISION]
    m["chain"] = f"{TAG_NEW} ({TAG_OLD} 가 멈춘 구조에서 이어 돌림 · 전하밀도 · BFGS 이력 이어받기) · " + m.get("chain", "")
    m["r0"] = dict(m.get("r0") or {}, note="r1 의 R0.txt 그대로 (같은 셀 · 컷오프 · k · 장 수 — 배열 크기가 같다)")
    m["input_sha256"] = {f"{TAG_NEW}.in": sha_text(new_in)}
    return m


def build_texts(r1, src, st, files):
    man_p = os.path.join(r1, "manifest.json")
    src["man_sha"] = sha_file(man_p)
    with open(man_p, encoding="utf-8") as fh:
        man = json.load(fh)
    _need(man.get("nat") == src["nat"], "r1 manifest 의 원자 수가 입력과 다르다")
    new_in = new_input(src)
    r0 = _read(os.path.join(r1, "R0.txt"), "r1 R0.txt")
    texts = {f"{TAG_NEW}.in": new_in, "manifest.json": json.dumps(new_manifest(man, src, st, new_in, files), ensure_ascii=False, indent=1) + "\n", "R0.txt": r0}
    texts["SHA256SUMS"] = "".join(f"{sha_text(texts[k])}  {k}\n" for k in (f"{TAG_NEW}.in", "manifest.json", "R0.txt"))
    texts["PSEUDO_SHA256"] = src["pp"]
    return texts


def plan(r1, expect_sums, expect_pp):
    """r1 에서 만들 것 전부 (글 · 옮길 파일 · 바꾼 이력) — 아무것도 쓰지 않는다."""
    src = read_r1(r1, expect_sums, expect_pp)
    st = read_state(r1, src)
    new_b = reset_bfgs(st["bfgs_text"], src["nat"])
    files = [{"name": f"{TAG_NEW}.save/data-file-schema.xml", "sha256": sha_file(st["xml"]), "from": f"tmp_{TAG_OLD}/{TAG_OLD}.save/data-file-schema.xml", "changed": None},
             {"name": f"{TAG_NEW}.save/{st['rho_name']}", "sha256": sha_file(st["rho"]), "from": f"tmp_{TAG_OLD}/{TAG_OLD}.save/{st['rho_name']}", "changed": None},
             {"name": f"{TAG_NEW}.bfgs", "sha256": sha_text(new_b), "from": f"tmp_{TAG_OLD}/{TAG_OLD}.bfgs", "from_sha256": sha_text(st["bfgs_text"]),
              "changed": f"두 줄 — scf_iter {st['bfgs']['ints']['scf_iter']} → 0 · bfgs_iter {st['bfgs']['ints']['bfgs_iter']} → 1"}]
    return {"src": src, "st": st, "bfgs": new_b, "files": files, "texts": build_texts(r1, src, st, files)}


def _where(r1, state):
    want = os.path.join(os.path.dirname(os.path.realpath(r1)), STATE_NAME)
    got = os.path.join(os.path.realpath(os.path.dirname(os.path.abspath(state))), os.path.basename(os.path.normpath(state)))
    _need(got == want, f"이어받기 자리는 r1 잡 폴더 옆의 {STATE_NAME} 이어야 한다 (입력의 outdir 이 거기를 본다)")


def verify(p, inp, state):
    """두 폴더가 plan 이 만든 그대로인지 (파일 목록 · sha256)."""
    for d, what in ((inp, "새 입력"), (state, "이어받기 자리")):
        _need(os.path.isdir(d) and not os.path.islink(d), f"{what} 폴더가 없다")
    have = sorted(os.listdir(inp))
    _need(have == sorted(p["texts"]), f"새 입력 폴더의 파일이 다르다 ({', '.join(have)})")
    for fn, t in p["texts"].items():
        _need(_read(os.path.join(inp, fn), f"새 입력 {fn}") == t, f"새 입력 {fn} 이 지금 r1 에서 만든 것과 다르다")
    got = sorted(os.path.relpath(os.path.join(b, f), state) for b, _, fs in os.walk(state) for f in fs)
    want = sorted([f["name"] for f in p["files"]] + ["STATE.txt"])
    _need(got == want, "이어받기 자리의 파일이 다르다 (이미 한 번 돌았거나 덜 만들어졌다): " + ", ".join(sorted(set(got) ^ set(want)))[:200])
    for f in p["files"]:
        _need(sha_file(os.path.join(state, f["name"])) == f["sha256"], f"이어받기 자리의 {f['name']} 이 바뀌었다")
    _need(_read(os.path.join(state, "STATE.txt"), "STATE.txt") == state_txt(p), "STATE.txt 가 다르다")


def state_txt(p):
    st, src = p["st"], p["src"]
    L = [f"TAG={TAG_NEW}", f"PARENT={TAG_OLD}", f"PARENT_OUT_SHA256={src['out_sha']}", f"INPUT_SUMS_SHA256={sha_text(p['texts']['SHA256SUMS'])}",
         f"STRUCTURE={src['n_scf'] + 1}", f"BFGS_PREVIOUS_STRUCTURE={st['bfgs_structure']}", f"BFGS_COUNTERS={st['bfgs']['ints']['scf_iter']},{st['bfgs']['ints']['bfgs_iter']}->0,1",
         f"LAST_STEP={'accepted' if src['accepted'] else 'rejected'}"]
    return "\n".join(L + [f"FILE {f['sha256']} {f['name']}" for f in p["files"]]) + "\n"


def prepare(r1, inp, state, expect_sums=None, expect_pp=None, say=print):
    _where(r1, state)
    p = plan(r1, expect_sums, expect_pp)
    ex = [os.path.lexists(inp), os.path.lexists(state)]
    if all(ex):
        verify(p, inp, state)
        say("  ✓ 이미 만들어 둔 입력 · 이어받기 자리가 r1 에서 나온 그대로다 — 그대로 쓴다")
        return p
    _need(not any(ex), f"{'새 입력' if ex[0] else '이어받기 자리'} 폴더만 있다 — 덜 만들어진 자국이라 멈춘다")
    fs = os.statvfs(os.path.dirname(os.path.abspath(state)))
    free = fs.f_bavail * fs.f_frsize / 1e9
    _need(free >= MIN_FREE_GB, f"디스크가 {free:.1f} GB 남았다 (임시 파일이 6 GB 남짓 — {MIN_FREE_GB:g} GB 는 있어야)")
    ti, ts = f"{os.path.normpath(inp)}.part.{os.getpid()}", f"{os.path.normpath(state)}.part.{os.getpid()}"
    try:
        os.makedirs(os.path.join(ts, f"{TAG_NEW}.save"))
        os.makedirs(ti)
        shutil.copyfile(p["st"]["xml"], os.path.join(ts, p["files"][0]["name"]))
        shutil.copyfile(p["st"]["rho"], os.path.join(ts, p["files"][1]["name"]))
        for path, t in [(os.path.join(ts, p["files"][2]["name"]), p["bfgs"]), (os.path.join(ts, "STATE.txt"), state_txt(p))] + \
                       [(os.path.join(ti, fn), t) for fn, t in p["texts"].items()]:
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(t)
        verify(p, ti, ts)
        os.rename(ts, os.path.normpath(state))
        os.rename(ti, os.path.normpath(inp))
    finally:
        for d in (ti, ts):
            shutil.rmtree(d, ignore_errors=True)
    verify(p, inp, state)
    say("  ✓ 새 입력 · 이어받기 자리를 만들고 다시 읽어 확인했다")
    return p


def report(p, say=print):
    src, st = p["src"], p["st"]
    say(f"  r1: 스텝 {src['n_scf']} 개를 풀고 {src['n_scf'] + 1} 번째 구조의 SCF 에서 멈춤 — 그 구조에서 잇는다 (원자 {src['nat']} · 구조 파일과 차 {st['dev_xml']:.0e} Å)")
    say(f"  BFGS 이력: 직전 구조 {st['bfgs_structure']} 번째 (차 {st['dev_bfgs']:.0e} Å) · 마지막 스텝 {'받아들임' if src['accepted'] else '물림 (줄 탐색 중)'} · "
        f"카운터 {st['bfgs']['ints']['scf_iter']} · {st['bfgs']['ints']['bfgs_iter']} → 0 · 1 · 나머지 값 그대로")
    say("  바꾼 설정: restart_mode 'restart' · upscale 1.0 (SCF 기준을 1e-8 에 묶음) · mixing_beta 0.1 → 0.2 · electron_maxstep 300 → 500 · 이름 · 임시 폴더")
    say(f"SUMS_SHA256={sha_text(p['texts']['SHA256SUMS'])}")


# ── 자기 시험 ─────────────────────────────────────────────────────────────────────────────────────

def _fake_r1(root, nat=4, n=5, accepted=True, fmt="dat", wrap=0, base=None, name="gbrlx010r1_1"):
    """가짜 r1 잡 폴더 (실제 QE 7.4 가 쓰는 꼴 — 이력 11 기록 · XML · 전하밀도 크기). base = 진짜 r1 봉인 입력 폴더면 그 다섯 파일을 그대로 쓴다."""
    d = os.path.join(root, name)
    w = lambda fn, t: _wr(os.path.join(d, fn), t)
    os.makedirs(os.path.join(d, f"tmp_{TAG_OLD}", f"{TAG_OLD}.save"))
    if base:
        for fn in (f"{TAG_OLD}.in", "manifest.json", "R0.txt", "PSEUDO_SHA256", "SHA256SUMS"):
            shutil.copyfile(os.path.join(base, fn), os.path.join(d, fn))
        txt = _rd(os.path.join(d, f"{TAG_OLD}.in"))
        first, cell = input_rows(txt), input_cell(txt)
        els, nat = [e for e, _ in first], len(first)
    else:
        els = ["Li", "Li", "S", "Cl", "P", "S"][:nat]
        cell = [[6.0, 0.0, 0.0], [-1.0, 5.0, 0.0], [0.0, 0.0, 12.0]]
        first = [(e, [round(0.31 + 0.7 * i, 10), round(0.2 + 0.9 * i, 10), round(2.0 + 1.1 * i, 10)]) for i, e in enumerate(els)]
        w(f"{TAG_OLD}.in",
          f"&CONTROL\n    calculation = 'relax'\n{OLD_LINES['prefix']}\n{OLD_LINES['outdir']}\n    tprnfor     = .true.\n/\n&SYSTEM\n    nat         = {nat}\n/\n"
          f"&ELECTRONS\n    conv_thr     = 1.0d-8\n{OLD_LINES['electron_maxstep']}\n{OLD_LINES['mixing_beta']}\n    mixing_ndim  = 8\n/\n&IONS\n{OLD_LINES['ion_dynamics']}\n/\n"
          "CELL_PARAMETERS angstrom\n" + "".join("  " + "  ".join(f"{x:.10f}" for x in v) + "\n" for v in cell) + "ATOMIC_POSITIONS angstrom\n"
          + "".join(f"  {e}  {p[0]:.10f}  {p[1]:.10f}  {p[2]:.10f}\n" for e, p in first) + "K_POINTS automatic\n  2 3 1 0 0 0\n")
        w("manifest.json", json.dumps({
            "mode": "relax", "nat": nat, "states": [{"tag": "01_gb_relax", "run": "carried", "calc": "relax"},
                                                    {"tag": TAG_OLD, "run": "here", "calc": "relax", "first_scf_from": {"tag": "02_open_relax"}}],
            "control": {"pairs": [{"tag": TAG_OLD}]}, "settings": {"rerun": "r1"}, "decisions": ["D-x"], "chain": "c", "r0": {},
            "rerun": {"count": 1, "max": 1, "new_tag": TAG_OLD}}, ensure_ascii=False, indent=1) + "\n")
        w("R0.txt", "LIMIT_GB=23\nNGPU=3 PER_CARD_GB=16.94\n")
        w("PSEUDO_SHA256", "a" * 64 + "  x.UPF\n")
        w("SHA256SUMS", "".join(f"{sha_file(os.path.join(d, fn))}  {fn}\n" for fn in (f"{TAG_OLD}.in", "manifest.json", "R0.txt")))
    st = [[(e, [round(p[0] + 0.0003 * k * (i % 5 + 1), 10), round(p[1] - 0.0002 * k, 10), round(p[2] + 0.0001 * k * (i % 3), 10)]) for i, (e, p) in enumerate(first)] for k in range(n + 1)]
    ngm = 5000
    out = ["     Program PWSCF v.7.4.1 starts on 20Dec2026", f"     Dense  grid:  {ngm:7d} G-vectors     FFT dimensions: (  45,  45,  80)", ""]
    for k in range(1, n + 1):
        out += ["     convergence has been achieved in  %d iterations" % (20 + k), "", f"!    total energy              =    -{100 + k * 0.001:.8f} Ry", "",
                f"     number of scf cycles    = {k:3d}", f"     number of bfgs steps    = {k - 1:3d}", ""]
        if k > 1:
            out += ["     CASE: energy            _new %s energy            _old" % ("<" if (accepted or k < n) else ">"), ""]
        out += ["", "ATOMIC_POSITIONS (angstrom)"] + [f"{e:<3}   {p[0]:20.10f}{p[1]:20.10f}{p[2]:20.10f}" for e, p in st[k]] + ["", "     iteration #  1     ecut=    52.00 Ry     beta= 0.10"]
    out += [f"     convergence NOT achieved after {OLD_MAXSTEP} iterations: stopping", "", "   JOB DONE."]
    w(f"{TAG_OLD}.out", "\n".join(out) + "\n")
    w("done.txt", "RC=4 WALL_S=100\n")
    w("STOPPED.txt", f"STOP {TAG_OLD} rc=4 (bfgs converged 없음 · SCF 미수렴 — 카드 R1 · 뒤 단계는 안 돌린다)\n")
    N, kp, inv = 3 * nat + NADD, n - 1 if accepted else n - 2, _inv3(cell)
    pos = [sum(p[k] * inv[k][j] for k in range(3)) for _, p in st[kp] for j in range(3)] + [0.0] * NADD
    rec = lambda v: " " + " ".join(f"{x:.17E}" for x in v) if not wrap else "\n".join("  " + "  ".join(f"{x:.16E}" for x in v[i:i + wrap]) for i in range(0, len(v), wrap))
    grad = [0.001 * (i % 7) for i in range(N)]
    hess = [1.0 if i % (N + 1) == 0 else 0.001 for i in range(N * N)]
    fb = n if accepted else n - 1
    w(f"tmp_{TAG_OLD}/{TAG_OLD}.bfgs", "\n".join([rec(pos), rec(grad), f"{n:12d}", f"{fb:12d}", f"{0:12d}", f"  -{100 + (n if accepted else n - 1) * 0.001:.8f}00", rec(pos), rec(grad), rec(hess), f"{0:12d}", "  0.31"]) + "\n")
    bo = lambda p: " ".join(f"{x / BOHR_A:.15E}" for x in p)
    w(f"tmp_{TAG_OLD}/{TAG_OLD}.save/data-file-schema.xml", '<?xml version="1.0"?>\n<q:espresso xmlns:q="u"><step><atomic_structure/></step><output><convergence_info><scf_conv><convergence_achieved>false'
      '</convergence_achieved></scf_conv></convergence_info><atomic_structure nat="%d"><atomic_positions>%s</atomic_positions></atomic_structure></output></q:espresso>\n'
      % (nat, "".join(f'<atom name="{e}" index="{i}">{bo(p)}</atom>' for i, (e, p) in enumerate(st[n], 1))))
    with open(os.path.join(d, f"tmp_{TAG_OLD}", f"{TAG_OLD}.save", f"charge-density.{fmt}"), "wb") as fh:
        fh.write(b"\0" * (28 * ngm + 116))
    for fn in (f"{TAG_OLD}.wfc1", f"{TAG_OLD}.mix1", f"{TAG_OLD}.update"):
        w(f"tmp_{TAG_OLD}/{fn}", "x\n")
    return d


def _inv3(c):
    (a, b, d), (e, f, g), (h, i, j) = c
    det = a * (f * j - g * i) - b * (e * j - g * h) + d * (e * i - f * h)
    return [[(f * j - g * i) / det, (d * i - b * j) / det, (b * g - d * f) / det], [(g * h - e * j) / det, (a * j - d * h) / det, (d * e - a * g) / det],
            [(e * i - f * h) / det, (b * h - a * i) / det, (a * f - b * e) / det]]


def _rd(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def _wr(p, t):
    with open(p, "w", encoding="utf-8", newline="") as fh:
        fh.write(t)


def selftest():
    global MIN_FREE_GB
    keep_free, MIN_FREE_GB = MIN_FREE_GB, 0.0      # 디스크 문턱은 아래에서 따로 본다 (시험 기계의 빈 자리와 무관하게)
    try:
        return _selftest(keep_free)
    finally:
        MIN_FREE_GB = keep_free


def _selftest(free_rule):
    global MIN_FREE_GB
    bad = []

    def chk(name, cond):
        if not cond:
            bad.append(name)
        print(("  ✓ " if cond else "  ✗ ") + name)

    def refuse(name, change, word, **kw):
        with tempfile.TemporaryDirectory() as root:
            r1 = _fake_r1(root, **kw)
            change(r1)
            inp, state = os.path.join(root, "input_r2"), os.path.join(root, STATE_NAME)
            try:
                prepare(r1, inp, state, say=lambda *_: None)
                chk(f"거부: {name}", False)
            except Stop as e:
                chk(f"거부: {name}", word in str(e) and not os.path.exists(inp) and not os.path.exists(state) and not [x for x in os.listdir(root) if ".part." in x])

    def sub(fn, a, b, count=1):
        def f(r1):
            p = os.path.join(r1, fn)
            t = _rd(p)
            assert a in t, (fn, a)
            _wr(p, t.replace(a, b, count))
        return f

    def reseal(r1):
        _wr(os.path.join(r1, "SHA256SUMS"), "".join(f"{sha_file(os.path.join(r1, fn))}  {fn}\n" for fn in (f"{TAG_OLD}.in", "manifest.json", "R0.txt")))

    def edit(fn, f):
        return lambda r1: _wr(os.path.join(r1, fn), f(_rd(os.path.join(r1, fn))))

    T, SV = f"tmp_{TAG_OLD}", f"tmp_{TAG_OLD}/{TAG_OLD}.save"
    for label, kw in (("받아들인 스텝 · dat", {}), ("물린 스텝", {"accepted": False}), ("hdf5 · 줄바꿈 이력 (nvfortran 꼴)", {"fmt": "hdf5", "wrap": 3})):
        with tempfile.TemporaryDirectory() as root:
            r1 = _fake_r1(root, **kw)
            before = {os.path.join(b, f): sha_file(os.path.join(b, f)) for b, _, fs in os.walk(r1) for f in fs}
            inp, state = os.path.join(root, "input_r2"), os.path.join(root, STATE_NAME)
            p = prepare(r1, inp, state, say=lambda *_: None)
            txt, old = _rd(os.path.join(inp, f"{TAG_NEW}.in")), _rd(os.path.join(r1, f"{TAG_OLD}.in"))
            gone = [x for x in old.split("\n") if x not in txt.split("\n") and not _pos_line(x)]
            new = [x for x in txt.split("\n") if x not in old.split("\n") and not _pos_line(x)]
            chk(f"{label}: 바뀐 줄이 정한 여섯뿐", sorted(gone) == sorted([OLD_LINES[k] for k in ("prefix", "outdir", "electron_maxstep", "mixing_beta")]) and
                sorted(new) == sorted(NEW_LINES["prefix"] + NEW_LINES["outdir"] + NEW_LINES["electron_maxstep"] + NEW_LINES["mixing_beta"] + NEW_LINES["ion_dynamics"][1:]))
            chk(f"{label}: 좌표 = r1 의 마지막 블록", max_dev(input_rows(txt), p["src"]["blocks"][-1]) == 0)
            b0, b1 = (load_bfgs(_rd(x), 4) for x in (os.path.join(r1, T, f"{TAG_OLD}.bfgs"), os.path.join(state, f"{TAG_NEW}.bfgs")))
            chk(f"{label}: 이력은 카운터 둘만 바뀜", (b1["ints"]["scf_iter"], b1["ints"]["bfgs_iter"]) == (0, 1) and sum(x != y for x, y in zip(b0["vals"], b1["vals"])) == 2)
            chk(f"{label}: 옮긴 파일은 셋 + STATE", sorted(os.path.relpath(os.path.join(b, f), state) for b, _, fs in os.walk(state) for f in fs) ==
                sorted(["STATE.txt", f"{TAG_NEW}.bfgs", f"{TAG_NEW}.save/data-file-schema.xml", f"{TAG_NEW}.save/charge-density.{kw.get('fmt', 'dat')}"]))
            m = json.loads(_rd(os.path.join(inp, "manifest.json")))
            chk(f"{label}: manifest", m["rerun"]["count"] == 2 and m["states"][1]["tag"] == TAG_NEW and m["states"][1]["first_scf_from"] == {"tag": "02_open_relax"} and
                m["control"]["pairs"][0]["tag"] == TAG_NEW and m["rerun"]["of"]["manifest_sha256"] == sha_file(os.path.join(r1, "manifest.json")) and
                m["states"][1]["rerun_of"]["out_raw_sha256"] == sha_file(os.path.join(r1, f"{TAG_OLD}.out")) and "input_sha256" in m)
            chk(f"{label}: r1 폴더는 그대로", before == {os.path.join(b, f): sha_file(os.path.join(b, f)) for b, _, fs in os.walk(r1) for f in fs})
            snap = {os.path.join(b, f): sha_file(os.path.join(b, f)) for x in (inp, state) for b, _, fs in os.walk(x) for f in fs}
            prepare(r1, inp, state, say=lambda *_: None)
            chk(f"{label}: 두 번째도 같은 것 (다시 안 씀)", snap == {os.path.join(b, f): sha_file(os.path.join(b, f)) for x in (inp, state) for b, _, fs in os.walk(x) for f in fs})
            for name, path, extra in (("돌고 난 자리 (새 파일)", os.path.join(state, f"{TAG_NEW}.wfc1"), True), ("이력이 바뀐 자리", os.path.join(state, f"{TAG_NEW}.bfgs"), False),
                                      ("입력이 바뀐 자리", os.path.join(inp, f"{TAG_NEW}.in"), False)):
                keep = "" if extra else _rd(path)
                _wr(path, keep + "x\n")
                try:
                    prepare(r1, inp, state, say=lambda *_: None)
                    chk(f"{label}: 거부 — {name}", False)
                except Stop:
                    chk(f"{label}: 거부 — {name}", True)
                if extra:
                    os.unlink(path)
                else:
                    _wr(path, keep)
            shutil.rmtree(state)
            try:
                prepare(r1, inp, state, say=lambda *_: None)
                chk(f"{label}: 거부 — 입력만 있음", False)
            except Stop as e:
                chk(f"{label}: 거부 — 입력만 있음", "덜 만들어진" in str(e) and not os.path.exists(state))
    refuse("입력 봉인 다름", sub(f"{TAG_OLD}.in", "conv_thr     = 1.0d-8", "conv_thr     = 1.0d-7"), "봉인과 다르다")
    refuse("done RC 0", sub("done.txt", "RC=4", "RC=0"), "RC=4 가 아니다")
    refuse("멈춘 까닭 다름", sub("STOPPED.txt", "SCF 미수렴", "최대 스텝"), "SCF 미수렴")
    refuse("아직 도는 표시", lambda r1: _wr(os.path.join(r1, "running.txt"), "1 n 2\n"), "running.txt")
    refuse("오염 표지", lambda r1: _wr(os.path.join(r1, f"{TAG_OLD}.tainted"), "x"), "오염")
    refuse("출력 두 번 이어 붙음", sub(f"{TAG_OLD}.out", "     Program PWSCF", "     Program PWSCF v.0\n     Program PWSCF"), "번 (한 번이어야)")
    refuse("미수렴 줄 없음", sub(f"{TAG_OLD}.out", "convergence NOT achieved after 300", "convergence was slow after 300"), "멈춘 꼴이 아니다")
    refuse("미수렴 횟수 다름", sub(f"{TAG_OLD}.out", "NOT achieved after 300", "NOT achieved after 100"), "멈춘 꼴이 아니다")
    refuse("주기 번호 건너뜀", sub(f"{TAG_OLD}.out", "number of scf cycles    =   3", "number of scf cycles    =   4"), "하나씩 오르지")
    refuse("좌표 블록 하나 빠짐", sub(f"{TAG_OLD}.out", "ATOMIC_POSITIONS (angstrom)", "POSITIONS (angstrom)"), "좌표 블록")
    refuse("좌표 단위 다름", sub(f"{TAG_OLD}.out", "ATOMIC_POSITIONS (angstrom)", "ATOMIC_POSITIONS (bohr)"), "단위")
    refuse("CASE 줄 없음", edit(f"{TAG_OLD}.out", lambda t: re.sub(r"(?s)(.*)     CASE: [^\n]*\n", r"\1", t)), "CASE")
    refuse("전하밀도 없음", lambda r1: os.unlink(os.path.join(r1, SV, "charge-density.dat")), "전하밀도 파일이 하나가")
    refuse("전하밀도 잘림", lambda r1: os.truncate(os.path.join(r1, SV, "charge-density.dat"), 70000), "잘렸거나")
    refuse("전하밀도 둘", lambda r1: _wr(os.path.join(r1, SV, "charge-density.hdf5"), "x"), "전하밀도 파일이 하나가")
    refuse("XML 없음", lambda r1: os.unlink(os.path.join(r1, SV, "data-file-schema.xml")), "data-file-schema.xml")
    refuse("XML 깨짐", sub(f"{SV}/data-file-schema.xml", "</output>", ""), "못 읽는다")
    refuse("XML 구조 다름", edit(f"{SV}/data-file-schema.xml", lambda t: re.sub(r'(index="2">)(-?)(\d)', lambda m: m.group(1) + m.group(2) + str((int(m.group(3)) + 1) % 10), t)), "멈춘 구조와")
    refuse("XML 원소 다름", sub(f"{SV}/data-file-schema.xml", 'name="S"', 'name="P"'), "원소 차례")
    refuse("이력 없음", lambda r1: os.unlink(os.path.join(r1, T, f"{TAG_OLD}.bfgs")), "BFGS 이력")
    refuse("이력 잘림", edit(f"{T}/{TAG_OLD}.bfgs", lambda t: t[:-400]), ".bfgs")
    refuse("이력 카운터 다름", sub(f"{T}/{TAG_OLD}.bfgs", f"\n{5:12d}\n{5:12d}\n", f"\n{5:12d}\n{4:12d}\n"), "다른 때의 이력")
    refuse("이력 좌표 다름", edit(f"{T}/{TAG_OLD}.bfgs", lambda t: " 9.0E-01 " + t.split(None, 1)[1]), "직전 좌표가")
    refuse("이력 에너지 다름", sub(f"{T}/{TAG_OLD}.bfgs", "-100.00500000", "-100.00400000"), "직전 에너지")
    refuse("이력에 NaN", sub(f"{T}/{TAG_OLD}.bfgs", "  0.31", "  NaN"), "유한하지")
    refuse("이력 tr_min_hit 2", sub(f"{T}/{TAG_OLD}.bfgs", f"\n{0:12d}\n  0.31", f"\n{2:12d}\n  0.31"), "tr_min_hit")
    refuse("임시 폴더 없음", lambda r1: shutil.rmtree(os.path.join(r1, T)), "임시 폴더")
    refuse("입력에 이미 upscale", lambda r1: (sub(f"{TAG_OLD}.in", "    mixing_ndim  = 8", "    mixing_ndim  = 8\n    upscale = 5.0")(r1), reseal(r1)), "이미 restart")
    refuse("바꿀 줄이 다름", lambda r1: (sub(f"{TAG_OLD}.in", "    mixing_beta  = 0.1", "    mixing_beta  = 0.3")(r1), reseal(r1)), "바꿀 줄이")
    refuse("manifest 가 첫 재시도가 아님", lambda r1: (sub("manifest.json", '"count": 1', '"count": 2')(r1), reseal(r1)), "첫 번째 다시 돌리기가")
    with tempfile.TemporaryDirectory() as root:
        r1 = _fake_r1(root)
        for name, kw in (("r1 봉인 핀", {"expect_sums": "0" * 64}), ("PP 핀", {"expect_pp": "0" * 64})):
            try:
                prepare(r1, os.path.join(root, "i"), os.path.join(root, STATE_NAME), say=lambda *_: None, **kw)
                chk(f"거부: {name}", False)
            except Stop as e:
                chk(f"거부: {name}", "다르다" in str(e))
        try:
            prepare(r1, os.path.join(root, "i"), os.path.join(root, "elsewhere"), say=lambda *_: None)
            chk("거부: 이어받기 자리 이름 · 위치", False)
        except Stop as e:
            chk("거부: 이어받기 자리 이름 · 위치", "옆의" in str(e))
        os.makedirs(os.path.join(root, "col"))
        for fn in os.listdir(r1):
            if os.path.isfile(os.path.join(r1, fn)):
                shutil.copy(os.path.join(r1, fn), os.path.join(root, "col", fn))
        p = plan(r1, None, None)
        chk("회수본 (임시 폴더 없음) 에서 만든 입력 글이 같다", new_input(read_r1(os.path.join(root, "col"))) == p["texts"][f"{TAG_NEW}.in"])
        MIN_FREE_GB = 1e9
        try:
            prepare(r1, os.path.join(root, "i"), os.path.join(root, STATE_NAME), say=lambda *_: None)
            chk("거부: 디스크가 모자람", False)
        except Stop as e:
            chk("거부: 디스크가 모자람", "디스크가" in str(e) and not os.path.exists(os.path.join(root, "i")))
        MIN_FREE_GB = 0.0
        chk("디스크 문턱 10 GB", free_rule == 10.0)
    print(f"selftest: {'다 통과' if not bad else '실패 ' + str(len(bad)) + ' — ' + ' · '.join(bad)}")
    return 1 if bad else 0


def _utf8_stdio():
    """글자판이 C 인 셸 (Python 3.6 은 그때 ASCII 로 찍다 죽는다) 에서도 한글을 찍는다."""
    for name in ("stdout", "stderr"):
        f = getattr(sys, name)
        if (getattr(f, "encoding", "") or "").lower().replace("-", "") != "utf8" and hasattr(f, "buffer"):
            setattr(sys, name, io.TextIOWrapper(f.buffer, encoding="utf-8", line_buffering=True))


def main(argv=None):
    _utf8_stdio()
    ap = argparse.ArgumentParser(description="DEM 03 2 단계 010 — 멈춘 구조에서 한 번 더 잇는 입력 · 이어받기 자리")
    ap.add_argument("cmd", nargs="?", choices=["prepare", "check", "input"])
    ap.add_argument("--r1")
    ap.add_argument("--input")
    ap.add_argument("--state")
    ap.add_argument("--expect-sums")
    ap.add_argument("--expect-pp")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if not a.cmd or not a.r1 or (a.cmd != "input" and not (a.input and a.state and a.expect_sums and a.expect_pp)):
        ap.error("prepare · check 는 --r1 --input --state --expect-sums --expect-pp · input 은 --r1")
    try:
        if a.cmd == "input":
            sys.stdout.write(new_input(read_r1(a.r1, a.expect_sums, a.expect_pp)))
            return 0
        if a.cmd == "check":
            _where(a.r1, a.state)
            p = plan(a.r1, a.expect_sums, a.expect_pp)
            verify(p, a.input, a.state)
            print("  ✓ 입력 · 이어받기 자리가 r1 에서 나온 그대로다")
        else:
            p = prepare(a.r1, a.input, a.state, a.expect_sums, a.expect_pp)
        report(p)
        return 0
    except Stop as e:
        print(f"⛔ {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
