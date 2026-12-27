"""트랙 화면이 읽는 것 — 지금 한 장 (`kb/NOW.md`) · 트랙 단계표 (`db/pipelines/track_ladders.json`) · 결정 원장.

왜 만들었나 (2026-12-28 · 사용자 *'우리 webapp도 최신 내용으로 갱신해봐 · 일단 까먹었을 수 있으니까 웹앱을 전체적으로 확인하고'*)
  훑어보니 홈의 최신 카드가 11-20 에 멈춰 있었고, 그 뒤에 연 트랙 넷 (Zn 배터리 · Li₂S 양극 도핑 · 우주배터리 ·
  Ag–C 리튬 확산) 은 화면이 거의 없었다. 까닭은 하나다 — 화면이 자기 카드를 손으로 적은 글에서 가져왔다.
  그래서 여기서는 **이미 날마다 고치는 파일** 에서 바로 읽는다: 도는 계산은 `kb/NOW.md`, 단계는 단계표, 결정은 원장.

⛔ 이 모듈이 못 하는 것
  · 적힌 상태가 사실인지 모른다. 기계에 묻지 않는다 — 파일에 적힌 대로 옮길 뿐이다.
  · 값을 만들지 않는다. 판정 파일의 줄 (`verdict_rows`) 은 도구가 찍은 글을 나눠 담을 뿐 다시 셈하지 않는다.
  · 단계표가 낡았는지는 **허브의 고친 날** 과 **가장 새 결정의 비준 날** 로만 안다 (`behind`). 둘 다 그대로인데
    일만 나아간 경우는 못 잡는다 — 그건 `kb/NOW.md` 를 고치는 사람이 단계표도 같이 봐야 한다.
"""
from __future__ import annotations

import datetime as _dt
import json
import re
from functools import lru_cache
from pathlib import Path

import canonical as C
import decisions_view as V

ROOT = Path(__file__).resolve().parent.parent
LEDGER_REL = "db/pipelines/track_ladders.json"
NOW_REL = "kb/NOW.md"

KST = _dt.timezone(_dt.timedelta(hours=9))
#: 지금 한 장이 이만큼 (일) 묵으면 화면이 그렇다고 적는다 — `tools/kb_wiki.py` 의 NOW_DAYS 와 같은 수다 (시험이 맞대 본다).
NOW_DAYS = 2

#: 상태 → (배지 클래스, 읽는 말). 읽는 말은 단계표의 '상태_말' 이 이긴다 (여기는 배지 색만 정한다).
STATES = {
    "run": ("b-prov", "도는 중"), "ready": ("b-prov", "시작 줄 나감"), "wait": ("b-todo", "차례 대기"),
    "hold": ("b-todo", "보류"), "done": ("ok", "끝"), "off": ("warn", "기준 밖"), "closed": ("b-fam", "닫음"),
}
#: 홈의 트랙 표에서 위로 올릴 차례
STATE_ORDER = ("run", "ready", "hold", "wait", "off", "done", "closed")

_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
_NOW_DATE = re.compile(r"최종 갱신[^\d\n]*(\d{4}-\d{2}-\d{2})")
_NOW_SECTIONS = {"running": "도는 계산", "waiting": "사용자를 기다리는 것", "next": "다음 차례", "hold": "지금 건드리지 않는 것"}


def _base(root=None) -> Path:
    return Path(root) if root else ROOT


def _today(today=None) -> _dt.date:
    return today or _dt.datetime.now(KST).date()


# ── 지금 한 장 ────────────────────────────────────────────────────────────────
def _sections(text: str) -> dict:
    out, cur = {}, None
    for line in text.split("\n"):
        if line.startswith("## "):
            cur = line[3:].strip()
            out[cur] = []
        elif cur is not None:
            out[cur].append(line)
    return out


def _table(lines) -> tuple[list, list]:
    """마크다운 표 → (줄 목록, 못 읽은 줄). 첫 줄은 머리, 둘째 줄은 정렬 줄로 본다."""
    raw = [ln.strip() for ln in lines if ln.strip().startswith("|")]
    if len(raw) < 2:
        return [], []
    cells = [[c.strip() for c in ln.strip("|").split("|")] for ln in raw]
    head, good, bad = cells[0], [], []
    for c, ln in zip(cells[1:], raw[1:]):
        if all(re.fullmatch(r":?-{2,}:?", x) for x in c):
            continue
        (good if len(c) == len(head) else bad).append(c if len(c) == len(head) else ln)
    return good, bad


