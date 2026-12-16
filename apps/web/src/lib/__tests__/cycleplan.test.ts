/** 파일 번호 ↔ 화면 번호 (ADR 0049).
 *
 * 여기서 한 칸 어긋나면 예외가 아니라 그럴듯한 숫자로 나타난다: knee 가 한
 * 사이클 늦게 찍히고, "3번" 을 친 사람이 화성 사이클의 곡선을 본다.
 */

import { describe, expect, it } from 'vitest'

import {
  axisNumber,
  cycleAxis,
  cycleLabel,
  cycleName,
  cycleNameWithFile,
  cycleText,
  describeAxis,
  formatCycleLabels,
  parseCycleLabels,
  phaseLine,
  renumbers,
} from '../cycleplan'
import { ko } from '../i18n'
import type { CyclePhases } from '../types'

/** 랩 제안 (2026-12-16) 의 모양: 1번이 휴지뿐, 화성 2·3번, 메인 1번 = 파일 4번. */
const REST_FIRST: CyclePhases = { main_start: 4, reason: 'default', formation: [2, 3], rest: [1] }
const PLAIN: CyclePhases = { main_start: 3, reason: 'default', formation: [1, 2], rest: [] }
const FORMATIONLESS: CyclePhases = { main_start: 1, reason: 'formationless', formation: [], rest: [] }
const FILES = [1, 2, 3, 4, 5, 6, 7, 8, 9]

describe('화면 번호', () => {
  it('휴지 · F1 · F2 · 1 · 2 로 읽는다', () => {
    expect([1, 2, 3, 4, 5].map((c) => cycleLabel(REST_FIRST, c))).toEqual(
      ['휴지', 'F1', 'F2', '1', '2'])
  })

  it('판정이 없으면 파일 번호 그대로다 (옛 서버)', () => {
    expect(cycleLabel(undefined, 7)).toBe('7')
    expect(cycleName(null, 7)).toBe('7번')
    expect(cycleAxis(undefined, 7)).toBe(7)
  })

  it('문장 속 이름은 메인에만 "번" 을 붙인다', () => {
    expect(cycleName(REST_FIRST, 4)).toBe('1번')
    expect(cycleName(REST_FIRST, 2)).toBe('F1')
    expect(cycleNameWithFile(REST_FIRST, 4)).toBe('1번 (파일 4번)')
    // 번호가 같으면 덧붙이지 않는다.
    expect(cycleNameWithFile(FORMATIONLESS, 4)).toBe('4번')
  })

  it('그래프 축은 메인 번호, 화성은 0 이하 — knee 의 소수도 같이 옮긴다', () => {
    expect([2, 3, 4, 5].map((c) => cycleAxis(REST_FIRST, c))).toEqual([-1, 0, 1, 2])
    expect(cycleAxis(PLAIN, 117.5)).toBe(115.5)
    expect(axisNumber(PLAIN, 117.5)).toBe('115.5')
    expect(axisNumber(PLAIN, 120)).toBe('118')
    expect(axisNumber(PLAIN, null)).toBe('—')
  })

  it('그래프 팝업은 가리킨 점의 파일 번호를 말한다', () => {
    expect(describeAxis(REST_FIRST, 1)).toBe('메인 1번 · 파일 4번')
    expect(describeAxis(REST_FIRST, -1)).toBe('F1 · 파일 2번')
    expect(describeAxis(REST_FIRST, 2.5)).toBeNull()
    expect(describeAxis(FORMATIONLESS, 3)).toBeNull()
  })

  it('메인 1번이 파일 1번이면 따로 적을 파일 번호가 없다', () => {
    expect(renumbers(FORMATIONLESS)).toBe(false)
    expect(renumbers(PLAIN)).toBe(true)
    expect(renumbers(undefined)).toBe(false)
  })
})

