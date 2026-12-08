import pygame, time, random

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Ox Alpha Chatbot")
font = pygame.font.SysFont("consolas", 20)
clock = pygame.time.Clock()

# fake chatbot responses
def get_reply(msg):
    return f"You said: {msg}... and I'm Ox Alpha, typing this like CSS."

def wrap_text(text, font, max_width):
    words, lines, line = text.split(" "), [], ""
    for w in words:
        test = line + w + " "
        if font.size(test)[0] < max_width:
            line = test
        else:
            lines.append(line)
            line = w + " "
    lines.append(line)
    return lines

history = []        # finished messages: (text, is_user)
typing = None       # dict for message being typed
input_text = ""

running = True
while running:
    dt = clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN and input_text:
                history.append((input_text, True))
                reply = get_reply(input_text)
                typing = {"text": reply, "shown": 0, "timer": 0}
                input_text = ""
            elif event.key == pygame.K_BACKSPACE:
                input_text = input_text[:-1]
            elif event.unicode:
                input_text += event.unicode

    # --- typewriter effect (the "CSS animation") ---
    if typing:
        typing["timer"] += dt
        if typing["timer"] > 30:          # ms per character
            typing["timer"] = 0
            typing["shown"] += 1
            if typing["shown"] >= len(typing["text"]):
                history.append((typing["text"], False))
                typing = None

    # --- draw ---
    screen.fill((25, 25, 25))
    y = 20

    for text, is_user in history:
        color = (100, 200, 255) if is_user else (230, 230, 230)
        for ln in wrap_text(("You: " if is_user else "Bot: ") + text, font, 760):
            screen.blit(font.render(ln, True, color), (20, y))
            y += 26

    if typing:
        visible = typing["text"][:typing["shown"]]
        cursor = "_" if (pygame.time.get_ticks() // 400) % 2 else " "
        for ln in wrap_text("Bot: " + visible + cursor, font, 760):
            screen.blit(font.render(ln, True, (230, 230, 230)), (20, y))
            y += 26

    pygame.draw.rect(screen, (60, 60, 60), (20, 550, 760, 30), 1)
    screen.blit(font.render(input_text + "|", True, (255, 255, 255)), (25, 555))
    pygame.display.flip()

pygame.quit()
