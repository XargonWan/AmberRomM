import ctypes
import ctypes.util
import os
import sys

# ---- Load SDL2 libraries ----

def _load_lib(names, fallbacks=()):
    for n in names:
        try:
            path = ctypes.util.find_library(n)
            if path:
                return ctypes.cdll.LoadLibrary(path)
        except OSError:
            pass
    for fb in fallbacks:
        if os.path.exists(fb):
            try:
                return ctypes.cdll.LoadLibrary(fb)
            except OSError:
                pass
    return None

_lib = _load_lib(["SDL2", "SDL2-2.0", "libSDL2-2.0.so.0"],
    fallbacks=["/usr/lib/libSDL2-2.0.so.0"])
_lib_ttf = _load_lib(["SDL2_ttf", "SDL2_ttf-2.0", "libSDL2_ttf-2.0.so.0"],
    fallbacks=["/usr/lib/libSDL2_ttf-2.0.so.0"])
_lib_img = _load_lib(["SDL2_image", "SDL2_image-2.0", "libSDL2_image-2.0.so.0"],
    fallbacks=["/usr/lib/libSDL2_image-2.0.so.0"])

if not _lib:
    raise ImportError("SDL2 library not found")

# ---- Constants ----

INIT_TIMER = 0x00000001
INIT_AUDIO = 0x00000010
INIT_VIDEO = 0x00000020
INIT_JOYSTICK = 0x00000200
INIT_GAMECONTROLLER = 0x00002000
INIT_EVENTS = 0x00004000

WINDOW_SHOWN = 0x00000004
WINDOW_FULLSCREEN = 0x00000001
WINDOW_FULLSCREEN_DESKTOP = 0x00001001

TEXTUREACCESS_STATIC = 0
TEXTUREACCESS_STREAMING = 1

BLENDMODE_BLEND = 1
BLENDMODE_ADD = 2
BLENDMODE_MOD = 4

FLIP_NONE = 0x00000000
FLIP_HORIZONTAL = 0x00000001
FLIP_VERTICAL = 0x00000002

QUIT = 0x100
KEYDOWN = 0x300
KEYUP = 0x301
MOUSEBUTTONDOWN = 0x401
JOYAXISMOTION = 0x600
JOYBALLMOTION = 0x601
JOYHATMOTION = 0x602
JOYBUTTONDOWN = 0x603
JOYBUTTONUP = 0x604
JOYDEVICEADDED = 0x605
JOYDEVICEREMOVED = 0x606
FINGERDOWN = 0x700
FINGERUP = 0x701
FINGERMOTION = 0x702

K_UNKNOWN = 0
K_BACKSPACE = 8
K_TAB = 9
K_RETURN = 13
K_ESCAPE = 27
K_SPACE = 32
K_EXCLAIM = 33
K_QUOTEDBL = 34
K_HASH = 35
K_DOLLAR = 36
K_PERCENT = 37
K_AMPERSAND = 38
K_QUOTE = 39
K_LEFTPAREN = 40
K_RIGHTPAREN = 41
K_ASTERISK = 42
K_PLUS = 43
K_COMMA = 44
K_MINUS = 45
K_PERIOD = 46
K_SLASH = 47
K_0 = 48
K_1 = 49
K_2 = 50
K_3 = 51
K_4 = 52
K_5 = 53
K_6 = 54
K_7 = 55
K_8 = 56
K_9 = 57
K_COLON = 58
K_SEMICOLON = 59
K_LESS = 60
K_EQUALS = 61
K_GREATER = 62
K_QUESTION = 63
K_AT = 64
K_LEFTBRACKET = 91
K_BACKSLASH = 92
K_RIGHTBRACKET = 93
K_CARET = 94
K_UNDERSCORE = 95
K_BACKQUOTE = 96
K_a = 97
K_b = 98
K_c = 99
K_d = 100
K_e = 101
K_f = 102
K_g = 103
K_h = 104
K_i = 105
K_j = 106
K_k = 107
K_l = 108
K_m = 109
K_n = 110
K_o = 111
K_p = 112
K_q = 113
K_r = 114
K_s = 115
K_t = 116
K_u = 117
K_v = 118
K_w = 119
K_x = 120
K_y = 121
K_z = 122
K_DELETE = 127
K_CAPSLOCK = 1073741881
K_F1 = 1073741882
K_F2 = 1073741883
K_F3 = 1073741884
K_F4 = 1073741885
K_F5 = 1073741886
K_F6 = 1073741887
K_F7 = 1073741888
K_F8 = 1073741889
K_F9 = 1073741890
K_F10 = 1073741891
K_F11 = 1073741892
K_F12 = 1073741893
K_PRINTSCREEN = 1073741894
K_SCROLLLOCK = 1073741895
K_PAUSE = 1073741896
K_INSERT = 1073741897
K_HOME = 1073741898
K_PAGEUP = 1073741899
K_END = 1073741900
K_PAGEDOWN = 1073741901
K_RIGHT = 1073741903
K_LEFT = 1073741904
K_DOWN = 1073741905
K_UP = 1073741906
K_NUMLOCKCLEAR = 1073741907
K_KP_DIVIDE = 1073741908
K_KP_MULTIPLY = 1073741909
K_KP_MINUS = 1073741910
K_KP_PLUS = 1073741911
K_KP_ENTER = 1073741912
K_KP_1 = 1073741913
K_KP_2 = 1073741914
K_KP_3 = 1073741915
K_KP_4 = 1073741916
K_KP_5 = 1073741917
K_KP_6 = 1073741918
K_KP_7 = 1073741919
K_KP_8 = 1073741920
K_KP_9 = 1073741921
K_KP_0 = 1073741922
K_KP_PERIOD = 1073741923
K_LCTRL = 1073742048
K_LSHIFT = 1073742049
K_LALT = 1073742050
K_LGUI = 1073742051
K_RCTRL = 1073742052
K_RSHIFT = 1073742053
K_RALT = 1073742054
K_RGUI = 1073742055
K_MODE = 1073742056

HAT_CENTERED = 0x00
HAT_UP = 0x01
HAT_RIGHT = 0x02
HAT_DOWN = 0x04
HAT_LEFT = 0x08

# ---- ctypes Structures ----

class SDL_Rect(ctypes.Structure):
    _fields_ = [("x", ctypes.c_int), ("y", ctypes.c_int), ("w", ctypes.c_int), ("h", ctypes.c_int)]

class SDL_Color(ctypes.Structure):
    _fields_ = [("r", ctypes.c_uint8), ("g", ctypes.c_uint8), ("b", ctypes.c_uint8), ("a", ctypes.c_uint8)]

class SDL_Point(ctypes.Structure):
    _fields_ = [("x", ctypes.c_int), ("y", ctypes.c_int)]

