import codecs
import unittest
from tools.devlog_format import normalize_text


class DevlogFormatTests(unittest.TestCase):
    theme = '2D 精靈圖研究｜分圖層生成實驗'

    def sample(self, newline):
        return ('標題\n\n目前還是試作動畫。\n\n#獨立遊戲 #AIAgent\n\n'
                '══════════════════════\nThreads：主文與依序回覆\n══════════════════════\n\n'
                '1/3 標題\n\n主文。\n\n2/3 回覆。\n\n3/3 保留限制。\n').replace('\n', newline)

    def test_preserves_body_tags_bom_and_line_endings(self):
        for newline in ['\n', '\r\n']:
            with self.subTest(newline=repr(newline)):
                before = codecs.BOM_UTF8 + self.sample(newline).encode()
                after = normalize_text(before, self.theme)
                heading = ('【' + self.theme + '】' + newline + newline).encode()
                self.assertTrue(after.startswith(codecs.BOM_UTF8 + heading))
                self.assertEqual(before, after.replace(heading, b''))

    def test_repeated_normalization_is_idempotent(self):
        before = self.sample('\n').encode()
        after = normalize_text(before, self.theme)
        self.assertEqual(after, normalize_text(after, self.theme))
        self.assertEqual(after.decode().count('【' + self.theme + '】'), 2)

    def test_missing_threads_marker_is_rejected(self):
        with self.assertRaises(ValueError):
            normalize_text('只有Facebook文稿'.encode(), self.theme)

    def test_duplicate_main_post_marker_is_rejected(self):
        with self.assertRaises(ValueError):
            normalize_text(('1/3 第一份\n1/3 另一份').encode(), self.theme)


if __name__ == '__main__':
    unittest.main()
