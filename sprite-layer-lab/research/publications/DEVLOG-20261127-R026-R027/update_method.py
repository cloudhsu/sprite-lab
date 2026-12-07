"""Advance maintained interpretation rules, not generation quality claims."""
from pathlib import Path

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]


def main():
    history=BASE/"history/method-0.21";history.mkdir(parents=True)
    for name in ["METHOD.md","00_START_HERE.md","EXPERIMENT_PLAN.md"]:
        path=APP/name;data=path.read_bytes();(history/name).write_bytes(data)
        text=data.decode("utf-8-sig")
        if name=="METHOD.md":
            assert "版本：0.21" in text
            text=text.replace("版本：0.21","版本：0.22",1)
            text+="""

## 0.22 完整部件分組、角色適用性與組合前證據（R026／R027）

R026只換一段任務開句，兩張皆來源FAIL；原位重繪句在該對較近仍不可用，未升生產預設。R027比較完整臂手劍1call與連續臂手＋完整劍2call，兩個來源組都退回；同時改了部件輸出範圍和相關參考路由，不歸因純圖層數。這節採用記錄與檢查改善，沒有證明新生成政策提高合成成功率。

部件導引從同一mesh／相機各自完整渲染，保留其被其他部件遮住的區段；再用深度重組核對原導引。不能以可見ID裁圖冒充完整來源。材質、握持、位置參考按用途路由，保存來源hash、裁框、順序與實際prompt；3D僅供定位與比較，不貼入正式圖。

按來源角色宣告適用量測。純武器手別不適用；只有臂手時，沒有武器端點可推握點，肘到武器握點也不適用。實際拳內握軸若看不清則UNKNOWN，不以掌中心、導引點或另一張來源填造。只有真實組合後，才可把實際武器端點衍生的握點與臂手肘點量作跨來源診斷；仍要另外檢視手指／柄遮擋與接觸，不能把跨來源幾何量當握住的證明。

進零變換診斷組合前，必要來源尺度、位置、部件完整性、2D完成度、多餘部件、手別及適用軸線證據都應有支持；單一review布林不能代替這些條件。未知不過門檻。既有bound程式漏列的握點位置可另加有來源hash的補核，不回寫已呼叫的契約。軸線中心偏距與其估點不確定性分欄：在端點非退化且投影分數t∈[0,1]時，d0+rG+|1-t|rP+|t|rT為條件式保守上界；僅在上界不超門檻時提供三代理點軸線支持。上界超門檻是未認證，不直接證明彎劍；不認證整刃剛性、統計信賴或3D可達性。

來源組、產圖呼叫、原圖、適用量欄、輸入mask、輸出mask、診斷合成、正式人物與使用者接受分別計數。R027共3call／3raw屬兩組，7適用長度欄為3FAIL／2UNKNOWN／2代理區間PASS，另5欄單件不適用；共用點不當獨立樣本，程式與AI使用同張圖不把問題數相加。右手形態支持1、手別未知1、純武器不適用1；0新合成／人物／動畫。原64格仍是既有基線，不能算新方法八方向驗證。

後見端帽導引缺口只能另輪測試；不重定義舊柄尾、不放寬容差來改判。原圖和失敗保留，修正追加。詳見[R026](evidence/experiments/R026/WORKFLOW.md)、[R027流程](evidence/experiments/R027/WORKFLOW.md)、[統計](evidence/experiments/R027/STATISTICS.md)、[補核](evidence/experiments/R027/checks/assembly-eligibility.json)。使用者美術接受仍為0。
"""
        elif name=="00_START_HERE.md":
            text=text.replace("版本0.21","版本0.22",1).replace("狀態R025來源對照完成","狀態R026／R027來源對照完成",1)
            lines=text.splitlines(keepends=True)
            insert="""2026-11-27 R026／R027合計5call、5raw，四個來源組均未採用。R027完整臂手劍1call對連續臂手＋完整劍2call：右手形態支持不等於比例或接觸通過，三份來源皆尺度FAIL。METHOD0.22採用完整部件／角色適用性／組合前補核；0新人物／動畫。下一輪R028端帽導引假設未執行。[來源檢視](http://127.0.0.1:8765/viewer/?v=R027#version=R027-ARM_HAND&direction=SE&frame=0&inspection=R027-sources) · [逐步流程](evidence/experiments/R027/WORKFLOW.md) · [統計](evidence/experiments/R027/STATISTICS.md) · [第39篇日誌](devlogs/index.html)（草稿）。

"""
            lines.insert(4,insert);text="".join(lines)
        else:
            text=text.replace("版本：0.15","版本：0.16",1).replace("日期：2026-11-19","日期：2026-11-27",1)
            text=text.replace("目前方法來源：[METHOD.md](METHOD.md) 0.16","目前方法來源：[METHOD.md](METHOD.md) 0.22",1)
            text+="""

## 2026-11-27 R026／R027結果與R028端帽導引假設

R026任務開句兩張皆退回；R027完整臂手劍1call與連續臂手＋完整劍2call兩組也退回，0新合成／人物／動畫。METHOD0.22只採用完整渲染、適用性與必要來源補核；L039合併記錄這兩輪，避免一個小改動一篇。既有64格／745ms不算新方法驗證，其他動作規劃保留。

R028優先只測完整武器：新控制沿用原握柄導引，處理組在原jPommel為中心畫明確灰端帽；固定G／T／軸、端帽中心至護手距離、畫布、提示詞與材質片，保留局部顏色／外輪廓像素差。各1call、0重試；原生觀測端帽中心與皮革交界分開記，不能事後換點推翻R027。局部幾何改變亦包含顏色和輪廓，結論限這項具體導引變更。此為NOT_RUN，須新契約與既有Astra精確預審，再按hold核准目的地派送。若仍失敗，停止該局部導引假設，回評來源政策，不盲擴八方向。
"""
        path.write_bytes(text.encode("utf-8"))
    print("Maintained METHOD0.22 draft and plan updated; frozen methods unchanged")


if __name__=="__main__":main()
