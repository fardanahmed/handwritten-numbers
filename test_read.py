"""python test_read.py"""
import numpy as np

from read import answer

SIGNS = ['', '0', '1', '2', 'O', 'Z', *'3456789']


def scores(*steps):
    rows = np.full((len(steps), len(SIGNS)), 0.001)
    for row, step in zip(rows, steps):
        for sign, value in step.items():
            row[SIGNS.index(sign)] = value
    return rows


# "O" and "Z" win by a little, the digits come second.
word = scores({'O': 0.6, '0': 0.39}, {'O': 0.6, '0': 0.39}, {'': 0.9}, {'Z': 0.7, '2': 0.29}, {'': 0.9}, {'2': 0.9})
assert answer(word, SIGNS)[0] == 'OZ2'
assert answer(word, SIGNS, '0123456789')[0] == '022'  # the same digit twice stays twice, with nothing in between it is one
assert answer(scores({'': 0.9}), SIGNS, '0123456789') == ('', 0.0)
assert 0.97 < answer(word, SIGNS, '0123456789')[1] <= 1
print('ok')
