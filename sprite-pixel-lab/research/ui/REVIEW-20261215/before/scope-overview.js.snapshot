// Read-only reference gallery. Third-party art is linked, never used as new Lab output.
const root=document.getElementById('reference-cards'),status=document.getElementById('reference-status');
const external=(url,label)=>{const parsed=new URL(url);if(parsed.protocol!=='https:')throw Error('HTTPS source required');const a=document.createElement('a');a.href=parsed.href;a.textContent=label;a.target='_blank';a.rel='noopener noreferrer';return a;};
try{
  const response=await fetch('references.json');if(!response.ok)throw Error('reference catalog unavailable');
  const data=await response.json(),cards=[];
  for(const item of data.items){
    const card=document.createElement('article');card.style.cssText='background:#fff;padding:14px;border-radius:8px';card.dataset.era=item.era;
    const title=document.createElement('h3');title.append(external(item.page_url,item.title));card.append(title);
    const kind=document.createElement('p');kind.textContent=item.asset_kind+' · '+item.platform_note;card.append(kind);
    if(item.image_url){const link=external(item.image_url,'');const image=document.createElement('img');image.src=item.image_url;image.alt=item.image_note;image.loading='lazy';image.referrerPolicy='no-referrer';image.style.cssText='width:100%;height:210px;object-fit:contain;image-rendering:pixelated;background:#eee';link.append(image);card.append(link);image.addEventListener('error',()=>{const failure=document.createElement('p');failure.textContent='此圖目前未載入，請開啟官方來源。';link.replaceWith(failure);});}
    for(const text of [item.reference_use,item.limit]){const p=document.createElement('p');p.textContent=text;card.append(p);}
    root.append(card);cards.push(card);
  }
  const update=()=>{const era=document.getElementById('reference-era').value;for(const card of cards)card.hidden=era!=='all'&&card.dataset.era!==era;status.textContent=`${cards.filter(c=>!c.hidden).length} / ${cards.length} 項參考 · 目標樣式尚未選定`;} ;
  document.getElementById('reference-era').addEventListener('change',update);update();
  window.pixelReferenceBoard={ready:true,data,cards};
}catch(error){status.textContent='參考索引未能讀取，請由Lab入口開啟docs中的參考文件。';console.error(error);}
