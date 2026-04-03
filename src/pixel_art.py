"""
pixel_art.py — Chunky cartoon pixel-art character sprites.
Art style: bold shapes, vibrant saturated colors, expressive faces,
visible muscle/body definition. 3 screen-pixels per art-pixel.
"""
import pygame

_P = 3          # screen pixels per art-pixel
_cache: dict = {}


def _s(w, h):
    return pygame.Surface((w * _P, h * _P), pygame.SRCALPHA)


def _f(surf, x, y, w, h, c):
    """Fill (x,y,w,h) art-pixel block."""
    if w > 0 and h > 0:
        surf.fill(c, (x * _P, y * _P, w * _P, h * _P))


# ── Shared colours ────────────────────────────────────────────────────────────
_BLACK    = (0,   0,   0)
_WHITE    = (255, 255, 255)

# Player — tanned surfer with curly brown hair
_PL_SKIN  = (210, 152, 84)
_PL_DARK  = (158, 105, 48)
_PL_HAIR  = (88,  46,  14)
_PL_HAIR2 = (122, 66,  22)
_PL_TEAL  = (48,  172, 148)
_PL_TEAL2 = (28,  130, 108)

# Kook male — pasty tourist with bucket hat
_KM_SKIN  = (238, 202, 158)
_KM_DARK  = (192, 150, 104)
_KM_HAT   = (40,  50,  115)
_KM_NAVY  = (40,  50,  115)
_KM_NAVY2 = (26,  34,  88)
_KM_FLOA  = (215, 55,  55)   # red arm floaties
_KM_FLOA2 = (175, 30,  30)

# Kook female — pale girl with bikini
_KF_SKIN  = (238, 202, 158)
_KF_DARK  = (192, 150, 104)
_KF_HAIR  = (158, 78,  28)
_KF_HAIR2 = (195, 108, 48)
_KF_BIKI  = (222, 58,  128)  # hot-pink bikini
_KF_BIKI2 = (172, 32,  95)
_KF_FLOA  = (58,  118, 218)  # blue arm floaties
_KF_FLOA2 = (32,  80,  172)

# Local — muscular darker-skinned surfer, beard, angry
_LC_SKIN  = (175, 115, 58)
_LC_DARK  = (128, 78,  32)
_LC_HAIR  = (38,  30,  18)
_LC_BEAR  = (52,  40,  22)
_LC_TEAL  = (48,  172, 148)
_LC_TEAL2 = (28,  130, 108)


# ── Player ────────────────────────────────────────────────────────────────────
def get_player(state: str) -> pygame.Surface:
    key = ("player", state)
    if key not in _cache:
        _cache[key] = _build_player(state)
    return _cache[key]


