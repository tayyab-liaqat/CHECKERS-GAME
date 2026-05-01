"""
Quick test to verify all components are working correctly
"""

import sys

def test_game_engine():
    """Test checkers game engine"""
    print("Testing Game Engine...")
    from checkers_game import CheckersGame
    
    game = CheckersGame()
    assert len(game.get_all_pieces(True)) == 12, "Red should have 12 pieces"
    assert len(game.get_all_pieces(False)) == 12, "Black should have 12 pieces"
    assert game.red_turn == True, "Red should move first"
    
    # Test move generation
    moves = game.get_all_legal_moves(True)
    assert len(moves) > 0, "Should have legal moves at start"
    
    print("✓ Game Engine: PASSED")

def test_evaluation():
    """Test evaluation function"""
    print("Testing Evaluation Function...")
    from checkers_game import CheckersGame
    from evaluation import BoardEvaluator
    
    game = CheckersGame()
    evaluator = BoardEvaluator()
    
    score, contributions = evaluator.evaluate(game, True)
    assert isinstance(score, float), "Score should be a float"
    assert len(contributions) == 5, "Should have 5 feature contributions"
    
    print("✓ Evaluation Function: PASSED")

def test_minimax():
    """Test Minimax AI"""
    print("Testing Minimax AI...")
    from checkers_game import CheckersGame
    from minimax_ai import MinimaxAI
    
    game = CheckersGame()
    ai = MinimaxAI(search_depth=3)
    
    move = ai.get_best_move(game, True)
    assert move is not None, "AI should find a move"
    assert ai.nodes_explored > 0, "Should explore nodes"
    assert ai.last_move_time >= 0, "Time should be non-negative"
    
    print("✓ Minimax AI: PASSED")

def test_imports():
    """Test all imports"""
    print("Testing Imports...")
    
    try:
        import flask
        import numpy
        import matplotlib
        from checkers_game import CheckersGame
        from evaluation import BoardEvaluator
        from minimax_ai import MinimaxAI
        from genetic_algorithm import GeneticAlgorithm
        from performance_metrics import PerformanceMetrics
        from visualization import Visualizer
        import config
        print("✓ All Imports: PASSED")
    except ImportError as e:
        print(f"✗ Import Error: {e}")
        return False
    
    return True

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("AI CHECKERS - COMPONENT VERIFICATION")
    print("="*60 + "\n")
    
    try:
        test_imports()
        test_game_engine()
        test_evaluation()
        test_minimax()
        
        print("\n" + "="*60)
        print("ALL TESTS PASSED ✓")
        print("="*60)
        print("\nThe system is ready to use!")
        print("\nTo start the web application, run:")
        print("  python app.py")
        print("\nThen open your browser to:")
        print("  http://localhost:5000")
        print("\n" + "="*60 + "\n")
        
        return True
    
    except Exception as e:
        print("\n" + "="*60)
        print(f"TEST FAILED ✗")
        print("="*60)
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
