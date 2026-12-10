"""Local temporal diagnostics; these measurements supplement independent visual review.

The retained lossless bank and continuous Gallery MP4 remain the evidence. A low
difference statistic alone is never a likeness or perceptual-motion approval.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / 'assets/story/fire_veinhold_material_study'
OUT = ROOT / 'docs/reviews/fire_veinhold_material_study'


def loop_transition_guard(differences, seam, states=None):
    """Compare a seam with motion or with the same recorded discrete edge."""
    median=float(np.median(differences));smooth_ratio=seam/max(median,1e-9)
    if states is None:
        assert smooth_ratio<3,'Loop boundary needs investigation'
        return {'reference_kind':'smooth_motion','seam_to_median_ratio':smooth_ratio}
    assert len(states)==len(differences)+1,'Loop state samples do not cover every played frame'
    before,after=states[-1],states[0]
    assert before!=after,'State-edge comparison requires a recorded state change'
    edges=[i for i in range(1,len(states)) if states[i-1]==before and states[i]==after]
    assert len(edges)>=2,'Need multiple matching internal state edges to judge the seam'
    values=[float(differences[i-1]) for i in edges];reference=float(np.median(values))
    assert reference>0,'Recorded state edges have no rendered change'
    ratio=seam/reference
    assert .75<=ratio<=1.25,'Loop state transition differs from matching internal transitions'
    return {'reference_kind':'recorded_state_transition','state_before':before,'state_after':after,
            'matching_transition_indices':edges,'matching_transition_deltas':values,
            'seam_to_matching_transition_ratio':ratio}


def analyze(output, chronology=None, *, bank=BANK, segments=None, loop_segments=None, event_state_bindings=None):
    output.mkdir(parents=True,exist_ok=True)
    manifest = json.loads((bank / 'manifest.json').read_text())
    segments = segments or ['neutral', 'moonlit', 'water_loop', 'cast_neutral', 'cast_moonlit']
    loop_segments = ['water_loop'] if loop_segments is None else loop_segments
    import hashlib
    result = {'candidate_id': manifest['candidate_id'],
              'manifest_sha256':hashlib.sha256((bank/'manifest.json').read_bytes()).hexdigest(),
              'source_freeze_sha256':manifest['source_freeze_sha256'], 'fps': 60, 'sequences': {},
              'event_state_bindings':event_state_bindings or {},
              'limits': ['Pixel differences include expected camera and water motion.',
                         'Flash counts flag candidates for inspection, not automatic art judgments.',
                         'Ordered burst sheets use every consecutive source frame; no interpolated pictures.',
                         'Continuous playback and independent visual assessment remain required.']}
    for name in segments:
        case=next(case for case in manifest['cases'] if case['id']==name+'_motion')
        count=round(case['duration']*60)
        names = case['frames'][:count]
        assert len(names)==count
        arrays = []
        for relative in names:
            with Image.open(bank / relative) as frame:
                arrays.append(np.asarray(frame.convert('RGB'), dtype=np.float32) / 255)
        frames = np.stack(arrays)
        differences = np.abs(frames[1:] - frames[:-1]).mean(axis=(1, 2, 3))
        # A bright isolated one-frame excursion whose neighbors nearly agree.
        middle_error = np.abs(frames[1:-1] - (frames[:-2] + frames[2:]) / 2).max(axis=3)
        neighbor_error = np.abs(frames[:-2] - frames[2:]).max(axis=3)
        flashes = ((middle_error > .20) & (neighbor_error < .03)).mean(axis=(1, 2))
        worst = int(np.argmax(differences)) + 1
        report = {'frames_inspected': len(frames), 'adjacent_pairs': len(differences),
                  'mean_absolute_rgb_delta': {'median': float(np.median(differences)),
                                              'maximum': float(np.max(differences)),
                                              'worst_source_index': worst},
                  'isolated_flash_fraction': {'maximum': float(flashes.max()),
                                               'worst_source_index': int(np.argmax(flashes)) + 1}}
        assert len(case['frames'])==count+1, 'Missing inclusive endpoint'
        endpoint_path=bank/case['frames'][count]
        with Image.open(endpoint_path) as image:
            endpoint=np.asarray(image.convert('RGB'),dtype=np.float32)/255
        report['inclusive_endpoint']={'source_frame':case['frames'][count],
            'sha256':hashlib.sha256(endpoint_path.read_bytes()).hexdigest(),
            'mean_delta_from_start':float(np.abs(endpoint-frames[0]).mean()),
            'mean_delta_from_last_played':float(np.abs(endpoint-frames[-1]).mean())}
        if name in loop_segments:
            assert report['inclusive_endpoint']['mean_delta_from_start']<=.5/255, 'Rendered loop endpoint does not close'
            seam = float(np.abs(frames[-1] - frames[0]).mean())
            report['loop_boundary_delta'] = seam
            seam_flashes=[]
            for index in [count-1,0]:
                previous,middle,following=frames[(index-1)%count],frames[index],frames[(index+1)%count]
                excursion=np.abs(middle-(previous+following)/2).max(axis=2)
                agreement=np.abs(previous-following).max(axis=2)
                seam_flashes.append({'source_index':index,'isolated_flash_fraction':float(((excursion>.20)&(agreement<.03)).mean()),
                    'maximum_middle_excursion':float(excursion.max())})
            report['wrapped_seam_triplets']=seam_flashes
            report['loop_to_median_delta_ratio'] = seam / max(float(np.median(differences)), 1e-9)
            report['all_frames_static'] = bool(np.max(differences) == 0)
            assert not report['all_frames_static'], 'Water animation unexpectedly static'
            binding=(event_state_bindings or {}).get(name)
            report['loop_boundary_guard']=loop_transition_guard(differences,seam,binding['states'] if binding else None)
        result['sequences'][name] = report
        # Retain paths/order for every frame, so reviewers can inspect complete
        # chronology rather than only selected good samples. The source bank is
        # already committed; no second full frame bank is necessary.
        report['ordered_source_frames'] = names
        if chronology:
            # Disposable complete chronology supplements the committed lossless
            # bank. No frame is omitted and no intermediate picture is invented.
            import hashlib
            chronology.mkdir(parents=True, exist_ok=True)
            report['chronology_sheets'] = []
            for offset in range(0, count, 12):
                board = Image.new('RGB', (1920, 1038), '#101925')
                draw = ImageDraw.Draw(board)
                for slot, index in enumerate(range(offset, offset + 12)):
                    x, y = slot % 4 * 480, slot // 4 * 346
                    with Image.open(bank / names[index]) as frame:
                        board.paste(frame.convert('RGB'), (x, y + 26))
                    draw.text((x + 5, y + 5), f'{name} {index:04} / {index / 60:.4f}s', fill='white')
                path = chronology / f'{name}_{offset:04}_{offset + 11:04}.png'
                board.save(path, optimize=True)
                report['chronology_sheets'].append({'file': str(path),
                    'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                    'source_indices': [offset, offset + 11]})
        start = max(0, min(count-12, worst - 5))
        bursts = {'worst_delta': list(range(start, start + 12))}
        flash_start = max(0, min(count-12, int(np.argmax(flashes)) - 4))
        bursts['worst_flash'] = list(range(flash_start, flash_start + 12))
        bursts['endpoint'] = list(range(count-11,count+1))
        if name in loop_segments:
            bursts['seam'] = list(range(count-6,count))+list(range(6))
        for kind, indices in bursts.items():
            board = Image.new('RGB', (1920, 1038), '#101925')
            draw = ImageDraw.Draw(board)
            for slot, index in enumerate(indices):
                x, y = (slot % 4) * 480, (slot // 4) * 346
                with Image.open(bank / case['frames'][index]) as frame:
                    board.paste(frame.convert('RGB'), (x, y + 26))
                draw.text((x + 5, y + 5), f'{name} {kind}: frame {index:04} / {index / 60:.4f}s', fill='white')
            board.save(output / f'temporal_{name}_{kind}.png', optimize=True)
    (output / 'temporal_metrics.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser();parser.add_argument('--output', type=Path, default=OUT)
    parser.add_argument('--chronology-dir', type=Path)
    args = parser.parse_args();analyze(args.output, args.chronology_dir)
