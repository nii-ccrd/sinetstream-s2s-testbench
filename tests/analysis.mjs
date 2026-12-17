import { strict as assert } from 'node:assert';
import { tracks } from '../s2s/subscribers/tracker-dashboard/v1/analysis.js';
const point = (seq, metres, player = 'a') => ({
  stream: player,
  player,
  time: seq * 1000,
  lat: 0,
  lon: ((metres / 6371000) * 180) / Math.PI,
  segment: 0,
});
const a = [point(0, 0), point(1, 2), point(2, 7), point(3, 8)];
const b = a.map((p) => ({ ...p, player: 'b', stream: 'b' }));
const read = (samples, at = 3000) => tracks({ samples, at });
const range = { start: 1000, end: 2000 };
for (const scope of [{ viewport: range, section: { start: 0, end: 3000 } }, { section: range }]) {
  assert.deepEqual(
    tracks({ samples: a, at: 0, ...scope })[0].map((p) => p.time),
    [1000, 2000],
  );
}
const first = read(a)[0];
assert(Math.abs(first[2].acceleration - 3) < 1e-6);
assert(Math.abs(first[3].acceleration + 4) < 1e-6);
assert.equal(read([...a, ...b]).length, 2);
assert.equal(read(a, 1000)[0].length, 2);
for (const gap of [
  { ...a[1], lat: null, lon: null },
  { ...a[1], segment: 1 },
  { ...a[1], stream: 'other' },
]) {
  assert.equal(read([a[0], gap, a[2]])[0].at(-1).acceleration, undefined);
}
assert.deepEqual(read(a, 24000), []);
console.log('PASS single and multiple tracks, GPS acceleration, missing fixes and discontinuities');
