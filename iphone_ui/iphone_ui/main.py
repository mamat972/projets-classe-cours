"""
iPhone-style iOS UI in pygame
Controls:
  - Click an app icon to open it
  - Click the home bar (bottom) or press ESC/BACKSPACE to go home
  - Press L to lock/unlock (click slider on lock screen or press ENTER)
"""
import pygame
import datetime
import math
import sys

W, H = 390, 844          # iPhone 14-ish logical size
FPS = 60

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (142, 142, 147)
DARK_GRAY = (28, 28, 30)
BLUE = (0, 122, 255)
GREEN = (52, 199, 89)
RED = (255, 59, 48)
ORANGE = (255, 149, 0)
YELLOW = (255, 204, 0)
PURPLE = (175, 82, 222)
TEAL = (90, 200, 250)
PINK = (255, 45, 85)
INDIGO = (88, 86, 214)

APPS = [
    ("Messages", GREEN, "Messages"),
    ("Calendar", WHITE, "Calendar"),
    ("Photos", (240, 240, 240), "Photos"),
    ("Camera", (60, 60, 60), "Camera"),
    ("Clock", BLACK, "Clock"),
    ("Maps", (120, 200, 120), "Maps"),
    ("Weather", TEAL, "Weather"),
    ("Notes", YELLOW, "Notes"),
    ("Music", PINK, "Music"),
    ("Settings", GRAY, "Settings"),
    ("Safari", BLUE, "Safari"),
    ("Mail", BLUE, "Mail"),
    ("Phone", GREEN, "Phone"),
    ("Health", PINK, "Health"),
    ("Wallet", BLACK, "Wallet"),
    ("App Store", BLUE, "App Store"),
]
DOCK = [("Phone", GREEN), ("Safari", BLUE), ("Messages", GREEN), ("Music", PINK)]

ICON = 60
GRID_COLS = 4
ICON_GAP_X = 30
ICON_TOP = 110
ICON_GAP_Y = 96


class App:
    def __init__(self, name, color):
        self.name = name
        self.color = color


def draw_rounded(surface, color, rect, radius):
    pygame.draw.rect(surface, color, rect, border_radius=radius)


def draw_icon_symbol(surface, name, rect):
    """Very simple glyph per app so icons look distinct."""
    cx, cy = rect.center
    if name == "Clock":
        pygame.draw.circle(surface, WHITE, (cx, cy), 20, 3)
        pygame.draw.line(surface, WHITE, (cx, cy), (cx, cy - 12), 3)
        pygame.draw.line(surface, WHITE, (cx, cy), (cx + 9, cy), 3)
    elif name == "Settings":
        for i in range(8):
            a = i * math.pi / 4
            x2 = cx + math.cos(a) * 20
            y2 = cy + math.sin(a) * 20
            pygame.draw.circle(surface, WHITE, (int(x2), int(y2)), 4)
        pygame.draw.circle(surface, WHITE, (cx, cy), 13, 3)
    elif name == "Camera":
        pygame.draw.rect(surface, WHITE, (cx - 18, cy - 12, 36, 24), border_radius=5)
        pygame.draw.circle(surface, (60, 60, 60), (cx, cy), 8)
    elif name == "Phone":
        pygame.draw.circle(surface, WHITE, (cx, cy), 14, 4)
    elif name == "Photos":
        for i, c in enumerate([RED, ORANGE, YELLOW, GREEN, TEAL, BLUE, PURPLE, PINK]):
            a = i * math.pi / 4
            pygame.draw.circle(surface, c, (int(cx + math.cos(a) * 11), int(cy + math.sin(a) * 11)), 7)
    else:
        letter = name[0]
        return letter


