#!/usr/bin/env python3
"""build_atlas.py — 우주배터리 독립 웹앱 (space/) 의 데이터 묶음 space/data/atlas.json 을 만든다.

무엇을 하나 (2026-11-29 · 우주배터리 트랙 · 1저자 = 사용자)
  · 기획 원문 (kb/projects/space_battery/v3_1_final/) 을 PROVENANCE.json 의 sha256 으로 먼저 대조한다 —
    한 파일이라도 다르면 **만들지 않는다** (원문이 바뀌었는데 화면이 옛 해석을 그리는 일을 막는다).
  · 원문에서 읽는다: 시나리오 A–E (02 §1 표) · 가설 H1–H6 (00 §3 표) · 로드맵 (00 §4) · G0 (03 §1) ·
    실험 Tier 1–4 (03 §2 표) · 계산 게이트 K0–K5 (03 §3 표) · 기획 결정 D01–D10 (06 표) · 주장 V01–V30 (05 CSV).
  · 방열판 면적 (02 §2.2) 을 Stefan–Boltzmann 식으로 **다시 계산해** 기획이 적은 네 숫자와 대조한다 (reproduced).
  · 우주 읽기 목록 (litdb/_curation/space_reading_list.json) 의 상태를 digest 파일 유무로 계산한다.
  · 우리 원문 대조 판정 (목록 항목의 our_check) 을 주장 V 번호 쪽에 붙인다 (claims[].ours) — 기획 판정 (status) 과
    **다른 칸**이다. 판정 어휘 · V 번호 · 항목 claim 목록 · digest 유무가 안 맞으면 만들지 않는다.
  · 가지 (dft · dem · bms · 전기화학 · lit-reader) 의 역할은 허브 문서 §4 표에서, 커밋은 git 에서 (손으로 안 적는다).
  · 시나리오 '자세히 보기' (space/content/scenario_explainers.json) 를 검사해 explain 에 싣는다 — 칸마다 근거 표지
    (기획 · 문헌 · 계산 · 미확인) 가 어휘 안이고, 기획 칸의 quote 가 02 원문에 그대로 있고, 문헌 칸의 slug 에 digest 가 있어야 한다.
  · 볼거리 목록 (space/content/watchlist.json) 을 검사해 watch 에 싣는다 — https · id 중복 · 주제 · 종류 · verified 어휘 ·
    날짜 꼴 · digest 유무. 두 파일 다 자리표시 글 (확인 예정 · TBD · TODO …) 이 있으면 만들지 않는다.

사용
  python3 tools/space/build_atlas.py                 # → space/data/atlas.json
  python3 tools/space/build_atlas.py --check         # 지금 파일이 다시 만든 것과 같은가 (generated 시각은 빼고)
  python3 tools/space/build_atlas.py --selftest      # 양성 + 음성 (바뀐 원문 거부 · 재현 실패 표시 · 없는 절 거부 · 없는 digest ·
                                                    #   우리 판정의 V 번호 · 어휘 · claim 목록 · digest 유무 ·
                                                    #   설명 근거 표지 · 기획 인용 · 문헌 slug · 자리표시 글 · 볼거리 URL · id · 주제)

⛔ 이 도구가 못 하는 것
  · 기획의 주장 · 수치가 맞는지 판정하지 않는다 — 방열판 식 하나만 다시 계산한다 (나머지는 기획 수치 그대로 · 화면도 그렇게 적는다).
    우리 판정 (ours) 은 목록에 사람이 · 에이전트 보고로 적은 것을 옮길 뿐이다 — 판정 문장이 맞는지는 이 도구가 못 본다.
  · 가지 내용은 로컬 git 에 그 가지가 받아져 있을 때만 읽는다. 없으면 ls-remote 로 커밋만 (fetched=false) — 내용을 지어내지 않는다.
  · 표 꼴이 바뀌면 (머리 행 · 굵은 ID 칸) 읽지 못하고 멈춘다 — 조용히 빈 목록을 쓰지 않는다.
  · 우리 계산값 (db/properties) 은 싣지 않는다 — 이 사이트는 기획 · 문헌 · 가지 지도까지만이다.
  · 설명의 '계산' 칸 (궤도 식 횟수 등) 은 숫자를 다시 계산하지 않는다 — 산수는 그 글에 식 · 가정과 함께 적혀 있어야 하고,
    맞는지는 사람이 본다. '문헌' 칸은 digest 가 있다는 것만 보지 그 문장이 digest 와 맞는지는 못 본다.
  · 볼거리 링크가 살아 있는지 · 제목이 맞는지는 못 본다 (망 밖) — verified 칸이 그 사정을 화면에 적는다.
"""
import argparse
import csv
import hashlib
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PACK = REPO / "kb/projects/space_battery/v3_1_final"
HUB = REPO / "kb/projects/space_battery_track_2026_11_29.md"
READING = REPO / "litdb/_curation/space_reading_list.json"
PAPERS = REPO / "litdb/papers"
OUT = REPO / "space/data/atlas.json"
EXPLAIN = REPO / "space/content/scenario_explainers.json"
WATCH = REPO / "space/content/watchlist.json"
BASIS = ("기획", "문헌", "계산", "미확인")              # 설명 칸의 근거 표지 (의견은 opinion 칸에 따로)
WATCH_KINDS = ("video", "talk", "page", "article", "paper", "doc")
WATCH_VERIFIED = ("user", "search", "fetched")
PLACEHOLDER_RE = re.compile(r"(확인 예정|추후 (?:기재|공개|추가)|준비 ?중입니다|\bTBD\b|\bTODO\b|\bFIXME\b|lorem ipsum|\?\?\?)", re.I)
SIGMA = 5.670374419e-8          # W m⁻² K⁻⁴ (CODATA 2018)
BRANCHES = [  # (key, branch) — 역할 문장은 허브 문서 §4 표에서 읽는다
    ("dft", "claude/friendly-meitner-lldvar"),
    ("dem", "claude/stoic-knuth-NObVQ"),
    ("bms", "claude/14-gate-code-review-9qkx05"),
    ("echem", "claude/battery-charge-discharge-webapp-dq4ja3"),
    ("litreader", "lit-reader"),
]


