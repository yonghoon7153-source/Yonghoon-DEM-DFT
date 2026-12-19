import test from "node:test";
import assert from "node:assert/strict";
import { applyPref, GROUPS, paceValue, PREFS, reverseSpeech, searchPrefs, snapshot, validAddress } from "../src/lib/preferenceIndex.ts";
import { DEFAULT_SETTINGS, load, mergeSettings } from "../src/lib/store.ts";
import { changeSpeech, speechMode } from "../src/lib/relationship.ts";

test("every user-facing preference appears in one group and exposes effect, default and timing",()=>{
 const keys=GROUPS.flatMap(([group])=>searchPrefs("",group));
 assert.equal(keys.length,new Set(keys).size);
 assert.equal(keys.length,Object.keys(PREFS).length);
 for(const meta of Object.values(PREFS)){
   assert.ok(meta.help.trim() && meta.when.trim() && meta.initial.trim() && meta.label.trim());
 }
 for(const key of Object.keys(DEFAULT_SETTINGS)){
   if(["paceMax","paceMin","banmal","mascotOutfit"].includes(key))continue;
   assert.ok(key in PREFS,key);
 }
 assert.ok(!("mascotOutfit" in PREFS));
});
test("plain-language searches match aliases and never consume saved personal values",()=>{
 for(const [q,k] of Object.entries({"하은":"voiceOn","웹":undefined,"반말":"speech","볼륨":"voiceVolume","카메라 권한":"useCamera","구글 드라이브":"drive","되감기":undefined,"시선":"useCamera","모션":"reduceMotion","연습 알림":"remindOn","녹음 저장":"saveVideo","대체":"voiceBrowserFallback","내 대본":"drive","속도":"pace","PC":"bridgeUrl","지우기":"erase"})){
   if(k)assert.ok((searchPrefs(q,"plan") as string[]).includes(k),q);
   else assert.equal(searchPrefs(q,"record").length,0);
 }
});
test("pace pairs are atomic; empty, inverted and decimal entries cannot be saved",()=>{
 assert.deepEqual( paceValue("260","340"),{paceMin:260,paceMax:340});
 for(const pair of [["","320"],["85",""],["0","1"],["260","230"],["280","280"],["2.1","3"],["-1","5"],["8","1e5"]])assert.equal(paceValue(pair[0],pair[1]),null);
});
test("PC address allows opt-out and an HTTPS path only",()=>{
 for(const host of ["","https://example.test/coach"])assert.ok(validAddress(host));
 for(const host of ["data:,","http://example.test","https://","https://a:b@example.test","https://example.test/?q=x","https://example.test/#test"])assert.equal(validAddress(host),false);
});
test("undo restores the touched key but leaves the draft, settings and unrelated changes alone",()=>{
 const old=load(),delta={voiceVolume:.35},saved=snapshot(old,delta);
 const d=applyPref({...old,draft:"연습"},delta);
 const restored=applyPref(applyPref(d,{fastTyping:true}),saved);
 assert.equal(restored.draft,"연습");
 assert.equal(restored.settings.voiceVolume,DEFAULT_SETTINGS.voiceVolume);
 assert.equal(restored.settings.fastTyping,true);
 assert.equal(old.settings.fastTyping,false);
});
test("speech undo cannot turn an undecided choice into consent",()=>{
 const d=load(),back=reverseSpeech(d);
 const declined=back(changeSpeech(d,"casual"));
 assert.equal(speechMode(declined),"ask");
 assert.equal(declined.flags.banmal_ok,false);
 assert.equal(speechMode(changeSpeech(d,"polite")),"polite");
});
test("restoring speech consent also restores the opt-in to casual nicknames",()=>{
 const d=applyPref(changeSpeech(load(),"casual"),{allowVocative:true});
 const changed=changeSpeech(d,"polite");
 assert.equal(changed.settings.allowVocative,false);
 const restored=reverseSpeech(d)(changed);
 assert.equal(speechMode(restored),"casual");assert.equal(restored.settings.allowVocative,true);
});
test("disabling voice fallback withdraws the separate device consent through reload",()=>{
 const d=applyPref(load(),{voiceBrowserFallback:true});
 assert.equal(d.settings.deviceVoiceConsent,1);
 const withdrawn=applyPref(d,{voiceBrowserFallback:false});
 assert.equal(mergeSettings(withdrawn.settings).voiceBrowserFallback,false);
 assert.equal(withdrawn.settings.deviceVoiceConsent,undefined);
 assert.equal(mergeSettings({voiceBrowserFallback:true}).voiceBrowserFallback,false);
});
test("context clears survive reloading; typed drafts and other keys are retained",()=>{
 const d=applyPref({...load(),draft:"연습"},{researchTopic:"",talkDate:""});
 const restored=mergeSettings(d.settings);
 assert.equal(restored.researchTopic,"");assert.equal(restored.talkDate,"");assert.equal(d.draft,"연습");
});
test("discarding the previous opening does not erase history and cannot undo deletion",()=>{
 const d=load();
 d.openingMemory={kind:"conclusion",sessionId:"practice"};
 const old=snapshot(d,{rememberPractice:false});
 const off=applyPref(d,{rememberPractice:false});
 assert.equal(off.openingMemory,undefined);
 assert.equal(applyPref(off,old).openingMemory,undefined);
 assert.equal(off.sessions,d.sessions);
});

