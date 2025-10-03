#!/usr/bin/env python3

import sys
import os

# Add the src directory to path to import boxoban_mcp
sys.path.insert(0, '/workspace/src')

import boxoban_mcp

# Let's debug the puzzle loading step by step
file_path = '/workspace/puzzles/medium/train/042.txt'

print("Reading file content...")
with open(file_path, 'r') as f:
    content = f.read()

# Split by semicolons
parts = content.strip().split(';')
print(f"File contains {len(parts)} parts after splitting by ';'")

# Let's look for puzzle 42
print("\nLooking for puzzle with index 42...")
print("First few characters of each part:")
for i, part in enumerate(parts[:5]):  # Show first 5
    part = part.strip()
    first_line = part.split('\n')[0] if part else "(empty)"
    print(f"  Part {i}: starts with '{first_line[:20]}...'")

print("\n...")
print("Looking specifically for parts that might be puzzle 42:")
for i, part in enumerate(parts):
    part = part.strip()
    if part.startswith('42'):
        print(f"  Part {i}: starts with '42'")
        # Show the actual puzzle
        lines = part.split('\n')
        print(f"    First puzzle line: {lines[1] if len(lines) > 1 else 'N/A'}")
        break

# Now let's trace what the loader does
print("\n" + "=" * 50)
print("Tracing load_game_from_file with puzzle_index=42:")
print("=" * 50)

# Manually trace the logic from load_game_from_file
puzzle_index = 42
target_prefix_for_current_index = str(puzzle_index) + "\n"
print(f"Looking for prefix: {repr(target_prefix_for_current_index)}")

found_puzzle_str = None

# Check if single part without header  
if len(parts) == 1:
    print("File has only 1 part")
    single_part = parts[0].strip()
    header_check_parts = single_part.split('\n', 1)
    first_line_of_part = header_check_parts[0]
    is_raw_puzzle = not first_line_of_part.isdigit()
    print(f"  First line: '{first_line_of_part}'")
    print(f"  Is raw puzzle (no header): {is_raw_puzzle}")
else:
    print(f"File has {len(parts)} parts, searching through them...")
    
    for part_idx, part in enumerate(parts):
        current_part = part.strip()
        if current_part.startswith(target_prefix_for_current_index):
            print(f"  Found match at part index {part_idx}!")
            puzzle_content_parts = current_part.split('\n', 1)
            found_puzzle_str = puzzle_content_parts[1].strip() if len(puzzle_content_parts) > 1 else ""
            print(f"  Extracted puzzle (first line): {found_puzzle_str.split(chr(10))[0] if found_puzzle_str else '(empty)'}")
            break
    
    if found_puzzle_str is None:
        print("  No match found!")
        # Show what headers are available around 42
        print("\n  Headers found around index 42:")
        for part_idx, part in enumerate(parts[40:45] if len(parts) > 45 else parts):
            current_part = part.strip()
            if current_part:
                first_line = current_part.split('\n')[0]
                print(f"    Part {40+part_idx}: '{first_line}'")

# Also check what happens when we use the actual game loader
print("\n" + "=" * 50)
print("Using actual game loader:")
print("=" * 50)

try:
    game = boxoban_mcp.BoxobanGame.load_game_from_file(file_path, puzzle_index=42)
    print("Successfully loaded puzzle 42")
    print("First line of loaded puzzle:", game.get_game_state().split('\n')[0])
except Exception as e:
    print(f"Error loading puzzle 42: {e}")

# Let's also check if there's something special about the file format
print("\n" + "=" * 50) 
print("Checking file structure more carefully:")
print("=" * 50)

# Count how many puzzles start with each number
puzzle_counts = {}
for part in parts:
    part = part.strip()
    if part:
        first_line = part.split('\n')[0]
        if first_line.isdigit():
            num = int(first_line)
            puzzle_counts[num] = puzzle_counts.get(num, 0) + 1

print(f"Found {len(puzzle_counts)} unique puzzle indices")
if 42 in puzzle_counts:
    print(f"Puzzle 42 appears {puzzle_counts[42]} time(s)")
else:
    print("Puzzle 42 not found!")

print(f"\nPuzzle indices found: {sorted(puzzle_counts.keys())[:10]}... (first 10)")

# Check if puzzles are 0-indexed or 1-indexed
min_idx = min(puzzle_counts.keys()) if puzzle_counts else None
max_idx = max(puzzle_counts.keys()) if puzzle_counts else None
print(f"Index range: {min_idx} to {max_idx}")