<!--
 Copyright (c) 2026 David Such
 
 This software is released under the MIT License.
 https://opensource.org/licenses/MIT
-->

# Project rules
- The engine (snake/engine.py) must not import pygame.
- All randomness goes through the seeded Random passed to GameState.
- Run `pytest -q` before reporting any milestone complete.
  "Done" means zero failures, not "the code looks correct".
- Work on exactly one milestone at a time. Do not start the next
  milestone until the current one passes.
- If a test fails twice with the same error, stop and report
  the failure instead of trying a third variation.
- Never modify files in tests/ unless explicitly instructed.
- The engine API is defined in SPEC.md. Do not deviate from it.