/** 화면마다의 폴더 — 거른 것을 넘기는가, 파일이 또 올라온 셀을 말하는가 (ADR 0035).
 *
 *  세는 규칙은 `FolderTree.test.tsx` 가 본다.  여기서는 화면이 그 규칙에 **맞는 것을
 *  넘기는지**만 본다: 규칙이 옳아도 화면이 안 넘기면 표시는 조용히 안 뜬다. */

import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import type { ReactElement } from 'react'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'

vi.hoisted(() => {
  const media = (query: string) => ({
    matches: false, media: query, onchange: null,
    addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {},
    dispatchEvent: () => false,
  })
  globalThis.matchMedia = globalThis.matchMedia ?? (media as never)
})

import { Dashboard } from '../Dashboard'
import { EisDashboard } from '../EisDashboard'
import { GittDashboard } from '../GittDashboard'
import { Library } from '../Library'
import { api } from '../../lib/api'

/** 네 화면이 보내 받는 줄을 한 번에 채운다 — 화면마다 읽는 칸이 달라서 넉넉히 둔다. */
const row = (id: number, name: string, over: object = {}) => ({
  id, sample_id: id, name, sample_name: `셀 ${name}`, attached: true, spectrum_id: id,
  gitt_id: id, uploaded_at: '2026-12-01T00:00:00', group_id: null, group_name: '',
  group_parent_name: '', owner: '', created_by: '', purposes: [], missing: [], kind: '',
  cell_config: '', spectra: 1, scans: 0, fitted: 0, last_circuit: '', records: 1, pulses: 1,
  ready: 0, cathode_type: '', c_rate: null, temperature_c: null, test_date: null,
  state: 'finished', state_confidence: 'high', in_progress_cycle: null, cycles_complete: 30,
  reported_cycle: 30, discharge_capacity: 200, discharge_capacity_mah: 5, retention_pct: 95,
  reference_cycle: 3, reference_available: true, initial_coulombic_efficiency: 88,
  knee_cycle: null, knee_method: null, basis: 'mAh/g', loading_mg_cm2: null,
  composition_label: '', trend: [], trend_first_cycle: null, trend_last_cycle: null,
  knee_trend_index: null, resolved_cell: {}, run_count: 1, cycle_count: 30, ...over,
})

function show(page: ReactElement, rows: object[]) {
  vi.spyOn(api, 'listGroups').mockResolvedValue([])
  vi.spyOn(api, 'activity').mockResolvedValue([])
  vi.spyOn(api, 'facets').mockResolvedValue(
    { cathode_type: [], process: [], c_rate: [], temperature_c: [], bases: [] } as never)
  vi.spyOn(api, 'dashboard').mockResolvedValue(
    { basis: 'mAh/g', basis_label: 'mAh g⁻¹', rows } as never)
  vi.spyOn(api, 'eisDashboard').mockResolvedValue({ rows, unattached: 0 } as never)
  vi.spyOn(api, 'gittDashboard').mockResolvedValue({ rows, unattached: 0 } as never)
  vi.spyOn(api, 'listSamples').mockResolvedValue(rows as never)
  return render(<MemoryRouter>{page}</MemoryRouter>)
}

/** 폴더 줄에 붙은 것 전부 — `▾그룹 없음 · 2개+1`. */
const folder = async () =>
  (await screen.findByRole('button', { name: /그룹 없음/ })).closest('tr')!.textContent

beforeEach(() => window.localStorage.clear())
afterEach(() => {
  vi.restoreAllMocks()
  window.localStorage.clear()
})

it('상태 탭으로 걸러도 폴더는 "나갔다" 고 하지 않고, 다음에 열어도 "들어왔다" 고 하지 않는다', async () => {
  const cells = [row(1, 'A', { state: 'running' }), row(2, 'B')]
  const first = show(<Dashboard />, cells)
  expect(await folder()).toBe('▾그룹 없음 · 2개')
  first.unmount()

  const second = show(<Dashboard />, cells)
  await folder()
  await userEvent.click(screen.getByRole('button', { name: /^구동 중/ }))
  await waitFor(() => expect(screen.queryByRole('link', { name: '셀 B' })).toBeNull())
  expect(await folder()).toBe('▾그룹 없음 · 1개')
  second.unmount()

  show(<Dashboard />, cells)
  expect(await folder()).toBe('▾그룹 없음 · 2개')
})

it.each<[string, ReactElement, string]>([
  ['대시보드', <Dashboard />, '셀 '],
  ['셀 라이브러리', <Library />, ''],
  ['EIS 대시보드', <EisDashboard />, ''],
  ['GITT 대시보드', <GittDashboard />, ''],
])('%s: 있던 셀에 파일이 또 올라오면 폴더와 그 줄이 말한다', async (_name, page, prefix) => {
  show(page, [row(1, 'A'), row(2, 'B')]).unmount()
  // 답이 오기 전에 내려간 화면은 아무것도 기억하지 않는다 — 본 적이 없으니까.
  const first = show(page, [row(1, 'A'), row(2, 'B')])
  expect(await folder()).toBe('▾그룹 없음 · 2개')
  first.unmount()

  show(page, [row(1, 'A', { uploaded_at: '2026-12-02T00:00:00' }), row(2, 'B')])
  expect(await folder()).toBe('▾그룹 없음 · 2개갱신 1')
  const cell = (name: string) =>
    screen.getByRole('link', { name: prefix + name }).closest('td')!.textContent
  expect(cell('A')).toContain('갱신')
  expect(cell('B')).not.toContain('갱신')
})
