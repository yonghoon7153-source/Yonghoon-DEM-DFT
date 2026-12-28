#!/usr/bin/env bash
# land_zn.sh <세트: zn_step2d_2026_12_28> <기계: hit2|kgy|gabia> [nofetch] — 올라온 Zn 묶음을 확인만 한다: 받기 → 지문 → 누출 → 풀기 → 종마다 훑기 폭. 에너지는 찍지 않는다 (열 종이 다 모인 뒤에만 읽는다)
cd "$(dirname "$0")/../.." || exit 1; SET=$1; L=$2; B=claude/friendly-meitner-lldvar
if [ "$3" != nofetch ]; then git fetch -q origin $B && { [ -z "$(git log --oneline FETCH_HEAD..HEAD)" ] && git merge --ff-only -q FETCH_HEAD || echo "⚠ 내 커밋이 앞서 있다 — 합치기를 손으로"; }; fi
git log -1 --format='끝 판 %h %ci %s'
D=$(ls -d db/raw/$SET/${L}_* 2>/dev/null | tail -n 1); [ -d "$D" ] || { echo "⛔ 아직 없다: db/raw/$SET/${L}_*"; exit 3; }
echo "폴더 $D · 파일 $(find "$D" -type f | wc -l) · $(du -sh "$D" | cut -f1) · $(cat "$D/END.txt" 2>/dev/null | head -1)"
( cd "$D" && sha256sum -c --quiet SHA256SUMS && echo "✅ 지문 다 맞음 ($(wc -l < SHA256SUMS))" || echo "⛔ 지문이 어긋난다" )
python3 -B - "$D" <<'P'
import sys, os, re, lzma, json
d = sys.argv[1]; ip = re.compile(rb'(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])'); at = re.compile(rb'\b(?:root|kgy|bml|yonghoon\w*)@|ssh\s+-p|\bDESKTOP-\w+|\w*server\d*\b|/home/\w+|/Users/\w+|gh[pousr]_\w{10,}|github_pat_\w+', re.I)
bad = {}; n = 0
for r, _, fs in os.walk(d):
    for f in fs:
        p = os.path.join(r, f); b = lzma.open(p).read() if f.endswith('.xz') else open(p, 'rb').read(); n += 1
        for x in set(ip.findall(b)) | set(at.findall(b)): bad.setdefault(x.decode('utf-8', 'replace'), []).append(p)
c = json.load(open(os.path.join(d, 'COLLECT.json'), encoding='utf-8')); print('잡', c.get('jobs'), '· 가린 곳', c.get('redactions'), '· 러너', c.get('runner'))
print('✅ 누출 없음 (눌린 것도 풀어서 %d 파일)' % n if not bad else '⚠ 볼 것: ' + ' · '.join('%s ×%d (%s)' % (k, len(v), os.path.relpath(v[0], d)) for k, v in list(bad.items())[:12]))
P
U=${ZN_LAND:-/tmp/zn_land}/${SET}_$L; mkdir -p "${U%/*}"; [ -e "$U" ] || python3 -B tools/zn/zn_collect.py --unpack "$D" --to "$U" | tail -n 2
case $SET in zn_step2*) python3 -B tools/zn/zn_funnel.py read db/inputs/$SET --work "$U" --json "$U.json" > "$U.txt" 2>&1; echo "판독 rc $?"; python3 -B - "$U.json" <<'P'
import json, sys
for x in json.load(open(sys.argv[1], encoding='utf-8'))['species']:
    left = len(x.get('남은_잡') or []); g = {k: v.get('훑기_폭_eV') for k, v in x['고른_것'].items()}; d = x.get('두_규칙의_차_eV')
    if not x.get('답'): print('  %-14s 아직 (남은 잡 %d)' % (x['종'], left)); continue
    print('  %-14s 훑기 폭 %s%s · 민 것 %d · 버린 것 %d · 남은 잡 %d' % (x['종'], ' · '.join('%s %s%s' % (k, '—' if w is None else '%.3f eV' % w, ' ⚠ > 0.05' if w and w > .05 else '') for k, w in g.items()),
          '' if d is None else ' · 두 고르기의 차 %.3f' % d, len(x['민_것']), len(x['버린_것']), left))
P
;; esac
