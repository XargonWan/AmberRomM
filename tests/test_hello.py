"""Minimal smoke test: can import core modules."""
import sys
sys.path.insert(0, __file__)


def test_imports():
    from core import sdl2w as _
    from core.controller import Controller
    _ = Controller
    print("imports OK")
