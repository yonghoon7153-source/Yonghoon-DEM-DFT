/** 파일 번호 ↔ 화면 번호 (ADR 0049).
 *
 * API 는 사이클을 언제나 **파일 번호**로 말한다 — Smart Interface 화면이나
 * 원본 파일과 맞춰 볼 수 있어야 하기 때문이다.  사람은 **메인 번호**로 읽는다:
 * 화성 두 사이클이 앞에 붙은 셀의 파일 100번은 메인 98번이고, 1번이 휴지뿐인
 * 셀이면 메인 1번은 파일 4번이다.
 *
 * 둘을 오가는 일은 이 파일 한 곳에서만 한다.  화면마다 따로 빼고 더하면 언젠가
 * 한 곳이 1 을 덜 빼고, 그 화면만 한 사이클 어긋난 knee 를 말한다.
 *
 * `phases` 가 없으면 (갱신 전 서버, 셀에 붙지 않은 파일) 파일 번호를 그대로 쓴다.
 */

import { parseCycleSpec } from './format'
import type { CyclePhases, ReferenceReason } from './types'

type Phases = CyclePhases | null | undefined

export type CyclePhase = 'main' | 'formation' | 'rest'

export function cyclePhase(phases: Phases, cycle: number): CyclePhase {
  if (!phases || cycle >= phases.main_start) return 'main'
  return phases.rest.includes(cycle) ? 'rest' : 'formation'
}

/** 화면 번호: 메인은 '1' '2' …, 그 앞은 'F1' 'F2' … 와 '휴지'.
 *
 *  서버의 `cycle_label` 과 같은 규칙이다 — 표의 행은 서버가 붙인 것을 쓰고,
 *  knee 처럼 번호만 오는 것은 이것으로 붙인다. */
export function cycleLabel(phases: Phases, cycle: number): string {
  if (!phases) return String(cycle)
  const phase = cyclePhase(phases, cycle)
  if (phase === 'main') return String(cycle - phases.main_start + 1)
  if (phase === 'rest') return '휴지'
  const index = phases.formation.indexOf(cycle)
  // 판정이 못 본 화성 사이클(목록이 앞쪽만 읽은 경우)은 몇 번째인지 모른다.
  return index >= 0 ? `F${index + 1}` : 'F'
}

/** 문장 속 이름: '98번', 'F1', '휴지'. */
export function cycleName(phases: Phases, cycle: number): string {
  const label = cycleLabel(phases, cycle)
  return /^\d+$/.test(label) ? `${label}번` : label
}

/** 진행 중 표시용: '98번째', 'F2', '휴지'. */
export function cycleOrdinal(phases: Phases, cycle: number): string {
  const label = cycleLabel(phases, cycle)
  return /^\d+$/.test(label) ? `${label}번째` : label
}

/** 서버 문장 속 파일 번호 하나 → 화면 이름 (i18n 의 `CycleText`).
 *
 *  '유지율이 100번 사이클에서 …' 의 100 은 파일 번호다.  메인 번호로 읽는
 *  화면에서 그대로 두면 바로 옆 표·그래프와 두 사이클 어긋난 번호를 말한다.
 *  knee 처럼 소수로 오는 위치는 소수 자리를 지킨 채 옮긴다. */
export function cycleText(phases: Phases): (raw: string) => string {
  return (raw) => {
    const cycle = Number(raw)
    if (!phases || !Number.isFinite(cycle)) return `${raw}번`
    if (Number.isInteger(cycle)) return cycleName(phases, cycle)
    if (cycle < phases.main_start) return `파일 ${raw}번`
    const decimals = raw.split('.')[1]?.length ?? 0
    return `${(cycle - phases.main_start + 1).toFixed(decimals)}번`
  }
}

/** 화면 번호가 파일 번호와 다르면 파일 번호를 덧붙인다: '1번 (파일 4번)'. */
export function cycleNameWithFile(phases: Phases, cycle: number): string {
  const name = cycleName(phases, cycle)
  return cycleLabel(phases, cycle) === String(cycle) ? name : `${name} (파일 ${cycle}번)`
}

/** 그래프 가로축 — 메인 번호, 화성은 0 이하 (F1·F2 가 −1·0).
 *
 *  knee 처럼 소수인 사이클도 그대로 옮긴다: 축은 번호표가 아니라 위치다. */
export function cycleAxis(phases: Phases, cycle: number): number {
  return phases ? cycle - phases.main_start + 1 : cycle
}

/** 가로축의 위치를 화면 번호 글자로 — 정수는 그대로, 소수는 한 자리. */
export function axisNumber(phases: Phases, cycle: number | null | undefined): string {
  if (cycle === null || cycle === undefined || !Number.isFinite(cycle)) return '—'
  const x = cycleAxis(phases, cycle)
  return Number.isInteger(x) ? String(x) : x.toFixed(1)
}

