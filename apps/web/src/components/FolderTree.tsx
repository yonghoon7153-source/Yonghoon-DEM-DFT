/** 폴더 — 표 안에서 접었다 펴는 묶음 줄 (ADR 0035).
 *
 *  대시보드와 라이브러리가 같은 것을 쓴다.  두 표는 열이 서로 다르지만 묶는
 *  규칙은 하나여야 한다 — 한쪽에서 익힌 손이 다른 쪽에서 통해야 하고, 무엇보다
 *  `+2 −1` 의 기준이 화면마다 다르면 그 수는 아무 뜻이 없다.
 */

import { useEffect, useMemo, useRef } from 'react'

import { useStickyState } from '../lib/hooks'
import {
  type Folder, type FolderDelta, type FolderSnapshot, type FolderStamps, type Placed,
  buildFolders, folderDelta, isRefreshed,
} from '../lib/folders'

const SNAPSHOT_PREFIX = 'bml.folders.'
//: 줄마다 지난번에 볼 때 마지막 파일이 올라온 때.  셀 목록과 열쇠를 나눈 것은 예전
//: 기억을 그대로 쓰려는 것이다 — 합치면 이 기능이 깔린 날 `+n` 의 기준까지 사라진다.
const STAMP_PREFIX = 'bml.folders.seen.'
//: 손으로 **바꾼 것만** 적어 둔다 (열쇠 → 폈나).  기본이 깊이마다 다르므로
//: (아래 `useFolders`) 목록 하나로는 "안 건드림" 과 "일부러 접음" 을 가를 수가
//: 없다 — 최상위를 일부러 접어 둔 것과 아직 아무것도 안 한 것이 같아진다.
//:
//: 열쇠 이름이 세 번째다.  담는 모양이 바뀔 때마다 새 이름을 쓴다: 옛 값을
//: 새 뜻으로 읽으면 정확히 반대로 접힌다.  한 번 쓰고 버리는 값이라 옛 열쇠는
//: 그냥 안 읽는다.
const OPEN_PREFIX = 'bml.folders.open2.'

function recall<M>(key: string): M | null {
  try {
    const stored = window.localStorage.getItem(key)
    return stored === null ? null : (JSON.parse(stored) as M)
  } catch {
    // 저장소를 못 쓰는 창(사생활 보호)에서는 **기억 없음**이다.  없는 기억을
    // 빈 기억으로 두면 모든 셀이 새 것으로 보인다 (§0.4).
    return null
  }
}

function remember(key: string, what: FolderSnapshot | FolderStamps): void {
  try {
    window.localStorage.setItem(key, JSON.stringify(what))
  } catch {
    /* 못 적어도 화면은 그대로 돈다 — 다음에 열면 표시가 없을 뿐이다 */
  }
}

/** `+2 −1` 에, 있던 셀 가운데 파일이 또 올라온 것의 수. */
export interface FolderChange extends FolderDelta {
  refreshed: number
}

export interface FolderView<T> {
  folders: Folder<T>[]
  /** 이 폴더가 접혀 있는가. */
  isFolded: (key: string) => boolean
  /** 이 폴더의 줄을 지금 그려야 하는가 (제 폴더도 부모도 안 접혀 있는가). */
  isVisible: (folder: Folder<T>) => boolean
  toggle: (folder: Folder<T>) => void
  /** 지난번과 견준 것.  모두 0 이면 아무것도 안 바뀌었다는 뜻이다. */
  change: (folder: Folder<T>) => FolderChange
  /** 지난번에 본 뒤로 이 줄에 파일이 또 올라왔는가. */
  refreshed: (item: T) => boolean
}

/** 폴더를 만들고, 접힘과 "지난번" 을 브라우저에 기억해 둔다.
 *
 *  기준선은 **화면을 연 순간에 얼려 둔다** (`baseline` 이 ref 인 이유).  보는
 *  동안 상대가 올린 셀은 그 자리에서 `+1` 로 뜨고, 목록이 바뀔 때마다 "지금"
 *  을 저장하므로 다음에 열면 그것이 기준이 된다.
 *
 *  `filtered` 는 지금 무엇으로든 걸러 놓았는가다.  걸러져 안 보이는 셀은 나간 셀이
 *  아니므로 `−n` 을 말하지 않고, 걸러진 목록은 기억하지도 않는다 — 기억하면 다음에
 *  열 때 걸러졌던 셀 전부가 `+n` 이 된다.  빠뜨리면 틀린 수가 조용히 뜨므로 모든
 *  화면이 반드시 넘긴다 (기본값이 없다).
 */
