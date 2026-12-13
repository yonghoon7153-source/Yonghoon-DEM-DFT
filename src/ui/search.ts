import '../styles/search.css';
import { el } from './dom';
import { searchAll, type SearchHit } from './search-index';

const BATCH = 30;

// Preserve the original spelling even when the index matched a reading or alias.
function label(className: string, text: string, query: string): HTMLElement {
  const lang = /[぀-ヿ一-龯]/.test(text) && !/[가-힣]/.test(text) ? 'ja' : undefined;
  const node = el('span', { class: className, lang });
  const start = text.toLowerCase().indexOf(query.toLowerCase());
  if (start < 0) node.textContent = text;
  else {
    const end = start + query.length;
    node.append(text.slice(0, start), el('mark', {}, text.slice(start, end)), text.slice(end));
  }
  return node;
}

export function createSearch(root: HTMLElement, onPick: (hit: SearchHit) => void, onClose?: () => void) {
  const input = root.querySelector<HTMLInputElement>('input')!;
  const list = root.querySelector<HTMLUListElement>('ul')!;
  const status = el('p', { class: 'search__status sr-only', role: 'status', 'aria-atomic': 'true' });
  root.append(status);
  input.setAttribute('role', 'combobox');
  input.setAttribute('aria-autocomplete', 'list');
  list.setAttribute('aria-label', '검색 결과');
  let query = '';
  let hits: SearchHit[] = [];
  let active = -1;

  // Mobile keyboards may shrink only the visual viewport, leaving 100dvh unchanged.
  function fitPopup() {
    if (document.activeElement !== input) return;
    const viewport = window.visualViewport;
    const height = viewport?.height ?? window.innerHeight;
    root.classList.toggle('is-compact', height < 270);
    const box = root.getBoundingClientRect();
    const room = height + (viewport?.offsetTop ?? 0) - box.bottom - 16;
    const width = (viewport?.width ?? window.innerWidth) + (viewport?.offsetLeft ?? 0) - box.left - 8;
    root.style.setProperty('--search-room', `${Math.max(0, room)}px`);
    root.style.setProperty('--search-width', `${Math.min(width, Math.max(box.width, 380))}px`);
  }

  function reset() {
    query = '';
    hits = [];
    active = -1;
    list.hidden = true;
    list.replaceChildren();
    status.classList.add('sr-only');
    status.textContent = '';
    input.removeAttribute('aria-activedescendant');
    input.setAttribute('aria-expanded', 'false');
  }

  function close() {
    input.value = '';
    if (document.activeElement === input) input.blur();
    else reset();
  }

  function pick(hit: SearchHit) {
    close();
    onPick(hit);
  }

  // A single kana may match hundreds of entries. Only build rows as they come into view.
  function appendBatch(end = list.childElementCount + BATCH) {
    const first = list.childElementCount;
    const rows = hits.slice(first, end).map((hit, i) => {
      const row = el('li', {
        role: 'option', id: `${list.id}-${first + i}`, 'aria-selected': 'false',
        'aria-posinset': String(first + i + 1), 'aria-setsize': String(hits.length),
      },
        label('r-ja', hit.title, query),
        el('span', { class: 'r-section' }, hit.section),
        hit.subtitle ? label('r-subtitle', hit.subtitle, query) : null,
      );
      row.addEventListener('click', () => pick(hit));
      return row;
    });
    list.append(...rows);
  }

  function activate(index: number) {
    list.children[active]?.setAttribute('aria-selected', 'false');
    active = index;
    if (active >= list.childElementCount) appendBatch(active + BATCH);
    const row = list.children[active]!;
    row.setAttribute('aria-selected', 'true');
    input.setAttribute('aria-activedescendant', row.id);
    row.scrollIntoView({ block: 'nearest' });
  }

  function update() {
    const value = input.value.trim();
    if (query === value) return;
    reset();
    if (!value) return;
    query = value;
    hits = searchAll(query);
    fitPopup();
    if (!hits.length) {
      status.classList.remove('sr-only');
      status.textContent = '검색 결과가 없어요. 다른 표현으로 찾아보세요.';
      return;
    }
    appendBatch();
    list.hidden = false;
    list.scrollTop = 0;
    input.setAttribute('aria-expanded', 'true');
    activate(0);
    status.textContent = `검색 결과 ${hits.length}개`;
  }

  list.addEventListener('scroll', () => {
    if (list.childElementCount < hits.length && list.scrollHeight - list.scrollTop - list.clientHeight < 160) appendBatch();
  });
  // Keep the input focused until click without cancelling touch scrolling.
  list.addEventListener('mousedown', (event) => event.preventDefault());
  input.addEventListener('input', update);
  input.addEventListener('focus', () => {
    fitPopup();
    update();
  });
  input.addEventListener('blur', () => {
    reset();
    root.classList.remove('is-compact');
    onClose?.();
  });
  window.addEventListener('resize', fitPopup);
  window.visualViewport?.addEventListener('resize', fitPopup);
  window.visualViewport?.addEventListener('scroll', fitPopup);
  input.addEventListener('keydown', (event) => {
    // Escape also closes map panels at window level. IME conversion keys belong to the IME.
    if (event.key === 'Escape') event.stopPropagation();
    if (event.isComposing || event.keyCode === 229) return;
    if (event.key === 'Escape') {
      event.preventDefault();
      close();
    } else if (hits.length && (event.key === 'ArrowDown' || event.key === 'ArrowUp')) {
      event.preventDefault();
      activate((active + (event.key === 'ArrowDown' ? 1 : -1) + hits.length) % hits.length);
    } else if (event.key === 'Enter') {
      const hit = hits[active];
      if (hit) {
        event.preventDefault();
        pick(hit);
      }
    }
  });

  if (document.activeElement === input) { fitPopup(); update(); }
  return { focus: () => input.focus({ preventScroll: true }), close };
}
