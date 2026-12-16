"""X008 from real R010 diagnostics; one TXT + six PNG, no generation."""
from pathlib import Path
import json
from PIL import Image,ImageDraw
import build_followup_devlogs_20261215 as b

ROOT=Path(__file__).resolve().parents[1];APP=ROOT/'sprite-pixel-lab';R10=APP/'research/experiments/R010';POST=APP/'research/publications/PIXEL-SERIES/posts/X008/DIAGNOSIS-A01'
def row(p):return {'path':p.relative_to(ROOT).as_posix(),'sha256':b.sha(p)}
def im(p,h=440):return {**row(p),'height':h,'resample':'NEAREST'}

def main():
    if POST.exists():raise ValueError('New draft only')
    POST.mkdir(parents=True);media=POST/'media';media.mkdir()
    flow=Image.new('RGB',(960,450),'#eee9df');d=ImageDraw.Draw(flow)
    for i,(title,detail)in enumerate([('已看到的問題','重產1的BOX不接受\n原因：頭髮、鞋子、手'),('回到原圖','看髮束、掌緣、靴面\n差異是否已存在'),('再看縮格','同部位raw／BOX對照\n記下細線與色群變化'),('下一輪只改一項','先測參照內容\n原圖與BOX分開驗收')]):
        y=10+i*110;d.rounded_rectangle((8,y,952,y+98),radius=10,outline='#78928b',width=2)
        d.text((24,y+25),title,font=b.font(28),fill='#203c42');d.multiline_text((420,y+12),detail,font=b.font(26),fill='#203c42',spacing=6)
    flow.save(media/'diagnostic-workflow.png')
    theme=json.loads((APP/'devlogs/series.json').read_bytes())['theme'];head=f'【{theme}-8】'
    facebook=f'''{head}
頭髮、鞋子、手不行，先查原圖還是縮格

作者看R009重產1的BOX，回覆：「左圖可接受,右圖頭髮,鞋子,手不行。」這次先把這個判斷綁到那張成品，回到同部位的原圖找差異，沒有直接修手或重畫一張蓋過它。

R010圈了四個範圍：頭髮、持劍手、空手、鞋子與靴下段。兩張既有原圖、兩張既有BOX，各裁出四個部位，保留16張原尺寸局部和6張診斷板。這輪0次新產圖，也沒有改原人物像素。

原圖裁切不是把兩張人物拉成同樣形狀。先從各自既有的裁切、縮圖尺寸和貼圖座標，回推對應的原圖範圍；只取矩形，不扭曲、不移動零件。圈選範圍包含腕甲、劍柄或背景脈絡，也不是精準部件分割。

AI觀察到，兩張原圖的髮束分線、掌邊凹口、指側暗線與靴面高光本來就不同；BOX之後，部分髮線與手指細線又合成少數像素。這讓問題更具體，但還不能說作者不喜歡的造型，全是模型或全是縮格造成。

接受範圍也要說清楚：原B原圖與BOX早已獲作者接受；重產1只有BOX被否決，原圖尚未驗收。把原B切成四個局部，也不會多出四次美術接受。Astra已覆核來源與裁切，16張局部逐像素等於各自父圖的指定矩形，這只證明我們確實在看原來的圖。

沒有由「手不行」自行改寫成換手、拇指反向或左右腳錯誤。那些需要另外看得清楚的證據，這次就保留未知。

下一輪先固定後製，改參照內容，再讓原圖和BOX分開接受判斷。若後續原圖可接受、縮格卻不行，才值得固定那張原圖，單獨研究減色、取樣或局部色群。先把正面工作流看明白，再擴其他方向。

Sprite Lab：https://github.com/cloudhsu/sprite-lab'''
    threads=[f'''1/3 頭髮、鞋子、手不行，先別急著再畫一張。

回看同部位，髮束、掌緣和靴面在原圖已不同，縮成BOX後又少了一些細線。這次先留下局部對照，還不能把原因全算給某一步。

你會先看原圖造型，還是先調縮格方法？

{head} · 1/3''',
    '''2/3 用頭髮、持劍手、空手、鞋子四個範圍，從既有兩張raw和兩張BOX裁出16張原尺寸局部，0次新產圖、0人物修圖。

原圖範圍依各自歷史座標回推；沒有把零件扭成同形狀，也沒有用圈選矩形冒充部件mask。六張診斷板和座標都保留。

Sprite Lab：https://github.com/cloudhsu/sprite-lab''',
    '''3/3 原B原圖與BOX已接受；重產1只有BOX被否決，其raw仍待驗收。裁切讀回過關，不會替這一步作美術決定。

「手不行」也沒有被自動改寫成左右手錯。先保留看得見的差異和仍未知的原因，下一輪只改一項。 #像素美術

Sprite Lab：https://github.com/cloudhsu/sprite-lab''']
    cards=[
      {'title':'頭髮、鞋子、手不行，先找差異','body':'左原B／BOX已接受，右重產1／BOX被否決。四個框只標觀察範圍；這輪0新產圖、0人物像素修改。','images':[im(R10/'boards/box-roi-overview.png',480)]},
      {'title':'1 髮束在原圖就已不同','body':'依序為原B raw／BOX、重產1 raw／BOX。原圖與BOX顯示倍率不同；細髮線在縮格後合併，但尚不能推定作者不喜歡的原因。','images':[im(R10/'boards/hair-raw-box.png',450)]},
      {'title':'2 持劍手，保留握柄脈絡','body':'看的是掌邊、腕甲、劍柄與護手的交界。這個矩形不是精準手掌mask，也沒有據此宣稱哪邊是解剖錯誤。','images':[im(R10/'boards/weapon-hand-raw-box.png',450)]},
      {'title':'3 空手，細線不等於判決','body':'指側暗線與輪廓在raw已有差異，BOX又合併部分色群。沒有把作者的「手不行」自行推成換手。','images':[im(R10/'boards/empty-hand-raw-box-A01.png',450)]},
      {'title':'4 鞋面高光與鞋筒也變了','body':'原B的raw與BOX已接受；重產1 raw仍未驗收。鞋筒橫帶、亮塊與鞋尖差異要逐階段看，不能把原圖直接拉成相同幾何。','images':[im(R10/'boards/shoes-raw-box.png',450)]},
      {'title':'5 先定位，再選單一變因','body':'依實際流程繪製的說明圖。16張裁切均與來源矩形逐像素相同，只證明來源正確；不代表知道美術失敗的全部原因。','images':[im(media/'diagnostic-workflow.png',440)]}
    ]
    source_paths=[APP/'research/reviews/OWNER-20261216-01/decision.json',R10/'contract.json',R10/'RESULTS.md',R10/'RESULTS-AMENDMENT-A02.md',R10/'amendments/OWNER-SCOPE-A03.json',R10/'statistics.json',R10/'reviews/astra-results.json']
    muse=ROOT/'sprite-layer-lab/devlogs/L026_持劍手與劍柄軸線要分開檢查/threads-rewrite-20261214.md'
    story={'lab_id':'pixel','post_id':'X008','number':8,'theme':theme,'folder':'X008_頭髮鞋子手不行_先查原圖還是縮格','title':'頭髮、鞋子、手不行，先查原圖還是縮格','sources':[row(p)for p in source_paths],'style_reference':{'authority':'USER_SELECTED_MUSE_REWRITE','source':row(muse),'adopted':'Three parts: finding/question, concrete method, limits and one topic hashtag.'},'artifact_review_label':'文稿作者尚未驗收','facebook':facebook,'threads':threads,'instagram':f'{head}\n頭髮、鞋子、手不行，先看問題在哪一步。\n\n四個圈選範圍、16張既有raw／BOX裁切、6張診斷板；0新產圖、0人物修圖。髮束、掌緣與靴面在原圖已不同，縮格後細線又合併。\n\n原B raw與BOX已接受；重產1只有BOX被否決。來源讀回正確不等於找到了全部原因，也不自動判左右手錯。先把正面流程看清楚，再擴其他方向。\n\nSprite Lab：https://github.com/cloudhsu/sprite-lab\n#像素美術 #PixelArt #遊戲開發','cards':cards}
    b.preserve(POST/'story.json',(json.dumps(story,ensure_ascii=False,indent=2)+'\n').encode('utf-8'));b.build(POST/'story.json')

if __name__=='__main__':main()
