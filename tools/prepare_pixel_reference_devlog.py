"""X009 real reference-source comparison; all new character views await owner review."""
from pathlib import Path
import json,sys
from PIL import Image,ImageDraw
import build_followup_devlogs_20261215 as b
ROOT=Path(__file__).resolve().parents[1];APP=ROOT/'sprite-pixel-lab';BASE=APP/'research/experiments/R013';POST=APP/'research/publications/PIXEL-SERIES/posts/X009/REFERENCE-A01'
sys.path.insert(0,str(APP/'tools'))
from finish_reference_trial import board
def row(p):return {'path':p.relative_to(ROOT).as_posix(),'sha256':b.sha(p)}
def im(p,h=430):return {**row(p),'height':h,'resample':'NEAREST'}

def main():
    if POST.exists():raise ValueError('New draft only')
    data=json.loads((BASE/'analysis-index.json').read_bytes());samples=data['samples'];stats=data['statistics'];byid={s['sample_id']:s for s in samples}
    if len(samples)!=4:raise ValueError('Four real samples required')
    POST.mkdir(parents=True);media=POST/'media';media.mkdir()
    order=['ORIGINAL-A01','ACCEPTED-B01','ORIGINAL-A02','ACCEPTED-B02'];labels=['原參照1／待驗收','B參照1／待驗收','原參照2／待驗收','B參照2／待驗收']
    board(media/'four-BOX.png',[(label,ROOT/byid[key]['BOX_path'])for label,key in zip(labels,order)])
    board(media/'input-references.png',[('原角色圖／參照',BASE/'inputs/original.png'),('已接受B圖／參照',BASE/'inputs/accepted.png')])
    for n in [1,2]:
        board(media/f'pair-{n}.png',[(f'原參照{n}／BOX',ROOT/byid[f'ORIGINAL-A{n:02}']['BOX_path']),(f'B參照{n}／BOX',ROOT/byid[f'ACCEPTED-B{n:02}']['BOX_path'])])
    board(media/'four-raw.png',[(label,ROOT/byid[key]['raw_path'])for label,key in zip(labels,order)])
    flow=Image.new('RGB',(960,440),'#eee9df');d=ImageDraw.Draw(flow)
    for i,(title,body)in enumerate([('固定提示詞','每次1張參照\n正面／右手持劍'),('只換參照內容','原角色圖或已接受B\n每種各2張'),('原Luna產圖技能','原圖保留、逐次計時\n內建工具／非API'),('同BOX後製','固定色盤／透明規則\n新原圖及小圖待驗收')]):
        y=8+i*106;d.rounded_rectangle((8,y,952,y+96),radius=10,outline='#78928b',width=2)
        d.text((25,y+24),title,font=b.font(28),fill='#203c42');d.multiline_text((420,y+10),body,font=b.font(26),fill='#203c42',spacing=6)
    flow.save(media/'workflow.png')
    theme=json.loads((APP/'devlogs/series.json').read_bytes())['theme'];head=f'【{theme}-9】'
    seconds=[byid[key]['image_tool_elapsed_ms']/1000 for key in order];time_text='、'.join(f'{v:.3f}'for v in seconds)
    copies=sum(s['raw_pixel_equal_accepted_B']for s in samples)
    facebook=f'''{head}
用已接受的B作參照，能保住造型嗎？

上一輪作者指出重產1的頭髮、鞋子、手不行。局部診斷看到原圖造型已不同，BOX之後細線又合併。這輪先固定後製，只換提供給模型的參照圖片。

一邊用原本的角色身份圖，另一邊用已接受的B像素風正面圖。兩邊都用原B那份提示詞，每次一張參照，要求同一個正面自然站姿、解剖右手持劍、左手空垂。提示詞中的參照角色仍是IDENTITY ONLY，沒有只替某組加更強的風格指令。

每種參照各兩張。這次原Luna直接依imagegen技能用內建產圖；API額度狀態依使用者告知，本輪沒有走API。底層影像模型沒有公開，所以仍記UNKNOWN，不從角色名稱推測模型版本。

第一張原角色參照圖沿用R012已核實的原圖，後面在R013新增三次呼叫；兩個批次的來源與時間都明列。前置環境或收存格式問題另留失敗紀錄，這張控制圖沒有因記錄問題再產一次。合併得到四張原圖，再各套同BOX、同固定色盤、同透明規則，沒有局部修圖。

四次工具等待時間依序是{time_text}秒。R013本身新呼叫3次，另借用既有原圖1張；四張BOX是衍生結果，不多算四次生成。逐像素檢查有{copies}張raw與參考B相同，這個數字只描述靜態副本，不代表新姿勢或動畫能成功。

機械檢查有{stats['mechanical_BOX_files_passed']}/4張BOX通過，裁切檢查器旗標{stats['shared_checker_flags']}次、錯誤{stats['shared_checker_errors']}次。原圖、成品、參照來源與Astra意見都留在同一頁，作者尚未驗收這八個原圖／BOX畫面。「已接受B」說的是參照圖，沒有讓右側新輸出自動通過。

這次只比較兩張參照圖片的內容。B同時多了像素風、正面站姿和造型資訊，所以即使看起來較接近，也不能單獨歸功於風格。每組只有2張，seed和底層模型版本未知，也不能用這樣的小樣本估量產成功率。

下一步仍先看頭髮、鞋子和握持，再由作者分開判斷原圖與BOX。先選定值得完善的正面流程，再往四方向與完整動作走。

Sprite Lab：https://github.com/cloudhsu/sprite-lab'''
    threads=[f'''1/3 把已接受的B當參照，新圖會比較像嗎？

這次提示詞與BOX配方固定，只換原角色圖或B圖，每種各2張。已接受的是參照來源；新原圖和小圖仍待作者驗收。

你會先看髮形是否保住，還是握劍和鞋子的完成度？

{head} · 1/3''',
    f'''2/3 原Luna直接呼叫產圖技能，這輪用內建工具，沒有走API。借用1張已核實控制圖，再新產3張，四張都保留raw及同BOX輸出。

四次等待時間：{time_text}秒；後製另記。模型沒公開的名稱與seed保留UNKNOWN。

Sprite Lab：https://github.com/cloudhsu/sprite-lab''',
    '''3/3 B參照同時帶有像素風、站姿和造型資訊，這次沒有把它們拆開；每組2張也不夠估長期成功率。

先看原圖，再看BOX。機械檢查或沿用好參照，都不能替作者接受新成品；正面工作流定案後才擴方向。 #像素美術

Sprite Lab：https://github.com/cloudhsu/sprite-lab''']
    cards=[
      {'title':'只換參照，兩種來源各兩張','body':'四張BOX均待作者驗收。第一張原角色參照沿用R012控制圖，其餘三張是R013新產；圖卡為縮覽。','images':[im(media/'four-BOX.png',390)]},
      {'title':'1 參照來源，才是這輪改動','body':'左原角色身份圖，右已接受的B原圖。兩組都用同一提示詞；B的畫風、姿勢與造型資訊是一起帶入，不能拆成單一風格效果。','images':[im(media/'input-references.png',430)]},
      {'title':'2 第1組，原圖與BOX都留下','body':f'左原參照1為沿用R012，{seconds[0]:.3f}秒；右B參照1新產，{seconds[1]:.3f}秒。圖中均是BOX，新成品待驗收。','images':[im(media/'pair-1.png')]},
      {'title':'3 第2組，再看組內變異','body':f'兩張都是R013新產，等待{seconds[2]:.3f}／{seconds[3]:.3f}秒。每種來源只有2張，不能推量產穩定或全動作成功。','images':[im(media/'pair-2.png')]},
      {'title':'4 先看原圖，不只看小圖','body':f'四張raw中，{copies}張逐像素等於參考B。八個raw／BOX畫面都尚未由作者驗收；靜態參照重現不代表跨姿勢。','images':[im(media/'four-raw.png',390)]},
      {'title':'5 Luna技能產圖，同BOX後製','body':'依實際流程繪製的說明圖。API與Luna路徑分開計數；本輪使用原Luna／內建工具，沒有局部修圖或方向擴展。','images':[im(media/'workflow.png',430)]}
    ]
    sources=[BASE/'contract.json',BASE/'analysis-index.json',BASE/'statistics.json',BASE/'RESULTS.md',BASE/'reviews/astra-results.json',APP/'research/reviews/OWNER-20261216-01/decision.json']
    muse=ROOT/'sprite-layer-lab/devlogs/L026_持劍手與劍柄軸線要分開檢查/threads-rewrite-20261214.md'
    story={'lab_id':'pixel','post_id':'X009','number':9,'theme':theme,'folder':'X009_用已接受的B作參照_能保住造型嗎','title':'用已接受的B作參照，能保住造型嗎？','sources':[row(p)for p in sources],'style_reference':{'authority':'USER_SELECTED_MUSE_REWRITE','source':row(muse),'adopted':'Three parts: finding/question, method, limits and one topic hashtag.'},'artifact_review_label':'文稿作者尚未驗收','facebook':facebook,'threads':threads,'instagram':f'{head}\n只換參照，原角色圖與已接受B圖，各產兩張。\n\n同提示詞、同BOX／色盤，原Luna依技能使用內建產圖。借用1張已核實控制圖，新增3次呼叫；四張raw與四張BOX分開看。\n\n新成品均待作者驗收。n=2／組，參照同時改變畫風、姿勢與造型資訊；這是正面比較，尚未擴其他方向。\n\nSprite Lab：https://github.com/cloudhsu/sprite-lab\n#像素美術 #PixelArt #遊戲開發','cards':cards}
    b.preserve(POST/'story.json',(json.dumps(story,ensure_ascii=False,indent=2)+'\n').encode('utf-8'));b.build(POST/'story.json')

if __name__=='__main__':main()
