"""The diary pages of the M series, whose entries are a film and not a text (owner, 2026-12-28).

The shared tools/devlog_series.py expects one TXT and six PNGs per entry and refuses anything else, so this lab keeps its own
layout "video-diary-v1": one folder per entry with the diary film, from M002 on a short clip of the moving result (owner, 2026-12-28), and if there
are any, a vertical film and six pictures.
Written here: index.html, manifest.json, the topic list, the publication record, the how-to and SHA256SUMS. Films, pictures and
the publication register are only read.      usage: python tools/devlog.py [--check | --record M001]
--record first writes size, length and hash of the files of that entry into its post.json."""
import argparse
import csv
import hashlib
import html
import io
import json
import re
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
ROOT = LAB.parent
sys.path.insert(0, str(ROOT / 'tools'))
from devlog_headings import series_heading
from devlog_series import LABELS, PUBLICATION_PLATFORMS, platform_check, publication_note

LAYOUT = 'video-diary-v1'
DIARY, MOTION, REELS = ('影片日誌_720p.mp4', '動作成果_720p.mp4', '直式Reels_720p.mp4')
PICTURES = [f'{i:02}_{label}.png' for i, label in enumerate(LABELS, 1)]
POINTER = b'version https://git-lfs.github.com/spec/v1'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(path):
    """SHA-256 of a file. A film that Git LFS has not fetched yet is a small text that names the hash of the real file."""
    data = path.read_bytes()
    if data.startswith(POINTER):
        return re.search(rb'oid sha256:([0-9a-f]{64})', data).group(1).decode()
    return hashlib.sha256(data).hexdigest()


