// Normalised head position. Timing uses a body-independent clock.
// Short acceleration, fast central passage, slightly longer landing.
export const outwardSeconds = .498;
export const returnSeconds = .444;
export function progress(u:number) {
  u = Math.max(0,Math.min(1,u));
  const v = u + .255 * u*(1-u);
  return v*v*v*(10+v*(-15+v*6));
}
export function transfer(initial = 0) {
  let began=-10, span=.4, start=initial, dest=initial, x=initial;
  return function step(target:number, now:number, duration:number) {
    if (target!==dest) {
      began=now; start=x; dest=target;
      // If interrupted, continue from the displayed position.
      span=duration*(.44+.56*Math.sqrt(Math.abs(dest-start)));
    }
    const u=(now-began)/span;
    x=start+(dest-start)*progress(u);
    return x;
  }
}

import { posture, type Attention } from "./posture.ts";
import { isSmile, smileHold, smileReturn } from "./smile.ts";
import type { Emotion } from "../lib/types.ts";
import { OUTFITS, POSE, type Outfit } from "../lib/mascotKeys.ts";
import { Physics, wardrobeMix, type Parameters, type FramePose } from "./rig/rig.js";
import config from "./rig/presets.json" with { type: "json" };

const { ranges, style } = config;

export type Signal = {
  emotion: Emotion;
  outfit: Outfit;
  attention?: Attention;
  talking: boolean;
  level: number;
  voiceDriven?: boolean; // 음성 트랙의 무음과 글자만 보여 주는 모드를 구분한다.
  round?: number;
  aperture?: number;
  listenLevel?: number;
  presenting?: boolean; // 발표 중에는 마이크 연결이나 코치 음성 설정과 관계없이 시선을 유지한다.
  entryFront?: boolean; // One-time neutral portrait on the home screen.
  afterLine?: boolean; // 홈·리포트의 마지막 줄을 다 읽었을 때만 고개를 편하게 돌린다.
  intensity: number;
};

const keys = Object.keys(ranges) as (keyof Parameters)[];
const neutral = {} as Parameters;
for (const k of keys) neutral[k] = ranges[k][2];
// 고유 원화가 없는 내부 신호는 같은 표정에서 시선·눈썹·고개를 조금씩 바꾼다.
const accents: Partial<Record<Emotion, Partial<Parameters>>> = {
  listening:{form:.055,eyeX:-.12,browL:.36,browR:.32,z:2.8},
  nod:{eyeL:.71,eyeR:.71,form:.42,smile:.53,browL:.1,browR:.12,z:-1.8,blush:.25},
  thinking:{z:-5,x:7.2,eyeX:.83,eyeY:.59,eyeL:.75,eyeR:.78,browL:-.18,browR:.41,form:-.14,pout:.32},
  professor:{x:0,y:-1.8,z:0,browL:-.48,browR:-.45,eyeL:.77,eyeR:.77,eyeX:0,eyeY:.06,form:-.08},
  question:{x:2.2,z:6.9,browL:.75,browR:-.08,eyeL:1,eyeR:.78,mouth:.25,form:.04,pout:.41},
  surprised:{x:1,y:3.8,z:-1,mouth:.57,browL:.78,browR:.78,form:-.07,pout:1,blush:.16},
  sleepy:{x:3,eyeL:.24,eyeR:.24,y:-4,z:4,form:.04,eyeY:-.34,browL:.12,browR:.15},
  encourage:{y:1,z:3.5,browL:.34,browR:.39,eyeL:.84,eyeR:.84,mouth:.32,form:.78,smile:.52,blush:.4},
  worried:{browL:.43,browR:.46,eyeL:.87,eyeR:.87,eyeY:.08,form:-.54,sad:1,mouth:.13},
  proud:{y:3.3,z:-3.7,eyeX:.08,eyeY:-.19,eyeL:.96,eyeR:.88,browL:.37,browR:-.19,form:.84,smile:.72,blush:.21},
  cheer:{eyeL:1,eyeR:1,smile:.7,form:.91,blush:.53,browL:.62,browR:.61,mouth:.68},
  praise:{smile:1,mouth:.47,blush:.5,form:.86},
  shy:{eyeX:.62,eyeY:-.42,eyeL:.68,eyeR:.68,blush:.94,form:.31,smile:.21},
  affectionate:{eyeL:.06,eyeR:.06,smile:.92,form:.62,blush:.58,z:5.2},
  sulky:{eyeX:-.48,eyeL:.89,eyeR:.04,browL:-.37,browR:-.23,blush:.56,pout:.87,form:-.34},
};

