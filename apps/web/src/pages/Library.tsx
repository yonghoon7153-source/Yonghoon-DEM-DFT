/** The cell library: filter by date, cathode, process, C-rate; manage groups. */

import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'

import { DeleteSampleButton } from '../components/DeleteSample'
import { FolderRow, FreshMark, useFolders } from '../components/FolderTree'
import { GroupFilterFields, groupPath, useGroupChoice } from '../components/GroupFilter'
import {
  BucketRow, GroupByControl, type GroupKey, bucketize, validGroupKey,
} from '../components/LibraryGroups'
import { Alert, Card, Empty, Field, Spinner, TrashIcon } from '../components/ui'
import { api } from '../lib/api'
import { num } from '../lib/format'
import { useAsync, useDebounced, useStickyState } from '../lib/hooks'
import type { Group, Sample } from '../lib/types'

export function Library() {
  const [search, setSearch] = useState('')
  const [cathode, setCathode] = useState('')
  const [process, setProcess] = useState('')
  const [dateFrom, setDateFrom] = useState('')
  const [dateTo, setDateTo] = useState('')
  // 목록을 다시 읽게 하는 토큰.  셀을 새로 만들 때도, 지울 때도 뒤집는다 —
  // 지우고 나서 목록이 그대로면 사라진 셀이 계속 보이고, 눌러 보면 404 다.
  const [reloadKey, bumpReload] = useState(false)
  // **기본이 '그룹' 이다.**  묶는 것이 이 화면의 첫 모습이어야 한다 — 폴더가
  // 다 접혀 있으므로 (ADR 0035) 그것이 곧 요약이고, `없음` 으로 시작하면 셀
  // 마흔일곱 줄이 먼저 쏟아진 뒤 사람이 매번 `그룹` 을 눌러야 한다.
  // 열쇠를 바꾼 것은 기본값이 뒤집혀서다: 옛 열쇠에 남은 `none` 은 "안 골랐다"
  // 가 아니라 "골라서 없음" 으로 읽히고, 그러면 새 기본이 영영 안 온다.
  const [groupBy, setGroupBy] = useStickyState<GroupKey>('bml.libraryGroupBy.v2', 'group')
  // 작성자도 같은 자리에서 거른다.  서버에 보내면 고른 순간 선택지가 그 하나로
  // 줄어서 다른 사람 것으로 옮겨 갈 수가 없다.
  const [owner, setOwner] = useState('')

  const debouncedSearch = useDebounced(search)
  const group = useGroupChoice(reloadKey)
  const facets = useAsync(() => api.facets(), [], { live: true })
  const samples = useAsync(
    () =>
      api.listSamples({
        search: debouncedSearch,
        group_id: group.effective,
        cathode_type: cathode,
        process,
        date_from: dateFrom,
        date_to: dateTo,
      }),
    [debouncedSearch, group.effective, cathode, process, dateFrom, dateTo, reloadKey],
  )

  // 브라우저에 남아 있던 옛 선택('이름 묶음')을 걸러 낸다.  없어진 값이 그대로
  // 살아 있으면 묶기 줄에 아무 버튼도 안 켜지고, 표는 이유 없이 한 덩어리가
  // 된다 -- 화면은 멀쩡해 보이는데 아무도 그렇게 고른 적이 없다.
  const groupKey = validGroupKey(groupBy)

  const owners = useMemo(() => {
    const seen = new Set<string>()
    for (const item of samples.data ?? []) {
      if (item.created_by) seen.add(item.created_by)
    }
    return [...seen].sort((a, b) => a.localeCompare(b, 'ko'))
  }, [samples.data])

  const shown = useMemo(
    () => (samples.data ?? []).filter((item) => !owner || item.created_by === owner),
    [samples.data, owner],
  )

  return (
    <main className="page">
      <div className="page-head">
        <div>
          <h1>셀 라이브러리</h1>
          <div className="sub">
            날짜·양극재·공정·C-rate 로 좁혀 보고, 그룹으로 묶어 비교합니다.
          </div>
        </div>
        <span className="spacer" />
        <NewSampleButton groups={group.groups} onCreated={() => bumpReload((v) => !v)} />
      </div>

      <div className="split">
        <div className="col" style={{ gap: 14 }}>
          <Card title="필터" tight>
            <div className="grid cols-3" style={{ padding: 12, gap: 10 }}>
              <Field label="검색" hint="이름·양극재·메모">
                <input
                  type="text"
                  value={search}
                  onChange={(event) => setSearch(event.target.value)}
                  placeholder="No_1_dry…"
                />
              </Field>
              <Field label="작성자" hint="누가 올린 셀인가">
                <select
                  aria-label="작성자"
                  value={owner}
                  onChange={(event) => setOwner(event.target.value)}
                >
                  <option value="">전체</option>
                  {owners.map((value) => (
                    <option key={value} value={value}>
                      {value}
                    </option>
                  ))}
                </select>
              </Field>
              <GroupFilterFields pick={group} />
              <Field label="양극재">
                <select value={cathode} onChange={(event) => setCathode(event.target.value)}>
                  <option value="">전체</option>
                  {facets.data?.cathode_type.map((value) => (
                    <option key={value} value={value}>
                      {value}
                    </option>
                  ))}
                </select>
              </Field>
              <Field label="공정">
                <select value={process} onChange={(event) => setProcess(event.target.value)}>
                  <option value="">전체</option>
                  {facets.data?.process.map((value) => (
                    <option key={value} value={value}>
                      {value}
                    </option>
                  ))}
                </select>
              </Field>
              <Field label="시작일">
                <input
                  type="date"
                  value={dateFrom}
                  onChange={(event) => setDateFrom(event.target.value)}
                />
              </Field>
              <Field label="종료일">
                <input
                  type="date"
                  value={dateTo}
                  onChange={(event) => setDateTo(event.target.value)}
                />
              </Field>
            </div>
          </Card>

          <Card
            title={`셀 ${shown.length}개`}
            actions={
              <GroupByControl value={groupKey} onChange={setGroupBy} />
            }
            tight
          >
            {samples.error ? (
              <div style={{ padding: 14 }}>
                <Alert kind="error">{samples.error}</Alert>
              </div>
            ) : samples.loading && !samples.data ? (
              <div style={{ padding: 20 }}>
                <Spinner />
              </div>
            ) : shown.length ? (
              <SampleTable
                samples={shown}
                groupBy={groupKey}
                filtered={group.effective !== null
                  || [debouncedSearch, owner, cathode, process, dateFrom, dateTo].some(Boolean)}
                onDeleted={() => bumpReload((v) => !v)}
              />
            ) : (
              <Empty title="조건에 맞는 셀이 없습니다">
                필터를 넓히거나 <Link to="/upload">파일을 올려</Link> 주세요.
              </Empty>
            )}
          </Card>
        </div>

        <Card title="그룹">
          <GroupManager onChanged={() => bumpReload((v) => !v)} />
        </Card>
      </div>
    </main>
  )
}

