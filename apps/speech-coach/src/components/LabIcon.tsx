// 장식용 아이콘은 탭/버튼의 실제 레이블과 독립적이다.
const artwork = {
  home: <>
    <path fill="#fff9e7" d="M6 15v11q0 2 2 2h16q2 0 2-2V15L16 6Z" />
    <path fill="#fc8a7c" d="M14 4q2-1.6 4 0l11 10a2.6 2.6 0 0 1-3.6 3.7L16 9.3l-9.4 8.4A2.6 2.6 0 0 1 3 14Z" />
    <path fill="#65cbb9" d="M12 28v-7a4 4 0 0 1 8 0v7z" />
    <path stroke="white" strokeWidth="1.5" d="m8 12 5-4.5" />
  </>,
  live: <>
    <rect x="10" y="2.6" width="12" height="18" rx="6" fill="#ff9cad"/>
    <path d="M6.3 14.5a9.7 9.7 0 0 0 19.4 0M16 24.2v4.6m-5 0h10" strokeWidth="2.6"/>
    <path d="M10 11h3m-3 4h3m6-4h3m-3 4h3" strokeWidth="1.6"/>
    <path d="M13.8 7q1-1.8 3-1.3" stroke="white"/>
  </>,
  history: <>
    <rect x="4.6" y="5" width="22.8" height="24" rx="4" fill="#fffdfa"/>
    <path fill="#72d8c1" d="M4.6 13V9q0-4 4-4h14.8q4 0 4 4v4z"/>
    <path d="M10.5 3v5m11-5v5" strokeWidth="2.8"/>
    <path d="m11 20 3.6 3.5 6.2-6.2" stroke="#167c78" strokeWidth="2.8"/>
  </>,
  tips: <>
    <path fill="#a798fa" d="M2 8q6-2.2 14 1 8-3.2 14-1v19q-8-2-14 1-6-3-14-1Z"/>
    <path fill="#fffdf3" d="M4 4.5q6-1.4 12 2.2 6-3.6 12-2.2V23q-6-1.2-12 2-6-3.2-12-2Z"/>
    <path d="M16 7v18M8 11l4 1m-4 4 4 1"/>
    <path fill="#ff967c" strokeWidth="1.4" d="M20 5v9l2.4-2.5L25 13V4Z"/>
  </>,
  heart: <>
    <path fill="#ff8c9c" d="M16 28C11 24 3 19 3 12a7.4 7.4 0 0 1 13-5 7.4 7.4 0 0 1 13 5c0 7-8 12-13 16Z"/>
    <path stroke="#fff" strokeWidth="2.6" d="M7.5 12q.2-2.6 2.7-3"/>
  </>,
  streak: <>
    <path fill="#ffa55d" d="M16 29C2 29 2 16 9 10q0 4 3 4C11 9 16 8 15 2q8 4 8 12 2-1 2-4c7 10 2 19-9 19Z"/>
    <path fill="#fff2ae" stroke="none" d="M16 27C10 27 10 21 16 16c.3 3 5 3 5 7q0 4-5 4Z"/>
  </>,
  clock: <>
    <circle cx="16" cy="16" r="13" fill="#6dd5c2"/>
    <circle cx="16" cy="16" r="9.7" fill="#fffcec" stroke="none"/>
    <path d="M16 10v7l5 2"/>
  </>,
  mission: <>
    <circle cx="14.6" cy="17.4" r="12.4" fill="#ff9d8f"/>
    <circle cx="14.6" cy="17.4" r="8.6" fill="#fff5e6" stroke="none"/>
    <circle cx="14.6" cy="17.4" r="4.5" fill="#fc7668" stroke="none"/>
    <path d="m15 17 9-9" strokeWidth="2.5"/>
    <path fill="#6bd1bb" d="m21 11 .5-5L27 1.8l-.1 4 3.4.3-4.3 5Z"/>
  </>,
  prep: <>
    <rect x="5" y="5" width="22" height="24" rx="4" fill="#85c7fa"/>
    <path fill="#fffdf2" stroke="none" d="M8 8h16v18H8Z"/>
    <rect x="11" y="2.5" width="10" height="6" rx="2" fill="#ffdb78"/>
    <path d="M12 15h8m-8 5h5" strokeWidth="1.8"/>
  </>,
  sound: <>
    <path fill="currentColor" d="M4 13h5l7-6v18l-7-6H4z" />
    <path d="M20 12q4 4 0 8m4-12q7 8 0 16" strokeWidth="2.7"/>
  </>,
  settings: <>
    <path fill="#d1e9f5" d="M13 2h6l1 4 3 1 3-1.4 3 5-3 2.8v5.2l3 2.8-3 5-3-1.4-3 1-1 4h-6l-1-4-3-1-3 1.4-3-5 3-2.8v-5.2L3 10.6l3-5L9 7l3-1Z"/>
    <circle cx="16" cy="16" r="5.2" fill="#fffdf5" />
  </>,
  play: <path fill="currentColor" d="M7 7q0-4 4-2l15 9q3.6 2 0 4l-15 9q-4 2-4-2Z" />,
  star: <>
    <path fill="#ffda63" d="M14.5 3q1.5-2 3 0l3.7 7.1 7.3 1.2q2.3.3.7 2.3l-5.5 5.6 1.1 7.7q.4 2.2-1.8 1.3l-7-3.4-7 3.4q-2.2.9-1.8-1.3l1.1-7.7-5.5-5.6q-1.6-2 .7-2.3l7.3-1.2Z"/>
    <path d="M12 15v2m8-2v2" strokeWidth="2.4"/>
  </>,
};

export type LabIconName = keyof typeof artwork;
export default function LabIcon({ name, size = 28 }: { name: LabIconName; size?: number }) {
  return <svg width={size} height={size} className="lab-icon" viewBox="0 0 32 32" aria-hidden="true"
    fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    {artwork[name]}
  </svg>;
}
