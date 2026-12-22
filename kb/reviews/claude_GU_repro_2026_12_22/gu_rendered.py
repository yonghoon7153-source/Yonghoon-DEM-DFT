#!/usr/bin/env python3
"""GU 재현 — 회수한 파일이 사람 화면에서 마크다운 · HTML 로 그려지는 길이 있나.

  python3 gu_rendered.py <저장소>

(1) 두 블록이 정한 회수 파일의 확장자 (이미 회수한 폴더에서 셈 · 마크다운 · HTML 확장자가 있나)
(2) GitHub 파일 화면 — contents API 의 HTML 꼴 (`gh api -H 'Accept: application/vnd.github.html'`) 이 낸 태그 이름만 (저장소 주소 · 내용은 안 찍는다) · 대조 = 저장소의 README.md
(3) 웹앱 — `/api/file/<경로>` 응답의 꼴 · nosniff (Flask 시험 클라이언트)
못 하는 것: 로컬 편집기 · 다른 뷰어로 여는 경우 · 파일 내용을 따로 복사해 마크다운 문서에 붙이는 경우는 안 본다.
"""
import collections
import os
import re
import subprocess
import sys

repo = os.path.abspath(sys.argv[1])
D = "db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010_402147"
FILES = [D + "/chain.log", D + "/node.txt", D + "/manifest.json", "db/raw/dem_req03_gb_sep_010_398866/01_d00p00.out"]
git = lambda *a: subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True).stdout

ls = [p for p in git("ls-files", "db/raw").split("\n") if re.match(r"db/raw/dem_req03_(gb_relax|gb_sep)", p)]
ext = collections.Counter(re.search(r"\.([A-Za-z0-9]+)$", os.path.basename(p)).group(1) if "." in os.path.basename(p) else os.path.basename(p) for p in ls)
print("## (1) 회수한 QE 폴더 파일 %d · 확장자: %s" % (len(ls), " · ".join("%s %d" % kv for kv in sorted(ext.items(), key=lambda kv: (-kv[1], kv[0])))))
print("- 화면이 서식으로 그리는 확장자 (md · markdown · html · htm · svg · rst · ipynb · adoc): %d" % sum(ext[e] for e in "md markdown html htm svg rst ipynb adoc".split()))

print("## (2) GitHub 파일 화면 (contents API 의 HTML)")
slug = re.sub(r"\.git$", "", "/".join(git("remote", "get-url", "origin").strip().replace(":", "/").split("/")[-2:]))
head = git("rev-parse", "origin/claude/friendly-meitner-lldvar").strip()
for f in FILES + ["README.md"]:
    if f == "README.md" and not os.path.isfile(os.path.join(repo, f)):
        f = "CLAUDE.md"
    r = subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github.html", "repos/%s/contents/%s?ref=%s" % (slug, f, head)], capture_output=True)
    h = r.stdout.decode("utf-8", "replace")
    tags = collections.Counter(re.findall(r"<([a-z][a-z0-9-]*)", h))
    md = sum(tags[t] for t in ("p", "h1", "h2", "h3", "li", "strong", "em", "blockquote"))
    print("- %s: 종료 %d · <pre> %d · 표 줄 <tr> %d · 마크다운이 만든 태그 (p · h · li · strong · em · blockquote) %d" % (os.path.basename(f), r.returncode, tags["pre"], tags["tr"], md))

print("## (3) 웹앱 /api/file")
sys.path.insert(0, os.path.join(repo, "webapp"))
os.chdir(os.path.join(repo, "webapp"))
from app import app  # noqa: E402
c = app.test_client()
for f in FILES:
    r = c.get("/api/file/" + f)
    print("- %s: 상태 %d · %s · nosniff %s" % (os.path.basename(f), r.status_code, r.headers.get("Content-Type"), r.headers.get("X-Content-Type-Options") == "nosniff"))
