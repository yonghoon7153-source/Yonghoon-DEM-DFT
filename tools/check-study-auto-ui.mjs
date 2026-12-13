import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { randomBytes, randomUUID, createHash, createCipheriv } from 'node:crypto';
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT_MODULE || 'playwright');
const base = process.env.BASE || 'http://localhost:5004/';
const publicURL = new URL('/study-feed/japanese.v1.json', base).href;
const pollInterval = 5 * 60 * 1000;
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined });
const profile = { schemaVersion: 1, kind: 'nihonchizu-study-connection', feedId: randomUUID(), deckId: 'qa-sync', url: '/study-feed/my-deck.v1.enc.json', key: randomBytes(32).toString('base64url') };
const deck = { schemaVersion: 1, deckId: 'qa-sync', title: '자동 갱신 테스트', cards: Array.from({ length: 6 }, (_, i) => ({ id: `qa-${i}`, ja: `日本語${i}`, en: `English ${i}`, ko: `뜻${i}`, category: i % 2 ? '명사' : '표현' })) };
function encrypt(value) {
  const bytes = Buffer.from(JSON.stringify(value)), revision = createHash('sha256').update(bytes).digest('hex'), iv = randomBytes(12);
  const cipher = createCipheriv('aes-256-gcm', Buffer.from(profile.key, 'base64url'), iv);
  cipher.setAAD(Buffer.from(`nihonchizu-encrypted-deck:1:${profile.feedId}:${revision}`));
  const ciphertext = Buffer.concat([cipher.update(bytes), cipher.final(), cipher.getAuthTag()]).toString('base64url');
  return JSON.stringify({ schemaVersion: 1, kind: 'nihonchizu-encrypted-deck', feedId: profile.feedId, revision, iv: iv.toString('base64url'), ciphertext, updatedAt: new Date().toISOString() });
}

// Synthetic cards only. The Tokyo/Seoul date is the 23rd while this browser is still on the 22nd.
const first = { id: 'jp-' + 'a'.repeat(24), ja: '見本の地図', reading: 'みほんのちず', ko: '견본 지도' };
const second = { id: 'jp-' + 'b'.repeat(24), ja: '練習用の駅', reading: 'れんしゅうようのえき', ko: '연습용 역' };
const updated = { ...second, ja: '練習用の路線図', reading: 'れんしゅうようのろせんず', ko: '연습용 노선도' };
const publicDeck = {
  schemaVersion: 1, deckId: 'japanese-public', title: '오늘의 일본어', cards: [first, second],
  today: { ja: Object.fromEntries(Array.from({ length: 31 }, (_, i) =>
    [i + 1, i + 1 === 23 ? [second.id, first.id] : [first.id]])), en: {} },
};
const writes = [];
async function mockPublicFeed(context) {
  const feed = { requests: 0, data: publicDeck, status: 200 };
  context.on('request', request => {
    if (!['GET', 'HEAD'].includes(request.method())) writes.push(request.method());
  });
  // The private feed is also mocked, by each page's more specific handler below.
  await context.route('**/*', route => {
    const request = route.request();
    if (!['GET', 'HEAD'].includes(request.method())) return route.abort();
    const url = new URL(request.url());
    if (url.origin !== new URL(base).origin) return route.abort();
    if (!url.pathname.startsWith('/study-feed/')) return route.continue();
    assert.equal(request.url(), publicURL);
    assert.equal(request.method(), 'GET');
    assert.equal(request.postData(), null);
    feed.requests++;
    return route.fulfill({ status: feed.status, json: feed.data });
  });
  return feed;
}

async function openManagement(page) {
  const management = page.locator('details.study__import');
  const summary = management.locator('summary');
  assert.equal(await summary.textContent(), '단어장 관리');
  if (!await management.evaluate(node => node.open)) await summary.click();
  return management;
}

async function importConnection(page) {
  const management = await openManagement(page);
  const [chooser] = await Promise.all([
    page.waitForEvent('filechooser'),
    management.getByRole('button', { name: '내 단어장 불러오기', exact: true }).click(),
  ]);
  await chooser.setFiles({ name: 'connection.json', mimeType: 'application/json', buffer: Buffer.from(JSON.stringify(profile)) });
  await waitExpression(page, deck.cards[0].ja);
}

