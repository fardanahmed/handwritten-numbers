"""Cuts the 28 number boxes out of every form: data/tight close to the writing, data/loose as large as the box."""
from pathlib import Path

import cv2
import numpy as np

BOXES = 28
FRAME = 7  # pixels, the printed line


def frames(form):
    # The white inside of a printed frame is a hole in the black.
    outlines, tree = cv2.findContours(255 - form, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    found = [cv2.boundingRect(o) for o, link in zip(outlines, tree[0]) if link[3] >= 0]
    return np.array([(x + w / 2, y + h / 2, w, h) for x, y, w, h in found if 70 <= h <= 125 and 100 <= w <= 640 and 660 <= y <= 1720])


def in_reading_order(boxes):
    lines = []
    for box in sorted(boxes.tolist(), key=lambda b: b[1]):
        if lines and box[1] - lines[-1][-1][1] < 45:
            lines[-1].append(box)
        else:
            lines.append([box])
    return [box for line in lines for box in sorted(line)], [len(line) for line in lines]


def place(boxes, usual):
    """The place of all 28 boxes on this sheet, also of those whose frame is broken by the writing."""
    here = usual[:, :2]
    for reach in (90, 25, 25, 25):
        distance = np.linalg.norm(here[:, None] - boxes[None, :, :2], axis=2) + 0.6 * abs(usual[:, None, 2] - boxes[None, :, 2])
        nearest, found = distance.argmin(1), distance.min(1) < reach
        turn, _ = cv2.estimateAffine2D(usual[found, :2], boxes[nearest[found], :2])
        here = np.c_[usual[:, :2], np.ones(BOXES)] @ turn.T
    assert found.sum() >= 20, 'too few boxes found'
    return [boxes[n] if ok else (*h, *u[2:]) for n, ok, h, u in zip(nearest, found, here, usual)]


def tight(picture, margin=12):
    rows, columns = np.where(picture < 128)
    if not len(rows):
        return picture
    return picture[max(0, rows.min() - margin):rows.max() + margin + 1, max(0, columns.min() - margin):columns.max() + margin + 1]


if __name__ == '__main__':
    forms = {file.stem: cv2.imread(str(file), 0) for file in sorted(Path('data/forms').glob('*.png'))}
    boxes = {name: frames(form) for name, form in forms.items()}
    whole = [in_reading_order(b) for b in boxes.values() if len(b) == BOXES]
    usual = np.median([order for order, lines in whole if lines == [3, 5, 5, 5, 5, 5]], axis=0)
    for folder in ('data/tight', 'data/loose'):
        Path(folder).mkdir(exist_ok=True)
    for name, form in forms.items():
        # The first number box of the form is field 3.
        for field, (x, y, w, h) in enumerate(place(boxes[name], usual), 3):
            cut = form[int(y - h / 2) + FRAME:int(y + h / 2) - FRAME, int(x - w / 2) + FRAME:int(x + w / 2) - FRAME]
            loose = cv2.copyMakeBorder(cut, 24, 24, 24, 24, cv2.BORDER_CONSTANT, value=255)
            cv2.imwrite(f'data/loose/{name}-{field:02}.png', loose)
            cv2.imwrite(f'data/tight/{name}-{field:02}.png', tight(loose))
    print(len(forms) * BOXES, 'fields,', len(whole), 'forms with every frame whole')
