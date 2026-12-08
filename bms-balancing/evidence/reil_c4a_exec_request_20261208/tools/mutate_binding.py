"""binding.py check 의 변이 시험 — 요청서 사본을 하나씩 고쳐 (SP/c4a_exec/fixture/mut_*.md) 검사가 FAIL 을 내는지 본다 (stdlib · 읽기 · 스크래치 쓰기만).

usage: /usr/bin/python3.11 -I mutate_binding.py <consts.json> <request.md>
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIX = HERE.parent / "fixture"

MUTS = [
    ("float→int (limits_a.grace 20.0 → 20)", '"grace": 20.0', '"grace": 20'),
    ("int→float (n_workers 4 → 4.0)", '"n_workers": 4,', '"n_workers": 4.0,'),
    ("times_s 에서 child_wait 뺌", ', "child_wait": 28500.0}', '}'),
    ("측정 몫 25800.0 → 25801.0", '"measure": 25800.0', '"measure": 25801.0'),
    ("evidence 경로 끝에 /", 'reil_c4a_20261208"}}', 'reil_c4a_20261208/"}}'),
    ("E3A sha 한 자리", '"sha256": "f18f4bd3a5', '"sha256": "f18f4bd3a6'),
    ("자료 bytes 하나 다름", '"bytes": 33754}', '"bytes": 33755}'),
    ("FRAME 목록 sha 한 자리", 'bf873b2d158de2fa224fe4b06bb9734ae54ea16c42db027e5e02999082404278"},\n "inputs"',
     'bf873b2d158de2fa224fe4b06bb9734ae54ea16c42db027e5e02999082404279"},\n "inputs"'),
    ("입력 하나 뺌 (E3A_RULE)", ',\n  "E3A_RULE.json": {"sha256": "ae802272ee99d6fac7ee2fa63b27c0376c9851b076e226bed99e394114aef02c", "bytes": 8904}}', '}'),
    ("approval_scope 글자", '"approval_scope": "C4-A phase_a 실자료 실행 1 회"', '"approval_scope": "C4-A phase_a 실자료 실행 1회"'),
    ("중복 키 (tick_s 둘)", '"tick_s": 1.0,', '"tick_s": 1.0, "tick_s": 1.0,'),
    ("블록 둘 (여는 줄 하나 더)", "### 1-4.", "```c4a-binding\n{}\n```\n\n### 1-4."),
]


def main():
    consts, req = sys.argv[1], Path(sys.argv[2])
    text = req.read_text(encoding="utf-8")
    FIX.mkdir(parents=True, exist_ok=True)
    base = subprocess.run([sys.executable, "-I", str(HERE / "binding.py"), "check", consts, str(req)], capture_output=True, text=True)
    print(f"원본: rc {base.returncode} ({'OK' if base.returncode == 0 else 'FAIL'})")
    caught = 0
    for i, (name, old, new) in enumerate(MUTS):
        if text.count(old) != 1:
            print(f"[SKIP] {name}: 원문 자리 {text.count(old)} 개")
            continue
        p = FIX / f"mut_{i:02d}.md"
        p.write_text(text.replace(old, new), encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(HERE / "binding.py"), "check", consts, str(p)], capture_output=True, text=True)
        hit = r.returncode != 0
        caught += hit
        last = (r.stdout.strip().splitlines() or [r.stderr.strip()[-160:]])[-1]
        print(f"[{'잡힘' if hit else '놓침'}] {name} — {last[:150]}")
    print(f"변이 {len(MUTS)} · 잡힘 {caught}")
    return 0 if base.returncode == 0 and caught == len(MUTS) else 1


if __name__ == "__main__":
    sys.exit(main())
