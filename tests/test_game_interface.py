import pytest
from boxoban_mcp.game import BoxobanGame
from boxoban_mcp.game_interface import GameInterface

def test_get_heuristic_score():
    """
    Tests the get_heuristic_score method with a known board state.
    """
    # This board state is taken from the user's example.
    # Boxes are at (2, 2) and (2, 4)
    # Goals are at (1, 1) and (3, 3)
    # Optimal assignment: (2,2)->(1,1) [dist=2] and (2,4)->(3,3) [dist=2]. Total = 4
    # A suboptimal assignment would be (2,2)->(3,3) [dist=2] and (2,4)->(1,1) [dist=4]. Total = 6
    level_state = """\
#######
#.    #
# $#$ #
#  . @#
#######"""
    
    game = BoxobanGame.load_game_from_string(level_state)
    interface = GameInterface(game)
    
    # The expected score is 4, as calculated in the user's notes
    expected_score = 4
    actual_score = interface.get_heuristic_score()
    
    assert actual_score == expected_score, f"Expected score {expected_score}, but got {actual_score}"

def test_get_heuristic_score_solved():
    """
    Tests the get_heuristic_score method for a solved board (score should be 0).
    """
    level_state = """\
#######
#*#
#  *   #
#   @  #
#######"""
    
    game = BoxobanGame.load_game_from_string(level_state)
    interface = GameInterface(game)
    
    expected_score = 0
    actual_score = interface.get_heuristic_score()
    
    assert actual_score == expected_score, f"Expected score {expected_score} for a solved board, but got {actual_score}"

def test_get_heuristic_score_no_boxes():
    """
    Tests the get_heuristic_score method for a board with no boxes (score should be 0).
    """
    level_state = """\
#######
#.#
#      #
#   @  #
#######"""
    
    game = BoxobanGame.load_game_from_string(level_state)
    interface = GameInterface(game)
    
    expected_score = 0
    actual_score = interface.get_heuristic_score()
    
    assert actual_score == expected_score, f"Expected score {expected_score} for a board with no boxes, but got {actual_score}"