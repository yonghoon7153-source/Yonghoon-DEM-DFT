import { useCallback, useEffect, useRef, useState } from 'react'

import { ApiError } from './api'
import { currentRevision, subscribe } from './live'

export interface AsyncState<T> {
  data: T | null
  error: string | null
  loading: boolean
  reload: () => void
}

/** Where one loader is with the question it is asking. */
interface Turn {
  running: boolean
  /** Something changed while it was running, so its answer is already old. */
  missed: boolean
  restUntil: number
  timer?: ReturnType<typeof setTimeout>
}

/** How long a screen rests after re-reading because somebody else changed something.
 *
 * Three times what the answer took, so one open screen keeps the server busy
 * for a quarter of the time at most.  At least two seconds -- thirteen files
 * uploaded in a row are thirteen changes -- and never more than fifteen. */
const restAfter = (tookMs: number) => Math.min(15_000, Math.max(2_000, 3 * tookMs))

/** Run an async loader, keeping the last good value while a reload is in flight.
 *
 * Keeping stale data visible matters here: changing a mass re-fetches the whole
 * cycle table, and blanking the screen on every keystroke would make the panel
 * unusable.
 *
 * There are two reasons to load, and they are not the same:
 *
 * - **A different question** -- another cell, another basis, or `reload()` after
 *   this screen saved something.  It starts at once, and an answer still on its
 *   way is thrown away: it answers something nobody is asking any more.
 * - **The same question again** -- somebody else changed something, or it is time
 *   to look.  The answer on its way is still the answer to this question, so it
 *   is kept and shown, and one more load follows it.  Throwing it away meant
 *   that changes arriving faster than answers left every open screen empty for
 *   as long as they kept arriving, with the server still working on all the
 *   answers nobody would look at (ADR 0048, supplement 6).
 */
export function useAsync<T>(
  loader: () => Promise<T>,
  deps: unknown[],
  options: { enabled?: boolean; refreshMs?: number; live?: boolean } = {},
): AsyncState<T> {
  const enabled = options.enabled ?? true
  const refreshMs = options.refreshMs ?? 0
  // `live` puts this loader on the server's change stream: when anybody --
  // here or on somebody else's machine -- changes something, it re-runs.
  // The last good value stays up while it does, so the screen does not blink on
  // every edit.
  const revision = useLiveRevision(options.live ?? false)
  const [data, setData] = useState<T | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(enabled)
  const [nonce, setNonce] = useState(0)
  const [ticks, setTicks] = useState(0)
  const latest = useRef(0)
  const newestLoader = useRef(loader)
  const asked = useRef<unknown[]>([])
  const turn = useRef<Turn>({ running: false, missed: false, restUntil: 0 })

  function load(because: 'new question' | 'same question') {
    const now = turn.current
    clearTimeout(now.timer)
    now.timer = undefined
    now.running = true
    now.missed = false
    const ticket = ++latest.current
    const began = Date.now()
    setLoading(true)
    newestLoader
      .current()
      .then((value) => {
        if (ticket !== latest.current) return // a newer question already won
        setData(value)
        setError(null)
      })
      .catch((cause: unknown) => {
        if (ticket !== latest.current) return
        setError(cause instanceof ApiError ? cause.message : String(cause))
      })
      .finally(() => {
        if (ticket !== latest.current) return
        setLoading(false)
        now.running = false
        // The first change after a quiet spell shows at once; only what
        // follows right behind it waits.
        now.restUntil =
          because === 'same question' || now.missed
            ? Date.now() + restAfter(Date.now() - began)
            : 0
        if (now.missed) loadAgain()
      })
  }

  function loadAgain() {
    const now = turn.current
    if (now.running) {
      now.missed = true
      return
    }
    if (now.timer !== undefined) return // one is on its way already
    const wait = now.restUntil - Date.now()
    if (wait > 0) now.timer = setTimeout(() => load('same question'), wait)
    else load('same question')
  }

  useEffect(() => {
    newestLoader.current = loader
  })

  useEffect(() => {
    const question = [...deps, nonce, enabled]
    const same =
      question.length === asked.current.length &&
      question.every((part, index) => Object.is(part, asked.current[index]))
    asked.current = question
    if (!enabled) {
      clearTimeout(turn.current.timer)
      turn.current.timer = undefined
      turn.current.missed = false
      setLoading(false)
      return
    }
    if (same) loadAgain()
    else load('new question')
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, nonce, enabled, revision, ticks])

  // Leaving the page: nobody is waiting for the answer, or for the next look.
  useEffect(
    () => () => {
      latest.current += 1
      clearTimeout(turn.current.timer)
      turn.current = { running: false, missed: false, restUntil: 0 }
      asked.current = []
    },
    [],
  )

  const reload = useCallback(() => setNonce((n) => n + 1), [])

  // Poll, when asked.  One central instance means somebody else's upload is
  // already in the database the moment it lands -- but the page that is open
  // does not know that, so a screen left on the bench shows yesterday until
  // it is reloaded by hand.
  //
  // Paused while the tab is hidden: a cell runs for days, and a browser left
  // open overnight would otherwise ask a question a thousand times that
  // nobody is there to read the answer to.  `visibilitychange` also fires on
  // the way back, which doubles as the refresh you want when you return.
  useEffect(() => {
    if (!enabled || refreshMs <= 0) return
    const tick = () => {
      if (!document.hidden) setTicks((n) => n + 1)
    }
    const timer = setInterval(tick, refreshMs)
    document.addEventListener('visibilitychange', tick)
    return () => {
      clearInterval(timer)
      document.removeEventListener('visibilitychange', tick)
    }
  }, [enabled, refreshMs])

  return { data, error, loading, reload }
}

/** The server's change counter, or 0 when not listening.
 *
 * Shared: every caller rides the one connection `lib/live` holds for the tab.
 */
export function useLiveRevision(enabled = true): number {
  const [revision, setRevision] = useState(() => (enabled ? currentRevision() : 0))
  useEffect(() => {
    if (!enabled) return
    setRevision(currentRevision())
    return subscribe(setRevision)
  }, [enabled])
  return revision
}

/** Delay a fast-changing value so typing a mass does not fire a request per key. */
export function useDebounced<T>(value: T, delayMs = 350): T {
  const [debounced, setDebounced] = useState(value)
  useEffect(() => {
    const timer = setTimeout(() => setDebounced(value), delayMs)
    return () => clearTimeout(timer)
  }, [value, delayMs])
  return debounced
}

/** A piece of UI state that survives a reload. */
export function useStickyState<T>(key: string, initial: T): [T, (value: T) => void] {
  const [value, setValue] = useState<T>(() => {
    try {
      const stored = window.localStorage.getItem(key)
      return stored === null ? initial : (JSON.parse(stored) as T)
    } catch {
      return initial
    }
  })
  const update = useCallback(
    (next: T) => {
      setValue(next)
      try {
        window.localStorage.setItem(key, JSON.stringify(next))
      } catch {
        /* private mode; the value simply will not persist */
      }
    },
    [key],
  )
  return [value, update]
}

/** Track an element's width so a plot can resize with its container. */
export function useElementWidth<T extends HTMLElement>(): [React.RefObject<T>, number] {
  const ref = useRef<T>(null)
  const [width, setWidth] = useState(0)

  useEffect(() => {
    const element = ref.current
    if (!element) return
    const observer = new ResizeObserver((entries) => {
      const entry = entries[0]
      if (entry) setWidth(Math.floor(entry.contentRect.width))
    })
    observer.observe(element)
    setWidth(element.clientWidth)
    return () => observer.disconnect()
  }, [])

  return [ref, width]
}
