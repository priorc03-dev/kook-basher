import pygame
import random
import math
from constants import *
import pixel_art


# ── colour palettes ──────────────────────────────────────────────────────────
KOOK_BASIC_COLOR     = (255, 100, 200)
KOOK_LONGBOARD_COLOR = (180, 230, 100)
KOOK_SUP_COLOR       = (255, 160, 40)
LOCAL_COLOR          = (80, 80, 200)
BOARD_WHITE          = (245, 245, 255)
BOARD_RED            = (200, 40, 40)

BONE_WHITE  = (230, 220, 200)
BLOOD_RED   = (180, 10, 10)
BLOOD_DARK  = (120, 0, 0)

COMIC_PHRASES = ["BAM!", "POW!", "KOOK!", "SHRED!", "LATER KOOK!", "LOCALS ONLY BRAH!"]

LOCAL_TRASH_TALK = [
    "FUCK YOU KOOK",
    "GO BACK TO FLORIDA",
    "THIS IS WHY YOUR\nGIRLFRIEND MAKES\nYOU WATCH",
    "I REMEMBER MY FIRST\nTIME IN THE OCEAN",
]


# ── Death FX ─────────────────────────────────────────────────────────────────
class BloodParticle:
    def __init__(self, x, y):
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(2, 9)
        self.x  = float(x)
        self.y  = float(y)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed - random.uniform(2, 5)
        self.r  = random.randint(3, 8)
        self.life = random.randint(30, 55)
        self.max_life = self.life
        self.color = random.choice([BLOOD_RED, BLOOD_DARK, (200, 20, 20)])

    def update(self):
        self.vy += 0.4   # gravity
        self.x  += self.vx
        self.y  += self.vy
        self.vx *= 0.97
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = int(255 * (self.life / self.max_life))
        r = max(1, self.r - int((1 - self.life / self.max_life) * self.r))
        s = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (r + 1, r + 1), r)
        surface.blit(s, (int(self.x) - r - 1, int(self.y) - r - 1))


