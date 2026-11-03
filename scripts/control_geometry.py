"""Shared control glyphs. Sizes vary by context; geometry and stroke do not drift."""

import xml.etree.ElementTree as ET

NS = '{http://www.w3.org/2000/svg}'
STROKE = 1.35
TRAY = 'M2.9 13.6v6.3q0 .6.6.6h17q.6 0 .6-.6V13.6'
TRAY_GLYPH_SCALE = 1.08
TRAY_GLYPH_Y = 8.2
FRAME = '<circle data-role="frame" cx="12" cy="12" r="9.3125"/>'
PLAY_WIDTH = 8.904
PLAY_HEIGHT = 8.916
COMPACT_HEIGHT = 9
PAUSE_SCALE = 1.05
PAUSE_LARGE_HEIGHT = 16*PAUSE_SCALE
PAUSE_LARGE_GAP = 11.6
PAUSE_HEIGHT = COMPACT_HEIGHT*PAUSE_SCALE
PAUSE_GAP = PAUSE_LARGE_GAP*COMPACT_HEIGHT/16
ARROW_LENGTH = COMPACT_HEIGHT
ARROW_HEAD = ARROW_LENGTH*3/7
RING_HEAD_SCALE = 1.1
COMPACT_RING_HEAD_SCALE = 1.5


def fmt(value):
    return f'{value:.9f}'.rstrip('0').rstrip('.')


MONITOR_WIDTH = 18.25
MONITOR_HEIGHT = 12.25 * MONITOR_WIDTH / 16.95 * 1.07
MONITOR_STAND = 3.2
MONITOR_TOP = 12 - (MONITOR_HEIGHT + MONITOR_STAND)/2
MONITOR_PLAY_Y = MONITOR_TOP + MONITOR_HEIGHT/2


def monitor():
    """Shared centered screen, short stand and 6px foot for all monitor variants."""
    bottom = MONITOR_TOP + MONITOR_HEIGHT
    foot = bottom + MONITOR_STAND
    return (f'<rect x="{fmt(12-MONITOR_WIDTH/2)}" y="{fmt(MONITOR_TOP)}" width="{fmt(MONITOR_WIDTH)}" '
            f'height="{fmt(MONITOR_HEIGHT)}" rx="0.6"/>'
            f'<path d="M12.025 {fmt(bottom)}v{fmt(MONITOR_STAND)}'
            f'M9.025 {fmt(foot)}h6"/>')


def play(cx=12, cy=12, height=COMPACT_HEIGHT, optical=True):
    width = height*PLAY_WIDTH/PLAY_HEIGHT
    left = cx-width/(3 if optical else 2)
    right = left+width
    return f'<path d="M{fmt(left)} {fmt(cy-height/2)}v{fmt(height)}L{fmt(right)} {fmt(cy)}Z"/>'


def pause(cx=12, cy=12, height=PAUSE_HEIGHT, gap=PAUSE_GAP):
    left, right = cx-gap/2, cx+gap/2
    return f'<path d="M{fmt(left)} {fmt(cy-height/2)}v{fmt(height)}M{fmt(right)} {fmt(cy+height/2)}v-{fmt(height)}"/>'


def stop(cx=12, cy=12, size=COMPACT_HEIGHT):
    return f'<rect x="{fmt(cx-size/2)}" y="{fmt(cy-size/2)}" width="{fmt(size)}" height="{fmt(size)}" rx="0.6"/>'


def arrow(direction, cx=12, cy=12, length=ARROW_LENGTH, head=ARROW_HEAD, identity=None):
    tip = cy-length/2 if direction == 'up' else cy+length/2
    tail = cy+length/2 if direction == 'up' else cy-length/2
    wing = tip+head if direction == 'up' else tip-head
    attribute = f' id="{identity}"' if identity else ''
    return (f'<path{attribute} d="M{fmt(cx)} {fmt(tail)}V{fmt(tip)}'
            f'M{fmt(cx-head)} {fmt(wing)}L{fmt(cx)} {fmt(tip)}L{fmt(cx+head)} {fmt(wing)}"/>')


def arrow_to_edge(direction, compact=False):
    """Arrow pointing at a detached boundary line, mirrored vertically."""
    bar_y, tip_y, tail_y, bar_width = ((6.75, 9.45, 18.75, 9.5) if compact
                                     else (3.5, 6.5, 20.5, 14))
    cy = (tip_y+tail_y)/2
    length = tail_y-tip_y
    if direction == 'down':
        bar_y, cy = 24-bar_y, 24-cy
    bar = (f'<path data-role="boundary" d="M{fmt(12-bar_width/2)} '
           f'{fmt(bar_y)}h{fmt(bar_width)}"/>')
    return bar+arrow(direction, cy=cy, length=length, head=length*3/7)


