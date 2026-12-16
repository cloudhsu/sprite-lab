"""Bounded R019/R020 packets; reuse the frozen R013 gate and raw collector."""
from pathlib import Path
import argparse
import json
import shutil
from PIL import Image, ImageDraw, ImageFont
import luna_reference_continue as gate

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / 'sprite-pixel-lab'
SOURCE = APP / 'research/experiments/R013/attempts/PIXEL-R013-ACCEPTED-B02/raw.png'
SOURCE_SHA = '7a616cb0c05ebdd276fab7a3c6a3d9e561ef207d83458eaaa7ffb755effeac72'
ROIS = {'hair_and_face': [310, 95, 790, 535], 'right_hand_grip': [300, 730, 445, 1000],
        'empty_left_hand': [660, 745, 800, 1010], 'paired_boots': [365, 1080, 745, 1330]}
NEW_FINAL = ('Return the finished PNG at EXACTLY 128 pixels wide and 128 pixels high, '
             'with the character about 100 actual pixels tall on that canvas. '
             'Do not enlarge, upscale, paint an enlarged mockup, or return a high-resolution illustration. '
             'Use intentional native one-pixel clusters; no blur, anti-aliasing, noisy dithering or fake checkerboard backdrop.')
OLD_FINAL = ('Enlarge the logical sprite using nearest-neighbor only, with no painted blur, '
             'anti-aliasing, noisy dithering or fake checkerboard backdrop.')


def configure(round_id):
    gate.BASE = APP / 'research/experiments' / round_id
    gate.JOBS = ([f'PIXEL-R019-{arm}{n:02}' for n in (1, 2) for arm in ('FULL-A', 'DETAIL-B')]
                 if round_id == 'R019' else ['PIXEL-R020-NATIVE-B01', 'PIXEL-R020-NATIVE-B02'])
    gate.PROOF = f'../sprite-pixel-lab/research/experiments/{round_id}/preflight.json'
    return gate


