"""Lazy native pixel art for the battle status UI."""
from functools import lru_cache
import json
from pathlib import Path

import pygame

from combat_statuses import STATUS_DEFINITIONS

ICON_DIR = Path(__file__).resolve().parent / 'assets/ui/status_icons'
ICON_SIZE = (11, 11)


def load_icon_manifest():
    data = json.loads((ICON_DIR / 'manifest.json').read_text())
    entries = data.get('icons', {})
    if (data.get('version') != 1 or tuple(data.get('pixel_size', ())) != ICON_SIZE
            or set(entries) != set(STATUS_DEFINITIONS)):
        raise ValueError('Status icon manifest must cover every registered status')
    if any(row.get('file') != key + '.png' for key, row in entries.items()):
        raise ValueError('Invalid status icon filename')
    return entries


ICONS = load_icon_manifest()


@lru_cache(maxsize=len(ICONS))
def status_icon(status_id):
    """Load the transparent source once; no display-format dependence."""
    surface = pygame.image.load(str(ICON_DIR / ICONS[status_id]['file']))
    if surface.get_size() != ICON_SIZE or not surface.get_flags() & pygame.SRCALPHA:
        raise ValueError(f'Invalid status icon surface: {status_id}')
    return surface
