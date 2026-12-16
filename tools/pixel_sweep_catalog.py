"""Adapter for actual R014-R020 evidence in the existing Pixel viewer."""
import json

QUESTIONS = {
    'R014': ('縮圖濾鏡', '只換縮圖濾鏡，哪些細節會改變？', 'BOX 與 Lanczos／Hamming／Bicubic'),
    'R015': ('透明門檻', '同樣的縮圖，透明邊緣保留多少？', '輸出 alpha 64／128／192；幾何固定'),
    'R016': ('減色時機', '縮圖前先減色，和最後才減色有何差異？', '有無原尺寸 P1 預量化；最後都用同 P1'),
    'R017': ('色彩空間與精度', '縮圖時如何平均顏色？', '同精度 sRGB／linear-light；另列 Pillow 精度橋接'),
    'R018': ('固定與自適應色盤', '共同色盤和每張圖各選32色有何差異？', '固定 P1 色盤 vs 每圖自適應32色'),
    'R019': ('局部參照上下文', '整體參照加上髮、手、鞋局部板，有幫助嗎？', '同一提示詞，有無同圖原尺寸局部參照板'),
    'R020': ('原生128×128要求', '明確要求128×128，原圖真的符合嗎？', '最後一句改成精確原生尺寸；控制沿用R019'),
}
SOURCE_LABELS = {'original-B': '原已接受B來源', 'repeat-01': 'R009重產1來源（BOX被否決）',
                 'preferred-B02': 'B02來源（BOX僅較偏好）', 'B02': 'B02原圖參照'}
FLOWS = {
    'R014': ['固定raw／幾何', '只換縮圖濾鏡', '同P1／alpha128', '成品與差異mask'],
    'R015': ['固定BOX／幾何', 'alpha64／128／192', '同P1色盤', '輪廓新增／移除分開'],
    'R016': ['同一raw', '縮前P1預量化有／無', '同BOX與最後P1', 'RGB差異與alpha分開'],
    'R017': ['同float預乘alpha', 'sRGB／linear平均', '同P1／alpha128', 'Pillow精度橋接另列'],
    'R018': ['固定BOX／alpha128', '共同P1／每圖32色', '保存實際色票', 'RGB差異與警示'],
    'R019': ['全圖／全圖加局部板', '同prompt各產2張', 'raw與同BOX分開', '逐張作者驗收'],
    'R020': ['重用R019控制2張', '只改尺寸句新產2次', '依raw尺寸判斷', 'BOX不能補算原生'],
}