/** 이 셀이 어느 묶음에 속하는가.  "" 는 값이 없다는 뜻이고, 그 묶음은 맨
 *  아래로 내린다 — 비어 있는 것이 목록의 첫인상이 되면 안 된다. */
function bucketOf(sample: Sample, key: GroupKey): string {
  switch (key) {
    case 'owner': return sample.created_by ?? ''
    case 'cathode': return sample.cathode_detail || sample.cathode_type || ''
    case 'process': return sample.process || ''
    case 'temperature':
      return sample.temperature_c === null ? '' : `${sample.temperature_c}°C`
    default: return ''
  }
}

/** 셀을 폴더 자리로 (ADR 0035).  `Sample` 과 대시보드 줄이 열 이름만 다르다. */
const placeSample = (sample: Sample) => ({
  id: sample.id,
  groupId: sample.group_id,
  groupName: sample.group_name ?? '',
  groupParentName: sample.group_parent_name ?? '',
  stamp: sample.uploaded_at,
})

function SampleTable({
  samples,
  groupBy,
  filtered,
  onDeleted,
}: {
  samples: Sample[]
  groupBy: GroupKey
  filtered: boolean
  onDeleted: () => void
}) {
  // 실패는 표 바깥에 한 번만 그린다.  행 안에 끼우면 열이 밀리고, 묶은 표에서는
  // 구분 줄까지 함께 밀린다.
  const [deleteError, setDeleteError] = useState<string | null>(null)
  // 그룹으로 묶을 때만 폴더다 (ADR 0035).  나머지 묶음(작성자·양극재·공정·
  // 온도)은 값이지 자리가 아니라, 접을 트리가 없다 — 소그룹이 없으므로
  // 접었다 펴도 얻는 것이 없고, 폴더 모양만 흉내 내면 그룹 트리와 헷갈린다.
  const folders = useFolders('library', samples, placeSample, filtered)

  const sections = useMemo(
    () => bucketize(samples, groupBy, bucketOf), [samples, groupBy])

  const row = (sample: Sample) => (
    <SampleRow
      key={sample.id}
      sample={sample}
      fresh={folders.refreshed(sample)}
      onDeleted={onDeleted}
      onError={setDeleteError}
    />
  )
  const failure = deleteError ? (
    <div style={{ padding: '10px 14px 0' }}>
      <Alert kind="error">{deleteError}</Alert>
    </div>
  ) : null

  if (groupBy === 'group') {
    return (
      <div className="table-wrap pin-first" style={{ maxHeight: 'none' }}>
        <table>
          <SampleHead />
          {folders.folders.filter(folders.isVisible).map((folder) => (
            <tbody key={folder.key}>
              <FolderRow folder={folder} view={folders} columns={COLUMN_COUNT} />
              {folders.isFolded(folder.key) ? null : folder.items.map(row)}
            </tbody>
          ))}
        </table>
        {failure}
      </div>
    )
  }

  if (sections) {
    return (
      <div className="table-wrap pin-first" style={{ maxHeight: 'none' }}>
        <table>
          <SampleHead />
          {sections.map(([key, rows]) => (
            <tbody key={key || '(none)'}>
              <BucketRow label={key} count={rows.length} columns={COLUMN_COUNT} />
              {rows.map(row)}
            </tbody>
          ))}
        </table>
        {failure}
      </div>
    )
  }

  return (
    <div className="table-wrap pin-first" style={{ maxHeight: 'none' }}>
      <table>
        <SampleHead />
        <tbody>{samples.map(row)}</tbody>
      </table>
      {failure}
    </div>
  )
}

