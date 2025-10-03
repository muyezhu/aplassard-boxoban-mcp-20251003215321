"""High-level interface for interacting with a :class:`BoxobanGame` instance."""
from __future__ import annotations

from typing import Dict, Iterable, List

from .game import BoxobanGame


class GameInterface:
    """Provide a thin wrapper around :class:`BoxobanGame` with bookkeeping.

    The interface keeps track of the actions that were actually executed on the
    underlying game instance and exposes convenience methods that operate on
    single actions or batches of actions.  All public methods return plain
    ``dict`` objects so that the results can be serialised to JSON by callers
    if needed.
    """

    def __init__(self, game: BoxobanGame) -> None:
        self._game = game
        self._actions_taken: List[str] = []

    def _apply_action(self, action: str) -> bool:
        """Attempt to apply ``action`` to the underlying game.

        Returns ``True`` if the action was executed and ``False`` otherwise. The
        action is recorded in the internal history only when it succeeds.
        """

        success = self._game.take_action(action)
        if success:
            self._actions_taken.append(action)
        return success

    def take_action(self, action: str) -> Dict[str, object]:
        """Execute a single action and report the resulting game state."""

        success = self._apply_action(action)
        return {
            "game_state": self._game.get_game_state(),
            "success": success,
        }

    def take_action_list(self, actions: Iterable[str]) -> Dict[str, object]:
        """Attempt to execute a sequence of actions.

        Iteration stops as soon as an invalid/illegal action is encountered.
        The response summarises how many actions were requested versus how many
        were actually executed.
        """

        requested_actions = list(actions)

        actions_executed = 0
        for action in requested_actions:
            if not self._apply_action(action):
                break
            actions_executed += 1

        return {
            "game_state": self._game.get_game_state(),
            "actions_requested": len(requested_actions),
            "actions_executed": actions_executed,
        }

    def return_full_game_state(self) -> Dict[str, object]:
        """Return the game state along with action history metadata."""

        return {
            "game_state": self._game.get_game_state(),
            "total_actions_taken": len(self._actions_taken),
            "actions_taken": list(self._actions_taken),
        }

    def return_game_state(self) -> Dict[str, object]:
        """Return only the current game state."""

        return {"game_state": self._game.get_game_state()}
