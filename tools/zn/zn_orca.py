#!/usr/bin/env python3
"""zn_orca.py — Zn 배터리 바인더 덩어리 계산의 첫 점검 (0 · 1 단계): ORCA 입력 · 봉인 · 실행 · 판독 · 판정 · 감시. 표준 라이브러리만 쓴다.

  python3 tools/zn/zn_orca.py build  [폴더]                     starts/*.xyz → inputs/*.inp + JOBS.json
  python3 tools/zn/zn_orca.py seal   [폴더]                     SHA256SUMS 를 쓴다 (이미 있으면 --reseal)
  python3 tools/zn/zn_orca.py check  [폴더] [--approved]        봉인 대조 + 입력을 시작 구조에서 다시 지어 같은가 (--approved: 카드 비준까지)
  python3 tools/zn/zn_orca.py run    [폴더] --work W --orca /절대/orca [--stages probe,0,1] [--np_cap 12] [--numhess none|smd|all] [--retry]
  python3 tools/zn/zn_orca.py read   [폴더] --work W [--json F]  잡마다 에너지 · 진동수 · 배위수 · Zn–O
  python3 tools/zn/zn_orca.py judge  [폴더] --work W --step 0|1  계산 전에 정한 기준 (아래 CHECKS = 카드 §4) 과 대조
  python3 tools/zn/zn_orca.py status [폴더] --work W             감시 화면 한 장 ('서버매니저' ⑤ 꼴)
  python3 tools/zn/zn_orca.py --selftest
  폴더 기본값 = db/inputs/zn_binder_cluster_2026_12_23

차례 (run): 봉인 대조 → 비준 확인 (결정 원장에서 active · ratified 이고 카드 해시가 같을 때만) → MPI 짝 맞추기 (ORCA 병렬 바이너리가 쓰는 libmpi 와 같은 설치의 mpirun) → 프로브 (H2O · I2) → 0 단계 → 판정 →
  통과일 때만 1 단계 → 판정. 잡마다 제 폴더에 복사해서 돌린다 (ORCA 가 그 폴더의 xyz 를 덮어쓴다). 봉인 입력과 실행 입력의 차이는
  `%pal` · `%maxcore` 두 줄 (수치 헤시안을 고르면 낱말 하나) 뿐이고 영수증 (receipt.json) 에 둘 다 남긴다.
종료 코드: 0 끝 (판정 통과) · 2 시작 거부 (봉인 · 비준 · 경로 · MPI · 이미 도는 중) · 3 기계가 바쁨 · 4 잡이 기술적으로 멈춤 · 5 판정이 멈춤 · 6 아직 덜 끝남.

⛔ 이 도구가 못 하는 것
  · 물리가 맞는지 증명하지 않는다 — 미리 적은 기준과 대조할 뿐이고, 기준을 넘겼다고 설정을 고쳐 맞추지 않는다.
  · 전역 최저를 찾지 않는다 (시작 구조에서 가까운 최소 하나씩). 기준을 정하거나 봉인을 바꾸지 않는다.
  · 진동수 · 열화학 · SMD 절의 문구는 이 프로젝트에 진짜 ORCA 6.1.1 출력이 없어 공개 파서 · 옛 판 출력에서 옮겼다. 진짜와 다르면
    '진동수 절을 못 읽었다' 로 멈춘다 (조용히 넘어가지 않는다) — 출력은 남으니 판독만 고치면 된다.
  · ORCA 판은 인자 없이 불러서는 안 나온다 (실측: 옛 영수증 넷이 null) → 첫 프로브 출력에서 확인한다.
  · 허수 모드를 없애 주지 않는다 (−20 cm⁻¹ 을 넘으면 그 잡은 '극소 아님' 으로 멈춘다). 남의 프로세스를 끄지 않는다.
"""
import argparse
import datetime
import hashlib
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from zn_starts import CUT_FIRST, dist, oh_count, read_xyz, shell  # noqa: E402

SET = os.path.join(REPO, "db", "inputs", "zn_binder_cluster_2026_12_23")
CARD = os.path.join(REPO, "db", "properties", "zn_binder_cluster_estimand_2026_12_23.json")
LEDGER = os.path.join(REPO, "db", "governance", "decisions.json")
DECISION = "D-2026-12-23-zn-binder-cluster"
VERSION = "6.1.1"
EV = 27.211386245988                                    # eV / Eh
KT = 8.617333262e-5 * 298.15                            # eV
STD_1M = KT * math.log(24.46540)                        # 1 atm → 1 M (298.15 K) = 0.082 eV
STD_WATER = KT * math.log(55.34)                        # 1 M → 55.34 M 물 = 0.103 eV

# 계산 전에 정한 기준 — 카드 §4 의 'machine' 절과 같은 값이어야 한다 (selftest 가 대조)
CHECKS = {
    "first_shell_cut_A": 2.60,
    "imag_limit_cm1": -20.0,
    "step0": {"cn_hexaaqua": 6, "zn_o_gas_A": [2.11, 0.05], "zn_o_smd_A": [2.05, 2.15], "dE_first_water_gas_eV": [1.14, 0.15]},
    "step0_note": {"dE_second_shell_gas_eV": [0.0, 0.30], "dE_first_water_smd_eV": [0.0, 0.25], "dG_first_water_smd_eV": [-0.32, 0.25],
                   "zn_o_gas_penta_A": [2.02, 2.02, 2.03, 2.10, 2.10], "zn_o_gas_penta_tol_A": 0.05, "five_plus_one_lower_smd_eV": -0.05},
    "step1": {"dE_exchange_propionate_eV": [-0.44, 0.10]},
    "step1_note": {"dG_exchange_acetate_expt_eV": -0.055, "anchor_large_eV": 0.30},
}
LEVELS = {
    "r2": {"kw": ["r2SCAN-3c", "TightSCF", "TightOpt"], "freq": True, "이름": "r2SCAN-3c"},
    "b3g": {"kw": ["B3LYP/G", "def2-TZVPP", "TightSCF", "TightOpt"], "freq": False, "이름": "B3LYP/G def2-TZVPP (분산 없음)"},
}
ENV = {"gas": [], "smd": ["SMD(WATER)"], "cpcm": ["CPCM(WATER)"], "smd18": ["SMD(WATER)", "SMD18"]}
ENV_NAME = {"gas": "기체", "smd": "물 (SMD)", "cpcm": "물 (CPCM)", "smd18": "물 (SMD · SMD18 반지름)"}
STAGES = ["probe", "0", "1"]
STAGE_NAME = {"probe": "프로브", "0": "0 단계", "1": "1 단계"}


class Refuse(Exception):
    """시작하면 안 되는 까닭 (종료 2)."""


class LevelMix(Exception):
    """한 식에 다른 수준 · 다른 환경의 값이 섞였다."""


# ── 잡 표 · 입력 ─────────────────────────────────────────────────────────────
def job_table():
    J = []

    def add(stage, sp, q, lev, env, role="gate", blocks=()):
        name = f"{sp}_{lev}_{env}"
        J.append({"job": name, "stage": stage, "species": sp, "start": f"{sp}.xyz", "charge": q, "mult": 1, "level": lev, "env": env,
                  "freq": LEVELS[lev]["freq"], "role": role, "blocks": list(blocks), "input": f"inputs/{name}.inp"})
    add("probe", "h2o", 0, "r2", "gas", blocks=("0", "1"))
    add("probe", "h2o", 0, "r2", "smd", blocks=("0", "1"))
    add("probe", "h2o", 0, "b3g", "smd", blocks=("1",))
    add("probe", "h2o", 0, "r2", "cpcm", role="note")
    add("probe", "i2", 0, "r2", "smd18", role="note")
    for sp in ("zn_w6", "zn_w5"):
        add("0", sp, 2, "r2", "gas")
    for sp in ("zn_w6", "zn_w5"):
        add("0", sp, 2, "r2", "smd")
    add("0", "zn_w5_w1", 2, "r2", "gas", role="note")
    add("0", "zn_w5_w1", 2, "r2", "smd", role="note")
    for sp in ("zn_w6", "zn_w5"):
        add("0", sp, 2, "r2", "cpcm", role="note")
    add("1", "zn_w6", 2, "b3g", "smd")
    add("1", "propionate", -1, "b3g", "smd")
    add("1", "zn_w5_pr_mono", 1, "b3g", "smd")
    add("1", "zn_w5_pr_mono2", 1, "b3g", "smd")
    add("1", "acetate", -1, "r2", "smd", role="note")
    for v in ("mono", "mono2", "chel", "mono_out"):
        add("1", f"zn_w5_ac_{v}", 1, "r2", "smd", role="note")
    return J


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sha_text(t):
    return hashlib.sha256(t.encode()).hexdigest()


def input_text(job, start_path):
    atoms = read_xyz(start_path)
    kw = LEVELS[job["level"]]["kw"] + (["Freq"] if job["freq"] else []) + ENV[job["env"]]
    L = [f"# {job['job']} - Zn binder clusters, stage {job['stage']} - start {job['start']} sha256 {sha(start_path)[:16]}",
         "! " + " ".join(kw), "%geom MaxIter 200 end", f"* xyz {job['charge']} {job['mult']}"]
    L += [f"  {e:<2s} {p[0]:14.8f} {p[1]:14.8f} {p[2]:14.8f}" for e, p in atoms] + ["*"]
    t = "\n".join(L) + "\n"
    if any(ord(c) > 126 for c in t):
        raise ValueError("입력은 ASCII 만")
    return t


def jobs_doc():
    return {"schema": "zn_orca_jobs/v1", "orca": VERSION,
            "_설명": "Zn 배터리 첫 점검 (0 · 1 단계) 의 잡 표 — 결과가 아니다. role gate = 판정에 쓰는 잡 · note = 참고 값만 내는 잡 (멈추게 하지 않는다). "
                     "blocks = 이 프로브가 안 되면 못 여는 단계.",
            "_도구": "tools/zn/zn_orca.py", "카드": "db/properties/zn_binder_cluster_estimand_2026_12_23.json",
            "levels": {k: " ".join(v["kw"]) for k, v in LEVELS.items()}, "env": {k: " ".join(v) for k, v in ENV.items()}, "jobs": job_table()}


