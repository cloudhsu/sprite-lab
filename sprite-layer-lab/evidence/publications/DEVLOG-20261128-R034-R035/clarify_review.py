"""Adopt actual Astra's bounded copy corrections; preserve prior author draft."""
from pathlib import Path
import json

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
read = lambda p: json.loads(p.read_text("utf-8-sig"))


def main():
    stories_path = BASE / "stories.json"; stories = read(stories_path); story = stories["stories"][0]
    metadata = APP / "evidence/publications/LAYER-SERIES/posts/L043/post.json"
    text_path = APP / story["folder"] / "發文內容.txt"
    formatted = lambda s: s["facebook"]+"\n\n"+"═"*22+"\nThreads：主文與依序回覆\n"+"═"*22+"\n\n"+"\n\n".join(s["threads"])+"\n"
    assert text_path.read_text("utf-8-sig")==formatted(story),"Preserve author edits"
    history = BASE / "history/before-copy-clarification";history.mkdir(parents=True)
    for p in [stories_path,metadata,text_path]:
        with (history/p.name).open("xb") as stream:stream.write(p.read_bytes())
    old="開始前，我們先驗合成器。拿一張已有上下露柄與指腹交界的握持參照，在手指後面放一條已知的紫色測試條。順序正確應該擋住它，刻意換錯順序則應該露出。"
    new="開始前，我們先驗合成器。這張已有上下露柄與指腹交界的握持參照，視角與目標手不同，只用來檢查疊色。在手指後面放一條已知的紫色測試條，刻意換錯順序時，它就會完整蓋到指腹上。"
    assert story["facebook"].count(old)==1
    story["facebook"]=story["facebook"].replace(old,new).replace("兩種順序與獨立公式的最大誤差都是0。","兩種順序與獨立公式的最大誤差都是0個8位元色階。")
    story["threads"][1]=story["threads"][1].replace("這只支持合成計算，","參照與目標手的視角不同。這只支持合成計算，")
    assert all(len(v)<=420 for v in story["threads"])
    story["flow_caption"]="紫條是已知診斷設計，非原劍：正序仍略透底色；反序時，紫條完整蓋到指腹上。"
    story["result_rows"]=[
        ["第一輪控制","指腹核心無alpha255，交集0，目標手部分割未執行。"],
        ["新控制","真重疊1,732px；兩序最大誤差0個8位元色階。"],
        ["人物對照","同一格、同一組臂手與劍，三種遮罩均退回。"],
        ["本輪成果","模型呼叫0；正式人物與動畫0。未知保留。"]]
    text_path.write_bytes(b"\xef\xbb\xbf"+formatted(story).encode())
    for path,value in [(stories_path,stories),(metadata,story)]:
        path.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+"\n").encode())
    with (BASE/"reviews/astra-initial-six-card-review.json").open("x",encoding="utf-8") as stream:
        json.dump({"source":"Actual existing Astra initial copy/six-card review;root transcription","sources_verified":26,
            "actual_images_seen":"All6native1080x1350PNG","status":"DRAFT_ALLOWED_AFTER_CLARIFICATIONS",
            "requests":["Do not imply positive support entirely invisible under fractionalalpha","State reference not same camera","Clarify one complete arm+weapon set,3maskscenarios","Specify target hand partitionNOT_RUN"],
            "root_applied":True,"research_values_or_hashes_changed":False,"final_corrected_cards_review":"PENDING"},stream,ensure_ascii=False,indent=2);stream.write("\n")
    print("Bounded copy/caption clarifications saved; no experiment changes")


if __name__=="__main__":main()
