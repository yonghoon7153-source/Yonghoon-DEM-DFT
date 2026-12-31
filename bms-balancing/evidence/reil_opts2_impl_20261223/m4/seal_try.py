"""M4 의 개발 실행에서만 쓴다 — 고친 `scripts/reil_c6_profile.py` 의 emit-v2 · check-v2 · check (옛 봉인) 를 저장소 밖에 한 번씩 해 보고 봉인의 바이트를 등록 값과 견준다.
판정에 쓰지 않는다 (판정은 M5 – M7). 쓰는 곳은 그 개발 실행의 TMPDIR (저장소 밖의 새 폴더) 뿐이다."""
import hashlib
import os
import subprocess
import sys
import tempfile
from pathlib import Path

BMS = Path(__file__).resolve().parents[3]
NS, REGISTERED = BMS / "reil_c6_rebuild_20261124", BMS / "evidence/reil_opts2_impl_request_20261223"
WANT = {"COBYQA_OPTIONS.json": "c678341e71db1818379304dbc0fde9e517643f9e4dddf97ebd48f3188478acff", "MANIFEST.json": "dc4a6d04b23ea839d8a11080299811cdc0920ceacd67f72b1155c5128138d473"}
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
ENV = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}      # M5 – M7 의 환경과 같게 — 시험 도구가 설치 목록에 들지 않아야 한다


def call(*words):
    r = subprocess.run([sys.executable, "-B", "scripts/reil_c6_profile.py", *map(str, words)], cwd=BMS, env=ENV, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=600)
    print(words[0], "rc", r.returncode, "·", r.stdout.strip()[-400:], "·", r.stderr.strip()[-1200:], flush=True)
    return r.returncode


def main():
    out = Path(tempfile.mkdtemp()) / "seal"
    assert BMS not in out.parents
    bad = [n for n, words in (("emit-v2", ("emit-v2", out)), ("check-v2", ("check-v2", out)), ("check NS", ("check", NS))) if call(*words) != 0]
    names = sorted(p.name for p in out.iterdir())
    old = {p.name: sha(p) for p in NS.iterdir() if p.name not in ("README.md", "C6_RUN.log")}
    bad += [f"파일의 이름 {names}"] * (names != sorted(old)) + [f"{n} {sha(out / n)}" for n in names if sha(out / n) != WANT.get(n, old.get(n))]
    print("파일", len(names), "· 문제", len(bad), *bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
