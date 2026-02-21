#!/usr/bin/env python3
"""
Snakes and Ladders - A complete graphical board game.
Snakes are drawn in colorful RGB colors, ladders in black and white.
Supports 2-4 players. Press RETURN to roll the dice.
"""

import pygame
import random
import sys
import math

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
BOARD_SIZE = 10
CELL_SIZE = 64
BOARD_PX = BOARD_SIZE * CELL_SIZE          # 640
SIDEBAR_W = 260
WINDOW_W = BOARD_PX + SIDEBAR_W            # 900
WINDOW_H = BOARD_PX                        # 640
FPS = 60

# Colors
WHITE       = (255, 255, 255)
BLACK       = (0, 0, 0)
LIGHT_GRAY  = (220, 220, 220)
DARK_GRAY   = (100, 100, 100)
BG_COLOR    = (245, 240, 230)
SIDEBAR_BG  = (40, 40, 50)
CELL_LIGHT  = (255, 253, 245)
CELL_DARK   = (230, 225, 210)

# Player colors
PLAYER_COLORS = [
    (220, 50, 50),    # Red
    (50, 120, 220),   # Blue
    (40, 180, 60),    # Green
    (230, 170, 30),   # Yellow
]
PLAYER_NAMES = ["Red", "Blue", "Green", "Yellow"]

# Colorful snake palette (RGB colors)
SNAKE_COLORS = [
    ((200, 30, 30),   (255, 80, 80)),     # Red snake
    ((30, 160, 30),   (80, 220, 80)),      # Green snake
    ((30, 80, 200),   (80, 140, 255)),     # Blue snake
    ((180, 50, 180),  (230, 120, 230)),    # Purple snake
    ((220, 130, 20),  (255, 180, 60)),     # Orange snake
    ((20, 170, 170),  (60, 220, 220)),     # Cyan snake
]

# Snakes: head -> tail  (player slides DOWN)
SNAKES = {
    99: 54,
    95: 72,
    92: 51,
    83: 19,
    73: 1,
    64: 36,
    62: 18,
    48: 26,
    46: 5,
    16: 6,
}

