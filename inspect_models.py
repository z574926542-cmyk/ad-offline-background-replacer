import onnxruntime as ort
from pathlib import Path

for model_path in [Path('models/modnet.onnx'), Path('models/u2net.onnx')]:
    print('=' * 80)
    print(model_path)
    sess = ort.InferenceSession(str(model_path), providers=['CPUExecutionProvider'])
    print('inputs:')
    for inp in sess.get_inputs():
        print(inp.name, inp.shape, inp.type)
    print('outputs:')
    for out in sess.get_outputs():
        print(out.name, out.shape, out.type)
