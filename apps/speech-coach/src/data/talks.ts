// 발표 묶음 — 핵심어(빠뜨렸나 확인)와 대본 요약. 내 대본은 앱에서 붙여 넣는다 (기기에만 저장).

export interface Talk {
  id: string;
  title: string;
  minutes: number;
  keywords: string[];
  note: string;
}

export const BUILTIN_TALKS: Talk[] = [
  {
    id: "cascade-2026-08",
    title: "Research Seminar 2026-08 · cascade 최종 방어",
    minutes: 12,
    keywords: ["argyrodite", "도핑", "DFT", "MLIP", "전도도", "안정성", "band gap", "결론"],
    note: "저장소 kb/seminars 의 2026-08 세미나 대본에서 뽑은 핵심어예요. 결론 → 근거 → 한계 순서를 지키는지 봐요.",
  },
  {
    id: "free",
    title: "자유 연습 (핵심어 없음)",
    minutes: 3,
    keywords: [],
    note: "속도·군말·멈춤·카메라 쪽 보기만 재요.",
  },
];