class AtlasError(RuntimeError):
    pass


# 우리 원문 대조 판정 어휘 (litdb-curator 절차 3c 와 같은 넷) · 괄호 단서 하나는 붙여도 된다 — 예 '지지 (조건)'
VERDICT_RE = re.compile(r"^(지지|부분 지지|반박|원문에 없음)(?: \(([^()]+)\))?$")


def _clean(s: str) -> str:
    """마크다운 강조 · 코드 · LaTeX 껍데기를 걷는다 (화면용 평문)."""
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s)
    s = re.sub(r"`([^`]*)`", r"\1", s)
    s = re.sub(r"\$\\text\{([^}]*)\}\$", r"\1", s)
    s = s.replace("$", "")
    s = re.sub(r"\\text\{([^}]*)\}", r"\1", s)
    s = re.sub(r"_\{([^}]*)\}", r"\1", s)
    s = s.replace("\\le", "≤").replace("\\ge", "≥").replace("\\cdot", "·").replace("\\varepsilon", "ε")
    s = s.replace("\\alpha", "α").replace("\\sigma", "σ").replace("\\Delta", "Δ").replace("\\rho", "ρ")
    return re.sub(r"\s+", " ", s).strip()


def verify_pack(pack: Path) -> dict:
    prov = json.loads((pack / "PROVENANCE.json").read_text(encoding="utf-8"))
    bad = []
    for f in prov["files"]:
        p = pack / f["path"]
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != f["sha256"]:
            bad.append(f["path"])
    if bad:
        raise AtlasError(f"기획 원문이 PROVENANCE 와 다르다 — 만들지 않는다: {bad}")
    return {"zip_sha256": prov["sources"]["Space_DC_ASSB_Claude_Project_v3.1_FINAL.zip"]["sha256"],
            "n_files": len(prov["files"]), "approved": prov.get("approved", "")}


def _section(text: str, head_re: str, name: str) -> str:
    m = re.search(head_re, text, re.M)
    if not m:
        raise AtlasError(f"절을 못 찾았다: {name} ({head_re})")
    rest = text[m.end():]
    n = re.search(r"^## ", rest, re.M)
    return rest[: n.start()] if n else rest


def _rows(block: str, id_re: str, ncol: int, name: str) -> list:
    out = []
    for ln in block.splitlines():
        if not ln.startswith("| **"):
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        m = re.match(r"\*\*" + id_re + r"\*\*", cells[0])
        if m and len(cells) >= ncol:
            out.append([m.group(1)] + [_clean(c) for c in cells[1:ncol]])
    if not out:
        raise AtlasError(f"표 행을 못 읽었다: {name}")
    return out


