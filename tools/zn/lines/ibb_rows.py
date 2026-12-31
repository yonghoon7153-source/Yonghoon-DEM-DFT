# 봉인한 세트 하나를 ibb 의 표 (tools/zn/zn3_ibb.sh) 에 줄로 더하고 문서를 맞춘다.  python3 ibb_rows.py <사본> <설정.json>  ·  python3 ibb_rows.py --selftest
# 설정: {"세트": "zn_step6a_…", "날짜": "YYYY-MM-DD", "제목": "요오드 앞 묶음", "말": "문서에 넣을 한 문단", "읽는_법": "…", "잡": [{"글자": "g", "줄": 2, "종": ["i3_zn_paa3rr_m", …], "말": "…", "어림": "35"}, …]}
# 하는 일: 표에 줄 더하기 → 도구와 세트의 지문 더하기 → 문서의 제목 · 표 · 문단 · 올리는 곳 · 읽는 법 → 지문 다시 적기 (test_zn3_ibb.py --repin). 그다음은 python3 tools/zn/test_zn3_ibb.py.
# 더하는 줄 하나: Zn 의 잡은 같은 줄에 있는 소듐의 잡 (sib_a … l) 이 끝난 뒤에 시작한다. 모르는 이름의 소듐 잡은 줄과 상관없이 다 기다린다 (두 묶음을 합쳐 마흔 칸 — 소듐 쪽은 모르는 Zn 잡을 다 기다리므로 서로 막히지 않는다: 낼 때 큐에 있던 것만 기다린다).
# ⛔ 못 하는 것: 세트를 짓지 않는다 · 도는 잡을 모른다 (있는 줄은 그대로 두고 더하기만 한다 — 같은 글자나 같은 세트가 있으면 멈춘다) · 비준을 대신하지 않는다 (ibb 의 줄이 붙을 때마다 그 단계의 도구가 본다).
import json, os, re, shutil, subprocess, sys, tempfile


