import json
from typing import List, Tuple, Dict, Any
from .game import BoxobanGame


class GameInterface:
    """
    Interface class for BoxobanGame that tracks actions and provides JSON-based API.
    """
    
    def __init__(self, game: BoxobanGame):
        """
        Initialize the GameInterface with a BoxobanGame instance.
        
        Args:
            game: BoxobanGame instance to wrap
        """
        self.game = game
        self.actions_taken: List[str] = []  # Track successful actions only
        self.total_actions_attempted = 0
    
    def take_action(self, action: str) -> Dict[str, Any]:
        """
        Takes a single action and returns the updated game state and success status.
        
        Args:
            action: The action to take (up, down, left, right)
            
        Returns:
            Dict containing:
                - success: bool indicating if the action was successful
                - game_state: current game state as string
        """
        self.total_actions_attempted += 1
        success = self.game.take_action(action)
        
        if success:
            self.actions_taken.append(action)
        
        return {
            "success": success,
            "game_state": self.game.get_game_state()
        }
    
    def take_action_list(self, actions: List[str]) -> Dict[str, Any]:
        """
        Takes a list of actions and attempts to execute them in order.
        Stops at the first illegal action.
        
        Args:
            actions: List of actions to attempt
            
        Returns:
            Dict containing:
                - game_state: current game state as string
                - actions_sent: number of actions received
                - actions_taken: number of actions successfully executed
        """
        actions_sent = len(actions)
        actions_successfully_taken = 0
        
        for action in actions:
            self.total_actions_attempted += 1
            success = self.game.take_action(action)
            
            if success:
                self.actions_taken.append(action)
                actions_successfully_taken += 1
            else:
                # Stop at first illegal action
                break
        
        return {
            "game_state": self.game.get_game_state(),
            "actions_sent": actions_sent,
            "actions_taken": actions_successfully_taken
        }
    
    def return_full_game_state(self) -> Dict[str, Any]:
        """
        Returns the current game state with full action history.
        
        Returns:
            Dict containing:
                - game_state: current game state as string
                - total_actions_taken: total number of successful actions
                - actions: list of all successful actions taken
        """
        return {
            "game_state": self.game.get_game_state(),
            "total_actions_taken": len(self.actions_taken),
            "actions": self.actions_taken.copy()  # Return a copy to prevent external modification
        }
    
    def return_game_state(self) -> Dict[str, str]:
        """
        Returns the current game state as a JSON object.
        
        Returns:
            Dict containing:
                - game_state: current game state as string
        """
        return {
            "game_state": self.game.get_game_state()
        }
    
    def reset_action_history(self):
        """
        Resets the action history. Useful if you want to start tracking from a clean slate.
        """
        self.actions_taken = []
        self.total_actions_attempted = 0
    
    def get_valid_moves(self) -> List[str]:
        """
        Returns the list of valid moves from the current position.
        
        Returns:
            List of valid action strings
        """
        return self.game.get_valid_moves()
    
    def is_solved(self) -> bool:
        """
        Check if the game is solved.
        
        Returns:
            bool indicating if all boxes are on targets
        """
        return self.game.is_solved()