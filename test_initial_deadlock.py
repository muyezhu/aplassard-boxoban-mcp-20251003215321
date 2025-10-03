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
print("Initial Puzzle State:")
print(game.get_game_state())
print("=" * 50)

# Check if the initial state is already a deadlock
print("\nChecking initial state for deadlock...")
is_deadlock_initial = game._is_deadlock(game.board)
print(f"Initial state deadlock check: {'DEADLOCK' if is_deadlock_initial else 'OK'}")

if is_deadlock_initial:
    print("\nThe puzzle STARTS in a deadlock state!")
    print("This would mean no moves are valid.")
else:
    print("\nInitial state is OK, not a deadlock.")

# Now let's manually trace through the deadlock detection for the initial state
print("\n" + "=" * 50)
print("Detailed check of initial boxes:")
print("=" * 50)

def check_box_status(board, targets, r, c):
    """Check the deadlock status of a specific box."""
    
    def is_wall(check_r, check_c):
        if not (0 <= check_r < board.shape[0] and 0 <= check_c < board.shape[1]):
            return True
        return board[check_r, check_c] == game.ORD_WALL
    
    print(f"\nBox at ({r}, {c}):")
    
    # Check if on target
    if (r, c) in targets:
        print(f"  ✓ On target")
        return False
    
    # Check walls around it
    north = is_wall(r - 1, c)
    south = is_wall(r + 1, c)
    west = is_wall(r, c - 1)
    east = is_wall(r, c + 1)
    
    print(f"  Walls: North={north}, South={south}, West={west}, East={east}")
    
    # Check corner deadlock
    corners = [
        (north and west, "NW"),
        (north and east, "NE"),
        (south and west, "SW"),
        (south and east, "SE"),
    ]
    
    for is_corner, corner_name in corners:
        if is_corner:
            print(f"  ✗ DEADLOCK: In {corner_name} corner!")
            return True
    
    # Check frozen deadlock
    if north or south:
        print(f"  Box is against N/S wall, checking horizontal movement...")
        can_reach_target = False
        
        # Check left
        temp_c = c
        left_path = []
        while temp_c - 1 >= 0:
            next_char = board[r, temp_c - 1]
            if next_char == game.ORD_WALL:
                left_path.append(f"col{temp_c-1}:WALL")
                break
            elif next_char == game.ORD_BOX:
                left_path.append(f"col{temp_c-1}:BOX")
                break
            else:
                is_target = (r, temp_c - 1) in targets
                left_path.append(f"col{temp_c-1}:{'TARGET' if is_target else 'EMPTY'}")
                if is_target:
                    can_reach_target = True
                    break
            temp_c -= 1
        
        print(f"    Left path: {' -> '.join(left_path) if left_path else 'blocked immediately'}")
        
        # Check right
        if not can_reach_target:
            temp_c = c
            right_path = []
            while temp_c + 1 < board.shape[1]:
                next_char = board[r, temp_c + 1]
                if next_char == game.ORD_WALL:
                    right_path.append(f"col{temp_c+1}:WALL")
                    break
                elif next_char == game.ORD_BOX:
                    right_path.append(f"col{temp_c+1}:BOX")
                    break
                else:
                    is_target = (r, temp_c + 1) in targets
                    right_path.append(f"col{temp_c+1}:{'TARGET' if is_target else 'EMPTY'}")
                    if is_target:
                        can_reach_target = True
                        break
                temp_c += 1
            
            print(f"    Right path: {' -> '.join(right_path) if right_path else 'blocked immediately'}")
        
        if not can_reach_target:
            print(f"  ✗ DEADLOCK: Frozen against N/S wall with no horizontal target!")
            return True
        else:
            print(f"  ✓ Can reach target horizontally")
    
    if west or east:
        print(f"  Box is against W/E wall, checking vertical movement...")
        can_reach_target = False
        
        # Check up
        temp_r = r
        up_path = []
        while temp_r - 1 >= 0:
            next_char = board[temp_r - 1, c]
            if next_char == game.ORD_WALL:
                up_path.append(f"row{temp_r-1}:WALL")
                break
            elif next_char == game.ORD_BOX:
                up_path.append(f"row{temp_r-1}:BOX")
                break
            else:
                is_target = (temp_r - 1, c) in targets
                up_path.append(f"row{temp_r-1}:{'TARGET' if is_target else 'EMPTY'}")
                if is_target:
                    can_reach_target = True
                    break
            temp_r -= 1
        
        print(f"    Up path: {' -> '.join(up_path) if up_path else 'blocked immediately'}")
        
        # Check down
        if not can_reach_target:
            temp_r = r
            down_path = []
            while temp_r + 1 < board.shape[0]:
                next_char = board[temp_r + 1, c]
                if next_char == game.ORD_WALL:
                    down_path.append(f"row{temp_r+1}:WALL")
                    break
                elif next_char == game.ORD_BOX:
                    down_path.append(f"row{temp_r+1}:BOX")
                    break
                else:
                    is_target = (temp_r + 1, c) in targets
                    down_path.append(f"row{temp_r+1}:{'TARGET' if is_target else 'EMPTY'}")
                    if is_target:
                        can_reach_target = True
                        break
                temp_r += 1
            
            print(f"    Down path: {' -> '.join(down_path) if down_path else 'blocked immediately'}")
        
        if not can_reach_target:
            print(f"  ✗ DEADLOCK: Frozen against W/E wall with no vertical target!")
            return True
        else:
            print(f"  ✓ Can reach target vertically")
    
    print(f"  ✓ No deadlock detected")
    return False

# Check each box
boxes_found = []
for r in range(game.board.shape[0]):
    for c in range(game.board.shape[1]):
        if game.board[r, c] == game.ORD_BOX:
            boxes_found.append((r, c))
            is_deadlocked = check_box_status(game.board, game._targets, r, c)
            if is_deadlocked:
                print(f"\n*** Found deadlock at box ({r}, {c}) ***")

print(f"\n\nSummary: Found {len(boxes_found)} boxes")
print(f"Targets: {sorted(game._targets)}")

# Also let's manually check the valid moves without deadlock detection
print("\n" + "=" * 50)
print("Valid moves if we ignore deadlock detection:")
print("=" * 50)

r_player, c_player = game.player_pos
for move_name, (dr, dc) in game.ACTION_MAP.items():
    nr, nc = r_player + dr, c_player + dc
    
    if not (0 <= nr < game.board.shape[0] and 0 <= nc < game.board.shape[1]):
        print(f"  {move_name}: out of bounds")
        continue
    
    char_at_new = game.board[nr, nc]
    
    if char_at_new == game.ORD_WALL:
        print(f"  {move_name}: blocked by wall")
    elif char_at_new == game.ORD_BOX:
        bnr, bnc = nr + dr, nc + dc
        if not (0 <= bnr < game.board.shape[0] and 0 <= bnc < game.board.shape[1]):
            print(f"  {move_name}: can't push box (out of bounds)")
        else:
            behind_box = game.board[bnr, bnc]
            if behind_box == game.ORD_WALL:
                print(f"  {move_name}: can't push box (wall behind)")
            elif behind_box == game.ORD_BOX:
                print(f"  {move_name}: can't push box (another box behind)")
            else:
                print(f"  {move_name}: COULD push box (ignoring deadlock)")
    else:
        print(f"  {move_name}: COULD move (empty space)")