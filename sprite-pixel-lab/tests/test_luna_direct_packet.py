from pathlib import Path
import sys,json,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import luna_reference_trial as trial

class DirectPacketTests(unittest.TestCase):
    def fixture(self,packet):return 'const packet = '+json.dumps(packet)+';\nconst result = await tools.image_gen__imagegen(packet); text(result);'
    def test_literal_prompt_roundtrip(self):
        packet={'prompt':'pixel style\nRIGHT hand','transparent_background':True,'referenced_image_paths':['D:\\ref.png']}
        self.assertEqual(trial.direct_packet(self.fixture(packet)),packet)
    def test_two_calls_are_refused(self):
        with self.assertRaises(ValueError):trial.direct_packet(self.fixture({})+'await tools.image_gen__imagegen(packet);')
    def test_post_literal_prompt_mutation_refused(self):
        with self.assertRaises(ValueError):trial.direct_packet(self.fixture({})+'packet.prompt = "ordinary illustration";')
    def test_missing_literal_refused(self):
        with self.assertRaises(ValueError):trial.direct_packet('const packet = JSON.parse(text); await tools.image_gen__imagegen(packet);')
    def events(self):return [{'type':'turn_context','payload':{'turn_id':'turn-1'}},{'type':'response_item','payload':{'type':'custom_tool_call','input':'approved script','call_id':'call-1'}},{'type':'event_msg','payload':{'type':'item_completed','turn_id':'turn-1','item':{'type':'Extension','kind':'image_gen.generation','status':'completed','id':'image-1'}}}]
    def test_actual_turn_single_generation(self):
        turn,call,event=trial.generation_evidence(self.events(),'approved script')
        self.assertEqual((turn,call,event['id']),('turn-1','call-1','image-1'))
    def test_extra_unlabelled_generation_blocks(self):
        events=self.events();events.append({'type':'event_msg','payload':{'type':'item_completed','turn_id':'turn-1','item':{'type':'Extension','kind':'image_gen.generation','status':'completed','id':'no-job-id'}}})
        with self.assertRaisesRegex(ValueError,'Extra or missing'):trial.generation_evidence(events,'approved script')
    def test_cross_turn_generation_blocks(self):
        events=self.events();events[-1]['payload']['turn_id']='other-turn'
        with self.assertRaisesRegex(ValueError,'Extra or missing'):trial.generation_evidence(events,'approved script')

if __name__=='__main__':unittest.main()
