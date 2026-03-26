"""
Roulette game implementation.
European roulette (single zero) with all standard bets.
"""

from typing import List, Dict, Any, Optional
import random

from .base import Game, Bet, RoundResult, GameResult


class Roulette(Game):
    """
    European Roulette (single zero).
    
    Betting options:
    - Straight up (35:1)
    - Split (17:1)
    - Street (11:1)
    - Corner (8:1)
    - Line (5:1)
    - Dozen (2:1)
    - Column (2:1)
    - Red/Black (1:1)
    - Odd/Even (1:1)
    - Low/High (1:1)
    """
    
    # Payout multipliers (profit ratio, not including original bet)
    PAYOUTS = {
        "straight": 35,
        "split": 17,
        "street": 11,
        "corner": 8,
        "line": 5,
        "dozen": 2,
        "column": 2,
        "red": 1,
        "black": 1,
        "odd": 1,
        "even": 1,
        "low": 1,
        "high": 1,
    }
    
    # Red numbers
    RED_NUMBERS = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}
    
    def __init__(self, **kwargs):
        super().__init__(name="Roulette", **kwargs)
        
        # European wheel: 0-36 (37 numbers)
        self.numbers = list(range(37))
        self.wheel_type = "european"  # vs "american" (double zero)
    
    def _spin(self) -> int:
        """Spin the wheel."""
        return random.choice(self.numbers)
    
    def _is_red(self, num: int) -> bool:
        """Check if number is red."""
        return num in self.RED_NUMBERS
    
    def _is_black(self, num: int) -> bool:
        """Check if number is black."""
        return num != 0 and not self._is_red(num)
    
    def _is_odd(self, num: int) -> bool:
        """Check if number is odd."""
        return num != 0 and num % 2 == 1
    
    def _is_even(self, num: int) -> bool:
        """Check if number is even."""
        return num != 0 and num % 2 == 0
    
    def _is_low(self, num: int) -> bool:
        """Check if number is 1-18."""
        return 1 <= num <= 18
    
    def _is_high(self, num: int) -> bool:
        """Check if number is 19-36."""
        return 19 <= num <= 36
    
    def _determine_payout(self, number: int, bet: Bet) -> float:
        """Determine payout for a bet."""
        bet_type = bet.bet_type
        details = bet.details
        
        payout = 0
        
        if bet_type == "straight":
            # Bet on specific number
            target = details.get("number", 0)
            if number == target:
                payout = bet.amount * (1 + self.PAYOUTS["straight"])
        
        elif bet_type == "red":
            if self._is_red(number):
                payout = bet.amount * (1 + self.PAYOUTS["red"])
        
        elif bet_type == "black":
            if self._is_black(number):
                payout = bet.amount * (1 + self.PAYOUTS["black"])
        
        elif bet_type == "odd":
            if self._is_odd(number):
                payout = bet.amount * (1 + self.PAYOUTS["odd"])
        
        elif bet_type == "even":
            if self._is_even(number):
                payout = bet.amount * (1 + self.PAYOUTS["even"])
        
        elif bet_type == "low":
            if self._is_low(number):
                payout = bet.amount * (1 + self.PAYOUTS["low"])
        
        elif bet_type == "high":
            if self._is_high(number):
                payout = bet.amount * (1 + self.PAYOUTS["high"])
        
        elif bet_type == "dozen":
            dozen = details.get("dozen", 1)  # 1, 2, or 3
            if dozen == 1 and 1 <= number <= 12:
                payout = bet.amount * (1 + self.PAYOUTS["dozen"])
            elif dozen == 2 and 13 <= number <= 24:
                payout = bet.amount * (1 + self.PAYOUTS["dozen"])
            elif dozen == 3 and 25 <= number <= 36:
                payout = bet.amount * (1 + self.PAYOUTS["dozen"])
        
        elif bet_type == "column":
            col = details.get("column", 1)  # 1, 2, or 3
            if number != 0 and (number - 1) % 3 == (col - 1):
                payout = bet.amount * (1 + self.PAYOUTS["column"])
        
        return payout
    
    def play_round(self, player, bets: List[Bet]) -> List[RoundResult]:
        """Play a round of roulette."""
        results = []
        
        # Spin the wheel
        winning_number = self._spin()
        
        for bet in bets:
            payout = self._determine_payout(winning_number, bet)
            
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
                    "winning_number": winning_number,
                    "is_red": self._is_red(winning_number),
                    "is_black": self._is_black(winning_number),
                    "is_zero": winning_number == 0,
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
        """European roulette house edge: 1/37 ≈ 2.7%."""
        return 1 / 37  # 2.7%
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get roulette-specific statistics."""
        stats = super().get_statistics()
        stats.update({
            "wheel_type": self.wheel_type,
            "numbers": len(self.numbers),
        })
        return stats
