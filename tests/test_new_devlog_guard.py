from pathlib import Path
import hashlib
import importlib.util
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'sprite-layer-lab/evidence/publications/DEVLOG-20261127-LAYER/build.py'
spec = importlib.util.spec_from_file_location('new_devlog_build', SOURCE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class NewDevlogGuardTests(unittest.TestCase):
    def test_retired_batch_write_stops_before_io(self):
        with self.assertRaisesRegex(SystemExit, 'retired by MLAB-002'):
            module.build(write=True)

    def test_unknown_owner_edit_is_rejected_without_writing(self):
        with tempfile.TemporaryDirectory(prefix='sprite-copy-guard-') as directory:
            folder = Path(directory).resolve()
            self.assertTrue(folder.is_relative_to(Path(tempfile.gettempdir()).resolve()))
            file = folder / 'post.txt'
            file.write_bytes('作者修改'.encode())
            with self.assertRaises(SystemExit):
                module.protect_owner_copy(file, '產稿來源'.encode(), hashlib.sha256(b'old output').hexdigest())
            self.assertEqual(file.read_bytes(), '作者修改'.encode())

    def test_recorded_unchanged_output_can_be_rebuilt(self):
        with tempfile.TemporaryDirectory(prefix='sprite-copy-guard-') as directory:
            folder = Path(directory).resolve()
            self.assertTrue(folder.is_relative_to(Path(tempfile.gettempdir()).resolve()))
            file = folder / 'post.txt'
            file.write_bytes(b'recorded output')
            module.protect_owner_copy(file, b'updated source', hashlib.sha256(file.read_bytes()).hexdigest())
            self.assertEqual(file.read_bytes(), b'recorded output')

    def test_new_file_and_exact_text_are_allowed(self):
        with tempfile.TemporaryDirectory(prefix='sprite-copy-guard-') as directory:
            folder = Path(directory).resolve()
            self.assertTrue(folder.is_relative_to(Path(tempfile.gettempdir()).resolve()))
            file = folder / 'post.txt'
            module.protect_owner_copy(file, b'new', None)
            self.assertFalse(file.exists())
            file.write_bytes(b'exact')
            module.protect_owner_copy(file, b'exact', None)


if __name__ == '__main__':
    unittest.main()
