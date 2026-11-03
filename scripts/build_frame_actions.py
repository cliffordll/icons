"""Build shared open corners, four-way arrows and mirrored square auth actions."""

from pathlib import Path
import xml.etree.ElementTree as ET

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path

ROOT = Path(__file__).resolve().parents[1]
NS = '{http://www.w3.org/2000/svg}'
ET.register_namespace('', NS[1:-1])
CORNER_SIDE = 17.7375
CORNER_LENGTH = 5.9125
FOUR_SCALE = 1.1
ROTATIONS = [(1, 0, 0, 1, 0, 0), (0, 1, -1, 0, 24, 0),
             (-1, 0, 0, -1, 24, 24), (0, -1, 1, 0, 0, 24)]


def transformed(d, matrix):
    pen = SVGPathPen(None)
    parse_path(d, TransformPen(pen, matrix))
    return pen.getCommands()


def scaled(d, scale):
    return transformed(d, (scale, 0, 0, scale, 12*(1-scale), 12*(1-scale)))


def corners(inward=False):
    lo = 12-CORNER_SIDE/2
    inner = lo+CORNER_LENGTH
    if inward:
        quarter = f'M{lo} {inner}H{inner-.6}q.6 0 .6 -.6V{lo}'
    else:
        quarter = f'M{inner} {lo}H{lo+.6}q-.6 0 -.6 .6V{inner}'
    return ''.join(transformed(quarter, rotation) for rotation in ROTATIONS)


def svg(paths):
    root = ET.Element(NS+'svg', width='384', height='384', viewBox='0 0 24 24')
    group = ET.SubElement(root, NS+'g', {
        'fill': 'none', 'stroke': '#444444', 'stroke-width': '1.35',
        'stroke-linecap': 'round', 'stroke-linejoin': 'round',
    })
    for d, role in paths:
        attributes = {'d': d}
        if role:
            attributes['data-role'] = role
        ET.SubElement(group, NS+'path', attributes)
    ET.indent(root, space='  ')
    return ET.tostring(root, encoding='unicode')+'\n'


def build():
    outward = corners()
    lo, hi = 12-CORNER_SIDE/2, 12+CORNER_SIDE/2
    results = {
        'view-arrow-fullscreen': [(outward, '')],
        'view-arrow-fullscreen-exit': [(corners(inward=True), '')],
        'edit-text-crop': [(outward, ''), (scaled('M8 8.5h8M8 12h5.5M8 15.5h8', 1.075), '')],
        'file-scan': [(outward+f'M{lo} 12H{hi}', '')],
        'view-arrow-four-out': [(scaled('M9 9 4 4M4 8V4h4M15 9l5-5M16 4h4v4M9 15l-5 5M4 16v4h4M15 15l5 5M16 20h4v-4', FOUR_SCALE), '')],
        'view-arrow-four-in': [(scaled('M4 4L9 9M5 9H9V5M20 4L15 9M15 5V9H19M4 20L9 15M5 15H9V19M20 20L15 15M15 19V15H19', FOUR_SCALE), '')],
    }
    # Grow the confirmed frame while keeping its geometric corner radius 0.6.
    left, right, top, bottom = 4.9125, 20.6625, 3.25875, 20.74125
    frame = (f'M{left} 8.85V{top+.6}Q{left} {top} {left+.6} {top}'
             f'H{right-.6}Q{right} {top} {right} {top+.6}'
             f'V{bottom-.6}Q{right} {bottom} {right-.6} {bottom}'
             f'H{left+.6}Q{left} {bottom} {left} {bottom-.6}V15.15')
    arrow = scaled('M3.75 12H15.25M11.75 8.5L15.25 12L11.75 15.5', 1.05)
    results['user-auth-logout-square'] = [(frame, 'frame'), (arrow, 'arrow')]
    results['user-auth-login-square'] = [
        (transformed(d, (-1, 0, 0, 1, 24, 0)), role)
        for d, role in results['user-auth-logout-square']
    ]
    for stem, paths in results.items():
        (ROOT/'source/svgs/tools'/(stem+'.svg')).write_text(svg(paths), encoding='utf-8')
    return list(results)


if __name__ == '__main__':
    print(f'Built {len(build())} frame and directional actions.')