def parse_pack(pack: Path) -> dict:
    k = pack / "knowledge"
    ch = (k / "00_RESEARCH_CHARTER.md").read_text(encoding="utf-8")
    ms = (k / "02_MISSION_SYSTEM_MODEL.md").read_text(encoding="utf-8")
    dg = (k / "03_DOE_AND_COMPUTE_GATES.md").read_text(encoding="utf-8")
    dl = (k / "06_DECISION_LOG.md").read_text(encoding="utf-8")
    scen = [dict(zip(("id", "name", "role", "cold", "verdict"), r))
            for r in _rows(_section(ms, r"^## 1\. ", "02 §1"), r"([A-E])", 5, "시나리오")]
    hyp = [dict(zip(("id", "claim", "metric", "falsify"), r))
           for r in _rows(_section(ch, r"^## 3\. ", "00 §3"), r"(H[1-6])", 4, "가설")]
    road = []
    for ln in _section(ch, r"^## 4\. ", "00 §4").splitlines():
        m = re.match(r"^- \*\*(.+?)\*\*\s*(.*)$", ln)
        if m:
            road.append({"phase": _clean(m.group(1)).rstrip(":"), "text": _clean(m.group(2))})
    if not road:
        raise AtlasError("로드맵 줄을 못 읽었다")
    g0 = []
    for ln in _section(dg, r"^## 1\. ", "03 §1").splitlines():
        m = re.match(r"^\d+\. \*\*(.+?)\*\*\s*(.*)$", ln)
        if m:
            g0.append({"item": _clean(m.group(1)).rstrip(":"), "text": _clean(m.group(2))})
    tiers = [dict(zip(("id", "scale", "control", "gate"), r))
             for r in _rows(_section(dg, r"^## 2\. ", "03 §2"), r"(Tier \d)[^*]*", 4, "실험 Tier")]
    kg = [dict(zip(("id", "target", "check"), r))
          for r in _rows(_section(dg, r"^## 3\. ", "03 §3"), r"(K[0-9–-]+)[^*]*", 3, "계산 게이트")]
    dec = []
    for ln in dl.splitlines():
        m = re.match(r"^\| \*\*RC1-(D\d\d)\*\* \| \*\*([^*]+)\*\* \| (.+?) \| \*\*(\w+)\*\* \|", ln)
        if m:
            dec.append({"id": m.group(1), "agy": m.group(2), "text": _clean(m.group(3)), "state": m.group(4)})
    if not dec:
        raise AtlasError("기획 결정 행을 못 읽었다")
    with (k / "05_CLAIM_REGISTER.csv").open(encoding="utf-8") as fh:
        claims = [{"id": r["claim_id"], "topic": r["topic"], "status": r["verification_status"].strip(),
                   "source": r["actual_source"], "url": r["doi_or_official_url"],
                   "supports": r["what_source_supports"], "revision": r["revision_recommendation"]}
                  for r in csv.DictReader(fh)]
    return {"scenarios": scen, "hypotheses": hyp, "roadmap": road, "g0": g0, "tiers": tiers,
            "compute_gates": kg, "decisions": dec, "claims": claims, "radiator": radiator(ms)}


def radiator(ms: str) -> dict:
    """02 §2.2 — 기획이 적은 조건과 면적을 읽고 같은 식으로 다시 계산한다."""
    sec = _section(ms, r"^### 2\.2 ", "02 §2.2")
    q = re.search(r"Q=(\d+(?:\.\d+)?)\\text\{ kW\}", sec)
    eps = re.search(r"varepsilon=(\d\.\d+)", sec)
    qenv = re.search(r"q_\{\\text\{env\}\}=(\d+)\\text\{ W/m\}\^2", sec)
    t_c = [int(x) for x in re.findall(r"- (\d+)°C \(\$", sec)]          # 모델 1 두 줄 + 모델 2 두 줄
    t_k = [float(x) for x in re.findall(r"- \d+°C \(\$(\d+\.\d+)\\text\{ K\}", sec)]   # K 는 모델 1 줄에만 있다
    areas = [float(x) for x in re.findall(r"\*\*`(\d+\.\d) m²`\*\*", sec)]
    if not (q and eps and qenv) or len(t_c) != 4 or len(t_k) != 2 or t_c[2:] != t_c[:2] or len(areas) != 4:
        raise AtlasError(f"방열판 절을 못 읽었다 (Q {bool(q)} · ε {bool(eps)} · q_env {bool(qenv)} · °C {t_c} · K {t_k} · 면적 {len(areas)})")
    Q, E, QE = float(q.group(1)) * 1e3, float(eps.group(1)), float(qenv.group(1))
    tk = t_k + t_k                             # 모델 2 는 같은 두 온도 (°C 로 대조했다)
    temps = [(c, k) for c, k in zip(t_c, tk)]
    calc = [Q / (E * SIGMA * tk[0] ** 4), Q / (E * SIGMA * tk[1] ** 4),
            Q / (E * SIGMA * tk[2] ** 4 - QE), Q / (E * SIGMA * tk[3] ** 4 - QE)]
    diff = [abs(c - a) for c, a in zip(calc, areas)]
    return {"Q_W": Q, "epsilon": E, "q_env_W_m2": QE, "T_C": [int(t[0]) for t in temps], "T_K": tk,
            "stated_m2": areas, "recalc_m2": [round(c, 2) for c in calc],
            "reproduced": all(d <= 0.06 for d in diff), "max_abs_diff_m2": round(max(diff), 3),
            "sigma": SIGMA, "source": "knowledge/02_MISSION_SYSTEM_MODEL.md §2.2 (기획 1차 모델)"}


def reading(path: Path, papers: Path) -> dict:
    d = json.loads(path.read_text(encoding="utf-8"))
    items, counts = [], {"in": 0, "missing": 0, "feed": 0, "archive": 0, "doc": 0}
    for it in d["items"]:
        slug = it.get("slug")
        st = ("in" if (papers / f"{slug}.md").exists() else "missing") if slug else \
            {"archive": "archive", "doc_url": "doc"}.get(it.get("source"), "feed")
        counts[st] += 1
        oc = it.get("our_check") or {}
        if not isinstance(oc, dict):
            raise AtlasError(f"{it.get('key')}: our_check 는 사전이어야 한다")
        items.append({k: it.get(k) for k in ("key", "kind", "title", "venue", "doi", "url", "topic",
                                              "scenario", "hyp", "claim", "why")}
                     | {"status": st, "ours": {vid: (v or {}).get("verdict") for vid, v in oc.items()},
                        "_our_check": oc})
    return {"items": items, "counts": counts, "topics": d.get("topics", [])}


