"""
Statistics tracking and analysis utilities.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List
import statistics


@dataclass
class GameStats:
    """Statistics for a single game."""
    rounds: int = 0
    total_wagers: float = 0.0
    total_payouts: float = 0.0
    wins: int = 0
    losses: int = 0
    pushes: int = 0
    wagers_history: List[float] = field(default_factory=list)
    payouts_history: List[float] = field(default_factory=list)
    
    def record_round(self, wager: float, payout: float):
        """Record a round."""
        self.rounds += 1
        self.total_wagers += wager
        self.total_payouts += payout
        self.wagers_history.append(wager)
        self.payouts_history.append(payout)
        
        if payout > wager:
            self.wins += 1
        elif payout < wager:
            self.losses += 1
        else:
            self.pushes += 1
    
    def get_average_wager(self) -> float:
        """Get average wager."""
        if not self.wagers_history:
            return 0.0
        return statistics.mean(self.wagers_history)
    
    def get_win_rate(self) -> float:
        """Get win rate (0.0 to 1.0)."""
        total = self.wins + self.losses
        if total == 0:
            return 0.0
        return self.wins / total
    
    def get_house_edge(self) -> float:
        """Calculate actual house edge."""
        if self.total_wagers == 0:
            return 0.0
        return (self.total_wagers - self.total_payouts) / self.total_wagers


class StatisticsTracker:
    """
    Tracks and analyzes simulation statistics.
    """
    
    def __init__(self):
        self.game_stats: Dict[str, GameStats] = {}
        self.total_rounds = 0
        self.total_wagers = 0.0
        self.total_payouts = 0.0
        self.start_time = 0.0
        self.end_time = 0.0
    
    def record_round(self, game_name: str, wager: float, payout: float):
        """Record a round result."""
        if game_name not in self.game_stats:
            self.game_stats[game_name] = GameStats()
        
        self.game_stats[game_name].record_round(wager, payout)
        self.total_rounds += 1
        self.total_wagers += wager
        self.total_payouts += payout
    
    def get_game_stats(self, game_name: str) -> GameStats:
        """Get statistics for a specific game."""
        return self.game_stats.get(game_name, GameStats())
    
    def get_summary(self) -> Dict[str, Any]:
        """Get comprehensive statistics summary."""
        return {
            "total_rounds": self.total_rounds,
            "total_wagers": self.total_wagers,
            "total_payouts": self.total_payouts,
            "overall_house_edge": (self.total_wagers - self.total_payouts) / self.total_wagers if self.total_wagers > 0 else 0,
            "games": {
                name: {
                    "rounds": stats.rounds,
                    "wagers": stats.total_wagers,
                    "payouts": stats.total_payouts,
                    "wins": stats.wins,
                    "losses": stats.losses,
                    "pushes": stats.pushes,
                    "win_rate": stats.get_win_rate(),
                    "house_edge": stats.get_house_edge(),
                    "avg_wager": stats.get_average_wager(),
                }
                for name, stats in self.game_stats.items()
            }
        }
    
    def get_game_comparison(self) -> Dict[str, Dict[str, float]]:
        """Compare games by key metrics."""
        comparison = {}
        for name, stats in self.game_stats.items():
            comparison[name] = {
                "house_edge": stats.get_house_edge(),
                "win_rate": stats.get_win_rate(),
                "avg_wager": stats.get_average_wager(),
                "rounds": stats.rounds,
            }
        return comparison
    
    def reset(self):
        """Reset all statistics."""
        self.game_stats = {}
        self.total_rounds = 0
        self.total_wagers = 0.0
        self.total_payouts = 0.0
    
    def __repr__(self):
        return f"StatisticsTracker(rounds={self.total_rounds}, games={len(self.game_stats)})"
