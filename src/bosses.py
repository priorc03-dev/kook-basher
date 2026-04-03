"""
bosses.py — Boss encounter system.

Bosses spawn every 50k points. Regular NPCs clear out, music changes,
and the player must punch the boss multiple times to defeat it.
"""
import pygame
import math
import random
from constants import *
import pixel_art

# Boss spawning is now wave-based (controlled by main.py)

# Movie pitches for The Manager
MOVIE_PITCHES = [
    "SHARKNADO 12:\nNOW WITH BEES",
    "JAWS BUT\nIN SPACE",
    "BAYWATCH:\nTHE MUSICAL",
    "SURF'S UP 3:\nPENGUIN REVENGE",
    "THE WAVE:\nA LOVE STORY",
    "POINT BREAK\nBUT ANIME",
]


# ── Projectile ────────────────────────────────────────────────────────────────
class Projectile:
    def __init__(self, x, y, vx, vy, radius=6, color=(255, 255, 255), shape="circle"):
        self.x, self.y = float(x), float(y)
        self.vx, self.vy = float(vx), float(vy)
        self.radius = radius
        self.color = color
        self.shape = shape
        self.alive = True
        self.age = 0
        self.rect = pygame.Rect(int(x) - radius, int(y) - radius,
                                radius * 2, radius * 2)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.age += 1
        self.rect.center = (int(self.x), int(self.y))
        if (self.x < -60 or self.x > SCREEN_W + 60
                or self.y < -60 or self.y > SCREEN_H + 60):
            self.alive = False

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        if self.shape == "bubble":
            s = pygame.Surface((self.radius * 2 + 4, self.radius * 2 + 4),
                               pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, 140),
                               (self.radius + 2, self.radius + 2), self.radius)
            pygame.draw.circle(s, (255, 255, 255, 80),
                               (self.radius, self.radius), self.radius // 2)
            surface.blit(s, (ix - self.radius - 2, iy - self.radius - 2))
        elif self.shape == "card":
            r = pygame.Surface((16, 10), pygame.SRCALPHA)
            r.fill((*self.color, 220))
            rot = pygame.transform.rotate(r, self.age * 12)
            surface.blit(rot, rot.get_rect(center=(ix, iy)))
        else:
            pygame.draw.circle(surface, self.color, (ix, iy), self.radius)


# ── Boss base class ───────────────────────────────────────────────────────────
class Boss:
    WIDTH  = 64
    HEIGHT = 80

    def __init__(self, hp, speed, name):
        self.hp      = hp
        self.max_hp  = hp
        self.x       = float(SCREEN_W + 80)
        self.y       = float(WAVE_TOP_Y + WAVE_LIP_H + 80)
        self.speed   = speed
        self.name    = name
        self.alive   = True
        self.hit_cd  = 0       # hit cooldown frames
        self.flash   = 0       # damage flash frames
        self.state   = "entering"
        self.timer   = 0
        self.attack_timer = 0
        self.projectiles  = []
        self.rect    = pygame.Rect(int(self.x), int(self.y),
                                   self.WIDTH, self.HEIGHT)
        self._death_timer = 0
        self._font   = pygame.font.SysFont("Arial", 16, bold=True)
        # 3-phase system: each phase resets HP, cycles get faster
        self.boss_phase   = 1   # 1, 2, 3
        self.MAX_PHASES   = 3
        self.phase_speed  = 1.0 # multiplier for cycle timers (lower = faster)

    def update(self, player, wave, dt):
        self.timer += 1
        self.hit_cd = max(0, self.hit_cd - 1)
        self.flash  = max(0, self.flash - 1)

        if self.state == "entering":
            # Slide in from right
            target_x = SCREEN_W - 160
            self.x -= 3
            if self.x <= target_x:
                self.x = target_x
                self.state = "fighting"
                self.attack_timer = 60
        elif self.state == "fighting":
            # Phase timer ticks faster in later phases
            self._phase_tick = 1.0 / self.phase_speed  # 1.0 → 1.33 → 2.0
            self._fight(player, wave, dt)
        elif self.state == "dying":
            self._death_timer += 1
            if self._death_timer > 90:
                self.alive = False

        # Update projectiles
        for p in self.projectiles:
            p.update()
        self.projectiles = [p for p in self.projectiles if p.alive]

        # Clamp to wave area
        lip_y = wave.get_lip_y(self.x) if hasattr(wave, 'get_lip_y') else WAVE_TOP_Y
        self.y = max(lip_y, min(self.y, WAVE_BTM_Y - self.HEIGHT))
        self.rect.topleft = (int(self.x), int(self.y))

    def _fight(self, player, wave, dt):
        """Override in subclasses for unique behavior."""
        pass

    def take_hit(self):
        if self.hit_cd > 0 or self.state != "fighting":
            return False
        self.hp -= 1
        self.hit_cd = 30
        self.flash = 15
        if self.hp <= 0:
            if self.boss_phase < self.MAX_PHASES:
                # Advance to next phase — reset HP, speed up cycles
                self.boss_phase += 1
                self.hp = self.max_hp
                self.flash = 30  # longer flash to signal phase change
                self.phase_speed = 1.0 - (self.boss_phase - 1) * 0.25  # 1.0 → 0.75 → 0.5
                self.projectiles.clear()
                self._on_phase_change()
            else:
                # All 3 phases done — actually die
                self.state = "dying"
                self._death_timer = 0
        return True

    def _on_phase_change(self):
        """Called when boss enters a new phase. Override for custom behavior."""
        pass

    def check_punch(self, player):
        """Check if player's punch hitbox connects."""
        if (player.punch_hitbox
                and not player.punch_spent
                and self.state == "fighting"
                and player.punch_hitbox.colliderect(self.rect)):
            if self.take_hit():
                player.punch_spent = True
                return True
        return False

    def check_body_collision(self, player):
        """Check if boss body hits player."""
        if (self.state == "fighting"
                and self.rect.colliderect(player.rect)
                and player.state not in ("wiping_out",)
                and player.invincible_timer <= 0):
            return True
        return False

    def check_projectile_collision(self, player):
        """Check if any projectile hits player."""
        if player.state == "wiping_out" or player.invincible_timer > 0:
            return False
        for p in self.projectiles:
            if p.rect.colliderect(player.rect):
                p.alive = False
                return True
        return False

    def draw(self, surface):
        if self.state == "dying":
            self._draw_death(surface)
            return
        self._draw_sprite(surface)
        # Damage flash
        if self.flash > 0 and self.flash % 4 < 2:
            flash_s = pygame.Surface((self.WIDTH + 10, self.HEIGHT + 10),
                                     pygame.SRCALPHA)
            flash_s.fill((255, 255, 255, 120))
            surface.blit(flash_s, (int(self.x) - 5, int(self.y) - 5))
        # Projectiles
        for p in self.projectiles:
            p.draw(surface)

    def _draw_sprite(self, surface):
        """Override in subclasses."""
        pygame.draw.rect(surface, (255, 0, 0),
                         (int(self.x), int(self.y), self.WIDTH, self.HEIGHT))

    def _draw_death(self, surface):
        """Spinning, shrinking, fading death animation."""
        t = self._death_timer
        # Get the sprite surface — just draw a colored rect as fallback
        s = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
        self._draw_sprite_to(s)
        spin = t * 12
        scale = max(0.1, 1.0 - t / 90)
        sw = max(1, int(self.WIDTH * scale))
        sh = max(1, int(self.HEIGHT * scale))
        scaled = pygame.transform.scale(s, (sw, sh))
        rotated = pygame.transform.rotate(scaled, spin)
        rotated.set_alpha(max(0, 255 - t * 4))
        cx = int(self.x) + self.WIDTH // 2
        cy = int(self.y) + self.HEIGHT // 2 - t
        surface.blit(rotated, rotated.get_rect(center=(cx, cy)))

    def _draw_sprite_to(self, surface):
        """Draw sprite onto a given surface (for death anim). Override."""
        surface.fill((200, 50, 50))

    def draw_health_bar(self, surface):
        """Draw boss health bar at top of screen with phase indicators."""
        bar_w = 300
        bar_h = 18
        bx = (SCREEN_W - bar_w) // 2
        by = 12
        # Background
        pygame.draw.rect(surface, (40, 40, 40), (bx - 2, by - 2, bar_w + 4, bar_h + 4))
        # HP fill
        fill = int(bar_w * self.hp / self.max_hp)
        phase_colors = {1: (220, 40, 40), 2: (240, 140, 30), 3: (200, 40, 200)}
        color = phase_colors.get(self.boss_phase, (220, 40, 40))
        pygame.draw.rect(surface, color, (bx, by, fill, bar_h))
        pygame.draw.rect(surface, (255, 255, 255), (bx, by, bar_w, bar_h), 2)
        # Phase pips
        for i in range(self.MAX_PHASES):
            px = bx + bar_w + 8 + i * 16
            pip_col = (255, 255, 255) if i < self.boss_phase else (60, 60, 60)
            pygame.draw.circle(surface, pip_col, (px, by + bar_h // 2), 5)
            pygame.draw.circle(surface, (200, 200, 200), (px, by + bar_h // 2), 5, 1)
        # Name + phase
        label = self._font.render(f"{self.name}  PHASE {self.boss_phase}", True, (255, 255, 255))
        surface.blit(label, label.get_rect(center=(SCREEN_W // 2, by + bar_h + 12)))


# ── 1. Mega Local ─────────────────────────────────────────────────────────────
#
# 3-phase cycle:
#   ROAM   (5s / 300 frames) — moves around the wave, punchable
#   CHARGE (5s / 300 frames) — stops, powers up (glows), body is dangerous
#   THROW  (3s / 180 frames) — throws fish in random directions
#
_ML_ROAM_DUR   = 300
_ML_CHARGE_DUR = 300
_ML_THROW_DUR  = 180

class MegaLocal(Boss):
    WIDTH  = 80
    HEIGHT = 100

    def __init__(self):
        super().__init__(hp=8, speed=3.5, name="MEGA LOCAL")
        self._phase = "roam"       # roam | charge | throw
        self._phase_timer = _ML_ROAM_DUR
        self._roam_vx = -2.0
        self._roam_vy = 1.5
        self._glow = 0.0          # charge glow intensity 0–1
        self._throw_cd = 0

    def _fight(self, player, wave, dt):
        self._phase_timer -= getattr(self, '_phase_tick', 1)

        if self._phase == "roam":
            self._do_roam(player, wave)
            if self._phase_timer <= 0:
                self._phase = "charge"
                self._phase_timer = _ML_CHARGE_DUR
                self._glow = 0.0

        elif self._phase == "charge":
            self._do_charge(player)
            if self._phase_timer <= 0:
                self._phase = "throw"
                self._phase_timer = _ML_THROW_DUR
                self._throw_cd = 0

        elif self._phase == "throw":
            self._do_throw(player)
            if self._phase_timer <= 0:
                self._phase = "roam"
                self._phase_timer = _ML_ROAM_DUR

    def _do_roam(self, player, wave):
        self.x += self._roam_vx
        self.y += self._roam_vy
        if self.x < PLAYER_X_MIN + 50:
            self._roam_vx = abs(self._roam_vx)
        elif self.x > SCREEN_W - 120:
            self._roam_vx = -abs(self._roam_vx)
        if self.y < WAVE_TOP_Y + WAVE_LIP_H:
            self._roam_vy = abs(self._roam_vy)
        elif self.y > WAVE_BTM_Y - self.HEIGHT:
            self._roam_vy = -abs(self._roam_vy)
        if random.random() < 0.02:
            self._roam_vx = random.uniform(-3, 3)
            self._roam_vy = random.uniform(-2, 2)

    def _do_charge(self, player):
        self._glow = min(1.0, self._glow + 1.0 / _ML_CHARGE_DUR)
        self.x += random.uniform(-2, 2) * self._glow
        self.y += random.uniform(-1, 1) * self._glow

    def _do_throw(self, player):
        self._throw_cd -= getattr(self, '_phase_tick', 1)
        if self._throw_cd <= 0:
            for _ in range(2):
                angle = random.uniform(0, math.pi * 2)
                speed = random.uniform(4, 9)
                self.projectiles.append(Projectile(
                    self.x + self.WIDTH // 2, self.y + self.HEIGHT // 2,
                    math.cos(angle) * speed, math.sin(angle) * speed,
                    radius=10, color=(120, 140, 180), shape="circle"))
            self._throw_cd = 10

    def _draw_sprite(self, surface):
        if self.hit_cd > 0 and self.hit_cd % 4 < 2:
            return
        ix, iy = int(self.x), int(self.y)
        sprite = pixel_art.get_local(True, "idle")
        big = pygame.transform.scale(sprite, (self.WIDTH, self.HEIGHT - 20))

        board_y = iy + self.HEIGHT - 20
        pygame.draw.rect(surface, (200, 200, 210),
                         (ix - 8, board_y, self.WIDTH + 16, 14), border_radius=6)
        pygame.draw.rect(surface, (240, 240, 250),
                         (ix - 6, board_y + 2, self.WIDTH + 12, 5), border_radius=4)
        pygame.draw.line(surface, (200, 40, 40),
                         (ix, board_y + 7), (ix + self.WIDTH, board_y + 7), 2)
        surface.blit(big, (ix, iy))

        if self._phase == "charge" and self._glow > 0.1:
            glow_s = pygame.Surface((self.WIDTH + 40, self.HEIGHT + 40), pygame.SRCALPHA)
            pygame.draw.ellipse(glow_s, (255, 60, 30, int(self._glow * 120)),
                                (0, 0, self.WIDTH + 40, self.HEIGHT + 40))
            surface.blit(glow_s, (ix - 20, iy - 20))

    def _draw_sprite_to(self, surface):
        sprite = pixel_art.get_local(True, "idle")
        big = pygame.transform.scale(sprite, (surface.get_width(), surface.get_height()))
        surface.blit(big, (0, 0))


# ── 2. Mega Kook ──────────────────────────────────────────────────────────────
# Cycle: WOBBLE (punchable, wobbles around) → TANTRUM (spins, dangerous)
#        → SPAWN (throws boogie boards in all directions)
_MK_WOBBLE_DUR  = 300
_MK_TANTRUM_DUR = 240
_MK_SPAWN_DUR   = 180

class MegaKook(Boss):
    WIDTH  = 80
    HEIGHT = 100

    def __init__(self):
        super().__init__(hp=10, speed=2.0, name="MEGA KOOK")
        self._phase = "wobble"
        self._phase_timer = _MK_WOBBLE_DUR
        self._wobble_t = 0.0
        self._glow = 0.0
        self._throw_cd = 0
        self._spin = 0.0
        self._status_font = pygame.font.SysFont("Arial", 14, bold=True)

    def _fight(self, player, wave, dt):
        self._phase_timer -= getattr(self, '_phase_tick', 1)

        if self._phase == "wobble":
            self._wobble_t += 0.04
            self.x += math.sin(self._wobble_t * 0.7) * 2.5
            self.y += math.cos(self._wobble_t) * 2.0
            self.x = max(PLAYER_X_MIN + 80, min(self.x, SCREEN_W - 100))
            if self._phase_timer <= 0:
                self._phase = "tantrum"
                self._phase_timer = _MK_TANTRUM_DUR
                self._glow = 0.0
                self._spin = 0.0

        elif self._phase == "tantrum":
            self._glow = min(1.0, self._glow + 1.0 / _MK_TANTRUM_DUR)
            self._spin += 6
            self.x += random.uniform(-3, 3) * self._glow
            self.y += random.uniform(-2, 2) * self._glow
            if self._phase_timer <= 0:
                self._phase = "spawn"
                self._phase_timer = _MK_SPAWN_DUR
                self._throw_cd = 0

        elif self._phase == "spawn":
            self._throw_cd -= getattr(self, '_phase_tick', 1)
            if self._throw_cd <= 0:
                for _ in range(4):
                    angle = random.uniform(0, math.pi * 2)
                    speed = random.uniform(4, 8)
                    self.projectiles.append(Projectile(
                        self.x + self.WIDTH // 2, self.y + self.HEIGHT // 2,
                        math.cos(angle) * speed, math.sin(angle) * speed,
                        radius=12, color=(255, 150, 200), shape="circle"))
                self._throw_cd = 12
            if self._phase_timer <= 0:
                self._phase = "wobble"
                self._phase_timer = _MK_WOBBLE_DUR

    def _draw_sprite(self, surface):
        if self.hit_cd > 0 and self.hit_cd % 4 < 2:
            return
        ix, iy = int(self.x), int(self.y)
        sprite = pixel_art.get_kook("male", "idle")
        big = pygame.transform.scale(sprite, (self.WIDTH, self.HEIGHT - 20))

        board_y = iy + self.HEIGHT - 18
        pygame.draw.rect(surface, (240, 140, 40),
                         (ix - 6, board_y, self.WIDTH + 12, 12), border_radius=5)
        pygame.draw.rect(surface, (255, 180, 80),
                         (ix - 4, board_y + 2, self.WIDTH + 8, 4), border_radius=3)

        if self._phase == "tantrum":
            big = pygame.transform.rotate(big, self._spin)
            glow_s = pygame.Surface((self.WIDTH + 40, self.HEIGHT + 40), pygame.SRCALPHA)
            pygame.draw.ellipse(glow_s, (255, 100, 200, int(self._glow * 100)),
                                (0, 0, self.WIDTH + 40, self.HEIGHT + 40))
            surface.blit(glow_s, (ix - 20, iy - 20))
            surface.blit(big, big.get_rect(center=(ix + self.WIDTH // 2, iy + self.HEIGHT // 2 - 10)))
        else:
            surface.blit(big, (ix, iy))

    def _draw_sprite_to(self, surface):
        sprite = pixel_art.get_kook("male", "idle")
        big = pygame.transform.scale(sprite, (surface.get_width(), surface.get_height()))
        surface.blit(big, (0, 0))


# ── 3. Sharkington ────────────────────────────────────────────────────────────
# Cycle: PATROL (swims back and forth, punchable) → SUBMERGE (sinks down, invulnerable)
#        → LUNGE (rockets toward player position, dangerous)
_SK_PATROL_DUR   = 300
_SK_SUBMERGE_DUR = 150
_SK_LUNGE_DUR    = 120

class Sharkington(Boss):
    WIDTH  = 120
    HEIGHT = 60

    def __init__(self):
        super().__init__(hp=6, speed=5.0, name="SHARKINGTON")
        self._phase = "patrol"
        self._phase_timer = _SK_PATROL_DUR
        self._patrol_dir = -1
        self._lunge_vx = 0
        self._lunge_vy = 0
        self._target_x = 0
        self._target_y = 0
        self._submerge_alpha = 255
        self._status_font = pygame.font.SysFont("Arial", 14, bold=True)

    def _fight(self, player, wave, dt):
        self._phase_timer -= getattr(self, '_phase_tick', 1)

        if self._phase == "patrol":
            self.x += self._patrol_dir * 3.5
            if self.x > SCREEN_W - 140:
                self._patrol_dir = -1
            elif self.x < 200:
                self._patrol_dir = 1
            # Drift toward player Y
            if self.y < player.y - 15:
                self.y += 1.0
            elif self.y > player.y + 15:
                self.y -= 1.0
            if self._phase_timer <= 0:
                self._phase = "submerge"
                self._phase_timer = _SK_SUBMERGE_DUR
                self._submerge_alpha = 255
                self._target_x = player.x
                self._target_y = player.y

        elif self._phase == "submerge":
            # Fade out and reposition behind player
            self._submerge_alpha = max(40, int(255 * self._phase_timer / _SK_SUBMERGE_DUR))
            # Slowly move toward target
            self.x += (self._target_x + 200 - self.x) * 0.03
            self.y += (self._target_y - self.y) * 0.03
            if self._phase_timer <= 0:
                self._phase = "lunge"
                self._phase_timer = _SK_LUNGE_DUR
                dx = player.x - self.x
                dy = player.y - self.y
                dist = max(1, math.sqrt(dx * dx + dy * dy))
                lunge_spd = 12 * getattr(self, '_phase_tick', 1)
                self._lunge_vx = dx / dist * lunge_spd
                self._lunge_vy = dy / dist * lunge_spd
                self._submerge_alpha = 255

        elif self._phase == "lunge":
            self.x += self._lunge_vx
            self.y += self._lunge_vy
            self._lunge_vx *= 0.96
            self._lunge_vy *= 0.96
            if self._phase_timer <= 0 or abs(self._lunge_vx) < 0.5:
                self._phase = "patrol"
                self._phase_timer = _SK_PATROL_DUR

    def _draw_sprite(self, surface):
        if self.hit_cd > 0 and self.hit_cd % 4 < 2:
            return
        sprite = pixel_art.get_sharkington("angry" if self._phase == "lunge" else "idle")
        big = pygame.transform.scale(sprite, (self.WIDTH, self.HEIGHT))
        if self._lunge_vx > 0 or (self._phase == "patrol" and self._patrol_dir == 1):
            big = pygame.transform.flip(big, True, False)
        if self._phase == "submerge":
            big.set_alpha(self._submerge_alpha)
        surface.blit(big, (int(self.x), int(self.y)))

        if self._phase == "submerge":
            fy = int(self.y) + self.HEIGHT - 5
            for i in range(3):
                fx = int(self.x) + self.WIDTH // 2 + i * 8
                pygame.draw.polygon(surface, (100, 110, 120),
                                    [(fx, fy), (fx + 5, fy - 12), (fx + 10, fy)])

    def _draw_sprite_to(self, surface):
        sprite = pixel_art.get_sharkington("idle")
        big = pygame.transform.scale(sprite, (surface.get_width(), surface.get_height()))
        surface.blit(big, (0, 0))


# ── 4. Mermpeople ─────────────────────────────────────────────────────────────
# Cycle: SWIM (figure-8, punchable) → SING (stops, siren song glow, dangerous)
#        → BUBBLES (shoots bubble spreads)
_MP_SWIM_DUR    = 300
_MP_SING_DUR    = 240
_MP_BUBBLE_DUR  = 180

class Mermpeople(Boss):
    WIDTH  = 56
    HEIGHT = 90

    def __init__(self):
        super().__init__(hp=8, speed=3.0, name="MERMPEOPLE")
        self._phase = "swim"
        self._phase_timer = _MP_SWIM_DUR
        self._wave_t = 0.0
        self._glow = 0.0
        self._bubble_cd = 0
        self._status_font = pygame.font.SysFont("Arial", 14, bold=True)

    def _fight(self, player, wave, dt):
        self._phase_timer -= getattr(self, '_phase_tick', 1)

        if self._phase == "swim":
            self._wave_t += 0.03
            cx = SCREEN_W - 200 + math.sin(self._wave_t * 0.6) * 150
            cy = (WAVE_TOP_Y + WAVE_BTM_Y) / 2 + math.sin(self._wave_t * 1.2) * 100
            self.x += (cx - self.x) * 0.05
            self.y += (cy - self.y) * 0.05
            if self._phase_timer <= 0:
                self._phase = "sing"
                self._phase_timer = _MP_SING_DUR
                self._glow = 0.0

        elif self._phase == "sing":
            self._glow = min(1.0, self._glow + 1.0 / _MP_SING_DUR)
            # Slight float
            self.y += math.sin(self._wave_t) * 0.5
            self._wave_t += 0.05
            if self._phase_timer <= 0:
                self._phase = "bubbles"
                self._phase_timer = _MP_BUBBLE_DUR
                self._bubble_cd = 0

        elif self._phase == "bubbles":
            self._bubble_cd -= getattr(self, '_phase_tick', 1)
            if self._bubble_cd <= 0:
                for ang in [-0.5, -0.25, 0, 0.25, 0.5]:
                    spd = random.uniform(4, 6)
                    self.projectiles.append(Projectile(
                        self.x + self.WIDTH // 2, self.y + 30,
                        -spd * math.cos(ang), spd * math.sin(ang),
                        radius=8, color=(100, 220, 255), shape="bubble"))
                self._bubble_cd = 18
            if self._phase_timer <= 0:
                self._phase = "swim"
                self._phase_timer = _MP_SWIM_DUR

    def _draw_sprite(self, surface):
        if self.hit_cd > 0 and self.hit_cd % 4 < 2:
            return
        ix, iy = int(self.x), int(self.y)
        sprite = pixel_art.get_mermpeople("idle")
        big = pygame.transform.scale(sprite, (self.WIDTH, self.HEIGHT))

        if self._phase == "sing" and self._glow > 0.1:
            glow_s = pygame.Surface((self.WIDTH + 60, self.HEIGHT + 60), pygame.SRCALPHA)
            pygame.draw.ellipse(glow_s, (200, 100, 255, int(self._glow * 80)),
                                (0, 0, self.WIDTH + 60, self.HEIGHT + 60))
            surface.blit(glow_s, (ix - 30, iy - 30))
            _nf = pygame.font.SysFont("Arial", 16)
            for i in range(3):
                nx = ix + 20 + int(math.sin(self._wave_t + i * 2) * 30)
                ny = iy - 20 - i * 15
                surface.blit(_nf.render("♪", True, (220, 150, 255)), (nx, ny))

        surface.blit(big, (ix, iy))

    def _draw_sprite_to(self, surface):
        sprite = pixel_art.get_mermpeople("idle")
        big = pygame.transform.scale(sprite, (surface.get_width(), surface.get_height()))
        surface.blit(big, (0, 0))


# ── 5. The Manager ────────────────────────────────────────────────────────────
# Cycle: SCHMOOZE (walks around, punchable) → PHONE CALL (stops, invulnerable, summons)
#        → PITCH (throws business cards + movie idea bubble)
_TM_SCHMOOZE_DUR = 300
_TM_PHONE_DUR    = 240
_TM_PITCH_DUR    = 180

class TheManager(Boss):
    WIDTH  = 60
    HEIGHT = 85

    def __init__(self):
        super().__init__(hp=7, speed=2.5, name="THE MANAGER")
        self._phase = "schmooze"
        self._phase_timer = _TM_SCHMOOZE_DUR
        self._patrol_dir = -1
        self._card_cd = 0
        self._pitch_text = ""
        self._pitch_font = pygame.font.SysFont("Arial", 14, bold=True)
        self._status_font = pygame.font.SysFont("Arial", 14, bold=True)

    def _fight(self, player, wave, dt):
        self._phase_timer -= getattr(self, '_phase_tick', 1)

        if self._phase == "schmooze":
            self.x += self._patrol_dir * 2.0
            if self.x > SCREEN_W - 100:
                self._patrol_dir = -1
            elif self.x < 250:
                self._patrol_dir = 1
            if self.y < player.y - 30:
                self.y += 1.0
            elif self.y > player.y + 30:
                self.y -= 1.0
            if self._phase_timer <= 0:
                self._phase = "phone"
                self._phase_timer = _TM_PHONE_DUR

        elif self._phase == "phone":
            # Stands still, on the phone
            self.x += random.uniform(-0.5, 0.5)
            if self._phase_timer <= 0:
                self._phase = "pitch"
                self._phase_timer = _TM_PITCH_DUR
                self._pitch_text = random.choice(MOVIE_PITCHES)
                self._card_cd = 0

        elif self._phase == "pitch":
            # Throw business cards while pitching
            self._card_cd -= getattr(self, '_phase_tick', 1)
            if self._card_cd <= 0:
                for _ in range(3):
                    angle = random.uniform(-1.0, 1.0)
                    spd = random.uniform(5, 9)
                    self.projectiles.append(Projectile(
                        self.x, self.y + 30,
                        -spd * math.cos(angle), spd * math.sin(angle),
                        radius=6, color=(240, 240, 230), shape="card"))
                self._card_cd = 12
            if self._phase_timer <= 0:
                self._phase = "schmooze"
                self._phase_timer = _TM_SCHMOOZE_DUR

    def _draw_sprite(self, surface):
        if self.hit_cd > 0 and self.hit_cd % 4 < 2:
            return
        ix, iy = int(self.x), int(self.y)
        sprite = pixel_art.get_manager("idle")
        big = pygame.transform.scale(sprite, (self.WIDTH, self.HEIGHT))
        if self._patrol_dir == 1:
            big = pygame.transform.flip(big, True, False)
        surface.blit(big, (ix, iy))

        if self._phase == "phone":
            phone_s = pygame.Surface((20, 30), pygame.SRCALPHA)
            pygame.draw.rect(phone_s, (40, 40, 40), (2, 0, 16, 28), border_radius=3)
            pygame.draw.rect(phone_s, (80, 180, 255), (4, 3, 12, 18))
            surface.blit(phone_s, (ix + self.WIDTH - 5, iy + 10))

        if self._phase == "pitch" and self._pitch_text:
            self._draw_pitch(surface)

    def _draw_pitch(self, surface):
        lines = self._pitch_text.split("\n")
        line_surfs = [self._pitch_font.render(ln, True, (0, 0, 0)) for ln in lines]
        tw = max(s.get_width() for s in line_surfs)
        lh = self._pitch_font.get_height()
        th = lh * len(lines)
        pad = 10
        bw, bh = tw + pad * 2, th + pad * 2
        bx = int(self.x) + self.WIDTH // 2 - bw // 2
        by = int(self.y) - bh - 12
        pygame.draw.rect(surface, (255, 255, 255),
                         (bx, by, bw, bh), border_radius=8)
        pygame.draw.rect(surface, (0, 0, 0),
                         (bx, by, bw, bh), 2, border_radius=8)
        for i, ls in enumerate(line_surfs):
            surface.blit(ls, (bx + pad, by + pad + i * lh))

    def _draw_sprite_to(self, surface):
        sprite = pixel_art.get_manager("idle")
        big = pygame.transform.scale(sprite, (surface.get_width(), surface.get_height()))
        surface.blit(big, (0, 0))


# ── Boss Manager ──────────────────────────────────────────────────────────────
BOSS_CLASSES = [MegaLocal, MegaKook, Sharkington, Mermpeople, TheManager]

class BossManager:
    """Manages boss encounters — wave-based with random order."""

    def __init__(self):
        self.boss            = None
        self.active          = False
        self.state           = "idle"
        self.state_timer     = 0
        self._boss_queue     = list(BOSS_CLASSES)
        random.shuffle(self._boss_queue)
        self._bosses_beaten  = 0
        self._intro_font     = pygame.font.SysFont("Arial", 40, bold=True)
        self._victory_font   = pygame.font.SysFont("Arial", 36, bold=True)
        self.score_bonus     = 0

    def should_spawn(self, score):
        """Not used for wave-based system — main.py calls start_encounter directly."""
        return False

    def start_encounter(self):
        self.state = "intro"
        self.state_timer = 120
        self.active = True

    def update(self, player, wave, dt, spawner):
        if self.state == "idle":
            return

        self.state_timer -= 1

        if self.state == "intro":
            if self.state_timer <= 0:
                if not self._boss_queue:
                    self._boss_queue = list(BOSS_CLASSES)
                    random.shuffle(self._boss_queue)
                boss_cls = self._boss_queue.pop(0)
                self.boss = boss_cls()
                self._bosses_beaten += 1
                self.state = "fighting"
            for npc in spawner.npcs:
                npc.x -= 6
            return

        if self.state == "fighting":
            self.boss.update(player, wave, dt)

            if self.boss.check_punch(player):
                player.register_punch()

            if self.boss.check_body_collision(player):
                player.wipeout()

            if self.boss.check_projectile_collision(player):
                player.wipeout()

            if not self.boss.alive:
                self.state = "victory"
                self.state_timer = 120
                self.score_bonus = 5000 * self._bosses_beaten
                player.score += self.score_bonus
            return

        if self.state == "victory":
            if self.state_timer <= 0:
                self.active = False
                self.state = "idle"
                self.boss = None
            return

    def draw(self, surface):
        if self.state == "intro":
            # Flash "BOSS INCOMING!" text
            alpha = min(255, (120 - self.state_timer) * 8)
            if self.state_timer % 8 < 5:
                label = self._intro_font.render("BOSS INCOMING!", True,
                                                (255, 50, 50))
                label.set_alpha(alpha)
                surface.blit(label, label.get_rect(
                    center=(SCREEN_W // 2, SCREEN_H // 2)))

        elif self.state == "fighting" and self.boss:
            self.boss.draw(surface)
            self.boss.draw_health_bar(surface)

        elif self.state == "victory":
            alpha = min(255, (120 - self.state_timer) * 6)
            txt = self._victory_font.render(
                f"BOSS DEFEATED! +{self.score_bonus}", True, (255, 220, 40))
            txt.set_alpha(alpha)
            surface.blit(txt, txt.get_rect(
                center=(SCREEN_W // 2, SCREEN_H // 2)))
