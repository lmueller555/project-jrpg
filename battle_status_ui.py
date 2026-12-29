"""Readable battle-local status strips and a keyboard/pointer inspector."""
from dataclasses import dataclass
import json
import math
from pathlib import Path

import pygame

from combat_statuses import STATUS_DEFINITIONS
from status_icon_art import status_icon, ICON_SIZE
from ui_style import BRASS, FOREST_DARK, FOREST_LIGHT, GOLD, IVORY, MUTED

PRESENTATION_PATH=Path(__file__).resolve().parent/'assets/combat/status_presentation.json'
COLORS={'beneficial':'#9de7b7','harmful':'#ff9c9c'}


def load_status_presentation(path=PRESENTATION_PATH):
    data=json.loads(Path(path).read_text())
    if (data.get('version')!=1 or set(data.get('statuses',{}))!=set(STATUS_DEFINITIONS)):
        raise ValueError('Status presentation must cover every registered status')
    rows=data['statuses']
    if (any(set(row)!={'code','description'} or not row['code'].isalpha()
            or not 2<=len(row['code'])<=4 or not row['description'].strip()
            for row in rows.values()) or len({row['code'] for row in rows.values()})!=len(rows)):
        raise ValueError('Invalid status presentation entries')
    return rows


PRESENTATION=load_status_presentation()


@dataclass(frozen=True)
class DisplayStatus:
    status_id:str
    remaining:int|float
    source_id:str|None=None
    parameters:dict|None=None

    @property
    def label(self):return STATUS_DEFINITIONS[self.status_id].name
    @property
    def polarity(self):return STATUS_DEFINITIONS[self.status_id].polarity
    @property
    def time(self):
        return (f'{math.ceil(self.remaining)}s' if STATUS_DEFINITIONS[self.status_id].duration_unit=='charging_seconds'
                else f'{self.remaining:g}t')
    @property
    def compact_time(self):
        # Only the short HUD chip omits the turn unit. Frozen uses active seconds.
        return self.time.removesuffix('t')

    @property
    def description(self):return PRESENTATION[self.status_id]['description']


def display_statuses(model, actor):
    by_id={s.status_id:DisplayStatus(s.status_id,s.remaining,s.source_id,s.parameters)
           for s in actor.statuses.active()}
    for key,turns in actor.buffs.items():
        if key in STATUS_DEFINITIONS and turns and key not in by_id:
            by_id[key]=DisplayStatus(key,turns)
    legacy=model.enemy_provocations.get(actor.identifier)
    if legacy and legacy['turns'] and 'provoked' not in by_id:
        by_id['provoked']=DisplayStatus('provoked',legacy['turns'],legacy.get('target'))
    if actor.barrier and 'barrier' not in by_id:
        by_id['barrier']=DisplayStatus('barrier',actor.barrier_turns or 1)
    return tuple(by_id[key] for key in STATUS_DEFINITIONS if key in by_id)


