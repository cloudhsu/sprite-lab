"""Create the first U draft only from two completed real model runs."""
from pathlib import Path
import hashlib,json,sys
from PIL import Image,ImageDraw,ImageFont

HERE=Path(__file__).resolve().parent
LAB=HERE.parents[2];ROOT=LAB.parent
sys.path.insert(0,str(ROOT/'tools'))
from add_cover_logo import apply as apply_logo

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
summary=json.loads((HERE/'execution-summary.json').read_bytes())
if summary['completed_jobs']!=2:raise ValueError('Two actual completed jobs required for this story')
jobs=summary['jobs'];times=[r['submit_to_saved_readback_seconds'] for r in jobs]
folder_name='U001_小模型在筆電上跑起來_離精靈素材還多遠'
out=LAB/'devlogs'/folder_name
out.mkdir(exist_ok=False)
post=LAB/'research/publications/COMFYUI-SERIES/posts/U001'
post.mkdir(exist_ok=False)
theme='2D 精靈圖研究｜ComfyUI 工作流實驗';heading='【'+theme+'-1】'
title='小模型在筆電上跑起來，離精靈素材還多遠？'
link='Sprite Lab：https://github.com/cloudhsu/sprite-lab'
fb=f'''{heading}
{title}

這次先問一個很實際的問題：沒有獨顯的筆電，能不能在本機完成一張模型生成圖？

用的是i7-1165G7、約32GB記憶體與Intel Iris Xe，但本輪走CPU。ComfyUI固定0.49.0，選SDXS-512-DreamShaper，UNet、文字編碼器與微型解碼器合計約1.77GB。沒有呼叫雲端產圖或使用API額度。

先卡到的其實是載入方式。原Astra核對發現，微型解碼器與ComfyUI的層號不同，不能只改檔名就用。我們保留原始權重，逐一核對134個張量，再建立轉接檔。這是介面與座標轉接，沒有重新訓練模型。

固定同一段正面白髮劍士描述、512×512、一步取樣，只換種子42與43。兩次工作流都完成，提交至原圖保存讀回分別{times[0]:.2f}秒、{times[1]:.2f}秒；這個時間包含排隊、執行與讀回，不把它全部稱為模型推論時間。服務端執行時間與RSS記憶體觀測另存收據。

這輪沒有修圖、去背、骨架控制或連續動作；圖也沒有縮成128×128。它先證明這台機器能完成指定的小模型流程，人物的手、握柄、細節與像素工藝還要另外看。兩張圖目前作者尚未驗收。

ComfyUI在這裡的用途，是把載入模型、文字條件、取樣、解碼與輸出接成能保存的工作流。接下來若要改善素材品質，得比較參照控制或局部修改；換介面本身不會讓角色畫得更正確。

{link}'''
threads=[f'''1/3 沒有獨顯的筆電，小模型能出圖嗎？

這次用CPU跑SDXS，兩次512×512都完成。提交至原圖讀回分別{times[0]:.2f}、{times[1]:.2f}秒；能跑起來，還不代表人物可用。

{heading} · 1/3''',f'''2/3 固定ComfyUI0.49.0、同一段正面白髮劍士描述、一步取樣，只換種子42／43。

三個必要權重約1.77GB。微型解碼器先經134個張量核對再轉接，原圖、工作流、耗時與RSS分開保存；沒有雲端產圖呼叫。

{link}''',f'''3/3 兩張是模型原生512²回圖，沒有縮成128²，也沒做骨架控制或局部修圖。人物品質與像素工藝仍待作者驗收。

下一步要看控制方法能否改善素材，而不是只換一個操作介面。 #精靈圖研究

{link}''']
ig=f'''{heading}
{title}

i7／32GB筆電，CPU＋ComfyUI0.49.0＋SDXS。兩張512²單步圖完成，提交至原圖讀回{times[0]:.2f}／{times[1]:.2f}秒，沒有雲端產圖呼叫。

這是本機可行性，不是人物品質驗收；兩張圖作者尚未驗收。原始權重、134張量轉接、UI／API工作流及時間與RSS收據都保留。

{link}
#ComfyUI #遊戲開發 #精靈圖'''
sep='═'*22
(out/'發文內容.txt').write_text(fb+'\n\n'+sep+'\nThreads：主文與依序回覆\n'+sep+'\n\n'+'\n\n'.join(threads)+'\n\n'+sep+'\nInstagram：貼文文案\n'+sep+'\n\n'+ig+'\n',encoding='utf-8',newline='\n')
font_path='C:/Windows/Fonts/msjh.ttc'
def font(size):return ImageFont.truetype(font_path,size)
def wrap(draw,text,size,width):
    lines=[];line=''
    for c in text:
        if c=='\n' or draw.textlength(line+c,font=font(size))>width:
            lines.append(line);line='' if c=='\n' else c
        else:line+=c
    if line:lines.append(line)
    return lines
def text(draw,body,xy,size=34,width=940,color='#24474a'):
    x,y=xy
    for line in wrap(draw,body,size,width):draw.text((x,y),line,font=font(size),fill=color);y+=size+16
    return y
