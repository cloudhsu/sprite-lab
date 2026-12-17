# R004 準備讀回

2026-12-17，root。

- 原 Luna thread `01a1ec7e-b958-7c41-a61c-63f19eba1669` health check 已回覆 completed：原角色、actors、active hold、技能及 built-in 工具可用；零產圖、零改 hold。requested role model gpt-6-luna；底層影像模型 UNKNOWN。
- 原圖 A01 已檢視；頭頸原始128²及臉部遮罩覆蓋預覽已檢視。正面稍轉頭，不能以完美左右對稱判斷修臉。遮罩外髮型及耳頸保留，也可能限制頭形修正。
- `python -X utf8 -m unittest discover -s sprite-comfyui-lab/tests -p test_face_trial.py -v`：3/3 通過，0.058秒。檢查裁窗／全域遮罩相等、獨立診斷色期望、相同提示不同輸入及固定貼回方向。
- 環境 GET 快照已保存：ComfyUI 0.49.0 / commit 81ede5430d11d1b4020e8bf0d84fbf990896696e，source clean，CPU，719 node schemas，queue空；本輪沒有顯式綁定任何模型，圖中也不得有模型節點。
- 環境的 PowerShell 硬體子探測 exit1，stderr 解碼遇到 UTF-8 UnicodeDecodeError，原 snapshot 將 hardware 記 UNKNOWN；版本／套件及五個 HTTP GET 成功。這不是硬體規格或程序 RAM 量測，後續不引用為硬體驗證。沒有重寫原快照。
- 本文件不是 Astra 放行，也不是作者美術驗收。尚未提交任何 R004 graph 或模型呼叫。