class iOSUI:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((W, H))
        pygame.display.set_caption("iPhone iOS UI - pygame")
        self.clock = pygame.time.Clock()
        self.font_small = pygame.font.SysFont("Helvetica,Arial", 12, bold=True)
        self.font_label = pygame.font.SysFont("Helvetica,Arial", 12)
        self.font_time = pygame.font.SysFont("Helvetica,Arial", 64, bold=True)
        self.font_date = pygame.font.SysFont("Helvetica,Arial", 18)
        self.font_title = pygame.font.SysFont("Helvetica,Arial", 28, bold=True)
        self.font_body = pygame.font.SysFont("Helvetica,Arial", 18)
        self.font_icon = pygame.font.SysFont("Helvetica,Arial", 26, bold=True)

        self.state = "lock"          # lock | home | app
        self.current_app = None
        self.unlock_drag = 0
        self.dragging = False
        self.wallpaper = self.make_wallpaper()
        self.app_rects = []
        self.dock_rects = []
        self.build_layout()
        self.running = True

    # ---------- setup ----------
    def make_wallpaper(self):
        surf = pygame.Surface((W, H))
        for y in range(H):
            t = y / H
            r = int(30 + 60 * t)
            g = int(50 + 40 * (1 - t))
            b = int(120 + 100 * t)
            pygame.draw.line(surf, (r, g, b), (0, y), (W, y))
        return surf

    def build_layout(self):
        grid_w = GRID_COLS * ICON + (GRID_COLS - 1) * ICON_GAP_X
        start_x = (W - grid_w) // 2
        self.app_rects = []
        for i, (name, color, _) in enumerate(APPS):
            col = i % GRID_COLS
            row = i // GRID_COLS
            x = start_x + col * (ICON + ICON_GAP_X)
            y = ICON_TOP + row * ICON_GAP_Y
            self.app_rects.append((pygame.Rect(x, y, ICON, ICON), App(name, color)))

        self.dock_rects = []
        dock_w = 4 * ICON + 3 * 24 + 40
        dx = (W - dock_w) // 2
        for i, (name, color) in enumerate(DOCK):
            r = pygame.Rect(dx + 20 + i * (ICON + 24), H - 150, ICON, ICON)
            self.dock_rects.append((r, App(name, color)))

        self.home_bar = pygame.Rect(W // 2 - 67, H - 16, 134, 5)
        self.slider = pygame.Rect(W // 2 - 140, H - 230, 280, 56)

    # ---------- drawing ----------
    def draw_status_bar(self, dark=True):
        color = WHITE if dark else BLACK
        now = datetime.datetime.now().strftime("%-I:%M") if sys.platform != "win32" \
            else datetime.datetime.now().strftime("%I:%M").lstrip("0")
        t = self.font_small.render(now, True, color)
        self.screen.blit(t, (W // 2 - t.get_width() // 2 - 40, 16))
        # signal / wifi / battery
        for i in range(4):
            pygame.draw.rect(self.screen, color, (290 + i * 5, 26 - i * 2, 3, 6 + i * 2))
        pygame.draw.rect(self.screen, color, (330, 20, 22, 11), 1, border_radius=3)
        pygame.draw.rect(self.screen, color, (332, 22, 16, 7), border_radius=2)
        pygame.draw.rect(self.screen, color, (353, 23, 2, 5))

    def draw_home_bar(self, color=WHITE):
        pygame.draw.rect(self.screen, color, self.home_bar, border_radius=3)

    def draw_home(self):
        self.screen.blit(self.wallpaper, (0, 0))
        self.draw_status_bar()
        for rect, app in self.app_rects:
            draw_rounded(self.screen, app.color, rect, 14)
            glyph = draw_icon_symbol(self.screen, app.name, rect)
            if glyph:
                g = self.font_icon.render(glyph, True, WHITE)
                self.screen.blit(g, g.get_rect(center=rect.center))
            label = self.font_label.render(app.name, True, WHITE)
            self.screen.blit(label, label.get_rect(midtop=(rect.centerx, rect.bottom + 6)))

        # dock
        dock_bg = pygame.Surface((W - 30, ICON + 28), pygame.SRCALPHA)
        pygame.draw.rect(dock_bg, (255, 255, 255, 60), dock_bg.get_rect(), border_radius=28)
        self.screen.blit(dock_bg, (15, H - 164))
        for rect, app in self.dock_rects:
            draw_rounded(self.screen, app.color, rect, 14)
            glyph = draw_icon_symbol(self.screen, app.name, rect)
            if glyph:
                g = self.font_icon.render(glyph, True, WHITE)
                self.screen.blit(g, g.get_rect(center=rect.center))
        self.draw_home_bar()

    def draw_lock(self):
        self.screen.blit(self.wallpaper, (0, 0))
        self.draw_status_bar()
        now = datetime.datetime.now()
        time_s = now.strftime("%H:%M")
        date_s = now.strftime("%A, %B %d")
        ts = self.font_time.render(time_s, True, WHITE)
        self.screen.blit(ts, ts.get_rect(midtop=(W // 2, 120)))
        ds = self.font_date.render(date_s, True, WHITE)
        self.screen.blit(ds, ds.get_rect(midtop=(W // 2, 200)))

        # slider
        s = self.slider
        pygame.draw.rect(self.screen, (255, 255, 255, 80), s, border_radius=28)
        track = pygame.Surface((s.width, s.height), pygame.SRCALPHA)
        pygame.draw.rect(track, (255, 255, 255, 70), track.get_rect(), border_radius=28)
        self.screen.blit(track, s.topleft)
        knob_x = s.x + 6 + self.unlock_drag
        knob = pygame.Rect(knob_x, s.y + 6, s.height - 12, s.height - 12)
        pygame.draw.circle(self.screen, WHITE, knob.center, knob.width // 2)
        hint = self.font_body.render("slide to unlock", True, WHITE)
        self.screen.blit(hint, hint.get_rect(center=s.center))
        self.draw_home_bar()

    def draw_app(self, app):
        self.screen.fill(WHITE if app.name not in ("Settings", "Clock", "Wallet") else DARK_GRAY)
        fg = BLACK if app.color != BLACK and app.name not in ("Settings", "Clock", "Wallet") else WHITE
        self.draw_status_bar(dark=(fg == WHITE))
        # navigation bar
        pygame.draw.rect(self.screen, app.color, (0, 0, W, 90))
        title = self.font_title.render(app.name, True, WHITE)
        self.screen.blit(title, (20, 48))

        body = {
            "Settings": ["Wi-Fi", "Bluetooth", "Notifications", "Sounds", "Focus", "Display"],
            "Notes": ["Shopping list", "Meeting ideas", "Pygame todo"],
            "Messages": ["Mom", "Work group", "Alex"],
            "Calendar": ["09:00  Standup", "13:00  Lunch", "18:30  Gym"],
            "Clock": ["New York   10:00 PM", "London   3:00 AM", "Tokyo   12:00 PM"],
        }.get(app.name, ["Hello from", app.name])

        y = 120
        for line in body:
            row = pygame.Rect(16, y, W - 32, 52)
            pygame.draw.rect(self.screen, DARK_GRAY if fg == WHITE else (242, 242, 247), row, border_radius=12)
            txt = self.font_body.render(line, True, fg)
            self.screen.blit(txt, (row.x + 16, row.centery - txt.get_height() // 2))
            y += 62

        self.draw_home_bar(color=fg)

    # ---------- events ----------
    def handle_click(self, pos):
        if self.state == "lock":
            if self.slider.collidepoint(pos):
                self.dragging = True
        elif self.state == "home":
            for rect, app in self.dock_rects + self.app_rects:
                if rect.collidepoint(pos):
                    self.open_app(app)
                    return
        elif self.state == "app":
            if pygame.Rect(0, H - 40, W, 40).collidepoint(pos):
                self.go_home()

    def handle_release(self, pos):
        if self.state == "lock" and self.dragging:
            self.dragging = False
            if self.unlock_drag > (self.slider.width - self.slider.height) * 0.8:
                self.state = "home"
            self.unlock_drag = 0

    def handle_drag(self, pos):
        if self.state == "lock" and self.dragging:
            self.unlock_drag = max(0, min(pos[0] - self.slider.x - 30,
                                          self.slider.width - self.slider.height))

    def open_app(self, app):
        self.current_app = app
        self.state = "app"

    def go_home(self):
        self.state = "home"
        self.current_app = None

    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_click(event.pos)
                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    self.handle_release(event.pos)
                elif event.type == pygame.MOUSEMOTION:
                    if pygame.mouse.get_pressed()[0]:
                        self.handle_drag(event.pos)
                elif event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                        if self.state == "app":
                            self.go_home()
                        elif self.state == "home":
                            self.state = "lock"
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and self.state == "lock":
                        self.state = "home"
                    elif event.key == pygame.K_l:
                        self.state = "lock" if self.state != "lock" else "home"

            if self.state == "lock":
                self.draw_lock()
            elif self.state == "home":
                self.draw_home()
            else:
                self.draw_app(self.current_app)

            pygame.display.flip()
            self.clock.tick(FPS)
        pygame.quit()


if __name__ == "__main__":
    iOSUI().run()
