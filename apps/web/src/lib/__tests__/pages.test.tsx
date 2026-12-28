/** Page-level regressions for the ways a screen can mislead.
 *
 * Every case here is one where the screen used to state something the data did
 * not support: a mixed-unit axis presented as normalised, a raw mAh row under a
 * mAh/g header, a failed fetch shown as "all attached", a stale cycle table
 * after a file was deleted, a half-typed reference cycle committed to the DB.
 */

import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

// uPlot reads matchMedia at import time to pick a pixel ratio, and jsdom has
// none; hoisted so it exists before the pages (and uPlot) are imported.
vi.hoisted(() => {
  const media = (query: string) => ({
    matches: false,
    media: query,
    onchange: null,
    addListener() {},
    removeListener() {},
    addEventListener() {},
    removeEventListener() {},
    dispatchEvent: () => false,
  })
  globalThis.matchMedia = globalThis.matchMedia ?? (media as never)
})

import { Compare } from '../../pages/Compare'
import { Dashboard } from '../../pages/Dashboard'
import { SampleDetail } from '../../pages/SampleDetail'
import { cellNameFor, Upload } from '../../pages/Upload'
import type { Cycle, DashboardRow, ResolvedCell, Run, Sample } from '../types'

// -- fetch double ----------------------------------------------------------

class Fail {
  constructor(
    readonly status: number,
    readonly detail: string,
  ) {}
}

type Handler = (url: string, init?: RequestInit) => unknown

function installFetch(handler: Handler) {
  const spy = vi.fn(async (url: string, init?: RequestInit) => {
    const result = handler(url, init)
    if (result instanceof Fail) {
      return {
        ok: false,
        status: result.status,
        statusText: 'Error',
        json: async () => ({ detail: result.detail }),
      }
    }
    return { ok: true, status: 200, statusText: 'OK', json: async () => result ?? {} }
  })
  vi.stubGlobal('fetch', spy)
  return spy
}

function path(url: string): string {
  return url.split('?')[0] ?? url
}

// -- fixtures --------------------------------------------------------------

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

