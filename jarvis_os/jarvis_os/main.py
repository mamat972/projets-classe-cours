"""
J.A.R.V.I.S. OS - UI-only prototype (pygame)
Inspired by agentic assistant shells like Hermes and OpenClaw.
No backend: every response and agent action is simulated locally.
"""
import math
import random
import datetime
import collections
import sys

import pygame

W, H = 1280, 760
FPS = 60

# Palette
BG = (4, 9, 14)
PANEL = (9, 20, 30)
PANEL_EDGE = (16, 70, 90)
CYAN = (0, 229, 255)
CYAN_DIM = (0, 110, 130)
TEXT = (185, 238, 250)
GREY = (80, 112, 124)
AMBER = (255, 176, 0)
GREEN = (90, 255, 160)
RED = (255, 80, 100)

AGENT_STATUS_COLOR = {"idle": GREY, "busy": AMBER, "done": GREEN, "alert": RED}

HELP_TEXT = [
    "Commands:",
    "  help                  show this list",
    "  status                system summary",
    "  agents                list agents",
    "  task <agent> <goal>   assign a goal to an agent (simulated)",
    "  scan                  run a simulated security sweep",
    "  time                  current time",
    "  clear                 clear the log",
    "  exit                  shut down",
    "Anything else gets a canned reply (no backend connected).",
]

CANNED = {
    ("hello", "hi", "hey"): "Good to see you. All systems are nominal. What do you need?",
    ("who are you", "what are you"): "I am J.A.R.V.I.S., an agentic operating shell. This build is UI-only, so my replies are simulated.",
    ("thanks", "thank you"): "Always a pleasure.",
}


def load_font(size, bold=False):
    return pygame.font.SysFont("consolas,menlo,dejavusansmono,couriernew", size, bold=bold)


def wrap_text(text, font, max_width):
    words, lines, line = text.split(" "), [], ""
    for w in words:
        test = (line + " " + w).strip()
        if font.size(test)[0] <= max_width:
            line = test
        else:
            if line:
                lines.append(line)
            line = w
    if line:
        lines.append(line)
    return lines or [""]


class Agent:
    def __init__(self, name, role):
        self.name = name
        self.role = role
        self.status = "idle"
        self.progress = 0.0
        self.goal = "standing by"

    def assign(self, goal):
        self.goal = goal
        self.status = "busy"
        self.progress = 0.0

    def update(self):
        if self.status == "busy":
            self.progress += random.uniform(0.2, 0.9)
            if self.progress >= 100:
                self.progress = 100
                self.status = "done"
                self.goal = f"completed: {self.goal}"


class Message:
    def __init__(self, sender, text, color, animate=False):
        self.sender = sender
        self.text = text
        self.color = color
        self.shown = 0 if animate else len(text)


