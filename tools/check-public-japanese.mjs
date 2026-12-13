// Synthetic inputs only. Importing the exporter does not run its filesystem CLI.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { test } from 'node:test';
import { prepareReview } from './export-public-japanese.mjs';
import { validateJapaneseFeed } from '../scripts/validate-japanese-feed.mjs';

const sha = value => createHash('sha256').update(value).digest('hex');
const format = value => JSON.stringify(value, null, 2) + '\n';
const key = i => 'notion-' + String(i).padStart(32, '0');
const publicId = i => 'jp-' + sha('nihonchizu:public-ja:v1:' + key(i)).slice(0, 24);
const days = ids => Object.fromEntries(Array.from({ length: 31 }, (_, i) => [i + 1, i === 0 || i === 30 ? [...ids] : []]));
const first = { id: publicId(1), ja: '空', reading: 'そら', ko: '하늘' };
const previous = format({ schemaVersion: 1, deckId: 'japanese-public', title: '오늘의 일본어',
  cards: [first], today: { ja: days([first.id]), en: {} } });

function fixture(add = false) {
  const cards = [{ ...first, id: key(1), memo: 'EXCLUDED', sourcePageId: key(1) }];
  if (add) cards.push({ id: key(2), ja: '花', reading: 'はな', ko: '꽃', jaExample: 'EXCLUDED' });
  const deck = { schemaVersion: 1, deckId: 'my-notion-learning', cards, today: { ja: days(cards.map(c => c.id)), en: {} } };
  const mapping = cards.map(({ id }, i) => ({ cardId: id, primaryPageId: id.slice(7),
    primarySourceId: i ? 'daily' : 'japanese', jaExpressionSource: '한자' }));
  return { deck, mapping };
}

function prepare({ deck, mapping }, { audit = {}, revision, edits = {}, old = previous } = {}) {
  const bytes = Buffer.from(format(deck));
  const report = { status: 'pass', outputSha256: sha(bytes), deckId: deck.deckId, cardCount: deck.cards.length,
    cardSourceMapping: mapping, sourceSnapshotsUnchanged: true, sourceDatabaseSha256Before: sha('fixture'),
    sourceDatabaseSha256After: sha('fixture'), noDuplicatePageCards: true, noGuessedTranslations: true,
    relationIssues: [], ...audit };
  return prepareReview(bytes, report, edits, old, revision ?? report.outputSha256);
}

test('unchanged export stays byte-identical across multiple days and drops private fields', () => {
  const review = prepare(fixture());
  assert.deepEqual(review.plan.changes, []);
  assert.deepEqual(review.apply(review.plan), { output: previous, held: 0 });
});

test('rejects stale revision, failed checks, incorrect source mapping and missing published rows', () => {
  assert.throws(() => prepare(fixture(), { revision: sha('other') }));
  for (const audit of [{ status: 'fail' }, { outputSha256: sha('other') }, { cardCount: 2 },
    { sourceSnapshotsUnchanged: false }, { sourceDatabaseSha256After: sha('other') }, { relationIssues: ['issue'] },
    { noDuplicatePageCards: false }, { noGuessedTranslations: false }, { cardSourceMapping: [] }]) {
    assert.throws(() => prepare(fixture(), { audit }));
  }
  const bad = fixture();
  bad.mapping[0].primaryPageId = key(2).slice(7);
  assert.throws(() => prepare(bad));
  const missing = fixture();
  missing.deck.cards = []; missing.mapping = []; missing.deck.today.ja = days([]);
  assert.throws(() => prepare(missing));
});

test('an unknown collection cannot add a card or appear in a review day', () => {
  const f = fixture(true);
  f.mapping[1].primarySourceId = 'other';
  assert.throws(() => prepare(f));
  f.deck.today.ja = days([key(1)]);
  const review = prepare(f);
  assert.deepEqual(review.plan.changes, []);
  assert.equal(review.apply(review.plan).output, previous);
});

