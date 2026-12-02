[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/Lukamvpiii/found-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/Lukamvpiii/found-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

# Found Checkers v4

A deterministic Python 3.13 English draughts engine for the make.fun 4 KB bounty. It retains the Texel-fitted positional evaluation and PVS from v3. The 36-bit board uses four padding bits and fixed shifts for diagonal moves. Multi-jumps use precomputed geometry.

The engine generates a complete three-piece table for men and kings at startup. Search uses at most 48,000 nodes per move, or 40,000 with seven or fewer pieces, with a 1,450,000-node bank per game. It does not consult the clock.

The packed main.py is the entire entrypoint. Run it with MAKEFUN_ENV_URL set by the official environment. This branch is for the four-trial slow-machine comparison with v3 on main.
