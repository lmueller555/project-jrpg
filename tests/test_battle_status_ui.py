"""Character status columns, resource readability and rendered gauges."""
import os
import random
from types import SimpleNamespace
import unittest
from unittest.mock import patch

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'

import pygame

from audio_settings import AudioSettings
from battle_model import BattleModel
from battle_scene import BattleScene
from character_attributes import CharacterAttributes
from inventory import Inventory
from ui_style import FOREST_DARK, GOLD, Painter, UIStyle


class EmptySprites:
    def __init__(self):
        self.image = pygame.Surface((48, 48), pygame.SRCALPHA)

    def frame(self, actor, state, elapsed_ms):
        return self.image, (24, 42)


class BattleStatusUITests(unittest.TestCase):
    def setUp(self):
        pygame.display.init()
        pygame.font.init()
        self.game = SimpleNamespace(window=pygame.display.set_mode((480, 320)),
                                    ui_surface=pygame.Surface((480, 320)),
                                    audio=AudioSettings(), attributes=CharacterAttributes(),
                                    inventory=Inventory())
        self.game.audio.set_effects(0)
        self.game.ui = UIStyle(self.game)
        self.canvas = pygame.Surface((480, 320))
        self.make_scene()

    def tearDown(self):
        pygame.quit()

    def make_scene(self):
        self.model = BattleModel(self.game.attributes, ['aether_dart'], rng=random.Random(4))
        self.scene = BattleScene(self.game, self.model, sprites=EmptySprites())
        self.draw()

    def draw(self):
        self.scene.draw(self.canvas, self.game.ui_surface)

    def row(self, rect):
        painter = self.game.ui.painter(self.game.ui_surface)
        return [self.game.ui_surface.get_at(painter.point((x, rect.centery)))[:3]
                for x in range(rect.left+1, rect.right-1)]

    def text_bounds(self):
        records = []
        original = Painter.text

        def capture(painter, text, *args, **kwargs):
            bounds = original(painter, text, *args, **kwargs)
            records.append((str(text), bounds))
            return bounds

        with patch.object(Painter, 'text', capture):
            self.draw()
        return records

    def test_health_color_changes_at_half_and_quarter_health(self):
        # 140 HP makes both threshold boundaries exact whole numbers.
        groups = {'green': [], 'yellow': [], 'red': []}
        for hp, group in ((140, 'green'), (71, 'green'), (70, 'yellow'),
                          (36, 'yellow'), (35, 'red'), (1, 'red')):
            with self.subTest(hp=hp):
                self.model.player.hp = hp
                self.draw()
                row = self.row(self.scene.hp_rect)
                color = row[0]
                red, green, blue = color
                if group == 'green':
                    self.assertGreater(green, red)
                    self.assertGreater(green, blue)
                elif group == 'yellow':
                    self.assertGreater(red, blue)
                    self.assertGreater(green, blue)
                else:
                    self.assertGreater(red, green)
                    self.assertGreater(red, blue)
                groups[group].append(color)
                self.assertLessEqual(abs(row.count(color)-len(row)*hp/140), 1)
        for colors in groups.values():
            self.assertEqual(len(set(colors)), 1)
        self.assertEqual(len({colors[0] for colors in groups.values()}), 3)

    def test_mana_is_blue_and_resource_bars_empty_at_zero(self):
        self.model.player.mp = 15
        self.draw()
        row = self.row(self.scene.mp_rect)
        blue = row[0]
        self.assertGreater(blue[2], blue[0])
        self.assertGreater(blue[2], blue[1])
        self.assertLessEqual(abs(row.count(blue)-len(row)/2), 1)

        self.model.player.hp = self.model.player.mp = 0
        self.draw()
        dark = pygame.Color(FOREST_DARK)[:3]
        self.assertEqual(set(self.row(self.scene.hp_rect)), {dark})
        self.assertEqual(set(self.row(self.scene.mp_rect)), {dark})

        # A zero MP capacity is a valid character profile, too.
        self.model.player.attributes['mp'] = 0
        self.draw()
        self.assertEqual(set(self.row(self.scene.mp_rect)), {dark})

    def test_compact_atb_stays_yellow_while_charging_and_ready(self):
        for fraction in (.25, .75, 1):
            with self.subTest(fraction=fraction):
                if fraction == 1:
                    self.scene.update(20)
                    self.assertEqual(self.model.phase, 'ready')
                self.model.player.atb = fraction
                self.draw()
                row = self.row(self.scene.atb_rect)
                yellow = pygame.Color(GOLD)[:3]
                self.assertLessEqual(abs(row.count(yellow)-len(row)*fraction), 1)
                self.assertLessEqual(self.scene.atb_rect.width, 64)
                self.assertLessEqual(self.scene.atb_rect.height, 8)
                self.assertLessEqual(self.scene.name_rect.right, self.scene.atb_rect.left)
                self.assertLessEqual(abs(self.scene.atb_rect.centery-self.scene.name_rect.centery), 1)
                self.assertLessEqual(self.scene.atb_rect.bottom,
                                     self.scene.party_rows['player']['hp_text'].top)

    def test_atb_status_colors_frozen_particles_and_reduced_motion(self):
        self.model.player.atb=.5
        self.model.apply_status('player','haste');self.draw()
        self.assertIn(pygame.Color('#ef5350')[:3],self.row(self.scene.atb_rect))
        self.model.apply_status('player','slow');self.draw()
        self.assertIn(pygame.Color(GOLD)[:3],self.row(self.scene.atb_rect))
        self.model.apply_status('player','slow');self.draw()
        self.assertIn(pygame.Color('#5da9e9')[:3],self.row(self.scene.atb_rect))
        self.model.apply_status('player','frozen')
        self.model.apply_status('enemy','frozen')
        self.draw()
        self.assertIn(pygame.Color('#f8fbff')[:3],self.row(self.scene.atb_rect))
        painter=self.game.ui.painter(self.game.ui_surface)
        rect=self.scene.atb_rect
        def pixels():
            return tuple(self.game.ui_surface.get_at(painter.point((x,y)))[:3]
                         for x in range(rect.left,rect.right)
                         for y in range(rect.top,rect.bottom))
        first=pixels()
        self.scene.update(.25);self.draw()
        self.assertNotEqual(first,pixels())
        self.game.audio.set_reduced_motion(True);self.draw()
        reduced=pixels()
        self.scene.update(.25);self.draw()
        self.assertEqual(reduced,pixels())

    def test_single_character_column_keeps_status_above_gear_and_commands_on_right(self):
        for learned in ((), ('aether_dart',)):
            self.model = BattleModel(self.game.attributes, learned, rng=random.Random(4))
            self.scene = BattleScene(self.game, self.model, sprites=EmptySprites())
            self.scene.update(20)
            for size in ((480, 320), (960, 640)):
                self.game.window = pygame.display.set_mode(size)
                self.game.ui_surface = pygame.Surface(size)
                self.game.audio.set_text_scale(1.0)
                with self.subTest(learned=learned, size=size):
                    records = self.text_bounds()
                    labels = [text for text, _ in records]
                    self.assertTrue(self.canvas.get_rect().contains(self.scene.panel_rect))
                    row = self.scene.party_rows['player']
                    self.assertEqual(set(self.scene.party_rows), {'player'})
                    self.assertLessEqual(row['column'].right, self.scene.commands_panel.left)
                    self.assertLessEqual(row['row'].bottom, row['interactable'].top)
                    self.assertGreater(row['interactable'].height, row['row'].height)
                    self.assertTrue(row['interactable'].contains(self.scene.gear.rect))
                    self.assertGreaterEqual(self.scene.gear.rect.width, 48)
                    self.assertEqual(self.scene.gear.rect.width, self.scene.gear.rect.height)
                    self.assertNotIn('ATB', labels)
                    for heading in ('HP ', 'MP '):
                        matching = [rect for text, rect in records if text.startswith(heading)]
                        self.assertEqual(len(matching), 1, heading)
                        self.assertTrue(row['row'].contains(matching[0]))
                    self.assertNotIn('NAME', labels)
                    self.assertEqual(labels.count('Caelan'), 1)
                    self.assertFalse(any('ally' in text.lower() or text.upper() in ('BARRIER', 'LIMIT')
                                         for text in labels))
                    actions = self.scene._command_actions()
                    self.assertEqual(len(actions), 6 if learned else 5)
                    reached = set()
                    for _ in actions:
                        selected = actions[self.scene.selected]
                        self.assertIn(selected, self.scene.command_rects)
                        self.assertTrue(self.scene.commands_panel.contains(self.scene.command_rects[selected]))
                        reached.add(selected)
                        self.scene.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN))
                        self.draw()
                    self.assertEqual(reached, set(actions))

    def test_status_and_maximum_resources_fit_character_column_at_every_scale(self):
        self.assertTrue(self.game.attributes.set_modifiers('ui-test', {'hp': 9999, 'mp': 999}))
        self.assertTrue(self.game.attributes.set_current(hp=9999, mp=999))
        self.make_scene()
        self.scene.update(20)
        for size in ((480, 320), (960, 640), (1440, 810), (800, 800)):
            self.game.window = pygame.display.set_mode(size)
            scale = max(1, min(size[0]//480, size[1]//320))
            self.game.ui_surface = pygame.Surface((480*scale, 320*scale))
            for text_scale in (1.0, 1.5):
                with self.subTest(size=size, text_scale=text_scale):
                    self.game.audio.set_text_scale(text_scale)
                    records = self.text_bounds()
                    name = next(rect for text, rect in records if text == 'Caelan')
                    hp = next(rect for text, rect in records
                              if text.replace(' ', '') == 'HP9999/9999')
                    mp = next(rect for text, rect in records
                              if text.replace(' ', '') == 'MP999/999')
                    row = self.scene.party_rows['player']
                    for rect in (name, hp, mp, self.scene.hp_rect,
                                 self.scene.mp_rect, self.scene.atb_rect):
                        self.assertTrue(row['row'].contains(rect))
                        for command in self.scene.command_rects.values():
                            self.assertFalse(command.colliderect(rect))
                    self.assertLessEqual(name.right, self.scene.atb_rect.left)
                    self.assertLessEqual(abs(self.scene.atb_rect.centery-name.centery), 1)
                    self.assertLessEqual(self.scene.atb_rect.bottom, hp.top)
                    self.assertLessEqual(hp.bottom, mp.top)
                    self.assertEqual(self.scene.hp_rect.left, self.scene.mp_rect.left)
                    self.assertEqual(self.scene.hp_rect.width, self.scene.mp_rect.width)
                    self.assertTrue(row['interactable'].contains(self.scene.gear.rect))
                    self.assertEqual(self.scene.gear.rect.width, self.scene.gear.rect.height)
                    for value, bar in ((hp, self.scene.hp_rect), (mp, self.scene.mp_rect)):
                        self.assertLessEqual(abs(bar.centery-value.centery), 1)
                        self.assertLessEqual(bar.right, value.left)
                    commands = list(self.scene.command_rects.items())
                    for label, bounds in records:
                        if bounds.colliderect(self.scene.commands_panel):
                            self.assertTrue(self.scene.commands_panel.contains(bounds),
                                            (label, bounds, self.scene.commands_panel))
                    for index, (identifier, command) in enumerate(commands):
                        self.assertTrue(self.scene.panel_rect.contains(command))
                        self.assertTrue(self.scene.commands_panel.contains(command))
                        self.assertGreater(command.left, row['column'].right)
                        if index:
                            self.assertEqual(command.left, commands[index-1][1].left)
                            self.assertGreaterEqual(command.top, commands[index-1][1].bottom)
                        label = {'attack': 'Attack', 'skills': 'Skills', 'items': 'Items', 'guard': 'Guard', 'flee': 'Flee',
                                 'aether_dart': 'Dart · 4 MP'}[identifier]
                        painter = self.game.ui.painter(self.game.ui_surface)
                        for line in painter.wrap(label, command.width-4, role='small'):
                            self.assertTrue(any(text == line and command.contains(bounds)
                                                for text, bounds in records),
                                            (line, command, records))

    def test_result_and_retry_actions_remain_on_right_with_status_visible(self):
        self.game.audio.set_text_scale(1.5)
        self.scene.update(20)
        self.assertTrue(self.model.choose_action('flee'))
        self.scene.update(1)
        self.assertEqual(self.model.phase, 'fled')
        for error in ('', 'Rewards could not be collected. Try again.'):
            self.scene.result_error = error
            records = self.text_bounds()
            self.assertTrue(self.scene.commands_panel.contains(self.scene.continue_rect))
            self.assertTrue(self.scene.panel_rect.contains(self.scene.continue_rect))
            status = (self.scene.name_rect, self.scene.atb_rect,
                      self.scene.hp_rect, self.scene.mp_rect)
            for text, rect in records:
                if text.upper() in ('ESCAPED', 'DEFEATED') or text in ('Continue', 'Retry'):
                    self.assertGreater(rect.left, self.scene.party_rows['player']['column'].right)
                    self.assertTrue(self.scene.panel_rect.contains(rect))
                elif text.startswith('Rewards '):
                    self.assertTrue(self.canvas.get_rect().contains(rect))
                    self.assertTrue(all(not rect.colliderect(value) for value in status))
            self.assertFalse(self.scene.continue_rect.colliderect(self.scene.hp_rect))
            self.assertFalse(self.scene.continue_rect.colliderect(self.scene.mp_rect))
            self.assertIn('Retry' if error else 'Continue', [text for text, _ in records])

        # Victory is a banner; rewards belong to the separate Spoils screen.
        self.make_scene()
        self.scene.update(20)
        self.model.enemy.hp = 1
        self.assertTrue(self.model.choose_action('attack'))
        self.scene.update(self.model.current_action.duration)
        self.assertEqual(self.model.phase, 'victory')
        records = self.text_bounds()
        visible = ' '.join(text for text, _ in records)
        self.assertIn('VICTORY', visible)
        for word in ('RP', 'Aether', 'Emerald', 'Continue'):
            self.assertNotIn(word, visible)
        for text, rect in records:
            self.assertTrue(self.canvas.get_rect().contains(rect), (text, rect))


if __name__ == '__main__':
    unittest.main()
