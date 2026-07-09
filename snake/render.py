# Copyright (c) 2026 David Such
#
# This software is released under the MIT License.
# https://opensource.org/licenses/MIT

"""Pygame renderer for the snake engine (milestone 5).

This module reads state from snake.engine.GameState and draws it; the
engine itself never imports pygame and knows nothing about time. Arrow
keys map to Direction, and the tick rate ramps up every 5 foods eaten.

Run: python -m snake.render
"""

import random
import sys

import pygame

from snake.engine import GameState, Direction


# --- Board / display configuration -----------------------------------------
GRID_WIDTH = 20
GRID_HEIGHT = 20
CELL = 24                       # pixels per grid cell
MARGIN = 20                     # border padding around the grid
HUD_HEIGHT = 40                 # space at the top for the score readout

# --- Tick rate (speed) ramp ------------------------------------------------
BASE_FPS = 8                    # ticks per second at score 0
FPS_STEP = 2                    # added per ramp level
FOODS_PER_RAMP = 5              # ramp up every 5 foods
MAX_FPS = 24                    # cap so it stays playable

# --- Colours ---------------------------------------------------------------
COLOR_BG = (18, 18, 18)
COLOR_GRID = (32, 32, 32)
COLOR_SNAKE_HEAD = (80, 220, 120)
COLOR_SNAKE_BODY = (60, 170, 90)
COLOR_FOOD = (220, 70, 70)
COLOR_TEXT = (230, 230, 230)
COLOR_OVER = (240, 200, 60)

# Arrow keys -> Direction.
KEY_TO_DIRECTION = {
    pygame.K_UP: Direction.UP,
    pygame.K_DOWN: Direction.DOWN,
    pygame.K_LEFT: Direction.LEFT,
    pygame.K_RIGHT: Direction.RIGHT,
}


def tick_rate(score):
    """Ticks per second for the given score: ramps every FOODS_PER_RAMP."""
    fps = BASE_FPS + (score // FOODS_PER_RAMP) * FPS_STEP
    return min(fps, MAX_FPS)


def _cell_rect(x, y):
    """Pixel rect for grid cell (x, y), inset for a thin gap between cells."""
    px = MARGIN + x * CELL
    py = MARGIN + HUD_HEIGHT + y * CELL
    return pygame.Rect(px + 1, py + 1, CELL - 2, CELL - 2)


def draw(screen, font, gs):
    screen.fill(COLOR_BG)

    # Grid backdrop.
    grid_rect = pygame.Rect(MARGIN, MARGIN + HUD_HEIGHT,
                            GRID_WIDTH * CELL, GRID_HEIGHT * CELL)
    pygame.draw.rect(screen, COLOR_GRID, grid_rect)

    # Food.
    pygame.draw.rect(screen, COLOR_FOOD, _cell_rect(*gs.food))

    # Snake (head first).
    for i, (x, y) in enumerate(gs.snake):
        color = COLOR_SNAKE_HEAD if i == 0 else COLOR_SNAKE_BODY
        pygame.draw.rect(screen, color, _cell_rect(x, y))

    # HUD: score and current speed.
    hud = font.render(
        f"Score: {gs.score}    Speed: {tick_rate(gs.score)} fps",
        True, COLOR_TEXT)
    screen.blit(hud, (MARGIN, MARGIN // 2))

    if gs.game_over:
        over = font.render("GAME OVER - press R to restart, Q to quit",
                           True, COLOR_OVER)
        rect = over.get_rect(center=grid_rect.center)
        screen.blit(over, rect)

    pygame.display.flip()


def new_game():
    return GameState(width=GRID_WIDTH, height=GRID_HEIGHT,
                     rng=random.Random())


def main():
    pygame.init()
    width = GRID_WIDTH * CELL + 2 * MARGIN
    height = GRID_HEIGHT * CELL + 2 * MARGIN + HUD_HEIGHT
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Snake")
    font = pygame.font.SysFont(None, 28)
    clock = pygame.time.Clock()

    gs = new_game()
    # Buffer the next direction so a keypress registers even between ticks;
    # the engine's own reversal rule guards against 180-degree turns.
    next_direction = Direction.RIGHT

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_q, pygame.K_ESCAPE):
                    running = False
                elif event.key == pygame.K_r and gs.game_over:
                    gs = new_game()
                    next_direction = Direction.RIGHT
                elif event.key in KEY_TO_DIRECTION:
                    next_direction = KEY_TO_DIRECTION[event.key]

        if not gs.game_over:
            gs.step(next_direction)

        draw(screen, font, gs)
        clock.tick(tick_rate(gs.score))

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
