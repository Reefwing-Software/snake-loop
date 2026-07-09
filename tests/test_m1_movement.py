# Copyright (c) 2026 David Such
#
# This software is released under the MIT License.
# https://opensource.org/licenses/MIT

# Milestone 1: grid and movement.
# step() advances the head one cell, the tail vacates (length is
# preserved when not growing), the body follows, and a 180-degree
# reversal is ignored. Food/growth (M2), collision (M3), and
# determinism (M4) are out of scope here.

import random
from snake.engine import GameState, Direction


def test_head_advances_one_cell_right():
    body = [(5, 5), (4, 5)]                     # moving RIGHT
    gs = GameState(width=20, height=20, rng=random.Random(0),
                   body=body, food=(0, 0))
    gs.step(Direction.RIGHT)
    assert gs.snake[0] == (6, 5)


def test_head_advances_one_cell_each_direction():
    # x right, y down: UP decreases y, DOWN increases y.
    cases = [
        (Direction.UP,    [(5, 5), (5, 6)], (5, 4)),
        (Direction.DOWN,  [(5, 5), (5, 4)], (5, 6)),
        (Direction.LEFT,  [(5, 5), (6, 5)], (4, 5)),
        (Direction.RIGHT, [(5, 5), (4, 5)], (6, 5)),
    ]
    for direction, body, expected_head in cases:
        gs = GameState(width=20, height=20, rng=random.Random(0),
                       body=body, food=(0, 0))
        gs.step(direction)
        assert gs.snake[0] == expected_head


def test_tail_vacates_length_preserved():
    body = [(5, 5), (4, 5), (3, 5)]             # length 3, moving RIGHT
    gs = GameState(width=20, height=20, rng=random.Random(0),
                   body=body, food=(0, 0))
    gs.step(Direction.RIGHT)
    assert len(gs.snake) == 3


def test_body_follows_head():
    body = [(5, 5), (4, 5), (3, 5)]             # moving RIGHT
    gs = GameState(width=20, height=20, rng=random.Random(0),
                   body=body, food=(0, 0))
    gs.step(Direction.RIGHT)
    # Each segment shifts into the previous segment's old position;
    # the old tail cell (3, 5) is vacated.
    assert gs.snake == [(6, 5), (5, 5), (4, 5)]


def test_turn_perpendicular_is_honored():
    body = [(5, 5), (4, 5)]                     # moving RIGHT
    gs = GameState(width=20, height=20, rng=random.Random(0),
                   body=body, food=(0, 0))
    gs.step(Direction.UP)                       # 90-degree turn
    assert gs.snake[0] == (5, 4)


def test_reversal_ignored_continues_current_direction():
    body = [(5, 5), (5, 6)]                     # moving UP (head minus neck)
    gs = GameState(width=20, height=20, rng=random.Random(0),
                   body=body, food=(0, 0))
    gs.step(Direction.DOWN)                     # 180-degree reversal
    assert not gs.game_over
    assert gs.snake[0] == (5, 4)                # continued UP


def test_reversal_ignored_horizontal():
    body = [(5, 5), (4, 5)]                     # moving RIGHT
    gs = GameState(width=20, height=20, rng=random.Random(0),
                   body=body, food=(0, 0))
    gs.step(Direction.LEFT)                     # 180-degree reversal
    assert gs.snake[0] == (6, 5)                # continued RIGHT


def test_multiple_steps_same_direction():
    body = [(5, 5), (4, 5)]                     # moving RIGHT
    gs = GameState(width=20, height=20, rng=random.Random(0),
                   body=body, food=(0, 0))
    gs.step(Direction.RIGHT)
    gs.step(Direction.RIGHT)
    gs.step(Direction.RIGHT)
    assert gs.snake[0] == (8, 5)
    assert len(gs.snake) == 2


def test_score_starts_at_zero():
    body = [(5, 5), (4, 5)]
    gs = GameState(width=20, height=20, rng=random.Random(0),
                   body=body, food=(0, 0))
    assert gs.score == 0
    assert gs.game_over is False

def test_default_construction_per_spec():
    gs = GameState(width=20, height=20, rng=random.Random(0))
    assert gs.snake == [(10, 10), (9, 10)]      # head first, heading RIGHT
    assert gs.score == 0 and gs.game_over is False
    assert gs.food not in gs.snake