class SDL_keysym(ctypes.Structure):
    _fields_ = [("scancode", ctypes.c_int), ("sym", ctypes.c_int),
                ("mod", ctypes.c_uint16), ("unused", ctypes.c_uint32)]

class SDL_CommonEvent(ctypes.Structure):
    _fields_ = [("type", ctypes.c_uint32), ("timestamp", ctypes.c_uint32)]

class SDL_KeyboardEvent(ctypes.Structure):
    _fields_ = [("type", ctypes.c_uint32), ("timestamp", ctypes.c_uint32),
                ("windowID", ctypes.c_uint32), ("state", ctypes.c_uint8),
                ("repeat", ctypes.c_uint8), ("padding2", ctypes.c_uint8),
                ("padding3", ctypes.c_uint8), ("keysym", SDL_keysym)]

class SDL_MouseButtonEvent(ctypes.Structure):
    _fields_ = [("type", ctypes.c_uint32), ("timestamp", ctypes.c_uint32),
                ("windowID", ctypes.c_uint32), ("which", ctypes.c_uint32),
                ("button", ctypes.c_uint8), ("state", ctypes.c_uint8),
                ("clicks", ctypes.c_uint8), ("padding1", ctypes.c_uint8),
                ("x", ctypes.c_int), ("y", ctypes.c_int)]

class SDL_JoyAxisEvent(ctypes.Structure):
    _fields_ = [("type", ctypes.c_uint32), ("timestamp", ctypes.c_uint32),
                ("which", ctypes.c_uint32), ("axis", ctypes.c_uint8),
                ("padding1", ctypes.c_uint8), ("padding2", ctypes.c_uint8),
                ("padding3", ctypes.c_uint8), ("value", ctypes.c_int16),
                ("padding4", ctypes.c_uint16)]

class SDL_JoyBallEvent(ctypes.Structure):
    _fields_ = [("type", ctypes.c_uint32), ("timestamp", ctypes.c_uint32),
                ("which", ctypes.c_uint32), ("ball", ctypes.c_uint8),
                ("padding1", ctypes.c_uint8), ("padding2", ctypes.c_uint8),
                ("padding3", ctypes.c_uint8), ("dx", ctypes.c_int16),
                ("dy", ctypes.c_int16)]

class SDL_JoyHatEvent(ctypes.Structure):
    _fields_ = [("type", ctypes.c_uint32), ("timestamp", ctypes.c_uint32),
                ("which", ctypes.c_uint32), ("hat", ctypes.c_uint8),
                ("value", ctypes.c_uint8), ("padding1", ctypes.c_uint8)]

class SDL_JoyButtonEvent(ctypes.Structure):
    _fields_ = [("type", ctypes.c_uint32), ("timestamp", ctypes.c_uint32),
                ("which", ctypes.c_uint32), ("button", ctypes.c_uint8),
                ("state", ctypes.c_uint8), ("padding1", ctypes.c_uint8),
                ("padding2", ctypes.c_uint8)]

class SDL_TouchFingerEvent(ctypes.Structure):
    _fields_ = [("type", ctypes.c_uint32), ("timestamp", ctypes.c_uint32),
                ("touchId", ctypes.c_uint64), ("fingerId", ctypes.c_uint64),
                ("x", ctypes.c_float), ("y", ctypes.c_float),
                ("dx", ctypes.c_float), ("dy", ctypes.c_float),
                ("pressure", ctypes.c_float)]

class SDL_WindowEvent(ctypes.Structure):
    _fields_ = [("type", ctypes.c_uint32), ("timestamp", ctypes.c_uint32),
                ("windowID", ctypes.c_uint32), ("event", ctypes.c_uint8),
                ("padding1", ctypes.c_uint8), ("padding2", ctypes.c_uint8),
                ("padding3", ctypes.c_uint8), ("data1", ctypes.c_int),
                ("data2", ctypes.c_int)]

class SDL_QuitEvent(ctypes.Structure):
    _fields_ = [("type", ctypes.c_uint32), ("timestamp", ctypes.c_uint32)]

class SDL_Event(ctypes.Union):
    _fields_ = [
        ("type", ctypes.c_uint32),
        ("common", SDL_CommonEvent),
        ("key", SDL_KeyboardEvent),
        ("button", SDL_MouseButtonEvent),
        ("jaxis", SDL_JoyAxisEvent),
        ("jball", SDL_JoyBallEvent),
        ("jhat", SDL_JoyHatEvent),
        ("jbutton", SDL_JoyButtonEvent),
        ("quit", SDL_QuitEvent),
        ("tfinger", SDL_TouchFingerEvent),
        ("window", SDL_WindowEvent),
        ("padding", ctypes.c_uint8 * 56),
    ]

# ---- SDL2 function prototypes ----

_lib.SDL_Init.argtypes = [ctypes.c_uint32]
_lib.SDL_Init.restype = ctypes.c_int
_lib.SDL_Quit.argtypes = []
_lib.SDL_Quit.restype = None
_lib.SDL_CreateWindow.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint32]
_lib.SDL_CreateWindow.restype = ctypes.c_void_p
_lib.SDL_DestroyWindow.argtypes = [ctypes.c_void_p]
_lib.SDL_DestroyWindow.restype = None
_lib.SDL_GetWindowSurface.argtypes = [ctypes.c_void_p]
_lib.SDL_GetWindowSurface.restype = ctypes.c_void_p
_lib.SDL_UpdateWindowSurface.argtypes = [ctypes.c_void_p]
_lib.SDL_UpdateWindowSurface.restype = ctypes.c_int
_lib.SDL_FillRect.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint32]
_lib.SDL_FillRect.restype = ctypes.c_int
_lib.SDL_UpperBlit.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
_lib.SDL_UpperBlit.restype = ctypes.c_int
_lib.SDL_UpperBlitScaled.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
_lib.SDL_UpperBlitScaled.restype = ctypes.c_int
_lib.SDL_PollEvent.argtypes = [ctypes.POINTER(SDL_Event)]
_lib.SDL_PollEvent.restype = ctypes.c_int
_lib.SDL_GetTicks.argtypes = []
_lib.SDL_GetTicks.restype = ctypes.c_uint32
_lib.SDL_Delay.argtypes = [ctypes.c_uint32]
_lib.SDL_Delay.restype = None
_lib.SDL_MapRGB.argtypes = [ctypes.c_void_p, ctypes.c_uint8, ctypes.c_uint8, ctypes.c_uint8]
_lib.SDL_MapRGB.restype = ctypes.c_uint32
_lib.SDL_NumJoysticks.argtypes = []
_lib.SDL_NumJoysticks.restype = ctypes.c_int
_lib.SDL_JoystickOpen.argtypes = [ctypes.c_int]
_lib.SDL_JoystickOpen.restype = ctypes.c_void_p
_lib.SDL_JoystickClose.argtypes = [ctypes.c_void_p]
_lib.SDL_JoystickClose.restype = None
_lib.SDL_JoystickGetButton.argtypes = [ctypes.c_void_p, ctypes.c_int]
_lib.SDL_JoystickGetButton.restype = ctypes.c_uint8
_lib.SDL_JoystickGetHat.argtypes = [ctypes.c_void_p, ctypes.c_int]
_lib.SDL_JoystickGetHat.restype = ctypes.c_uint8
_lib.SDL_JoystickInstanceID.argtypes = [ctypes.c_void_p]
_lib.SDL_JoystickInstanceID.restype = ctypes.c_int
_lib.SDL_CreateRGBSurfaceFrom.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32]
_lib.SDL_CreateRGBSurfaceFrom.restype = ctypes.c_void_p
_lib.SDL_LockSurface.argtypes = [ctypes.c_void_p]
_lib.SDL_LockSurface.restype = ctypes.c_int
_lib.SDL_UnlockSurface.argtypes = [ctypes.c_void_p]
_lib.SDL_UnlockSurface.restype = None
_lib.SDL_SetWindowTitle.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
_lib.SDL_SetWindowTitle.restype = None
_lib.SDL_GetError.argtypes = []
_lib.SDL_GetError.restype = ctypes.c_char_p
_lib.SDL_ShowCursor.argtypes = [ctypes.c_int]
_lib.SDL_ShowCursor.restype = ctypes.c_int
_lib.SDL_GetWindowFlags.argtypes = [ctypes.c_void_p]
_lib.SDL_GetWindowFlags.restype = ctypes.c_uint32
_lib.SDL_RaiseWindow.argtypes = [ctypes.c_void_p]
_lib.SDL_RaiseWindow.restype = None
if hasattr(_lib, 'SDL_StartTextInput'):
    _lib.SDL_StartTextInput.argtypes = []
    _lib.SDL_StartTextInput.restype = None
