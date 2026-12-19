// Each tile is the registered renderer's own neutral mouth at 384 px.
// Use the audio envelope, never microphone levels or a wall-clock loop.
export type Track = { readonly current: number; readonly round?: number; readonly aperture?: number };
export function speechFrame(track?: Track, ended = false) {
  const level = track?.current ?? 0;
  if (ended || !(level > .045)) return 0;
  const aperture = Math.min(1.25, Math.max(.55, track?.aperture ?? 1));
  const open = Math.min(9, Math.round(.76 * .91 * Math.sqrt(Math.min(1, level)) * aperture / .09));
  const round = Math.round(Math.min(1, Math.max(0, track?.round ?? 0)) * 2);
  return round * 10 + open;
}
