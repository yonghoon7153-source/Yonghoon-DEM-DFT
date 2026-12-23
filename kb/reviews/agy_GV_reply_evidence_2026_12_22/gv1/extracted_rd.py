import bisect, hashlib, ipaddress, os, re, subprocess, sys
NC = rb"A-Za-z0-9._-"
WCH = re.compile(rb"[A-Za-z0-9]")   # 'a::b' 를 C++ · Fortran 이름으로 볼 앞 글자 — '_' 는 라벨 구분자라 안 든다 ('peer_fe80::7' 은 주소)
QE_V = b"7.4.1"   # 확인한 QE 빌드 판 (실행기 기본 PW = ~/apps/qe-7.4.1-gpu · 402147 실물 머리 줄 'v.7.4.1') — 판이 바뀌면 블록을 새로 낸다
HEAD = re.compile(rb"(?:[ \t]*\r?\n)*[ \t]*Program PWSCF v\.(?P<v>[0-9]+(?:\.[0-9]+){1,4}) starts on ")   # QE 머리 줄 — 파일 맨 앞 (빈 줄만 앞에) 하나
def steps(g):  # 이 잡의 단계 출력 이름 — 봉인한 SHA256SUMS (① 이 sha256sum -c · 봉인 sha256 으로 확인 · 가림이 못 바꾼다) 의 'NN_<이름>.in' 줄 → 'NN_<이름>.out' (잡 폴더 파일 목록이 아니다)
    st = set()
    try:
        ls = open(os.path.join(g, "SHA256SUMS"), "rb").read().decode("utf-8", "replace").splitlines()
    except OSError:
        return st
    for x in ls:
        m = re.fullmatch(r"[0-9a-f]{64}  ([0-9][0-9]_[A-Za-z0-9_.-]+)\.in", x)
        if m:
            st.add(m.group(1) + ".out")
    return st
def ver_spans(n, b, st):  # 주소 검사에서 뺄 단 하나의 자리 — 이 잡 단계 출력 (st) 맨 앞 머리 줄의 판 = 확인한 빌드 판 (QE_V) 과 글자까지 같을 때만
    m = HEAD.match(b) if n in st else None
    return [m.span("v")] if m and m.group("v") == QE_V else []
def shown(n):  # 화면에 찍는 파일 이름 — ASCII · 한글 음절 밖 글자 (제어 글자 · 못 푼 바이트 …) 는 '?'
    return re.sub("[^ -~\uac00-\ud7a3]", "?", n)
def v6(c):
    try:
        ipaddress.IPv6Address(c.decode("ascii"))
    except ValueError:
        return False
    return True
def v6_in(t):  # t 를 ':' · '.' 경계 (처음 · 그 뒤 / 그 앞 · 끝) 로 자른 조각 가운데 IPv6 가 있나 — 조각은 45 자 안 (IPv6 글의 최대) ·
    cut = [k for k in range(len(t)) if t[k:k + 1] in (b":", b".")]   # 45 자 안에 콜론 둘이 없는 자리와 ':::' 가 든 조각은 건너뛴다 (IPv6 일 수 없다 · 긴 토막도 금방 끝난다)
    col = [k for k in cut if t[k:k + 1] == b":"]
    en = cut + [len(t)]
    e0 = 0
    for i in [0] + [k + 1 for k in cut]:
        while e0 < len(en) and en[e0] <= i:
            e0 += 1
        c2 = bisect.bisect_left(col, i) + 1
        if c2 >= len(col) or col[c2] - i > 44:
            continue
        for q in range(e0, len(en)):
            j = en[q]
            c = t[i:j]
            if j - i > 45 or b":::" in c:
                break
            if c.count(b":") >= 2 and c != b"::" and v6(c):
                return True
    return False
