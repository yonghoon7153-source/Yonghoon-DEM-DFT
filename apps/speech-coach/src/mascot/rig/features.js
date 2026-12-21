const clamp = (n, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, n));
const mix = (a, b, t) => a + (b - a) * t;
const lerp = (a, b, t) => a.map((v, i) => mix(v, b[i], t));
function ramp(a, b, t) {
  const x = clamp((t - a) / (b - a));
  return x * x * (3 - 2 * x);
}
function gradient(c, x, y, u, v, colors) {
  const fill = c.createLinearGradient(x, y, u, v);
  colors.forEach((color, i) => fill.addColorStop(i / (colors.length - 1), color));
  return fill;
}
function curve(c, p) {
  c.bezierCurveTo(...p.slice(2, 8));
}
function fill(c, color) {
  c.fillStyle = color;
  c.fill();
}
function stroke(c, color, w) {
  c.strokeStyle = color;
  c.lineWidth = w;
  c.stroke();
}
function dot(c, x, y, w, h, color) {
  c.beginPath();
  c.ellipse(x, y, w, h, 0, 0, Math.PI * 2);
  fill(c, color);
}
function start(c, pts) {
  c.beginPath();
  c.moveTo(pts[0], pts[1]);
  curve(c, pts);
}
function fan(c, pts) {
  start(c, pts);
  c.bezierCurveTo(...pts.slice(8));
  c.closePath();
}

// 정면은 좌우가 같은 깊이에 있다. 돌아보면서 먼 눈의 흰자·눈꼬리·홍채가 각각 다른 폭으로 줄어든다.
export function eyeAnchor(turn, j) {
  return [mix(j ? 746 : 554, j ? 789 : 606, turn), mix(463, j ? 467 : 450, turn)];
}
// The iris and lashes are drawn inside the very same aperture; at full
// closure the upper and lower splines coincide without fading a second eye.
function point(s, t) {
  const u = 1 - t;
  const f = (k) => u*u*u*s[k] + 3*t*u*u*s[k+2] + 3*t*t*u*s[k+4] + t*t*t*s[k+6];
  return [f(0), f(1)];
}
export function palpebra(p, turn, j) {
  const dir = j ? -1 : 1;
  const far = clamp(-dir * turn, 0, 1);
  const near = clamp(dir * turn, 0, 1);
  const close = 1 - clamp(j ? p.eyeR : p.eyeL, 0, 1);
  const joy = ramp(0.31,0.9,p.smile);
  const side = (a,b,c) => a + (b-a)*near + (c-a)*far;
  const outside = side(-55,-51,-49), inside = side(45.5,54,34);
  const lowerLift = 0.72 * p.pout + 4.5 * joy;
  const axis = side(-2,-3,-1);
  const inner = side(-6,-8,-11);
  // Both curves share corners and meet at the same control points on
  // closure. A little roll keeps the upper lid rounded through half-blinks.
  const a = outside - close * 3, b = inside + close * 1.5;
  const x1 = side(-36,-34,-45), x2 = side(28,31,20);
  const roll = (1-joy) * 16 * close * close * (1-close) * (1-close);
  const c0 = mix(axis, 13,close)+roll*4, c3 = mix(inner,side(11,10,6),close)+roll*3;
  const c1 = side(31,28,33) - 48 * joy, c2 = side(34,36,29) - 48 * joy;
  const upper = [a,c0,x1,mix(side(-42,-41,-39),c1,close)-3.5*roll,x2,mix(side(-45,-48,-48.5),c2,close)-3.9*roll,b,c3];
  const lower = [
    a, c0, mix(side(-52,-49,-48),x1,close),
    mix(side(49,50,46)-lowerLift,c1,close*close)-2.9*roll,
    mix(side(40,46,33.5),x2,close),
    mix(side(51.6,54,54.5)-lowerLift,c2,close*close)-3.5*roll, b, c3
  ];
  const shut = [outside - 3,13,x1,c1,x2,c2,inside+1.5,side(11,10,6)];
  return {upper,lower: close === 1 ? upper.slice() : lower,close,far,near,dir,joy,shut,roll};
}