def _build_player(state: str) -> pygame.Surface:
    """Tanned surfer with curly brown hair, teal shorts. 16×22 art-px, facing right."""
    s = _s(16, 22)
    SK, DK = _PL_SKIN, _PL_DARK
    HR, HH = _PL_HAIR, _PL_HAIR2
    SH, SD = _PL_TEAL, _PL_TEAL2

    # ── Curly hair ──────────────────────────────
    _f(s,  4, 0,  7, 1, HR)   # top spikes
    _f(s,  5, 0,  2, 1, HH)   # highlight spike
    _f(s,  2, 1, 11, 3, HR)   # main mass
    _f(s,  3, 1,  5, 1, HH)   # highlight L
    _f(s,  8, 1,  4, 1, HH)   # highlight R
    _f(s,  1, 2,  1, 1, HR)   # left curl
    _f(s, 13, 2,  1, 1, HR)   # right curl
    _f(s,  3, 4,  9, 1, HR)   # forehead edge

    # ── Head ────────────────────────────────────
    _f(s,  3, 4,  9, 4, SK)
    _f(s,  4, 5,  2, 2, (48, 24, 8))   # left eye
    _f(s,  9, 5,  2, 2, (48, 24, 8))   # right eye
    _f(s,  5, 5,  1, 1, (90, 45, 18))  # left iris highlight
    _f(s, 10, 5,  1, 1, (90, 45, 18))  # right iris highlight
    _f(s,  3, 6,  1, 1, (238, 132, 112))  # left cheek
    _f(s, 11, 6,  1, 1, (238, 132, 112))  # right cheek
    _f(s,  7, 6,  1, 1, DK)             # nose shadow
    _f(s,  5, 7,  5, 1, (172, 72, 58))  # mouth

    # ── Neck ────────────────────────────────────
    _f(s,  7, 8,  2, 1, SK)

    # ── Torso (shirtless) ───────────────────────
    _f(s,  4, 9,  7, 5, SK)
    _f(s,  4, 9,  7, 1, DK)   # shoulder shadow
    _f(s,  5,11,  5, 1, DK)   # pec line
    _f(s,  6,12,  3, 1, DK)   # upper abs
    _f(s,  6,13,  3, 1, DK)   # lower abs

    # ── Arms ────────────────────────────────────
    if state == "jump":
        _f(s,  1, 8, 3, 2, SK); _f(s,  0, 7, 1, 1, DK)   # left up
        _f(s, 11, 8, 3, 2, SK); _f(s, 14, 7, 1, 1, DK)   # right up
    elif state == "hit":
        _f(s,  1,12, 3, 2, SK); _f(s,  0,14, 1, 1, DK)
        _f(s, 11,12, 3, 2, SK); _f(s, 14,14, 1, 1, DK)
    else:
        la = {"walk_a": 1, "walk_b": -1}.get(state, 0)
        _f(s,  1, 10+la, 3, 2, SK); _f(s,  0, 11+la, 1, 1, DK)   # left
        _f(s, 11, 10-la, 3, 2, SK); _f(s, 14, 11-la, 1, 1, DK)   # right

    # ── Shorts (teal) ───────────────────────────
    _f(s,  3,14, 9, 4, SH)
    _f(s,  3,14, 9, 1, SD)   # waistband
    _f(s,  3,17, 4, 1, SD)   # left pocket
    _f(s,  8,17, 4, 1, SD)   # right pocket

    # ── Legs ────────────────────────────────────
    if state == "jump":
        _f(s, 4,18, 3, 2, SK); _f(s, 9,18, 3, 2, SK)   # thighs
        _f(s, 3,20, 3, 2, SK); _f(s, 9,20, 3, 2, SK)   # shins bent
    else:
        wa = {"walk_a": 1, "walk_b": -1}.get(state, 0)
        _f(s, 4,18, 3, 4, SK)
        _f(s, 4+wa, 21, 3, 1, DK)   # left foot
        _f(s, 9,18, 3, 4, SK)
        _f(s, 9-wa, 21, 3, 1, DK)   # right foot

    return s


# ── Kook Male ────────────────────────────────────────────────────────────────
def get_kook(variant: str, state: str) -> pygame.Surface:
    key = ("kook", variant, state)
    if key not in _cache:
        fn = _build_kook_female if variant == "female" else _build_kook_male
        _cache[key] = fn(state)
    return _cache[key]


def _build_kook_male(state: str) -> pygame.Surface:
    """Pasty tourist, bucket hat, navy shorts, red arm floaties. 16×22 art-px."""
    s = _s(16, 22)
    SK, DK = _KM_SKIN, _KM_DARK
    HT, SH, SD = _KM_HAT, _KM_NAVY, _KM_NAVY2
    FL, FL2 = _KM_FLOA, _KM_FLOA2

    # ── Bucket hat ──────────────────────────────
    _f(s, 2, 0, 11, 1, HT)    # brim
    _f(s, 3, 1,  9, 3, HT)    # crown
    _f(s, 5, 1,  3, 1, (60, 72, 148))  # hat highlight

    # ── Head ────────────────────────────────────
    _f(s, 3, 4, 9, 4, SK)
    _f(s, 4, 5, 2, 1, (48, 28, 10))
    _f(s, 9, 5, 2, 1, (48, 28, 10))
    _f(s, 3, 6, 1, 1, (255, 162, 142))  # sunburn cheek L
    _f(s,11, 6, 1, 1, (255, 162, 142))  # sunburn cheek R
    _f(s, 7, 6, 1, 1, DK)              # nose
    _f(s, 5, 7, 5, 1, (195, 95, 85))   # open-mouth panic
    _f(s, 6, 7, 3, 1, (80, 28, 20))    # inner mouth dark

    # ── Neck ────────────────────────────────────
    _f(s, 7, 8, 2, 1, SK)

    # ── Torso ───────────────────────────────────
    _f(s, 4, 9, 7, 5, SK)
    _f(s, 4, 9, 7, 1, DK)
    _f(s, 5,11, 5, 1, DK)
    _f(s, 6,12, 3, 1, DK)

    # ── Arm floaties (puffy red ovals) ──────────
    _f(s, 0, 9, 3, 2, FL2)   # left outer dark
    _f(s, 1, 9, 2, 2, FL)    # left inner
    _f(s,12, 9, 3, 2, FL2)   # right outer dark
    _f(s,12, 9, 2, 2, FL)    # right inner

    # ── Arms ────────────────────────────────────
    la = {"walk_a": 1, "walk_b": -1}.get(state, 0)
    _f(s, 1,11+la, 3, 2, SK); _f(s, 0,12+la, 1, 1, DK)
    _f(s,11,11-la, 3, 2, SK); _f(s,14,12-la, 1, 1, DK)

    # ── Navy shorts ─────────────────────────────
    _f(s, 3,14, 9, 4, SH)
    _f(s, 3,14, 9, 1, SD)
    _f(s, 3,17, 4, 1, SD)
    _f(s, 8,17, 4, 1, SD)

    # ── Legs (pale & thin) ──────────────────────
    wa = {"walk_a": 1, "walk_b": -1}.get(state, 0)
    _f(s, 4,18, 3, 4, SK); _f(s, 4+wa,21, 3, 1, DK)
    _f(s, 9,18, 3, 4, SK); _f(s, 9-wa,21, 3, 1, DK)

    return s