def ip_hits(b, spans):  # 주소 꼴 자리 — 구두점 · 대괄호 · % 영역 이름 · 라벨 구분자 (= _ - / 공백 …) 에서 떼어 판정: IPv4 = 점 네 토막 (앞뒤 점 = 문장 부호 · 토막 0–255) ·
    out = []           #   IPv6 = 16 진 · 콜론 · 점 토막을 ':' · '.' 경계로 다 잘라 (라벨 뒤 · 파일 확장자 · 포트 앞 — 'peer=2001:db8::7.conf' · '<주소>.csv' · '<주소>.22' · 45 자 안) ipaddress 로 (축약 · 확장 · 대문자 · IPv4 꼬리) ·
    for m in re.finditer(rb"[0-9.]+", b):   #   '::' 하나와 영문자 · 숫자에 바로 붙은 콜론 둘 토막 'a::b' (C++ · Fortran 이름 · 앞에 점이 오면 안 붙은 것) 는 뺀다
        ps = m.group(0).split(b".")   # 앞뒤 점 (문장 끝) 은 빈 토막이 되어 창에 안 든다
        for j in range(len(ps) - 3):
            q = ps[j:j + 4]
            if all(re.match(rb"[0-9]{1,3}\Z", x) and int(x) <= 255 for x in q):
                at = m.start() + sum(len(x) + 1 for x in ps[:j])
                if not any(a <= at and at + len(b".".join(q)) <= z for a, z in spans):
                    out.append(at)
                    break
    for m in re.finditer(rb"[0-9A-Fa-f:.]+", b):
        t = m.group(0).strip(b".")
        s = m.start() + len(m.group(0)) - len(m.group(0).lstrip(b"."))   # 앞 점 (라벨 뒤 점 · 문장) 을 뗀 자리 — 그 앞 글자 (점) 는 영문자가 아니라 안 붙은 것
        if t.count(b":") < 2 or (t.count(b":") == 2 and WCH.match(b[s - 1:s])):   # 맨 앞이면 b[-1:0] = 빈 조각 (안 걸림)
            continue
        if v6_in(t):
            out.append(m.start())
    return out
def species(p):  # 입력 ATOMIC_SPECIES → {원소: UPF} · 카드가 하나가 아니거나 줄이 없거나 원소가 겹치면 None (gb_rigid_separation._input_species 와 같은 꼴)
    try:
        ls = open(p, "rb").read().decode("utf-8", "replace").split("\n")
    except OSError:
        return None
    ix = [i for i, x in enumerate(ls) if x.strip().upper() == "ATOMIC_SPECIES"]
    if len(ix) != 1:
        return None
    sp = {}
    for x in ls[ix[0] + 1:]:
        m = re.fullmatch(r"[ \t]*([A-Za-z][A-Za-z0-9_]*)[ \t]+[0-9.eEdD+-]+[ \t]+(\S+)[ \t]*(?:!.*)?\r?", x)
        if not m:
            break
        if m.group(1) in sp:
            return None
        sp[m.group(1)] = m.group(2)
    return sp or None
def say(m):  # 화면 줄은 UTF-8 바이트로 (C 로캘의 옛 python 에서도 안 깨짐)
    sys.stdout.flush()
    sys.stdout.buffer.write((m + "\n").encode("utf-8", "replace"))
    sys.stdout.buffer.flush()
def die(m):
    say("⛔ " + m)
    sys.exit(3)
def variants(p):  # 경로 하나의 별칭: 그대로 · 링크를 앞에서부터 한 단씩 푼 중간 경로 · 실제 경로 (realpath) — 다 그 실제 폴더로 풀리는 것만 (링크 대상의 '..' 을 글자로 줄인
    rp = os.path.realpath(p)  # 경로 base/b/c/../home → base/b/home 는 다른 폴더라 뺀다 · 별칭은 가림에만 쓴다 · 신원 대조는 ppid)
    v = {p, rp}
    q = p
    for _ in range(40):
        a = q.split("/")
        for i in range(2, len(a) + 1):
            pre = "/".join(a[:i])
            if os.path.islink(pre):
                q = os.path.normpath(os.path.join(os.path.dirname(pre), os.readlink(pre))) + "".join("/" + x for x in a[i:])
                v.add(q)
                break
        else:
            break
    return [x for x in v if x.startswith("/") and x.strip("/") and os.path.realpath(x) == rp]
def table(nj, ph):  # 별칭 → 바꿀 글 (홈 → ~ · 홈/work → ~/work · 잡 폴더 → ~/work/ibb_jobs/<이름>_<번호>) · 홈 = $HOME (끝 / 뺌) 과 passwd 의 홈
    h = os.environ.get("HOME", "").rstrip("/")
    if not h.startswith("/"):
        die("HOME 이 절대 경로가 아니다 — 가림을 못 정한다 (회수 안 함)")
    t = {}
    for home in [h] + ([ph.rstrip("/")] if ph.rstrip("/").startswith("/") else []):
        for sub, rep in (("", "~"), ("/work", "~/work"), ("/work/ibb_jobs/" + nj, "~/work/ibb_jobs/" + nj)):
            for x in variants(home + sub):
                if t.setdefault(x, rep) != rep:
                    die("홈 경로 별칭 하나가 두 자리로 풀린다 — 가림을 못 정한다 (회수 안 함)")
    return t