export function useFolders<T>(
  scope: string, items: T[], place: (item: T) => Placed, filtered: boolean,
): FolderView<T> {
  //: **기본은 깊이가 정한다: 최상위는 펴고, 소그룹은 접는다.**
  //:
  //: 다 접으면 첫 화면이 묶음 이름 두 줄이라 무엇이 있는지 안 보이고, 다 펴면
  //: 예전의 평평한 목록과 똑같아 폴더가 있으나 마나다.  가운데가 파일
  //: 탐색기의 모양이고, 그것이 이 제안의 시작이었다 (ADR 0035) — 큰 칸은
  //: 보이고 그 안은 눌러서 연다.
  //:
  //: 그리고 이 배치라야 `+2 −1` 이 쓸모가 있다: 최상위는 제 아래 전부를 합쳐
  //: 세므로 (`subtree`) 펴 놓은 그 줄에 바뀐 수가 이미 적혀 있고, 어느 소그룹
  //: 인지는 그때 열어 보면 된다.
  const [open, setOpen] = useStickyState<Record<string, boolean>>(
    OPEN_PREFIX + scope, {})
  // 처음 한 번만 읽는다.  매 렌더마다 읽으면 아래에서 저장한 것을 도로 읽어
  // 기준선이 "지금" 이 되고, 그러면 아무것도 안 바뀐 것으로 보인다.
  const baseline = useRef<FolderSnapshot | null>(null)
  const seen = useRef<FolderStamps | null>(null)
  const loaded = useRef(false)
  if (!loaded.current) {
    baseline.current = recall<FolderSnapshot>(SNAPSHOT_PREFIX + scope)
    seen.current = recall<FolderStamps>(STAMP_PREFIX + scope)
    loaded.current = true
  }

  // 서버가 거르는 화면(라이브러리)은 조건을 지운 순간에도 새 답이 올 때까지 걸러진
  // 목록을 그대로 들고 있다.  그 목록이 그대로인 동안은 아직 걸러 놓은 것이다.
  const narrowed = useRef<T[] | null>(null)
  if (filtered) narrowed.current = items
  const partial = filtered || narrowed.current === items

  const folders = useMemo(() => buildFolders(items, place), [items, place])

  const snapshot = useMemo(() => {
    const out: FolderSnapshot = {}
    // `items` 가 아니라 `subtree` 다 — 최상위 폴더에 직접 든 셀이 없으면
    // `items` 로 센 수는 밑에서 무슨 일이 나든 영원히 0 이다.
    for (const folder of folders) {
      out[folder.key] = folder.subtree.map((item) => place(item).id)
    }
    return out
  }, [folders, place])

  const stamps = useMemo(() => {
    const out: FolderStamps = {}
    for (const item of items) {
      const at = place(item)
      if (at.stamp !== undefined) out[String(at.id)] = at.stamp
    }
    return out
  }, [items, place])

  useEffect(() => {
    // 목록이 아직 안 왔을 때 저장하면 그 빈 목록이 다음번 기준이 되고, 다음에
    // 열면 있는 셀 전부가 `+n` 으로 뜬다.
    if (!folders.length || partial) return
    remember(SNAPSHOT_PREFIX + scope, snapshot)
    remember(STAMP_PREFIX + scope, stamps)
  }, [scope, snapshot, stamps, folders.length, partial])

  // 열쇠만 받으므로 깊이를 여기서 찾는다 -- 부르는 쪽 전부가 폴더를 들고
  // 있지는 않다 (`isVisible` 은 부모의 열쇠만 안다).
  const depthOf = new Map(folders.map((folder) => [folder.key, folder.depth]))
  const isFolded = (key: string) =>
    !(open[key] ?? (depthOf.get(key) ?? 0) === 0)
  const refreshed = (item: T) => isRefreshed(place(item), seen.current)
  return {
    folders,
    isFolded,
    isVisible: (folder) =>
      folder.depth === 0
      || !folders.some((top) => top.children.includes(folder.key) && isFolded(top.key)),
    toggle: (folder) => setOpen({ ...open, [folder.key]: isFolded(folder.key) }),
    refreshed,
    change: (folder) => {
      const before = baseline.current?.[folder.key]
      const { added, removed } = folderDelta(
        snapshot[folder.key] ?? [], before, baseline.current !== null)
      // 이 폴더에 새로 들어온 셀은 `+1` 로 이미 세었다.
      const here = new Set(before ?? [])
      return {
        added,
        removed: partial ? 0 : removed,
        refreshed: folder.subtree.filter(
          (item) => here.has(place(item).id) && refreshed(item)).length,
      }
    },
  }
}