def _build_kook_female(state: str) -> pygame.Surface:
    """Pale girl surfer with ponytail, pink bikini, blue arm floaties. 16×22 art-px."""
    s = _s(16, 22)
    SK, DK = _KF_SKIN, _KF_DARK
    GH, GH2 = _KF_HAIR, _KF_HAIR2
    BK, BK2 = _KF_BIKI, _KF_BIKI2
    FL, FL2 = _KF_FLOA, _KF_FLOA2

    # ── Hair (ponytail) ─────────────────────────
    _f(s, 3, 0, 9, 4, GH)    # main hair
    _f(s, 4, 1, 5, 1, GH2)   # highlight
    _f(s,12, 1, 2, 5, GH)    # ponytail right
    _f(s, 2, 2, 1, 2, GH)    # left side

    # ── Head ────────────────────────────────────
    _f(s, 3, 4, 9, 4, SK)
    _f(s, 4, 5, 2, 1, (55, 28, 12))   # eyes
    _f(s, 9, 5, 2, 1, (55, 28, 12))
    _f(s, 4, 5, 1, 1, (195, 88, 88))  # eye liner
    _f(s, 9, 5, 1, 1, (195, 88, 88))
    _f(s, 3, 6, 1, 1, (248, 162, 148))
    _f(s,11, 6, 1, 1, (248, 162, 148))
    _f(s, 7, 6, 1, 1, DK)
    _f(s, 5, 7, 5, 1, (210, 88, 88))  # lipstick

    # ── Neck ────────────────────────────────────
    _f(s, 7, 8, 2, 1, SK)

    # ── Torso + bikini top ───────────────────────
    _f(s, 4, 9, 7, 5, SK)    # skin
    _f(s, 4, 9, 7, 1, DK)    # shoulders
    _f(s, 5, 9, 5, 2, BK)    # bikini top
    _f(s, 5, 9, 5, 1, BK2)   # top edge
    _f(s, 5,11, 5, 1, DK)
    _f(s, 6,12, 3, 1, DK)

    # ── Arm floaties (blue) ─────────────────────
    _f(s, 0, 9, 3, 2, FL2)
    _f(s, 1, 9, 2, 2, FL)
    _f(s,12, 9, 3, 2, FL2)
    _f(s,12, 9, 2, 2, FL)

    # ── Arms ────────────────────────────────────
    la = {"walk_a": 1, "walk_b": -1}.get(state, 0)
    _f(s, 1,11+la, 3, 2, SK); _f(s, 0,12+la, 1, 1, DK)
    _f(s,11,11-la, 3, 2, SK); _f(s,14,12-la, 1, 1, DK)

    # ── Bikini bottom ───────────────────────────
    _f(s, 4,14, 7, 3, BK)
    _f(s, 4,14, 7, 1, BK2)
    # gaps for thighs
    _f(s, 3,14, 1, 3, SK)   # left hip skin
    _f(s,11,14, 1, 3, SK)   # right hip skin

    # ── Legs ────────────────────────────────────
    wa = {"walk_a": 1, "walk_b": -1}.get(state, 0)
    _f(s, 4,17, 3, 5, SK); _f(s, 4+wa,21, 3, 1, DK)
    _f(s, 9,17, 3, 5, SK); _f(s, 9-wa,21, 3, 1, DK)

    return s


