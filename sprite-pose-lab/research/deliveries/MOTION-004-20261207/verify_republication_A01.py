"""Replay current reviewed publications in disposable copies, never in the live viewer."""
from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stdout
import io,json,shutil,sys,tempfile,unittest
ROOT=Path(__file__).resolve().parents[4];APP=ROOT/'sprite-pose-lab'
sys.path.insert(0,str(APP/'tools'))
import process_motion_job as pub
import assemble_chunked_strip as assembly

class ReviewedPublicationReplay(unittest.TestCase):
    def replay(self,round_id):
        with tempfile.TemporaryDirectory(prefix='sprite-publication-')as temp:
            fixture=Path(temp).resolve();base=fixture/'evidence/experiments'/round_id;original=APP/'evidence/experiments'/round_id
            for name in ['viewer/catalog.json','viewer/qa-findings.json','action-production.json']:
                dst=fixture/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(APP/name,dst)
            shutil.copytree(original/'exports/move/E',base/'exports/move/E')
            for name in ['inputs/motion-catalog.json','reviews/join-astra-approval-A01.json']:
                dst=base/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(original/name,dst)
            for job in(original/'attempts').iterdir():
                for name in ['inputs.json','gui-result.json']:
                    if(job/name).is_file():
                        dst=base/'attempts'/job.name/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(job/name,dst)
            # Rebase source locators in the disposable report only; hashes/art bytes stay unchanged.
            report=pub.read(base/'exports/move/E/receipt.json')
            for source in report['sources']:source['path']=str(fixture/Path(source['path']).relative_to(APP))
            (base/'exports/move/E/receipt.json').write_text(json.dumps(report),encoding='utf-8')
            vid=f'ATLAS-MOVE-P{round_id[1:]}';qa_path=fixture/'viewer/qa-findings.json'
            before=pub.read(qa_path)['versions'][vid]['directions']['E']
            self.assertEqual(before['review_sha256'],pub.sha(base/'reviews/join-astra-approval-A01.json'))
            clip=next(x for x in pub.read(fixture/'viewer/catalog.json')['sequences']if x['id']==vid)['directions']['E']
            old_guides=[(x['guide'],x.get('native_guide'))for x in clip['frames']];old_plan=(fixture/'action-production.json').read_bytes()
            with patch.object(pub,'APP',fixture),patch.object(assembly.p,'APP',fixture),redirect_stdout(io.StringIO()):assembly.publish_reviewed(base,'E')
            self.assertEqual(pub.read(qa_path)['versions'][vid]['directions']['E'],before)
            self.assertEqual((fixture/'action-production.json').read_bytes(),old_plan)
            current=next(x for x in pub.read(fixture/'viewer/catalog.json')['sequences']if x['id']==vid)['directions']['E']
            self.assertEqual([(x['guide'],x.get('native_guide'))for x in current['frames']],old_guides)
            if round_id=='R039':self.assertEqual(current['reference_correction'],clip['reference_correction'])
    def test_R037_current_review_survives_republication(self):self.replay('R037')
    def test_R039_current_review_and_A02_survive_republication(self):self.replay('R039')

if __name__=='__main__':unittest.main()
