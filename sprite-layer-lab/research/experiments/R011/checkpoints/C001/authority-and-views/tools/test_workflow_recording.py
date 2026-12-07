"""Behavioural checks for immutable capture, retries and honest clip coverage."""
from pathlib import Path
import copy,json,tempfile,unittest
from unittest.mock import patch
from PIL import Image
from record_workflow_step import record_event,read_stage_events
from build_stage_board import aggregate_stage,accepted_dispositions
REAL=Path(__file__).resolve().parents[1]

class WorkflowRecordingTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.p=Path(self.temp.name)
  (self.p/'workflow-stages.json').write_bytes((REAL/'workflow-stages.json').read_bytes())
  (self.p/'action-catalog.json').write_text(json.dumps({'directions':['NW'],'actions':[{'id':'idle','frame_count':3}]}),encoding='utf-8')
  (self.p/'source.txt').write_text('original input',encoding='utf-8');(self.p/'output.txt').write_text('real output',encoding='utf-8')
  self.event={'event_id':'R012-COMPOSE-001','round_id':'R012','actor':'root','action':'idle','direction':'NW','frame':'F01','stage':'compose','execution':'DONE','verdict':'PASS','operation':'Composite real retained layers','reason':'Check fixed coordinates','inputs':['source.txt'],'outputs':['output.txt'],'checks':[{'name':'replay','verdict':'PASS'}]}
 def tearDown(self):self.temp.cleanup()
 def test_retry_does_not_append_or_count_again(self):
  first=record_event(self.p,self.event);journal=self.p/'evidence/experiments/R012/workflow-events.jsonl';old=journal.read_bytes()
  again=record_event(self.p,self.event)
  self.assertEqual(again['status'],'ALREADY_RECORDED');self.assertEqual(journal.read_bytes(),old)
  different=copy.deepcopy(self.event);different['reason']='Different decision'
  with self.assertRaisesRegex(ValueError,'Conflicting duplicate'):record_event(self.p,different)
  self.assertEqual(len(read_stage_events(journal)),1)
 def test_snapshot_survives_source_change(self):
  row=record_event(self.p,self.event)['event'];snap=self.p/row['inputs'][0]['snapshot']
  (self.p/'source.txt').write_text('changed',encoding='utf-8')
  self.assertEqual(snap.read_text(encoding='utf-8'),'original input')
 def test_missing_or_escaping_evidence_rejected_before_journal(self):
  for value in ['missing.txt','../outside.txt']:
   ev=copy.deepcopy(self.event);ev['outputs']=[value]
   with self.assertRaises(ValueError):record_event(self.p,ev)
  self.assertFalse((self.p/'evidence/experiments/R012/workflow-events.jsonl').exists())
 def test_frozen_round_cannot_be_changed(self):
  base=self.p/'evidence/experiments/R012/checkpoints/C001';base.mkdir(parents=True);(base/'inventory.json').write_text('{}')
  with self.assertRaisesRegex(ValueError,'Frozen round'):record_event(self.p,self.event)
 def test_single_frame_does_not_complete_clip_or_accept_art(self):
  row=record_event(self.p,self.event)['event'];agg=aggregate_stage([row],['F01','F02','F03'],'compose')
  self.assertEqual(agg['execution'],'IN_PROGRESS');self.assertEqual(agg['coverage'],1);self.assertEqual(agg['owner_review']['status'],'NOT_REVIEWED')
 def test_clip_completion_requires_all_frames(self):
  ev=copy.deepcopy(self.event);ev['frame']='CLIP';ev['frame_coverage']=['F01']
  with self.assertRaisesRegex(ValueError,'full frame coverage'):record_event(self.p,ev)
 def test_failure_and_owner_review_remain_independent(self):
  ev=copy.deepcopy(self.event);ev['verdict']='FAIL'
  row=record_event(self.p,ev)['event'];self.assertEqual(row['execution'],'DONE');self.assertEqual(row['verdict'],'FAIL');self.assertEqual(row['owner_review']['status'],'NOT_REVIEWED')
  ev=copy.deepcopy(self.event);ev['owner_review']={'status':'ACCEPTED','source':None}
  with self.assertRaisesRegex(ValueError,'original source'):record_event(self.p,ev)
 def test_planned_step_can_have_no_binary_outputs(self):
  ev=copy.deepcopy(self.event);ev.update({'execution':'PLANNED','verdict':'NOT_RUN','inputs':[],'outputs':[]})
  self.assertEqual(record_event(self.p,ev)['status'],'RECORDED')
 def test_retry_ignores_unrelated_registry_metadata_change(self):
  record_event(self.p,self.event)
  path=self.p/'workflow-stages.json';registry=json.loads(path.read_text(encoding='utf-8'));registry['note']='unrelated';path.write_text(json.dumps(registry),encoding='utf-8')
  self.assertEqual(record_event(self.p,self.event)['status'],'ALREADY_RECORDED')
 def test_changed_bytes_during_snapshot_never_recorded(self):
  def changing_copy(source,target):Path(target).write_text('changed during copy',encoding='utf-8')
  with patch('record_workflow_step.shutil.copyfile',side_effect=changing_copy):
   with self.assertRaisesRegex(ValueError,'changed during capture'):record_event(self.p,self.event)
  self.assertFalse((self.p/'evidence/experiments/R012/workflow-events.jsonl').exists())
 def test_event_cannot_shrink_full_frame_contract(self):
  ev=copy.deepcopy(self.event);ev.update({'frame':'CLIP','frame_ids':['F01'],'frame_coverage':['F01']})
  with self.assertRaisesRegex(ValueError,'redefine frame contract'):record_event(self.p,ev)
 def test_not_started_frame_is_not_clip_progress(self):
  row={'frame':'F01','stage':'sequence_review','execution':'NOT_STARTED','verdict':'NOT_RUN'}
  agg=aggregate_stage([row],['F01','F02','F03'],'sequence_review')
  self.assertEqual((agg['execution'],agg['verdict'],agg['coverage']),('NOT_STARTED','NOT_RUN',0))
 def test_later_frame_failure_overrides_older_clip_pass(self):
  old={'frame':'CLIP','stage':'compose','execution':'DONE','verdict':'PASS','frame_coverage':['F01','F02','F03']}
  new={'frame':'F02','stage':'compose','execution':'DONE','verdict':'FAIL'}
  self.assertEqual(aggregate_stage([old,new],['F01','F02','F03'],'compose')['verdict'],'FAIL')
 def test_full_sequence_needs_manifest_and_playback_evidence(self):
  ev=copy.deepcopy(self.event);ev.update({'frame':'CLIP','stage':'sequence_review','frame_coverage':['F01','F02','F03']})
  with self.assertRaisesRegex(ValueError,'SEQUENCE_MANIFEST'):record_event(self.p,ev)
 def full_clip(self,owner_status='ACCEPTED'):
  frames=[]
  for i in range(1,4):
   path=self.p/f'F{i:02}.png';Image.new('RGBA',(4,4),(i*50,0,0,255)).save(path);frames.append({'id':path.stem,'image':path.name,'duration_ms':100})
  (self.p/'clip.json').write_text(json.dumps({'action':'idle','direction':'NW','frames':frames}),encoding='utf-8')
  return {**copy.deepcopy(self.event),'stage':'archive','frame':'CLIP','archive_scope':'DIRECTION_CLIP','frame_coverage':['F01','F02','F03'],
          'outputs':[{'path':'clip.json','kind':'SEQUENCE_MANIFEST'}],'checks':[{'name':'sequence_playback','verdict':'PASS','source':'output.txt'}],
          'owner_review':{'status':owner_status,'scope':'DIRECTION_CLIP','source':'source.txt'}}
 def test_verified_full_clip_preserves_manifest_images_and_owner_scope(self):
  row=record_event(self.p,self.full_clip())['event']
  self.assertTrue(row['clip_evidence_verified']);self.assertEqual(len(row['sequence_frames']),3);self.assertTrue(all((self.p/f['snapshot']).exists() for f in row['sequence_frames']))
 def test_latest_explicit_full_clip_rejection_removes_acceptance(self):
  row=record_event(self.p,self.full_clip())['event'];row['owner_review']['source']['integrity']='OK'
  second=copy.deepcopy(row);second['owner_review']['status']='REJECTED';second['recorded_at_utc']='2999-01-01T00:00:00+00:00'
  runs=[{'kind':'RECORDED','action':'idle','direction':'NW','frame_ids':['F01','F02','F03'],'records':[row]},
        {'kind':'RECORDED','action':'idle','direction':'NW','frame_ids':['F01','F02','F03'],'records':[second]}]
  self.assertEqual(accepted_dispositions(runs)[0],set())
 def test_trial_archive_does_not_accept_whole_direction(self):
  ev=copy.deepcopy(self.event);ev.update({'stage':'archive','frame':'CLIP','archive_scope':'TRIAL','owner_review':{'status':'ACCEPTED','scope':'DIRECTION_CLIP','source':'source.txt'}})
  with self.assertRaisesRegex(ValueError,'full clip evidence'):record_event(self.p,ev)
 def test_playback_check_needs_observation_source_and_applicability(self):
  for check in [{'name':'sequence_playback','verdict':'NOT_APPLICABLE','source':'output.txt'},{'name':'sequence_playback','verdict':'PASS'}]:
   ev=self.full_clip();ev['checks']=[check]
   with self.assertRaisesRegex(ValueError,'with retained source'):record_event(self.p,ev)
 def test_manifest_rejects_wrong_order_and_duplicate_ids(self):
  ev=self.full_clip();path=self.p/'clip.json';manifest=json.loads(path.read_text(encoding='utf-8'));manifest['frames'].reverse();path.write_text(json.dumps(manifest),encoding='utf-8')
  with self.assertRaisesRegex(ValueError,'ordered full frame'):record_event(self.p,ev)
  manifest['frames']=[manifest['frames'][0]]*3;path.write_text(json.dumps(manifest),encoding='utf-8')
  with self.assertRaisesRegex(ValueError,'ordered full frame'):record_event(self.p,ev)

if __name__=='__main__':unittest.main()
