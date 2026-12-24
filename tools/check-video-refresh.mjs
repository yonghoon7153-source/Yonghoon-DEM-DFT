import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';

const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT_MODULE || 'playwright');
const base = process.env.BASE || 'http://localhost:5004/';
const catalog = JSON.parse(readFileSync(new URL('../data/study-videos.json', import.meta.url), 'utf8'));
catalog.sort((a, b) => b.date.localeCompare(a.date));
const first = catalog[0];
const date = new Date(Date.parse(first.date) + 86400000).toISOString().slice(0, 10);
const updated = [{ ...first, date, title: '다음 회차 테스트' }, ...catalog];
const endpoint = new URL('data/study-videos.json', base);
const isCatalog = url => url.origin === endpoint.origin && url.pathname === endpoint.pathname;
const browser = await chromium.launch({
  headless: process.env.HEADLESS !== '0',
  executablePath: process.env.CHROMIUM_PATH || undefined,
});

async function open(selected, initial = catalog) {
  const page = await browser.newPage();
  page.setDefaultTimeout(10000);
  let feed = initial;
  await page.route(isCatalog, route => route.fulfill(feed
    ? { json: feed } : { status: 503, body: 'unavailable' }));
  // Reuse real poster and MP4 bytes (including byte ranges) without creating a new release.
  await page.route(`**/study-videos/${date}/*`, route => route.continue({
    url: route.request().url().replace(`/${date}/`, `/${first.date}/`),
  }));
  const path = '#words/videos' + (selected ? '/' + selected : '');
  await page.goto(base + path, { waitUntil: 'networkidle' });
  const video = page.locator('.video-archive__player');
  async function check(active, count) {
    assert.equal(await page.locator('.video-archive__date').getAttribute('datetime'), active);
    assert.equal(await page.locator('.video-archive__episode').count(), count);
    assert.equal(await page.locator('.video-archive__episode[aria-current]').getAttribute('href'), '#words/videos/' + active);
    assert.equal(new URL(page.url()).hash, path);
    await page.waitForFunction(day => {
      const player = document.querySelector('.video-archive__player');
      return player?.readyState >= 1 && new URL(player.currentSrc).pathname.endsWith('/' + day + '/lesson.mp4');
    }, active);
  }
  async function refresh(next, event = 'visibilitychange') {
    feed = next;
    const response = page.waitForResponse(r => isCatalog(new URL(r.url())));
    await page.evaluate(name => (name === 'focus' ? window : document).dispatchEvent(new Event(name)), event);
    const received = await response;
    assert.equal(received.status(), next ? 200 : 503);
    await received.finished();
    await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
  }
  return { page, video, refresh, check };
}

try {
  const latest = await open();
  await latest.check(first.date, catalog.length);
  await latest.refresh(updated);
  await latest.check(date, updated.length);
  await latest.refresh(null, 'focus');
  await latest.check(date, updated.length);
  await latest.page.close();

  const pinned = await open(first.date);
  await pinned.refresh(updated, 'focus');
  await pinned.check(first.date, updated.length);
  await pinned.page.close();

  const watching = await open();
  await watching.video.evaluate(async player => {
    player.muted = true;
    player.currentTime = 5;
    await player.play();
  });
  await watching.refresh(updated);
  await watching.check(first.date, updated.length);
  assert.ok(await watching.video.evaluate(player => !player.paused && player.currentTime >= 5));
  await watching.page.close();

  const deepLink = await open(date, updated);
  await deepLink.check(date, updated.length);
  console.log('Video refresh passed: latest, offline fallback, explicit date, playback position, new deep link.');
} finally {
  await browser.close();
}
