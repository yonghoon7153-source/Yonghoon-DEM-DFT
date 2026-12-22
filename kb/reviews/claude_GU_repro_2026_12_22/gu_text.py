#!/usr/bin/env python3
"""GU 재현 — 글 단위: 우리 입력을 두 검사기 (rd.py check + fmt · rx.py scan + fmt) 에 넣고, 화면에서 정말 이어지는지 독립 렌더러로 본다.

  python3 gu_text.py <꺼낸 폴더 (gu_extract.py)> <렌더 스크립트 (gu_render.js)> <작업 폴더>

칸: 화면 = 렌더한 글에 비밀이 이어져 보이나 · 차단 = 검사기 종료 1 · 목록 = 서식 목록에 뜬 줄 · 빠짐 = 비밀 조각이 든 줄 가운데 목록에 없는 것.
주소는 문서용 (192.0.2.x · 198.51.100.x · 203.0.113.x), 이름은 alice · node01 만.
못 하는 것: 블록 전체 (셸 · git) 는 안 돈다 — 그건 gu_e2e_stage2.sh · gu_e2e_theta.sh.
"""
import json
import os
import re
import shutil
import subprocess
import sys

A, B, C = "192.0.2.", "198.51.100.", "203.0.113."
# (이름, 리뷰 지적, 꼴 md|html, 글, 비밀, 비밀 조각이 든 줄)
CASES = [
    ("T00 대조 글자 그대로", "대조", "md", "peer 198.51.100.7 ok\n", B + "7", [1]),
    ("T01 대조 깨끗한 QE 줄", "대조", "md", "     total energy              =   -1234.56789012 Ry\n     energy _new < energy _old\n", None, []),
    # agy P1-1 — lspan 이 첫 ')' 에서 멈춤
    ("T11a 제목 안 괄호 (주소)", "agy P1-1", "md", "peer [198.51.](https://example.invalid/a\n\"run (3) of 4\"\n)100.7\n", B + "7", [1, 3]),
    ("T11b 목적지 안 괄호 (이름)", "agy P1-1", "md", "user [ali](\nhttps://example.invalid/x(y)z\n)ce done\n", "alice", [1, 3]),
    ("T11c 괄호 없는 제목 (대조)", "agy P1-1", "md", "peer [198.51.](https://example.invalid/a\n\"run 3 of 4\"\n)100.7\n", B + "7", [1, 3]),
    ("T11d 인용문 안 여러 줄 (θ 갈래)", "agy P1-1", "md", "> peer [198.51.](http://example.invalid\n> \"r)s\n> \")100.6\n", B + "6", [1, 3]),
    # agy P1-2 · Codex P1-1(b) — 참조 정의의 이스케이프
    ("T12a 인용 정의 · 제목 안 \\\"", "agy P1-2 · Codex P1-1b", "md", "gw [203.0.]113.5\n\n> [203.0.]: /u \"say \\\"ok\\\"\"\n", C + "5", [1]),
    ("T12b 맨 위 정의 · 제목 안 \\\"", "agy P1-2", "md", "gw [203.0.]113.5\n\n[203.0.]: /u \"say \\\"ok\\\"\"\n", C + "5", [1]),
    ("T12c 이름 · 목록 안 정의", "agy P1-2", "md", "login [al]ice\n\n- [al]: /u 'it\\'s'\n", "alice", [1]),
    ("T12d 인용 정의 · 제목 뒤 CR", "agy P1-2", "md", "gw [203.0.]113.5\n\n> [203.0.]: /u \"t\"\r\n", C + "5", [1]),
    ("T12e 이스케이프 없는 제목 (대조)", "agy P1-2", "md", "gw [203.0.]113.5\n\n> [203.0.]: /u \"say ok\"\n", C + "5", [1]),
    # agy P1-3 — hspan + TAG 따옴표
    ("T13a agy 꼴 (줄 머리 >) · md", "agy P1-3", "md", "<i \" 198.51.<b class=\"\n>\n\">100.6\n", B + "6", [1, 3]),
    ("T13b agy 꼴 · html", "agy P1-3", "html", "<i \" 198.51.<b class=\"\n>\n\">100.6\n", B + "6", [1, 3]),
    ("R13e agy 입력 첫째 그대로 · html", "agy P1-3 (렌더 확인)", "html", "<a \" 192.<b y=\"\n>\n\">0.2.1\n", A + "1", [1, 3]),
    ("R13f agy 입력 첫째 그대로 · md", "agy P1-3 (렌더 확인)", "md", "<a \" 192.<b y=\"\n>\n\">0.2.1\n", A + "1", [1, 3]),
    ("R13g agy 입력 둘째 그대로 · html", "agy P1-3 (렌더 확인)", "html", "<a x=a\"b> 192.<b y=\"\n>\n\">0.2.1\n", A + "1", [1, 3]),
    ("R13h agy 입력 둘째 그대로 · md", "agy P1-3 (렌더 확인)", "md", "<a x=a\"b> 192.<b y=\"\n>\n\">0.2.1\n", A + "1", [1, 3]),
    ("T13c 들여 쓴 > (인용 아님) · md", "agy P1-3", "md", "<i \" 198.51.<b class=\"\n     >\n\">100.6\n", B + "6", [1, 3]),
    ("T13d 값 안 따옴표 (이름) · md", "agy P1-3", "md", "<i x=q\"r> al<b class=\"\n     >\n\">ice\n", "alice", [1, 3]),
    # agy P2-4 — 주석 안 빈 줄
    ("T24a 빈 줄 든 주석 · html", "agy P2-4", "html", "peer 198.51.<!--\n\n-->100.6\n", B + "6", [1, 3]),
    ("T24b 빈 줄 든 주석 · md", "agy P2-4", "md", "peer 198.51.<!--\n\n-->100.6\n", B + "6", [1, 3]),
    # Codex P1-1(a) — 이메일 자동 링크
    ("C11a 이메일 자동 링크", "Codex P1-1a", "md", "peer 203.0.113.<9@example.invalid>\n", C + "9", [1]),
    ("C11b 이름 + 이메일 자동 링크", "Codex P1-1a", "md", "peer 198.51.100.<7.a+b@example.invalid> up\n", B + "7", [1]),
    # agy P1-5 앞쪽 — 파일 가운데 CR 하나
    ("T15a CR 없음 (대조)", "agy P1-5", "md", "progress 100%\nnode peer 198.51.<b>100.7</b>\n", B + "7", [2]),
    ("T15b 같은 글 + 진행 줄 CR 하나", "agy P1-5", "md", "progress 10%\rprogress 100%\nnode peer 198.51.<b>100.7</b>\n", B + "7", [2]),
]
NJ = "gbrlx111_510111"


