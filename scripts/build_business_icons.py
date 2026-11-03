"""Build billing indicators and operation icons with shared styles."""
from pathlib import Path
import xml.etree.ElementTree as ET
if __package__:
    from .control_geometry import FRAME
else:
    from control_geometry import FRAME
ROOT = Path(__file__).resolve().parents[1]

def quota():
    return (FRAME
            + '<path d="M12 2.6875V4.5M2.6875 12H4.5M21.3125 12H19.5"/>'
            + '<path d="M11.347296355 11.030384494L17.1 6.9L12.969615506 12.652703645'
              'A2 2 0 1 1 11.347296355 11.030384494Z"/>')

def tune():
    # Reuse the current horizontal panel frame rather than drawing another size.
    frame = ET.parse(ROOT/'source/svgs/tools/sys-terminal.svg').find('.//{http://www.w3.org/2000/svg}rect')
    panel = '<rect '+ ' '.join(f'{key}="{value}"' for key, value in frame.attrib.items())+'/>'
    return (panel+'<path d="M7 7.525V16.475M12 7.525V16.475M17 7.525V16.475"/>'
            '<g fill="#444444" stroke="none"><rect x="5.7" y="9" width="2.6" height="3.3" rx="0.6"/>'
            '<rect x="10.7" y="12.4" width="2.6" height="3.3" rx="0.6"/>'
            '<rect x="15.7" y="8.2" width="2.6" height="3.3" rx="0.6"/></g>')


def designs():
    return {
        'sys-tune': tune(),
        'chart-percent': FRAME+'<path d="M8.5 15.5L15.5 8.5"/><circle cx="8.5" cy="8.5" r="1.2"/><circle cx="15.5" cy="15.5" r="1.2"/>',
        'sys-cost': FRAME+'<path d="M8.2 6.8L12 11.5L15.8 6.8M12 11.5V18M8.3 12.5H15.7M8.3 15.5H15.7"/>',
        'file-invoice': '<path d="M5.3 3H18.7Q19.3 3 19.3 3.6V21L16.866666667 19.5L14.433333333 21L12 19.5L9.566666667 21L7.133333333 19.5L4.7 21V3.6Q4.7 3 5.3 3Z"/><path d="M8 7H16M8 11H16M8 15H13"/>',
        'chart-gauge': quota(),
        'sys-monitor-alert': '<g transform="translate(0 0.25)"><path d="M6 19V12A6 6 0 0 1 18 12V19ZM4.5 21H19.5M12 11V14.5M12 2.5V3.75M5.1 5.1L4.15 4.15M18.9 5.1L19.85 4.15"/><circle cx="12" cy="16.8" r="0.675" fill="#444444" stroke="none"/></g>',
        'sys-deploy': '<path d="M3.425 7L5.425 3H18.575L20.575 7"/><rect x="3.425" y="7" width="17.15" height="14" rx="0.6"/><path d="M12 10V17M8.75 13.75L12 17L15.25 13.75"/>',
        'view-batch': '<path d="M7 4H6.25Q4.75 4 4.75 5.5V9Q4.75 12 3.5 12Q4.75 12 4.75 15V18.5Q4.75 20 6.25 20H7M17 4H17.75Q19.25 4 19.25 5.5V9Q19.25 12 20.5 12Q19.25 12 19.25 15V18.5Q19.25 20 17.75 20H17"/><path d="M8.5 7.5H15.5M8.5 12H15.5M8.5 16.5H15.5"/>',
    }

def build(names=None):
    specs = designs()
    for stem in names or specs:
        markup = specs[stem]
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="384" height="384" viewBox="0 0 24 24">\n'
               '  <g fill="none" stroke="#444444" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round">\n'
               '    '+markup+'\n  </g>\n</svg>\n')
        (ROOT/'source/svgs/tools'/(stem+'.svg')).write_text(svg,encoding='utf-8')

if __name__ == '__main__':
    build()
