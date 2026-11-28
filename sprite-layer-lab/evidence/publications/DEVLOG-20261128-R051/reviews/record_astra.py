"""Root records the actual existing reviewer's final seven-file approval."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prepare import BASE,APP,ROOT,read,save,sha
s=read(BASE/'stories.json')['stories'][0];folder=APP/s['folder']
expected={'發文內容.txt':'8f07cc097711aded3945ac1edbffe67b6b231ebb6b945ae8d27daf3e67ad1269','01_主題封面.png':'407decdb599719b6af80c92e9a1d7ebf7d26ef2c181b0f955ef40c6a3abe0e80','02_當時問題.png':'c7ef6d3df516d89a538795b5b2f51f9e51ef6bf9e1961a72748ac6f04b69fddd','03_對照觀察.png':'b17135fb8995c3cad0a01d9faeb3932743830e366d4699362c9b651953c20fd4','04_處理流程.png':'ebf86a667d0452d2e8f54f8da103c4c12f4d98085c33af20ff389f1f7f2e8c0a','05_結果與限制.png':'5e582a497b0800bd6154348c936684915c4ff88ca3c41a49999c6ae49b76f1e3','06_這次心得.png':'6491aa5d597902784516f70dd93f33456a689863e5c3091b3f3c985b08628955'}
assert set(expected)=={p.name for p in folder.iterdir()}
for name,digest in expected.items():assert sha(folder/name)==digest
save(BASE/'reviews/astra-final-review.json',{'source':'Root transcription of actual existing /root/astra_art_review final response; not a verbatim quote','draft_integration_approved':True,'scope':'Local unpublished draft only; no owner art acceptance','reviewed':'FullFB+3Threads and6native1080x1350PNG;17research sources andasset receipt hashes match','observations':['Largesttheme oncover; actualeightdirectionF05/F02 oncards1/4','Card2sameS/F02 light/teal shows pointandslantedline; notbeforeafter, sourcepending','All6readablewithoutobservedtextclipping','Twoexistingpolicies/sixoriginal,56poses336facets17rows19D matchmatrix','Root/Astra/Luna roles faithful; handidentity/weightbearing/live1xunknown; AuthorNOT_REVIEWED'],'public_hashes':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())],'owner_review':{'status':'NOT_REVIEWED'},'publication':'DRAFT_LOCAL_ONLY_NOT_POSTED'})
print('RECORDED_EXISTING_ASTRA_SEVEN_HASH_APPROVAL')
