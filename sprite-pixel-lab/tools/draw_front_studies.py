"""AI-authored native pixel clusters. Normal and chibi use separate geometry, no image tracing."""
from pathlib import Path
import argparse
import hashlib
import json
from PIL import Image,ImageDraw,ImageFont
from pixel_paint import export
ROOT=Path(__file__).resolve().parents[2];APP=ROOT/'sprite-pixel-lab'
COLORS={'ink':'171a2c','deep':'26283e','coat':'343b55','coatLight':'4d5874','coatHi':'687895',
 'pants':'2b2e3e','pantsLight':'404658','pantsHi':'596173','metalDark':'4c596b','metal':'8295a6',
 'metalLight':'b6c7cf','metalHi':'e1e9e4','hairDark':'68778f','hairShadow':'9aa9b9','hair':'cbd5db',
 'hairLight':'edf0e8','hairHi':'fff6dc','skinDark':'a66f69','skin':'d59b83','skinLight':'f2cba5',
 'eye':'648cb7','beltShadow':'4c3034','belt':'815544','beltHi':'af8059','boot':'2b2836','bootLight':'504452','gold':'c5a46c'}
PALETTE={k:[int(v[i:i+2],16) for i in (0,2,4)]+[255] for k,v in COLORS.items()}


class Drawing:
    def __init__(self,name):self.data={'id':name,'canvas':[128,128],'palette':PALETTE,'layers':[]};self.layer=None
    def group(self,name,kind='body'):
        self.layer={'id':name,'kind':kind,'operations':[]};self.data['layers'].append(self.layer)
    def op(self,tool,color,stage=1,**args):self.layer['operations'].append({'tool':tool,'color':color,'stage':stage,**args})
    def p(self,color,points,stage=1,outline=None):self.op('polygon',color,stage,points=points,outline=outline)
    def l(self,color,points,stage=3,width=1):self.op('line',color,stage,points=points,width=width)
    def r(self,color,box,stage=1):self.op('rect',color,stage,box=box)
    def px(self,color,points,stage=3):self.op('pixels',color,stage,points=points)


