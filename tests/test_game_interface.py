import unittest
import json
from src.boxoban_mcp.game import BoxobanGame
from src.boxoban_mcp.game_interface import GameInterface

class TestGameInterface(unittest.TestCase):

    def setUp(self):
        """Set up a new game and interface for each test."""
        self.board_string = "#####\\n#@$ #\\n# . #\\n#####"
        self.game = BoxobanGame(self.board_string)
        self.interface = GameInterface(self.game)

    def test_take_action_valid(self):
        """Test taking a single valid action."""
        state, success = self.interface.take_action('right')
        self.assertTrue(success)
        self.assertEqual(len(self.interface.actions_taken), 1)
        self.assertEqual(self.interface.actions_taken[0], 'right')
        # Player pushes box to the right
        expected_state = "#####\\n# @$#\\n# . #\\n#####"
        self.assertEqual(state, expected_state)

    def test_take_action_invalid(self):
        """Test taking a single invalid action."""
        # Trying to move into a wall
        state, success = self.interface.take_action('left')
        self.assertFalse(success)
        self.assertEqual(len(self.interface.actions_taken), 0)
        # State should not change
        self.assertEqual(state, self.game.get_game_state())

    def test_take_action_list_all_valid(self):
        """Test a list of actions that are all valid."""
        actions = ['right', 'down']
        result_json = self.interface.take_action_list(actions)
        result = json.loads(result_json)

        self.assertEqual(result['actions_sent'], 2)
        self.assertEqual(result['actions_taken'], 2)
        self.assertEqual(self.interface.actions_taken, actions)

        # After 'right', then 'down'
        expected_state = "#####\\n#  $#\\n# + #\\n#####" # Player is on a target
        self.assertEqual(result['game_state'], expected_state)

    def test_take_action_list_stops_on_invalid(self):
        """Test a list of actions that stops at an invalid move."""
        actions = ['right', 'up', 'down'] # 'up' is invalid (wall)
        result_json = self.interface.take_action_list(actions)
        result = json.loads(result_json)

        self.assertEqual(result['actions_sent'], 3)
        self.assertEqual(result['actions_taken'], 1)
        self.assertEqual(self.interface.actions_taken, ['right'])

        # State after the first valid move 'right'
        expected_state = "#####\\n# @$#\\n# . #\\n#####"
        self.assertEqual(result['game_state'], expected_state)

    def test_return_game_state(self):
        """Test the simple game state return function."""
        result_json = self.interface.return_game_state()
        result = json.loads(result_json)
        
        initial_state = "#####\\n#@$ #\\n# . #\\n#####"
        self.assertEqual(result['game_state'], initial_state)

    def test_return_full_game_state(self):
        """Test the full game state return function."""
        self.interface.take_action('right')
        self.interface.take_action('down')

        result_json = self.interface.return_full_game_state()
        result = json.loads(result_json)

        self.assertEqual(result['total_actions_taken'], 2)
        self.assertEqual(result['actions'], ['right', 'down'])

        expected_state = "#####\\n#  $#\\n# + #\\n#####"
        self.assertEqual(result['game_state'], expected_state)

    def test_action_history_is_tracked_correctly(self):
        """Verify action history is correctly tracked across different calls."""
        self.interface.take_action('right')
        self.interface.take_action_list(['down', 'left']) # 'left' is valid after 'down'

        self.assertEqual(self.interface.actions_taken, ['right', 'down', 'left'])
        self.assertEqual(len(self.interface.actions_taken), 3)

if __name__ == '__main__':
    unittest.main()