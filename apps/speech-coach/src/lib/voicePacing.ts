/** 말풍선 한 개와 같은 단위. 같은 음성이라도 앞 문맥에 따라 쉼만 달라질 수 있다. */
export interface VoiceLine {
  text: string;
  emotion: string;
  newTopic?: boolean;
  linked?: boolean;
  /** 실제로 이름 슬롯을 채운 호칭만. 자막은 원문 그대로 두고 발음에만 사용한다. */
  address?: string;
}

export function stripMarkup(t: string) {
  return t
    .replace(/\[\[[^\]]*\]\]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

/** 주제·인용 속 '교수님'은 건드리지 않고, 명시적인 이름 슬롯만 한 호흡으로 읽는다. */
export function addressIn(template: string, phrase: string, name: string) {
  if (!/^[가-힣]{1,4}$/.test(name) || !template.includes("{name} 님")) return undefined;
  const address = name + " 님";
  return phrase.includes(address) ? address : undefined;
}

export function spokenText({ text, address }: VoiceLine) {
  if (!address) return text;
  const at = text.indexOf(address);
  if (at < 0) return text;
  const after = text.slice(at + address.length).replace(/^[,，]\s*(?=[가-힣])/, " ");
  return text.slice(0, at) + address.replace(" ", "") + after;
}

/** 합성 파일 간 간격이 아니라 실제 끝소리와 다음 첫소리 사이의 시간. */
export function pauseMs(prev: VoiceLine, next: VoiceLine): number {
  if (next.linked) return 0;
  const end = stripMarkup(prev.text).replace(/[”’"')」』]+$/, "");
  if (next.newTopic || /(?:…|\.{3})[.!?]*$/.test(end) || /^…/.test(stripMarkup(next.text))) return 360;
  // 맞장구를 친 뒤에만 가볍게 잇는다. 뒷줄이 짧아도 앞 질문의 여운을 빼앗지 않는다.
  if (/^(?:네|응|맞아(?:요)?|좋아(?:요)?|그렇죠|그래|잘했(?:어|어요))[.!~]*$/.test(end)) return 160;
  const shift = prev.emotion !== next.emotion;
  if (/[.!?。！？]$/.test(end)) return shift ? 340 : /[?？]$/.test(end) ? 330 : 300;
  return shift ? 240 : 200;
}

/** 한 문맥 안에서 표기와 실제 재생이 서로 다른 쉼을 쓰지 않도록 한다. */
export function pauseMarkup(prev: VoiceLine, next: VoiceLine) {
  const gap = pauseMs(prev, next);
  return gap ? ` [[pause ${gap / 1000}]] ` : " ";
}

export interface SpeechWindow {
  rms: number[];
  start: number; // 초. 사용자가 듣는 첫소리
  end: number;
  duration: number;
}

/** 10ms 단위. 내부 쉼은 그대로 두고, 조용한 받침을 위해 양쪽에 별도 여유를 둔다. */
export function speechWindow(data: Float32Array, rate: number): SpeechWindow {
  const rms: number[] = [];
  let peak = 0;
  const step = Math.max(1, Math.round(rate / 100));
  for (let i = 0; i < data.length; i += step) {
    let s = 0;
    const end = Math.min(data.length, i + step);
    for (let j = i; j < end; j++) s += data[j] ** 2;
    const energy = Math.sqrt(s / (end - i));
    rms.push(energy);
    peak = Math.max(peak, energy);
  }
  const duration = data.length / rate;
  const threshold = Math.max(0.001, Math.min(0.006, peak * 0.018));
  const first = rms.findIndex((v) => v >= threshold);
  let last = rms.length - 1;
  while (last >= 0 && rms[last] < threshold) last--;
  if (first < 0 || last - first < 4) return { rms, duration, start: 0, end: duration };
  return { rms, duration, start: (first * step) / rate, end: Math.min(duration, ((last + 1) * step) / rate) };
}

/** Web Audio 시계에 미리 예약한다. 늦게 도착해도 다음 음절을 잘라 따라잡지 않는다. */
export function planClip(window: SpeechWindow, now: number, previousEnd?: number, gap = 0) {
  const lead = Math.min(window.start, 0.04);
  const tail = Math.min(window.duration - window.end, 0.085);
  const offset = window.start - lead;
  const when = Math.max(now + 0.006, (previousEnd ?? now) + gap / 1000 - lead);
  const audibleAt = when + lead;
  const endAt = when + window.end - offset;
  return { when, offset, duration: window.end - offset + tail, audibleAt, endAt };
}
