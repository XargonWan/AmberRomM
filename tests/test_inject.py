"""Inject a JOYHATMOTION (D-pad DOWN) event into SDL queue while AmbeRomM runs.
Usage: python3 test_inject.py (run while AmbeRomM is running)

Note: not imported by unittest discover (requires libSDL2 at runtime)."""
import ctypes, sys
import unittest

class SkipTest(unittest.TestCase):
    def test_skip(self):
        self.skipTest("test_inject is a manual integration test")

def inject_dpad_down():
    sys.path.insert(0, "/storage/roms/ports/AmbeRomM_test")
    from core import sdl2w as pygame
    lib = ctypes.cdll.LoadLibrary("libSDL2-2.0.so.0")
    SDL_PushEvent = lib.SDL_PushEvent
    SDL_PushEvent.argtypes = [ctypes.POINTER(pygame.SDL_Event)]
    SDL_PushEvent.restype = ctypes.c_int

    ev = pygame.SDL_Event()
    ev.type = pygame.JOYHATMOTION
    ev.jhat.which = 0
    ev.jhat.hat = 0
    ev.jhat.value = 4
    ev.jhat.timestamp = 0

    print("Injecting JOYHATMOTION (value=4=DOWN)...")
    ret = SDL_PushEvent(ctypes.byref(ev))
    print(f"SDL_PushEvent returned {ret}")

if __name__ == "__main__":
    inject_dpad_down()
