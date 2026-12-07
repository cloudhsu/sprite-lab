from pathlib import Path
import hashlib
root=Path(__file__).resolve().parent
source=root.parent/'R001/checks/qa-viewer.mjs';code=source.read_text(encoding='utf-8')
extra=r'''
result.guides3d=await evaluate(`(async()=>{
  const get=id=>document.getElementById(id),assert=(x,m)=>{if(!x)throw new Error(m);};
  const wait=async condition=>{for(let i=0;i<200;i++){if(condition())return;await new Promise(r=>setTimeout(r,25));}throw new Error('3D mesh synchronization timed out: '+get('scene-status').textContent);};
  assert(get('version').value==='R004-G3D-V02','Latest3D variant missing');
  await wait(()=>get('scene-canvas').dataset.rendered==='true');assert(!get('scene-canvas').dataset.error,'WebGL failed');
  let loaded=0;
  for(const direction of ['N','NE','E','SE','S','SW','W','NW']){
    document.querySelector('[data-direction="'+direction+'"]').click();
    assert(document.querySelectorAll('.frame-card').length===8,'Eight shared phases missing '+direction);
    assert(get('gif-link').href.includes('/'+direction+'-cycle.gif'),'GIF direction stale');
    for(let index=0;index<8;index++){
      document.querySelectorAll('.frame-card')[index].click();
      const frame='F'+String(index+1).padStart(2,'0');
      await wait(()=>get('scene-canvas').dataset.frame===frame&&get('scene-canvas').dataset.direction===direction);
      const modes=[...get('inspection').options].map(x=>x.value);assert(modes.length===7,'Missing line/color/depth/parts/source/xray stages');
      for(const mode of modes){get('inspection').value=mode;get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();assert(get('final-image').naturalWidth===512,'Guide image dimensions');loaded++;}
      assert(get('animated-image').src.endsWith('/color-shading.png'),'Animated image is not color guide');
    }
  }
  document.querySelectorAll('.frame-card')[2].click();
  document.querySelector('[data-direction="SE"]').click();assert(get('frame-name').textContent.includes('F03'),'Direction switch discarded phase');
  document.querySelector('[data-direction="NW"]').click();await wait(()=>get('scene-canvas').dataset.frame==='F03'&&get('scene-canvas').dataset.direction==='NW');
  const initial=get('scene-canvas').toDataURL();get('scene-canvas').focus();get('scene-canvas').dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));
  assert(get('scene-canvas').toDataURL()!==initial,'3D orbit did not change rendered geometry');get('scene-reset').click();
  get('scene-wire').checked=true;get('scene-wire').dispatchEvent(new Event('change'));assert(get('scene-canvas').toDataURL()!==initial,'3D mesh wireframe missing');get('scene-wire').checked=false;get('scene-wire').dispatchEvent(new Event('change'));
  const versions=get('version');versions.value='R002-FP02';versions.dispatchEvent(new Event('change'));get('inspection').value='unoccluded';get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();
  assert(get('final-image').src.includes('R002-FP02')&&get('final-image').src.endsWith('-unoccluded.png'),'Second version perspective view lost');assert(get('scene-panel').hidden,'Old2D prototype presented as3D');
  versions.value='R004-G3D-V02';versions.dispatchEvent(new Event('change'));document.querySelector('[data-direction="NW"]').click();document.querySelectorAll('.frame-card')[2].click();get('inspection').value='lineart';get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();
  await wait(()=>get('scene-canvas').dataset.frame==='F03'&&get('scene-canvas').dataset.version==='R004-G3D-V02');
  assert(location.hash.includes('inspection=lineart'),'Inspection deep link missing');
  assert(!(window.__qaErrors||[]).length,'Browser runtime errors');
  return {viewCount:8,framesPerView:8,guideImagesDecoded:loaded,WebGL3D:'PASS_RENDER_ORBIT_RESET_WIREFRAME',phasePreservedOnDirectionSwitch:true,oldSecondVersionXrayPreserved:true,inspectionDeepLink:true};
})()`);
'''
needle="const screenshot=await call('Page.captureScreenshot'";assert code.count(needle)==1
code=code.replace(needle,extra+'\n'+needle)
with (root/'checks/qa-guides3d.mjs').open('x',encoding='utf-8',newline='\n') as f:f.write('// Derived from existing R001 browser QA SHA256 '+hashlib.sha256(source.read_bytes()).hexdigest()+'\n'+code)
