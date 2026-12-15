"""Build X007 from actual accepted, failed and repeated trial artifacts only."""
from pathlib import Path
import json
import sys
from PIL import Image, ImageDraw
import build_followup_devlogs_20261215 as builder

ROOT=Path(__file__).resolve().parents[1]
APP=ROOT/'sprite-pixel-lab'
BASE=APP/'research/experiments/R009'
POST=APP/'research/publications/PIXEL-SERIES/posts/X007/REPEAT-A01'
sys.path.insert(0,str(APP/'tools'))
from finish_reference_trial import board


def row(path): return {'path':path.relative_to(ROOT).as_posix(),'sha256':builder.sha(path)}
def image(path,height=420): return {**row(path),'height':height,'resample':'NEAREST'}


def main():
    if POST.exists(): raise ValueError('New draft only; preserve author edits')
    meta=json.loads((BASE/'statistics.json').read_bytes())
    if meta['image_calls']!=2: raise ValueError('Two real repeat trials required')
    POST.mkdir(parents=True)
    media=POST/'media';media.mkdir()
    accepted=APP/'research/experiments/R006/BOX/final.png'
    candidates=[BASE/'processed'/r['job_id']/'final.png' for r in meta['rows']]
    board(media/'three-BOX.png',[('原B：作者接受',accepted),('重產1：待驗收',candidates[0]),('重產2：待驗收',candidates[1])])
    board(media/'sampler-decision.png',[('BOX：作者接受',accepted),('最近鄰：不接受',APP/'research/experiments/R006/NEAREST/final.png')])
    board(media/'redraw-decision.png',[('BOX：作者接受',accepted),('AI重畫：不採用',APP/'research/experiments/R007/A02/final.png')])
    board(media/'repeat-01.png',[('原B／BOX',accepted),('重產1／BOX待驗收',candidates[0])])
    board(media/'repeat-02.png',[('原B／BOX',accepted),('重產2／BOX待驗收',candidates[1])])
    flow=Image.new('RGB',(960,460),'#eee9df');draw=ImageDraw.Draw(flow)
    for i,(title,body) in enumerate([
        ('R008：停止','1次呼叫，Style偏離\n0個有效B樣本'),
        ('R009：讀檔再產','同封包／單次領取\n2次獨立生成'),
        ('BOX後製','同色盤與規則\n不加局部修圖'),
        ('分開判斷','原圖與小圖各自看\n新候選待作者驗收'),
    ]):
        y=15+i*110;draw.rounded_rectangle((10,y,950,y+96),radius=12,outline='#73908a',width=2)
        draw.text((28,y+20),title,font=builder.font(30),fill='#203c42')
        draw.multiline_text((410,y+12),body,font=builder.font(26),fill='#203c42',spacing=6)
    flow.save(media/'verified-workflow.png')
    seconds=[r['image_tool_elapsed_ms']/1000 for r in meta['rows']]
    theme=json.loads((APP/'devlogs/series.json').read_bytes())['theme'];heading=f'【{theme}-7】'
    facebook=f'''{heading}
選到一張B之後，同提示詞能再畫出來嗎？

作者看完前幾輪，確認B原圖與BOX轉換可以，最近鄰與AI看圖從空白重畫都不採用。這次先把判斷綁到實際圖檔，失敗稿和原來的AI意見都留下，不把「程式能重播」當成「畫得好」。

接著要回答另一個問題：可接受的是這一張圖，還是一條比較穩定的工作流？所以先不擴方向，用原B的同一份提示詞、身份參照與工具路徑，再產兩次。每張都保留模型原圖，再套相同BOX、固定色盤與透明規則，沒有加局部修圖。

中間先踩到一次執行錯誤。R008實際呼叫把像素風Style改成普通插畫，收存時的精確腳本核對攔下了這件事。這次花了1次呼叫、36.591秒，回圖仍保存，但有效B樣本是0；整批停止，第二張沒繼續。它不能混入同條件對照，也不能算模型畫不好。

R009改為直接讀取已審查的JSON封包，核對同一份位元組、實驗編號與一次領取紀錄後，才交給模型。兩次有效產圖分別{seconds[0]:.3f}秒、{seconds[1]:.3f}秒。原圖、BOX成品、座標、色盤、檢查與耗時都在同一頁，能選重產1或2，再分開看原圖及小圖。

這輪新候選仍待作者驗收。兩次生成只是小規模重產觀察；seed和底層影像模型版本不可取得，不能說已鎖定模型，也不能用兩張圖估長期成功率。原圖生成耗時與BOX處理時間分開記，未量到的AI規劃工時不補成假數字。

現在先比較完正面產圖與工作流，定案後才做其他方向。對我來說，這輪新增的經驗不只是再拿兩張圖來看，而是先證明：我們比較的，真的是預先說好的條件。

Sprite Lab：https://github.com/cloudhsu/sprite-lab'''
    threads=[f'''1/3 一張像素圖可以，不代表同提示詞再產也穩。

作者接受B原圖與BOX，最近鄰與AI重畫不採用。接下來先固定正面重產兩次，原圖和BOX成品分開看，暫不擴方向。

你會先選一張最好看的，還是先確認這條流程能不能再做一次？

{heading} · 1/3''',
    f'''2/3 重產前先遇到執行偏差：R008實送的Style變成普通插畫。核對攔下後，1次呼叫仍保留，但0個有效B樣本，沒有硬算進比較。

R009改成直接讀已核對的檔案封包，兩次產圖{seconds[0]:.3f}秒／{seconds[1]:.3f}秒，再套同一BOX規則，沒有局部修圖。

Sprite Lab：https://github.com/cloudhsu/sprite-lab''',
    '''3/3 新圖還沒經作者驗收；程式檢查通過，也不能代替這一步。

只有2張重產圖，底層模型版本和seed未知，先不宣稱成功率或量產穩定。把失敗、條件與原圖保留下來，下次才知道改進從哪裡開始。 #像素美術

Sprite Lab：https://github.com/cloudhsu/sprite-lab''']
    cards=[
      {'title':'選到一張B，還要測能否重產','body':'左為作者接受的原B／BOX，右兩張為新重產／BOX，作者尚未驗收。圖卡供縮覽，原尺寸到網頁看。','images':[image(media/'three-BOX.png',380)]},
      {'title':'1 作者選BOX，不選最近鄰','body':'同一張B只改取樣器。原圖、兩種轉換與作者判斷一起保留，不用機械通過代替美術選擇。','images':[image(media/'sampler-decision.png')]},
      {'title':'2 AI看B重畫，也被否決','body':'這是重新設計格點與造型，不是另一個縮格濾鏡。保留A01／A02與10層，停止目前這條重畫路線。','images':[image(media/'redraw-decision.png')]},
      {'title':'3 重產1，原圖與小圖分開驗','body':f'本次生成{seconds[0]:.3f}秒；同BOX與色盤，0局部修圖。右側新候選尚未經作者驗收。','images':[image(media/'repeat-01.png')]},
      {'title':'4 重產2，不繼承原B的接受','body':f'本次生成{seconds[1]:.3f}秒；與重產1是獨立呼叫。n=2、seed和底層模型版本未知，不能推長期成功率。','images':[image(media/'repeat-02.png')]},
      {'title':'5 先確定跑的是同一份提示詞','body':'依實際流程繪製的說明圖：R008執行偏差停止；R009讀檔核對、2次生成及同規則後製。新圖待作者驗收。','images':[image(media/'verified-workflow.png',430)]},
    ]
    sources=[APP/'research/reviews/OWNER-20261215-02/decision.json',APP/'research/experiments/R008/RESULTS.md',APP/'research/experiments/R008/statistics.json',BASE/'contract.json',BASE/'statistics.json',BASE/'RESULTS.md',BASE/'reviews/astra-results.json']
    muse=APP.parent/'sprite-layer-lab/devlogs/L026_持劍手與劍柄軸線要分開檢查/threads-rewrite-20261214.md'
    story={'lab_id':'pixel','post_id':'X007','number':7,'theme':theme,'folder':'X007_選到一張B之後_同提示詞能重產嗎','title':'選到一張B之後，同提示詞能再畫出來嗎？','sources':[row(p) for p in sources],
        'style_reference':{'authority':'USER_SELECTED_MUSE_REWRITE','source':row(muse),'adopted':'三段：發現／具體問題；方法；限制與單一hashtag。'},
        'artifact_review_label':'文稿作者尚未驗收','facebook':facebook,'threads':threads,
        'instagram':f'{heading}\n選到一張B之後，再測兩次同請求。\n\n原B與BOX已獲接受；最近鄰、AI重畫保留失敗。R008提示詞執行偏差被攔下，不算有效B樣本。R009直接讀核准封包，2次原圖各套同一BOX，沒有局部修圖。\n\n兩張新圖仍待作者驗收，n=2不能代表量產穩定；先比較完正面工作流，再做其他方向。\n\nSprite Lab：https://github.com/cloudhsu/sprite-lab\n#像素美術 #PixelArt #遊戲開發','cards':cards}
    builder.preserve(POST/'story.json',(json.dumps(story,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
    builder.build(POST/'story.json')


if __name__=='__main__': main()
