"""Exercise continuous actual Gallery playback against a wall clock, locally.

This checks timing/lifecycle; it is not a claim that software judged perceptual
motion quality. The separate capture tool retains the full60FPS review movie.
"""
import os
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
import argparse
import hashlib
import json
import statistics
from pathlib import Path
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pygame
from main import Game


def play(output):
    result = {'route': 'Title → Gallery → Fire Veinhold — Materials & Lighting Study',
              'wall_clock_playback': True, 'sequences': [],
              'limit': 'Timing and liveness check; independent visual review remains required.'}
    draw_times=[]
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        parent = Game(window_size=(960, 720), fullscreen=False,
                      save_path=temp / 'journey.json', settings_path=temp / 'settings.json')
        signature = parent._progress_signature()
        before_files = {p.name: p.read_bytes() for p in temp.iterdir() if p.is_file()}
        try:
            assert parent.open_gallery()
            assert parent.launch_gallery_scene('fire_veinhold_material_study'), parent.gallery.error
            session = parent.gallery_session
            parent.window = pygame.display.set_mode((960, 640 + session.viewport_rect.top))
            session._layout()
            scene = session.game.cinematic
            result['candidate_id'] = scene.data['candidate_id']
            result['manifest_sha256'] = hashlib.sha256(scene.path.read_bytes()).hexdigest()
            for start, case in zip([0.] + scene._bounds[:-1], scene.cases):
                if len(case['frames']) == 1:
                    continue
                scene.elapsed = start
                samples = []
                origin = previous = time.perf_counter()
                for index in range(round(case['duration'] * 60) + 1):
                    deadline = origin + index / 60
                    delay = deadline - time.perf_counter()
                    if delay > 0:
                        time.sleep(delay)
                    now = time.perf_counter()
                    # Hold just before the boundary; next case is measured alone.
                    remaining = max(0., start + case['duration'] - .000001 - scene.elapsed)
                    parent.update(min(now - previous, remaining), (0, 0), False)
                    previous = now
                    draw_start=time.perf_counter()
                    parent.draw()
                    draw_times.append(time.perf_counter()-draw_start)
                    state = scene.state_at(scene.elapsed)
                    samples.append({'wall_seconds': now - origin,
                                    'player_local_seconds': state['local_time'],
                                    'source_frame': state['frame']})
                elapsed = time.perf_counter() - origin
                error = max(abs(s['wall_seconds'] - s['player_local_seconds']) for s in samples)
                assert error < .10, 'Player clock diverged from wall time'
                assert scene.active and parent.gallery_session is session
                result['sequences'].append({'case': case['id'], 'duration_seconds': case['duration'],
                                            'wall_seconds': elapsed, 'max_clock_error_seconds': error,
                                            'samples': samples})
            result['peak_cache_frames'] = scene.peak_cache_frames
            assert scene.peak_cache_frames <= 16
            parent.update(.01, (0, 0), False)
            parent.update(.01, (0, 0), False)
            assert parent.gallery_session is None and parent.on_gallery
            assert parent._progress_signature() == signature
            assert {p.name: p.read_bytes() for p in temp.iterdir() if p.is_file()} == before_files
            result.update(pass_check=True, natural_gallery_return=True, persistent_state_unchanged=True)
        finally:
            if parent.gallery_session:
                parent.gallery_session.close()
            parent.music.stop()
            parent.opening_audio.reset()
            parent.regional_audio.reset()
            pygame.quit()
    p95=sorted(draw_times)[int(.95*(len(draw_times)-1))]*1000
    result['draw_timing']={'samples':len(draw_times),'median_ms':statistics.median(draw_times)*1000,
        'p95_ms':p95,'maximum_ms':max(draw_times)*1000,'target_frame_budget_ms':1000/60,
        'p95_within_target':p95<=1000/60,'encoding_during_measurement':False}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'sequences'}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path,
                        default=ROOT / 'docs/reviews/fire_veinhold_material_study/wall_clock_validation.json')
    play(parser.parse_args().output)
