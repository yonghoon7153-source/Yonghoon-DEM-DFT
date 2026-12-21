// Presentation metadata only. Saved keys and existing defaults stay with store.ts.
import { DEFAULT_SETTINGS as D, type AppData, type Settings } from "./store.ts";
import { changeSpeech, speechMode, type SpeechMode } from "./relationship.ts";
import { bridgeBase } from "./deployment.ts";

export const GROUPS = [
  ["sound", "목소리"], ["display", "화면"], ["record", "녹화·권한"], ["talk", "말투·기억"],
  ["plan", "내 발표"], ["alerts", "알림"], ["store", "저장·Drive"], ["advanced", "심층 리뷰"],
] as const;
export type Group = (typeof GROUPS)[number][0];
const yes = (v?: boolean) => v ? "켬" : "끔";
const item = (group: Group, label: string, initial: string, when: string, help: string, keywords: string) =>
  ({ group, label, initial, when, help, keywords });

// Names here are independent of the user's values. Search never indexes a name, draft, URL or history.
export const PREFS = {
  voiceOn: item("sound","용순이 목소리 (Typecast 하은)",yes(D.voiceOn),"즉시","발표 중에는 조용히 들어요. ‘멈추고 듣기’를 누르거나 자동 듣기를 켠 연습에서만 읽어요.","타입캐스트 Typecast 음성 소리 듣기 미리듣기 음량 볼륨 목소리 서버 연결 대사 음소거"),
  voiceVolume: item("sound","목소리 크기",Math.round(D.voiceVolume*100)+"%","다음 재생","0%는 음소거예요.","볼륨 음성 소리 하은 읽기 음량 시끄러워 소리 크기"),
  reduceMotion: item("display","움직임 줄이기","기기 설정","즉시","줄이면 용순이가 멈춰 있고 말풍선이 바로 떠요.","모션 눈 깜빡임 애니메이션 효과 화면 정지 동작 가만히 고정 멈춤 저전력"),
  fastTyping: item("display","말풍선 빠르게",yes(D.fastTyping),"다음 대사","음성 없이 읽을 때 글자가 더 빨리 나타나요.","자막 속도 타자 글씨 글자 텍스트 대사"),
  mascotHidden: item("display","연습 중 용순이 보기",yes(!D.mascotHidden),"다음 연습","끄면 발표 중에만 용순이를 숨겨요.","표시 캐릭터 마스코트 얼굴 크기 화면 숨기기 가리기"),
  mascotSize: item("display","발표 중 크기","보통","다음 연습","발표 화면의 용순이 크기를 바꿔요.","표시 숨기기 용순이 크기 마스코트 캐릭터 확대 축소 화면"),
  preview: item("display","표정 미리보기","기본 표정","이 화면에서만","옷은 상황과 친밀도에 따라 바뀌고 발표 중엔 그대로예요.","의상 옷 변경 얼굴 용순이 보기 표정 미리 보기 자동"),
  voiceBrowserFallback: item("sound","연결 실패 시 기기 음성",yes(D.voiceBrowserFallback),"다음 재생","직접 켜야 기기 음성을 써요. 하은 미리듣기에는 적용되지 않아요.","기본 대체 하은 음성 소리 실패 목소리 대사 읽기 브라우저"),
  saveVideo: item("record","녹화·녹음 저장",yes(D.saveVideo),"다음 연습","이 기기에만 저장해요. 600 MB가 넘으면 오래된 녹화·녹음부터 지워요.","저장 동영상 영상 녹화 녹음 용량 개인정보 파일 소리 마이크 로컬"),
  useCamera: item("record","카메라 사용",yes(D.useCamera),"다음 연습 준비","시선과 자세를 기기에서 분석해요. 켜면 MediaPipe가 사용량과 성능 통계를 Google에 보내요.","비디오 미리보기 카메라 촬영 영상 마이크 권한 거부 차단 개인정보 시선 얼굴 방향 표정 손동작"),
  useStt: item("record","받아쓰기",yes(D.useStt),"다음 연습","브라우저가 음성을 Google·Apple로 보낼 수 있어요. 끄면 속도와 군말은 측정할 수 없어요.","음성 인식 STT 발음 전송 속도 구글 애플 마이크 개인정보 권한 텍스트"),
  speech: item("talk","용순이의 말투","한 번 물어보기","다음 대사","허용하기 전에는 존댓말을 써요. 어떤 선택도 점수에 영향을 주지 않아요.","반말 동의 말 놓기 존댓말 존대 대화 허용 관계 호칭"),
  allowVocative: item("talk","이름에 ‘아·야’ 붙이기",yes(D.allowVocative),"5단계부터","반말을 허용했을 때만 이름을 더 가깝게 불러요.","호칭 이름 부르는 반말"),
  name: item("talk","나를 부를 이름",D.name,"다음 대사","용순이가 이 이름으로 불러요. 비우거나 ‘발표자’로 두면 이름 없이 말해요. 최대 10자예요.","호칭 내 이름 별명 사용자 닉네임 프로필"),
  rememberPractice: item("talk","연습 내용 기억",yes(D.rememberPractice),"다음 대사","첫 문장을 여는 방식과 지난 연습 항목을 떠올려요.","이전 지난번 기억 잊기 삭제 시작 도입 방식 회상"),
  collectMoments: item("talk","새 추억 모으기",yes(D.collectMoments),"지금부터","꺼도 이미 모은 추억은 기록에 남아요.","저장 수집 추억"),
  skyToday: item("talk","오늘의 날씨","선택 안 함","오늘만","직접 고른 날씨만 기기에 저장해요. 위치를 수집하지 않아요.","하늘 날씨"),
  remindOn: item("alerts","연습 알림",yes(D.remindOn),"다음 알림 확인","연습하지 않은 날에만 하루 한 번까지 알려요.","알림 리마인더 통지 불러 주기 푸시 시간 시각 알람"),
  remindHour: item("alerts","알림을 받을 시각",D.remindHour+"시","다음 알림 확인","선택한 시각 이후에 알려요.","알림 시간 몇 시 허용 통지 푸시 알람 권한"),
  pace: item("plan","목표 말하기 속도",D.paceMin+"~"+D.paceMax,"다음 연습","분당 음절 수예요. 적용을 누르면 기록의 기준선도 바뀌어요.","빠르기 목표 음절 수 최소 최대 하한 상한 속도 말 빠르기"),
  researchTopic: item("plan","연구 주제","비어 있음","다음 대사","대화에 참고할 주제예요. 비우면 언급하지 않아요. 최대 30자예요.","발표 주제 연구 내용 프로필 지우기"),
  talkDate: item("plan","다음 발표일","미지정","다음 대사","발표까지 남은 날을 대화에 반영해요.","디데이 d-day 날짜 일정 기한 달력 발표일 프로필"),
  drive: item("store","Google Drive","기기에만 저장","직접 저장할 때","연결해도 파일을 자동으로 올리지 않아요.","구글 드라이브 구글드라이브 내 대본 계정 cloud 클라우드 대본 내려받기 불러오기 업로드 백업 파일 동영상 저장"),
  backup: item("store","이 기기 백업","직접 실행","누를 때","기록과 대본, 설정을 JSON으로 받아요. 녹화·녹음 파일은 포함되지 않아요.","백업 내보내기 데이터 내려받기 로컬 저장 복사"),
  erase: item("store","기기 데이터 삭제","유지","확인 후 즉시","기록과 설정을 지워요. 이 작업은 되돌릴 수 없어요.","기록 삭제 초기화 비우기 모두 지우기 위험"),
  engine: item("advanced","심층 리뷰 방식","끔","다음 리뷰 요청","모의 리뷰는 전송 없이 예시만 보여요. 외부 리뷰는 전송 내용을 먼저 확인해요.","고급 분석 피드백 엔진 AI 모의 codex claude 코덱스 클로드"),
  sendFrames: item("advanced","리뷰에 사진 첨부",yes(D.sendFrames),"다음 연습","질문과 종료 때 사진을 최대 4장 준비해요. 리뷰를 직접 요청할 때만 함께 보내요.","보안 사진 이미지 영상 캡처 개인정보 전송 프레임 심층 리뷰"),
  bridgeUrl: item("advanced","PC 리뷰 서버 주소","비어 있음","다음 요청","본인이 관리하는 서버만 연결하세요. 비워 두면 기기 연습은 그대로 쓸 수 있어요.","브리지 다리 주소 고급 심층 리뷰 연결 pc 서버 https url"),
} as const;
export type Pref = keyof typeof PREFS;
const clean = (value: string) => value.toLowerCase().replace(/[\s·.\-\/]/g,"");
export function searchPrefs(text: string, group: Group): Pref[] {
  const q = clean(text);
  const terms = text.toLowerCase().split(/\s+/).map(clean).filter(Boolean);
  const keys = Object.keys(PREFS) as Pref[];
  if (!q) return keys.filter(k => PREFS[k].group === group);
  const hits = keys.filter(key => {
    const {label,keywords} = PREFS[key];
    const tags = clean(label+" "+keywords);
    return tags.includes(q) || terms.every(word=>tags.includes(word));
  });
  return hits;
}

