"""
Genetic Algorithm for Evaluation Weight Optimization
Evolves evaluation function weights through tournament-based selection
"""

import random
import json
import time
from typing import List, Dict, Tuple
import copy
from checkers_game import CheckersGame
from evaluation import BoardEvaluator
from minimax_ai import MinimaxAI
from config import (
    GA_POPULATION_SIZE, GA_GENERATIONS, GA_TOURNAMENT_SIZE,
    GA_CROSSOVER_RATE, GA_MUTATION_RATE, GA_MUTATION_STRENGTH,
    GA_ELITISM_COUNT, TRAINING_LOG_FILE
)


class Chromosome:
    """Represents a set of evaluation weights"""
    
    def __init__(self, weights: Dict[str, float] = None):
        if weights is None:
            # Random initialization
            self.weights = {
                'piece_count': random.uniform(0.5, 2.0),
                'king_count': random.uniform(1.0, 3.0),
                'center_control': random.uniform(0.1, 1.0),
                'mobility': random.uniform(0.1, 1.0),
                'back_row_defense': random.uniform(0.1, 1.0)
            }
        else:
            self.weights = weights.copy()
        
        self.fitness = 0.0
    
    def __repr__(self):
        return f"Chromosome(fitness={self.fitness:.2f}, weights={self.weights})"
    
    def to_dict(self):
        return {
            'weights': self.weights,
            'fitness': self.fitness
        }


