// The World in One Image — 27 November 2026 (Node 22, standard library only).
// Validates the entry.png beside this file — PNG magic bytes, dimensions at
// most 1024 by 1024, size at most 1 MiB — then copies it to /output/entry.png.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1048576;
const MAX_DIM = 1024;

function fail(message) {
  console.error(`invalid entry.png: ${message}`);
  process.exit(1);
}

const entryPath = new URL('./entry.png', import.meta.url);

let bytes;
try {
  bytes = readFileSync(entryPath);
} catch {
  fail('entry.png not found beside main.ts');
}

if (bytes.length > MAX_BYTES) {
  fail(`size ${bytes.length} bytes exceeds ${MAX_BYTES}`);
}

if (bytes.length < 33 || !bytes.subarray(0, 8).equals(PNG_MAGIC)) {
  fail('missing PNG magic bytes');
}

if (bytes.subarray(12, 16).toString('latin1') !== 'IHDR') {
  fail('first chunk is not IHDR');
}

const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width > MAX_DIM || height > MAX_DIM) {
  fail(`dimensions ${width}x${height} exceed ${MAX_DIM}x${MAX_DIM}`);
}

if (!bytes.subarray(bytes.length - 12).equals(Buffer.concat([Buffer.from([0, 0, 0, 0]), Buffer.from('IEND', 'latin1'), Buffer.from([0xae, 0x42, 0x60, 0x82])]))) {
  fail('missing IEND end marker');
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
copyFileSync(entryPath, join(outDir, 'entry.png'));
console.log(`entry.png OK: ${width}x${height}, ${bytes.length} bytes -> ${join(outDir, 'entry.png')}`);
