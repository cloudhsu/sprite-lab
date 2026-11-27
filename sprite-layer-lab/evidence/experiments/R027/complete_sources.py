"""Complete observed source results without fitting or composing rejected art."""
from pathlib import Path
import collections
import hashlib
import json
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text(encoding="utf-8-sig"))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rel=lambda p:"../"+p.relative_to(APP).as_posix()


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    report=read(BASE/"checks/source-geometry-report.json")
    eligibility=read(BASE/"checks/assembly-eligibility.json")
    contract=read(BASE/"contracts/trial-v1.json")
    assert len(report["jobs"])==3 and not eligibility["group_B_eligible"]
    counts=collections.Counter(v["verdict"] for row in report["jobs"].values() for v in row["lengths"].values())
    assert counts=={"FAIL":3,"UNKNOWN_THRESHOLD_OVERLAP":2,"PASS_PROXY_INTERVAL_ONLY":2,"NOT_APPLICABLE_SINGLE_SOURCE":5}
    outcome={"id":"R027-OUTCOME","status":"COMPLETED_REJECTED_SOURCE_GROUPS","method_used":"0.21",
        "action":"atk01","direction":"SE","frame":"F03","image_calls":3,"raw_images":3,"automatic_retries":0,
        "candidate_source_groups":2,"groups":{"A":{"jobs":["FULL"],"calls":1,"verdict":"REJECT_SOURCE_SCALE"},
        "B":{"jobs":["ARM_HAND","WEAPON"],"calls":2,"verdict":"REJECT_SOURCE_SCALE","diagnostic_assembly_executed":False}},
        "component_source_candidates":3,"source_geometry_pass":0,"source_geometry_fail":3,
        "length_field_counts":dict(counts),"applicable_length_fields":7,
        "AI_RIGHT_supported":1,"AI_hand_unknown":1,"hand_not_applicable":1,"confirmed_wrong_hand":0,
        "AI_2D_finish_supported":3,"complete_sources_supported":3,"extra_parts_visible":0,
        "program_geometry_problem_images":3,"AI_visual_problem_images":3,
        "shared_observation_warning":"Program uses these AI points; same three images, not six independent failures",
        "new_input_masks":4,"new_output_masks":0,"diagnostic_composites":0,"new_final_character_frames":0,
        "new_animations":0,"owner_reviewed":0,"owner_accepted":0,"owner_acceptance":"NOT_REVIEWED",
        "model_info":{"configured_role_model":"gpt-6-luna","provider_returned_model":None,"backing_image_model":None},
        "selection":"REJECT_BOTH_SOURCE_POLICIES_KEEP_EXISTING_BASELINE",
        "limits":["One case and one attempt per job, persistent role, not blinded/independent",
            "Grouping, per-part output scope and relevant ref3 routing jointly changed; not pure layer-count attribution",
            "RIGHT-supported grasp posture is not actual sword contact or 3D reachability",
            "Two blade proxy passes do not certify whole weapon or final art"],
        "next_hypothesis":"NOT_RUN: explicit guide endcap centered on unchanged jPommel may reduce interpretation ambiguity; old failures remain"}
    save(BASE/"outcome.json",outcome)
    texts={
        "STATISTICS.md":"""# R027 統計與分母

兩個來源組候選：A完整臂手劍1call，B連續臂手＋完整劍2call；各一組，兩組皆退回。實際3次產圖、3張原生來源、0重試，不把三張拆件當三個獨立案例，也不把呼叫完成算美術成功。

| 項目 | 結果 | 分母與限制 |
| --- | --- | --- |
| 來源尺度 | 0通過、3失敗 | 3張來源；任一適用段確定FAIL即退回 |
| 適用長度欄 | 3 FAIL、2 UNKNOWN、2代理區間PASS | 7欄，共用端點、非獨立樣本 |
| 不適用長度欄 | 5 | 共同12欄中，單件不存在的量；不同於未知 |
| 手別 | 右手有支持1、未知1 | 2張含手來源；武器1張不適用 |
| 確認錯手 | 0 | 未知不當成已確認左手或右手 |
| 2D完成度／完整部件 | 各3有支持 | 不代替比例／位置／接合通過 |
| 程式問題影像／AI問題影像 | 各3 | 同三張來源；程式使用同次AI標點，不相加為6 |
| 導引mask／輸出mask | 4／0 | 前者保留完整與被擋投影；不是正式人物mask |
| 診斷合成／新人物／動畫 | 0／0／0 | 來源門檻失敗，沒有假造組合成果 |
| 使用者檢視／接受 | 0／0 | NOT_REVIEWED |

FULL四段51.97／77.94／63.53／185.38；前兩段估點範圍跨門檻，柄長FAIL，刃長代理區間PASS。ARM_HAND上臂123.65（導引49.55），確定FAIL；沒有同來源武器端點，肘到武器握點不適用。WEAPON柄長56.65（導引39.90）FAIL、刃長186.37（導引186.21）代理區間PASS。單位是固定全畫布轉回canonical1024的投影代理，非人體骨長。

WEAPON端帽中心位置誤差16.26±2.45，確定超過12px；軸線中心偏距0.44，保守上界5.15，3px門檻未認證。上界大於3不直接算確定彎劍。原圖1254×1254 RGBA，要求1024；原圖未改。角色實際配置gpt-6-luna，影像底層模型UNKNOWN。
""",
        "ASSESSMENT.md":"""# R027 改善、缺口與下一步

本輪未產生可採用新人物。A完整來源與B拆件來源組皆退回；不以1對1的小樣本估泛化成功率。B的成本是2次產圖，A是1次，尚沒有成功格可計每成功格成本。

已改善的是來源分組可追溯：同一mesh／相機，臂手與武器分別完整渲染，再用深度重組核對原FULL。300個原被臂手遮住的武器投影像素保留，其中212個被手塊遮住；這是輸入導引證據，不是AI成功成果。武器只取原握持參考中的金屬材質片，未帶入皮膚。連續臂手避免新增腕縫；右手可見形態獲Astra支持，姿態與長度仍須另查。

不足在回圖幾何。ARM_HAND袖根／肘位置及上臂長度明顯失敗；WEAPON刃長接近但柄尾太遠。單一平移不能修正內部比例，不縮放、不移劍塞入拳頭。必要來源門檻未過，因此不進輸出mask或零變換診斷合成；握持接觸保持未驗證。

量測將單件不適用與看不見分開，禁止以掌中心或導引點補握點。補核另外包含原量測未列出的武器衍生握點位置、2D完成度、完整性與多餘部件；保留generation-bound量測程式不變。武器軸的保守上界只在AI估點半徑條件下成立，不是統計信賴區間、整把劍的剛性或3D證明。

後見線索：原R004握柄只有jPommel到jGuard的圓柱，沒有獨立端帽mesh。WEAPON回圖皮革／金屬交界較接近舊jPommel，裝飾端帽中心向外偏。這與模型可能在原柄底外加端帽相容，單張不能證明原因，原端帽中心FAIL不改。下一輪R028只比較完整武器導引：新控制保留原握柄；處理組讓可見端帽以原jPommel為中心。固定G／T／軸、中心到護手距離、畫布、提示詞、材質片；記導引像素差與回圖端帽中心及材質交界。此為NOT_RUN，另作精確預審。

本輪是分組＋輸出範圍＋參考路由共同變更的實際製作政策比較，不宣稱只加圖層有效。現行64格基線不算新方法八方向驗證；肩臂、鞋別、透明邊與跨格品質缺口仍在。與R026合併評估L039新日誌，保留失敗與下一輪假設。
""",
        "REPRODUCE.md":"""# R027 儲存來源重播

另建runtime/REPLAY-R027-*，複製analyze_sources.py、measure_parts.py、check_assembly_eligibility.py、contracts/trial-v1.json，三份原生raw與對應astra-*-observations.json，三張01-ROLE-target1024.png、checks/guide-render-report.json及contracts所需路徑。建立checks／previews後依序執行三程式；不改凍結實驗，不呼叫模型。

比對raw-pixel-report、source-geometry-report、assembly-eligibility三JSON及三底、共座標窗、來源對照板PNG之hash。只重播同一原圖與同一AI標點的處理，不能重現生成隨機性，也不是獨立重測手別。Python／Pillow／numpy／字型版本相同時要求位元相等。導引可另由prepare_guides.py讀凍結R004mesh／camera／renderer驗證；不得覆寫既有input。
"""}
    for name,text in texts.items():
        with (BASE/name).open("x",encoding="utf-8") as stream:stream.write(text)
    workflow=BASE/"WORKFLOW.md"
    history=BASE/"history/before-completion";history.mkdir(parents=True)
    (history/"WORKFLOW-v2.md").write_bytes(workflow.read_bytes())
    workflow.write_text("""# R027：生成分組與相關材質參考

文件ID：R027-WORKFLOW｜版本3｜2026-11-27｜狀態：COMPLETED_REJECTED_SOURCE_GROUPS｜root整合／既有Astra覆核／使用者未接受。

1. 固定問題與預算：同SE/F03，新A完整臂手劍1call，B連續臂手1call＋完整劍1call，各一來源組。分組、輸出範圍與相關參考路由共同改變，不能歸因純圖層數。
2. 從同一凍結mesh／camera獨立渲染完整臂手及武器；深度重組RGBA等於原FULL，保留手後柄段與300個被擋投影像素；不是裁可見ID。保存4張輸入mask。
3. FULL／ARM_HAND用原握持參考；WEAPON只用同來源的無皮膚金屬片。Astra實看確認；保留來源hash、裁框、貼圖座標。
4. 凍結全畫布像素中心映射、適用量點及容差。ARM_HAND沒有武器端點，肘到武器握點不適用；實際抓握軸看不清則UNKNOWN，禁止補點。
5. 既有Astra審三個實際packet、42個bound檔、角色及目的地保護，建立3個有界allowance。標準單元測試60項通過；每job一次、零重試，先FULL、後ARM_HAND、再WEAPON，前次exact artifact映射後才能派下一個。
6. 同一Luna完成三次，均1254RGBA，原樣保存。root待第三個job已送出才看前兩張，未據回圖更改條件。實際呼叫、prompt、有序refs、角色配置與exact artifact／raw hash逐一核對；影像底層模型UNKNOWN。額度用完後關閉本輪allowance，hold維持active。
7. Astra逐張看原生圖後標點：FULL手別UNKNOWN，柄長FAIL；ARM_HAND右手可見形態獲支持，上臂過長；WEAPON刃長代理區間PASS、柄長與柄尾位置FAIL。程式按同次AI標點計算，三張不是六個獨立失敗。
8. 補核握點位置、完整性／2D完成度／多餘部件、軸線保守上界；保留bound量測不變。三張都不具備診斷試組條件，因此0輸出mask、0診斷合成、0新人物／動畫。來源失敗圖仍在同一檢視器，清楚標非成品。
9. 後見檢查發現原握柄導引無獨立端帽。記為R028待測假設，原FAIL不改；不縮劍、不移劍套拳、不擴八方向。與R026合併成有新內容的L039草稿，封存前由既有Astra覆核。

```mermaid
flowchart TD
  A["1 固定兩種來源政策"]
  B["2 同mesh獨立渲染完整部件"]
  C["3 依部件路由參考"]
  D["4 凍結三call與判準"]
  E["5 既有Luna依序各一次"]
  F["6 原生觀測與適用量測"]
  G["7 來源失敗停止組合"]
  H["8 保存失敗與端帽待測假設"]
  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  G --> H
```

![實際導引及AI來源，各部件分開顯示、沒有組合](previews/guide-and-source-roles.png)

改善：完整來源與隱藏段可追溯，手別／比例／實際接觸分開；不足：兩政策都無可用來源，尚未提高最終合成成功率。詳見[統計](STATISTICS.md)、[去留](ASSESSMENT.md)、[重播](REPRODUCE.md)。
""",encoding="utf-8")
    catalog_path=APP/"viewer/catalog.json";before=catalog_path.read_bytes();catalog=json.loads(before)
    assert not any(v["id"].startswith("R027-") for v in catalog["versions"])
    baseline=next(v for v in catalog["versions"] if v["id"]=="R016-V002")
    phase=next(f for f in baseline["directions"]["SE"]["frames"] if f["id"]=="F03")
    labels={"FULL":"完整臂手劍／A組1call","ARM_HAND":"連續臂手／B組之1","WEAPON":"完整劍／B組之2"}
    notes={"FULL":"手別UNKNOWN；柄長FAIL，兩段臂鏈跨門檻未知。","ARM_HAND":"右手可見形態有支持，上臂過長；未驗實際持劍接觸。","WEAPON":"刃長接近，柄長及柄尾位置FAIL；沒有手，手別不適用。"}
    for role,job_id in contract["job_ids"].items():
        job=BASE/"attempts"/job_id
        frame={"id":"F03","phase":"舉劍過頭／失敗來源","duration_ms":140,"image":rel(job/"raw.png"),"source_only":True,
            "primary_label":"原生部件來源／未採用，沒有最終合成","verdict":"FAIL_SOURCE_SCALE","note":notes[role],
            "layers":[{"id":role,"label":labels[role]+"／原圖","image":rel(job/"raw.png"),"sha256":sha(job/"raw.png")}],
            "diagnostics":[{"id":"R027-sources","label":"實際導引與三份來源／分開顯示，非合成","image":rel(BASE/"previews/guide-and-source-roles.png")},
                {"id":"R027-target","label":"本部件完整3D導引／非成果","image":rel(BASE/"inputs"/f"01-{role}-target1024.png")},
                {"id":"R027-bg","label":"原生raw三底／未清理","image":rel(BASE/"previews"/f"{role}-raw-three-backgrounds.png")},
                {"id":"R027-window","label":"固定共同座標窗／沒有fit","image":rel(BASE/"previews"/f"{role}-source-canonical-window.png")}],
            "sources":[{"label":label,"path":rel(file)} for label,file in [("逐步流程",BASE/"WORKFLOW.md"),("執行契約 v1",BASE/"contracts/trial-v1.json"),
                ("實際封包",job/"tool-packet.json"),("執行映射與模型",job/"selected-execution-evidence.json"),("原生觀測",BASE/"reviews"/f"astra-{role}-observations.json"),
                ("分角色量測",BASE/"checks/source-geometry-report.json"),("必要試組條件",BASE/"checks/assembly-eligibility.json"),("分母與成本",BASE/"STATISTICS.md")]],
            "scene_mesh":phase.get("scene_mesh"),"motion_reference":phase.get("motion_reference")}
        catalog["versions"].append({"id":"R027-"+role,"label":"R027 "+labels[role],"artifact_kind":"MODEL_COMPONENT_SOURCE",
            "status":"REJECTED_SOURCE_NO_COMPOSITE","review_ready":False,"owner_acceptance":"NOT_REVIEWED","record":rel(BASE/"WORKFLOW.md"),
            "models":{"orchestrator":"gpt-6-luna（實際turn配置）","tool":"image_gen__imagegen","image_model":None,"note":"三call屬兩個來源組；沒有新人物／動畫。"},
            "note":notes[role],"directions":{"SE":{"status":"FAIL_SOURCE_SCALE","playback_allowed":False,"sequence_label":"單格來源／無新動畫","note":notes[role],"frames":[frame]}}})
    (BASE/"checks/catalog-before-R027.json").write_bytes(before)
    catalog_path.write_bytes((json.dumps(catalog,ensure_ascii=False,indent=2)+"\n").encode())
    save(BASE/"checks/catalog-R027.json",{"status":"PASS","versions_added":3,"new_final_frames":0,"catalog_sha256":sha(catalog_path)})
    sys.path.insert(0,str(APP/"tools"));from record_workflow_step import record_event
    common={"round_id":"R027","actor":"root+existing Luna/Astra","action":"atk01","direction":"SE","frame":"F03"}
    for suffix,stage,execution,verdict,operation,outputs in [
        ("S04-ALL-RAW","generate","DONE","REVIEW","Retain all three exact native artifacts; close consumed allowances",["contracts/hold-close-receipt.json"]),
        ("S05-SOURCE-REVIEW","frame_review","DONE","FAIL","Review each part, distinguish role-inapplicable fields and unknown observations",["checks/source-geometry-report.json","checks/assembly-eligibility.json","outcome.json"]),
        ("S06-STOP-COMPOSITION","compose","STOPPED","NOT_APPLICABLE","Reject both source-group policies before masks or identity diagnostic",["ASSESSMENT.md","STATISTICS.md","WORKFLOW.md"])]:
        record_event(APP,{**common,"event_id":"R027-"+suffix,"stage":stage,"execution":execution,"verdict":verdict,"operation":operation,
            "reason":"3raw/2candidate groups, all sources scaleFAIL; unknown does not pass; no final art",
            "inputs":["evidence/experiments/R027/contracts/trial-v1.json"],"outputs":["evidence/experiments/R027/"+p for p in outputs],"checks":[]})
    registry_path=APP/"evidence/workflows/report-sources.json";registry=read(registry_path)
    for label,name in [("statistics","STATISTICS.md"),("assessment","ASSESSMENT.md"),("reproduce","REPRODUCE.md")]:
        registry["sources"].append({"method":"R027-"+label,"source_md":"evidence/experiments/R027/"+name})
    registry_path.write_bytes((json.dumps(registry,ensure_ascii=False,indent=2)+"\n").encode())
    print(json.dumps({"status":"SOURCE_STAGE_RECORDED","calls":3,"source_groups":2,"new_final_frames":0}))


if __name__=="__main__":main()
