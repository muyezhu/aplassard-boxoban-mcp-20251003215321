#!/usr/bin/env python3

import sys
import os

# Add the src directory to path to import boxoban_mcp
sys.path.insert(0, '/workspace/src')

import boxoban_mcp

# Let's manually read the puzzle file and find puzzle 42
with open('/workspace/puzzles/medium/train/042.txt', 'r') as f:
    content = f.read()

# Split by semicolons
parts = content.strip().split(';')

# Find puzzle 42
found_puzzle_42 = None
for part in parts:
    part = part.strip()
    if part.startswith('42\n'):
        found_puzzle_42 = part[3:].strip()  # Skip "42\n"
        break

if found_puzzle_42:
    print("Raw puzzle 42 from file:")
    print("=" * 30)
    print(found_puzzle_42)
    print("=" * 30)
else:
    print("Could not find puzzle 42 in file")

# Now load it using the game loader
print("\nLoaded via load_game_from_params:")
print("=" * 30)
game = boxoban_mcp.BoxobanGame.load_game_from_params(
    difficulty="medium", 
    split="train", 
    puzzle_set_num=0, 
    puzzle_num=42
)
print(game.get_game_state())
print("=" * 30)

# Test if they match
if found_puzzle_42 and found_puzzle_42 == game.get_game_state():
    print("\n✓ Puzzle loaded correctly!")
else:
    print("\n✗ Puzzle mismatch!")
    print("\nDifferences:")
    if found_puzzle_42:
        file_lines = found_puzzle_42.split('\n')
        game_lines = game.get_game_state().split('\n')
        for i, (f_line, g_line) in enumerate(zip(file_lines, game_lines)):
            if f_line != g_line:
                print(f"  Line {i}: file='{f_line}' vs game='{g_line}'")