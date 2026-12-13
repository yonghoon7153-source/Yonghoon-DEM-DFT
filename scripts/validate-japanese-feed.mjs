// Never put a rejected value or the JSON parser's excerpt in a public build log.
const days = Array.from({ length: 31 }, (_, i) => String(i + 1));
const privateText = [
  ['link', /(?:[a-z][a-z0-9+.-]*:\/\/|(?:https?|mailto|tel|sms|data|javascript|notion):|\/\/[^\s/]+\.|www\.|[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,63}(?![a-z0-9-]))/i],
  ['contact', /@|\d(?:[\s().‐‑–—−-]*\d){8}|\d{3,4}[-‐‑–—−]\d{4}/],
  ['page identifier', /[a-f0-9]{8}-?[a-f0-9]{4}-?[a-f0-9]{4}-?[a-f0-9]{4}-?[a-f0-9]{12}|(?:notion|source|page)[ _-]*(?:page)?[ _-]*(?:id|url)|raw_json/i],
  ['credential', /\b(?:ntn_|secret_|sk-|ghp_|github_pat_|xox[baprs]-|bearer\s+)\S+|[a-z0-9_+\/-]{32,}|(?:api[_ -]?key|token|password|secret|비밀번호|암호|토큰|パスワード)\s*[:=]/i],
  ['memo marker', /(?:개인|내|수업)\s*(?:메모|노트|기록)|(?:메모|원문|노션|비공개|개인정보|연락처|メモ|原文|非公開|連絡先|memo|notes?|private|notion)\s*[:=\]】)]/i],
  ['hidden text', /[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f-\u009f\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff\ufffd]/],
];

export function validateJapaneseFeed(raw) {
  let feed;
  try { feed = JSON.parse(raw); }
  catch { throw new Error('malformed JSON'); }

  let keys = 0;
  function exact(row, fields, label) {
    if (!row || typeof row !== 'object' || Array.isArray(row)
        || Object.keys(row).length !== fields.length || !fields.every(k => Object.hasOwn(row, k))) {
      throw new Error(`${label}: unexpected or missing fields`);
    }
    keys += fields.length;
  }
  exact(feed, ['schemaVersion', 'deckId', 'title', 'cards', 'today'], 'deck');
  if (feed.schemaVersion !== 1 || feed.deckId !== 'japanese-public' || feed.title !== '오늘의 일본어'
      || !Array.isArray(feed.cards) || !feed.cards.length || feed.cards.length > 5000) {
    throw new Error('invalid Japanese deck metadata or card count');
  }
  const ids = new Set();
  for (const [i, card] of feed.cards.entries()) {
    const label = `card ${i + 1}`;
    exact(card, ['id', 'ja', 'reading', 'ko'], label);
    if (typeof card.id !== 'string' || !/^jp-[0-9a-f]{24}$/.test(card.id) || ids.has(card.id)) {
      throw new Error(`${label}: invalid or duplicate id`);
    }
    ids.add(card.id);
    for (const [field, max] of [['ja', 300], ['reading', 300], ['ko', 500]]) {
      const value = card[field];
      if (typeof value !== 'string' || value.length > max || (field !== 'reading' && !value.trim())) {
        throw new Error(`${label}: invalid ${field}`);
      }
      const normalized = value.normalize('NFKC');
      const match = privateText.find(([, pattern]) => pattern.test(normalized));
      if (match) throw new Error(`${label}: ${match[0]} in ${field}`);
    }
  }
  exact(feed.today, ['ja', 'en'], 'today');
  exact(feed.today.en, [], 'today.en');
  exact(feed.today.ja, days, 'today.ja');
  for (const day of days) {
    const list = feed.today.ja[day];
    if (!Array.isArray(list) || list.length > ids.size || new Set(list).size !== list.length || list.some(id => !ids.has(id))) {
      throw new Error(`today.ja day ${day}: invalid list, duplicate or unknown card id`);
    }
  }
  // JSON.parse hides earlier values for repeated keys, but the entire raw file is public.
  for (const token of raw.matchAll(/"(?:[^"\\]|\\.)*"(\s*:)?/g)) if (token[1]) keys--;
  if (keys !== 0) throw new Error('duplicate JSON field');
}
