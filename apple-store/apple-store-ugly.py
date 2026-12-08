import pygame, random, sys

pygame.init()
W, H = 1000, 700
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Apple Store (ugly edition)")
clock = pygame.time.Clock()

def font(size, bold=False, italic=False):
    return pygame.font.SysFont("timesnewroman,times,serif", size, bold, italic)

F_TEXT, F_H1, F_H2 = font(18), font(36, True), font(26, True)
F_LINK = font(18)
F_SMALL = font(14, italic=True)

WHITE, BLACK, BLUE, PURPLE = (255, 255, 255), (0, 0, 0), (0, 0, 238), (85, 26, 139)
GRAY, DARK, LIGHT = (192, 192, 192), (96, 96, 96), (240, 240, 240)

# ---------- DATA (mock catalog, no backend) ----------
CATALOG = {
    "iPhone":     [("iPhone 17", 899), ("iPhone 17 Pro", 1199), ("iPhone Air", 999)],
    "Mac":        [("MacBook Air 13", 1099), ("MacBook Pro 14", 1699), ("iMac 24", 1299), ("Mac mini", 599)],
    "iPad":       [("iPad", 349), ("iPad Air", 599), ("iPad Pro 13", 1299), ("iPad mini", 499)],
    "Watch":      [("Apple Watch SE", 249), ("Apple Watch Series 11", 399), ("Apple Watch Ultra 3", 799)],
    "AirPods":    [("AirPods 4", 129), ("AirPods Pro 3", 249), ("AirPods Max", 549)],
    "TV & Home":  [("Apple TV 4K", 129), ("HomePod mini", 99), ("HomePod", 299)],
    "Vision":     [("Apple Vision Pro", 3499)],
    "Accessories":[("AirTag", 29), ("MagSafe Charger", 39), ("Magic Keyboard", 99), ("Apple Pencil Pro", 129)],
}

# ---------- STATE ----------
cart = []            # list of (category, name, price)
page, current_cat = "home", None
scroll, content_h = 0, 0
message = ""
clickables = []      # rebuilt each frame: (rect, action)

# ---------- LOGIC ----------
def random_basket():
    """One random item per category -> full Apple ecosystem."""
    return [(cat, *random.choice(items)) for cat, items in CATALOG.items()]

def do_random():
    global cart, message, page, scroll
    cart = random_basket()
    message = "Random ecosystem basket generated: 1 item from each category."
    page, scroll = "cart", 0

def goto(p, cat=None):
    global page, current_cat, scroll, message
    page, current_cat, scroll, message = p, cat, 0, ""

def add(item):
    global message
    cart.append(item)
    message = f"Added {item[1]} to cart."

def remove(i):
    cart.pop(i)

def clear():
    global cart
    cart = []

def checkout():
    global message
    message = "Checkout not implemented. There is no backend."

# ---------- HTML-LIKE WIDGETS ----------
def txt(s, x, y, f=F_TEXT, color=BLACK):
    surf = f.render(s, True, color)
    screen.blit(surf, (x, y))
    return surf.get_width(), surf.get_height()

def link(s, x, y, action, f=F_LINK):
    mx, my = pygame.mouse.get_pos()
    w, h = f.size(s)
    rect = pygame.Rect(x, y, w, h)
    color = PURPLE if rect.collidepoint(mx, my) else BLUE
    txt(s, x, y, f, color)
    pygame.draw.line(screen, color, (x, y + h - 1), (x + w, y + h - 1))
    clickables.append((rect, action))
    return w, h

def button(s, x, y, action):
    w, h = F_TEXT.size(s)
    rect = pygame.Rect(x, y, w + 16, h + 8)
    mx, my = pygame.mouse.get_pos()
    down = rect.collidepoint(mx, my) and pygame.mouse.get_pressed()[0]
    pygame.draw.rect(screen, GRAY, rect)
    tl, br = (DARK, WHITE) if down else (WHITE, DARK)
    pygame.draw.line(screen, tl, rect.topleft, rect.topright, 2)
    pygame.draw.line(screen, tl, rect.topleft, rect.bottomleft, 2)
    pygame.draw.line(screen, br, rect.bottomleft, rect.bottomright, 2)
    pygame.draw.line(screen, br, rect.topright, rect.bottomright, 2)
    txt(s, rect.x + 8 + down, rect.y + 4 + down)
    clickables.append((rect, action))
    return rect.w, rect.h

def hr(y):
    pygame.draw.line(screen, DARK, (10, y), (W - 30, y), 1)
    pygame.draw.line(screen, WHITE, (10, y + 1), (W - 30, y + 1), 1)
    return y + 12

