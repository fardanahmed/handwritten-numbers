// Reads every field with Tesseract as one line, once with all signs allowed and once with digits only.
import { readdirSync, writeFileSync } from 'node:fs';
import { createWorker } from 'tesseract.js';

for (const [rule, tessedit_char_whitelist] of [['every', ''], ['digits', '0123456789']]) {
  const files = readdirSync('data/tight').sort();
  const read = {};
  const work = async () => {
    const worker = await createWorker('eng');
    await worker.setParameters({ tessedit_pageseg_mode: '7', tessedit_char_whitelist });
    for (let file; (file = files.shift()); ) {
      const { data } = await worker.recognize(`data/tight/${file}`);
      read[file.slice(0, -4)] = [data.text.replace(/\s/g, ''), data.confidence / 100];
    }
    await worker.terminate();
  };
  await Promise.all([work(), work(), work()]);
  writeFileSync(`data/read-tesseract-tight-${rule}.json`, JSON.stringify(read));
  console.log('tesseract', rule, Object.keys(read).length, 'fields');
}