def selftest():
    """임시 사본에 지어낸 세트를 두고: 줄이 제대로 더해지는지 · 틀린 설정이면 아무것도 안 고치고 멈추는지."""
    here = os.path.dirname(os.path.abspath(__file__)); repo = os.path.dirname(os.path.dirname(os.path.dirname(here))); T = tempfile.mkdtemp(prefix="ibb_rows_"); ok = bad = 0
    SH, DOC, NEW = "tools/zn/zn3_ibb.sh", "kb/projects/zn_step3_ibb_line_2026_12_29.md", "zn_step6a_2099_01_05"

    def chk(c, m):
        nonlocal ok, bad
        ok += bool(c); bad += not c; print(("  ⭕ " if c else "  ⛔ ") + m)
    try:
        shutil.copytree(os.path.join(repo, "tools/zn"), T + "/tools/zn", ignore=shutil.ignore_patterns("__pycache__")); shutil.copytree(os.path.join(repo, "tools/sdcp"), T + "/tools/sdcp", ignore=shutil.ignore_patterns("__pycache__"))
        os.makedirs(T + "/kb/projects"); shutil.copy(os.path.join(repo, DOC), T + "/kb/projects"); os.makedirs(T + f"/db/inputs/{NEW}"); os.makedirs(T + "/db/inputs/zn_step6a_2099_01_06")
        for x in sorted(os.listdir(os.path.join(repo, "db/inputs"))):
            if x.startswith("zn_") and "_2099_" not in x:
                os.symlink(os.path.join(repo, "db/inputs", x), T + "/db/inputs/" + x)
        for x in ("db/properties", "db/governance"):
            os.symlink(os.path.join(repo, x), os.path.join(T, x))
        json.dump({"species": [{"name": n} for n in ("i2", "i3", "x1", "x2", "x3")]}, open(T + f"/db/inputs/{NEW}/FUNNEL.json", "w")); open(T + f"/db/inputs/{NEW}/SHA256SUMS", "w").write("seal\n")
        g = lambda p: open(os.path.join(T, p), encoding="utf-8").read(); s0, d0 = g(SH), g(DOC); R0 = re.search(r'^T="(.*?)"$', s0, re.S | re.M)[1].split("\n"); a = chr(ord(R0[-1][0]) + 1); b = chr(ord(a) + 1)
        good = {"세트": NEW, "날짜": "2099-01-05", "제목": "시험 묶음", "말": "시험이에요.", "읽는_법": "python3 읽기", "잡": [{"글자": a, "줄": 2, "종": ["i2", "x1", "x2"], "말": "하나", "어림": "3"}, {"글자": b, "줄": 1, "종": ["i3", "x3"], "말": "둘", "어림": "4"}]}

        def go(**kw):
            json.dump({**good, **kw}, open(T + "/cfg.json", "w"), ensure_ascii=False); q = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), T, T + "/cfg.json"], capture_output=True, text=True); return q.returncode, q.stdout + q.stderr
        J = good["잡"]
        for m, kw in (("세트에 없는 종이 있으면", {"잡": [{**J[0], "종": ["i2", "x1", "x2", "x9"]}, J[1]]}), ("맡지 않은 종이 남으면", {"잡": [J[0], {**J[1], "종": ["i3"]}]}), ("두 잡이 같은 종을 맡으면", {"잡": [J[0], {**J[1], "종": ["i3", "x2", "x3"]}]}), ("세트의 차례와 다르면", {"잡": [{**J[0], "종": ["x1", "i2", "x2"]}, J[1]]}),
                      ("다음 글자가 아니면", {"잡": [{**J[0], "글자": b}, {**J[1], "글자": a}]}), ("있는 글자를 또 쓰면", {"잡": [{**J[0], "글자": R0[0][0]}, J[1]]}), ("줄이 셋째면", {"잡": [{**J[0], "줄": 3}, J[1]]}), ("모르는 단계의 세트면", {"세트": "zn_step9_2099_01_05"}),
                      ("봉인이 없으면", {"세트": "zn_step6a_2099_01_06"}), ("이 세트의 줄이 벌써 있으면", {"세트": os.path.basename(R0[0].split("|")[1])}), ("날짜의 꼴이 다르면", {"날짜": "01-05"})):
            r = go(**kw); chk(r[0] == 2 and "⛔" in r[1] and (g(SH), g(DOC)) == (s0, d0), f"⛔음성: {m} 아무것도 고치지 않고 멈춘다")
        r = go(); s, d = g(SH), g(DOC); R = re.search(r'^T="(.*?)"$', s, re.S | re.M)[1].split("\n"); P = dict(reversed(x.split("  ")) for x in re.search(r'^PINS="(.*?)"$', s, re.S | re.M)[1].split("\n")); sha = lambda p: __import__("hashlib").sha256(open(os.path.join(T, p), "rb").read()).hexdigest()
        chk(r[0] == 0 and R[:len(R0)] == R0 and R[len(R0):] == [f"{a}|db/inputs/{NEW}|i2 x1 x2|2|zn_iodine", f"{b}|db/inputs/{NEW}|i3 x3|1|zn_iodine"], "표: 있던 줄은 그대로 · 새 줄은 뒤에 (종 · 줄 · 도구)")
        L = [x.split("  ")[1] for x in re.search(r'^PINS="(.*?)"$', s, re.S | re.M)[1].split("\n")]; chk({f"tools/zn/{x}.py" for x in ("zn_iodine", "zn_chain", "zn_bind", "zn_strip", "zn_orca", "zn3_ibb")} | {f"db/inputs/{NEW}/SHA256SUMS"} <= set(L) and len(L) == len(set(L)) and all(sha(p) == h for p, h in P.items()), "지문: 그 도구가 부르는 것까지 목록에 한 번씩 들고 다 맞는다")
        chk(d.count(sha(SH)) == 1 and all(f"| zn3_{x} | {y} — " in d for x, y in ((a, "i2 · x1 · x2"), (b, "i3 · x3"))) and "시험 묶음 5)" in s and "**더한 5 종 — 시험 묶음 (01-05)**" in d and f"db/raw/{NEW}/ibb" in d and "python3 읽기" in d and "updated: 2099-01-05" in d, "문서: 붙이는 줄의 지문 · 표 · 문단 · 올리는 곳 · 읽는 법 · 날짜")
        chk(subprocess.run(["bash", "-n", os.path.join(T, SH)]).returncode == 0 and os.stat(os.path.join(T, SH)).st_mode & 0o777 == os.stat(os.path.join(repo, SH)).st_mode & 0o777, "스크립트: 문법 · 파일 권한이 그대로다"); chk(s.count("/^sib_/") == 1 and s0.count("/^sib_/") <= 1, "소듐의 잡을 기다리는 줄은 하나다"); r = go(); chk(r[0] == 2 and "벌써 있다" in r[1] and g(SH) == s, "⛔음성: 두 번 부르면 멈춘다")
    finally:
        shutil.rmtree(T, ignore_errors=True)
    print(f"  ibb_rows selftest: ⭕ {ok} · ⛔ {bad}"); return 1 if bad else 0