def _draw_skeleton(surface, cx, cy, angle_deg):
    """Draw a full pixel-art skeleton centred at (cx, cy), rotated by angle_deg."""
    canvas = pygame.Surface((64, 80), pygame.SRCALPHA)
    bw = BONE_WHITE
    bx, by = 32, 40   # local centre

    # Skull
    pygame.draw.circle(canvas, bw, (bx, by - 24), 13)
    # Eye sockets
    pygame.draw.circle(canvas, BLACK, (bx - 5, by - 26), 4)
    pygame.draw.circle(canvas, BLACK, (bx + 5, by - 26), 4)
    # Nose cavity
    pygame.draw.polygon(canvas, BLACK,
                        [(bx, by - 19), (bx - 2, by - 15), (bx + 2, by - 15)])
    # Teeth (upper jaw)
    for i in range(4):
        tx = bx - 7 + i * 5
        pygame.draw.rect(canvas, bw,  (tx, by - 13, 4, 6))
        pygame.draw.rect(canvas, (40, 40, 40), (tx + 4, by - 13, 1, 6))
    # Jaw line
    pygame.draw.arc(canvas, bw, pygame.Rect(bx - 10, by - 14, 20, 10),
                    math.radians(200), math.radians(340), 2)

    # Spine
    for i in range(5):
        sy = by - 8 + i * 7
        pygame.draw.rect(canvas, bw, (bx - 3, sy, 6, 5), border_radius=1)

    # Ribcage (4 pairs)
    for i in range(4):
        ry = by - 6 + i * 6
        # Left rib
        pygame.draw.arc(canvas, bw,
                        pygame.Rect(bx - 16, ry - 3, 16, 10),
                        math.radians(30), math.radians(150), 2)
        # Right rib
        pygame.draw.arc(canvas, bw,
                        pygame.Rect(bx, ry - 3, 16, 10),
                        math.radians(30), math.radians(150), 2)

    # Pelvis
    pygame.draw.arc(canvas, bw,
                    pygame.Rect(bx - 12, by + 24, 24, 14),
                    math.radians(0), math.radians(180), 3)
    pygame.draw.line(canvas, bw, (bx - 12, by + 31), (bx + 12, by + 31), 2)

    # Left arm (humerus + forearm)
    pygame.draw.line(canvas, bw, (bx - 3, by - 8), (bx - 18, by + 4), 3)
    pygame.draw.line(canvas, bw, (bx - 18, by + 4), (bx - 26, by + 18), 3)
    pygame.draw.circle(canvas, bw, (bx - 26, by + 18), 3)

    # Right arm
    pygame.draw.line(canvas, bw, (bx + 3, by - 8), (bx + 18, by + 4), 3)
    pygame.draw.line(canvas, bw, (bx + 18, by + 4), (bx + 26, by + 18), 3)
    pygame.draw.circle(canvas, bw, (bx + 26, by + 18), 3)

    # Left leg (femur + shin)
    pygame.draw.line(canvas, bw, (bx - 6, by + 31), (bx - 12, by + 50), 4)
    pygame.draw.line(canvas, bw, (bx - 12, by + 50), (bx - 10, by + 66), 3)
    pygame.draw.circle(canvas, bw, (bx - 12, by + 50), 4)

    # Right leg
    pygame.draw.line(canvas, bw, (bx + 6, by + 31), (bx + 12, by + 50), 4)
    pygame.draw.line(canvas, bw, (bx + 12, by + 50), (bx + 10, by + 66), 3)
    pygame.draw.circle(canvas, bw, (bx + 12, by + 50), 4)

    # Blood drips on skeleton
    for _ in range(6):
        drip_x = random.randint(bx - 14, bx + 14)
        drip_y = random.randint(by - 28, by + 40)
        pygame.draw.circle(canvas, BLOOD_RED, (drip_x, drip_y), random.randint(2, 5))

    rotated = pygame.transform.rotate(canvas, angle_deg)
    surface.blit(rotated, rotated.get_rect(center=(cx, cy)))


class KookDeathFX:
    def __init__(self, x, y, launch_dir):
        self.x    = float(x + 16)
        self.y    = float(y + 20)
        self.vx   = launch_dir * random.uniform(4, 8)
        self.vy   = random.uniform(-10, -6)
        self.spin = random.uniform(8, 18) * launch_dir
        self.angle = 0.0
        self.life  = 90
        self.alive = True

        # Blood splash
        self.particles = [BloodParticle(self.x, self.y) for _ in range(22)]
        # Extra drips that fall straight down
        for _ in range(8):
            p = BloodParticle(self.x + random.randint(-10, 10), self.y)
            p.vx = random.uniform(-0.5, 0.5)
            p.vy = random.uniform(-1, 1)
            self.particles.append(p)

    def update(self):
        self.vy   += 0.5
        self.x    += self.vx
        self.y    += self.vy
        self.vx   *= 0.96
        self.angle += self.spin
        self.life  -= 1
        if self.life <= 0:
            self.alive = False
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0]

    def draw(self, surface):
        for p in self.particles:
            p.draw(surface)
        if self.life > 0:
            alpha = min(255, self.life * 4)
            temp = pygame.Surface((200, 200), pygame.SRCALPHA)
            _draw_skeleton(temp, 100, 100, self.angle)
            temp.set_alpha(alpha)
            surface.blit(temp, (int(self.x) - 100, int(self.y) - 100))


