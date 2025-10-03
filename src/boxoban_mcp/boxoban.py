import os

class Boxoban:
    def __init__(self, puzzle_string):
        self.original_puzzle = puzzle_string
        self.load_puzzle(puzzle_string)

    def load_puzzle(self, puzzle_string):
        self.grid = [list(row) for row in puzzle_string.strip().split('\n')]
        self.rows = len(self.grid)
        self.cols = len(self.grid[0])
        self.player_pos = self._find_player()
        self.target_pos = self._find_targets()

    def _find_player(self):
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] in ['@', '+']:
                    return (r, c)
        return None

    def _find_targets(self):
        targets = set()

        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] in ['.', '*', '+']:
                    targets.add((r, c))
        
        return targets

    @classmethod
    def from_string(cls, puzzle_string):
        return cls(puzzle_string)

    @classmethod
    def from_file(cls, file_path, puzzle_num=0):
        with open(file_path, 'r') as f:
            content = f.read()
        
        # Puzzles are separated by ';'. We split the content by this delimiter.
        puzzles = content.strip().split(';')
        # Filter out any empty strings that may result from leading/trailing semicolons
        puzzles = [p.strip() for p in puzzles if p.strip()]

        for puzzle in puzzles:
            try:
                # The first line of each puzzle chunk is the puzzle number.
                header, *body = puzzle.split('\n')
                if int(header.strip()) == puzzle_num:
                    puzzle_string = '\n'.join(body)
                    return cls(puzzle_string)
            except (ValueError, IndexError):
                # This handles cases where a chunk is not a valid puzzle (e.g., empty lines)
                continue

        raise ValueError(f"Puzzle with number {puzzle_num} not found in {file_path}")

    @classmethod
    def from_params(cls, difficulty, split, file_num, puzzle_num):
        if difficulty == 'hard':
            # 'hard' puzzles don't have a train/valid split.
            file_path = f"puzzles/hard/{str(file_num).zfill(3)}.txt"
        else:
            if not split:
                raise ValueError("A 'split' (e.g., 'train', 'valid') must be provided for this difficulty.")
            file_path = f"puzzles/{difficulty}/{split}/{str(file_num).zfill(3)}.txt"
        
        return cls.from_file(file_path, puzzle_num)

    def get_state(self):
        return '\n'.join([''.join(row) for row in self.grid])

    def valid_moves(self):
        moves = []
        for move in ['up', 'down', 'left', 'right']:
            if self._is_legal_move(move):
                moves.append(move)
        return moves

    def _is_legal_move(self, action):
        r, c = self.player_pos
        dr, dc = {'up': (-1, 0), 'down': (1, 0), 'left': (0, -1), 'right': (0, 1)}[action]
        nr, nc = r + dr, c + dc

        if not (0 <= nr < self.rows and 0 <= nc < self.cols):
            return False

        next_cell = self.grid[nr][nc]

        if next_cell == '#':
            return False
        
        if next_cell in ['$', '*']:
            nnr, nnc = nr + dr, nc + dc
            if not (0 <= nnr < self.rows and 0 <= nnc < self.cols):
                return False
            
            next_next_cell = self.grid[nnr][nnc]
            if next_next_cell in ['#', '$', '*']:
                return False
        
        return True

    def take_action(self, action):
        if not self._is_legal_move(action):
            return False

        r, c = self.player_pos
        dr, dc = {'up': (-1, 0), 'down': (1, 0), 'left': (0, -1), 'right': (0, 1)}[action]
        nr, nc = r + dr, c + dc

        # Current player cell
        if (r, c) in self.target_pos:
            self.grid[r][c] = '.'
        else:
            self.grid[r][c] = ' '
        
        # Cell player is moving to
        if self.grid[nr][nc] in ['$', '*']:
            nnr, nnc = nr + dr, nc + dc
            
            # Box's new cell
            if (nnr, nnc) in self.target_pos:
                self.grid[nnr][nnc] = '*'
            else:
                self.grid[nnr][nnc] = '$'
            
            # Player's new cell (where box was)
            if (nr, nc) in self.target_pos:
                self.grid[nr][nc] = '+'
            else:
                self.grid[nr][nc] = '@'

        else:
            if (nr, nc) in self.target_pos:
                self.grid[nr][nc] = '+'
            else:
                self.grid[nr][nc] = '@'
        
        self.player_pos = (nr, nc)
        return True