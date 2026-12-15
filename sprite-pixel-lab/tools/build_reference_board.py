"""Project the reviewed external reference survey into the existing viewer. No art download."""
from pathlib import Path
import hashlib
import json
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'docs/pixel-art-tools/pixel-art-reference-sources.json'

def main():
    data=json.loads(SOURCE.read_bytes());sources={s['source_id']:s for s in data['sources']};assets={a['asset_id']:a for a in data['assets']}
    groups={'NES_FAMICOM':('NES','紅白機／FDS出身'),'SNES_LINEAGE':('SNES','超任出身；參考畫面版本另列'),'LATE_GBA_MODERN':('LATER','GBA／後期作品')}
    limits={
        'nes-zelda':'官網圓框放大展示，非原始sprite；盾遮身，不當握劍手別標準。',
        'nes-smb':'側視用途；只參考輪廓與姿態，非正面站姿標準。',
        'snes-alttp':'128×98官方小預覽，不足以量測掌指、精確線寬或原生角色尺寸。',
        'snes-smw':'側視與展示外框，非四向人物模板；全圖尺寸不是角色尺寸。',
        'snes-chrono-lineage':'這是現代Steam移植畫面，不能當SNES原始像素量測。',
        'gba-minish':'官方E3預覽，不保證零售版逐像素相同；240×160是全圖。',
        'modern-crosscode':'本圖供戰鬥構圖；另選圖是背面，不當已確認的正面標準。',
        'modern-owlboy':'側視人物，參考輪廓／衣物明暗，不直接套四向。',
        'modern-chained':'側向人物、場景和大型機甲參考，非已確認正面細節標準。'}
    items=[]
    for game in data['games']:
        a=assets[game['asset_ids'][0]];source=sources[a['source_id']];era,note=groups[game['group']]
        items.append({'id':game['game_id'],'era':era,'title':game['name'],'page_url':source['url'],
            'image_url':a['url'],'image_note':a['observed_use'],'reference_use':a['observed_use'],
            'asset_kind':'官方像素人物展示圖' if game['game_id']=='nes-zelda' else '官方遊戲畫面縮覽',
            'platform_note':note,'limit':limits[game['game_id']],
            'asset_id':a['asset_id'],'measured_asset_dimensions':a['dimensions_px'],
            'reference_asset_sha256':a['raw_asset_sha256'],'native_character_dimensions':'UNKNOWN'})
    out={'schema':'pixel-reference-view-1','source_path':SOURCE.relative_to(ROOT).as_posix(),
         'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'items':items,
         'owner_review':{'status':'NOT_REVIEWED','label':'目標樣式尚未選定'},
         'image_storage':'External official URLs only; no third-party images copied to project art'}
    path=ROOT/'sprite-pixel-lab/viewer/references.json';path.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'BUILT','cards':len(items),'source_assets':len(data['assets']),'new_images':0}))

if __name__=='__main__':main()
