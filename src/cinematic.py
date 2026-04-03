"""
cinematic.py — High-quality drop-in opening sequence.

Phase breakdown (frames at 60fps):
  0  – 65 : Establishing shot — steep wave, sky, boogie boarder riding
  65 – 155: Player drops in from the lip — steep plunge down the face
  155 – 170: IMPACT flash
  170 – 245: Speech bubble + player riding triumphant
  245 – 280: Fade to black → game begins
"""
import pygame
import math
import random
from constants import *

# ── Timing ────────────────────────────────────────────────────────────────────
_DROPIN    = 65    # player appears at lip
_IMPACT    = 155   # collision
_RIDE      = 170   # post-impact riding begins
_FADEOUT   = 248   # fade starts
_DURATION  = 280   # cinematic ends

_DROP_DUR  = 40    # frames for the steep freefall portion


def _eout(t):
    return 1.0 - (1.0 - max(0.0, min(1.0, t))) ** 3

def _einout(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ── Local particle ────────────────────────────────────────────────────────────
class _Spark:
    def __init__(self, x, y, vx, vy, color, life, r=4):
        self.x, self.y = float(x), float(y)
        self.vx, self.vy = float(vx), float(vy)
        self.color = color
        self.life = self.max_life = life
        self.r = r

    def update(self):
        self.vy += 0.38
        self.x  += self.vx
        self.y  += self.vy
        self.vx *= 0.93
        self.life -= 1

    def draw(self, surf):
        if self.life <= 0:
            return
        a = max(0, int(255 * self.life / self.max_life))
        r = max(1, self.r - int((1 - self.life / self.max_life) * self.r * 0.5))
        s = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, a), (r + 1, r + 1), r)
        surf.blit(s, (int(self.x) - r - 1, int(self.y) - r - 1))


