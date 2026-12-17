// Run against a local preview with the same environment variables as check-mobile-map.mjs.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const entries = require('../data/regional-news.json');
const base = new URL(process.env.BASE || 'http://localhost:4173/');
assert(['localhost', '127.0.0.1', '[::1]'].includes(base.hostname), 'Use a local preview server');

// A checkout should work on any test machine, even before its latest publication date.
const day = entries.map(n => n.date).sort().at(-1);
const published = entries.filter(n => n.kind === 'phrase' || n.reviewBy >= day);
const kyoto = published.find(n => n.id === 'kyoto-bus-entry');
assert(kyoto, 'Missing Kyoto deep link fixture');
const other = published.find(n => n.pref !== kyoto.pref && n.category !== kyoto.category);
assert(other, 'Need two different prefectures and categories to test filtering');
const ids = rows => rows.map(n => n.id).sort();
const item = (root, row) => root.locator(`.news__item[data-news="${row.id}"][data-kind="${row.kind}"]`);

async function openFromMap(page) {
  await page.locator('.map svg path.pref').first().waitFor();
  await page.evaluate(() => document.fonts.ready);
  const link = page.locator('#news-link');
  await link.waitFor();
  // Measure before tapping. An automatic scroll could conceal a misplaced entry.
  const position = await link.evaluate(node => {
    const r = node.getBoundingClientRect();
    const x = r.left + r.width / 2, y = r.top + r.height / 2;
    const controls = document.querySelectorAll('.topbar button, .search__box, .legend button, .layers button, .zoomctl button, .seg button');
    const blockers = [...controls].filter(el => {
      const b = el.getBoundingClientRect();
      return b.width && b.height && b.left < r.right && b.right > r.left && b.top < r.bottom && b.bottom > r.top;
    }).map(el => el.id || el.textContent.trim());
    return {
      x, y, blockers, clickable: node.contains(document.elementFromPoint(x, y)),
      belowWords: r.top >= document.getElementById('words-link').getBoundingClientRect().bottom,
      fits: r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.bottom <= innerHeight,
    };
  });
  assert.deepEqual(position.blockers, []);
  assert(position.fits && position.belowWords && position.clickable, JSON.stringify(position));
  await page.touchscreen.tap(position.x, position.y);
  await page.waitForURL(url => url.hash === '#news');
  await page.locator('#modal .regional-news h2#modal-title').waitFor();
  assert.equal(await page.locator('#modal').getAttribute('aria-labelledby'), 'modal-title');
}

async function checkLayout(page) {
  const problems = await page.evaluate(() => {
    const issues = [];
    for (const el of document.querySelectorAll('#modal-body, .regional-news, .news__item, .news__body')) {
      if (el.scrollWidth > el.clientWidth + 1) issues.push(`${el.className} overflows`);
    }
    const controls = [...document.querySelectorAll('.news__search, .news__pref, .news__category')];
    for (const [i, el] of controls.entries()) {
      const a = el.getBoundingClientRect();
      for (const other of controls.slice(i + 1)) {
        const b = other.getBoundingClientRect();
        if (a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top)
          issues.push(`${el.className} overlaps ${other.className}`);
      }
    }
    return issues;
  });
  assert.deepEqual(problems, []);
}

async function checkDetail(page, root, row) {
  await page.waitForURL(url => url.hash === `#news/${row.id}`);
  const entry = item(root, row);
  await entry.locator('.news__toggle[aria-expanded="true"]').waitFor();
  const body = entry.locator('.news__body');
  await body.waitFor();
  assert.equal(await root.locator('.news__toggle[aria-expanded="true"]').count(), 1);
  assert.equal(await root.locator('.news__body:visible').count(), 1);
  const text = await body.innerText();
  for (const value of [row.ja, row.kana, row.ko]) assert(text.includes(value), `${row.id} missing ${value}`);
  await checkLayout(page);
}

async function checkList(root, expected) {
  const rows = root.locator('.news__item:visible');
  const more = root.locator('.news__more');
  while (await more.isVisible()) {
    const before = await rows.count();
    await more.tap();
    assert(before < await rows.count() && before < published.length, 'More must reveal additional entries');
  }
  assert.deepEqual((await rows.evaluateAll(nodes => nodes.map(n => n.dataset.news))).sort(), ids(expected));
}

