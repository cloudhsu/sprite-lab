"""Checks of the saved run and of the code that made it. Run from the repository: python -m unittest sprite-mesh-lab/tests/test_mesh_lab.py"""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

LAB = Path(__file__).resolve().parents[1]
ROOT = LAB.parent
sys.path[:0] = [str(LAB / 'tools'), str(ROOT / 'tools')]
import devlog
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



class KeyActionTests(unittest.TestCase):
    def test_every_pick_is_a_picture_of_the_contract(self):
        import pose_source
        r3 = LAB / 'research/experiments/R003'
        wanted = {(a['direction'], a['frame']): a for a in read(r3 / 'contract.json')['input_artifacts']}
        self.assertEqual(len(wanted), 64)
        picks = read(r3 / 'selection.json')['directions']
        self.assertEqual(set(picks), set(DIRECTIONS))
        for d, s in picks.items():
            for f, level, note in zip(s['picks'], s['level'], s['note']):
                with self.subTest(direction=d, frame=f):
                    self.assertEqual(sha(ROOT / pose_source.path(d, f)), wanted[d, f]['sha256'])
                    self.assertEqual(level != 'ok', bool(note))

    def test_steps_are_numbered_and_in_time_order(self):
        for run in ('R003', 'R004', 'R005', 'R006', 'R007'):
            e = [json.loads(x) for x in (LAB / f'research/experiments/{run}/workflow-events.jsonl').read_text(encoding='utf-8').splitlines()]
            self.assertEqual([x['seq'] for x in e], list(range(1, len(e) + 1)))
            self.assertEqual([x['at_utc'] for x in e], sorted(x['at_utc'] for x in e))
            self.assertTrue(all(x['aim'] for x in e))


class ThreePictureTests(unittest.TestCase):
    R4 = LAB / 'research/experiments/R004'

    def test_only_the_three_picks_of_each_direction_are_cut(self):
        wanted = {(a['direction'], a['pose']): a for a in read(self.R4 / 'contract.json')['input_artifacts'] if 'pose' in a}
        self.assertEqual(len(wanted), 24)
        for d in DIRECTIONS:
            for i, pose in enumerate(('準備', '主斬', '收招'), 1):
                with self.subTest(direction=d, pose=pose):
                    r = read(self.R4 / f'rigs/{d}-{i}.json')
                    self.assertEqual((r['source'], r['source_sha256']), (wanted[d, pose]['path'], wanted[d, pose]['sha256']))
                    self.assertEqual(sha(ROOT / r['source']), r['source_sha256'])

    def test_one_picture_at_a_time_changed_near_the_fastest_moment(self):
        for d in DIRECTIONS:
            seq = read(self.R4 / f'frames/{d}/sequence.json')
            shown = [e['picture'] for e in seq['smooth']]
            with self.subTest(direction=d):
                self.assertEqual([a for a, b in zip(shown, [None] + shown) if a != b], [3, 1, 2, 3])
                self.assertLessEqual(max(abs(a - b) for a, b in zip(seq['change_ms'], seq['blade_speed_peak_ms'])), 33)
                self.assertEqual([(e['id'], e['duration_ms'], e['at_ms']) for e in seq['exposures']], [tuple(x) for x in EXPO])
                self.assertEqual(seq['exposures'][0]['sha256'], seq['exposures'][-1]['sha256'])
                for e in seq['exposures']:
                    self.assertEqual(sha(self.R4 / f'frames/{d}' / e['file']), e['sha256'])

    def test_lengths_stay_inside_one_picture(self):
        for d in DIRECTIONS:
            seq = read(self.R4 / f'frames/{d}/sequence.json')
            for i in (1, 2, 3):
                joints = [x['joints'] for x in seq['exposures'] + seq['smooth'] if x['picture'] == i]
                for a, b in (('S', 'E'), ('E', 'W'), ('G', 'TIP')):
                    n = [np.hypot(*np.subtract(j[a], j[b])) for j in joints]
                    with self.subTest(direction=d, picture=i, part=a + b):
                        self.assertLess(max(n) - min(n), 0.05)

    def test_a_jump_is_named_by_the_limit_of_the_contract(self):
        m = read(self.R4 / 'measurements.json')
        named = []
        for d, v in m['directions'].items():
            for n, c in v['changes'].items():
                if c['head_move'] > 2 or abs(c['head_size_percent']) > 4:
                    named.append(f'{d} {n}')
        self.assertEqual(sorted(named), sorted(m['jumping']))
        first = read(self.R4 / 'attempts/A07-first-measure/measurements.json')
        self.assertEqual((len(first['jumping']), len(m['jumping'])), (16, 1))


