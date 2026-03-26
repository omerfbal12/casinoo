"""
Baccarat game implementation.
Classic casino baccarat with player, banker, and tie bets.
"""

from typing import List, Dict, Any
import random

from .base import Game, Bet, RoundResult, GameResult


class Baccarat(Game):
    """
    Baccarat game.
    
    Betting options:
    - Player (1:1 payout)
    - Banker (1:1 payout, 5% commission)
    - Tie (8:1 payout)
    
    Rules:
    - 8-deck shoe
    - Natural 8 or 9 wins immediately
    - Third card rules apply
    """
    
    # Payouts
    PLAYER_PAYOUT = 1.0
    BANKER_PAYOUT = 0.95  # After 5% commission
    TIE_PAYOUT = 8.0
    
    def __init__(self, **kwargs):
        super().__init__(name="Baccarat", **kwargs)
        
        # Settings
        self.num_decks = 8
        self.commission = 0.05  # 5% on banker wins
        
        # Shoe
        self.shoe: List[int] = []
        self._reshuffle()
    
    def _reshuffle(self):
        """Create and shuffle a new shoe."""
        self.shoe = []
        for _ in range(self.num_decks):
            for card in range(1, 14):
                for _ in range(4):
                    self.shoe.append(card)
        random.shuffle(self.shoe)
    
    def _deal_card(self) -> int:
        """Deal a card."""
        if len(self.shoe) < 20:
            self._reshuffle()
        return self.shoe.pop()
    
    def _card_value(self, card: int) -> int:
        """Get baccarat value (0-9)."""
        if card >= 10:
            return 0
        return card
    
    def _hand_value(self, cards: List[int]) -> int:
        """Calculate hand value (last digit)."""
        total = sum(self._card_value(c) for c in cards)
        return total % 10
    
    def _needs_third_card(self, hand: List[int], is_player: bool) -> bool:
        """Determine if third card is needed."""
        total = self._hand_value(hand)
        
        if is_player:
            return total < 6
        else:
            return total < 6
    
    def _play_hand(self) -> tuple:
        """Play a complete baccarat hand."""
        # Initial deal
        player_hand = [self._deal_card(), self._deal_card()]
        banker_hand = [self._deal_card(), self._deal_card()]
        
        player_total = self._hand_value(player_hand)
        banker_total = self._hand_value(banker_hand)
        
        # Check for natural
        if player_total >= 8 or banker_total >= 8:
            return player_hand, banker_hand
        
        # Player third card rule
        if self._needs_third_card(player_hand, True):
            player_third = self._deal_card()
            player_hand.append(player_third)
            player_total = self._hand_value(player_hand)
            
            # Banker third card rule
            if self._needs_third_card(banker_hand, False):
                banker_third = self._deal_card()
                banker_hand.append(banker_third)
        else:
            # Banker draws if 5 or less
            if banker_total <= 5:
                banker_third = self._deal_card()
                banker_hand.append(banker_third)
        
        return player_hand, banker_hand
    
    def _determine_winner(self, player_hand: List[int], banker_hand: List[int]) -> str:
        """Determine winner of the hand."""
        player_total = self._hand_value(player_hand)
        banker_total = self._hand_value(banker_hand)
        
        if player_total > banker_total:
            return "player"
        elif banker_total > player_total:
            return "banker"
        else:
            return "tie"
    
    def play_round(self, player, bets: List[Bet]) -> List[RoundResult]:
        """Play a round of baccarat."""
        results = []
        
        # Play the hand
        player_hand, banker_hand = self._play_hand()
        winner = self._determine_winner(player_hand, banker_hand)
        
        player_total = self._hand_value(player_hand)
        banker_total = self._hand_value(banker_hand)
        
        for bet in bets:
            bet_type = bet.bet_type.lower()
            payout = 0
            
            if bet_type == "player":
                if winner == "player":
                    payout = bet.amount * (1 + self.PLAYER_PAYOUT)
                elif winner == "banker":
                    payout = 0
                else:
                    payout = 0  # Tie, player bet loses
            
            elif bet_type == "banker":
                if winner == "banker":
                    payout = bet.amount * (1 + self.BANKER_PAYOUT)
                elif winner == "player":
                    payout = 0
                else:
                    payout = 0  # Tie, banker bet pushes (no commission)
            
            elif bet_type == "tie":
                if winner == "tie":
                    payout = bet.amount * (1 + self.TIE_PAYOUT)
                else:
                    payout = 0
            
            else:
                # Default to player bet
                if winner == "player":
                    payout = bet.amount * (1 + self.PLAYER_PAYOUT)
                else:
                    payout = 0
            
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
                    "winner": winner,
                    "player_hand": player_hand,
                    "banker_hand": banker_hand,
                    "player_total": player_total,
                    "banker_total": banker_total,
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
        """Baccarat house edges:
        - Banker: ~1.06%
        - Player: ~1.24%
        - Tie: ~14.36%
        """
        return 0.0106  # Banker bet (most common)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get baccarat-specific statistics."""
        stats = super().get_statistics()
        stats.update({
            "num_decks": self.num_decks,
            "commission": self.commission,
        })
        return stats