def normal():
    d=Drawing('PIXEL-R002-NORMAL-S-A01')
    d.group('trousers-boots')
    d.p('pants',[(53,79),(74,79),(77,93),(75,108),(78,113),(77,118),(67,118),(64,113),(62,96),(59,109),(59,118),(46,118),(46,113),(49,108),(49,92)],outline='ink')
    d.p('pantsLight',[(54,89),(61,90),(58,103),(54,110),(49,110),(51,102)],2)
    d.p('pantsLight',[(65,90),(71,87),(73,98),(71,110),(67,111)],2)
    d.l('pantsHi',[(54,94),(52,102),(52,106)],2)
    d.l('pantsHi',[(67,93),(69,98),(69,105)],2)
    d.p('boot',[(48,105),(58,104),(58,113),(60,116),(59,119),(44,119),(44,116),(47,112)],outline='ink')
    d.p('boot',[(67,104),(75,104),(75,112),(80,116),(80,119),(66,119),(65,116)],outline='ink')
    d.p('bootLight',[(49,107),(54,107),(53,114),(47,117),(45,117)],2)
    d.p('bootLight',[(68,107),(72,107),(71,113),(77,117),(68,117)],2)
    d.l('metalDark',[(48,107),(56,106)],3)
    d.l('metalDark',[(67,106),(73,106)],3)
    d.l('deep',[(46,118),(58,118)],3);d.l('deep',[(67,118),(78,118)],3)
    d.group('coat')
    d.p('coat',[(53,44),(59,42),(69,42),(76,45),(80,58),(77,73),(76,82),(81,91),(69,95),(64,91),(58,95),(46,91),(50,79),(48,60)],outline='ink')
    d.p('deep',[(53,48),(59,49),(59,75),(53,82),(49,89),(53,91),(59,90),(63,85),(62,56)],2)
    d.p('coatLight',[(68,47),(74,49),(76,57),(72,70),(73,78),(68,80),(66,69)],2)
    d.p('coatLight',[(68,83),(73,83),(78,90),(70,92),(65,88)],2)
    d.l('metalLight',[(48,90),(58,93),(63,88),(64,82)],3)
    d.l('metalLight',[(66,82),(67,88),(70,93),(79,90)],3)
    d.l('coatHi',[(69,51),(72,55),(71,62)],3)
    d.group('arms')
    d.p('coat',[(45,51),(51,53),(51,61),(48,67),(48,74),(42,77),(38,74),(39,65),(40,57)],outline='ink')
    d.p('coat',[(77,52),(83,52),(87,62),(86,70),(88,76),(83,80),(78,76),(78,67),(75,60)],outline='ink')
    d.p('coatLight',[(42,56),(46,57),(46,63),(42,69),(40,68)],2)
    d.p('coatLight',[(79,57),(82,57),(84,64),(82,70),(79,67)],2)
    d.l('coatHi',[(42,59),(42,63)],3);d.l('coatHi',[(80,59),(82,64)],3)
    d.group('bracers')
    d.p('metalDark',[(39,66),(46,66),(48,73),(45,78),(39,77),(37,73)],outline='ink')
    d.p('metal',[(39,67),(43,67),(45,73),(43,76),(39,75)],2)
    d.l('metalLight',[(39,68),(41,68),(43,74)],3)
    d.p('metalDark',[(80,68),(85,66),(88,72),(89,77),(84,80),(80,76)],outline='ink')
    d.p('metal',[(82,69),(84,69),(86,74),(86,77),(83,77)],2)
    d.l('metalLight',[(82,70),(84,74)],3)
    d.group('belt')
    d.p('beltShadow',[(51,77),(74,77),(76,81),(66,84),(51,81)],outline='ink')
    d.l('belt',[(53,79),(62,81),(73,79)],1,width=2)
    d.r('gold',[61,79,66,83]);d.r('beltShadow',[62,80,65,82]);d.px('metalHi',[(61,79),(65,79)],3)
    d.group('sword',kind='weapon')
    d.p('metalDark',[(39,77),(42,78),(36,111),(33,116),(32,110)],outline='ink')
    d.p('metalLight',[(39,81),(41,81),(35,110),(33,113),(34,106)],2)
    d.l('metalHi',[(39,82),(37,94),(34,109)],3)
    d.p('beltShadow',[(40,70),(43,70),(42,79),(39,79)],outline='ink')
    d.l('beltHi',[(41,72),(41,76)],2)
    d.p('metalDark',[(35,78),(45,79),(46,82),(35,81)],outline='ink')
    d.l('metalLight',[(36,79),(43,80)],3)
    d.group('hands')
    d.p('skinDark',[(39,76),(42,74),(46,75),(47,78),(45,81),(40,80),(38,78)],outline='ink')
    d.p('skin',[(40,76),(43,75),(45,76),(45,78),(43,79),(40,78)],2)
    d.px('skinLight',[(40,76),(41,76),(43,76)],3)
    d.l('skinDark',[(41,78),(43,78)],3)
    d.p('skinDark',[(83,78),(87,77),(90,80),(90,85),(88,87),(84,85),(82,82)],outline='ink')
    d.p('skin',[(84,79),(86,79),(88,81),(88,85),(85,83)],2)
    d.l('skinLight',[(85,79),(87,81),(87,83)],3)
    d.px('skinDark',[(86,84),(88,85)],3)
    d.group('neck-collar')
    d.p('skinDark',[(59,36),(69,36),(69,45),(64,49),(59,45)],outline='ink')
    d.r('skin',[61,38,67,43],2);d.l('skinLight',[(62,42),(65,43)],3)
    d.p('deep',[(58,42),(62,45),(64,51),(59,49),(55,45)],outline='ink')
    d.p('coatLight',[(69,42),(73,44),(68,49),(65,51),(67,45)],outline='ink')
    d.l('metalLight',[(57,44),(61,48)],3);d.l('metalLight',[(71,44),(67,48)],3)
    d.group('shoulder-armor')
    d.p('metalDark',[(44,46),(48,43),(53,44),(57,48),(56,53),(51,56),(44,55),(41,51)],outline='ink')
    d.p('metal',[(44,47),(48,45),(52,46),(55,49),(53,52),(45,53),(43,51)],2)
    d.l('metalLight',[(44,48),(48,46),(51,47),(53,49)],3)
    d.l('metalHi',[(45,47),(48,46)],3)
    d.p('metalDark',[(75,44),(80,44),(85,48),(87,52),(83,55),(77,55),(72,51),(72,48)],outline='ink')
    d.p('metal',[(76,46),(80,46),(83,49),(84,52),(79,53),(74,50)],2)
    d.l('metalLight',[(76,47),(79,47),(82,50)],3)
    d.group('face')
    d.p('skinDark',[(54,26),(58,23),(69,23),(73,27),(74,33),(71,38),(67,40),(60,39),(55,35),(53,30)],outline='ink')
    d.p('skin',[(56,27),(59,25),(69,25),(71,29),(71,34),(67,38),(61,37),(57,34)],1)
    d.p('skinLight',[(59,27),(67,26),(70,29),(68,31),(65,31),(65,34),(61,34),(58,31)],2)
    d.l('skinDark',[(62,34),(63,35),(65,35)],3)
    d.px('skinLight',[(64,33),(65,33),(62,37),(63,37)],3)
    d.l('ink',[(56,29),(60,29)],3);d.l('ink',[(67,29),(71,29)],3)
    d.r('hairLight',[56,30,60,31],3);d.r('hairLight',[67,30,71,31],3)
    d.r('eye',[58,30,59,31],3);d.r('eye',[68,30,69,31],3)
    d.px('ink',[(59,31),(68,31)],3)
    d.l('skinDark',[(62,37),(65,37)],3)
    d.group('hair')
    d.p('hairDark',[(51,27),(49,24),(52,23),(50,19),(55,20),(56,16),(60,18),(64,14),(66,17),(71,16),(71,19),(77,20),(75,23),(79,27),(75,27),(76,32),(72,35),(70,31),(68,27),(64,30),(63,25),(59,28),(57,25),(55,30),(54,34),(51,31)],outline='ink')
    d.p('hair',[(53,23),(56,20),(59,20),(61,18),(64,17),(67,20),(71,19),(74,21),(72,24),(75,25),(73,29),(70,29),(68,25),(64,27),(63,22),(58,25),(56,23),(53,28)],1)
    d.p('hairShadow',[(53,24),(56,23),(57,25),(55,29),(54,32),(52,30)],2)
    d.p('hairShadow',[(65,22),(69,23),(71,28),(70,31),(68,27)],2)
    d.p('hairLight',[(55,21),(59,21),(63,18),(65,19),(62,21),(60,23),(57,24)],2)
    d.p('hairLight',[(65,20),(69,20),(72,21),(70,23),(67,22)],2)
    d.l('hairHi',[(57,21),(59,21),(62,19)],3)
    d.l('hairHi',[(66,20),(69,21)],3)
    d.l('hairShadow',[(60,22),(59,24)],3);d.l('hairShadow',[(72,24),(73,26)],3)
    d.data['intent']={'proportion':'normal stylized RPG, approx four heads, not source-image downsample',
        'facing':'S / frontal','anatomical_right':'screen-left weapon arm','weapon':'one lowered straight sword',
        'height_target_px':106,'identity':'short white hair, navy pale-trim coat, gray armor, brown belt, dark boots',
        'source_pose_reused':False}
    return d.data


