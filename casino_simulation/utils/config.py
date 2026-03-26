"""
Simulation configuration management.
Allows for configurable parameters and runtime updates.
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, Any, Optional
import json
import random


@dataclass
class GameConfig:
    """Configuration for a single game."""
    enabled: bool = True
    min_bet: float = 1.0
    max_bet: float = 10000.0
    num_tables: int = 1
    seats_per_table: int = 7
    custom_params: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PlayerConfig:
    """Configuration for player generation."""
    initial_budget_range: tuple = (100.0, 10000.0)
    arrival_rate: float = 0.5  # Players per time unit
    departure_probability: float = 0.1  # Per round
    max_session_duration: int = 100
    min_bet_ratio: float = 0.01  # Min bet as % of budget
    max_bet_ratio: float = 0.1  # Max bet as % of budget
    strategy_distribution: Dict[str, float] = field(default_factory=lambda: {
        "conservative": 0.3,
        "moderate": 0.5,
        "aggressive": 0.2,
    })


@dataclass
class SimulationConfig:
    """
    Main simulation configuration.
    All parameters can be updated at runtime.
    """
    # Simulation settings
    simulation_duration: float = 1000.0
    time_unit: str = "minutes"
    random_seed: Optional[int] = None
    
    # Casino settings
    initial_casino_bankroll: float = 1000000.0
    casino_name: str = "Grand Casino"
    
    # Game configurations
    games: Dict[str, GameConfig] = field(default_factory=lambda: {
        "blackjack": GameConfig(
            enabled=True,
            min_bet=5.0,
            max_bet=5000.0,
            num_tables=3,
            seats_per_table=7,
        ),
        "roulette": GameConfig(
            enabled=True,
            min_bet=1.0,
            max_bet=10000.0,
            num_tables=4,
            seats_per_table=8,
        ),
        "poker": GameConfig(
            enabled=True,
            min_bet=10.0,
            max_bet=2000.0,
            num_tables=2,
            seats_per_table=6,
        ),
        "slots": GameConfig(
            enabled=True,
            min_bet=0.25,
            max_bet=100.0,
            num_tables=50,  # Slot machines
            seats_per_table=1,
        ),
        "baccarat": GameConfig(
            enabled=True,
            min_bet=10.0,
            max_bet=10000.0,
            num_tables=2,
            seats_per_table=7,
        ),
        "craps": GameConfig(
            enabled=True,
            min_bet=5.0,
            max_bet=5000.0,
            num_tables=2,
            seats_per_table=8,
        ),
    })
    
    # Player configuration
    player_config: PlayerConfig = field(default_factory=PlayerConfig)
    
    # Reporting
    report_interval: float = 100.0
    detailed_logging: bool = False
    
    def __post_init__(self):
        """Set random seed if provided."""
        if self.random_seed is not None:
            random.seed(self.random_seed)
    
    def update(self, **kwargs):
        """Update configuration parameters at runtime."""
        for key, value in kwargs.items():
            if hasattr(self, key):
                if isinstance(getattr(self, key), dict) and isinstance(value, dict):
                    getattr(self, key).update(value)
                else:
                    setattr(self, key, value)
            elif key in self.games:
                if isinstance(value, GameConfig):
                    self.games[key] = value
                elif isinstance(value, dict):
                    self.games[key].custom_params.update(value)
    
    def get_game_config(self, game_name: str) -> Optional[GameConfig]:
        """Get configuration for a specific game."""
        return self.games.get(game_name)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary."""
        return {
            "simulation_duration": self.simulation_duration,
            "time_unit": self.time_unit,
            "random_seed": self.random_seed,
            "initial_casino_bankroll": self.initial_casino_bankroll,
            "casino_name": self.casino_name,
            "games": {k: asdict(v) for k, v in self.games.items()},
            "player_config": asdict(self.player_config),
            "report_interval": self.report_interval,
            "detailed_logging": self.detailed_logging,
        }
    
    def to_json(self, filepath: str):
        """Save configuration to JSON file."""
        with open(filepath, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
    
    @classmethod
    def from_json(cls, filepath: str) -> "SimulationConfig":
        """Load configuration from JSON file."""
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        # Reconstruct game configs
        games = {}
        for name, config in data.get("games", {}).items():
            games[name] = GameConfig(**config)
        
        # Reconstruct player config
        player_config = PlayerConfig(**data.get("player_config", {}))
        
        return cls(
            simulation_duration=data.get("simulation_duration", 1000.0),
            time_unit=data.get("time_unit", "minutes"),
            random_seed=data.get("random_seed"),
            initial_casino_bankroll=data.get("initial_casino_bankroll", 1000000.0),
            casino_name=data.get("casino_name", "Grand Casino"),
            games=games,
            player_config=player_config,
            report_interval=data.get("report_interval", 100.0),
            detailed_logging=data.get("detailed_logging", False),
        )
    
    @classmethod
    def default(cls) -> "SimulationConfig":
        """Create default configuration."""
        return cls()
    
    @classmethod
    def quick_test(cls) -> "SimulationConfig":
        """Create configuration for quick testing."""
        return cls(
            simulation_duration=100.0,
            random_seed=42,
            report_interval=25.0,
            player_config=PlayerConfig(
                arrival_rate=1.0,
                initial_budget_range=(500.0, 2000.0),
            ),
        )
