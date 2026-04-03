import pygame
import random
import math
from constants import *


class TitleScreen:
    def __init__(self, leaderboard):
        self.leaderboard = leaderboard
        self.font_title  = pygame.font.SysFont("Arial", 58, bold=True)
        self.font_sub    = pygame.font.SysFont("Arial", 20, bold=True)
        self.font_small  = pygame.font.SysFont("Arial", 14)
        self.font_table  = pygame.font.SysFont("monospace", 16, bold=True)
        self.timer       = 0
        self._bg         = None

    def update(self):
        self.timer += 1

    def _build_bg(self):
        """Pre-render static sky/ocean background."""
        bg = pygame.Surface((SCREEN_W, SCREEN_H))
        hor_y = int(SCREEN_H * 0.32)
        # Sky gradient — warm sunset
        for y in range(hor_y):
            t = y / hor_y
            r = int(15 + t * 50)
            g = int(10 + t * 70)
            b = int(60 + t * 100)
            pygame.draw.line(bg, (r, g, b), (0, y), (SCREEN_W, y))
        # Horizon glow
        for y in range(max(0, hor_y - 40), min(SCREEN_H, hor_y + 20)):
            blend = max(0.0, 1.0 - abs(y - hor_y) / 40)
            r = min(255, 60 + int(blend * 190))
            g = min(255, 80 + int(blend * 100))
            b = max(0, 160 - int(blend * 80))
            pygame.draw.line(bg, (r, g, b), (0, y), (SCREEN_W, y))
        # Ocean
        for y in range(hor_y, SCREEN_H):
            d = (y - hor_y) / (SCREEN_H - hor_y)
            r = int(5 + d * 12)
            g = int(40 + d * 30)
            b = int(100 + d * 40)
            pygame.draw.line(bg, (r, g, b), (0, y), (SCREEN_W, y))
        self._bg = bg

    def draw(self, surface):
        if self._bg is None:
            self._build_bg()
        surface.blit(self._bg, (0, 0))

        t = self.timer
        cx = SCREEN_W // 2

        # ── Animated crashing wave ────────────────────────────────
        wt = t * 0.025
        wave_pts = []
        for xi in range(0, SCREEN_W + 1, 4):
            frac = xi / SCREEN_W
            # Big curling wave shape
            base_y = SCREEN_H * 0.48
            curl = math.sin(frac * math.pi * 1.1) * 120
            wobble = math.sin(xi * 0.02 + wt) * 8 + math.sin(xi * 0.05 + wt * 1.5) * 4
            wy = int(base_y - curl + wobble)
            wave_pts.append((xi, wy))

        # Wave body
        body = [(0, SCREEN_H)] + wave_pts + [(SCREEN_W, SCREEN_H)]
        pygame.draw.polygon(surface, (18, 85, 155), body)

        # Highlight layers
        for offset, col in [(0, (25, 110, 185)), (-12, (40, 135, 210)),
                            (-26, (65, 160, 230)), (-42, (100, 195, 248))]:
            pts = []
            for xi, wy in wave_pts:
                pts.append((xi, wy + offset))
            if len(pts) > 1:
                pygame.draw.lines(surface, col, False, pts, 2)

        # Foam crest
        foam = []
        for xi, wy in wave_pts:
            fw = int(math.sin(xi * 0.04 + wt * 2) * 3)
            foam.append((xi, wy + fw))
        if len(foam) > 1:
            pygame.draw.lines(surface, (195, 232, 255), False, foam, 12)
            pygame.draw.lines(surface, (235, 248, 255), False, foam, 6)
            pygame.draw.lines(surface, WHITE, False, foam, 2)

        # Lip curl polygon
        lip_outer = []
        for xi, wy in wave_pts:
            frac = xi / SCREEN_W
            curl_h = int(math.sin(frac * math.pi * 0.9) * 55) if frac > 0.15 else 0
            lip_outer.append((xi, max(20, wy - 8 - curl_h)))
        lip_poly = lip_outer + list(reversed(wave_pts))
        if len(lip_poly) > 3:
            pygame.draw.polygon(surface, (15, 75, 140), lip_poly)
            pygame.draw.lines(surface, (50, 125, 195), False, lip_outer, 2)

        # Spray particles
        rng = random.Random(int(t * 0.3) * 7919)
        for _ in range(12):
            sx = rng.randint(int(SCREEN_W * 0.3), int(SCREEN_W * 0.85))
            frac = sx / SCREEN_W
            base = int(SCREEN_H * 0.48 - math.sin(frac * math.pi * 1.1) * 120)
            sy = rng.randint(base - 50, base - 5)
            sr = rng.randint(2, 6)
            sp = pygame.Surface((sr * 2 + 2, sr * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(sp, (255, 255, 255, rng.randint(80, 180)),
                               (sr + 1, sr + 1), sr)
            surface.blit(sp, (sx - sr, sy - sr))

        # ── Title text carved into the wave ───────────────────────
        title_y = int(SCREEN_H * 0.22)
        # Dark shadow layer (carved look)
        for dx, dy in [(-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, 2)]:
            sh = self.font_title.render("KOOK BASHER", True, (5, 30, 60))
            surface.blit(sh, sh.get_rect(center=(cx + dx, title_y + dy)))
        # Main title — bright white with slight blue tint
        title = self.font_title.render("KOOK BASHER", True, (240, 250, 255))
        surface.blit(title, title.get_rect(center=(cx, title_y)))
        # Inner highlight
        highlight = self.font_title.render("KOOK BASHER", True, WHITE)
        highlight.set_alpha(120)
        surface.blit(highlight, highlight.get_rect(center=(cx, title_y - 1)))

        sub_y = title_y + 46
        sub = self.font_sub.render("SURF  ·  PUNCH  ·  SURVIVE", True, (180, 220, 255))
        surface.blit(sub, sub.get_rect(center=(cx, sub_y)))

        # ── Controls ──────────────────────────────────────────────
        ctrl_y = SCREEN_H - 90
        controls = [
            "ARROWS/WASD — move     SPACE/Z — punch",
            "X/SHIFT — trick (need speed!)     ESC — pause",
        ]
        for i, line in enumerate(controls):
            lbl = self.font_small.render(line, True, (160, 190, 220))
            surface.blit(lbl, lbl.get_rect(center=(cx, ctrl_y + i * 18)))

        # ── Leaderboard (right side) ─────────────────────────────
        self._draw_leaderboard(surface, SCREEN_W - 140, SCREEN_H * 0.42)

        # ── Blink start ──────────────────────────────────────────
        if (t // 30) % 2 == 0:
            start = self.font_sub.render("PRESS ENTER TO DROP IN", True, (100, 255, 120))
            surface.blit(start, start.get_rect(center=(cx, SCREEN_H - 36)))

    def _draw_leaderboard(self, surface, cx, top_y):
        header = self.font_table.render("TOP SURFERS", True, ORANGE)
        surface.blit(header, header.get_rect(center=(cx, int(top_y))))

        if not self.leaderboard:
            empty = self.font_small.render("No scores yet", True, (150, 170, 190))
            surface.blit(empty, empty.get_rect(center=(cx, int(top_y) + 22)))
            return

        for i, entry in enumerate(self.leaderboard[:8]):
            rank_color = [YELLOW, (200, 200, 200), ORANGE] + [WHITE] * 5
            color = rank_color[i]
            rank  = f"{i+1}."
            name  = entry["name"][:8].ljust(8)
            score = f"{entry['score']:06d}"
            line  = self.font_table.render(f"{rank} {name} {score}", True, color)
            surface.blit(line, line.get_rect(center=(cx, int(top_y) + 22 + i * 20)))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            return "start"
        return None


class WaveCompleteScreen:
    def __init__(self, score, wave_num, wave_pts):
        self.score    = score
        self.wave_num = wave_num
        self.wave_pts = wave_pts
        self.font_big = pygame.font.SysFont("monospace", 40, bold=True)
        self.font_med = pygame.font.SysFont("monospace", 24, bold=True)
        self.timer    = 0
        self.DURATION = 180

    def update(self):
        self.timer += 1

    def draw(self, surface):
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((0, 20, 60, 200))
        surface.blit(overlay, (0, 0))

        cx = SCREEN_W // 2
        title = self.font_big.render(f"WAVE {self.wave_num} COMPLETE!", True, YELLOW)
        surface.blit(title, title.get_rect(center=(cx, 180)))

        pts_lbl = self.font_med.render(f"WAVE BONUS  +{self.wave_pts}", True, GREEN)
        surface.blit(pts_lbl, pts_lbl.get_rect(center=(cx, 260)))

        total_lbl = self.font_med.render(f"TOTAL SCORE  {self.score:07d}", True, WHITE)
        surface.blit(total_lbl, total_lbl.get_rect(center=(cx, 310)))

        if (self.timer // 20) % 2 == 0:
            cont = self.font_med.render("ENTER — NEXT WAVE", True, FOAM_WHITE)
            surface.blit(cont, cont.get_rect(center=(cx, 400)))

    def handle_event(self, event):
        if self.timer > 60:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                return "next_wave"
        if self.timer >= self.DURATION:
            return "next_wave"
        return None


class NameEntryScreen:
    """Shown when the player qualifies for the leaderboard."""
    MAX_CHARS = 10

    def __init__(self, score):
        self.score     = score
        self.name      = ""
        self.timer     = 0
        self.cursor_on = True
        self.font_big  = pygame.font.SysFont("monospace", 44, bold=True)
        self.font_med  = pygame.font.SysFont("monospace", 26, bold=True)
        self.font_name = pygame.font.SysFont("monospace", 38, bold=True)
        self.font_hint = pygame.font.SysFont("monospace", 18)

    def update(self):
        self.timer += 1
        self.cursor_on = (self.timer // 20) % 2 == 0

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return None
        if event.key == pygame.K_RETURN and self.name.strip():
            return self.name.strip() or "???"
        if event.key == pygame.K_BACKSPACE:
            self.name = self.name[:-1]
        elif event.key == pygame.K_ESCAPE:
            return self.name.strip() or "???"
        elif len(self.name) < self.MAX_CHARS:
            ch = event.unicode
            if ch and (ch.isalnum() or ch in (" ", ".", "_", "-", "!")):
                self.name += ch.upper()
        return None

    def draw(self, surface):
        surface.fill((20, 0, 0))

        # Blood drip decorations
        for bx in range(0, SCREEN_W, 60):
            drip_h = 20 + (bx * 7) % 40
            pygame.draw.rect(surface, (120, 0, 0), (bx + 22, 0, 14, drip_h), border_radius=3)
            pygame.draw.circle(surface, (100, 0, 0), (bx + 29, drip_h + 8), 9)

        cx = SCREEN_W // 2

        title = self.font_big.render("NEW HIGH SCORE!", True, YELLOW)
        for dx, dy in [(-2,0),(2,0),(0,-2),(0,2)]:
            shadow = self.font_big.render("NEW HIGH SCORE!", True, BLACK)
            surface.blit(shadow, shadow.get_rect(center=(cx + dx, 120 + dy)))
        surface.blit(title, title.get_rect(center=(cx, 120)))

        score_lbl = self.font_med.render(f"{self.score:07d}", True, WHITE)
        surface.blit(score_lbl, score_lbl.get_rect(center=(cx, 180)))

        prompt = self.font_med.render("ENTER YOUR NAME:", True, FOAM_WHITE)
        surface.blit(prompt, prompt.get_rect(center=(cx, 260)))

        # Name input box
        box_w, box_h = 380, 54
        box_rect = pygame.Rect(cx - box_w // 2, 292, box_w, box_h)
        pygame.draw.rect(surface, (40, 0, 0), box_rect, border_radius=6)
        pygame.draw.rect(surface, YELLOW, box_rect, 3, border_radius=6)

        display = self.name + ("|" if self.cursor_on else " ")
        name_surf = self.font_name.render(display, True, YELLOW)
        surface.blit(name_surf, name_surf.get_rect(center=box_rect.center))

        # Char counter
        counter = self.font_hint.render(
            f"{len(self.name)}/{self.MAX_CHARS} chars", True, (150, 150, 150))
        surface.blit(counter, counter.get_rect(center=(cx, 360)))

        hint = self.font_hint.render(
            "ENTER to confirm   BACKSPACE to delete", True, (160, 160, 160))
        surface.blit(hint, hint.get_rect(center=(cx, 390)))


class GameOverScreen:
    def __init__(self, score, leaderboard, highlight_name=None):
        self.score          = score
        self.leaderboard    = leaderboard
        self.highlight_name = highlight_name
        self.font_big  = pygame.font.SysFont("monospace", 44, bold=True)
        self.font_med  = pygame.font.SysFont("monospace", 22, bold=True)
        self.font_table= pygame.font.SysFont("monospace", 18, bold=True)
        self.timer     = 0

    def update(self):
        self.timer += 1

    def draw(self, surface):
        surface.fill(OCEAN_DEEP)
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((60, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        cx = SCREEN_W // 2

        # Header
        for dx, dy in [(-3,0),(3,0),(0,-3),(0,3)]:
            s = self.font_big.render("WIPED OUT!", True, BLACK)
            surface.blit(s, s.get_rect(center=(cx + dx, 70 + dy)))
        go = self.font_big.render("WIPED OUT!", True, RED)
        surface.blit(go, go.get_rect(center=(cx, 70)))

        score_lbl = self.font_med.render(
            f"YOUR SCORE: {self.score:07d}", True, WHITE)
        surface.blit(score_lbl, score_lbl.get_rect(center=(cx, 128)))

        # Leaderboard table
        header = self.font_med.render("── TOP SURFERS ──", True, ORANGE)
        surface.blit(header, header.get_rect(center=(cx, 168)))

        for i, entry in enumerate(self.leaderboard[:10]):
            is_highlight = (self.highlight_name
                            and entry["name"] == self.highlight_name
                            and entry["score"] == self.score)
            rank_color = [YELLOW, (200, 200, 200), ORANGE] + [WHITE] * 7
            color = GREEN if is_highlight else rank_color[i]

            rank  = f"{i+1:2}."
            name  = entry["name"][:10].ljust(10)
            score = f"{entry['score']:07d}"
            text  = f"{rank}  {name}  {score}"

            if is_highlight:
                lbl = self.font_table.render(text, True, BLACK)
                bg  = pygame.Surface((lbl.get_width() + 16, lbl.get_height() + 4),
                                     pygame.SRCALPHA)
                bg.fill((*GREEN, 180))
                surface.blit(bg, bg.get_rect(center=(cx, 196 + i * 22)))

            lbl = self.font_table.render(text, True, color)
            surface.blit(lbl, lbl.get_rect(center=(cx, 196 + i * 22)))

        if self.timer > 80 and (self.timer // 25) % 2 == 0:
            again = self.font_med.render(
                "ENTER — PLAY AGAIN     ESC — QUIT", True, FOAM_WHITE)
            surface.blit(again, again.get_rect(center=(cx, 426)))

    def handle_event(self, event):
        if self.timer > 80 and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                return "restart"
            if event.key == pygame.K_ESCAPE:
                return "quit"
        return None


class WipeoutOverlay:
    """Gory red full-screen flash when a local wipes out the player."""
    PHRASES = ["LOCALS ONLY!", "GET WRECKED!", "NOT YOUR WAVE!", "GO HOME KOOK!"]

    def __init__(self):
        self.timer  = 0
        self.phrase = ""

    def trigger(self):
        self.timer  = 50
        self.phrase = random.choice(self.PHRASES)

    def update(self):
        self.timer = max(0, self.timer - 1)

    def draw(self, surface):
        if self.timer <= 0:
            return
        t = self.timer / 50
        alpha = int(200 * t)

        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((160, 0, 0, alpha))
        surface.blit(overlay, (0, 0))

        # Vignette
        vig = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        for r in range(300, 0, -30):
            a = int(80 * t * (1 - r / 300))
            pygame.draw.circle(vig, (120, 0, 0, a),
                               (SCREEN_W // 2, SCREEN_H // 2), r * 2, 60)
        surface.blit(vig, (0, 0))

        font_big = pygame.font.SysFont("monospace", 52, bold=True)
        font_sub = pygame.font.SysFont("monospace", 26, bold=True)
        cx = SCREEN_W // 2

        for dx, dy in [(-3,0),(3,0),(0,-3),(0,3),(-2,-2),(2,-2),(-2,2),(2,2)]:
            s = font_big.render("WIPED OUT!", True, BLACK)
            s.set_alpha(alpha)
            surface.blit(s, s.get_rect(center=(cx + dx, SCREEN_H//2 - 20 + dy)))
        lbl = font_big.render("WIPED OUT!", True, (255, 50, 50))
        lbl.set_alpha(alpha)
        surface.blit(lbl, lbl.get_rect(center=(cx, SCREEN_H//2 - 20)))

        sub = font_sub.render(self.phrase, True, YELLOW)
        sub.set_alpha(alpha)
        surface.blit(sub, sub.get_rect(center=(cx, SCREEN_H//2 + 36)))


class PauseScreen:
    def __init__(self):
        self.font_big = pygame.font.SysFont("monospace", 52, bold=True)
        self.font_med = pygame.font.SysFont("monospace", 26, bold=True)
        self.selected = 0   # 0=resume, 1=quit
        self.timer    = 0

    def update(self):
        self.timer += 1

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = 0
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = 1
            elif event.key == pygame.K_RETURN:
                return "resume" if self.selected == 0 else "quit"
            elif event.key == pygame.K_ESCAPE:
                return "resume"
        return None

    def draw(self, surface):
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        surface.blit(overlay, (0, 0))

        cx = SCREEN_W // 2
        for dx, dy in [(-3,0),(3,0),(0,-3),(0,3)]:
            sh = self.font_big.render("PAUSED", True, BLACK)
            surface.blit(sh, sh.get_rect(center=(cx+dx, 180+dy)))
        surface.blit(self.font_big.render("PAUSED", True, YELLOW),
                     self.font_big.render("PAUSED", True, YELLOW).get_rect(center=(cx, 180)))

        options = ["RESUME", "QUIT"]
        for i, opt in enumerate(options):
            col = GREEN if i == self.selected else WHITE
            lbl = self.font_med.render(
                ("▶ " if i == self.selected else "  ") + opt, True, col)
            surface.blit(lbl, lbl.get_rect(center=(cx, 290 + i * 54)))

        hint = pygame.font.SysFont("monospace", 16).render(
            "ESC / ENTER to resume", True, (140, 140, 140))
        surface.blit(hint, hint.get_rect(center=(cx, 420)))
