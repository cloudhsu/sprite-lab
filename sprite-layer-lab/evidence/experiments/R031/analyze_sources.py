"""Unchanged raw alpha statistics and fixed whole-canvas source-role displays."""
from pathlib import Path
import hashlib
import json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from dispatch import JOBS

BASE=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    contract=json.loads((BASE/"contracts/trial-v1.json").read_text(encoding="utf-8"))
    font=ImageFont.truetype("C:/Windows/Fonts/msjh.ttc",19)
    report={"id":"R031-RAW-PIXEL-REPORT","scope":"Raw/statistical pixel diagnostics only; no anatomy/geometry/alpha quality pass","raw_mutated":False,"jobs":{}}
    board=Image.new("RGBA",(1536,1240),"#eef2ef");draw=ImageDraw.Draw(board)
    for index,(key,name) in enumerate(JOBS.items()):
        raw=BASE/"attempts"/name/"raw.png";image=Image.open(raw).convert("RGBA");a=np.array(image)[:,:,3]
        if image.width!=image.height:raise ValueError("Square native source required")
        report["jobs"][key]={"raw_sha256":sha(raw),"native_size":list(image.size),"alpha_extrema":[int(a.min()),int(a.max())],
            "nonzero_alpha_bbox":list(image.getchannel("A").getbbox()),"transparent_pixels":int((a==0).sum()),
            "fractional_alpha_pixels":int(((a>0)&(a<255)).sum()),"opaque_pixels":int((a==255).sum()),
            "art_or_extra_parts_verdict":"NOT_FROM_ALPHA_COUNTS"}
        row=Image.new("RGBA",(1536,620),"#eef2ef");rd=ImageDraw.Draw(row)
        for col,(label,color) in enumerate([("light","#eef2ef"),("navy","#202934"),("teal","#007f7f")]):
            bg=Image.new("RGBA",image.size,color);bg.alpha_composite(image)
            row.alpha_composite(bg.resize((512,512),Image.Resampling.NEAREST),(col*512,45));rd.text((col*512+10,10),key+" raw / "+label,font=font,fill="#203e43")
        rd.text((10,580),"Native raw/alpha retained; whole canvas display only, no component bbox fit or cleanup.",font=font,fill="#203e43")
        dest=BASE/"previews"/(key+"-raw-three-backgrounds.png");assert not dest.exists();row.save(dest)
        target=Image.open(BASE/"inputs/01-canonical-arm1024.png").convert("RGBA")
        mapping=contract["coordinate_mapping"][key]
        canonical=Image.new("RGBA",(1024,1024),(0,0,0,0))
        canonical.paste(image.resize((mapping["side"],mapping["side"]),Image.Resampling.NEAREST),tuple(mapping["origin"]))
        report["jobs"][key]["display_inverse"]=mapping
        report["jobs"][key]["raw_bbox_used_for_scale"]=False
        for col,(label,part) in enumerate([("common canonical target / not art",target),("raw / fixed canonical",canonical)]):
            bg=Image.new("RGBA",part.size,"#007f7f");bg.alpha_composite(part)
            board.alpha_composite(bg.resize((512,512),Image.Resampling.NEAREST),(col*512,index*620+45));draw.text((col*512+10,index*620+10),key+" / "+label,font=font,fill="#203e43")
        # Third panel exposes the complete source using the SAME canonical crop.
        bg=Image.new("RGBA",canonical.size,"#007f7f");bg.alpha_composite(canonical)
        crop=bg.crop((390,130,700,780))
        dest=BASE/"previews"/(key+"-source-canonical-window.png");assert not dest.exists();crop.save(dest)
        board.alpha_composite(crop.resize((244,512),Image.Resampling.NEAREST),(1024+134,index*620+45));draw.text((1034,index*620+10),key+" / common display crop",font=font,fill="#203e43")
        draw.text((10,index*620+580),"All same1024 coordinate units; display crop only. Each guide/source group separate; no character or assembly.",font=font,fill="#203e43")
    # Crop aspect ratio is retained above:310/650 times512≈244.
    dest=BASE/"previews/guide-and-arm-viewports.png";assert not dest.exists();board.save(dest)
    with (BASE/"checks/raw-pixel-report.json").open("x",encoding="utf-8") as stream:json.dump(report,stream,indent=2);stream.write("\n")
    print(json.dumps({"status":"RAW_DIAGNOSTICS_SAVED","sources":len(report["jobs"]),"new_image_calls":0}))


if __name__=="__main__":main()