export function eye(c, p, turn, j, tile, part = "all") {
  const [x, y] = eyeAnchor(turn,j);
  const {upper:u,lower:l,close,far,near,dir,joy,shut,roll} = palpebra(p,turn,j);
  const [a,ay,x1,uy,x2,vy,b,by] = u;
  const visible = 1 - close;
  let endpoint;
  const paint = (key) => part === "all" || part === key;

  c.save();
  c.translate(x,y);
  c.scale(dir,1);
  c.lineCap = c.lineJoin = "round";
  if (visible > 0.0001) {
    c.save();
    start(c,u);
    c.bezierCurveTo(l[4],l[5],l[2],l[3],a,ay);
    c.closePath();
    if(paint("white")) fill(c,gradient(c,0,-30,0,36,["#cdc2d0","#fffafa","#fffdfa"]));
    c.clip();
    // Same painted iris at every distance; compress horizontally in
    // perspective, maintaining a single world light and common focus.
    // Static art at 64% and 100% turn is 3.5 and 5.5 screen px narrower
    // between pupils (1254 canvas, 0.954 scale). Keep the aperture fixed.
    // The shared face cache may keep an angle within 0.029 degrees of zero.
    // Settle before that boundary without invalidating the mouth/brow sample.
    const converge = j ? 5.75 * far * ramp(0.003, 0.035, far) : 0;
    const dx = 2.5 - 2.4*near - 5.35*far + dir*p.eyeX*(12-3*far) + converge;
    const dy = -8*p.eyeY + -.12 -1.6*far + 1.8*close;
    if (paint("iris")) {
      c.save();
      c.translate(dx,dy);
      c.scale(dir * (1.01 - .17*far),1-.07*far);
      c.transform(1,0,dir*(.165*far-.02*near),1,0,0);
      tile(c,"irisL",606,450);
      c.restore();
    }
    if(paint("glint")) {
      dot(c,dx-dir*4,dy+29,2.45,1.6,"#fff6c2c8");
      dot(c,dx-dir*14,dy+6,1.65,1.3,"#fff9eec4");
    }
    if (paint("shade")) {
      // Lid contact shades the lower reflection before it can become a
      // bright horizontal sliver. Keep the iris fixed under the moving lid.
      if (visible < .35) {
        c.globalAlpha = .9*(1-ramp(.018,.35,visible));
        c.fillStyle = "#653131";
        c.fillRect(-72,-62,142,125);
      }
      c.globalAlpha = .125 + close*.059;
      c.beginPath();
      c.moveTo(a-7,ay+13);
      c.bezierCurveTo(x1,uy+15,x2,vy+16,b+6,by+12);
      c.lineTo(b+9,-57);
      c.lineTo(a-8,-57);
      fill(c,"#68526d");
      if (far > 0) {
        c.globalAlpha = .21*far;
        c.fillStyle=gradient(c,-53,0,-28,-2,["#392236","#6d445700"]);
        c.fillRect(-60,-59,65,118);
      }
    }
    c.restore();
  }
  if (paint("lash")) {
    const ink = gradient(c,-71,ay,43,by,["#6c2d23","#301518","#180e12","#211015","#552419"]);
    // Two contours from the open-eye key share the corner and slide down
    // with the aperture. The outer point curls up just before the temple.
    const pt = (i,j,k) => i + (j-i)*near+(k-i)*far;
    const edge = [a - pt(26,27,24) + 8*close, ay - pt(4,6,3) - 3.2*close];
    if (part === "lash") endpoint = [x + dir * edge[0], y + edge[1]];
    const base = [pt(-58,-51,-45),pt(-9,-9,-10),pt(-50,-39,-52),pt(-45,-46,-41),
                  pt(-10,1,-20),-46,pt(17,29,8),-46,pt(36,46,28),pt(-33,-34,-34)];
    // Interpolate to the fully closed curve. Using the current lid twice
    // here used to inflate the ink into a crescent at 50% aperture.
    const closedY = (t) => point(shut,t)[1];
    const end = [shut[0]-2,shut[1]-.8,shut[0]+10,closedY(.29)-7,(shut[0]+shut[6])*.5,closedY(.5)-5.7,
                 (shut[0]+shut[6])*.5+(shut[6]-shut[0])*.23,closedY(.68)-5,shut[6]-12,closedY(.86)-3];
    const upper = [...edge,...lerp(base,end,close),b,by];
    upper[3] += 2*roll;
    upper[5] -= 2*roll;
    upper[7] -= 2.85*roll;
    upper[9] -= 3.1*roll;
    upper[11] -= 1.9*roll;
    const [ex,ey] = point(l,.214);
    c.beginPath();
    c.moveTo(...edge);
    curve(c,upper);
    c.bezierCurveTo(...upper.slice(8));
    c.bezierCurveTo(x2,vy,x1,uy,a,ay);
    c.quadraticCurveTo(a+(l[2]-a)*.26,ay+(l[3]-ay)*.28,ex,ey);
    c.bezierCurveTo(a-3,ay+8,a-9,ay+2,...edge);
    fill(c,ink);
    stroke(c,"#300f11",.86);
    // Reflected light only inside the lash. Use the same spline for all
    // three flicks, lightening the outer one at the end of a blink.
    c.save();
    c.clip();
    c.globalAlpha=.42;
    dot(c,upper[6]-15,upper[7]+4.5,14,1.65,"#b8694c");
    c.restore();
    start(c,u);
    stroke(c,gradient(c,a,ay,b,by,["#7035326b","#682e2680","#5b2823a8","#ac5a40c2"]),1.5);
    const anchor= (t) => point(upper,t);
    for (const [i,t] of [.319,.534,.74].entries()) {
      const w = (1-i*.15)*(1-.21*close);
      const [sx,sy] = anchor(t);
      const [fx,fy] = anchor(t+.233*w);
      c.beginPath();
      c.moveTo(fx+1,fy+1);
      c.bezierCurveTo(sx+3,sy-.6,sx-4*w,sy-1,sx-15*w,sy-(6.2-10.2*close*close)*w);
      c.quadraticCurveTo(sx-5*w,sy+(8.5-5*close)*w,fx,fy+Math.min(5.5*w,2.8+visible*4.7));
      fill(c,"#261216");
    }
    c.save();
    c.globalAlpha=visible*.87;
    c.beginPath();
    c.moveTo(...point(upper.slice(6),.02));
    c.quadraticCurveTo(x2+1,vy-6,b-1,by-9);
    c.quadraticCurveTo(x2,vy-3,upper[6],upper[7]+3.8);
    fill(c,"#652819");
    c.restore();
    const crease = [a+5,ay-33,x1+10,uy-23,x2+4,vy-18,b-1,by-29];
    crease[1] -= close*5;
    crease[3] -= close*5;
    crease[5] -= close*6;
    c.save();
    c.globalAlpha=.79*(1-.96*close);
    start(c,crease);
    stroke(c,"#e48c702c",5.5);
    stroke(c,gradient(c,a,0,b,0,["#ae533900","#a14b32","#9a564c","#a1563b00"]),1.52);
    c.restore();
  }
  if (paint("lower") && visible>0) {
    c.save();
    c.globalAlpha=ramp(.12,.78,visible);
    start(c,l);
    stroke(c,gradient(c,a,0,b,0,["#9b3a3085","#9e553e56","#e2896230","#de997200"]),1.25);
    c.globalAlpha *= .84;
    const water = gradient(c,a+7,ay,b,by,["#7c362400","#9b635730","#432119e3","#a2432930","#9e432600"]);
    start(c,l);
    stroke(c,water,1.85);
    dot(c,...point(l,.34),2.6,1.26,"#fffaf3");
    dot(c,...point(l,.727),2.15,1.01,"#fffefa");
    for (const [i,t] of [.212,.274,.352].entries()) {
      const [sx,sy]=point(l,t);
      c.beginPath();
      c.moveTo(sx,sy-.6);
      c.quadraticCurveTo(sx-1,sy+2,sx-4+i*.4,sy+3.9-i*.48);
      stroke(c,"#7436229e",1.3-i*.09);
    }
    c.restore();
  }
  c.restore();
  return endpoint;
}


