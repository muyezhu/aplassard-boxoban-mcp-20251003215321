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

# Let's check the player's position
r_player, c_player = game.player_pos
print(f"\nPlayer position: ({r_player}, {c_player})")

board = game.board

# Let's check each potential move
for move_name, (dr, dc) in game.ACTION_MAP.items():
    nr, nc = r_player + dr, c_player + dc
    
    print(f"\n--- Checking move: {move_name} ---")
    print(f"  New position would be: ({nr}, {nc})")
    
    if not (0 <= nr < board.shape[0] and 0 <= nc < board.shape[1]):
        print(f"  ❌ Out of bounds!")
        continue
        
    char_at_new_pos = chr(board[nr, nc])
    print(f"  Character at new position: '{char_at_new_pos}'")
    
    if board[nr, nc] == game.ORD_WALL:
        print(f"  ❌ Blocked by wall!")
        continue
        
    if board[nr, nc] == game.ORD_BOX:
        # Check behind the box
        bnr, bnc = nr + dr, nc + dc
        print(f"  Box found! Checking behind it at ({bnr}, {bnc})")
        
        if not (0 <= bnr < board.shape[0] and 0 <= bnc < board.shape[1]):
            print(f"  ❌ Behind box is out of bounds!")
            continue
            
        char_behind_box = chr(board[bnr, bnc])
        print(f"  Character behind box: '{char_behind_box}'")
        
        if board[bnr, bnc] == game.ORD_WALL:
            print(f"  ❌ Wall behind box - can't push!")
            continue
        elif board[bnr, bnc] == game.ORD_BOX:
            print(f"  ❌ Another box behind box - can't push!")
            continue
        else:
            print(f"  ✅ Could push box to ({bnr}, {bnc})")
            
            # Now check for deadlock
            import numpy as np
            temp_board = board.copy()
            simulated_board, _ = game._simulate_move_on_temp_board(temp_board, game.player_pos, move_name)
            is_deadlock = game._is_deadlock(simulated_board)
            
            if is_deadlock:
                print(f"  ❌ But move would create a deadlock!")
            else:
                print(f"  ✅ Move would not create deadlock!")
    else:
        print(f"  ✅ Space is clear (empty or target)")
        
        # Check for deadlock even for non-push moves
        import numpy as np
        temp_board = board.copy()
        simulated_board, _ = game._simulate_move_on_temp_board(temp_board, game.player_pos, move_name)
        is_deadlock = game._is_deadlock(simulated_board)
        
        if is_deadlock:
            print(f"  ❌ But move would create a deadlock!")
        else:
            print(f"  ✅ Move would not create deadlock!")

print("\n" + "=" * 50)
print("Targets on board:")
for target in game._targets:
    print(f"  Target at {target}")