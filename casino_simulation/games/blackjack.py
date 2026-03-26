"""
Blackjack (21) game implementation.
Standard casino blackjack rules with configurable options.
"""

from typing import List, Dict, Any
import random

from .base import Game, Bet, RoundResult, GameResult


class Blackjack(Game):
    """
    Blackjack (21) game.
    
    Rules:
    - Standard 6-deck shoe
    - Dealer hits on soft 17
    - Blackjack pays 3:2
    - Double down on any two cards
    - Split pairs (up to 4 hands)
    - No surrender (configurable)
    """
    
    # Card values
    CARD_VALUES = {
        1: 11,  # Ace
        2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 7, 8: 8, 9: 9,
        10: 10, 11: 10, 12: 10, 13: 10  # 10, J, Q, K
    }
    
    def __init__(self, **kwargs):
        super().__init__(name="Blackjack", **kwargs)
        
        # Blackjack-specific settings
        self.num_decks = 6
        self.dealer_hits_soft_17 = True
        self.blackjack_payout = 1.5  # 3:2
        self.allow_double = True
        self.allow_split = True
        self.allow_surrender = False
        
        # Shoe
        self.shoe: List[int] = []
        self._reshuffle()
    
    def _reshuffle(self):
        """Create and shuffle a new shoe."""
        self.shoe = []
        for _ in range(self.num_decks):
            for card in range(1, 14):
                for _ in range(4):  # 4 suits
                    self.shoe.append(card)
        random.shuffle(self.shoe)
    
    def _deal_card(self) -> int:
        """Deal a card from the shoe."""
        if len(self.shoe) < 20:  # Reshuffle when low
            self._reshuffle()
        return self.shoe.pop()
    
    def _card_value(self, card: int) -> int:
        """Get the value of a card."""
        return self.CARD_VALUES.get(card, 10)
    
    def _hand_value(self, cards: List[int]) -> tuple:
        """
        Calculate hand value.
        Returns (total, is_soft, is_bust, is_blackjack)
        """
        total = 0
        aces = 0
        
        for card in cards:
            if card == 1:
                aces += 1
                total += 11
            else:
                total += self._card_value(card)
        
        # Adjust for aces
        while total > 21 and aces > 0:
            total -= 10
            aces -= 1
        
        is_soft = aces > 0 and total <= 21
        is_bust = total > 21
        is_blackjack = len(cards) == 2 and total == 21
        
        return total, is_soft, is_bust, is_blackjack
    
    def _dealer_play(self) -> List[int]:
        """Simulate dealer's play."""
        dealer_hand = [self._deal_card(), self._deal_card()]
        
        while True:
            total, is_soft, is_bust, _ = self._hand_value(dealer_hand)
            
            if is_bust:
                break
            
            # Dealer hits on soft 17
            if total < 17 or (total == 17 and is_soft and self.dealer_hits_soft_17):
                dealer_hand.append(self._deal_card())
            else:
                break
        
        return dealer_hand
    
    def play_round(self, player, bets: List[Bet]) -> List[RoundResult]:
        """Play a round of blackjack."""
        results = []
        
        for bet in bets:
            # Deal initial hands
            player_hand = [self._deal_card(), self._deal_card()]
            dealer_hand = [self._deal_card(), self._deal_card()]
            
            player_total, _, player_bust, player_bj = self._hand_value(player_hand)
            dealer_total, _, dealer_bust, dealer_bj = self._hand_value(dealer_hand)
            
            # Check for immediate outcomes
            if player_bj:
                if dealer_bj:
                    # Push
                    payout = bet.amount  # Return bet
                    result = GameResult.PUSH
                else:
                    # Blackjack wins
                    payout = bet.amount * (1 + self.blackjack_payout)
                    result = GameResult.BLACKJACK
            elif dealer_bj:
                # Dealer blackjack, player loses
                payout = 0
                result = GameResult.LOSS
            else:
                # Player plays
                # Simple strategy: hit until 17+
                while True:
                    total, is_soft, is_bust, _ = self._hand_value(player_hand)
                    if is_bust:
                        break
                    if total < 17:
                        player_hand.append(self._deal_card())
                    else:
                        break
                
                player_total, _, player_bust, _ = self._hand_value(player_hand)
                
                if player_bust:
                    payout = 0
                    result = GameResult.BUST
                else:
                    # Dealer plays
                    dealer_hand = self._dealer_play()
                    dealer_total, _, dealer_bust, _ = self._hand_value(dealer_hand)
                    
                    if dealer_bust:
                        payout = bet.amount * 2
                        result = GameResult.WIN
                    elif player_total > dealer_total:
                        payout = bet.amount * 2
                        result = GameResult.WIN
                    elif player_total < dealer_total:
                        payout = 0
                        result = GameResult.LOSS
                    else:
                        payout = bet.amount
                        result = GameResult.PUSH
            
            # Calculate net payout (profit)
            net_payout = payout - bet.amount
            
            results.append(RoundResult(
                player_id=bet.player_id,
                bet=bet,
                result=result,
                payout=net_payout,
                multiplier=payout / bet.amount if bet.amount > 0 else 0,
                details={
                    "player_hand": player_hand,
                    "dealer_hand": dealer_hand,
                    "player_total": player_total,
                    "dealer_total": dealer_total,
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
        """Blackjack house edge (approximately 0.5-1% with optimal play)."""
        return 0.01  # Approximately 1% with basic strategy
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get blackjack-specific statistics."""
        stats = super().get_statistics()
        stats.update({
            "num_decks": self.num_decks,
            "dealer_hits_soft_17": self.dealer_hits_soft_17,
            "blackjack_payout": self.blackjack_payout,
        })
        return stats
