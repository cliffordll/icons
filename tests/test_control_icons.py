"""Check shared controls across independent, framed and compound icons."""

from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from fontTools.pens.recordingPen import RecordingPen
from fontTools.svgLib.path import parse_path

ROOT = Path(__file__).resolve().parents[1]
NS = '{http://www.w3.org/2000/svg}'


def root(stem):
    return ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot()


def points(node):
    pen = RecordingPen()
    parse_path(node.attrib['d'], pen)
    return [p for _, values in pen.value for p in values]


class ControlIconsTests(unittest.TestCase):
    def test_voice_wave_has_reference_rhythm_and_end_dots(self):
        plain = root('media-wave')
        p = points(plain.find('.//'+NS+'path'))
        self.assertEqual(len(p), 10)
        self.assertEqual([round(p[j+1][1]-p[j][1], 6) for j in range(0, 10, 2)], [3, 14, 6, 4, 6])
        self.assertEqual([p[j][0] for j in range(0, 10, 2)], [6, 9, 12, 15, 18])
        circles = plain.findall('.//'+NS+'circle')
        self.assertEqual([float(c.get('cx')) for c in circles], [3, 21])
        self.assertTrue(all(c.get('r') == '0.675' and c.get('stroke') == 'none' for c in circles))
        self.assertEqual(plain.find(NS+'g').get('stroke-width'), '1.35')
        compact = root('frame-circle-wave').find('.//'+NS+'path').get('d')
        self.assertEqual(compact, 'M7 10.5v3M9.5 9v6M12 7.5v9M14.5 9.5v5M17 10.5v3')

    def test_boundary_arrows_are_mirrored_and_keep_visible_gap(self):
        for prefix, expected_gap in [('view-arrow-', 1.65), ('frame-circle-arrow-', 1.35)]:
            up = root(prefix+'to-top')
            down = root(prefix+'to-bottom')
            a, b = up.findall('.//'+NS+'path'), down.findall('.//'+NS+'path')
            for first, second in zip(a, b):
                for (x, y), (xx, yy) in zip(points(first), points(second)):
                    self.assertAlmostEqual(x, xx)
                    self.assertAlmostEqual(y+yy, 24)
            bar_y = points(a[0])[0][1]
            tip_y = points(a[1])[1][1]
            self.assertAlmostEqual(tip_y-bar_y-1.35, expected_gap)
            self.assertEqual(up.find(NS+'g').get('stroke-width'), '1.35')

    def test_play_triangles_keep_the_same_aspect_ratio(self):
        for stem in ('media-play-start', 'media-task-start', 'frame-circle-start', 'media-monitor-play'):
            with self.subTest(stem=stem):
                node = root(stem).findall('.//'+NS+'path')[-1 if stem == 'media-monitor-play' else 0]
                ps = points(node)
                width = max(p[0] for p in ps)-min(p[0] for p in ps)
                height = max(p[1] for p in ps)-min(p[1] for p in ps)
                self.assertAlmostEqual(width/height, 8.904/8.916, places=7)
        ps = points(root('sys-debug-start').find('.//'+NS+'path'))
        self.assertAlmostEqual((ps[2][0]-ps[1][0])/(ps[2][1]-ps[1][1]),
                               2*8.904/8.916, places=7)

    def test_pause_uses_context_spacing_and_fixed_stroke(self):
        for stem, height, gap in [('media-play-pause', 16.8, 11.6), ('media-task-pause', 10.206, 7.047),
                                  ('frame-circle-pause', 9.45, 6.525)]:
            with self.subTest(stem=stem):
                svg = root(stem)
                ps = points(svg.find('.//'+NS+'path'))
                self.assertAlmostEqual(max(p[0] for p in ps)-min(p[0] for p in ps), gap)
                self.assertAlmostEqual(max(p[1] for p in ps)-min(p[1] for p in ps), height)
                self.assertEqual(svg.find(NS+'g').attrib['stroke-width'], '1.35')

    def test_compact_states_keep_context_positions_and_pause_compensation(self):
        for suffix in ('start', 'pause', 'stop'):
            tray = root('media-task-'+suffix)
            circle = root('frame-circle-'+suffix)
            if suffix == 'stop':
                nodes = [s.find('.//'+NS+'rect') for s in (tray, circle)]
                for node, cy in zip(nodes, (8.2, 12)):
                    size = 9.72 if cy == 8.2 else 9
                    self.assertEqual(float(node.attrib['height']), size)
                    self.assertEqual(float(node.attrib['width']), size)
                    self.assertAlmostEqual(float(node.attrib['y'])+size/2, cy)
                    self.assertEqual(float(node.attrib['rx']), .6)
            else:
                for svg, cy in ((tray, 8.2), (circle, 12)):
                    ps = points(svg.find('.//'+NS+'path'))
                    ys = [p[1] for p in ps]
                    height = 9.45 if suffix == 'pause' else 9
                    self.assertAlmostEqual(max(ys)-min(ys), height*(1.08 if cy == 8.2 else 1))
                    self.assertAlmostEqual((max(ys)+min(ys))/2, cy)

    def test_all_eight_trays_remain_identical(self):
        stems = ['media-task-'+suffix for suffix in ('start', 'pause', 'stop', 'resume', 'download', 'upload')]
        stems += ['media-task-download-all', 'media-task-upload-all']
        trays = [root(stem).find('.//*[@data-role="tray"]').attrib['d'] for stem in stems]
        self.assertEqual(len(set(trays)), 1)
        self.assertEqual(trays[0], 'M2.9 13.6v6.3q0 .6.6.6h17q.6 0 .6-.6V13.6')

    def test_transfer_arrowheads_have_45_degree_wings(self):
        for stem in ('media-task-download', 'media-task-upload', 'media-task-download-all',
                     'media-task-upload-all', 'frame-circle-arrow-up', 'frame-circle-arrow-down',
                     'media-download', 'media-upload'):
            with self.subTest(stem=stem):
                svg = root(stem)
                nodes = ([svg.find('.//*[@id="action-arrow"]')] if stem in ('media-download', 'media-upload')
                         else [n for n in svg.findall('.//'+NS+'path') if n.attrib.get('data-role') != 'tray'])
                for node in nodes:
                    wing, tip, other = points(node)[-3:]
                    for end in (wing, other):
                        self.assertAlmostEqual(abs(end[0]-tip[0]), abs(end[1]-tip[1]), places=7)

    def test_retry_variants_share_arrowhead_and_compact_arc(self):
        heads = []
        for stem in ('view-arrow-ring-retry', 'view-arrow-ring-refresh', 'view-arrow-ring-history'):
            paths = root(stem).findall('.//'+NS+'path')
            heads.append(next(n.attrib['d'] for n in paths if n.attrib.get('stroke-linejoin') == 'miter'))
        self.assertEqual(len(set(heads)), 1)
        compact = [root(s).findall('.//'+NS+'path')[0].attrib['d']
                   for s in ('media-task-resume', 'frame-circle-retry')]
        self.assertEqual(compact[0], compact[1])
        compact_heads = [next(n for n in root(s).findall('.//'+NS+'path')
                              if n.attrib.get('stroke-linejoin') == 'miter')
                         for s in ('media-task-resume', 'frame-circle-retry')]
        self.assertEqual(compact_heads[0].attrib['d'], compact_heads[1].attrib['d'])
        # Small contexts need longer head legs while retaining their angle/proportion.
        full_points, small_points = points(ET.fromstring(f'<path d="{heads[0]}"/>')), points(compact_heads[0])
        self.assertEqual(full_points[1], small_points[1])
        self.assertGreater(small_points[1][1]-small_points[0][1], full_points[1][1]-full_points[0][1])


if __name__ == '__main__':
    unittest.main()
