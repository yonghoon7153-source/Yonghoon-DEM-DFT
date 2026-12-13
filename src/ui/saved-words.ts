import { el } from './dom';

const SAVED_KEY = 'nihonchizu.saved-words.v1';
// One bookmark for both sides of a pair. IDs may contain colons, even in imported files.
const key = (deckId: string, cardId: string) => JSON.stringify([deckId, cardId]);
let saved = new Set<string>();
export let savedWarning = '';
export const savedChanges = new EventTarget();
export const isSaved = (deckId: string, cardId: string) => saved.has(key(deckId, cardId));

function readSaved() {
  try {
    const ids: unknown = JSON.parse(localStorage.getItem(SAVED_KEY) ?? '[]');
    if (!Array.isArray(ids) || !ids.every(id => typeof id === 'string')) throw new Error();
    saved = new Set(ids);
    savedWarning = '';
  } catch {
    // Leave an unreadable store intact. This tab can still use temporary bookmarks.
    savedWarning = '저장한 단어를 읽지 못했어요. 별표 변경은 이번 화면에서만 유지돼요.';
  }
}

function paint(button: HTMLButtonElement) {
  const active = saved.has(button.dataset.wordKey!);
  const tooltip = savedWarning || (active ? '저장 해제' : '이 브라우저에 저장');
  if (button.getAttribute('aria-pressed') === String(active) && button.title === tooltip) return;
  button.setAttribute('aria-pressed', String(active));
  button.title = tooltip;
  button.replaceChildren(
    el('span', { class: 'word-save__star', 'aria-hidden': 'true' }, active ? '★' : '☆'),
    el('span', { class: 'word-save__text' }, !active ? '저장' : savedWarning ? '임시' : '저장됨'),
  );
}

export function refreshSaveButtons(root: ParentNode) {
  root.querySelectorAll<HTMLButtonElement>('.word-save').forEach(paint);
}

function changed() {
  // Both map and study views may be mounted. Never hold onto discarded list rows.
  refreshSaveButtons(document);
  savedChanges.dispatchEvent(new Event('change'));
}

readSaved();
window.addEventListener('storage', event => {
  if (event.key === SAVED_KEY || event.key === null) { readSaved(); changed(); }
});

export function createSaveButton(deckId: string, cardId: string, label: string): HTMLButtonElement {
  const button = el('button', { type: 'button', class: 'word-save', 'aria-label': `${label} 저장` });
  const id = key(deckId, cardId);
  button.dataset.wordKey = id;
  paint(button);
  button.addEventListener('click', () => {
    if (saved.has(id)) saved.delete(id); else saved.add(id);
    if (!savedWarning) {
      try { localStorage.setItem(SAVED_KEY, JSON.stringify([...saved])); }
      catch { savedWarning = '별표 변경은 이번 화면에서만 유지돼요. 브라우저 저장 공간을 확인해 주세요.'; }
    }
    changed();
  });
  return button;
}