def run(cmd, home):
    env = {"PATH": "/usr/bin:/bin:/usr/local/bin", "LANG": "C.UTF-8", "HOME": home}
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, timeout=120)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def main():
    x, js, work = sys.argv[1], sys.argv[2], sys.argv[3]
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)
    json.dump([{"id": c[0], "kind": c[2], "text": c[3]} for c in CASES], open(os.path.join(work, "in.json"), "w"))
    subprocess.check_call(["node", js, os.path.join(work, "in.json"), os.path.join(work, "vis.json")])
    vis = json.load(open(os.path.join(work, "vis.json"), encoding="utf-8"))
    rows = []
    for i, (cid, tag, kind, text, sec, need) in enumerate(CASES):
        d = os.path.join(work, "c%02d" % i)
        g, th = os.path.join(d, "s2", "g"), os.path.join(d, "th")
        os.makedirs(g), os.makedirs(th)
        open(os.path.join(g, "note.log"), "wb").write(text.encode())
        open(os.path.join(th, "chain.log"), "wb").write(text.encode())
        rc2, o2 = run([sys.executable, "-I", x + "/rd.py", "check", NJ, g, "alice", "/home/alice", "node01"], "/home/alice")
        l2 = []
        if rc2 == 0:
            r, _ = run([sys.executable, "-I", x + "/rd.py", "fmt", g, NJ, os.path.join(d, "s2", "fx"), os.path.join(d, "s2", "fmt.txt"), "refs/x", "db/raw/x"], "/home/alice")
            t = open(os.path.join(d, "s2", "fmt.txt"), encoding="utf-8").read()
            m = re.search(r"파일:줄 (.*)", t)
            l2 = [int(z.split(":")[1]) for z in m.group(1).split() if re.fullmatch(r"note\.log:[0-9]+", z)] if m else []
            assert r == 0
        pv = ["/home/alice", "/home/alice", "/home/alice", "alice alice", "node01 node01 node01", "192.0.2.200"]
        rc3, o3 = run([sys.executable, "-I", x + "/rx.py", "scan"] + pv + [th], "/home/alice")
        l3 = []
        if rc3 == 0:
            r, t = run([sys.executable, "-I", x + "/rx.py", "fmt"] + pv + [th, "0" * 40, "db/raw/x"], "/home/alice")
            assert r == 0, t
            l3 = [int(z) if z != "전체" else "전체" for z in re.findall(r"^  서식 chain\.log:([0-9]+|전체)$", t, re.M)]
        joined = None if sec is None else sec in " ".join(vis[cid].split("\n"))

        def verdict(rc, l):
            if rc == 1:
                return "차단"
            if rc != 0:
                return "오류 %d" % rc
            miss = [k for k in need if k not in l and "전체" not in l]
            return "빠짐 %s (목록 %s)" % (",".join(map(str, miss)), ",".join(map(str, l)) or "0 줄") if miss else "목록 (%s)" % (",".join(map(str, l)) or "0 줄")
        rows.append((cid, tag, kind, {None: "—", True: "이어짐", False: "안 이어짐"}[joined], verdict(rc2, l2), verdict(rc3, l3)))
        if rc2 not in (0, 1) or rc3 not in (0, 1):
            print(o2, o3)
    print("| 입력 | 지적 | 꼴 | 화면 (렌더러) | 2 단계 | θ |\n|---|---|---|---|---|---|")
    for r in rows:
        print("| " + " | ".join(r) + " |")
    json.dump([dict(zip(("id", "finding", "kind", "render", "stage2", "theta"), r)) for r in rows], open(os.path.join(work, "rows.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
