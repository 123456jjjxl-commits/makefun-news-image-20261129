// news-image-20261129: copy the finished infographic to the grader's output.
//
// The entry is one picture, entry.png, drawn in this session (see
// render_poster.py, which renders poster.html's layout with PIL over
// background art generated in the same session). This program does the only
// thing the grader needs: put those exact bytes at /output/entry.png, twice
// byte-identical, with no network, no clock and no randomness.
//
// The file is a PNG or a JPEG, told apart by its first bytes; the name
// stays `entry.png` either way, so a JPEG picture is still copied as
// entry.png and the gate reads it by its bytes, not its name.
//
// Run locally the same way the grader does:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { chmodSync, copyFileSync, openSync, readSync, closeSync, fstatSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const REPO_DIR = dirname(fileURLToPath(import.meta.url));
const IMAGE_NAME = "entry.png";
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

const source = join(REPO_DIR, IMAGE_NAME);
const dest = join(OUT_DIR, IMAGE_NAME);

copyFileSync(source, dest);
// The grader collects the output as another user, so leave it world-readable.
chmodSync(dest, 0o644);

// Local report: the gate refuses a picture past its limits, so say so here
// instead of finding out on the server. A clean run prints nothing more.
const problems = gateProblems(dest);
for (const line of problems) console.error(line);

/**
 * Every gate limit the picture at `path` is past, as plain lines: its size
 * in bytes, or its pixel size read from the PNG IHDR chunk or the JPEG
 * frame header, or that it is neither a PNG nor a JPEG at all.
 */
function gateProblems(path: string): string[] {
  const fd = openSync(path, "r");
  let head: Buffer;
  let total: number;
  try {
    total = fstatSync(fd).size;
    head = Buffer.alloc(Math.min(total, 4 * 1024 * 1024));
    head = head.subarray(0, readSync(fd, head, 0, head.length, 0));
  } finally {
    closeSync(fd);
  }
  const found: string[] = [];
  if (total > MAX_BYTES) {
    found.push(`picture cap: ${IMAGE_NAME} is ${total.toLocaleString("en-US")} bytes (max ${MAX_BYTES.toLocaleString("en-US")})`);
  }
  const size = readPictureSize(head);
  if (size === null) {
    found.push(`picture: ${IMAGE_NAME} is neither a PNG nor a JPEG whose size can be read`);
  } else if (size.width > MAX_SIDE || size.height > MAX_SIDE) {
    found.push(`picture cap: ${IMAGE_NAME} is ${size.width}x${size.height} pixels (max ${MAX_SIDE}x${MAX_SIDE})`);
  } else if (size.width < 1 || size.height < 1) {
    found.push(`picture cap: ${IMAGE_NAME} is ${size.width}x${size.height} pixels (min 1x1)`);
  }
  if (found.length === 0) return [];
  const facts = size === null
    ? `${total.toLocaleString("en-US")} bytes`
    : `${total.toLocaleString("en-US")} bytes, ${size.width}x${size.height} pixels`;
  return [`main.ts: copied ${IMAGE_NAME} (${facts}), but the gate refuses it:`, ...found.map((l) => `  ${l}`)];
}

/**
 * Width and height from a buffer holding the start of a PNG or a JPEG file,
 * or null when the bytes are neither format.
 */
function readPictureSize(b: Uint8Array): { width: number; height: number } | null {
  const u16 = (at: number): number => (b[at]! << 8) | b[at + 1]!;
  const u32 = (at: number): number => ((b[at]! << 24) | (b[at + 1]! << 16) | (b[at + 2]! << 8) | b[at + 3]!) >>> 0;
  const pngMagic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  const isPng = b.length >= 24
    && pngMagic.every((v, i) => b[i] === v)
    && String.fromCharCode(...b.subarray(12, 16)) === "IHDR";
  if (isPng) return { width: u32(16), height: u32(20) };
  // JPEG: walk the segments to the first frame header (SOF0-SOF15, skipping
  // the markers that carry no frame: DHT, JPG, DAC and the standalone ones).
  if (b.length < 3 || b[0] !== 0xff || b[1] !== 0xd8 || b[2] !== 0xff) return null;
  let at = 2;
  while (at + 9 <= b.length && b[at] === 0xff) {
    const marker = b[at + 1]!;
    if (marker === 0xff) at += 1;
    else if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) at += 2;
    else if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      return { width: u16(at + 7), height: u16(at + 5) };
    } else if (marker === 0xd9 || marker === 0xda) return null;
    else at += 2 + u16(at + 2);
  }
  return null;
}
