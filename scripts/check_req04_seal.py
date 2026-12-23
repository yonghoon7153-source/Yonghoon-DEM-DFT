#!/usr/bin/env python3
"""펠릿 등록 v7.2 봉인 지킴이 — 봉인한 파일이 바이트까지 그대로인지, 시드 아홉이 적힌 규칙의 값인지 본다 (표준 라이브러리만 · 1 초).

    python3 scripts/check_req04_seal.py              # 이 리포 · rc 0 = 그대로 · rc 1 = 바뀜
    python3 scripts/check_req04_seal.py --selftest   # 임시 사본에서 한 글자씩 바꿔 잡는지 + 이 리포 한 번

봉인 기록 = docs/reviews/w_ad_req04_pellet_seal_20261223/ (SEAL.md · SHA256SUMS · seeds.tsv).  바꾸려면 새 판으로 등록하고 1저자가 다시 봉인한다.
"""
import hashlib
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEAL = Path("docs/reviews/w_ad_req04_pellet_seal_20261223")


def seeds_by_rule():
    """10 만보다 큰 소수를 작은 것부터 아홉 — 제작압 10 · 100 · 400 MPa 차례로 셋씩."""
    out, n = [], 100001
    while len(out) < 9:
        if all(n % k for k in range(2, int(n ** 0.5) + 1)):
            out.append(n)
        n += 1
    return [(p, str(b + 1), str(out[3 * k + b])) for k, p in enumerate(("10", "100", "400")) for b in range(3)]


def faults(root):
    out = []
    lines = [x.split(None, 1) for x in (root / SEAL / "SHA256SUMS").read_text(encoding="utf-8").splitlines() if x]
    if len(lines) != 6:
        out.append(f"SHA256SUMS: {len(lines)} 줄 (여섯이어야 함)")
    for want, name in lines:
        f = root / name.strip()
        got = hashlib.sha256(f.read_bytes()).hexdigest() if f.is_file() else "없음"
        if got != want:
            out.append(f"{name.strip()}: 봉인한 바이트가 아님 ({got[:12]} · 봉인 {want[:12]})")
    want = "".join("\t".join(row) + "\n" for row in [("P_fab_MPa", "bed", "seed")] + seeds_by_rule())
    if (root / SEAL / "seeds.tsv").read_bytes() != want.encode():
        out.append("seeds.tsv: 적힌 규칙의 값이 아님")
    return out


def selftest():
    names = [x.split(None, 1)[1].strip() for x in (ROOT / SEAL / "SHA256SUMS").read_text(encoding="utf-8").splitlines() if x] + [str(SEAL / "seeds.tsv")]
    ok = not faults(ROOT)
    print("이 리포:", "그대로" if ok else faults(ROOT))
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        for name in names + [str(SEAL / "SHA256SUMS")]:
            (t / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / name, t / name)
        ok = ok and not faults(t)
        for name in names:                                     # 파일마다 한 바이트를 바꾸면 그 파일 하나만 걸린다
            keep = (t / name).read_bytes()
            (t / name).write_bytes(keep[:-1] + bytes([keep[-1] ^ 1]))
            hit = faults(t)
            ok = ok and len(hit) == 1 and Path(name).name in hit[0]
            (t / name).write_bytes(keep)
        (t / names[0]).unlink()
        ok = ok and len(faults(t)) == 1
    print("selftest:", "통과" if ok else "실패")
    return 0 if ok else 1


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    bad = faults(ROOT)
    print("펠릿 봉인: " + ("그대로 (파일 6 · 시드 9)" if not bad else "바뀜\n  " + "\n  ".join(bad)))
    sys.exit(bool(bad))
