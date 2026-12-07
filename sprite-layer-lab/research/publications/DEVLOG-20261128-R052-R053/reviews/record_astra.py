"""Bind actual existing A02 final review to the current public seven files."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prepare import BASE,APP,ROOT,read,save,sha
s=read(BASE/'stories.json')['stories'][0];folder=APP/s['folder'];expected={'發文內容.txt':'66c0896c3b24de8ef67b279d1e59ce556599c96a2eabc6e3e8590d83a33f564b','01_主題封面.png':'b1a05f1feac03ddcd535892f67b7a493516d8a147b3617fce810ebfa53e8b605','02_當時問題.png':'9efe2bde804309c45a7d6f8e034ce4a49935e41b7082fe92e5139543d9778022','03_對照觀察.png':'db54722728198015f92223e0779dd82bc30ea296a76549467e62dc20ec75b6d6','04_處理流程.png':'c8768306edcc163e6f2744b462b7a9bce4dc11b37fee69490da96f8d2fd18b13','05_結果與限制.png':'a108c40871b766dec1a0579243fd229c8ef11d716c5748b3b7e80acea285c8ce','06_這次心得.png':'84505189db325f2d855f97c7338371cde4f723b47486ce0890163139fcb18fde'}
assert set(expected)=={p.name for p in folder.iterdir()}
for name,value in expected.items():assert sha(folder/name)==value
save(BASE/'reviews/astra-final-review.json',{'source':'Root transcription of actual existing /root/astra_art_review A02 final response; not a verbatim quote','draft_integration_approved':True,'scope':'Local unpublished L055 draft, not owner art acceptance or externalposting','reviewed':'FullFB+3Threads/all6native1080x1350PNG;23research sources/6asset receipts allhashesmatch','observations':['Attribution narrowed tomaincauses; retainednearcap SOCKETmicrocontribution andotherendunknown','Card3sourcepairdistinctfrom65pointbeforeafter;100153193252samepoint scope','Cards1/5centralreduction andresidualends/tip clear','All6readablewithoutobservedclipping/privatepaths; largestseries theme','FullS8/live1xnotverified;AuthorNOT_REVIEWED'],'public_hashes':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())],'owner_review':{'status':'NOT_REVIEWED'},'publication':'DRAFT_LOCAL_ONLY_NOT_POSTED'})
print('L055_EXISTING_ASTRA_A02_SEVEN_HASH_APPROVAL_RECORDED')
