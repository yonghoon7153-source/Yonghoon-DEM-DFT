// Run against a local preview with the same environment variables as tools/shots.mjs.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const japanese = require('../public/study-feed/japanese.v1.json');
const day = Object.keys(japanese.today.ja).find(d => japanese.today.ja[d].length);
assert(day, 'Expected at least one daily Japanese review');
const first = japanese.cards.find(c => c.id === japanese.today.ja[day][0]);
const feedPath = '/study-feed/japanese.v1.json';
const base = new URL(process.env.BASE || 'http://localhost:4173/');
assert(['localhost', '127.0.0.1', '[::1]'].includes(base.hostname), 'Use a local preview server');
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH || undefined,
  args: ['--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1, EXCLUDE [::1]'],
});
const failures = [];

// Playwright taps can scroll controls into view, masking overlaps at the initial position.
async function checkCenters(page, selector) {
  const controls = page.locator(selector);
  await controls.first().waitFor();
  const blocked = await controls.evaluateAll(nodes => nodes.filter(node => {
    const r = node.getBoundingClientRect();
    return node.matches(':disabled') || !node.contains(document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2));
  }).map(node => node.id || node.textContent.trim()));
  assert.deepEqual(blocked, [], selector);
}

async function checkRecords(page) {
  await page.getByRole('tab', { name: '내 일본어 기록', selected: true }).waitFor();
  const records = page.getByRole('tabpanel', { name: '내 일본어 기록' });
  await records.locator('.study__personal .study__card[data-face="front"]').waitFor();
  assert.equal(await records.getByRole('button', { name: '오늘', exact: true }).getAttribute('aria-pressed'), 'true');
  assert.equal(await page.locator('#words-page :is(.study__cover, .words__notebooks, .study__source[href], a[href*="notion."])').count(), 0);
  return records;
}

async function firstCardPosition(page, records) {
  await page.evaluate(() => document.fonts.ready);
  // Measure before any tap or focus. The lower part of the card may extend below a short landscape screen.
  const layout = await records.evaluate(panel => {
    const notebook = document.getElementById('words-page');
    const viewport = notebook.getBoundingClientRect();
    const rect = selector => panel.querySelector(selector).getBoundingClientRect();
    const text = rect('.study__expression');
    return {
      scroll: notebook.scrollTop, windowScroll: window.scrollY,
      fits: text.top >= Math.max(0, viewport.top) && text.bottom <= Math.min(innerHeight, viewport.bottom)
        && text.left >= 0 && text.right <= innerWidth,
      x: text.left + text.width / 2, y: text.top + text.height / 2,
      cardBottom: rect('.study__card').bottom, toolbarTop: rect('.study__toolbar').top,
      overflow: notebook.scrollWidth - notebook.clientWidth,
    };
  });
  assert.equal(layout.scroll, 0);
  assert.equal(layout.windowScroll, 0);
  assert(layout.fits, `First expression out of view: ${JSON.stringify(layout)}`);
  assert(layout.cardBottom <= layout.toolbarTop && layout.overflow <= 1,
    `Expected the card before controls without overflow: ${JSON.stringify(layout)}`);
  return layout;
}

async function checkPublicRecords(page) {
  const records = await checkRecords(page);
  const expression = records.locator('.study__expression');
  assert.equal(await expression.textContent(), first.ja.trim());
  assert.equal(await records.locator('.study__reading').textContent(), first.reading.trim());
  assert.equal(await records.getByRole('button', { name: 'English', exact: true }).count(), 0);
  const { x, y } = await firstCardPosition(page, records);
  await page.touchscreen.tap(x, y);
  assert.equal(await expression.textContent(), first.ko.trim());
}

async function checkDailyRecords(page, requests) {
  // Reverse the file order so falling back to the full deck cannot pass as today's review.
  await page.evaluate(() => {
    const ja = Object.fromEntries(Array.from({ length: 31 }, (_, i) => [i + 1, ['star', 'moon']]));
    localStorage.setItem('nihonchizu.private-deck.v1', JSON.stringify({
      schemaVersion: 1, deckId: 'mobile-test', title: '테스트 단어장', today: { ja, en: {} },
      cards: [
        { id: 'moon', ja: '月', reading: 'つき', ko: '달' },
        { id: 'star', ja: '星', reading: 'ほし', ko: '별' },
      ],
    }));
  });
  const before = requests.length;
  await page.goto('about:blank');
  await page.goto(new URL('#words', base).href);
  const records = await checkRecords(page);
  const card = records.locator('.study__card');
  const expression = card.locator('.study__expression');
  assert.equal(await expression.textContent(), '星');
  assert.equal(requests.length, before, 'A saved deck takes precedence over the public feed');
  const layout = await firstCardPosition(page, records);
  await page.touchscreen.tap(layout.x, layout.y);
  assert.equal(await card.getAttribute('data-face'), 'back');
  assert.equal(await expression.textContent(), '별');
  await records.getByRole('button', { name: '다음', exact: true }).tap();
  assert.equal(new URL(page.url()).hash, '#words');
  assert.equal(await card.getAttribute('data-face'), 'front');
  assert.equal(await expression.textContent(), '月');
  assert.equal(await records.locator('.study__count').textContent(), '2 / 2');
}

