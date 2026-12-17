from pathlib import Path
import importlib.util
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from validate_labs import validate

spec = importlib.util.spec_from_file_location('comfy_lab_viewer', ROOT / 'sprite-comfyui-lab/serve_viewer.py')
viewer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(viewer)
snapshot_spec = importlib.util.spec_from_file_location('comfy_snapshot', ROOT / 'sprite-comfyui-lab/tools/snapshot_environment.py')
snapshot_module = importlib.util.module_from_spec(snapshot_spec)
snapshot_spec.loader.exec_module(snapshot_module)


class ComfyLabTests(unittest.TestCase):
    def setUp(self):
        self.app = ROOT / 'sprite-comfyui-lab'
        handler = viewer.lab_handler(self.app)
        self.handler = handler.__new__(handler)

    def test_runtime_source_and_environment_are_not_served(self):
        for path in ('/runtime/ComfyUI/main.py', '/runtime/venv/Scripts/python.exe', '/%72untime/comfy-server.json'):
            with self.subTest(path=path), self.assertRaises(PermissionError):
                self.handler.translate_path(path)

    def test_parent_traversal_is_rejected(self):
        with self.assertRaises(PermissionError):
            self.handler.translate_path('/../lab-registry.json')

    def test_formal_receipts_are_readable(self):
        path = self.handler.translate_path('/research/initialization/COMFY-INIT-20261217/download.json')
        self.assertEqual(Path(path), self.app / 'research/initialization/COMFY-INIT-20261217/download.json')

    def test_unknown_lab_is_an_explicit_error(self):
        self.assertEqual(validate(ROOT, 'missing-lab'), ['Unknown lab identity: missing-lab'])

    def test_new_lab_structure_and_empty_reader_are_consistent(self):
        self.assertEqual(validate(ROOT, 'comfyui'), [])

    def test_unobserved_service_is_unknown(self):
        result = snapshot_module.service_observations(None)
        self.assertEqual(result['backend'], 'UNKNOWN')
        self.assertEqual(result['custom_nodes_enabled'], 'UNKNOWN')
        self.assertEqual(result['partner_nodes_enabled'], 'UNKNOWN')

    def test_service_device_is_not_assumed_cpu(self):
        result = snapshot_module.service_observations({'system': {'argv': ['main.py']}, 'devices': [{'type': 'cuda'}]})
        self.assertEqual(result['backend'], 'CUDA')
        self.assertEqual(result['custom_nodes_enabled'], 'UNKNOWN')

    def test_explicit_server_disable_flags_are_observed(self):
        result = snapshot_module.service_observations({'system': {'argv': ['main.py', '--offline', '--disable-all-custom-nodes']}, 'devices': [{'type': 'cpu'}]})
        self.assertEqual(result['backend'], 'CPU')
        self.assertIs(result['custom_nodes_enabled'], False)
        self.assertIs(result['partner_nodes_enabled'], False)

    def test_custom_whitelist_override_is_not_reported_fully_disabled(self):
        for override in (['--whitelist-custom-nodes', 'one-node'], ['--whitelist-custom-nodes=one-node']):
            with self.subTest(override=override):
                result = snapshot_module.service_observations({'system': {'argv': ['main.py', '--disable-all-custom-nodes', *override]}})
                self.assertEqual(result['custom_nodes_enabled'], 'UNKNOWN')
                self.assertIs(result['custom_whitelist_override'], True)


if __name__ == '__main__': unittest.main()
