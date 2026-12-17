"""Freeze public source configs and two bounded local-model jobs. No execution."""
from pathlib import Path
import hashlib
import json
import urllib.request

HERE=Path(__file__).resolve().parent
LAB=HERE.parents[2]
ROOT=LAB.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as stream:json.dump(data,stream,ensure_ascii=False,indent=2);stream.write('\n')

revision='76f720262bb051da75666b22c902a78c8e16c763'
for name in ('model_index.json','scheduler/scheduler_config.json','unet/config.json','vae/config.json','text_encoder/config.json'):
    raw=urllib.request.urlopen('https://huggingface.co/IDKiro/sdxs-512-dreamshaper/resolve/'+revision+'/'+name,timeout=30).read()
    path=HERE/'sources'/name.replace('/','__')
    with path.open('xb') as stream:stream.write(raw)
prompt=('Pixel-art-style illustration of one adult male fantasy swordsman with short white hair, front view, '
        'full body from hair to both boots visible, relaxed standing pose, blue tunic and silver shoulder armor. '
        'His anatomical right hand holds a straight sword pointing down beside his right boot. '
        'His anatomical left hand is empty and relaxed. Both arms connected naturally at the shoulders. '
        'Single character, plain light gray background, clear silhouette, no text, no border.')
with (HERE/'prompt.txt').open('x',encoding='utf-8',newline='\n') as stream:stream.write(prompt+'\n')
for tag,seed in (('A01',42),('A02',43)):
    api={
        '10':{'class_type':'UNETLoader','inputs':{'unet_name':'SDXS-dreamshaper-original.safetensors','weight_dtype':'default'}},
        '11':{'class_type':'CLIPLoader','inputs':{'clip_name':'SDXS-CLIP-L-original.safetensors','type':'stable_diffusion','device':'cpu'}},
        '12':{'class_type':'VAELoader','inputs':{'vae_name':'SDXS-TAESD-Comfy-bridge.safetensors'}},
        '6':{'class_type':'CLIPTextEncode','inputs':{'clip':['11',0],'text':prompt}},
        '7':{'class_type':'CLIPTextEncode','inputs':{'clip':['11',0],'text':''}},
        '5':{'class_type':'EmptyLatentImage','inputs':{'width':512,'height':512,'batch_size':1}},
        '3':{'class_type':'KSampler','inputs':{'model':['10',0],'positive':['6',0],'negative':['7',0],'latent_image':['5',0],
             'seed':seed,'steps':1,'cfg':1.0,'sampler_name':'euler','scheduler':'normal','denoise':1.0}},
        '8':{'class_type':'VAEDecode','inputs':{'samples':['3',0],'vae':['12',0]}},
        '9':{'class_type':'SaveImage','inputs':{'images':['8',0],'filename_prefix':'COMFY-R003-SDXS-'+tag}},
    }
    write(HERE/'jobs'/tag/'api-prompt.json',api)
    outputs={'10':[('MODEL','MODEL')],'11':[('CLIP','CLIP')],'12':[('VAE','VAE')],'6':[('CONDITIONING','CONDITIONING')],
             '7':[('CONDITIONING','CONDITIONING')],'5':[('LATENT','LATENT')],'3':[('LATENT','LATENT')],'8':[('IMAGE','IMAGE')],'9':[]}
    links=[];nodes=[];link_id=0
    positions={'10':(0,0),'11':(0,160),'12':(0,340),'6':(340,0),'7':(340,250),'5':(340,450),'3':(850,0),'8':(1230,0),'9':(1500,0)}
    widgets={'10':['SDXS-dreamshaper-original.safetensors','default'],'11':['SDXS-CLIP-L-original.safetensors','stable_diffusion','cpu'],
             '12':['SDXS-TAESD-Comfy-bridge.safetensors'],'6':[prompt],'7':[''],'5':[512,512,1],
             '3':[seed,'fixed',1,1.0,'euler','normal',1.0],'8':[],'9':['COMFY-R003-SDXS-'+tag]}
    for node_id,node in api.items():
        inputs=[]
        for name,value in node['inputs'].items():
            if not isinstance(value,list):continue
            source,slot=value;link_id+=1;kind=outputs[source][slot][1]
            links.append([link_id,int(source),slot,int(node_id),len(inputs),kind]);inputs.append({'name':name,'type':kind,'link':link_id})
        nodes.append({'id':int(node_id),'type':node['class_type'],'pos':positions[node_id],'size':[310,230 if node_id in ('6','7') else 170],
                      'flags':{},'order':len(nodes),'mode':0,'inputs':inputs,'outputs':[],
                      'properties':{'Node name for S&R':node['class_type']},'widgets_values':widgets[node_id]})
    for node in nodes:
        node['outputs']=[{'name':name,'type':kind,'links':[x[0] for x in links if x[1]==node['id'] and x[2]==slot],'slot_index':slot}
                         for slot,(name,kind) in enumerate(outputs[str(node['id'])])]
    write(HERE/'jobs'/tag/'ui-workflow.json',{'last_node_id':12,'last_link_id':link_id,'nodes':nodes,'links':links,'groups':[],
          'config':{},'extra':{'ds':{'scale':0.65,'offset':[80,80]}},'version':0.4})
