/** 화면 하나를 여는 데 요청은 한 번이어야 한다.
 *
 * 두 번 나가도 아무 오류가 없다 — 첫 답은 "더 새 요청이 있다" 며 버려지고, 화면은
 * 둘째 답이 올 때까지 비어 있다.  사람에게는 그저 "느리네" 로 보인다.
 *
 * 바뀌었다는 소식이 답보다 자주 오면 그 버리기가 끝나지 않는다.  44번 이어서 지운
 * 날, 켜 둔 화면 모두가 회색 줄인 채로 멈췄다 (ADR 0048 보완 6).
 */

import { act, render, screen } from '@testing-library/react'
import { StrictMode } from 'react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { useAsync } from '../hooks'
import { _reset } from '../live'

let send: (revision: number) => void = () => {}

class FakeStream {
  onerror: (() => void) | null = null
  addEventListener(_name: string, handler: (event: MessageEvent<string>) => void) {
    send = (revision) => handler({ data: String(revision) } as MessageEvent<string>)
  }
  close() {}
}

beforeEach(() => {
  vi.stubGlobal('EventSource', FakeStream)
  const meta = document.createElement('meta')
  meta.name = 'workbench-revision'
  meta.content = '57'
  document.head.append(meta)
  _reset()
})

afterEach(() => {
  document.head.querySelector('meta[name="workbench-revision"]')?.remove()
  _reset()
  vi.useRealTimers()
  vi.unstubAllGlobals()
})

function Screen({ load, cell = 1, refreshMs, enabled }: {
  load: (cell: number) => Promise<string>
  cell?: number
  refreshMs?: number
  enabled?: boolean
}) {
  const state = useAsync(() => load(cell), [cell], { live: true, refreshMs, enabled })
  return (
    <>
      <p>{state.data ?? '불러오는 중'}</p>
      {state.error && <p>오류 {state.error}</p>}
      <button onClick={state.reload}>다시</button>
    </>
  )
}

/** 부를 때마다 답을 우리가 쥐고 있는 loader. */
function held() {
  const answers: { ok: (value: string) => void; fail: (cause: Error) => void }[] = []
  const load = vi.fn((_cell: number) => new Promise<string>((ok, fail) => answers.push({ ok, fail })))
  const answer = (index: number, value: string) => act(async () => answers[index]!.ok(value))
  const fail = (index: number, why: string) => act(async () => answers[index]!.fail(new Error(why)))
  return { load, answer, fail }
}

it('여는 동안 바뀐 것이 없으면 한 번만 읽고, 첫 답을 그대로 보여 준다', async () => {
  const { load, answer } = held()
  render(<Screen load={load} />)
  act(() => send(57))
  expect(load).toHaveBeenCalledTimes(1)
  await answer(0, '첫 답')
  expect(screen.getByText('첫 답')).toBeInTheDocument()

  // 남이 바꾸면 그때는 다시 읽는다.
  act(() => send(58))
  expect(load).toHaveBeenCalledTimes(2)
})

it('개발 모드(`bml dev`)는 화면을 붙였다 떼고 다시 붙인다 — 그래도 답이 뜨고, 뒤의 소식도 듣는다', async () => {
  const { load, answer } = held()
  render(<StrictMode><Screen load={load} /></StrictMode>)
  const asked = load.mock.calls.length
  await answer(asked - 1, '첫 답')
  expect(screen.getByText('첫 답')).toBeInTheDocument()

  act(() => send(58))
  expect(load).toHaveBeenCalledTimes(asked + 1)
  await answer(asked, '둘째 답')
  expect(screen.getByText('둘째 답')).toBeInTheDocument()
})

