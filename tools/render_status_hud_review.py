"""Render the approved Option B review scenario through the production battle scene.

These seeded stress fixtures deliberately apply statuses not all obtainable
from current abilities. They do not change the game, campaign or save.
"""
import argparse
import os
from pathlib import Path
import random
import sys
from types import SimpleNamespace

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame

from audio_settings import AudioSettings
from battle_model import BattleModel
from battle_scene import BattleScene
from battle_status_ui import display_statuses
from character_attributes import CharacterAttributes
from inventory import Inventory
from leveling import raw_character_stats
from ui_style import UIStyle

BUFFS = ('haste','regen','refresh','fortune','precision','resilient')
DEBUFFS = ('poison','silence','wither','curse','aether_leak')


def scenario(*, group=False):
    game=SimpleNamespace(window=pygame.display.set_mode((480,320)),
        ui_surface=pygame.Surface((1440,960)),audio=AudioSettings(),
        to_canvas=lambda p:p,inventory=Inventory.new_journey())
    game.audio.set_effects(0)
    game.ui=UIStyle(game)
    party=[]
    for cid,identifier,name,hp,mp in (
            ('caelan','player','Caelan',.41,.60),('mira','mira','Mira',.83,.75),
            ('lucan','lucan','Lucan',.68,.81)):
        stats={key:round(v) for key,v in raw_character_stats(cid,4).items()}
        party.append(dict(identifier=identifier,name=name,attributes=stats,
                          hp=round(hp*stats['hp']),mp=round(mp*stats['mp']),
                          attack='bolt_shot' if cid=='mira' else 'attack'))
    options=dict(weapon_equipped=True,learned_abilities=('aether_edge','aqua_edge'),
                 party_members=party,party_levels={a['identifier']:4 for a in party},
                 rng=random.Random(4))
    if group:
        options.pop('party_levels')
        model=BattleModel.from_bestiary_group(CharacterAttributes(),[
            {'enemy_id':'cave_bat','level':3},{'enemy_id':'cave_bat','level':3},
            {'enemy_id':'lithrusk','level':3},{'enemy_id':'veylume','level':4}],**options)
    else:
        model=BattleModel.from_bestiary(CharacterAttributes(),'veylume',4,**options)
    for key,duration in [('haste',3),('regen',2),('refresh',3),('fortune',2),('precision',4),
                         ('resilient',3),('poison',3),('silence',1),('wither',2),('curse',2),('aether_leak',3)]:
        model.apply_status('player',key,duration=duration)
    for key,duration in [('frozen',13),('regen',2),('weakened',2)]:
        model.apply_status('mira',key,duration=duration)
    for key,duration in [('slow',2),('shield_mastery',3),('sundered',2),('keen_edge',2)]:
        model.apply_status('lucan',key,duration=duration)
    if group:
        for actor in model.enemies:
            for key in BUFFS+DEBUFFS:model.apply_status(actor.identifier,key)
    else:
        for key,duration in [('poison',2),('sundered',3)]:
            model.apply_status('enemy',key,duration=duration)
        model._enemy_states['enemy'].prepared_action='veylume_veinflash'
        model._enemy_states['enemy'].telegraphed_target='player'
    model.player.atb=1
    model.party[1].atb=.40
    model.party[2].atb=.73
    model.enemy.atb=.67
    model.phase='ready';model._active_actor='player';model.events.clear()
    return game,model,BattleScene(game,model,battlefield='cave_depths'),pygame.Surface((480,320))


def render(destination):
    destination.mkdir(parents=True,exist_ok=True)
    pygame.init()
    try:
        for group in (False,True):
            game,model,scene,canvas=scenario(group=group)
            for size,scale in (((1440,960),1.),((960,640),1.25),((480,320),1.5)):
                for reduced in (False,True):
                    game.audio.set_text_scale(scale)
                    game.audio.set_reduced_motion(reduced)
                    game.ui_surface=pygame.Surface(size)
                    scene.status_ui.open=False
                    scene.draw(canvas,game.ui_surface)
                    tag=f'{"group" if group else "single"}-{size[0]}-{round(scale*100)}-{"reduced" if reduced else "normal"}'
                    pygame.image.save(game.ui_surface,str(destination/(tag+'.png')))
                    index=next(i for i,s in enumerate(display_statuses(model,model.player)) if s.status_id=='silence')
                    scene.status_ui.show('player',index)
                    scene.draw(canvas,game.ui_surface)
                    pygame.image.save(game.ui_surface,str(destination/(tag+'-inspector.png')))
        print(f'Rendered 24 live-review frames into {destination}')
    finally:pygame.quit()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    render(parser.parse_args().output)
