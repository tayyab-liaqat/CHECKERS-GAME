# AI Checkers - Minimax with Alpha-Beta Pruning & Genetic Algorithm

A sophisticated AI checkers system that combines game-tree search algorithms (Minimax with Alpha-Beta pruning) and evolutionary learning (Genetic Algorithm) to create an adaptive, high-performance game-playing agent with a premium web interface.

![AI Checkers](https://img.shields.io/badge/AI-Checkers-00D9FF?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.8+-blue?style=for-the-badge&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0-black?style=for-the-badge&logo=flask)

## ✨ Features

### 🎮 Game Engine
- Complete checkers rules implementation
- Mandatory jump enforcement
- Multi-jump sequences (chain jumps)
- King promotion mechanics
- Win/draw detection

### 🤖 AI Algorithms
- **Minimax with Alpha-Beta Pruning**: Optimal move selection with efficient tree pruning
- **Configurable Search Depth**: 1-10 ply (default: 6)
- **Node Expansion Tracking**: Performance metrics for algorithm analysis

### 🧬 Genetic Algorithm
- **Population-based Evolution**: 20-50 chromosomes
- **Tournament Selection**: Best-of-3 tournament
- **Arithmetic Crossover**: Weighted parent combination
- **Gaussian Mutation**: Adaptive parameter exploration
- **Elitism**: Preserve top performers across generations
- **Fitness Function**: Win rate against baseline AI

### 📊 Board Evaluation
Five weighted features:
1. **Piece Count**: Material advantage
2. **King Count**: Promoted piece advantage
3. **Center Control**: Strategic positioning (central 4x4)
4. **Mobility**: Move flexibility
5. **Back-Row Defense**: Defensive structure

### 🎨 Premium Web Interface
- **Modern Dark Theme**: Glassmorphism effects with vibrant gradients
- **Interactive Board**: Click-to-move gameplay
- **Real-time Analytics**: Live evaluation scores and feature contributions
- **Multiple Game Modes**: Human vs AI, AI vs AI, Human vs Human
- **Responsive Design**: Works on all screen sizes

### 📈 Performance Metrics
- Win rate tracking
- Average execution time per move
- Node expansion statistics
- GA convergence analysis
- Visualization with Matplotlib charts

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup

1. **Clone or navigate to project directory**
```bash
cd AI_project
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run the application**
```bash
python app.py
```

4. **Open your browser**
Navigate to: `http://localhost:5000`

## 📖 Usage

### Playing the Game

1. **Select Game Mode**
   - **Human vs AI**: Play against the AI
   - **AI vs AI**: Watch two AIs compete
   - **Human vs Human**: Local multiplayer

2. **Choose Your Color** (Human vs AI mode)
   - Red (goes first)
   - Black (goes second)

3. **Adjust AI Difficulty**
   - Use the search depth slider (1-10)
   - Higher depth = stronger AI but slower moves

4. **Make Moves**
   - Click a piece to select it
   - Click a highlighted square to move
   - Jumps are mandatory when available

### Training the Genetic Algorithm

1. **Navigate to Training Section** (right panel)
2. **Set Number of Generations** (5-30)
3. **Click "Train GA"**
4. **Wait for Training** (may take several minutes)
5. **Load Evolved Weights** to use optimized parameters

### Command-Line GA Training

For longer training sessions, use the command line:

```bash
python genetic_algorithm.py --population 40 --generations 20 --games 5
```

Parameters:
- `--population`: Number of chromosomes (default: 40)
- `--generations`: Evolution cycles (default: 20)
- `--games`: Games per fitness eval (default: 5)

### Viewing Analytics

Navigate to `http://localhost:5000/analytics` to view:
- GA convergence graphs
- Win rate trends
- Execution time distributions
- Node expansion analysis

## 🏗️ Architecture

### Backend Modules

```
AI_project/
├── app.py                    # Flask web application
├── checkers_game.py          # Game engine & rules
├── evaluation.py             # Board evaluation function
├── minimax_ai.py             # Minimax with Alpha-Beta
├── genetic_algorithm.py      # GA optimization
├── performance_metrics.py    # Metrics tracking
├── visualization.py          # Chart generation
└── config.py                 # System configuration
```

### Frontend Structure

```
AI_project/
├── templates/
│   ├── index.html           # Main game interface
│   └── analytics.html       # Analytics dashboard
└── static/
    ├── css/
    │   └── style.css        # Premium styling
    ├── js/
    │   └── app.js           # Client-side logic
    └── charts/              # Generated visualizations
```

## 🔬 AI Techniques

### Minimax with Alpha-Beta Pruning

The AI uses minimax algorithm to search the game tree:
- Explores moves up to specified depth
- Alpha-Beta pruning reduces nodes searched by ~50%
- Evaluates leaf positions using weighted features
- Returns optimal move based on evaluation

**Time Complexity**: O(b^d) worst case, O(b^(d/2)) with optimal pruning
- b = branching factor (~7-10 for checkers)
- d = search depth

### Genetic Algorithm

Evolution process:
1. **Initialize**: Random population of weight vectors
2. **Evaluate**: Play games to measure fitness (win rate)
3. **Select**: Tournament selection of parents
4. **Crossover**: Combine parent weights
5. **Mutate**: Add random variations
6. **Repeat**: For specified generations

**Convergence**: Typically sees improvement within 5-10 generations

## 📊 Performance Benchmarks

Expected performance (depth 6, baseline weights):

| Metric | Value |
|--------|-------|
| Avg Execution Time | 0.5 - 2.0 seconds |
| Avg Nodes Explored | 5,000 - 50,000 |
| Nodes/Second | 10,000 - 50,000 |
| Alpha-Beta Reduction | 40-60% |

After GA training:
- Win rate vs baseline: **60-75%**
- Convergence: **10-15 generations**

## 🎯 Evaluation Function

Default weights:
```python
{
    'piece_count': 1.0,
    'king_count': 2.0,
    'center_control': 0.5,
    'mobility': 0.3,
    'back_row_defense': 0.4
}
```

GA optimizes these weights through evolutionary learning.

## 🛠️ Configuration

Edit `config.py` to customize:

```python
# AI Settings
DEFAULT_SEARCH_DEPTH = 6        # Minimax depth
MAX_SEARCH_DEPTH = 10           # Maximum allowed depth

# GA Parameters
GA_POPULATION_SIZE = 40         # Number of chromosomes
GA_GENERATIONS = 30             # Evolution cycles
GA_MUTATION_RATE = 0.2          # Mutation probability
GA_CROSSOVER_RATE = 0.8         # Crossover probability

# Flask Settings
FLASK_PORT = 5000               # Web server port
FLASK_DEBUG = True              # Debug mode
```

## 📝 API Endpoints

- `POST /api/new_game` - Start new game
- `GET /api/game_state` - Get current state
- `POST /api/legal_moves` - Get legal moves for piece
- `POST /api/make_move` - Execute move
- `POST /api/ai_move` - Request AI move
- `GET /api/metrics` - Get performance metrics
- `POST /api/train_ga` - Start GA training
- `POST /api/load_evolved_weights` - Load trained weights
- `GET /api/visualization/<type>` - Generate charts

## 🧪 Testing

The system includes comprehensive validation:

1. **Game Rules**: Move generation, jumps, king promotion
2. **AI Correctness**: Minimax evaluation, pruning efficiency
3. **GA Evolution**: Fitness improvement, convergence
4. **Performance**: Execution time, node counts

## 🎨 Design Philosophy

The interface follows modern web design principles:
- **Glassmorphism**: Frosted glass effects with backdrop blur
- **Vibrant Gradients**: Dynamic color transitions
- **Smooth Animations**: 60 FPS micro-interactions
- **Dark Theme**: Reduced eye strain, premium feel
- **Typography**: Inter font for clarity and professionalism

## 📚 Project Requirements Met

✅ Minimax algorithm with Alpha-Beta pruning  
✅ Feature-based board evaluation  
✅ Genetic Algorithm for weight optimization  
✅ Web-based GUI (Flask/HTML/CSS)  
✅ Performance metrics (win rate, time, nodes, convergence)  
✅ Explainable AI (feature contributions display)  
✅ Visualization (Matplotlib charts)  
✅ Modular, documented Python code  
✅ Complete game rules implementation  

## 🤝 Contributing

This is an academic project demonstrating AI algorithms in game playing. Suggestions for improvements:
- Implement transposition tables
- Add opening book
- Multi-threading for AI vs AI mode
- Database persistence for training history
- RESTful API authentication

## 📄 License

This project is for educational purposes.

## 👨‍💻 Author

Created as an AI project demonstrating:
- Game strategy AI (Minimax, Alpha-Beta)
- Evolutionary computation (Genetic Algorithms)
- Modern web development (Flask, HTML5, CSS3, JavaScript)
- Performance analysis and visualization

## 🙏 Acknowledgments

- Minimax algorithm: Claude Shannon, Alan Turing
- Alpha-Beta pruning: John McCarthy
- Genetic Algorithms: John Holland
- Web framework: Flask (Pallets Projects)

---

**Built with ❤️ using Python, Flask, and Modern Web Technologies**
