# Copyright (c) 2026 David Such
# 
# This software is released under the MIT License.
# https://opensource.org/licenses/MIT

import random
from snake.engine import GameState, Direction


def test_tail_vacate_is_legal():
    # 4-segment snake closed in a tight square, head about to enter
    # the cell the tail is vacating this tick. Legal move.
    body = [(5, 5), (5, 6), (6, 6), (6, 5)]   # head first, moving UP
    gs = GameState(width=10, height=10, rng=random.Random(1),
                   body=body, food=(0, 0))
    gs.step(Direction.RIGHT)                   # head -> (6, 5)
    assert not gs.game_over
    assert gs.snake[0] == (6, 5)


def test_tail_blocked_while_growing():
    # Same configuration, but the snake is growing this tick, so the
    # tail does not vacate. Same move, opposite outcome.
    body = [(5, 5), (5, 6), (6, 6), (6, 5)]
    gs = GameState(width=10, height=10, rng=random.Random(1),
                   body=body, food=(0, 0), pending_growth=1)
    gs.step(Direction.RIGHT)
    assert gs.game_over


def test_wall_collision():
    body = [(0, 5), (1, 5)]                    # head at left wall
    gs = GameState(width=10, height=10, rng=random.Random(1),
                   body=body, food=(9, 9))
    gs.step(Direction.LEFT)
    assert gs.game_over


def test_reversal_ignored_not_fatal():
    body = [(5, 5), (5, 6)]                    # moving UP
    gs = GameState(width=10, height=10, rng=random.Random(1),
                   body=body, food=(0, 0))
    gs.step(Direction.DOWN)                    # 180 reversal
    assert not gs.game_over
    assert gs.snake[0] == (5, 4)               # continued UP