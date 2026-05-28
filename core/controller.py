from core import sdl2w as pygame


ACTIONS = {
    "UP": "up",
    "DOWN": "down",
    "LEFT": "left",
    "RIGHT": "right",
    "CONFIRM": "confirm",
    "BACK": "back",
    "MENU": "menu",
    "EXTRA": "extra",
    "ALT": "alt",
    "REFRESH": "refresh",
    "PAGEUP": "pageup",
    "PAGEDOWN": "pagedown",
    "PREV_TAB": "prev_tab",
    "NEXT_TAB": "next_tab",
    "QUIT": "quit",
}

_KEYBOARD_MAP = {
    pygame.K_UP: "up",
    pygame.K_DOWN: "down",
    pygame.K_LEFT: "left",
    pygame.K_RIGHT: "right",
    pygame.K_RETURN: "confirm",
    pygame.K_SPACE: "confirm",
    pygame.K_ESCAPE: "back",
    pygame.K_BACKSPACE: "back",
    pygame.K_TAB: "menu",
    pygame.K_r: "refresh",
    pygame.K_a: "prev_tab",
    pygame.K_s: "next_tab",
    pygame.K_PAGEUP: "pageup",
    pygame.K_PAGEDOWN: "pagedown",
    pygame.K_x: "alt",
    pygame.K_d: "extra",
    pygame.K_q: "quit",
}

_DIR_KEYS = {"up", "down", "left", "right"}


class Controller:
    AXIS_DEADZONE = 16384
    HOLD_REPEAT_INITIAL_DELAY = 320
    HOLD_REPEAT_MIN_DELAY = 90
    HOLD_REPEAT_ACCEL_STEP = 35
    HOLD_REPEAT_ACCEL_INTERVAL = 180

    def __init__(self):
        self._action_queue = []
        self._joystick = None
        self._held_directions = {}
        self._direction_sources = {}
        self._held_buttons = set()
        self._init_joystick()

    def _init_joystick(self):
        try:
            if pygame.joystick.get_count() > 0:
                self._joystick = pygame.joystick.Joystick(0)
                self._joystick.init()
        except pygame.error:
            self._joystick = None

    def has_joystick(self):
        return self._joystick is not None

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            self._handle_keydown(event)
        elif event.type == pygame.KEYUP:
            self._handle_keyup(event)
        elif event.type == pygame.JOYBUTTONDOWN:
            self._handle_joybutton(event)
        elif event.type == pygame.JOYBUTTONUP:
            self._handle_joybutton_up(event)
        elif event.type == pygame.JOYHATMOTION:
            self._handle_hat(event)
        elif event.type == pygame.JOYAXISMOTION:
            self._handle_axis(event)

    def _handle_keydown(self, event):
        action = _KEYBOARD_MAP.get(event.key)
        if not action:
            return
        if action in _DIR_KEYS:
            self._press_direction(action, f"key:{event.key}")
            return
        self._action_queue.append(action)

    def _handle_keyup(self, event):
        action = _KEYBOARD_MAP.get(event.key)
        if action in _DIR_KEYS:
            self._release_direction(action, f"key:{event.key}")

    def _handle_joybutton(self, event):
        btn = event.button
        self._held_buttons.add(btn)
        btn_map = {
            0: "confirm",    # A on RG351V
            1: "back",       # B
            2: "alt",        # X
            3: "extra",      # Y
            6: "menu",       # Select
            7: "start",      # Start
            4: "prev_tab",   # L1 → prev platform
            5: "next_tab",   # R1 → next platform
        }
        if 6 in self._held_buttons and 7 in self._held_buttons:
            self._action_queue.append("quit")
            return
        action = btn_map.get(btn)
        if action:
            self._action_queue.append(action)

    def _handle_joybutton_up(self, event):
        self._held_buttons.discard(event.button)

    def _handle_hat(self, event):
        hat_value = event.value
        # Decode hat value (bitmask) to x, y coordinates
        # HAT_LEFT = 0x08, HAT_RIGHT = 0x02, HAT_UP = 0x01, HAT_DOWN = 0x04
        x_action = None
        y_action = None
        if hat_value & pygame.HAT_LEFT:
            x_action = "left"
        elif hat_value & pygame.HAT_RIGHT:
            x_action = "right"
        if hat_value & pygame.HAT_UP:
            y_action = "up"
        elif hat_value & pygame.HAT_DOWN:
            y_action = "down"

        self._set_direction_source("hat:x", x_action)
        self._set_direction_source("hat:y", y_action)

    def _handle_axis(self, event):
        axis = event.axis
        val = event.value
        if axis == 0:
            if abs(val) < self.AXIS_DEADZONE:
                self._set_direction_source("axis:x", None)
                return
            self._set_direction_source("axis:x", "left" if val < 0 else "right")
        elif axis == 1:
            if abs(val) < self.AXIS_DEADZONE:
                self._set_direction_source("axis:y", None)
                return
            self._set_direction_source("axis:y", "up" if val < 0 else "down")

    def _press_direction(self, action, source):
        now = pygame.time.get_ticks()
        state = self._held_directions.get(action)
        if state:
            state["sources"].add(source)
            return
        self._held_directions[action] = {
            "sources": {source},
            "held_since": now,
            "next_repeat": now + self.HOLD_REPEAT_INITIAL_DELAY,
        }
        self._action_queue.append(action)

    def _release_direction(self, action, source):
        state = self._held_directions.get(action)
        if not state:
            return
        state["sources"].discard(source)
        if not state["sources"]:
            self._held_directions.pop(action, None)

    def _set_direction_source(self, source, action):
        current = self._direction_sources.get(source)
        if current == action:
            return
        if current in _DIR_KEYS:
            self._release_direction(current, source)
        if action in _DIR_KEYS:
            self._press_direction(action, source)
            self._direction_sources[source] = action
        else:
            self._direction_sources.pop(source, None)

    def _repeat_delay(self, held_for):
        steps = max(0, held_for // self.HOLD_REPEAT_ACCEL_INTERVAL)
        delay = self.HOLD_REPEAT_INITIAL_DELAY - (steps * self.HOLD_REPEAT_ACCEL_STEP)
        return max(self.HOLD_REPEAT_MIN_DELAY, delay)

    def update(self):
        if not self._held_directions:
            return
        now = pygame.time.get_ticks()
        for action, state in list(self._held_directions.items()):
            if not state["sources"]:
                self._held_directions.pop(action, None)
                continue
            if now < state["next_repeat"]:
                continue
            self._action_queue.append(action)
            held_for = now - state["held_since"]
            state["next_repeat"] = now + self._repeat_delay(held_for)

    def pop_action(self):
        if self._action_queue:
            return self._action_queue.pop(0)
        return None

    def clear(self):
        self._action_queue.clear()
