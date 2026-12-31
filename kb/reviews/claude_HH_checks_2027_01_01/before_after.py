"""같은 가짜 기록을 Zn 판독 도구에 넣고 무엇이라고 답하는지 적는다 — 옛 도구 (커밋 70d169ffa 까지) 와 새 도구를 나란히 보려고.
쓰는 법: python3 -B before_after.py <tools/zn 에 고친 사본이 든 폴더> [--json 파일]      (폴더 = reading_fixes.py shadow 가 만든 것)
값은 다 지어낸 것이다. 리뷰어의 코드는 쓰지 않았다. 이 프로그램이 못 하는 것: 고친 도구가 다 맞다는 증명 — 여기 있는 것은 두 리뷰어가 든 경우 가운데 스무 가지뿐이고, 나머지는 도구마다의 --selftest 에 있다."""
import contextlib, copy, io, json, math, os, re, subprocess, sys, tempfile
T = os.path.abspath(sys.argv[1]); Z_ = os.path.join(T, "tools/zn"); L_ = os.path.join(Z_, "lines"); sys.path[:0] = [Z_, L_]; os.chdir(T)
import zn_bind as B, zn_chain as C, zn_draw as D, zn_esp as Z, zn_iodine as I, zn_rank as R, zn_rules as Q      # noqa: E401,E402
NEW = hasattr(Q, "fell"); EV = 27.211386245988; TMP = tempfile.mkdtemp(prefix="hh_"); OUT = []
ALL = {"PAA –COO⁻": -0.4, "PAA –COOH": 0.0, "PVDF": 0.4, "셀룰로스": 0.2}
WH = os.path.join(TMP, "where.json"); json.dump({k: "—" for k in ("NEXT", *(a + b for a in "ST" for b in "23456"))}, open(WH, "w"))
STOP = (Q.Refuse, SystemExit, *{getattr(m, "Refuse", Q.Refuse) for m in (B, C, D, Z, I, R)})


def case(who, what, fn):
    """fn() 의 답 (글) 을 적는다. 멈추면 까닭의 첫머리."""
    b = io.StringIO()
    try:
        with contextlib.redirect_stdout(b), contextlib.redirect_stderr(b):
            a = fn()
    except STOP as e:
        a = "멈춘다: " + " ".join(str(e).split())[:150]
    except Exception as e:                                                # noqa: BLE001 — 옛 도구가 어디서 넘어지는지도 답이다
        a = f"오류로 넘어진다 ({type(e).__name__})"
    OUT.append({"번호": len(OUT) + 1, "지적": who, "넣은 것": what, "답": a})


def page(tool, doc, *more, pics=None):
    """판독 → 페이지의 글 (없으면 '')."""
    f, o = os.path.join(TMP, "r.json"), os.path.join(TMP, "p.html"); json.dump(doc, open(f, "w", encoding="utf-8"), ensure_ascii=False)
    if os.path.exists(o):
        os.remove(o)
    p = subprocess.run([sys.executable, "-B", os.path.join(L_, tool), f, o, "2026-01-01", "--day", "6", "--where", WH, *more], capture_output=True, text=True)
    t = open(o, encoding="utf-8").read() if os.path.exists(o) else ""
    return re.sub(r"\s+", " ", re.sub("<[^>]+>", "", t[t.index("<body"):])) if t else "멈춘다: " + " ".join((p.stderr + p.stdout).split())[:150]


def find(t, *pats):
    """글에서 찾는 문장이 있으면 그 문장, 없으면 '그 문장이 없다'. 멈췄으면 멈춘 까닭."""
    if t.startswith("멈춘다"):
        return t
    for p in pats:
        if m := re.search(p, t):
            return "페이지에 적는다: " + m[0].strip()
    return "페이지에 그 문장이 없다"


def rank(change=None, **k):
    """3 단계의 지어낸 판독 (새 도구에서는 확정까지)."""
    if NEW:
        return R.toy_closed(change, **k)
    d = R.toy(**k); change and change(d); return d


pr = lambda d, a, b: next(p for p in d["순서"] if {p["앞"], p["뒤"]} == {a, b})
WIN = r"PAA (?:는 –COO⁻ 든 –COOH 든 PVDF 보다 유리하다|로 바꾸는 것이 PVDF 로 바꾸는 것보다 유리하다\. –COO⁻ 든 –COOH 든 같다)"

# ── 2 단계 · 함께 쓰는 규칙
AWAY = "꼴이 바뀜 (i3 → i3_away)"; assert C.away(AWAY)


def half_gone():
    r = {"종": "i3_paa3rr_h", "답": None, "값": {}, "고른_것": {"opt": {"이완": {"A": ["A1"], "B": ["B1"]}, "진동": {}, "묶음의_최저_G": {}}}, "버린_것": {"opt A1": AWAY}, "남은_구조": {}}
    return "‘떨어졌다’ 로 친다 " + str({k: v for k, v in Q.census(r, C.away).items() if v}) if C.one(r, "세트", 240, "봉인")["떨어짐"] else "떨어졌다고 안 친다"
