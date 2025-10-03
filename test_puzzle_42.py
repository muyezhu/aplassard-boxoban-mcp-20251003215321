#!/usr/bin/env python3

import sys
import os

# Add the src directory to path to import boxoban_mcp
sys.path.insert(0, '/workspace/src')

import boxoban_mcp

# Load the specific puzzle mentioned by the user
game = boxoban_mcp.BoxobanGame.load_game_from_params(
    difficulty="medium", 
    split="train", 
    puzzle_set_num=0, 
    puzzle_num=42
)

print("=" * 50)
print("Puzzle State:")
print(game.get_game_state())
print("=" * 50)

# Get valid moves
valid_moves = game.get_valid_moves()
print(f"\nValid moves: {valid_moves}")

# Let's also check the player's position
print(f"Player position: {game.player_pos}")

# Check if the player can actually move left or right
r_player, c_player = game.player_pos
print(f"\nPlayer at ({r_player}, {c_player})")

# Let's check what's around the player manually
board = game.board
print(f"Character at player position: {chr(board[r_player, c_player])}")
print(f"Character to the left: {chr(board[r_player, c_player - 1])} (at ({r_player}, {c_player - 1}))")
print(f"Character to the right: {chr(board[r_player, c_player + 1])} (at ({r_player}, {c_player + 1}))")
print(f"Character above: {chr(board[r_player - 1, c_player])} (at ({r_player - 1}, {c_player}))")
print(f"Character below: {chr(board[r_player + 1, c_player])} (at ({r_player + 1}, {c_player}))")

# Let's check the dimensions of the board
print(f"\nBoard dimensions: {board.shape}")