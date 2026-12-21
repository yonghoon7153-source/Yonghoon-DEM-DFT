import { stripMarkup, type SpeechWindow } from "./voicePacing.ts";

// 모음은 순서와 모양의 단서다. 음량이 낮은 틈에서 음절을 바꾸되 긴 쉼에는 진행하지 않는다.
// 음소 타임코드가 없는 TTS에 쓰는 근사치이며 마이크 신호는 받지 않는다.
const ROUND = [
  0, -0.44, -0.05, -0.43, 0.08, -0.46, 0.06, -0.4, 0.75, 0.41, 0.35, 0.52, 0.76, 0.93, 0.62, 0.6, 0.69, 0.88,
  0.22, -0.25, -0.78,
];
const OPEN = [
  1.2, 0.92, 1.15, 0.91, 1.07, 0.91, 1.06, 0.89, 0.92, 1, 0.87, 0.84, 0.92, 0.71, 0.93, 0.84, 0.73, 0.77,
  0.64, 0.65, 0.65,
];

export function lipTrack(text: string, { rms }: SpeechWindow) {
  const vowels: number[] = [];
  for (const ch of stripMarkup(text)) {
    const code = ch.charCodeAt(0) - 0xac00;
    if (code >= 0 && code < 11172) vowels.push(Math.floor(code / 28) % 21);
    else if (/[0-9a-z]/i.test(ch)) vowels.push(-1);
  }
  const round = new Float32Array(rms.length),
    aperture = new Float32Array(rms.length).fill(1);
  if (!vowels.length) return { round, aperture };
  let weight = 0;
  const position = rms.map((r) => {
    if (r > 0.005) weight += 0.4 + 0.6 * Math.min(1, r / 0.04);
    return weight;
  });
  if (!weight) return { round, aperture };

  let first = 0;
  for (let i = 0; i < vowels.length; i++) {
    const goal = (weight * (i + 1)) / vowels.length;
    let end = first;
    while (end < rms.length && position[end] < goal) end++;
    // 가장 가까운 작은 골을 택한다. 중간 음절이 너무 짧을 때는 탐색하지 않는다.
    let cut = Math.min(rms.length, end + 1);
    if (i === vowels.length - 1) cut = rms.length;
    else {
      let score = Infinity;
      const radius = Math.min(5, Math.floor((weight / vowels.length) * 0.25));
      for (let j = Math.max(first + 1, end - radius); j <= Math.min(end + radius, rms.length - 1); j++) {
        const value = rms[j] + Math.abs(j - end) * 0.008;
        if (value < score) {
          cut = j + 1;
          score = value;
        }
      }
    }
    const vowel = vowels[i];
    for (let j = first; j < cut; j++) {
      if (rms[j] <= 0.005) continue;
      round[j] = ROUND[vowel] ?? 0;
      aperture[j] = OPEN[vowel] ?? 1;
    }
    first = cut;
  }
  return { round, aperture };
}
