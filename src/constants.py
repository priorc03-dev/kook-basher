# Screen
SCREEN_W = 960
SCREEN_H = 540
FPS = 60
TITLE = "Kook Basher"

# Colours
SKY_TOP    = (30, 120, 200)
SKY_BTM    = (80, 180, 230)
OCEAN_DEEP = (10, 60, 120)
OCEAN_MID  = (20, 100, 180)
WAVE_FACE  = (30, 140, 220)
FOAM_WHITE = (220, 240, 255)
SAND_COLOR = (210, 185, 130)
WHITE      = (255, 255, 255)
BLACK      = (0,   0,   0)
RED        = (220, 50,  50)
GREEN      = (50,  200, 80)
YELLOW     = (240, 210, 40)
ORANGE     = (240, 140, 30)

# Wave geometry
WAVE_TOP_Y    = 80    # y where lip starts
WAVE_BTM_Y    = 460   # y where flats end
WAVE_LIP_H    = 80    # height of lip zone
WAVE_POCKET_H = 240   # height of pocket zone
# flats = remainder

# Player
PLAYER_X      = 260   # starting horizontal position
PLAYER_X_MIN  = 60    # left boundary
PLAYER_X_MAX  = 700   # right boundary (NPCs spawn at SCREEN_W+60)
PLAYER_SPEED  = 5     # vertical and horizontal speed
PLAYER_LIVES  = 3
PUNCH_RANGE   = 90    # horizontal reach of punch
PUNCH_FRAMES  = 18    # frames punch hitbox is active

# NPC spawn
SPAWN_X       = SCREEN_W + 60
KOOK_SPEED_BASE   = 2.5
LOCAL_SPEED_BASE  = 4

# Scrolling
SCROLL_SPEED_BASE = 4   # pixels/frame background scrolls

# Scoring
POINTS_KOOK_BASIC    = 100
POINTS_KOOK_LONGBOARD = 150
POINTS_KOOK_SUP      = 250
POINTS_FLOATER       = 200
POINTS_AERIAL        = 400
POINTS_360AIR        = 600
POINTS_ALLEYOOP      = 800
POINTS_BARREL        = 500
POINTS_WAVE_CLEAR    = 300

COMBO_MAX = 5
WAVE_DURATION = 120  # seconds per wave (extended for more action)

# Barrel
BARREL_ENTRY_X   = 200   # player enters barrel when x < this
BARREL_PTS_SEC   = 80    # points per second inside barrel

# Zones (y ranges, top of screen = 0)
LIP_Y_MAX    = WAVE_TOP_Y + WAVE_LIP_H       # 160
POCKET_Y_MAX = LIP_Y_MAX + WAVE_POCKET_H     # 400
FLATS_Y_MAX  = WAVE_BTM_Y                    # 460