/** 표의 머리.  묶은 표와 안 묶은 표가 같은 열을 쓰도록 한 곳에만 적는다 —
 *  둘로 갈라 두면 열을 하나 추가할 때 한쪽만 고치게 되고, 그러면 묶기를 켰을
 *  때만 헤더와 데이터가 한 칸씩 밀린다. */
function SampleHead() {
  return (
    <thead>
      <tr>
        <th>셀</th>
        {/* 누가 올렸나.  한 서버를 여럿이 쓰면 이것이 첫 번째 거르개다. */}
        <th style={{ textAlign: 'left' }}>작성자</th>
        {/* 그룹이 소그룹이면 "부모 · 자식" 으로 (ADR 0025).  자식 이름만 쓰면
            '80wt%' 같은 이름이 여러 실험에 있어 어느 것인지 알 수 없다. */}
        <th style={{ textAlign: 'left' }}>그룹</th>
        <th>날짜</th>
        <th style={{ textAlign: 'left' }}>양극재</th>
        <th style={{ textAlign: 'left' }}>공정</th>
        <th style={{ textAlign: 'left' }}>조성</th>
        <th>활물질 (mg)</th>
        <th>면적 (cm²)</th>
        <th>로딩 (mg/cm²)</th>
        {/* 형성과 본 사이클은 다른 실험 조건이다.  한 칸에 하나만 보이면
            "0.1C 로 돌린 셀" 이 형성 0.1C 인지 본 사이클 0.1C 인지 알 수 없고,
            둘은 전혀 다른 시험이다. */}
        <th>C-rate (형성/본)</th>
        <th>온도</th>
        <th>파일</th>
        <th>사이클</th>
        {/* 임피던스가 있다/없다조차 이 표에서는 안 보였다.  저항 하나가
            붙으면 셀끼리 바로 견줄 수 있고, 비어 있는 것도 뜻이 된다. */}
        <th>임피던스 (Ω)</th>
      </tr>
    </thead>
  )
}