class PlateTests(unittest.TestCase):
    R4, R5 = (LAB / 'research/experiments' / r for r in ('R004', 'R005'))

    def test_the_inputs_are_the_ones_of_the_contract(self):
        for a in read(self.R5 / 'contract.json')['input_artifacts']:
            with self.subTest(path=a['path']):
                self.assertEqual(sha(ROOT / a['path']), a['sha256'])

    def test_only_the_plate_changes(self):
        for d in DIRECTIONS:
            old, new = (read(r / f'frames/{d}/sequence.json') for r in (self.R4, self.R5))
            with self.subTest(direction=d):
                for part in ('exposures', 'smooth'):
                    self.assertEqual([e['joints'] for e in old[part]], [e['joints'] for e in new[part]])
                self.assertEqual(new['exposures'][0]['sha256'], new['exposures'][-1]['sha256'])
                same = [a['sha256'] == b['sha256'] for a, b in zip(old['exposures'], new['exposures'])]
                self.assertTrue(all(same) if d in ('NW', 'W', 'SW') else not all(same))
                for e in new['exposures']:
                    self.assertEqual(sha(self.R5 / f'frames/{d}' / e['file']), e['sha256'])

    def test_the_rule_brings_the_plate_back_after_a_full_circle(self):
        import sys
        sys.path.insert(0, str(LAB / 'tools'))
        import plate
        for d, v in read(self.R5 / 'drawn.json').items():
            if 'arm' in v['F01']:
                c = plate.Curve(v, at='arm')
                with self.subTest(direction=d):
                    np.testing.assert_allclose(c(0), [0, 0, 0, 1, 1], atol=1e-6)
                    np.testing.assert_allclose(c(360), c(0), atol=1e-6)
                    self.assertLess(max(np.abs(c(a + .5) - c(a - .5))[2] for a in range(0, 360, 1)), 9)

    def test_a_drawn_plate_is_not_examined_with_itself(self):
        t = read(self.R5 / 'exam.json')
        self.assertEqual({v['of'] for v in t['totals'].values()}, {21})
        self.assertEqual((t['totals']['P0 硬片繞手臂 35%']['fits_from_arm_root'], t['totals']['P4b 照畫好的走，蓋在手臂根部']['fits_from_arm_root']), (6, 15))


class InBetweenTests(unittest.TestCase):
    R6 = LAB / 'research/experiments/R006'
    SHOWN = {'F01': [0, 1], 'F02': [4], 'F03': [7, 8], 'F04': [10], 'F05': [12], 'F06': [15], 'F07': [18], 'F08': [21, 22]}

    def test_the_inputs_are_the_ones_of_the_contract(self):
        c = read(self.R6 / 'contract.json')
        self.assertEqual(c['ticks']['drawn_frame_shown_untouched_at'], self.SHOWN)
        for a in c['input_artifacts']:
            with self.subTest(path=a['path']):
                self.assertEqual(sha(ROOT / a['path']), a['sha256'])

    def test_drawn_pictures_come_at_their_own_time(self):
        end = np.cumsum([e[1] for e in EXPO])
        for f, ticks in self.SHOWN.items():
            i = int(f[1:]) - 1
            for k in ticks:
                with self.subTest(frame=f, tick=k):      # within one tick of the time the Pose Lab gives it
                    t = k * 1000 / 30
                    self.assertTrue(end[i] - EXPO[i][1] - 34 <= t <= end[i] + 34)

    def test_every_picture_says_where_it_comes_from(self):
        plan = read(self.R6 / 'plan.json')
        for d in DIRECTIONS:
            ticks = read(self.R6 / f'made/{d}/ticks.json')['ticks']
            self.assertEqual([t['tick'] for t in ticks], list(range(23)))
            self.assertEqual({f: [t['tick'] for t in ticks if t.get('drawn') == f] for f in self.SHOWN}, self.SHOWN)
            held = {g for g, v in plan.get(d, {}).items() if v.get('hold')}
            for t in ticks:
                with self.subTest(direction=d, tick=t['tick']):
                    if 'made_from' in t:
                        self.assertEqual(sha(self.R6 / f"made/{d}/{t['tick']:02d}.png"), t['sha256'])
                        self.assertLessEqual(t['share'], .5)
                        self.assertNotIn('-'.join(sorted((t['made_from'], t['towards']))), held)
                    else:
                        self.assertFalse((self.R6 / f"made/{d}/{t['tick']:02d}.png").exists())

    def test_the_numbers_of_the_result(self):
        c = read(self.R6 / 'measurements.json')['count']
        self.assertEqual((c['gaps'], c['held'], c['filled'], c['pictures_made']), (56, 2, 54, 93))


