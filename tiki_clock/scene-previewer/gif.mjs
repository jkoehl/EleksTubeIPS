// Small GIF decoder. It works from the raw file, rather than letting the browser play the GIF, so that
// the previewer can show any frame on demand and knows how much of the screen each one redraws.
export function decodeGif(buffer) {
  const b = new Uint8Array(buffer);
  if (String.fromCharCode(...b.slice(0, 3)) !== 'GIF') throw new Error('not a GIF');
  let p = 6;
  const u16 = () => { const v = b[p] | (b[p + 1] << 8); p += 2; return v; };
  const width = u16(), height = u16();
  const flags = b[p]; p += 3;
  const table = n => { const t = b.subarray(p, p + 3 * n); p += 3 * n; return t; };
  const globalTable = flags & 0x80 ? table(2 << (flags & 7)) : null;
  const canvas = new Uint8ClampedArray(width * height * 4);
  for (let i = 3; i < canvas.length; i += 4) canvas[i] = 255;   // Black, like a cleared screen
  const frames = [];
  let delay = 100, transparent = -1, disposal = 0;

  const blocks = () => {
    const start = p; let size = 0;
    while (b[p]) { size += b[p]; p += b[p] + 1; }
    p++;
    const out = new Uint8Array(size);
    for (let q = start, o = 0; b[q]; q += b[q] + 1) { out.set(b.subarray(q + 1, q + 1 + b[q]), o); o += b[q]; }
    return out;
  };

  while (p < b.length) {
    const kind = b[p++];
    if (kind === 0x3b) break;
    if (kind === 0x21) {
      const label = b[p++], data = blocks();
      if (label === 0xf9) {
        disposal = (data[0] >> 2) & 7;
        transparent = data[0] & 1 ? data[3] : -1;
        delay = (data[1] | (data[2] << 8)) * 10 || 100;
      }
    } else if (kind === 0x2c) {
      const x = u16(), y = u16(), w = u16(), h = u16(), f = b[p++];
      const colors = f & 0x80 ? table(2 << (f & 7)) : globalTable;
      const minBits = b[p++];
      const pixels = lzw(minBits, blocks(), w * h);
      const before = disposal === 3 ? canvas.slice() : null;
      const rows = [];
      if (f & 0x40) for (const [s, d] of [[0, 8], [4, 8], [2, 4], [1, 2]]) for (let r = s; r < h; r += d) rows.push(r);
      for (let r = 0; r < h; r++) {
        const row = f & 0x40 ? rows[r] : r;
        for (let c = 0; c < w; c++) {
          const v = pixels[r * w + c];
          if (v === transparent || x + c >= width || y + row >= height) continue;
          const o = ((y + row) * width + x + c) * 4;
          canvas[o] = colors[v * 3]; canvas[o + 1] = colors[v * 3 + 1]; canvas[o + 2] = colors[v * 3 + 2];
        }
      }
      frames.push({ rgba: canvas.slice(), delay, area: w * h });
      if (disposal === 2) {
        for (let r = y; r < Math.min(y + h, height); r++) for (let c = x; c < Math.min(x + w, width); c++)
          canvas.fill(0, (r * width + c) * 4, (r * width + c) * 4 + 3);
      } else if (before) canvas.set(before);
      transparent = -1; disposal = 0; delay = 100;
    } else throw new Error('damaged GIF');
  }
  if (!frames.length) throw new Error('GIF has no frames');
  let duration = 0;
  for (const f of frames) { f.start = duration; duration += f.delay; }
  return { width, height, frames, duration };
}

function lzw(minBits, data, count) {
  const out = new Uint8Array(count), prefix = new Uint16Array(4096), suffix = new Uint8Array(4096), stack = new Uint8Array(4097);
  const clear = 1 << minBits, end = clear + 1;
  for (let i = 0; i < clear; i++) suffix[i] = i;
  let bits = minBits + 1, next = end + 1, prev = -1, first = 0, acc = 0, have = 0, o = 0;
  for (let i = 0; i < data.length && o < count;) {
    while (have < bits && i < data.length) { acc |= data[i++] << have; have += 8; }
    while (have >= bits && o < count) {
      let code = acc & ((1 << bits) - 1);
      acc >>>= bits; have -= bits;
      if (code === clear) { bits = minBits + 1; next = end + 1; prev = -1; continue; }
      if (code === end) return out;
      const current = code; let s = 0;
      if (prev === -1) { out[o++] = first = suffix[code]; prev = code; continue; }
      if (code >= next) { stack[s++] = first; code = prev; }
      while (code > end) { stack[s++] = suffix[code]; code = prefix[code]; }
      first = suffix[code]; stack[s++] = first;
      if (next < 4096) { prefix[next] = prev; suffix[next++] = first; if (next === 1 << bits && bits < 12) bits++; }
      prev = current;
      while (s && o < count) out[o++] = stack[--s];
    }
  }
  return out;
}
