"""
Flask Web Application for AI Checkers
Provides REST API and serves interactive web interface
"""

from flask import Flask, render_template, jsonify, request, session
import os
import json
from datetime import datetime
import secrets

from checkers_game import CheckersGame, Move
from evaluation import BoardEvaluator
from minimax_ai import MinimaxAI
from genetic_algorithm import GeneticAlgorithm
from performance_metrics import PerformanceMetrics
from visualization import Visualizer
from config import (
    FLASK_HOST, FLASK_PORT, FLASK_DEBUG, SECRET_KEY,
    DEFAULT_SEARCH_DEPTH, DEFAULT_WEIGHTS, TRAINING_LOG_FILE
)

app = Flask(__name__)
app.secret_key = SECRET_KEY

# Global instances
metrics = PerformanceMetrics()
visualizer = Visualizer()

# Try to load existing metrics
try:
    metrics.load_from_file()
except:
    pass

# Game storage (in production, use Redis or database)
games = {}


def get_or_create_game():
    """Get current game from session or create new one"""
    if 'game_id' not in session:
        session['game_id'] = secrets.token_hex(16)
    
    game_id = session['game_id']
    
    if game_id not in games:
        games[game_id] = {
            'game': CheckersGame(),
            'ai_red': MinimaxAI(BoardEvaluator(DEFAULT_WEIGHTS), DEFAULT_SEARCH_DEPTH),
            'ai_black': MinimaxAI(BoardEvaluator(DEFAULT_WEIGHTS), DEFAULT_SEARCH_DEPTH),
            'mode': 'human_vs_ai',  # 'human_vs_ai', 'ai_vs_ai', 'human_vs_human'
            'human_color': 'red',   # 'red' or 'black'
            'move_stats': []
        }
    
    return games[game_id]


@app.route('/')
def index():
    """Render main game page"""
    return render_template('index.html')


@app.route('/analytics')
def analytics():
    """Render analytics dashboard"""
    return render_template('analytics.html')


@app.route('/api/new_game', methods=['POST'])
def new_game():
    """Start a new game"""
    data = request.get_json() or {}
    
    game_id = secrets.token_hex(16)
    session['game_id'] = game_id
    
    mode = data.get('mode', 'human_vs_ai')
    human_color = data.get('human_color', 'red')
    search_depth = data.get('search_depth', DEFAULT_SEARCH_DEPTH)
    
    # Load evolved weights if available
    try:
        with open(TRAINING_LOG_FILE, 'r') as f:
            training_data = json.load(f)
            evolved_weights = training_data['best_chromosome']['weights']
    except:
        evolved_weights = DEFAULT_WEIGHTS
    
    games[game_id] = {
        'game': CheckersGame(),
        'ai_red': MinimaxAI(BoardEvaluator(evolved_weights), search_depth),
        'ai_black': MinimaxAI(BoardEvaluator(evolved_weights), search_depth),
        'mode': mode,
        'human_color': human_color,
        'move_stats': []
    }
    
    return jsonify({
        'success': True,
        'game_id': game_id,
        'board_state': games[game_id]['game'].get_board_state()
    })


@app.route('/api/game_state', methods=['GET'])
def get_game_state():
    """Get current game state"""
    game_data = get_or_create_game()
    game = game_data['game']
    
    return jsonify({
        'board_state': game.get_board_state(),
        'mode': game_data['mode'],
        'human_color': game_data['human_color'],
        'piece_counts': game.count_pieces()
    })


@app.route('/api/legal_moves', methods=['POST'])
def get_legal_moves():
    """Get legal moves for a piece"""
    data = request.get_json()
    row = data.get('row')
    col = data.get('col')
    
    game_data = get_or_create_game()
    game = game_data['game']
    
    piece = game.get_piece(row, col)
    
    if not piece:
        return jsonify({'moves': []})
    
    legal_moves = game.get_legal_moves(row, col)
    
    moves_data = []
    for move in legal_moves:
        moves_data.append({
            'to': move.to_pos,
            'captures': len(move.captured_positions)
        })
    
    return jsonify({'moves': moves_data})


@app.route('/api/make_move', methods=['POST'])
def make_move():
    """Execute a move"""
    data = request.get_json()
    from_row = data.get('from_row')
    from_col = data.get('from_col')
    to_row = data.get('to_row')
    to_col = data.get('to_col')
    
    game_data = get_or_create_game()
    game = game_data['game']
    
    piece = game.get_piece(from_row, from_col)
    
    if not piece:
        return jsonify({'success': False, 'error': 'No piece at source'})
    
    # Get legal moves using coordinates
    legal_moves = game.get_legal_moves(from_row, from_col)
    target_move = None
    
    for move in legal_moves:
        if move.to_pos == (to_row, to_col):
            target_move = move
            break
    
    if not target_move:
        return jsonify({'success': False, 'error': 'Illegal move'})
    
    # Execute move
    game.make_move(target_move)
    
    return jsonify({
        'success': True,
        'board_state': game.get_board_state(),
        'move_data': target_move.to_dict()
    })


