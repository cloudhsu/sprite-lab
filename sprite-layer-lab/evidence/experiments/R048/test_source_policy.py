import unittest
from source_policy import omit_named_cap, CAP_ID

def recipe(*names):
    return {'canvas':[1254,1254], 'layers':[{'id':n,'source':n+'.png','paste_xy':[0,0]} for n in names]}

class NamedSourcePolicyTests(unittest.TestCase):
    def test_w_and_sw_arm_is_not_a_cap(self):
        for direction in ('W','SW'):
            with self.subTest(direction=direction):
                original=recipe('RIGHT-back','BODY','RIGHT-front')
                result,removed=omit_named_cap(original)
                self.assertIsNone(removed)
                self.assertEqual(result,original)
                self.assertEqual(result['layers'][-1]['id'],'RIGHT-front')

    def test_nw_whole_arm_survives(self):
        original=recipe('ORIGINAL-outside-repair','RIGHT-ARM','BODY-old-pauldron-cleared','SHOULDER-SOCKET-below-sleeve',CAP_ID)
        result,removed=omit_named_cap(original)
        self.assertEqual(removed['id'],CAP_ID)
        self.assertIn('RIGHT-ARM',[v['id'] for v in result['layers']])
        self.assertEqual(result['layers'],original['layers'][:-1])

    def test_find_by_identity_preserves_survivor_order(self):
        original=recipe('BODY',CAP_ID,'RIGHT-front','HAIR')
        result,_=omit_named_cap(original)
        self.assertEqual([v['id'] for v in result['layers']],['BODY','RIGHT-front','HAIR'])

    def test_ambiguous_ids_rejected(self):
        with self.assertRaises(ValueError):omit_named_cap(recipe('BODY',CAP_ID,CAP_ID))

    def test_result_cannot_mutate_input(self):
        original=recipe('BODY',CAP_ID,'RIGHT-front')
        result,removed=omit_named_cap(original)
        result['layers'][0]['paste_xy'][0]=90
        removed['source']='edited.png'
        self.assertEqual(original,recipe('BODY',CAP_ID,'RIGHT-front'))

if __name__=='__main__':unittest.main()
