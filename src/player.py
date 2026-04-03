import pygame
import math
import random
from constants import *


BOARD_COLOR  = (48,  110, 225)   # blue surfboard
BOARD_SHINE  = (110, 175, 255)
FIST_COLOR   = (158, 105, 48)   # tanned skin fist

# Punch phases (out of PUNCH_FRAMES = 18)
_WINDUP_END  = 14   # frames remaining when windup ends
_IMPACT_END  = 7    # frames remaining when impact ends (retract begins)


class Player:
    WIDTH  = 32
    HEIGHT = 52

    # Sprite canvas size (drawn facing right, flipped when facing left)
    _SW = 72
    _SH = 68

    def __init__(self):
        self.x = float(PLAYER_X)
        self.y = float(WAVE_TOP_Y + WAVE_LIP_H + 60)
        self.lives  = PLAYER_LIVES
        self.score  = 0
        self.combo  = 1
        self.facing = 1   # 1 = right, -1 = left

        self.state       = "surfing"
        self.state_timer = 0

        self.punch_hitbox = None
        self.punch_spent  = False  # True once this swing has connected
        self.trick_type   = None
        self.trick_points = 0
        self.trick_angle  = 0.0   # rotation degrees for trick spin

        # ── Speed / pumping physics ──────────────────────────────────
        self.speed        = 0.0    # 0–100 speed meter
        self.SPEED_MAX    = 100.0
        self._prev_y      = self.y
        self._lowest_y    = self.y   # deepest point in current pump cycle
        self._pump_armed  = False    # true once we've gone deep enough
        self._rising      = False    # currently moving upward

        self.invincible_timer  = 0
        self.INVINCIBLE_FRAMES = 120

        self.anim_frame = 0
        self.anim_timer = 0

        # Impact flash
        self._impact_flash = 0

        self.rect = pygame.Rect(int(self.x), int(self.y), self.WIDTH, self.HEIGHT)

        self._sprite_surf = pygame.Surface((self._SW, self._SH), pygame.SRCALPHA)

    # ------------------------------------------------------------------
    def update(self, keys, wave, dt):
        self.state_timer = max(0, self.state_timer - 1)
        self.invincible_timer = max(0, self.invincible_timer - 1)
        self._impact_flash = max(0, self._impact_flash - 1)

        if self.state == "wiping_out":
            if self.state_timer <= 0:
                self.state = "surfing"
                self.invincible_timer = self.INVINCIBLE_FRAMES
            return

        # Reset punch state once animation completes
        if self.state == "punching" and self.state_timer <= 0:
            self.state = "surfing"
            self.punch_spent = False

        self._handle_input(keys, wave)
        self._clamp_to_wave(wave)
        self._update_speed(wave)
        self.rect.topleft = (int(self.x), int(self.y))
        self._update_punch_hitbox()
        self._tick_anim()

        # Trick spin
        if self.state == "tricking":
            self.trick_angle += 12.0

    def _handle_input(self, keys, wave):
        # Vertical
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= PLAYER_SPEED
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += PLAYER_SPEED

        # Horizontal — update facing
        moving_left  = keys[pygame.K_LEFT]  or keys[pygame.K_a]
        moving_right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
        if moving_left:
            self.x -= PLAYER_SPEED
            self.facing = -1
        if moving_right:
            self.x += PLAYER_SPEED
            self.facing = 1
        self.x = max(PLAYER_X_MIN, min(self.x, PLAYER_X_MAX))

        # Punch
        if self.state not in ("punching", "tricking"):
            if keys[pygame.K_SPACE] or keys[pygame.K_z]:
                self.state = "punching"
                self.state_timer = PUNCH_FRAMES
                self._impact_flash = 0
                self.punch_spent = False

        # Trick — only at lip and with enough speed
        if self.state == "surfing":
            if wave.get_zone(self.y) == "lip" and self.speed >= 15:
                if keys[pygame.K_x] or keys[pygame.K_LSHIFT]:
                    self._start_trick()

    def _update_speed(self, wave):
        """Depth-based pumping: swoop down then ride up to gain speed."""
        dy = self._prev_y - self.y  # positive = moving upward
        self._prev_y = self.y
        zone = wave.get_zone(self.y)

        # Track deepest point
        if self.y > self._lowest_y:
            self._lowest_y = self.y

        # Arm pump when below the lip zone
        if zone in ("flats", "pocket") and not self._pump_armed:
            self._pump_armed = True

        # Gain speed when moving upward after going deep
        if dy > 0.5 and self._pump_armed:
            rise = self._lowest_y - self.y
            if rise > 20:
                gain = min(rise * 0.18, 30)
                self.speed += gain
                self._pump_armed = False
                self._lowest_y = self.y

        # Reset when at lip
        if zone == "lip":
            self._lowest_y = self.y
            self._pump_armed = False

        # Gentle speed drain
        if zone == "lip":
            self.speed -= 0.2
        self.speed -= 0.03

        self.speed = max(0.0, min(self.speed, self.SPEED_MAX))

    @property
    def speed_factor(self):
        """1.0 at speed 0, up to 1.6 at max speed. Affects wave/NPC pace."""
        return 1.0 + (self.speed / self.SPEED_MAX) * 0.6

    # Speed thresholds for tricks (ascending difficulty/reward)
    _TRICK_TIERS = [
        # (min_speed, name, base_points)
        (15, "Floater",    POINTS_FLOATER),
        (30, "Cutback",    POINTS_FLOATER + 50),
        (45, "Aerial",     POINTS_AERIAL),
        (60, "360 Air",    POINTS_360AIR),
        (80, "Alley Oop",  POINTS_ALLEYOOP),
    ]

    def _start_trick(self):
        # Pick the best trick the current speed allows
        available = [(n, p) for s, n, p in self._TRICK_TIERS if self.speed >= s]
        if not available:
            return  # not enough speed — no trick

        # Higher chance of the best available trick, but some randomness
        # Weight toward the top trick
        if len(available) >= 2 and random.random() < 0.6:
            self.trick_type, self.trick_points = available[-1]
        else:
            self.trick_type, self.trick_points = random.choice(available)

        self.trick_angle = 0.0
        self.state = "tricking"
        self.state_timer = 50
        # Tricks cost speed
        self.speed = max(0, self.speed - 25)

    def _clamp_to_wave(self, wave):
        lip_y = wave.get_lip_y(self.x)
        self.y = max(lip_y - 10, min(self.y, WAVE_BTM_Y - self.HEIGHT))

    def _update_punch_hitbox(self):
        if self.state == "punching" and self.state_timer <= _WINDUP_END:
            # Hitbox on the punching side
            hx = (self.x + self.WIDTH) if self.facing == 1 else (self.x - PUNCH_RANGE)
            self.punch_hitbox = pygame.Rect(hx, self.y + 8, PUNCH_RANGE, self.HEIGHT - 16)
            # Trigger impact flash at peak extension
            if self.state_timer == _IMPACT_END + 1:
                self._impact_flash = 8
        else:
            self.punch_hitbox = None

    def _tick_anim(self):
        self.anim_timer += 1
        if self.anim_timer >= 8:
            self.anim_timer = 0
            self.anim_frame = (self.anim_frame + 1) % 4

    # ------------------------------------------------------------------
    def wipeout(self):
        if self.invincible_timer > 0 or self.state == "wiping_out":
            return
        self.lives -= 1
        self.combo = 1
        self.state = "wiping_out"
        self.state_timer = 90
        self.y = WAVE_TOP_Y + WAVE_LIP_H + 60

    def register_punch(self):
        self.combo = min(self.combo + 1, COMBO_MAX)
        return 0

    def register_trick_land(self, success=True):
        pts = self.trick_points * self.combo if success else (self.trick_points // 2) * self.combo
        self.score += pts
        if success:
            self.combo = min(self.combo + 1, COMBO_MAX)
        self.state = "surfing"
        return pts

    def add_score(self, pts):
        self.score += pts * self.combo

    # ------------------------------------------------------------------
    def draw(self, surface):
        if self.state == "wiping_out":
            self._draw_wipeout(surface)
            return

        if self.invincible_timer > 0 and (self.invincible_timer // 6) % 2 == 0:
            return

        if self.state == "tricking":
            self._draw_tricking(surface)
        else:
            self._draw_surfer(surface)

        if self.punch_hitbox and self.state == "punching":
            self._draw_punch_fx(surface)

        if self.state == "tricking":
            self._draw_trick_label(surface)

    _SPRITE_H = 66   # pixel-art sprite height (22 art-px × 3)

    # ------------------------------------------------------------------
    def _get_sprite(self):
        """Return pixel-art player sprite for current state, facing right."""
        import pixel_art
        if self.state == "tricking":
            state = "jump"
        elif self.state == "wiping_out":
            state = "hit"
        elif self.state == "punching":
            state = ["walk_a", "walk_a", "walk_b", "walk_a"][self.anim_frame]
        else:
            state = ["walk_a", "idle", "walk_b", "idle"][self.anim_frame]
        return pixel_art.get_player(state)

    def _draw_board(self, surface, x, y):
        # Blue surfboard with shine stripe
        pygame.draw.rect(surface, (30, 85, 195),
                         (x - 10, y + 44, 58, 11), border_radius=5)
        pygame.draw.rect(surface, BOARD_COLOR,
                         (x - 9,  y + 45, 56, 9),  border_radius=4)
        pygame.draw.rect(surface, BOARD_SHINE,
                         (x - 9,  y + 45, 56, 3),  border_radius=4)

    def _draw_surfer(self, surface):
        sprite = self._get_sprite()
        if self.facing == -1:
            sprite = pygame.transform.flip(sprite, True, False)
        x, y = int(self.x), int(self.y)
        self._draw_board(surface, x, y)
        # Centre sprite; feet align to board top
        blit_x = x + 16 - sprite.get_width() // 2
        surface.blit(sprite, (blit_x, y - 20))
        if self.state == "punching":
            self._draw_punch_arm(surface, x, y)

    def _draw_punch_arm(self, surface, x, y):
        """Draw animated punch arm on top of the sprite (world coords)."""
        t = self.state_timer
        arm_y = y + 22
        if self.facing == -1:
            base_x = x + 8
            sign   = -1
        else:
            base_x = x + 24
            sign   = 1

        if t > _WINDUP_END:
            progress = (PUNCH_FRAMES - t) / (PUNCH_FRAMES - _WINDUP_END)
            pull = int(progress * 12)
            ex = base_x - sign * pull
            pygame.draw.line(surface, FIST_COLOR, (base_x, arm_y), (ex, arm_y - 4), 5)
            pygame.draw.circle(surface, FIST_COLOR, (ex, arm_y - 4), 6)
        elif t > _IMPACT_END:
            progress = (_WINDUP_END - t) / (_WINDUP_END - _IMPACT_END)
            ext = int(progress * 30)
            ex = base_x + sign * ext
            pygame.draw.line(surface, FIST_COLOR, (base_x, arm_y), (ex, arm_y), 6)
            fist_r = 5 + int(progress * 4)
            pygame.draw.circle(surface, FIST_COLOR, (ex, arm_y), fist_r)
            for i in range(3):
                kx = ex - fist_r + 2 + i * 4
                pygame.draw.line(surface, (160, 110, 60),
                                 (kx, arm_y - fist_r + 2),
                                 (kx, arm_y + fist_r - 2), 1)
        else:
            progress = t / _IMPACT_END
            ext = int(progress * 22)
            ex  = base_x + sign * ext
            pygame.draw.line(surface, FIST_COLOR, (base_x, arm_y), (ex, arm_y), 5)
            pygame.draw.circle(surface, FIST_COLOR, (ex, arm_y), 6)

    def _draw_tricking(self, surface):
        sprite = self._get_sprite()
        lean   = self.facing * 35
        rotated = pygame.transform.rotate(sprite, lean + self.trick_angle)
        progress = 1.0 - (self.state_timer / 50.0)
        rise = int(math.sin(progress * math.pi) * 30)
        cx = int(self.x) + 16
        cy = int(self.y) + self._SPRITE_H // 2 - rise
        # Board spins with the trick
        board_surf = pygame.Surface((58, 11), pygame.SRCALPHA)
        pygame.draw.rect(board_surf, (48, 110, 225), (0, 0, 58, 11), border_radius=4)
        pygame.draw.rect(board_surf, (110, 175, 255), (0, 0, 58, 3), border_radius=4)
        board_rot = pygame.transform.rotate(board_surf, lean + self.trick_angle)
        surface.blit(board_rot, board_rot.get_rect(center=(cx, cy + 28)))
        surface.blit(rotated, rotated.get_rect(center=(cx, cy)))

    def _draw_wipeout(self, surface):
        sprite = self._get_sprite()
        spin   = (90 - self.state_timer) * 9
        rotated = pygame.transform.rotate(sprite, spin)
        fall   = (90 - self.state_timer)
        cx = int(self.x) + 16
        cy = int(self.y) + fall + self._SPRITE_H // 2
        alpha  = max(0, 255 - fall * 5)
        tmp    = rotated.copy()
        tmp.set_alpha(alpha)
        surface.blit(tmp, tmp.get_rect(center=(cx, cy)))

    def _draw_punch_fx(self, surface):
        if self._impact_flash > 0:
            # Starburst at fist position
            cx = int(self.punch_hitbox.right if self.facing == 1
                     else self.punch_hitbox.left)
            cy = int(self.punch_hitbox.centery)
            flash_r = 6 + (8 - self._impact_flash) * 3
            pygame.draw.circle(surface, YELLOW, (cx, cy), flash_r)
            pygame.draw.circle(surface, WHITE,  (cx, cy), flash_r // 2)
            # Spikes
            for angle in range(0, 360, 45):
                rad = math.radians(angle)
                ex = cx + int(math.cos(rad) * flash_r * 1.6)
                ey = cy + int(math.sin(rad) * flash_r * 1.6)
                pygame.draw.line(surface, ORANGE, (cx, cy), (ex, ey), 2)

    def _draw_trick_label(self, surface):
        font  = pygame.font.SysFont("monospace", 18, bold=True)
        label = font.render(self.trick_type + "!", True, YELLOW)
        surface.blit(label, (int(self.x) - 10, int(self.y) - 44))
