"""
Dealer entity for casino simulation.
Handles game dealing and outcome determination.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Any
import random

from ..games.base import GameResult


@dataclass
class DealerStats:
    """Dealer performance statistics."""
    hands_dealt: int = 0
    players_served: int = 0
    total_wagers_handled: float = 0.0
    games_worked: int = 0


class Dealer:
    """
    Casino dealer entity.
    
    Dealers work at specific games and handle rounds.
    """
    
    _id_counter = 0
    
    def __init__(self, 
                 game_name: str,
                 skill_level: float = 1.0):  # 1.0 = standard, affects game speed
        Dealer._id_counter += 1
        self.id = Dealer._id_counter
        self.game_name = game_name
        self.skill_level = skill_level
        
        # State
        self.is_active = True
        self.current_table: Optional[int] = None
        self.players_at_table: int = 0
        
        # Statistics
        self.stats = DealerStats()
    
    def deal_card(self) -> int:
        """Deal a single card (1-10, with face cards as 10, ace as 1 or 14)."""
        return random.randint(1, 13)
    
    def deal_card_value(self, ace_high: bool = False) -> int:
        """Deal a card and return its blackjack value."""
        card = self.deal_card()
        if card == 1:
            return 11 if ace_high else 1
        elif card >= 10:
            return 10
        return card
    
    def spin_roulette(self) -> int:
        """Spin roulette wheel (European: 0-36)."""
        return random.randint(0, 36)
    
    def roll_dice(self, num_dice: int = 2) -> List[int]:
        """Roll dice."""
        return [random.randint(1, 6) for _ in range(num_dice)]
    
    def spin_slots(self, reels: int = 3) -> List[str]:
        """Spin slot machine reels."""
        symbols = ["cherry", "lemon", "orange", "plum", "bell", "bar", "7", "jackpot"]
        return [random.choice(symbols) for _ in range(reels)]
    
    def deal_baccarat(self) -> tuple:
        """Deal baccarat hands."""
        player_hand = [self.deal_card_value() for _ in range(2)]
        banker_hand = [self.deal_card_value() for _ in range(2)]
        return player_hand, banker_hand
    
    def evaluate_blackjack_hand(self, cards: List[int]) -> tuple:
        """
        Evaluate a blackjack hand.
        Returns (total, is_soft, is_bust, is_blackjack)
        """
        total = sum(cards)
        aces = cards.count(11) + cards.count(1)  # Handle both representations
        
        # Count actual aces (could be 1 or 11)
        # Cards list has raw values, need to adjust
        adjusted_total = 0
        ace_count = 0
        for card in cards:
            if card == 1 or card == 11:
                ace_count += 1
                adjusted_total += 11
            else:
                adjusted_total += card
        
        # Adjust for aces if bust
        while adjusted_total > 21 and ace_count > 0:
            adjusted_total -= 10
            ace_count -= 1
        
        is_bust = adjusted_total > 21
        is_blackjack = len(cards) == 2 and adjusted_total == 21
        is_soft = 11 in cards and adjusted_total <= 21
        
        return adjusted_total, is_soft, is_bust, is_blackjack
    
    def record_hand(self, wagers: float):
        """Record a hand dealt."""
        self.stats.hands_dealt += 1
        self.stats.total_wagers_handled += wagers
    
    def get_stats(self) -> dict:
        """Get dealer statistics."""
        return {
            "id": self.id,
            "game": self.game_name,
            "skill_level": self.skill_level,
            "hands_dealt": self.stats.hands_dealt,
            "players_served": self.stats.players_served,
            "total_wagers": self.stats.total_wagers_handled,
        }
    
    def __repr__(self):
        return f"Dealer({self.id}, {self.game_name})"
