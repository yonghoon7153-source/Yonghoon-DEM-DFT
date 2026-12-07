#!/usr/bin/env python3
"""agy 의 LAMMPS 소스 발췌 (lammps_098ffdefa525_bpm_excerpt.json) ↔ 상류 원문 대조 (12-07 · 우리 트리 재현용).

표준 라이브러리만 · 네트워크 · 파일 쓰기 없음.  상류 원문은 따로 받아 한 폴더에 둔다 — 파일 이름 = 경로의 `/` 를 `_` 로
(예: src/BPM/bond_bpm.cpp → src_BPM_bond_bpm.cpp).  받는 법의 예: lammps 저장소에서 `git show 098ffdefa525:<경로>`
또는 raw 주소 `https://raw.githubusercontent.com/lammps/lammps/098ffdefa525/<경로>`.

보는 것:
  ① 파일마다 줄 수 · sha256 (그대로 / LF→CRLF 로 바꾼 뒤) 이 발췌의 sha256 와 같은가
  ② 발췌 조각마다 `NNN: ` 줄 번호 접두가 조각 범위와 맞는가 · 접두를 뺀 글자가 상류 그 줄과 정확히 같은가

명령: python3 -I -B check_lammps_excerpt_vs_upstream.py <excerpt.json> <상류 파일 폴더>
"""
import hashlib
import json
import os
import re
import sys


def main() -> int:
    exc = json.load(open(sys.argv[1], encoding="utf-8"))
    up_dir = sys.argv[2]
    n_sn = n_same = n_file_ok = 0
    for f in exc["files"]:
        p = f["path"]
        b = open(os.path.join(up_dir, p.replace("/", "_")), "rb").read()
        h_raw = hashlib.sha256(b).hexdigest()
        h_crlf = hashlib.sha256(b.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")).hexdigest()
        lines = b.decode("utf-8").split("\n")
        if lines and lines[-1] == "":
            lines = lines[:-1]
        basis = "LF" if h_raw == f["sha256"] else ("CRLF" if h_crlf == f["sha256"] else "NONE")
        n_file_ok += basis != "NONE" and len(lines) == f["n_lines"]
        ok_f = 0
        for sn in f["snippets"]:
            a, z = (int(x) for x in re.match(r"L(\d+)-L(\d+)", sn["lines"]).groups())
            nums_ok, body = True, []
            for k, c in enumerate(sn["code"]):
                m = re.match(r"^(\d+): ?(.*)$", c, re.S)
                if m is None or int(m.group(1)) != a + k:
                    nums_ok = False
                body.append(m.group(2) if m else c)
            same = nums_ok and body == lines[a - 1:z]
            ok_f += same
            if not same:
                print(f"  DIFF {p} {sn['lines']} (line-number prefix ok={nums_ok})")
        n_sn += len(f["snippets"])
        n_same += ok_f
        print(f"{p}: lines upstream={len(lines)} excerpt={f['n_lines']} · sha256 basis={basis} · snippets same {ok_f}/{len(f['snippets'])}")
    print(f"FILES_CONTENT_MATCH {n_file_ok}/{len(exc['files'])} · SNIPPETS_SAME {n_same}/{n_sn}")
    return 0 if (n_file_ok == len(exc["files"]) and n_same == n_sn) else 1


if __name__ == "__main__":
    raise SystemExit(main())
