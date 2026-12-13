// Run against a preview server, using the same Playwright setup as tools/shots.mjs.
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { validateJapaneseFeed } from '../scripts/validate-japanese-feed.mjs';
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT_MODULE || 'playwright');
const base = process.env.BASE || 'http://localhost:5004/';
const origin = new URL(base).origin;
assert(['localhost', '127.0.0.1', '[::1]'].includes(new URL(base).hostname), 'Use a local preview server');
const deckSize = JSON.parse(readFileSync(new URL('../data/word-cards.json', import.meta.url), 'utf8')).cards.length;
const feed = JSON.parse(readFileSync(new URL('../public/study-feed/japanese.v1.json', import.meta.url), 'utf8'));
const day = Object.keys(feed.today.ja).find(d => feed.today.ja[d].length);
assert(day, 'Expected at least one populated review day');
const ids = feed.today.ja[day];
const first = feed.cards.find(c => c.id === ids[0]);
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH || undefined,
  args: ['--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1, EXCLUDE [::1]'],
});
const errors = [], checks = [];
const openConversation = page => page.getByRole('tab', { name: '생활회화', exact: true }).click();
const isPublicFeed = url => url.origin === origin && url.pathname === '/study-feed/japanese.v1.json';
async function cardContext(options = {}) {
  const context = await browser.newContext(options);
  await context.route('**/*', route => {
    const request = route.request(), url = new URL(request.url());
    // Only read public assets. Never submit learner activity or contact Notion.
    if (request.method() !== 'GET' || /(^|\.)notion\.(com|so|site)$/.test(url.hostname)
        || (url.pathname.includes('/study-feed/') && !isPublicFeed(url))) {
      errors.push(`Unexpected ${request.method()} to ${url.hostname}`);
      return route.abort();
    }
    return url.origin === origin ? route.continue() : route.abort();
  });
  return context;
}
try {
  const ctx = await cardContext({ viewport: { width: 1440, height: 1000 }, locale: 'ko-KR' });
  const p = await ctx.newPage();
  p.on('pageerror', (e) => errors.push(e.message));
  // Seoul has crossed midnight while the UTC calendar is still on the previous day.
  await p.clock.setFixedTime(new Date(`2026-01-${day.padStart(2, '0')}T00:30:00+09:00`));
  const [response] = await Promise.all([
    p.waitForResponse(r => isPublicFeed(new URL(r.url()))),
    p.goto(`${base}#words`, { waitUntil: 'networkidle' }),
  ]);
  assert(response.ok());
  assert.equal(response.request().method(), 'GET');
  assert.equal(response.request().postData(), null);
  validateJapaneseFeed(await response.text());
  const study = p.locator('.study');
  const click = (name) => study.getByRole('button', { name, exact: true }).click();
  const tab = name => p.getByRole('tab', { name, exact: true });
  const management = study.locator('details.study__import');
  async function chooseDeck(file) {
    await openManagement();
    const button = management.getByRole('button', { name: '내 단어장 불러오기', exact: true });
    const [chooser] = await Promise.all([p.waitForEvent('filechooser'), button.click()]);
    await chooser.setFiles(file);
  }
  async function openManagement() {
    const summary = management.locator('summary');
    assert.equal(await summary.textContent(), '단어장 관리');
    if (!await management.evaluate(el => el.open)) await summary.click();
  }
  const personal = p.getByRole('tabpanel', { name: '내 일본어 기록' });
  const publicStar = personal.locator('.study__scene .word-save');
  const publicKey = JSON.stringify([feed.deckId, first.id]);
  async function checkPublic() {
    await personal.locator('.study__card[data-face="front"]').waitFor();
    assert.equal(await tab('내 일본어 기록').getAttribute('aria-selected'), 'true');
    assert.equal(await personal.getByRole('button', { name: '오늘', exact: true }).getAttribute('aria-pressed'), 'true');
    assert.equal(await personal.locator('.study__count').textContent(), `1 / ${ids.length}`);
    assert.equal(await personal.locator('.study__expression').textContent(), first.ja.trim());
    assert.equal(await personal.locator('.study__reading').textContent(), first.reading.trim());
    assert.equal(await personal.getByRole('button', { name: 'English', exact: true }).count(), 0);
    assert.equal(await personal.locator('.study__select:visible').count(), 0);
    assert.equal(await p.locator('#words-page :is(.study__cover, .words__notebooks, .study__source[href], a[href*="notion."])').count(), 0);
    assert.equal(await p.evaluate(() => localStorage.getItem('nihonchizu.private-deck.v1')), null);
  }
  assert.ok(await p.getByRole('tablist').isVisible());
  await checkPublic();
  assert.ok(await management.isVisible());
  assert.equal(await management.evaluate(el => el.open), false);
  const activity = [];
  const trackActivity = request => activity.push(request.resourceType());
  p.on('request', trackActivity);
  assert.equal(await publicStar.getAttribute('aria-pressed'), 'false');
  await publicStar.click();
  assert.equal(await publicStar.getAttribute('aria-pressed'), 'true');
  await personal.locator('.study__card').click();
  assert.equal(await personal.locator('.study__expression').textContent(), first.ko.trim());
  await click('이제 알겠어요');
  const marks = await p.evaluate(() => ({
    saved: JSON.parse(localStorage.getItem('nihonchizu.saved-words.v1')),
    known: JSON.parse(localStorage.getItem('nihonchizu.known-cards.v1')),
  }));
  assert.deepEqual(marks, { saved: [publicKey], known: [`${feed.deckId}:ja:${first.id}`] });
  p.off('request', trackActivity);
  assert.deepEqual(activity, [], 'Starring, flipping and marking a card should not send any requests');
  await p.reload({ waitUntil: 'networkidle' });
  await checkPublic();
  assert.equal(await publicStar.getAttribute('aria-pressed'), 'true');
  assert.equal(await personal.locator('.study__learned').textContent(), `익힌 표현 1 / ${ids.length}`);
  await click('저장한 단어');
  assert.equal(await personal.locator('.study__count').textContent(), '1 / 1');
  assert.equal(await personal.locator('.study__expression').textContent(), first.ja.trim());
  await click('오늘');
  checks.push('public Japanese daily feed, reading, flip, local-only star and learned mark survive reload');
  await tab('내 일본어 기록').press('End');
  assert.equal(await tab('생활회화').getAttribute('aria-selected'), 'true');
  assert.ok(await tab('생활회화').evaluate(el => el === document.activeElement));
  await tab('생활회화').press('Home');
  assert.equal(await tab('내 일본어 기록').getAttribute('aria-selected'), 'true');
  assert.ok(await tab('내 일본어 기록').evaluate(el => el === document.activeElement));
  assert.equal(await p.locator('#notion-link').count(), 0);
  assert.equal(await p.getByRole('button', { name: /^(Notion 연결|내 Notion 단어장 연결)$/ }).count(), 0);
  await checkPublic();
  await openConversation(p);
  await p.locator('.study__card').waitFor();
  assert.equal(await p.locator('.study__count').textContent(), '1 / 6');
  await click('전체');
  assert.equal(await p.locator('.study__count').textContent(), `1 / ${deckSize}`);
  await p.locator('.study__card').click();
  assert.equal(await p.locator('.study__card').getAttribute('data-face'), 'back');
  assert.match(await p.locator('.study__detail').innerText(), /I see/);
  await click('이제 알겠어요');
  assert.equal(await p.locator('.study__learned').textContent(), `익힌 표현 1 / ${deckSize}`);
  assert.equal(await p.locator('.study__count').textContent(), `2 / ${deckSize}`);
  await click('English');
  assert.equal(await p.locator('.study__count').textContent(), `2 / ${deckSize}`);
  assert.equal(await p.locator('.study__expression').textContent(), 'Got it.');
  await click('English');
  assert.equal(await p.locator('.study__count').textContent(), `2 / ${deckSize}`);
  assert.equal(await p.locator('.study__learned').textContent(), `익힌 표현 0 / ${deckSize}`);
  await click('日本語');
  assert.equal(await p.locator('.study__count').textContent(), `2 / ${deckSize}`);
  await click('낯선 단어만');
  assert.equal(await p.locator('.study__count').textContent(), `1 / ${deckSize - 1}`);
  await p.locator('.study__search').fill('reservation');
  assert.equal(await p.locator('.study__count').textContent(), '1 / 1');
  assert.equal(await p.locator('.study__step').first().isDisabled(), true);
  assert.equal(await p.locator('.study__step').last().isDisabled(), true);
  await click('이제 알겠어요');
  await p.locator('.study__empty').waitFor();
  assert.equal(await p.locator('.study__count').textContent(), '0 / 0');
  assert.equal(await p.evaluate(() => document.activeElement.textContent), '전체 단어 보기');
  await click('전체 단어 보기');
  await click('목록'); assert.equal(await p.locator('.study__row').count(), deckSize);
  await p.locator('.study__row').nth(3).click();
  assert.equal(await p.locator('.study__count').textContent(), `4 / ${deckSize}`);
  await p.locator('.study__card').focus(); await p.keyboard.press('Space');
  assert.equal(await p.locator('.study__card').getAttribute('data-face'), 'back');
  await p.keyboard.press('ArrowRight');
  assert.equal(await p.locator('.study__count').textContent(), `5 / ${deckSize}`);
  assert.equal(await p.locator('.study__card').getAttribute('data-face'), 'front');
  await click('섞기');
  await click('다음');
  const shuffledJa = await p.locator('.study__expression').textContent();
  await click('English');
  assert.equal(await p.locator('.study__count').textContent(), `2 / ${deckSize}`);
  await click('日本語');
  assert.equal(await p.locator('.study__expression').textContent(), shuffledJa);
  await click('이전');
  const expressions = new Set();
  for (let i = 0; i < deckSize; i++) { expressions.add(await p.locator('.study__expression').textContent()); if (i + 1 < deckSize) await click('다음'); }
  assert.equal(expressions.size, deckSize);
  await p.reload({ waitUntil: 'networkidle' });
  assert.equal(await tab('내 일본어 기록').getAttribute('aria-selected'), 'true');
  await openConversation(p);
  await click('전체');
  assert.equal(await p.locator('.study__learned').textContent(), `익힌 표현 2 / ${deckSize}`);
  checks.push('flip, examples, independent language marks, filter-empty, list, keyboard, shuffle, reload');
  await p.locator('.study__search').fill('reservation');
  await tab('내 일본어 기록').click();
  await chooseDeck({ name: 'broken.json', mimeType: 'application/json', buffer: Buffer.from('{bad') });
  await p.waitForFunction(() => document.querySelector('.study__message').textContent.includes('JSON'));
  await checkPublic();
  const imported = { schemaVersion: 1, deckId: 'qa-only', title: '개인 단어장', cards: [
    { id: 'ja', ja: '<img src=x onerror=alert(1)>', ko: '태그도 문자로', notionUrl: 'javascript:alert(1)' },
    { id: 'noun', ja: '財布', ko: '지갑', category: '명사', notionUrl: 'https://www.notion.so/synthetic-example' },
    { id: 'en', en: 'one English card', ko: '영어만 있는 카드' },
  ] };
  const sameFile = { name: 'my-deck.json', mimeType: 'application/json', buffer: Buffer.from(JSON.stringify(imported)) };
  // Hold just the first local read until its owning tab has been deactivated.
  await p.evaluate(() => {
    const original = File.prototype.text;
    File.prototype.text = async function () {
      File.prototype.text = original;
      await new Promise(resolve => { window.releaseDeckRead = resolve; });
      return original.call(this);
    };
  });
  await chooseDeck(sameFile);
  await p.waitForFunction(() => typeof window.releaseDeckRead === 'function');
  await tab('생활회화').click();
  await p.evaluate(() => window.releaseDeckRead());
  await tab('내 일본어 기록').click();
  assert.match(await study.locator('.study__message').textContent(), /다시 선택/);
  assert.equal(await p.locator('input[type=file]').inputValue(), '');
  assert.equal(await p.evaluate(() => localStorage.getItem('nihonchizu.private-deck.v1')), null);
  await chooseDeck(sameFile);
  await personal.locator('.study__expression').filter({ hasText: imported.cards[0].ja }).waitFor();
  assert.ok(await management.isVisible());
  checks.push('keyboard tab activation, interrupted import, reselecting the same file');
  assert.equal(await p.locator('.study__card img').count(), 0);
  assert.equal(await p.locator('.study__source[href]').count(), 0);
  assert.equal(await p.locator('.study__count').textContent(), '1 / 2');
  assert.equal(await p.locator('.study__search').inputValue(), '');
  await p.locator('.study__select').selectOption('명사');
  assert.equal(await p.locator('.study__expression').textContent(), '財布');
  assert.equal(await personal.locator('a[href*="notion."]').count(), 0);
  await click('목록');
  assert.ok(await study.locator('.study__list').isVisible());
  assert.deepEqual(await study.locator('.study__row-expression').allTextContents(), ['財布']);
  await tab('생활회화').click();
  assert.equal(await p.locator('.study__search').inputValue(), 'reservation');
  assert.equal(await p.locator('.study__count').textContent(), '1 / 1');
  await tab('내 일본어 기록').click();
  assert.ok(await study.locator('.study__card').isVisible());
  assert.equal(await study.locator('.study__list').isVisible(), false);
  assert.equal(await study.getByRole('button', { name: '카드', exact: true }).getAttribute('aria-pressed'), 'true');
  assert.equal(await p.locator('.study__select').inputValue(), '명사');
  assert.equal(await p.locator('.study__expression').textContent(), '財布');
  checks.push('personal tab returns to cards with its legacy deck filter intact');
  await p.locator('.study__select').selectOption('');
  await click('English'); assert.equal(await p.locator('.study__expression').textContent(), 'one English card');
  await p.reload({ waitUntil: 'networkidle' });
  assert.equal(await tab('내 일본어 기록').getAttribute('aria-selected'), 'true');
  assert.equal(await p.locator('.study__count').textContent(), '1 / 2');
  assert.equal(await management.evaluate(el => el.open), false);
  const everyDay = Object.fromEntries(Array.from({ length: 31 }, (_, index) => [index + 1, ['noun']]));
  const datedDeck = { ...imported, today: { ja: everyDay, en: {} } };
  await chooseDeck({ ...sameFile, buffer: Buffer.from(JSON.stringify(datedDeck)) });
  await p.waitForFunction(() => document.querySelector('.study__expression')?.textContent === '財布');
  assert.equal(await p.locator('.study__count').textContent(), '1 / 1');
  assert.equal(await study.getByRole('button', { name: '오늘', exact: true }).getAttribute('aria-pressed'), 'true');
  await click('목록');
  assert.ok(await study.locator('.study__list').isVisible());
  await openConversation(p);
  await tab('내 일본어 기록').click();
  assert.ok(await study.locator('.study__card').isVisible());
  assert.equal(await study.locator('.study__expression').textContent(), '財布');
  await openManagement();
  checks.push('optional private import, daily default, legacy full deck, scoped filters, offline reload and safe text');
  await click('이 기기의 단어장 지우기');
  await checkPublic();
  assert.equal(await management.evaluate(el => el.open), false);
  assert.equal(await publicStar.getAttribute('aria-pressed'), 'true');
  assert.equal(await personal.locator('.study__learned').textContent(), `익힌 표현 1 / ${ids.length}`);
  checks.push('removing imported data restores the public cards and their local marks');
  await tab('생활회화').click();
  await p.evaluate(() => { location.hash = 'kyoto'; });
  await p.waitForFunction(() => document.getElementById('words-page').hidden);
  await p.click('#words-link');
  await openConversation(p);
  await p.locator('.study__card').waitFor();
  await p.locator('.words__back').click();
  assert.equal(new URL(p.url()).hash, '#kyoto');
  await p.goBack();
  await openConversation(p);
  await p.locator('.study__card').waitFor();
  checks.push('map return hash and browser history');
  for (const width of [320, 390, 760, 1440]) {
    await p.setViewportSize({ width, height: 900 });
    await p.locator('.study__card').scrollIntoViewIfNeeded();
    const size = await p.evaluate(() => { const w = document.getElementById('words-page'); const c = document.querySelector('.study__card').getBoundingClientRect(); return { scroll: w.scrollWidth, client: w.clientWidth, left: c.left, right: c.right, width: innerWidth }; });
    assert.ok(size.scroll <= size.client + 1 && size.left >= 0 && size.right <= size.width, `overflow at ${width}: ${JSON.stringify(size)}`);
    await p.screenshot({ path: `${process.env.OUT || '/tmp/nihonchizu-cards-qa'}/cards-${width}.png` });
  }
  checks.push('320/390/760/1440 layout');
  for (const link of await p.locator('#words-page a[target="_blank"]').all()) {
    assert.match(await link.getAttribute('rel'), /noopener/);
  }
  assert.equal(await p.locator('.words__resources a').count(), 3);
  assert.equal(await p.locator('.words__notebooks a').count(), 0);
  await ctx.close();
  const blocked = await cardContext();
  await blocked.addInitScript(() => { Storage.prototype.setItem = () => { throw new Error('quota'); }; });
  const b = await blocked.newPage(); await b.goto(`${base}#words`, { waitUntil: 'networkidle' });
  await openConversation(b);
  await b.getByRole('button', { name: '전체', exact: true }).click();
  await b.getByRole('button', { name: '이제 알겠어요', exact: true }).click();
  assert.match(await b.locator('.study__message').textContent(), /이번 화면/);
  assert.equal(await b.locator('.study__learned').textContent(), `익힌 표현 1 / ${deckSize}`);
  await blocked.close(); checks.push('storage failure remains usable and reports unsaved state');
  const corrupt = await cardContext();
  await corrupt.addInitScript(() => {
    localStorage.setItem('nihonchizu.private-deck.v1', '{bad');
    localStorage.setItem('nihonchizu.known-cards.v1', JSON.stringify(['daily-conversation:ja:daily-002', 'daily-conversation:ja:daily-003']));
  });
  const c = await corrupt.newPage(); await c.goto(`${base}#words`, { waitUntil: 'networkidle' });
  await openConversation(c);
  await c.getByRole('button', { name: '전체', exact: true }).click();
  assert.equal(await c.locator('.study__learned').textContent(), `익힌 표현 2 / ${deckSize}`);
  assert.match(await c.locator('.study__card').getAttribute('aria-label'), /なるほど/);
  await c.getByRole('button', { name: '이제 알겠어요', exact: true }).click();
  assert.equal(await c.evaluate(() => JSON.parse(localStorage.getItem('nihonchizu.known-cards.v1')).length), 3);
  await corrupt.close(); checks.push('corrupt private deck cannot erase independent learned marks; card name includes expression');
  // Browser-local November 22 all the way through Seoul's November 23 midnight.
  const western = await cardContext({ timezoneId: 'America/Los_Angeles', locale: 'ko-KR' });
  const daily = await western.newPage();
  await daily.clock.install({ time: new Date('2026-11-22T14:59:00Z') });
  await daily.goto(`${base}#words`, { waitUntil: 'networkidle' });
  await openConversation(daily);
  const action = name => daily.locator('.study').getByRole('button', { name, exact: true }).click();
  const expressionsInList = () => daily.locator('.study__row-expression').allTextContents();
  const dateLabel = daily.locator('.study__subtitle');
  assert.ok(await dateLabel.isVisible());
  assert.match(await dateLabel.textContent(), /11월 22일.*한국 시간/);
  await action('목록');
  const day22 = await expressionsInList();
  assert.equal(day22.length, 6);
  await action('전체');
  const all = await expressionsInList();
  assert.equal(all.length, deckSize);
  const otherDay = all.find(word => !day22.includes(word));
  await action('오늘');
  await daily.locator('.study__search').fill(otherDay);
  assert.deepEqual(await expressionsInList(), []);
  await daily.locator('.study__search').fill('');
  assert.deepEqual(await expressionsInList(), day22);
  await daily.locator('.study__row').nth(3).click();
  assert.equal(await daily.locator('.study__count').textContent(), '4 / 6');
  await daily.clock.fastForward(61_000);
  assert.equal(await daily.locator('.study__count').textContent(), '1 / 6');
  await action('목록');
  assert.match(await dateLabel.textContent(), /11월 23일/);
  const day23 = await expressionsInList();
  assert.equal(day23.length, 6);
  assert.notDeepEqual([...day23].sort(), [...day22].sort());
  await daily.reload({ waitUntil: 'networkidle' });
  await openConversation(daily);
  await action('목록');
  assert.deepEqual(await expressionsInList(), day23);
  // Simulate a suspended tab: wall time jumps while timers have not fired.
  await daily.clock.setSystemTime(new Date('2026-11-23T15:01:00Z'));
  await daily.evaluate(() => window.dispatchEvent(new Event('focus')));
  assert.match(await dateLabel.textContent(), /11월 24일/);
  const day24 = await expressionsInList();
  assert.equal(day24.length, 6);
  assert.notDeepEqual([...day24].sort(), [...day23].sort());
  await western.close();
  checks.push('Seoul midnight while open, same-day reload, resumed tab, daily/full scopes and scoped search');
  assert.deepEqual(errors, []);
  console.log(JSON.stringify({ passed: checks, appErrors: errors }, null, 2));
} finally { await browser.close(); }
