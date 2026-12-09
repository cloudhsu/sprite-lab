import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / 'comparisons/research/model-access/API-GPT26-20261209-A01/run_probe.py'
SPEC = importlib.util.spec_from_file_location('model_probe_under_test', SCRIPT)
PROBE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PROBE)


class ProbeGuards(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve() / 'repo'
        self.attempt = self.root / 'comparisons/research/model-access/probe'
        self.attempt.mkdir(parents=True)
        self.hold = self.root / 'sprite-layer-lab/runtime/generation-hold.json'
        self.hold.parent.mkdir(parents=True)
        self.original = b'{"active":true,"allowed_trial_jobs":{"old":{"unchanged":true}}}\r\n'
        self.hold.write_bytes(self.original)
        self.key = Path(self.temp.name) / 'api_key.txt'
        self.secret = 'sk-proj-fake-unittest-secret-123456789'
        self.key.write_text(self.secret)
        self.packet = {'job_id': 'test', 'model': 'gpt-image-2.6-sunburst',
                       'cli_invocation_budget': 1, 'bound_inputs': [],
                       'credential_file': str(self.key), 'output': str(self.attempt / 'raw.png'),
                       'command': ['not-executed-cli'],
                       'parent_hold_sha256': hashlib.sha256(self.original).hexdigest()}
        self.packet_bytes = json.dumps(self.packet).encode()
        (self.attempt / 'packet.json').write_bytes(self.packet_bytes)
        (self.attempt / 'review.json').write_text(json.dumps({'status': 'APPROVED',
            'packet_sha256': hashlib.sha256(self.packet_bytes).hexdigest()}))
        self.addCleanup(patch.stopall)
        patch.object(PROBE, 'ROOT', self.root).start()
        patch.object(PROBE, 'ATTEMPT', self.attempt).start()

    def test_rejected_packet_stops_before_subprocess_or_claim(self):
        (self.attempt / 'review.json').write_text('{"status":"REJECTED","packet_sha256":"wrong"}')
        with patch.object(PROBE.subprocess, 'run') as run:
            with self.assertRaisesRegex(ValueError, 'approval'):
                PROBE.main()
            run.assert_not_called()
        self.assertFalse((self.attempt / 'claim.json').exists())
        self.assertEqual(self.hold.read_bytes(), self.original)

    def test_existing_output_is_not_overwritten(self):
        raw = self.attempt / 'raw.png'
        raw.write_bytes(b'original-art')
        with patch.object(PROBE.subprocess, 'run') as run:
            with self.assertRaisesRegex(ValueError, 'Protected output'):
                PROBE.main()
            run.assert_not_called()
        self.assertEqual(raw.read_bytes(), b'original-art')

    def test_failure_redacts_key_restores_hold_and_disallows_second_call(self):
        response = subprocess.CompletedProcess([], 1, '', 'Error code: 401; rejected ' + self.secret)
        with patch.object(PROBE.subprocess, 'run', return_value=response) as run, contextlib.redirect_stdout(io.StringIO()) as captured:
            PROBE.main()
            run.assert_called_once()
            self.assertEqual(run.call_args.kwargs['env']['PYTHONDONTWRITEBYTECODE'], '1')
        self.assertEqual(self.hold.read_bytes(), self.original)
        for file in self.attempt.iterdir():
            if file.is_file():
                self.assertNotIn(self.secret.encode(), file.read_bytes())
        self.assertNotIn(self.secret, captured.getvalue())
        result = json.loads((self.attempt / 'result.json').read_bytes())
        self.assertEqual((result['cli_invocations'], result['returned_images']), (1, 0))
        self.assertEqual(result['http_error_status'], 401)
        with patch.object(PROBE.subprocess, 'run') as second:
            with self.assertRaises(FileExistsError):
                PROBE.main()
            second.assert_not_called()

    def test_timeout_restores_original_hold(self):
        with patch.object(PROBE.subprocess, 'run', side_effect=subprocess.TimeoutExpired(['cli'], 300)), contextlib.redirect_stdout(io.StringIO()):
            PROBE.main()
        result = json.loads((self.attempt / 'result.json').read_bytes())
        self.assertEqual(result['status'], 'EXECUTION_ERROR')
        self.assertTrue(result['parent_hold_restored_exactly'])
        self.assertEqual(self.hold.read_bytes(), self.original)

    def test_existing_log_blocks_before_call_without_overwriting(self):
        log = self.attempt / 'stdout.txt'
        log.write_bytes(b'previous-record')
        with patch.object(PROBE.subprocess, 'run') as run:
            with self.assertRaises(FileExistsError):
                PROBE.main()
            run.assert_not_called()
        self.assertEqual(log.read_bytes(), b'previous-record')

    def test_non_png_is_retained_but_not_marked_successful(self):
        def returned_jpeg(*args, **kwargs):
            from PIL import Image
            Image.new('RGB', (2, 2), 'blue').save(self.attempt / 'raw.png', format='JPEG')
            return subprocess.CompletedProcess([], 0, 'one image returned', '')
        with patch.object(PROBE.subprocess, 'run', side_effect=returned_jpeg), contextlib.redirect_stdout(io.StringIO()):
            PROBE.main()
        result = json.loads((self.attempt / 'result.json').read_bytes())
        self.assertEqual(result['status'], 'IMAGE_FORMAT_CHECK_FAILED')
        self.assertEqual(result['output']['format'], 'JPEG')
        self.assertTrue((self.attempt / 'raw.png').exists())
        self.assertEqual(self.hold.read_bytes(), self.original)


if __name__ == '__main__':
    unittest.main()