describe('사이클 고르기 칸', () => {
  it('숫자는 메인 번호다 — "1" 은 파일 4번', () => {
    expect(parseCycleLabels('1', FILES, REST_FIRST)).toEqual([4])
    expect(parseCycleLabels('1, 3', FILES, REST_FIRST)).toEqual([4, 6])
  })

  it('F1 은 첫 화성, 휴지는 휴지 사이클', () => {
    expect(parseCycleLabels('F1', FILES, REST_FIRST)).toEqual([2])
    expect(parseCycleLabels('f2,휴지', FILES, REST_FIRST)).toEqual([1, 3])
  })

  it('범위는 메인끼리도, 화성에서 메인까지도 된다', () => {
    expect(parseCycleLabels('1-3', FILES, REST_FIRST)).toEqual([4, 5, 6])
    expect(parseCycleLabels('F1-2', FILES, REST_FIRST)).toEqual([2, 3, 4, 5])
  })

  it('없는 번호는 빠지고, 없는 화성 번호는 아무것도 고르지 않는다', () => {
    expect(parseCycleLabels('99', FILES, REST_FIRST)).toEqual([])
    expect(parseCycleLabels('F3', FILES, REST_FIRST)).toEqual([])
  })

  it('all 과 전체는 전부다', () => {
    expect(parseCycleLabels('all', FILES, REST_FIRST)).toEqual(FILES)
    expect(parseCycleLabels('전체', FILES, REST_FIRST)).toEqual(FILES)
  })

  it('쓴 글자를 다시 읽으면 같은 사이클이다', () => {
    const picks = [1, 2, 4, 9]
    const text = formatCycleLabels(picks, REST_FIRST)
    expect(text).toBe('휴지,F1,1,6')
    expect(parseCycleLabels(text, FILES, REST_FIRST)).toEqual(picks)
  })

  it('판정이 없으면 예전 문법 그대로 파일 번호다', () => {
    expect(parseCycleLabels('1,3-4', FILES, undefined)).toEqual([1, 3, 4])
  })
})

describe('메인 1번 한 줄', () => {
  it('휴지를 건너뛴 것, 화성, 파일 번호, 이유를 함께 말한다', () => {
    expect(phaseLine(REST_FIRST)).toBe(
      '1번이 휴지뿐이라 건너뜀 · 화성 F1·F2 → 메인 1번 = 파일 4번 · 화성을 2 사이클로 봄 (관례)')
  })

  it('화성이 없으면 없다고 말한다', () => {
    expect(phaseLine(FORMATIONLESS)).toBe('화성 없음 → 메인 1번 = 파일 1번 · 스케줄에 화성이 없음')
  })

  it('화성이 길면 줄인다', () => {
    const long: CyclePhases = { main_start: 8, reason: 'user', formation: [1, 2, 3, 4, 5, 6, 7], rest: [] }
    expect(phaseLine(long)).toBe('화성 F1…F7 → 메인 1번 = 파일 8번 · 직접 입력한 값')
  })
})

describe('서버 문장 속 번호', () => {
  // 서버는 '유지율이 31번 사이클에서 …' 처럼 파일 번호로 말한다.  옆의 표와
  // 그래프는 메인 번호이니, 문장도 같은 번호로 불러야 한 카드가 한 번호로 말한다.
  it('파일 번호를 화면 이름으로 부른다', () => {
    const said = cycleText(REST_FIRST)
    expect(said('31')).toBe('28번')
    expect(said('4')).toBe('1번')
    expect(said('2')).toBe('F1')
    expect(said('1')).toBe('휴지')
  })

  it('knee 처럼 소수인 위치는 소수 자리를 지킨 채 옮긴다', () => {
    expect(cycleText(REST_FIRST)('36.1')).toBe('33.1번')
    expect(cycleText(PLAIN)('36.10')).toBe('34.10번')
  })

  it('판정이 없거나 번호를 안 바꾸는 셀은 파일 번호 그대로다', () => {
    expect(cycleText(undefined)('31')).toBe('31번')
    expect(cycleText(FORMATIONLESS)('31')).toBe('31번')
  })

  it('번역과 맞물리면 문장 속 번호가 메인 번호가 된다', () => {
    expect(ko.retentionNote('cycle 31 vs cycle 4', cycleText(REST_FIRST))).toBe(
      '28번 사이클 vs 기준 1번 사이클')
    expect(ko.evidence('cycle 3 is cut off mid-step', cycleText(REST_FIRST))).toBe(
      'F2 사이클이 스텝 도중에 잘렸습니다')
  })
})
