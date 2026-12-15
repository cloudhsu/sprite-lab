"""Append exact-millisecond presentation boards; all original raw and boards stay."""
from pathlib import Path
import hashlib,json
from PIL import Image,ImageDraw,ImageFont

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]


def main():
    rows=json.loads((HERE/'measurements.json').read_bytes())['rows']
    for case in ('SE-F05','W-F01'):
        for rep in range(1,4):
            board=Image.new('RGBA',(1024,556),'#172936');draw=ImageDraw.Draw(board)
            for col,model in enumerate(('gpt-image-2.6-sunburst','gpt-image-2.6-flare')):
                row=next(r for r in rows if r['case']==case and r['replicate']==rep and r['model']==model)
                draw.text((col*512+12,9),f"{model.split('-')[-1]} / {case} / A{rep:02} / {row['elapsed_wall_seconds']:.3f}s",fill='white')
                with Image.open(ROOT/row['raw_path']) as im:board.alpha_composite(im.convert('RGBA').resize((512,512),Image.Resampling.LANCZOS),(col*512,40))
            p=HERE/f'previews/{case}-A{rep:02}-models-ms.png'
            if p.exists():raise FileExistsError('Preserve presentation')
            board.save(p)
    font=lambda n:ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',n)
    summary=json.loads((HERE/'measurements.json').read_bytes())['per_model']
    table=Image.new('RGB',(1200,580),'#f2f4ed');draw=ImageDraw.Draw(table)
    draw.text((45,30),'同設定、同兩案例：每模型 6 次 CLI 實測耗時',font=font(33),fill='#203c42')
    for i,s in enumerate(summary):
        y=110+i*170;name=s['requested_model'].split('-')[-1]
        draw.text((45,y),name,font=font(37),fill='#203c42')
        draw.text((310,y),f"中位 {s['seconds']['median']:.2f} 秒",font=font(37),fill='#203c42')
        draw.text((45,y+60),f"原始範圍 {s['seconds']['min']:.3f}–{s['seconds']['max']:.3f} 秒；回圖 6/6",font=font(29),fill='#45636a')
    draw.text((45,470),'這不是純模型推論時間。實際 token 用量與費用未取得。',font=font(28),fill='#45636a')
    draw.text((45,520),'原始樣本保留毫秒精度；中位數顯示到兩位小數。',font=font(28),fill='#45636a')
    target=HERE/'previews/timing-table-ms.png'
    if target.exists():raise FileExistsError('Preserve presentation')
    table.save(target)
    amendment=HERE/'AMENDMENT-PRESENTATION-A02.md'
    with amendment.open('x',encoding='utf-8') as f:f.write('''# R040 展示取位更正 A02

原 Astra 圖文覆核指出：原始 Flare W/F01 A02 為 8.815 秒，原展示板以 Python 二位浮點格式顯示 8.81 秒，RESULTS.md 手寫的十進位四捨五入為 8.82 秒。

原始量測、raw、首版圖板及 RESULT.md 保留。本次追加所有帶時間的 `*-models-ms.png` 與 `timing-table-ms.png`：個別值和範圍使用原始三位小數，明示 8.815；中位數仍顯示 22.83／11.71 秒。P018改用新增圖板，舊六卡保留於該文研究資料的 DRAFT-A01 目錄。人物像素、提示詞、模型請求、統計分母及結論均未改；新生成呼叫 0。
''')
    print(json.dumps({'new_presentation_boards':7,'new_API_calls':0,'raw_changes':0}))


if __name__=='__main__':main()
