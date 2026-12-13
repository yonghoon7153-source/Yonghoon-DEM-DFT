// Run against a local preview with the same environment variables as tools/shots.mjs.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const words = require('../data/words.json');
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
  const source = records.locator('.study__connect a[href]');
  await source.waitFor({ state: 'visible' });
  assert.equal(await source.getAttribute('href'), words.today.url);
}

async function check(page) {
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

  await page.tap('#words-link');
  await page.waitForURL(url => url.hash === '#words');
  await checkRecords(page);
  assert.equal(await page.locator('.study [role="tab"]').filter({ hasText: /^(지도 단어|한자)$/ }).count(), 0);

  const conversation = page.getByRole('tab', { name: '생활회화' });
  const cards = page.getByRole('tabpanel', { name: '생활회화' });
  const star = cards.locator('.study__scene .word-save');
  await conversation.tap();
  await cards.getByRole('button', { name: '전체', exact: true }).tap();
  const expression = await cards.locator('.study__expression').textContent();
  await star.tap();
  assert.equal(await star.getAttribute('aria-pressed'), 'true');

  // Open the legacy bookmark in a fresh document without clearing this browser's saved cards.
  await page.goto('about:blank');
  await page.goto(new URL('#words/notion', base).href);
  await checkRecords(page);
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
}

try {
  for (const [width, height] of [[320, 568], [390, 844], [568, 320], [667, 375], [844, 390], [768, 1024]]) {
    const size = `${width}×${height}`;
    const page = await browser.newPage({ viewport: { width, height }, locale: 'ko-KR', hasTouch: true, isMobile: true, reducedMotion: 'reduce' });
    page.setDefaultTimeout(10000);
    page.on('pageerror', error => failures.push(`${size} ${error.message}`));
    await page.route('**/*', route => {
      const url = new URL(route.request().url());
      return url.origin === base.origin && !url.pathname.includes('/study-feed/') ? route.continue() : route.abort();
    });
    try { await check(page); console.log(`${size} OK`); }
    catch (error) { failures.push(`${size} ${error.message}`); }
    finally { await page.close(); }
  }
} finally { await browser.close(); }
if (failures.length) throw new Error(failures.join('\n'));
