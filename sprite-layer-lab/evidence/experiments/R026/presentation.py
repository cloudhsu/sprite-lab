"""Show native sources and fixed canonical inverse in the existing viewer."""
from pathlib import Path
import hashlib
import json
from PIL import Image,ImageDraw,ImageFont

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rel=lambda p:"../"+p.relative_to(APP).as_posix()


def main():
    contract=json.loads((BASE/"contracts/trial-v1.json").read_text(encoding="utf-8"))
    panels=[("Guide／完整來源目標",Image.open(BASE/"inputs/01-RIGHT-target1024.png").convert("RGBA"))]
    for group in "AE":
        source=Image.open(BASE/"attempts"/f"R026-SE-F03-RIGHT-{group}-A01/raw.png").convert("RGBA")
        space=contract["coordinate_mapping"][group]
        canonical=Image.new("RGBA",(1024,1024),(0,0,0,0))
        canonical.paste(source.resize((space["side"],space["side"]),Image.Resampling.NEAREST),tuple(space["origin"]))
        panels.append((group+"／固定逆映射，未採用",canonical))
    board=Image.new("RGBA",(1050,735),"#eef2ef");draw=ImageDraw.Draw(board);font=ImageFont.truetype("C:/Windows/Fonts/msjh.ttc",18)
    for i,(label,image) in enumerate(panels):
        bg=Image.new("RGBA",image.size,"#007f7f");bg.alpha_composite(image)
        crop=bg.crop((390,130,700,780));board.alpha_composite(crop,(i*350+15,40));draw.text((i*350+15,10),label,font=font,fill="#203e43")
        if i:
            path=BASE/"previews"/("AE"[i-1]+"-source-canonical-window.png");assert not path.exists();crop.save(path)
    draw.text((15,704),"共同canonical1024裁窗[390,130,700,780)，倍率與原點皆事前固定；沒有bbox fit。",font=font,fill="#203e43")
    pair=BASE/"previews/guide-A-E-same-canonical-window.png";assert not pair.exists();board.save(pair)
    path=APP/"viewer/catalog.json";before=path.read_bytes();catalog=json.loads(before)
    assert not any(v["id"].startswith("R026-") for v in catalog["versions"])
    baseline=next(v for v in catalog["versions"] if v["id"]=="R016-V002")
    phase=next(f for f in baseline["directions"]["SE"]["frames"] if f["id"]=="F03")
    for group in "AE":
        job=BASE/"attempts"/f"R026-SE-F03-RIGHT-{group}-A01"
        frame={"id":"F03","phase":"舉劍過頭／來源未採用","duration_ms":140,"image":rel(job/"raw.png"),"source_only":True,
            "primary_label":"原始完整部件／來源比例失敗，沒有最終合成","verdict":"FAIL_SOURCE_SCALE",
            "note":"兩張2D完成度有支持；手別UNKNOWN，臂鏈與柄長仍FAIL。固定整畫布比較，不依回圖fit。",
            "layers":[{"id":"RIGHT_COMPLETE","label":"原生完整來源／手別尚未支持","image":rel(job/"raw.png"),"sha256":sha(job/"raw.png")}],
            "diagnostics":[{"id":"R026-pair","label":"同canonical裁窗／事前固定逆映射","image":rel(pair)},
                {"id":"R026-inputs","label":"兩組完全共用四參考／非成品","image":rel(BASE/"previews/task-directive-inputs.png")},
                {"id":"R026-target","label":"本組實際3D輸入／非成果","image":rel(BASE/"inputs/01-RIGHT-target1024.png")},
                {"id":"R026-backgrounds","label":"原生raw三底／未清理","image":rel(BASE/"previews"/f"{group}-raw-three-backgrounds.png")},
                {"id":"R026-full-canonical","label":"完整固定逆映射畫布／非正式人物","image":rel(BASE/"previews/guide-A-E-canonical.png")}],
            "sources":[{"label":label,"path":rel(file)} for label,file in [("逐步流程",BASE/"WORKFLOW.md"),("執行契約 v1",BASE/"contracts/trial-v1.json"),
                ("唯一任務句差異",BASE/"checks/single-factor-report.json"),("實際封包",job/"tool-packet.json"),("執行映射與模型",job/"selected-execution-evidence.json"),
                ("原生觀測與UNKNOWN",BASE/"reviews"/f"astra-{group}-observations.json"),("可空值量測",BASE/"checks/geometry-report.json")]],
            "scene_mesh":phase.get("scene_mesh"),"motion_reference":phase.get("motion_reference")}
        catalog["versions"].append({"id":"R026-"+group,"label":"R026 "+group+(" · 依圖生成新控制" if group=="A" else " · 原位材質重繪指令"),
            "artifact_kind":"MODEL_COMPONENT_SOURCE","status":"REJECTED_SOURCE_NO_COMPOSITE","review_ready":False,"owner_acceptance":"NOT_REVIEWED","record":rel(BASE/"WORKFLOW.md"),
            "models":{"orchestrator":"gpt-6-luna（實際turn配置）","tool":"image_gen__imagegen","image_model":None,"note":"2raw、0新人物／動畫；底層影像模型UNKNOWN。"},
            "note":"原生來源與canonical診斷分開，兩張未採用，沒有新連播。",
            "directions":{"SE":{"status":"FAIL_SOURCE_SCALE","playback_allowed":False,"sequence_label":"單格失敗來源／沒有新動畫","note":"手別UNKNOWN不算RIGHT通過。","frames":[frame]}}})
    with (BASE/"checks/catalog-before-R026.json").open("xb") as stream:stream.write(before)
    path.write_bytes((json.dumps(catalog,ensure_ascii=False,indent=2)+"\n").encode())
    print(json.dumps({"source_entries":["R026-A","R026-E"],"new_final_frames":0}))


if __name__=="__main__":main()