def keys(t):
    return sorted(t, key=lambda k: (-len(k), k))
md, a = sys.argv[1], sys.argv[2:]
if md == "names":  # 잡 폴더 이름 목록 (NUL 끝 · 맨 위 다 + 한 단 아래 .EXIT) — 줄바꿈 · 제어 글자 · 못 푼 바이트가 든 이름이면 멈춘다 (이름이 collect_<번호>.txt · RAW_SHA256SUMS 에 한 줄로 들어간다)
    bad = [n for n in open(a[0], "rb").read().decode("utf-8", "surrogateescape").split("\0") if re.search("[\x01-\x1f\x7f-\x9f\udc80-\udcff]", n)]
    if bad:
        die("잡 폴더 이름에 줄바꿈 · 제어 글자가 있다: %s — 회수 안 함 (원본은 잡 폴더에 그대로 · 이 세션에 붙여 주세요)" % " ".join(shown(n) for n in bad[:5]))
elif md == "same":  # 잡 폴더 (맨 위 보통 파일 · *.EXIT 빼고) = 스냅숏 (이름 · 바이트)
    jd, s = a
    x = sorted(e.name for e in os.scandir(jd) if e.is_file(follow_symlinks=False) and not e.name.endswith(".EXIT"))
    y = sorted(os.listdir(s))
    d = sorted(set(x) ^ set(y)) + [n for n in x if n in y and open(os.path.join(jd, n), "rb").read() != open(os.path.join(s, n), "rb").read()]
    if d:
        say("⛔ 잡 폴더가 회수 중에 바뀌었다 (스냅숏과 다름: %s) — 회수 안 함 · 잡 폴더에 쓰는 것이 없는지 본 뒤 다시" % " ".join(shown(n) for n in d[:8]))
        sys.exit(1)
elif md == "redact":  # 스냅숏 → 가린 사본 (별칭을 긴 것부터 · 글자 그대로 · 경로 경계에서만)
    nj, s, g, ph = a
    t = table(nj, ph)
    rx = re.compile(rb"(?<![" + NC + rb"])(" + b"|".join(re.escape(os.fsencode(k)) for k in keys(t)) + rb")(?![" + NC + rb"])")
    tb = dict((os.fsencode(k), os.fsencode(v)) for k, v in t.items())
    names = sorted(os.listdir(s))
    r = [n for n in names if re.fullmatch(r"redaction_proof\.txt|RAW_SHA256SUMS|(collect|sacct)_[0-9]+\.txt|legacy_parent_proof\.json|(rerun|stress)_ledger\.json", n)]
    if r:
        die("잡 폴더에 회수가 쓰는 이름이 이미 있다: %s — 덮지 않는다 (회수 안 함)" % " ".join(r))
    ch = []
    for n in names:
        b = open(os.path.join(s, n), "rb").read()
        o = rx.sub(lambda m: tb[m.group(1)], b)
        with open(os.path.join(g, n), "xb") as f:
            f.write(o)
        if o != b:
            ch.append(n)
    bad = [n for n in ch if re.search(r"\.(in|receipt|postcheck)$|^(SHA256SUMS|PSEUDO_SHA256|manifest\.json|R0\.txt)$", n)]
    if bad:
        die("가림이 봉인 · 영수증 파일을 바꿨다: %s — 그 파일은 그대로여야 한다 (회수 안 함)" % " ".join(bad))
    open(os.path.join(os.path.dirname(g), "nk"), "w").write("%d %d\n" % (len(names), len(ch)))
