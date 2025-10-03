import pytest
import json
from src.boxoban_mcp.game import BoxobanGame
from src.boxoban_mcp.game_interface import GameInterface


class TestGameInterface:
    """Test suite for the GameInterface class."""
    
    @pytest.fixture
    def simple_game(self):
        """Create a simple game for testing."""
        board_string = (
            "####\\n"
            "#@.#\\n"
            "#$ #\\n"
            "####"
        )
        return BoxobanGame(board_string)
    
    @pytest.fixture
    def complex_game(self):
        """Create a more complex game for testing."""
        board_string = (
            "#######\\n"
            "#     #\\n"
            "# $.$ #\\n"
            "#  @  #\\n"
            "# $.$ #\\n"
            "#     #\\n"
            "#######"
        )
        return BoxobanGame(board_string)
    
    def test_initialization(self, simple_game):
        """Test that GameInterface initializes correctly."""
        interface = GameInterface(simple_game)
        
        assert interface.game == simple_game
        assert interface.actions_taken == []
        assert interface.total_actions_attempted == 0
    
    def test_take_action_successful(self, simple_game):
        """Test taking a successful action."""
        interface = GameInterface(simple_game)
        
        result = interface.take_action("right")
        
        assert result["success"] is True
        # Player is on target after moving right, so it shows as '+'
        assert "+" in result["game_state"]
        assert interface.actions_taken == ["right"]
        assert interface.total_actions_attempted == 1
    
    def test_take_action_unsuccessful(self, simple_game):
        """Test taking an unsuccessful action."""
        interface = GameInterface(simple_game)
        
        # Try to move up into a wall
        result = interface.take_action("up")
        
        assert result["success"] is False
        assert interface.actions_taken == []  # No successful actions
        assert interface.total_actions_attempted == 1
    
    def test_take_action_invalid(self, simple_game):
        """Test taking an invalid action."""
        interface = GameInterface(simple_game)
        
        result = interface.take_action("invalid_action")
        
        assert result["success"] is False
        assert interface.actions_taken == []
        assert interface.total_actions_attempted == 1
    
    def test_take_action_list_all_successful(self, complex_game):
        """Test taking a list of actions where all are successful."""
        interface = GameInterface(complex_game)
        
        actions = ["up", "left", "down"]
        result = interface.take_action_list(actions)
        
        assert result["actions_sent"] == 3
        assert result["actions_taken"] == 3
        assert "@" in result["game_state"]
        assert interface.actions_taken == ["up", "left", "down"]
        assert interface.total_actions_attempted == 3
    
    def test_take_action_list_stops_at_illegal(self, simple_game):
        """Test that action list execution stops at first illegal action."""
        interface = GameInterface(simple_game)
        
        # Try to move: right (ok), left (ok back to start), left (illegal - wall)
        actions = ["right", "left", "left", "up", "down"]
        result = interface.take_action_list(actions)
        
        assert result["actions_sent"] == 5
        assert result["actions_taken"] == 2  # Only first two succeed
        assert interface.actions_taken == ["right", "left"]
        assert interface.total_actions_attempted == 3  # Attempted 3 before stopping
    
    def test_take_action_list_empty(self, simple_game):
        """Test taking an empty action list."""
        interface = GameInterface(simple_game)
        
        result = interface.take_action_list([])
        
        assert result["actions_sent"] == 0
        assert result["actions_taken"] == 0
        assert interface.actions_taken == []
        assert interface.total_actions_attempted == 0
    
    def test_return_full_game_state(self, simple_game):
        """Test returning full game state with action history."""
        interface = GameInterface(simple_game)
        
        # Take some actions
        interface.take_action("right")
        interface.take_action("up")  # Invalid action (wall)
        interface.take_action("down")
        
        result = interface.return_full_game_state()
        
        assert "game_state" in result
        assert result["total_actions_taken"] == 2  # Only successful actions
        assert result["actions"] == ["right", "down"]
        # Game state contains the board representation
        assert "#" in result["game_state"]
    
    def test_return_game_state(self, simple_game):
        """Test returning just the game state."""
        interface = GameInterface(simple_game)
        
        result = interface.return_game_state()
        
        assert "game_state" in result
        assert "@" in result["game_state"]
        assert len(result) == 1  # Only game_state key
    
    def test_reset_action_history(self, simple_game):
        """Test resetting action history."""
        interface = GameInterface(simple_game)
        
        # Take some actions
        interface.take_action("right")
        interface.take_action("down")
        
        # Reset
        interface.reset_action_history()
        
        assert interface.actions_taken == []
        assert interface.total_actions_attempted == 0
    
    def test_get_valid_moves(self, simple_game):
        """Test getting valid moves."""
        interface = GameInterface(simple_game)
        
        valid_moves = interface.get_valid_moves()
        
        assert isinstance(valid_moves, list)
        assert all(move in ["up", "down", "left", "right"] for move in valid_moves)
    
    def test_is_solved(self):
        """Test checking if game is solved."""
        # Create a very simple solvable puzzle - vertical corridor
        board_string = (
            "###\\n"
            "#@#\\n"
            "#$#\\n"
            "#.#\\n"
            "###"
        )
        game = BoxobanGame(board_string)
        interface = GameInterface(game)
        
        # Initially not solved
        assert interface.is_solved() is False
        
        # Simple solution: push box down onto target
        interface.take_action("down")   # Push box onto target
        
        assert interface.is_solved() is True
    
    def test_action_tracking_accuracy(self, complex_game):
        """Test that only successful actions are tracked."""
        interface = GameInterface(complex_game)
        
        # Mix of successful and unsuccessful actions
        interface.take_action("up")      # Success
        interface.take_action("up")      # Success
        interface.take_action("up")      # Fail (wall)
        interface.take_action("right")   # Success
        interface.take_action("right")   # Success (still space)
        interface.take_action("right")   # Fail (wall)
        
        assert len(interface.actions_taken) == 4
        assert interface.actions_taken == ["up", "up", "right", "right"]
        assert interface.total_actions_attempted == 6
    
    def test_json_serializable(self, simple_game):
        """Test that all return values are JSON serializable."""
        interface = GameInterface(simple_game)
        
        # Take some actions
        interface.take_action("right")
        interface.take_action_list(["down", "left"])
        
        # Test all methods that return dicts
        results = [
            interface.take_action("up"),
            interface.take_action_list(["left", "right"]),
            interface.return_full_game_state(),
            interface.return_game_state()
        ]
        
        for result in results:
            # Should not raise an exception
            json_str = json.dumps(result)
            assert isinstance(json_str, str)
    
    def test_action_history_immutability(self, simple_game):
        """Test that returned action history cannot be modified externally."""
        interface = GameInterface(simple_game)
        
        interface.take_action("right")
        interface.take_action("down")
        
        result = interface.return_full_game_state()
        returned_actions = result["actions"]
        
        # Try to modify the returned list
        returned_actions.append("fake_action")
        
        # Original should be unchanged
        assert interface.actions_taken == ["right", "down"]
        assert len(interface.actions_taken) == 2