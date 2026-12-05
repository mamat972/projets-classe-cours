"""
Apple Music-style UI mockup in pygame.

Controls
  Mouse      click sidebar items, album cards, song rows, player buttons
  Wheel      scroll the content area
  Space      play / pause
  Left/Right previous / next track
  Click bar  seek in the current track
  Esc        quit
"""
import math
import random
import sys

import pygame

WIDTH, HEIGHT = 1200, 800
SIDEBAR_W = 240
PLAYER_H = 100
FPS = 60
CARD = 180
GAP = 28

# Palette: near-black surfaces, one warm pink-red accent
BG = (17, 17, 21)
SIDEBAR = (24, 24, 29)
TEXT = (245, 245, 247)
SUB = (150, 150, 158)
DIM = (90, 90, 98)
ACCENT = (250, 45, 72)
HOVER = (36, 36, 44)
SELECTED = (48, 48, 58)
LINE = (40, 40, 48)

ALBUMS = [
    ("Golden Hour Drive", "Nova Keys", (255, 138, 101), (255, 206, 84)),
    ("Blue Hour Radio", "Mira Lane", (40, 80, 160), (120, 200, 255)),
    ("Velvet Static", "The Hollow Pines", (90, 30, 110), (230, 90, 160)),
    ("Paper Moons", "Ada Reyes", (20, 120, 110), (160, 240, 200)),
    ("Concrete Lullaby", "Kenji Vale", (60, 60, 70), (180, 180, 190)),
    ("Summer Ghosts", "Lio & the Tides", (200, 60, 60), (255, 170, 120)),
    ("Northern Signal", "Sable Wren", (30, 50, 80), (90, 160, 190)),
    ("Pocket Sunrise", "Odin Park", (230, 120, 40), (255, 220, 140)),
]

SONG_NAMES = [
    "Open Window", "Afterglow", "Slow Drift", "Low Tide",
    "Last Light", "Skyline", "Halfway Home", "Quiet Hours",
]
TRACKS_PER_ALBUM = 8

NAV_GROUPS = [
    ("", ["Listen Now", "Browse", "Radio"]),
    ("Library", ["Recently Added", "Albums", "Artists", "Songs"]),
    ("Playlists", ["Chill Mix", "Focus", "Road Trip"]),
]

SUBTITLES = {
    "Listen Now": "Recommended for you",
    "Browse": "New releases and charts",
    "Radio": "Live stations",
    "Recently Added": "Added in the last 30 days",
    "Albums": "Your album library",
    "Artists": "Artists in your library",
    "Songs": "Every song in your library",
    "Chill Mix": "Playlist · 8 songs",
    "Focus": "Playlist · 8 songs",
    "Road Trip": "Playlist · 8 songs",
}


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def track_length(album, track):
    return 150 + (album * 41 + track * 29) % 120


