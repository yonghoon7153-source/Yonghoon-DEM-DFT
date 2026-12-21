import test from 'node:test';
import assert from 'node:assert/strict';
import {isSweep,duplicate,impact,stepVolume,dragVolume} from '../src/lib/touchSafety.ts';
test('allow small tremor but block 7px and diagonal swipes',()=>{
 assert.equal(isSweep(2,3),false);assert.ok(isSweep(0,7));assert.ok(isSweep(-5,4));
});
test('rapid repeats have a bounded lockout',()=>{
 assert.ok(duplicate(100));assert.ok(!duplicate(330));
});
test('volume uses relative drag, not track position',()=>{
 assert.equal(dragVolume(.8,0,0,200),.8);assert.equal(dragVolume(.8,10,0,200),.85);
});
test('vertical movement leaves volume alone',()=>assert.equal(dragVolume(.8,-15,40,200),.8));
test('volume steps clamp at both ends',()=>{
 assert.equal(stepVolume(1.1),1);assert.equal(stepVolume(-.1),0);assert.equal(stepVolume(.1+.05),.15);
});
test('light settings can be applied directly',()=>{
 for(const k of ['voiceVolume','reduceMotion','mascotSize','fastTyping'] as const)assert.equal(impact(k),'low');
});
test('voice and speech require review',()=>{
 for(const k of ['voiceOn','speech','collectMoments','voiceBrowserFallback'] as const)assert.equal(impact(k),'medium');
});
test('deleting memory raises the confirmation level',()=>{
 assert.equal(impact('rememberPractice'),'medium');assert.equal(impact('rememberPractice',true),'high');
});
test('external data and device access require explicit approval',()=>{
 for(const k of ['sendFrames','bridgeUrl','useCamera','useStt','saveVideo','drive','erase','backup'] as const)assert.equal(impact(k),'high');
});
