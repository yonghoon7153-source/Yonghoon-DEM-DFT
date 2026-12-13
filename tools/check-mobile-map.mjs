// Run against a local preview with the same environment variables as tools/shots.mjs.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT_MODULE || 'playwright');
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

async function check(page) {
  await page.goto(base.href);
  await page.locator('.map svg path.pref').first().waitFor();
  await page.evaluate(() => document.fonts.ready);
  for (const selector of ['.legend button', '.seg button', '.layers button', '#notion-link', '#words-link']) {
    await checkCenters(page, selector);
  }
  await page.tap('#notion-link');
  assert.equal(new URL(page.url()).hash, '#words/notion');
  await checkCenters(page, '.study__connect button');
  await page.reload();
  await checkCenters(page, '.study__connect button');

  await page.goto(new URL('#kyoto', base).href);
  const star = page.locator('.ph__name .word-save');
  await star.tap();
  assert.equal(await star.getAttribute('aria-pressed'), 'true');
  await page.reload();
  assert.equal(await star.getAttribute('aria-pressed'), 'true');
  await page.tap('#panel-close');
  await page.tap('#words-link');
  await page.getByRole('tab', { name: '지도 단어' }).tap();
  const mapWords = page.getByRole('tabpanel', { name: '지도 단어' });
  await mapWords.getByRole('button', { name: '저장한 단어', exact: true }).tap();
  assert.equal(await mapWords.locator('.study__count').textContent(), '1 / 1');
  assert.equal(await mapWords.locator('.study__expression').textContent(), '京都府');

  await page.getByRole('tab', { name: '한자', exact: true }).tap();
  const card = page.locator('.study__card');
  assert.equal(await card.getAttribute('data-face'), 'front');
  assert.match(await card.locator('.study__expression').textContent(), /^\p{Script=Han}$/u);
  await card.tap();
  assert.equal(await card.getAttribute('data-face'), 'back');
  assert.match(await card.locator('.study__expression').textContent(), /\p{Script=Hangul}/u);
  assert.match(await card.locator('.study__reading').textContent(), /\p{Script=Hiragana}/u);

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
