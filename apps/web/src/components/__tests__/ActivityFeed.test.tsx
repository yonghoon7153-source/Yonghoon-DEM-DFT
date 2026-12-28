/** 최근 활동 — 다시 올린 파일이 제 이름으로 뜨는가 (ADR 0012). */

import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, expect, it, vi } from 'vitest'

import { api } from '../../lib/api'
import type { Activity } from '../../lib/types'
import { ActivityFeed } from '../ActivityFeed'

const line = (over: Partial<Activity>): Activity => ({
  id: 1, at: '2026-12-28T01:00:00', actor: '안혁주', action: 'update', entity: 'run',
  entity_id: 545, label: 'MFcell14_059.wrd', fields: [], ...over,
})

async function lines(...rows: Activity[]): Promise<string[]> {
  vi.spyOn(api, 'activity').mockResolvedValue(rows)
  render(<MemoryRouter><ActivityFeed /></MemoryRouter>)
  await screen.findAllByRole('listitem')
  return screen.getAllByRole('listitem').map((item) => item.textContent ?? '')
}

afterEach(() => vi.restoreAllMocks())

it('똑같은 파일을 다시 올린 것은 "수정" 이 아니라 "다시 올림" 이다', async () => {
  const [again, edited] = await lines(
    line({ id: 2, fields: ['reuploaded_at'] }),
    line({ id: 1, fields: ['cycle_offset'] }),
  )
  expect(again).toContain('다시 올림MFcell14_059.wrd')
  // 열 이름이 새어 나오면 안 된다 — 사람이 고친 값이 아니다.
  expect(again).not.toMatch(/수정|reuploaded_at|·\s*안혁주 ·.*·/)
  expect(edited).toContain('수정MFcell14_059.wrd · 사이클 오프셋')
})

it('다시 올리면서 셀에 붙은 것은 둘 다 말한다', async () => {
  const [row] = await lines(line({ fields: ['reuploaded_at', 'sample_id'] }))
  expect(row).toContain('다시 올림MFcell14_059.wrd · 셀')
})