# ── Comic popup ──────────────────────────────────────────────────────────────
class ComicPopup:
    def __init__(self, x, y, text=None):
        self.x     = float(x)
        self.y     = float(y)
        self.text  = text or random.choice(COMIC_PHRASES)
        self.life  = 90
        self.max_life = 90
        self.scale = 0.1
        self.alive = True
        self._font_size = 26 if len(self.text) > 6 else 32
        self._font = pygame.font.SysFont("monospace", self._font_size, bold=True)
        self._build_cache()

    def _build_cache(self):
        """Pre-render the comic burst surface."""
        txt_surf = self._font.render(self.text, True, BLACK)
        tw, th = txt_surf.get_size()
        pad = 22
        w = tw + pad * 2
        h = th + pad * 2

        self._surf = pygame.Surface((w + 30, h + 30), pygame.SRCALPHA)
        cx, cy = (w + 30) // 2, (h + 30) // 2

        # Starburst polygon — alternating outer/inner points
        spikes = 14
        pts = []
        for i in range(spikes * 2):
            r = (w // 2 + 14) if i % 2 == 0 else (w // 2 - 4)
            angle = math.radians(i * 180 / spikes - 90)
            pts.append((cx + math.cos(angle) * r, cy + math.sin(angle) * r * 0.85))

        pygame.draw.polygon(self._surf, YELLOW, pts)
        pygame.draw.polygon(self._surf, BLACK,  pts, 3)

        # Inner oval for readability
        pygame.draw.ellipse(self._surf, (255, 255, 180),
                            (cx - tw//2 - 6, cy - th//2 - 4, tw + 12, th + 8))

        # Text with black outline
        for dx, dy in [(-2,0),(2,0),(0,-2),(0,2)]:
            shadow = self._font.render(self.text, True, BLACK)
            self._surf.blit(shadow, (cx - tw//2 + dx, cy - th//2 + dy))
        self._surf.blit(txt_surf, (cx - tw//2, cy - th//2))

        # Speech bubble tail (triangle pointing downward-left toward kook)
        tail = [(cx - 10, cy + h//2 + 4),
                (cx - 30, cy + h//2 + 20),
                (cx + 4,  cy + h//2 + 4)]
        pygame.draw.polygon(self._surf, YELLOW, tail)
        pygame.draw.polygon(self._surf, BLACK,  tail, 2)

        self._w = w + 30
        self._h = h + 30

    def update(self):
        self.life -= 1
        self.y    -= 0.6   # float upward
        self.scale = min(1.0, self.scale + 0.18)
        if self.life <= 0:
            self.alive = False

    def draw(self, surface):
        if not self.alive:
            return
        alpha = min(255, self.life * 6)
        scaled = pygame.transform.scale(
            self._surf,
            (int(self._w * self.scale), int(self._h * self.scale))
        )
        scaled.set_alpha(alpha)
        surface.blit(scaled, scaled.get_rect(
            center=(int(self.x), int(self.y))))


# ── Local trash talk popup ──────────────────────────────────────────────────
class LocalTrashTalkPopup:
    """White speech bubble with trash talk when a local wipes out the player."""
    def __init__(self, x, y, text=None):
        self.x     = float(x)
        self.y     = float(y)
        self.text  = text or random.choice(LOCAL_TRASH_TALK)
        self.life  = 140
        self.max_life = 140
        self.scale = 0.1
        self.alive = True
        self._font = pygame.font.SysFont("Arial", 20, bold=True)
        self._build_cache()

    def _build_cache(self):
        lines = self.text.split("\n")
        line_surfs = [self._font.render(ln, True, BLACK) for ln in lines]
        tw = max(s.get_width() for s in line_surfs)
        lh = self._font.get_height()
        th = lh * len(lines)
        pad = 14
        bw = tw + pad * 2
        bh = th + pad * 2

        self._surf = pygame.Surface((bw + 10, bh + 30), pygame.SRCALPHA)
        ox, oy = (bw + 10) // 2, bh // 2 + 4

        # White rounded rect
        rect = pygame.Rect(ox - bw // 2, oy - bh // 2, bw, bh)
        pygame.draw.rect(self._surf, WHITE, rect, border_radius=10)
        pygame.draw.rect(self._surf, BLACK, rect, 2, border_radius=10)

        # Tail
        tail = [(ox - 8, oy + bh // 2),
                (ox - 20, oy + bh // 2 + 18),
                (ox + 6,  oy + bh // 2)]
        pygame.draw.polygon(self._surf, WHITE, tail)
        pygame.draw.lines(self._surf, BLACK, False,
                          [tail[0], tail[1], tail[2]], 2)

        # Text
        for i, surf in enumerate(line_surfs):
            lx = ox - surf.get_width() // 2
            ly = oy - th // 2 + i * lh
            self._surf.blit(surf, (lx, ly))

        self._w, self._h = self._surf.get_size()

    def update(self):
        self.life -= 1
        self.y    -= 0.4
        self.scale = min(1.0, self.scale + 0.15)
        if self.life <= 0:
            self.alive = False

    def draw(self, surface):
        if not self.alive:
            return
        alpha = min(255, self.life * 5)
        sw = max(1, int(self._w * self.scale))
        sh = max(1, int(self._h * self.scale))
        scaled = pygame.transform.scale(self._surf, (sw, sh))
        scaled.set_alpha(alpha)
        surface.blit(scaled, scaled.get_rect(
            center=(int(self.x), int(self.y))))


# ── Player wipeout blood ──────────────────────────────────────────────────────
class PlayerWipeoutBloodFX:
    """Extra-gory blood spray when a local wipes out the player."""
    def __init__(self, x, y):
        self.alive = True
        # Big arterial spray — lots of fast particles
        self.particles = []
        for _ in range(55):
            p = BloodParticle(x, y)
            p.vx *= 1.8
            p.vy = p.vy * 1.5 - random.uniform(3, 8)
            p.r  = random.randint(4, 12)
            p.life = random.randint(50, 90)
            p.max_life = p.life
            self.particles.append(p)
        # A few giant blobs
        for _ in range(10):
            p = BloodParticle(x + random.randint(-20, 20),
                              y + random.randint(-10, 10))
            p.vx = random.uniform(-3, 3)
            p.vy = random.uniform(-2, 2)
            p.r  = random.randint(10, 18)
            p.life = random.randint(60, 100)
            p.max_life = p.life
            p.color = BLOOD_DARK
            self.particles.append(p)

    def update(self):
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0]
        if not self.particles:
            self.alive = False

    def draw(self, surface):
        for p in self.particles:
            p.draw(surface)


class BloodSplatterFX:
    """Small blood-only burst for a hit that doesn't kill (no skeleton)."""
    def __init__(self, x, y):
        self.alive = True
        self.particles = [BloodParticle(x + 16, y + 20) for _ in range(14)]

    def update(self):
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0]
        if not self.particles:
            self.alive = False

    def draw(self, surface):
        for p in self.particles:
            p.draw(surface)


# ── Base NPC ─────────────────────────────────────────────────────────────────
class NPC:
    WIDTH  = 32
    HEIGHT = 52

    def __init__(self, x, y, speed):
        self.x     = float(x)
        self.y     = float(y)
        self.speed = speed
        self.alive = True
        self.rect  = pygame.Rect(int(self.x), int(self.y), self.WIDTH, self.HEIGHT)
        self.anim_frame = 0
        self.anim_timer = 0

    def update(self, wave, dt):
        self.x -= self.speed
        self._clamp_to_wave(wave)
        self.rect.topleft = (int(self.x), int(self.y))
        self.anim_timer += 1
        if self.anim_timer >= 8:
            self.anim_timer = 0
            self.anim_frame = (self.anim_frame + 1) % 4
        if self.x < -100:
            self.alive = False

    def _clamp_to_wave(self, wave):
        lip_y = wave.get_lip_y(self.x)
        self.y = max(lip_y + 10, min(self.y, WAVE_BTM_Y - self.HEIGHT))

    def draw(self, surface):
        raise NotImplementedError


# ── Kooks ─────────────────────────────────────────────────────────────────────
_RING_COLORS = [
    (220, 50,  50),   # red
    (255, 190, 30),   # yellow
    (50,  160, 220),  # blue
    (50,  200, 100),  # green
    (220, 80,  220),  # purple
]


class BoogieBoarder(NPC):
    """Lies prone on a small board, moves erratically."""
    POINTS = POINTS_KOOK_BASIC
    WIDTH  = 54   # boogie board sprite is landscape (60px wide)
    HEIGHT = 30

    def __init__(self, x, y):
        super().__init__(x, y, KOOK_SPEED_BASE + random.uniform(-0.5, 0.8))
        self.variant   = random.choice(["male", "female"])
        self.vx        = -self.speed
        self.vy        = random.uniform(-1.5, 1.5)
        self.change_t  = random.randint(30, 80)

    def update(self, wave, dt):
        self.change_t -= 1
        if self.change_t <= 0:
            self.change_t = random.randint(40, 90)
            self.vx = random.uniform(-3.5, -0.5)   # mostly left
            self.vy = random.uniform(-2.5, 2.5)
        self.x += self.vx
        self.y += self.vy
        self._clamp_to_wave(wave)
        self.rect.topleft = (int(self.x), int(self.y))
        self.anim_timer += 1
        if self.anim_timer >= 8:
            self.anim_timer = 0
            self.anim_frame = (self.anim_frame + 1) % 4
        if self.x < -120:
            self.alive = False

    def draw(self, surface):
        x, y = int(self.x), int(self.y)
        sprite = pixel_art.get_boogie_boarder(self.variant)
        surface.blit(sprite, (x, y))


class PaddleBoarder(NPC):
    """Stands on a long board holding a SUP paddle, moves right→left with wobble."""
    POINTS = POINTS_KOOK_LONGBOARD
    WIDTH  = 44

    def __init__(self, x, y):
        super().__init__(x, y, KOOK_SPEED_BASE - 0.4)
        self.variant   = random.choice(["male", "female"])
        self.weave_dir = 1
        self.weave_t   = 0

    def update(self, wave, dt):
        self.weave_t += 1
        self.y += math.sin(self.weave_t * 0.04) * 0.9
        super().update(wave, dt)

    def draw(self, surface):
        x, y = int(self.x), int(self.y)
        sprite = pixel_art.get_paddle_boarder(self.variant)
        sprite = pygame.transform.flip(sprite, True, False)
        # Long SUP board
        pygame.draw.rect(surface, (160, 30, 30), (x - 14, y + 42, 74, 11), border_radius=4)
        pygame.draw.rect(surface, BOARD_RED,     (x - 13, y + 43, 72,  9), border_radius=4)
        pygame.draw.rect(surface, (220, 80, 80), (x - 13, y + 43, 72,  3), border_radius=4)
        blit_x = x + 16 - sprite.get_width() // 2
        surface.blit(sprite, (blit_x, y - 22))


class LifesaverKid(NPC):
    """Kid in an inflatable ring, drifts diagonally up the wave (~45° angle)."""
    POINTS = POINTS_KOOK_SUP
    WIDTH  = 36
    HEIGHT = 42

    def __init__(self, x, y):
        # Start near the bottom of the wave, move up-left at ~45°
        speed = KOOK_SPEED_BASE * random.uniform(0.6, 1.1)
        super().__init__(x, WAVE_BTM_Y - random.randint(20, 60), speed)
        self.ring_color = random.choice(_RING_COLORS)
        self.vx = -speed
        self.vy = -speed * random.uniform(0.7, 1.2)   # roughly 45° upward
        self.wobble_phase = random.uniform(0, math.pi * 2)

    def update(self, wave, dt):
        self.wobble_phase += 0.05
        self.x += self.vx + math.sin(self.wobble_phase) * 0.5
        self.y += self.vy
        # Bounce vertically within wave bounds
        lip_y = wave.get_lip_y(self.x)
        if self.y < lip_y + 5:
            self.y = lip_y + 5
            self.vy = abs(self.vy) * 0.6
        if self.y > WAVE_BTM_Y - self.HEIGHT:
            self.y = WAVE_BTM_Y - self.HEIGHT
            self.vy = -abs(self.vy)
        self.rect.topleft = (int(self.x), int(self.y))
        self.anim_timer += 1
        if self.anim_timer >= 8:
            self.anim_timer = 0
            self.anim_frame = (self.anim_frame + 1) % 4
        if self.x < -80:
            self.alive = False

    def draw(self, surface):
        x, y = int(self.x), int(self.y)
        sprite = pixel_art.get_lifesaver_kid(self.ring_color)
        surface.blit(sprite, (x, y))


# ── Locals ────────────────────────────────────────────────────────────────────
LOCAL_SKIN      = (100, 65, 35)    # deep brown
LOCAL_SKIN_MID  = (85, 52, 25)     # shadow tone for muscle definition
LOCAL_SKIN_HIGH = (130, 85, 50)    # highlight tone

class LocalStandard(NPC):
    def __init__(self, x, y):
        super().__init__(x, y, LOCAL_SPEED_BASE + random.uniform(0, 1.5))

    def draw(self, surface):
        x, y = int(self.x), int(self.y)
        state = ["walk_a", "idle", "walk_b", "idle"][self.anim_frame]
        sprite = pixel_art.get_local(False, state)
        sprite = pygame.transform.flip(sprite, True, False)
        # Board (white with blue stripe)
        pygame.draw.rect(surface, (200, 200, 210), (x - 6, y + 40, 46, 9), border_radius=3)
        pygame.draw.rect(surface, BOARD_WHITE, (x - 5, y + 41, 44, 7), border_radius=3)
        pygame.draw.rect(surface, (100, 180, 255), (x - 5, y + 41, 44, 2), border_radius=3)
        blit_x = x + 16 - sprite.get_width() // 2
        surface.blit(sprite, (blit_x, y - 22))


class LocalAggro(LocalStandard):
    def __init__(self, x, y, player_ref):
        super().__init__(x, y)
        self.speed += 0.5
        self.player = player_ref

    def update(self, wave, dt):
        dy = self.player.y - self.y
        self.y += dy * 0.04
        super().update(wave, dt)

    def draw(self, surface):
        x, y = int(self.x), int(self.y)
        state = ["walk_a", "idle", "walk_b", "idle"][self.anim_frame]
        sprite = pixel_art.get_local(True, state)
        sprite = pygame.transform.flip(sprite, True, False)
        # Board (white with red stripe — aggro local)
        pygame.draw.rect(surface, (180, 180, 190), (x - 6, y + 40, 46, 9), border_radius=3)
        pygame.draw.rect(surface, BOARD_WHITE, (x - 5, y + 41, 44, 7), border_radius=3)
        pygame.draw.rect(surface, (220, 60, 60), (x - 5, y + 41, 44, 2), border_radius=3)
        blit_x = x + 16 - sprite.get_width() // 2
        surface.blit(sprite, (blit_x, y - 22))
        # Red anger aura pulsing
        pulse = int(abs(pygame.time.get_ticks() % 600 - 300) / 300 * 30)
        aura = pygame.Surface((self.WIDTH + 30 + pulse, self.HEIGHT + 30 + pulse), pygame.SRCALPHA)
        pygame.draw.ellipse(aura, (255, 30, 0, 30), aura.get_rect().inflate(-4, -4))
        surface.blit(aura, (x - 15 - pulse//2, y - 15 - pulse//2))


# ── Spawner ───────────────────────────────────────────────────────────────────
class NPCSpawner:
    def __init__(self, player_ref):
        self.player     = player_ref
        self.npcs       = []
        self.death_fx   = []
        self.comic_fx   = []
        self.player_blood_fx = []
        self.timer      = 0
        self.interval   = 120

    def update(self, wave, difficulty, dt, speed_mult=1.0):
        self.timer += 1
        spawn_interval = max(40, self.interval - int(difficulty * 10))
        if self.timer >= spawn_interval:
            self.timer = 0
            self._spawn(wave, difficulty)

        for npc in self.npcs:
            npc.update(wave, dt)
            # Speed boost from player pumping — NPCs come faster
            if speed_mult > 1.05:
                npc.x -= (speed_mult - 1.0) * 1.5
        self.npcs = [n for n in self.npcs if n.alive]

        for fx in self.death_fx:
            fx.update()
        self.death_fx = [fx for fx in self.death_fx if fx.alive]

        for fx in self.comic_fx:
            fx.update()
        self.comic_fx = [fx for fx in self.comic_fx if fx.alive]

        for fx in self.player_blood_fx:
            fx.update()
        self.player_blood_fx = [fx for fx in self.player_blood_fx if fx.alive]

    def _spawn(self, wave, difficulty):
        y = random.randint(
            int(wave.get_lip_y() + WAVE_LIP_H + 10),
            WAVE_BTM_Y - 60
        )
        x = SPAWN_X
        roll = random.random()
        if roll < 0.30:
            self.npcs.append(BoogieBoarder(x, y))
        elif roll < 0.55:
            self.npcs.append(PaddleBoarder(x, y))
        elif roll < 0.68:
            self.npcs.append(LifesaverKid(x, y))
        elif roll < 0.84:
            self.npcs.append(LocalStandard(x, y))
        else:
            self.npcs.append(LocalAggro(x, y, self.player))

        if difficulty > 2 and random.random() < 0.15:
            for i in range(1, 3):
                self.npcs.append(
                    LocalStandard(x + i * 70, y + random.randint(-20, 20)))

    def check_collisions(self, player):
        kook_types = (BoogieBoarder, PaddleBoarder, LifesaverKid)
        for npc in self.npcs[:]:
            if isinstance(npc, (LocalStandard, LocalAggro)):
                # Locals always wipeout on contact
                if npc.rect.colliderect(player.rect):
                    prev = player.lives
                    player.wipeout()
                    if player.lives < prev:
                        self.player_blood_fx.append(
                            PlayerWipeoutBloodFX(player.x + 16, player.y + 20))
                        # Trash talk speech bubble from the local
                        self.comic_fx.append(
                            LocalTrashTalkPopup(npc.x + 16, npc.y - 40))
            elif isinstance(npc, kook_types):
                if (player.punch_hitbox
                        and not player.punch_spent
                        and player.punch_hitbox.colliderect(npc.rect)):
                    # Punched — kill the kook
                    self._kill_kook(npc, player)
                    player.punch_spent = True
                elif (npc.rect.colliderect(player.rect)
                      and player.state not in ("wiping_out",)
                      and player.invincible_timer <= 0):
                    # Walked into a kook without punching — lose a board
                    prev = player.lives
                    player.wipeout()
                    if player.lives < prev:
                        self.player_blood_fx.append(
                            PlayerWipeoutBloodFX(player.x + 16, player.y + 20))
                        self.death_fx.append(
                            BloodSplatterFX(npc.x, npc.y))
                        npc.alive = False

    def _kill_kook(self, npc, player):
        player.register_punch()
        player.add_score(npc.POINTS)
        npc.alive = False
        launch_dir = player.facing
        self.death_fx.append(KookDeathFX(npc.x, npc.y, launch_dir))
        try:
            from sound import sounds as _sfx
            _sfx.play("punch")
            _sfx.play("kook_die")
        except Exception:
            pass
        # Comic speech bubble above the player
        self.comic_fx.append(ComicPopup(player.x + 20, player.y - 30))

    def draw(self, surface):
        for fx in self.player_blood_fx:
            fx.draw(surface)
        for fx in self.death_fx:
            fx.draw(surface)
        for npc in self.npcs:
            npc.draw(surface)
        for fx in self.comic_fx:
            fx.draw(surface)