if "--selftest" in sys.argv:
    sys.exit(selftest())
D, CFG = sys.argv[1:3]; rd = lambda p: open(os.path.join(D, p), encoding="utf-8").read(); c = json.load(open(CFG, encoding="utf-8")); s, js = "db/inputs/" + c["세트"], c["잡"]
SH, DOC, TOOL = "tools/zn/zn3_ibb.sh", "kb/projects/zn_step3_ibb_line_2026_12_29.md", {"zn_step2": "zn_again", "zn_step3a": "zn_bind", "zn_step3b": "zn_rank", "zn_step3c": "zn_rank", "zn_step6": "zn_iodine"}
tool = next((v for k, v in TOOL.items() if c["세트"].startswith(k)), None); t, d = rd(SH), rd(DOC); T = re.search(r'^T="(.*?)"$', t, re.S | re.M)[1]; rows = [x.split("|") for x in T.split("\n")]


def must(ok, why):
    if not ok:
        print("⛔ " + why); sys.exit(2)


def put(p, x):
    p = os.path.join(D, p); open(p + ".new", "w", encoding="utf-8").write(x); os.chmod(p + ".new", os.stat(p).st_mode & 0o777); os.replace(p + ".new", p)


def once(x, a, b):
    must(x.count(a) == 1, f"고칠 자리가 하나가 아니다 ({x.count(a)}): {a[:60]}"); return x.replace(a, b)


must(tool and os.path.exists(os.path.join(D, s, "SHA256SUMS")), f"모르는 세트이거나 봉인이 없다: {c['세트']}")
must(re.fullmatch(r"\d{4}-\d\d-\d\d", c["날짜"]), "날짜는 YYYY-MM-DD")
order = [x["name"] for x in json.loads(rd(s + "/FUNNEL.json"))["species"]]; left = sorted(sum((j["종"] for j in js), [])); names = [j["글자"] for j in js]
must(left == sorted(order) and all(j["종"] == [n for n in order if n in j["종"]] for j in js), f"잡들의 종을 합친 것이 세트와 다르거나 차례가 다르다: {sorted(set(left) ^ set(order))}")
must(s not in {r[1] for r in rows}, "이 세트의 줄이 벌써 있다"); must(all(re.fullmatch("[a-z]", x) for x in names) and names == [chr(ord(rows[-1][0]) + 1 + i) for i in range(len(js))], f"글자는 {rows[-1][0]} 다음부터 차례로 쓴다")
must({str(j["줄"]) for j in js} <= {"1", "2"}, "줄은 1 이나 2 다 (한 번에 잡 둘 · 칸 마흔)")

