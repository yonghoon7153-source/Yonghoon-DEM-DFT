// 발표 코칭 지식베이스 — 지적 항목 · 팁 (앱과 docs/03_coaching_kb.md 의 원본)
// 문서는 `npm run kb:doc` 로 이 파일에서 만든다. 문서를 손으로 고치지 않는다.
//
// 규칙: 자동으로 재는 항목(auto)은 모두 "대리 측정"이다 — measures 칸에 무엇을 실제로 재는지 적는다.
// 점수는 threshold 로만 계산한다 (src/lib/score.ts). 여기 없는 기준으로 점수를 매기지 않는다.

export type Axis = "delivery" | "nonverbal" | "content" | "qa";

export interface Critique {
  id: string;
  axis: Axis;
  title: string;
  /** 자동 측정이면 무엇을 실제로 재는지 (대리 측정임을 숨기지 않는다) */
  measures?: string;
  /** 사람이 지적하는 꼴 — 실제로 들을 법한 말 */
  heard: string;
  why: string;
  fix: string[];
  /** 점수 문턱: good 구간 · 0점이 되는 바닥 */
  threshold?: { unit: string; goodMin?: number; goodMax?: number; zeroAt?: number; zeroAtLow?: number };
  auto: boolean;
  source: string;
}

export const AXIS_LABEL: Record<Axis, string> = {
  delivery: "말 전달",
  nonverbal: "비언어",
  content: "내용",
  qa: "질의응답",
};

