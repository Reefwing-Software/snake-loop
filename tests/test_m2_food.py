# Copyright (c) 2026 David Such
#
# This software is released under the MIT License.
# https://opensource.org/licenses/MIT

# Milestone 2: food and growth.
# Eating food increments score and pending_growth, growth withholds the
# tail for the right number of ticks, and food spawns via the seeded rng
# on a cell not occupied by the body. Collision and game-over behaviour
# is milestone 3 and is NOT tested here; every stepped scenario below is
# deliberately kept collision-free. All randomness is seeded.

import random
from snake.engine import GameState, Direction


def _in_bounds(cell, width, height):
    x, y = cell
    return 0 <= x < width and 0 <= y < height


def test_eating_increments_score():
    body = [(5, 5), (4, 5)]                     # moving RIGHT
    gs = GameState(width=20, height=20, rng=random.Random(0),
                   body=body, food=(6, 5))
    gs.step(Direction.RIGHT)                    # head -> (6, 5), eats
    assert gs.snake[0] == (6, 5)
    assert gs.score == 1


def test_eating_grows_snake_by_one():
    # Eating adds a segment: the tail is withheld on the eating tick.
    body = [(5, 5), (4, 5)]                     # length 2, moving RIGHT
    gs = GameState(width=20, height=20, rng=random.Random(0),
                   body=body, food=(6, 5))
    gs.step(Direction.RIGHT)
    assert len(gs.snake) == 3
    assert gs.snake == [(6, 5), (5, 5), (4, 5)]  # old tail (4,5) retained


def test_new_food_spawns_off_body_and_on_grid():
    body = [(5, 5), (4, 5)]                     # moving RIGHT
    gs = GameState(width=20, height=20, rng=random.Random(0),
                   body=body, food=(6, 5))
    gs.step(Direction.RIGHT)                    # eats, spawns new food
    assert gs.food not in gs.snake
    assert _in_bounds(gs.food, 20, 20)


def test_new_food_lands_on_the_only_free_cell():
    # 3x2 grid (6 cells). After eating, the snake fills 5 of them, so the
    # new food must spawn on the single remaining free cell regardless of
    # the seed. No wall or self collision occurs on this move.
    body = [(1, 0), (0, 0), (0, 1), (1, 1)]     # head (1,0), moving RIGHT
    gs = GameState(width=3, height=2, rng=random.Random(0),
                   body=body, food=(2, 0))
    gs.step(Direction.RIGHT)                    # head -> (2,0), eats
    assert gs.score == 1
    assert len(gs.snake) == 5
    assert gs.food == (2, 1)                    # the only free cell left
    assert gs.food not in gs.snake


def test_no_eat_leaves_food_and_score_untouched():
    body = [(5, 5), (4, 5)]                     # moving RIGHT, food elsewhere
    gs = GameState(width=20, height=20, rng=random.Random(0),
                   body=body, food=(15, 15))
    gs.step(Direction.RIGHT)                    # head -> (6,5), no food here
    assert gs.score == 0
    assert gs.food == (15, 15)                  # unchanged
    assert len(gs.snake) == 2                   # tail vacated, no growth


def test_pending_growth_withholds_tail_then_stops():
    # pending_growth is consumed one segment per tick; once exhausted the
    # tail vacates again. Driven via the constructor, no food involved.
    body = [(5, 5), (4, 5)]                     # length 2, moving RIGHT
    gs = GameState(width=20, height=20, rng=random.Random(0),
                   body=body, food=(0, 0), pending_growth=2)
    gs.step(Direction.RIGHT)
    assert len(gs.snake) == 3                   # grew (2 -> 1 pending)
    gs.step(Direction.RIGHT)
    assert len(gs.snake) == 4                   # grew (1 -> 0 pending)
    gs.step(Direction.RIGHT)
    assert len(gs.snake) == 4                   # exhausted: tail now vacates
    assert gs.score == 0                        # growth alone is not scoring


def test_food_not_consumed_without_a_new_spawn():
    # Sanity: stepping toward but not onto the food does not spawn a new
    # one, so the food coordinate is stable across a non-eating tick.
    body = [(5, 5), (4, 5)]                     # moving RIGHT
    gs = GameState(width=20, height=20, rng=random.Random(0),
                   body=body, food=(10, 5))
    first_food = gs.food
    gs.step(Direction.RIGHT)                    # head -> (6,5)
    assert gs.food == first_food
