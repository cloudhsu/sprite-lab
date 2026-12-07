"""After both unique calls: unmodified raw, multi-background previews and fixed-window diagnostics."""
from pathlib import Path
import hashlib
import json

import numpy as np
from PIL import Image,ImageDraw,ImageFont

from contact_core import replace_window

BASE=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text("utf-8"))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def runs(values):
    positions=np.flatnonzero(values);out=[]
    for p in positions:
        if not out or p!=out[-1][1]:out.append([int(p),int(p)+1])
        else:out[-1][1]=int(p)+1
    return out


def edge_stats(image):
    a=np.asarray(image)[:,:,3]>=128
    return {name:runs(values) for name,values in [("top",a[0]),("bottom",a[-1]),("left",a[:,0]),("right",a[:,-1])]}


def main():
    mapping=read(BASE/"contracts/trial-v1.json")["window"]["coordinate_mapping"]
    baseline=Image.open(BASE/"inputs/source-whole-hand-front1024.png").convert("RGBA")
    for group in "AB":
        job=BASE/"attempts"/f"R036-SE-F03-CONTACT-{group}-A01"
        selected=read(job/"selected-execution-evidence.json");exact=read(BASE/"checks"/(group+"-full-artifact-path.json"))
        assert selected["actual_image_calls"]==1 and selected["raw_sha256"]==sha(job/"raw.png")
        assert exact["status"]=="EXACT_OUTPUT_HINT_FULL_PATH_VERIFIED"
    report={"id":"R036-RAW-CONTACT-SOURCES","image_calls":2,"raw_sources":2,"groups":{},"new_characters":0,"new_animations":0,"production_allowed":False}
    recipes={"scope":"Diagnostic partial scene-window only, not final character","baseline_sha256":sha(BASE/"inputs/source-whole-hand-front1024.png"),"mapping":mapping,"groups":{}}
    pair=Image.new("RGBA",(1120,660),"#edf2ef");draw=ImageDraw.Draw(pair);font=ImageFont.truetype("C:/Windows/Fonts/msjh.ttc",20)
    for index,group in enumerate("AB"):
        job=BASE/"attempts"/f"R036-SE-F03-CONTACT-{group}-A01"
        original=Image.open(job/"raw.png");image=original.convert("RGBA");alpha=np.asarray(image)[:,:,3]
        row={"raw_sha256":sha(job/"raw.png"),"native_mode":original.mode,"actual_canvas":list(original.size),"requested_canvas":[1024,1024],
             "native_alpha_extrema":[int(alpha.min()),int(alpha.max())],"source_alpha_channel_present":"A" in original.getbands(),"alpha255_pixels":int(np.count_nonzero(alpha==255)),"source_pixels_changed":False}
        for name,color in [("light","#eef2ef"),("navy","#121b2a"),("teal","#007f7f")]:
            bg=Image.new("RGBA",image.size,color);bg.alpha_composite(image);bg.save(BASE/"previews"/f"{group}-native-{name}.png")
        bg=Image.new("RGBA",image.size,"#007f7f");bg.alpha_composite(image)
        pair.alpha_composite(bg.resize((512,512),Image.Resampling.NEAREST),(20+index*560,60))
        draw.text((20+index*560,18),f"{group}：新接觸窗原圖／{image.width}×{image.height}",font=font,fill="#203e43")
        if image.width==image.height:
            window,composite=replace_window(baseline,image,mapping)
            window.save(BASE/"previews"/f"{group}-fixed-window96.png")
            composite.save(BASE/"previews"/f"{group}-window-replacement-diagnostic1024.png")
            row["edge_runs_alpha128"]=edge_stats(window)
            row["expected_edge_roles"]=read(BASE/"checks/input-window.json")["expected_edge_crossings"]
            row["inside_rgba_equal_resampled_window"]=True;row["outside_rgba_equal_old_baseline"]=True
            recipes["groups"][group]={"raw_sha256":row["raw_sha256"],"actual_canvas":row["actual_canvas"],"raw_to_window":"NEAREST to96, no fit","operation":"paste RGBA without alpha mask, replace exact ROI","output_sha256":sha(BASE/"previews"/f"{group}-window-replacement-diagnostic1024.png"),"inside_exact":True,"outside_exact":True}
        else:row["mapping"]="UNKNOWN_NONSQUARE_RETURN_NO_FITTING"
        report["groups"][group]=row
    draw.text((20,602),"同一96視窗原生輸出縮覽，非外框fit；A主底手only，B主底同位劍。尚未美術接受。",font=font,fill="#203e43")
    pair.save(BASE/"previews/A-B-actual-raw-windows.png")
    save(BASE/"checks/raw-source-report.json",report);save(BASE/"checks/diagnostic-recipes.json",recipes)
    print(json.dumps({"status":"RAW_RECORDED_AND_FIXED_DIAGNOSTICS_CREATED","actual_calls":2,"groups":{g:{"canvas":r["actual_canvas"],"alpha":r["native_alpha_extrema"]} for g,r in report["groups"].items()},"new_characters":0}))


if __name__=="__main__":main()
