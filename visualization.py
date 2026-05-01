"""
Visualization Utilities
Generate charts and graphs for performance analysis
"""

import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import numpy as np
from typing import List, Dict
import os
from config import PLOT_DPI, PLOT_STYLE, CHART_COLORS


class Visualizer:
    """Generate performance visualization charts"""
    
    def __init__(self, output_dir: str = 'static/charts'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        plt.style.use(PLOT_STYLE)
    
    def plot_convergence(self, generation_history: List[Dict], filename: str = 'convergence.png'):
        """
        Plot GA convergence over generations
        
        Args:
            generation_history: List of generation statistics
            filename: Output filename
        """
        if not generation_history:
            return None
        
        generations = [g['generation'] for g in generation_history]
        max_fitness = [g['max_fitness'] for g in generation_history]
        avg_fitness = [g['avg_fitness'] for g in generation_history]
        min_fitness = [g['min_fitness'] for g in generation_history]
        
        plt.figure(figsize=(10, 6), dpi=PLOT_DPI)
        
        plt.plot(generations, max_fitness, label='Best Fitness', 
                color=CHART_COLORS[0], linewidth=2, marker='o')
        plt.plot(generations, avg_fitness, label='Average Fitness', 
                color=CHART_COLORS[1], linewidth=2, marker='s')
        plt.plot(generations, min_fitness, label='Worst Fitness', 
                color=CHART_COLORS[2], linewidth=2, marker='^')
        
        plt.xlabel('Generation', fontsize=12, fontweight='bold')
        plt.ylabel('Fitness (Win Rate)', fontsize=12, fontweight='bold')
        plt.title('Genetic Algorithm Convergence', fontsize=14, fontweight='bold')
        plt.legend(loc='best', fontsize=10)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=PLOT_DPI, bbox_inches='tight')
        plt.close()
        
        return filepath
    
    def plot_feature_weights(self, weights: Dict[str, float], filename: str = 'weights.png'):
        """
        Plot feature weights as bar chart
        
        Args:
            weights: Dictionary of feature weights
            filename: Output filename
        """
        features = list(weights.keys())
        values = list(weights.values())
        
        plt.figure(figsize=(10, 6), dpi=PLOT_DPI)
        
        bars = plt.bar(features, values, color=CHART_COLORS[:len(features)], 
                      edgecolor='white', linewidth=1.5)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.3f}', ha='center', va='bottom', fontsize=10)
        
        plt.xlabel('Features', fontsize=12, fontweight='bold')
        plt.ylabel('Weight', fontsize=12, fontweight='bold')
        plt.title('Evaluation Feature Weights', fontsize=14, fontweight='bold')
        plt.xticks(rotation=45, ha='right')
        plt.grid(True, axis='y', alpha=0.3)
        plt.tight_layout()
        
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=PLOT_DPI, bbox_inches='tight')
        plt.close()
        
        return filepath
    
    def plot_win_rate_over_time(self, games: List[Dict], window_size: int = 10,
                                filename: str = 'win_rate.png'):
        """
        Plot win rate over time with moving average
        
        Args:
            games: List of game records
            window_size: Moving average window
            filename: Output filename
        """
        if not games:
            return None
        
        # Extract wins (1 for win, 0 for loss)
        wins = [1 if g['ai_won'] else 0 for g in games]
        game_numbers = list(range(1, len(wins) + 1))
        
        # Calculate moving average
        moving_avg = []
        for i in range(len(wins)):
            start = max(0, i - window_size + 1)
            window = wins[start:i+1]
            moving_avg.append(sum(window) / len(window))
        
        plt.figure(figsize=(12, 6), dpi=PLOT_DPI)
        
        plt.plot(game_numbers, moving_avg, label=f'{window_size}-Game Moving Average',
                color=CHART_COLORS[0], linewidth=2)
        plt.scatter(game_numbers, wins, alpha=0.3, color=CHART_COLORS[1], s=20,
                   label='Individual Games')
        
        plt.axhline(y=0.5, color='white', linestyle='--', alpha=0.5, label='50% Win Rate')
        
        plt.xlabel('Game Number', fontsize=12, fontweight='bold')
        plt.ylabel('Win Rate', fontsize=12, fontweight='bold')
        plt.title('AI Win Rate Over Time', fontsize=14, fontweight='bold')
        plt.legend(loc='best', fontsize=10)
        plt.ylim(-0.05, 1.05)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=PLOT_DPI, bbox_inches='tight')
        plt.close()
        
        return filepath
    
    def plot_execution_time_histogram(self, ai_stats: List[Dict], 
                                     filename: str = 'execution_time.png'):
        """
        Plot histogram of execution times
        
        Args:
            ai_stats: List of AI move statistics
            filename: Output filename
        """
        if not ai_stats:
            return None
        
        times = [stat['time_taken'] for stat in ai_stats]
        
        plt.figure(figsize=(10, 6), dpi=PLOT_DPI)
        
        plt.hist(times, bins=30, color=CHART_COLORS[2], edgecolor='white', alpha=0.8)
        
        avg_time = np.mean(times)
        plt.axvline(x=avg_time, color=CHART_COLORS[0], linestyle='--', 
                   linewidth=2, label=f'Average: {avg_time:.3f}s')
        
        plt.xlabel('Execution Time (seconds)', fontsize=12, fontweight='bold')
        plt.ylabel('Frequency', fontsize=12, fontweight='bold')
        plt.title('AI Move Execution Time Distribution', fontsize=14, fontweight='bold')
        plt.legend(loc='best', fontsize=10)
        plt.grid(True, axis='y', alpha=0.3)
        plt.tight_layout()
        
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=PLOT_DPI, bbox_inches='tight')
        plt.close()
        
        return filepath
    
    def plot_nodes_explored(self, ai_stats: List[Dict], 
                           filename: str = 'nodes_explored.png'):
        """
        Plot nodes explored over moves
        
        Args:
            ai_stats: List of AI move statistics
            filename: Output filename
        """
        if not ai_stats:
            return None
        
        move_numbers = list(range(1, len(ai_stats) + 1))
        nodes = [stat['nodes_explored'] for stat in ai_stats]
        
        plt.figure(figsize=(12, 6), dpi=PLOT_DPI)
        
        plt.plot(move_numbers, nodes, color=CHART_COLORS[3], linewidth=1.5, alpha=0.7)
        plt.fill_between(move_numbers, nodes, alpha=0.3, color=CHART_COLORS[3])
        
        avg_nodes = np.mean(nodes)
        plt.axhline(y=avg_nodes, color=CHART_COLORS[0], linestyle='--', 
                   linewidth=2, label=f'Average: {avg_nodes:.0f} nodes')
        
        plt.xlabel('Move Number', fontsize=12, fontweight='bold')
        plt.ylabel('Nodes Explored', fontsize=12, fontweight='bold')
        plt.title('Node Expansion per Move', fontsize=14, fontweight='bold')
        plt.legend(loc='best', fontsize=10)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=PLOT_DPI, bbox_inches='tight')
        plt.close()
        
        return filepath