test('new daily card requires manual approval and only its public fields survive', () => {
  const { plan, apply } = prepare(fixture(true));
  const card = { id: publicId(2), ja: '花', reading: 'はな', ko: '꽃' };
  assert.deepEqual(plan.changes, [{ card, approve: false }]);
  assert.deepEqual(apply(plan), { output: previous, held: 1 });
  plan.changes[0].approve = true;
  const { output, held } = apply(plan);
  assert.equal(held, 0);
  assert.deepEqual(JSON.parse(output), { ...JSON.parse(previous), cards: [first, card],
    today: { ja: days([first.id, card.id]), en: {} } });
});

test('withheld updates keep the old edition and blocked new cards stay out of every day', () => {
  const f = fixture(true);
  f.deck.cards[0].ko = '하늘빛';
  f.mapping[1].jaExpressionSource = 'private example';
  const review = prepare(f);
  assert.deepEqual(review.plan.blocked, [publicId(2)]);
  assert.deepEqual(review.apply(review.plan), { output: previous, held: 2 });
  f.deck.cards[0].ko = '메모: EXCLUDED';
  const blocked = prepare(f);
  assert.deepEqual(blocked.plan.blocked, [first.id, publicId(2)]);
  assert.doesNotMatch(format(blocked.plan), /EXCLUDED/);
  assert.deepEqual(blocked.apply(blocked.plan), { output: previous, held: 2 });
});

test('approvals cannot be replayed after source, edit, decision text or previous snapshot changes', () => {
  const f = fixture(true);
  const review = prepare(f);
  const { plan } = review;
  plan.changes[0].approve = true;
  assert.throws(() => prepare(f, { old: previous + '\n' }).apply(plan));
  assert.throws(() => prepare(f, { edits: { [publicId(2)]: { ja: '花', reading: 'はな', ko: '꽃송이' } } }).apply(plan));
  f.deck.cards[1].ko = '꽃송이';
  assert.throws(() => prepare(f).apply(plan));
  plan.changes[0].card.ko = '변조';
  assert.throws(() => review.apply(plan));
});

test('private and public day maps reject incomplete, malformed, duplicate and unknown entries', () => {
  for (const change of [ja => delete ja[31], ja => { ja['01'] = ja[1]; delete ja[1]; },
    ja => { ja[1] = null; }, ja => ja[1].push(ja[1][0]), ja => ja[1].push(publicId(3))]) {
    const f = fixture(true), published = JSON.parse(previous);
    change(f.deck.today.ja); change(published.today.ja);
    assert.throws(() => prepare(f));
    assert.throws(() => validateJapaneseFeed(format(published)));
  }
});

test('public validation rejects extra fields, duplicate keys and sensitive content without logging it', () => {
  const deck = JSON.parse(previous);
  const cards = card => format({ ...deck, cards: [{ ...first, ...card }] });
  validateJapaneseFeed(cards({ reading: '', ko: '하늘\n뜻풀이' }));
  for (const extra of [{ memo: '' }, { notionUrl: '' }, { sourcePageId: '' }, { id: key(1) }, { ja: 'あ'.repeat(301) }]) {
    assert.throws(() => validateJapaneseFeed(cards(extra)));
  }
  assert.throws(() => validateJapaneseFeed(previous.replace('"ko":', '"ko":"EXCLUDED","ko":')));
  assert.throws(() => validateJapaneseFeed(format({ ...deck, cards: [first, first] })));
  for (const value of ['https://example.test', 'example＠example.test', '０１０－００００－００００',
    key(1).slice(7), '00000000-0000-0000-0000-000000000001', 'token: sample', '[개인 메모]', '메모：', '\u200b']) {
    for (const field of ['ja', 'reading', 'ko']) {
      assert.throws(() => validateJapaneseFeed(cards({ [field]: value + ' EXCLUDED' })), e => !e.message.includes('EXCLUDED'));
    }
  }
});
