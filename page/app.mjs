import { load } from './reader.mjs';

// Below this a person should look. The README says what that catches and what it misses.
const SURE = 0.98;
const find = (name) => document.querySelector(name);
const paper = find('#paper');
const said = find('#read');
const ink = paper.getContext('2d');
let strokes = [];
let current;
let waiting;
let reader;
let examples;
let shown = 0;
// What the writer of the example meant. Of your own number nobody knows it.
let meant;
const EMPTY = [...said.children].map((line) => ['', line.textContent]);
// Goes up with every new stroke and with "Clear", so that a late answer to an old number is dropped.
let turn = 0;

function draw() {
  const { width, height } = paper.getBoundingClientRect();
  const sharp = devicePixelRatio || 1;
  paper.width = width * sharp;
  paper.height = height * sharp;
  ink.scale(sharp, sharp);
  ink.lineWidth = Math.max(6, height / 55);
  ink.lineCap = ink.lineJoin = 'round';
  ink.strokeStyle = getComputedStyle(paper).color;
  for (const stroke of strokes) {
    ink.beginPath();
    for (const [x, y] of [stroke[0], ...stroke]) ink.lineTo(x, y);
    ink.stroke();
  }
}

function say(...lines) {
  said.replaceChildren(
    ...lines.map(([name, text]) => {
      const line = document.createElement('p');
      line.className = name;
      line.textContent = text;
      return line;
    }),
  );
}

function start() {
  reader ??= load((percent) => say(['', `Getting the reader, ${percent} %`]));
  // read() tells the visitor. Without this the browser reports the same thing a second time.
  reader.catch(() => {});
}

async function read() {
  const mine = turn;
  try {
    const { text, sure } = await (await reader)(strokes);
    if (mine !== turn) return;
    if (!text) return say(['', 'It sees no digit there.']);
    said.style.setProperty('--digits', Math.max(4, text.length));
    // Never 100 %: it isn't.
    const percent = Math.min(99, Math.floor(sure * 100));
    const lines = [['', 'It read'], ['number', text]];
    if (sure < SURE) lines.push(['sure', `Only ${percent} % sure.`], ['then', 'Under 98 %, so a person should look at this one.']);
    else lines.push(['sure', `${percent} % sure.`], ['then', meant ? 'Nobody would check this one.' : 'Nobody would check this one. Is it right?']);
    if (meant) lines.push(['meant', `${text === meant ? 'Right' : 'Wrong'}: the writer meant ${meant}.`]);
    say(...lines);
  } catch {
    reader = undefined;
    if (mine === turn) say(['', 'The reader did not load. Write once more to try again.']);
  }
}

function begin() {
  clearTimeout(waiting);
  turn++;
  find('.empty').hidden = true;
  find('.supplied').hidden = !meant;
  find('#clear').hidden = false;
  find('#clear').textContent = meant ? 'Clear and write your own' : 'Clear';
  start();
}

function clear() {
  clearTimeout(waiting);
  turn++;
  strokes = [];
  current = undefined;
  meant = undefined;
  find('.empty').hidden = false;
  find('.supplied').hidden = true;
  find('#clear').hidden = true;
  say(...EMPTY);
  draw();
}

const at = (event) => {
  const box = paper.getBoundingClientRect();
  return [event.clientX - box.left, event.clientY - box.top];
};

paper.addEventListener('pointerdown', (event) => {
  if (!event.isPrimary || event.button) return;
  paper.setPointerCapture(event.pointerId);
  // Your own number begins on an empty line, not on top of the example.
  if (meant) clear();
  begin();
  current = [at(event)];
  strokes.push(current);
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
  paper.addEventListener(end, (event) => {
    if (!current || !event.isPrimary) return;
    current = undefined;
    // Long enough to begin the next digit.
    waiting = setTimeout(read, 600);
  });
}

find('#clear').addEventListener('click', () => {
  clear();
  find('#example').focus({ preventScroll: true });
});

// A number that somebody wrote on a tablet, drawn the way it was written.
find('#example').addEventListener('click', async () => {
  const before = turn;
  examples ??= await (await fetch('examples.json')).json();
  if (before !== turn) return;
  // The first one is the one it reads wrong.
  const { right, strokes: one } = examples[shown++ % examples.length];
  meant = right;
  begin();
  const mine = turn;
  const { width, height } = paper.getBoundingClientRect();
  const [wide, high] = [0, 1].map((i) => Math.max(...one.flat().map((point) => point[i])));
  const scale = Math.min((width * 0.7) / wide, (height * 0.4) / high);
  // It stands on the line, which is at 68 % of the height.
  const place = ([x, y]) => [x * scale + (width - wide * scale) / 2, (y - high) * scale + height * 0.66];
  const all = one.flat().length;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const began = performance.now();
  const step = (now) => {
    if (mine !== turn) return;
    let left = still ? all : Math.min(all, Math.ceil(((now - began) / 1400) * all));
    const done = left === all;
    strokes = one.map((stroke) => stroke.slice(0, Math.max(0, (left -= stroke.length) + stroke.length)).map(place)).filter((stroke) => stroke.length);
    draw();
    if (done) read();
    else requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
});

new ResizeObserver(draw).observe(paper);