# ── Local ─────────────────────────────────────────────────────────────────────
def get_local(aggro: bool, state: str) -> pygame.Surface:
    key = ("local", aggro, state)
    if key not in _cache:
        _cache[key] = _build_local(aggro, state)
    return _cache[key]


def _build_local(aggro: bool, state: str) -> pygame.Surface:
    """Muscular aggressive local, dark spiky hair, beard, teal shorts. 18×22 art-px."""
    s = _s(18, 22)
    SK, DK = _LC_SKIN, _LC_DARK
    HR = _LC_HAIR
    BD = _LC_BEAR
    SH, SD = _LC_TEAL, _LC_TEAL2

    # ── Spiky dark hair ──────────────────────────
    _f(s, 4, 0, 10, 1, HR)   # spikes row
    _f(s, 6, 0,  1, 1, (58, 48, 30))  # spike hi
    _f(s, 3, 1, 11, 3, HR)
    _f(s, 2, 2,  1, 1, HR)
    _f(s,14, 2,  1, 1, HR)
    _f(s, 5, 4, 10, 1, HR)   # hair bottom

    # ── Head (square jaw) ───────────────────────
    _f(s, 4, 4, 10, 4, SK)
    # Furrowed brows (thick, angled)
    _f(s, 4, 4,  4, 1, (48, 32, 18))
    _f(s, 9, 4,  4, 1, (48, 32, 18))
    # Narrow angry eyes
    _f(s, 4, 5,  3, 2, (32, 18, 6))
    _f(s,10, 5,  3, 2, (32, 18, 6))
    # Nose bridge
    _f(s, 8, 5,  2, 2, DK)
    # Beard stubble
    _f(s, 4, 7, 10, 1, BD)
    _f(s, 5, 6,  8, 1, BD)
    # Gritted teeth
    _f(s, 6, 7,  6, 1, (210, 190, 160))
    _f(s, 8, 7,  1, 1, DK)

    # ── Neck (thick) ────────────────────────────
    _f(s, 8, 8, 2, 1, SK)

    # ── Wide muscular torso ──────────────────────
    _f(s, 4, 9, 10, 5, SK)
    _f(s, 4, 9, 10, 1, DK)   # trap shadows
    # Pecs
    _f(s, 5,10,  4, 1, DK)
    _f(s,10,10,  4, 1, DK)
    # Six-pack abs
    _f(s, 8,11,  2, 1, DK)   # center line
    _f(s, 6,12,  2, 1, DK)   # left abs
    _f(s,10,12,  2, 1, DK)   # right abs
    _f(s, 6,13,  2, 1, DK)
    _f(s,10,13,  2, 1, DK)

    # ── Arms ────────────────────────────────────
    if aggro:
        # Left arm: fist raised high
        _f(s, 2, 8, 4, 2, SK)   # upper arm raised
        _f(s, 0, 6, 3, 2, SK)   # forearm up
        _f(s, 0, 5, 3, 2, DK)   # fist (dark)
        # Right arm: threatening low
        _f(s,14,10, 3, 2, SK)
        _f(s,16,12, 2, 2, DK)   # fist
    else:
        la = {"walk_a": 1, "walk_b": -1}.get(state, 0)
        # Left arm: slightly raised (intimidating)
        _f(s, 1, 9+la, 3, 2, SK); _f(s, 0,10+la, 2, 2, DK)
        # Right arm
        _f(s,14, 9-la, 3, 2, SK); _f(s,15,11-la, 2, 2, DK)

    # ── Teal board shorts ───────────────────────
    _f(s, 4,14, 10, 4, SH)
    _f(s, 4,14, 10, 1, SD)   # waistband
    _f(s, 4,17,  4, 1, SD)
    _f(s,10,17,  4, 1, SD)

    # ── Thick muscular legs ──────────────────────
    wa = {"walk_a": 1, "walk_b": -1}.get(state, 0)
    # Left leg
    _f(s, 5,18, 3, 4, SK)
    _f(s, 5,17, 3, 1, DK)    # calf shadow
    _f(s, 5+wa,21, 3, 1, DK)
    # Right leg
    _f(s,10,18, 3, 4, SK)
    _f(s,10,17, 3, 1, DK)
    _f(s,10-wa,21, 3, 1, DK)

    return s


# ── Boogie Boarder ────────────────────────────────────────────────────────────

