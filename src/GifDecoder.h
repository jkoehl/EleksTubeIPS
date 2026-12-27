#ifndef GIF_DECODER_H
#define GIF_DECODER_H

#include <stdint.h>
#include <string.h>

// Reads GIFs a frame at a time, a row at a time, so no whole picture has to be kept here. Nothing in this
// file needs the clock, so it can be tested on a computer.
//
// GIF compression starts afresh with every frame, so any number of GIFs can share one GifTables.
// Doesn't do interlaced GIFs, or ones that need something cleared or put back between frames.

struct GifTables {
  uint16_t prefix[4096];
  uint8_t suffix[4096];
  uint8_t stack[4097];
  uint8_t row[256];
};

struct GifFrame {
  uint16_t x, y, w, h;
  uint16_t delayMs;
  int16_t transparent;  // The color that leaves what's under it showing, or -1
};

class GifStream {
public:
  enum Result { FRAME, END, BAD };

  // Where the file comes from. Read returns the number of bytes, 0 at the end, and seek is from the start.
  typedef int (*ReadFn)(void *context, uint8_t *buffer, int size);
  typedef bool (*SeekFn)(void *context, uint32_t position);
  // Called for each row of a frame, from the top
  typedef void (*RowFn)(void *context, const GifFrame &frame, uint16_t row, const uint8_t *pixels);

  uint16_t width, height;
  uint16_t palette[256];  // As the displays want it, 565 with the high byte first

  bool open(ReadFn readFn, SeekFn seekFn, void *fileContext) {
    read = readFn;
    seek = seekFn;
    context = fileContext;
    memset(palette, 0, sizeof(palette));
    if (!moveTo(0)) return false;

    uint8_t header[13];
    if (!bytes(header, sizeof(header)) || memcmp(header, "GIF8", 4) != 0) return false;
    width = header[6] | header[7] << 8;
    height = header[8] | header[9] << 8;
    if (width == 0 || width > sizeof(GifTables::row) || height == 0) return false;
    if ((header[10] & 0x80) == 0 || !colors(2 << (header[10] & 7))) return false;

    firstFrame = position();
    return true;
  }

  bool rewind() { return moveTo(firstFrame); }

  Result next(GifTables &tables, GifFrame &frame, RowFn rowFn, void *rowContext) {
    frame.delayMs = 100;
    frame.transparent = -1;

    while (true) {
      int kind = byte();
      if (kind == 0x3b) return END;

      if (kind == 0x21) {
        int label = byte();
        if (label == 0xf9) {
          uint8_t control[5];
          if (!bytes(control, sizeof(control)) || control[0] != 4) return BAD;
          if (((control[1] >> 2) & 7) > 1) return BAD;
          frame.delayMs = (control[2] | control[3] << 8) * 10;
          if (control[1] & 1) frame.transparent = control[4];
        }
        if (label < 0 || !skipBlocks()) return BAD;
      } else if (kind == 0x2c) {
        uint8_t image[9];
        if (!bytes(image, sizeof(image))) return BAD;
        frame.x = image[0] | image[1] << 8;
        frame.y = image[2] | image[3] << 8;
        frame.w = image[4] | image[5] << 8;
        frame.h = image[6] | image[7] << 8;
        if (frame.w == 0 || frame.h == 0 || frame.x + frame.w > width || frame.y + frame.h > height) return BAD;
        if (image[8] & 0xc0) return BAD;  // Its own colors, or interlaced
        return pixels(tables, frame, rowFn, rowContext) && skipBlocks() ? FRAME : BAD;
      } else {
        return BAD;
      }
    }
  }

private:
  ReadFn read;
  SeekFn seek;
  void *context;
  uint32_t firstFrame;
  uint32_t bufferStart;  // Where in the file the buffer is from
  int bufferSize, bufferPos;
  int blockLeft;
  uint8_t buffer[4096];

  uint32_t position() { return bufferStart + bufferPos; }

  bool moveTo(uint32_t to) {
    bufferStart = to;
    bufferSize = bufferPos = blockLeft = 0;
    return seek(context, to);
  }

  int byte() {
    if (bufferPos >= bufferSize) {
      bufferStart += bufferSize;
      bufferPos = 0;
      bufferSize = read(context, buffer, sizeof(buffer));
      if (bufferSize <= 0) {
        bufferSize = 0;
        return -1;
      }
    }
    return buffer[bufferPos++];
  }

  bool bytes(uint8_t *to, int count) {
    while (count--) {
      int b = byte();
      if (b < 0) return false;
      *to++ = b;
    }
    return true;
  }

  bool colors(int count) {
    for (int i = 0; i < count; i++) {
      uint8_t c[3];
      if (!bytes(c, 3)) return false;
      uint16_t color = (c[0] & 0xf8) << 8 | (c[1] & 0xfc) << 3 | c[2] >> 3;
      palette[i] = color << 8 | color >> 8;
    }
    return true;
  }

  // The rest of the current block and all that follow it
  bool skipBlocks() {
    while (true) {
      while (blockLeft > 0) {
        if (byte() < 0) return false;
        blockLeft--;
      }
      int size = byte();
      if (size < 0) return false;
      if (size == 0) return true;
      blockLeft = size;
    }
  }

  // The next byte of a frame's data, or -1 at its end
  int dataByte() {
    if (blockLeft == 0) {
      int size = byte();
      if (size <= 0) {
        if (size == 0) bufferPos--;  // Leave the end marker for skipBlocks()
        return -1;
      }
      blockLeft = size;
    }
    blockLeft--;
    return byte();
  }

  bool pixels(GifTables &t, const GifFrame &frame, RowFn rowFn, void *rowContext) {
    int minBits = byte();
    if (minBits < 2 || minBits > 8) return false;

    const int clear = 1 << minBits, end = clear + 1;
    int next = end + 1, bits = minBits + 1, previous = -1;
    uint8_t first = 0;
    uint32_t held = 0;
    int heldBits = 0;
    uint16_t x = 0, y = 0;
    blockLeft = 0;

    for (int i = 0; i < clear; i++) t.suffix[i] = i;

    while (y < frame.h) {
      while (heldBits < bits) {
        int b = dataByte();
        if (b < 0) return false;
        held |= (uint32_t)b << heldBits;
        heldBits += 8;
      }
      int code = held & ((1 << bits) - 1);
      held >>= bits;
      heldBits -= bits;

      if (code == clear) {
        next = end + 1;
        bits = minBits + 1;
        previous = -1;
        continue;
      }
      if (code == end) return false;  // Before the last row

      int depth = 0, c = code;
      if (previous < 0) {
        if (code > end) return false;
      } else if (code >= next) {
        if (code > next) return false;
        t.stack[depth++] = first;
        c = previous;
      }
      // Each code's prefix is lower than it, so this ends, and within the stack
      while (c > end) {
        t.stack[depth++] = t.suffix[c];
        c = t.prefix[c];
      }
      first = t.suffix[c];
      t.stack[depth++] = first;

      if (previous >= 0 && next < 4096) {
        t.prefix[next] = previous;
        t.suffix[next] = first;
        next++;
        if (next == (1 << bits) && bits < 12) bits++;
      }
      previous = code;

      while (depth > 0 && y < frame.h) {
        t.row[x++] = t.stack[--depth];
        if (x == frame.w) {
          rowFn(rowContext, frame, y++, t.row);
          x = 0;
        }
      }
    }

    return true;
  }
};

#endif // GIF_DECODER_H