function sample(overrides: Partial<Sample> = {}): Sample {
  return {
    id: 1,
    name: 'No_1_dry',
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

function cycle(number: number): Cycle {
  return {
    cycle: number,
    cycle_index: number - 1,
    run_id: 1,
    charge_capacity: 5.4,
    discharge_capacity: 5.25,
    charge_capacity_mah: 5.4,
    discharge_capacity_mah: 5.25,
    coulombic_efficiency: 97.2,
    energy_efficiency: 91.1,
    charge_energy_mwh: 20,
    discharge_energy_mwh: 18,
    mean_charge_voltage: 3.9,
    mean_discharge_voltage: 3.6,
    voltage_hysteresis: 0.3,
    voltage_max: 4.3,
    voltage_min: 2.5,
    retention_pct: 100,
    c_rate: 0.2,
    temperature_mean: 25,
    duration_h: 10,
    n_points: 500,
    complete: true,
  }
}

function run(overrides: Partial<Run> = {}): Run {
  return {
    id: 11,
    sample_id: 1,
    sample_name: 'No_1_dry',
    original_name: 'No_1_dry_011.wrd',
    sha256: 'abc',
    size_bytes: 1024,
    uploaded_at: '2026-08-01T00:00:00',
    device_model: 'WBCS3000',
    serial_no: 'SN1',
    channel: 3,
    app_version: '1',
    firmware_version: '1',
    start_time: '2026-07-01T00:00:00',
    end_time: '2026-07-05T00:00:00',
    row_count: 1000,
    cycle_count: 5,
    complete_cycle_count: 5,
    unit_coulomb: false,
    data_format: 0,
    instrument_path: '',
    schedule_path: '',
    cycle_offset: 0,
    cycle_offset_source: 'auto',
    parse_error: '',
    schedule: {},
    ...overrides,
  }
}

function dashboardRow(overrides: Partial<DashboardRow> = {}): DashboardRow {
  return {
    sample_id: 1,
    sample_name: 'A',
    uploaded_at: null,
    group_id: null,
    cathode_type: '',
    c_rate: null,
    temperature_c: null,
    test_date: null,
    state: 'finished',
    state_confidence: 'high',
    in_progress_cycle: null,
    cycles_complete: 30,
    reported_cycle: 30,
    discharge_capacity: 207.7,
    discharge_capacity_mah: 5.25,
    retention_pct: 95,
    reference_cycle: 3,
    reference_available: true,
    initial_coulombic_efficiency: 88,
    knee_cycle: null,
    knee_method: null,
    basis: 'mAh/g',
    loading_mg_cm2: null,
    composition_label: '',
    trend: [100, 98],
    trend_first_cycle: 3,
    trend_last_cycle: 30,
    knee_trend_index: null,
    ...overrides,
  }
}

const META = {
  bases: [],
  states: [],
  knee_methods: [],
  default_plot_points: 2000,
  component_roles: [],
}

function renderSampleDetail() {
  return render(
    <MemoryRouter initialEntries={['/samples/1']}>
      <Routes>
        <Route path="/samples/:id" element={<SampleDetail />} />
      </Routes>
    </MemoryRouter>,
  )
}

beforeEach(() => {
  window.localStorage.clear()
  window.localStorage.setItem('workbench.basis', JSON.stringify('mAh/g'))
})

afterEach(() => {
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

// -- dashboard -------------------------------------------------------------

describe('Dashboard capacity column', () => {
  it('marks a row the server could not normalise, so raw mAh is not read as mAh/g', async () => {
    installFetch((url) => {
      if (path(url) === '/api/groups') return []
      if (path(url) === '/api/dashboard') {
        return {
          basis: 'mAh/g',
          basis_label: 'mAh g⁻¹',
          rows: [
            dashboardRow({ sample_id: 1, sample_name: 'A', basis: 'mAh/g', discharge_capacity: 207.7 }),
            dashboardRow({ sample_id: 2, sample_name: 'B', basis: 'mAh', discharge_capacity: 5.2515 }),
          ],
        }
      }
      return []
    })

    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    )

    const massless = (await screen.findByRole('link', { name: 'B' })).closest('tr')
    expect(massless).not.toBeNull()
    expect(within(massless!).getByTitle('질량·면적이 없어 원값으로 표시합니다')).toHaveTextContent(
      'mAh',
    )

    const normalised = screen.getByRole('link', { name: 'A' }).closest('tr')
    expect(
      within(normalised!).queryByTitle('질량·면적이 없어 원값으로 표시합니다'),
    ).toBeNull()
  })
})

describe('Dashboard 조건 칸', () => {
  it('날짜 · C-rate · 온도 차례다 — 밀어서 보이는 마지막 조각이 날짜면 안 된다',
     async () => {
    installFetch((url) => {
      if (path(url) === '/api/groups') return []
      if (path(url) === '/api/dashboard') {
        return {
          basis: 'mAh/g', basis_label: 'mAh g⁻¹',
          rows: [dashboardRow({
            sample_id: 1, sample_name: 'A',
            test_date: '2026-08-09', c_rate: 0.2, temperature_c: 60,
            cathode_type: 'NCM811',
          })],
        }
      }
      return []
    })
    render(<MemoryRouter><Dashboard /></MemoryRouter>)
    // 이 칸은 표의 맨 끝이라 가로로 밀어야 보인다.  줄마다 가장 다른 값이
    // 날짜이므로 그것이 먼저다.  양극재는 조건이 아니라 화학이라 맨 뒤.
    expect(await screen.findByText('2026-08-09 · 0.2C · 60°C · NCM811'))
      .toBeInTheDocument()
  })
})

describe('Dashboard 유지율 그림', () => {
  function installRows(rows: unknown[]) {
    // 곡선 수 선택은 이 브라우저에 남는다 (useStickyState).  안 지우면 앞
    // 시험에서 누른 '전부' 가 다음 시험의 기본이 된다.
    window.localStorage.clear()
    installFetch((url) => {
      if (path(url) === '/api/groups') return []
      if (path(url) === '/api/dashboard') {
        return { basis: 'mAh/g', basis_label: 'mAh g⁻¹', rows }
      }
      return []
    })
    render(<MemoryRouter><Dashboard /></MemoryRouter>)
  }

  it('셀이 하나뿐이어도 그린다 — 그룹을 좁혀 하나만 남기는 것이 가장 흔하다',
     async () => {
    installRows([dashboardRow({ sample_id: 1, sample_name: 'A' })])
    // 제목도 하나에 맞춘다 -- 곡선 하나를 "겹쳐보기" 라 부르면 뭔가 빠진 것처럼
    // 읽힌다.
    expect(await screen.findByText('용량 유지율')).toBeInTheDocument()
    expect(screen.queryByText('용량 유지율 겹쳐보기')).toBeNull()
  })

  it('둘 이상이면 겹쳐보기다', async () => {
    installRows([
      dashboardRow({ sample_id: 1, sample_name: 'A' }),
      dashboardRow({ sample_id: 2, sample_name: 'B' }),
    ])
    expect(await screen.findByText('용량 유지율 겹쳐보기')).toBeInTheDocument()
  })

  it('그릴 것이 없으면 안 그린다 — 빈 그래프는 고장처럼 보인다', async () => {
    // 추세가 한 점뿐이면 곡선이 아니다.
    installRows([dashboardRow({ sample_id: 1, sample_name: 'A', trend: [100] })])
    await screen.findByRole('link', { name: 'A' })
    expect(screen.queryByText(/용량 유지율/)).toBeNull()
  })

  //: 범례 조각만 센다.  표 안에도 셀 이름이 붙은 단추가 있어 (지우기), 역할과
  //: 이름으로 고르면 한 셀이 둘로 세어진다.
  const chips = () => [...document.querySelectorAll<HTMLElement>('.legend-chip')]

  const many = (count: number) =>
    Array.from({ length: count }, (_, i) =>
      dashboardRow({ sample_id: i + 1, sample_name: `cell-${i + 1}` }))

  it('열 개를 넘으면 최근 열 개만 그린다 — 쉰 개를 겹치면 아무것도 안 보인다',
     async () => {
    installRows(many(51))
    expect(await screen.findByRole('button', { name: '최근 10개' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: '전부 51개' })).toBeInTheDocument()
    // 범례 조각은 **그린 것만** 이어야 한다 -- 안 그린 곡선의 이름이 범례에
    // 남으면 그 이름을 눌러도 아무 일이 안 난다.
    expect(chips()).toHaveLength(10)
    // 차례는 표와 같다: 서버가 준 순서의 위 열 줄.
    const names = chips().map((chip) => chip.textContent)
    expect(names.some((name) => name?.startsWith('cell-10'))).toBe(true)
    expect(names.some((name) => name?.startsWith('cell-11'))).toBe(false)
  })

  it('잘랐다고 그림 아래에 적는다 — 캡처만 보는 사람이 속으면 안 된다', async () => {
    installRows(many(51))
    // 문장이 조각으로 나뉘어 있으므로 (`<strong>`) 담고 있는 요소로 찾는다.
    const note = await screen.findByText((_, node) =>
      node?.className === 'tiny faint'
      && (node.textContent ?? '').includes('51개 중')
      && (node.textContent ?? '').includes('최근 10개'))
    expect(note).toBeInTheDocument()
  })

  it("'전부' 를 누르면 다 그린다", async () => {
    installRows(many(51))
    await userEvent.click(await screen.findByRole('button', { name: '전부 51개' }))
    expect(chips()).toHaveLength(51)
    // 다 그렸으면 잘랐다는 말이 남아 있으면 안 된다 -- 그것이 곧 거짓말이다.
    expect(screen.queryByText(/51개 중/)).toBeNull()
  })

  it('열 개 이하면 단추가 아예 없다 — 누를 것이 하나뿐인 단추는 자리만 찬다',
     async () => {
    installRows(many(4))
    await screen.findByText('용량 유지율 겹쳐보기')
    expect(screen.queryByRole('button', { name: /^최근 /})).toBeNull()
    expect(screen.queryByRole('button', { name: /^전부 /})).toBeNull()
    expect(chips()).toHaveLength(4)
  })
})

// -- compare ---------------------------------------------------------------

describe('비교 · dQ/dV 와 dV/dQ', () => {
  function compareHandler(extra: (url: string) => unknown) {
    return (url: string) => {
      const supplied = extra(url)
      if (supplied !== undefined) return supplied
      if (path(url) === '/api/groups') return []
      if (path(url) === '/api/samples') {
        return [sample({ id: 1, name: 'A' }), sample({ id: 2, name: 'B' })]
      }
      return []
    }
  }

  function curve(name: string, kind: 'dqdv' | 'dvdq') {
    const shared = {
      cycle: 3, branch: 'discharge' as const, basis: 'mAh' as const, points: 3,
      run_id: 11, label: `${name} · cycle 3 discharge`,
      smoothing: 5, smoother: 'moving' as const, poly_order: 2,
      points_dropped: 0, reason: '',
    }
    return kind === 'dqdv'
      ? { ...shared, voltage: [3.0, 3.005, 3.01], dqdv: [-1, -2, -1], voltage_step: 0.005 }
      : { ...shared, capacity: [0, 0.01, 0.02], dvdq: [-0.5, -0.9, -0.4], capacity_step: 0.01 }
  }

  function body(kind: 'dqdv' | 'dvdq', names = ['A', 'B']) {
    return {
      basis: 'mAh', basis_label: 'mAh', requested_basis: 'mAh',
      resolved_cell: CELL, smoothing: 5, smoother: 'moving', poly_order: 2,
      ...(kind === 'dqdv' ? { voltage_step: 0.005 } : { capacity_step: null }),
      series: names.map((name) => curve(name, kind)),
    }
  }

  function renderCompare() {
    render(
      <MemoryRouter>
        <Compare />
      </MemoryRouter>,
    )
  }

  it('두 곡선을 겹칠 수 있다', async () => {
    installFetch(compareHandler((url) =>
      path(url) === '/api/compare/dvdq' ? body('dvdq') : undefined))
    renderCompare()

    await userEvent.click(await screen.findByRole('button', { name: 'dV/dQ' }))
    expect(await screen.findByText(/3번 사이클 · dV\/dQ/)).toBeInTheDocument()
    // 이 분석을 왜 쓰는지가 화면에 있어야 한다.
    expect(screen.getByText(/봉우리 사이의 가로 거리가/)).toBeInTheDocument()
  })

  it('모드마다 다른 것을 복사한다 — 축이 다르면 두 열의 뜻도 다르다', async () => {
    installFetch(compareHandler((url) =>
      path(url) === '/api/compare/dvdq' ? body('dvdq') : undefined))
    renderCompare()

    // 첫 화면(사이클 추세)에서는 복사 단추가 그것을 낸다.  모드 단추와 이름이
    // 같으므로 **복사 줄 안에서** 찾는다 — 둘을 뭉뚱그리면 무엇이 바뀐 건지
    // 시험이 말해 주지 못한다.
    const bar = () => document.querySelector('.copy-bar')!
    await waitFor(() =>
      expect(within(bar() as HTMLElement).getByRole('button', { name: /사이클 추세/ }))
        .toBeInTheDocument())

    await userEvent.click(screen.getByRole('button', { name: 'dV/dQ' }))
    await waitFor(() =>
      expect(within(bar() as HTMLElement).getByRole('button', { name: /dV\/dQ/ }))
        .toBeInTheDocument())
    expect(within(bar() as HTMLElement).queryByRole('button', { name: /사이클 추세/ }))
      .toBeNull()
  })

  it('사이클을 여러 개 적으면 그대로 물어본다 — 3,4', async () => {
    const asked: string[] = []
    installFetch(compareHandler((url) => {
      if (path(url) === '/api/compare/profiles') {
        asked.push(url.toString())
        return { basis: 'mAh', basis_label: 'mAh', requested_basis: 'mAh',
                 resolved_cell: CELL, series: [] }
      }
      return undefined
    }))
    renderCompare()

    await userEvent.click(await screen.findByRole('button', { name: '충방전 프로파일' }))
    const box = await screen.findByLabelText('사이클 번호')
    await userEvent.clear(box)
    await userEvent.type(box, '3,4')
    await userEvent.tab()

    const specs = asked.map((url) =>
      new URL(url, 'http://x').searchParams.get('cycles'))
    // 타이핑 중간의 "3," 로는 요청이 나가지 않는다 — 칸을 떠날 때 한 번이다.
    await waitFor(() => expect(specs).toContain('3,4'))
    expect([...new Set(specs)]).toEqual(['3', '3,4'])
    expect(await screen.findByText(/3,4번 사이클 · 충방전 프로파일/)).toBeInTheDocument()
  })

  it('전체 버튼은 all 을 보내고 제목이 그렇게 바뀐다', async () => {
    const asked: string[] = []
    installFetch(compareHandler((url) => {
      if (path(url) === '/api/compare/profiles') {
        asked.push(url.toString())
        return { basis: 'mAh', basis_label: 'mAh', requested_basis: 'mAh',
                 resolved_cell: CELL, series: [] }
      }
      return undefined
    }))
    renderCompare()

    await userEvent.click(await screen.findByRole('button', { name: '충방전 프로파일' }))
    await userEvent.click(await screen.findByRole('button', { name: '전체' }))
    await waitFor(() => expect(asked.some((url) => url.includes('cycles=all'))).toBe(true))
    // 몇 번인지는 고른 셀마다 달라 화면이 알 수 없다 — 서버가 정한다.
    expect(await screen.findByText(/전체 사이클 · 충방전 프로파일/)).toBeInTheDocument()
  })

  it('선택한 모든 셀에 같은 평활을 건다 — 봉우리 높이는 그래야 비교된다', async () => {
    const asked: string[] = []
    installFetch(compareHandler((url) => {
      if (path(url) === '/api/compare/dqdv') {
        asked.push(url.toString())
        return body('dqdv')
      }
      return undefined
    }))
    renderCompare()

    await userEvent.click(await screen.findByRole('button', { name: 'dQ/dV' }))
    await waitFor(() => expect(asked.length).toBeGreaterThan(0))
    // 셀마다 따로 부르지 않는다 — 한 번에 보내고 서버가 같은 격자를 쓴다.
    expect(asked[asked.length - 1]).toContain('sample_ids=1%2C2')
    expect(screen.getByText(/같은 격자·같은 창으로 만듭니다/)).toBeInTheDocument()
  })

  it('차수 1 을 고르면 이동평균과 같다고 말한다', async () => {
    installFetch(compareHandler((url) =>
      path(url) === '/api/compare/dqdv' ? body('dqdv') : undefined))
    renderCompare()

    await userEvent.click(await screen.findByRole('button', { name: 'dQ/dV' }))
    await userEvent.click(await screen.findByRole('button', { name: 'Savitzky-Golay' }))
    const order = await screen.findByLabelText('다항식 차수')
    await userEvent.clear(order)
    await userEvent.type(order, '1')
    expect(await screen.findByText(/차수 1 은 이동평균과 같은 값입니다/)).toBeInTheDocument()
  })

  it('그 사이클을 못 낸 셀이 몇 개인지 말한다', async () => {
    // 비교 화면은 빈 곡선을 싣지 않는다.  아무 말도 없으면 사람은 자기가 셀을
    // 잘못 골랐다고 생각한다.
    installFetch(compareHandler((url) =>
      path(url) === '/api/compare/dvdq' ? body('dvdq', ['A']) : undefined))
    renderCompare()

    await userEvent.click(await screen.findByRole('button', { name: 'dV/dQ' }))
    expect(await screen.findByText(/1개는 3번 사이클을 완료하지 않았거나/)).toBeInTheDocument()
  })

  it('세로축을 잠글 수 있다', async () => {
    installFetch(compareHandler((url) =>
      path(url) === '/api/compare/dqdv' ? body('dqdv') : undefined))
    renderCompare()

    await userEvent.click(await screen.findByRole('button', { name: 'dQ/dV' }))
    const lock = await screen.findByRole('button', { name: /세로축/ })
    await userEvent.click(lock)
    expect(lock).toHaveAttribute('aria-pressed', 'true')
  })
})

describe('Compare mixed bases', () => {
  it('names the cells that fell back to raw mAh instead of claiming one basis', async () => {
    installFetch((url) => {
      if (path(url) === '/api/groups') return []
      if (path(url) === '/api/samples') {
        return [
          { ...sample({ id: 1, name: 'A' }) },
          { ...sample({ id: 2, name: 'B' }) },
        ]
      }
      if (path(url) === '/api/compare/cycles') {
        return {
          metric: 'discharge_capacity',
          metric_label: 'Discharge capacity',
          basis: 'mAh/g',
          requested_basis: 'mAh/g',
          mixed_basis: true,
          y_label: 'mAh g⁻¹',
          series: [
            {
              sample_id: 1, sample_name: 'A', group_id: null, cathode_type: '',
              c_rate: null, temperature_c: null, basis: 'mAh/g',
              points: [{ cycle: 3, value: 207.7 }],
            },
            {
              sample_id: 2, sample_name: 'B', group_id: null, cathode_type: '',
              c_rate: null, temperature_c: null, basis: 'mAh',
              basis_fallback_reason: 'active mass not set',
              points: [{ cycle: 3, value: 5.2515 }],
            },
          ],
        }
      }
      return []
    })

    render(
      <MemoryRouter>
        <Compare />
      </MemoryRouter>,
    )

    expect(
      await screen.findByText(/원값으로 그린 셀이 있습니다 — B \(mAh\)/),
    ).toBeInTheDocument()
    // and the page no longer promises that every cell is on the same basis
    expect(screen.queryByText(/같은 기준으로 정규화되어 비교됩니다/)).toBeNull()
  })

  it('stays quiet when every series came back on the requested basis', async () => {
    installFetch((url) => {
      if (path(url) === '/api/groups') return []
      if (path(url) === '/api/samples') return [sample({ id: 1, name: 'A' })]
      if (path(url) === '/api/compare/cycles') {
        return {
          metric: 'discharge_capacity',
          metric_label: 'Discharge capacity',
          basis: 'mAh/g',
          y_label: 'mAh g⁻¹',
          series: [
            {
              sample_id: 1, sample_name: 'A', group_id: null, cathode_type: '',
              c_rate: null, temperature_c: null, basis: 'mAh/g',
              points: [{ cycle: 3, value: 207.7 }],
            },
          ],
        }
      }
      return []
    })

    render(
      <MemoryRouter>
        <Compare />
      </MemoryRouter>,
    )

    expect(await screen.findByText(/같은 기준으로 정규화되어 비교됩니다/)).toBeInTheDocument()
    expect(screen.queryByText(/원값으로 그린 셀이 있습니다/)).toBeNull()
  })

  it('says so when "모두 선택" could not take every cell', async () => {
    const many = Array.from({ length: 35 }, (_, i) =>
      sample({ id: i + 1, name: `cell-${i + 1}` }),
    )
    installFetch((url) => {
      if (path(url) === '/api/groups') return []
      if (path(url) === '/api/samples') return many
      if (path(url) === '/api/compare/cycles') {
        return { metric: 'discharge_capacity', metric_label: '', basis: 'mAh/g', y_label: '', series: [] }
      }
      return []
    })

    render(
      <MemoryRouter>
        <Compare />
      </MemoryRouter>,
    )

    await userEvent.click(await screen.findByRole('button', { name: '모두 선택' }))
    expect(await screen.findByText(/앞 30개만 선택했습니다/)).toBeInTheDocument()
    expect(screen.getByText('셀 선택 · 30개')).toBeInTheDocument()
  })
})

// -- upload ----------------------------------------------------------------

describe('Upload orphan card', () => {
  it('shows the fetch failure instead of asserting that everything is attached', async () => {
    installFetch((url) => {
      if (path(url) === '/api/samples') return []
      if (path(url) === '/api/runs') return new Fail(500, 'database is locked')
      return []
    })

    render(
      <MemoryRouter>
        <Upload />
      </MemoryRouter>,
    )

    expect(await screen.findByText('database is locked')).toBeInTheDocument()
    expect(screen.queryByText('모두 연결되어 있습니다')).toBeNull()
  })

  it('reports a failed attach rather than leaving the cell name showing', async () => {
    installFetch((url, init) => {
      if (path(url) === '/api/samples') return [sample({ id: 9, name: 'cell-9' })]
      if (path(url) === '/api/runs' && (init?.method ?? 'GET') === 'GET') {
        return [run({ id: 11, sample_id: null, sample_name: null })]
      }
      if (path(url) === '/api/runs/11') return new Fail(404, 'sample 9 not found')
      return []
    })

    render(
      <MemoryRouter>
        <Upload />
      </MemoryRouter>,
    )

    await screen.findByText('No_1_dry_011.wrd')
    const attach = screen
      .getAllByRole('combobox')
      .find((node) => within(node).queryByRole('option', { name: '셀 선택…' })) as
      | HTMLSelectElement
      | undefined
    expect(attach).toBeDefined()
    await userEvent.selectOptions(attach!, '9')

    expect(await screen.findByText('sample 9 not found')).toBeInTheDocument()
    // still orphaned, so the select must not keep showing the cell name
    expect(attach!.value).toBe('')
  })
})

describe('올린 결과', () => {
  async function uploaded(result: Partial<Run>, badge = '읽음') {
    installFetch((url, init) => {
      if (path(url) === '/api/runs/upload' && init?.method === 'POST') return run(result)
      return []
    })
    render(
      <MemoryRouter>
        <Upload />
      </MemoryRouter>,
    )
    const file = new File(['x'], '막시작한셀.wrd')
    await userEvent.upload(screen.getByLabelText('여기에 .wrd 파일을 끌어다 놓으세요'), file)
    await screen.findByText(badge)
  }

  it('완료된 사이클이 없으면, 읽기는 했다는 것과 왜 비어 보일지를 그 자리에서 말한다', async () => {
    await uploaded({ cycle_count: 2, complete_cycle_count: 0 })
    expect(screen.getByText(/충전과 방전을 한 번씩 마친 사이클이 아직 없어/)).toBeInTheDocument()
  })

  it('완료된 사이클이 있으면 그 말을 하지 않는다', async () => {
    await uploaded({ cycle_count: 5, complete_cycle_count: 4 })
    expect(screen.queryByText(/마친 사이클이 아직 없어/)).toBeNull()
  })

  // 같은 실험을 다시 올리는 것이 랩의 일상이다.  셀에 아무 변화가 없을 때 그렇다고 말하지
  // 않으면 "인식이 안 된다" 가 된다 (2026-12-28).
  it.each([
    [{ outcome: 'duplicate', active_cycles: 89 }, '이미 있던 파일',
      /똑같은 파일이 이미 올라와 있어 바뀐 것이 없습니다.*완료 89 사이클/],
    [{ outcome: 'attached', active_cycles: 89 }, '셀에 붙임',
      /전에 셀 없이 올려 둔 같은 파일을 이 셀에 붙였습니다/],
    [{ outcome: 'covered', active_cycles: 89 }, '바뀐 것 없음',
      /같은 실험이 이미 이만큼 올라와 있어 바뀐 것이 없습니다.*완료 89 사이클/],
    [{ outcome: 'extended', before_cycles: 63, active_cycles: 89 }, '갱신됨',
      /같은 실험을 더 길게 담은 파일이라 앞서 올린 것을 대신합니다 — 완료 63 → 89 사이클/],
    [{ outcome: 'extended', before_cycles: 89, active_cycles: 89 }, '갱신됨',
      /완료 사이클은 89개로 그대로입니다/],
  ] as const)('셀에 무엇을 했는지 말한다 — %o', async (result, badge, words) => {
    await uploaded({ complete_cycle_count: 89, cycle_count: 90, ...result }, badge)
    expect(screen.getByText(words)).toBeInTheDocument()
    expect(screen.queryByText('읽음')).toBeNull()
  })

  it('이미 다른 셀에 있는 파일이면 어느 셀인지, 새 셀은 안 만들었다는 것까지 말한다', async () => {
    const asked: string[] = []
    installFetch((url, init) => {
      if (path(url) === '/api/runs/upload' && init?.method === 'POST') {
        asked.push(new URL(url, 'http://x').search)
        return run({ outcome: 'duplicate', cell_created: false, active_cycles: 89,
                     sample_id: 284, sample_name: 'MFcell14' })
      }
      return []
    })
    render(
      <MemoryRouter>
        <Upload />
      </MemoryRouter>,
    )
    await userEvent.type(await screen.findByLabelText('새 셀 이름'), '또 만든 셀')
    await userEvent.upload(screen.getByLabelText('여기에 .wrd 파일을 끌어다 놓으세요'),
                           new File(['x'], 'MFcell14_059.wrd'))
    expect(await screen.findByText(
      /이미 'MFcell14' 셀에 있어 새 셀은 만들지 않았습니다 — 완료 89 사이클/)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /MFcell14/ })).toHaveAttribute('href', '/samples/284')
    expect(new URLSearchParams(asked[0]).get('new_cell')).toBe('또 만든 셀')
    // 친 이름은 남는다 — 다른 파일로 다시 올리면 된다.
    expect(screen.getByLabelText('새 셀 이름')).toHaveValue('또 만든 셀')
  })

  it('바뀐 것이 없을 때는 최신 파일을 가져오는 길을 알려 준다', async () => {
    await uploaded({ outcome: 'covered', active_cycles: 89, complete_cycle_count: 89 }, '바뀐 것 없음')
    expect(screen.getByText(/실험이 더 돌았다면 측정 PC 에서 파일을 다시 복사해/)).toBeInTheDocument()
  })
})

// -- sample detail ---------------------------------------------------------

function sampleDetailHandler(extra: Handler): Handler {
  return (url, init) => {
    const supplied = extra(url, init)
    if (supplied !== undefined) return supplied
    if (path(url) === '/api/meta') return META
    if (path(url) === '/api/samples/1') return sample()
    if (path(url) === '/api/samples/1/cycles') {
      return {
        basis: 'mAh',
        basis_label: 'mAh',
        requested_basis: 'mAh/g',
        basis_fallback_reason: null,
        reference_cycle: 3,
        resolved_cell: CELL,
        cycles: [cycle(1), cycle(2), cycle(3)],
      }
    }
    if (path(url) === '/api/samples/1/report') return new Fail(503, 'report unavailable')
    if (path(url) === '/api/runs') return [run()]
    return []
  }
}

describe('제목에서 이름 고치기', () => {
  /** PATCH 를 받아 이름만 바꾼 셀을 돌려주는 손잡이. */
  function renameHandler(fail?: Fail) {
    const patched: unknown[] = []
    let current = 'No_1_dry'
    installFetch(
      sampleDetailHandler((url, init) => {
        if (path(url) === '/api/samples/1' && init?.method === 'PATCH') {
          const body = JSON.parse(String(init.body))
          patched.push(body)
          if (fail) return fail
          current = String(body.name)
          return sample({ name: current, updated_at: '2026-08-02T00:00:00' })
        }
        if (path(url) === '/api/samples/1') return sample({ name: current })
        return undefined
      }),
    )
    return patched
  }

  const openEditor = async () => {
    await userEvent.click(await screen.findByRole('button', { name: /No_1_dry/ }))
    return screen.getByLabelText('셀 이름')
  }

  it('제목을 누르면 그 자리에서 고칠 수 있다', async () => {
    const patched = renameHandler()
    renderSampleDetail()

    const input = await openEditor()
    await userEvent.clear(input)
    await userEvent.type(input, 'No_7_dry{Enter}')

    await waitFor(() => expect(patched).toEqual([{ name: 'No_7_dry' }]))
    // 저장한 이름이 제목에 바로 보인다 — 다시 읽어 올 때까지 옛 이름이
    // 남아 있으면 저장이 안 된 것처럼 보인다.
    expect(await screen.findByRole('button', { name: /No_7_dry/ })).toBeInTheDocument()
  })

  it('Esc 는 되돌린다 — 저장하지 않는다', async () => {
    const patched = renameHandler()
    renderSampleDetail()

    const input = await openEditor()
    await userEvent.clear(input)
    await userEvent.type(input, '버리는 이름{Escape}')

    expect(patched).toEqual([])
    expect(await screen.findByRole('button', { name: /No_1_dry/ })).toBeInTheDocument()
  })

  it('빈 이름은 저장하지 않는다 — 이 셀을 부르는 이름이 그것뿐이다', async () => {
    const patched = renameHandler()
    renderSampleDetail()

    const input = await openEditor()
    await userEvent.clear(input)
    await userEvent.type(input, '   {Enter}')

    expect(await screen.findByText('이름은 비울 수 없습니다.')).toBeInTheDocument()
    expect(patched).toEqual([])
    // 편집이 닫히면 방금 친 것이 사라지고 옛 이름이 저장된 것처럼 보인다.
    expect(screen.getByLabelText('셀 이름')).toBeInTheDocument()
  })

  it('저장이 실패하면 친 이름을 들고 열어 둔다', async () => {
    renameHandler(new Fail(422, 'sample name cannot be empty'))
    renderSampleDetail()

    const input = await openEditor()
    await userEvent.clear(input)
    await userEvent.type(input, 'No_7_dry{Enter}')

    expect(await screen.findByText('sample name cannot be empty')).toBeInTheDocument()
    expect(screen.getByLabelText('셀 이름')).toHaveValue('No_7_dry')
  })

  it('같은 이름이면 서버를 부르지 않는다', async () => {
    const patched = renameHandler()
    renderSampleDetail()

    const input = await openEditor()
    await userEvent.type(input, '{Enter}')

    expect(patched).toEqual([])
    await waitFor(() => expect(screen.queryByLabelText('셀 이름')).toBeNull())
  })
})

describe('SampleDetail', () => {
  it('초기화 는 그래프와 입력란을 함께 비운다', async () => {
    // `useAsync` 는 새 응답이 올 때까지 이전 것을 들고 있다 — 키를 칠 때마다
    // 화면이 깜빡이지 않게 하려는 것인데, 요청이 꺼졌을 때도 옛 곡선이 그대로
    // 남는다.  그래서 초기화를 눌러 선택을 비워도 그래프는 여덟 사이클을
    // 계속 보여 주고 있었다.
    const drawn: string[] = []
    installFetch(
      sampleDetailHandler((url) => {
        if (path(url) !== '/api/samples/1/profile') return undefined
        drawn.push(new URL(url, 'http://x').searchParams.get('cycles') ?? '')
        return {
          basis: 'mAh',
          basis_label: 'mAh',
          requested_basis: 'mAh',
          resolved_cell: CELL,
          // 범례는 곡선이 둘 이상일 때만 그려진다.
          series: [
            {
              cycle: 1,
              branch: 'charge',
              basis: 'mAh',
              points: 2,
              capacity: [0, 1],
              voltage: [3.0, 4.2],
              run_id: 11,
              label: '1번 충전',
            },
            {
              cycle: 1,
              branch: 'discharge',
              basis: 'mAh',
              points: 2,
              capacity: [0, 1],
              voltage: [4.2, 3.0],
              run_id: 11,
              label: '1번 방전',
            },
          ],
        }
      }),
    )
    renderSampleDetail()

    expect(await screen.findByText('1번 방전')).toBeInTheDocument()
    const input = await screen.findByLabelText('사이클 선택')
    expect(input).not.toHaveValue('')

    const buttons = await screen.findAllByRole('button', { name: '초기화' })
    await userEvent.click(buttons[0]!)

    await waitFor(() => expect(screen.queryByText('1번 방전')).not.toBeInTheDocument())
    expect(input).toHaveValue('')
    // 빈 그래프는 고장처럼 보인다 — 왜 비었는지 화면이 말해야 한다.
    expect(screen.getByText('고른 사이클이 없습니다')).toBeInTheDocument()
  })

  it('충전과 방전을 둘 다 끄면 그 이유를 말한다', async () => {
    installFetch(sampleDetailHandler(() => undefined))
    renderSampleDetail()

    await userEvent.click(await screen.findByRole('button', { name: '충전' }))
    await userEvent.click(screen.getByRole('button', { name: '방전' }))
    expect(await screen.findByText('충전도 방전도 꺼져 있습니다')).toBeInTheDocument()
  })

  it('surfaces a failed profile fetch instead of leaving an empty chart', async () => {
    installFetch(
      sampleDetailHandler((url) =>
        path(url) === '/api/samples/1/profile'
          ? new Fail(500, 'could not read No_1_dry_011.wrd')
          : undefined,
      ),
    )

    renderSampleDetail()

    expect(await screen.findByText('could not read No_1_dry_011.wrd')).toBeInTheDocument()
  })

  it('formation 이 없으면 칸이 1번을 보여 준다 — 표와 같은 값이어야 한다', async () => {
    // 칸에 저장값 3 이 남아 있으면, 표의 유지율은 1번 기준인데 칸은 3 이라고
    // 말하는 화면이 된다 (ADR 0018).
    installFetch(
      sampleDetailHandler((url) =>
        path(url) === '/api/samples/1'
          ? sample({
              reference_cycle: 3,
              reference_cycle_effective: 1,
              reference_cycle_reason: 'formationless',
              formation: 'no',
            })
          : undefined,
      ),
    )

    renderSampleDetail()

    const input = await screen.findByRole('spinbutton', { name: /기준 사이클/ })
    expect(input).toHaveValue(1)
    // hint 는 ' · ' 를 앞에 붙여 그리므로 정확히 같은 문자열이 아니다.
    expect(
      screen.getByText(/formation 이 없는 스케줄이라 1번에 앵커합니다/),
    ).toBeInTheDocument()
  })

  it('1번이 휴지뿐인 셀: 표는 F1·F2·1 로 적고, 칸과 표 머리가 메인 1번이 왜 4번인지 말한다', async () => {
    // 랩 제안 (2026-12-16, ADR 0049): "지금은 고정되어 있어서 바꿀 수가 없네요".
    // 칸은 있었다 — 무엇이 왜 기준인지가 유지율을 읽는 자리에 없었다.
    const phases = { main_start: 4, reason: 'default' as const, formation: [2, 3], rest: [1] }
    installFetch(
      sampleDetailHandler((url) => {
        if (path(url) === '/api/samples/1') {
          return sample({ reference_cycle: 3, reference_cycle_effective: 4,
                          reference_cycle_reason: 'default', phases })
        }
        if (path(url) === '/api/samples/1/cycles') {
          return {
            basis: 'mAh', basis_label: 'mAh', requested_basis: 'mAh/g',
            basis_fallback_reason: null, reference_cycle: 4, reference_cycle_used: 4,
            reference_cycle_reason: 'default', phases, resolved_cell: CELL,
            cycles: [
              { ...cycle(2), label: 'F1', phase: 'formation', main_cycle: null },
              { ...cycle(3), label: 'F2', phase: 'formation', main_cycle: null },
              { ...cycle(4), label: '1', phase: 'main', main_cycle: 1 },
            ],
          }
        }
        return undefined
      }),
    )

    renderSampleDetail()

    const input = await screen.findByRole('spinbutton', { name: /메인 1번 \(기준 사이클\)/ })
    expect(input).toHaveValue(4)
    const line = '1번이 휴지뿐이라 건너뜀 · 화성 F1·F2 → 메인 1번 = 파일 4번'
    expect(await screen.findByText(new RegExp(`${line}.*바꾸려면`))).toBeInTheDocument()
    expect(screen.getByText('F1', { selector: 'td.text' })).toBeInTheDocument()
    expect(screen.getByRole('columnheader', { name: '파일 #' })).toBeInTheDocument()
  })

  it('직접 정한 메인 1번은 풀 수 있다 — 풀면 자동 판정으로 돌아간다', async () => {
    const patched: unknown[] = []
    installFetch(
      sampleDetailHandler((url, init) => {
        if (path(url) === '/api/samples/1' && init?.method === 'PATCH') {
          patched.push(JSON.parse(String(init.body)))
          return sample({ reference_cycle: 3, reference_cycle_effective: 3,
                          reference_cycle_reason: 'default',
                          updated_at: '2026-12-16T00:00:00' })
        }
        if (path(url) === '/api/samples/1') {
          return sample({ reference_cycle: 5, reference_cycle_effective: 5,
                          reference_cycle_reason: 'user' })
        }
        return undefined
      }),
    )

    renderSampleDetail()

    await userEvent.click(await screen.findByRole('button', { name: '자동 판정으로' }))
    await waitFor(() => expect(patched).toEqual([{ clear: ['reference_cycle'] }]))
  })

  it('자동으로 1번이 된 셀에 1 을 쳐도 고정된다', async () => {
    // 저장값(3)과 비교하면 통과하지만, 쓰이는 값(1)과 비교하면 "같다" 로 걸린다.
    // 사람이 고정하려던 의도가 거기서 사라지면 스케줄이 계속 정하게 된다.
    const patched: unknown[] = []
    installFetch(
      sampleDetailHandler((url, init) => {
        if (path(url) === '/api/samples/1' && init?.method === 'PATCH') {
          patched.push(JSON.parse(String(init.body)))
          return sample({
            reference_cycle: 1,
            reference_cycle_effective: 1,
            reference_cycle_reason: 'user',
          })
        }
        if (path(url) === '/api/samples/1') {
          return sample({
            reference_cycle: 3,
            reference_cycle_effective: 1,
            reference_cycle_reason: 'formationless',
            formation: 'no',
          })
        }
        return undefined
      }),
    )

    renderSampleDetail()

    const input = await screen.findByRole('spinbutton', { name: /기준 사이클/ })
    await userEvent.clear(input)
    await userEvent.type(input, '1')
    await userEvent.tab()

    await waitFor(() => expect(patched).toEqual([{ reference_cycle: 1 }]))
  })

  it('고치지 않고 스쳐 간 blur 는 아무것도 보내지 않는다', async () => {
    // 자동으로 1번에 앵커된 셀에서 칸을 클릭했다 떠나기만 해도 PATCH 가
    // 나가면, 출처가 user 로 바뀌어 1 에 영원히 고정된다 -- 나중에 formation
    // 파일이 붙어도 스케줄이 다시는 기준을 못 정한다.
    const patched: unknown[] = []
    installFetch(
      sampleDetailHandler((url, init) => {
        if (path(url) === '/api/samples/1' && init?.method === 'PATCH') {
          patched.push(JSON.parse(String(init.body)))
          return sample({ reference_cycle: 1 })
        }
        if (path(url) === '/api/samples/1') {
          return sample({
            reference_cycle: 3,
            reference_cycle_effective: 1,
            reference_cycle_reason: 'formationless',
            formation: 'no',
          })
        }
        return undefined
      }),
    )

    renderSampleDetail()

    const input = await screen.findByRole('spinbutton', { name: /기준 사이클/ })
    await userEvent.click(input)
    await userEvent.tab()

    // waitFor 는 "아직 안 왔다" 도 통과시키므로, 다른 요청이 오갈 시간을 준다.
    await new Promise((resolve) => setTimeout(resolve, 50))
    expect(patched).toHaveLength(0)
  })

  it('commits the reference cycle once, on blur, not on every keystroke', async () => {
    const patched: unknown[] = []
    installFetch(
      sampleDetailHandler((url, init) => {
        if (path(url) === '/api/samples/1' && init?.method === 'PATCH') {
          patched.push(JSON.parse(String(init.body)))
          return sample({ reference_cycle: 25 })
        }
        return undefined
      }),
    )

    renderSampleDetail()

    const input = await screen.findByRole('spinbutton', { name: /기준 사이클/ })
    await userEvent.clear(input)
    await userEvent.type(input, '25')
    expect(patched).toHaveLength(0) // nothing committed while typing
    await userEvent.tab()

    await waitFor(() => expect(patched).toEqual([{ reference_cycle: 25 }]))
  })

  it('refetches the cycle table after a file is deleted', async () => {
    const cycleCalls: string[] = []
    installFetch(
      sampleDetailHandler((url, init) => {
        if (path(url) === '/api/samples/1/cycles') cycleCalls.push(url)
        if (path(url) === '/api/runs/11' && init?.method === 'DELETE') return {}
        return undefined
      }),
    )
    vi.spyOn(window, 'confirm').mockReturnValue(true)

    renderSampleDetail()

    await screen.findByText('No_1_dry_011.wrd')
    await waitFor(() => expect(cycleCalls.length).toBeGreaterThan(0))
    const before = cycleCalls.length

    await userEvent.click(screen.getByRole('button', { name: '삭제' }))

    await waitFor(() => expect(cycleCalls.length).toBeGreaterThan(before))
  })
})

// --- 삭제 --------------------------------------------------------------------
//
// 실수로 한 번 눌러 셀이 사라지면 안 되고, 지운 뒤에는 화면이 즉시 따라와야
// 한다. 원본 .wrd 는 남는다 (불변 규칙 2) — 화면이 그렇게 약속하므로 고정한다.

describe('대시보드 삭제', () => {
  function installDashboard(deleted: string[]) {
    installFetch((url, init) => {
      if (path(url) === '/api/groups') return []
      if (init?.method === 'DELETE') {
        deleted.push(path(url))
        return {}
      }
      if (path(url) === '/api/dashboard') {
        return {
          basis: 'mAh/g',
          basis_label: 'mAh g⁻¹',
          rows: deleted.length
            ? []
            : [dashboardRow({ sample_id: 7, sample_name: '안녕', basis: 'mAh/g' })],
        }
      }
      return []
    })
  }

  function renderDashboard() {
    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>,
    )
  }

  it('한 번 눌러서는 지워지지 않는다', async () => {
    const deleted: string[] = []
    installDashboard(deleted)
    renderDashboard()

    await userEvent.click(await screen.findByRole('button', { name: '안녕 지우기' }))

    expect(screen.getByRole('button', { name: '지웁니다' })).toBeInTheDocument()
    expect(deleted).toEqual([])
  })

  it('취소하면 아무것도 지우지 않는다', async () => {
    const deleted: string[] = []
    installDashboard(deleted)
    renderDashboard()

    await userEvent.click(await screen.findByRole('button', { name: '안녕 지우기' }))
    await userEvent.click(screen.getByRole('button', { name: '취소' }))

    expect(screen.queryByRole('button', { name: '지웁니다' })).toBeNull()
    expect(deleted).toEqual([])
  })

  it('확인하면 지우고 목록을 다시 읽는다', async () => {
    const deleted: string[] = []
    installDashboard(deleted)
    renderDashboard()

    await userEvent.click(await screen.findByRole('button', { name: '안녕 지우기' }))
    await userEvent.click(screen.getByRole('button', { name: '지웁니다' }))

    await waitFor(() => expect(deleted).toHaveLength(1))
    expect(deleted[0]).toBe('/api/samples/7')
    // 지운 뒤 화면이 따라온다 — 지운 셀이 남아 있으면 안 된다.
    await waitFor(() => expect(screen.queryByRole('link', { name: '안녕' })).toBeNull())
  })
})