# Ladders: bottom -> top  (player climbs UP)
LADDERS = {
    2:  23,
    4:  14,
    8:  30,
    21: 42,
    28: 76,
    36: 57,
    43: 77,
    50: 67,
    65: 86,
    71: 92,
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def cell_to_xy(cell_num):
    """Convert 1-based cell number to (col, row) on a 10x10 board.
    Row 0 is the TOP row (cells 91-100), row 9 is the BOTTOM row (cells 1-10).
    Even rows (from bottom) go left-to-right, odd rows go right-to-left."""
    idx = cell_num - 1
    row_from_bottom = idx // BOARD_SIZE
    col = idx % BOARD_SIZE
    if row_from_bottom % 2 == 1:
        col = BOARD_SIZE - 1 - col
    row = BOARD_SIZE - 1 - row_from_bottom
    return col, row


def cell_center(cell_num):
    """Return the pixel center of a cell on the board."""
    col, row = cell_to_xy(cell_num)
    cx = col * CELL_SIZE + CELL_SIZE // 2
    cy = row * CELL_SIZE + CELL_SIZE // 2
    return cx, cy


def lerp_color(c1, c2, t):
    """Linearly interpolate between two colors."""
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


# ---------------------------------------------------------------------------
# Drawing functions
# ---------------------------------------------------------------------------

def draw_board(surface):
    """Draw the 10x10 board with numbered cells."""
    font = pygame.font.SysFont("arial", 14, bold=True)
    for cell_num in range(1, 101):
        col, row = cell_to_xy(cell_num)
        x = col * CELL_SIZE
        y = row * CELL_SIZE
        color = CELL_LIGHT if (col + row) % 2 == 0 else CELL_DARK
        pygame.draw.rect(surface, color, (x, y, CELL_SIZE, CELL_SIZE))
        pygame.draw.rect(surface, DARK_GRAY, (x, y, CELL_SIZE, CELL_SIZE), 1)
        txt = font.render(str(cell_num), True, DARK_GRAY)
        surface.blit(txt, (x + 3, y + 2))


def draw_snake(surface, head, tail, body_color, highlight_color):
    """Draw a wavy snake from head to tail in colorful RGB colors."""
    hx, hy = cell_center(head)
    tx, ty = cell_center(tail)

    # Build a curved path from head to tail
    points = []
    num_segments = 30
    dx = tx - hx
    dy = ty - hy
    length = math.hypot(dx, dy)
    amplitude = max(12, length * 0.08)

    for i in range(num_segments + 1):
        t = i / num_segments
        bx = hx + dx * t
        by = hy + dy * t
        # Perpendicular offset for waviness
        perp_x = -dy / length if length else 0
        perp_y = dx / length if length else 0
        wave = math.sin(t * math.pi * 4) * amplitude
        px = bx + perp_x * wave
        py = by + perp_y * wave
        points.append((int(px), int(py)))

    # Draw thick body with gradient color
    for i in range(len(points) - 1):
        t = i / max(len(points) - 1, 1)
        color = lerp_color(body_color, highlight_color, abs(math.sin(t * math.pi * 2)))
        pygame.draw.line(surface, color, points[i], points[i + 1], 7)

    # Outline
    if len(points) >= 2:
        pygame.draw.lines(surface, BLACK, False, points, 1)

    # Snake head (circle with eyes)
    pygame.draw.circle(surface, body_color, (hx, hy), 10)
    pygame.draw.circle(surface, BLACK, (hx, hy), 10, 2)
    # Eyes
    pygame.draw.circle(surface, WHITE, (hx - 3, hy - 3), 3)
    pygame.draw.circle(surface, BLACK, (hx - 3, hy - 3), 1)
    pygame.draw.circle(surface, WHITE, (hx + 3, hy - 3), 3)
    pygame.draw.circle(surface, BLACK, (hx + 3, hy - 3), 1)

    # Tail tip
    pygame.draw.circle(surface, highlight_color, (tx, ty), 4)


def draw_ladder(surface, bottom, top):
    """Draw a ladder from bottom to top cell in black and white."""
    bx, by = cell_center(bottom)
    tx, ty = cell_center(top)

    # Offset the two rails
    dx = tx - bx
    dy = ty - by
    length = math.hypot(dx, dy)
    if length == 0:
        return
    perp_x = -dy / length * 10
    perp_y = dx / length * 10

    # Left rail
    lx1, ly1 = bx + perp_x, by + perp_y
    lx2, ly2 = tx + perp_x, ty + perp_y
    # Right rail
    rx1, ry1 = bx - perp_x, by - perp_y
    rx2, ry2 = tx - perp_x, ty - perp_y

    # Draw rails in dark gray / black
    pygame.draw.line(surface, BLACK, (int(lx1), int(ly1)), (int(lx2), int(ly2)), 4)
    pygame.draw.line(surface, BLACK, (int(rx1), int(ry1)), (int(rx2), int(ry2)), 4)

    # Rungs (white with black border)
    num_rungs = max(3, int(length / 35))
    for i in range(1, num_rungs + 1):
        t = i / (num_rungs + 1)
        rlx = lx1 + (lx2 - lx1) * t
        rly = ly1 + (ly2 - ly1) * t
        rrx = rx1 + (rx2 - rx1) * t
        rry = ry1 + (ry2 - ry1) * t
        pygame.draw.line(surface, WHITE, (int(rlx), int(rly)), (int(rrx), int(rry)), 4)
        pygame.draw.line(surface, BLACK, (int(rlx), int(rly)), (int(rrx), int(rry)), 2)


def draw_snakes_and_ladders(surface):
    """Draw all snakes and ladders on the board."""
    # Draw ladders first (behind snakes)
    for bottom, top in LADDERS.items():
        draw_ladder(surface, bottom, top)

    # Draw snakes
    for i, (head, tail) in enumerate(SNAKES.items()):
        colors = SNAKE_COLORS[i % len(SNAKE_COLORS)]
        draw_snake(surface, head, tail, colors[0], colors[1])


def draw_players(surface, positions, num_players):
    """Draw player tokens on the board."""
    for p in range(num_players):
        pos = positions[p]
        if pos < 1:
            continue
        cx, cy = cell_center(pos)

        # Offset tokens so they don't overlap
        offsets = [(-8, -8), (8, -8), (-8, 8), (8, 8)]
        ox, oy = offsets[p]
        px, py = cx + ox, cy + oy

        # Draw token
        pygame.draw.circle(surface, PLAYER_COLORS[p], (px, py), 10)
        pygame.draw.circle(surface, WHITE, (px, py), 10, 2)

        # Player number
        font = pygame.font.SysFont("arial", 12, bold=True)
        txt = font.render(str(p + 1), True, WHITE)
        tr = txt.get_rect(center=(px, py))
        surface.blit(txt, tr)


def draw_dice(surface, x, y, value, rolling=False):
    """Draw a dice face."""
    size = 60
    # Background
    color = LIGHT_GRAY if not rolling else (255, 255, 200)
    pygame.draw.rect(surface, color, (x, y, size, size), border_radius=8)
    pygame.draw.rect(surface, BLACK, (x, y, size, size), 2, border_radius=8)

    if value < 1 or value > 6:
        return

    dot_positions = {
        1: [(0, 0)],
        2: [(-1, -1), (1, 1)],
        3: [(-1, -1), (0, 0), (1, 1)],
        4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
        5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)],
        6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)],
    }

    cx, cy = x + size // 2, y + size // 2
    gap = 14
    for dx, dy in dot_positions[value]:
        pygame.draw.circle(surface, BLACK, (cx + dx * gap, cy + dy * gap), 5)