def _build_boogie_boarder(variant: str) -> pygame.Surface:
    """20×10 art-pixel canvas (60×30 screen px). Person lying prone on board."""
    s = _s(20, 10)

    # ── Board: rows 6-9, full width ──────────────────────────────────────────
    _f(s,  0, 6, 20, 4, (255, 110,  40))   # main orange
    _f(s,  0, 6, 20, 1, (255, 165,  90))   # shine on top row
    _f(s,  0, 9, 20, 1, (200,  70,  15))   # dark bottom edge

    # Board fins: rows 7-9, cols 17-19
    _f(s, 17, 7, 3, 3, (200, 70, 15))

    # ── Person ───────────────────────────────────────────────────────────────
    SKIN = (210, 152, 84)
    if variant == "female":
        HAIR = (158, 78, 28)
    else:
        HAIR = (90, 48, 14)

    # Hair: cols 0-2, rows 1-3
    _f(s, 0, 1, 3, 3, HAIR)

    # Head: cols 2-4, rows 2-4
    _f(s, 2, 2, 3, 3, SKIN)

    # Eye: col 3, row 2 (single art-pixel)
    _f(s, 3, 2, 1, 1, (48, 24, 8))

    # Body/torso: cols 4-10, rows 3-5
    _f(s, 4, 3, 7, 3, SKIN)

    # Female bikini strap across body rows 3-4, cols 4-10
    if variant == "female":
        _f(s, 4, 3, 7, 2, (222, 58, 128))

    # Shorts: cols 10-13, rows 3-5
    _f(s, 10, 3, 4, 3, (48, 172, 148))

    # Legs: cols 13-17, rows 3-5
    _f(s, 13, 3, 4, 3, SKIN)

    # Feet kicked up: cols 16-19, rows 1-3
    _f(s, 16, 1, 4, 3, SKIN)

    return s


def get_boogie_boarder(variant: str) -> pygame.Surface:
    key = ("boogie_boarder", variant)
    if key not in _cache:
        _cache[key] = _build_boogie_boarder(variant)
    return _cache[key]


# ── Paddle Boarder ────────────────────────────────────────────────────────────

def _build_paddle_boarder(variant: str) -> pygame.Surface:
    """16×22 art-pixel canvas (48×66 screen px). Standing tourist with SUP paddle."""
    s = _s(16, 22)

    SKIN = (238, 202, 158)
    DARK = (192, 150, 104)
    HAT  = (40,  50,  115)
    NAVY = (40,  50,  115)
    BIKI = (222, 58,  128)
    HAIR = (158, 78,  28)

    if variant == "female":
        # Ponytail instead of bucket hat
        _f(s, 4,  0, 6, 1, HAIR)   # hair top
        _f(s, 3,  1, 7, 2, HAIR)   # hair sides
        _f(s, 2,  1, 2, 3, HAIR)   # ponytail left drape
        _f(s, 9,  1, 3, 4, HAIR)   # ponytail right drape
    else:
        # Bucket hat: cols 2-12, rows 0-3
        _f(s,  2, 0, 10, 1, HAT)   # brim
        _f(s,  3, 1,  8, 3, HAT)   # crown

    # Head: cols 4-10, rows 4-7
    _f(s, 4, 4, 6, 4, SKIN)

    # Eyes
    _f(s, 5, 5, 1, 1, (48, 24, 8))
    _f(s, 8, 5, 1, 1, (48, 24, 8))

    # Mouth
    _f(s, 6, 6, 2, 1, DARK)

    # Neck: cols 6-8, row 8
    _f(s, 6, 8, 2, 1, SKIN)

    # Torso: cols 3-12, rows 9-13
    _f(s, 3, 9, 10, 5, SKIN)

    if variant == "female":
        # Bikini top across torso rows 9-10
        _f(s, 3, 9, 10, 2, BIKI)

    # Arms
    _f(s, 1, 9, 3, 4, SKIN)    # left arm
    _f(s,11, 9, 3, 4, SKIN)    # right arm

    # Shorts/board shorts: cols 3-12, rows 14-17
    _f(s, 3, 14, 10, 4, NAVY)

    # Legs: cols 4-6 and 8-10, rows 18-21
    _f(s, 4, 18, 3, 4, SKIN)
    _f(s, 8, 18, 3, 4, SKIN)

    # ── Paddle: diagonal brown line from (col10, row2) to (col13, row18) ─────
    BROWN = (155, 95, 45)
    BLADE = (140, 80, 35)
    # Draw paddle shaft as a series of art-pixel blocks along the diagonal
    total_rows = 16  # row 2 to row 18
    total_cols =  3  # col 10 to col 13
    for step in range(total_rows + 1):
        px = 10 + round(total_cols * step / total_rows)
        py = 2 + step
        _f(s, px, py, 1, 1, BROWN)

    # Paddle blade at bottom: cols 13-15, rows 18-21
    _f(s, 12, 18, 4, 4, BLADE)

    return s


