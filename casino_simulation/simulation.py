"""
Main Casino Simulation Engine.
Discrete event simulation for casino operations.
Uses a simple event queue (no external dependencies).
"""

from typing import Dict, Any, List, Optional, Callable
import random
import heapq

from .casino import Casino
from .entities.player import Player, PlayerStrategy
from .utils.config import SimulationConfig
from .utils.statistics import StatisticsTracker


class Event:
    """Represents a scheduled event in the simulation."""
    def __init__(self, time: float, priority: int, callback: Callable, args: tuple = ()):
        self.time = time
        self.priority = priority
        self.callback = callback
        self.args = args
    
    def __lt__(self, other):
        if self.time == other.time:
            return self.priority < other.priority
        return self.time < other.time


class SimpleEnvironment:
    """Simple discrete event simulation environment (simpy replacement)."""
    
    def __init__(self):
        self.now = 0.0
        self._event_queue: List[Event] = []
        self._event_counter = 0
        self._running = False
    
    def timeout(self, duration: float):
        """Create a timeout that can be yielded."""
        return duration
    
    def process(self, generator):
        """Schedule a process (generator) to run."""
        self._schedule_process(generator)
    
    def _schedule_process(self, generator):
        """Schedule a generator-based process."""
        try:
            delay = next(generator)
            if delay is not None:
                self._schedule_at(self.now + delay, generator)
        except StopIteration:
            pass
    
    def _schedule_at(self, time: float, generator):
        """Schedule generator to resume at given time."""
        self._event_counter += 1
        event = Event(time, self._event_counter, self._resume_process, (generator,))
        heapq.heappush(self._event_queue, event)
    
    def _resume_process(self, generator):
        """Resume a paused generator."""
        try:
            delay = generator.send(None) if generator.gi_frame else next(generator)
            if delay is not None:
                self._schedule_at(self.now + delay, generator)
        except StopIteration:
            pass
        except TypeError:
            # Generator not started, start it
            try:
                delay = next(generator)
                if delay is not None:
                    self._schedule_at(self.now + delay, generator)
            except StopIteration:
                pass
    
    def run(self, until: float = None):
        """Run the simulation until given time."""
        self._running = True
        
        while self._event_queue and self._running:
            if until is not None and self.now >= until:
                break
            
            event = heapq.heappop(self._event_queue)
            self.now = event.time
            
            if until is not None and self.now > until:
                self.now = until
                break
            
            event.callback(*event.args)
        
        self._running = False
    
    def stop(self):
        """Stop the simulation."""
        self._running = False