async function check(page, requests) {
  await page.clock.setFixedTime(new Date(`2026-01-${day.padStart(2, '0')}T00:30:00+09:00`));
  await page.goto(base.href);
  await page.locator('.map svg path.pref').first().waitFor();
  await page.evaluate(() => document.fonts.ready);
  for (const selector of ['.legend button', '.seg button', '.layers button', '#words-link']) {
    await checkCenters(page, selector);
  }
  assert.equal(await page.locator('#notion-link').count(), 0);
  await page.goto(new URL('#kyoto', base).href);
  await page.locator('#panel .ph__name').waitFor();
  assert.equal(await page.locator('#panel .word-save').count(), 0);
  await page.tap('#panel-close');

  assert.equal(requests.length, 0, 'No Japanese feed while the map is open');
  await page.tap('#words-link');
  await page.waitForURL(url => url.hash === '#words');
  await checkPublicRecords(page);
  assert.deepEqual(requests, ['GET']);
  assert.equal(await page.locator('.study [role="tab"]').filter({ hasText: /^(지도 단어|한자)$/ }).count(), 0);

  const conversation = page.getByRole('tab', { name: '생활회화' });
  const cards = page.getByRole('tabpanel', { name: '생활회화' });
  const star = cards.locator('.study__scene .word-save');
  await conversation.tap();
  await cards.getByRole('button', { name: '전체', exact: true }).tap();
  const expression = await cards.locator('.study__expression').textContent();
  await star.tap();
  assert.equal(await star.getAttribute('aria-pressed'), 'true');

  // Test a cold legacy bookmark without clearing this browser's conversation bookmarks.
  await page.evaluate(() => localStorage.removeItem('nihonchizu.public-japanese.v1'));
  await page.goto('about:blank');
  await page.goto(new URL('#words/notion', base).href);
  await checkPublicRecords(page);
  assert.deepEqual(requests, ['GET', 'GET']);
  await conversation.tap();
  await cards.getByRole('button', { name: '저장한 단어', exact: true }).tap();
  assert.equal(await cards.locator('.study__count').textContent(), '1 / 1');
  assert.equal(await cards.locator('.study__expression').textContent(), expression);
  assert.equal(await star.getAttribute('aria-pressed'), 'true');

  await page.tap('.words__back');
  // Wait for search handlers as well as the input to be ready.
  const search = page.locator('#search-input[role="combobox"]');
  await search.fill('오모테산도');
  await search.press('Enter');
  // This is where the original note sits in the user's tree.
  await page.locator('#modal .t23__ward.is-selected[aria-label="台東区"]').waitFor();
  const chip = '#modal .t23__card .nchip.is-flash';
  await checkCenters(page, chip);
  assert.equal(await page.textContent(chip + ' .nchip__t'), '表参道');
  await page.tap('.modal__close');

  for (const [query, selector, value] of [
    ['ぎゅうたん', '#panel .nchip.is-flash .nchip__t', '牛タン'],
    ['신후지역', '#panel details[open] [data-station].is-flash', '新富士'],
    ['8月2日', '#modal .is-flash .fes__name', '青森ねぶた祭'],
  ]) {
    await search.fill(query);
    await search.press('Enter');
    const node = page.locator(selector);
    await node.waitFor();
    assert((await node.textContent()).includes(value), query);
    await checkCenters(page, selector);
  }
  await checkDailyRecords(page, requests);
}

try {
  for (const [width, height] of [[320, 568], [390, 844], [568, 320], [667, 375], [844, 390], [768, 1024]]) {
    const size = `${width}×${height}`;
    const page = await browser.newPage({ viewport: { width, height }, locale: 'ko-KR', hasTouch: true, isMobile: true, reducedMotion: 'reduce' });
    page.setDefaultTimeout(10000);
    page.on('pageerror', error => failures.push(`${size} ${error.message}`));
    const requests = [];
    await page.route('**/*', route => {
      const request = route.request(), url = new URL(request.url());
      if (request.method() !== 'GET' || /(^|\.)notion\.(com|so|site)$/.test(url.hostname)) {
        failures.push(`${size} unexpected ${request.method()} to ${url.hostname}`);
        return route.abort();
      }
      if (url.origin !== base.origin) return route.abort();
      if (url.pathname === feedPath) requests.push(request.method());
      else if (url.pathname.includes('/study-feed/')) {
        failures.push(`${size} unexpected study feed`);
        return route.abort();
      }
      return route.continue();
    });
    try { await check(page, requests); console.log(`${size} OK`); }
    catch (error) { failures.push(`${size} ${error.message}`); }
    finally { await page.close(); }
  }
} finally { await browser.close(); }
if (failures.length) throw new Error(failures.join('\n'));
