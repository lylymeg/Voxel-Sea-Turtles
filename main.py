import pygame
import random
import math
import sys

pygame.init()

WIDTH, HEIGHT = 950, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Voxel Sea Turtles & Bioluminescent Reef — Pygame")
clock = pygame.time.Clock()

# Palette Voxel Lagon Nocturne & Coraux Pastel
SKY_BG = (11, 16, 36)
WATER_TOP = (18, 46, 92)
WATER_DEEP = (13, 32, 68)
WATER_SHINE = (72, 148, 212)
SAND_LIGHT = (218, 198, 152)
SAND_DARK = (184, 162, 118)
TURTLE_SHELL = (78, 178, 128)
TURTLE_SHELL_LIGHT = (124, 218, 162)
TURTLE_SKIN = (152, 232, 178)
TURTLE_BLUSH = (255, 162, 196)
JELLY_PINK = (255, 162, 224)
JELLY_GLOW = (255, 208, 240)
BUBBLE_CYAN = (178, 242, 255)
OUTLINE = (18, 20, 34)
TEXT_COLOR = (245, 246, 255)
GRAY = (138, 146, 172)

CORAL_STYLES = [
    {"name": "Corail Rose", "main": (255, 128, 176), "tip": (255, 198, 222)},
    {"name": "Corail Lavande", "main": (186, 142, 252), "tip": (226, 204, 255)},
    {"name": "Corail Menthe", "main": (108, 232, 192), "tip": (188, 252, 232)},
    {"name": "Corail Pêche", "main": (255, 168, 118), "tip": (255, 218, 188)},
]

font_medium = pygame.font.SysFont("Arial", 20, bold=True)
font_small = pygame.font.SysFont("Arial", 14)


