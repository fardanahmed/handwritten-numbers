"""Compares every reading with what the form asked for, and counts what a person still has to look at. Writes results.json."""
import json
import re
from pathlib import Path

readings = {file.stem.removeprefix('read-'): json.loads(file.read_text('utf-8')) for file in sorted(Path('data').glob('read-*.json'))}
# "949 548" is the right number with a space in it, so whatever is not a digit goes, for every reader alike.
readings = {reader: {name: [re.sub('[^0-9]', '', text), sure] for name, (text, sure) in read.items()} for reader, read in readings.items()}
lists = {}
for file in sorted(Path('data/answers').glob('ref_*.txt')):
    lines = [line.split() for line in file.read_text().splitlines()]
    lists[file.stem[-2:]] = {line[0]: line[1] for line in lines if len(line) == 2}


def asked(form, field, number):
    return lists[number][f'fld_{int(field)}']


fields = [name.rsplit('-', 1) for name in sorted(next(iter(readings.values())))]
right = {}
for form in dict.fromkeys(form for form, _ in fields):
    mine = [field for f, field in fields if f == form]
    # The last two digits of the name say which list the person copied. One of the 60 names is wrong, so the readers decide.
    fit = {number: sum(read[f'{form}-{field}'][0] == asked(form, field, number) for read in readings.values() for field in mine) for number in lists}
    number = max(fit, key=fit.get)
    if number != form[-2:]:
        print(f'{form} fits list {number} ({fit[number]} fields), not {form[-2:]} ({fit[form[-2:]]})')
    right |= {f'{form}-{field}': asked(form, field, number) for field in mine}

report = {'fields': len(right), 'forms': len({name[:-3] for name in right}), 'right': {}, 'wrong': {}, 'person': {}}
for reader, read in readings.items():
    wrong = {name: round(read[name][1], 4) for name in right if read[name][0] != right[name]}
    report['right'][reader] = len(right) - len(wrong)
    report['wrong'][reader] = wrong
    print(f'{len(right) - len(wrong):5} of {len(right)} right, {1 - len(wrong) / len(right):.0%}: {reader}')

best = max(readings, key=lambda reader: report['right'][reader])
for limit in (0, 0.9, 0.95, 0.98, 0.99):
    for length in (False, True):
        taken = [n for n in right if readings[best][n][0] and readings[best][n][1] >= limit]
        if length:
            taken = [n for n in taken if len(readings[best][n][0]) == len(right[n])]
        row = {'look at': len(right) - len(taken), 'wrong left': sum(readings[best][n][0] != right[n] for n in taken)}
        report['person'][f'{limit}{" and the right length" if length else ""}'] = row
        print(best, limit, 'length too' if length else '', row)
report['best'] = best
Path('results.json').write_text(json.dumps(report, indent=1) + '\n', 'utf-8')