// --- 업로드에서 그룹 고르기 ---------------------------------------------------
//
// 같은 실험 묶음을 열 개 올리고 나서 셀 화면에 열 번 다시 들어가 그룹을 붙이는
// 것은 실제로 아무도 안 한다. 올릴 때 정하게 한다.

describe('업로드 그룹', () => {
  function installUpload(created: unknown[]) {
    installFetch((url, init) => {
      if (path(url) === '/api/groups')
        return [
          { id: 3, name: '고Ni', description: '', color: '', sample_count: 1, run_count: 0,
            created_at: '2026-08-20T00:00:00', updated_at: '2026-08-20T00:00:00' },
          { id: 4, name: '중Ni', description: '', color: '', sample_count: 1, run_count: 0,
            created_at: '2026-08-20T00:00:00', updated_at: '2026-08-20T00:00:00' },
        ]
      // 셀은 파일과 함께 생긴다 — 화면이 따로 만들면 거절된 파일마다 빈 셀이 남는다.
      if (path(url) === '/api/samples' && init?.method === 'POST')
        throw new Error('셀을 먼저 만들면 안 된다')
      if (path(url).startsWith('/api/runs/upload')) {
        const where = new URL(url, 'http://x').searchParams
        const name = where.get('new_cell')
        if (name !== null) {
          const group = where.get('group_id')
          created.push({ name, ...(group === null ? {} : { group_id: Number(group) }) })
        }
        return {
          id: 501, sample_id: 99, cell_created: name !== null,
          original_name: 'a.wrd', sha256: 'a'.repeat(64),
          size_bytes: 3, row_count: 10, cycle_count: 1, complete_cycle_count: 1,
          cycle_offset: 0, cycle_offset_source: 'auto', device_model: 'X',
          serial_no: 'S', channel: 1, app_version: '', firmware_version: '',
          start_time: '2026-08-20T00:00:00', end_time: '2026-08-20T01:00:00',
          data_format: 0, unit_coulomb: false, instrument_path: '',
          schedule_path: '', schedule: null, parse_error: '',
          parsed_at: '2026-08-20T01:00:00', created_at: '2026-08-20T01:00:00',
        }
      }
      if (path(url) === '/api/samples')
        return [sample({ id: 1, name: '고Ni-01', group_id: 3 }),
                sample({ id: 2, name: '중Ni-01', group_id: 4 })]
      if (path(url) === '/api/runs') return []
      return []
    })
  }

  function renderUpload() {
    render(
      <MemoryRouter>
        <Upload />
      </MemoryRouter>,
    )
  }

  /** 셀 고르기 창을 열고, 그 안에 보이는 셀 이름들. */
  async function openPicker(): Promise<string[]> {
    await userEvent.click(
      await screen.findByRole('button', { name: /기존 셀에 연결/ }))
    const dialog = await screen.findByRole('dialog')
    return within(dialog).getAllByRole('button')
      .map((node) => node.querySelector('.name')?.textContent ?? '')
      .filter(Boolean)
  }

  it('그룹을 고르면 기존 셀 목록이 그 그룹으로 좁혀진다', async () => {
    installUpload([])
    renderUpload()
    await screen.findByRole('button', { name: /기존 셀에 연결/ })

    // '그룹' 과 '소그룹' 이 둘 다 있으므로 정확한 이름으로 고른다.
    await userEvent.selectOptions(
      screen.getByRole('combobox', { name: '그룹' }),
      '3',
    )
    expect(await openPicker()).toEqual(['고Ni-01'])
  })

  it('고른 그룹으로 새 셀이 만들어진다', async () => {
    const created: unknown[] = []
    installUpload(created)
    renderUpload()

    await userEvent.selectOptions(
      await screen.findByRole('combobox', { name: '그룹' }),
      '4',
    )
    await userEvent.type(screen.getByPlaceholderText('No_1_dry_0.0316g'), '중Ni-02')

    const file = new File([new Uint8Array([1, 2, 3])], 'a.wrd')
    const picker = document.querySelector('input[type="file"]') as HTMLInputElement
    await userEvent.upload(picker, file)

    await waitFor(() => expect(created).toHaveLength(1))
    expect(created[0]).toMatchObject({ name: '중Ni-02', group_id: 4 })
  })

  it('파일 이름 체크박스: 파일마다 셀 하나가 생긴다', async () => {
    const created: unknown[] = []
    installUpload(created)
    renderUpload()

    await userEvent.click(
      await screen.findByRole('checkbox', { name: /파일 이름을 셀 이름으로/ }),
    )
    await userEvent.selectOptions(screen.getByRole('combobox', { name: '그룹' }), '4')

    const picker = document.querySelector('input[type="file"]') as HTMLInputElement
    await userEvent.upload(picker, [
      new File([new Uint8Array([1])], '3.6V_1_16.4mg.wrd'),
      new File([new Uint8Array([2])], '3.8V_1_18.5mg.wrd'),
    ])

    await waitFor(() => expect(created).toHaveLength(2))
    expect(created).toEqual([
      { name: '3.6V_1_16.4mg', group_id: 4 },
      { name: '3.8V_1_18.5mg', group_id: 4 },
    ])
  })

  it('분할 파일은 한 셀로 모인다', async () => {
    const created: unknown[] = []
    installUpload(created)
    renderUpload()

    await userEvent.click(
      await screen.findByRole('checkbox', { name: /파일 이름을 셀 이름으로/ }),
    )
    const picker = document.querySelector('input[type="file"]') as HTMLInputElement
    await userEvent.upload(picker, [
      new File([new Uint8Array([1])], 'No_1_dry_60oC_011.wrd'),
      new File([new Uint8Array([2])], 'No_1_dry_60oC_012.wrd'),
    ])

    // 두 조각은 한 실험이다 — 셀이 두 개 생기면 사이클이 갈라진다.
    await waitFor(() => expect(created).toHaveLength(1))
    expect(created[0]).toMatchObject({ name: 'No_1_dry_60oC' })
  })

  it('창 안에서 이름을 쳐서 좁힌다', async () => {
    installUpload([])
    renderUpload()

    await userEvent.click(
      await screen.findByRole('button', { name: /기존 셀에 연결/ }))
    const dialog = await screen.findByRole('dialog')
    await userEvent.type(within(dialog).getByLabelText('셀 검색'), '중Ni')

    await waitFor(() =>
      expect(within(dialog).getAllByRole('button')
        .map((node) => node.querySelector('.name')?.textContent ?? '')
        .filter(Boolean)).toEqual(['중Ni-01']))
  })
})

