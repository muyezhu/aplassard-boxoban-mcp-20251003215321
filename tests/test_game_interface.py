import pytest

from src.boxoban_mcp.game import BoxobanGame
from src.boxoban_mcp.game_interface import GameInterface

@pytest.fixture
def set_up():
    """Set up a new game and interface for each test."""
    initial_board_string = ("#####\\n"
                         "#@$ #\\n"
                         "# . #\\n"
                         "#####")
    game = BoxobanGame(initial_board_string)
    interface = GameInterface(game)

    return initial_board_string, interface

def test_take_action_valid(set_up):
    """Test taking a single valid action."""
    _, interface = set_up
    state, success = interface.take_action('right')
    assert success
    assert len(interface.actions_taken) == 1
    assert interface.actions_taken == ['right']
    # Player pushes box to the right
    expected_state = ("#####\\n"
                      "# @$#\\n"
                      "# . #\\n"
                      "#####")
    assert state == expected_state

def test_take_action_invalid(set_up):
    """Test taking a single invalid action."""
    initial_board_string, interface = set_up
    # Trying to move into a wall
    state, success = interface.take_action('left')
    assert success == False
    assert len(interface.actions_taken) == 0
    # State should not change
    assert state == initial_board_string

def test_take_action_list_all_valid(set_up):
    """Test a list of actions that are all valid."""
    _, interface = set_up
    actions = ['right', 'down']
    result = interface.take_action_list(actions)

    assert result['actions_sent'] == 2
    assert result['actions_taken'] == 2
    assert interface.actions_taken == actions

    # After 'right', then 'down'
    expected_state = ("#####\\n"
                      "#  $#\\n"
                      "# + #\\n"
                      "#####") # Player is on a target
    assert result['game_state'] == expected_state

def test_take_action_list_stops_on_invalid(set_up):
    """Test a list of actions that stops at an invalid move."""
    _, interface = set_up
    actions = ['right', 'up', 'down'] # 'up' is invalid (wall)
    result = interface.take_action_list(actions)

    assert result['actions_sent'] == 3
    assert result['actions_taken'] == 1
    assert interface.actions_taken == ['right']

    # State after the first valid move 'right'
    expected_state = ("#####\\n"
                      "# @$#\\n"
                      "# . #\\n"
                      "#####")
    assert result['game_state'] == expected_state

def test_return_game_state(set_up):
    """Test the simple game state return function."""
    initial_board_string, interface = set_up
    result = interface.return_game_state()

    assert result['game_state'] == initial_board_string

def test_return_full_game_state(set_up):
    """Test the full game state return function."""
    _, interface = set_up
    interface.take_action('right')
    interface.take_action('down')

    result = interface.return_full_game_state()

    assert result['num_actions_taken'] == 2
    assert result['actions_taken'] == ['right', 'down']

    expected_state = ("#####\\n"
                      "#  $#\\n"
                      "# + #\\n"
                      "#####")
    assert result['game_state'] == expected_state

def test_action_history_is_tracked_correctly(set_up):
    """Verify action history is correctly tracked across different calls."""
    _, interface = set_up
    interface.take_action('right')
    interface.take_action_list(['down', 'left', 'left', 'up']) # 'left' is valid after 'down', but the second 'left' is invalid
    assert interface.actions_taken == ['right', 'down', 'left'] #neither the second 'left' nor 'up' should be included
    assert len(interface.actions_taken) == 3
