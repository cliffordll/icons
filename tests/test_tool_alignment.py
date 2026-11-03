"""Check rendered subject alignment and shared geometry of paired tools."""

import math
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from PIL import Image
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.svgLib.path import SVGPath, parse_path


ROOT = Path(__file__).resolve().parents[1]
NS = '{http://www.w3.org/2000/svg}'
CENTERED = [
    'file-archive',
    'sys-tune', 'sys-tune-frame',
    'chart-percent', 'sys-cost', 'file-invoice', 'chart-gauge',
    'sys-monitor-alert', 'sys-deploy', 'view-batch', 'sys-location-base',
    'media-wave', 'view-list-expand', 'view-list-collapse',
    'view-sidebar-left', 'view-sidebar-right', 'view-sidebar-stack',
    'view-panel-top', 'view-panel-bottom', 'view-split', 'sys-terminal', 'user-id-card',
    'frame-circle-plus', 'frame-circle-minus',
    'view-arrow-move-left', 'view-arrow-move-right', 'view-arrow-move-up', 'view-arrow-move-down',
    'frame-plain-plus', 'frame-plain-minus', 'chart-area', 'sys-database',
    'sys-debug', 'media-monitor', 'user-auth-login-square', 'user-auth-logout-square',
    'file-folder', 'file-folder-plus', 'file-folder-move', 'file-folder-favorite',
    'view-external',
    'file-attach', 'net-wifi', 'file-book-knowledge', 'user-avatar-group',
    'edit-clear', 'sys-brain', 'edit-pin', 'edit-hand',
    'edit-pencil', 'net-key', 'sys-extension', 'sys-dataflow',
    'sys-mode-dark', 'sys-tools', 'edit-scissors',
    'media-volume-off', 'edit-text-count', 'edit-text-numbers-clear', 'edit-text-sort-alpha',
    'frame-circle-about', 'frame-circle-help',
    'sys-bomb', 'sys-skill', 'user-call', 'user-call-video',
    'edit-text-add', 'view-arrow-line-break-remove', 'edit-case-check',
    'edit-handwriting', 'net-websocket', 'sys-locations', 'file-tags',
    'sys-debug-start', 'user-thumbs-feedback', 'net-lock', 'user-avatar', 'user-avatar-contact',
    'edit-align-left', 'edit-align-center', 'edit-align-right', 'edit-columns',
    'edit-stripes', 'edit-text-off', 'file-barcode', 'file-image', 'file-qrcode', 'file-save',
    'frame-square-plus', 'frame-square-minus', 'frame-square-change', 'view-list-bullet', 'view-list-circle',
    'view-list-circle-two', 'view-list-square-two', 'view-list-square', 'view-list-batch', 'view-list-ordered',
]


def visible_bounds(path):
    with Image.open(path) as image:
        return image.getchannel('A').point(lambda value: 255 if value >= 128 else 0).getbbox()


