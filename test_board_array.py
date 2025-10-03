#!/usr/bin/env python3

import sys
import os

# Add the src directory to path to import boxoban_mcp
sys.path.insert(0, '/workspace/src')

import boxoban_mcp
import numpy as np

# Load the specific puzzle mentioned by the user
game = boxoban_mcp.BoxobanGame.load_game_from_params(
    difficulty="medium", 
    split="train", 
    puzzle_set_num=0, 
    puzzle_num=42
)

print("=" * 50)
print("Checking what's in the board array vs displayed state")
print("=" * 50)

# Get the displayed state
state_lines = game.get_game_state().split('\n')

print("\nComparing display vs internal board:")
print("(Note: internal board stores base characters, targets are tracked separately)")
print()

for r in range(game.board.shape[0]):
    print(f"Row {r}:")
    print(f"  Display:  {repr(state_lines[r])}")
    print(f"  Internal: ", end="")
    for c in range(game.board.shape[1]):
        print(chr(game.board[r, c]), end="")
    print()
    
    # Show any differences
    for c in range(game.board.shape[1]):
        display_char = state_lines[r][c]
        internal_char = chr(game.board[r, c])
        if display_char != internal_char:
            is_target = (r, c) in game._targets
            print(f"    Diff at ({r},{c}): display='{display_char}', internal='{internal_char}', is_target={is_target}")

print("\n" + "=" * 50)
print("Now let's check what happens after a LEFT move:")
print("=" * 50)

# Simulate the left move
temp_board = game.board.copy()
simulated_board, new_player_pos = game._simulate_move_on_temp_board(temp_board, game.player_pos, 'left')

print("\nAfter LEFT move, checking positions around box at (7,3):")
positions_to_check = [
    (6, 3, "Above"),
    (8, 3, "Below"), 
    (7, 2, "Left"),
    (7, 4, "Right")
]

for r, c, direction in positions_to_check:
    char_ord = simulated_board[r, c]
    char = chr(char_ord)
    is_wall = (char_ord == game.ORD_WALL)
    is_target = (r, c) in game._targets
    print(f"  {direction} ({r},{c}): '{char}' (ord={char_ord}) - wall={is_wall}, target={is_target}")

# Now let's trace through the actual deadlock detection
print("\n" + "=" * 50)
print("Tracing through deadlock detection:")
print("=" * 50)

def trace_deadlock(board, targets):
    print("Checking all boxes for deadlocks...")
    
    def is_wall(r, c):
        if not (0 <= r < board.shape[0] and 0 <= c < board.shape[1]):
            return True
        result = board[r, c] == game.ORD_WALL
        return result
    
    for r in range(board.shape[0]):
        for c in range(board.shape[1]):
            if board[r, c] == game.ORD_BOX:
                print(f"\n  Box at ({r}, {c}):")
                
                # If on target, skip
                if (r, c) in targets:
                    print(f"    On target - skip")
                    continue
                
                # Check corner deadlock
                corners = [
                    (is_wall(r - 1, c) and is_wall(r, c - 1), "top-left"),
                    (is_wall(r - 1, c) and is_wall(r, c + 1), "top-right"),
                    (is_wall(r + 1, c) and is_wall(r, c - 1), "bottom-left"),
                    (is_wall(r + 1, c) and is_wall(r, c + 1), "bottom-right"),
                ]
                
                for is_corner, corner_name in corners:
                    if is_corner:
                        print(f"    DEADLOCK: In {corner_name} corner!")
                        return True
                
                # Check frozen against wall
                north_wall = is_wall(r - 1, c)
                south_wall = is_wall(r + 1, c)
                west_wall = is_wall(r, c - 1)
                east_wall = is_wall(r, c + 1)
                
                print(f"    Walls: N={north_wall}, S={south_wall}, W={west_wall}, E={east_wall}")
                
                if north_wall or south_wall:
                    print(f"    Against N/S wall, checking horizontal escape...")
                    can_escape = False
                    
                    # Check left
                    temp_c = c
                    while temp_c - 1 >= 0 and board[r, temp_c - 1] != game.ORD_WALL:
                        if (r, temp_c - 1) in targets:
                            print(f"      Found target at ({r}, {temp_c - 1})")
                            can_escape = True
                            break
                        if board[r, temp_c - 1] == game.ORD_BOX:
                            print(f"      Blocked by box at ({r}, {temp_c - 1})")
                            break
                        temp_c -= 1
                    
                    # Check right
                    if not can_escape:
                        temp_c = c
                        while temp_c + 1 < board.shape[1] and board[r, temp_c + 1] != game.ORD_WALL:
                            if (r, temp_c + 1) in targets:
                                print(f"      Found target at ({r}, {temp_c + 1})")
                                can_escape = True
                                break
                            if board[r, temp_c + 1] == game.ORD_BOX:
                                print(f"      Blocked by box at ({r}, {temp_c + 1})")
                                break
                            temp_c += 1
                    
                    if not can_escape:
                        print(f"    DEADLOCK: Frozen against N/S wall!")
                        return True
    
    return False

is_deadlock = trace_deadlock(simulated_board, game._targets)
print(f"\nResult: {'DEADLOCK' if is_deadlock else 'No deadlock'}")