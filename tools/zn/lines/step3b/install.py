# 3 단계 나머지의 틀 (스크립트 · 문서) 을 저장소나 사본에 앉힌다.  python3 install.py <사본> <세트 이름> <문서 날짜> <시간 hit2> <시간 gabia> <훑기 기록> <사슬 판독 파일 | early>
import hashlib, os, re, sys
D, SET, DAY, HH, HG, RAW, CH = sys.argv[1:8]; L = os.path.dirname(os.path.abspath(__file__)); rd = lambda p: open(p, encoding="utf-8").read(); fp = lambda b: hashlib.sha256(b).hexdigest()
doc = f"kb/projects/zn_step3b_binders_{DAY.replace('-', '_')}.md"; setp = "db/inputs/" + SET
s = rd(L + "/start.tmpl.sh").replace("@DOC@", doc).replace("@SET@", setp).replace("@RUN@", SET.replace("zn_step", "zn"))
s = re.sub(r"(?:@SHA@|[0-9a-f]{64})(  (?:tools|db)/[^\s\"]+)", lambda m: fp(open(os.path.join(D, m[1].strip()), "rb").read()) + m[1], s)
assert "@" not in re.sub(r'"\$@"|\$@', "", s).replace("{commit}", ""), re.findall(r"@\w*@?", s)
d = rd(L + "/doc.tmpl.md")
CH = f"PAA 의 사슬 길이는 2 단계에서 셋으로 굳혔어요 (`{CH}`)." if CH != "early" else ("PAA 의 사슬 길이는 아직 판정 전이에요. 넷을 더 계산하게 되더라도, 셋에서 넷으로 늘릴 때의 변화가 문턱 안이면 답은 셋이에요. 그래서 셋의 종을 먼저 돌려요 "
    "(`db/governance/decisions.json` 의 `D-2026-12-30-zn-binder-cluster-amend8`). 값은 길이의 판정이 난 뒤에 읽어요.")
for a, b in {"@DAY@": DAY, "@H_HIT2@": HH, "@H_GABIA@": HG, "@RAW@": RAW, "@CHAIN@": CH, "@DEST@": "db/raw/" + SET, "@SET@": setp, "@FP@": fp(s.encode())}.items():
    assert a in d, a
    d = d.replace(a, b)
assert not re.findall(r"@[A-Z_0-9]+@", d), re.findall(r"@[A-Z_0-9]+@", d)
open(os.path.join(D, "tools/zn/zn3b_start.sh"), "w", encoding="utf-8").write(s); os.chmod(os.path.join(D, "tools/zn/zn3b_start.sh"), 0o755 if os.access(os.path.join(D, "tools/zn/zn4_start.sh"), os.X_OK) else 0o644)
open(os.path.join(D, doc), "w", encoding="utf-8").write(d)
print("스크립트", fp(s.encode())[:16], "· 문서", doc, "· 줄", d.count(fp(s.encode())))
