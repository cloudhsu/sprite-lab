"""X010-X012 local drafts from frozen R014-R018; no generation or publishing.

Uses the existing guarded builder. Native 128px finals are shown at integer3x
inside 968x424 comparison media; author TXT/PNG are never overwritten.
"""
from pathlib import Path
import argparse
import hashlib
import io
import json
import re

import numpy as np
from PIL import Image, ImageDraw
import build_followup_devlogs_20261215 as renderer

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / 'sprite-pixel-lab'
POSTS = APP / 'research/publications/PIXEL-SERIES/posts'
EXPERIMENTS = APP / 'research/experiments'
THEME = '2D 精靈圖研究｜像素化與遊戲內驗證'
LINK = 'Sprite Lab：https://github.com/cloudhsu/sprite-lab'
MUSE = ROOT / 'sprite-layer-lab/devlogs/L026_持劍手與劍柄軸線要分開檢查/threads-rewrite-20261214.md'
OWNER_LABEL = '文稿與新衍生圖作者尚未驗收'
SPEC = {
    'X010': (10, '同一張圖，換縮圖濾鏡能救嗎？', 'X010_同一張圖_換縮圖濾鏡能救嗎', ['R014']),
    'X011': (11, '透明邊緣與顏色平均，會改掉哪些像素？', 'X011_透明邊緣與顏色平均_會改掉哪些像素', ['R015', 'R017']),
    'X012': (12, '先減色還是先縮圖？同樣32色為何會變？', 'X012_先減色還是先縮圖_同樣32色為何會變', ['R016', 'R018']),
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rel(path):
    return Path(path).resolve().relative_to(ROOT).as_posix()


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def preserve_json(path, data):
    renderer.preserve(path, (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))


def source(path):
    return {'path': rel(path), 'sha256': sha(path)}


def png_bytes(image):
    stream = io.BytesIO(); image.save(stream, format='PNG'); return stream.getvalue()


def save_media(base, name, image, parents, purpose):
    path = base / 'media' / (name + '.png')
    renderer.preserve(path, png_bytes(image))
    return {'path': rel(path), 'sha256': sha(path), 'height': image.height, 'resample': 'NEAREST'}, {
        'path': rel(path), 'sha256': sha(path), 'size': list(image.size), 'purpose': purpose,
        'sources': [source(p) for p in parents], 'geometry': 'Display-only integer3x of complete128² canvas; no subject recrop/warp/reposition',
        'not_new_generation': True, 'owner_review': {'status': 'NOT_REVIEWED', 'label': OWNER_LABEL}}


def pair(base, name, left, right, labels, dark=False):
    bg = '#252b3a' if dark else '#eee9df'; fg = '#eee9df' if dark else '#203c42'
    image = Image.new('RGB', (968, 424), bg); draw = ImageDraw.Draw(image)
    for x, path, label in zip([20, 552], [left, right], labels):
        original = Image.open(path).convert('RGBA')
        if original.size != (128, 128): raise ValueError('Expected exact128² source final/mask')
        draw.text((x, 5), label, font=renderer.font(22), fill=fg)
        preview = Image.new('RGBA', original.size, bg); preview.alpha_composite(original)
        enlarged = preview.resize((384, 384), Image.Resampling.NEAREST).convert('RGB')
        image.paste(enlarged, (x, 32))
        if image.crop((x, 32, x+384, 416)).tobytes() != enlarged.tobytes(): raise ValueError('Display pixels changed')
    return save_media(base, name, image, [left, right], 'Real same-source comparison; displayed at native3x; not an art acceptance or 1x gameplay capture')


def workflow(base, name, rows, parent_paths):
    image = Image.new('RGB', (968, 300), '#e5ece3'); draw = ImageDraw.Draw(image)
    draw.text((24, 10), '流程概念圖｜說明已執行步驟，不是產圖結果', font=renderer.font(24), fill='#38564f')
    for index, row in enumerate(rows):
        y = 60 + index*74
        draw.rounded_rectangle((18,y,950,y+61),radius=8,fill='#f5f7f0',outline='#9db4a6',width=2)
        draw.text((34,y+13),row,font=renderer.font(25),fill='#203c42')
    media, record = save_media(base, name, image, parent_paths, 'Concept diagram of executed workflow; not a candidate image or measured effect')
    record['geometry'] = 'Typeset concept diagram; no character pixels'; return media, record


def palette_media(base, left, right):
    p1, adaptive = load(left), load(right)
    image = Image.new('RGB',(968,424),'#eee9df');draw=ImageDraw.Draw(image)
    for x, palette, label in [(20,p1,'固定P1配置色盤'),(552,adaptive,'B02自適應配置色盤')]:
        colors=palette['configured_palette_rgb']; assert len(colors)==32
        draw.text((x,7),label,font=renderer.font(24),fill='#203c42')
        for index,color in enumerate(colors):
            px=x+(index%8)*48;py=52+(index//8)*86
            draw.rectangle((px,py,px+43,py+72),fill=tuple(color),outline='#9fa79b')
    media,record=save_media(base,'actual-palettes',image,[left,right],'Actual configured palette swatches; not semantic part assignment')
    record['geometry']='RGB swatches drawn directly from bound palette.json; no sprite modification';return media,record


def row(stats, source_id, option):
    return next(r for r in stats['rows'] if r['source_id']==source_id and r['option_id']==option)


def final(round_id, source_id, option):
    return EXPERIMENTS/round_id/'processed'/source_id/option/'final.png'


def author_guard(post_id, folder, base):
    receipt=base/'build-receipt.json'
    if receipt.exists():
        for artifact in load(receipt)['artifacts']:
            if sha(ROOT/artifact['path']) != artifact['sha256']:
                raise ValueError('Preserve author change: '+artifact['path'])
    elif (APP/'devlogs'/folder).exists():
        raise ValueError('Existing author folder without this build receipt: '+folder)


def common_sources(round_ids):
    paths=[APP/'research/plans/FRONT-SWEEP-20261216/EDITORIAL-BRIEF.md']
    for rid in round_ids:
        root=EXPERIMENTS/rid
        paths.extend(root/name for name in ['contract.json','inputs.json','statistics.json','RESULTS.md','WORKFLOW.md','HANDOFF.md','checks/baseline-gate.json','checks/shared-qc.json','checks/retention-readback.json','reviews/astra-results.json'])
    paths.extend(APP/'research/reviews'/name/'decision.json' for name in ['OWNER-20261215-02','OWNER-20261216-01','OWNER-20261216-02'])
    if 'R017' in round_ids:paths.append(EXPERIMENTS/'R017/checks/float-pair-comparisons.json')
    if 'R018' in round_ids:paths.append(EXPERIMENTS/'R018/checks/palette-cross-source.json')
    return paths


def build_post(post_id):
    number,title,folder,round_ids=SPEC[post_id]
    base=POSTS/post_id/'SWEEP-A01'
    author_guard(post_id,folder,base)
    base.mkdir(parents=True,exist_ok=True)
    data={rid:load(EXPERIMENTS/rid/'statistics.json') for rid in round_ids}
    for stats in data.values():
        assert stats['new_image_calls']==0 and stats['source_cases_denominator']==3 and stats['historical_replay_outputs']==3
        assert stats['owner_reviewed_new_outputs']==0
    current_owner=load(APP/'research/reviews/OWNER-20261216-02/decision.json')
    assert not current_owner['accepted'] and current_owner['preferred'][0]['acceptance']=='NOT_CONFIRMED'
    assert current_owner['preferred'][0]['sha256']=='5bb42747e194e9301d0ad221a33edcec48c274342755f15630a0e484db296d9c'
    assert any(x['path'].endswith('PIXEL-R013-ACCEPTED-B02/raw.png') for x in current_owner['not_reviewed'])
    publication_events=load(APP/'research/publications/PIXEL-SERIES/publication-status.json')['events']
    assert not any(number in event.get('story_numbers',[]) and event.get('reported_status')=='published' for event in publication_events), 'Published draft requires a new explicit revision'
    assert sha(MUSE)=='76e8868e0c5ea71f8424050fa8f25ac9283c1767f021920f50cccf4bd2ef599d'
    heading=f'【{THEME}-{number}】';media_records=[]
    def comparison(rid,sid,a,b,name,labels,dark=False):
        media,rec=pair(base,name,final(rid,sid,a),final(rid,sid,b),labels,dark);media_records.append(rec);return media
    def concept(name,rows):
        media,rec=workflow(base,name,rows,[EXPERIMENTS/rid/'contract.json' for rid in round_ids]);media_records.append(rec);return media
    def card(ctitle,body,image): return {'title':ctitle,'body':body,'images':[image]}
    claims=[]
    if post_id=='X010':
        stats=data['R014'];b02={method:row(stats,'preferred-B02',method) for method in ['BOX','LANCZOS','HAMMING','BICUBIC']}
        differences={k:v['diff']['rgba_changed_pixels'] for k,v in b02.items()}
        assert differences=={'BOX':0,'LANCZOS':1004,'HAMMING':418,'BICUBIC':737}
        assert stats['total_final_outputs']==12 and stats['new_postprocess_candidate_outputs']==9
        original=row(stats,'original-B','LANCZOS')['diff']['rgba_changed_pixels'];repeat=row(stats,'repeat-01','LANCZOS')['diff']['rgba_changed_pixels']
        facebook=f'''{heading}\n{title}\n\n同一張AI生成的像素風人物，只換縮圖濾鏡，能不能救回頭髮、手和鞋子的細節？這次先讓生成停在原地，由AI協助寫後製腳本，把同一來源送進不同濾鏡，看看變化到底出在哪裡。\n\n比較用了三張既有正面圖：已接受的原B、BOX曾被否決的重產1，以及前次BOX獲較偏好的B02。B02原圖仍未驗收，較偏好也沒有改記成可接受。每張圖各自保留原本的裁切框、縮圖尺寸和貼入起點，再固定透明門檻與同一套色盤；同一來源的兩版不會因重新置中而看起來比較接近。\n\n保留原本的BOX，再比較LANCZOS、HAMMING、BICUBIC。以B02來看，三種替代濾鏡相對BOX，分別改變{differences['LANCZOS']}、{differences['HAMMING']}、{differences['BICUBIC']}個像素，分母都是完整128×128畫布。這裡比的是RGBA值，顏色或透明有變都會計入。\n\nHAMMING在這張改得較少，只能說它比較接近這份BOX結果，還不能說比較好。換到原B和重產1，同樣LANCZOS分別改了{original}、{repeat}個像素；來源本身的造型不同，所以要先在同一張原圖內看濾鏡，再比較這個傾向是否也出現在其他來源。\n\n這輪沒有新增產圖呼叫，共留下3張對照重播、9張新後製候選。圖卡直接用128×128結果整數放大3倍；放大是為了看清像素，實際選擇仍得回到原尺寸與深淺背景。\n\n現在能回答的是：換濾鏡確實改變了色群和部分輪廓，哪個更符合這個角色，還要作者看新圖。三張正面靜格不足以保證手指、鞋子或連續動作已修好，所有新衍生圖仍待驗收。保留這組比較，才有辦法把喜歡的造型和後製選項分開討論。\n\n{LINK}'''
        threads=[f'''換縮圖濾鏡，真的能救回像素角色的細節嗎？\n\nAI協助對同一張既有正面圖做後製；B02的LANCZOS、HAMMING、BICUBIC，相對BOX改變{differences['LANCZOS']}、{differences['HAMMING']}、{differences['BICUBIC']}像素。差異比較少，還不是美術比較好的證明。\n\n{heading} · 1/3''',f'''三張AI生成的正面原圖各自固定裁切、尺寸、起點，再換濾鏡。透明規則和色盤相同，這次0次新產圖；3張BOX重播與9張新後製候選分開計。\n\n圖卡是原生結果3倍放大，完整原圖、小圖與深淺底也都保留。\n\n{LINK}''',f'''B02先前只有BOX較偏好，原圖仍未驗收；這批新衍生圖也尚未驗收。三個來源各一張，只能在同來源比較，不能據像素差異保證手指或動畫正確。\n\n換濾鏡的結果值得看，但最後仍要回到原尺寸，選擇自己在意的髮形、握持和鞋面。 #像素美術\n\n{LINK}''']
        instagram=f'''{heading}\n{title}\n\nAI協助把三張既有AI生成正面圖，各自固定尺寸和位置，只換縮圖濾鏡。\n\nB02相對BOX：LANCZOS改變{differences['LANCZOS']}像素、HAMMING {differences['HAMMING']}、BICUBIC {differences['BICUBIC']}；都以128×128畫布計RGBA差異。這次0次新產圖，圖卡為原生結果3倍放大。\n\nB02的舊BOX只有相對偏好，原圖仍未驗收；本輪候選也都待驗收。變得多或少，都不能直接當成美術改善。\n\n{LINK}\n#像素美術 #PixelArt #遊戲開發'''
        cards=[
            card('同一張B02，換縮圖濾鏡能救嗎？',f'左BOX，右LANCZOS；RGBA改變{differences["LANCZOS"]}像素。AI生成原圖相同，新候選待驗收；此處為原生3倍顯示。',comparison('R014','preferred-B02','BOX','LANCZOS','b02-lanczos',['B02 / BOX','B02 / LANCZOS'])),
            card('改得較少，就比較好嗎？',f'左BOX，右HAMMING；改變{differences["HAMMING"]}像素。這是與基準的距離，不是美術分數。',comparison('R014','preferred-B02','BOX','HAMMING','b02-hamming',['B02 / BOX','B02 / HAMMING'],True)),
            card('另一種濾鏡，另一組取捨',f'左BOX，右BICUBIC；改變{differences["BICUBIC"]}像素。比較同來源，才不會混入原圖造型差異。',comparison('R014','preferred-B02','BOX','BICUBIC','b02-bicubic',['B02 / BOX','B02 / BICUBIC'])),
            card('回到原B，結果也要另看',f'原B的LANCZOS相對BOX改變{original}像素。原B曾接受的是父圖，新變體不自動繼承接受。',comparison('R014','original-B','BOX','LANCZOS','original-lanczos',['Original B / BOX','Original B / LANCZOS'])),
            card('被否決的案例，也保留比較',f'重產1的LANCZOS改變{repeat}像素。換濾鏡沒有重畫造型，不能據此說頭髮、手或鞋已修好。',comparison('R014','repeat-01','BOX','LANCZOS','repeat-lanczos',['Repeat1 / BOX','Repeat1 / LANCZOS'],True)),
            card('固定幾何，才看得出濾鏡影響','流程概念圖。三張來源各自固定幾何，只有濾鏡改動；原圖與所有結果均保留。',concept('filter-flow',['既有正面原圖 → 固定裁切、尺寸、起點','只換濾鏡 → 同透明規則、同固定色盤','原尺寸＋深淺底比較 → 新圖作者尚未驗收']))]
        claims=[{'claim':'B02 filter RGBA differences','basis':'OBSERVED_REPORT_REREAD','source':rel(EXPERIMENTS/'R014/statistics.json'),'selector':'rows[source_id=preferred-B02].diff.rgba_changed_pixels','asserted':differences},
                {'claim':'12 final =3 replay+9 new postprocess;0 generation','basis':'OBSERVED_REPORT_REREAD','source':rel(EXPERIMENTS/'R014/statistics.json'),'fields':['total_final_outputs','historical_replay_outputs','new_postprocess_candidate_outputs','new_image_calls']}]
    elif post_id=='X011':
        a64=row(data['R015'],'preferred-B02','A64')['diff'];a192=row(data['R015'],'preferred-B02','A192')['diff']
        pairs=load(EXPERIMENTS/'R017/checks/float-pair-comparisons.json')['pairs']
        matched=next(p for p in pairs if p['source_id']=='preferred-B02' and p['control']=='SRGB_FLOAT')['diff']
        bridge=next(p for p in pairs if p['source_id']=='preferred-B02' and p['control']=='PILLOW_BRIDGE')['diff']
        thresholds=[load(ROOT/row(data['R015'],'preferred-B02',option)['recipe_path'])['option']['recipe']['alpha_threshold'] for option in ['A128','A64','A192']]
        assert thresholds==[128,64,192]
        assert all(r['diff']['rgb_changed_on_common_visible_pixels']==0 for r in data['R015']['rows'])
        assert (a64['alpha_added_pixels'],a192['alpha_removed_pixels'],matched['rgba_changed_pixels'],bridge['rgba_changed_pixels'])==(119,112,929,153)
        assert matched['alpha_added_pixels']==matched['alpha_removed_pixels']==0 and bridge['alpha_added_pixels']==1
        facebook=f'''{heading}\n{title}\n\n同一張AI生成的人物，縮小之後，有些像素留下、有些消失；留下的顏色，也可能因平均方式不同而改變。這次由AI協助寫腳本，把這兩件事分開比較，沒有再請模型產新圖。\n\n先看透明門檻。每張既有正面圖的裁切、縮圖尺寸和位置固定，BOX與色盤也相同，只決定縮圖後哪些alpha值留下。以B02為例，門檻從128降到64，多留下{a64['alpha_added_pixels']}個可見像素；升到192，則移除{a192['alpha_removed_pixels']}個。這些變動都發生在可見範圍的增減，不是把手腳移到新位置。\n\n另一輪才比較顏色怎麼平均。透明像素裡也可能有RGB值，因此先把RGB乘上alpha再取平均，最後還原顏色，避免完全透明區的隱藏顏色混進輪廓。這輪讓sRGB與linear-light走同一套浮點處理，只換平均所用的色彩空間。\n\nB02的同精度配對改變{matched['rgba_changed_pixels']}個RGBA像素，兩張的可見alpha範圍相同。這裡把輸入RGB按sRGB解讀，是實驗設定，並非已驗證生成器的色彩管理。\n\n還有一個容易混掉的差別：歷史Pillow流程與浮點sRGB流程，B02已先相差{bridge['rgba_changed_pixels']}個像素，並多出{bridge['alpha_added_pixels']}個可見像素。這組是取整精度與實作的橋接比較；不能把它和後面的色彩空間效果加在一起，也不能把透明門檻那輪的變化算到linear-light頭上。\n\n三張正面來源都保留了各自控制與變體，圖卡用原生結果3倍顯示。B02先前只有BOX較偏好，原圖未驗收；這些新後製圖也仍待作者驗收。像素變動能告訴我們是哪一步動了哪些值，最後是否保住想要的髮絲、劍刃和輪廓，還得回到原尺寸看圖。\n\n{LINK}'''
        threads=[f'''透明門檻與顏色平均，會動到不同的像素。\n\nAI協助後製同一張B02正面圖：alpha門檻降到64新增{a64['alpha_added_pixels']}個可見像素，升到192移除{a192['alpha_removed_pixels']}個。另一輪的同精度sRGB／linear-light比較則改變{matched['rgba_changed_pixels']}像素，alpha範圍相同。\n\n{heading} · 1/3''',f'''原圖是既有AI生成圖，這兩輪0次新產圖。先固定裁切、尺寸、起點；一輪只換透明門檻，另一輪才在同浮點、預乘alpha的流程裡換色彩空間。\n\nPillow到浮點sRGB的{bridge['rgba_changed_pixels']}像素差另列為精度橋接，不能併稱linear-light效果。\n\n{LINK}''',f'''把輸入當sRGB是這輪假設，未驗證生成器色彩管理。三張來源各一張正面靜格，也不能證明手指或動畫正確。\n\nB02只有舊BOX較偏好，raw仍未驗收；新圖也待驗收。分清哪些像素因何改動，再由作者看原尺寸，才有辦法選取捨。 #像素美術\n\n{LINK}''']
        instagram=f'''{heading}\n透明邊緣和顏色平均，分兩輪看。\n\nAI協助處理既有AI生成正面圖，這次0次新產圖。B02門檻64比128新增{a64['alpha_added_pixels']}個可見像素；192移除{a192['alpha_removed_pixels']}個。另一輪同浮點sRGB／linear-light改變{matched['rgba_changed_pixels']}像素，alpha相同。\n\n歷史Pillow到浮點sRGB的{bridge['rgba_changed_pixels']}像素差另列為精度橋接，不與色彩空間混算。sRGB是此輪輸入假設，尚未驗證生成器色彩管理。圖卡原生3倍顯示；三個來源各一張，新圖待作者驗收，不能推論完整動作。\n\n{LINK}\n#像素美術 #PixelArt #遊戲開發'''
        m64=EXPERIMENTS/'R015/processed/preferred-B02/A64/diff-mask.png';m192=EXPERIMENTS/'R015/processed/preferred-B02/A192/diff-mask.png'
        masks,rec=pair(base,'alpha-diff-masks',m64,m192,['A64 diff vs A128','A192 diff vs A128'],True);media_records.append(rec)
        cards=[
            card('降低門檻，多留哪些像素？',f'B02門檻128→64，多{a64["alpha_added_pixels"]}個可見像素；其餘幾何、BOX與色盤固定。原生3倍顯示。',comparison('R015','preferred-B02','A128','A64','alpha64',['B02 / alpha128','B02 / alpha64'])),
            card('提高門檻，哪些像素消失？',f'128→192移除{a192["alpha_removed_pixels"]}個可見像素。輪廓厚薄的差異，不能當手掌或鞋子已修正。',comparison('R015','preferred-B02','A128','A192','alpha192',['B02 / alpha128','B02 / alpha192'],True)),
            card('同一精度，再比較色彩空間',f'同浮點sRGB／linear-light改變{matched["rgba_changed_pixels"]}像素，alpha範圍相同。輸入按sRGB解讀是本輪假設。',comparison('R017','preferred-B02','SRGB_FLOAT','LINEAR_FLOAT','linear-pair',['B02 / sRGB float','B02 / linear float'])),
            card('先把取整精度的差別分出來',f'歷史Pillow→浮點sRGB已差{bridge["rgba_changed_pixels"]}像素，含新增{bridge["alpha_added_pixels"]}個可見像素。這組不歸因於linear-light。',comparison('R017','preferred-B02','PILLOW_BRIDGE','SRGB_FLOAT','precision-bridge',['B02 / Pillow bridge','B02 / sRGB float'])),
            card('差異mask只標出改動位置','白色是相對門檻128有變的像素，不是解剖錯誤標記。左新增、右移除；背景黑色由原始mask直接顯示。',masks),
            card('分開兩輪，避免混因果','流程概念圖。透明門檻、色彩空間及精度橋接各自比較；本輪沒有新增產圖或動作。',concept('alpha-color-flow',['一輪：同BOX與色盤 → 只換輸出透明門檻','另一輪：同float預乘alpha → sRGB／linear','Pillow與float的精度橋接另列，不相加歸因']))]
        claims=[{'claim':'B02 alpha changes','basis':'OBSERVED_REPORT_REREAD','source':rel(EXPERIMENTS/'R015/statistics.json'),'selectors':['rows[A64].diff.alpha_added_pixels','rows[A192].diff.alpha_removed_pixels'],'asserted':[a64['alpha_added_pixels'],a192['alpha_removed_pixels']]},
                {'claim':'B02 matched encoding versus precision bridge separated','basis':'OBSERVED_REPORT_REREAD','source':rel(EXPERIMENTS/'R017/checks/float-pair-comparisons.json'),'asserted':{'matched':matched,'precision_bridge':bridge}}]
    else:
        pre={sid:row(data['R016'],sid,'PRE_AND_POST')['diff'] for sid in ['original-B','repeat-01','preferred-B02']}
        adaptive={sid:row(data['R018'],sid,'ADAPTIVE32')['diff'] for sid in ['original-B','repeat-01','preferred-B02']}
        assert [pre[sid]['rgba_changed_pixels'] for sid in pre]==[587,713,590]
        assert [adaptive[sid]['rgba_changed_pixels'] for sid in adaptive]==[613,2642,2749]
        assert all(d['alpha_added_pixels']==d['alpha_removed_pixels']==0 for d in list(pre.values())+list(adaptive.values()))
        shared=load(EXPERIMENTS/'R018/checks/shared-qc.json');flag=next(c for c in shared['calls'] if c['exit_code']==1)
        assert flag['mode']=='matte-residue' and '296px (1.81%)' in flag['stdout']
        flagged_pixels=int(re.search(r': (\d+)px ',flag['stdout']).group(1))
        overlap=load(EXPERIMENTS/'R018/checks/palette-cross-source.json')['rows']
        configured_pairs=[r for r in overlap if r['option']=='ADAPTIVE32' and r['palette_field']=='configured_palette_rgb']
        assert len(configured_pairs)==3 and all(r['intersection']==0 for r in configured_pairs)
        p1=EXPERIMENTS/'R018/processed/preferred-B02/P1_FIXED/palette.json';pa=EXPERIMENTS/'R018/processed/preferred-B02/ADAPTIVE32/palette.json'
        palette_count=len(load(p1)['configured_palette_rgb']);assert palette_count==32
        facebook=f'''{heading}\n{title}\n\n都限制在{palette_count}色，為什麼同一個角色還會變樣？色數只告訴我們預算，先縮圖還是先對色、色盤從哪裡來，都還是不同的選擇。這次用三張既有AI生成正面圖，由AI協助寫腳本，分兩輪比較，沒有新增產圖。\n\n第一輪固定同一套P1色盤與BOX，對照只在縮後對色，以及縮前先對一次、縮後再對一次。兩組最後仍用同P1，裁切、縮圖尺寸、起點和alpha也固定。B02有{pre['preferred-B02']['rgba_changed_pixels']}個像素顏色改變，原B是{pre['original-B']['rgba_changed_pixels']}個，重產1是{pre['repeat-01']['rgba_changed_pixels']}個；三張的可見範圍都沒變。\n\n這說明順序本身就會影響結果。先對色會先改掉原尺寸裡的RGB，後面的縮圖取樣就已經不是在平均同一組顏色；它沒有替我們辨認頭髮、手或鞋子，也不是局部重畫。\n\n第二輪保留原BOX流程，只把最後的共用P1換成每張圖依可見像素訓練的自適應{palette_count}色，沒有抖色。B02與自己P1版本相差{adaptive['preferred-B02']['rgba_changed_pixels']}像素，原B與重產1分別相差{adaptive['original-B']['rgba_changed_pixels']}、{adaptive['repeat-01']['rgba_changed_pixels']}個；alpha仍一樣。\n\n三張自適應色盤兩兩沒有完全相同的RGB色票，而共用P1的配置相同。這是色票集合的差別，還不能直接說角色在視覺上已不一致，也沒有證明哪套色盤更好。\n\n檢查器還對重產1自適應版的{flagged_pixels}個近灰白像素提出殘留疑慮。原警示與輸出保留；Astra看過深淺底與alpha，未辨出固定棋盤或矩形底板，仍未把底色缺陷判成確定，也沒有把這張圖驗收通過。\n\nB02先前只有BOX較偏好，原圖未驗收；這次新衍生圖也待作者驗收。這兩輪先讓處理順序與色盤來源各自看清楚，再回到原尺寸比較髮色、鞋面與握柄。三個來源各一張，還不能用它們估量產穩定度。\n\n{LINK}'''
        threads=[f'''同樣{palette_count}色，先減色還是先縮圖，結果也會不同。\n\nAI協助後製既有正面圖：B02先對P1再縮圖、最後仍對P1，與只在縮後對色相差{pre['preferred-B02']['rgba_changed_pixels']}像素，alpha相同。色數相同，流程還沒有相同。\n\n{heading} · 1/3''',f'''另一輪只把共用P1換成每圖自適應{palette_count}色，B02相差{adaptive['preferred-B02']['rgba_changed_pixels']}像素。三張AI生成原圖各自固定幾何；兩輪0次新產圖，也沒有語意部位保護。\n\n共用色盤與每圖色盤的實際色票、原生結果3倍圖卡都保留。\n\n{LINK}''',f'''檢查器對重產1自適應版提了近灰白殘留疑慮，原警示仍在；深淺底覆核尚未確認底色缺陷。\n\nB02只是舊BOX較偏好、raw未驗收；新圖也待驗收。色票集合不同或改色較多，都不能替作者判定更好，三張正面圖也不足以推量產穩定。 #像素美術\n\n{LINK}''']
        instagram=f'''{heading}\n同樣{palette_count}色，處理順序和色盤來源仍會改變結果。\n\nAI協助處理三張既有AI生成正面圖，0次新產圖。B02同P1的縮前＋縮後對色，相對只縮後對色改變{pre['preferred-B02']['rgba_changed_pixels']}像素；另一輪換成自適應{palette_count}色則改變{adaptive['preferred-B02']['rgba_changed_pixels']}像素。兩輪分開比較，alpha都沒變。\n\n圖卡為原生3倍顯示。自適應不等於語意保護；checker的近灰白殘留疑慮保留，尚未證實底色缺陷。B02原先只有BOX相對偏好、raw未驗收，新候選也待驗收；色差不是美術改善分數。\n\n{LINK}\n#像素美術 #PixelArt #遊戲開發'''
        palette_img,rec=palette_media(base,p1,pa);media_records.append(rec)
        cards=[
            card('同P1，先對色還是後對色？',f'左只在縮後對P1；右縮前、縮後各一次。B02改色{pre["preferred-B02"]["rgba_changed_pixels"]}像素，alpha相同；原生3倍顯示。',comparison('R016','preferred-B02','POST_ONLY','PRE_AND_POST','b02-prequant',['B02 / post only','B02 / pre + post'])),
            card('原B也改變，但不是重新驗收',f'同P1的順序比較，原B改色{pre["original-B"]["rgba_changed_pixels"]}像素。幾何與alpha不變，新變體仍待作者看圖。',comparison('R016','original-B','POST_ONLY','PRE_AND_POST','original-prequant',['Original B / post','Original B / pre + post'],True)),
            card(f'同樣{palette_count}色，換成每圖色盤',f'B02固定P1／自適應{palette_count}色改變{adaptive["preferred-B02"]["rgba_changed_pixels"]}像素，alpha相同。沒有部位辨識或語意色群保護。',comparison('R018','preferred-B02','P1_FIXED','ADAPTIVE32','b02-adaptive',['B02 / fixed P1','B02 / adaptive32'])),
            card('警示保留，原因仍待確認',f'重產1自適應版被checker提疑{flagged_pixels}個近灰白像素。兩版alpha相同；尚未證實底色缺陷，未自動修圖。',comparison('R018','repeat-01','P1_FIXED','ADAPTIVE32','repeat-adaptive',['Repeat1 / fixed P1','Repeat1 / adaptive32'],True)),
            card('色數相同，色票不是同一套',f'兩邊各{palette_count}個實際配置色票，直接讀色盤檔繪製。色票不同不直接等於視覺不一致，也不代表較好。',palette_img),
            card('順序與色盤，分成兩輪比較','流程概念圖。兩輪各自固定其他條件，不把結果疊在一起解釋；新候選待驗收。',concept('palette-flow',['一輪：縮後對P1 ↔ 縮前＋縮後同P1','另一輪：同BOX後固定P1 ↔ 每圖自適應32色','幾何與alpha固定 → 原尺寸比較，作者再選擇']))]
        claims=[{'claim':'P1 order comparison changes RGB only','basis':'OBSERVED_REPORT_REREAD','source':rel(EXPERIMENTS/'R016/statistics.json'),'asserted':pre},
                {'claim':'Adaptive palette comparison changes RGB only','basis':'OBSERVED_REPORT_REREAD','source':rel(EXPERIMENTS/'R018/statistics.json'),'asserted':adaptive},
                {'claim':'Retained296px matte-residue suspicion, not confirmed defect','basis':'CHECKER_REPORT_AND_ASTRA_RECORD_READ_NOT_RERUN','sources':[rel(EXPERIMENTS/'R018/checks/shared-qc.json'),rel(EXPERIMENTS/'R018/reviews/astra-results.json')],'asserted_flagged_pixels':flagged_pixels},
                {'claim':'Adaptive configured palette pairwise exactRGB intersection0; no semantic conclusion','basis':'OBSERVED_REPORT_REREAD','source':rel(EXPERIMENTS/'R018/checks/palette-cross-source.json')}]
    sources=common_sources(round_ids)
    sources.extend(ROOT/item['path'] for record in media_records for item in record['sources'])
    sources=list(dict.fromkeys(sources))
    threads=[f'{i}/3 '+text for i,text in enumerate(threads,1)]
    story={'lab_id':'pixel','post_id':post_id,'number':number,'theme':THEME,'folder':folder,'title':title,
           'sources':[source(p) for p in sources], 'style_reference':{'authority':'USER_SELECTED_MUSE_REWRITE','source':source(MUSE),
           'adopted':'Three-part question/finding → method → limits/topic hashtag; factual content independently drafted by existing pixel_tools_research role, not written by Muse'},
           'artifact_review_label':OWNER_LABEL,'facebook':facebook,'threads':threads,'instagram':instagram,'cards':cards}
    preserve_json(base/'story.json',story)
    preserve_json(base/'source-claim-notes.json',{'post_id':post_id,'draft_writer':'Existing pixel_tools_research role delegated by root',
        'independent_article_review':'PENDING_ASTRA; experiment visual reviews are read sources, not approval of this article',
        'actual_approver':'Owner; no platform publication authorized','audience':'Game developers comparing an AI-assisted pixel-character workflow',
        'reader_question':title,'structure':{'X010':'Same-source visual comparison','X011':'Two mechanisms with precision confound separated','X012':'Operation order versus palette source, separated experiments'}[post_id],
        'claims':claims,'report_vs_rerun':'Stats/QC/Astra records reread; no processing/QC/test rerun by this writing tool. Media integer display pixels read back; figures asserted.',
        'verbatim_quotes_used':[],'style_only_reference':source(MUSE),'source_records':[source(p) for p in sources],
        'source_art_status':'All shown new derivatives NOT_REVIEWED; originalB accepted source, repeat1BOX rejected, B02BOX relative preference only',
        'known_limits':['Three independent front-facing source raws, one each; no animation/directions generalization','RGBA difference is not art improvement','RGB transfer uses declared sRGB assumption, not verified generator profile' if post_id=='X011' else 'No semantic part protection is inferred'],
        'rights_and_privacy':'Project-owned generated research candidates and programmatic diagrams; no commercial sprite sheets or private UI; publication/rights sign-off pending owner',
        'format_scope':'Only FB/three-partThreads/IG and sixPNG; no reel requested in this bounded brief','rebuild_command':'python -B -X utf8 tools/prepare_pixel_sweep_local_devlogs.py --post '+post_id,
        'guard':'Existing receipt binds authorTXT/PNG; builder prevalidates every artifact; mismatches stop without overwriting author files',
        'materials_read':{'brief':source(APP/'research/plans/FRONT-SWEEP-20261216/EDITORIAL-BRIEF.md'),'X009_story':source(POSTS/'X009/REFERENCE-A03/story.json'),
                          'X009_TXT':source(APP/'devlogs/X009_用已接受的B作參照_能保住造型嗎/發文內容.txt')},
        'skill_receipt':[{'path':str(Path('D:/Cloud/cloudbox-skills/.agents/skills')/name),'sha256':sha(Path('D:/Cloud/cloudbox-skills/.agents/skills')/name)} for name in ['technical-case-content-generation/SKILL.md','technical-case-content-generation/references/reader-facing-copy.md','technical-case-content-generation/references/writing-task-handoff.md','technical-case-content-generation/references/writing-from-materials.md','game-devlog-content-series/SKILL.md','game-devlog-content-series/references/evidence-honesty.md']],
        'owner_review':{'status':'NOT_REVIEWED','label':'文稿作者尚未驗收'},'publication_status':{'Facebook':'draft','Instagram':'draft','Threads':'draft'}})
    preserve_json(base/'media-sources.json',{'post_id':post_id,'media':media_records,'notes':'Research presentation media; exported six cards are1080x1350. Source PNGs/masks untouched.'})
    renderer.build(base/'story.json')
    public_text='\n'.join([facebook,*threads,instagram,*[c['title']+'\n'+c['body'] for c in cards]])
    patterns={'absolute_local_paths':r'(?<![A-Za-z])[A-Za-z]:[\\/]', 'private_network':r'(?:127\.0\.0\.1|localhost|192\.168\.)',
              'internal_round_ids':r'\bR0\d{2}\b','account_or_secret_values':r'(?:sk-[A-Za-z0-9]{8,}|AIza[A-Za-z0-9_-]{12,})',
              'unapproved_license_assertion':r'(?:保證商用|授權完全沒問題)'}
    hits={k:re.findall(pattern,public_text) for k,pattern in patterns.items()}
    if any(hits.values()):raise ValueError('Public text mechanical scan needs root review')
    preserve_json(base/'mechanical-draft-scan.json',{'scope':'Mechanical string/source/card-dimension scan only, not independent copy review or publication clearance',
        'patterns':patterns,'hits':hits,'allowed_public_link':'https://github.com/cloudhsu/sprite-lab','no_public_publish_action':True,
        'platform_lengths_codepoints':{'facebook':len(facebook),'threads':[len(t) for t in threads],'instagram':len(instagram)},
        'not_platform_limit_validation':True,'source_claims_asserted':True,'owner_review':{'status':'NOT_REVIEWED','label':'文稿作者尚未驗收'}})
    receipt=load(base/'build-receipt.json')
    for artifact in receipt['artifacts']:
        assert sha(ROOT/artifact['path'])==artifact['sha256']
        if artifact['path'].endswith('.png'):
            with Image.open(ROOT/artifact['path']) as im:assert im.size==(1080,1350)
    assert len(receipt['artifacts'])==7
    print(json.dumps({'post_id':post_id,'story':rel(base/'story.json'),'story_sha256':sha(base/'story.json'),'author_files':7,'status':'DRAFT_NOT_REVIEWED'},ensure_ascii=False))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--post',choices=list(SPEC),required=True)
    build_post(parser.parse_args().post)
