/** Small presentational pieces shared across pages. */

import type { ReactNode } from 'react'
import { createPortal } from 'react-dom'

import { basisUnit, num } from '../lib/format'
import type { Basis, CellState, Component } from '../lib/types'

export function Card({
  title,
  actions,
  children,
  tight,
  padSmall,
}: {
  title?: ReactNode
  actions?: ReactNode
  children: ReactNode
  tight?: boolean
  padSmall?: boolean
}) {
  return (
    <section className="card">
      {(title || actions) && (
        <header>
          {title}
          <span className="spacer" />
          {actions}
        </header>
      )}
      <div className={tight ? 'body tight' : padSmall ? 'body pad-sm' : 'body'}>{children}</div>
    </section>
  )
}

/** Hairline-separated readout. Use for the numbers that answer the question. */
export function MetricBand({ children }: { children: ReactNode }) {
  return <div className="metric-band">{children}</div>
}

export function Metric({
  label,
  value,
  unit,
  note,
  muted,
  accent,
}: {
  label: string
  value: ReactNode
  unit?: string
  note?: ReactNode
  muted?: boolean
  accent?: boolean
}) {
  const className = ['value', muted ? 'muted' : '', accent ? 'accent' : '']
    .filter(Boolean)
    .join(' ')
  return (
    <div className="metric">
      <div className="label" title={label}>
        {label}
      </div>
      <div className={className}>
        <span>{value}</span>
        {unit ? <span className="unit">{unit}</span> : null}
      </div>
      {note ? <div className="note">{note}</div> : null}
    </div>
  )
}

export function CapacityMetric({
  label,
  value,
  basis,
  note,
  accent,
}: {
  label: string
  value: number | null | undefined
  basis: Basis
  note?: ReactNode
  accent?: boolean
}) {
  const missing = value === null || value === undefined
  return (
    <Metric
      label={label}
      value={num(value)}
      unit={missing ? undefined : basisUnit(basis)}
      note={note}
      muted={missing}
      accent={accent}
    />
  )
}

const STATE_TEXT: Record<CellState, string> = {
  running: '구동 중',
  finished: '사이클 종료',
  unknown: '상태 불명',
}

export function StateBadge({
  state,
  confidence,
  cycle,
  cycleText,
}: {
  state: CellState
  confidence?: string
  cycle?: number | null
  /** 진행 중인 사이클을 화면 번호로 ('98번째', 'F2') — 주면 `cycle` 대신 쓴다 (ADR 0049). */
  cycleText?: string
}) {
  return (
    <span
      className={`badge ${state}`}
      title={confidence ? `근거 신뢰도: ${confidence}` : undefined}
    >
      {state === 'running' ? <span className="pulse" /> : null}
      {STATE_TEXT[state]}
      {state === 'running' && cycle ? ` · ${cycleText ?? `${cycle}번째`} 진행` : ''}
    </span>
  )
}

const ROLE_COLORS: Record<string, string> = {
  active: 'var(--accent)',
  electrolyte: 'var(--pos)',
  conductive: 'var(--ink-3)',
  binder: 'var(--warn)',
  other: 'var(--ink-4)',
}

/** The electrode blend, one chip per component. Zeros stay, dimmed. */
export function CompositionChips({
  components,
  showZero = true,
}: {
  components: Component[]
  showZero?: boolean
}) {
  const shown = showZero ? components : components.filter((c) => c.wt_percent > 0)
  if (!shown.length) return <span className="faint tiny">조성 미입력</span>
  return (
    <div className="chip-row">
      {shown.map((component, index) => (
        <span
          key={`${component.name}-${index}`}
          className={[
            'chip',
            component.wt_percent <= 0 ? 'zero' : '',
            component.role === 'active' ? 'active' : '',
          ]
            .filter(Boolean)
            .join(' ')}
          title={component.role}
        >
          <span className="dot" style={{ background: ROLE_COLORS[component.role] ?? 'var(--ink-4)' }} />
          {component.name}
          <span className="pct">{component.wt_percent}</span>
        </span>
      ))}
    </div>
  )
}

export function Spinner({ label }: { label?: string }) {
  return (
    <span className="row small dim">
      <span className="spinner" />
      {label ?? '불러오는 중'}
    </span>
  )
}

/** Placeholder rows that keep the layout from jumping while data loads. */
export function TableSkeleton({ rows = 5, columns = 6 }: { rows?: number; columns?: number }) {
  return (
    <div style={{ padding: '12px 16px' }}>
      {Array.from({ length: rows }, (_, row) => (
        <div key={row} className="row" style={{ gap: 12, marginBottom: 9 }}>
          {Array.from({ length: columns }, (_, column) => (
            <div
              key={column}
              className="skeleton"
              style={{
                height: 12,
                flex: column === 0 ? 2 : 1,
                opacity: 1 - row * 0.13,
              }}
            />
          ))}
        </div>
      ))}
    </div>
  )
}

export function Alert({
  kind = 'info',
  children,
}: {
  kind?: 'info' | 'warn' | 'error'
  children: ReactNode
}) {
  return (
    <div className={`alert ${kind}`}>
      <span aria-hidden="true">{kind === 'error' ? '✕' : kind === 'warn' ? '!' : 'i'}</span>
      <span>{children}</span>
    </div>
  )
}

