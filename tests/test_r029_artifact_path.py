"""A matching random filename cannot replace the actual source-path evidence."""
from pathlib import Path
import importlib.util
import json
import unittest

p=Path(__file__).resolve().parents[1]/"sprite-layer-lab/evidence/experiments/R029/verify_exact_artifact.py"
spec=importlib.util.spec_from_file_location("r029_exact_path_tests",p);verifier=importlib.util.module_from_spec(spec);spec.loader.exec_module(verifier)


class ExactArtifactPathTests(unittest.TestCase):
    def test_real_hint_shape_directory_then_escaped_full_file(self):
        hint=r"Generated images are saved to C:\\images\\same-session as C:\\images\\same-session\\exec-unique.png by default."
        output=[{"type":"input_text","text":json.dumps({"output_hint":hint})},{"type":"input_image","data":"ignored synthetic fixture"}]
        self.assertEqual(verifier.exact_path(verifier.hint_from_output(output),r"C:\images\same-session\exec-unique.png"),Path(r"C:\images\same-session\exec-unique.png").resolve())

    def test_same_basename_in_wrong_directory_is_rejected(self):
        with self.assertRaisesRegex(ValueError,"Full source path differs"):
            verifier.exact_path(r"Saved C:\actual\exec-same.png",r"C:\different\exec-same.png")

    def test_two_candidate_full_paths_are_not_silently_selected(self):
        with self.assertRaisesRegex(ValueError,"Ambiguous"):
            verifier.exact_path(r"Saved C:\one\same.png and C:\two\same.png",r"C:\one\same.png")

    def test_image_payload_or_two_structured_hints_cannot_satisfy(self):
        with self.assertRaisesRegex(ValueError,"Ambiguous or absent"):
            verifier.hint_from_output([{"type":"input_image","text":json.dumps({"output_hint":r"C:\one\a.png"})}])
        row={"type":"input_text","text":json.dumps({"output_hint":r"C:\one\a.png"})}
        with self.assertRaisesRegex(ValueError,"Ambiguous or absent"):verifier.hint_from_output([row,row])


if __name__=="__main__":unittest.main()
