"""
Minimax AI with Alpha-Beta Pruning
Implements game-tree search for optimal move selection
"""

from typing import Tuple, Optional, List
import time
from checkers_game import CheckersGame, Move
from evaluation import BoardEvaluator
from config import DEFAULT_SEARCH_DEPTH


class MinimaxAI:
    """AI player using Minimax with Alpha-Beta pruning"""
    
    def __init__(self, evaluator: BoardEvaluator = None, search_depth: int = DEFAULT_SEARCH_DEPTH):
        """
        Initialize Minimax AI
        
        Args:
            evaluator: Board evaluator, creates default if None
            search_depth: Maximum search depth (ply)
        """
        self.evaluator = evaluator if evaluator else BoardEvaluator()
        self.search_depth = search_depth
        self.nodes_explored = 0
        self.last_move_time = 0.0
        self.last_evaluation_score = 0.0
        self.last_feature_contributions = {}
    
    def get_best_move(self, game: CheckersGame, is_red: bool) -> Optional[Move]:
        """
        Find the best move using Minimax with Alpha-Beta pruning
        
        Args:
            game: Current game state
            is_red: True if playing as red, False if black
            
        Returns:
            Best move found, or None if no moves available
        """
        start_time = time.time()
        self.nodes_explored = 0
        
        legal_moves = game.get_all_legal_moves(is_red)
        
        if not legal_moves:
            return None
        
        if len(legal_moves) == 1:
            # Only one move available
            self.last_move_time = time.time() - start_time
            return legal_moves[0]
        
        best_move = None
        best_score = float('-inf')
        alpha = float('-inf')
        beta = float('inf')
        
        # Try each legal move
        for move in legal_moves:
            # Make move on copy
            game_copy = game.clone()
            game_copy.make_move(move)
            
            # Evaluate using minimax
            score = self._minimax(game_copy, self.search_depth - 1, alpha, beta, 
                                  False, is_red)
            
            if score > best_score:
                best_score = score
                best_move = move
            
            alpha = max(alpha, best_score)
        
        # Store statistics from best move evaluation
        if best_move:
            game_copy = game.clone()
            game_copy.make_move(best_move)
            self.last_evaluation_score, self.last_feature_contributions = \
                self.evaluator.evaluate(game_copy, is_red)
        
        self.last_move_time = time.time() - start_time
        
        return best_move
    
    def _minimax(self, game: CheckersGame, depth: int, alpha: float, beta: float,
                 is_maximizing: bool, is_red_perspective: bool) -> float:
        """
        Minimax algorithm with Alpha-Beta pruning
        
        Args:
            game: Current game state
            depth: Remaining search depth
            alpha: Alpha value for pruning
            beta: Beta value for pruning
            is_maximizing: True if maximizing player's turn
            is_red_perspective: Perspective for evaluation
            
        Returns:
            Best evaluation score for this position
        """
        self.nodes_explored += 1
        
        # Terminal conditions
        if depth == 0 or game.is_game_over():
            score, _ = self.evaluator.evaluate(game, is_red_perspective)
            return score
        
        # Get legal moves for current player
        current_player_is_red = game.red_turn
        legal_moves = game.get_all_legal_moves(current_player_is_red)
        
        if not legal_moves:
            # No moves available = loss
            return -10000.0 if is_maximizing else 10000.0
        
        if is_maximizing:
            max_eval = float('-inf')
            for move in legal_moves:
                game_copy = game.clone()
                game_copy.make_move(move)
                eval_score = self._minimax(game_copy, depth - 1, alpha, beta, 
                                          False, is_red_perspective)
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break  # Beta cutoff
            return max_eval
        else:
            min_eval = float('inf')
            for move in legal_moves:
                game_copy = game.clone()
                game_copy.make_move(move)
                eval_score = self._minimax(game_copy, depth - 1, alpha, beta, 
                                          True, is_red_perspective)
                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break  # Alpha cutoff
            return min_eval
    
    def get_move_with_stats(self, game: CheckersGame, is_red: bool) -> Tuple[Optional[Move], dict]:
        """
        Get best move along with statistics
        
        Returns:
            Tuple of (best_move, statistics_dict)
        """
        move = self.get_best_move(game, is_red)
        
        stats = {
            'nodes_explored': self.nodes_explored,
            'time_taken': self.last_move_time,
            'evaluation_score': self.last_evaluation_score,
            'feature_contributions': self.last_feature_contributions,
            'search_depth': self.search_depth
        }
        
        return move, stats
    
    def set_search_depth(self, depth: int):
        """Update search depth"""
        self.search_depth = max(1, min(depth, 12))  # Clamp between 1 and 12
    
    def get_statistics(self) -> dict:
        """Get last move statistics"""
        return {
            'nodes_explored': self.nodes_explored,
            'time_taken': self.last_move_time,
            'evaluation_score': self.last_evaluation_score,
            'feature_contributions': self.last_feature_contributions
        }