elif md == "ppid":  # 가리기 전 PP 신원 — 스냅숏 .out 의 PP 줄 (QE 가 적은 원래 경로) 폴더 = 이 잡 폴더 실제 경로/pseudo_local (글자 그대로 · 별칭 안 씀) ·
    jd, s = a                                     #   그 폴더 = 지금 있는 보통 폴더 · 파일 이름 = 그 단계 .in 의 원소별 UPF (ATOMIC_SPECIES) · 스냅숏 PSEUDO_SHA256 목록 안
    pl = os.path.join(os.path.realpath(jd), "pseudo_local")
    if not os.path.isdir(pl) or os.path.realpath(pl) != pl:   # 부모는 이미 실제 경로라 링크면 realpath 가 달라진다
        die("가리기 전 PP 신원을 못 정한다 — 잡 폴더에 pseudo_local (보통 폴더) 이 없다 (회수 안 함 · 원본은 잡 폴더에 그대로 · 먼저 보존 블록으로 보존 · 이 세션에 붙여 주세요)")
    lst = set()
    for x in open(os.path.join(s, "PSEUDO_SHA256"), "rb").read().decode("utf-8", "replace").splitlines():
        m = re.fullmatch(r"[0-9a-f]{64}  (\S+)", x.strip())
        if m:
            lst.add(m.group(1))
    bad, npp = [], 0
    for n in sorted(os.listdir(s)):
        if not n.endswith(".out"):
            continue
        b = open(os.path.join(s, n), "rb").read()
        bl = re.findall(rb"PseudoPot\.[ \t]*#[ \t]*[0-9]+[ \t]+for[ \t]+(\S+)[ \t]+read from file:[ \t]*\r?\n[ \t]*(\S+)[ \t]*\r?\n", b)   # 머리 수 = 읽은 수 는 pp 가 먼저 본다
        if not bl:
            continue
        sp = species(os.path.join(s, n[:-4] + ".in"))
        if sp is None:
            bad.append(n + "(입력 ATOMIC_SPECIES)")
            continue
        seen = set()
        for el, q in bl:
            el, q = el.decode("utf-8", "replace"), os.fsdecode(q)
            if os.path.dirname(q) != pl:
                bad.append("%s(%s 폴더)" % (n, el))
            elif el in seen or sp.get(el) != os.path.basename(q) or os.path.basename(q) not in lst:
                bad.append("%s(%s 파일)" % (n, el))
            seen.add(el)
        npp += len(bl)
    if bad:
        die("가리기 전 PP 신원이 이 잡의 pseudo_local · 입력 원소 · PP 목록과 안 맞는 출력: %s — 회수 안 함 (원본은 잡 폴더에 그대로 · 이 세션에 붙여 주세요)" % " ".join(bad[:8]))
    open(os.path.join(os.path.dirname(s), "nppid"), "w").write("%d\n" % npp)
elif md == "pp":  # 가린 .out 의 PP 줄 = 이 잡의 pseudo_local (~/work/ibb_jobs/<이름>_<번호>/pseudo_local/<파일>) · 'PseudoPot. #' 수 = 읽은 PP 수
    nj, g = a
    w = "~/work/ibb_jobs/%s/pseudo_local/" % nj
    bad, npp = [], 0
    for n in sorted(os.listdir(g)):
        if not n.endswith(".out"):
            continue
        b = open(os.path.join(g, n), "rb").read()
        ps = re.findall(rb"PseudoPot\.[ \t]*#[ \t]*[0-9]+[ \t]+for[ \t]+\S+[ \t]+read from file:[ \t]*\r?\n[ \t]*(\S+)[ \t]*\r?\n", b)
        ok = len(re.findall(rb"PseudoPot\.\s*#", b)) == len(ps)
        for p in ps:
            p = p.decode("utf-8", "replace")
            ok = ok and p.startswith(w) and "/" not in p[len(w):] and p[len(w):] not in ("", ".", "..")
        npp += len(ps)
        if not ok:
            bad.append(n)
    if bad:
        die("PP 를 이 잡의 pseudo_local 밖에서 읽은 출력: %s — 현행 실행기 잡이 아니거나 PP 줄이 깨졌다 (회수 안 함 · 이 세션에 붙여 주세요)" % " ".join(bad))
    open(os.path.join(os.path.dirname(g), "npp"), "w").write("%d\n" % npp)
