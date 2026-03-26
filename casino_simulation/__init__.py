"""
Casino Discrete Event Simulation

A comprehensive casino simulation framework with multiple games,
financial tracking, and configurable parameters.
"""

__version__ = "1.0.0"
__author__ = "Casino Simulation Team"

from .simulation import CasinoSimulation
from .casino import Casino
from .games import *
from .entities import *
from .utils import *

__all__ = [
    "CasinoSimulation",
    "Casino",
    "Game",
    "Blackjack",
    "Roulette",
    "Poker",
    "Slots",
    "Baccarat",
    "Craps",
    "Player",
    "Dealer",
    "SimulationConfig",
]
