"""Build the six single/double chevrons with shared span and fixed stroke."""

from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
NS = '{http://www.w3.org/2000/svg}'
ET.register_namespace('', NS[1:-1])
SPAN = 16.8
DOUBLE_DEPTH = 5.85
DOUBLE_STEP = 6.45


def paths():
    lo, hi = 12-SPAN/2, 12+SPAN/2
    top, bottom = 12-SPAN/4, 12+SPAN/4
    double_top = 12-(DOUBLE_DEPTH+DOUBLE_STEP)/2
    down = f'M{lo} {top}L12 {bottom}L{hi} {top}'
    double_down = ''.join(
        f'M{lo} {double_top+offset}L12 {double_top+offset+DOUBLE_DEPTH}'
        f'L{hi} {double_top+offset}' for offset in (0, DOUBLE_STEP))
    return {
        'view-arrow-chevron-down': (down, ''),
        'view-arrow-chevron-up': (down, 'rotate(180 12 12)'),
        'view-arrow-chevron-left': (down, 'rotate(90 12 12)'),
        'view-arrow-chevron-right': (down, 'rotate(-90 12 12)'),
        'view-arrow-expand': (double_down, ''),
        'view-arrow-collapse': (double_down, 'rotate(180 12 12)'),
    }


def build():
    for stem, (d, rotation) in paths().items():
        root = ET.Element(NS+'svg', width='384', height='384', viewBox='0 0 24 24')
        group = ET.SubElement(root, NS+'g', {
            'fill': 'none', 'stroke': '#444444', 'stroke-width': '1.35',
            'stroke-linecap': 'round', 'stroke-linejoin': 'round',
        })
        attributes = {'d': d}
        if rotation:
            attributes['transform'] = rotation
        ET.SubElement(group, NS+'path', attributes)
        ET.indent(root, space='  ')
        (ROOT/'source/svgs/tools'/(stem+'.svg')).write_text(
            ET.tostring(root, encoding='unicode')+'\n', encoding='utf-8')


if __name__ == '__main__':
    build()
