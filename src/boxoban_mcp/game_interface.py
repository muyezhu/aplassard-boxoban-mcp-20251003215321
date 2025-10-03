import json
from .game import BoxobanGame

class GameInterface:
    def __init__(self, game: BoxobanGame):
        self.game = game
        self.actions_taken = []

    def take_action(self, action: str):
        success = self.game.take_action(action)
        if success:
            self.actions_taken.append(action)
        return self.game.get_game_state(), success

    def take_action_list(self, actions: list):
        actions_sent_count = len(actions)
        actions_taken_count = 0
        for action in actions:
            success = self.game.take_action(action)
            if success:
                self.actions_taken.append(action)
                actions_taken_count += 1
            else:
                break
        return json.dumps({
            "game_state": self.game.get_game_state(),
            "actions_sent": actions_sent_count,
            "actions_taken": actions_taken_count
        })

    def return_full_game_state(self):
        return json.dumps({
            "game_state": self.game.get_game_state(),
            "total_actions_taken": len(self.actions_taken),
            "actions": self.actions_taken
        })

    def return_game_state(self):
        return json.dumps({
            "game_state": self.game.get_game_state()
        })