async function checkFilters(root) {
  const pref = root.locator('.news__pref'), category = root.locator('.news__category');
  const search = root.locator('.news__search');
  const allPrefs = await pref.inputValue(), allCategories = await category.inputValue();
  await category.selectOption(other.category);
  await checkList(root, published.filter(n => n.category === other.category));
  await category.selectOption(allCategories);
  await pref.selectOption(kyoto.pref);
  await checkList(root, published.filter(n => n.pref === kyoto.pref));
  await category.selectOption(kyoto.category);
  await search.fill(kyoto.title);
  await checkList(root, [kyoto]);
  await search.fill('no-such-regional-story-qa');
  await root.locator('.news__empty').waitFor();
  await checkList(root, []);
  await root.locator('.news__reset:visible').first().tap();
  assert.equal(await pref.inputValue(), allPrefs);
  assert.equal(await category.inputValue(), allCategories);
  assert.equal(await search.inputValue(), '');
  await checkList(root, published);
  // The full archive renders sources inside collapsed panels. Inspect links without visiting them.
  const links = await root.locator('.news__item').evaluateAll(nodes => Object.fromEntries(nodes.map(n =>
    [n.dataset.news, [...n.querySelectorAll('a.news__source')].map(a => a.href).sort()])));
  for (const row of published) {
    assert.deepEqual(links[row.id], row.sources.map(s => new URL(s.url).href).sort(), row.id);
    if (row.kind !== 'phrase') {
      const article = item(root, row);
      assert.equal(await article.locator('.news__kind').textContent(), row.kind === 'report' ? '매체 소식' : '지역 안내');
      assert.deepEqual(await article.locator('.news__sources time').evaluateAll(nodes => nodes.map(n => n.dateTime)),
        row.sources.map(s => s.checked));
    }
  }
}

async function check(page, full) {
  await page.clock.setFixedTime(new Date(`${day}T12:00:00+09:00`));
  await page.goto(base.href);
  const root = page.locator('#modal .regional-news');
  await openFromMap(page);
  await checkLayout(page);
  if (full) await checkFilters(root);
  else await root.locator('.news__search').fill(kyoto.title);
  await item(root, kyoto).locator('.news__toggle').tap();
  await checkDetail(page, root, kyoto);
  if (full) {
    await item(root, other).locator('.news__toggle').tap();
    await checkDetail(page, root, other);
    await item(root, kyoto).locator('.news__body').waitFor({ state: 'hidden' });
  }
  await page.keyboard.press('Escape');
  await root.waitFor({ state: 'hidden' });
  await page.waitForURL(url => !url.hash.startsWith('#news'));
  await page.tap('#words-link');
  await page.locator('#words-page').waitFor();
  await page.locator('#news-link').waitFor({ state: 'hidden' });
  if (!full) return;

  await page.tap('.words__back');
  await openFromMap(page);
  await page.goBack();
  await page.waitForURL(url => !url.hash);
  await root.waitFor({ state: 'hidden' });
  const search = page.locator('#search-input[role="combobox"]');
  await search.fill(kyoto.title);
  await page.locator('#search-results [role="option"]').filter({ hasText: kyoto.title }).first().waitFor();
  await search.press('Enter');
  await checkDetail(page, root, kyoto);

  await item(root, kyoto).locator('.news__map').tap();
  await page.locator('#panel .ph__name').waitFor();
  await page.goBack();
  await page.waitForURL(url => !url.hash);
  await page.locator('#panel[aria-hidden="true"]').waitFor({ state: 'attached' });

  // A fresh bookmark must open the detail without relying on the previous dialog's state.
  await page.goto('about:blank');
  await page.goto(new URL(`#news/${kyoto.id}`, base).href);
  await checkDetail(page, root, kyoto);
  await item(root, kyoto).locator('.news__map').tap();
  await page.waitForURL(url => url.hash === '#kyoto');
  await page.locator('#panel .ph__name').waitFor();
  await root.waitFor({ state: 'hidden' });
}

const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH || undefined,
  args: ['--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1, EXCLUDE [::1]'],
});
const failures = [];
try {
  for (const [width, height] of [[320, 568], [390, 844], [568, 320], [667, 375], [844, 390], [768, 1024], [1280, 800]]) {
    const size = `${width}×${height}`;
    const page = await browser.newPage({ viewport: { width, height }, locale: 'ko-KR', hasTouch: true, isMobile: width < 1000, reducedMotion: 'reduce' });
    page.setDefaultTimeout(10000);
    page.on('pageerror', error => failures.push(`${size} ${error.message}`));
    await page.route('**/*', route => {
      const url = new URL(route.request().url());
      return url.origin === base.origin && !url.pathname.includes('/study-feed/') ? route.continue() : route.abort();
    });
    try { await check(page, width === 390 || width === 1280); console.log(`${size} OK`); }
    catch (error) { failures.push(`${size} ${error.message}`); }
    finally { await page.close(); }
  }
} finally { await browser.close(); }
if (failures.length) throw new Error(failures.join('\n'));
