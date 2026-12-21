import { headAngle, mapper, turnOf } from "./deform.js";

// 같은 머리 회전이라도 앞머리는 화면 오른쪽, 뒤에 묶인 머리는 왼쪽으로 간다.
// 스프링의 숫자 대신 원화에서 실제로 보이는 다섯 점의 이동을 기준으로 삼는다.
const smooth = (value) => {
  const u = Math.min(1, Math.max(0, value));
  return u * u * (3 - 2 * u);
};
const limit = (x, radius) => radius * Math.tanh(x / radius);
const advance = (from, to, step) =>
  Math.abs(to - from) <= step ? to : from + Math.sign(to - from) * step;

// 회전에 해당하는 R7 평형점. 호흡, 옷, 눈, 입, 대기 바람을 두 번 따라가지 않는다.
export const trim = { mid: 0.296, tip: 0.296 * 1.36 + 0.108, lock: 0.237, fringe: 0.035 };
function project(p) {
  const drive = 3.8 * p.z + 2.5 * p.x + 2.65 * p.body;
  return mapper({ ...p, mouth: 0, breath: 0.5 }, {
    mid: trim.mid * drive, tip: trim.tip * drive,
    lock: trim.lock * drive, fringe: trim.fringe * drive, wind: 0,
  });
}

class Strand {
  constructor(part, u, v, omega, damping) {
    this.part = part;
    this.u = u;
    this.v = v;
    this.a = damping * omega;
    this.b = omega * Math.sqrt(1 - damping * damping);
    this.k = omega * omega;
    this.x = this.y = this.vx = this.vy = 0;
  }

  follow(from, to, cos, sin, dt) {
    const [x0, y0] = from(this.part, this.u, this.v);
    const [x1, y1] = to(this.part, this.u, this.v);
    const dx = (x1 - x0) / dt, dy = (y1 - y0) / dt;
    // 모발 변위는 머리 회전 전에 적용된다. 두 축을 같은 좌표계로 옮긴다.
    const vx = dx * cos + dy * sin, vy = dy * cos - dx * sin;
    // 선형 이동하는 목표에 대한 감쇠 진동의 해. 도중에 방향이 바뀌어도
    // 이전 프레임의 위치와 속도를 이어 쓰고 프레임 수로 지연시키지 않는다.
    const decay = Math.exp(-this.a * dt);
    const c = decay * Math.cos(this.b * dt);
    const s = decay * Math.sin(this.b * dt) / this.b;
    const offset = -2 * this.a / this.k;
    const x = this.x - offset * vx, y = this.y - offset * vy;
    const u = this.vx - vx, v = this.vy - vy;
    this.x = offset * vx + (c + this.a * s) * x + s * u;
    this.y = offset * vy + (c + this.a * s) * y + s * v;
    this.vx = vx + (c - this.a * s) * u - this.k * s * x;
    this.vy = vy + (c - this.a * s) * v - this.k * s * y;
  }
}

export class TurnHair {
  constructor() {
    this.previous = null;
    this.coupling = this.speed = 0;
    this.hold = this.keep = this.weight = 0;
    this.elapsed = 2;
    this.last = {};
    this.correction = {};
    this.velocity = {};
    this.dt = this.carry = 0;
    this.lastMid = this.lastTip = 0;
    this.bangs = new Strand("fringe", 693, 426, 60, 0.88);
    this.near = new Strand("curlL", 532, 761, 46, 0.86);
    this.far = new Strand("curlR", 807, 768, 46, 0.86);
    this.bulk = new Strand("tail", 275, 510, 32, 0.85);
    this.end = new Strand("tail", 225, 810, 20, 0.81);
    this.strands = [this.bangs, this.near, this.far, this.bulk, this.end];
    this.midY = this.tipY = this.lockY = this.fringeY = 0;
    this.midX = this.tipX = this.lockX = this.fringeX = 0;
    this.sideX = this.sideY = 0;
  }

  // 탭 복귀처럼 한 프레임 안에 자세가 바뀌어도 끝이 중간을 앞지르지 않게 한다.
  release(mid, tip, dt) {
    this.lastMid = advance(this.lastMid, mid + this.midX, dt * 560);
    this.lastTip = advance(this.lastTip, tip + this.tipX, dt * 390);
  }

