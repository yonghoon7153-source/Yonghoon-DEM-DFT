import test from "node:test";
import assert from "node:assert/strict";
import {load} from "../src/lib/store.ts";
import {missingNotice, unavailable} from "../src/lib/coachingChoice.ts";
import {sendForFeedback} from "../src/lib/loopSync.ts";
import type {SessionRecord} from "../src/lib/types.ts";

test("a persisted visit does not grant measurement consent or discard customized settings", t=>{
  for(const settings of [{useCamera:true,useStt:true,voiceOn:true},{useCamera:false,useStt:true,voiceOn:false}]){
    const old=Object.getOwnPropertyDescriptor(globalThis,'localStorage');
    try {
      Object.defineProperty(globalThis,'localStorage',{configurable:true,value:{getItem:()=>JSON.stringify({settings})}});
      const d=load();
      assert.ok(!d.flags['measurement:v1']);
      for(const [key,v] of Object.entries(settings))assert.equal(d.settings[key as keyof typeof settings],v);
    }finally{
      if(old)Object.defineProperty(globalThis,'localStorage',old);
      else Reflect.deleteProperty(globalThis,'localStorage');
    }
  }
});
test("preflight names the missing inputs and report explains their absence",()=>{
  for(const camera of [false,true])for(const speech of [false,true]){
    const measurement={camera,speech};
    const text=missingNotice(measurement);
    if(!speech)assert.match(text,/말속도·군말/);
    if(!camera)assert.match(text,/시선/);
    const reasons=unavailable({measurement,summary:{micAvailable:true} as SessionRecord["summary"]}).join(' ');
    assert.equal(reasons.includes("꺼져 있었어요"),!camera||!speech);
  }
});
test("no metadata POST if recordings are missing or sizes differ",async t=>{
  const post=t.mock.method(globalThis,'fetch',()=>{throw Error("unexpected request")});
  for(const blobs of [[],[new Blob(["a"])]])
    await assert.rejects(sendForFeedback("https://review.invalid",{video:{bytes:20}} as SessionRecord,blobs),/원본 파일/);
  assert.equal(post.mock.callCount(),0);
});
