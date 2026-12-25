// Uses the built page like a visitor, in three browsers and two sizes: node check.mjs [address]
import assert from 'node:assert/strict';
import * as playwright from 'playwright';
import { serve } from './serve.mjs';

// 47, as somebody could write it with a mouse.
const FOUR_SEVEN = [
  [[60, 40], [50, 70], [40, 95], [70, 95], [105, 95]],
  [[88, 45], [85, 90], [80, 145]],
  [[150, 45], [185, 44], [215, 43], [200, 80], [185, 110], [175, 145]],
];
const { address, stop } = process.argv[2] ? { address: process.argv[2], stop() {} } : await serve();
const engines = process.env.CHROME ? ['chromium'] : ['chromium', 'firefox', 'webkit'];
for (const engine of engines) {
  const browser = await playwright[engine].launch({ executablePath: process.env.CHROME });
  for (const viewport of [{ width: 1440, height: 900 }, { width: 390, height: 844 }]) {
    const page = await browser.newPage({ viewport });
    const wrong = [];
    const asked = [];
    page.on('pageerror', (error) => wrong.push(String(error)));
    page.on('request', (request) => asked.push(request));
    const read = async () => {
      await page.waitForFunction(() => /% sure/.test(document.querySelector('#read').textContent), null, { timeout: 60_000 });
      return page.locator('.number').textContent();
    };
    await page.goto(address);
    assert(!asked.some((r) => /wasm|onnx/.test(r.url())), 'the reader must not load before somebody writes');

    const box = await page.locator('#paper').boundingBox();
    const write = async () => {
      for (const [first, ...rest] of FOUR_SEVEN) {
        await page.mouse.move(box.x + first[0], box.y + first[1]);
        await page.mouse.down();
        for (const [x, y] of rest) await page.mouse.move(box.x + x, box.y + y, { steps: 5 });
        await page.mouse.up();
      }
    };
    await write();
    assert.equal(await read(), '47');

    await page.click('#clear');
    assert.match(await page.locator('#read').textContent(), /^The answer appears here/);
    await page.click('#example');
    assert.equal(await read(), '1974');
    assert.match(await page.locator('#read').textContent(), /Wrong: the writer meant 1874/);

    // Writing over the example starts a number of your own.
    await write();
    await page.waitForFunction(() => document.querySelector('.number')?.textContent === '47');
    assert.doesNotMatch(await page.locator('#read').textContent(), /the writer meant/);
    assert.equal(await page.locator('.supplied').isVisible(), false);

    assert(asked.every((r) => r.method() === 'GET' && r.url().startsWith(new URL(address).origin)), 'something left the page');
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false, 'wider than the screen');
    assert.deepEqual(wrong, []);
    console.log('ok', engine, viewport.width);
    await page.close();
  }
  await browser.close();
}
stop();
