#!/usr/bin/env python3

import sys
import os

# Add the src directory to path to import boxoban_mcp
sys.path.insert(0, '/workspace/src')

import boxoban_mcp

# Read the file
file_path = '/workspace/puzzles/medium/train/042.txt'
with open(file_path, 'r') as f:
    content = f.read()

# Split by semicolons
parts = content.strip().split(';')

# Get part 43 which should contain puzzle 42
part_43 = parts[43].strip()

print("Part 43 (which should be puzzle 42):")
print("=" * 50)
print(part_43)
print("=" * 50)

# Parse it to get just the puzzle (remove the "42\n" header)
lines = part_43.split('\n')
if lines[0] == '42':
    puzzle_content = '\n'.join(lines[1:])
    print("\nPuzzle content (without header):")
    print("=" * 50)
    print(puzzle_content)
    print("=" * 50)

# Now load using the game and compare
print("\nLoaded via BoxobanGame:")
print("=" * 50)
game = boxoban_mcp.BoxobanGame.load_game_from_params(
    difficulty="medium", 
    split="train", 
    puzzle_set_num=0, 
    puzzle_num=42
)
loaded_state = game.get_game_state()
print(loaded_state)
print("=" * 50)

# Check if they match
if puzzle_content == loaded_state:
    print("\n✓ Content matches!")
else:
    print("\n✗ Content does NOT match!")
    print("\nDifferences:")
    puzzle_lines = puzzle_content.split('\n')
    loaded_lines = loaded_state.split('\n')
    for i, (p_line, l_line) in enumerate(zip(puzzle_lines, loaded_lines)):
        if p_line != l_line:
            print(f"  Line {i}: file='{p_line}' vs loaded='{l_line}'")