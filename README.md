# Boxoban

This repository contains the `boxoban-mcp` library, a Python tool for loading and interacting with Boxoban puzzles. Boxoban is a box-pushing puzzle game inspired by Sokoban.

## Installation

To install the `boxoban-mcp` library, you can use `uv` or `pip`. It's recommended to use a virtual environment.

```bash
# Using uv
uv venv
source .venv/bin/activate
uv pip install .

# Using pip
python -m venv .venv
source .venv/bin/activate
pip install .
```

## Usage

The `Boxoban` class allows you to load puzzles, check for valid moves, and take actions to change the game state.

### Loading a Puzzle

You can load a puzzle from a string, a file, or by specifying its parameters.

**From a string:**

```python
from boxoban_mcp.boxoban import Boxoban

puzzle_string = """\
#######
#     #
#  @  #
#  $  #
#  .  #
#     #
#######"""

game = Boxoban.from_string(puzzle_string)
print(game.get_state())
```

**From a file:**

Puzzles can be loaded from the text files in the `puzzles/` directory.

```python
from boxoban_mcp.boxoban import Boxoban

# Load puzzle 12 from the specified file
game = Boxoban.from_file('puzzles/medium/train/001.txt', puzzle_num=12)
print(game.get_state())
```

**From parameters:**

You can also load a puzzle by specifying its difficulty, split, file number, and puzzle number.

```python
from boxoban_mcp.boxoban import Boxoban

# Load puzzle 12 from file 001.txt in the medium/train set
game = Boxoban.from_params('medium', 'train', 1, 12)
print(game.get_state())
```

### Interacting with the Game

Once a game is loaded, you can check for valid moves and take actions.

```python
# Get a list of valid moves
valid_moves = game.valid_moves()
print(f"Valid moves: {valid_moves}")

# Take an action
if 'down' in valid_moves:
    was_legal = game.take_action('down')
    if was_legal:
        print("Moved down!")
        print(game.get_state())
```

### Game State Representation

The game uses the following symbols to represent the state:

-   `@`: Player on an empty space
-   `+`: Player on a target (`.`)
-   `$`: Box on an empty space
-   `*`: Box on a target (`.`)
-   `#`: Wall
-   `.`: Target space
-   ` `: Empty space

## Citation

If you use this dataset in your work, please cite the following:

```bibtex
@misc{boxobanlevels,
author = {Arthur Guez and Mehdi Mirza and Karol Gregor and Rishabh Kabra and Sebastien Racaniere and Theophane Weber and David Raposo and Adam Santoro and Laurent Orseau and Tom Eccles and Greg Wayne and David Silver and Timothy Lillicrap and Victor Valdes},
title = {An investigation of Model-free planning: boxoban levels},
howpublished= {https://github.com/deepmind/boxoban-levels/},
year = "2018"
}
```

## Disclaimers

This is not an official Google product.