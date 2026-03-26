#!/usr/bin/env python3
"""
Casino Simulation Runner

Main entry point for running the casino discrete event simulation.
Can be configured via command line arguments or JSON config files.
"""

import argparse
import json
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from casino_simulation import CasinoSimulation, SimulationConfig


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Run a casino discrete event simulation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_simulation.py                          # Run with defaults
  python run_simulation.py --duration 500           # Run for 500 time units
  python run_simulation.py --config my_config.json  # Use JSON config
  python run_simulation.py --seed 42 --verbose      # Reproducible, detailed output
  python run_simulation.py --update blackjack.min_bet=10  # Update config
        """
    )
    
    parser.add_argument(
        "--duration", "-d",
        type=float,
        default=1000.0,
        help="Simulation duration (default: 1000)"
    )
    
    parser.add_argument(
        "--seed", "-s",
        type=int,
        default=None,
        help="Random seed for reproducibility"
    )
    
    parser.add_argument(
        "--config", "-c",
        type=str,
        default=None,
        help="Path to JSON configuration file"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable detailed logging"
    )
    
    parser.add_argument(
        "--report-interval", "-r",
        type=float,
        default=100.0,
        help="Interval between interim reports (default: 100)"
    )
    
    parser.add_argument(
        "--bankroll", "-b",
        type=float,
        default=1000000.0,
        help="Initial casino bankroll (default: 1000000)"
    )
    
    parser.add_argument(
        "--update", "-u",
        action="append",
        default=[],
        help="Update config: key=value (e.g., blackjack.min_bet=10)"
    )
    
    parser.add_argument(
        "--output", "-o",
        type=str,
        default=None,
        help="Save final report to JSON file"
    )
    
    parser.add_argument(
        "--quick",
        action="store_true",
        help="Run quick test simulation (short duration)"
    )
    
    return parser.parse_args()


def load_config(args) -> SimulationConfig:
    """Load configuration from args and/or file."""
    if args.config:
        config = SimulationConfig.from_json(args.config)
    elif args.quick:
        config = SimulationConfig.quick_test()
    else:
        config = SimulationConfig.default()
    
    # Apply command line overrides
    config.simulation_duration = args.duration
    config.report_interval = args.report_interval
    config.detailed_logging = args.verbose
    
    if args.seed is not None:
        config.random_seed = args.seed
    
    if args.bankroll:
        config.initial_casino_bankroll = args.bankroll
    
    # Apply key=value updates
    for update in args.update:
        if "=" in update:
            key, value = update.split("=", 1)
            # Try to parse value
            try:
                if "." in value:
                    value = float(value)
                else:
                    value = int(value)
            except ValueError:
                pass  # Keep as string
            
            # Handle nested keys (e.g., blackjack.min_bet)
            if "." in key:
                parts = key.split(".")
                if len(parts) == 2 and parts[0] in config.games:
                    setattr(config.games[parts[0]], parts[1], value)
            else:
                config.update(**{key: value})
    
    return config


def print_summary(report: dict):
    """Print a formatted summary of the simulation results."""
    print("\n" + "=" * 70)
    print("CASINO SIMULATION - FINAL REPORT")
    print("=" * 70)
    
    # Casino info
    print(f"\n📊 CASINO: {report.get('casino_name', 'Grand Casino')}")
    print(f"   Timestamp: {report.get('timestamp', 'N/A')}")
    
    # Financials
    financials = report.get('financials', {})
    print(f"\n💰 FINANCIAL SUMMARY")
    print(f"   Initial Bankroll:  ${financials.get('initial_bankroll', 0):,.2f}")
    print(f"   Current Bankroll:  ${financials.get('current_bankroll', 0):,.2f}")
    print(f"   Total Revenue:     ${financials.get('total_revenue', 0):,.2f}")
    print(f"   Total Wagers:      ${financials.get('total_wagers', 0):,.2f}")
    print(f"   Total Payouts:     ${financials.get('total_payouts', 0):,.2f}")
    print(f"   Profit/Loss:       ${financials.get('profit_loss', 0):,.2f}")
    print(f"   ROI:               {financials.get('roi_percent', 0):.2f}%")
    
    # Game breakdown
    print(f"\n🎰 GAME REVENUE")
    game_breakdown = financials.get('game_breakdown', {})
    for game, data in game_breakdown.items():
        print(f"   {game.capitalize():12s}: ${data.get('revenue', 0):>12,.2f} "
              f"({data.get('rounds', 0)} rounds)")
    
    # Player stats
    player_stats = report.get('player_stats', {})
    print(f"\n👥 PLAYER STATISTICS")
    print(f"   Entered Casino:    {player_stats.get('entered', 0)}")
    print(f"   Left Casino:       {player_stats.get('left', 0)}")
    print(f"   Currently Inside:  {player_stats.get('currently_inside', 0)}")
    
    # Rounds
    print(f"\n🎲 TOTAL ROUNDS PLAYED: {report.get('total_rounds', 0)}")
    
    # House edge summary
    print(f"\n📈 THEORETICAL HOUSE EDGES")
    games = report.get('game_details', {})
    for name, stats in games.items():
        edge = stats.get('theoretical_edge', 0) * 100
        actual = stats.get('actual_edge', 0) * 100
        print(f"   {name.capitalize():12s}: {edge:.2f}% theoretical, {actual:.2f}% actual")
    
    print("\n" + "=" * 70)


def main():
    """Main entry point."""
    args = parse_args()
    
    # Load configuration
    config = load_config(args)
    
    print(f"\n{'='*60}")
    print("CASINO DISCRETE EVENT SIMULATION")
    print(f"{'='*60}")
    
    # Create and run simulation
    simulation = CasinoSimulation(config)
    
    try:
        report = simulation.run()
        
        # Print summary
        print_summary(report)
        
        # Save output if requested
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            print(f"\nReport saved to: {args.output}")
        
        return 0
    
    except KeyboardInterrupt:
        print("\n\nSimulation interrupted by user.")
        return 1
    except Exception as e:
        print(f"\nError during simulation: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
