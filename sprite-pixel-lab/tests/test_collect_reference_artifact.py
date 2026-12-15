import sys
from pathlib import Path
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from collect_reference_artifact import artifact_paths


class CollectorTests(unittest.TestCase):
    def test_directory_and_artifact_in_same_sentence(self):
        path=r'C:\Users\x\thread\exec-12345678-1234-1234-1234-123456789abc.png'
        hint='Generated images saved to C:\\Users\\x\\thread as '+path+' by default.'
        self.assertEqual(artifact_paths(hint),[path])

    def test_two_distinct_artifacts_stay_ambiguous(self):
        a=r'C:\x\exec-12345678-1234-1234-1234-123456789abc.png'
        b=r'C:\x\exec-12345678-1234-1234-1234-123456789abd.png'
        self.assertEqual(len(artifact_paths(a+'\n'+b)),2)


if __name__=='__main__':unittest.main()
