"""One description, two standards: croissant.json is read by Croissant's own library and checked against the rules of the Bioschemas Dataset profile."""
import json
import urllib.request
from collections import Counter
from pathlib import Path

import jsonschema
import mlcroissant

import describe

PROFILE = 'https://raw.githubusercontent.com/BioSchemas/specifications/a0f52dd2ba35629d897682f388289aab0f44723a/Dataset/jsonld/Dataset_v1.0-RELEASE.json'
text = json.loads(Path('croissant.json').read_text('utf-8'))
assert text == describe.description(), 'croissant.json is older than the readings, run describe.py'

# Croissant. The file next to this one is read, not the one on the web, so a pull request tests its own data.
text['distribution'][0]['contentUrl'] = 'readings.json'
Path('local.json').write_text(json.dumps(text), 'utf-8')
try:
    data = mlcroissant.Dataset(jsonld='local.json')
    assert not data.metadata.ctx.issues.errors and not data.metadata.ctx.issues.warnings, data.metadata.ctx.issues.report()
    loaded = [{name.split('/')[1]: value.decode() if isinstance(value, bytes) else value for name, value in row.items()} for row in data.records('readings')]
finally:
    Path('local.json').unlink()
assert loaded == json.loads(Path('readings.json').read_text('utf-8')), 'a value changed on the way, look for lost zeros'
# The scores in the README come out of the described data again.
assert Counter(row['reader'] for row in loaded if row['right']) == json.loads(Path('results.json').read_text('utf-8'))['right']

# Bioschemas
with urllib.request.urlopen(PROFILE, timeout=60) as page:
    [rules] = [part['$validation'] for part in json.load(page)['@graph'] if '$validation' in part]
jsonschema.validate(text, rules)
for missing in rules['required']:
    try:
        jsonschema.validate({name: value for name, value in text.items() if name != missing}, rules)
    except jsonschema.ValidationError:
        continue
    raise AssertionError(f'the profile lets a description without {missing} through, so this check checks nothing')
print('ok:', len(loaded), 'readings, both standards')
