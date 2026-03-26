"""
Poker game implementation.
Casino-style poker games including video poker and house-banked variants.
"""

from typing import List, Dict, Any
import random
from itertools import combinations

from .base import Game, Bet, RoundResult, GameResult


class Poker(Game):
    """
    Poker game implementation.
    
    Supports:
    - Video Poker (Jacks or Better)
    - Casino Hold'em (player vs dealer)
    - 3-Card Poker
    """
    
    # Hand rankings for video poker (Jacks or Better)
    HAND_RANKS = {
        "royal_flush": 800,
        "straight_flush": 50,
        "four_of_kind": 25,
        "full_house": 9,
        "flush": 6,
        "straight": 4,
        "three_of_kind": 3,
        "two_pair": 2,
        "jacks_or_better": 1,
    }
    
    def __init__(self, **kwargs):
        super().__init__(name="Poker", **kwargs)
        
        # Game type: "video", "holdem", "three_card"
        self.game_type = "video"
        self.deck = []
        self._create_deck()
    
    def _create_deck(self):
        """Create a standard 52-card deck."""
        suits = ["spades", "hearts", "diamonds", "clubs"]
        ranks = list(range(1, 14))  # 1=Ace, 11=J, 12=Q, 13=K
        
        self.deck = []
        for suit in suits:
            for rank in ranks:
                self.deck.append((rank, suit))
    
    def _shuffle_deck(self):
        """Shuffle the deck."""
        random.shuffle(self.deck)
    
    def _deal_cards(self, num: int) -> List[tuple]:
        """Deal cards from deck."""
        if len(self.deck) < num + 10:
            self._create_deck()
            self._shuffle_deck()
        
        dealt = self.deck[:num]
        self.deck = self.deck[num:]
        return dealt
    
    def _card_value(self, card: tuple) -> int:
        """Get card value (Ace high = 14)."""
        rank = card[0]
        return 14 if rank == 1 else rank
    
    def _evaluate_video_poker(self, hand: List[tuple]) -> tuple:
        """
        Evaluate a 5-card video poker hand.
        Returns (hand_type, payout_multiplier)
        """
        ranks = sorted([self._card_value(c) for c in hand])
        suits = [c[1] for c in hand]
        
        # Check for flush
        is_flush = len(set(suits)) == 1
        
        # Check for straight
        is_straight = False
        if ranks[4] - ranks[0] == 4 and len(set(ranks)) == 5:
            is_straight = True
        # Ace-low straight (A-2-3-4-5)
        if ranks == [2, 3, 4, 5, 14]:
            is_straight = True
        
        # Count rank frequencies
        rank_counts = {}
        for r in ranks:
            rank_counts[r] = rank_counts.get(r, 0) + 1
        counts = sorted(rank_counts.values(), reverse=True)
        
        # Determine hand type
        if is_flush and is_straight:
            if ranks[4] == 14 and ranks[0] == 10:
                return ("royal_flush", self.HAND_RANKS["royal_flush"])
            return ("straight_flush", self.HAND_RANKS["straight_flush"])
        
        if counts[0] == 4:
            return ("four_of_kind", self.HAND_RANKS["four_of_kind"])
        
        if counts[0] == 3 and counts[1] == 2:
            return ("full_house", self.HAND_RANKS["full_house"])
        
        if is_flush:
            return ("flush", self.HAND_RANKS["flush"])
        
        if is_straight:
            return ("straight", self.HAND_RANKS["straight"])
        
        if counts[0] == 3:
            return ("three_of_kind", self.HAND_RANKS["three_of_kind"])
        
        if counts[0] == 2 and counts[1] == 2:
            return ("two_pair", self.HAND_RANKS["two_pair"])
        
        # Check for Jacks or Better
        high_ranks = {11, 12, 13, 14}  # J, Q, K, A
        for rank, count in rank_counts.items():
            if count == 2 and rank in high_ranks:
                return ("jacks_or_better", self.HAND_RANKS["jacks_or_better"])
        
        return ("nothing", 0)
    
    def play_round(self, player, bets: List[Bet]) -> List[RoundResult]:
        """Play a round of poker."""
        results = []
        
        if self.game_type == "video":
            results = self._play_video_poker(bets)
        elif self.game_type == "holdem":
            results = self._play_casino_holdem(bets)
        elif self.game_type == "three_card":
            results = self._play_three_card_poker(bets)
        else:
            results = self._play_video_poker(bets)
        
        self.players_served += len(bets)
        
        return results
    
    def _play_video_poker(self, bets: List[Bet]) -> List[RoundResult]:
        """Play video poker."""
        results = []
        
        for bet in bets:
            # Deal 5 cards
            hand = self._deal_cards(5)
            
            # Evaluate hand
            hand_type, multiplier = self._evaluate_video_poker(hand)
            
            # Calculate payout
            payout = bet.amount * multiplier if multiplier > 0 else 0
            
            # Determine result
            if payout > bet.amount:
                result = GameResult.WIN
            elif payout == bet.amount:
                result = GameResult.PUSH
            else:
                result = GameResult.LOSS
            
            net_payout = payout - bet.amount
            
            results.append(RoundResult(
                player_id=bet.player_id,
                bet=bet,
                result=result,
                payout=net_payout,
                multiplier=multiplier,
                details={
                    "hand": [(r, s) for r, s in hand],
                    "hand_type": hand_type,
                }
            ))
            
            self.total_rounds += 1
        
        # Calculate revenue
        total_wagers = sum(b.amount for b in bets)
        total_payouts = sum(r.payout + r.bet.amount for r in results)
        self.calculate_revenue(total_wagers, total_payouts)
        
        return results
    
    def _play_casino_holdem(self, bets: List[Bet]) -> List[RoundResult]:
        """Play Casino Hold'em (simplified)."""
        results = []
        
        for bet in bets:
            # Deal player 2 cards, dealer 2 cards, community 5
            player_hand = self._deal_cards(2)
            dealer_hand = self._deal_cards(2)
            community = self._deal_cards(5)
            
            # Simplified: compare best 5-card hands
            # For simplicity, just check if player has a pair or better
            all_player = player_hand + community
            player_ranks = [self._card_value(c) for c in all_player]
            player_counts = {}
            for r in player_ranks:
                player_counts[r] = player_counts.get(r, 0) + 1
            
            all_dealer = dealer_hand + community
            dealer_ranks = [self._card_value(c) for c in all_dealer]
            dealer_counts = {}
            for r in dealer_ranks:
                dealer_counts[r] = dealer_counts.get(r, 0) + 1
            
            player_best = max(player_counts.values())
            dealer_best = max(dealer_counts.values())
            
            if player_best > dealer_best:
                payout = bet.amount * 2
                result = GameResult.WIN
            elif player_best < dealer_best:
                payout = 0
                result = GameResult.LOSS
            else:
                payout = bet.amount
                result = GameResult.PUSH
            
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
                }
            ))
            
            self.total_rounds += 1
        
        total_wagers = sum(b.amount for b in bets)
        total_payouts = sum(r.payout + r.bet.amount for r in results)
        self.calculate_revenue(total_wagers, total_payouts)
        
        return results
    
    def _play_three_card_poker(self, bets: List[Bet]) -> List[RoundResult]:
        """Play 3-Card Poker (simplified)."""
        results = []
        
        for bet in bets:
            # Deal player 3 cards, dealer 3 cards
            player_hand = self._deal_cards(3)
            dealer_hand = self._deal_cards(3)
            
            # Compare highest card
            player_high = max(self._card_value(c) for c in player_hand)
            dealer_high = max(self._card_value(c) for c in dealer_hand)
            
            if player_high > dealer_high:
                payout = bet.amount * 1.5
                result = GameResult.WIN
            elif player_high < dealer_high:
                payout = 0
                result = GameResult.LOSS
            else:
                payout = bet.amount
                result = GameResult.PUSH
            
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
                }
            ))
            
            self.total_rounds += 1
        
        total_wagers = sum(b.amount for b in bets)
        total_payouts = sum(r.payout + r.bet.amount for r in results)
        self.calculate_revenue(total_wagers, total_payouts)
        
        return results
    
    def get_house_edge(self) -> float:
        """Poker house edge varies by game type."""
        if self.game_type == "video":
            return 0.005  # Video poker ~0.5% with optimal play
        elif self.game_type == "holdem":
            return 0.02  # Casino Hold'em ~2%
        elif self.game_type == "three_card":
            return 0.03  # 3-Card Poker ~3%
        return 0.02
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get poker-specific statistics."""
        stats = super().get_statistics()
        stats.update({
            "game_type": self.game_type,
        })
        return stats
