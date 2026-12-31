#!/usr/bin/env python3
"""zn_again.py — I₃⁻ 가 붙은 사슬 2 · 3 네 종 (카드 개정 7) 과 사슬 4 두 종 (개정 9 가 잇는다) 의 **둘째 훑기** 와 그 세트. 표준 라이브러리와 zn_search.py 가 쓰는 것만 쓴다.

  python3 tools/zn/zn_again.py seeds  --frag <맨 토막을 이완한 작업 폴더…>                                 어떤 구조에서 출발하는지만 본다
  python3 tools/zn/zn_again.py search --xtb /절대/xtb --old <첫 훑기의 --out 폴더> --frag <작업 폴더…> --out D [--species …] [--jobs 4]
  python3 tools/zn/zn_again.py build  <새 세트 폴더> --search D                                          봉인한 세트 (zn_funnel.py 의 꼴 그대로)
  python3 tools/zn/zn_again.py check  <세트> [--approved]                                              봉인 · 규칙 대조 (--approved: 카드 · 개정 1 · 개정 7 의 비준까지)
  python3 tools/zn/zn_again.py run    <세트> --work … --orca … --species …    |   status <세트> --work …   |   read <세트> --work … [--json F]      차례 · 화면 · 판독 = zn_funnel.py
  python3 tools/zn/zn_again.py --selftest                                                             xtb · ORCA 없이 도는 검사 (음성 포함)
  사슬 4: seeds · search 에 --species i3_paa4rrr_m i3_paa4rrr_h 를 주고, 세트 이름은 zn_step2h_<날짜> 로 한다. 종과 볼 결정은 세트의 이름으로 정해진다.

왜 다시 하나: 첫 훑기 (zn_search.py) 는 시작 구조를 xTB 점수로 추려 묶음마다 24 개만 DFT 로 넘겼다. 그 점수 (물의 몫 = GFN2 의 CPCM-X) 는 Zn 종과 산에서만 확인했는데,
  I₃⁻ 가 붙은 사슬 2 · 3 의 네 종에서는 DFT 단일점의 차례와 맞지 않았다 (상관 −0.24 – −0.07 · 종마다 48 짝). 맨 토막의 가장 낮은 꼴 (–COOH 가 옆 –COO⁻ 에 수소 결합한 것) 에서 출발한 시작도 거의 없었다.
  그래서 둘을 바꾼다 (근거와 숫자 = kb/projects/zn_step2f_iodide_starts_2026_12_29.md).
  ① 점수 — 물의 몫을 GFN2 의 ALPB 물로 낸다 (이완은 그대로 COSMO 물 — ALPB 로 이완하면 I₃⁻ 가 달라붙는다). 첫 훑기에서 이완해 둔 것도 이 점수로 다시 매긴다.
  ② 시작 — 묶음마다 난수 시작 K 개에 '씨앗 시작' K 개를 더한다 (카드의 두 배 규칙과 같은 수). 씨앗 = 같은 상태 · 같은 길이의 맨 토막을 DFT 로 이완한 구조 가운데
     가장 낮은 것에서 0.15 eV 안의 서로 다른 것, 낮은 것부터 많아야 여섯. 요오드는 첫 훑기와 똑같이 난수 방향에서 막 닿게 놓는다.
  사슬 4 의 두 종도 처음부터 이렇게 한다 (사슬 2 · 3 과 같은 수). 세트는 저장소의 가장 새 사슬 길이 판독이 '사슬 4 를 더한다' 일 때만 짓고, 개정 7 · 9 · 10 이 다 비준돼 있어야 돈다.
  그 뒤 (겹침 지우기 · 묶음마다 24 개 · DFT 단일점 · 두 고르기로 이완 · 진동) 는 첫 훑기와 같고 zn_funnel.py 가 한다. 값은 첫 세트와 이 세트를 합쳐 가장 낮은 G 다 (zn_chain.py read 가 합친다).

⛔ 이 도구가 못 하는 것
  · 전역 최저를 찾지 않는다. 씨앗은 맨 토막의 찾기가 놓친 꼴을 모른다.
  · xTB 의 에너지를 SEARCH.json 에 적지 않는다 (순위만 남는다) · 결과를 판정하지 않는다.
  · Zn 이 붙은 종 · 사슬 1 · 6 단계의 종은 다루지 않는다 (아래 SPECIES 넷과 FOUR 둘만). 사슬 5 도 다루지 않는다 — 3 → 4 도 문턱을 넘으면 먼저 여쭙는다.
"""
import argparse
import contextlib
import glob
import hashlib
import io
import json
import multiprocessing
import os
import random
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zn_funnel as F  # noqa: E402
import zn_search as S  # noqa: E402
from zn_starts import oh_count, xyz_text  # noqa: E402

SPECIES = ("i3_paa2r_m", "i3_paa2r_h", "i3_paa3rr_m", "i3_paa3rr_h")
SET, AMEND = "zn_step2f_2026_12_29", "D-2026-12-29-zn-binder-cluster-amend7"
FOUR, FOUR_SET = ("i3_paa4rrr_m", "i3_paa4rrr_h"), re.compile(r"zn_step2h_\d{4}_\d\d_\d\d")      # 사슬 4 의 두 종 · 그 세트의 이름
FOUR_NEED = (AMEND, "D-2026-12-30-zn-binder-cluster-amend9", "D-2026-12-31-zn-binder-cluster-amend10")      # 시작과 점수 · 사슬 4 를 잇는다 · 읽는 규칙
SAID = "사슬 4 를 더한다"                                                 # zn_chain.py 의 말 — 이것이 아니면 사슬 4 의 세트를 짓지 않는다
SCORE = [(1, ["--gxtb"]), (1, ["--gfn", "2", "--alpb", "water"]), (-1, ["--gfn", "2"])]      # 부호 · 단일점 — 물의 몫만 zn_search.py 와 다르다
WINDOW, MOST = 0.15, 6                                                   # 씨앗: 맨 토막의 최저에서 이 안 (eV) · 많아야 이만큼
LIMIT = 12                                                               # 점수의 확인 (문서 3 절의 6): DFT 단일점의 최저가 두 묶음 다 점수로 이 등수 안이면 점수가 제 일을 한 것
EV = 27.211386245988
MEAN = "xTB 순위 — g-xTB 기체 + GFN2-xTB 의 ALPB 물 (GFN2-xTB · COSMO 물로 이완한 구조에서)"


Refuse = F.Refuse


# ── 씨앗 ────────────────────────────────────────────────────────────────────
def bare(name):
    """'i3_paa3rr_m' → 맨 토막의 이름 'paa3rr_m'."""
    if not name.startswith("i3_") or S.parse_name(name)["kind"] != "I3L":
        raise Refuse(f"{name}: I₃⁻ 가 붙은 종만 한다")
    return name[3:]


