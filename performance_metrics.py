"""
Performance Metrics Tracking and Analysis
Tracks win rate, execution time, node expansion, and convergence
"""

import json
import time
from typing import List, Dict
from datetime import datetime
from config import METRICS_LOG_FILE


class PerformanceMetrics:
    """Track and analyze AI performance metrics"""
    
    def __init__(self):
        self.metrics_data = {
            'games': [],
            'ai_stats': [],
            'training_sessions': []
        }
        self.current_session = {
            'start_time': None,
            'games_played': 0,
            'total_nodes': 0,
            'total_time': 0.0,
            'wins': 0,
            'losses': 0,
            'draws': 0
        }
    
    def start_session(self):
        """Start a new performance tracking session"""
        self.current_session = {
            'start_time': datetime.now().isoformat(),
            'games_played': 0,
            'total_nodes': 0,
            'total_time': 0.0,
            'wins': 0,
            'losses': 0,
            'draws': 0
        }
    
    def record_game(self, winner: str, ai_color: str, move_count: int, 
                   total_time: float, avg_nodes: int):
        """
        Record a completed game
        
        Args:
            winner: 'red', 'black', or 'draw'
            ai_color: 'red' or 'black' (which side AI played)
            move_count: Total moves in game
            total_time: Total game time
            avg_nodes: Average nodes explored per move
        """
        game_data = {
            'timestamp': datetime.now().isoformat(),
            'winner': winner,
            'ai_color': ai_color,
            'move_count': move_count,
            'total_time': total_time,
            'avg_nodes': avg_nodes,
            'ai_won': (winner == ai_color)
        }
        
        self.metrics_data['games'].append(game_data)
        
        # Update session stats
        self.current_session['games_played'] += 1
        self.current_session['total_time'] += total_time
        self.current_session['total_nodes'] += avg_nodes * move_count
        
        if winner == ai_color:
            self.current_session['wins'] += 1
        elif winner == 'draw':
            self.current_session['draws'] += 1
        else:
            self.current_session['losses'] += 1
    
    def record_ai_move(self, nodes_explored: int, time_taken: float, 
                      evaluation_score: float, search_depth: int):
        """
        Record statistics for a single AI move
        
        Args:
            nodes_explored: Number of nodes expanded
            time_taken: Time in seconds
            evaluation_score: Evaluation of resulting position
            search_depth: Search depth used
        """
        move_data = {
            'timestamp': datetime.now().isoformat(),
            'nodes_explored': nodes_explored,
            'time_taken': time_taken,
            'evaluation_score': evaluation_score,
            'search_depth': search_depth,
            'nodes_per_second': nodes_explored / time_taken if time_taken > 0 else 0
        }
        
        self.metrics_data['ai_stats'].append(move_data)
    
    def record_training_session(self, generation_history: List[Dict]):
        """
        Record a GA training session
        
        Args:
            generation_history: List of generation statistics
        """
        session_data = {
            'timestamp': datetime.now().isoformat(),
            'generations': len(generation_history),
            'history': generation_history
        }
        
        self.metrics_data['training_sessions'].append(session_data)
    
    def get_win_rate(self) -> float:
        """Calculate overall win rate"""
        if not self.metrics_data['games']:
            return 0.0
        
        wins = sum(1 for g in self.metrics_data['games'] if g['ai_won'])
        total = len(self.metrics_data['games'])
        
        return wins / total if total > 0 else 0.0
    
    def get_average_execution_time(self) -> float:
        """Calculate average move execution time"""
        if not self.metrics_data['ai_stats']:
            return 0.0
        
        total_time = sum(stat['time_taken'] for stat in self.metrics_data['ai_stats'])
        count = len(self.metrics_data['ai_stats'])
        
        return total_time / count if count > 0 else 0.0
    
    def get_average_nodes_explored(self) -> float:
        """Calculate average nodes explored per move"""
        if not self.metrics_data['ai_stats']:
            return 0.0
        
        total_nodes = sum(stat['nodes_explored'] for stat in self.metrics_data['ai_stats'])
        count = len(self.metrics_data['ai_stats'])
        
        return total_nodes / count if count > 0 else 0.0
    
    def get_convergence_data(self) -> List[Dict]:
        """Get convergence data from training sessions"""
        if not self.metrics_data['training_sessions']:
            return []
        
        # Return most recent training session
        return self.metrics_data['training_sessions'][-1]['history']
    
    def get_summary(self) -> Dict:
        """Get comprehensive metrics summary"""
        return {
            'total_games': len(self.metrics_data['games']),
            'win_rate': self.get_win_rate(),
            'avg_execution_time': self.get_average_execution_time(),
            'avg_nodes_explored': self.get_average_nodes_explored(),
            'total_ai_moves': len(self.metrics_data['ai_stats']),
            'training_sessions': len(self.metrics_data['training_sessions']),
            'current_session': self.current_session
        }
    
    def save_to_file(self, filename: str = METRICS_LOG_FILE):
        """Save metrics to JSON file"""
        with open(filename, 'w') as f:
            json.dump(self.metrics_data, f, indent=2)
        print(f"Metrics saved to {filename}")
    
    def load_from_file(self, filename: str = METRICS_LOG_FILE):
        """Load metrics from JSON file"""
        try:
            with open(filename, 'r') as f:
                self.metrics_data = json.load(f)
            print(f"Metrics loaded from {filename}")
            return True
        except FileNotFoundError:
            print(f"Metrics file {filename} not found")
            return False
    
    def print_summary(self):
        """Print formatted metrics summary"""
        summary = self.get_summary()
        
        print("\n" + "="*60)
        print("PERFORMANCE METRICS SUMMARY")
        print("="*60)
        print(f"\nGames Played: {summary['total_games']}")
        print(f"Win Rate: {summary['win_rate']*100:.1f}%")
        print(f"\nAverage Execution Time: {summary['avg_execution_time']:.4f} seconds")
        print(f"Average Nodes Explored: {summary['avg_nodes_explored']:.0f}")
        print(f"\nTotal AI Moves Tracked: {summary['total_ai_moves']}")
        print(f"Training Sessions: {summary['training_sessions']}")
        
        if summary['current_session']['games_played'] > 0:
            session = summary['current_session']
            print(f"\nCurrent Session:")
            print(f"  Games: {session['games_played']}")
            print(f"  Wins: {session['wins']}")
            print(f"  Losses: {session['losses']}")
            print(f"  Draws: {session['draws']}")
            win_rate = session['wins'] / session['games_played'] * 100
            print(f"  Win Rate: {win_rate:.1f}%")
        
        print("="*60 + "\n")