def _items(lines) -> list:
    """목록 (`1. …` · `- …`) → 글 목록. 들여 쓴 이어지는 줄은 앞 항목에 붙인다."""
    out = []
    for ln in lines:
        m = re.match(r"^(?:\d+\.|-)\s+(.*)$", ln)
        if m:
            out.append(m.group(1).strip())
        elif out and ln.startswith((" ", "\t")) and ln.strip():
            out[-1] += " " + ln.strip()
    return out


def now_page(root=None, today=None) -> dict:
    """`kb/NOW.md` → {ok, why, rel, updated, age, stale, running, waiting, next, hold, missing}.

    `missing` = 절 제목이 없거나 표 줄을 못 읽은 곳의 이름. **비어 있는 절** (할 일이 없음) 과 **없는 절** (파일 꼴이 바뀜)
    을 가른다 — 화면이 앞의 것은 '없음', 뒤의 것은 '못 읽음' 으로 적는다.
    """
    out = {"ok": False, "why": "", "rel": NOW_REL, "updated": "", "age": None, "stale": False,
           "running": [], "waiting": [], "next": [], "hold": [], "missing": []}
    p = _base(root) / NOW_REL
    try:
        text = p.read_text(encoding="utf-8")
    except OSError as e:
        out["why"] = f"파일을 못 읽었다 ({type(e).__name__})"
        return out
    m = _NOW_DATE.search(text)
    if m:
        out["updated"] = m.group(1)
        try:
            out["age"] = (_today(today) - _dt.date.fromisoformat(m.group(1))).days
            out["stale"] = out["age"] > NOW_DAYS
        except ValueError:
            pass
    secs = _sections(text)
    for key, title in _NOW_SECTIONS.items():
        body = secs.get(title)
        if body is None:
            out["missing"].append(title)
            continue
        if key == "running":
            rows, bad = _table(body)
            out["running"] = [{"machine": r[0], "now": r[1], "after": r[2] if len(r) > 2 else ""} for r in rows]
            if bad or (not rows and any(x.strip() for x in body)):
                out["missing"].append(title)
        else:
            out[key] = _items(body)
            if not out[key] and any(x.strip() for x in body):
                out["missing"].append(title)
    out["ok"] = True
    return out


# ── 허브 머리말 ───────────────────────────────────────────────────────────────
def front_matter(rel, root=None) -> dict:
    """kb 문서의 머리말 (`---` 사이) 을 {키: 글} 로. 없으면 빈 dict. ⛔ YAML 을 다 읽지 않는다 — 한 줄에 하나인 키만."""
    try:
        text = (_base(root) / str(rel)).read_text(encoding="utf-8")
    except OSError:
        return {}
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    out = {}
    for line in (m.group(1).split("\n") if m else []):
        k = re.match(r"^([A-Za-z][A-Za-z0-9_]*):\s*(.*)$", line)
        if k:
            out[k.group(1)] = k.group(2).strip().strip('"')
    return out


# ── 결정 ──────────────────────────────────────────────────────────────────────
@lru_cache(maxsize=4)
def _raw_cached(base: str, _sig) -> dict:
    return C.decisions(root=base) or {}


def raw_decisions(root=None) -> dict:
    """결정 원장 {id: 기록} — 파일의 시각과 크기가 같으면 다시 안 읽는다 (사이드바가 화면마다 열 번 넘게 읽는다).

    ⛔ 읽기 전용이다. 받아서 고치면 다음 화면까지 그 고친 것이 남는다."""
    base = _base(root)
    try:
        st = (base / "db/governance/decisions.json").stat()
    except OSError:
        return {}
    return _raw_cached(str(base), (st.st_mtime_ns, st.st_size))


def ratified_on(d: dict) -> str:
    """결정이 비준된 날 (KST · `YYYY-MM-DD`). 비준 시각이 없으면 결정 ID 의 날짜, 그것도 없으면 빈 글.

    원장의 시각은 UTC (`…Z`) 라 새벽에 비준한 것은 하루가 밀린다 → 아홉 시간을 더해 읽는다."""
    ts = str((d.get("ratification") or {}).get("timestamp") or "").strip()
    if ts:
        try:
            t = _dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))
            if len(ts) > 10:
                t = (t if t.tzinfo else t.replace(tzinfo=_dt.timezone.utc)).astimezone(KST)
            return t.date().isoformat()
        except ValueError:
            m = _DATE.search(ts)
            if m:
                return m.group(0)
    return V.date_of(d.get("id"))


