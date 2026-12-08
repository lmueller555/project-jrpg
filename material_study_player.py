"""Isolated, bounded playback of the local Blender material study."""
from collections import OrderedDict
from io import BytesIO
from pathlib import Path
import hashlib
import json
import math
import pygame

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT/'assets/story/fire_veinhold_material_study/manifest.json'

class MaterialStudyPlayer:
    render_size = (960, 640)
    gallery_navigation_keys = (pygame.K_LEFTBRACKET, pygame.K_RIGHTBRACKET)
    def __init__(self, game, *, manifest_path=MANIFEST):
        self.game = game
        self.path = Path(manifest_path).resolve()
        self.root = self.path.parent
        try:
            self.data = json.loads(self.path.read_text())
        except (OSError, ValueError) as error:
            raise ValueError('Cannot read Blender material study manifest') from error
        if (not isinstance(self.data,dict) or self.data.get('version') != 1 or self.data.get('fps') != 60
                or self.data.get('logical_size') != [480,320]
                or self.data.get('presentation_size') != [960,640]
                or not isinstance(self.data.get('files'),dict)
                or not isinstance(self.data.get('cases'), list) or not self.data['cases']):
            raise ValueError('Invalid Blender material study manifest')
        self.cases = self.data['cases']; self._bounds = []; total = 0.
        for case in self.cases:
            duration = case.get('duration')
            if (not isinstance(case.get('id'),str) or type(duration) not in (int,float)
                    or not math.isfinite(duration) or duration <= 0
                    or not isinstance(case.get('frames'),list) or not case['frames']):
                raise ValueError('Invalid material study case')
            if len(case['frames']) not in (1, round(duration*60)+1):
                raise ValueError('Study needs inclusive 60 Hz endpoint samples')
            if case.get('reduced_frame') not in case['frames']:
                raise ValueError('Missing Reduced Motion study frame')
            for name in case['frames']:
                self._confined(name)
                record=self.data.get('files',{}).get(name)
                if not isinstance(record,dict) or not isinstance(record.get('sha256'),str):
                    raise ValueError('Unpinned material study frame')
            total += duration; self._bounds.append(total)
        if len({c['id'] for c in self.cases}) != len(self.cases):
            raise ValueError('Duplicate material study case')
        self.duration = total
        self.cache_limit = 16; self._cache = OrderedDict()
        self.peak_cache_frames = 0; self.reset()

    def _confined(self, name):
        if not isinstance(name,str) or not name or Path(name).is_absolute():
            raise ValueError('Invalid material study path')
        path=(self.root/name).resolve()
        if not path.is_relative_to(self.root):raise ValueError('Material study path escapes artwork')
        return path

    @property
    def reduced_motion(self):
        return bool(getattr(getattr(self.game,'audio',None),'reduced_motion',False))

    def reset(self):
        self._cache.clear();self.active=False;self.paused=False;self.focused=True
        self.elapsed=0.;self.finished_reason=None;self._on_finish=None

    def start(self,on_finish=None):
        self.reset();self._frame(self.state_at(0)['frame'])
        self.active=True;self._on_finish=on_finish
        self.focused=bool(getattr(self.game,'_music_focused',True))

    def state_at(self,seconds):
        if type(seconds) not in (int,float) or not math.isfinite(seconds) or seconds<0:
            raise ValueError('Invalid material study clock')
        seconds=min(seconds,self.duration);start=0.
        for index,(case,end) in enumerate(zip(self.cases,self._bounds)):
            if seconds<end or index==len(self.cases)-1:
                local=min(case['duration'],max(0.,seconds-start))
                sample=min(len(case['frames'])-1,int(local*60+1e-7))
                frame=case['reduced_frame'] if self.reduced_motion else case['frames'][sample]
                return {'case':case['id'],'label':case['label'],'index':index,'frame':frame,'local_time':local}
            start=end
        raise ValueError('Missing study case')

    def _frame(self,name):
        if name in self._cache:
            self._cache.move_to_end(name);return self._cache[name]
        path=self._confined(name)
        try:
            data=path.read_bytes()
            if hashlib.sha256(data).hexdigest()!=self.data['files'][name]['sha256']:
                raise ValueError('Study frame checksum mismatch')
            image=pygame.image.load(BytesIO(data),path.name).convert()
            if image.get_size()!=(480,320):raise ValueError('Study frame dimensions changed')
            # Evict before insertion: decoded cache never exceeds its declared bound.
            while len(self._cache)>=self.cache_limit:self._cache.popitem(last=False)
            self._cache[name]=image
            self.peak_cache_frames=max(self.peak_cache_frames,len(self._cache))
            return image
        except (OSError, pygame.error) as error:
            raise ValueError(f'Cannot load Blender study frame: {name}') from error

    def render_frame(self,seconds=None):
        state=self.state_at(self.elapsed if seconds is None else seconds)
        return pygame.transform.scale(self._frame(state['frame']),self.render_size)

    def _finish(self,reason):
        if not self.active:return
        callback=self._on_finish;self._on_finish=None;self.active=False
        self.paused=False;self.finished_reason=reason;self._cache.clear()
        if callback:callback()

    def skip(self):self._finish('skipped')

    def update(self,seconds):
        if (not self.active or self.paused or not self.focused
                or not getattr(self.game,'_music_focused',True)):return
        if type(seconds) not in (int,float) or not math.isfinite(seconds) or seconds<0:return
        self.elapsed=min(self.duration,self.elapsed+seconds)
        if self.elapsed>=self.duration:self._finish('completed')

    def handle_event(self,event):
        if not self.active:return
        if event.type==pygame.WINDOWFOCUSLOST:self.focused=False
        elif event.type==pygame.WINDOWFOCUSGAINED:self.focused=True
        elif event.type==pygame.KEYDOWN and not getattr(event,'repeat',False):
            if event.key in (pygame.K_p,pygame.K_ESCAPE):self.paused=not self.paused
            elif event.key in (pygame.K_LEFTBRACKET,pygame.K_RIGHTBRACKET):
                current=self.state_at(self.elapsed)['index']
                target=max(0,min(len(self.cases)-1,current+(-1 if event.key==pygame.K_LEFTBRACKET else 1)))
                self.elapsed=0. if target==0 else self._bounds[target-1]

    def draw(self,canvas,ui_surface):
        state=self.state_at(self.elapsed)
        frame=self.render_frame()
        pygame.transform.scale(frame,(480,320),canvas)
        # Embedded Gallery space may be fractional after reserving its toolbar.
        # Keep scenery pixels integer-sized and center the picture within it.
        ui_surface.fill('#101925')
        factor=min(ui_surface.get_width()//480,ui_surface.get_height()//320)
        self.picture_rect=None
        if factor:
            picture=frame if factor==2 else canvas if factor==1 else pygame.transform.scale(canvas,(480*factor,320*factor))
            self.picture_rect=picture.get_rect(center=ui_surface.get_rect().center)
            ui_surface.blit(picture,self.picture_rect)
        painter=self.game.ui.painter(ui_surface)
        if not factor:
            painter.text('Enlarge the window to view this study.',(240,160),role='label',color='#e7dbba',anchor='center')
        painter.rect('#111c29',pygame.Rect(4,4,472,19))
        label=f'{state["index"]+1}/{len(self.cases)} · {state["label"]}'
        if self.reduced_motion:label+=' · Reduced Motion'
        painter.text(label,(9,8),role='small',color='#e7dbba')
        painter.text('[ / ] · Study    P · Pause    Esc · Gallery',(9,307),role='small',color='#e7dbba')
        painter.text(self.data.get('candidate_id','study'),(472,307),role='small',color='#e7dbba',anchor='topright')
        if self.paused or not self.focused:
            painter.text('Paused',(240,160),role='label',color='#e7dbba',anchor='center')
