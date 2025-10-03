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
state = game.get_game_state()
print(state)
print("=" * 50)

# Let's analyze the board row by row
lines = state.split('\n')
for i, line in enumerate(lines):
    print(f"Row {i}: {repr(line)}")

print("\nTargets:")
for r, c in sorted(game._targets):
    print(f"  Target at ({r}, {c})")

print("\nBoxes:")
for r in range(game.board.shape[0]):
    for c in range(game.board.shape[1]):
        if game.board[r, c] == game.ORD_BOX:
            on_target = " (on target)" if (r, c) in game._targets else ""
            print(f"  Box at ({r}, {c}){on_target}")

print(f"\nPlayer at: {game.player_pos}")

# Now let's manually check what happens when we move left
print("\n" + "=" * 50)
print("ANALYZING LEFT MOVE:")
print("=" * 50)

r_player, c_player = game.player_pos
print(f"Player at ({r_player}, {c_player})")
print(f"Box to the left at ({r_player}, {c_player - 1})")
print(f"After pushing left, box would be at ({r_player}, {c_player - 2})")

# Check the row where the action happens
print(f"\nRow {r_player} before move: {repr(lines[r_player])}")
print("Position indices:        ", end="")
for i in range(len(lines[r_player])):
    print(i % 10, end="")
print()

# After left move
print(f"\nAfter left move, box at ({r_player}, {c_player - 2}) = position 3")
print(f"Is there a wall above at ({r_player - 1}, {c_player - 2})? {lines[r_player - 1][c_player - 2]}")
print(f"Is there a wall below at ({r_player + 1}, {c_player - 2})? {lines[r_player + 1][c_player - 2]}")

# Check if the box can reach any target horizontally
print("\nChecking horizontal movement from position (7, 3):")
print(f"  To the left of (7, 3) at (7, 2): '{lines[7][2]}'")
print(f"  To the right of (7, 3) at (7, 4): would be '@' after move")

print("\nLet's trace the full horizontal path from (7, 3):")
row = 7
for col in range(10):
    char = lines[row][col]
    is_target = (row, col) in game._targets
    target_marker = " [TARGET]" if is_target else ""
    print(f"  ({row}, {col}): '{char}'{target_marker}")

# Now check the actual deadlock detection logic
print("\n" + "=" * 50)
print("Checking the deadlock logic for box at (7,3) after left move:")

# Simulate just to get the board state
temp_board = game.board.copy()
simulated_board, _ = game._simulate_move_on_temp_board(temp_board, game.player_pos, 'left')

box_r, box_c = 7, 3  # Where the box would be after left move

def is_wall(r, c):
    if not (0 <= r < simulated_board.shape[0] and 0 <= c < simulated_board.shape[1]):
        return True
    return simulated_board[r, c] == game.ORD_WALL

# Check if box is against north/south wall
north_wall = is_wall(box_r - 1, box_c)
south_wall = is_wall(box_r + 1, box_c)
print(f"North wall (6, 3)? {north_wall}")
print(f"South wall (8, 3)? {south_wall}")

if north_wall or south_wall:
    print("Box IS against a north/south wall!")
    print("\nChecking if it can reach a target horizontally...")
    
    can_reach_target = False
    
    # Check left
    temp_c = box_c
    print(f"  Scanning left from column {box_c}:")
    while temp_c - 1 >= 0:
        next_pos = (box_r, temp_c - 1)
        char_at_next = simulated_board[box_r, temp_c - 1]
        
        if char_at_next == game.ORD_WALL:
            print(f"    Column {temp_c - 1}: WALL - stop scanning")
            break
        elif char_at_next == game.ORD_BOX:
            print(f"    Column {temp_c - 1}: BOX - stop scanning")  
            break
        else:
            is_target_here = next_pos in game._targets
            print(f"    Column {temp_c - 1}: EMPTY/TARGET - is_target={is_target_here}")
            if is_target_here:
                can_reach_target = True
                print(f"    Found target at {next_pos}!")
                break
        temp_c -= 1
    
    if not can_reach_target:
        # Check right
        temp_c = box_c
        print(f"  Scanning right from column {box_c}:")
        while temp_c + 1 < simulated_board.shape[1]:
            next_pos = (box_r, temp_c + 1)
            char_at_next = simulated_board[box_r, temp_c + 1]
            
            if char_at_next == game.ORD_WALL:
                print(f"    Column {temp_c + 1}: WALL - stop scanning")
                break
            elif char_at_next == game.ORD_BOX:
                print(f"    Column {temp_c + 1}: BOX - stop scanning")
                break
            else:
                is_target_here = next_pos in game._targets
                print(f"    Column {temp_c + 1}: EMPTY/PLAYER/TARGET - is_target={is_target_here}")
                if is_target_here:
                    can_reach_target = True
                    print(f"    Found target at {next_pos}!")
                    break
            temp_c += 1
    
    print(f"\n  Can reach target horizontally? {can_reach_target}")
    if not can_reach_target:
        print("  => This IS a deadlock!")