def _stamp(d: dict) -> str:
    """같은 날 안의 차례까지 가르는 열쇠 — 비준 시각이 있으면 그대로, 없으면 ID 의 날짜."""
    return str((d.get("ratification") or {}).get("timestamp") or "") or V.date_of(d.get("id"))


def recent_decisions(n=8, root=None, kinds=None) -> list:
    """살아 있는 (active) 결정을 비준한 차례로 — 새것이 위. 항목 = {id, title, short, track, url, kind, date, scope, record}.

    `track` · `url` = 단계표에서 찾은 트랙 이름과 그 화면 (못 찾으면 빈칸). `short` = 트랙 이름을 뗀 제목."""
    rows = [d for d in raw_decisions(root).values() if C.decision_state(d) == "active"
            and (kinds is None or d.get("kind") in kinds)]
    rows.sort(key=lambda d: (_stamp(d), str(d.get("id"))), reverse=True)
    out = []
    for d in rows[:n]:
        t = track_of(d, root)
        out.append({"id": d["id"], "title": d.get("title") or d["id"], "kind": d.get("kind") or "", "date": ratified_on(d),
                    "short": short_title(d.get("title") or d["id"], t.get("name") or ""), "track": t.get("name") or "",
                    "url": t.get("url") or "", "scope": d.get("scope") or "", "record": d.get("card") or d.get("record")})
    return out


def short_title(title: str, name: str = "") -> str:
    """결정 제목에서 앞머리의 트랙 이름을 뗀다 — 트랙 화면 안에서는 줄마다 같은 말이 되풀이되기 때문이다.

    `Zn 배터리 (1저자 = 채정 · …) — 카드 개정 4: …` → `카드 개정 4: …`. 첫 ' — ' 앞에 트랙 이름이나 '1저자' 가 있을 때만 뗀다.
    그 밖의 제목은 그대로 둔다 (뜻이 든 말을 지우지 않는다)."""
    head, sep, rest = str(title or "").partition(" — ")
    if sep and rest.strip() and ("1저자" in head or (name and head.startswith(name))):
        return rest.strip()
    return str(title or "")


def _in_scope(d: dict, scopes) -> bool:
    sc = str(d.get("scope") or "")
    return bool(sc) and any(sc.startswith(s) for s in scopes)


def track_of(d: dict, root=None) -> dict:
    """결정 하나가 속한 트랙 (단계표 줄) — 단계표가 이름을 댄 마감이거나 scope 앞머리가 맞는 첫 트랙. 없으면 {}."""
    for t in ledger(root)["tracks"]:
        if d.get("id") in (t.get("closings") or ()) or _in_scope(d, t.get("scopes") or ()):
            return t
    return {}


def count_live(t: dict, root=None) -> int:
    """이 트랙의 살아 있는 (active) 결정 수 — scope 앞머리로 세고, 단계표가 이름을 댄 마감 결정도 같이 센다."""
    # `tracks()` 가 돌려준 줄이면 closings 가 {id, …} 로 풀려 있고, 원장 줄 그대로면 글자다 — 둘 다 받는다.
    names = {c.get("id") if isinstance(c, dict) else c for c in t.get("closings") or ()}
    return sum(1 for i, d in raw_decisions(root).items() if C.decision_state(d) == "active"
               and (i in names or _in_scope(d, t.get("scopes") or ())))


