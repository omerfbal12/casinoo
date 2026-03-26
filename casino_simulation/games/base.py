"""
Base Game class for all casino games.
Provides common interface and utilities for game implementations.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional, List, Dict
import random


class GameResult(Enum):
    """Outcome of a game round."""
    WIN = "win"
    LOSS = "loss"
    PUSH = "push"  # Tie, return bet
    BLACKJACK = "blackjack"
    BUST = "bust"


@dataclass
class Bet:
    """Represents a player bet."""
    player_id: int
    amount: float
    bet_type: str
    details: Dict[str, Any] = field(default_factory=dict)
    
    def validate(self, min_bet: float, max_bet: float) -> bool:
        """Validate bet amount."""
        return min_bet <= self.amount <= max_bet


@dataclass
class RoundResult:
    """Result of a game round for a player."""
    player_id: int
    bet: Bet
    result: GameResult
    payout: float  # Net payout (positive = win, negative = loss, 0 = push)
    multiplier: float  # Payout multiplier
    details: Dict[str, Any] = field(default_factory=dict)


class Game(ABC):
    """
    Abstract base class for all casino games.
    
    All games must implement:
    - play_round(): Execute one round of the game
    - get_house_edge(): Return the theoretical house edge
    - get_min_bet() / get_max_bet(): Bet limits
    """
    
    def __init__(self, 
                 name: str,
                 env: Any,  # Simulation environment (SimpleEnvironment or simpy.Environment)
                 min_bet: float = 1.0,
                 max_bet: float = 10000.0,
                 num_tables: int = 1,
                 seats_per_table: int = 7):
        self.name = name
        self.env = env
        self.min_bet = min_bet
        self.max_bet = max_bet
        self.num_tables = num_tables
        self.seats_per_table = seats_per_table
        
        # Game statistics
        self.total_rounds = 0
        self.total_wagers = 0.0
        self.total_payouts = 0.0
        self.players_served = 0
        
        # Financial tracking
        self.revenue = 0.0  # House profit
        
        # Available tables (seats)
        self.tables: Dict[int, List[Optional[int]]] = {
            i: [None] * seats_per_table for i in range(num_tables)
        }
        
    @abstractmethod
    def play_round(self, player, bets: List[Bet]) -> List[RoundResult]:
        """Execute one round of the game with given bets."""
        pass
    
    @abstractmethod
    def get_house_edge(self) -> float:
        """Return the theoretical house edge (0.0 to 1.0)."""
        pass
    
    def get_min_bet(self) -> float:
        """Get minimum bet for this game."""
        return self.min_bet
    
    def get_max_bet(self) -> float:
        """Get maximum bet for this game."""
        return self.max_bet
    
    def can_accept_player(self) -> bool:
        """Check if game has available seats."""
        for table_seats in self.tables.values():
            if None in table_seats:
                return True
        return False
    
    def seat_player(self, player_id: int) -> Optional[tuple]:
        """Seat a player at a table. Returns (table_id, seat_id) or None."""
        for table_id, seats in self.tables.items():
            for seat_id, occupant in enumerate(seats):
                if occupant is None:
                    seats[seat_id] = player_id
                    return (table_id, seat_id)
        return None
    
    def unseat_player(self, player_id: int) -> bool:
        """Remove a player from their seat."""
        for table_id, seats in self.tables.items():
            for seat_id, occupant in enumerate(seats):
                if occupant == player_id:
                    seats[seat_id] = None
                    return True
        return False
    
    def calculate_revenue(self, wagers: float, payouts: float) -> float:
        """Calculate house revenue from a round."""
        revenue = wagers - payouts
        self.revenue += revenue
        self.total_wagers += wagers
        self.total_payouts += payouts
        return revenue
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get game statistics."""
        avg_wager = self.total_wagers / self.total_rounds if self.total_rounds > 0 else 0
        actual_edge = (self.total_wagers - self.total_payouts) / self.total_wagers if self.total_wagers > 0 else 0
        
        return {
            "name": self.name,
            "total_rounds": self.total_rounds,
            "total_wagers": self.total_wagers,
            "total_payouts": self.total_payouts,
            "revenue": self.revenue,
            "average_wager": avg_wager,
            "theoretical_edge": self.get_house_edge(),
            "actual_edge": actual_edge,
            "players_served": self.players_served,
        }
    
    def reset(self):
        """Reset game statistics."""
        self.total_rounds = 0
        self.total_wagers = 0.0
        self.total_payouts = 0.0
        self.players_served = 0
        self.revenue = 0.0
        self.tables = {
            i: [None] * self.seats_per_table for i in range(self.num_tables)
        }
    
    def __repr__(self):
        return f"{self.name}(rounds={self.total_rounds}, revenue=${self.revenue:.2f})"