def get_paddle_boarder(variant: str) -> pygame.Surface:
    key = ("paddle_boarder", variant)
    if key not in _cache:
        _cache[key] = _build_paddle_boarder(variant)
    return _cache[key]


# ── Lifesaver Kid ─────────────────────────────────────────────────────────────

def _build_lifesaver_kid(ring_color: tuple) -> pygame.Surface:
    """12×14 art-pixel canvas (36×42 screen px). Child inside inflatable ring."""
    s = _s(12, 14)

    SKIN  = (235, 200, 155)
    HAIR  = (100,  60,  20)
    EYE   = (48,   24,   8)
    WHITE = (255, 255, 255)

    # ── Kid's head: cols 4-8, rows 0-2 ───────────────────────────────────────
    _f(s, 4, 0, 4, 3, SKIN)

    # Hair: cols 3-8, row 0
    _f(s, 3, 0, 6, 1, HAIR)

    # Eyes at (5,1) and (7,1)
    _f(s, 5, 1, 1, 1, EYE)
    _f(s, 7, 1, 1, 1, EYE)

    # ── Ring (donut shape) ────────────────────────────────────────────────────
    # Top arc: cols 2-9, rows 3-4 — ring_color, then white override for right half
    _f(s, 2, 3, 8, 2, ring_color)
    # Alternating white quarter (cols 5-9, rows 3-4) for 4-quadrant look
    _f(s, 5, 3, 5, 2, WHITE)

    # Left side: cols 1-2, rows 4-9
    _f(s, 1, 4, 2, 6, ring_color)

    # Right side: cols 9-10, rows 4-9
    _f(s, 9, 4, 2, 6, ring_color)

    # Bottom arc: cols 2-9, rows 9-10 — white (alternating look)
    _f(s, 2, 9, 8, 2, WHITE)

    # Interior hole: cols 3-8, rows 5-8 — explicitly NOT filled (stays transparent)

    # ── Kid torso visible in hole: cols 4-7, rows 5-7 ────────────────────────
    _f(s, 4, 5, 4, 3, SKIN)

    # ── Arms ─────────────────────────────────────────────────────────────────
    # Left arm out: cols 0-1, row 6
    _f(s, 0, 6, 2, 1, SKIN)
    # Right arm out: cols 10-11, row 6
    _f(s, 10, 6, 2, 1, SKIN)

    # ── Legs dangling: rows 11-13 ─────────────────────────────────────────────
    _f(s, 4, 11, 2, 3, SKIN)
    _f(s, 7, 11, 2, 3, SKIN)

    return s


def get_lifesaver_kid(ring_color: tuple) -> pygame.Surface:
    key = ("lifesaver_kid", ring_color)
    if key not in _cache:
        _cache[key] = _build_lifesaver_kid(ring_color)
    return _cache[key]


# ══════════════════════════════════════════════════════════════════════════════
# BOSS SPRITES
# ══════════════════════════════════════════════════════════════════════════════

# ── Sharkington (shark with glasses) ─────────────────────────────────────────
_SHARK_GREY   = (120, 130, 140)
_SHARK_DARK   = (80, 88, 98)
_SHARK_BELLY  = (210, 215, 220)
_SHARK_FIN    = (100, 110, 120)
_GLASSES      = (50, 40, 30)
_TEETH        = (245, 245, 255)