case("Codex P0-2 · agy P0-5", "이완한 구조 둘 가운데 하나는 떨어졌고 하나는 기록이 없다", half_gone)
def no_sets():
    f = os.path.join(TMP, "e.json"); json.dump(Q.close({"말": "x"}, "시험", {}), open(f, "w", encoding="utf-8"), ensure_ascii=False); Q.accept(f, "시험"); return "확정 기록으로 받는다"
case("Codex P1-3 · agy P0-9", "세트의 봉인이 하나도 안 적힌 확정 기록", no_sets)

# ── 3 단계
def voided():
    d = rank(five=ALL)
    d.setdefault("확정", {"무엇": R.KIND}); d["무효"] = {"까닭": "다시 읽었더니 덜 모였다", "앞의_확정": d.pop("확정")}; return find(page("order_page.py", d), WIN)
case("Codex P0-3 · agy P0-1", "못 쓰게 된 (무효) 3 단계 기록으로 페이지를 짓는다", voided)
case("Codex P0-4 · agy P0-2", "PAA 의 두 배열 가운데 하나는 여섯째 확인이 남았고 하나는 갈리지 않는다", lambda: "말 = " + pr(rank(acid=dict(e=0.284, other=0.025)), "PAA –COOH", "PVDF")["말"])
case("Codex P0-4", "같은 기록의 페이지", lambda: find(page("order_page.py", rank(acid=dict(e=0.284, other=0.025))), r"[^.]*–COOH[^.]*0\.\d+ eV 유리하[^.]*\."))
def joint_ties():
    d = R.toy(five=ALL); v = d["값_Eh"]; e = lambda n: v[n]["E"]
    t = {"zn_paa3rr_h": [e("zn_paa3rr_h") + 0.16 / EV], "paa3rr_h": [e("paa3rr_h") - 0.16 / EV]}
    return "말 = " + R.compare(v, "paa3rr_h", "pvdf", d["황산_이온"], {n: [(0.0, x[0], "B1")] for n, x in t.items()} if NEW else t)["말"]
case("Codex P0-4 · agy P0-4", "자유 에너지가 똑같은 다른 구조가 두 종에 있고, 함께 바꾸면 부호가 뒤집힌다", joint_ties)
case("agy P0-7", "PAA 의 배열 하나가 이완에서 떨어졌다", lambda: find(page("order_page.py", rank(five=ALL, gone=("paa3rr_h",))), WIN, r"[^.]*배열의 –COOH 로 바꾸는 것이[^.]*\.[^.]*\."))
def mixed():
    return find(page("order_page.py", rank(lambda d: d["바인더"]["PVDF"]["떨어짐"]["pvdf"].update({"떨어진_것": 5, "다른_꼴": 4, "실패": 3}), five=ALL, gone=("pvdf",))), r"[^.]*안정한 첫 배위권 구조를 찾지 못했다")
case("agy P0-5", "PVDF: 다섯은 떨어졌고 넷은 다른 모양이 되고 셋은 계산이 실패했다", mixed)
def nan():
    v = {n: {"E": -1.0 / EV if n.startswith("coo_w5") else 0.0, "G": -1.0 / EV if n.startswith("coo_w5") else 0.0, "반지름E": -1.0 / EV if n.startswith("coo_w5") else 0.0, "혼성E": -1.0 / EV if n.startswith("coo_w5") else 0.0, "폭": 0.01} for p in B.PAIR.values() for s in p[:2] for n in s}
    v["coo_w5_out1"]["E"] = math.nan; return "말 = " + B.versus(v, {"옮길_두_끝_eV": []}, {} if NEW else ())["말"]
case("Codex P1-4 · agy P0-6", "–COO⁻ 짝의 에너지 하나가 수가 아니다 (NaN)", nan)
def dots():
    # 맨 위의 점은 범례라 세지 않는다
    d = rank(five={**ALL, "PVDF": None}); w = os.path.join(TMP, "w", "db", "properties"); os.makedirs(w, exist_ok=True); json.dump(d, open(os.path.join(w, "zn_step3_reading_2026_01_01.json"), "w", encoding="utf-8"), ensure_ascii=False)
    s = D.fig_against(where=w); n = sum(float(re.search(r' cy="([\d.]+)"', x)[1]) > 20 for x in re.findall(r"<circle[^>]*fill=\"#0d9488\"[^>]*>", s)); said = {p["말"] for p in d["순서"] if "PVDF" in (p["앞"], p["뒤"])}
    return f"판정은 {' · '.join(sorted(said))} 인데, 그림에서 '확인을 다 넘었다' 는 채운 점이 {n} 개다"