def relaxed_of(frag, works):
    """맨 토막의 이완 잡 → [(E Eh, 이름표, 원자)] 낮은 것부터. 끝까지 간 이완만 쓴다."""
    out = []
    for w in works:
        for d in sorted(glob.glob(os.path.join(w, f"{frag}__*_opt"))):
            tag = os.path.basename(d)[len(frag) + 2:-4]
            o = os.path.join(d, os.path.basename(d) + ".out")
            if not os.path.exists(o):
                raise Refuse(f"{os.path.basename(d)}: 출력이 없다")
            p = F.parse_any(open(o, encoding="utf-8", errors="replace").read())
            if p["normal"] and p["converged"] and p["E"] is not None and p["geom"]:
                out.append((p["E"], tag, [(e, tuple(float(v) for v in q)) for e, q in p["geom"]]))
    return sorted(out, key=lambda x: (x[0], x[1]))


def conformers(frag, works):
    """씨앗으로 쓸 구조 — 최저에서 WINDOW 안의 서로 다른 것, 많아야 MOST."""
    got = relaxed_of(frag, works)
    if not got:
        raise Refuse(f"{frag}: 이완이 끝난 구조가 하나도 없다")
    n = S.n_atoms(S.parse_name(frag))
    out = []
    for e, tag, a in got:
        if len(a) != n:
            raise Refuse(f"{frag} {tag}: 원자 {len(a)} (있어야 할 {n})")
        if (e - got[0][0]) * EV <= WINDOW and not any(S.same((e, a), (o[0], o[2])) for o in out):
            out.append((e, tag, a))
    return out[:MOST]


# ── 시작 하나 ───────────────────────────────────────────────────────────────
def seed_of(name, batch, k):
    return S.seed_of(name + "|씨앗", batch, k)


def start(name, confs, batch, k):
    """씨앗 시작 — k 번째는 씨앗을 차례로 돌려 가며 쓰고, 요오드는 난수로 놓는다."""
    e, tag, a = confs[k % len(confs)]
    return tag, S.put_i3([(x, list(p)) for x, p in a], random.Random(seed_of(name, batch, k)))


def score(xtb, atoms, chrg):
    r = [S.call(xtb, atoms, chrg, a) for _, a in SCORE]
    return None if None in r else sum(g * x[0] for (g, _), x in zip(SCORE, r))


def _one(job):
    """job = (xtb, 전하, 묶음, 번호, 앞 훑기의 줄 | None, 씨앗 이름표 | None, 시작 구조 | None)."""
    xtb, q, b, k, old, tag, a = job
    if old is not None:                                                   # 이완은 그대로 두고 점수만 새로
        out = dict(old, s=None, seed=None)
        if not out["state"].startswith("✗"):
            out["s"] = score(xtb, out["atoms"], q)
            if out["s"] is None:
                out["state"] = "✗ 점수를 못 냄"
        return out
    out = {"batch": b, "k": k, "e": None, "s": None, "atoms": None, "ver": "", "seed": tag}
    r = S.relax(xtb, a, q)
    st = S.state_of("I3L", a, r[0] if r else None)
    if r:
        out.update(e=r[1], atoms=r[0], ver=r[2])
    if not st.startswith("✗"):
        out["s"] = score(xtb, r[0], q)
        st = "✗ 점수를 못 냄" if out["s"] is None else st
    return dict(out, state=st)


def old_rows(f, name, xtb):
    """첫 훑기의 기록 → 줄. 다른 설정 · 다른 xtb · 모자란 기록이면 거부한다."""
    if not os.path.exists(f):
        raise Refuse(f"첫 훑기의 기록이 없다: {f}")
    L = open(f, encoding="utf-8").read().split("\n")[:-1]
    cfg = json.loads(L[0])
    want = {"종": name, "이완": S.RELAX, "점수": [list(x) for x in S.SCORE], "xtb": hashlib.sha256(open(xtb, "rb").read()).hexdigest()}
    if cfg != json.loads(json.dumps(want)):
        raise Refuse(f"{f}: 첫 훑기의 설정이 다르다 (종 · 이완 · 점수 · xtb)")
    K = F.RULE["starts"]["I3L"]
    rows = {}
    for r in map(json.loads, L[1:]):
        rows[r["batch"], r["k"]] = dict(r, atoms=[(e, p) for e, p in r["atoms"]] if r["atoms"] else None)
    if set(rows) != {(b, k) for b in "AB" for k in range(K)}:
        raise Refuse(f"{f}: 묶음마다 {K} 개가 다 있어야 한다 (지금 {len(rows)})")
    return [rows[k] for k in sorted(rows)]


def rows_of(xtb, f, name, old, confs, pool):
    """새 기록 f — 끊겼다 다시 부르면 남은 것만 한다. 씨앗이나 설정이 바뀌면 거부한다."""
    K, q = F.RULE["starts"]["I3L"], S.parse_name(name)["q"]
    cfg = json.loads(json.dumps({"종": name, "이완": S.RELAX, "점수": SCORE, "xtb": hashlib.sha256(open(xtb, "rb").read()).hexdigest(),
                                 "씨앗": [[t, hashlib.sha256(xyz_text(a, t).encode()).hexdigest()] for _, t, a in confs]}))
    L, have = [], {}
    if os.path.exists(f):
        L = open(f, encoding="utf-8").read().split("\n")[:-1]
        if not L or json.loads(L[0]) != cfg:
            raise Refuse(f"{f}: 다른 설정으로 만든 기록이다 — 새 폴더에서 한다")
        have = {(r["batch"], r["k"]): dict(r, atoms=[(e, p) for e, p in r["atoms"]] if r["atoms"] else None) for r in map(json.loads, L[1:]) if r["state"] not in S.AGAIN}
    todo = [(xtb, q, r["batch"], r["k"], r, None, None) for r in old if (r["batch"], r["k"]) not in have]
    for i in range(K):                                                    # 두 묶음을 번갈아 — 끊겨도 고르게 남는다
        for b in "AB":
            if (b, K + i) not in have:
                t, a = start(name, confs, b, i)
                todo.append((xtb, q, b, K + i, None, t, a))
    with open(f, "r+" if L else "w", encoding="utf-8") as g:
        if L:
            g.truncate(len(("\n".join(L) + "\n").encode())); g.seek(0, 2)
        else:
            g.write(json.dumps(cfg, ensure_ascii=False) + "\n")
        for r in pool.imap_unordered(_one, todo, chunksize=1):
            g.write(json.dumps(r, ensure_ascii=False) + "\n"); g.flush()
            have[r["batch"], r["k"]] = r
    return [have[k] for k in sorted(have)]


