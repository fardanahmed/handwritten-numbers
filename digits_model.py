"""Makes page/digits.onnx, the model for the browser, 6 MB instead of 21:
python digits_model.py
It keeps the eleven signs a number needs ("nothing here" and the ten digits) of the 18,710 the model knows. The scores
stay the same: a softmax over a few signs is the softmax over all, shared out again among those few. The weights are
stored in 16 bits. All 1,680 fields were read the same as with the whole model and "digits only"."""
from pathlib import Path

import numpy as np
import onnx
import rapidocr
from onnx import helper, numpy_helper as nh, TensorProto

model = onnx.load(Path(rapidocr.__file__).parent / 'models/PP-OCRv6_rec_small.onnx')
signs = ['', *next(p.value for p in model.metadata_props if p.key == 'character').splitlines(), ' ']
keep = [0] + [signs.index(d) for d in '0123456789']
sizes = {i.name: i for i in model.graph.initializer}
for name in ('linear_8.w_0', 'linear_8.b_0'):
    whole = nh.to_array(sizes[name])
    assert whole.shape[-1] == len(signs), whole.shape
    sizes[name].CopyFrom(nh.from_array(whole[..., keep].copy(), name))
model.graph.output[0].type.tensor_type.shape.dim[2].dim_value = len(keep)
del model.metadata_props[:]
del model.graph.value_info[:]

# Kept in 16 bits and turned back into 32 when the model is loaded.
casts = []
for i in model.graph.initializer:
    a = nh.to_array(i)
    if a.dtype == np.float32 and a.size > 64:
        name = i.name
        i.CopyFrom(nh.from_array(a.astype(np.float16), name + '_16'))
        casts.append(helper.make_node('Cast', [name + '_16'], [name], to=TensorProto.FLOAT))
nodes = casts + list(model.graph.node)
del model.graph.node[:]
model.graph.node.extend(nodes)
onnx.checker.check_model(model)
onnx.save(model, 'page/digits.onnx')