def table_row(cells, xs, y, heights=28, bold=False):
    f = font(18, bold)
    pygame.draw.rect(screen, BLACK, (xs[0], y, xs[-1] - xs[0], heights), 1)
    for i, c in enumerate(cells):
        pygame.draw.line(screen, BLACK, (xs[i], y), (xs[i], y + heights))
        if c is not None:
            txt(c, xs[i] + 6, y + 4, f)
    pygame.draw.line(screen, BLACK, (xs[-1], y), (xs[-1], y + heights))

# ---------- PAGES ----------
def header(y):
    txt("Apple Store", 10, y, F_H1)
    txt("(unofficial, unstyled, unapologetic)", 270, y + 18, F_SMALL)
    y += 50
    x = 10
    items = [("Home", lambda: goto("home"))]
    items += [(c, (lambda c=c: goto("cat", c))) for c in CATALOG]
    items += [(f"Cart({len(cart)})", lambda: goto("cart"))]
    for label, act in items:
        w, _ = link(label, x, y, act)
        x += w
        txt(" | ", x, y)
        x += F_TEXT.size(" | ")[0]
        if x > W - 150:
            x, y = 10, y + 24
    return hr(y + 28)

def page_home(y):
    txt("Welcome to the Apple Store", 10, y, F_H2); y += 40
    txt("Buy things. Click blue words. That's the whole UI.", 10, y); y += 30
    txt("Don't know what to pick? Let Python decide:", 10, y); y += 30
    button("Build random full-ecosystem basket", 10, y, do_random); y += 50
    y = hr(y)
    txt("Categories:", 10, y, font(20, True)); y += 30
    for cat, items in CATALOG.items():
        txt("\u2022", 20, y)
        w, _ = link(cat, 40, y, lambda c=cat: goto("cat", c))
        txt(f"  ({len(items)} products)", 40 + w, y, F_SMALL)
        y += 26
    return y

def page_cat(y):
    txt(current_cat, 10, y, F_H2); y += 44
    xs = [10, 400, 560, 780]
    table_row(["Product", "Price", ""], xs, y, bold=True); y += 28
    for it in CATALOG[current_cat]:
        table_row([it[0], f"${it[1]}", None], xs, y, 36)
        button("Add to cart", xs[2] + 10, y + 4, lambda i=(current_cat, *it): add(i))
        y += 36
    return y + 10

def page_cart(y):
    txt("Your Cart", 10, y, F_H2); y += 44
    if not cart:
        txt("Your cart is empty. Sad.", 10, y); y += 30
    else:
        xs = [10, 160, 480, 600, 780]
        table_row(["Category", "Product", "Price", ""], xs, y, bold=True); y += 28
        for i, (c, n, p) in enumerate(cart):
            table_row([c, n, f"${p}", None], xs, y, 36)
            button("Remove", xs[3] + 10, y + 4, lambda i=i: remove(i))
            y += 36
        y += 10
        txt(f"TOTAL: ${sum(p for _, _, p in cart)}", 10, y, font(24, True)); y += 40
        missing = [c for c in CATALOG if c not in {x[0] for x in cart}]
        if missing:
            txt("Missing from ecosystem: " + ", ".join(missing), 10, y, F_SMALL, (200, 0, 0)); y += 24
        else:
            txt("Full Apple ecosystem achieved.", 10, y, F_SMALL, (0, 120, 0)); y += 24
    bx = 10
    w, _ = button("Random ecosystem basket", bx, y, do_random); bx += w + 10
    w, _ = button("Clear cart", bx, y, clear); bx += w + 10
    button("Checkout", bx, y, checkout)
    return y + 50

def draw():
    global content_h
    clickables.clear()
    screen.fill(WHITE)
    y = 10 - scroll
    y = header(y)
    if message:
        txt(message, 10, y, F_TEXT, (200, 0, 0)); y += 30
    y = {"home": page_home, "cat": page_cat, "cart": page_cart}[page](y)
    y = hr(y)
    txt("Copyright (c) nobody. Best viewed in Netscape Navigator.", 10, y, F_SMALL)
    content_h = y + scroll + 40

# ---------- MAIN LOOP ----------
while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        elif e.type == pygame.MOUSEWHEEL:
            scroll = max(0, min(scroll - e.y * 30, max(0, content_h - H)))
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for rect, action in reversed(clickables):
                if rect.collidepoint(e.pos):
                    action()
                    break
    draw()
    pygame.display.flip()
    clock.tick(60)