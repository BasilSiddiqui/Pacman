"""
Simple Pac-Man clone in a single Python file using Pygame.

Requirements:
- Python 3.8+
- pygame (install with: pip install pygame)

Controls:
- Arrow keys to move Pac-Man

Run:
python pacman.py

This is intentionally compact and self-contained: no external assets, everything drawn with primitives.
"""

import pygame
import sys
import random
from collections import deque

# --- Configuration ---
TILE = 24
ROWS = 21
COLS = 21
WIDTH = COLS * TILE
HEIGHT = ROWS * TILE
FPS = 60

PLAYER_SPEED = 2.0
GHOST_SPEED = 1.4
POWER_DURATION = 8.0  # seconds

# Map legend:
# '#' wall
# '.' pellet
# 'o' power pellet
# ' ' empty
# 'P' player start
# 'G' ghost start

LEVEL = [
    "#####################",
    "#...........#.......#",
    "#.#####.###.#.###.###",
    "#o....#........#....o#",
    "###.#.###.###.###.#.##",
    "#...#.............#..#",
    "#.###.###.#####.###..#",
    "#.....#...#...#.....##",
    "#####.#.#.#.#.#.#####",
    "#.......#G P#.......#",
    "#####.#.#.#.#.#.#####",
    "#.....#...#...#.....##",
    "#.###.###.#####.###..#",
    "#...#.............#..#",
    "###.#.###.###.###.#.##",
    "#o....#........#....o#",
    "#.#####.###.#.###.###",
    "#...........#.......#",
    "#####################",
    "#####################",
    "#####################",
]



# Ensure level has correct size: if line shorter, pad with spaces
LEVEL = [line.ljust(COLS)[:COLS] for line in LEVEL[:ROWS]]

# --- Helper functions ---

