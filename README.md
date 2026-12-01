[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/c6mnxczqw8-beep/makefun-checkers-20261201/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/c6mnxczqw8-beep/makefun-checkers-20261201/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

# Kinako Checkers — a 4 KB English draughts engine

An original checkers engine in a single `main.py` (Python 3.13, standard
library only). It generates every legal move itself — compulsory captures,
forced multi-jumps, crowning that ends the move — and searches with
alpha-beta, a transposition table, capture ordering and a capture
extension past its depth, so a leaf is never a position with a capture
still to make. The evaluation counts a king at 290 against a man's 100,
plus advancement and centre terms for men and centre terms for kings.

The search is budgeted by nodes, never by a clock (6,000 nodes a move,
stepping down as the trial's total grows), so a replay plays the same
moves. It speaks the env protocol directly: POST /game for the game in
play, POST /move with the move as concatenated squares (c3d4, a3c5e7),
and every chosen move is checked against the env's own legal-move list.
