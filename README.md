# Puzzle Survival

A chess puzzle survival game: puzzles start easy and get harder, three wrong moves ends the run, no clock. Pick any Lichess puzzle theme or play mixed.

Play it at https://henryplotnick.github.io/puzzle-survival/

## Data

All 6,193,530 puzzles from the [Lichess puzzle database](https://database.lichess.org/#puzzles) (public domain, file dated 2026-11-01).

- `c/NN/<chunk>.gz` holds 512 puzzles per file, with all puzzles sorted by rating.
- `i/<theme>/<band>.bin` lists where a theme's puzzles are for one 25-point rating band.
- `m/<move>/<page>.bin` lists every puzzle that occurs at one move number of its game, easiest first, for the game-order mode.
- `i/longRange/` and `i/edgeToEdge/` are extra themes: the first move of the solution is a bishop, rook or queen travelling 5+ squares, or the full 7.
- `manifest.json` has the theme list and per-band counts.

To rebuild from a newer database file:

```
pip install zstandard numpy
python3 tools/build_data.py lichess_db_puzzle.csv.zst . 2026-11-01
python3 tools/build_moves.py lichess_db_puzzle.csv.zst .
python3 tools/build_longrange.py lichess_db_puzzle.csv.zst .
```

Note that the build script deletes and recreates its output folder, so point it at a scratch folder and copy `c/`, `i/` and `manifest.json` over.

## Credits

After a wrong move in an untimed run, the best reply comes from Stockfish 18 (see `engine/`, GPLv3).

Chess rules by [chess.js](https://github.com/jhlywa/chess.js). Piece set by Colin M.L. Burnett.