elif md == "check":  # 글자 그대로 검사 (회수 검사 계약 1) — 내용과 파일 이름: 홈 경로 별칭 (어디든) · 계정 · 호스트 이름 (긴 이름 · 첫 마디 · 대소문자 무시 · 앞뒤가 영문자 · 숫자가 아님 — '_' 도 경계) ·
    nj, g, u, ph, hn = a   # 주소 꼴 (ip_hits · 검증한 판 자리 하나만 뺌) · 서식은 안 푼다 · 주소는 조회하지 않는다 (꼴이면 무엇이든 멈춘다)
    t, st = table(nj, ph), steps(g)
    def wd(x):
        return re.compile(rb"(?<![A-Za-z0-9])" + re.escape(os.fsencode(x)) + rb"(?![A-Za-z0-9])", re.I)
    pats = [("홈 경로가 남았다", re.compile(b"|".join(re.escape(os.fsencode(k)) for k in keys(t)))), ("계정 이름이 남았다", wd(u))]
    pats += [("호스트 이름이 남았다", wd(h)) for h in sorted(set([hn, hn.split(".")[0]])) if h.lower() not in ("", "localhost", "localhost.localdomain")]
    hit = {}
    def add(lab, w):   # 같은 자리는 한 번만
        if w not in hit.setdefault(lab, []):
            hit[lab].append(w)
    for n in sorted(os.listdir(g)):
        b, nb, sn = open(os.path.join(g, n), "rb").read(), os.fsencode(n), shown(n)
        for lab, x in pats:
            if x.search(nb):
                add(lab, sn + "(파일 이름)")
            for k, m in enumerate(x.finditer(b)):
                if k == 3:
                    break
                add(lab, "%s:%d" % (sn, b.count(b"\n", 0, m.start()) + 1))
        if ip_hits(nb, []):
            add("IP 주소 꼴이 있다", sn + "(파일 이름)")
        for at in ip_hits(b, ver_spans(n, b, st))[:3]:
            add("IP 주소 꼴이 있다", "%s:%d" % (sn, b.count(b"\n", 0, at) + 1))
    for lab in sorted(hit, key=([l for l, _ in pats] + ["IP 주소 꼴이 있다"]).index):
        say("⛔ %s (파일:줄 %s)" % (lab, " ".join(hit[lab][:5])))
    sys.exit(1 if hit else 0)
elif md == "one":  # 영수증 · 사후 검사 일대일 — 목록 find 가 한 줄만 내고 실패해도 그 목록으로 증명을 만들어 보내지 않게
    s, g, rl, bf = a   #   ③ 결속 목록 (차례 그대로 · 같은 이름 둘 없음) = 스냅숏 find 목록 (NUL 끝 · 끝 코드는 셸이 봄) = 스냅숏 · 가린 사본을 따로 연 목록 (보통 파일 · 이름)
    def own(d):
        return sorted(n for n in os.listdir(d) if re.search("\\.(receipt|postcheck)\\Z", n) and os.path.isfile(os.path.join(d, n)) and not os.path.islink(os.path.join(d, n)))
    rb = open(rl, "rb").read()
    fl = [os.fsdecode(x) for x in rb.split(b"\0")[:-1]] if rb.endswith(b"\0") or not rb else None
    bl = [x.split(" ")[0] for x in open(bf, "rb").read().decode("utf-8", "surrogateescape").split("\n") if x]
    if fl is None or bl != fl or len(set(fl)) != len(fl) or set(fl) != set(own(s)) or own(s) != own(g):
        die("영수증 · 사후 검사가 결속 목록 · 스냅숏 · 가린 사본에서 일대일이 아니다 (결속 %d · 목록 %s · 스냅숏 %d · 가린 사본 %d) — 회수 안 함 (목록을 못 읽었거나 빠지거나 겹침 · 이 세션에 붙여 주세요)" % (len(bl), "깨짐" if fl is None else len(fl), len(own(s)), len(own(g))))
