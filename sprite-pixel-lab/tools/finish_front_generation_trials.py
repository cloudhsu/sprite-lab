"""R019/R020 raw/BOX comparisons and measured native-size outcomes; no image calls."""
from pathlib import Path
import argparse
import json
import subprocess
import sys
import time
import numpy as np
from PIL import Image
from finish_b_repeat import convert, sha, put, PAL
from reference_pixels import previews
from front_generation_trials import configure, SOURCE

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / 'sprite-pixel-lab'


def row(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path)}


def finish(round_id):
    g = configure(round_id)
    base = g.BASE
    if (base / 'analysis-index.json').exists():
        raise ValueError('Keep frozen results')
    control = APP / 'research/experiments/R004/attempts/PIXEL-R004-PIXEL-B01/raw.png'
    expected = APP / 'research/experiments/R006/BOX/final.png'
    replay, _ = convert(Image.open(control))
    if replay.tobytes() != Image.open(expected).convert('RGBA').tobytes():
        raise ValueError('Accepted baseline cannot be reproduced')
    put(base / 'checks/processing-baseline.json', {'source': row(control), 'accepted_BOX': row(expected),
            'replayed_pixels_equal': True, 'processor': row(Path(__file__)), 'palette': row(PAL)})
    sources = []
    if round_id == 'R020':
        for n in (1, 2):
            job = APP / 'research/experiments/R019/attempts' / f'PIXEL-R019-FULL-A{n:02}'
            sources.append((f'CONTROL-A{n:02}', job, True, n, 'CONTROL'))
    for job_id in g.JOBS:
        n = int(job_id[-2:])
        arm = ('FULL' if 'FULL-' in job_id else 'DETAIL') if round_id == 'R019' else 'NATIVE'
        sources.append((arm + f'-{n:02}', base / 'attempts' / job_id, False, n, arm))
    samples = []
    for sample_id, job, borrowed, number, arm in sources:
        raw = job / 'raw.png'
        result = json.loads((job / 'gui-result.json').read_bytes())
        if sha(raw) != result['raw_sha256'] or not result['byte_identical_copy']:
            raise ValueError('Raw identity mismatch')
        start = time.perf_counter()
        with Image.open(raw) as opened:
            rgba = opened.convert('RGBA')
        final, transform = convert(rgba)
        out = base / 'processed' / sample_id
        out.mkdir(parents=True, exist_ok=False)
        final.save(out / 'final.png')
        previews(final, out, 'final')
        arr = np.array(final)
        colors = len({tuple(p) for p in arr.reshape(-1, 4) if p[3]})
        bbox = final.getbbox()
        flags = []
        if sorted(np.unique(arr[:, :, 3]).tolist()) != [0, 255]: flags.append('non_binary_alpha')
        if colors > 32: flags.append('more_than_32_colors')
        if not bbox or not (0 < bbox[0] < bbox[2] < 128 and 0 < bbox[1] < bbox[3] < 128): flags.append('unsafe_border')
        if np.any(arr[arr[:, :, 3] == 0]): flags.append('nonzero_transparent_RGB')
        inputs = json.loads((job / 'inputs.json').read_bytes())
        receipt = {'sample_id': sample_id, 'arm': arm, 'replicate': number, 'job_id': job.name,
            'raw': row(raw), 'call_receipt': row(job / 'gui-result.json'), 'borrowed_control': borrowed,
            'raw_dimensions': list(rgba.size), 'raw_alpha_extrema': list(rgba.getchannel('A').getextrema()),
            'raw_exact_128x128': list(rgba.size) == [128, 128],
            'native_grid_quality': 'UNKNOWN; correct dimensions alone cannot prove intentional pixel clusters',
            'references': inputs['references'], 'prompt': row(job / 'prompt.txt'),
            'final': row(out / 'final.png'), 'transform': transform, 'palette': row(PAL),
            'visible_colors': colors, 'flags': flags, 'processing_seconds': time.perf_counter() - start,
            'image_tool_elapsed_ms': result['image_tool_elapsed_ms'], 'manual_pixel_edits': 0,
            'owner_review': {'status': 'NOT_REVIEWED', 'label': '作者尚未驗收'}}
        put(out / 'receipt.json', receipt)
        samples.append({**receipt, 'processing_receipt': row(out / 'receipt.json')})
    calls = []
    checker = Path('C:/Users/cloud_hsu/.codex/skills/game-art-pipeline/scripts/check_sprite_crop_integrity.py')
    for mode in ('edge-clip', 'stray-fragment', 'matte-residue', 'edge-fringe'):
        command = [sys.executable, str(checker), mode] + [str(ROOT / s['final']['path']) for s in samples]
        result = subprocess.run(command, capture_output=True, encoding='utf-8')
        calls.append({'mode': mode, 'command': command, 'exit_code': result.returncode,
                      'stdout': result.stdout, 'stderr': result.stderr})
    put(base / 'checks/shared-qc.json', {'checker': row(checker) if checker.is_relative_to(ROOT) else {'path': str(checker), 'sha256': sha(checker)},
                                       'calls': calls, 'file_mode_inspections': len(samples) * 4})
    stats = {'new_image_calls': len(g.JOBS), 'borrowed_raw_controls': sum(s['borrowed_control'] for s in samples),
             'comparison_raw_samples': len(samples), 'derived_BOX_outputs': len(samples), 'image_retries': 0,
             'new_image_tool_elapsed_ms': sum(s['image_tool_elapsed_ms'] for s in samples if not s['borrowed_control']),
             'including_control_image_tool_elapsed_ms': sum(s['image_tool_elapsed_ms'] for s in samples),
             'mechanical_outputs_checked': len(samples), 'mechanical_outputs_passed': sum(not s['flags'] for s in samples),
             'shared_checker_invocations': len(calls), 'shared_checker_flags': sum(c['exit_code'] == 1 for c in calls),
             'shared_checker_errors': sum(c['exit_code'] > 1 for c in calls),
             'new_owner_acceptances': 0, 'new_owner_reviews': 0,
             'new_raws_exact_native_128x128': sum(s['raw_exact_128x128'] for s in samples if not s['borrowed_control']),
             'native_size_denominator': len(g.JOBS), 'native_art_quality': 'UNKNOWN', 'backing_image_model': 'UNKNOWN', 'seed': 'UNKNOWN'}
    put(base / 'statistics.json', stats)
    put(base / 'analysis-index.json', {'round': round_id, 'source_anchor': row(SOURCE), 'samples': samples, 'statistics': stats})
    variants = []
    for n in (1, 2):
        left = next(s for s in samples if s['replicate'] == n and s['arm'] == ('FULL' if round_id == 'R019' else 'CONTROL'))
        right = next(s for s in samples if s['replicate'] == n and s['arm'] == ('DETAIL' if round_id == 'R019' else 'NATIVE'))
        for stage, key in [('BOX', 'final'), ('raw', 'raw')]:
            variants.append({'id': f'{n}-{stage}', 'source_id': 'B02', 'label': f'第{n}組｜' + ('BOX成品' if stage == 'BOX' else '模型原圖'),
                'control_path': left[key]['path'], 'control_sha256': left[key]['sha256'],
                'candidate_path': right[key]['path'], 'candidate_sha256': right[key]['sha256'],
                'control_label': '整體參照' if round_id == 'R019' else '沿用R019邏輯格控制',
                'candidate_label': '整體＋局部參照' if round_id == 'R019' else '明確要求原生128×128',
                'kind': 'raw' if stage == 'raw' else 'native',
                'control_receipt_path': left['processing_receipt']['path'], 'receipt_path': right['processing_receipt']['path'],
                'note': '獨立靜態重產，各原圖與BOX均作者尚未驗收；不測跨姿勢或動畫。'})
    put(base / 'viewer-integration.json', {'round': round_id, 'sources': [{'id': 'B02', 'label': 'B02 raw參照（其BOX僅較偏好）', 'raw': row(SOURCE)}],
        'variants': variants, 'statistics_path': (base / 'statistics.json').relative_to(ROOT).as_posix()})
    lines = [f'# {round_id} 正面生成工作流結果', '',
             '原Luna使用內建imagegen技能；API／金鑰未使用。所有新原圖與BOX作者尚未驗收。', '',
             '| 樣本 | 原圖實際尺寸 | 借用控制 | 工具等待秒 | raw本身128² |', '| --- | --- | --- | --- | --- |']
    for s in samples:
        lines.append(f"| {s['sample_id']} | {s['raw_dimensions']} | {s['borrowed_control']} | {s['image_tool_elapsed_ms']/1000:.3f} | {s['raw_exact_128x128']} |")
    lines += ['', f"新呼叫{stats['new_image_calls']}次，借用控制{stats['borrowed_raw_controls']}張，BOX衍生{len(samples)}張，零影像重試。新呼叫工具等待{stats['new_image_tool_elapsed_ms']/1000:.3f}秒。",
              f"BOX機械檢查{stats['mechanical_outputs_passed']}/{len(samples)}，共享checker旗標{stats['shared_checker_flags']}、錯誤{stats['shared_checker_errors']}；不是美術接受。", '',
              '## 步驟與評估', '',
              '1. 呼叫前凍結問題、B02原圖與身份／風格／靜態姿勢角色、prompt、refs、具名預算；原Astra核candidate後才開active hold的本輪allowance。',
              '2. 原Luna按逐字direct-call順序單次執行；root逐回合檢唯一host事件、實際prompt/有序ref hash/透明/完整artifact/同cell毫秒終端，再逐位元收存。沒有把前項結果當下一項參照。',
              '3. 呼叫結束恢復原hold；原圖保留實際尺寸，先重播已接受BOX，再固定P1/BOX/alpha128後製。每個獨立靜態樣本用既有fit，不能當成動畫可逐格重新置中的授權。',
              '4. 深淺底、原圖、成品、收據與機械原始輸出保存。AI只作描述性覆核，作者接受另記。', '',
              '## 限制與下一步', '',
              '每組n=2、seed與影像模型未知；同一既有角色串行，不宣稱技術盲測或統計獨立。局部參照板同時加入crop選取、標籤／背景／排版，不能孤立某一部位的因果效果。',
              '128×128原生尺寸以raw本身判定；任何BOX衍生128²都不補算原生成功。即使raw尺寸符合，格點設計品質與手掌細節仍需獨立判斷。',
              '先由作者逐樣本比較原圖與BOX；這輪未確認生成成功率、四向動作或量產流程。']
    with (base / 'RESULTS.md').open('x', encoding='utf-8', newline='\n') as stream:
        stream.write('\n'.join(lines) + '\n')
    put(base / 'workflow-events/analysis.json', {'purpose': 'Compare only the declared factor and raw-size outcomes',
            'processor': row(Path(__file__)), 'source_index': row(base / 'analysis-index.json'),
            'new_calls': stats['new_image_calls'], 'improvement': 'Actual paired artifacts and native-size request separated from BOX derivatives',
            'remaining': 'Owner acceptance NOT_REVIEWED; hidden anatomy UNKNOWN', 'next': 'Author compares current front workflow before new directions'})
    print(json.dumps(stats, ensure_ascii=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('round', choices=['R019', 'R020'])
    finish(parser.parse_args().round)