def chibi():
    d=Drawing('PIXEL-R003-CHIBI-S-A01')
    d.group('trousers-boots')
    d.p('pants',[(51,93),(76,93),(77,104),(75,112),(78,115),(78,119),(65,119),(62,110),(59,119),(46,119),(46,115),(49,111),(49,102)],outline='ink')
    d.p('pantsLight',[(53,99),(60,99),(58,110),(51,111)],2)
    d.p('pantsLight',[(66,99),(72,99),(72,111),(66,111)],2)
    d.p('boot',[(49,110),(59,109),(59,115),(61,119),(45,119),(44,116)],outline='ink')
    d.p('boot',[(66,109),(74,110),(76,114),(80,116),(79,119),(65,119)],outline='ink')
    d.l('bootLight',[(48,115),(54,113),(56,113)],2,width=2)
    d.l('bootLight',[(68,113),(72,114),(76,116)],2,width=2)
    d.group('coat')
    d.p('coat',[(51,77),(59,74),(69,74),(77,78),(80,88),(76,96),(80,103),(69,106),(64,103),(58,106),(46,103),(50,94),(47,85)],outline='ink')
    d.p('deep',[(52,80),(59,82),(61,96),(57,102),(49,101),(53,95)],2)
    d.p('coatLight',[(68,79),(75,81),(75,87),(72,94),(69,96),(66,90)],2)
    d.p('coatLight',[(68,97),(74,97),(77,101),(70,103),(66,100)],2)
    d.l('metalLight',[(48,102),(58,104),(63,100)],3)
    d.l('metalLight',[(65,100),(70,104),(78,102)],3)
    d.group('arms-bracers')
    d.p('coat',[(45,82),(52,83),(51,89),(48,94),(43,95),(39,92),(40,86)],outline='ink')
    d.p('coat',[(76,82),(83,82),(87,88),(88,94),(83,97),(78,94)],outline='ink')
    d.p('coatLight',[(43,84),(47,85),(46,89),(42,90)],2)
    d.p('metalDark',[(39,89),(46,90),(48,94),(44,99),(38,96)],outline='ink')
    d.p('metal',[(40,90),(44,91),(45,95),(41,96),(39,94)],2)
    d.l('metalLight',[(40,91),(42,92),(43,95)],3)
    d.p('metalDark',[(81,91),(86,89),(90,95),(89,99),(84,101),(80,97)],outline='ink')
    d.p('metal',[(83,92),(85,92),(87,97),(85,99),(82,96)],2)
    d.group('belt')
    d.p('beltShadow',[(51,94),(75,94),(75,98),(64,101),(50,98)],outline='ink')
    d.l('belt',[(52,96),(63,98),(73,96)],1,width=2)
    d.r('gold',[61,96,67,100]);d.r('beltShadow',[62,97,65,99],2)
    d.group('sword',kind='weapon')
    d.p('metalDark',[(37,99),(41,100),(37,118),(33,122),(33,117)],outline='ink')
    d.p('metalLight',[(37,103),(39,103),(35,117),(34,119)],2)
    d.l('metalHi',[(37,104),(35,113)],3)
    d.p('beltShadow',[(39,91),(42,91),(41,100),(38,100)],outline='ink')
    d.l('beltHi',[(40,93),(40,96)],2)
    d.p('metalDark',[(34,98),(44,100),(45,102),(33,100)],outline='ink')
    d.l('metalLight',[(35,99),(42,100)],3)
    d.group('hands')
    d.p('skinDark',[(38,96),(41,94),(45,95),(47,98),(44,101),(39,100),(37,98)],outline='ink')
    d.p('skin',[(39,96),(42,96),(45,97),(43,99),(40,99)],2)
    d.px('skinLight',[(40,96),(41,96),(44,97)],3)
    d.p('skinDark',[(84,98),(88,97),(91,101),(90,105),(87,106),(83,103)],outline='ink')
    d.p('skin',[(85,99),(88,100),(89,103),(86,103)],2)
    d.px('skinLight',[(86,100),(87,101)],3)
    d.group('shoulder-armor-collar')
    d.p('metalDark',[(43,79),(49,76),(55,78),(58,82),(54,86),(46,86),(41,83)],outline='ink')
    d.p('metal',[(44,80),(49,78),(53,80),(55,82),(51,84),(44,83)],2)
    d.l('metalLight',[(45,80),(49,79),(52,81)],3)
    d.p('metalDark',[(74,78),(80,77),(85,80),(88,84),(83,86),(76,85),(72,82)],outline='ink')
    d.p('metal',[(76,79),(80,79),(84,82),(84,84),(78,83)],2)
    d.l('metalLight',[(77,80),(80,80),(82,82)],3)
    d.p('deep',[(57,74),(64,78),(70,74),(72,78),(65,84),(58,80)],outline='ink')
    d.l('metalLight',[(58,77),(63,81),(69,77)],3)
    d.group('face')
    d.p('skinDark',[(48,58),(55,53),(70,53),(79,59),(80,67),(76,74),(70,78),(58,78),(51,74),(47,67)],outline='ink')
    d.p('skin',[(51,60),(56,56),(70,56),(76,60),(77,67),(73,74),(67,76),(58,74),(52,70)],1)
    d.p('skinLight',[(55,60),(70,58),(74,62),(73,67),(68,68),(66,72),(59,71),(54,67)],2)
    d.l('skinDark',[(54,62),(59,62)],3);d.l('skinDark',[(69,62),(74,62)],3)
    d.r('ink',[54,63,60,67],3);d.r('ink',[68,63,74,67],3)
    d.r('hairLight',[55,64,59,66],3);d.r('hairLight',[69,64,73,66],3)
    d.r('eye',[58,64,59,67],3);d.r('eye',[69,64,70,67],3)
    d.px('metalHi',[(57,64),(71,64)],3)
    d.px('skinDark',[(63,70),(64,71),(63,74),(64,74)],3)
    d.group('hair')
    d.p('hairDark',[(45,61),(42,57),(46,56),(43,51),(49,52),(50,47),(56,49),(61,44),(65,47),(71,45),(72,49),(79,48),(78,53),(84,55),(81,59),(84,63),(79,64),(79,69),(76,71),(73,64),(71,59),(66,63),(63,56),(58,62),(55,58),(51,63),(49,69),(45,67)],outline='ink')
    d.p('hair',[(47,55),(51,52),(56,52),(61,48),(65,50),(70,48),(72,52),(77,51),(76,55),(81,57),(78,60),(78,63),(74,65),(72,60),(68,57),(66,60),(63,53),(58,58),(55,56),(51,60),(47,64)],1)
    d.p('hairShadow',[(47,57),(51,56),(53,58),(50,63),(49,66),(46,65)],2)
    d.p('hairShadow',[(66,54),(71,55),(74,60),(75,66),(72,62),(69,59)],2)
    d.p('hairLight',[(50,53),(56,53),(61,49),(64,50),(60,53),(57,56),(53,57)],2)
    d.p('hairLight',[(65,51),(69,50),(73,53),(76,53),(74,56),(70,55)],2)
    d.l('hairHi',[(51,54),(55,54),(60,51)],3)
    d.l('hairHi',[(65,52),(68,52),(72,54)],3)
    d.l('hairShadow',[(59,55),(56,58)],3)
    d.l('hairShadow',[(76,57),(78,60)],3)
    d.data['intent']={'proportion':'chibi separately redrawn, approx two heads; not scaled normal image',
        'facing':'S / frontal','anatomical_right':'screen-left weapon arm','weapon':'one lowered straight sword',
        'height_target_px':76,'identity':'same hair/coat/armor/belt/boots cues, simplified native pixel clusters',
        'source_pose_reused':False}
    return d.data