def write(out, name, rows, picks, confs):
    """SEARCH.json 과 고른 구조 — 꼴은 zn_search.py 의 것과 같다 (zn_funnel.py build 가 읽는다). 에너지는 적지 않는다."""
    sp, K = S.parse_name(name), F.RULE["starts"]["I3L"]
    d = os.path.join(out, name); os.makedirs(d, exist_ok=True)
    for x in glob.glob(os.path.join(d, "*.xyz")):
        os.remove(x)
    files, best = {}, confs[0][0]
    for p in picks:
        if not p["same_as"]:
            fn = f"{name}_{p['state']}_{p['tag']}.xyz"
            txt = xyz_text(p["atoms"], f"{name} start, {p['state']}, batch {p['batch']} rank {p['rank']}, relaxed with GFN2-xTB COSMO water, ranked by g-xTB + GFN2-xTB ALPB water (rank only)")
            open(os.path.join(d, fn), "w", encoding="ascii").write(txt)
            files[p["tag"], p["state"]] = {"file": fn, "sha256": hashlib.sha256(txt.encode()).hexdigest()}
    rows = sorted(rows, key=lambda r: (r["batch"], r["k"]))
    doc = {"종": name, "전하": sp["q"], "스핀_다중도": 1, "원자수": S.n_atoms(sp), "K_묶음마다": 2 * K, "묶음마다_쓴_수": F.RULE["pass"], "주_꼴": S.MAIN["I3L"], "순위의_뜻": MEAN,
           "씨앗_구조": [{"이름표": t, "최저에서_eV": round((e - best) * EV, 3)} for e, t, _ in confs],
           "시작": [{"묶음": r["batch"], "번호": r["k"], **({"씨앗_구조": r["seed"], "씨앗": seed_of(name, r["batch"], r["k"] - K)} if r["k"] >= K else {"씨앗": S.seed_of(name, r["batch"], r["k"])}),
                    "이완_뒤": r["state"], **({"겹침": True} if r.get("겹침") else {})} for r in rows],
           "고른_것": [{"이름표": p["tag"], "꼴": p["state"], "묶음_순위": p["rank"], "번호": p["k"], "같은_구조": p["same_as"], **files.get((p["tag"], p["state"]), {})} for p in picks],
           "_설명": f"시작 구조의 출처 — 결과가 아니다. 번호 0 – {K - 1} = 첫 훑기의 난수 시작 (이완은 그대로 · 점수만 새로), {K} – {2 * K - 1} = 맨 토막의 이완한 구조에 I₃⁻ 를 놓은 시작. xTB 의 에너지는 적지 않는다.",
           "_도구": "tools/zn/zn_again.py", "xtb": next((r["ver"] for r in rows if r.get("ver")), "")}
    open(os.path.join(d, "SEARCH.json"), "w", encoding="utf-8").write(json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
    return doc


def search(xtb, old, works, out, names, jobs):
    bad = []
    with multiprocessing.get_context("fork").Pool(jobs) as pool:
        for n in names:
            confs = conformers(bare(n), works)
            os.makedirs(os.path.join(out, n), exist_ok=True)
            rows = rows_of(xtb, os.path.join(out, n, "ROWS.jsonl"), n, old_rows(os.path.join(old, n, "ROWS.jsonl"), n, xtb), confs, pool)
            picks = S.choose(rows, F.RULE["pass"])
            write(out, n, rows, picks, confs)
            K, main_ = F.RULE["starts"]["I3L"], [p for p in picks if p["state"] == S.MAIN["I3L"]]
            print(f"  {n:14s} 씨앗 {len(confs)} · 고른 것 " + " · ".join(f"{b} {sum(p['batch'] == b for p in main_)} (씨앗에서 {sum(p['batch'] == b and p['k'] >= K for p in main_)})" for b in "AB"), flush=True)
            bad += [n] * any(sum(p["batch"] == b for p in main_) < 1 for b in "AB")
    return bad


# ── 세트 (짓기 · 대조 · 비준) ─────────────────────────────────────────────────
def rule():
    """개정 7 의 machine 에 적힌 것과 글자 그대로 같아야 하는 이 도구의 규칙."""
    return json.loads(json.dumps({"set": f"db/inputs/{SET}", "species": list(SPECIES), "score": SCORE, "seed_window_eV": WINDOW, "seed_max": MOST, "starts_per_batch": {"첫 훑기": F.RULE["starts"]["I3L"], "씨앗": F.RULE["starts"]["I3L"]}}))


def names(root):
    """세트의 이름 → 있어야 할 종. 모르는 이름이면 거부한다."""
    n = os.path.basename(os.path.abspath(root))
    if n != SET and not FOUR_SET.fullmatch(n):
        raise Refuse(f"세트 이름은 {SET} 나 zn_step2h_<날짜> 다 — {n} 은 이 도구의 세트가 아니다")
    return SPECIES if n == SET else FOUR


def ours(sps, want=SPECIES):
    """세트의 종이 있어야 할 그 종이고 다 두 고르기 · 두 배인가 (봉인 · 구조는 zn_funnel.py 가 본다)."""
    if sorted(s["name"] for s in sps) != sorted(want) or any(s["mode"] != "both" or s["K"] != 2 * F.RULE["starts"]["I3L"] for s in sps):
        raise Refuse(f"이 도구의 세트가 아니다 (종 {len(want)} · 두 고르기 · 시작 두 배)")


def build(root, d):
    mine = names(root)
    for n in mine:
        f = os.path.join(d, n, "SEARCH.json"); doc = F.load(f) if os.path.exists(f) else {}
        if doc.get("_도구") != "tools/zn/zn_again.py" or doc.get("순위의_뜻") != MEAN:
            raise Refuse(f"{n}: 이 도구의 훑기 결과가 없다")
    if set(os.listdir(d)) - set(mine):
        raise Refuse(f"훑기 폴더에 다른 것이 있다: {sorted(set(os.listdir(d)) - set(mine))[:3]}")
    sps, h = F.build(root, [d], both=mine); ours(sps, mine)
    return sps, h


def allowed(need=(AMEND,)):
    """need 의 결정이 다 비준돼 있고 개정 7 의 규칙이 이 도구의 것인가 — 아니면 거부 (카드와 개정 1 은 zn_funnel.py 가 본다)."""
    led = F.load(F.Z.LEDGER)["decisions"]
    for i in need:
        e = [x for x in led if x.get("id") == i]
        if len(e) != 1 or e[0].get("decision_state") != "active" or (e[0].get("ratification") or {}).get("state") != "ratified":
            raise Refuse(f"결정 원장의 {i} 이 아직 비준되지 않았다")
        if i == AMEND and e[0].get("machine") != rule():
            raise Refuse("비준한 개정 7 의 규칙이 도구의 규칙과 다르다")
    return " · ".join(need)


def rules():
    """개정 10 의 규칙 (zn_rules.py) — 고친 사본에서는 이 파일 옆에, 저장소에서는 lines/am10 에 있다. 그 파일 하나만 불러온다 (그 폴더의 다른 도구가 끼어들지 않게)."""
    import importlib.util
    for p in (os.path.join(HERE, "zn_rules.py"), os.path.join(HERE, "lines", "am10", "zn_rules.py")):
        if os.path.exists(p):
            s = importlib.util.spec_from_file_location("zn_rules", p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
    raise Refuse("개정 10 의 규칙 (zn_rules.py) 이 없다")


def verdict():
    """저장소에서 지금 받을 수 있는 가장 새 사슬 길이의 확정 기록 — '사슬 4 를 더한다' 가 아니면 거부. 3 → 4 까지 읽었으면 사슬 4 의 세트는 더 필요 없다."""
    Q, repo = rules(), F.Z.REPO; p, skip = Q.newest("zn_step2_chain_reading_", repo) if os.path.isdir(os.path.join(repo, "db/properties")) else (None, [])
    if not p:
        raise Refuse("지금 받을 수 있는 사슬 길이의 판독이 없다" + (f" ({' · '.join(skip)})" if skip else ""))
    try:
        d = Q.accept(os.path.join(repo, p), "2 단계 — 사슬 길이", repo)
    except Q.Refuse as x:
        raise Refuse(str(x))
    if not d.get("말", "").startswith(SAID) or "변화_3→4_eV" in d:
        raise Refuse(f"사슬 길이의 판독이 '{SAID}' 가 아니다 ({os.path.basename(p)}: {d.get('말', '말이 없다')})")
    return os.path.basename(p)


def told(r):
    """문서 3 절의 6 — 종 하나의 판독 → 값 옆에 적을 말. 한 묶음이라도 LIMIT 등 뒤거나 쓸 단일점이 없으면 점수를 믿지 않는다."""
    if r["남은_잡"]:
        return {"등수": None, "말": "아직"}
    k = r.get("단일점_최저의_xTB_순위") or {}
    ok = sorted(k) == ["A", "B"] and all(x is not None and x <= LIMIT for x in k.values())
    return {"등수": k, "말": "점수가 제 일을 했다" if ok else "더 낮은 꼴이 남아 있을 수 있다"}


def on_set(argv):
    """세트를 다루는 명령 — 이 도구의 세트인지와 개정 7 의 비준을 본 뒤 zn_funnel.py 에 넘긴다."""
    cmd, root = argv[0], argv[1] if len(argv) > 1 else ""
    four = names(root) == FOUR
    if cmd != "build":
        ours(F.check(os.path.abspath(root))[0], names(root))
        if cmd == "run" or "--approved" in argv:
            print("비준 확인 · " + allowed(FOUR_NEED if four else (AMEND,)))
    elif len(argv) != 4 or argv[2] != "--search":
        raise Refuse("build <세트> --search <훑기 폴더>")
    else:
        if four:
            print("사슬 길이의 판독 · " + verdict())
        sps, h = build(root, argv[3]); print(f"세트 확인 · 종 {len(sps)} · 시작 구조 {len(F.files(os.path.abspath(root))) - 1} · 봉인 {h}"); return 0
    sys.argv = [os.path.join(HERE, "zn_funnel.py"), *argv]
    if cmd != "read":
        return F.main()
    mine, d = "--json" in argv, tempfile.mkdtemp(prefix="zn_again_")      # 판독 뒤에 점수의 확인 (문서 3 절의 6) 을 더 적는다
    try:
        f = argv[argv.index("--json") + 1] if mine else os.path.join(d, "read.json"); sys.argv += [] if mine else ["--json", f]
        rc = F.main()
        if rc:
            return rc
        doc = F.load(f); doc["점수의_확인"] = {r["종"]: told(r) for r in doc["species"]}
        print(f"── 점수의 확인 — DFT 단일점의 최저가 두 묶음 다 점수로 {LIMIT} 등 안인가")
        for n, x in doc["점수의_확인"].items():
            print(f"  {n}: {x['말']}" + ("" if x["등수"] is None else " (" + " · ".join(f"{b} {'—' if k is None else k} 등" for b, k in sorted(x["등수"].items())) + ")"))
        if mine:
            F.dump(f, doc)
        return 0
    finally:
        shutil.rmtree(d, ignore_errors=True)


# ── selftest ────────────────────────────────────────────────────────────────
def selftest():
    ok = [0, 0]

    def chk(c, what):
        ok[0] += bool(c); ok[1] += 1
        print(("  ✓ " if c else "  ✗ ") + what)

    def refuses(f, word):
        try:
            f()
        except Refuse as e:
            return word in str(e)
        return False
    K = F.RULE["starts"]["I3L"]
    chk(SCORE[0] == S.SCORE[0] and SCORE[2] == S.SCORE[2] and SCORE[1] == (1, ["--gfn", "2", "--alpb", "water"]) and S.SCORE[1][1][-2:] == ["--cpcmx", "water"], "점수: 물의 몫만 CPCM-X 에서 ALPB 로 바뀐다")
    chk("--cosmo" in S.RELAX and "--alpb" not in S.RELAX, "이완은 COSMO 물 그대로다")
    chk(bare("i3_paa3rr_m") == "paa3rr_m" and refuses(lambda: bare("zn_paa3rr_m"), "I₃⁻") and refuses(lambda: bare("paa3rr_m"), "I₃⁻"), "맨 토막의 이름 · ⛔음성: Zn 종과 맨 토막은 거부")
    t = tempfile.mkdtemp(prefix="zn_again_")
    try:
        # 가짜 맨 토막 — 진짜 원자 수 (paa1_m = 이소부티르산 음이온)
        n = S.n_atoms(S.parse_name("paa1_m"))
        base = [("C", (0.0, 0.0, 0.0)), ("O", (1.25, 0.0, 0.0)), ("O", (-0.6, 1.1, 0.0))] + [("C" if i < 3 else "H", (1.6 * (i % 3) - 1.5, -1.5 - 1.1 * (i // 3), 0.7 * (i % 2))) for i in range(n - 3)]

        def job(tag, e, shift, normal=True, conv=True, w="w1", m=n):
            d = os.path.join(t, w, f"paa1_m__{tag}_opt"); os.makedirs(d)
            a = [(x, (p[0] + (shift if i == n - 1 else 0), p[1], p[2])) for i, (x, p) in enumerate(base)][:m]
            open(os.path.join(d, f"paa1_m__{tag}_opt.out"), "w").write(
                ("                    ***        THE OPTIMIZATION HAS CONVERGED     ***\n" if conv else "") + "---------------------------------\nCARTESIAN COORDINATES (ANGSTROEM)\n---------------------------------\n"
                + "".join(f"  {x}  {p[0]:.6f}  {p[1]:.6f}  {p[2]:.6f}\n" for x, p in a) + "\n" + f"FINAL SINGLE POINT ENERGY     {e:.10f}\n" + ("                             ****ORCA TERMINATED NORMALLY****\n" if normal else ""))
        E0 = -300.0
        real = F.parse_any
        F.parse_any = lambda txt: {"normal": "TERMINATED NORMALLY" in txt, "converged": "HAS CONVERGED" in txt, "E": float(re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)[-1]),
                                   "geom": [(x.split()[0], [float(v) for v in x.split()[1:]]) for x in txt.split("(ANGSTROEM)\n---------------------------------\n")[1].split("\n\n")[0].splitlines()]}
        try:
            job("A1", E0, 0.0); job("A2", E0 + 0.5e-4, 0.01); job("B3", E0 + 0.10 / EV, 0.8); job("A4", E0 + 0.149 / EV, 1.6); job("B5", E0 + 0.156 / EV, 2.4)
            job("A6", E0 - 0.5, 3.0, normal=False); job("A7", E0 - 0.4, 3.5, conv=False)
            c = conformers("paa1_m", [os.path.join(t, "w1")])
            chk([x[1] for x in c] == ["A1", "B3", "A4"], f"씨앗: 0.15 eV 안 · 같은 구조는 한 번 · 낮은 것부터 ({[x[1] for x in c]}) · ⛔음성: 덜 끝난 것과 수렴 안 한 것은 아무리 낮아도 안 쓴다")
            for i in range(6):
                job(f"C{i}", E0 + (0.02 + 0.01 * i) / EV, 5.0 + 0.9 * i, w="w2")
            c6 = conformers("paa1_m", [os.path.join(t, "w1"), os.path.join(t, "w2")])
            chk([x[1] for x in c6] == ["A1", "C0", "C1", "C2", "C3", "C4"], "씨앗: 많아야 여섯 · 작업 폴더 여럿을 함께 본다")
            job("D1", E0 - 0.1, 0.0, w="w3", m=n - 1)
            chk(refuses(lambda: conformers("paa1_m", [os.path.join(t, "w3")]), "원자") and refuses(lambda: conformers("paa1_m", [os.path.join(t, "없다")]), "하나도"), "⛔음성: 원자 수가 다르거나 이완한 것이 없으면 거부")
        finally:
            F.parse_any = real
        nm = "i3_paa1_m"
        s = [start(nm, c, b, k) for b in "AB" for k in range(6)]
        chk([x[0] for x in s[:6]] == ["A1", "B3", "A4"] * 2 and s == [start(nm, c, b, k) for b in "AB" for k in range(6)], "씨앗 시작: 구조를 차례로 돌려 쓰고, 다시 불러도 같다")
        chk(all([e for e, _ in a] == [e for e, _ in base] + ["I"] * 3 and abs(S.contact_gap(a[-3:], a[:-3])) < 0.05 for _, a in s) and len({str(a[-3:]) for _, a in s}) == 12 and len({seed_of(nm, b, k) for b in "AB" for k in range(K)} | {S.seed_of(nm, b, k) for b in "AB" for k in range(K)}) == 4 * K,
            "씨앗 시작: I₃⁻ 는 막 닿는 자리에 저마다 다르게 · 난수의 씨앗은 첫 훑기와 겹치지 않는다")

        # 가짜 xtb — 이완은 I₃⁻ 를 조금 밀고, 점수는 물 모형마다 다르다
        x = os.path.join(t, "xtb")
        open(x, "w").write(f"#!{sys.executable}\n" + r'''import sys, os
a = sys.argv[1:]; L = open(a[0]).read().splitlines(); n = int(L[0]); r = [l.split() for l in L[2:2 + n]]
open(os.path.abspath(__file__) + ".log", "a").write(" ".join(a[1:]) + "\n")
v = sum(float(x[1]) * (i + 1) for i, x in enumerate(r)) * 1e-4
if os.environ.get("FAKE") == "noscore" and "--alpb" in a: print("abnormal termination of xtb"); sys.exit(1)
e = -10.0 + v if "--opt" in a else -20.0 + v if "--gxtb" in a else -11.0 - 3 * v if "--cpcmx" in a else -11.0 + 2 * v if "--alpb" in a else -10.5 + 0.5 * v
print("   * xtb version 6.7.1 (abc1234) compiled by 'x@y'"); print("| TOTAL ENERGY  %.10f Eh |" % e)
if "--opt" in a:
    for q in r[-3:]: q[3] = "%.6f" % (float(q[3]) + 0.001)
    if os.environ.get("FAKE") == "broken": r[-1][1] = str(float(r[-1][1]) + 9)
    open("xtbopt.xyz", "w").write("\n".join([str(n), "x"] + [" ".join(q) for q in r]) + "\n"); print("GEOMETRY OPTIMIZATION CONVERGED")
'''); os.chmod(x, 0o755)
        ruler, F.RULE["starts"]["I3L"], F.RULE["pass"] = dict(F.RULE["starts"]), 4, 3
        passed = 24
        try:
            od, nd = os.path.join(t, "old", nm), os.path.join(t, "new")
            os.makedirs(od)
            rng = random.Random(5)
            put = lambda b, k: S.put_i3([(e, list(p)) for e, p in base], random.Random(100 * (b == "B") + k))
            sha = hashlib.sha256(open(x, "rb").read()).hexdigest()
            R = [{"batch": b, "k": k, "e": -10.0 - k * 0.01, "s": -5.0 - k, "atoms": put(b, k), "ver": "6.7.1 (abc1234)", "state": "i3" if (b, k) != ("B", 3) else "✗ 양성자 이동"} for b in "AB" for k in range(4)]
            fo = os.path.join(od, "ROWS.jsonl")

            def put_old(rows=R, **kw):
                open(fo, "w").write("\n".join(json.dumps(z, ensure_ascii=False) for z in [dict({"종": nm, "이완": S.RELAX, "점수": S.SCORE, "xtb": sha}, **kw)] + rows) + "\n")
            put_old()
            real_c = conformers
            globals()["conformers"] = lambda f, w: c
            try:
                bad = search(x, os.path.join(t, "old"), [], nd, [nm], 2)
                doc = json.load(open(os.path.join(nd, nm, "SEARCH.json")))
                rows = [json.loads(z) for z in open(os.path.join(nd, nm, "ROWS.jsonl")).read().split("\n")[1:-1]]
                by = {(r["batch"], r["k"]): r for r in rows}
                val = lambda a: (lambda v: -20.0 + v + (-11.0 + 2 * v) - (-10.5 + 0.5 * v))(sum(float(f"{p[0]:.10f}") * (i + 1) for i, (e, p) in enumerate(a)) * 1e-4)
                chk(bad == [] and len(rows) == 16 and set(by) == {(b, k) for b in "AB" for k in range(8)}, "돌리기: 묶음마다 앞의 난수 시작 + 같은 수의 씨앗 시작")
                chk(all(by[b, k]["atoms"] == [[e, list(p)] for e, p in put(b, k)] and by[b, k]["e"] == -10.0 - k * 0.01 for b in "AB" for k in range(4)) and all(abs(r["s"] - val([(e, p) for e, p in r["atoms"]])) < 1e-5 for r in rows if r["s"] is not None and not r["state"].startswith("✗")),
                    "앞의 시작은 이완을 그대로 두고 점수만 새 식 (g-xTB + ALPB − 기체) 으로 다시 매긴다")
                log = open(x + ".log").read().splitlines()
                chk(sum("--opt" in z for z in log) == 8 and all("--cosmo" in z for z in log if "--opt" in z) and not any("--cpcmx" in z for z in log) and sum("--alpb" in z for z in log) == 15, "부르는 셈: 이완은 씨앗 시작만 COSMO 로 · CPCM-X 는 안 부른다 · 버린 시작은 점수를 안 낸다")
                pick = doc["고른_것"]
                want = {b: [r["k"] for r in sorted((r for r in rows if r["batch"] == b and r["state"] == "i3"), key=lambda r: r["s"])][:3] for b in "AB"}
                chk({b: [p["번호"] for p in pick if p["이름표"][0] == b] for b in "AB"} == want and doc["K_묶음마다"] == 8 and doc["묶음마다_쓴_수"] == 3, "고르기: 두 가지 시작을 한 줄에 세워 새 점수가 낮은 것부터 · 시작의 수는 두 배로 적는다")
                chk([z.get("씨앗_구조") for z in doc["시작"] if z["묶음"] == "A"] == [None] * 4 + ["A1", "B3", "A4", "A1"] and [z["이름표"] for z in doc["씨앗_구조"]] == ["A1", "B3", "A4"] and "Eh" not in json.dumps(doc) and not any("e" == k or "s" == k for z in doc["시작"] for k in z), "기록: 어느 구조에서 출발했는지 적고 xTB 에너지는 안 적는다")
                txt = open(os.path.join(nd, nm, pick[0]["file"])).read()
                chk(hashlib.sha256(txt.encode()).hexdigest() == pick[0]["sha256"] and "ALPB" in txt.splitlines()[1] and "CPCM" not in txt and "ALPB" in doc["순위의_뜻"], "구조 파일: 지문이 맞고 어느 점수로 세웠는지 적혀 있다")
                n0 = len(log); search(x, os.path.join(t, "old"), [], nd, [nm], 2)
                chk(len(open(x + ".log").read().splitlines()) == n0, "이어 돌리기: 끝난 것은 다시 안 한다")
                f2 = os.path.join(nd, nm, "ROWS.jsonl"); L = open(f2).read().split("\n"); open(f2, "w").write("\n".join(L[:6]) + "\n" + L[6][:40])
                search(x, os.path.join(t, "old"), [], nd, [nm], 2)
                chk({(r["batch"], r["k"]) for r in map(json.loads, open(f2).read().split("\n")[1:-1])} == set(by), "이어 돌리기: 끊긴 줄은 버리고 남은 것만 한다")
                globals()["conformers"] = lambda f, w: c[:2]
                chk(refuses(lambda: search(x, os.path.join(t, "old"), [], nd, [nm], 1), "다른 설정"), "⛔음성: 씨앗이 바뀌면 앞 기록에 이어 붙이지 않는다")
                globals()["conformers"] = lambda f, w: c
                put_old(xtb="0" * 64); a1 = refuses(lambda: search(x, os.path.join(t, "old"), [], os.path.join(t, "n2"), [nm], 1), "설정이 다르다")
                put_old(이완=S.RELAX1); a2 = refuses(lambda: search(x, os.path.join(t, "old"), [], os.path.join(t, "n2"), [nm], 1), "설정이 다르다")
                put_old(R[:-1]); a3 = refuses(lambda: search(x, os.path.join(t, "old"), [], os.path.join(t, "n2"), [nm], 1), "다 있어야")
                chk(a1 and a2 and a3 and refuses(lambda: old_rows(os.path.join(t, "없다"), nm, x), "없다"), "⛔음성: 첫 훑기의 xtb · 이완이 다르거나 · 시작이 모자라거나 · 기록이 없으면 거부")
                put_old(); os.environ["FAKE"] = "broken"
                search(x, os.path.join(t, "old"), [], os.path.join(t, "n3"), [nm], 1)
                r3 = [json.loads(z) for z in open(os.path.join(t, "n3", nm, "ROWS.jsonl")).read().split("\n")[1:-1]]
                chk(all(r["state"] == "✗ I₃⁻ 깨짐" and r["s"] is None for r in r3 if r["k"] >= 4) and all(p["번호"] < 4 for p in json.load(open(os.path.join(t, "n3", nm, "SEARCH.json")))["고른_것"]), "⛔음성: 이완하며 I₃⁻ 가 갈라진 씨앗 시작은 고르지 않는다")
                os.environ["FAKE"] = "noscore"; search(x, os.path.join(t, "old"), [], os.path.join(t, "n6"), [nm], 1)
                r6 = [json.loads(z) for z in open(os.path.join(t, "n6", nm, "ROWS.jsonl")).read().split("\n")[1:-1]]
                chk(len(r6) == 16 and all(r["s"] is None and r["state"] == ("✗ 양성자 이동" if (r["batch"], r["k"]) == ("B", 3) else "✗ 점수를 못 냄") for r in r6), "⛔음성: 점수 하나라도 못 내면 까닭을 적고 고르지 않는다 (앞의 시작도 옛 점수로 남기지 않는다)")
                os.environ.pop("FAKE")
                good = [{"name": n, "mode": "both", "K": 2 * F.RULE["starts"]["I3L"]} for n in SPECIES]
                mk = lambda i, **kw: [dict(z, **(kw if j == i else {})) for j, z in enumerate(good)]
                chk(ours(good) is None and all(refuses(lambda q=q: ours(q), "이 도구의 세트가 아니다") for q in (mk(1, name="i3_paa1_m"), good[:3], mk(2, K=F.RULE["starts"]["I3L"]), mk(3, mode="card"))), "⛔음성: 종이 다르거나 모자라거나 · 시작이 두 배가 아니거나 · 고르기가 하나인 세트는 이 도구의 것이 아니다")

                # 세트 — 네 종을 다 지어 봉인하고, 개정 7 이 없으면 돌리지 않는다
                body = lambda q: [("C", (0.0, 0.0, 0.0)), ("O", (1.25, 0.0, 0.0)), ("O", (-0.6, 1.1, 0.0))] + [("C" if i < 3 else "H", (1.6 * (i % 4) - 2.2, -1.5 - 1.1 * (i // 4), 0.7 * (i % 2))) for i in range(q - 3)]
                globals()["conformers"] = lambda f, w: [(E0, "A1", body(S.n_atoms(S.parse_name(f))))]
                O2, N2 = os.path.join(t, "old2"), os.path.join(t, "new2")
                for sp in SPECIES:
                    b0 = body(S.n_atoms(S.parse_name(bare(sp)))); os.makedirs(os.path.join(O2, sp))
                    rr = [{"batch": b, "k": k, "e": -10.0 - k * 0.01, "s": -5.0, "atoms": S.put_i3([(e, list(p)) for e, p in b0], random.Random(100 * (b == "B") + k)), "ver": "v", "state": "i3"} for b in "AB" for k in range(4)]
                    open(os.path.join(O2, sp, "ROWS.jsonl"), "w").write("\n".join(json.dumps(z, ensure_ascii=False) for z in [{"종": sp, "이완": S.RELAX, "점수": S.SCORE, "xtb": sha}] + rr) + "\n")
                search(x, O2, [], N2, list(SPECIES), 2)
                R0 = os.path.join(t, "sets", SET); os.makedirs(os.path.dirname(R0)); sps, h = build(R0, N2)
                chk([z["name"] for z in sps] == sorted(SPECIES, key=lambda n: S.n_atoms(S.parse_name(n))) and all(z["K"] == 8 and z["mode"] == "both" and z["env"] == "smd18" for z in sps) and F.check(R0)[1] == h, "세트: 네 종 · 두 배 · 두 고르기 · 요오드 용매로 봉인하고 zn_funnel.py 의 대조를 넘는다")
                shutil.copytree(N2, os.path.join(t, "n4")); os.rename(os.path.join(t, "n4", SPECIES[0]), os.path.join(t, "n4", "i3_paa1_m")); f4 = os.path.join(t, "n5"); shutil.copytree(N2, f4)
                g4 = os.path.join(f4, SPECIES[1], "SEARCH.json"); z4 = F.load(g4); z4["_도구"] = "tools/zn/zn_search.py"; F.dump(g4, z4)
                new = lambda k: os.path.join(t, k, SET)
                chk(refuses(lambda: build(new("a"), os.path.join(t, "n4")), "훑기 결과가 없다") and refuses(lambda: build(new("b"), f4), "훑기 결과가 없다") and refuses(lambda: build(os.path.join(t, "zn_step2x"), N2), "세트 이름") and refuses(lambda: build(R0, N2), "이미 봉인"),
                    "⛔음성: 종이 모자라거나 · 첫 훑기의 결과거나 · 세트 이름이 다르거나 · 이미 봉인했으면 짓지 않는다")
                os.makedirs(os.path.join(N2, "딴것")); chk(refuses(lambda: build(new("c"), N2), "다른 것이 있다"), "⛔음성: 훑기 폴더에 딴 폴더가 있으면 짓지 않는다"); os.rmdir(os.path.join(N2, "딴것"))
                led, lf = F.load(F.Z.LEDGER), os.path.join(t, "ledger.json"); mine = {"id": AMEND, "decision_state": "active", "ratification": {"state": "ratified"}, "machine": rule()}

                def ledger(*e):
                    F.dump(lf, {"decisions": [d for d in led["decisions"] if d.get("id") != AMEND] + list(e)})
                keep_l, keep_m, keep_a, seen = F.Z.LEDGER, F.main, list(sys.argv), []
                try:
                    F.Z.LEDGER, F.main = lf, lambda: seen.append(list(sys.argv)) or 0
                    ledger(mine)
                    chk(on_set(["run", R0, "--work", "w"]) == 0 and on_set(["check", R0, "--approved"]) == 0 and [z[1] for z in seen] == ["run", "check"] and seen[0][2:] == [R0, "--work", "w"], "개정 7 이 비준돼 있으면 러너에 그대로 넘긴다")
                    seen.clear(); bads = []
                    for e in ([], [dict(mine, decision_state="proposed")], [dict(mine, ratification={"state": "none"})], [dict(mine, machine=dict(rule(), seed_max=5))], [dict(mine, machine=dict(rule(), species=list(SPECIES)[:3]))], [mine, mine]):
                        ledger(*e); bads.append(refuses(lambda: on_set(["run", R0, "--work", "w"]), "비준") and refuses(lambda: on_set(["check", R0, "--approved"]), "비준"))
                    chk(all(bads) and not seen and on_set(["check", R0]) == 0, "⛔음성: 개정 7 이 없거나 · 비준 전이거나 · 규칙이나 종이 다르거나 · 둘이면 돌리지 않는다 (비준을 안 묻는 대조는 된다)")
                    one = lambda a, b, left=(): {"종": "x", "남은_잡": list(left), "단일점_최저의_xTB_순위": {"A": a, "B": b}}
                    chk([told(z)["말"].split()[0] for z in (one(1, 12), one(12, 13), one(13, 1), one(3, None), {"종": "x", "남은_잡": []}, one(1, 1, ["A1 이완"]))] == ["점수가", "더", "더", "더", "더", "아직"], "점수의 확인: 두 묶음 다 12 등 안이면 제 일을 한 것 · ⛔음성: 한 묶음이라도 13 등 뒤 · 단일점이 없음 · 덜 끝남")
                    js = os.path.join(t, "r.json"); F.main = lambda: seen.append(list(sys.argv)) or F.dump(sys.argv[sys.argv.index("--json") + 1], {"schema": "zn_funnel_read/v1", "species": [dict(one(2, 14), 종="i3_paa2r_m")]}) or 0; buf = io.StringIO()
                    with contextlib.redirect_stdout(buf):
                        rc_ = on_set(["read", R0, "--work", "w", "--json", js]), on_set(["read", R0, "--work", "w"])
                    F.main = lambda: 2; chk(rc_ == (0, 0) and F.load(js)["점수의_확인"] == {"i3_paa2r_m": {"등수": {"A": 2, "B": 14}, "말": "더 낮은 꼴이 남아 있을 수 있다"}} and buf.getvalue().count("i3_paa2r_m: 더 낮은 꼴이 남아 있을 수 있다 (A 2 등 · B 14 등)") == 2 and F.load(js)["schema"] == "zn_funnel_read/v1", "판독: 확인한 말을 화면과 JSON 에 적는다 (--json 이 없어도 화면에는 나온다)")
                    chk(on_set(["read", R0, "--work", "w", "--json", js]) == 2, "⛔음성: 판독이 거부되면 그대로 거부한다"); F.main = lambda: seen.append(list(sys.argv)) or 0
                    other = os.path.join(F.Z.REPO, "db/inputs/zn_step2e_2026_12_28"); F.RULE["starts"].update(ruler); F.RULE["pass"] = passed
                    chk(refuses(lambda: on_set(["run", other, "--work", "w"]), "이 도구의 세트가 아니다"), "⛔음성: 다른 세트 (두 배로 늘린 Zn 종) 는 이 도구로 돌리지 않는다")
                    # 사슬 4 — 종 둘 · 결정 셋 · 사슬 길이의 판독이 있어야 짓는다
                    F.RULE["starts"]["I3L"], F.RULE["pass"] = 4, 3; O4, N4 = os.path.join(t, "old4"), os.path.join(t, "new4")
                    for sp in FOUR:
                        b0 = body(S.n_atoms(S.parse_name(bare(sp)))); os.makedirs(os.path.join(O4, sp)); rr = [{"batch": b, "k": k, "e": -10.0 - k * 0.01, "s": -5.0, "atoms": S.put_i3([(e, list(p)) for e, p in b0], random.Random(100 * (b == "B") + k)), "ver": "v", "state": "i3"} for b in "AB" for k in range(4)]
                        open(os.path.join(O4, sp, "ROWS.jsonl"), "w").write("\n".join(json.dumps(z, ensure_ascii=False) for z in [{"종": sp, "이완": S.RELAX, "점수": S.SCORE, "xtb": sha}] + rr) + "\n")
                    search(x, O4, [], N4, list(FOUR), 2); H = lambda k: os.path.join(t, k, "zn_step2h_2099_01_01"); P4 = os.path.join(t, "repo4", "db/properties"); os.makedirs(P4); keep_r, F.Z.REPO = F.Z.REPO, os.path.join(t, "repo4"); os.makedirs(os.path.join(t, "h")); buf = io.StringIO()
                    QR = rules(); os.makedirs(os.path.join(t, "repo4/db/inputs/zn_x")); open(os.path.join(t, "repo4/db/inputs/zn_x/SHA256SUMS"), "w").write("x"); K2 = "2 단계 — 사슬 길이"; seal_ = {"zn_x": QR.seal_of("zn_x", os.path.join(t, "repo4"))}
                    rd = lambda n, shut=True, kind=K2, bend=lambda d: d, **k: F.dump(os.path.join(P4, f"zn_step2_chain_reading_{n}.json"), bend(QR.close(k, kind, seal_)) if shut else k); go = lambda where: on_set(["build", H(where), "--search", N4]); no = [refuses(lambda: go("x0"), "판독이 없다")]
                    rd("2099_01_01", False, 말=SAID + " — 문턱", 확정={"규칙": "x"}); no.append(refuses(lambda: go("x1"), "판독이 없다")); rd("2099_01_01", kind="다른 판독", 말=SAID + " — 문턱"); no.append(refuses(lambda: go("x1"), "다른 판독"))
                    rd("2099_01_01", bend=lambda d: {**d, "말": SAID + " — 고쳤다"}, 말="사슬 3 으로 굳힌다"); no.append(refuses(lambda: go("x1"), "지문이 다르다")); rd("2099_01_01", 말="사슬 3 으로 굳힌다"); no.append(refuses(lambda: go("x1"), "굳힌다")); rd("2099_01_02", False, 말=SAID + " — 문턱"); no.append(refuses(lambda: go("x2"), "2099_01_01"))
                    rd("2099_01_03", 말=SAID, **{"변화_3→4_eV": {}}); no.append(refuses(lambda: go("x3"), "2099_01_03")); rd("2099_01_04", 말=SAID + " — 문턱"); rd("2099_01_05", False, 말="사슬 3 으로 굳힌다", 무효={"까닭": "덜 끝났다"})
                    chk(all(no) and not any(os.path.exists(H(f"x{i}")) for i in range(4)), f"⛔음성: 사슬 길이의 판독이 없거나 · 굳었거나 · 확정이 아니거나 (꼴만 흉내 냈거나 · 다른 판독이거나 · 뒤에 손댔거나) · 3 → 4 까지 읽었으면 사슬 4 의 세트를 짓지 않는다 ({no})")
                    with contextlib.redirect_stdout(buf):
                        rc4 = go("h")
                    s4 = F.check(H("h"))[0] if rc4 == 0 else []; chk(rc4 == 0 and [(z["name"], z["K"], z["mode"], z["env"]) for z in s4] == [(n, 8, "both", "smd18") for n in FOUR] and "2099_01_04.json" in buf.getvalue() and "봉인" in buf.getvalue(), "사슬 4: 가장 새 판독이 '사슬 4 를 더한다' 면 두 종 · 두 배 · 두 고르기 · 요오드 용매로 봉인하고, 어느 판독으로 지었는지 말한다")
                    chk(refuses(lambda: build(H("y"), N2), "훑기 결과가 없다") and refuses(lambda: build(os.path.join(t, "y2", SET), N4), "훑기 결과가 없다") and refuses(lambda: names("zn_step2h_x"), "세트 이름") and refuses(lambda: names("x_zn_step2h_2099_01_01"), "세트 이름"), "⛔음성: 두 세트의 종을 서로 바꿔 짓지 않는다 · 이름의 꼴이 다르면 거부")
                    ext = [{"id": i, "decision_state": "active", "ratification": {"state": "ratified"}} for i in FOUR_NEED[1:]]; led = {"decisions": [d for d in led["decisions"] if d.get("id") not in FOUR_NEED]}; seen.clear(); ledger(mine, *ext); F.main = lambda: seen.append(list(sys.argv)) or 0
                    with contextlib.redirect_stdout(io.StringIO()) as b4:
                        good4 = on_set(["run", H("h"), "--work", "w"]) == 0 and on_set(["check", H("h"), "--approved"]) == 0
                    chk(good4 and [z[1] for z in seen] == ["run", "check"] and b4.getvalue().count("amend10") == 2, "사슬 4: 결정 셋이 다 비준돼 있으면 러너에 넘긴다"); seen.clear(); bads = []
                    for e in ([mine, ext[0]], [mine, ext[1]], ext, [mine, ext[0], dict(ext[1], ratification={"state": "proposed"})], [mine, dict(ext[0], decision_state="proposed"), ext[1]], [dict(mine, machine=dict(rule(), seed_max=5)), *ext]):
                        ledger(*e); bads.append(refuses(lambda: on_set(["run", H("h"), "--work", "w"]), "비준"))
                    ledger(mine, *ext); shutil.copytree(R0, H("w")); shutil.copytree(H("h"), os.path.join(t, "w2", SET)); chk(refuses(lambda: on_set(["run", H("w"), "--work", "w"]), "이 도구의 세트가 아니다 (종 2") and refuses(lambda: on_set(["check", os.path.join(t, "w2", SET)]), "이 도구의 세트가 아니다 (종 4") and not seen, "⛔음성: 이름만 맞고 종이 다른 세트는 대조도 돌리기도 하지 않는다")
                    ledger(mine); chk(all(bads) and not seen and on_set(["run", R0, "--work", "w"]) == 0, "⛔음성: 셋 가운데 하나라도 없거나 비준 전이거나 규칙이 다르면 사슬 4 를 돌리지 않는다 (사슬 2 · 3 은 개정 7 만 본다)")
                    F.Z.REPO = keep_r
                finally:
                    F.Z.LEDGER, F.main, sys.argv = keep_l, keep_m, keep_a
            finally:
                globals()["conformers"] = real_c; os.environ.pop("FAKE", None)
        finally:
            F.RULE["starts"].update(ruler); F.RULE["pass"] = passed
    finally:
        shutil.rmtree(t, ignore_errors=True)
    print(f"{ok[0]}/{ok[1]}")
    return 0 if ok[0] == ok[1] else 1


def main():
    if "--selftest" in sys.argv:
        return selftest()
    if sys.argv[1:2] and sys.argv[1] in ("build", "check", "run", "status", "read"):
        try:
            return on_set(sys.argv[1:])
        except Refuse as e:
            print(f"⛔ {e}", flush=True)
            return 2
    ap = argparse.ArgumentParser(description="I₃⁻ 가 붙은 사슬 2 · 3 · 4 의 둘째 훑기 — 새 점수와 씨앗 시작")
    ap.add_argument("what", choices=("seeds", "search"))
    ap.add_argument("--xtb"); ap.add_argument("--old"); ap.add_argument("--out"); ap.add_argument("--frag", nargs="+", required=True); ap.add_argument("--species", nargs="+", default=list(SPECIES))
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    try:
        if a.what == "seeds":
            for n in a.species:
                c = conformers(bare(n), a.frag)
                print(f"  {n:14s} " + " · ".join(f"{t} (+{(e - c[0][0]) * EV:.3f} eV · –COOH 의 H {sum(oh_count(x))})" for e, t, x in c))
            return 0
        if not (a.xtb and a.old and a.out):
            raise Refuse("--xtb · --old · --out 이 다 있어야 한다")
        bad = search(os.path.abspath(a.xtb), a.old, a.frag, a.out, a.species, a.jobs)
        if bad:
            print("⛔ 주 꼴이 한 묶음에서 하나도 안 나온 종: " + " ".join(bad))
        return 1 if bad else 0
    except Refuse as e:
        print(f"⛔ {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