class BattleStatusUI:
    def __init__(self,model):
        self.model=model
        self.open=False
        self.actor_index=0
        self.status_index=0
        self.detail_page=0
        self.detail_pages=1
        self.chips=[]
        self.hovered=None
        self.button=pygame.Rect(0,0,0,0)
        self.controls={}
        self.rows={}
        self.detail_bounds=[]

    def _actors(self):return (*self.model.party,*self.model.enemies)

    def _selected(self):
        actors=self._actors()
        self.actor_index %= len(actors)
        actor=actors[self.actor_index]
        statuses=display_statuses(self.model,actor)
        self.status_index=max(0,min(self.status_index,len(statuses)-1))
        return actor,statuses

    def show(self,actor_id=None,status_index=0):
        actors=self._actors()
        if actor_id is not None:
            self.actor_index=next((i for i,a in enumerate(actors) if a.identifier==actor_id),0)
        self.status_index=status_index
        self.detail_page=0
        self.open=True

    def _cycle_actor(self,delta):
        self.actor_index=(self.actor_index+delta)%len(self._actors())
        self.status_index=0
        self.detail_page=0

    def handle(self,event,point,*,enabled=True):
        if not enabled:return False
        if self.open:
            if event.type==pygame.KEYDOWN and not getattr(event,'repeat',False):
                if event.key in (pygame.K_ESCAPE,pygame.K_i):self.open=False
                elif event.key==pygame.K_LEFT:self._cycle_actor(-1)
                elif event.key==pygame.K_RIGHT:self._cycle_actor(1)
                elif event.key in (pygame.K_UP,pygame.K_DOWN):
                    _,statuses=self._selected()
                    if statuses:self.status_index=(self.status_index+(-1 if event.key==pygame.K_UP else 1))%len(statuses)
                    self.detail_page=0
                elif event.key in (pygame.K_PAGEUP,pygame.K_PAGEDOWN):
                    self.detail_page=max(0,min(self.detail_pages-1,self.detail_page+(-1 if event.key==pygame.K_PAGEUP else 1)))
            elif event.type==pygame.MOUSEBUTTONDOWN and event.button==1 and point is not None:
                if self.controls.get('close',pygame.Rect(0,0,0,0)).collidepoint(point):self.open=False
                elif self.controls.get('prev',pygame.Rect(0,0,0,0)).collidepoint(point):self._cycle_actor(-1)
                elif self.controls.get('next',pygame.Rect(0,0,0,0)).collidepoint(point):self._cycle_actor(1)
                elif self.controls.get('detail_prev',pygame.Rect(0,0,0,0)).collidepoint(point):self.detail_page=max(0,self.detail_page-1)
                elif self.controls.get('detail_next',pygame.Rect(0,0,0,0)).collidepoint(point):self.detail_page=min(self.detail_pages-1,self.detail_page+1)
                else:
                    for index,rect in self.rows.items():
                        if rect.collidepoint(point):self.status_index=index;self.detail_page=0;break
            elif event.type==pygame.MOUSEWHEEL:
                _,statuses=self._selected()
                self.status_index=max(0,min(len(statuses)-1,self.status_index-event.y))
                self.detail_page=0
            return True
        if event.type==pygame.KEYDOWN and event.key==pygame.K_i and not getattr(event,'repeat',False):
            if self.hovered is not None:self.show(*self.hovered)
            else:self.show(self.model.ready_actor or 'player')
            return True
        if event.type==pygame.MOUSEBUTTONDOWN and event.button==1 and point is not None:
            if self.button.collidepoint(point):self.show(self.model.ready_actor or 'player');return True
            for rect,actor,index in self.chips:
                if rect.collidepoint(point):self.show(actor,index);return True
        return False

    @staticmethod
    def _icon(painter,x,y,polarity):
        color=COLORS[polarity]
        # Distinct silhouettes: harmful diamond with notch, beneficial plus.
        if polarity=='harmful':
            for a,b in (((x,y-3),(x+3,y)),((x+3,y),(x,y+3)),
                        ((x,y+3),(x-3,y)),((x-3,y),(x,y-3))):painter.line(color,a,b)
            painter.line(color,(x,y-1),(x,y+1))
        else:
            painter.line(color,(x-3,y),(x+3,y),2)
            painter.line(color,(x,y-3),(x,y+3),2)

    def _strip(self,painter,actor,bounds,*,skip=()):
        statuses=display_statuses(self.model,actor)
        candidates=[(i,s) for i,s in enumerate(statuses) if s.status_id not in skip]
        if not candidates:return
        font=painter.font('small',bold=True)
        if bounds.width<20 or bounds.top<34:return
        width=lambda label:max(21,font.size(label)[0]+16)
        visible=[]
        used=0
        for i,s in candidates:
            label=s.compact_time
            size=width(label)
            remaining=len(candidates)-len(visible)-1
            reserve=font.size('+'+str(remaining))[0]+6 if remaining else 0
            if used+size+reserve>bounds.width:break
            visible.append((i,s,label,size));used+=size
        overflow=len(candidates)-len(visible)
        if overflow:used+=font.size('+'+str(overflow))[0]+6
        x=bounds.centerx-used//2
        for i,s,label,size in visible:
            box=pygame.Rect(x,bounds.top,size-1,bounds.height)
            painter.rect(FOREST_DARK,box);painter.rect(COLORS[s.polarity],box,1)
            painter.image(status_icon(s.status_id),
                          pygame.Rect(box.left+2,box.centery-5,*ICON_SIZE))
            painter.text(label,(box.left+14,box.centery),role='small',anchor='midleft',
                         color=IVORY,bold=True)
            self.chips.append((box,actor.identifier,i));x+=size
        if overflow:
            box=pygame.Rect(x,bounds.top,used-(x-(bounds.centerx-used//2)),bounds.height)
            painter.rect(FOREST_DARK,box);painter.rect(BRASS,box,1)
            painter.text('+'+str(overflow),box.center,role='small',anchor='center',color=IVORY,bold=True)
            self.chips.append((box,actor.identifier,candidates[len(visible)][0]))

    def draw_badges(self,painter,scene):
        self.chips=[]
        self.hovered=None
        self.button=pygame.Rect(0,0,0,0)
        if self.model.ended or scene.tutorial_active:return
        h=max(14,painter.font('small').get_linesize()+4)
        active=any(display_statuses(self.model,a) for a in self._actors())
        if not active:return
        for actor in self.model.party:
            if not actor.hp:continue
            col=scene.party_rows[actor.identifier]['column']
            # Existing support and shield badges already display these.
            skip=tuple(actor.buffs)+(('barrier',) if actor.barrier else ())
            self._strip(painter,actor,pygame.Rect(col.left+3,col.top-h-3,col.width-6,h),skip=skip)
        for actor in self.model.enemies:
            if not actor.hp:continue
            row=scene.enemy_rows.get(actor.identifier)
            if row is None:continue
            y=row['atb'].bottom+3
            if y+h>scene.panel_rect.top-3:y=row['name'].top-h-3
            self._strip(painter,actor,pygame.Rect(row['atb'].left,y,row['atb'].width,h),
                        skip=('provoked',) if actor.identifier in self.model.enemy_provocations else ())
        if scene.command_menu=='root' and not scene._notice and scene._target_command is None:
            col=scene.commands_panel
            self.button=pygame.Rect(col.left+3,col.top-h-3,col.width-6,h)
            painter.rect(FOREST_DARK,self.button);painter.rect(BRASS,self.button,1)
            painter.text('Status [I]',self.button.center,role='small',color=GOLD,anchor='center')
        if self.open:return
        pointer=scene._pointer
        if pointer is None:return
        for rect,actor,index in self.chips:
            if rect.collidepoint(pointer):
                statuses=display_statuses(self.model,self.model.combatant(actor))
                if index>=len(statuses):break
                s=statuses[index]
                self.hovered=(actor,index)
                label=f'{s.label} · {s.time} — Inspect [I]'
                w=painter.font('small',bold=True).size(label)[0]+14
                box=pygame.Rect(rect.centerx-w//2,rect.top-h-2,w,h+2).clamp(pygame.Rect(4,33,472,scene.panel_rect.top-35))
                painter.rect(FOREST_DARK,box);painter.rect(BRASS,box,1)
                painter.text(label,box.center,role='small',color=IVORY,anchor='center',bold=True)
                break

    def draw_inspector(self,painter):
        actor,statuses=self._selected()
        painter.veil(165)
        panel=pygame.Rect(18,14,444,292)
        painter.panel(panel)
        small=painter.font('small').get_linesize()
        body=painter.font('body').get_linesize()
        self.controls={'prev':pygame.Rect(29,25,30,24),'next':pygame.Rect(421,25,30,24),
                       'close':pygame.Rect(390,274,61,22)}
        painter.button(self.controls['prev'],'‹')
        painter.button(self.controls['next'],'›')
        painter.button(self.controls['close'],'Close')
        painter.text(actor.name+' · Status effects',(240,27),role='heading',color=GOLD,anchor='midtop',bold=True)
        painter.text(f'{self.actor_index+1}/{len(self._actors())} combatants · {len(statuses)} effects',(240,51),
                     role='small',anchor='midtop',color=MUTED)
        left=pygame.Rect(30,72,168,194);right=pygame.Rect(205,72,245,194)
        painter.rect(FOREST_DARK,left);painter.rect(BRASS,left,1)
        painter.rect(FOREST_DARK,right);painter.rect(BRASS,right,1)
        self.rows={};self.detail_bounds=[];self.detail_pages=1
        if not statuses:
            painter.text('No active effects',left.center,role='small',anchor='center',color=IVORY)
        else:
            row_h=max(19,small+5);capacity=max(1,(left.height-6)//row_h)
            first=(self.status_index//capacity)*capacity
            for index in range(first,min(len(statuses),first+capacity)):
                s=statuses[index]
                rect=pygame.Rect(left.left+3,left.top+3+(index-first)*row_h,left.width-6,row_h-1)
                self.rows[index]=rect
                if index==self.status_index:painter.rect(FOREST_LIGHT,rect);painter.rect(GOLD,rect,1)
                self._icon(painter,rect.left+8,rect.centery,s.polarity)
                text=s.label+' '+s.time
                while painter.font('small').size(text)[0]>rect.width-18 and len(text)>4:text=text[:-2]+'…'
                painter.text(text,(rect.left+15,rect.centery),role='small',anchor='midleft',color=COLORS[s.polarity])
            s=statuses[self.status_index];y=right.top+7
            detail=[(s.label,'body',COLORS[s.polarity],True),
                    (s.polarity.title()+' · '+('charging seconds' if s.time.endswith('s') else 'recipient turns')+' · '+s.time,'small',MUTED,False)]
            if s.source_id:
                source=self.model.combatant(s.source_id)
                detail.append(('Source: '+(source.name if source else s.source_id),'small',IVORY,False))
            if s.status_id=='barrier':detail.append((f'Pool: {actor.barrier} HP','small',IVORY,False))
            if s.parameters and s.parameters.get('element'):detail.append(('Element: '+s.parameters['element'].title(),'small',IVORY,False))
            detail.append((s.description,'small',IVORY,False))
            lines=[]
            for text,role,color,bold in detail:
                for line in painter.wrap(text,right.width-14,role=role,bold=bold):
                    lines.append((line,role,color,bold,painter.font(role,bold=bold).get_linesize()))
                lines.append(('',role,color,bold,3))
            # Paginate the detail itself at large text scales, never clip prose.
            available=right.height-30
            pages=[[]];height=0
            for line in lines:
                if height+line[-1]>available and pages[-1]:pages.append([]);height=0
                pages[-1].append(line);height+=line[-1]
            self.detail_pages=len(pages)
            self.detail_page=min(self.detail_page,self.detail_pages-1)
            painter.clip(right.inflate(-8,-6))
            for line,role,color,bold,height in pages[self.detail_page]:
                if line:self.detail_bounds.append(painter.text(line,(right.left+7,y),role=role,color=color,bold=bold))
                y+=height
            painter.clip()
            if self.detail_pages>1:
                self.controls['detail_prev']=pygame.Rect(right.left+6,right.bottom-23,25,18)
                self.controls['detail_next']=pygame.Rect(right.right-31,right.bottom-23,25,18)
                painter.button(self.controls['detail_prev'],'‹',disabled=self.detail_page==0)
                painter.button(self.controls['detail_next'],'›',disabled=self.detail_page==self.detail_pages-1)
                painter.text(f'{self.detail_page+1}/{self.detail_pages} · PgUp/PgDn',
                    (right.centerx,right.bottom-14),role='small',anchor='center',color=MUTED)
        painter.text('←/→ actor · ↑/↓ effect · I / Esc close',(30,284),role='small',color=MUTED,anchor='midleft')