def ring(kind='retry', cx=12, cy=12, compact=False, height=COMPACT_HEIGHT):
    # Keep the same head construction, with extra small-size compensation.
    # Compact resume has a larger semantic opening than standalone retry.
    scale = height/270 if compact else 1/16
    dx = cx-192*scale
    dy = cy-192*scale
    stroke = (1.35 if compact else 1.375)/scale
    start = '317.1 242.1' if compact else '325.686 210.288'
    sweep = 'M58.314 173.712A135 135 0 0 1 324.949 168.057' if kind == 'refresh' else f'M{start}A135 135 0 1 1 324.949 168.057'
    head_scale = COMPACT_RING_HEAD_SCALE if compact else RING_HEAD_SCALE
    head = f'M339 {fmt(169-60*head_scale)}V169H{fmt(339-59*head_scale)}'
    pair = f'<path d="{sweep}"/><path d="{head}" stroke-linecap="butt" stroke-linejoin="miter"/>'
    if kind == 'refresh':
        pair += f'<g transform="rotate(180 192 192)">{pair}</g>'
    elif kind == 'history':
        pair = f'<g transform="translate(384 0) scale(-1 1)">{pair}</g><path d="M192 102.4V192l88 56" stroke-width="21.6"/>'
    return f'<g transform="translate({fmt(dx)} {fmt(dy)}) scale({fmt(scale)})" stroke-width="{fmt(stroke)}">{pair}</g>'


def wave(height=COMPACT_HEIGHT, voice=False):
    if voice:
        scale = height/14
        d = ''.join(f'M{fmt(12+x*scale)} {fmt(12-h*scale/2)}v{fmt(h*scale)}'
                    for x, h in [(-6, 3), (-3, 14), (0, 6), (3, 4), (6, 6)])
        dots = ''.join(f'<circle cx="{fmt(12+x*scale)}" cy="12" r="0.675" fill="#444444" stroke="none"/>'
                       for x in [-9, 9])
        return f'<path d="{d}"/>'+dots
    scale = height/9
    d = ''.join(f'M{fmt(12+x*scale)} {fmt(12-h*scale/2)}v{fmt(h*scale)}'
                for x, h in [(-5, 3), (-2.5, 6), (0, 9), (2.5, 5), (5, 3)])
    return f'<path d="{d}"/>'


def circle_glyphs():
    return {
        'frame-circle-wave': wave(),
        'frame-circle-start': play(), 'frame-circle-pause': pause(),
        'frame-circle-stop': stop(), 'frame-circle-retry': ring(cy=12, compact=True),
        'frame-circle-arrow-up': arrow('up'), 'frame-circle-arrow-down': arrow('down'),
        'frame-circle-arrow-to-top': arrow_to_edge('up', compact=True),
        'frame-circle-arrow-to-bottom': arrow_to_edge('down', compact=True),
    }


def tray_glyphs():
    """Optically compensate tray content without changing other contexts."""
    height = COMPACT_HEIGHT*TRAY_GLYPH_SCALE
    def transfer(direction, cx=12):
        return arrow(direction, cx=cx, cy=TRAY_GLYPH_Y, length=height,
                     head=ARROW_HEAD*TRAY_GLYPH_SCALE)
    return {
        'media-task-start': play(cy=TRAY_GLYPH_Y, height=height, optical=False),
        'media-task-pause': pause(cy=TRAY_GLYPH_Y, height=PAUSE_HEIGHT*TRAY_GLYPH_SCALE,
                                 gap=PAUSE_GAP*TRAY_GLYPH_SCALE),
        'media-task-stop': stop(cy=TRAY_GLYPH_Y, size=height),
        'media-task-resume': ring(cy=TRAY_GLYPH_Y, compact=True, height=height),
        'media-task-download': transfer('down'),
        'media-task-upload': transfer('up'),
        'media-task-download-all': transfer('down', 7)+transfer('down', 17),
        'media-task-upload-all': transfer('up', 7)+transfer('up', 17),
    }


def elements(markup):
    return list(ET.fromstring('<g xmlns="http://www.w3.org/2000/svg">'+markup+'</g>'))
