"""Writes readings.json, what each reader made of each box, and croissant.json, which describes it. Needs data/ from the steps in the README."""
import hashlib
import json
from pathlib import Path

from mlcroissant._src.core.rdf import make_context

REPOSITORY = 'https://github.com/fardanahmed/handwritten-numbers'
FIELDS = {
    'box': ('sc:Text', 'The form and the number of the box on it.'),
    'form': ('sc:Text', 'The form, as NIST names it. One person filled in each form.'),
    'reader': ('sc:Text', 'The program and its setting. "digits" means it could answer with digits only.'),
    'read': ('sc:Text', 'The digits it read. Text, because many start with a zero. Empty when it read none.'),
    'right': ('sc:Boolean', 'Whether that is the number the person was asked to write.'),
    'sure': ('sc:Float', 'How sure the program said it was, from 0 to 1.'),
}


def rows():
    from score import readings, right  # needs data/
    for reader, read in readings.items():
        for box in sorted(right):
            digits, sure = read[box]
            yield {'box': box, 'form': box.rsplit('-', 1)[0], 'reader': reader, 'read': digits, 'right': digits == right[box], 'sure': round(sure, 4)}


def description():
    return {
        '@context': make_context(),
        '@type': 'sc:Dataset',
        # Two plain strings. As links, which RDF tools would need, mlcroissant 1.1.1 refuses the file (mlcommons/croissant issue 1047).
        'conformsTo': ['http://mlcommons.org/croissant/1.1', 'https://bioschemas.org/profiles/Dataset/1.0-RELEASE'],
        'name': 'handwritten-numbers',
        'description': 'What three free programs, each with two settings, read in 1,680 handwritten numbers on 60 forms, whether it was right, and how sure they said they were. The forms and the files with the answers stay at NIST.',
        'identifier': REPOSITORY,
        'url': REPOSITORY,
        'license': 'https://opensource.org/license/mit',
        'version': '1.0.0',
        'datePublished': '2026-12-26',
        # The address of a term, because mlcroissant 1.1.1 refuses a DefinedTerm.
        'keywords': ['https://www.wikidata.org/wiki/Q167555', 'optical character recognition', 'handwriting', 'forms', 'confidence'],
        'creator': {'@type': 'sc:Person', 'name': 'Fardan Ahmed Khan', 'url': 'https://fardanahmed.github.io/'},
        'isBasedOn': {'@type': 'sc:Dataset', 'name': 'NIST Special Database 19', 'url': 'https://doi.org/10.18434/T4H01C'},
        'citeAs': f'Fardan Ahmed Khan: Handwritten numbers, read by three free programs. 2026. {REPOSITORY}',
        'distribution': [{
            '@type': 'cr:FileObject', '@id': 'readings.json', 'name': 'readings.json', 'encodingFormat': 'application/json',
            'contentUrl': 'https://raw.githubusercontent.com/fardanahmed/handwritten-numbers/main/readings.json',
            'sha256': hashlib.sha256(Path('readings.json').read_bytes()).hexdigest(),
        }],
        'recordSet': [{
            '@type': 'cr:RecordSet', '@id': 'readings', 'name': 'readings', 'description': 'One row for each box and reader.', 'field': [{
                # JSON, not CSV: from a CSV mlcroissant 1.1.1 reads 0123 as 123, although the field says Text (issue 1068).
                '@type': 'cr:Field', '@id': f'readings/{name}', 'name': name, 'description': text, 'dataType': kind,
                'source': {'fileObject': {'@id': 'readings.json'}, 'extract': {'jsonPath': f'$[*].{name}'}},
            } for name, (kind, text) in FIELDS.items()],
        }],
    }


if __name__ == '__main__':
    Path('readings.json').write_bytes(('[\n' + ',\n'.join(map(json.dumps, rows())) + '\n]\n').encode())
    Path('croissant.json').write_bytes((json.dumps(description(), indent=2) + '\n').encode())
