import type { Question } from "./personas.ts";
export interface Talk {
  id: string; title: string; minutes: number; keywords: string[]; note: string;
}
export const BUILTIN_TALKS: Talk[] = [
  {id:"topic", title:"내 발표", minutes:3, keywords:[], note:"청중이 기억할 한 문장을 먼저 말해 보세요."},
  {id:"free", title:"즉흥 연습", minutes:2, keywords:[], note:"주제나 대본을 적지 않고 바로 말해도 돼요."},
  {id:"research", title:"연구 발표", minutes:12, keywords:[], note:"연구 목적과 근거, 한계를 차례로 설명해 보세요."}
];
export const LEVELS = [
  {id:"easy",title:"가볍게",gap:90,first:.45,note:"후반에 질문 한 번"},
  {id:"normal",title:"실전",gap:60,first:.3,note:"최소 1분 간격으로 질문"},
  {id:"hard",title:"집중",gap:45,first:.2,note:"최소 45초 간격으로 질문"}
] as const;
export type Difficulty=typeof LEVELS[number]["id"];
// Research sessions use the specialist question banks in personas.ts.
export const GENERAL:Record<string,{name:string; role:string; prompts:[string,string][]}>={
 advisor:{name:"팀 리더",role:"핵심 주장과 다음 행동을 묻습니다",prompts:[
 ["가장 먼저 결정할 한 가지는 무엇인가요?","C-HOOK"],["그 선택을 뒷받침하는 사례가 있나요?","C-WHY-THIS"],["내일부터 무엇을 바꾸면 될까요?","C-STORY"],
["이 제안으로 줄어드는 비용이나 시간은 얼마나 되나요?", "C-TRUST"],
["이번 주에 확인할 수 있는 작은 성과는 무엇인가요?", "C-CONDITION"],
["예산이 절반이라면 무엇을 먼저 남기겠어요?", "C-WHY-THIS"],
["실패할 가능성이 가장 큰 지점은 어디인가요?", "C-OVERCLAIM"],
["담당자가 바뀌어도 실행할 수 있는 계획인가요?", "C-STORY"],
["팀 간 의견 차이는 어떻게 좁히겠어요?", "Q-LEN"],
["지금 방식을 유지하면 어떤 손해가 생기나요?", "C-HOOK"],
["성공과 중단을 가를 기준을 정한다면요?", "C-CONDITION"],
["이 결정을 다음 달로 미루면 무엇이 달라지나요?", "C-WHY-THIS"]]},
 reviewer:{name:"학회 리뷰어",role:"근거와 한계를 꼼꼼히 살펴봅니다",prompts:[
 ["가장 중요한 근거를 한 가지 설명해 주시겠어요?","C-TRUST"],["다른 설명도 가능할까요?","C-OVERCLAIM"],["어떤 경우에는 이 결론을 적용하기 어려울까요?","C-OVERCLAIM"],
["비교 기준을 그렇게 정한 이유는 무엇인가요?", "C-WHY-THIS"],
["결과에 영향을 줄 수 있는 다른 요인을 어떻게 확인했나요?", "C-TRUST"],
["가장 예상 밖이었던 관찰은 무엇인가요?", "C-STORY"],
["표본이 달라지면 같은 결론을 기대할 수 있을까요?", "C-OVERCLAIM"],
["기존 연구와 결론이 갈리는 지점은 어디인가요?", "C-NOVELTY"],
["다른 사람이 재현하려면 어떤 조건을 알아야 하나요?", "C-CONDITION"],
["가설이 틀렸음을 보여 줄 결과는 무엇인가요?", "C-TRUST"],
["측정 오차가 결론을 바꿀 정도인가요?", "C-OVERCLAIM"],
["추가 검증을 한 번만 한다면 무엇을 택하시겠어요?", "C-WHY-THIS"]]},
 outsider:{name:"타 분야 청중",role:"익숙하지 않은 개념을 쉽게 풀어 달라고 합니다",prompts:[
 ["처음 듣는 사람도 이해할 수 있는 예가 있을까요?","C-KEYWORD"],["이 이야기가 제게 왜 중요한가요?","C-HOOK"],["한 문장으로 요약하면 무엇인가요?","Q-LEN"],
["방금 사용한 핵심 용어를 일상어로 풀어 주실래요?", "C-KEYWORD"],
["이 변화로 가장 먼저 도움을 받는 사람은 누구인가요?", "C-HOOK"],
["도입하기 전과 후를 한 장면씩 보여 주실 수 있나요?", "C-STORY"],
["흔히 오해하기 쉬운 부분은 어디인가요?", "C-OVERCLAIM"],
["제 분야에도 적용할 수 있는 조건이 있나요?", "C-CONDITION"],
["그 수치가 크다는 걸 무엇과 비교하면 이해하기 쉬울까요?", "C-TRUST"],
["왜 이제야 이 방법을 쓰게 됐나요?", "C-WHY-THIS"],
["이 설명에서 꼭 기억해야 할 단어 하나를 골라 주세요.", "C-KEYWORD"],
["비유가 실제 상황과 달라지는 지점은 어디인가요?", "C-OVERCLAIM"]]},
 junior:{name:"동료",role:"사례와 실제 적용 방법을 묻습니다",prompts:[
 ["직접 해 보면서 가장 어려웠던 점이 뭔가요?","C-STORY"],["다른 방법과 비교하면 어떤가요?","C-CONDITION"],["시작할 때 무엇부터 준비해야 하나요?","Q-LEN"],
["처음 해 보는 사람이 주의할 실수는 뭔가요?", "C-OVERCLAIM"],
["작업을 나눈다면 제가 어떤 부분을 도우면 될까요?", "Q-LEN"],
["예상과 실제가 달랐던 사례를 들려주세요.", "C-STORY"],
["중간에 진행 상황을 어떻게 점검하나요?", "C-TRUST"],
["이 방법이 잘 맞지 않는 팀도 있을까요?", "C-CONDITION"],
["같은 일을 다시 한다면 무엇을 바꾸시겠어요?", "C-WHY-THIS"],
["실제로 써 볼 수 있는 가장 작은 단위는 뭔가요?", "C-HOOK"],
["인수인계 문서에 어떤 용어부터 설명해야 할까요?", "C-KEYWORD"],
["도움이 더 필요하다는 걸 어떻게 알 수 있나요?", "C-TRUST"]]}
};
export function generalQuestions(id:string):Question[]{
 return GENERAL[id].prompts.map(([text,link],i)=>({id:'general-'+id+'-'+i,text,links:[link],triggers:[]}));
}
