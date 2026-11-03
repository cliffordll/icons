"""Build the location-with-base variant from the current shared location source."""
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib import SVGPath
ROOT = Path(__file__).resolve().parents[1]


def build():
    pen = SVGPathPen(None)
    # Fit the confirmed pin above the ring, preserving its proportions.
    SVGPath(str(ROOT/'source/svgs/tools/sys-location.svg')).draw(
        TransformPen(pen, (0.78, 0, 0, 0.78, 2.64, 0.8)))
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="384" height="384" viewBox="0 0 24 24">\n'
           '  <g fill="none" stroke="#444444" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round">\n'
           f'    <path data-role="location-pin" d="{pen.getCommands()}"/>\n'
           '    <path data-role="location-base" d="M7.5 16.9C5.3 17.3 4 18 4 18.9C4 20.2 7.58 21.25 12 21.25S20 20.2 20 18.9C20 18 18.7 17.3 16.5 16.9"/>\n'
           '  </g>\n</svg>\n')
    (ROOT/'source/svgs/tools/sys-location-base.svg').write_text(svg, encoding='utf-8')


if __name__ == '__main__':
    build()
