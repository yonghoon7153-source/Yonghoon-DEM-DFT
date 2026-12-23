"""주 세션 — 고정한 wheel 32 개가 PyPI 의 공개 목록에 지금도 같은 크기 · sha256 으로 있는지, 그 판의 wheel 가운데 pip 24.0 이 고를 것이 그 파일인지 본다.
읽기만: 목록 JSON 32 건 + 파일 호스트에 HEAD 1 건. wheel 내려받기 0 · pip 명령 0 · venv 0 · 저장소와 옛 경로에 쓰기 0. 보내는 것은 공개 꾸러미 이름과 판뿐이다."""
import json, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "/usr/lib/python3.11/ensurepip/_bundled/pip-24.0-py3-none-any.whl")     # 태그 순서 계산만 (pip 24.0 이 쓰는 그 목록)
from pip._internal.utils.compatibility_tags import get_supported
from pip._vendor.packaging.specifiers import SpecifierSet
from pip._vendor.packaging.utils import canonicalize_name, parse_wheel_filename
OE = Path("/home/user/Yonghoon-DEM-DFT/bms-balancing/evidence/reil_c4_env_20261013")
PY = "%d.%d.%d" % sys.version_info[:3]; order = {t: i for i, t in enumerate(get_supported())}
want = [f for n in ("04_artifacts_science.json", "04_artifacts_test.json") for f in json.loads((OE / n).read_text(encoding="utf-8"))["files"]]


def one(f):
    name, ver, _, _ = parse_wheel_filename(f["name"])
    with urllib.request.urlopen(f"https://pypi.org/pypi/{canonicalize_name(name)}/{ver}/json", timeout=25) as r:
        urls = json.load(r)["urls"]
    hit = [u for u in urls if u["filename"] == f["name"]]
    cand = []
    for u in urls:
        if u["packagetype"] == "bdist_wheel" and SpecifierSet(u.get("requires_python") or "").contains(PY):
            _, _, build, tags = parse_wheel_filename(u["filename"]); ranks = [order[t] for t in tags if t in order]
            if ranks: cand.append((min(ranks), tuple(-x if isinstance(x, int) else 0 for x in build[:1]), u["filename"], u["upload_time"][:10]))
    cand.sort()
    return {"file": f["name"], "listed": len(hit), "same": bool(hit) and hit[0]["size"] == f["size"] and hit[0]["digests"]["sha256"] == f["sha256"], "yanked": bool(hit and hit[0]["yanked"]),
            "first": cand[0][2] if cand else None, "n_ok": len(cand), "newest": max((u["upload_time"][:10] for u in urls), default=None), "url": hit[0]["url"] if hit else None}


t = time.monotonic(); print(time.strftime("%FT%TZ", time.gmtime()), "python", PY, "· 고정 파일", len(want))
with ThreadPoolExecutor(4) as ex:
    rows = list(ex.map(one, want))
bad = [r for r in rows if not (r["listed"] == 1 and r["same"] and not r["yanked"] and r["first"] == r["file"])]
for r in rows:
    print(f"{'OK ' if r not in bad else 'BAD'} {r['file']} · 같은 크기 · sha {r['same']} · 철회 {r['yanked']} · 이 파이썬에 맞는 wheel {r['n_ok']} · 첫 선택 {'같음' if r['first'] == r['file'] else r['first']} · 그 판의 마지막 올림 {r['newest']}")
q = urllib.request.Request(rows[0]["url"], method="HEAD")
with urllib.request.urlopen(q, timeout=25) as r:
    print("파일 호스트 HEAD:", rows[0]["url"].split("/")[2], r.status, "크기", r.headers.get("Content-Length"), "기대", want[0]["size"])
print("다른 것", len(bad), "/", len(rows), f"· {time.monotonic() - t:.1f} s"); sys.exit(bool(bad))
