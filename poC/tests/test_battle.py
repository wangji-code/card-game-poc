import os
import sys

# Ensure the parent package directory is on sys.path so tests can import modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from game_engine import Card, duel


def test_duel_a_wins():
    a = Card("A", 3, 5)
    b = Card("B", 2, 2)
    assert duel(a, b) == "A"


def test_duel_b_wins():
    a = Card("A", 1, 1)
    b = Card("B", 2, 3)
    assert duel(a, b) == "B"


def test_draw():
    a = Card("A", 0, 1)
    b = Card("B", 0, 1)
    assert duel(a, b) == "draw"
