// Checks that the clock and the previewer agree about lights, with random scripts and broken ones.
// Usage: node lights.mjs PROGRAM, which is lights.cpp compiled
import { execFileSync } from 'child_process';
import { parse, lightsAt } from '../timeline.mjs';
let seed = 1;
const rnd = n => (seed = (Math.imul(seed, 1103515245) + 12345) >>> 0, (seed >>> 8) % n), pick = a => a[rnd(a.length)];
const start = 'length 12\n' + [1, 2, 3, 4, 5, 6].map(t => `0 tube ${t} show a.gif\n`).join('');
const where = ['all', 'tubes', 'under', '1', '6', '1-6', '2-4', '5-5'];
const change = at => `${at} lights ${pick(where)} ${rnd(1 << 24).toString(16).padStart(6, '0')} ${rnd(101)}%${pick(['', ` fade ${rnd(4000) / 1000}`])}${pick(['', ' flicker', ' pulse'])}\n`;
const good = Array.from({ length: 200 }, () => start + '0 lights all 102030 50%\n' + Array.from({ length: rnd(40) }, () => change(rnd(11900) / 1000)).join(''));
good.push(start, start + '0 lights tubes ffffff 100%\n0 lights under ffffff 100%\n', start + '0 lights all ffffff 100% fade 60\n');
good.push(start + 'climax 7.5\nwarning 9020ff\n', start + 'climax 12\n');
const ok = '0 lights all ff8000 50%\n';
const bad = ['0 lights all', '0 lights all ff8000', '0 lights all ff80 50%', '0 lights all ff800g 50%', '0 lights all #ff8000 50%', '0 lights all ff8000 50',
  '0 lights all ff8000 101%', '0 lights all ff8000 -1%', '0 lights 7 ff8000 50%', '0 lights 0 ff8000 50%', '0 lights 4-2 ff8000 50%', '0 lights 1- ff8000 50%',
  '0 lights all ff8000 50% fade', '0 lights all ff8000 50% fade x', '0 lights all ff8000 50% fade 61', '0 lights all ff8000 50% blink',
  '0 lights all ff8000 50% flicker fade 1', '0 lights all ff8000 50% fade 1 pulse more', '0 lights all ff8000 50% fade 1 pulse 2 3 4', 'x lights all ff8000 50%']
  .map(l => start + ok + l + '\n').concat(['climax', 'climax x', 'climax 12.1', 'climax 1 2', 'warning', 'warning red', 'warning #ff0000', 'warning ff0000 50%'].map(l => start + l + '\n'), start + '0 lights 1-5 ff8000 50%\n', start + '1 lights all ff8000 50%\n', start + ok.repeat(65));
const scripts = [...good, ...bad];
const played = execFileSync(process.argv[2], { input: scripts.map(s => s + '=\n').join(''), maxBuffer: 1e9 }).toString().split('\n');
let wrong = 0;
scripts.forEach((script, i) => {
  const { lights, length, errors } = parse(script);
  let mine = '';
  if (errors.length) mine = 'bad';
  else for (let t = 0; t < length; t += 40) mine += lightsAt(lights, t).flat().map(v => v.toString(16).padStart(2, '0')).join('');
  if (mine !== played[i] || (mine === 'bad') !== (i >= good.length)) { if (++wrong <= 5) console.log(`  Different: script ${i}\n${script.slice(start.length)}`); }
});
console.log(`lights: ${good.length} random and ${bad.length} broken scripts compared, ${wrong} different${wrong ? '. FAILED' : ''}`);
process.exit(wrong ? 1 : 0);