/** 구분 줄이 걸치는 칸 수.  SampleHead 의 <th> 개수와 같아야 한다. */
const COLUMN_COUNT = 15

function SampleRow({
  sample,
  fresh,
  onDeleted,
  onError,
}: {
  sample: Sample
  /** 지난번에 본 뒤로 파일이 또 올라왔는가. */
  fresh: boolean
  onDeleted: () => void
  onError: (message: string | null) => void
}) {
  const cell = sample.resolved_cell
  return (
    <tr>
      <td className="text">
        {/* 지우기를 **이름 앞**에 둔다.  꼬리 열이던 것을 없애면 표가 한 칸
            좁아지고, 그만큼 가로 스크롤이 줄어든다 — 값을 보려고 옆으로 미는
            것이 이 표들의 가장 큰 불편이었다.  붙박이 첫 열(`pin-first`) 안이라
            옆으로 밀어도 늘 손이 닿는다. */}
        <DeleteSampleButton
          sampleId={sample.id}
          sampleName={sample.name}
          onDeleted={onDeleted}
          onError={onError}
        />
        <Link to={`/samples/${sample.id}`}>{sample.name}</Link>
        <FreshMark on={fresh} />
      </td>
      <td className="text dim">{sample.created_by || '—'}</td>
      <td className="text dim">
        {groupPath(sample.group_name, sample.group_parent_name) || '—'}
      </td>
      <td>{sample.test_date ?? '—'}</td>
      <td className="text dim">{sample.cathode_detail || sample.cathode_type || '—'}</td>
      <td className="text dim">{sample.process || '—'}</td>
      <td className="text dim tiny">{cell.composition_compact_label || '—'}</td>
      <td>{cell.active_mass_g ? num(cell.active_mass_g * 1000) : '—'}</td>
      <td>{num(cell.area_cm2)}</td>
      <td>{num(cell.loading_mg_cm2, 3)}</td>
      <td className="nowrap">
        {sample.c_rate || sample.c_rate_formation ? (
          <>
            <span className={sample.c_rate_formation ? '' : 'faint'}>
              {sample.c_rate_formation ? `${sample.c_rate_formation}C` : '—'}
            </span>
            <span className="faint"> / </span>
            <span className={sample.c_rate ? '' : 'faint'}>
              {sample.c_rate ? `${sample.c_rate}C` : '—'}
            </span>
          </>
        ) : (
          '—'
        )}
      </td>
      <td>{sample.temperature_c !== null ? `${sample.temperature_c}°C` : '—'}</td>
      <td>{sample.run_count}</td>
      <td>{sample.cycle_count}</td>
      {/* 셋을 가른다: 안 쟀다(—) · 쟀는데 안 맞췄다(N개 · 안 맞춤) · 맞췄다(값).
          가운데를 '—' 로 뭉뚱그리면 다음에 할 일이 안 보인다. */}
      <td className={sample.impedance_ohm != null ? 'headline' : 'dim'}>
        {sample.impedance_ohm != null
          ? num(sample.impedance_ohm, 4)
          : sample.spectrum_count
            ? <span className="tiny">{sample.spectrum_count}개 · fitting 안 됨</span>
            : '—'}
      </td>
    </tr>
  )
}

