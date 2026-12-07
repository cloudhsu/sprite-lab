import unittest
from verify_evidence_migration import inventory_items

class FrozenInventoryTests(unittest.TestCase):
    def test_all_three_existing_shapes_preserve_all_rows(self):
        rows=[{'path':'a/raw.png','sha256':'a'*64},{'path':'b/check.json','sha256':'b'*64}]
        for data in [rows,{'files':rows},{'artifacts':rows}]:self.assertEqual(inventory_items(data),rows)
    def test_unknown_or_empty_inventory_cannot_silently_count_zero(self):
        for data in [{},[],{'files':[]},{'artifacts':[{}]}]:
            with self.subTest(data=data),self.assertRaises(ValueError):inventory_items(data)

if __name__=='__main__':unittest.main()
