"""Register native sources and actual point diagnostics in the single viewer."""
from pathlib import Path
import hashlib
import json
from PIL import Image,ImageDraw,ImageFont

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text(encoding="utf-8-sig"))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rel=lambda p:"../"+p.relative_to(APP).as_posix()


def point_preview(row,contract,raw):
    font=ImageFont.truetype("C:/Windows/Fonts/msjh.ttc",14)
    palette={"pommel":"#ff9f1a","guard":"#ff40d0","tip":"#5fff70"}
    mapping=row["coordinate_mapping"]
    sample=Image.open(raw).convert("RGBA").resize((mapping["side"],mapping["side"]),Image.Resampling.NEAREST)
    canonical=Image.new("RGBA",(1024,1024),(0,0,0,0));canonical.paste(sample,tuple(mapping["origin"]))
    image=Image.new("RGBA",(1024,1024),"#007f7f");image.alpha_composite(canonical);draw=ImageDraw.Draw(image)
    for name,color in palette.items():
        target=contract["geometry"]["target_points"][name]
        x,y=target;draw.line((x-4,y,x+4,y),fill="#ffffff",width=1);draw.line((x,y-4,x,y+4),fill="#ffffff",width=1)
        actual=row["points"][name]
        if actual["xy"] is None:continue
        x,y=actual["xy"];r=max(actual["radius"],1)
        draw.ellipse((x-r,y-r,x+r,y+r),outline=color,width=1)
        if name=="pommel":
            draw.line((x+3,y-3,x+15,y-10),fill=color,width=1);draw.text((x+19,y-17),name,font=font,fill=color)
        else:draw.text((x+9,y-6),name,font=font,fill=color)
    boundary=row["secondary_material_boundary"]
    if boundary["xy"] is not None:
        x,y=boundary["xy"];draw.rectangle((x-2,y-2,x+2,y+2),outline="#5edcff",width=1)
        draw.line((x-3,y+3,x-26,y+15),fill="#5edcff",width=1);draw.text((x-70,y+16),"seam",font=font,fill="#5edcff")
    return image.crop((390,130,700,780))


def main():
    report=read(BASE/"checks/geometry-report.json");contract=read(BASE/"contracts/trial-v1.json")
    catalog_path=APP/"viewer/catalog.json";before=catalog_path.read_bytes();catalog=json.loads(before)
    assert not any(v["id"].startswith("R029-") for v in catalog["versions"])
    for group,row in report["groups"].items():
        job=BASE/"attempts"/f"R029-SE-F03-WEAPON-{group}-A01";raw=job/"raw.png"
        assert sha(raw)==row["raw_sha256"]
        dest=BASE/"previews"/(group+"-actual-points-canonical.png");assert not dest.exists();point_preview(row,contract,raw).save(dest)
        hilt=row["lengths"]["pommel_guard"];blade=row["lengths"]["guard_tip"]
        number=lambda value:"UNKNOWN" if value is None else f"{value:.2f}"
        note=f"柄長{number(hilt['value'])}／刃長{number(blade['value'])}；{row['scale_verdict']}。手別不適用；原生來源，非新人物。"
        frame={"id":"F03","phase":"舉劍過頭／武器來源試驗","duration_ms":140,"image":rel(raw),"source_only":True,
            "primary_label":"原生完整武器／固定視窗來源試驗，非人物合成","verdict":row["source_verdict_from_review"],"note":note,
            "layers":[{"id":"WEAPON","label":"完整武器原圖／沒有手臂","image":rel(raw),"sha256":sha(raw)}],
            "diagnostics":[{"id":"R029-guides","label":"兩組實際視窗及灰上下文／非AI成果","image":rel(BASE/"previews/actual-guide-viewports.png")},
                {"id":"R029-pair","label":"本輪導引與AI來源／固定全畫布映射","image":rel(BASE/"previews/guide-and-source-viewports.png")},
                {"id":"R029-target","label":"本組完整武器導引／非成果","image":rel(BASE/"inputs"/f"01-{group}-target1024.png")},
                {"id":"R029-points","label":"彩圈實際點／半徑顯示最小1px；白十字導引、青方塊次要接縫","image":rel(dest)},
                {"id":"R029-backgrounds","label":"原生raw三底／未清理alpha","image":rel(BASE/"previews"/f"{group}-raw-three-backgrounds.png")},
                {"id":"R029-material","label":"參考2材質／非姿勢與比例依據","image":rel(BASE/"inputs/02-material-only.png")},
                {"id":"R029-swatches","label":"參考3金屬片／非武器布局","image":rel(BASE/"inputs/03-weapon-finish-swatches.png")},
                {"id":"R029-context","label":"參考4灰身體／不輸出人物像素","image":rel(BASE/"inputs"/f"04-{group}-body1024.png")}],
            "sources":[{"label":label,"path":rel(path)} for label,path in [("逐步流程",BASE/"WORKFLOW.md"),("執行契約 v1",BASE/"contracts/trial-v1.json"),
                ("端帽中心與次要接縫讀法",BASE/"contracts/observation-addendum-v1.json"),("實際封包",job/"tool-packet.json"),("實際執行映射與模型",job/"selected-execution-evidence.json"),
                ("原生觀測",BASE/"reviews"/f"astra-{group}-observations.json"),("量測與條件式軸上界",BASE/"checks/geometry-report.json"),("結果統計",BASE/"STATISTICS.md")]]}
        catalog["versions"].append({"id":"R029-"+group,"label":"R029 "+group+(" · 全畫布新控制" if group=="A" else " · 固定352近景"),
            "artifact_kind":"MODEL_COMPONENT_SOURCE","status":"SOURCE_TRIAL_NOT_CHARACTER","review_ready":False,"owner_acceptance":"NOT_REVIEWED","record":rel(BASE/"WORKFLOW.md"),
            "models":{"orchestrator":"gpt-6-luna（實際turn配置）","tool":"image_gen__imagegen","image_model":None,"note":"底層模型UNKNOWN；原圖與人物成果分開計數。"},
            "note":note,"directions":{"SE":{"status":row["source_verdict_from_review"],"playback_allowed":False,"sequence_label":"單格武器來源／無新動畫","frames":[frame]}}})
    with (BASE/"checks/catalog-before-R029.json").open("xb") as stream:stream.write(before)
    catalog_path.write_bytes((json.dumps(catalog,ensure_ascii=False,indent=2)+"\n").encode())
    with (BASE/"checks/catalog-R029.json").open("x",encoding="utf-8") as stream:json.dump({"status":"PASS","versions_added":2,"new_final_frames":0,"catalog_sha256":sha(catalog_path)},stream,indent=2);stream.write("\n")
    print("R029 native sources/guide/actual-point diagnostics added, no playback or final art")


if __name__=="__main__":main()
