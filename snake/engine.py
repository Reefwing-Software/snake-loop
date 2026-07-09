# Copyright (c) 2026 David Such
#
# This software is released under the MIT License.
# https://opensource.org/licenses/MIT

"""Snake engine (milestone 1: grid and movement).

Pure game logic with no rendering or timing concerns. All randomness
flows through the seeded random.Random passed to GameState.
"""

from enum import Enum


class Direction(Enum):
    UP = (0, -1)      # x right, y down
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)


class GameState:
    def __init__(self, width=20, height=20, rng=None,
                 body=None, food=None, pending_growth=0):
        self.width = width
        self.height = height
        self.rng = rng

        if body is None:
            head = (width // 2, height // 2)
            neck = (head[0] - 1, head[1])   # tail one cell to the left
            self.snake = [head, neck]        # heading RIGHT
        else:
            self.snake = list(body)

        self.pending_growth = pending_growth
        self.score = 0
        self.game_over = False

        if food is not None:
            self.food = food
        else:
            self.food = self._spawn_food()

    def _spawn_food(self):
        # Choose a cell not occupied by the body, via the seeded rng.
        occupied = set(self.snake)
        free = [(x, y) for x in range(self.width) for y in range(self.height)
                if (x, y) not in occupied]
        return self.rng.choice(free)

    def _current_direction(self):
        # Current direction = head minus neck.
        head, neck = self.snake[0], self.snake[1]
        return (head[0] - neck[0], head[1] - neck[1])

    def step(self, direction):
        if self.game_over:
            return

        dx, dy = direction.value

        # 180-degree reversal is ignored; continue current direction.
        if len(self.snake) >= 2:
            cur = self._current_direction()
            if (dx, dy) == (-cur[0], -cur[1]):
                dx, dy = cur

        head = self.snake[0]
        new_head = (head[0] + dx, head[1] + dy)

        # Growing this tick? The tail stays put if growth is pending or the
        # head is about to eat. A withheld tail is a solid cell to collide on.
        growing = self.pending_growth > 0 or new_head == self.food

        # Wall collision: no wraparound.
        if not (0 <= new_head[0] < self.width and
                0 <= new_head[1] < self.height):
            self.game_over = True
            return

        # Self collision: any body cell that is not vacating this tick. The
        # tail (last segment) vacates unless the snake is growing.
        blocking = self.snake if growing else self.snake[:-1]
        if new_head in blocking:
            self.game_over = True
            return

        self.snake.insert(0, new_head)

        # Eating: score and schedule growth, then respawn food off the body.
        if new_head == self.food:
            self.score += 1
            self.pending_growth += 1
            self.food = self._spawn_food()

        # Tail vacates unless the snake is growing this tick.
        if self.pending_growth > 0:
            self.pending_growth -= 1
        else:
            self.snake.pop()
