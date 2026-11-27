"""Apply the existing Astra's two scoped clarifications, retaining prior copy."""
from pathlib import Path
import hashlib,json,shutil
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))


def main():
    metadata=APP/'evidence/publications/LAYER-SERIES/posts/L044';post=metadata/'post.json';story=read(post)
    folder=APP/story['folder'];hist=BASE/'history/before-astra-clarification';hist.mkdir(parents=True)
    for source in [post,BASE/'stories.json',folder/'發文內容.txt']:shutil.copyfile(source,hist/source.name)
    story['facebook']=story['facebook'].replace('來源與新圖的註記半徑，換算後合計已超過固定的3像素容差。','換算到原來的1024×1024畫布後，來源與新圖的註記半徑合計約3.12像素，已超過固定的3像素容差。')
    story['threads'][1]=story['threads'][1].replace('袖口的來源與候選註記半徑合計，已超過固定3像素容差；','換算到原來的1024×1024畫布後，袖口的兩個註記半徑合計約3.12像素，已超過固定3像素容差；')
    story['steps'][0][1]='A主圖只有臂手；B在同一隻手後疊入原劍。兩組參考圖都有原劍。'
    assert all(len(t)<=420 for t in story['threads'])
    for path,value in [(post,story),(BASE/'stories.json',{'id':BASE.name,'series_theme':story['series_theme'],'stories':[story]})]:path.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode())
    txt=story['facebook']+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(story['threads'])+'\n'
    (folder/'發文內容.txt').write_bytes(b'\xef\xbb\xbf'+txt.encode())
    (BASE/'reviews/astra-initial-review.json').write_bytes((json.dumps({'source':'Actual existing /root/astra_art_review response; root transcription',
        'six_cards_actually_viewed':True,'source_hashes_verified':19,'current_C001_files':198,
        'changes_requested':['State3pixel tolerance in original1024canvas; combinedradius about3.12','Card4 B primary contains both arm/hand and originalweapon'],
        'scope':'Draft integration only, no owner acceptance or external publication','applied':True},ensure_ascii=False,indent=2)+'\n').encode())
    print('L044_TWO_SCOPED_CLARIFICATIONS_APPLIED_PRIOR_COPY_RETAINED')


if __name__=='__main__':main()
