from core import sdl2w as pygame

SCREEN_W = 640
SCREEN_H = 480

FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK_BG = (16, 16, 24)
PANEL_BG = (28, 28, 40)
CARD_BG = (38, 38, 54)
HIGHLIGHT = (220, 180, 60)
ACCENT = (80, 140, 220)
ACCENT2 = (60, 200, 120)
RED = (220, 60, 60)
GRAY = (100, 100, 120)
LIGHT_GRAY = (160, 160, 180)
GREEN = (60, 200, 80)
ORANGE = (220, 160, 40)
STORAGE_BG = (20, 30, 20)
STORAGE_BAR = (60, 200, 80)
STORAGE_WARN = (220, 180, 60)
STORAGE_FULL = (220, 60, 60)

FONT_NAME = None
_FONT_CACHE = {}

def init():
    pygame.font.init()

def _get_font(size):
    if size not in _FONT_CACHE:
        _FONT_CACHE[size] = pygame.font.Font(FONT_NAME, size)
    return _FONT_CACHE[size]

def font_small():
    return _get_font(14)

def font_normal():
    return _get_font(18)

def font_medium():
    return _get_font(22)

def font_large():
    return _get_font(28)

def font_title():
    return _get_font(32)

def render_text(text, font, color=WHITE, bg=None):
    if bg:
        return font.render(text, True, color, bg)
    return font.render(text, True, color)

def text_width(text, font):
    return font.size(text)[0]

def truncate(text, max_w, font):
    if font.size(text)[0] <= max_w:
        return text
    while font.size(text + "...")[0] > max_w and text:
        text = text[:-1]
    return text + "..."
