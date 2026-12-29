import os
os.environ.setdefault('SDL_IME_SHOW_UI', '0')
os.environ.setdefault('SDL_IME_INTERNAL_EDITING', '1')

import pygame
from game.game_world import GameWorld
from game.boss_world import BossWorld
from ui.ui_renderer import render_ui
from ui.weapon_bar_ui import draw_weapon_bar
from ui.boss_bar_ui import draw_boss_bar
from ui.intro_screen import IntroScreen
from ui.outro_screen import OutroScreen
from ui.codec_screen import CodecScreen
from ui.game_over_ui import draw_game_over, draw_win
from settings import *

pygame.init()
pygame.font.init()
pygame.key.stop_text_input()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Metal Gear 复刻版")
clock = pygame.time.Clock()


def make_tutorial_dialog():
    return [
        ("上校", "Snake，这里是上校。听好了。"),
        ("上校", "WASD 移动。按住 Shift 冲刺。"),
        ("上校", "鼠标左键射击。鼠标右键闪避。"),
        ("上校", "按 Q 躲进纸箱，敌人看不见你。"),
        ("上校", "在敌人背后按 E 偷袭，夺走他的枪。"),
        ("上校", "祝你好运，Snake。"),
    ]


def make_boss_tutorial_dialog():
    return [
        ("上校", "合金装备装甲厚重，轻武器打不动。"),
        ("上校", "场地上藏着补给箱，按 F 打开。"),
        ("上校", "里面有火箭筒。"),
        ("上校", "火箭弹命中能让合金装备瘫痪几秒。"),
        ("上校", "抓住这个窗口，火力全开。"),
        ("Snake", "明白。"),
    ]


def main():
    state = "intro"
    current_level = None
    world = None
    intro = IntroScreen()
    outro = OutroScreen()
    codec = None
    last_player = None

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        pygame.key.stop_text_input()

        mouse_pos = pygame.mouse.get_pos()
        keys = pygame.key.get_pressed()
        want_shoot = pygame.mouse.get_pressed()[0]

        space_pressed = False
        esc_pressed = False
        box_pressed = False
        melee_pressed = False
        dodge_pressed = False
        f_pressed = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.TEXTINPUT:
                pygame.key.stop_text_input()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    space_pressed = True
                if event.key == pygame.K_ESCAPE:
                    esc_pressed = True
                if event.key == pygame.K_q:
                    box_pressed = True
                if event.key == pygame.K_e:
                    melee_pressed = True
                if event.key == pygame.K_f:
                    f_pressed = True
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 3:
                    dodge_pressed = True

        if esc_pressed:
            running = False
            break

        if state == "intro":
            if space_pressed:
                if intro.done:
                    state = "tutorial"
                    codec = CodecScreen(make_tutorial_dialog(), title="通信")
                else:
                    intro.skip()
            intro.update(dt)
            intro.draw(screen)

        elif state == "tutorial":
            if space_pressed:
                if codec.done:
                    current_level = "normal"
                    state = "playing"
                    world = GameWorld()
                else:
                    codec.skip()
            codec.update(dt)
            codec.draw(screen)

        elif state == "playing":
            world.update(dt, keys, mouse_pos, want_shoot,
                         box_pressed, melee_pressed, dodge_pressed, f_pressed)
            screen.fill((0, 0, 0))
            world.draw(screen)
            render_ui(screen, world)
            draw_weapon_bar(screen, world.player)
            if current_level == "boss":
                draw_boss_bar(screen, world.boss)

            if world.player.hp <= 0:
                state = "dead"
            elif current_level == "boss":
                if not world.boss.alive:
                    state = "win"
            else:
                if world.enemies and all(not e.alive for e in world.enemies):
                    state = "win"

        elif state == "dead":
            screen.fill((0, 0, 0))
            world.draw(screen)
            draw_game_over(screen)
            if space_pressed:
                state = "playing"
                if current_level == "boss":
                    world = BossWorld()
                else:
                    world = GameWorld()

        elif state == "win":
            screen.fill((0, 0, 0))
            world.draw(screen)
            draw_win(screen)
            if space_pressed:
                if current_level == "boss":
                    state = "outro"
                    outro = OutroScreen()
                else:
                    last_player = world.player
                    state = "boss_tutorial"
                    codec = CodecScreen(make_boss_tutorial_dialog(), title="通信")

        elif state == "boss_tutorial":
            if space_pressed:
                if codec.done:
                    current_level = "boss"
                    state = "playing"
                    world = BossWorld(player=last_player)
                else:
                    codec.skip()
            codec.update(dt)
            codec.draw(screen)

        elif state == "outro":
            if space_pressed:
                if outro.done:
                    current_level = "normal"
                    state = "playing"
                    world = GameWorld()
                else:
                    outro.skip()
            outro.update(dt)
            outro.draw(screen)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()