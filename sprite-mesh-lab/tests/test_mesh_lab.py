"""Checks of the saved run and of the code that made it. Run from the repository: python -m unittest sprite-mesh-lab/tests/test_mesh_lab.py"""
import hashlib
import json
import sys
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

LAB = Path(__file__).resolve().parents[1]
ROOT = LAB.parent
sys.path[:0] = [str(LAB / 'tools'), str(ROOT / 'tools')]
import rig
from imgops import label
from render import EXPO

RUN = LAB / 'research/experiments/R002'
DIRECTIONS = 'N NE E SE S SW W NW'.split()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class SavedRunTests(unittest.TestCase):
    def test_source_pictures_are_the_ones_of_the_contract(self):
        wanted = {a['direction']: a for a in read(RUN / 'contract.json')['input_artifacts'] if 'direction' in a}
        for d in DIRECTIONS:
            with self.subTest(direction=d):
                r = read(RUN / f'rigs/{d}.json')
                self.assertEqual((r['source'], r['source_sha256']), (wanted[d]['path'], wanted[d]['sha256']))
                self.assertEqual(sha(ROOT / r['source']), r['source_sha256'])

    def test_exposures_follow_the_layer_lab_timeline(self):
        frames = read(ROOT / 'sprite-layer-lab/action-timeline.json')['frames']
        self.assertEqual([(f['id'], f['duration_ms']) for f in frames], [(a, b) for a, b, _ in EXPO])

    def test_frames_match_their_receipts_on_a_fixed_canvas(self):
        for d in DIRECTIONS:
            seq = read(RUN / f'frames/{d}/sequence.json')
            self.assertEqual(sum(e['duration_ms'] for e in seq['exposures']), 745)
            for e in seq['exposures']:
                with self.subTest(direction=d, frame=e['id']):
                    path = RUN / f'frames/{d}' / e['file']
                    self.assertEqual(sha(path), e['sha256'])
                    with Image.open(path) as im:
                        self.assertEqual((im.size, im.mode), ((1254, 1254), 'RGBA'))
            self.assertEqual(seq['exposures'][0]['sha256'], seq['exposures'][-1]['sha256'])

    def test_sword_and_arm_never_change_length(self):
        for d in DIRECTIONS:
            seq = read(RUN / f'frames/{d}/sequence.json')
            joints = [x['joints'] for x in seq['exposures'] + seq['smooth']]
            for a, b in (('S', 'E'), ('E', 'W'), ('G', 'TIP')):
                n = [np.hypot(*np.subtract(j[a], j[b])) for j in joints]
                with self.subTest(direction=d, part=a + b):
                    self.assertLess(max(n) - min(n), 0.05)

    def test_only_west_borrows_and_says_so(self):
        motion, verdict = read(RUN / 'motion.json'), read(RUN / 'verdicts.json')
        self.assertEqual([d for d in DIRECTIONS if 'borrow' in motion[d]], ['W'])
        self.assertEqual(verdict['directions']['W']['level'], 'no')
        self.assertIn('W-BORROW', verdict['directions']['W']['group_shown'])
        self.assertEqual(verdict['owner_review']['status'], 'NOT_REVIEWED')

    def test_every_layer_has_a_mask_of_what_was_filled_in(self):
        for d in DIRECTIONS:
            for name, row in read(RUN / f'layers/{d}/layers.json')['layers'].items():
                with self.subTest(direction=d, layer=name):
                    self.assertEqual(sha(RUN / f'layers/{d}/{name}.png'), row['sha256'])
                    with Image.open(RUN / f'layers/{d}/{name}.png') as a, Image.open(RUN / f'layers/{d}/{name}.filled.png') as b:
                        self.assertEqual(a.size, b.size)

    def test_frozen_contracts_are_untouched(self):
        for row in read(LAB / 'research/amendments/MESH-R002-A01.json')['applies_to']:
            self.assertEqual(sha(ROOT / row['path']), row['sha256'])


class RigTests(unittest.TestCase):
    def test_shoulder_plate_is_back_after_a_full_circle(self):
        self.assertAlmostEqual(rig.turn(2 * np.pi), 0, places=6)
        self.assertAlmostEqual(rig.turn(-2 * np.pi), 0, places=6)
        self.assertGreater(rig.turn(np.radians(60)), 0)

    def test_leg_joints_keep_their_lengths(self):
        knee, ankle = rig.ik(np.array([0., 0.]), np.array([30., 150.]), 100, 90, 1)
        self.assertAlmostEqual(np.hypot(*knee), 100, places=6)
        self.assertAlmostEqual(np.hypot(*(ankle - knee)), 90, places=6)

    def test_values_a_key_leaves_out_stay(self):
        keys = [[0, {'U': 0, 'dx': 5}], [100, {'U': 10}, 'l'], [200, {'U': 20}, 'l']]
        self.assertEqual(rig.track(keys, 150), {'U': 15, 'dx': 5})

    def test_label_joins_a_ring_and_keeps_its_hole_apart(self):
        m = np.zeros((7, 7), bool)
        m[1:6, 1:6] = True
        m[3, 3] = False
        self.assertEqual(label(m)[1], 1)
        self.assertEqual(label(~m)[1], 2)


if __name__ == '__main__':
    unittest.main()
