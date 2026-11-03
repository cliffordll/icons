"""Shared frame dimensions for the confirmed panel and square families."""

PANEL_SIZES = {
    'window': (19, 17.2),
    'browser': (19, 17.5),
    'tune': (19, 18),
}
SQUARE_SIDE = 17.9212275


def fmt(value):
    return f'{value:.9f}'.rstrip('0').rstrip('.')


def panel_attributes(kind):
    width, height = PANEL_SIZES[kind]
    return {'x': fmt(12-width/2), 'y': fmt(12-height/2),
            'width': fmt(width), 'height': fmt(height), 'rx': '0.6'}


def panel_frame(kind):
    return '<rect '+' '.join(f'{key}="{value}"' for key, value in panel_attributes(kind).items())+'/>'
