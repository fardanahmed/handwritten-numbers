import { sheet, numbers } from './pen.mjs';

// The two files unpacked, in bytes. The browser doesn't say how large they are on the way.
const SIZE = 14_848_852 + 6_065_672;

// The way from the scores of the model to a number, the same rules as answer() in read.py.
// scores: for each step from left to right eleven values, "nothing here" and the digits 0 to 9.
export function answer(scores, signs = 11) {
  let text = '';
  let sure = 0;
  let before = 0;
  for (let at = 0; at < scores.length; at += signs) {
    const step = scores.subarray(at, at + signs);
    const best = step.indexOf(Math.max(...step));
    // The same digit twice in a row is one digit, a "nothing here" between them makes it two.
    if (best && best !== before) {
      text += best - 1;
      sure += step[best];
    }
    before = best;
  }
  return { text, sure: text ? sure / text.length : 0 };
}

// Gives a function that reads strokes. about hears how much has arrived, in percent.
export async function load(about = () => {}) {
  const files = ['ort/ort-wasm-simd-threaded.wasm', 'digits.onnx'];
  const answers = await Promise.all(files.map((file) => fetch(new URL(file, import.meta.url))));
  if (answers.some((a) => !a.ok)) throw new Error('not loaded');
  let here = 0;
  const [wasm, model] = await Promise.all(
    answers.map(async (a) => {
      const parts = [];
      for await (const part of chunks(a.body)) {
        parts.push(part);
        here += part.length;
        about(Math.min(99, Math.round((here / SIZE) * 100)));
      }
      return new Uint8Array(await new Blob(parts).arrayBuffer());
    }),
  );
  const ort = await import('./ort/ort.wasm.min.mjs');
  // One thread: more would need headers that GitHub Pages can't send.
  ort.env.wasm.numThreads = 1;
  ort.env.wasm.wasmPaths = new URL('ort/', import.meta.url).href;
  ort.env.wasm.wasmBinary = wasm;
  const session = await ort.InferenceSession.create(model);
  return async (strokes) => {
    const { all, wide } = numbers(sheet(strokes));
    const { fetch_name_0: scores } = await session.run({ x: new ort.Tensor('float32', all, [1, 3, 48, wide]) });
    return answer(scores.data);
  };
}

// Safari has no "for await" over a stream.
async function* chunks(stream) {
  const from = stream.getReader();
  for (let part; !(part = await from.read()).done; ) yield part.value;
}
