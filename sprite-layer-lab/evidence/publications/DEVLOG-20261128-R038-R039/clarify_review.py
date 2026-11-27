"""Apply only the independent copy/figure clarifications; retain prior bytes."""
from pathlib import Path
import json,shutil
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))


def main():
    post=APP/'evidence/publications/LAYER-SERIES/posts/L045/post.json';story=read(post);folder=APP/story['folder']
    hist=BASE/'history/before-astra-clarification';hist.mkdir(parents=True)
    for p in [post,BASE/'stories.json',folder/'發文內容.txt',BASE/'checks/six-card-contact-sheet.png']:shutil.copyfile(p,hist/p.name)
    story['facebook']=story['facebook'].replace('Astra先在原圖標出1,988個刀身內部像素，避開外墨線、刃尖、護手和握手。','Astra先在原圖圈出刀身內區，程式把它轉成涵蓋1,988個像素的固定遮罩，避開外墨線、刃尖、護手和握手。')
    story['facebook']=story['facebook'].replace('底層影像模型沒有公開。','本次工具回傳紀錄未提供底層影像模型名稱。')
    story['threads'][0]=story['threads'][0].replace('底層影像模型未公開。','本次工具回傳紀錄未提供底層影像模型名稱。')
    story['result_rows'][1][1]='實改1,987點RGB；遮罩外變動0點，全圖透明度變動0點。'
    story['result_rows'][3][1]='AI看有序靜格；1倍速流暢度待驗，本輪僅單向三格。'
    assert all(len(t)<=420 for t in story['threads'])
    for p,value in [(post,story),(BASE/'stories.json',{'id':BASE.name,'series_theme':story['series_theme'],'stories':[story]})]:p.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode())
    payload=story['facebook']+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(story['threads'])+'\n'
    (folder/'發文內容.txt').write_bytes(b'\xef\xbb\xbf'+payload.encode())
    with (BASE/'reviews/astra-initial-review.json').open('x',encoding='utf-8') as stream:
        json.dump({'source':'Actual existing /root/astra_art_review initial L045 review;root transcription','six_PNGs_actually_viewed':True,'direct_source_hashes_verified':28,
            'changes_requested':['Card5 distinguish pending1x/limitedthreeframes fromtestedfailure; say changedpixels0, not ambiguousalpha0','Modelname unprovided bythisreturnedtoolrecord, not a claim aboutproviderpublicationpolicy','Astra circledregion, programcounted1988pixels'],
            'applied':True,'source_limits':'Native+orderedstills, notdirect1xmotion','external_publication':'NOT_PERFORMED'},stream,ensure_ascii=False,indent=2);stream.write('\n')
    print('L045_THREE_SCOPED_CLARIFICATIONS_APPLIED_OLD_COPY_RETAINED')


if __name__=='__main__':main()
