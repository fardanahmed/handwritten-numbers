// What was written on the screen, drawn again the way the numbers on the paper forms looked:
// dark on white, 48 pixels high, the same thickness however large somebody writes.
export const HIGH = 48;

export function sheet(strokes, { ink = 32, pen = 2.4 } = {}) {
  const points = strokes.flat();
  const [xs, ys] = [points.map((p) => p[0]), points.map((p) => p[1])];
  const [left, right] = [Math.min(...xs), Math.max(...xs)];
  const [top, bottom] = [Math.min(...ys), Math.max(...ys)];
  // A flat line has no height. Without the second part it would be blown up without end.
  const scale = ink / Math.max(bottom - top, (right - left) / 12, 1);
  const edge = (HIGH - ink) / 2;
  const canvas = document.createElement('canvas');
  canvas.width = Math.ceil((right - left) * scale + 2 * edge);
  canvas.height = HIGH;
  const to = canvas.getContext('2d', { willReadFrequently: true });
  to.fillStyle = '#fff';
  to.fillRect(0, 0, canvas.width, HIGH);
  to.lineWidth = pen;
  to.lineCap = to.lineJoin = 'round';
  for (const stroke of strokes) {
    to.beginPath();
    for (const [x, y] of [stroke[0], ...stroke]) to.lineTo((x - left) * scale + edge, (y - (top + bottom) / 2) * scale + HIGH / 2);
    to.stroke();
  }
  return canvas;
}

// Three colours, one after the other, from -1 (black) to 1 (white). The rest up to 320 stays 0, as in read.py.
export function numbers(canvas) {
  const { data, width } = canvas.getContext('2d').getImageData(0, 0, canvas.width, HIGH);
  const wide = Math.max(320, width);
  const all = new Float32Array(3 * HIGH * wide);
  for (let colour = 0; colour < 3; colour++)
    for (let y = 0; y < HIGH; y++) for (let x = 0; x < width; x++) all[(colour * HIGH + y) * wide + x] = data[(y * width + x) * 4 + colour] / 127.5 - 1;
  return { all, wide };
}
