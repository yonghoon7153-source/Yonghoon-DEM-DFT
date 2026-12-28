/** 대시보드의 폴더 — 상태 탭으로 걸러도 지난번 기억이 틀어지지 않는가 (ADR 0035). */

import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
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
import { api } from '../../lib/api'
import type { DashboardRow } from '../../lib/types'

const cell = (id: number, name: string, over: Partial<DashboardRow> = {}) => ({
  sample_id: id, sample_name: name, uploaded_at: '2026-12-01T00:00:00', group_id: null,
  cathode_type: '', c_rate: null, temperature_c: null, test_date: null, state: 'finished',
  state_confidence: 'high', in_progress_cycle: null, cycles_complete: 30, reported_cycle: 30,
  discharge_capacity: 200, discharge_capacity_mah: 5, retention_pct: 95, reference_cycle: 3,
  reference_available: true, initial_coulombic_efficiency: 88, knee_cycle: null,
  knee_method: null, basis: 'mAh/g', loading_mg_cm2: null, composition_label: '', trend: [],
  trend_first_cycle: null, trend_last_cycle: null, knee_trend_index: null, ...over,
}) as unknown as DashboardRow

function board(...rows: DashboardRow[]) {
  vi.spyOn(api, 'listGroups').mockResolvedValue([])
  vi.spyOn(api, 'activity').mockResolvedValue([])
  vi.spyOn(api, 'dashboard').mockResolvedValue(
    { basis: 'mAh/g', basis_label: 'mAh g⁻¹', rows } as never)
  return render(<MemoryRouter><Dashboard /></MemoryRouter>)
}

/** 폴더 줄에 붙은 것 전부 — `그룹 없음 · 2개+1`. */
const folder = async () =>
  (await screen.findByRole('button', { name: /그룹 없음/ })).closest('tr')!.textContent

beforeEach(() => window.localStorage.clear())
afterEach(() => {
  vi.restoreAllMocks()
  window.localStorage.clear()
})

it('상태 탭으로 걸러도 폴더는 "나갔다" 고 하지 않고, 다음에 열어도 "들어왔다" 고 하지 않는다', async () => {
  const cells = [cell(1, 'A', { state: 'running' }), cell(2, 'B')]
  const first = board(...cells)
  expect(await folder()).toBe('▾그룹 없음 · 2개')
  first.unmount()

  const second = board(...cells)
  await folder()
  await userEvent.click(screen.getByRole('button', { name: /^구동 중/ }))
  await waitFor(() => expect(screen.queryByRole('link', { name: 'B' })).toBeNull())
  expect(await folder()).toBe('▾그룹 없음 · 1개')
  second.unmount()

  board(...cells)
  expect(await folder()).toBe('▾그룹 없음 · 2개')
})
