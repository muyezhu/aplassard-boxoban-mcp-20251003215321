# Boxoban

This repository contains levels for boxoban, a box-pushing puzzle game inspired by Sokoban.

If you use this dataset in your work, please cite the following:

## Bibtex

```
@misc{boxobanlevels,
author = {Arthur Guez and Mehdi Mirza and Karol Gregor and Rishabh Kabra and Sebastien Racaniere and Theophane Weber and David Raposo and Adam Santoro and Laurent Orseau and Tom Eccles and Greg Wayne and David Silver and Timothy Lillicrap and Victor Valdes},
title = {An investigation of Model-free planning: boxoban levels},
howpublished= {https://github.com/deepmind/boxoban-levels/},
year = "2018"
}
```

Questions regarding the dataset can be directed to Theophane Weber (theophane@google.com).

## Description

The aim is to push the boxes on top of the targets. Each level has four boxes and four targets. The player can push a box as long as nothing (another box, a wall) is behind it.

Puzzles are grouped into sets of one thousand puzzles, each set encoded as a text file.  Each puzzle is a 10 by 10 ASCII string which uses the following encoding: '\#' for wall, '@' for the player character, '$' for a box, and '.' for a goal position. 

Within a file, puzzles are separated by a semicolon and a puzzle number. There are three levels of difficulties fo puzzles: 'unfiltered', 'medium', and 'hard'.

The unfiltered levels are separated into train (900000 puzzles), validation (100000 puzzles), and test (1000 puzzles). 

Unfiltered puzzles are generated according to the procedure described in 'Imagination-Augmented Agents for Deep Reinforcement Learning' (Racaniere et. al, proceedings of NeurIPS, 2017). The unfiltered test is the one used by Orseau et al. in 'Single-Agent Policy Tree Search With Guarantees' (proceedings of NeurIPS, 2018). 

The medium and hard datasets generation procedure is described in 'An investigation of model-free planning' (Guez, Mirza, Gregor, Kabra et. al, arxiv, 2018). The medium set is composed of train (450000 puzzles) and validation (50000 puzzles); the hard set has 3332 levels.



## Disclaimers

This is not an official Google product.

## Python helpers

The repository now ships with a light-weight Python helper that loads and manipulates individual puzzles. The `BoxobanGame` class lives in [`src/boxoban_mcp/game.py`](src/boxoban_mcp/game.py) and exposes the following features:

* `BoxobanGame.from_string(...)` – load a level from a puzzle string.
* `BoxobanGame.from_file(...)` – read a specific puzzle from one of the dataset files on disk.
* `BoxobanGame.from_dataset(...)` – convenience loader that accepts the dataset hierarchy parameters (e.g. `BoxobanGame.from_dataset("medium", "train", "001", 12)`).
* `valid_moves()` – compute which of the four cardinal moves (`up`, `down`, `left`, `right`) are legal in the current state.
* `take_action(action)` – apply a move, returning `True` when the move was valid and `False` otherwise. Illegal actions leave the state unchanged.
* `get_state()` – return a text representation of the current board, using `*` for boxes on goal tiles and `+` when the player stands on a goal.

### Example

```python
from boxoban_mcp import BoxobanGame

game = BoxobanGame.from_dataset("medium", "train", "001", 12)
print("Before:")
print(game.get_state())

for action in game.valid_moves():
    if game.take_action(action):
        break

print("After attempting the first valid move:")
print(game.get_state())
```

### Running tests

The project uses [pytest](https://docs.pytest.org/) for unit testing. With the [uv](https://github.com/astral-sh/uv) package manager installed you can run the test-suite via:

```bash
uv run pytest
```