class ToolAlignmentTests(unittest.TestCase):
    def test_chevron_family_shares_span_stroke_and_direction_geometry(self):
        singles = ['view-arrow-chevron-'+direction for direction in ('down', 'up', 'left', 'right')]
        doubles = ['view-arrow-expand', 'view-arrow-collapse']
        paths = []
        for stem in singles+doubles:
            root = ET.parse(ROOT/'source/svgs/tools'/(stem+'.svg')).getroot()
            group = root.find(NS+'g')
            self.assertEqual(group.get('stroke-width'), '1.35')
            self.assertEqual(group.get('stroke-linecap'), 'round')
            self.assertEqual(group.get('fill'), 'none')
            paths.append(group.find(NS+'path').get('d'))
            x0, y0, x1, y1 = visible_bounds(ROOT/'source/tools'/(stem+'.png'))
            width, height = (x1-x0)/16, (y1-y0)/16
            vertical = stem.endswith(('-left', '-right'))
            self.assertAlmostEqual(height if vertical else width, 18.15, delta=.1)
            self.assertAlmostEqual(width if vertical else height,
                                   13.65 if stem in doubles else 9.75, delta=.1)
            self.assertAlmostEqual((x0+x1)/32, 12, delta=.04)
            self.assertAlmostEqual((y0+y1)/32, 12, delta=.04)
        self.assertEqual(len(set(paths[:4])), 1)
        self.assertEqual(paths[4], paths[5])

    def test_billing_indicators_share_existing_circle_frame(self):
        expected = ET.parse(ROOT / 'source/svgs/tools/frame-circle-plus.svg').find('.//'+NS+'circle').attrib
        for stem in ['chart-percent', 'sys-cost', 'chart-gauge']:
            root = ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot()
            actual = root.find('.//'+NS+'circle[@data-role="frame"]').attrib
            self.assertEqual({k:v for k,v in actual.items() if k != 'data-role'}, expected)
            self.assertEqual(root.find(NS+'g').get('stroke-width'), '1.35')

    def test_quota_has_billing_circle_width_and_comparable_height(self):
        pens = []
        for stem in ['sys-cost', 'chart-gauge']:
            root = ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot()
            pen = BoundsPen(None)
            SVGPath.fromstring(ET.tostring(root)).draw(pen)
            pens.append(pen.bounds)
            self.assertEqual(root.find(NS+'g').get('stroke-width'), '1.35')
        cost, quota = pens
        self.assertAlmostEqual(quota[2]-quota[0], cost[2]-cost[0], delta=0.005)
        self.assertGreaterEqual(quota[3]-quota[1], 0.9*(cost[3]-cost[1]))

    def test_assistant_and_sparkles_share_same_main_star(self):
        shapes = []
        for stem in ['sys-star-assistant', 'sys-star-sparkles']:
            root = ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot()
            group = root.find(NS+'g')
            self.assertEqual(group.get('stroke-width'), '1.35')
            path = group.find(NS+'path').get('d')
            bounds, recording = BoundsPen(None), RecordingPen()
            parse_path(path, bounds)
            parse_path(path, recording)
            x0, y0, x1, y1 = bounds.bounds
            self.assertAlmostEqual(x1-x0, 16)
            self.assertAlmostEqual(y1-y0, 16)
            shapes.append([(cmd, tuple((round(x-(x0+x1)/2, 6), round(y-(y0+y1)/2, 6))
                                      for x, y in points)) for cmd, points in recording.value])
        self.assertEqual(shapes[0], shapes[1])
        assistant = ET.parse(ROOT / 'source/svgs/tools/sys-star-assistant.svg').getroot()
        small_bounds = []
        for node in assistant.findall('.//'+NS+'path')[1:]:
            pen = BoundsPen(None)
            parse_path(node.get('d'), pen)
            small_bounds.append(pen.bounds)
        self.assertAlmostEqual(small_bounds[0][0], small_bounds[1][0])
        self.assertAlmostEqual(small_bounds[0][2], small_bounds[1][2])

    def test_panel_families_keep_shared_sizes_centers_and_unscaled_strokes(self):
        families = [
            (['view-sidebar-left', 'view-sidebar-right', 'view-sidebar-stack',
              'view-panel-top', 'view-panel-bottom', 'view-split', 'sys-terminal',
              'user-id-card', 'media-play-frame'], (19, 17.2)),
            (['net-browser'], (19, 17.5)),
            (['sys-tune-frame'], (19, 18)),
        ]
        for names, (width, height) in families:
            frames = []
            for stem in names:
                with self.subTest(stem=stem):
                    root = ET.parse(ROOT/'source/svgs/tools'/(stem+'.svg')).getroot()
                    group = root.find(NS+'g')
                    frame = group.find(NS+'rect')
                    frames.append(frame.attrib)
                    self.assertEqual(float(frame.get('width')), width)
                    self.assertEqual(float(frame.get('height')), height)
                    self.assertAlmostEqual(float(frame.get('x'))+width/2, 12)
                    self.assertAlmostEqual(float(frame.get('y'))+height/2, 12)
                    self.assertEqual(frame.get('rx'), '0.6')
                    self.assertEqual(group.get('stroke-width'), '1.35')
                    self.assertTrue(all('transform' not in node.attrib for node in root.iter()))
            self.assertTrue(all(frame == frames[0] for frame in frames))

    def test_sidebar_pair_shares_frame_and_mirrored_dividers(self):
        roots = [ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot()
                 for stem in ['view-sidebar-left', 'view-sidebar-right']]
        self.assertEqual(roots[0].find('.//'+NS+'rect').attrib,
                         roots[1].find('.//'+NS+'rect').attrib)
        bounds = []
        for root in roots:
            pen = BoundsPen(None)
            parse_path(root.find('.//'+NS+'path').get('d'), pen)
            bounds.append(pen.bounds)
        self.assertAlmostEqual(bounds[0][0]+bounds[1][0], 24)
        self.assertEqual(bounds[0][1::2], bounds[1][1::2])

    def test_plain_plus_and_minus_share_horizontal_glyph(self):
        plus = ET.parse(ROOT / 'source/svgs/tools/frame-plain-plus.svg').getroot()
        minus = ET.parse(ROOT / 'source/svgs/tools/frame-plain-minus.svg').getroot()
        self.assertEqual(plus.findall('.//'+NS+'path')[-1].get('d'),
                         minus.find('.//'+NS+'path').get('d'))

    def test_move_arrows_remain_one_rotated_family(self):
        from fontTools.pens.transformPen import TransformPen
        left = ET.parse(ROOT / 'source/svgs/tools/view-arrow-move-left.svg').find('.//'+NS+'path').get('d')
        rotations = [('right', (-1, 0, 0, -1, 24, 24)),
                     ('up', (0, 1, -1, 0, 24, 0)), ('down', (0, -1, 1, 0, 0, 24))]
        for direction, matrix in rotations:
            expected, actual = RecordingPen(), RecordingPen()
            parse_path(left, TransformPen(expected, matrix))
            node = ET.parse(ROOT / 'source/svgs/tools' / ('view-arrow-move-'+direction+'.svg')).find('.//'+NS+'path')
            parse_path(node.get('d'), actual)
            self.assertEqual([cmd for cmd, _ in expected.value], [cmd for cmd, _ in actual.value])
            for (_, ep), (_, ap) in zip(expected.value, actual.value):
                for e, a in zip(ep, ap):
                    self.assertAlmostEqual(e[0], a[0])
                    self.assertAlmostEqual(e[1], a[1])

    def test_sparse_direction_pairs_share_bounds_and_unscaled_strokes(self):
        for pair, expected_span in [
            (['view-arrow-fullscreen', 'view-arrow-fullscreen-exit'], 17.7375),
            (['view-arrow-four-out', 'view-arrow-four-in'], 17.6),
        ]:
            bounds = []
            for stem in pair:
                root = ET.parse(ROOT/'source/svgs/tools'/(stem+'.svg')).getroot()
                pen = BoundsPen(None)
                SVGPath.fromstring(ET.tostring(root)).draw(pen)
                x0, y0, x1, y1 = pen.bounds
                self.assertAlmostEqual((x0+x1)/2, 12)
                self.assertAlmostEqual((y0+y1)/2, 12)
                self.assertAlmostEqual(x1-x0, expected_span)
                self.assertAlmostEqual(y1-y0, expected_span)
                self.assertEqual(root.find(NS+'g').get('stroke-width'), '1.35')
                self.assertTrue(all('transform' not in n.attrib for n in root.iter()))
                bounds.append(pen.bounds)
            for a, b in zip(*bounds):
                self.assertAlmostEqual(a, b)

    def test_square_login_logout_are_mirrored(self):
        from fontTools.pens.transformPen import TransformPen
        roots = [ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot()
                 for stem in ['user-auth-logout-square', 'user-auth-login-square']]
        for original, mirrored in zip(roots[0].findall('.//'+NS+'path'), roots[1].findall('.//'+NS+'path')):
            expected, actual = RecordingPen(), RecordingPen()
            parse_path(original.get('d'), TransformPen(expected, (-1, 0, 0, 1, 24, 0)))
            parse_path(mirrored.get('d'), actual)
            self.assertEqual([cmd for cmd, _ in expected.value], [cmd for cmd, _ in actual.value])
            for (_, ep), (_, ap) in zip(expected.value, actual.value):
                for e, a in zip(ep, ap):
                    self.assertAlmostEqual(e[0], a[0])
                    self.assertAlmostEqual(e[1], a[1])

    def test_monitor_shares_player_screen_and_short_stand(self):
        player = ET.parse(ROOT / 'source/svgs/tools/media-monitor-play.svg').getroot().find(NS+'g')
        monitor = ET.parse(ROOT / 'source/svgs/tools/media-monitor.svg').getroot().find(NS+'g')
        self.assertEqual(len(monitor), 2)
        screen = monitor.find(NS+'rect')
        self.assertEqual(float(screen.get('width')), 18.25)
        self.assertAlmostEqual(float(screen.get('height')), 14.112794985, places=8)
        self.assertEqual(screen.get('rx'), '0.6')
        for actual, expected in zip(monitor, list(player)[:2]):
            self.assertEqual(actual.tag, expected.tag)
            self.assertEqual(actual.attrib, expected.attrib)
        pen = RecordingPen()
        parse_path(monitor.find(NS+'path').get('d'), pen)
        self.assertAlmostEqual(pen.value[1][1][0][1]-pen.value[0][1][0][1], 3.2)


    def test_resize_square_pair_shares_frame_and_rendered_bounds(self):
        stems = ['view-arrow-resize-square', 'view-arrow-resize-square-in']
        roots = [ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot() for stem in stems]
        self.assertEqual(roots[0].find('.//'+NS+'rect').attrib,
                         roots[1].find('.//'+NS+'rect').attrib)
        for size in (384, 24, 30, 36, 48):
            folder = ROOT / ('source' if size == 384 else str(size)) / 'tools'
            self.assertEqual(visible_bounds(folder / (stems[0]+'.png')),
                             visible_bounds(folder / (stems[1]+'.png')))

    def test_horizontal_bars_are_rotated_vertical_bars(self):
        vertical = ET.parse(ROOT / 'source/svgs/tools/chart-bar-plain.svg').getroot()
        horizontal = ET.parse(ROOT / 'source/svgs/tools/chart-bar-horizontal.svg').getroot()
        vbars, hbars = vertical.findall('.//'+NS+'rect'), horizontal.findall('.//'+NS+'rect')
        self.assertEqual(len(vbars), 3)
        self.assertEqual(len(hbars), 3)
        for v, h in zip(vbars, hbars):
            x, y, width, height = (float(v.get(k)) for k in ('x', 'y', 'width', 'height'))
            expected = (24-y-height, x, height, width)
            for key, value in zip(('x', 'y', 'width', 'height'), expected):
                self.assertAlmostEqual(float(h.get(key)), value)
            self.assertEqual(v.get('rx'), h.get('rx'))

    def test_bar_and_line_charts_share_frame_and_rendered_bounds(self):
        stems = ['chart-bar', 'chart-line']
        roots = [ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot() for stem in stems]
        self.assertEqual(roots[0].find('.//'+NS+'rect').attrib,
                         roots[1].find('.//'+NS+'rect').attrib)
        for size in (384, 24, 30, 36, 48):
            folder = ROOT / ('source' if size == 384 else str(size)) / 'tools'
            self.assertEqual(visible_bounds(folder / (stems[0]+'.png')),
                             visible_bounds(folder / (stems[1]+'.png')))

    def test_circle_controls_share_one_frame_and_canvas_bounds(self):
        stems = ['frame-circle-wave', 'frame-circle-arrow-up', 'frame-circle-arrow-down',
                 'frame-circle-arrow-to-top', 'frame-circle-arrow-to-bottom',
                 'frame-circle-stop',
                 'frame-circle-start', 'frame-circle-pause', 'frame-circle-retry']
        reference = ET.parse(ROOT / 'source/svgs/tools/frame-circle-plus.svg').getroot()
        expected_frame = reference.find('.//'+NS+'circle').attrib
        for stem in stems:
            with self.subTest(stem=stem):
                root = ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot()
                frame = root.find('.//'+NS+'circle[@data-role="frame"]')
                self.assertIsNotNone(frame)
                self.assertEqual({k: v for k, v in frame.attrib.items() if k != 'data-role'},
                                 expected_frame)
                for size in (384, 24, 30, 36, 48):
                    base = (ROOT / 'source/tools/frame-circle-plus.png' if size == 384 else
                            ROOT / str(size) / 'tools/frame-circle-plus.png')
                    actual = (ROOT / 'source/tools' / (stem+'.png') if size == 384 else
                              ROOT / str(size) / 'tools' / (stem+'.png'))
                    self.assertEqual(visible_bounds(actual), visible_bounds(base))

    def test_full_circle_family_shares_outer_frame(self):
        reference = ET.parse(ROOT / 'source/svgs/tools/frame-circle-plus.svg').getroot()
        expected = reference.find('.//'+NS+'circle').attrib
        stems = ['frame-circle-minus', 'frame-circle-about', 'frame-circle-help', 'sys-request-id', 'frame-circle-clock',
                 'net-globe', 'frame-circle-voice', 'frame-circle-wave', 'frame-circle-start',
                 'frame-circle-stop', 'frame-circle-pause', 'frame-circle-retry',
                 'frame-circle-smile', 'frame-circle-arrow-up', 'frame-circle-arrow-down',
                 'frame-circle-compass']
        for stem in stems:
            with self.subTest(stem=stem):
                root = ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot()
                circles = [node for node in root.iter(NS+'circle')
                           if float(node.attrib.get('r', 0)) >= 9]
                self.assertEqual(len(circles), 1)
                self.assertEqual({key: value for key, value in circles[0].attrib.items()
                                  if key != 'data-role'}, expected)
                for size in (384, 24, 30, 36, 48):
                    folder = ROOT / ('source' if size == 384 else str(size)) / 'tools'
                    self.assertEqual(visible_bounds(folder / (stem+'.png')),
                                     visible_bounds(folder / 'frame-circle-plus.png'))

    def test_history_hands_match_clock_geometry_and_stroke(self):
        clock = ET.parse(ROOT / 'source/svgs/tools/frame-circle-clock.svg').getroot()
        history = ET.parse(ROOT / 'source/svgs/tools/view-arrow-ring-history.svg').getroot()
        clock_hand = clock.findall('.//'+NS+'path')[-1]
        history_hand = history.findall('.//'+NS+'path')[-1]
        clock_pen, history_pen = RecordingPen(), RecordingPen()
        parse_path(clock_hand.attrib['d'], clock_pen)
        parse_path(history_hand.attrib['d'], history_pen)
        normalized = [(command, tuple((point[0]/16, point[1]/16) for point in values))
                      for command, values in history_pen.value]
        self.assertEqual(normalized, clock_pen.value)
        self.assertEqual(float(clock.find('.//'+NS+'g').attrib['stroke-width']), 1.35)
        self.assertEqual(float(history_hand.attrib['stroke-width'])/16, 1.35)

    def test_zoom_pair_shares_lens_and_handle_at_search_scale(self):
        roots = [ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot()
                 for stem in ['sys-search-plus', 'sys-search-minus']]
        self.assertEqual(roots[0].find('.//'+NS+'circle').attrib,
                         roots[1].find('.//'+NS+'circle').attrib)
        handles = []
        for root in roots:
            pen = RecordingPen()
            parse_path(root.find('.//'+NS+'path').attrib['d'], pen)
            handles.append(pen.value[:2])
        self.assertEqual(handles[0], handles[1])
        self.assertEqual(visible_bounds(ROOT / 'source/tools/sys-search-plus.png'),
                         visible_bounds(ROOT / 'source/tools/sys-search-minus.png'))
        reference = visible_bounds(ROOT / 'source/tools/sys-search.png')
        actual = visible_bounds(ROOT / 'source/tools/sys-search-plus.png')
        self.assertEqual(actual, reference)

    def test_folder_family_keeps_shared_vertical_alignment_and_closed_body(self):
        names = ['file-folder', 'file-folder-plus', 'file-folder-move',
                 'file-folder-favorite', 'file-folder-open']
        groups = [ET.parse(ROOT / 'source/svgs/tools' / (name+'.svg')).getroot().find(NS+'g')
                  for name in names]
        self.assertTrue(all(group.attrib['transform'] == groups[0].attrib['transform']
                            for group in groups))
        bodies = [[path.attrib['d'] for path in group.find(NS+'g').findall(NS+'path')]
                  for group in groups[:4]]
        self.assertTrue(all(body == bodies[0] for body in bodies))
        for name in names:
            x0, y0, x1, y1 = visible_bounds(ROOT / 'source/tools' / (name+'.png'))
            self.assertAlmostEqual((y0+y1)/32, 12, delta=.04)
            self.assertAlmostEqual((y1-y0)/16, 18.7, delta=.08)
            if name != 'file-folder-open':
                self.assertAlmostEqual((x1-x0)/16, 19.6, delta=.04)

    def test_edit_pair_keeps_shared_frame_centered(self):
        roots = [ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot()
                 for stem in ['edit-pencil-frame-simple', 'edit-pencil-frame']]
        frames = [root.find('.//'+NS+'path') for root in roots]
        self.assertEqual(frames[0].attrib['d'], frames[1].attrib['d'])
        pen = BoundsPen(None)
        parse_path(frames[0].attrib['d'], pen)
        x0, y0, x1, y1 = pen.bounds
        self.assertAlmostEqual((x0+x1)/2, 12, delta=0.000001)
        self.assertAlmostEqual((y0+y1)/2, 12, delta=0.000001)

    def test_volume_pair_shares_speaker_and_mute_cross_vertical_axis(self):
        roots = [ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot()
                 for stem in ['media-volume', 'media-volume-off']]
        paths = [root.findall('.//'+NS+'path') for root in roots]
        self.assertEqual(paths[0][0].attrib['d'], paths[1][0].attrib['d'])
        for path in paths[1]:
            pen = BoundsPen(None)
            parse_path(path.attrib['d'], pen)
            self.assertAlmostEqual((pen.bounds[1]+pen.bounds[3])/2, 12, delta=0.000001)

    def test_boxed_plus_minus_and_change_share_symbol_geometry(self):
        groups = [ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot().find(NS+'g')
                  for stem in ['frame-square-plus', 'frame-square-minus', 'frame-square-change']]
        plus, minus, change = [group.findall(NS+'path') for group in groups]
        self.assertEqual(plus[0].attrib['d'], minus[0].attrib['d'])
        lengths = []
        for paths in [plus, minus, change]:
            for path in paths:
                pen = RecordingPen()
                parse_path(path.attrib['d'], pen)
                start, end = pen.value[0][1][0], pen.value[1][1][0]
                lengths.append(math.dist(start, end))
        self.assertTrue(all(abs(length-lengths[0]) < 0.000001 for length in lengths))
        self.assertTrue(all(group[0].attrib == groups[0][0].attrib for group in groups))

    def test_expand_and_collapse_lists_share_rows_and_opposite_chevrons(self):
        reference = ET.parse(ROOT / 'source/svgs/tools/view-list-expand.svg').getroot()
        reference_rows = [n.attrib for n in reference.findall('.//*[@data-role="row"]')]
        for name, outward in [('expand', True), ('collapse', False)]:
            root = ET.parse(ROOT / 'source/svgs/tools' / ('view-list-'+name+'.svg')).getroot()
            self.assertEqual([n.attrib for n in root.findall('.//*[@data-role="row"]')], reference_rows)
            self.assertEqual(root.find(NS+'g').get('data-rows'), '4 12 20')
            markers = root.findall('.//*[@data-role="marker"]')
            self.assertEqual(len(markers), 2)
            a, b = RecordingPen(), RecordingPen()
            parse_path(markers[0].get('d'), a)
            parse_path(markers[1].get('d'), b)
            self.assertEqual(a.value[1][1][0][1] < a.value[0][1][0][1], outward)
            for (_, ap), (_, bp) in zip(a.value, b.value):
                for (x, y), (xx, yy) in zip(ap, bp):
                    self.assertAlmostEqual(x, xx)
                    self.assertAlmostEqual(y+yy, 24.7)

    def test_list_family_shares_rows_ink_gap_and_right_edge(self):
        counts = {'view-list-circle': 3, 'view-list-circle-two': 2,
                  'view-list-square': 3, 'view-list-square-two': 2,
                  'view-list-batch': 3, 'view-list-ordered': 2}
        shared_rows = {}
        for stem, count in counts.items():
            with self.subTest(stem=stem):
                root = ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot()
                group = root.find(NS+'g')
                self.assertEqual(group.attrib['stroke-width'], '1.35')
                self.assertTrue(all('transform' not in node.attrib for node in root.iter()))
                markers = group.findall('*[@data-role="marker"]')
                rows = group.findall('*[@data-role="row"]')
                self.assertEqual(len(markers), count)
                self.assertEqual(len(rows), count)
                positions = []
                for marker, row in zip(markers, rows):
                    pen = BoundsPen(None)
                    wrapper = ET.Element(NS+'svg')
                    wrapper.append(marker)
                    SVGPath.fromstring(ET.tostring(wrapper)).draw(pen)
                    x0, y0, x1, y1 = pen.bounds
                    half = 0 if marker.attrib.get('stroke') == 'none' else 0.675
                    row_pen = RecordingPen()
                    parse_path(row.attrib['d'], row_pen)
                    start, end = row_pen.value[0][1][0], row_pen.value[1][1][0]
                    self.assertAlmostEqual(start[1], end[1], delta=0.000001)
                    self.assertAlmostEqual((y0+y1)/2, start[1], delta=0.001)
                    self.assertAlmostEqual(end[0], 20.575, delta=0.000001)
                    self.assertAlmostEqual(x0-half, 2.75, delta=0.001)
                    self.assertAlmostEqual(start[0]-0.675-(x1+half), 1.35, delta=0.001)
                    positions.append(start[1])
                if count not in shared_rows:
                    shared_rows[count] = positions
                self.assertEqual(positions, shared_rows[count])

    def test_task_batch_reuses_empty_square_layout_and_keeps_check_inside(self):
        roots = [ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot()
                 for stem in ['view-list-batch', 'view-list-square']]
        for role in ['marker', 'row']:
            self.assertEqual([e.attrib for e in roots[0].findall('.//*[@data-role="'+role+'"]')],
                             [e.attrib for e in roots[1].findall('.//*[@data-role="'+role+'"]')])
        marker = roots[0].findall('.//*[@data-role="marker"]')[1]
        check = roots[0].find('.//*[@data-role="check"]')
        self.assertIsNotNone(check)
        self.assertEqual(float(check.attrib['stroke-width']), 1.0)
        check_half = float(check.attrib['stroke-width'])/2
        pen = BoundsPen(None)
        parse_path(check.attrib['d'], pen)
        x0, y0, x1, y1 = pen.bounds
        bx, by = float(marker.attrib['x']), float(marker.attrib['y'])
        bw, bh = float(marker.attrib['width']), float(marker.attrib['height'])
        self.assertGreaterEqual(x0-check_half, bx+0.675)
        self.assertGreaterEqual(y0-check_half, by+0.675)
        self.assertLessEqual(x1+check_half, bx+bw-0.675)
        self.assertLessEqual(y1+check_half, by+bh-0.675)

    def test_alignment_and_columns_share_list_envelope_and_rows(self):
        reference = visible_bounds(ROOT / 'source/tools/view-list.png')
        rows = None
        for stem in ['edit-align-left', 'edit-align-center', 'edit-align-right', 'edit-columns']:
            with self.subTest(stem=stem):
                actual = visible_bounds(ROOT / 'source/tools' / (stem+'.png'))
                self.assertEqual(actual, reference)
                root = ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot()
                pen = RecordingPen()
                parse_path(root.find('.//'+NS+'path').attrib['d'], pen)
                ys = sorted({p[1] for _, points in pen.value for p in points})
                if rows is None:
                    rows = ys
                self.assertEqual(len(ys), 4)
                self.assertEqual(ys, rows)

    def test_text_off_retains_visible_gap_after_compacting(self):
        root = ET.parse(ROOT / 'source/svgs/tools/edit-text-off.svg').getroot()
        text = root.find('.//*[@data-role="text"]')
        cuts = [tuple(map(float, point.split(','))) for point in text.attrib['data-cutpoints'].split()]
        self.assertEqual(len(cuts), 6)
        pen = RecordingPen()
        parse_path(text.attrib['d'], pen)
        endpoints = [p for _, points in pen.value for p in points]
        for x, y in cuts:
            gap = abs(x-y)/math.sqrt(2)-1.35
            self.assertAlmostEqual(gap, 0.6, delta=0.000001)
            self.assertLess(min(math.dist((x, y), p) for p in endpoints), 0.000001)

    def test_image_and_qrcode_keep_approved_sizes_without_scaled_strokes(self):
        for stem in ['file-image', 'file-qrcode']:
            with self.subTest(stem=stem):
                root = ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot()
                pen = BoundsPen(None)
                SVGPath.fromstring(ET.tostring(root)).draw(pen)
                expected_bounds = ((3.03938625, 3.03938625, 20.96061375, 20.96061375) if stem == 'file-image'
                                   else (3.675, 3.675, 20.325, 20.325))
                for actual, expected in zip(pen.bounds, expected_bounds):
                    self.assertAlmostEqual(actual, expected, delta=0.001)
                self.assertEqual(root.find(NS+'g').attrib['stroke-width'], '1.35')
                self.assertTrue(all('transform' not in node.attrib for node in root.iter()))
                for rectangle in root.findall('.//'+NS+'rect'):
                    if 'rx' in rectangle.attrib:
                        self.assertEqual(rectangle.attrib['rx'], '0.6')

    def test_framed_symbols_share_bounds_and_have_inner_clearance(self):
        stems = ['edit-align-right-frame', 'edit-text-vertical-frame', 'sys-html-round',
                 'net-lock-frame', 'net-password-frame', 'net-key-frame',
                 'frame-square-plus', 'frame-square-minus', 'frame-square-change',
                 'view-arrow-resize-square', 'view-arrow-resize-square-in', 'chart-bar', 'chart-line',
                 'file-image', 'sys-calendar-check', 'sys-calendar-smile']
        outer = {'x': '3.03938625', 'y': '3.03938625', 'width': '17.9212275', 'height': '17.9212275', 'rx': '0.6'}
        for stem in stems:
            with self.subTest(stem=stem):
                root = ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot()
                group = root.find(NS+'g')
                self.assertEqual({key: group[0].get(key) for key in outer}, outer)
                self.assertEqual(group.attrib['stroke-width'], '1.35')
                self.assertTrue(all('transform' not in node.attrib for node in root.iter()))
                if stem in ['file-image', 'sys-calendar-check', 'sys-calendar-smile']:
                    continue
                for element in list(group)[1:]:
                    pen = BoundsPen(None)
                    wrapper = ET.Element(NS+'svg')
                    wrapper.append(element)
                    SVGPath.fromstring(ET.tostring(wrapper)).draw(pen)
                    x0, y0, x1, y1 = pen.bounds
                    half_stroke = 0 if element.attrib.get('stroke') == 'none' else 0.675
                    # Enlarged border's inner edges; measure ink edges.
                    padding = min(x0-half_stroke-3.71438625, y0-half_stroke-3.71438625,
                                  20.28561375-x1-half_stroke, 20.28561375-y1-half_stroke)
                    self.assertGreaterEqual(padding, 1.2)

    def test_text_crop_and_scan_keep_fullscreen_corners(self):
        crop = ET.parse(ROOT / 'source/svgs/tools/edit-text-crop.svg').getroot()
        fullscreen = ET.parse(ROOT / 'source/svgs/tools/view-arrow-fullscreen.svg').getroot()
        self.assertEqual(crop.find('.//'+NS+'path').attrib['d'],
                         fullscreen.find('.//'+NS+'path').attrib['d'])
        scan = ET.parse(ROOT / 'source/svgs/tools/file-scan.svg').getroot()
        self.assertTrue(scan.find('.//'+NS+'path').get('d').startswith(
            fullscreen.find('.//'+NS+'path').get('d')))

    def test_rendered_subjects_are_centered_at_source_and_native_sizes(self):
        for stem in CENTERED:
            for folder, size in [('source', 384), ('24', 24), ('30', 30), ('36', 36), ('48', 48)]:
                with self.subTest(stem=stem, size=size):
                    x0, y0, x1, y1 = visible_bounds(ROOT / folder / 'tools' / (stem+'.png'))
                    tolerance = 0.04*size/24 if size == 384 else 0.5
                    self.assertAlmostEqual((x0+x1)/2, size/2, delta=tolerance)
                    self.assertAlmostEqual((y0+y1)/2, size/2, delta=tolerance)

    def test_lock_pair_shares_body_keyhole_and_stem(self):
        roots = [ET.parse(ROOT / 'source/svgs/tools' / (stem+'.svg')).getroot()
                 for stem in ['net-lock', 'net-lock-open']]
        for role in ['lock-body', 'key-hole', 'key-stem']:
            elements = [root.find('.//*[@data-role="'+role+'"]') for root in roots]
            self.assertIsNotNone(elements[0], role)
            self.assertIsNotNone(elements[1], role)
            self.assertEqual(elements[0].attrib, elements[1].attrib, role)
        for root in roots:
            group = root.find(NS+'g')
            self.assertEqual(group.attrib['stroke-width'], '1.35')
            self.assertTrue(all('transform' not in node.attrib for node in root.iter()))
            hole = root.find('.//*[@data-role="key-hole"]')
            self.assertEqual(hole.attrib['r'], '1')
        # The open shackle changes its upper bound. Align the shared body,
        # rather than independently moving the unlock icon by its whole bbox.
        x0, y0, x1, y1 = visible_bounds(ROOT / 'source/tools/net-lock-open.png')
        self.assertAlmostEqual((x0+x1)/32, 12, delta=0.04)
        self.assertLessEqual(abs((y0+y1)/32-12), 0.2)


if __name__ == '__main__':
    unittest.main()
