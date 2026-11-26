from pathlib import Path
import hashlib
root=Path(__file__).resolve().parent
source=root/'checks/qa-layered-viewer.mjs'
code=source.read_text(encoding='utf-8')
check="[...document.querySelectorAll('#reference-details .layer-card')].every(card=>{const c=card.getBoundingClientRect(),i=card.querySelector('img').getBoundingClientRect();return i.left>=c.left&&i.right<=c.right;})"
needle="const screenshot=await call('Page.captureScreenshot'"
insertion="result.referenceImagesInsideCards=await evaluate("+repr(check)+");\nif(!result.referenceImagesInsideCards)throw new Error('Reference image overflows card');\n"
assert code.count(needle)==1
code=code.replace(needle,insertion+needle)
needle2="const mobile=await call('Page.captureScreenshot'"
insertion2="result.mobileReferenceImagesInsideCards=await evaluate("+repr(check)+");\nif(!result.mobileReferenceImagesInsideCards)throw new Error('Mobile reference image overflows card');\n"
assert code.count(needle2)==1
code=code.replace(needle2,insertion2+needle2)
with (root/'checks/qa-layered-viewer-A02.mjs').open('x',encoding='utf-8',newline='\n') as f:
    f.write('// Adds actual card-containment checks after visual screenshot review; baseline SHA256 '+hashlib.sha256(source.read_bytes()).hexdigest()+'\n'+code)