// --- 파일 이름을 셀 이름으로 -------------------------------------------------

describe('파일 이름 → 셀 이름', () => {
  it('.wrd 를 떼고, 분할 번호도 뗀다', () => {
    expect(cellNameFor('3.6V_1_16.4mg.wrd')).toBe('3.6V_1_16.4mg')
    expect(cellNameFor('4.0V_post_formation_18.9mg.WRD')).toBe('4.0V_post_formation_18.9mg')
    // 긴 실험의 조각들은 한 셀이다 — 떼지 않으면 실험이 둘로 갈라진다.
    expect(cellNameFor('No_1_dry_0.0316g_0.2C_60oC_011.wrd')).toBe('No_1_dry_0.0316g_0.2C_60oC')
    expect(cellNameFor('No_1_dry_0.0316g_0.2C_60oC_012.wrd')).toBe('No_1_dry_0.0316g_0.2C_60oC')
  })

  it('질량처럼 숫자로 끝나도 잘라내지 않는다', () => {
    // "_1" 은 두 자리 미만이라 분할 번호가 아니다.
    expect(cellNameFor('3.6V_1.wrd')).toBe('3.6V_1')
    expect(cellNameFor('cell_16.4mg.wrd')).toBe('cell_16.4mg')
  })

  it('이름이 통째로 사라지지 않는다', () => {
    expect(cellNameFor('_011.wrd')).toBe('_011')
  })
})

