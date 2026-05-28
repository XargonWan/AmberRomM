import unittest
from unittest.mock import MagicMock, patch
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


class FakeEvent:
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)


class TestController(unittest.TestCase):
    def setUp(self):
        self.fake_pygame = self._make_fake_pygame()
        self.pygame_patcher = patch.dict("sys.modules", {
            "core.sdl2w": self.fake_pygame
        })
        self.pygame_patcher.start()
        from core.controller import Controller
        self.ctrl = Controller()

    def tearDown(self):
        self.pygame_patcher.stop()

    def _make_fake_pygame(self):
        class FakeTime:
            def __init__(self):
                self._ticks = 0

            def get_ticks(self):
                return self._ticks

        class FakePygame:
            JOYHATMOTION = 0x600
            JOYAXISMOTION = 0x650
            JOYBUTTONDOWN = 0x500
            JOYBUTTONUP = 0x501
            KEYDOWN = 0x300
            KEYUP = 0x301
            K_UP = 273
            K_DOWN = 274
            K_LEFT = 276
            K_RIGHT = 275
            K_RETURN = 13
            K_SPACE = 32
            K_ESCAPE = 27
            K_BACKSPACE = 8
            K_TAB = 9
            K_r = 114
            K_a = 97
            K_s = 115
            K_PAGEUP = 280
            K_PAGEDOWN = 281
            K_x = 120
            K_d = 100
            K_q = 113
            HAT_LEFT = 0x08
            HAT_RIGHT = 0x02
            HAT_UP = 0x01
            HAT_DOWN = 0x04

            class error(Exception):
                pass

            time = FakeTime()

            class joystick:
                @staticmethod
                def get_count():
                    return 0

        return FakePygame()

    def pop_one(self):
        return self.ctrl.pop_action()

    def set_ticks(self, value):
        self.fake_pygame.time._ticks = value

    def test_hat_down_queues_down(self):
        self.ctrl._handle_hat(FakeEvent(value=4))
        self.assertEqual(self.pop_one(), "down")
        self.assertIsNone(self.pop_one())

    def test_hat_up_queues_up(self):
        self.ctrl._handle_hat(FakeEvent(value=1))
        self.assertEqual(self.pop_one(), "up")
        self.assertIsNone(self.pop_one())

    def test_hat_left_queues_left(self):
        self.ctrl._handle_hat(FakeEvent(value=8))
        self.assertEqual(self.pop_one(), "left")
        self.assertIsNone(self.pop_one())

    def test_hat_right_queues_right(self):
        self.ctrl._handle_hat(FakeEvent(value=2))
        self.assertEqual(self.pop_one(), "right")
        self.assertIsNone(self.pop_one())

    def test_hat_centered_queues_nothing(self):
        self.ctrl._handle_hat(FakeEvent(value=0))
        self.assertIsNone(self.pop_one())

    def test_axis_down_queues_down(self):
        self.ctrl._handle_axis(FakeEvent(axis=1, value=32767))
        self.assertEqual(self.pop_one(), "down")

    def test_axis_up_queues_up(self):
        self.ctrl._handle_axis(FakeEvent(axis=1, value=-32767))
        self.assertEqual(self.pop_one(), "up")

    def test_axis_right_queues_right(self):
        self.ctrl._handle_axis(FakeEvent(axis=0, value=32767))
        self.assertEqual(self.pop_one(), "right")

    def test_axis_left_queues_left(self):
        self.ctrl._handle_axis(FakeEvent(axis=0, value=-32767))
        self.assertEqual(self.pop_one(), "left")

    def test_axis_below_deadzone_queues_nothing(self):
        self.ctrl._handle_axis(FakeEvent(axis=1, value=8000))
        self.assertIsNone(self.pop_one())

    def test_start_select_queues_quit(self):
        self.ctrl._handle_joybutton(FakeEvent(button=6))
        self.assertEqual(self.pop_one(), "menu")
        self.ctrl._handle_joybutton(FakeEvent(button=7))
        self.assertEqual(self.pop_one(), "quit")

    def test_key_q_queues_quit(self):
        self.ctrl._handle_keydown(FakeEvent(key=113, repeat=0))
        self.assertEqual(self.pop_one(), "quit")

    def test_hat_repress_after_release_queues_again(self):
        self.ctrl._handle_hat(FakeEvent(value=4))
        self.assertEqual(self.pop_one(), "down")
        self.ctrl._handle_hat(FakeEvent(value=0))
        self.ctrl._handle_hat(FakeEvent(value=4))
        self.assertEqual(self.pop_one(), "down")

    def test_held_hat_repeats_and_caps_speed(self):
        self.set_ticks(0)
        self.ctrl._handle_hat(FakeEvent(value=4))
        self.assertEqual(self.pop_one(), "down")

        self.set_ticks(self.ctrl.HOLD_REPEAT_INITIAL_DELAY - 1)
        self.ctrl.update()
        self.assertIsNone(self.pop_one())

        self.set_ticks(self.ctrl.HOLD_REPEAT_INITIAL_DELAY)
        self.ctrl.update()
        self.assertEqual(self.pop_one(), "down")

        long_hold = 4000
        self.set_ticks(long_hold)
        self.ctrl.update()
        self.assertEqual(self.pop_one(), "down")

        self.set_ticks(long_hold + self.ctrl.HOLD_REPEAT_MIN_DELAY - 1)
        self.ctrl.update()
        self.assertIsNone(self.pop_one())

        self.set_ticks(long_hold + self.ctrl.HOLD_REPEAT_MIN_DELAY)
        self.ctrl.update()
        self.assertEqual(self.pop_one(), "down")

    def test_repeated_keydown_does_not_flood_held_direction(self):
        self.set_ticks(0)
        self.ctrl._handle_keydown(FakeEvent(key=274, repeat=0))
        self.assertEqual(self.pop_one(), "down")

        self.set_ticks(10)
        self.ctrl._handle_keydown(FakeEvent(key=274, repeat=1))
        self.assertIsNone(self.pop_one())

        self.set_ticks(self.ctrl.HOLD_REPEAT_INITIAL_DELAY)
        self.ctrl.update()
        self.assertEqual(self.pop_one(), "down")


if __name__ == "__main__":
    unittest.main()
