// Compares what play_scene wrote with what the previewer shows. Usage: node compare.mjs FOLDER OUTPUT
import { readFileSync } from 'fs';
import { parse, files, compile, segmentAt, frameAt, lightsAt } from '../timeline.mjs';
import { decodeGif } from '../gif.mjs';
const [folder, output] = process.argv.slice(2), scene = parse(readFileSync(`${folder}/scene.txt`, 'utf8')), assets = {};
for (const f of files(scene)) {
  const b = readFileSync(`${folder}/${f}`);
  assets[f] = decodeGif(b.buffer.slice(b.byteOffset, b.byteOffset + b.length));
}
const { tracks, lights, length, errors } = compile(scene, assets), played = readFileSync(output), SCREEN = 135 * 240;
let at = 0, screens = 0, wrong = 0, wrongLights = 0;
for (let t = 40; t < length; t += 80) {
 for (let tube = 0; tube < 6; tube++, screens++) {
  const { rgba } = frameAt(segmentAt(tracks[tube], t), t);
  let same = true;
  for (let i = 0; i < SCREEN; i++, at += 2) {
    const c = (rgba[i * 4] & 0xf8) << 8 | (rgba[i * 4 + 1] & 0xfc) << 3 | rgba[i * 4 + 2] >> 3;
    if (played[at] !== c >> 8 || played[at + 1] !== (c & 255)) same = false;
  }
  if (!same && ++wrong <= 5) console.log(`  Different: tube ${tube + 1} at ${t / 1000} s`);
 }
 const colors = lightsAt(lights, t).flat();
 if (colors.some((v, i) => played[at + i] !== v) && ++wrongLights <= 5) console.log(`  Different: lights at ${t / 1000} s`);
 at += colors.length;
}
const ok = !wrong && !wrongLights && !errors.length && at === played.length;
console.log(`${folder.split('/').pop()}: ${screens} screens compared, ${wrong} different, ${lights.length ? `lights differ ${wrongLights} times` : 'no lights'}${ok ? '' : '. FAILED'}`);
process.exit(ok ? 0 : 1);
