import pytest
import os
from boxoban_mcp.boxoban import Boxoban

@pytest.fixture
def simple_puzzle():
    return """\
#######
#     #
#  @  #
#  $  #
#  .  #
#     #
#######"""

@pytest.fixture
def file_puzzle(tmp_path):
    puzzles = """\
; 0
#######
#     #
#  @  #
#  $  #
#  .  #
#     #
#######
; 1
#######
#@    #
# $   #
# .   #
#     #
#     #
#######"""
    p = tmp_path / "test_puzzle.txt"
    p.write_text(puzzles)
    return str(p)

@pytest.fixture
def mock_puzzle_dir(tmp_path):
    # Create medium puzzles
    medium_dir = tmp_path / "puzzles" / "medium" / "train"
    medium_dir.mkdir(parents=True, exist_ok=True)
    medium_puzzle_content = """\
; 12
#######
#     #
#  @$.#
#     #
#     #
#     #
#######"""
    (medium_dir / "001.txt").write_text(medium_puzzle_content)

    # Create hard puzzles
    hard_dir = tmp_path / "puzzles" / "hard"
    hard_dir.mkdir(parents=True, exist_ok=True)
    hard_puzzle_content = """\
; 5
#######
#@$   #
# .   #
#     #
#     #
#     #
#######"""
    (hard_dir / "000.txt").write_text(hard_puzzle_content)

    return tmp_path


def test_from_string(simple_puzzle):
    game = Boxoban.from_string(simple_puzzle)
    assert game.get_state() == simple_puzzle

def test_from_file(file_puzzle):
    game = Boxoban.from_file(file_puzzle, puzzle_num=1)
    expected_state = """\
#######
#@    #
# $   #
# .   #
#     #
#     #
#######"""
    assert game.get_state() == expected_state

def test_from_params_medium(mock_puzzle_dir):
    original_cwd = os.getcwd()
    os.chdir(mock_puzzle_dir)
    try:
        game = Boxoban.from_params('medium', 'train', 1, 12)
        expected_state = """\
#######
#     #
#  @$.#
#     #
#     #
#     #
#######"""
        assert game.get_state() == expected_state
    finally:
        os.chdir(original_cwd)

def test_from_params_hard(mock_puzzle_dir):
    original_cwd = os.getcwd()
    os.chdir(mock_puzzle_dir)
    try:
        game = Boxoban.from_params('hard', None, 0, 5)
        expected_state = """\
#######
#@$   #
# .   #
#     #
#     #
#     #
#######"""
        assert game.get_state() == expected_state
    finally:
        os.chdir(original_cwd)

def test_from_params_missing_split():
    with pytest.raises(ValueError, match="A 'split' .* must be provided"):
        Boxoban.from_params('medium', None, 1, 12)

def test_from_params_puzzle_not_found(mock_puzzle_dir):
    original_cwd = os.getcwd()
    os.chdir(mock_puzzle_dir)
    try:
        with pytest.raises(ValueError, match="Puzzle with number 99 not found"):
            Boxoban.from_params('medium', 'train', 1, 99)
    finally:
        os.chdir(original_cwd)

def test_valid_moves(simple_puzzle):
    game = Boxoban(simple_puzzle)
    # Can move up, left, right, and push box down.
    assert set(game.valid_moves()) == set(['up', 'down', 'left', 'right'])

def test_take_action_simple_move(simple_puzzle):
    game = Boxoban(simple_puzzle)
    assert game.take_action('up') is True
    expected_state = """\
#######
#  @  #
#     #
#  $  #
#  .  #
#     #
#######"""
    assert game.get_state() == expected_state

def test_take_action_illegal_move_wall(simple_puzzle):
    game = Boxoban(simple_puzzle)
    assert game.take_action('left')
    assert game.take_action('left')
    assert game.take_action('left') is False # Hit wall
    expected_state = """\
#######
#     #
#@    #
#  $  #
#  .  #
#     #
#######"""
    assert game.get_state() == expected_state


def test_push_box(simple_puzzle):
    game = Boxoban(simple_puzzle)
    assert game.take_action('down') is True
    expected_state = """\
#######
#     #
#     #
#  @  #
#  *  #
#     #
#######"""
    assert game.get_state() == expected_state
    assert game.player_pos == (3, 3)

def test_push_box_into_wall():
    puzzle = """\
#######
#   $@#
#     #
#######"""
    game = Boxoban(puzzle)
    # The player is at (1, 5), the box at (1, 4), wall at (1, 6)
    # Pushing the box left is valid. Pushing right is not.
    assert game.take_action('right') is False # trying to push box into wall
    assert game.get_state() == puzzle


def test_player_on_target():
    puzzle = """\
#######
#  .  #
#  @  #
#######"""
    game = Boxoban(puzzle)
    game.take_action('up')
    expected_state = """\
#######
#  +  #
#     #
#######"""
    assert game.get_state() == expected_state

def test_box_on_target_and_move_player():
    puzzle = """\
#######
#  *  #
#  @  #
#  .  #
#######"""
    game = Boxoban(puzzle)
    game.take_action('down')
    expected_state = """\
#######
#  *  #
#     #
#  +  #
#######"""
    assert game.get_state() == expected_state


def test_push_two_boxes():
    puzzle = """\
#######
# $$@ #
#     #
#######"""
    game = Boxoban(puzzle)
    assert game.take_action('left') is False
    assert game.get_state() == puzzle

def test_get_state(simple_puzzle):
    game = Boxoban(simple_puzzle)
    assert game.get_state() == simple_puzzle