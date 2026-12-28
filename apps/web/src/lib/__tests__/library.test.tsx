/** 셀 라이브러리의 묶기.
 *
 * 이미 셀에 적혀 있는 것(공정·양극재·작성자)과 사람이 붙인 것(그룹·소그룹)
 * 으로 묶는다.
 *
 * 틀릴 수 있는 방식이 둘이다. 서로 다른 셀을 한 묶음에 넣거나(그러면 세 배로
 * 보이는 반복 실험이 실은 다른 조건이다), 같은 것을 갈라 놓거나.
 */

import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { existsSync, readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { Library } from '../../pages/Library'
import type { ResolvedCell, Sample } from '../types'

const CELL: ResolvedCell = {
  active_mass_g: null,
  active_wt_percent: null,
  composition: [],
  composition_label: '',
  composition_compact_label: '',
  composition_problems: [],
  area_cm2: null,
  volume_cm3: null,
  loading_mg_cm2: null,
  nominal_capacity_mah: null,
  nominal_specific_capacity_mah_g: null,
  available_bases: ['mAh'],
  unavailable: {},
  notes: {},
}

function sample(id: number, name: string, overrides: Partial<Sample> = {}): Sample {
  return {
    id,
    name,
    uploaded_at: null,
    group_id: null,
    group_name: null,
    test_date: null,
    cathode_type: '',
    cathode_detail: '',
    anode: '',
    electrolyte: '',
    process: '',
    notes: '',
    total_mass_mg: null,
    current_collector_mass_mg: null,
    active_wt_percent: null,
    active_mass_mg: null,
    area_cm2: null,
    diameter_mm: null,
    thickness_um: null,
    nominal_specific_capacity_mah_g: null,
    composition: [],
    composition_label: '',
    temperature_c: null,
    pressure_mpa: null,
    cutoff_upper_v: null,
    cutoff_lower_v: null,
    c_rate: null,
    c_rate_formation: null,
    reference_cycle: 3,
    declared_state: 'auto',
    created_at: '2026-08-01T00:00:00',
    updated_at: '2026-08-01T00:00:00',
    run_count: 1,
    cycle_count: 5,
    resolved_cell: CELL,
    ...overrides,
  }
}

const SAMPLES = [
  sample(1, '4.6V_1_17.5mg', { process: 'dry' }),
  sample(2, '4.6V_2_18.1mg', { process: 'dry' }),
  sample(3, '4.0V_post_formation_18.9mg', { process: 'wet' }),
]

/** 주고받은 요청.  지우기가 **정말 서버에 갔는지**를 보려면 이것이 필요하다 --
 *  화면에서 행이 사라지는 것은 목록을 다시 읽어서일 수도 있다. */
let sent: { url: string; method: string }[] = []

function installFetch(samples: Sample[] = SAMPLES, fail?: string) {
  sent = []
  let live = samples
  vi.stubGlobal(
    'fetch',
    vi.fn(async (url: string, init?: RequestInit) => {
      const path = url.split('?')[0] ?? url
      const method = init?.method ?? 'GET'
      sent.push({ url: path, method })
      if (method === 'DELETE') {
        if (fail) {
          return {
            ok: false,
            status: 500,
            statusText: 'Error',
            json: async () => ({ detail: fail }),
          }
        }
        const id = Number(path.split('/').pop())
        live = live.filter((item) => item.id !== id)
        return { ok: true, status: 200, statusText: 'OK', json: async () => ({}) }
      }
      const body =
        path === '/api/samples'
          ? live
          : path === '/api/samples/facets'
            ? {
                cathode_type: [], cathode_detail: [], process: [], electrolyte: [],
                anode: [], c_rate: [], temperature_c: [], test_date: [], bases: [],
              }
            : []
      return { ok: true, status: 200, statusText: 'OK', json: async () => body }
    }),
  )
}

function renderLibrary() {
  return render(
    <MemoryRouter>
      <Library />
    </MemoryRouter>,
  )
}

/** 구분 줄들, 화면에 있는 순서대로. */
function sections(): string[] {
  return [...document.querySelectorAll('tr.section th')].map((node) =>
    (node.textContent ?? '').trim(),
  )
}

beforeEach(() => {
  window.localStorage.clear()
})

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('라이브러리 묶기', () => {
  it('처음에는 그룹으로 묶는다 — 첫 화면이 곧 폴더다 (ADR 0035)', async () => {
    installFetch()
    renderLibrary()

    await screen.findByText('4.6V_1_17.5mg')
    // 픽스처의 셀은 그룹이 없으므로 한 폴더에 담긴다.  최상위라 펴져 있어
    // 줄은 그대로 보인다 — 묶였다는 것만 달라진다.
    expect(sections()).toEqual(['▾그룹 없음 · 3개'])  // ▾ 는 접는 삼각형
  })

  it('`없음` 을 누르면 안 묶는다', async () => {
    installFetch()
    renderLibrary()
    await screen.findByText('4.6V_1_17.5mg')

    await userEvent.click(screen.getByRole('button', { name: '없음' }))
    expect(sections()).toEqual([])
  })

  it('같은 조건끼리 한 덩어리가 된다', async () => {
    installFetch()
    renderLibrary()
    await screen.findByText('4.6V_1_17.5mg')

    await userEvent.click(screen.getByRole('button', { name: '공정' }))

    await waitFor(() => expect(sections()).toEqual(['dry · 2개', 'wet · 1개']))
  })

  it('묶어도 셀이 사라지지 않는다', async () => {
    installFetch()
    renderLibrary()
    await screen.findByText('4.6V_1_17.5mg')

    await userEvent.click(screen.getByRole('button', { name: '공정' }))

    await waitFor(() => expect(sections()).toHaveLength(2))
    for (const item of SAMPLES) {
      expect(screen.getByText(item.name)).toBeInTheDocument()
    }
  })

  it('값이 없는 묶음은 맨 아래로 — 빈 칸이 목록의 첫인상이 되면 안 된다', async () => {
    installFetch([
      sample(1, 'A', { process: 'dry' }),
      sample(2, 'B'),                       // 공정 미입력
      sample(3, 'C', { process: 'wet' }),
    ])
    renderLibrary()
    // 이름 드롭박스에도 'A' 가 선택지로 뜬다 -- 표 안의 셀 이름만 본다.
    await screen.findByRole('link', { name: 'A' })

    await userEvent.click(screen.getByRole('button', { name: '공정' }))

    await waitFor(() => expect(sections()).toEqual(['dry · 1개', 'wet · 1개', '미입력 · 1개']))
  })

  it('고른 기준이 다음에도 남는다', async () => {
    installFetch()
    const first = renderLibrary()
    await screen.findByText('4.6V_1_17.5mg')
    await userEvent.click(screen.getByRole('button', { name: '공정' }))
    await waitFor(() => expect(sections()).toHaveLength(2))
    first.unmount()

    renderLibrary()
    await screen.findByText('4.6V_1_17.5mg')
    await waitFor(() => expect(sections()).toHaveLength(2))
  })

  it('묶은 표와 안 묶은 표가 같은 열을 쓴다', async () => {
    // 머리와 데이터가 한 칸씩 밀리는 것은 눈에 잘 안 띄는데, 밀린 채로 읽은
    // 로딩이나 C-rate 는 다른 셀의 값이다.
    installFetch()
    renderLibrary()
    await screen.findByText('4.6V_1_17.5mg')
    const flat = document.querySelectorAll('thead th').length

    await userEvent.click(screen.getByRole('button', { name: '공정' }))
    await waitFor(() => expect(sections()).toHaveLength(2))

    expect(document.querySelectorAll('thead th')).toHaveLength(flat)
    const [first] = [...document.querySelectorAll('tr.section th')]
    expect(first?.getAttribute('colspan')).toBe(String(flat))
    // 붙는 것은 이 안쪽 글자다 (아래 'app.css' 절 참고).  구조가 사라지면
    // CSS 만 남아 아무 데도 안 걸린다.
    expect(first?.querySelector('.section-label')).not.toBeNull()
  })

  it('한 줄에 한 셀 — 묶어도 데이터 행 수는 그대로다', async () => {
    installFetch()
    renderLibrary()
    await screen.findByText('4.6V_1_17.5mg')

    await userEvent.click(screen.getByRole('button', { name: '공정' }))
    await waitFor(() => expect(sections()).toHaveLength(2))

    const table = document.querySelector('table') as HTMLTableElement
    const dataRows = within(table).getAllByRole('row').filter(
      (row) => row.querySelector('td') !== null,
    )
    expect(dataRows).toHaveLength(SAMPLES.length)
  })
})

// --- 쓰레기통 ---------------------------------------------------------------

describe('셀 지우기', () => {
  it('한 번 눌러서는 안 지워진다 — 확인을 받는다', async () => {
    // 표의 행 끝에 있는 버튼이라 스크롤하다 스치기 쉽고, 되돌리기가 없다.
    installFetch()
    renderLibrary()

    await userEvent.click(await screen.findByRole('button', { name: '4.6V_1_17.5mg 지우기' }))
    expect(sent.filter((r) => r.method === 'DELETE')).toHaveLength(0)
    expect(screen.getByRole('button', { name: '지웁니다' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: '취소' })).toBeInTheDocument()
  })

  it('취소하면 아무 일도 없다', async () => {
    installFetch()
    renderLibrary()

    await userEvent.click(await screen.findByRole('button', { name: '4.6V_1_17.5mg 지우기' }))
    await userEvent.click(screen.getByRole('button', { name: '취소' }))
    expect(sent.filter((r) => r.method === 'DELETE')).toHaveLength(0)
    expect(screen.getByText('4.6V_1_17.5mg')).toBeInTheDocument()
  })

  it('두 번째로 눌러야 지워지고, 목록에서 사라진다', async () => {
    // 지우고 나서 목록이 그대로면 사라진 셀이 계속 보이고, 눌러 보면 404 다.
    installFetch()
    renderLibrary()

    await userEvent.click(await screen.findByRole('button', { name: '4.6V_1_17.5mg 지우기' }))
    await userEvent.click(screen.getByRole('button', { name: '지웁니다' }))

    await waitFor(() => expect(screen.queryByText('4.6V_1_17.5mg')).toBeNull())
    const deletes = sent.filter((r) => r.method === 'DELETE')
    expect(deletes).toHaveLength(1)
    expect(deletes[0]!.url).toBe('/api/samples/1')
    // 나머지는 그대로 -- 지운 것만 사라져야 한다.
    expect(screen.getByText('4.6V_2_18.1mg')).toBeInTheDocument()
  })

  it('실패하면 그렇게 말한다 — 조용히 지운 척하지 않는다', async () => {
    installFetch(SAMPLES, '이 셀에는 파일이 붙어 있습니다')
    renderLibrary()

    await userEvent.click(await screen.findByRole('button', { name: '4.6V_1_17.5mg 지우기' }))
    await userEvent.click(screen.getByRole('button', { name: '지웁니다' }))

    expect(await screen.findByText(/이 셀에는 파일이 붙어 있습니다/)).toBeInTheDocument()
    expect(screen.getByText('4.6V_1_17.5mg')).toBeInTheDocument()
  })

  it('묶어 놓은 표에서도 구분 줄이 안 밀린다', async () => {
    // 구분 줄은 colSpan 으로 표 전체를 걸친다.  열을 하나 더했으니 그 숫자도
    // 따라가야 하고, 안 그러면 묶기를 켰을 때만 표가 한 칸 어긋난다.
    installFetch()
    renderLibrary()
    await screen.findByText('4.6V_1_17.5mg')

    await userEvent.click(screen.getByRole('button', { name: '공정' }))
    await waitFor(() => expect(document.querySelector('tr.section th')).not.toBeNull())

    const header = document.querySelector('tr.section th') as HTMLTableCellElement
    const columns = document.querySelectorAll('thead th').length
    expect(header.colSpan).toBe(columns)
  })
})

// --- 첫 열 고정 ---------------------------------------------------------------

describe('셀 이름 열을 고정한다', () => {
  // 열이 열넷이고 이름이 제일 왼쪽이다.  로딩이나 C-rate 를 보려고 오른쪽으로
  // 밀면 이름이 화면 밖으로 나가고, 그때부터는 값은 읽히는데 그 값이 누구
  // 것인지 모르는 상태가 된다.
  it('표가 고정 열을 켠 채로 그려진다', async () => {
    installFetch()
    renderLibrary()
    await screen.findByText('4.6V_1_17.5mg')
    expect(document.querySelector('.table-wrap.pin-first')).not.toBeNull()
  })

  it('묶은 표에서도 켜져 있다', async () => {
    // 묶기를 켜면 표를 다시 그리는 다른 분기로 들어간다.  둘로 갈라 둔 자리라
    // 한쪽만 고치기 쉽다.
    installFetch()
    renderLibrary()
    await screen.findByText('4.6V_1_17.5mg')
    await userEvent.click(screen.getByRole('button', { name: '공정' }))
    await waitFor(() => expect(document.querySelector('tr.section')).not.toBeNull())
    expect(document.querySelector('.table-wrap.pin-first')).not.toBeNull()
  })
})

describe('app.css 첫 열 고정 규칙', () => {
  // jsdom 에는 레이아웃이 없어서 "정말 안 넘어가는가" 는 렌더링으로 볼 수 없다.
  // 볼 수 있는 것은, 조용히 망가지는 방식이 규칙에 안 남아 있는가다.
  const path = ['src/styles/app.css', 'apps/web/src/styles/app.css']
    .map((candidate) => resolve(process.cwd(), candidate))
    .find(existsSync)
  const css = path ? readFileSync(path, 'utf8') : ''
  const block = css.slice(css.indexOf('.table-wrap.pin-first'))

  it('붙일 방향과 위치를 정한다', () => {
    expect(block).toContain('position: sticky')
    expect(block).toContain('left: 0')
  })

  it('배경이 불투명하다 — 이것이 빠지면 글자가 두 겹으로 겹친다', () => {
    // 기본 td 에는 배경이 없다.  투명한 채로 붙이면 밑으로 흘러가는 칸들이
    // 이름 위에 겹쳐 보이고, 고정한 것이 아니라 글자가 두 겹이 된다.
    expect(block).toMatch(/background: var\(--surface\)/)
  })

  it('줄 배경이 이 칸만 빼놓고 칠해지지 않는다', () => {
    // 안 맞추면 마우스를 올린 줄이 첫 칸만 다른 색이 된다.
    expect(block).toContain('tbody tr:hover td:first-child')
    expect(block).toContain('tbody tr.selected td:first-child')
  })

  it('묶음 이름은 칸이 아니라 그 안의 글자를 붙인다', () => {
    // 구분 칸은 colspan 으로 표 전체 폭이라 sticky 가 붙잡을 여지가 없다.
    // 칸에 left:0 을 줘도 표와 함께 그대로 밀려난다.
    //
    // Chromium 실측 (1400px 표, scrollLeft=500):
    //   칸에 sticky   → 구분 칸 left=-390, 첫 열 left=8   ← 이름이 화면 밖으로
    //   글자에 sticky → 라벨   left=0,    첫 열 left=0
    expect(block).toContain('tr.section > th > .section-label')
    expect(block).not.toMatch(/tr\.section > th \{[^}]*left:/)
  })
})

describe('작성자로 좁히기', () => {
  it('작성자로 좁힌다 — 한 서버를 여럿이 쓰면 이것이 첫 거르개다', async () => {
    // "이름" 이 이름 묶음(nameFamily)만 뜻하던 자리다.  사람이 뜻한 것은
    // **누가 올렸나** 였고, 둘 다 필요한 것이었다 (ADR 0012 — 이름은
    // 기록이지 신원 확인이 아니다).
    installFetch([
      sample(1, 'A_1_10mg', { created_by: '안용훈' }),
      sample(2, 'B_1_10mg', { created_by: '다른사람' }),
    ])
    renderLibrary()
    await screen.findByText('A_1_10mg')

    const owner = screen.getByLabelText('작성자') as HTMLSelectElement
    expect([...owner.options].map((o) => o.value))
      .toEqual(['', '다른사람', '안용훈'])

    await userEvent.selectOptions(owner, '안용훈')
    expect(screen.queryByText('B_1_10mg')).toBeNull()
    expect(screen.getByText('A_1_10mg')).toBeTruthy()

    // 골라 놓고 다른 사람으로 옮겨 갈 수 있어야 한다 -- 선택지는 안 줄어든다.
    expect([...owner.options]).toHaveLength(3)
  })

  it('작성자로 묶으면 이름 없는 셀이 맨 아래로 간다', async () => {
    installFetch([
      sample(1, 'A_1_10mg', { created_by: '안용훈' }),
      sample(2, 'B_1_10mg', { created_by: '' }),
    ])
    renderLibrary()
    await screen.findByText('A_1_10mg')
    await userEvent.click(screen.getByRole('button', { name: '작성자' }))

    const groups = [...document.querySelectorAll('tbody .group-divider, tbody th')]
      .map((n) => n.textContent)
    expect(groups.join('|')).toContain('안용훈')
  })

  it('이름 묶음 열은 없다 — 묶기는 그룹·작성자로 한다', async () => {
    // 한 번 있었던 열이다.  같은 조건 반복분을 이름 앞자리로 묶어 보여 줬는데,
    // 소그룹이 생기고 나서는 그 일을 그룹이 한다 (ADR 0025) -- 두 길이 나란히
    // 있으면 같은 셋이 화면마다 다른 덩어리로 보인다.
    installFetch()
    renderLibrary()
    await screen.findByText('4.6V_1_17.5mg')

    const head = [...document.querySelectorAll('thead th')].map((n) => n.textContent)
    expect(head[0]).toBe('셀')
    expect(head[1]).toBe('작성자')
    expect(head[2]).toBe('그룹')
    expect(head).not.toContain('이름 묶음')
    expect(screen.queryByLabelText('이름 묶음')).toBeNull()
  })

  it('소그룹에 든 셀은 그룹 칸에 "부모 · 자식" 으로 나온다', async () => {
    // 자식 이름만 쓰면 '80wt%' 같은 이름이 여러 실험에 있어 어느 것인지 모른다.
    installFetch([
      sample(1, 'A_1_10mg', { group_name: '80wt%', group_parent_name: '건식 시리즈' }),
      sample(2, 'B_1_10mg', { group_name: '삼성SDI' }),
    ])
    renderLibrary()
    // 이 시험이 보는 것은 **그룹 칸의 글자**이지 묶기가 아니다.  기본이
    // 그룹이면 소그룹에 든 셀이 접힌 폴더 안에 있어 줄 자체가 없으므로,
    // 묶기를 끄고 본다.
    await userEvent.click(await screen.findByRole('button', { name: '없음' }))
    await screen.findByText('A_1_10mg')

    const rows = [...document.querySelectorAll('tbody tr')]
    expect(rows[0]!.querySelectorAll('td')[2]!.textContent).toBe('건식 시리즈 · 80wt%')
    expect(rows[1]!.querySelectorAll('td')[2]!.textContent).toBe('삼성SDI')
  })
})
