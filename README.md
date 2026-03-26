# Casino Discrete Event Simulation

A comprehensive casino simulation framework built in Python using discrete event simulation. Simulate multiple casino games, track finances, and analyze player behavior.

## 🎰 Features

- **Discrete Event Simulation**: Uses SimPy for realistic event-driven simulation
- **Multiple Casino Games**:
  - 🎴 **Blackjack (21)**: Standard rules, 6-deck shoe, 3:2 payout
  - 🎡 **Roulette**: European (single zero), all standard bets
  - 🃏 **Poker**: Video Poker, Casino Hold'em, 3-Card Poker
  - 🎰 **Slots**: 3-reel slots with paytable and progressive jackpot
  - 🃏 **Baccarat**: Player/Banker/Tie bets with standard rules
  - 🎲 **Craps**: Pass line, don't pass, field, and more

- **Financial Tracking**:
  - Casino bankroll management
  - Per-game profit/loss
  - Revenue history and time series
  - House edge calculations

- **Player Simulation**:
  - Multiple betting strategies (Conservative, Moderate, Aggressive, Martingale, Fibonacci)
  - Configurable budgets and session durations
  - Game preferences and behavior

- **Configuration**:
  - JSON/YAML config files
  - Runtime parameter updates
  - Reproducible simulations with random seeds

## 📦 Installation

```bash
# Install dependencies
pip install simpy

# Clone or copy the simulation
cd casino_simulation
```

## 🚀 Quick Start

```bash
# Run with defaults
python run_simulation.py

# Quick test (short simulation)
python run_simulation.py --quick

# Custom duration with seed for reproducibility
python run_simulation.py --duration 500 --seed 42 --verbose

# Update specific game parameters
python run_simulation.py --update blackjack.min_bet=10 --update roulette.num_tables=5

# Save report to file
python run_simulation.py --output report.json
```

### Programmatic Usage

```python
from casino_simulation import CasinoSimulation, SimulationConfig

# Create configuration
config = SimulationConfig(
    simulation_duration=1000.0,
    random_seed=42,
    initial_casino_bankroll=1000000.0,
)

# Create and run simulation
sim = CasinoSimulation(config)
report = sim.run()

# Access results
print(f"Casino Profit: ${report['financials']['profit_loss']:.2f}")
print(f"Total Rounds: {report['total_rounds']}")
```

### Runtime Configuration Updates

```python
# Update game settings during simulation
sim.update_config(
    blackjack={"min_bet": 25.0, "max_bet": 10000.0},
    roulette={"num_tables": 6}
)
```

## 📁 Project Structure

```
casino_simulation/
├── __init__.py              # Package exports
├── simulation.py            # Main simulation engine
├── casino.py                # Casino with financial tracking
├── run_simulation.py        # CLI entry point
├── games/
│   ├── __init__.py
│   ├── base.py              # Base Game class
│   ├── blackjack.py         # 21/Blackjack
│   ├── roulette.py          # European Roulette
│   ├── poker.py             # Video Poker, Hold'em, 3-Card
│   ├── slots.py             # Slot machines
│   ├── baccarat.py          # Baccarat
│   └── craps.py             # Craps
├── entities/
│   ├── __init__.py
│   ├── player.py            # Player with strategies
│   └── dealer.py            # Dealer entity
├── utils/
│   ├── __init__.py
│   ├── config.py            # Configuration management
│   └── statistics.py        # Stats tracking
└── README.md
```

## ⚙️ Configuration

### SimulationConfig

```python
from casino_simulation import SimulationConfig, GameConfig, PlayerConfig

config = SimulationConfig(
    simulation_duration=1000.0,  # Time units
    random_seed=42,              # For reproducibility
    initial_casino_bankroll=1_000_000,
    casino_name="Grand Casino",
    
    # Game configurations
    games={
        "blackjack": GameConfig(
            enabled=True,
            min_bet=5.0,
            max_bet=5000.0,
            num_tables=3,
            seats_per_table=7,
        ),
        # ... other games
    },
    
    # Player generation
    player_config=PlayerConfig(
        initial_budget_range=(100.0, 10000.0),
        arrival_rate=0.5,
        strategy_distribution={
            "conservative": 0.3,
            "moderate": 0.5,
            "aggressive": 0.2,
        }
    ),
    
    report_interval=100.0,
    detailed_logging=False,
)
```

### Available Player Strategies

| Strategy | Description |
|----------|-------------|
| `conservative` | Small, consistent bets (2% of budget) |
| `moderate` | Balanced betting (5% of budget) |
| `aggressive` | High risk/reward (10% of budget) |
| `martingale` | Double after loss |
| `fibonacci` | Fibonacci betting sequence |
| `flat` | Same bet every time |

## 📊 Output

The simulation produces detailed reports including:

- **Financial Summary**: Bankroll, revenue, profit/loss, ROI
- **Game Breakdown**: Per-game revenue, wagers, rounds
- **Player Statistics**: Entry/exit counts, total profit
- **House Edge**: Theoretical vs actual
- **Revenue History**: Time series for analysis

## 🔧 Customization

### Add a New Game

```python
from casino_simulation.games import Game, Bet, RoundResult, GameResult

class MyGame(Game):
    def __init__(self, **kwargs):
        super().__init__(name="MyGame", **kwargs)
    
    def play_round(self, player, bets):
        # Implement game logic
        ...
    
    def get_house_edge(self):
        return 0.02  # 2% edge
```

### Modify Player Behavior

```python
from casino_simulation.entities import Player, PlayerStrategy

class CustomPlayer(Player):
    def calculate_bet_amount(self, game_min, game_max):
        # Custom betting logic
        return min(self.budget * 0.05, game_max)
```

## 📈 House Edges

| Game | House Edge |
|------|------------|
| Blackjack (basic strategy) | ~1.0% |
| European Roulette | 2.7% |
| Baccarat (banker) | 1.06% |
| Craps (pass line) | 1.41% |
| Slots | ~8% (configurable) |
| Video Poker | ~0.5% (optimal) |

## 📝 License

MIT License - Feel free to use and modify for your projects.

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- Additional game variants
- More betting strategies
- Real-time visualization
- Database persistence
- Web interface
