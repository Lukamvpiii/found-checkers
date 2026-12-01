# Fun Checkers

A 64-bit bitboard engine for the [make.fun English draughts bounty](https://make.fun/bounty/tiny-checkers-01-run-20261201). The Python 3.13 entrypoint is 3,331 bytes, packed with the official kit's `makefun compress`.

The engine searches up to 42,000 nodes per move, or 24,000 with seven or fewer pieces. It deepens alpha-beta search one ply at a time, uses a transposition table and history ordering, and resolves forced captures at the horizon. It has no time-based search or randomness.

## Local results

Python 3.13.11 with the official kit's environment and scorer.

| Practice instance | Elo | Wins | Draws | Losses | Engine clock |
| --- | ---: | ---: | ---: | ---: | ---: |
| trial-0 | 1387 | 4 | 17 | 3 | 228.0 s |
| trial-3 | 1374 | 6 | 15 | 3 | 216.9 s |

Practice trials draw fresh house variations. Compare bots with repeated trials or paired openings and both colors. In a fresh process, the packed engine reproduced 48 decisions sampled from trial-3. It also won 12 of 12 local games against upstream checkers-lite (609355f) set to depth 7, starting each of six three-ply openings with both colors.

## Run and inspect

Set `MAKEFUN_ENV_URL` to the official environment, then run `python3.13 -P -s main.py`. To inspect the readable source, intercept the packer's single `exec` call and write its Python source to standard output.

```sh
python -c "from pathlib import Path; exec(compile(Path('main.py').read_bytes(), 'main.py', 'exec'), {'exec':lambda src: print(src.decode(),end='')})" > engine.py
```

Keep the extracted source outside the competition snapshot.
