#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""시험 — `scripts/check_tar_headers.py` (리포에 커밋되는 tar 묶음의 헤더 이름 칸 검사).

계기 = 원장 `SELF-249` (12-17): 리포에 커밋된 tar 묶음 55 개 중 40 개의 헤더 소유자 · 그룹 칸에
계정 이름이 있었다 (W1H 회수 원본의 `HSEAL-P101` 과 같은 부류).  1저자 12-17 Q2 *"권고대로"* =
새로 넣는 tar 만 헤더 검사 (시험 먼저) · 기존 40 개는 예외 목록으로 그대로 (이력 재작성 없음).

규칙 (이 시험이 정한다):
  - 대상 = git 색인 (`git ls-files -s`) 의 일반 파일 중 이름이 .tar · .tgz · .tar.gz · .tbz2 · .tar.bz2 ·
    .txz · .tar.xz 로 끝나는 것 (대소문자 무시) · 내용은 색인의 blob 을 읽는다 (작업 트리 아님).
  - 멤버의 uname · gname 이 하나라도 비어 있지 않으면 위반 ("root" 도) · 읽지 못하면 위반 (닫힌 쪽).
  - 예외 = `docs/reviews/tar_header_exceptions.tsv` 의 (경로, blob) 쌍이 **둘 다** 같을 때만.
  - 출력 · 결과 사전 어디에도 이름 값을 쓰지 않는다 (경로 · 개수만).
  - rc 0 = 위반 없음 · 1 = 위반 · 2 = 예외 목록 형식 오류 · git 리포 아님.

    python3 scripts/test_check_tar_headers.py
"""
from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CHECKER = REPO / "scripts" / "check_tar_headers.py"
EXCEPTIONS = REPO / "docs" / "reviews" / "tar_header_exceptions.tsv"
TOKEN = "zzowner7q"           # 이름 칸에 넣는 가짜 이름 — 출력에 나오면 안 된다

sys.path.insert(0, str(REPO / "scripts"))


def _clean_env(extra: dict | None = None) -> dict:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if extra:
        env.update(extra)
    return env


def _git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
                       env=_clean_env(), check=True)
    return r.stdout


def _tar_bytes(members, mode: str = "w:gz", fmt=tarfile.GNU_FORMAT) -> bytes:
    """members = [(이름, uname, gname)] · 내용은 한 바이트."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode=mode, format=fmt) as tf:
        for name, uname, gname in members:
            ti = tarfile.TarInfo(name)
            ti.size = 1
            ti.uid = 0
            ti.gid = 0
            ti.uname = uname
            ti.gname = gname
            ti.mtime = 0
            tf.addfile(ti, io.BytesIO(b"x"))
    return buf.getvalue()


_MODE = {".tar": "w", ".tgz": "w:gz", ".tar.gz": "w:gz", ".tbz2": "w:bz2", ".tar.bz2": "w:bz2",
         ".txz": "w:xz", ".tar.xz": "w:xz"}


def _mode_for(rel: str) -> str:
    low = rel.lower()
    for suf in sorted(_MODE, key=len, reverse=True):
        if low.endswith(suf):
            return _MODE[suf]
    return "w:gz"


class _Repo:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "repo"
        self.root.mkdir()
        _git(self.root, "init", "-q")

    def write(self, rel: str, data: bytes, add: bool = True) -> Path:
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        if add:
            _git(self.root, "add", "--", rel)
        return p

    def add_tar(self, rel: str, members, fmt=tarfile.GNU_FORMAT, add: bool = True) -> Path:
        return self.write(rel, _tar_bytes(members, _mode_for(rel), fmt), add=add)

    def blob(self, rel: str) -> str:
        line = _git(self.root, "ls-files", "-s", "--", rel).split()
        return line[1]

    def exceptions(self, rows) -> Path:
        p = self.root / "docs" / "reviews" / "tar_header_exceptions.tsv"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("# 경로\tblob\t이유\n" + "".join("\t".join(r) + "\n" for r in rows), encoding="utf-8")
        return p

    def cli(self, *args: str, env_extra: dict | None = None):
        r = subprocess.run([sys.executable, "-I", str(CHECKER), "--root", str(self.root), *args],
                           capture_output=True, text=True, env=_clean_env(env_extra))
        return r.returncode, r.stdout, r.stderr

    def close(self):
        self.tmp.cleanup()


