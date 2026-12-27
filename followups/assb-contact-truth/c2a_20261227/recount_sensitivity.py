"""세는 검산 (recount_c2a3.py count) 이 표의 잘못을 정말 잡는지 — 표 폴더를 작업 폴더에 복사해 한 곳씩 바꾸고 rc 1 이 나는지 본다. 사용: python -B recount_sensitivity.py <묶음 폴더> <작업 폴더>"""
import csv
import json
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT, WORK = sys.argv[1], Path(sys.argv[2])


def cell(name, row, col, new):
    def go(d):
        with open(d / name, encoding="utf-8") as fh:
            r = list(csv.reader(fh))
        j = r[0].index(col)
        r[row][j] = str(new(r[row][j]))
        with open(d / name, "w", newline="", encoding="utf-8") as fh:
            csv.writer(fh, lineterminator="\n").writerows(r)
    return go


def summary(change):
    def go(d):
        q = json.loads((d / "summary.json").read_text(encoding="utf-8"))
        change(q)
        (d / "summary.json").write_text(json.dumps(q, ensure_ascii=False), encoding="utf-8")
    return go


MUTANTS = {
    "그대로 (바꾼 것 없음)": lambda d: None,
    "지도의 분리 수": cell("split_width_map.csv", 17, "분리", lambda v: int(v) + 1),
    "지도의 덮음률": cell("split_width_map.csv", 40, "coverage", lambda v: float(v) + 0.01),
    "칸 표의 판정": cell("cells_s0p5.csv", 333, "verdict", lambda v: "경계" if v == "분리" else "분리"),
    "칸 표의 배제 수": cell("cells_s1.csv", 500, "n_ok", lambda v: int(v) - 1),
    "②(b)′ 의 배제 수": cell("rule2b.csv", 100, "n_s1", lambda v: int(v) - 1),
    "문장 하나 빠짐": summary(lambda q: q["sentences"].pop()),
    "문장의 조건이 빠짐": summary(lambda q: q["sentences"][0].update(conditions=[])),
    "다중 시작 표의 수": summary(lambda q: q["multistart"]["by_verdict"]["분리"].update(unique_min=q["multistart"]["by_verdict"]["분리"]["unique_min"] + 1)),
}


def one(item):
    i, (name, change) = item
    d = WORK / f"m{i}"
    shutil.copytree(HERE / "tables", d, dirs_exist_ok=True)
    change(d)
    r = subprocess.run([sys.executable, "-B", str(HERE / "recount_c2a3.py"), "count", "--out", OUT, "--tables", str(d)], capture_output=True, text=True)
    return name, r.returncode, r.stderr[-300:]


with ThreadPoolExecutor(3) as ex:
    res = list(ex.map(one, enumerate(MUTANTS.items())))
for name, rc, err in res:
    print(f"rc {rc} · {name}{' · ' + err if err else ''}")
base, caught = res[0][1] == 0, sum(rc == 1 and not err for _, rc, err in res[1:])
print(f"바꾼 표 {len(res) - 1} 개 가운데 {caught} 개 잡음 · 그대로인 표는 {'통과' if base else '**실패**'}")
sys.exit(0 if base and caught == len(res) - 1 else 1)
