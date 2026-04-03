import pygame
from constants import *


class HUD:
    def __init__(self):
        self.font_large = pygame.font.SysFont("monospace", 28, bold=True)
        self.font_med   = pygame.font.SysFont("monospace", 20, bold=True)
        self.font_small = pygame.font.SysFont("monospace", 14)
        self.popups     = []   # [(text, x, y, timer, color)]

    def add_popup(self, text, x, y, color=YELLOW):
        self.popups.append([text, x, y, 60, color])

    def update(self):
        self.popups = [[t, x, y - 1, timer - 1, c]
                       for t, x, y, timer, c in self.popups if timer > 0]

    def draw(self, surface, player, wave_num, wave_timer, zone):
        self._draw_score(surface, player.score)
        self._draw_lives(surface, player.lives)
        self._draw_combo(surface, player.combo)
        self._draw_wave_info(surface, wave_num, wave_timer)
        self._draw_zone(surface, zone)
        self._draw_speed(surface, player.speed, player.SPEED_MAX)
        self._draw_popups(surface)

    def _draw_score(self, surface, score):
        label = self.font_large.render(f"{score:07d}", True, WHITE)
        surface.blit(label, (SCREEN_W // 2 - label.get_width() // 2, 8))

    def _draw_lives(self, surface, lives):
        label = self.font_med.render("BOARDS:", True, WHITE)
        surface.blit(label, (12, 10))
        for i in range(PLAYER_LIVES):
            color = YELLOW if i < lives else (60, 60, 80)
            pygame.draw.rect(surface, color, (120 + i * 28, 12, 22, 10), border_radius=3)

    def _draw_combo(self, surface, combo):
        if combo > 1:
            label = self.font_med.render(f"x{combo} COMBO", True, ORANGE)
            surface.blit(label, (12, 36))

    def _draw_wave_info(self, surface, wave_num, wave_timer):
        is_boss = wave_num % 2 == 0
        if is_boss:
            label = self.font_small.render(
                f"WAVE {wave_num}  BOSS", True, (255, 80, 80))
        else:
            label = self.font_small.render(
                f"WAVE {wave_num}   {max(0, int(wave_timer))}s", True, WHITE)
        surface.blit(label, (SCREEN_W - label.get_width() - 12, 10))

    def _draw_zone(self, surface, zone):
        colors = {"lip": (200, 255, 200), "pocket": FOAM_WHITE, "flats": (180, 200, 255)}
        color  = colors.get(zone, WHITE)
        label  = self.font_small.render(zone.upper(), True, color)
        surface.blit(label, (SCREEN_W - label.get_width() - 12, 30))

    def _draw_speed(self, surface, speed, max_speed):
        # Vertical speed bar on the left side
        bar_x, bar_y = 12, 60
        bar_w, bar_h = 10, 120
        # Background
        pygame.draw.rect(surface, (30, 30, 50), (bar_x, bar_y, bar_w, bar_h))
        # Fill
        fill_h = int(bar_h * speed / max_speed)
        if fill_h > 0:
            # Color: green at low, yellow mid, red high
            frac = speed / max_speed
            if frac < 0.4:
                col = (80, 200, 80)
            elif frac < 0.7:
                col = (240, 210, 40)
            else:
                col = (240, 80, 30)
            pygame.draw.rect(surface, col,
                             (bar_x, bar_y + bar_h - fill_h, bar_w, fill_h))
        pygame.draw.rect(surface, WHITE, (bar_x, bar_y, bar_w, bar_h), 1)
        # Label
        lbl = self.font_small.render("SPD", True, WHITE)
        surface.blit(lbl, (bar_x - 1, bar_y + bar_h + 3))
        # Trick threshold line at speed=15 (minimum for any trick)
        thresh_y = bar_y + bar_h - int(bar_h * 15 / max_speed)
        pygame.draw.line(surface, (100, 255, 100),
                         (bar_x, thresh_y), (bar_x + bar_w, thresh_y), 1)

    def _draw_popups(self, surface):
        for text, x, y, timer, color in self.popups:
            alpha = min(255, timer * 5)
            label = self.font_med.render(text, True, color)
            label.set_alpha(alpha)
            surface.blit(label, (int(x) - label.get_width() // 2, int(y)))
