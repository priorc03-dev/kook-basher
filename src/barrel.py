"""
Barrel — the wave curling over on the left side of the screen.
Visual: side view of the tube with concentric teal arcs and foam lip.
Hazard: jellyfish that spawn at the bottom and get sucked up the wave.
Reward: +pts/sec while riding inside.
"""
import pygame
import math
import random
from constants import *

# ── constants ─────────────────────────────────────────────────────────────────
BARREL_ENTRY_X = 200      # player enters barrel when x < this
BARREL_PTS_SEC = 80       # score per second inside

# Tube opening geometry (viewed from side)
TUBE_OPEN_X  = BARREL_ENTRY_X      # x of the tube rim (right edge visible)
TUBE_MID_Y   = (WAVE_TOP_Y + WAVE_BTM_Y) // 2   # 270
TUBE_HALF_H  = (WAVE_BTM_Y - WAVE_TOP_Y) // 2 - 20  # ~170

# Jellyfish
JELLY_SPAWN_INTERVAL = 240  # frames between jellyfish spawns


# ── Jellyfish ─────────────────────────────────────────────────────────────────
class Jellyfish:
    def __init__(self):
        self.x     = float(random.randint(20, BARREL_ENTRY_X - 20))
        self.y     = float(WAVE_BTM_Y - 10)
        self.vx    = random.uniform(-0.4, 0.4)
        self.vy    = random.uniform(-1.4, -0.9)   # float upward
        self.phase = random.uniform(0, math.pi * 2)
        self.r     = random.randint(14, 24)        # bell radius
        self.pulse = 0.0                           # 0–1 pulse cycle
        self.alive = True
        self.rect  = pygame.Rect(int(self.x) - self.r,
                                 int(self.y) - self.r,
                                 self.r * 2, self.r * 2)
        # Colour: translucent blue-purple
        self.hue   = random.choice([
            (100, 160, 255),   # blue
            (180, 100, 255),   # purple
            (80,  220, 200),   # cyan
        ])

    def update(self, dt):
        self.pulse = (self.pulse + 0.06) % (math.pi * 2)
        self.x    += self.vx + math.sin(self.pulse + self.phase) * 0.4
        self.y    += self.vy
        # Bounce off barrel walls so they stay inside
        if self.x < 10:
            self.vx = abs(self.vx)
        if self.x > BARREL_ENTRY_X - 10:
            self.vx = -abs(self.vx)
        # Die when past top of wave
        if self.y < WAVE_TOP_Y - 30:
            self.alive = False
        self.rect.center = (int(self.x), int(self.y))

    def draw(self, surface):
        x, y  = int(self.x), int(self.y)
        pulse  = math.sin(self.pulse)
        r      = self.r + int(pulse * 3)     # pulsing bell
        h, s, v = self.hue

        # Glow
        glow_s = pygame.Surface((r*4, r*4), pygame.SRCALPHA)
        pygame.draw.circle(glow_s, (*self.hue, 35), (r*2, r*2), r*2)
        surface.blit(glow_s, (x - r*2, y - r*2))

        # Bell (dome) — filled half-circle
        bell_s = pygame.Surface((r*2+2, r+2), pygame.SRCALPHA)
        pygame.draw.ellipse(bell_s, (*self.hue, 170),
                            pygame.Rect(0, 0, r*2, r*2))
        # Shine highlight
        shine_r = max(2, r // 3)
        pygame.draw.ellipse(bell_s, (255, 255, 255, 80),
                            pygame.Rect(r//2 - shine_r//2, 2,
                                        shine_r*2, shine_r))
        surface.blit(bell_s, (x - r, y - r))

        # Tentacles — wavy lines hanging below
        num_t = 5
        for i in range(num_t):
            tx = x - r + int((i + 0.5) * (r * 2 / num_t))
            pts = []
            for seg in range(8):
                ty  = y + seg * 5
                twx = tx + int(math.sin(self.pulse + i * 1.1 + seg * 0.5) * 4)
                pts.append((twx, ty))
            if len(pts) > 1:
                pygame.draw.lines(surface, (*self.hue, 140), False, pts, 1)

        # Inner spotted pattern
        for j in range(3):
            sx = x - r//2 + j * (r//2)
            sy = y - r//3
            pygame.draw.circle(surface, (255, 255, 255, 60), (sx, sy), 2)


# ── JellyfishSpawner ──────────────────────────────────────────────────────────
class JellyfishSpawner:
    def __init__(self):
        self.jellies = []
        self.timer   = 0

    def update(self, player, dt):
        self.timer += 1
        if self.timer >= JELLY_SPAWN_INTERVAL:
            self.timer = 0
            self.jellies.append(Jellyfish())

        for j in self.jellies:
            j.update(dt)
        self.jellies = [j for j in self.jellies if j.alive]

        # Collision — only dangerous when player is inside barrel
        if player.x < BARREL_ENTRY_X:
            for j in self.jellies:
                if j.rect.colliderect(player.rect):
                    player.wipeout()
                    j.alive = False
                    break

    def draw(self, surface):
        for j in self.jellies:
            j.draw(surface)


# ── Barrel ────────────────────────────────────────────────────────────────────
class Barrel:
    def __init__(self):
        self.player_in = False
        self.pts_accum = 0.0
        self.time      = 0.0
        self.flash_t   = 0

    def update(self, player, dt):
        self.time    += dt
        self.flash_t  = max(0, self.flash_t - 1)

        self.player_in = (
            player.x < BARREL_ENTRY_X
            and player.state not in ("wiping_out",)
        )

        if self.player_in:
            self.pts_accum += BARREL_PTS_SEC * dt
            earned = int(self.pts_accum)
            if earned:
                player.add_score(earned)
                self.pts_accum -= earned
                self.flash_t = 10

    def draw(self, surface, wave):
        self._draw_tube(surface, wave)
        if self.player_in:
            self._draw_hud(surface)

    # ------------------------------------------------------------------
    def _draw_tube(self, surface, wave):
        t  = self.time
        cx = TUBE_OPEN_X   # 200

        # ── 1. Solid flat teal interior fill ─────────────────────────────
        # Ceiling = wave lip underside; floor = WAVE_BTM_Y — fully opaque
        fill_pts = []
        for xi in range(0, cx + 1, 4):
            fill_pts.append((xi, int(wave.get_lip_y(xi))))
        fill_pts += [(cx, WAVE_BTM_Y), (0, WAVE_BTM_Y)]
        pygame.draw.polygon(surface, (18, 125, 150), fill_pts)

        # ── 2. Curved speed-stripe contour lines across interior ──────────
        # Lighter teal arcs that bow upward — concentric tube-contour look
        for i in range(9):
            frac = (i + 1) / 10   # 0.1 … 0.9
            pts  = []
            for xi in range(0, cx + 1, 5):
                lip_y  = wave.get_lip_y(xi)
                base_y = lip_y + (WAVE_BTM_Y - lip_y) * frac
                # bow upward — peaks at centre of barrel width
                bow    = 18 * (1.0 - frac) * math.sin(xi / cx * math.pi)
                pts.append((xi, int(base_y - bow)))
            if len(pts) > 1:
                pygame.draw.lines(surface, (42, 162, 188), False, pts, 2)

        # ── 3. Overhanging wave lip — solid dark-blue polygon ────────────
        outer_pts = []
        for xi in range(0, cx + 1, 4):
            lip_y    = wave.get_lip_y(xi)
            overhang = int(52 * (1.0 - xi / cx) + 8)
            outer_y  = max(WAVE_TOP_Y - 10, int(lip_y) - overhang)
            outer_pts.append((xi, outer_y))

        inner_pts = [(xi, int(wave.get_lip_y(xi)))
                     for xi in range(0, cx + 1, 4)]

        lip_poly = outer_pts + list(reversed(inner_pts))
        if len(lip_poly) >= 3:
            pygame.draw.polygon(surface, (10, 72, 110), lip_poly)
            pygame.draw.lines(surface, (55, 130, 195), False, outer_pts, 3)

        # ── 4. Left back wall — darkest teal ─────────────────────────────
        wall_top = int(wave.get_lip_y(0))
        pygame.draw.rect(surface, (6, 45, 72),
                         pygame.Rect(0, wall_top, 28, WAVE_BTM_Y - wall_top))

        # ── 5. Foam streak along lip underside ───────────────────────────
        foam_pts = []
        for xi in range(0, cx + 1, 4):
            lip_y  = int(wave.get_lip_y(xi))
            wobble = int(math.sin(t * 2.5 + xi * 0.05) * 3)
            foam_pts.append((xi, lip_y + wobble))
        if len(foam_pts) > 1:
            pygame.draw.lines(surface, (200, 235, 255), False, foam_pts, 9)
            pygame.draw.lines(surface, WHITE,           False, foam_pts, 4)

        # ── 6. Tube rim ellipse at barrel entry ───────────────────────────
        rim_top = int(wave.get_lip_y(cx)) + 2
        rim_bot = WAVE_BTM_Y - 8
        rim_ry  = (rim_bot - rim_top) // 2
        rim_cy  = rim_top + rim_ry
        rim_rx  = max(6, int(rim_ry * 0.22))
        rim_rect = pygame.Rect(cx - rim_rx, rim_cy - rim_ry,
                               rim_rx * 2, rim_ry * 2)
        pygame.draw.arc(surface, (180, 225, 255), rim_rect,
                        math.radians(90), math.radians(270), 5)
        pygame.draw.arc(surface, WHITE, rim_rect,
                        math.radians(90), math.radians(270), 2)

        # ── 7. Entry dashed line ──────────────────────────────────────────
        col = YELLOW if self.player_in else (80, 140, 190)
        for dy in range(rim_top + 10, rim_bot - 10, 14):
            pygame.draw.line(surface, col,
                             (cx, dy), (cx, dy + 7), 2)

    def _draw_hud(self, surface):
        font_big = pygame.font.SysFont("monospace", 26, bold=True)
        font_sm  = pygame.font.SysFont("monospace", 15, bold=True)
        col  = YELLOW if self.flash_t > 0 else (200, 240, 255)
        lbl  = font_big.render("BARREL!", True, col)
        surface.blit(lbl, lbl.get_rect(center=(100, WAVE_TOP_Y + 22)))
        pts  = font_sm.render(f"+{BARREL_PTS_SEC} pts/sec", True, WHITE)
        surface.blit(pts, pts.get_rect(center=(100, WAVE_TOP_Y + 46)))
