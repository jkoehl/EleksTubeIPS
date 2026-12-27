// Checks scenes with the previewer's own rules. Usage: node check_scene.mjs FOLDER... Exits with 1 if one has errors.
import { readFileSync } from 'fs';
import { execFileSync } from 'child_process';
import { parse, files, compile } from './timeline.mjs';
import { decodeGif } from './gif.mjs';
let failed = 0;
for (const folder of process.argv.slice(2)) {
  const scene = parse(readFileSync(`${folder}/scene.txt`, 'utf8')), assets = {};
  for (const f of files(scene)) {
    try {
      if (f.endsWith('.gif')) { const b = readFileSync(`${folder}/${f}`); assets[f] = decodeGif(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); }
      else {
        const size = execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', `${folder}/${f}`]).toString().trim().split(',').map(Number);
        const rgba = new Uint8ClampedArray(execFileSync('ffmpeg', ['-v', 'error', '-i', `${folder}/${f}`, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], { maxBuffer: 1e8 }));
        assets[f] = { width: size[0], height: size[1], frames: [{ rgba, start: 0, area: size[0] * size[1] }] };
      }
    } catch (e) { scene.errors.push(`${f}: ${e.message.split('\n')[0]}`); }
  }
  const { errors, notes } = compile(scene, assets);
  for (const e of errors) console.log(`  Error: ${e}`);
  for (const n of notes) console.log(`  Note: ${n}`);
  if (errors.length) failed = 1;
}
process.exit(failed);