def record(post_id):
    """after an entry was made or made again: list its files, with what ffprobe says about the films"""
    entry = next(e for e in read(LAB / 'devlogs/series.json')['entries'] if e['post_id'] == post_id)
    meta, files = (ROOT / entry['metadata'], [])
    for path in sorted((LAB / 'devlogs' / entry['path']).iterdir()):
        if path.read_bytes()[:len(POINTER)] == POINTER:
            raise SystemExit('Fetch the films first: git lfs pull')
        f = {'file': path.name, 'sha256': digest(path), 'bytes': path.stat().st_size}
        if path.suffix == '.mp4':
            streams = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(path)]))['streams']
            v = next(x for x in streams if x['codec_type'] == 'video')
            f |= {'width': v['width'], 'height': v['height'], 'frames': int(v['nb_frames']), 'seconds': round(float(v['duration']), 3), 'sound': any(x['codec_type'] == 'audio' for x in streams)}
        files.append(f)
    post = read(meta)
    post['files'] = files
    meta.write_text(json.dumps(post, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def states(ledger, numbers):
    """what the owner has said about each entry; no event means not published"""
    out = {n: {'on': set(), 'off': set(), 'unclear': False, 'event': None} for n in numbers}
    for event in ledger['events']:
        if event['evidence_type'] != 'OWNER_REPORTED' or event['reported_status'] not in ('published', 'unpublished'):
            raise ValueError('Publication status only on the word of the owner')
        named = set(event.get('platforms') or [])
        for n in event['story_numbers']:
            if n not in out:
                raise ValueError('Publication refers to a missing entry')
            s = out[n]
            s['event'] = event['id']
            if event['reported_status'] == 'published':
                s['on'] |= named
                s['off'] -= named
                s['unclear'] = not named and not s['on']
            elif not named:
                raise ValueError('Name the platforms that are no longer published')
            else:
                s['on'] -= named
                s['off'] |= named
    return out


def collect():
    row = next(r for r in read(ROOT / 'lab-registry.json')['labs'] if r['id'] == 'mesh')
    logs = LAB / 'devlogs'
    series = read(logs / 'series.json')
    if series['layout'] != LAYOUT or row['article_layout'] != LAYOUT or series['theme'] != row['theme']:
        raise ValueError('Series and registry differ')
    ledger = read(ROOT / row['publication_register'])
    known = states(ledger, [int(e['post_id'][1:]) for e in series['entries']])
    if sorted(ledger['tracked_posts']) != sorted(e['post_id'] for e in series['entries']):
        raise ValueError('The publication register does not list the same entries')
    stories = []
    for entry in series['entries']:
        post = read(ROOT / entry['metadata'])
        folder = logs / entry['path']
        if not re.fullmatch(r'M\d{3}', entry['post_id']) or post['post_id'] != entry['post_id'] or not folder.name.startswith(entry['post_id'] + '_'):
            raise ValueError('Entry and metadata differ: ' + entry['post_id'])
        here = {p.name for p in folder.iterdir()} if folder.exists() else set()      # git keeps no empty folder: an entry whose films all wait for their upload
        files = {f['file']: f for f in post['files']}
        names = here | {n for n, f in files.items() if f.get('pending_upload') and n in (DIARY, MOTION, REELS)}      # made and recorded, not in the repository yet
        if DIARY not in names or names - {DIARY, MOTION, REELS, *PICTURES} or 0 < len(names & set(PICTURES)) < 6:
            raise ValueError('An entry holds the diary film, and if wanted the clip of the motion, the vertical film and all six pictures: ' + entry['post_id'])
        if set(files) != names:
            raise ValueError('post.json does not list the files of ' + entry['post_id'])
        for n in here:
            if digest(folder / n) != files[n]['sha256']:
                raise ValueError('Changed since it was recorded: ' + n)
        s = known[post['number']]
        story = {'post_id': entry['post_id'], 'number': post['number'], 'title': post['title'], 'heading': series_heading(row['theme'], post['number']),
                 'summary': post['summary'], 'experiments': post['experiments'], 'folder': entry['path'], 'files': post['files'], 'owner_review': post['owner_review'],
                 'status': 'published' if s['on'] or s['unclear'] else 'draft', 'published_platforms': sorted(s['on']), 'publication_evidence': s['event']}
        if s['unclear']:
            story['publication_platforms_unconfirmed'] = True
        stories.append(story)
    if {p.name for p in logs.iterdir() if p.is_dir()} - {e['path'] for e in series['entries']}:
        raise ValueError('A folder in devlogs is not in series.json')
    return row, logs, stories


def page(row, stories):
    e = html.escape
    parts = []
    for s in stories:
        names = {f['file']: f for f in s['files']}
        at = lambda n: e(s['folder'] + '/' + n)
        poster = f' poster="{at(PICTURES[0])}"' if PICTURES[0] in names else ''
        d = names[DIARY]
        out = [f'<article><p class="kind">{e(s["heading"])}</p><h2>{e(s["title"])}</h2><p>{e(s["summary"])}</p>',
               '<p class="state">' + '　'.join(f'{label} {"已發布" if platform_check(s, p) == "✓" else "平台未確認" if platform_check(s, p) == "?" else "未發布"}' for p, label in PUBLICATION_PLATFORMS) + f'　｜　{e(s["owner_review"]["label"])}</p>',
               *([f'<h3>動作成果</h3><video controls loop muted playsinline preload="metadata" src="{at(MOTION)}"></video><p class="file"><a href="{at(MOTION)}" download>下載動作成果</a>　原速，再慢四倍，{names[MOTION]["seconds"]:.0f} 秒，{names[MOTION]["bytes"] / 1e6:.1f} MB</p><h3>影片日誌</h3>'] if MOTION in names else []),
               f'<video controls preload="metadata" src="{at(DIARY)}"></video>',
               f'<p class="file"><a href="{at(DIARY)}" download>下載影片日誌</a>　{d["width"]}×{d["height"]}，{d["seconds"]:.0f} 秒，{d["bytes"] / 1e6:.1f} MB，沒有聲音</p>']
        if REELS in names:
            r = names[REELS]
            out.append(f'<div class="reels"><video controls preload="metadata"{poster} src="{at(REELS)}"></video><div><h3>直式 Reels</h3><p>音樂和揮劍聲由程式合成，沒有取樣。</p><p class="file"><a href="{at(REELS)}" download>下載 Reels</a><br>{r["width"]}×{r["height"]}，{r["seconds"]:.0f} 秒，{r["bytes"] / 1e6:.1f} MB</p></div></div>')
        if PICTURES[0] in names:
            out.append('<h3>六張圖</h3><div class="six">' + ''.join(f'<a href="{at(n)}"><img loading="lazy" src="{at(n)}" alt="{e(n[3:-4])}"><span>{e(n[:-4])}</span></a>' for n in PICTURES) + '</div>')
        links = '　'.join(f'<a href="../research/experiments/{e(x)}/RESULTS.md">{e(x)} 結果</a>' for x in s['experiments'])
        out.append(f'<p>{links}</p></article>')
        parts.append(''.join(out))
    return f'''<!doctype html>
<html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(row['theme'])}｜影片日誌</title>
<style>
:root{{font-family:"Microsoft JhengHei","Noto Sans TC",system-ui,sans-serif;color:#1b2430;background:#f7f4eb}}*{{box-sizing:border-box}}body{{max-width:1000px;margin:auto;padding:28px 20px 60px;line-height:1.8}}h1{{font-size:clamp(24px,4vw,34px);line-height:1.4;margin:0}}h2{{font-size:26px;line-height:1.4;margin:0 0 6px}}h3{{font-size:19px;margin:26px 0 8px}}a{{color:#1c685c}}
article{{background:#fffffb;border:1px solid #d4d0c2;border-radius:14px;padding:22px;margin:22px 0}}.kind,.state,.file,.lead{{color:#5c646c}}.kind{{margin:0}}video{{width:100%;border-radius:10px;background:#22262c;display:block}}
.reels{{display:grid;grid-template-columns:minmax(0,300px) 1fr;gap:22px;margin-top:22px;align-items:start}}.reels h3{{margin-top:0}}.six{{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px}}.six a{{text-decoration:none;font-size:14px}}.six img{{width:100%;display:block;border-radius:8px;border:1px solid #d4d0c2}}@media(max-width:640px){{.reels{{grid-template-columns:1fr}}}}
</style>
<h1>{e(row['theme'])}</h1>
<p class="lead">M 系列用影片當日誌，不另外寫長文。影片放在 Git LFS；如果這裡播不出來，先在倉庫執行 git lfs pull；資料夾裡沒有影片檔，就是還沒上傳。　<a href="發布紀錄.md">發布紀錄</a>　<a href="../00_START_HERE.md">Lab入口</a></p>
{''.join(parts) or '<p>目前零篇。</p>'}
</html>
'''


def outputs():
    row, logs, stories = collect()
    done = sum(s['status'] == 'published' for s in stories)
    dump = lambda o: json.dumps(o, ensure_ascii=False, indent=2) + '\n'
    out = {'index.html': page(row, stories),
           'manifest.json': dump({'schema_version': 2, 'lab_id': 'mesh', 'layout': LAYOUT, 'theme': row['theme'], 'topics': len(stories), 'published': done, 'drafts': len(stories) - done,
                                  'publication_authority': '../' + row['publication_register'].split('/', 1)[1], 'stories': stories})}
    stream = io.StringIO(newline='')
    w = csv.writer(stream)
    w.writerow(['篇號', '大主題', '子標題', '狀態'] + [label for _, label in PUBLICATION_PLATFORMS] + ['註記', '資料夾'])
    for s in stories:
        w.writerow([s['post_id'], row['theme'], s['title'], s['status']] + [platform_check(s, p) for p, _ in PUBLICATION_PLATFORMS] + [publication_note(s), s['folder']])
    out['主題目錄.csv'] = '\ufeff' + stream.getvalue()
    lines = ['# 發布紀錄', '', '依使用者確認；未查詢社群平台，不追蹤發布時間及貼文連結。', '', '唯一狀態來源：`' + row['publication_register'] + '`。此頁及網頁都是投影。', '',
             '✓ 已發布；- 未發布；? 平台未確認（不視為未發布）。', '', '| 篇號 | 主題 | 狀態 | Facebook | Instagram | Threads | 註記 |', '| --- | --- | --- | --- | --- | --- | --- |']
    for s in stories:
        lines.append(f"| {s['post_id']} | {s['title']} | {'已發布' if s['status'] == 'published' else '草稿'} | " + ' | '.join(platform_check(s, p) for p, _ in PUBLICATION_PLATFORMS) + f" | {publication_note(s) or '—'} |")
    out['發布紀錄.md'] = '\n'.join(lines) + '\n'
    out['使用方式.txt'] = ('M 系列用影片當日誌（使用者 2026-12-28 指示），不寫發文內容.txt，也不寫長文。\n'
        f'每篇一個 Mnnn_主題 資料夾：必有「{DIARY}」；M002 起另有「{MOTION}」，每個實驗會動的成果（使用者 2026-12-28 指示）；可另附「{REELS}」和六張 1080x1350 PNG（檔名與其他系列相同）。\n'
        '影片日誌單看就要懂：這輪在試什麼、怎麼做、哪些做到、哪些有瑕疵、哪些做不到，並標明作者尚未驗收。\n'
        '影片用 Git LFS 保存，設定只在 sprite-mesh-lab/.gitattributes。沒有裝 git-lfs 的電腦只會看到一個小文字檔；裝好後執行 git lfs pull。\n'
        '影片做好但還沒上傳時，post.json 會標 pending_upload，並記下檔案的雜湊；補上同一個檔案就對得起來。\n'
        '契約、每一步紀錄、量測和失敗仍以文字留在 research。\n'
        '更新本頁、目錄和發布紀錄：python sprite-mesh-lab/tools/devlog.py；檢查加 --check。\n'
        '共用的 tools/devlog_series.py 只接受一份 TXT 加六張 PNG，不能用在本系列。\n'
        '發布狀態只依使用者確認，寫在 research/publications/MESH-SERIES/publication-status.json 的 events。\n')
    data = {n: t.encode('utf-8') for n, t in out.items()}
    files = {p.relative_to(logs).as_posix(): p for p in logs.rglob('*') if p.is_file() and p.name != 'SHA256SUMS' and not p.name.endswith('.pending')}
    sums = {n: hashlib.sha256(b).hexdigest() for n, b in data.items()} | {n: digest(p) for n, p in files.items() if n not in data}
    sums |= {s['folder'] + '/' + f['file']: f['sha256'] for s in stories for f in s['files']}
    data['SHA256SUMS'] = ''.join(f'{sums[n]}  {n}\n' for n in sorted(sums)).encode('utf-8')
    return logs, data, stories


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--check', action='store_true', help='write nothing; fail if a page is out of date')
    a.add_argument('--record', metavar='M001', help='list the files of this entry in its post.json first')
    check, new = vars(a.parse_args()).values()
    if new:
        record(new)
    logs, data, stories = outputs()
    old = [n for n, b in data.items() if not (logs / n).exists() or (logs / n).read_bytes() != b]
    if check and old:
        raise SystemExit('Out of date: ' + ', '.join(old))
    if not check:
        for n in old:
            (logs / n).write_bytes(data[n])
    print(json.dumps({'status': 'PASS', 'topics': len(stories), 'published': sum(s['status'] == 'published' for s in stories), 'check': check, 'changed': len(old)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
