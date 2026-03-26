"""
Casino class - Central hub for all games and financial tracking.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from datetime import datetime
from .games import Game, Blackjack, Roulette, Poker, Slots, Baccarat, Craps
from .utils.config import SimulationConfig


@dataclass
class CasinoFinancials:
    """Tracks all casino financial metrics."""
    initial_bankroll: float
    current_bankroll: float = 0.0
    total_revenue: float = 0.0
    total_wagers: float = 0.0
    total_payouts: float = 0.0
    peak_bankroll: float = 0.0
    low_bankroll: float = 0.0
    
    # Per-game tracking
    game_revenue: Dict[str, float] = field(default_factory=dict)
    game_wagers: Dict[str, float] = field(default_factory=dict)
    game_rounds: Dict[str, int] = field(default_factory=dict)
    
    # Time series for analysis
    revenue_history: List[Dict[str, Any]] = field(default_factory=list)
    
    def __post_init__(self):
        self.peak_bankroll = self.initial_bankroll
        self.low_bankroll = self.initial_bankroll
        self.current_bankroll = self.initial_bankroll
    
    def record_round(self, game_name: str, wagers: float, payouts: float):
        """Record financial data from a game round."""
        revenue = wagers - payouts
        
        # Update totals
        self.total_wagers += wagers
        self.total_payouts += payouts
        self.total_revenue += revenue
        self.current_bankroll += revenue
        
        # Update peaks and lows
        if self.current_bankroll > self.peak_bankroll:
            self.peak_bankroll = self.current_bankroll
        if self.current_bankroll < self.low_bankroll:
            self.low_bankroll = self.current_bankroll
        
        # Per-game tracking
        if game_name not in self.game_revenue:
            self.game_revenue[game_name] = 0.0
            self.game_wagers[game_name] = 0.0
            self.game_rounds[game_name] = 0
        
        self.game_revenue[game_name] += revenue
        self.game_wagers[game_name] += wagers
        self.game_rounds[game_name] += 1
    
    def record_snapshot(self, timestamp: float):
        """Record a financial snapshot for time series analysis."""
        snapshot = {
            "timestamp": timestamp,
            "bankroll": self.current_bankroll,
            "total_revenue": self.total_revenue,
            "total_wagers": self.total_wagers,
            "total_payouts": self.total_payouts,
        }
        self.revenue_history.append(snapshot)
    
    def get_profit_loss(self) -> float:
        """Get total profit/loss."""
        return self.current_bankroll - self.initial_bankroll
    
    def get_roi(self) -> float:
        """Get return on investment percentage."""
        if self.initial_bankroll == 0:
            return 0.0
        return ((self.current_bankroll - self.initial_bankroll) / self.initial_bankroll) * 100
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get comprehensive financial statistics."""
        return {
            "initial_bankroll": self.initial_bankroll,
            "current_bankroll": self.current_bankroll,
            "total_revenue": self.total_revenue,
            "total_wagers": self.total_wagers,
            "total_payouts": self.total_payouts,
            "profit_loss": self.get_profit_loss(),
            "roi_percent": self.get_roi(),
            "peak_bankroll": self.peak_bankroll,
            "low_bankroll": self.low_bankroll,
            "game_breakdown": {
                game: {
                    "revenue": self.game_revenue.get(game, 0),
                    "wagers": self.game_wagers.get(game, 0),
                    "rounds": self.game_rounds.get(game, 0),
                }
                for game in self.game_revenue.keys()
            }
        }


class Casino:
    """
    Main casino class that manages all games and financial tracking.
    """
    
    def __init__(self, config: SimulationConfig, env: Any):
        self.config = config
        self.env = env
        self.name = config.casino_name
        
        # Initialize financials
        self.financials = CasinoFinancials(
            initial_bankroll=config.initial_casino_bankroll
        )
        
        # Initialize games
        self.games: Dict[str, Game] = {}
        self._initialize_games()
        
        # Statistics
        self.total_players_entered = 0
        self.total_players_left = 0
        self.total_rounds_played = 0
        
    def _initialize_games(self):
        """Initialize all enabled games."""
        game_classes = {
            "blackjack": Blackjack,
            "roulette": Roulette,
            "poker": Poker,
            "slots": Slots,
            "baccarat": Baccarat,
            "craps": Craps,
        }
        
        for game_name, game_config in self.config.games.items():
            if game_config.enabled and game_name in game_classes:
                GameClass = game_classes[game_name]
                self.games[game_name] = GameClass(
                    env=self.env,
                    min_bet=game_config.min_bet,
                    max_bet=game_config.max_bet,
                    num_tables=game_config.num_tables,
                    seats_per_table=game_config.seats_per_table,
                )
    
    def get_game(self, game_name: str) -> Optional[Game]:
        """Get a specific game by name."""
        return self.games.get(game_name.lower())
    
    def get_available_games(self) -> List[Game]:
        """Get all games with available seats."""
        return [game for game in self.games.values() if game.can_accept_player()]
    
    def record_game_round(self, game_name: str, wagers: float, payouts: float):
        """Record financial data from a game round."""
        self.financials.record_round(game_name, wagers, payouts)
        self.total_rounds_played += 1
    
    def player_entered(self):
        """Record a player entering the casino."""
        self.total_players_entered += 1
    
    def player_left(self):
        """Record a player leaving the casino."""
        self.total_players_left += 1
    
    def take_financial_snapshot(self):
        """Record current financial state."""
        self.financials.record_snapshot(self.env.now)
    
    def get_financial_report(self) -> Dict[str, Any]:
        """Get comprehensive financial report."""
        return {
            "casino_name": self.name,
            "timestamp": self.env.now,
            "financials": self.financials.get_statistics(),
            "games": {
                name: game.get_statistics() 
                for name, game in self.games.items()
            },
            "player_stats": {
                "entered": self.total_players_entered,
                "left": self.total_players_left,
                "currently_inside": self.total_players_entered - self.total_players_left,
            },
            "total_rounds": self.total_rounds_played,
        }
    
    def get_house_edge_summary(self) -> Dict[str, float]:
        """Get house edge for all games."""
        return {
            name: game.get_house_edge()
            for name, game in self.games.items()
        }
    
    def update_config(self, **kwargs):
        """Update casino configuration at runtime."""
        self.config.update(**kwargs)
        
        # Apply changes to games if needed
        for game_name, game_config in self.config.games.items():
            if game_name in self.games:
                game = self.games[game_name]
                if hasattr(game, 'min_bet'):
                    game.min_bet = game_config.min_bet
                if hasattr(game, 'max_bet'):
                    game.max_bet = game_config.max_bet
    
    def reset(self):
        """Reset casino state for a new simulation."""
        self.financials = CasinoFinancials(
            initial_bankroll=self.config.initial_casino_bankroll
        )
        self.total_players_entered = 0
        self.total_players_left = 0
        self.total_rounds_played = 0
        
        for game in self.games.values():
            game.reset()
    
    def __repr__(self):
        return (f"Casino({self.name}, bankroll=${self.financials.current_bankroll:.2f}, "
                f"games={len(self.games)})")
