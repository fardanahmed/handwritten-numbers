import { load } from './reader.mjs';

// Below this a person should look. In my test that was one number in ten, and 23 of 1,680 were still wrong.
const SURE = 0.98;
const paper = document.querySelector('#paper');
const said = document.querySelector('#read');
const ink = paper.getContext('2d');
let strokes = [];
let current;
let waiting;
let reader;
let turn = 0;

function draw() {
  const { width, height } = paper.getBoundingClientRect();
  const sharp = devicePixelRatio || 1;
  paper.width = width * sharp;
  paper.height = height * sharp;
  ink.scale(sharp, sharp);
  ink.lineWidth = Math.max(4, height / 40);
  ink.lineCap = ink.lineJoin = 'round';
  ink.strokeStyle = getComputedStyle(paper).color;
  for (const stroke of strokes) {
    ink.beginPath();
    for (const [x, y] of [stroke[0], ...stroke]) ink.lineTo(x, y);
    ink.stroke();
  }
}

const start = () => load((percent) => (said.textContent = `Getting the reader, ${percent} %`));

async function read() {
  if (!strokes.length) return;
  const mine = ++turn;
  try {
    const { text, sure } = await (await (reader ??= start()))(strokes);
    if (mine !== turn) return;
    if (!text) said.textContent = 'It sees no digit.';
    else {
      const big = document.createElement('strong');
      big.textContent = text;
      const percent = Math.floor(sure * 100);
      said.replaceChildren(big, ` ${percent} % sure. `, sure >= SURE ? 'It would go through without a check.' : 'A person should look at this one.');
    }
  } catch {
    reader = undefined;
    if (mine === turn) said.textContent = 'The reader did not load. Write again to try once more.';
  }
}

const at = (event) => {
  const box = paper.getBoundingClientRect();
  return [event.clientX - box.left, event.clientY - box.top];
};

paper.addEventListener('pointerdown', (event) => {
  if (!event.isPrimary || event.button) return;
  paper.setPointerCapture(event.pointerId);
  clearTimeout(waiting);
  current = [at(event)];
  strokes.push(current);
  reader ??= start();
  // read() says what went wrong. Without this the browser reports it a second time.
  reader.catch(() => {});
  draw();
});
paper.addEventListener('pointermove', (event) => {
  if (!current || !event.isPrimary) return;
  // A fast hand makes more points than the screen draws pictures.
  for (const one of event.getCoalescedEvents?.() ?? []) current.push(at(one));
  current.push(at(event));
  draw();
});
for (const end of ['pointerup', 'pointercancel']) {
  paper.addEventListener(end, () => {
    if (!current) return;
    current = undefined;
    // Long enough to begin the next digit.
    waiting = setTimeout(read, 500);
  });
}

function clear() {
  clearTimeout(waiting);
  turn++;
  strokes = [];
  current = undefined;
  draw();
}
document.querySelector('#clear').addEventListener('click', () => {
  clear();
  said.textContent = '';
});
document.querySelector('#example').addEventListener('click', async () => {
  clear();
  const examples = await (await fetch('examples.json')).json();
  const { width, height } = paper.getBoundingClientRect();
  const one = examples[Math.floor(Math.random() * examples.length)];
  const wide = Math.max(...one.flat().map((p) => p[0]));
  const high = Math.max(...one.flat().map((p) => p[1]));
  const scale = Math.min((width * 0.8) / wide, (height * 0.6) / high);
  strokes = one.map((s) => s.map(([x, y]) => [x * scale + (width - wide * scale) / 2, y * scale + (height - high * scale) / 2]));
  draw();
  read();
});
new ResizeObserver(draw).observe(paper);
