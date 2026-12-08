"""Prepare exact nearest production textures from retained authored source images."""
import argparse
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'assets/source/cinematics/fire_veinhold/environment/main_island/material_study'


def prepare(*, check=False):
    config = json.loads((SOURCE / 'scene_config.json').read_text())
    textures = [
        (config['texture_provenance']['authoring_source'], config['texture']['path'],
         config['texture']['packed_color_atlas_size']),
        (config['water_texture']['authoring_source'], config['water_texture']['path'],
         config['water_texture']['production_size']),
    ]
    if 'basalt_texture' in config:
        basalt=config['basalt_texture'];textures.append((basalt['authoring_source'],basalt['path'],basalt['production_size']))
    if 'crest_mask' in config:
        crest=config['crest_mask'];textures.append((crest['authoring_source'],crest['path'],crest['production_size']))
    for authored, target, size in textures:
        with Image.open(SOURCE / authored) as image:
            production = image.convert('RGB').resize(tuple(size), Image.Resampling.NEAREST)
        path = SOURCE / target
        if check:
            with Image.open(path) as actual:
                if actual.size != tuple(size) or actual.convert('RGB').tobytes() != production.tobytes():
                    raise ValueError(f'Stale production texture: {target}; run the local preparation tool before freezing')
        else:
            production.save(path, optimize=True)
    return [target for _, target, _ in textures]


if __name__ == '__main__':
    parser = argparse.ArgumentParser();parser.add_argument('--check', action='store_true')
    args = parser.parse_args();print(json.dumps({'check_only': args.check, 'textures': prepare(check=args.check)}))
