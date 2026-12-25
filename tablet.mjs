// Reads the numbers of data/tablet.json in Chromium with the code of the page, and counts: node tablet.mjs
import { writeFileSync } from 'node:fs';
import { chromium } from 'playwright';
import { serve } from './serve.mjs';

const SURE = 0.98;
const TABS = 3;
const { address, stop } = await serve();
const browser = await chromium.launch({ executablePath: process.env.CHROME });
const parts = await Promise.all(
  Array.from({ length: TABS }, async (_, tab) => {
    const page = await browser.newPage();
    await page.goto(address);
    return page.evaluate(
      async ([tab, TABS]) => {
        const { load } = await import('./reader.mjs');
        const read = await load();
        const { tes } = await (await fetch('tablet.json')).json();
        const rows = [];
        for (const [who, right, strokes] of tes.filter((_, i) => i % TABS === tab)) {
          const { text, sure } = await read(strokes);
          rows.push({ who, right, text, sure });
        }
        return rows;
      },
      [tab, TABS],
    );
  }),
);
await browser.close();
stop();
const rows = parts.flat();
const wrong = rows.filter((r) => r.text !== r.right);
const report = {
  numbers: rows.length,
  people: new Set(rows.map((r) => r.who)).size,
  right: rows.length - wrong.length,
  'less than 98 % sure': rows.filter((r) => r.sure < SURE).length,
  'wrong and 98 % sure or more': wrong.filter((r) => r.sure >= SURE).length,
  wrong: wrong.map(({ who, right, text, sure }) => `person ${who}: ${right} read as ${text}, ${(sure * 100).toFixed(1)} %`),
};
writeFileSync('tablet-results.json', JSON.stringify(report, null, 1) + '\n');
console.log({ ...report, wrong: wrong.length });