if hasattr(_lib, 'SDL_SetHint'):
    _lib.SDL_SetHint.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
    _lib.SDL_SetHint.restype = ctypes.c_int
_lib.SDL_CreateRGBSurface.argtypes = [ctypes.c_uint32, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32]
_lib.SDL_CreateRGBSurface.restype = ctypes.c_void_p

# SDL2_ttf
if _lib_ttf:
    _lib_ttf.TTF_Init.argtypes = []
    _lib_ttf.TTF_Init.restype = ctypes.c_int
    _lib_ttf.TTF_Quit.argtypes = []
    _lib_ttf.TTF_Quit.restype = None
    _lib_ttf.TTF_OpenFont.argtypes = [ctypes.c_char_p, ctypes.c_int]
    _lib_ttf.TTF_OpenFont.restype = ctypes.c_void_p
    _lib_ttf.TTF_CloseFont.argtypes = [ctypes.c_void_p]
    _lib_ttf.TTF_CloseFont.restype = None
    _lib_ttf.TTF_RenderText_Blended.argtypes = [ctypes.c_void_p, ctypes.c_char_p, SDL_Color]
    _lib_ttf.TTF_RenderText_Blended.restype = ctypes.c_void_p
    _lib_ttf.TTF_SizeText.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int)]
    _lib_ttf.TTF_SizeText.restype = ctypes.c_int

# SDL2_image
if _lib_img:
    _lib_img.IMG_Init.argtypes = [ctypes.c_int]
    _lib_img.IMG_Init.restype = ctypes.c_int
    _lib_img.IMG_Quit.argtypes = []
    _lib_img.IMG_Quit.restype = None
    _lib_img.IMG_Load.argtypes = [ctypes.c_char_p]
    _lib_img.IMG_Load.restype = ctypes.c_void_p
    _lib_img.IMG_Load_RW.argtypes = [ctypes.c_void_p, ctypes.c_int]
    _lib_img.IMG_Load_RW.restype = ctypes.c_void_p

# ---- Surface helpers from SDL ----

SDL_GetSurface = _lib.SDL_GetWindowSurface
SDL_FreeSurface = _lib.SDL_FreeSurface if hasattr(_lib, 'SDL_FreeSurface') else None

# Not all SDL2 builds expose SDL_FreeSurface directly via dynamic lib;
# try to get it
try:
    _SDL_FreeSurface = _lib.SDL_FreeSurface
    _SDL_FreeSurface.argtypes = [ctypes.c_void_p]
    _SDL_FreeSurface.restype = None
except AttributeError:
    _SDL_FreeSurface = None

# ---- Display Surface pixel format access ----

_SDL_GetWindowPixelFormat = _lib.SDL_GetWindowPixelFormat if hasattr(_lib, 'SDL_GetWindowPixelFormat') else None
if _SDL_GetWindowPixelFormat:
    _SDL_GetWindowPixelFormat.argtypes = [ctypes.c_void_p]
    _SDL_GetWindowPixelFormat.restype = ctypes.c_uint32

class _SDL_PixelFormat(ctypes.Structure):
    _fields_ = [
        ("format", ctypes.c_uint32),
        ("palette", ctypes.c_void_p),
        ("BitsPerPixel", ctypes.c_uint8),
        ("BytesPerPixel", ctypes.c_uint8),
        ("padding", ctypes.c_uint8 * 2),
        ("Rmask", ctypes.c_uint32),
        ("Gmask", ctypes.c_uint32),
        ("Bmask", ctypes.c_uint32),
        ("Amask", ctypes.c_uint32),
        ("Rloss", ctypes.c_uint8),
        ("Gloss", ctypes.c_uint8),
        ("Bloss", ctypes.c_uint8),
        ("Aloss", ctypes.c_uint8),
        ("Rshift", ctypes.c_uint8),
        ("Gshift", ctypes.c_uint8),
        ("Bshift", ctypes.c_uint8),
        ("Ashift", ctypes.c_uint8),
        ("refcount", ctypes.c_int),
        ("next", ctypes.c_void_p),
    ]

class _SDL_Surface(ctypes.Structure):
    _fields_ = [
        ("flags", ctypes.c_uint32),
        ("format", ctypes.POINTER(_SDL_PixelFormat)),
        ("w", ctypes.c_int),
        ("h", ctypes.c_int),
        ("pitch", ctypes.c_int),
        ("pixels", ctypes.c_void_p),
        ("userdata", ctypes.c_void_p),
        ("locked", ctypes.c_int),
        ("lock_data", ctypes.c_void_p),
        ("clip_rect", SDL_Rect),
        ("map", ctypes.c_void_p),
        ("refcount", ctypes.c_int),
    ]

# ---- Global state ----

_window = None
_window_surface = None
_should_quit = False
_display_size = (640, 480)
_fullscreen = False
_joysticks = []
_joystick_instances = {}
_fonts = {}
_default_font_size = 18
_event_queue = []

