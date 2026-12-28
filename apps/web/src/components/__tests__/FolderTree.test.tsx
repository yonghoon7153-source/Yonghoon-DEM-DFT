/** 폴더 줄 — 접히는가, 그리고 `+2 −1` 이 무엇을 기준으로 세는가 (ADR 0035). */

import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'

import { FolderRow, FreshMark, useFolders } from '../FolderTree'

interface Row {
  id: number | string; group: number | null; name: string; parent: string
  stamp?: string | null
}

const place = (row: Row) => ({
  id: row.id,
  groupId: row.group,
  groupName: row.name,
  groupParentName: row.parent,
  stamp: row.stamp,
})

const CELLS: Row[] = [
  { id: 1, group: 11, name: '4.4V', parent: 'Mid_Ni' },
  { id: 2, group: 12, name: '4.2V', parent: 'Mid_Ni' },
  { id: 3, group: null, name: '', parent: '' },
]

function Harness({ rows = CELLS, filtered = false }: { rows?: Row[]; filtered?: boolean }) {
  const view = useFolders('test', rows, place, filtered)
  return (
    <table>
      <tbody>
        {view.folders.filter(view.isVisible).map((folder) => (
          <tr key={folder.key}>
            <td>
              <table>
                <tbody>
                  <FolderRow folder={folder} view={view} columns={1} />
                  {view.isFolded(folder.key) ? null : folder.items.map((row) => (
                    <tr key={row.id}>
                      <td>셀 {row.id}<FreshMark on={view.refreshed(row)} /></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}

beforeEach(() => window.localStorage.clear())
afterEach(() => window.localStorage.clear())

describe('폴더 줄', () => {
  it('최상위는 펴져 있고 소그룹은 접혀 있다 — 파일 탐색기의 모양', () => {
    render(<Harness />)
    // 최상위는 펴져 있으므로 그 아래 소그룹 줄이 보인다.
    expect(screen.getByText('Mid_Ni')).toBeInTheDocument()
    expect(screen.getByText('4.4V')).toBeInTheDocument()
    // 그런데 소그룹은 접혀 있어 그 안의 셀은 아직 없다.
    expect(screen.queryByText('셀 1')).toBeNull()
    // 그룹 없는 것은 최상위라 (깊이 0) 곧바로 보인다.
    expect(screen.getByText('그룹 없음')).toBeInTheDocument()
    expect(screen.getByText('셀 3')).toBeInTheDocument()
  })

  it('소그룹을 펴면 그 안이 나온다', async () => {
    render(<Harness />)
    await userEvent.click(screen.getByRole('button', { name: '4.4V 펼치기' }))
    expect(screen.getByText('셀 1')).toBeInTheDocument()
  })

  it('최상위를 접으면 그 소그룹까지 같이 숨는다', async () => {
    render(<Harness />)
    await userEvent.click(screen.getByRole('button', { name: 'Mid_Ni 접기' }))
    // 자식 폴더 줄 자체가 사라진다 — 남으면 부모 없는 폴더가 떠 있게 된다.
    expect(screen.queryByText('4.4V')).toBeNull()
    // 형제 폴더는 그대로.
    expect(screen.getByText('그룹 없음')).toBeInTheDocument()
  })

  it('손으로 바꾼 것은 새로고침 뒤에도 그대로 — 기본과 갈라져야 한다', async () => {
    const first = render(<Harness />)
    // 기본과 **반대로** 둘 다 바꾼다: 최상위는 접고 소그룹은 편다.
    await userEvent.click(screen.getByRole('button', { name: '4.4V 펼치기' }))
    await userEvent.click(screen.getByRole('button', { name: '그룹 없음 접기' }))
    first.unmount()

    render(<Harness />)
    expect(await screen.findByRole('button', { name: '4.4V 접기' })).toBeInTheDocument()
    expect(screen.getByText('셀 1')).toBeInTheDocument()
    // 일부러 접은 최상위가 기본(펴짐)으로 되돌아가면 안 된다 — 목록 하나로는
    // "안 건드림" 과 "일부러 접음" 이 같아져서 그렇게 됐다.
    expect(screen.getByRole('button', { name: '그룹 없음 펼치기' })).toBeInTheDocument()
    expect(screen.queryByText('셀 3')).toBeNull()
  })

  it('처음 보는 사람에게는 표시가 없다 — 기억이 없는 것은 새 것이 아니다', () => {
    render(<Harness />)
    expect(screen.queryByTitle(/지난번에 이 화면을 떠날 때/)).toBeNull()
  })

  it('지난번에 없던 셀은 `+1`, 있던 셀이 빠지면 `−1`', () => {
    const first = render(<Harness rows={CELLS} />)
    first.unmount()

    // 하나 들어오고 하나 나갔다.  개수만 셌으면 0 이라 아무 일도 없던 것처럼
    // 보였을 자리다.
    render(<Harness rows={[
      { id: 4, group: 11, name: '4.4V', parent: 'Mid_Ni' },
      { id: 2, group: 12, name: '4.2V', parent: 'Mid_Ni' },
      { id: 3, group: null, name: '', parent: '' },
    ]} />)
    // 들어온 것과 나간 것은 따로 그린다 — 색이 다르므로 조각도 둘이다.
    // **접힌 소그룹의 것도 최상위가 대신 말해 준다.**  그것이 `subtree` 로
    // 세는 이유다 — 첫 화면에서 어느 묶음이 움직였는지 훑는 것이 용도다.
    const badges = screen.getAllByTitle(/지난번에 이 화면을 떠날 때/)
    // Mid_Ni(최상위) 와 4.4V(소그룹) 가 같은 수를 말한다.
    expect(badges.map((node) => node.textContent)).toEqual(['+1', '−1', '+1', '−1'])
    expect(badges[0]!.className).toContain('more')
    expect(badges[1]!.className).toContain('less')
    // 그러면서 소그룹은 여전히 접혀 있다 — 셀은 안 보인다.
    expect(screen.queryByText('셀 4')).toBeNull()
  })

  describe('걸러 놓은 동안', () => {
    const badges = () => screen.queryAllByTitle(/지난번에 이 화면을 떠날 때/)
      .map((node) => node.textContent)
    const onlyFirst = CELLS.slice(0, 1)

    it('안 보이는 셀을 나간 셀로 세지 않는다', () => {
      render(<Harness />).unmount()
      const view = render(<Harness />)
      view.rerender(<Harness rows={onlyFirst} filtered />)
      expect(badges()).toEqual([])
    })

    it('그대로 떠나도 다음에 `+n` 이 붙지 않는다 — 걸러진 목록은 기억할 것이 아니다', () => {
      render(<Harness />).unmount()
      const view = render(<Harness />)
      view.rerender(<Harness rows={onlyFirst} filtered />)
      view.unmount()
      render(<Harness />)
      expect(badges()).toEqual([])
    })

    it('들어온 셀은 걸러 놓아도 센다', () => {
      render(<Harness rows={CELLS.slice(1)} />).unmount()
      render(<Harness rows={onlyFirst} filtered />)
      expect(badges()).toEqual(['+1', '+1'])   // 최상위와 그 소그룹
    })

    it('조건을 풀어도 새 답이 오기 전의 목록은 아직 걸러진 것이다', () => {
      // 라이브러리는 서버가 거른다: 조건을 지운 순간에는 옛 답을 그대로 들고 있다.
      render(<Harness />).unmount()
      const view = render(<Harness rows={onlyFirst} filtered />)
      view.rerender(<Harness rows={onlyFirst} />)
      expect(badges()).toEqual([])
      view.unmount()                            // 답이 오기 전에 떠나도
      const next = render(<Harness />)
      expect(badges()).toEqual([])
      next.unmount()
      // 답이 온 뒤에는 다시 센다.
      const last = render(<Harness rows={onlyFirst} filtered />)
      last.rerender(<Harness rows={CELLS.slice(0, 2)} />)
      expect(badges()).toEqual([])              // 남은 두 폴더는 그대로다
      last.unmount()
      render(<Harness />)
      expect(badges()).toEqual(['+1'])          // 그 사이 '그룹 없음' 이 생겼다
    })
  })

  describe('있던 셀에 파일이 또 올라오면', () => {
    const day = (n: number) => `2026-12-0${n}T00:00:00`
    const rows = (...stamps: (string | null)[]): Row[] =>
      CELLS.map((cell, index) => ({ ...cell, stamp: stamps[index] ?? null }))
    /** 폴더 줄마다 이름 뒤에 붙은 것. */
    const marks = () => screen.getAllByRole('button', { name: /펼치기|접기/ }).map((button) =>
      button.closest('span')!.textContent!.replace(/^[▾▸]/, ''))

    it('셀 수가 그대로여도 폴더가 말한다 — 접힌 소그룹의 것은 최상위도', async () => {
      render(<Harness rows={rows(day(1), day(1), day(1))} />).unmount()
      render(<Harness rows={rows(day(2), day(1), day(1))} />)
      expect(marks()).toEqual([
        'Mid_Ni · 2개갱신 1', '4.2V · 1개', '4.4V · 1개갱신 1', '그룹 없음 · 1개'])
      // 열어 보면 어느 셀인지도.
      await userEvent.click(screen.getByRole('button', { name: '4.4V 펼치기' }))
      await userEvent.click(screen.getByRole('button', { name: '4.2V 펼치기' }))
      expect(screen.getByText('셀 1').textContent).toBe('셀 1갱신')
      expect(screen.getByText('셀 2').textContent).toBe('셀 2')
    })

    it('보고 나면 다음에는 없다', () => {
      render(<Harness rows={rows(day(1), day(1), day(1))} />).unmount()
      render(<Harness rows={rows(day(2), day(1), day(1))} />).unmount()
      render(<Harness rows={rows(day(2), day(1), day(1))} />)
      expect(marks().join()).not.toContain('갱신')
    })

    it('보는 동안 올라온 것은 그 자리에서 뜨고, 보고 떠났으면 다음에는 없다', () => {
      render(<Harness rows={rows(day(1), day(1), day(1))} />).unmount()
      const view = render(<Harness rows={rows(day(1), day(1), day(1))} />)
      expect(marks().join()).not.toContain('갱신')
      view.rerender(<Harness rows={rows(day(1), day(1), day(2))} />)
      expect(marks().at(-1)).toBe('그룹 없음 · 1개갱신 1')
      view.unmount()
      render(<Harness rows={rows(day(1), day(1), day(2))} />)
      expect(marks().join()).not.toContain('갱신')
    })

    it('새로 들어온 셀은 `+1` 이지 갱신이 아니다 — 같은 셀을 두 번 세지 않는다', () => {
      render(<Harness rows={rows(day(1), day(1), day(1)).slice(1)} />).unmount()
      render(<Harness rows={rows(day(2), day(1), day(1))} />)
      expect(marks()).toEqual([
        'Mid_Ni · 2개+1', '4.2V · 1개', '4.4V · 1개+1', '그룹 없음 · 1개'])
    })

    it('폴더를 옮긴 셀도 그 폴더에는 `+1` 뿐이다 — 최상위에는 있던 셀이라 갱신이다', () => {
      render(<Harness rows={rows(day(1), day(1), day(1))} />).unmount()
      const [first, ...rest] = rows(day(2), day(1), day(1))
      render(<Harness rows={[{ ...first!, group: 2, name: '4.2V' }, ...rest]} />)
      expect(marks()).toEqual(['Mid_Ni · 2개갱신 1', '4.2V · 2개+1', '그룹 없음 · 1개'])
    })

    it('비어 있던 셀에 첫 파일이 올라온 것도 갱신이다', () => {
      render(<Harness rows={rows(null, day(1), day(1))} />).unmount()
      render(<Harness rows={rows(day(2), day(1), day(1))} />)
      expect(marks()[0]).toBe('Mid_Ni · 2개갱신 1')
    })

    it('언제 본 것인지 모르면 말하지 않는다 — 이 기능이 처음 깔린 날이 그렇다', () => {
      render(<Harness />).unmount()             // 셀 목록만 기억하던 때
      window.localStorage.removeItem('bml.folders.seen.test')
      render(<Harness rows={rows(day(2), day(2), day(2))} />)
      expect(marks().join()).not.toContain('갱신')
    })

    it('걸러 놓은 채 떠나도 다음에 거짓으로 뜨거나 빠지지 않는다', () => {
      render(<Harness rows={rows(day(1), day(1), day(1))} />).unmount()
      const now = rows(day(2), day(1), day(2))
      render(<Harness rows={now.slice(0, 1)} filtered />).unmount()
      render(<Harness rows={now} />)
      expect(marks()).toEqual([
        'Mid_Ni · 2개갱신 1', '4.2V · 1개', '4.4V · 1개갱신 1', '그룹 없음 · 1개갱신 1'])
    })
  })

  it('묶음 이름만 강조색이다 — 수까지 같이 칠하면 도로 한 덩어리다', () => {
    render(<Harness />)
    const name = screen.getByText('Mid_Ni')
    expect(name.className).toContain('folder-name')
    // 소그룹은 `.sub` 다 — **원래 색**으로 돌아가고 한 눈금 작다.  둘 다
    // 파랗게 두면 층이 사라진다 (색 규칙은 `stylesheet.test.ts` 가 잡는다).
    expect(screen.getByText('4.4V').className).toContain('sub')
    expect(name.className).not.toContain('sub')
    // `· 3개` 는 이름 밖에 남아야 한다 -- 안에 들어가면 같이 칠해진다.
    expect(name.textContent).toBe('Mid_Ni')
  })

  it('셀에 안 붙은 줄도 센다 — 열쇠가 숫자가 아니어도', () => {
    // EIS·GITT 대시보드에는 `sample_id` 가 없는 줄이 있다.  전부 같은 값으로
    // 두면 서로 구별이 안 되어 **하나 들어오고 하나 나간 날이 0 으로 보인다.**
    const loose = (name: string): Row =>
      ({ id: `f:${name}`, group: null, name: '', parent: '' })
    const first = render(<Harness rows={[loose('a.mpr'), loose('b.mpr')]} />)
    first.unmount()

    render(<Harness rows={[loose('a.mpr'), loose('c.mpr')]} />)
    const badges = screen.getAllByTitle(/지난번에 이 화면을 떠날 때/)
    expect(badges.map((node) => node.textContent)).toEqual(['+1', '−1'])
  })
})