export const CRITIQUES: Critique[] = [
  // ── 말 전달 (자동) ──
  {
    id: "D-PACE",
    axis: "delivery",
    title: "말 속도",
    measures: "음성 인식 전사의 한글 음절 수를 최근 20초 창으로 세어 분당으로 환산 (인식 누락·오인식이 섞인 근사값)",
    heard: "너무 빨라서 그림을 볼 시간이 없었어요.",
    why: "청중은 말을 들으며 동시에 그림을 읽는다. 속도가 빠르면 둘 중 하나를 포기한다.",
    fix: ["그림이 바뀌는 장에서 첫 문장 전에 1초 쉰다.", "숫자를 말할 때 한 박자 늦춘다.", "한 장의 대본을 3문장 이하로 줄인다 (줄이면 저절로 느려진다)."],
    threshold: { unit: "음절/분", goodMin: 260, goodMax: 340, zeroAt: 460, zeroAtLow: 160 },
    auto: true,
    source: "일반 발표 코칭 · 기본 창은 앱의 시작값 (설정에서 바꿈 · 문헌 확정값 아님)",
  },
  {
    id: "D-FILLER",
    axis: "delivery",
    title: "군말 (음·어·그·이제·약간)",
    measures: "전사에서 군말 낱말을 세어 분당으로 환산 (음성 인식이 '음·어' 를 받아 적지 않는 경우가 많아 실제보다 적게 잡힌다)",
    heard: "'이제' 가 너무 많아요.",
    why: "군말은 생각할 시간을 소리로 채운 것이다. 청중에게는 확신이 없다는 신호로 들린다.",
    fix: ["군말이 나올 자리에서 입을 닫고 쉰다 — 쉼은 군말보다 짧게 들린다.", "장 전환 첫 문장을 외운다 (군말은 전환 직후에 몰린다).", "'이제', '약간' 은 문장 앞에서 지우는 연습을 대본에 표시한다."],
    threshold: { unit: "회/분", goodMax: 4, zeroAt: 14 },
    auto: true,
    source: "일반 발표 코칭",
  },
  {
    id: "D-PAUSE",
    axis: "delivery",
    title: "긴 멈춤",
    measures: "말하다 2.5초 이상 쉬고 다시 말한 횟수예요. 최근 약 4초의 배경 소리에 맞춰 말소리를 구분해요. 마이크 측정이 20초, 말한 시간이 3초를 넘어야 계산해요.",
    heard: "중간에 길게 멈춰서 끝난 줄 알았어요.",
    why: "짧은 쉼은 강조지만 긴 멈춤은 막힘으로 읽힌다.",
    fix: ["막히면 지금 장의 한 줄 요약을 말하고 넘어간다.", "장마다 첫 낱말을 슬라이드 노트 맨 위에 둔다."],
    threshold: { unit: "회/3분", goodMax: 1, zeroAt: 6 },
    auto: true,
    source: "일반 발표 코칭",
  },
  {
    id: "D-VOLUME",
    axis: "delivery",
    title: "목소리 크기",
    measures: "말하는 구간의 평균 크기 (dBFS · 기기 마이크·거리에 따라 달라지는 상대값)",
    heard: "뒤에서는 잘 안 들렸어요.",
    why: "작은 목소리는 내용보다 먼저 자신 없음으로 읽힌다.",
    fix: ["마지막 줄 청중에게 말한다고 생각한다.", "문장 끝을 내리지 말고 끝까지 낸다."],
    threshold: { unit: "dBFS", goodMin: -35, zeroAtLow: -55 },
    auto: true,
    source: "일반 발표 코칭 · 문턱은 폰 마이크 30–50 cm 기준 시작값",
  },
  {
    id: "D-MONO",
    axis: "delivery",
    title: "단조로운 높낮이",
    measures: "말하는 구간 목소리 기본 주파수의 변화 폭 (반음 표준편차 · 자기상관 추정이라 잡음에 약함)",
    heard: "졸렸어요 — 다 같은 높이로 들려요.",
    why: "높낮이가 없으면 어디가 중요한지 청중이 고를 수 없다.",
    fix: ["장마다 강조 낱말 하나를 정해 그 낱말만 높고 느리게.", "질문형 문장 ('왜 이게 중요할까요?') 을 장 첫머리에 둔다."],
    threshold: { unit: "반음(표준편차)", goodMin: 2, zeroAtLow: 0.5 },
    auto: true,
    source: "일반 발표 코칭",
  },
  // ── 비언어 (자동 · 대리) ──
  {
    id: "N-GAZE",
    axis: "nonverbal",
    title: "카메라 쪽을 본 비율 (시선 대리)",
    measures: "얼굴이 좌우·상하 15° 안에 있고 눈동자 방향 신호가 0.5 미만인 표본 비율. 눈을 감았거나 방향을 읽기 어려운 순간은 제외한다.",
    heard: "화면만 보고 말했어요.",
    why: "청중을 보지 않으면 청중도 발표자를 보지 않는다.",
    fix: ["문장 시작은 청중(카메라), 그림 설명 때만 화면.", "그림을 가리킨 뒤 '보시면' 다음에 다시 청중으로."],
    threshold: { unit: "%", goodMin: 60, zeroAtLow: 15 },
    auto: true,
    source: "일반 발표 코칭",
  },
  {
    id: "N-FRAME",
    axis: "nonverbal",
    title: "얼굴이 화면 안에 있음",
    measures: "얼굴이 검출된 프레임 비율",
    heard: "(온라인 발표) 얼굴이 자꾸 잘렸어요.",
    why: "온라인 발표에서 얼굴이 사라지면 청중이 떠난다.",
    fix: ["카메라를 눈높이로.", "폰은 세로로 세워 상반신이 들어오게."],
    threshold: { unit: "%", goodMin: 90, zeroAtLow: 50 },
    auto: true,
    source: "일반 발표 코칭",
  },
  {
    id: "N-SMILE",
    axis: "nonverbal",
    title: "미소 신호 (참고)",
    measures: "입꼬리 블렌드셰이프 값 평균 — 감정이 아니라 입 모양만 본다. 점수에 넣지 않는다",
    heard: "표정이 굳어 있었어요.",
    why: "도입·결론에서의 짧은 미소는 긴장을 낮춘다. 연구 발표에서 과한 미소는 필요 없다.",
    fix: ["첫 문장과 마지막 감사 인사에서만 의식한다."],
    auto: true,
    source: "일반 발표 코칭 · 점수 가중 0",
  },
  // ── 내용 (사람/AI 지적 · 일부 자동 신호) ──
  {
    id: "C-NOVELTY",
    axis: "content",
    title: "노블티가 방법에 있다고 말함",
    heard: "DFT 자체는 노블티가 아니에요. 너 연구의 차별점이 뭐야?",
    why: "계산을 '추가했다' 는 차별점이 아니다. 계산이 그 선택을 만들어냈을 때만 노블티다.",
    fix: ["'우리는 X 도 했다' 문장을 찾아 '그래서 Y 를 골랐다 / 버렸다' 로 바꾼다.", "첫 장에 아이디어·목적의 차별점을 한 문장으로 쓴다 (방법 이름 없이)."],
    auto: false,
    source: "그룹미팅 2026-09-03 지도교수 지침 D-1 (kb/seminars/group_meeting_2026_09_03_nd_professor_directives.md)",
  },
  {
    id: "C-WHY-THIS",
    axis: "content",
    title: "'왜 하필 그것' 에 답이 없음",
    heard: "수많은 원소 중에 왜 그걸 선택했어요?",
    why: "선택의 근거가 내재적 성질에 있어야 결과가 우연이 아니게 된다.",
    fix: ["선택 근거를 '그 원소/조건의 어떤 성질 → 어떤 기대' 한 줄로.", "근거가 없었다면 '스크리닝으로 골랐다' 로 정직하게 바꾸고 스크리닝을 보여 준다."],
    auto: false,
    source: "지침 D-3",
  },
  {
    id: "C-DUPLICATE",
    axis: "content",
    title: "이미 보고된 것과 차이가 안 보임",
    heard: "그럼 그건 그냥 duplication 이네.",
    why: "리뷰에서 가장 쉬운 리젝 사유가 '이미 보고됨' 이다.",
    fix: ["가장 가까운 선행 논문 1편을 장에 띄우고 '같은 것 / 다른 것' 두 줄로 비교.", "선행 논문을 문장 단위로 다시 읽고 우리 주장과 겹치는 문장을 표시 (지침 D-7)."],
    auto: false,
    source: "지침 D-2 · D-7",
  },
  {
    id: "C-TITLE",
    axis: "content",
    title: "제목이 목적을 말하지 않음",
    heard: "제목을 뭘로 뽑을 거야? 그거에 따라 중점이 달라져.",
    why: "제목이 정해져야 무엇을 넣고 뺄지가 정해진다.",
    fix: ["제목에서 이 연구의 목적이 한 번에 나오게 다시 쓴다.", "제목과 안 맞는 장은 부록으로."],
    auto: false,
    source: "지침 D-4",
  },
  {
    id: "C-CONDITION",
    axis: "content",
    title: "차이가 안 벌어지는 평범한 조건에서만 비교",
    heard: "왜 맨날 티피컬한 조건으로 싸워? 장점이 드러나는 조건을 잡아.",
    why: "평범한 조건에서는 차이가 작아 설득이 약하다.",
    fix: ["우리 물질의 장점이 최대로 드러나는 조건(고온 방치 등)을 하나 넣는다.", "그 조건을 고른 이유를 먼저 말한다."],
    auto: false,
    source: "지침 D-5",
  },
  {
    id: "C-TRUST",
    axis: "content",
    title: "데이터 해석이 '믿고 싶은 대로' 로 보임",
    heard: "그거 신뢰도가 있는 거야, 아니면 네가 믿고 싶은 대로 선을 그은 거야?",
    why: "외삽선·적합 구간을 결과 보고 고르면 결론이 해석자에 따라 바뀐다.",
    fix: ["외삽 구간 선정 규칙을 먼저 말한다 (결과 전에 정한 규칙).", "다른 구간으로 그었을 때 결론이 바뀌는지 한 줄로."],
    auto: false,
    source: "지침 D-6",
  },
  {
    id: "C-STORY",
    axis: "content",
    title: "우연히 발견한 것을 목적처럼 말함",
    heard: "그럼 뒷걸음치다 잡은 거지. 논문을 그렇게 쓰는 게 아니라고.",
    why: "목적과 결과가 어긋나면 이야기 전체가 사후 합리화로 들린다.",
    fix: ["목적을 결과에 맞게 다시 세우거나, 발견 경위를 짧게 정직하게 말하고 그 뒤의 검증을 강조한다."],
    auto: false,
    source: "지침 D-8",
  },
  {
    id: "C-OVERCLAIM",
    axis: "content",
    title: "대리 지표를 실제 성질처럼 말함",
    heard: "BVSE 에서 떨어지면 실제 전도도가 낮다는 뜻이에요?",
    why: "정적 지표·스크리닝 점수는 위험 신호일 뿐, 실제 성질의 판정이 아니다.",
    fix: ["'~의 위험 신호', '~ 후보' 처럼 허용 서술 범위 안의 말로.", "실제 판정에 필요한 다음 계산/실험을 같은 장에 적는다."],
    auto: false,
    source: "2026-08 cascade 세미나 방어 Q&A Q9 · Q10 · Q20",
  },
  {
    id: "C-KEYWORD",
    axis: "content",
    title: "대본의 핵심어를 빠뜨림",
    measures: "대본에서 고른 핵심어가 전사에 나온 비율 (음성 인식 오인식이 섞임 · 동의어는 못 잡음)",
    heard: "그 얘기를 안 하셨네요?",
    why: "리허설에서 빠뜨린 핵심은 본 발표에서도 빠진다.",
    fix: ["빠뜨린 핵심어가 있던 장의 첫 문장에 그 낱말을 넣는다."],
    threshold: { unit: "%", goodMin: 80, zeroAtLow: 30 },
    auto: true,
    source: "앱 규칙 (대본이 있을 때만)",
  },
  {
    id: "C-HOOK",
    axis: "content",
    title: "결론을 늦게 말함",
    measures: "전사 첫 60초 안에 결론 신호 낱말 ('결론', '핵심은', '보여드릴 것은', '한 문장으로') 이 나왔는지 (아주 거친 신호)",
    heard: "그래서 결론이 뭐예요?",
    why: "청중은 처음 1분에 들을지 말지 정한다.",
    fix: ["첫 1분 안에 '오늘 보여드릴 것은 한 가지입니다' + 결론 한 문장."],
    threshold: { unit: "있음/없음", goodMin: 1, zeroAtLow: 0 },
    auto: true,
    source: "일반 발표 코칭 · 방어 Q&A Q24 (한 문장 결론)",
  },
  // ── 질의응답 ──
  {
    id: "Q-LEN",
    axis: "qa",
    title: "답이 너무 길거나 짧음",
    measures: "답변 시간 (초)",
    heard: "질문하고 다른 얘기를 하시네요.",
    why: "좋은 답 = 결론 한 문장 → 근거 한두 개 → 한계. 30–90초.",
    fix: ["첫 문장을 '네 / 아니요 / 부분적으로' 로 시작한다.", "모르면 '지금 데이터로는 판단할 수 없고, 이걸 해 보면 압니다' ."],
    threshold: { unit: "초", goodMin: 20, goodMax: 90, zeroAt: 180, zeroAtLow: 3 },
    auto: true,
    source: "방어 Q&A 문서의 답변 형식 (결론 굵게 → 근거 → 관련 슬라이드)",
  },
  {
    id: "Q-FILLER",
    axis: "qa",
    title: "답변 첫머리 군말",
    measures: "답변 첫 5초 전사의 군말 수",
    heard: "음… 그러니까… 이제…",
    why: "질문 직후 군말은 준비가 안 됐다는 신호로 가장 크게 들린다.",
    fix: ["질문을 받으면 1초 쉬고 '좋은 질문입니다' 대신 결론부터."],
    threshold: { unit: "회", goodMax: 0, zeroAt: 4 },
    auto: true,
    source: "일반 발표 코칭",
  },
  // ── 시각자료 (사람/AI 지적) ──
  {
    id: "V-READ",
    axis: "content",
    title: "슬라이드를 그대로 읽음",
    heard: "슬라이드에 있는 걸 읽기만 하셨어요.",
    why: "청중은 읽는 속도가 말보다 빠르다 — 같은 글을 들으면 지루하다.",
    fix: ["슬라이드에는 그림·키워드만, 문장은 말로.", "읽어야 하는 정의는 '여기 정의가 있습니다' 하고 핵심 낱말만 짚는다."],
    auto: false,
    source: "일반 발표 코칭 (Microsoft Speaker Coach 의 '슬라이드 읽기' 감지와 같은 관점)",
  },
  {
    id: "V-ENGLISH",
    axis: "content",
    title: "슬라이드 영어 문법·형식",
    heard: "(지도교수는 영어 문법에 예민)",
    why: "문법 실수는 내용보다 먼저 눈에 띈다.",
    fix: ["문장/조각 구분 (문장 = 마침표)", "목록 병렬 · 직렬 쉼표 · 관사", "'라벨: 내용' 콜론 문장 쓰지 않기 · 'gate' 같은 은어 대신 평이한 말", "출처 표기는 랩 표준: 저널 약칭, 권, 첫 쪽 (연도)."],
    auto: false,
    source: "repo CLAUDE.md §발표 덱 (사용자 2026-10-13)",
  },
];