function GroupManager({ onChanged }: { onChanged: () => void }) {
  const groups = useAsync(() => api.listGroups(), [])
  const [name, setName] = useState('')
  //: 새 그룹을 어디에 만드는가.  `null` 이면 최상위, 아니면 그 그룹의 소그룹.
  //  소그룹을 만들 자리가 여기밖에 없으면 안 되므로 업로드 화면에도 넣었지만,
  //  정리하는 자리는 여기다 (ADR 0025).
  const [parentId, setParentId] = useState<number | null>(null)
  const [error, setError] = useState<string | null>(null)
  // 그룹을 지우면 그 안의 셀은 남고 "그룹 없음" 이 된다 (FK 는 SET NULL 이 아니라
  // 모델이 nullable 이다). 그래도 한 번 눌러 사라지면 안 되므로 확인을 받는다.
  const [confirming, setConfirming] = useState<number | null>(null)
  //: 접어 둔 그룹.  기본은 **펼침**이다 — 처음 여는 사람에게 소그룹이 안
  //  보이면 그것이 있다는 사실 자체를 모른다.  접는 것은 이미 아는 사람이
  //  치우는 동작이다.
  const [folded, setFolded] = useState<number[]>([])
  const [busy, setBusy] = useState(false)

  async function remove(id: number) {
    setBusy(true)
    try {
      setError(null)
      await api.deleteGroup(id)
      setConfirming(null)
      groups.reload()
      onChanged()
    } catch (cause) {
      setError(String(cause instanceof Error ? cause.message : cause))
      setConfirming(null)
    } finally {
      setBusy(false)
    }
  }

  async function create() {
    if (!name.trim()) return
    try {
      await api.createGroup({
        name: name.trim(),
        ...(parentId === null ? {} : { parent_id: parentId }),
      })
      setName('')
      setError(null)
      groups.reload()
      onChanged()
    } catch (cause) {
      setError(String(cause instanceof Error ? cause.message : cause))
    }
  }

  return (
    <div className="col" style={{ gap: 10 }}>
      {error ? <Alert kind="error">{error}</Alert> : null}
      <div className="row">
        <input
          type="text"
          value={name}
          placeholder="새 그룹 이름"
          onChange={(event) => setName(event.target.value)}
          onKeyDown={(event) => event.key === 'Enter' && create()}
        />
        <select
          aria-label="어디에 만들까"
          value={parentId ?? ''}
          style={{ width: 150 }}
          onChange={(event) =>
            setParentId(event.target.value ? Number(event.target.value) : null)}
        >
          <option value="">최상위 그룹으로</option>
          {(groups.data ?? []).filter((group) => !group.parent_id).map((group) => (
            <option key={group.id} value={group.id}>{group.name} 아래</option>
          ))}
        </select>
        <button type="button" className="primary sm" onClick={create}>
          추가
        </button>
      </div>
      {groups.data?.length ? (
        <div className="col" style={{ gap: 6 }}>
          {treeOrder(groups.data)
            .filter((group) => !group.parent_id || !folded.includes(group.parent_id))
            .map((group) => (
            <div key={group.id} className="row"
                 style={{ justifyContent: 'space-between',
                          paddingLeft: group.parent_id ? 14 : 0 }}>
              <span className="row" style={{ gap: 4, alignItems: 'baseline' }}>
                {group.parent_id ? <span className="faint">↳ </span> : null}
                {/* 소그룹이 있는 그룹만 접힌다.  없는 그룹에 삼각형을 두면
                    눌러도 아무 일이 없는 단추가 되고, 그런 단추가 하나 있으면
                    나머지 삼각형도 못 믿게 된다. */}
                {group.subgroup_count ? (
                  <button
                    type="button"
                    className="fold"
                    aria-expanded={!folded.includes(group.id)}
                    aria-label={`${group.name} 소그룹 ${
                      folded.includes(group.id) ? '펼치기' : '접기'}`}
                    onClick={() =>
                      setFolded((current) =>
                        current.includes(group.id)
                          ? current.filter((id) => id !== group.id)
                          : [...current, group.id])
                    }
                  >
                    {folded.includes(group.id) ? '▸' : '▾'}
                  </button>
                ) : null}
                {group.name}
                {group.subgroup_count
                  ? <span className="tiny faint"> · 소그룹 {group.subgroup_count}</span>
                  : null}
              </span>
              <span className="row tiny faint" style={{ gap: 8, alignItems: 'center' }}>
                셀 {group.sample_count} · 파일 {group.run_count}
                {confirming === group.id ? (
                  <>
                    <button
                      type="button"
                      className="danger tiny"
                      disabled={busy}
                      onClick={() => void remove(group.id)}
                    >
                      지웁니다
                    </button>
                    <button
                      type="button"
                      className="ghost tiny"
                      disabled={busy}
                      onClick={() => setConfirming(null)}
                    >
                      취소
                    </button>
                  </>
                ) : (
                  <button
                    type="button"
                    className="ghost icon"
                    aria-label={`${group.name} 그룹 지우기`}
                    title="그룹만 지웁니다. 안에 있던 셀과 소그룹은 남습니다."
                    onClick={() => {
                      setError(null)
                      setConfirming(group.id)
                    }}
                  >
                    <TrashIcon size={13} />
                  </button>
                )}
              </span>
            </div>
          ))}
        </div>
      ) : (
        <div className="tiny faint">아직 그룹이 없습니다.</div>
      )}
    </div>
  )
}

