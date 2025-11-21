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
        boxes = []
        board = self.game.board
        for r, row in enumerate(board):
            for c, char in enumerate(row):
                if char == self.game.BOX:
                    boxes.append((r, c))

        # If there are no boxes, the game is solved
        if not boxes:
            return 0

        targets = list(self.game._targets)

        # If more boxes than target, game is impossible
        if len(boxes) != len(targets):
            return float('inf')

        def manhattan_distance(box, target):
            return abs(box[0] - target[0]) + abs(box[1] - target[1])

        # Build cost matrix
        num_boxes = len(boxes)
        cost_matrix = np.zeros((num_boxes, num_boxes), dtype=int)
        for i in range(num_boxes):
            for j in range(num_boxes):
                cost_matrix[i, j] = manhattan_distance(boxes[i], targets[j])

        # Identify optimal pairings and calculate score
        r, c = linear_sum_assignment(cost_matrix)
        score = cost_matrix[r, c].sum()

        return int(score)
