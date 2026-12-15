"""Bounded real-case draft; all narrative sources and actual preview hashes retained."""
from pathlib import Path
import hashlib
import json
ROOT=Path(__file__).resolve().parents[2]
APP=ROOT/'sprite-pixel-lab';RUN=APP/'research/experiments/R001'
DEST=APP/'research/publications/PIXEL-SERIES/posts/X001/DRAFT-A01'


def row(path,**extra):
    return {'path':path.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),**extra}


def main():
    DEST.mkdir(parents=True,exist_ok=False)
    theme='2D 精靈圖研究｜像素化與遊戲內驗證';heading=f'【{theme}-1】'
    story={'lab_id':'pixel','post_id':'X001','number':1,'theme':theme,
        'title':'縮成像素後，衣服的層次去哪了','folder':'X001_縮成像素後_衣服的層次去哪了',
        'editorial':{'mode':'new public draft','audience':'把AI角色素材放入小型2D遊戲的開發者',
                     'promise':'固定縮圖濾鏡對照實際發現色盤限制，不能把縮圖當完成像素美術',
                     'structure':'visual teardown with bounded next experiment',
                     'observed':['16 derived frames, 0 AI calls','same palette and transparency gates',
                                 'dark clothing tonal detail reduced','native same-background once rendering'],
                     'not_run':['custom palette comparison','interactive device gameplay','owner aesthetic acceptance']},
        'sources':[row(RUN/n) for n in ['contract.json','result.json','RESULTS.md','AMENDMENT-A02.md','checks/mechanical-A02.json','native-A02/receipt.json']],
        'style_reference':{'authority':'USER_SELECTED_MUSE_REWRITE','source':row(ROOT/'sprite-layer-lab/research/publications/LAYER-SERIES/posts/L026/threads-rewrite-20261214.md'),
                           'adopted':'Hook first; reply two method and repository; reply three limits and one hashtag.'},
        'facebook':heading+'\n縮成像素後，衣服的層次去哪了\n\n'
            '這次先不請 AI 多畫人物，而是把既有的揮劍動畫放進 Pyxel，看看縮成小尺寸後，還剩下哪些動作線索。Pyxel 是 Python 的復古遊戲引擎，跟雲端產圖服務 PixelLab 是不同工具。\n\n'
            '我請 AI 協助固定同一段西向攻擊：八次曝光、同一個畫布、同一套時間，只比較兩種縮圖濾鏡。原來的418×418整格一起縮到128×128，沒有為了看起來穩，就把每格人物重新置中。\n\n'
            '結果先暴露的是色盤。兩組都保留了大致的舉劍、前踏和揮砍，但深色衣服變成接近的深藍色塊，原本的層次少了很多。換一種縮圖濾鏡，也不會自動補回色盤沒有的顏色。這輪還沒有足夠依據說哪種濾鏡全面較好。\n\n'
            '透明也要另外處理。這次把16色中的第0色留給透明，可見部分只能用其餘15色。如果讓深色外套也映到透明索引，角色就會破洞。所以除了看PNG有沒有alpha，我也檢查寫出的索引和實際透明像素。\n\n'
            '原生播放保留了每格不同的停留時間，一次攻擊745毫秒，到最後一格停止；同時在深底、淺底各留一組兩候選同底畫面。原始素材本來就有的落位變化仍在，畫上地面線沒有讓它自動正確。\n\n'
            '這輪只有16張衍生格，沒有新增AI產圖，也不是完成了新的八方向動畫。原生headless渲染跑過了，互動遊戲、碰撞和美術驗收還沒完成。接下來想先只換角色專用色盤，看看能不能找回衣物層次，再談更小尺寸。\n\n'
            'Sprite Lab：https://github.com/cloudhsu/sprite-lab',
        'threads':[
            '1/3 把角色縮成像素，先不見的可能是衣服層次。\n\n這次我把同一段揮劍動畫固定縮到128×128，比較兩種濾鏡。動作還認得出來，深色衣服卻擠成接近的深藍塊。問題不只在縮圖，還有色盤。\n\n你做小尺寸角色時，會先縮圖，還是先為角色挑色盤？\n\n'+heading+' · 1/3',
            '2/3 承上：這輪用Pyxel做原生顯示，兩組固定整張畫布、八次曝光與745ms時序，只換縮圖濾鏡。16色中的索引0留透明，所以只有15個可見色；也沒有逐格重新置中消掉原素材的位移。\n\nSprite Lab：https://github.com/cloudhsu/sprite-lab',
            '3/3 這是插畫的像素化轉換，沒有新AI產圖，還不是原生像素美術完成稿。16張衍生格通過索引與透明檢查，不代表掌指、接地和遊戲表現都過關。下一輪先只換角色色盤，互動實機與美術驗收仍待做。 #精靈圖'],
        'cards':[
            {'title':'縮成像素後，衣服的層次去哪了','body':'同一個W向揮劍，固定128²。這輪只換縮圖濾鏡，沒有新增AI產圖。','images':[row(RUN/'native-A02/light-F05.png',height=450,resample='NEAREST')]},
            {'title':'原插畫縮覽，和兩組像素轉換','body':'第一列Source是原插畫縮覽；下兩列A/B使用同一色盤。深色衣服層次都減少，不能只靠換濾鏡解決。','images':[row(RUN/'contact-light.png',height=430,resample='NEAREST')]},
            {'title':'透明不能順便吃掉深色外套','body':'索引0只留透明，其餘15色才畫角色。逐格檢查真正寫出的PNG，不只看檔案宣告有alpha。','images':[row(RUN/'native-A02/dark-F01.png',height=430,resample='NEAREST')]},
            {'title':'先把畫布與時間固定','body':'418²整格縮128² → 同色盤／alpha門檻 → 兩底比較 → Pyxel原生播放。一次745ms到F08停，不逐格置中。','images':[row(RUN/'native-A02/light-F03.png',height=400,resample='NEAREST')]},
            {'title':'16張通過，不等於16張可用美術','body':'16張衍生PNG的索引、透明與hash檢查通過。只有7份獨特來源；F08重用F01。接地與隱藏握持未因此通過。','images':[row(RUN/'native-A02/light-F04.png',height=380,resample='NEAREST')]},
            {'title':'下一輪，先只換角色色盤','body':'本輪沒有選全面贏家。先固定尺寸與濾鏡，對照角色專用色盤；互動遊戲、碰撞與作者美術驗收還沒做。','images':[row(RUN/'native-A02/dark-F06.png',height=430,resample='NEAREST')]}
        ]}
    (DEST/'story.json').write_text(json.dumps(story,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(str(DEST/'story.json'))


if __name__=='__main__':main()
