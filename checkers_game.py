"""
Checkers Game Engine - FIXED VERSION
Implements complete game rules with correct move logic
"""

import copy
from typing import List, Tuple, Optional, Dict
from config import BOARD_SIZE


class Piece:
    """Represents a checkers piece"""
    def __init__(self, row: int, col: int, is_red: bool, is_king: bool = False):
        self.row = row
        self.col = col
        self.is_red = is_red
        self.is_king = is_king
    
    def __repr__(self):
        piece_type = 'K' if self.is_king else 'P'
        color = 'R' if self.is_red else 'B'
        return f"{color}{piece_type}({self.row},{self.col})"
    
    def to_dict(self):
        """Convert piece to dictionary for JSON serialization"""
        return {
            'row': self.row,
            'col': self.col,
            'is_red': self.is_red,
            'is_king': self.is_king
        }


class Move:
    """Represents a move in checkers - stores coordinates, not piece references"""
    def __init__(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int], 
                 captured_positions: List[Tuple[int, int]] = None):
        self.from_pos = from_pos  # (row, col)
        self.to_pos = to_pos      # (row, col)
        self.captured_positions = captured_positions if captured_positions else []
    
    def __repr__(self):
        return f"Move({self.from_pos} -> {self.to_pos}, captures: {len(self.captured_positions)})"
    
    def to_dict(self):
        """Convert move to dictionary"""
        return {
            'from': self.from_pos,
            'to': self.to_pos,
            'captures': len(self.captured_positions),
            'captured_positions': self.captured_positions
        }


