"""Targeted draft corrections; preserve the seven pre-review public files."""
import json,shutil
from prepare import BASE,APP,ROOT,read,save,sha

def main():
    mp=APP/'evidence/publications/LAYER-SERIES/posts/L052/post.json';s=read(mp);folder=APP/s['folder'];history=BASE/'history/before-review-corrections';history.mkdir(parents=True)
    old=[]
    for p in [*sorted(folder.iterdir()),mp,BASE/'stories.json']:
        dest=history/('post.json' if p==mp else p.name);shutil.copyfile(p,dest);old.append({'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'preserved_at':dest.relative_to(ROOT).as_posix()})
    before='東與東南的主斬格，撤甲後都沒有高透明度退縮警示，但那裡剩下的是暗布。'
    after='東與東南的主斬格，撤甲後都沒有像素從近乎不透明變成近乎透明，但肩頭原來的金屬面已經變成暗布。'
    assert before in s['facebook'];s['facebook']=s['facebook'].replace(before,after)
    s['remaining']='西北向八格候選未輸出，原有版本保留；作者尚未驗收。'
    for p,v in [(mp,s),(BASE/'stories.json',{'id':BASE.name,'series_theme':s['series_theme'],'stories':[s]})]:p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())
    (folder/'發文內容.txt').write_bytes(b'\xef\xbb\xbf'+(s['facebook']+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(s['threads'])+'\n').encode())
    p=BASE/'prepare.py';code=p.read_text('utf8');code=code.replace(before,after).replace('西北整段候選停止；原人物與作者驗收狀態保留。',s['remaining']);p.write_bytes(code.encode())
    renderer=(BASE/'render-cards.mjs').read_text('utf8');assert 'for(let page=1;page<=6;page++)' in renderer;(BASE/'render-changed.mjs').write_bytes(renderer.replace('for(let page=1;page<=6;page++)','for(const page of [5,6])').encode())
    save(BASE/'checks/review-corrections.json',{'status':'CORRECTED_COPY_AND_TWO_CARDS_PENDING_RENDER','reviewer':'ExistingAstra actualfirstL052review','preserved':old,'changes':[{'scope':'FB fourth paragraph only','before':before,'after':after},{'scope':'Cards5and6 commonremaining line','before':'西北整段候選停止；原人物與作者驗收狀態保留。','after':s['remaining']}],'unchanged':'Threads andcards1-4; sourcefacts andsame18sourcehashes','remaining_recheck':'TXT andcards5/6 visual;otherfourcardhashes'})
    print('L052_TARGETED_COPY_AND_TWO_CARD_CORRECTIONS_SAVED')

if __name__=='__main__':main()
