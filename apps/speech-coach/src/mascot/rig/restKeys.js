// A2 손그림의 같은 가닥을 두상 위에서 추적한다. 각 숫자는 원화 한 점이
// 측면에서 정면으로 올 때 이동하는 거리(px). 키 사이에 색이나 선을 섞지 않는다.
// 목 위쪽은 묶은 곳, 눈 안쪽은 앞머리 끝, 목 아래쪽은 옆머리 끝에 고정한다.
const xs = [310, 370, 430, 475, 530, 570, 615, 665, 725, 790, 830, 880, 922, 980, 1020];
const ys = [50, 90, 145, 210, 275, 345, 415, 475, 540, 610, 685, 740, 810];
const dx = [
  [12,12, 8,  4,  0, -2,-13,-38,-57,-53,-43,-30,-24,-26,-27],
  [12,12, 8,  4,  0, -2,-20,-44,-62,-60,-46,-33,-27,-26,-28],
  [12,10, 7,  0, -9,-19,-36,-52,-63,-59,-43,-31,-28,-30,-32],
  [12, 7, -1,-12,-24,-34,-46,-59,-63,-59,-47,-34,-30,-31,-33],
  [10, 2,-11,-26,-37,-50,-66,-78,-68,-61,-53,-39,-34,-36,-38],
  [ 9, 1,-17,-33,-45,-55,-66,-72,-63,-61,-58,-43,-34,-40,-42],
  [ 7, 0,-15,-33,-53,-57,-58,-57,-56,-63,-64,-44,-35,-43,-45],
  [ 6, 0,-13,-31,-48,-54,-54,-55,-54,-56,-51,-43,-39,-43,-46],
  [ 6, 0,-12,-27,-43,-50,-51,-51,-48,-40,-41,-44,-43,-46,-46],
  [ 4,-1,-15,-32,-39,-38,-39,-42,-43,-42,-49,-52,-49,-48,-48],
  [ 0,-3,-14,-22,-27,-27,-34,-36,-36,-34,-38,-37,-35,-35,-35],
  [ 0,-3,-10,-10,-13,-17,-20,-26,-29,-29,-30,-30,-31,-32,-33],
  [ 0,-3, -9,-10,-12,-16,-20,-24,-26,-28,-29,-30,-31,-32,-33],
];
const dy = [
  [0,0,0, 0, 0,0,0,0, 0, 0, 0, 0, 0, 0, 0],
  [0,0,0, 0, 0,0,0,1, 1, 2, 3, 4, 4, 4, 3],
  [0,0,1, 2, 2,3,4,4, 4, 5, 6, 8, 7, 5, 5],
  [0,1,4, 6, 7,9,9,9, 7, 7, 8,10, 9, 7, 6],
  [0,3,9,13,14,15,13,11, 8, 1, 3, 8,10, 7, 6],
  [1,7,15,18,18,19,17,14,10, 1, 0, 6,10, 8, 7],
  [1,9,20,24,20,19,18,19,16,10, 6, 9,13,11,10],
  [1,8,15,16,10,11,14,18,17,15,12,10, 9, 9, 8],
  [0,4,6, 4, 2, 2, 5,10,12,11, 9, 7, 6, 6, 5],
  [0,2,4, 4, 5, 6, 8, 9,11,10, 8, 7, 5, 4, 4],
  [0,2,9,11,15,14,12,12,13,14,14,11, 9, 7, 5],
  [0,3,11,16,17,17,14,14,15,17,18,16,14,11,10],
  [0,4,14,15,16,16,15,16,17,18,18,18,16,14,13],
];
function at(knots, x, read) {
  let i = 0;
  while (i < knots.length - 2 && knots[i+1] < x) i++;
  const prev = Math.max(0,i-1), next = Math.min(knots.length-1,i+2);
  const length = knots[i+1] - knots[i];
  const t = Math.max(0, Math.min(1,(x - knots[i]) / length));
  const a = read(i), b = read(i+1);
  const u = (b - read(prev)) * length / (knots[i+1] - knots[prev]);
  const v = (read(next) - a) * length / (knots[next] - knots[i]);
  return a + t * (u + t * (3*(b-a) - 2*u - v + t * (2*(a-b) + u + v)));
}
const sample = (z, x, y) => at(ys, y, j => at(xs, x, i => z[j][i]));
const bell = (a) => Math.exp(-a*a);
// The four meshes meet on this lattice. At shared vertices skinning and
// secondary motion have exactly the same UV, weight and bone transform.
export const hairLayout = {
  templeBack: [850, 330, 150, 240, 10],
  crown: [320, 50, 680, 760, 10],
  fringe: [530, 200, 320, 280, 10],
  curlL: [400, 330, 230, 480, 10],
  curlR: [740, 300, 260, 510, 10],
};
export function hairKey(x, y) {
  const horizontal = sample(dx, x, y);
  const vertical = sample(dy, x, y);
  // 단순 회전의 선형 이동에서 조금 벗어나는 중간 원화의 가르마와 양쪽 관자놀이.
  const rim = bell((x-755)/151) * bell((y-346)/180);
  const near = bell((x-490)/75) * bell((y-440)/104);
  const far = bell((x-900)/84) * bell((y-451)/168);
  const base = bell((x-548)/78) * bell((y-90)/69);
  const arc = 1-base;
  const eyeRoom = 10*bell((x-852)/58)*bell((y-467)/70) - 13*bell((x-530)/53)*bell((y-451)/85);
  const brow = bell((x-813)/65)*bell((y-452)/102);
  return [
    (horizontal+15*brow+eyeRoom) * arc, (vertical-20*brow) * arc,
    (horizontal * 0.36 - 3.2 * rim + 4.6 * near - 2 * far + 6*brow+0.46*eyeRoom) * arc,
    (vertical * 0.36 + 3.6 * rim + 1.4 * far - 2.7 * near - 7*brow) * arc,
  ];
}
function bake([x,y,w,h,step]) {
  const nx = w / step, ny = h / step;
  const a = new Float32Array(4*(nx+1)*(ny+1));
  for (let j=0; j<=ny; j++) for (let i=0; i<=nx; i++) {
    a.set(hairKey(x+i*step,y+j*step),4*(j*(nx+1)+i));
  }
  return a;
}
export const restKeys = Object.fromEntries(Object.entries(hairLayout).map(([k, g]) => [k,bake(g)]));