def _build_sharkington(state):
    # 28w × 14h art pixels (84×42 screen)
    s = _s(28, 14)

    # Body — elongated oval
    _f(s, 4, 4, 20, 7, _SHARK_GREY)
    _f(s, 2, 5, 24, 5, _SHARK_GREY)
    _f(s, 1, 6, 26, 3, _SHARK_GREY)

    # Belly
    _f(s, 4, 8, 18, 2, _SHARK_BELLY)
    _f(s, 6, 10, 14, 1, _SHARK_BELLY)

    # Snout
    _f(s, 26, 6, 2, 3, _SHARK_GREY)

    # Tail fin
    _f(s, 0, 3, 2, 2, _SHARK_FIN)
    _f(s, 0, 9, 2, 2, _SHARK_FIN)
    _f(s, 0, 5, 1, 4, _SHARK_FIN)

    # Dorsal fin
    _f(s, 12, 2, 3, 3, _SHARK_FIN)
    _f(s, 13, 1, 2, 1, _SHARK_FIN)
    _f(s, 14, 0, 1, 1, _SHARK_FIN)

    # Teeth (bottom of snout)
    _f(s, 24, 9, 1, 1, _TEETH)
    _f(s, 26, 9, 1, 1, _TEETH)
    _f(s, 25, 10, 1, 1, _TEETH)

    # Eye
    _f(s, 22, 5, 2, 2, _WHITE)
    _f(s, 23, 5, 1, 1, _BLACK)

    # Glasses — rectangular frames around eye
    _f(s, 20, 4, 6, 1, _GLASSES)
    _f(s, 20, 7, 6, 1, _GLASSES)
    _f(s, 20, 4, 1, 4, _GLASSES)
    _f(s, 25, 4, 1, 4, _GLASSES)
    # Arm/bridge of glasses
    _f(s, 18, 5, 2, 1, _GLASSES)

    # Angry brow
    if state == "angry":
        _f(s, 22, 4, 2, 1, _SHARK_DARK)

    # Mouth line
    _f(s, 24, 8, 4, 1, _SHARK_DARK)

    return s


def get_sharkington(state="idle"):
    key = ("sharkington", state)
    if key not in _cache:
        _cache[key] = _build_sharkington(state)
    return _cache[key]


# ── Mermpeople ───────────────────────────────────────────────────────────────
_MERM_SKIN  = (180, 145, 100)
_MERM_DARK  = (140, 108, 68)
_MERM_TAIL  = (40, 180, 140)
_MERM_TAIL2 = (30, 145, 110)
_MERM_FIN   = (50, 200, 160)
_MERM_PINK  = (220, 130, 150)

def _build_mermpeople(state):
    # 16w × 26h art pixels (48×78 screen)
    s = _s(16, 26)

    # Head appendage (flesh-colored, on top of head)
    _f(s, 7, 0, 2, 4, _MERM_SKIN)
    _f(s, 6, 0, 1, 2, _MERM_DARK)
    _f(s, 9, 0, 1, 2, _MERM_DARK)
    _f(s, 7, 0, 2, 1, _MERM_PINK)

    # Head
    _f(s, 5, 4, 6, 5, _MERM_SKIN)
    _f(s, 4, 5, 8, 3, _MERM_SKIN)

    # Eyes — confused expression
    _f(s, 6, 5, 2, 2, _WHITE)
    _f(s, 9, 5, 2, 2, _WHITE)
    _f(s, 6, 6, 1, 1, _BLACK)  # left pupil looks left
    _f(s, 10, 5, 1, 1, _BLACK)  # right pupil looks up

    # Mouth — open O shape
    _f(s, 7, 8, 2, 1, _MERM_DARK)

    # Hair/seaweed on head
    _f(s, 4, 4, 1, 2, _MERM_TAIL)
    _f(s, 11, 4, 1, 2, _MERM_TAIL)

    # Torso
    _f(s, 5, 9, 6, 5, _MERM_SKIN)
    _f(s, 4, 10, 8, 3, _MERM_SKIN)

    # Nipples (it's a merman)
    _f(s, 6, 11, 1, 1, _MERM_DARK)
    _f(s, 9, 11, 1, 1, _MERM_DARK)

    # Arms
    _f(s, 2, 10, 2, 4, _MERM_SKIN)
    _f(s, 12, 10, 2, 4, _MERM_SKIN)

    # Fish tail (lower half)
    _f(s, 5, 14, 6, 4, _MERM_TAIL)
    _f(s, 4, 15, 8, 2, _MERM_TAIL)
    _f(s, 5, 18, 6, 3, _MERM_TAIL2)
    _f(s, 6, 21, 4, 2, _MERM_TAIL2)

    # Tail fin at bottom
    _f(s, 3, 23, 4, 2, _MERM_FIN)
    _f(s, 9, 23, 4, 2, _MERM_FIN)
    _f(s, 2, 24, 3, 1, _MERM_FIN)
    _f(s, 11, 24, 3, 1, _MERM_FIN)

    # Scales pattern on tail
    _f(s, 6, 16, 1, 1, _MERM_TAIL2)
    _f(s, 8, 17, 1, 1, _MERM_TAIL2)
    _f(s, 5, 19, 1, 1, _MERM_TAIL)
    _f(s, 9, 18, 1, 1, _MERM_TAIL)

    # Side fins
    _f(s, 1, 14, 3, 1, _MERM_FIN)
    _f(s, 12, 14, 3, 1, _MERM_FIN)

    return s