class Rect:
    __slots__ = ('_x', '_y', '_w', '_h')
    def __init__(self, *args):
        if len(args) == 1 and isinstance(args[0], (list, tuple)):
            args = tuple(args[0])
        if len(args) == 4:
            self._x, self._y, self._w, self._h = map(int, args)
        elif len(args) == 2:
            self._x, self._y = 0, 0
            self._w, self._h = int(args[0]), int(args[1])
        else:
            self._x = self._y = self._w = self._h = 0

    @property
    def x(self): return self._x
    @x.setter
    def x(self, v): self._x = int(v)
    @property
    def y(self): return self._y
    @y.setter
    def y(self, v): self._y = int(v)
    @property
    def w(self): return self._w
    @w.setter
    def w(self, v): self._w = int(v)
    @property
    def h(self): return self._h
    @h.setter
    def h(self, v): self._h = int(v)
    @property
    def left(self): return self._x
    @property
    def right(self): return self._x + self._w
    @property
    def top(self): return self._y
    @property
    def bottom(self): return self._y + self._h
    @property
    def centerx(self): return self._x + self._w // 2
    @centerx.setter
    def centerx(self, val): self._x = val - self._w // 2
    @property
    def centery(self): return self._y + self._h // 2
    @centery.setter
    def centery(self, val): self._y = val - self._h // 2

    @property
    def center(self): return (self.centerx, self.centery)
    @center.setter
    def center(self, val): self.centerx, self.centery = val[0], val[1]
    @property
    def size(self): return (self._w, self._h)
    @property
    def topleft(self): return (self._x, self._y)

    def __repr__(self):
        return f"Rect({self._x}, {self._y}, {self._w}, {self._h})"

    def collidepoint(self, x, y):
        return self._x <= x <= self._x + self._w and self._y <= y <= self._y + self._h

    def move(self, dx, dy):
        return Rect(self._x + dx, self._y + dy, self._w, self._h)

    def inflate(self, dx, dy):
        return Rect(self._x - dx // 2, self._y - dy // 2, self._w + dx, self._h + dy)

class Event:
    def __init__(self, type, **kwargs):
        self.type = type
        for k, v in kwargs.items():
            setattr(self, k, v)
    def __repr__(self):
        attrs = {k: v for k, v in self.__dict__.items() if k != 'type'}
        return f"Event(type={self.type}, {attrs})"

class Clock:
    def __init__(self):
        self._last_tick = 0
    def tick(self, fps=60):
        now = _lib.SDL_GetTicks()
        if self._last_tick == 0:
            self._last_tick = now
            return 0
        elapsed = now - self._last_tick
        target = 1000 // fps
        if elapsed < target:
            _lib.SDL_Delay(target - elapsed)
            now = _lib.SDL_GetTicks()
            elapsed = now - self._last_tick
        self._last_tick = now
        return elapsed

def get_ticks():
    return _lib.SDL_GetTicks()

# ---- Bitmap Font (fallback when SDL2_ttf unavailable) ----

_VGA8x16 = bytes([
    0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x18,0x18,0x18,0x18,0x18,0x18,0x18,0x18,0x00,0x18,0x18,0x00,0x00,0x00,
    0x00,0x66,0x66,0x66,0x66,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x24,0x24,0x24,0x7E,0x24,0x24,0x7E,0x24,0x24,0x24,0x00,0x00,0x00,0x00,
    0x00,0x08,0x1E,0x28,0x48,0x28,0x1C,0x0A,0x09,0x0A,0x3C,0x08,0x00,0x00,0x00,0x00,
    0x00,0x61,0x92,0x94,0x68,0x00,0x06,0x09,0x09,0x06,0x00,0x00,0x00,0x00,0x00,0x00,
    0x00,0x1C,0x22,0x22,0x1C,0x38,0x24,0x22,0x21,0x22,0x3C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x18,0x18,0x18,0x10,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
    0x00,0x04,0x08,0x10,0x10,0x20,0x20,0x20,0x20,0x20,0x10,0x10,0x08,0x04,0x00,0x00,
    0x00,0x20,0x10,0x08,0x08,0x04,0x04,0x04,0x04,0x04,0x08,0x08,0x10,0x20,0x00,0x00,
    0x00,0x00,0x00,0x08,0x49,0x2A,0x1C,0x2A,0x49,0x08,0x00,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x08,0x08,0x08,0x7F,0x08,0x08,0x08,0x00,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x18,0x18,0x18,0x10,0x00,0x00,
    0x00,0x00,0x00,0x00,0x00,0x00,0x3C,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x18,0x18,0x00,0x00,0x00,0x00,
    0x00,0x02,0x04,0x04,0x08,0x08,0x10,0x10,0x20,0x20,0x40,0x40,0x80,0x80,0x00,0x00,
    0x00,0x1C,0x22,0x22,0x22,0x22,0x22,0x22,0x22,0x22,0x1C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x08,0x38,0x08,0x08,0x08,0x08,0x08,0x08,0x08,0x3E,0x00,0x00,0x00,0x00,0x00,
    0x00,0x1C,0x22,0x02,0x04,0x08,0x10,0x20,0x20,0x22,0x3E,0x00,0x00,0x00,0x00,0x00,
    0x00,0x1C,0x22,0x02,0x02,0x0C,0x02,0x02,0x02,0x22,0x1C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x04,0x0C,0x14,0x24,0x44,0x24,0x7E,0x04,0x04,0x04,0x00,0x00,0x00,0x00,0x00,
    0x00,0x3E,0x20,0x20,0x3C,0x02,0x02,0x02,0x02,0x22,0x1C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x1C,0x22,0x20,0x3C,0x22,0x22,0x22,0x22,0x22,0x1C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x3E,0x22,0x04,0x04,0x08,0x08,0x08,0x08,0x08,0x08,0x00,0x00,0x00,0x00,0x00,
    0x00,0x1C,0x22,0x22,0x1C,0x22,0x22,0x22,0x22,0x22,0x1C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x1C,0x22,0x22,0x22,0x22,0x1E,0x02,0x02,0x22,0x1C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x18,0x18,0x00,0x00,0x00,0x00,0x18,0x18,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x18,0x18,0x00,0x00,0x00,0x00,0x18,0x18,0x08,0x00,0x00,0x00,0x00,
    0x00,0x04,0x08,0x10,0x20,0x40,0x20,0x10,0x08,0x04,0x00,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x3C,0x00,0x00,0x00,0x3C,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
    0x00,0x20,0x10,0x08,0x04,0x02,0x04,0x08,0x10,0x20,0x00,0x00,0x00,0x00,0x00,0x00,
    0x00,0x1C,0x22,0x22,0x02,0x04,0x08,0x08,0x08,0x00,0x08,0x08,0x00,0x00,0x00,0x00,
    0x00,0x1C,0x22,0x22,0x22,0x3E,0x22,0x22,0x22,0x22,0x1C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x1C,0x22,0x22,0x22,0x22,0x3E,0x22,0x22,0x22,0x22,0x00,0x00,0x00,0x00,0x00,
    0x00,0x3C,0x22,0x22,0x22,0x3C,0x22,0x22,0x22,0x22,0x3C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x1C,0x22,0x22,0x20,0x20,0x20,0x20,0x22,0x22,0x1C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x3C,0x22,0x22,0x22,0x22,0x22,0x22,0x22,0x22,0x3C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x3E,0x20,0x20,0x20,0x3C,0x20,0x20,0x20,0x20,0x3E,0x00,0x00,0x00,0x00,0x00,
    0x00,0x3E,0x20,0x20,0x20,0x3C,0x20,0x20,0x20,0x20,0x20,0x00,0x00,0x00,0x00,0x00,
    0x00,0x1C,0x22,0x22,0x20,0x20,0x2E,0x22,0x22,0x22,0x1E,0x00,0x00,0x00,0x00,0x00,
    0x00,0x22,0x22,0x22,0x22,0x3E,0x22,0x22,0x22,0x22,0x22,0x00,0x00,0x00,0x00,0x00,
    0x00,0x1C,0x08,0x08,0x08,0x08,0x08,0x08,0x08,0x08,0x1C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x02,0x02,0x02,0x02,0x02,0x02,0x02,0x02,0x22,0x1C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x22,0x22,0x24,0x28,0x30,0x28,0x24,0x22,0x22,0x22,0x00,0x00,0x00,0x00,0x00,
    0x00,0x20,0x20,0x20,0x20,0x20,0x20,0x20,0x20,0x20,0x3E,0x00,0x00,0x00,0x00,0x00,
    0x00,0x63,0x63,0x55,0x55,0x49,0x49,0x41,0x41,0x41,0x41,0x00,0x00,0x00,0x00,0x00,
    0x00,0x22,0x22,0x32,0x2A,0x26,0x22,0x22,0x22,0x22,0x22,0x00,0x00,0x00,0x00,0x00,
    0x00,0x1C,0x22,0x22,0x22,0x22,0x22,0x22,0x22,0x22,0x1C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x3C,0x22,0x22,0x22,0x3C,0x20,0x20,0x20,0x20,0x20,0x00,0x00,0x00,0x00,0x00,
    0x00,0x1C,0x22,0x22,0x22,0x22,0x22,0x22,0x22,0x26,0x1A,0x02,0x00,0x00,0x00,0x00,
    0x00,0x3C,0x22,0x22,0x22,0x3C,0x24,0x22,0x22,0x22,0x21,0x00,0x00,0x00,0x00,0x00,
    0x00,0x1C,0x22,0x22,0x20,0x1C,0x02,0x02,0x22,0x22,0x1C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x7F,0x08,0x08,0x08,0x08,0x08,0x08,0x08,0x08,0x08,0x00,0x00,0x00,0x00,0x00,
    0x00,0x22,0x22,0x22,0x22,0x22,0x22,0x22,0x22,0x22,0x1C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x22,0x22,0x22,0x22,0x22,0x22,0x22,0x14,0x14,0x08,0x00,0x00,0x00,0x00,0x00,
    0x00,0x41,0x41,0x41,0x41,0x49,0x49,0x55,0x55,0x63,0x22,0x00,0x00,0x00,0x00,0x00,
    0x00,0x42,0x42,0x24,0x18,0x18,0x18,0x24,0x42,0x42,0x42,0x00,0x00,0x00,0x00,0x00,
    0x00,0x22,0x22,0x22,0x14,0x14,0x08,0x08,0x08,0x08,0x08,0x00,0x00,0x00,0x00,0x00,
    0x00,0x3E,0x02,0x04,0x04,0x08,0x10,0x20,0x20,0x22,0x3E,0x00,0x00,0x00,0x00,0x00,
    0x00,0x1E,0x10,0x10,0x10,0x10,0x10,0x10,0x10,0x10,0x10,0x10,0x1E,0x00,0x00,0x00,
    0x00,0x40,0x20,0x20,0x10,0x10,0x08,0x08,0x04,0x04,0x02,0x02,0x01,0x01,0x00,0x00,
    0x00,0x3C,0x04,0x04,0x04,0x04,0x04,0x04,0x04,0x04,0x04,0x04,0x3C,0x00,0x00,0x00,
    0x00,0x08,0x14,0x22,0x41,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x7E,0x00,0x00,0x00,
    0x00,0x30,0x18,0x0C,0x04,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x1C,0x22,0x02,0x1E,0x22,0x22,0x1E,0x00,0x00,0x00,0x00,0x00,
    0x00,0x20,0x20,0x20,0x3C,0x22,0x22,0x22,0x22,0x22,0x3C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x1C,0x22,0x20,0x20,0x20,0x22,0x1C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x02,0x02,0x02,0x1E,0x22,0x22,0x22,0x22,0x22,0x1E,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x1C,0x22,0x3E,0x20,0x20,0x22,0x1C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x0C,0x12,0x10,0x3C,0x10,0x10,0x10,0x10,0x10,0x10,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x1E,0x22,0x22,0x22,0x22,0x1E,0x02,0x22,0x1C,0x00,0x00,0x00,
    0x00,0x20,0x20,0x20,0x3C,0x22,0x22,0x22,0x22,0x22,0x22,0x00,0x00,0x00,0x00,0x00,
    0x00,0x08,0x08,0x00,0x38,0x08,0x08,0x08,0x08,0x08,0x3E,0x00,0x00,0x00,0x00,0x00,
    0x00,0x04,0x04,0x00,0x04,0x04,0x04,0x04,0x04,0x04,0x04,0x04,0x24,0x18,0x00,0x00,
    0x00,0x20,0x20,0x20,0x22,0x24,0x28,0x30,0x28,0x24,0x22,0x00,0x00,0x00,0x00,0x00,
    0x00,0x38,0x08,0x08,0x08,0x08,0x08,0x08,0x08,0x08,0x3E,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x76,0x49,0x49,0x49,0x49,0x49,0x49,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x3C,0x22,0x22,0x22,0x22,0x22,0x22,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x1C,0x22,0x22,0x22,0x22,0x22,0x1C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x3C,0x22,0x22,0x22,0x22,0x22,0x3C,0x20,0x20,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x1E,0x22,0x22,0x22,0x22,0x22,0x1E,0x02,0x02,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x3C,0x22,0x20,0x20,0x20,0x20,0x20,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x1E,0x20,0x20,0x1C,0x02,0x02,0x3C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x10,0x10,0x10,0x3C,0x10,0x10,0x10,0x10,0x10,0x0C,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x22,0x22,0x22,0x22,0x22,0x22,0x1E,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x22,0x22,0x22,0x22,0x14,0x14,0x08,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x41,0x41,0x41,0x49,0x49,0x55,0x22,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x22,0x22,0x14,0x08,0x14,0x22,0x22,0x00,0x00,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x22,0x22,0x22,0x22,0x22,0x1E,0x02,0x22,0x1C,0x00,0x00,0x00,
    0x00,0x00,0x00,0x00,0x3E,0x02,0x04,0x08,0x10,0x20,0x3E,0x00,0x00,0x00,0x00,0x00,
    0x00,0x06,0x08,0x08,0x08,0x08,0x30,0x08,0x08,0x08,0x08,0x08,0x06,0x00,0x00,0x00,
    0x00,0x08,0x08,0x08,0x08,0x08,0x08,0x08,0x08,0x08,0x08,0x08,0x08,0x00,0x00,0x00,
    0x00,0x30,0x08,0x08,0x08,0x08,0x06,0x08,0x08,0x08,0x08,0x08,0x30,0x00,0x00,0x00,
    0x00,0x31,0x49,0x46,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
])

class _BitmapFont:
    GLYPH_W = 8
    GLYPH_H = 16
    FIRST_CHAR = 0x20
    LAST_CHAR = 0x7E

    @staticmethod
    def render(text, size, color, bg=None):
        scale = max(1, size // 16)
        gw = _BitmapFont.GLYPH_W * scale
        gh = max(size, _BitmapFont.GLYPH_H * scale)
        lines = text.split('\n')
        max_w = max(len(l) for l in lines) if lines else 0
        total_w = max_w * gw
        total_h = len(lines) * gh

        surf = Surface(None, (0, 0))
        surf._surf = _lib.SDL_CreateRGBSurface(0, total_w, total_h, 32, 0, 0, 0, 0)
        surf._w, surf._h = total_w, total_h
        surf._owns = True
        if not surf._surf:
            return Surface(None, (0, 0))

        if bg:
            c = SDL_Color(bg[0], bg[1], bg[2], 255)
            bg_pixel = _lib.SDL_MapRGB(_SDL_Surface.from_address(surf._surf).format, bg[0], bg[1], bg[2])
            _lib.SDL_FillRect(surf._surf, ctypes.byref(SDL_Rect(0, 0, total_w, total_h)), bg_pixel)

        fmt = _SDL_Surface.from_address(surf._surf).format
        fg_pixel = _lib.SDL_MapRGB(fmt, color[0], color[1], color[2])

        for li, line in enumerate(lines):
            for ci, ch in enumerate(line):
                code = ord(ch)
                if code < _BitmapFont.FIRST_CHAR or code > _BitmapFont.LAST_CHAR:
                    continue
                glyph_idx = (code - _BitmapFont.FIRST_CHAR) * _BitmapFont.GLYPH_H
                base_x = ci * gw
                base_y = li * gh
                for row in range(_BitmapFont.GLYPH_H):
                    byte_val = _VGA8x16[glyph_idx + row]
                    for col in range(_BitmapFont.GLYPH_W):
                        if byte_val & (0x80 >> col):
                            x = base_x + col * scale
                            y = base_y + row * scale
                            _lib.SDL_FillRect(surf._surf,
                                ctypes.byref(SDL_Rect(x, y, scale, scale)), fg_pixel)
        return surf

    @staticmethod
    def text_size(text, size):
        scale = max(1, size // 16)
        gw = _BitmapFont.GLYPH_W * scale
        gh = max(size, _BitmapFont.GLYPH_H * scale)
        lines = text.split('\n')
        max_w = max(len(l) for l in lines) if lines else 0
        return (max_w * gw, len(lines) * gh)

# ---- Font Management ----

class Font:
    def __init__(self, path, size):
        self._path = path
        self._size = size
        self._font = None
        if _lib_ttf and path and os.path.exists(path):
            self._font = _lib_ttf.TTF_OpenFont(path.encode(), size)
        elif _lib_ttf:
            self._font = self._find_font(size)

    def __del__(self):
        if self._font is not None and _lib_ttf:
            _lib_ttf.TTF_CloseFont(self._font)
            self._font = None

    @staticmethod
    def _find_font(size):
        paths = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/TTF/DejaVuSans.ttf",
            "/usr/share/fonts/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf",
            "/usr/share/fonts/gnu-free/FreeSans.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/liberation-sans/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            "/usr/share/fonts/noto/NotoSans-Regular.ttf",
        ]
        for p in paths:
            if os.path.exists(p):
                font = _lib_ttf.TTF_OpenFont(p.encode(), size)
                if font:
                    return font
        for d in ["/usr/share/fonts"]:
            try:
                for root, dirs, files in os.walk(d):
                    for f in files:
                        if f.endswith(".ttf"):
                            fp = os.path.join(root, f)
                            font = _lib_ttf.TTF_OpenFont(fp.encode(), size)
                            if font:
                                return font
            except Exception:
                pass
        return None

    def render(self, text, antialias=True, color=(255, 255, 255), bg=None):
        if self._font and _lib_ttf:
            c = SDL_Color(color[0], color[1], color[2], 255)
            surf_ptr = _lib_ttf.TTF_RenderText_Blended(self._font, text.encode(), c)
            if surf_ptr:
                s = _SDL_Surface.from_address(surf_ptr)
                return Surface(surf_ptr, (s.w, s.h), owns=True)
        return _BitmapFont.render(text, self._size, color, bg)

    def size(self, text):
        if self._font and _lib_ttf:
            w, h = ctypes.c_int(), ctypes.c_int()
            _lib_ttf.TTF_SizeText(self._font, text.encode(), ctypes.byref(w), ctypes.byref(h))
            return (w.value, h.value)
        return _BitmapFont.text_size(text, self._size)

    def close(self):
        if self._font and _lib_ttf:
            _lib_ttf.TTF_CloseFont(self._font)
            self._font = None

# ---- Image / Surface ----

class Surface:
    def __init__(self, surf_ptr, size=None, owns=False):
        if size is None and isinstance(surf_ptr, (tuple, list)):
            size = surf_ptr
            surf_ptr = self._create_rgb_surface(*size)
            owns = True
        self._surf = surf_ptr
        self._owns = owns
        if size:
            self._w, self._h = size
        elif surf_ptr:
            s = _SDL_Surface.from_address(surf_ptr)
            self._w, self._h = s.w, s.h
        else:
            self._w = self._h = 0

    @staticmethod
    def _create_rgb_surface(w, h):
        return _lib.SDL_CreateRGBSurface(0, w, h, 32, 0, 0, 0, 0)

    def get_width(self): return self._w
    def get_height(self): return self._h

    def get_rect(self, **kwargs):
        r = Rect(0, 0, self._w, self._h)
        center = kwargs.pop('center', None)
        for k, v in kwargs.items():
            setattr(r, k, v)
        if center:
            r.centerx = center[0]
            r.centery = center[1]
        return r

    def blit(self, source, dest, area=None):
        if not self._surf or not source._surf:
            return
        src_rect_ptr = None
        if isinstance(dest, Rect):
            dst_rect = SDL_Rect(dest.x, dest.y, dest.w, dest.h)
            dst_rect_ptr = ctypes.byref(dst_rect)
        elif isinstance(dest, (tuple, list)):
            dst_rect = SDL_Rect(int(dest[0]), int(dest[1]), source._w, source._h)
            dst_rect_ptr = ctypes.byref(dst_rect)
        else:
            dst_rect_ptr = None
        if area:
            src_rect = SDL_Rect(area[0], area[1], area[2], area[3])
            src_rect_ptr = ctypes.byref(src_rect)
        _lib.SDL_UpperBlit(source._surf, src_rect_ptr, self._surf, dst_rect_ptr)

    def fill(self, color, rect=None):
        if not self._surf:
            return
        fmt = _SDL_Surface.from_address(self._surf).format
        pixel = _lib.SDL_MapRGB(fmt, color[0], color[1], color[2])
        if rect:
            r = SDL_Rect(int(rect.x), int(rect.y), int(rect.w), int(rect.h))
        else:
            r = SDL_Rect(0, 0, self._w, self._h)
        _lib.SDL_FillRect(self._surf, ctypes.byref(r), pixel)

    def convert_alpha(self):
        return self

    def convert(self):
        return self

    def __del__(self):
        if self._owns and self._surf and _SDL_FreeSurface:
            _SDL_FreeSurface(self._surf)

def _load_png_fallback(path):
    """Minimal PNG decoder using built-in zlib + struct. Supports RGB/RGBA 8-bit."""
    import struct, zlib

    with open(path, "rb") as f:
        sig = f.read(8)
        if sig != b'\x89PNG\r\n\x1a\n':
            raise error("Not a PNG file")
        idat_data = []
        while True:
            hdr = f.read(8)
            if not hdr or len(hdr) < 8:
                break
            length, chunk_type = struct.unpack(">I4s", hdr)
            chunk_data = f.read(length) if length > 0 else b""
            f.read(4)
            if chunk_type == b'IHDR':
                w, h, bit_depth, color_type = struct.unpack(">IIBB", chunk_data[:10])
            elif chunk_type == b'IDAT':
                idat_data.append(chunk_data)
            elif chunk_type == b'IEND':
                break
    raw = zlib.decompress(b"".join(idat_data))
    if color_type not in (2, 6) or bit_depth != 8:
        raise error(f"Unsupported PNG: color_type={color_type} bit_depth={bit_depth}")
    has_alpha = color_type == 6
    bpp = 4 if has_alpha else 3
    row_len = w * bpp
    # Decode PNG rows applying filters, directly into BGRA buffer
    bgra = bytearray(w * h * 4)
    prev = bytearray(row_len)
    dp = 0  # position in raw (decompressed data)
    def _paeth(a, b, c):
        p = a + b - c
        pa = abs(p - a)
        pb = abs(p - b)
        pc = abs(p - c)
        if pa <= pb and pa <= pc:
            return a
        if pb <= pc:
            return b
        return c
    for y in range(h):
        filt = raw[dp]
        dp += 1
        cur = bytearray(raw[dp:dp + row_len])
        dp += row_len
        for i in range(row_len):
            a_val = cur[i - bpp] if i >= bpp else 0
            b_val = prev[i]
            c_val = prev[i - bpp] if i >= bpp else 0
            if filt == 1:
                cur[i] = (cur[i] + a_val) & 0xFF
            elif filt == 2:
                cur[i] = (cur[i] + b_val) & 0xFF
            elif filt == 3:
                cur[i] = (cur[i] + (a_val + b_val) // 2) & 0xFF
            elif filt == 4:
                cur[i] = (cur[i] + _paeth(a_val, b_val, c_val)) & 0xFF
        # Write row into BGRA buffer
        src = 0
        out_idx = y * w * 4
        for x in range(w):
            r, g, b = cur[src], cur[src + 1], cur[src + 2]
            a = cur[src + 3] if has_alpha else 255
            bgra[out_idx] = b
            bgra[out_idx + 1] = g
            bgra[out_idx + 2] = r
            bgra[out_idx + 3] = a
            out_idx += 4
            src += bpp
        prev = cur
    # Create SDL surface from BGRA data — keep pixel buffer alive on Surface
    px_arr = (ctypes.c_uint8 * len(bgra)).from_buffer(bgra)
    rmask = 0x00FF0000
    gmask = 0x0000FF00
    bmask = 0x000000FF
    amask = 0xFF000000
    surf_ptr = _lib.SDL_CreateRGBSurfaceFrom(px_arr, w, h, 32, w * 4, rmask, gmask, bmask, amask)
    if not surf_ptr:
        raise error("SDL_CreateRGBSurfaceFrom failed")
    s = Surface(surf_ptr, (w, h), owns=True)
    s._pixels = px_arr  # keep alive to avoid use-after-free
    return s

def image_load(path):
    if not os.path.exists(path):
        raise error(f"Image not found: {path}")
    if _lib_img:
        surf_ptr = _lib_img.IMG_Load(path.encode())
        if surf_ptr:
            s = _SDL_Surface.from_address(surf_ptr)
            return Surface(surf_ptr, (s.w, s.h), owns=True)
    if path.lower().endswith(".png"):
        return _load_png_fallback(path)
    raise error(f"Cannot load image: {path}")

class _Draw:
    @staticmethod
    def rect(surface, color, rect, width=0, border_radius=0):
        if not surface._surf:
            return
        if isinstance(rect, tuple):
            rect = Rect(*rect)
        r = SDL_Rect(int(rect.x), int(rect.y), int(rect.w), int(rect.h))
        fmt = _SDL_Surface.from_address(surface._surf).format
        pixel = _lib.SDL_MapRGB(fmt, color[0], color[1], color[2])
        if width == 0:
            _lib.SDL_FillRect(surface._surf, ctypes.byref(r), pixel)
        else:
            _lib.SDL_FillRect(surface._surf, ctypes.byref(SDL_Rect(r.x, r.y, r.w, width)), pixel)
            _lib.SDL_FillRect(surface._surf, ctypes.byref(SDL_Rect(r.x, r.y + r.h - width, r.w, width)), pixel)
            _lib.SDL_FillRect(surface._surf, ctypes.byref(SDL_Rect(r.x, r.y, width, r.h)), pixel)
            _lib.SDL_FillRect(surface._surf, ctypes.byref(SDL_Rect(r.x + r.w - width, r.y, width, r.h)), pixel)

    @staticmethod
    def line(surface, color, start, end, width=1):
        if not surface._surf:
            return
        fmt = _SDL_Surface.from_address(surface._surf).format
        pixel = _lib.SDL_MapRGB(fmt, color[0], color[1], color[2])
        sx, sy = int(start[0]), int(start[1])
        ex, ey = int(end[0]), int(end[1])
        dx, dy = abs(ex - sx), abs(ey - sy)
        steps = max(dx, dy)
        if steps == 0:
            return
        for i in range(steps + 1):
            t = i / steps
            x = int(sx + (ex - sx) * t)
            y = int(sy + (ey - sy) * t)
            _lib.SDL_FillRect(surface._surf, ctypes.byref(SDL_Rect(x, y, width, width)), pixel)

draw = _Draw()

class _Transform:
    @staticmethod
    def smoothscale(surface, size):
        if not surface._surf:
            return Surface(None, (0, 0))
        new_w, new_h = int(size[0]), int(size[1])
        fmt = _SDL_Surface.from_address(surface._surf).format
        new_surf = _lib.SDL_CreateRGBSurface(0, new_w, new_h, 32, fmt.contents.Rmask, fmt.contents.Gmask, fmt.contents.Bmask, fmt.contents.Amask)
        if new_surf:
            dst_rect = SDL_Rect(0, 0, new_w, new_h)
            _lib.SDL_UpperBlitScaled(surface._surf, None, new_surf, ctypes.byref(dst_rect))
            return Surface(new_surf, (new_w, new_h), owns=True)
        return Surface(None, (0, 0))

transform = _Transform()

# ---- Display ----

class _Display:
    def set_mode(self, size, flags=0):
        global _window, _window_surface, _display_size, _fullscreen
        _display_size = size
        w_flags = WINDOW_SHOWN
        if flags & 0x80000000:
            w_flags |= WINDOW_FULLSCREEN_DESKTOP
            _fullscreen = True
        _window = _lib.SDL_CreateWindow(b"AmbeRomM", 0x2FFF0000, 0x2FFF0000, size[0], size[1], w_flags)
        if not _window:
            raise error(f"SDL_CreateWindow failed: {_lib.SDL_GetError().decode()}")
        _lib.SDL_RaiseWindow(_window)
        if hasattr(_lib, 'SDL_StartTextInput'):
            _lib.SDL_StartTextInput()
        _window_surface = _lib.SDL_GetWindowSurface(_window)
        return Surface(_window_surface, size)

    def set_caption(self, title):
        if _window:
            _lib.SDL_SetWindowTitle(_window, title.encode())

    def flip(self):
        if _window:
            _lib.SDL_UpdateWindowSurface(_window)

display = _Display()

class _EventModule:
    def get(self):
        return event_get()
    def poll(self):
        return poll_event()

event = _EventModule()

# ---- Time module ----

class _TimeModule:
    def Clock(self):
        return Clock()
    def get_ticks(self):
        return get_ticks()
    def delay(self, ms):
        _lib.SDL_Delay(ms)

time = _TimeModule()

# ---- Event handling ----

def poll_event():
    ev = SDL_Event()
    r = _lib.SDL_PollEvent(ctypes.byref(ev))
    if r:
        return _translate_event(ev)
    return None

def _translate_event(ev):
    t = ev.type
    if t == QUIT:
        return Event(QUIT)
    elif t == KEYDOWN or t == KEYUP:
        return Event(t, key=ev.key.keysym.sym, unicode=chr(ev.key.keysym.sym) if 32 <= ev.key.keysym.sym < 127 else "", mod=ev.key.keysym.mod, scancode=ev.key.keysym.scancode, repeat=ev.key.repeat)
    elif t == MOUSEBUTTONDOWN:
        return Event(t, button=ev.button.button, pos=(ev.button.x, ev.button.y))
    elif t == JOYBUTTONDOWN:
        return Event(t, button=ev.jbutton.button, instance_id=ev.jbutton.which)
    elif t == JOYBUTTONUP:
        return Event(t, button=ev.jbutton.button, instance_id=ev.jbutton.which)
    elif t == JOYHATMOTION:
        return Event(t, value=ev.jhat.value, hat=ev.jhat.hat, instance_id=ev.jhat.which)
    elif t == JOYAXISMOTION:
        return Event(t, axis=ev.jaxis.axis, value=ev.jaxis.value, instance_id=ev.jaxis.which)
    elif t == JOYDEVICEADDED:
        return Event(t, which=ev.jaxis.which)
    elif t == JOYDEVICEREMOVED:
        return Event(t, which=ev.jaxis.which)
    return None

def event_get():
    events = []
    while True:
        ev = poll_event()
        if ev is None:
            break
        events.append(ev)
    return events

# ---- Joystick ----

class Joystick:
    def __init__(self, index):
        self._index = index
        self._joy = _lib.SDL_JoystickOpen(index)
        self._instance_id = _lib.SDL_JoystickInstanceID(self._joy) if self._joy else -1

    def init(self):
        pass

    def get_button(self, button):
        if self._joy:
            return _lib.SDL_JoystickGetButton(self._joy, button)
        return 0

    def get_hat(self, hat):
        if self._joy:
            return _lib.SDL_JoystickGetHat(self._joy, hat)
        return HAT_CENTERED

    def close(self):
        if self._joy:
            _lib.SDL_JoystickClose(self._joy)
            self._joy = None

class _JoystickModule:
    def get_count(self):
        return _lib.SDL_NumJoysticks()
    def Joystick(self, index):
        return Joystick(index)

joystick = _JoystickModule()

# ---- Initialization ----

class error(Exception):
    pass

def init():
    global _should_quit
    if hasattr(_lib, 'SDL_SetHint'):
        _lib.SDL_SetHint(b"SDL_GRAB_KEYBOARD", b"1")
    r = _lib.SDL_Init(INIT_VIDEO | INIT_JOYSTICK | INIT_EVENTS)
    if r != 0:
        raise error(f"SDL_Init failed: {_lib.SDL_GetError().decode()}")
    if _lib_ttf:
        _lib_ttf.TTF_Init()
    if _lib_img:
        _lib_img.IMG_Init(0)
    _should_quit = False

def quit():
    global _window
    for j in _joystick_instances.values():
        try:
            j.close()
        except:
            pass
    if _lib_ttf:
        _lib_ttf.TTF_Quit()
    if _lib_img:
        _lib_img.IMG_Quit()
    if _window:
        _lib.SDL_DestroyWindow(_window)
        _window = None
    _lib.SDL_Quit()

# ---- Font module ----

class _FontModule:
    def __init__(self):
        self._default_font = None
    def init(self):
        if _lib_ttf:
            _lib_ttf.TTF_Init()
    def get_init(self):
        return _lib_ttf is not None
    def get_default_font(self):
        return None
    def Font(self, name=None, size=18):
        return Font(name, size)

font = _FontModule()

# ---- Image module ----

class _ImageModule:
    def load(self, path):
        return image_load(path)

image = _ImageModule()
