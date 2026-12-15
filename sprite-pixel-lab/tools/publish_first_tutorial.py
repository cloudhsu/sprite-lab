"""Owner-directed numbering change; archives original article bytes before building new drafts."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[2];APP=ROOT/'sprite-pixel-lab';PRIVATE=APP/'research/publications/PIXEL-SERIES'
sys.path.insert(0,str(ROOT/'tools'))
from build_followup_devlogs_20261215 import build
from devlog_series import parse_copy

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def row(p,**extra):return {'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),**extra}
def save(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.open('x',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,indent=2)+'\n')

def main():
    series_path=APP/'devlogs/series.json';series=json.loads(series_path.read_bytes());ledger=json.loads((PRIVATE/'publication-status.json').read_bytes())
    if ledger['events'] or len(series['entries'])!=1 or series['entries'][0]['post_id']!='X001':
        raise ValueError('Renumber only the one unpublished existing draft')
    entry=series['entries'][0];old_public=APP/'devlogs'/entry['path'];old_meta=PRIVATE/'posts/X001'
    if old_public.parent!=(APP/'devlogs') or old_public.is_symlink() or old_meta.is_symlink():raise ValueError('Unexpected archive source')
    old_story=json.loads((old_meta/'DRAFT-A02/story.json').read_bytes());facebook,threads=parse_copy((old_public/'發文內容.txt').read_bytes())
    receipt=json.loads((old_meta/'DRAFT-A02/build-receipt.json').read_bytes())
    # Current text is authoritative; a manually edited image cannot be silently rerendered.
    for item in receipt['artifacts']:
        if item['path'].endswith('.png') and sha(ROOT/item['path'])!=item['sha256']:raise ValueError('Author-edited card requires a scoped numbering edit')
    history=PRIVATE/'history/RENUMBER-20261215'
    if history.exists() or (PRIVATE/'posts/X002').exists():raise FileExistsError('Renumber destination already exists')
    history.mkdir(parents=True);before=[]
    for kind,folder in [('public',old_public),('metadata',old_meta)]:
        before.extend({'kind':kind,'original_path':p.relative_to(ROOT).as_posix(),'relative':p.relative_to(folder).as_posix(),'sha256':sha(p)} for p in folder.rglob('*') if p.is_file())
    (history/'series-before.json').write_bytes(series_path.read_bytes())
    old_public.rename(history/'public-X001');old_meta.rename(history/'metadata-X001')
    for item in before:
        p=history/('public-X001' if item['kind']=='public' else 'metadata-X001')/item['relative']
        if sha(p)!=item['sha256']:raise ValueError('Archive bytes changed')
        item['archive_path']=p.relative_to(ROOT).as_posix()
    save(history/'before-and-archive.json',{'reason':'Owner requested how-to tutorial first; existing draft moves to number two','files':before,'old_was_unpublished':True})
    old_heading='【'+series['theme']+'-1】';new_heading='【'+series['theme']+'-2】'
    old_story.update(post_id='X002',number=2,folder='X002_縮成像素後_衣服的層次去哪了',
        facebook=facebook.replace(old_heading,new_heading),threads=[t.replace(old_heading,new_heading) for t in threads])
    path=PRIVATE/'posts/X002/RENUMBER-A01/story.json';save(path,old_story)
    series['entries'][0]={'post_id':'X002','path':old_story['folder'],'metadata':'sprite-pixel-lab/research/publications/PIXEL-SERIES/posts/X002/post.json'}
    series_path.write_text(json.dumps(series,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    build(path)
    theme=series['theme'];heading=f'【{theme}-1】';run=APP/'research/experiments/R002';q=APP/'research/experiments/R003';boards=run/'comparisons'
    muse=next((ROOT/'sprite-layer-lab/devlogs').glob('L026_*/threads-rewrite-20261214.md'))
    story={'lab_id':'pixel','post_id':'X001','number':1,'theme':theme,'folder':'X001_AI怎麼用像素工具畫出角色','title':'AI怎麼用像素工具畫出角色：從格點到一般版與Q版',
      'sources':[row(run/'RESULTS.md'),row(q/'RESULTS.md'),row(run/'revision-A02.json'),row(q/'revision-A02.json'),row(run/'checks/mechanical.json'),row(run/'checks/shared-qc.json'),row(q/'checks/shared-qc.json')],
      'style_reference':{'authority':'USER_SELECTED_MUSE_REWRITE','source':row(muse),'source_commit':'0241947e',
          'adopted':'First-part hook + concrete finding + question; method and repository in reply two; limits and single hashtag in reply three.'},
      'editorial':{'audience':'想讓AI幫忙製作2D角色素材的開發者','promise':'具體展示AI如何透過像素工具作畫、讀回與局部修訂；不把工具成功當美術完成',
          'structure':'Worked how-to with actual before/after','scope':'Static front candidates, no movement or direction animation','known_limits':['Normal gaze remains weak','Small grip detail not observable','Owner style not selected']},
      'facebook':heading+'\nAI怎麼用像素工具畫出角色：從格點到一般版與Q版\n\n'
        '這個實驗想先回答一件事：如果讓AI直接操作像素工具，能不能把同一個白髮劍士畫成有完成度的遊戲角色？這次先做一般比例正面，再重畫Q版，留下能讀回、修改和重播的來源。\n\n'
        '第一步，先看角色參考，列出一定要保留的東西：白短髮、深藍淺邊外套、銀灰肩甲與護腕、棕腰帶、長靴和右手的單劍。參考只管人物身份，新的站姿和每一個像素都重新安排。\n\n'
        '第二步，建立128×128的透明畫布與固定色盤。這輪用Python的Pillow繪圖工具，AI把多邊形、線、矩形和像素點寫成可編輯指令；工具照座標落色，不會替AI理解哪一隻是右手。\n\n'
        '第三步，把頭髮、臉、身體、雙臂、肩甲、腰帶、手與劍分層，先鋪色塊，再加成群的陰影，最後補輪廓、五官與衣襬邊。每個階段都存圖，圖層數依這張圖需要決定，沒有固定每個人物都要幾層。\n\n'
        '第四步，真的把圖縮回原尺寸看，再放大檢查。一般版初稿的瀏海壓住眼睛，拳和劍柄也擠成一塊。我請Astra看圖後，AI只改臉與雙手的區域，改了159個像素，其他區域沒有變。眼睛與護手關係比較清楚，但細小的握柄接觸仍看不清。\n\n'
        '第五步，再做Q版。大頭、短身、短臂和靴子都重新畫，不是把一般版整張縮小。一般版人物高106像素，Q版76像素；畫布都是128×128。Q版第一次的眼睛像兩塊白面，後來只補了眼內8個像素的瞳點，讓視線有落點。\n\n'
        '最後，從存下來的指令重播，核對真正輸出的PNG、透明、色盤與邊界，再在深淺背景看一次。這樣能追查改了哪裡，也能保留沒畫好的前版；程式檢查過了，仍不等於角色美術或掌指已經正確。\n\n'
        '目前兩張都是正面候選，還沒有選定目標樣式，也沒有開始四方向動畫。下一步先看哪種比例與細節值得保留，再依選定樣式做動作。這輪沒有呼叫圖片生成模型，繪圖決策由AI做，Pillow執行原生像素指令。\n\n'
        'Sprite Lab：https://github.com/cloudhsu/sprite-lab',
      'threads':[
        '1/3 AI畫像素角色，也可以從一串繪圖指令開始。\n\n這次用同一個白髮劍士，先畫一般比例，再重畫Q版。瀏海一開始壓住眼睛，Q版又像兩塊白眼；真的看原尺寸，才知道該修哪幾個像素。\n\n你看小角色時，最先在意輪廓、眼神，還是持劍的手？\n\n'+heading+' · 1/3',
        '2/3 承上：AI在128×128格點安排圖層、色塊、陰影與細節，Pillow照指令繪製。一般版修臉和雙手159像素，Q版補眼內8像素，前版和圖層都保留。兩版身高106／76像素，Q版是重新畫，沒有整張縮放。\n\n完整紀錄在 Sprite Lab：https://github.com/cloudhsu/sprite-lab',
        '3/3 限制也講清楚：這是兩張正面造型候選，沒有完整動畫。一般版眼神還弱，精確握柄也看不清；重播和透明檢查不能代替美術驗收。下一步先選樣式，再做四方向動作。 #像素美術'],
      'instagram':heading+'\nAI怎麼用像素工具畫出角色？\n\n先看角色參考，抓住白髮、深藍外套、肩甲、腰帶、靴子和右手單劍，再由AI安排原生格點。這輪用Pillow執行繪圖指令，按色塊、陰影、細節保留階段圖和圖層。\n\n六張圖依序看完成候選、色塊起形、明暗、一般版修稿、Q版眼神和深底對照。一般版106px、Q版76px；兩張都在128×128畫布重新畫。\n\n目前是正面試稿，樣式還待選，沒有開始四向動畫。程式可重播，不代表美術已通過；細小握持還看不清。\n\nSprite Lab：https://github.com/cloudhsu/sprite-lab\n#像素美術 #PixelArt #遊戲開發',
      'cards':[
        {'title':'AI怎麼用像素工具畫出角色','body':'先一般比例，再獨立重畫Q版。AI決定格點與色群，Pillow執行繪製；目前是未驗收的正面候選。','images':[row(boards/'final-pair.png',height=430,resample='NEAREST')]},
        {'title':'1 看參照，再鋪原生色塊','body':'抓住白髮、外套、肩甲、腰帶與單劍。128²透明畫布上重新安排形狀，不把原人物圖縮小當成完成稿。','images':[row(boards/'base-pair.png',height=430,resample='NEAREST')]},
        {'title':'2 分層，加明暗與細節','body':'色塊 → 成群陰影 → 五官與衣襬。保留指令、圖層和各階段，之後才能準確回改。圖層數依畫面需要。','images':[row(boards/'shading-pair.png',height=430,resample='NEAREST')]},
        {'title':'3 看真圖，修臉和雙手','body':'一般版A01眼睛被瀏海壓住。A02只改臉與雙手159像素，指定區外0變動；握柄細節仍未認證。','images':[row(boards/'normal-revision.png',height=430,resample='NEAREST')]},
        {'title':'4 Q版重畫，再修眼內8像素','body':'大頭、短身和短臂重新排。先前眼睛像白面，只補深瞳點；放大圖用來看格點，原尺寸也要能讀到視線。','images':[row(boards/'q-eye-revision.png',height=370,resample='NEAREST')]},
        {'title':'5 重播與檢查，最後仍要看美術','body':'保留前版、圖層、PNG與檢查紀錄。106／76是人物高，128²是畫布。兩版都尚未驗收，四向動畫還沒做。','images':[row(boards/'dark-final-pair.png',height=430,resample='NEAREST')]}
      ]}
    path=PRIVATE/'posts/X001/TUTORIAL-A01/story.json';save(path,story);build(path)
    series=json.loads(series_path.read_bytes());series['entries'].sort(key=lambda x:x['post_id']);series_path.write_text(json.dumps(series,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    save(history/'result.json',{'status':'RENUMBERED_AND_TUTORIAL_ADDED','original':'X001','current':'X002','new_tutorial':'X001',
         'old_prose_changed':'Only numbered heading 1→2; current owner text used as source','old_public_archive_files':7,
         'old_metadata_preserved':True,'new_post_extra_markdown':0,'publication_status':'both draft','platforms':['facebook','instagram','threads']})
    print('Tutorial X001 + renumbered old X002 ready; archived originals retained.')

if __name__=='__main__':main()