def make_art(c1, c2, seed, size=CARD):
    """Procedural album art: vertical gradient plus soft shapes."""
    surf = pygame.Surface((size, size))
    for y in range(size):
        pygame.draw.line(surf, lerp(c1, c2, y / size), (0, y), (size, y))
    rng = random.Random(seed)
    for _ in range(4):
        base = lerp(c1, c2, rng.random())
        col = tuple(min(255, c + 25) for c in base)
        r = rng.randint(size // 8, size // 3)
        pygame.draw.circle(surf, col, (rng.randint(0, size), rng.randint(0, size)), r)
    return surf


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Music · UI Mockup")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()

        def font(size, bold=False):
            return pygame.font.SysFont("helveticaneue,helvetica,arial,dejavusans", size, bold=bold)

        self.f_title = font(30, True)
        self.f_sub = font(15)
        self.f_card = font(16, True)
        self.f_small = font(13)
        self.f_nav = font(15)
        self.f_nav_head = font(13, True)

        self.arts = [make_art(a[2], a[3], seed=i + 1) for i, a in enumerate(ALBUMS)]
        self.thumbs = [pygame.transform.smoothscale(s, (56, 56)) for s in self.arts]

        self.nav = "Listen Now"
        self.scroll = 0
        self.g = 0            # global track index: album * 8 + track
        self.elapsed = 0.0
        self.playing = False
        self.buttons = []     # (rect, callback) registered each frame
        self.content_rect = pygame.Rect(SIDEBAR_W, 0, WIDTH - SIDEBAR_W, HEIGHT - PLAYER_H)
        self.max_scroll = 0

    # ----- playback -------------------------------------------------------
    @property
    def album(self):
        return self.g // TRACKS_PER_ALBUM

    @property
    def track(self):
        return self.g % TRACKS_PER_ALBUM

    @property
    def length(self):
        return track_length(self.album, self.track)

    def play_index(self, g):
        self.g = g % (len(ALBUMS) * TRACKS_PER_ALBUM)
        self.elapsed = 0.0
        self.playing = True

    def toggle(self):
        self.playing = not self.playing

    def next_track(self):
        self.play_index(self.g + 1)

    def prev_track(self):
        if self.elapsed > 3:
            self.elapsed = 0.0
        else:
            self.play_index(self.g - 1)

    def update(self, dt):
        if self.playing:
            self.elapsed += dt
            if self.elapsed >= self.length:
                self.next_track()

    # ----- events ---------------------------------------------------------
    def handle_event(self, event):
        if event.type == pygame.QUIT:
            return False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return False
            if event.key == pygame.K_SPACE:
                self.toggle()
            elif event.key == pygame.K_RIGHT:
                self.next_track()
            elif event.key == pygame.K_LEFT:
                self.prev_track()
        if event.type == pygame.MOUSEWHEEL and self.content_rect.collidepoint(pygame.mouse.get_pos()):
            self.scroll = min(max(0, self.scroll - event.y * 40), self.max_scroll)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, fn in reversed(self.buttons):
                if rect.collidepoint(event.pos):
                    fn()
                    break
        return True

    def select_nav(self, label):
        self.nav = label
        self.scroll = 0

    # ----- drawing --------------------------------------------------------
    def draw(self):
        self.buttons = []
        self.screen.fill(BG)
        self.draw_sidebar()
        self.draw_content()
        self.draw_player()
        pygame.display.flip()

    def draw_sidebar(self):
        pygame.draw.rect(self.screen, SIDEBAR, (0, 0, SIDEBAR_W, HEIGHT - PLAYER_H))
        pygame.draw.line(self.screen, LINE, (SIDEBAR_W - 1, 0), (SIDEBAR_W - 1, HEIGHT - PLAYER_H))
        mouse = pygame.mouse.get_pos()

        # logo: note glyph in accent colour
        lx, ly = 28, 34
        pygame.draw.circle(self.screen, ACCENT, (lx + 8, ly + 22), 9)
        pygame.draw.rect(self.screen, ACCENT, (lx + 14, ly, 3, 26))
        pygame.draw.polygon(self.screen, ACCENT, [(lx + 17, ly), (lx + 30, ly + 6), (lx + 17, ly + 12)])
        logo = self.f_title.render("Music", True, TEXT)
        self.screen.blit(logo, (lx + 42, ly - 2))

        y = 92
        for header, items in NAV_GROUPS:
            if header:
                y += 14
                self.screen.blit(self.f_nav_head.render(header.upper(), True, DIM), (24, y))
                y += 26
            for label in items:
                rect = pygame.Rect(12, y, SIDEBAR_W - 24, 36)
                selected = label == self.nav
                if selected:
                    pygame.draw.rect(self.screen, SELECTED, rect, border_radius=8)
                elif rect.collidepoint(mouse):
                    pygame.draw.rect(self.screen, HOVER, rect, border_radius=8)
                color = ACCENT if selected else TEXT
                self.screen.blit(self.f_nav.render(label, True, color), (rect.x + 14, rect.y + 9))
                self.buttons.append((rect, lambda l=label: self.select_nav(l)))
                y += 38
            y += 12

    def draw_content(self):
        clip = self.content_rect
        self.screen.set_clip(clip)
        x0, y0 = clip.x + 36, clip.y + 36
        self.screen.blit(self.f_title.render(self.nav, True, TEXT), (x0, y0 - self.scroll))
        self.screen.blit(self.f_sub.render(SUBTITLES[self.nav], True, SUB), (x0 + 2, y0 + 40 - self.scroll))

        if self.nav == "Songs":
            self.max_scroll = self.draw_songs(x0, y0 + 96)
        else:
            self.max_scroll = self.draw_grid(x0, y0 + 96)
        self.screen.set_clip(None)

        # simple scrollbar hint
        if self.max_scroll > 0:
            total = self.content_rect.height
            bar_h = max(40, total * total // (total + self.max_scroll))
            bar_y = 8 + (total - bar_h - 16) * self.scroll // self.max_scroll
            pygame.draw.rect(self.screen, DIM, (WIDTH - 10, bar_y, 4, bar_h), border_radius=2)

    def draw_grid(self, x0, top):
        cols = max(1, (self.content_rect.width - 72) // (CARD + GAP))
        mouse = pygame.mouse.get_pos()
        # Repeat the album list so the grid fills out in the mockup
        items = ALBUMS * 2
        for i, (title, artist, _, _) in enumerate(items):
            col, row = i % cols, i // cols
            x = x0 + col * (CARD + GAP)
            y = top + row * (CARD + 64) - self.scroll
            album_idx = i % len(ALBUMS)
            card = pygame.Rect(x, y, CARD, CARD)
            if card.bottom > 0 and card.top < HEIGHT - PLAYER_H:
                hovered = card.collidepoint(mouse)
                self.screen.blit(self.arts[album_idx], card)
                if hovered:
                    pygame.draw.rect(self.screen, TEXT, card, 2, border_radius=6)
                self.screen.blit(self.f_card.render(title, True, TEXT), (x, y + CARD + 10))
                self.screen.blit(self.f_small.render(artist, True, SUB), (x, y + CARD + 32))
                self.buttons.append((card, lambda a=album_idx: self.play_index(a * TRACKS_PER_ALBUM)))
        rows = math.ceil(len(items) / cols)
        content_h = rows * (CARD + 64) + 110
        return max(0, content_h - self.content_rect.height)

    def draw_songs(self, x0, top):
        mouse = pygame.mouse.get_pos()
        row_h = 52
        width = self.content_rect.width - 72
        for a in range(len(ALBUMS)):
            for t in range(TRACKS_PER_ALBUM):
                i = a * TRACKS_PER_ALBUM + t
                y = top + i * row_h - self.scroll
                rect = pygame.Rect(x0 - 12, y, width, row_h)
                if rect.bottom < 0 or rect.top > HEIGHT - PLAYER_H:
                    continue
                playing_here = i == self.g
                if rect.collidepoint(mouse):
                    pygame.draw.rect(self.screen, HOVER, rect, border_radius=8)
                num_color = ACCENT if playing_here else SUB
                self.screen.blit(self.f_small.render(f"{t + 1:02d}", True, num_color), (x0, y + 18))
                name_color = ACCENT if playing_here else TEXT
                self.screen.blit(self.f_card.render(SONG_NAMES[(a * 3 + t) % len(SONG_NAMES)], True, name_color),
                                 (x0 + 50, y + 8))
                album_title = ALBUMS[a][0]
                self.screen.blit(self.f_small.render(album_title, True, SUB), (x0 + 50, y + 30))
                mins, secs = divmod(track_length(a, t), 60)
                dur = self.f_small.render(f"{mins}:{secs:02d}", True, SUB)
                self.screen.blit(dur, (x0 + width - dur.get_width() - 24, y + 18))
                self.buttons.append((rect, lambda idx=i: self.play_index(idx)))
        content_h = len(ALBUMS) * TRACKS_PER_ALBUM * row_h + 110
        return max(0, content_h - self.content_rect.height)

    def draw_player(self):
        bar_y = HEIGHT - PLAYER_H
        pygame.draw.rect(self.screen, SIDEBAR, (0, bar_y, WIDTH, PLAYER_H))
        pygame.draw.line(self.screen, LINE, (0, bar_y), (WIDTH, bar_y))
        mouse = pygame.mouse.get_pos()

        # now-playing info (left)
        self.screen.blit(self.thumbs[self.album], (20, bar_y + 22))
        title = SONG_NAMES[(self.album * 3 + self.track) % len(SONG_NAMES)]
        self.screen.blit(self.f_card.render(title, True, TEXT), (88, bar_y + 26))
        self.screen.blit(self.f_small.render(
            f"{ALBUMS[self.album][1]} — {ALBUMS[self.album][0]}", True, SUB), (88, bar_y + 50))

        # transport controls (centre)
        cx, cy = WIDTH // 2, bar_y + 34
        self.draw_transport(cx, cy, mouse)

        # progress bar
        pw = 480
        px = cx - pw // 2
        py = bar_y + 78
        frac = min(1.0, self.elapsed / self.length)
        pygame.draw.rect(self.screen, LINE, (px, py, pw, 4), border_radius=2)
        pygame.draw.rect(self.screen, TEXT, (px, py, int(pw * frac), 4), border_radius=2)
        pygame.draw.circle(self.screen, TEXT, (px + int(pw * frac), py + 2), 5)
        seek_rect = pygame.Rect(px, py - 8, pw, 20)
        self.buttons.append((seek_rect, self.seek_from_click))
        self.screen.blit(self.f_small.render(self.fmt(self.elapsed), True, SUB), (px - 52, py - 8))
        rem = self.length - self.elapsed
        self.screen.blit(self.f_small.render("-" + self.fmt(rem), True, SUB), (px + pw + 12, py - 8))

    def draw_transport(self, cx, cy, mouse):
        def hit(rect, fn):
            if rect.collidepoint(mouse):
                pygame.draw.circle(self.screen, HOVER, rect.center, rect.width // 2)
            self.buttons.append((rect, fn))

        # previous
        r = pygame.Rect(cx - 90, cy - 16, 32, 32)
        hit(r, self.prev_track)
        pygame.draw.polygon(self.screen, TEXT, [(r.right - 4, r.top + 8), (r.right - 4, r.bottom - 8), (r.centerx - 2, r.centery)])
        pygame.draw.polygon(self.screen, TEXT, [(r.centerx - 2, r.top + 8), (r.centerx - 2, r.bottom - 8), (r.left + 2, r.centery)])
        # play / pause
        r = pygame.Rect(cx - 24, cy - 24, 48, 48)
        hit(r, self.toggle)
        pygame.draw.circle(self.screen, TEXT, r.center, 24)
        if self.playing:
            pygame.draw.rect(self.screen, BG, (r.centerx - 7, r.centery - 9, 5, 18), border_radius=2)
            pygame.draw.rect(self.screen, BG, (r.centerx + 2, r.centery - 9, 5, 18), border_radius=2)
        else:
            pygame.draw.polygon(self.screen, BG, [(r.centerx - 5, r.centery - 10), (r.centerx - 5, r.centery + 10),
                                                  (r.centerx + 11, r.centery)])
        # next
        r = pygame.Rect(cx + 58, cy - 16, 32, 32)
        hit(r, self.next_track)
        pygame.draw.polygon(self.screen, TEXT, [(r.left + 6, r.top + 8), (r.left + 6, r.bottom - 8), (r.right - 8, r.centery)])
        pygame.draw.polygon(self.screen, TEXT, [(r.centerx + 2, r.top + 8), (r.centerx + 2, r.bottom - 8), (r.right + 2, r.centery)])

    def seek_from_click(self):
        mx = pygame.mouse.get_pos()[0]
        cx = WIDTH // 2
        px = cx - 240
        frac = min(1.0, max(0.0, (mx - px) / 480))
        self.elapsed = frac * self.length

    @staticmethod
    def fmt(seconds):
        m, s = divmod(int(seconds), 60)
        return f"{m}:{s:02d}"

    # ----- main loop ------------------------------------------------------
    def run(self):
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                if not self.handle_event(event):
                    running = False
            self.update(dt)
            self.draw()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    App().run()
