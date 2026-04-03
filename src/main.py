import pygame
import sys
import json
import os
import asyncio
from constants import *
from wave       import Wave
from player     import Player
from npcs       import NPCSpawner
from hud        import HUD
from screens    import (TitleScreen, WaveCompleteScreen,
                        GameOverScreen, NameEntryScreen,
                        WipeoutOverlay, PauseScreen)
from barrel     import Barrel, JellyfishSpawner
from cinematic  import DropInCinematic
from bosses     import BossManager

# Sound — optional (silently disabled if missing)
try:
    from sound import sounds as _sounds
    SFX = _sounds
except Exception:
    class _Null:
        def play(self, *a): pass
        def play_music(self): pass
        def stop_music(self): pass
        def play_boss_music(self): pass
        def stop_boss_music(self): pass
    SFX = _Null()

SAVE_FILE        = os.path.join(os.path.dirname(__file__), "..", "save.json")
LEADERBOARD_SIZE = 10


def load_leaderboard():
    try:
        with open(SAVE_FILE) as f:
            data  = json.load(f)
            board = data.get("leaderboard", [])
            if not board and "hi_score" in data and data["hi_score"] > 0:
                board = [{"name": "???", "score": data["hi_score"]}]
            return board
    except Exception:
        return []


def save_leaderboard(board):
    try:
        with open(SAVE_FILE, "w") as f:
            json.dump({"leaderboard": board}, f, indent=2)
    except Exception:
        pass


def insert_score(board, name, score):
    board = board + [{"name": name, "score": score}]
    board.sort(key=lambda e: e["score"], reverse=True)
    return board[:LEADERBOARD_SIZE]


def qualifies(board, score):
    if len(board) < LEADERBOARD_SIZE:
        return True
    return score > board[-1]["score"]


