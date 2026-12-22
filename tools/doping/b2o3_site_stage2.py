#!/usr/bin/env python3
"""b2o3_site_stage2.py — B 자리 (B-P 대 B-Li) DFT 단계 2 판독 · k 탐침 입력 · 판정 (결과 보기 전에 쓴 도구).

카드 db/properties/b2o3_site_dft_estimand_2026_11_23.json · 결정 D-2026-11-23-b2o3-site-dft (+ 개정 1–6).
입력 생성 · 출력 해석은 새로 짜지 않는다 — sha256 으로 고정한 세 도구를 그대로 부른다:
  b2o3_site_dft.py (이완 · 기준상 입력을 만든 판) · b2o3_bo_dft.py (pw.x 출력 해석 · 검사) · b2o3_bo_readout.py (압력 보정식).

하위 명령
  read           모은 폴더 (relax_dft · ref_dft · refs · sp_pick · sp_dft_v2/sp_plan.json · sp_read_v2.json · SHA256SUMS) 하나 →
                 G1 (이완 bfgs · 기준상 vc-relax + 최종 scf) · G2 (입력을 다시 만들어 sha256) · 압력 2² 조합 · D → JSON.
                 하나라도 빠지거나 어긋나면 D 를 내지 않고 멈춘다 (JSON 도 안 쓴다). D 는 'k 탐침 전' 이라 판정이 아니다.
  kprobe_inputs  그 판독의 자리 최저 이완 구조에 k [4,4,1] SCF 입력 (다른 설정은 이완과 같음) + kprobe_plan.json (에너지는 안 적는다).
  verdict        탐침 출력까지 읽어 카드 판정식 → (a) · (b) · EOS 필요 + 카드 5 의 허용 문장.
  --selftest     양성 · 음성 + 저장소의 진짜 QE 7.4.1 출력 대조 (9 단계 이완 셋 · Nd Q1 vc-relax 둘).

D (eV/B) = {[E(B-P) − E(B-Li)] − 2·[4·E(Li₂S) − E(Li₃PS₄)]} / 2 — D > 0 ⇒ B-P 불리 (B-Li 유리). 표값 = 2D (eV/B₂O₃ · B-Li = 0).

카드에 두 가지로 읽힐 자리가 있어 결과 전에 이렇게 못 박는다 (READINGS — 결과 JSON 에도 싣는다):
  ① (a) 는 '보정 전 + 2² 조합' 이 k [3,3,1] · [4,4,1] 두 묶음 모두에서 같은 자리를 |D| ≥ 0.10 으로 가리킬 때만이다. 하나라도 아니면 (b).
     싣는 값은 |ΔD| > 0.02 면 [4,4,1], 아니면 [3,3,1] 의 보정 전 D 다.
  ② 이완 모델 하나라도 |P| > 2 GPa 면 판정하지 않는다 (그 셀 EOS 가 먼저). 조합이 갈리면 (b) 이고, 그 셀 EOS 로 풀지는 사용자가 정한다.
  ③ 탐침 대상 = 보정 전과 네 조합에서 자리 최저가 된 구조 전부 (보통 둘 · 조합이 B-P 최저를 바꾸면 셋).
  ④ 탐침도 tstress 를 켠다 (설정을 이완과 같게) — 탐침의 P 는 기록만 하고 압력 어림은 이완의 P 로 한다.
  ⑤ G3 의 'O–P 꼴만으로 낸 D' 는 단일점 수준으로만 있다 (이완한 셋이 모두 O–B 가족) — 기록 · 판정 아님.
  ⑥ (b) 가 '|D| < 0.10' 때문이 아니면 카드의 (b) 문장 ('|D| < 0.10 eV/B') 이 틀린 말이 된다 — 문장을 내지 않고 사용자에게 묻게 한다.

⛔ 이 도구가 못 하는 것
  · pw.x 를 돌리지 않는다 · EOS 를 하지 않는다 (|P| > 2 GPa 면 멈추고 말만 한다).
  · 단계 1 단일점 출력 (kgy) 을 다시 읽지 않는다 — sp_read_v2.json 의 값과 게이트 기록을 sha256 결속으로만 믿는다.
  · 유사포텐셜 실물이 이 기계에 없으면 계획의 기록 (sha256 · md5 · z) 을 쓴다 — 실물 대조는 출력에 찍힌 MD5 · Zval 로 한다
    (--pseudo_dir 로 폴더를 주면 실물도 본다).
  · 이완이 간 최저가 전역 최저인지 모른다 (후보 24 개 안 · 'DFT 바닥 상태 배치' 라고 쓰지 않는다).
  · k [4,4,1] 에서 다시 이완하지 않는다 (카드 4) · 0.10 eV/B 는 판정 여유이지 정확도가 아니다.
  · B 가 '처음 자리 근처' 인지 문턱으로 가르지 않는다 (카드에 문턱이 없다) — 움직인 거리 (Å) 만 적는다.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
import re
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

import numpy as np

SITE_REL = "tools/doping/b2o3_site_dft.py"
DFT_REL = "tools/doping/b2o3_bo_dft.py"
RD_REL = "tools/doping/b2o3_bo_readout.py"
PINS = {SITE_REL: "3f2bbb56c420e481503d64b602afc992fba2231489810bea8a20fbe303a2c068",
        DFT_REL: "0c3b7f51dbebff7ab9b818e165f0a4cf36a627a93efc878d2db04ff69b08cd0b",
        RD_REL: "872d91f7508ad21c3d67f373bee228bd894994b731a77f69525818db3a8967cf"}
CARD_REL = "db/properties/b2o3_site_dft_estimand_2026_11_23.json"
HOST_REL = "db/structures/modelc_V0_k663.xyz"
OCT_REL = "db/inputs/b2o3_site_2026_10_14/candidates_modelc10"     # 10월 후보 입력 (B 의 '처음 자리')

SITES = ("B-P", "B-Li")
MARGIN = 0.10            # eV/B — |D| ≥ 이 값이어야 (a)
KPROBE_DD = 0.02         # eV/B — |ΔD| > 이 값이면 [4,4,1] 값으로
P_MAX = 2.0              # GPa — 이완 모델마다
B_RANGE = (21.7, 32.5)   # GPa — 자리별 독립
K_MAIN, K_PROBE = (3, 3, 1), (4, 4, 1)
PRESS_THR = 0.5          # kbar — 기준상 vc-relax press_conv_thr
EPS = 1e-9               # eV · eV/B — 뺄셈 반올림 몫 (문턱 비교에만)
#: 카드 문구 — 숫자는 위 상수에서 만든다 (상수를 바꿔도, 카드를 바꿔도 여기서 갈린다)
CARD_MUST_SAY = (f"|D| ≥ {MARGIN:.2f} eV/B", f"|ΔD| > {KPROBE_DD:.2f} eV/B", str(list(K_PROBE)).replace(" ", ""),
                 f"{B_RANGE[0]} · {B_RANGE[1]} GPa", f"|P| ≤ {P_MAX:g} GPa", "D > 0 ⇒ B-P 불리",
                 "[E(B-P) − E(B-Li)] − 2·[4·E(Li₂S) − E(Li₃PS₄)]", "D = 그 값 / 2 (eV/B)", "셋 중 f.u. 당 최저")
KIND_READ = "b2o3_site_dft_stage2_read/v1"
KIND_KPLAN = "b2o3_site_dft_kprobe_plan/v1"
KIND_VERDICT = "b2o3_site_dft_stage2_verdict/v1"
PURPOSE_KP = "b2o3_site_dft/dft_kprobe_441"
REACTIONS = {"B-P": "host + B2O3 + 5 Li2S -> [B-P] + 2 Li3PS4", "B-Li": "host + B2O3 -> [B-Li] + 3 Li2S",
             "reference": "Li2S / Li3PS4 exchange (B-Li = 0)"}
READINGS = {
    "①_(a) 조건": "보정 전 + 2² 조합이 k [3,3,1] · [4,4,1] 두 묶음 모두에서 같은 자리를 |D| ≥ 0.10 으로 가리킬 때만 (a) · "
                 "싣는 값 = |ΔD| > 0.02 면 [4,4,1] · 아니면 [3,3,1] 의 보정 전 D",
    "②_EOS": "이완 모델 하나라도 |P| > 2 GPa → 판정 안 함 (그 셀 EOS 먼저) · 조합이 갈리면 (b) (그 셀 EOS 로 풀지는 사용자 결정)",
    "③_탐침_대상": "보정 전 · 네 조합에서 자리 최저가 된 구조 전부 (보통 둘 · 많아야 셋)",
    "④_탐침_응력": "tstress 를 켠다 — 탐침의 P 는 기록만 · 압력 어림은 이완의 P",
    "⑤_G3": "'O–P 꼴만으로 낸 D' 는 단일점 수준으로만 있다 (이완 셋이 모두 O–B 가족) — 기록 · 판정 아님",
    "⑥_(b) 문장": "(b) 가 |D| < 0.10 때문이 아니면 카드의 (b) 문장을 쓰지 않는다 — 사용자에게 묻는다",
}


def _sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _tsha(t: str) -> str:
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def stop(msg):
    raise SystemExit(f"⛔ {msg}")


# ───────────────────────── 도구 · 카드 불러오기 ─────────────────────────
def load_tools(root):
    """sha256 으로 고정한 세 도구 → (S 자리 도구, mod pw.x 해석, RD 압력 보정식) — 판이 다르면 멈춘다."""
    root = Path(root)
    for rel, sha in PINS.items():
        if not (root / rel).is_file() or _sha(root / rel) != sha:
            stop(f"{rel} 가 없거나 고정한 판 ({sha[:12]}…) 이 아니다 — 읽지 않는다")
    spec = importlib.util.spec_from_file_location("b2o3_site_dft_for_stage2", root / SITE_REL)
    S = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(S)
    mod = S.load_pinned(root)
    RD = mod.load_rd(root / RD_REL)
    if (mod.DFT["margin_dft_eV"], tuple(mod.DFT["B_range_GPa"]), mod.DFT["P_max_GPa"]) != (MARGIN, B_RANGE, P_MAX):
        stop("고정한 도구의 문턱 (0.10 · 21.7/32.5 · 2.0) 이 이 도구와 다르다")
    return S, mod, RD


def check_card(root) -> dict:
    """카드가 이 도구의 식 · 문턱을 그대로 말하는가 (비준 뒤 문구가 바뀌면 여기서 걸린다)."""
    p = Path(root) / CARD_REL
    if not p.is_file():
        stop(f"카드 {CARD_REL} 가 없다")
    c = json.loads(p.read_text(encoding="utf-8"))
    body = json.dumps([c.get("2_재는_양"), c.get("4_DFT_사다리_결과_보기_전에")], ensure_ascii=False)
    miss = [t for t in CARD_MUST_SAY if t not in body]
    if miss:
        stop(f"카드 2 · 4 절에 {miss} 가 없다 — 도구의 판정 규칙과 카드가 갈렸다")
    return {"path": CARD_REL, "sha256": _sha(p)}


@contextmanager
def dft_override(mod, **kw):
    """고정한 도구의 계약값 (DFT) 을 이 블록 안에서만 바꾼다 (잡마다 다른 원자 수 · vc-relax 최종 scf 의 조인 문턱)."""
    old = {k: mod.DFT[k] for k in kw}
    mod.DFT.update(kw)
    try:
        yield mod
    finally:
        mod.DFT.update(old)


@contextmanager
def plan_pseudo(S, files):
    """입력을 다시 만들 때 유사포텐셜 실물 대신 계획의 기록을 준다 (이 기계에 파일이 없다 — 실물 대조는 출력의 MD5 · Zval)."""
    orig = S.load_pinned

    def lp(root):
        m = orig(root)
        m.pseudo_record = lambda d: {"dir": str(d), "files": files}
        return m
    S.load_pinned = lp
    try:
        yield S
    finally:
        S.load_pinned = orig


# ───────────────────────── 모은 폴더 ─────────────────────────
def read_sums(p) -> dict:
    out = {}
    for ln in Path(p).read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        m = re.fullmatch(r"([0-9a-f]{64})  (?:\./)?(\S.*)", ln)
        if not m or m.group(2) in out:
            stop(f"{Path(p).name} 의 줄 {ln[:80]!r} 이 '<sha256>  <경로>' 꼴이 아니거나 같은 경로가 둘이다")
        out[m.group(2)] = m.group(1)
    return out


def check_folder(raw) -> dict:
    """SHA256SUMS 가 폴더의 모든 파일을 정확히 덮고 값이 같은가 → 압축 전 sha256 기록 (없으면 빈 dict)."""
    raw = Path(raw)
    f = raw / "SHA256SUMS"
    if not f.is_file():
        stop(f"{raw} 에 SHA256SUMS 가 없다")
    sums = read_sums(f)
    have = {str(p.relative_to(raw)) for p in raw.rglob("*") if p.is_file()} - {"SHA256SUMS"}
    if have != set(sums):
        stop(f"SHA256SUMS 와 폴더의 파일이 다르다 — 기록에만 {sorted(set(sums) - have)[:4]} · 폴더에만 {sorted(have - set(sums))[:4]}")
    bad = [r for r, h in sums.items() if _sha(raw / r) != h]
    if bad:
        stop(f"SHA256SUMS 와 값이 다른 파일 {bad[:4]}")
    o = raw / "ORIGINAL_SHA256SUMS"
    return read_sums(o) if o.is_file() else {}


@contextmanager
def plain_out(d, rel, orig):
    """잡 폴더의 출력 (scf.out 또는 scf.out.gz) → 읽을 평문 경로. 압축본은 임시 폴더에 풀고 압축 전 sha256 기록과 맞춘다."""
    p, g = Path(d) / "scf.out", Path(d) / "scf.out.gz"
    if p.is_file() and g.is_file():
        stop(f"{rel}: scf.out 과 scf.out.gz 가 둘 다 있다 — 어느 것이 결과인지 모른다")
    if p.is_file():
        yield p
        return
    b = gzip.decompress(g.read_bytes())
    if orig.get(f"{rel}/scf.out") != hashlib.sha256(b).hexdigest():
        stop(f"{rel}: 푼 출력의 sha256 이 압축 전 기록 (ORIGINAL_SHA256SUMS) 과 다르거나 기록이 없다")
    with tempfile.TemporaryDirectory() as t:
        q = Path(t) / "scf.out"
        q.write_bytes(b)
        yield q


def has_out(d) -> bool:
    return any((Path(d) / x).is_file() for x in ("scf.out", "scf.out.gz"))


# ───────────────────────── G2 — 입력을 다시 만들어 대조 ─────────────────────────
def same_input(have: str, regen: str):
    """같은 바이트면 '같은 바이트' · 숫자 마지막 자리 (≤ 2e-9) 만 다르면 그 말 · 아니면 None."""
    if have == regen:
        return "같은 바이트"
    a, b = have.split(), regen.split()
    if len(a) != len(b) or [len(x.split()) for x in have.splitlines()] != [len(x.split()) for x in regen.splitlines()]:
        return None
    dmax = 0.0
    for x, y in zip(a, b):
        if x == y:
            continue
        if not all(re.fullmatch(r"-?[0-9]+\.[0-9]{10}", t) for t in (x, y)):
            return None
        dmax = max(dmax, abs(float(x) - float(y)))
    return f"숫자 마지막 자리만 다름 (최대 {dmax:.1e})" if dmax <= 2e-9 else None


def _regen_check(what, plan, plan2, have_dir, regen_dir, dirs, bad):
    """계획 ↔ 다시 만든 계획 (같아야 하는 칸) · 잡마다 scf.in = 계획 sha256 = 다시 만든 입력."""
    plan2 = json.loads(json.dumps(plan2, ensure_ascii=False))
    for k in ("schema", "purpose", "card", "decision", "amendments", "tool", "pinned_dft", "settings"):
        if plan.get(k) != plan2.get(k):
            bad.append(f"{what} 계획의 {k} 가 다시 만든 계획과 다르다")
    if set(plan["jobs"]) != set(plan2["jobs"]):
        bad.append(f"{what} 계획의 잡 {sorted(plan['jobs'])} ≠ 다시 만든 잡 {sorted(plan2['jobs'])}")
        return {}
    how = {}
    for nm in plan["jobs"]:
        f = Path(have_dir) / dirs[nm] / "scf.in"
        if not f.is_file():
            bad.append(f"{what} {nm}: scf.in 이 없다")
            continue
        if _sha(f) != plan["jobs"][nm].get("scf_in_sha256"):
            bad.append(f"{what} {nm}: scf.in 이 계획 뒤 바뀌었다 (sha256)")
            continue
        h = same_input(f.read_text(encoding="utf-8"), (Path(regen_dir) / dirs[nm] / "scf.in").read_text(encoding="utf-8"))
        if h is None:
            bad.append(f"{what} {nm}: 같은 인자로 다시 만든 입력과 다르다")
        how[nm] = h
    extra = {p.name for p in Path(have_dir).iterdir() if p.is_dir()} - set(dirs.values())
    if extra:
        bad.append(f"{what}: 계획에 없는 폴더 {sorted(extra)}")
    return how


def gate_inputs(S, raw, root):
    """G2 — 이완 · 기준상 입력을 고정한 도구로 다시 만들어 계획 · 파일과 대조 → (이완 계획, 기준상 계획, 기록)."""
    raw = Path(raw)
    need = ["relax_dft/relax_plan.json", "ref_dft/ref_plan.json", "sp_read_v2.json", "sp_pick/manifest.json", "sp_dft_v2/sp_plan.json"]
    miss = [r for r in need if not (raw / r).is_file()]
    if miss:
        stop(f"모은 폴더에 {miss} 가 없다 — 입력을 다시 만들 수 없다 (G2)")
    rp = json.loads((raw / need[0]).read_text(encoding="utf-8"))
    fp = json.loads((raw / need[1]).read_text(encoding="utf-8"))
    pf = (rp.get("pseudo") or {}).get("files")
    if not pf or (fp.get("pseudo") or {}).get("files") != pf:
        stop("이완 · 기준상 계획의 유사포텐셜 기록이 없거나 서로 다르다 (G2)")
    rdirs = {nm: j["dir"] for nm, j in rp["jobs"].items()}
    fdirs = {nm: nm for nm in fp["jobs"]}
    bad = []

    def pdir(d):                                  # 입력이 적은 pseudo_dir 글자 그대로 (계획의 dir 는 링크를 푼 경로일 수 있다)
        got = {re.search(r"pseudo_dir = '([^']+)'", f.read_text(encoding="utf-8")).group(1)
               for f in (raw / d).glob("*/scf.in")}
        if len(got) != 1:
            stop(f"{d}: scf.in 들의 pseudo_dir 가 하나가 아니다 {sorted(got)}")
        return got.pop()
    with tempfile.TemporaryDirectory() as t, plan_pseudo(S, pf):
        t = Path(t)
        rp2 = S.cmd_relax_inputs(raw / "sp_read_v2.json", raw / "sp_dft_v2", raw / "sp_pick", Path(root) / HOST_REL, t / "rx",
                                 pseudo_dir=pdir("relax_dft"), disk_io=rp["settings"]["disk_io"], repo_root=Path(root))
        how = {"relax": _regen_check("이완", rp, rp2, raw / "relax_dft", t / "rx", rdirs, bad)}
        for k in ("sp_read", "sp_plan", "sp_pick_manifest_sha256", "picks", "order"):
            if rp.get(k) != rp2.get(k):
                bad.append(f"이완 계획의 {k} 가 다시 만든 계획과 다르다")
        fp2 = S.cmd_ref_inputs(raw / "refs", t / "rf", pseudo_dir=pdir("ref_dft"), disk_io=fp["settings"]["disk_io"],
                               repo_root=Path(root))
        how["ref"] = _regen_check("기준상", fp, fp2, raw / "ref_dft", t / "rf", fdirs, bad)
        if fp.get("mp_fetch_sha256") != fp2.get("mp_fetch_sha256"):
            bad.append("기준상 계획의 mp_fetch_sha256 이 모은 refs/mp_fetch.json 과 다르다")
        for nm in set(fp["jobs"]) & set(fp2["jobs"]):
            if any(fp["jobs"][nm].get(k) != fp2["jobs"][nm].get(k) for k in ("n_fu", "nat", "composition", "k")):
                bad.append(f"기준상 {nm}: 계획의 f.u. 수 · 원자 수 · 조성 · k 가 다시 만든 계획과 다르다")
    if bad:
        stop("G2 입력 대조 실패 — 판독하지 않는다:\n  " + "\n  ".join(bad))
    return rp, fp, how


# ───────────────────────── 출력 해석 ─────────────────────────
def mixing_problems(mod, txt, inp) -> list:
    """출력 머리의 믹싱 (개정 1: 이완 · 탐침 local-TF 0.2 · 기준상 plain 0.3) 이 입력과 같은가 — 고정한 검사가 안 보는 줄."""
    b = mod._line(txt, r"mixing beta[ \t]*=[ \t]*(\S+)")
    m = re.search(r"(?m)^[ \t]*number of iterations used =[ \t]*[0-9]+[ \t]+(\S+)[ \t]+mixing[ \t]*$", txt)
    want = (inp["keys"].get("mixing_mode"), float(inp["keys"].get("mixing_beta", "nan")))
    if b is None or m is None:
        return ["출력 머리에서 믹싱 줄 (mixing beta · … mixing) 을 못 읽었다"]
    if m.group(1) != want[0] or abs(b - want[1]) > 1e-6:
        return [f"출력의 믹싱 {m.group(1)} {b} ≠ 입력 {want[0]} {want[1]}"]
    return []


def read_relax_out(mod, fin, fout, pp, V0):
    """이완 출력 하나 → (값, 문제) — 고정한 parse_pw_out · out_problems (stage relax) + 믹싱."""
    inp, o = mod.parse_pw_in(fin), mod.parse_pw_out(fout)
    with dft_override(mod, nat=len(inp["symbols"])):
        q = mod.out_problems(o, inp, stage="relax", pp=pp, V0=V0)
    q += mixing_problems(mod, Path(fout).read_text(encoding="utf-8", errors="replace"), inp)
    if q:
        return None, q
    if o["final"]["units"] != "crystal":
        return None, [f"최종 좌표 단위 {o['final']['units']} ≠ crystal"]
    from ase import Atoms
    a = Atoms(o["final"]["symbols"], scaled_positions=np.array(o["final"]["xyz"]), cell=inp["cell"], pbc=True)
    if mod._geom_bad(a):
        return None, ["최종 좌표를 셀로 바꾼 구조가 유한 · 정칙이 아니다"]
    return {"E_eV": o["E_Ry"] * mod.RY_EV, "P_GPa": o["P_kbar"] / 10.0, "V_A3": o["volume_A3"], "bfgs": o["bfgs"],
            "force_max_comp_RyBohr": o["final_forces_max_comp_RyBohr"], "nk": o["nk"], "wall": o["wall"],
            "scf_out_sha256": o["sha256"], "atoms": a, "inp": inp}, []


_VC_MARK = {"E": r"(?m)^![ \t]+total energy", "C": r"convergence has been achieved in", "F": r"Forces acting on atoms",
            "S": r"total[ \t]+stress[ \t]+\(Ry/bohr\*\*3\)"}


def _once(txt, body, what, q):
    if txt.count(body) != 1:
        q.append(f"{what} 가 {txt.count(body)} 번이다 (한 번이어야 한다)")
        return False
    return True


def read_vc_out(mod, fin, fout, pp, *, press=PRESS_THR):
    """vc-relax 출력 하나 → (값, 문제). 고정한 해석기는 vc-relax 를 받지 않아 세 조각으로 나눠 그 해석기에 넘긴다 (QE 7.4.1 실측 꼴):
      첫 조각   = 머리 + 첫 SCF → scf.in 과 대조 (설정 · PP · 셀 · 좌표 · k)
      사슬      = BFGS 전체 → '!' = 수렴 = 힘 = 응력 = scf cycles · 순서 · 수렴 문턱 · Final enthalpy
      끝 조각   = 'End final coordinates' 뒤의 **최종 scf** (머리가 통째로 다시 찍힌다) → 최종 셀 · 좌표를 입력으로 삼아 대조
    에너지 · P · 힘 · 부피는 최종 scf 의 것이다 (사슬 끝의 값은 처음 셀의 평면파 수라 쓰지 않는다 — 차이만 기록).
    """
    inp, b = mod.parse_pw_in(fin), Path(fout).read_bytes()
    q = []
    try:
        txt = b.decode("utf-8")
    except UnicodeDecodeError as e:
        return None, [f"출력 바이트 손상 ({e.reason})"]
    if inp["keys"].get("calculation") != "vc-relax":
        return None, ["입력이 vc-relax 가 아니다"]
    ok = [_once(txt, s, w, q) for s, w in (("Program PWSCF v.", "실행 머리"), ("Reading input from", "입력 이름 줄"),
                                           ("JOB DONE", "JOB DONE"), ("bfgs converged in", "bfgs converged"),
                                           ("Final enthalpy", "Final enthalpy"), ("Begin final coordinates", "Begin final"),
                                           ("End final coordinates", "End final"))]
    if "convergence NOT achieved" in txt:
        q.append("SCF 수렴 아님 (convergence NOT achieved)")
    if q or not all(ok):
        return None, q
    ib, ie = txt.index("Begin final coordinates"), txt.index("End final coordinates")
    chain, tail = txt[:ib], txt[txt.index("\n", ie) + 1:] if "\n" in txt[ie:] else ""
    if ib > ie:
        return None, ["Begin/End final 순서가 거꾸로다"]
    if not re.search(_VC_MARK["E"], tail):
        return None, ["최종 scf 가 없다 ('End final coordinates' 뒤에 총에너지가 없다) — 기준상 에너지는 최종 scf 로만 읽는다 (G1)"]
    # ── 사슬
    P = {k: [m.start() for m in re.finditer(rx, chain)] for k, rx in _VC_MARK.items()}
    bf = mod._line(chain, r"bfgs converged in[ \t]*(\S+)[ \t]+scf cycles and[ \t]*(\S+)[ \t]+bfgs steps", int, int)
    n = len(P["E"])
    if bf is None or n < 1 or any(len(P[k]) != bf[0] for k in P):
        return None, [f"사슬의 블록 수 {({k: len(v) for k, v in P.items()})} 가 bfgs 가 센 scf cycles {bf and bf[0]} 와 다르다"]
    end = chain.index("bfgs converged in")
    for i in range(n):
        s = [P["E"][i], P["C"][i], P["F"][i], P["S"][i], P["E"][i + 1] if i + 1 < n else end]
        if any(x >= y for x, y in zip(s, s[1:])):
            return None, [f"사슬 {i + 1}/{n} 의 '!' → 수렴 → 힘 → 응력 순서가 맞지 않는다"]
    R = mod.DFT["relax"]
    cr = mod._line(chain, r"\(criteria: energy <[ \t]*(\S+)[ \t]+Ry, force <[ \t]*(\S+)[ \t]+Ry/Bohr, cell <[ \t]*(\S+)[ \t]+kbar\)")
    hd = [mod._line(chain, rf"{k}[ \t]*=[ \t]*(\S+)") for k in (r"energy convergence thresh\.", r"force convergence thresh\.",
                                                                  r"press convergence thresh\.")]
    want = [R["etot_conv_thr"], R["forc_conv_thr"], press]
    for nm, got in (("bfgs 기준", cr), ("머리의 이완 문턱", hd)):
        if got is None or any(g is None or abs(g / w - 1) > 1e-6 for g, w in zip(got, want)):
            q.append(f"{nm} {got} ≠ {want} (느슨한 기준의 수렴을 받지 않는다)")
    if mod._line(chain, r"nstep[ \t]*=[ \t]*(\S+)", int) != R["nstep"]:
        q.append(f"nstep ≠ {R['nstep']}")
    E_last = mod._line_at(chain, P["E"][-1], r"![ \t]+total energy[ \t]+=[ \t]*(\S+)[ \t]+Ry")
    H = mod._line(chain, r"Final enthalpy[ \t]+=[ \t]*(\S+)[ \t]+Ry")
    if E_last is None or H is None or abs(H - E_last) > 1e-6:
        q.append(f"Final enthalpy {H} ≠ 사슬 마지막 '!' {E_last} (외부 압력 0)")
    # ── 최종 셀 · 좌표
    blk = txt[ib:ie].split("\n")
    ic = [i for i, ln in enumerate(blk) if ln.strip() == "CELL_PARAMETERS (angstrom)"]
    ip = [i for i, ln in enumerate(blk) if ln.strip() == "ATOMIC_POSITIONS (crystal)"]
    cell = syms = frac = None
    if len(ic) == 1 and len(ip) == 1 and ic[0] < ip[0]:
        rows = [mod._toks(ln.split()) for ln in blk[ic[0] + 1:ic[0] + 4]]
        if all(r is not None and len(r) == 3 for r in rows):
            cell = np.array(rows, float)
        mm = [mod._RX_FINAL.fullmatch(ln) for ln in blk[ip[0] + 1:] if ln.strip()]
        v = [mod._toks(m.groups()[1:]) if m else None for m in mm]
        if mm and all(x is not None for x in v):
            syms, frac = [m.group(1) for m in mm], np.array(v, float)
    if cell is None or frac is None:
        return None, q + ["최종 셀 (CELL_PARAMETERS angstrom) · 좌표 (ATOMIC_POSITIONS crystal) 블록을 못 읽었다"]
    if syms != list(inp["symbols"]):
        return None, q + ["최종 좌표의 원소 순서가 입력과 다르다"]
    vm = mod._line(txt[ib:ie], r"new unit-cell volume[ \t]*=[ \t]*(\S+)[ \t]+a\.u\.\^3 \([ \t]*(\S+)[ \t]+Ang\^3[ \t]*\)")
    V = float(abs(np.linalg.det(cell)))
    if vm is None or abs(vm[1] - V) > 1e-3 * max(1.0, V / 100):
        q.append(f"찍힌 최종 부피 {vm and vm[1]} Å³ ≠ 최종 셀의 부피 {V:.4f}")
    # ── 첫 조각 · 끝 조각을 고정한 해석기로
    i_s = P["S"][0]
    e_s = i_s
    for _ in range(4):
        e_s = chain.find("\n", e_s) + 1
    head2 = "\n".join(next(ln for ln in chain.split("\n") if k in ln) for k in ("Program PWSCF v.", "Reading input from"))
    parts = {"첫 SCF": (chain[:e_s] + "\n   JOB DONE.\n", inp, mod.DFT["conv_thr"]),
             "최종 scf": (head2 + "\n" + tail, dict(inp, cell=cell, frac=frac), None)}
    res = {}
    with tempfile.TemporaryDirectory() as t:
        for nm, (tx, ref, thr) in parts.items():
            f = Path(t) / "part.out"
            f.write_text(tx, encoding="utf-8")
            o = mod.parse_pw_out(f)
            if thr is None:                       # 최종 scf 는 QE 가 문턱을 조인 값을 찍는다 (실측 1e-8 → 1e-10) — 더 느슨하면 거부
                thr = o["conv_thr"]
                if thr is None or not 0 < thr <= mod.DFT["conv_thr"] * (1 + 1e-6):
                    q.append(f"{nm}: conv_thr {thr} 가 입력 {mod.DFT['conv_thr']} 보다 느슨하거나 못 읽었다")
                    thr = mod.DFT["conv_thr"]
            with dft_override(mod, nat=len(inp["symbols"]), conv_thr=thr):
                q += [f"{nm}: {x}" for x in mod.out_problems(o, ref, stage="sp", pp=pp) + mixing_problems(mod, tx, inp)]
            res[nm] = o
    if q:
        return None, q
    f = res["최종 scf"]
    return {"E_eV": f["E_Ry"] * mod.RY_EV, "P_GPa": f["P_kbar"] / 10.0, "V_A3": V,
            "bfgs": {"scf_cycles": bf[0], "steps": bf[1]}, "force_max_comp_RyBohr": f["final_forces_max_comp_RyBohr"],
            "final_minus_last_bfgs_meV_per_atom": (f["E_Ry"] - E_last) * mod.RY_EV * 1000 / len(syms),
            "final_conv_thr": f["conv_thr"], "nk": f["nk"], "wall": f["wall"],
            "scf_out_sha256": hashlib.sha256(b).hexdigest()}, []


# ───────────────────────── 보고량 · 판정 ─────────────────────────
def d_value(E_P, E_Li, e_l2s, e_l3ps4) -> float:
    """D (eV/B) = {[E(B-P) − E(B-Li)] − 2·[4·E(Li₂S) − E(Li₃PS₄)]} / 2 · 기준상은 f.u. 당 · D > 0 ⇒ B-P 불리."""
    return ((E_P - E_Li) - 2.0 * (4.0 * e_l2s - e_l3ps4)) / 2.0


def lean(D):
    """D 하나가 가리키는 자리 — |D| ≥ 0.10 이면 낮은 자리 이름 · 아니면 None (못 가른다)."""
    if not math.isfinite(D):
        stop("D 가 유한한 수가 아니다")
    return None if abs(D) < MARGIN - EPS else ("B-Li" if D > 0 else "B-P")


def d_table(cands, refs, corr) -> list:
    """보정 전 한 줄 + B 2² 조합 네 줄 — 줄마다 자리 최저를 다시 고른다 (자리 안 후보는 같은 B · 자리끼리 독립).

    cands = [{name, site, E_eV, P_GPa, V_A3}] · refs = {'Li2S': E/f.u., 'Li3PS4': E/f.u.} · corr(P, V, B) = −P²V/(2B) (eV).
    """
    if {c["site"] for c in cands} != set(SITES):
        stop("두 자리의 이완 값이 다 있지 않다 — D 를 내지 않는다")
    out = []
    for B in [None] + [dict(zip(SITES, x)) for x in itertools.product(B_RANGE, repeat=2)]:
        low = {}
        for s in SITES:
            low[s] = min((c["E_eV"] + (corr(c["P_GPa"], c["V_A3"], B[s]) if B else 0.0), c["name"]) for c in cands if c["site"] == s)
        D = d_value(low["B-P"][0], low["B-Li"][0], refs["Li2S"], refs["Li3PS4"])
        out.append({"B_GPa": B, "site_min": {s: low[s][1] for s in SITES}, "D_eV_per_B": D, "table_2D_eV_per_B2O3": 2.0 * D,
                    "lower_site": lean(D)})
    return out


def judge(tables, P_all) -> dict:
    """카드 4 판정 — tables = {'3 3 1': d_table, ('4 4 1': d_table)} · P_all = 이완 모델마다 P (GPa)."""
    over = {k: p for k, p in P_all.items() if not (math.isfinite(p) and abs(p) <= P_MAX)}
    if over:
        return {"code": "EOS", "lower_site": None,
                "why": [f"{k}: |P| {abs(p):.2f} > {P_MAX} GPa — 그 셀 EOS 가 먼저다 (카드 압력 어림)" for k, p in over.items()]}
    rows = [(k, r) for k, t in tables.items() for r in t]
    said = {r["lower_site"] for _, r in rows}
    if len(said) == 1 and None not in said:
        return {"code": "a", "lower_site": said.pop(), "why": ["보정 전 · 2² 조합이 모든 k 묶음에서 같은 자리를 |D| ≥ 0.10 으로 가리킨다"]}
    why = []
    for k, t in tables.items():
        if t[0]["lower_site"] is None:
            why.append(f"k {k}: 보정 전 |D| < {MARGIN:.2f} eV/B")
        if any(r["lower_site"] != t[0]["lower_site"] for r in t[1:]):
            why.append(f"k {k}: 압력 2² 조합이 갈린다")
    if len({t[0]["lower_site"] for t in tables.values()}) > 1:
        why.append("k 탐침 앞뒤로 판정이 다르다")
    return {"code": "b", "lower_site": None, "why": why}


def sentences(v, D) -> list:
    """카드 5 의 허용 문장만 (다른 문장을 만들지 않는다)."""
    if v["code"] == "a":
        where = {"B-P": "P 자리", "B-Li": "Li 자리"}[v["lower_site"]]
        return ["DFT 형성 에너지 비교 (정본 LPSCl1.6 10 f.u. · Li₂S/Li₃PS₄ 교환 기준 · 자리마다 UMA 후보 12 개 중 DFT 이온 이완 최저) 에서 "
                f"B 는 {where} 쪽이 B 하나당 {abs(D):.2f} eV 낮다.", "두 자리 모두 O 를 B 옆에 둔 후보까지 넣은 비교다."]
    if v["code"] == "b" and abs(D) < MARGIN - EPS:
        return ["DFT 로도 못 가른다 (|D| < 0.10 eV/B).", "두 자리 모두 O 를 B 옆에 둔 후보까지 넣은 비교다."]
    return []


# ───────────────────────── read ─────────────────────────
def structure_record(S, mod, RD, raw, root, name, j, man, a) -> dict:
    """끝 꼴 기록 (판정 아님) — O 결합 상대 (≤ 1.8 Å) · B 배위 (S ≤ 2.3 · O ≤ 1.8 Å) · B 가 움직인 거리 · P 배위."""
    from ase.io import read
    a0 = read(str(Path(raw) / "sp_pick" / j["xyz"]))
    oct_f = Path(root) / OCT_REL / {"B-P": "MP", "B-Li": "MLi"}[j["site"]] / f"{j['base']}.xyz"
    parts = S.o_partners(a)
    return {"end_o_partners": parts, "end_motif": S.end_motif(parts), "end_b_shells": S.b_shells(a),
            "uma_end_motif": (man["files"][j["xyz"]] or {}).get("end_motif"),
            "b_moved_in_dft_relax_A": S.b_disp(a0, a),
            "b_moved_from_october_site_A": S.b_disp(read(str(oct_f)), a) if oct_f.is_file() else None,
            "P_not_4_coordinated": mod.coord_record(RD, a)["P_not_4"]}


def core_read(raw, root, *, pseudo_dir=None):
    """모은 폴더 → 판독 dict (파일을 쓰지 않는다) + {이름: 이완 구조}. verdict · kprobe_inputs 도 이것을 다시 불러 JSON 과 대조한다."""
    raw, root = Path(raw), Path(root)
    S, mod, RD = load_tools(root)
    card = check_card(root)
    orig = check_folder(raw)
    rp, fp, how = gate_inputs(S, raw, root)
    pp = rp["pseudo"]["files"]
    if pseudo_dir and mod.pseudo_record(pseudo_dir)["files"] != pp:
        stop(f"{pseudo_dir} 의 유사포텐셜 실물이 계획의 기록과 다르다 (G2)")
    sp = json.loads((raw / "sp_read_v2.json").read_text(encoding="utf-8"))
    man = json.loads((raw / "sp_pick/manifest.json").read_text(encoding="utf-8"))
    if not all((sp.get("gates") or {}).get(g) for g in ("G1", "G2")) or len(sp.get("rows") or []) != 12:
        stop("단일점 판독 (sp_read_v2.json) 에 G1 · G2 통과 기록이나 12 점이 없다 — 판정하지 않는다 (G1)")
    if set(fp["jobs"]) != set(S.REF_SPECS):
        stop(f"기준상 잡 {sorted(fp['jobs'])} ≠ 카드의 넷 {sorted(S.REF_SPECS)}")
    V0 = mod.DFT["ref_cell"]["V0_A3"]
    missing, bad, rows, refs, atoms = [], [], [], [], {}
    for nm in rp["order"]:
        j = rp["jobs"][nm]
        rel = f"relax_dft/{j['dir']}"
        if not has_out(raw / rel):
            missing.append(rel)
            continue
        with plain_out(raw / rel, rel, orig) as f:
            r, q = read_relax_out(mod, raw / rel / "scf.in", f, pp, V0)
        if q:
            bad.append(f"{rel}: " + " · ".join(q[:3]))
            continue
        a, _ = r.pop("atoms"), r.pop("inp")
        if S.composition(a) != dict(sorted(S.MODELS[j["site"]].items())):
            bad.append(f"{rel}: 조성이 {j['site']} 모델과 다르다")
            continue
        atoms[nm] = a
        rows.append({"name": nm, "dir": j["dir"], "site": j["site"], "family": j["family"], "base": j["base"], "nat": j["nat"], **r,
                     "E_minus_single_point_eV": r["E_eV"] - j["sp_E_eV"],
                     "structure": structure_record(S, mod, RD, raw, root, nm, j, man, a)})
    for nm, j in fp["jobs"].items():
        rel = f"ref_dft/{nm}"
        if not has_out(raw / rel):
            missing.append(rel)
            continue
        with plain_out(raw / rel, rel, orig) as f:
            r, q = read_vc_out(mod, raw / rel / "scf.in", f, pp)
        if q:
            bad.append(f"{rel}: " + " · ".join(q[:3]))
            continue
        refs.append({"name": nm, "formula": "Li2S" if nm.startswith("Li2S") else "Li3PS4", "mp": j["mp"], "n_fu": j["n_fu"], "k": j["k"],
                     **r, "E_eV_per_fu": r["E_eV"] / j["n_fu"]})
    if missing:
        stop(f"출력 누락 {len(missing)} 건 {missing} — 누락은 실패가 아니다 · 다 모은 뒤 판독한다 (G1 · D 를 내지 않는다)")
    if bad:
        stop(f"G1 · G2 출력 검사 실패 {len(bad)} 건 — D 를 내지 않는다:\n  " + "\n  ".join(bad))
    l3 = sorted((r for r in refs if r["formula"] == "Li3PS4"), key=lambda r: (r["E_eV_per_fu"], r["name"]))
    l2 = [r for r in refs if r["formula"] == "Li2S"]
    if len(l2) != 1 or len(l3) != 3:
        stop("기준상이 Li₂S 하나 · Li₃PS₄ 셋이 아니다")
    ref = {"Li2S": l2[0]["E_eV_per_fu"], "Li3PS4": l3[0]["E_eV_per_fu"]}
    tab = d_table(rows, ref, RD.eos_correction)
    P_all = {r["name"]: r["P_GPa"] for r in rows}
    within = {}
    for s in SITES:
        r = sorted((x for x in rows if x["site"] == s), key=lambda x: (x["E_eV"], x["name"]))
        within[s] = {"relaxed_order": [x["name"] for x in r], "relaxed": len(r),
                     "second_minus_first_eV": (r[1]["E_eV"] - r[0]["E_eV"]) if len(r) > 1 else None}
    # G3 — 단일점 수준 (기준상은 같은 DFT 값) · 기록
    e = {(s, f): min(x["E_eV"] for x in sp["rows"] if x["site"] == s and x["family"] == f) for s in SITES for f in S.FAMILIES}
    g3 = {f"D_{f}_only": d_value(e["B-P", f], e["B-Li", f], ref["Li2S"], ref["Li3PS4"]) for f in S.FAMILIES}
    g3["D_both"] = d_value(min(e["B-P", f] for f in S.FAMILIES), min(e["B-Li", f] for f in S.FAMILIES), ref["Li2S"], ref["Li3PS4"])
    g3["lower_site"] = {k: lean(v) for k, v in g3.items() if k.startswith("D_")}
    g3["O_motif_changes_lean"] = g3["lower_site"]["D_O-P_only"] != g3["lower_site"]["D_both"]
    g3["relaxed_families"] = sorted({x["family"] for x in rows})
    g3["O-B_minus_O-P_eV"] = {s: e[s, "O-B"] - e[s, "O-P"] for s in SITES}
    g3["spread_12_eV"] = {s: max(x["E_eV"] for x in sp["rows"] if x["site"] == s) - min(e[s, f] for f in S.FAMILIES) for s in SITES}
    g3["note"] = READINGS["⑤_G3"] + " · 단일점은 UMA 구조 · UMA 셀 그대로 (이완 값과 섞지 않는다)"
    return {"kind": KIND_READ, "card": card, "decision": S.DECISION, "tool": {"path": "tools/doping/b2o3_site_stage2.py", "sha256": _sha(__file__)},
            "pins": PINS, "readings": READINGS, "reactions": REACTIONS,
            "raw": {"SHA256SUMS_sha256": _sha(raw / "SHA256SUMS"), "relax_plan_sha256": _sha(raw / "relax_dft/relax_plan.json"),
                    "ref_plan_sha256": _sha(raw / "ref_dft/ref_plan.json"), "sp_read_sha256": _sha(raw / "sp_read_v2.json")},
            "gates": {"G1": f"이완 {len(rows)}/{len(rp['jobs'])} bfgs 수렴 · 기준상 {len(refs)}/4 vc-relax 수렴 + 최종 scf · 단일점 12 (sp_read_v2 기록) · "
                            "UMA 24 수렴은 pick_dft 가 앞에서 걸었다 (manifest sha256 결속)",
                      "G2": how, "G2_pseudo": "실물 대조" if pseudo_dir else "계획 기록 + 출력의 MD5 · Zval (실물은 이 기계에 없다)"},
            "k_main": list(K_MAIN), "relaxed": rows, "references": sorted(refs, key=lambda r: r["name"]),
            "reference_used": {"Li2S": l2[0]["name"], "Li3PS4": l3[0]["name"], "E_eV_per_fu": ref,
                               "Li3PS4_above_lowest_eV_per_fu": {r["name"]: r["E_eV_per_fu"] - l3[0]["E_eV_per_fu"] for r in l3}},
            "within_site": within, "pressure": {"P_GPa": P_all, "max_abs_GPa": max(abs(p) for p in P_all.values()), "limit_GPa": P_MAX},
            "D_k331": tab, "before_kprobe": {**judge({"3 3 1": tab}, P_all), "판정_아님": "k 탐침 전 — 판정은 verdict 에서만 (카드 4)"},
            "G3_single_point": g3}, atoms, rp


def _write_new(p, txt):
    p = Path(p)
    if p.exists():
        stop(f"{p} 가 이미 있다 — 덮지 않는다")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(txt, encoding="utf-8")


def _dump(o) -> str:
    return json.dumps(o, ensure_ascii=False, indent=1, allow_nan=False) + "\n"


def cmd_read(raw, out, root, *, pseudo_dir=None, xyz_dir=None) -> dict:
    if Path(out).exists():
        stop(f"{out} 가 이미 있다 — 덮지 않는다")
    v, atoms, _ = core_read(raw, root, pseudo_dir=pseudo_dir)
    if xyz_dir:
        from ase.io import write
        d = Path(xyz_dir)
        if d.exists() and any(d.iterdir()):
            stop(f"{d} 가 비어 있지 않다 — 덮지 않는다")
        d.mkdir(parents=True, exist_ok=True)
        for nm, a in atoms.items():
            write(str(d / f"rx_{nm}.xyz"), a, format="extxyz")
            write(str(d / f"rx_{nm}.vasp"), a, format="vasp", direct=True)
    _write_new(out, _dump(v))
    return v


def _same_read(read_json, raw, root):
    """판독 JSON 을 믿지 않고 원자료에서 다시 낸 것과 대조 → (판독, 구조, 이완 계획)."""
    v = json.loads(Path(read_json).read_text(encoding="utf-8"))
    if v.get("kind") != KIND_READ:
        stop(f"{read_json} 는 read 의 결과가 아니다")
    w, atoms, rp = core_read(raw, root)
    skip = ("gates",)                              # G2_pseudo 는 --pseudo_dir 를 줬는지에 따라 다르다
    a = {k: x for k, x in v.items() if k not in skip}
    b = json.loads(_dump({k: x for k, x in w.items() if k not in skip}))
    if a != b:
        diff = [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
        stop(f"판독 JSON 이 원자료에서 다시 낸 것과 다르다 {diff} — 손댔거나 다른 원자료 · 다른 판이다")
    return w, atoms, rp


# ───────────────────────── k 탐침 ─────────────────────────
def probe_names(v) -> list:
    """탐침 대상 (READINGS ③) — 보정 전 · 네 조합에서 자리 최저가 된 구조 (B-P 먼저 · 보정 전 최저 먼저)."""
    out = []
    for s in SITES:
        for r in v["D_k331"]:
            if r["site_min"][s] not in out:
                out.append(r["site_min"][s])
    return out


def build_probe(v, atoms, rp, root):
    """판독 → {이름: (폴더, 입력 글)} + 계획 (에너지 없음). 같은 인자면 같은 바이트."""
    S, mod, _ = load_tools(root)
    if v["before_kprobe"]["code"] == "EOS":
        stop("이완 모델의 |P| 가 2 GPa 를 넘었다 — k 탐침보다 그 셀 EOS 가 먼저다 (카드 압력 어림 · 사용자 결정)")
    mset = rp["settings"]["mixing"]
    mx = S.parse_mixing((mset["mode"], mset["beta"])) if mset else None
    texts, jobs = {}, {}
    pdir = None
    for i, nm in enumerate(probe_names(v), 1):
        r = next(x for x in v["relaxed"] if x["name"] == nm)
        pdir = rp["_pseudo_dir"]
        t = S.pw_text(mod, atoms[nm], prefix=f"kp_{nm}", calc="scf", k=list(K_PROBE), pseudo_dir=pdir,
                      disk_io=rp["settings"]["disk_io"], tstress=True, mixing=mx)
        d = f"k{i}_{nm}"
        texts[d] = t
        jobs[nm] = {"priority": i, "dir": d, "site": r["site"], "nat": r["nat"], "relax_dir": r["dir"],
                    "relax_out_sha256": r["scf_out_sha256"], "scf_in_sha256": _tsha(t)}
    plan = {"schema": KIND_KPLAN, "purpose": PURPOSE_KP, "card": CARD_REL, "decision": S.DECISION,
            "tool": v["tool"], "pins": PINS, "relax_plan_sha256": v["raw"]["relax_plan_sha256"],
            "settings": {"calc": "scf", "k": list(K_PROBE), "disk_io": rp["settings"]["disk_io"], "tstress": True, "mixing": mset,
                         "same_as_relax": "ecut · 번짐 · 문턱 · PP · 기준 셀 · 좌표는 이완의 마지막 구조 그대로"},
            "pseudo": {"files": rp["pseudo"]["files"]}, "jobs": jobs, "which": READINGS["③_탐침_대상"],
            "next": "gabia GPU 혼자 (run_force_check_scf.sh) → 출력 회수 → b2o3_site_stage2.py verdict"}
    return texts, plan


def _with_pdir(rp, raw):
    f = next(iter(sorted((Path(raw) / "relax_dft").glob("*/scf.in"))))
    return dict(rp, _pseudo_dir=re.search(r"pseudo_dir = '([^']+)'", f.read_text(encoding="utf-8")).group(1))


def cmd_kprobe_inputs(read_json, raw, out, root) -> dict:
    out = Path(out)
    if out.exists() and any(out.iterdir()):
        stop(f"{out} 가 비어 있지 않다 — 덮지 않는다")
    v, atoms, rp = _same_read(read_json, raw, root)
    texts, plan = build_probe(v, atoms, _with_pdir(rp, raw), root)
    for d, t in texts.items():
        (out / d).mkdir(parents=True)
        (out / d / "scf.in").write_text(t, encoding="utf-8")
    (out / "kprobe_plan.json").write_text(_dump(plan), encoding="utf-8")
    return plan


def cmd_verdict(read_json, raw, kplan, kraw, out, root) -> dict:
    """탐침 출력까지 → 카드 4 판정. 탐침 입력 · 계획은 원자료에서 다시 만들어 대조한다."""
    v, atoms, rp = _same_read(read_json, raw, root)
    texts, want = build_probe(v, atoms, _with_pdir(rp, raw), root)
    plan = json.loads(Path(kplan).read_text(encoding="utf-8"))
    if plan != json.loads(_dump(want)):
        diff = [k for k in sorted(set(plan) | set(want)) if plan.get(k) != json.loads(_dump(want)).get(k)]
        stop(f"탐침 계획이 이 판독에서 다시 만든 계획과 다르다 {diff} (G2)")
    kraw = Path(kraw)
    orig = check_folder(kraw)
    S, mod, RD = load_tools(root)
    missing, bad, rows = [], [], []
    for nm, j in plan["jobs"].items():
        d = kraw / j["dir"]
        if not (d / "scf.in").is_file() or (d / "scf.in").read_text(encoding="utf-8") != texts[j["dir"]]:
            bad.append(f"{j['dir']}: scf.in 이 없거나 다시 만든 입력과 다르다 (G2)")
            continue
        if not has_out(d):
            missing.append(j["dir"])
            continue
        with plain_out(d, j["dir"], orig) as f:
            o, inp = mod.parse_pw_out(f), mod.parse_pw_in(d / "scf.in")
            tx = f.read_text(encoding="utf-8", errors="replace")
        with dft_override(mod, nat=j["nat"]):
            q = mod.out_problems(o, inp, stage="sp", pp=plan["pseudo"]["files"]) + mixing_problems(mod, tx, inp)
        if q:
            bad.append(f"{j['dir']}: " + " · ".join(q[:3]))
            continue
        r = next(x for x in v["relaxed"] if x["name"] == nm)
        rows.append({"name": nm, "site": j["site"], "E_eV": o["E_Ry"] * mod.RY_EV, "P_GPa": r["P_GPa"], "V_A3": r["V_A3"],
                     "E441_minus_E331_eV": o["E_Ry"] * mod.RY_EV - r["E_eV"], "P_at_441_GPa": o["P_kbar"] / 10.0,
                     "force_max_comp_RyBohr": o["final_forces_max_comp_RyBohr"], "nk": o["nk"], "wall": o["wall"],
                     "scf_out_sha256": o["sha256"]})
    extra = {p.name for p in kraw.iterdir() if p.is_dir()} - {j["dir"] for j in plan["jobs"].values()}
    if extra:
        bad.append(f"탐침 폴더에 계획에 없는 잡 {sorted(extra)}")
    if missing:
        stop(f"탐침 출력 누락 {missing} — 판정하지 않는다")
    if bad:
        stop("탐침 출력 검사 실패 — 판정하지 않는다:\n  " + "\n  ".join(bad))
    t331, t441 = v["D_k331"], d_table(rows, v["reference_used"]["E_eV_per_fu"], RD.eos_correction)
    dD = t441[0]["D_eV_per_B"] - t331[0]["D_eV_per_B"]
    trig = abs(dD) > KPROBE_DD + EPS
    use = t441 if trig else t331
    D = use[0]["D_eV_per_B"]
    j = judge({"3 3 1": t331, "4 4 1": t441}, v["pressure"]["P_GPa"])
    sen = sentences(j, D)
    rv = {"kind": KIND_VERDICT, "card": v["card"], "decision": v["decision"], "tool": v["tool"], "pins": PINS, "readings": READINGS,
          "read_sha256": _sha(read_json), "kprobe_plan_sha256": _sha(kplan), "kprobe_raw_SHA256SUMS_sha256": _sha(kraw / "SHA256SUMS"),
          "verdict": j, "D_eV_per_B": D, "k_used": list(K_PROBE if trig else K_MAIN),
          "relative_formation_energy_eV_per_B2O3": {"B-Li": 0.0, "B-P": 2.0 * D}, "reactions": REACTIONS,
          "D_after_pressure_eV_per_B": [min(r["D_eV_per_B"] for r in use[1:]), max(r["D_eV_per_B"] for r in use[1:])],
          "kprobe": {"dD_eV_per_B": dD, "threshold": KPROBE_DD, "triggered": trig, "rows": rows,
                     "rule": "발동 → 두 구조의 [4,4,1] 값으로 판정 (이완은 다시 안 함 · 카드 4)" if trig else "불발 → [3,3,1] 값 그대로"},
          "D_k331": t331, "D_k441": t441, "pressure": v["pressure"], "G3_single_point": v["G3_single_point"],
          "allowed_sentences": sen,
          "ask_user": ([] if sen else (["|P| > 2 GPa — 그 셀 EOS 를 할지 (카드 압력 어림 · GPU 상한 밖일 수 있다)"] if j["code"] == "EOS" else
                                       ["(b) 인데 보정 전 |D| ≥ 0.10 이다 — 카드의 (b) 문장이 이 경우를 안 덮는다 · 갈린 셀만 EOS 할지도 같이 묻는다"]))}
    _write_new(out, _dump(rv))
    return rv


def show(v):
    """사람이 볼 요약 (판독 · 판정 공통)."""
    if v["kind"] == KIND_READ:
        for r in v["relaxed"]:
            s = r["structure"]
            print(f"  {r['name']:12s} {r['site']:5s} E {r['E_eV']:.4f} eV · P {r['P_GPa']:+.3f} GPa · bfgs {r['bfgs']['steps']} 걸음 · 힘 최대 "
                  f"{r['force_max_comp_RyBohr']:.2e} · 끝 꼴 {s['end_motif']} · B {s['end_b_shells']} · B 이동 {s['b_moved_from_october_site_A']} Å")
        for r in v["references"]:
            print(f"  {r['name']:18s} E {r['E_eV_per_fu']:.4f} eV/f.u. · 최종 scf − 사슬 끝 {r['final_minus_last_bfgs_meV_per_atom']:+.2f} meV/atom")
        for r in v["D_k331"]:
            print(f"  D {r['D_eV_per_B']:+.4f} eV/B · {r['B_GPa'] or '보정 전'} · 자리 최저 {r['site_min']} → {r['lower_site'] or '못 가른다'}")
        print(f"k 탐침 전 (판정 아님): {v['before_kprobe']['code']} · {v['before_kprobe']['lower_site']} · {' · '.join(v['before_kprobe']['why'])}")
    else:
        print(f"ΔD (k 4 4 1 − 3 3 1) {v['kprobe']['dD_eV_per_B']:+.4f} eV/B → 탐침 {'발동' if v['kprobe']['triggered'] else '불발'} · 쓴 k {v['k_used']}")
        print(f"D {v['D_eV_per_B']:+.4f} eV/B (압력 조합 {v['D_after_pressure_eV_per_B'][0]:+.4f} … {v['D_after_pressure_eV_per_B'][1]:+.4f})")
        print(f"판정 ({v['verdict']['code']}) {v['verdict']['lower_site'] or ''} — {' · '.join(v['verdict']['why'])}")
        for s in v["allowed_sentences"]:
            print(f"  허용 문장: {s}")
        for s in v["ask_user"]:
            print(f"  ⚠ 사용자에게: {s}")


# ───────────────────────── selftest ─────────────────────────
def _mix(txt, mode, beta):
    """가짜 출력 머리에 믹싱 두 줄 (QE 7.4.1 summary.f90 꼴 · 실측 'local-TF  mixing' · 'plain     mixing')."""
    return re.sub(r"(     scf convergence threshold =[^\n]*\n)",
                  lambda m: m.group(1) + f"     mixing beta               =       {beta:.4f}\n"
                                         f"     number of iterations used =            8  {mode:<9} mixing\n", txt)


def _fake_vc(mod, fin, *, E_chain, E_final, pp, P_final=0.02, scale=1.004, final_scf=True, conv_final="1.0E-10", press="5.0E-01",
             cell_crit="5.0E-01", bfgs=True, V_print=None, reorder=True, mix=("plain", 0.3), post=None):
    """vc-relax 출력 흉내 — 고정한 _fake_out 조각을 실제 7.4.1 순서 (사슬 → 최종 셀 · 좌표 → 최종 scf 머리 통째) 로 잇는다."""
    t = _mix(mod._fake_out(fin, E_list=E_chain, stage="relax", P_kbar=0.10, pp=pp, bfgs=bfgs), *mix)
    t = t.replace("     force convergence thresh. =      1.0E-03\n",
                  f"     force convergence thresh. =      1.0E-03\n     press convergence thresh. =      {press}\n", 1)
    t = t.replace(" Ry/Bohr)", f" Ry/Bohr, cell <  {cell_crit} kbar)", 1).replace("Final energy             =", "Final enthalpy           =", 1)
    order = lambda s: re.sub(r"(     convergence has been achieved[^\n]*\n)\n(!    total energy[^\n]*\n)", r"\2\n\1", s)   # noqa: E731 — 실물은 '!' 가 먼저
    t = order(t) if reorder else t
    inp = mod.parse_pw_in(fin)
    c2 = inp["cell"] * scale
    V = float(abs(np.linalg.det(c2)))
    i, j = t.index("Begin final coordinates"), t.index("End final coordinates")
    blk = (f"Begin final coordinates\n     new unit-cell volume = {V / mod.BOHR_A ** 3:12.5f} a.u.^3 ({V if V_print is None else V_print:12.5f} Ang^3 )\n"
           "     density =      1.64147 g/cm^3\n\nCELL_PARAMETERS (angstrom)\n" + "".join("".join(f"{x:14.9f}" for x in r) + "\n" for r in c2)
           + "\nATOMIC_POSITIONS (crystal)\n" + "".join(f"{s}   " + "  ".join(f"{x:.10f}" for x in f) + "\n"
                                                         for s, f in zip(inp["symbols"], inp["frac"])))
    t2 = t[:i] + blk + t[j:]
    if final_scf:
        L = Path(fin).read_text().splitlines()
        k = next(n for n, ln in enumerate(L) if ln.startswith("CELL_PARAMETERS"))
        L[k + 1:k + 4] = ["  " + "  ".join(f"{x:.10f}" for x in r) for r in c2]
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "x.in").write_text("\n".join(L) + "\n")
            s = _mix(mod._fake_out(Path(d) / "x.in", E_list=[E_final], stage="sp", pp=pp, conv=conv_final,
                                   insert_before_done=mod._frag_stress(P_final)), *mix)
        s = order(s[s.index("Reading input from"):])
        t2 = (t2[:t2.index("End final coordinates")] + "End final coordinates\n\n     Final scf calculation at the relaxed structure.\n"
              + s[s.index("\n") + 1:])
    return post(t2) if post else t2


def _sums(raw):
    raw = Path(raw)
    (raw / "SHA256SUMS").unlink(missing_ok=True)
    fs = sorted(p for p in raw.rglob("*") if p.is_file())
    (raw / "SHA256SUMS").write_text("".join(f"{_sha(p)}  ./{p.relative_to(raw)}\n" for p in fs))


#: 시험용 이완 셋 · 기준상 에너지 (eV) — D 는 _fixture 가 원하는 값이 되게 B-P 를 맞춘다
_T_L2S, _T_L3 = -725.70, {"Li3PS4_mp-985583": -2100.80, "Li3PS4_mp-2646995": -2100.95, "Li3PS4_mp-1097036": -2100.70}


def _fixture(T, root, S, mod, *, D=0.30, dE_r3=0.05, P=(0.30, -0.20, 0.10), shift_b=0.0, e_li=-31900.0):
    """진짜 도구 사슬로 만든 단계 2 폴더 (조성 · 셀 모양은 10월 UMA 구조 그대로 · 에너지만 가짜) → raw 경로."""
    import shutil
    from ase import Atoms
    from ase.io import write
    T.mkdir(parents=True)
    pd, pick, raw = T / "pp", T / "raw" / "sp_pick", T / "raw"
    pd.mkdir()
    for el in mod.SPECIES:
        mod._write_fake_pp(pd, el)
    (pick / "sp_selected").mkdir(parents=True)
    src = root / "db/raw/ndo_site_2026_10_14/uma_modelc10_2026_10_16/structures"
    names = {"B-P": ["BMP_00", "BMP_01", "BMP_02", "BMP_04_OB", "BMP_00_OB", "BMP_03_OB"],
             "B-Li": ["BMLi_00", "BMLi_02", "BMLi_03", "BMLi_01_OB", "BMLi_04_OB", "BMLi_05_OB"]}
    Esp = {"BMP_00": 1.6, "BMP_01": 1.5, "BMP_02": 1.4, "BMP_04_OB": 0.0, "BMP_00_OB": 0.2, "BMP_03_OB": 0.9,
           "BMLi_00": 1.0, "BMLi_02": 0.9, "BMLi_03": 0.8, "BMLi_01_OB": 0.0, "BMLi_04_OB": 0.7, "BMLi_05_OB": 0.8}
    files = {}
    for s, ns in names.items():
        for i, nm in enumerate(ns):
            base = nm.replace("_OB", "")
            shutil.copy(src / f"{base}.xyz", pick / "sp_selected" / f"{nm}.xyz")
            files[f"sp_selected/{nm}.xyz"] = {"sha256": _sha(pick / "sp_selected" / f"{nm}.xyz"), "site": s, "base": base,
                                              "family": "O-B" if nm.endswith("_OB") else "O-P", "E_uma_eV": -500.0 + i, "end_motif": "O-P"}
    (pick / "manifest.json").write_text(json.dumps({"schema": "b2o3_site_dft_sp_selected/v1", "purpose": S.PURPOSE_SP, "files": files}))
    kw = dict(pseudo_dir=str(pd), disk_io="medium", repo_root=root)
    pl = S.cmd_sp_inputs(pick, T / "sp", mixing="local-TF:0.2", **kw)
    pp = pl["pseudo"]["files"]
    e_ref = _T_L2S, min(_T_L3.values())
    e_p = e_li + 2.0 * (4.0 * e_ref[0] - e_ref[1]) + 2.0 * D          # r1 이 자리 최저일 때 D
    E0 = {"B-P": e_p + 5.0, "B-Li": e_li + 5.0}                       # 단일점은 5 eV 위 (이완 값과 섞이면 크게 틀린다)
    for nm, j in pl["jobs"].items():
        (T / "sp" / nm / "scf.out").write_text(mod._fake_out(T / "sp" / nm / "scf.in", E_list=[E0[j["site"]] + Esp[nm]], stage="sp", pp=pp))
    S.cmd_read_sp(T / "sp", pick, raw / "sp_read_v2.json", pseudo_dir=str(pd), repo_root=root)
    (raw / "sp_dft_v2").mkdir()
    shutil.copy(T / "sp" / "sp_plan.json", raw / "sp_dft_v2" / "sp_plan.json")
    rp = S.cmd_relax_inputs(raw / "sp_read_v2.json", raw / "sp_dft_v2", pick, root / HOST_REL, raw / "relax_dft", **kw)
    Erx = {"BMP_04_OB": (e_p, P[0]), "BMLi_01_OB": (e_li, P[1]), "BMP_00_OB": (e_p + dE_r3, P[2])}

    def move(t):                                  # 최종 좌표의 첫 B 를 c 축으로 shift_b (분수) — 기록 · 탐침이 끝 좌표를 쓰는지 본다
        a = t.index("Begin final coordinates")
        m = re.compile(r"(?m)^(B\s+\S+\s+\S+\s+)(\S+)$").search(t, a)
        return t[:m.start(2)] + f"{float(m.group(2)) + shift_b:.10f}" + t[m.end(2):]
    for nm, j in rp["jobs"].items():
        e, p = Erx[nm]
        d = raw / "relax_dft" / j["dir"]
        (d / "scf.out").write_text(_mix(mod._fake_out(d / "scf.in", E_list=[e + 1.0, e + 0.4, e], stage="relax", P_kbar=10.0 * p, pp=pp,
                                                      force_last=0.0007, post=move), "local-TF", 0.2))
    refs = raw / "refs"
    refs.mkdir()
    for nm, sp_ in S.REF_SPECS.items():
        if sp_["repo"]:
            shutil.copy(root / sp_["repo"], refs / sp_["file"])
        elif nm.endswith("2646995"):              # f.u. 하나짜리 (8 원자) 가 f.u. 당 최저 — 총에너지로 고르면 다른 다형이 이긴다
            write(str(refs / sp_["file"]), Atoms("Li3PS4", scaled_positions=[[.0, .5, .0], [.5, .0, .0], [.5, .5, .5], [.0, .0, .5], [.2, .2, .3],
                                                                             [.8, .8, .3], [.2, .8, .7], [.8, .2, .7]], cell=[5.6, 5.6, 5.0], pbc=True), format="cif")
        else:
            shutil.copy(root / "db/structures/li3ps4_mp-985583.cif", refs / sp_["file"])
    (refs / "mp_fetch.json").write_text(json.dumps({"schema": S.KIND_MP_FETCH, "files": {
        s["file"]: {"sha256": _sha(refs / s["file"]), "material_id_asked": s["mp"], "material_id_returned": s["mp"], "db_version": "selftest"}
        for s in S.REF_SPECS.values() if not s["repo"]}}))
    fp = S.cmd_ref_inputs(refs, raw / "ref_dft", **kw)
    for nm, j in fp["jobs"].items():
        e = (_T_L2S if nm.startswith("Li2S") else _T_L3[nm]) * j["n_fu"]
        d = raw / "ref_dft" / nm
        (d / "scf.out").write_text(_fake_vc(mod, d / "scf.in", E_chain=[e + 0.5, e + 0.3, e + 0.2], E_final=e, pp=pp))
    _sums(raw)
    return raw


def _fake_probe(mod, plan, kin, kraw, E, *, P=0.5, mesh=None, mode="local-TF", edit=None):
    """탐침 입력 폴더 → 출력까지 있는 폴더 (E = {이름: eV})."""
    import shutil
    shutil.copytree(kin, kraw)
    for nm, j in plan["jobs"].items():
        d = Path(kraw) / j["dir"]
        t = _mix(mod._fake_out(d / "scf.in", E_list=[E[nm]], stage="sp", pp=plan["pseudo"]["files"], mesh=mesh,
                               insert_before_done=mod._frag_stress(10.0 * P)), mode, 0.2)
        (d / "scf.out").write_text(edit(t) if edit else t)
    _sums(kraw)
    return Path(kraw)


def selftest() -> int:
    import random
    import shutil
    root = Path(__file__).resolve().parents[2]
    n = [0, 0, 0]

    def chk(c, m):
        n[0] += 1
        n[1] += bool(c)
        print(("  ✓ " if c else "  ✗ ") + m)

    def refuses(kw, f, *a, **k):
        """멈추고 그 이유에 kw 가 있어야 참 (다른 이유로 멈춘 것을 통과로 읽지 않는다)."""
        try:
            f(*a, **k)
        except SystemExit as ex:
            if kw in str(ex):
                return True
            print(f"    (다른 이유로 멈춤: {str(ex)[:160]})")
        return False
    S, mod, RD = load_tools(root)
    corr = RD.eos_correction

    print("— 보고량 · 부호 · 판정 (순수 함수)")
    rnd = random.Random(7)
    e = {el: rnd.uniform(-900, -5) for el in ("Li", "P", "B", "S", "O", "Cl")}
    E = lambda comp, off=0.0: sum(k * e[el] for el, k in comp.items()) + off   # noqa: E731
    Eref = {"Li2S": E({"Li": 2, "S": 1}), "Li3PS4": E({"Li": 3, "P": 1, "S": 4})}
    chk(abs(d_value(E(S.MODELS["B-P"], 0.8), E(S.MODELS["B-Li"], 0.2), Eref["Li2S"], Eref["Li3PS4"]) - 0.3) < 1e-8,
        "[양성] 반응 계수 — 원소마다 아무 에너지를 줘도 D = (자리 몫 차)/2 만 남는다 (모델 조성 · Li₂S · Li₃PS₄ 가 정확히 지워진다)")
    chk((lean(0.10), lean(-0.10), lean(0.0999), lean(-0.0999)) == ("B-Li", "B-P", None, None),
        "[양성] 부호 — D > 0 → B-Li 가 낮다 · D < 0 → B-P 가 낮다 · 경계 0.10 포함 · 0.0999 는 못 가른다")
    chk(refuses("유한", lean, float("nan")), "[음성] D 가 NaN → 멈춘다")

    def cand(nm, s, off, P):
        return {"name": nm, "site": s, "E_eV": E(S.MODELS[s], off), "P_GPa": P, "V_A3": 2436.33}
    c3 = [cand("r1", "B-P", 0.60, 0.1), cand("r3", "B-P", 0.62, 1.0), cand("r2", "B-Li", 0.0, 0.8)]
    t = d_table(c3, Eref, corr)
    want = ((0.62 + corr(1.0, 2436.33, 21.7)) - corr(0.8, 2436.33, 32.5)) / 2
    row = next(r for r in t[1:] if r["B_GPa"] == {"B-P": 21.7, "B-Li": 32.5})
    chk(len(t) == 5 and t[0]["B_GPa"] is None and t[0]["site_min"]["B-P"] == "r1" and row["site_min"]["B-P"] == "r3"
        and abs(row["D_eV_per_B"] - want) < 1e-8 and corr(1.0, 2436.33, 21.7) < 0,
        "[양성] 2² 조합 — 조합마다 자리 최저를 다시 고른다 (보정 전 r1 → 보정 뒤 r3) · 자리마다 다른 B · 보정은 에너지를 낮춘다")
    chk(sorted((r["B_GPa"]["B-P"], r["B_GPa"]["B-Li"]) for r in t[1:]) == [(21.7, 21.7), (21.7, 32.5), (32.5, 21.7), (32.5, 32.5)],
        "[양성] 조합 넷 = 21.7 · 32.5 GPa 의 자리별 독립")
    chk(refuses("두 자리", d_table, c3[:2], Eref, corr), "[음성] 한 자리만 있으면 D 를 내지 않는다")
    ok_t = d_table([cand("r1", "B-P", 0.60, 0.1), cand("r2", "B-Li", 0.0, 0.1)], Eref, corr)
    j = judge({"3 3 1": ok_t}, {"r1": 0.1, "r2": 2.0})
    chk(j["code"] == "a" and j["lower_site"] == "B-Li", "[양성] 다섯 줄이 모두 같은 자리 → (a) B-Li · |P| = 2.0 은 통과")
    chk(judge({"3 3 1": ok_t}, {"r1": 0.1, "r2": -2.01})["code"] == "EOS" and judge({"3 3 1": ok_t}, {"r1": float("nan")})["code"] == "EOS",
        "[음성] |P| > 2 GPa (음수 쪽) · 못 읽은 P → 판정하지 않고 EOS")
    sp_t = d_table([cand("r1", "B-P", 0.28, 0.6), cand("r2", "B-Li", 0.0, 0.0)], Eref, corr)
    js = judge({"3 3 1": sp_t}, {"r1": 0.6})
    chk(sp_t[0]["lower_site"] == "B-Li" and {r["lower_site"] for r in sp_t[1:]} == {None} and js["code"] == "b"
        and any("조합이 갈린다" in w for w in js["why"]), "[음성] 보정 전 0.14 → 보정 뒤 0.10 아래 → 조합 갈림으로 (b)")
    lo_t = d_table([cand("r1", "B-P", 0.10, 0.1), cand("r2", "B-Li", 0.0, 0.1)], Eref, corr)
    chk(judge({"3 3 1": ok_t, "4 4 1": lo_t}, {"r1": 0.1})["code"] == "b" and judge({"3 3 1": lo_t, "4 4 1": ok_t}, {"r1": 0.1})["code"] == "b",
        "[음성] k 탐침 앞뒤 중 한쪽만 (a) → (b) (READINGS ①)")
    jl = judge({"3 3 1": lo_t, "4 4 1": lo_t}, {"r1": 0.1})
    chk(jl["code"] == "b" and jl["lower_site"] is None and "보정 전 |D| < 0.10" in jl["why"][0] and not any("갈린다" in w for w in jl["why"]),
        "[음성] 모든 조합이 한결같이 |D| < 0.10 → (a) 가 아니라 (b)")
    neg_t = d_table([cand("r1", "B-P", -0.60, 0.1), cand("r2", "B-Li", 0.0, 0.1)], Eref, corr)
    chk(judge({"3 3 1": ok_t, "4 4 1": neg_t}, {"r1": 0.1})["code"] == "b" and judge({"3 3 1": neg_t}, {"r1": 0.1})["lower_site"] == "B-P",
        "[음성] 탐침 뒤 부호가 뒤집힘 → (b) · [양성] D < 0 이면 B-P")
    chk("Li 자리 쪽이 B 하나당 0.30 eV" in sentences({"code": "a", "lower_site": "B-Li"}, 0.3)[0]
        and " P 자리 쪽이 B 하나당 0.25 eV" in sentences({"code": "a", "lower_site": "B-P"}, -0.25)[0]
        and "못 가른다" in sentences({"code": "b", "lower_site": None}, 0.05)[0] and sentences({"code": "b", "lower_site": None}, 0.14) == []
        and sentences({"code": "EOS", "lower_site": None}, 0.3) == [],
        "[양성 · 음성] 문장은 카드 5 의 것만 · 조합 갈림으로 (b) 면 '|D| < 0.10' 문장을 내지 않는다")
    x = "  Li 0.1234567890  1.0000000000\nK_POINTS automatic\n3 3 1 0 0 0\n"
    chk(same_input(x, x) == "같은 바이트" and "마지막 자리" in (same_input(x, x.replace("0.1234567890", "0.1234567891")) or "")
        and same_input(x, x.replace("0.1234567890", "0.1234577890")) is None and same_input(x, x.replace("3 3 1", "4 4 1")) is None
        and same_input(x, x.replace("Li", "Na")) is None and same_input(x, x + "x\n") is None,
        "[양성 · 음성] 입력 대조 — 같은 바이트 · 마지막 자리만 다름은 받고 1e-6 차 · k · 원소 · 줄 수가 다르면 거부")

    print("— 카드 · 고정한 판")
    chk(check_card(root)["path"] == CARD_REL, "[양성] 카드 2 · 4 절이 이 도구의 식 · 문턱을 그대로 말한다")
    with tempfile.TemporaryDirectory() as tt:
        R = Path(tt)
        for rel in (*PINS, CARD_REL):
            (R / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(root / rel, R / rel)
        (R / CARD_REL).write_text((R / CARD_REL).read_text(encoding="utf-8").replace("|ΔD| > 0.02 eV/B", "|ΔD| > 0.05 eV/B"), encoding="utf-8")
        chk(refuses("카드 2 · 4 절", check_card, R), "[음성] 카드의 탐침 문턱이 바뀌면 → 멈춘다")
        (R / SITE_REL).write_text((R / SITE_REL).read_text(encoding="utf-8") + "\n", encoding="utf-8")
        chk(refuses("고정한 판", load_tools, R), "[음성] 고정한 도구가 한 글자라도 다르면 → 멈춘다")

    print("— 저장소의 진짜 QE 7.4.1 출력")
    s9 = root / "db/raw/b2o3_bo_stage9_dft_2026_11_20"
    q1 = root / "db/raw/ndo_site_dft_2026_10_15/q1_singlepoint_2026_10_16"
    V0 = mod.DFT["ref_cell"]["V0_A3"]
    if (s9 / "relax_verdict.json").is_file() and (q1 / "site_dg_dft.json").is_file():
        pp9 = json.loads((s9 / "dft_plan.json").read_text())["pseudo"]["files"]
        same = []
        for r in json.loads((s9 / "relax_verdict.json").read_text())["rows"]:
            d = s9 / "relax" / r["job"]
            v, q = read_relax_out(mod, d / "scf.in", d / "scf.out", pp9, V0)
            same.append(not q and (v["E_eV"], v["P_GPa"], v["V_A3"], v["bfgs"], v["force_max_comp_RyBohr"], v["scf_out_sha256"])
                        == (r["E_eV"], r["P_GPa"], r["V_A3"], r["bfgs"], r["final_force_max_comp_RyBohr"], r["output"]["sha256"]))
        chk(same == [True] * 3, "[양성] 9 단계 이완 셋 — E · P · V · BFGS · 힘 · sha256 이 relax_verdict.json 과 같다")
        d = s9 / "relax" / "rx_FB_cfg0040"
        with tempfile.TemporaryDirectory() as tt:
            b = (d / "scf.out").read_bytes()
            (Path(tt) / "scf.out.gz").write_bytes(gzip.compress(b, mtime=0))
            with plain_out(tt, "x", {"x/scf.out": hashlib.sha256(b).hexdigest()}) as f:
                v, q = read_relax_out(mod, d / "scf.in", f, pp9, V0)
            chk(not q and v["scf_out_sha256"] == hashlib.sha256(b).hexdigest(), "[양성] 압축본 — 풀어서 같은 값 · 압축 전 sha256 기록과 맞춘다")
            chk(refuses("압축 전 기록", lambda: plain_out(tt, "x", {}).__enter__()), "[음성] 압축 전 sha256 기록이 없으면 → 멈춘다")
            (Path(tt) / "scf.out").write_bytes(b)
            chk(refuses("둘 다", lambda: plain_out(tt, "x", {}).__enter__()), "[음성] scf.out 과 scf.out.gz 가 둘 다 있으면 → 멈춘다")
        q = read_relax_out(mod, d / "scf.in", s9 / "relax" / "rx_FP_cfg0015" / "scf.out", pp9, V0)[1]
        chk(any("좌표" in x or "prefix" in x for x in q), "[음성] 다른 잡의 진짜 출력을 넣으면 → 처음 좌표 · prefix 로 거부")
        dg = json.loads((q1 / "site_dg_dft.json").read_text())
        E1 = json.dumps(dg)
        loose = {"smearing": "marzari-vanderbilt", "relax": {**mod.DFT["relax"], "forc_conv_thr": 1e-4, "etot_conv_thr": 1e-6}}
        with dft_override(mod, **loose):          # 이 두 출력은 mv 번짐 · 1e-6/1e-4 로 돌았다 — 꼴만 같다 (값은 이 카드에 안 쓴다)
            got = {}
            for x, nfu in (("Li2S", 1), ("Li3PS4", 4)):
                v, q = read_vc_out(mod, q1 / x / "scf.in", q1 / x / "scf.out", pp9)
                got[x] = None if q else v["E_eV"] / nfu
            chk(got["Li2S"] is not None and got["Li3PS4"] is not None and all(f"{got[k]:.6f}"[:-1] in E1 for k in got),
                "[양성] 진짜 vc-relax 둘 (Li₂S 6 · Li₃PS₄ 36 scf) — 최종 scf 에너지가 Nd Q1 기록과 같다")
            real = (q1 / "Li2S" / "scf.out").read_text()
            with tempfile.TemporaryDirectory() as tt:
                def vc(txt, fin=q1 / "Li2S" / "scf.in"):
                    f = Path(tt) / "o"
                    f.write_text(txt)
                    return " · ".join(read_vc_out(mod, fin, f, pp9)[1])
                ie = real.index("End final coordinates")
                cut = real[:real.index("\n", ie) + 1] + "\n   JOB DONE.\n"
                chk(vc(real) == "" and "최종 scf 가 없다" in vc(cut), "[음성] 진짜 출력에서 최종 scf 를 잘라 내면 → 거부 (사슬 끝 값을 대신 쓰지 않는다)")
                half = real[:ie] + real[ie:].replace("     convergence has been achieved", "     convergence NOT achieved", 1)
                chk("수렴 아님" in vc(half), "[음성] 최종 scf 가 수렴 안 함 → 거부")
                chk("사슬의 블록 수" in vc(real.replace("Forces acting on atoms", "Forces  on atoms", 1)), "[음성] 사슬에서 힘 블록 하나가 빠지면 → 거부")
                m = re.search(r"(?m)^!    total energy.*$", real[ie:]).group(0)
                chk("원소 순서" in vc(real, q1 / "Li3PS4" / "scf.in"), "[음성] 다른 기준상의 입력과 짝지으면 → 거부")
                (Path(tt) / "k.in").write_text((q1 / "Li2S" / "scf.in").read_text().replace("4 4 4 0 0 0", "5 5 5 0 0 0"))
                r_ = vc(real, Path(tt) / "k.in")
                chk("첫 SCF: 요청 격자 [5, 5, 5]" in r_ and "최종 scf: 요청 격자 [5, 5, 5]" in r_, "[음성] k 격자가 입력과 다르면 → 첫 SCF · 최종 scf 둘 다에서 거부")
                chk("최종 scf" in vc(real.replace(m, m + "\n" + m)), "[음성] 최종 scf 의 총에너지 줄이 둘이면 → 거부")
        q = read_vc_out(mod, q1 / "Li2S" / "scf.in", q1 / "Li2S" / "scf.out", pp9)[1]
        chk(any("bfgs 기준" in x for x in q) and any("smearing" in x for x in q), "[음성] 계약이 다른 진짜 출력 (mv 번짐 · 다른 문턱) → 거부")
    else:
        n[2] += 1
        print("  ⚠ 건너뜀 — 저장소 원자료 (9 단계 · Nd Q1) 가 이 체크아웃에 없다")

    with tempfile.TemporaryDirectory() as tt:
        T = Path(tt)
        print("— 읽기 (진짜 도구 사슬로 만든 가짜 단계 2 폴더)")
        raw = _fixture(T / "A", root, S, mod, D=0.30, shift_b=0.01)
        v = cmd_read(raw, T / "read.json", root, pseudo_dir=str(T / "A" / "pp"), xyz_dir=T / "xyz")
        by = {r["name"]: r for r in v["relaxed"]}
        chk(abs(v["D_k331"][0]["D_eV_per_B"] - 0.30) < 1e-5 and v["D_k331"][0]["lower_site"] == "B-Li" and len(v["D_k331"]) == 5
            and v["before_kprobe"]["code"] == "a" and "판정_아님" in v["before_kprobe"],
            "[양성] D = 0.30 eV/B 재현 (이완 값 · 최종 scf 기준상) · 'k 탐침 전 · 판정 아님' 표시")
        chk(v["reference_used"]["Li3PS4"] == "Li3PS4_mp-2646995" and abs(v["reference_used"]["E_eV_per_fu"]["Li3PS4"] + 2100.95) < 1e-5
            and abs(v["reference_used"]["E_eV_per_fu"]["Li2S"] + 725.70) < 1e-5,
            "[양성] Li₃PS₄ = f.u. 당 최저 (f.u. 하나짜리 다형 · 총에너지로는 안 이긴다) · 에너지 = 최종 scf (사슬 끝은 0.2 eV 위)")
        chk((by["BMP_04_OB"]["P_GPa"], by["BMLi_01_OB"]["P_GPa"], by["BMP_00_OB"]["P_GPa"]) == (0.3, -0.2, 0.1)
            and by["BMP_04_OB"]["bfgs"] == {"scf_cycles": 3, "steps": 2} and abs(by["BMP_04_OB"]["V_A3"] - 2436.33) < 0.01
            and abs(by["BMP_04_OB"]["force_max_comp_RyBohr"] - 0.0007) < 1e-12 and abs(by["BMP_04_OB"]["E_minus_single_point_eV"] + 5.0) < 1e-5
            and by["BMP_04_OB"]["scf_out_sha256"] == _sha(raw / "relax_dft/r1_BMP_04_OB/scf.out"),
            "[양성] 잡마다 P (kbar → GPa) · V · BFGS 걸음 · 마지막 힘 성분 최대 · 출력 sha256")
        mv = by["BMP_04_OB"]["structure"]["b_moved_in_dft_relax_A"]
        chk(abs(mv[0] - 0.70) < 0.01 and mv[1] == 0.0 and by["BMP_04_OB"]["structure"]["b_moved_from_october_site_A"] is not None
            and len(by["BMP_04_OB"]["structure"]["end_o_partners"]) == 3 and len(by["BMP_04_OB"]["structure"]["end_b_shells"]) == 2,
            "[양성] 끝 꼴 기록은 이완의 **마지막** 좌표로 (옮긴 B 하나만 0.70 Å) · 10월 처음 자리에서의 거리 · O 셋 · B 둘")
        chk(all(abs(r["table_2D_eV_per_B2O3"] - 2 * r["D_eV_per_B"]) < 1e-12 for r in v["D_k331"]) and abs(v["G3_single_point"]["O-B_minus_O-P_eV"]["B-P"] + 1.4) < 1e-5
            and abs(v["G3_single_point"]["O-B_minus_O-P_eV"]["B-Li"] + 0.8) < 1e-5 and abs(v["G3_single_point"]["spread_12_eV"]["B-P"] - 1.6) < 1e-5,
            "[양성] 표값 = 2D · 단일점의 자리별 (O–B − O–P) 차 · 퍼짐")
        chk(abs(v["within_site"]["B-P"]["second_minus_first_eV"] - 0.05) < 1e-5 and v["within_site"]["B-Li"]["second_minus_first_eV"] is None
            and v["within_site"]["B-P"]["relaxed_order"][0] == "BMP_04_OB", "[양성] 자리 안 차 — 이완 하나뿐인 자리는 0 이 아니라 없음")
        g = v["G3_single_point"]
        chk(abs(g["D_O-B_only"] - 0.30) < 1e-5 and abs(g["D_O-P_only"] - (0.30 + (1.4 - 0.8) / 2)) < 1e-5 and g["relaxed_families"] == ["O-B"]
            and "판정 아님" in g["note"], "[양성] G3 — O–P 꼴만 · O–B 꼴만 · 둘 합친 단일점 수준 D (기록)")
        chk(set(v["gates"]["G2"]["relax"].values()) == {"같은 바이트"} == set(v["gates"]["G2"]["ref"].values()) and v["gates"]["G2_pseudo"] == "실물 대조"
            and sorted(p.name for p in (T / "xyz").iterdir())[0] == "rx_BMLi_01_OB.vasp", "[양성] G2 — 일곱 입력을 다시 만들어 같은 바이트 · 구조 xyz + vasp")
        chk(refuses("이미 있다", cmd_read, raw, T / "read.json", root, xyz_dir=T / "xyz9") and not (T / "xyz9").exists(),
            "[음성] 판독 JSON 이 이미 있으면 → 덮지 않는다 · 구조도 쓰지 않는다")

        def clone(tag, edit):
            d = T / f"c_{tag}"
            shutil.copytree(raw, d)
            edit(d)
            _sums(d)
            return d

        def rd(tag, edit, kw, why):
            d = clone(tag, edit)
            chk(refuses(kw, cmd_read, d, T / f"r_{tag}.json", root) and not (T / f"r_{tag}.json").exists(), f"[음성] {why}")
        rx1, rx2, rx3 = (f"relax_dft/{x}" for x in ("r1_BMP_04_OB", "r2_BMLi_01_OB", "r3_BMP_00_OB"))
        pp = json.loads((raw / "relax_dft/relax_plan.json").read_text())["pseudo"]["files"]

        def sub(rel, a, b, cnt=1):
            def f(d):
                t_ = (d / rel).read_text()
                assert a in t_, (rel, a)
                (d / rel).write_text(t_.replace(a, b, cnt))
            return f
        rd("nobfgs", sub(f"{rx3}/scf.out", "bfgs converged in", "bfgs stopped in"), "G1", "이완 하나가 bfgs 수렴 안 함 → D 없음 (둘째 후보라도)")
        rd("nosr", lambda d: (d / "ref_dft/Li3PS4_mp-985583/scf.out").write_text(
            _fake_vc(mod, d / "ref_dft/Li3PS4_mp-985583/scf.in", E_chain=[-8403.0, -8403.2], E_final=None, pp=pp, final_scf=False)),
            "최종 scf 가 없다", "기준상 하나에 최종 scf 가 없음 → D 없음 (최저가 아닌 다형이라도)")
        rd("noref", lambda d: (d / "ref_dft/Li3PS4_mp-2646995/scf.out").unlink(), "출력 누락", "기준상 출력 하나 빠짐 → D 없음")
        rd("norx", lambda d: (d / f"{rx3}/scf.out").unlink(), "출력 누락", "이완 출력 하나 (둘째 후보) 빠짐 → D 없음")
        rd("in1", sub(f"{rx1}/scf.in", "mixing_beta = 0.2", "mixing_beta = 0.3"), "계획 뒤 바뀌었다", "이완 입력을 바꿔치기 → 계획 sha256 으로 거부")

        def in2(d):
            sub(f"{rx1}/scf.in", "conv_thr = 1.0d-8", "conv_thr = 1.0d-6")(d)
            f = d / "relax_dft/relax_plan.json"
            pj = json.loads(f.read_text())
            pj["jobs"]["BMP_04_OB"]["scf_in_sha256"] = _sha(d / f"{rx1}/scf.in")
            f.write_text(json.dumps(pj, ensure_ascii=False))
        rd("in2", in2, "다시 만든 입력과 다르다", "입력과 계획 sha256 을 같이 바꿔도 → 다시 만든 입력과 달라 거부")

        def in3(d):
            f = d / "ref_dft/ref_plan.json"
            pj = json.loads(f.read_text())
            pj["jobs"]["Li3PS4_mp-985583"]["n_fu"] = 2
            f.write_text(json.dumps(pj, ensure_ascii=False))
        rd("nfu", in3, "f.u. 수", "기준상 계획의 f.u. 수를 바꾸면 → 거부 (f.u. 당 에너지가 틀어진다)")

        def swap(d):
            a, b = d / f"{rx1}/scf.out", d / f"{rx3}/scf.out"
            ta, tb = a.read_text(), b.read_text()
            a.write_text(tb), b.write_text(ta)
        rd("swap", swap, "G1", "두 이완의 출력을 서로 바꾸면 → 처음 좌표 · prefix 로 거부")
        def swap_ref(d):
            a, b = d / "ref_dft/Li3PS4_mp-985583/scf.out", d / "ref_dft/Li3PS4_mp-1097036/scf.out"
            ta, tb = a.read_text(), b.read_text()
            a.write_text(tb), b.write_text(ta)
        rd("swapref", swap_ref, "prefix", "같은 원자 수의 기준상 둘의 출력을 서로 바꾸면 → prefix 로 거부")
        rd("fetch", sub("refs/mp_fetch.json", '"db_version": "selftest"', '"db_version": "other"'), "다르다", "MP 받은 기록을 고치면 → 기준상 계획과 달라 거부")
        rd("scfnot", sub(f"{rx1}/scf.out", "convergence has been achieved in  12", "convergence NOT achieved after 200"), "G1", "이완 안의 SCF 하나가 수렴 안 함 → D 없음")
        rd("mix", sub(f"{rx2}/scf.out", "8  local-TF  mixing", "8  plain     mixing"), "믹싱", "출력의 믹싱이 입력 (개정 1) 과 다름 → 거부")
        rd("mixb", sub(f"{rx2}/scf.out", "mixing beta               =       0.2000", "mixing beta               =       0.3000"), "믹싱",
           "출력의 β 만 입력과 다름 → 거부")
        rd("nomix", lambda d: (d / f"{rx2}/scf.out").write_text(re.sub(r"     mixing beta[^\n]*\n", "", (d / f"{rx2}/scf.out").read_text())), "믹싱 줄",
           "출력에서 믹싱 줄을 못 읽음 → '없음' 이 아니라 거부")
        rd("md5", sub("ref_dft/Li2S_mp-1153/scf.out", pp["S"]["md5"], "0" * 32), "유사포텐셜", "출력의 PP MD5 가 계획과 다름 → 거부 (실물이 없어도 잡는다)")

        def l2s(**kw):
            return lambda d: (d / "ref_dft/Li2S_mp-1153/scf.out").write_text(
                _fake_vc(mod, d / "ref_dft/Li2S_mp-1153/scf.in", **{"E_chain": [-725.6, -725.65], "E_final": -725.7, "pp": pp, **kw}))
        rd("press", l2s(cell_crit="5.0E+00"), "bfgs 기준", "기준상 vc-relax 가 느슨한 압력 기준으로 끝남 → 거부")
        rd("press2", l2s(press="5.0E+00"), "머리의 이완 문턱", "기준상 머리의 압력 문턱이 입력과 다름 → 거부")
        rd("nstep", l2s(post=lambda s: s.replace("nstep                     =          200", "nstep                     =          100", 1)), "nstep",
           "기준상 머리의 nstep 이 계약과 다름 → 거부")
        rd("order", l2s(reorder=False), "순서", "사슬의 '!' · 수렴 줄 순서가 실물과 다름 → 거부")
        rd("enth", l2s(post=lambda s: re.sub(r"(Final enthalpy +=) +\S+", r"\1     -53.0000000000", s)), "Final enthalpy",
           "Final enthalpy 가 사슬 마지막 총에너지와 다름 (다른 실행이 섞임) → 거부")
        rd("refbfgs", l2s(post=lambda s: s.replace("bfgs converged in", "bfgs stopped in", 1)), "bfgs converged 가 0 번",
           "기준상 vc-relax 가 bfgs 수렴 안 함 → 거부")

        def not2(s):                               # 사슬 둘째 SCF 에만 (첫 · 끝 조각은 고정한 검사가 따로 본다)
            a_, b_, c_ = s.split("Forces acting on atoms", 2)
            return a_ + "Forces acting on atoms" + b_ + "convergence NOT achieved after 200 iterations: stopping\n     Forces acting on atoms" + c_
        rd("refnot", l2s(post=not2), "convergence NOT achieved", "기준상 사슬 가운데 SCF 하나가 수렴 안 함 → 거부")
        rd("refsym", l2s(post=lambda s: re.sub(r"(?s)(Begin final coordinates.*?ATOMIC_POSITIONS \(crystal\)\n)\S+", r"\1P", s, count=1)), "원소 순서",
           "기준상 최종 좌표의 원소가 입력과 다름 → 거부")
        rd("refmix", l2s(mix=("local-TF", 0.2)), "믹싱", "기준상이 후보의 믹싱으로 돈 것 → 거부 (기준상은 판 고정 plain 0.3)")
        rd("thr", l2s(conv_final="1.0E-06"), "느슨", "최종 scf 의 수렴 문턱이 입력보다 느슨함 → 거부")
        rd("vol", l2s(V_print=60.0), "최종 부피", "찍힌 최종 부피와 최종 셀이 어긋남 → 거부")
        (T / "pp2").mkdir()
        for f in (T / "A" / "pp").iterdir():
            shutil.copy(f, T / "pp2" / f.name)
        with open(T / "pp2" / mod.PP["S"], "a") as f:
            f.write("\n")
        chk(refuses("실물이 계획의 기록과 다르다", cmd_read, raw, T / "r_pp.json", root, pseudo_dir=str(T / "pp2")),
            "[음성] --pseudo_dir 의 파일이 계획의 기록과 다르면 → 멈춘다")
        rd("nopick", lambda d: shutil.rmtree(d / "sp_pick"), "모은 폴더에", "sp_pick 이 없으면 → 입력을 다시 못 만들어 멈춘다")
        rd("spread", sub("sp_read_v2.json", '"G1"', '"G9"'), "다르다", "단일점 판독을 고치면 → 이완 계획의 sha256 결속으로 거부")
        rd("extra", lambda d: shutil.copytree(d / rx1, d / "relax_dft/r4_X"), "계획에 없는 폴더", "계획에 없는 잡 폴더가 끼면 → 거부")
        d = T / "c_sum"
        shutil.copytree(raw, d)
        (d / f"{rx1}/scf.out").write_text((d / f"{rx1}/scf.out").read_text() + " ")
        chk(refuses("값이 다른", cmd_read, d, T / "r_sum.json", root), "[음성] SHA256SUMS 뒤에 바뀐 파일 → 멈춘다")
        (d / "stray.txt").write_text("x")
        chk(refuses("폴더에만", cmd_read, d, T / "r_sum.json", root), "[음성] SHA256SUMS 에 없는 파일 → 멈춘다")

        def gz(d):
            o = []
            for rel in (rx1, rx2, rx3):
                b = (d / rel / "scf.out").read_bytes()
                (d / rel / "scf.out.gz").write_bytes(gzip.compress(b, mtime=0))
                (d / rel / "scf.out").unlink()
                o.append(f"{hashlib.sha256(b).hexdigest()}  ./{rel}/scf.out\n")
            (d / "ORIGINAL_SHA256SUMS").write_text("".join(o))
        vz = cmd_read(clone("gz", gz), T / "r_gz.json", root)
        chk(vz["D_k331"] == v["D_k331"] and vz["relaxed"] == v["relaxed"] and "출력의 MD5" in vz["gates"]["G2_pseudo"],
            "[양성] 압축한 회수본도 같은 값 · PP 실물 없이 읽으면 그렇게 적는다")

        print("— k 탐침 입력 · 판정")
        plan = cmd_kprobe_inputs(T / "read.json", raw, T / "kin", root)
        ti = (T / "kin/k1_BMP_04_OB/scf.in").read_text()
        pi, pr = mod.parse_pw_in(T / "kin/k1_BMP_04_OB/scf.in"), mod.parse_pw_in(raw / rx1 / "scf.in")
        chk(sorted(p.name for p in (T / "kin").iterdir()) == ["k1_BMP_04_OB", "k2_BMLi_01_OB", "kprobe_plan.json"]
            and "calculation = 'scf'" in ti and "\n4 4 1 0 0 0\n" in ti and "mixing_mode = 'local-TF'" in ti and "mixing_beta = 0.2" in ti
            and "tstress = .true." in ti and "disk_io = 'medium'" in ti and "&IONS" not in ti,
            "[양성] 자리 최저 둘 (B-P 먼저) · SCF · k 4 4 1 · 개정 1 믹싱 · tstress · disk_io 그대로")
        iB = pr["symbols"].index("B")
        dz = pi["frac"][iB] - pr["frac"][iB]
        chk(np.abs(pi["cell"] - pr["cell"]).max() < 1e-9 and abs(dz[2] - 0.01) < 1e-8 and np.abs(np.delete(pi["frac"] - pr["frac"], iB, 0)).max() < 1e-8
            and {k: pi["keys"][k] for k in ("ecutwfc", "ecutrho", "smearing", "degauss", "conv_thr", "pseudo_dir", "electron_maxstep")}
            == {k: pr["keys"][k] for k in ("ecutwfc", "ecutrho", "smearing", "degauss", "conv_thr", "pseudo_dir", "electron_maxstep")},
            "[양성] 탐침 구조 = 이완의 마지막 좌표 (시작 좌표 아님) · 같은 셀 · 다른 설정 그대로")
        chk(not re.search(r"-?[0-9]{3,}\.[0-9]{3,}", json.dumps(plan)) and "E_eV" not in json.dumps(plan), "[양성] 탐침 계획에 에너지가 없다")
        chk(refuses("비어 있지 않다", cmd_kprobe_inputs, T / "read.json", raw, T / "kin", root), "[음성] 탐침 폴더가 비어 있지 않으면 → 덮지 않는다")
        e3 = {r["name"]: r["E_eV"] for r in v["relaxed"]}
        vd = lambda k, out, **kw: cmd_verdict(kw.get("read", T / "read.json"), kw.get("raw", raw), kw.get("plan", k / "kprobe_plan.json"),   # noqa: E731
                                              k, T / out, root)
        k0 = _fake_probe(mod, plan, T / "kin", T / "k0", {"BMP_04_OB": e3["BMP_04_OB"] - 0.50, "BMLi_01_OB": e3["BMLi_01_OB"] - 0.47})
        w = vd(k0, "v0.json")
        chk(not w["kprobe"]["triggered"] and abs(w["kprobe"]["dD_eV_per_B"] + 0.015) < 1e-5 and w["k_used"] == [3, 3, 1] and abs(w["D_eV_per_B"] - 0.30) < 1e-5
            and w["verdict"]["code"] == "a" and w["verdict"]["lower_site"] == "B-Li" and "0.30 eV" in w["allowed_sentences"][0]
            and abs(w["relative_formation_energy_eV_per_B2O3"]["B-P"] - 0.60) < 1e-5 and w["ask_user"] == [],
            "[양성] 탐침 불발 (ΔD −0.015) → [3,3,1] 값 그대로 · (a) B-Li · 표값 2D = 0.60")
        k1 = _fake_probe(mod, plan, T / "kin", T / "k1", {"BMP_04_OB": e3["BMP_04_OB"] - 0.10, "BMLi_01_OB": e3["BMLi_01_OB"] - 0.15}, P=3.0)
        w = vd(k1, "v1.json")
        chk(w["kprobe"]["triggered"] and abs(w["kprobe"]["dD_eV_per_B"] - 0.025) < 1e-5 and w["k_used"] == [4, 4, 1] and abs(w["D_eV_per_B"] - 0.325) < 1e-5
            and w["verdict"]["code"] == "a" and w["kprobe"]["rows"][0]["P_GPa"] == 0.3 and w["kprobe"]["rows"][0]["P_at_441_GPa"] == 3.0,
            "[양성] 탐침 발동 (ΔD +0.025) → [4,4,1] 값으로 · 압력 어림은 이완의 P (탐침의 P 는 기록만)")
        k2 = _fake_probe(mod, plan, T / "kin", T / "k2", {"BMP_04_OB": e3["BMP_04_OB"] - 0.50, "BMLi_01_OB": e3["BMLi_01_OB"]})
        w = vd(k2, "v2.json")
        chk(w["kprobe"]["triggered"] and abs(w["D_eV_per_B"] - 0.05) < 1e-5 and w["verdict"]["code"] == "b" and "못 가른다" in w["allowed_sentences"][0],
            "[음성] 탐침이 D 를 0.05 로 바꿈 → (b) '못 가른다'")
        chk(refuses("k 점", vd, _fake_probe(mod, plan, T / "kin", T / "k3", e3, mesh=[3, 3, 1]), "v3.json"), "[음성] 탐침 출력이 k 3 3 1 로 돈 것 → 거부")
        chk(refuses("믹싱", vd, _fake_probe(mod, plan, T / "kin", T / "k4", e3, mode="plain"), "v4.json"), "[음성] 탐침 출력의 믹싱이 다름 → 거부")
        k5 = _fake_probe(mod, plan, T / "kin", T / "k5", e3)
        (k5 / "k2_BMLi_01_OB/scf.out").unlink(); _sums(k5)
        chk(refuses("누락", vd, k5, "v5.json"), "[음성] 탐침 하나 빠짐 → 판정하지 않는다")
        k6 = _fake_probe(mod, plan, T / "kin", T / "k6", e3)
        (k6 / "k1_BMP_04_OB/scf.in").write_text(ti.replace("ecutwfc = 52.0", "ecutwfc = 50.0")); _sums(k6)
        chk(refuses("다시 만든 입력", vd, k6, "v6.json"), "[음성] 탐침 입력이 바뀜 → 거부")
        k7 = _fake_probe(mod, plan, T / "kin", T / "k7", e3)
        shutil.copytree(k7 / "k1_BMP_04_OB", k7 / "k9_X"); _sums(k7)
        chk(refuses("계획에 없는 잡", vd, k7, "v9.json"), "[음성] 탐침 폴더에 계획에 없는 잡이 끼면 → 거부")
        rj = json.loads((T / "read.json").read_text()); rj["D_k331"][0]["D_eV_per_B"] = -0.30
        (T / "read_t.json").write_text(json.dumps(rj, ensure_ascii=False))
        chk(refuses("다시 낸 것과 다르다", vd, k0, "v7.json", read=T / "read_t.json")
            and refuses("다시 낸 것과 다르다", cmd_kprobe_inputs, T / "read_t.json", raw, T / "kin7", root),
            "[음성] 판독 JSON 의 D 를 고치면 → 원자료에서 다시 낸 것과 달라 탐침 · 판정 둘 다 멈춘다")
        pj = json.loads((T / "kin/kprobe_plan.json").read_text()); pj["jobs"]["BMP_04_OB"]["nat"] = 120
        (T / "plan_t.json").write_text(json.dumps(pj, ensure_ascii=False))
        chk(refuses("탐침 계획", vd, k0, "v8.json", plan=T / "plan_t.json"), "[음성] 탐침 계획을 고치면 → 거부")
        chk(refuses("이미 있다", vd, k0, "v0.json"), "[음성] 판정 JSON 이 이미 있으면 → 덮지 않는다")

        print("— 다른 갈래 (B-P 쪽 · 조합이 자리 최저를 바꿈 · 조합 갈림 · |P| > 2)")
        raw2 = _fixture(T / "B", root, S, mod, D=-0.25, dE_r3=0.004, P=(0.0, 0.0, -0.9))
        v2 = cmd_read(raw2, T / "read2.json", root)
        p2 = cmd_kprobe_inputs(T / "read2.json", raw2, T / "kin2", root)
        chk(v2["before_kprobe"]["lower_site"] == "B-P" and v2["D_k331"][0]["site_min"]["B-P"] == "BMP_04_OB"
            and v2["D_k331"][1]["site_min"]["B-P"] == "BMP_00_OB" and [j_["dir"] for j_ in p2["jobs"].values()] == ["k1_BMP_04_OB", "k2_BMP_00_OB", "k3_BMLi_01_OB"],
            "[양성] 압력 조합이 B-P 최저를 r3 로 바꾸면 → 탐침 대상 셋 (READINGS ③) · D < 0 → B-P")
        e4 = {r["name"]: r["E_eV"] for r in v2["relaxed"]}
        w = cmd_verdict(T / "read2.json", raw2, T / "kin2/kprobe_plan.json", _fake_probe(mod, p2, T / "kin2", T / "kr2", e4), T / "vb.json", root)
        chk(w["verdict"] ["code"] == "a" and w["verdict"]["lower_site"] == "B-P" and " P 자리 쪽이 B 하나당 0.25 eV" in w["allowed_sentences"][0],
            "[양성] 셋을 탐침한 판정 — (a) B-P · 문장의 자리 이름과 부호")
        raw3 = _fixture(T / "C", root, S, mod, D=0.13, P=(1.2, 0.0, 0.5))
        v3 = cmd_read(raw3, T / "read3.json", root)
        p3 = cmd_kprobe_inputs(T / "read3.json", raw3, T / "kin3", root)
        w = cmd_verdict(T / "read3.json", raw3, T / "kin3/kprobe_plan.json", _fake_probe(mod, p3, T / "kin3", T / "kr3", {r["name"]: r["E_eV"] for r in v3["relaxed"]}),
                        T / "vc.json", root)
        chk(w["verdict"]["code"] == "b" and w["D_eV_per_B"] > MARGIN and w["allowed_sentences"] == [] and "EOS" in w["ask_user"][0],
            "[음성] 보정 전 0.13 · 조합이 갈림 → (b) 인데 카드의 (b) 문장은 안 쓰고 사용자에게 묻는다")
        e5 = {r["name"]: r["E_eV"] for r in v3["relaxed"]}
        w = cmd_verdict(T / "read3.json", raw3, T / "kin3/kprobe_plan.json",
                        _fake_probe(mod, p3, T / "kin3", T / "kr3b", {**e5, "BMP_04_OB": e5["BMP_04_OB"] + 0.60}), T / "vd.json", root)
        chk(w["kprobe"]["triggered"] and abs(w["D_eV_per_B"] - 0.43) < 1e-5 and {r["lower_site"] for r in w["D_k441"]} == {"B-Li"}
            and w["verdict"]["code"] == "b" and any("앞뒤로" in x or "갈린다" in x for x in w["verdict"]["why"]) and w["allowed_sentences"] == [],
            "[음성] [4,4,1] 만 보면 (a) 여도 [3,3,1] 이 갈렸으면 (b) · 사용자에게 묻는다 (READINGS ①)")
        raw4 = _fixture(T / "D", root, S, mod, D=0.40, P=(0.1, 0.1, 2.3))
        v4 = cmd_read(raw4, T / "read4.json", root)
        chk(v4["before_kprobe"]["code"] == "EOS" and "BMP_00_OB" in v4["before_kprobe"]["why"][0]
            and refuses("EOS 가 먼저", cmd_kprobe_inputs, T / "read4.json", raw4, T / "kin4", root) and not (T / "kin4").exists(),
            "[음성] 이완 모델 하나 (둘째 후보) 라도 |P| > 2 GPa → 판정 · 탐침 없이 EOS 부터")
    ok = n[0] == n[1]
    print(f"selftest {'PASS' if ok else 'FAIL'} ({n[1]}/{n[0]}{f' · 건너뜀 {n[2]}' if n[2] else ''})")
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    sp = ap.add_subparsers(dest="cmd")
    a = sp.add_parser("read"); a.add_argument("--raw", required=True); a.add_argument("--out", required=True)
    a.add_argument("--pseudo_dir"); a.add_argument("--xyz_dir")
    b = sp.add_parser("kprobe_inputs"); b.add_argument("--read", required=True); b.add_argument("--raw", required=True)
    b.add_argument("--out", required=True)
    c = sp.add_parser("verdict"); c.add_argument("--read", required=True); c.add_argument("--raw", required=True)
    c.add_argument("--kplan", required=True); c.add_argument("--kraw", required=True); c.add_argument("--out", required=True)
    x = ap.parse_args(argv)
    root = Path(__file__).resolve().parents[2]
    if x.selftest:
        return selftest()
    if x.cmd == "read":
        show(cmd_read(x.raw, x.out, root, pseudo_dir=x.pseudo_dir, xyz_dir=x.xyz_dir))
    elif x.cmd == "kprobe_inputs":
        p = cmd_kprobe_inputs(x.read, x.raw, x.out, root)
        for nm, j in p["jobs"].items():
            print(f"  {j['dir']:16s} {j['site']:5s} nat {j['nat']} · k {p['settings']['k']} · scf.in {j['scf_in_sha256'][:12]}")
    elif x.cmd == "verdict":
        show(cmd_verdict(x.read, x.raw, x.kplan, x.kraw, x.out, root))
    else:
        ap.print_help()
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
