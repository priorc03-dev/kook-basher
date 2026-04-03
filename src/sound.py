"""
sound.py — Procedural chiptune sound engine for Kook Basher.
All audio is synthesized at runtime using numpy; no audio files required.
"""

try:
    import numpy as np
    import pygame
    import pygame.sndarray

    SAMPLE_RATE = 44100
    _AVAILABLE = True
except ImportError:
    _AVAILABLE = False


# ---------------------------------------------------------------------------
# Note frequency lookup (scientific pitch)
# ---------------------------------------------------------------------------
_NOTE_FREQ = {
    "A2": 110.000,
    "C5": 523.251,
    "E5": 659.255,
    "G5": 783.991,
    "C6": 1046.502,
    # A-minor pentatonic: A C D E G  (octave 3 used for lead melody variety)
    "A3": 220.000,
    "C4": 261.626,
    "D4": 293.665,
    "E4": 329.628,
    "G4": 392.000,
    "A4": 440.000,
    "C5b": 523.251,  # alias
    "D5": 587.330,
    "E5b": 659.255,
    "G5b": 783.991,
}


# ---------------------------------------------------------------------------
# Core synthesis helper
# ---------------------------------------------------------------------------

def _make_wave(freq: float, duration_s: float, wave: str = "square",
               volume: float = 0.4, fade_ms: int = 10) -> "np.ndarray":
    """Return a mono int16 numpy array for a single tone.

    Parameters
    ----------
    freq:        Fundamental frequency in Hz.
    duration_s:  Duration in seconds.
    wave:        'square' or 'sine'.
    volume:      Amplitude scale 0..1 (maps to int16 range).
    fade_ms:     Linear fade-in/out in milliseconds to suppress clicks.
    """
    n_samples = int(SAMPLE_RATE * duration_s)
    t = np.linspace(0.0, duration_s, n_samples, endpoint=False)

    if wave == "square":
        signal = np.sign(np.sin(2.0 * np.pi * freq * t))
    else:  # sine
        signal = np.sin(2.0 * np.pi * freq * t)

    # Apply linear fade-in and fade-out to avoid clicks
    fade_samples = max(1, int(SAMPLE_RATE * fade_ms / 1000))
    fade_samples = min(fade_samples, n_samples // 2)

    fade_in = np.linspace(0.0, 1.0, fade_samples)
    fade_out = np.linspace(1.0, 0.0, fade_samples)
    envelope = np.ones(n_samples)
    envelope[:fade_samples] = fade_in
    envelope[n_samples - fade_samples:] = fade_out

    signal = signal * envelope * volume
    return (signal * 32767).astype(np.int16)


def _make_sweep(freq_start: float, freq_end: float, duration_s: float,
                wave: str = "sine", volume: float = 0.4,
                fade_ms: int = 10) -> "np.ndarray":
    """Linear frequency sweep from freq_start to freq_end."""
    n_samples = int(SAMPLE_RATE * duration_s)
    t = np.linspace(0.0, duration_s, n_samples, endpoint=False)

    # Instantaneous phase via cumulative integration of linearly interpolated freq
    freq_t = np.linspace(freq_start, freq_end, n_samples)
    phase = 2.0 * np.pi * np.cumsum(freq_t) / SAMPLE_RATE

    if wave == "square":
        signal = np.sign(np.sin(phase))
    else:
        signal = np.sin(phase)

    fade_samples = max(1, int(SAMPLE_RATE * fade_ms / 1000))
    fade_samples = min(fade_samples, n_samples // 2)
    envelope = np.ones(n_samples)
    envelope[:fade_samples] = np.linspace(0.0, 1.0, fade_samples)
    envelope[n_samples - fade_samples:] = np.linspace(1.0, 0.0, fade_samples)

    signal = signal * envelope * volume
    return (signal * 32767).astype(np.int16)


def _make_noise(duration_s: float, volume: float = 0.3,
                fade_ms: int = 10) -> "np.ndarray":
    """White noise burst."""
    n_samples = int(SAMPLE_RATE * duration_s)
    signal = (np.random.uniform(-1.0, 1.0, n_samples)).astype(np.float64)

    fade_samples = max(1, int(SAMPLE_RATE * fade_ms / 1000))
    fade_samples = min(fade_samples, n_samples // 2)
    envelope = np.ones(n_samples)
    envelope[:fade_samples] = np.linspace(0.0, 1.0, fade_samples)
    envelope[n_samples - fade_samples:] = np.linspace(1.0, 0.0, fade_samples)

    signal = signal * envelope * volume
    return (signal * 32767).astype(np.int16)


def _concat(*arrays: "np.ndarray") -> "np.ndarray":
    """Concatenate multiple int16 arrays into one."""
    return np.concatenate(arrays).astype(np.int16)


def _mix(*arrays: "np.ndarray") -> "np.ndarray":
    """Mix (sum and clip) multiple int16 arrays of equal length."""
    length = max(len(a) for a in arrays)
    out = np.zeros(length, dtype=np.float64)
    for a in arrays:
        padded = np.zeros(length, dtype=np.float64)
        padded[: len(a)] = a.astype(np.float64)
        out += padded
    return np.clip(out, -32767, 32767).astype(np.int16)


def _to_sound(array: "np.ndarray") -> "pygame.mixer.Sound":
    """Convert a mono int16 numpy array to a pygame.mixer.Sound object.

    pygame.sndarray expects shape (n,) for mono or (n, channels) for stereo.
    We duplicate the mono channel to stereo because pygame.mixer is typically
    initialised in stereo mode by the game.
    """
    stereo = np.column_stack([array, array])
    return pygame.sndarray.make_sound(stereo)


# ---------------------------------------------------------------------------
# SFX builders
# ---------------------------------------------------------------------------

def _build_punch() -> "np.ndarray":
    """80ms square wave at 200Hz with fast exponential decay."""
    dur = 0.080
    n = int(SAMPLE_RATE * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    signal = np.sign(np.sin(2.0 * np.pi * 200.0 * t))
    # Fast decay: full amplitude at start, near-zero at end
    decay = np.exp(-30.0 * t / dur * dur * SAMPLE_RATE / n)  # simplified
    decay = np.linspace(1.0, 0.02, n)
    signal = signal * decay * 0.5
    return (signal * 32767).astype(np.int16)


def _build_kook_die() -> "np.ndarray":
    """120ms descending pitch sweep 400→80Hz square wave."""
    return _make_sweep(400.0, 80.0, 0.120, wave="square", volume=0.45)


def _build_wipeout() -> "np.ndarray":
    """300ms descending sine sweep 300→80Hz, then 200ms white noise."""
    sweep = _make_sweep(300.0, 80.0, 0.300, wave="sine", volume=0.4)
    noise = _make_noise(0.200, volume=0.25)
    return _concat(sweep, noise)


def _build_trick() -> "np.ndarray":
    """200ms ascending arpeggio C5→E5→G5→C6 (square, 50ms each note)."""
    notes = [
        _make_wave(_NOTE_FREQ["C5"], 0.050, wave="square", volume=0.40),
        _make_wave(_NOTE_FREQ["E5"], 0.050, wave="square", volume=0.40),
        _make_wave(_NOTE_FREQ["G5"], 0.050, wave="square", volume=0.40),
        _make_wave(_NOTE_FREQ["C6"], 0.050, wave="square", volume=0.40),
    ]
    return _concat(*notes)


def _build_barrel() -> "np.ndarray":
    """400ms low whoosh: sine sweep 60→120→60Hz."""
    half = 0.200
    up = _make_sweep(60.0, 120.0, half, wave="sine", volume=0.35, fade_ms=5)
    down = _make_sweep(120.0, 60.0, half, wave="sine", volume=0.35, fade_ms=5)
    return _concat(up, down)


def _build_jelly() -> "np.ndarray":
    """150ms rising then falling tone 300→600→300Hz sine."""
    half = 0.075
    up = _make_sweep(300.0, 600.0, half, wave="sine", volume=0.38, fade_ms=5)
    down = _make_sweep(600.0, 300.0, half, wave="sine", volume=0.38, fade_ms=5)
    return _concat(up, down)


def _build_combo() -> "np.ndarray":
    """100ms short rising blip 440→880Hz square."""
    return _make_sweep(440.0, 880.0, 0.100, wave="square", volume=0.42)


# ---------------------------------------------------------------------------
# Music builder
# ---------------------------------------------------------------------------

def _build_music() -> "np.ndarray":
    """8-bar Surfin' Bird style surf-rock loop.

    Fast driving rhythm at 165 BPM with twangy lead,
    pumping bass, and aggressive drums.
    """
    bpm = 165.0
    beat_s = 60.0 / bpm
    total_s = beat_s * 32  # 8 bars × 4 beats
    total_samples = int(round(SAMPLE_RATE * total_s))
    eighth = total_samples // 64  # 64 eighth notes in 8 bars

    # Extended frequency table
    freqs = {
        "E2": 82.41, "A2": 110.0, "B2": 123.47, "D3": 146.83,
        "E3": 164.81, "G3": 196.0, "A3": 220.0, "B3": 246.94,
        "D4": 293.66, "E4": 329.63, "G4": 392.0, "A4": 440.0,
        "B4": 493.88, "D5": 587.33, "E5": 659.26, "G5": 783.99,
    }

    # ── Lead: catchy surf riff (square wave, twangy) ────────────
    # Mimics the "pa-pa-pa-pa oom-mow-mow" rhythm
    riff = [
        "E4", "E4", "G4", "E4", "A4", "A4", "G4", "E4",
        "E4", "E4", "G4", "E4", "B4", "A4", "G4", "E4",
        "E4", "E4", "G4", "E4", "A4", "A4", "G4", "A4",
        "B4", "B4", "A4", "G4", "E4", "G4", "E4", "E4",
        "E5", "E5", "D5", "E5", "G4", "G4", "A4", "G4",
        "E4", "E4", "G4", "E4", "A4", "A4", "G4", "E4",
        "E4", "E4", "G4", "E4", "B4", "A4", "G4", "E4",
        "D5", "E5", "D5", "B4", "A4", "G4", "E4", "E4",
    ]
    lead = np.zeros(total_samples, dtype=np.float64)
    for i, note in enumerate(riff):
        dur = eighth
        pos = i * eighth
        chunk = _make_wave(freqs[note], dur / SAMPLE_RATE,
                           wave="square", volume=0.22, fade_ms=6)
        end = min(pos + dur, total_samples)
        lead[pos:end] += chunk[:end - pos].astype(np.float64)

    # ── Bass: driving 8th note root pattern ─────────────────────
    bass_pattern = [
        "E2", "E2", "E2", "E2", "A2", "A2", "A2", "A2",
        "E2", "E2", "E2", "E2", "B2", "B2", "A2", "A2",
    ] * 4  # repeat for 8 bars
    bass = np.zeros(total_samples, dtype=np.float64)
    for i, note in enumerate(bass_pattern):
        dur = eighth
        pos = i * eighth
        chunk = _make_wave(freqs[note], dur / SAMPLE_RATE,
                           wave="sine", volume=0.30, fade_ms=5)
        end = min(pos + dur, total_samples)
        bass[pos:end] += chunk[:end - pos].astype(np.float64)

    # ── Drums: kick on 1&3, snare-ish noise on 2&4, hihats on 8ths ─
    drums = np.zeros(total_samples, dtype=np.float64)
    kick_wave = _make_sweep(200.0, 40.0, 0.050, wave="sine", volume=0.40, fade_ms=3)
    snare_wave = _make_noise(0.040, volume=0.20)
    hat_wave = _make_noise(0.015, volume=0.10)
    kick_samp = len(kick_wave)
    snare_samp = len(snare_wave)
    hat_samp = len(hat_wave)

    for i in range(64):
        pos = i * eighth
        beat_in_bar = (i % 8) // 2  # 0,1,2,3
        is_downbeat = i % 2 == 0

        # Hihat on every 8th note
        end = min(pos + hat_samp, total_samples)
        drums[pos:end] += hat_wave[:end - pos].astype(np.float64)

        if is_downbeat:
            if beat_in_bar in (0, 2):  # kick on 1 & 3
                end = min(pos + kick_samp, total_samples)
                drums[pos:end] += kick_wave[:end - pos].astype(np.float64)
            elif beat_in_bar in (1, 3):  # snare on 2 & 4
                end = min(pos + snare_samp, total_samples)
                drums[pos:end] += snare_wave[:end - pos].astype(np.float64)

    combined = lead + bass + drums
    combined = np.clip(combined, -32767, 32767).astype(np.int16)
    return combined


def _build_boss_music() -> "np.ndarray":
    """4-bar aggressive boss battle loop — heavy bass, minor key, 150 BPM."""
    bpm = 150.0
    beat_s = 60.0 / bpm
    total_s = beat_s * 16  # 4 bars
    total_samples = int(round(SAMPLE_RATE * total_s))
    eighth = total_samples // 32

    freqs = {
        "E2": 82.41, "G2": 98.0, "A2": 110.0, "B2": 123.47,
        "E3": 164.81, "G3": 196.0, "A3": 220.0, "B3": 246.94,
        "C4": 261.63, "D4": 293.66, "E4": 329.63,
    }

    # Menacing lead riff
    riff = [
        "E4", "E4", "D4", "C4", "E4", "E4", "D4", "B3",
        "A3", "A3", "B3", "A3", "G3", "G3", "A3", "B3",
        "E4", "E4", "D4", "C4", "E4", "D4", "C4", "B3",
        "A3", "B3", "A3", "G3", "E3", "G3", "E3", "E3",
    ]
    lead = np.zeros(total_samples, dtype=np.float64)
    for i, note in enumerate(riff):
        pos = i * eighth
        chunk = _make_wave(freqs[note], eighth / SAMPLE_RATE,
                           wave="square", volume=0.28, fade_ms=5)
        end = min(pos + eighth, total_samples)
        lead[pos:end] += chunk[:end - pos].astype(np.float64)

    # Heavy pumping bass
    bass_pat = ["E2", "E2", "E2", "G2", "A2", "A2", "G2", "E2"] * 4
    bass = np.zeros(total_samples, dtype=np.float64)
    for i, note in enumerate(bass_pat):
        pos = i * eighth
        chunk = _make_wave(freqs[note], eighth / SAMPLE_RATE,
                           wave="sine", volume=0.38, fade_ms=4)
        end = min(pos + eighth, total_samples)
        bass[pos:end] += chunk[:end - pos].astype(np.float64)

    # Fast aggressive drums
    drums = np.zeros(total_samples, dtype=np.float64)
    kick = _make_sweep(220.0, 35.0, 0.045, wave="sine", volume=0.45, fade_ms=3)
    snare = _make_noise(0.050, volume=0.25)
    hat = _make_noise(0.012, volume=0.12)
    for i in range(32):
        pos = i * eighth
        # Hat every 8th
        end = min(pos + len(hat), total_samples)
        drums[pos:end] += hat[:end - pos].astype(np.float64)
        if i % 4 == 0:  # kick
            end = min(pos + len(kick), total_samples)
            drums[pos:end] += kick[:end - pos].astype(np.float64)
        elif i % 4 == 2:  # snare
            end = min(pos + len(snare), total_samples)
            drums[pos:end] += snare[:end - pos].astype(np.float64)

    combined = lead + bass + drums
    combined = np.clip(combined, -32767, 32767).astype(np.int16)
    return combined


# ---------------------------------------------------------------------------
# SoundManager
# ---------------------------------------------------------------------------

class SoundManager:
    """Manages all game audio. Synthesizes sounds once at init and caches them.

    Usage:
        sounds.play('punch')
        sounds.play_music()
        sounds.stop_music()
    """

    def __init__(self) -> None:
        self._sounds: dict = {}
        self._music: "pygame.mixer.Sound | None" = None
        self._boss_music: "pygame.mixer.Sound | None" = None
        self._music_channel: "pygame.mixer.Channel | None" = None
        self._boss_channel: "pygame.mixer.Channel | None" = None
        self._ready = False

        if not _AVAILABLE:
            return

        if not pygame.get_init():
            pygame.init()

        # Initialise mixer if not already done
        if not pygame.mixer.get_init():
            try:
                pygame.mixer.init(frequency=SAMPLE_RATE, size=-16,
                                  channels=2, buffer=512)
            except pygame.error:
                return  # Mixer unavailable; all methods will be no-ops

        self._ready = True
        self._build_all()

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _cache(self, name: str, array: "np.ndarray") -> None:
        try:
            self._sounds[name] = _to_sound(array)
        except Exception:
            pass  # Silently ignore if conversion fails

    def _build_all(self) -> None:
        builders = {
            "punch":    _build_punch,
            "kook_die": _build_kook_die,
            "wipeout":  _build_wipeout,
            "trick":    _build_trick,
            "barrel":   _build_barrel,
            "jelly":    _build_jelly,
            "combo":    _build_combo,
        }
        for name, fn in builders.items():
            try:
                self._cache(name, fn())
            except Exception:
                pass  # Skip any sound that fails to synthesize

        # Build music
        try:
            music_array = _build_music()
            self._music = _to_sound(music_array)
        except Exception:
            self._music = None

        # Build boss music
        try:
            boss_array = _build_boss_music()
            self._boss_music = _to_sound(boss_array)
        except Exception:
            self._boss_music = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def play(self, name: str) -> None:
        """Play a named sound effect once. Silently ignores unknown names."""
        if not self._ready:
            return
        sound = self._sounds.get(name)
        if sound is not None:
            try:
                sound.play()
            except Exception:
                pass

    def play_music(self) -> None:
        """Start the looping background music track."""
        if not self._ready or self._music is None:
            return
        try:
            self._music_channel = self._music.play(loops=-1)
        except Exception:
            pass

    def stop_music(self) -> None:
        """Stop the background music track."""
        if not self._ready or self._music is None:
            return
        try:
            self._music.stop()
        except Exception:
            pass

    def play_boss_music(self) -> None:
        """Start the looping boss battle music."""
        if not self._ready or self._boss_music is None:
            return
        try:
            self._boss_channel = self._boss_music.play(loops=-1)
        except Exception:
            pass

    def stop_boss_music(self) -> None:
        """Stop the boss battle music."""
        if not self._ready or self._boss_music is None:
            return
        try:
            self._boss_music.stop()
        except Exception:
            pass


# ---------------------------------------------------------------------------
# Module-level singleton — callers: `from sound import sounds`
# ---------------------------------------------------------------------------

sounds = SoundManager()
