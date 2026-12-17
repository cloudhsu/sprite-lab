# 本機硬體與FLUX可行性

2026-12-17｜實際Windows CIM觀測，另保存於初始化環境收據。

- CPU：Intel Core i7-1165G7，4核心／8邏輯處理器。
- 系統記憶體：33,998,262,272 bytes，約32GB。
- 顯示：Intel Iris Xe Graphics；driver 31.0.101.5388。
- WMI AdapterRAM回報134,217,728 bytes，不能用此欄位推定內顯可用共享記憶體或實際可用VRAM。

判斷：本機優先用來啟動ComfyUI、設計節點／資料保存與測確定性後製。初始執行路徑CPU；未驗證Iris Xe加速，不把它當NVIDIA CUDA或Intel Arc XPU機器。

FLUX各版本不同。官方[FLUX.2 klein 4B模型卡](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B)列出約13GB VRAM的配置；這不是本機32GB系統RAM可以直接替代的GPU執行條件。CPU／量化實作可能降低某些記憶體需求，但本機尚未實測模型載入、完整pipeline峰值RAM或單張耗時，不能保證可跑，也不提供猜測的分鐘數。

官方[FLUX.1 schnell](https://huggingface.co/black-forest-labs/FLUX.1-schnell)示例有CPU offload以節省VRAM；offload示例不等於本機純CPU效能證明。此Lab尚未下載任何FLUX權重。人物產圖可暫沿用既有Luna路徑，在此驗證後製；兩者實際執行與研究歸屬分開記。