  // 바람의 현재 위치는 남기고, 회전에 맞서는 독립적인 *변화량*만 줄인다.
  // 정지 후에는 원래 바람의 위상에 복귀한다. 재회전 때 원점으로 뛰지 않는다.
  shelter(speed, dt) {
    const rising = Math.max(0, (speed - this.speed) / dt - 0.11);
    this.speed = speed;
    const target = 0.98 * smooth((speed + 0.32 * rising - 0.083) / 0.083);
    const engaged = target > this.hold || (this.elapsed === 0 && speed >= 0.058);
    // 끝이 이미 빠르게 흐르는 순간에는 조금 더 길게 제동해 속도가 꺾이지 않게 한다.
    const coastTime = 0.011 + 0.029 * smooth(Math.abs(this.velocity.tip ?? 0) / 42);
    this.carry = engaged ? Math.exp(-dt / coastTime) : 0;
    if (engaged) {
      this.weight = this.hold + Math.max(0, target - this.hold) * (1 - Math.exp(-dt / 0.006));
      this.elapsed = 0;
    } else {
      this.elapsed += dt;
    }
    const drag = this.weight * (1 - smooth((this.elapsed - 0.105) / 1.03));
    this.keep = this.hold > 0 ? Math.min(1, drag / this.hold) : 0;
    this.hold = drag;
  }

  drift(key, value) {
    const delta = value - (this.last[key] ?? value);
    this.last[key] = value;
    const prior = this.correction[key] ?? 0;
    if (!this.dt) return prior;
    // 방향 전환이 바람의 복귀 도중에 시작돼도 직전 화면의 속도에서 이어진다.
    const inertial = (this.velocity[key] ?? 0) * this.dt;
    const free = (1 - this.hold) * delta + (this.keep - 1) * prior;
    const change = free + this.carry * (inertial - free);
    const correction = this.hold === 0 ? 0 : prior + change - delta;
    this.velocity[key] = (delta + correction - prior) / this.dt;
    this.correction[key] = correction;
    return correction;
  }

  update(p, dt) {
    const last = this.previous;
    this.dt = dt;
    if (last && dt <= 0) return 0;
    this.previous = { x: p.x, y: p.y, z: p.z, body: p.body };
    if (!last) return 0;
    const speed = Math.abs(turnOf(p.x) - turnOf(last.x)) / dt;
    this.shelter(speed, dt);
    // 단독 끄덕임은 그대로 둔다. 회전에 동반된 상하 기울임만 반영한다.
    this.coupling = Math.max(smooth(speed / 0.46), this.coupling * Math.exp(-dt / 0.065));
    const roll = (p.z - last.z) * this.coupling;
    const lean = (p.body - last.body) * this.coupling;
    const pitch = (p.y - last.y) * this.coupling;
    const from = project(last);
    const to = project({ x: p.x, y: last.y + pitch, z: last.z + roll, body: last.body + lean });
    const angle = headAngle(p);
    const cos = Math.cos(angle), sin = Math.sin(angle);
    for (const strand of this.strands) strand.follow(from, to, cos, sin, dt);

    this.midX = limit(0.87 * this.bulk.x, 10);
    this.tipX = limit(0.96 * this.end.x, 13);
    this.midY = limit(0.29 * this.bulk.y, 1.6);
    this.tipY = limit(0.42 * this.end.y, 3);
    this.fringeX = limit(0.27 * this.bangs.x, 1.8);
    this.fringeY = limit(0.17 * this.bangs.y, 0.85);
    this.lockX = limit(0.45 * (this.near.x + this.far.x), 5);
    this.lockY = limit(0.24 * (this.near.y + this.far.y), 1.65);
    this.sideX = limit(0.23 * (this.near.x - this.far.x), 1.25);
    this.sideY = limit(0.24 * (this.near.y - this.far.y), 1.15);
    return 2.5 * (p.x - last.x) + 3.8 * roll + 2.65 * lean;
  }
}
