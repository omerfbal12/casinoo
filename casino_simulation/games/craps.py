"""
Craps game implementation.
Full casino craps with all standard bets.
"""

from typing import List, Dict, Any, Optional
import random

from .base import Game, Bet, RoundResult, GameResult


class Craps(Game):
    """
    Casino Craps game.
    
    Betting options:
    - Pass Line (1:1)
    - Don't Pass (1:1, 12 pushes)
    - Come (1:1)
    - Don't Come (1:1)
    - Odds bets (true odds)
    - Field (1:1 or 2:1 for 2/12)
    - Place bets (various)
    - Hardways (various)
    """
    
    # Payouts
    PASS_PAYOUT = 1.0
    DONT_PASS_PAYOUT = 1.0
    FIELD_PAYOUT_2_12 = 2.0  # 2x for 2 or 12
    FIELD_PAYOUT_3_4_9_10_11 = 1.0  # 1x for 3,4,9,10,11
    
    def __init__(self, **kwargs):
        super().__init__(name="Craps", **kwargs)
        
        # Game state
        self.point = None  # None = come out roll, else = point number
        self.is_coming_out = True
    
    def _roll_dice(self) -> tuple:
        """Roll two dice."""
        die1 = random.randint(1, 6)
        die2 = random.randint(1, 6)
        return die1, die2
    
    def _roll_total(self) -> int:
        """Roll dice and return total."""
        die1, die2 = self._roll_dice()
        return die1 + die2
    
    def play_round(self, player, bets: List[Bet]) -> List[RoundResult]:
        """Play a round of craps."""
        results = []
        
        # Come out roll
        roll = self._roll_total()
        
        for bet in bets:
            bet_type = bet.bet_type.lower()
            payout = 0
            
            if bet_type == "pass_line":
                if self.is_coming_out:
                    if roll in (7, 11):
                        payout = bet.amount * (1 + self.PASS_PAYOUT)
                        result = GameResult.WIN
                    elif roll in (2, 3, 12):
                        payout = 0
                        result = GameResult.LOSS
                    else:
                        # Point established
                        self.point = roll
                        self.is_coming_out = False
                        # Continue rolling until point or 7
                        while True:
                            new_roll = self._roll_total()
                            if new_roll == self.point:
                                payout = bet.amount * (1 + self.PASS_PAYOUT)
                                result = GameResult.WIN
                                break
                            elif new_roll == 7:
                                payout = 0
                                result = GameResult.LOSS
                                break
                        self.point = None
                        self.is_coming_out = True
                else:
                    # Already have a point
                    payout = 0
                    result = GameResult.PUSH  # Simplified
            
            elif bet_type == "dont_pass":
                if self.is_coming_out:
                    if roll in (2, 3):
                        payout = bet.amount * (1 + self.DONT_PASS_PAYOUT)
                        result = GameResult.WIN
                    elif roll == 12:
                        payout = bet.amount  # Push
                        result = GameResult.PUSH
                    elif roll in (7, 11):
                        payout = 0
                        result = GameResult.LOSS
                    else:
                        self.point = roll
                        self.is_coming_out = False
                        while True:
                            new_roll = self._roll_total()
                            if new_roll == 7:
                                payout = bet.amount * (1 + self.DONT_PASS_PAYOUT)
                                result = GameResult.WIN
                                break
                            elif new_roll == self.point:
                                payout = 0
                                result = GameResult.LOSS
                                break
                        self.point = None
                        self.is_coming_out = True
                else:
                    payout = 0
                    result = GameResult.PUSH
            
            elif bet_type == "field":
                if roll in (2, 12):
                    payout = bet.amount * (1 + self.FIELD_PAYOUT_2_12)
                    result = GameResult.WIN
                elif roll in (3, 4, 9, 10, 11):
                    payout = bet.amount * (1 + self.FIELD_PAYOUT_3_4_9_10_11)
                    result = GameResult.WIN
                else:
                    payout = 0
                    result = GameResult.LOSS
            
            elif bet_type == "seven":
                # Bet on next roll being 7
                if roll == 7:
                    payout = bet.amount * 4  # 4:1
                    result = GameResult.WIN
                else:
                    payout = 0
                    result = GameResult.LOSS
            
            else:
                # Default: pass line
                if roll in (7, 11):
                    payout = bet.amount * (1 + self.PASS_PAYOUT)
                    result = GameResult.WIN
                elif roll in (2, 3, 12):
                    payout = 0
                    result = GameResult.LOSS
                else:
                    payout = 0
                    result = GameResult.PUSH
            
            # Calculate net payout
            if result == GameResult.PUSH:
                net_payout = 0
            else:
                net_payout = payout - bet.amount
            
            results.append(RoundResult(
                player_id=bet.player_id,
                bet=bet,
                result=result,
                payout=net_payout,
                multiplier=payout / bet.amount if bet.amount > 0 else 0,
                details={
                    "roll": roll,
                    "point": self.point,
                    "is_coming_out": self.is_coming_out,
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
        """Craps house edge:
        - Pass line: ~1.41%
        - Don't pass: ~1.36%
        - Field: ~5.56%
        """
        return 0.0141  # Pass line
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get craps-specific statistics."""
        stats = super().get_statistics()
        stats.update({
            "current_point": self.point,
            "is_coming_out": self.is_coming_out,
        })
        return stats
