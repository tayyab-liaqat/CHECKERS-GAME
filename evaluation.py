"""
Board Evaluation Function
Evaluates checkers board positions using weighted features
"""

from typing import Dict, Tuple
from checkers_game import CheckersGame, Piece
from config import DEFAULT_WEIGHTS, BOARD_SIZE


class BoardEvaluator:
    """Evaluates board positions for the AI"""
    
    def __init__(self, weights: Dict[str, float] = None):
        """
        Initialize evaluator with feature weights
        
        Args:
            weights: Dictionary of feature weights, uses defaults if None
        """
        self.weights = weights if weights else DEFAULT_WEIGHTS.copy()
    
    def evaluate(self, game: CheckersGame, is_red_perspective: bool = True) -> Tuple[float, Dict[str, float]]:
        """
        Evaluate the board position
        
        Args:
            game: Current game state
            is_red_perspective: If True, evaluate from red's perspective
            
        Returns:
            Tuple of (total_score, feature_contributions)
        """
        # Check if game is over
        if game.is_game_over():
            winner = game.get_winner()
            if winner == ('red' if is_red_perspective else 'black'):
                return 10000.0, {}  # Win
            else:
                return -10000.0, {}  # Loss
        
        features = {
            'piece_count': self._piece_count_feature(game, is_red_perspective),
            'king_count': self._king_count_feature(game, is_red_perspective),
            'center_control': self._center_control_feature(game, is_red_perspective),
            'mobility': self._mobility_feature(game, is_red_perspective),
            'back_row_defense': self._back_row_defense_feature(game, is_red_perspective)
        }
        
        # Calculate weighted contributions
        contributions = {}
        total_score = 0.0
        
        for feature_name, feature_value in features.items():
            weight = self.weights.get(feature_name, 0.0)
            contribution = feature_value * weight
            contributions[feature_name] = contribution
            total_score += contribution
        
        return total_score, contributions
    
    def _piece_count_feature(self, game: CheckersGame, is_red: bool) -> float:
        """
        Count regular pieces advantage
        
        Returns:
            Difference in regular pieces (player - opponent)
        """
        counts = game.count_pieces()
        
        if is_red:
            player_pieces = counts['red_regular']
            opponent_pieces = counts['black_regular']
        else:
            player_pieces = counts['black_regular']
            opponent_pieces = counts['red_regular']
        
        return float(player_pieces - opponent_pieces)
    
    def _king_count_feature(self, game: CheckersGame, is_red: bool) -> float:
        """
        Count king advantage
        
        Returns:
            Difference in kings (player - opponent)
        """
        counts = game.count_pieces()
        
        if is_red:
            player_kings = counts['red_kings']
            opponent_kings = counts['black_kings']
        else:
            player_kings = counts['black_kings']
            opponent_kings = counts['red_kings']
        
        return float(player_kings - opponent_kings)
    
    def _center_control_feature(self, game: CheckersGame, is_red: bool) -> float:
        """
        Evaluate control of central squares
        
        Central 4x4 area (rows 2-5, cols 2-5) is valuable
        
        Returns:
            Number of pieces in center (player - opponent)
        """
        center_rows = range(2, 6)
        center_cols = range(2, 6)
        
        player_center = 0
        opponent_center = 0
        
        for row in center_rows:
            for col in center_cols:
                piece = game.get_piece(row, col)
                if piece:
                    if piece.is_red == is_red:
                        player_center += 1
                    else:
                        opponent_center += 1
        
        return float(player_center - opponent_center)
    
    def _mobility_feature(self, game: CheckersGame, is_red: bool) -> float:
        """
        Evaluate piece mobility (number of legal moves)
        
        Returns:
            Number of legal moves difference
        """
        # Save current turn
        original_turn = game.red_turn
        
        # Count player moves
        game.red_turn = is_red
        player_moves = len(game.get_all_legal_moves(is_red))
        
        # Count opponent moves
        game.red_turn = not is_red
        opponent_moves = len(game.get_all_legal_moves(not is_red))
        
        # Restore turn
        game.red_turn = original_turn
        
        return float(player_moves - opponent_moves)
    
    def _back_row_defense_feature(self, game: CheckersGame, is_red: bool) -> float:
        """
        Evaluate back row defense
        
        Pieces on the back row are valuable for defense
        
        Returns:
            Number of pieces on back row (player - opponent)
        """
        player_back_row = 7 if is_red else 0
        opponent_back_row = 0 if is_red else 7
        
        player_defense = 0
        opponent_defense = 0
        
        for col in range(BOARD_SIZE):
            piece = game.get_piece(player_back_row, col)
            if piece and piece.is_red == is_red and not piece.is_king:
                player_defense += 1
            
            piece = game.get_piece(opponent_back_row, col)
            if piece and piece.is_red != is_red and not piece.is_king:
                opponent_defense += 1
        
        return float(player_defense - opponent_defense)
    
    def set_weights(self, weights: Dict[str, float]):
        """Update evaluation weights"""
        self.weights = weights.copy()
    
    def get_weights(self) -> Dict[str, float]:
        """Get current weights"""
        return self.weights.copy()
