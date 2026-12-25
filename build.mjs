// Puts the page and the runtime it needs into site/.
import { cpSync, mkdirSync, rmSync } from 'node:fs';

rmSync('site', { recursive: true, force: true });
cpSync('page', 'site', { recursive: true });
mkdirSync('site/ort');
for (const file of ['ort.wasm.min.mjs', 'ort-wasm-simd-threaded.mjs', 'ort-wasm-simd-threaded.wasm']) cpSync(`node_modules/onnxruntime-web/dist/${file}`, `site/ort/${file}`);
