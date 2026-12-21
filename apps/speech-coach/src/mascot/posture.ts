import type { FramePose } from "./rig/rig.js";

export type Attention = { x: number; y: number; held: boolean; taps: number; streak?: number; burst?: boolean; dragging?: boolean };
export const restAttention = (): Attention => ({x:0, y:0, held:false, taps:0});
const limit = (v:number) => Math.max(-1, Math.min(1,v));

// Count completed taps by event time, independent of rendering speed.
export function burstDetector(){
  const times:number[]=[];
  return (ms:number)=>{
    while(times.length && ms-times[0]>2400) times.shift();
    if(times.length===9) times.shift();
    times.push(ms);
    return times.length===9;
  };
}

// Read input in local stage coordinates. A vertical pan belongs to the page.
export function observeTouch(el: HTMLElement, target: Attention) {
  let pointer = -1, start = 0, x = 0, y = 0, moved = false;
  const burst=burstDetector();
  let previousTap=-Infinity;
  function aim(e:PointerEvent) {
    const r = el.getBoundingClientRect();
    target.x = limit((e.clientX-r.left-r.width/2)/(r.width*.4));
    target.y = limit((e.clientY-r.top-r.height/2)/(r.height*.42));
    moved ||= Math.hypot(e.clientX-x,e.clientY-y)>7;
    target.dragging=moved;
  }
  function down(e:PointerEvent) {
    if (!e.isPrimary || e.button!==0 || pointer!==-1) return;
    pointer=e.pointerId; start=e.timeStamp; x=e.clientX; y=e.clientY; moved=false;
    if (start-previousTap>=480) target.streak=0;
    el.setPointerCapture(pointer);
    target.held=true; aim(e);
  }
  function move(e:PointerEvent) { if(e.pointerId===pointer) aim(e); }
  function cancel() {
    target.held=false;
    const id=pointer; pointer=-1;
    if(id!==-1 && el.hasPointerCapture(id)) el.releasePointerCapture(id);
  }
  function end(e:PointerEvent) {
    if(e.pointerId!==pointer) return;
    if(e.type==="pointerup"){
      aim(e);
      if(!moved && e.timeStamp-start<330) {
        target.taps++;
        target.burst=burst(e.timeStamp);
        target.streak=start-previousTap<480 ? Math.min(3,(target.streak??0)+1) : 1;
        previousTap=e.timeStamp;
      } else previousTap=-Infinity;
    }
    cancel();
  }
  const scope=new AbortController();
  const options={signal:scope.signal, passive:true};
  el.addEventListener("pointerdown",down,options);
  el.addEventListener("pointermove",move,options);
  for(const type of ["pointerup","pointercancel","lostpointercapture"] as const) el.addEventListener(type,end,options);
  window.addEventListener("blur",cancel,options);
  document.addEventListener("visibilitychange",cancel,options);
  return ()=>{scope.abort();cancel();};
}

