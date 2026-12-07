from pathlib import Path
import json,tempfile,unittest
from evidence_paths import relocate,evidence_root,lab_relative,lab_contains,resolve_lab_reference

class EvidencePathTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name).resolve();self.app=self.root/'sprite-pose-lab';self.app.mkdir()
        (self.root/'lab-registry.json').write_text(json.dumps({'labs':[{'path':'sprite-pose-lab','research_root':'sprite-pose-lab/research'}]}),encoding='utf-8')
    def test_old_paths_translate_to_one_physical_root(self):
        p=relocate(self.app/'evidence/experiments/R001/有空 格/raw.png',self.root)
        self.assertEqual(p,self.app/'research/experiments/R001/有空 格/raw.png')
        self.assertEqual(evidence_root(self.app),self.app/'research')
    def test_fixture_without_registry_is_isolated(self):
        app=self.root/'standalone';self.assertEqual(evidence_root(app),app/'evidence')
        self.assertFalse(lab_contains(self.root/'evidence/pose/secret',app))
    def test_lab_boundary_excludes_sibling_and_root_review(self):
        self.assertTrue(lab_contains(self.app/'research/experiments/R001',self.app))
        self.assertFalse(lab_contains(self.root/'evidence/layer/experiments/R001',self.app))
        self.assertFalse(lab_contains(self.root/'evidence/distillations',self.app))
    def test_logical_relative_path_still_addresses_legacy_http_route(self):
        self.assertEqual(lab_relative(self.app/'research/experiments/R001/raw.png',self.app),Path('research/experiments/R001/raw.png'))
    def test_archived_link_back_to_method_uses_original_location(self):
        # Use this fixture as the resolver's explicit repository for its legacy path.
        source=self.app/'research/experiments/R001/WORKFLOW.md'
        self.assertEqual(resolve_lab_reference(self.app,'../../../METHOD.md',source),self.app/'METHOD.md')
    def test_registry_cannot_redirect_research_to_sibling_or_root_review(self):
        for invalid in ['evidence/manual-review','sprite-layer-lab/research','sprite-pose-lab/research/subdir']:
            (self.root/'lab-registry.json').write_text(json.dumps({'labs':[{'path':'sprite-pose-lab','research_root':invalid}]}),encoding='utf-8')
            with self.subTest(invalid=invalid),self.assertRaisesRegex(ValueError,'exactly'):evidence_root(self.app)

if __name__=='__main__':unittest.main()
