// Entry point for the news-image-20261125 entry (Node 22, stdlib only).
//
// It runs compose.py, the program that draws the one-page newspaper image
// from the photos in assets/, and leaves the result at entry.png in the
// output directory. Outside the grader, MAKEFUN_OUTPUT_DIR stands in for
// /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// The compose step is deterministic: two runs write byte-identical files.

import { execFileSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

execFileSync('python3', [join(here, 'compose.py'), outDir], { stdio: 'inherit' });

const written = join(outDir, 'entry.png');
if (!existsSync(written)) {
  throw new Error(`compose.py did not write ${written}`);
}
console.log(`entry ready: ${written}`);
