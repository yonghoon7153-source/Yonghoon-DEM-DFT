import test from "node:test";
import assert from "node:assert/strict";
import { attachFilm } from "../src/lib/memoryMedia.ts";

// No network, real object URLs or actual content. Browser decoding is checked separately.
class Video extends EventTarget {
  src = "";
  ended = false;
  currentTime = 0;
  error: MediaError | null = null;
  paused = true;
  muted = false;
  count = 0;
  play() { this.paused = false; this.dispatchEvent(new Event("play")); return Promise.resolve(); }
  pause() { this.paused = true; this.dispatchEvent(new Event("pause")); }
  removeAttribute() { this.src = ""; }
  load() { this.count++; this.error = null; this.ended = false; this.currentTime = 0; }
  emitError() { this.error = { code: 4 } as MediaError; this.dispatchEvent(new Event("error")); }
}
class TestSource extends EventTarget {
  static last: TestSource;
  static enabled = true;
  static isTypeSupported = () => TestSource.enabled;
  readyState = "open";
  endOfStream() { this.readyState = "ended"; }
  addSourceBuffer() {
    const buffer = new EventTarget();
    return Object.assign(buffer, {
      appendBuffer(a: ArrayBuffer) { assert.equal(a.byteLength, 8); buffer.dispatchEvent(new Event("updateend")); },
    });
  }
  constructor() { super(); TestSource.last = this; }
}
function setup(t: test.TestContext, enabled = true) {
  const docs = Object.assign(new EventTarget(),{ hidden:false });
  TestSource.enabled = enabled;
  Object.assign(globalThis, { window:globalThis, document:docs, MediaSource:TestSource });
  const live = new Set<string>();
  let made = 0, errors = 0;
  t.mock.method(URL,"createObjectURL",() => {
    const url = "blob:test-" + made++;
    live.add(url); return url;
  });
  t.mock.method(URL,"revokeObjectURL",(u: string) => { assert.ok(live.delete(u)); });
  const video = new Video();
  const stream = attachFilm(video as unknown as HTMLVideoElement,new ArrayBuffer(8),()=>++errors);
  t.after(() => {
    stream.dispose();
    assert.equal(live.size,0);
    for (const k of ["window","document","MediaSource"]) Reflect.deleteProperty(globalThis,k);
  });
  return { docs, video, stream, live, errors:()=>errors };
}
test("짧은 영상은 한 개만 열고 숨긴 탭에서는 멈춘다. 다시 보기와 해제 후에도 새 자원을 만들지 않는다",t=>{
  const {docs,video:v,stream,live,errors} = setup(t);
  const mse = TestSource.last;
  mse.dispatchEvent(new Event("sourceopen"));
  assert.equal(mse.readyState, "ended");
  v.dispatchEvent(new Event("loadeddata"));
  assert.ok(v.muted && !v.paused);
  docs.hidden = true;
  docs.dispatchEvent(new Event("visibilitychange"));
  assert.ok(v.paused);
  docs.hidden = false;
  stream.toggle();
  assert.equal(v.paused,false);
  v.ended = v.paused = true;
  v.currentTime = 4;
  stream.toggle();
  assert.equal(v.currentTime,0);
  assert.equal(v.count,0);
  assert.equal(v.src,"blob:test-0");
  stream.dispose();
  v.emitError();
  assert.equal(live.size,0);
  assert.equal(errors(),0);
});
test("MSE가 없으면 일반 로컬 동영상으로 열고 끝에서 디코더를 초기화한다",t=>{
  const {video:v,stream,live} = setup(t,false);
  assert.equal(v.src,"blob:test-0");
  v.ended = v.paused = true;
  stream.toggle();
  assert.equal(v.count,1);
  assert.equal(live.size,1);
});
test("열기 오류는 딱 한 번 같은 바이트로 복구한다. 이전 디코더의 늦은 콜백은 무시한다",t=>{
  const {video:v,live,errors} = setup(t);
  const old = TestSource.last;
  v.emitError();
  assert.equal(errors(),0);
  assert.equal(live.size,1);
  assert.equal(v.src,"blob:test-1");
  old.dispatchEvent(new Event("sourceopen"));
  assert.equal(old.readyState,"open");
  v.emitError();
  assert.equal(errors(),1);
});
test("재생 도중 손상은 처음으로 튀지 않고 표지 대체로 넘긴다",t=>{
  const {video:v,errors} = setup(t);
  v.currentTime = 2;
  v.emitError();
  assert.equal(v.currentTime,2);
  assert.equal(errors(),1);
});
