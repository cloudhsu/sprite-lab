"""Create U002 from actual R004; never overwrite an existing author draft."""
from pathlib import Path
import hashlib,json,sys
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2];LAB=ROOT/'sprite-comfyui-lab';BASE=LAB/'research/experiments/R004'
sys.path.insert(0,str(ROOT/'tools'))
from add_cover_logo import apply as apply_logo
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,x):
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
FONT='C:/Windows/Fonts/msjh.ttc'
def text(d,s,xy,size=32,width=950):
    x,y=xy;line='';font=ImageFont.truetype(FONT,size)
    for c in s+'\n':
        if c=='\n' or d.textlength(line+c,font=font)>width:
            d.text((x,y),line,font=font,fill='#24474a');y+=size+15;line='' if c=='\n' else c
        else:line+=c
    return y
THEME='2D 精靈圖研究｜ComfyUI 工作流實驗'
def canvas(n,title):
    im=Image.new('RGBA',(1080,1350),'#f4f5ef');d=ImageDraw.Draw(im)
    text(d,THEME,(58,45),27);text(d,f'U002 · {n:02}',(58,105),26)
    text(d,title,(58,190),46,width=690 if n==1 else 950)
    d.line((58,1220,1022,1220),fill='#b7c9c4',width=2)
    text(d,'實際資料與示意流程分列｜作者尚未驗收',(58,1245),25)
    if n==1:apply_logo(im)
    return im,d
def paste(im,path,xy,scale=1):
    with Image.open(path) as src:
        src=src.convert('RGBA')
        if scale!=1:src=src.resize((src.width*scale,src.height*scale),Image.Resampling.NEAREST)
        im.alpha_composite(src,xy)