@app.route('/api/ai_move', methods=['POST'])
def ai_move():
    """Request AI to make a move"""
    game_data = get_or_create_game()
    game = game_data['game']
    
    if game.is_game_over():
        return jsonify({'success': False, 'error': 'Game is over'})
    
    # Select appropriate AI
    is_red = game.red_turn
    ai = game_data['ai_red'] if is_red else game_data['ai_black']
    
    # Get best move with statistics
    move, stats = ai.get_move_with_stats(game, is_red)
    
    if not move:
        return jsonify({'success': False, 'error': 'No legal moves'})
    
    # Record move statistics
    game_data['move_stats'].append(stats)
    metrics.record_ai_move(
        stats['nodes_explored'],
        stats['time_taken'],
        stats['evaluation_score'],
        stats['search_depth']
    )
    
    # Execute move
    move_data = move.to_dict()
    game.make_move(move)
    
    return jsonify({
        'success': True,
        'board_state': game.get_board_state(),
        'move_data': move_data,
        'stats': stats
    })


@app.route('/api/metrics', methods=['GET'])
def get_metrics():
    """Get performance metrics"""
    summary = metrics.get_summary()
    
    return jsonify(summary)


@app.route('/api/train_ga', methods=['POST'])
def train_ga():
    """Start GA training (this is a long-running operation)"""
    data = request.get_json() or {}
    
    population = data.get('population', 20)
    generations = data.get('generations', 10)
    games_per_eval = data.get('games_per_eval', 3)
    
    # This should be run asynchronously in production
    # For now, we'll run it synchronously (may timeout for large values)
    
    try:
        ga = GeneticAlgorithm(population_size=population, generations=generations)
        best = ga.evolve(games_per_matchup=games_per_eval, verbose=False)
        
        # Record training session
        metrics.record_training_session(ga.generation_history)
        metrics.save_to_file()
        
        # Generate convergence plot
        visualizer.plot_convergence(ga.generation_history)
        visualizer.plot_feature_weights(best.weights)
        
        return jsonify({
            'success': True,
            'best_weights': best.weights,
            'best_fitness': best.fitness,
            'generations': len(ga.generation_history)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })


@app.route('/api/load_evolved_weights', methods=['POST'])
def load_evolved_weights():
    """Load evolved weights from training"""
    try:
        with open(TRAINING_LOG_FILE, 'r') as f:
            training_data = json.load(f)
        
        best_weights = training_data['best_chromosome']['weights']
        best_fitness = training_data['best_chromosome']['fitness']
        
        # Update current game AIs
        game_data = get_or_create_game()
        game_data['ai_red'].evaluator.set_weights(best_weights)
        game_data['ai_black'].evaluator.set_weights(best_weights)
        
        return jsonify({
            'success': True,
            'weights': best_weights,
            'fitness': best_fitness
        })
    except FileNotFoundError:
        return jsonify({
            'success': False,
            'error': 'No training data found. Run GA training first.'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })


@app.route('/api/visualization/<chart_type>', methods=['GET'])
def get_visualization(chart_type):
    """Get visualization data"""
    try:
        if chart_type == 'convergence':
            convergence_data = metrics.get_convergence_data()
            if convergence_data:
                visualizer.plot_convergence(convergence_data)
                return jsonify({'success': True, 'path': 'charts/convergence.png'})
        
        elif chart_type == 'win_rate':
            if metrics.metrics_data['games']:
                visualizer.plot_win_rate_over_time(metrics.metrics_data['games'])
                return jsonify({'success': True, 'path': 'charts/win_rate.png'})
        
        elif chart_type == 'execution_time':
            if metrics.metrics_data['ai_stats']:
                visualizer.plot_execution_time_histogram(metrics.metrics_data['ai_stats'])
                return jsonify({'success': True, 'path': 'charts/execution_time.png'})
        
        elif chart_type == 'nodes':
            if metrics.metrics_data['ai_stats']:
                visualizer.plot_nodes_explored(metrics.metrics_data['ai_stats'])
                return jsonify({'success': True, 'path': 'charts/nodes_explored.png'})
        
        return jsonify({'success': False, 'error': 'No data available'})
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


if __name__ == '__main__':
    # Ensure directories exist
    os.makedirs('static/charts', exist_ok=True)
    os.makedirs('templates', exist_ok=True)
    
    print("\n" + "="*60)
    print("AI CHECKERS - Starting Flask Server")
    print("="*60)
    print(f"\nServer running at: http://localhost:{FLASK_PORT}")
    print("Press Ctrl+C to stop\n")
    
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=FLASK_DEBUG)
