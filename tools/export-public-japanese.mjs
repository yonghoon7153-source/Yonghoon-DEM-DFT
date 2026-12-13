// Build a review candidate from the verified, private card exporter. No credentials or network.
import { readFileSync, writeFileSync, realpathSync } from 'node:fs';
import { dirname, resolve, sep } from 'node:path';
import { parseArgs } from 'node:util';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';
import { validateJapaneseFeed } from '../scripts/validate-japanese-feed.mjs';

const sha = data => createHash('sha256').update(data).digest('hex');
const root = realpathSync(fileURLToPath(new URL('../', import.meta.url)));
const check = (ok, message) => { if (!ok) throw new Error(message); };
const readJson = bytes => {
  try { return JSON.parse(bytes); }
  catch { throw new Error('Invalid JSON in export inputs'); }
};

// Only these two source collections are approved. Use the existing exporter’s review-day lists.
const format = value => JSON.stringify(value, null, 2) + '\n';
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

export function prepareReview(bytes, audit, edits, previous, envelopeRevision) {
  validateJapaneseFeed(previous);
  const original = readJson(previous);
  const old = new Map(original.cards.map(c => [c.id, c]));
  const changes = [], blocked = [];
  const emptyDays = Object.fromEntries(Array.from({ length: 31 }, (_, i) => [i + 1, []]));
  const input = readJson(bytes);
  check(audit?.outputSha256 === envelopeRevision && audit.status === 'pass' && audit.outputSha256 === sha(bytes)
    && audit.sourceSnapshotsUnchanged === true && audit.sourceDatabaseSha256Before
    && audit.sourceDatabaseSha256Before === audit.sourceDatabaseSha256After
    && audit.noDuplicatePageCards === true && audit.noGuessedTranslations === true
    && audit.relationIssues?.length === 0, 'Unverified export or changed snapshot');
  check(input?.schemaVersion === 1 && input.deckId === 'my-notion-learning'
    && input.deckId === audit.deckId && Array.isArray(input.cards) && audit.cardCount === input.cards.length
    && audit.cardSourceMapping?.length === input.cards.length, 'Mismatched export and audit');
  const ids = new Map(), cards = [];
  for (const [i, row] of audit.cardSourceMapping.entries()) {
    const c = input.cards[i];
    check(c.id === row.cardId && /^[0-9a-f]{32}$/.test(row.primaryPageId)
      && c.id === 'notion-' + row.primaryPageId, 'Unmatched card mapping');
    if (!['japanese', 'daily'].includes(row.primarySourceId)) continue;
    check(!ids.has(c.id) && c.ja, 'Duplicate or missing Japanese record');
    const id = 'jp-' + sha('nihonchizu:public-ja:v1:' + c.id).slice(0, 24);
    const edited = Object.hasOwn(edits, id);
    // A private export can use full example sentences instead of a missing headword.
    // Require separately authored text for those cases. Never spread a private record.
    const { ja, reading, ko } = edited ? edits[id] : c;
    const next = { id, ja, reading, ko };
    ids.set(c.id, id);
    const last = old.get(id);
    old.delete(id);
    if (!same(next, last)) {
      try {
        check(edited || ['한자', '히라가나/가타카나', '히라가나', '뜻 or 문법 or 유형 (일본어 표제)'].includes(row.jaExpressionSource),
          'Unexpected source');
        check(edited || !/[가-힣]/.test(reading), 'Reading annotations');
        validateJapaneseFeed(JSON.stringify({ ...original, cards: [next], today: { ja: emptyDays, en: {} } }));
        changes.push({ card: next, approve: false });
      } catch {
        blocked.push(id);
      }
    }
    cards.push(next);
  }
  check(!old.size, 'Previously published rows are missing. Reconcile before publishing.');
  const ja = {};
  check(input.today?.ja && Object.keys(input.today.ja).length === 31, 'Review index incomplete');
  for (let day = 1; day <= 31; day++) {
    const list = input.today.ja[day];
    check(Array.isArray(list) && new Set(list).size === list.length && list.every(id => ids.has(id)), 'Invalid review group');
    ja[day] = list.map(id => ids.get(id));
  }
  // The plan lives outside Git. A decision only applies to this exact source + public snapshot.
  const plan = { revision: envelopeRevision, previous: sha(previous), changes, blocked };
  function apply(reviewed) {
    check(reviewed?.revision === plan.revision && reviewed.previous === plan.previous
      && same(reviewed.blocked, blocked) && reviewed.changes?.length === changes.length,
      'Stale or incomplete review');
    const withheld = new Set(blocked);
    for (const [i, entry] of changes.entries()) {
      const decision = reviewed.changes[i];
      check(same(decision?.card, entry.card) && typeof decision.approve === 'boolean', 'Changed review item');
      if (!decision.approve) withheld.add(entry.card.id);
    }
    const published = new Map(original.cards.map(c => [c.id, c]));
    const approved = cards.map(c => withheld.has(c.id) ? published.get(c.id) : c).filter(Boolean);
    const visible = new Set(approved.map(c => c.id));
    const today = Object.fromEntries(Object.entries(ja).map(([day, list]) => [day, list.filter(id => visible.has(id))]));
    const output = format({ schemaVersion: 1, deckId: 'japanese-public', title: '오늘의 일본어',
      cards: approved, today: { ja: today, en: {} } });
    validateJapaneseFeed(output);
    return { output, held: withheld.size };
  }
  return { plan: structuredClone(plan), apply };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    const { values } = parseArgs({ options: { deck: { type: 'string' }, audit: { type: 'string' },
      plan: { type: 'string' }, output: { type: 'string' } } });
    const { deck, audit, plan, output } = values;
    check(deck && audit && plan, 'Expected --deck FILE --audit FILE --plan FILE [--output NEW_FILE]');
    const paths = [realpathSync(deck), realpathSync(audit), realpathSync(dirname(resolve(plan)))];
    if (output) paths.push(realpathSync(plan), realpathSync(dirname(resolve(output))));
    check(paths.every(p => p !== root && !p.startsWith(root + sep)), 'Use private paths outside this repository');
    const edits = readJson(readFileSync(resolve(root, 'data/japanese-public-edits.json')));
    const previous = readFileSync(resolve(root, 'public/study-feed/japanese.v1.json'), 'utf8');
    const revision = readJson(readFileSync(resolve(root, 'public/study-feed/my-deck.v1.enc.json'))).revision;
    const review = prepareReview(readFileSync(deck), readJson(readFileSync(audit)), edits, previous, revision);
    const options = { mode: 0o600, flag: 'wx' };
    if (!output) {
      writeFileSync(plan, format(review.plan), options);
      console.log('Review required', review.plan.changes.length, 'blocked', review.plan.blocked.length);
    } else {
      const result = review.apply(readJson(readFileSync(plan)));
      writeFileSync(output, result.output, options);
      console.log('Public candidate', result.output === previous ? 'unchanged' : 'changed',
        'held', result.held, 'SHA-256', sha(result.output));
    }
  } catch (e) {
    // Do not print private paths or input fragments on errors.
    console.error(e?.constructor === Error && !e.code ? e.message : 'Public export failed. Check the private inputs and output path.');
    process.exitCode = 1;
  }
}
