import type { Pref } from './preferenceIndex.ts';

export const slop = 6;
export const isSweep = (dx:number,dy:number) => Math.hypot(dx,dy) >= slop;
export const duplicate = (delay:number) => delay >= 0 && delay < 330;
export const stepVolume = (v:number) => Math.min(20,Math.max(0,Math.round(v*20)))/20;
export function dragVolume(value:number, dx:number, dy:number, width:number) {
  if(width<=0 || Math.abs(dx)<slop || Math.abs(dy)>=Math.abs(dx)) return value;
  return stepVolume(value + dx/width);
}
export function impact(key:Pref, deletesMemory=false) {
  if(deletesMemory || ['erase','drive','bridgeUrl','sendFrames','useCamera','useStt','saveVideo','backup'].includes(key))return 'high';
  if(['voiceOn','voiceBrowserFallback','speech','allowVocative','rememberPractice','collectMoments','remindOn','engine'].includes(key))return 'medium';
  return 'low';
}