const REFRESHED = '이 브라우저에서 지난번에 이 화면을 본 뒤로 파일이 올라온 셀입니다'

/** 셀 이름 옆의 `갱신`.  폴더의 `갱신 2` 를 열었을 때 그 둘이 어느 것인지 말한다. */
export function FreshMark({ on }: { on: boolean }) {
  return on ? <span className="folder-change fresh" title={REFRESHED}>갱신</span> : null
}

/** 표 안의 폴더 줄 — `<tbody>` 하나의 머리로 쓴다. */
export function FolderRow<T>({
  folder,
  view,
  columns,
}: {
  folder: Folder<T>
  view: FolderView<T>
  /** 표의 열 수 — 폴더 줄은 표 전체 폭이다. */
  columns: number
}) {
  const open = !view.isFolded(folder.key)
  const change = view.change(folder)
  // 기준이 무엇인지 적어 둔다.  브라우저마다 다른 수라, 적어 두지 않으면
  // "서버가 세어 준 수" 로 읽힌다 (ADR 0035 의 대가).
  const since = '이 브라우저에서 지난번에 이 화면을 떠날 때와 견준 것입니다'
  return (
    <tr className="section">
      <th colSpan={columns}>
        {/* 가로 스크롤에 붙는 것은 이 span 이다 — 칸 자체는 표 전체 폭이라
            붙잡을 여지가 없다 (app.css 의 .section-label). */}
        <span
          className="section-label"
          // 소그룹은 한 단계 안으로.  `.section-label` 이 이미 좌우 여백을
          // 갖고 있으므로 **더한다** — 덮어쓰면 들여쓴 티가 안 난다.
          style={folder.depth
            ? { paddingLeft: 'calc(var(--s4) + 22px)' } : undefined}
        >
          <button
            type="button"
            className="fold"
            aria-expanded={open}
            aria-label={`${folder.name} ${open ? '접기' : '펼치기'}`}
            onClick={() => view.toggle(folder)}
          >
            {open ? '▾' : '▸'}
          </button>
          {/* **이름만 칠한다.**  줄 전체를 강조색으로 두면 `· 26개` 와
              `+2 −1` 까지 같이 파래져서 이름과 수가 다시 한 덩어리가 된다 —
              가르려고 칠하는 것이므로 가를 것만 칠한다. */}
          <span className={folder.depth ? 'folder-name sub' : 'folder-name'}>
            {folder.name}
          </span>
          <span className="faint"> · {folder.total}개</span>
          {/* 들어온 것과 나간 것은 **색이 다르다.**  훑을 때 부호 하나로
              가르는 것보다 빠르고, `+2 −1` 이 한 덩어리로 읽히지 않는다. */}
          {change.added ? (
            <span className="folder-change more" title={since}>+{change.added}</span>
          ) : null}
          {change.removed ? (
            <span className="folder-change less" title={since}>−{change.removed}</span>
          ) : null}
          {/* 셀 수는 그대로인데 파일이 더 온 것.  부호를 안 붙이는 것은 들고 난 수가
              아니어서다 — `+3` 옆에 `+2` 가 또 있으면 다섯이 들어온 것으로 읽힌다. */}
          {change.refreshed ? (
            <span className="folder-change fresh" title={REFRESHED}>갱신 {change.refreshed}</span>
          ) : null}
        </span>
      </th>
    </tr>
  )
}
