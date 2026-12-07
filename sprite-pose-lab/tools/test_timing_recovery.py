import unittest
from measure_generation_timing_v2 import recovered_preimage_jobs

class TimingRecoveryTests(unittest.TestCase):
    def test_raw_recovery_is_linked_without_counting_old_claim_as_image(self):
        jobs={'old':{'inputs':{},'meta':None},'new':{'inputs':{'source_preimage_job':'old'},'meta':{'raw_sha256':'fixture'}}}
        self.assertEqual(recovered_preimage_jobs(jobs),{'old':['new']})
        self.assertIsNone(jobs['old']['meta'])
    def test_claim_or_borrowed_source_does_not_claim_completed_recovery(self):
        jobs={'pending':{'inputs':{'source_preimage_job':'old'},'meta':None},'borrowed':{'inputs':{'source_part':'old'},'meta':{'raw_sha256':'fixture'}}}
        self.assertEqual(recovered_preimage_jobs(jobs),{})

if __name__=='__main__':unittest.main()
