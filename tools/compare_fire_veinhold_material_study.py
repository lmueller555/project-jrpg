"""Retain honest reference crops, metric silhouette overlays and actual style comparison."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'assets/source/cinematics/fire_veinhold/environment/main_island/material_study'
OUT = ROOT / 'docs/reviews/fire_veinhold_material_study'
REFERENCE = ROOT / 'assets/source/cinematics/fire_veinhold/environment/main_island/reference/materials_lighting/painted_materials_lighting_pixel_study_R1.png'
ROWS = {'dry_basalt': (134, 270), 'wet_basalt': (280, 419),
        'red_ash': (429, 560), 'crater_ash': (570, 698),
        'hardy_scrub': (710, 825), 'seawater': (839, 958)}


def edge(mask):
    return mask.filter(ImageFilter.MaxFilter(3)).point(lambda v: 255 if v > 0 else 0)


def comparisons(blender, output):
    output.mkdir(parents=True, exist_ok=True)
    manifest_path=ROOT/'assets/story/fire_veinhold_material_study/manifest.json'
    manifest=json.loads(manifest_path.read_text())
    capture_path=output/'game_validation.json';capture=json.loads(capture_path.read_text())
    candidate=json.loads((SOURCE/'scene_config.json').read_text())['candidate_id']
    assert manifest['candidate_id']==capture['candidate_id']==candidate, 'Stale Gallery evidence'
    assert capture['manifest_sha256']==hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    for item in capture['normal'].values():
        assert hashlib.sha256((output/item['game_capture']).read_bytes()).hexdigest()==item['game_capture_sha256']
    masks = output / 'silhouettes'
    subprocess.run([blender, '-b', str(SOURCE / 'material_study.blend'),
                    '--python-exit-code', '1', '--python', str(SOURCE / 'capture_silhouettes.py'),
                    '--', '--output', str(masks)], check=True)
    record = {'candidate_id': candidate,
              'manifest_sha256':hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
              'game_validation_sha256':hashlib.sha256(capture_path.read_bytes()).hexdigest(),
              'blend_sha256':hashlib.sha256((SOURCE/'material_study.blend').read_bytes()).hexdigest(),
              'source_freeze_sha256':manifest['source_freeze_sha256'],
              'reference_sha256': hashlib.sha256(REFERENCE.read_bytes()).hexdigest(),
              'comparisons': [],
              'notes': [
                  'The reference material panels are geological/finish exemplars, not a measured layout of this diagnostic bay.',
                  'Crops retain their source pixels and use exact 2x nearest enlargement; native Gallery captures remain unretouched.',
                  'The red metric guide in the overlays comes from the pinned 100x60m terrace / Z35m contract, not an invented island contour.',
                  'Cyan shows actual modeled volume, including shore rockfall beyond the deck. Red/cyan differences are retained, not scored as a pixel likeness metric.',
                  'Full-island silhouettes remain outside the original study scope; material morphology still requires art comparison.',
              ]}
    with Image.open(REFERENCE) as reference:
        for material, (top, bottom) in ROWS.items():
            for light, (left, right) in [('neutral', (240, 570)), ('moonlit', (581, 910))]:
                crop = reference.crop((left, top, right, bottom))
                native = output / 'game' / f'{material}_{light}.png'
                board = Image.new('RGB', (1620, 692), '#101925')
                draw = ImageDraw.Draw(board)
                draw.text((8, 8), f'{material} / {light}: approved reference crop, exact 2x nearest', fill='white')
                board.paste(crop.resize((crop.width * 2, crop.height * 2), Image.Resampling.NEAREST), (0, 52))
                with Image.open(native) as game:
                    assert game.size == (960, 640)
                    board.paste(game.convert('RGB'), (660, 52))
                draw.text((668, 8), 'Actual native Gallery capture; representative material rig / adapted framing', fill='white')
                filename = f'compare_{material}_{light}.png'
                board.save(output / filename, optimize=True)
                record['comparisons'].append({'file': filename, 'reference_crop_xyxy': [left, top, right, bottom],
                                              'reference_scale': 2, 'game_capture': str(native.relative_to(output)),
                                              'game_scale': 1})
    # Earlier paintings control geological character and world-space light;
    # the newer pixel sheet above controls the surface finish. These are
    # adapted-framing diagnostic comparisons, not whole-island acceptance.
    reference_root=REFERENCE.parents[1]
    contextual=[('shoreline_coast',reference_root/'shoreline_foreland/painted_shoreline_foreland_R1.png',
                 (16,84,744,506),'coast_neutral','Shoreline panel A: geology / terrace35m / thin surf; crop at1x'),
                ('merovar_light',reference_root/'nighttime/merovar_night_establishing_R1.png',
                 None,'merovar_moonlit','Approved eastward night lighting; whole-island geometry outside this study'),
                ('reverse_light',reference_root/'nighttime/ese_reverse_night_establishing_R1.png',
                 None,'reverse_moonlit','Approved reverse night lighting; whole-island geometry outside this study')]
    for name,path,crop,game_name,caption in contextual:
        with Image.open(path) as source:
            reference=source.crop(crop) if crop else source.convert('RGB')
            board=Image.new('RGB',(reference.width+960,max(reference.height,640)+52),'#101925')
            draw=ImageDraw.Draw(board);draw.text((8,8),caption,fill='white')
            draw.text((reference.width+8,8),'Actual native Gallery capture / adapted diagnostic framing',fill='white')
            board.paste(reference,(0,52))
            with Image.open(output/'game'/f'{game_name}.png') as game:board.paste(game.convert('RGB'),(reference.width,52))
            filename='compare_'+name+'.png';board.save(output/filename,optimize=True)
        record['comparisons'].append({'file':filename,'reference_path':str(path.relative_to(ROOT)),
            'reference_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'reference_crop_xyxy':crop,
            'reference_scale':1,'game_capture':f'game/{game_name}.png','game_scale':1,
            'purpose':'Geological/light intent only; pixel materials sheet governs finish.'})
    # Metric reference guides projected through the actual orthographic cameras.
    for name, width, center_y in [('coast_front', 120, 17.5), ('coast_plan', 130, 27.5)]:
        with Image.open(masks / (name + '.png')) as rendered:
            alpha = rendered.getchannel('A')
            actual = alpha.point(lambda value: 255 if value >= 128 else 0)
            rim = Image.eval(actual.filter(ImageFilter.MaxFilter(3)), lambda x: x)
            # Outer boundary only; retains the complete filled mask beside the overlay.
            from PIL import ImageChops
            rim = ImageChops.subtract(rim, actual.filter(ImageFilter.MinFilter(3)))
            board = Image.new('RGB', (960, 692), '#101925')
            board.paste(rendered.convert('RGB').resize((960, 640), Image.Resampling.NEAREST), (0, 52))
            cyan = Image.new('RGB', (480, 320), '#21e8ee')
            overlay = Image.new('RGB', (480, 320), '#101925')
            overlay.paste(cyan, (0, 0), rim)
            d = ImageDraw.Draw(overlay)
            x0, x1 = (0.5 - 50 / width) * 480, (0.5 + 50 / width) * 480
            if name == 'coast_front':
                y0, y1 = (0.5 - (35 - center_y) / (width * 2 / 3)) * 320, (0.5 - (0 - center_y) / (width * 2 / 3)) * 320
                caption = 'Red: pinned 100m width / sea Z0 / terrace Z35; cyan: actual geometry'
            else:
                y0, y1 = (0.5 - (66 - center_y) / (width * 2 / 3)) * 320, (0.5 - (6 - center_y) / (width * 2 / 3)) * 320
                caption = 'Red: pinned 100x60m deck; cyan: actual coast, rockfall and benches'
            d.rectangle((x0, y0, x1, y1), outline='#ff6a66', width=1)
            board.paste(overlay.resize((960, 640), Image.Resampling.NEAREST), (0, 52))
            draw = ImageDraw.Draw(board);draw.text((8, 8), caption, fill='white')
            board.save(output / f'silhouette_overlay_{name}.png', optimize=True)
    # A concrete existing cinematic frame, with the real current study cast beside it.
    ice = ROOT / 'docs/reviews/ice_reaper_scene_awakening/final.png'
    board = Image.new('RGB', (1920, 692), '#101925');draw = ImageDraw.Draw(board)
    with Image.open(ice) as frame: board.paste(frame.convert('RGB'), (0, 52))
    with Image.open(output / 'game/cast_near_moonlit.png') as frame: board.paste(frame.convert('RGB'), (960, 52))
    draw.text((8, 8), 'Pinned actual Ice Reaper cinematic frame, native 960x640; finish reference, different scene/light', fill='white')
    draw.text((968, 8), 'Actual material-study Gallery cast capture, native 960x640', fill='white')
    board.save(output / 'ice_reaper_style_comparison.png', optimize=True)
    record['ice_reaper_frame'] = {'path': str(ice.relative_to(ROOT)), 'sha256': hashlib.sha256(ice.read_bytes()).hexdigest()}
    (output / 'comparison_manifest.json').write_text(json.dumps(record, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser();parser.add_argument('--blender', default='blender');parser.add_argument('--output', type=Path, default=OUT)
    args = parser.parse_args();comparisons(args.blender, args.output)
