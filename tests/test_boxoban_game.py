from pathlib import Path

import pytest

from boxoban_mcp import BoxobanGame


def test_valid_moves_identifies_legal_actions():
    puzzle = "\n".join(
        [
            "#####",
            "#@  #",
            "# $ #",
            "# . #",
            "#####",
        ]
    )

    game = BoxobanGame.from_string(puzzle)

    assert game.valid_moves() == ["down", "right"]


def test_take_action_pushes_boxes_when_possible():
    puzzle = "\n".join(["#####", "#  $@", "#####"])
    game = BoxobanGame.from_string(puzzle)

    assert "left" in game.valid_moves()
    assert game.take_action("left") is True

    state_lines = game.get_state().splitlines()
    assert state_lines[1] == "# $@ "


def test_take_action_rejects_illegal_push():
    puzzle = "\n".join(["#####", "#$@ #", "#####"])
    game = BoxobanGame.from_string(puzzle)

    assert "left" not in game.valid_moves()
    assert game.take_action("left") is False
    assert game.get_state().splitlines()[1] == "#$@ #"


def test_state_representation_uses_goal_markers():
    puzzle = "\n".join(["#####", "# +*#", "#####"])
    game = BoxobanGame.from_string(puzzle)

    assert game.get_state().splitlines()[1] == "# +*#"


def test_from_file_loads_expected_puzzle():
    path = Path("puzzles/medium/train/001.txt")
    game = BoxobanGame.from_file(path, puzzle_number=1)

    state = game.get_state().splitlines()
    assert state[0] == "##########"
    assert state[1] == "# . ######"
    assert state[6] == "#  #.  @##"


def test_from_dataset_matches_file_loader():
    path = Path("puzzles/medium/train/001.txt")
    direct = BoxobanGame.from_file(path, puzzle_number=12)
    via_dataset = BoxobanGame.from_dataset("medium", "train", "001", 12)

    assert via_dataset.get_state() == direct.get_state()


def test_unknown_action_raises_value_error():
    puzzle = "\n".join(["#####", "#@  #", "#####"])
    game = BoxobanGame.from_string(puzzle)

    with pytest.raises(ValueError):
        game.take_action("jump")