def draw_sidebar(surface, game_state):
    """Draw the sidebar with game info."""
    sx = BOARD_PX
    pygame.draw.rect(surface, SIDEBAR_BG, (sx, 0, SIDEBAR_W, WINDOW_H))

    font_title = pygame.font.SysFont("arial", 22, bold=True)
    font_normal = pygame.font.SysFont("arial", 16)
    font_small = pygame.font.SysFont("arial", 14)

    # Title
    title = font_title.render("SNAKES & LADDERS", True, WHITE)
    tr = title.get_rect(centerx=sx + SIDEBAR_W // 2, y=15)
    surface.blit(title, tr)

    # Divider
    pygame.draw.line(surface, DARK_GRAY, (sx + 15, 45), (sx + SIDEBAR_W - 15, 45), 1)

    # Player info
    y = 60
    for p in range(game_state["num_players"]):
        color = PLAYER_COLORS[p]
        name = f"Player {p + 1} ({PLAYER_NAMES[p]})"
        pos_text = f"Position: {max(0, game_state['positions'][p])}"

        # Highlight current player
        if p == game_state["current_player"] and not game_state["game_over"]:
            pygame.draw.rect(surface, (60, 60, 75), (sx + 5, y - 5, SIDEBAR_W - 10, 55), border_radius=5)

        # Player dot
        pygame.draw.circle(surface, color, (sx + 25, y + 10), 8)
        pygame.draw.circle(surface, WHITE, (sx + 25, y + 10), 8, 1)

        # Name and position
        txt = font_normal.render(name, True, color)
        surface.blit(txt, (sx + 40, y))
        txt2 = font_small.render(pos_text, True, LIGHT_GRAY)
        surface.blit(txt2, (sx + 40, y + 22))

        y += 60

    # Divider
    pygame.draw.line(surface, DARK_GRAY, (sx + 15, y), (sx + SIDEBAR_W - 15, y), 1)
    y += 15

    # Dice
    dice_x = sx + SIDEBAR_W // 2 - 30
    dice_y = y
    draw_dice(surface, dice_x, dice_y, game_state["dice_value"], game_state["rolling"])
    y += 80

    # Instructions / status
    if game_state["game_over"]:
        winner = game_state["winner"]
        msg = f"Player {winner + 1} ({PLAYER_NAMES[winner]}) WINS!"
        txt = font_normal.render(msg, True, PLAYER_COLORS[winner])
        tr = txt.get_rect(centerx=sx + SIDEBAR_W // 2, y=y)
        surface.blit(txt, tr)
        y += 30
        txt2 = font_small.render("Press R to restart", True, LIGHT_GRAY)
        tr2 = txt2.get_rect(centerx=sx + SIDEBAR_W // 2, y=y)
        surface.blit(txt2, tr2)
    elif game_state["message"]:
        # Word-wrap the message
        words = game_state["message"].split(" ")
        lines = []
        current_line = ""
        for word in words:
            test = current_line + " " + word if current_line else word
            if font_small.size(test)[0] < SIDEBAR_W - 30:
                current_line = test
            else:
                lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)

        for line in lines:
            txt = font_small.render(line, True, (200, 200, 140))
            tr = txt.get_rect(centerx=sx + SIDEBAR_W // 2, y=y)
            surface.blit(txt, tr)
            y += 20
    else:
        cp = game_state["current_player"]
        msg = f"Player {cp + 1}'s turn - Press ENTER to roll"
        txt = font_small.render(msg, True, PLAYER_COLORS[cp])
        tr = txt.get_rect(centerx=sx + SIDEBAR_W // 2, y=y)
        surface.blit(txt, tr)

    # Legend at bottom
    y = WINDOW_H - 100
    pygame.draw.line(surface, DARK_GRAY, (sx + 15, y), (sx + SIDEBAR_W - 15, y), 1)
    y += 10

    legend_font = pygame.font.SysFont("arial", 13)
    txt = legend_font.render("Colorful lines = Snakes (go down!)", True, (200, 100, 100))
    surface.blit(txt, (sx + 15, y))
    y += 20
    txt = legend_font.render("B&W lines = Ladders (go up!)", True, (180, 180, 180))
    surface.blit(txt, (sx + 15, y))
    y += 25
    txt = legend_font.render("Press ENTER to roll | Q to quit", True, DARK_GRAY)
    surface.blit(txt, (sx + 15, y))


# ---------------------------------------------------------------------------
# Player selection screen
# ---------------------------------------------------------------------------

def player_select_screen(screen, clock):
    """Show a screen to select number of players (2-4). Returns the count."""
    font_title = pygame.font.SysFont("arial", 36, bold=True)
    font_sub = pygame.font.SysFont("arial", 20)
    font_btn = pygame.font.SysFont("arial", 28, bold=True)

    buttons = []
    btn_w, btn_h = 120, 60
    start_x = WINDOW_W // 2 - (3 * btn_w + 2 * 20) // 2
    btn_y = WINDOW_H // 2

    for i, n in enumerate([2, 3, 4]):
        bx = start_x + i * (btn_w + 20)
        buttons.append((pygame.Rect(bx, btn_y, btn_w, btn_h), n))

    selected = None
    while selected is None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    pygame.quit()
                    sys.exit()
                if event.key in (pygame.K_2, pygame.K_KP2):
                    selected = 2
                if event.key in (pygame.K_3, pygame.K_KP3):
                    selected = 3
                if event.key in (pygame.K_4, pygame.K_KP4):
                    selected = 4
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                for rect, n in buttons:
                    if rect.collidepoint(mx, my):
                        selected = n

        # Draw
        screen.fill(SIDEBAR_BG)

        title = font_title.render("SNAKES & LADDERS", True, WHITE)
        tr = title.get_rect(centerx=WINDOW_W // 2, y=WINDOW_H // 4)
        screen.blit(title, tr)

        sub = font_sub.render("Select number of players:", True, LIGHT_GRAY)
        sr = sub.get_rect(centerx=WINDOW_W // 2, y=btn_y - 50)
        screen.blit(sub, sr)

        mx, my = pygame.mouse.get_pos()
        for rect, n in buttons:
            hover = rect.collidepoint(mx, my)
            color = PLAYER_COLORS[n - 2] if hover else DARK_GRAY
            pygame.draw.rect(screen, color, rect, border_radius=10)
            pygame.draw.rect(screen, WHITE, rect, 2, border_radius=10)
            txt = font_btn.render(str(n), True, WHITE)
            ttr = txt.get_rect(center=rect.center)
            screen.blit(txt, ttr)

        hint = font_sub.render("(or press 2, 3, or 4 on keyboard)", True, DARK_GRAY)
        hr = hint.get_rect(centerx=WINDOW_W // 2, y=btn_y + btn_h + 30)
        screen.blit(hint, hr)

        pygame.display.flip()
        clock.tick(FPS)

    return selected


# ---------------------------------------------------------------------------
# Dice roll animation
# ---------------------------------------------------------------------------

def animate_dice_roll(screen, clock, game_state, board_surface, final_value):
    """Animate the dice rolling for a short duration."""
    duration = 600  # milliseconds
    start_time = pygame.time.get_ticks()

    while True:
        elapsed = pygame.time.get_ticks() - start_time
        if elapsed >= duration:
            break

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        game_state["dice_value"] = random.randint(1, 6)
        game_state["rolling"] = True

        screen.blit(board_surface, (0, 0))
        draw_players(screen, game_state["positions"], game_state["num_players"])
        draw_sidebar(screen, game_state)
        pygame.display.flip()
        clock.tick(30)

    game_state["dice_value"] = final_value
    game_state["rolling"] = False


# ---------------------------------------------------------------------------
# Token movement animation
# ---------------------------------------------------------------------------

def animate_move(screen, clock, game_state, board_surface, player, start, end):
    """Animate a player token moving from start to end cell-by-cell."""
    step = 1 if end > start else -1
    for pos in range(start + step, end + step, step):
        game_state["positions"][player] = pos

        screen.blit(board_surface, (0, 0))
        draw_players(screen, game_state["positions"], game_state["num_players"])
        draw_sidebar(screen, game_state)
        pygame.display.flip()

        # Process events during animation
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        clock.tick(8)  # Speed of token movement


# ---------------------------------------------------------------------------
# Main game loop
# ---------------------------------------------------------------------------

def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
    pygame.display.set_caption("Snakes & Ladders")
    clock = pygame.time.Clock()

    # Player selection
    num_players = player_select_screen(screen, clock)

    # Pre-render the board (static elements)
    board_surface = pygame.Surface((BOARD_PX, BOARD_PX))
    draw_board(board_surface)
    draw_snakes_and_ladders(board_surface)

    # Game state
    game_state = {
        "num_players": num_players,
        "positions": [0] * 4,       # 0 means not on board yet
        "current_player": 0,
        "dice_value": 0,
        "rolling": False,
        "message": "",
        "game_over": False,
        "winner": -1,
        "waiting_for_roll": True,
    }

    message_timer = 0

    running = True
    while running:
        current_time = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    running = False

                # Restart
                if event.key == pygame.K_r and game_state["game_over"]:
                    num_players = player_select_screen(screen, clock)
                    board_surface = pygame.Surface((BOARD_PX, BOARD_PX))
                    draw_board(board_surface)
                    draw_snakes_and_ladders(board_surface)
                    game_state = {
                        "num_players": num_players,
                        "positions": [0] * 4,
                        "current_player": 0,
                        "dice_value": 0,
                        "rolling": False,
                        "message": "",
                        "game_over": False,
                        "winner": -1,
                        "waiting_for_roll": True,
                    }
                    continue

                # Roll dice on RETURN/ENTER
                if event.key == pygame.K_RETURN and game_state["waiting_for_roll"] and not game_state["game_over"]:
                    game_state["waiting_for_roll"] = False
                    game_state["message"] = ""
                    cp = game_state["current_player"]

                    # Roll the dice
                    dice_value = random.randint(1, 6)
                    animate_dice_roll(screen, clock, game_state, board_surface, dice_value)

                    old_pos = game_state["positions"][cp]
                    new_pos = old_pos + dice_value

                    msg_parts = [f"Player {cp + 1} rolled a {dice_value}."]

                    if new_pos > 100:
                        # Can't move past 100
                        msg_parts.append(f"Need exact roll to reach 100. Stay at {old_pos}.")
                        game_state["message"] = " ".join(msg_parts)
                    else:
                        # Animate moving forward
                        if old_pos == 0:
                            game_state["positions"][cp] = 1
                            animate_move(screen, clock, game_state, board_surface, cp, 1, new_pos)
                        else:
                            animate_move(screen, clock, game_state, board_surface, cp, old_pos, new_pos)

                        game_state["positions"][cp] = new_pos

                        # Check for win
                        if new_pos == 100:
                            game_state["game_over"] = True
                            game_state["winner"] = cp
                            game_state["message"] = ""
                            message_timer = current_time
                        else:
                            # Check snakes
                            if new_pos in SNAKES:
                                dest = SNAKES[new_pos]
                                msg_parts.append(f"Snake at {new_pos}! Slide down to {dest}.")
                                pygame.time.wait(400)
                                animate_move(screen, clock, game_state, board_surface, cp, new_pos, dest)
                                game_state["positions"][cp] = dest
                            # Check ladders
                            elif new_pos in LADDERS:
                                dest = LADDERS[new_pos]
                                msg_parts.append(f"Ladder at {new_pos}! Climb up to {dest}!")
                                pygame.time.wait(400)
                                animate_move(screen, clock, game_state, board_surface, cp, new_pos, dest)
                                game_state["positions"][cp] = dest
                            else:
                                msg_parts.append(f"Moved to {new_pos}.")

                            game_state["message"] = " ".join(msg_parts)

                    if not game_state["game_over"]:
                        # Next player
                        game_state["current_player"] = (cp + 1) % num_players
                        game_state["waiting_for_roll"] = True

                    message_timer = current_time

        # Clear message after a while (optional: keep it visible)
        # if game_state["message"] and current_time - message_timer > 5000:
        #     game_state["message"] = ""

        # Draw everything
        screen.blit(board_surface, (0, 0))
        draw_players(screen, game_state["positions"], game_state["num_players"])
        draw_sidebar(screen, game_state)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