def write_study(mode):
    source=normal() if mode=='normal' else chibi();round_id='R002' if mode=='normal' else 'R003'
    run=APP/'research/experiments'/round_id;run.mkdir(parents=True,exist_ok=False)
    reference=ROOT/'sprite-pose-lab/research/experiments/R001/attempts/POSE-R001-SE-F05-B-A01/raw.png'
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    source_path=run/'drawing-A01.json';source_path.write_text(json.dumps(source,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    contract={'id':'PIXEL-'+round_id,'date':'2026-12-15','status':'FROZEN_BEFORE_DRAW',
        'user_task':'Use existing character reference for normal native pixel front, then independently draw chibi; log results.',
        'method':'Root AI authors integer pixel drawing commands; Pillow rasterizes at native resolution; no resize, tracing or image model.',
        'reference':{'path':reference.relative_to(ROOT).as_posix(),'sha256':sha(reference),'role':'identity only, not attack pose or pixel art'},
        'drawing_source_sha256':sha(source_path),'drawing_author_sha256':sha(Path(__file__)),
        'renderer_sha256':sha(Path(__file__).with_name('pixel_paint.py')),
        'fixed':{'canvas':[128,128],'native':True,'direction':'S','pose':'front neutral sword lowered','anchor':[64,119]},
        'comparison_limit':'Normal/chibi is stylization exploration; head/body geometry and native height both differ; not single-factor causal evidence.',
        'budget':{'image_model_calls':0,'initial_candidate':1,'max_review_revisions':2},
        'checks':['native integer pixels','binary alpha','body height excluding weapon','editable layers','decoded-pixel replay',
                  'dark/light visibility','shared sprite edge/QC','AI independent review','owner decision'],
        'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
    (run/'contract.json').write_text(json.dumps(contract,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    result=export(source_path,run/'A01')
    for background,color in [('dark','#252b3a'),('light','#ece8dc')]:
        board=Image.new('RGBA',(512,512),color)
        with Image.open(run/'A01/final.png') as im:board.alpha_composite(im.resize((512,512),Image.Resampling.NEAREST))
        board.convert('RGB').save(run/f'A01-{background}-4x.png')
    print(json.dumps({'round':round_id,'body_height_px':result['measured_body_height_px'],
        'operations':result['command_count'],'layers':result['layer_count'],'generation_calls':0}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['normal','chibi']);write_study(p.parse_args().mode)