class CheckersGame:
    """Main game engine for Checkers"""
    
    def __init__(self):
        self.board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.red_turn = True  # Red moves first
        self.winner = None
        self.move_history = []
        self.setup_board()
    
    def setup_board(self):
        """Initialize the board with pieces in starting positions"""
        # Place black pieces (top 3 rows)
        for row in range(3):
            for col in range(BOARD_SIZE):
                if (row + col) % 2 == 1:  # Only on dark squares
                    self.board[row][col] = Piece(row, col, is_red=False)
        
        # Place red pieces (bottom 3 rows)
        for row in range(5, 8):
            for col in range(BOARD_SIZE):
                if (row + col) % 2 == 1:  # Only on dark squares
                    self.board[row][col] = Piece(row, col, is_red=True)
    
    def get_piece(self, row: int, col: int) -> Optional[Piece]:
        """Get piece at given position"""
        if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
            return self.board[row][col]
        return None
    
    def get_all_pieces(self, is_red: bool) -> List[Tuple[int, int]]:
        """Get all piece positions for a given player"""
        positions = []
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece and piece.is_red == is_red:
                    positions.append((row, col))
        return positions
    
    def get_legal_moves(self, row: int, col: int) -> List[Move]:
        """Get all legal moves for a piece at given position"""
        piece = self.get_piece(row, col)
        if not piece:
            return []
        
        # Check for jump moves first (mandatory if available)
        jump_moves = self._get_jump_moves(row, col)
        if jump_moves:
            return jump_moves
        
        # Regular moves (diagonal)
        moves = []
        directions = self._get_move_directions(piece)
        for dr, dc in directions:
            new_row, new_col = row + dr, col + dc
            if self._is_valid_position(new_row, new_col):
                if self.board[new_row][new_col] is None:
                    moves.append(Move((row, col), (new_row, new_col)))
        
        return moves
    
    def get_all_legal_moves(self, is_red: bool) -> List[Move]:
        """Get all legal moves for a player"""
        piece_positions = self.get_all_pieces(is_red)
        all_moves = []
        
        # Check if any piece has jump moves (mandatory)
        jump_moves = []
        for pos in piece_positions:
            jumps = self._get_jump_moves(pos[0], pos[1])
            jump_moves.extend(jumps)
        
        if jump_moves:
            return jump_moves  # Must take jumps if available
        
        # Otherwise, get regular moves
        for pos in piece_positions:
            all_moves.extend(self.get_legal_moves(pos[0], pos[1]))
        
        return all_moves
    
    def _get_move_directions(self, piece: Piece) -> List[Tuple[int, int]]:
        """Get valid movement directions for a piece"""
        if piece.is_king:
            return [(-1, -1), (-1, 1), (1, -1), (1, 1)]  # All diagonals
        elif piece.is_red:
            return [(-1, -1), (-1, 1)]  # Move up
        else:
            return [(1, -1), (1, 1)]  # Move down
    
    def _get_jump_moves(self, row: int, col: int, 
                        start_pos: Tuple[int, int] = None,
                        captured: List[Tuple[int, int]] = None) -> List[Move]:
        """Get all possible jump moves (including multi-jumps)"""
        piece = self.get_piece(row, col)
        if not piece:
            return []
        
        if start_pos is None:
            start_pos = (row, col)
        if captured is None:
            captured = []
        
        jump_moves = []
        directions = self._get_move_directions(piece)
        
        for dr, dc in directions:
            # Position of enemy piece
            enemy_row, enemy_col = row + dr, col + dc
            # Landing position after jump
            land_row, land_col = row + 2*dr, col + 2*dc
            
            if not self._is_valid_position(land_row, land_col):
                continue
            
            enemy = self.board[enemy_row][enemy_col]
            landing = self.board[land_row][land_col]
            
            # Check if jump is valid
            if (enemy and enemy.is_red != piece.is_red and 
                landing is None and (enemy_row, enemy_col) not in captured):
                
                new_captured = captured + [(enemy_row, enemy_col)]
                
                # Store original pieces for restoration
                orig_start = self.board[row][col]
                orig_enemy = self.board[enemy_row][enemy_col]
                
                # Temporarily make the jump
                self.board[land_row][land_col] = piece
                self.board[row][col] = None
                self.board[enemy_row][enemy_col] = None
                
                # Recursively check for more jumps from new position
                further_jumps = self._get_jump_moves(land_row, land_col, start_pos, new_captured)
                
                # Restore board
                self.board[row][col] = orig_start
                self.board[land_row][land_col] = None
                self.board[enemy_row][enemy_col] = orig_enemy
                
                if further_jumps:
                    # Add the extended multi-jump sequences
                    jump_moves.extend(further_jumps)
                else:
                    # Add this jump (single or end of multi-jump chain)
                    move = Move(start_pos, (land_row, land_col), new_captured)
                    jump_moves.append(move)
        
        return jump_moves
    
    def _is_valid_position(self, row: int, col: int) -> bool:
        """Check if position is within board bounds"""
        return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE
    
    def make_move(self, move: Move) -> bool:
        """Execute a move and update game state"""
        if not move:
            return False
        
        from_row, from_col = move.from_pos
        to_row, to_col = move.to_pos
        
        piece = self.board[from_row][from_col]
        if not piece:
            return False
        
        # Remove piece from old position
        self.board[from_row][from_col] = None
        
        # Remove captured pieces
        for cap_row, cap_col in move.captured_positions:
            self.board[cap_row][cap_col] = None
        
        # Update piece position
        piece.row = to_row
        piece.col = to_col
        
        # Check for king promotion
        if not piece.is_king:
            if (piece.is_red and to_row == 0) or (not piece.is_red and to_row == 7):
                piece.is_king = True
        
        # Place piece at new position
        self.board[to_row][to_col] = piece
        
        # Switch turn
        self.red_turn = not self.red_turn
        
        # Add to history
        self.move_history.append(move)
        
        # Check for winner
        self._check_winner()
        
        return True
    
    def _check_winner(self):
        """Check if game is over and determine winner"""
        red_positions = self.get_all_pieces(True)
        black_positions = self.get_all_pieces(False)
        
        # Check if either player has no pieces
        if not red_positions:
            self.winner = 'black'
        elif not black_positions:
            self.winner = 'red'
        else:
            # Check if current player has no legal moves
            current_moves = self.get_all_legal_moves(self.red_turn)
            if not current_moves:
                self.winner = 'black' if self.red_turn else 'red'
    
    def is_game_over(self) -> bool:
        """Check if game is over"""
        return self.winner is not None
    
    def get_winner(self) -> Optional[str]:
        """Get the winner (if any)"""
        return self.winner
    
    def clone(self):
        """Create a deep copy of the game state"""
        new_game = CheckersGame.__new__(CheckersGame)
        new_game.board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        new_game.red_turn = self.red_turn
        new_game.winner = self.winner
        new_game.move_history = []
        
        # Copy pieces using actual board position
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece:
                    new_game.board[row][col] = Piece(
                        row, col, piece.is_red, piece.is_king
                    )
        
        return new_game
    
    def get_board_state(self) -> Dict:
        """Get board state for frontend"""
        state = []
        for row in range(BOARD_SIZE):
            row_state = []
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece:
                    row_state.append(piece.to_dict())
                else:
                    row_state.append(None)
            state.append(row_state)
        
        return {
            'board': state,
            'red_turn': self.red_turn,
            'winner': self.winner,
            'move_count': len(self.move_history)
        }
    
    def count_pieces(self) -> Dict[str, int]:
        """Count pieces for both players"""
        red_regular = 0
        red_kings = 0
        black_regular = 0
        black_kings = 0
        
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                if piece:
                    if piece.is_red:
                        if piece.is_king:
                            red_kings += 1
                        else:
                            red_regular += 1
                    else:
                        if piece.is_king:
                            black_kings += 1
                        else:
                            black_regular += 1
        
        return {
            'red_regular': red_regular,
            'red_kings': red_kings,
            'black_regular': black_regular,
            'black_kings': black_kings
        }
