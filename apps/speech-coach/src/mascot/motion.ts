import type { Emotion } from "../lib/types.ts";
import { OUTFITS, POSE, type Outfit } from "../lib/mascotKeys.ts";
import { Physics, wardrobeMix, type Parameters } from "./v4/rig.js";
import config from "./v4/presets.json" with { type: "json" };

const { ranges, style } = config;

export type Signal = {
  emotion: Emotion;
  outfit: Outfit;
  talking: boolean;
  level: number;
  listenLevel?: number;
  intensity: number;
};

const keys = Object.keys(ranges) as (keyof Parameters)[];
const neutral = Object.fromEntries(keys.map((k) => [k, ranges[k][2]])) as Parameters;
// 고유 원화가 없는 내부 신호는 같은 표정에서 시선·눈썹·고개를 조금씩 바꾼다.
const accents: Partial<Record<Emotion, Partial<Parameters>>> = {
  thinking: { z: -4, x: -3, eyeX: 0.48, eyeY: 0.42, form: -0.12 },
  professor: { x: 0, z: 1, browL: -0.3, browR: -0.3, eyeX: 0, form: 0.02 },
  question: { z: 6.9, browL: 0.54, mouth: 0.16 },
  surprised: { y: 3, mouth: 0.28, browL: 0.56, browR: 0.54, form: -0.14 },
  sleepy: { eyeL: 0.35, eyeR: 0.35, y: -4, z: 4, form: 0 },
  encourage: { y: 1, z: 2, browL: 0.38, browR: 0.38, mouth: 0.24, form: 0.62 },
};

// 지연·도달 시각(초). 먼저 시선을 옮기고, 눈꼬리가 웃은 뒤 눈을 감는다.
// 얼굴의 고정 기준점은 유지한다. 의상과 호흡은 이 시간표를 따르지 않는다.
type Window = readonly [number, number];
const timing: Partial<Record<keyof Parameters, Window>> = {
  eyeX: [0, 0.217],
  eyeY: [0, 0.217],
  browL: [0.012, 0.25],
  browR: [0.012, 0.25],
  smile: [0.02, 0.265],
  sad: [0.02, 0.285],
  eyeL: [0.055, 0.315],
  eyeR: [0.055, 0.315],
  form: [0.05, 0.32],
  pout: [0.05, 0.32],
  mouth: [0.075, 0.345],
  x: [0.035, 0.385],
  y: [0.045, 0.41],
  z: [0.06, 0.42],
  body: [0.075, 0.49],
  blush: [0.055, 0.45],
};

function ease(t: number, start: number, end: number) {
  const v = Math.min(1, Math.max(0, (t - start) / (end - start)));
  return v * v * (3 - 2 * v);
}

function volume(v = 0) {
  return Number.isFinite(v) ? Math.max(0, Math.min(1, v)) : 0;
}

function target(e: Emotion): Parameters {
  return { ...neutral, ...style[POSE[e]], ...accents[e] };
}

function blend(from: Parameters, to: Parameters, age: number) {
  if (age >= 0.49) return to;
  const pose = { ...from };
  for (const k of keys) {
    const [start, end] = timing[k] ?? [0, 0.38];
    pose[k] += (to[k] - from[k]) * ease(age, start, end);
  }
  return pose;
}

const blinks = [2.11, 5.58, 5.94, 9.68, 14.69];

// 한 인스턴스를 계속 써야 전환 도중 신호가 바뀌어도 직전 자세와 머리카락 관성이 이어진다.
export function motion(initial: Signal) {
  const physics = new Physics();
  let pose = target(initial.emotion),
    from = pose,
    to = pose;
  let weights = OUTFITS.map((k) => Number(k === initial.outfit));
  let before = weights;
  let outfit = initial.outfit,
    emotion = initial.emotion;
  let now = 0,
    changed = 0,
    dressed = -1,
    blink = -1,
    nextBlink = 0;
  let voice = 0,
    listen = 0,
    nod = 0;

  return (input: Signal, elapsed: number) => {
    // 느린 프레임이나 숨겨졌다 다시 열린 탭에서 표정의 중간 단계를 건너뛰지 않는다.
    const dt = Math.min(0.05, Math.max(0, elapsed));
    if (input.outfit !== outfit) {
      before = weights;
      dressed = now;
      outfit = input.outfit;
    }
    if (input.emotion !== emotion) {
      changed = now;
      emotion = input.emotion;
      from = pose;
      to = target(emotion);
    }
    now += dt;
    const age = now - changed;
    weights = wardrobeMix(now, before, OUTFITS.indexOf(outfit), dressed);
    pose = blend(from, to, age);
    const p = { ...pose };
    const amp = input.intensity;
    p.breath += amp * 0.46 * Math.sin(now * 1.7);
    p.z += amp * Math.sin(now * 1.15);
    p.x += amp * 1.3 * Math.sin(now * 0.78);
    p.eyeX += amp * 0.06 * Math.sin(now * 1.47);

    // 표정으로 눈을 감는 동안 새 깜빡임을 중첩하지 않는다. 이미 시작한 깜빡임은 마친다.
    const scheduled = blinks[nextBlink % blinks.length] + 16.47 * Math.floor(nextBlink / blinks.length);
    if (now >= scheduled) {
      if (age >= 0.49 && p.eyeL > 0.6 && p.eyeR > 0.6) blink = now;
      nextBlink++;
    }
    const t = now - blink;
    const open = 1 - ease(t, 0, 0.085) + ease(t, 0.12, 0.245);
    p.eyeL *= open;
    p.eyeR *= open;

    const listening = !input.talking && (emotion === "listening" || emotion === "nod");
    listen += ((listening ? volume(input.listenLevel) : 0) - listen) * (1 - Math.exp(-dt / 0.15));
    const gesture = emotion === "nod" && age < 0.84 ? Math.sin((age * Math.PI) / 0.84) ** 2 : 0;
    nod += (gesture - nod) * (1 - Math.exp(-dt / 0.062));
    p.y -= amp * (6.4 * nod + 2.7 * listen);

    // 발표자의 마이크는 위 경청 반응에만 쓰고 입에는 코치 발화 신호만 더한다.
    const pulse = 0.21 + 0.13 * Math.sin(now * 22) + 0.06 * Math.sin(now * 14);
    const speech = input.talking ? Math.min(0.63, volume(input.level) || pulse) : 0;
    voice += (speech - voice) * (1 - Math.exp(-dt / (input.talking ? 0.068 : 0.09)));
    p.mouth += voice * (1 - p.mouth) * 0.85;
    for (const k of keys) {
      const [lo, hi] = ranges[k];
      p[k] = Math.min(hi, Math.max(lo, p[k]));
    }
    return { pose: p, dynamics: physics.update(p, now, dt), weights };
  };
}
