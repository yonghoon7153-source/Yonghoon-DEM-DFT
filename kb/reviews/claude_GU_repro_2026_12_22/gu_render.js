// GU 재현 — 독립 렌더러: Markdown = commonmark.js (참조 구현) → HTML, HTML → Chromium innerText. 회수 블록 코드와 아무것도 나눠 쓰지 않는다.
// node gu_render.js <in.json [{id, kind, text}]> <out.json {id: 보이는 글}> · commonmark 자리 = 환경 변수 CM (기본 require)
const fs = require('fs');
const cm = require(process.env.CM || 'commonmark');
const { chromium } = require('playwright');
(async () => {
  const cases = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), out = {};
  const b = await chromium.launch(), p = await b.newPage();
  for (const c of cases) {
    const html = c.kind === 'md' ? new cm.HtmlRenderer().render(new cm.Parser().parse(c.text)) : c.text;
    await p.setContent('<!doctype html><body>' + html, { waitUntil: 'domcontentloaded' });
    out[c.id] = await p.evaluate(() => document.body.innerText);
  }
  await b.close();
  fs.writeFileSync(process.argv[3], JSON.stringify(out, null, 1));
})().catch(e => { console.error(String(e)); process.exit(1); });