def main():
    data=json.loads((BASE/'summary.json').read_bytes())
    if data['program_result']!='PASS' or len(data['groups'])!=2:raise ValueError('Actual completed outputs required')
    times=[g['image_tool_elapsed_ms']/1000 for g in data['groups']]
    folder='U002_修臉前先驗遮罩_白色不一定是1';out=LAB/'devlogs'/folder;post=LAB/'research/publications/COMFYUI-SERIES/posts/U002'
    if out.exists() or post.exists():raise ValueError('Do not overwrite author draft')
    out.mkdir();post.mkdir()
    heading='【'+THEME+'-2】';title='修臉前先驗遮罩：白色不一定是1'
    link='Sprite Lab：https://github.com/cloudhsu/sprite-lab'
    fb=f'''{heading}
{title}

兩張小模型人物都因臉歪被退回，這次原本要比較：把整張圖交給Luna修臉，或先裁出頭頸再修，哪條流程比較有用。

結果第一個問題出在合成。原圖貼回原圖，兩組都完全一樣；換成已知綠色測試，卻有2,431個像素差1階。這不是模型畫錯，我們當時還沒開始產圖。

實際讀取ComfyUI0.49.0的解碼結果，灰階PNG遮罩的白色255變成0.996108949；同樣範圍改存RGB，才得到精確的1。前者合成時仍混入少量原圖，再經儲存截斷，就出現這次差異。這是本輪版本與讀取路徑的觀察，不推論所有版本都相同。

我們保留失敗，另做RGB遮罩校正：原樣回貼與診斷色，各走整圖／裁圖兩條路，共四個檢查全部通過；沒有把容差放寬來過關。

之後才讓原Luna會話各修一次。A給整圖512²，B給原生128²頭頸裁圖，提示詞相同。原始回圖完整保存，只依事先固定的整張畫布比例映回，再用同一個2,490像素臉部遮罩貼回。工具呼叫分別{times[0]:.2f}秒、{times[1]:.2f}秒；這是工具等待時間，不是已知底層推論時間。這兩次工具回傳未提供底層影像模型名稱。

本輪Luna共3次工具請求，取得2張編修回圖。第一次因抄錯路徑而未讀到圖片，該批次停止；保留失敗並經新工單審核，改由已驗雜湊的檔案直接載入呼叫內容。沒有自動重試原工單。API與本機模型都是0次。Comfy共10次工作流：四次舊校正、四次新校正、兩次最終合成。兩張最終圖遮罩外都與原圖逐像素相同，但這是合成保護，不能證明模型只改臉。

中間另有一次載入程序遭唯讀權限擋住收據寫入，當次產圖工具0次；後來由root保管收據，Luna只讀內容並產圖。這個執行失敗也保留，沒有冒算成模型品質問題。

兩張新圖的臉部品質仍待作者驗收。每組只有一張，裁圖也同時提高了臉部取樣密度；不能把觀察全歸因於上下文。硬邊遮罩是否有接縫、原本手與道具的缺陷，都要另外看；這不是整個人物已合格。

這次學到的：先讓已知顏色走完整流程，才能分清楚錯在產圖，還是錯在貼圖。

{link}'''
    threads=[f'''1/3 要修一張臉歪的人物，結果先抓到遮罩的問題。

原圖貼回原圖，完全一樣；改貼已知顏色，卻有2,431個像素差1階。當時還沒呼叫產圖模型。

{heading} · 1/3''',f'''2/3 實讀這版ComfyUI：灰階遮罩白色255被解碼成約0.9961；相同遮罩改存RGB後，才精確等於1。

保留失敗，重新做四個具名校正，全數通過後，才各用整圖、頭頸裁圖修臉一次。

{link}''',f'''3/3 兩張新合成的遮罩外都與原圖完全相同。這證明貼回流程保護原圖，不能證明模型只改臉。

修臉品質仍待作者驗收。每組一張、裁圖與取樣密度一起變，不急著判哪條流程勝出。

{link}''']
    ig=f'''{heading}
{title}

修臉前先測貼圖：原圖回貼0差，已知顏色卻有2,431點差1階。

本輪ComfyUI0.49.0解碼灰階白遮罩約0.9961；相同support改存RGB後為1。保留失敗、新四校正全通過，再用Luna比較整圖／頭頸裁圖各一次。

3次內建工具請求、2張編修回圖，另1次路徑輸入失敗留存；0次API、0次本機模型。最終遮罩外0差來自合成保護；兩張修臉品質仍待作者驗收。

{link}
#ComfyUI #精靈圖 #遊戲開發'''
    sep='═'*22
    with (out/'發文內容.txt').open('x',encoding='utf-8',newline='\n') as f:
        f.write(fb+'\n\n'+sep+'\nThreads：主文與依序回覆\n'+sep+'\n\n'+'\n\n'.join(threads)+'\n\n'+sep+'\nInstagram：貼文文案\n'+sep+'\n\n'+ig+'\n')
    names=['主題封面','當時問題','對照觀察','處理流程','結果與限制','這次心得']
    im,d=canvas(1,'修臉之前\n先確認遮罩真的對')
    text(d,'白色255，讀進去一定是1嗎？',(58,390),38)
    paste(im,BASE/'diagnostics/editable-head-overlay-4x.png',(284,535))
    text(d,'實際退回圖＋臉部遮罩預覽；不是新產圖',(58,1090),29)
    im.save(out/('01_'+names[0]+'.png'))
    im,d=canvas(2,'原樣回貼通過，仍然可能錯')
    text(d,'原圖 → 原圖：A／B都是0像素差\n診斷綠色 → 原圖：2,431點差1階\n兩條路彼此相同，仍不符合預期',(58,360),36)
    paste(im,BASE/'comfy/CAL-COLOR-A/result.png',(284,620))
    text(d,'第一次實際輸出：保留FAIL，不放寬門檻',(58,1150),29)
    im.save(out/('02_'+names[1]+'.png'))
    im,d=canvas(3,'相同遮罩，只換PNG編碼')
    text(d,'事先固定：2,490個白色像素\n灰階L8 → 0.996108949\nRGB白色 → 精確1.0\n兩份檔案的可編輯範圍逐點相同',(58,350),38)
    paste(im,BASE/'inputs/mask-head.png',(124,730),3)
    paste(im,BASE/'mask-reader-probe/rgb-mask-head.png',(574,730),3)
    text(d,'L8灰階',(210,1145),29);text(d,'RGB編碼',(650,1145),29)
    im.save(out/('03_'+names[2]+'.png'))
    im,d=canvas(4,'修臉與合成，各自留下收據')
    text(d,'固定來源A01、提示詞與座標\n↓\nA：完整512²／B：頭頸128²\n↓\n原Luna內建編修，各一次\n↓\n保存原始回圖 → 固定畫布映射\n↓\nRGB遮罩＋Comfy固定座標貼回\n↓\n原圖／原生回圖／映射圖／合成分開看',(58,345),36)
    text(d,'流程示意；不是模型輸出。',(58,1130),29)
    im.save(out/('04_'+names[3]+'.png'))
    im,d=canvas(5,'兩張新合成，仍待作者驗收')
    text(d,'同一128²範圍，皆放大3倍觀察。',(58,350),32)
    for label,x in [('A｜整圖輸入',316),('B｜頭頸裁圖輸入',766)]:
        d.text((x,450),label,font=ImageFont.truetype(FONT,30),fill='#24474a',anchor='mm')
    paste(im,BASE/'diagnostics/final-head-A.png',(124,525),3)
    paste(im,BASE/'diagnostics/final-head-B.png',(574,525),3)
    text(d,'遮罩外0差是貼回保護；\n臉是否自然、交界是否有接縫，要另看。',(58,1010),34)
    im.save(out/('05_'+names[4]+'.png'))
    im,d=canvas(6,'先校正，再談模型畫得好不好')
    text(d,f'Luna：3次請求／2張回圖／1次輸入失敗\n兩次回圖等待：{times[0]:.2f}／{times[1]:.2f}秒\nComfy：8校正＋2合成＝10次工作流\n本機模型：0次；API：0次',(58,350),34)
    text(d,'局部裁圖也改變臉部取樣密度。\n每組一張，不能推論穩定成功率。\n原圖手與道具問題不在本輪修改範圍。\n下一步先看作者對臉與接縫的判斷。',(58,760),35)
    im.save(out/('06_'+names[5]+'.png'))
    sources=[BASE/'summary.json',BASE/'checks/calibration.json',BASE/'checks/calibration-v3.json',BASE/'mask-reader-probe/result.json',BASE/'calibration-recovery-A03.json',BASE/'contract.json']
    for group in 'AB':
        sources += [BASE/'attempts'/('COMFY-R004-FACE-'+group+'03')/name for name in ['raw.png','gui-result.json']]
        sources += [BASE/'comfy-v3'/('COMPOSITE-'+group)/'result.png']
    sources += [BASE/'attempts/COMFY-R004-FACE-A01/failure.json',BASE/'attempts/COMFY-R004-FACE-A02/reader-failure.json',BASE/'execution-recovery-A04.json',BASE/'readonly-recovery-A05.json']
    meta={'post_id':'U002','number':2,'title':title,'folder':'devlogs/'+folder,'status':'draft',
        'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'},'threads_copy_format':'muse-three-part-v1',
        'sources':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sources],
        'style_reference':{'authority':'USER_SELECTED_MUSE_THREE_PART_FORMAT','adopted':'Finding, method, limitation; not Muse authorship.'}}
    put(post/'post.json',meta)
    put(post/'build-receipt.json',{'model_calls_for_cards':0,'font':FONT,'cover_logo':'shared/brand/cloudbox_logo_transparent.png',
        'source_scope':'Actual source, diagnostic output, mask, and final head crops; nearest integer magnification only. Card4 is labeled workflow explanation.',
        'sources':meta['sources'],'artifacts':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(out.iterdir())]})
    series_path=LAB/'devlogs/series.json';series=json.loads(series_path.read_bytes())
    if any(r['post_id']=='U002' for r in series['entries']):raise ValueError('Already in series')
    series['entries'].append({'post_id':'U002','path':folder,'metadata':(post/'post.json').relative_to(ROOT).as_posix()})
    series_path.write_text(json.dumps(series,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('Created U002 oneTXT+sixPNG; all platforms draft; no publishing')
if __name__=='__main__':main()