def decisions_in(scopes, root=None, extra_ids=(), name="") -> dict:
    """여러 scope 앞머리의 결정을 한 번에 — `decisions_view.decisions_by_scope` 를 앞머리마다 부르고 겹친 것은 하나로.

    `date` 는 비준한 날 (KST) 로 바꿔 준다. 마감 (closure) 이 먼저, 그 안에서 새것이 위."""
    live, folded, raw = {}, {}, raw_decisions(root)
    for s in scopes or ():
        r = V.decisions_by_scope(s, root=root)
        live.update({x["id"]: x for x in r["live"]})
        folded.update({x["id"]: x for x in r["folded"]})
    if extra_ids:
        r = V.decisions_by_scope("", extra_ids=extra_ids, root=root)
        live.update({x["id"]: x for x in r["live"]})
        folded.update({x["id"]: x for x in r["folded"]})
    for pool in (live, folded):
        for k, x in pool.items():
            x["date"] = ratified_on(raw.get(k) or {"id": k}) or x["date"]
            x["short"] = short_title(x["title"], name)
    key = lambda x: (x["date"], x["id"] or "")                     # noqa: E731
    out = sorted(live.values(), key=key, reverse=True)
    out.sort(key=lambda x: 0 if x["kind"] == "closure" else 1)      # 정렬이 안정이라 날짜 차례는 그대로다
    return {"live": out, "folded": sorted(folded.values(), key=key, reverse=True)}


