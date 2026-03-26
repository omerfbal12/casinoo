"""
Player entity for casino simulation.
Represents a gambler with budget, strategy, and game preferences.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, List, Dict, Any
import random

from ..games.base import Bet, RoundResult, GameResult


class PlayerStrategy(Enum):
    """Player betting strategies."""
    CONSERVATIVE = "conservative"  # Small, consistent bets
    MODERATE = "moderate"          # Balanced betting
    AGGRESSIVE = "aggressive"      # High risk, high reward
    MARTINGALE = "martingale"      # Double after loss
    FIBONACCI = "fibonacci"        # Fibonacci betting sequence
    FLAT = "flat"                  # Same bet every time


@dataclass
class PlayerStats:
    """Player statistics tracking."""
    total_wagers: float = 0.0
    total_winnings: float = 0.0
    games_played: int = 0
    rounds_played: int = 0
    biggest_win: float = 0.0
    biggest_loss: float = 0.0
    wins: int = 0
    losses: int = 0
    pushes: int = 0
    game_breakdown: Dict[str, Dict] = field(default_factory=dict)
    
    def record_round(self, game_name: str, wager: float, payout: float, result: GameResult):
        """Record a round result."""
        self.rounds_played += 1
        self.total_wagers += wager
        self.total_winnings += payout
        
        if result == GameResult.WIN or result == GameResult.BLACKJACK:
            self.wins += 1
        elif result == GameResult.LOSS or result == GameResult.BUST:
            self.losses += 1
        elif result == GameResult.PUSH:
            self.pushes += 1
        
        if payout > 0:
            if payout > self.biggest_win:
                self.biggest_win = payout
        elif payout < 0:
            if abs(payout) > self.biggest_loss:
                self.biggest_loss = abs(payout)
        
        # Game breakdown
        if game_name not in self.game_breakdown:
            self.game_breakdown[game_name] = {
                "rounds": 0, "wagers": 0.0, "winnings": 0.0
            }
        self.game_breakdown[game_name]["rounds"] += 1
        self.game_breakdown[game_name]["wagers"] += wager
        self.game_breakdown[game_name]["winnings"] += payout
    
    def get_net_profit(self) -> float:
        """Get net profit/loss."""
        return self.total_winnings - self.total_wagers
    
    def get_roi(self) -> float:
        """Get ROI percentage."""
        if self.total_wagers == 0:
            return 0.0
        return ((self.total_winnings - self.total_wagers) / self.total_wagers) * 100


class Player:
    """
    Casino player entity.
    
    Players have:
    - Budget that changes with wins/losses
    - Betting strategy
    - Game preferences
    - Session limits
    """
    
    _id_counter = 0
    
    def __init__(self, 
                 env: Any,  # Simulation environment
                 initial_budget: float,
                 strategy: PlayerStrategy = PlayerStrategy.MODERATE,
                 preferred_games: Optional[List[str]] = None,
                 session_duration: int = 50):
        Player._id_counter += 1
        self.id = Player._id_counter
        self.env = env
        
        self.initial_budget = initial_budget
        self.budget = initial_budget
        self.strategy = strategy
        self.preferred_games = preferred_games or ["blackjack", "roulette", "slots"]
        self.session_duration = session_duration
        
        # State
        self.current_game: Optional[str] = None
        self.rounds_in_session = 0
        self.is_active = True
        self.seated_at: Optional[tuple] = None  # (game_name, table_id, seat_id)
        
        # Betting state for strategies
        self.current_bet_multiplier = 1
        self.fibonacci_index = 0
        self.last_bet_amount = 0.0
        self.consecutive_losses = 0
        
        # Statistics
        self.stats = PlayerStats()
        
        # Bet amount calculation
        self.min_bet = max(1.0, initial_budget * 0.01)
        self.max_bet = min(initial_budget * 0.1, 10000.0)
    
    @property
    def net_profit(self) -> float:
        """Current net profit/loss."""
        return self.stats.get_net_profit()
    
    def calculate_bet_amount(self, game_min: float, game_max: float) -> float:
        """Calculate bet amount based on strategy and budget."""
        # Base bet based on strategy
        if self.strategy == PlayerStrategy.CONSERVATIVE:
            base = self.budget * 0.02
        elif self.strategy == PlayerStrategy.MODERATE:
            base = self.budget * 0.05
        elif self.strategy == PlayerStrategy.AGGRESSIVE:
            base = self.budget * 0.10
        elif self.strategy == PlayerStrategy.FLAT:
            base = self.min_bet * 2
        elif self.strategy == PlayerStrategy.MARTINGALE:
            # Double after loss
            if self.consecutive_losses > 0:
                base = self.last_bet_amount * 2
            else:
                base = self.min_bet * 2
        elif self.strategy == PlayerStrategy.FIBONACCI:
            # Fibonacci sequence
            fib = [1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144]
            if self.consecutive_losses < len(fib):
                base = self.min_bet * fib[self.consecutive_losses]
            else:
                base = self.min_bet * fib[-1]
        else:
            base = self.budget * 0.05
        
        # Apply strategy multiplier
        bet = base * self.current_bet_multiplier
        
        # Clamp to limits
        bet = max(game_min, min(bet, game_max, self.budget * 0.5))
        
        return round(bet, 2)
    
    def update_strategy_after_round(self, result: GameResult, payout: float):
        """Update betting strategy based on round outcome."""
        if self.strategy == PlayerStrategy.MARTINGALE:
            if result in (GameResult.WIN, GameResult.BLACKJACK):
                self.consecutive_losses = 0
                self.current_bet_multiplier = 1
            else:
                self.consecutive_losses += 1
        elif self.strategy == PlayerStrategy.FIBONACCI:
            if result in (GameResult.WIN, GameResult.BLACKJACK):
                self.consecutive_losses = 0
                self.fibonacci_index = 0
            else:
                self.consecutive_losses += 1
        else:
            # For other strategies, occasionally adjust
            if result == GameResult.LOSS and random.random() < 0.3:
                self.current_bet_multiplier = min(self.current_bet_multiplier * 1.1, 2.0)
            elif result == GameResult.WIN and random.random() < 0.5:
                self.current_bet_multiplier = max(self.current_bet_multiplier * 0.9, 0.5)
    
    def place_bet(self, game_name: str, game_min: float, game_max: float) -> Optional[Bet]:
        """Place a bet on a game."""
        if not self.is_active or self.budget <= 0:
            return None
        
        amount = self.calculate_bet_amount(game_min, game_max)
        
        if amount > self.budget:
            amount = self.budget
        
        if amount < game_min:
            return None
        
        self.budget -= amount
        self.last_bet_amount = amount
        
        return Bet(
            player_id=self.id,
            amount=amount,
            bet_type="standard",
            details={"game": game_name}
        )
    
    def receive_payout(self, payout: float, result: GameResult, game_name: str):
        """Receive payout from a round."""
        self.budget += payout if payout > 0 else 0
        self.stats.record_round(game_name, self.last_bet_amount, payout, result)
        self.rounds_in_session += 1
        
        # Update strategy
        self.update_strategy_after_round(result, payout)
    
    def should_continue(self) -> bool:
        """Check if player should continue playing."""
        if not self.is_active:
            return False
        
        # Budget depleted
        if self.budget <= 0:
            return False
        
        # Session duration limit
        if self.rounds_in_session >= self.session_duration:
            return False
        
        # Random departure chance based on budget changes
        if self.rounds_in_session > 5:
            # More likely to leave if losing big or winning big
            profit_ratio = self.net_profit / self.initial_budget
            if profit_ratio < -0.5:  # Lost 50%
                return random.random() > 0.3
            if profit_ratio > 1.0:  # Doubled money
                return random.random() > 0.4
        
        return True
    
    def choose_game(self, available_games: List[str]) -> Optional[str]:
        """Choose which game to play."""
        preferred = [g for g in self.preferred_games if g in available_games]
        if preferred:
            return random.choice(preferred)
        if available_games:
            return random.choice(available_games)
        return None
    
    def get_stats(self) -> Dict[str, Any]:
        """Get player statistics."""
        return {
            "id": self.id,
            "initial_budget": self.initial_budget,
            "current_budget": self.budget,
            "net_profit": self.net_profit,
            "roi": self.stats.get_roi(),
            "rounds_played": self.stats.rounds_played,
            "wins": self.stats.wins,
            "losses": self.stats.losses,
            "strategy": self.strategy.value,
            "game_breakdown": self.stats.game_breakdown,
        }
    
    def reset(self):
        """Reset player for new session."""
        self.budget = self.initial_budget
        self.rounds_in_session = 0
        self.is_active = True
        self.current_game = None
        self.seated_at = None
        self.stats = PlayerStats()
        self.current_bet_multiplier = 1
        self.consecutive_losses = 0
        self.fibonacci_index = 0
    
    def __repr__(self):
        return (f"Player({self.id}, budget=${self.budget:.2f}, "
                f"strategy={self.strategy.value}, rounds={self.rounds_in_session})")
