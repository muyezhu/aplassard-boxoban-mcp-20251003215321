import json
from .game import BoxobanGame
import numpy as np
from scipy.optimize import linear_sum_assignment

class GameInterface:
    def __init__(self, game: BoxobanGame):
        """
        Initializes the GameInterface with a BoxobanGame instance.

        Args:
            game: An instance of the BoxobanGame class.
        """
        self.game = game
        self.actions_taken_list = []
        # self.total_actions_taken_count = 0  <- This line is removed

    def take_action(self, action: str) -> dict: # Changed return type hint
        """
        Attempts to take a single action in the game.

        Args:
            action: The action string (e.g., 'up', 'down', 'left', 'right').

        Returns:
            A dictionary containing:
                - "game_state": The current game state (string) after the action.
                - "success": A boolean indicating if the action was successful.
        """
        success = self.game.take_action(action)
        if success:
            self.actions_taken_list.append(action)
            # The line incrementing total_actions_taken_count is removed
        return {"game_state": self.game.get_game_state(), "success": success}

    def take_action_list(self, actions: list[str]) -> dict:
        """
        Attempts to take a list of actions sequentially. Stops if an illegal action is encountered.

        Args:
            actions: A list of action strings.

        Returns:
            A dictionary containing:
                - "current_game_state": The game state after the last attempted action.
                - "actions_sent": The total number of actions in the input list.
                - "actions_taken": The number of actions successfully taken.
        """
        actions_attempted = len(actions)
        actions_successful = 0
        current_game_state = self.game.get_game_state()

        for action_item in actions: # Renamed 'action' to 'action_item' to avoid conflict with method name
            result_dict = self.take_action(action_item) # Now returns a dict
            current_game_state = result_dict["game_state"]
            if result_dict["success"]:
                actions_successful += 1
            else:
                break

        return {
            "current_game_state": current_game_state,
            "actions_sent": actions_attempted,
            "actions_taken": actions_successful
        }

    def return_full_game_state(self) -> dict:
        """
        Returns the current game state, total number of actions successfully taken,
        and the list of actions that have been successfully taken.

        Returns:
            A dictionary containing:
                - "current_game_state": The current string representation of the game board.
                - "total_actions_successfully_taken": The total count of successful actions.
                - "list_of_actions_successfully_taken": The list of successful action strings.
        """
        return {
            "current_game_state": self.game.get_game_state(),
            "total_actions_successfully_taken": len(self.actions_taken_list), # Updated to use len()
            "list_of_actions_successfully_taken": self.actions_taken_list
        }

    def return_game_state(self) -> dict:
        """
        Returns the current game state as a JSON object.

        Returns:
            A dictionary containing:
                - "current_game_state": The current string representation of the game board.
        """
        return {
            "current_game_state": self.game.get_game_state()
        }

    def get_heuristic_score(self) -> int:
        """
        Calculates a heuristic score for the current board state.

        The score is the minimum possible sum of Manhattan distances required to move
        each box to a unique goal location, ignoring all obstacles like walls.
        A lower score is better. A score of 0 means the game is won.

        Returns:
            int: The calculated heuristic score.
        """
        # 1. Identify locations of boxes and goals
        box_locs = []
        goal_locs = list(self.game._targets) # Get goal locations from the game instance

        board = self.game.board
        for r, row in enumerate(board):
            for c, char in enumerate(row):
                if char == self.game.BOX:
                    box_locs.append((r, c))

        # If there are no boxes, the game is solved. Score is 0.
        if not box_locs:
            return 0
            
        # It's impossible to win if there are not enough goals for the boxes
        if len(box_locs) != len(goal_locs):
            return float('inf') # Return infinity for an impossible state

        # 2. Define the distance metric
        def manhattan_distance(p1, p2):
            return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])

        # 3. Create a cost matrix
        num_boxes = len(box_locs)
        cost_matrix = np.zeros((num_boxes, num_boxes), dtype=int)

        for i in range(num_boxes):
            for j in range(num_boxes):
                cost_matrix[i, j] = manhattan_distance(box_locs[i], goal_locs[j])
                
        # 4. Solve the assignment problem
        row_ind, col_ind = linear_sum_assignment(cost_matrix)
        
        # 5. Calculate the total score from the optimal assignments
        min_total_distance = cost_matrix[row_ind, col_ind].sum()
        
        return int(min_total_distance)
