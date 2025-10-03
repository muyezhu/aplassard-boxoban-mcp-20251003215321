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
print("Original Puzzle State:")
print(game.get_game_state())
print("=" * 50)

# Function to convert board to string representation
def board_to_string(board, targets, player_pos=None):
    output_rows = []
    for r in range(board.shape[0]):
        row_str_parts = []
        for c in range(board.shape[1]):
            char_ord = board[r, c]
            is_target = (r, c) in targets
            
            if char_ord == game.ORD_PLAYER and is_target:
                row_str_parts.append(game.PLAYER_ON_TARGET)
            elif char_ord == game.ORD_BOX and is_target:
                row_str_parts.append(game.BOX_ON_TARGET)
            elif char_ord == game.ORD_TARGET:
                row_str_parts.append(game.TARGET)
            elif char_ord == game.ORD_EMPTY and is_target:
                row_str_parts.append(game.TARGET)
            else:
                row_str_parts.append(chr(char_ord))
        output_rows.append("".join(row_str_parts))
    return "\n".join(output_rows)

# Function to check specific deadlock conditions
def analyze_deadlock(board, targets, box_r, box_c):
    """Analyze why a box at (box_r, box_c) causes a deadlock."""
    
    def is_wall(r, c):
        if not (0 <= r < board.shape[0] and 0 <= c < board.shape[1]):
            return True
        return board[r, c] == game.ORD_WALL
    
    deadlock_reasons = []
    
    # Check if box is on a target
    if (box_r, box_c) in targets:
        return ["Box is on a target - no deadlock from this box"]
    
    # Check corner deadlock
    corners = [
        (is_wall(box_r - 1, box_c) and is_wall(box_r, box_c - 1), "top-left corner"),
        (is_wall(box_r - 1, box_c) and is_wall(box_r, box_c + 1), "top-right corner"),
        (is_wall(box_r + 1, box_c) and is_wall(box_r, box_c - 1), "bottom-left corner"),
        (is_wall(box_r + 1, box_c) and is_wall(box_r, box_c + 1), "bottom-right corner"),
    ]
    
    for is_corner, corner_name in corners:
        if is_corner:
            deadlock_reasons.append(f"Box is in {corner_name} (corner deadlock)")
    
    # Check frozen against wall
    if is_wall(box_r - 1, box_c) or is_wall(box_r + 1, box_c):
        # Check if can move horizontally to a target
        can_reach_target = False
        
        # Check left
        temp_c = box_c
        while temp_c - 1 >= 0 and board[box_r, temp_c - 1] != game.ORD_WALL:
            if (box_r, temp_c - 1) in targets:
                can_reach_target = True
                break
            if board[box_r, temp_c - 1] == game.ORD_BOX:
                break
            temp_c -= 1
        
        # Check right
        if not can_reach_target:
            temp_c = box_c
            while temp_c + 1 < board.shape[1] and board[box_r, temp_c + 1] != game.ORD_WALL:
                if (box_r, temp_c + 1) in targets:
                    can_reach_target = True
                    break
                if board[box_r, temp_c + 1] == game.ORD_BOX:
                    break
                temp_c += 1
        
        if not can_reach_target:
            deadlock_reasons.append("Box frozen against north/south wall with no horizontal target")
    
    if is_wall(box_r, box_c - 1) or is_wall(box_r, box_c + 1):
        # Check if can move vertically to a target
        can_reach_target = False
        
        # Check up
        temp_r = box_r
        while temp_r - 1 >= 0 and board[temp_r - 1, box_c] != game.ORD_WALL:
            if (temp_r - 1, box_c) in targets:
                can_reach_target = True
                break
            if board[temp_r - 1, box_c] == game.ORD_BOX:
                break
            temp_r -= 1
        
        # Check down
        if not can_reach_target:
            temp_r = box_r
            while temp_r + 1 < board.shape[0] and board[temp_r + 1, box_c] != game.ORD_WALL:
                if (temp_r + 1, box_c) in targets:
                    can_reach_target = True
                    break
                if board[temp_r + 1, box_c] == game.ORD_BOX:
                    break
                temp_r += 1
        
        if not can_reach_target:
            deadlock_reasons.append("Box frozen against east/west wall with no vertical target")
    
    return deadlock_reasons if deadlock_reasons else ["No specific deadlock found for this box"]

# Test each move
for move_name in ['left', 'right']:
    print(f"\n{'-' * 50}")
    print(f"Testing move: {move_name}")
    print(f"{'-' * 50}")
    
    # Simulate the move
    temp_board = game.board.copy()
    temp_player_pos = game.player_pos
    
    r_player, c_player = temp_player_pos
    dr, dc = game.ACTION_MAP[move_name]
    nr, nc = r_player + dr, c_player + dc
    
    if game.board[nr, nc] == game.ORD_BOX:
        # There's a box, let's simulate pushing it
        simulated_board, new_player_pos = game._simulate_move_on_temp_board(temp_board, temp_player_pos, move_name)
        
        print("\nBoard after move:")
        print(board_to_string(simulated_board, game._targets, new_player_pos))
        
        # Find all boxes and analyze potential deadlocks
        print("\nBox analysis:")
        for r in range(simulated_board.shape[0]):
            for c in range(simulated_board.shape[1]):
                if simulated_board[r, c] == game.ORD_BOX:
                    reasons = analyze_deadlock(simulated_board, game._targets, r, c)
                    if not ((r, c) in game._targets):  # Only show deadlock analysis for boxes not on targets
                        print(f"  Box at ({r}, {c}): {'; '.join(reasons)}")
        
        # Check if it's a deadlock according to the game
        is_deadlock = game._is_deadlock(simulated_board)
        print(f"\nGame's deadlock detector: {'DEADLOCK' if is_deadlock else 'OK'}")