class OrderTests(unittest.TestCase):
    R5, R7 = (LAB / 'research/experiments' / r for r in ('R005', 'R007'))

    def test_the_inputs_are_the_ones_of_the_contract(self):
        for a in read(self.R7 / 'contract.json')['input_artifacts']:
            with self.subTest(path=a['path']):
                self.assertEqual(sha(ROOT / a['path']), a['sha256'])

    def test_the_motion_is_that_of_the_run_before(self):
        for d in ('SE', 'E'):
            old, new = (read(r / f'frames/{d}/sequence.json') for r in (self.R5, self.R7))
            with self.subTest(direction=d):
                for part in ('exposures', 'smooth'):
                    self.assertEqual([e['joints'] for e in old[part]], [e['joints'] for e in new[part]])
                for e in new['exposures']:
                    self.assertEqual(sha(self.R7 / f'frames/{d}' / e['file']), e['sha256'])

    def test_no_plate_lies_on_the_forearm_and_the_other_number_is_not_hidden(self):
        m, v = (read(self.R7 / n) for n in ('measurements.json', 'verdicts.json'))
        for d, q in v['directions'].items():
            if q['rule']:
                with self.subTest(direction=d):
                    self.assertEqual(m['rules'][d][q['rule']]['plate_over_forearm']['ticks'], [])
        self.assertEqual([len(m['rules'][d]['O0']['plate_over_forearm']['ticks']) for d in ('SE', 'E')], [2, 2])
        self.assertGreaterEqual(m['rules']['E']['O4']['off_from_the_drawing'], m['rules']['E']['O0']['off_from_the_drawing'])


class DiaryTests(unittest.TestCase):
    def test_pages_and_record_are_up_to_date_and_files_unchanged(self):
        logs, data, stories = devlog.outputs()
        self.assertEqual([n for n, b in data.items() if (logs / n).read_bytes() != b], [])
        self.assertEqual([s['post_id'] for s in stories], [f'M{i:03d}' for i in range(1, len(stories) + 1)])

    def test_nothing_counts_as_published_without_the_word_of_the_owner(self):
        blank = {'events': []}
        self.assertEqual(devlog.states(blank, [1])[1]['on'], set())
        for bad in ('AI_REPORTED', 'PLATFORM_LOOKUP'):
            with self.assertRaises(ValueError):
                devlog.states({'events': [{'id': 'x', 'evidence_type': bad, 'reported_status': 'published', 'platforms': ['facebook'], 'story_numbers': [1]}]}, [1])

    def test_a_film_that_was_not_fetched_still_names_its_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            real, pointer = (Path(tmp) / 'a.mp4', Path(tmp) / 'b.mp4')
            real.write_bytes(b'film')
            pointer.write_bytes(b'version https://git-lfs.github.com/spec/v1\noid sha256:' + sha(real).encode() + b'\nsize 4\n')
            self.assertEqual(devlog.digest(pointer), devlog.digest(real))

    def test_a_missing_film_is_allowed_only_while_its_upload_is_pending(self):
        for story in devlog.collect()[2]:
            for f in story['files']:
                with self.subTest(file=f['file']):
                    self.assertTrue((LAB / 'devlogs' / story['folder'] / f['file']).exists() or f.get('pending_upload'))
                    self.assertRegex(f['sha256'], '^[0-9a-f]{64}$')

    def test_films_go_through_lfs_and_stay_720p(self):
        rules = (LAB / '.gitattributes').read_text(encoding='utf-8')
        self.assertIn('*.mp4 filter=lfs diff=lfs merge=lfs -text', rules)
        for story in devlog.collect()[2]:
            for f in story['files']:
                if f['file'].endswith('.mp4'):
                    self.assertEqual(min(f['width'], f['height']), 720)

    def test_pictures_have_the_size_of_the_other_series(self):
        for story in devlog.collect()[2]:
            for n in {f['file'] for f in story['files']} & set(devlog.PICTURES):
                with Image.open(LAB / 'devlogs' / story['folder'] / n) as im:
                    self.assertEqual(im.size, (1080, 1350))


if __name__ == '__main__':
    unittest.main()
