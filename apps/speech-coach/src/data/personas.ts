// 전문가 청중 페르소나 — 질문 은행 (1순위 기능)
// triggers: 전사에 이 낱말이 나오면 그 질문을 끼워 넣을 후보가 된다 (소문자 비교 · 부분 일치).
// 원천: 그룹미팅 2026-09-03 지침 (지도교수) · 2026-08 cascade 세미나 방어 Q&A (리뷰어).

import type { Emotion } from "../lib/types.ts";

export interface Question {
  id: string;
  text: string;
  triggers: string[];
  links: string[]; // critique ids
}

export interface Persona {
  id: string;
  name: string;
  role: string;
  style: string;
  emotion: Emotion; // 질문할 때 마스코트 표정
  questions: Question[];
}

export const PERSONAS: Persona[] = [
  {
    id: "advisor",
    name: "지도교수",
    role: "독창성과 논리를 끝까지 묻는 사람",
    style: "짧고 직설적. 방법보다 아이디어·목적의 차별점을 묻는다.",
    emotion: "professor",
    questions: [
      { id: "adv-novelty", text: "계산을 한 것 자체는 독창성이 아니잖아요. 이 연구의 차별점이 아이디어 쪽에서 뭐예요?", triggers: ["dft", "계산", "시뮬레이션", "mlip", "md"], links: ["C-NOVELTY"] },
      { id: "adv-why", text: "수많은 후보 중에 왜 하필 그걸 골랐어요? 어떤 성질 때문에?", triggers: ["도핑", "도펀트", "nd", "선택", "후보", "원소"], links: ["C-WHY-THIS"] },
      { id: "adv-dup", text: "비슷한 조성으로 이미 나온 논문이 있지 않아요? 그거랑 뭐가 달라요?", triggers: ["향상", "개선", "안정성", "전도도"], links: ["C-DUPLICATE"] },
      { id: "adv-title", text: "그래서 이걸로 논문 제목을 뭘로 뽑을 거예요?", triggers: ["결론", "정리", "요약"], links: ["C-TITLE"] },
      { id: "adv-cond", text: "왜 이렇게 평범한 조건만 봤어요? 차이가 벌어지는 조건을 잡아야죠.", triggers: ["조건", "사이클", "실온", "상온", "비교"], links: ["C-CONDITION"] },
      { id: "adv-trust", text: "그 선은 규칙대로 그은 거예요, 아니면 보고 싶은 대로 그은 거예요?", triggers: ["외삽", "피팅", "기울기", "밴드갭", "그래프"], links: ["C-TRUST"] },
      { id: "adv-story", text: "처음 목적이 그거였어요? 하다 보니 나온 거 아니에요?", triggers: ["알고 보니", "추가로", "우연", "뜻밖"], links: ["C-STORY"] },
      { id: "adv-lit", text: "선행 논문을 문장 단위로 읽어 봤어요? 그 논문이 정확히 뭐라고 했죠?", triggers: ["문헌", "논문", "보고", "선행"], links: ["C-DUPLICATE"] },
    ],
  },
  {
    id: "reviewer",
    name: "학회 리뷰어",
    role: "방법·검증·한계를 따지는 사람",
    style: "정중하지만 집요하다. 선택 편향, 과적합, 대리 지표의 해석을 묻는다.",
    emotion: "question",
    questions: [
      { id: "rev-pool", text: "후보 풀이 그 정도 크기면 high-throughput 이라고 부를 만한가요?", triggers: ["스크리닝", "high-throughput", "후보", "47"], links: ["C-OVERCLAIM"] },
      { id: "rev-bias", text: "왜 그 화합물 계열만 들어 있죠? 선택 편향 아닌가요?", triggers: ["산화물", "oxide", "불화물", "fluoride", "풀"], links: ["C-OVERCLAIM"] },
      { id: "rev-proxy", text: "그 지표에서 떨어지면 실제 성질도 나쁘다는 뜻인가요?", triggers: ["bvse", "proxy", "지표", "점수", "통과"], links: ["C-OVERCLAIM"] },
      { id: "rev-causal", text: "두 성질이 같이 움직인다는 건 상관이지 인과는 아니죠?", triggers: ["trade-off", "트레이드", "상관", "때문"], links: ["C-OVERCLAIM"] },
      { id: "rev-threshold", text: "문턱값의 물리적 근거는 뭔가요? 결과를 보고 정한 건 아니죠?", triggers: ["문턱", "threshold", "cutoff", "기준"], links: ["C-TRUST"] },
      { id: "rev-missing", text: "값이 없는 후보는 어떻게 처리했어요? 0 으로 넣었나요?", triggers: ["결측", "missing", "없는", "빈칸"], links: ["C-TRUST"] },
      { id: "rev-ml", text: "행이 수십 개인데 교차검증 R² 가 그렇게 높으면 과적합 아닌가요?", triggers: ["ml", "머신러닝", "r2", "r²", "모델", "회귀"], links: ["C-OVERCLAIM"] },
      { id: "rev-dft-all", text: "후보 전부를 DFT 로 검증한 건가요, 일부만인가요?", triggers: ["검증", "dft", "확인"], links: ["C-OVERCLAIM"] },
      { id: "rev-fail", text: "결국 최종 승자를 못 찾았으면 방법이 실패한 것 아닌가요?", triggers: ["최종", "winner", "1위", "남은"], links: ["C-STORY"] },
      { id: "rev-one", text: "한 문장으로 결론을 말하면요?", triggers: ["결론", "마지막", "정리"], links: ["C-HOOK"] },
    ],
  },
  {
    id: "outsider",
    name: "타 분야 청중",
    role: "전문 용어를 모르는 똑똑한 사람",
    style: "'그래서 그게 왜 좋은데요?' 를 묻는다.",
    emotion: "question",
    questions: [
      { id: "out-jargon", text: "방금 그 약어가 뭐예요? 처음 들어요.", triggers: ["lpscl", "bvse", "mlip", "dft", "cei", "sei", "uma"], links: ["V-READ"] },
      { id: "out-sowhat", text: "그래서 이게 배터리에서 뭐가 좋아지는 거예요?", triggers: ["전도도", "안정성", "밴드갭", "장벽"], links: ["C-HOOK"] },
      { id: "out-number", text: "그 숫자가 큰 거예요, 작은 거예요? 비교 기준이 뭐예요?", triggers: ["ev", "ms/cm", "%", "배", "v"], links: ["C-OVERCLAIM"] },
      { id: "out-figure", text: "그림에서 어디를 봐야 해요?", triggers: ["그림", "보시면", "figure", "그래프"], links: ["V-READ"] },
    ],
  },
  {
    id: "junior",
    name: "첫 학기 대학원생",
    role: "기초부터 따라오려는 후배",
    style: "개념을 한 단계씩 묻는다.",
    emotion: "listening",
    questions: [
      { id: "jr-why-sulfide", text: "황화물 고체전해질을 쓰는 이유가 뭐예요?", triggers: ["황화물", "고체전해질", "전고체"], links: ["C-HOOK"] },
      { id: "jr-dopant", text: "도핑하면 왜 성질이 바뀌어요?", triggers: ["도핑", "치환"], links: ["C-WHY-THIS"] },
      { id: "jr-how-calc", text: "그 계산은 대충 어떤 순서로 해요?", triggers: ["계산", "dft", "md"], links: ["V-READ"] },
    ],
  },
];

export function personaById(id: string): Persona {
  return PERSONAS.find((p) => p.id === id) ?? PERSONAS[0];
}
