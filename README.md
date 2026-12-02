[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/Lukamvpiii/found-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/Lukamvpiii/found-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
# Found Checkers v3

A deterministic 64-bit English draughts engine for the [make.fun bounty](https://make.fun/bounty/tiny-checkers-01-run-20261201). The 4,017-byte entrypoint is generated with the kit's `makefun compress`.

Search uses PVS, a transposition table, late-move reductions and forced-capture extensions. Position weights are fitted to completed games. A generated three-king table resolves small endings when the available non-capture plies permit the win. There is a one-million-node bank per game, with at most 32,000 nodes per move, or 27,000 with seven pieces or fewer. Search does not use a clock.

## Local evaluation

The official environment and scorer, using the same practice house seeds as the local v2 runs.

| Trial | Elo | W-D-L | Engine clock |
| --- | ---: | ---: | ---: |
| 0 | 1456 | 7-10-7 | 147.1 s |
| 1 | 1406 | 6-14-4 | 148.6 s |
| 2 | 1358 | 7-11-6 | 142.9 s |
| 3 | 1434 | 7-12-5 | 146.5 s |

Mean Elo is 1413.5, compared with 1235.25 for v2 on this set. All four replays reproduced the official result state byte for byte. With the entry sharing one CPU core with a competing process, trial 0 took 269.9 s of engine clock and produced the same state. These are local measurements. Validate on the slower target with the kit before entry.

## Run and inspect

Run `python3.13 -P -s main.py` with `MAKEFUN_ENV_URL` set by the official environment. To extract readable source, intercept the packer's outer exec call.

```sh
python -c "from pathlib import Path; exec(compile(Path('main.py').read_bytes(), 'main.py', 'exec'), {'exec':lambda src: print(src.decode(),end='')})" > engine.py
```

Keep the extracted source outside the competition snapshot.
