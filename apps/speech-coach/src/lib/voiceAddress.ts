import { speechWindow, spokenText, stripMarkup, type VoiceLine } from "./voicePacing.ts";

interface Accent {
  start: number;
  end: number;
  gain: number;
  join: number;
  skip: number;
  blend: number;
}

const units = (s: string) => (s.match(/[가-힣a-z0-9]/gi) ?? []).length;

/**
 * 하은의 한 번짜리 합성 안에서만 호칭을 찾는다. 타임코드가 없으므로 유성 구간의 음절
 * 비중을 이용한다. 경계가 불확실하면 무음을 접지 않고 짧은 강세만 준다.
 * 한 채널이라도 발음이 있으면 그 프레임은 무음으로 세지 않는다.
 */
export function locateAddress(line: VoiceLine, channels: Float32Array[], rate: number): Accent | null {
  if (!line.address || !channels.length || !rate) return null;
  const text = stripMarkup(spokenText(line));
  const word = line.address.replace(" ", "");
  const at = text.indexOf(word);
  if (at < 0 || !/^[가-힣]{1,4}님$/.test(word)) return null;
  const before = units(text.slice(0, at));
  const after = text.slice(at + word.length);
  const count = units(text);
  const frame = Math.round(rate / 100);
  const { rms } = speechWindow(channels[0], rate);
  for (let c = 1; c < channels.length; c++) {
    const other = speechWindow(channels[c], rate).rms;
    for (let i = 0; i < rms.length; i++) rms[i] = Math.max(rms[i], other[i]);
  }
  const threshold = Math.max(0.001, Math.min(0.003, rms.reduce((a, b) => Math.max(a, b), 0) * 0.012));
  const active: number[] = [];
  for (let i = 0; i < rms.length; i++) if (rms[i] >= threshold) active.push(i);
  if (active.length < count * 4) return null;
  // '요즘 (쉼) 용훈님 발표…'에서는 이름 앞 숨을 그대로 두고 첫 음절부터 강조한다.
  function quietBoundary(expected: number, unit: number) {
    let found = 0;
    for (let i = 1; i < active.length; i++) {
      if (Math.abs(i - expected) > unit * 0.95) continue;
      const quiet = active[i] - active[i - 1] - 1;
      if (quiet < 10 || quiet > 48) continue;
      if (found) return 0;
      found = i;
    }
    return found;
  }
  const firstUnit = active.length / count;
  const first = before ? quietBoundary(firstUnit * before, firstUnit) || Math.round(firstUnit * before) : 0;
  const start = active[first] * frame;
  const unit = (active.length - first) / (count - before);
  const expected = first + unit * word.length;
  let boundary = Math.round(expected);
  let join = 0, skip = 0;
  const blend = Math.round(rate * 0.005);
  // 100~480ms의 조용한 구간이 호칭 바로 뒤에 하나만 있고 뒷말이 이어질 때만.
  // 양쪽 30ms 이상을 지켜 '님' 받침과 다음 초성을 보존한다.
  if (/^\s+[가-힣]/.test(after) && !line.text.includes("[[pause")) {
    const match = quietBoundary(expected, unit);
    if (match) {
      boundary = match;
      join = (active[boundary - 1] + 4) * frame;
      const resume = (active[boundary] - 3) * frame - blend;
      skip = resume - join;
    }
  }
  const end = Math.min(channels[0].length, (active[boundary - 1] + 1) * frame);
  if (end - start < 0.07 * rate * word.length || end - start > 0.36 * rate * word.length) return null;
  // 원래 피크가 높은 음성도 클리핑 없이, 양 채널에는 똑같은 강세를 준다.
  let peak = 0;
  for (const data of channels) for (let i = start; i < end; i++) peak = Math.max(peak, Math.abs(data[i]));
  return { start, end, gain: Math.max(1, Math.min(1.28, 0.96 / peak)), join, skip, blend };
}

/** 길이와 양 끝점을 고정한 미세한 높낮이 곡선. 앞은 반음 이내로 올리고 '님'에서 내려온다. */
export function renderAddress(input: Float32Array, output: Float32Array, plan: Accent) {
  const { start, end, gain, join, skip, blend } = plan;
  output.set(input.subarray(0, skip ? join : input.length));
  if (skip) {
    output.set(input.subarray(join + skip), join);
    for (let i = 0; i < blend; i++) {
      const t = i / (blend - 1);
      output[join + i] = input[join + i] * (1 - t) + output[join + i] * t;
    }
  }
  const length = end - start - 1;
  for (let i = start; i < end; i++) {
    const t = (i - start) / length;
    const pos = i + length * 0.008 * Math.sin(Math.PI * t) ** 2;
    const k = Math.floor(pos);
    const sample = input[k] + (input[Math.min(end - 1, k + 1)] - input[k]) * (pos - k);
    const mix = Math.min(1, t / 0.12, (1 - t) / 0.32);
    output[i] = sample * (1 + (gain - 1) * mix * mix * (3 - 2 * mix));
  }
}

/** 캐시에 남는 원본은 수정하지 않는다. 립싱크·후속 예약은 새 파형을 기준으로 한다. */
export function voiceWithAddress(ac: AudioContext, buf: AudioBuffer, line: VoiceLine) {
  if (!line.address) return buf;
  const channels = Array.from({ length: buf.numberOfChannels }, (_, i) => buf.getChannelData(i));
  const plan = locateAddress(line, channels, buf.sampleRate);
  if (!plan) return buf;
  const result = ac.createBuffer(buf.numberOfChannels, buf.length - plan.skip, buf.sampleRate);
  channels.forEach((input, c) => renderAddress(input, result.getChannelData(c), plan));
  return result;
}