// 입꼬리, 구강, 혀, 윗니, 아랫입술 반사를 따로 그린다. 발성 중에도 감정의 곡률을 유지한다.
export function mouth(c, p, turn, part = "all") {
  const paint = (key) => part === "all" || part === key;
  c.save();
  c.translate(650 + 44 * turn, 587 - 4 * turn);
  c.rotate(turn * 0.081);
  c.lineCap = c.lineJoin = "round";
  const a = p.mouth,
    say = ramp(0.012, 0.29, a),
    pout = p.pout,
    joy = p.form;
  const round = clamp(0.15 - joy * 0.55 + pout * 0.38 + (p.round ?? 0), 0, 1);
  const width = 34 + 1.3 * (1 - turn) + 6 * joy - 16 * pout - 7 * p.sad;
  const w = mix(width, 32 + 10 * joy + 5 * p.smile - 14 * round, say);
  const arch = clamp(6.3 + 18 * joy - 8 * p.sad - 9 * pout, -10, 16);
  const y = mix(-arch, -arch * 0.45 + round * 3.5, say);
  const h = a * (44 + 3 * round - 3 * joy),
    top = 1 - h * (0.33 + 0.07 * round);
  const bottom = top + h,
    edge = y + 0.24 * h * pout;
  // Matching, monotone X handles prevent the lip contours from crossing as they close.
  const handle = w * (0.58 + 0.42 * round);
  const upper = () => {
    c.beginPath();
    c.moveTo(-w, edge);
    c.bezierCurveTo(-handle, edge + ((top - edge) * 4) / 3, handle, edge + ((top - edge) * 4) / 3, w, edge);
  };
  if (paint("shine")) {
    c.beginPath();
    c.moveTo(-24, bottom - 4);
    c.quadraticCurveTo(-9, bottom + 16, 23, bottom - 3);
    c.quadraticCurveTo(0, bottom + 3, -24, bottom - 4);
    fill(c, gradient(c, 0, bottom - 2, 0, bottom + 9, ["#ee938067", "#f78e8050", "#f7a59000"]));
    dot(c, -6, bottom + 4, 2.7, 1.13, "#fff8ddbc");
    if (turn < 1) {
      c.save();
      c.globalAlpha = 1 - ramp(0.58, 1, turn);
      dot(c, 3, bottom + 4, 1.8, 0.95, "#fff8ddc9");
      c.restore();
    }
  }
  if (a > 0.016) {
    c.save();
    upper();
    c.bezierCurveTo(
      handle,
      edge + ((bottom - edge) * 4) / 3,
      -handle,
      edge + ((bottom - edge) * 4) / 3,
      -w,
      edge,
    );
    c.closePath();
    if (paint("cavity")) {
      fill(c, gradient(c, 0, top, 0, bottom, ["#581d2c", "#923039", "#d66160"]));
      stroke(c, "#712327", 1.44 * say);
    }
    c.clip();
    if (paint("tongue"))
      dot(
        c,
        0,
        bottom * 0.94,
        Math.max(11, w * 0.93),
        Math.max(2.2, h * 0.47),
        gradient(c, 0, bottom - h * 0.55, 0, bottom, ["#faa28d", "#ed7d75"]),
      );
    if (paint("teeth")) {
      c.globalAlpha = ramp(3,10,h) * (1 - ramp(0.68,0.96,round));
      c.translate(0, Math.min(6.4, h * (0.24 + 0.1 * joy)) * (1 - round * 0.85));
      upper();
      c.lineTo(w, -52);
      c.lineTo(-w, -52);
      fill(c, "#fff5ed");
    }
    c.restore();
  }
  if (paint("line")) {
    upper();
    const soft = (1 - ramp(0.57, 1, turn)) * (1 - say);
    const color = soft ? ["#401310", "#823724", "#df816a", "#ffa897", "#d48676", "#7f3021", "#4b1011"] : [];
    const base = ["#44140c", "#763121", "#b95347", "#e78778", "#b34a46", "#73221b", "#4b1011"];
    const line = 1.97 - 0.42 * (1 - turn) + 0.41 * say;
    stroke(c, gradient(c, -w, 0, w, 0, base), line);
    if (soft) {
      c.globalAlpha = 0.8 * soft;
      stroke(c, gradient(c, -w, 0, w, 0, color), line);
    }
    c.globalAlpha = (1 - say * 0.61) * (1 - round * 0.87);
    for (let dir of [-1, 1]) {
      c.beginPath();
      c.moveTo(w * dir, edge);
      c.quadraticCurveTo(w * 0.94 * dir, edge - 2, w * 0.62 * dir, edge + (top - edge) * 0.67);
      c.quadraticCurveTo(w * 0.92 * dir, edge + (top - edge) * 0.27 + 2, w * dir, edge + 1.35);
      fill(c, "#5b2419");
      dot(c, w * dir, edge, 1.7, 1.4, "#50160e");
    }
  }
  c.restore();
}

