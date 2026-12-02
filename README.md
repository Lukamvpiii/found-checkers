# Found Checkers v4

A deterministic Python 3.13 English draughts engine for the make.fun 4 KB bounty. It retains the Texel-fitted positional evaluation and PVS from v3. The 36-bit board uses four padding bits and fixed shifts for diagonal moves. Multi-jumps use precomputed geometry.

The engine generates a complete three-piece table for men and kings at startup. Search uses at most 48,000 nodes per move, or 40,000 with seven or fewer pieces, with a 1,450,000-node bank per game. It does not consult the clock.

The packed main.py is the entire entrypoint. Run it with MAKEFUN_ENV_URL set by the official environment. This branch is for the four-trial slow-machine comparison with v3 on main.