# ── Game ──────────────────────────────────────────────────────────────────────
class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption(TITLE)
        self.clock       = pygame.time.Clock()
        self.leaderboard = load_leaderboard()
        # states: title | cinematic | playing | paused | wave_complete | name_entry | game_over
        self.state       = "title"
        self._init_title()

    def _init_title(self):
        self.title_screen = TitleScreen(self.leaderboard)
        SFX.stop_music()

    def _start_cinematic(self):
        self.cinematic = DropInCinematic(self.wave_num)
        self.state     = "cinematic"

    def _start_game(self):
        self.wave_num    = 1
        self.difficulty  = 0.0
        self.wave_timer  = 60.0
        self.wave        = Wave()
        self.player      = Player()
        self.spawner     = NPCSpawner(self.player)
        self.hud         = HUD()
        self.wipeout_overlay = WipeoutOverlay()
        self.barrel      = Barrel()
        self.jellies     = JellyfishSpawner()
        self.pause_screen = PauseScreen()
        self.boss_mgr    = BossManager()
        self._start_cinematic()
        SFX.play_music()

    def _start_playing(self):
        self.state = "playing"

    def _is_boss_wave(self):
        return self.wave_num % 2 == 0  # even waves = boss

    def _next_wave(self):
        bonus = POINTS_WAVE_CLEAR * self.wave_num
        self.player.add_score(bonus)
        self.wave_num   += 1
        self.difficulty += 0.5
        self.wave_timer  = 60.0  # 1 min per NPC wave
        self.wave        = Wave()
        self.wave.speed  = SCROLL_SPEED_BASE + self.difficulty * 0.5
        self.spawner     = NPCSpawner(self.player)
        self.barrel      = Barrel()
        self.jellies     = JellyfishSpawner()
        if self._is_boss_wave():
            # Boss wave — spawn boss immediately, no cinematic
            self.boss_mgr.start_encounter()
            SFX.stop_music()
            SFX.play_boss_music()
            self.state = "playing"
        else:
            self._start_cinematic()

    # ------------------------------------------------------------------
    async def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            self._handle_events()
            self._update(dt)
            self._draw()
            pygame.display.flip()
            await asyncio.sleep(0)  # yield to browser event loop

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit()

            if self.state == "title":
                result = self.title_screen.handle_event(event)
                if result == "start":
                    self._start_game()

            elif self.state == "cinematic":
                self.cinematic.handle_event(event)

            elif self.state == "playing":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.state = "paused"
                    self.pause_screen = PauseScreen()

            elif self.state == "paused":
                result = self.pause_screen.handle_event(event)
                if result == "resume":
                    self.state = "playing"
                elif result == "quit":
                    self._quit()

            elif self.state == "wave_complete":
                result = self.wave_complete_screen.handle_event(event)
                if result == "next_wave":
                    self._next_wave()

            elif self.state == "name_entry":
                result = self.name_entry_screen.handle_event(event)
                if result:
                    self.leaderboard = insert_score(
                        self.leaderboard, result, self.player.score)
                    save_leaderboard(self.leaderboard)
                    self.game_over_screen = GameOverScreen(
                        self.player.score, self.leaderboard,
                        highlight_name=result)
                    self.state = "game_over"

            elif self.state == "game_over":
                result = self.game_over_screen.handle_event(event)
                if result == "restart":
                    self._start_game()
                elif result == "quit":
                    self._quit()

    def _update(self, dt):
        if self.state == "title":
            self.title_screen.update()

        elif self.state == "cinematic":
            self.cinematic.update()
            if self.cinematic.done:
                self._start_playing()

        elif self.state == "playing":
            keys = pygame.key.get_pressed()

            # Speed factor affects wave scroll and NPC speed
            spd_f = self.player.speed_factor
            self.wave.speed = (SCROLL_SPEED_BASE + self.difficulty * 0.5) * spd_f
            self.wave.update(dt)
            self.player.update(keys, self.wave, dt)

            is_boss = self._is_boss_wave()

            if is_boss:
                # Boss wave — update boss, no NPC spawning
                was_active = self.boss_mgr.active
                self.boss_mgr.update(self.player, self.wave, dt, self.spawner)
                # Boss just defeated → wave complete
                if was_active and not self.boss_mgr.active:
                    SFX.stop_boss_music()
                    SFX.play_music()
                    self._trigger_wave_complete()
            else:
                # NPC wave — spawn NPCs, count down timer
                self.spawner.update(self.wave, self.difficulty, dt,
                                    speed_mult=spd_f)
                self.wave_timer -= dt
                if self.wave_timer <= 0:
                    self._trigger_wave_complete()

            self.barrel.update(self.player, dt)
            self.jellies.update(self.player, dt)
            self.hud.update()
            self.wipeout_overlay.update()

            elapsed          = 60.0 - self.wave_timer
            self.difficulty  = (self.wave_num - 1) * 0.5 + elapsed / 60.0

            prev_lives = self.player.lives
            if not is_boss:
                self.spawner.check_collisions(self.player)
            if self.player.lives < prev_lives:
                self.wipeout_overlay.trigger()
                self.hud.add_popup("WIPED OUT!", PLAYER_X,
                                   self.player.y - 40, RED)
                SFX.play("wipeout")

            # Trick landing
            if self.player.state == "tricking" and self.player.state_timer <= 0:
                pts = self.player.register_trick_land(success=True)
                self.hud.add_popup(f"{self.player.trick_type}! +{pts}",
                                   self.player.x, self.player.y - 50, YELLOW)
                SFX.play("trick")

            if self.player.lives <= 0 and self.player.state != "wiping_out":
                self._trigger_game_over()

        elif self.state == "paused":
            self.pause_screen.update()

        elif self.state == "wave_complete":
            self.wave_complete_screen.update()
            self.wave.update(dt)

        elif self.state == "name_entry":
            self.name_entry_screen.update()

        elif self.state == "game_over":
            self.game_over_screen.update()

    def _trigger_wave_complete(self):
        bonus = POINTS_WAVE_CLEAR * self.wave_num
        self.wave_complete_screen = WaveCompleteScreen(
            self.player.score, self.wave_num, bonus)
        self.state = "wave_complete"

    def _trigger_game_over(self):
        SFX.stop_music()
        if qualifies(self.leaderboard, self.player.score):
            self.name_entry_screen = NameEntryScreen(self.player.score)
            self.state = "name_entry"
        else:
            self.game_over_screen = GameOverScreen(
                self.player.score, self.leaderboard)
            self.state = "game_over"

    # ------------------------------------------------------------------
    def _draw(self):
        self.screen.fill(BLACK)

        if self.state == "title":
            self.title_screen.draw(self.screen)

        elif self.state == "cinematic":
            self.cinematic.draw(self.screen)

        elif self.state in ("playing", "paused"):
            self.wave.draw(self.screen)
            self.barrel.draw(self.screen, self.wave)
            self.jellies.draw(self.screen)
            self.spawner.draw(self.screen)
            self.player.draw(self.screen)
            self.boss_mgr.draw(self.screen)
            zone = self.wave.get_zone(self.player.y, self.player.x)
            self.hud.draw(self.screen, self.player,
                          self.wave_num, self.wave_timer, zone)
            self.wipeout_overlay.draw(self.screen)
            if self.state == "paused":
                self.pause_screen.draw(self.screen)

        elif self.state == "wave_complete":
            self.wave.draw(self.screen)
            self.wave_complete_screen.draw(self.screen)

        elif self.state == "name_entry":
            self.screen.fill(OCEAN_DEEP)
            self.name_entry_screen.draw(self.screen)

        elif self.state == "game_over":
            self.screen.fill(OCEAN_DEEP)
            self.game_over_screen.draw(self.screen)

    def _quit(self):
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    asyncio.run(Game().run())