/** 그래프 커서 팝업의 한 줄 — 가리키는 점의 파일 번호 (ADR 0049 §3).
 *
 *  가로축이 메인 번호라 Smart Interface 화면과 맞춰 보려면 파일 번호가 있어야
 *  한다.  번호가 같은 셀(메인 1번 = 파일 1번)이면 할 말이 없다. */
export function describeAxis(phases: Phases, x: number): string | null {
  if (!phases || !renumbers(phases) || !Number.isInteger(x)) return null
  const file = x + phases.main_start - 1
  if (file < 1) return null
  return x >= 1 ? `메인 ${x}번 · 파일 ${file}번` : `${cycleLabel(phases, file)} · 파일 ${file}번`
}

/** 화면 번호가 파일 번호와 다른 셀인가 — 표에 '파일 #' 열을 둘지 정한다. */
export function renumbers(phases: Phases): boolean {
  return !!phases && phases.main_start !== 1
}

/** 사람이 친 사이클 목록 → 파일 번호들 (사이클 고르기 칸).
 *
 *  `1, 50, 100` 은 메인 번호, `F1` 은 첫 화성, `휴지` 는 휴지 사이클,
 *  `1-20` 은 메인 범위, `F1-F2` 는 화성 범위, `all`·`전체` 는 전부다.
 *  `available` 에 없는 번호는 조용히 빠진다 — `parseCycleSpec` 과 같다. */
export function parseCycleLabels(spec: string, available: number[], phases: Phases): number[] {
  if (!phases) return parseCycleSpec(spec, available)
  const trimmed = spec.trim().toLowerCase()
  if (!trimmed || trimmed === 'all' || trimmed === '전체') return available
  const toFile = (prefix: string, digits: string): number | null => {
    const n = Number.parseInt(digits, 10)
    if (!Number.isFinite(n)) return null
    if (prefix === 'f') return n >= 1 ? (phases.formation[n - 1] ?? null) : null
    return phases.main_start + n - 1
  }
  const wanted = new Set<number>()
  for (const part of trimmed.split(',')) {
    const piece = part.replace(/\s+/g, '')
    if (!piece) continue
    if (piece === '휴지') {
      for (const cycle of phases.rest) wanted.add(cycle)
      continue
    }
    const range = /^(f?)(\d+)-(f?)(\d+)$/.exec(piece)
    if (range) {
      const from = toFile(range[1]!, range[2]!)
      const to = toFile(range[3]!, range[4]!)
      if (from !== null && to !== null) {
        for (let n = Math.min(from, to); n <= Math.max(from, to); n += 1) wanted.add(n)
      }
      continue
    }
    const single = /^(f?)(\d+)$/.exec(piece)
    if (single) {
      const file = toFile(single[1]!, single[2]!)
      if (file !== null) wanted.add(file)
    }
  }
  return available.filter((n) => wanted.has(n))
}

/** 파일 번호들 → 칸에 쓸 글자 (`parseCycleLabels` 가 다시 읽을 수 있는 꼴). */
export function formatCycleLabels(cycles: readonly number[], phases: Phases): string {
  return cycles.map((cycle) => cycleLabel(phases, cycle)).join(',')
}

const REASONS: Record<ReferenceReason, string> = {
  user: '직접 입력한 값',
  formationless: '스케줄에 화성이 없음',
  currents: '충전 전류로 화성을 셈',
  default: '화성을 2 사이클로 봄 (관례)',
}

/** 판정의 이유만 짧게. */
export function phaseReason(reason: ReferenceReason | undefined): string {
  return REASONS[reason ?? 'default'] ?? REASONS.default
}

function joined(cycles: readonly string[]): string {
  return cycles.length > 4
    ? `${cycles[0]}…${cycles[cycles.length - 1]}`
    : cycles.join('·')
}

/** 메인 1번이 어디서 왜 시작하는지 한 줄 (ADR 0049 §5).
 *
 *  예: '1번이 휴지뿐이라 건너뜀 · 화성 F1·F2 → 메인 1번 = 파일 4번 · 화성을 2 사이클로 봄 (관례)' */
export function phaseLine(phases: Phases): string {
  if (!phases) return ''
  const parts: string[] = []
  if (phases.rest.length) {
    parts.push(`${joined(phases.rest.map(String))}번이 휴지뿐이라 건너뜀`)
  }
  const formation = phases.formation.length
    ? `화성 ${joined(phases.formation.map((_, index) => `F${index + 1}`))}`
    : '화성 없음'
  parts.push(`${formation} → 메인 1번 = 파일 ${phases.main_start}번`)
  parts.push(phaseReason(phases.reason))
  return parts.join(' · ')
}
