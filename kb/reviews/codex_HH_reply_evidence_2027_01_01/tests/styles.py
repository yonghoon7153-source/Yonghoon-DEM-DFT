from boot import *
# Minimal templates. No project HTML needed. Only the placeholder snippets the readers require.
dc=B/'docs/collab'
wfile=write(B/'where.json',{k:'—' for k in ['NEXT','PREV']+[v+str(i) for v in 'ST' for i in range(1,10)]})
write(dc/'zn_day02_2026_12_24.html','''<html><head><title>Zn 분리막 바인더 계산 2일차</title><style>
table.checks th:first-child { width: 42%; }
table.checks th:nth-child(2), table.checks th:nth-child(3) { width: 21%; }
table.steps th, table.steps td, table.checks th:first-child { width: 100%; }
</style></head><body>Mock</body></html>''')
write(dc/'zn_day03_2026_12_29.html','<style>\na.get { color: blue; }\n</style><body>Mock</body>')
def visible(html):return re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',html))
def page(n,x,*a,day=6):
    path=write(B/(n+'_mock.json'),x)
    dest=B/(n+'.html')
    if dest.exists():dest.unlink()
    code,o,msg=cli('lines/'+n+'_page',path,dest,'2099-01-01','--day',day,'--where',wfile,*a)
    if code:raise ValueError((code,msg[-800:],o[-200:]))
    html=dest.read_text('utf8')
    return visible(html[html.index('<body'):]),html
