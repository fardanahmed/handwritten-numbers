"""Reads every field with a recogniser of PP-OCR, once with all signs allowed and once with digits only:
python read.py PP-OCRv6_rec_small tight"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

DIGITS = '0123456789'


def picture(file):
    image = cv2.imread(str(file))
    height, width = image.shape[:2]
    image = cv2.resize(image, (max(16, round(48 * width / height)), 48))
    # The models learned on pictures at least 320 wide, filled up with grey.
    sheet = np.zeros((48, max(320, image.shape[1]), 3), 'float32')
    sheet[:, :image.shape[1]] = image.astype('float32') / 127.5 - 1
    return sheet.transpose(2, 0, 1)[None]


def answer(scores, signs, allowed=None):
    """The text and how sure the model is of it. scores has one row for each step from left to right, one column for each sign."""
    if allowed:
        keep = [0] + [signs.index(sign) for sign in allowed]
        scores = scores[:, keep] / scores[:, keep].sum(axis=1, keepdims=True)
        signs = [signs[i] for i in keep]
    best, sure = scores.argmax(axis=1), scores.max(axis=1)
    # Sign 0 means "nothing here", and the same sign twice in a row is one sign.
    steps = [i for i, sign in enumerate(best) if sign and (i == 0 or sign != best[i - 1])]
    return ''.join(signs[best[i]] for i in steps), float(np.mean(sure[steps])) if steps else 0.0


if __name__ == '__main__':
    import onnxruntime
    import rapidocr

    name, cut = sys.argv[1:3]
    model = Path(rapidocr.__file__).parent / 'models' / f'{name}.onnx'
    session = onnxruntime.InferenceSession(str(model), providers=['CPUExecutionProvider'])
    signs = ['', *session.get_modelmeta().custom_metadata_map['character'].splitlines(), ' ']
    every, digits = {}, {}
    for file in sorted(Path('data', cut).glob('*.png')):
        scores = session.run(None, {session.get_inputs()[0].name: picture(file)})[0][0]
        every[file.stem], digits[file.stem] = answer(scores, signs), answer(scores, signs, DIGITS)
    for rule, read in (('every', every), ('digits', digits)):
        Path(f'data/read-{name}-{cut}-{rule}.json').write_text(json.dumps(read), 'utf-8')
    print(name, cut, len(every), 'fields')
