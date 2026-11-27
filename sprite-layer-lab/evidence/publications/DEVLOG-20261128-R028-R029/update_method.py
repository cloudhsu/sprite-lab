"""Adopt interpretation/provenance safeguards, retain framing as experimental."""
from pathlib import Path
import hashlib

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]


def main():
    history=BASE/"history/method-0.22";history.mkdir(parents=True)
    for name in ["METHOD.md","00_START_HERE.md","EXPERIMENT_PLAN.md"]:
        p=APP/name;(history/name).write_bytes(p.read_bytes());s=p.read_text("utf-8-sig")
        if name=="METHOD.md":
            assert hashlib.sha256(p.read_bytes()).hexdigest()=="e4d6de44c9f78140b3eb81d9baea503895c152c7dc1b1ee82e2f836b807950da"
            s=s.replace("版本：0.22","版本：0.23",1).replace("日期：2026-11-27","日期：2026-11-28",1)
            s+="""

## 0.23 部件近景的幾何、可觀測性與完整產物路徑（R028／R029）

R028明確端帽導引只帶來名目局部改善，A尺度FAIL、BUNKNOWN；R029兩組共用此網格，新全畫布A對固定352近景B，各1call。B一張完整武器的兩投影長度、必要位置及三點軸上界有支持，A仍UNKNOWN。保留B作後續來源候選，沒有手劍接觸、正式人物、動畫或使用者接受。近景呈現仍EXPERIMENTAL，不宣稱提高了已實測整格成功率或全方向有效。

部件生成可用事前固定的局部視窗，來源完整像素和被截上下文要分開核對。R029完整武器2852alpha像素全保留，灰身體僅25.27%留下，提示詞明示截斷；輸入占比、最近鄰取樣及上下文共同改變，不歸因純放大、注意力或新增3D細節。部件圖層數仍依相位／視角，不將本例武器拆分當唯一模板。

生成坐標、原生觀測、固定inverse和最終合成分開。觀測canvas須與實際raw尺寸相同；點位與半徑只按契約換算一次。更小canonical估點半徑是可觀測性支持，不等於畫得更直：R029B三點中央偏距0.48略大於A0.42，上界2.62通過亦受半徑縮小影響。仍保留估點條件、UNKNOWN、代理量語義與原容差，不以名目數值或軟化門檻取代認證。

帽中心、材質接縫與最外緣不可互換。純武器手別不適用；一張武器來源有支持不推手臂比例、右手、握持遮擋或肩甲接合。B皮革細節較簡略，跨部件／跨格造型仍須實圖比較。完整來源必要檢查與「本輪不許可試組」的範圍布林分欄，不把scope限制本身計成圖像錯誤。

產物來源須核實際同turn／call的結構化output_hint完整路徑，不只檔名。未知／多路徑／同名不同目錄都維持下一工作封鎖；核實原始artifact與raw及呼叫收據hash相同，不glob找最新圖。R029保留原bound capture，以追加唯讀工具與root送B前條件補核，兩次實際call皆完成；後續工作應沿此完整路徑要求。舊basename讀法不回寫成較強歷史證據。

原RGB純藍／純白不自動等於可見污染，先看實際alpha合成與同座標多底。R029B兩個原生示例alpha1，三底各通道最大改變1；三底及所看原生刃緣未見連續暈帶，原RGBA沒有修剪。這是本來源與所看視圖的證據，不認證全部像素或其他格。警示／像素值／可見性／使用者接受各自保留，不能為消旗刪合法亮面或alpha。

來源：[R028](evidence/experiments/R028/WORKFLOW.md)、[R029流程](evidence/experiments/R029/WORKFLOW.md)、[統計](evidence/experiments/R029/STATISTICS.md)、[固定inverse量測](evidence/experiments/R029/checks/geometry-report.json)、[實際alpha示例](evidence/experiments/R029/checks/alpha-sample-contribution.json)。R029實際生成使用0.22，舊方法快照與hash保留；本節採用方法解讀、尺寸核對及來源追溯改善，完整角色的下一步仍是臂手來源與實際組合驗證。
"""
        elif name=="00_START_HERE.md":
            s=s.replace("版本0.22","版本0.23",1).replace("2026-11-27｜維護root","2026-11-28｜維護root",1).replace("狀態R028來源對照完成","狀態R029一張武器來源代理支持",1)
            paragraph="""2026-11-28 R029全畫布A／固定352近景B各1call：A柄長／端帽位置UNKNOWN，B兩長度、必要位置與軸上界有支持，保留作後續來源候選。B柄長41.05對目標39.90、刃長186.28對186.21；仍0新人物／動畫／使用者接受。METHOD0.23採用原生canvas核對、可觀測性解讀及完整output_hint路徑追溯，近景政策未升通用預設。[來源與標點](http://127.0.0.1:8765/viewer/?v=R029#version=R029-B&direction=SE&frame=0&inspection=R029-points) · [流程](evidence/experiments/R029/WORKFLOW.md) · [統計](evidence/experiments/R029/STATISTICS.md) · [L040日誌](devlogs/index.html)（草稿製作中）。

"""
            lines=s.splitlines(keepends=True);lines.insert(4,paragraph);s="".join(lines)
        else:
            s=s.replace("版本：0.17","版本：0.18",1).replace("日期：2026-11-27","日期：2026-11-28",1).replace("[METHOD.md](METHOD.md) 0.22","[METHOD.md](METHOD.md) 0.23",1)
            s+="""

## 2026-11-28 R029來源支持與R030臂手提案

R029新A全畫布與B固定352近景各1call，B完整武器必要幾何代理有支持，A仍UNKNOWN；B原生多底／所看刃緣未見連續暈。保留原圖與預定inverse，不改raw或把它算新人物。R028＋R029共4call／4來源，1尺度FAIL、2UNKNOWN、1代理支持，不推一般成功率；L040以這段真實演化及限制製作草稿。

R030提案NOT_RUN：連續ARM_HAND完整導引的新全畫布控制，對照事前固定局部視窗。整臂／手掌／袖根及肘必須保留；原canonical尺寸與位置判準、右手形態／實際握姿分開查。握軸看不清仍未知，不從掌中心、導引或武器端點填造；沒有同來源武器的肘到握點不適用。ROI及截斷灰context只由導引選、事前說明；實際prompt、預算及完整output_hint核對須既有Astra新預審。

必要臂手來源有支持後，才另預審R029B武器與臂手的實際零變換握持／遮擋、肩甲貼合；不能先移劍套拳或拉長骨段。其他身體／鞋別／透明邊／跨格、固定地面／pivot／位移／非等速／動作銜接缺口保持，逐步驗證新atk01八方向。其他動作仍按既有清單；舊64格不計新方法驗收。
"""
        p.write_bytes(s.encode())
    print("METHOD0.23 working rules and next arm-source plan drafted; generation used0.22 retained")


if __name__=="__main__":main()
