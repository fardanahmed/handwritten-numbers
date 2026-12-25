"""Reads every field with TrOCR, a model made for handwriting."""
import json
from pathlib import Path

import torch
from PIL import Image
from transformers import TrOCRProcessor, VisionEncoderDecoderModel

NAME = 'microsoft/trocr-small-handwritten'
processor, model = TrOCRProcessor.from_pretrained(NAME), VisionEncoderDecoderModel.from_pretrained(NAME).eval()
files, read = sorted(Path('data/tight').glob('*.png')), {}
with torch.inference_mode():
    for i in range(0, len(files), 16):
        part = files[i:i + 16]
        pixels = processor(images=[Image.open(f).convert('RGB') for f in part], return_tensors='pt').pixel_values
        for file, text in zip(part, processor.batch_decode(model.generate(pixels, max_new_tokens=16), skip_special_tokens=True)):
            read[file.stem] = [text, 0]
Path('data/read-trocr-small-tight-every.json').write_text(json.dumps(read), 'utf-8')
print('trocr-small', len(read), 'fields')
