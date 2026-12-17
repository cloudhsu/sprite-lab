"""Bridge original AutoencoderTiny tensor names to the pinned Comfy TAESD loader."""
from pathlib import Path
import hashlib
import json
import sys

HERE=Path(__file__).resolve().parent
LAB=HERE.parents[2]
COMFY=LAB/'runtime/ComfyUI'
sys.path.insert(0,str(COMFY))
sys.argv=[sys.argv[0],'--cpu']
import comfy.options
comfy.options.enable_args_parsing()
import torch
from safetensors.torch import load_file,save_file
from comfy.taesd.taesd import TAESD

source=COMFY/'models/vae/SDXS-TAESD-diffusers-original.safetensors'
target=COMFY/'models/vae/SDXS-TAESD-Comfy-bridge.safetensors'
if target.exists():raise ValueError('Fresh bridge destination required')
original=load_file(str(source),device='cpu')
mapped={};mapping=[]
for name,tensor in original.items():
    if name.startswith('encoder.layers.'):
        key='taesd_encoder.'+name.removeprefix('encoder.layers.')
    elif name.startswith('decoder.layers.'):
        layer,tail=name.removeprefix('decoder.layers.').split('.',1)
        key='taesd_decoder.'+str(int(layer)+1)+'.'+tail
    else:raise ValueError('Unexpected source tensor '+name)
    if key in mapped:raise ValueError('Duplicate mapped tensor')
    mapped[key]=tensor
    mapping.append({'source':name,'target':key,'shape':list(tensor.shape),'dtype':str(tensor.dtype),
                    'tensor_sha256':hashlib.sha256(tensor.contiguous().numpy().tobytes()).hexdigest()})
mapped['vae_scale']=torch.tensor(0.18215)
mapped['vae_shift']=torch.tensor(0.0)
expected=TAESD(latent_channels=4).state_dict()
if set(mapped)!=set(expected):raise ValueError('Incomplete/extra bridge tensor keys')
if any(mapped[k].shape!=expected[k].shape for k in mapped):raise ValueError('Bridge tensor shape mismatch')
save_file(mapped,str(target),metadata={'source_repo':'IDKiro/sdxs-512-dreamshaper','revision':'76f720262bb051da75666b22c902a78c8e16c763','bridge':'Prefix mapping; decoder indexes +1 for Clamp; core TAESD scale/shift.'})
readback=load_file(str(target),device='cpu')
if any(readback[x['target']].dtype!=original[x['source']].dtype or not torch.equal(readback[x['target']],original[x['source']]) for x in mapping):
    raise ValueError('Bridge readback tensor mismatch')
data={'id':'R003-TAESD-BRIDGE','source':str(source.relative_to(LAB)),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
      'target':str(target.relative_to(LAB)),'target_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
      'original_tensors':len(original),'total_bridge_tensors':len(mapped),'mapping':mapping,
      'added_scalars':{'vae_scale':0.18215,'vae_shift':0.0},'full_key_and_shape_match':True,'original_tensor_dtype_and_values_preserved':True,
      'scope':'Loader/name/latent-coordinate bridge, no learned weights changed. No claim of cross-backend pixel equivalence.',
      'basis':'Pinned core nodes.py load_taesd, comfy/taesd/taesd.py Clamp index, official AutoencoderTiny config.',
      'model_inference_calls':0}
with (HERE/'taesd-bridge.json').open('x',encoding='utf-8',newline='\n') as stream:json.dump(data,stream,ensure_ascii=False,indent=2);stream.write('\n')
print(json.dumps({k:data[k] for k in ('original_tensors','total_bridge_tensors','full_key_and_shape_match','original_tensor_dtype_and_values_preserved')}))
