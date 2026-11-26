from pathlib import Path
import subprocess, json
root=Path(__file__).resolve().parent
chrome=Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')
with (root/'qa-browser.log').open('ab') as log:
    proc=subprocess.Popen([str(chrome),'--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--remote-debugging-port=9228',f'--user-data-dir={root / "qa-profile"}','http://127.0.0.1:8765/viewer/'],stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
(root/'qa-browser.json').write_text(json.dumps({'pid':proc.pid,'purpose':'isolated headless QA only','debug_port':9228},indent=2),encoding='utf-8')
print(proc.pid)
