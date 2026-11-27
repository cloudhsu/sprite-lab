"""One shared viewer; distinguish native contact windows from partial-scene diagnostics."""
from pathlib import Path
import json
import hashlib

from PIL import Image,ImageDraw,ImageFont

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text("utf-8"))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rel=lambda p:"../"+p.relative_to(APP).as_posix()


def main():
    report=read(BASE/"checks/feature-report.json")
    rows=read(BASE/"checks/raw-source-report.json")["groups"]
    font=ImageFont.truetype("C:/Windows/Fonts/msjh.ttc",20)
    before_path=APP/"viewer/catalog.json";before=before_path.read_bytes();catalog=json.loads(before)
    assert not any(v["id"].startswith("R036-") for v in catalog["versions"])
    mapping=read(BASE/"contracts/trial-v1.json")["window"]["coordinate_mapping"]
    crop=(400,288,544,432)
    for group in "AB":
        job=BASE/"attempts"/f"R036-SE-F03-CONTACT-{group}-A01";observed=read(BASE/"reviews"/f"astra-{group}-observations.json")
        disposition=report["groups"][group]["overall_candidate_state"]
        if rows[group]["actual_canvas"][0]==rows[group]["actual_canvas"][1]:
            panel=Image.new("RGBA",(1220,800),"#edf2ef");draw=ImageDraw.Draw(panel)
            draw.text((20,12),f"R036 {group}：固定窗回貼／非正式人物；窗外保留，仍須看接縫",font=font,fill="#203e43")
            for i,(name,label) in enumerate([("inputs/source-whole-hand-front1024.png","原整手在前基準"),(f"previews/{group}-window-replacement-diagnostic1024.png","新接觸窗回貼診斷")]):
                source=Image.open(BASE/name).convert("RGBA");bg=Image.new("RGBA",source.size,"#007f7f");bg.alpha_composite(source)
                panel.alpha_composite(bg.crop(crop).resize((576,576),Image.Resampling.NEAREST),(20+610*i,80))
                draw.text((20+610*i,48),label,font=font,fill="#203e43")
            draw.text((20,687),"同一144×144讀圖裁窗、4×顯示；未按外框fit，原始候選與完整父來源另存。",font=font,fill="#203e43")
            draw.text((20,730),"新窗可能改變可見局部劍；窗口保護通過不等於握持、原比例或八方向通過。",font=font,fill="#203e43")
            panel.save(BASE/"previews"/f"{group}-replacement-reading.png")
        native=Image.open(job/"raw.png").convert("RGBA");annotated=Image.new("RGBA",native.size,"#007f7f");annotated.alpha_composite(native)
        draw=ImageDraw.Draw(annotated)
        for index,(key,point) in enumerate(observed["feature_points"].items()):
            if point.get("xy") is None:continue
            x,y=point["xy"];r=point["uncertainty_radius_px"];color=["#ff5050","#55ff75","#5be5ff","#ffbd40"][index%4]
            draw.ellipse((x-r,y-r,x+r,y+r),outline=color,width=2);draw.line((x-5,y,x+5,y),fill=color,width=2);draw.line((x,y-5,x,y+5),fill=color,width=2)
        annotated.save(BASE/"previews"/f"{group}-actual-native-features.png")
        diagnostics=[("pair","A／B本輪原生回圖／非人物",BASE/"previews/A-B-actual-raw-windows.png"),
            ("points","實際原生可見特徵與半徑／非3D骨點",BASE/"previews"/f"{group}-actual-native-features.png"),
            ("light","原生淺底／alpha檢視",BASE/"previews"/f"{group}-native-light.png"),
            ("navy","原生深底／alpha檢視",BASE/"previews"/f"{group}-native-navy.png"),
            ("input","實際A／B主底與同位劍參考",BASE/"previews/actual-input-windows.png")]
        if rows[group]["actual_canvas"][0]==rows[group]["actual_canvas"][1]:
            diagnostics += [("replace","共同裁窗：原基準對新窗／接縫待審",BASE/"previews"/f"{group}-replacement-reading.png"),
                ("scene","原座標1024局部回貼診斷／不是完整人物",BASE/"previews"/f"{group}-window-replacement-diagnostic1024.png")]
        metrics=report["groups"][group]
        frame={"id":"F03","duration_ms":140,"phase":"SE舉劍過頭／連續握持局部生成","image":rel(job/"raw.png"),
            "source_only":True,"primary_label":"新接觸窗原圖／非完整人物","verdict":disposition,
            "note":"可見特徵："+metrics["alignment"]+"；握持、手別與窗口接縫分項覆核，舊比例UNKNOWN保留。",
            "layers":[{"id":"COMPLETE_PARENT_ARM","label":"未改完整父手臂／非新人物圖層","image":rel(BASE/"inputs/source-arm-canonical1024.png"),"sha256":sha(BASE/"inputs/source-arm-canonical1024.png")},
                {"id":"COMPLETE_PARENT_WEAPON","label":"未改完整父劍／局部新窗可能改可見柄","image":rel(BASE/"inputs/source-weapon-canonical1024.png"),"sha256":sha(BASE/"inputs/source-weapon-canonical1024.png")},
                {"id":"CONTACT_WINDOW_RAW","label":"本次連續接觸窗原圖／部分場景","image":rel(job/"raw.png"),"sha256":sha(job/"raw.png")}],
            "diagnostics":[{"id":"R036-"+key,"label":label,"image":rel(path)} for key,label,path in diagnostics],
            "sources":[{"label":name,"path":rel(BASE/name)} for name in ["WORKFLOW.md","STATISTICS.md","checks/feature-report.json","checks/diagnostic-recipes.json","contracts/preflight-v1.json","reviews/astra-"+group+"-observations.json"]]}
        catalog["versions"].append({"id":"R036-"+group,"label":"R036 · "+group+"連續握持窗／研究來源","artifact_kind":"GENERATED_PARTIAL_CONTACT_WINDOW",
            "status":disposition,"review_ready":False,"owner_acceptance":"NOT_REVIEWED","record":rel(BASE/"WORKFLOW.md"),
            "models":{"orchestrator":"Existing Luna requested/observed gpt-6-luna","tool":"image_gen__imagegen","image_model":None,
                "note":"每組一次；底層image model未公開。新輸出是局部接觸窗，不算完整人物或動畫。"},
            "directions":{"SE":{"status":"CONTACT_WINDOW_ONLY","playback_allowed":False,"frames":[frame]}}})
    with (BASE/"checks/catalog-before-R036.json").open("xb") as stream:stream.write(before)
    before_path.write_bytes((json.dumps(catalog,ensure_ascii=False,indent=2)+"\n").replace("\n","\r\n").encode())
    print("Two R036 native-source entries registered in same viewer")


if __name__=="__main__":main()
