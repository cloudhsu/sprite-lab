"""Public-safe diary folders and index. Private evidence paths stay in this job folder."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,html,csv,re,shutil,zipfile
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parent;p=r.parents[2];read=lambda f:json.loads(f.read_text(encoding='utf-8'));sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
data=read(r/'stories.json');stories=data['stories'];out=(p/Path((r/'output-path.txt').read_text(encoding='utf-8').strip())).resolve();expected={s['folder'] for s in stories};moved=[]
for folder in out.iterdir():
 if not folder.is_dir() or folder.name in expected:continue
 assert folder.name in ['15_第一段可以連播的左上揮劍試作','18_三維肩點對了_甲片卻貼到後頸'],folder
 assert sorted(x.name for x in folder.iterdir())==['發文內容.txt'],folder
 target=(r/'superseded-drafts'/folder.name).resolve();source=folder.resolve();assert source.is_relative_to(out.resolve()) and target.is_relative_to(r.resolve()) and not target.exists();target.parent.mkdir(exist_ok=True);oldsha=sha(folder/'發文內容.txt');shutil.move(str(source),str(target));assert sha(target/'發文內容.txt')==oldsha;moved.append({'old_output_folder':folder.name,'retained_at':target.relative_to(p).as_posix(),'txt_sha256':oldsha})
if moved:(r/'superseded-drafts.json').write_text(json.dumps(moved,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
merged={}
for file in sorted(r.glob('render-report*.json'),key=lambda f:f.stat().st_mtime):
 part=read(file)
 if part.get('status')=='PASS':
  for card in part['cards']:merged[(card['number'],card['page'])]=card
report={'status':'PASS','cards':[merged[key] for key in sorted(merged)]};assert len(report['cards'])==132 and not any(c['overflow'] for c in report['cards']);(r/'render-merged.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
patterns={'private_paths':r'(?i)(?:[a-z]:\\|/Users/|/home/|AppData|CODEX_HOME)','local_network':r'(?i)(?:127\.0\.0\.1|localhost|https?://[^\s]*:\d{4})','internal_case_ids':r'\bR\d{3}(?:[-/]|\b)|EV-\d+|FB-\d+','account_or_secret':r'(?i)(?:cloud_hsu|sk-[A-Za-z0-9]{10,}|api[_ -]?key|bearer\s|session_id|password|access_token)','license_claims':r'版權無虞|保證可商用|絕對不侵權|免授權|免費商用'}
findings=[]
for story in stories:
 for variant,text in [('facebook',story['facebook']),*[(f'threads-{i+1}',x) for i,x in enumerate(story['threads'])]]:
  assert 'AI' in story['facebook'] and 'AI' in story['threads'][0]
  for category,pattern in patterns.items():
   if re.search(pattern,text):findings.append({'story':story['number'],'variant':variant,'category':category})
for card in report['cards']:
 for category,pattern in patterns.items():
  if re.search(pattern,card['text']):findings.append({'story':card['number'],'page':card['page'],'category':category})
assert not findings,findings
public=[];image_refs=[]
for story in stories:
 folder=out/story['folder'];pngs=sorted(folder.glob('*.png'));assert len(pngs)==6 and (folder/'發文內容.txt').is_file()
 for file in pngs:
  with Image.open(file) as image:assert image.size==(1080,1350) and image.format=='PNG'
  image_refs.append({'story':story['number'],'file':file.relative_to(out).as_posix(),'sha256':sha(file),'dimensions':[1080,1350]})
 public.append({key:story[key] for key in ['number','title','folder','facebook','threads','counts','status']})
 public[-1]['images']=[{'file':f.name,'label':f.stem.split('_',1)[1]} for f in pngs]
assert len([x for x in out.iterdir() if x.is_dir()])==22
with (out/'主題目錄.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.writer(f);writer.writerow(['順序','主題','資料夾','狀態','圖片數','Facebook字元','Threads主文字元','Threads回覆1字元','Threads回覆2字元'])
 for story in public:writer.writerow([story['number'],story['title'],story['folder'],'草稿',6,story['counts']['facebook_characters'],*story['counts']['threads_characters']])
(out/'使用方式.txt').write_text('實驗日誌｜Facebook粉絲團與Threads\n\n共22個主題，每個資料夾包含發文內容.txt及6張1080×1350配圖。\n\n1. 用瀏覽器開啟本資料夾的index.html，可搜尋主題、預覽圖片並複製各平台文案。\n2. 每篇TXT上半部是Facebook版本，下半部是Threads主文及依序回覆。\n3. 圖片按01至06排列，可依需要選擇搭配。\n4. 概念插畫與實際開發預覽已分別標示，保留圖上的說明。\n5. 全部是待你選用的草稿，還沒有發布；局部改善與尚待修正的內容已寫在各篇。\n\n文案與圖片不包含帳號、本機路徑或登入資訊。這包是發文素材，沒有把概念插畫當作遊戲實錄。\n',encoding='utf-8-sig')
payload=json.dumps(public,ensure_ascii=False).replace('</','<\\/')
page='''<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI精靈圖實驗日誌｜發文素材</title><style>
*{box-sizing:border-box}body{font-family:"Microsoft JhengHei","Segoe UI",sans-serif;margin:0;background:#f2f4ef;color:#1e3d44}header,main{max-width:1200px;margin:auto;padding:30px 24px}h1{font-size:32px;margin:0 0 16px}.summary{color:#597175;line-height:1.8}input{width:100%;padding:14px 16px;border:1px solid #c7d9cf;border-radius:10px;font:inherit;background:white}.topic{border:1px solid #d5dfd7;background:white;border-radius:16px;margin:0 0 20px;overflow:hidden}summary{padding:22px;cursor:pointer;line-height:1.7;font-size:19px;font-weight:700}.number{display:inline-block;background:#e3eee7;color:#236b63;border-radius:8px;padding:2px 10px;margin-right:8px}.status{font-size:12px;font-weight:400;color:#6a7e7d}.body{padding:0 22px 22px}.copy-grid{display:grid;grid-template-columns:1fr 1fr;gap:22px}.copy-panel{background:#f7f8f3;padding:16px;border-radius:10px}pre{font:15px/1.9 "Microsoft JhengHei",sans-serif;white-space:pre-wrap;overflow-wrap:anywhere;margin-bottom:20px}button,.file{font:inherit;background:#236b63;border:0;border-radius:8px;padding:8px 13px;color:white;cursor:pointer;text-decoration:none;display:inline-block;margin:0 5px 6px 0;font-size:13px}.file{background:#e5eee6;color:#236b63}.gallery{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px;margin-top:20px}.gallery img{width:100%;height:auto;border:1px solid #dce3d7;border-radius:9px}.gallery figcaption{font-size:12px;margin:7px 0;line-height:1.5}figure{margin:0}a{color:inherit}#copy-status{position:fixed;bottom:22px;right:22px;max-width:80vw;background:#163e44;color:white;border-radius:9px;padding:12px 18px;display:none}@media(max-width:760px){.copy-grid{grid-template-columns:1fr}.gallery{grid-template-columns:repeat(3,minmax(0,1fr))}header,main{padding:22px 14px}h1{font-size:25px}summary{padding:18px;font-size:17px}}
</style><header><h1>AI精靈圖實驗日誌</h1><p class="summary">22個主題・每篇6張圖・共132張配圖<br>Facebook粉專版本＋Threads主文與兩則回覆。全為草稿，由你選擇何時貼出。</p><input id="search" type="search" placeholder="搜尋主題或內容，例如：右手、肩甲、地面線"><p class="summary">點主題展開文稿與圖片；點圖片可看原尺寸。</p></header><main id="topics"></main><div id="copy-status" role="status"></div><script>const stories=PAYLOAD;
const e=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const route=(folder,file)=>encodeURIComponent(folder)+'/'+encodeURIComponent(file);const root=document.getElementById('topics');
root.innerHTML=stories.map((s,i)=>`<details class="topic" data-number="${s.number}" ${i===0?'open':''}><summary><span class="number">${String(s.number).padStart(2,'0')}</span>${e(s.title)} <span class="status">草稿／6張圖</span></summary><div class="body"><a class="file" href="${route(s.folder,'發文內容.txt')}" target="_blank">開啟TXT</a><div class="copy-grid"><section class="copy-panel"><h2>Facebook粉專</h2><button data-copy="${s.number}-fb">複製FB文案</button><pre>${e(s.facebook)}</pre></section><section class="copy-panel"><h2>Threads串文</h2>${s.threads.map((t,j)=>`<button data-copy="${s.number}-thread-${j}">複製${j===0?'主文':'回覆'+j}</button><pre>${e(t)}</pre>`).join('')}</section></div><div class="gallery">${s.images.map(img=>`<figure><a href="${route(s.folder,img.file)}" target="_blank"><img loading="lazy" src="${route(s.folder,img.file)}" alt="${e(s.title+'：'+img.label)}"></a><figcaption>${e(img.label)}</figcaption></figure>`).join('')}</div></div></details>`).join('');
document.getElementById('search').addEventListener('input',event=>{const q=event.target.value.trim().toLowerCase();for(const topic of document.querySelectorAll('.topic')){const s=stories.find(x=>x.number===Number(topic.dataset.number));topic.hidden=q&&!((s.title+' '+s.facebook).toLowerCase().includes(q));}});
document.addEventListener('click',async event=>{const id=event.target.dataset.copy;if(!id)return;const [number,kind,index]=id.split('-'),s=stories.find(x=>x.number===Number(number)),text=kind==='fb'?s.facebook:s.threads[Number(index)];try{if(navigator.clipboard?.writeText)await navigator.clipboard.writeText(text);else throw Error('fallback');}catch{const area=document.createElement('textarea');area.value=text;document.body.append(area);area.select();document.execCommand('copy');area.remove();}const status=document.getElementById('copy-status');status.textContent='已複製文案';status.style.display='block';setTimeout(()=>status.style.display='none',1800);});
</script></html>'''.replace('PAYLOAD',payload)
(out/'index.html').write_text(page,encoding='utf-8')
manifest={'created_utc':datetime.now(timezone.utc).isoformat(),'status':'UNPUBLISHED_DRAFT_PACKAGE','topics':len(public),'images':len(image_refs),'images_per_topic':6,'image_size':[1080,1350],'image_model_calls_for_concepts':5,'selected_concept_assets':4,'sprite_generation_calls_for_this_package':0,'threads_length_note':'Character counts are computed on final literal text; no platform-limit claim.','independent_editorial_review':'PENDING','stories':[{'number':s['number'],'title':s['title'],'folder':s['folder'],'status':'draft','counts':s['counts'],'images':[v for v in image_refs if v['story']==s['number']]} for s in public]}
(out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
scan={'status':'PASS_TEXT_AND_RENDERED_CARD_COPY','categories':list(patterns),'findings':[],'public_variants_checked':22*4,'card_texts_checked':132,'real_source_pixel_ocr':'NOT_RUN;selected source images visually reviewed as retained development assets,not arbitrary desktop screenshots','concept_rules':'Every concept image labelled on-card. Motion concept rejected for two-handed grip. No third-party or user-account screenshots used.','raw_generation_folder':'Project-private;not part of this public draft ZIP.'}
(r/'content-health.json').write_text(json.dumps(scan,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for group in range(4):
 subset=stories[group*6:(group+1)*6];w=1200;h=max(1,len(subset))*285;sheet=Image.new('RGB',(w,h),'#e4eae2');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',16)
 for row,story in enumerate(subset):
  for col,file in enumerate(sorted((out/story['folder']).glob('*.png'))):
   image=Image.open(file).convert('RGB').resize((192,240));sheet.paste(image,(col*200,row*285+27));draw.text((col*200+4,row*285+4),str(story['number'])+' / '+str(col+1),font=font,fill='#183b3f')
 sheet.save(r/f'contact-sheet-{group+1}.jpg',quality=90)
from sync_publication import sync
sync()
checksums=[(f.relative_to(out).as_posix(),sha(f)) for f in sorted(out.rglob('*')) if f.is_file() and f.name!='SHA256SUMS'];(out/'SHA256SUMS').write_text(''.join(digest+'  '+name+'\n' for name,digest in checksums),encoding='utf-8')
zipfile_path=out.with_suffix('.zip')
with zipfile.ZipFile(zipfile_path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as archive:
 for file in sorted(out.rglob('*')):
  if file.is_file():archive.write(file,arcname=out.name+'/'+file.relative_to(out).as_posix())
with zipfile.ZipFile(zipfile_path) as archive:assert archive.testzip() is None
(r/'package-result.json').write_text(json.dumps({'output':str(out),'zip':str(zipfile_path),'zip_sha256':sha(zipfile_path),'topics':22,'images':132,'output_bytes':sum(f.stat().st_size for f in out.rglob('*') if f.is_file()),'zip_bytes':zipfile_path.stat().st_size,'manifest_sha256':sha(out/'manifest.json'),'source_frozen_assets_modified':False},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'topics':22,'images':132,'zip_MiB':round(zipfile_path.stat().st_size/1048576,2),'output':str(out)}))
