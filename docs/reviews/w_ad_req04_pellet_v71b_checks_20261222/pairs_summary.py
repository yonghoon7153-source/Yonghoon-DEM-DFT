"""What the pair sweep left: totals, the reasons in words, one example each.   python3 pairs_summary.py OUT_DIR   (OUT_DIR holds pairs_*.json of pairs71.py)"""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path
files = sorted(Path(sys.argv[1]).glob("pairs_*.json"), key=lambda p: int(p.stem.split("_")[1]))
D = [json.loads(p.read_text(encoding="utf-8")) for p in files]
rows = [r for d in D for r in d["rows"]]
print(f"parts {len(D)} · pairs tried {sum(d['done'] for d in D)} of {D[0]['all']} · B needs what A took away (no such input) {sum(d['skipped'] for d in D)} · compared with `decide` itself {sum(d['sample'] for d in D)}")
print(f"pairs that free a cell which A alone or B alone holds: {len(rows)} (cells {sum(r[6] for r in rows)})")
kinds, words, example = Counter(), defaultdict(Counter), {}
for why, p, q, how, a, b, n, w in rows:
    kinds[why] += 1
    key = w if why == "text" else ""
    words[why][key] += 1
    example.setdefault((why, key), f"{p}@{a} + {q}@{b} ({how}, {n} cells)")
for why, n in kinds.most_common():
    print(f"{why:6s} {n}")
    for key, m in words[why].most_common():
        print(f"        {m:5d}  {key or '-'}   e.g. {example[why, key]}")
print("defects that open a pair, by how often:", ", ".join(f"{k} {v}" for k, v in Counter(r[2] for r in rows if r[0] == "text").most_common(12)))