def attach_ours(claims: list, rd: dict) -> int:
    """목록의 our_check 를 주장 쪽 (claims[].ours) 에 붙인다 — 맞지 않으면 멈춘다 (조용히 버리지 않는다)."""
    by = {c["id"]: c for c in claims}
    for c in claims:
        c["ours"] = []
    n = 0
    for it in rd["items"]:
        oc = it.pop("_our_check", {}) or {}
        for vid, v in oc.items():
            v = v or {}
            if vid not in by:
                raise AtlasError(f"{it['key']}: 우리 판정의 {vid} 는 기획 등록부에 없다")
            if vid not in (it.get("claim") or []):
                raise AtlasError(f"{it['key']}: 우리 판정의 {vid} 가 이 항목의 claim 목록에 없다 ({it.get('claim')})")
            m = VERDICT_RE.match(str(v.get("verdict", "")))
            if not m:
                raise AtlasError(f"{it['key']} {vid}: 판정 어휘가 아니다 — {v.get('verdict')!r} "
                                 "(지지 · 부분 지지 · 반박 · 원문에 없음 + 괄호 단서 하나)")
            if it["status"] != "in":
                raise AtlasError(f"{it['key']} {vid}: digest 가 없는데 우리 판정이 있다 (상태 {it['status']})")
            if not v.get("date") or not v.get("where"):
                raise AtlasError(f"{it['key']} {vid}: 우리 판정에 date · where 가 없다")
            by[vid]["ours"].append({"key": it["key"], "title": it["title"], "verdict": v["verdict"],
                                    "base": m.group(1), "date": v["date"], "where": v["where"],
                                    "caveat": v.get("caveat") or ""})
            n += 1
    return n


def hub_roles(hub: Path) -> dict:
    t = hub.read_text(encoding="utf-8")
    sec = _section(t, r"^## 4\. ", "허브 §4")
    out = {}
    for ln in sec.splitlines():
        m = re.match(r"^\| (dft|dem|bms|전기화학|lit-reader) (.*?)\| (.+) \|$", ln)
        if m:
            key = {"전기화학": "echem", "lit-reader": "litreader"}.get(m.group(1), m.group(1))
            out[key] = {"label": m.group(1), "note": _clean(m.group(2)).strip("() "), "role": _clean(m.group(3))}
    if len(out) < 5:
        raise AtlasError(f"허브 §4 가지 표를 다 못 읽었다 ({sorted(out)})")
    return out


def _git(*args) -> str:
    r = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, timeout=60)
    return r.stdout.strip() if r.returncode == 0 else ""


def branches(roles: dict, use_git=True) -> list:
    out = []
    for key, br in BRANCHES:
        e = {"key": key, "branch": br, **roles.get(key, {}), "sha": None, "fetched": False, "readme_title": None}
        if use_git:
            sha = _git("rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{br}")
            if sha:
                e.update(sha=sha[:12], fetched=True)
                head = _git("show", f"origin/{br}:README.md")
                m = re.search(r"^# (.+)$", head, re.M)
                e["readme_title"] = m.group(1).strip() if m else None
            else:
                ls = _git("ls-remote", "origin", f"refs/heads/{br}")
                e["sha"] = ls.split()[0][:12] if ls else None
        out.append(e)
    return out


def _norm_quote(s: str) -> str:
    """기획 인용 대조용 — 마크다운 강조 · 코드 껍데기만 걷고 띄어쓰기를 하나로 (글자는 안 바꾼다)."""
    return re.sub(r"\s+", " ", s.replace("`", "").replace("*", "")).strip()


def _txt(v, where: str) -> str:
    if not isinstance(v, str) or not v.strip():
        raise AtlasError(f"{where}: 빈 글")
    m = PLACEHOLDER_RE.search(v)
    if m:
        raise AtlasError(f"{where}: 자리표시 글 — {m.group(0)!r}")
    return v.strip()


def _txts(v, where: str) -> list:
    if not isinstance(v, list) or not v:
        raise AtlasError(f"{where}: 빈 목록")
    return [_txt(x, f"{where}[{i}]") for i, x in enumerate(v)]