need, todo = set(), [tool]                                                  # 그 도구가 부르는 우리 도구들 — 지문 목록에 있는 것만 ibb 로 간다
while todo:
    x = todo.pop()
    if x not in need:
        need.add(x); todo += [y for y in re.findall(r"^(?:import|from) (zn\w*)", rd(f"tools/zn/{x}.py"), re.M) if os.path.exists(os.path.join(D, f"tools/zn/{y}.py"))]
pins = re.search(r'^PINS="(.*?)"$', t, re.S | re.M)[1].split("\n"); have = {x.split("  ")[1] for x in pins}; zero = "0" * 64
i = next(k for k, x in enumerate(pins) if x.endswith("tools/zn/zn_strip.py")); new = [f"{zero}  tools/zn/{x}.py" for x in sorted(need) if f"tools/zn/{x}.py" not in have]
pins2 = pins[:i] + new + pins[i:] + [f"{zero}  {s}/SHA256SUMS"]
t = once(t, T, T + "".join(f"\n{j['글자']}|{s}|{' '.join(j['종'])}|{j['줄']}|{tool}" for j in js)); t = once(t, "\n".join(pins), "\n".join(pins2))
SIB = r"""  d=$d$(printf '%s\n' "$Q" | awk -v l="$(col $x 4)" '$1 ~ /^sib_/ && (index("abefij", substr($1, 5)) ? 1 : index("cdghkl", substr($1, 5)) ? 2 : l) == l { printf ":%s", $2 }')      # 같은 줄에 소듐의 잡 (a b e f i j = 1 · c d g h k l = 2 · 모르는 이름은 어느 줄이든) 이 있으면 그것까지 — 두 묶음을 합쳐 마흔 칸을 넘지 않게"""
if SIB not in t:                                                            # 기다릴 앞 잡에 소듐의 잡도 넣는다 (한 번만)
    a = "      # 같은 줄의 잡이 큐에 있으면 그것이 끝난 뒤에"; t = once(t, a, a + "\n" + SIB)
m = re.search(r"(?:Zn 배터리|3 단계) \((.*?)\) · 한 번에 잡 둘", t); must(m, "첫 화면의 글이 다르다"); t = once(t, m[0], f"Zn 배터리 ({m[1]} · {c['제목']} {len(order)}) · 한 번에 잡 둘")

last = f"| zn3_{rows[-1][0]} | "; k = d.index("\n", d.index(last)); d = d[:k] + "".join(f"\n| zn3_{j['글자']} | {' · '.join(j['종'])} — {j['말']} | {j['어림']} |" for j in js) + d[k:]
hub = "허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` · kgy"; d = once(d, hub, f"**더한 {len(order)} 종 — {c['제목']} ({c['날짜'][5:]})**: {c['말']} 세트는 `{s}`, 도구는 `tools/zn/{tool}.py` 예요.\n" + hub)
up = " 계산 노드의 이름도 가려요."; d = once(d, up, f" {c['제목']}은 `db/raw/{c['세트']}/ibb<잡>_<시각>`." + up)
end = "\n## 못 하는 것\n"; d = once(d, end, f"\n{c['제목']} ({'다 풀어서' if len(js) > 1 else '풀어서'} 한 번에 읽어요):\n\n```\npython3 tools/zn/zn_collect.py --unpack db/raw/{c['세트']}/<런> --to <새 폴더>          (잡마다)\n{c['읽는_법']}\n```\n" + end)
d = re.sub(r"^updated: .*$", "updated: " + c["날짜"], d, count=1, flags=re.M)
put(SH, t); put(DOC, d); print(f"표 {len(rows)} → {len(rows) + len(js)} 줄 · 지문 {len(pins)} → {len(pins2)}"); sys.stdout.flush()
sys.exit(subprocess.run([sys.executable, "-B", os.path.join(D, "tools/zn/test_zn3_ibb.py"), "--repin"]).returncode)