class CasinoSimulation:
    """
    Main simulation class that runs the discrete event casino simulation.
    
    Features:
    - Player arrival/departure
    - Multiple concurrent games
    - Financial tracking
    - Real-time statistics
    - Configurable parameters
    """
    
    def __init__(self, config: Optional[SimulationConfig] = None):
        self.config = config or SimulationConfig.default()
        
        # Initialize simulation environment
        self.env = SimpleEnvironment()
        
        # Initialize casino
        self.casino = Casino(self.config, self.env)
        
        # Statistics tracker
        self.stats = StatisticsTracker()
        
        # Simulation state
        self.players: Dict[int, Player] = {}
        self.player_count = 0
        self.is_running = False
    
    def _schedule_arrival(self):
        """Schedule the next player arrival."""
        delay = random.expovariate(self.config.player_config.arrival_rate)
        if self.env.now + delay < self.config.simulation_duration:
            self.env._schedule_at(self.env.now + delay, self._player_arrival_generator())
    
    def _player_arrival_generator(self):
        """Generator for player arrivals."""
        while self.env.now < self.config.simulation_duration:
            # Create new player
            player_config = self.config.player_config
            
            # Random budget
            budget = random.uniform(*player_config.initial_budget_range)
            
            # Random strategy based on distribution
            strategy_weights = player_config.strategy_distribution
            strategies = list(strategy_weights.keys())
            weights = list(strategy_weights.values())
            strategy_name = random.choices(strategies, weights=weights)[0]
            strategy = PlayerStrategy(strategy_name)
            
            # Random session duration
            session_duration = random.randint(20, player_config.max_session_duration)
            
            # Create player
            player = Player(
                env=self.env,
                initial_budget=budget,
                strategy=strategy,
                preferred_games=["blackjack", "roulette", "slots", "poker", "baccarat", "craps"],
                session_duration=session_duration
            )
            
            self.players[player.id] = player
            self.casino.player_entered()
            self.player_count += 1
            
            # Start player gameplay
            self._start_player_gameplay(player)
            
            if self.config.detailed_logging:
                print(f"[{self.env.now:.1f}] Player {player.id} arrived (budget: ${budget:.2f}, strategy: {strategy_name})")
            
            # Schedule next arrival
            yield random.expovariate(self.config.player_config.arrival_rate)
            if self.env.now >= self.config.simulation_duration:
                break
    
    def _start_player_gameplay(self, player: Player):
        """Start gameplay process for a player."""
        self.env._schedule_at(self.env.now, self._player_gameplay_generator(player))
    
    def _player_gameplay_generator(self, player: Player):
        """Generator for player gameplay."""
        while player.should_continue() and self.env.now < self.config.simulation_duration:
            # Choose a game
            available = self.casino.get_available_games()
            available_names = [g.name.lower() for g in available]
            
            if not available_names:
                yield random.uniform(1, 5)
                continue
            
            game_name = player.choose_game(available_names)
            if not game_name:
                break
            
            game = self.casino.get_game(game_name)
            if not game:
                continue
            
            # Try to seat player
            seat = game.seat_player(player.id)
            if seat is None:
                yield random.uniform(0.5, 2)
                continue
            
            player.current_game = game_name
            player.seated_at = (game_name, seat[0], seat[1])
            
            # Play a round
            try:
                # Place bet
                bet = player.place_bet(
                    game_name,
                    game.get_min_bet(),
                    game.get_max_bet()
                )
                
                if bet is None:
                    game.unseat_player(player.id)
                    player.seated_at = None
                    yield random.uniform(1, 3)
                    continue
                
                # Play the round
                round_results = game.play_round(player, [bet])
                
                if round_results:
                    result = round_results[0]
                    player.receive_payout(result.payout + bet.amount, result.result, game_name)
                    
                    # Record financials
                    self.casino.record_game_round(game_name, bet.amount, result.payout)
                    
                    if self.config.detailed_logging:
                        print(f"[{self.env.now:.1f}] Player {player.id} played {game_name}: "
                              f"bet ${bet.amount:.2f}, result={result.result.value}, "
                              f"payout=${result.payout:.2f}, budget=${player.budget:.2f}")
                
                # Update statistics
                self.stats.record_round(game_name, bet.amount, result.payout if round_results else 0)
                
            except Exception as e:
                if self.config.detailed_logging:
                    print(f"Error in gameplay: {e}")
            
            # Small delay between rounds
            yield random.uniform(0.5, 3)
            
            # Chance to switch games or leave
            if random.random() < 0.1:
                game.unseat_player(player.id)
                player.seated_at = None
                player.current_game = None
        
        # Player leaving
        game_name = player.current_game
        if game_name:
            game = self.casino.get_game(game_name)
            if game:
                game.unseat_player(player.id)
        
        self.casino.player_left()
        player.is_active = False
        
        if self.config.detailed_logging:
            print(f"[{self.env.now:.1f}] Player {player.id} left (final budget: ${player.budget:.2f}, "
                  f"profit: ${player.net_profit:.2f})")
    
    def _schedule_reporting(self):
        """Schedule periodic reporting."""
        self.env._schedule_at(self.config.report_interval, self._reporting_generator())
    
    def _reporting_generator(self):
        """Generator for periodic reports."""
        while self.env.now < self.config.simulation_duration:
            yield self.config.report_interval
            
            if self.env.now >= self.config.simulation_duration:
                break
            
            # Take financial snapshot
            self.casino.take_financial_snapshot()
            
            # Print report
            self._print_interim_report()
    
    def _print_interim_report(self):
        """Print interim simulation report."""
        report = self.casino.get_financial_report()
        
        print(f"\n{'='*60}")
        print(f"INTERIM REPORT - Time: {self.env.now:.1f}")
        print(f"{'='*60}")
        print(f"Casino Bankroll: ${report['financials']['current_bankroll']:.2f}")
        print(f"Total Revenue: ${report['financials']['total_revenue']:.2f}")
        print(f"Profit/Loss: ${report['financials']['profit_loss']:.2f}")
        print(f"Players Inside: {report['player_stats']['currently_inside']}")
        print(f"Total Rounds: {report['total_rounds']}")
        print("\nGame Revenue:")
        for game, data in report['financials']['game_breakdown'].items():
            print(f"  {game}: ${data['revenue']:.2f} ({data['rounds']} rounds)")
        print(f"{'='*60}\n")
    
    def run(self):
        """Run the complete simulation."""
        print(f"Starting {self.casino.name} Simulation")
        print(f"Duration: {self.config.simulation_duration} {self.config.time_unit}")
        print(f"Initial Bankroll: ${self.config.initial_casino_bankroll:,.2f}")
        print(f"Games: {', '.join(self.casino.games.keys())}")
        print("="*60)
        
        self.is_running = True
        
        # Schedule initial events
        self.env._schedule_at(0, self._player_arrival_generator())
        self.env._schedule_at(self.config.report_interval, self._reporting_generator())
        
        # Run simulation
        self.env.run(until=self.config.simulation_duration)
        
        self.is_running = False
        
        # Final report
        print("\n" + "="*60)
        print("SIMULATION COMPLETE")
        print("="*60)
        
        return self.get_final_report()
    
    def get_final_report(self) -> Dict[str, Any]:
        """Get comprehensive final report."""
        report = self.casino.get_financial_report()
        
        # Add player statistics
        active_players = sum(1 for p in self.players.values() if p.is_active)
        total_player_profit = sum(p.net_profit for p in self.players.values())
        
        report["player_summary"] = {
            "total_created": len(self.players),
            "active": active_players,
            "total_player_profit": total_player_profit,
        }
        
        # Add game details
        report["game_details"] = {
            name: game.get_statistics()
            for name, game in self.casino.games.items()
        }
        
        return report
    
    def update_config(self, **kwargs):
        """Update simulation configuration at runtime."""
        self.config.update(**kwargs)
        
        # Apply to casino
        if "games" in kwargs or any(k in kwargs for k in self.config.games.keys()):
            self.casino.update_config(**kwargs)
    
    def reset(self):
        """Reset simulation for a new run."""
        self.env = SimpleEnvironment()
        self.casino = Casino(self.config, self.env)
        self.stats = StatisticsTracker()
        self.players = {}
        self.player_count = 0
        self.is_running = False
    
    def __repr__(self):
        return f"CasinoSimulation(duration={self.config.simulation_duration}, games={len(self.casino.games)})"