def build(root):
    os.makedirs(os.path.join(root, "inputs"), exist_ok=True)
    for j in job_table():
        with open(os.path.join(root, j["input"]), "w", encoding="ascii", newline="\n") as f:
            f.write(input_text(j, os.path.join(root, "starts", j["start"])))
    with open(os.path.join(root, "JOBS.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(jobs_doc(), f, ensure_ascii=False, indent=1); f.write("\n")
    return len(job_table())


def sealed_files(root):
    out = ["JOBS.json"]
    for d in ("inputs", "starts"):
        p = os.path.join(root, d)
        out += [f"{d}/{n}" for n in sorted(os.listdir(p))] if os.path.isdir(p) else []
    return sorted(out)


def seal(root, force=False):
    p = os.path.join(root, "SHA256SUMS")
    if os.path.exists(p) and not force:
        raise Refuse("이미 봉인돼 있다 (다시 하려면 --reseal)")
    with open(p, "w", encoding="ascii", newline="\n") as f:
        for r in sealed_files(root):
            f.write(f"{sha(os.path.join(root, r))}  {r}\n")
    return sha(p)


def check(root):
    """봉인 대조 → (잡 표, 봉인 지문). 어긋나면 Refuse."""
    p = os.path.join(root, "SHA256SUMS")
    if not os.path.exists(p):
        raise Refuse(f"봉인 (SHA256SUMS) 이 없다: {root}")
    want = {}
    for ln in open(p, encoding="ascii").read().splitlines():
        h, _, r = ln.partition("  ")
        want[r] = h
    have = sealed_files(root)
    extra, miss = sorted(set(have) - set(want)), sorted(set(want) - set(have))
    if extra or miss:
        raise Refuse(f"봉인 목록과 파일이 다르다 — 더 있음 {extra[:3]} · 없음 {miss[:3]}")
    bad = [r for r in have if sha(os.path.join(root, r)) != want[r]]
    if bad:
        raise Refuse(f"봉인된 파일이 바뀌었다: {bad[:3]}")
    doc = json.load(open(os.path.join(root, "JOBS.json"), encoding="utf-8"))
    if doc != jobs_doc():
        raise Refuse("JOBS.json 이 도구의 잡 표와 다르다")
    for j in doc["jobs"]:
        if open(os.path.join(root, j["input"]), encoding="ascii").read() != input_text(j, os.path.join(root, "starts", j["start"])):
            raise Refuse(f"입력을 시작 구조에서 다시 지으면 다르다: {j['input']}")
    return doc["jobs"], sha(p)


# ── 실행 입력 ────────────────────────────────────────────────────────────────
ADDED = re.compile(r"^(%pal nprocs \d+ end|%maxcore \d+)$")


def approved():
    """사람이 비준한 카드인가 — 원장이 active · ratified 이고 원장의 카드 해시가 지금 카드와 같을 때만 결정 이름을 준다. 못 읽어도 거부한다."""
    L = (load(LEDGER) or {}).get("decisions")
    if not L:
        raise Refuse("결정 원장을 못 읽었다 — 비준을 확인할 수 없어 시작하지 않는다")
    d = [e for e in L if e.get("id") == DECISION]
    if len(d) != 1:
        raise Refuse(f"결정 원장에 {DECISION} 이 {len(d)} 개다 (하나여야 한다) — 비준을 확인할 수 없어 시작하지 않는다")
    if d[0].get("decision_state") != "active" or (d[0].get("ratification") or {}).get("state") != "ratified":
        raise Refuse(f"카드가 아직 비준되지 않았다 (원장: {d[0].get('decision_state')}) — 비준이 원장에 적힌 뒤에 돌린다")
    if not os.path.exists(CARD) or sha(CARD) != d[0].get("card_sha256"):
        raise Refuse("카드가 비준한 판과 다르다 (원장의 해시와 안 맞는다) — 시작하지 않는다")
    return DECISION


def core_text(sealed, numhess, env):
    """봉인 입력에서 '수치 헤시안' 선택만 옮긴 것 (Freq → NumFreq). none 안 바꿈 · smd = SMD 잡만 · all = 모두."""
    if numhess == "none" or (numhess == "smd" and not env.startswith("smd")):
        return sealed
    L = sealed.split("\n")
    i = next(k for k, ln in enumerate(L) if ln.startswith("!"))
    L[i] = re.sub(r"(?<= )Freq(?= |$)", "NumFreq", L[i])
    return "\n".join(L)


def exec_text(core, np_, mc):
    L = core.split("\n")
    i = next(k for k, ln in enumerate(L) if ln.startswith("!"))
    add = ([f"%pal nprocs {np_} end"] if np_ > 1 else []) + [f"%maxcore {mc}"]
    return "\n".join(L[:i + 1] + add + L[i + 1:])


def strip_added(text):
    return "\n".join(ln for ln in text.split("\n") if not ADDED.match(ln))


# ── 출력 판독 ────────────────────────────────────────────────────────────────
NUM = r"(-?\d+\.\d+)"


def coord_block(text, pos=None):
    """'CARTESIAN COORDINATES (ANGSTROEM)' 블록 — pos 뒤의 첫째 (없으면 맨 끝 것)."""
    key = "CARTESIAN COORDINATES (ANGSTROEM)"
    k = text.find(key, pos) if pos is not None else text.rfind(key)
    if k < 0:
        return None
    out = []
    for ln in text[k:].split("\n")[2:]:
        f = ln.split()
        if len(f) != 4 or not re.match(r"^[A-Z][a-z]?$", f[0]):
            break
        out.append((f[0], [float(x) for x in f[1:]]))
    return out or None


def parse_out(text):
    """ORCA 출력 → 사전. 못 찾은 것은 None (0 으로 채우지 않는다)."""
    r = {}
    m = re.search(r"Program Version\s+(\S+)", text)
    r["version"] = m.group(1) if m else None
    a, b = text.find("INPUT FILE"), text.find("****END OF INPUT****")
    r["echo"] = None
    if 0 <= a < b:
        e = [x.group(1).rstrip() for x in re.finditer(r"^\|\s*\d+> ?(.*)$", text[a:b], re.M)]
        while e and not e[-1].strip():
            e.pop()
        r["echo"] = e
    r["normal"] = "****ORCA TERMINATED NORMALLY****" in text
    r["cycles"] = len(re.findall(r"GEOMETRY OPTIMIZATION CYCLE\s+\d+", text))
    r["converged"] = "THE OPTIMIZATION HAS CONVERGED" in text
    mk = text.rfind("FINAL ENERGY EVALUATION AT THE STATIONARY POINT")
    fs = [(x.start(), float(x.group(1)), x.group(2).strip()) for x in re.finditer(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)([^\n]*)", text)]
    r["E"], r["E_note"] = None, ""
    after = [f for f in fs if f[0] > mk] if mk >= 0 else []
    if after:                                           # 정류점 줄 바로 뒤의 것 — 수치 헤시안이면 그 뒤에 어긋난 기하의 줄이 이어진다
        r["E"], r["E_note"] = after[0][1], after[0][2]
    r["E_last"] = fs[-1][1] if fs else None
    r["geom"] = coord_block(text, mk) if mk >= 0 else None
    r["geom_last"] = coord_block(text)
    k = text.rfind("VIBRATIONAL FREQUENCIES")
    r["freq"] = None
    if k >= 0:
        r["freq"] = [float(x.group(1)) for x in re.finditer(r"^\s*\d+:\s+" + NUM + r"\s+cm\*\*-1", text[k:], re.M)] or None
    r["hess"] = "num" if re.search(r"NUMERICAL FREQUENCIES|displaced geometr", text, re.I) else ("an" if r["freq"] else None)

    def last(p):
        x = re.findall(p, text)
        return float(x[-1]) if x else None
    r["T"] = last(r"THERMOCHEMISTRY AT\s+" + NUM + r"\s*K")
    r["E_th"] = last(r"Electronic energy\s+\.\.\.\s+" + NUM + r" Eh")
    r["zpe"] = last(r"Zero point energy\s+\.\.\.\s+" + NUM + r" Eh")
    r["H"] = last(r"Total Enthalpy\s+\.\.\.\s+" + NUM + r" Eh")
    r["G"] = last(r"Final Gibbs free energy\s+\.\.\.\s+" + NUM + r" Eh")
    r["srot"] = last(r"Rotational entropy\s+\.\.\.\s+" + NUM + r" Eh")
    x = re.findall(r"\|\s*sn=\s*1\s*\|\s*S\(rot\)=\s*" + NUM + r"\s*Eh", text)
    r["srot1"] = float(x[-1]) if x else None
    x = re.findall(r"Quasi RRHO\s+\.\.\.\s+(\S+)", text)
    r["quasi"] = x[-1] if x else None
    r["solv"] = bool(re.search(r"CPCM SOLVATION MODEL|CPCM Dielectric", text))
    r["smd"] = bool(re.search(r"SMD[- ]CDS", text))
    r["radii"] = {x.group(1): float(x.group(2)) for x in re.finditer(r"Radius for (\w+)\s+used is\s+[\d.]+ Bohr \(=\s*([\d.]+) Ang", text)}
    x = re.findall(r"MAX gradient\s+" + NUM + r"\s+" + NUM, text)
    r["gmax"], r["gtol"] = (float(x[-1][0]), float(x[-1][1])) if x else (None, None)
    x = re.search(r"TOTAL RUN TIME:\s*(.*)", text)
    r["runtime"] = x.group(1).strip() if x else None
    return r


FAILS = [("syntax", r"UNRECOGNIZED OR DUPLICATED KEYWORD|INPUT ERROR|Unknown identifier", "입력 문법을 ORCA 가 안 받았다"),
         ("mpi", r"btl_tcp|not enough slots|mpirun: not found|MPI_Init|full pathname", "MPI (병렬 통신) 오류"),
         ("memory", r"OUT OF MEMORY|not enough memory|Cannot allocate", "메모리 부족"),
         ("scf", r"SCF NOT CONVERGED|not fully converged", "SCF 미수렴"),
         ("hessian", r"(second derivatives|[Hh]essian)[^\n]*(not available|not implemented|not supported)|error termination in[^\n]*Hess", "헤시안 (진동수) 을 못 냈다"),
         ("noopt", r"optimization did not converge", "이완 미수렴")]


def why_failed(text, p, rc=None):
    for code, pat, ko in FAILS:
        if re.search(pat, text):
            return code, ko
    if rc is not None and (rc < 0 or rc in (130, 137, 143)):
        return "killed", f"중간에 꺼졌다 (rc {rc})"
    if p["converged"] and not p["freq"]:
        return "hessian", "이완은 됐는데 진동수 절이 없다"
    return "unknown", "정상 종료 줄이 없다"


def composition(atoms):
    d = {}
    for e, _ in atoms:
        d[e] = d.get(e, 0) + 1
    return d


def fmt_comp(d):
    return " ".join(f"{k}{d[k]}" for k in sorted(d))


# ── 잡 하나의 판독 ───────────────────────────────────────────────────────────
def load(path):
    try:
        return json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return None


def proc_start(pid):
    """그 pid 프로세스의 시작 시각 (부팅 뒤 틱) — 없거나 좀비면 None. pid 만 보면 되쓴 번호를 산 것으로 읽는다."""
    try:
        f = open(f"/proc/{int(pid)}/stat").read().rsplit(")", 1)[1].split()
    except (OSError, ValueError, TypeError):
        return None
    return None if f[0] == "Z" else int(f[19])


def alive(pid, start):
    return start is not None and proc_start(pid) == start


def job_state(work, name):
    rec = load(os.path.join(work, name, "receipt.json"))
    if rec is None:
        return "absent", None
    st = rec.get("state")
    if st == "running" and not alive(rec.get("runner_pid"), rec.get("runner_start")):
        st = "interrupted"
    return st, rec


def read_job(root, work, job):
    """→ 줄 하나. ok 는 '기술적으로 쓸 수 있는 값인가' (물리 판정이 아니다)."""
    name = job["job"]
    st, rec = job_state(work, name)
    row = {k: job[k] for k in ("job", "species", "level", "env", "stage", "role", "freq")}
    row.update(state=st, ok=False, why=[], E=None, G=None, H=None, vmin=None, cn=None, d=[], dmean=None, ncarb=None, hess=None, cycles=None,
               version=None, code=None, wall_s=(rec or {}).get("wall_s"), smallimag=None)
    if st == "absent":
        row["why"] = ["아직 안 돌았다"]; return row
    d = os.path.join(work, name)
    out = os.path.join(d, name + ".out")
    if not os.path.exists(out):
        row["why"] = ["출력 파일이 없다"]; return row
    text = open(out, encoding="utf-8", errors="replace").read()
    p = parse_out(text)
    row.update(version=p["version"], cycles=p["cycles"], hess=p["hess"], E=p["E"])
    bad = row["why"]
    if st in ("running", "interrupted"):
        bad.append("도는 중" if st == "running" else "끝나기 전에 멈췄다"); return row
    if p["version"] != VERSION:
        bad.append(f"ORCA 판이 {p['version'] or '안 보인다'} (봉인 {VERSION})"); row["code"] = "version"
    sealed = open(os.path.join(root, job["input"]), encoding="ascii").read()
    exe_p = os.path.join(d, name + ".inp")
    exe = open(exe_p, encoding="utf-8", errors="replace").read() if os.path.exists(exe_p) else ""
    if strip_added(exe) != core_text(sealed, rec.get("numhess", "none"), job["env"]):
        bad.append("실행한 입력이 봉인 입력과 다르다 (%pal · %maxcore 밖에서)"); row["code"] = "tampered"
    if p["echo"] is None:
        bad.append("출력에 입력 사본이 없다")
    elif [x for x in p["echo"] if x.strip() and not x.startswith("#")] != [ln.rstrip() for ln in exe.split("\n") if ln.strip() and not ln.startswith("#")]:
        bad.append("출력에 찍힌 입력이 실행 입력과 다르다"); row["code"] = "tampered"
    if rec.get("out_sha256") and sha(out) != rec["out_sha256"]:
        bad.append("출력 파일이 영수증을 쓴 뒤 바뀌었다"); row["code"] = "tampered"
    if not p["normal"] or rec.get("rc", 0) != 0:
        code, ko = why_failed(text, p, rec.get("rc"))
        bad.append(ko); row["code"] = row["code"] or code
        return row
    if not p["converged"]:
        bad.append("이완 수렴 줄이 없다"); row["code"] = row["code"] or "noopt"
    if p["E"] is None:
        bad.append("정류점 에너지 줄을 못 찾았다")
    elif p["E_note"]:
        bad.append(f"마지막 SCF 표시: {p['E_note']}"); row["code"] = row["code"] or "scf"
    start = read_xyz(os.path.join(root, "starts", job["start"]))
    g = p["geom"]
    if not g:
        bad.append("마지막 좌표를 못 찾았다")
    elif composition(g) != composition(start):
        bad.append(f"원소 수가 다르다: {fmt_comp(composition(g))} ↔ 시작 {fmt_comp(composition(start))}"); row["code"] = row["code"] or "composition"
    else:
        xyz_p = os.path.join(d, name + ".xyz")
        if os.path.exists(xyz_p):
            fx = read_xyz(xyz_p)
            if len(fx) != len(g) or max(dist(a[1], b[1]) for a, b in zip(fx, g)) > 2e-3:
                bad.append("xyz 파일과 출력의 마지막 좌표가 다르다"); row["code"] = row["code"] or "tampered"
        if oh_count(g) != oh_count(start):
            bad.append("양성자가 옮겨 갔다 (O 마다 붙은 H 수가 시작과 다르다)"); row["code"] = row["code"] or "proton"
        s = shell(g)
        if any(e == "Zn" for e, _ in g):
            row.update(cn=s["cn"], d=s["d"], dmean=sum(s["d"]) / len(s["d"]) if s["d"] else None, ncarb=s["carboxyl_o"])
    if job["env"] == "gas" and p["solv"]:
        bad.append("기체 잡인데 용매 절이 있다"); row["code"] = row["code"] or "solvent"
    if job["env"] != "gas" and not p["solv"]:
        bad.append("용매 절이 안 보인다"); row["code"] = row["code"] or "solvent"
    ro = p["radii"].get("O")
    if job["env"].startswith("smd") and ro is not None and abs(ro - 1.52) > 0.02:
        bad.append(f"SMD 반지름이 아니다 (O {ro} Å)"); row["code"] = row["code"] or "solvent"
    ri = p["radii"].get("I")
    if job["env"] == "smd18" and ri is not None and abs(ri - 2.74) > 0.02:
        bad.append(f"SMD18 요오드 반지름이 아니다 (I {ri} Å · 기준 2.74)"); row["code"] = row["code"] or "solvent"
    if job["freq"]:
        fr = p["freq"]
        need = 3 * len(start)
        if not fr:
            bad.append("진동수 절을 못 읽었다"); row["code"] = row["code"] or "hessian"
        elif len(fr) != need:
            bad.append(f"진동수 {len(fr)} 개 (있어야 할 {need})"); row["code"] = row["code"] or "hessian"
        else:
            nz = [v for v in fr if v != 0.0]
            row["vmin"] = min(nz) if nz else None
            if row["vmin"] is not None and row["vmin"] < CHECKS["imag_limit_cm1"]:
                bad.append(f"허수 모드 {row['vmin']:.1f} cm⁻¹ — 극소가 아니다"); row["code"] = row["code"] or "imag"
            elif row["vmin"] is not None and row["vmin"] < 0:
                row["smallimag"] = row["vmin"]
        if p["G"] is None or p["srot"] is None or p["srot1"] is None or p["T"] is None:
            bad.append("열화학 절을 못 읽었다"); row["code"] = row["code"] or "hessian"
        else:
            if abs(p["T"] - 298.15) > 0.01:
                bad.append(f"온도가 {p['T']} K")
            if p["quasi"] is not None and p["quasi"].lower() != "true":
                bad.append("quasi-RRHO 가 꺼져 있다")
            if p["E"] is not None and p["E_th"] is not None and abs(p["E_th"] - p["E"]) > 1e-5:
                bad.append("열화학 절의 전자 에너지가 정류점 값과 다르다"); row["code"] = row["code"] or "tampered"
            row["G"] = p["G"] + p["srot"] - p["srot1"]              # 대칭수 1 로 통일 (−T·S(rot) 를 sn=1 값으로)
            row["H"] = p["H"]
    row["ok"] = not bad
    return row


def read_all(root, work, jobs):
    return {j["job"]: read_job(root, work, j) for j in jobs}


# ── 식 ──────────────────────────────────────────────────────────────────────
def rxn(rows, lhs, rhs, key):
    """Σ(오른쪽) − Σ(왼쪽), eV. key 'E' = 전자 에너지 · 'G' = 298.15 K · 1 M · 물 55.34 M · 대칭수 1."""
    rs = [rows[n] for n in lhs + rhs]
    lv = {(r["level"], r["env"]) for r in rs}
    if len(lv) != 1:
        raise LevelMix(f"한 식에 수준이 섞였다: {sorted(lv)}")
    if key == "G" and len({r["hess"] for r in rs}) != 1:
        raise LevelMix("한 식에 해석 헤시안과 수치 헤시안이 섞였다")

    def val(r):
        if not r["ok"] or r[key] is None:
            raise ValueError(f"{r['job']}: 쓸 수 있는 값이 없다")
        v = r[key] * EV
        if key == "G":
            v += STD_1M + (STD_WATER if r["species"] == "h2o" else 0.0)
        return v
    return sum(val(rows[n]) for n in rhs) - sum(val(rows[n]) for n in lhs)


def f3(x):
    return "—" if x is None else f"{x:+.3f}"


def judge(rows, step):
    """→ (판정 'pass'|'stop'|'wait'|'tech', 줄 목록). 기준은 CHECKS (계산 전)."""
    L, verdict = [], "pass"
    need = [r for r in rows.values() if r["role"] == "gate" and (r["stage"] == step or (r["stage"] == "probe" and r["species"] == "h2o" and
            (r["level"] == "r2" if step == "0" else r["level"] == "b3g")))]
    broken = [r for r in need if r["state"] in ("done", "failed") and not r["ok"]]
    if step == "1" and rows["zn_w5_pr_mono_b3g_smd"]["ok"] != rows["zn_w5_pr_mono2_b3g_smd"]["ok"]:
        broken = [r for r in broken if not r["species"].startswith("zn_w5_pr_")]      # 같은 화합물의 시작 둘 — 하나만 살아도 된다
    waiting = [r for r in need if r["state"] in ("absent", "running", "interrupted")]
    if broken:
        return "tech", [f"  [멈춤] {r['job']}: {' · '.join(r['why'])}" for r in broken]
    if waiting:
        return "wait", [f"  [대기] 아직 {len(waiting)} 잡: {', '.join(r['job'] for r in waiting[:4])}{' …' if len(waiting) > 4 else ''}"]

    def gate(name, ok, text):
        nonlocal verdict
        L.append(f"  [{'통과' if ok else '벗어남'}] {name} — {text}")
        if not ok:
            verdict = "stop"

    def note(name, text, flag=False):
        L.append(f"  [참고{' ⚠' if flag else ''}] {name} — {text}")

    def try_rxn(lhs, rhs, key):
        try:
            return rxn(rows, lhs, rhs, key)
        except ValueError:
            return None
    e = 1e-9
    if step == "0":
        c, n = CHECKS["step0"], CHECKS["step0_note"]
        g6, s6 = rows["zn_w6_r2_gas"], rows["zn_w6_r2_smd"]
        gate("① 첫 껍질의 물 수", g6["cn"] == c["cn_hexaaqua"] and s6["cn"] == c["cn_hexaaqua"],
             f"기체 {g6['cn']} · SMD {s6['cn']} (기준 {c['cn_hexaaqua']} · Zn–O < {CUT_FIRST:.2f} Å)")
        m, t = c["zn_o_gas_A"]
        gate("② Zn–O 평균 (기체)", g6["dmean"] is not None and abs(g6["dmean"] - m) <= t + e, f"{g6['dmean']:.3f} Å (기준 {m} ± {t})")
        lo, hi = c["zn_o_smd_A"]
        gate("③ Zn–O 평균 (SMD 물)", s6["dmean"] is not None and lo - e <= s6["dmean"] <= hi + e, f"{s6['dmean']:.3f} Å (기준 {lo}–{hi} · 실험 2.07)")
        m, t = c["dE_first_water_gas_eV"]
        v = rxn(rows, ["zn_w6_r2_gas"], ["zn_w5_r2_gas", "h2o_r2_gas"], "E")
        gate("④ 첫 물 떼기 ΔE (기체)", abs(v - m) <= t + e, f"{v:+.3f} eV (기준 {m:+.2f} ± {t})")
        d5 = rows["zn_w5_r2_gas"]["d"]
        ok5 = len(d5) == 5 and all(abs(a - b) <= n["zn_o_gas_penta_tol_A"] + e for a, b in zip(d5, n["zn_o_gas_penta_A"]))
        note("⑤ [Zn(H₂O)₅]²⁺ Zn–O (기체)", f"{' · '.join(f'{x:.2f}' for x in d5)} Å (문헌 2.02 · 2.02 · 2.03 · 2.10 · 2.10)", not ok5)
        r51g, r51s = rows["zn_w5_w1_r2_gas"], rows["zn_w5_w1_r2_smd"]
        lo, hi = n["dE_second_shell_gas_eV"]
        if r51g["ok"] and r51g["cn"] == 5:
            v = rxn(rows, ["zn_w6_r2_gas"], ["zn_w5_w1_r2_gas"], "E")
            note("⑥ 물 하나를 둘째 껍질로 ΔE (기체)", f"{v:+.3f} eV (문헌 +0.11 ~ +0.17 · 표시 범위 {lo:+.2f} ~ {hi:+.2f})", not lo - e <= v <= hi + e)
        else:
            note("⑥ 물 하나를 둘째 껍질로 (기체)", f"해당 없음 — {' · '.join(r51g['why']) or '배위수 ' + str(r51g['cn']) + ' 로 끝났다'}", True)
        if r51s["ok"] and r51s["cn"] == 5:
            v = rxn(rows, ["zn_w6_r2_smd"], ["zn_w5_w1_r2_smd"], "E")
            low = v < n["five_plus_one_lower_smd_eV"]
            note("⑦ 물 하나를 둘째 껍질로 ΔE (SMD)", f"{v:+.3f} eV" + (" — 이 모형에서는 여섯 배위가 최저가 아니다 → 주 값은 그대로 여섯 배위끼리 · 5+1 열을 나란히 싣는다" if low else ""), low)
        else:
            note("⑦ 물 하나를 둘째 껍질로 (SMD)", f"해당 없음 — {' · '.join(r51s['why']) or '배위수 ' + str(r51s['cn']) + ' 로 끝났다'}", True)
        m, t = n["dE_first_water_smd_eV"]
        v = rxn(rows, ["zn_w6_r2_smd"], ["zn_w5_r2_smd", "h2o_r2_smd"], "E")
        note("⑧ 첫 물 떼기 ΔE (SMD)", f"{v:+.3f} eV (문헌 값으로 셈한 {m:+.2f} · 표시 범위 ± {t})", abs(v - m) > t + e)
        m, t = n["dG_first_water_smd_eV"]
        try:
            v = rxn(rows, ["zn_w6_r2_smd"], ["zn_w5_r2_smd", "h2o_r2_smd"], "G")
            note("⑨ 첫 물 떼기 ΔG (SMD · 물 55.34 M)", f"{v:+.3f} eV (문헌 값으로 셈한 {m:+.2f} · 표시 범위 ± {t} · 부호는 말하지 않는다)", abs(v - m) > t + e)
        except LevelMix as x:
            note("⑨ 첫 물 떼기 ΔG (SMD)", str(x), True)
        vs = v0 = None
        if all(rows[k]["ok"] for k in ("zn_w6_r2_cpcm", "zn_w5_r2_cpcm", "h2o_r2_cpcm")):
            vs = rxn(rows, ["zn_w6_r2_cpcm"], ["zn_w5_r2_cpcm", "h2o_r2_cpcm"], "E")
            v0 = rxn(rows, ["zn_w6_r2_smd"], ["zn_w5_r2_smd", "h2o_r2_smd"], "E")
        note("⑩ 연속 용매 모형의 차 (CPCM − SMD · 첫 물 떼기 ΔE)", f"{f3(None if vs is None else vs - v0)} eV" + ("" if vs is not None else " — CPCM 잡이 안 끝났거나 멈췄다"), vs is None)
    else:
        c, n = CHECKS["step1"], CHECKS["step1_note"]
        m, t = c["dE_exchange_propionate_eV"]
        cand = [k for k in ("zn_w5_pr_mono_b3g_smd", "zn_w5_pr_mono2_b3g_smd") if rows[k]["ok"] and rows[k]["cn"] == 6 and rows[k]["ncarb"] == 1]
        if not cand:
            gate("① 프로판산 음이온과 물 하나를 바꾸는 ΔE", False, "여섯 배위 · 카복실 O 하나인 꼴이 안 남았다 — 견줄 값이 없다")
        else:
            b = min(cand, key=lambda k: rows[k]["E"])
            v = rxn(rows, ["zn_w6_b3g_smd", "propionate_b3g_smd"], [b, "h2o_b3g_smd"], "E")
            gate("① 프로판산 음이온과 물 하나를 바꾸는 ΔE", abs(v - m) <= t + e, f"{v:+.3f} eV (문헌 {m:+.2f} ± {t} · 같은 수준 B3LYP/def2-TZVPP · SMD · 낮은 쪽 {b.split('_b3g')[0]})")
        ac = [k for k in rows if k.startswith("zn_w5_ac_") and rows[k]["ok"] and rows[k]["G"] is not None]
        base_ok = all(rows[k]["ok"] for k in ("zn_w6_r2_smd", "acetate_r2_smd", "h2o_r2_smd"))
        ref = n["dG_exchange_acetate_expt_eV"]
        if ac and base_ok:
            b = min(ac, key=lambda k: rows[k]["G"])
            v = rxn(rows, ["zn_w6_r2_smd", "acetate_r2_smd"], [b, "h2o_r2_smd"], "G")
            dlt = v - ref
            note("② 아세트산 음이온 ΔG (r2SCAN-3c · SMD · 물 55.34 M)", f"{v:+.3f} eV · 실험 (log K 0.93) {ref:+.3f} → 차 δ = {dlt:+.3f} eV · 낮은 쪽 {b.split('_r2')[0]} (배위 {rows[b]['cn']} · 카복실 O {rows[b]['ncarb']})",
                 abs(dlt) > n["anchor_large_eV"])
            for k in sorted(ac, key=lambda k: rows[k]["G"]):
                w = try_rxn(["zn_w6_r2_smd", "acetate_r2_smd"], [k, "h2o_r2_smd"], "G")
                note(f"   · {k.split('_r2')[0]}", f"배위 {rows[k]['cn']} · 카복실 O {rows[k]['ncarb']} · ΔG {f3(w)} eV")
        else:
            note("② 아세트산 음이온 ΔG", "아직 못 낸다 — " + (' · '.join(f"{r['job']}: {r['why'][0]}" for r in rows.values() if r["stage"] == "1" and r["level"] == "r2" and not r["ok"])[:200] or "—"), True)
    return verdict, L


VERDICT = {"pass": "통과", "stop": "멈춤 — 기준을 벗어났다. 설정을 고쳐 맞추지 않고 까닭을 먼저 찾는다", "wait": "아직", "tech": "멈춤 — 잡이 기술적으로 못 쓴다"}


# ── 기계 ────────────────────────────────────────────────────────────────────
def host_facts():
    """물리 코어 · 부하 · 남은 메모리 (MB). 시험만 ZN_ORCA_TEST_HOST='cores=10,load=1.0,mem=40000,disk=100' 로 바꾼다."""
    t = os.environ.get("ZN_ORCA_TEST_HOST")
    if t:
        d = dict(x.split("=") for x in t.split(","))
        return int(d["cores"]), float(d["load"]), int(d["mem"])
    cores = 0
    try:
        o = subprocess.run(["lscpu", "-p=CORE,SOCKET"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=10).stdout
        cores = len({ln for ln in o.splitlines() if ln and not ln.startswith("#")})
    except (OSError, subprocess.SubprocessError):
        pass
    mem = 0
    for ln in open("/proc/meminfo"):
        if ln.startswith("MemAvailable:"):
            mem = int(ln.split()[1]) // 1024
    return cores or os.cpu_count() or 1, os.getloadavg()[0], mem


def disk_free_gb(path):
    t = dict(x.split("=") for x in os.environ.get("ZN_ORCA_TEST_HOST", "").split(",") if x)
    return float(t["disk"]) if "disk" in t else shutil.disk_usage(path).free / 1e9


def rank_budget(cap, cores, load):
    """시작할 때 한 번 정한다 — 물리 코어 − 2 를 안 넘고, 남이 쓰는 몫 (부하) 을 비켜 간다."""
    return min(cap, cores - 2, int(math.floor(cores - load - 1 + 1e-9)))


def plan_job(natoms, budget, mem_mb, mc_max=2500, mc_min=1200):
    """→ (랭크, maxcore MB). 랭크 × maxcore ≤ 남은 메모리의 75 %. 안 되면 None."""
    np_ = min(budget, 4 if natoms <= 3 else 8 if natoms <= 10 else budget)
    while np_ >= 1:
        mc = min(mc_max, int(0.75 * mem_mb / np_))
        if mc >= mc_min:
            return np_, mc
        np_ -= 1
    return None


GPU_LIB = re.compile(r"hpcx|nvhpc|cuda", re.I)


def lib_path(orca, keep_gpu=False):
    """ORCA 에게 줄 LD_LIBRARY_PATH — GPU 쪽 폴더 (nvhpc · hpcx · cuda) 를 뺀다. 넣어 두면 ORCA 가 GPU 용 MPI 를 물어 랭크마다 GPU 를 건드릴 수 있다."""
    d = os.path.dirname(orca)
    old = [x for x in os.environ.get("LD_LIBRARY_PATH", "").split(os.pathsep) if x and (keep_gpu or not GPU_LIB.search(x))]
    own = [x for x in (d, os.path.join(d, "lib")) if os.path.isdir(x)]
    return os.pathsep.join(old + [x for x in own if x not in old])


def mpi_pair(orca, ld):
    """ORCA 병렬 바이너리가 실제로 쓰는 libmpi 와 같은 설치의 mpirun 을 찾는다 — 짐작하지 않고 ldd 에게 묻는다."""
    d = os.path.dirname(orca)
    cand = [n for n in ("orca_leanscf_mpi", "orca_scf_mpi", "orca_startup_mpi", "orca_scfgrad_mpi") if os.path.exists(os.path.join(d, n))]
    cand += sorted(n for n in os.listdir(d) if n.endswith("_mpi") and n not in cand)
    if not cand:
        raise Refuse(f"ORCA 폴더에 병렬 바이너리 (*_mpi) 가 없다: {d}")
    p = subprocess.run(["ldd", os.path.join(d, cand[0])], env={**os.environ, "LD_LIBRARY_PATH": ld}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=60).stdout
    m = re.search(r"libmpi\.so\S*\s+=>\s+(/\S+)", p)
    if not m:
        raise Refuse(f"{cand[0]} 이 libmpi 를 못 찾는다 (ldd): {' '.join(x.strip() for x in p.splitlines() if 'libmpi' in x)[:160] or '줄 없음'}")
    lib = os.path.realpath(m.group(1)) if os.path.exists(m.group(1)) else m.group(1)
    roots = []
    for q in (m.group(1), lib):
        x = os.path.dirname(q)
        while x not in ("/", ""):
            roots.append(x); x = os.path.dirname(x)
    for r in roots:
        b = os.path.join(r, "bin", "mpirun")
        if os.path.exists(b):
            return cand[0], m.group(1), b
    if re.match(r"^/(usr/)?lib", m.group(1)) and os.path.exists("/usr/bin/mpirun"):
        return cand[0], m.group(1), "/usr/bin/mpirun"
    raise Refuse(f"libmpi ({m.group(1)}) 와 같은 설치의 mpirun 을 못 찾았다")


def orca_env(orca):
    ld = lib_path(orca)
    try:
        who, lib, mpirun = mpi_pair(orca, ld)
    except Refuse:                                         # GPU 쪽 폴더에만 libmpi 가 있는 기계 — 그것이라도 짝을 맞춰 쓴다 (아래에서 GPU 는 가린다)
        ld = lib_path(orca, keep_gpu=True)
        who, lib, mpirun = mpi_pair(orca, ld)
    env = {k: v for k, v in os.environ.items() if not re.match(r"^(OMPI|PMIX|PRTE)_", k)}
    env["LD_LIBRARY_PATH"] = ld
    env["PATH"] = os.path.dirname(mpirun) + os.pathsep + env.get("PATH", "")
    prefix = os.path.dirname(os.path.dirname(mpirun))
    if prefix != "/usr":
        env["OPAL_PREFIX"] = prefix
    else:
        env.pop("OPAL_PREFIX", None)
    env.update(OMP_NUM_THREADS="1", OMPI_ALLOW_RUN_AS_ROOT="1", OMPI_ALLOW_RUN_AS_ROOT_CONFIRM="1",
               CUDA_VISIBLE_DEVICES="", OMPI_MCA_pml="ob1",      # GPU 를 가린다 · 전송은 ob1 + self,vader 로 못 박는다 (UCX 가 끼면 btl 설정이 안 먹고 CUDA 를 연다)
               OMPI_MCA_hwloc_base_binding_policy="none", PRTE_MCA_hwloc_default_binding_policy="none")      # 코어에 묶지 않는다 — GPU pw.x 와 같은 0 번 코어에 몰리지 않게
    helper = os.path.join(REPO, "tools", "sdcp", "orca_mpi_env.sh")
    p = subprocess.run(["bash", "-c", '. "$1"; orca_mpi_env_apply; printf "%s\\n%s\\n" "${OMPI_MCA_btl:-}" "$MPI_BTL_NOTE"', "_", helper],
                       env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=60)
    o = p.stdout.splitlines()
    if p.returncode or len(o) < 2 or not o[0].startswith("self,"):
        raise Refuse(f"MPI 전송층 설정을 못 정했다 (orca_mpi_env.sh): {p.stdout.strip()[:200]}")
    env["OMPI_MCA_btl"] = o[0]                         # = mpirun --mca btl self,vader (4.x) · self,sm (5.x)
    return env, {"libmpi_from": who, "libmpi": lib, "mpirun": mpirun, "btl": o[1], "gpu_libs_dropped": ld != lib_path(orca, keep_gpu=True)}


def comm(pid):
    try:
        return open(f"/proc/{pid}/comm").read().strip()
    except OSError:
        return ""


def session_pids(sid):
    out = []
    for n in os.listdir("/proc"):
        if n.isdigit():
            try:
                f = open(f"/proc/{n}/stat").read().rsplit(")", 1)[1].split()
            except OSError:
                continue
            if f[3] == str(sid) and f[0] != "Z":
                out.append(int(n))
    return out


# ── 실행 ────────────────────────────────────────────────────────────────────
def now():
    return datetime.datetime.now().strftime("%m-%d %H:%M:%S")


def say(*a):
    print(f"[{now()}]", *a, flush=True)


def dump(path, d):
    t = path + ".tmp"
    with open(t, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1); f.write("\n")
    os.replace(t, path)


def set_aside(path, tag):
    k = 1
    while os.path.exists(f"{path}.{tag}_{k}"):
        k += 1
    os.rename(path, f"{path}.{tag}_{k}")
    return os.path.basename(f"{path}.{tag}_{k}")


def summary(row):
    return {k: row[k] for k in ("E", "G", "vmin", "cn", "dmean", "ncarb", "cycles", "hess")}


class Runner:
    def __init__(self, root, work, orca, cap=12, numhess="none", retry=False, min_np=4):
        self.root, self.work, self.cap, self.numhess, self.retry, self.min_np = root, work, cap, numhess, retry, min_np
        self.orca, self.child, self.cur = orca, None, None
        self.jobs, self.seal = check(root)
        self.decision = approved()
        if not orca.startswith("/"):
            raise Refuse(f"ORCA 는 절대경로로 준다 (병렬 실행이 요구한다): {orca}")
        if not os.access(orca, os.X_OK):
            raise Refuse(f"ORCA 를 실행할 수 없다: {orca}")
        if numhess not in ("none", "smd", "all"):
            raise Refuse("--numhess 는 none · smd · all")
        self.env, self.mpi = orca_env(orca)
        os.makedirs(work, exist_ok=True)
        free = disk_free_gb(work)
        if free < 5:
            raise Refuse(f"디스크 여유가 {free:.1f} GB 다 (5 GB 는 있어야 시작한다)")
        self.lock()

    # 잠금 — 같은 작업 폴더에 러너 둘을 막는다
    def lock(self):
        p = os.path.join(self.work, ".lock")
        try:
            os.mkdir(p)
        except FileExistsError:
            old = load(os.path.join(p, "pid")) or {}
            if alive(old.get("pid"), old.get("start")):
                raise Refuse(f"이미 돌고 있다 (러너 pid {old['pid']}) — 새로 시작하지 않는다")
            say(f"죽은 러너의 잠금을 치운다 (pid {old.get('pid', '모름')})")
        dump(os.path.join(p, "pid"), {"pid": os.getpid(), "start": proc_start(os.getpid())})
        b = load(os.path.join(self.work, "RUNNER.json")) or {}
        left = [q for q in session_pids(b["job_sid"]) if q != os.getpid()] if b.get("job_sid") and b.get("job_start") is not None else []
        if left and (alive(b["job_sid"], b["job_start"]) or any("orca" in comm(q) for q in left)):
            self.unlock()                               # 러너만 죽고 ORCA 가 남았다 — 이 도구는 스스로 끄지 않는다
            raise Refuse(f"앞 러너는 죽었는데 그 ORCA ({b.get('job')}) 가 아직 돈다 — 끝나길 기다리거나 'kill {' '.join(map(str, left))}' 로 끈 뒤 다시 붙인다")

    def unlock(self):
        shutil.rmtree(os.path.join(self.work, ".lock"), ignore_errors=True)

    def kill_child(self):
        c = self.child
        if c is None or c.poll() is not None:
            return
        for s, wait in ((signal.SIGTERM, 10), (signal.SIGKILL, 5)):
            for pid in session_pids(c.pid):
                try:
                    os.kill(pid, s)
                except OSError:
                    pass
            t = time.time()
            while time.time() - t < wait and session_pids(c.pid):
                time.sleep(0.2)
            if not session_pids(c.pid):
                break
        try:
            c.wait(5)
        except subprocess.TimeoutExpired:
            pass

    def on_signal(self, num, _frame):
        say(f"신호 {num} — 돌던 ORCA 를 끄고 멈춘다 (끝난 잡은 그대로 · 다시 붙이면 이어 돈다)")
        self.kill_child()
        if self.cur:
            r = load(os.path.join(self.work, self.cur, "receipt.json")) or {}
            r.update(state="interrupted", ended=now(), signal=num)
            dump(os.path.join(self.work, self.cur, "receipt.json"), r)
        self.mark("STOPPED.txt", f"신호 {num} 로 멈춤")
        self.unlock()
        os._exit(143)

    def mark(self, name, text):
        for n in ("END.txt", "STOPPED.txt"):
            p = os.path.join(self.work, n)
            if os.path.exists(p):
                os.remove(p)
        with open(os.path.join(self.work, name), "w", encoding="utf-8") as f:
            f.write(f"{now()} {text}\n")

    def board(self, **k):
        d = load(os.path.join(self.work, "RUNNER.json")) or {}
        d.update(k)
        dump(os.path.join(self.work, "RUNNER.json"), d)

    def run_job(self, job, budget):
        name = job["job"]
        d = os.path.join(self.work, name)
        sealed = open(os.path.join(self.root, job["input"]), encoding="ascii").read()
        core = core_text(sealed, self.numhess, job["env"])
        st, rec = job_state(self.work, name)
        if st != "absent":
            same = (rec or {}).get("core_sha256") == sha_text(core)
            row = read_job(self.root, self.work, job) if st in ("done", "failed") else None
            if row and row["ok"]:                           # 끝난 계산은 다시 안 돌린다 (판독만 고친 뒤 다시 붙인 경우도 여기로 온다)
                if not same:
                    raise Refuse(f"{name}: 끝난 잡과 지금 설정이 다르다 (수치 헤시안 선택?) — 섞지 않는다. 새 작업 폴더로 돌린다")
                if st == "failed":
                    rec.update(state="done", why=None, code=None, reread=now(), summary=summary(row))
                    dump(os.path.join(d, "receipt.json"), rec)
                say(f"  이미 끝남  {name}")
                return row
            if row and same and not self.retry:
                say(f"  멈춘 잡    {name} — {' · '.join(row['why'])} (다시 돌리려면 블록의 RETRY=1)")
                return row
            say(f"  앞의 {name} 폴더를 옆으로 옮긴다 → {set_aside(d, 'interrupted' if st == 'interrupted' else 'failed')}")
        natoms = len(read_xyz(os.path.join(self.root, "starts", job["start"])))
        mem = host_facts()[2]
        pl = plan_job(natoms, budget, mem)
        if pl is None:
            raise Refuse(f"남은 메모리가 모자라다 ({mem} MB) — {name} 을 시작하지 않는다")
        np_, mc = pl
        os.makedirs(d)
        exe = exec_text(core, np_, mc)
        with open(os.path.join(d, name + ".inp"), "w", encoding="ascii", newline="\n") as f:
            f.write(exe)
        shutil.copy(os.path.join(self.root, "starts", job["start"]), os.path.join(d, name + "_start.xyz"))
        rec = {"schema": "zn_orca_receipt/v1", "job": name, "state": "running", "runner_pid": os.getpid(), "runner_start": proc_start(os.getpid()), "started": now(), "t0": time.time(),
               "sealed_sha256": sha_text(sealed), "core_sha256": sha_text(core), "executed_sha256": sha_text(exe), "numhess": self.numhess,
               "봉인_입력과_다른_줄": [ln for ln in exe.split("\n") if ADDED.match(ln)] + (["! 줄의 Freq → NumFreq"] if core != sealed else []),
               "seal_sha256": self.seal, "decision": self.decision, "card_sha256": sha(CARD), "np": np_, "maxcore_mb": mc, "mem_available_mb": mem, "command": f"{self.orca} {name}.inp", "mpi": self.mpi,
               "tool_sha256": sha(os.path.abspath(__file__))}
        dump(os.path.join(d, "receipt.json"), rec)
        say(f"  ▶ {name}  ({np_} 랭크 × {mc} MB · 남은 메모리 {mem / 1024:.1f} GB)")
        self.cur = name
        with open(os.path.join(d, name + ".out"), "wb") as f:
            self.child = subprocess.Popen([self.orca, name + ".inp"], cwd=d, env=self.env, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT,
                                          start_new_session=True, preexec_fn=lambda: os.nice(5))
            self.board(job=name, job_sid=self.child.pid, job_start=proc_start(self.child.pid), job_t0=time.time(), np=np_, maxcore_mb=mc)
            rc = self.child.wait()
        self.child = None
        out = os.path.join(d, name + ".out")
        rec.update(state="done", ended=now(), wall_s=round(time.time() - rec["t0"], 1), rc=rc, out_sha256=sha(out))
        dump(os.path.join(d, "receipt.json"), rec)
        row = read_job(self.root, self.work, job)
        if not row["ok"]:
            rec["state"] = "failed"; rec["why"] = row["why"]; rec["code"] = row["code"]
        rec["version"] = row["version"]
        fx = os.path.join(d, name + ".xyz")
        if row["ok"] and os.path.exists(fx):
            shutil.copy(fx, os.path.join(d, name + "_final.xyz")); rec["final_xyz_sha256"] = sha(fx)
        rec["summary"] = summary(row)
        dump(os.path.join(d, "receipt.json"), rec)
        self.cur = None
        self.board(job=None, job_sid=None, job_start=None)
        if row["ok"]:
            say(f"  끝 {name}  {rec['wall_s'] / 60:.1f} 분 · 이완 {row['cycles']} 바퀴" + (f" · 가장 낮은 진동수 {row['vmin']:.0f} cm⁻¹" if row["vmin"] is not None else ""))
        else:
            say(f"  ⛔ {name}: {' · '.join(row['why'])}")
            tail = [ln.rstrip()[:150] for ln in open(out, encoding="utf-8", errors="replace").read().splitlines() if ln.strip()][-6:]
            for ln in tail:
                print("      |", ln, flush=True)
        return row

    def go(self, stages):
        for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            signal.signal(s, self.on_signal)
        cores, load1, mem = host_facts()
        budget = rank_budget(self.cap, cores, load1)
        say(f"봉인 {self.seal[:16]} · 물리 코어 {cores} · 부하 {load1:.1f} · 남은 메모리 {mem / 1024:.1f} GB → 랭크 상한 {budget} · MPI {self.mpi['btl']} · {self.mpi['mpirun']}")
        if budget < self.min_np:
            say(f"⛔ 기계가 바쁘다 — 비켜서 쓸 코어가 {max(0, budget)} 개뿐이다 (최소 {self.min_np}). 아무것도 시작하지 않았다.")
            return 3
        for n in ("END.txt", "STOPPED.txt"):
            if os.path.exists(os.path.join(self.work, n)):
                os.remove(os.path.join(self.work, n))
        self.board(pid=os.getpid(), start=proc_start(os.getpid()), started=now(), t0=time.time(), budget=budget, cores=cores, stages=stages, numhess=self.numhess, seal=self.seal, stage=None, job=None)
        blocked = {}
        for s in stages:
            if s in blocked:
                msg = f"{STAGE_NAME[s]}를 열지 못한다 — {blocked[s]}"
                say("⛔ " + msg); self.mark("STOPPED.txt", msg); return 4
            say(f"══ {STAGE_NAME[s]} ══"); self.board(stage=s)
            for job in [j for j in self.jobs if j["stage"] == s]:
                if job["env"] == "cpcm" and "cpcm" in blocked:
                    say(f"  건너뜀 {job['job']} — CPCM 프로브가 안 됐다"); continue
                row = self.run_job(job, budget)
                if row["ok"]:
                    continue
                if s == "probe":
                    for b in job["blocks"]:
                        blocked.setdefault(b, f"프로브 {job['job']}: {' · '.join(row['why'])}")
                    if job["env"] == "cpcm":
                        blocked["cpcm"] = "1"
                    if row["code"] == "hessian" and (self.numhess == "none" or (self.numhess == "smd" and job["env"] in ("gas", "cpcm"))):
                        sw = "all" if job["env"] in ("gas", "cpcm") else "smd"
                        say(f"     해석 헤시안이 {ENV_NAME[job['env']]} 에서 안 되는 것이면 블록의 NUMHESS 를 {sw} 로 바꿔 다시 붙인다 (수치 헤시안 · 봉인 입력은 그대로).")
                    if row["code"] == "version":
                        msg = f"ORCA 판이 다르다 ({row['version']})"; self.mark("STOPPED.txt", msg); return 4
                    if "0" in job["blocks"]:                # 아래 잡이 다 기대는 프로브 — 바로 멈춘다
                        msg = f"프로브가 멈췄다 — {job['job']}: {' · '.join(row['why'])}"
                        self.mark("STOPPED.txt", msg); say("⛔ " + msg); return 4
                elif job["role"] == "gate" and not job["species"].startswith("zn_w5_pr_"):
                    msg = f"{job['job']}: {' · '.join(row['why'])}"
                    self.mark("STOPPED.txt", msg); say("⛔ 멈춘다 — " + msg); return 4
            if s != "probe":
                v, L = judge(read_all(self.root, self.work, self.jobs), s)
                txt = [f"── {STAGE_NAME[s]} 판정 (기준은 계산 전에 정한 것)"] + L + [f"  판정: {VERDICT[v]}"]
                print("\n".join(txt), flush=True)
                with open(os.path.join(self.work, f"VERDICT_{s}.txt"), "w", encoding="utf-8") as f:
                    f.write("\n".join(txt) + "\n")
                if v != "pass":
                    self.mark("STOPPED.txt", f"{STAGE_NAME[s]} 판정: {VERDICT[v]}")
                    return 5 if v == "stop" else 4
        self.mark("END.txt", " · ".join(STAGE_NAME[s] for s in stages) + " 끝")
        say("══ 끝 ══")
        return 0


# ── 감시 화면 ────────────────────────────────────────────────────────────────
def cells(s):
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


def cut(s, width):
    """화면 칸 수로 자른다 (한글은 두 칸) — watch 가 줄을 접지 않게."""
    if cells(s) <= width:
        return s
    out, n = [], 0
    for c in s:
        n += 2 if unicodedata.east_asian_width(c) in "WF" else 1
        if n > width - 1:
            break
        out.append(c)
    return "".join(out) + "…"


def hm(sec):
    return "—" if sec is None else f"{int(sec // 3600)} h {int(sec % 3600 // 60):02d} m"


def cpu_of(pids):
    def t():
        s = 0
        for p in pids:
            try:
                f = open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split(); s += int(f[11]) + int(f[12])
            except OSError:
                pass
        return s
    a = t(); time.sleep(0.4); b = t()
    return (b - a) / os.sysconf("SC_CLK_TCK") / 0.4 * 100


def status(root, work, width=150, full=False):
    """감시 화면 한 장 — 중요한 줄이 위 (watch 는 창 높이만큼만 보여 준다). 끝난 잡 목록은 맨 아래."""
    L = [f"══ Zn ORCA · 첫 점검 (0 · 1 단계) · 폴더 {os.path.basename(work.rstrip('/'))} · {datetime.datetime.now():%m-%d %H:%M:%S} ══"]
    b = load(os.path.join(work, "RUNNER.json"))
    if b is None:
        return "\n".join(L + ["러너     아직 시작 전 (기록이 없다)"])
    warn = []
    try:
        jobs, _ = check(root)
    except Refuse as x:
        jobs = job_table(); warn.append(f"봉인: {x}")
    run = alive(b.get("pid"), b.get("start"))
    end, stop = (os.path.exists(os.path.join(work, n)) for n in ("END.txt", "STOPPED.txt"))
    word = "도는 중" if run and not end and not stop else "끝" if end else "멈춤" if stop else "사라짐 — 끝 표시 없이 꺼졌다 (블록을 다시 붙이면 이어 돈다)"
    L.append(f"러너     {word} · pid {b.get('pid')} · 시작 {b.get('started')}" + (f" · {hm(time.time() - b['t0'])} 째" if run and b.get("t0") else ""))
    L.append(f"폴더     {work.replace(os.path.expanduser('~') + '/', '~/')}")
    st = {j["job"]: job_state(work, j["job"]) for j in jobs}
    bar = []
    for s in STAGES:
        js = [j for j in jobs if j["stage"] == s]
        nd = sum(st[j["job"]][0] == "done" for j in js)
        nf = sum(st[j["job"]][0] in ("failed", "interrupted") for j in js)
        judged = s == "probe" or os.path.exists(os.path.join(work, f"VERDICT_{s}.txt"))
        c = "진행" if run and b.get("stage") == s and not end and not stop else "끝" if nd + nf and judged and (nd + nf == len(js) or s != "probe") else "대기" if not nd + nf else "멈춤"
        bar.append(f"[{c}] {STAGE_NAME[s]} {nd}/{len(js)}" + (f" (안 된 잡 {nf})" if nf else ""))
    L.append("단계     " + " → ".join(bar))
    done, live = [], []
    for j in jobs:
        state, rec = st[j["job"]]
        nm = f"{j['job']:<25s}"
        if state == "done":
            m = rec.get("summary") or {}
            bits = [f"E {m['E']:.6f} Eh" if m.get("E") is not None else "E —", f"이완 {m.get('cycles')} 바퀴"]
            if m.get("vmin") is not None:
                bits.append(f"가장 낮은 진동수 {m['vmin']:.0f} cm⁻¹" + (" (작은 허수)" if m["vmin"] < 0 else ""))
            if m.get("cn"):
                bits.append(f"배위 {m['cn']} · Zn–O {m['dmean']:.3f} Å")
            done.append(f"  [끝]   {nm} {' · '.join(bits)} · {hm(rec.get('wall_s'))}")
        elif state == "failed":
            live.append(f"  [멈춤] {nm} {' · '.join(rec.get('why') or ['—'])}")
        elif state == "interrupted":
            live.append(f"  [멈춤] {nm} 끝나기 전에 꺼졌다 (다시 붙이면 이 잡은 처음부터)")
        elif state == "running":
            out = os.path.join(work, j["job"], j["job"] + ".out")
            t = open(out, encoding="utf-8", errors="replace").read() if os.path.exists(out) else ""
            p = parse_out(t)
            it = re.findall(r"^\s*(\d+)\s+-?\d+\.\d{6,}\s+-?\d+\.\d+", t[t.rfind("SCF ITERATIONS"):] if "SCF ITERATIONS" in t else "", re.M)
            nd2 = re.findall(r"displaced geometry\s+(\d+)\s+\(of\s+(\d+)\)", t)
            bits = [("진동수" + (f" {nd2[-1][0]}/{nd2[-1][1]}" if nd2 else "")) if p["converged"] else f"이완 {p['cycles']} 바퀴째", f"SCF {it[-1]} 번째" if it else "SCF —",
                    f"E {p['E_last']:.6f} Eh" if p["E_last"] is not None else "E —"]
            if p["gmax"] is not None:
                bits.append(f"최대 기울기 {p['gmax']:.1e} (문턱 {p['gtol']:.0e})")
            live.append(f"  [진행] {nm} {' · '.join(bits)} · {hm(time.time() - rec['t0'])}")
            if os.path.exists(out) and time.time() - os.path.getmtime(out) > 1800:
                warn.append(f"출력이 {int((time.time() - os.path.getmtime(out)) / 60)} 분째 그대로다 — 멈춘 것인지 큰 스텝인지는 아래 CPU 줄로 가른다")
    L += live
    wait = [j["job"] for j in jobs if st[j["job"]][0] == "absent"]
    if wait:
        L.append(f"  [대기] {len(wait)} 잡 · 다음 {wait[0]}")
    cores, load1, mem = host_facts()
    if run and b.get("job_sid"):
        ps = session_pids(b["job_sid"])
        L.append(f"CPU      ORCA {b.get('np')} 랭크 · 프로세스 {len(ps)} 개 · 합계 {cpu_of(ps):.0f} % · 기계 부하 {load1:.1f} / 물리 코어 {cores}")
        if not ps:
            warn.append("ORCA 프로세스가 안 보인다 (방금 끝났거나 꺼졌다)")
    else:
        L.append(f"CPU      ORCA 없음 · 기계 부하 {load1:.1f} / 물리 코어 {cores}")
    L.append(f"메모리   남은 {mem / 1024:.1f} GB" + (f" · 이 잡 한도 {b.get('np')} × {b.get('maxcore_mb')} MB" if run and b.get("job_sid") else ""))
    L.append(f"옆 잡    pw.x {sum(comm(n) == 'pw.x' for n in os.listdir('/proc') if n.isdigit())} 개 (GPU 쪽 · 여기서는 건드리지 않는다)")
    L += [f"⚠        {w}" for w in warn]
    if end or stop:
        L.append(f"{'끝  ' if end else '멈춤'}     " + open(os.path.join(work, "END.txt" if end else "STOPPED.txt"), encoding="utf-8").read().strip())
    vs = [os.path.join(work, f"VERDICT_{s}.txt") for s in ("0", "1")]
    for v in vs:
        if os.path.exists(v):
            L += open(v, encoding="utf-8").read().rstrip().split("\n")
    if not any(map(os.path.exists, vs)):
        L.append("판정     아직 (기준은 계산 전에 정했다 = 카드 §4 · 벗어나면 고쳐 맞추지 않고 멈춘다)")
    if done:
        L += [f"끝난 잡 {len(done)}"] + (done if full else done[-8:])
    return "\n".join(ln if full else cut(ln, width) for ln in L)


# ── 표 ──────────────────────────────────────────────────────────────────────
def table(rows):
    L = [f"{'잡':<27s} {'상태':<6s} {'E (Eh)':>18s} {'G (Eh · 대칭수 1 · 1 atm)':>22s} {'낮은 ν':>8s} {'배위':>3s} {'Zn–O 평균 (범위) Å':<24s} 까닭"]
    for r in rows.values():
        dz = f"{r['dmean']:.3f} ({min(r['d']):.3f}–{max(r['d']):.3f})" if r["d"] else "—"
        L.append(f"{r['job']:<27s} {('쓸 수 있음' if r['ok'] else r['state']):<6s} {('—' if r['E'] is None else format(r['E'], '.9f')):>18s} "
                 f"{('—' if r['G'] is None else format(r['G'], '.8f')):>22s} {('—' if r['vmin'] is None else format(r['vmin'], '.1f')):>8s} "
                 f"{('—' if r['cn'] is None else r['cn']):>3} {dz:<24s} {' · '.join(r['why'])}")
    return "\n".join(L)


# ── 시험 ────────────────────────────────────────────────────────────────────
def fake_install(d, py=None):
    """가짜 ORCA 설치 — bin 이름 · ldd · mpirun 까지. 시험만 쓴다."""
    o = os.path.join(d, "orca-6.1.1"); m = os.path.join(d, "ompi")
    os.makedirs(o); os.makedirs(os.path.join(m, "bin")); os.makedirs(os.path.join(m, "lib")); os.makedirs(os.path.join(d, "bin"))
    fo = os.path.join(HERE, "fake_orca.py")

    def sh(p, t):
        with open(p, "w") as f:
            f.write(t)
        os.chmod(p, 0o755)
    sh(os.path.join(o, "orca"), f"#!/usr/bin/env bash\nexec {py or sys.executable} -c 'import runpy,sys; sys.argv[0]=sys.argv.pop(1); sys.path.insert(0,\"{HERE}\"); import fake_orca; sys.exit(fake_orca.main())' \"$0\" \"$@\"\n")
    sh(os.path.join(o, "orca_leanscf_mpi"), "#!/bin/sh\n")
    open(os.path.join(m, "lib", "libmpi.so.40"), "w").close()
    sh(os.path.join(m, "bin", "mpirun"), "#!/bin/sh\necho 'mpirun (Open MPI) 4.1.6'\n")
    sh(os.path.join(d, "bin", "ldd"), f"#!/bin/sh\necho '\tlibmpi.so.40 => {m}/lib/libmpi.so.40 (0x00007f00)'\n")
    return os.path.join(o, "orca")


def selftest():
    global CARD, LEDGER
    ok = bad = 0

    def chk(c, m):
        nonlocal ok, bad
        print(("  ⭕ " if c else "  ⛔ ") + m)
        ok, bad = (ok + 1, bad) if c else (ok, bad + 1)
    T = tempfile.mkdtemp(prefix="zn_orca_"); real = CARD, LEDGER
    keep = {k: os.environ.get(k) for k in ("PATH", "FAKE_ORCA_PLAN", "FAKE_ORCA_SHIFT", "FAKE_ORCA_LOG", "ZN_ORCA_TEST_HOST", "FAKE_ORCA_CYCLES", "FAKE_ORCA_SLEEP", "LD_LIBRARY_PATH")}
    try:
        root = os.path.join(T, "set")
        shutil.copytree(os.path.join(SET, "starts"), os.path.join(root, "starts"))
        n = build(root); s1 = seal(root)
        J, s2 = check(root)
        chk(n == len(J) == len({j["job"] for j in J}) and s1 == s2, f"짓기 → 봉인 → 대조가 같다 (잡 {n} · 이름이 겹치지 않는다)")
        if os.path.exists(os.path.join(SET, "SHA256SUMS")):
            chk(sha(os.path.join(SET, "SHA256SUMS")) == s1, "저장소의 봉인 입력 = 지금 도구가 다시 지은 것")
        t = open(os.path.join(root, "inputs", "zn_w6_r2_smd.inp")).read()
        chk("! r2SCAN-3c TightSCF TightOpt Freq SMD(WATER)\n" in t and "* xyz 2 1\n" in t, "SMD 입력의 낱말 · 전하")
        t = open(os.path.join(root, "inputs", "zn_w5_pr_mono_b3g_smd.inp")).read()
        chk("! B3LYP/G def2-TZVPP TightSCF TightOpt SMD(WATER)\n" in t and "* xyz 1 1\n" in t and "D3" not in t and "D4" not in t, "문헌 재현 입력: B3LYP/G · 분산 없음 · 전하 +1")
        chk("SMD(WATER) SMD18" in open(os.path.join(root, "inputs", "i2_r2_smd18.inp")).read(), "요오드 입력에만 SMD18")
        q = {j["species"]: j["charge"] for j in J}
        chk(q["zn_w6"] == 2 and q["acetate"] == q["propionate"] == -1 and all(v == 1 for k, v in q.items() if k.startswith(("zn_w5_ac", "zn_w5_pr"))), "전하: 수화 아연 +2 · 음이온 −1 · 착물 +1")
        el = {"H": 1, "C": 6, "O": 8, "Zn": 30, "I": 53}
        chk(all((sum(el[e] for e, _ in read_xyz(os.path.join(root, "starts", j["start"]))) - j["charge"]) % 2 == 0 for j in J), "전자 수가 모두 짝수 (닫힌 껍질 단일항)")
        # ── 봉인을 건드리면
        r2 = os.path.join(T, "t1"); shutil.copytree(root, r2)
        with open(os.path.join(r2, "inputs", "zn_w6_r2_gas.inp"), "a") as f:
            f.write("# x\n")
        try:
            check(r2); chk(False, "⛔음성: 봉인된 입력이 바뀌면 거부한다")
        except Refuse as x:
            chk("바뀌었다" in str(x), "⛔음성: 봉인된 입력이 바뀌면 거부한다")
        seal(r2, force=True)
        try:
            check(r2); chk(False, "⛔음성: 다시 봉인해도 시작 구조에서 지은 것과 다르면 거부")
        except Refuse as x:
            chk("다시 지으면" in str(x), "⛔음성: 바꾼 뒤 다시 봉인해도 '시작 구조에서 지은 것' 과 다르면 거부한다")
        r3 = os.path.join(T, "t2"); shutil.copytree(root, r3); open(os.path.join(r3, "inputs", "extra.inp"), "w").close()
        try:
            check(r3); chk(False, "⛔음성: 목록에 없는 입력")
        except Refuse as x:
            chk("더 있음" in str(x), "⛔음성: 봉인 목록에 없는 입력이 있으면 거부한다")
        try:
            seal(root); chk(False, "⛔음성: 두 번 봉인")
        except Refuse:
            chk(True, "⛔음성: --reseal 없이 두 번 봉인하지 않는다")
        # ── 랭크 · 메모리
        chk(rank_budget(12, 20, 1.2) == 12 and rank_budget(32, 20, 0.0) == 18 and rank_budget(12, 10, 0.5) == 8, "랭크 상한: 정한 값과 물리 코어 − 2 를 안 넘는다")
        chk(rank_budget(12, 10, 3.2) == 5 and rank_budget(12, 10, 9.0) == 0, "랭크 상한: 남이 쓰는 몫을 비켜 간다")
        chk(plan_job(26, 12, 60000) == (12, 2500) and plan_job(3, 12, 60000)[0] == 4 and plan_job(10, 12, 60000)[0] == 8, "작은 분자는 랭크를 줄인다")
        a = plan_job(26, 12, 12000)
        chk(a is not None and a[0] * a[1] <= 0.75 * 12000 and a[1] >= 1200, "메모리가 적으면 랭크 × maxcore 를 75 % 안으로 줄인다")
        chk(plan_job(26, 12, 1000) is None, "⛔음성: 메모리가 너무 적으면 시작하지 않는다")
        # ── 실행 입력
        s = open(os.path.join(root, "inputs", "h2o_r2_smd.inp")).read()
        x = exec_text(core_text(s, "none", "smd"), 4, 2500)
        chk(strip_added(x) == s and "%pal nprocs 4 end\n%maxcore 2500\n" in x, "실행 입력은 두 줄만 다르다")
        n1 = core_text(s, "smd", "smd")
        chk(n1 == s.replace(" Freq ", " NumFreq ") != s and core_text(s, "smd", "gas") == s and core_text(s, "all", "gas") == n1 and core_text(s, "none", "smd") == s, "수치 헤시안 선택은 낱말 하나만 바꾼다 (smd = SMD 잡만 · all = 모두)")
        # ── 비준 — 지어낸 원장으로 시험한다 (진짜 원장은 읽지도 쓰지도 않는다)
        LEDGER = os.path.join(T, "ledger.json")
        good = {"id": DECISION, "decision_state": "active", "ratification": {"state": "ratified"}, "card_sha256": sha(CARD)}

        def refused(entries, frag):
            if entries is None:
                if os.path.exists(LEDGER):
                    os.remove(LEDGER)
            else:
                dump(LEDGER, {"decisions": entries})
            try:
                approved(); return False
            except Refuse as x:
                return frag in str(x)
        chk(refused(None, "못 읽었다") and refused([], "못 읽었다") and refused([{"id": "D-x"}], "0 개") and refused([good, good], "2 개"), "⛔음성: 원장이 없거나 · 그 결정이 없거나 · 둘이면 시작하지 않는다")
        chk(refused([{**good, "decision_state": "proposed"}], "비준되지 않았다 (원장: proposed)") and refused([{k: v for k, v in good.items() if k != "ratification"}], "비준되지 않았다") and refused([{**good, "decision_state": "superseded"}], "superseded"),
            "⛔음성: proposed · 비준 기록이 없는 active · 대체된 결정이면 시작하지 않는다")
        card0 = CARD; CARD = os.path.join(T, "card.json"); shutil.copy(card0, CARD)
        with open(CARD, "a") as f:
            f.write(" ")
        chk(refused([good], "비준한 판과 다르다"), "⛔음성: 비준한 뒤 카드가 한 글자라도 바뀌면 시작하지 않는다")
        os.remove(CARD); chk(refused([good], "비준한 판과 다르다"), "⛔음성: 카드가 없으면 시작하지 않는다")
        CARD = card0
        dump(LEDGER, {"decisions": [{"id": "D-x"}, {**good, "decision_state": "proposed"}]})
        try:
            Runner(root, os.path.join(T, "w_prop"), "/bin/true"); chk(False, "⛔음성: 러너가 비준을 본다")
        except Refuse as x:
            chk("비준되지 않았다" in str(x) and not os.path.exists(os.path.join(T, "w_prop")), "⛔음성: 비준 전이면 러너가 작업 폴더도 안 만들고 물러난다")
        dump(LEDGER, {"decisions": [{"id": "D-x"}, good]})
        chk(approved() == DECISION, "양성: active · ratified · 같은 카드면 지나간다")
        # ── 가짜 ORCA 로 끝까지
        orca = fake_install(os.path.join(T, "fake"))
        os.environ["PATH"] = os.path.join(T, "fake", "bin") + os.pathsep + os.environ["PATH"]
        os.environ["ZN_ORCA_TEST_HOST"] = "cores=10,load=1.0,mem=40000,disk=100"
        os.environ["FAKE_ORCA_CYCLES"] = "2"
        for k in ("FAKE_ORCA_PLAN", "FAKE_ORCA_SHIFT", "FAKE_ORCA_SLEEP"):
            os.environ.pop(k, None)

        import contextlib
        import io

        def go(work, stages=("probe", "0", "1"), plan="", shift="", **k):
            os.environ["FAKE_ORCA_PLAN"], os.environ["FAKE_ORCA_SHIFT"] = plan, shift
            old = [signal.getsignal(z) for z in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)]
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf):
                    r = Runner(root, work, orca, **k)
                    try:
                        rc = r.go(list(stages))
                    finally:
                        r.unlock()
            finally:
                for z, h in zip((signal.SIGTERM, signal.SIGINT, signal.SIGHUP), old):
                    signal.signal(z, h)
            return rc, buf.getvalue()
        os.environ["FAKE_ORCA_LOG"] = os.path.join(T, "log")
        W = os.path.join(T, "w_ok")
        rc, o = go(W)
        rows = read_all(root, W, J)
        chk(rc == 0 and all(r["ok"] for r in rows.values()), f"양성: 프로브 → 0 단계 → 1 단계 → 끝 (rc {rc} · 쓸 수 있는 잡 {sum(r['ok'] for r in rows.values())}/{len(J)})")
        chk(os.path.exists(os.path.join(W, "END.txt")) and o.count("판정: 통과") == 2, "양성: 판정 두 번 통과 · 끝 표시")
        lg = open(os.path.join(T, "log")).read()
        chk(lg.count("OMPI_MCA_btl=self,vader") == len(J) and "OMP=1" in lg, "양성: 모든 잡이 self,vader · OMP 1 로 돌았다")
        rec = load(os.path.join(W, "zn_w6_r2_gas", "receipt.json"))
        chk(rec["decision"] == DECISION and rec["np"] == 8 and rec["봉인_입력과_다른_줄"] == ["%pal nprocs 8 end", "%maxcore 2500"] and rec["mpi"]["mpirun"].endswith("/ompi/bin/mpirun"), "양성: 영수증에 비준한 결정 · 랭크 · 다른 줄 · mpirun 이 남는다")
        v = rxn(rows, ["zn_w6_r2_gas"], ["zn_w5_r2_gas", "h2o_r2_gas"], "E")
        chk(abs(v - 1.10) < 1e-6, "양성: 반응 에너지 셈 (지어낸 +1.10 이 그대로 나온다)")
        g = rows["h2o_r2_gas"]
        p = parse_out(open(os.path.join(W, "h2o_r2_gas", "h2o_r2_gas.out")).read())
        chk(abs((g["G"] - p["G"]) - (p["srot"] - p["srot1"])) < 1e-12 and g["G"] < p["G"], "양성: 물의 대칭수 2 → 1 로 옮긴다 (엔트로피가 늘어 G 가 내려간다)")
        dG = rxn(rows, ["zn_w6_r2_smd"], ["zn_w5_r2_smd", "h2o_r2_smd"], "G")
        raw = (rows["zn_w5_r2_smd"]["G"] + rows["h2o_r2_smd"]["G"] - rows["zn_w6_r2_smd"]["G"]) * EV
        chk(abs(dG - raw - STD_1M - STD_WATER) < 1e-9 and abs(STD_1M - 0.0821) < 2e-4 and abs(STD_WATER - 0.1031) < 2e-4, "양성: 표준 상태 항 (+0.082 · 물 +0.103 eV)")
        # ── 다시 불러도 다시 안 돌린다
        before = open(os.path.join(T, "log")).read().count("\n")
        rc, o = go(W)
        chk(rc == 0 and open(os.path.join(T, "log")).read().count("\n") == before, "양성: 다시 붙이면 끝난 잡은 다시 안 돈다")
        st = status(root, W)
        chk("══ Zn ORCA" in st and "[끝] 프로브 5/5 → [끝] 0 단계 8/8 → [끝] 1 단계 9/9" in st and st.count("판정: 통과") == 2 and "러너     끝" in st and len(st.split("\n")) < 50, f"감시 화면: 끝난 모습 ({len(st.split(chr(10)))} 줄)")
        # ── 수준 섞임
        for lab, l, r in (("SMD 물 + 기체 덩어리", ["zn_w6_r2_gas"], ["zn_w5_r2_gas", "h2o_r2_smd"]), ("B3LYP + r2SCAN-3c", ["zn_w6_b3g_smd", "acetate_r2_smd"], ["zn_w5_ac_mono_r2_smd", "h2o_r2_smd"])):
            try:
                rxn(rows, l, r, "E"); chk(False, f"⛔음성: 수준 섞임 ({lab})")
            except LevelMix:
                chk(True, f"⛔음성: 한 식에 수준이 섞이면 거부한다 ({lab})")
        mix = {k: dict(v) for k, v in rows.items()}; mix["h2o_r2_smd"]["hess"] = "num"
        try:
            rxn(mix, ["zn_w6_r2_smd"], ["zn_w5_r2_smd", "h2o_r2_smd"], "G"); chk(False, "⛔음성: 헤시안 섞임")
        except LevelMix:
            chk(True, "⛔음성: ΔG 식에 해석 · 수치 헤시안이 섞이면 거부한다")
        # ── 끝난 뒤 건드리기
        W2 = os.path.join(T, "w_tam"); shutil.copytree(W, W2)
        with open(os.path.join(W2, "zn_w6_r2_gas", "zn_w6_r2_gas.inp"), "a") as f:
            f.write("%cpcm smd true end\n")
        r = read_job(root, W2, next(j for j in J if j["job"] == "zn_w6_r2_gas"))
        chk(not r["ok"] and "봉인 입력과 다르다" in " ".join(r["why"]), "⛔음성: 실행 폴더의 입력을 바꾸면 그 값은 안 쓴다")
        op = os.path.join(W2, "zn_w5_r2_gas", "zn_w5_r2_gas.out"); t = open(op).read()
        open(op, "w").write(t.replace("FINAL SINGLE POINT ENERGY", "FINAL SINGLE POINT ENERGY ", 1))
        r = read_job(root, W2, next(j for j in J if j["job"] == "zn_w5_r2_gas"))
        chk(not r["ok"] and "영수증" in " ".join(r["why"]), "⛔음성: 출력이 영수증 뒤에 바뀌면 안 쓴다")
        # ── 잡 하나씩 고장
        zn6 = next(j for j in J if j["job"] == "zn_w6_r2_gas")
        cases = [("dropatom", "원소 수가 다르다", "원소 수"), ("noend", "정상 종료", "정상 종료 줄 없음"), ("imag", "허수 모드 -45.3", "허수 모드"), ("ptransfer", "양성자", "양성자 이동"),
                 ("oldver", "ORCA 판이 6.0.0", "다른 ORCA 판"), ("scf", "SCF 미수렴", "SCF 미수렴"), ("noopt", "이완 미수렴", "이완 미수렴"), ("mpi", "MPI", "MPI 오류"),
                 ("killself", "꺼졌다", "중간에 꺼짐"), ("nohess", "헤시안", "헤시안 없음"), ("syntax", "입력 문법", "입력 문법")]
        for i, (m, key, lab) in enumerate(cases):
            w = os.path.join(T, f"w_{m}")
            rc, o = go(w, stages=("probe", "0"), plan=f"zn_w6_r2_gas={m}")
            r = read_job(root, w, zn6)
            chk(rc == 4 and not r["ok"] and key in " ".join(r["why"]) and os.path.exists(os.path.join(w, "STOPPED.txt")) and not os.path.exists(os.path.join(w, "zn_w5_r2_gas")),
                f"⛔음성: {lab} → 거기서 멈추고 다음 잡을 안 돌린다 (rc {rc} · {' · '.join(r['why'])[:60]})")
        r = read_job(root, os.path.join(T, "w_dropatom"), zn6)
        chk(r["cn"] is None, "⛔음성: 원소 수가 다르면 배위수도 내지 않는다")
        rc, o = go(os.path.join(T, "w_noend"), stages=("probe", "0"))
        chk(rc == 4 and "RETRY=1" in o and "failed_1" not in o, "⛔음성: 멈춘 잡은 --retry 없이 다시 안 돈다")
        rc, o = go(os.path.join(T, "w_noend"), stages=("probe", "0"), retry=True)
        chk(rc == 0 and os.path.isdir(os.path.join(T, "w_noend", "zn_w6_r2_gas.failed_1")), "양성: --retry 면 앞 폴더를 옆에 두고 다시 돈다")
        rc, o = go(os.path.join(T, "w_small"), stages=("probe", "0"), plan="zn_w6_r2_gas=smallimag")
        chk(rc == 0, "양성: −11 cm⁻¹ 같은 작은 허수는 적어 두고 넘어간다 (기준 −20)")
        w = os.path.join(T, "w_nosolv"); rc, o = go(w, stages=("probe", "0"), plan="zn_w6_r2_smd=nosolv")
        chk(rc == 4 and "용매 절" in o, "⛔음성: SMD 잡인데 용매 절이 없으면 멈춘다")
        # ── 프로브
        rc, o = go(os.path.join(T, "w_p1"), plan="h2o_r2_smd=syntax")
        chk(rc == 4 and "프로브가 멈췄다" in o and not os.path.exists(os.path.join(T, "w_p1", "zn_w6_r2_gas")), "⛔음성: SMD 문법 프로브가 안 되면 0 단계를 시작하지 않는다")
        rc, o = go(os.path.join(T, "w_p2"), plan="h2o_r2_smd=nohess")
        chk(rc == 4 and "NUMHESS 를 smd 로" in o, "⛔음성: SMD 해석 헤시안이 안 되면 멈추고 바꿀 낱말을 알려 준다")
        rc, o = go(os.path.join(T, "w_p2"), plan="", numhess="smd")
        rr = read_all(root, os.path.join(T, "w_p2"), J)
        chk(rc == 0 and rr["zn_w6_r2_smd"]["hess"] == "num" and rr["zn_w6_r2_gas"]["hess"] == "an" and abs(rxn(rr, ["zn_w6_r2_smd"], ["zn_w5_r2_smd", "h2o_r2_smd"], "E") - 0.05) < 1e-6,
            "양성: 수치 헤시안으로 이어 돌고 · 어긋난 기하의 에너지를 정류점 값으로 안 읽는다")
        try:
            rc, o = go(W, numhess="smd"); chk(False, "⛔음성: 끝난 잡에 다른 설정")
        except Refuse as x:
            chk("설정이 다르다" in str(x), "⛔음성: 끝난 잡이 있는데 헤시안 선택을 바꾸면 섞지 않고 거부한다")
        rc, o = go(os.path.join(T, "w_p3"), plan="h2o_b3g_smd=syntax")
        chk(rc == 4 and "1 단계를 열지 못한다" in o and os.path.exists(os.path.join(T, "w_p3", "VERDICT_0.txt")), "⛔음성: B3LYP/G 프로브가 안 되면 0 단계까지만 하고 멈춘다")
        rc, o = go(os.path.join(T, "w_p4"), plan="i2_r2_smd18=syntax,h2o_r2_cpcm=syntax")
        chk(rc == 0 and "건너뜀 zn_w6_r2_cpcm" in o, "양성: 요오드 · CPCM 프로브가 안 돼도 0 · 1 단계는 간다 (CPCM 잡은 건너뛴다)")
        rc, o = go(os.path.join(T, "w_p5"), plan="*=oldver")
        chk(rc == 4 and "ORCA 판이 6.0.0" in o, "⛔음성: 첫 프로브에서 판이 다르면 멈춘다")
        # ── 판정
        rc, o = go(os.path.join(T, "w_j1"), shift="d1_gas=0.30")
        chk(rc == 5 and "[벗어남] ④" in o and "1 단계 ══" not in o, "⛔음성: 첫 물 떼기가 기준을 벗어나면 1 단계를 열지 않는다")
        rc, o = go(os.path.join(T, "w_j2"), stages=("probe", "0"), plan="zn_w6_r2_smd=cn5")
        chk(rc == 5 and "[벗어남] ①" in o, "⛔음성: 물속 배위수가 6 이 아니면 멈춘다")
        rc, o = go(os.path.join(T, "w_j3"), shift="pr=0.25")
        chk(rc == 5 and "[벗어남] ①" in o and "낮은 쪽 zn_w5_pr_mono" in o, "⛔음성: 문헌 재현이 ±0.10 을 벗어나면 멈춘다")
        rc, o = go(os.path.join(T, "w_j4"), shift="ss_smd=-0.12,ac=0.80")
        chk(rc == 0 and "여섯 배위가 최저가 아니다" in o and "[참고 ⚠] ② 아세트산" in o, "양성: 참고 값은 표시만 하고 멈추지 않는다")
        rc, o = go(os.path.join(T, "w_j5"), plan="zn_w5_pr_mono_b3g_smd=noend")
        chk(rc == 0 and "낮은 쪽 zn_w5_pr_mono2" in o, "양성: 같은 화합물의 시작 둘 가운데 하나가 멈춰도 다른 하나로 판정한다")
        rc, o = go(os.path.join(T, "w_j6"), plan="zn_w5_pr_mono_b3g_smd=noend,zn_w5_pr_mono2_b3g_smd=noend")
        chk(rc == 4, "⛔음성: 둘 다 멈추면 판정하지 않는다")
        v, L = judge(read_all(root, os.path.join(T, "w_noend_none"), J), "0")
        chk(v == "wait", "아직 안 돌았으면 '아직'")
        # ── 바쁜 기계 · 잠금 · 경로 · MPI
        os.environ["ZN_ORCA_TEST_HOST"] = "cores=10,load=7.5,mem=60000,disk=100"
        rc, o = go(os.path.join(T, "w_busy"))
        chk(rc == 3 and not os.path.exists(os.path.join(T, "w_busy", "h2o_r2_gas")), "⛔음성: 기계가 바쁘면 아무것도 시작하지 않는다")
        os.environ["ZN_ORCA_TEST_HOST"] = "cores=10,load=1.0,mem=900,disk=100"
        try:
            go(os.path.join(T, "w_mem")); chk(False, "⛔음성: 메모리")
        except Refuse as x:
            chk("메모리" in str(x), "⛔음성: 남은 메모리가 모자라면 시작하지 않는다")
        os.environ["ZN_ORCA_TEST_HOST"] = "cores=10,load=1.0,mem=40000,disk=2"
        try:
            go(os.path.join(T, "w_disk")); chk(False, "⛔음성: 디스크")
        except Refuse as x:
            chk("디스크" in str(x), "⛔음성: 디스크 여유가 모자라면 시작하지 않는다")
        os.environ["ZN_ORCA_TEST_HOST"] = "cores=10,load=1.0,mem=40000,disk=100"
        w = os.path.join(T, "w_lock"); os.makedirs(os.path.join(w, ".lock")); pp = {"pid": os.getppid(), "start": proc_start(os.getppid())}
        dump(os.path.join(w, ".lock", "pid"), pp)
        try:
            go(w); chk(False, "⛔음성: 이미 도는 중")
        except Refuse as x:
            chk("이미 돌고 있다" in str(x) and load(os.path.join(w, ".lock", "pid")) == pp, "⛔음성: 살아 있는 러너가 있으면 거부하고 그 잠금을 안 지운다")
        dump(os.path.join(w, ".lock", "pid"), {"pid": os.getppid(), "start": 1})
        rc, o = go(w, stages=("probe",))
        chk(rc == 0, "양성: 번호만 같은 (되쓴) pid 는 죽은 러너로 보고 이어 간다")
        # 러너만 죽고 ORCA 가 남은 때
        w = os.path.join(T, "w_orphan"); os.makedirs(w)
        z = subprocess.Popen(["sleep", "60"], start_new_session=True)
        dump(os.path.join(w, "RUNNER.json"), {"pid": 1, "start": 1, "job": "zn_w6_r2_gas", "job_sid": z.pid, "job_start": proc_start(z.pid)})
        try:
            go(w); chk(False, "⛔음성: 남은 ORCA")
        except Refuse as x:
            chk("아직 돈다" in str(x) and str(z.pid) in str(x) and z.poll() is None and not os.path.exists(os.path.join(w, ".lock")), "⛔음성: 러너만 죽고 ORCA 가 남아 있으면 새로 시작하지 않는다 (끄지도 않는다)")
        z.kill(); z.wait()
        # 판독이 고쳐진 뒤 다시 붙이면 — 멀쩡한 계산은 다시 안 돌린다
        rp = os.path.join(W, "zn_w5_r2_gas", "receipt.json"); rec = load(rp); rec.update(state="failed", why=["시험"], code="unknown"); dump(rp, rec)
        n0 = open(os.path.join(T, "log")).read().count("\n")
        rc, o = go(W)
        chk(rc == 0 and open(os.path.join(T, "log")).read().count("\n") == n0 and load(rp)["state"] == "done", "양성: '멈춤' 으로 적힌 잡도 다시 읽어 멀쩡하면 끝난 것으로 고친다 (다시 안 돌린다)")
        for lab, path in (("상대 경로", "orca"), ("없는 파일", "/no/such/orca")):
            try:
                Runner(root, os.path.join(T, "w_x"), path); chk(False, f"⛔음성: ORCA {lab}")
            except Refuse:
                chk(True, f"⛔음성: ORCA 가 {lab} 이면 거부한다")
        chk(cut("가나다라", 8) == "가나다라" and cut("가나다라마", 8) == "가나다…" and cells(cut("a가" * 99, 41)) <= 41, "감시 화면은 한글을 두 칸으로 세어 자른다")
        ldd = os.path.join(T, "fake", "bin", "ldd"); s0 = open(ldd).read()
        # GPU 쪽 라이브러리가 앞에 있는 셸 — 물리지 않는다
        hp = os.path.join(T, "fake", "nvhpc", "hpcx", "ompi"); os.makedirs(os.path.join(hp, "lib")); os.makedirs(os.path.join(hp, "bin"))
        shutil.copy(os.path.join(T, "fake", "ompi", "bin", "mpirun"), os.path.join(hp, "bin", "mpirun"))
        gl = os.path.join(hp, "lib")
        open(ldd, "w").write(f"#!/bin/sh\ncase \"$LD_LIBRARY_PATH\" in *hpcx*) echo '\tlibmpi.so.40 => {gl}/libmpi.so.40 (0x1)';; *) echo '\tlibmpi.so.40 => {T}/fake/ompi/lib/libmpi.so.40 (0x1)';; esac\n")
        os.environ["LD_LIBRARY_PATH"] = gl + os.pathsep + "/opt/x/lib"
        env, m = orca_env(orca)
        chk(m["mpirun"].endswith("/fake/ompi/bin/mpirun") and "hpcx" not in env["LD_LIBRARY_PATH"] and "/opt/x/lib" in env["LD_LIBRARY_PATH"] and os.path.dirname(orca) in env["LD_LIBRARY_PATH"].split(os.pathsep) and m["gpu_libs_dropped"],
            "⛔음성: 셸에 GPU 용 MPI (hpcx) 가 앞에 있어도 ORCA 는 그것을 물지 않는다")
        chk(env["CUDA_VISIBLE_DEVICES"] == "" and env["OMPI_MCA_pml"] == "ob1" and env["OMPI_MCA_btl"] == "self,vader", "ORCA 랭크에게 GPU 를 가리고 전송을 ob1 · self,vader 로 못 박는다")
        open(ldd, "w").write(f"#!/bin/sh\ncase \"$LD_LIBRARY_PATH\" in *hpcx*) echo '\tlibmpi.so.40 => {gl}/libmpi.so.40 (0x1)';; *) echo '\tlibmpi.so.40 => not found';; esac\n")
        open(os.path.join(gl, "libmpi.so.40"), "w").close()
        env, m = orca_env(orca)
        chk(m["mpirun"] == os.path.join(os.path.realpath(hp), "bin", "mpirun") or m["mpirun"] == os.path.join(hp, "bin", "mpirun"), "양성: libmpi 가 GPU 쪽 폴더에만 있으면 그 설치의 mpirun 과 짝을 맞춘다")
        os.environ.pop("LD_LIBRARY_PATH", None)
        open(ldd, "w").write("#!/bin/sh\necho '\tlibmpi.so.40 => not found'\n")
        try:
            orca_env(orca); chk(False, "⛔음성: libmpi 없음")
        except Refuse as x:
            chk("libmpi" in str(x), "⛔음성: 병렬 바이너리가 libmpi 를 못 찾으면 거부한다")
        open(ldd, "w").write(s0)
        chk(CHECKS["first_shell_cut_A"] == CUT_FIRST, "첫 껍질 자르는 거리 = 구조 도구와 같다")
        # ── 카드와 같은 기준
        c = load(CARD)
        if c:
            chk(c.get("machine_checks") == CHECKS, "도구의 기준 = 카드의 machine_checks")
        else:
            chk(False, "카드가 없다 — 기준을 대조하지 못했다")
    finally:
        CARD, LEDGER = real
        for k, v in keep.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        shutil.rmtree(T, ignore_errors=True)
    print(f"  zn_orca selftest: ⭕ {ok} · ⛔ {bad}")
    return 1 if bad else 0


# ── 명령줄 ──────────────────────────────────────────────────────────────────
def main():
    if "--selftest" in sys.argv:
        return selftest()
    ap = argparse.ArgumentParser(description="Zn 첫 점검 ORCA 도구")
    ap.add_argument("cmd", choices=["build", "seal", "check", "run", "read", "judge", "status"])
    ap.add_argument("root", nargs="?", default=SET)
    ap.add_argument("--work"); ap.add_argument("--orca"); ap.add_argument("--stages", default="probe,0,1"); ap.add_argument("--np_cap", type=int, default=12)
    ap.add_argument("--min_np", type=int, default=4); ap.add_argument("--numhess", default="none"); ap.add_argument("--retry", action="store_true")
    ap.add_argument("--reseal", action="store_true"); ap.add_argument("--approved", action="store_true"); ap.add_argument("--json"); ap.add_argument("--step", choices=["0", "1"]); ap.add_argument("--width", type=int, default=150); ap.add_argument("--full", action="store_true")
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    try:
        if a.cmd == "build":
            print(f"입력 {build(root)} 개 · {root}"); return 0
        if a.cmd == "seal":
            print(f"봉인 {seal(root, a.reseal)}"); return 0
        if a.cmd == "check":
            j, s = check(root); print(f"봉인 대조 통과 · 잡 {len(j)} · {s}")
            if a.approved:
                print(f"비준 확인 · {approved()} · 카드 {sha(CARD)[:16]}")
            return 0
        if not a.work:
            ap.error("--work 가 있어야 한다")
        work = os.path.abspath(a.work)
        if a.cmd == "run":
            if not a.orca:
                ap.error("--orca 가 있어야 한다")
            st = a.stages.split(",")
            if any(s not in STAGES for s in st):
                ap.error(f"--stages 는 {STAGES} 가운데서")
            r = Runner(root, work, a.orca, a.np_cap, a.numhess, a.retry, a.min_np)
            try:
                return r.go(st)
            except Refuse as x:
                r.mark("STOPPED.txt", str(x)); raise
            finally:
                r.unlock()
        if a.cmd == "status":
            print(status(root, work, a.width, a.full)); return 0
        jobs, s = check(root)
        rows = read_all(root, work, jobs)
        if a.cmd == "read":
            print(table(rows))
            if a.json:
                dump(a.json, {"schema": "zn_orca_read/v1", "seal_sha256": s, "rows": list(rows.values())})
            return 0
        if a.step is None:
            ap.error("--step 0 또는 1")
        v, L = judge(rows, a.step)
        print("\n".join([f"── {STAGE_NAME[a.step]} 판정 (기준은 계산 전에 정한 것)"] + L + [f"  판정: {VERDICT[v]}"]))
        return {"pass": 0, "stop": 5, "tech": 4, "wait": 6}[v]
    except Refuse as x:
        print(f"⛔ {x}", flush=True)
        return 2


if __name__ == "__main__":
    sys.exit(main())
