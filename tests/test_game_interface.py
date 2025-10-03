import pytest

from boxoban_mcp.game import BoxobanGame
from boxoban_mcp.game_interface import GameInterface


@pytest.fixture
def simple_push_game():
    board = "#####\\n#@$.#\\n#####"
    return BoxobanGame.load_game_from_string(board)


def test_take_action_tracks_success(simple_push_game):
    interface = GameInterface(simple_push_game)

    result = interface.take_action("right")

    assert result["success"] is True
    assert result["game_state"] == "#####\\n# @*#\\n#####"

    full_state = interface.return_full_game_state()
    assert full_state["total_actions_taken"] == 1
    assert full_state["actions_taken"] == ["right"]


def test_take_action_records_only_successful(simple_push_game):
    interface = GameInterface(simple_push_game)

    result = interface.take_action("left")

    assert result["success"] is False
    assert result["game_state"] == "#####\\n#@$.#\\n#####"

    full_state = interface.return_full_game_state()
    assert full_state["total_actions_taken"] == 0
    assert full_state["actions_taken"] == []


def test_take_action_list_stops_on_invalid(simple_push_game):
    interface = GameInterface(simple_push_game)

    response = interface.take_action_list(["right", "right"])

    assert response["actions_requested"] == 2
    assert response["actions_executed"] == 1
    assert response["game_state"] == "#####\\n# @*#\\n#####"

    full_state = interface.return_full_game_state()
    assert full_state["actions_taken"] == ["right"]
    assert full_state["total_actions_taken"] == 1

    state_only = interface.return_game_state()
    assert state_only == {"game_state": "#####\\n# @*#\\n#####"}