write(HERE/'contract.json',{
    'id':'COMFY-R003-SDXS-CPU','hypothesis':'A compact one-step model can complete a 512-square sample within a bounded CPU run on this laptop.',
    'priority_amendment':'Owner requested the small-model feasibility trial now; planned no-model R001/R002 remain unexecuted. This opaque T2I trial does not validate their RGBA claims.',
    'model_repo':'IDKiro/sdxs-512-dreamshaper','revision':revision,'source_license':'openrail++ (source card)',
    'comparison':'Same prompt/workflow, two different fixed seeds; report first versus subsequent run separately, no statistical warm-cache speed claim.',
    'changed_factor':'seed42 versus43 only in sampling; output filename differs for preservation.',
    'model_execution_path':'Local ComfyUI0.49.0 CPU, root executes reviewed API graph; Luna builtin tool not used or impersonated.',
    'budgets':{'graph_submissions':2,'inference_candidates':2,'automatic_retries':0,'per_job_wall_seconds':180,'server_rss_bytes':8589934592},
    'stop':['Any model/tensor/hash or schema mismatch.','Nonempty foreign queue before start.','Timeout or memory budget breach: interrupt current owned graph and stop remaining jobs.','Any error: preserve all receipts and stop, no automatic retry.'],
    'technical_pass':['Completed actual KSampler path and Saved PNG.','512x512 finite decoded image, record mode/alpha honestly.','Record submit-to-completion and node events plus sampled process RSS; no extrapolated GPU or FLUX speed.'],
    'art_criteria':['Full head/boots and front orientation.','Anatomical right sword hand / left empty hand; palms, shoulders and grip.','Sprite readability and style consistency; no skeleton or 3D proof in this feasibility sample.'],
    'unobservable':'Hidden palm/joints/sword overlap UNKNOWN. Program completion does not certify anatomy or pixel-art acceptance.',
    'canvas':'Native model output512x512 RGB/opaque expected; no resize/recenter/hand swap, not native128 pixel art. No pose/control/inpainting claim.',
    'scheduler_limit':'Source model_index declares DEISMultistepScheduler while scheduler_config declares EulerDiscreteScheduler/trailing. Preserve both; Comfy euler/normal is this candidate implementation, not asserted numerical equivalence to official Diffusers.',
    'vae_bridge':'134 original tensors preserved with exact key/shape/value checks; decoder indices +1 for Comfy Clamp; add standard TAESD0.18215 scale/zero shift. No learned-weight editing.',
    'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}
})
print('Prepared source configs, prompt, two API/UI workflows and bounded contract. Zero submissions.')