class JarvisOS:
    def __init__(self):
        pygame.init()
        pygame.key.start_text_input()
        self.screen = pygame.display.set_mode((W, H))
        pygame.display.set_caption("J.A.R.V.I.S. OS")
        self.clock = pygame.time.Clock()

        self.f_small = load_font(13)
        self.f_body = load_font(15)
        self.f_title = load_font(22, bold=True)
        self.f_big = load_font(40, bold=True)
        self.f_label = load_font(12, bold=True)

        self.t = 0.0
        self.boot_lines = [
            "BIOS ............ OK",
            "NEURAL CORE ..... ONLINE",
            "AGENT BUS ....... 4 AGENTS REGISTERED",
            "MEMORY LAYER .... MOUNTED (simulated)",
            "SENSOR MESH ..... CALIBRATED",
            "WELCOME, SIR.",
        ]
        self.boot_start = None
        self.booted = False

        self.agents = [
            Agent("HERMES", "Research and synthesis"),
            Agent("OPENCLAW", "Browser and desktop automation"),
            Agent("SENTINEL", "Security and monitoring"),
            Agent("FORGE", "Code and build tasks"),
        ]

        self.cpu = collections.deque([30.0] * 80, maxlen=80)
        self.mem = collections.deque([48.0] * 80, maxlen=80)
        self.net = collections.deque([20.0] * 80, maxlen=80)

        self.log = []
        self.input_text = ""
        self.history = []
        self.hist_idx = None
        self.running = True
        self.cursor_on = True
        self.cursor_timer = 0.0

        self.add_msg("SYSTEM", "Session started. Type 'help' for commands.", CYAN)

    # ---------- helpers ----------
    def add_msg(self, sender, text, color=TEXT, animate=False):
        self.log.append(Message(sender, text, color, animate))
        if len(self.log) > 200:
            self.log = self.log[-200:]

    def panel(self, rect, title=None):
        pygame.draw.rect(self.screen, PANEL, rect, border_radius=6)
        pygame.draw.rect(self.screen, PANEL_EDGE, rect, 1, border_radius=6)
        # corner accents
        x, y, w, h = rect
        for cx, cy, dx, dy in [(x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)]:
            pygame.draw.line(self.screen, CYAN, (cx, cy), (cx + 14 * dx, cy), 2)
            pygame.draw.line(self.screen, CYAN, (cx, cy), (cx, cy + 14 * dy), 2)
        if title:
            self.text(title, self.f_label, CYAN, x + 12, y + 8)

    def text(self, s, font, color, x, y):
        surf = font.render(s, True, color)
        self.screen.blit(surf, (x, y))
        return surf.get_height()

    # ---------- command handling ----------
    def handle_command(self, raw):
        raw = raw.strip()
        if not raw:
            return
        self.history.append(raw)
        self.hist_idx = None
        self.add_msg("YOU", raw, AMBER)
        cmd, _, rest = raw.partition(" ")
        cmd = cmd.lower()

        if cmd == "help":
            for line in HELP_TEXT:
                self.add_msg("SYSTEM", line, GREY)
        elif cmd == "status":
            self.add_msg("SYSTEM",
                         f"CPU {self.cpu[-1]:.0f}%  MEM {self.mem[-1]:.0f}%  NET {self.net[-1]:.0f}%  "
                         f"Agents busy: {sum(a.status == 'busy' for a in self.agents)}", CYAN)
        elif cmd == "agents":
            for a in self.agents:
                self.add_msg("SYSTEM", f"{a.name:<9} {a.status:<5} {a.goal}", AGENT_STATUS_COLOR[a.status])
        elif cmd == "task":
            agent_name, _, goal = rest.partition(" ")
            agent = next((a for a in self.agents if a.name.lower() == agent_name.lower()), None)
            if not agent or not goal:
                self.add_msg("SYSTEM", "Usage: task <hermes|openclaw|sentinel|forge> <goal>", RED)
            else:
                agent.assign(goal)
                self.add_msg("JARVIS", f"{agent.name} is on it: {goal}", CYAN, animate=True)
        elif cmd == "scan":
            sentinel = self.agents[2]
            sentinel.assign("security sweep")
            self.add_msg("JARVIS", "Launching security sweep. Sentinel reports progress in the agent panel.", CYAN, animate=True)
        elif cmd == "time":
            self.add_msg("JARVIS", datetime.datetime.now().strftime("It is %H:%M:%S on %A, %d %B %Y."), CYAN, animate=True)
        elif cmd == "clear":
            self.log.clear()
        elif cmd in ("exit", "quit", "shutdown"):
            self.add_msg("JARVIS", "Shutting down. Goodbye, sir.", CYAN, animate=True)
            self.running = False
        else:
            self.canned_reply(raw)

    def canned_reply(self, raw):
        low = raw.lower()
        for keys, reply in CANNED.items():
            if any(k in low for k in keys):
                self.add_msg("JARVIS", reply, CYAN, animate=True)
                return
        self.add_msg("JARVIS",
                     "Noted. Routing to HERMES for analysis. (Demo mode: no backend is connected, so nothing ran.)",
                     CYAN, animate=True)

    # ---------- update ----------
    def update(self, dt):
        self.t += dt
        self.cursor_timer += dt
        if self.cursor_timer > 0.5:
            self.cursor_on = not self.cursor_on
            self.cursor_timer = 0

        if self.boot_start is None:
            self.boot_start = self.t
        if not self.booted and self.t - self.boot_start > 3.0:
            self.booted = True

        # stats random walk
        def walk(dq, lo, hi, step):
            v = dq[-1] + random.uniform(-step, step)
            dq.append(max(lo, min(hi, v)))
        walk(self.cpu, 5, 95, 6)
        walk(self.mem, 30, 85, 1.5)
        walk(self.net, 0, 100, 10)

        for a in self.agents:
            a.update()

        # typing reveal for the newest animated message
        for m in self.log[-1:]:
            if m.shown < len(m.text):
                m.shown = min(len(m.text), m.shown + 2)

    # ---------- drawing ----------
    def draw_boot(self):
        self.screen.fill(BG)
        elapsed = self.t - self.boot_start
        shown = min(len(self.boot_lines), int(elapsed / 0.45))
        y = 220
        for i in range(shown):
            color = GREEN if "OK" in self.boot_lines[i] or "ONLINE" in self.boot_lines[i] else TEXT
            self.text(self.boot_lines[i], self.f_body, color, 200, y)
            y += 28
        if shown >= len(self.boot_lines):
            self.text("J.A.R.V.I.S. OS", self.f_big, CYAN, 200, 120)
        # progress bar
        pct = min(1.0, elapsed / 3.0)
        pygame.draw.rect(self.screen, PANEL_EDGE, (200, 520, 880, 8), 1)
        pygame.draw.rect(self.screen, CYAN, (200, 520, int(880 * pct), 8))

    def draw_header(self):
        pygame.draw.rect(self.screen, PANEL, (0, 0, W, 48))
        pygame.draw.line(self.screen, PANEL_EDGE, (0, 48), (W, 48))
        self.text("J.A.R.V.I.S. OS", self.f_title, CYAN, 20, 12)
        self.text("v0.1  UI PROTOTYPE", self.f_small, GREY, 240, 19)
        now = datetime.datetime.now().strftime("%H:%M:%S")
        s = self.f_title.render(now, True, TEXT)
        self.screen.blit(s, (W - s.get_width() - 20, 12))

    def draw_sparkline(self, dq, x, y, w, h, color):
        pygame.draw.rect(self.screen, (6, 16, 24), (x, y, w, h))
        pts = []
        for i, v in enumerate(dq):
            px = x + i * w / (len(dq) - 1)
            py = y + h - (v / 100) * h
            pts.append((px, py))
        if len(pts) > 1:
            pygame.draw.lines(self.screen, color, False, pts, 2)

    def draw_left(self):
        rect = (20, 62, 260, 398)
        self.panel(rect, "SYSTEM")
        y = 92
        for label, dq, color in [("CPU", self.cpu, CYAN), ("MEM", self.mem, GREEN), ("NET", self.net, AMBER)]:
            self.text(f"{label}  {dq[-1]:5.1f}%", self.f_body, color, 34, y)
            self.draw_sparkline(dq, 34, y + 24, 232, 50, color)
            y += 98
        uptime = int(self.t)
        self.text(f"UPTIME  {uptime // 60:02d}:{uptime % 60:02d}", self.f_small, GREY, 34, 400)
        self.text("SENSORS  12 ACTIVE", self.f_small, GREY, 34, 422)

    def draw_orb(self, cx, cy):
        t = self.t
        color = AMBER if any(a.status == "busy" for a in self.agents) else CYAN
        pulse = 1 + 0.04 * math.sin(t * 2.2)

        # soft glow
        glow = pygame.Surface((400, 400), pygame.SRCALPHA)
        for r in range(150, 0, -10):
            a = int(40 * (1 - r / 150))
            pygame.draw.circle(glow, (*color, a), (200, 200), int(r * pulse))
        self.screen.blit(glow, (cx - 200, cy - 200))

        # tick ring
        R = 118
        for k in range(48):
            ang = math.radians(k * 7.5 + t * 8)
            r1 = R if k % 4 else R - 8
            p1 = (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)
            p2 = (cx + math.cos(ang) * (R + 6), cy + math.sin(ang) * (R + 6))
            pygame.draw.line(self.screen, color, p1, p2, 1)

        # rotating arcs
        for i, speed in enumerate([0.9, -0.6, 1.4]):
            r = 98 - i * 22
            rect = pygame.Rect(cx - r, cy - r, 2 * r, 2 * r)
            start = t * speed + i * 2.1
            pygame.draw.arc(self.screen, color, rect, start, start + 1.4, 3)
            pygame.draw.arc(self.screen, CYAN_DIM, rect, start + 2.4, start + 2.9, 2)

        # core
        pygame.draw.circle(self.screen, CYAN_DIM, (cx, cy), int(34 * pulse))
        pygame.draw.circle(self.screen, color, (cx, cy), int(20 * pulse))
        pygame.draw.circle(self.screen, (230, 255, 255), (cx, cy), 6)

    def draw_center(self):
        rect = (300, 62, 680, 398)
        self.panel(rect, "CORE")
        cx, cy = 640, 252
        self.draw_orb(cx, cy)
        busy = sum(a.status == "busy" for a in self.agents)
        state = f"{busy} AGENT{'S' if busy != 1 else ''} WORKING" if busy else "LISTENING"
        label = self.f_title.render(state, True, AMBER if busy else CYAN)
        self.screen.blit(label, (cx - label.get_width() // 2, 390))
        hint = "Type a command below. 'help' lists them."
        h = self.f_small.render(hint, True, GREY)
        self.screen.blit(h, (cx - h.get_width() // 2, 422))

    def draw_right(self):
        rect = (1000, 62, 260, 398)
        self.panel(rect, "AGENTS")
        y = 92
        for a in self.agents:
            color = AGENT_STATUS_COLOR[a.status]
            pygame.draw.rect(self.screen, (6, 16, 24), (1014, y, 232, 84), border_radius=4)
            self.text(a.name, self.f_body, CYAN, 1024, y + 6)
            self.text(a.status.upper(), self.f_label, color, 1170, y + 8)
            self.text(a.role, self.f_small, GREY, 1024, y + 26)
            goal = wrap_text(a.goal, self.f_small, 210)[0]
            self.text(goal, self.f_small, TEXT, 1024, y + 44)
            pygame.draw.rect(self.screen, PANEL_EDGE, (1024, y + 66, 210, 6), 1)
            pygame.draw.rect(self.screen, color, (1024, y + 66, int(210 * a.progress / 100), 6))
            y += 94

    def draw_chat(self):
        rect = (20, 472, 1240, 268)
        self.panel(rect, "LOG")
        max_w = 1240 - 40
        line_h = 19
        # build wrapped lines from the newest messages backwards
        lines = []
        for m in self.log:
            visible = m.text[:m.shown]
            prefix = f"[{m.sender}] "
            wrapped = wrap_text(prefix + visible, self.f_body, max_w)
            for ln in wrapped:
                lines.append((ln, m.color))
        top_limit = 500
        bottom = 706
        max_lines = (bottom - 490) // line_h
        view = lines[-max_lines:]
        y = 492
        for ln, color in view:
            self.text(ln, self.f_body, color, 34, y)
            y += line_h

        # input line
        pygame.draw.line(self.screen, PANEL_EDGE, (34, 712), (1246, 712))
        prompt = "> " + self.input_text
        self.text(prompt, self.f_body, TEXT, 34, 718)
        if self.cursor_on:
            w = self.f_body.size(prompt)[0]
            pygame.draw.rect(self.screen, CYAN, (34 + w + 2, 718, 9, 16))

    def draw(self):
        self.screen.fill(BG)
        if not self.booted:
            self.draw_boot()
        else:
            self.draw_header()
            self.draw_left()
            self.draw_center()
            self.draw_right()
            self.draw_chat()
        pygame.display.flip()

    # ---------- input ----------
    def on_key(self, event):
        if event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
            if self.booted:
                self.handle_command(self.input_text)
                self.input_text = ""
        elif event.key == pygame.K_BACKSPACE:
            self.input_text = self.input_text[:-1]
        elif event.key == pygame.K_ESCAPE:
            self.running = False
        elif event.key == pygame.K_UP and self.history:
            self.hist_idx = len(self.history) - 1 if self.hist_idx is None else max(0, self.hist_idx - 1)
            self.input_text = self.history[self.hist_idx]
        elif event.key == pygame.K_DOWN and self.hist_idx is not None:
            self.hist_idx = min(len(self.history) - 1, self.hist_idx + 1)
            self.input_text = self.history[self.hist_idx]

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if self.booted or event.key == pygame.K_ESCAPE:
                        self.on_key(event)
                elif event.type == pygame.TEXTINPUT and self.booted:
                    if len(self.input_text) < 200:
                        self.input_text += event.text
            self.update(dt)
            self.draw()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    JarvisOS().run()
