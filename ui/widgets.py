import math
import os
import threading
from core import sdl2w as pygame
from core.sync import format_filesize
from ui import theme


class Widget:
    def __init__(self, rect):
        self.rect = pygame.Rect(rect)
        self.focused = False
        self.visible = True
        self.parent = None

    def handle_event(self, event):
        pass

    def update(self, dt):
        pass

    def draw(self, surface):
        pass

    def activate(self):
        pass


class Label(Widget):
    def __init__(self, rect, text="", font=None, color=theme.WHITE, align="left", bg=None, wrap=False, max_lines=None):
        super().__init__(rect)
        self._text = str(text)
        self.font = font or theme.font_normal()
        self.color = color
        self.align = align
        self.bg = bg
        self.wrap = wrap
        self.max_lines = max_lines

    @property
    def text(self):
        return self._text

    @text.setter
    def text(self, v):
        self._text = str(v)

    def draw(self, surface):
        if not self.visible:
            return
        lines = self._wrap_lines(self._text) if self.wrap else [self._truncate_line(self._text)]
        line_height = self.font.size("Ag")[1]
        total_h = line_height * len(lines)
        y = self.rect.y
        if self.align == "center":
            y = self.rect.y + max(0, (self.rect.h - total_h) // 2)
        elif self.align == "right":
            y = self.rect.y + max(0, (self.rect.h - total_h) // 2)
        else:
            y = self.rect.y + max(0, (self.rect.h - total_h) // 2)

        for line in lines:
            img = theme.render_text(line, self.font, self.color, self.bg)
            r = img.get_rect()
            if self.align == "center":
                r.centerx = self.rect.centerx
                r.y = y
            elif self.align == "right":
                r.right = self.rect.right - 4
                r.y = y
            else:
                r.x = self.rect.x + 4
                r.y = y
            surface.blit(img, r)
            y += line_height

    def _truncate_line(self, text):
        text = str(text)
        if self.font.size(text)[0] <= self.rect.w - 8:
            return text
        return theme.truncate(text, self.rect.w - 8, self.font)

    def _wrap_lines(self, text):
        text = str(text)
        max_w = self.rect.w - 8
        raw_lines = []
        for paragraph in text.replace("\r", "").split("\n"):
            paragraph = paragraph.strip()
            if not paragraph:
                continue
            words = paragraph.split()
            if not words:
                continue
            current = words[0]
            for word in words[1:]:
                candidate = f"{current} {word}"
                if self.font.size(candidate)[0] <= max_w:
                    current = candidate
                else:
                    raw_lines.append(current)
                    current = word
            raw_lines.append(current)

        if not raw_lines:
            return [""]

        if self.max_lines and len(raw_lines) > self.max_lines:
            raw_lines = raw_lines[:self.max_lines]
            raw_lines[-1] = self._truncate_line(raw_lines[-1])
        return raw_lines


class Button(Widget):
    def __init__(self, rect, text, callback=None, color=theme.ACCENT):
        super().__init__(rect)
        self.text = text
        self.callback = callback
        self.color = color
        self.font = theme.font_normal()
        self._pressed = False

    def activate(self):
        if self.callback:
            self.callback()

    def draw(self, surface):
        if not self.visible:
            return
        r = self.rect
        bg = self.color if not self.focused else theme.HIGHLIGHT
        if self._pressed:
            bg = tuple(max(0, c - 40) for c in bg)
        pygame.draw.rect(surface, bg, r, border_radius=4)
        if self.focused:
            pygame.draw.rect(surface, theme.WHITE, r, 2, border_radius=4)
        img = theme.render_text(self.text, self.font, theme.BLACK if self.focused and self.color != theme.HIGHLIGHT else theme.WHITE)
        r2 = img.get_rect(center=r.center)
        surface.blit(img, r2)


class StorageBar(Widget):
    def __init__(self, rect):
        super().__init__(rect)
        self.used = 0
        self.total = 0
        self.preview_bytes = 0
        self.get_storage_info()

    def set_preview(self, preview_bytes):
        self.preview_bytes = max(0, int(preview_bytes or 0))

    def get_storage_info(self):
        try:
            stat = os.statvfs("/storage/roms")
            free = stat.f_bavail * stat.f_frsize
            total = stat.f_blocks * stat.f_frsize
            used = total - free
            self.used = used
            self.total = total
        except (OSError, FileNotFoundError):
            self.used = 0
            self.total = 1

    def draw(self, surface):
        if not self.visible:
            return
        r = self.rect
        pct = self.used / max(self.total, 1)
        preview_pct = (self.used + self.preview_bytes) / max(self.total, 1)
        if pct > 0.9:
            color = theme.STORAGE_FULL
        elif pct > 0.7:
            color = theme.STORAGE_WARN
        else:
            color = theme.STORAGE_BAR

        pygame.draw.rect(surface, theme.STORAGE_BG, r, border_radius=3)
        fill_w = int(r.w * min(pct, 1.0))
        if fill_w > 0:
            fill_r = pygame.Rect(r.x, r.y, fill_w, r.h)
            pygame.draw.rect(surface, color, fill_r, border_radius=3)
        preview_w = int(r.w * min(preview_pct, 1.0))
        if preview_w > fill_w:
            preview_r = pygame.Rect(r.x + fill_w, r.y, preview_w - fill_w, r.h)
            pygame.draw.rect(surface, theme.ACCENT, preview_r)
        pygame.draw.rect(surface, theme.GRAY, r, 1, border_radius=3)

        total_str = f"{self.total / (1024**3):.1f}GB" if self.total > 0 else "?"
        used_str = f"{self.used / (1024**3):.1f}GB" if self.used > 0 else "0"
        txt = f"Storage: {used_str} / {total_str}"
        if self.preview_bytes > 0:
            txt += f"  (+{format_filesize(self.preview_bytes)})"
        img = theme.render_text(txt, theme.font_small(), theme.WHITE)
        r2 = img.get_rect(center=r.center)
        surface.blit(img, r2)


class RegionFlagsWidget(Widget):
    FLAG_W = 24
    FLAG_H = 16
    GAP = 6

    def __init__(self, rect, regions=None):
        super().__init__(rect)
        self.regions = []
        self.set_regions(regions or [])

    def set_regions(self, regions):
        cleaned = []
        for region in regions or []:
            name = str(region).strip()
            if name and name not in cleaned:
                cleaned.append(name)
        self.regions = cleaned

    def _region_key(self, region):
        return str(region).strip().lower()

    def _region_abbrev(self, region):
        labels = {
            "usa": "US",
            "united states": "US",
            "north america": "NA",
            "europe": "EU",
            "european union": "EU",
            "england": "EN",
            "united kingdom": "UK",
            "japan": "JP",
            "france": "FR",
            "germany": "DE",
            "italy": "IT",
            "spain": "ES",
            "world": "WW",
        }
        key = self._region_key(region)
        if key in labels:
            return labels[key]
        parts = [p for p in str(region).replace("-", " ").split() if p]
        if not parts:
            return "?"
        if len(parts) == 1:
            return parts[0][:2].upper()
        return "".join(p[0] for p in parts[:2]).upper()

    def _fill_horizontal(self, surface, rect, colors):
        stripe_h = max(1, rect.h // len(colors))
        y = rect.y
        for idx, color in enumerate(colors):
            h = stripe_h if idx < len(colors) - 1 else rect.bottom - y
            pygame.draw.rect(surface, color, pygame.Rect(rect.x, y, rect.w, h))
            y += h

    def _fill_vertical(self, surface, rect, colors):
        stripe_w = max(1, rect.w // len(colors))
        x = rect.x
        for idx, color in enumerate(colors):
            w = stripe_w if idx < len(colors) - 1 else rect.right - x
            pygame.draw.rect(surface, color, pygame.Rect(x, rect.y, w, rect.h))
            x += w

    def _draw_flag(self, surface, rect, region):
        key = self._region_key(region)
        pygame.draw.rect(surface, theme.WHITE, rect)

        if key in ("usa", "united states"):
            self._fill_horizontal(surface, rect, [theme.RED, theme.WHITE] * 4)
            canton = pygame.Rect(rect.x, rect.y, rect.w // 2, rect.h // 2 + 1)
            pygame.draw.rect(surface, (30, 60, 140), canton)
        elif key in ("europe", "european union"):
            pygame.draw.rect(surface, (0, 60, 160), rect)
            cx = rect.x + rect.w // 2
            cy = rect.y + rect.h // 2
            rx = max(3, rect.w // 3)
            ry = max(3, rect.h // 3)
            for idx in range(8):
                angle = (math.pi * 2 * idx) / 8
                px = cx + int(math.cos(angle) * rx)
                py = cy + int(math.sin(angle) * ry)
                pygame.draw.rect(surface, theme.HIGHLIGHT, pygame.Rect(px, py, 2, 2))
        elif key in ("england",):
            pygame.draw.rect(surface, theme.WHITE, rect)
            pygame.draw.rect(surface, theme.RED, pygame.Rect(rect.x + rect.w // 2 - 2, rect.y, 4, rect.h))
            pygame.draw.rect(surface, theme.RED, pygame.Rect(rect.x, rect.y + rect.h // 2 - 2, rect.w, 4))
        elif key in ("united kingdom", "uk"):
            pygame.draw.rect(surface, (20, 50, 130), rect)
            pygame.draw.rect(surface, theme.RED, pygame.Rect(rect.x + rect.w // 2 - 2, rect.y, 4, rect.h))
            pygame.draw.rect(surface, theme.RED, pygame.Rect(rect.x, rect.y + rect.h // 2 - 2, rect.w, 4))
        elif key in ("japan",):
            pygame.draw.rect(surface, theme.WHITE, rect)
            center = pygame.Rect(rect.x + rect.w // 2 - 4, rect.y + rect.h // 2 - 4, 8, 8)
            pygame.draw.rect(surface, theme.RED, center)
        elif key in ("france", "italy", "ireland", "belgium"):
            palettes = {
                "france": [(30, 70, 180), theme.WHITE, theme.RED],
                "italy": [(30, 160, 90), theme.WHITE, theme.RED],
                "ireland": [(30, 160, 90), theme.WHITE, theme.ORANGE],
                "belgium": [theme.BLACK, theme.HIGHLIGHT, theme.RED],
            }
            self._fill_vertical(surface, rect, palettes[key])
        elif key in ("germany", "netherlands", "spain", "romania"):
            palettes = {
                "germany": [theme.BLACK, theme.RED, theme.HIGHLIGHT],
                "netherlands": [theme.RED, theme.WHITE, (40, 70, 180)],
                "spain": [theme.RED, theme.HIGHLIGHT, theme.RED],
                "romania": [(30, 70, 180), theme.HIGHLIGHT, theme.RED],
            }
            self._fill_horizontal(surface, rect, palettes[key])
        else:
            pygame.draw.rect(surface, theme.CARD_BG, rect)
            label = theme.render_text(self._region_abbrev(region), theme.font_small(), theme.WHITE)
            label_rect = label.get_rect(center=rect.center)
            surface.blit(label, label_rect)

        pygame.draw.rect(surface, theme.GRAY, rect, 1)

    def draw(self, surface):
        if not self.visible or not self.regions:
            return

        x = self.rect.x
        y = self.rect.y + max(0, (self.rect.h - self.FLAG_H) // 2)
        max_right = self.rect.right
        for region in self.regions:
            if x + self.FLAG_W > max_right:
                break
            flag_rect = pygame.Rect(x, y, self.FLAG_W, self.FLAG_H)
            self._draw_flag(surface, flag_rect, region)
            x += self.FLAG_W + self.GAP


class List(Widget):
    def __init__(self, rect, item_height=36):
        super().__init__(rect)
        self.items = []
        self.selected = 0
        self.scroll_offset = 0
        self.item_height = item_height
        self.font = theme.font_normal()
        self.on_selection_changed = None
        self._visible_count = max(1, rect[3] // item_height)

    def set_items(self, items):
        self.items = list(items)
        self.selected = 0
        self.scroll_offset = 0
        self._clamp_scroll()

    def _clamp_scroll(self):
        if self.selected < self.scroll_offset:
            self.scroll_offset = self.selected
        if self.selected >= self.scroll_offset + self._visible_count:
            self.scroll_offset = self.selected - self._visible_count + 1
        self.scroll_offset = max(0, min(self.scroll_offset, max(0, len(self.items) - self._visible_count)))

    def move_up(self):
        if not self.items:
            return
        self.selected = (self.selected - 1) % len(self.items)
        self._clamp_scroll()
        if self.on_selection_changed:
            self.on_selection_changed(self.get_selected())

    def move_down(self):
        if not self.items:
            return
        self.selected = (self.selected + 1) % len(self.items)
        self._clamp_scroll()
        if self.on_selection_changed:
            self.on_selection_changed(self.get_selected())

    def move_page_up(self):
        for _ in range(self._visible_count):
            self.move_up()

    def move_page_down(self):
        for _ in range(self._visible_count):
            self.move_down()

    def get_selected(self):
        if self.items and 0 <= self.selected < len(self.items):
            return self.items[self.selected]
        return None

    def get_selected_index(self):
        return self.selected

    def draw(self, surface):
        if not self.visible or not self.items:
            return
        r = self.rect
        pygame.draw.rect(surface, theme.PANEL_BG, r, border_radius=4)

        y = r.y
        end = min(self.scroll_offset + self._visible_count, len(self.items))
        for i in range(self.scroll_offset, end):
            item = self.items[i]
            item_r = pygame.Rect(r.x + 2, y, r.w - 4, self.item_height)
            is_sel = i == self.selected
            if is_sel:
                pygame.draw.rect(surface, theme.CARD_BG, item_r, border_radius=3)

            text = str(item.get("name", item.get("label", str(item))))
            max_text_w = item_r.w - 16
            text = theme.truncate(text, max_text_w, self.font)
            color = theme.HIGHLIGHT if is_sel else theme.WHITE
            img = theme.render_text(text, self.font, color)
            surface.blit(img, (item_r.x + 8, item_r.y + 6))

            right_text = item.get("right", "")
            if right_text:
                img2 = theme.render_text(str(right_text), theme.font_small(), theme.LIGHT_GRAY)
                surface.blit(img2, (item_r.right - img2.get_width() - 8, item_r.y + 8))

            y += self.item_height

        if len(self.items) > self._visible_count:
            scroll_h = r.h * self._visible_count / max(len(self.items), 1)
            scroll_y = r.y + (r.h - scroll_h) * self.scroll_offset / max(len(self.items) - self._visible_count, 1)
            pygame.draw.rect(surface, theme.GRAY, (r.right - 4, scroll_y, 3, scroll_h), border_radius=2)


class ImageWidget(Widget):
    def __init__(self, rect):
        super().__init__(rect)
        self._image = None
        self._loading = False
        self._pending_path = None
        self._old_image = None

    def load(self, path):
        self._loading = True
        self._pending_path = path

    def update(self, dt):
        if self._old_image is not None:
            self._old_image = None
        if self._pending_path:
            if self._image is not None:
                self._old_image = self._image
                self._image = None
            path = self._pending_path
            self._pending_path = None
            try:
                if os.path.exists(path):
                    img = pygame.image.load(path).convert_alpha()
                    self._image = self._scale(img)
            except Exception as e:
                from core.log import log
                log(f"ImageWidget: failed to load {path}: {e}")
                try:
                    if os.path.exists(path):
                        os.remove(path)
                except OSError:
                    pass
            self._loading = False

    def _scale(self, img):
        r = self.rect
        if img.get_width() > r.w or img.get_height() > r.h:
            scale = min(r.w / img.get_width(), r.h / img.get_height())
            new_w = int(img.get_width() * scale)
            new_h = int(img.get_height() * scale)
            return pygame.transform.smoothscale(img, (new_w, new_h))
        return img

    def clear(self):
        if self._image is not None:
            self._old_image = self._image
            self._image = None
        self._loading = False
        self._pending_path = None

    def show_loading(self):
        if self._image is not None:
            self._old_image = self._image
            self._image = None
        self._loading = True
        self._pending_path = None

    def is_loading(self):
        return self._loading

    def draw(self, surface):
        if not self.visible:
            return
        r = self.rect
        pygame.draw.rect(surface, theme.CARD_BG, r, border_radius=4)
        img = self._image if self._image is not None else self._old_image
        if img:
            ir = img.get_rect(center=r.center)
            surface.blit(img, ir)
        elif self._loading:
            txt = theme.render_text("Loading...", theme.font_small(), theme.GRAY)
            tr = txt.get_rect(center=r.center)
            surface.blit(txt, tr)
        else:
            txt = theme.render_text("No Image", theme.font_small(), theme.GRAY)
            tr = txt.get_rect(center=r.center)
            surface.blit(txt, tr)
        pygame.draw.rect(surface, theme.GRAY, r, 1, border_radius=4)

    def draw(self, surface):
        if not self.visible:
            return
        r = self.rect
        pygame.draw.rect(surface, theme.CARD_BG, r, border_radius=4)
        if self._image:
            ir = self._image.get_rect(center=r.center)
            surface.blit(self._image, ir)
        elif self._loading:
            txt = theme.render_text("Loading...", theme.font_small(), theme.GRAY)
            tr = txt.get_rect(center=r.center)
            surface.blit(txt, tr)
        else:
            txt = theme.render_text("No Image", theme.font_small(), theme.GRAY)
            tr = txt.get_rect(center=r.center)
            surface.blit(txt, tr)
        pygame.draw.rect(surface, theme.GRAY, r, 1, border_radius=4)


class TextInput(Widget):
    def __init__(self, rect, label="", password=False, max_length=128):
        super().__init__(rect)
        self.label = label
        self.password = password
        self.max_length = max_length
        self._text = ""
        self._cursor_visible = True
        self._cursor_timer = 0
        self.font = theme.font_normal()
        self.label_font = theme.font_small()
        self.on_change = None
        self.on_done = None
        self.show_osk = False
        self._osk_done = False
        self._clipboard_tool = None

    def _find_clipboard_tool(self):
        if self._clipboard_tool is not None:
            return self._clipboard_tool
        import shutil
        for tool in ["wl-paste", "xclip", "xsel"]:
            if shutil.which(tool):
                self._clipboard_tool = tool
                return tool
        self._clipboard_tool = ""
        return None

    def _paste_clipboard(self):
        import subprocess
        tool = self._find_clipboard_tool()
        if not tool:
            return
        try:
            if tool == "wl-paste":
                txt = subprocess.check_output(["wl-paste"], timeout=2).decode()
            elif tool == "xclip":
                txt = subprocess.check_output(["xclip", "-selection", "clipboard", "-o"], timeout=2).decode()
            elif tool == "xsel":
                txt = subprocess.check_output(["xsel", "--clipboard", "--output"], timeout=2).decode()
            self._text += txt[:self.max_length - len(self._text)]
            if self.on_change:
                self.on_change(self._text)
        except Exception:
            pass

    def _copy_clipboard(self):
        import subprocess
        tool = self._find_clipboard_tool()
        if not tool or self.password:
            return
        try:
            if tool == "wl-paste":
                subprocess.run(["wl-copy"], input=self._text.encode(), timeout=2)
            elif tool == "xclip":
                subprocess.run(["xclip", "-selection", "clipboard"], input=self._text.encode(), timeout=2)
            elif tool == "xsel":
                subprocess.run(["xsel", "--clipboard", "--input"], input=self._text.encode(), timeout=2)
        except Exception:
            pass

    @property
    def text(self):
        return self._text

    @text.setter
    def text(self, v):
        self._text = v[:self.max_length]

    def handle_event(self, event):
        if not self.focused:
            return False
        if event.type == pygame.KEYDOWN:
            ctrl = event.mod & 0xC0  # KMOD_CTRL (left or right)
            if ctrl and event.key == pygame.K_v:
                self._paste_clipboard()
                return True
            elif ctrl and event.key == pygame.K_c:
                self._copy_clipboard()
                return True
            elif event.key == pygame.K_RETURN:
                if self.on_done:
                    self.on_done(self._text)
                return True
            elif event.key == pygame.K_BACKSPACE:
                self._text = self._text[:-1]
                if self.on_change:
                    self.on_change(self._text)
                return True
            elif event.key == pygame.K_ESCAPE:
                if self.on_done:
                    self.on_done(self._text)
                return True
            elif event.unicode and event.unicode.isprintable():
                if len(self._text) < self.max_length:
                    self._text += event.unicode
                    if self.on_change:
                        self.on_change(self._text)
                return True
        return False

    def _toggle_osk(self):
        self.show_osk = not self.show_osk

    def draw(self, surface):
        if not self.visible:
            return
        r = self.rect
        if self.label:
            lbl = theme.render_text(self.label, self.label_font, theme.LIGHT_GRAY)
            surface.blit(lbl, (r.x, r.y - lbl.get_height() - 2))

        bg = (40, 40, 60) if self.focused else (30, 30, 45)
        pygame.draw.rect(surface, bg, r, border_radius=3)
        border = theme.HIGHLIGHT if self.focused else theme.GRAY
        pygame.draw.rect(surface, border, r, 2 if self.focused else 1, border_radius=3)

        display = self._text
        if self.password:
            display = "*" * len(self._text)
        img = theme.render_text(display, self.font, theme.WHITE)
        surface.blit(img, (r.x + 6, r.y + (r.h - img.get_height()) // 2))

        if self.focused and self._cursor_visible:
            cx = r.x + 6 + theme.text_width(display, self.font)
            if cx < r.right - 4:
                pygame.draw.line(surface, theme.WHITE, (cx, r.y + 6), (cx, r.bottom - 6), 2)


class ProgressBar(Widget):
    def __init__(self, rect):
        super().__init__(rect)
        self.progress = 0.0
        self.text = ""

    def draw(self, surface):
        if not self.visible:
            return
        r = self.rect
        pygame.draw.rect(surface, theme.STORAGE_BG, r, border_radius=3)
        fill_w = int(r.w * max(0, min(self.progress, 1.0)))
        if fill_w > 0:
            fill_r = pygame.Rect(r.x, r.y, fill_w, r.h)
            pygame.draw.rect(surface, theme.ACCENT, fill_r, border_radius=3)
        pygame.draw.rect(surface, theme.GRAY, r, 1, border_radius=3)
        if self.text:
            img = theme.render_text(self.text, theme.font_small(), theme.WHITE)
            r2 = img.get_rect(center=r.center)
            surface.blit(img, r2)


class LogPanel(Widget):
    def __init__(self, rect, max_lines=20):
        super().__init__(rect)
        self.lines = []
        self.max_lines = max_lines
        self.font = theme.font_small()

    def add(self, text, color=theme.WHITE):
        self.lines.append((text, color))
        if len(self.lines) > self.max_lines:
            self.lines.pop(0)

    def clear(self):
        self.lines.clear()

    def draw(self, surface):
        if not self.visible:
            return
        r = self.rect
        pygame.draw.rect(surface, theme.PANEL_BG, r, border_radius=4)
        pygame.draw.rect(surface, theme.GRAY, r, 1, border_radius=4)
        y = r.y + 4
        for text, color in self.lines:
            img = theme.render_text(text, self.font, color)
            surface.blit(img, (r.x + 6, y))
            y += img.get_height() + 2


class Grid(Widget):
    def __init__(self, rect, cols=2, item_height=60, spacing=6):
        super().__init__(rect)
        self.cols = cols
        self.item_height = item_height
        self.spacing = spacing
        self.items = []
        self.selected = 0
        self.scroll_offset = 0
        self.font = theme.font_normal()
        self.on_selection_changed = None
        self._visible_rows = max(1, rect[3] // (item_height + spacing))

    def set_items(self, items):
        self.items = list(items)
        self.selected = 0
        self.scroll_offset = 0

    def move_up(self):
        if not self.items:
            return
        self.selected = max(0, self.selected - self.cols)
        self._clamp_scroll()
        if self.on_selection_changed:
            self.on_selection_changed(self.get_selected())

    def move_down(self):
        if not self.items:
            return
        self.selected = min(len(self.items) - 1, self.selected + self.cols)
        self._clamp_scroll()
        if self.on_selection_changed:
            self.on_selection_changed(self.get_selected())

    def move_left(self):
        if not self.items:
            return
        self.selected = max(0, self.selected - 1)
        self._clamp_scroll()
        if self.on_selection_changed:
            self.on_selection_changed(self.get_selected())

    def move_right(self):
        if not self.items:
            return
        self.selected = min(len(self.items) - 1, self.selected + 1)
        self._clamp_scroll()
        if self.on_selection_changed:
            self.on_selection_changed(self.get_selected())

    def _clamp_scroll(self):
        row = self.selected // self.cols
        if row < self.scroll_offset:
            self.scroll_offset = row
        if row >= self.scroll_offset + self._visible_rows:
            self.scroll_offset = row - self._visible_rows + 1
        self.scroll_offset = max(0, self.scroll_offset)

    def get_selected(self):
        if self.items and 0 <= self.selected < len(self.items):
            return self.items[self.selected]
        return None

    def draw(self, surface):
        if not self.visible or not self.items:
            return
        start_idx = self.scroll_offset * self.cols
        end_idx = min(start_idx + self._visible_rows * self.cols, len(self.items))
        for idx in range(start_idx, end_idx):
            item = self.items[idx]
            row = (idx - start_idx) // self.cols
            col = (idx - start_idx) % self.cols
            x = self.rect.x + col * (self.rect.w // self.cols)
            y = self.rect.y + row * (self.item_height + self.spacing)
            iw = self.rect.w // self.cols - self.spacing
            ih = self.item_height

            item_r = pygame.Rect(x, y, iw, ih)
            is_sel = idx == self.selected
            bg = theme.CARD_BG if is_sel else theme.PANEL_BG
            pygame.draw.rect(surface, bg, item_r, border_radius=4)
            if is_sel:
                pygame.draw.rect(surface, theme.HIGHLIGHT, item_r, 2, border_radius=4)

            text = str(item.get("name", str(item)))
            img = theme.render_text(theme.truncate(text, iw - 12, self.font), self.font, theme.HIGHLIGHT if is_sel else theme.WHITE)
            surface.blit(img, (item_r.x + 6, item_r.y + 4))

            sub = item.get("right", "")
            if sub:
                img2 = theme.render_text(str(sub), theme.font_small(), theme.LIGHT_GRAY)
                surface.blit(img2, (item_r.x + 6, item_r.bottom - img2.get_height() - 4))


class OSKeyboard(Widget):
    KEYS = [
        list("QWERTYUIOP"),
        list("ASDFGHJKL"),
        list("ZXCVBNM"),
        ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"],
        [".", ":", "/", "_", "-", "@", " "],
        ["[DEL]", "[SPACE]", "[DONE]"],
    ]

    def __init__(self, rect, target_input=None):
        super().__init__(rect)
        self.target = target_input
        self._row = 0
        self._col = 0
        self.visible = False
        self._layout = self._build_layout()

    def _build_layout(self):
        layout = []
        for row_keys in self.KEYS:
            layout.append([{"label": k, "width": 1} for k in row_keys])
        return layout

    def set_target(self, input_widget):
        self.target = input_widget

    def move_up(self):
        if self._row > 0:
            self._row -= 1
            self._col = min(self._col, len(self._layout[self._row]) - 1)

    def move_down(self):
        if self._row < len(self._layout) - 1:
            self._row += 1
            self._col = min(self._col, len(self._layout[self._row]) - 1)

    def move_left(self):
        if self._col > 0:
            self._col -= 1

    def move_right(self):
        if self._col < len(self._layout[self._row]) - 1:
            self._col += 1

    def activate(self):
        if not self.target:
            return
        key = self._layout[self._row][self._col]["label"]
        if key == "[DONE]":
            self.visible = False
            if self.target.on_done:
                self.target.on_done(self.target.text)
        elif key == "[DEL]":
            self.target.text = self.target.text[:-1]
        elif key == "[SPACE]":
            self.target.text += " "
        else:
            if len(self.target.text) < self.target.max_length:
                self.target.text += key

    def draw(self, surface):
        if not self.visible:
            return
        r = self.rect
        pygame.draw.rect(surface, theme.DARK_BG, r, border_radius=6)
        pygame.draw.rect(surface, theme.GRAY, r, 2, border_radius=6)

        row_h = r.h // len(self._layout)
        for ri, row in enumerate(self._layout):
            col_w = r.w // len(row)
            for ci, key_info in enumerate(row):
                kr = pygame.Rect(r.x + ci * col_w + 2, r.y + ri * row_h + 2, col_w - 4, row_h - 4)
                is_sel = ri == self._row and ci == self._col
                bg = theme.ACCENT if is_sel else theme.CARD_BG
                pygame.draw.rect(surface, bg, kr, border_radius=3)
                if is_sel:
                    pygame.draw.rect(surface, theme.HIGHLIGHT, kr, 2, border_radius=3)
                lbl = key_info["label"]
                img = theme.render_text(lbl, theme.font_normal(), theme.WHITE)
                ir = img.get_rect(center=kr.center)
                surface.blit(img, ir)
