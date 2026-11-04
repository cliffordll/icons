"""Refresh the standalone gallery's embedded icon list from manifest.json."""

import json
from pathlib import Path
from PIL import Image


def main():
    root = Path(__file__).resolve().parents[1]
    manifest_path = root / 'manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    icons = manifest['icons']
    for entry in icons:
        with Image.open(root / entry['source']) as source:
            alpha = source.convert('RGBA').getchannel('A')
            bounds = alpha.getbbox()
        entry['graphic_size'] = ([round((bounds[2] - bounds[0]) / 16, 1),
                                  round((bounds[3] - bounds[1]) / 16, 1)]
                                 if bounds else None)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n',
                             encoding='utf-8')
    icons.sort(key=lambda entry: (entry['category'], Path(entry['source']).name))
    path = root / 'gallery.html'
    content = path.read_text(encoding='utf-8')
    before, rest = content.split('const icons=', 1)
    _, after = rest.split(';function render()', 1)
    path.write_text(before + 'const icons=' + json.dumps(icons, ensure_ascii=False,
                    separators=(',', ':')) + ';function render()' + after, encoding='utf-8')
    print(f'Updated gallery with {len(icons)} icons.')


if __name__ == '__main__':
    main()
