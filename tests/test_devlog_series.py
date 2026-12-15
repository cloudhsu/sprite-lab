import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

MODULE = Path(__file__).resolve().parents[1] / 'tools/devlog_series.py'
SPEC = importlib.util.spec_from_file_location('devlog_series_under_test', MODULE)
SERIES = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SERIES)
from devlog_headings import number_post_headings, series_heading


class SeriesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.logs = self.root / 'lab/devlogs'
        self.folder = self.logs / 'L001_topic'
        self.folder.mkdir(parents=True)
        self.metadata = self.root / 'lab/private/L001/post.json'
        self.save('lab-registry.json', {'labs': [{'id': 'layer', 'path': 'lab', 'devlogs': 'lab/devlogs',
            'series': 'lab/devlogs/series.json', 'theme': 'Theme', 'series_prefix': 'L',
            'post_metadata_root': 'lab/private', 'publication_register': 'lab/ledger.json'}]})
        self.series = {'layout': 'flat-post-files-v1', 'theme': 'Theme', 'lab_id': 'layer',
                       'publication_authority': '../ledger.json', 'entries': [
                       {'post_id': 'L001', 'path': 'L001_topic', 'metadata': 'lab/private/L001/post.json'}]}
        self.save('lab/devlogs/series.json', self.series)
        self.save('lab/ledger.json', {'events': [{'id': 'P1', 'reported_status': 'published',
            'evidence_type': 'OWNER_REPORTED', 'story_numbers': [1], 'platforms': ['facebook', 'threads']}]})
        self.save('lab/private/L001/post.json', {'post_id': 'L001', 'number': 1, 'title': 'Topic',
            'folder': 'devlogs/L001_topic', 'facebook': 'stale copy', 'sources': ['frozen evidence']})
        self.raw = ('\ufeff【Theme-1】\n\nOwner edit __TOPIC_COUNT__ </script>\n\n' + '═' * 22 +
            '\nThreads：主文與依序回覆\n' + '═' * 22 + '\n\n1/3 【Theme-1】\n\nOne\n\n2/3 Two\n\n3/3 Three\n').encode()
        (self.folder / '發文內容.txt').write_bytes(self.raw)
        for i, label in enumerate(SERIES.LABELS, 1):
            (self.folder / f'{i:02}_{label}.png').write_bytes(b'unchanged-image')
        (self.logs / 'index.html').write_text('old reader')
        target = self.root / 'shared/templates/devlog-reader.html'
        target.parent.mkdir(parents=True)
        target.write_text('<h1>__SERIES_THEME__</h1>__TOPIC_COUNT__<script>const stories=__STORIES_JSON__;</script>')

    def test_muse_format_keeps_hook_first_and_heading_last(self):
        meta=json.loads(self.metadata.read_bytes());meta['threads_copy_format']='muse-three-part-v1'
        self.metadata.write_text(json.dumps(meta),encoding='utf-8')
        body=self.raw.decode('utf-8').replace('1/3 【Theme-1】\n\nOne','1/3 Hook first.\n\nOne\n\n【Theme-1】 · 1/3')
        (self.folder/'發文內容.txt').write_text(body,encoding='utf-8')
        rows=SERIES.collect(self.root)[3]
        self.assertTrue(rows[0]['threads'][0].startswith('1/3 Hook first.'))
        self.assertTrue(rows[0]['threads'][0].endswith('【Theme-1】 · 1/3'))

    def test_muse_format_rejects_missing_series_number(self):
        meta=json.loads(self.metadata.read_bytes());meta['threads_copy_format']='muse-three-part-v1'
        self.metadata.write_text(json.dumps(meta),encoding='utf-8')
        with self.assertRaises(ValueError):SERIES.collect(self.root)

    def save(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, ensure_ascii=False), encoding='utf-8')

    def test_sync_preserves_owner_bytes_and_is_idempotent(self):
        before = {p.name: p.read_bytes() for p in self.folder.iterdir()}
        first = SERIES.sync(self.root)
        self.assertEqual((first['topics'], first['published']), (1, 1))
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.folder.iterdir()})
        meta = SERIES.read(self.metadata)
        self.assertIn('Owner edit', meta['facebook'])
        self.assertEqual(meta['sources'], ['frozen evidence'])
        reader = (self.logs / 'index.html').read_text(encoding='utf-8')
        self.assertIn('Owner edit __TOPIC_COUNT__ \\u003c/script>', reader)
        self.assertEqual(SERIES.sync(self.root, check=True)['changed_projections'], 0)
        self.assertNotIn('frozen evidence', reader)
        self.assertNotIn('sources', SERIES.read(self.logs / 'manifest.json')['stories'][0])
        self.assertEqual(SERIES.read(self.logs / 'manifest.json')['stories'][0]['heading'], '【Theme-1】')

    def test_wrong_post_number_is_rejected_before_projection_write(self):
        (self.folder / '發文內容.txt').write_bytes(self.raw.replace('【Theme-1】'.encode(), '【Theme-2】'.encode()))
        with self.assertRaisesRegex(ValueError, 'numbered series theme'):
            SERIES.sync(self.root)
        self.assertEqual((self.logs / 'index.html').read_text(), 'old reader')

    def test_checksum_order_uses_relative_posix_names(self):
        SERIES.sync(self.root)
        names = [line.split('  ', 1)[1] for line in (self.logs / 'SHA256SUMS').read_text('utf-8').splitlines()]
        self.assertEqual(names, sorted(names))

    def test_numbering_changes_only_two_lines_and_keeps_bom_and_newlines(self):
        for newline in ('\n', '\r\n'):
            before = ('\ufeff【Theme】' + newline + 'Owner says 【Theme】 #tag' + newline +
                      '1/3 【Theme】' + newline + 'Body' + newline).encode('utf-8')
            expected = ('\ufeff【Theme-11】' + newline + 'Owner says 【Theme】 #tag' + newline +
                        '1/3 【Theme-11】' + newline + 'Body' + newline).encode('utf-8')
            after = number_post_headings(before, 'Theme', 11)
            self.assertEqual(after, expected)
            self.assertEqual(number_post_headings(after, 'Theme', 11), after)

    def test_numbering_rejects_ambiguous_or_wrong_headings(self):
        for raw in ('【Theme】\nNo thread', '【Theme】\n1/3 【Theme】\n1/3 【Theme】\n',
                    '【Theme-2】\n1/3 【Theme】\n'):
            with self.assertRaises(ValueError):
                number_post_headings(raw.encode('utf-8'), 'Theme', 1)
        with self.assertRaises(ValueError):
            series_heading('Theme', 0)

    def test_platform_confirmation_is_additive(self):
        ledger = SERIES.read(self.root / 'lab/ledger.json')
        ledger['events'][0]['platforms'] = ['facebook']
        ledger['events'].append({**ledger['events'][0], 'id': 'P2', 'platforms': ['threads']})
        self.save('lab/ledger.json', ledger)
        SERIES.sync(self.root)
        self.assertEqual(SERIES.read(self.metadata)['published_platforms'], ['facebook', 'threads'])

    def test_missing_image_fails_before_any_projection_write(self):
        next(self.folder.glob('*.png')).unlink()
        before = self.metadata.read_bytes()
        with self.assertRaisesRegex(ValueError, 'one TXT and six PNGs'):
            SERIES.sync(self.root)
        self.assertEqual((self.logs / 'index.html').read_text(), 'old reader')
        self.assertEqual(before, self.metadata.read_bytes())

    def test_duplicate_id_is_rejected(self):
        self.series['entries'].append(copy.deepcopy(self.series['entries'][0]))
        self.save('lab/devlogs/series.json', self.series)
        with self.assertRaisesRegex(ValueError, 'duplicate post ID'):
            SERIES.sync(self.root)

    def test_path_escape_is_rejected(self):
        self.series['entries'][0]['path'] = '../../outside'
        self.save('lab/devlogs/series.json', self.series)
        with self.assertRaisesRegex(ValueError, 'External path'):
            SERIES.sync(self.root)

    def test_missing_reader_can_be_recreated_from_authoritative_inputs(self):
        (self.logs / 'index.html').unlink()
        SERIES.sync(self.root)
        self.assertTrue((self.logs / 'index.html').is_file())

    def test_malformed_thread_parts_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'three ordered'):
            SERIES.parse_copy(self.raw.replace(b'2/3 Two', b'3/3 Two'))


if __name__ == '__main__':
    unittest.main()
