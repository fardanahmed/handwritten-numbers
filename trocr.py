"""Reads every field with TrOCR, a model made for handwriting, once with all signs allowed and once with digits only."""
import json
from pathlib import Path

import torch
from PIL import Image
from transformers import TrOCRProcessor, VisionEncoderDecoderModel

NAME = 'microsoft/trocr-small-handwritten'
processor, model = TrOCRProcessor.from_pretrained(NAME), VisionEncoderDecoderModel.from_pretrained(NAME).eval()
files = sorted(Path('data/tight').glob('*.png'))
words = processor.tokenizer
# The pieces of text that hold digits only, and the sign for the end.
digits = [i for i in range(len(words)) if words.decode([i]).strip().isdecimal() and words.decode([i]).isascii()] + [words.eos_token_id]

for rule, allowed in (('every', None), ('digits', lambda batch, so_far: digits)):
    read = {}
    with torch.inference_mode():
        for i in range(0, len(files), 16):
            part = files[i:i + 16]
            pixels = processor(images=[Image.open(f).convert('RGB') for f in part], return_tensors='pt').pixel_values
            made = model.generate(pixels, max_new_tokens=16, prefix_allowed_tokens_fn=allowed)
            for file, text in zip(part, processor.batch_decode(made, skip_special_tokens=True)):
                read[file.stem] = [text, 0]
    Path(f'data/read-trocr-small-tight-{rule}.json').write_text(json.dumps(read), 'utf-8')
    print('trocr-small', rule, len(read), 'fields')
