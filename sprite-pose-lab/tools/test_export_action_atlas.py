"""Validate variable motion timing and lossless cells without generated artwork."""
import copy
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from PIL import Image
from export_action_atlas import export


class MotionExportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.raw = self.root / 'synthetic-grid.png'
        image = Image.new('RGBA', (30, 30))
        for index in range(9):
            tile = Image.new('RGBA', (10, 10), (index * 20, 50, 120, 255))
            image.paste(tile, (index % 3 * 10, index // 3 * 10))
        image.save(self.raw)
        self.recipe = {'action': 'idle', 'direction': 'W', 'raw_sha256': hashlib.sha256(self.raw.read_bytes()).hexdigest(),
                       'grid': [3, 3], 'cells': [{'id': f'C{i + 1}', 'index': i} for i in range(3)],
                       'exposures': [{'source': c, 'duration_ms': d} for c, d in [('C1', 300), ('C2', 180), ('C3', 300), ('C2', 180)]],
                       'playback': 'loop'}

    def test_three_sources_four_exposures_and_unused_windows(self):
        out = self.root / 'export'
        receipt = export(self.raw, out, self.recipe)
        self.assertEqual((receipt['native_candidate_cells'], receipt['exposure_count'], receipt['duration_ms']), (3, 4, 960))
        self.assertEqual(len(list((out / 'native-cells').glob('*.png'))), 9)
        self.assertEqual((out / 'frames/F02.png').read_bytes(), (out / 'frames/F04.png').read_bytes())
        self.assertNotEqual((out / 'frames/F01.png').read_bytes(), (out / 'frames/F04.png').read_bytes())

    def test_hurt_four_sources_once_without_implicit_idle_return(self):
        recipe = copy.deepcopy(self.recipe)
        recipe.update(action='hurt', playback='once', cells=[{'id': f'C{i + 1}', 'index': i} for i in range(4)],
                      exposures=[{'source': f'C{i + 1}', 'duration_ms': d} for i, d in enumerate([55, 95, 110, 140])])
        out = self.root / 'hurt'
        receipt = export(self.raw, out, recipe)
        self.assertEqual(receipt['duration_ms'], 400)
        self.assertNotEqual((out / 'frames/F01.png').read_bytes(), (out / 'frames/F04.png').read_bytes())

    def test_adjacent_holds_preserve_total_exposure(self):
        recipe = copy.deepcopy(self.recipe)
        recipe['exposures'] = [{'source': 'C1', 'duration_ms': 100}, {'source': 'C1', 'duration_ms': 200}, {'source': 'C2', 'duration_ms': 90}]
        receipt = export(self.raw, self.root / 'hold', recipe)
        self.assertEqual(receipt['exposure_count'], 3)
        self.assertEqual(receipt['duration_ms'], 390)
        self.assertTrue(receipt['decoded_exposure_pixels_verified'])

    def test_invalid_source_duration_grid_and_hash_write_nothing(self):
        cases = []
        invalid = copy.deepcopy(self.recipe); invalid['exposures'][0]['source'] = 'MISSING'; cases.append(invalid)
        invalid = copy.deepcopy(self.recipe); invalid['exposures'][0]['duration_ms'] = 0; cases.append(invalid)
        invalid = copy.deepcopy(self.recipe); invalid['grid'] = [4, 3]; cases.append(invalid)
        invalid = copy.deepcopy(self.recipe); invalid['raw_sha256'] = 'bad'; cases.append(invalid)
        for index, invalid in enumerate(cases):
            with self.subTest(index=index):
                out = self.root / f'invalid{index}'
                with self.assertRaises(ValueError): export(self.raw, out, invalid)
                self.assertFalse(out.exists())

    def test_existing_destination_is_retained(self):
        out = self.root / 'old'; out.mkdir(); marker = out / 'keep.txt'; marker.write_text('retained')
        with self.assertRaises(ValueError): export(self.raw, out, self.recipe)
        self.assertEqual(marker.read_text(), 'retained')

    def test_windows_case_collisions_unused_names_and_devices_write_nothing(self):
        for names in [['C1', 'c1'], ['C1', 'unused03'], ['CON'], ['nul'], ['COM1'], ['lpt9']]:
            with self.subTest(names=names):
                recipe = copy.deepcopy(self.recipe)
                recipe['cells'] = [{'id': name, 'index': i} for i, name in enumerate(names)]
                recipe['exposures'] = [{'source': names[0], 'duration_ms': 100}]
                out = self.root / ('invalid-' + '-'.join(names))
                with self.assertRaises(ValueError): export(self.raw, out, recipe)
                self.assertFalse(out.exists())

    def test_mismatched_apng_raises_instead_of_emitting_success_receipt(self):
        original_save = Image.Image.save
        def corrupt_save(image, path, *args, **kwargs):
            if Path(path).name == 'animation.png':
                kwargs['append_images'] = [Image.new('RGBA', image.size, (255, 0, 0, 255)) for _ in kwargs['append_images']]
            return original_save(image, path, *args, **kwargs)
        out = self.root / 'corrupt'
        with patch.object(Image.Image, 'save', corrupt_save):
            with self.assertRaisesRegex(ValueError, 'pixels differ'): export(self.raw, out, self.recipe)
        self.assertFalse((out / 'receipt.json').exists())


if __name__ == '__main__':
    unittest.main()