def row(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': gate.sha(path)}


def base_prompt():
    text = (SOURCE.parent / 'prompt.txt').read_text(encoding='utf-8').strip()
    lines = text.splitlines()
    lines[2] = ('Input image 1: IDENTITY, PIXEL STYLE AND STATIC POSE reference. Preserve this same '
                'white-haired blue-eyed character, navy coat, gray armor/bracers, brown belt, trousers, '
                'boots, proportions and calm front standing pose. If an additional input image is present, '
                'it contains unretouched crops from this same full image: use them only to read hair/face, '
                'right-hand grip, empty left hand and boots. Recreate one complete character; never copy '
                'the crop layout, labels or duplicate parts.')
    return '\n'.join(lines)


def prepare(round_id):
    g = configure(round_id)
    if g.BASE.exists():
        raise ValueError('Fresh round required')
    if gate.sha(SOURCE) != SOURCE_SHA:
        raise ValueError('B02 source changed')
    g.BASE.mkdir(parents=True)
    full = g.BASE / 'inputs/full.png'
    full.parent.mkdir()
    shutil.copyfile(SOURCE, full)
    prompt = base_prompt()
    extra = []
    controls = []
    if round_id == 'R019':
        with Image.open(full) as opened:
            source = opened.convert('RGBA')
        board = Image.new('RGBA', (1000, 1000), (240, 243, 235, 255))
        draw = ImageDraw.Draw(board)
        font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 24)
        for i, (name, box) in enumerate(ROIS.items()):
            crop = source.crop(box)
            crop.save(g.BASE / 'inputs' / (name + '.png'))
            x, y = (i % 2) * 500, (i // 2) * 500
            draw.text((x + 12, y + 10), name, font=font, fill=(30, 50, 60, 255))
            board.alpha_composite(crop, (x + (500 - crop.width) // 2, y + 45))
        detail = g.BASE / 'inputs/details.png'
        board.save(detail)
        gate.put(g.BASE / 'inputs/crop-recipe.json', {
            'source': row(full), 'half_open_ROIs': ROIS, 'resize': 'NONE / source pixels unchanged',
            'board': row(detail), 'purpose': 'Additional local context, not new generated artwork',
            'limitations': 'Human-selected context rectangles; not anatomical masks or complete isolated parts'})
        extra = [detail]
    else:
        previous = APP / 'research/experiments/R019'
        for n in (1, 2):
            job = previous / 'attempts' / f'PIXEL-R019-FULL-A{n:02}'
            result = gate.read(job / 'gui-result.json')
            if result['raw_sha256'] != gate.sha(job / 'raw.png') or not result['byte_identical_copy']:
                raise ValueError('Reused R019 control not collected')
            if gate.read(job / 'tool-packet.json')['prompt'] != prompt:
                raise ValueError('Control prompt differs')
            controls.append({'job_id': job.name, 'raw': row(job / 'raw.png'), 'receipt': row(job / 'gui-result.json')})
        if prompt.count(OLD_FINAL) != 1:
            raise ValueError('Expected one native-size wording change')
        prompt = prompt.replace(OLD_FINAL, NEW_FINAL)
    for job_id in g.JOBS:
        refs = [full] + (extra if 'DETAIL-' in job_id else [])
        job = g.BASE / 'attempts' / job_id
        packet = {'prompt': prompt, 'referenced_image_paths': [str(p) for p in refs], 'transparent_background': True}
        gate.put(job / 'tool-packet.json', packet)
        (job / 'prompt.txt').write_text(prompt + '\n', encoding='utf-8', newline='\n')
        gate.put(job / 'inputs.json', {'references': [{'path': str(p), 'sha256': gate.sha(p),
                 'role': 'full identity/style/static pose' if i == 0 else 'native crops of the same full image'} for i, p in enumerate(refs)],
                 'output_path': str(job / 'raw.png')})
        literal = json.dumps(packet, ensure_ascii=False)
        script = ('// @exec: {"yield_time_ms": 120000, "max_output_tokens": 700}\nconst packet = ' + literal + ';\n'
                  'const startedAt = new Date().toISOString(), startedMs = Date.now();\n'
                  'const result = await tools.image_gen__imagegen(packet);\n'
                  'text({job_id: ' + json.dumps(job_id) + ', image_calls: 1, started_at_utc: startedAt, '
                  'ended_at_utc: new Date().toISOString(), image_tool_elapsed_ms: Date.now()-startedMs, '
                  'output_hint: result.output_hint, route: "original Luna / imagegen skill / built-in", backing_image_model: "UNKNOWN"});\n')
        if gate.direct_packet(script) != packet:
            raise ValueError('Direct source packet differs')
        with (job / 'direct-call.js').open('x', encoding='utf-8', newline='\n') as stream:
            stream.write(script)
    contract = {'id': 'PIXEL-' + round_id, 'date': '2026-12-16', 'jobs': g.JOBS, 'order': g.JOBS,
        'hypothesis': ('Extra local crops may preserve the hair, hands and boots more closely' if round_id == 'R019'
                       else 'An explicit exact-size PNG instruction may yield a true native 128x128 raw'),
        'fixed': ['same B02 raw anchor', 'front static pose / anatomical right hand holds lowered sword',
                  'byte-identical prompt per arm except the declared R020 final wording', 'same role and built-in imagegen route',
                  'true alpha requested', 'same fixed BOX/P1 postprocessing; zero local edits'],
        'single_factor': 'additional same-image native crop board' if round_id == 'R019' else 'final output-size sentence',
        'budget': {'total_image_calls': len(g.JOBS), 'per_job': 1, 'automatic_retry': 0, 'repair_calls': 0},
        'source': row(SOURCE), 'source_status': 'Raw NOT_REVIEWED; its BOX is relatively preferred, not accepted',
        'owner_decision': row(APP / 'research/reviews/OWNER-20261216-02/decision.json'),
        'reused_controls': controls, 'owner_review': {'status': 'NOT_REVIEWED', 'label': '作者尚未驗收'},
        'criteria': {'mechanical': 'exact call provenance, decodable RGBA, observed alpha and border/crop flags',
                     'art': 'AI records hair/boots/grip/left-hand observations and unknown hidden details; owner accepts separately',
                     'native_size': 'Raw PNG must itself be exactly 128x128 in R020; BOX resizing cannot count as native success'},
        'execution': 'Original Luna executes frozen direct-call.js verbatim once; root claims and collects exact artifact',
        'routing': {'API_quota': 'USER_REPORTED_UNAVAILABLE', 'API_or_key_access': False,
                    'role_session': gate.SESSION, 'backing_image_model': 'UNKNOWN', 'seed': 'UNKNOWN'},
        'stops': ['bound hash/hold/destination mismatch: no call', 'previous collection must succeed before next claim',
                  'any image/tool/moderation/protocol/collection failure stops this generation round with no retry',
                  'observed anatomy or requested-dimension failures retained as quality outcomes; no repair/retry'],
        'infrastructure_recovery': 'At most one read-only cmd.exe initialization recovery before generation; record original failure and zero-call evidence',
        'scope_limits': ['n=2 per arm', 'unknown seed/backing model', 'reference re-rendering is not pose/action generalization',
                         'extra context combines cropping and presentation; it does not isolate one anatomical detail'],
    }
    gate.put(g.BASE / 'contract.json', contract)
    tools = [Path(__file__), Path(g.__file__), APP / 'tools/luna_skill_collect.py', APP / 'tools/reference_trial.py',
             APP / 'tools/collect_reference_artifact.py', APP / 'tools/finish_b_repeat.py',
             APP / 'research/experiments/R005/B/P1/palette.json', ROOT / 'AGENTS.md', ROOT / 'LAB_GOVERNANCE.md',
             ROOT / 'lab-registry.json', APP / 'STYLE_TARGET.md',
             APP / 'research/plans/FRONT-SWEEP-20261216/PLAN.md', APP / 'research/reviews/OWNER-20261216-02/decision.json']
    files = sorted(p for p in g.BASE.rglob('*') if p.is_file()) + tools
    for control in controls:
        files += [ROOT / control['raw']['path'], ROOT / control['receipt']['path']]
    gate.put(g.BASE / 'candidate-v2.json', {'status': 'AWAITING_ORIGINAL_ASTRA', 'jobs': g.JOBS,
              'execution_forms': ['literal frozen direct-call.js as exec input',
                                  'exact file cmd-read/store/load/AsyncFunction only with individual full dataflow proof'],
              'bound_files': [row(p) for p in files]})
    print(gate.sha(g.BASE / 'candidate-v2.json'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('round', choices=['R019', 'R020'])
    parser.add_argument('command', choices=['prepare', 'open', 'claim', 'collect', 'close'])
    parser.add_argument('--job')
    args = parser.parse_args()
    g = configure(args.round)
    if args.command == 'prepare': prepare(args.round)
    elif args.command == 'claim':
        if args.job not in g.JOBS: raise ValueError('Unknown job')
        g.claim(args.job)
    elif args.command == 'collect':
        if args.job not in g.JOBS: raise ValueError('Unknown job')
        g.collect(args.job)
    elif args.command == 'open': g.open_lease()
    else: g.close()