// --- 이름에 적힌 질량 ---------------------------------------------------------

describe('셀 상세 질량 힌트', () => {
  it('이름이 질량을 들고 있으면 입력란 옆에 회색으로 적는다', async () => {
    installFetch(
      sampleDetailHandler((url) =>
        path(url) === '/api/samples/1'
          ? sample({ name: 'CAM_LPSCl_4.6V_1_17.5mg' })
          : undefined,
      ),
    )
    renderSampleDetail()

    // 이름이 말하는 값은 참고일 뿐 — 입력란은 그대로 비어 있어야 한다.
    // 추정값을 실측값처럼 채워 넣으면 mAh/g 가 조용히 지어진다.
    const field = (await screen.findByText(/전극 총 질량/)).closest('label') as HTMLElement
    expect(within(field).getByText('#17.5mg')).toBeInTheDocument()
    expect(within(field).getByRole('spinbutton')).toHaveValue(null)
  })

  it('이름에 질량이 없으면 아무것도 적지 않는다', async () => {
    installFetch(sampleDetailHandler(() => undefined))
    renderSampleDetail()

    const field = (await screen.findByText(/전극 총 질량/)).closest('label') as HTMLElement
    expect(within(field).queryByText(/^#/)).toBeNull()
  })
})

/** dQ/dV 응답 하나.  두 describe 가 같은 것을 쓰므로 모듈 수준에 둔다 —
 *  사본이 둘이면 한쪽만 고쳐진다. */
function dqdvBodyShared(overrides: Record<string, unknown> = {}) {
  return {
    basis: 'mAh',
    basis_label: 'mAh',
    requested_basis: 'mAh',
    resolved_cell: CELL,
    voltage_step: 0.005,
    smoothing: 5,
    smoother: 'moving',
    poly_order: 2,
    series: [
      {
        cycle: 3, branch: 'discharge', basis: 'mAh', points: 3,
        voltage: [3.0, 3.005, 3.01], dqdv: [-1, -2, -1],
        run_id: 11, label: '3번 방전',
        voltage_step: 0.005, smoothing: 5, smoother: 'moving', poly_order: 2,
        points_dropped: 0, reason: '',
      },
    ],
    ...overrides,
  }
}

// --- dV/dQ -----------------------------------------------------------------------

describe('dV/dQ 모드', () => {
  function dvdqBody(overrides: Record<string, unknown> = {}) {
    return {
      basis: 'mAh',
      basis_label: 'mAh',
      requested_basis: 'mAh',
      resolved_cell: CELL,
      smoothing: 5,
      smoother: 'moving',
      poly_order: 2,
      capacity_step: null,
      series: [
        {
          cycle: 3, branch: 'discharge', basis: 'mAh', points: 3,
          capacity: [0, 0.01, 0.02], dvdq: [-0.5, -0.9, -0.4],
          run_id: 11, label: '3번 방전',
          capacity_step: 0.01, smoothing: 5, smoother: 'moving', poly_order: 2,
          points_dropped: 0, reason: '',
        },
      ],
      ...overrides,
    }
  }

  it('켜기 전에는 dV/dQ 를 받아 오지 않는다', async () => {
    const asked: string[] = []
    installFetch((url) => {
      asked.push(path(url))
      return sampleDetailHandler(() => undefined)(url, undefined)
    })
    renderSampleDetail()
    await screen.findByRole('heading', { name: /No_1_dry/ })
    expect(asked).not.toContain('/api/samples/1/dvdq')
  })

  it('켜면 용량이 가로축이 된다 — dQ/dV 와 축이 반대다', async () => {
    installFetch(
      sampleDetailHandler((url) =>
        path(url) === '/api/samples/1/dvdq' ? dvdqBody() : undefined,
      ),
    )
    renderSampleDetail()

    await userEvent.click(await screen.findByRole('button', { name: 'dV/dQ' }))
    expect(await screen.findByText(/용량 격자/)).toBeInTheDocument()
    // 이 분석의 존재 이유를 화면이 말해야 한다 — 그러지 않으면 dQ/dV 의
    // 이상하게 생긴 형제로만 보인다.
    expect(screen.getByText(/봉우리 사이 간격이 곧/)).toBeInTheDocument()
  })

  it('용량이 멈춘 구간을 뺀다고 말한다 — dQ/dV 와 다른 이유다', async () => {
    installFetch(
      sampleDetailHandler((url) =>
        path(url) === '/api/samples/1/dvdq' ? dvdqBody() : undefined,
      ),
    )
    renderSampleDetail()

    await userEvent.click(await screen.findByRole('button', { name: 'dV/dQ' }))
    expect(await screen.findByText(/dQ=0/)).toBeInTheDocument()
  })

  it('세 모드는 배타적이다 — 두 축을 한 그래프에 겹칠 수 없다', async () => {
    installFetch(
      sampleDetailHandler((url) => {
        if (path(url) === '/api/samples/1/dqdv') return dqdvBodyShared()
        if (path(url) === '/api/samples/1/dvdq') return dvdqBody()
        return undefined
      }),
    )
    renderSampleDetail()

    await userEvent.click(await screen.findByRole('button', { name: 'dV/dQ' }))
    expect(await screen.findByText(/용량 격자/)).toBeInTheDocument()

    await userEvent.click(screen.getByRole('button', { name: 'dQ/dV' }))
    expect(await screen.findByText(/전압 격자/)).toBeInTheDocument()
    await waitFor(() =>
      expect(screen.queryByText(/용량 격자/)).not.toBeInTheDocument(),
    )
  })

  it('평활 설정이 dQ/dV 와 dV/dQ 사이에서 이어진다', async () => {
    // 두 그림이 같은 처리로 만들어졌다고 말할 수 있어야 한다 (ADR 0015).
    const asked: string[] = []
    installFetch(
      sampleDetailHandler((url) => {
        const p = path(url)
        if (p === '/api/samples/1/dqdv') {
          asked.push(url.toString())
          return dqdvBodyShared()
        }
        if (p === '/api/samples/1/dvdq') {
          asked.push(url.toString())
          return dvdqBody()
        }
        return undefined
      }),
    )
    renderSampleDetail()

    await userEvent.click(await screen.findByRole('button', { name: 'dQ/dV' }))
    await userEvent.click(await screen.findByRole('button', { name: 'Savitzky-Golay' }))
    await waitFor(() => expect(asked.some((u) => u.includes('smoother=savgol'))).toBe(true))

    asked.length = 0
    await userEvent.click(screen.getByRole('button', { name: 'dV/dQ' }))
    await waitFor(() =>
      expect(asked.some((u) => u.includes('/dvdq') && u.includes('smoother=savgol'))).toBe(true),
    )
  })

  it('클립보드 버튼은 그 모드에서만 켜진다', async () => {
    installFetch(
      sampleDetailHandler((url) =>
        path(url) === '/api/samples/1/dvdq' ? dvdqBody() : undefined,
      ),
    )
    renderSampleDetail()
    await screen.findByRole('heading', { name: /No_1_dry/ })

    expect(screen.getByRole('button', { name: 'dV/dQ 복사' })).toBeDisabled()
    await userEvent.click(screen.getByRole('button', { name: 'dV/dQ' }))
    await waitFor(() =>
      expect(screen.getByRole('button', { name: 'dV/dQ 복사' })).toBeEnabled(),
    )
  })
})

// --- dQ/dV ---------------------------------------------------------------------

describe('dQ/dV 모드', () => {
  const dqdvBody = dqdvBodyShared

  it('켜기 전에는 dQ/dV 를 받아 오지 않는다', async () => {
    // 20 MB 파일에서 400 사이클의 미분을, 아무도 보지 않는 동안 계산할 이유가
    // 없다.
    const asked: string[] = []
    installFetch((url) => {
      asked.push(path(url))
      return sampleDetailHandler(() => undefined)(url)
    })
    renderSampleDetail()

    await screen.findByRole('button', { name: 'dQ/dV' })
    expect(asked).not.toContain('/api/samples/1/dqdv')
  })

  it('켜면 dQ/dV 를 받아 와서 그린다', async () => {
    // 축 이름은 uPlot 이 캔버스에 그리므로 jsdom 에서 볼 수 없다.  대신 모드가
    // 정말 바뀌었는지를 두 가지로 본다: 다른 엔드포인트를 물었는가, 그리고
    // dQ/dV 에서만 나오는 설정 줄이 떴는가.
    const asked: string[] = []
    installFetch((url) => {
      asked.push(path(url))
      return sampleDetailHandler((inner) =>
        path(inner) === '/api/samples/1/dqdv' ? dqdvBody() : undefined,
      )(url)
    })
    renderSampleDetail()

    await userEvent.click(await screen.findByRole('button', { name: 'dQ/dV' }))

    await waitFor(() => expect(asked).toContain('/api/samples/1/dqdv'))
    expect(await screen.findByText(/전압 격자 5 mV/)).toBeInTheDocument()
  })

  it('돌아오면 프로파일이다 — 두 모드가 같이 켜져 있지 않다', async () => {
    installFetch(
      sampleDetailHandler((url) =>
        path(url) === '/api/samples/1/dqdv' ? dqdvBody() : undefined,
      ),
    )
    renderSampleDetail()

    await userEvent.click(await screen.findByRole('button', { name: 'dQ/dV' }))
    expect(await screen.findByText(/전압 격자 5 mV/)).toBeInTheDocument()

    await userEvent.click(screen.getByRole('button', { name: '프로파일' }))
    await waitFor(() =>
      expect(screen.queryByText(/전압 격자 5 mV/)).not.toBeInTheDocument(),
    )
  })

  it('무엇으로 만든 곡선인지 말한다 — 평활은 봉우리를 낮춘다', async () => {
    installFetch(
      sampleDetailHandler((url) =>
        path(url) === '/api/samples/1/dqdv'
          ? dqdvBody({ voltage_step: 0.01, smoothing: 9 })
          : undefined,
      ),
    )
    renderSampleDetail()

    await userEvent.click(await screen.findByRole('button', { name: 'dQ/dV' }))
    // 격자는 서버가 정한 값이라 문장으로, 평활은 사람이 바꾸는 값이라 입력칸으로
    // 보여 준다.  둘 다 화면에 있어야 "무엇으로 만든 곡선인지" 를 말한 것이다.
    expect(await screen.findByText(/전압 격자 10 mV/)).toBeInTheDocument()
    expect(await screen.findByLabelText('평활 창')).toHaveValue(5)
  })

  it('차수 1 의 SG 가 이동평균과 같다는 것을 화면이 말한다', async () => {
    // 랩 공용 스크립트가 그 설정이라 재현용으로 열어 두지만, 그것이 "봉우리가
    // 살아난다" 는 뜻은 아니다 (ADR 0015).  말해 주지 않으면 SG 를 골라 놓고
    // 이동평균을 보면서 봉우리가 살았다고 생각한다.
    installFetch(
      sampleDetailHandler((url) =>
        path(url) === '/api/samples/1/dqdv' ? dqdvBody() : undefined,
      ),
    )
    renderSampleDetail()

    await userEvent.click(await screen.findByRole('button', { name: 'dQ/dV' }))
    await userEvent.click(await screen.findByRole('button', { name: 'Savitzky-Golay' }))

    const order = await screen.findByLabelText('다항식 차수')
    await userEvent.clear(order)
    await userEvent.type(order, '1')
    expect(await screen.findByText(/이동평균과 같은 값을 냅니다/)).toBeInTheDocument()

    await userEvent.clear(order)
    await userEvent.type(order, '2')
    await waitFor(() =>
      expect(screen.queryByText(/이동평균과 같은 값을 냅니다/)).not.toBeInTheDocument(),
    )
  })

  it('세로축을 잠그면 사이클을 바꿔도 눈금이 그대로다', async () => {
    // 안 잠그면 사이클 하나만 골랐을 때 y 축이 그 곡선에 맞춰 다시 잡혀서,
    // 같은 곡선이 훨씬 뚱뚱해 보인다 — 숫자는 하나도 안 변했는데.
    installFetch(
      sampleDetailHandler((url) =>
        path(url) === '/api/samples/1/dqdv' ? dqdvBody() : undefined,
      ),
    )
    renderSampleDetail()

    await userEvent.click(await screen.findByRole('button', { name: 'dQ/dV' }))
    const lock = await screen.findByRole('button', { name: /세로축/ })
    expect(lock).toHaveAttribute('aria-pressed', 'false')

    await userEvent.click(lock)
    expect(lock).toHaveAttribute('aria-pressed', 'true')
    // 잠그면 경계 두 칸이 나타나고, 거기 숫자가 들어 있어야 한다.
    const low = await screen.findByLabelText('세로축 최소')
    expect((low as HTMLInputElement).value).not.toBe('')
  })

  it('만들지 못한 곡선이 있으면 왜인지 말한다', async () => {
    installFetch(
      sampleDetailHandler((url) =>
        path(url) === '/api/samples/1/dqdv'
          ? dqdvBody({
              series: [
                {
                  cycle: 3, branch: 'charge', basis: 'mAh', points: 0,
                  voltage: [], dqdv: [], run_id: 11, label: '3번 충전',
                  voltage_step: 0.005, smoothing: 5, points_dropped: 40,
                  reason: 'only 1 samples move in voltage',
                },
              ],
            })
          : undefined,
      ),
    )
    renderSampleDetail()

    await userEvent.click(await screen.findByRole('button', { name: 'dQ/dV' }))
    // 그냥 빈 그래프면 고장으로 읽힌다.
    expect(await screen.findByText(/1개 곡선을 만들지 못했습니다/)).toBeInTheDocument()
  })

  it('dQ/dV 복사는 모드를 켜야 눌린다', async () => {
    installFetch(
      sampleDetailHandler((url) =>
        path(url) === '/api/samples/1/dqdv' ? dqdvBody() : undefined,
      ),
    )
    renderSampleDetail()

    // 꺼져 있을 때 눌러도 복사할 곡선이 없다 — 빈 것을 복사해 놓고 성공했다고
    // 하면 사람은 Origin 에서 알게 된다.
    expect(await screen.findByRole('button', { name: 'dQ/dV 복사' })).toBeDisabled()

    await userEvent.click(screen.getByRole('button', { name: 'dQ/dV' }))
    await waitFor(() =>
      expect(screen.getByRole('button', { name: 'dQ/dV 복사' })).toBeEnabled(),
    )
  })
})

// --- Origin 붙여넣기 -----------------------------------------------------------

describe('클립보드 복사', () => {
  function installClipboard() {
    const written: string[] = []
    Object.defineProperty(navigator, 'clipboard', {
      configurable: true,
      value: { writeText: (text: string) => (written.push(text), Promise.resolve()) },
    })
    Object.defineProperty(window, 'isSecureContext', { configurable: true, value: true })
    return written
  }

  it('사이클 표를 화면에 보이는 단위로 복사한다', async () => {
    const written = installClipboard()
    installFetch(sampleDetailHandler(() => undefined))
    renderSampleDetail()

    await userEvent.click(await screen.findByRole('button', { name: '사이클 복사' }))

    // 이름도 단위도 없이 숫자만 — 붙여 넣은 헤더는 Origin 에서 도로 잘라내야
    // 하는 두 줄이다.  이 픽스처의 용량은 5.25 mAh (활물질 질량이 없어 mAh 로
    // 떨어진다).
    expect(written[0]!.split('\n')).toEqual(['1\t5.25', '2\t5.25', '3\t5.25'])
    // 확인 표시는 눈에만 보이면 안 된다 — 접근성 이름도 같이 바뀐다.
    expect(await screen.findByRole('button', { name: '사이클 복사됨' })).toBeInTheDocument()
  })

  it('쿨롱효율은 따로 나온다 — 버튼 하나에 열 두 개', async () => {
    const written = installClipboard()
    installFetch(sampleDetailHandler(() => undefined))
    renderSampleDetail()

    await userEvent.click(await screen.findByRole('button', { name: '쿨롱효율 복사' }))
    expect(written[0]!.split('\n')[0]).toBe('1\t97.2')
  })

  it('둘을 한 그래프에 그리려면 세 열이 한 번에 나온다', async () => {
    // 따로 두 번 복사하면 사이클 번호를 사람이 맞춰야 한다.  용량 fade 에
    // 효율을 제2축으로 얹는 그림이 실제로 그리는 것이라, 그건 매번 하는 일이다.
    const written = installClipboard()
    installFetch(sampleDetailHandler(() => undefined))
    renderSampleDetail()

    await userEvent.click(await screen.findByRole('button', { name: '사이클과 쿨롱효율 복사' }))
    expect(written[0]!.split('\n')).toEqual(['1\t5.25\t97.2', '2\t5.25\t97.2', '3\t5.25\t97.2'])
    expect(
      await screen.findByRole('button', { name: '사이클과 쿨롱효율 복사됨' }),
    ).toBeInTheDocument()
  })

  it('복사할 것이 없으면 조용히 성공한 척하지 않는다', async () => {
    installClipboard()
    installFetch(
      sampleDetailHandler((url) =>
        path(url) === '/api/samples/1/cycles'
          ? {
              basis: 'mAh',
              basis_label: 'mAh',
              requested_basis: 'mAh',
              basis_fallback_reason: null,
              reference_cycle: 3,
              resolved_cell: CELL,
              cycles: [],
            }
          : undefined,
      ),
    )
    renderSampleDetail()

    await userEvent.click(await screen.findByRole('button', { name: '사이클 복사' }))
    expect(await screen.findByText('복사할 사이클 데이터가 없습니다')).toBeInTheDocument()
  })
})

// --- 숫자 없는 사이클 ---------------------------------------------------------
//
// 실측: multi-step CCCV 파일(260630_MJ1)에 방전이 한 번도 없었다.  사이클 표가
// 비고, 프로파일이 "그릴 데이터가 없습니다" 였다.  전부 맞는 말인데, 2.9 →
// 4.25 V 로 올라간 충전 곡선은 실제로 측정돼 있었고 볼 방법이 없었다.

describe('숫자 없는 사이클도 그리기', () => {
  const PARTIAL = {
    cycle: 1,
    run_id: 1,
    reason: 'no_discharge',
    has_charge: true,
    has_discharge: false,
  }

  /** 숫자 없는 사이클이 하나 있는 셀.  기본은 완료 사이클이 하나도 없는 것. */
  function chargeOnly(seen: string[], complete: ReturnType<typeof cycle>[] = []): Handler {
    return sampleDetailHandler((url) => {
      if (path(url) === '/api/samples/1/cycles') {
        return {
          basis: 'mAh',
          basis_label: 'mAh',
          requested_basis: 'mAh',
          basis_fallback_reason: null,
          reference_cycle: 3,
          resolved_cell: CELL,
          cycles: complete,
          partial_cycles: [complete.length ? { ...PARTIAL, cycle: complete.length + 1 } : PARTIAL],
        }
      }
      if (path(url) === '/api/samples/1/profile') {
        const search = new URL(url, 'http://x').searchParams
        seen.push(search.get('include_partial') ?? 'absent')
        return {
          basis: 'mAh',
          basis_label: 'mAh',
          requested_basis: 'mAh',
          resolved_cell: CELL,
          series:
            search.get('include_partial') === 'true'
              ? [
                  {
                    cycle: 1,
                    branch: 'charge',
                    basis: 'mAh',
                    points: 2,
                    capacity: [0, 1],
                    voltage: [2.9, 4.25],
                    run_id: 1,
                    label: 'x',
                    complete: false,
                    incomplete_reason: 'no_discharge',
                  },
                ]
              : [],
        }
      }
      return undefined
    })
  }

  it('그런 사이클이 있다는 것과 왜 비었는지를 화면이 말한다', async () => {
    installFetch(chargeOnly([]))
    renderSampleDetail()
    expect(
      await screen.findByRole('button', { name: /숫자 없는 사이클 1개도 그리기/ }),
    ).toBeInTheDocument()
    expect(screen.getByText(/1번 방전 없음/)).toBeInTheDocument()
  })

  it('완료 사이클이 있으면 기본은 꺼져 있다 — 그 사이에 낀 잘린 곡선은 용량이 떨어진 것으로 읽힌다', async () => {
    const seen: string[] = []
    installFetch(chargeOnly(seen, [cycle(1), cycle(2), cycle(3)]))
    renderSampleDetail()
    const button = await screen.findByRole('button', { name: /숫자 없는 사이클 1개도 그리기/ })
    expect(button).toHaveAttribute('aria-pressed', 'false')
    await waitFor(() => expect(seen.length).toBeGreaterThan(0))
    expect(seen.every((value) => value !== 'true')).toBe(true)

    await userEvent.click(button)
    await waitFor(() => expect(seen).toContain('true'))
  })

  /** 막 시작한 셀의 파일을 올리면 표도 그래프도 비어 있고, 표 자리에는 "이 셀에 .wrd
   *  파일을 올려 주세요" 가 떴다 — 방금 올린 사람에게는 "인식이 안 된다" 였다
   *  (랩 2026-12-28).  비교할 완료 사이클이 없으니 잘린 곡선이 오해를 살 일도 없다. */
  it('완료 사이클이 하나도 없으면 있는 곡선부터 보여 준다', async () => {
    const seen: string[] = []
    installFetch(chargeOnly(seen))
    renderSampleDetail()

    await waitFor(() => expect(seen).toContain('true'))
    const button = screen.getByRole('button', { name: /숫자 없는 사이클 1개도 그리기/ })
    expect(button).toHaveAttribute('aria-pressed', 'true')
    // 곡선 이름은 캔버스 안이라 jsdom 에서 못 본다 (범례는 곡선이 둘 이상일 때만
    // 그려진다).  대신 고른 것이 무엇인지 화면이 말하는지를 본다 — 숫자 줄이
    // 그냥 사라지면 방금 누른 것이 안 먹은 것으로 읽힌다.
    expect(
      await screen.findByText(/방전 없음 — 곡선은 그리지만 사이클 용량은 없습니다/),
    ).toBeInTheDocument()
    expect(screen.queryByText('고른 사이클이 없습니다')).toBeNull()

    await userEvent.click(button) // 끌 수도 있다
    expect(await screen.findByText('고른 사이클이 없습니다')).toBeInTheDocument()
  })

  it('올린 파일이 있는데 "파일을 올려 주세요" 라고 하지 않는다', async () => {
    installFetch(chargeOnly([]))
    renderSampleDetail()
    expect(await screen.findByText('아직 완료된 사이클이 없습니다')).toBeInTheDocument()
    expect(screen.getByText(/파일은 정상으로 읽었습니다/)).toBeInTheDocument()
    expect(screen.queryByText('사이클이 없습니다')).toBeNull()
  })

  it('파일은 있는데 사이클을 못 찾았으면 파일 칸을 보라고 한다', async () => {
    installFetch(sampleDetailHandler((url) => (path(url) === '/api/samples/1/cycles'
      ? { basis: 'mAh', basis_label: 'mAh', requested_basis: 'mAh', basis_fallback_reason: null,
          reference_cycle: 3, resolved_cell: CELL, cycles: [], partial_cycles: [] }
      : undefined)))
    renderSampleDetail()
    expect(await screen.findByText('올린 파일에서 사이클을 찾지 못했습니다')).toBeInTheDocument()
  })

  it('파일이 하나도 없으면 올리라고 한다', async () => {
    installFetch(sampleDetailHandler((url) => {
      if (path(url) === '/api/runs') return []
      return path(url) === '/api/samples/1/cycles'
        ? { basis: 'mAh', basis_label: 'mAh', requested_basis: 'mAh', basis_fallback_reason: null,
            reference_cycle: 3, resolved_cell: CELL, cycles: [], partial_cycles: [] }
        : undefined
    }))
    renderSampleDetail()
    expect(await screen.findByText('사이클이 없습니다')).toBeInTheDocument()
  })

  it('아직 화성 중인 셀에는 유지율이 무엇 대비인지 한국어로 말한다', async () => {
    installFetch(sampleDetailHandler((url) => (path(url) === '/api/samples/1/cycles'
      ? { basis: 'mAh', basis_label: 'mAh', requested_basis: 'mAh', basis_fallback_reason: null,
          reference_cycle: 4, reference_cycle_used: 2, reference_available: false,
          retention_note: 'cycle 4 is not in this record, so retention is measured from cycle 2',
          phases: { main_start: 4, reason: 'default', formation: [2], rest: [1] },
          resolved_cell: CELL, cycles: [cycle(2)] }
      : undefined)))
    renderSampleDetail()
    expect(await screen.findByText(
      '아직 메인 1번 (파일 4번)에 닿지 않아 유지율은 F1 (파일 2번) 대비입니다.')).toBeInTheDocument()
    expect(screen.queryByText(/is not in this record/)).toBeNull()
  })

  it('숫자 없는 사이클이 없으면 그 버튼도 없다', async () => {
    installFetch(sampleDetailHandler(() => undefined))
    renderSampleDetail()
    await screen.findByText('No_1_dry')
    expect(screen.queryByRole('button', { name: /숫자 없는 사이클/ })).toBeNull()
  })
})

// --- 시험 조건 ---------------------------------------------------------------

/** 그룹 하나와 그 밑의 소그룹 둘 (ADR 0025). */
const GROUPS = [
  { id: 1, name: '건식 시리즈', parent_id: null, parent_name: '', subgroup_count: 2,
    description: '', color: '', created_at: '2026-08-01T00:00:00',
    updated_at: '2026-08-01T00:00:00', sample_count: 2, run_count: 0 },
  { id: 2, name: '80wt%', parent_id: 1, parent_name: '건식 시리즈', subgroup_count: 0,
    description: '', color: '', created_at: '2026-08-01T00:00:00',
    updated_at: '2026-08-01T00:00:00', sample_count: 1, run_count: 0 },
  { id: 3, name: '70wt%', parent_id: 1, parent_name: '건식 시리즈', subgroup_count: 0,
    description: '', color: '', created_at: '2026-08-01T00:00:00',
    updated_at: '2026-08-01T00:00:00', sample_count: 1, run_count: 0 },
]

describe('시험 조건 입력', () => {
  it('라이브러리에서 비어 보이던 칸들을 여기서 채운다', async () => {
    const sent: Record<string, unknown>[] = []
    installFetch(
      sampleDetailHandler((url, init) => {
        if (path(url) === '/api/samples/1' && init?.method === 'PATCH') {
          sent.push(JSON.parse(String(init.body)))
          return sample({ process: 'dry', temperature_c: 60 })
        }
        return undefined
      }),
    )
    renderSampleDetail()

    await userEvent.type(await screen.findByLabelText(/^공정/), 'dry')
    await userEvent.type(screen.getByLabelText(/^온도/), '60')
    await userEvent.click(screen.getByRole('button', { name: '저장' }))

    await waitFor(() => expect(sent).toHaveLength(1))
    expect(sent[0]).toMatchObject({ process: 'dry', temperature_c: 60 })
  })

  it('이미 소그룹에 든 셀이면 그 두 칸이 채워져 나온다', async () => {
    // 셀은 한 노드만 가리키므로 (ADR 0025) 저장된 것은 소그룹 하나다.  위 칸에
    // 부모를 앉히지 않으면 소그룹에 든 셀이 "그룹 없음" 으로 보이고, 그 상태로
    // 저장을 누르면 정말로 떨어져 나간다.
    installFetch(
      sampleDetailHandler((url) => {
        if (path(url) === '/api/groups') return GROUPS
        if (path(url) === '/api/samples/1') return sample({ group_id: 2 })
        return undefined
      }),
    )
    renderSampleDetail()

    const top = await screen.findByRole('combobox', { name: '그룹' })
    await waitFor(() => expect((top as HTMLSelectElement).value).toBe('1'))
    expect((screen.getByRole('combobox', { name: '소그룹' }) as HTMLSelectElement).value)
      .toBe('2')
    // 아무것도 안 바꿨으면 저장할 것도 없다.  여기서 '저장' 이 켜져 있다면
    // 화면이 저장된 그룹과 다른 것을 들고 있다는 뜻이다.
    expect(screen.queryByRole('button', { name: '저장' })).toBeNull()
  })

  it('여기서 소그룹을 바꾸면 그 값이 저장된다', async () => {
    const sent: Record<string, unknown>[] = []
    installFetch(
      sampleDetailHandler((url, init) => {
        if (path(url) === '/api/groups') return GROUPS
        if (path(url) === '/api/samples/1' && init?.method === 'PATCH') {
          sent.push(JSON.parse(String(init.body)))
          return sample({ group_id: 3 })
        }
        if (path(url) === '/api/samples/1') return sample({ group_id: 2 })
        return undefined
      }),
    )
    renderSampleDetail()

    await waitFor(() => expect(
      (screen.getByRole('combobox', { name: '소그룹' }) as HTMLSelectElement).value).toBe('2'))
    await userEvent.selectOptions(screen.getByRole('combobox', { name: '소그룹' }), '3')
    await userEvent.click(screen.getByRole('button', { name: '저장' }))

    await waitFor(() => expect(sent).toHaveLength(1))
    expect(sent[0]).toEqual({ group_id: 3 })
  })

  it('그룹에서 빼는 것은 clear 다 — null 은 "안 보냄" 과 구별되지 않는다', async () => {
    const sent: Record<string, unknown>[] = []
    installFetch(
      sampleDetailHandler((url, init) => {
        if (path(url) === '/api/groups') return GROUPS
        if (path(url) === '/api/samples/1' && init?.method === 'PATCH') {
          sent.push(JSON.parse(String(init.body)))
          return sample()
        }
        if (path(url) === '/api/samples/1') return sample({ group_id: 2 })
        return undefined
      }),
    )
    renderSampleDetail()

    await waitFor(() => expect(
      (screen.getByRole('combobox', { name: '그룹' }) as HTMLSelectElement).value).toBe('1'))
    await userEvent.selectOptions(screen.getByRole('combobox', { name: '그룹' }), '')
    await userEvent.click(screen.getByRole('button', { name: '저장' }))

    await waitFor(() => expect(sent).toHaveLength(1))
    expect(sent[0]).toEqual({ clear: ['group_id'] })
  })

  it('스케줄이 말한 C-rate 를 옆에 적어 둔다 — 덮어쓴 것이 보여야 한다', async () => {
    installFetch(
      sampleDetailHandler((url) =>
        path(url) === '/api/runs'
          ? [
              run({
                schedule: {
                  c_rate: 0.2,
                  cycling_current_a: 0.002,
                  formation_current_a: 0.001,
                },
              }),
            ]
          : undefined,
      ),
    )
    renderSampleDetail()

    // 본 사이클은 그대로, 형성은 전류 비로 환산해서.
    expect(await screen.findByText('0.2C')).toBeInTheDocument()
    expect(screen.getByText('0.1C')).toBeInTheDocument()
  })

  it('비운 칸은 지우는 것이지 0 으로 두는 것이 아니다', async () => {
    const sent: Record<string, unknown>[] = []
    installFetch(
      sampleDetailHandler((url, init) => {
        if (path(url) === '/api/samples/1' && init?.method === 'PATCH') {
          sent.push(JSON.parse(String(init.body)))
          return sample()
        }
        if (path(url) === '/api/samples/1') return sample({ temperature_c: 60 })
        return undefined
      }),
    )
    renderSampleDetail()

    await userEvent.clear(await screen.findByLabelText(/^온도/))
    await userEvent.click(screen.getByRole('button', { name: '저장' }))

    await waitFor(() => expect(sent).toHaveLength(1))
    // 0 °C 는 실제 온도다.  빈 칸을 0 으로 보내면 영하 실험과 미입력이 같아진다.
    expect(sent[0]).toEqual({ clear: ['temperature_c'] })
  })
})
