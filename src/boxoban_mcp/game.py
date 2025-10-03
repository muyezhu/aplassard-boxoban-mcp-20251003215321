"""Core game logic for interacting with Boxoban puzzles."""
from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, Iterable, List, Optional, Sequence, Set, Tuple

Coordinate = Tuple[int, int]


class BoxobanGame:
    """In-memory representation of a single Boxoban level.

    The class exposes helpers to evaluate which moves are currently legal,
    mutate the state by applying an action and to construct an instance from
    different data sources such as raw puzzle strings or the dataset files
    shipped with the repository.
    """

    DIRECTIONS: ClassVar[Dict[str, Coordinate]] = {
        "up": (-1, 0),
        "down": (1, 0),
        "left": (0, -1),
        "right": (0, 1),
    }

    BOX_ON_GOAL: ClassVar[str] = "*"
    PLAYER_ON_GOAL: ClassVar[str] = "+"

    def __init__(
        self,
        *,
        width: int,
        height: int,
        walls: Set[Coordinate],
        goals: Set[Coordinate],
        boxes: Set[Coordinate],
        player: Coordinate,
    ) -> None:
        self._width = width
        self._height = height
        self._walls = set(walls)
        self._goals = set(goals)
        self._boxes = set(boxes)
        self._player = player

    # ------------------------------------------------------------------
    # Factory helpers
    # ------------------------------------------------------------------
    @classmethod
    def from_string(cls, puzzle: str) -> "BoxobanGame":
        """Create a game instance from a single puzzle string."""

        lines = cls._normalise_puzzle_lines(puzzle)
        if not lines:
            raise ValueError("The provided puzzle string is empty.")

        parse_result = cls._parse_lines(lines)
        return cls(**parse_result)

    @classmethod
    def from_file(
        cls,
        path: str | Path,
        *,
        puzzle_number: Optional[int] = None,
        puzzle_index: Optional[int] = None,
    ) -> "BoxobanGame":
        """Create a game instance from a dataset file.

        Parameters
        ----------
        path:
            Path to a text file that stores multiple puzzles. Entries are
            expected to follow the format that ships with the original
            Boxoban dataset.
        puzzle_number:
            Optional identifier that matches the value shown after the
            semicolon (e.g. ``; 12``) in the data files. If provided this
            value takes precedence over ``puzzle_index``.
        puzzle_index:
            Optional zero-based index selecting the puzzle when
            ``puzzle_number`` is omitted. Defaults to the first puzzle.
        """

        file_path = Path(path)
        if not file_path.exists():
            raise FileNotFoundError(f"Puzzle file not found: {file_path}")

        puzzles = cls._parse_puzzle_file(file_path.read_text().splitlines())
        if not puzzles:
            raise ValueError(f"No puzzles were found in {file_path}")

        if puzzle_number is not None:
            for number, puzzle in puzzles:
                if number == puzzle_number:
                    return cls.from_string(puzzle)
            raise ValueError(
                f"Puzzle number {puzzle_number} was not found in {file_path}"
            )

        if puzzle_index is None:
            puzzle_index = 0

        try:
            _, puzzle_string = puzzles[puzzle_index]
        except IndexError as exc:
            raise ValueError(
                f"Puzzle index {puzzle_index} is out of range for {file_path}"
            ) from exc
        return cls.from_string(puzzle_string)

    @classmethod
    def from_dataset(
        cls,
        difficulty: str,
        split: str,
        file_id: str | int,
        puzzle_number: int,
    ) -> "BoxobanGame":
        """Create a game from the repository's built-in dataset files."""

        repo_root = Path(__file__).resolve().parents[2]

        if isinstance(file_id, int):
            file_name = f"{file_id:03d}.txt"
        else:
            file_name = str(file_id)
            if not file_name.endswith(".txt"):
                file_name = f"{file_name}.txt"

        dataset_path = repo_root / "puzzles" / difficulty / split / file_name
        return cls.from_file(dataset_path, puzzle_number=puzzle_number)

    # ------------------------------------------------------------------
    # Core game operations
    # ------------------------------------------------------------------
    def valid_moves(self) -> List[str]:
        """Return the list of legal actions from the current state."""

        moves: List[str] = []
        for action, delta in self.DIRECTIONS.items():
            if self._is_move_legal(delta):
                moves.append(action)
        return moves

    def take_action(self, action: str) -> bool:
        """Attempt to apply an action to the game state.

        Returns ``True`` when the move was legal and the state was mutated.
        When the action is illegal the state remains unchanged and ``False``
        is returned. Unknown actions raise ``ValueError``.
        """

        if action not in self.DIRECTIONS:
            raise ValueError(f"Unknown action: {action}")

        delta = self.DIRECTIONS[action]
        if not self._is_move_legal(delta):
            return False

        next_position = self._add(self._player, delta)
        if next_position in self._boxes:
            box_destination = self._add(next_position, delta)
            self._boxes.remove(next_position)
            self._boxes.add(box_destination)
        self._player = next_position
        return True

    def get_state(self) -> str:
        """Return the textual representation of the current game state."""

        rows: List[List[str]] = []
        for row in range(self._height):
            row_cells: List[str] = []
            for col in range(self._width):
                coordinate = (row, col)
                if coordinate in self._walls:
                    row_cells.append("#")
                elif coordinate == self._player:
                    row_cells.append(
                        self.PLAYER_ON_GOAL if coordinate in self._goals else "@"
                    )
                elif coordinate in self._boxes:
                    row_cells.append(
                        self.BOX_ON_GOAL if coordinate in self._goals else "$"
                    )
                elif coordinate in self._goals:
                    row_cells.append(".")
                else:
                    row_cells.append(" ")
            rows.append("".join(row_cells))
        return "\n".join(rows)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _normalise_puzzle_lines(puzzle: str) -> List[str]:
        lines = puzzle.splitlines()
        # Remove leading/trailing empty lines that may surround the puzzle
        while lines and not lines[0].strip():
            lines.pop(0)
        while lines and not lines[-1].strip():
            lines.pop()
        return lines

    @classmethod
    def _parse_lines(cls, lines: Sequence[str]) -> Dict[str, object]:
        height = len(lines)
        width = max((len(line) for line in lines), default=0)

        walls: Set[Coordinate] = set()
        goals: Set[Coordinate] = set()
        boxes: Set[Coordinate] = set()
        player: Optional[Coordinate] = None

        for row, line in enumerate(lines):
            for col in range(width):
                char = line[col] if col < len(line) else " "
                position = (row, col)
                if char == "#":
                    walls.add(position)
                elif char == ".":
                    goals.add(position)
                elif char == "$":
                    boxes.add(position)
                elif char == "@":
                    if player is not None:
                        raise ValueError("Multiple player positions detected.")
                    player = position
                elif char == cls.BOX_ON_GOAL:
                    boxes.add(position)
                    goals.add(position)
                elif char == cls.PLAYER_ON_GOAL:
                    if player is not None:
                        raise ValueError("Multiple player positions detected.")
                    player = position
                    goals.add(position)
                elif char == " ":
                    continue
                else:
                    raise ValueError(f"Unsupported character '{char}' in puzzle.")

        if player is None:
            raise ValueError("No player position was found in the puzzle.")

        return {
            "width": width,
            "height": height,
            "walls": walls,
            "goals": goals,
            "boxes": boxes,
            "player": player,
        }

    @classmethod
    def _parse_puzzle_file(cls, lines: Iterable[str]) -> List[Tuple[int, str]]:
        puzzles: List[Tuple[int, str]] = []
        current_lines: List[str] = []
        current_number: Optional[int] = None

        def flush() -> None:
            nonlocal current_lines, current_number
            if current_lines and current_number is not None:
                puzzles.append((current_number, "\n".join(current_lines)))
                current_lines = []
                current_number = None

        for raw_line in lines:
            line = raw_line.rstrip("\n")
            if line.startswith(";"):
                flush()
                try:
                    current_number = int(line[1:].strip())
                except ValueError as exc:
                    raise ValueError(f"Invalid puzzle header: {line}") from exc
                continue

            if not line.strip():
                flush()
                continue

            current_lines.append(line)

        flush()
        return puzzles

    def _is_move_legal(self, delta: Coordinate) -> bool:
        target = self._add(self._player, delta)
        if not self._within_bounds(target) or target in self._walls:
            return False

        if target in self._boxes:
            destination = self._add(target, delta)
            if not self._within_bounds(destination):
                return False
            if destination in self._walls or destination in self._boxes:
                return False
        return True

    def _within_bounds(self, position: Coordinate) -> bool:
        row, col = position
        return 0 <= row < self._height and 0 <= col < self._width

    @staticmethod
    def _add(a: Coordinate, b: Coordinate) -> Coordinate:
        return a[0] + b[0], a[1] + b[1]

    # Read-only helpers -------------------------------------------------
    @property
    def width(self) -> int:
        return self._width

    @property
    def height(self) -> int:
        return self._height

    @property
    def player(self) -> Coordinate:
        return self._player

    @property
    def boxes(self) -> Set[Coordinate]:
        return set(self._boxes)

    @property
    def goals(self) -> Set[Coordinate]:
        return set(self._goals)

    @property
    def walls(self) -> Set[Coordinate]:
        return set(self._walls)
