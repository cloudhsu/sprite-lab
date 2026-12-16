"""X013/X014 drafts from completed R019/R020, reusing the existing card/media builders."""
from pathlib import Path
import argparse
import json
from PIL import Image, ImageDraw
import build_followup_devlogs_20261215 as b
from prepare_pixel_sweep_local_devlogs import pair, workflow, save_media

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / 'sprite-pixel-lab'
LINK = 'Sprite Lab：https://github.com/cloudhsu/sprite-lab'
MUSE = ROOT / 'sprite-layer-lab/devlogs/L026_持劍手與劍柄軸線要分開檢查/threads-rewrite-20261214.md'


def row(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': b.sha(path)}


def preserve_json(path, data):
    b.preserve(path, (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))


def raw_pair(base, name, left, right, labels):
    canvas = Image.new('RGBA', (968, 424), '#eee9df')
    draw = ImageDraw.Draw(canvas)
    geometry = []
    for x, path, label in zip((0, 484), (left, right), labels):
        with Image.open(path) as opened:
            image = opened.convert('RGBA')
        w, h = image.size
        scale = min(440 / w, 370 / h, 1)
        size = (round(w * scale), round(h * scale))
        draw.text((x + 12, 5), label + f' {w}×{h}', font=b.font(21), fill='#203c42')
        preview = image.resize(size, Image.Resampling.NEAREST)
        origin = (x + (484 - size[0]) // 2, 45)
        canvas.alpha_composite(preview, origin)
        geometry.append({'source': row(path), 'source_size': [w, h], 'preview_size': list(size), 'origin': list(origin), 'aspect': 'uniform contain; no stretch/crop'})
    media, record = save_media(base, name, canvas.convert('RGB'), [left, right], 'Proportionate display-only raw/reference preview, not a native128 claim or new generated candidate')
    record['geometry'] = geometry
    return media, record


def build(post_id):
    rid = 'R019' if post_id == 'X013' else 'R020'
    number = int(post_id[1:])
    base = APP / 'research/experiments' / rid
    review = base / 'reviews/astra-results.json'
    if not review.exists():
        raise ValueError('Wait for the original Astra result review')
    data = json.loads((base / 'analysis-index.json').read_bytes())
    stats = data['statistics']
    samples = {(s['arm'], s['replicate']): s for s in data['samples']}
    left_arm, right_arm = ('FULL', 'DETAIL') if rid == 'R019' else ('CONTROL', 'NATIVE')
    pairs = [(samples[left_arm, n], samples[right_arm, n]) for n in (1, 2)]
    title = '局部參照給得更多，生成就會更準嗎？' if rid == 'R019' else '要求128×128，回來的原圖真的是128×128嗎？'
    folder = ('X013_局部參照給得更多_生成就會更準嗎' if rid == 'R019'
              else 'X014_要求128x128_回來的原圖真的是128x128嗎')
    post = APP / f'research/publications/PIXEL-SERIES/posts/{post_id}/SWEEP-A01'
    if post.exists(): raise ValueError('Fresh article only')
    post.mkdir(parents=True)
    media = []
    provenance = []
    label_left, label_right = ('全圖參照', '全圖＋局部板') if rid == 'R019' else ('邏輯格控制', '要求原生128²')
    for n, (left, right) in enumerate(pairs, 1):
        item, record = pair(post, f'BOX-pair-{n}', ROOT / left['final']['path'], ROOT / right['final']['path'],
                            [f'圖1｜{label_left}{n}', f'圖2｜{label_right}{n}'])
        media.append(item); provenance.append(record)
        item, record = raw_pair(post, f'raw-pair-{n}', ROOT / left['raw']['path'], ROOT / right['raw']['path'],
                                [f'圖1｜{label_left}{n}', f'圖2｜{label_right}{n}'])
        media.append(item); provenance.append(record)
    source_paths = [base / n for n in ('contract.json', 'analysis-index.json', 'statistics.json', 'RESULTS.md', 'reviews/astra-results.json')]
    source_paths += [APP / 'research/reviews/OWNER-20261216-02/decision.json']
    theme = json.loads((APP / 'devlogs/series.json').read_bytes())['theme']
    heading = f'【{theme}-{number}】'
    seconds = stats['new_image_tool_elapsed_ms'] / 1000
    if rid == 'R019':
        item, record = raw_pair(post, 'input-context', base / 'inputs/full.png', base / 'inputs/details.png', ['兩組皆用的全圖', '僅B組增加的局部板'])
        context = item; provenance.append(record)
        flow, record = workflow(post, 'workflow', ['同一B02 raw作參照；A全圖，B多局部板', '同prompt各2次，原Luna內建產圖，原圖逐張保留', '同BOX/P1後製 → 分開看raw與小圖，等待作者判斷'], source_paths)
        provenance.append(record)
        facebook = f'''{heading}
{title}

收到「第二組第二張」BOX比較好的回饋後，這輪繼續沿用B02作候選。不過被比較的是BOX成品，B02原圖沒有因此自動獲得接受；這點先分清楚。

這次把B02原圖作為整體身份、像素風格和正面站姿的參照。A組只有全圖，B組再加一張從同圖裁出的局部板：髮臉、握柄的右手、空著的左手、雙靴。四處保留原尺寸像素，沒有補畫或扭轉；它們是給模型看的上下文。

兩組使用逐字相同的提示詞，各產兩張。提示詞都說明額外圖片若出現就是同圖的局部；實際改動只有B組多收到那張板。由原Luna使用imagegen技能的內建工具，{stats['new_image_calls']}次呼叫，沒有API或影像重試；工具等待合計{seconds:.3f}秒。

四張原圖保留實際大小，再套同一份BOX、P1色盤、透明門檻。四張BOX是後製結果，不多算四次生成；各張還有深淺底與收據，可以先看原圖造型，再看縮圖留下什麼。

Astra的AI覆核認為，加局部板的第一張在髮束、袖口和靴頭較接近B02參照；第二張的臉形與指尖仍有差異。這是描述性觀察，還沒有使用者的新接受，也不足以把局部參照板判成普遍較好的流程。

局部板同時帶入裁切位置、鄰近衣物、背景和標籤，所以即使出現差異，也不能說某一隻手或鞋子單獨造成。每組只有兩張，工具也沒有回傳底層模型名稱與seed，這還不是穩定量產或跨動作驗證。

這輪的新原圖與BOX都還待作者驗收。Astra的描述性覆核、機械檢查與使用者選圖分開留著；接下來先比較同組兩張，再決定額外局部參照是否值得保留。

{LINK}'''
        threads = [f'''1/3 多給模型看髮型、握柄、空手和鞋子，生成會更準嗎？

這次用同一張B02原圖，A只看全圖，B再看同圖原尺寸局部板；提示詞完全相同，各產兩張，原圖和BOX都留下比較。新圖仍待作者驗收。

{heading} · 1/3''', f'''2/3 原Luna依imagegen技能用內建工具，4次新呼叫、零影像重試，等待合計{seconds:.3f}秒。這輪沒有走API。

局部板沒有補畫；四張raw各套同BOX／P1色盤。圖卡分清參照、原圖和成品，網頁用比較圖1／2避免上下排版混淆。

{LINK}''', f'''3/3 局部板連裁切、背景和標籤一起帶入，這次還不能孤立某個部位的效果；n=2也不代表穩定量產。

B02只有BOX獲得相對偏好。新raw和BOX各自等待作者判斷，先把正面工作流比較清楚。 #像素美術

{LINK}''']
        cards = [
            {'title': '同提示詞，只多一張局部參照', 'body': '第1組BOX：圖1只用全圖，圖2增加局部板。各原圖另存；圖中兩張新成品都待作者驗收。', 'images': [media[0]]},
            {'title': '1 這兩張是參照，不是新成果', 'body': '全圖兩組皆用，局部板只有B組收到。髮臉、握柄、空手與靴子是同圖原尺寸裁切；此圖為保比例縮覽。', 'images': [context]},
            {'title': '2 第1組：先看原圖造型', 'body': '兩張模型raw依實際長寬保比例縮覽，沒有拉成正方形。細節是否改善，與BOX保留多少分開判斷。', 'images': [media[1]]},
            {'title': '3 第2組：保留同條件變異', 'body': '這是另外兩次獨立呼叫的BOX。每組只有2張，不能由一張看起來不錯就推算生成成功率。', 'images': [media[2]]},
            {'title': '4 仍要逐張看臉形與指尖', 'body': 'Astra的AI描述：局部板第1張的髮束、袖口、靴頭較接近參照，第2張仍有臉形與指尖差異。這不代表作者接受。', 'images': [media[3]]},
            {'title': '5 給更多上下文，仍要看真圖', 'body': '流程概念圖依實作繪製。背景、標籤、裁切位置都隨局部板加入；作者判斷與AI觀察、程式通過分開。', 'images': [flow]},
        ]
        instagram = f'{heading}\n{title}\n\nA只看全圖，B再看同圖髮臉、雙手和靴子的局部板；同prompt，各產2張。原Luna內建技能4次生成，再套同BOX／P1，沒有API。\n\n本輪新raw／BOX作者尚未驗收，B02的舊BOX也只是較偏好。裁切、背景、標籤一起帶入，n=2不代表量產可靠。\n\n{LINK}\n#PixelArt #像素美術 #遊戲開發'
    else:
        passed = stats['new_raws_exact_native_128x128']
        dims = '、'.join('×'.join(map(str, right['raw_dimensions'])) for left, right in pairs)
        flow, record = workflow(post, 'native-outcome', [f'只改最後輸出要求：EXACTLY 128×128 PNG', f'實際兩張raw：{dims}；符合{passed}/2', 'BOX衍生128²另列，不能補算原生尺寸成功'], source_paths)
        provenance.append(record)
        scope, record = workflow(post, 'workflow', ['控制沿用R019全圖組2張，沒有重產控制', '原Luna新增2次呼叫，保留真實raw尺寸與耗時', '原圖尺寸／像素工藝／BOX成品／作者接受分開'], source_paths)
        provenance.append(record)
        facebook = f'''{heading}
{title}

前面的工作流會把高解析度像素風原圖縮成128×128。這輪想知道：如果直接在提示詞裡要求原生128×128，能不能省掉這個步驟？

同樣的B02參照、人物、正面姿勢和風格都保留，只把最後一段從「放大邏輯像素格」改成「直接回傳EXACTLY 128×128 PNG，不要放大」。控制沿用上一輪已凍結的兩張全圖組原圖，這次新增兩次呼叫，沒有把控制再產一次。

結果看檔案本身：兩張新raw實際是{dims}，符合原生128×128尺寸的有{passed}/2。這是兩次實際請求的觀察，不能擴大成所有模型、所有提示詞的能力結論。

由原Luna使用imagegen技能的內建工具，兩次新增呼叫等待合計{seconds:.3f}秒，沒有API、沒有影像重試，也沒有手動縮小原圖來補算通過。工具沒有回傳底層影像模型名稱或seed；本輪測的是文字要求的結果。

之後仍把控制與新圖各套同BOX／P1做可比較的成品，所以會看到四張128²的衍生小圖。這四張不在原生尺寸成功的分子裡，也不是四次新生成。

尺寸、像素工藝和人物畫得好，是三個問題。即使某張raw剛好128²，還要看髮束、手、鞋與格點；即使BOX的小圖可讀，也不能回頭改原圖尺寸的紀錄。新原圖與BOX目前都待作者驗收，先保留這個實測邊界，再決定正面工作流。

{LINK}'''
        threads = [f'''1/3 提示詞寫EXACTLY 128×128，原圖就會照做嗎？

這輪只改最後的尺寸要求，新增2次原Luna內建產圖。實際raw是{dims}，尺寸符合{passed}/2；後製小圖不補算。

{heading} · 1/3''', f'''2/3 同一B02參照、角色與正面姿勢，控制沿用R019兩張全圖組原圖；新增兩張用明確原生尺寸要求。

工具等待{seconds:.3f}秒，沒有API或影像重試。raw逐位元保留，再另做同BOX／P1衍生128²成品。

{LINK}''', f'''3/3 這次量的是原檔尺寸，還沒證明像素工藝或美術可接受。兩次結果也不是所有模型的能力結論。

新raw與BOX仍待作者驗收。把文字要求、真實檔案、後製輸出分開，才知道工作流哪一步真的做到了。 #像素美術

{LINK}''']
        cards = [
            {'title': '寫128²，先看真實原檔', 'body': f'第1組raw保比例縮覽。兩張新raw實際{dims}，原生尺寸符合{passed}/2；左側沿用控制不多算新呼叫。', 'images': [media[1]]},
            {'title': '1 這次改的是最後輸出要求', 'body': '流程與實測尺寸說明圖。人物、參照和姿勢維持；尺寸判準在呼叫前凍結，原圖不改。', 'images': [flow]},
            {'title': '2 第2組raw，另一次請求', 'body': '同條件第二次新呼叫，不是把第一張裁成另一張。圖中保留原始長寬比例；細節與作者接受另評。', 'images': [media[3]]},
            {'title': '3 這兩張128²是BOX衍生圖', 'body': '第1組控制與新圖經同BOX後製，圖卡原生3×放大。它們不是工具原生回傳128²的證據。', 'images': [media[0]]},
            {'title': '4 第2組BOX也分開保存', 'body': f'新呼叫2次、借用控制2張、衍生BOX4張。新增等待{seconds:.3f}秒；全部新原圖／成品作者尚未驗收。', 'images': [media[2]]},
            {'title': '5 尺寸不等於像素工藝', 'body': '流程概念圖。raw尺寸、格點與人物品質、BOX可讀性、作者接受分欄；本輪只有兩次新請求。', 'images': [scope]},
        ]
        instagram = f'{heading}\n直接要求原生128×128，結果如何？\n\n原Luna內建技能新增2次，raw實際{dims}，尺寸符合{passed}/2。控制沿用R019兩張，BOX衍生128²另列，沒有API或手動修改原圖。\n\n這是n=2的文字要求測試，不是所有模型能力結論；像素工藝與美術接受另評，新圖作者尚未驗收。\n\n{LINK}\n#PixelArt #像素美術 #遊戲開發'
    provenance_path = post / 'media-provenance.json'
    preserve_json(provenance_path, {'records': provenance, 'new_model_calls_for_cards': 0,
            'builder': row(Path(__file__)), 'scope': 'Actual inputs/results; comparison previews or labelled concept diagrams'})
    story = {'lab_id': 'pixel', 'post_id': post_id, 'number': number, 'theme': theme, 'folder': folder, 'title': title,
        'sources': [row(p) for p in source_paths + [provenance_path]],
        'style_reference': {'authority': 'USER_SELECTED_MUSE_REWRITE', 'source': row(MUSE), 'adopted': 'Three-part finding, method, limitations; no claim Muse wrote this draft'},
        'artifact_review_label': '文稿與本輪新圖作者尚未驗收', 'facebook': facebook, 'threads': threads, 'instagram': instagram, 'cards': cards}
    preserve_json(post / 'story.json', story)
    b.build(post / 'story.json')
    preserve_json(post / 'editorial-check.json', {'status': 'AWAITING_ORIGINAL_ASTRA',
        'audience': 'Game developers comparing AI pixel-sprite workflows', 'promise': title,
        'sources': story['sources'], 'owner_review': 'NOT_REVIEWED', 'platforms_published': [],
        'checks': ['Counts/times/dimensions read from frozen analysis/statistics', 'No causal art improvement, acceptance or all-model capability claim',
                   'Raw display keeps aspect ratio; native pair complete128² at3x', 'Muse format only, old author drafts preserved'],
        'next': 'Independent Astra claim/image review; author acceptance and publishing remain pending'})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('post', choices=['X013', 'X014'])
    build(parser.parse_args().post)
