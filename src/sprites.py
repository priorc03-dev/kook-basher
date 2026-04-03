"""
sprites.py — loads and caches Kenney platformer sprites.
All callers import get_char() / get_enemy().
"""
import pygame
import os

_BASE  = os.path.join(os.path.dirname(__file__), '..', 'assets',
                      'kenney_platformer_pack', 'Sprites')
_CHARS = os.path.join(_BASE, 'Characters', 'Default')

_cache: dict = {}


def _load_raw(path: str) -> pygame.Surface:
    if path not in _cache:
        _cache[path] = pygame.image.load(path).convert_alpha()
    return _cache[path]


def get_char(color: str, state: str,
             height: int = 56,
             flip_x: bool = False,
             tint: tuple = None) -> pygame.Surface:
    """
    Return a scaled (and optionally tinted/flipped) character sprite.
    color  : yellow | pink | beige | green | purple
    state  : idle | walk_a | walk_b | jump | hit | duck | front
    height : target pixel height (width scaled proportionally)
    tint   : (R,G,B) multiplied onto the sprite (BLEND_MULT)
    """
    key = (color, state, height, flip_x, tint)
    if key in _cache:
        return _cache[key]

    path = os.path.join(_CHARS, f"character_{color}_{state}.png")
    raw  = _load_raw(path)

    # Scale to target height keeping aspect ratio
    rw, rh = raw.get_size()
    new_w  = int(rw * height / rh)
    surf   = pygame.transform.smoothscale(raw, (new_w, height))

    if tint:
        tint_surf = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
        tint_surf.fill((*tint, 255))
        surf = surf.copy()
        surf.blit(tint_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    if flip_x:
        surf = pygame.transform.flip(surf, True, False)

    _cache[key] = surf
    return surf


def overlay_floaties(surface: pygame.Surface,
                     color: tuple,
                     outline: tuple) -> pygame.Surface:
    """
    Draw arm floaties (water wings) over an already-scaled character surface.
    Returns a new surface with floaties drawn on top.
    """
    surf = surface.copy()
    w, h = surf.get_size()

    arm_y  = int(h * 0.30)   # vertical centre of arm area
    arm_h  = int(h * 0.12)   # floatie height
    arm_w  = int(h * 0.18)   # floatie width

    # Left floatie
    pygame.draw.ellipse(surf, color,
                        (-arm_w // 2, arm_y - arm_h // 2, arm_w, arm_h))
    pygame.draw.ellipse(surf, outline,
                        (-arm_w // 2, arm_y - arm_h // 2, arm_w, arm_h), 2)

    # Right floatie
    pygame.draw.ellipse(surf, color,
                        (w - arm_w // 2, arm_y - arm_h // 2, arm_w, arm_h))
    pygame.draw.ellipse(surf, outline,
                        (w - arm_w // 2, arm_y - arm_h // 2, arm_w, arm_h), 2)

    return surf