def get_mermpeople(state="idle"):
    key = ("mermpeople", state)
    if key not in _cache:
        _cache[key] = _build_mermpeople(state)
    return _cache[key]


# ── The Manager ──────────────────────────────────────────────────────────────
_MGR_SUIT   = (30, 30, 45)
_MGR_SUIT2  = (45, 45, 60)
_MGR_SHIRT  = (235, 235, 240)
_MGR_TIE    = (180, 30, 30)
_MGR_SKIN   = (225, 190, 155)
_MGR_SKIN2  = (195, 155, 120)
_MGR_HAIR   = (25, 20, 15)
_MGR_NOSE   = (210, 170, 130)
_MGR_BRIEF  = (60, 40, 20)

def _build_manager(state):
    # 16w × 24h art pixels (48×72 screen)
    s = _s(16, 24)

    # Hair
    _f(s, 5, 0, 6, 3, _MGR_HAIR)
    _f(s, 4, 1, 8, 2, _MGR_HAIR)

    # Head
    _f(s, 5, 2, 6, 6, _MGR_SKIN)
    _f(s, 4, 3, 8, 4, _MGR_SKIN)

    # Big nose — protruding to the right
    _f(s, 12, 4, 2, 2, _MGR_NOSE)
    _f(s, 13, 3, 1, 3, _MGR_NOSE)
    _f(s, 11, 5, 2, 1, _MGR_NOSE)

    # Eyes — beady, scheming
    _f(s, 6, 4, 2, 1, _WHITE)
    _f(s, 9, 4, 2, 1, _WHITE)
    _f(s, 7, 4, 1, 1, _BLACK)
    _f(s, 10, 4, 1, 1, _BLACK)

    # Eyebrows — raised/scheming
    _f(s, 6, 3, 2, 1, _MGR_HAIR)
    _f(s, 9, 3, 2, 1, _MGR_HAIR)

    # Mouth — smarmy grin
    _f(s, 7, 7, 3, 1, _MGR_SKIN2)
    _f(s, 7, 7, 1, 1, _WHITE)
    _f(s, 9, 7, 1, 1, _WHITE)

    # Suit jacket
    _f(s, 4, 8, 8, 8, _MGR_SUIT)
    _f(s, 3, 9, 10, 6, _MGR_SUIT)

    # Shirt collar/front
    _f(s, 7, 8, 2, 2, _MGR_SHIRT)

    # Tie
    _f(s, 7, 9, 2, 1, _MGR_TIE)
    _f(s, 7, 10, 2, 4, _MGR_TIE)
    _f(s, 8, 14, 1, 1, _MGR_TIE)

    # Suit lapels
    _f(s, 5, 8, 2, 5, _MGR_SUIT2)
    _f(s, 9, 8, 2, 5, _MGR_SUIT2)

    # Arms
    _f(s, 1, 9, 2, 5, _MGR_SUIT)
    _f(s, 13, 9, 2, 5, _MGR_SUIT)
    # Hands
    _f(s, 1, 14, 2, 1, _MGR_SKIN)
    _f(s, 13, 14, 2, 1, _MGR_SKIN)

    # Briefcase in left hand
    _f(s, 0, 14, 3, 3, _MGR_BRIEF)
    _f(s, 0, 14, 3, 1, (90, 60, 30))  # clasp

    # Pants
    _f(s, 5, 16, 3, 5, _MGR_SUIT)
    _f(s, 8, 16, 3, 5, _MGR_SUIT)

    # Shoes
    _f(s, 4, 21, 4, 2, _BLACK)
    _f(s, 8, 21, 4, 2, _BLACK)
    # Shoe shine
    _f(s, 5, 21, 2, 1, _MGR_SUIT2)
    _f(s, 9, 21, 2, 1, _MGR_SUIT2)

    # Yarmulke on top of head
    _f(s, 6, 0, 4, 1, (40, 35, 30))

    return s


def get_manager(state="idle"):
    key = ("manager", state)
    if key not in _cache:
        _cache[key] = _build_manager(state)
    return _cache[key]
