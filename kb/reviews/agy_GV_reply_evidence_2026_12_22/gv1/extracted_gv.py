# 회수 폴더 마지막 문 · 보기 (GV · 두 push 블록 같은 글 · 사용자 12-22) — <저장소> <커밋> <회수 폴더> <파일 이름 규칙> <보일 이름 규칙> : 그 커밋의 파일을 읽어 정한 이름 · 정한 글자 · JSON 꼴 · RAW_SHA256SUMS = 파일 다 를 보고, 자유 형식 로그를 통째로 찍는다 (0 다 찍음 · 1 멈춤 · 2 오류)
import hashlib, json, re, subprocess, sys
SYM = "§°±²³¹½·Å×÷ΔΣαβδεθστ–—…′⁻₀₁₂₄₅₆ℹ→↔∈−∓√∥≈≠≡≤≥⏩①②③④⑤⑥⑦⑧⑨⑩⑫⑬ⓐ─▏▎▍▌▋▊▉█⚠⛔✅✓✗⟂⟨⟩"
def odd(t):
    return ["U+%04X" % ord(c) for c in sorted(set(t)) if not (" " <= c <= "~" or c in "\t\r\n" or "\uac00" <= c <= "\ud7a3" or c in SYM)]
def main(repo, com, d, nm, vw):
    def git(*a):
        return subprocess.run(("git", "-C", repo) + a, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, check=True).stdout
    bad, out, hid, has, raw = [], [], [], {}, None
    for e in git("ls-tree", "-r", "-z", "--full-tree", com, "--", d).split(b"\0"):
        if not e:
            continue
        m, _, p = e.partition(b"\t")
        m, n = m.split(b" "), p.decode("utf-8", "backslashreplace")[len(d) + 1:]
        if m[:2] != [b"100644", b"blob"] or not re.fullmatch(nm, n):
            bad.append("%s — 정한 파일 이름 · 꼴이 아니다" % ascii(n)); continue
        b = git("cat-file", "blob", m[2].decode())
        try:
            t = b.decode("utf-8")
        except UnicodeDecodeError as x:
            bad.append("%s:%d — UTF-8 글이 아니다" % (n, b.count(b"\n", 0, x.start) + 1)); continue
        ls = t.split("\n")
        if ls[-1] == "":
            ls.pop()
        if n == "RAW_SHA256SUMS":
            raw = ls
        else:
            has[n] = hashlib.sha256(b).hexdigest()
        bad += ["%s:%d — 정한 글자 밖 %s" % (n, k, " ".join(odd(l))) for k, l in enumerate(ls, 1) if odd(l)]
        if n.endswith(".json"):
            try:
                json.loads(t)
            except ValueError:
                bad.append("%s — JSON 으로 안 읽힌다" % n)
        if re.fullmatch(vw, n):
            out.append("== %s (%d 줄)" % (n, len(ls)))
            out += ["%s:%d  %s" % (n, k, l.replace("\\", "\\\\").replace("\r", "\\r").replace("\t", "\\t")) for k, l in enumerate(ls, 1)]
        else:
            hid.append(n)
    if raw is None or sorted(raw) != sorted("%s  %s" % (h, n) for n, h in has.items()):
        bad.append("RAW_SHA256SUMS — 회수 폴더의 다른 파일 다와 하나씩 맞지 않는다 (이름 · sha256 · 줄 수)")
    if not out:
        bad.append("보일 로그가 하나도 없다 — 회수 폴더 꼴이 아니다")
    if bad:
        print("⛔ 회수 폴더가 정한 꼴 밖이다 (%d 곳) — push 안 함 (이 화면을 이 세션에 붙여 주세요)" % len(bad))
        print("\n".join("  " + x for x in bad[:40]) + ("\n  … +%d" % (len(bad) - 40) if len(bad) > 40 else ""))
        return 1
    print("\n".join(out))
    print("== 안 보인 파일 %d 개 (기계가 쓴 정한 꼴 — 글자 그대로 검사만 했다): %s" % (len(hid), " ".join(hid)))
    return 0
try:
    sys.exit(main(*sys.argv[1:]))
except Exception as e:
    print("⛔ 마지막 문 오류 (%s) — push 안 함" % type(e).__name__); sys.exit(2)