/** 창(모달) — 화면 맨 위에 뜨는 것.
 *
 *  **`document.body` 로 옮겨 그린다 (portal).**  `position: fixed` 는 화면
 *  기준처럼 보이지만, 조상 중에 `transform` · `filter` · `opacity < 1` 이
 *  하나라도 있으면 그 조상이 기준이 되고 쌓임 순서도 그 안에 갇힌다.  실제로
 *  그렇게 됐다: `.dim` 에 `opacity: 0.45` 가 들어가 있었고, 관계셀 칸이
 *  `<td class="text dim">` 이라 창이 반투명해진 채 표 머리 아래로 깔렸다
 *  (`z-index: 60` 이 `z-index: 1` 인 `thead th` 에 졌다).
 *
 *  그 규칙은 지웠지만, 창이 남의 DOM 안에 있는 한 같은 사고는 언제든 다시
 *  난다 — 표 칸이든 카드든 나중에 누가 `transform` 하나 얹으면 그만이다.
 *  `body` 로 올려 두면 조상이 아예 없다.
 */
export function Modal({
  label,
  className = '',
  onClose,
  children,
}: {
  /** 스크린리더가 읽을 창 이름.  표 안에서는 줄마다 달라야 한다. */
  label: string
  /** 창 폭 같은 것을 바꾸는 덧클래스 (`cell-picker`). */
  className?: string
  onClose: () => void
  children: ReactNode
}) {
  return createPortal(
    <div
      className="modal-backdrop"
      role="presentation"
      onClick={(event) => {
        // 창 안을 눌렀을 때는 닫지 않는다 -- 목록을 훑다 여백을 스치는 것이
        // 창을 닫는 동작이 되면 고른 것을 잃는다.
        if (event.target === event.currentTarget) onClose()
      }}
    >
      <div className={className ? `modal ${className}` : 'modal'}
           role="dialog" aria-modal="true" aria-label={label}>
        {children}
      </div>
    </div>,
    document.body,
  )
}

export function Empty({
  title,
  icon,
  children,
}: {
  title: string
  icon?: string
  children?: ReactNode
}) {
  return (
    <div className="empty">
      {icon ? <div className="icon">{icon}</div> : null}
      <div className="big">{title}</div>
      {children}
    </div>
  )
}

export function Field({
  label,
  hint,
  note,
  children,
}: {
  label: string
  hint?: string
  /** Read-only aside on the label row -- where a value could have come from.
   *
   * Text only, and deliberately not a button: `<label>` takes its control from
   * the first labelable descendant, so a button here would steal the label from
   * the input below it. */
  note?: ReactNode
  children: ReactNode
}) {
  return (
    // 설명을 `title` 로도 들려 준다.  거르개 줄처럼 좁은 자리에서는 이 설명이
    // 화면에서 접히기 때문이다 (`.filter-row .hint`) — 접힌 곳에서 이것이
    // 설명을 되찾는 유일한 길이다.  넓은 자리에서는 화면에 이미 있는 말을
    // 한 번 더 하는 것이라 해가 없다.
    <label className="field" title={hint ? `${label} · ${hint}` : undefined}>
      <span>
        {label}
        {hint ? <span className="hint"> · {hint}</span> : null}
        {note ? <span className="note">{note}</span> : null}
      </span>
      {children}
    </label>
  )
}

export function NumberField({
  label,
  hint,
  note,
  value,
  onChange,
  step = 'any',
  min,
  placeholder,
}: {
  label: string
  hint?: string
  note?: ReactNode
  value: number | null | undefined
  onChange: (value: number | null) => void
  step?: string | number
  min?: number
  placeholder?: string
}) {
  return (
    <Field label={label} hint={hint} note={note}>
      <input
        type="number"
        step={step}
        min={min}
        placeholder={placeholder}
        value={value ?? ''}
        onChange={(event) => {
          const raw = event.target.value
          onChange(raw === '' ? null : Number(raw))
        }}
      />
    </Field>
  )
}

/** Key/value list for dense metadata panels. */
export function KeyValues({ rows, cols = 1 }: {
  rows: [string, ReactNode][]
  /** 몇 갈래로 나눠 담을까.  기본 1 -- 좁은 카드에서는 한 줄에 하나가 읽기
   *  쉽다.  넓은 카드에서 그러면 이름과 값 사이가 화면 폭만큼 벌어져, 어느
   *  값이 어느 이름의 것인지 눈으로 잇기 어렵다. */
  cols?: 1 | 2
}) {
  return (
    <dl className={cols === 2 ? 'kv cols-2' : 'kv'}>
      {rows.map(([key, value]) => (
        <div key={key}>
          <span className="k">{key}</span>
          <span className="v">{value}</span>
        </div>
      ))}
    </dl>
  )
}

/** 휴지통.  currentColor 를 쓰므로 버튼의 색(위험이면 빨강)을 그대로 따른다. */
export function TrashIcon({ size = 15 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 16 16"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.4"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
    >
      <path d="M2.5 4h11" />
      <path d="M6 4V2.8c0-.44.36-.8.8-.8h2.4c.44 0 .8.36.8.8V4" />
      <path d="M12.4 4l-.5 8.4c-.04.62-.55 1.1-1.17 1.1H5.27c-.62 0-1.13-.48-1.17-1.1L3.6 4" />
      <path d="M6.6 6.9v3.7M9.4 6.9v3.7" />
    </svg>
  )
}
