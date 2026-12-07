"""Extend the existing read-only browser QA without editing its frozen source."""
from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parent
source=root.parent/'R001/checks/qa-viewer.mjs'
extra=r'''
result.layeredInspection=await evaluate(`(async()=>{
  const get=id=>document.getElementById(id),assert=(x,m)=>{if(!x)throw new Error(m);};
  assert(get('version').value==='R002-FP02','Latest variant not selected');
  const count=document.querySelectorAll('.frame-card').length;assert(count===8,'Expected eight actual frames');
  let loaded=0;
  for(let index=0;index<count;index++){
    document.querySelectorAll('.frame-card')[index].click();
    assert(document.querySelectorAll('#layers img').length===5,'Missing actual frame layers');
    assert([...document.querySelectorAll('#layers img')].every(im=>im.src.includes('/frame-layers/R002-FP02/')),'Native sources substituted for actual placed layers');
    const modes=[...get('inspection').options].map(x=>x.value);assert(modes.length===5,'Inspection stages missing');
    for(const mode of modes){get('inspection').value=mode;get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();assert(get('final-image').naturalWidth>0,'Diagnostic missing');loaded++;}
    assert(get('animated-image').src.includes('/composites/R002-FP02/'),'Animation uses a diagnostic');
  }
  get('inspection').value='lengths';get('inspection').dispatchEvent(new Event('change'));get('next').click();
  assert(get('inspection').value==='lengths'&&get('final-image').src.endsWith('-lengths.png'),'Inspection selection did not follow frame');
  document.querySelector('[data-direction="SE"]').click();
  assert(get('direction-layer-note').textContent.includes('身體 → 完整持劍右臂'),'SE layer order wrong');
  assert(get('final-image').hidden&&get('play').disabled,'SE has fabricated output');
  for(const d of ['N','NE','E','S','SW','W']){document.querySelector('[data-direction="'+d+'"]').click();assert(get('direction-layer-note').textContent.includes('尚未驗證'),'Unverified direction passed');assert(get('final-image').hidden,'Ungenerated direction has final');}
  document.querySelector('[data-direction="NW"]').click();
  assert(get('direction-layer-note').textContent.includes('完整持劍右臂／右手／劍 → 身體'),'NW layer order wrong');
  document.querySelectorAll('.frame-card')[3].click();get('inspection').value='final';get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();
  assert(!(window.__qaErrors||[]).length,'New runtime errors');
  return {actualFrames:count,inspectionImagesLoaded:loaded,actualPlacedLayersPerFrame:5,directionOrders:'NW/SE pass; other six unverified',pendingDirectionsHaveNoFakeFrames:true};
})()`);
'''
code=source.read_text(encoding='utf-8');needle="const screenshot=await call('Page.captureScreenshot'"
assert code.count(needle)==1
code='// Derived from R001 QA; source SHA256 '+hashlib.sha256(source.read_bytes()).hexdigest()+'\n'+code.replace(needle,extra+'\n'+needle)
dest=root/'checks/qa-layered-viewer.mjs'
with dest.open('x',encoding='utf-8',newline='\n') as f:f.write(code)
print(dest)