export function paceValue(low: string, high: string) {
  if (![low,high].every(v=>/^\d+$/.test(v) && Number.isSafeInteger(+v) && +v>0)) return null;
  return +low<+high ? {paceMin:+low, paceMax:+high} : null;
}

export function validAddress(value:string) {
  if (!value.trim()) return true;
  try { bridgeBase(value.trim(),true); return true; } catch { return false; }
}

// Only undo changed keys; never restore an old snapshot of a practice or a Drive queue.
export function applyPref(d:AppData, patch:Partial<Settings>): AppData {
  const s={...d.settings,...patch};
  if ("voiceBrowserFallback" in patch) s.deviceVoiceConsent = patch.voiceBrowserFallback ? 1 : undefined;
  for (const k of ["researchTopic","talkDate"] as const) if (k in patch)
    s.clearedContext = { ...s.clearedContext, [k]: !s[k].trim() };
  return {...d,settings:s, ...(patch.rememberPractice===false?{openingMemory:undefined}:{})};
}
export function snapshot(d:AppData, patch:Partial<Settings>) {
  const fields = Object.keys(patch) as (keyof Settings)[];
  return Object.fromEntries(fields.map(k=>[k,d.settings[k]])) as Partial<Settings>;
}

export function reverseSpeech(d:AppData){
  const mode:SpeechMode=speechMode(d), name=d.settings.allowVocative;
  return (x:AppData) => {
    const changed=changeSpeech(x,mode);
    return {...changed,settings:{...changed.settings,allowVocative:name}};
  };
}