export interface Tip {
  title: string;
  body: string;
  links: string[]; // critique ids
}

export const TIPS: Tip[] = [
  { title: "첫 1분 = 결론 한 문장", body: "'오늘 보여드릴 것은 한 가지입니다' 로 시작해 결론을 먼저 말한다. 나머지 시간은 그 결론의 근거다.", links: ["C-HOOK"] },
  { title: "장마다 한 메시지", body: "장 제목을 문장으로 쓰면 (그 장의 결론) 대본이 저절로 짧아진다.", links: ["D-PACE", "V-READ"] },
  { title: "전환 문장을 외운다", body: "군말과 막힘은 장이 바뀔 때 몰린다. 장 전환 첫 문장만 외워도 절반이 사라진다.", links: ["D-FILLER", "D-PAUSE"] },
  { title: "쉼은 무기", body: "중요한 숫자 앞에서 1초 쉬면 그 숫자가 들린다. 군말을 쉼으로 바꾼다.", links: ["D-FILLER", "D-MONO"] },
  { title: "선택의 이유를 먼저", body: "'왜 하필 이것' 을 묻기 전에 먼저 말한다 — 성질 → 기대 → 확인 순서.", links: ["C-WHY-THIS"] },
  { title: "가장 가까운 선행 연구와 나란히", body: "한 장에 선행 1편과 우리를 나란히 놓고 '같은 것 / 다른 것' 두 줄. 리뷰어 질문을 미리 막는다.", links: ["C-DUPLICATE", "C-NOVELTY"] },
  { title: "규칙은 결과 전에", body: "적합 구간·문턱은 '결과를 보기 전에 정한 규칙' 이라고 말할 수 있어야 한다.", links: ["C-TRUST"] },
  { title: "허용 서술 범위 안에서", body: "스크리닝·정적 지표는 '후보', '위험 신호' 까지만. 실제 성질은 다음 검증으로 넘긴다.", links: ["C-OVERCLAIM"] },
  { title: "답변 3단", body: "결론 한 문장 → 근거 한두 개 → 한계 또는 다음 할 일. 30–90초.", links: ["Q-LEN", "Q-FILLER"] },
  { title: "카메라 = 맨 뒷줄 청중", body: "온라인이면 카메라 렌즈를, 현장이면 맨 뒷줄을 본다. 그림 설명 때만 화면.", links: ["N-GAZE", "D-VOLUME"] },
];

export function critiqueById(id: string): Critique | undefined {
  return CRITIQUES.find((c) => c.id === id);
}
