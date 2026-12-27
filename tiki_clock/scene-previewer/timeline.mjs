// Reads scene.txt and works out what every tube shows at any moment. No browser code in here, so the
// rules can be tested alone and copied into the firmware later.
export const TUBES = 6, WIDTH = 135, HEIGHT = 240, MAX_GIFS = 2, MAX_LIGHTS = 64, ZONES = 12;
export const FRAME_MS = 80;                 // One frame at 12.5 fps
export const STILL_BYTES = 136 * 240 + 1078; // As an 8-bit BMP
const SPI_HZ = 40e6;
export const sendMs = area => area * 16 / SPI_HZ * 1000;

export function parse(text) {
  const scene = { name: '', length: 0, climax: 0, warning: 'ffa000', events: [], lights: [], errors: [] };
  text.split(/\r?\n/).forEach((raw, i) => {
    const line = raw.replace(/#.*/, '').trim();
    if (!line) return;
    const bad = why => scene.errors.push(`Line ${i + 1}: ${why}`);
    let m;
    if ((m = line.match(/^name\s+(.+)$/i))) { scene.name = m[1]; return; }
    if ((m = line.match(/^length\s+(\d+(?:\.\d+)?)$/i))) { scene.length = Math.round(m[1] * 1000); return; }
    if ((m = line.match(/^climax\s+(\d+(?:\.\d+)?)$/i))) { scene.climax = Math.round(m[1] * 1000); return; }
    if ((m = line.match(/^warning\s+([0-9a-f]{6})$/i))) { scene.warning = m[1].toLowerCase(); return; }
    if ((m = line.match(/^(\d+(?:\.\d+)?)\s+lights\s+(.*)$/i))) {
      const at = Math.round(m[1] * 1000);
      m = m[2].toLowerCase().match(/^(all|tubes|under|[1-6](?:-[1-6])?)\s+([0-9a-f]{6})\s+(\d{1,3})%(?:\s+fade\s+(\d+(?:\.\d+)?))?(?:\s+(flicker|pulse))?$/);
      if (!m) return bad('use "lights all ff8000 50%", then "fade 1.5", "flicker" or "pulse" if you like. Instead of all, it can be tubes, under, 3 or 3-5');
      const zones = lightZones(m[1]), percent = +m[3], fade = Math.round((m[4] ?? 0) * 1000);
      if (!zones.length) return bad(`"${m[1]}" is the wrong way round`);
      if (percent > 100) return bad('the brightness is more than 100%');
      if (fade > 60000) return bad('a fade can take up to 60 seconds');
      const rgb = [0, 2, 4].map(c => parseInt(m[2].slice(c, c + 2), 16));
      scene.lights.push({ at, zones, to: [...rgb.map(v => v * percent), m[5] === 'flicker' ? 100 : 0, m[5] === 'pulse' ? 100 : 0], fade, line: i + 1 });
      return;
    }
    m = line.match(/^(\d+(?:\.\d+)?)\s+tube\s+(\d+)\s+(\w+)(?:\s+(\S+))?(?:\s+(\w+))?$/i);
    if (!m) return bad(`can't read "${line}"`);
    const e = { at: Math.round(m[1] * 1000), tube: +m[2], action: m[3].toLowerCase(), file: m[4], mode: m[5]?.toLowerCase(), line: i + 1 };
    if (e.tube < 1 || e.tube > TUBES) return bad(`there's no tube ${e.tube}`);
    if (e.action === 'show') { if (!e.file || e.mode) return bad('use "show picture.png"'); }
    else if (e.action === 'play') { if (!e.file || !['loop', 'once'].includes(e.mode)) return bad('use "play file.gif loop" or "play file.gif once"'); }
    else if (e.action === 'freeze' || e.action === 'finish') { if (e.file) return bad(`"${e.action}" takes no file`); }
    else return bad(`unknown action "${e.action}"`);
    scene.events.push(e);
  });
  if (!scene.length) scene.errors.push('Add a "length" line, in seconds');
  for (const e of [...scene.events, ...scene.lights]) if (scene.length && e.at >= scene.length) scene.errors.push(`Line ${e.line}: starts after the scene ends`);
  if (scene.climax > scene.length) scene.errors.push('The climax is after the scene ends');
  scene.events.sort((a, b) => a.at - b.at || a.line - b.line);
  scene.lights.sort((a, b) => a.at - b.at || a.line - b.line);
  if (scene.lights.length > MAX_LIGHTS) scene.errors.push(`There are more than ${MAX_LIGHTS} "lights" lines`);
  if (scene.lights.length && new Set(scene.lights.filter(e => e.at === 0).flatMap(e => e.zones)).size < ZONES) scene.errors.push('A scene with lights has to set all of them at time 0');
  return scene;
}

// Zones 0 to 5 are behind the tubes and 6 to 11 underneath, both from the left
function lightZones(where) {
  const six = [0, 1, 2, 3, 4, 5];
  if (where === 'tubes') return six;
  if (where === 'under') return six.map(z => z + 6);
  const [from, to = from] = where === 'all' ? [1, 6] : where.split('-').map(Number);
  const tubes = six.filter(z => z + 1 >= from && z + 1 <= to);
  return [...tubes, ...tubes.map(z => z + 6)];
}

// The color of each zone. The same sums as src/SceneLights.h, in whole numbers so that they match exactly.
export function lightsAt(lights, t) {
  const zones = Array.from({ length: ZONES }, () => ({ start: 0, fade: 0, from: [0, 0, 0, 0, 0], to: [0, 0, 0, 0, 0] }));
  const value = (z, c, ms) => ms - z.start >= z.fade ? z.to[c] : z.from[c] + Math.trunc((z.to[c] - z.from[c]) * (ms - z.start) / z.fade);
  for (const e of lights) {
    if (e.at > t) break;
    for (const n of e.zones) zones[n] = { start: e.at, fade: e.fade, from: e.to.map((_, c) => value(zones[n], c, e.at)), to: e.to };
  }
  const ms = Math.floor(t);
  let x = ms % 2000;
  if (x > 1000) x = 2000 - x;
  const wave = Math.floor(Math.floor(x * x / 1000) * (3000 - 2 * x) / 1000);
  return zones.map((z, n) => {
    const level = 1000 - Math.floor(value(z, 3, ms) * noise(n, ms) * 5 / 255) - Math.floor(value(z, 4, ms) * wave * 6 / 1000);
    return [0, 1, 2].map(c => Math.floor(value(z, c, ms) * level / 100000));
  });
}

function random(step, z) {
  let x = (Math.imul(step, 374761393) + Math.imul(z, 668265263)) >>> 0;
  x = Math.imul(x ^ (x >>> 13), 1274126177) >>> 0;
  return (x ^ (x >>> 16)) & 255;
}

function noise(z, ms) {
  const step = Math.floor(ms / 90), part = ms % 90;
  return Math.floor((random(step, z) * (90 - part) + random(step + 1, z) * part) / 90);
}

export const files = scene => [...new Set(scene.events.filter(e => e.file).map(e => e.file))];

// assets maps a file name to { width, height, frames, duration }. A still is one frame with no duration.
export function compile(scene, assets) {
  const errors = [...scene.errors], notes = [];
  const tracks = Array.from({ length: TUBES }, () => []);
  let nextSwap = 0;
  for (const e of scene.events) {
    const track = tracks[e.tube - 1], last = track.at(-1), asset = assets[e.file];
    if (e.file && !asset) { errors.push(`Line ${e.line}: can't load ${e.file}`); continue; }
    if (e.action === 'show' || e.action === 'play') {
      if (e.action === 'play' && !asset.duration) { errors.push(`Line ${e.line}: ${e.file} isn't animated, use "show"`); continue; }
      if (asset.width !== WIDTH || asset.height !== HEIGHT) errors.push(`Line ${e.line}: ${e.file} is ${asset.width}x${asset.height}, not ${WIDTH}x${HEIGHT}`);
      let start = e.at;
      // Pictures that change together go one per frame, so they never hold up the GIFs
      if (e.action === 'show' && e.at > 0) { start = Math.max(start, nextSwap); nextSwap = start + FRAME_MS; }
      if (last) last.stop = Math.min(last.stop, start);
      track.push({ start, stop: e.action === 'show' ? start : e.mode === 'once' ? start + asset.duration : Infinity, file: e.file, asset, gif: e.action === 'play', line: e.line });
    } else if (!last?.gif || last.stop <= e.at) {
      notes.push(`Line ${e.line}: nothing is playing on tube ${e.tube} to ${e.action}`);
    } else {
      const played = e.at - last.start;
      last.stop = e.action === 'freeze' ? e.at : Math.min(last.stop, last.start + Math.max(1, Math.ceil(played / last.asset.duration)) * last.asset.duration);
    }
  }
  tracks.forEach((track, i) => {
    if (track[0]?.start !== 0) errors.push(`Tube ${i + 1} needs a picture or GIF at time 0`);
    for (const s of track) s.stop = Math.min(s.stop, scene.length);
    track.forEach((s, n) => {
      if (n === 0 || !s.gif) return;
      const changed = difference(s.asset.frames[0].rgba, frameAt(track[n - 1], s.start).rgba);
      // When one GIF carries on from another, some change is just the normal motion between two frames
      const before = track[n - 1], limit = before.gif ? Math.max(0.02, 1.25 * motion(before.asset), 1.25 * motion(s.asset)) : 0.02;
      if (changed > limit) notes.push(`Tube ${i + 1} jumps at ${(s.start / 1000).toFixed(1)} s: ${s.file} starts ${Math.round(changed * 100)}% different from what's showing`);
    });
  });
  const load = [];
  let over = null;
  for (let t = 0; t < scene.length; t += FRAME_MS) {
    const slot = { t, gifs: 0, ms: 0 };
    tracks.forEach(track => track.forEach(s => {
      if (s.gif) {
        if (s.start < t + FRAME_MS && s.stop > t) {
          if (s.start <= t) slot.gifs++;
          slot.ms += sendMs(frameAt(s, Math.max(t, s.start)).area);
        }
      } else if (t > 0 && s.start >= t && s.start < t + FRAME_MS) slot.ms += sendMs(WIDTH * HEIGHT);
    }));
    load.push(slot);
    if (slot.gifs > MAX_GIFS) over ??= t;
  }
  if (over !== null) errors.push(`More than ${MAX_GIFS} GIFs play at once, first at ${(over / 1000).toFixed(1)} s`);
  return { ...scene, tracks, load, errors, notes };
}

export function frameAt(segment, t) {
  const { frames, duration } = segment.asset;
  if (!segment.gif) return frames[0];
  const played = Math.min(t, segment.stop) - segment.start;
  if (played <= 0) return frames[0];
  let at = played % duration;
  if (t >= segment.stop && at === 0) return frames.at(-1);   // Stopped at the end of a loop
  let i = frames.length - 1;
  while (frames[i].start > at) i--;
  return frames[i];
}

export function segmentAt(track, t) {
  let found = track[0];
  for (const s of track) if (s.start <= t) found = s;
  return found;
}

// How much a GIF usually changes from frame to frame, leaving out its few biggest changes
function motion({ frames }) {
  const steps = frames.slice(1).map((f, i) => difference(f.rgba, frames[i].rgba)).sort((a, b) => a - b);
  return steps[Math.floor(steps.length * 0.9)] ?? 0;
}

// The share of pixels that are clearly different
function difference(a, b) {
  if (a.length !== b.length) return 1;
  let n = 0;
  for (let i = 0; i < a.length; i += 4) if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 60) n++;
  return n / (a.length / 4);
}
