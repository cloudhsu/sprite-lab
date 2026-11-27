from pathlib import Path
import importlib.util
import json
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[1] / 'sprite-layer-lab/tools/build_workflow_report.py'
SPEC = importlib.util.spec_from_file_location('workflow_html_readonly', SOURCE)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class WorkflowHtmlTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / 'viewer').mkdir()
        (self.root / 'evidence/workflows').mkdir(parents=True)
        self.source = self.root / 'evidence/workflows/round.md'
        self.source.write_bytes('# 原始流程\r\n\r\n保留原始位元組。\r\n'.encode())

    def registry(self, rows):
        (self.root / 'evidence/workflows/report-sources.json').write_text(json.dumps({'sources': rows}), encoding='utf-8')

    def test_export_preserves_original_markdown_bytes(self):
        self.registry([{'method': 'R-test', 'source_md': 'evidence/workflows/round.md'}])
        before = self.source.read_bytes()
        result = MODULE.build(self.root)
        self.assertEqual(result['source_writes'], 0)
        self.assertEqual(self.source.read_bytes(), before)
        self.assertIn('原始流程', (self.root / 'viewer/workflows.html').read_text(encoding='utf-8'))

    def test_missing_later_source_does_not_partially_replace_existing_view(self):
        self.registry([{'method': 'R-test', 'source_md': 'evidence/workflows/round.md'},
                       {'method': 'missing', 'source_md': 'evidence/workflows/missing.md'}])
        output = self.root / 'viewer/workflow-content.html'
        output.write_bytes(b'old view')
        with self.assertRaises(FileNotFoundError):
            MODULE.build(self.root)
        self.assertEqual(output.read_bytes(), b'old view')
        self.assertFalse((self.root / 'viewer/workflows.html').exists())

    def test_external_source_is_rejected(self):
        self.registry([{'method': 'external', 'source_md': '../external.md'}])
        with self.assertRaisesRegex(ValueError, 'External workflow source'):
            MODULE.build(self.root)


if __name__ == '__main__':
    unittest.main()