def _mod():
    import check_tar_headers  # noqa: E402  (시험 먼저 — 구현 전에는 여기서 실패한다)
    return check_tar_headers


class TestTarHeaders(unittest.TestCase):
    def setUp(self):
        self.r = _Repo()

    def tearDown(self):
        self.r.close()

    # ── 기본 ──
    def test_01_neutral_is_clean(self):
        self.r.add_tar("a/ok.tgz", [("f1", "", ""), ("f2", "", "")])
        res = _mod().scan(self.r.root)
        self.assertEqual(res["tarballs"], 1)
        self.assertEqual(res["violations"], [])
        self.assertEqual(res["clean"], ["a/ok.tgz"])
        rc, out, err = self.r.cli()
        self.assertEqual(rc, 0, out + err)

    def test_02_uname_is_violation_and_not_printed(self):
        self.r.add_tar("a/named.tgz", [("f1", TOKEN, ""), ("f2", "", "")])
        res = _mod().scan(self.r.root)
        self.assertEqual(len(res["violations"]), 1)
        v = res["violations"][0]
        self.assertEqual(v["path"], "a/named.tgz")
        self.assertEqual(v["members"], 2)
        self.assertEqual(v["named"], 1)
        self.assertNotIn(TOKEN, json.dumps(res, ensure_ascii=False))
        rc, out, err = self.r.cli()
        self.assertEqual(rc, 1)
        self.assertIn("a/named.tgz", out)
        self.assertNotIn(TOKEN, out + err)

    def test_03_gname_only_is_violation(self):
        self.r.add_tar("g.tar.gz", [("f1", "", TOKEN)])
        res = _mod().scan(self.r.root)
        self.assertEqual([v["path"] for v in res["violations"]], ["g.tar.gz"])
        self.assertEqual(res["violations"][0]["named"], 1)

    def test_04_root_name_is_violation(self):
        self.r.add_tar("r.tgz", [("f1", "root", "root")])
        res = _mod().scan(self.r.root)
        self.assertEqual([v["path"] for v in res["violations"]], ["r.tgz"])

    def test_05_suffix_coverage(self):
        rels = ["s/a.tar", "s/b.tgz", "s/c.tar.gz", "s/d.tar.bz2", "s/e.tar.xz", "s/f.tbz2", "s/g.txz",
                "s/H.TGZ"]
        for rel in rels:
            self.r.add_tar(rel, [("f", TOKEN, TOKEN)])
        # 대상 밖: gzip 한 글 파일 · zip · 이름만 비슷한 파일
        import gzip
        self.r.write("s/x.json.gz", gzip.compress(b"{}"))
        self.r.write("s/y.zip", b"PK\x05\x06" + b"\0" * 18)
        self.r.write("s/notes_tar.txt", b"tar")
        res = _mod().scan(self.r.root)
        self.assertEqual(res["tarballs"], len(rels))
        self.assertEqual(sorted(v["path"] for v in res["violations"]), sorted(rels))
        self.assertTrue(all(v["named"] == 1 for v in res["violations"]))

    def test_06_unreadable_is_violation(self):
        self.r.write("bad.tgz", b"this is not a tarball at all" * 3)
        self.r.write("plain.tar", b"plain text, no tar header" * 40)
        res = _mod().scan(self.r.root)
        self.assertEqual(sorted(v["path"] for v in res["violations"]), ["bad.tgz", "plain.tar"])
        self.assertTrue(all(v.get("error") for v in res["violations"]))
        rc, out, err = self.r.cli()
        self.assertEqual(rc, 1)

    def test_06b_truncated_is_violation(self):
        data = _tar_bytes([("f%d" % i, "", "") for i in range(50)], "w:gz")
        self.r.write("cut.tgz", data[: len(data) // 2])
        res = _mod().scan(self.r.root)
        self.assertEqual([v["path"] for v in res["violations"]], ["cut.tgz"])
        self.assertTrue(res["violations"][0].get("error"))

    def test_07_pax_long_name_is_counted(self):
        long_name = TOKEN * 6      # 32 자 넘음 → pax 머리에 들어감
        self.r.add_tar("p.tar", [("f", long_name, "")], fmt=tarfile.PAX_FORMAT)
        res = _mod().scan(self.r.root)
        self.assertEqual([v["path"] for v in res["violations"]], ["p.tar"])
        self.assertNotIn(TOKEN, json.dumps(res, ensure_ascii=False))
        rc, out, err = self.r.cli("--json")
        self.assertNotIn(TOKEN, out + err)

    def test_08_empty_tar_is_clean(self):
        self.r.add_tar("empty.tgz", [])
        res = _mod().scan(self.r.root)
        self.assertEqual(res["violations"], [])
        self.assertEqual(res["clean"], ["empty.tgz"])

    # ── 예외 목록 ──
    def test_10_exception_exact_pair(self):
        self.r.add_tar("old/x.tgz", [("f", TOKEN, TOKEN)])
        self.r.exceptions([("old/x.tgz", self.r.blob("old/x.tgz"), "SELF-249 기존 묶음")])
        res = _mod().scan(self.r.root)
        self.assertEqual(res["violations"], [])
        self.assertEqual(res["exempt"], ["old/x.tgz"])
        self.assertEqual(res["stale_exceptions"], [])
        rc, out, err = self.r.cli()
        self.assertEqual(rc, 0, out + err)

    def test_11_exception_blob_changed(self):
        self.r.add_tar("old/x.tgz", [("f", TOKEN, TOKEN)])
        self.r.exceptions([("old/x.tgz", self.r.blob("old/x.tgz"), "SELF-249 기존 묶음")])
        self.r.add_tar("old/x.tgz", [("f", TOKEN, TOKEN), ("g", "", "")])   # 같은 경로 · 새 blob
        res = _mod().scan(self.r.root)
        self.assertEqual([v["path"] for v in res["violations"]], ["old/x.tgz"])
        self.assertTrue(res["violations"][0]["exception_blob_mismatch"])
        self.assertEqual([(s["path"], s["reason"]) for s in res["stale_exceptions"]],
                         [("old/x.tgz", "blob_changed")])
        rc, out, err = self.r.cli()
        self.assertEqual(rc, 1)

    def test_12_exception_other_path_same_blob(self):
        self.r.add_tar("old/x.tgz", [("f", TOKEN, TOKEN)])
        blob = self.r.blob("old/x.tgz")
        (self.r.root / "new").mkdir()
        _git(self.r.root, "mv", "old/x.tgz", "new/x.tgz")
        self.r.exceptions([("old/x.tgz", blob, "SELF-249 기존 묶음")])
        res = _mod().scan(self.r.root)
        self.assertEqual([v["path"] for v in res["violations"]], ["new/x.tgz"])
        self.assertEqual([(s["path"], s["reason"]) for s in res["stale_exceptions"]],
                         [("old/x.tgz", "missing")])

    def test_13_stale_missing_is_not_failure(self):
        self.r.add_tar("ok.tgz", [("f", "", "")])
        self.r.exceptions([("gone/y.tgz", "0" * 40, "SELF-249 기존 묶음")])
        res = _mod().scan(self.r.root)
        self.assertEqual(res["violations"], [])
        self.assertEqual([(s["path"], s["reason"]) for s in res["stale_exceptions"]],
                         [("gone/y.tgz", "missing")])
        rc, out, err = self.r.cli()
        self.assertEqual(rc, 0, out + err)

    def test_14_malformed_exceptions_fail_closed(self):
        good_blob = "a" * 40
        bad_rows = {
            "two_columns": [("x.tgz", good_blob)],
            "bad_blob": [("x.tgz", "xyz", "SELF-249")],
            "upper_blob": [("x.tgz", "A" * 40, "SELF-249")],
            "empty_reason": [("x.tgz", good_blob, "")],
            "absolute": [("/abs/x.tgz", good_blob, "SELF-249")],
            "dotdot": [("a/../x.tgz", good_blob, "SELF-249")],
            "duplicate": [("x.tgz", good_blob, "SELF-249"), ("x.tgz", "b" * 40, "SELF-249")],
        }
        m = _mod()
        for name, rows in bad_rows.items():
            with self.subTest(name=name):
                p = self.r.exceptions(rows)
                with self.assertRaises(ValueError):
                    m.load_exceptions(p)
                rc, out, err = self.r.cli()
                self.assertEqual(rc, 2, name + " " + out + err)

    def test_15_comments_and_blank_lines(self):
        self.r.add_tar("old/x.tgz", [("f", TOKEN, "")])
        p = self.r.root / "docs" / "reviews" / "tar_header_exceptions.tsv"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("# 머리\n\n# 또 머리\nold/x.tgz\t%s\tSELF-249 기존 묶음\n\n" % self.r.blob("old/x.tgz"),
                     encoding="utf-8")
        self.assertEqual(len(_mod().load_exceptions(p)), 1)
        rc, out, err = self.r.cli()
        self.assertEqual(rc, 0, out + err)

    # ── 무엇을 읽나 ──
    def test_20_index_not_worktree(self):
        self.r.add_tar("idx.tgz", [("f", TOKEN, "")])                  # 색인 = 이름 있음
        self.r.add_tar("idx.tgz", [("f", "", "")], add=False)          # 작업 트리만 중립
        self.r.add_tar("untracked.tgz", [("f", TOKEN, "")], add=False)  # 추적 안 함 → 대상 밖
        res = _mod().scan(self.r.root)
        self.assertEqual(res["tarballs"], 1)
        self.assertEqual([v["path"] for v in res["violations"]], ["idx.tgz"])

    def test_21_symlink_skipped(self):
        target = self.r.add_tar("real/neutral.tgz", [("f", "", "")])
        link = self.r.root / "link.tgz"
        os.symlink("real/neutral.tgz", link)
        _git(self.r.root, "add", "link.tgz")
        res = _mod().scan(self.r.root)
        self.assertEqual(res["tarballs"], 1)
        self.assertTrue(target.exists())

    def test_22_git_env_ignored(self):
        other = _Repo()
        try:
            other.add_tar("other.tgz", [("f", "", "")])
            self.r.add_tar("mine.tgz", [("f", TOKEN, "")])
            rc, out, err = self.r.cli(env_extra={"GIT_DIR": str(other.root / ".git"),
                                                 "GIT_WORK_TREE": str(other.root)})
            self.assertEqual(rc, 1, out + err)
            self.assertIn("mine.tgz", out)
            self.assertNotIn("other.tgz", out)
        finally:
            other.close()

    def test_23_not_a_repo(self):
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([sys.executable, "-I", str(CHECKER), "--root", d], capture_output=True,
                               text=True, env=_clean_env())
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("git", r.stderr)                   # 검사기 자신의 거부 (파이썬의 '파일 없음' rc 2 가 아니라)
            self.assertNotIn("can't open file", r.stderr)

    def test_24_empty_repo(self):
        res = _mod().scan(self.r.root)
        self.assertEqual(res["tarballs"], 0)
        rc, out, err = self.r.cli()
        self.assertEqual(rc, 0, out + err)

    def test_25_json_output(self):
        self.r.add_tar("j.tgz", [("f", TOKEN, TOKEN)])
        rc, out, err = self.r.cli("--json")
        self.assertEqual(rc, 1)
        doc = json.loads(out)
        self.assertEqual([v["path"] for v in doc["violations"]], ["j.tgz"])
        self.assertNotIn(TOKEN, out + err)


class TestRealRepo(unittest.TestCase):
    """이 리포 자체 — 새로 넣은 묶음에 이름이 없고, 예외 목록이 SELF-249 의 기존 묶음을 넘지 않는다."""

    def test_30_repo_clean(self):
        res = _mod().scan(REPO)
        self.assertEqual(res["violations"], [], [v["path"] for v in res["violations"]])
        self.assertEqual(len(res["exempt"]) + len(res["clean"]), res["tarballs"])

    def test_31_exceptions_bounded(self):
        rows = _mod().load_exceptions(EXCEPTIONS)
        self.assertLessEqual(len(rows), 40)          # 새 예외 = 1저자 결정 + 이 숫자를 바꾸는 커밋
        self.assertTrue(rows)
        for path, (blob, reason) in rows.items():
            self.assertIn("SELF-249", reason, path)

    def test_32_cli_repo(self):
        r = subprocess.run([sys.executable, "-I", str(CHECKER)], capture_output=True, text=True,
                           env=_clean_env(), cwd=str(REPO))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=1)
