// The built page on a free port, for check.mjs and tablet.mjs, or `node serve.mjs` to look at it.
import { createReadStream, existsSync } from 'node:fs';
import { createServer } from 'node:http';
import { extname, join, normalize } from 'node:path';

const types = { '.css': 'text/css', '.html': 'text/html', '.json': 'application/json', '.mjs': 'text/javascript', '.wasm': 'application/wasm' };

export async function serve(port = 0) {
  const server = createServer((asked, answer) => {
    const path = normalize(decodeURIComponent(new URL(asked.url, 'http://x').pathname));
    // The numbers from the tablet are not part of the page.
    const file = path.endsWith('tablet.json') ? 'data/tablet.json' : join('site', path.endsWith('/') || path.endsWith('\\') ? 'index.html' : path);
    if (!existsSync(file)) return answer.writeHead(404).end();
    answer.writeHead(200, { 'content-type': types[extname(file)] ?? 'application/octet-stream' });
    createReadStream(file).pipe(answer);
  });
  await new Promise((ready) => server.listen(port, '127.0.0.1', ready));
  return { address: `http://127.0.0.1:${server.address().port}/`, stop: () => server.close() };
}

if (process.argv[1]?.endsWith('serve.mjs')) console.log((await serve(4400)).address);