case("agy P0-8 · Q8", "여섯째 확인의 모양이 PVDF 에서 안 남아 세 짝이 다 갈리지 않는다", dots)

# ── 6 단계
def shifted():
    b = {"E": -0.49, "G": -0.60, "혼성E": -0.49, "반지름E": -0.49, "폭": 0.02, "폭들": [0.01, 0.01], "같은_ΔE": [-0.47], "수": {}, "갈라진_것": 0}
    return "말 = " + (I.word(b, "paa3rr_m", "i2", {"i2_paa3rr_m": [(0.0, 0.0, "B1")]}) if NEW else I.word(b, "paa3rr_m", "i2"))["말"]
case("Codex P0-5 · agy P0-4", "I₂ 와 –COO⁻: −0.49 eV, 자유 에너지가 똑같은 다른 구조는 −0.47 eV (0.38 eV 덜어 내면 문턱 0.10 을 못 넘는다)", shifted)
def sign():
    k = lambda e, g: {"E": e / EV, "G": g / EV, "혼성E": e / EV, "반지름E": e / EV, "폭": 0.01, "수": {}, "갈라진_것": 0, "요오드": {}}
    v = {"cell": {**k(-50.0, -50.0), "같은_E": [-50.20 / EV]}, "i3": {**k(-100.0, -100.0), "폭": 0.0}, "i3_cell": k(-150.25, -150.60)}; b = I.bind(v, "i3", "cell")
    return "말 = " + (I.word(b, "cell", "i3", {"cell": [(0.0, 0.0, "B1")]}) if NEW else I.word(b, "cell", "i3"))["말"] + ("" if NEW else f" (다른 구조를 고르면 −0.05 인데 {b['같은_ΔE'][0]:+.2f} 로 셈한다)")
case("agy P0-4", "I₃⁻ 와 셀룰로스: −0.25 eV, 토막의 다른 구조를 고르면 −0.05 eV", sign)
case("agy P0-5", "요오드가 토막의 탄소와 2.10 Å (공유 결합 거리) 로 붙었다", lambda: "꼴 = " + str(I.shape([("C", [0.0, 0.0, 0.0]), ("F", [0.0, 0.0, -9.0]), ("I", [2.10, 0.0, 0.0]), ("I", [4.80, 0.0, 0.0])])))

# ── 5 단계
def highest():
    d = Z.toy_closed(hydroxyl=(-42.0, -43.0, -41.0)) if NEW else Q.close(Z.toy(hydroxyl=(-42.0, -43.0, -41.0)), Z.KIND, {next(iter(Q.CHAIN_SETS)): Q.seal_of(next(iter(Q.CHAIN_SETS)))})
    m = os.path.join(TMP, "maps")
    if NEW:
        Z.toy_maps(m, d)
    else:
        import base64
        os.makedirs(m)
        for n in ("pvdf", "paa_h", "cell", "paa_m", "bar_0", "bar_-1"):
            open(os.path.join(m, n + ".png"), "wb").write(base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="))
    p = page("esp_page.py", d, "--maps", m); b = re.search(r"[^.]*가장 음인 곳은 견주는 자리가 아니라[^.]*\.", p); return find(p, r"견주는 두 자리의 값은[^.]*\.", r"가장 음인 값은[^.]*\.") + (b[0] if b else "")
case("agy P0-14", "PAA 에서 O–H 의 산소 (−42) 가 C=O 의 산소 (−35) 보다 더 음이다", highest)

# ── 4 단계
def first():
    r = os.path.join(T, "db/properties/zn_step4_reading_2026_12_31.json"); o = os.path.join(TMP, "s4.html"); p = subprocess.run([sys.executable, "-B", os.path.join(L_, "strip_page.py"), r, o, "2026-01-01", "--day", "4", "--where", WH], capture_output=True, text=True)
    t = re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", open(o, encoding="utf-8").read())) if os.path.exists(o) else "멈춘다: " + (p.stderr + p.stdout)[-150:]
    a = find(t, r"용매 모형에 따라 부호가 바뀌어 방향을 정할 수 없었다", r"–COO⁻ 가 붙어 있으면 첫 물이 더 쉽게 떨어지는지는 가르지 못했다[^.]*\.[^.]*\."); b = find(t, r"토막으로 첫 물만 한 번 더 확인한다", r"이 물음은 여기서 멈춘다")
    return a + " / " + b.replace("페이지에 적는다: ", "")
case("agy P0-15", "이미 읽은 4 단계 기록 (반지름을 바꾸면 부호가 바뀐다)", first)

if __name__ == "__main__":
    for x in OUT:
        print(f"{x['번호']:2d} [{x['지적']}] {x['넣은 것']}\n     → {x['답']}")
    if "--json" in sys.argv:
        json.dump(OUT, open(sys.argv[sys.argv.index("--json") + 1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