export function brow(c, p, turn, j, tile) {
  const [x, y] = eyeAnchor(turn, j),
    side = j ? -1 : 1;
  const lift = j ? p.browR : p.browL;
  c.save();
  c.translate(x + side * mix(-1, j ? -27 : 1, turn), y - 100 - 14 * lift + 4 * p.pout);
  c.rotate(0.075 * turn + side * (0.32 * p.pout - 0.38 * p.sad - 0.12 * lift));
  if (j) {
    c.scale(1.46 - 0.46 * turn, 1);
    c.rotate(-0.19 * (1 - turn));
    tile(c, "browR", 816, 377);
  } else {
    c.scale(0.975 + 0.025 * turn, 1);
    c.rotate(0.035 * (1 - turn));
    tile(c, "browL", 607, 353);
  }
  c.restore();
}
export function cheek(c, p, turn, j, tile) {
  const [x, y] = eyeAnchor(turn, j);
  c.save();
  // The blush follows the eye, but its outer edge follows the jaw. Keep
  // both passes inside the skin even in the gap between the cheek and hair.
  const front = 1 - turn;
  c.beginPath();
  if (j) {
    c.moveTo(615, 422);
    c.lineTo(866 - 39 * front, 422);
    c.bezierCurveTo(856 - 33 * front, 461, 834 - 26 * front, 490, 820 - 33 * front, 540);
    c.bezierCurveTo(805 - 43 * front, 606, 753 - 45 * front, 630, 697 - 47 * front, 661);
    c.lineTo(615, 661);
  } else {
    c.moveTo(718, 420);
    c.lineTo(478 - 3 * front, 420);
    c.bezierCurveTo(480 + 12 * front, 489, 498 + 7 * front, 531, 529 - 3 * front, 563);
    c.quadraticCurveTo(560 + 8 * front, 621, 650 - 11 * front, 650);
    c.lineTo(718, 650);
  }
  c.closePath();
  c.clip();
  c.translate(x + (j ? 10 : -12), y + 65 - front * 2);
  c.globalAlpha = clamp(0.78 - 0.033 * front + 0.42 * p.blush);
  tile(c, j ? "blushR" : "blushL", j ? 794 : 588, j ? 532 : 514);
  if (turn < 1) {
    const dir = j ? -1 : 1;
    c.save();
    c.globalAlpha = clamp(front * 0.86);
    c.lineCap = "round";
    for (let i = -2; i <= 2; i++) {
      c.beginPath();
      c.moveTo(9.25 * i - 4, -7);
      c.lineTo(9.25 * i + 5, 13);
      stroke(c, "#e973655e", 0.86);
    }
    dot(c, -dir * 25, -12, 2.3, 1.45, "#fffefde3");
    c.restore();
  }
  if (p.blush > 0.01) {
    c.globalAlpha = p.blush * 0.55;
    tile(c, j ? "blushR" : "blushL", j ? 794 : 588, j ? 532 : 514);
  }
  c.restore();
}
export function nose(c, turn, tile) {
  c.save();
  const q = clamp(turn);
  // Carry a single tip / highlight pair through the frontal and middle drawings.
  // At the end both marks line up with the original angled brush strokes.
  const side = ramp(0.64, 1, q);
  const tilt = q * q;
  c.translate(650 + 71 * turn + 6 * Math.sin(Math.PI * q), 526 - 5 * turn + 2.8 * Math.sin(Math.PI * q));
  if (side < 1) {
    c.save();
    c.globalAlpha = 1 - side;
    c.beginPath();
    c.moveTo(-1.3 - 1.6 * tilt, -14.6 - 3.4 * tilt);
    c.bezierCurveTo(-8 + 7 * tilt, -14, -8.2 + 9 * tilt, 1, 4.6 * tilt, 3.1 - 1.6 * tilt);
    c.bezierCurveTo(12.8 - 2 * tilt, -1.8 - tilt, 7.6 + 1.4 * tilt, -8.9, -1.3 - 1.6 * tilt, -14.6 - 3.4 * tilt);
    fill(c, "#fffefaee");
    c.beginPath();
    c.moveTo(0.2 - 2.1 * tilt, 5.7 - 2.8 * tilt);
    c.quadraticCurveTo(0.2 + 2.3 * tilt, 7, 0.2 - 2.1 * q, 11);
    c.lineCap = "round";
    stroke(c, "#4c3530", 1.66);
    c.restore();
  }
  if (side > 0) {
    c.globalAlpha = side;
    tile(c, "nose", 721, 521);
  }
  c.restore();
}
export function paintFace(c, p, turn, tile) {
  for (let side = 0; side < 2; side++) {
    cheek(c, p, turn, side, tile);
    brow(c, p, turn, side, tile);
    eye(c, p, turn, side, tile);
  }
  nose(c, turn, tile);
  mouth(c, p, turn);
}