def add_cases(ROOT, APP, RESEARCH, asset, case, url, sha):
    for rid, (title, question, change) in QUESTIONS.items():
        base = RESEARCH / 'experiments' / rid
        manifest = base / 'viewer-integration.json'
        if not manifest.exists():
            continue
        data = json.loads(manifest.read_bytes())
        sources = {s['id']: s for s in data['sources']}
        variants = sorted(data['variants'], key=lambda v: v['source_id'] not in ('preferred-B02', 'B02'))
        choices = []
        for variant in variants:
            source = sources[variant['source_id']]
            source_label = SOURCE_LABELS.get(source['id'], source['label'])
            control_label = variant.get('control_label', variant.get('control_option_id', '對照'))
            candidate_label = variant.get('candidate_label', variant.get('candidate_option_id', '本輪變體'))
            panels = []
            for ordinal, prefix, label in ((1, 'control', control_label), (2, 'candidate', candidate_label)):
                path = (ROOT / variant[prefix + '_path']).resolve()
                if not path.is_relative_to(RESEARCH) or sha(path) != variant[prefix + '_sha256']:
                    raise ValueError('Sweep artifact changed: ' + str(path))
                links = {'本輪統計與耗時': url(base / 'statistics.json'), '本輪契約': url(base / 'contract.json'),
                         '共享檢查原始結果': url(base / 'checks/shared-qc.json')}
                receipt = variant.get('control_receipt_path' if prefix == 'control' else 'receipt_path')
                if not receipt:
                    receipt = (path.parent / 'receipt.json').relative_to(ROOT).as_posix()
                links['此圖配方與收據'] = url(ROOT / receipt)
                raw_path = source.get('raw_path') or source['raw']['path']
                links['來源原圖'] = url(ROOT / raw_path)
                if rid < 'R019':
                    links.update({'縮格RGBA': url(path.parent / 'small-rgba.png'), '輸出alpha': url(path.parent / 'final-alpha.png'),
                                  '差異mask': url(path.parent / 'diff-mask.png'), '實際色盤': url(path.parent / 'palette.json')})
                else:
                    receipt_data = json.loads((ROOT / receipt).read_bytes())
                    links.update({'模型原圖': url(ROOT / receipt_data['raw']['path']),
                                  '實際提示詞': url(ROOT / receipt_data['prompt']['path']),
                                  '產圖與毫秒耗時': url(ROOT / receipt_data['call_receipt']['path'])})
                    for i, reference in enumerate(receipt_data['references'], 1):
                        links['指定參照' + str(i)] = url(ROOT / reference['path'])
                note = ('本輪衍生對照／候選，作者尚未驗收；即使重播圖與歷史PNG相同，也不新增接受。'
                        if rid < 'R019' else '本輪原圖／BOX均作者尚未驗收；使用B02作參照不繼承它的BOX偏好。')
                if rid == 'R017':
                    note += (' 此對照隔離相同float程式的色彩空間。' if variant.get('candidate_option_id') == 'LINEAR_FLOAT'
                             else ' 此對照是Pillow與float數值實作差異，不能算色彩空間效果。')
                panels.append(asset(path, f'比較圖{ordinal}｜{label}｜{source_label}', variant.get('kind', 'native'),
                                    note=note, links=links))
            label = (source_label + '｜' + variant['label'] if rid >= 'R019'
                     else source_label + '｜' + control_label + ' → ' + candidate_label)
            choices.append({'id': variant['id'], 'label': label, 'panels': panels})
        if not choices:
            raise ValueError('No actual comparison pairs: ' + rid)
        local = rid < 'R019'
        stats = json.loads((base / 'statistics.json').read_bytes())
        fixed = (['相同三個來源，各自幾何固定', '固定128²畫布／名義錨點', '只有指定後製因素改變', '0產圖／0局部重畫'] if local
                 else ['同一B02原圖參照', '正面靜態／右手持劍', '原Luna內建產圖／0API', '原圖與BOX分開驗收'])
        notes = ['比較圖1／2的身份不隨上下或左右排版改變；每項回饋綁精確路徑與SHA。',
                 '程式檢查、像素差異與AI描述都不表示美術較好，所有本輪新圖待作者驗收。']
        if local:
            notes += [f"0次產圖；保存{stats['total_final_outputs']}張final，其中{stats['historical_replay_outputs']}張歷史重播、{stats['new_postprocess_candidate_outputs']}張新後製候選。",
                      '原圖未改、幾何不重排；三個來源內容不同，不把跨來源差異當同因素效果。']
        else:
            notes += [f"本輪新產圖{stats['new_image_calls']}次，借用控制{stats['borrowed_raw_controls']}張；各組n=2，模型／seed未知。",
                      '原生尺寸只看模型raw本身，BOX成品為128²不能補算原生成功。']
        c = case(rid, rid + '｜' + title, question, change, fixed,
                 FLOWS[rid], choices[0]['panels'],
                 '本輪對照已完成，請按來源選擇比較；新圖作者尚未驗收。', 'PENDING', choices=choices, notes=notes)
        c['links'].update({'接入來源與逐圖SHA': url(manifest), '本輪契約': url(base / 'contract.json'),
                           '本輪統計與耗時': url(base / 'statistics.json'), '共享檢查原始結果': url(base / 'checks/shared-qc.json'),
                           '本階段七輪盤點': url(RESEARCH / 'plans/FRONT-SWEEP-20261216/RESULTS.md')})
