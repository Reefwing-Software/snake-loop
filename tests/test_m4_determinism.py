# Copyright (c) 2026 David Such
#
# This software is released under the MIT License.
# https://opensource.org/licenses/MIT

# Milestone 4: determinism and speed hook.
# The same seed must produce an identical food sequence (and therefore an
# identical game), the seed must actually drive spawning, and the engine
# must expose `score` as a plain int the renderer can derive a tick rate
# from. The engine itself knows nothing about time. All randomness is
# seeded; the driver below is purely deterministic, so any divergence
# between two same-seed runs can only come from the engine's rng use.

import random
from snake.engine import GameState, Direction


def _choose_move(gs):
    # Deterministic greedy policy: steer the head toward the food,
    # preferring horizontal progress, never choosing the (ignored)
    # 180-degree reversal of the current heading. No randomness.
    head, neck = gs.snake[0], gs.snake[1]
    cur = (head[0] - neck[0], head[1] - neck[1])
    reversal = (-cur[0], -cur[1])
    fx, fy = gs.food
    prefer_x = None
    if fx > head[0]:
        prefer_x = Direction((1, 0))
    elif fx < head[0]:
        prefer_x = Direction((-1, 0))
    prefer_y = None
    if fy > head[1]:
        prefer_y = Direction((0, 1))
    elif fy < head[1]:
        prefer_y = Direction((0, -1))
    ordered = [prefer_x, prefer_y, Direction.RIGHT, Direction.LEFT,
               Direction.UP, Direction.DOWN]
    for d in ordered:
        if d is not None and d.value != reversal:
            return d
    return Direction.RIGHT


def _play(seed, max_steps=500):
    # Self-play a whole game from default construction, recording the
    # food position, score and snake after every tick.
    gs = GameState(width=12, height=12, rng=random.Random(seed))
    foods = [gs.food]
    scores = [gs.score]
    snakes = [list(gs.snake)]
    for _ in range(max_steps):
        if gs.game_over:
            break
        gs.step(_choose_move(gs))
        foods.append(gs.food)
        scores.append(gs.score)
        snakes.append(list(gs.snake))
    return foods, scores, snakes


def test_same_seed_identical_initial_food():
    a = GameState(width=20, height=20, rng=random.Random(1234))
    b = GameState(width=20, height=20, rng=random.Random(1234))
    assert a.food == b.food
    assert a.snake == b.snake


def test_same_seed_identical_food_sequence():
    foods_a, scores_a, snakes_a = _play(1234)
    foods_b, scores_b, snakes_b = _play(1234)
    # The run must actually contain rng-driven respawns, otherwise the
    # equality below is vacuous.
    assert len(set(foods_a)) >= 2
    assert foods_a == foods_b
    assert scores_a == scores_b
    assert snakes_a == snakes_b


def test_same_seed_identical_full_game_via_explicit_run():
    # Independent of the greedy driver: two same-seed games given the
    # exact same scripted moves stay in perfect lockstep, including the
    # rng spawn triggered by the eat on the first tick.
    directions = [Direction.RIGHT, Direction.UP, Direction.UP,
                  Direction.RIGHT, Direction.DOWN, Direction.DOWN]
    body = [(5, 5), (4, 5)]                     # moving RIGHT
    a = GameState(width=20, height=20, rng=random.Random(77),
                  body=list(body), food=(6, 5))
    b = GameState(width=20, height=20, rng=random.Random(77),
                  body=list(body), food=(6, 5))
    for d in directions:
        a.step(d)
        b.step(d)
        assert a.food == b.food
        assert a.snake == b.snake
        assert a.score == b.score
        assert a.game_over == b.game_over
    assert a.score >= 1                          # the eat happened


def test_seed_actually_drives_the_food_sequence():
    # Different seeds must not all yield the same sequence; if they did,
    # the rng would be ignored and "seeded" would be meaningless.
    sequences = {tuple(_play(seed)[0]) for seed in range(6)}
    assert len(sequences) > 1


def test_score_is_exposed_as_int_for_tick_rate():
    gs = GameState(width=20, height=20, rng=random.Random(0))
    assert isinstance(gs.score, int)
    assert gs.score == 0
    # Eating raises the score, and it stays a plain int the renderer can
    # feed into a tick-rate ramp (that ramp itself lives in the renderer).
    gs2 = GameState(width=20, height=20, rng=random.Random(0),
                    body=[(5, 5), (4, 5)], food=(6, 5))
    gs2.step(Direction.RIGHT)
    assert isinstance(gs2.score, int)
    assert gs2.score == 1
