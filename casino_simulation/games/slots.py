"""
Slot machine game implementation.
Multiple slot machine types with configurable paytables.
"""

from typing import List, Dict, Any
import random

from .base import Game, Bet, RoundResult, GameResult


class Slots(Game):
    """
    Slot machine game.
    
    Features:
    - 3-reel classic slots
    - 5-reel video slots
    - Multiple paylines
    - Progressive jackpot option
    - Configurable RTP (Return to Player)
    """
    
    # Symbol definitions with values
    SYMBOLS = {
        "cherry": 1,
        "lemon": 2,
        "orange": 3,
        "plum": 4,
        "bell": 5,
        "bar": 6,
        "7": 7,
        "jackpot": 8,
    }
    
    # Paytable: (symbol, count) -> multiplier
    PAYTABLE = {
        ("jackpot", 3): 1000,
        ("7", 3): 100,
        ("bar", 3): 50,
        ("bell", 3): 25,
        ("plum", 3): 15,
        ("orange", 3): 10,
        ("lemon", 3): 5,
        ("cherry", 3): 3,
        ("cherry", 2): 2,
        ("cherry", 1): 1,
    }
    
    def __init__(self, **kwargs):
        super().__init__(name="Slots", **kwargs)
        
        # Slot machine settings
        self.reels = 3
        self.rtp = 0.92  # 92% return to player (house edge ~8%)
        self.jackpot_enabled = True
        self.jackpot_pool = 0.0
        
        # Weight distribution for symbols (lower = rarer)
        self.symbol_weights = {
            "cherry": 30,
            "lemon": 25,
            "orange": 20,
            "plum": 15,
            "bell": 12,
            "bar": 8,
            "7": 5,
            "jackpot": 2,
        }
    
    def _spin_reels(self) -> List[str]:
        """Spin the slot machine reels."""
        symbols = list(self.symbol_weights.keys())
        weights = list(self.symbol_weights.values())
        
        result = []
        for _ in range(self.reels):
            symbol = random.choices(symbols, weights=weights)[0]
            result.append(symbol)
        
        return result
    
    def _calculate_payout(self, reels: List[str], bet_amount: float) -> float:
        """Calculate payout for a spin."""
        # Count occurrences
        symbol_counts = {}
        for symbol in reels:
            symbol_counts[symbol] = symbol_counts.get(symbol, 0) + 1
        
        # Check paytable
        max_payout = 0
        
        for (symbol, count), multiplier in self.PAYTABLE.items():
            if symbol in symbol_counts and symbol_counts[symbol] >= count:
                payout = bet_amount * multiplier
                if payout > max_payout:
                    max_payout = payout
        
        # Jackpot contribution (small % goes to jackpot)
        if self.jackpot_enabled:
            self.jackpot_pool += bet_amount * 0.01  # 1% to jackpot
        
        # Check for jackpot (3 jackpots)
        if reels.count("jackpot") == 3 and self.jackpot_enabled:
            max_payout += self.jackpot_pool
            self.jackpot_pool = 0  # Reset jackpot
        
        return max_payout
    
    def play_round(self, player, bets: List[Bet]) -> List[RoundResult]:
        """Play a round on the slot machine."""
        results = []
        
        for bet in bets:
            # Spin the reels
            reels = self._spin_reels()
            
            # Calculate payout
            payout = self._calculate_payout(reels, bet.amount)
            
            # Determine result
            if payout > bet.amount:
                result = GameResult.WIN
            elif payout == bet.amount:
                result = GameResult.PUSH
            else:
                result = GameResult.LOSS
                payout = 0
            
            net_payout = payout - bet.amount
            
            results.append(RoundResult(
                player_id=bet.player_id,
                bet=bet,
                result=result,
                payout=net_payout,
                multiplier=payout / bet.amount if bet.amount > 0 else 0,
                details={
                    "reels": reels,
                    "jackpot_pool": self.jackpot_pool,
                }
            ))
            
            self.total_rounds += 1
        
        # Calculate revenue
        total_wagers = sum(b.amount for b in bets)
        total_payouts = sum(r.payout + r.bet.amount for r in results)
        self.calculate_revenue(total_wagers, total_payouts)
        
        self.players_served += len(bets)
        
        return results
    
    def get_house_edge(self) -> float:
        """Slot machine house edge (100% - RTP)."""
        return 1 - self.rtp
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get slots-specific statistics."""
        stats = super().get_statistics()
        stats.update({
            "reels": self.reels,
            "rtp": self.rtp,
            "jackpot_enabled": self.jackpot_enabled,
            "current_jackpot": self.jackpot_pool,
        })
        return stats