class PixelHeart:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.vy = random.uniform(-1.1, -0.7)
        self.life = 70
        self.max_life = 70

    def update(self):
        self.y += self.vy
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int((self.life / self.max_life) * 255)))
        s = pygame.Surface((16, 14), pygame.SRCALPHA)
        col = (255, 105, 155, alpha)
        pixels = [
            (1, 0), (2, 0), (4, 0), (5, 0),
            (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (6, 1),
            (1, 2), (2, 2), (3, 2), (4, 2), (5, 2),
            (2, 3), (3, 3), (4, 3),
            (3, 4),
        ]
        for px, py in pixels:
            pygame.draw.rect(s, col, (px * 2, py * 2, 2, 2))
        surface.blit(s, (int(self.x) - 7, int(self.y) - 6))


class WaterBubble:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.vy = random.uniform(-1.4, -0.7)
        self.size = random.choice([4, 6, 8])
        self.phase = random.uniform(0, math.pi * 2)

    def update(self, water_surface_y):
        self.phase += 0.08
        self.y += self.vy
        self.x += math.sin(self.phase) * 0.45
        return self.y > water_surface_y + 8

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        pygame.draw.rect(surface, OUTLINE, (ix - 1, iy - 1, self.size + 2, self.size + 2))
        pygame.draw.rect(surface, BUBBLE_CYAN, (ix, iy, self.size, self.size))
        pygame.draw.rect(surface, (255, 255, 255), (ix + 1, iy + 1, 2, 2))


class BiolumCoral:
    def __init__(self, x, y, style):
        self.x = float(x)
        self.y = float(y)
        self.style = style
        self.phase = random.uniform(0, math.pi * 2)

    def draw(self, surface, ticks):
        sway = int(math.sin(ticks * 0.0025 + self.phase) * 2)
        ix, iy = int(self.x), int(self.y)

        # Halo bioluminescent doux
        halo = pygame.Surface((56, 56), pygame.SRCALPHA)
        pygame.draw.circle(halo, (*self.style["main"], 38), (28, 28), 26)
        surface.blit(halo, (ix - 28, iy - 42))

        # Branches cubiques du corail
        pygame.draw.rect(surface, OUTLINE, (ix - 5, iy - 26, 10, 26))
        pygame.draw.rect(surface, self.style["main"], (ix - 3, iy - 24, 6, 22))
        pygame.draw.rect(surface, self.style["tip"], (ix - 3, iy - 24, 6, 5))

        pygame.draw.rect(surface, OUTLINE, (ix - 14 + sway, iy - 20, 8, 14))
        pygame.draw.rect(surface, self.style["main"], (ix - 13 + sway, iy - 19, 6, 12))
        pygame.draw.rect(surface, self.style["tip"], (ix - 13 + sway, iy - 19, 6, 4))

        pygame.draw.rect(surface, OUTLINE, (ix + 6 + sway, iy - 22, 8, 16))
        pygame.draw.rect(surface, self.style["main"], (ix + 7 + sway, iy - 21, 6, 14))
        pygame.draw.rect(surface, self.style["tip"], (ix + 7 + sway, iy - 21, 6, 4))


class VoxelJellyfish:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.vx = random.uniform(-0.4, 0.4)
        self.phase = random.uniform(0, math.pi * 2)

    def update(self, water_top_y, sand_top_y):
        self.phase += 0.06
        self.x += self.vx + math.sin(self.phase * 0.5) * 0.35
        self.y += math.cos(self.phase) * 0.45

        if self.x < 65:
            self.x = 65
            self.vx = abs(self.vx)
        elif self.x > WIDTH - 65:
            self.x = WIDTH - 65
            self.vx = -abs(self.vx)

        self.y = max(water_top_y + 45, min(sand_top_y - 55, self.y))

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        pulse = int(math.sin(self.phase) * 2)

        halo = pygame.Surface((64, 64), pygame.SRCALPHA)
        pygame.draw.circle(halo, (*JELLY_PINK, 42), (32, 32), 28)
        surface.blit(halo, (ix - 32, iy - 32))

        # Cloche cubique de la méduse
        w = 24 + pulse
        pygame.draw.rect(surface, OUTLINE, (ix - w // 2, iy - 12, w, 14))
        pygame.draw.rect(surface, JELLY_PINK, (ix - w // 2 + 2, iy - 10, w - 4, 10))
        pygame.draw.rect(surface, JELLY_GLOW, (ix - w // 2 + 4, iy - 8, w - 8, 4))

        # Tentacules ondulants
        for tx in (-7, 0, 7):
            sway = int(math.sin(self.phase + tx) * 3)
            pygame.draw.rect(surface, JELLY_GLOW, (ix + tx + sway - 1, iy + 2, 3, 12))


class VoxelSeaTurtle:
    def __init__(self, x, y, scale=1.0):
        self.x = float(x)
        self.y = float(y)
        self.scale = scale
        self.vx = random.choice([-1.25, 1.25])
        self.vy = random.uniform(-0.35, 0.35)
        self.facing_right = self.vx > 0
        self.flipper_phase = random.uniform(0, math.pi * 2)
        self.change_timer = random.randint(60, 140)
        self.bubble_timer = random.randint(40, 110)

    def update(self, corals, hearts, bubbles, bounds):
        left, top, right, bottom = bounds
        self.flipper_phase += 0.14
        self.bubble_timer -= 1
        if self.bubble_timer <= 0:
            self.bubble_timer = random.randint(55, 135)
            d = 1 if self.facing_right else -1
            bubbles.append(WaterBubble(self.x + d * 18 * self.scale, self.y - 6))

        target = None
        if corals:
            target = min(corals, key=lambda c: math.hypot(c.x - self.x, (c.y - 18) - self.y))

        if target:
            tx, ty = target.x, target.y - 24
            dx = tx - self.x
            dy = ty - self.y
            dist = math.hypot(dx, dy)
            if dist > 6:
                self.vx = (dx / dist) * 1.65
                self.vy = (dy / dist) * 1.25
                self.facing_right = self.vx >= 0
            if dist < 24 and random.random() < 0.035:
                hearts.append(PixelHeart(self.x + random.randint(-10, 10), self.y - 24))
                self.vy = -1.1
        else:
            self.change_timer -= 1
            if self.change_timer <= 0:
                self.change_timer = random.randint(75, 160)
                self.vx = random.uniform(-1.35, 1.35)
                if abs(self.vx) < 0.45:
                    self.vx = 0.9 if random.random() < 0.5 else -0.9
                self.vy = random.uniform(-0.55, 0.55)
                self.facing_right = self.vx >= 0

        self.x += self.vx
        self.y += self.vy + math.sin(self.flipper_phase * 0.4) * 0.25

        if self.x < left + 35:
            self.x = left + 35
            self.vx = abs(self.vx)
            self.facing_right = True
        elif self.x > right - 35:
            self.x = right - 35
            self.vx = -abs(self.vx)
            self.facing_right = False

        self.y = max(top + 25, min(bottom - 28, self.y))

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        d = 1 if self.facing_right else -1
        s = self.scale
        flap = int(math.sin(self.flipper_phase) * 4)

        # Nageoires cubiques animées
        fw, fh = int(12 * s), int(7 * s)
        pygame.draw.rect(surface, OUTLINE, (ix - fw // 2, iy + int(4 * s) + flap - 1, fw, fh))
        pygame.draw.rect(surface, TURTLE_SKIN, (ix - fw // 2 + 1, iy + int(4 * s) + flap, fw - 2, fh - 2))

        # Carapace cubique bombée
        sw, sh = int(30 * s), int(18 * s)
        sx, sy = ix - sw // 2, iy - sh // 2
        pygame.draw.rect(surface, OUTLINE, (sx - 1, sy - 1, sw + 2, sh + 2))
        pygame.draw.rect(surface, TURTLE_SHELL, (sx, sy, sw, sh))
        pygame.draw.rect(surface, TURTLE_SHELL_LIGHT, (sx + int(4 * s), sy + int(3 * s), sw - int(8 * s), int(6 * s)))

        # Tête cubique mignonne + œil + joue rose
        hw, hh = int(14 * s), int(12 * s)
        hx = (sx + sw - int(2 * s)) if d == 1 else (sx - hw + int(2 * s))
        hy = iy - hh // 2 - int(2 * s)
        pygame.draw.rect(surface, OUTLINE, (hx - 1, hy - 1, hw + 2, hh + 2))
        pygame.draw.rect(surface, TURTLE_SKIN, (hx, hy, hw, hh))

        eye_x = hx + (int(8 * s) if d == 1 else int(3 * s))
        pygame.draw.rect(surface, OUTLINE, (eye_x, hy + int(3 * s), int(3 * s), int(3 * s)))
        pygame.draw.rect(surface, TURTLE_BLUSH, (hx + (int(7 * s) if d == 1 else int(3 * s)), hy + int(7 * s), int(4 * s), int(2 * s)))


def draw_lagoon_scene(surface, water_top_y, sand_top_y, ticks):
    surface.fill(SKY_BG)

    # Étoiles et lune cubique dans le ciel nocturne
    for i in range(24):
        sx = (i * 157 + 33) % (WIDTH - 50) + 25
        sy = (i * 43 + 74) % (water_top_y - 84) + 74
        if math.sin(ticks * 0.003 + i) > -0.25:
            pygame.draw.rect(surface, (235, 242, 255), (sx, sy, 4, 4))

    moon_x, moon_y = WIDTH - 140, 82
    pygame.draw.rect(surface, (255, 246, 210), (moon_x, moon_y, 34, 34))

    # Eau du lagon nocturne
    pygame.draw.rect(surface, WATER_TOP, (0, water_top_y, WIDTH, sand_top_y - water_top_y))
    pygame.draw.rect(surface, WATER_DEEP, (0, water_top_y + 150, WIDTH, sand_top_y - (water_top_y + 150)))

    # Ligne de surface scintillante
    for wx in range(0, WIDTH, 36):
        wave_y = water_top_y + int(math.sin(ticks * 0.004 + wx * 0.05) * 3)
        pygame.draw.rect(surface, WATER_SHINE, (wx, wave_y, 26, 4))

    # Fond marin en blocs de sable voxel
    block_size = 40
    for bx in range(0, WIDTH + block_size, block_size):
        for by in range(sand_top_y, HEIGHT + block_size, block_size):
            pygame.draw.rect(surface, SAND_DARK, (bx, by, block_size, block_size))
            pygame.draw.rect(surface, OUTLINE, (bx, by, block_size, block_size), 2)
            if by == sand_top_y:
                pygame.draw.rect(surface, SAND_LIGHT, (bx, by, block_size, 14))


water_top_y = 165
sand_top_y = 515
swim_bounds = (35, water_top_y + 15, WIDTH - 35, sand_top_y)

turtles = [
    VoxelSeaTurtle(280, 310, scale=1.05),
    VoxelSeaTurtle(640, 360, scale=0.88),
]
corals = [
    BiolumCoral(220, sand_top_y + 6, CORAL_STYLES[0]),
    BiolumCoral(470, sand_top_y + 6, CORAL_STYLES[1]),
    BiolumCoral(730, sand_top_y + 6, CORAL_STYLES[2]),
]
jellyfish = [
    VoxelJellyfish(390, 250),
    VoxelJellyfish(760, 275),
]
bubbles = [WaterBubble(random.uniform(80, WIDTH - 80), random.uniform(220, sand_top_y)) for _ in range(14)]
hearts = []

running = True
while running:
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = mouse_pos
            if water_top_y + 20 <= my <= sand_top_y + 15 and 55 <= mx <= WIDTH - 55 and len(corals) < 16:
                corals.append(BiolumCoral(mx, sand_top_y + 6, random.choice(CORAL_STYLES)))
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_t and len(turtles) < 8:
                turtles.append(
                    VoxelSeaTurtle(
                        random.uniform(120, WIDTH - 120),
                        random.uniform(water_top_y + 55, sand_top_y - 55),
                        scale=random.choice([0.85, 1.0, 1.1]),
                    )
                )
            elif event.key == pygame.K_j and len(jellyfish) < 7:
                jellyfish.append(
                    VoxelJellyfish(
                        random.uniform(100, WIDTH - 100),
                        random.uniform(water_top_y + 50, sand_top_y - 80),
                    )
                )
            elif event.key == pygame.K_b:
                for _ in range(18):
                    bubbles.append(WaterBubble(random.uniform(70, WIDTH - 70), sand_top_y - 8))
            elif event.key == pygame.K_r:
                turtles = [VoxelSeaTurtle(280, 310, scale=1.05), VoxelSeaTurtle(640, 360, scale=0.88)]
                corals = [
                    BiolumCoral(220, sand_top_y + 6, CORAL_STYLES[0]),
                    BiolumCoral(470, sand_top_y + 6, CORAL_STYLES[1]),
                    BiolumCoral(730, sand_top_y + 6, CORAL_STYLES[2]),
                ]
                jellyfish = [VoxelJellyfish(390, 250), VoxelJellyfish(760, 275)]
                hearts.clear()

    for t in turtles:
        t.update(corals, hearts, bubbles, swim_bounds)

    for jf in jellyfish:
        jf.update(water_top_y, sand_top_y)

    bubbles = [b for b in bubbles if b.update(water_top_y)]
    while len(bubbles) < 12:
        bubbles.append(WaterBubble(random.uniform(60, WIDTH - 60), sand_top_y - 6))

    for h in hearts[:]:
        h.update()
        if h.life <= 0:
            hearts.remove(h)

    ticks = pygame.time.get_ticks()
    draw_lagoon_scene(screen, water_top_y, sand_top_y, ticks)

    for c in corals:
        c.draw(screen, ticks)

    for b in bubbles:
        b.draw(screen)

    for jf in jellyfish:
        jf.draw(screen)

    for t in turtles:
        t.draw(screen)

    for h in hearts:
        h.draw(screen)

    title_txt = font_medium.render("VOXEL SEA TURTLES — LAGON & CORAUX BIOLUMINESCENTS", True, TEXT_COLOR)
    screen.blit(title_txt, (WIDTH // 2 - title_txt.get_width() // 2, 12))

    stats_txt = font_small.render(
        f"Tortues : {len(turtles)} | Coraux : {len(corals)} | Méduses : {len(jellyfish)}",
        True,
        TURTLE_SHELL_LIGHT,
    )
    screen.blit(stats_txt, (40, 42))

    inst_txt = font_small.render("CLIC EAU : Corail | T : Tortue | J : Méduse | B : Bulles | R : Reset", True, GRAY)
    screen.blit(inst_txt, (WIDTH - inst_txt.get_width() - 40, 42))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()