class GeneticAlgorithm:
    """Genetic Algorithm for evolving evaluation weights"""
    
    def __init__(self, population_size: int = GA_POPULATION_SIZE,
                 generations: int = GA_GENERATIONS):
        self.population_size = population_size
        self.generations = generations
        self.population: List[Chromosome] = []
        self.best_chromosome: Chromosome = None
        self.generation_history = []
        self.baseline_weights = {
            'piece_count': 1.0,
            'king_count': 2.0,
            'center_control': 0.5,
            'mobility': 0.3,
            'back_row_defense': 0.4
        }
    
    def initialize_population(self):
        """Create initial random population"""
        self.population = []
        
        # Include baseline in population
        baseline = Chromosome(self.baseline_weights)
        self.population.append(baseline)
        
        # Generate random chromosomes
        for _ in range(self.population_size - 1):
            chromosome = Chromosome()
            self.population.append(chromosome)
        
        print(f"Initialized population of {self.population_size} chromosomes")
    
    def evaluate_fitness(self, games_per_matchup: int = 5):
        """
        Evaluate fitness of all chromosomes
        
        Fitness = win rate against baseline AI
        """
        baseline_evaluator = BoardEvaluator(self.baseline_weights)
        baseline_ai = MinimaxAI(baseline_evaluator, search_depth=4)
        
        print(f"\nEvaluating fitness ({games_per_matchup} games per chromosome)...")
        
        for idx, chromosome in enumerate(self.population):
            wins = 0
            draws = 0
            losses = 0
            
            # Create AI with this chromosome's weights
            evaluator = BoardEvaluator(chromosome.weights)
            ai = MinimaxAI(evaluator, search_depth=4)
            
            # Play games against baseline
            for game_num in range(games_per_matchup):
                # Alternate who plays red
                evolved_is_red = (game_num % 2 == 0)
                result = self._play_game(ai, baseline_ai, evolved_is_red)
                
                if result == 'evolved':
                    wins += 1
                elif result == 'baseline':
                    losses += 1
                else:
                    draws += 1
            
            # Fitness = win rate
            total_games = wins + draws + losses
            chromosome.fitness = (wins + 0.5 * draws) / total_games if total_games > 0 else 0.0
            
            print(f"  Chromosome {idx+1}/{self.population_size}: "
                  f"Fitness={chromosome.fitness:.3f} (W:{wins} D:{draws} L:{losses})")
    
    def _play_game(self, ai1: MinimaxAI, ai2: MinimaxAI, ai1_is_red: bool,
                   max_moves: int = 200) -> str:
        """
        Play a game between two AIs
        
        Returns:
            'evolved', 'baseline', or 'draw'
        """
        game = CheckersGame()
        move_count = 0
        
        while not game.is_game_over() and move_count < max_moves:
            current_ai = ai1 if (game.red_turn == ai1_is_red) else ai2
            is_red = game.red_turn
            
            move = current_ai.get_best_move(game, is_red)
            
            if move is None:
                break
            
            game.make_move(move)
            move_count += 1
        
        # Determine winner
        if game.is_game_over():
            winner = game.get_winner()
            if winner == ('red' if ai1_is_red else 'black'):
                return 'evolved'
            elif winner == ('black' if ai1_is_red else 'red'):
                return 'baseline'
        
        return 'draw'  # Max moves reached or draw
    
    def tournament_selection(self) -> Chromosome:
        """Select parent using tournament selection"""
        tournament = random.sample(self.population, GA_TOURNAMENT_SIZE)
        return max(tournament, key=lambda c: c.fitness)
    
    def crossover(self, parent1: Chromosome, parent2: Chromosome) -> Chromosome:
        """
        Arithmetic crossover - weighted average of parents
        """
        if random.random() > GA_CROSSOVER_RATE:
            return copy.deepcopy(parent1)
        
        alpha = random.random()  # Crossover ratio
        child_weights = {}
        
        for key in parent1.weights.keys():
            child_weights[key] = alpha * parent1.weights[key] + (1 - alpha) * parent2.weights[key]
        
        return Chromosome(child_weights)
    
    def mutate(self, chromosome: Chromosome):
        """
        Gaussian mutation - add random perturbations
        """
        for key in chromosome.weights.keys():
            if random.random() < GA_MUTATION_RATE:
                mutation = random.gauss(0, GA_MUTATION_STRENGTH)
                chromosome.weights[key] = max(0.01, chromosome.weights[key] + mutation)
    
    def evolve(self, games_per_matchup: int = 5, verbose: bool = True):
        """
        Run the genetic algorithm evolution
        
        Args:
            games_per_matchup: Number of games to play for fitness evaluation
            verbose: Print progress information
        """
        print("=" * 60)
        print("Starting Genetic Algorithm Evolution")
        print("=" * 60)
        
        # Initialize
        self.initialize_population()
        self.generation_history = []
        
        for generation in range(self.generations):
            print(f"\n{'='*60}")
            print(f"Generation {generation + 1}/{self.generations}")
            print(f"{'='*60}")
            
            # Evaluate fitness
            self.evaluate_fitness(games_per_matchup)
            
            # Sort by fitness
            self.population.sort(key=lambda c: c.fitness, reverse=True)
            
            # Track best
            if self.best_chromosome is None or self.population[0].fitness > self.best_chromosome.fitness:
                self.best_chromosome = copy.deepcopy(self.population[0])
            
            # Log generation stats
            avg_fitness = sum(c.fitness for c in self.population) / len(self.population)
            max_fitness = self.population[0].fitness
            min_fitness = self.population[-1].fitness
            
            gen_stats = {
                'generation': generation + 1,
                'max_fitness': max_fitness,
                'avg_fitness': avg_fitness,
                'min_fitness': min_fitness,
                'best_weights': self.population[0].weights
            }
            self.generation_history.append(gen_stats)
            
            if verbose:
                print(f"\nGeneration {generation + 1} Statistics:")
                print(f"  Max Fitness: {max_fitness:.3f}")
                print(f"  Avg Fitness: {avg_fitness:.3f}")
                print(f"  Min Fitness: {min_fitness:.3f}")
                print(f"  Best Weights: {self.population[0].weights}")
            
            # Check if last generation
            if generation == self.generations - 1:
                break
            
            # Create next generation
            new_population = []
            
            # Elitism - keep best chromosomes
            for i in range(GA_ELITISM_COUNT):
                new_population.append(copy.deepcopy(self.population[i]))
            
            # Generate offspring
            while len(new_population) < self.population_size:
                parent1 = self.tournament_selection()
                parent2 = self.tournament_selection()
                child = self.crossover(parent1, parent2)
                self.mutate(child)
                new_population.append(child)
            
            self.population = new_population
        
        print("\n" + "=" * 60)
        print("Evolution Complete!")
        print("=" * 60)
        print(f"\nBest Chromosome Found:")
        print(f"  Fitness: {self.best_chromosome.fitness:.3f}")
        print(f"  Weights: {self.best_chromosome.weights}")
        
        # Save training log
        self.save_training_log()
        
        return self.best_chromosome
    
    def save_training_log(self, filename: str = TRAINING_LOG_FILE):
        """Save training history to JSON file"""
        log_data = {
            'population_size': self.population_size,
            'generations': self.generations,
            'best_chromosome': self.best_chromosome.to_dict(),
            'generation_history': self.generation_history
        }
        
        with open(filename, 'w') as f:
            json.dump(log_data, f, indent=2)
        
        print(f"\nTraining log saved to {filename}")
    
    def load_training_log(self, filename: str = TRAINING_LOG_FILE):
        """Load training history from JSON file"""
        try:
            with open(filename, 'r') as f:
                log_data = json.load(f)
            
            self.generation_history = log_data['generation_history']
            best_data = log_data['best_chromosome']
            self.best_chromosome = Chromosome(best_data['weights'])
            self.best_chromosome.fitness = best_data['fitness']
            
            print(f"Loaded training log from {filename}")
            return True
        except FileNotFoundError:
            print(f"Training log file {filename} not found")
            return False


def main():
    """Run GA training from command line"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Train Checkers AI using Genetic Algorithm')
    parser.add_argument('--population', type=int, default=GA_POPULATION_SIZE,
                       help='Population size')
    parser.add_argument('--generations', type=int, default=20,
                       help='Number of generations')
    parser.add_argument('--games', type=int, default=5,
                       help='Games per fitness evaluation')
    
    args = parser.parse_args()
    
    ga = GeneticAlgorithm(population_size=args.population, generations=args.generations)
    best = ga.evolve(games_per_matchup=args.games)
    
    print("\n" + "="*60)
    print("Training Complete!")
    print("="*60)
    print(f"\nOptimized Weights:")
    for key, value in best.weights.items():
        print(f"  {key}: {value:.4f}")


if __name__ == '__main__':
    main()