/** 부모 바로 뒤에 그 자식들.  두 단계뿐이라 재귀가 필요 없다 (ADR 0025). */
function treeOrder(groups: Group[]): Group[] {
  const out: Group[] = []
  for (const group of groups.filter((item) => !item.parent_id)) {
    out.push(group)
    out.push(...groups.filter((item) => item.parent_id === group.id))
  }
  // 부모가 사라진 소그룹은 서버가 최상위로 올리므로 보통 없지만, 목록에서
  // 조용히 빠지는 것보다는 끝에라도 보이는 편이 낫다.
  out.push(...groups.filter((item) => !out.includes(item)))
  return out
}

function NewSampleButton({
  groups,
  onCreated,
}: {
  groups: Group[]
  onCreated: () => void
}) {
  const [open, setOpen] = useState(false)
  const [name, setName] = useState('')
  const [groupId, setGroupId] = useState<number | null>(null)
  const [error, setError] = useState<string | null>(null)

  if (!open) {
    return (
      <button type="button" className="primary" onClick={() => setOpen(true)}>
        셀 추가
      </button>
    )
  }

  return (
    <div className="row">
      <input
        type="text"
        autoFocus
        value={name}
        placeholder="셀 이름"
        onChange={(event) => setName(event.target.value)}
        style={{ width: 200 }}
      />
      <select
        value={groupId ?? ''}
        onChange={(event) => setGroupId(event.target.value ? Number(event.target.value) : null)}
        style={{ width: 150 }}
      >
        <option value="">그룹 없음</option>
        {treeOrder(groups).map((group) => (
          <option key={group.id} value={group.id}>
            {groupPath(group.name, group.parent_name)}
          </option>
        ))}
      </select>
      <button
        type="button"
        className="primary"
        onClick={async () => {
          try {
            await api.createSample({ name, group_id: groupId })
            setName('')
            setOpen(false)
            setError(null)
            onCreated()
          } catch (cause) {
            setError(String(cause instanceof Error ? cause.message : cause))
          }
        }}
      >
        만들기
      </button>
      <button type="button" className="ghost" onClick={() => setOpen(false)}>
        취소
      </button>
      {error ? <span className="tiny" style={{ color: 'var(--danger)' }}>{error}</span> : null}
    </div>
  )
}