def explainers(path: Path, pack: Path, papers: Path, scen_ids: list) -> dict:
    """시나리오 '자세히 보기' — 근거 표지 · 기획 인용 · 문헌 digest 를 검사해 화면용으로 옮긴다."""
    d = json.loads(path.read_text(encoding="utf-8"))
    ms = _norm_quote((pack / "knowledge/02_MISSION_SYSTEM_MODEL.md").read_text(encoding="utf-8"))
    counts = {b: 0 for b in BASIS}

    def cell(c, where):
        if not isinstance(c, dict):
            raise AtlasError(f"설명 {where}: 칸이 사전이 아니다")
        b = c.get("basis")
        if b not in BASIS:
            raise AtlasError(f"설명 {where}: 근거 표지가 어휘 밖이다 — {b!r} (허용 {' · '.join(BASIS)})")
        out = {"text": _txt(c.get("text"), f"설명 {where}"), "basis": b}
        q, sl = c.get("quote"), c.get("slug")
        if b == "기획":
            if not isinstance(q, str) or not q.strip() or _norm_quote(q) not in ms:
                raise AtlasError(f"설명 {where}: 기획 인용이 02 원문에 없다 — {q!r}")
            out["quote"] = q
        elif q:
            raise AtlasError(f"설명 {where}: quote 는 기획 칸에만 단다 ({b})")
        if b == "문헌":
            if not isinstance(sl, str) or not (papers / f"{sl}.md").is_file():
                raise AtlasError(f"설명 {where}: 문헌 slug 의 digest 가 없다 — {sl!r}")
            out["slug"] = sl
        elif sl:
            raise AtlasError(f"설명 {where}: slug 는 문헌 칸에만 단다 ({b})")
        counts[b] += 1
        return out

    sc = d.get("scenarios") or {}
    if sorted(sc) != sorted(scen_ids):
        raise AtlasError(f"설명 시나리오가 기획 표와 다르다 — {sorted(sc)} ≠ {sorted(scen_ids)}")
    out = {"updated": d.get("updated"), "scenarios": {}}
    for sid in scen_ids:
        s = sc[sid]
        facts = s.get("facts")
        if not isinstance(facts, list) or not facts:
            raise AtlasError(f"설명 {sid}: facts 가 비었다")
        out["scenarios"][sid] = {"headline": _txt(s.get("headline"), f"설명 {sid}.headline"),
                                 "plain": _txts(s.get("plain"), f"설명 {sid}.plain"),
                                 "facts": [cell(f, f"{sid}.facts[{i}]") for i, f in enumerate(facts)],
                                 "opinion": _txts(s.get("opinion"), f"설명 {sid}.opinion")}
    ca = d.get("compare_ab")
    if not isinstance(ca, dict) or not isinstance(ca.get("rows"), list) or not ca["rows"]:
        raise AtlasError("설명 compare_ab: 행이 없다")
    out["compare_ab"] = {"title": _txt(ca.get("title"), "설명 compare_ab.title"),
                         "lead": _txt(ca.get("lead"), "설명 compare_ab.lead"),
                         "rows": [{"axis": _txt(r.get("axis"), f"설명 compare_ab.rows[{i}].axis"),
                                   "A": cell(r.get("A"), f"compare_ab.rows[{i}].A"),
                                   "B": cell(r.get("B"), f"compare_ab.rows[{i}].B")} for i, r in enumerate(ca["rows"])],
                         "opinion": _txts(ca.get("opinion"), "설명 compare_ab.opinion")}
    out["counts"] = counts
    return out