def to_pixel(pos):
    x, y = pos
    return int(x * TILE + TILE // 2), int(y * TILE + TILE // 2)


def tile_at(px, py):
    if 0 <= py < ROWS and 0 <= px < COLS:
        return LEVEL[py][px]
    return '#'


def is_wall(tx, ty):
    t = tile_at(tx, ty)
    return t == '#'


class Player:
    def __init__(self, x, y):
        self.x = x + 0.5
        self.y = y + 0.5
        self.dir = (0, 0)
        self.next_dir = (0, 0)
        self.speed = PLAYER_SPEED
        self.radius = TILE // 2 - 2
        self.powered = False
        self.power_timer = 0.0
        self.score = 0

    def update(self, dt):
        # Apply next_dir if possible
        if self.next_dir != self.dir:
            nx = self.x + self.next_dir[0] * 0.5
            ny = self.y + self.next_dir[1] * 0.5
            if not is_wall(int(nx), int(ny)):
                self.dir = self.next_dir

        # Move
        if self.dir != (0, 0):
            newx = self.x + self.dir[0] * self.speed * dt
            newy = self.y + self.dir[1] * self.speed * dt
            if not is_wall(int(newx), int(self.y)):
                self.x = newx
            if not is_wall(int(self.x), int(newy)):
                self.y = newy

        # Power timer
        if self.powered:
            self.power_timer -= dt
            if self.power_timer <= 0:
                self.powered = False
                self.power_timer = 0

    def pos(self):
        return (self.x, self.y)

    def pixel(self):
        return to_pixel((self.x - 0.5, self.y - 0.5))


class Ghost:
    COLORS = [(255, 0, 0), (255, 165, 0), (255, 105, 180), (0, 255, 255)]

    def __init__(self, x, y, i):
        self.x = x + 0.5
        self.y = y + 0.5
        self.dir = random.choice([(1,0),(-1,0),(0,1),(0,-1)])
        self.speed = GHOST_SPEED
        self.radius = TILE // 2 - 2
        self.alive = True
        self.i = i

    def update(self, dt, player):
        # Simple movement: try to continue in same dir; at intersections choose random allowed dir,
        # bias towards player if not scared.
        possible = []
        for d in [(1,0),(-1,0),(0,1),(0,-1)]:
            nx = int(self.x + d[0] * 0.6)
            ny = int(self.y + d[1] * 0.6)
            if not is_wall(nx, ny):
                possible.append(d)

        if not possible:
            self.dir = (-self.dir[0], -self.dir[1])
        else:
            if self.dir not in possible or random.random() < 0.15:
                # bias towards player when not frightened
                if not player.powered and random.random() < 0.5:
                    # choose direction that reduces distance
                    best = min(possible, key=lambda d: (self.x + d[0] - player.x)**2 + (self.y + d[1] - player.y)**2)
                    self.dir = best
                else:
                    self.dir = random.choice(possible)

        # Move
        self.x += self.dir[0] * self.speed * dt
        self.y += self.dir[1] * self.speed * dt

        # keep inside bounds
        if self.x < 0.5: self.x = 0.5
        if self.y < 0.5: self.y = 0.5
        if self.x > COLS - 0.5: self.x = COLS - 0.5
        if self.y > ROWS - 0.5: self.y = ROWS - 0.5

    def pixel(self):
        return to_pixel((self.x - 0.5, self.y - 0.5))


def find_starts():
    px = py = None
    ghosts = []
    for y, line in enumerate(LEVEL):
        for x, ch in enumerate(line):
            if ch == 'P':
                px, py = x, y
            if ch == 'G':
                ghosts.append((x, y))
    return px, py, ghosts


def count_pellets():
    c = 0
    for line in LEVEL:
        for ch in line:
            if ch == '.' or ch == 'o' or ch == ' ' and False:
                if ch == '.' or ch == 'o':
                    c += 1
    return c


def set_tile(tx, ty, newch):
    global LEVEL
    row = list(LEVEL[ty])
    row[tx] = newch
    LEVEL[ty] = ''.join(row)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 24)

    px, py, ghost_starts = find_starts()
    if px is None:
        # fallback player start
        px, py = 10, 10
    player = Player(px, py)
    ghosts = [Ghost(x, y, i) for i,(x,y) in enumerate(ghost_starts)]

    pellets = 0
    for y, line in enumerate(LEVEL):
        for x, ch in enumerate(line):
            if ch == '.':
                pellets += 1
            if ch == 'o':
                pellets += 1

    running = True
    win = False
    lose = False

    # Normalize speeds per frame by using dt in seconds
    while running:
        dt = clock.tick(FPS) / 16.0  # used relative to base 16ms for movement smoothness
        # convert dt to seconds for timers
        dts = clock.get_time() / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_LEFT:
                    player.next_dir = (-1, 0)
                if event.key == pygame.K_RIGHT:
                    player.next_dir = (1, 0)
                if event.key == pygame.K_UP:
                    player.next_dir = (0, -1)
                if event.key == pygame.K_DOWN:
                    player.next_dir = (0, 1)

        # Update
        player.update(dts)
        for g in ghosts:
            g.update(dts, player)

        # Check pellet collision: player tile
        ptx = int(player.x)
        pty = int(player.y)
        tile = tile_at(ptx, pty)
        if tile == '.':
            player.score += 10
            pellets -= 1
            set_tile(ptx, pty, ' ')
        elif tile == 'o':
            player.score += 50
            pellets -= 1
            set_tile(ptx, pty, ' ')
            player.powered = True
            player.power_timer = POWER_DURATION

        # Check collisions with ghosts
        for g in ghosts:
            dx = g.x - player.x
            dy = g.y - player.y
            dist2 = dx*dx + dy*dy
            if dist2 < 0.5:  # collision threshold (tile units)
                if player.powered:
                    # eat ghost: send to spawn
                    player.score += 200
                    g.x, g.y = ghost_starts[g.i][0] + 0.5, ghost_starts[g.i][1] + 0.5
                    g.dir = random.choice([(1,0),(-1,0),(0,1),(0,-1)])
                else:
                    lose = True

        if pellets <= 0:
            win = True
            running = False

        if lose:
            running = False

        # Draw
        screen.fill((0, 0, 0))

        # Draw map
        for y, line in enumerate(LEVEL):
            for x, ch in enumerate(line):
                rect = pygame.Rect(x * TILE, y * TILE, TILE, TILE)
                if ch == '#':
                    pygame.draw.rect(screen, (33, 33, 200), rect)
                elif ch == '.':
                    cx, cy = rect.center
                    pygame.draw.circle(screen, (200, 180, 0), (cx, cy), 3)
                elif ch == 'o':
                    cx, cy = rect.center
                    pygame.draw.circle(screen, (200, 180, 0), (cx, cy), 6)

        # Draw player
        pxp, pyp = player.pixel()
        # mouth animation depends on time
        mouth_open = abs(pygame.time.get_ticks() % 500 - 250) / 250.0
        ang = 30 * mouth_open
        # draw body
        pygame.draw.circle(screen, (255, 220, 0), (pxp, pyp), player.radius)
        # simple mouth mask
        if player.dir != (0,0):
            dx, dy = player.dir
            mouth_rect = pygame.Rect(0,0, player.radius*2, player.radius*2)
            mouth_rect.center = (pxp + dx*4, pyp + dy*4)
            pygame.draw.polygon(screen, (0,0,0), [
                (pxp, pyp),
                (pxp + dx*player.radius*1.2 - dy*player.radius*0.5, pyp + dy*player.radius*1.2 + dx*player.radius*0.5),
                (pxp + dx*player.radius*1.2 + dy*player.radius*0.5, pyp + dy*player.radius*1.2 - dx*player.radius*0.5),
            ])

        # Draw ghosts
        for i,g in enumerate(ghosts):
            gx, gy = g.pixel()
            color = Ghost.COLORS[i % len(Ghost.COLORS)]
            if player.powered:
                # frightened: blue
                color = (50, 50, 200)
            pygame.draw.circle(screen, color, (gx, gy), g.radius)
            # eyes
            eye_off = 6
            pygame.draw.circle(screen, (255,255,255), (gx - eye_off, gy - 4), 4)
            pygame.draw.circle(screen, (255,255,255), (gx + eye_off, gy - 4), 4)
            pygame.draw.circle(screen, (0,0,0), (gx - eye_off, gy - 3), 2)
            pygame.draw.circle(screen, (0,0,0), (gx + eye_off, gy - 3), 2)

        # HUD
        txt = font.render(f"Score: {player.score}", True, (255,255,255))
        screen.blit(txt, (8, HEIGHT - 28))
        if player.powered:
            tleft = int(player.power_timer)
            pt = font.render(f"Power: {tleft}s", True, (255,255,255))
            screen.blit(pt, (WIDTH - 110, HEIGHT - 28))

        pygame.display.flip()

    # End of game screen
    end_font = pygame.font.SysFont(None, 48)
    screen.fill((0,0,0))
    if win:
        msg = end_font.render("You Win!", True, (255,255,0))
    else:
        msg = end_font.render("Game Over", True, (255,0,0))
    screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2 - msg.get_height()//2))
    sc = font.render(f"Final Score: {player.score}", True, (255,255,255))
    screen.blit(sc, (WIDTH//2 - sc.get_width()//2, HEIGHT//2 + 40))
    pygame.display.flip()

    # wait for a short while and quit
    pygame.time.wait(3000)
    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    main()
