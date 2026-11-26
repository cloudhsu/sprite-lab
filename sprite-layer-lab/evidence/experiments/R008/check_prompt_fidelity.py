from pathlib import Path
import difflib,json
root=Path(__file__).resolve().parent
for folder in (root/'attempts').iterdir():
 if not (folder/'response.txt').exists():continue
 authored=(folder/'prompt.txt').read_text(encoding='utf-8');response=json.loads((folder/'response.txt').read_text(encoding='utf-8'));actual=response.get('actual_submitted_prompt','')
 if actual!=authored:
  diff='\n'.join(difflib.unified_diff(authored.splitlines(),actual.splitlines(),fromfile='root-authored',tofile='executor-reported-tool-prompt',lineterm=''))
  path=root/'checks'/(folder.name+'-prompt-diff.txt')
  with path.open('x',encoding='utf-8') as f:f.write(diff+'\n')
  print(folder.name,'authored chars',len(authored),'reported chars',len(actual));print(diff[:7000])