def watchlist(path: Path, papers: Path) -> dict:
    """볼거리 — 링크 · 분류 · 확인 수준을 검사해 옮긴다 (링크가 살아 있는지는 못 본다)."""
    d = json.loads(path.read_text(encoding="utf-8"))
    topics = d.get("topics") or []
    tkeys = [t.get("key") for t in topics]
    if not topics or len(set(tkeys)) != len(tkeys) or not all(t.get("label") for t in topics):
        raise AtlasError("볼거리 topics: 비었거나 key 중복 · label 없음")
    kinds = d.get("kinds") or {}
    if not kinds or set(kinds) - set(WATCH_KINDS) or not all(kinds.values()):
        raise AtlasError(f"볼거리 kinds: 어휘 밖이거나 이름 없음 — {sorted(kinds)}")
    seen, items = set(), []
    by_ver = {v: 0 for v in WATCH_VERIFIED}
    for i, it in enumerate(d.get("items") or []):
        w = f"볼거리 items[{i}] {it.get('id')!r}"
        iid = it.get("id")
        if not isinstance(iid, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,80}", iid):
            raise AtlasError(f"{w}: id 꼴이 아니다")
        if iid in seen:
            raise AtlasError(f"{w}: id 중복")
        seen.add(iid)
        if it.get("topic") not in tkeys:
            raise AtlasError(f"{w}: 주제가 topics 에 없다 — {it.get('topic')!r}")
        if it.get("kind") not in kinds:
            raise AtlasError(f"{w}: 종류가 kinds 에 없다 — {it.get('kind')!r}")
        url = it.get("url")
        if not isinstance(url, str) or not re.fullmatch(r"https://[A-Za-z0-9.-]+\.[A-Za-z]{2,}(/\S*)?", url):
            raise AtlasError(f"{w}: https 주소가 아니다 — {url!r}")
        if it.get("verified") not in WATCH_VERIFIED:
            raise AtlasError(f"{w}: verified 가 어휘 밖이다 — {it.get('verified')!r} (허용 {' · '.join(WATCH_VERIFIED)})")
        dt = it.get("date")
        if dt is not None and not (isinstance(dt, str) and re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", dt)):
            raise AtlasError(f"{w}: 날짜 꼴이 아니다 — {dt!r}")
        sc = it.get("scenario") or []
        if not isinstance(sc, list) or set(sc) - set("ABCDE"):
            raise AtlasError(f"{w}: scenario 는 A–E 목록이다 — {sc!r}")
        dg = it.get("digest")
        if dg is not None and not (isinstance(dg, str) and (papers / f"{dg}.md").is_file()):
            raise AtlasError(f"{w}: digest 가 없다 — {dg!r}")
        e = {"id": iid, "topic": it["topic"], "kind": it["kind"], "title": _txt(it.get("title"), f"{w} title"),
             "source": _txt(it.get("source"), f"{w} source"), "url": url, "date": dt,
             "lang": it.get("lang") or "en", "why": _txt(it.get("why"), f"{w} why"),
             "look_for": _txts(it.get("look_for"), f"{w} look_for"), "caveat": _txt(it.get("caveat"), f"{w} caveat"),
             "scenario": sc, "verified": it["verified"]}
        for k in ("duration", "title_note", "date_note"):
            if it.get(k):
                e[k] = _txt(it[k], f"{w} {k}")
        if dg:
            e["digest"] = dg
        by_ver[it["verified"]] += 1
        items.append(e)
    if not items:
        raise AtlasError("볼거리 items: 비었다")
    gaps = [_txt(g, f"볼거리 gaps[{i}]") for i, g in enumerate(d.get("gaps") or [])]
    return {"updated": d.get("updated"), "topics": topics, "kinds": kinds, "items": items, "gaps": gaps,
            "counts": {"items": len(items), "by_verified": by_ver}}


def build(pack=PACK, hub=HUB, reading_path=READING, papers=PAPERS, use_git=True, today=None,
          explain_path=EXPLAIN, watch_path=WATCH) -> dict:
    prov = verify_pack(pack)
    data = parse_pack(pack)
    data["reading"] = reading(reading_path, papers)
    n_ours = attach_ours(data["claims"], data["reading"])
    data["branches"] = branches(hub_roles(hub), use_git=use_git)
    data["explain"] = explainers(explain_path, pack, papers, [x["id"] for x in data["scenarios"]])
    data["watch"] = watchlist(watch_path, papers)
    data["meta"] = {"generated": today or date.today().isoformat(), "tool": "tools/space/build_atlas.py",
                    "repo_head": (_git("rev-parse", "--short=12", "HEAD") or None) if use_git else None,
                    "pack": prov, "counts": {"scenarios": len(data["scenarios"]), "hypotheses": len(data["hypotheses"]),
                                             "claims": len(data["claims"]), "reading": len(data["reading"]["items"]),
                                             "ours": n_ours,
                                             "compute_gates": len(data["compute_gates"]), "decisions": len(data["decisions"]),
                                             "explain_cells": sum(data["explain"]["counts"].values()),
                                             "watch": data["watch"]["counts"]["items"]}}
    return data


def dump(d: dict) -> str:
    return json.dumps(d, ensure_ascii=False, indent=1, allow_nan=False) + "\n"


def _strip_volatile(d: dict) -> dict:
    d = json.loads(json.dumps(d))
    d["meta"].pop("generated", None)
    d["meta"].pop("repo_head", None)
    for b in d.get("branches", []):
        b.pop("sha", None)
        b.pop("fetched", None)
        b.pop("readme_title", None)
    return d


def doc_full(path: Path) -> list:
    return json.loads(path.read_text(encoding="utf-8"))["items"]


def selftest() -> int:
    ok = fail = 0

    def check(name, cond):
        nonlocal ok, fail
        if cond:
            ok += 1
        else:
            fail += 1
            print("  ✗", name)

    d = build(use_git=False, today="2026-11-29")
    check("시나리오 A–E 다섯", [s["id"] for s in d["scenarios"]] == list("ABCDE"))
    check("가설 H1–H6 여섯", [h["id"] for h in d["hypotheses"]] == [f"H{i}" for i in range(1, 7)])
    check("주장 30 · V01..V30", [c["id"] for c in d["claims"]] == [f"V{i:02d}" for i in range(1, 31)])
    check("기획 결정 10", len(d["decisions"]) == 10 and all(x["state"] == "APPROVED" for x in d["decisions"]))
    check("계산 게이트 K 행 5", len(d["compute_gates"]) == 5 and d["compute_gates"][0]["id"] == "K0")
    check("실험 Tier 넷", [t["id"] for t in d["tiers"]] == [f"Tier {i}" for i in range(1, 5)])
    check("로드맵 넷 이상", len(d["roadmap"]) >= 4 and d["roadmap"][0]["phase"].startswith("Phase 0"))
    check("G0 넷", len(d["g0"]) == 4)
    r = d["radiator"]
    check("방열판 재현 (기획 넷 = 다시 계산)", r["reproduced"] and r["stated_m2"] == [132.7, 79.5, 194.6, 98.3])
    check("가지 다섯 · 역할 문장", len(d["branches"]) == 5 and all(b.get("role") for b in d["branches"]))
    check("읽기 목록 39 · 합 일치", len(d["reading"]["items"]) == 39 and sum(d["reading"]["counts"].values()) == 39)
    check("NaN 없이 직렬화", bool(dump(d)))
    ours = {c["id"]: [o["base"] for o in c["ours"]] for c in d["claims"] if c["ours"]}
    check("우리 판정이 주장 쪽에 붙는다 (개수 = meta)", sum(map(len, ours.values())) == d["meta"]["counts"]["ours"] >= 1)
    check("우리 판정은 기획 status 를 바꾸지 않는다", all(c["status"] for c in d["claims"]) and
          all("_our_check" not in it for it in d["reading"]["items"]))
    with tempfile.TemporaryDirectory() as td:
        tp = Path(td) / "pack"
        shutil.copytree(PACK, tp)
        ms = tp / "knowledge/02_MISSION_SYSTEM_MODEL.md"
        # 음성 ① 원문을 한 글자 바꾸면 거부
        ms.write_text(ms.read_text(encoding="utf-8").replace("132.7 m²", "132.8 m²"), encoding="utf-8")
        try:
            verify_pack(tp)
            check("바뀐 원문을 거부한다", False)
        except AtlasError:
            check("바뀐 원문을 거부한다", True)
        # 음성 ② 같은 바뀐 원문을 해시 검사 없이 읽으면 재현 실패로 표시 (조용히 통과하지 않는다)
        check("면적이 다르면 reproduced=false", parse_pack(tp)["radiator"]["reproduced"] is False)
        # 음성 ③ 절 머리가 없으면 멈춘다 (빈 목록을 쓰지 않는다)
        ch = tp / "knowledge/00_RESEARCH_CHARTER.md"
        ch.write_text(ch.read_text(encoding="utf-8").replace("## 3. ", "## 3x. "), encoding="utf-8")
        try:
            parse_pack(tp)
            check("가설 절이 없으면 멈춘다", False)
        except AtlasError as e:   # 표 행 검사가 대신 막아도 통과하면 안 된다 — 절 검사 문구를 본다
            check("가설 절이 없으면 멈춘다 (절 검사)", "절을 못 찾았다" in str(e))
        # 음성 ④ slug 가 없는 digest 를 가리키면 missing
        rl = Path(td) / "rl.json"
        doc = json.loads(READING.read_text(encoding="utf-8"))
        doc["items"] = [dict(doc["items"][0], slug="no_such_digest_2026")]
        rl.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
        check("없는 digest 는 missing", reading(rl, PAPERS)["counts"]["missing"] == 1)
        # 음성 ⑥–⑨ 우리 판정이 어긋나면 멈춘다 (조용히 버리지 않는다)
        base = next(it for it in doc_full(READING) if it.get("slug") and it.get("claim"))
        vid0 = base["claim"][0]
        good = {vid0: {"verdict": "지지", "date": "2026-11-29", "where": "x"}}
        cases = [("등록부에 없는 V 번호", {"V99": good[vid0]}, base.get("slug"), "등록부에 없다"),
                 ("항목 claim 목록 밖", {("V30" if vid0 != "V30" else "V29"): good[vid0]}, base.get("slug"), "claim 목록에 없다"),
                 ("판정 어휘 밖", {vid0: dict(good[vid0], verdict="대체로 맞음")}, base.get("slug"), "판정 어휘가 아니다"),
                 ("digest 없는데 판정", good, "no_such_digest_2026", "digest 가 없는데"),
                 ("date · where 없음", {vid0: {"verdict": "지지"}}, base.get("slug"), "date · where 가 없다")]
        for name, oc, slug, msg in cases:
            doc2 = json.loads(READING.read_text(encoding="utf-8"))
            doc2["items"] = [dict(base, slug=slug, our_check=oc)]
            rl.write_text(json.dumps(doc2, ensure_ascii=False), encoding="utf-8")
            try:
                attach_ours(parse_pack(PACK)["claims"], reading(rl, PAPERS))
                check(f"우리 판정 음성 — {name}", False)
            except AtlasError as e:
                check(f"우리 판정 음성 — {name}", msg in str(e))
            except Exception as e:  # 다른 예외로 죽어도 '잡았다' 가 아니다 — 검사 문구로만 통과
                check(f"우리 판정 음성 — {name} (다른 예외 {type(e).__name__})", False)
        # 설명 · 볼거리 — 양성
        ex = d["explain"]
        check("설명 A–E · 비교 행 ≥ 5 · 칸마다 표지", sorted(ex["scenarios"]) == list("ABCDE") and len(ex["compare_ab"]["rows"]) >= 5
              and sum(ex["counts"].values()) == d["meta"]["counts"]["explain_cells"] > 0)
        check("설명 기획 칸은 quote · 문헌 칸은 slug 를 단다",
              all(("quote" in f) == (f["basis"] == "기획") and ("slug" in f) == (f["basis"] == "문헌")
                  for s_ in ex["scenarios"].values() for f in s_["facts"]))
        wl = d["watch"]
        check("볼거리 ≥ 20 · id 유일 · 확인 수준 합 일치", wl["counts"]["items"] >= 20 and
              len({x["id"] for x in wl["items"]}) == wl["counts"]["items"] == sum(wl["counts"]["by_verified"].values()))
        # 설명 · 볼거리 — 음성 (어긋나면 멈춘다 · 문구로 판정)
        exd = json.loads(EXPLAIN.read_text(encoding="utf-8"))
        def ex_case(name, mut, msg):
            doc3 = json.loads(json.dumps(exd))
            mut(doc3)
            pth = Path(td) / "ex.json"
            pth.write_text(json.dumps(doc3, ensure_ascii=False), encoding="utf-8")
            try:
                explainers(pth, PACK, PAPERS, list("ABCDE"))
                check(f"설명 음성 — {name}", False)
            except AtlasError as e:
                check(f"설명 음성 — {name}", msg in str(e))
        fa = lambda doc3, sid="A": doc3["scenarios"][sid]["facts"]
        ex_case("표지 어휘 밖", lambda x: fa(x)[0].update(basis="추정"), "근거 표지가 어휘 밖")
        ex_case("기획 인용이 원문에 없다", lambda x: fa(x)[0].update(quote=fa(x)[0]["quote"] + "!"), "02 원문에 없다")
        ex_case("기획 칸에 quote 없음", lambda x: fa(x)[0].pop("quote"), "02 원문에 없다")
        ex_case("문헌 slug digest 없음", lambda x: next(f for f in fa(x) if f["basis"] == "문헌").update(slug="no_such_digest_2026"), "digest 가 없다")
        ex_case("계산 칸에 slug", lambda x: next(f for f in fa(x) if f["basis"] == "계산").update(slug="miyazawa2025_iss_assb_demo"), "slug 는 문헌 칸에만")
        ex_case("자리표시 글", lambda x: x["scenarios"]["B"]["opinion"].append("응답 시간은 확인 예정"), "자리표시 글")
        ex_case("시나리오 하나 빠짐", lambda x: x["scenarios"].pop("E"), "기획 표와 다르다")
        ex_case("비교 칸 표지 어휘 밖", lambda x: x["compare_ab"]["rows"][0]["A"].update(basis="의견"), "근거 표지가 어휘 밖")
        wld = json.loads(WATCH.read_text(encoding="utf-8"))
        def wl_case(name, mut, msg):
            doc4 = json.loads(json.dumps(wld))
            mut(doc4)
            pth = Path(td) / "wl.json"
            pth.write_text(json.dumps(doc4, ensure_ascii=False), encoding="utf-8")
            try:
                watchlist(pth, PAPERS)
                check(f"볼거리 음성 — {name}", False)
            except AtlasError as e:
                check(f"볼거리 음성 — {name}", msg in str(e))
        wl_case("http 주소", lambda x: x["items"][0].update(url=x["items"][0]["url"].replace("https://", "http://")), "https 주소가 아니다")
        wl_case("javascript 주소", lambda x: x["items"][0].update(url="javascript:alert(1)"), "https 주소가 아니다")
        wl_case("id 중복", lambda x: x["items"].append(dict(x["items"][0])), "id 중복")
        wl_case("주제 밖", lambda x: x["items"][1].update(topic="nowhere"), "주제가 topics 에 없다")
        wl_case("verified 밖", lambda x: x["items"][1].update(verified="maybe"), "verified 가 어휘 밖")
        wl_case("날짜 꼴", lambda x: x["items"][1].update(date="Nov 2026"), "날짜 꼴이 아니다")
        wl_case("자리표시 글", lambda x: x["items"][2].update(why="TBD"), "자리표시 글")
        wl_case("없는 digest", lambda x: x["items"][2].update(digest="no_such_digest_2026"), "digest 가 없다")
        # 음성 ⑤ 허브 §4 행이 모자라면 멈춘다
        hb = Path(td) / "hub.md"
        hb.write_text(HUB.read_text(encoding="utf-8").replace("| bms (", "| bmsX ("), encoding="utf-8")
        try:
            hub_roles(hb)
            check("허브 가지 표가 모자라면 멈춘다", False)
        except AtlasError:
            check("허브 가지 표가 모자라면 멈춘다", True)
    print(f"selftest {ok}/{ok + fail}")
    return 0 if fail == 0 else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--no-git", action="store_true", help="가지 커밋을 git 에 묻지 않는다")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    try:
        d = build(use_git=not a.no_git)
    except AtlasError as e:
        print("⛔", e)
        sys.exit(2)
    out = Path(a.out)
    if a.check:
        cur = json.loads(out.read_text(encoding="utf-8")) if out.exists() else None
        same = cur is not None and _strip_volatile(cur) == _strip_volatile(d)
        print("✅ atlas 최신" if same else "⚠ atlas 가 원문 · 목록과 다르다 — 다시 만든다: python3 tools/space/build_atlas.py")
        sys.exit(0 if same else 1)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(dump(d), encoding="utf-8")
    m = d["meta"]["counts"]
    print(f"→ {out.relative_to(REPO)} · 시나리오 {m['scenarios']} · 가설 {m['hypotheses']} · 주장 {m['claims']} · "
          f"읽기 목록 {m['reading']} · 방열판 재현 {d['radiator']['reproduced']} · "
          f"가지 받아짐 {sum(b['fetched'] for b in d['branches'])}/{len(d['branches'])} · "
          f"설명 칸 {m['explain_cells']} · 볼거리 {m['watch']}")


if __name__ == "__main__":
    main()
