import pygame
import math
from constants import *


class Wave:
    """Draws and animates the scrolling wave background."""

    def __init__(self):
        self.scroll = 0.0
        self.speed = SCROLL_SPEED_BASE
        self.time = 0.0

    def update(self, dt):
        self.time += dt
        self.scroll += self.speed
        if self.scroll > SCREEN_W:
            self.scroll -= SCREEN_W

    def draw(self, surface):
        self._draw_sky(surface)
        self._draw_ocean(surface)
        self._draw_wave_face(surface)
        self._draw_foam(surface)
        self._draw_zone_debug(surface)

    # ------------------------------------------------------------------
    def _draw_sky(self, surface):
        for y in range(WAVE_TOP_Y):
            t = y / WAVE_TOP_Y
            r = int(SKY_TOP[0] + (SKY_BTM[0] - SKY_TOP[0]) * t)
            g = int(SKY_TOP[1] + (SKY_BTM[1] - SKY_TOP[1]) * t)
            b = int(SKY_TOP[2] + (SKY_BTM[2] - SKY_TOP[2]) * t)
            pygame.draw.line(surface, (r, g, b), (0, y), (SCREEN_W, y))

    def _draw_ocean(self, surface):
        # Solid deep ocean below the wave
        pygame.draw.rect(surface, OCEAN_DEEP,
                         (0, WAVE_BTM_Y, SCREEN_W, SCREEN_H - WAVE_BTM_Y))

    def _draw_wave_face(self, surface):
        # Build a polygon for the wave face with animated wobble
        pts = [(0, SCREEN_H)]
        for x in range(0, SCREEN_W + 1, 4):
            wobble = (
                math.sin((x + self.scroll) * 0.015 + self.time * 1.2) * 18
                + math.sin((x + self.scroll) * 0.035 + self.time * 2.1) * 8
            )
            lip_y = WAVE_TOP_Y + wobble
            pts.append((x, lip_y))
        pts.append((SCREEN_W, SCREEN_H))
        pygame.draw.polygon(surface, WAVE_FACE, pts)

        # Pocket highlight strip
        pocket_pts = []
        for x in range(0, SCREEN_W + 1, 4):
            wobble = (
                math.sin((x + self.scroll) * 0.015 + self.time * 1.2) * 18
                + math.sin((x + self.scroll) * 0.035 + self.time * 2.1) * 8
            )
            lip_y = WAVE_TOP_Y + wobble
            pocket_pts.append((x, lip_y + WAVE_LIP_H))
        pocket_pts_full = (
            [(0, SCREEN_H)]
            + pocket_pts
            + [(SCREEN_W, SCREEN_H)]
        )
        pocket_surf = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        pygame.draw.polygon(pocket_surf, (20, 100, 180, 140), pocket_pts_full)
        surface.blit(pocket_surf, (0, 0))

    def _draw_foam(self, surface):
        # Animated foam line at the lip
        for x in range(0, SCREEN_W, 12):
            wobble = (
                math.sin((x + self.scroll) * 0.015 + self.time * 1.2) * 18
                + math.sin((x + self.scroll) * 0.035 + self.time * 2.1) * 8
            )
            lip_y = int(WAVE_TOP_Y + wobble)
            foam_h = int(6 + math.sin((x + self.scroll * 0.5) * 0.08) * 3)
            alpha = int(180 + math.sin(self.time * 3 + x * 0.05) * 50)
            foam_surf = pygame.Surface((10, foam_h + 4), pygame.SRCALPHA)
            foam_surf.fill((*FOAM_WHITE, alpha))
            surface.blit(foam_surf, (x, lip_y - 2))

    def _draw_zone_debug(self, surface):
        # Subtle zone indicator lines (remove later if unwanted)
        pass

    def get_lip_y(self, x=PLAYER_X):
        """Return the animated y position of the lip at a given x."""
        wobble = (
            math.sin((x + self.scroll) * 0.015 + self.time * 1.2) * 18
            + math.sin((x + self.scroll) * 0.035 + self.time * 2.1) * 8
        )
        return WAVE_TOP_Y + wobble

    def get_zone(self, y, x=PLAYER_X):
        """Return 'lip', 'pocket', or 'flats' based on player y."""
        lip_y = self.get_lip_y(x)
        if y < lip_y + WAVE_LIP_H:
            return "lip"
        elif y < lip_y + WAVE_LIP_H + WAVE_POCKET_H:
            return "pocket"
        else:
            return "flats"
