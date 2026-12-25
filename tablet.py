"""Fetches digits that 44 people wrote with a pen on a tablet and puts them side by side as numbers of 3 to 5 digits:
data/tablet.json. The page was set up with the numbers of 30 people ("tra"), tablet.mjs counts on the other 14 ("tes").

Alpaydin and Alimoglu, Pen-Based Recognition of Handwritten Digits, UCI Machine Learning Repository, CC BY 4.0."""
import io
import json
import random
import re
import subprocess
import urllib.request
import zipfile
from pathlib import Path

ARCHIVE = 'https://archive.ics.uci.edu/static/public/81/pen+based+recognition+of+handwritten+digits.zip'
GAP = 60  # between two digits, a digit is about 300 high


def people(text):
    """For each person the digits, each with its strokes, each a list of points."""
    found = {}
    for part in text.split('.SEGMENT')[1:]:
        digit, who = re.search(r'\.COMMENT\s+(\d)\s+(\d+)', part).groups()
        strokes = [[[int(n) for n in line.split()] for line in stroke.split('.PEN_UP')[0].splitlines()] for stroke in part.split('.PEN_DOWN')[1:]]
        strokes = [[point for point in stroke if len(point) == 2] for stroke in strokes]
        found.setdefault(who, []).append((digit, [stroke for stroke in strokes if stroke]))
    return found


def number(digits):
    strokes, right = [], 0
    for _, digit in digits:
        xs = [x for stroke in digit for x, _ in stroke]
        # The tablet counts from the bottom, a screen from the top.
        strokes += [[[x - min(xs) + right, 500 - y] for x, y in stroke] for stroke in digit]
        right += max(xs) - min(xs) + GAP
    return ''.join(digit for digit, _ in digits), strokes


if __name__ == '__main__':
    archive = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(ARCHIVE, timeout=120).read()))
    random.seed(7)
    numbers = {}
    for name in ('tra', 'tes'):
        # Python can't open .Z, gzip can.
        text = subprocess.run(['gzip', '-dc'], input=archive.read(f'pendigits-orig.{name}.Z'), capture_output=True, check=True).stdout.decode('latin-1')
        numbers[name] = []
        for who, digits in people(text).items():
            random.shuffle(digits)
            at = 0
            while at + 5 <= len(digits):
                many = random.choice((3, 4, 5))
                numbers[name].append([who, *number(digits[at:at + many])])
                at += many
        print(name, len(numbers[name]), 'numbers of', len({who for who, *_ in numbers[name]}), 'people')
    Path('data').mkdir(exist_ok=True)
    Path('data/tablet.json').write_text(json.dumps(numbers))
