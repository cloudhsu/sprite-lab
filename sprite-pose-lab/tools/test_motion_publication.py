"""Publication contracts: diagnostic selection, source counts and borrowed custody."""
from pathlib import Path
from unittest.mock import patch
import json,tempfile,unittest
from PIL import Image
import process_motion_job as pub
import assemble_chunked_strip as assembly

class MotionPublicationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.app=Path(self.tmp.name);self.base=self.app/'evidence/experiments/R999'
        self.job=self.base/'attempts/UNIT';self.out=self.base/'exports/move/E'
        self.job.mkdir(parents=True);(self.out/'native-cells').mkdir(parents=True);(self.out/'frames').mkdir()
        self.addCleanup(patch.stopall);patch.object(pub,'APP',self.app).start()
        patch.object(pub,'reference_fields',return_value={}).start()
        self.write(self.app/'viewer/catalog.json',{'sequences':[]})
        self.write(self.app/'viewer/qa-findings.json',{'versions':{}})
        self.write(self.app/'action-production.json',{'clips':[{'action':'move','direction':'E','selected_version':None}], 'counts':{}})
        self.write(self.base/'inputs/motion-catalog.json',{'actions':{'move':{'phases':['contact']}}})
        self.inputs={'action':'move','direction':'E','source_cells':1,'selected_sources':[0],'timing_ms':[85],'loop':True}
        self.write(self.job/'inputs.json',self.inputs);self.write(self.job/'gui-result.json',{'raw_sha256':'unit'})
        for folder in ['frames','native-cells']:Image.new('RGBA',(8,8),(30,60,90,255)).save(self.out/f'{folder}/F01.png')
    def write(self,path,value):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value),encoding='utf-8')
    def publish(self,artifacts=None):pub.publish(self.base,self.job,self.out,self.inputs,{'raw_sha256':'unit'},{'checker_invocations':4,'flagged_invocations':1},artifacts)
    def test_rejected_pair_keeps_selected_plan_and_discloses_both_sources(self):
        before=(self.app/'action-production.json').read_bytes()
        artifacts={'select_for_production':False,'source_image_calls':2,'atlas_kind':'DERIVED_CONCATENATION',
                   'source_atlases':[{'label':'PART1','path':'../a.png'},{'label':'PART2','path':'../b.png'}],
                   'frames':{'F01':{'native_guide':'../retained-guide.png'}},'atlas_note':'Two originals; derived preview.'}
        self.publish(artifacts)
        self.assertEqual((self.app/'action-production.json').read_bytes(),before)
        seq=pub.read(self.app/'viewer/catalog.json')['sequences'][0]['directions']['E']
        self.assertEqual(len(seq['source_atlases']),2);self.assertEqual(seq['atlas_kind'],'DERIVED_CONCATENATION')
        self.assertEqual(seq['frames'][0]['native_guide'],'../retained-guide.png')
        qa=pub.read(self.app/'viewer/qa-findings.json')['versions']['ATLAS-MOVE-P999']['directions']['E']
        self.assertIn('2次',qa['common'][0]);self.assertEqual(qa['owner_review'],'NOT_REVIEWED')
        # One current job plus a borrowed source is still one new model return.
        self.assertEqual(pub.read(self.base/'statistics.json')['image_calls'],1)
    def test_existing_single_source_default_still_selects_and_counts_one(self):
        self.publish()
        plan=pub.read(self.app/'action-production.json')
        self.assertEqual(plan['clips'][0]['selected_version'],'ATLAS-MOVE-P999')
        self.assertEqual(plan['counts']['existing_playable_diagnostic_clips'],1)
        qa=pub.read(self.app/'viewer/qa-findings.json')['versions']['ATLAS-MOVE-P999']['directions']['E']
        self.assertIn('1次',qa['common'][0])
    def test_borrowed_receipt_outside_declared_experiment_is_rejected(self):
        patch.object(assembly.p,'APP',self.app).start()
        source=self.app/'evidence/experiments/R998';source.mkdir(parents=True)
        foreign=self.app/'unrelated-receipt.json';foreign.write_bytes(b'{}')
        folder=self.base/'parts/E/PART1';folder.mkdir(parents=True);(folder/'receipt.json').write_bytes(b'{}')
        self.write(folder/'source-origin.json',{'source_base':str(source),'source_receipt':str(foreign),'source_receipt_sha256':pub.sha(foreign)})
        with self.assertRaisesRegex(ValueError,'Borrowed source'):assembly.source_base_for(folder,self.base)
    def test_borrowed_receipt_inside_experiment_requires_unchanged_copy(self):
        patch.object(assembly.p,'APP',self.app).start()
        source=self.app/'evidence/experiments/R998';source.mkdir(parents=True)
        receipt=source/'receipt.json';receipt.write_bytes(b'{}')
        folder=self.base/'parts/E/PART1';folder.mkdir(parents=True);(folder/'receipt.json').write_bytes(b'{}')
        self.write(folder/'source-origin.json',{'source_base':str(source),'source_receipt':str(receipt),'source_receipt_sha256':pub.sha(receipt)})
        self.assertEqual(assembly.source_base_for(folder,self.base),source.resolve())
        (folder/'receipt.json').write_bytes(b'{"changed":true}')
        with self.assertRaisesRegex(ValueError,'Borrowed source'):assembly.source_base_for(folder,self.base)
    def test_different_source_halves_keep_their_actual_rendered_context(self):
        refs=[]
        for name,color in [('first',(200,20,30,255)),('second',(20,200,30,255))]:
            path=self.app/(name+'.png');Image.new('RGBA',(1672,558),color).save(path)
            refs.append({'references':[{}, {'path':str(path),'sha256':pub.sha(path)}], 'padding':{'top':70,'bottom':70},'grid':[4,1]})
        first,second=[assembly.rendered_targets(x)for x in refs]
        self.assertEqual(len(first),4);self.assertEqual(len(second),4)
        self.assertEqual(first[0].getpixel((200,200)),(200,20,30,255))
        self.assertEqual(second[0].getpixel((200,200)),(20,200,30,255))
        self.assertNotEqual(first[0].tobytes(),second[0].tobytes())
    def test_rendered_context_hash_drift_blocks_extraction(self):
        path=self.app/'ref.png';Image.new('RGBA',(1672,558)).save(path)
        inputs={'references':[{}, {'path':str(path),'sha256':pub.sha(path)}], 'padding':{'top':70,'bottom':70},'grid':[4,1]}
        Image.new('RGBA',(1672,558),(20,30,40,255)).save(path)
        with self.assertRaisesRegex(ValueError,'reference changed'):assembly.rendered_targets(inputs)
    def test_republish_same_art_and_review_retains_findings_and_reference_amendment(self):
        artifacts={'select_for_production':False,'review_sha256':'review-A01'};self.publish(artifacts)
        path=self.app/'viewer/qa-findings.json';qa=pub.read(path);row=qa['versions']['ATLAS-MOVE-P999']['directions']['E']
        row.update(status='KNOWN_JOIN_DEFECT',frames={'F01':[{'message':'Retained diagnosis'}]});self.write(path,qa)
        cat=pub.read(self.app/'viewer/catalog.json');clip=cat['sequences'][0]['directions']['E'];clip['reference_correction']='../A02/receipt.json'
        clip['frames'][0].update(guide='../A02/guide.png',native_guide='../A02/native.png');self.write(self.app/'viewer/catalog.json',cat)
        self.publish(artifacts)
        self.assertEqual(pub.read(path)['versions']['ATLAS-MOVE-P999']['directions']['E'],row)
        clip=pub.read(self.app/'viewer/catalog.json')['sequences'][0]['directions']['E']
        self.assertEqual(clip['frames'][0]['guide'],'../A02/guide.png');self.assertEqual(clip['reference_correction'],'../A02/receipt.json')
    def test_new_art_or_review_revision_does_not_inherit_old_verdict(self):
        artifacts={'select_for_production':False,'review_sha256':'review-A01'};self.publish(artifacts)
        path=self.app/'viewer/qa-findings.json';qa=pub.read(path);qa['versions']['ATLAS-MOVE-P999']['directions']['E'].update(status='REVIEWED',frames={'F01':[{'message':'Old'}]});self.write(path,qa)
        self.publish({**artifacts,'review_sha256':'review-A02'})
        self.assertEqual(pub.read(path)['versions']['ATLAS-MOVE-P999']['directions']['E']['status'],'AI_REVIEW_PENDING')
        Image.new('RGBA',(8,8),(90,60,30,255)).save(self.out/'frames/F01.png');self.publish(artifacts)
        self.assertEqual(pub.read(path)['versions']['ATLAS-MOVE-P999']['directions']['E']['frames'],{})

if __name__=='__main__':unittest.main()