def canvas(number,caption):
    im=Image.new('RGBA',(1080,1350),'#f4f5ef');d=ImageDraw.Draw(im)
    text(d,theme,(58,45),27);text(d,'U001 · '+str(number).zfill(2),(58,105),26)
    text(d,caption,(58,180),48,width=690 if number==1 else 960)
    d.line((58,1220,1022,1220),fill='#b7c9c4',width=2)
    text(d,'真實本機實驗｜作者尚未驗收',(58,1240),25)
    if number==1:apply_logo(im)
    return im,d
def source_image(im,tag,y):
    raw=Image.open(HERE/'jobs'/tag/'raw.png').convert('RGBA')
    im.alpha_composite(raw,(284,y))
names=['主題封面','當時問題','對照觀察','處理流程','結果與限制','這次心得']
im,d=canvas(1,'小模型能出圖\n離精靈素材還多遠？')
text(d,'CPU筆電 × 單步模型 × 可追溯工作流',(58,360),32)
text(d,'SDXS-512-DreamShaper｜A01實際原圖',(58,440),30)
source_image(im,'A01',520)
text(d,'原生512×512；尚未做精靈圖品質驗收',(58,1100),31)
im.save(out/('01_'+names[0]+'.png'))
im,d=canvas(2,'沒有獨顯，先把題目縮小')
text(d,'本機：i7-1165G7／約32GB RAM\n初始路徑：CPU；沒有使用Iris Xe加速\nComfyUI：0.49.0\n題目：正面白髮劍士，512×512\n同一提示詞，兩個固定種子\n一步取樣，沒有自動重試',(58,420),36)
text(d,'先測能否執行與資源成本，\n再討論畫得好不好。',(58,1000),38)
im.save(out/('02_'+names[1]+'.png'))
im,d=canvas(3,'A01｜第一張實際回圖')
text(d,f'種子42｜提交至原圖讀回 {times[0]:.2f}秒\nRSS最高觀測 {jobs[0]["server_peak_sampled_rss_bytes"]/1073741824:.2f}GiB',(58,350),32)
source_image(im,'A01',510)
text(d,'不縮放／不換手／不重畫原圖\n完成執行與人物正確分開判定。',(58,1080),30)
im.save(out/('03_'+names[2]+'.png'))
im,d=canvas(4,'A02｜同流程，只換種子')
text(d,f'種子43｜提交至原圖讀回 {times[1]:.2f}秒\nRSS最高觀測 {jobs[1]["server_peak_sampled_rss_bytes"]/1073741824:.2f}GiB',(58,350),32)
source_image(im,'A02',510)
text(d,'第二次可能重用已載入模型；\n兩個樣本不當成穩定速度統計。',(58,1080),30)
im.save(out/('04_'+names[3]+'.png'))
im,d=canvas(5,'載入轉接，也要留下依據')
text(d,'UNet：1,263,018,648 bytes\nCLIP-L：492,265,168 bytes\nTAESD：9,793,292 bytes\n必要三檔合計約1.77GB',(58,370),34)
text(d,'解碼器層號：0 → 1、18 → 19\n134個原始張量逐一核對\n另列scale／shift兩個純量\n原始權重不覆寫，沒有重新訓練',(58,680),35)
text(d,'排程器來源宣告有差異，\n不宣稱與官方Diffusers逐像素相同。',(58,1040),30)
im.save(out/('05_'+names[4]+'.png'))
im,d=canvas(6,'能跑起來之後，要研究什麼？')
text(d,'已觀測：兩次工作流、兩張原生512²圖\n未驗證：局部修圖、骨架控制、連續動作\n未驗收：人物手掌、握柄與像素工藝\n未實測：GPU加速與FLUX效能',(58,380),35)
text(d,'下一輪比較參照或局部修改，\n讓模型整合帶來可量測的改善。',(58,800),38)
text(d,'工作流 JSON 能保存連線與參數；\n原圖、版本、失敗與判讀仍各自留存。',(58,1030),30)
im.save(out/('06_'+names[5]+'.png'))
sources=[HERE/'execution-summary.json',HERE/'contract.json',HERE/'taesd-bridge.json',HERE/'model-download-A02.json',
         *[HERE/'jobs'/tag/name for tag in ('A01','A02') for name in ('raw.png','result.json','api-prompt.json','ui-workflow.json')]]
metadata={'post_id':'U001','number':1,'title':title,'folder':'devlogs/'+folder_name,'status':'draft',
          'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'},'threads_copy_format':'muse-three-part-v1',
          'sources':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sources],
          'style_reference':{'authority':'USER_SELECTED_MUSE_THREE_PART_FORMAT','adopted':'Finding first, method, limitations; not a claim Muse authored this draft.'}}
(post/'post.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
receipt={'new_image_model_calls_for_cards':0,'raw_images_unchanged':True,'artifacts':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(out.iterdir())],
         'source_hashes':metadata['sources'],'media_scope':'Actual raw PNGs pasted at original512 dimensions; other cards are deterministic experiment explanations, not new model outputs.',
         'font':font_path,'cover_logo':'shared/brand/cloudbox_logo_transparent.png'}
(post/'build-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
series_path=LAB/'devlogs/series.json';series=json.loads(series_path.read_bytes())
if series['entries']:raise ValueError('Expected initial empty U-series')
series['entries']=[{'post_id':'U001','path':folder_name,'metadata':(post/'post.json').relative_to(ROOT).as_posix()}]
series_path.write_text(json.dumps(series,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print('Wrote U001 draft: one TXT, six PNG; sources and build receipt in research; no publication.')