elif md == "proof":  # 쓴 가린 회수 증명 다시 보기 — 결속 목록 · 가린 사본에서 바이트를 다시 만들어 같을 때만 ·
    g, bf, jb, nm = a   #   머리 두 줄 · BOUND 줄 = 가림이 바꾼 출력만 (red ≠ raw · 결속 차례 그대로 — 안 바뀐 출력은 판독이 OUT_SHA256 직접 일치로 받는다) ·
    #   증명 줄이 없으면 증명 파일도 없음 · 결속 이름 앞 글자 [A-Za-z0-9_] · 영수증 줄기 = 출력 줄기 · 같은 영수증 둘 없음 (판독이 거부하는 꼴)
    pf = os.path.join(g, "redaction_proof.txt")
    rows = [x.split(" ") for x in open(bf, "rb").read().decode("utf-8", "replace").split("\n") if x]
    want, seen = ["SCHEMA=gb_relax redaction-proof v1", "JOB=%s %s" % (jb, nm)], set()
    for w in rows:
        if len(w) != 3 or not re.fullmatch("[A-Za-z0-9_][A-Za-z0-9_.-]*\\.(receipt|postcheck)", w[0]) or not re.fullmatch("[A-Za-z0-9_][A-Za-z0-9_.-]*\\.out", w[1]) or not re.fullmatch("[0-9a-f]{64}", w[2]):
            die("결속 목록 줄 꼴이 틀렸다 — 회수 안 함 (가린 회수 증명을 못 세운다)")
        if w[0].rsplit(".", 1)[0] != w[1][:-4] or w[0] in seen:
            die("결속 목록에 같은 영수증이 둘이거나 영수증 · 사후 검사 줄기 ≠ 출력 줄기 (%s) — 회수 안 함" % w[0])
        seen.add(w[0])
        rd = hashlib.sha256(open(os.path.join(g, w[1]), "rb").read()).hexdigest()
        if rd != w[2]:
            want.append("BOUND %s OUT_SHA256 %s raw=%s red=%s" % (w[0], w[1], w[2], rd))
    if len(want) == 2:
        if os.path.lexists(pf):
            die("가림이 바꾼 출력이 없는데 가린 회수 증명이 있다 — 회수 안 함")
        sys.exit(0)
    if os.path.islink(pf) or not os.path.isfile(pf) or open(pf, "rb").read() != ("\n".join(want) + "\n").encode("utf-8"):
        die("가린 회수 증명 (redaction_proof.txt) 이 결속 목록 · 가린 사본과 다르다 — 줄 꼴 · 값이 깨졌다 (회수 안 함 · 이 세션에 붙여 주세요)")
elif md == "final":  # 보낼 커밋 다시 대조 — 부모 = 받은 판 (BASE) 하나 · 메시지 · 작성자 · 커미터 · 바뀐 것 = 회수 폴더에 더한 파일 (가린 사본 이름 그대로) ·
    w, base, nc, dst, g, msg = a  # blob = 가린 사본 바이트 (git hash-object --no-filters — core.autocrlf · .gitattributes 가 바꾼 blob 을 잡는다) · 맞을 때만 그 SHA 를 로컬 회수 ref 에 둔다 (push 는 push 블록이 다시 대조한 뒤)
    def git(*x, **k):
        return subprocess.check_output(("git", "-C", w) + x, **k)
    bad = []   # 작성자 · 커미터 (= ibb) 는 이 바로 앞 셸 줄이 같은 커밋 (NC) 으로 본다
    if git("rev-list", "--parents", "-n", "1", nc).split() != [nc.encode(), base.encode()]:
        bad.append("부모 (받은 판 + 커밋 하나)")
    if git("cat-file", "commit", nc).partition(b"\n\n")[2] != msg.encode("utf-8") + b"\n":
        bad.append("메시지")
    pre = os.fsencode(dst) + b"/"
    want = sorted(os.fsencode(n) for n in os.listdir(g))
    d = git("diff-tree", "-r", "-z", "--no-renames", "--name-status", base, nc).split(b"\0")[1:-1:2]   # 바뀐 경로만 (회수 폴더는 받은 판에 없다 — ④ · 그 아래는 다 더한 것)
    if any(not x.startswith(pre) for x in d) or sorted(x[len(pre):] for x in d) != want:
        bad.append("파일 집합 (회수 폴더에 더한 것 = 가린 사본)")
    tr = {}
    for e in git("ls-tree", "-r", "-z", "--full-tree", nc, "--", dst).split(b"\0"):
        if e:
            m, _, q = e.partition(b"\t")
            tr[q[len(pre):]] = tuple(m.split(b" "))
    hs = git("hash-object", "--no-filters", "--stdin-paths", input=b"".join(os.path.join(os.fsencode(g), n) + b"\n" for n in want)).split()
    ob = [n.decode("utf-8", "replace") for n, h in zip(want, hs) if tr.get(n) != (b"100644", b"blob", h)]   # 가린 사본은 다 보통 파일 (0644)
    if ob:
        bad.append("blob ≠ 가린 사본 (%s)" % " ".join(ob[:5]))
    if bad:
        die("보낼 커밋이 대조한 것과 다르다: %s — push 안 함 (커밋은 ~/work/wt_fetch 에 남는다 · 이 세션에 붙여 주세요)" % " · ".join(bad))
else:
    die("rd.py 모드 '%s' 를 모른다" % md)