// Each joint follows the same target. Smaller, faster eye movements precede
// head roll, then the shoulders. Use bounded substeps even at low frame rates.
function spring(speed:number, damping:number) {
  let value=0, velocity=0;
  return (goal:number,dt:number)=>{
    const steps=Math.max(1,Math.ceil(dt*120)), h=dt/steps;
    for(let i=0;i<steps;i++){
      velocity+=((goal-value)*speed*speed-2*damping*speed*velocity)*h;
      value+=velocity*h;
    }
    return value;
  };
}
export function posture(){
  const headX=spring(19,.83), headY=spring(19,.83);
  const bodyX=spring(14,.82), bodyY=spring(14,.82);
  const orient=spring(12,.94);
  const expression=spring(14,.88), emphasis=spring(18,.84);
  let poutPhase=0, linger=0, shakeAge=1;
  let pressed=0, elapsed=0, repeat=0, shy=0, lean=0, sway=0;
  let wasHeld=false, targetRepeat=0, targetShy=0, targetLean=0, targetSway=0;
  let eyeX=0,eyeY=0,last=0,phase=0,hold=0,aimX=0,aimY=0,joy=0,previous=0,settle=0;
  return (p:FramePose, touch:Attention|undefined, t:number, dt:number, amp:number, pulse:number, ended:boolean, talking=false)=>{
    const hit=touch && touch.taps!==last;
    // One bounded reaction. Repeated taps extend the hold, never the gain.
    if (hit && (touch.burst || poutPhase>0)) {
      if (poutPhase>.9 && shakeAge>=.68) shakeAge=0;
      linger=1.05;
    }
    shakeAge+=dt;
    poutPhase=linger>0 ? Math.min(1,poutPhase+dt/.5) : Math.max(0,poutPhase-dt/3.2);
    linger=Math.max(0,linger-dt);
    const sulk=poutPhase*poutPhase*(3-2*poutPhase);
    if (sulk>0) {
      if(touch) last=touch.taps;
      hold=0;
    } else if (touch && (touch.held || hit)) {
      const drag=touch.dragging;
      if (!wasHeld || hit) elapsed=0;
      pressed=touch.held ? pressed+dt : 0;
      // Normalised y=0 is just under the chin. A drag owns the gaze.
      // Keep the previous level through the next down event. The second
      // tap adds two thirds of the small bonus, the third adds the rest.
      const streak=touch.streak??0;
      targetRepeat=drag || pressed>.33 || streak<2 ? 0 : streak===2 ? 2/3 : 1;
      targetShy=!drag && touch.y<-.08 ? 1 : 0;
      targetSway=!drag && touch.y>.18 ? 1 : 0;
      targetLean=!drag && pressed>.52 ? 1 : 0;
      last=touch.taps;
      const trackingFinger=touch.held && (drag || !streak || pressed>.33);
      aimX=trackingFinger ? touch.x : (touch.x*.56 || .24);
      aimY=trackingFinger ? touch.y : touch.y*.35;
      hold=.54;
    }
    wasHeld=!!touch?.held;
    if (!wasHeld) pressed=0;
    elapsed+=dt;
    // A second touch reverses the same envelope instead of restarting it.
    if (hold>0 && phase<1) phase=Math.min(1,phase+dt/.23);
    else if (sulk>0 || !touch?.held) {
      const elapsed=Math.max(0,dt-hold);
      hold=Math.max(0,hold-dt);
      phase=Math.max(0,phase-elapsed/.95);
    }
    const warm=phase*phase*(3-2*phase);
    const follow=hold>0 ? 1 : warm;
    const blend=1-Math.exp(-dt/.105);
    repeat+=(targetRepeat-repeat)*blend;
    shy+=(targetShy-shy)*blend;
    lean+=(targetLean-lean)*blend;
    sway+=(targetSway-sway)*blend;
    const side=aimX<0 ? -1 : 1;
    const rock=Math.sin(elapsed*8)*Math.exp(-elapsed*2.1)*sway;
    const tilt=side*(.24*shy*(1-lean)+.38*lean+.38*rock);
    const tx=limit(aimX+tilt*warm)*follow, ty=aimY*follow;
    const bounce=repeat*Math.sin(elapsed*13)*Math.exp(-elapsed*3);
    const x=headX(tx,dt), y=headY(ty,dt), bx=bodyX(tx,dt), by=bodyY(ty,dt);
    // Suppress the autonomous side glance while following the hand. The
    // registered yaw drawings only turn to the right, so a left drag uses
    // the front drawing plus roll and gaze instead of mirroring the hair.
    const tracking=Math.min(1,Math.max(0,orient(follow,dt)));
    p.x+=(Math.max(0,x)*4.5-p.x)*tracking;
    const quick=1-Math.exp(-dt/.046);
    eyeX+=(aimX*follow-eyeX)*quick; eyeY+=(ty-eyeY)*quick;
    const attention=Math.min(1,Math.max(tracking,Math.hypot(eyeX,eyeY)));
    p.eyeX=p.eyeX*(1-attention)+eyeX*.77;
    p.eyeY=p.eyeY*(1-attention)-eyeY*.59;
    // A rising smile gets one shoulder lift. Holding a smile does not pump.
    const smile=ended?0:Math.max(0,p.smile-.12);
    joy=Math.min(.9,joy*Math.exp(-dt/.27)+Math.max(0,smile-previous));
    previous=smile;
    const lift=expression(joy,dt), beat=emphasis(ended?0:pulse,dt);
    // Blend after speech and expression tracking. Leave jaw and visemes alone.
    if (warm>0) {
      // Shared touch limits. Preserve autonomous blinks and speech aperture.
      const bright=Math.max(repeat,.72*lean);
      const lids=Math.min(.40,.24+.15*bright+.06*shy-.04*sway);
      p.smile+=(.76+.10*bright-p.smile)*warm;
      p.form+=(Math.min(.69,.56+.10*bright-.07*shy+.05*sway)-p.form)*warm;
      p.eyeL*=1-lids*warm;
      p.eyeR*=1-lids*warm;
      p.eyeY-=.26*shy*warm;
      p.y-=(shy*4+lean*2)*warm;
      p.browL+=(.06+.11*shy-p.browL)*warm;
      p.browR+=(.06+.09*shy-p.browR)*warm;
      p.blush+=(Math.min(.45,.24+.12*shy+.14*bright)-p.blush)*warm;
      p.sad*=1-warm;
    }
    settle+=((ended ? .68 : 1)-settle)*(1-Math.exp(-dt/.42));
    const drift=amp*settle*(Math.sin(t*.72)+.21*Math.sin(t*1.28));
    const breath=p.breath-.5;
    p.body+=drift*.88+bx*2.6;
    p.z+=.72*drift+x*7.4+amp*(lift*1.45+beat*.78);
    p.y-=y*5.4;
    // In registered 1254 px units, with the lower edge fixed in the mesh.
    p.torso=[drift*12+bx*36+amp*(lift*5+beat*3),by*13-14*breath-amp*(lift*18+beat*7+warm*Math.min(13,11+2*bounce+2*rock-2*lean))];
    if (sulk>0) {
      const u=Math.min(1,shakeAge/.68);
      const shake=Math.sin(2*Math.PI*u)*Math.sin(Math.PI*u);
      p.x+=(6+2*shake-p.x)*sulk;
      p.z+=(-3.1+1.6*shake)*sulk;
      p.y-=2.6*sulk;
      p.eyeX+=(.56-p.eyeX)*sulk;
      p.eyeY+=(-.18-p.eyeY)*sulk;
      p.eyeL*=1-.17*sulk;
      p.eyeR*=1-.21*sulk;
      p.browL+=(.10-p.browL)*sulk;
      p.browR+=(.025-p.browR)*sulk;
      p.blush+=(.31-p.blush)*sulk;
      if (!talking) {
        p.form+=(-.32-p.form)*sulk;
        p.smile*=1-sulk;
        p.pout+=(.55-p.pout)*sulk;
        p.cheekPuff=sulk;
      }
      p.torso=[p.torso[0]+4*sulk,p.torso[1]-amp*10*sulk];
    }
    return sulk>0 || phase>0 || Math.abs(bx)+Math.abs(by)>.01;
  };
}
