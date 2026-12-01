import re, sys
pk = open(sys.argv[1], encoding='utf-8').read()
rd = open(sys.argv[2], encoding='utf-8').read()
m_fail = re.search(r'실패 시: "(.+?)"', pk)
m_succ = re.search(r'성공 시: "(.+?)"', pk)
fail = m_fail.group(1)
print('packet fail sentence len', len(fail))
print('verbatim in README:', fail in rd)
# find README sentence
m = re.search(r'\*"(The 49-disk FE reference.+?)"\*', rd)
r = m.group(1)
print('README sentence == packet:', r == fail)
if r != fail:
    for i,(a,b) in enumerate(zip(r, fail)):
        if a!=b:
            print('first diff at', i, repr(r[i-10:i+10]), repr(fail[i-10:i+10])); break
print('success sentence present in README:', m_succ.group(1) in rd)
for w in ['전수', '정식', '공식', '확증', '좌굴', '최초', '완주', 'Euler', '독립', '동등', '연성 페널티', 'PASS', 'EXCEED', '기술 비율', '36', 'MPM', '비평형', '1저자', 'GO']:
    print(w, [i+1 for i,l in enumerate(rd.splitlines()) if w in l])