async function waitExpression(page, expected) {
  await page.waitForFunction(text => document.querySelector('.study__personal .study__expression')?.textContent === text, expected);
}

async function checkPublicCard(page, card) {
  await waitExpression(page, card.ja);
  assert.equal(await page.locator('.study__card').getAttribute('data-face'), 'front');
  assert.equal(await page.locator('.study__reading').textContent(), card.reading);
  assert.equal(await page.locator('.study__count').textContent(), '1 / 2');
  assert.equal(await page.getByRole('button', { name: 'English', exact: true }).count(), 0);
  assert.equal(await page.locator('.study__select:visible, .study__cover:visible, .study__source[href]').count(), 0);
  assert.equal(await page.locator('#words-page a[href*="notion."]:visible').count(), 0);
  assert.equal(await page.evaluate(() => localStorage.getItem('nihonchizu.private-deck.v1')), null);
}

try {
  const ctx = await browser.newContext({ timezoneId: 'UTC' }), p = await ctx.newPage();
  const feed = await mockPublicFeed(ctx);
  await p.clock.install({ time: new Date('2026-11-22T15:05:00Z') });
  let payload = encrypt(deck), requests = 0, fail = false;
  await p.route('**/study-feed/my-deck.v1.enc.json', async route => {
    requests++; const request = route.request();
    assert.equal(request.method(), 'GET'); assert.equal(request.postData(), null);
    assert.ok(!JSON.stringify({ url: request.url(), headers: request.headers() }).includes(profile.key));
    if (fail) return route.fulfill({ status: 503, body: 'unavailable' });
    await route.fulfill({ contentType: 'application/json', body: payload });
  });
  await p.goto(`${base}#words`, { waitUntil: 'networkidle' });
  const click = name => p.locator('.study').getByRole('button', { name, exact: true }).click();
  const tab = name => p.getByRole('tab', { name, exact: true });
  await checkPublicCard(p, second);
  assert.equal(feed.requests, 1);
  assert.equal(requests, 0);
  assert.equal(await tab('내 일본어 기록').getAttribute('aria-selected'), 'true');
  assert.equal(await p.locator('details.study__import').evaluate(node => node.open), false);
  await p.locator('.study__card').click();
  await waitExpression(p, second.ko);
  assert.equal(await p.locator('.study__personal a[href]').count(), 0);
  await p.locator('.study__card').click();

  async function pollPublic() {
    const before = feed.requests;
    const response = p.waitForResponse(publicURL);
    await p.clock.fastForward(pollInterval);
    await response;
    assert.equal(feed.requests, before + 1);
  }
  feed.data = { ...publicDeck, cards: [first, updated] };
  await pollPublic();
  await checkPublicCard(p, updated);
  feed.status = 503;
  await pollPublic();
  await p.locator('.study__public-status[role=status]').filter({ hasText: '받지 못했어요' }).waitFor();
  await checkPublicCard(p, updated);
  feed.status = 200;
  feed.data = publicDeck;
  await pollPublic();
  await checkPublicCard(p, second);
  feed.data = { ...publicDeck, cards: [first, { ...updated, memo: 'QA-only field' }] };
  await pollPublic();
  await p.locator('.study__public-status[role=status]').filter({ hasText: '받지 못했어요' }).waitFor();
  await checkPublicCard(p, second);

  // Release a delayed public response only after the private deck has taken ownership of the panel.
  feed.data = { ...publicDeck, cards: [first, updated] };
  await p.evaluate(url => {
    const original = window.fetch;
    window.fetch = async (...args) => {
      const response = await original(...args);
      if (response.url === url) {
        window.fetch = original;
        await new Promise(resolve => { window.releasePublic = resolve; });
      }
      return response;
    };
  }, publicURL);
  await pollPublic();
  await p.waitForFunction(() => typeof window.releasePublic === 'function');
  await importConnection(p);
  await p.evaluate(() => window.releasePublic());
  await p.waitForLoadState('networkidle');
  assert.equal(await p.locator('.study__expression').textContent(), deck.cards[0].ja);
  const publicBeforeImport = feed.requests;
  feed.data = publicDeck;
  assert.equal(requests, 1);
  await click('이제 알겠어요');
  assert.equal(await p.locator('.study__count').textContent(), '2 / 6');
  await click('English'); assert.equal(await p.locator('.study__expression').textContent(), 'English 1');
  await p.locator('.study__card').click();
  await openManagement(p);
  await click('지금 새로 받기'); await p.waitForFunction(() => document.querySelector('.study__save-note[role=status]').textContent.includes('최신'));
  assert.equal(await p.locator('.study__card').getAttribute('data-face'), 'back');
  assert.equal(await p.locator('.study__count').textContent(), '2 / 6');
  payload = encrypt({ ...deck, cards: [...deck.cards.map(c => c.id === 'qa-1' ? { ...c, en: 'Updated English' } : c), { id: 'new', ja: '追加', en: 'Added', ko: '추가', category: '회화' }] });
  await click('지금 새로 받기'); await p.waitForFunction(() => document.querySelector('.study__expression').textContent === 'Updated English');
  assert.equal(await p.locator('.study__count').textContent(), '2 / 7');
  await click('日本語'); assert.match(await p.locator('.study__learned').textContent(), /1 \/ 7/);
  const before = requests; await p.clock.fastForward(5 * 60 * 1000); await p.waitForFunction(() => document.querySelector('.study__save-note[role=status]').textContent.includes('최신'));
  assert.equal(requests, before + 1);
  fail = true; await click('지금 새로 받기'); await p.waitForFunction(() => document.querySelector('.study__save-note[role=status]').textContent.includes('받지 못'));
  assert.equal(await p.locator('.study__count').textContent(), '2 / 7');
  await p.reload({ waitUntil: 'networkidle' });
  assert.equal(await tab('내 일본어 기록').getAttribute('aria-selected'), 'true');
  assert.match(await p.locator('.study__learned').textContent(), /1 \/ 7/);
  await tab('생활회화').click(); const basicRequests = requests; await p.clock.fastForward(5 * 60 * 1000); assert.equal(requests, basicRequests);
  await tab('내 일본어 기록').click();
  await openManagement(p);
  assert.equal(feed.requests, publicBeforeImport);
  await click('이 기기의 단어장 지우기');
  await checkPublicCard(p, second);
  const clearedRequests = requests; await p.clock.fastForward(5 * 60 * 1000); assert.equal(requests, clearedRequests);
  await ctx.close();
  // Earlier clients saved the right revision but dropped unknown deck fields in their cache.
  const upgraded = await browser.newContext({ timezoneId: 'UTC' });
  await mockPublicFeed(upgraded);
  const linked = await upgraded.newPage();
  await linked.clock.install({ time: new Date('2026-11-22T14:59:00Z') });
  const today = {
    ja: { 22: ['qa-4', 'qa-3'], 23: ['qa-1', 'qa-5'] },
    en: { 22: ['qa-3', 'qa-4'], 23: ['qa-5', 'qa-1'] },
  };
  let latest = encrypt({ ...deck, today });
  await linked.addInitScript(({ deck, profile, revision }) => {
    const key = 'nihonchizu.private-deck.v1';
    if (!localStorage.getItem(key)) localStorage.setItem(key, JSON.stringify({ ...deck, studyConnection: profile, studyRevision: revision }));
  }, { deck, profile, revision: JSON.parse(latest).revision });
  await linked.route('**/study-feed/my-deck.v1.enc.json', r => r.fulfill({ contentType: 'application/json', body: latest }));
  await linked.goto(`${base}#words`, { waitUntil: 'networkidle' });
  const choose = name => linked.locator('.study').getByRole('button', { name, exact: true }).click();
  const expr = linked.locator('.study__expression');
  await linked.getByRole('button', { name: '오늘', exact: true }).waitFor();
  assert.equal(await linked.getByRole('tab', { name: '내 일본어 기록' }).getAttribute('aria-selected'), 'true');
  assert.equal(await linked.locator('.study__count').textContent(), '1 / 2');
  assert.equal(await expr.textContent(), '日本語4');
  await choose('이제 알겠어요');
  assert.equal(await expr.textContent(), '日本語3');
  await choose('English');
  assert.equal(await expr.textContent(), 'English 3');
  assert.match(await linked.locator('.study__learned').textContent(), /0 \/ 2/);
  await choose('목록');
  assert.deepEqual(await linked.locator('.study__row-expression').allTextContents(), ['English 3', 'English 4']);
  await linked.clock.fastForward(61_000);
  assert.deepEqual(await linked.locator('.study__row-expression').allTextContents(), ['English 5', 'English 1']);
  await choose('日本語');
  assert.deepEqual(await linked.locator('.study__row-expression').allTextContents(), ['日本語1', '日本語5']);
  await choose('전체');
  assert.equal(await linked.locator('.study__row').count(), 6);
  assert.match(await linked.locator('.study__learned').textContent(), /1 \/ 6/);
  // A manual full-deck choice survives a new revision and midnight in the open records tab.
  latest = encrypt({ ...deck, today, cards: [...deck.cards, { id: 'seventh', ja: '追加', en: 'Added', ko: '추가' }] });
  await openManagement(linked);
  await choose('지금 새로 받기');
  await linked.waitForFunction(() => document.querySelectorAll('.study__row').length === 7);
  await linked.clock.setSystemTime(new Date('2026-11-23T15:05:00Z'));
  await linked.evaluate(() => document.dispatchEvent(new Event('visibilitychange')));
  assert.equal(await linked.locator('.study__row').count(), 7);
  await choose('English');
  await linked.locator('.study__search').fill('English 1');
  await linked.locator('.study__select').selectOption('명사');
  await choose('낯선 단어만');
  await linked.getByRole('tab', { name: '생활회화' }).click();
  await linked.getByRole('tab', { name: '내 일본어 기록' }).click();
  for (const name of ['오늘', '日本語']) {
    assert.equal(await linked.getByRole('button', { name, exact: true }).getAttribute('aria-pressed'), 'true');
  }
  assert.equal(await linked.locator('.study__search').inputValue(), '');
  assert.equal(await linked.locator('.study__select').inputValue(), '');
  assert.equal(await linked.getByRole('button', { name: '낯선 단어만' }).getAttribute('aria-pressed'), 'false');
  assert.ok(await linked.getByRole('heading', { name: /24일.*없어요/ }).isVisible());
  await linked.reload({ waitUntil: 'networkidle' });
  assert.equal(await linked.locator('.study__count').textContent(), '0 / 0');
  await choose('전체');
  assert.equal(await linked.locator('.study__count').textContent(), '1 / 7');
  await linked.evaluate(() => window.dispatchEvent(new Event('focus')));
  assert.equal(await linked.locator('.study__count').textContent(), '1 / 7');
  await linked.getByRole('tab', { name: '내 일본어 기록' }).click();
  assert.equal(await linked.locator('.study__count').textContent(), '0 / 0');
  await choose('전체');
  await linked.locator('.words__back').click();
  await linked.locator('#words-page').waitFor({ state: 'hidden' });
  await linked.locator('#words-link').click();
  await linked.waitForFunction(() => document.querySelector('.study__count')?.textContent === '0 / 0');
  assert.deepEqual(await linked.evaluate(() => JSON.parse(localStorage.getItem('nihonchizu.private-deck.v1')).today), today);
  await upgraded.close();
  const blocked = await browser.newContext();
  await mockPublicFeed(blocked);
  await blocked.addInitScript(() => { Storage.prototype.setItem = () => { throw new Error('quota'); }; });
  const b = await blocked.newPage(); await b.route('**/study-feed/my-deck.v1.enc.json', r => r.fulfill({ contentType: 'application/json', body: encrypt(deck) }));
  await b.goto(`${base}#words`, { waitUntil: 'networkidle' });
  await b.getByRole('tab', { name: '내 일본어 기록' }).click();
  await importConnection(b);
  assert.match(await b.locator('.study__message').textContent(), /저장 공간/);
  assert.ok(!(await b.locator('.study__message').textContent()).includes('고르지 않아도'));
  await blocked.close();
  assert.deepEqual(writes, []);
  console.log(JSON.stringify({ passed: ['public Japanese daily feed and flip', 'no English or source links on public cards', 'public refresh, failure and malformed data', 'late response cannot replace private import', 'forget restores public deck', 'no writes to server', 'connection import', 'key never requested', 'same revision keeps flipped card', 'changed revision keeps card and marks', 'five-minute polling', 'failed refresh keeps cache', 'reload with cache', 'basic and forget stop private polling', 'quota warning preserved', 'same-revision upgrade restores dated cache', 'daily on first upgrade, tab return and reload; manual full survives refresh and midnight', 'Notion order per language and empty day'] }));
} finally { await browser.close(); }
