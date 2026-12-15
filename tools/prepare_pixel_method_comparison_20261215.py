"""X006: real sampler and native-redraw comparison, no image generation."""
from pathlib import Path
import json
import hashlib
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1];APP=ROOT/'sprite-pixel-lab';R6=APP/'research/experiments/R006';R7=APP/'research/experiments/R007';PUB=APP/'research/publications/PIXEL-SERIES';OUT=PUB/'posts/X006/METHOD-A01';MEDIA=OUT/'media'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def row(p):return {'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)}
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8')as f:f.write(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def font(n):return ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',n)


def main():
    MEDIA.mkdir(parents=True,exist_ok=False)
    before=[row(p)for p in sorted((APP/'devlogs').glob('*/*'))if p.is_file()and p.suffix in ['.txt','.png']]
    put(OUT/'before-author-assets.json',before)
    # Procedural workflow illustration, explicitly a diagram rather than new experimental art.
    c=Image.new('RGB',(960,470),'#eee9df');d=ImageDraw.Draw(c)
    def box(rect,text):
        d.rounded_rectangle(rect,8,fill='#dce6e1',outline='#8ca59b',width=2);bb=d.textbbox((0,0),text,font=font(23));d.text(((rect[0]+rect[2]-bb[2]+bb[0])/2,rect[1]+13),text,font=font(23),fill='#203c42')
    box((250,10,710,66),'固定同一張B像素風原參照')
    d.line((480,66,480,88),fill='#5d7f78',width=3);d.line((230,88,730,88),fill='#5d7f78',width=3)
    for x in [230,730]:d.line((x,88,x,110),fill='#5d7f78',width=3);d.polygon([(x-5,103),(x+5,103),(x,110)],fill='#5d7f78')
    box((10,110,450,170),'R006：只換取樣器')
    box((510,110,950,170),'R007：AI重新安排格點')
    box((10,205,450,265),'BOX／NEAREST → 同色盤映射')
    box((510,205,950,265),'空白畫布 → 色塊 → 陰影 → 細節')
    box((10,300,450,360),'保持幾何，不追加局部修圖')
    box((510,300,950,360),'保留10層；握柄15像素局改')
    d.text((32,399),'流程示意：兩個獨立實驗，不把重畫當第三個取樣器。',font=font(24),fill='#203c42');c.save(MEDIA/'workflow.png')
    c=Image.new('RGBA',(824,350),'#eee9df');d=ImageDraw.Draw(c)
    for i,rev in enumerate(['A01','A02']):
        im=Image.open(R7/rev/'final.png').convert('RGBA').crop((43,71,55,86)).resize((192,240),Image.Resampling.NEAREST);c.alpha_composite(im,(i*412+96,20));d.text((i*412+35,285),rev+('：柄頂皮膚橫搭'if rev=='A01'else'：掌柄交界部分改善'),font=font(22),fill='#203c42')
    c.convert('RGB').save(MEDIA/'grip-revision.png')
    put(OUT/'writing-brief.json',{'mode':'NEW_PUBLIC_DRAFT','audience':'想用AI製作可編輯pixel角色的遊戲開發者','promise':'看清改取樣與從空白重畫的實際差異，保留局部失敗及修訂界線','structure':'Visual teardown with controlled sampling and separate redraw example','owner_context':'Earlier B comparatively preferred; current new methods not reviewed','constraints':['one source, zero new image calls','R006 only resampler changes; R007 geometry/color groups reauthored','A02 grip only partly improved; thumb/hidden contact unknown','do not equate render time with full AI authoring cost'],'writer':'root','reviewer':'existing Astra','copy_style':'Muse three-part Threads; FB/Threads/IG one TXT, six PNG; no publication'})
    heading='【2D 精靈圖研究｜像素化與遊戲內驗證-6】';repo='Sprite Lab：https://github.com/cloudhsu/sprite-lab'
    fb=heading+'\n同一張B，再比兩種縮格與原生重畫\n\n作者先前比較偏好B，接下來就固定這張原圖，試兩件不同的事：換縮格方法，或讓AI看著B從空白像素畫布重畫。這輪沒有再呼叫產圖模型，原B的比較偏好也不自動套到新結果。\n\n第一個實驗R006只換取樣器。來源、裁切、39×100前景範圍、128²畫布、色盤、透明門檻和貼圖位置都固定；BOX用區域平均，NEAREST取最近的來源像素。BOX還先逐像素重播，確認與原R005 B/P1基準相同，沒有偷偷換一張較好的底圖。\n\n結果沒有單一贏家。Astra在原生尺寸看，BOX的臉、肩袖與手柄交界比較連續，最近鄰的腰扣和衣襬較醒目，但髮梢與空手指緣較零碎。兩張共有1580個像素不同，其中43個透明度不同；固定眼區的藍色占優點從2到4，這些數字都不能代替看眼神和造型。\n\n第二個實驗R007才是真正從空白畫。AI只把B當視覺參照，用同一色盤，重新安排頭髮、五官、外套、肩臂、手劍和靴子的輪廓與色群，Pillow照整數座標執行。沒有把B的PNG貼在底層，也沒有逐像素抄圖。色塊、明暗、細節與10個圖層都留著，可以從指令重播。\n\n重畫初稿102個操作，藍眼、髮束和腰扣在1倍下比較清楚，持劍手卻像皮膚橫搭在柄頂。Astra指出後，只在指定握柄範圍修一次，實改15像素，區外0變動；最新A02共103個操作。掌與柄的交界部分改善，拳形仍偏方，拇指和被擋住的指掌接觸仍看不清。這個限制也跟著成品保留。\n\n這兩個實驗要分開解讀：R006控制幾何，只換取樣；R007連造型與色群都重新設計，所以不能把它當第三種濾鏡，也不能只憑它有22個可見色、能重播，就說比原B更好。\n\n目前有的是一張來源、兩種取樣、一次原生重畫和一次局改。程式通過透明、邊界與重播檢查，Astra也已覆核，但作者還沒選這輪的方法。工具繪製時間有存，AI觀察和寫指令的完整工時沒有量到，不能拿程式執行秒數去宣布成本勝負。\n\n先把三種結果放在同一頁看原尺寸，再決定值得往哪一支完善。這輪仍只有正面靜態，還沒有擴成四方向動畫。\n\n'+repo
    threads=[
        '1/3 同一張B，最近鄰縮格也沒有全面勝過BOX。\n\nBOX的臉和肩袖較連續，最近鄰的腰扣、衣襬較醒目，髮梢卻更零碎。這輪固定一張來源，只換取樣器。\n\n你會優先保留細節的銳利，還是小圖整體的連續？\n\n'+heading+' · 1/3',
        '2/3 承上：另外讓AI看B，從空白128²重新畫。沒有貼底圖，保留10層、色塊到細節的指令。初稿握柄不清楚，只修指定範圍15像素，最新103操作，區外0變動。\n\n這是重新安排造型的工作流，不是第三個取樣器；本輪0次新產圖。\n\n完整紀錄在 '+repo,
        '3/3 重畫握柄只是部分改善，拳形仍偏方，隱藏指掌接觸看不清。能重播與機械檢查過關，不代表美術已接受。\n\n三種結果都留在同頁比較；一張正面來源、尚未選定新方法，也還沒做四向動畫。 #像素美術\n\n'+repo]
    ig=heading+'\n同一張B，可以換縮格，也可以重新畫。\n\nR006只換BOX／最近鄰，色盤與位置固定。BOX的臉、肩袖較連續，最近鄰的腰扣與衣襬較醒目；這例沒有全面贏家。\n\nR007由AI看B從空白128²重畫，保留10層。握柄修一次15像素，最新103操作，掌柄交界部分改善，仍有方拳與隱藏接觸限制。\n\n本輪0次新產圖，一張來源。原生重畫會改造型，不能當第三個取樣器；作者尚未選這輪的方法，沒有四向動畫。\n\n'+repo+'\n#像素美術 #PixelArt #遊戲開發'
    def card(title,body,p,height=458):return {'title':title,'body':body,'images':[{**row(p),'height':height,'resample':'NEAREST'}]}
    cards=[
        card('同一張B，換取樣或重新畫','左BOX、中最近鄰、右空白畫布重畫A02。本輪0次新產圖；取樣與重畫是不同實驗。',R6/'comparisons/all-methods-A02.png',400),
        card('1 控制縮格，另做原生重畫','R006只換取樣器；R007重新設計幾何與色群。這張是依實際流程繪製的說明圖。',MEDIA/'workflow.png',450),
        card('2 最近鄰較銳，仍有取捨','BOX臉與肩袖較連續；最近鄰腰扣、衣襬較醒目，髮梢與指緣較碎。眼區藍點2→4不是眼神通過。',R6/'comparisons/sampler-pair.png'),
        card('3 真的從空白畫，留下各階段','AI以B為視覺參照安排格點，Pillow執行；色塊→陰影→細節。保留10層，不把匯入PNG當重畫。',R6/'comparisons/native-stages-A02.png',400),
        card('4 握柄失敗，只修一次','半開ROI [45,74,54,82)，改15像素，區外0變動。掌柄交界部分改善；拳形仍方、拇指接觸未知。',MEDIA/'grip-revision.png',350),
        card('5 差異留著，作者再選方法','新版本尚未驗收。一張B來源不能保證全動作；完整AI工時未量測，不拿render時間宣稱更便宜。',R6/'comparisons/baseline-and-redraw-A02.png')]
    sources=[R6/'contract.json',R6/'metrics.json',R6/'RESULTS.md',R6/'reviews/astra-results.json',R6/'amendments/PLACEMENT-20261215-A01.json',R7/'contract.json',R7/'RESULTS.md',R7/'drawing-A02.json',R7/'revision-A02.json',R7/'reviews/astra-A02.json',R7/'checks/A02-qc.json']
    style=json.loads((PUB/'posts/X005/EXAMPLE-A02/story.json').read_bytes())['style_reference']
    story={'lab_id':'pixel','post_id':'X006','number':6,'theme':'2D 精靈圖研究｜像素化與遊戲內驗證','folder':'X006_同一張B_換縮格或從空白重畫','title':'同一張B，再比兩種縮格與原生重畫','sources':[row(p)for p in sources]+[row(OUT/'writing-brief.json')],'style_reference':style,'artifact_review_label':'文稿作者尚未驗收','facebook':fb,'threads':threads,'instagram':ig,'cards':cards,'editorial':{'claims':['R006 single resampler factor','R007 semantic geometry redesigned','one source, zero new image calls','grip partly improved, final art unreviewed'],'source_checks':'Actual frozen contracts/PNGs/metrics/ROI delta and existing Astra reviews; no end-to-end cost or full-animation claim'}}
    put(OUT/'story.json',story);put(OUT/'media-receipt.json',{'new_image_calls':0,'media':[row(p)for p in sorted(MEDIA.glob('*.png'))],'purpose':'procedural workflow diagram and crop diagnostic from actual retained art','tool':row(Path(__file__))});print('X006 story/media prepared; 0 image calls')


if __name__=='__main__':main()
