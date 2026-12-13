import { parseDeck, type WordDeck } from './word-deck';

const CACHE_KEY = 'nihonchizu.public-japanese.v1';
const MAX_LENGTH = 8 * 1024 * 1024;

function fields(value: unknown, names: string[]): value is Record<string, unknown> {
  return !!value && typeof value === 'object' && !Array.isArray(value)
    && Object.keys(value).length === names.length && names.every(key => Object.hasOwn(value, key));
}

// Check the wire format before parseDeck fills in optional bilingual and private fields.
function parsePublic(text: string): WordDeck {
  if (text.length > MAX_LENGTH) throw new Error('Public deck too large');
  const data: unknown = JSON.parse(text);
  if (!fields(data, ['schemaVersion', 'deckId', 'title', 'cards', 'today'])
    || data.deckId !== 'japanese-public' || data.title !== '오늘의 일본어'
    || !fields(data.today, ['ja', 'en']) || !fields(data.today.en, [])
    || !fields(data.today.ja, Array.from({ length: 31 }, (_, i) => String(i + 1)))
    || !Array.isArray(data.cards) || data.cards.some(card =>
      !fields(card, ['id', 'ja', 'reading', 'ko']) || typeof card.id !== 'string'
      || !/^jp-[0-9a-f]{24}$/.test(card.id)
      || [card.ja, card.reading, card.ko].some(s => typeof s !== 'string' || /https?:\/\//i.test(s)))) {
    throw new Error('Invalid public Japanese deck');
  }
  const deck = parseDeck(data);
  for (const card of deck.cards) card.category = '일본어';
  return deck;
}

export function cachedJapanese(): WordDeck | undefined {
  try {
    const text = localStorage.getItem(CACHE_KEY);
    if (text) return parsePublic(text);
  } catch { /* A disabled or obsolete cache does not prevent the next fetch. */ }
}

// Only the public endpoint can populate this cache. Never serialize an active study panel.
export async function fetchJapanese(signal: AbortSignal): Promise<WordDeck> {
  const response = await fetch(`${import.meta.env.BASE_URL}study-feed/japanese.v1.json`, {
    mode: 'same-origin', credentials: 'omit', redirect: 'error', cache: 'no-store', signal,
  });
  if (!response.ok || Number(response.headers.get('Content-Length')) > MAX_LENGTH) throw new Error('Public deck unavailable');
  const text = await response.text();
  const deck = parsePublic(text);
  signal.throwIfAborted();
  try {
    if (localStorage.getItem(CACHE_KEY) !== text) localStorage.setItem(CACHE_KEY, text);
  } catch { /* The validated in-memory copy still works. */ }
  return deck;
}