describe('답을 기다리는 동안 바뀌면', () => {
  beforeEach(() => {
    vi.useFakeTimers()
  })

  it('묻던 것을 버리지 않는다 — 답이 오면 보여 주고, 그 다음에 한 번만 더 묻는다', async () => {
    const { load, answer } = held()
    render(<Screen load={load} />)
    // 44번 이어서 지운 날의 모양: 첫 답이 오기 전에 소식이 계속 온다.
    for (let revision = 58; revision < 102; revision += 1) act(() => send(revision))
    expect(load).toHaveBeenCalledTimes(1)

    await answer(0, '첫 답')
    expect(screen.getByText('첫 답')).toBeInTheDocument()

    // 마흔네 번 바뀌었어도 뒤따르는 것은 한 번이고, 그 답이 마지막 모습이다.
    await act(async () => vi.advanceTimersByTimeAsync(60_000))
    expect(load).toHaveBeenCalledTimes(2)
    await answer(1, '마지막 모습')
    expect(screen.getByText('마지막 모습')).toBeInTheDocument()
    await act(async () => vi.advanceTimersByTimeAsync(60_000))
    expect(load).toHaveBeenCalledTimes(2)
  })

  it('주기로 다시 읽는 것도 기다리는 답을 버리지 않는다', async () => {
    const { load, answer } = held()
    render(<Screen load={load} refreshMs={30_000} />)
    await act(async () => vi.advanceTimersByTimeAsync(95_000)) // 답이 늦다: 주기가 세 번 지났다
    expect(load).toHaveBeenCalledTimes(1)
    await answer(0, '늦은 답')
    expect(screen.getByText('늦은 답')).toBeInTheDocument()
  })

  it('실패한 답도 마찬가지다 — 오류를 말하고, 한 번 더 묻는다', async () => {
    const { load, answer, fail } = held()
    render(<Screen load={load} />)
    act(() => send(58))
    await fail(0, '서버가 바쁩니다')
    expect(screen.getByText(/서버가 바쁩니다/)).toBeInTheDocument()
    await act(async () => vi.advanceTimersByTimeAsync(60_000))
    await answer(1, '이번에는 됐다')
    expect(screen.getByText('이번에는 됐다')).toBeInTheDocument()
    expect(screen.queryByText(/서버가 바쁩니다/)).toBeNull()
  })

  it('다른 것을 물으면 옛 물음의 답은 버린다', async () => {
    const { load, answer } = held()
    const view = render(<Screen load={load} cell={1} />)
    act(() => send(58)) // 1번 셀의 답을 기다리는 중에 소식이 왔고,
    view.rerender(<Screen load={load} cell={2} />) // 사람은 2번 셀로 갔다
    expect(load.mock.calls.map(([cell]) => cell)).toEqual([1, 2])

    await answer(0, '1번 셀')
    expect(screen.queryByText('1번 셀')).toBeNull()
    await answer(1, '2번 셀')
    expect(screen.getByText('2번 셀')).toBeInTheDocument()
    // 소식은 2번 셀을 묻기 **전** 것이라 그 답이 이미 담고 있다.  또 묻지 않는다.
    await act(async () => vi.advanceTimersByTimeAsync(60_000))
    expect(load).toHaveBeenCalledTimes(2)
  })

  it('내가 고치고 다시 읽는 것은 기다리지 않는다 — 앞엣것은 고치기 전의 답이다', async () => {
    const { load, answer } = held()
    render(<Screen load={load} />)
    act(() => screen.getByText('다시').click())
    expect(load).toHaveBeenCalledTimes(2)
    await answer(0, '고치기 전')
    expect(screen.queryByText('고치기 전')).toBeNull()
    await answer(1, '고친 뒤')
    expect(screen.getByText('고친 뒤')).toBeInTheDocument()
  })
})

describe('바뀐 것이 잇따르면', () => {
  beforeEach(() => {
    vi.useFakeTimers()
  })

  it('첫 소식은 바로, 그 뒤는 쉬었다가 — 서버가 숨 쉴 틈을 준다', async () => {
    const { load, answer } = held()
    render(<Screen load={load} />)
    await answer(0, '처음')
    act(() => send(58))
    expect(load).toHaveBeenCalledTimes(2) // 바로
    await answer(1, '하나 바뀜')

    act(() => send(59))
    act(() => send(60))
    expect(load).toHaveBeenCalledTimes(2) // 방금 읽었다
    await act(async () => vi.advanceTimersByTimeAsync(2_000))
    expect(load).toHaveBeenCalledTimes(3) // 두 소식에 한 번
    await answer(2, '둘 더 바뀜')
    expect(screen.getByText('둘 더 바뀜')).toBeInTheDocument()
  })

  it('답이 오래 걸리는 화면일수록 더 쉰다', async () => {
    const { load, answer } = held()
    render(<Screen load={load} />)
    act(() => send(58))
    await act(async () => vi.advanceTimersByTimeAsync(4_000)) // 답에 4초가 걸렸다
    await answer(0, '4초 걸린 답')
    await act(async () => vi.advanceTimersByTimeAsync(11_000))
    expect(load).toHaveBeenCalledTimes(1)
    await act(async () => vi.advanceTimersByTimeAsync(1_000)) // 세 배를 쉬었다
    expect(load).toHaveBeenCalledTimes(2)
  })

  it('화면을 떠나면 예약해 둔 것도 없던 일이다', async () => {
    const { load, answer } = held()
    const view = render(<Screen load={load} />)
    act(() => send(58))
    await answer(0, '첫 답')
    view.unmount()
    await vi.advanceTimersByTimeAsync(60_000)
    expect(load).toHaveBeenCalledTimes(1)
  })

  it('꺼 둔 화면은 묻지 않고, 다시 켜면 묻는다', async () => {
    const { load, answer } = held()
    const view = render(<Screen load={load} />)
    act(() => send(58))
    view.rerender(<Screen load={load} enabled={false} />)
    await answer(0, '첫 답')
    await act(async () => vi.advanceTimersByTimeAsync(60_000))
    expect(load).toHaveBeenCalledTimes(1)
    view.rerender(<Screen load={load} enabled />)
    expect(load).toHaveBeenCalledTimes(2)
  })
})