// 지연·도달 시각(초). 먼저 시선을 옮기고, 눈꼬리가 웃은 뒤 눈을 감는다.
// 얼굴의 고정 기준점은 유지한다. 의상과 호흡은 이 시간표를 따르지 않는다.
type Window = readonly [number, number];
const lidWindow = [0.055, 0.315] as const;
const timing: Partial<Record<keyof Parameters, Window>> = {
  eyeX: [0, 0.30],
  eyeY: [0, 0.30],
  browL: [0.012, 0.316],
  browR: [0.012, 0.316],
  smile: [0.02, 0.265],
  sad: [0.02, 0.285],
  eyeL: lidWindow,
  eyeR: lidWindow,
  form: [0.05, 0.365],
  pout: [0.05, 0.32],
  mouth: [0.075, 0.379],
  x: [0.035, 0.49],
  y: [0.045, 0.41],
  z: [0.06, 0.45],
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

// Reduced motion uses one frozen, centered drawing per expression without
// running the blink, gaze, voice or pose clocks.
export function stillExpression(emotion: Emotion): FramePose {
  if (emotion === "idle") return { ...neutral };
  return { ...target(emotion), x: 0, y: 0, z: target(emotion).z*.86, body: 0, breath: neutral.breath };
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

const follow = (from: number, to: number, seconds: number, dt: number) =>
  from + (to - from) * (1 - Math.exp(-dt / seconds));

// 놀라거나 활짝 웃은 순간의 입·눈을 새 대사가 올 때까지 고정하지 않는다.
// 이 상태도 다음 표정의 출발점이 된다.
function settle(e: Emotion, pose: Parameters, age: number) {
  if (age <= 0.9 || isSmile(e)) return pose;
  if (e === "sulky") {
    const t=ease(age,.90,1.62);
    return {...pose, eyeL:pose.eyeL+(.84-pose.eyeL)*t,eyeR:pose.eyeR+(.84-pose.eyeR)*t};
  }
  if (!pose.mouth) return pose;
  return { ...pose, mouth: pose.mouth * (1 - ease(age, 0.9, 1.85)) };
}

// 마지막 표정은 남겨 두고, 가끔 원화 방향으로 몸을 풀었다가 다시 눈을 맞춘다.
// 다시 듣기를 누르거나 다른 표정이 오면 진행 중이던 회전만 서서히 거둔다.
function fixation(seconds: number, duration: number) {
  // A small shared saccade. At 1254 px it stays under 2 px. No overshoot
  // or residual offset after the cranium reaches its target.
  return ease(seconds, -0.081, 0.059) * (1 - ease(seconds, 0.059, duration * 0.73));
}

function afterLineTurn(random: () => number) {
  const angular = transfer();
  let next = 0, start = -10, back = -5, amount = 0, cue = -10;
  return (enabled: boolean, now: number, dt: number) => {
    if (!enabled) next = 0;
    else if (!next) {
      next = now + 3.8 + 2.5 * random();
      start = cue = next;
    } else if (now >= next) {
      cue = next;
      start = now;
      back = now + 2.6 + 1.4 * random();
      next = back + 10 + 9 * random();
    }
    const previous = amount;
    const outward = enabled && now >= start && now < back;
    amount = angular(Number(outward),now,outward?outwardSeconds:returnSeconds);
    const lead = enabled ? .27*(progress((now-start+.094)/outwardSeconds)
      * (1-progress((now-back+.088)/returnSeconds))-amount) : 0;
    // The previous cue starts *at* the scheduled turn. Use the pending
    // timestamp too so the eyes can acquire the target before the first step.
    const orient = enabled ? fixation(now - cue, outwardSeconds)
      + (next > start ? fixation(now - next, outwardSeconds) : 0)
      - (back > start ? fixation(now - back, returnSeconds) : 0) : 0;
    return { amount, lead, orient, moving: Math.abs(amount - previous) > dt * 0.1 };
  };
}

// 연출로 눈을 감을 때만 자동 깜빡임과 조율한다. 타이머와 난수 소비는 그대로
// 두어 숨, 고개, 시선과 포니테일에 동일한 시각과 난수가 전달되도록 한다.
function blinkHandoff() {
  let previous: Emotion | undefined, last = 1;
  let protectedUntil = -1, seenBlink = -1, absorbed = false;
  let join: { start: number; opened: number; followBlink: boolean } | undefined;
  return (p: FramePose, emotion: Emotion, age: number, now: number,
          blink: number, speed: number, lid: number, goal: number) => {
    const t = (now - blink) / speed;
    const opening = ease(t, 0.135, 0.265);
    const open = 1 - ease(t, 0, 0.078) + opening;
    const left = p.eyeL, right = p.eyeR;

    // 웃음에서 자연스럽게 뜨는 도중 밀려 있던 자동 깜빡임만 소진한다.
    if (emotion === "praise" && age >= 0.24 && age < 1.85) protectedUntil = now + 0.26;
    if (emotion !== previous) {
      if ((previous === "sleepy" || previous === "praise") && last < 0.65 && goal >= 0.8) {
        protectedUntil = Math.max(protectedUntil, now - age + 0.72);
      }
      const entry = (now - age - blink) / speed;
      const during = !absorbed && entry >= 0 && entry < 0.265;
      // 감기는 도중 표정이 바뀌면 원래대로 끝까지 감은 뒤 새 표정까지만 연다.
      // 이미 열리던 중이면 직전 눈높이가 출발점이다. 연속 요청도 그 위치를 잇는다.
      join = (during && goal < 1) || join
        ? { start: during && entry < 0.135 ? 0 : last,
            opened: ease(entry, 0.135, 0.265), followBlink: during }
        : undefined;
      previous = emotion;
    }
    if (seenBlink !== blink) {
      seenBlink = blink;
      absorbed = now < protectedUntil;
    }
    if (age >= lidWindow[1]) join = undefined;

    let l = left * (absorbed ? 1 : open);
    let r = right * (absorbed ? 1 : open);
    if (join && (!join.followBlink || t >= 0.135)) {
      const { start, opened, followBlink } = join;
      const progress = followBlink && start < goal && opened < 1
        ? volume((opening - opened) / (1 - opened))
        : ease(age, ...lidWindow);
      const limit = (start + (goal - start) * progress) * lid;
      l = Math.min(l, limit);
      r = Math.min(r, limit);
    }
    if (l !== left * open || r !== right * open) p.blinkKey = [left * open, right * open];
    last = l / lid;
    p.eyeL = l;
    p.eyeR = r;
    return t;
  };
}


// 작은 숨, 눈맞춤, 웃음기가 서로 같은 박자로 반복되지 않게 한다.
function presence(random: () => number, frontEntry: boolean) {
  const restTurn = afterLineTurn(random);
  const idleAngle = transfer(frontEntry ? 1 : 0);
  const handoff = blinkHandoff();
  let due = 1.65 + 0.73 * random(),
    blink = -1,
    speed = 1,
    allowPair = false;
  let nextLook = 3.2 + random() * 2.4,
    look = -2,
    hold = 0,
    side = 0,
    gaze = 0;
  let meet = frontEntry ? 1 : 0,
    warmth = 0,
    focus = 0,
    sinceSpeech = 1,
    leadingLook = 0;
  return (p: FramePose, input: Signal, now: number, dt: number, age: number, amp: number, goal: number) => {
    const { emotion, talking } = input;
    // 홈의 마지막 끄덕임은 다시 대기로 돌아오지만 발표 중의 끄덕임은 시선을 유지한다.
    const attending = emotion === "listening" || input.presenting === true;
    sinceSpeech = talking ? 0 : sinceSpeech + dt;
    const resting =
      !attending &&
      sinceSpeech > 0.75 &&
      age > 0.85 &&
      (emotion === "idle" ||
        emotion === "nod" ||
        emotion === "affectionate" ||
        emotion === "encourage" ||
        emotion === "praise");
    // 들숨은 조금 빠르게, 날숨은 길게. 매 호흡의 속도와 깊이가 따로 변한다.
    const phase = 1.61 * now + 0.44 * Math.sin(0.39 * now) + 0.19 * Math.sin(0.91 * now);
    const breath = Math.sin(phase) + 0.12 * Math.sin(2 * phase + 0.2);
    p.breath += amp * (0.34 + 0.055 * Math.sin(now * 0.53)) * breath;
    p.z += amp * (0.52 * Math.sin(now * 1.09) + 0.23 * Math.sin(phase - 0.4));
    const headDrift = amp * (0.88 * Math.sin(now * 0.77) + 0.24 * Math.sin(now * 0.31));
    if (now >= nextLook) {
      if (resting && now - blink > 0.32) {
        look = now;
        side = (random() < 0.5 ? -1 : 1) * (0.25 + random() * 0.14);
        hold = 0.38 + 0.36 * random();
        nextLook = now + 5.2 + 4.4 * random();
      } else nextLook = now + 1.2 + random();
    }
    const lt = now - look;
    const glance = side * ease(lt, 0, 0.14) * (1 - ease(lt, hold, hold + 0.21));
    const turn = restTurn(!!input.afterLine && resting && emotion !== "idle", now, dt);
    const aim = glance * (1 - turn.amount) + 0.85 * turn.lead;
    gaze = follow(gaze, resting ? aim : 0, 0.048, dt);
    focus = follow(focus, attending || emotion === "nod" ? 1 : 0, 0.083, dt);
    p.eyeX *= 1 - 0.8 * focus;
    p.eyeY *= 1 - 0.74 * focus;
    p.eyeX += amp * (gaze + 0.022 * Math.sin(now * 1.47));
    p.eyeY -= amp * (Math.abs(gaze) * 0.31 + 0.013 * Math.sin(now * 1.85));
    // 승인 원화에서 출발해 눈을 맞추고 잠깐 시선을 돌린다. 발표 때에는 정면을 유지한다.
    // 호흡과 같은 위상으로 매번 고개를 돌리지 않게 한다.
    const window = (now + 0.31 * Math.sin(now * 0.58) + 1.32 * Math.sin(now * 0.144)) % 13.7;
    // Preserve long rests. Only the head crossing uses a short motion clip.
    // A separate clock keeps breathing, blinks, phonemes and spring dt unchanged.
    const faceOn = ((frontEntry && now < 1.85 || window >= 1.84) && window < 10.44) && emotion === "idle";
    // Estimate phase in seconds only for the glance. The independent head
    // clock and R7.1 spring inputs are unchanged.
    const rate = 1 + .31 * .58 * Math.cos(now * .58) + 1.32 * .144 * Math.cos(now * .144);
    const returning = frontEntry && now < 2.2 ? 0 : fixation((window - 1.84) / rate, returnSeconds);
    const point = emotion === "idle" ? fixation((window - 10.44) / rate, outwardSeconds) - returning : 0;
    // Keep ordinary glances from pulling the gaze the other way during a turn.
    // Smaller than an independent side glance. Never initiate one mid-phrase.
    const orient = .14 * point + .106 * turn.orient;
    const glanceX = gaze - turn.lead * .85;
    const competingLook = ease(Math.abs(orient), 0, .10) * glanceX;
    const steer = orient * glanceX >= 0
      ? Math.sign(orient) * Math.max(0, Math.abs(orient) - Math.abs(glanceX))
      : orient - competingLook * .82;
    leadingLook = attending ? 0 : sinceSpeech <= .4 ? follow(leadingLook, 0, .028, dt) : steer;
    p.eyeX += amp * leadingLook;
    const previous = meet;
    const space = .018*Math.sin(now*0.08);
    meet = amp * idleAngle(Number(faceOn), now, faceOn ? returnSeconds+space : outwardSeconds+space);
    p.x *= 1 - meet;
    p.x += amp * turn.amount * (10 - p.x);
    p.body += amp * turn.amount * 0.55;
    // During a full look, give the face a definite landing. The drift clock
    // still runs, then eases in during longer unoccupied rests.
    const rest = emotion === "idle" ? 0.32 * (ease(window,3.25,4.28)*(1-ease(window,9.32,10.42))
      + ease(window,11.85,12.87)*(1-ease(window,12.98,13.68))) : 1;
    p.x += rest * (amp * gaze * 1.75 + headDrift * (1 - 0.8 * focus));
    warmth = follow(
      warmth,
      resting ? 0.46 + 0.3 * Math.sin(now * 1.33) + 0.24 * Math.sin(phase * 0.42) : 0,
      0.23,
      dt,
    );
    const lift = warmth * amp;
    p.browL += 0.078 * lift;
    p.browR += 0.057 * lift;
    p.form += 0.072 * lift;
    p.smile += 0.06 * lift;
    // 시선이 먼 곳으로 갈 때만 눈꺼풀이 조금 내려오며 양쪽을 함께 감는다.
    const lid = 1 - amp * (0.055 * Math.abs(gaze) + 0.008 * warmth * (1 - focus));
    p.eyeL *= lid;
    p.eyeR *= lid;

    // 말의 강세가 지나가길 잠깐 기다린다. 원래 눈을 감고 있는 표정에는 겹치지 않는다.
    if (
      now >= due &&
      // 발표자의 음량에 따라 경청과 끄덕임이 빠르게 바뀌어도 눈은 같은 상태다.
      (age >= 0.5 || (input.presenting && (emotion === "listening" || emotion === "nod"))) &&
      Math.min(p.eyeL, p.eyeR) > 0.64 &&
      (!talking || input.level < 0.16 || now - due > 0.33)
    ) {
      blink = now;
      speed = 0.93 + 0.15 * random();
      const pair = allowPair && !talking && random() < 0.075;
      due = now + (pair ? 0.34 + 0.09 * random() : 2.55 + 3.5 * random());
      allowPair = !pair;
    }
    const t = handoff(p, emotion, age, now, blink, speed, lid, goal);
    return Math.abs(leadingLook) > .001 || turn.moving || t < 0.27 || (lt < hold + 0.37 && Math.abs(gaze) > 0.001) || Math.abs(previous - meet) > dt * 0.91;
  };
}

// 한 인스턴스를 계속 써야 전환 도중 신호가 바뀌어도 직전 자세와 머리카락 관성이 이어진다.
export function motion(initial: Signal, random = Math.random) {
  const frontEntry = !!initial.entryFront;
  const animatePresence = presence(random, frontEntry);
  const physics = new Physics();
  let pose = frontEntry ? { ...neutral } : target(initial.emotion),
    from = pose,
    to = target(initial.emotion);
  let restingFace: Emotion = "idle";
  const move = posture();
  let weights = OUTFITS.map((k) => Number(k === initial.outfit));
  let before = weights;
  let outfit = initial.outfit,
    emotion = initial.emotion;
  let now = 0,
    changed = 0,
    dressed = -1;
  let audioMix = 0,
    quiet = 1,
    accent = -1,
    emphasis = 0;
  let rounding = 0,
    voice = 0,
    listen = 0,
    nod = 0;

  return (input: Signal, elapsed: number) => {
    // 느린 프레임이나 숨겨졌다 다시 열린 탭에서 표정의 중간 단계를 건너뛰지 않는다.
    const dt = Number.isFinite(elapsed) ? Math.min(0.055, Math.max(0, elapsed)) : 0;
    if (input.outfit !== outfit) {
      before = weights;
      dressed = now;
      outfit = input.outfit;
    }
    // A brief cue can end before the smile lands. Only defer a return to
    // the preceding rest, never a new line, a different cue or presentation.
    if (!input.afterLine && isSmile(emotion) && input.emotion === restingFace && now > changed &&
        now - changed < smileHold && !input.presenting && !input.talking) {
      input = { ...input, emotion };
    }
    if (input.emotion !== emotion) {
      if (isSmile(input.emotion) && !isSmile(emotion)) restingFace = emotion;
      changed = now;
      emotion = input.emotion;
      from = pose;
      to = target(emotion);
    }
    now += dt;
    const age = now - changed;
    weights = wardrobeMix(now, before, OUTFITS.indexOf(outfit), dressed);
    pose = settle(emotion, blend(from, to, age), age);
    if (isSmile(emotion) && age > smileHold) {
      // Reuse the settled resting pose, so an earlier open mouth never
      // reopens. Speech, blinks and head tracking are applied afterwards.
      const rest = settle(restingFace, target(restingFace), 2);
      const t = ease(age, smileHold, smileHold + smileReturn);
      pose = { ...pose };
      for (const k of ["eyeL","eyeR","eyeX","eyeY","browL","browR",
        "mouth","form","smile","sad","pout","blush"] as const) {
        pose[k] += (rest[k] - pose[k]) * t;
      }
    }
    const p: FramePose = { ...pose };
    const amp = volume(input.intensity);
    const attentive = animatePresence(p, input, now, dt, age, amp, to.eyeL);
    // Return to the painted resting mouth without retaining the
    // periodic warmth lift. Keep the head, breathing and blink clocks.
    if (input.afterLine && emotion === "idle") {
      const release = 1 - ease(age, 0, .32);
      p.form = neutral.form + (p.form-neutral.form)*release;
      p.smile *= release;
      p.blush *= release;
    }
    const listening = !input.talking && (emotion === "listening" || emotion === "nod");
    listen += ((listening ? volume(input.listenLevel) : 0) - listen) * (1 - Math.exp(-dt / 0.15));
    const gesture = emotion === "nod" && age < 0.84 ? Math.sin((age * Math.PI) / 0.84) ** 2 : 0;
    nod += (gesture - nod) * (1 - Math.exp(-dt / 0.062));
    p.y -= amp * (6.4 * nod + 2.7 * listen);

    // 발표자의 마이크는 위 경청 반응에만 쓰고 입에는 코치 발화 신호만 더한다.
    const level = input.presenting ? 0 : volume(input.level);
    const voiced = input.voiceDriven === true;
    const pulse = 0.21 + 0.13 * Math.sin(now * 22) + 0.06 * Math.sin(now * 14);
    const aperture =
      input.aperture !== undefined && Number.isFinite(input.aperture)
        ? Math.max(0.55, Math.min(1.25, input.aperture))
        : 1;
    const round =
      input.round !== undefined && Number.isFinite(input.round) ? Math.min(1, Math.max(-1, input.round)) : 0;
    const speech =
      input.talking && !input.presenting
        ? voiced
          ? 0.76 * Math.sqrt(level) * aperture
          : Math.min(0.63, level || pulse)
        : 0;
    rounding = follow(rounding, voiced && speech ? round : 0, 0.052, dt);
    p.round = rounding;
    audioMix = follow(audioMix, voiced ? 1 : 0, 0.054, dt);
    voice = follow(voice, speech, speech > voice ? 0.033 : 0.026, dt);
    if (!speech && voice < 0.003) voice = 0;
    p.mouth *= 1 - audioMix;
    p.mouth += voice * (1 - p.mouth) * 0.91;
    if (voiced && !speech && p.mouth < 0.003) p.mouth = 0;
    if (input.presenting) {
      voice = rounding = 0;
      p.mouth = p.round = 0;
    }

    // 첫 강세에만 작게 호응한다. 음절마다 고개를 흔들거나 무음 중에 고개가 움직이지 않는다.
    if (voiced && speech > 0.21 && quiet > 0.115 && now - accent > 0.7) {
      accent = now;
      emphasis = 0.78 + level * 0.67;
    }
    quiet = speech > 0.21 ? 0 : quiet + dt;
    const t = now - accent;
    const beat = ease(t, 0, 0.113) * (1 - ease(t, 0.113, 0.34));
    const pulseBeat = beat * emphasis * ease(voice, 0.01, 0.19);
    p.y -= amp * pulseBeat;
    const engaged = input.attention && move(p,input.attention,now,dt,amp,pulseBeat,!!input.afterLine,input.talking);
    for (const k of keys) {
      const [lo, hi] = ranges[k];
      p[k] = Math.min(hi, Math.max(lo, p[k]));
    }
    // dt=0 at mount is the source portrait. Seed physics from that pose too.
    if (frontEntry && now === 0) Object.assign(p, neutral);
    const active = !!engaged || attentive || (isSmile(emotion) && age < smileHold + smileReturn) || age < 0.86 || now - dressed < 0.5 || input.talking || voice > 0.01;
    return { pose: p, dynamics: physics.update(p, now, dt), weights, active };
  };
}
