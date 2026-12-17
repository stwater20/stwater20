"""Render a Taipei skyline from the contribution grid produced by Platane/snk."""
import random
import re
import xml.etree.ElementTree as ET
from pathlib import Path

PALETTE = [
    ('#255262', '#143747', '#102c39'),
    ('#59a2ad', '#246273', '#103e53'),
    ('#88ced1', '#287586', '#165168'),
    ('#ffb666', '#c86737', '#833e2c'),
    ('#ffda91', '#ec833d', '#984629'),
]


def grid(source):
    root = ET.fromstring(source)
    levels = dict(re.findall(r'\.c\.(c\w+)\{fill:var\(--c([1-4])\)', source))
    days = {}
    for rect in root.findall('.//{*}rect'):
        classes = rect.get('class', '').split()
        if not classes or classes[0] != 'c':
            continue
        col, row = (int(rect.get(axis)) // 16 for axis in ('x', 'y'))
        if not (0 <= col < 54 and 0 <= row < 7) or (col, row) in days:
            raise ValueError('Unexpected contribution grid coordinates')
        days[col, row] = int(levels[classes[1]]) if len(classes) > 1 else 0
    if not 365 <= len(days) <= 372 or not any(days.values()):
        raise ValueError('Missing or empty contribution calendar')
    return days


def tower(col, row, level):
    x, y = 84 + col * 17 - row * 10, 186 + row * 11
    height = (2, 19, 42, 69, 101)[level]
    roof, front, side = PALETTE[level]
    rng = random.Random(row * 100 + col)
    day = ''
    if not level:
        day = 'class="lit" style="--day:#72b7c4;--sunset:#587b88;--night:#255262"'
    parts = [
        f'<g transform="translate({x} {y-height})">',
        f'<path {day} fill="{roof}" d="M0 0h16l-9 10H-9Z"/>',
        f'<path fill="{front}" d="M-9 10H7v{height}H-9Z"/>',
        f'<path fill="{side}" d="M7 10l9 -10v{height}l-9 10Z"/>',
    ]
    for t in range(14, height + 8, 6):
        for u in (-6, -2, 2):
            if rng.random() < .55:
                color = rng.choice(('#ffce82', '#ffedc1', '#84cbd3'))
                parts.append(f'<rect x="{u}" y="{t}" class="lamps" width="2" height="2" fill="{color}"/>')
    return ''.join(parts) + '</g>'


if __name__ == '__main__':
    days = grid(Path('dist/github-contribution-grid-snake.svg').read_text())
    template = Path('scripts/skyline.svg').read_text()
    buildings = '\n'.join(tower(x, y, days[x, y]) for x, y in sorted(days, key=lambda pos: pos[::-1]))
    svg = template.replace('<!-- buildings -->', buildings)
    ET.fromstring(svg)
    if buildings not in svg:
        raise ValueError('Missing skyline placeholder')
    Path('dist/city.svg').write_text(svg)
    print(f'Rendered {len(days)} days, {sum(bool(v) for v in days.values())} active')