# ── 기록의 문장 ───────────────────────────────────────────────────────────────
def record_text(path, at, root=None) -> str:
    """JSON 기록에서 문장 하나를 **글자 그대로** 꺼낸다. 못 찾으면 "" (화면은 '기록에서 못 찾았다' 를 적는다).

    `at` = 열쇠의 길. 글자면 그 글자로 **시작하는** 열쇠 (정확히 같은 것이 있으면 그것 · 둘 이상 걸리면 못 찾은 것으로 친다),
    숫자면 목록의 몇째. 화면이 확정 문장을 옮겨 적지 않게 하려고 있다 — 기록이 바뀌면 화면도 바뀐다."""
    try:
        cur = json.loads((_base(root) / str(path)).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ""
    for k in at or ():
        if isinstance(cur, dict):
            hit = [str(k)] if str(k) in cur else [x for x in cur if str(x).startswith(str(k))]
            if len(hit) != 1:
                return ""
            cur = cur[hit[0]]
        elif isinstance(cur, list) and isinstance(k, int) and 0 <= k < len(cur):
            cur = cur[k]
        else:
            return ""
    return cur.strip() if isinstance(cur, str) else ""


# ── 마감 기록 ─────────────────────────────────────────────────────────────────
_CLOSED: dict = {}


def _closed_index(root=None) -> dict:
    """`db/properties/*closed*.json` 을 결정 id 로 찾는 표 — {결정 id: 경로}. 파일 목록이나 고친 때가 바뀌면 다시 읽는다."""
    base = _base(root)
    files = sorted((base / "db/properties").glob("*closed*.json"))
    key = (str(base), tuple((f.name, f.stat().st_mtime_ns) for f in files))
    if _CLOSED.get("key") != key:
        out = {}
        for f in files:
            try:
                d = json.loads(f.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            i = d.get("decision") if isinstance(d, dict) else None
            if isinstance(i, str) and i.startswith("D-"):
                out.setdefault(i.split()[0], f"db/properties/{f.name}")
        _CLOSED.update(key=key, val=out)
    return _CLOSED["val"]


def closing_record(d: dict, root=None) -> str:
    """마감 결정의 기록 파일. 결정이 가리킨 것 가운데 이름에 'closed' 가 든 JSON 이 먼저, 없으면 기록 쪽의 `decision` 칸으로 찾는다."""
    for x in [d.get("closure_file"), d.get("record"), d.get("card")] + list(d.get("evidence") or ()):
        rel = str(x or "").split(" ")[0]
        if "closed" in rel and rel.endswith(".json") and (_base(root) / rel).is_file():
            return rel
    return _closed_index(root).get(str(d.get("id") or ""), "")


def allowed_sentences(rel, root=None) -> list:
    """마감 기록의 '허용 서술' 을 글자 그대로 — 목록이든 이름 붙은 표든 문장만 꺼낸다 (⚠ 로 시작하는 읽는 법은 뺀다)."""
    try:
        d = json.loads((_base(root) / str(rel)).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    v = next((d[k] for k in d if re.match(r"(2_)?허용_서술", str(k))), None)
    if isinstance(v, dict):
        v = [x for k, x in v.items() if not str(k).startswith("⚠")]
    return [str(x).strip() for x in ([v] if isinstance(v, str) else v or ()) if isinstance(x, str) and not x.startswith("⚠")]


def closings(since: str, extra_ids=(), root=None) -> list:
    """since (한국 날짜) 부터 비준한 살아 있는 마감 결정, 새것이 위 —
    [{id, title, date, record, sentences, axis}]. `axis` 는 단계표의 트랙이 댄 묶음 이름 (없으면 "")."""
    rows = []
    for i, d in raw_decisions(root).items():
        day = ratified_on(d)
        if d.get("kind") != "closure" or C.decision_state(d) != "active" or (day < since and i not in extra_ids):
            continue
        t = track_of(d, root)
        rec = closing_record(d, root)
        rows.append({"id": i, "title": short_title(d.get("title") or i, t.get("name") or ""), "date": day, "record": rec,
                     "sentences": allowed_sentences(rec, root) if rec else [], "axis": t.get("axis") or ""})
    rows.sort(key=lambda r: (r["date"], r["id"]), reverse=True)
    return rows


# ── 단계표 ────────────────────────────────────────────────────────────────────
def ledger(root=None) -> dict:
    """단계표 원본. 못 읽으면 {"tracks": [], "error": 까닭} — 화면이 빈 표 대신 까닭을 적는다."""
    try:
        doc = json.loads((_base(root) / LEDGER_REL).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return {"tracks": [], "error": f"{LEDGER_REL} 을 못 읽었다 ({type(e).__name__})"}
    doc.setdefault("tracks", [])
    doc["error"] = ""
    return doc


def _label(doc: dict, state: str) -> tuple[str, str]:
    cls, word = STATES.get(state, ("b-todo", state or "—"))
    return cls, (doc.get("상태_말") or {}).get(state, word)


def behind(t: dict, root=None) -> list:
    """단계표의 이 트랙이 다른 기록보다 낡았으면 그 까닭들. 비어 있으면 낡지 않은 것이다.

    '낡음' = 허브 문서의 고친 날이나 그 트랙 결정의 비준 날이 단계표의 `updated` 보다 뒤."""
    out, mine = [], str(t.get("updated") or "")
    hub = front_matter(t["hub"], root).get("updated", "") if t.get("hub") else ""
    if _DATE.fullmatch(hub or "") and hub > mine:
        out.append(f"허브 문서를 {hub} 에 고쳤다")
    newest = max((ratified_on(d) for d in raw_decisions(root).values()
                  if C.decision_state(d) == "active" and _in_scope(d, t.get("scopes") or ())), default="")
    if newest > mine:
        out.append(f"{newest} 에 비준한 결정이 있다")
    return out


def now_rows(t: dict, now: dict) -> list:
    """지금 한 장의 '도는 계산' 가운데 이 트랙의 말 (`now_words`) 이 든 줄."""
    words = [w for w in (t.get("now_words") or ()) if w]
    return [r for r in now.get("running", ()) if any(w in r["now"] or w in r["after"] for w in words)]


def tracks(root=None) -> list:
    """단계표의 트랙 전부 — 배지 · 마감 결정 · 낡음까지 붙여서. 차례는 STATE_ORDER, 그 안에서는 원장에 적힌 차례."""
    doc, raw, out = ledger(root), raw_decisions(root), []
    for t in doc["tracks"]:
        cls, word = _label(doc, t.get("state"))
        stages = []
        for s in t.get("stages") or ():
            c, w = _label(doc, s.get("state"))
            stages.append({**s, "cls": c, "word": w,
                           "quotes": [record_text(q.get("path"), q.get("at"), root) for q in s.get("quote") or ()]})
        closings = [{"id": i, "title": (raw.get(i) or {}).get("title") or i, "date": ratified_on(raw.get(i) or {"id": i}),
                     "record": (raw.get(i) or {}).get("card")} for i in t.get("closings") or ()]
        out.append({**t, "cls": cls, "word": word, "stages": stages, "closings": closings, "behind": behind(t, root)})
    rank = {s: i for i, s in enumerate(STATE_ORDER)}
    out.sort(key=lambda t: rank.get(t.get("state"), len(rank)))
    return out


def track(slug: str, root=None):
    return next((t for t in tracks(root) if t.get("slug") == slug), None)


def track_at(url: str, root=None):
    """이 주소를 쓰는 트랙 (조성 · 캠페인 화면이 자기 줄을 찾을 때). 없으면 None."""
    return next((t for t in tracks(root) if t.get("url") == url), None)


def merged_decisions(base: dict, t, root=None) -> dict:
    """조성 이름으로 모은 결정 (`decisions_view.decisions_for`) 에 그 트랙의 scope 로 모은 것을 더한다 — 겹치면 하나.

    왜: 마감 결정의 `applies_to.systems` 가 `lpscl16_b2o3_modelc10` 처럼 조성 이름과 다르면 조성 화면에서 조용히 빠졌다
    (2026-12-28 — B 자리 마감이 B₂O₃ 화면에 없었다). 마감이 먼저, 그 안에서 새것이 위다. 비교용 `n_global` 은 그대로 둔다."""
    raw, name = raw_decisions(root), (t or {}).get("name") or ""
    more = decisions_in((t or {}).get("scopes") or (), root,
                        [c.get("id") if isinstance(c, dict) else c for c in (t or {}).get("closings") or ()], name)
    out = {}
    for pool in ("live", "folded"):
        rows = {x["id"]: {**x, "date": ratified_on(raw.get(x["id"]) or {"id": x["id"]}) or x["date"],
                          "short": short_title(x["title"], name)} for x in base.get(pool) or ()}
        rows.update({x["id"]: x for x in more[pool]})
        rows = sorted(rows.values(), key=lambda x: (x["date"], x["id"] or ""), reverse=True)
        rows.sort(key=lambda x: 0 if (x["kind"] == "closure" and pool == "live") else 1)
        out[pool] = rows
    return {**base, **out}


# ── 카드의 '말할 수 있는 것' ──────────────────────────────────────────────────
def _as_list(x) -> list:
    if x is None or x == "":
        return []
    return [str(i) for i in x] if isinstance(x, (list, tuple)) else [str(x)]


def claims(rel, root=None) -> dict:
    """보고량 카드의 '나오면 말할 수 있는 것 / 나와도 말하지 않을 것' → {can, cannot}. 카드마다 키 꼴이 둘이라 둘 다 본다."""
    if not rel:
        return {"can": [], "cannot": []}
    try:
        d = json.loads((_base(root) / str(rel)).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"can": [], "cannot": []}
    inner = d.get("5_무엇을_주장할_것인가")
    if isinstance(inner, dict):
        return {"can": _as_list(inner.get("나오면_말할_수_있는_것")), "cannot": _as_list(inner.get("나와도_말하지_않을_것"))}
    can = next((d[k] for k in d if str(k).startswith("5a_")), None)
    no = next((d[k] for k in d if str(k).startswith("5b_")), None)
    return {"can": _as_list(can), "cannot": _as_list(no)}


# ── 도구가 찍은 판정 파일 ─────────────────────────────────────────────────────
_V_ROW = re.compile(r"^\s*\[(통과|벗어남|참고 ⚠|참고)\]\s*(.*)$")
_V_CLS = {"통과": "ok", "벗어남": "err", "참고 ⚠": "warn", "참고": "b-todo"}


def verdict_rows(rel, root=None) -> dict:
    """`VERDICT_*.txt` → {ok, why, rel, rows: [{mark, cls, name, value}], verdict}.

    줄 꼴: `  [통과] ① 첫 껍질의 물 수 — 기체 6 · … (기준 …)`. 처음의 ' — ' 하나로만 이름과 값을 가른다.
    ⛔ 판정을 다시 하지 않는다 — 표시 ([통과] · [벗어남]) 는 그 도구가 계산한 기계에서 찍은 글이다."""
    out = {"ok": False, "why": "", "rel": rel, "rows": [], "verdict": ""}
    try:
        text = (_base(root) / str(rel)).read_text(encoding="utf-8")
    except OSError as e:
        out["why"] = f"파일 없음 ({type(e).__name__})"
        return out
    for line in text.split("\n"):
        m = _V_ROW.match(line)
        if m:
            name, _, value = m.group(2).strip().partition(" — ")
            out["rows"].append({"mark": m.group(1), "cls": _V_CLS[m.group(1)], "name": name.strip(), "value": value.strip()})
        elif line.strip().startswith("판정:"):
            out["verdict"] = line.strip()[3:].strip()
    out["ok"] = bool(out["rows"]) and bool(out["verdict"])
    if not out["ok"]:
        out["why"] = "판정 줄을 못 읽었다"
    return out


# ── 날짜 페이지의 그림 ────────────────────────────────────────────────────────
def picture(rel, name, root=None) -> str:
    """날짜 페이지에서 `<!-- zn_draw:이름 --> … <!-- /zn_draw -->` 사이의 그림 (도구가 그린 SVG) 을 그대로 꺼낸다.

    그림을 화면에 베껴 두지 않으려고 이렇게 한다 — 페이지의 그림을 다시 그리면 화면도 같이 바뀐다.
    스크립트나 바깥 주소가 든 덩어리는 내지 않는다 (빈 글). ⛔ 그림의 값이 맞는지는 보지 않는다 (`zn_draw.py check` 몫)."""
    try:
        text = (_base(root) / str(rel)).read_text(encoding="utf-8")
    except OSError:
        return ""
    m = re.search(r"<!-- zn_draw:" + re.escape(name) + r" -->\s*(.*?)\s*<!-- /zn_draw -->", text, re.S)
    if not m or re.search(r"<script|<iframe|\son\w+=|https?://|javascript:", m.group(1), re.I):
        return ""
    return m.group(1)


# ── 문헌 ──────────────────────────────────────────────────────────────────────
def basis_items(prefix: str, root=None) -> list:
    """근거 지도 (`db/governance/method_basis.json`) 에서 id 가 prefix 로 시작하는 줄 — [{id, what, ours, verdict}]."""
    try:
        d = json.loads((_base(root) / "db/governance/method_basis.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return [{k: i.get(k) or "" for k in ("id", "what", "ours", "verdict")} for i in d.get("items", ())
            if str(i.get("id") or "").startswith(prefix)]


def topic_papers(topic: str, root=None) -> int:
    """`litdb/topics.json` 에서 이 주제가 달렸고 digest 가 실제로 있는 논문 수 — /literature 의 칩 숫자와 같은 뜻이다."""
    base = _base(root) / "litdb"
    try:
        d = json.loads((base / "topics.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0
    return sum(1 for slug, e in d.items() if isinstance(e, dict) and not slug.startswith("_")
               and topic in (e.get("topics") or ()) and (base / "papers" / f"{slug}.md").is_file())


# ── 검사 — kb 검사와 시험이 같이 쓴다 ─────────────────────────────────────────
def check(root=None) -> tuple[list, list]:
    """단계표의 (오류, 경고). 오류 = 깨진 경로 · 모르는 상태 · 겹친 이름 · 죽은 결정 · 못 찾는 문장. 경고 = 다른 기록보다 낡음."""
    base, err, warn = _base(root), [], []
    doc = ledger(root)
    if doc["error"]:
        return [doc["error"]], warn
    raw = raw_decisions(root)
    seen_slug, seen_url = set(), set()
    for t in doc["tracks"]:
        who = f"{LEDGER_REL} [{t.get('slug')}]"
        for key, seen in (("slug", seen_slug), ("url", seen_url)):
            v = t.get(key)
            if not v or v in seen:
                err.append(f"{who}: {key} 가 비었거나 겹친다 ({v})")
            seen.add(v)
        for key in ("name", "first_author", "question", "state_text"):
            if not str(t.get(key) or "").strip():
                err.append(f"{who}: {key} 가 비었다")
        for s in [t] + list(t.get("stages") or ()):
            if s.get("state") not in STATES:
                err.append(f"{who}: 모르는 상태 {s.get('state')!r}")
        if not _DATE.fullmatch(str(t.get("updated") or "")):
            err.append(f"{who}: updated 가 날짜가 아니다")
        paths = [t.get("hub"), t.get("card")] + [s.get("record") for s in t.get("stages") or ()]
        paths += [v.get("file") for v in t.get("verdicts") or ()]
        paths += [f.get(k) for f in t.get("figures") or () for k in ("png", "csv")]
        err += [f"{who}: 깨진 경로 — {p}" for p in paths if p and not (base / p).exists()]
        for s in t.get("stages") or ():
            for q in s.get("quote") or ():
                if not record_text(q.get("path"), q.get("at"), root):
                    err.append(f"{who}: 기록에서 문장을 못 찾는다 — {q.get('path')} {q.get('at')}")
        for i in t.get("closings") or ():
            if i not in raw or C.decision_state(raw[i]) != "active":
                err.append(f"{who}: 마감 결정이 살아 있지 않다 — {i}")
        warn += [f"{who}: 단계표가 낡았다 — {why}" for why in behind(t, root)]
    return err, warn
