"""
Configuration settings for AI Checkers System
"""

# Game Settings
BOARD_SIZE = 8

# AI Settings
DEFAULT_SEARCH_DEPTH = 6
MAX_SEARCH_DEPTH = 10
MIN_SEARCH_DEPTH = 1

# Genetic Algorithm Parameters
GA_POPULATION_SIZE = 40
GA_GENERATIONS = 30
GA_TOURNAMENT_SIZE = 3
GA_CROSSOVER_RATE = 0.8
GA_MUTATION_RATE = 0.2
GA_MUTATION_STRENGTH = 0.3
GA_ELITISM_COUNT = 2

# Evaluation Function - Default Weights
DEFAULT_WEIGHTS = {
    'piece_count': 1.0,
    'king_count': 2.0,
    'center_control': 0.5,
    'mobility': 0.3,
    'back_row_defense': 0.4
}

# Performance Metrics
METRICS_LOG_FILE = 'performance_metrics.json'
TRAINING_LOG_FILE = 'training_log.json'

# Flask Settings
FLASK_HOST = '0.0.0.0'
FLASK_PORT = 5000
FLASK_DEBUG = True
SECRET_KEY = 'checkers_ai_secret_key_2024'

# Visualization Settings
PLOT_DPI = 150
PLOT_STYLE = 'dark_background'
CHART_COLORS = ['#00D9FF', '#FF006E', '#8338EC', '#FFBE0B', '#06FFA5']

# Game Play Settings
AI_MOVE_DELAY = 0.5  # seconds
ENABLE_MOVE_ANIMATION = True
