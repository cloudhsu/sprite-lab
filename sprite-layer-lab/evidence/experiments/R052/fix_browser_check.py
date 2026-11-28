"""Preserve failed check and adapt it to the actual existing viewer API."""
import shutil,json
from prepare import BASE,APP,read,save,sha
p=BASE/'verify_viewer.mjs';history=BASE/'history/A01-viewer-check';history.mkdir(parents=True);shutil.copyfile(p,history/p.name);text=p.read_text('utf8').replace('currentFrame()','frames()[state.frame]');old="select.dispatchEvent(new Event('change'));await pause(150);";new="select.dispatchEvent(new Event('change'));document.querySelector('[data-direction=\"S\"]').click();await pause(150);";assert old in text;text=text.replace(old,new);p.write_bytes(text.encode())
save(BASE/'checks/browser-check-recovery.json',{'status':'CHECK_API_CORRECTED_NO_ART_CHANGE','failed_source_sha256':sha(history/p.name),'failure':'Checker assumed direction changes with version and nonexistent currentFrame helper. Existing viewer preserves selected direction; correct frames()[state.frame] API used.','correction':'Explicit S direction button click after version selection; proper current frame accessor. No viewer product change or lowered assertion.','image_calls':0,'pixel_diagnostic_reruns':0})
print('R052_CHECKER_API_FIXED_WITH_FAILURE_PRESERVED')
