"""Capture the actual isolated Gallery route locally; Blender is not required."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT','1')
from pathlib import Path
import argparse
import hashlib
import json
import statistics
import subprocess
import sys
import tempfile
import time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import pygame
from PIL import Image,ImageDraw
from main import Game

OUT=ROOT/'docs/reviews/fire_veinhold_material_study'
def sha(data):return hashlib.sha256(data).hexdigest()
def capture(output=OUT,video=True,*,entry_id='fire_veinhold_material_study'):
    output.mkdir(parents=True,exist_ok=True);native=output/'game';native.mkdir(exist_ok=True)
    report={'route':'Title → Gallery → '+entry_id,'candidate_id':None,'logical_size':[480,320],'picture_size':[960,640],'fps':60,'normal':{},'reduced_motion':{},'draw_seconds':[]}
    with tempfile.TemporaryDirectory(prefix='jrpg-material-gallery-') as temp:
        temp=Path(temp);parent=Game(window_size=(960,720),fullscreen=False,save_path=temp/'journey.json',settings_path=temp/'settings.json')
        parent.audio.music_volume=0;parent.audio.effects_volume=0;parent._music_focused=True
        signature=parent._progress_signature();initial={p.name:p.read_bytes() for p in temp.iterdir() if p.is_file()}
        assert parent.open_gallery();assert parent.launch_gallery_scene(entry_id),parent.gallery.error
        session=parent.gallery_session;top=session.viewport_rect.top
        parent.window=pygame.display.set_mode((960,640+top));session._layout()
        scene=session.game.cinematic;scene.focused=True;session.game._music_focused=True
        report['ui_text_scale']=float(getattr(session.game.audio,'text_scale',1.))
        assert report['ui_text_scale']==1.,'Evidence capture uses canonical UI text scale'
        assert session.game.ui_surface.get_size()==(960,640)
        report['candidate_id']=scene.data['candidate_id'];report['manifest_sha256']=sha(scene.path.read_bytes());assert 'PROVISIONAL' not in report['candidate_id']
        original=scene.render_frame;picture={}
        def tapped(*a,**kw):
            value=original(*a,**kw);picture['frame']=value;picture['calls']=picture.get('calls',0)+1;return value
        scene.render_frame=tapped
        starts=[0.]+scene._bounds[:-1]
        encoder=None
        if video:
            encoder=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','960x640','-r','60','-i','-','-an','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv444p',str(output/'gallery_motion.mp4')],stdin=subprocess.PIPE)
        try:
            for start,case in zip(starts,scene.cases):
                scene.elapsed=start;picture.clear();parent.draw();assert picture.get('calls')==1
                raw=pygame.image.tobytes(picture['frame'],'RGB')
                image=Image.frombytes('RGB',(960,640),pygame.image.tobytes(session.game.ui_surface,'RGB'))
                image.save(native/(case['id']+'.png'),optimize=True)
                report['normal'][case['id']]={'source_frame':scene.state_at(start)['frame'],'production_picture_sha256':sha(raw),'game_capture':str((native/(case['id']+'.png')).relative_to(output)),'game_capture_sha256':sha((native/(case['id']+'.png')).read_bytes())}
                if len(case['frames'])==1:continue
                for index in range(round(case['duration']*60)):
                    # The Gallery player selects frames using its real deterministic clock.
                    assert abs(scene.elapsed-(start+index/60))<1e-6
                    picture.clear();before=time.perf_counter();parent.draw();elapsed=time.perf_counter()-before
                    assert picture.get('calls')==1;report['draw_seconds'].append(elapsed)
                    if encoder:encoder.stdin.write(pygame.image.tobytes(session.game.ui_surface,'RGB'))
                    if index+1<round(case['duration']*60):parent.update(1/60,(0,0),False)
            if encoder:
                encoder.stdin.close();assert encoder.wait()==0
                report['motion_video']={'file':'gallery_motion.mp4','sha256':sha((output/'gallery_motion.mp4').read_bytes()),
                    'frames':sum(round(case['duration']*60) for case in scene.cases if len(case['frames'])>1)}
            report['peak_cache_frames']=scene.peak_cache_frames
            assert report['peak_cache_frames']<=16
            session.game.audio.reduced_motion=True
            for start,case in zip(starts,scene.cases):
                if len(case['frames'])==1:continue
                hashes=set();frame_names=set();captures=[]
                for index in range(round(case['duration']*60)):
                    if index==0:scene.elapsed=start
                    assert abs(scene.elapsed-(start+index/60))<1e-6
                    picture.clear();parent.draw()
                    hashes.add(sha(pygame.image.tobytes(picture['frame'],'RGB')));frame_names.add(scene.state_at(scene.elapsed)['frame'])
                    if index in (0,round(case['duration']*30),round(case['duration']*60)-1):
                        folder=output/'reduced_motion';folder.mkdir(exist_ok=True)
                        path=folder/f'{case["id"]}_{index:04}.png'
                        pygame.image.save(session.game.ui_surface,str(path));captures.append(str(path.relative_to(output)))
                    if index+1<round(case['duration']*60):parent.update(1/60,(0,0),False)
                assert len(hashes)==len(frame_names)==1
                report['reduced_motion'][case['id']]={'unique_production_pictures':1,'unique_source_frames':1,'source_frame':next(iter(frame_names)),'production_picture_sha256':next(iter(hashes)),'samples':round(case['duration']*60),'captures':captures,'capture_sha256':{name:sha((output/name).read_bytes()) for name in captures}}
            # Also inspect the ordinary outer window, where its Gallery toolbar
            # leaves a fractional embedded viewport. Artwork must letterbox at1x.
            session.game.audio.reduced_motion=False
            parent.window=pygame.display.set_mode((960,640));session._layout()
            scene.elapsed=0.;parent.draw()
            rect=scene.picture_rect
            assert rect is not None and rect.size==(480,320)
            actual=session.game.ui_surface.subsurface(rect)
            expected=pygame.transform.scale(picture['frame'],(480,320))
            assert pygame.image.tobytes(actual,'RGB')==pygame.image.tobytes(expected,'RGB')
            pygame.image.save(parent.window,str(output/'ordinary_window_960x640.png'))
            unused,size,origin=session.game._ensure_ui_surface()
            outer=rect.move(origin[0]+session.viewport_rect.x,origin[1]+session.viewport_rect.y)
            source_name=scene.state_at(0.)['frame']
            report['ordinary_window']={'window_size':[960,640],'embedded_surface_size':list(session.game.ui_surface.get_size()),
                'viewport_rect':list(session.viewport_rect),'picture_rect':list(rect),'window_picture_rect':list(outer),
                'source_frame':source_name,'source_file_sha256':scene.data['files'][source_name]['sha256'],
                'integer_picture_scale':1,'exact_source_rgb_preserved':True,
                'capture':'ordinary_window_960x640.png','capture_sha256':sha((output/'ordinary_window_960x640.png').read_bytes())}
            # Exercise the authored natural completion and real Gallery restoration.
            scene.elapsed=scene.duration-.001;parent.update(.01,(0,0),False);parent.update(.01,(0,0),False)
            assert parent.gallery_session is None and parent.on_gallery
            assert parent._progress_signature()==signature
            assert {p.name:p.read_bytes() for p in temp.iterdir() if p.is_file()}==initial
            report['parent_progress_restored']=True;report['save_settings_bytes_unchanged']=True;report['natural_gallery_return']=True
        finally:
            if encoder and encoder.poll() is None:encoder.kill();encoder.wait()
            if parent.gallery_session is not None:parent.gallery_session.close()
            parent.music.stop();parent.opening_audio.reset();parent.regional_audio.reset();pygame.quit()
    times=report.pop('draw_seconds');report['draw_timing']={'samples':len(times),'median_ms':statistics.median(times)*1000,'p95_ms':sorted(times)[int(.95*(len(times)-1))]*1000,'maximum_ms':max(times)*1000}
    report['draw_timing']['target_frame_budget_ms']=1000/60
    report['draw_timing']['p95_within_target']=report['draw_timing']['p95_ms']<=1000/60
    paths=sorted(native.glob('*.png'));board=Image.new('RGB',(1920,350*((len(paths)+3)//4)),(18,25,35));draw=ImageDraw.Draw(board)
    for i,path in enumerate(paths):
        with Image.open(path) as im:board.paste(im.resize((480,320),Image.Resampling.NEAREST),(i%4*480,i//4*350))
        draw.text((i%4*480+5,i//4*350+323),path.stem,fill=(225,218,197))
    board.save(output/'gallery_contact_sheet.png',optimize=True)
    (output/'game_validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ['normal','reduced_motion']},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=OUT);p.add_argument('--no-video',action='store_true');a=p.parse_args();capture(a.output,not a.no_video)
