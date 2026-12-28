/** 화면 하나를 여는 데 요청은 한 번이어야 한다.
 *
 * 두 번 나가도 아무 오류가 없다 — 첫 답은 "더 새 요청이 있다" 며 버려지고, 화면은
 * 둘째 답이 올 때까지 비어 있다.  사람에게는 그저 "느리네" 로 보인다.
 */

import { act, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'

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
  vi.unstubAllGlobals()
})

function Screen({ load }: { load: () => Promise<string> }) {
  const state = useAsync(load, [], { live: true })
  return <p>{state.data ?? '불러오는 중'}</p>
}

it('여는 동안 바뀐 것이 없으면 한 번만 읽고, 첫 답을 그대로 보여 준다', async () => {
  const answers: ((value: string) => void)[] = []
  const load = vi.fn(() => new Promise<string>((resolve) => answers.push(resolve)))
  render(<Screen load={load} />)
  act(() => send(57))
  expect(load).toHaveBeenCalledTimes(1)
  await act(async () => answers[0]!('첫 답'))
  expect(screen.getByText('첫 답')).toBeInTheDocument()

  // 남이 바꾸면 그때는 다시 읽는다.
  act(() => send(58))
  expect(load).toHaveBeenCalledTimes(2)
})
