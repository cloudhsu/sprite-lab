import importlib.util
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('workflow_diagram',ROOT/'sprite-layer-lab/tools/build_workflow_report.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def svg(source):
    value=m.flow_svg(source);return ET.fromstring(re.search(r'<svg.*</svg>',value,re.S).group())

class WorkflowDiagramRegression(unittest.TestCase):
    def test_inline_declarations_keep_both_nodes_and_edge(self):
        root=svg('flowchart TD\nA["來源"] --> B["成品"]')
        self.assertEqual([x.get('data-node-id') for x in root.findall('rect')],['A','B'])
        self.assertEqual([(p.get('data-edge-from'),p.get('data-edge-to')) for p in root.findall("path[@class='flow-edge']")],[('A','B')])

    def test_chained_compact_edges_and_reused_node(self):
        root=svg('flowchart TD\nA["來源"]-->B["檢查"]-->C["輸出"]\nC -.-> A')
        self.assertEqual(len(root.findall('rect')),3)
        self.assertEqual([(p.get('data-edge-from'),p.get('data-edge-to')) for p in root.findall("path[@class='flow-edge']")],[('A','B'),('B','C'),('C','A')])

    def test_label_arrows_are_text_and_xml_is_escaped(self):
        root=svg('flowchart TD\nA["<原圖> & x-->y"] --> B["保存"]')
        self.assertEqual(len(root.findall('rect')),2);self.assertEqual(len(root.findall("path[@class='flow-edge']")),1)
        self.assertEqual(''.join(root.findall('text')[0].itertext()),'<原圖> & x-->y')

    def test_separate_declarations_and_long_chinese_labels_wrap(self):
        label='逐相位核對八格原始肩甲來源以及衣袖遮擋再輸出完整候選'
        root=svg('flowchart TD\nA["'+label+'"]\nB["保存"]\nA --> B')
        text=root.findall('text')[0];self.assertGreater(len(text.findall('tspan')),1)
        self.assertEqual(''.join(text.itertext()),label)
        self.assertGreaterEqual(float(root.findall('rect')[0].get('height')),len(text.findall('tspan'))*23+26)

    def test_actual_frozen_r047_has_nine_nodes_and_eight_arrows(self):
        raw=(ROOT/'sprite-layer-lab/evidence/experiments/R047/WORKFLOW.md').read_text('utf8')
        source=re.search(r'```mermaid\n(.*?)```',raw,re.S).group(1);root=svg(source)
        self.assertEqual([x.get('data-node-id') for x in root.findall('rect')],list('ABCDEFGHI'))
        self.assertEqual([(p.get('data-edge-from'),p.get('data-edge-to')) for p in root.findall("path[@class='flow-edge']")],list(zip('ABCDEFGH','BCDEFGHI')))

    def test_whole_line_comments_are_ignored_but_label_percent_is_preserved(self):
        source='flowchart TD\n  %% archived X-->Y\n%% C["舊節點"]\nA["保留 %% 與 x-->y"] --> B'
        root=svg(source)
        self.assertEqual([e.get('data-node-id') for e in root.findall('rect')],['A','B'])
        self.assertEqual([(p.get('data-edge-from'),p.get('data-edge-to')) for p in root.findall("path[@class='flow-edge']")],[('A','B')])
        self.assertEqual(''.join(root.findall('text')[0].itertext()),'保留 %% 與 x-->y')

    def test_short_latin_word_moves_intact_at_chinese_line_boundary(self):
        label='85檔與8相位契約／Astra預審';root=svg('flowchart TD\nA["'+label+'"]')
        spans=[e.text for e in root.find('text').findall('tspan')]
        self.assertTrue(any('Astra' in text for text in spans));self.assertEqual(''.join(spans),label)

if __name__=='__main__':unittest.main()