# ── Main cinematic class ──────────────────────────────────────────────────────
class DropInCinematic:
    DURATION = _DURATION

    def __init__(self, wave_num):
        self.wave_num     = wave_num
        self.timer        = 0
        self.done         = False
        self.sparks       = []
        self._impact_done = False
        self._bg          = None

        # boogie boarder post-impact state
        self._bb_vx  = 0.0
        self._bb_vy  = 0.0
        self._bb_x   = 0.0
        self._bb_y   = 0.0
        self._bb_spin = 0.0

        # Fonts
        self._f_big  = pygame.font.SysFont("Arial", 52, bold=True)
        self._f_wave = pygame.font.SysFont("Arial", 32, bold=True)
        self._f_hint = pygame.font.SysFont("Arial", 14)

    # ── Input ─────────────────────────────────────────────────────────────────
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            self.done = True

    # ── Update ────────────────────────────────────────────────────────────────
    def update(self):
        self.timer += 1
        for sp in self.sparks:
            sp.update()
        self.sparks = [s for s in self.sparks if s.life > 0]

        if self.timer == _IMPACT and not self._impact_done:
            ix, iy = self._player_pos(_IMPACT)
            self._fire_impact(ix + 20, iy + 40)
            self._impact_done = True

        if self.timer >= _DURATION:
            self.done = True

    # ── Wave geometry ─────────────────────────────────────────────────────────
    def _wave_frac(self, xi):
        """0 on far left, 1 on far right."""
        return max(0.0, min(1.0, (xi - 80) / (SCREEN_W - 80)))

    def _wave_y_at(self, xi):
        """Y of wave face at screen x.  Steep upper section for drop-in."""
        frac = self._wave_frac(xi)
        if frac < 0.55:
            # Gentle lower face
            t = frac / 0.55
            return int(435 - t * 85)            # 435 → 350
        else:
            # Steep upper face — rises sharply to crest
            t = (frac - 0.55) / 0.45
            return int(350 - _eout(t) * 260)    # 350 → 90

    def _wave_face_pts(self, wt):
        pts = []
        for xi in range(0, SCREEN_W + 1, 6):
            y = self._wave_y_at(xi) + int(math.sin(xi * 0.016 + wt) * 7)
            pts.append((xi, max(30, y)))
        return pts

    # ── Player position curve ─────────────────────────────────────────────────
    def _player_pos(self, t):
        if t < _DROPIN:
            # Above the lip, ready to drop
            return 720, self._wave_y_at(720) - 65
        elif t < _DROPIN + _DROP_DUR:
            # STEEP DROP — gravity-like plunge down the face
            prog = (t - _DROPIN) / _DROP_DUR
            grav = prog * prog               # quadratic = gravity feel
            horiz = _eout(prog) * 0.6        # horizontal lags behind vertical
            start_x = 720
            start_y = self._wave_y_at(720) - 65
            end_x   = 580
            end_y   = self._wave_y_at(580) + 40
            px = int(start_x - horiz * (start_x - end_x))
            py = int(start_y + grav * (end_y - start_y))
            return px, py
        elif t < _IMPACT:
            # Bottom turn — arcing left along the face toward the kook
            prog = (t - _DROPIN - _DROP_DUR) / (_IMPACT - _DROPIN - _DROP_DUR)
            ep   = _einout(prog)
            start_x = 580
            start_y = self._wave_y_at(580) + 40
            end_x   = 520
            end_y   = self._wave_y_at(520) + 30
            px = int(start_x - ep * (start_x - end_x))
            py = int(start_y + ep * (end_y - start_y))
            return px, py
        else:
            # Riding after impact
            px = int(510 - (t - _IMPACT) * 0.55)
            py = self._wave_y_at(max(80, px)) + 30
            return px, int(py)

    # ── Draw ──────────────────────────────────────────────────────────────────
    def draw(self, surface):
        t = self.timer

        if self._bg is None:
            self._build_bg(surface)
        surface.blit(self._bg, (0, 0))

        # Ocean shimmer
        rng = random.Random(t * 9173)
        hor_y = int(SCREEN_H * 0.36)
        for _ in range(22):
            sx = rng.randint(0, SCREEN_W)
            sy = rng.randint(hor_y + 30, SCREEN_H - 100)
            sc = rng.randint(150, 230)
            pygame.draw.circle(surface, (sc, min(255, sc + 20), 255),
                               (sx, sy), rng.randint(1, 3))

        self._draw_clouds(surface, t)
        self._draw_wave(surface, t)

        # ── Boogie boarder ─────────────────────────────────────────────
        if t < _IMPACT:
            prog = min(1.0, t / _IMPACT)
            bx = int(660 - _eout(prog) * 140)
            by = self._wave_y_at(bx) + 30
            self._draw_boogie(surface, bx, by)
            self._bb_x, self._bb_y = float(bx), float(by)
        elif t < _RIDE + 60:
            if t == _IMPACT:
                self._bb_vx = -5.0
                self._bb_vy = -9.0
            else:
                self._bb_vx *= 0.95
                self._bb_vy += 0.45
                self._bb_x  += self._bb_vx
                self._bb_y  += self._bb_vy
                self._bb_spin += 14
            alpha = max(0, 255 - (t - _IMPACT) * 7)
            if alpha > 0:
                self._draw_boogie(surface, int(self._bb_x), int(self._bb_y),
                                  spin=self._bb_spin, alpha=alpha)

        # ── Player ────────────────────────────────────────────────────
        if t >= _DROPIN:
            px, py = self._player_pos(t)
            self._draw_player(surface, px, py, t)

        # ── Impact flash ───────────────────────────────────────────────
        if _IMPACT <= t < _IMPACT + 18:
            fi = 1.0 - (t - _IMPACT) / 18
            fl = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
            fl.fill((255, 255, 255, int(fi * 220)))
            surface.blit(fl, (0, 0))

        # ── Sparks / particles ─────────────────────────────────────────
        for sp in self.sparks:
            sp.draw(surface)

        # ── Speech bubble ──────────────────────────────────────────────
        if _IMPACT + 5 <= t <= _FADEOUT - 10:
            age  = t - (_IMPACT + 5)
            alph = min(255, age * 18)
            sc   = min(1.0, age / 14)
            self._draw_bubble(surface, 480, 185,
                              ["GET OUTTA MY", "WAY NERD"], alph, sc)

        # ── "WAVE N" title ──────────────────────────────────────────────
        if t <= 75:
            wa = min(255, t * 5) if t < 50 else max(0, 255 - (t - 50) * 13)
            self._outlined(surface, f"WAVE  {self.wave_num}",
                           self._f_wave, BLACK, WHITE,
                           (SCREEN_W // 2, 60), wa)

        # ── "DROP IN!" ─────────────────────────────────────────────────
        if _RIDE <= t <= _FADEOUT:
            da = min(255, (t - _RIDE) * 14)
            self._outlined(surface, "DROP IN!",
                           self._f_big, BLACK, WHITE,
                           (SCREEN_W // 2, 95), da)

        # ── Fade to black ───────────────────────────────────────────────
        if t >= _FADEOUT:
            fo = (t - _FADEOUT) / (_DURATION - _FADEOUT)
            fade = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
            fade.fill((0, 0, 0, int(fo * 255)))
            surface.blit(fade, (0, 0))
        elif t < 20:
            fi2 = 1.0 - t / 20
            fade2 = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
            fade2.fill((0, 0, 0, int(fi2 * 255)))
            surface.blit(fade2, (0, 0))

        # Skip hint
        if t < _DROPIN:
            hint = self._f_hint.render("press any key to skip", True,
                                       (130, 155, 175))
            surface.blit(hint, (SCREEN_W - hint.get_width() - 14,
                                SCREEN_H - 22))

    # ── Pre-render static background ─────────────────────────────────────────
    def _build_bg(self, surface):
        bg = pygame.Surface((SCREEN_W, SCREEN_H))
        hor_y = int(SCREEN_H * 0.36)

        # Sky gradient
        sky_top = (10, 22, 80)
        sky_hor = (32, 108, 188)
        for y in range(hor_y):
            t2 = y / hor_y
            r = int(sky_top[0] + t2 * (sky_hor[0] - sky_top[0]))
            g = int(sky_top[1] + t2 * (sky_hor[1] - sky_top[1]))
            b = int(sky_top[2] + t2 * (sky_hor[2] - sky_top[2]))
            pygame.draw.line(bg, (r, g, b), (0, y), (SCREEN_W, y))

        # Sunrise glow band at horizon
        for y in range(max(0, hor_y - 50), min(SCREEN_H, hor_y + 30)):
            blend = max(0.0, 1.0 - abs(y - hor_y) / 50)
            r = min(255, sky_hor[0] + int(blend * 205))
            g = min(255, sky_hor[1] + int(blend * 80))
            b = max(0, sky_hor[2] - int(blend * 100))
            pygame.draw.line(bg, (r, g, b), (0, y), (SCREEN_W, y))

        # Sun
        sx, sy = int(SCREEN_W * 0.65), hor_y - 22
        for rad, alpha in [(55, 45), (40, 90), (28, 155), (18, 220)]:
            ss = pygame.Surface((rad * 2, rad * 2), pygame.SRCALPHA)
            pygame.draw.circle(ss, (255, 215, 80, alpha), (rad, rad), rad)
            bg.blit(ss, (sx - rad, sy - rad))
        pygame.draw.circle(bg, (255, 248, 200), (sx, sy), 13)

        # Ocean gradient
        for y in range(hor_y, SCREEN_H):
            depth = (y - hor_y) / (SCREEN_H - hor_y)
            r = int(6  + depth * 10)
            g = int(62 + depth * 18)
            b = int(128 + depth * 12)
            pygame.draw.line(bg, (r, g, b), (0, y), (SCREEN_W, y))

        self._bg = bg

    # ── Clouds ────────────────────────────────────────────────────────────────
    def _draw_clouds(self, surface, t):
        cloud_defs = [(180, 52, 170, 0.22), (520, 32, 230, 0.18),
                      (820, 65, 140, 0.28), (1060, 42, 180, 0.20)]
        for base_x, y, w, speed in cloud_defs:
            cx = int((base_x - t * speed) % (SCREEN_W + 280)) - 140
            cs = pygame.Surface((w + 20, 60), pygame.SRCALPHA)
            blobs = [(w//2, 32, 32, 125), (w//3, 38, 25, 105),
                     (2*w//3, 38, 22, 105), (w//2, 44, 18, 88)]
            for bx2, by2, br, ba in blobs:
                pygame.draw.circle(cs, (255, 255, 255, ba), (bx2, by2), br)
            surface.blit(cs, (cx - 10, y))

    # ── Wave ─────────────────────────────────────────────────────────────────
    def _draw_wave(self, surface, t):
        wt = t * 0.020
        W = SCREEN_W

        # ── 1. Deep ocean behind wave ──────────────────────────────────
        deep_pts = [(0, SCREEN_H)]
        for xi in range(0, W + 1, 30):
            deep_pts.append((xi, self._wave_y_at(xi) - 18))
        deep_pts.append((W, SCREEN_H))
        pygame.draw.polygon(surface, (8, 50, 95), deep_pts)

        # ── 2. Wave body — main polygon ────────────────────────────────
        face = self._wave_face_pts(wt)
        body = [(0, SCREEN_H)] + face + [(W, SCREEN_H)]
        pygame.draw.polygon(surface, (18, 88, 158), body)

        # ── 3. Wave face highlight layers ──────────────────────────────
        layers = [
            ((30, 118, 195), 5, 0),
            ((50, 152, 218), 3, -10),
            ((78, 182, 235), 2, -22),
            ((115, 210, 248), 1, -35),
        ]
        for col, thick, offset in layers:
            pts = []
            for xi in range(0, W + 1, 6):
                base = self._wave_y_at(xi) + int(math.sin(xi * 0.016 + wt) * 7) + offset
                pts.append((xi, max(30, base)))
            if len(pts) > 1:
                pygame.draw.lines(surface, col, False, pts, thick)

        # ── 4. Lip / curl ──────────────────────────────────────────────
        lip_inner = face
        lip_outer = []
        for xi, iy in lip_inner:
            frac = self._wave_frac(xi)
            curl = int(math.sin(frac * math.pi * 0.85) * 68) if frac > 0.3 else 0
            lip_outer.append((xi, max(28, iy - 10 - curl)))
        lip_poly = lip_outer + list(reversed(lip_inner))
        if len(lip_poly) > 3:
            pygame.draw.polygon(surface, (22, 95, 165), lip_poly)
            if len(lip_outer) > 1:
                pygame.draw.lines(surface, (62, 148, 215), False, lip_outer, 3)

        # ── 5. Foam crest ──────────────────────────────────────────────
        foam = []
        for xi in range(0, W + 1, 4):
            fy = self._wave_y_at(xi) + int(
                math.sin(xi * 0.016 + wt) * 7
                + math.sin(xi * 0.05 + wt * 2.2) * 3)
            foam.append((xi, max(30, fy)))
        if len(foam) > 1:
            pygame.draw.lines(surface, (195, 232, 255), False, foam, 14)
            pygame.draw.lines(surface, (235, 248, 255), False, foam, 8)
            pygame.draw.lines(surface, WHITE,            False, foam, 3)

        # ── 6. Spray at the lip ────────────────────────────────────────
        rng = random.Random(int(t * 0.5) * 4441)
        for _ in range(16):
            sx = rng.randint(480, W - 20)
            base2 = self._wave_y_at(sx)
            sy = rng.randint(base2 - 42, base2 + 5)
            sr = rng.randint(2, 7)
            sa = rng.randint(70, 180)
            sp_s = pygame.Surface((sr * 2 + 2, sr * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(sp_s, (255, 255, 255, sa), (sr + 1, sr + 1), sr)
            surface.blit(sp_s, (sx - sr - 1, sy - sr - 1))

        # ── 7. Wave base white water ───────────────────────────────────
        base_pts = [(0, SCREEN_H)]
        for xi in range(0, W + 1, 8):
            by = int(SCREEN_H * 0.84 + math.sin(xi * 0.022 + wt * 1.4) * 14)
            base_pts.append((xi, by))
        base_pts.append((W, SCREEN_H))
        pygame.draw.polygon(surface, (25, 108, 178), base_pts)
        wf = base_pts[1:-1]
        if len(wf) > 1:
            pygame.draw.lines(surface, (205, 238, 255), False, wf, 10)
            pygame.draw.lines(surface, WHITE,            False, wf, 4)

    # ── Sprite drawing ────────────────────────────────────────────────────────
    def _draw_player(self, surface, px, py, t):
        import pixel_art
        state = ("walk_a" if (t // 10) % 2 == 0 else "walk_b") if t > _IMPACT else "jump"
        raw = pixel_art.get_player(state)
        sprite = pygame.transform.scale2x(raw)   # 2× cinematic size
        sprite = pygame.transform.flip(sprite, True, False)  # face left (dropping in)

        # Tilt angle — steep during drop, levels out at bottom turn
        tilt = 0.0
        if _DROPIN <= t < _DROPIN + _DROP_DUR:
            prog = (t - _DROPIN) / _DROP_DUR
            tilt = 50 * (1.0 - prog)            # 50° → 0°
        elif _DROPIN + _DROP_DUR <= t < _IMPACT:
            prog = (t - _DROPIN - _DROP_DUR) / (_IMPACT - _DROPIN - _DROP_DUR)
            tilt = 12 * (1.0 - prog)            # 12° → 0°

        sw, sh = sprite.get_width(), sprite.get_height()

        # Composite player + board on one surface, then rotate together
        board_w, board_h = 94, 14
        pad = 30   # extra space so rotation doesn't clip
        cw = max(sw, board_w) + pad * 2
        ch = sh + 24 + pad * 2
        combo = pygame.Surface((cw, ch), pygame.SRCALPHA)

        # Board position in combo
        bx_off = cw // 2 - board_w // 2
        by_off = pad + sh - 8
        pygame.draw.rect(combo, (22, 70, 175),
                         (bx_off - 2, by_off - 2, board_w + 4, board_h + 4),
                         border_radius=6)
        pygame.draw.rect(combo, (48, 110, 225),
                         (bx_off, by_off, board_w, board_h), border_radius=5)
        pygame.draw.rect(combo, (110, 175, 255),
                         (bx_off, by_off, board_w, 5), border_radius=5)

        # Player sprite in combo (centred horizontally, above board)
        sx_off = cw // 2 - sw // 2
        combo.blit(sprite, (sx_off, pad - 6))

        if abs(tilt) > 0.5:
            rotated = pygame.transform.rotate(combo, tilt)
            rect = rotated.get_rect(center=(px + 20, py + sh // 2))
            surface.blit(rotated, rect)
        else:
            surface.blit(combo, combo.get_rect(center=(px + 20, py + sh // 2)))

        # Spray trail during drop
        if _DROPIN <= t < _IMPACT:
            rng = random.Random(t * 557)
            is_drop = t < _DROPIN + _DROP_DUR
            count = 18 if is_drop else 8
            for _ in range(count):
                # Spray trails behind and above the surfer during the drop
                sx = px + rng.randint(-15, 55)
                sy = py + rng.randint(-40, 20) if is_drop else py + rng.randint(20, 60)
                sr = rng.randint(3, 12 if is_drop else 8)
                sa = rng.randint(120, 240)
                sp_s = pygame.Surface((sr * 2 + 2, sr * 2 + 2), pygame.SRCALPHA)
                pygame.draw.circle(sp_s, (210, 240, 255, sa), (sr + 1, sr + 1), sr)
                surface.blit(sp_s, (sx - sr - 1, sy - sr - 1))
            # During steep drop, add streak lines for speed
            if is_drop:
                prog = (t - _DROPIN) / _DROP_DUR
                for i in range(5):
                    lx = px + 10 + i * 14
                    ly = py - 20
                    length = int(30 + prog * 50)
                    la = max(40, int(180 * (1.0 - prog)))
                    ls = pygame.Surface((4, length), pygame.SRCALPHA)
                    ls.fill((220, 245, 255, la))
                    surface.blit(ls, (lx, ly - length))

    def _draw_boogie(self, surface, bx, by, spin=0.0, alpha=255):
        import pixel_art
        raw = pixel_art.get_boogie_boarder("male")
        sprite = pygame.transform.scale2x(raw)
        sprite = pygame.transform.flip(sprite, True, False)
        if spin != 0.0:
            sprite = pygame.transform.rotate(sprite, spin)
        if alpha < 255:
            sprite = sprite.copy()
            sprite.set_alpha(alpha)
        surface.blit(sprite, (bx - sprite.get_width() // 2,
                              by - sprite.get_height() // 2))

    # ── Impact particles ──────────────────────────────────────────────────────
    def _fire_impact(self, x, y):
        _BLOOD  = [(180, 10, 10), (120, 0, 0), (215, 35, 35)]
        _SPRAY  = [(205, 238, 255), (255, 255, 255), (160, 215, 255)]
        _STAR   = [(255, 215, 30), (255, 255, 80), (255, 180, 20)]
        for _ in range(32):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(3, 11)
            c = random.choice(_BLOOD)
            self.sparks.append(_Spark(
                x, y, math.cos(angle) * speed,
                math.sin(angle) * speed - random.uniform(2, 7),
                c, random.randint(35, 70), random.randint(3, 9)))
        for _ in range(18):
            angle = random.uniform(-math.pi, 0)
            speed = random.uniform(2, 8)
            c = random.choice(_SPRAY)
            self.sparks.append(_Spark(
                x, y, math.cos(angle) * speed,
                math.sin(angle) * speed - 4,
                c, random.randint(18, 38), random.randint(2, 5)))
        for _ in range(10):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(5, 14)
            c = random.choice(_STAR)
            self.sparks.append(_Spark(
                x, y, math.cos(angle) * speed,
                math.sin(angle) * speed - random.uniform(4, 9),
                c, random.randint(22, 45), random.randint(4, 8)))

    # ── Speech bubble ─────────────────────────────────────────────────────────
    def _draw_bubble(self, surface, cx, cy, lines, alpha, scale):
        font = pygame.font.SysFont("Arial", 28, bold=True)
        tw   = max(font.size(ln)[0] for ln in lines)
        th   = font.get_height() * len(lines)
        pad  = 20
        bw   = tw + pad * 2
        bh   = th + pad * 2

        cw = bw + 24
        ch = bh + 48
        canvas = pygame.Surface((cw, ch), pygame.SRCALPHA)
        ox, oy = cw // 2, bh // 2 + 8

        # White rounded rectangle with thick white outline for contrast
        outer = pygame.Rect(ox - bw // 2 - 4, oy - bh // 2 - 4, bw + 8, bh + 8)
        pygame.draw.rect(canvas, WHITE, outer, border_radius=14)
        inner = pygame.Rect(ox - bw // 2, oy - bh // 2, bw, bh)
        pygame.draw.rect(canvas, WHITE, inner, border_radius=12)
        pygame.draw.rect(canvas, BLACK, inner, 3, border_radius=12)

        # Speech tail pointing down
        tail = [(ox - 12, oy + bh // 2),
                (ox - 26, oy + bh // 2 + 26),
                (ox + 8,  oy + bh // 2)]
        pygame.draw.polygon(canvas, WHITE, tail)
        pygame.draw.lines(canvas, BLACK, False,
                          [tail[0], tail[1], tail[2]], 3)

        # Text — black on white
        for i, line in enumerate(lines):
            lx = ox - font.size(line)[0] // 2
            ly = oy - th // 2 + i * font.get_height()
            canvas.blit(font.render(line, True, BLACK), (lx, ly))

        sw2 = int(cw * scale)
        sh2 = int(ch * scale)
        if sw2 > 2 and sh2 > 2:
            scaled = pygame.transform.smoothscale(canvas, (sw2, sh2))
            scaled.set_alpha(alpha)
            surface.blit(scaled, scaled.get_rect(center=(cx, cy)))

    # ── Utility ───────────────────────────────────────────────────────────────
    def _outlined(self, surface, text, font, color, outline, center, alpha):
        # Crisp outline: 8 directions at distance 3, then fill text on top
        out_surf = font.render(text, True, outline)
        base = font.render(text, True, color)
        w, h = base.get_size()
        pad = 4
        tmp = pygame.Surface((w + pad * 2, h + pad * 2), pygame.SRCALPHA)
        d = 3
        for dx, dy in [(-d,0),(d,0),(0,-d),(0,d),(-d,-d),(d,-d),(-d,d),(d,d)]:
            tmp.blit(out_surf, (pad + dx, pad + dy))
        tmp.blit(base, (pad, pad))
        tmp.set_alpha(alpha)
        surface.blit(tmp, tmp.get_rect(center=center))
